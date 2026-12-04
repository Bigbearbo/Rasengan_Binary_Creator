"""Typed, exact uniform rate relation with dimensional conversions; not NLP."""
from fractions import Fraction
from pathlib import Path
from 核心 import Refusal, INCONSISTENT, INSUFFICIENT, UNSUPPORTED, load_strategies

HERE = Path(__file__).resolve().parent
STRATEGIES = load_strategies(HERE / "策略")
DEPENDENCY_STRATEGIES = load_strategies(HERE / "依存策略")
ROLES = frozenset(("rate", "extent", "total"))
CARD_FIELDS = frozenset(("subject", "entity", "numerator_unit", "basis_unit", "extent_unit", "total_unit", "mode", "evidence"))
REQUIRED = CARD_FIELDS - {"evidence"}
ROLE_MAP = {"rate":"source", "extent":"quantity", "total":"target"}


def _fail(reason, detail="", status=UNSUPPORTED):
    raise Refusal(reason, detail, status)


def _num(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, Fraction)):
        _fail("invalid_numeric_type", "Supply an exact int/Fraction/numeric string")
    try:
        return Fraction(value)
    except (TypeError, ValueError, ZeroDivisionError):
        _fail("invalid_numeric_value", str(value))


def _display(value):
    return str(value.numerator) if value.denominator == 1 else "除 %s %s" % (value.numerator, value.denominator)


def _verify(card, known, query, prefixes):
    if not isinstance(card, dict) or set(card) - CARD_FIELDS or not REQUIRED <= set(card):
        _fail("invalid_rate_card_fields")
    for key in ("subject", "entity", "numerator_unit", "basis_unit", "extent_unit", "total_unit"):
        if not isinstance(card[key], str) or not card[key].strip():
            _fail("invalid_rate_card_label", key)
    if card["mode"] != "uniform":
        _fail("unsupported_rate_mode", "Only explicit uniform rates, not schedules/capacities")
    if "evidence" in card and not isinstance(card["evidence"], str):
        _fail("invalid_rate_evidence")
    if not isinstance(known, dict) or set(known) - ROLES:
        _fail("invalid_rate_roles")
    if len(known) < 2:
        _fail("missing_rate_roles", "At least two of rate/extent/total are required", INSUFFICIENT)
    if not isinstance(query, str) or query not in ROLES:
        _fail("invalid_rate_query")
    if prefixes is not None and (not isinstance(prefixes, dict) or set(prefixes) - set(known)):
        _fail("invalid_rate_prefix_roles")
    for role, value in known.items():
        if _num(value) < 0:
            _fail("negative_rate_quantity", role, INCONSISTENT)


def _positive_label(x):
    return isinstance(x, str) and bool(x.strip())


def _dependency(card, dep):
    """Validate caller-supplied UDG-like typed edges; never infer them from text.

    This is intentionally stronger than dimensional unit conversion. It checks
    that both factors refer to the *same set of units*, and that the question
    refers to the rate's quantity kind, entity and world (actual/hypothetical).
    The provenance field is echoed, not independently verified.
    """
    outer = {"relation", "rate_numerator", "rate_denominator", "extent", "requested", "evidence"}
    if not isinstance(dep, dict) or set(dep) != outer or dep.get('relation') != 'per':
        _fail('invalid_dependency_card')
    required = {
        'rate_numerator': {'entity', 'kind'},
        'rate_denominator': {'entity', 'referent'},
        'extent': {'entity', 'referent', 'world'},
        'requested': {'entity', 'kind', 'world'},
    }
    for role, fields in required.items():
        item = dep[role]
        if not isinstance(item, dict) or set(item) != fields:
            _fail('invalid_dependency_fields', role)
        for field in fields:
            if not _positive_label(item[field]):
                _fail('missing_dependency_binding', role + '.' + field, INSUFFICIENT)
    evidence = dep['evidence']
    if not isinstance(evidence, dict) or set(evidence) != {'rate', 'extent', 'question'}:
        _fail('invalid_dependency_evidence')
    for role, sentence in evidence.items():
        if not _positive_label(sentence):
            _fail('missing_dependency_evidence', role, INSUFFICIENT)
    numerator, denominator = dep['rate_numerator'], dep['rate_denominator']
    extent, requested = dep['extent'], dep['requested']
    if numerator['entity'] != card['entity'] or requested['entity'] != numerator['entity']:
        _fail('dependency_entity_mismatch')
    if denominator['entity'] != extent['entity'] or denominator['referent'] != extent['referent']:
        _fail('dependency_referent_mismatch')
    if numerator['kind'] != requested['kind']:
        _fail('dependency_quantity_kind_mismatch')
    if extent['world'] != requested['world']:
        _fail('dependency_world_mismatch')
    if extent['world'] not in {'actual', 'hypothetical'}:
        _fail('unsupported_dependency_world')
    for strategy in DEPENDENCY_STRATEGIES:
        edges = strategy.build(dep, {'card': card})
        if edges is not None:
            return {'status': 'ok', 'strategy': strategy.NAME, 'edges': edges,
                    'evidence': dict(evidence), 'origin': 'caller_asserted_not_verified'}
    _fail('unsupported_dependency_relation')


def _convert(value, source, target, units, ctx, inner):
    """Never silently treat *different* unknown units as compatible."""
    try:
        result = units.convert(value, source, target, ctx, inner=inner)
        return {"value":result["value"], "prefix":result["prefix"], "steps":result["steps"], "unit":result["unit_en"]}
    except Refusal as exc:
        # Identically spelled opaque units can participate in a typed ratio
        # (e.g. `person` vs `people` needs explicit normalization, not guessing).
        if exc.reason != "unknown_unit" or source.strip().casefold() != target.strip().casefold():
            raise
        return {"value":value, "prefix":inner, "steps":[{"strategy":"literal_same_unit", "unit":source}], "unit":target}


class _Rates:
    def __init__(self, units, compare):
        self.units, self.compare = units, compare

    def check_dependency(self, card, dependency, *, ctx=None):
        if not isinstance(card, dict) or set(card) - CARD_FIELDS or not REQUIRED <= set(card):
            _fail('invalid_rate_card_fields')
        for key in ('subject', 'entity', 'numerator_unit', 'basis_unit', 'extent_unit', 'total_unit'):
            if not _positive_label(card[key]):
                _fail('invalid_rate_card_label', key)
        if card['mode'] != 'uniform':
            _fail('unsupported_rate_mode')
        graph = _dependency(card, dependency)
        context = ctx if ctx is not None else self.units.UnitContext()
        # Check BOTH sides even when a requested role is already known.
        # No unknown external unit is silently assumed convertible.
        for src, dst in ((card['extent_unit'], card['basis_unit']),
                         (card['numerator_unit'], card['total_unit'])):
            _convert(Fraction(1), src, dst, self.units, context, '1')
        return graph

    def guarded_relate(self, card, known, query, *, dependency, prefixes=None, ctx=None):
        if dependency is None:
            _fail("missing_dependency_card", status=INSUFFICIENT)
        return self.relate(card, known, query, prefixes=prefixes, ctx=ctx, dependency=dependency)

    def relate(self, card, known, query, *, prefixes=None, ctx=None, dependency=None):
        _verify(card, known, query, prefixes)
        context = ctx if ctx is not None else self.units.UnitContext()
        dep_result = self.check_dependency(card, dependency, ctx=context) if dependency is not None else None
        converted = {}
        traces = []
        for role, raw in known.items():
            n = _num(raw)
            pre = (prefixes or {}).get(role, _display(n))
            if role == "rate":
                converted[role] = {"value":n,"prefix":pre,"steps":[],"unit":card["numerator_unit"]+"/"+card["basis_unit"]}
            else:
                unit = card["extent_unit"] if role == "extent" else card["total_unit"]
                target = card["basis_unit"] if role == "extent" else card["numerator_unit"]
                converted[role] = _convert(n, unit, target, self.units, context, pre)
            traces.extend([{"role":role, **s} for s in converted[role]["steps"]])

        known_norm = {ROLE_MAP[k]:v["value"] for k,v in converted.items()}
        prefixes_norm = {ROLE_MAP[k]:v["prefix"] for k,v in converted.items()}
        solved = self.compare.relate("mul", known_norm, ROLE_MAP[query], prefixes=prefixes_norm)
        value, prefix = solved["value"], solved["prefix"]
        if value < 0:
            _fail("negative_rate_quantity", query, INCONSISTENT)
        if query != "rate":
            from_u = card["basis_unit"] if query=="extent" else card["numerator_unit"]
            to_u = card["extent_unit"] if query=="extent" else card["total_unit"]
            converted_answer = _convert(value, from_u, to_u, self.units, context, prefix)
            value, prefix = converted_answer["value"], converted_answer["prefix"]
            traces.extend([{"role":query,"direction":"output", **s} for s in converted_answer["steps"]])
        unit = card["numerator_unit"]+" per "+card["basis_unit"] if query=="rate" else card["extent_unit"] if query=="extent" else card["total_unit"]
        result = {"status":"ok", "value":value, "prefix":prefix, "unit":unit,
                  "relation":"uniform_rate", "query":query, "strategy":next((s.NAME for s in STRATEGIES if s.match(query)),None),
                  "steps":traces, "backend":solved.get("backend")}
        if "evidence" in card:
            result["evidence"] = card["evidence"]
        if dep_result is not None:
            result['unit_dependency'] = dep_result
        return result

    def parse_unit_expression(self, expression):
        """Unit text only. Does not parse quantities or assign time semantics."""
        if not isinstance(expression,str):
            _fail("invalid_rate_unit_expression")
        t=expression.strip().lower()
        if " per " in t and "/" not in t:
            parts=t.split(" per ")
        elif "/" in t and " per " not in t:
            parts=t.split("/")
        else:
            _fail("unsupported_rate_unit_expression")
        if len(parts)!=2 or not all(p.strip() and all(c.isalpha() or c.isspace() for c in p.strip()) for p in parts):
            _fail("unsupported_rate_unit_expression")
        return {"numerator_unit":parts[0].strip(),"basis_unit":parts[1].strip(),"evidence":expression}


def create(units, comparison):
    if not callable(getattr(comparison,"relate",None)) or not callable(getattr(units,"convert",None)):
        _fail("invalid_rate_dependencies")
    return _Rates(units, comparison)
