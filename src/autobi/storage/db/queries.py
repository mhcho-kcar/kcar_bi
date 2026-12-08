"""읽기 전용 조회. 화면·보고서가 같은 조회 로직을 쓰도록 한 곳에 둔다(계산 로직 중복 금지)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from autobi.core.config import AppConfig
from autobi.reporting.context import ObservationRow

from .models import Company, Metric, Observation

# 화면에 보여줄 수 있는 상태. superseded(정정으로 대체됨)·rejected·duplicate 는 제외한다.
VISIBLE_STATUSES = ("passed", "warning", "conflict", "manual_verified")


def fetch_observation_rows(
    session: Session,
    app: AppConfig,
    *,
    domain: str | None = None,
    company_id: str | None = None,
    metric_id: str | None = None,
    collected_from: datetime | None = None,
    collected_to: datetime | None = None,
    statuses: Sequence[str] = VISIBLE_STATUSES,
    limit: int = 1000,
) -> list[ObservationRow]:
    grade = {s.source_id: s.reliability_grade for s in app.sources}
    q = (
        select(Observation, Company.name_ko, Metric.name_ko)
        .join(Metric, Metric.metric_id == Observation.metric_id)
        .outerjoin(Company, Company.company_id == Observation.company_id)
        .where(Observation.validation_status.in_(statuses))
        .order_by(
            Observation.company_id,
            Observation.metric_id,
            Observation.period_start.desc(),
            Observation.source_id,
        )
        .limit(limit)
    )
    if domain:
        q = q.where(Observation.domain == domain)
    if company_id:
        q = q.where(Observation.company_id == company_id)
    if metric_id:
        q = q.where(Observation.metric_id == metric_id)
    if collected_from:
        q = q.where(Observation.collected_at >= collected_from)
    if collected_to:
        q = q.where(Observation.collected_at < collected_to)

    rows: list[ObservationRow] = []
    for o, company_name, metric_name in session.execute(q).all():
        rows.append(
            ObservationRow(
                company_id=o.company_id,
                company_name=company_name
                or ("시장 전체" if o.company_id == "market" else o.company_id),
                metric_id=o.metric_id,
                metric_name=metric_name,
                value=o.value,
                unit=o.unit,
                availability_status=o.availability_status,
                period_type=o.period_type,
                period_start=o.period_start,
                period_end=o.period_end,
                as_of_date=o.as_of_date,
                data_nature=o.data_nature,
                reliability_grade=grade.get(o.source_id),
                validation_status=o.validation_status,
                source_id=o.source_id,
                source_url=o.source_url,
                source_locator=o.source_locator,
                definition_id=o.definition_id,
                version=o.version,
            )
        )
    return rows
