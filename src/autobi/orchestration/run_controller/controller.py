"""run_controller: run/task 생성, DAG 실행, 상태 전이, 재시도, 중복 실행 방지 (설계서 §2.4, §2.5, §2.10).

비즈니스 판단은 하지 않는다. 수집·처리·분석은 TaskDef 핸들러와 RunHooks 로 주입받는다.
이 스켈레톤에는 수집기·LLM 이 연결되어 있지 않다.

전제 [가정]: 스케줄러가 한 번에 한 프로세스로 run 을 시작한다. 중복 실행 방지는 DB 의 비종료 run 조회로
하며, 동시에 두 프로세스가 시작하는 경쟁 상태는 막지 못한다(단일 VM 전제).
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from autobi.core.config import AppConfig, RunPolicy, Schedule
from autobi.core.logging import log_event
from autobi.storage.db.models import Run, Source, Task

from .models import (
    RunContext,
    RunHooks,
    RunOutcome,
    TaskContext,
    TaskDef,
    TaskError,
)
from .states import TERMINAL, check_transition

_DONE_OK = ("succeeded", "unchanged")


class PlanError(ValueError):
    """설정 오류(순환 의존, 정의되지 않은 의존 task 등). run 은 planning 에서 failed 가 된다."""


def _utcnow() -> datetime:
    return datetime.now(UTC)


class RunController:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        app: AppConfig,
        policy: RunPolicy,
        *,
        sleep: Callable[[float], None] = time.sleep,
        now: Callable[[], datetime] = _utcnow,
    ) -> None:
        self._sf = session_factory
        self._app = app
        self._policy = policy
        self._sleep = sleep
        self._now = now

    # ------------------------------------------------------------------ 공개 API
    def execute(
        self,
        run_type: str,
        tasks: Sequence[TaskDef] = (),
        hooks: RunHooks | None = None,
    ) -> RunOutcome:
        hooks = hooks or RunHooks()
        schedule = self._schedule(run_type)

        with self._sf() as s:
            self._fail_stale_runs(s, run_type)
            if self._active_run(s, run_type) is not None:
                s.commit()
                log_event(
                    "warning", "동일 run_type 실행 중이라 건너뜀", stage="trigger", error_code=None
                )
                return RunOutcome(run_id=None, status="skipped_locked")
            run = Run(run_type=run_type, status="created", started_at=self._now())
            s.add(run)
            s.commit()
            run_id = run.run_id

        out = RunOutcome(run_id=run_id, status="created")
        ctx = RunContext(run_id, run_type)
        try:
            self._go(run_id, "planning")
            plan, out.not_created = self._plan(run_id, schedule, tasks)
            self._go(run_id, "collecting")
            aborted = self._collect(run_id, plan, out)
            if aborted:
                return self._finish(run_id, out, "failed", "INFRA 오류로 run 중단")
            statuses = list(out.task_status.values())
            if statuses and not any(st in _DONE_OK for st in statuses):
                return self._finish(run_id, out, "failed", "모든 task 가 실패")
            self._go(run_id, "processing")
            has_changes = hooks.process(ctx) if hooks.process else False
            if not has_changes:
                self._go(run_id, "publishing")
            else:
                self._go(run_id, "analyzing")
                if hooks.analyze:
                    hooks.analyze(ctx)
                self._go(run_id, "reviewing")
                blocked = hooks.review(ctx) if hooks.review else False
                if blocked:
                    self._go(run_id, "needs_human")
                    out.status = "needs_human"
                    return out
                self._go(run_id, "publishing")
            return self._publish(run_id, out, hooks, ctx)
        except PlanError as e:
            return self._finish(run_id, out, "failed", f"설정 오류: {e}")
        except Exception as e:  # 예상 못 한 오류도 run 을 failed 로 남긴다
            return self._finish(run_id, out, "failed", f"{type(e).__name__}: {e}")

    def approve(self, run_id: uuid.UUID, hooks: RunHooks | None = None) -> RunOutcome:
        """needs_human 상태의 run 을 사람이 승인해 발행 단계로 보낸다."""
        hooks = hooks or RunHooks()
        with self._sf() as s:
            run = s.get(Run, run_id)
            if run is None:
                raise KeyError(run_id)
            check_transition(run.status, "publishing")
            run_type = run.run_type
            tasks = s.scalars(select(Task).where(Task.run_id == run_id)).all()
            out = RunOutcome(
                run_id,
                run.status,
                {t.task_type: t.status for t in tasks},
                not_created=[(n, r) for n, r in (run.plan_notes or [])],
            )
        self._go(run_id, "publishing")
        return self._publish(run_id, out, hooks, RunContext(run_id, run_type))

    # ------------------------------------------------------------------ 내부: 단계
    def _schedule(self, run_type: str) -> Schedule:
        for sc in self._app.schedules:
            if sc.run_type == run_type:
                return sc
        raise ValueError(f"schedules.yaml 에 없는 run_type: {run_type!r}")

    def _go(self, run_id: uuid.UUID, new: str) -> None:
        with self._sf() as s:
            run = s.get(Run, run_id)
            assert run is not None
            check_transition(run.status, new)
            run.status = new
            if new in TERMINAL:
                run.ended_at = self._now()
            s.commit()
        log_event("info", f"run -> {new}", run_id=run_id, stage=new)

    def _finish(
        self, run_id: uuid.UUID, out: RunOutcome, status: str, error: str | None
    ) -> RunOutcome:
        with self._sf() as s:
            run = s.get(Run, run_id)
            assert run is not None
            if run.status not in TERMINAL:
                # 어느 단계에서든 failed 로 갈 수 있다(created 는 planning 을 거쳐야 하므로 직접 기록)
                run.status = status
                run.ended_at = self._now()
            run.error = error
            s.commit()
        out.status, out.error = status, error
        log_event("error" if status == "failed" else "info", f"run 종료: {status}", run_id=run_id,
                  stage=status, error_code=None)  # fmt: skip
        return out

    def _publish(
        self, run_id: uuid.UUID, out: RunOutcome, hooks: RunHooks, ctx: RunContext
    ) -> RunOutcome:
        warn = hooks.publish(ctx) if hooks.publish else False
        partial = any(st in ("failed", "skipped") for st in out.task_status.values()) or bool(
            out.not_created
        )
        final = "completed_with_warnings" if (warn or partial) else "completed"
        self._go(run_id, final)
        out.status = final
        return out

    # ------------------------------------------------------------------ 내부: 계획
    def _plan(
        self, run_id: uuid.UUID, schedule: Schedule, tasks: Sequence[TaskDef]
    ) -> tuple[list[TaskDef], list[tuple[str, str]]]:
        by_name = {t.name: t for t in tasks}
        not_created: list[tuple[str, str]] = []
        selected: list[TaskDef] = []
        with self._sf() as s:
            for name in schedule.tasks:
                t = by_name.get(name)
                if t is None:
                    not_created.append((name, "구현체 없음"))
                    continue
                reason = self._gate(s, t)
                if reason:
                    not_created.append((name, reason))
                    continue
                selected.append(t)
        for t in selected:
            for dep in t.depends_on:
                if dep not in {x.name for x in selected}:
                    # 의존 task 가 만들어지지 않았다 → 이 task 도 만들지 않는다
                    not_created.append((t.name, f"의존 task 없음: {dep}"))
        selected = [
            t for t in selected if all(d in {x.name for x in selected} for d in t.depends_on)
        ]
        ordered = self._toposort(selected)
        with self._sf() as s:
            for t in ordered:
                s.add(
                    Task(
                        run_id=run_id,
                        task_type=t.name,
                        source_id=t.source_id,
                        company_id=t.company_id,
                        status="pending",
                    )  # fmt: skip
                )
            s.commit()
        with self._sf() as s:
            run = s.get(Run, run_id)
            assert run is not None
            run.plan_notes = [[n, r] for n, r in not_created]
            s.commit()
        for name, reason in not_created:
            log_event("warning", f"task 미생성: {name} ({reason})", run_id=run_id, stage="planning")
        return ordered, not_created

    def _gate(self, s: Session, t: TaskDef) -> str | None:
        """소스가 자동 수집 가능한 상태가 아니면 task 를 만들지 않는다 (CLAUDE.md Golden Rule 3)."""
        if t.source_id is None:
            return None
        src = next((x for x in self._app.sources if x.source_id == t.source_id), None)
        if src is None:
            return f"등록되지 않은 소스: {t.source_id}"
        if not src.auto_collect_allowed:
            return f"소스 {t.source_id} 자동 수집 불가 (status={src.status}, tos_status={src.tos_status})"
        row = s.get(Source, t.source_id)
        if row is not None and row.status == "paused":
            return f"소스 {t.source_id} 가 paused 상태"
        return None

    @staticmethod
    def _toposort(tasks: Sequence[TaskDef]) -> list[TaskDef]:
        remaining = {t.name: t for t in tasks}
        done: set[str] = set()
        ordered: list[TaskDef] = []
        while remaining:
            ready = [t for t in remaining.values() if all(d in done for d in t.depends_on)]
            if not ready:
                raise PlanError(f"task 의존성에 순환이 있다: {sorted(remaining)}")
            for t in ready:
                ordered.append(t)
                done.add(t.name)
                del remaining[t.name]
        return ordered

    # ------------------------------------------------------------------ 내부: 수집 실행
    def _collect(self, run_id: uuid.UUID, plan: Sequence[TaskDef], out: RunOutcome) -> bool:
        """task 를 순서대로 실행한다. INFRA 오류로 run 을 중단해야 하면 True."""
        paused: set[str] = set()
        with self._sf() as s:
            rows = {
                t.task_type: t.task_id
                for t in s.scalars(select(Task).where(Task.run_id == run_id)).all()
            }
        for t in plan:
            task_id = rows[t.name]
            failed_dep = next(
                (d for d in t.depends_on if out.task_status.get(d) not in _DONE_OK), None
            )
            if failed_dep is not None:
                self._set_task(task_id, "skipped", None, f"선행 task {failed_dep} 가 성공하지 못함")
                out.task_status[t.name] = "skipped"
                continue
            if t.source_id in paused:
                self._set_task(
                    task_id, "skipped", None, f"소스 {t.source_id} 가 이번 run 에서 paused"
                )
                out.task_status[t.name] = "skipped"
                continue
            status, code, action = self._run_task(run_id, task_id, t)
            out.task_status[t.name] = status
            if action == "pause_source" and t.source_id:
                paused.add(t.source_id)
                self._pause_source(t.source_id)
            if action == "abort_run":
                for rest in plan[plan.index(t) + 1 :]:
                    self._set_task(rows[rest.name], "skipped", None, "INFRA 오류로 run 중단")
                    out.task_status[rest.name] = "skipped"
                return True
        return False

    def _run_task(
        self, run_id: uuid.UUID, task_id: uuid.UUID, t: TaskDef
    ) -> tuple[str, str | None, str | None]:
        backoff = list(self._policy.retry.backoff_seconds)
        attempt = 0
        while True:
            attempt += 1
            started = time.monotonic()
            self._set_task(task_id, "running", None, None, attempt=attempt, started=True)
            try:
                res = t.handler(
                    TaskContext(run_id, task_id, t.name, attempt, t.source_id, t.company_id)
                )
            except TaskError as e:
                action = self._policy.action_for(e.code)
                log_event("warning", f"task 실패: {e.message}", run_id=run_id, task_id=task_id,
                          source_id=t.source_id, company_id=t.company_id, stage="collecting",
                          error_code=e.code, duration_ms=int((time.monotonic() - started) * 1000))  # fmt: skip
                if action == "retry" and backoff:
                    self._sleep(backoff.pop(0))
                    continue
                self._set_task(task_id, "failed", e.code, e.message)
                return "failed", e.code, action
            except Exception as e:  # 핸들러 버그: 재시도하지 않고 실패 처리
                self._set_task(task_id, "failed", "INFRA_UNEXPECTED", f"{type(e).__name__}: {e}")
                return "failed", "INFRA_UNEXPECTED", "fail"
            self._set_task(task_id, res.status, None, None)
            log_event("info", "task 완료", run_id=run_id, task_id=task_id, source_id=t.source_id,
                      company_id=t.company_id, stage="collecting",
                      duration_ms=int((time.monotonic() - started) * 1000))  # fmt: skip
            return res.status, None, None

    def _set_task(
        self,
        task_id: uuid.UUID,
        status: str,
        error_code: str | None,
        error: str | None,
        *,
        attempt: int | None = None,
        started: bool = False,
    ) -> None:
        with self._sf() as s:
            t = s.get(Task, task_id)
            assert t is not None
            t.status = status
            if attempt is not None:
                t.attempt = attempt
            if started and t.started_at is None:
                t.started_at = self._now()
            if status in ("succeeded", "failed", "skipped", "unchanged"):
                t.ended_at = self._now()
            t.error_code, t.error = error_code, error
            s.commit()

    def _pause_source(self, source_id: str) -> None:
        with self._sf() as s:
            row = s.get(Source, source_id)
            if row is not None:
                row.status = "paused"
            s.commit()
        log_event("critical", f"소스 {source_id} paused (접근 거부 감지, 우회 금지)", source_id=source_id,
                  stage="collecting", error_code="ACCESS_DENIED")  # fmt: skip

    # ------------------------------------------------------------------ 내부: 중복 실행 방지
    def _active_run(self, s: Session, run_type: str) -> Run | None:
        return s.scalars(
            select(Run).where(Run.run_type == run_type, Run.status.notin_(sorted(TERMINAL)))
        ).first()

    def _fail_stale_runs(self, s: Session, run_type: str) -> None:
        limit = self._now() - timedelta(minutes=self._policy.stale_run_minutes)
        for r in s.scalars(
            select(Run).where(
                Run.run_type == run_type,
                Run.status.notin_(sorted(TERMINAL)),
                Run.status != "needs_human",  # 사람 승인 대기는 stale 로 보지 않는다
                Run.started_at < limit,
            )
        ).all():
            r.status, r.ended_at, r.error = "failed", self._now(), "stale: 비정상 종료로 간주"
        s.flush()
