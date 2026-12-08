"""run 상태 전이표 (설계서 §2.5.1). 전이 규칙은 코드가 강제한다."""

from __future__ import annotations

TERMINAL = frozenset({"completed", "completed_with_warnings", "failed"})

ALLOWED: dict[str, frozenset[str]] = {
    "created": frozenset({"planning"}),
    "planning": frozenset({"collecting", "failed"}),
    "collecting": frozenset({"processing", "failed"}),
    "processing": frozenset({"analyzing", "publishing", "failed"}),
    "analyzing": frozenset({"reviewing", "failed"}),
    "reviewing": frozenset({"publishing", "needs_human", "failed"}),
    "needs_human": frozenset({"publishing", "failed"}),
    "publishing": frozenset({"completed", "completed_with_warnings", "failed"}),
    "completed": frozenset(),
    "completed_with_warnings": frozenset(),
    "failed": frozenset(),
}


class InvalidTransitionError(ValueError):
    pass


def check_transition(current: str, new: str) -> None:
    if new not in ALLOWED.get(current, frozenset()):
        raise InvalidTransitionError(f"허용되지 않는 run 상태 전이: {current} -> {new}")
