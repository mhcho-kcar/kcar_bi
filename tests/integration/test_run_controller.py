"""run_controller 통합 테스트. 수집기 대신 가짜 핸들러를 쓴다. TEST_DATABASE_URL 이 있을 때만 실행."""

from __future__ import annotations

import os
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from autobi.core.config import AppConfig, RunPolicy, load_config, load_run_policy
from autobi.orchestration.run_controller import (
    RunController,
    RunHooks,
    TaskContext,
    TaskDef,
    TaskError,
    TaskResult,
)
from autobi.storage.db import sync_reference_data
from autobi.storage.db.models import Run, Source, Task

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(URL is None, reason="TEST_DATABASE_URL 미설정")

NOW = datetime(2026, 12, 8, 6, 0, tzinfo=UTC)


@pytest.fixture(scope="module")
def policy() -> RunPolicy:
    return load_run_policy()


@pytest.fixture()
def sf() -> Iterator[sessionmaker[Session]]:
    assert URL
    engine = create_engine(URL)
    with engine.connect() as conn:
        tx = conn.begin()
        factory = sessionmaker(
            bind=conn, expire_on_commit=False, join_transaction_mode="create_savepoint"
        )
        with factory() as s:
            sync_reference_data(s, load_config())
            s.commit()
        yield factory
        tx.rollback()
    engine.dispose()


def verified_app(*source_ids: str) -> AppConfig:
    """지정한 소스만 실사 완료(verified/allowed/robots 확인)로 바꾼 설정."""
    app = load_config()
    app.sources = [
        s.model_copy(
            update={
                "status": "verified",
                "tos_status": "allowed",
                "robots_checked_at": "2026-12-08",
            }
        )
        if s.source_id in source_ids
        else s
        for s in app.sources
    ]
    return app


def ctl(
    sf: sessionmaker[Session], app: AppConfig, policy: RunPolicy, sleeps: list[float] | None = None
) -> RunController:
    return RunController(
        sf,
        app,
        policy,
        sleep=(sleeps.append if sleeps is not None else (lambda _: None)),
        now=lambda: NOW,
    )


def ok(_: TaskContext) -> TaskResult:
    return TaskResult()


def failing(code: str):  # type: ignore[no-untyped-def]
    def h(_: TaskContext) -> TaskResult:
        raise TaskError(code, "boom")

    return h


def task_rows(sf: sessionmaker[Session], run_id: uuid.UUID) -> dict[str, Task]:
    with sf() as s:
        return {t.task_type: t for t in s.scalars(select(Task).where(Task.run_id == run_id)).all()}


def test_nothing_runs_while_all_sources_unverified(
    sf: sessionmaker[Session], policy: RunPolicy
) -> None:
    """실사 전(unverified)에는 task 가 만들어지지 않는다 — 수집 게이트."""
    called: list[str] = []
    tasks = [
        TaskDef("collect_news", lambda c: called.append("x") or TaskResult(), source_id="news_rss")
    ]
    out = ctl(sf, load_config(), policy).execute("daily", tasks)
    assert called == []
    assert out.status == "completed_with_warnings" and out.task_status == {}
    reasons = dict(out.not_created)
    assert "자동 수집 불가" in reasons["collect_news"]
    assert reasons["collect_press_release"] == "구현체 없음"
    assert task_rows(sf, out.run_id) == {}  # type: ignore[arg-type]


def test_success_path_completes(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss")
    out = ctl(sf, app, policy).execute("daily", [TaskDef("collect_news", ok, source_id="news_rss")])
    t = task_rows(sf, out.run_id)["collect_news"]  # type: ignore[arg-type]
    assert t.status == "succeeded" and t.attempt == 1 and t.ended_at is not None
    assert out.status == "completed_with_warnings"  # 다른 task(구현체 없음)가 있어 부분 실행
    with sf() as s:
        run = s.get(Run, out.run_id)
        assert (
            run is not None and run.status == "completed_with_warnings" and run.ended_at is not None
        )


def test_full_completion_when_every_scheduled_task_exists(
    sf: sessionmaker[Session], policy: RunPolicy
) -> None:
    app = verified_app("opendart")
    out = ctl(sf, app, policy).execute(
        "disclosure_watch", [TaskDef("check_opendart_disclosures", ok, source_id="opendart")]
    )
    assert out.status == "completed" and out.not_created == []


def test_partial_failure_keeps_run_going(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss", "site_kcar")
    tasks = [
        TaskDef("collect_news", ok, source_id="news_rss"),
        TaskDef("collect_service_pages", failing("PARSE_FIELD"), source_id="site_kcar"),
    ]
    out = ctl(sf, app, policy).execute("daily", tasks)
    assert out.task_status == {"collect_news": "succeeded", "collect_service_pages": "failed"}
    assert out.status == "completed_with_warnings"
    t = task_rows(sf, out.run_id)["collect_service_pages"]  # type: ignore[arg-type]
    assert t.error_code == "PARSE_FIELD" and t.attempt == 1  # 재시도 없음


def test_all_tasks_failed_fails_the_run(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss")
    out = ctl(sf, app, policy).execute(
        "daily", [TaskDef("collect_news", failing("PARSE_X"), source_id="news_rss")]
    )
    assert out.status == "failed" and out.error == "모든 task 가 실패"


def test_network_error_retries_with_backoff(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss")
    calls = {"n": 0}

    def flaky(c: TaskContext) -> TaskResult:
        calls["n"] += 1
        if calls["n"] < 3:
            raise TaskError("NET_TIMEOUT", "t/o")
        return TaskResult()

    sleeps: list[float] = []
    out = ctl(sf, app, policy, sleeps).execute(
        "daily", [TaskDef("collect_news", flaky, source_id="news_rss")]
    )
    assert sleeps == [60, 300]
    t = task_rows(sf, out.run_id)["collect_news"]  # type: ignore[arg-type]
    assert t.status == "succeeded" and t.attempt == 3


def test_network_retries_exhausted(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss")
    sleeps: list[float] = []
    out = ctl(sf, app, policy, sleeps).execute(
        "daily", [TaskDef("collect_news", failing("NET_5XX"), source_id="news_rss")]
    )
    assert sleeps == [60, 300, 900]
    t = task_rows(sf, out.run_id)["collect_news"]  # type: ignore[arg-type]
    assert t.status == "failed" and t.attempt == 4 and t.error_code == "NET_5XX"


def test_rate_limit_is_not_retried(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss")
    sleeps: list[float] = []
    out = ctl(sf, app, policy, sleeps).execute(
        "daily", [TaskDef("collect_news", failing("RATE_429"), source_id="news_rss")]
    )
    assert sleeps == []
    assert task_rows(sf, out.run_id)["collect_news"].attempt == 1  # type: ignore[arg-type]


def test_access_denied_pauses_source_and_skips_rest(
    sf: sessionmaker[Session], policy: RunPolicy
) -> None:
    app = verified_app("site_kcar")
    tasks = [
        TaskDef("collect_service_pages", failing("ACCESS_403"), source_id="site_kcar"),
        TaskDef("detect_changes", ok, source_id="site_kcar", depends_on=()),
    ]
    out = ctl(sf, app, policy).execute("daily", tasks)
    assert out.task_status["collect_service_pages"] == "failed"
    assert out.task_status["detect_changes"] == "skipped"
    with sf() as s:
        assert s.get(Source, "site_kcar").status == "paused"  # type: ignore[union-attr]
    # 다음 run 에서는 paused 소스라 task 가 만들어지지 않는다 (우회 금지)
    again = ctl(sf, app, policy).execute("daily", tasks)
    assert dict(again.not_created)["collect_service_pages"].endswith("paused 상태")


def test_infra_error_aborts_run(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss", "site_kcar")
    tasks = [
        TaskDef("collect_news", failing("INFRA_STORAGE"), source_id="news_rss"),
        TaskDef("collect_service_pages", ok, source_id="site_kcar"),
    ]
    out = ctl(sf, app, policy).execute("daily", tasks)
    assert out.status == "failed" and "INFRA" in (out.error or "")
    assert out.task_status["collect_service_pages"] == "skipped"


def test_dependency_failure_skips_dependents(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("news_rss")
    tasks = [
        TaskDef("collect_news", failing("PARSE_X"), source_id="news_rss"),
        TaskDef("process", ok, depends_on=("collect_news",)),
        TaskDef("collect_press_release", ok),
    ]
    out = ctl(sf, app, policy).execute("daily", tasks)
    assert out.task_status["process"] == "skipped"
    assert out.task_status["collect_press_release"] == "succeeded"


def test_dependency_cycle_is_a_config_error(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    tasks = [
        TaskDef("collect_news", ok, depends_on=("process",)),
        TaskDef("process", ok, depends_on=("collect_news",)),
    ]
    out = ctl(sf, load_config(), policy).execute("daily", tasks)
    assert out.status == "failed" and "순환" in (out.error or "")


def test_unknown_run_type_raises(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    with pytest.raises(ValueError, match="schedules.yaml"):
        ctl(sf, load_config(), policy).execute("hourly")


def test_same_run_type_is_locked_while_active(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    with sf() as s:
        s.add(Run(run_type="daily", status="collecting", started_at=NOW - timedelta(minutes=5)))
        s.commit()
    out = ctl(sf, load_config(), policy).execute("daily")
    assert out.status == "skipped_locked" and out.run_id is None
    # 다른 run_type 은 영향 없음
    assert ctl(sf, load_config(), policy).execute("weekly").status != "skipped_locked"


def test_stale_run_is_failed_and_new_run_starts(
    sf: sessionmaker[Session], policy: RunPolicy
) -> None:
    with sf() as s:
        old = Run(
            run_type="daily",
            status="collecting",
            started_at=NOW - timedelta(minutes=policy.stale_run_minutes + 1),
        )
        s.add(old)
        s.commit()
        old_id = old.run_id
    out = ctl(sf, load_config(), policy).execute("daily")
    assert out.status != "skipped_locked"
    with sf() as s:
        stale = s.get(Run, old_id)
        assert stale is not None and stale.status == "failed" and "stale" in (stale.error or "")


def test_review_block_goes_to_needs_human_then_approve(
    sf: sessionmaker[Session], policy: RunPolicy
) -> None:
    app = verified_app("news_rss")
    seen: list[str] = []
    hooks = RunHooks(
        process=lambda c: True,
        analyze=lambda c: seen.append("analyze"),
        review=lambda c: True,
        publish=lambda c: seen.append("publish") or False,
    )
    c = ctl(sf, app, policy)
    out = c.execute("daily", [TaskDef("collect_news", ok, source_id="news_rss")], hooks)
    assert out.status == "needs_human" and seen == ["analyze"]
    done = c.approve(out.run_id, hooks)  # type: ignore[arg-type]
    assert seen == ["analyze", "publish"]
    assert done.status == "completed_with_warnings"  # 구현체 없는 task 가 있어 부분 실행


def test_unchanged_tasks_skip_analysis(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    app = verified_app("opendart")
    seen: list[str] = []
    hooks = RunHooks(process=lambda c: False, analyze=lambda c: seen.append("analyze"))
    out = ctl(sf, app, policy).execute(
        "disclosure_watch",
        [
            TaskDef(
                "check_opendart_disclosures",
                lambda c: TaskResult("unchanged"),
                source_id="opendart",
            )
        ],
        hooks,
    )
    assert out.status == "completed" and seen == []


def test_hook_exception_fails_run(sf: sessionmaker[Session], policy: RunPolicy) -> None:
    def boom(c):  # type: ignore[no-untyped-def]
        raise RuntimeError("처리 단계 버그")

    out = ctl(sf, load_config(), policy).execute("disclosure_watch", [], RunHooks(process=boom))
    assert out.status == "failed" and "RuntimeError" in (out.error or "")
