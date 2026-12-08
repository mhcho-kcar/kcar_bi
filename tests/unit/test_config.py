from autobi.core.config import load_config

PHASE1_COMPANIES = {"kcar", "encar", "kbchachacha", "heydealer", "daangn_car"}


def test_config_loads() -> None:
    cfg = load_config()
    assert {c.company_id for c in cfg.companies} == PHASE1_COMPANIES
    assert all(c.phase == 1 for c in cfg.companies)


def test_no_source_is_auto_collectable_before_due_diligence() -> None:
    """Phase 0 실사 전: verified/allowed 소스가 있으면 안 된다 (Golden Rule 3)."""
    cfg = load_config()
    assert cfg.sources
    for s in cfg.sources:
        assert s.status == "unverified", s.source_id
        assert s.tos_status == "unknown", s.source_id
        assert not s.auto_collect_allowed


def test_phase2_sources_excluded() -> None:
    ids = {s.source_id for s in load_config().sources}
    assert not any(i.startswith("listing_") for i in ids)
    assert not ids & {"mobileindex", "wiseapp", "similarweb", "google_play", "apple_appstore"}


def test_market_share_requires_definitions() -> None:
    metrics = {m.metric_id: m for m in load_config().metrics}
    assert set(metrics["market_share"].requires) == {"numerator_def", "denominator_def"}


def test_llm_roles_are_phase1_only() -> None:
    roles = {r.role for r in load_config().llm_roles}
    assert roles == {"orchestrator-supervisor", "intel-analyst", "report-writer"}


def test_metric_definitions_are_only_verified_dart_statements() -> None:
    """원문이 확보되지 않은 정의를 만들어 내지 않는다: 지금은 OpenDART 재무제표 정의 12개뿐."""
    defs = load_config().metric_definitions
    assert len(defs) == 12
    assert {d.metric_id for d in defs} == {"revenue", "operating_income", "net_income"}
    assert all(d.source_id == "opendart" for d in defs)
    assert all("[확인 필요" in d.definition_text for d in defs)
    assert {d.definition_id for d in defs} >= {"dart_cfs_revenue_year", "dart_ofs_revenue_year"}
    # 연결/개별은 서로 다른 정의라 V-010 에서 분리된다
    assert "dart_cfs_revenue_year" != "dart_ofs_revenue_year"
