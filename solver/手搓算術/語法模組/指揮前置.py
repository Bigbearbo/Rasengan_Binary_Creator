# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import 題文正規
import 題文正規_擴充
import sys
from fractions import Fraction as F
_來源們 = ('每句出事實',)

def _值(x):
    try:
        return F(str(x))
    except (ValueError, TypeError, ZeroDivisionError):
        return None

class _任意:

    def __eq__(self, o):
        return True

    def __ne__(self, o):
        return False
    __hash__ = object.__hash__
_卡快 = None

def _卡們():
    global _卡快
    if _卡快 is None:
        import json
        import 思考迴圈_指揮 as 指
        out = list(指.卡們())
        for p in sorted((指._卡夾 / '待切換').glob('*.json')):
            try:
                c = json.loads(p.read_text(encoding='utf-8'))
            except Exception:
                continue
            if c.get('名') and c.get('入口函式') and c.get('交事實'):
                out.append(c)
        out.sort(key=lambda c: c.get('序', 50))
        _卡快 = out
    return _卡快

def _模擬(表):
    import 因果模擬
    try:
        結們 = 因果模擬.模擬(表)
    except Exception as e:
        return {'判': '例外', '拒因': type(e).__name__}
    if len(結們) > 1:
        壞 = next((r for r in 結們 if r.get('判') != '答' or _值(r.get('值')) is None), None)
        if 壞:
            return 壞
        return {'判': '答', '值': ', '.join((str(_值(r['值'])) for r in 結們)), '多值': True}
    return 結們[0]

def _卡源們(q):
    import 思考迴圈 as T
    import 思考迴圈_指揮 as 指
    import 思考迴圈_翻成交換格式 as 翻
    本, 問 = 指._切(q)
    改 = None
    略 = {x for x in os.environ.get('指揮前置_略卡', '').split(',') if x}
    for 卡 in _卡們():
        if 卡.get('名') in 略 or not 卡.get('交事實') or (not 指._中(卡, 問, 本)):
            continue
        if 卡.get('讀改寫後'):
            改 = 指._改寫(q) if 改 is None else 改
        題 = 改 if 卡.get('讀改寫後') else q
        入口 = 卡['入口函式']
        if 入口 == '吸附:一般帳讀題':
            入口 = '吸附:一般帳讀錄'
        try:
            x = 指._函(入口)(題)
        except Exception as e:
            yield (卡['名'], None, f'讀題例外 {type(e).__name__}')
            continue
        if not x or x.get('記') is None:
            continue
        判 = str(x.get('吸附判') or '')
        if 判 in ('答不出', '出口濾掉'):
            continue
        if re.match('〔(?:持有範圍未定|所屬未定|持有≠所屬|集合|未知數)〕', 判):
            yield (f"卡:{卡['名']}", '拒', f'規則守門：{判[:100]}')
            continue
        記 = x['記'] if isinstance(x['記'], dict) else {}
        代 = 記.get('代號表') or {}
        問原 = (代.get(記.get('問主')) or {}).get('原字')
        動群 = {r[2] for r in 記.get('錄') or () if len(r) > 2 and r[0] == '改'}
        if 問原 and any((問原 in (v.get('成員') or ()) for k, v in 代.items() if k in 動群 and k != 記.get('問主'))):
            yield (f"卡:{卡['名']}", '拒', '規則守門：〔集合〕問的人在一起收到／失去的一群裡，每人分幾個沒說')
            continue
        簿 = 翻._簿(T)
        try:
            交 = 指._函(卡['交事實'])(簿, x['記'], _任意())
        except Exception as e:
            yield (卡['名'], None, f'交事實例外 {type(e).__name__}')
            continue
        if not 交 or 簿.未交:
            yield (卡['名'], None, '；'.join((f'{a}：{b}' for a, b in 簿.未交))[:120] or '沒交成')
            continue
        yield (f"卡:{卡['名']}", 簿.輸出(None)[1], '')

def _倒推表(q):
    import 思考迴圈_方程 as 方
    import 思考迴圈_題面 as 面
    try:
        x = 方.時序帳倒推(面.正規(q))
    except Exception:
        return None
    帳 = (x or {}).get('帳')
    if not 帳 or 帳.get('末') is None:
        return None
    from 思考迴圈_翻成交換格式 import _數
    物 = str(帳.get('目') or 'item')
    行 = ['名 人1 = 主 ; 人', f"名 物1 = {物} ; {('可分' if 物 == 'dollar' else '可數 不可分')}", '量 x1 = ?', 't0 量(人1, 物1, x1)']
    t = 0
    for 種, k in 帳['操']:
        t += 1
        if 種 == '加':
            行.append(f"t{t} 移轉({('外 -> 人1' if k >= 0 else '人1 -> 外')}, 物1, {_數(abs(F(k)))})")
        elif F(k) < 1:
            行.append(f't{t} 取分(人1 -> 外, 物1, {_數(1 - F(k))})')
        else:
            行.append(f't{t} 取分(外 -> 人1, 物1, {_數(F(k) - 1)})')
    行 += [f"t{t} 量(人1, 物1, {_數(F(帳['末']))})", '問 x1']
    return '\n'.join(行)

def 每句出事實_句們(q):
    import 每句出事實
    return 每句出事實._句們(q)

def _讀格異主(b) -> bool:
    格 = getattr(b, '格', None) or {}
    句文 = getattr(b, '句文', None) or {}
    句們 = {v.get('句') for k, v in 格.items() if isinstance(k, tuple) and k and (k[0] == '*') and isinstance(v, dict)}
    樣 = re.compile('^(?:(?:Then|Later|Next|After that|Now|Finally|Today|Yesterday),?\\s+)?(?:[Tt]he|[Aa]n?)\\s+([a-z]+)\\s')
    主們 = set()
    for i in 句們:
        m = 樣.match(str(句文.get(i) or ''))
        if m:
            主們.add(m.group(1))
    mq = re.search('\\b(?:does|did|do|is|was|are|were)\\s+(?:the|a|an)\\s+([a-z]+)\\s+(?:have|has|had|own|hold|contain|store|keep)\\b|\\bin\\s+the\\s+([a-z]+)\\b', str(getattr(b, '問文', '') or ''))
    if mq and 主們:
        主們.add(mq.group(1) or mq.group(2))
    return len(主們) >= 2

def _問子類直給(句們):
    mm = re.match('(?i)how many ([a-z]+) ([a-z]+) (?:are|is|were|was|do|does|did|have|has|had|will|would|can|could)\\b', 句們[-1].strip()) if 句們 else None
    if not mm:
        return None
    修, 頭 = map(re.escape, (mm[1], mm[2]))
    給 = [x for s in 句們[:-1] for x in re.findall('(?i)\\b(\\d+(?:\\.\\d+)?) ' + 修 + ' ' + 頭 + '\\b', s)]
    if len(給) != 1 or not any((re.search('(?i)(?<!' + 修 + ' )\\b' + 頭 + '\\b', s) for s in 句們[:-1])):
        return None
    return 給[0]

def _樹修飾錯接(句們, 答) -> str:
    n = _問子類直給(句們)
    try:
        return f'問的子類題身直接給 {n}，樹答 {答}（把全體當子類）' if n is not None and float(n) != float(答) else ''
    except (TypeError, ValueError):
        return ''

def _雙收方(句們) -> set:
    import 字組
    收 = '([A-Z][a-z]+|(?:his|her|their) [a-z]+)'
    out = set()
    for x in 句們[:-1]:
        for m in re.finditer('\\b(?:' + 字組.選('給動詞') + ') (?:\\$?\\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}?[a-z]+ to )?' + 收 + ' and ' + 收 + '\\b', x):
            out |= {m[1], m[2]}
    return out

def _思考迴圈表(q):
    import 思考迴圈 as T
    import 思考迴圈_翻成交換格式 as 翻
    q = re.sub('(?<![\\d/])(\\d+)/(\\d+)(?= (?:liters?|litres?|meters?|metres?|kilometers?|miles?|feet|foot|yards?|inch(?:es)?|pounds?|ounces?|grams?|kilograms?|gallons?|quarts?|pints?|cups?|tablespoons?|teaspoons?|hours?|minutes?|acres?)\\b)', lambda m: str(float(F(int(m[1]), int(m[2])))) if int(m[2]) and F(int(m[1]), int(m[2])) * 1000 % 1 == 0 else m[0], q)
    if re.search('(?<![\\d/])\\d+/\\d+ (?:liters?|litres?|meters?|metres?|kilometers?|miles?|feet|foot|yards?|inch(?:es)?|pounds?|ounces?|grams?|kilograms?|gallons?|quarts?|pints?|cups?|tablespoons?|teaspoons?|hours?|minutes?|acres?)\\b', q) or re.search('\\b(?:smallest|fewest|least|minimum) (?:possible )?number of (?:coins|bills)\\b', q, re.I):
        return None
    _句s0 = 每句出事實_句們(q)
    _身 = {w.lower() for s in _句s0[:-1] for w in re.findall('[A-Za-z]+', s)}
    for _m in re.finditer('\\b(?:the|in|on|of|from) ([a-z]+) ([a-z]+s)\\b', _句s0[-1] if _句s0 else ''):
        if _m.group(1) not in _身 and _m.group(2) in _身 and (_m.group(1) not in ('other', 'same', 'two', 'both', 'first', 'second', 'last', 'remaining', 'rest', 'total', 'whole', 'new', 'old', 'each', 'every', 'all')):
            return None
    _不定 = _不定持有(q)
    import 思考迴圈_時點 as _時
    if _句s0 and _時.年齡題(q) and (_時._時移(_句s0[-1], T)[0] != 0):
        return None
    if _雙收方(_句s0):
        return None
    if 題文正規.各有(q) != q:
        return None
    if any((re.search('(?i)\\bthere (?:are|were|is|was) \\d+(?:\\.\\d+)? (?:more|fewer|less) [a-z]+ than\\b|\\bsides? (?:of|measuring|length of) \\d|\\bside length\\b', s) for s in _句s0[:-1])):
        return None
    import 字組
    if any((re.search('\\b\\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}?[a-z]+ (?:are|were|is|was|have been|had been) (?:then |later |also )?' + 字組.選('方向兩讀被動') + '\\b', x) for x in _句s0[:-1])):
        return None
    _問起 = bool(_句s0 and re.search('(?i)\\b(?:at first|originally|in the beginning|to begin with|at the start)\\s*\\??\\s*$', _句s0[-1]))
    try:
        out = T.想(q)
        if out.get('候選答') is not None and out.get('拒因'):
            return None
        內 = getattr(T, '末內部', {}) or {}
        if _讀格異主(內.get('b')):
            return None
        Tt = 內.get('T')
        目標 = out.get('目標')
        if Tt is not None:
            鏈 = list(getattr(Tt, '鏈', []) or [])
            if not 鏈 or (鏈[-1].get('目') is not None and (目標 is None or tuple(鏈[-1]['目']) != tuple(目標))):
                return None
            if list(getattr(Tt, '工具', []) or []) != [s.get('工具') for s in 鏈]:
                return None
        f = 翻.翻成交換格式(q)
    except Exception:
        return None
    if not f or not f.get('表') or f.get('未交'):
        return None
    for 名 in _不定:
        if 名 == '?':
            return None
        mm = re.search('(?m)^名 (\\S+) = ' + re.escape(名) + ' ;', f['表'])
        if mm and re.search('(?m)^t0 量\\(' + re.escape(mm.group(1)) + ', [^,]+, \\d', f['表']):
            return None
    if _連取分沒寫剩(_句s0, f['表']):
        return None
    from 句子成分 import 是人名
    if any((re.fullmatch('[A-Z][a-z]+', 名) and (not 是人名(名, q)) for 名 in re.findall('(?m)^名 \\S+ = (\\S+) ; 人\\s*$', f['表']))):
        return None
    if _問起 and (not re.search('(?m)^問 \\S+@t0\\s*$|^問 \\S+ @ t0\\s*$', f['表'])):
        return None
    return f['表']

def _連取分沒寫剩(句們, 表) -> bool:
    from collections import Counter
    格們 = Counter((m.group(1) for m in re.finditer('(?m)^t\\d+ 取分\\(([^,]+?)(?: -> [^,]+)?, ', str(表))))
    if not any((n >= 2 for n in 格們.values())):
        return False
    分句 = [s for s in 句們[:-1] if re.search('(?i)(?:\\b\\d+/\\d+|\\b(?:half|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths)\\b)\\s+of\\s+(?:the|his|her|their|its)\\b', s)]
    return any((not re.search('(?i)\\b(?:remaining|rest|left|remainder|what was left|what is left)\\b', s) for s in 分句[1:]))

def _英文讀解表(q):
    import 英文讀解 as E
    import 每句出事實 as M
    try:
        w = E.開讀(q)
        if w is None or not w.讀句們:
            return None
        for t in w.讀句們:
            if not E.讀一句(t, w, 原句=False)[0]:
                return None
        B = E._帳(w)
    except Exception:
        return None
    值 = dict(getattr(w, '字', {}) or {})
    主之 = {}
    for k, d in B.初.items():
        if len(d) == 1:
            主之[next(iter(d))] = k
    前接, 觀, 起未 = ({}, {}, set())
    for eq in w.eqs:
        if any((not isinstance(k, str) for k in eq)):
            return None
        ss = [k for k in eq if k.startswith('s')]
        ns = [k for k in eq if k.startswith('n')]
        as_ = [k for k in eq if k.startswith('a')]
        if len(ss) == 2 and len(ns) == 1 and (not as_) and ({eq[ss[0]], eq[ss[1]]} == {F(1), F(-1)}) and (abs(eq[ns[0]]) == 1) and (ns[0] in 值):
            新, 舊 = (ss[0], ss[1]) if eq[ss[0]] == 1 else (ss[1], ss[0])
            if 新 in 主之 or 新 in 前接:
                return None
            前接[新] = (舊, -eq[ns[0]] * F(str(值[ns[0]])))
        elif len(ss) == 1 and len(ns) == 1 and (not as_) and (eq[ss[0]] == -eq[ns[0]]) and (ns[0] in 值):
            觀[ss[0]] = F(str(值[ns[0]]))
        elif len(ss) == 1 and len(as_) == 1 and (not ns) and (eq[ss[0]] == -eq[as_[0]]):
            起未.add(ss[0])
        else:
            return None

    def 根(s, 深=0):
        if s in 主之:
            return (s, 深)
        if s in 前接 and 深 < 50:
            return 根(前接[s][0], 深 + 1)
        return (None, 深)
    for s in list(前接) + list(觀):
        if 根(s)[0] is None:
            return None
    簿號 = {}
    行 = []

    def 號(主, 物):
        if (主, 物) not in 簿號:
            簿號[主, 物] = (f'人{len(簿號) + 1}', f'物{len({m for _, m in 簿號}) + 1}' if 物 not in {m for _, m in 簿號} else next((v[1] for k, v in 簿號.items() if k[1] == 物)))
        return 簿號[主, 物]
    事序 = sorted(前接, key=lambda s: int(s[1:]))
    拍 = {s: 0 for s in 主之}
    for i, s in enumerate(事序, 1):
        拍[s] = i
    未名 = 0
    for s, (主, 物) in 主之.items():
        人, 物號 = 號(主, 物)
        if s in 觀:
            行.append(f"t0 量({人}, {物號}, {(M._數(觀[s]) if hasattr(M, '_數') else 觀[s])})")
        else:
            未名 += 1
            行.insert(0, f'量 x{未名} = ?')
            行.append(f't0 量({人}, {物號}, x{未名})')
            主之[s] = (主, 物, f'x{未名}')
    for s in 事序:
        舊, Δ = 前接[s]
        主, 物 = 主之[根(s)[0]][:2]
        人, 物號 = 號(主, 物)
        行.append(f"t{拍[s]} 移轉({('外 -> ' + 人 if Δ >= 0 else 人 + ' -> 外')}, {物號}, {abs(Δ)})")
        if s in 觀:
            行.append(f't{拍[s]} 量({人}, {物號}, {觀[s]})')
    問 = w.問文 or ''
    m = re.match('(?i)^how many (?P<o>[a-z-]+(?: [a-z-]+)?) (?:does|did|do|will) (?P<s>[A-Za-z]+) (?:have|own|keep|hold|end up with|have left)(?P<r>[^?]*)\\?$', 問.strip())
    if not m or re.search('\\b(?:altogether|in total|in all|combined|together|than|more|fewer)\\b', 問, re.I):
        return None
    主 = m['s'].lower()
    if 主 in ('he', 'she', 'they', 'it'):
        主 = (w.代名鎖 or {}).get({'he': 'm', 'she': 'f'}.get(主, ''), None) or getattr(B, '末主', None)
    物 = M._幹(m['o'].split()[-1])
    import 每句出事實 as _每
    if _每.問子集未證(q[:q.rfind(問.strip()[:20])] if 問.strip()[:20] in q else q, m['o'], m['r']):
        return None
    候 = [k for k in 簿號 if k[0] == 主 and (k[1] == 物 or M._幹(k[1]) == 物)]
    if len(候) != 1:
        return None
    人, 物號 = 簿號[候[0]]
    if re.search('\\b(?:at first|originally|initially|in the beginning|to (?:begin|start) with|at the (?:start|beginning))\\b', m['r'] + 問, re.I):
        起 = next((v for s, v in 主之.items() if v[:2] == 候[0]), None)
        if not 起 or len(起) < 3:
            return None
        問行 = f'問 {起[2]}'
    elif re.search('\\b(?:before|after|on|at|by)\\b', m['r'], re.I):
        return None
    else:
        問行 = f'問 {人}.{物號}'
    名行 = [f'名 {v[0]} = {k[0]} ; 人' for k, v in 簿號.items()]
    物們 = {}
    for k, v in 簿號.items():
        物們.setdefault(v[1], k[1])
    名行 += [f"名 {號_} = {字} ; {('可分' if 字 in ('dollar', 'money') else '可數 不可分')}" for 號_, 字 in 物們.items()]
    量行 = [x for x in 行 if x.startswith('量 ')]
    return '\n'.join(名行 + 量行 + [x for x in 行 if not x.startswith('量 ')] + [問行])
末各源: list = []
末缺數源 = []

def _候選組判(簿):
    from fractions import Fraction as _F
    import 世界事實 as _W
    事0, 名0 = (list(簿.事實), dict(簿.量名))
    解們 = []
    try:
        for i, g in enumerate(簿.候選組們):
            簿.事實, 簿.量名 = (事0 + list(g.get('事實') or []), {**名0, **(g.get('量名') or {})})
            表 = 簿.輸出(None)[1]
            r = _模擬(表)
            v = _值(r.get('值')) if r.get('判') == '答' else None
            if v is not None and _W._範圍(g.get('答範圍'), _F(str(v))):
                解們.append((i, 表, v, g.get('來源') or ''))
    finally:
        簿.事實, 簿.量名 = (事0, 名0)
    n = len(簿.候選組們)
    值們 = {v for _, _, v, _ in 解們}
    if len(值們) == 1:
        i, 表, v, 源 = 解們[0]
        return (f'世界事實·候選組 {i + 1}/{n}', 表, {'判': '答', '值': v})
    if len(值們) > 1:
        return ('世界事實·候選組', 解們[0][1], {'判': '拒', '拒因': '【關係讀錯】配法不唯一：' + '；'.join((f'{s[:40]}={v}' for _, _, v, s in 解們))})
    return ('世界事實·候選組', '', {'判': '拒', '拒因': '【表對但解不出】候選組都解不出'})

def 題面正規化(q: str, 事實表改寫: bool=True) -> str:
    if 事實表改寫 and 'either' in q.lower():
        import 明示二分
        q = 明示二分.正規(q)
    import 每句出事實
    try:
        from 句子成分 import 複合數詞正規
        q = 複合數詞正規(q)[0]
    except Exception:
        pass
    try:
        _工 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '工具')
        if _工 not in sys.path:
            sys.path.append(_工)
        import 訂正吸收 as _訂
        q = _訂.生字正規化(q)[0]
    except Exception:
        pass
    if os.environ.get('指揮前置_骨架生字', '1') != '0':
        try:
            import 骨架 as _骨
            q = _骨.生字正規(q)[0]
        except Exception:
            pass
    _十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
    _個 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}
    q = re.sub('(?<![-A-Za-z])(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(one|two|three|four|five|six|seven|eight|nine)\\b(?!-)', lambda m: str(_十[m.group(1).lower()] + _個[m.group(2).lower()]), q, flags=re.I)
    import 思考迴圈_題面 as _面
    q = _面.正規(q)
    q = 每句出事實.並列展開(q)
    import 教材
    並列集合 = 教材.規則('並列集合')
    並列集合.標記(q)
    q = 只換改到的句(q, 每句出事實.動名前置攤開)
    q = 只換改到的句(q, 題文正規.事件正規)
    q = 只換改到的句(q, 題文正規.關係子句拆)
    q = 只換改到的句(q, 並列集合.各自代稱)
    q = 只換改到的句(q, 題文正規.各自分數)
    q = 只換改到的句(q, 題文正規.各自比較展開)
    q = 只換改到的句(q, 題文正規.被動雙賓)
    q = 只換改到的句(q, 題文正規.被動施事)
    q = 只換改到的句(q, 題文正規.被動未知得失)
    q = 只換改到的句(q, 題文正規.否定類別問)
    q = 只換改到的句(q, 題文正規.省略與倍數還原)
    q = 題文正規_擴充.套用全部(q, 只換改到的句)
    q = 題文正規.單位統一(q)
    if not 事實表改寫:
        return q
    import 世界事實 as _W
    q = 只換改到的句(q, _W.指錢與who子句)
    q = 只換改到的句(q, _W.裸數錢單位)
    q = 只換改到的句(q, _W.多價各展開)
    q = 只換改到的句(q, _W.率句改寫)
    import 率時長
    q = 只換改到的句(q, _反義問換說)
    q = 只換改到的句(q, 題文正規.否定部分)
    q = 只換改到的句(q, 題文正規.時段同指)
    q = 只換改到的句(q, 題文正規.比例說法)
    q = 只換改到的句(q, 題文正規.容量句)
    q = 只換改到的句(q, 題文正規.合計代稱)
    q = 只換改到的句(q, 題文正規.親屬同位)
    q = 只換改到的句(q, 題文正規.泛稱回指)
    q = 只換改到的句(q, 題文正規.住距干擾)
    q = 只換改到的句(q, 題文正規.屬性干擾)
    q = 只換改到的句(q, 題文正規.餘下分句)
    q = 只換改到的句(q, 題文正規.加入代稱)
    q = 只換改到的句(q, 題文正規.歸屬句)
    import 省略指回
    q = 只換改到的句(q, lambda x: 省略指回.填(x)[0])
    q = 只換改到的句(q, 題文正規.自家收藏)
    q = 只換改到的句(q, 題文正規.他人所有物)
    q = 只換改到的句(q, 題文正規.各有)
    q = 題文正規.鐘點區間(q)
    q = 只換改到的句(q, 題文正規.圈數句)
    q = 只換改到的句(q, 題文正規.部分反推)
    q = 只換改到的句(q, 題文正規.述語分類)
    q = 只換改到的句(q, 題文正規.合稱量問)
    q = 只換改到的句(q, 題文正規.時段前)
    q = 只換改到的句(q, 率時長.率乘時長)
    q = 只換改到的句(q, 題文正規.同句them還原)
    q = 只換改到的句(q, 題文正規.被動分詞前置量)
    import 問句讀法 as _問讀
    q = 只換改到的句(q, _問讀.問句換說)
    return q
_句切 = re.compile('(?<=[.!?])(\\s+)')

def _反義問換說(q: str) -> str:
    import 吸附句讀者 as 吸
    句 = 題文正規.切句(q.strip(), '舊無問號')
    if len(句) < 2:
        return q
    問, 身 = (句[-1], ' '.join(句[:-1]))
    for a, b, _ in 吸._反義對:
        mq = re.search('(?i)\\b(are|were|is|was) (?:still )?(' + a.pattern.removeprefix('(?i)') + ')(?=\\s*(?:today|now)?\\s*\\?)', 問)
        mb = re.search('(?i)(?:%|\\b(?:half|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?|\\d+/\\d+)) of (?:the |his |her |their |its )?[a-z]+ (?:are|were|is|was) (' + b.pattern.removeprefix('(?i)') + ')\\b', 身)
        if mq and mb and (not b.search(問)):
            return ' '.join(句[:-1] + [問[:mq.start(2)] + 'not ' + mb.group(1) + 問[mq.end(2):]])
    return q

def 只換改到的句(q: str, 改寫) -> str:
    新 = 改寫(q)
    if 新 == q:
        return q
    片 = _句切.split(q)
    原句 = 片[0::2]
    新句 = [s for s in 題文正規.切句(新)]
    n, m = (len(原句), len(新句))
    i = 0
    while i < min(n, m) and 原句[i].strip() == 新句[i]:
        i += 1
    j = 0
    while j < min(n, m) - i and 原句[n - 1 - j].strip() == 新句[m - 1 - j]:
        j += 1
    中 = ' '.join(新句[i:m - j])
    左 = ''.join(片[:2 * i])
    右 = ''.join(片[2 * (n - j):]) if j else ''
    if not 中:
        if not 右:
            return 左.rstrip()
        return 左 + 右 if 左 else 右
    if 左 and (not 左[-1].isspace()):
        左 += ' '
    if 右:
        中 += 片[2 * (n - j) - 1] if n - j > 0 else ' '
    return 左 + 中 + 右
_硬守門類 = ('規則守門', '關係讀錯')
_定論拒因 = ('不能拿總數答', '這個子類帳（不猜）')
_硬守門因 = ('規則守門', '因果模擬判拒', '工具交的事實互相衝突', '同一句兩條線讀成不同意思', '配法不唯一', '未知量')

def _硬守門(r: dict) -> bool:
    return r.get('類') in _硬守門類 or any((k in (r.get('因') or '') for k in _硬守門因))

def 題文空白正規(q: str) -> str:
    return re.sub('[\\s\u3000]+', ' ', str(q or '')).strip()
舊路答者 = ('樹讀者', '吸附卡', '思考迴圈讀格', '英文讀解')
_舊路來源頭 = (('卡:', '吸附卡'), ('思考迴圈讀格', '思考迴圈讀格'), ('英文讀解', '英文讀解'), ('倒推卡', '吸附卡'))
_包裝來源 = ('可略句', '句法解壓')

def 答者(r: dict) -> str:
    if r.get('判') != '答':
        return '事實表'
    源 = str(r.get('來源') or '')
    if '樹讀者' in 源 or str(r.get('因') or '').startswith('（事實表拒'):
        return '樹讀者'
    段 = [x.strip() for x in re.split('[＋+]', 源) if x.strip() and (not x.strip().startswith(_包裝來源))]
    家 = [next((名 for 頭, 名 in _舊路來源頭 if x.startswith(頭)), None) for x in 段]
    if 段 and all(家):
        return 家[0]
    return '事實表'

def 事實表答(q: str) -> dict:
    import 教材
    e = 教材.找('選擇題')
    if e and 教材.上線('選擇題'):
        拆 = 教材.函式(e, '拆函式')(q)
        if 拆:
            return 教材.函式(e, '答函式')(q, 拆, _事實表答一)
        r = _事實表答一(q)
        if isinstance(r, dict):
            r['答型'] = 教材.函式(e, '答型函式')(q, r)
        return r
    return _事實表答一(q)
_白話 = [('有數，沒有句型對上', '有數字，但這種說法還沒學過'), ('動詞方向查不到（(.+?)）', '不知道「\\1」是變多、變少還是不變'), ('動詞方向查不到', '不知道這個動詞是變多、變少還是不變'), ('代名詞沒有指向', '代名詞（it／they／them）不知道指誰'), ('移轉句沒寫物', '沒看懂是什麼東西在增減'), ('有得失事件但沒有?寫?數', '有增減，但沒說是多少'), ('分類句的帳主', '沒看懂這是誰的、哪一種東西'), ('or 二選一沒說是哪個', '兩個數字只能選一個，題目沒說是哪個'), ('問的(?:是)?哪一?個.*不明', '問的是哪一個，沒看懂'), ('問句型還沒做|這個說法還沒做|所求描述有|剩餘問句交率問卡', '這種問法還沒學過'), ('^【規則守門】沒有.*一定比例', '只說不是全部，沒說剩多少'), ('題給量不精確', '題目給的數不是確定的（more than、about…）'), ('沒有帳|帳上沒有', '問的人或東西，對不上前面讀到的'), ('率量沒接到', '前面有一個數字不知道怎麼用'), ('解不出|模擬未定|對不上', '每句都讀懂了，但算式接不起來')]

def _說白話(因: str) -> str:
    因 = str(因 or '')
    for 式, 話 in _白話:
        if (m := re.search(式, 因)):
            return m.expand(話)
    話 = re.sub('^(?:【[^】]*】)+', '', 因.split('｜')[0]).replace('（不猜）', '')
    return re.sub('：[A-Z][^：]*$', '', 話)[:80] or '這種說法還沒學過'

def _逐句拒因(因: str, 題: str='') -> tuple[list[str], list[str]]:
    import 每句出事實 as 每
    因 = str(因 or '')
    表 = {k: v for k, v in 每.讀跡表.items() if v}
    跡 = next((v for k, v in 表.items() if k and k in 因), None) or max(表.values(), key=len) if 表 else {}
    白, 細 = ([], [])
    for i, (句, 成, 試) in sorted(跡.items()):
        if 成:
            細.append(f'第{i + 1}句 ✓ {成}：{句}')
            continue
        細.append(f'第{i + 1}句 ✗ 讀不懂：{句}')
        略 = [名 for 名, x in 試 if str(x or '不歸').startswith('不歸') or '無匹配' in str(x)]
        細 += [f"\u3000\u3000{名}：{str(x).removeprefix(名 + '：')[:160]}" for 名, x in 試 if 名 not in 略]
        if 略:
            細.append('\u3000\u3000不是它們管的句型：' + '、'.join(略))
        if not 句.endswith('?'):
            內因 = next((str(x) for 名, x in 試 if 名 == '內建句型'), '')
            白 += [f'第{i + 1}句看不懂：{句}', f'\u3000沒懂的地方：{_說白話(內因 or 因)}']
    if not 白:
        import 題文正規
        句們 = [s.strip() for s in 題文正規.切句(題.strip())] if 題.strip() else []
        尾 = 因.split('｜')[0].split('：')[-1].strip()[:30]
        指 = next((i for i, s in enumerate(句們) if s.rstrip('.?!') and (s.rstrip('.?!')[:60] in 因 or (len(尾) > 8 and 尾 in s))), len(句們) - 1)
        話 = _說白話(因)
        白 = [f"{('問句' if 指 == len(句們) - 1 else f'第{指 + 1}句')}沒接上：{句們[指]}", f'\u3000沒懂的地方：{話}'] if 句們 else [f'沒懂的地方：{話}']
    return (白, 細)

def _事實表答一(q: str) -> dict:
    import 每句出事實 as 每
    每.讀跡表.clear()
    from 數量正規 import 正規
    正題, 來源, 拒因 = 正規(q)
    if not 拒因:
        import 成組期間
        正題 = 成組期間.正規(正題)[0]
        import 吸附_發生
        正題, 拒因 = 吸附_發生.照問句(正題)
        if not 拒因:
            import 標準說法
            正題 = 標準說法.照題(正題)
            import 句法解壓
            正題 = 句法解壓.補完整(正題)[0]
            import 一樣多幾倍
            前題, 正題 = (正題, 一樣多幾倍.照題(正題))
            if 正題 != 前題 and ' dollars as ' in 正題:
                正題 = re.sub('\\bHow much more money (does|do|did|will)\\b', 'How many more dollars \\1', 正題)
            import 分裝比例
            正題 = 分裝比例.照題(正題)
    import 共用線
    if not 拒因 and (折 := 共用線.折價(正題, _事實表答入)):
        r = 折
    elif 拒因:
        末各源.clear()
        末路.clear()
        r = {'判': '拒', '答': None, '因': 拒因, '表': '', '類': '規則守門', '來源': '題給量守門'}
    else:
        r = _事實表答入(正題)
        if isinstance(r, dict) and r.get('判') == '答' and (答者(r) != '事實表'):
            import 份與整體
            import 共用線_分份
            r = 份與整體.接(正題) or 共用線_分份.接(正題) or r
        elif isinstance(r, dict):
            import 份與整體
            份 = 份與整體.接(正題)
            if 份 and r.get('判') == '答' and (not 份與整體.同答(r, 份)):
                r = dict(份, 判='拒', 答=None, 類='守門', 因=f"【份與整體】兩種讀法不同：{r.get('答')} 和 {份.get('答') or 份.get('因')}")
            elif 份 and r.get('判') != '答':
                r = 份
        if isinstance(r, dict) and r.get('判') != '答':
            import 每句出事實 as 每
            import 共用線
            原跡 = dict(每.讀跡表)
            接 = 共用線.接(正題, str(r.get('因') or ''))
            if not 接:
                接 = 分裝比例.兩頭問(正題, _事實表答入, q)
            if not 接:
                每.讀跡表.clear()
                每.讀跡表.update(原跡)
            r = 接 or r
    if isinstance(r, dict) and r.get('判') == '答' and (漏 := 問句沒用到(正題, r.get('表') or '')):
        r = dict(r, 判='拒', 答=None, 因=f'【漏讀】問句的「{漏}」沒有用到', 類='漏讀', 來源='出口覆蓋·問句')
    if 來源 and isinstance(r, dict):
        r['數量來源'] = 來源
    if isinstance(r, dict) and r.get('判') != '答':
        r['逐句拒因'], r['逐句拒因細'] = _逐句拒因(r.get('因'), 正題)
    if isinstance(r, dict):
        r['答者'] = 答者(r)
        import 教材
        r['教材'], r['教材候選'] = 教材.標(r, q)
        from 答題顯示 import 加顯示
        r = 加顯示(題文空白正規(q), r)
        r2 = _問單位對答(r)
        if r2 is not r:
            r = 加顯示(題文空白正規(q), r2)
    return r

def _問單位對答(r: dict) -> dict:
    if r.get('判') != '答' or r.get('答者') == '事實表' or r.get('單位來源') != '問句' or (not r.get('單位')):
        return r
    表 = str(r.get('表') or '')
    m = re.search('(?m)^問 [^\\s.]+\\.(物\\d+)(?:@t\\d+)?\\s*$', 表)
    if not m:
        return r
    mm = re.search(f'(?m)^名 {m[1]} = ([a-z]+) ;', 表)
    if not mm:
        return r
    import 單位換算
    答單, 問單 = (單位換算.單位(mm[1]), 單位換算.單位(str(r['單位']).split()[-1]))
    if not 答單 or not 問單 or 答單.canon == 問單.canon:
        return r
    if any((k in 答單.dim for k in ('個數', '貨幣'))):
        return r
    倍 = 單位換算.倍(mm[1], str(r['單位']).split()[-1])
    if 倍 is None:
        return dict(r, 判='拒', 答=None, 類='規則守門', 因=f"【規則守門】答出的量單位 {mm[1]} 跟問句要的 {r['單位']} 不同維度（{r.get('來源')}）")
    try:
        值 = F(str(r['答'])) * 倍
    except (ValueError, ZeroDivisionError):
        return dict(r, 判='拒', 答=None, 類='規則守門', 因=f"【規則守門】答出的量單位 {mm[1]} 要換成 {r['單位']}，答案不是數")
    return dict(r, 答=str(值.numerator) if 值.denominator == 1 else str(值), 來源=f"{r.get('來源')}｜問句單位換算 {mm[1]}→{r['單位']}")

def _事實表答入(q: str) -> dict:
    import 世界事實
    import 率時長
    q = 題文空白正規(q)
    import 問句讀法
    q = 問句讀法.假設子句入身(q)
    因 = _模糊量(q) or _混類事件(q) or 率時長.時率跨日缺工時(q) or 率時長.反比工時(q) or 題文正規.泛稱指不明(q) or 題文正規.選一不明(q)
    if not 因 and isinstance((指 := 題文正規.全指對象(q)), str):
        因 = 指
    if 因:
        return {'判': '拒', '答': None, '因': 因, '表': '', '類': '規則守門', '來源': '題給量守門'}
    因 = 世界事實.率主限題文(q) or 世界事實.問人不在題身(q) or 世界事實.留原處(q) or 世界事實.異主詞動帳(q) or 問句讀法.來源日不唯一(q) or 世界事實.百分鏈守門題文(q) or 問句讀法.問後事件非末(q) or 問句讀法.問動不符率(q) or 問句讀法.外人買無來源(q)
    if 因 and 因 == 問句讀法.問後事件非末(q) and (切們 := 問句讀法.問後事件切題(q)):
        答們 = [_事實表答入(x) for x in 切們]
        if all((r.get('判') == '答' for r in 答們)) and len({r.get('答') for r in 答們}) == 1:
            return dict(答們[-1], 來源=f'after 切題（{len(切們)} 處）｜' + str(答們[-1].get('來源')))
    if 因:
        return {'判': '拒', '答': None, '因': 因, '表': '', '類': '關係讀錯', '來源': '率主限'}
    因 = _缺量並列(q)
    if 因:
        return _不及物沒消費(q, 雙答排序(q, _缺量答(題面正規化(q), 因, 題面正規化(q, 事實表改寫=False))))
    return 題文正規_擴充.後置止血守門(q, _時刻出口(_不及物沒消費(q, 雙答排序(q, _事實表答回退(q)))))

def _合作完工守門(q: str) -> dict | None:
    import 每句出事實
    表 = 題文正規.載().get('合作完工') or {}
    if not 表:
        return None
    句們 = 每句出事實._句們(q)
    if len(句們) < 3:
        return None
    m問 = re.search('[^.!?]*\\?\\s*$', q)
    問 = m問.group(0) if m問 else 句們[-1]
    一起 = '|'.join((re.escape(w) for w in 表.get('一起詞') or []))
    完 = [s for s in 句們[:-1] if re.search(表['完工句'], s, re.I)]
    if len(完) < 2:
        return None
    import 合作完工
    合表 = 合作完工.讀表(q)
    if isinstance(合表, str) and 合表 != '不歸':
        r = _模擬(合表)
        if r.get('判') == '答' and r.get('值') is not None:
            return {'判': '答', '答': str(_值(r['值'])), '因': '', '表': 合表, '類': '答', '來源': '合作完工'}
    if not (re.search(表['問時間'], 問, re.I) and 一起 and re.search(f'\\b(?:{一起})\\b', 問, re.I)):
        return None
    return {'判': '拒', '答': None, '因': f'【規則守門】各自完工時間＋一起做（合作率 1/N 相加，時數不能直接相加）還沒做：{問[:60]}', '表': '', '類': '規則守門', '來源': '守門'}

def _時刻出口(r: dict) -> dict:
    if r.get('判') != '答':
        return r
    import 時刻帳
    答 = 時刻帳.出口答(r.get('表') or '', r.get('答'))
    return r if 答 == r.get('答') else dict(r, 答=答)

def _不及物沒消費(q: str, r: dict) -> dict:
    if r.get('判') != '答':
        return r
    import 每句出事實
    表 = str(r.get('表') or '')
    問 = (每句出事實._句們(q) or [q])[-1]
    m問 = re.search('(?m)^問 (\\w+)\\s*$', 表)
    if m問 and re.search('(?i)\\b(?:per|an?|each|every) (?:second|minute|hour|day|week|month|year)\\b|\\bhourly\\b|\\bdaily\\b', 問) and re.search(f'(?m)^t\\d+ 率\\({re.escape(m問.group(1))},', 表):
        return {'判': '拒', '答': None, '因': f"【規則守門】問句問率、表問的是率的總量（原答 {r.get('答')}）：{問[:80]}", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    詞 = (__import__('問句讀法').載().get('樹讀者守門') or {}).get('剩工作問', [])
    m剩 = next((m for w in 詞 if (m := re.search(f'(?i)\\b{re.escape(w)} ([a-z]+)', 問))), None)
    if m剩 and '移轉(外 ->' in 表 and re.search(f'(?i)\\b{re.escape(m剩.group(1)[:4])}[a-z]*ed\\b', q[:len(q) - len(問)]):
        return {'判': '拒', '答': None, '因': f"【規則守門】問「{m剩.group(0)}」是工作剩多少，題身做了的那筆讀成收到（原答 {r.get('答')}）", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    守 = __import__('問句讀法').載().get('樹讀者守門') or {}
    事行 = [L for L in 表.splitlines() if re.match('t\\d+ ', L) and (not re.match('t\\d+ 量\\(', L))]
    剩 = 守.get('剩下問') or []
    m主 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    收全是主 = bool(m主) and all((re.match(f't\\d+ 移轉\\([^,]*-> {re.escape(m主.group(1))},', L) for L in 事行))
    if 剩 and 事行 and (收全是主 or all((re.match('t\\d+ 移轉\\(外 ->', L) for L in 事行))) and re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 剩)) + ')\\b(?! over\\b| to\\b)', 問):
        return {'判': '拒', '答': None, '因': f"【規則守門】問剩下，帳上卻只有得到事件、沒有任何移出（原答 {r.get('答')}）：{問[:80]}", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    for m併 in re.finditer('(?m)^名 \\S+ = ([a-z]+) ; (?:人|物|位置)', 表):
        w = m併.group(1)
        專 = {x.group(1) for x in re.finditer(f'\\b([A-Z][a-z]+) {w.capitalize()}s?\\b', q)}
        if len(專) >= 2:
            return {'判': '拒', '答': None, '因': f"【規則守門】題身兩個專名（{'／'.join(sorted(專))} {w.capitalize()}）被表併成一帳「{w}」（原答 {r.get('答')}）", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    try:
        import 教材
        _容 = 教材.找('容器裝量')['觸發']['句型']['容器句']
    except Exception:
        _容 = None
    if _容 and (not re.search('(?m)^t\\d+ 率\\(', 表)):
        名表 = {m.group(2).strip(): m.group(1) for m in re.finditer('(?m)^名 (\\S+) = ([^;]+?) ; ', 表)}
        for m容 in re.finditer(_容, q[:len(q) - len(問)], re.I):
            c, x = (每句出事實._幹(m容['c'].lower()), 每句出事實._幹(m容['x'].lower()))
            接 = any((re.search(f'\\b{re.escape(名表[c])}\\b', L) and re.search(f'\\b{re.escape(名表[x])}\\b', L) for L in 表.splitlines() if re.match('t\\d+ ', L))) if c in 名表 and x in 名表 else True
            問幹 = {每句出事實._幹(w) for w in re.findall('[a-z]+', 問.lower())}
            if x not in 問幹 or c in 問幹:
                continue
            if c != x and (not 接) and re.search(f'(?m)^t\\d+ (?:移轉|量)\\([^)]*\\b{re.escape(名表[c])}\\b', 表):
                return {'判': '拒', '答': None, '因': f"【規則守門】題身「{m容.group(0)}」，表上 {c} 帳沒接到 {x}（每{c}幾個{x}沒讀到）（原答 {r.get('答')}）", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    import 教材
    並列集合 = 教材.規則('並列集合')
    if re.match('^How (?:many|much) .+? (?:do|did|will) both [A-Z][a-z]+ and [A-Z][a-z]+ ', 問) and (not 並列集合.合計(問)):
        return {'判': '拒', '答': None, '因': f"【規則守門】問 both A and B 沒寫合計詞，合計或各自分不清（原答 {r.get('答')}）", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    集 = 並列集合.物集合(問)
    if 集:
        _鍵 = lambda x: ' '.join((每句出事實._幹(w) for w in x.strip().lower().split()))
        表物 = {_鍵(x) for x in re.findall('(?m)^名 \\S+ = ([^;]+?) ; ', 表)}
        if len({_鍵(w) for w in 集} & 表物) >= 2 and (not re.search('(?m)^(?:t\\d+ )?加總\\(', 表)):
            return {'判': '拒', '答': None, '因': f"【規則守門】問句所求是物的集合（{'、'.join(集)}），表只綁到一個物、沒有加總（原答 {r.get('答')}）", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    非 = set(守.get('非實體首詞') or [])
    m非 = next((m for m in re.finditer('(?m)^名 \\S+ = ([^;]+?) ; (?:人|位置)', 表) if m.group(1).split()[0].lower() in 非), None)
    if m非:
        return {'判': '拒', '答': None, '因': f"【規則守門】表把分配詞「{m非.group(1)}」當成持有者（原答 {r.get('答')}）", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    期 = 守.get('期後狀態') or []
    if 期 and re.search('(?m)^t[1-9]\\d* ', 表):
        起值 = {m.group(1) for m in re.finditer('(?m)^t0 量\\([^,]+, [^,]+, ([\\d.]+)\\)', 表)}
        for s in re.split('(?<=[.!?])\\s+', q.strip())[:-1]:
            m期 = re.match('(?i)(?:' + '|'.join(map(re.escape, 期)) + ')\\s+(?:\\S+\\s+){1,2}?[a-z]+,\\s*(.*)$', s)
            if m期 and {str(x[2]) for x in 每句出事實._數們(m期.group(1))} & 起值:
                return {'判': '拒', '答': None, '因': f"【規則守門】期末狀態句的量讀成起始量（原答 {r.get('答')}）：{s[:80]}", '表': 表, '類': '規則守門', '來源': r.get('來源')}
    數q = 題文正規.屬性干擾(題文正規.住距干擾(題文正規.關係子句拆(q)))
    缺 = 出口沒消費的數(數q, [r.get('表') or ''])
    缺問 = 出口沒消費的數(數q, [r.get('表') or ''], 含問句=True) if str(r.get('來源') or '').startswith('世界事實') and 一句題(q) else []
    if 缺問:
        return {'判': '拒', '答': None, '因': f"【規則守門】一句題的題給數 {缺問[0]} 沒進世界事實表（原答 {r.get('答')}）", '表': r.get('表') or '', '類': '規則守門', '來源': r.get('來源')}
    from collections import Counter as _C
    體計 = _C((str(x[2]) for s in re.split('(?<=[.!?])\\s+', 數q.strip())[:-1] for x in 每句出事實._數們(s)))
    表計 = _C()
    for L in 表.splitlines():
        if (m量 := re.match('量 \\S+ = (\\d+(?:\\.\\d+)?)\\b', L)):
            表計[m量.group(1)] += 1
        elif re.match('t\\d+ ', L):
            註 = L.split('#', 1)[1] if '#' in L else ''
            表計.update([str(x[2]) for t in re.findall('"([^"]+)"', 註) for x in 每句出事實._數們(t)] + re.findall('×(\\d+(?:\\.\\d+)?)', 註) if 註 else re.findall('(?<![\\w.])(\\d+(?:\\.\\d+)?)(?=\\))', L.split('#')[0]))
    少 = {v for v, n in 體計.items() if n > 表計.get(v, 0)}
    if not 缺 and (not 少):
        return r
    m問物 = re.search('(?i)\\bhow (?:many|much) ([a-z]+)', 問)
    問幹 = 每句出事實._幹(m問物.group(1)) if m問物 else None
    方向 = 每句出事實._方向()
    保管 = set((__import__('問句讀法').載().get('擁有保管') or {}).get('保管動詞') or [])
    略 = set(守.get('數後略詞') or [])
    for s in 每句出事實._句們(題面正規化(q))[:-1]:
        for x in 每句出事實._數們(s):
            後 = [w for w in re.findall('[a-z]+', s[x[1]:x[1] + 40].lower())[:3] if w not in 略][:1]
            前 = re.findall('[A-Za-z]+', s[:x[0]])[-2:]
            if (str(x[2]) in 缺 or str(x[2]) in 少) and 問幹 and 後 and (每句出事實._幹(後[0]) == 問幹) and re.fullmatch('\\d+', str(x[2])) and (str(x[2]) != str(r.get('答'))) and re.search('(?m)^t\\d+ ', 表) and any((w.lower() in 方向 for w in 前)) and (not set(map(str.lower, 前)) & 保管) and _該讀(s) and (not any((re.search(f'(?m)^(?:量 \\S+ = |t\\d+ [^#\\n]*\\D){re.escape(str(x[2] * y[2]))}(?![\\w./])', 表) or (y[2] and (F(x[2]) / F(y[2])).denominator == 1 and re.search('(?m)^t\\d+ 重複\\(', 表) and re.search(f'(?m)^量 \\S+ = {re.escape(str(F(x[2]) / F(y[2])))}\\s*$', 表)) for y in 每句出事實._數們(s) if y[0] != x[0]))):
                return {'判': '拒', '答': None, '因': f"【規則守門】問的物有一筆得失 {x[2]} 沒進表（原答 {r.get('答')}）：{s[:80]}", '表': 表, '類': '規則守門', '來源': r.get('來源')}
            if str(x[2]) in 缺 and 每句出事實._不及物向(s[x[1]:x[1] + 60].split(',')[0]):
                return {'判': '拒', '答': None, '因': f"【規則守門】不及物得失句的數 {x[2]} 沒進表（原答 {r.get('答')}）：{s[:80]}", '表': r.get('表') or '', '類': '規則守門', '來源': r.get('來源')}
    return r

def _混類事件(q: str) -> str | None:
    import 每句出事實
    句們 = [s for s in 題文正規.切句(q) if s]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    m = re.search('(?i)\\bhow many ([a-z]+) ([a-z]+)\\b', 句們[-1])
    if not m:
        return None
    修, 頭 = (m.group(1).lower(), m.group(2).lower())
    幹 = re.sub('(?:es|s)$', '', 頭) if len(頭) > 3 else 頭
    頭樣 = re.escape(幹) + '(?:s|es)?'
    本 = 句們[:-1]
    修們 = set()
    for s in 本:
        修們 |= {w.lower() for w in re.findall('(?i)\\b\\d[\\d,]*\\s+([a-z]+)\\s+' + 頭樣 + '\\b', s)}
        if re.search('(?i)\\b' + 頭樣 + '\\b', s):
            for e in re.finditer('(?i)\\beither ([a-z]+) or ([a-z]+)\\b', s):
                修們 |= {e.group(1).lower(), e.group(2).lower()}
    if 修 not in 修們 or len(修們) < 2:
        return None
    方向 = 每句出事實._方向()
    for s in 本:
        if re.search('(?i)\\b\\d[\\d,]*\\s+' + 頭樣 + '\\b', s) and (any((方向.get(w.lower()) for w in re.findall('[A-Za-z]+', s))) or 每句出事實._被動事件.search(s)):
            return f'【規則守門】事件只寫 {頭}（沒說是哪一類），問 {修} {頭} 算不出：{s[:60]}'
    return None

def _整箱移出(q: str) -> str | None:
    句們 = 題文正規.切句(q)
    if len(句們) < 3:
        return None
    身, 問 = (' '.join(句們[:-1]), 句們[-1].lower())
    層 = re.findall('(?i)\\beach ([a-z]+?)e?s? (?:contains?|has|holds?|is filled with) \\d+ ([a-z]+?)e?s?\\b', 身) + re.findall('(?i)\\b([a-z]+?)e?s?,? each (?:containing|holding|with) \\d+ ([a-z]+?)e?s?\\b', 身) + [(a, b) for a, b, _ in re.findall('(?i)\\b([a-z]+?)e?s?,? each (?:containing|holding|with) \\d+ ([a-z]+?)e?s? of \\d+ ([a-z]+)', 身)] + [(b, c) for _, b, c in re.findall('(?i)\\b([a-z]+?)e?s?,? each (?:containing|holding|with) \\d+ ([a-z]+?)e?s? of \\d+ ([a-z]+?)e?s?\\b', 身)]
    外們 = {a.lower() for a, b in 層} - {b.lower() for a, b in 層}
    內們 = {b.lower() for a, b in 層} & {a.lower() for a, b in 層}
    if not 外們 or not 內們:
        return None
    for 外 in 外們:
        if re.search(f'(?i)\\b(?:sends?|sent|sells?|sold|gives?|gave|ships?|shipped|removes?|removed|donates?|donated|loses?|lost)\\b(?: away| out)? (?:\\d+|all|half) (?:of (?:the|these|its|his|her|their) )?(?:more |unopened |full |sealed |identical )*{外}', 身):
            return f'整個 {外} 移出，兩層裝的底沒接到 {外} 帳'
    return None

def _跨日時刻(q: str) -> str | None:
    d = 題文正規.載().get('跨日時刻') or {}
    句們 = 題文正規.切句(q)
    身 = ' '.join(句們[:-1]) if len(句們) > 1 else q
    if len(re.findall('\\b\\d{1,2}:\\d{2}\\b|\\b\\d{1,2}\\s*(?:a\\.?m\\.?|p\\.?m\\.?)', 身, re.I)) < 2:
        return None
    星 = {w.lower() for w in re.findall('[A-Za-z]+', 身) if w.lower() in {x.lower() for x in d.get('星期詞') or []}}
    if len(星) >= 2:
        return f"時刻掛在不同天（{'／'.join(sorted(星))}）"
    隔 = next((w for w in d.get('隔日詞') or [] if re.search(f'(?i)\\b{re.escape(w)}\\b', 身)), None)
    return f'時刻跨日（{隔}）' if 隔 else None

def _容量未知容器(q: str) -> str | None:
    import 數詞
    句們 = [s for s in 題文正規.切句(q) if s.strip()]
    if not 句們 or not 句們[-1].rstrip().endswith('?'):
        return None
    mq = re.search('(?i)\\bhow many (?:[a-z-]+ ){0,2}?([a-z]+)\\b', 句們[-1])
    if not mq:
        return None
    X = re.sub('(?:es|s)$', '', mq.group(1).lower())
    已知 = {w.lower() for w in (*數詞.成組詞, *數詞.倍)}
    for i, s in enumerate(句們[:-1]):
        for m in re.finditer('(?i)\\b\\d+(?:\\.\\d+)?\\s+([a-z]+)\\s+of\\s+(?:the\\s+)?([a-z-]+)(?:\\s+([a-z]+))?\\b', s):
            c = m.group(1).lower()
            ys = [y.lower() for y in (m.group(2), m.group(3)) if y]
            if c in 已知 or c.rstrip('s') in 已知 or (not any((y.startswith(X) and len(y) <= len(X) + 2 for y in ys))):
                continue
            c0 = re.sub('(?:es|s)$', '', c)
            if c0 == X:
                continue
            有率 = any((re.search('(?i)\\b' + re.escape(c0) + '(?:e?s)?\\b', t) and re.search('\\d|\\b(?:a dozen|dozen)\\b', t) for j, t in enumerate(句們[:-1]) if j != i))
            if not 有率:
                return c0
    return None

def _不定持有(q: str) -> set:
    import 問句讀法
    d = 問句讀法.載().get('不定持有') or {}
    動, 量 = (d.get('動') or [], d.get('量') or [])
    if not 動 or not 量:
        return False
    副 = '|'.join(map(re.escape, d.get('前副') or []))
    樣 = '(?i)\\b(?:(?:' + 副 + ')\\s+)?(?:' + '|'.join(map(re.escape, 動)) + ')\\s+(?:' + '|'.join(map(re.escape, 量)) + ')\\b' if 副 else '(?i)\\b(?:' + '|'.join(map(re.escape, 動)) + ')\\s+(?:' + '|'.join(map(re.escape, 量)) + ')\\b'
    本 = ' '.join((s for s in 題文正規.切句(q) if not s.endswith('?')))
    名們 = set()
    for m in re.finditer(樣, 本):
        mn = re.search('([A-Z][a-z]+)(?:,? who)?\\s+$', 本[:m.start()])
        名們.add(mn.group(1) if mn else '?')
    return 名們

def _模糊量(q: str) -> str | None:
    import 問句讀法
    d = 問句讀法.載().get('模糊量詞') or {}
    前 = d.get('前置') or []
    if not 前:
        return None
    錢才 = set(d.get('錢單位才算') or [])
    比較詞 = set(d.get('比較詞') or [])
    合計前 = '|'.join(map(re.escape, d.get('合計前動') or []))
    情態 = '|'.join(map(re.escape, d.get('容量情態') or [])) or '(?!)'

    def _式d(k):
        return '|'.join(map(re.escape, sorted(d.get(k) or [], key=len, reverse=True))) or '(?!)'
    句們 = [s for s in 題文正規.切句(q) if s and (not s.endswith('?'))]
    for s in 句們:
        for w in sorted(前, key=len, reverse=True):
            for m in re.finditer('(?i)\\b' + re.escape(w) + '\\s+(\\$\\s?)?(\\d[\\d,]*(?:\\.\\d+)?)(?:\\s+(dollars?))?', s):
                前文 = s[:m.start()]
                if w in 錢才 and (not (m.group(1) or m.group(3))):
                    continue
                if w == 'up to' and 合計前 and re.search('(?i)\\b(?:' + 合計前 + ')\\s+$', 前文):
                    continue
                if w in 比較詞 and re.search('\\d[\\d,]*(?:\\.\\d+)?%?\\s+(?:[a-z]+\\s+)?$', 前文):
                    continue
                if re.search('(?i)\\b(?:' + 情態 + ')\\b', 前文):
                    continue
                if w == 'at most' and re.search('(?i)\\b(?:' + _式d('容器量詞') + ')\\s+[a-z-]+\\s+(?:' + _式d('容器容量動詞') + ')\\s+$', 前文) and re.search('(?i)\\b(?:' + _式d('容量問詞') + ')\\b', (題文正規.切句(q) or [''])[-1]):
                    continue
                if w == 'at least' and re.search('(?i)\\b(?:' + _式d('門檻條件前') + ')\\b', 前文) and re.search('(?i)\\b(?:' + _式d('門檻優惠詞') + ')\\b', s):
                    continue
                if w == 'up to' and re.search('(?i)\\b(?:an?|per)\\s+(?:' + _式d('分界率單位') + ')\\b', 前文) and re.search('(?i)\\b(?:' + _式d('分界超出詞') + ')\\b', s[m.end():]):
                    continue
                return f'【規則守門】題給量不精確（{w} {m.group(0)[len(w):].strip()}）：{s[:80]}'
    return None

def _缺量並列(q: str) -> str | None:
    import 問句讀法
    d = 問句讀法.載().get('模糊量詞') or {}
    句們 = [s for s in 題文正規.切句(q) if s and (not s.endswith('?'))]
    不定 = '|'.join(map(re.escape, sorted(d.get('不定量') or [], key=len, reverse=True)))
    問 = ' '.join((s for s in 題文正規.切句(q) if s.endswith('?')))
    if 不定 and 問:
        數片, 虛片 = ('\\d[\\d,]*(?:\\.\\d+)?', '(?i:' + 不定 + ')')
        for s in 句們:
            for m in re.finditer('\\b(?:(?P<n1>' + 數片 + ')|(?P<v1>' + 虛片 + ')) (?P<a1>[a-z-]+) (?P<x1>[a-z]+) and (?:(?P<n2>' + 數片 + ')|(?P<v2>' + 虛片 + ')) (?P<a2>[a-z-]+) (?P<x2>[a-z]+)\\b', s):
                if bool(m['n1']) == bool(m['n2']) or m['x1'].rstrip('s') != m['x2'].rstrip('s'):
                    continue
                已知 = m['a1'] if m['n1'] else m['a2']
                if re.search('(?i)\\b' + re.escape(m['x1'].rstrip('s')), 問) and (not re.search('(?i)\\b' + re.escape(已知) + '\\b', 問)):
                    return f"【規則守門】題給量缺（{m['v1'] or m['v2']} {(m['a2'] if m['v2'] else m['a1'])} {m['x1']}）：問的是全部，缺一份的量：{s[:80]}"
    return None

def _缺量答(q: str, 因: str, 原: str | None=None) -> dict:
    import 每句出事實
    簿, 因2 = 每句出事實.讀缺量(q, 原)
    if 簿 is not None:
        表 = 簿.輸出(None)[1]
        r = _模擬(表)
        if r.get('判') == '答' and _值(r.get('值')) is not None:
            return {'判': '答', '答': _值(r['值']), '因': '', '表': 表, '類': '答', '來源': '每句出事實（缺量格）'}
        return {'判': '拒', '答': None, '因': f"{因}（缺量格在求解鏈上：{r.get('拒因') or r.get('判')}）", '表': 表, '類': '規則守門', '來源': '缺量格'}
    return {'判': '拒', '答': None, '因': 因, '表': '', '類': '規則守門', '來源': '缺量格'}

def 雙答排序(q: str, r: dict) -> dict:
    a = r.get('答')
    if r.get('判') != '答' or not isinstance(a, str) or ', ' not in a or (not isinstance(r.get('表'), str)):
        return r
    表 = r['表']
    值們 = a.split(', ')
    問們 = re.findall('(?m)^問 (.+)$', 表)
    名表 = dict(re.findall('(?m)^名 (\\S+) = ([^;]+?)\\s*;', 表))
    if len(問們) != len(值們):
        return r
    名們 = [{名表[k].strip().lower() for k in re.findall('[^\\s.@,()]+', 行) if k in 名表} for 行 in 問們]
    共 = set.intersection(*名們)
    問句們 = [s for s in 題文正規.切句(q) if s.endswith('?')]
    問句 = (問句們[-1] if 問句們 else q).lower()
    位們 = []
    for 名 in 名們:
        位 = [m.start() for n in 名 - 共 for m in re.finditer('\\b' + re.escape(n.split('的')[-1]) + '(?:s|es)?\\b', 問句)]
        位們.append(min(位) if 位 else None)
    if None in 位們 or len(set(位們)) != len(位們):
        return {'判': '拒', '答': None, '因': f'【關係讀錯】多個所求配不準問句順序：{問們}（原答 {a}）', '表': 表, '類': '關係讀錯', '來源': '雙答排序'}
    排 = [v for _, v in sorted(zip(位們, 值們))]
    return r if 排 == 值們 else dict(r, 答=', '.join(排), 因=f"{r.get('因') or ''}（多所求照問句順序排：{a} → {', '.join(排)}）")

def _事實表答回退(q: str) -> dict:
    r = _事實表答含樹(q)
    if r.get('判') == '答' or _硬守門(r) or os.environ.get('指揮前置_拒答回退', '1') == '0':
        return r
    import 句法解壓
    import 可略句
    q_d, 規 = 句法解壓.攤平(q)
    if 規:
        q_d = 只換改到的句(q, lambda _q: q_d)
        r2 = 回退全消費(q_d, _事實表答含樹(q_d))
        if r2.get('判') == '答':
            return dict(r2, 來源=f"句法解壓（{'＋'.join(規)}）＋{r2.get('來源') or ''}", 因=f"（原題拒：{(r.get('因') or '')[:60]}）句法解壓後答｜{r2.get('因') or ''}")
        if _硬守門(r2):
            return r
    for 底 in [q_d, q] if 規 else [q]:
        q_c, 略句 = 可略句.略(底)
        if not 略句:
            continue
        if 題文正規_擴充.補集問不可略(底, 略句):
            continue
        r3 = 回退全消費(q_c, _事實表答含樹(q_c))
        if r3.get('判') == '答':
            路 = '句法解壓＋可略句' if 底 is not q else '可略句'
            return dict(r3, 來源=f"{路}＋{r3.get('來源') or ''}", 因=f"（原題拒）{路}，略：{' / '.join((s[:50] for s in 略句))}｜{r3.get('因') or ''}")
    return r

def 回退全消費(q: str, r: dict) -> dict:
    if r.get('判') != '答' or os.environ.get('指揮前置_回退全消費', '1') == '0':
        return r
    缺 = 出口沒消費的數(q, [r.get('表') or ''])
    if not 缺:
        return r
    return {'判': '拒', '答': None, '因': f"【回退沒消費】回退路答 {r.get('答')}，題給的數 {缺} 沒進表", '表': r.get('表') or '', '類': '回退沒消費', '來源': r.get('來源')}

def _事實表答含樹(q: str) -> dict:
    原 = q
    r = _事實表答本(q)
    if (整 := _整箱移出(原)):
        return {'判': '拒', '答': None, '因': f"【規則守門】{整}：{(r.get('因') or '')[:80]}", '表': r.get('表') or '', '類': '規則守門', '來源': r.get('來源')}
    if r.get('判') == '答':
        if (漏數 := 題文正規_擴充.容器單量漏進表(原, str(r.get('表') or ''))):
            return {'判': '拒', '答': None, '因': f'【規則守門】容器單量句（Each … {漏數}）未進事實表，拒答以防漏算', '表': r.get('表') or '', '類': '規則守門', '來源': r.get('來源')}
        return r
    if r.get('類') == '規則守門':
        return r
    import 每句出事實
    if 每句出事實._分原兩讀源[1] + '=' in str(r.get('因') or ''):
        return dict(r, 類='規則守門')
    if '未定' in str(r.get('因') or '') and '物件差' in (r.get('表') or '') and ('幾何' in r['表']):
        return dict(r, 類='規則守門', 因=f"【規則守門】兩物件面積差未定：{r.get('因')}")
    if '未定' in str(r.get('因') or '') and _不定持有(原):
        return dict(r, 類='規則守門', 因=f"【規則守門】起始量寫了 some／a few 沒給數，算不出：{(r.get('因') or '')[:80]}")
    子集拒 = any((k in str(r.get('因') or '') for k in _定論拒因))
    if (容 := _容量未知容器(原)):
        return dict(r, 類='規則守門', 因=f"【規則守門】問的物裝在 {容}，每個 {容} 裝幾個沒說：{(r.get('因') or '')[:80]}")
    if (止 := 題文正規_擴充.樹回退止血(原, r)):
        return dict(r, 類='規則守門', 因=f"{r.get('因') or ''}｜樹讀者沒收：{止}")
    import 樹讀者
    if 樹讀者.範圍() == '0':
        return r
    if (跨 := _跨日時刻(原)):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：{跨}，鐘面相減不對")
    if '（有起始量）' in str(r.get('因') or ''):
        return r
    import 問句讀法 as _問讀
    import 率時長
    import 每句出事實
    原 = 只換改到的句(只換改到的句(只換改到的句(題文正規.單位統一(原), 每句出事實.動名前置攤開), 題文正規.事件正規), 題文正規.否定部分)
    原 = 只換改到的句(原, 題文正規.被動分詞前置量)
    樹原 = 只換改到的句(原, 率時長.率乘時長) if len(re.findall('(?i)\\bfor (?:\\d+|two|three|four|five|six|seven|eight|nine|ten) [a-z]+s\\b', 原)) >= 2 else 原
    t = 樹讀者.讀(只換改到的句(樹原, _問讀.問句換說), 樹讀者.事實表沒讀數(題面正規化(原)))
    if t is None:
        if 樹讀者.末擋:
            r = dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：{樹讀者.末擋[-1]}")
        return r
    if 子集拒 and (not re.search('(?m)^t(?:[1-9]\\d*|0 (?:取分|比較|加總))', str(t.get('表') or ''))):
        return dict(r, 類='規則守門', 因=f"{r.get('因') or ''}｜樹讀者沒收：樹表沒事件，等於拿總數答")
    if re.search('所求描述有事件動詞|移入（\\w+）不是恰好一筆|移入那句還有別的事件', str(r.get('因') or '')) and re.search('(?i)\\b(?:did|does|do|will)\\b[^?]*\\?\\s*$', 原) and (mq := re.search('(?m)^問 (\\S+)\\.(\\S+)', str(t.get('表') or ''))) and re.search('(?m)^t0 量\\(' + re.escape(mq[1]) + ', ' + re.escape(mq[2]) + ', (?!0\\s*\\))', str(t.get('表') or '')) and re.search('(?m)^t[1-9]\\d* (?:重複\\(\\S+ )?(?:移轉|移動)\\((?:' + re.escape(mq[1]) + ' -> |\\S+ -> ' + re.escape(mq[1]) + ',)', str(t.get('表') or '')):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：問事件量，樹問的是有起始量的持有")
    _句s = 每句出事實_句們(原)
    if (修 := _樹修飾錯接(_句s, t.get('答'))):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：{修}")
    if (雙 := _雙收方(_句s)) and any((re.search('\\b' + re.escape(a) + '\\b', _句s[-1]) for a in 雙)):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：問的人跟別人一起收到，每人分幾個沒說")
    末各源.append(('樹讀者', {'判': '答', '值': t['答']}))
    末路[:] = ['樹讀者']
    t['因'] = f"（事實表拒：{(r.get('因') or '')[:80]}）樹讀者答"
    return t

def _事實表答本(q: str) -> dict:
    import 每句出事實
    答們, 讀因, 表們 = ([], None, [])
    末各源.clear()
    末路.clear()
    import 問句讀法 as _問讀
    _管 = _問讀.載().get('擁有保管') or {}
    _原句 = 題文正規.切句(q)
    if len(_原句) > 1 and _管:
        _身詞 = set(re.findall('[a-z]+', ' '.join(_原句[:-1]).lower()))
        _問詞 = set(re.findall('[a-z]+', _原句[-1].lower()))
        if _身詞 & set(_管.get('保管動詞', [])) and _問詞 & set(_管.get('擁有問詞', [])):
            _保 = [w.lower() for w in _管.get('保管動詞', []) + _管.get('歸還詞', [])]

            def _是保管句(s):
                return any((re.search(f'\\b{re.escape(w)}\\b', s.lower()) for w in _保))

            def _有事件(s, 除=()):
                low = re.sub('|'.join((f'\\b{re.escape(w)}\\b' for w in 除)), ' ', s.lower()) if 除 else s.lower()
                return any((每句出事實._方向().get(w) for w in re.findall('[a-z]+', low)))
            _留 = [s for s in _原句[:-1] if not _是保管句(s)]
            _拿 = [s for s in _原句[:-1] if _是保管句(s)]
            if _留 and (not any((_有事件(s, _保) for s in _拿))) and (not any((_有事件(s) for s in _留))):
                r2 = _事實表答本(' '.join(_留 + _原句[-1:]))
                if r2.get('判') == '答':
                    r2 = dict(r2, 來源=f"保管格（拿掉保管句 {len(_拿)}）＋{r2.get('來源')}")
                return r2
            return {'判': '拒', '答': None, '因': '【規則守門】問擁有（own／belong），題身只有借出／借入（保管）事件，擁有與保管分不清', '表': '', '類': '規則守門', '來源': '守門'}
    舊q = 題面正規化(q, 事實表改寫=False)
    q = 題面正規化(q)
    _句s = 每句出事實._句們(q)
    _子s = []
    for _i, 句 in enumerate(_句s[:-1]):
        _分 = [c for c in re.split(',?\\s+(?:and|but|then|while)\\s+|;\\s*', 句) if c.strip()]
        for _j, c in enumerate(_分):
            _子s.append((c, 句, ' '.join(_分[_j + 1:] + _句s[_i + 1:-1])))
    for 句, _整, _後 in _子s:
        if re.search('\\b(?:[Nn]ow|[Tt]hen|[Aa]fterwards?|[Ii]n the end)\\b[^.?!]*\\b(?:has|have|had|are|is|were|was)\\s+\\d', _後):
            continue
        if not 每句出事實._數們(句) and (not re.search('\\b(?:had|has|have)\\s+(?:some|a few|several)\\b', 句)) and (not re.search('\\b(?:twice|half|times|double[ds]?|triple[ds]?|as many|as much|thirds?|quarters?|fifths?|percent|all|rest|remaining|same)\\b|\\d', 句, re.I)) and re.search('\\b(?:some|a few|several|a (?:handful|bunch|pile|packet|batch|load|stack|bag|box|heap|pocketful|number) of|more)\\b', 句, re.I) and (any((每句出事實._方向().get(w.lower()) for w in re.findall('[A-Za-z]+', _整))) or 每句出事實._被動事件.search(_整)):
            return _缺量答(q, f'【規則守門】有得失事件但沒寫數（未知量）：{句[:60]}', 舊q)
    for 句 in 每句出事實._句們(q)[:-1]:
        me = re.search('\\b(?:to|for|among|between|with) each of (?:his|her|their|the|its|my|our) ([a-z]+)\\b', 句)
        if me and (not re.search('\\b\\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}?' + re.escape(me.group(1)) + '\\b', q)):
            return {'判': '拒', '答': None, '因': f'【規則守門】每人一份但人數沒寫（未知量）：{句[:60]}', '表': '', '類': '規則守門', '來源': '守門'}
    r = _合作完工守門(q)
    if r:
        return r
    for 源, 表, 因 in _卡源們(舊q):
        if 表 == '拒':
            return {'判': '拒', '答': None, '因': f'【規則守門】{源}：{因}', '表': '', '類': '規則守門', '來源': 源}
        if 表 is None:
            讀因 = 讀因 or f'【漏讀】{源}：{因}'
            continue
        表們.append((源, 表, _模擬(表)))
    表 = _倒推表(舊q)
    if 表:
        表們.append(('倒推卡', 表, _模擬(表)))
    表 = _英文讀解表(舊q)
    if 表:
        表們.append(('英文讀解帳', 表, _模擬(表)))
    表 = _思考迴圈表(舊q) if os.environ.get('指揮前置_思考迴圈表', '1') != '0' else None
    if 表:
        表們.append(('思考迴圈讀格', 表, _模擬(表)))
    簿, 因 = 每句出事實.讀(q)
    if 簿 is None and (not str(因 or '').startswith('【規則守門】')):
        簿缺, _ = 每句出事實.讀缺量(q, 舊q)
        if 簿缺 is not None:
            簿 = 簿缺
    已登 = set(getattr(簿, '數格', {}) or {}) if 簿 is not None else set()
    if 簿 is not None and getattr(簿, '候選組們', None):
        for 組 in 簿.候選組們:
            已登 |= set(getattr(組, '數格', {}) or {}) if not isinstance(組, (list, tuple, dict)) else set()
    if 簿 is None and str(因 or '').startswith('【規則守門】'):
        return {'判': '拒', '答': None, '因': 因, '表': '', '類': '規則守門', '來源': '每句出事實'}
    if 簿 is None:
        讀因 = 讀因 or 因
    elif getattr(簿, '候選組們', None):
        表們.append(_候選組判(簿))
    else:
        表 = 簿.輸出(None)[1]
        r = _模擬(表)
        源 = '每句出事實'
        if r.get('判') != '答' and getattr(簿, '整題讀', None) == '圖形關係':
            return {'判': '拒', '答': None, '因': f"【規則守門】圖形的關係都讀懂了，條件不夠：{r.get('拒因') or ''}", '表': 表, '類': '規則守門', '來源': 源}
        if r.get('判') == '未定' and (not _不定持有(q)):
            問帳 = str(簿.問 or '').split('@')[0]
            起帳 = {f[5]: f'{f[3]}.{f[4]}' for f in 簿.事實 if f[0] == '量' and len(f) > 5 and isinstance(f[5], str)}
            問帳們 = {問帳}
            for f in 簿.事實:
                if f[0] == '比較' and str(f[4]).split('@')[0] == 問帳:
                    問帳們.add(str(f[3]).split('@')[0])
            for f in 簿.事實:
                if f[0] == '加總' and str(f[3]).split('@')[0] in 問帳們:
                    問帳們 |= {str(x).split('@')[0] for x in f[4]}
            首事 = {}
            for f in sorted((f for f in 簿.事實 if f[0] == '移轉'), key=lambda f: f[2]):
                for 端, 向 in ((f[3], '給'), (f[4], '得')):
                    if 端 != '外':
                        首事.setdefault(str(端), 向)
            給方 = {k for k, v in 首事.items() if v == '給'}
            候 = [n for n, 角 in 簿.量角色.items() if 角.get('預設候選') and 簿.量名.get(n, 0) is None and (起帳.get(n) in 問帳們) and (起帳.get(n, '').split('.')[0] not in 給方)]
            人名 = {v: k for k, v in 簿.人.items()}
            文們 = 每句出事實._句們(q)[:-1]

            def 先提過(n):
                人 = 起帳.get(n, '').split('.')[0]
                名 = 人名.get(人)
                句 = [int(m[1]) for f in 簿.事實 if f[0] == '移轉' and 人 in (f[3], f[4]) and (m := re.match('S(\\d+)\\.', str(f[1])))]
                return bool(名 and 句 and any((re.search(f'\\b{re.escape(str(名))}\\b', s) and re.search('\\d', s) for s in 文們[:min(句)])))
            候 = [n for n in 候 if not 先提過(n)]
            if 候:
                for n in 候:
                    簿.量名[n] = 0
                    簿.量角色[n] = dict(簿.量角色[n], 角色='起始·預設0（依 12-07 使用者決定）')
                表2 = 簿.輸出(None)[1]
                r2 = _模擬(表2)
                if r2.get('判') == '答':
                    表, r, 源 = (表2, r2, '每句出事實（起始預設0）')
        表們.append((源, 表, r))
    末各源[:] = [(源, r) for 源, _, r in 表們]
    from fractions import Fraction as _F
    題數 = []
    for s in 每句出事實._句們(q)[:-1]:
        for x in 每句出事實._數們(s):
            if x[2] is None or re.match('[-\\s]?(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b|/\\d', s[x[1]:], re.I):
                continue
            題數.append((x[2], bool(re.match('\\s*(?:%|percent)', s[x[1]:], re.I))))

    def _守恆(表):
        字 = str(表)
        表值 = set()
        for s in re.findall('(?<![\\w.])-?\\d+(?:\\.\\d+)?(?:/\\d+)?', 字):
            try:
                表值.add(_F(s))
            except (ValueError, ZeroDivisionError):
                pass
        絕 = {abs(v) for v in 表值}
        for n, 百 in 題數:
            n = abs(_F(n))
            if n in 絕 or (百 and (n / 100 in 絕 or 1 - n / 100 in 絕 or 1 + n / 100 in 絕)):
                continue
            return '缺數'
        return True

    def _容器缺(表):
        字 = str(表)
        物名們 = dict(re.findall('(?m)^名 (物\\d+) = ([^;]+?)\\s*;', 字))
        for 號, 名 in 物名們.items():
            mo = re.match('(.+?) of (.+)$', 名)
            if mo and mo.group(2).strip() in 物名們.values() and (not re.search('(?m)^\\S*\\s*率\\(', 字)):
                return False
        return True
    答源們 = [源 for 源, 表, r in 表們 if r.get('判') == '答']
    末缺數源[:] = [源 for 源, 表, r in 表們 if r.get('判') == '答' and len(答源們) == 1 and (_守恆(表) == '缺數')]
    缺數源 = [源 for 源, 表, r in 表們 if r.get('判') == '答' and (not _容器缺(表))]
    import 樹讀者 as _樹
    整題讀源 = {'每句出事實'} if 簿 is not None and getattr(簿, '整題讀', None) else set()
    缺數源 += [源 for 源, 表, r in 表們 if r.get('判') == '答' and isinstance(表, str) and (源 not in 整題讀源 and (_樹.移轉句沒進表(q, 表) or _樹.問處帳沒事件(q, 表)) or 人數當物量(q, 表) or 每句出事實.外人當持有(q, 表))]
    表們 = [(源, 表, r) for 源, 表, r in 表們 if 源 not in 缺數源]
    for 源, 表, r in 表們:
        if r.get('判') == '拒':
            return {'判': '拒', '答': None, '因': f"【表對但解不出】{源} 因果模擬判拒：{r.get('拒因') or ''}", '表': 表, '類': '表對但解不出', '來源': 源}
        if r.get('判') == '答' and (_值(r.get('值')) is not None or r.get('多值')):
            答們.append((源, 表, r['值'] if r.get('多值') else _值(r.get('值'))))
    if os.environ.get('指揮前置_逐句改寫', '1') != '0':
        r1 = _逐句接力(q, 表們)
        if r1 is not None:
            末路[:] = [r1.pop('路')]
            return r1
    末路[:] = ['②多源比對']
    破 = [x for x in 答們 if re.search('(?m)^名 物\\d+ = [-–/%.,]', x[1] or '')]
    if 破:
        答們 = [x for x in 答們 if x not in 破]
        if not 答們:
            return {'判': '拒', '答': None, '因': '【漏讀】這句有數，沒有句型對上：分數或數字被切斷，讀成了別的東西', '表': 破[0][1], '類': '漏讀', '來源': 破[0][0]}
    if 答們 and os.environ.get('指揮前置_出口覆蓋', '1') != '0':
        沒讀 = 出口沒讀的句(q, [表 for _, 表, _ in 答們], 已登 if any((源.startswith(('每句出事實', '世界事實')) for 源, _, _ in 答們)) else set())
        if 沒讀:
            return {'判': '拒', '答': None, '因': f'【漏讀】這句沒人讀懂、寫出的數沒進任何表：{沒讀[:60]}', '表': 答們[0][1], '類': '漏讀', '來源': '出口覆蓋'}
    值們 = {v for _, _, v in 答們}
    if len(值們) > 1:
        return {'判': '拒', '答': None, '因': '【關係讀錯】工具交的事實互相衝突：' + '；'.join((f'{s}={v}' for s, _, v in 答們)), '表': 答們[0][1], '類': '關係讀錯', '來源': '衝突'}
    if 答們:
        源, 表, v = 答們[0]
        return {'判': '答', '答': v, '因': '', '表': 表, '類': '答', '來源': '＋'.join((s for s, _, _ in 答們))}
    if 表們:
        源, 表, r = 表們[0]
        return {'判': '拒', '答': None, '因': f"【表對但解不出】{源} 因果模擬{r.get('判')}：{r.get('拒因') or ''}", '表': 表, '類': '表對但解不出', '來源': 源}
    類 = 讀因[1:讀因.index('】')] if 讀因 and 讀因.startswith('【') and ('】' in 讀因) else '漏讀'
    return {'判': '拒', '答': None, '因': 讀因 or '【漏讀】沒有工具讀得出', '表': '', '類': 類, '來源': ''}
末路: list = []

def _逐句接力(q, 表們):
    import 每句出事實 as M
    import 事實行說話 as S
    句們 = M._句們(q)
    if len(句們) < 2:
        return None
    主 = next(((源, 表, r) for 源, 表, r in 表們 if 源.startswith('每句出事實') and isinstance(表, str)), None)
    他 = [(源, 表) for 源, 表, _ in 表們 if not 源.startswith('每句出事實') and isinstance(表, str) and 表]
    if 主 is not None:
        改 = S.逐句改寫(句們, [('每句出事實', 主[1])] + 他, set())
        if 改['衝突']:
            return {'判': '拒', '答': None, '因': f"【關係讀錯】同一句兩條線讀成不同意思：{改['衝突']}", '表': 主[1], '類': '關係讀錯', '來源': '逐句衝突', '路': '①衝突'}
        r = 主[2]
        if r.get('判') == '答' and _值(r.get('值')) is not None:
            return {'判': '答', '答': _值(r.get('值')), '因': '', '表': 主[1], '類': '答', '來源': 主[0] + '（逐句①）', '路': '①'}
        return None
    壞 = {句們.index(s) for s, _ in M.讀不出的句(q) if s in 句們[:-1]}
    if not 壞 or not 他:
        return None
    改 = S.逐句改寫(句們, 他, 壞)
    if 改['衝突']:
        return {'判': '拒', '答': None, '因': f"【關係讀錯】同一句兩條線讀成不同意思：{改['衝突']}", '表': '', '類': '關係讀錯', '來源': '逐句衝突', '路': '①衝突'}
    if not 改['題'] or 壞 - {i for k, _, _ in 改['改'] for i in k}:
        return None
    原數 = sorted((x[2] for s in 句們[:-1] for x in M._數們(s) if x[2] is not None))
    新句 = M._句們(改['題'])
    if sorted((x[2] for s in 新句[:-1] for x in M._數們(s) if x[2] is not None)) != 原數:
        return None
    簿, 因 = M.讀(改['題'])
    if 簿 is None or getattr(簿, '候選組們', None):
        return None
    表 = 簿.輸出(None)[1]
    r = _模擬(表)
    if r.get('判') != '答' or _值(r.get('值')) is None:
        return None
    說明 = '；'.join((f"句{k}［{源}］→ {' '.join(新)}" for k, 源, 新 in 改['改']))
    return {'判': '答', '答': _值(r.get('值')), '因': f"（逐句改寫）{說明}｜改寫後題面：{改['題']}", '表': 表, '類': '答', '來源': '每句出事實（逐句改寫①）', '路': '①改寫'}

def 出口覆蓋數(表們) -> set:
    from fractions import Fraction as _F
    值 = set()
    for 表 in 表們:
        for s in re.findall('(?<![\\w.])-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(表)):
            try:
                值.add(abs(_F(s)))
            except (ValueError, ZeroDivisionError):
                pass
    return 值

def 人數當物量(q: str, 表) -> str:
    import 吸附 as _A
    import 每句出事實 as M
    典 = _A._詞典()
    物名 = dict(re.findall('(?m)^名 (物\\d+) = ([^;\\n]+?)\\s*(?:;|$)', str(表)))
    身 = ' '.join(每句出事實_句們(q)[:-1])
    for 物, n in re.findall('(?m)^t\\d+ 量\\([^,]+, (物\\d+), (\\d+(?:\\.\\d+)?)\\)', str(表)):
        for m in re.finditer(f'(?<![\\w.]){re.escape(n)} ([a-z]+)\\b', 身):
            w = m.group(1).lower()
            名詞 = 物名.get(物, '').strip().lower().split()
            if '吸附·常用集體' in 典.get((w,), []) and M._幹(w) not in {M._幹(' '.join(名詞))} | ({名詞[0], M._幹(名詞[-1])} if len(名詞) == 2 else set()):
                return f'題身 {n} {w} 是人數，表上當成 {物名.get(物, 物)} 的量'
    return ''
_期名 = {'monthly': 'month', 'weekly': 'week', 'daily': 'day', 'yearly': 'year'}

def 問句沒用到(q: str, 表: str) -> str:
    from fractions import Fraction as _F
    句們 = [s for s in 題文正規.切句(q.strip()) if s.strip()]
    if len(句們) >= 2 and (not re.search('\\d', __import__('數量正規').正規(q)[0])) and (物 := re.search('(?i)\\bhow many ([a-z]+)', 句們[-1])) and re.search(f'(?i)(?<!as )\\b(?:a few|several|some|many|a lot of|lots of|plenty of) (?:[a-z]+ )?{物[1]}\\b', ' '.join(句們[:-1])):
        return 物[1]
    if len(句們) >= 2 and (約 := re.search('(?i)\\b(?:about|almost|nearly|roughly|approximately|around) (?:twice|half|double|triple|\\d+ times) (?:as |the |that\\b)', ' '.join(句們[:-1]))):
        return 約[0].strip()
    if len(句們) >= 2 and (占 := re.search('(?i)\\b\\d+ (?:out of|in) every \\d+ ([a-z]+)', ' '.join(句們[:-1]))):
        import 每句出事實
        幹, 餘 = (每句出事實._幹, ' '.join(句們[:-1]).replace(占[0], ' '))
        有 = [幹(w) for m in re.finditer('(?<![\\w.])\\d[\\d,.]*((?: [a-z]+){1,3})', 餘) for w in m[1].split()]
        if 有 and 幹(占[1].lower()) not in 有 and (幹(占[1].lower()) not in [幹(w) for w in re.findall('[a-z]+', 餘.lower())]):
            return 占[1]
    if not 表 or len(句們) < 2:
        return ''
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    數樣 = '(?<![\\w/.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w/%]|[.,]\\d)'
    取 = lambda s: [(m, _F(m[0].rstrip(',').replace(',', ''))) for m in re.finditer(數樣, s)]
    值, 身數 = (出口覆蓋數([表]), {n for _, n in 取(身)})
    for m, n in 取(問):
        if n not in 值 and n not in 身數 and (not re.search('(?i)\\b(?:the|these|those|all|both) $', 問[:m.start()])):
            return ' '.join(問[m.start():].split()[:2]).rstrip('?.,')
    期 = '(year|month|week|day)'
    問期 = {x.lower() for x in re.findall(f'(?i)\\b(?:whole|entire|full|next|a|one|per|each|every|the) {期}\\b', 問)}
    率期 = {x.lower() for x in re.findall(f'(?i)\\b(?:per|a|each|every) {期}\\b', q)} | {_期名[x.lower()] for x in re.findall('(?i)\\b(monthly|weekly|daily|yearly)\\b', q)}
    if 問期 and 率期 and (not 問期 & 率期) and ('常識：1 ' not in re.sub('常識：1 percent', '', 表)) and (not re.search('\\b(?:12|52|365|7|30)\\b', 表)):
        return next(iter(問期))
    所求 = re.search('^問 (\\w+)\\s*$', 表, re.M)
    if re.search('(?i)\\b(?:average|mean)\\b', 問) and 所求 and re.search(f'加總\\({所求[1]},', 表):
        return 'average'
    return '' if '問 圖形所求' in 表 else _問的東西沒給數(句們)
_物主動 = '(?:has|have|is|travels?|moves?|goes|runs?|drives?|holds?|weighs?|costs?)'

def _問的東西沒給數(句們) -> str:
    import 每句出事實
    幹 = lambda w: 每句出事實._幹(w.lower())
    m = re.search('\\b(?:of|does|did|do|will|is|was|can|has) the ([a-z]+)(?= (?:travel|go|drive|cover|have|need|hold|cost|weigh|run|move)\\b|\\?| in [a-z ]+\\?)', 句們[-1])
    if not m:
        return ''
    方單 = '(?i)\\bsquare (?=(?:centi|milli|kilo)?met|inch|feet|foot|yard|mile|unit|(?:c|m|k)?m\\b)'
    x, 身 = (幹(m[1]), [re.sub(方單, '', s) for s in 句們[:-1]])
    if any(((k := re.search('\\b(?:an?|the) ([a-z]+) (?:is|equals) (?:equal to |the same as )?(?:that|the [a-z ]+?) of (?:an?|the) ([a-z]+)\\b.*\\d', s)) and 幹(k[1]) == x != 幹(k[2]) for s in 身)):
        return m[1]
    有 = [s for s in 身 if x in {幹(w) for w in re.findall('[A-Za-z]+', s)}]
    主句 = [(s, 幹(n[1])) for s in 身 if (n := re.match('(?:A|An|The) ([a-z]+) ' + _物主動 + '\\b', s))]
    if not 有:
        return m[1] if len({y for _, y in 主句}) >= 2 else ''
    if any((re.search('\\d', s) for s in 有)) or not any((re.search('\\b(?:same|equal|as)\\b', s) for s in 有)):
        return ''
    return m[1] if any((re.search('\\d', s) and y != x for s, y in 主句)) else ''

def 出口沒讀的句(q: str, 表們, 已登=frozenset()) -> str | None:
    import 每句出事實
    from fractions import Fraction as _F
    值 = 出口覆蓋數(表們)
    for i, s in enumerate(每句出事實._句們(q)[:-1]):
        數 = []
        for x in 每句出事實._數們(s):
            if (i, x[0]) in 已登:
                數.append(True)
                continue
            if x[2] is None or re.match('[-\\s]?(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b|/\\d', s[x[1]:], re.I):
                continue
            n = abs(_F(x[2]))
            百 = bool(re.match('\\s*(?:%|percent)', s[x[1]:], re.I))
            數.append(n in 值 or (百 and (n / 100 in 值 or 1 - n / 100 in 值 or 1 + n / 100 in 值)))
        if 數 and (not any(數)) and _該讀(s):
            return s
        if 數 and (not any(數)) and _方向待定句(s, 每句出事實._句們(q)[-1]):
            return s
        if 數 and (not all(數)) and _被動件事件(s, 每句出事實._句們(q)[-1]):
            return s
    return None
_待定快 = None

def _方向待定句(s: str, 問句: str) -> bool:
    global _待定快
    import json as _j
    from pathlib import Path as _待定P
    import 骨架
    import 每句出事實
    if _待定快 is None:
        import 概念詞
        表 = _待定P(__file__).resolve().parent / '英文階梯' / '概念表_分' / '移轉_得失.jsonl'
        _待定快 = {w for l in open(表, encoding='utf-8') if (d := _j.loads(l)).get('細類') == '移轉·方向待定' and re.fullmatch('[a-z]+', d.get('詞') or '') for w in [d['詞'], *概念詞.詞形(d['詞'])]}
    if re.search('\\b(?:would|could|should|if|unless|plans?|planned|wants?|wanted|hopes?|hoped|promised?|promises|intends?|going to|needs?|needed|expects?)\\b', s, re.I):
        return False
    try:
        骨 = 骨架.骨架(s)
    except Exception:
        return False
    if not 骨 or (骨.get('動') or '').lower() not in _待定快 or (not 骨.get('物')):
        return False
    物 = 每句出事實._幹(str(骨['物']).lower())
    return any((每句出事實._幹(w) == 物 for w in re.findall('[a-z]+', 問句.lower())))

def _被動件事件(s: str, 問句: str) -> bool:
    try:
        import 骨架
        骨 = 骨架.骨架(s)
    except Exception:
        return False
    if not 骨 or not 骨.get('被動') or (not (骨.get('主體') or {}).get('數')) or (not 骨.get('物')):
        return False
    import 每句出事實
    物 = 每句出事實._幹(str(骨['物']).lower())
    return any((每句出事實._幹(w) == 物 for w in re.findall('[a-z]+', 問句.lower())))

def 一句題(q: str) -> bool:
    return len([s for s in 題文正規.切句(q.strip()) if s.strip()]) == 1

def 出口沒消費的數(q: str, 表們, 含問句: bool=False) -> list:
    import 每句出事實
    from fractions import Fraction as _F
    值 = 出口覆蓋數(表們)
    缺 = []
    句們 = 每句出事實._句們(題面正規化(q))
    for s in 句們 if 含問句 else 句們[:-1]:
        for x in 每句出事實._數們(s):
            if x[2] is None or re.match('[-\\s]?(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b|/\\d', s[x[1]:], re.I):
                continue
            n = abs(_F(x[2]))
            百 = bool(re.match('\\s*(?:%|percent)', s[x[1]:], re.I))
            候 = {n}
            if (m分 := re.search('(\\d+)/$', s[:x[0]])) and n:
                候 |= {_F(int(m分.group(1))) / n, 1 - _F(int(m分.group(1))) / n}
            if 百:
                候 |= {n / 100, 1 - n / 100, 1 + n / 100} | {1 / v for v in (n / 100, 1 - n / 100, 1 + n / 100) if v}
            if not 候 & 值:
                缺.append(str(x[2]))
    return 缺

def _該讀(s: str) -> bool:
    try:
        import 骨架 as _骨k
        for w in re.findall("(?<![A-Za-z'])[a-z]{3,}(?![A-Za-z'])", s):
            if not _骨k._已知(w):
                return True
    except Exception:
        pass
    if re.search('\\b(?:would|could|should|if|unless|plans?|planned|wants?|wanted|hopes?|hoped|promised?|promises|intends?|going to|needs?|needed|expects?)\\b', s, re.I):
        return False
    import 吸附 as _吸
    if _吸.原地動作句(s):
        return False
    if re.search('(?i)\\b\\d+(?:\\.\\d+)?%? (?:of (?:the|them|these|those|her|his|their)|out of)\\b', s):
        return True
    try:
        import 骨架
        骨 = 骨架.骨架(s)
        return bool(骨 and 骨['動義'] == '改' and 骨['數們'])
    except Exception:
        return False

def 比對(事: dict, 路: dict) -> str:
    a = 事.get('答') if 事.get('判') == '答' else None
    b = _值(路.get('答')) if 路.get('欄') == '主' and 路.get('答') is not None else None
    if a is not None and b is not None:
        return '同答' if a == b else '答案不同'
    if a is not None:
        return '只事實表答'
    if b is not None:
        return '只路線答'
    return '都拒'

def 同步率(計) -> str:
    雙 = 計.get('同答', 0) + 計.get('答案不同', 0)
    return '無法計算' if 雙 == 0 else f"{計.get('同答', 0)}/{雙}（{100 * 計.get('同答', 0) / 雙:.1f}%）"
