# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path
_表夾 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分'
_不動的類 = {'verb.perception', 'verb.cognition', 'verb.communication', 'verb.competition'}
_會動的類 = {'verb.possession', 'verb.contact', 'verb.consumption', 'verb.change', 'verb.creation'}
_補 = {'attend': '不動', 'play': '不動', 'visit': '不動', 'meet': '不動', 'greet': '不動', 'help': '不動', 'sing': '不動', 'hire': '', 'rent': '', 'charge': '', 'deliver': ''}

@lru_cache(1)
def _主線的() -> dict:
    出 = {}
    for 檔 in ('移轉_得失.jsonl', '移轉_不動帳.jsonl', '移轉_動詞列.jsonl'):
        for l in (_表夾 / 檔).read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(l)
            except ValueError:
                continue
            if (細 := str(d.get('細類'))) == '消耗' or 細.startswith('移轉·'):
                出.setdefault(str(d.get('詞')), '不動' if 細 in ('消耗', '移轉·不動', '移轉·不動帳') else 細[-1] if 細[-1] in '得失' else '')
    return 出

@lru_cache(None)
def _各類次數(原形: str) -> dict:
    from 詞網帳 import wn
    計 = {}
    for 義 in wn.synsets(原形, 'v'):
        for l in 義.lemmas():
            if l.name().lower() == 原形:
                計[義.lexname()] = 計.get(義.lexname(), 0) + l.count()
    return 計

def 走動(原形: str) -> bool:
    計 = _各類次數(原形)
    return 原形 in ('join', 'enter') or (any(計.values()) and max(計, key=計.get) == 'verb.motion')

def 只是看想(原形: str, 物: str='') -> bool:
    計 = _各類次數(原形)
    if 5 * 計.get('verb.creation', 0) >= sum(計.values()) > 0:
        return False
    if 原形 in _主線的():
        return _主線的()[原形] == '不動'
    return any(計.values()) and max(計, key=計.get) == 'verb.perception'

@lru_cache(None)
def 類(原形: str) -> str:
    if 原形 in _主線的():
        return _主線的()[原形]
    if 原形 in _補:
        return _補[原形]
    計 = _各類次數(原形)
    if not 計 or not any(計.values()):
        return ''
    return '不動' if max(計, key=計.get) in _不動的類 and 2 * sum((計.get(k, 0) for k in _會動的類)) < sum(計.values()) else ''
