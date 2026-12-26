# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
import 螺旋語 as 語
from 基本.查 import 查行, 用處的字
_靜 = {'有', '是', '放'}
_其餘 = 用處的字('其餘')

class 不懂(Exception):
    pass

@lru_cache(None)
def _根(字) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

@lru_cache(None)
def 是一種(小, 大) -> bool | None:
    from 常識 import 集合
    if 小 == 大:
        return True
    if not 小.isascii():
        from 基本.中文 import 詞庫
        if 大 == '東西':
            型 = set(詞庫.查(小)['型別'])
            return True if 型 and (not 型 & {'人', '一群人', '動物', '地方', '時間', '度量', '錢'}) else None
        return {'是': True, '否': False}.get(詞庫.屬於(小, {'person': '人', 'animal': '動物'}.get(大, 大)))
    r = 集合.屬於(小, 大)
    if r['種'] != '答' or r['值'] is None:
        if (r['種'] == '缺' or r['句'].startswith('(疑 類')) and 集合.往上有(小, 大):
            return True
        return False if r['種'] == '缺' and 集合.一定不是(小, 大) else None
    if r['值'] == 1 and '(圈 ' in r['句'] and 集合.跳了一類(小, 大):
        return False if 集合.一定不是(小, 大) else None
    return r['值'] == 1 and r['方式'] != '部分'

@lru_cache(None)
def _什麼人都可能是() -> frozenset:
    import json
    from pathlib import Path
    return frozenset((_根(w) for w in json.loads((Path(__file__).resolve().parents[1] / '字義.json').read_text(encoding='utf-8'))['不含']['什麼人都可能是']))

class _文:

    def __init__(self, 行們):
        self.料 = [查行(x) for x in 行們]

    def 身(self, 號句) -> tuple:
        h, k = 號句.split('@')
        料 = self.料[int(k) - 1]
        if 料.是代(h):
            return ('代', 號句)
        主 = 料.誰(h, '屬')
        d = 料.卡[h]
        名字 = 料.型別(h) == '人' and d['原字'][:1].isupper() and (d['單複'] == '單') and (not d['屬於'])
        return (_根(d['原形']) if not 名字 else d['原字'], 料.字(主[0]) if 主 else '', () if 名字 else tuple(sorted((m['修'].lower() for m in 料.修.get(h, []) if m['修'].lower() not in ('same', 'own')))))

def 讀全(行們們: list) -> list:
    from 概念 import 有一群
    文, 出 = (_文(行們們), [])
    for k, 料 in enumerate(文.料, 1):
        if 'only' in 料.有字 and any((v['情形'] == '沒做' for v in 料.動們)):
            raise 不懂('not only 是有做還是沒做，看不出')
        if 料.全部('角', 角色='比') or 料.全部('角', 角色='倍') or any((n['乘'] or '/' in n['值'] for n in 料.全部('數'))):
            raise 不懂(f'有比較、幾倍或幾分之幾，要先算出來')
        if (沒數 := [h for h, d in 料.卡.items() if not 料.是代(h) and (not any((n['值'].isdigit() for n in 料.數.get(h, [])))) and (d['原字'].lower() in _其餘 or (d.get('單複') == '多' and any((m['修'].lower() in _其餘 for m in 料.修.get(h, [])))))]):
            raise 不懂(f"{料.卡[沒數[0]]['原字']} 有幾個要先算出來")
        兩個都 = {d['號'] for d in 料.全部('用處') if d['哪種'] == '全部' and d['原字'].lower() == 'both'} - {r['號'] for r in 料.全部('角', 角色='每')}
        for x in 語.取欄(有一群.一句(料, k), '有'):
            h = x['號'].split('@')[0]
            if h not in 料.卡:
                continue
            if x['單位']:
                raise 不懂(f"{x['值']} {x['單位']} 的 {x['名']} 不是幾個")
            事 = [r for r in 料.全部('角', 誰=h) if r['號'] in 料.類]
            if any((r['角色'] == '主' for r in 事)) and (not any((r['角色'] == '受' for r in 事))):
                動 = '是'
            else:
                動 = next((v['原形'] for r in 事 for v in 料.動們 if v['號'] == r['號']), '')
            類 = 料.類.get(事[0]['號'], '') if 事 else ''
            主 = [r for e in dict.fromkeys((r['號'] for r in 事)) for r in 料.誰(e, '主') if r != h and r in 料.卡]
            if 兩個都 & {r['號'] for r in 事}:
                raise 不懂('both 是一人一份，還是一起這麼多')
            各 = '各' if len(主) > 1 and any((料.誰(r['號'], '每') for r in 事)) else ''
            名 = _根(料.卡[h]['原形']) if 料.卡[h].get('原形') else ''
            出.append(語.行('筆', f'{h}@{k}', ' '.join((f'{m}@{k}' for m in 主)), 名, ' '.join(sorted((m['修'].lower() for m in 料.修.get(h, [])))), x['值'], f'{類}:{動}', 各 or ('' if x['情形'] == '有' else x['情形'])))
    return 出
