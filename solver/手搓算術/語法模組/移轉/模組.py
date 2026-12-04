"""Completed, single-owner stock transfers; exact arithmetic is injected.

create(comparison.solve).relate(card, known, query, *, prefixes=None)
validates one before/after frame, selects a data card, and delegates every
numeric role to the existing solver. It does not parse language, classify
event phase, replay events, infer unit conversions, or validate another owner.
"""
import json
from pathlib import Path

from 核心 import Refusal, INSUFFICIENT, INCONSISTENT, UNSUPPORTED, load_strategies

HERE = Path(__file__).resolve().parent
CARDS = json.loads((HERE / "關係卡.json").read_text(encoding="utf-8"))["cards"]
STRATEGIES = load_strategies(HERE / "策略")
ROLES = ("before", "after", "quantity")
ROOT_FIELDS = frozenset(("before", "after", "sender", "recipient", "phase", "evidence"))
STATE_FIELDS = frozenset(("id", "owner", "entity", "attribute", "unit", "time"))
STRUCTURE_FIELDS = ("owner", "entity", "attribute", "unit")


def _fail(reason, detail="", status=UNSUPPORTED):
    raise Refusal(reason, detail, status)


def _label(value):
    return isinstance(value, str) and bool(value.strip())


def _validate_card(card):
    if not isinstance(card, dict):
        _fail("invalid_transfer_card")
    if set(card) - ROOT_FIELDS:
        _fail("invalid_transfer_card_fields")
    if "phase" not in card:
        _fail("missing_event_phase", status=INSUFFICIENT)
    if card["phase"] != "completed":
        _fail("unsupported_event_phase", "Caller must supply phase='completed'")
    if "evidence" in card and not isinstance(card["evidence"], str):
        _fail("invalid_evidence", "Evidence must be a string")

    for role in ("before", "after"):
        state = card.get(role)
        if not isinstance(state, dict):
            _fail("invalid_container", role)
        if set(state) - STATE_FIELDS or not {"id", "owner", "entity"} <= set(state):
            _fail("invalid_container_fields", role)
        if any(not _label(state[key]) for key in ("id", "owner", "entity")):
            _fail("invalid_container_label", role)
        for key in ("attribute", "unit"):
            if state.get(key) is not None and not _label(state[key]):
                _fail("invalid_container_label", f"{role}.{key}")
        if "time" not in state:
            _fail("missing_state_time", role, INSUFFICIENT)
        if isinstance(state["time"], bool) or not isinstance(state["time"], int):
            _fail("invalid_state_time", role)

    before, after = card["before"], card["after"]
    if before["id"] == after["id"]:
        _fail("same_state_id")
    if before["time"] >= after["time"]:
        _fail("invalid_time_order", "Require before.time < after.time")
    if any(before.get(key) != after.get(key) for key in STRUCTURE_FIELDS):
        _fail("container_structure_mismatch")

    sender, recipient = card.get("sender"), card.get("recipient")
    if any(value is not None and not _label(value) for value in (sender, recipient)):
        _fail("invalid_transfer_participant")
    if sender is None and recipient is None:
        _fail("missing_transfer_participant")
    if sender is not None and sender == recipient:
        _fail("self_transfer_unsupported")
    if before["owner"] not in (sender, recipient):
        _fail("owner_not_participant")


class _TransferAPI:
    def __init__(self, solve):
        self._solve = solve

    def relate(self, card, known, query, *, prefixes=None):
        """Validate one completed, nonnegative stock transfer.

        known/query use before, after, quantity. At least two numeric roles
        must be supplied. All values already use the card's common unit.
        prefixes are delegated unchanged to comparison.solve for full parsing
        and exact value checking. A success validates only this owner's frame.
        """
        _validate_card(card)
        if not isinstance(known, dict) or set(known) - set(ROLES):
            _fail("invalid_transfer_roles")
        if not isinstance(query, str) or query not in ROLES:
            _fail("invalid_query_role")
        if len(known) < 2:
            _fail("insufficient_transfer_values", "Supply at least two roles", INSUFFICIENT)

        selected = None
        ctx = {"cards": CARDS}
        for strategy in STRATEGIES:
            selected = strategy.build(card, ctx)
            if selected is not None:
                break
        if selected is None:
            _fail("unsupported_transfer_direction")

        # Reuse the public solver for every role. This avoids duplicating its
        # numeric/prefix parser and catches negative hidden values even when
        # the requested role was already known and nonnegative.
        resolved = {}
        for role in ROLES:
            result = self._solve([selected["equation"]], known, role, prefixes=prefixes)
            if result["value"] < 0:
                reason = "negative_transfer_quantity" if role == "quantity" else "negative_stock"
                _fail(reason, role, INCONSISTENT)
            resolved[role] = result
        answer = {**resolved[query], "relation": "transfer",
                  "direction": selected["direction"], "query": query}
        if "evidence" in card:
            answer["evidence"] = card["evidence"]
        return answer


def create(solve):
    """Return an isolated API object bound to an existing comparison.solve."""
    if not callable(solve):
        _fail("invalid_solver_dependency")
    return _TransferAPI(solve)
