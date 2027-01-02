# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
import 拆兩句
import 接基本行
import 螺旋語 as 語

@lru_cache(None)
def _方向() -> dict:
    import json
    import 載入
    類 = {}
    for x in 載入.檔('英文階梯/概念表_分/移轉_得失.jsonl').read_text(encoding='utf-8').splitlines():
        if x.strip() and (d := json.loads(x))['細類'] in ('地方·拿出去', '地方·放進來'):
            類.setdefault(d['詞'], set()).add({'地方·拿出去': 'from', '地方·放進來': 'to'}[d['細類']])
    return {w: next(iter(k)) for w, k in 類.items() if len(k) == 1}

def 拆(句: str) -> list:
    行們 = 接基本行.基本行(句)
    動, 角, 數 = (語.取欄(行們, '動'), 語.取欄(行們, '角'), 語.取欄(行們, '數'))
    詞 = {d['號']: d for d in [*語.取欄(行們, '詞'), *語.取欄(行們, '代')] if d['位']}
    if 句.rstrip().endswith('?') or len(動) != 2 or 動[0]['原形'] != 'have' or (動[1]['情形'] != '發生') or (len(數) != 1) or (數[0]['怎麼跟'] != '幾個') or (數[0]['跟'] not in 詞):
        return []
    誰, 物, 被 = ([r['誰'] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] == '主'], 詞[數[0]['跟']], 動[1])
    數位, 物尾, 被位 = (int(數[0]['位']), int(物['位']) + len(物['原字']), int(被['位']))
    往 = _方向().get(被['原形'])
    if not 往 or len(誰) != 1 or 誰[0] not in 詞 or 句[物尾:被位].strip() or (int(動[0]['位']) > 數位) or 句[int(動[0]['位']) + len(動[0]['原字']):數位].strip():
        return []
    人 = (int(詞[誰[0]]['位']), int(詞[誰[0]]['位']) + len(詞[誰[0]]['原字']))
    if ',' in 句[:人[0]] or 句[人[1]:int(動[0]['位'])].strip():
        return []
    受格 = {'she': 'her', 'he': 'him', 'they': 'them', 'we': 'us', 'i': 'me'}.get(句[:人[1]].lower())
    人塊 = 受格 or (0, 人[1])
    被尾 = 被位 + len(被['原字'])
    是 = ' were ' if 物.get('單複') == '多' else ' was '
    return 拆兩句.寫(句, [(數位, 物尾), 是, (被位, 被尾), f' {往} ', 人塊, (被尾, len(句))])
