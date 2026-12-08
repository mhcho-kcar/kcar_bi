"""run_controller 의 입출력 모델. 수집기·LLM 은 여기 정의된 인터페이스에 꽂는다(아직 구현체 없음)."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Literal


class TaskError(Exception):
    """task 핸들러가 던지는 오류. code 는 §3.12 접두사 체계(NET_*, RATE_*, ACCESS_* ...)를 따른다."""

    def __init__(self, code: str, message: str = "") -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


@dataclass(frozen=True)
class TaskContext:
    run_id: uuid.UUID
    task_id: uuid.UUID
    task_name: str
    attempt: int
    source_id: str | None
    company_id: str | None


@dataclass(frozen=True)
class TaskResult:
    # unchanged: 콘텐츠 해시가 직전과 같아 이후 단계를 생략 (§2.6)
    status: Literal["succeeded", "unchanged"] = "succeeded"


TaskHandler = Callable[[TaskContext], TaskResult]


@dataclass(frozen=True)
class TaskDef:
    """실행 가능한 task 정의. name 은 config/schedules.yaml 의 tasks[] 이름과 같아야 한다."""

    name: str
    handler: TaskHandler
    source_id: str | None = None
    company_id: str | None = None
    depends_on: tuple[str, ...] = ()


@dataclass(frozen=True)
class RunContext:
    run_id: uuid.UUID
    run_type: str


@dataclass
class RunHooks:
    """collect 이후 단계(처리·분석·검수·발행)의 연결 지점. 기본값은 아무것도 하지 않는다."""

    process: Callable[[RunContext], bool] | None = None  # True 면 변화 이벤트 존재 → analyzing
    analyze: Callable[[RunContext], None] | None = None
    review: Callable[[RunContext], bool] | None = None  # True 면 차단 항목 존재 → needs_human
    publish: Callable[[RunContext], bool] | None = None  # True 면 경고 있음


@dataclass
class RunOutcome:
    run_id: uuid.UUID | None
    status: str  # run 상태, 또는 락 때문에 시작하지 않았으면 "skipped_locked"
    task_status: dict[str, str] = field(default_factory=dict)
    not_created: list[tuple[str, str]] = field(default_factory=list)  # (task 이름, 사유)
    error: str | None = None
