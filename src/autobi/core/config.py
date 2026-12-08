"""설정 로더와 검증 모델 (설계서 §3.16).

config/*.yaml 을 읽어 pydantic 모델로 검증한다. 수집기·LLM 호출 로직은 포함하지 않는다.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

CONFIG_DIR = Path(__file__).resolve().parents[3] / "config"

BusinessModel = Literal[
    "direct_sales",
    "listing_marketplace",
    "auction",
    "p2p",
    "certified_pre_owned",
    "sell_my_car",
    "community",
    "other",
]
TosStatus = Literal["allowed", "restricted", "unknown", "forbidden"]
SourceStatus = Literal["unverified", "verified", "paused"]
PeriodType = Literal["month", "quarter", "year", "cumulative", "point"]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Company(_Model):
    company_id: str
    names: dict[str, str]
    region: str
    business_models: list[BusinessModel]
    listed: bool | None = None
    parent: str | None = None
    phase: int
    dart_corp_code: str | None = None
    aliases: list[str] = Field(default_factory=list)
    pages_ref: str | None = None
    note: str | None = None


class Source(_Model):
    source_id: str
    name: str
    tier: int
    access_method: str
    status: SourceStatus
    tos_status: TosStatus
    tos_checked_at: str | None = None
    robots_checked_at: str | None = None
    rate_limit: Any = None
    endpoint_ref: str | None = None
    auth_env: str | None = None
    cost_type: str
    refresh_cycle: str
    reliability_grade: Literal["A", "B", "C"]
    audit_doc: str | None = None

    @property
    def auto_collect_allowed(self) -> bool:
        """자동 수집 가능 여부 (CLAUDE.md Golden Rule 3). robots 확인일도 있어야 한다."""
        return (
            self.status == "verified"
            and self.tos_status == "allowed"
            and self.robots_checked_at is not None
        )


class Metric(_Model):
    metric_id: str
    domain: str
    name_ko: str
    unit: str
    period_types: list[PeriodType]
    allowed_range: list[float | None] | None = None
    change_threshold: float | None = None
    comparable_group: str
    requires: list[str] = Field(default_factory=list)
    applies_to_models: list[BusinessModel] = Field(default_factory=list)
    derived: bool = False
    derived_from: list[str] = Field(default_factory=list)


class Schedule(_Model):
    run_type: str
    cron: str | list[str] | None = None
    trigger: str | None = None
    tasks: list[str] = Field(default_factory=list)
    llm_roles: list[str] = Field(default_factory=list)
    report_template: str | None = None
    report_send_at: str | None = None
    on_found: str | None = None
    note: str | None = None


class LlmRole(_Model):
    role: str
    model_tier: str | dict[str, str]
    max_input_tokens: int | None = None
    max_output_tokens: int | None = None
    batch: bool = False
    cache: bool = True
    note: str | None = None


class MetricDefinitionDef(_Model):
    definition_id: str
    metric_id: str
    period_type: PeriodType
    comparable_group: str
    definition_text: str
    source_id: str
    numerator_def: str | None = None
    denominator_def: str | None = None
    audit_doc: str | None = None


class DegradePolicy(_Model):
    warn_at: float
    stop_at: float


ViolationAction = Literal["rejected", "warning", "conflict", "separate", "mask"]


class RuleDef(_Model):
    id: str
    category: str
    on_violation: ViolationAction
    description: str


class ValidationParams(_Model):
    required_fields: list[str]
    unnormalized_unit_tokens: list[str]
    period_span_days: dict[str, tuple[int, int]]
    opm_tolerance_pp: float
    quarter_sum_tolerance_ratio: float
    conflict_tolerance_ratio: float
    forbidden_label_mappings: dict[str, list[str]]
    freshness_max_age_days: dict[str, int]


class ValidationConfig(_Model):
    rules: list[RuleDef]
    params: ValidationParams

    def action(self, rule_id: str) -> ViolationAction:
        for r in self.rules:
            if r.id == rule_id:
                return r.on_violation
        raise KeyError(rule_id)


EXPECTED_RULE_IDS = tuple(f"V-{n:03d}" for n in range(1, 16))


def load_validation_config(config_dir: Path = CONFIG_DIR) -> ValidationConfig:
    cfg = ValidationConfig.model_validate(_load(config_dir / "validation.yaml"))
    ids = [r.id for r in cfg.rules]
    if sorted(ids) != list(EXPECTED_RULE_IDS):
        raise ValueError(f"validation.yaml 규칙 id 가 V-001~V-015 와 다르다: {ids}")
    return cfg


ErrorAction = Literal["retry", "defer", "pause_source", "fail", "abort_run"]


class RetryPolicy(_Model):
    backoff_seconds: list[int]


class RunPolicy(_Model):
    retry: RetryPolicy
    error_actions: dict[str, ErrorAction]
    stale_run_minutes: int

    def action_for(self, error_code: str) -> ErrorAction:
        """오류 코드(예: NET_TIMEOUT)의 접두사로 동작을 찾는다. 모르는 접두사는 fail."""
        return self.error_actions.get(error_code.split("_", 1)[0], "fail")


def load_run_policy(config_dir: Path = CONFIG_DIR) -> RunPolicy:
    return RunPolicy.model_validate(_load(config_dir / "run_policy.yaml"))


class AppConfig(_Model):
    companies: list[Company]
    sources: list[Source]
    metrics: list[Metric]
    metric_units_allowed: dict[str, list[str]]
    metric_definitions: list[MetricDefinitionDef]
    schedules: list[Schedule]
    timezone: str
    llm_roles: list[LlmRole]
    llm_monthly_budget: float | None
    llm_degrade_policy: DegradePolicy
    pages: list[dict[str, Any]]


def _load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"설정 파일 최상위는 매핑이어야 한다: {path}")
    return data


def load_config(config_dir: Path = CONFIG_DIR) -> AppConfig:
    """config/*.yaml 전체를 로드하고 검증한다. 교차 참조 오류는 ValueError."""
    companies = _load(config_dir / "companies.yaml")
    sources = _load(config_dir / "sources.yaml")
    metrics = _load(config_dir / "metrics.yaml")
    schedules = _load(config_dir / "schedules.yaml")
    llm = _load(config_dir / "llm.yaml")
    pages = _load(config_dir / "pages.yaml")
    mdefs = _load(config_dir / "metric_definitions.yaml")

    cfg = AppConfig(
        companies=companies["companies"],
        sources=sources["sources"],
        metrics=metrics["metrics"],
        metric_units_allowed=metrics["units_allowed"],
        metric_definitions=mdefs["definitions"],
        schedules=schedules["schedules"],
        timezone=schedules["timezone"],
        llm_roles=llm["roles"],
        llm_monthly_budget=llm["monthly_budget"],
        llm_degrade_policy=llm["degrade_policy"],
        pages=pages["pages"],
    )
    _check_references(cfg)
    return cfg


def _check_references(cfg: AppConfig) -> None:
    errors: list[str] = []
    for name, ids in (
        ("company_id", [c.company_id for c in cfg.companies]),
        ("source_id", [s.source_id for s in cfg.sources]),
        ("metric_id", [m.metric_id for m in cfg.metrics]),
        ("run_type", [s.run_type for s in cfg.schedules]),
        ("role", [r.role for r in cfg.llm_roles]),
    ):
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            errors.append(f"{name} 중복: {sorted(dupes)}")

    allowed_units = {u for units in cfg.metric_units_allowed.values() for u in units}
    for m in cfg.metrics:
        if m.unit not in allowed_units:
            errors.append(f"metric {m.metric_id}: 허용 단위 목록에 없는 unit {m.unit!r}")
    metric_ids = {m.metric_id for m in cfg.metrics}
    for m in cfg.metrics:
        for ref in m.derived_from:
            if ref not in metric_ids:
                errors.append(f"metric {m.metric_id}: derived_from 미정의 지표 {ref!r}")

    metrics_by_id = {m.metric_id: m for m in cfg.metrics}
    source_ids = {s.source_id for s in cfg.sources}
    dids = [d.definition_id for d in cfg.metric_definitions]
    for dup in {i for i in dids if dids.count(i) > 1}:
        errors.append(f"definition_id 중복: {dup!r}")
    for d in cfg.metric_definitions:
        metric = metrics_by_id.get(d.metric_id)
        if metric is None:
            errors.append(f"definition {d.definition_id}: 미정의 metric_id {d.metric_id!r}")
            continue
        if d.period_type not in metric.period_types:
            errors.append(f"definition {d.definition_id}: 기간 유형 {d.period_type} 불일치")
        if d.comparable_group != metric.comparable_group:
            errors.append(f"definition {d.definition_id}: comparable_group 이 지표 정의와 다름")
        for req in metric.requires:
            if req in ("numerator_def", "denominator_def") and not getattr(d, req):
                errors.append(f"definition {d.definition_id}: {req} 필수")
        if d.source_id not in source_ids:
            errors.append(f"definition {d.definition_id}: 미등록 source_id {d.source_id!r}")

    roles = {r.role for r in cfg.llm_roles}
    run_types = {s.run_type for s in cfg.schedules}
    for s in cfg.schedules:
        for role in s.llm_roles:
            if role not in roles:
                errors.append(f"schedule {s.run_type}: llm.yaml에 없는 역할 {role!r}")
        if s.on_found and s.on_found not in run_types:
            errors.append(f"schedule {s.run_type}: on_found 미정의 run_type {s.on_found!r}")

    company_ids = {c.company_id for c in cfg.companies}
    for p in cfg.pages:
        if p.get("company_id") not in company_ids:
            errors.append(f"page {p.get('page_id')}: 미정의 company_id")
    if errors:
        raise ValueError("설정 검증 실패:\n- " + "\n- ".join(errors))
