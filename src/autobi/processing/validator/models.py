"""검증기 입출력 모델. 검증기는 순수 함수이며 DB 에 접근하지 않는다.

DB 에서 읽어야 하는 정보(직전 값, 충돌 후보 등)는 호출 측(저장 계층)이 ValidationContext 로 넘긴다.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from autobi.core.config import Metric, ViolationAction

Status = Literal["passed", "warning", "conflict", "rejected"]


class ObservationInput(BaseModel):
    """수집·파싱 결과. 필수 필드가 비어 있을 수 있으므로 전부 선택 필드로 두고 V-001 이 검사한다."""

    model_config = ConfigDict(extra="forbid")

    company_id: str | None = None
    business_model: str | None = None
    domain: str | None = None
    metric_id: str | None = None
    definition_id: str | None = None
    value: Decimal | None = None
    unit: str | None = None
    period_type: str | None = None
    period_start: date | None = None
    period_end: date | None = None
    as_of_date: date | None = None
    published_at: datetime | None = None
    collected_at: datetime | None = None
    source_id: str | None = None
    doc_id: str | None = None
    source_url: str | None = None
    source_locator: str | None = None
    collection_method: str | None = None
    data_nature: str | None = None
    availability_status: str | None = None
    estimation_method: str | None = None
    estimation_inputs: dict[str, Any] | None = None
    numerator_def: str | None = None
    denominator_def: str | None = None
    change_reason: str | None = None
    # V-013: 원본에서 이 값이 어떤 라벨(예: delisted)이었는지. 파서가 채운다.
    source_label: str | None = None


@dataclass(frozen=True)
class ConflictingValue:
    source_id: str
    value: Decimal
    observation_id: str | None = None


@dataclass
class ValidationContext:
    metric: Metric | None
    registered_source_ids: set[str]
    allowed_units: set[str]
    today: date
    source_refresh_cycle: str | None = None
    # 직전 기간의 passed/manual_verified 값 (V-007)
    previous_value: Decimal | None = None
    # 같은 (company, metric, definition, period)에 대해 다른 출처가 가진 값 (V-009)
    other_source_values: list[ConflictingValue] = field(default_factory=list)
    # V-008: 같은 기업·기간의 관련 지표 값 (예: operating_income, revenue)
    related_values: dict[str, Decimal] = field(default_factory=dict)
    # V-008: year 값일 때 같은 해의 분기 값들 (4개 모두 있을 때만 비교)
    quarter_values: list[Decimal] = field(default_factory=list)
    # metric_definition.period_type (V-005 보조)
    definition_period_type: str | None = None


@dataclass(frozen=True)
class Violation:
    rule_id: str
    action: ViolationAction
    detail: str


@dataclass
class ValidationResult:
    status: Status
    violations: list[Violation]

    @property
    def rule_ids(self) -> list[str]:
        return [v.rule_id for v in self.violations]
