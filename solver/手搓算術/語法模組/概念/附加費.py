# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
我 = '附加費'

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_name('字表_附加費.json').read_text(encoding='utf-8'))

@lru_cache(1)
def 名目們() -> set:
    全 = json.loads((Path(__file__).resolve().parents[1] / '名目.json').read_text(encoding='utf-8'))['名目']
    return {k for k, v in 全.items() if v.get('付') == 1}

def _名目(字: str, 修們: list) -> str:
    return 字 if 字 in 名目們() else next((w for w in 修們 if w in 名目們()))

def 讀(行們: list) -> list:
    取 = lambda 種: 語.取欄(行們, 種)
    表 = 字表()
    詞, 代, 字, 動 = ({d['號']: d for d in 取(k)} for k in ('詞', '代', '字', '動'))
    角 = [(d['號'], d['角色'], d['誰'], d['依據']) for d in 取('角')]
    if len(動) != 1:
        return []
    號, 做 = next(iter(動.items()))
    頭 = {h for h, d in 詞.items() if d['原形'].lower() in 名目們() or (d['原形'].lower() == 'rate' and any((m['號'] == h and m['修'].lower() in 名目們() for m in 取('修'))))}
    自己是 = 做['原形'].lower() in 名目們()
    if len(頭) + 自己是 != 1 or 做['情形'] != '發生' or (not 自己是 and 做['原形'].lower() not in 表['動作']):
        return []
    名 = next(iter(頭), None)
    數們 = [d for d in 取('數') if d['位'] and d['原字'].lower() not in ('a', 'an', 'the', 'one')]
    if len(數們) != 1 or 數們[0]['值'] in ('x', ''):
        return []
    數, 用 = (數們[0], {號} | 頭)
    主 = [w for a, 色, w, _ in 角 if a == 號 and 色 == '主' and (w != '空')]
    到 = [w for a, 色, w, _ in 角 if a == 號 and 色 in ('到', '處') or (a == 名 and 色 in ('處', '到')) for w in [w]]
    誰 = [w for w in 主 if w not in 頭 and w in {**詞, **代}]
    if len(誰) > 1 or (誰 and 誰[0] in 詞 and (詞[誰[0]]['型別'] not in ('人', '一群人'))):
        return []
    成字 = {h for h, d in 字.items() if d['原字'].lower() in ('%', 'percent')}

    def 掛在(跟) -> bool:
        return 跟 == 名 or (跟 in 成字 | {h for h, d in 詞.items() if d['型別'] == '錢'} and any((w == 跟 and (a == 號 and (色 == '受' and (自己是 or 做['原形'] == 'cost') or (色 == '樣' and 名 in 主)) or (a == 名 and 色 == '內')) for a, 色, w, _ in 角)))
    if not 掛在(數['跟']):
        return []
    用 |= {數['跟'], *誰}
    是成 = 數['原字'].endswith('%') or 'percent' in 數['原字'].lower()
    是元 = '$' in 數['原字'] or 詞.get(數['跟'], {}).get('型別') == '錢' or any((d['號'] == 名 and d['修'].lower() == 'dollar' for d in 取('修')))
    if 是成 == 是元:
        return []
    if 是元 and 做['原形'] in ('be', 'cost') and (名 in 主):
        return []
    for w in 到:
        d = 詞.get(w)
        if d is None or not (d['型別'] == '人' or d['原形'].lower() in 表['帳單']):
            return []
        用.add(w)
    用字 = {f"{d['原字']}@{d['位']}" for h in 用 if (d := {**詞, **代, **字, **動}.get(h))}
    用字 |= {f"{d['修']}@{d['位']}" for d in 取('修') if d['號'] in 用 and d['位'] and (d['修'].lower() in {*表['前面的字'], *名目們()})}
    用字 |= {f"{d['原字']}@{d['位']}" for d in 字.values() if d['原字'].lower() in ('%', 'percent', 'there', *表['前面的字'])}
    return [語.行('附加', _名目(詞[名]['原形'].lower(), [m['修'].lower() for m in 取('修') if m['號'] == 名]) if 名 else 做['原形'].lower(), '多成' if 是成 else '差', 數['值'], 誰[0] if 誰 else '', 號, 數['位'], ' '.join(sorted(用字, key=lambda x: int(x.rpartition('@')[2]))))]
