# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '留下句'
_快: dict = {}

def _式(詞們) -> str:
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) + ')'

def _型(鍵: str):
    if 鍵 not in _快:
        import 每句出事實 as M
        s = _表['句型'][鍵]
        for k, v in {'{除}': _表['句型']['除'], '{全}': _表['句型']['全'], '{份}': _表['句型']['份'], '{物後}': _表['句型']['物後'], '{分}': M._分片.replace('(?P<f>', '(?:'), '{主}': M._主片, '{停}': _式(_表['停詞']), '{離去}': '(?:(?:(?:is|are|was|were|has been|have been|had been|gets?|got) (?:then |later )?(?:' + M._被失 + '|' + _式(_表['被動移出']) + '))|' + _式(_表['離去謂語']) + ')'}.items():
            s = s.replace(k, v)
        for k, v in {'{份}': _表['句型']['份'], '{停}': _式(_表['停詞']), '{分}': M._分片.replace('(?P<f>', '(?:')}.items():
            s = s.replace(k, v)
        _快[鍵] = re.compile(s)
    return _快[鍵]

def _動類(v: str):
    import 共用前處理
    import 每句出事實 as M
    v = v.lower()
    if v in _表['留動'] or 共用前處理.原形(v.split()[0]) in _表['留動']:
        return '留'
    return '移出' if (M._方向().get(v) or M._方向().get(v.split()[0])) == '失' or 共用前處理.原形(v.split()[0]) in _表['移出動'] else None

def _物(讀者, 字, 主):
    import 每句出事實 as M
    帳物 = {o for p, o in 讀者.見 if 主 is None or p == 主}
    if not 字 or 字 in ('them', 'it', 'that'):
        return 讀者.物最近 if 讀者.物最近 in 帳物 else next(iter(帳物)) if len(帳物) == 1 else None
    物 = 讀者.物名(字)
    if 物 in 帳物:
        return 物
    頭 = 字.split()[-1]
    if 頭 == 'money' and 'dollar' in 帳物:
        return 'dollar'
    單 = {M._幹(m[1]) for m in re.finditer('\\d+(?:\\.\\d+)? ([a-z]+) of (?:[a-z]+ )?' + re.escape(頭) + '\\b', getattr(讀者, '原文', '') or '')} & 帳物
    return next(iter(單)) if len(單) == 1 else None

def _持者(讀者, 物):
    return sorted({p for p, o in 讀者.見 if o == 物 and p not in (None, '外', '*')})

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    s = 句.strip().rstrip('.!').strip()
    if not _型('像').search(s):
        return '不歸'
    m = _型('主動').match(s)
    被 = None if m else _型('被動').match(s)
    類 = _動類(m['v']) if m else '移出' if 被 else None
    if 類 is None:
        return '不歸'
    擋 = f'【規則守門】「{句.strip()[:70]}」是「全部…除了 X」，讀不全就不猜'
    m = m or 被
    g = m.groupdict()
    數 = M._數們(句)
    份 = [x for x in 數 if m.start('q') <= x[0] < m.end('q')]
    if len(數) != len(份) or len(份) > 1:
        return 擋
    字們 = {x.lower() for x in (g.get('x1'), g.get('x2'), g.get('x3')) if x and x.lower() not in ('them', 'it')}
    收 = None
    if 被:
        主 = None
    else:
        主 = 讀者.主(g['s'])
        if not 主:
            return 擋
    物們 = {_物(讀者, w, None) for w in 字們} or {_物(讀者, None, 主 if 主 and any((p == 主 for p, _ in 讀者.見)) else None)}
    if len(物們) != 1 or None in 物們:
        return '不歸' if 被 and 字們 else 擋
    物 = next(iter(物們))
    持 = _持者(讀者, 物)
    帳主 = 主 if 主 in 持 else 持[0] if len(持) == 1 else None
    if 帳主 is None:
        return 擋
    尾 = (g.get('尾') or '').strip()
    if g.get('b') or 尾:
        mt = _型('給誰').match(尾) if 尾 else None
        if g.get('b') or mt:
            收 = 讀者.主(g.get('b') or mt['b'], 受=True, 排=主)
            if not 收 or 收 == 主:
                return 擋
        elif not _型('閒尾').match(尾):
            return 擋
    簿 = 讀者.簿
    物號 = 簿.物號(物)
    原 = f'{簿.人號(帳主)}.{物號}@t{讀者.t}'
    明, 餘 = (簿.新量名('寫明'), 簿.新量名('其餘'))
    簿.量名[明] = 簿.量名[餘] = None
    q = g['q'].lower()
    ID = f'LV{句號}.{len(簿.事實)}'
    if re.fullmatch('\\d+(?:\\.\\d+)?', q):
        簿.量名[明] = Fraction(q)
    else:
        f = M._分值(q)
        if f is None or not 0 <= f <= 1:
            return 擋
        簿.事實.append(('比較', ID + 'q', 讀者.t, 明, 原, 物號, '倍', M._百分式(讀者, q) or f))
        簿.行角色[ID + 'q'] = f'角色=寫明那份占原量 句{句號} "{q}"'
        教材.註(簿, ID + 'q', _名)
    簿.事實.append(('加總', ID, 讀者.t, 原, [明, 餘]))
    簿.行角色[ID] = f'角色=全部除了 句{句號} "{q}"'
    教材.註(簿, ID, _名)
    for x in 份:
        簿.數格[句號, x[0]] = {'格': 明, '值': x[2], '文': x[3], '主': 帳主, '物': 物, '角色': '留下' if 類 == '移出' else '移出'}
    出 = 餘 if 類 == '移出' else 明
    簿.量角色[出] = {'句': 句號, '文': 句, '角色': '全部除了 X 的移出量', '由': []}
    讀者.移轉(句號, (None, None, 出, f'all but {q}'), 帳主, 收 or '外', 物, '給出')
    教材.註(簿, 簿.事實[-1][1], _名)
    if 類 == '移出':
        差 = f'{原} - {簿.人號(帳主)}.{物號}@t{讀者.t}'
        讀者.教材問標 = list(getattr(讀者, '教材問標', None) or []) + [{'_比例鍵': f'{_名}{句號}', '優先': True, '選': lambda q, _r=讀者, _項=(句號, s, 帳主, 物, 差): _問(_r, _項, q)}]
    return None

def _問(讀者, 項, q: str):
    import 共用前處理
    句號, 句, 帳主, 物, 差 = 項
    m = _型('問動').match(q.strip())
    if not m:
        return None
    原 = lambda t: [共用前處理.原形(w) for w in re.findall('[a-z]+', t.lower())]
    v = 共用前處理.原形(m['v'].split()[0].lower())
    身 = (getattr(讀者, '句們', None) or [])[:-1]
    if [i for i, x in enumerate(身) if v in 原(x)] != [句號] or not set(原(m['尾'] or '')) <= set(原(句)):
        return None
    if m['o'] and _物(讀者, m['o'].lower(), 帳主) != 物:
        return None
    if m['s'] and 讀者.主(m['s']) != 帳主:
        return None
    return ('量', 差)
