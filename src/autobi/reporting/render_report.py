"""보고서 렌더러 (설계서 §3.10, §3.6.1 render_report). 순수 함수: 컨텍스트 → Markdown.

수치는 전부 여기서(코드가) 템플릿에 주입한다. LLM(report-writer)은 narrative 문단만 쓰며 수치를 새로 만들 수 없다.
narrative 의 수치 검사는 output_guard(§2.7.3)의 책임이고 이 모듈은 하지 않는다.
"""

from __future__ import annotations

import re
from pathlib import Path

from .context import ObservationRow, ReportContext, ReportType

TEMPLATE_DIR = Path(__file__).parent / "templates"
SUPPORTED: tuple[ReportType, ...] = ("daily",)  # weekly 이상은 템플릿·집계가 준비되면 추가

TITLES = {"daily": "일간 보고서"}
NATURE = {"official": "공식", "third_party": "외부조사", "observed": "관측", "estimated": "추정"}
UNAVAILABLE = {
    "not_disclosed": "미공개",
    "not_collectable": "수집 불가",
    "needs_check": "확인 필요",
    "available": "값 없음",
}
STATUS_MARK = {
    "passed": "",
    "manual_verified": "✔ 수동확인",
    "warning": "⚠ 경고",
    "conflict": "⛔ 충돌(검증 중)",
}
NO_NARRATIVE = (
    "_AI 분석이 생성되지 않았습니다(지연 또는 미실행). 이 보고서의 수치는 코드가 생성했으며 "
    "서술 해석은 포함되어 있지 않습니다._"
)
_PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")


def _esc(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def format_value(row: ObservationRow) -> str:
    """값을 있는 그대로 표기한다(반올림·단위 환산 없음). 값이 없으면 사유를 쓴다."""
    if row.value is None:
        return UNAVAILABLE.get(row.availability_status, "값 없음")
    text = (
        f"{row.value:,.6f}".rstrip("0").rstrip(".")
        if row.value != row.value.to_integral()
        else f"{row.value:,.0f}"
    )
    return f"{text} {row.unit}"


def _period(row: ObservationRow) -> str:
    return f"{row.period_start:%Y-%m-%d}~{row.period_end:%Y-%m-%d} ({row.period_type})"


def observations_table(rows: list[ObservationRow]) -> str:
    if not rows:
        return "_해당 기간에 신규·갱신된 관측값이 없습니다._"
    head = "| 기업 | 지표 | 값 | 기간 | 기준일 | 성격 | 등급 | 상태 | 출처 |\n|---|---|---:|---|---|---|---|---|---|"
    lines = [head]
    for r in sorted(rows, key=lambda x: (x.company_id, x.metric_id, x.period_start, x.source_id)):
        value = _esc(format_value(r))
        if r.version > 1:
            value += f" (v{r.version})"
        source = f"[{_esc(r.source_id)}]({r.source_url}) {_esc(r.source_locator)}"
        lines.append(
            f"| {_esc(r.company_name)} | {_esc(r.metric_name)} | {value} | {_period(r)} | "
            f"{r.as_of_date:%Y-%m-%d} | {NATURE.get(r.data_nature, r.data_nature)} | "
            f"{r.reliability_grade or '-'} | {STATUS_MARK.get(r.validation_status, r.validation_status)} | {source} |"
        )
    return "\n".join(lines)


def _run_summary(ctx: ReportContext) -> str:
    run = ctx.run
    if run is None:
        return "_연결된 실행(run) 정보가 없습니다._"
    lines = [f"- 실행: `{run.run_type}` ({run.run_id}) — 상태 **{run.status}**"]
    if run.task_status:
        counts: dict[str, int] = {}
        for st in run.task_status.values():
            counts[st] = counts.get(st, 0) + 1
        lines.append("- task: " + ", ".join(f"{k} {v}건" for k, v in sorted(counts.items())))
        failed = [n for n, st in run.task_status.items() if st == "failed"]
        if failed:
            lines.append("- 실패한 task: " + ", ".join(f"`{n}`" for n in sorted(failed)))
    if run.not_created:
        lines.append("- 실행하지 않은 task (수집 대상 아님/미구현):")
        lines += [f"  - `{n}`: {_esc(reason)}" for n, reason in run.not_created]
    if run.error:
        lines.append(f"- 오류: {_esc(run.error)}")
    return "\n".join(lines)


def _change_events(ctx: ReportContext) -> str:
    if not ctx.change_events:
        return "_감지된 변화 이벤트가 없습니다._"
    lines = ["| 감지 시각 | 유형 | 기업 | 심각도 |", "|---|---|---|---|"]
    for e in sorted(ctx.change_events, key=lambda x: x.detected_at):
        lines.append(
            f"| {e.detected_at:%Y-%m-%d %H:%M} | {_esc(e.event_type)} | {e.company_id or '-'} | {e.severity} |"
        )
    return "\n".join(lines)


def _validation_queue(ctx: ReportContext) -> str:
    q = ctx.validation_queue
    lines = [
        f"- 충돌(conflict) 대기: {q.open_conflict}건",
        f"- 경고(warning) 미확인: {q.open_warning}건",
    ]
    if q.rejected_in_period:
        detail = ", ".join(f"{rule} {n}건" for rule, n in sorted(q.rejected_in_period.items()))
        lines.append(f"- 기간 내 거부(rejected): {sum(q.rejected_in_period.values())}건 ({detail})")
    else:
        lines.append("- 기간 내 거부(rejected): 0건")
    return "\n".join(lines)


def render_report(ctx: ReportContext) -> str:
    if ctx.report_type not in SUPPORTED:
        raise NotImplementedError(
            f"{ctx.report_type} 보고서 템플릿은 아직 없다 (지원: {', '.join(SUPPORTED)})"
        )
    template = (TEMPLATE_DIR / f"{ctx.report_type}.md").read_text(encoding="utf-8")
    period = (
        f"{ctx.period_start:%Y-%m-%d}"
        if ctx.period_start == ctx.period_end
        else f"{ctx.period_start:%Y-%m-%d} ~ {ctx.period_end:%Y-%m-%d}"
    )
    blocks = {
        "title": f"{TITLES[ctx.report_type]} ({ctx.period_end:%Y-%m-%d})",
        "period": period,
        "generated_at": f"{ctx.generated_at:%Y-%m-%d %H:%M} UTC",
        "run_status": ctx.run.status if ctx.run else "-",
        "run_summary": _run_summary(ctx),
        "observations_table": observations_table(ctx.observations),
        "change_events": _change_events(ctx),
        "validation_queue": _validation_queue(ctx),
        "narrative": ctx.narrative.strip()
        if ctx.narrative and ctx.narrative.strip()
        else NO_NARRATIVE,
    }
    unknown = set(_PLACEHOLDER.findall(template)) - set(blocks)
    if unknown:
        raise ValueError(f"템플릿에 알 수 없는 자리표시자: {sorted(unknown)}")
    return _PLACEHOLDER.sub(lambda m: blocks[m.group(1)], template)


__all__ = ["SUPPORTED", "format_value", "observations_table", "render_report"]
