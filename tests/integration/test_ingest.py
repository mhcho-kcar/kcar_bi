"""저장 계층 통합 테스트: 픽스처(tests/fixtures/validator/cases.json)의 합성 데이터 → ingest → DB 상태 확인.

TEST_DATABASE_URL(마이그레이션 적용된 PostgreSQL) 이 있을 때만 실행한다. 각 테스트는 롤백된다.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from autobi.core.config import AppConfig, ValidationConfig, load_config, load_validation_config
from autobi.processing.validator import ObservationInput
from autobi.storage.db import ingest_observation, register_definition, sync_reference_data
from autobi.storage.db.models import IngestRejection, Observation, ValidationIssue

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(URL is None, reason="TEST_DATABASE_URL 미설정")

BASES = json.loads(
    (Path(__file__).parents[1] / "fixtures" / "validator" / "cases.json").read_text(
        encoding="utf-8"
    )
)["bases"]
TODAY = date(2026, 3, 31)


@pytest.fixture(scope="module")
def app() -> AppConfig:
    return load_config()


@pytest.fixture(scope="module")
def vcfg() -> ValidationConfig:
    return load_validation_config()


@pytest.fixture()
def session(app: AppConfig) -> Iterator[Session]:
    assert URL
    engine = create_engine(URL)
    with engine.connect() as conn:
        tx = conn.begin()
        s = Session(conn, join_transaction_mode="create_savepoint")
        sync_reference_data(s, app)
        register_definition(
            s, definition_id="kcar_revenue_consolidated", metric_id="revenue",
            definition_text="연결 재무제표 매출액", period_type="year", comparable_group="financial_statement",
        )  # fmt: skip
        register_definition(
            s, definition_id="kcar_revenue_quarter", metric_id="revenue",
            definition_text="분기 매출액", period_type="quarter", comparable_group="financial_statement",
        )  # fmt: skip
        yield s
        s.close()
        tx.rollback()
    engine.dispose()


def make(base: str = "revenue", **patch: Any) -> ObservationInput:
    return ObservationInput.model_validate({**BASES[base], **patch})


def ingest(s: Session, o: ObservationInput, app: AppConfig, v: ValidationConfig):  # type: ignore[no-untyped-def]
    return ingest_observation(s, o, app=app, vcfg=v, today=TODAY)


def count(s: Session, model: Any) -> int:
    return s.scalar(select(func.count()).select_from(model)) or 0


def test_valid_record_is_stored_as_passed(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    out = ingest(session, make(), app, vcfg)
    assert (out.kind, out.status, out.version) == ("stored", "passed", 1)
    row = session.get(Observation, out.observation_id)
    assert row is not None and row.validation_status == "passed"


def test_same_input_twice_is_duplicate(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    ingest(session, make(), app, vcfg)
    out = ingest(session, make(), app, vcfg)
    assert out.kind == "duplicate"
    assert count(session, Observation) == 1


def test_changed_value_same_source_adds_new_version_and_supersedes(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    first = ingest(session, make(), app, vcfg)
    second = ingest(session, make(value="1100000000", change_reason="정정 공시"), app, vcfg)
    assert (second.kind, second.version, second.superseded_id) == (
        "stored",
        2,
        first.observation_id,
    )
    old = session.get(Observation, first.observation_id)
    new = session.get(Observation, second.observation_id)
    assert old is not None and new is not None
    assert old.validation_status == "superseded"
    assert new.supersedes_id == old.observation_id and new.change_reason == "정정 공시"
    assert old.value != new.value  # 이전 값은 보존된다


def test_rejected_goes_to_rejection_log_not_observation(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    out = ingest(session, make(source_locator=None), app, vcfg)
    assert out.kind == "rejected"
    assert count(session, Observation) == 0
    rej = session.scalars(select(IngestRejection)).one()
    assert rej.rule_ids == ["V-001"] and rej.source_id == "opendart"
    assert rej.payload["company_id"] == "kcar"


def test_rejected_unit_is_not_stored(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    out = ingest(session, make(unit="억원"), app, vcfg)
    assert out.kind == "rejected" and [v.rule_id for v in out.violations] == ["V-003"]


def test_unregistered_definition_is_rejected(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    out = ingest(session, make(definition_id="never_registered"), app, vcfg)
    assert out.kind == "rejected" and out.violations[-1].rule_id == "STORE-001"
    assert count(session, Observation) == 0


def test_other_source_with_different_value_is_conflict(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    ingest(session, make(), app, vcfg)
    out = ingest(session, make(source_id="ir_kcar", value="900000000"), app, vcfg)
    assert (out.kind, out.status) == ("stored", "conflict")
    issue = session.scalars(select(ValidationIssue)).one()
    assert issue.rule_id == "V-009" and issue.severity == "high"
    # 기존 값은 그대로 유지된다 (충돌 해소는 supervisor/사람의 몫)
    assert count(session, Observation) == 2


def test_other_source_same_value_is_not_conflict(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    ingest(session, make(), app, vcfg)
    out = ingest(session, make(source_id="ir_kcar"), app, vcfg)
    assert out.status == "passed"


def test_quarters_not_summing_to_year_is_warning(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    quarters = [("2025-01-01", "2025-03-31"), ("2025-04-01", "2025-06-30"),
                ("2025-07-01", "2025-09-30"), ("2025-10-01", "2025-12-31")]  # fmt: skip
    for a, b in quarters:
        out = ingest(
            session,
            make(period_type="quarter", period_start=a, period_end=b, as_of_date=b,
                 definition_id="kcar_revenue_quarter", value="100000000", source_id="kama"),
            app, vcfg,
        )  # fmt: skip
        assert out.status == "passed"
    # (kama: V-015 신선도 허용 일수가 충분한 소스 — 이 테스트는 V-008 만 본다)
    # 연간 값은 분기 정의가 아닌 연간 정의지만 같은 정의 키로 분기를 찾으므로 분기 정의로 등록해 비교한다
    year = ingest(
        session,
        make(definition_id="kcar_revenue_quarter", period_type="year", source_id="kama"),
        app,
        vcfg,
    )
    assert year.status == "warning"
    assert session.scalars(select(ValidationIssue)).one().rule_id == "V-008"


def test_value_not_disclosed_is_stored_without_value(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    out = ingest(session, make(value=None, availability_status="not_disclosed"), app, vcfg)
    assert out.kind == "stored"
    row = session.get(Observation, out.observation_id)
    assert row is not None and row.value is None and row.availability_status == "not_disclosed"


def test_stored_rows_stay_append_only_through_session(
    session: Session, app: AppConfig, vcfg: ValidationConfig
) -> None:
    out = ingest(session, make(), app, vcfg)
    sp = session.begin_nested()
    with pytest.raises(DBAPIError, match="append-only"):
        session.execute(
            text("UPDATE observation SET value = 1 WHERE observation_id = :i"),
            {"i": out.observation_id},
        )
    sp.rollback()
