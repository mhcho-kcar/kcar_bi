from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from autobi.api.app import render_page
from autobi.reporting.context import ObservationRow, ReportContext, RunSummary, ValidationQueue
from autobi.reporting.render_report import NO_NARRATIVE, format_value, render_report

NOW = datetime(2026, 12, 8, 6, 0, tzinfo=UTC)


def row(**over: object) -> ObservationRow:
    base: dict[str, object] = dict(
        company_id="kcar", company_name="케이카", metric_id="revenue", metric_name="매출액",
        value=Decimal("1234567890"), unit="KRW", availability_status="available", period_type="year",
        period_start=date(2025, 1, 1), period_end=date(2025, 12, 31), as_of_date=date(2025, 12, 31),
        data_nature="official", reliability_grade="A", validation_status="passed", source_id="opendart",
        source_url="https://example.test/doc/1", source_locator="table 2, row 3",
        definition_id="dart_cfs_revenue_year", version=1,
    )  # fmt: skip
    base.update(over)
    return ObservationRow.model_validate(base)


def ctx(**over: object) -> ReportContext:
    base: dict[str, object] = dict(
        report_type="daily",
        period_start=date(2026, 12, 8),
        period_end=date(2026, 12, 8),
        generated_at=NOW,
    )
    base.update(over)
    return ReportContext.model_validate(base)


def test_format_value_is_exact_not_rounded() -> None:
    assert format_value(row()) == "1,234,567,890 KRW"
    assert format_value(row(value=Decimal("5.200000"), unit="percent")) == "5.2 percent"
    assert format_value(row(value=None, availability_status="not_disclosed")) == "미공개"
    assert format_value(row(value=None, availability_status="not_collectable")) == "수집 불가"


def test_report_shows_source_asof_and_nature_for_every_number() -> None:
    md = render_report(ctx(observations=[row()]))
    line = next(x for x in md.splitlines() if x.startswith("| 케이카"))
    assert "1,234,567,890 KRW" in line
    assert "2025-12-31" in line  # 기준일
    assert "공식" in line and "| A |" in line
    assert "[opendart](https://example.test/doc/1) table 2, row 3" in line


def test_report_flags_conflict_and_warning_and_versions() -> None:
    md = render_report(
        ctx(
            observations=[
                row(validation_status="conflict"),
                row(validation_status="warning", version=2, source_id="kama"),
            ]
        )
    )
    assert "⛔ 충돌(검증 중)" in md and "⚠ 경고" in md and "(v2)" in md


def test_report_without_narrative_says_so_and_has_no_invented_text() -> None:
    md = render_report(ctx())
    assert NO_NARRATIVE in md
    assert "해당 기간에 신규·갱신된 관측값이 없습니다" in md
    assert "감지된 변화 이벤트가 없습니다" in md


def test_report_includes_narrative_when_given() -> None:
    assert "요약 문단" in render_report(ctx(narrative="요약 문단"))


def test_report_run_summary_lists_not_created_tasks() -> None:
    run = RunSummary(run_id="r1", run_type="daily", status="completed_with_warnings",
                     task_status={"a": "succeeded", "b": "failed"}, not_created=[("c", "소스 자동 수집 불가")])  # fmt: skip
    md = render_report(
        ctx(
            run=run,
            validation_queue=ValidationQueue(open_conflict=2, rejected_in_period={"V-003": 1}),
        )
    )
    assert "failed 1건" in md and "`b`" in md and "`c`: 소스 자동 수집 불가" in md
    assert "충돌(conflict) 대기: 2건" in md and "V-003 1건" in md


def test_pipe_and_newline_in_text_do_not_break_table() -> None:
    md = render_report(ctx(observations=[row(source_locator="a|b\nc")]))
    line = next(x for x in md.splitlines() if x.startswith("| 케이카"))
    assert "a\\|b c" in line


def test_non_daily_report_is_not_supported_yet() -> None:
    with pytest.raises(NotImplementedError):
        render_report(ctx(report_type="weekly"))


def test_page_shows_source_and_asof_columns() -> None:
    html = render_page([row()], [("kcar", "케이카")], [("revenue", "매출액")], None, None, NOW)
    assert "<th>기준일</th>" in html and "<th>출처</th>" in html
    assert "2025-12-31" in html
    assert 'href="https://example.test/doc/1"' in html and 'rel="noopener noreferrer"' in html
    assert "table 2, row 3" in html and "1,234,567,890 KRW" in html


def test_page_escapes_html_and_blocks_unsafe_links() -> None:
    evil = row(
        source_locator="<script>alert(1)</script>",
        source_url="javascript:alert(1)",
        company_name="<b>x</b>",
    )
    html = render_page([evil], [], [], None, None, NOW)
    assert "<script>alert" not in html and "&lt;script&gt;" in html
    assert "javascript:" not in html  # 링크로 만들지 않는다
    assert "&lt;b&gt;x&lt;/b&gt;" in html


def test_page_empty_state_is_honest() -> None:
    html = render_page([], [("kcar", "케이카")], [], "kcar", None, NOW)
    assert "표시할 기업 실적 데이터가 없습니다" in html
    assert '<option value="kcar" selected>' in html
