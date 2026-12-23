# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F
import 份與整體
import 共用線_分份
import 出口檢查
import 答案整理
import 題文正規
import 題文正規_擴充
import 開題守門
from 交模擬算 import 算一張表
from 題面改寫 import 只換改到的句, 題面正規化

class _跟什麼都相等:

    def __eq__(self, o):
        return True

    def __ne__(self, o):
        return False
    __hash__ = object.__hash__
_能力卡快取 = None

def 載入能力卡():
    global _能力卡快取
    if _能力卡快取 is None:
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
        _能力卡快取 = out
    return _能力卡快取

def _起始說了卻當0(q, 表) -> str:
    if not re.search('(?m)^t0 量\\([^,]+, [^,]+, 0\\)', str(表 or '')):
        return ''
    身 = q[:q.rfind('.') + 1]
    有 = re.findall('\\b(?:have|has|had) (\\d+(?:\\.\\d+)?)\\b(?=[^.?]*\\b(?:together|altogether|in total|in all|combined)\\b)', 身) + re.findall('\\b[A-Z][a-z]+ and [A-Z][a-z]+ (?:have|had) (\\d+(?:\\.\\d+)?)\\b', 身)
    return next((n for n in 有 if not re.search(f'(?<![\\d.]){re.escape(n)}(?![\\d.])', 表)), '')

def 逐張能力卡讀成表(q):
    import 思考迴圈 as T
    import 思考迴圈_指揮 as 指
    import 思考迴圈_翻成交換格式 as 翻
    本, 問 = 指._切(q)
    改 = None
    略 = {x for x in os.environ.get('指揮前置_略卡', '').split(',') if x}
    for 卡 in 載入能力卡():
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
            交 = 指._函(卡['交事實'])(簿, x['記'], _跟什麼都相等())
        except Exception as e:
            yield (卡['名'], None, f'交事實例外 {type(e).__name__}')
            continue
        if not 交 or 簿.未交:
            yield (卡['名'], None, '；'.join((f'{a}：{b}' for a, b in 簿.未交))[:120] or '沒交成')
            continue
        表 = 簿.輸出(None)[1]
        if (漏 := _起始說了卻當0(q, 表)):
            yield (f"卡:{卡['名']}", None, f'題身說有 {漏}，卡卻從 0 算起')
            continue
        yield (f"卡:{卡['名']}", 表, '')

def 倒推卡讀成表(q):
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

def 讀格把不同帳主併成一本(b) -> bool:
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

def 兩人一起收到沒說各幾個(句們) -> set:
    import 字組
    收 = '([A-Z][a-z]+|(?:his|her|their) [a-z]+)'
    out = set()
    for x in 句們[:-1]:
        for m in re.finditer('\\b(?:' + 字組.選('給動詞') + ') (?:\\$?\\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}?[a-z]+ to )?' + 收 + ' and ' + 收 + '\\b', x):
            out |= {m[1], m[2]}
    return out

def 思考迴圈讀格讀成表(q):
    import 思考迴圈 as T
    import 思考迴圈_翻成交換格式 as 翻
    import 每句出事實
    if re.search('(?i)\\b(?:in|at|by) the (?:very )?end of [^.?]*\\?\\s*$', q) and (not 每句出事實.末了片語(q)[0]):
        return None
    q = re.sub('(?<![\\d/])(\\d+)/(\\d+)(?= (?:liters?|litres?|meters?|metres?|kilometers?|miles?|feet|foot|yards?|inch(?:es)?|pounds?|ounces?|grams?|kilograms?|gallons?|quarts?|pints?|cups?|tablespoons?|teaspoons?|hours?|minutes?|acres?)\\b)', lambda m: str(float(F(int(m[1]), int(m[2])))) if int(m[2]) and F(int(m[1]), int(m[2])) * 1000 % 1 == 0 else m[0], q)
    if re.search('(?<![\\d/])\\d+/\\d+ (?:liters?|litres?|meters?|metres?|kilometers?|miles?|feet|foot|yards?|inch(?:es)?|pounds?|ounces?|grams?|kilograms?|gallons?|quarts?|pints?|cups?|tablespoons?|teaspoons?|hours?|minutes?|acres?)\\b', q) or re.search('\\b(?:smallest|fewest|least|minimum) (?:possible )?number of (?:coins|bills)\\b', q, re.I):
        return None
    _句s0 = 每句出事實._句們(q)
    _身 = {w.lower() for s in _句s0[:-1] for w in re.findall('[A-Za-z]+', s)}
    for _m in re.finditer('\\b(?:the|in|on|of|from) ([a-z]+) ([a-z]+s)\\b', _句s0[-1] if _句s0 else ''):
        if _m.group(1) not in _身 and _m.group(2) in _身 and (_m.group(1) not in ('other', 'same', 'two', 'both', 'first', 'second', 'last', 'remaining', 'rest', 'total', 'whole', 'new', 'old', 'each', 'every', 'all')):
            return None
    _不定 = 開題守門.誰持有不定量(q)
    import 思考迴圈_時點 as _時
    if _句s0 and _時.年齡題(q) and (_時._時移(_句s0[-1], T)[0] != 0):
        return None
    if 兩人一起收到沒說各幾個(_句s0):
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
        if 讀格把不同帳主併成一本(內.get('b')):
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
    if 連取兩次分沒寫剩下的(_句s0, f['表']):
        return None
    from 句子成分 import 是人名
    if any((re.fullmatch('[A-Z][a-z]+', 名) and (not 是人名(名, q)) for 名 in re.findall('(?m)^名 \\S+ = (\\S+) ; 人\\s*$', f['表']))):
        return None
    if _問起 and (not re.search('(?m)^問 \\S+@t0\\s*$|^問 \\S+ @ t0\\s*$', f['表'])):
        return None
    return f['表']

def 連取兩次分沒寫剩下的(句們, 表) -> bool:
    from collections import Counter
    格們 = Counter((m.group(1) for m in re.finditer('(?m)^t\\d+ 取分\\(([^,]+?)(?: -> [^,]+)?, ', str(表))))
    if not any((n >= 2 for n in 格們.values())):
        return False
    分句 = [s for s in 句們[:-1] if re.search('(?i)(?:\\b\\d+/\\d+|\\b(?:half|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths)\\b)\\s+of\\s+(?:the|his|her|their|its)\\b', s)]
    return any((not re.search('(?i)\\b(?:remaining|rest|left|remainder|what was left|what is left)\\b', s) for s in 分句[1:]))

def 英文讀解帳讀成表(q):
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

def 問整題讀者(q):
    表們, 讀因 = ([], None)
    for 源, 表, 因 in 逐張能力卡讀成表(q):
        if 表 == '拒':
            return (表們, 讀因, {'判': '拒', '答': None, '因': f'【規則守門】{源}：{因}', '表': '', '類': '規則守門', '來源': 源})
        if 表 is None:
            讀因 = 讀因 or f'【漏讀】{源}：{因}'
            continue
        表們.append((源, 表, 算一張表(表)))
    表 = 倒推卡讀成表(q)
    if 表:
        表們.append(('倒推卡', 表, 算一張表(表)))
    表 = 英文讀解帳讀成表(q)
    if 表:
        表們.append(('英文讀解帳', 表, 算一張表(表)))
    表 = 思考迴圈讀格讀成表(q) if os.environ.get('指揮前置_思考迴圈表', '1') != '0' else None
    if 表:
        表們.append(('思考迴圈讀格', 表, 算一張表(表)))
    return (表們, 讀因, None)
_問的子類沒給數的拒因 = ('不能拿總數答', '這個子類帳（不猜）')

def 子類題身直接給的數(句們):
    mm = re.match('(?i)how many ([a-z]+) ([a-z]+) (?:are|is|were|was|do|does|did|have|has|had|will|would|can|could)\\b', 句們[-1].strip()) if 句們 else None
    if not mm:
        return None
    修, 頭 = map(re.escape, (mm[1], mm[2]))
    給 = [x for s in 句們[:-1] for x in re.findall('(?i)\\b(\\d+(?:\\.\\d+)?) ' + 修 + ' ' + 頭 + '\\b', s)]
    if len(給) != 1 or not any((re.search('(?i)(?<!' + 修 + ' )\\b' + 頭 + '\\b', s) for s in 句們[:-1])):
        return None
    return 給[0]

def 樹把全體當子類(句們, 答) -> str:
    n = 子類題身直接給的數(句們)
    try:
        return f'問的子類題身直接給 {n}，樹答 {答}（把全體當子類）' if n is not None and float(n) != float(答) else ''
    except (TypeError, ValueError):
        return ''

def _不能交給樹讀者(原: str, r: dict) -> dict | None:
    import 每句出事實
    if 每句出事實._分原兩讀源[1] + '=' in str(r.get('因') or ''):
        return dict(r, 類='規則守門')
    if '未定' in str(r.get('因') or '') and '物件差' in (r.get('表') or '') and ('幾何' in r['表']):
        return dict(r, 類='規則守門', 因=f"【規則守門】兩物件面積差未定：{r.get('因')}")
    if '未定' in str(r.get('因') or '') and 開題守門.誰持有不定量(原):
        return dict(r, 類='規則守門', 因=f"【規則守門】起始量寫了 some／a few 沒給數，算不出：{(r.get('因') or '')[:80]}")
    if (歷 := next((x for x in re.split('(?<=[.!?])\\s+', 原)[:-1] if 每句出事實._說來歷.match(x)), None)):
        return dict(r, 類='規則守門', 因=f'【規則守門】說的是從哪來、怎麼來，不是進來或離開幾個：{歷}')
    if (容 := 開題守門.容量未知容器(原)):
        return dict(r, 類='規則守門', 因=f"【規則守門】問的物裝在 {容}，每個 {容} 裝幾個沒說：{(r.get('因') or '')[:80]}")
    if (止 := 題文正規_擴充.樹回退止血(原, r)):
        return dict(r, 類='規則守門', 因=f"{r.get('因') or ''}｜樹讀者沒收：{止}")
    import 樹讀者
    if 樹讀者.範圍() == '0':
        return r
    if (跨 := 開題守門.跨日時刻(原)):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：{跨}，鐘面相減不對")
    if re.search('（有起始量）|故事裡沒有這件事', str(r.get('因') or '')):
        return r
    return None

def 樹把兩種容器當一種(句們) -> str:
    裝 = {}
    for s in 句們[:-1]:
        if (m := re.match('(?i)^(?:each|every) ([a-z]+) of ([a-z]+(?: [a-z]+)?) (?:weighs|costs|holds|contains|has|is)\\b', s.strip())):
            裝.setdefault(m[1].lower(), set()).add(m[2].lower())
    return next((f"{c} 有 {'、'.join(sorted(v))} 兩種，樹當成同一種" for c, v in 裝.items() if len(v) > 1), '')

def _樹答不能收(原: str, r: dict, t: dict) -> dict | None:
    import 每句出事實
    樹表 = str(t.get('表') or '')
    if any((k in str(r.get('因') or '') for k in _問的子類沒給數的拒因)) and (not re.search('(?m)^t(?:[1-9]\\d*|0 (?:取分|比較|加總))', 樹表)):
        return dict(r, 類='規則守門', 因=f"{r.get('因') or ''}｜樹讀者沒收：樹表沒事件，等於拿總數答")
    if re.search('所求描述有事件動詞|移入（\\w+）不是恰好一筆|移入那句還有別的事件', str(r.get('因') or '')) and re.search('(?i)\\b(?:did|does|do|will)\\b[^?]*\\?\\s*$', 原) and (mq := re.search('(?m)^問 (\\S+)\\.(\\S+)', 樹表)) and re.search('(?m)^t0 量\\(' + re.escape(mq[1]) + ', ' + re.escape(mq[2]) + ', (?!0\\s*\\))', 樹表) and re.search('(?m)^t[1-9]\\d* (?:重複\\(\\S+ )?(?:移轉|移動)\\((?:' + re.escape(mq[1]) + ' -> |\\S+ -> ' + re.escape(mq[1]) + ',)', 樹表):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：問事件量，樹問的是有起始量的持有")
    _句s = 每句出事實._句們(原)
    if (修 := 樹把全體當子類(_句s, t.get('答'))):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：{修}")
    if (種 := 樹把兩種容器當一種(_句s)):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：{種}")
    if (雙 := 兩人一起收到沒說各幾個(_句s)) and any((re.search('\\b' + re.escape(a) + '\\b', _句s[-1]) for a in 雙)):
        return dict(r, 因=f"{r.get('因') or ''}｜樹讀者沒收：問的人跟別人一起收到，每人分幾個沒說")
    return None

def 問樹讀者(原: str, r: dict) -> dict:
    if (不交 := _不能交給樹讀者(原, r)) is not None:
        return 不交
    import 樹讀者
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
    if (不收 := _樹答不能收(原, r, t)) is not None:
        return 不收
    t['因'] = f"（事實表拒：{(r.get('因') or '')[:80]}）樹讀者答"
    return t

def 分份的題聽分份的(正題: str, r: dict) -> dict:
    if r.get('判') == '答' and 答案整理.哪條路答的(r) != '事實表':
        return 份與整體.接(正題) or 共用線_分份.接(正題) or r
    份 = 份與整體.接(正題)
    if not 份:
        return r
    if r.get('判') != '答':
        return 份
    if 份與整體.同答(r, 份):
        return r
    return dict(份, 判='拒', 答=None, 類='守門', 因=f"【份與整體】兩種讀法不同：{r.get('答')} 和 {份.get('答') or 份.get('因')}")
_換題面也沒用的類 = ('規則守門', '關係讀錯')
_換題面也沒用的因 = ('規則守門', '因果模擬判拒', '工具交的事實互相衝突', '同一句兩條線讀成不同意思', '配法不唯一', '未知量')

def 換題面也沒用的拒(r: dict) -> bool:
    return r.get('類') in _換題面也沒用的類 or any((k in (r.get('因') or '') for k in _換題面也沒用的因))

def 拒答後換題面重讀(q: str, 讀題) -> dict:
    r = 讀題(q)
    import 每份句
    if (出 := 每份句.放出(q)):
        r5 = 每份句答的要用到每個數(出[0], 讀題(出[0]))
        if r5.get('判') == '答' and str(r5.get('答')) != str(r.get('答')):
            return dict(r5, 來源=f"每份句（放出）＋{r5.get('來源') or ''}", 因=f"（原讀：{r.get('答') or (r.get('因') or '')[:60]}）放進容器＝離開手上｜{r5.get('因') or ''}")
        if r.get('判') == '答' and r5.get('判') != '答' and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(r['答'])) and (F(str(r['答'])) > F(出[1].replace(',', ''))):
            return {'判': '拒', '答': None, '因': f"【規則守門】東西放進容器後剩下的（{r['答']}）比原有的（{出[1]}）多", '表': r.get('表') or '', '類': '規則守門', '來源': r.get('來源')}
    漏 = bool(re.search('(?m)^名 \\S+ = (?:each|every)\\b', str(r.get('表') or '')))
    if r.get('判') == '答' and (漏 or '= 那裡 ; 位置' in str(r.get('表') or '')):
        q_e, 規份 = 每份句.正規(q)
        r4 = 每份句答的要用到每個數(q_e, 讀題(q_e)) if 規份 else {}
        if r4.get('判') == '答' and str(r4.get('答')) != str(r.get('答')):
            if 漏 or ('= 那裡 ; 位置' not in str(r4.get('表') or '') and 'There are' not in q_e):
                return dict(r4, 來源=f"每份句（{'＋'.join(規份)}）＋{r4.get('來源') or ''}", 因=f"（原讀丟了主人：{r.get('答')}）｜{r4.get('因') or ''}")
            return {'判': '拒', '答': None, '因': f"【規則守門】每份句兩種讀法不同（{r.get('答')}／{r4.get('答')}）", '表': r.get('表') or '', '類': '規則守門', '來源': r.get('來源')}
    if r.get('判') == '答' or 換題面也沒用的拒(r) or os.environ.get('指揮前置_拒答回退', '1') == '0':
        return r
    import 句法解壓
    import 可略句
    q_d, 規 = 句法解壓.攤平(q)
    if 規:
        q_d = 只換改到的句(q, lambda _q: q_d)
        r2 = 出口檢查.重讀答的要用到每個數(q_d, 讀題(q_d))
        if r2.get('判') == '答':
            return dict(r2, 來源=f"句法解壓（{'＋'.join(規)}）＋{r2.get('來源') or ''}", 因=f"（原題拒：{(r.get('因') or '')[:60]}）句法解壓後答｜{r2.get('因') or ''}")
        if 換題面也沒用的拒(r2):
            return r
    q_e, 規份 = 每份句.正規(q)
    if 規份:
        r4 = 每份句答的要用到每個數(q_e, 讀題(q_e))
        if r4.get('判') == '答':
            return dict(r4, 來源=f"每份句（{'＋'.join(規份)}）＋{r4.get('來源') or ''}", 因=f"（原題拒：{(r.get('因') or '')[:60]}）每份句換說法後答｜{r4.get('因') or ''}")
    for 底 in [q_d, q] if 規 else [q]:
        q_c, 略句 = 可略句.略(底)
        if not 略句:
            continue
        if 題文正規_擴充.補集問不可略(底, 略句):
            continue
        r3 = 出口檢查.重讀答的要用到每個數(q_c, 讀題(q_c))
        if r3.get('判') == '答':
            路 = '句法解壓＋可略句' if 底 is not q else '可略句'
            return dict(r3, 來源=f"{路}＋{r3.get('來源') or ''}", 因=f"（原題拒）{路}，略：{' / '.join((s[:50] for s in 略句))}｜{r3.get('因') or ''}")
    return r

def 每份句答的要用到每個數(q: str, r: dict) -> dict:
    import 每份句
    r2 = 出口檢查.重讀答的要用到每個數(q, dict(r, 表=每份句.乘積註(q, r.get('表') or '')))
    return r if r2.get('判') == '答' else r2
