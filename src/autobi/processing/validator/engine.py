"""검증 엔진. 규칙을 실행하고 config/validation.yaml 의 on_violation 으로 최종 상태를 결정한다."""

from __future__ import annotations

from autobi.core.config import ValidationConfig

from .models import ObservationInput, ValidationContext, ValidationResult, Violation
from .rules import RECORD_RULES

_PRIORITY = ("rejected", "conflict", "warning")


def validate(
    obs: ObservationInput, ctx: ValidationContext, cfg: ValidationConfig
) -> ValidationResult:
    violations: list[Violation] = []
    for rule_id, check in RECORD_RULES.items():
        for detail in check(obs, ctx, cfg.params):
            violations.append(Violation(rule_id, cfg.action(rule_id), detail))

    actions = {v.action for v in violations}
    for status in _PRIORITY:
        if status in actions:
            return ValidationResult(status, violations)  # type: ignore[arg-type]
    return ValidationResult("passed", violations)
