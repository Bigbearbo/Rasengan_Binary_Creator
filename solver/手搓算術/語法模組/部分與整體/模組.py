"""One caller-declared set partition, using an injected Comparison solver.

The caller declares disjointness and exhaustiveness with evidence. This module
checks that declaration's shape, container compatibility, and exact nonnegative
quantities. It does not prove the declaration or parse natural language.
"""
from fractions import Fraction
import json
from pathlib import Path

from 核心 import Refusal, INSUFFICIENT, INCONSISTENT, UNSUPPORTED, load_strategies

HERE = Path(__file__).resolve().parent
CARDS = json.loads((HERE / "關係卡.json").read_text(encoding="utf-8"))["cards"]
STRATEGIES = load_strategies(HERE / "策略")
ROOT_FIELDS = frozenset(("partition", "whole", "parts"))
PARTITION_FIELDS = frozenset(("id", "disjoint", "exhaustive", "evidence"))
CONTAINER_FIELDS = frozenset(("id", "owner", "entity", "attribute", "unit", "time"))


def _fail(reason, detail="", status=UNSUPPORTED):
    raise Refusal(reason, detail, status)


def _label(value):
    return isinstance(value, str) and bool(value.strip())


def _validate_container(container):
    if not isinstance(container, dict):
        _fail("invalid_container")
    if set(container) - CONTAINER_FIELDS or not {"id", "owner", "entity"} <= set(container):
        _fail("invalid_container_fields")
    if any(not _label(container[key]) for key in ("id", "owner", "entity")):
        _fail("invalid_container_label")
    for key in ("attribute", "unit"):
        if container.get(key) is not None and not _label(container[key]):
            _fail("invalid_container_label", key)
    if "time" not in container:
        _fail("missing_state_time", container["id"], INSUFFICIENT)
    if isinstance(container["time"], bool) or not isinstance(container["time"], int):
        _fail("invalid_state_time", container["id"])


def _validate_card(card):
    if not isinstance(card, dict):
        _fail("invalid_partwhole_card")
    if set(card) - ROOT_FIELDS or not {"whole", "parts"} <= set(card):
        _fail("invalid_partwhole_card_fields")
    if "partition" not in card:
        _fail("missing_partition", status=INSUFFICIENT)
    partition = card["partition"]
    if not isinstance(partition, dict):
        _fail("invalid_partition")
    if set(partition) - PARTITION_FIELDS or "id" not in partition:
        _fail("invalid_partition_fields")
    if not _label(partition["id"]):
        _fail("invalid_partition_id")
    for flag in ("disjoint", "exhaustive"):
        if flag not in partition:
            _fail("missing_partition_declaration", flag, INSUFFICIENT)
        if type(partition[flag]) is not bool:
            _fail("invalid_partition_declaration", flag)
        if not partition[flag]:
            _fail("unsupported_partition", flag)
    if "evidence" not in partition:
        _fail("missing_partition_evidence", status=INSUFFICIENT)
    if not isinstance(partition["evidence"], str):
        _fail("invalid_partition_evidence")
    if not partition["evidence"].strip():
        _fail("missing_partition_evidence", status=INSUFFICIENT)

    parts = card["parts"]
    if not isinstance(parts, (list, tuple)) or not parts:
        _fail("invalid_parts", "Provide a nonempty list or tuple")
    containers = [card["whole"], *parts]
    for container in containers:
        _validate_container(container)
    ids = [container["id"] for container in containers]
    if len(ids) != len(set(ids)):
        _fail("duplicate_container_id")
    whole = card["whole"]
    for part in parts:
        if any(part.get(key) != whole.get(key) for key in ("owner", "entity", "unit")):
            _fail("container_structure_mismatch", part["id"])
        if part["time"] != whole["time"]:
            _fail("time_mismatch", part["id"])
    return ids


def _balanced_sum(terms, operator):
    """Build a logarithmic-depth binary tree while preserving leaf order."""
    def build(start, end):
        if end - start == 1:
            return terms[start]
        middle = (start + end) // 2
        return [operator, build(start, middle), build(middle, end)]
    return build(0, len(terms))


class _PartWholeAPI:
    def __init__(self, solve):
        self._solve = solve

    def relate(self, card, known, query, *, prefixes=None):
        """Validate one partition and answer one external container ID.

        For n parts there are n+1 quantities; at least n must be known. Each
        external ID is mapped to a legal private solver variable. Exact numeric
        and prefix parsing stays in the injected solver, called at most twice.
        """
        ids = _validate_card(card)
        variables = {external: f"pw_{index}" for index, external in enumerate(ids)}
        reverse = {internal: external for external, internal in variables.items()}
        if not isinstance(known, dict) or set(known) - set(variables):
            _fail("invalid_known_ids")
        if not isinstance(query, str) or query not in variables:
            _fail("invalid_query_id")
        if prefixes is not None and (not isinstance(prefixes, dict) or set(prefixes) - set(known)):
            _fail("invalid_prefix_ids")
        if len(known) < len(ids) - 1:
            _fail("insufficient_partwhole_values", "At most one quantity may be unknown", INSUFFICIENT)

        bindings = {"whole": variables[ids[0]], "parts": [variables[key] for key in ids[1:]]}
        ctx = {"cards": CARDS, "sum": _balanced_sum}
        equation = None
        for strategy in STRATEGIES:
            equation = strategy.build(bindings, ctx)
            if equation is not None:
                break
        if equation is None:
            _fail("unsupported_partition_strategy")
        mapped_known = {variables[key]: value for key, value in known.items()}
        mapped_prefixes = None if prefixes is None else {variables[key]: text for key, text in prefixes.items()}
        answer = self._solve([equation], mapped_known, variables[query], prefixes=mapped_prefixes)

        # Every known value has now passed the shared solver's exact type/value
        # checks. Fraction conversion here is only for a domain inequality, not
        # an independent parser or a replacement for the shared arithmetic.
        for external, value in known.items():
            if Fraction(value) < 0:
                _fail("negative_quantity", external, INCONSISTENT)
        if answer["value"] < 0:
            _fail("negative_quantity", query, INCONSISTENT)
        missing = [external for external in ids if external not in known]
        if missing and missing[0] != query:
            hidden = self._solve([equation], mapped_known, variables[missing[0]], prefixes=mapped_prefixes)
            if hidden["value"] < 0:
                _fail("negative_quantity", missing[0], INCONSISTENT)

        steps = [{**step, "variable": reverse[step["variable"]]} for step in answer.get("steps", [])]
        return {**answer, "steps": steps, "relation": "partwhole", "query": query,
                "partition_id": card["partition"]["id"], "evidence": card["partition"]["evidence"]}


def create(solve):
    """Bind one API object to an existing comparison.solve, with no globals."""
    if not callable(solve):
        _fail("invalid_solver_dependency")
    return _PartWholeAPI(solve)
