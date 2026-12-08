"""설정(config/*.yaml) → DB 마스터 테이블 동기화. 멱등(여러 번 실행해도 같은 결과)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from autobi.core.config import AppConfig

from .models import Company, CompanyBusinessModel, Metric, MetricDefinition, Source


def sync_reference_data(session: Session, cfg: AppConfig) -> None:
    for c in cfg.companies:
        session.merge(
            Company(
                company_id=c.company_id,
                name_ko=c.names["ko"],
                name_en=c.names.get("en"),
                region=c.region,
                listed=c.listed,
                parent_company=c.parent,
                phase=c.phase,
            )
        )
        session.flush()
        for bm in c.business_models:
            session.merge(CompanyBusinessModel(company_id=c.company_id, business_model=bm))
    for m in cfg.metrics:
        session.merge(
            Metric(metric_id=m.metric_id, domain=m.domain, name_ko=m.name_ko, unit_default=m.unit)
        )
    for s in cfg.sources:
        session.merge(
            Source(
                source_id=s.source_id,
                tier=s.tier,
                access_method=s.access_method,
                tos_status=s.tos_status,
                cost_type=s.cost_type,
                reliability_grade=s.reliability_grade,
                status=s.status,
            )
        )
    session.flush()
    for d in cfg.metric_definitions:
        session.merge(
            MetricDefinition(
                definition_id=d.definition_id,
                metric_id=d.metric_id,
                definition_text=d.definition_text,
                period_type=d.period_type,
                comparable_group=d.comparable_group,
                numerator_def=d.numerator_def,
                denominator_def=d.denominator_def,
            )
        )
    session.flush()


def register_definition(
    session: Session,
    *,
    definition_id: str,
    metric_id: str,
    definition_text: str,
    period_type: str,
    comparable_group: str,
    numerator_def: str | None = None,
    denominator_def: str | None = None,
) -> None:
    """지표 정의 등록. 기업이 발표한 정의 원문을 definition_text 에 그대로 넣는다."""
    session.merge(
        MetricDefinition(
            definition_id=definition_id,
            metric_id=metric_id,
            definition_text=definition_text,
            period_type=period_type,
            comparable_group=comparable_group,
            numerator_def=numerator_def,
            denominator_def=denominator_def,
        )
    )
    session.flush()
