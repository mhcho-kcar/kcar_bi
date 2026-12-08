"""Phase 1 DB 모델 (설계서 §3.7, §2.9). 구현 코드가 아니라 스키마 정의다.

제외(Phase 2·3): feature, feature_status, page_target, page_snapshot, ux_change,
voc_label, planning_proposal. content_item 의 embedding(pgvector)도 제외.

observation 은 append-only 다. 값 정정은 새 version 행을 추가하고 이전 행을
validation_status='superseded' 로 바꾼다. DELETE 와 validation_status 외 컬럼의 UPDATE 는
마이그레이션이 만드는 DB 트리거가 차단한다.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, check_in

JsonType = JSON().with_variant(JSONB(), "postgresql")

# ---- 상태·분류 값 (CLAUDE.md §4.3, 설계서 §1.7, §2.5, §2.9.1) ----
VALIDATION_STATUSES = (
    "staged", "duplicate", "pending", "passed", "warning",
    "conflict", "rejected", "manual_verified", "superseded",
)  # fmt: skip
DATA_NATURES = ("official", "third_party", "observed", "estimated")
COLLECTION_METHODS = ("api", "file", "scrape", "capture", "manual", "llm_extract")
AVAILABILITY_STATUSES = ("available", "not_disclosed", "not_collectable", "needs_check")
PERIOD_TYPES = ("month", "quarter", "year", "cumulative", "point")
BUSINESS_MODELS = (
    "direct_sales", "listing_marketplace", "auction", "p2p",
    "certified_pre_owned", "sell_my_car", "community", "other",
)  # fmt: skip
TOS_STATUSES = ("allowed", "restricted", "unknown", "forbidden")
SOURCE_STATUSES = ("unverified", "verified", "paused")
RUN_STATUSES = (
    "created", "planning", "collecting", "processing", "analyzing", "reviewing",
    "needs_human", "publishing", "completed", "completed_with_warnings", "failed",
)  # fmt: skip
TASK_STATUSES = ("pending", "running", "succeeded", "failed", "skipped", "unchanged")
SEVERITIES = ("info", "low", "medium", "high")
INSIGHT_KINDS = ("fact", "analysis", "hypothesis")


def _uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


def _created_at() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


# ---------------------------------------------------------------- 마스터 ----
class Company(Base):
    __tablename__ = "company"

    company_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name_ko: Mapped[str] = mapped_column(String(128), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(128))
    region: Mapped[str] = mapped_column(String(8), nullable=False)
    listed: Mapped[bool | None] = mapped_column(Boolean)
    parent_company: Mapped[str | None] = mapped_column(String(64))
    phase: Mapped[int] = mapped_column(Integer, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")


class CompanyBusinessModel(Base):
    __tablename__ = "company_business_model"
    __table_args__ = (CheckConstraint(check_in("business_model", BUSINESS_MODELS), name="bm"),)

    company_id: Mapped[str] = mapped_column(ForeignKey("company.company_id"), primary_key=True)
    business_model: Mapped[str] = mapped_column(String(32), primary_key=True)
    valid_from: Mapped[date | None] = mapped_column(Date)
    valid_to: Mapped[date | None] = mapped_column(Date)


class Metric(Base):
    __tablename__ = "metric"

    metric_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    domain: Mapped[str] = mapped_column(String(32), nullable=False)
    name_ko: Mapped[str] = mapped_column(String(128), nullable=False)
    unit_default: Mapped[str] = mapped_column(String(16), nullable=False)


class MetricDefinition(Base):
    """기업·출처별 지표 정의. 원문 정의를 그대로 저장하고 comparable_group 으로 비교 가능성을 판단한다."""

    __tablename__ = "metric_definition"
    __table_args__ = (CheckConstraint(check_in("period_type", PERIOD_TYPES), name="period_type"),)

    definition_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    metric_id: Mapped[str] = mapped_column(ForeignKey("metric.metric_id"), nullable=False)
    definition_text: Mapped[str] = mapped_column(Text, nullable=False)
    period_type: Mapped[str] = mapped_column(String(16), nullable=False)
    comparable_group: Mapped[str] = mapped_column(String(64), nullable=False)
    numerator_def: Mapped[str | None] = mapped_column(Text)
    denominator_def: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _created_at()


class Source(Base):
    """소스 카탈로그 (config/sources.yaml 동기화)."""

    __tablename__ = "source"
    __table_args__ = (
        CheckConstraint(check_in("tos_status", TOS_STATUSES), name="tos_status"),
        CheckConstraint(check_in("status", SOURCE_STATUSES), name="status"),
        CheckConstraint(check_in("reliability_grade", ("A", "B", "C")), name="grade"),
    )

    source_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    tier: Mapped[int] = mapped_column(Integer, nullable=False)
    access_method: Mapped[str] = mapped_column(String(32), nullable=False)
    tos_status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="unknown")
    robots_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cost_type: Mapped[str] = mapped_column(String(16), nullable=False)
    reliability_grade: Mapped[str] = mapped_column(String(1), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="unverified")


# ---------------------------------------------------------------- 실행 원장 ----
class Run(Base):
    __tablename__ = "run"
    __table_args__ = (CheckConstraint(check_in("status", RUN_STATUSES), name="status"),)

    run_id: Mapped[uuid.UUID] = _uuid_pk()
    run_type: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, server_default="created")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error: Mapped[str | None] = mapped_column(Text)
    # 계획 단계에서 만들지 않은 task 와 사유 [[이름, 사유], ...] (예: 소스 미실사, 구현체 없음)
    plan_notes: Mapped[list[Any] | None] = mapped_column(JsonType)
    created_at: Mapped[datetime] = _created_at()


class Task(Base):
    __tablename__ = "task"
    __table_args__ = (CheckConstraint(check_in("status", TASK_STATUSES), name="status"),)

    task_id: Mapped[uuid.UUID] = _uuid_pk()
    run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("run.run_id"), nullable=False, index=True)
    task_type: Mapped[str] = mapped_column(String(64), nullable=False)
    source_id: Mapped[str | None] = mapped_column(ForeignKey("source.source_id"))
    company_id: Mapped[str | None] = mapped_column(ForeignKey("company.company_id"))
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="pending")
    attempt: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_code: Mapped[str | None] = mapped_column(String(32))  # NET_*, RATE_*, ACCESS_* ...
    error: Mapped[str | None] = mapped_column(Text)


class LlmCall(Base):
    """모든 LLM 호출 원장 (§3.4.3). 동일 input_hash + prompt_version 은 캐시 재사용."""

    __tablename__ = "llm_call"
    __table_args__ = (
        Index("ix_llm_call_input_hash_prompt_version", "input_hash", "prompt_version"),
    )

    call_id: Mapped[uuid.UUID] = _uuid_pk()
    task_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("task.task_id"), index=True)
    role: Mapped[str] = mapped_column(String(64), nullable=False)
    model: Mapped[str] = mapped_column(String(128), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(32), nullable=False)
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    tokens_in: Mapped[int | None] = mapped_column(Integer)
    tokens_out: Mapped[int | None] = mapped_column(Integer)
    cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    schema_ok: Mapped[bool | None] = mapped_column(Boolean)
    cache_hit: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    created_at: Mapped[datetime] = _created_at()


# ---------------------------------------------------------------- 수집물 ----
class RawDocument(Base):
    __tablename__ = "raw_document"
    __table_args__ = (Index("ix_raw_document_source_id_content_hash", "source_id", "content_hash"),)

    doc_id: Mapped[uuid.UUID] = _uuid_pk()
    source_id: Mapped[str] = mapped_column(ForeignKey("source.source_id"), nullable=False)
    task_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("task.task_id"))
    url: Mapped[str] = mapped_column(Text, nullable=False)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)  # 정규화 본문 해시
    storage_key: Mapped[str | None] = mapped_column(Text)
    ttl_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # 저작권 콘텐츠 TTL
    mime: Mapped[str | None] = mapped_column(String(128))


class ContentItem(Base):
    """기사·공지·정책 페이지 단위 텍스트. 뉴스는 제목·URL·발행일·자체 요약만 저장한다."""

    __tablename__ = "content_item"

    item_id: Mapped[uuid.UUID] = _uuid_pk()
    doc_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("raw_document.doc_id"), index=True)
    item_type: Mapped[str] = mapped_column(String(32), nullable=False)
    company_ids: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    title: Mapped[str | None] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text)  # 자체 요약
    masked_text_ref: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _created_at()


# ---------------------------------------------------------------- 관측 ----
class Observation(Base):
    __tablename__ = "observation"
    __table_args__ = (
        CheckConstraint(
            check_in("validation_status", VALIDATION_STATUSES), name="validation_status"
        ),
        CheckConstraint(check_in("data_nature", DATA_NATURES), name="data_nature"),
        CheckConstraint(
            check_in("collection_method", COLLECTION_METHODS), name="collection_method"
        ),
        CheckConstraint(
            check_in("availability_status", AVAILABILITY_STATUSES), name="availability_status"
        ),
        CheckConstraint(check_in("period_type", PERIOD_TYPES), name="period_type"),
        CheckConstraint(check_in("business_model", BUSINESS_MODELS), name="business_model"),
        CheckConstraint("period_start <= period_end", name="period_order"),  # V-004
        CheckConstraint("version >= 1", name="version_positive"),
        # 값이 없으면 사유(availability_status)가 available 이 아니어야 한다 (수집 불가 데이터는 값을 만들지 않는다)
        CheckConstraint(
            "(value IS NOT NULL) OR (availability_status <> 'available')",
            name="value_or_unavailable",
        ),
        # V-011: 추정치는 산식·근거 필수
        CheckConstraint(
            "data_nature <> 'estimated' OR (estimation_method IS NOT NULL "
            "AND estimation_inputs IS NOT NULL)",
            name="estimated_requires_method",
        ),
        # V-013 보조: LLM 추출은 원문 위치 필수는 source_locator NOT NULL 로 이미 보장
        UniqueConstraint(
            "company_id",
            "metric_id",
            "definition_id",
            "period_type",
            "period_start",
            "period_end",
            "source_id",
            "version",
            name="natural_key_version",
        ),  # fmt: skip
        Index("ix_observation_metric_company_period", "metric_id", "company_id", "period_start"),
        Index("ix_observation_validation_status", "validation_status"),
    )

    observation_id: Mapped[uuid.UUID] = _uuid_pk()
    # 시장 지표는 company_id='market'. 의사 기업이라 FK 를 걸지 않는다.
    company_id: Mapped[str] = mapped_column(String(64), nullable=False)
    business_model: Mapped[str] = mapped_column(String(32), nullable=False)
    domain: Mapped[str] = mapped_column(String(32), nullable=False)
    metric_id: Mapped[str] = mapped_column(ForeignKey("metric.metric_id"), nullable=False)
    definition_id: Mapped[str] = mapped_column(
        ForeignKey("metric_definition.definition_id"), nullable=False
    )
    value: Mapped[Decimal | None] = mapped_column(Numeric(28, 6))
    unit: Mapped[str] = mapped_column(String(16), nullable=False)
    period_type: Mapped[str] = mapped_column(String(16), nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    as_of_date: Mapped[date] = mapped_column(Date, nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    source_id: Mapped[str] = mapped_column(ForeignKey("source.source_id"), nullable=False)
    doc_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("raw_document.doc_id"))
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    source_locator: Mapped[str] = mapped_column(Text, nullable=False)
    collection_method: Mapped[str] = mapped_column(String(16), nullable=False)
    data_nature: Mapped[str] = mapped_column(String(16), nullable=False)
    validation_status: Mapped[str] = mapped_column(
        String(16), nullable=False, server_default="pending"
    )
    estimation_method: Mapped[str | None] = mapped_column(Text)
    estimation_inputs: Mapped[dict[str, Any] | None] = mapped_column(JsonType)
    numerator_def: Mapped[str | None] = mapped_column(Text)  # market_share 등 (V-012)
    denominator_def: Mapped[str | None] = mapped_column(Text)
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")
    supersedes_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("observation.observation_id")
    )
    change_reason: Mapped[str | None] = mapped_column(Text)
    availability_status: Mapped[str] = mapped_column(
        String(24), nullable=False, server_default="available"
    )
    created_at: Mapped[datetime] = _created_at()


class IngestRejection(Base):
    """validator 가 rejected 로 판정한 입력의 기록 (설계서 §2.8.2, §2.10).

    필수 메타데이터가 없는 레코드는 observation 에 저장할 수 없으므로 원본 payload 를 여기 보관한다.
    소스 품질 점수 산정과 파서 수정 근거로 사용한다.
    """

    __tablename__ = "ingest_rejection"

    rejection_id: Mapped[uuid.UUID] = _uuid_pk()
    source_id: Mapped[str | None] = mapped_column(
        String(64), index=True
    )  # 입력 값 그대로 (FK 없음)
    task_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("task.task_id"))
    rule_ids: Mapped[list[str]] = mapped_column(JsonType, nullable=False)
    details: Mapped[list[Any]] = mapped_column(JsonType, nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JsonType, nullable=False)
    created_at: Mapped[datetime] = _created_at()


class ValidationIssue(Base):
    __tablename__ = "validation_issue"
    __table_args__ = (CheckConstraint(check_in("severity", SEVERITIES), name="severity"),)

    issue_id: Mapped[uuid.UUID] = _uuid_pk()
    observation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("observation.observation_id"), nullable=False, index=True
    )
    rule_id: Mapped[str] = mapped_column(String(16), nullable=False)  # V-001 ~
    severity: Mapped[str] = mapped_column(String(8), nullable=False)
    detail: Mapped[str | None] = mapped_column(Text)
    resolution: Mapped[str | None] = mapped_column(String(32))
    resolved_by: Mapped[str | None] = mapped_column(String(64))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = _created_at()


class ChangeEvent(Base):
    __tablename__ = "change_event"
    __table_args__ = (CheckConstraint(check_in("severity", SEVERITIES), name="severity"),)

    event_id: Mapped[uuid.UUID] = _uuid_pk()
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    company_id: Mapped[str | None] = mapped_column(String(64), index=True)
    severity: Mapped[str] = mapped_column(String(8), nullable=False)
    observation_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("observation.observation_id")
    )
    item_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("content_item.item_id"))
    ref_ids: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


# ---------------------------------------------------------------- 해석·보고 ----
class Insight(Base):
    """LLM 해석. facts / analysis / hypotheses 를 필드로 분리한다 (Golden Rule 6)."""

    __tablename__ = "insight"

    insight_id: Mapped[uuid.UUID] = _uuid_pk()
    role: Mapped[str] = mapped_column(String(64), nullable=False)
    call_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("llm_call.call_id"))
    facts: Mapped[list[Any]] = mapped_column(JsonType, nullable=False, default=list)
    analysis: Mapped[list[Any]] = mapped_column(JsonType, nullable=False, default=list)
    hypotheses: Mapped[list[Any]] = mapped_column(JsonType, nullable=False, default=list)
    prompt_version: Mapped[str] = mapped_column(String(32), nullable=False)
    guard_status: Mapped[str] = mapped_column(String(16), nullable=False)  # output_guard 결과
    created_at: Mapped[datetime] = _created_at()


class InsightEvidence(Base):
    __tablename__ = "insight_evidence"
    __table_args__ = (
        CheckConstraint(
            check_in("evidence_type", ("observation", "change_event", "content_item")),
            name="evidence_type",
        ),
    )

    insight_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("insight.insight_id"), primary_key=True
    )
    evidence_type: Mapped[str] = mapped_column(String(16), primary_key=True)
    evidence_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)


class Report(Base):
    __tablename__ = "report"

    report_id: Mapped[uuid.UUID] = _uuid_pk()
    run_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("run.run_id"))
    report_type: Mapped[str] = mapped_column(String(16), nullable=False)
    period_start: Mapped[date | None] = mapped_column(Date)
    period_end: Mapped[date | None] = mapped_column(Date)
    file_key: Mapped[str | None] = mapped_column(Text)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = _created_at()


class ReportItem(Base):
    __tablename__ = "report_item"

    item_id: Mapped[uuid.UUID] = _uuid_pk()
    report_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("report.report_id"), nullable=False, index=True
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    ref_type: Mapped[str] = mapped_column(String(16), nullable=False)
    ref_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)


class UserFeedback(Base):
    __tablename__ = "user_feedback"
    __table_args__ = (CheckConstraint("rating BETWEEN 1 AND 5", name="rating"),)

    feedback_id: Mapped[uuid.UUID] = _uuid_pk()
    target_type: Mapped[str] = mapped_column(String(16), nullable=False)
    target_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _created_at()
