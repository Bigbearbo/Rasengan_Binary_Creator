# -*- coding: utf-8 -*-
from __future__ import annotations
import copy
import json
import re
from fractions import Fraction
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '繞周句'

def _式(鍵):
    圈 = '|'.join(sorted(map(re.escape, _表['圈數']), key=len, reverse=True)) + '|' + _表['圈數式'].replace('(?P<n>', '(?:')
    return _表['句型'][鍵].replace('{移動}', '|'.join(map(re.escape, _表['移動']))).replace('{圈數}', 圈).replace('{底}', _表['句型']['底']).replace('{事件名}', '|'.join(map(re.escape, _表['事件名'])))

def _圈值(w):
    if not w:
        return None
    w = w.lower()
    if w in _表['圈數']:
        return Fraction(_表['圈數'][w])
    m = re.fullmatch(_表['圈數式'], w)
    return Fraction(m['n']) if m else None

def _底指圖形(底, 前句) -> bool:
    import 圖形
    圖詞, _ = 圖形._圖形們()
    前 = list(前句 or [])
    if not any((re.search('(?i)\\b' + 圖形._字式(圖詞) + '\\b', x) for x in 前)):
        return False
    底 = 底.lower()
    if 底 == 'it' or 底.startswith('its ') or 底.endswith(' of it'):
        return True
    m = re.search("\\bthe ([a-z]+)(?:'s [a-z]+)?$", 底)
    return bool(m and m[1] in set(圖詞) | 圖形.圖形物名(前))

def 讀(讀者, 句號: int, 句: str):
    import 世界事實 as W
    import 每句出事實 as M
    import 教材
    s = 句.strip()
    m = re.match(_式('繞周'), s, re.I)
    if not m:
        return '不歸'
    圈1, 圈2 = (_圈值(m['圈']), _圈值(m['圈2']))
    if 圈1 and 圈2:
        return '不歸'
    圈 = 圈1 or 圈2 or Fraction(1)
    if not _底指圖形(m['底'], (getattr(讀者, '句們', None) or [])[:句號]):
        return '不歸'
    mr = re.search('(?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) (?:per|a|an|each|every) (?P<t>[a-z]+)$', m['率'])
    if not mr or not str(W.量綱(mr['u'])[0] or '').startswith('長度'):
        return '不歸'
    快, 率快 = (M._簿快照(讀者), copy.deepcopy(W._率狀(讀者)))
    周 = W.幾何求格(讀者, f"What is its perimeter in {mr['u']}?", '周長')
    if not 周:
        return f"【規則守門】「around {m['底']}」指前文圖形，幾何等式求不出周長（不猜）"
    周格, _ = 周
    起, 終 = (m.end('動') + 1, m.end('圈2') if m['圈2'] else m.end('底'))
    剩 = s[:起] + ' ' * (終 - 起) + s[終:]
    簿 = 讀者.簿
    前長 = len(簿.事實)
    r = W.率句(讀者, 句號, 剩)
    率們 = [f for f in 簿.事實[前長:] if f[0] == '率']
    if r is not None or len(率們) != 1:
        M._簿還原(讀者, 快)
        讀者.率量 = 率快
        return '不歸'
    路, 時, 物 = (率們[0][3], 率們[0][4], 率們[0][5])
    d路 = next((d for d in W._率狀(讀者) if d['名'] == 路), None)
    if not d路 or not str(W.量綱(d路['單位'])[0] or '').startswith('長度') or W._知(簿, 路) is not None:
        M._簿還原(讀者, 快)
        讀者.率量 = 率快
        return '不歸'
    t = getattr(讀者, 't', 0)
    ID = f'RZ{句號}'
    簿.事實.append(('比較', ID, t, 路, 周格, 物, '倍', 圈))
    簿.行角色[ID] = f'角色=繞周路程 句{句號} 圈數={圈}'
    教材.註(簿, ID, _名)
    d路['連'] = True
    讀者.未接 = set(getattr(讀者, '未接', set()) or set()) - {路}
    讀者.教材問標 = list(getattr(讀者, '教材問標', None) or []) + [{'_比例鍵': f'繞周{句號}', '優先': True, '選': lambda q, _讀者=讀者, _路=路, _u=mr['u'], _動=m['動']: _問幾圈(_讀者, q, 圈, 句號) or _問時長(_讀者, q) or _問路程(_讀者, q, _路, _u, _動, 時)}]
    return None

def _問幾圈(讀者, q, 走圈, 句號):
    import 世界事實 as W
    m = re.match(_表['句型']['問幾圈'], q.strip())
    if not m:
        return None
    w = m['n'].lower()
    n = {'half': Fraction(1, 2)}.get(w) or (Fraction(w) if w[0].isdigit() else Fraction(1))
    if W.率問(讀者, f"How many {m['u']} does it take?" if m['u'] else 'How long does it take?') is not None:
        return None
    if n == 走圈:
        return ('量', 讀者.簿.問)
    簿 = 讀者.簿
    新 = 簿.新量名('幾圈時長')
    簿.量名[新] = None
    ID = f'RZ問{句號}'
    簿.事實.append(('比較', ID, getattr(讀者, 't', 0), 新, 簿.問, 簿.物號('時長'), '倍', n / 走圈))
    簿.行角色[ID] = f'角色=問幾圈 問句 圈數={n}'
    簿.問 = 新
    return ('量', 新)

def _問時長(讀者, q):
    import 世界事實 as W
    m = re.match(_式('問時長'), q.strip())
    if not m or not m['事'].lower().startswith('the '):
        return None
    u = m['u'] or m['u2']
    q2 = f'How many {u} does it take?' if u else 'How long does it take?'
    r = W.率問(讀者, q2)
    if r is None:
        return ('量', 讀者.簿.問)
    return None

def _問路程(讀者, q, 路, u, 動, 時):
    import 世界事實 as W
    m = re.match(_表['句型']['問路程'], q.strip(), re.I)
    if not m or W._單(m['u']) != W._單(u):
        return None
    詞 = _表['移動']
    原 = 動.lower()
    if m['v'].lower() not in 詞 or m['v'].lower()[:3] != 原[:3]:
        return None
    讀者.未接 = set(getattr(讀者, '未接', set()) or set()) - {時}
    return ('量', 路)
