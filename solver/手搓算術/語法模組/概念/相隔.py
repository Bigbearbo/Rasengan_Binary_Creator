# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 概念.大小 import _是, 料

@lru_cache(None)
def 字(類: str):
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))[類]

def _修(查, 號) -> set:
    return {m['修'].lower() for m in 查.修.get(號, [])}

def _兩個(查, 動):
    們 = 查.誰(動, '主')
    if len(們) == 2 and all((x in 查.卡 and 查.卡[x].get('單複') != '多' for x in 們)):
        return tuple(們)
    if len(們) != 1 or 們[0] not in 查.卡 or (查.卡[們[0]].get('單複') or 查.卡[們[0]].get('線索')) != '多':
        return None
    幾 = [n['值'] for n in 查.全部('數') if n['跟'] == 們[0]]
    return (們[0], '互相') if 幾 in ([], ['2'], ['both']) else None

def _往哪(查, 動們) -> tuple:
    出, 用 = (set(), [])
    for r in (r for 組 in 查.角.values() for r in 組):
        if r['角色'] in ('處', '到') and 查.卡.get(r['誰'], {}).get('原形') in ('direction', 'way'):
            出 |= {'離開'} if 'opposite' in _修(查, r['誰']) else {'同向'} if 'same' in _修(查, r['誰']) else {'?'}
            用.append(r['誰'])
    for v in 動們:
        if 'each other' in _修(查, v):
            出 |= {'靠近'} if any((r['依據'].startswith('toward') for r in 查.角.get(v, []))) else {'離開'} if 'away' in _修(查, v) else {'?'}
    return (出.pop() if len(出) == 1 else '?' if 出 else '', 用)

def _起點(查, 動們, 說了方向: bool) -> tuple:
    們, 用 = ([], [])
    for v in 動們:
        for r in 查.角.get(v, []):
            誰, 卡 = (r['誰'], 查.卡.get(r['誰'], {}))
            if r['角色'] == '量' and _是(('度量',), 誰) and ((查.字(r['依據']).lower() if r['依據'] in 查.卡 else '') in 字('隔著')):
                們 += [(n['值'], 卡['原形']) for n in 查.全部('數') if n['跟'] == 誰]
                用.append(誰)
            elif r['角色'] in ('處', '從', '受') and _是(('地方',), 誰) and (_修(查, 誰) & {'same'} or (說了方向 and r['角色'] != '處' and (卡['單複'] == '單') and (not any((d['怎麼'] == '誰的' for d in 查.全部('提到', 號=誰)))))) and (卡['原形'] not in ('direction', 'way')) and (not _不相干(查, 誰)):
                們.append(('0', ''))
                用.append(誰)
            elif r['角色'] == '共' and (說了方向 or 查.動的[v]['原形'] in 字('出發')):
                們.append(('0', ''))
    們 = [*dict.fromkeys(們)]
    return (們[0] if len(們) == 1 else None if not 們 else ('?', ''), 用)

def _不相干(查, 號) -> bool:
    們 = [r for 組 in 查.角.values() for r in 組 if r['誰'] == 號]
    from 基本.查 import 用處的字
    路 = {'way', 'path', 'road', 'line'} & {*查.卡[號].get('屬於', '').split(), 查.卡[號].get('原形')} or 查.卡[號].get('原形') in 用處的字('繞著走的地方')
    return bool(們) and all((r['角色'] in ('處', '時') and (路 or (_是(('時間',), 號) and _修(查, 號) & {'same'})) for r in 們))

def 讀(行們: list) -> list:
    查 = 料(行們)
    動們 = [v for v in 查.動們 if v['位']]
    if not 動們 or any((v['情形'] not in ('發生', '還沒') for v in 動們)):
        return []
    類 = {d['號']: d['類'] for d in 查.全部('類')}
    走 = [v['號'] for v in 動們 if 類.get(v['號']) == '移動' or v['原形'] in 字('出發')]
    走 = [v['號'] for v in 動們 if v['號'] in 走 or (走 and 類.get(v['號']) == '是' and any((r['角色'] == '量' and r['依據'] in 查.卡 and (查.字(r['依據']).lower() in 字('隔著')) for r in 查.角.get(v['號'], []))))]
    時們 = lambda v: [(r['誰'], n['值']) for r in 查.角.get(v, []) if r['角色'] == '時' and _是(('時間',), r['誰']) for n in 查.全部('數') if n['跟'] == r['誰']]
    依 = f"{動們[0]['原字']}@{動們[0]['位']}"
    if len(動們) == 1 and (not 走):
        v = 動們[0]['號']
        兩, 量 = (_兩個(查, v), [r for r in 查.角.get(v, []) if r['角色'] == '量' and _是(('度量', '時間'), r['誰']) and (r['依據'] in 查.卡)])
        if 動們[0]['原形'] in 字('碰面') and 兩 and (len((時 := 時們(v))) == 1):
            return [語.行('相隔', *兩, v, '碰面', 時[0][1], 查.卡[時[0][0]]['原形'], 依, '相隔')]
        if 類.get(v) != '是' or len(量) != 1:
            return []
        度, 說 = (量[0]['誰'], 查.字(量[0]['依據']).lower())
        if _是(('時間',), 度) and 說 not in 字('在前面'):
            return []
        值 = [n['值'] for n in 查.全部('數') if n['跟'] == 度]
        主 = 查.誰(v, '主')
        if len(值) != 1 or (主 and (not _是(('人', '一群人', '動物', '車', '代', *(('不明',) if 說 in 字('在前面') else ())), 主[0]))) or (主 and 主[0] in 查.卡 and _是(('代',), 主[0]) and (not 時們(v))):
            return []
        if 說 in 字('隔著') and 兩:
            return [語.行('相隔', *兩, v, '', 值[0], 查.卡[度]['原形'], 依, '相隔')]
        if 說 in (*字('在前面'), *字('在後面')) and len(主) == 1:
            return [語.行('相隔', 主[0], '空', v, '領先' if 說 in 字('在前面') else '落後', 值[0], 查.卡[度]['原形'], 依, '相隔')]
        return []
    if len(走) != len(動們) or not (兩 := _兩個(查, 走[0])) or any((查.誰(v, '主') != 查.誰(走[0], '主') for v in 走)):
        return []
    方向, 說的 = _往哪(查, 走)
    一起 = any((_是(('時間',), r['誰']) and _修(查, r['誰']) & {'same'} for v in 走 for r in 查.角.get(v, [])))
    起, 用 = _起點(查, 走, bool(方向) or 一起)
    if 方向 == '?' or (not 方向 and 起 is None) or (起 and 起[0] == '?'):
        return []
    用過 = {*用, *說的, *兩}
    其他 = [k for k, d in 查.卡.items() if d.get('位') and (not 查.是動(k)) and (not _是(('字', '代'), k)) and (k not in 用過) and (not _不相干(查, k))]
    數多 = [n for n in 查.全部('數') if n['位'] and n['跟'] not in 用過]
    if 其他 or 數多:
        return []
    return [語.行('相隔', *兩, 走[-1], 方向, *(起 or ('空', '')), 依, '相隔')]

def 問碰面(問句: str) -> str:
    import 數詞
    字們 = 問句.lower().rstrip('?').split()
    if 'again' in 字們 or any((b == 'time' and a in 數詞.第幾 and (a != 'first') for a, b in zip(字們, 字們[1:]))):
        return 問句
    import 基本
    行 = 基本.讀(問句) if 問句.isascii() and (not any((c.isdigit() for c in 問句))) else []
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    幾 = [詞[n['跟']] for n in 語.取欄(行, '數') if n['值'] == 'x' and n['跟'] in 詞]
    if len(幾) != 1 or 幾[0]['型別'] != '時間' or 幾[0]['原形'] == 'time' or (not {d['原形'] for d in 語.取欄(行, '動')} & {*字('碰面')}):
        return 問句
    return f"How many {幾[0]['原字']} does it take for them to meet?"

def 從先走的算(問句: str, 前: str, 後: str):
    import re
    字們 = re.findall('[a-z0-9]+', 問句.lower())
    if 'after' not in 字們:
        迄 = next((i for i, w in enumerate(字們) if w in ('before', 'when', 'until')), 0)
        前段 = {*字們[:迄]}
        return bool(前段 & {*前.lower().split()} - {*後.lower().split()} or 'first' in 前段)
    後段 = 字們[字們.index('after') + 1:]
    走 = lambda w: any((w.startswith(x) for x in (*字('出發'), 'leav', 'left')))
    k = next((i for i, w in enumerate(後段) if 走(w)), None)
    if k is None:
        return False
    誰 = {w for w in 後段[:k] if w not in ('the', 'a', 'an', 's', 'has', 'have')}
    頭, 尾 = ({*前.lower().split()} - {*後.lower().split()}, {*後.lower().split()} - {*前.lower().split()})
    if not 誰:
        次 = next((w for w in 後段[k + 1:] if w in 頭 | 尾), '')
        return 次 in 頭
    if 誰 & 頭 or 'first' in 誰 or 誰 & {'earlier', 'slower'}:
        return True
    return False if 誰 & 尾 or 誰 & {'second', 'later', 'it', 'faster', 'other'} else None

def 從出發的地方(問句: str, 地: set) -> bool:
    import re
    if not re.search('\\bfrom\\b', 問句.lower()):
        return True
    m = re.search('\\bfrom (?:(?:the|their|its|his|her|same|where) )*([a-z]+)(?: ([a-z]+))?', 問句.lower())
    return bool(m) and (m[1].startswith('start') or (m[1] in ('beginning', 'origin', 'home', 'they') and (m[1] != 'home' or 'home' in 地)) or bool({m[1], m[2]} & 地))
