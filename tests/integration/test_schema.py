"""DB 스키마 제약 검증. TEST_DATABASE_URL(마이그레이션 적용된 PostgreSQL) 이 있을 때만 실행한다."""

from __future__ import annotations

import os
import uuid
from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Any

import pytest
from sqlalchemy import Connection, create_engine, text
from sqlalchemy.exc import DBAPIError

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(URL is None, reason="TEST_DATABASE_URL 미설정")


@pytest.fixture()
def conn() -> Iterator[Connection]:
    assert URL
    engine = create_engine(URL)
    with engine.connect() as c:
        tx = c.begin()
        c.execute(
            text(
                "INSERT INTO source (source_id,tier,access_method,cost_type,reliability_grade)"
                " VALUES ('s1',1,'api','free','A')"
            )
        )
        c.execute(text("INSERT INTO metric VALUES ('revenue','corp_perf','매출액','KRW')"))
        c.execute(
            text(
                "INSERT INTO metric_definition (definition_id,metric_id,definition_text,"
                "period_type,comparable_group) VALUES ('d1','revenue','연결 매출','year','fs')"
            )
        )
        yield c
        tx.rollback()
    engine.dispose()


def _obs(**over: Any) -> dict[str, Any]:
    base: dict[str, Any] = dict(
        observation_id=uuid.uuid4(),
        company_id="kcar",
        business_model="direct_sales",
        domain="corp_perf",
        metric_id="revenue",
        definition_id="d1",
        value=100,
        unit="KRW",
        period_type="year",
        period_start=date(2025, 1, 1),
        period_end=date(2025, 12, 31),
        as_of_date=date(2025, 12, 31),
        published_at=datetime(2026, 3, 1, tzinfo=UTC),
        collected_at=datetime(2026, 3, 2, tzinfo=UTC),
        source_id="s1",
        source_url="https://x",
        source_locator="p.1 table 2",
        collection_method="api",
        data_nature="official",
        estimation_method=None,
        estimation_inputs=None,
        availability_status="available",
        version=1,
    )
    base.update(over)
    return base


COLS = (
    "observation_id,company_id,business_model,domain,metric_id,definition_id,value,unit,"
    "period_type,period_start,period_end,as_of_date,published_at,collected_at,source_id,"
    "source_url,source_locator,collection_method,data_nature,estimation_method,"
    "estimation_inputs,availability_status,version"
)


def _insert(c: Connection, **over: Any) -> uuid.UUID:
    row = _obs(**over)
    names = COLS.split(",")
    c.execute(
        text(f"INSERT INTO observation ({COLS}) VALUES ({','.join(':' + n for n in names)})"), row
    )
    return row["observation_id"]  # type: ignore[no-any-return]


def _rejected(c: Connection, **over: Any) -> None:
    sp = c.begin_nested()
    with pytest.raises(DBAPIError):
        _insert(c, **over)
    sp.rollback()


def test_valid_observation_inserts(conn: Connection) -> None:
    _insert(conn)


def test_missing_source_locator_rejected(conn: Connection) -> None:
    _rejected(conn, source_locator=None)


def test_unknown_data_nature_rejected(conn: Connection) -> None:
    _rejected(conn, data_nature="guess")


def test_estimated_requires_method(conn: Connection) -> None:  # V-011
    _rejected(conn, data_nature="estimated")


def test_period_order(conn: Connection) -> None:  # V-004
    _rejected(conn, period_start=date(2026, 1, 1), period_end=date(2025, 1, 1))


def test_null_value_requires_unavailable_status(conn: Connection) -> None:
    _rejected(conn, value=None, availability_status="available")
    _insert(conn, value=None, availability_status="not_disclosed")


def test_natural_key_version_unique(conn: Connection) -> None:
    _insert(conn)
    _rejected(conn)
    _insert(conn, version=2)


def test_append_only(conn: Connection) -> None:
    oid = _insert(conn)
    conn.execute(
        text("UPDATE observation SET validation_status='passed' WHERE observation_id=:i"),
        {"i": oid},
    )
    sp = conn.begin_nested()
    with pytest.raises(DBAPIError, match="append-only"):
        conn.execute(text("UPDATE observation SET value=999 WHERE observation_id=:i"), {"i": oid})
    sp.rollback()
    sp = conn.begin_nested()
    with pytest.raises(DBAPIError, match="append-only"):
        conn.execute(text("DELETE FROM observation WHERE observation_id=:i"), {"i": oid})
    sp.rollback()
