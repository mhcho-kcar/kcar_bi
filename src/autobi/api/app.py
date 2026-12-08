"""Backend API + 기업 실적 화면 (설계서 §3.8, §3.9 메뉴 중 '기업 실적' 한 화면).

  GET /                 기업 실적 표 (HTML). 쿼리: company, metric
  GET /api/corp-perf    같은 데이터를 JSON 으로
  GET /healthz          상태 확인

수치는 DB 값을 그대로 보여주며 계산·추정을 하지 않는다. 모든 행에 출처·기준일·데이터 성격을 함께 표시한다.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime
from html import escape
from typing import Annotated
from urllib.parse import urlparse

from fastapi import Depends, FastAPI, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session, sessionmaker

from autobi.core.config import AppConfig, load_config
from autobi.reporting.context import ObservationRow
from autobi.reporting.render_report import NATURE, STATUS_MARK, format_value
from autobi.storage.db.queries import fetch_observation_rows
from autobi.storage.db.session import make_session_factory

DOMAIN = "corp_perf"

PAGE_CSS = """
:root { color-scheme: light dark; --fg:#1b1f24; --bg:#fff; --muted:#5b6570; --line:#d8dde3; --head:#f3f5f7; --warn:#9a5b00; --bad:#b42318; }
@media (prefers-color-scheme: dark) { :root { --fg:#e6e9ed; --bg:#14171a; --muted:#9aa4ae; --line:#2d333a; --head:#1c2126; --warn:#e0a84b; --bad:#ff8a80; } }
* { box-sizing: border-box; }
body { margin:0; font:14px/1.5 -apple-system,"Segoe UI","Noto Sans KR",sans-serif; color:var(--fg); background:var(--bg); }
main { max-width: 1280px; margin: 0 auto; padding: 24px 20px 48px; }
h1 { font-size: 20px; margin: 0 0 4px; }
.sub { color: var(--muted); margin: 0 0 16px; }
form { display:flex; gap:12px; flex-wrap:wrap; align-items:end; margin: 0 0 16px; }
label { display:flex; flex-direction:column; gap:4px; font-size:12px; color:var(--muted); }
select, button { font:inherit; padding:6px 8px; border:1px solid var(--line); border-radius:6px; background:var(--bg); color:var(--fg); }
button { cursor:pointer; }
.wrap { overflow-x:auto; border:1px solid var(--line); border-radius:8px; }
table { border-collapse:collapse; width:100%; min-width: 980px; }
th, td { padding:8px 10px; text-align:left; border-bottom:1px solid var(--line); vertical-align:top; }
th { background:var(--head); font-size:12px; color:var(--muted); font-weight:600; position:sticky; top:0; }
td.num { text-align:right; font-variant-numeric: tabular-nums; white-space:nowrap; }
tr:last-child td { border-bottom:0; }
.muted { color: var(--muted); } .small { font-size:12px; }
.flag-warning { color: var(--warn); font-weight:600; } .flag-conflict { color: var(--bad); font-weight:600; }
.empty { padding: 28px 16px; color: var(--muted); }
.notice { margin: 16px 0 0; color: var(--muted); font-size: 12px; }
a { color: inherit; }
"""


def get_session_factory() -> sessionmaker[Session]:  # 의존성: 테스트에서 override 한다
    return make_session_factory()


def get_app_config() -> AppConfig:
    return load_config()


SessionDep = Annotated[sessionmaker[Session], Depends(get_session_factory)]
ConfigDep = Annotated[AppConfig, Depends(get_app_config)]


def _safe_href(url: str) -> str | None:
    """http/https 만 링크로 허용한다(javascript: 등 차단)."""
    parsed = urlparse(url)
    return url if parsed.scheme in ("http", "https") and parsed.netloc else None


def _source_cell(r: ObservationRow) -> str:
    label = escape(r.source_id)
    href = _safe_href(r.source_url)
    link = (
        f'<a href="{escape(href, quote=True)}" target="_blank" rel="noopener noreferrer">{label}</a>'
        if href
        else label
    )
    return f'{link}<div class="small muted">{escape(r.source_locator)}</div>'


def render_page(rows: list[ObservationRow], companies: list[tuple[str, str]], metrics: list[tuple[str, str]],
                company: str | None, metric: str | None, now: datetime) -> str:  # fmt: skip
    def options(items: list[tuple[str, str]], selected: str | None) -> str:
        out = ['<option value="">전체</option>']
        for value, label in items:
            sel = " selected" if value == selected else ""
            out.append(f'<option value="{escape(value, quote=True)}"{sel}>{escape(label)}</option>')
        return "".join(out)

    if rows:
        body = []
        for r in rows:
            mark = STATUS_MARK.get(r.validation_status, r.validation_status)
            flag = (
                f'<span class="flag-{escape(r.validation_status)}">{escape(mark)}</span>'
                if mark
                else ""
            )
            value = escape(format_value(r)) + (
                f' <span class="small muted">(v{r.version})</span>' if r.version > 1 else ""
            )
            body.append(
                "<tr>"
                f"<td>{escape(r.company_name)}</td>"
                f"<td>{escape(r.metric_name)}<div class='small muted'>{escape(r.definition_id)}</div></td>"
                f'<td class="num">{value}</td>'
                f"<td>{r.period_start:%Y-%m-%d} ~ {r.period_end:%Y-%m-%d}<div class='small muted'>{escape(r.period_type)}</div></td>"
                f"<td>{r.as_of_date:%Y-%m-%d}</td>"
                f"<td>{escape(NATURE.get(r.data_nature, r.data_nature))}</td>"
                f"<td>{escape(r.reliability_grade or '-')}</td>"
                f"<td>{_source_cell(r)}</td>"
                f"<td>{flag}</td>"
                "</tr>"
            )
        table = (
            '<div class="wrap"><table><thead><tr>'
            "<th>기업</th><th>지표</th><th>값</th><th>집계 기간</th><th>기준일</th><th>데이터 성격</th>"
            "<th>등급</th><th>출처</th><th>상태</th></tr></thead><tbody>"
            + "".join(body)
            + "</tbody></table></div>"
        )
    else:
        table = (
            '<div class="wrap"><div class="empty">표시할 기업 실적 데이터가 없습니다.'
            "<br>아직 수집된 값이 없거나(수집기가 없고 모든 소스가 미검증 상태), 선택한 조건에 맞는 데이터가 없습니다.</div></div>"
        )
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>기업 실적 · AUTO_BI</title><style>{PAGE_CSS}</style></head>
<body><main>
<h1>기업 실적</h1>
<p class="sub">DB에 저장된 기업 실적(corp_perf) 관측값입니다. 모든 값에 출처와 기준일을 함께 표시합니다. 조회 시각 {now:%Y-%m-%d %H:%M} UTC · {len(rows)}건</p>
<form method="get">
  <label>기업<select name="company">{options(companies, company)}</select></label>
  <label>지표<select name="metric">{options(metrics, metric)}</select></label>
  <button type="submit">조회</button>
</form>
{table}
<p class="notice">값은 DB에 저장된 그대로이며 이 화면은 계산·추정을 하지 않습니다. 정정으로 대체된 이전 값(superseded)과 거부된 값은 표시하지 않습니다.
"충돌"·"경고" 표시가 있는 값은 확정 사실이 아닙니다. 성격: 공식 = 공시·공식 발표, 외부조사 = 외부 기관 조사·추정, 관측 = 직접 관측, 추정 = 자체 추정.
등급: A 공식 원천, B 외부 기관 추정·상대지수, C 자체 관측.</p>
</main></body></html>"""


def create_app() -> FastAPI:
    app = FastAPI(title="AUTO_BI", docs_url="/docs")

    def _rows(
        sf: sessionmaker[Session], cfg: AppConfig, company: str | None, metric: str | None
    ) -> Iterator[ObservationRow]:
        with sf() as s:
            yield from fetch_observation_rows(
                s, cfg, domain=DOMAIN, company_id=company or None, metric_id=metric or None
            )

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/corp-perf")
    def corp_perf(
        sf: SessionDep,
        cfg: ConfigDep,
        company: str | None = Query(None),
        metric: str | None = Query(None),
    ) -> list[ObservationRow]:
        return list(_rows(sf, cfg, company, metric))

    @app.get("/", response_class=HTMLResponse)
    def index(
        sf: SessionDep,
        cfg: ConfigDep,
        company: str | None = Query(None),
        metric: str | None = Query(None),
    ) -> HTMLResponse:
        rows = list(_rows(sf, cfg, company, metric))
        companies = [(c.company_id, c.names["ko"]) for c in cfg.companies]
        metrics = [(m.metric_id, m.name_ko) for m in cfg.metrics if m.domain == DOMAIN]
        return HTMLResponse(
            render_page(rows, companies, metrics, company, metric, datetime.now(UTC))
        )

    return app


def create_default_app() -> FastAPI:
    """uvicorn --factory autobi.api.app:create_default_app"""
    return create_app()
