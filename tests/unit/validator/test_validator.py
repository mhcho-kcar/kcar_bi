"""validator V-001~V-015 단위 테스트. 실제 소스 대신 tests/fixtures/validator/cases.json 의 합성 데이터를 쓴다."""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from autobi.core.config import (
    AppConfig,
    ValidationConfig,
    load_config,
    load_validation_config,
)
from autobi.processing.privacy import mask_pii
from autobi.processing.validator import (
    ConflictingValue,
    ObservationInput,
    ValidationContext,
    validate,
)
from autobi.processing.validator.rules import (
    RECORD_RULES,
    definitions_comparable,
    split_by_definition,
)

FIXTURE = json.loads(
    (Path(__file__).parents[2] / "fixtures" / "validator" / "cases.json").read_text(
        encoding="utf-8"
    )
)
TODAY = date(2026, 3, 31)


@pytest.fixture(scope="module")
def app() -> AppConfig:
    return load_config()


@pytest.fixture(scope="module")
def vcfg() -> ValidationConfig:
    return load_validation_config()


def _build(case: dict[str, Any], app: AppConfig) -> tuple[ObservationInput, ValidationContext]:
    data = {**FIXTURE["bases"][case["base"]], **case.get("patch", {})}
    obs = ObservationInput.model_validate(data)
    ctx_in = case.get("ctx", {})
    metric = next((m for m in app.metrics if m.metric_id == obs.metric_id), None)
    if metric is not None and "change_threshold" in ctx_in:
        metric = metric.model_copy(update={"change_threshold": ctx_in["change_threshold"]})
    ctx = ValidationContext(
        metric=metric,
        registered_source_ids={s.source_id for s in app.sources},
        allowed_units={u for us in app.metric_units_allowed.values() for u in us},
        today=TODAY,
        source_refresh_cycle=ctx_in.get("refresh_cycle"),
        previous_value=Decimal(ctx_in["previous_value"]) if "previous_value" in ctx_in else None,
        other_source_values=[
            ConflictingValue(o["source_id"], Decimal(o["value"])) for o in ctx_in.get("others", [])
        ],
        related_values={k: Decimal(v) for k, v in ctx_in.get("related", {}).items()},
        quarter_values=[Decimal(v) for v in ctx_in.get("quarter_values", [])],
    )
    return obs, ctx


@pytest.mark.parametrize("case", FIXTURE["cases"], ids=[c["name"] for c in FIXTURE["cases"]])
def test_fixture_cases(case: dict[str, Any], app: AppConfig, vcfg: ValidationConfig) -> None:
    obs, ctx = _build(case, app)
    result = validate(obs, ctx, vcfg)
    assert result.status == case["expect_status"], result.violations
    assert sorted(set(result.rule_ids)) == sorted(case["expect_rules"]), result.violations


def test_every_rule_in_yaml_is_implemented_or_handled_elsewhere(vcfg: ValidationConfig) -> None:
    ids = {r.id for r in vcfg.rules}
    handled_elsewhere = {"V-010", "V-014"}  # split_by_definition, mask_pii
    assert ids == set(RECORD_RULES) | handled_elsewhere


def test_rule_actions_follow_design_doc(vcfg: ValidationConfig) -> None:
    rejected = {"V-001", "V-002", "V-003", "V-004", "V-005", "V-006", "V-011", "V-012", "V-013"}
    for r in vcfg.rules:
        if r.id in rejected:
            assert r.on_violation == "rejected", r.id
    assert {r.id for r in vcfg.rules if r.on_violation == "warning"} == {"V-007", "V-008", "V-015"}
    assert vcfg.action("V-009") == "conflict"
    assert vcfg.action("V-010") == "separate"
    assert vcfg.action("V-014") == "mask"


def test_changing_yaml_action_changes_status(app: AppConfig, vcfg: ValidationConfig) -> None:
    """규칙의 위반 시 동작은 코드가 아니라 데이터(yaml)가 정한다."""
    case = next(c for c in FIXTURE["cases"] if c["name"] == "v008_opm_mismatch")
    obs, ctx = _build(case, app)
    rules = [
        r.model_copy(update={"on_violation": "rejected"}) if r.id == "V-008" else r
        for r in vcfg.rules
    ]
    strict = vcfg.model_copy(update={"rules": rules})
    assert validate(obs, ctx, vcfg).status == "warning"
    assert validate(obs, ctx, strict).status == "rejected"


def test_v010_definitions_are_split() -> None:
    a = ObservationInput(metric_id="units_traded", definition_id="encar_traded_v1")
    b = ObservationInput(metric_id="units_traded", definition_id="heydealer_traded_v1")
    c = ObservationInput(metric_id="units_traded", definition_id="encar_traded_v1")
    groups = split_by_definition([a, b, c])
    assert set(groups) == {
        ("units_traded", "encar_traded_v1"),
        ("units_traded", "heydealer_traded_v1"),
    }
    assert len(groups[("units_traded", "encar_traded_v1")]) == 2
    assert definitions_comparable("encar_traded_v1", "encar_traded_v1")
    assert not definitions_comparable("encar_traded_v1", "heydealer_traded_v1")


def test_v014_masks_personal_data() -> None:
    r = mask_pii("연락처 010-1234-5678, 메일 a.b@example.com, 차량 123가4567 / 12나 3456")
    assert "010" not in r.text and "@" not in r.text and "123가4567" not in r.text
    assert "12나 3456" not in r.text
    assert set(r.found) == {"phone", "email", "plate"}
    assert mask_pii("가격은 3500만원").found == ()
