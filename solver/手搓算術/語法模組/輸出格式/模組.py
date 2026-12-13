# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from 核心 import INCONSISTENT, INSUFFICIENT, UNSUPPORTED, Refusal, load_strategies
STRATEGIES = HERE / '策略'

def render(value, style: str='自動', unit=None, digits=None, detail=False):
    value = Fraction(value)
    req = {'Refusal': Refusal, 'INCONSISTENT': INCONSISTENT, 'INSUFFICIENT': INSUFFICIENT, 'UNSUPPORTED': UNSUPPORTED, 'digits': digits, 'notes': []}
    text = None
    used = None
    for strat in load_strategies(STRATEGIES):
        if style not in strat.STYLES:
            continue
        text = strat.render(value, style, req)
        if text is not None:
            used = strat.NAME
            break
    if text is None:
        raise Refusal('no_format_strategy', f'value={value} style={style}', UNSUPPORTED)
    if unit:
        singular, plural = unit if isinstance(unit, (tuple, list)) else (unit, unit)
        text = f'{text} {(singular if value == 1 else plural)}'
    if detail:
        return {'text': text, 'strategy': used, 'notes': req['notes']}
    return text
