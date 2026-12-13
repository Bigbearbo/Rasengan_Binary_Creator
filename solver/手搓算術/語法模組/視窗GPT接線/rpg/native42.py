# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction
from pathlib import Path
if __package__:
    from .vendor import map14
else:
    from vendor import map14
Recipe = map14.Recipe
_OPS = frozenset(('eq', 'ne', 'lt', 'le', 'gt', 'ge'))
_REJECTION_REASONS = frozenset(('guard_false', 'insufficient_resources'))

def _plain(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value

class Engine:
    source_edits = 0

    def __init__(self, core_dir, fields, caps):
        self.core_dir = str(Path(core_dir).resolve())
        self.fields = tuple(fields)
        if not 1 <= len(self.fields) <= 12 or len(set(self.fields)) != len(self.fields) or any((type(field) is not str or not field for field in self.fields)) or ('hp' not in self.fields):
            raise ValueError('explicit unique inventory fields including hp; maximum 12')
        if type(caps) is not dict or set(caps) - set(self.fields) or any((value is not None and (type(value) is not int or value < 0) for value in caps.values())):
            raise ValueError('capacities must be nonnegative integer bounds on known fields')
        self.caps = dict(caps)
        self._g1, self._simple, self._action, self._batch, self._request, self._guard, self._stock = map14.engine_import(self.core_dir)
        self.calls = 0

    def _validate(self, state, recipe, conditions, action_id):
        if type(state) is not dict or set(state) != set(self.fields):
            raise ValueError('state must contain exactly the declared fields')
        if any((type(value) is not int or value < 0 for value in state.values())):
            raise ValueError('state balances must be nonnegative integers')
        if any((cap is not None and state[field] > cap for field, cap in self.caps.items())):
            raise ValueError('state exceeds an explicit capacity')
        if not isinstance(recipe, Recipe):
            raise TypeError('recipe must be the original map14.Recipe')
        if type(recipe.duration) is not int or recipe.duration < 1:
            raise ValueError('recipe duration must be a positive integer')
        if type(recipe.min_hp) is not int or recipe.min_hp < 0:
            raise ValueError('recipe min_hp must be a nonnegative integer')
        if recipe.location is not None and ('location' not in self.fields or type(recipe.location) is not int or recipe.location < 0):
            raise ValueError('recipe location must be a nonnegative known location account')
        for side in (recipe.take, recipe.give):
            if type(side) is not dict or set(side) - set(self.fields) or any((type(value) is not int or value <= 0 for value in side.values())):
                raise ValueError('gross sides require positive integer amounts on known fields')
        if not recipe.take and (not recipe.give):
            raise ValueError('the original batch requires at least one explicit gross leg')
        if type(conditions) is not list:
            raise TypeError('conditions must be an explicit list')
        for condition in conditions:
            if type(condition) is not dict or set(condition) != {'field', 'op', 'amount'} or condition['field'] not in self.fields or (condition['op'] not in _OPS) or (type(condition['amount']) is not int) or (condition['amount'] < 0):
                raise ValueError('condition must name a known field, comparison and integer amount')
        if type(action_id) is not str or not action_id or action_id.strip() != action_id:
            raise ValueError('action_id must be an explicit nonempty label')

    def _read_state(self, result, at):
        state = {}
        for field in self.fields:
            value = self._stock(result, at, field)
            integer = int(value)
            if value != integer or integer < 0:
                raise RuntimeError('core returned a noninteger or negative count: ' + field)
            state[field] = integer
        return state

    def settle(self, state: dict, recipe: Recipe, conditions: list[dict], action_id: str) -> dict:
        self._validate(state, recipe, conditions, action_id)
        before = {field: state[field] for field in self.fields}
        world, sources, keys, routes = self._simple(dict(before), caps=dict(self.caps), pools=self.fields)
        guards = [self._guard(keys, 'hp', recipe.min_hp)]
        if recipe.location is not None:
            guards.append(self._guard(keys, 'location', recipe.location, op='eq'))
        guards.extend((self._guard(keys, condition['field'], condition['amount'], op=condition['op']) for condition in conditions))
        when = guards[0] if len(guards) == 1 else ('all', *guards)
        selected = self._action(sources, keys, 'alice', take=dict(recipe.take), give=dict(recipe.give), when=when, name=action_id)
        event_id = 'r42_action'
        program = [self._batch(sources, event_id, {'at': recipe.duration}, selected)]
        request = self._request(sources, routes, [], recipe.duration, program=program, checkpoints=[recipe.duration])
        self.calls += 1
        try:
            core = self._g1.simulate(world, **request)
        except Exception as error:
            return dict(status='unresolved', before=before, after=None, event_status=None, reason='core_exception: ' + str(error), core_observation={'exception_type': type(error).__name__, 'exception_message': str(error)})
        if not isinstance(core, dict):
            return dict(status='unresolved', before=before, after=None, event_status=None, reason='core_result_not_mapping', core_observation={'result_repr': repr(core)})
        observed = {key: core[key] for key in ('version', 'status', 'reason', 'event_outcomes', 'keys', 'official_enabled', 'answer_authorized') if key in core}
        checkpoints = core.get('checkpoints')
        if isinstance(checkpoints, dict):
            observed['checkpoints'] = {at: {key: checkpoint[key] for key in ('time', 'stock') if key in checkpoint} for at, checkpoint in checkpoints.items() if isinstance(checkpoint, dict)}
        observation = _plain(observed)
        events = core.get('event_outcomes')
        event = events.get(event_id, {}) if isinstance(events, dict) else {}
        if not isinstance(event, dict):
            event = {}
        event_status = event.get('status')
        receipt = event.get('receipt')
        reason = receipt.get('reason') if isinstance(receipt, dict) else None
        result = dict(status='unresolved', before=before, after=None, event_status=event_status, reason=core.get('reason') or reason, core_observation=observation)
        if core.get('status') != 'complete':
            return result
        try:
            after = self._read_state(core, recipe.duration)
        except (KeyError, TypeError, ValueError, RuntimeError) as error:
            result['reason'] = 'core_state_unreadable: ' + str(error)
            return result
        if event_status == 'fired' and reason == 'applied':
            result.update(status='applied', after=after, reason=reason)
        elif event_status == 'skipped' and reason in _REJECTION_REASONS:
            if after != before:
                raise RuntimeError('rejected G1 action changed state; atomicity violated')
            result.update(status='rejected', after=after, reason=reason)
        return result
