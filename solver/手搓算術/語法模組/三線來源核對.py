# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import json
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent

def _正(x):
    try:
        return F(str(x))
    except (ValueError, ZeroDivisionError):
        return None

def 核對(格們, 證據):
    if not 證據 or 證據.get('核實') is not True:
        return {'狀態': '未明', '問題': ['缺經核實來源']}
    問題 = []
    事 = 證據.get('事件') or []
    句到事 = {}
    for i, e in enumerate(事):
        for h in e.get('句號們') or []:
            句到事.setdefault(h, set()).add(i)
    對到 = {}
    次序 = []
    未明 = []
    for g in [g for g in 格們 if g.get('角色') == '移轉']:
        hs = set(g.get('句號們') or [])
        if not hs:
            未明.append(f"缺來源:格{g['序']}")
            continue
        es = set().union(*[句到事.get(h, set()) for h in hs])
        if not es:
            未明.append(f"句號沒有核實證據:格{g['序']}")
            continue
        if len(es) >= 2:
            問題.append(f"不同事件誤合:格{g['序']}←" + ','.join((f'E{i + 1}' for i in sorted(es))))
            for i in es:
                對到.setdefault(i, []).append(g['序'])
            continue
        i = next(iter(es))
        對到.setdefault(i, []).append(g['序'])
        次序.append(i)
        e = 事[i]
        if (g['給'], g['收']) == (e['收'], e['給']) and e['給'] != e['收']:
            問題.append(f"方向反轉:格{g['序']}")
        elif g['給'] != e['給']:
            問題.append(f"給方錯綁:格{g['序']}（{g['給']}≠{e['給']}）")
        elif g['收'] != e['收']:
            問題.append(f"收方錯綁:格{g['序']}（{g['收']}≠{e['收']}）")
        if g['物'] != e['物'] or _正(g['量']) != _正(e['量']):
            問題.append(f"事件量不符:格{g['序']}")
    for i, gs in 對到.items():
        if len(gs) >= 2:
            問題.append(f'同事件重算:E{i + 1}←格' + ','.join(map(str, gs)))
    for i in range(len(事)):
        if i not in 對到:
            問題.append(f'遺漏事件:E{i + 1}')
    唯一次序 = list(dict.fromkeys(次序))
    if 證據.get('順序已核實') and 唯一次序 != sorted(唯一次序):
        問題.append('已核實事件順序不符')
    事位 = {}
    k = 0
    for g in 格們:
        if g.get('角色') == '移轉':
            k += 1
            for i, gs in 對到.items():
                if g['序'] in gs:
                    事位.setdefault(i, k)
    觀 = 證據.get('觀測') or []
    見 = set()
    for g in [g for g in 格們 if g.get('角色') == '量·持有']:
        hs = set(g.get('句號們') or [])
        o = next((j for j, o in enumerate(觀) if hs and hs <= set(o.get('句號們') or [])), None)
        if o is None:
            未明.append(f"觀測句號沒有核實證據:格{g['序']}")
            continue
        見.add(o)
        ob = 觀[o]
        if (g['主'], g['物'], _正(g['量'])) != (ob['主'], ob['物'], _正(ob['量'])):
            問題.append(f"觀測量不符:格{g['序']}")
        要時 = 0 if ob.get('錨') == '期初' else 事位.get(ob.get('錨'))
        if 要時 is None or g['時點'] != 要時:
            問題.append(f"觀測時點錯綁:格{g['序']}（t{g['時點']}，證據在 {ob.get('錨')} 之後＝t{要時}）")
    for j in range(len(觀)):
        if j not in 見:
            問題.append(f'遺漏觀測:O{j + 1}')
    if 問題:
        return {'狀態': '來源不符', '問題': 問題 + 未明}
    return {'狀態': '未明' if 未明 else '來源相符', '問題': 未明}

def 格自線源(表文, 線源):
    名 = {}
    for l in 表文.splitlines():
        m = re.match('名\\s+(人\\d+|物\\d+)\\s*=\\s*([^;]+)', l)
        if m:
            名[m.group(1)] = m.group(2).strip()
    行們 = 表文.splitlines()
    格們 = []
    for s in 線源 or []:
        if s.get('kind') not in ('transfer', 'observation'):
            continue
        l = 行們[s['line'] - 1].split('#')[0].strip()
        o = s.get('origin') or {}
        refs = list((o.get('event') or o.get('fact') or {}).get('refs') or [])
        t = int(re.match('t(\\d+)', l).group(1))
        值 = re.findall('(?:x\\d+=)?(-?\\d+(?:/\\d+)?)\\)\\s*$', l)
        if s['kind'] == 'transfer':
            m = re.search('移轉\\((\\S+)\\s*->\\s*(\\S+),\\s*(物\\d+)', l)
            格們.append({'序': len(格們) + 1, '角色': '移轉', '給': 名.get(m.group(1), m.group(1)), '收': 名.get(m.group(2), m.group(2)), '物': 名.get(m.group(3)), '量': 值[0] if 值 else None, '句號們': refs, '時點': t})
        else:
            m = re.search('量\\((人\\d+),\\s*(物\\d+)', l)
            格們.append({'序': len(格們) + 1, '角色': '量·持有', '主': 名.get(m.group(1)), '物': 名.get(m.group(2)), '量': 值[0] if 值 else None, '句號們': refs, '時點': t})
    return 格們

def 證據自manifest(m):
    if not m:
        return None
    事 = m.get('events') or []
    位 = {e['eid']: i for i, e in enumerate(事)}
    return {'核實': m.get('verified') is True, '順序已核實': m.get('verified') is True, '事件': [{'給': e['source'], '收': e['recipient'], '物': e['item'], '量': e['amount'], '句號們': e.get('refs') or []} for e in 事], '觀測': [{'主': o['owner'], '物': o['item'], '量': o['value'], '句號們': o.get('refs') or [], '錨': '期初' if o.get('anchor') == 'initial' else 位.get(o.get('anchor'))} for o in m.get('observations') or []]}

def 四欄(答, 核, 標答=None, 主答採用=False):
    return {'工具可算': 答 is not None, '來源核實': 核['狀態'], '主答採用': 主答採用, '標答相同': None if 標答 is None or 答 is None else _正(答) == _正(標答)}

def 重播141(目錄, 出=None):
    import 三線合併 as T
    d = Path(目錄)
    rows = json.loads((d / 'cases141.json').read_text(encoding='utf-8'))
    ctl = json.loads((d / 'controls141.json').read_text(encoding='utf-8'))
    結 = []
    for r in rows + [dict(c, family='reorder', arm='control') for c in ctl]:
        解 = T.解表(r['table'], 題號='LOGIC141:' + r['id'])
        答 = 解['答']
        格 = 格自線源(r['table'], r['line_sources'])
        核 = 核對(格, 證據自manifest(r.get('source_manifest')))
        期 = (r.get('source_audit') or {}).get('state')
        結.append({'id': r['id'], 'family': r.get('family'), 'arm': r.get('arm'), '答': 答, 'gold': r.get('gold'), '四欄': 四欄(答, 核, r.get('gold')), '核': 核, '期望來源': 期})
    控 = []
    for r in rows[:16]:
        格 = 格自線源(r['table'], r['line_sources'])
        控.append(核對(格, None)['狀態'])
        控.append(核對(格, dict(證據自manifest(r['source_manifest']), 核實=False))['狀態'])
    from collections import Counter
    c = Counter()
    for x in 結:
        對 = x['四欄']['標答相同']
        c['表'] += 1
        c[f"核={x['核']['狀態']}"] += 1
        c['跟LOGIC141判同' if x['核']['狀態'] == x['期望來源'] else '跟LOGIC141判不同'] += 1
        if x['期望來源'] == '來源不符' and x['family'] != 'reorder':
            c['綁錯'] += 1
            c['綁錯且答案剛好對' if 對 else '綁錯且答錯或拒'] += 1
            if 對 and x['核']['狀態'] == '來源不符':
                c['綁錯且答案剛好對→抓到'] += 1
    c['無來源控制=未明'] = sum((s == '未明' for s in 控))
    c['無來源控制'] = len(控)
    摘 = {'計數': dict(c), '不同': [x for x in 結 if x['核']['狀態'] != x['期望來源']][:10]}
    if 出:
        Path(出).write_text(json.dumps({'摘要': 摘, '逐表': 結}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    return 摘
if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '重播141':
        print(json.dumps(重播141(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None), ensure_ascii=False, indent=1, default=str))
    else:
        print(__doc__)
