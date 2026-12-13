# -*- coding: utf-8 -*-
from copy import deepcopy
from fractions import Fraction
from .conditional_reflow import inspect_conditions
from .range_reflow import threshold_decision
from .count_links import compile_count
from .signed_logic import validate_definitions, compile_signed
PREFIX = 'L28:'
TRUTH_UNIT = 'L28:truth_unit'

def compile_links(D, document, bounds, rules, links, event_bindings=None):
    require = D.require
    label = lambda s: isinstance(s, str) and bool(s.strip()) and (len(s) <= 120)
    require(isinstance(rules, list) and len(rules) <= 6, 'rule budget')
    require(isinstance(bounds, list) and isinstance(links, list) and (len(links) <= 16), 'link budget')
    d, bs, rs = deepcopy((document, bounds, rules))
    bindings = deepcopy({} if event_bindings is None else event_bindings)
    require(isinstance(bindings, dict), 'event bindings')
    nodes = d['nodes']
    query = d['query']
    require(query and set(query) <= set(nodes), 'query binding')
    scopes = {nodes[n]['scope'] for n in query}
    require(len(scopes) == 1, 'query scope')
    scope = next(iter(scopes))
    ids = [r['id'] for r in rs]
    require(all((label(i) for i in ids)) and len(set(ids)) == len(ids), 'rule IDs')
    require(set(bindings) <= set(ids), 'unknown event binding')
    require(all((not n.startswith(PREFIX) and x['unit'] != TRUTH_UNIT for n, x in nodes.items())), 'reserved truth identity')

    def scoped(terms):
        require(isinstance(terms, dict) and set(terms) <= set(nodes), 'unbound form')
        require({nodes[n]['scope'] for n in terms} <= scopes, 'cross-scope relation')
    validate_definitions(D, rs, links)
    sourced = list(d['rows']) + list(d['calls']) + bs
    for r in rs:
        if r['guard'] is not None:
            scoped(r['guard']['terms'])
        for arm in (r['then'], r['otherwise']):
            if arm is not None:
                sourced.extend(arm['rows'] + arm['calls'])
    source_ids = [x['id'] for x in sourced]
    require(all((label(i) and (not i.startswith(PREFIX)) for i in source_ids)), 'reserved or invalid source ID')
    require(len(set(source_ids)) == len(source_ids), 'duplicate source ID')
    for x in sourced:
        if 'terms' in x:
            scoped(x['terms'])
        elif 'roles' in x:
            scoped(dict.fromkeys(x['roles'].values(), 1))
    identity = set()
    for name, b in bindings.items():
        require(set(b) == {'kind', 'event_id', 'namespace', 'clock', 'beat', 'scope', 'source'}, 'event binding fields')
        require(b['kind'] == 'occurrence_iff_guard', 'event occurrence needs explicit iff binding')
        require(all((label(b[k]) for k in ('event_id', 'namespace', 'clock', 'scope', 'source'))), 'event identity/source')
        require(b['scope'] == scope, 'event scope')
        require(b['beat'] is None or (type(b['beat']) is int and b['beat'] >= 0), 'event beat')
        key = (b['scope'], b['namespace'], b['clock'], b['event_id'])
        require(key not in identity, 'duplicate event identity; resolve aliases upstream')
        identity.add(key)
    flags = {name: PREFIX + 'truth:' + str(i) for i, name in enumerate(sorted(ids))}
    for r in rs:
        f = flags[r['id']]
        nodes[f] = dict(actor='L28_condition', item=r['id'], attribute='guard_truth', unit=TRUTH_UNIT, time='guard:' + r['id'], scope=scope)
        if r['guard'] is None:
            r['guard'] = dict(terms={f: 1}, op='>=', value=1)
        for field, bit in (('then', 1), ('otherwise', 0)):
            if r[field] is None:
                require(field == 'otherwise', 'missing then arm')
                r[field] = dict(rows=[], calls=[])
            r[field]['rows'].append(dict(id=f + ':' + field, source=r['source'], terms={f: 1}, rhs=bit))
    receipts, pending, link_ids = ([], [], set())
    for i, link in enumerate(links):
        require(isinstance(link, dict), 'link fields')
        kind = link['kind']
        require(label(link['id']) and link['id'] not in link_ids and label(link['source']), 'link ID/source')
        link_ids.add(link['id'])
        receipt = dict(link=deepcopy(link), rows=[], bounds=[])
        receipts.append(receipt)
        generated = PREFIX + 'link:' + str(i)

        def add_row(terms, rhs):
            r = dict(id=generated, source=link['source'], terms=terms, rhs=rhs)
            d['rows'].append(r)
            receipt['rows'].append(deepcopy(r))

        def add_bound(terms, side, value, suffix=''):
            b = dict(id=generated + suffix, source=link['source'], terms=terms, lower=None, upper=None)
            b[side] = dict(value=value, strict=False)
            bs.append(b)
            receipt['bounds'].append(deepcopy(b))
        if kind in ('requires', 'equivalent', 'requires_before'):
            require(set(link) == {'id', 'source', 'kind', 'from', 'to'}, 'binary link fields')
            a, b = (link['from'], link['to'])
            require(a in flags and b in flags, 'unknown linked condition')
            if a == b:
                require(kind != 'requires_before', 'strict self precedence')
                receipt['tautology'] = True
                continue
            terms = {flags[b]: 1, flags[a]: -1}
            if kind == 'equivalent':
                add_row(terms, 0)
            else:
                add_bound(terms, 'lower', 0)
            if kind == 'requires_before':
                require(a in bindings and b in bindings, 'missing occurrence binding')
                successor, predecessor = (bindings[a], bindings[b])
                require((successor['namespace'], successor['clock']) == (predecessor['namespace'], predecessor['clock']), 'unmapped event clock/namespace')
                order = dict(successor=deepcopy(successor), predecessor=deepcopy(predecessor))
                receipt['order'] = order
                if successor['beat'] is None or predecessor['beat'] is None:
                    order['decision'] = 'undetermined'
                    pending.append(dict(link=link['id'], active_if=a, order=deepcopy(order)))
                else:
                    point = dict(value=str(predecessor['beat']), strict=False)
                    order['decision'] = threshold_decision(point, point, '<', Fraction(successor['beat']))
                    if order['decision'] == 'refuted':
                        add_bound({flags[a]: 1}, 'upper', 0, ':order')
        elif kind in ('clause', 'define_all', 'define_any'):
            compile_signed(D, link, flags, add_bound)
        elif kind in ('count_between', 'when_count_between'):
            compile_count(D, link, flags, add_row, add_bound)
        else:
            require(kind in ('at_most_one', 'exactly_one', 'at_least_one'), 'unsupported link')
            require(set(link) == {'id', 'source', 'kind', 'members'}, 'group link fields')
            members = link['members']
            require(isinstance(members, list) and members and all((x in flags for x in members)) and (len(set(members)) == len(members)), 'group members')
            terms = {flags[name]: 1 for name in members}
            if kind == 'exactly_one':
                add_row(terms, 1)
            else:
                add_bound(terms, 'upper' if kind == 'at_most_one' else 'lower', 1)
    require(len(bs) + len(rs) <= 32, 'combined bound budget')
    require(len(nodes) <= 192, 'combined node budget')
    require(len(d['rows']) + sum((max(len(r['then']['rows']), len(r['otherwise']['rows'])) for r in rs)) <= 256, 'combined row budget')
    return (d, bs, rs, dict(rule_truth_flags=flags, links=receipts, pending_order=pending, event_bindings=bindings, compiled_document_sha256=D.fingerprint(d)))

def inspect_links(D, B, gm, execute, document, bounds, rules, links, *, event_bindings=None, threshold=None, max_cases=16, **options):
    fail = dict(status='unproved', answer_authorized=False, semantics_verified=False, domain_feasibility_proven=False, consensus_proven=False, event_occurrence_verified=False, branches=[])
    try:
        d, bs, rs, receipt = compile_links(D, document, bounds, rules, links, event_bindings)
        result = inspect_conditions(D, B, gm, execute, d, bs, rs, threshold=threshold, max_cases=max_cases, **options)
        result.update(compilation=receipt, event_occurrence_verified=False, source_document_sha256=D.fingerprint(document), source_bounds_sha256=D.fingerprint(bounds), source_rules_sha256=D.fingerprint(rules), source_links_sha256=D.fingerprint(links), source_event_bindings_sha256=D.fingerprint({} if event_bindings is None else event_bindings))
        completed = {'conditional_rule_value', 'conditional_rule_decision', 'conditional_rule_candidates', 'conditional_rule_conflict'}
        if result.get('status') not in completed or not result.get('branches'):
            return result
        for branch in result['branches']:
            if branch['status'] == 'excluded':
                continue
            pending = [deepcopy(p) for p in receipt['pending_order'] if branch['truth'][p['active_if']]]
            if pending:
                branch.update(status='unresolved', pending_order=pending)
                branch.pop('conditional_value', None)
                branch.pop('conditional_decision', None)
        for k in ('conditional_value', 'conditional_decision', 'declared_cases_agree', 'possible_truth'):
            result.pop(k, None)
        remaining = [b for b in result['branches'] if b['status'] != 'excluded']
        if not remaining:
            result['status'] = 'conditional_rule_conflict'
            return result
        result['possible_truth'] = {r['id']: sorted({b['truth'][r['id']] for b in remaining}) for r in rules}
        values = [b.get('conditional_value') for b in remaining]
        decisions = [b.get('conditional_decision') for b in remaining]
        if None not in values and len(set(values)) == 1:
            result.update(conditional_value=values[0], declared_cases_agree=True)
        if threshold is not None and None not in decisions and ('undetermined' not in decisions) and (len(set(decisions)) == 1):
            result.update(conditional_decision=decisions[0], declared_cases_agree=True)
        result['status'] = 'conditional_rule_value' if 'conditional_value' in result else 'conditional_rule_decision' if 'conditional_decision' in result else 'conditional_rule_candidates'
        return result
    except (D.Refusal, gm.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as exc:
        return {**fail, 'reason': str(exc)}
