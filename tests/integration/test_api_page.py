"""기업 실적 화면/API 통합 테스트: 합성 데이터를 ingest 한 뒤 HTTP 로 조회한다. TEST_DATABASE_URL 필요."""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from autobi.api.app import create_app, get_app_config, get_session_factory
from autobi.core.config import AppConfig, ValidationConfig, load_config, load_validation_config
from autobi.processing.validator import ObservationInput
from autobi.storage.db import ingest_observation, register_definition, sync_reference_data

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(URL is None, reason="TEST_DATABASE_URL 미설정")

BASES = json.loads(
    (Path(__file__).parents[1] / "fixtures" / "validator" / "cases.json").read_text(
        encoding="utf-8"
    )
)["bases"]


@pytest.fixture()
def env() -> Iterator[tuple[TestClient, sessionmaker[Session], AppConfig, ValidationConfig]]:
    assert URL
    app_cfg, vcfg = load_config(), load_validation_config()
    engine = create_engine(URL)
    with engine.connect() as conn:
        tx = conn.begin()
        sf = sessionmaker(
            bind=conn, expire_on_commit=False, join_transaction_mode="create_savepoint"
        )
        with sf() as s:
            sync_reference_data(s, app_cfg)
            register_definition(s, definition_id="kcar_revenue_consolidated", metric_id="revenue",
                                definition_text="합성 정의", period_type="year", comparable_group="financial_statement")  # fmt: skip
            s.commit()
        api = create_app()
        api.dependency_overrides[get_session_factory] = lambda: sf
        api.dependency_overrides[get_app_config] = lambda: app_cfg
        yield TestClient(api), sf, app_cfg, vcfg
        tx.rollback()
    engine.dispose()


def put(
    sf: sessionmaker[Session],
    app_cfg: AppConfig,
    vcfg: ValidationConfig,
    base: str = "revenue",
    **patch: Any,
) -> None:
    with sf() as s:
        out = ingest_observation(
            s,
            ObservationInput.model_validate({**BASES[base], **patch}),
            app=app_cfg,
            vcfg=vcfg,
            today=date(2026, 3, 31),
        )
        assert out.kind == "stored", out.violations
        s.commit()


def test_empty_db_shows_empty_state(
    env: tuple[TestClient, sessionmaker[Session], AppConfig, ValidationConfig],
) -> None:
    client, *_ = env
    r = client.get("/")
    assert r.status_code == 200 and "표시할 기업 실적 데이터가 없습니다" in r.text
    assert client.get("/api/corp-perf").json() == []
    assert client.get("/healthz").json() == {"status": "ok"}


def test_page_and_api_show_value_source_and_asof(
    env: tuple[TestClient, sessionmaker[Session], AppConfig, ValidationConfig],
) -> None:
    client, sf, app_cfg, vcfg = env
    put(sf, app_cfg, vcfg)
    html = client.get("/").text
    assert "케이카" in html and "매출액" in html and "1,000,000,000 KRW" in html
    assert "2025-12-31" in html  # 기준일
    assert 'href="https://example.test/doc/1"' in html and "table 2, row 3" in html
    data = client.get("/api/corp-perf").json()
    assert len(data) == 1
    assert data[0]["source_id"] == "opendart" and data[0]["as_of_date"] == "2025-12-31"
    assert (
        data[0]["source_url"] == "https://example.test/doc/1"
        and data[0]["data_nature"] == "official"
    )


def test_only_corp_perf_domain_is_listed(
    env: tuple[TestClient, sessionmaker[Session], AppConfig, ValidationConfig],
) -> None:
    client, sf, app_cfg, vcfg = env
    put(sf, app_cfg, vcfg)
    put(sf, app_cfg, vcfg, company_id="market", domain="market", metric_id="transfer_registrations", unit="count",
        value="100", definition_id="kcar_revenue_consolidated", period_type="year")  # fmt: skip
    ids = {r["company_id"] for r in client.get("/api/corp-perf").json()}
    assert ids == {"kcar"}


def test_superseded_values_are_hidden_and_new_version_shown(
    env: tuple[TestClient, sessionmaker[Session], AppConfig, ValidationConfig],
) -> None:
    client, sf, app_cfg, vcfg = env
    put(sf, app_cfg, vcfg)
    put(sf, app_cfg, vcfg, value="1100000000", change_reason="정정 공시")
    data = client.get("/api/corp-perf").json()
    assert [(d["version"], d["value"]) for d in data] == [(2, "1100000000.000000")]
    assert "(v2)" in client.get("/").text


def test_conflict_is_flagged_not_hidden(
    env: tuple[TestClient, sessionmaker[Session], AppConfig, ValidationConfig],
) -> None:
    client, sf, app_cfg, vcfg = env
    put(sf, app_cfg, vcfg)
    put(sf, app_cfg, vcfg, source_id="ir_kcar", value="900000000")
    html = client.get("/").text
    assert "충돌(검증 중)" in html and "ir_kcar" in html and "opendart" in html


def test_filters(
    env: tuple[TestClient, sessionmaker[Session], AppConfig, ValidationConfig],
) -> None:
    client, sf, app_cfg, vcfg = env
    put(sf, app_cfg, vcfg)
    assert len(client.get("/api/corp-perf", params={"company": "kcar"}).json()) == 1
    assert client.get("/api/corp-perf", params={"company": "encar"}).json() == []
    assert client.get("/api/corp-perf", params={"metric": "net_income"}).json() == []
    assert "표시할 기업 실적 데이터가 없습니다" in client.get("/", params={"company": "encar"}).text
