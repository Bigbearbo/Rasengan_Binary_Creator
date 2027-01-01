# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 接基本行
import 文法部件
import 詞形
import 螺旋語 as 語
import 題文正規
from 概念 import 桶裡多少
_進, _出, _過 = (('into', 'inside', 'in', 'onto', 'aboard'), ('out of', 'out', 'off', 'away from', 'away'), ('past', 'by', 'over', 'around', 'across', 'along', 'above'))
_會的 = {'come', 'go', 'leave', 'arrive', 'pass', 'walk', 'run', 'get', 'fall', 'drop'}

@lru_cache(1)
def _動的() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parent.parent / '基本' / '移動動詞.json').read_text(encoding='utf-8'))['動詞']) - _會的

def _往(後: str) -> str:
    if (m := re.match(' (?:in|over|around|by) (?:the |a |an |one |that |this )?([a-z]+)\\b', 後)) and 文法部件.型別(m[1]) == '時間':
        return ''
    return next((向 for 向 in sorted((*_進, *_出, *_過), key=len, reverse=True) if f'{後} '.startswith((f' {向} ', f' {向}.', f' {向},'))), '')

def _句(句: str, 問: str) -> str:
    行們 = 接基本行.基本行((句 := 句.strip()))
    數們, 動們 = (語.取欄(行們, '數'), 語.取欄(行們, '動'))
    if not all((d['位'].isdigit() for d in (*數們, *動們))):
        return 句
    if 桶裡多少.是水在流(行們):
        return 句
    動 = next((d for d in 動們 if (d['原形'] in _動的() or d['原形'] == 'pass' or re.search('\\b(?:was|were) $', 句[:int(d['位'])])) and _往(句[int(d['位']) + len(d['原字']):])), None)
    if not 動 or not (前面 := [n for n in 數們 if int(n['位']) < int(動['位']) and n['跟'] not in ('', '空')]) or any((int(n['位']) > int(動['位']) for n in 數們)):
        return 句
    起 = max((int(n['位']) for n in 前面))
    有主 = {r['號'] for r in 語.取欄(行們, '角') if r['角色'] == '主' and r['寫的'] != '借主語'}
    if any((int(d['位']) < 起 and d['號'] in 有主 for d in 動們 if d is not 動)):
        return 句
    動位, 後 = (int(動['位']), 句[int(動['位']) + len(動['原字']):])
    誰, 向 = (句[起:動位].strip(), _往(後))
    if 動['原字'].lower().endswith('ing') and 詞形.動詞原形((誰.split() or [''])[-1].lower()) == 'go':
        return 句
    if 誰.split()[-1:] in (['were'], ['was']) and 向 in ('into', 'onto') and re.match(' (?:into|onto) (?:the|his|her|their|its|my|our) ', 後) and (動['原字'].lower() not in 問.lower().split()):
        return f"{句[:起]}{誰.rsplit(' ', 1)[0]} came{後}"
    if 動['原形'] == 'pass' and 向 not in _過:
        return 句
    if not 向 or not 1 < len(誰.split()) < 6 or ',' in 誰 or {'was', 'were', 'is', 'are', 'been', 'being', 'be'} & {*誰.lower().split()} or (動['原形'] in _問了什麼(問)):
        return 句
    頭, 後 = (句[:起], 後[len(向) + 1:])
    斷 = min((k for k in (後.find(','), 後.find('.')) if k >= 0), default=len(後))
    後, 尾 = (後[:斷], 後[斷:] or '.')
    地 = re.match(" (?:the|a|an|his|her|their|its|our|my) [a-z][a-z' -]*", 後)
    if 向 in _進:
        新 = f"came {('into' if 地 else 'in')}{後}"
    elif 向 in _出:
        新 = f'left{後}' if 地 or not 後.strip() else f'went away{後}'
    elif 地:
        return f'{誰[0].upper()}{誰[1:]} passed{後}{尾}'
    else:
        return 句
    return f'{頭}{誰} {新}{尾}'

def _問了什麼(問: str) -> set:
    return {詞形.動詞原形(w) for w in re.findall('[a-z]+', 問.lower())} & _動的()

def _換問(問: str) -> str:
    m = re.fullmatch(f"(?P<頭>How many [a-z -]+?) (?P<動>[a-z]+) (?P<向>{'|'.join(sorted((*_進, *_出), key=len, reverse=True))})\\b(?P<後>[^,.?\\d]*)\\?", 問.strip())
    if not m or 詞形.動詞原形(m['動']) not in _動的() or (not _往(問[m.end('動'):])) or (m['動'].endswith('ing') and 詞形.動詞原形(m['頭'].split()[-1]) == 'go') or {'did', 'does', 'do', 'will', 'would', 'can', 'could', 'should', 'must', 'are', 'were', 'is', 'was', 'been', 'be'} & {*m['頭'].split()} or (m['後'].split()[:1] in (['all'], ['total'])):
        return 問
    from 基本.查 import 字式
    if (光 := re.sub(f"(?i),? (?:in (?:all|total)|{字式('合起來')})(?=\\?)", '', 問.strip())) != 問.strip() and _換問(光) == 光:
        return 問
    if m['頭'].split()[-1] in ('were', 'was', 'are', 'is') and m['向'] in _出:
        return 問
    if m['向'] in _進 and (被 := re.fullmatch('(.+) (?:were|was|are|is)', m['頭'])):
        return f"{被[1]} came {('into' if m['後'].strip() else 'in')}{m['後']}?"
    return f"{m['頭']} {('came ' + ('into' if m['後'].strip() else 'in') if m['向'] in _進 else 'left')}{m['後']}?"

def 照題(題: str) -> str:
    句們 = 題文正規.切句(題.strip())
    if len(句們) < 2:
        return 題
    問 = _換問(句們[-1])
    新 = [*(_句(s, 問) for s in 句們[:-1]), 問]
    if 新[:-1] == 句們[:-1] and re.search('\\b(?:were|was|are|is) [a-z]+ (?:in|into)\\b', 句們[-1]):
        return 題
    return 題 if 新 == 句們 else ' '.join(新)
