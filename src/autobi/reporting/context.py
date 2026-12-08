"""보고서 입력 모델. 코드가 DB 에서 조립한 값만 담는다(LLM 서술은 narrative 한 곳뿐)."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

ReportType = Literal["daily", "weekly", "monthly", "quarterly", "adhoc"]


class ObservationRow(BaseModel):
    company_id: str
    company_name: str
    metric_id: str
    metric_name: str
    value: Decimal | None
    unit: str
    availability_status: str
    period_type: str
    period_start: date
    period_end: date
    as_of_date: date
    data_nature: str
    reliability_grade: str | None = None
    validation_status: str
    source_id: str
    source_url: str
    source_locator: str
    definition_id: str
    version: int


class ChangeEventRow(BaseModel):
    event_type: str
    company_id: str | None
    severity: str
    detected_at: datetime


class RunSummary(BaseModel):
    run_id: str
    run_type: str
    status: str
    task_status: dict[str, str] = Field(default_factory=dict)
    not_created: list[tuple[str, str]] = Field(default_factory=list)
    error: str | None = None


class ValidationQueue(BaseModel):
    open_conflict: int = 0
    open_warning: int = 0
    rejected_in_period: dict[str, int] = Field(default_factory=dict)  # rule_id -> 건수


class ReportContext(BaseModel):
    report_type: ReportType
    period_start: date
    period_end: date
    generated_at: datetime
    run: RunSummary | None = None
    observations: list[ObservationRow] = Field(default_factory=list)
    change_events: list[ChangeEventRow] = Field(default_factory=list)
    validation_queue: ValidationQueue = Field(default_factory=ValidationQueue)
    # report-writer 의 서술(섹션 키 → Markdown). None/빈 값이면 "AI 분석 지연" 안내를 표시한다.
    narrative: str | None = None
