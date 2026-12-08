"""observation 저장 계층 (설계서 §2.5.2, §2.8, §2.9).

흐름: staged → (중복 판정) → 검증 → 저장.
  duplicate : 같은 자연키·같은 값 → 저장하지 않음
  rejected  : ingest_rejection 에만 기록 (observation 에는 저장하지 않음)
  passed/warning/conflict : observation 에 저장하고 위반은 validation_issue 에 기록
  값이 바뀐 재수집(같은 출처): 새 version 을 추가하고 이전 행을 superseded 로 표시 (UPDATE 금지)
이 모듈은 DB 읽기·쓰기만 담당하고 판정 로직은 processing/ 의 순수 함수에 위임한다.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from autobi.core.config import AppConfig, ValidationConfig
from autobi.processing.deduplicator import Decision, ExistingRow, decide
from autobi.processing.validator import (
    ConflictingValue,
    ObservationInput,
    ValidationContext,
    ValidationResult,
    Violation,
    validate,
)

from .models import IngestRejection, MetricDefinition, Observation, ValidationIssue

# 다른 출처 값과 비교하거나 직전 값으로 쓸 수 있는 상태 (superseded/rejected/duplicate 제외)
_LIVE = ("passed", "warning", "conflict", "manual_verified")
_TRUSTED = ("passed", "manual_verified")
_SEVERITY = {"warning": "medium", "conflict": "high"}
_KEY_FIELDS = (
    "company_id",
    "metric_id",
    "definition_id",
    "period_type",
    "period_start",
    "period_end",
    "source_id",
)


@dataclass
class IngestOutcome:
    kind: str  # stored | duplicate | rejected
    status: str | None = None  # stored 일 때 validation_status
    observation_id: uuid.UUID | None = None
    version: int | None = None
    superseded_id: uuid.UUID | None = None
    violations: list[Violation] = field(default_factory=list)


def _key_complete(o: ObservationInput) -> bool:
    return all(getattr(o, f) is not None for f in _KEY_FIELDS)


def _same_period(o: ObservationInput) -> list[Any]:
    return [
        Observation.company_id == o.company_id,
        Observation.metric_id == o.metric_id,
        Observation.definition_id == o.definition_id,
        Observation.period_type == o.period_type,
        Observation.period_start == o.period_start,
        Observation.period_end == o.period_end,
    ]


def _latest_same_source(session: Session, o: ObservationInput) -> Observation | None:
    return session.scalars(
        select(Observation)
        .where(*_same_period(o), Observation.source_id == o.source_id)
        .order_by(Observation.version.desc())
        .limit(1)
    ).first()


def _build_context(
    session: Session, o: ObservationInput, app: AppConfig, today: date
) -> ValidationContext:
    metric = next((m for m in app.metrics if m.metric_id == o.metric_id), None)
    source = next((s for s in app.sources if s.source_id == o.source_id), None)
    ctx = ValidationContext(
        metric=metric,
        registered_source_ids={s.source_id for s in app.sources},
        allowed_units={u for us in app.metric_units_allowed.values() for u in us},
        today=today,
        source_refresh_cycle=source.refresh_cycle if source else None,
    )
    if not _key_complete(o):
        return ctx

    definition = session.get(MetricDefinition, o.definition_id)
    ctx.definition_period_type = definition.period_type if definition else None

    # V-009: 다른 출처의 같은 키 값
    others = session.scalars(
        select(Observation).where(
            *_same_period(o),
            Observation.source_id != o.source_id,
            Observation.validation_status.in_(_LIVE),
            Observation.value.is_not(None),
        )
    ).all()
    ctx.other_source_values = [
        ConflictingValue(x.source_id, x.value, str(x.observation_id))
        for x in others
        if x.value is not None
    ]

    # V-007: 같은 출처·정의의 직전 기간 신뢰 값
    prev = session.scalars(
        select(Observation)
        .where(
            Observation.company_id == o.company_id,
            Observation.metric_id == o.metric_id,
            Observation.definition_id == o.definition_id,
            Observation.source_id == o.source_id,
            Observation.period_type == o.period_type,
            Observation.period_end < o.period_start,
            Observation.validation_status.in_(_TRUSTED),
            Observation.value.is_not(None),
        )
        .order_by(Observation.period_end.desc(), Observation.version.desc())
        .limit(1)
    ).first()
    ctx.previous_value = prev.value if prev else None

    # V-008: 영업이익률 ← 같은 기업·기간의 영업이익, 매출
    if o.metric_id == "opm":
        for mid in ("operating_income", "revenue"):
            row = session.scalars(
                select(Observation)
                .where(
                    Observation.company_id == o.company_id,
                    Observation.metric_id == mid,
                    Observation.period_type == o.period_type,
                    Observation.period_start == o.period_start,
                    Observation.period_end == o.period_end,
                    Observation.validation_status.in_(_LIVE),
                    Observation.value.is_not(None),
                )
                .order_by(Observation.version.desc())
                .limit(1)
            ).first()
            if row is not None and row.value is not None:
                ctx.related_values[mid] = row.value

    # V-008: 연간 ← 같은 해의 분기 값 (4개 모두 있을 때만)
    if o.period_type == "year":
        rows = session.scalars(
            select(Observation)
            .where(
                Observation.company_id == o.company_id,
                Observation.metric_id == o.metric_id,
                Observation.definition_id == o.definition_id,
                Observation.period_type == "quarter",
                Observation.period_start >= o.period_start,
                Observation.period_end <= o.period_end,
                Observation.validation_status.in_(_LIVE),
                Observation.value.is_not(None),
            )
            .order_by(Observation.period_start, Observation.version.desc())
        ).all()
        latest: dict[date, Decimal] = {}
        for r in rows:  # period_start 별 최신 version 만
            if r.value is not None:
                latest.setdefault(r.period_start, r.value)
        if len(latest) == 4:
            ctx.quarter_values = list(latest.values())
    return ctx


def _reject(
    session: Session, o: ObservationInput, violations: list[Violation], task_id: uuid.UUID | None
) -> IngestOutcome:
    session.add(
        IngestRejection(
            source_id=o.source_id,
            task_id=task_id,
            rule_ids=sorted({v.rule_id for v in violations}),
            details=[{"rule_id": v.rule_id, "detail": v.detail} for v in violations],
            payload=o.model_dump(mode="json"),
        )
    )
    session.flush()
    return IngestOutcome("rejected", violations=violations)


def ingest_observation(
    session: Session,
    obs: ObservationInput,
    *,
    app: AppConfig,
    vcfg: ValidationConfig,
    today: date | None = None,
    task_id: uuid.UUID | None = None,
) -> IngestOutcome:
    """한 건의 관측을 중복 판정·검증 후 저장한다. 호출 측이 트랜잭션 경계를 관리한다."""
    today = today or date.today()

    # 1) 중복 판정 (자연키가 완전할 때만)
    existing_row: Observation | None = None
    decision = Decision.NEW
    if _key_complete(obs):
        existing_row = _latest_same_source(session, obs)
        decision = decide(
            ExistingRow(
                str(existing_row.observation_id),
                existing_row.version,
                existing_row.value,
                existing_row.unit,
                existing_row.availability_status,
            )
            if existing_row
            else None,
            obs.value,
            obs.unit,
            obs.availability_status,
        )
        if decision is Decision.DUPLICATE:
            return IngestOutcome(
                "duplicate", version=existing_row.version if existing_row else None
            )

    # 2) 검증
    ctx = _build_context(session, obs, app, today)
    result: ValidationResult = validate(obs, ctx, vcfg)

    # 3) 저장 계층 참조 무결성: 지표 정의는 사전에 등록되어 있어야 한다
    violations = list(result.violations)
    status = result.status
    if status != "rejected" and ctx.definition_period_type is None:
        violations.append(
            Violation("STORE-001", "rejected", f"미등록 definition_id: {obs.definition_id!r}")
        )
        status = "rejected"
    if status == "rejected":
        return _reject(session, obs, violations, task_id)

    # 4) 저장 (append-only: 정정은 새 version + 이전 행 superseded)
    version = 1
    supersedes_id = None
    if decision is Decision.REVISION and existing_row is not None:
        version = existing_row.version + 1
        supersedes_id = existing_row.observation_id

    row = Observation(
        observation_id=uuid.uuid4(),
        company_id=obs.company_id,
        business_model=obs.business_model,
        domain=obs.domain,
        metric_id=obs.metric_id,
        definition_id=obs.definition_id,
        value=obs.value,
        unit=obs.unit,
        period_type=obs.period_type,
        period_start=obs.period_start,
        period_end=obs.period_end,
        as_of_date=obs.as_of_date,
        published_at=obs.published_at,
        collected_at=obs.collected_at,
        source_id=obs.source_id,
        doc_id=uuid.UUID(obs.doc_id) if obs.doc_id else None,
        source_url=obs.source_url,
        source_locator=obs.source_locator,
        collection_method=obs.collection_method,
        data_nature=obs.data_nature,
        validation_status=status,
        estimation_method=obs.estimation_method,
        estimation_inputs=obs.estimation_inputs,
        numerator_def=obs.numerator_def,
        denominator_def=obs.denominator_def,
        version=version,
        supersedes_id=supersedes_id,
        change_reason=(obs.change_reason or "동일 출처의 값 정정")
        if supersedes_id
        else obs.change_reason,
        availability_status=obs.availability_status,
    )
    session.add(row)
    session.flush()
    for v in violations:
        if v.action in _SEVERITY:
            session.add(
                ValidationIssue(
                    observation_id=row.observation_id,
                    rule_id=v.rule_id,
                    severity=_SEVERITY[v.action],
                    detail=v.detail,
                )
            )
    if existing_row is not None and supersedes_id is not None:
        existing_row.validation_status = "superseded"  # 트리거가 허용하는 유일한 UPDATE
    session.flush()
    return IngestOutcome(
        "stored",
        status=status,
        observation_id=row.observation_id,
        version=version,
        superseded_id=supersedes_id,
        violations=violations,
    )
