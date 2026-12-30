# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def 花多久(句: str, 行: list) -> tuple:
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    數 = {d['跟']: d for d in 語.取欄(行, '數') if d['位'] and d['值'].isdigit()}
    們 = []
    for 號, d in 詞.items():
        if d['型別'] == '時間' and 號 in 數:
            前 = [w for w in 句[:int(數[號]['位'])].lower().split() if w not in ('the', 'next')]
            if 前 and 前[-1] in ('in', 'over'):
                們.append((數[號], d))
    return 們[0] if len(們) == 1 else ()

def 那幾天做的(句: str) -> set:
    import 基本
    行 = 基本.讀(句)
    if not (久 := 花多久(句, 行)) or any((d['哪種'] == '其餘' for d in 語.取欄(行, '用處'))):
        return set()
    受 = {d['誰'] for d in 語.取欄(行, '角') if d['角色'] == '受'}
    return {d['值'] for d in 語.取欄(行, '數') if d['跟'] in 受 and d['跟'] != 久[1]['號'] and d['值'].isdigit()}

def 換句(句: str) -> str:
    if not 句.endswith('.') or not any((c.isdigit() for c in 句)):
        return 句
    import 基本
    行 = 基本.讀(句)
    if not (久 := 花多久(句, 行)):
        return 句
    幾, 段 = 久
    if 句[int(幾['位']) + len(幾['原字']):int(段['位'])].strip():
        return 句
    動 = next(iter(語.取欄(行, '動')), None)
    迄 = int(段['位']) + len(段['原字'])
    尾 = 句[迄:-1]
    配 = next((m for x in 字()['尾巴'] if (m := re.fullmatch(x, 尾))), None)
    from 詞形 import 單
    if 配 and 配.groupdict().get('段') and (單(配['段']) != 單(段['原字'])):
        return 句
    if not 動 or int(動['位']) > int(幾['位']) or (尾 and (not 配)):
        return 句
    前 = 句[:int(幾['位'])].split()
    while 前 and 前[-1].lower() in ('the', 'next', 'in', 'over'):
        前.pop()
    if 前 and 前[-1].lower() in 字()['一樣多']:
        前.pop()
    return f"{' '.join(前)} in {幾['原字']} {段['原字']}."

def 換問(問: str) -> str:
    from 詞形 import 單
    from 單位換算 import 時間單位
    m = re.search(字()['那幾天'], 問)
    return f"{問[:m.start()]}each {單(m['段'])}?" if m and 單(m['段']) in 時間單位() else 問
