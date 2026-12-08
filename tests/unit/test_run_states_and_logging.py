import json
import logging

import pytest

from autobi.core.config import load_run_policy
from autobi.core.logging import COMMON_FIELDS, log_event, mask_secrets
from autobi.orchestration.run_controller import InvalidTransitionError, check_transition
from autobi.orchestration.run_controller.states import ALLOWED, TERMINAL


def test_happy_path_transitions_are_allowed() -> None:
    chain = ["created", "planning", "collecting", "processing", "analyzing", "reviewing",
             "publishing", "completed"]  # fmt: skip
    for a, b in zip(chain, chain[1:], strict=False):
        check_transition(a, b)


@pytest.mark.parametrize(
    ("a", "b"),
    [("created", "collecting"), ("collecting", "publishing"), ("completed", "failed"),
     ("failed", "planning"), ("reviewing", "completed"), ("publishing", "needs_human")],
)  # fmt: skip
def test_invalid_transitions_raise(a: str, b: str) -> None:
    with pytest.raises(InvalidTransitionError):
        check_transition(a, b)


def test_terminal_states_have_no_exits_and_needs_human_is_not_terminal() -> None:
    assert all(ALLOWED[t] == frozenset() for t in TERMINAL)
    assert "needs_human" not in TERMINAL
    assert ALLOWED["needs_human"] == {"publishing", "failed"}


def test_run_policy_maps_error_prefixes() -> None:
    p = load_run_policy()
    assert p.action_for("NET_TIMEOUT") == "retry"
    assert p.action_for("RATE_LIMITED") == "defer"
    assert p.action_for("ACCESS_DENIED") == "pause_source"
    assert p.action_for("INFRA_DB") == "abort_run"
    assert p.action_for("SOMETHING_NEW") == "fail"
    assert p.retry.backoff_seconds == [60, 300, 900]


def test_log_event_has_common_fields_and_masks_keys(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO, logger="autobi"):
        rec = log_event(
            "info", "GET https://x/api?crtfc_key=ABCDEF123&a=1", run_id="r1", stage="collecting"
        )
    assert set(COMMON_FIELDS) <= set(rec)
    assert "ABCDEF123" not in rec["message"] and "crtfc_key=***" in rec["message"]
    line = json.loads(caplog.records[-1].getMessage())
    assert line["run_id"] == "r1" and line["error_code"] is None
    assert "ABCDEF123" not in caplog.text
    assert mask_secrets("token=abc password=xyz") == "token=*** password=***"
