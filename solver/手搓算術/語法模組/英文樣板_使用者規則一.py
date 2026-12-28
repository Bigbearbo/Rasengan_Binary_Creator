# -*- coding: utf-8 -*-
import json
from 英文階梯.詞碼 import 讀表 as _讀詞碼
import math
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_源 = {'誰': '使用者', '時間': '12-04 01:05', '實作': '使用者規則線第一任'}

def _四開():
    return os.environ.get('使用者規則四') != '0'

def _四七開():
    return os.environ.get('英文讀解_四七無') != '1' and os.environ.get('規則一四七') != '0'

def _四八開():
    return os.environ.get('英文讀解_四八無') != '1'

def 全關():
    return '--不要使用者規則一樣板' in sys.argv or os.environ.get('使用者規則一') == '0'
_碼快 = {}

def 碼表():
    if '表' not in _碼快:
        out = []
        d = _讀詞碼(os.path.join(HERE, '英文階梯', '高層詞碼.json')).get('算術詞', {})
        try:
            from 分層 import 概念庫 as K
        except Exception:
            K = None
        for k, 項 in d.items():
            if k.startswith('_'):
                continue
            c = int(k)
            說們 = [(s, '碼表') for s in 項.get('說法', [])]
            for 概 in (項.get('概念說法') or '').split('／'):
                if 概 and K is not None and (概 in K.庫):
                    for s in K.庫[概].get('說法', {}).get('en', []):
                        if '_' not in s and len(s) > 2:
                            說們.append((re.escape(s), '概念說法:' + 概))
            見 = set()
            for s, 處 in 說們:
                if s in 見:
                    continue
                見.add(s)
                out.append((re.compile("(?<![\\w'])" + s + "(?![\\w'])"), c, 項.get('名', k), 處, len(s)))
        out.sort(key=lambda x: -x[4])
        _碼快['表'] = [x[:4] for x in out]
    return _碼快['表']

def 抽碼(句):
    s = (句 or '').lower().replace('’', "'")
    佔 = [False] * (len(s) + 1)
    out = []
    for p, c, 名, 處 in 碼表():
        for m in p.finditer(s):
            a, b = m.span()
            if a == b or any(佔[a:b]):
                continue
            for i in range(a, b):
                佔[i] = True
            out.append({'碼': c, '名': 名, '說法': m.group(0), '起': a, '迄': b, '來處': 處})
    out.sort(key=lambda x: x['起'])
    return out

def 碼集(q):
    k = ('集', q)
    if k not in _碼快:
        if len(_碼快) > 2048:
            t = _碼快.get('表')
            _碼快.clear()
            if t is not None:
                _碼快['表'] = t
        _碼快[k] = {x['碼'] for x in 抽碼(q)}
    return _碼快[k]
_名 = '(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?)'
_N = '(\\d[\\d,]*(?:\\.\\d+)?)'
_錢 = '\\$?(\\d[\\d,]*(?:\\.\\d+)?)(?: dollars)?'
_天 = '(?:(?:on|during|in) (?:the )?(?:[A-Z][a-z]+day|weekend|(?:first|second|third|fourth|fifth|last|next) (?:day|week)|morning|afternoon|evening|night|day \\d+|week \\d+))'

def _值(s):
    try:
        return Fraction(s.replace(',', '').lstrip('$'))
    except Exception:
        return None
_分詞 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), '1 third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), '1 quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), '1 half': Fraction(1, 2), '1 fourth': Fraction(1, 4), 'two thirds': Fraction(2, 3), '2 thirds': Fraction(2, 3), 'three quarters': Fraction(3, 4), '3 quarters': Fraction(3, 4), 'all': Fraction(1)}
_分RX = '(half|a half|one half|1 half|a third|one third|1 third|a quarter|one quarter|1 quarter|a fourth|1 fourth|two thirds|2 thirds|three quarters|3 quarters|all|\\d+(?:\\.\\d+)?%|\\d+/\\d+)'

def _分(s):
    s = s.lower()
    if s in _分詞:
        return _分詞[s]
    if s.endswith('%'):
        return Fraction(s[:-1]) / 100
    if '/' in s:
        a, b = s.split('/')
        return Fraction(int(a), int(b)) if int(b) else None
    return None
import 拆解前處理 as _拆層
import 規則語言 as _規
import 數詞 as _數詞表
import 題文正規
_正 = _拆層.正
_拆 = _拆層.題拆

def _單(w):
    w = w.lower().strip()
    try:
        from 常識 import 集合 as J
        r = J.正(w)
        if r:
            return r
    except Exception:
        pass
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _同(a, b):
    if not a or not b:
        return False
    x, y = (a.lower().split(), b.lower().split())
    return len(x) == len(y) and x[:-1] == y[:-1] and (_單(x[-1]) == _單(y[-1]))

def _數字(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else str(float(v)) if (v * 10000).denominator == 1 else None

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{_數字(v) or v}']}
_代 = '(?:he|she|they|He|She|They)'

def _背景(c, 另=None):
    if re.search('(?<![a-z])' + _規.編譯('量·含量') + '(?![a-z])', c, re.I):
        return False
    return not (另 and re.search(另, c, re.I))

def 花錢平均(q):
    p = _拆(q)
    if not p or len(p[0]) != 2:
        return None
    句, 問 = p
    m1 = re.fullmatch(f'({_名}) (?:had|has|was given|got|received|saved|brought) {_錢} to spend on {_N} ([a-z][a-z \\-]*?)\\.', 句[0])
    if not m1:
        return None
    S, X, N, 物 = (m1.group(1), _值(m1.group(2)), _值(m1.group(3)), m1.group(4))
    m2 = re.fullmatch(f'After (?:buying|purchasing|getting|paying for) (?:them|all of them|all|the ([a-z \\-]+?)|all the ([a-z \\-]+?)|the \\d+ ([a-z \\-]+?)),? (?:{_代}|{re.escape(S)}) (?:had|has|was left with|had left|still had|still has) {_錢}(?: left| remaining| left over)?\\.', 句[1])
    if not m2:
        return None
    物2 = m2.group(1) or m2.group(2) or m2.group(3)
    if 物2 and (not _同(物2, 物)):
        return None
    Y = _值(m2.group(4))
    if not N or Y > X:
        return None
    花 = X - Y
    步 = [f'短句：預算({S}, {_數字(X)}, 用途＝{_數字(N)} {物})', f'短句：買({S}, {_數字(N)} {物})；之後剩 {_數字(Y)}', f'短句：花掉＝{_數字(X)}−{_數字(Y)}＝{_數字(花)}']
    mq = re.fullmatch('(?i:on average, )?how much did each ([a-z \\-]+?) cost(?: on average)?\\?', 問, re.I) or re.fullmatch('what was the average (?:cost|price) of (?:each|a|one|the) ([a-z \\-]+?)\\?', 問, re.I)
    if mq:
        if not _同(mq.group(1), 物):
            return None
        return _ok(花 / N, 步 + [f'所求：平均每件＝花掉÷{_數字(N)}＝{_數字(花 / N) or 花 / N}'])
    mq = re.fullmatch(f'how much (?:money )?did (?:{_代}|{re.escape(S)}) spend(?: on (?:the|all the|his|her|their) ([a-z \\-]+?))?(?: in total| altogether)?\\?', 問, re.I)
    if mq:
        if mq.group(1) and (not _同(mq.group(1), 物)):
            return None
        return _ok(花, 步 + ['所求：花掉'])
    return None
_完蛋 = '(?:falls?|fell|drops?|dropped) (?:on|to|onto) the (?:ground|floor)|gets? torn|got torn|is torn|was torn|spills?(?: out)?|spilled(?: out)?|spilt|breaks|broke|cracks|cracked|gets? (?:broken|cracked)|got (?:broken|cracked)|leaks|leaked|is lost|was lost|gets? lost|got lost|goes bad|went bad|goes missing|went missing|is ruined|was ruined|rots?|rotted|spoils?|spoiled'
_丟光 = '(?:is lost|was lost|gets? lost|got lost|goes missing|went missing|(?:falls?|fell) (?:in|into) the (?:river|lake|sea|ocean))'

def 完蛋均分(q):
    p = _拆(q)
    if not p or len(p[0]) < 3:
        return None
    句, 問 = p
    m0 = re.fullmatch(f'({_名}) (?:has|had|bought|buys|got|gets) {_N} (?:([a-z]+) of )?([a-z][a-z \\-]*?)\\.', 句[0])
    if not m0:
        return None
    S, 總, U, X = (m0.group(1), _值(m0.group(2)), m0.group(3), m0.group(4))
    指 = f'(?:them|it|the {re.escape(X)}|the {re.escape(U or X)})'
    m1 = re.fullmatch(f'(?:{_代}|{re.escape(S)}) (?:then )?(?:(?:divides|divided|splits|split) {指} (equally |evenly )?into {_N} ([a-z]+)( equally| evenly)?|(?:puts|put|packs|packed) {指} (equally |evenly )into {_N} ([a-z]+)|(?:puts|put|packs|packed) {指} into {_N} ([a-z]+) (equally|evenly))\\.', 句[1])
    if not m1:
        return None
    K = _值(m1.group(2) or m1.group(6) or m1.group(8))
    C = m1.group(3) or m1.group(7) or m1.group(9)
    if not K:
        return None
    每 = 總 / K
    步 = [f"短句：有({S}, {X}, {_數字(總)} {U or ''})".replace(' )', ')'), f'短句：均分 → {_數字(K)} 個 {C}；每個 {C}＝{_數字(總)}÷{_數字(K)}＝{_數字(每) or 每}']
    損 = Fraction(0)
    Cx = f'{re.escape(C)}|{re.escape(_單(C))}'
    物x = f'(?:the {re.escape(X)}|the {re.escape(U or X)}(?: of {re.escape(X)})?|its contents|the contents|what was inside|it)'
    for s in 句[2:]:
        s = re.sub('^(?:Then|After that|Later|Unfortunately|But),? ', '', s)
        m = re.fullmatch(f'(?:One|1) of the (?:{Cx}) (?:{_完蛋}) and {_分RX} of {物x}(?: in it| inside)? (?:{_完蛋})\\.', s, re.I) or re.fullmatch(f'{_分RX} of {物x} in (?:one|1) of the (?:{Cx}) (?:{_完蛋})\\.', s, re.I)
        if m:
            f = _分(m.group(1))
            if f is None or f > 1:
                return None
            損 += 每 * f
            步.append(f'短句：完蛋(1 個 {C} 的 {m.group(1)}) → 損失＝{_數字(每) or 每}×{f}＝{_數字(每 * f) or 每 * f}')
            continue
        m = re.fullmatch(f'(?:(One|1)|(\\d+)) of the (?:{Cx}) (?:{_丟光})\\.', s, re.I)
        if m:
            n = 1 if m.group(1) else int(m.group(2))
            損 += 每 * n
            步.append(f'短句：完蛋({n} 個 {C} 整個不見) → 損失＝{_數字(每 * n) or 每 * n}')
            continue
        return None
    if 損 == 0:
        return None
    名詞 = f'(?:{re.escape(U)} of {re.escape(X)}|{re.escape(U)}|{re.escape(X)})' if U else f'(?:{re.escape(X)})'
    mq = re.fullmatch(f'how (?:many|much) {名詞} (?:remain|remains|are left|is left|are remaining|is remaining|does (?:{_代}|{re.escape(S)}) have (?:left|now)|are still good|is still good)(?: in (?:the|all the|all) (?:{Cx}))?(?: in all| in total| now)?\\?', 問, re.I)
    if not mq and _四開():
        if re.fullmatch(f'how (?:many|much) {名詞} (?:fell(?: to the (?:ground|floor))?|spilled|spilt|(?:was|were|got) (?:lost|wasted|spilled)|did (?:{_代}|{re.escape(S)}) lose)\\?', 問, re.I):
            return _ok(損, 步 + [f'所求：完蛋掉的＝{_數字(損) or 損}']) if (損 * 100).denominator == 1 else None
        if re.fullmatch(f'how (?:many|much) {名詞} (?:are|were|was|is|did (?:{_代}|{re.escape(S)}) put) in each (?:{Cx})(?: at first)?\\?', 問, re.I):
            return _ok(每, 步 + [f'所求：每個 {C}＝{_數字(每) or 每}']) if (每 * 100).denominator == 1 else None
    if not mq:
        return None
    v = 總 - 損
    if v < 0:
        return None
    return _ok(v, 步 + [f'所求：剩＝{_數字(總)}−{_數字(損) or 損}'])
_做 = '(?:does|did|do|completes|completed|performs|performed)'

def _A31():
    import 英文樣板_A1三十一 as A31
    return A31

def 活動累加(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    帳 = {}
    步, 關, 原名 = ([], [], {})
    for s in 句:
        s0 = re.sub(f'^{_天},? ', '', s, flags=re.I)
        m = re.fullmatch(f'({_名}) {_做} (.+)\\.', s0)
        if not m:
            return None
        S, 體 = (m.group(1), m.group(2))
        if re.search('\\b(?:times as many|as many|more|fewer|less|than|twice|half as)\\b', 體):
            if not re.fullmatch(f'(?:\\d+(?:\\.\\d+)? times|twice|half) as many ([a-z][a-z \\-]*?) as ({_名})(?: did| does)?|\\d+ (?:more|fewer|less) ([a-z][a-z \\-]*?) than ({_名})(?: did| does)?', 體):
                return None
            關.append(s0)
            continue
        塊 = re.split(',? and |, ', 體)
        活 = None
        for i, b in enumerate(塊):
            mb = re.fullmatch(f'{_N}(?: ([a-z][a-z \\-]*?))?(?: ({_天}))?', b)
            if not mb or (mb.group(3) is None and len(塊) > 1):
                return None
            a = mb.group(2)
            if i == 0:
                if not a:
                    return None
                活 = a
            elif a and (not _同(a, 活)):
                return None
            n = _值(mb.group(1))
            鍵 = (S, _物鍵(活))
            帳[鍵] = 帳.get(鍵, 0) + n
            原名[鍵[1]] = 活
            步.append(f"短句：do({S}, {活}) 次數 {_數字(n)} 時間 {mb.group(3) or '—'}")
    if not 帳:
        return None
    for (S, 活), v in 帳.items():
        步.append(f'短句：{S} 的 {活} 跨天累加＝{_數字(v)}')
    mq = re.fullmatch(f'how many ([a-z][a-z \\-]*?) (?:did|does|do|will) ({_名}) (?:do|complete|perform)(?: in total| altogether| in all)?(?: (?:over|during|in|for) (?:the|these|those|all) (?:\\d+ )?(?:days|week|four days))?\\?', 問, re.I)
    if not mq:
        return None
    問活 = _物鍵(mq.group(1))
    if not any((a == 問活 for _, a in 帳)):
        return None
    問人 = mq.group(2)
    if not 關:
        v = 帳.get((問人, 問活))
        if v is None:
            return None
        return _ok(v, 步 + [f'所求：{問人} 的 {問活}＝{_數字(v)}'])
    if any((a != 問活 for _, a in 帳)):
        return None
    名 = 原名[問活].replace('-', '')
    改 = [f'{S} does {_數字(v)} {名}.' for (S, 活), v in 帳.items()]
    關 = [re.sub(f'^({_名}) {_做} ', '\\1 does ', x).replace(原名[問活], 名) for x in 關]
    文 = ' '.join(改 + 關 + [f'How many {名} did {問人} do?'])
    try:
        r = _A31().關係量(文)
    except Exception:
        r = None
    if not r or r.get('status') != 'ok':
        return None
    return _ok(r['value'], 步 + [f'改寫交 A1三十一.關係量：{文}'] + [x for x in r.get('過程', []) if not x.startswith('答：')])
_造 = '(?:makes|made|bakes|baked|builds|built|creates|created|knits|knitted|sews|sewed|crafts|crafted)'

def _物鍵(x):
    w = x.lower().split()
    return ' '.join(w[:-1] + [_單(w[-1])])

def _集合():
    from 常識 import 集合 as J
    return J

def _屬於(物, 類):
    a, b = (_單(物.split()[-1]), _單(類.split()[-1]))
    if a == b or 類.lower() in ('them', 'these', 'those', 'all of them', 'everything', 'all of these'):
        return True
    try:
        r = _集合().屬於(a, b)
    except Exception:
        return False
    return bool(r) and r.get('種') == '答' and (r.get('值') == 1)

def 製造用量(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    數們, 率們, 步 = ({}, {}, [])
    人 = None
    for s in 句:
        s0 = re.sub(f'^(?:Then|After that|Later|Also),? |^{_天},? ', '', s, flags=re.I)
        m = re.fullmatch(f'({_名}|She|He|They) (?:also )?{_造} (.+)\\.', s0)
        if m:
            if m.group(1) not in ('She', 'He', 'They'):
                if 人 and m.group(1) != 人:
                    return None
                人 = m.group(1)
            前 = None
            for b in re.split(',? and |, ', m.group(2)):
                mb = re.fullmatch(f'{_N}(?: ([a-z][a-z \\-]*?))?(?: {_天})?', b)
                if not mb:
                    return None
                物 = mb.group(2) or 前
                if not 物:
                    return None
                前 = 物
                k = _物鍵(物)
                數們[k] = 數們.get(k, 0) + _值(mb.group(1))
                步.append(f'短句：make({人 or m.group(1)}, {k}) 數 {mb.group(1)}')
            continue
        m = re.fullmatch(f'{_N} ([a-z][a-z \\-]*?) (?:are|is) (?:needed|required|used) to make (?:one|a|an|each|1) ([a-z][a-z \\-]*?)\\.', s0, re.I) or re.fullmatch(f'It takes {_N} ([a-z][a-z \\-]*?) to make (?:one|a|an|each|1) ([a-z][a-z \\-]*?)\\.', s0)
        if m:
            料, 成 = (_物鍵(m.group(2)), _物鍵(m.group(3)))
            if 成 in 率們:
                return None
            率們[成] = (料, _值(m.group(1)))
            步.append(f'短句：每件用量({成}) ＝ {m.group(1)} {料}')
            continue
        m = re.fullmatch(f'(?:One|A|An|Each) ([a-z][a-z \\-]*?) (?:needs|requires|uses|takes) {_N} ([a-z][a-z \\-]*?)\\.', s0)
        if m:
            成, 料 = (_物鍵(m.group(1)), _物鍵(m.group(3)))
            if 成 in 率們:
                return None
            率們[成] = (料, _值(m.group(2)))
            步.append(f'短句：每件用量({成}) ＝ {m.group(2)} {料}')
            continue
        return None
    if not 數們 or not 率們:
        return None
    mq = re.fullmatch(f'how many ([a-z][a-z \\-]*?) (?:does|did|will|do) (?:{_名}|she|he|they) (?:use|need|have to use)(?: in total| altogether| in all)? to make (?:all (?:of )?)?(them|these|those|everything|(?:(?:her|his|their|the|these|those|all) )?[a-z][a-z \\-]*?)(?: in total| altogether| in all)?\\?', 問, re.I) or (re.fullmatch(f'how many ([a-z][a-z \\-]*?) (?:does|did|will|do) (?:{_名}|she|he|they) (?:use|need) (?:for|on) ((?:(?:her|his|their|the|these|those|all) )?[a-z][a-z \\-]*?)(?: in total| altogether| in all)?\\?', 問, re.I) if _四開() else None)
    if not mq:
        return None
    問料 = _物鍵(mq.group(1))
    類 = mq.group(2) if mq.group(2).lower() in ('them', 'these', 'those', 'everything') else re.sub('^(?:her|his|their|the|these|those|all) ', '', mq.group(2))
    涵 = [k for k in 數們 if _屬於(k, 類)]
    if not 涵:
        return None
    tot = Fraction(0)
    for k in 涵:
        if k not in 率們 or 率們[k][0] != 問料:
            return None
        tot += 數們[k] * 率們[k][1]
        步.append(f'短句：{k} 屬於 {類}：{_數字(數們[k])}×{_數字(率們[k][1])}')
    return _ok(tot, 步 + [f'所求：Σ 成品數×每件用量（{類}）＝{_數字(tot)}'])
_長單位 = {'foot': ('foot', 1), 'feet': ('foot', 1), 'inch': ('foot', Fraction(1, 12)), 'inches': ('foot', Fraction(1, 12)), 'meter': ('m', 1), 'meters': ('m', 1), 'centimeter': ('m', Fraction(1, 100)), 'centimeters': ('m', Fraction(1, 100)), 'cm': ('m', Fraction(1, 100))}
_長RX = '(?:feet|foot|inches|inch|meters?|centimeters?|cm)'
_小數詞 = {w: i + 1 for i, w in enumerate('one two three four five six seven eight nine ten eleven twelve'.split())}

def _高正(s):
    s = re.sub('\\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) (?=(?:foot|feet|inch|inches|meters?|centimeters?)\\b)', lambda m: str(_小數詞[m.group(1)]) + ' ', s, flags=re.I)
    s = re.sub('\\bhalf an? (foot|inch|meter)\\b', '0.5 \\1', s)
    s = re.sub('\\b[Aa]n? (foot|inch|meter|centimeter)\\b', '1 \\1', s)

    def 併(m):
        v = Fraction(m.group(1)) + Fraction(m.group(2)) / 12
        return f'{_數字(v) or m.group(0)} feet'
    return re.sub('\\b(\\d+(?:\\.\\d+)?) (?:feet|foot),? (?:and )?(\\d+(?:\\.\\d+)?) (?:inches|inch)\\b', 併, s)

def 高度鏈(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    問 = _高正(問)
    mq = re.fullmatch(f"(?:If (.+?), )?(?:[Hh]ow tall is ({_名})|[Ww]hat is ({_名})'s height)(?:,? in ({_長RX}))?\\?", 問)
    if not mq:
        return None
    條, 問人, 問單 = (mq.group(1), mq.group(2) or mq.group(3), mq.group(4))
    原 = [_高正(s) for s in 句] + ([_高正(條) + '.'] if 條 else [])
    改, 前人, 步 = ([], None, [])
    單系 = set()
    for s in 原:
        if not re.search('\\d', s):
            if re.search('\\b(?:than|as)\\b', s):
                return None
            m = re.match(f'({_名}) is\\b', s)
            if m:
                前人 = m.group(1)
            continue
        s = re.sub('^(?:He|She) is\\b', lambda m: f'{前人} is' if 前人 else m.group(0), s)
        if s.startswith(('He ', 'She ')):
            return None
        段 = re.split(', who is ', s.rstrip('.'))
        m0 = re.match(f'({_名}) is ', 段[0])
        if not m0:
            return None
        主 = m0.group(1)
        for i, x in enumerate(段):
            if i > 0:
                mp = re.search(f'than ({_名})$', 段[i - 1])
                if not mp:
                    return None
                x = f'{mp.group(1)} is {x}'
            mx = re.fullmatch(f'({_名}) is (\\d+(?:\\.\\d+)?) ({_長RX}) (taller|shorter) than ({_名})', x) or re.fullmatch(f'({_名}) is (\\d+(?:\\.\\d+)?) ({_長RX}) tall', x)
            if not mx:
                return None
            單系.add(_長單位[mx.group(3)][0])
            改.append(x + '.')
        前人 = 主
    if len(單系) != 1 or not 改:
        return None
    系 = 單系.pop()
    if 問單 and _長單位[問單][0] != 系:
        return None
    基 = 'foot' if 系 == 'foot' else 'm'
    if 問單:
        基 = 問單

    def 換(m):
        v = Fraction(m.group(1)) * _長單位[m.group(2)][1] / _長單位[基][1]
        t = _數字(v)
        if t is None:
            raise ValueError
        return f"{t} {('feet' if 基 in ('foot', 'feet') else 'inches' if 基.startswith('inch') else 基)}"
    try:
        改 = [re.sub(f'(\\d+(?:\\.\\d+)?) ({_長RX})\\b', 換, x) for x in 改]
    except ValueError:
        return None
    文 = ' '.join(改 + [f'How tall is {問人}?'])
    步.append(f"短句：比較鏈拆開＋高度換成 {基}：{' '.join(改)}")
    try:
        r = _A31().關係量(文)
    except Exception:
        r = None
    if not r or r.get('status') != 'ok':
        return None
    return _ok(r['value'], 步 + [f'改寫交 A1三十一.關係量：{文}'] + [x for x in r.get('過程', []) if not x.startswith('答：')])
_放 = '(?:puts|put|deposits|deposited|places|placed|invests|invested|pours|poured)'
_取 = '(?:takes|took|withdraws|withdrew|removes|removed)'
_冠 = '(?:a|an|the|his|her|their|its|one)'

def 放入帳(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    帳, 步 = ({}, [])
    目 = None
    期數 = 1
    好們 = []
    for s in 句:
        s0 = re.sub('^(?:The next year|The following year|In the second year|After that|Then|Later|A year later|After a year),? ', '', s)
        m = re.fullmatch(f'(?:{_名}|He|She|They|(?:[Tt]he|A|An) [a-z]+(?: [a-z]+)?) (?:then |also )?{_放} (?:another |an additional )?(?:\\$(\\d[\\d,]*(?:\\.\\d+)?)|(\\d[\\d,]*(?:\\.\\d+)?) ([a-z]+(?: of [a-z]+)?))(?: more)? (?:in|into|inside) {_冠} ([a-z]+(?: [a-z]+)?)(?: for (?:(\\d+) years?|a year|one year))?\\.', s0)
        if m:
            t = m.group(4).lower()
            if t.endswith(' account') or t in ('account', 'bank', 'savings', 'savings account'):
                t = 'account'
            if 目 and t != 目 and (not t in ('it',)):
                return None
            目 = t
            if m.group(5) and int(m.group(5)) > 1:
                期數 = int(m.group(5))
            v = _值(m.group(1) or m.group(2))
            帳[t] = 帳.get(t, 0) + v
            步.append(f'短句：放入({t}, {_數字(v)}) → {t}＝{_數字(帳[t]) or 帳[t]}')
            continue
        m = re.fullmatch(f'(?:It|[Tt]he (?:remaining\\s|rest of the\\s)?(?:money|account|savings(?: account)?|investment|balance)|[Tt]he remaining) (?:then |also )?(?:earns|earned|gains|gained|makes|made) (\\d+(?:\\.\\d+)?)% (?:in )?interest(?: (?:per year|a year|annually|that year|in the first year|for the year|this year|the first year))?\\.', s0)
        if m:
            if not 目 or 期數 != 1:
                return None
            p_ = Fraction(m.group(1)) / 100
            好 = 帳[目] * p_
            帳[目] += 好
            好們.append(好)
            步.append(f'短句：定期好處({目}, {m.group(1)}%) → 好處＝{_數字(帳[目] - 好) or 帳[目] - 好}×{m.group(1)}%＝{_數字(好) or 好}；{目}＝{_數字(帳[目]) or 帳[目]}')
            continue
        m = re.fullmatch(f'(?:{_名}|He|She|They) (?:then )?(?:{_取} out|withdraws|withdrew) (?:(half|a third|a quarter|\\d+(?:\\.\\d+)?%|\\d+/\\d+) (?:of )?(?:the money|it|the balance|the savings|his money|her money)|\\$(\\d[\\d,]*(?:\\.\\d+)?))(?: (?:from|of) (?:the|his|her|their) [a-z]+(?: account)?)?(?: to [a-z][A-Za-z ,\\-]*)?\\.', s0)
        if m:
            if not 目:
                return None
            if m.group(1):
                f = _分(m.group(1))
                if f is None or f > 1:
                    return None
                帳[目] = 帳[目] * (1 - f)
                步.append(f'短句：取出({目}, {m.group(1)}) → {目}×(1−{f})＝{_數字(帳[目]) or 帳[目]}')
            else:
                帳[目] -= _值(m.group(2))
                步.append(f'短句：取出({目}, {m.group(2)}) → {目}＝{_數字(帳[目]) or 帳[目]}')
            continue
        m = re.fullmatch(f'(?:The|A|An) ([a-z]+) (?:has|had|contains|contained|holds|held) {_N} ([a-z]+(?: of [a-z]+)?)\\.', s0) or re.fullmatch(f'There (?:is|are|was|were) {_N} ([a-z]+(?: of [a-z]+)?) in the ([a-z]+)\\.', s0)
        if m:
            if s0.startswith('There'):
                t, v = (m.group(3).lower(), _值(m.group(1)))
            else:
                t, v = (m.group(1).lower(), _值(m.group(2)))
            if 目 and t != 目:
                return None
            目 = t
            帳[t] = 帳.get(t, 0) + v
            步.append(f'短句：起點 {t}＝{_數字(v)}')
            continue
        return None
    if not 目 or not any((x.startswith('短句：放入') for x in 步)):
        return None
    mq = re.fullmatch(f'How much (?:money )?(?:is|was|will be|will there be) (?:now |there )?in (?:the|his|her|their) ([a-z]+(?: [a-z]+)?)(?: now| at the end| in the end)?\\?', 問) or re.fullmatch(f'How much (?:money )?(?:is|was) (?:now )?(?:left )?in (?:the|his|her|their) ([a-z]+(?: [a-z]+)?) now\\?', 問) or re.fullmatch(f'How much (?:money )?(?:does|did|will) (?:{_名}|he|she|they) have (?:left )?in (?:the|his|her|their) ([a-z]+(?: [a-z]+)?)(?: now)?\\?', 問) or re.fullmatch(f'How many [a-z]+(?: of [a-z]+)? are (?:now |there )?in the ([a-z]+)(?: now)?\\?', 問)
    if not mq:
        if _四開() and 好們 and re.fullmatch(f'How much (?:money in )?interest (?:does|did|will|would) (?:{_名}|he|she|they|it|the [a-z ]+) (?:earn|get|receive|make)(?: in total| altogether| in all)?\\?|How much interest (?:is|was) earned\\?', 問):
            v = sum(好們)
            return _ok(v, 步 + [f'所求：利息＝Σ 每期好處＝{_數字(v) or v}']) if (v * 100).denominator == 1 else None
        return None
    t = re.sub(' (?:now|left)$', '', mq.group(1).lower())
    if t.endswith(' account') or t in ('account', 'bank', 'savings', 'savings account'):
        t = 'account'
    if t != 目:
        return None
    v = 帳[目]
    if v < 0:
        return None
    return _ok(v, 步 + [f'所求：{目} 現在＝{_數字(v) or v}'])
_倍快 = {}

def _倍表():
    if not _倍快:
        d = _讀詞碼(os.path.join(HERE, '英文階梯', '高層詞碼.json')).get('算術詞', {}).get('411', {})
        _倍快['根'] = sorted(d.get('詞根', {}).items(), key=lambda x: -len(x[0]))
        _倍快['首'] = sorted(d.get('詞首', {}).items(), key=lambda x: -len(x[0]))
    return _倍快

def 倍數詞(w):
    w = (w or '').lower()
    t = _倍表()
    for r, k in t['根']:
        if w.startswith(r):
            return Fraction(k)
    m = re.fullmatch('(\\d+|[a-z]+)-?fold', w)
    if m:
        v = _值(m.group(1)) if m.group(1).isdigit() else _小數詞.get(m.group(1))
        return Fraction(v) if v else None
    if re.search('(?:uple|uplicate|uplet|ple)(?:d|s|ing)?$', w):
        for r, k in t['首']:
            if w.startswith(r):
                return Fraction(k)
    return None
_用掉 = '(?:uses|used|eats|ate|gives|gave|sells|sold|loses|lost|donates|donated|spends|spent|throws away|threw away|breaks|broke|drinks|drank)'
_得到 = '(?:buys|bought|gets|got|finds|found|receives|received|picks|picked|collects|collected)'
_剩餘 = "(?:what is left|what was left|what remains|what remained|what is remaining|what's left|the rest|the remainder|the remaining)"

def 剩餘分給(q):
    p = _拆(q)
    if not p or len(p[0]) < 2:
        return None
    句, 問 = p
    m0 = re.fullmatch(f'({_名}) (?:buys|bought|has|had|gets|got|picks|picked|collects|collected|bakes|baked|makes|made|receives|received) (?:an? (?:box|bag|pack|packet|carton|jar|crate|basket|case|bundle) of )?{_N} ([a-z][a-z \\-]*?)\\.', 句[0])
    if not m0:
        return None
    S, 帳, X = (m0.group(1), _值(m0.group(2)), m0.group(3))
    步 = [f'短句：有({S}, {X}, {_數字(帳)})']
    有剩餘 = False
    for s in 句[1:]:
        for c in re.split(',? and then |, then |,? and (?=(?:he|she|they|then) )', re.sub('^(?:Then|After that|Later),? ', '', s.rstrip('.'))):
            mc = re.fullmatch(f'(?:(?:{_代}|{re.escape(S)}) )?(?:then )?(?:({_用掉})|({_得到}))(?: another)? (.+?)(?: (?:to|with|for) (?:an? |the |his |her |their )?[A-Za-z][a-z \\-]*)?', c)
            if not mc:
                return None
            受 = mc.group(3)
            mf = re.fullmatch(f'{_分RX} of {_剩餘}(?: {re.escape(X)}| of them| ones)?', 受)
            if mf and mc.group(1):
                f = _分(mf.group(1))
                if f is None or f > 1:
                    return None
                v = 帳 * f
                步.append(f'短句：{mc.group(1)}({mf.group(1)} of 剩餘) → 剩餘＝當下 {_數字(帳) or 帳}；−{_數字(v) or v}')
                帳 -= v
                有剩餘 = True
                continue
            mn = re.fullmatch(f'{_N}(?: more)?(?: of them| of the {re.escape(X)}| {re.escape(X)}| {re.escape(_單(X))})?', 受)
            if not mn:
                return None
            v = _值(mn.group(1))
            帳 = 帳 - v if mc.group(1) else 帳 + v
            步.append(f'短句：{mc.group(1) or mc.group(2)}({_數字(v)}) → {_數字(帳) or 帳}')
    if not 有剩餘 or 帳 < 0:
        return None
    mq = re.fullmatch(f'How many(?: {re.escape(X)}| {re.escape(_單(X))})? (?:does|did|will) (?:{_代}|{re.escape(S)}) have (?:left|now|remaining)\\?', 問) or re.fullmatch(f'How many(?: {re.escape(X)})? (?:are|were) (?:left|remaining)\\?', 問)
    if not mq or 帳.denominator != 1:
        return None
    return _ok(帳, 步 + [f'所求：剩＝{_數字(帳)}'])
_付 = '(?:gave|gives|paid|pays|handed|hands|used|uses)'

def _付額(s):
    m = re.search(f'{_付}(?: the (?:cashier|clerk|seller|shopkeeper))?(?: (?:with|using))? (?:an? |one )?(?:\\$(\\d[\\d,]*)(?: bill)?|(\\d[\\d,]*)(?:-| )dollar bill|(\\d[\\d,]*) dollars)', s)
    return _值(m.group(1) or m.group(2) or m.group(3)) if m else None

def 找零(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    mq = re.fullmatch(f'How much change (?:did|does|will|would|should) (?:{_名}|{_代}|he|she|they) (?:get|receive|be given|have)(?: back)?(?: if (.+?))?\\?', 問)
    if not mq:
        return _件價問(句, 問) if _四開() else None
    花, 付, 步 = (Fraction(0), None, [])
    for s in 句:
        a = _付額(s)
        if a is not None and re.fullmatch(f'(?:{_名}|{_代}) {_付}.+\\.', s):
            付 = a
            步.append(f'短句：付款 {_數字(a)}')
            continue
        m = re.fullmatch(f'(?:{_名}|{_代}) (?:bought|buys|purchased|purchases|got|gets|ordered|orders) (.+)\\.', s)
        if not m:
            return None
        for b in re.split(',? and |, ', m.group(1)):
            mb = re.fullmatch(f'{_N} ([a-z][a-z \\-]*?) (?:at|for) {_錢} (?:each|apiece|a piece|per [a-z]+)', b)
            if not mb:
                return None
            n, pr = (_值(mb.group(1)), _值(mb.group(3)))
            花 += n * pr
            步.append(f'短句：買 {mb.group(1)} {mb.group(2)}×{_數字(pr)}')
    if mq.group(1):
        a = _付額(mq.group(1))
        if a is None:
            return None
        付 = a
        步.append(f'短句：付款 {_數字(a)}（問句條件）')
    if 付 is None or 花 == 0 or 付 < 花:
        return None
    return _ok(付 - 花, 步 + [f'短句：花費＝{_數字(花) or 花}', f'所求：找零＝付款−花費＝{_數字(付)}−{_數字(花) or 花}'])

def _件價問(句, 問):
    項, 步 = ([], [])
    for s in 句:
        if _付額(s) is not None and re.fullmatch(f'(?:{_名}|{_代}) {_付}.+\\.', s):
            步.append(f'短句：付款（背景，不問找零）：{s}')
            continue
        m = re.fullmatch(f'(?:{_名}|{_代}) (?:bought|buys|purchased|purchases|got|gets|ordered|orders) (.+)\\.', s)
        if not m or 項:
            return None
        for b in re.split(',? and |, ', m.group(1)):
            mb = re.fullmatch(f'{_N} ([a-z][a-z \\-]*?) (?:at|for) {_錢} (?:each|apiece|a piece|per [a-z]+)', b)
            if not mb:
                return None
            項.append((mb.group(2), _值(mb.group(1)) * _值(mb.group(3))))
            步.append(f'短句：買 {mb.group(1)} {mb.group(2)}×{mb.group(3)}＝{_數字(項[-1][1]) or 項[-1][1]}')
    if not 項:
        return None
    if re.fullmatch(f'How much (?:money )?(?:did|does|will|would) (?:{_名}|he|she|they) (?:spend|pay)(?: in total| altogether| in all| for everything| for all of them)?\\?', 問):
        v = sum((x[1] for x in 項))
        return _ok(v, 步 + [f'所求：花費＝Σ件×價＝{_數字(v) or v}'])
    m = re.fullmatch('How much (?:did|do|does) (?:the |all the )?([a-z][a-z \\-]*?) cost(?: in total| altogether| in all)?\\?', 問) or re.fullmatch(f'How much (?:money )?(?:did|does|will|would) (?:{_名}|he|she|they) (?:spend on|pay for) (?:the |all the )?([a-z][a-z \\-]*?)(?: in total| altogether| in all)?\\?', 問)
    if m:
        對 = [x for x in 項 if _同(x[0], m.group(1)) or _頭(x[0]) == _頭(m.group(1))]
        if len(對) != 1 or len(項) < 2:
            return None
        return _ok(對[0][1], 步 + [f'所求：{對[0][0]} 那一項小計＝{_數字(對[0][1]) or 對[0][1]}'])
    return None
_收 = '(?:collects|collected|picks|picked|gathers|gathered|catches|caught|has|had|buys|bought|grows|grew|finds|found|gets|got)'

def 百分比其餘(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    總, 類, 其餘, 步 = (Fraction(0), {}, None, [])
    人 = None
    for s in 句:
        if '%' in s or re.match('(?:The rest|The remaining|The others|All the others)\\b', s):
            for c in re.split(',? and |, ', re.sub('^(?:[Oo]f (?:these|them|those|the [a-z ]+),? )', '', s.rstrip('.'))):
                m = re.fullmatch('(\\d+(?:\\.\\d+)?)% (?:of (?:them|these|those|the [a-z ]+) )?(?:are|were|is|was) ([A-Za-z][a-z\\-]*)(?: ones)?', c)
                if m:
                    k = m.group(2).lower()
                    if k in 類:
                        return None
                    類[k] = Fraction(m.group(1)) / 100
                    continue
                m = re.fullmatch('(?:[Tt]he rest|[Tt]he remaining(?: ones| [a-z]+)?|[Tt]he others|[Aa]ll the others)(?: of (?:them|these))? (?:are|were) ([A-Za-z][a-z\\-]*)', c)
                if m and 其餘 is None:
                    其餘 = m.group(1).lower()
                    continue
                return None
            continue
        if not re.search('\\d', s):
            if 總 or re.search('\\b(?:than|times|each|per|every)\\b', s):
                return None
            continue
        m = re.fullmatch(f'(?:{_天},? )?({_名}|{_代}) (?:also )?{_收} (.+)\\.', s)
        if not m:
            return None
        if m.group(1) not in ('He', 'She', 'They'):
            if 人 and 人 != m.group(1):
                return None
            人 = m.group(1)
        for b in re.split(',? and |, ', m.group(2)):
            mb = re.fullmatch(f'{_N}(?: [a-z][a-z \\-]*?)?(?: {_天})?', b)
            if not mb:
                return None
            總 += _值(mb.group(1))
            步.append(f'短句：收集 {mb.group(1)}')
    if not 總 or not 類 or sum(類.values()) > 1:
        return None
    步.append(f'短句：總＝{_數字(總)}；' + '、'.join((f'{k} {_數字(v * 100)}%' for k, v in 類.items())) + (f'；其餘＝{其餘}' if 其餘 else ''))
    mq = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:does|did|do|will) (?:{_名}|{_代}|he|she|they) (?:collect|pick|gather|catch|have|buy|grow|find|get)(?: in total| in all)?\\?', 問, re.I) or (re.fullmatch('How many ([a-z][a-z\\-]*) (?:are|were) there\\?', 問) if _四開() else None) or re.fullmatch('How many (?:of (?:them|these|the [a-z ]+) |[a-z ]+ )?(?:are|were) ([a-z][a-z\\-]*)\\?', 問, re.I)
    if not mq:
        return None
    詞 = mq.group(1).lower().split()
    if _四開() and (not (其餘 and 其餘 in 詞)) and (not [k for k in 類 if k in 詞]) and re.search('\\b(?:in total|in all|altogether)\\?$', 問):
        return _ok(總, 步 + [f'所求：總＝{_數字(總)}']) if 總.denominator == 1 else None
    if 其餘 and 其餘 in 詞:
        v = 總 * (1 - sum(類.values()))
        步.append(f'所求：{其餘}＝總×(1−{_數字(sum(類.values()) * 100)}%)')
    else:
        中 = [k for k in 類 if k in 詞]
        if len(中) != 1:
            return None
        v = 總 * 類[中[0]]
        步.append(f'所求：{中[0]}＝總×{_數字(類[中[0]] * 100)}%')
    if v.denominator != 1:
        return None
    return _ok(v, 步)
_時首 = '^(?:(?:In |During |By )?[Tt]he (?:first|second|third|fourth|fifth|sixth|next|following|last|final) (?:year|month|week|day)|In year \\d+|On day \\d+|Then|After that|Later|Next|Afterward|Afterwards),? '
_完蛋動 = '(?:broke|breaks|destroyed|destroys|ruined|ruins|damaged|damages|knocked over|knocks over|smashed|smashes|cracked|cracks)'

def _頭(x):
    return _單(x.split()[-1]) if x and x.split() else ''

def 目標帳(q):
    p = _拆(q)
    if not p or len(p[0]) < 2:
        return None
    句, 問 = p
    帳, 目, 物, 損們, 步 = (None, None, None, [], [])
    剛損 = False
    名代 = f'(?:{_名}|{_代}|she|he|they)'
    for i, s in enumerate(句):
        s0 = re.sub(_時首, '', s).rstrip('.')
        if not re.search('\\d', s0) and (not re.search('\\b(?:twice|half|thrice|times)\\b|\\b\\w+(?:pled|pling|fold)\\b|doubled', s0)):
            if i == 0 and re.fullmatch(f'(?:{_名}(?: [A-Z][a-z]+)?) (?:created|made|built|crafted|carved|painted|bought|collected) [a-z][a-z \\-]*', s0):
                continue
            return None
        for c in re.split(',? but |, and then |, then |,? and (?=(?:she|he|they|then) )|, (?=which )', s0):
            c = re.sub('^then ', '', c)
            m = re.fullmatch(f'{名代} (?:then )?(?:created|made|built|crafted|carved|bought|creates|makes|builds) {_N} (?:new )?([a-z][a-z \\-]*?)(?: and (?:placed|put|set|places|puts|sets) them (?:on|in|into|onto) (?:her|his|their|the) ([a-z][a-z \\-]*))?', c)
            if m:
                if not m.group(3) or 帳 is not None:
                    return None
                帳, 物, 目 = (_值(m.group(1)), m.group(2), m.group(3))
                步.append(f'短句：製造({物}, {m.group(1)})＋放入({目}) → {目}＝{_數字(帳)}')
                剛損 = False
                continue
            m = re.fullmatch(f'{名代} (?:then )?(?:placed|put|set|places|puts|sets) {_N} (?:new )?([a-z][a-z \\-]*?) (?:on|in|into|onto) (?:her|his|their|the) ([a-z][a-z \\-]*)', c)
            if m:
                if 帳 is None:
                    帳, 物, 目 = (Fraction(0), m.group(2), m.group(3))
                elif _頭(m.group(3)) != _頭(目) or _頭(m.group(2)) != _頭(物):
                    return None
                帳 += _值(m.group(1))
                步.append(f'短句：放入({目}, {m.group(1)}) → {_數字(帳)}')
                剛損 = False
                continue
            if 帳 is None:
                return None
            m = re.fullmatch(f'{名代} (?:then )?([a-z]+) the (?:number|amount|count) of ([a-z][a-z \\-]*?)(?: (?:on|in) (?:her|his|their|the) ([a-z][a-z \\-]*))?', c)
            if m:
                k = 倍數詞(m.group(1))
                if not k or _頭(m.group(2)) != _頭(物) or (m.group(3) and _頭(m.group(3)) != _頭(目)):
                    return None
                帳 *= k
                步.append(f'短句：{m.group(1)}（倍數 {k}）→ {_數字(帳) or 帳}')
                剛損 = False
                continue
            m = re.fullmatch(f'{名代} (?:then )?(?:added|adds|placed|put) (?:another |an additional |(?:\\d+ )?more )?{_N} (?:new |more )?([a-z][a-z \\-]*?)(?: (?:to|on|in|into|onto) (?:her|his|their|the) ([a-z][a-z \\-]*))?', c)
            if m:
                if _頭(m.group(2)) != _頭(物) or (m.group(3) and _頭(m.group(3)) != _頭(目)):
                    return None
                帳 += _值(m.group(1))
                步.append(f'短句：放入({目}, {m.group(1)}) → {_數字(帳)}')
                剛損 = False
                continue
            m = re.fullmatch(f'{名代} (?:then )?(?:added|adds|placed|put) (twice|thrice|half|\\d+(?:\\.\\d+)? times) as many (?:new )?([a-z][a-z \\-]*?) as (?:had been|were|was|she had|he had) (?:broken|lost|destroyed|damaged|ruined|thrown away)(?: (?:the (?:year|month|week|day) before|the previous (?:year|month|week|day)|before|earlier))?(?: (?:to|on|in|into|onto) (?:her|his|their|the) ([a-z][a-z \\-]*))?', c)
            if m:
                if not 損們 or _頭(m.group(2)) != _頭(物):
                    return None
                k = {'twice': 2, 'thrice': 3, 'half': Fraction(1, 2)}.get(m.group(1)) or _值(m.group(1).split()[0])
                v = k * 損們[-1]
                帳 += v
                步.append(f'短句：放入({目}, {_數字(k)}×上一筆完蛋 {_數字(損們[-1])}＝{_數字(v) or v}) → {_數字(帳) or 帳}')
                剛損 = False
                continue
            m = re.fullmatch(f'(?:[Aa]n? |[Tt]he )?(?:[a-z]+ ){{0,3}}{_完蛋動} {_N} of (?:the |her |his |their )?([a-z][a-z \\-]*)', c) or re.fullmatch(f'{_N} of (?:the |her |his |their )?([a-z][a-z \\-]*?) (?:broke|were broken|got broken|were destroyed|were ruined|were damaged|fell over|were lost|got lost)', c)
            if m:
                if _頭(m.group(2)) != _頭(物):
                    return None
                v = _值(m.group(1))
                帳 -= v
                損們.append(v)
                步.append(f'短句：完蛋({物}, {m.group(1)})：扣掉指定量 → {_數字(帳) or 帳}')
                剛損 = True
                continue
            if 剛損 and re.fullmatch(f'which {名代} (?:threw|throws|had to throw) away|which (?:were|was) thrown away', c):
                步.append('短句：threw away＝同一批完蛋，不重扣')
                continue
            m = re.fullmatch(f'{名代} (?:then )?(?:threw|throws|had to throw) away {_N}(?: of (?:the |her |his )?([a-z][a-z \\-]*)| ([a-z][a-z \\-]*))?', c)
            if m:
                x = m.group(2) or m.group(3)
                if x and _頭(x) != _頭(物):
                    return None
                v = _值(m.group(1))
                帳 -= v
                損們.append(v)
                步.append(f'短句：完蛋(threw away {m.group(1)}) → {_數字(帳) or 帳}')
                剛損 = True
                continue
            m = re.fullmatch(f'{名代} (?:was able to |managed to )?(?:saved|saves|save|recovered|recovers|recover|rescued|rescue|salvaged|salvage) {_N}(?: of them)?', c)
            if m and 剛損:
                v = _值(m.group(1))
                if v > 損們[-1]:
                    return None
                帳 += v
                損們[-1] -= v
                步.append(f'短句：搶救 {m.group(1)}（加回）→ {_數字(帳) or 帳}')
                continue
            return None
    if 帳 is None or not 目:
        return None
    mq = re.fullmatch(f'(?:(?:At|By) the end of (?:the )?(?:\\d+ )?(?:years?|months?|weeks?|days?),? )?[Hh]ow many ([a-z][a-z \\-]*?) (?:were|are|was|is) (?:there |now |left )?(?:on|in) (?:her|his|their|the) ([a-z][a-z \\-]*?)(?: now| at the end)?\\?', 問)
    if not mq or _頭(mq.group(1)) != _頭(物) or _頭(mq.group(2)) != _頭(目) or (帳 < 0) or (帳.denominator != 1):
        return None
    return _ok(帳, 步 + [f'所求：{目} 上的 {物}＝{_數字(帳)}'])
_店名 = '(?:store|shop|bakery|market|stall|stand|library|farm|company|factory|warehouse|restaurant|cafe|club|zoo|pharmacy|bookstore|florist|nursery|kiosk)'

def 店帳(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    m0 = re.fullmatch(f"(?:(?:Mr|Mrs|Ms|Dr)\\.? [A-Z][a-z]+'s|[A-Z][a-z]+'s|The|A|An) ({_店名}) (?:has|had|holds|held|stocks|stocked|has got) {_N} ([a-z][a-z \\-]*?)(?: (?:remaining|left|in stock|in its inventory|on its shelves))?(?: (?:after|at|from|before) [^.]+)?\\.", 句[0])
    if not m0:
        return None
    店, 帳, X = (m0.group(1), _值(m0.group(2)), m0.group(3))
    步 = [f'短句：有({店}, {X}, {_數字(帳)})（主詞是商店）']
    群 = []
    for s in 句[1:]:
        m = re.fullmatch(f'{_N} (customers|people|shoppers|students|kids|children|visitors|buyers|clients) (?:came (?:in|into the {店}|to the {店})|visited(?: the {店})?|stopped by),? and each (?:bought|purchased|took|borrowed|ordered) {_N}(?: {re.escape(X)}| of them| {re.escape(_單(X))})?\\.', s) or re.fullmatch(f'{_N} (customers|people|shoppers|students|kids|children|visitors|buyers|clients) each (?:bought|purchased|took|borrowed|ordered) {_N}(?: {re.escape(X)}| of them)?(?: from the {店})?\\.', s)
        if m:
            v = _值(m.group(1)) * _值(m.group(3))
            帳 -= v
            群.append((m.group(2), v))
            步.append(f'短句：each 全稱事件：{m.group(1)} 人各買 {m.group(3)} → 店 −{_數字(v)}')
            continue
        m = re.fullmatch(f'(?:The {店}|It) (?:then )?(?:sold|sells|gave away|donated) {_N}(?: {re.escape(X)}| of them)?(?: [a-z ]+)?\\.', s)
        if m:
            帳 -= _值(m.group(1))
            步.append(f'短句：店賣出 {m.group(1)}')
            continue
        m = re.fullmatch(f'(?:The {店}|It) (?:then )?(?:received|receives|got|bought|ordered) (?:a (?:shipment|delivery) of |another )?{_N}(?: more)?(?: {re.escape(X)})?\\.', s)
        if m:
            帳 += _值(m.group(1))
            步.append(f'短句：店進貨 {m.group(1)}')
            continue
        return None
    mq = re.fullmatch(f'How many(?: {re.escape(X)})? (?:remain|are left|are remaining|are still|does the {店} have(?: left| now| remaining)?)(?: in the {店}| at the {店})?(?: now)?\\?', 問)
    if not mq and len(群) == 1 and (帳 >= 0) and _四開():
        mg = re.fullmatch(f'How many(?: {re.escape(X)}| {re.escape(_單(X))})? did (?:the|all the|these|those|all) ([a-z]+) (?:buy|purchase|take|borrow|order)(?: from the {店})?(?: in total| altogether| in all)?\\?', 問)
        if mg and _頭(mg.group(1)) == _頭(群[0][0]):
            return _ok(群[0][1], 步 + [f'所求：{群[0][0]} 共拿走＝{_數字(群[0][1])}'])
    if not mq or 帳 < 0 or len(步) < 2:
        return None
    return _ok(帳, 步 + [f'所求：{店} 剩＝{_數字(帳)}'])

def _K值(s):
    s = s.lower()
    return {'twice': Fraction(2), 'thrice': Fraction(3), 'half': Fraction(1, 2)}.get(s) or _值(s.split()[0])
_倍K = '(twice|thrice|half|\\d+(?:\\.\\d+)? times)'

def 新舊交易(q):
    p = _拆(q)
    if not p or len(p[0]) < 2:
        return None
    句, 問 = p
    m0 = re.fullmatch(f"({_名})'s new ([a-z]+(?: [a-z]+)?) (?:cost|costs|was worth|is worth|was priced at) {_倍K} as much as (?:his|her|their) old ([a-z]+(?: [a-z]+)?)\\.", 句[0])
    if not m0 or not _同(m0.group(2), m0.group(4)):
        return None
    S, X, K = (m0.group(1), m0.group(2), _K值(m0.group(3)))
    主 = f'(?:{_代}|{re.escape(S)})'
    所 = '(?:his|her|their)'
    現, 延, 步 = (Fraction(0), Fraction(0), [f'短句：新舊替換({S}, new {X} 替換 old {X})；new 價＝{_數字(K)}×old 價'])
    for s in 句[1:]:
        m = re.fullmatch(f'{主} sold {所} old {re.escape(X)} for {_錢} and used (?:that|it|the money|that money)(?: money)? (?:to pay(?: off| for| toward| towards)?|toward|towards)(?: some of| part of| a part of)?(?: the (?:cost|price) of)? {所} new {re.escape(X)}\\.', s)
        if m:
            現 += _值(m.group(1))
            步.append(f'短句：賣舊 {X} 得 {m.group(1)} → 現付新 {X}')
            continue
        m = re.fullmatch(f'{主} (?:also )?(?:paid|put down|pays) {_錢}(?: (?:in cash|up front|as a down payment))?(?: (?:for|toward|towards|on) {所} new {re.escape(X)})?\\.', s)
        if m:
            現 += _值(m.group(1))
            步.append(f'短句：現付 {m.group(1)}')
            continue
        m = re.fullmatch(f'{主} (?:still )?(?:owes|owed|has yet to pay|still has to pay|needs to pay) (?:another |an additional )?{_錢}(?: (?:on|for|toward) {所} new {re.escape(X)})?\\.', s)
        if m:
            延 += _值(m.group(1))
            步.append(f'短句：延遲付（owes）{m.group(1)} → 進帳')
            continue
        return None
    if not 現 or not 延:
        return None
    新 = 現 + 延
    步.append(f'短句：交易({S} 資源, new {X})：現付 {_數字(現)}＋延遲付 {_數字(延)}＝{_數字(新)}')
    mq = re.fullmatch(f'How much (?:did|does) {所} (old|new) {re.escape(X)} cost(?:,? in dollars)?\\?', 問) or re.fullmatch(f'What (?:was|is) the (?:cost|price) of {所} (old|new) {re.escape(X)}(?:,? in dollars)?\\?', 問)
    if not mq:
        return None
    v = 新 if mq.group(1) == 'new' else 新 / K
    return _ok(v, 步 + [f'所求：{mq.group(1)} {X}＝{_數字(v) or v}'])

def 換算(n, 從, 到):
    表 = _讀詞碼(os.path.join(HERE, '英文階梯', '高層詞碼.json')).get('算術詞', {}).get('413', {}).get('換算', {})
    從, 到 = (_單(從), _單(到))

    def 下(a, b):
        f = Fraction(1)
        while a != b:
            if a not in 表:
                return None
            a, k = (表[a][0], 表[a][1])
            f *= k
        return f
    f = 下(從, 到)
    if f is not None:
        return Fraction(n) * f
    g = 下(到, 從)
    return Fraction(n) / g if g else None
_週序 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')

def 星期天數(片):
    t = (片 or '').lower()
    m = re.search('\\bfrom (monday|tuesday|wednesday|thursday|friday|saturday|sunday) (?:to|through|until|till) (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\\b', t) or re.search('\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday) (?:through|thru) (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\\b', t)
    if m:
        return (_週序.index(m.group(2)) - _週序.index(m.group(1))) % 7 + 1
    表 = _讀詞碼(os.path.join(HERE, '英文階梯', '高層詞碼.json')).get('算術詞', {}).get('413', {}).get('星期範圍', {})
    for k in sorted((k for k in 表 if not k.startswith('_')), key=len, reverse=True):
        if re.search(f'\\b{re.escape(k)}\\b', t):
            return 表[k]
    ds = re.findall('\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?\\b', t)
    return len(set(ds)) or None
_數詞 = '(\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|a|an)'

def _數詞值(s):
    s = s.lower()
    return Fraction(1) if s in ('a', 'an') else Fraction(_小數詞[s]) if s in _小數詞 else _值(s)

def 每期時間(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    帳, 單, 動, 步 = ({}, None, None, [])
    for s in 句:
        m = re.fullmatch(f'({_名}) ([a-z]+ed|ran|swam|rode|read|spent|did|slept|drove) (?:for )?{_N} ([a-z]+)(?: of [a-z]+)? (.+)\\.', s)
        if not m:
            return None
        S, v, n, u, 尾 = (m.group(1), m.group(2), _值(m.group(3)), m.group(4), m.group(5))
        if 動 and 動 != v:
            return None
        動 = v
        if 單 and _單(單) != _單(u):
            return None
        單 = u
        mt = re.fullmatch(f'(?:every day|each day|a day|per day|daily) for {_數詞} (days?|weeks?|fortnights?|months?)', 尾)
        if mt:
            d = 換算(_數詞值(mt.group(1)), mt.group(2), 'day') if _單(mt.group(2)) != 'month' else None
            if d is None:
                return None
            步.append(f'短句：{S} 每天 {_數字(n)} {u}，{mt.group(1)} {mt.group(2)}＝{_數字(d)} 天（時間單位詞）')
        else:
            mt = re.fullmatch(f'(?:on|for|in) each of (?:the )?{_數詞}(?: (?:different|separate))? ([a-z]+)', 尾)
            if not mt:
                return None
            d = _數詞值(mt.group(1))
            步.append(f'短句：{S} on each of {mt.group(1)} {mt.group(2)} → 對每個 ×{_數字(d)}')
        帳[S] = 帳.get(S, 0) + n * d
    mq = re.fullmatch(f'How many ([a-z]+) did ({_名}(?:,? and {_名})?|they) ([a-z]+)(?: in total| altogether| combined| in all)?\\?', 問)
    if not mq or _單(mq.group(1)) != _單(單):
        return None
    人們 = list(帳) if mq.group(2) == 'they' else re.split(',? and ', mq.group(2))
    if any((x not in 帳 for x in 人們)) or (mq.group(2) == 'they' and len(帳) < 2):
        return None
    v = sum((帳[x] for x in 人們))
    return _ok(v, 步 + [f"所求：{'＋'.join(人們)}＝{_數字(v)}"])
_期 = '(day|week|month|year|hour|minute|night|session|game|round)'

def 逐期倍增(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    v1 = k = d = 期 = 單 = None
    步 = []
    for s in 句:
        m = re.fullmatch(f'(?:One ({_期[1:-1]})|On the first ({_期[1:-1]})|On ({_期[1:-1]}) 1|The first ({_期[1:-1]})),? (?:{_名}|{_代}) [a-z]+(?: on| for)? (?:a |an )?{_N} ([a-z]+)(?: [a-z]+)?\\.', s)
        if m and v1 is None:
            期 = next((x for x in m.groups()[:4] if x))
            v1, 單 = (_值(m.group(5)), m.group(6))
            步.append(f'短句：第 1 {期}＝{_數字(v1)} {單}')
            continue
        m = re.fullmatch(f'(?:Every|Each) (?:subsequent|following) {_期},? (?:{_名}|{_代}) ([a-z]+) the (?:distance|amount|number(?: of [a-z]+)?|time|length|total)(?: (?:she|he|they) [a-z]+)?(?: (?:on )?the (?:previous|prior) {_期}| the {_期} before)?\\.', s)
        if m and 期 and (m.group(1) == 期):
            k = 倍數詞(m.group(2))
            if not k:
                return None
            步.append(f'短句：之後每{期}（every subsequent）重複：×{_數字(k)}')
            continue
        m = re.fullmatch(f'(?:Every|Each) (?:subsequent|following) {_期},? (?:{_名}|{_代}) [a-z]+ {_N} (?:more )?([a-z]+ )?(?:more )?than (?:(?:she|he|they) did )?(?:on )?the (?:previous|prior) {_期}\\.', s)
        if m and 期 and (m.group(1) == 期):
            d = _值(m.group(2))
            步.append(f'短句：之後每{期}重複：＋{_數字(d)}')
            continue
        if not re.search('\\d', s) and v1 is None:
            continue
        return None
    if v1 is None or (k is None) == (d is None):
        return None
    mq = re.fullmatch(f'On what {_期} (?:does|will|did) (?:{_名}|{_代}) (?:first )?[a-z]+ (more than|at least) {_N} times (?:further|farther|as far|as much|as many|more|longer|the distance)(?: than (?:(?:she|he|they) did )?(?:on )?the first {_期}| (?:she|he|they) did on the first {_期})?\\?', 問)
    if mq:
        if mq.group(1) != 期 or (mq.group(5) and mq.group(5) != 期):
            return None
        門, 嚴 = (_值(mq.group(3)) * v1, mq.group(2) == 'more than')
    else:
        mq = re.fullmatch(f'On what {_期} (?:does|will|did) (?:{_名}|{_代}) (?:first )?[a-z]+ (more than|at least) {_N} ([a-z]+)\\?', 問)
        if not mq or mq.group(1) != 期 or _單(mq.group(4)) != _單(單):
            return None
        門, 嚴 = (_值(mq.group(3)), mq.group(2) == 'more than')
    v = v1
    for n in range(1, 10001):
        if v > 門 if 嚴 else v >= 門:
            步.append(f"短句：逐{期}模擬：第 {n} {期}＝{_數字(v) or v}，第一次{('超過' if 嚴 else '達到')} {_數字(門) or 門}")
            return _ok(n, 步 + [f'所求：第 {n} {期}'])
        v = v * k if k is not None else v + d
        if k is not None and k <= 1 or (d is not None and d <= 0):
            return None
    return None
_超過 = '(?:that|which) exceeds? |(?:that|which) (?:is|are) (?:over|above|more than) |in excess of |beyond the first |after the first |over (?:the first )?|above '

def 超過折扣(q):
    p = _拆(q)
    if not p or len(p[0]) != 2:
        return None
    句, 問 = p
    m0 = re.fullmatch(f'(?:An?|The|Each|One) ([a-z][a-z \\-]*?) (?:costs|cost|is priced at|sells for) {_錢}(?: each| apiece)?\\.', 句[0]) or re.fullmatch(f'([A-Z]?[a-z][a-z \\-]*?) cost {_錢} each\\.', 句[0])
    if not m0:
        return None
    X, 價 = (m0.group(1).lower(), _值(m0.group(2)))
    m1 = re.fullmatch(f'({_名}) (?:bought|buys|purchased|purchases|ordered) {_N} ([a-z][a-z \\-]*?) and (?:received|got|gets|receives|was given) an? (\\d+(?:\\.\\d+)?)% discount (?:for|on) (?:every|each) ([a-z][a-z \\-]*?)(?: (?:bought|purchased|ordered))? (?:{_超過}){_N}\\.', 句[1])
    if not m1 or _頭(m1.group(3)) != _頭(X) or _頭(m1.group(5)) != _頭(X):
        return None
    S, n, d, 門 = (m1.group(1), _值(m1.group(2)), Fraction(m1.group(4)) / 100, _值(m1.group(6)))
    if not 0 < d < 1:
        return None
    原件, 折件 = (min(n, 門), max(n - 門, 0))
    v = 原件 * 價 + 折件 * 價 * (1 - d)
    步 = [f'短句：單價({X})＝{_數字(價)}', f'短句：買 {_數字(n)}；超過 {_數字(門)} 的部分（417）打 {m1.group(4)}% 折', f'短句：前 {_數字(原件)} 件原價 {_數字(原件 * 價)}；超過的 {_數字(折件)} 件 ×{_數字(價)}×{_數字(1 - d)}＝{_數字(折件 * 價 * (1 - d)) or 折件 * 價 * (1 - d)}']
    mq = re.fullmatch(f'How much (?:money )?did (?:{_代}|{re.escape(S)}) (?:pay|spend)(?: for (?:the|all the|his|her) [a-z ]+)?(?: in all| in total| altogether)?\\?', 問)
    if not mq:
        if _四開() and 折件 > 0 and re.fullmatch(f'How much (?:money )?did (?:{_代}|{re.escape(S)}) save(?: with the discount| in total)?\\?', 問):
            s = 折件 * 價 * d
            return _ok(s, 步 + [f'所求：省下＝{_數字(折件)}×{_數字(價)}×{m1.group(4)}%＝{_數字(s) or s}'])
        return None
    return _ok(v, 步 + [f'所求：付＝{_數字(v) or v}'])
_金X = '(?:\\$ ?(?:\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+)|\\d[\\d,]*(?:\\.\\d+)? (?:dollars?|cents?|bucks))'
_主 = f'(?:{_名}|[Hh]e|[Ss]he|[Tt]hey)'
_代詞 = {'he', 'she', 'they', 'him', 'her', 'them', 'his', 'their'}
_親 = '(?:mother|father|mom|dad|mum|grandmother|grandfather|grandma|grandpa|grandparents|parents|uncle|aunt|brother|sister|friend|friends|boss|neighbor|cousin|teacher|husband|wife|son|daughter)'
_率詞 = '\\b(?:per|each|every|an hour|a day|a week|a month|a year|hourly|daily|weekly|monthly|for each|times|an ounce|a pound)\\b|/'

def _金值(t):
    t = (t or '').strip()
    m = re.fullmatch('\\$ ?(\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+)', t)
    if m:
        x = m.group(1)
        return _值('0' + x if x.startswith('.') else x)
    m = re.fullmatch('(\\d[\\d,]*(?:\\.\\d+)?) (dollars?|cents?|bucks)', t)
    if m:
        v = _值(m.group(1))
        return v / 100 if m.group(2).startswith('cent') else v
    return None
_頭語 = '^(?:Today|Then|Later(?: on)?|After that|Next|Finally|Yesterday|Last (?:week|month|year|night)|This (?:week|month|year|morning)|On [A-Z][a-z]+|In the (?:morning|afternoon|evening)|At (?:the |a )?[a-z][a-z ]{0,30}|Afterwards?|However|So|Now|Also|But|In addition|For [a-z][a-z ]{0,30}|To [a-z][a-z ]{0,30}|During [a-z][a-z ]{0,30}|Over [a-z][a-z ]{0,30}|By [A-Z][a-z]+|In [A-Z][a-z]+),? '
_接動 = '(?:is|was|gained|gains|grew|grows|gets|got|receives|received|earns|earned|spends|spent|pays|paid|buys|bought|sells|sold|gives|gave|has|had|leaves|left|splits|split|uses|used|eats|ate|loses|lost|breaks|broke|throws|threw|drinks|drank|puts|put|places|placed|deposits|deposited|keeps|kept|finds|found|picks|picked|collects|collected|makes|made|bakes|baked|donates|donated|shares|shared|takes|took|brings|brought|saves|saved|charges|charged|orders|ordered|wants|wanted|needs|needed|plans|planned|agrees|agreed|decides|decided)'

def _子句(s):
    s = re.sub(_頭語, '', s.rstrip('.!'))
    s = _拆層.剩分省略(re.sub(_頭語, '', s))
    塊 = [c.strip() for c in re.split(f',? and then |, then |,? but |,? and (?=(?:he|she|they|then|[A-Z][a-z]+|(?:his|her|their) {_親}) )| and (?=(?:he|she|they) )|,? and (?={_接動} )|, (?=the [a-z]+(?: [a-z]+)? costs? )|,? and (?=the [a-z]+(?: [a-z]+)? costs? )|,? and (?=(?:another )?\\d[\\d,]* (?:[a-z]+ ){{0,3}}(?:were|was|are|is|got|have|had|broke|died|melted|fell|went|popped|burst|rotted|spoiled|evaporated|wilted|disappeared|escaped|ran|flew|leaked|cracked)\\b)|,? and (?=(?:another|an additional) \\d)|,? and (?=\\d[\\d,]* more )|,? and (?=\\$ ?\\d)|, (?=\\$ ?\\d)|,? and (?=(?:a|an|the) [a-z]+(?: [a-z]+)? cost (?:him|her|them) )|,? and (?=(?:on|in|during|by) [A-Z][a-z]+ )|, (?=(?:he|she|they) [a-z]+ )|,? so (?=(?:he|she|they) )', s) if c.strip()]
    out, 主, 動 = ([], None, None)
    for c in 塊:
        c = re.sub('^(?:on|in|during|by) [A-Z][a-z]+,? (?=(?:he|she|they|[A-Z]))', '', c)
        m = re.match(f'({_主}) (?:also |then )?([a-z]+(?: (?:away|out|up|off))?) ', c)
        if m:
            主, 動 = (m.group(1), m.group(2))
        elif 主 and re.match(f'(?:then |also )?{_接動} ', c):
            c = f'{主} {c}'
        elif 主 and 動 and re.match('(?:another|an additional) \\d|\\d[\\d,]* more |\\$ ?\\d', c):
            c = f'{主} {動} {c}'
        out.append(c)
    return out

def _除錯(族, 說):
    if os.environ.get('使用者規則一除錯') == '1':
        print(f'    〔{族} 讀不進〕{說}')

class _人:

    def __init__(self):
        self.S = None

    def 綁(self, w):
        if not w:
            return True
        if w.lower() in _代詞:
            return True
        if w.split()[0] in ('The', 'A', 'An', 'Each', 'One', 'If', 'This', 'That', 'Every', 'There', 'It', 'His', 'Her', 'Their', 'Mr', 'Mrs', 'Ms', 'Dr') and len(w.split()) == 1:
            return False
        if self.S is None:
            self.S = w
            return True
        return w == self.S

def _正二(q):
    q = re.sub(' +([,.?!;])', '\\1', q)
    return re.sub('\\$ +(?=\\d|\\.\\d)', '$', q)

def _問前(問):
    m = re.fullmatch('If (.+?), ((?:how|what)\\b.+\\?)', 問, re.I)
    if m:
        return (m.group(1), m.group(2)[0].upper() + m.group(2)[1:])
    m = re.fullmatch('(.+?) (?:if|when) (.+?)\\?', 問)
    if m and re.match('(?:How|What)\\b', m.group(1)):
        return (m.group(2), m.group(1) + '?')
    return (None, 問)

def 交易帳(q):
    q = _正二(q)
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問前(問)
    句 = list(句) + ([條 + '.'] if 條 else [])
    人 = _人()
    帳 = None
    支 = Fraction(0)
    收 = Fraction(0)
    價 = {}
    件 = []
    分量 = {}
    想 = None
    想物 = []
    付 = None
    終 = None
    總付 = None
    率 = {}
    賣價 = {}
    分攤 = 1
    總付候 = None
    起未知 = False
    可買 = None
    步 = []
    起明 = False
    負過 = False

    def 加(v, 說):
        nonlocal 帳, 起明, 負過
        if 帳 is None and 說.startswith('短句：起點') and ('some money' not in 說):
            起明 = True
        帳 = (帳 or 0) + v
        if 起明 and v < 0 and (帳 < 0):
            負過 = True
        步.append(說)
    for s in 句:
        mc = re.fullmatch(f'(?:With ({_金X}),? )?({_量X}) ([a-z][a-z \\-]*?) (?:can|could) be (?:bought|purchased)(?: with ({_金X}))?', s.rstrip('.'))
        if mc and bool(mc.group(1)) != bool(mc.group(4)):
            可買 = (_值(mc.group(2)), mc.group(3), _金值(mc.group(1) or mc.group(4)))
            步.append(f'短句：{mc.group(2)} {mc.group(3)} 共 {_數字(可買[2])}')
            continue
        mf = re.match(f'For ({_金X}),? ', s)
        if mf:
            總付 = _金值(mf.group(1))
            s = s[mf.end():]
            步.append(f'短句：這次購物共付 {_數字(總付)}')
        for c in _子句(s):
            c = re.sub('^(?:then|also) ', '', c)
            m = re.fullmatch(f"There (?:was|were|is|are) ({_金X}) in ({_名})'s (?:wallet|purse|pocket|piggy bank|bank account|account|bank)", c)
            if m:
                if not 人.綁(m.group(2)) or 帳 is not None:
                    return None
                加(_金值(m.group(1)), f'短句：起點 {m.group(2)} 的現金＝{m.group(1)}')
                continue
            m = re.fullmatch(f'({_主}) (?:earns|earned|makes|made|gets|got|receives|received) ({_金X}) (?:every|each|per|a) (day|week|month|year|hour)(?: during| for| over) (?:the |his |her )?({_量X}) (days|weeks|months|years|hours)(?: [^\\d]*)?', c)
            if m and _單(m.group(5)) == m.group(3):
                if not 人.綁(m.group(1)):
                    return None
                v = _金值(m.group(2)) * _值(m.group(4))
                收 += v
                加(v, f'短句：每{m.group(3)} {m.group(2)}×{m.group(4)} {m.group(5)} → 收入 {_數字(v)}')
                continue
            m = re.fullmatch(f'({_主}) (?:also |then |only |still )?(has saved|had saved|has|had|have|brought|saved|got|gets|received|receives|earned|earns|made|makes|was given|is given|found|finds|won|wins|was paid|is paid|gets paid|got paid|collected|collects)(?: (?:an extra|another|an additional|a total of|only|approximately|about))? ({_金X})( [^$\\d]*)?', c)
            if m and (not re.search(_率詞, m.group(4) or '')) and (not re.search('\\b(?:left|remaining|now)\\b', m.group(4) or '')):
                if not 人.綁(m.group(1)):
                    return None
                v = _金值(m.group(3))
                if m.group(2) in ('has', 'had', 'have', 'brought', 'saved', 'has saved', 'had saved'):
                    if 帳 is not None:
                        return None
                    加(v, f'短句：起點 現金＝{_數字(v)}')
                else:
                    收 += v
                    加(v, f'短句：收入 {_數字(v)}')
                continue
            m = re.fullmatch(f"(?:({_名})'s |(?:[Hh]is|[Hh]er|[Tt]heir) )?(?:{_親}|({_名})) (?:also |then )?(?:gave|gives|sent|sends|handed|hands|paid|pays) (him|her|them|{_名}) (?:an extra |another |an additional )?({_金X})( [^$\\d]*)?", c)
            if m and (not re.search(_率詞, m.group(5) or '')):
                if m.group(1) and (not 人.綁(m.group(1))):
                    return None
                if not 人.綁(m.group(3)) or (m.group(2) and (m.group(2) == 人.S or m.group(2).lower() in _代詞)):
                    return None
                v = _金值(m.group(4))
                收 += v
                加(v, f'短句：別人給 {_數字(v)} → 收入')
                continue
            m = re.fullmatch(f'(?:gave|gives|handed|hands|sent|sends) (him|her|them) (?:another |an extra )?({_金X})( [^$\\d]*)?', c)
            if m and (not re.search(_率詞, m.group(3) or '')):
                v = _金值(m.group(2))
                收 += v
                加(v, f'短句：（前一句的人）給主角 {_數字(v)} → 收入')
                continue
            m = re.fullmatch(f'({_主}) (?:gave|gives|handed|hands|paid|pays)(?: the (?:cashier|clerk|delivery man|delivery person|seller|driver|waiter|shopkeeper|store))? (?:with )?(?:an? |one )?({_金X})(?: bill| note)?', c)
            if m and re.search('\\b(?:cashier|clerk|delivery|seller|driver|waiter|shopkeeper|with|bill|note|store)\\b', c):
                if not 人.綁(m.group(1)):
                    return None
                付 = _金值(m.group(2))
                步.append(f'短句：付款（找零用）{_數字(付)}')
                continue
            m = re.fullmatch(f'({_主}) (?:also |then )?(?:had spent|has spent|spent|spends|spend|paid|pays|pay|used|uses|lost|loses|donated|donates|deposited|deposits|put|puts|gave away|gives away|gave|gives)(?: (?:approximately|about|another|an additional|an extra))? ({_金X})( [^$\\d]*)?', c)
            if m and (not re.search(_率詞, m.group(3) or '')):
                if not 人.綁(m.group(1)):
                    return None
                v = _金值(m.group(2))
                if not (m.group(3) or '').strip() and 總付 is None and (not 件):
                    總付候 = v
                支 += v
                加(-v, f'短句：支出 {_數字(v)}')
                continue
            m = re.fullmatch(f'(?:a|an|the) [a-z][a-z \\-]*? cost (him|her|them) ({_金X})', c)
            if m:
                v = _金值(m.group(2))
                支 += v
                加(-v, f'短句：支出（X cost him）{_數字(v)}')
                continue
            m = re.fullmatch(f"({_主}) (?:also |then )?(?:spent|spends|spend|used|uses|lost|loses|donated|donates|gave away|gives away|deposited|deposits)(?: (?:approximately|about))? {_分RX} of (?:it|this|this amount|that|that amount|(?:his|her|their|the) (?:money|income|salary|allowance|savings|earnings|paycheck|budget)|{_規.編譯('比率·分數基準現帳')})( [^$\\d]*)?", c)
            if m:
                if not 人.綁(m.group(1)) or 帳 is None or 起未知:
                    return None
                f = _分(m.group(2))
                if f is None or f > 1:
                    return None
                v = 帳 * f
                支 += v
                加(-v, f'短句：支出 {m.group(2)} of 當下 {_數字(帳) or 帳}＝{_數字(v) or v}')
                continue
            m = re.fullmatch(f'({_主}) (?:then |also )?(?:gave|gives|left|leaves|paid|pays|added|adds) (?:a|an) (?:tip|tax)(?: (?:which|that) (?:amounts to|amounted to|is|was|equals)| of| equal to)? {_分RX} of (?:the|his|her|their) (?:total(?: cost)?|cost|bill|order)(?: of (?:his|her|their|the) (?:order|bill|purchase|meal))?', c)
            if m:
                if not 人.綁(m.group(1)) or not 支:
                    return None
                f = _分(m.group(2))
                v = 支 * f
                支 += v
                加(-v, f'短句：小費＝{m.group(2)}×已花 → {_數字(v) or v}')
                continue
            m = re.fullmatch(f'(?:({_主}) )?(?:splits?|split|shares?|shared|divides?|divided) the (?:cost|bill|price)(?: equally| evenly)? with (?:(?:his|her|their) ({_親})|({_名})|(?:his|her|their) (\\d+) ({_親}))', c)
            if m:
                if m.group(1) and (not 人.綁(m.group(1))):
                    return None
                分攤 = int(m.group(4)) + 1 if m.group(4) else 1 + (1 if not m.group(2) or not m.group(2).endswith('s') else 0)
                if m.group(2) and m.group(2).endswith('s'):
                    return None
                步.append(f'短句：分攤 → {分攤} 人平分')
                continue
            m = re.fullmatch(f'({_主}) (?:leaves|left|was left|is left|ended up|ends up|came home|went home|walked out) with ({_金X})(?: left)?', c) or re.fullmatch(f'({_主}) (?:has|had|still has|still had|now has) ({_金X}) (?:left|remaining|left over)', c)
            if m:
                if not 人.綁(m.group(1)):
                    return None
                終 = _金值(m.group(2))
                步.append(f'短句：終態 剩 {_數字(終)}')
                continue
            m = re.fullmatch(f'({_主}) (?:[a-z ]+? )?(?:earns|makes|charges|gets paid|is paid|was paid|earned|made|charged|for) ({_金X}) (?:per|an|a|each|every|for each|for every) ([a-z\\-]+)', c)
            if m:
                if not 人.綁(m.group(1)):
                    return None
                u = _單(m.group(3))
                if u in 率:
                    return None
                率[u] = _金值(m.group(2))
                步.append(f'短句：工資率 {_數字(率[u])} 每 {u}')
                continue
            m = re.fullmatch(f'({_主}) (?:works?|worked|babysits?|babysat|mows?|mowed|walks?|walked|tutors?|tutored|cleans?|cleaned|washes|washed|wash|delivers?|delivered|teaches|taught|drives?|drove|plays?|played)(?: [a-z]+){{0,3}}? (?:for )?(\\d+(?:\\.\\d+)?) ([a-z\\-]+)(?: [^$\\d]*)?', c)
            if m and _單(m.group(3)) in 率:
                if not 人.綁(m.group(1)):
                    return None
                v = _值(m.group(2)) * 率[_單(m.group(3))]
                收 += v
                加(v, f'短句：做 {m.group(2)} {m.group(3)}×{_數字(率[_單(m.group(3))])}＝{_數字(v) or v} → 收入')
                continue
            m = re.fullmatch(f'({_主}) (?:sells|sold|sell) ([a-z][a-z \\-]*?) (?:for|at) ({_金X}) (?:per|each|a|an) ([a-z\\-]+)', c)
            if m and _單(m.group(4)) == _單(m.group(2).split()[-1]):
                if not 人.綁(m.group(1)):
                    return None
                賣價[_單(m.group(4))] = _金值(m.group(3))
                步.append(f'短句：賣價 {m.group(4)}＝{m.group(3)}')
                continue
            m = re.fullmatch(f'({_主}) (?:sells|sold|sell) (\\d+) ([a-z][a-z \\-]*?)(?: (?:for|at) ({_金X})(?: each| apiece| a piece| per [a-z]+)?)?(?: (?:to|at) [a-z][a-z ]*)?', c)
            if m:
                if not 人.綁(m.group(1)):
                    return None
                k = _單(m.group(3).split()[-1])
                pr = _金值(m.group(4)) if m.group(4) else 賣價.get(k, 率.get(k))
                if pr is None:
                    return None
                if m.group(4) and (not re.search('each|apiece|piece|per', c)):
                    v = pr
                else:
                    v = _值(m.group(2)) * pr
                收 += v
                加(v, f'短句：賣 {m.group(2)} {m.group(3)} → 收入 {_數字(v) or v}')
                continue
            m = re.fullmatch(f'({_主}) (?:wants|wanted|needs|needed|would like|plans|planned|hopes|hoped|is saving|was saving|is saving money|saves) to (?:buy|purchase|get) (.+)', c)
            if m:
                if not 人.綁(m.group(1)) or re.search('\\bas (?:many|much)\\b', c):
                    return None
                金們 = re.findall(f'(?:costs?|for|at|of|priced at) ({_金X})', m.group(2))
                if re.search(_率詞, m.group(2)):
                    return None
                想 = (想 or 0) + sum((_金值(x) for x in 金們))
                想物.append(m.group(2))
                步.append(f'短句：想買（計畫，不進帳）{m.group(2)}')
                continue
            if _背景(c, '\\b(?:all|rest|remaining|remainder)\\b'):
                if re.fullmatch(f'({_主}) (?:has|had|have|had saved|has saved|saved) some (?:money|cash|dollars|savings)(?: [^\\d]*)?', c) and 帳 is None and (not 起未知):
                    if not 人.綁(re.match(f'({_主})', c).group(1)):
                        return None
                    起未知 = True
                    帳 = Fraction(0)
                    步.append('短句：起點 some money（未知，問 at first 時反推）')
                    continue
                if re.search('\\b(?:some (?:money|cash|dollars|more)|several dollars|a few dollars|enough|savings|saved up|as many|as much|the rest)\\b', c, re.I):
                    return None
                mt = re.fullmatch(f'({_主}) (?:also |then |finally )?(?:buys|bought|purchases|purchased|pays for|paid for|gets|got) (?:the|that|this) ([a-z][a-z \\-]*)', c)
                if mt:
                    k = _物鍵(mt.group(2))
                    if not 人.綁(mt.group(1)) or k not in 價 or 價[k][1] is not None:
                        return None
                    件.append((k, Fraction(1), 價[k][0]))
                    支 += 價[k][0]
                    加(-價[k][0], f'短句：買 the {mt.group(2)}（前面標的價）×{_數字(價[k][0]) or 價[k][0]}')
                    continue
                步.append(f'短句：背景（沒有量）：{c}')
                continue
            m = re.fullmatch(f'({_主}) (?:also |then )?(?:receives|received|gets|got|earns|earned|makes|made|has|had)(?: an?)?(?: (?:monthly|weekly|yearly|annual|daily))? (?:income|salary|allowance|paycheck|pay|wage|budget) of ({_金X})( [^$\\d]*)?', c)
            if m and (not re.search(_率詞, m.group(3) or '')):
                if not 人.綁(m.group(1)) or 帳 is not None:
                    return None
                加(_金值(m.group(2)), f'短句：起點（收入）＝{m.group(2)}')
                continue
            m = re.fullmatch(f'({_主}) (?:also |then )?(?:bought|buys|buy|purchased|purchases|ordered|orders|got|gets|picked up|picks up) (.+)', c)
            if m:
                if not 人.綁(m.group(1)):
                    return None
                體 = re.sub(',? all (?:at|for) the same price$', ' ALLSAME', m.group(2))
                體 = re.sub(' (?:at|from) (?:the|a|an) [a-z][a-z ]*$', '', 體)
                for b in re.split(',? and |, (?!which|that)', 體):
                    b = re.sub('^(\\d+ [a-z][a-z \\-]*?) each (for|at) ', '\\1 \\2 EACHPRE', b)
                    mb = re.fullmatch(f'(\\d+|an?|one) (?:(?:pairs?|boxes|box|bags?|packs?|packets?|bottles?|cans?|jars?|cartons?|pieces?|sets?|loaves|loaf|slices?|cups?|bunches|bunch|dozens?) of )?([a-z][a-z \\-]*?)(?:,? (?:which|that) (?:cost|costs|were|was) ({_金X})(?: each| apiece| per [a-z]+| each [a-z]+| a [a-z]+)?| (?:for|at) (?:EACHPRE)?({_金X})( each| apiece| a piece| per [a-z]+| each [a-z]+| an? (?:pair|piece|box|bag|pack|dozen|pound|bottle|can|jar|set))?)?( ALLSAME)?', b)
                    if mb and 'EACHPRE' in b:
                        b2 = True
                    else:
                        b2 = False
                    if not mb:
                        _除錯('交易帳 買', b)
                        return None
                    n = Fraction(1) if mb.group(1) in ('a', 'an', 'one') else _值(mb.group(1))
                    物 = mb.group(2)
                    if mb.group(3):
                        pr, 每 = (_金值(mb.group(3)), True)
                    elif mb.group(4):
                        pr, 每 = (_金值(mb.group(4)), bool(mb.group(5)) or n == 1 or b2)
                    else:
                        k = _物鍵(物)
                        pr, 每 = (價[k][0], True) if k in 價 and 價[k][1] is None else (None, True)
                    if pr is not None and (not 每) and mb.group(4) and re.search(' at (?:EACHPRE)?' + re.escape(mb.group(4)), b):
                        _除錯('交易帳 at 單價不明', b)
                        return None
                    if pr is not None and (not 每):
                        pr = pr / n
                    件.append((_物鍵(物), n, pr))
                    if pr is not None:
                        支 += n * pr
                        加(-n * pr, f'短句：買 {_數字(n)} {物}×{_數字(pr) or pr}')
                    else:
                        步.append(f'短句：買 {_數字(n)} {物}（單價未知）')
                continue
            m = re.fullmatch(f"(?:[Tt]he |[Aa]n? |[Ee]ach |[Oo]ne )?([a-z][a-z' \\-]*?)(?: itself| themselves)? (?:costs?|is|are|was|were|sells for|sell for|is priced at|are priced at)(?: only)? ({_金X})(?: (each|apiece|a piece|per ([a-z]+)|an? ([a-z]+)))?(?: for (\\d+(?:\\.\\d+)?) ([a-z]+))?", c)
            if m:
                k = _物鍵(m.group(1))
                pr = _金值(m.group(2))
                單 = m.group(4) or m.group(5)
                if m.group(6):
                    if not 單 or _單(m.group(7)) != _單(單):
                        return None
                    分量[k] = pr * _值(m.group(6))
                    步.append(f'短句：成分 {k}＝{_數字(pr)}×{m.group(6)}')
                    continue
                if k in 價:
                    return None
                價[k] = (pr, _單(單) if 單 else None)
                步.append(f'短句：價 {k}＝{_數字(pr)}' + (f' 每 {單}' if 單 else ''))
                continue
            _除錯('交易帳', c)
            return None
    for i, (k, n, pr) in enumerate(件):
        if pr is None and k in 價 and (價[k][1] is None):
            pr = 價[k][0]
            件[i] = (k, n, pr)
            支 += n * pr
            帳 = (帳 or 0) - n * pr
    用掉價 = {k for k, _, _ in 件}
    成分 = sum(分量.values()) + sum((v for k, (v, u) in 價.items() if u is None and k not in 用掉價))
    全分 = re.findall('\\d (?:cents?)\\b', q) and (not re.search('\\$|\\bdollars?\\b|\\bbucks\\b|-dollar', q))
    混 = re.findall('\\d (?:cents?)\\b', q) and re.search('\\$|\\bdollars?\\b|\\bbucks\\b|-dollar', q)
    if 混 and (not re.search('\\b(?:cents?|dollars?)\\b|\\$', 問)):
        return None
    unit = 100 if re.search('\\bcents?\\b', 問) or 全分 else 1
    未知 = [x for x in 件 if x[2] is None]
    if 總付 is None and 總付候 is not None and 未知:
        總付 = 總付候

    def 回(v, 說):
        if v is None or v < 0:
            return None
        return _ok(v * unit, 步 + [說 + (f'（換成 cents ×100）' if unit == 100 else '')])
    Q = 問
    if 負過 and _九開() and re.search('\\b(?:left|remaining|now|have|has|need|needs|buy|afford|purchase)\\b', Q):
        return None
    if 起未知:
        if 終 is None or 未知 or 想物 or (not re.fullmatch(f'How much (?:money)?,?(?: in dollars,)? (?:did|does) (?:{_主}) (?:have|start with|begin with)(?: at first| initially| originally| in the beginning| to begin with| at the start)?\\?', Q)):
            return None
        return 回(終 - 帳, f'所求：起點＝終態 {_數字(終)}−淨變化 {_數字(帳) or 帳}（some money 反推）')
    m = re.fullmatch('How much of (?:his|her|their) (?:savings|money|budget|allowance) (?:is|was|has|have|does (?:he|she|they) have) left\\?', Q)
    if m:
        if 帳 is None or 想物 or 未知:
            return None
        return 回(帳, f'所求：剩＝{_數字(帳) or 帳}')
    if re.fullmatch(f'How much change (?:did|does|will|would|should|did) (?:{_主}) (?:get|receive|be given|have|get back)(?: back)?(?: [^?\\d]*)?\\?', Q) or re.fullmatch('How much (?:money )?(?:did|does|will) (?:he|she|they|[A-Z][a-z]+) (?:get|receive) (?:back )?(?:in|as) change\\?', Q):
        花 = 支 if 支 else 想 or 成分 or 0
        if 未知 or 付 is None or (not 花):
            return None
        return 回(付 - 花, f'所求：找零＝付款 {_數字(付)}−花費 {_數字(花) or 花}')
    m = re.fullmatch(f'How (?:much|many cents|many dollars) (?:did|does|do|would|will) (?:each|one|a|an) ([a-z][a-z \\-]*?) cost\\?', Q) or re.fullmatch(f'How much (?:was|is) (?:each|one|a|an) ([a-z][a-z \\-]*?)\\?', Q)
    if m and 可買 and (not 件) and (帳 is None):
        if _頭(可買[1].split(' of ')[0]) != _頭(m.group(1)) and _頭(可買[1]) != _頭(m.group(1)):
            return None
        return 回(可買[2] / 可買[0], f'所求：每件＝{_數字(可買[2])}÷{_數字(可買[0])}')
    if m:
        k = _物鍵(m.group(1))
        if len(未知) != 1 or not _頭(未知[0][0]) == _頭(k):
            return None
        if 總付 is not None:
            全 = 總付
        elif 帳 is not None and 終 is not None and (not 收):
            全 = None
            起 = 帳 + 支
            全 = 起 - 終
        else:
            return None
        已 = sum((n * pr for _, n, pr in 件 if pr is not None))
        v = (全 - 已) / 未知[0][1]
        return 回(v, f'所求：每件＝(總付 {_數字(全)}−已知 {_數字(已)})÷{_數字(未知[0][1])}')
    m = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:of [a-z]+ )?did (?:{_主}) (?:buy|purchase|get)\\?', Q)
    if m:
        k = _物鍵(m.group(1))
        單們 = [(kk, v, u) for kk, (v, u) in 價.items() if u and (_頭(kk) == _頭(k) or u == _單(k.split()[-1]))]
        if len(單們) != 1 or 帳 is None or 終 is None or 件:
            return None
        花 = 帳 - 終
        v = 花 / 單們[0][1]
        步.append(f'短句：花掉＝{_數字(帳)}−{_數字(終)}＝{_數字(花)}')
        return 回(v, f'所求：數量＝花掉÷單價 {_數字(單們[0][1])}') if v.denominator == 1 else None
    if 未知:
        return None
    m = re.fullmatch(f'How much (?:money )?(?:is|was|will be|would be) left(?: over)? (?:after|if) (?:{_主}) (?:buys|bought|buy) as many ([a-z][a-z \\-]*?) as (?:he|she|they) (?:can|could)\\?', Q) or re.fullmatch(f'How much (?:money )?(?:does|did|will|would) (?:{_主}) have left (?:after|if) (?:he|she|they) (?:buys|bought|buy) as many ([a-z][a-z \\-]*?) as (?:he|she|they) (?:can|could)\\?', Q)
    if m:
        候 = [v for kk, (v, u) in 價.items() if u is None and _頭(kk) == _頭(_物鍵(m.group(1)))]
        if len(候) != 1 or 帳 is None or 帳 <= 0 or 件 or 想物:
            return None
        n = 帳 // 候[0]
        return 回(帳 - n * 候[0], f'所求：買 ⌊{_數字(帳)}÷{_數字(候[0])}⌋＝{n} 件後剩 {_數字(帳 - n * 候[0])}【捨去餘數】')
    if re.search('\\bas (?:many|much)\\b', Q):
        return None
    m = re.fullmatch(f'How many (?:({_金X}) )?([a-z][a-z \\-]*?) (?:can|could) (?:{_主}) (?:buy|afford|purchase)(?: with (?:the|all the|all of the|all|his|her|their) money(?: (?:he|she|they) (?:has|had|have)(?: left)?)?)?\\?', Q)
    if m:
        k = _物鍵(m.group(2))
        if m.group(1):
            pr = _金值(m.group(1))
        else:
            候 = [v for kk, (v, u) in 價.items() if u is None and _頭(kk) == _頭(k)]
            if len(候) != 1:
                return None
            pr = 候[0]
        if 帳 is None or 帳 <= 0 or (not pr):
            return None
        v = Fraction(帳 // pr)
        return _ok(v, 步 + [f'所求：⌊{_數字(帳) or 帳}÷{_數字(pr)}⌋＝{_數字(v)}【捨去餘數】'])
    m = re.fullmatch(f'How much (?:would|will|do|does|did) ({_量X}) ([a-z][a-z \\-]*?) cost\\?', Q)
    if m:
        k = _物鍵(m.group(2))
        候 = [pr for kk, n, pr in 件 if _頭(kk) == _頭(k) and n == 1] + [v for kk, (v, u) in 價.items() if u is None and _頭(kk) == _頭(k)]
        if len(候) != 1:
            return None
        return 回(_值(m.group(1)) * 候[0], f'所求：{m.group(1)}×單價 {_數字(候[0])}')
    m = re.fullmatch(f'How many ([a-z][a-z \\-]*?) did (?:{_主}) ([a-z]+)\\?', Q)
    if m and 收 and (not 支):
        k = _單(m.group(1).split()[-1])
        pr = 率.get(k) or 賣價.get(k) or next((v for kk, (v, u) in 價.items() if u is None and _頭(kk) == k), None)
        if not pr:
            return None
        v = 收 / pr
        return 回(v, f'所求：件數＝收入 {_數字(收)}÷每件 {_數字(pr)}') if v.denominator == 1 else None
    if re.fullmatch(f'How much more (?:money )?(?:does|did|will|would) (?:{_主}) need(?: [^?\\d]*)?\\?', Q):
        需 = 想 if 想 else 成分 if 想物 else None
        if not 需 or 帳 is None:
            return None
        return 回(需 - 帳, f'所求：還差＝想買 {_數字(需)}−現有 {_數字(帳)}')
    if re.fullmatch(f'How (?:much|many dollars|many cents)(?: money)? (?:does|did|will|would|is|was) (?:{_主}) (?:have )?(?:left|remaining|now|left over|have left|have now|left with|be left with)(?: [^?\\d]*)?\\?', Q) or re.fullmatch(f'How (?:much|many dollars|many cents)(?: money)? (?:does|did|will|would) (?:{_主}) have(?: left| now| left over| remaining)?(?: (?:after|from) [^?\\d]*)?\\?', Q) or re.fullmatch('How much (?:money )?(?:will|is|was|would) (?:be |there be )?left(?: over)?(?: [^?\\d]*)?\\?', Q):
        if 帳 is None:
            return None
        if 想 is not None and (not 支):
            v = 帳 - 想
            return 回(v, f'所求：買完想買的 剩＝{_數字(帳)}−{_數字(想)}')
        if 想物:
            return None
        return 回(帳, f'所求：剩＝{_數字(帳) or 帳}')
    if re.fullmatch(f'How (?:much|many dollars|many cents)(?: money)? (?:did|does|will|would) (?:{_主}) (?:spend|pay)(?: in total| in all| altogether| total)?(?: (?:on|for) [^?]*)?\\?', Q):
        if not 支 and (not 成分):
            return None
        if sum((1 for x in 步 if x.startswith(('短句：買 ', '短句：支出', '短句：小費', '短句：成分')))) + (1 if 成分 and (not 分量) else 0) < 2 and 分攤 == 1:
            return None
        if 支 and 成分:
            return None
        點 = re.search(' on (?:the |his |her |their |some )?([a-z][a-z ]*?)\\?$', Q) or (_四八開() and re.search(' for (?:the |his |her |their |some )?([a-z][a-z ]*?)\\?$', Q))
        物們 = re.findall('短句：買 \\S+ ([a-z][a-z \\-]*?)(?: 每件|×)', '\n'.join(步))
        if 點 and 物們 and _八開() and (not _八點名合(點.group(1), 物們)):
            return None
        點七 = re.search(' (?:on|for) (?:the |his |her |their |some |all the |all of the |these |those )?([a-z][a-z \\-]*?)\\?$', Q)
        if 點七 and _四七開() and 支 and 件:
            x = _單(點七.group(1).split()[-1])
            if x not in ('item', 'thing', 'purchase', 'stuff', 'everything', 'grocery', 'groceries', 'supply', 'food', 'gift', 'present', 'order', 'trip', 'party', 'meal'):
                合 = [(k, n, pr) for k, n, pr in 件 if _單(str(k).split()[-1]) == x]
                if 合 and all((pr is not None for _, _, pr in 合)):
                    x支 = sum((n * pr for _, n, pr in 合))
                    if x支 != 支:
                        if 分攤 != 1:
                            return None
                        return 回(x支, f'所求：買 {點七.group(1)} 的錢＝' + '＋'.join((f'{_數字(n)}×{_數字(pr)}' for _, n, pr in 合)) + f'＝{_數字(x支)}（別的支出不算 {點七.group(1)}）')
                elif not 合 and re.search(f'\\b{re.escape(點七.group(1).split()[-1])}\\b', q.replace(Q, '')):
                    return None
        v = (支 or 成分) / 分攤
        return 回(v, f'所求：花費＝{_數字(支 or 成分)}' + (f'÷{分攤}（分攤）' if 分攤 > 1 else ''))
    if re.fullmatch(f'How much (?:did|does|will|would) (?:the|his|her|their) [a-z][a-z \\-]*? cost(?: in total| in all| altogether| total)?\\?', Q) or re.fullmatch('What (?:is|was) the total cost(?: of [a-z][a-z \\-]*)?\\?', Q):
        if 支 or not 成分 or len(分量) + len(價) < 2:
            return None
        return 回(成分, f'所求：總成本＝Σ成分 {_數字(成分)}')
    if re.fullmatch(f'How (?:much|many dollars|many cents)(?: money)? did (?:{_主}) (?:earn|make|receive|get)(?: in total| in all| altogether| total)?(?: (?:in|over|during|for|from) [^?]*)?\\?', Q):
        if not 收 or 支:
            return None
        return 回(收, f'所求：收入＝{_數字(收)}')
    return None

def 店賣(q):
    q = _正二(q)
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問前(問)
    句 = list(句) + ([條 + '.'] if 條 else [])
    價, 數, 步 = ({}, {}, [])
    總 = 部 = 部場 = 收 = None
    調 = {}
    for s in 句:
        s0 = re.sub('\\$(\\d[\\d,]*(?:\\.\\d+)?) dollars\\b', '$\\1', s.rstrip('.'))
        s0 = re.sub('^(?:If )?During (?:the )?[A-Za-z ]+? games?,? (?=they )', '', s0)
        s0 = re.sub('^If ', '', s0)
        m = re.fullmatch(f'(?:The|A) [A-Za-z\\- ]*?(?:[Ss]hop|[Ss]tore|[Ss]tand|[Bb]ooth) (?:makes|made|earns|earned) {_錢} off each ([a-z][a-z\\-]*)(?: sold)?(?: and {_錢} off each ([a-z][a-z\\-]*))?', s0)
        if m:
            價[_單(m.group(2))] = _值(m.group(1))
            if m.group(4):
                價[_單(m.group(4))] = _值(m.group(3))
            步.append(f'短句：每件賺 {價}')
            continue
        m = re.fullmatch(f'(?:The|A) [A-Za-z\\- ]*?(?:[Ss]hop|[Ss]tore|[Ss]tand|[Bb]ooth) sells each ([a-z][a-z\\-]*) for {_錢}', s0)
        if m:
            價[_單(m.group(1))] = _值(m.group(2))
            步.append(f'短句：每件售價 {m.group(1)}＝{m.group(2)}')
            continue
        m = re.fullmatch(f'they (?:offered a discount of {_錢} per ([a-z][a-z\\-]*)|increased the prices? by {_錢} per ([a-z][a-z\\-]*)) and sold {_N} ([a-z][a-z\\-]*)', s0)
        if m:
            if m.group(1):
                調[_單(m.group(2))] = -_值(m.group(1))
            else:
                調[_單(m.group(4))] = _值(m.group(3))
            k = _單(m.group(6))
            數[k] = _值(m.group(5))
            步.append(f'短句：每件調價 {調}；賣 {m.group(5)} {k}')
            continue
        m = re.fullmatch(f'they sold a total of {_N} ([a-z][a-z\\-]*)', s0)
        if m:
            總 = (_單(m.group(2)), _值(m.group(1)))
            步.append(f'短句：兩場共賣 {m.group(1)}')
            continue
        m = re.fullmatch(f'they sold {_N} ([a-z][a-z\\-]*) during the ([A-Za-z]+) game', s0)
        if m:
            部, 部場 = ((_單(m.group(2)), _值(m.group(1))), m.group(3).lower())
            步.append(f'短句：{m.group(3)} 場賣 {m.group(1)}')
            continue
        m = re.fullmatch(f'they sold {_N} ([a-z][a-z\\-]*)(?: and {_N} ([a-z][a-z\\-]*))?', s0)
        if m:
            數[_單(m.group(2))] = _值(m.group(1))
            if m.group(4):
                數[_單(m.group(4))] = _值(m.group(3))
            步.append(f'短句：賣 {數}')
            continue
        m = re.fullmatch(f'they made {_錢} (?:by|from) selling ([a-z][a-z\\-]*)', s0)
        if m:
            收 = (_單(m.group(2)), _值(m.group(1)))
            步.append(f'短句：賣 {m.group(2)} 共賺 {m.group(1)}')
            continue
        _除錯('店賣', s0)
        return None
    if not 價:
        return None
    m = re.fullmatch('How much money did they make (?:from|by) selling (?:the )?([a-z][a-z\\-]*)(?: during the ([a-z]+) game)?\\?', 問, re.I)
    if m:
        k = _單(m.group(1))
        if k not in 價:
            return None
        單價 = 價[k] + 調.get(k, 0)
        if m.group(2):
            if not 部 or 部[0] != k or 部場 != m.group(2).lower():
                return None
            n = 部[1]
        elif k in 數:
            n = 數[k]
        elif 總 and 總[0] == k:
            n = 總[1]
        else:
            return None
        return _ok(n * 單價, 步 + [f'所求：{_數字(n)}×每件 {_數字(單價)}'])
    m = re.fullmatch('How many ([a-z][a-z\\-]*) did they sell(?: during the ([a-z]+) game)?\\?', 問, re.I)
    if m:
        k = _單(m.group(1))
        if m.group(2) and 總 and 部 and (總[0] == k == 部[0]) and (部場 != m.group(2).lower()):
            return _ok(總[1] - 部[1], 步 + ['所求：總−另一場'])
        if not m.group(2) and 收 and (收[0] == k) and (k in 價):
            v = 收[1] / 價[k]
            return _ok(v, 步 + [f'所求：賺 {_數字(收[1])}÷每件 {_數字(價[k])}']) if v.denominator == 1 else None
        return None
    m = re.fullmatch('How much more does an? ([a-z][a-z\\-]*) cost than an? ([a-z][a-z\\-]*)\\?', 問, re.I)
    if m:
        a, b = (_單(m.group(1)), _單(m.group(2)))
        if a in 價 and b in 價 and (價[a] >= 價[b]):
            return _ok(價[a] - 價[b], 步 + [f'所求：每件差 {_數字(價[a])}−{_數字(價[b])}'])
    return None

def 容量分數(q):
    q = _正二(q)
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    m = re.fullmatch('If (.+?), ((?:calculate|find|determine|how|what)\\b.+\\?)', 問, re.I)
    if m:
        句 = list(句) + [m.group(1) + '.']
        問 = m.group(2)
    容 = cap = 單 = None
    次們, 步 = ([], [])
    for s in 句:
        s0 = s.rstrip('.')
        m = re.fullmatch('(?:An?|The) ([a-z][a-z \\-]*?) (?:has a (?:maximum )?capacity of|can (?:hold|carry|seat|fit)(?: up to)?) (\\d[\\d,]*(?:\\.\\d+)?) ([a-z]+)', s0) or re.fullmatch('(?:An?|The) ([a-z][a-z \\-]*?) needs (\\d[\\d,]*(?:\\.\\d+)?) ([a-z]+)(?: of [a-z]+)? to be full', s0)
        if m:
            if 容:
                return None
            容, cap, 單 = (m.group(1), _值(m.group(2)), m.group(3))
            步.append(f'短句：容量({容})＝{m.group(2)} {單}')
            continue
        if 容:
            s1 = re.sub('^(?:it|the [a-z ]+?) (?=[a-z]+ )', '', s0, flags=re.I)
            for c in re.split(',? and (?=(?:\\d+/\\d+|\\d+(?:\\.\\d+)?%|half|a third|a quarter|two thirds|three quarters|all) of its)', s1):
                mc = re.fullmatch(f'(?:[a-z]+ )?{_分數RX} of its (?:full )?capacity(?: (?:on|during|in|for) (?:its|the) [a-z \\-]*?(?:trip|journey|run|ride|day|time|flight|voyage)[A-Za-z \\-]*)?', c.strip())
                if not mc:
                    _除錯('容量分數', c)
                    return None
                f = _分數詞(mc.group(1))
                if f is None or f > 1:
                    return None
                次們.append(f)
                步.append(f'短句：{mc.group(1)} of its capacity＝{f}×{_數字(cap)}＝{_數字(f * cap) or f * cap}')
            continue
        return None
    if len(次們) < 2:
        return None
    mq = re.fullmatch(f'(?:[Cc]alculate|[Ff]ind|[Dd]etermine|[Ww]hat is|[Hh]ow many) (?:the )?(?:total )?(?:number of )?(?:{re.escape(單)}|{re.escape(_單(單))})(?: did)? (?:the |it |this )?(?:{re.escape(容)} )?(?:carried|carry|held|hold|transported|transport) (?:on|in|during) (?:the|its|all|both)(?: \\d+| two| three| both)? (?:trips|journeys|runs|rides|days|times|flights)(?: in total| altogether)?\\?', 問)
    if not mq:
        return None
    v = sum(次們) * cap
    if v.denominator != 1:
        return None
    return _ok(v, 步 + [f'所求：Σ F×容量＝{_數字(v)}'])
_序數 = '(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|last)'

def 分段計價(q):
    q = _正二(q)
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    段們, 步, 人 = ([], [], _人())
    for s in 句:
        s0 = s.rstrip('.')
        m = re.fullmatch(f'(?:For |On |During )?[Tt]he ((?:first|next|last|following) (\\d+) (?:days|nights)|({_序數}(?:(?:,? and |, ){_序數})+) (?:days|nights)|{_序數} (?:day|night)),? ({_主}) (?:stays?|stayed|sleeps?|slept|rents?|rented|lives?|lived) (?:in|at) (?:an? |the |his |her )?([a-z][a-z \\-]*?)(?:,? (.*))?', s0)
        if not m:
            if re.search('\\d|\\$', s0):
                _除錯('分段計價', s0)
                return None
            continue
        if not 人.綁(m.group(4)):
            return None
        天 = _值(m.group(2)) if m.group(2) else len(re.findall(_序數, m.group(3))) if m.group(3) else 1
        尾 = m.group(6) or ''
        ms = re.search('shares? (?:the )?(?:expenses|costs?|bill|rent|price) with (\\d+) (?:of (?:his|her|their) )?(?:friends|brothers|sisters|cousins|people|others|roommates)', 尾)
        mp = re.search(f'(?:is|are|was|were|gets?|got) charged {_錢}( total)? (?:per|a|each) (?:night|day)|(?:pays?|paid|costs?) {_錢}( total)? (?:per|a|each) (?:night|day)', 尾)
        if not mp:
            return None
        價 = _值(mp.group(1) or mp.group(3))
        if not ms and re.search('\\b(?:shares?|split|splits|together with|with (?:his|her) friends)\\b', 尾):
            return None
        分 = int(ms.group(1)) + 1 if ms else 1
        if ms and (not re.search('\\bthey\\b', 尾[ms.end():])):
            return None
        段們.append((天, 價, 分, m.group(5)))
        步.append(f'短句：{_數字(天)} 天 在 {m.group(5)}，每晚 {_數字(價)}' + (f'（整組，{分} 人分攤）' if 分 > 1 else ''))
    if not 段們:
        return None
    m = re.fullmatch(f'How much (?:money )?did ({_主}) (?:spend|pay)(?: on (?:lodging|accommodation|accommodations|rent|housing|the trip))?(?: in total| in all| altogether)?\\?', 問)
    if m:
        if not 人.綁(m.group(1)):
            return None
        v = sum((天 * 價 / 分 for 天, 價, 分, _ in 段們))
        return _ok(v, 步 + ['所求：本人＝Σ 天數×每晚（分攤段÷人數）'])
    m = re.fullmatch(f'How much (?:money )?did (?:they|({_名}) and (?:his|her) friends) (?:spend|pay) (?:in total |altogether )?(?:on|for) the ([a-z][a-z \\-]*?)(?: in total| altogether)?\\?', 問)
    if m:
        段 = [x for x in 段們 if _頭(x[3]) == _頭(m.group(2)) and x[2] > 1]
        if len(段) != 1:
            return None
        天, 價, 分, _ = 段[0]
        return _ok(天 * 價, 步 + [f'所求：整組總額＝{_數字(天)}×{_數字(價)}（問總額，不除人數）'])
    return None
_動名 = {'selling': 'sold', 'giving': 'gave', 'eating': 'ate', 'losing': 'lost', 'spending': 'spent', 'buying': 'bought', 'using': 'used', 'sending': 'sent', 'donating': 'donated', 'finding': 'found', 'getting': 'got', 'receiving': 'received', 'picking': 'picked', 'drinking': 'drank', 'breaking': 'broke', 'deleting': 'deleted', 'throwing': 'threw', 'removing': 'removed', 'trading': 'traded', 'collecting': 'collected', 'catching': 'caught', 'winning': 'won'}
_失詞 = '(?:sold|sells|gave away|gives away|gave|gives|ate|eats|lost|loses|spent|spends|used|uses|sent away|sent|sends|donated|donates|drank|drinks|broke|breaks|threw away|throws away|threw|let go|lets go|released|releases|mailed|gave out|deleted|deletes|removed|removes)'
_得詞 = '(?:bought|buys|found|finds|got|gets|received|receives|picked|picks|collected|collects|caught|catches|made|makes|baked|bakes|won|wins|earned|earns|was given|is given|added|adds)'
_起詞 = '(?:had|has|have|had caught|had collected|had made|had bought|bought|got|caught|grew|made|collected|picked|baked|received|started with|starts with)'

def 反推帳(q):
    q = _正二(q)
    q = re.sub('(\\d[\\d,]* |[Hh]ow many |\\bsome )([A-Z][a-z]+)\\b', lambda m: m.group(1) + m.group(2).lower(), q)
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問前(問)
    句 = list(句) + ([條 + '.'] if 條 else [])
    句 = [re.sub('^If ', '', s) for s in 句]
    人, 物 = (_人(), None)
    後態 = set()
    起動 = 事動 = None
    c, k, 終 = (Fraction(0), Fraction(0), None)
    未知 = None
    步 = []
    有起 = False

    def 綁物(x):
        nonlocal 物
        if not x or re.fullmatch('(?:them|it|of them|ones?|more|of the [a-z ]+|the [a-z ]+)', x):
            return True if 物 or not x or x in ('them', 'it', 'of them', 'ones', 'one', 'more') else 物 is not None
        h = _頭(_物名(x))
        if 物 is None:
            物 = h
            return True
        return h == 物
    for s in 句:
        s = s.rstrip('.')
        m = re.match(f'After ([a-z]+ing) (.+?),? ({_主}|there) (.+)$', s)
        if m and m.group(1) in _動名:
            主 = m.group(3) if m.group(3) != 'there' else 人.S if 人.S and re.fullmatch(_名, 人.S) and (人.S.split()[0] not in ('A', 'The')) else 'They'
            子們 = [f'{主} {_動名[m.group(1)]} {m.group(2)}', f'{m.group(3)} {m.group(4)}']
            後態.add(子們[1])
        else:
            m = re.match(f'After (some|\\d[\\d,]*) (left|died|were eaten|were sold|flew away|ran away)\\b,? ({_主}|there) (.+)$', s)
            if m:
                子們 = [f'{m.group(1)} {m.group(2)}', f'{m.group(3)} {m.group(4)}']
                後態.add(子們[1])
            else:
                子們 = _子句(s)
        for x in 子們:
            後 = x in 後態
            x = re.sub('^(?:now|then|still|also|later|during the party|so) ', '', x, flags=re.I)
            x = re.sub('\\b(?:now|still|then|also) ', '', x)
            m = re.fullmatch(f'({_主}) (?:has|had|have|was left with|is left with|ended up with|ends up with) ({_量X}) ?([a-z][a-z \\-]*?)? (?:left|remaining|left over)(?: [a-z ]*)?', x) or re.fullmatch(f'({_主}) (?:was left with|is left with|ended up with|ends up with) ({_量X}) ?([a-z][a-z \\-]*?)?(?: [a-z ]*)?', x) or (re.fullmatch(f'({_主}) (?:has|had|have) ({_量X}) ?([a-z][a-z \\-]*?)?', x) if 後 else None)
            if m:
                if not 人.綁(m.group(1)) or not 綁物(m.group(3)) or 終 is not None:
                    return None
                終 = _值(m.group(2))
                步.append(f'短句：終態 剩 {m.group(2)}')
                continue
            m = re.fullmatch(f'(?:there (?:were|are|was) )?({_量X}) ?([a-z][a-z \\-]*?)? (?:were|are|was|is) (?:left|remaining|left over)(?: [a-z ]*)?|there (?:were|are) ({_量X}) ?([a-z][a-z \\-]*?)? left(?: [a-z ]*)?', x, re.I)
            if m:
                if not 綁物(m.group(2) or m.group(4)) or 終 is not None:
                    return None
                終 = _值(m.group(1) or m.group(3))
                步.append(f'短句：終態 剩 {終}')
                continue
            m = re.fullmatch(f'({_主}|(?:A|The) [a-z]+(?: [a-z]+){{0,2}}) {_起詞} (some|{_量X}) ([a-z][a-z \\-]*?)(?: (?:in|on|at|for|from|to|of) [^\\d]*)?', x)
            mt = re.fullmatch(f'There (?:were|are|was|is) (some|{_量X}) ([a-z][a-z \\-]*?)(?: (?:in|on|at) [^\\d]*)?', x)
            if mt and (not 有起):
                if not 綁物(mt.group(2)):
                    return None
                有起 = True
                if mt.group(1) == 'some':
                    未知, k = ('起', k + 1)
                else:
                    c += _值(mt.group(1))
                步.append(f'短句：起點（場景）{mt.group(1)}')
                continue
            if m and (not 有起):
                if m.group(1).split()[0] not in ('A', 'The') and (not 人.綁(m.group(1))):
                    return None
                if m.group(1).split()[0] in ('A', 'The'):
                    人.S = 人.S or m.group(1)
                if not 綁物(m.group(3)):
                    return None
                有起 = True
                if m.group(2) == 'some':
                    if 未知:
                        return None
                    未知 = '起'
                    k += 1
                    起動 = re.search(f'\\b({_起詞}) some\\b', x).group(1).split()[-1]
                    步.append('短句：起點 some（未知 u）')
                else:
                    c += _值(m.group(2))
                    步.append(f'短句：起點 {m.group(2)}')
                continue
            m = re.fullmatch(f'({_主}) ({_失詞}|{_得詞}) (some|{_量X})(?: more)?(?: (?:of (?:them|the [a-z ]+|(?:his|her|their) [a-z ]+)|(?!(?:in|on|at|for|from|to|of|away|during|while|go)\\b)([a-z][a-z \\-]*?)))?(?: (?:go|away))?(?: (?:in|on|at|for|from|to|of|during|while|with|before|after) [^\\d]*)?', x) or re.fullmatch(f'(some|{_量X})(?: of them| ([a-z][a-z \\-]*?))? (left|died|quit|melted|broke|flew away|ran away|escaped|were (?:eaten|sold|lost|stolen|broken|given away)|disappeared)(?: [^\\d]*)?', x)
            if m:
                if m.re.pattern.startswith('(some'):
                    數, 名, 得 = (m.group(1), m.group(2), False)
                    動 = m.group(3)
                else:
                    if not 人.綁(m.group(1)):
                        return None
                    數, 名 = (m.group(3), m.group(4))
                    得 = bool(re.fullmatch(_得詞, m.group(2)))
                    動 = m.group(2)
                if 數 == 'some':
                    事動 = 動
                if not 有起 or not 綁物(名) or 終 is not None:
                    return None
                if not 得 and os.environ.get('逐份受領舊帳守門', '1') != '0':
                    from 英文讀解 import 逐份受領尾
                    if 逐份受領尾(x):
                        return None
                sg = 1 if 得 else -1
                if 數 == 'some':
                    if 未知:
                        return None
                    未知 = '事'
                    k += sg
                    步.append(f"短句：{('得到' if 得 else '失去')} some（未知 u）")
                else:
                    c += sg * _值(數)
                    步.append(f"短句：{('得到' if 得 else '失去')} {數}")
                continue
            if _背景(x, '\\bsome\\b'):
                步.append(f'短句：背景：{x}')
                continue
            _除錯('反推帳', x)
            return None
    if 終 is None or not 有起 or 物 is None or re.search('\\b(?:more|fewer|less|than|each|times)\\b', 問):
        return None
    名X = '(?: ([a-z][a-z \\-]*?))?'
    if 未知 == '起':
        mq = re.fullmatch(f'How many{名X} (?:did|does) ({_主}) (?:originally |initially )?(have|get|grow|buy|catch|make|collect|pick|bake|start with|receive)(?: (?:at the start|at first|initially|originally|in the beginning|to begin with|before|for the party|for his birthday|for her birthday))?\\?', 問) or re.fullmatch(f'How many{名X} (?:were|was) there (?:at first|initially|originally|in the beginning|to begin with)\\?', 問)
        if mq and mq.re.groups >= 3 and (mq.group(3) not in ('have', 'start with')) and (not any((x.startswith('短句：起點') for x in 步))):
            return None
        if mq and mq.re.groups >= 3 and (mq.group(3) not in ('have', 'start with')) and 起動 and (起動[:3] != mq.group(3)[:3]) and (not (起動, mq.group(3)) in (('bought', 'buy'), ('caught', 'catch'), ('grew', 'grow'), ('made', 'make'), ('got', 'get'))):
            return None
    elif 未知 == '事':
        mq = re.fullmatch(f'How many{名X} (?:did|does) ({_主}|they|the [a-z]+) (sell|give away|give|eat|lose|spend|use|send away|send|donate|drink|break|throw away|let go|delete|remove|release)(?: (?:in|at|during|on|to) the [a-z ]+)?\\?', 問)
        if mq and 事動 and (事動[:3] != mq.group(3)[:3]) and ((事動, mq.group(3)) not in (('sold', 'sell'), ('gave', 'give'), ('ate', 'eat'), ('lost', 'lose'), ('spent', 'spend'), ('sent', 'send'), ('broke', 'break'), ('threw', 'throw away'), ('drank', 'drink'), ('gave away', 'give away'))):
            return None
    else:
        return None
    if not mq or not 綁物(mq.group(1)):
        return None
    if mq.re.groups >= 2 and mq.group(2) and (mq.group(2).split()[0] not in ('the', 'they')) and (not 人.綁(mq.group(2))):
        return None
    if k == 0:
        return None
    u = (終 - c) / k
    if u < 0 or u.denominator != 1:
        return None
    return _ok(u, 步 + [f'所求：常數 {_數字(c)}＋係 {_數字(k)}×u＝終 {_數字(終)} → u＝{_數字(u)}'])
_失動 = 'ate|eats|eat|eaten|lost|loses|lose|broke|breaks|break|spilled|spills|spilt|dropped|drops|threw away|throws away|threw out|throws out|gave away|gives away|gave out|gives out|handed out|hands out|gave|gives|sold|sells|used|uses|use|donated|donates|drank|drinks|burned|burnt|burns|popped|pops|ruined|ruins|destroyed|destroys|wasted|wastes|sent|sends|mailed|mails|returned|returns|lent|lends|cracked|cracks|smashed|smashes|crushed|crushes|tore|tears|ripped|rips|killed|kills|removed|removes|took out|takes out|took away|takes away|gave back|gives back|fed|feeds|delivered|delivers|spent|spends|cut down|cuts down|picked off|pulled out|pulls out|consumed|consumes'
_得動 = 'has|had|have|bought|buys|buy|brought|brings|started with|starts with|had won|has won|had collected|has collected|picked up|picks up|picked|picks|collected|collects|baked|bakes|made|makes|caught|catches|grew|grows|got|gets|received|receives|found|finds|harvested|harvests|owns|owned|gathered|gathers|won|wins|saved|saves|cooked|cooks|knitted|knits|painted|paints|wrote|writes|bakes|baked|earned|earns|added|adds|borrowed|borrows|ordered|orders'
_被失 = '(?:were|was|got|are|is|have been|had been|has been|get) (?:broken|stolen|eaten|lost|spoiled|ruined|destroyed|damaged|sold|used|used up|given away|thrown away|thrown out|popped|crushed|burned|burnt|cracked|rotten|spilled|wasted|taken|returned|donated|killed|removed|knocked over|blown away|eaten up)|broke|died|melted|evaporated|rotted|spoiled|popped|burst|wilted|leaked|fell off|fell out|fell down|flew away|ran away|escaped|went bad|went missing|disappeared|got lost|got broken|dried up|fell'
_量X = '(?:\\d[\\d,]*(?:\\.\\d+)?)'
_容 = '(?:bags?|boxes|box|packs?|packets?|bottles?|cans?|jars?|cartons?|pieces?|sets?|loaves|loaf|slices?|cups?|bunches|bunch|dozens?|baskets?|buckets?|crates?|trays?|bowls?|pounds?|kilograms?|grams?|ounces?|liters?|gallons?|sheets?|rolls?|reams?|pairs?|groups?|stacks?|piles?|bundles?)'

def _展列(c):
    m = re.fullmatch('(.*?\\b(?:has|had|have|got|gets|bought|buys|found|finds|picked|picks|collected|collects|received|receives|baked|bakes|made|makes|were|are|was|is) )(?:an? (?:box|bag|basket|pack|set|collection) of )?(\\d[\\d,]* [a-z][a-z \\-]*?(?:, \\d[\\d,]* [a-z][a-z \\-]*?)*,? and \\d[\\d,]* [a-z][a-z \\-]*?)( (?:in|on|at|for|from) [^\\d]*)?', c)
    if not m:
        return [c]
    項 = re.split(',? and |, ', m.group(2))
    return [f"{m.group(1)}{x}{m.group(3) or ''}" for x in 項]
_地介 = '(?:along|near|by|beside|behind|under|underneath|beneath|around|across|outside|inside|next to|close to|over|above|below|among|between|alongside|throughout|off)'

def _物名(x):
    if _七開():
        x = re.sub(f'^{_地介}\\b.*', '', x.strip().lower()).strip()
    x = re.sub('^(?:the|her|his|their|its|new|more|other|extra|of) ', '', x.strip().lower())
    x = re.sub('^(?:new|more|extra) ', '', x)
    return _物鍵(x) if x else ''

def 物品帳(q):
    q = _正二(q)
    q = re.sub('(\\d[\\d,]* |[Hh]ow many |[Hh]ow much )([A-Z][a-z]+)\\b', lambda m: m.group(1) + m.group(2).lower(), q)
    if os.environ.get('使用者規則十四') != '0' and re.search('\\b(?:half|third|quarter|fourth|\\d+%|\\d+/\\d+|all) of (?:the|his|her|their) [a-z]+s and (?:the |his |her |their )?[a-z]+s\\b(?! [a-z]+ \\d)', q):
        return None
    if os.environ.get('物品帳比較讓位', '1') != '0' and re.search('(?i)\\b\\d+(?:\\.\\d+)? (?:[a-z]+ ){0,3}?(?:more|fewer|less)\\b[^.?]*\\bthan\\b|\\b(?:twice|half|three times|double) as (?:many|much)\\b', q):
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問前(問)
    句 = list(句) + ([條 + '.'] if 條 else [])
    句 = [re.sub('^If ', '', s) for s in 句]
    人 = _人()
    帳 = {}
    容器 = None
    前物 = None
    步 = []
    有失 = False

    def 找物(x):
        if not x or re.fullmatch('(?:them|it|those|these|the rest|the remaining ones|the others|of them)', x.strip()):
            return 前物
        k = _物名(x)
        for kk in 帳:
            if kk == k or (_頭(kk) == _頭(k) and (len(kk.split()) == 1 or len(k.split()) == 1 or kk.split()[-3:] == k.split()[-3:])):
                return kk
        return None
    用量 = {}
    來訪 = set()
    for s in 句:
        每天 = bool(re.match('(?:Every|Each) day, ', s))
        s = re.sub('^(?:Every|Each) day, ', '', s)
        子們 = [y for x in _子句(s) for y in _展列(x)]
        多列 = len(子們) > len(_子句(s))
        for c in 子們:
            if 多列 and re.search('\\b(?:of them|them|it)\\b', c):
                return None
            c = re.sub('^(?:then|also|only|still) ', '', c)
            c = re.sub('\\b(?:accidentally|immediately|quickly|later|then|also|unfortunately|finally|eventually) ', '', c)
            m = re.fullmatch(f'It takes ({_量X}) ([a-z][a-z \\-]*?) to (cover|make|fill|feed|bake|decorate|frost|top|build) (?:1|one|a|an|each) ([a-z][a-z \\-]*?)', c) or re.fullmatch(f'(?:One|A|An|Each) ([a-z][a-z \\-]*?) (?:needs|requires|uses|takes) ({_量X}) ([a-z][a-z \\-]*?)', c)
            if m:
                if c.startswith('It'):
                    用量[_頭(m.group(4))] = (_物名(m.group(2)), _值(m.group(1)), m.group(3))
                else:
                    用量[_頭(m.group(1))] = (_物名(m.group(3)), _值(m.group(2)), None)
                步.append(f'短句：用量 {c}')
                continue
            if 每天 and re.search('\\d', c):
                c2 = re.sub(f' for ({_量X}) days$', ' daily for \\1 days', c)
                if c2 == c:
                    return None
                c = c2
            m = re.fullmatch(f'There (?:are|were|is|was) ({_量X}) ([a-z][a-z \\-]*?)(?: [a-z]+ing(?: [a-z]+)?)?(?: (?:in|on|at|near) (?:the|a|an|his|her|their) ([a-z][a-z \\-]*?))?(?: initially| at first| originally)?', c) or re.fullmatch(f'(?:The|A|An|His|Her|Their)(?: new)? ([a-z][a-z \\-]*?)(?: of [a-z]+)? (?:has|had|contains|contained|holds|held|is filled with|was filled with) ({_量X}) ([a-z][a-z \\-]*?)(?: in it| inside)?', c)
            if m:
                if c.startswith('There'):
                    n, x, C = (m.group(1), m.group(2), m.group(3))
                else:
                    C, n, x = (m.group(1), m.group(2), m.group(3))
                k = _物名(x)
                if k in 帳 or (容器 and C and (_頭(C) != _頭(容器))):
                    return None
                容器 = C or 容器
                帳[k] = _值(n)
                前物 = k
                步.append(f'短句：起點 {k}＝{n}' + (f'（在 {C}）' if C else ''))
                continue
            m = re.fullmatch(f'({_量X}) ([a-z][a-z \\-]*?) (?:were|was|are|had been|have been) (?:served|baked|made|bought|delivered|brought|prepared|cooked|ordered|picked|planted|placed|put|packed|donated|collected|set out|laid out)( [^\\d]*)?', c)
            if m and (not re.search('\\b(?:each|per|every)\\b', m.group(3) or '')):
                k = _物名(m.group(2))
                if k in 帳:
                    return None
                帳[k] = _值(m.group(1))
                前物 = k
                步.append(f'短句：起點（被動）{k}＝{m.group(1)}')
                continue
            m = re.fullmatch(f'(?:[Ee]ach of (?:the |her |his |their )?({_量X}) ([a-z][a-z \\-]*?)|({_量X}) ([a-z][a-z \\-]*?) each) ({_失動}|took|takes|got|gets|received|receives) ({_量X})(?: ([a-z][a-z \\-]*?))?(?: each)?', c)
            if m:
                N = _值(m.group(1) or m.group(3))
                k = 找物(m.group(7))
                if k is None or (m.group(7) and _頭(_物名(m.group(7))) != _頭(k)):
                    return None
                v = N * _值(m.group(6))
                帳[k] -= v
                有失 = True
                前物 = k
                步.append(f'短句：each 倒裝：{_數字(N)} 個 {m.group(2) or m.group(4)} 每個 {m.group(5)} {m.group(6)} → −{_數字(v)}')
                continue
            m = re.fullmatch(f"({_名}) (?:took|takes|stole|steals|borrowed|borrows|ate|eats|grabbed|grabs|removed|removes) (?:another )?({_量X})(?: more)?(?: of (them|(?:his|her|their|{_名}'s) [a-z][a-z \\-]*?)| (?!from )([a-z][a-z \\-]*?))?(?: from (him|her|them|{_名}))?", c)
            if m and 人.S and (m.group(1) != 人.S) and (m.group(5) or m.group(3)):
                if m.group(5) and (not 人.綁(m.group(5))):
                    return None
                k = 找物(m.group(3) if m.group(3) and m.group(3) != 'them' else m.group(4))
                if k is None or (m.group(4) and _頭(_物名(m.group(4))) != _頭(k)):
                    return None
                帳[k] -= _值(m.group(2))
                有失 = True
                前物 = k
                步.append(f'短句：{m.group(1)} 從主角拿走 {k} −{m.group(2)}')
                continue
            if _四開():
                mp = re.search(f'\\b({_量X}) ({_容}) of ({_量X}) ([a-z][a-z \\-]*?)(?=$| (?:from|at|in|on|for|to|into|with)\\b)', c)
                if mp:
                    步.append(f'短句：{mp.group(1)} {mp.group(2)}×每個 {mp.group(3)}＝{_數字(_值(mp.group(1)) * _值(mp.group(3)))} {mp.group(4)}（包數、每包件數分開）')
                    c = c[:mp.start()] + _數字(_值(mp.group(1)) * _值(mp.group(3))) + ' ' + mp.group(4) + c[mp.end():]
                else:
                    mp = re.search(f'\\b({_量X}) ({_容}) of ([a-z][a-z \\-]*?) with ({_量X}) [a-z][a-z \\-]*? in each [a-z]+$', c)
                    if mp:
                        步.append(f'短句：{mp.group(1)} {mp.group(2)}×每個 {mp.group(4)}（包數、每包件數分開）')
                        c = c[:mp.start()] + _數字(_值(mp.group(1)) * _值(mp.group(4))) + ' ' + mp.group(3)
                    else:
                        mp = re.search(f'\\b{_量X} {_容} of ([a-z][a-z\\-]*)', c)
                        if mp and re.fullmatch(f'({_主}) (?:{_得動}) .*', c) and (any((_頭(k) == _頭(mp.group(1)) and ' of ' not in k for k in 帳)) or re.search(f'\\bHow many {mp.group(1)}\\b', 問)):
                            return None
            m = re.fullmatch(f"({_主}) (?:{_得動}) (?:a total of |another |an additional |an? (?:box|bag|pack|jar|carton|basket|bucket|crate|bunch|bottle|can|packet|set) of )?({_量X})(?: more)? ((?:{_容} of )?[a-z][a-z \\-]*?)(?: (daily|every day|each day|a day|per day) for (?:the (?:next )?(?:whole |entire )?)?(?:(\\d+) days|month of [A-Z][a-z]+, which has (\\d+) days))?(?: (?:from|at|in|on|for|to|into|with|{(_地介 if _七開() else 'at')}) [^\\d]*)?", c)
            if m:
                if not 人.綁(m.group(1)):
                    return None
                if re.search('\\b(?:half|thirds?|quarters?|fourths?|fifths?|rest|remaining)\\b|\\b(?:after|before|while|when) [a-z]+ing\\b', m.group(3)):
                    return None
                v = _值(m.group(2))
                if m.group(4):
                    v *= _值(m.group(5) or m.group(6))
                elif re.search('\\b(?:each|every|per|a day|a week|daily|weekly)\\b', c):
                    return None
                x = re.sub('(?: the (?:next|following|same|previous) [a-z]+| (?:today|yesterday|tomorrow|later|again))$', '', ' ' + m.group(3)).strip()
                x = re.sub(f"^(?:at|from|in|on|for|to|into|with|during|while|{(_地介 if _七開() else 'at')})\\b.*", '', x)
                if re.fullmatch('(?:the (?:next|following|same|previous) [a-z]+|(?:new |more )?ones?|more|)', x):
                    if 前物 is None:
                        return None
                    k = 前物
                else:
                    k = 找物(x) or _物名(x)
                帳[k] = 帳.get(k, 0) + v
                前物 = k
                步.append(f'短句：得到 {k} +{_數字(v)}' + (f'（每天 {m.group(2)}×{m.group(5) or m.group(6)} 天）' if m.group(4) else ''))
                continue
            m = re.fullmatch(f"(?:({_名})'s |(?:[Hh]is|[Hh]er|[Tt]heir) )?(?:{_親}|({_名})) (?:also )?(?:gave|gives|sent|sends|handed|hands) (him|her|them|{_名}) (?:another |an additional )?({_量X})(?: more)? ([a-z][a-z \\-]*?)(?: [^\\d]*)?", c)
            if m:
                if m.group(1) and (not 人.綁(m.group(1))) or not 人.綁(m.group(3)) or (m.group(2) and m.group(2) == 人.S):
                    return None
                k = 找物(m.group(5)) or _物名(m.group(5))
                帳[k] = 帳.get(k, 0) + _值(m.group(4))
                前物 = k
                步.append(f'短句：別人給 {k} +{m.group(4)}')
                continue
            m = re.fullmatch(f'({_主}) (?:{_失動}) (?:(?:{_名}|him|her|them) )?(?:another |an additional )?({_量X})(?: more)?(?: of (them|it|the [a-z][a-z \\-]*?|(?:his|her|their) [a-z][a-z \\-]*?)| (?!(?:to|from|with|for|on|in|into|at|away|during|while|because|after|before) )((?:{_容} of )?[a-z][a-z \\-]*?))?(?: (?P<尾>(?:to|with|for|on|in|into|at|from|away|during|while|because|after|before) [^\\d,]*))?', c)
            if m:
                if os.environ.get('逐份受領舊帳守門', '1') != '0' and (m.group('尾') or '').startswith('to '):
                    from 英文讀解 import 逐份受領尾
                    if 逐份受領尾(m.group('尾')):
                        return None
                if not 人.綁(m.group(1)) and (not (m.group(3) or m.group(1) in 來訪)):
                    return None
                k = 找物(m.group(3) or m.group(4))
                if k is None:
                    _除錯('物品帳 失物', c)
                    return None
                帳[k] -= _值(m.group(2))
                有失 = True
                前物 = k
                步.append(f'短句：完蛋／消耗 {k} −{m.group(2)}')
                continue
            m = re.fullmatch(f'({_主}) (?:{_失動}) (?:another )?{_分RX} of (them|it|the [a-z][a-z \\-]*?|(?:his|her|their) [a-z][a-z \\-]*?|what (?:is|was) left|the rest|the remaining(?: [a-z]+)?)(?: (?P<尾>(?:to|with|for|on|in|into|at|from|away|during|while|because|after|before) [^\\d,]*))?', c)
            if m:
                if os.environ.get('逐份受領舊帳守門', '1') != '0' and (m.group('尾') or '').startswith('to '):
                    from 英文讀解 import 逐份受領尾
                    if 逐份受領尾(m.group('尾')):
                        return None
                if not 人.綁(m.group(1)):
                    return None
                ref = m.group(3)
                k = 前物 if re.match('what|the rest|the remaining', ref) else 找物(ref)
                f = _分(m.group(2))
                if k is None or f is None or f > 1:
                    return None
                v = 帳[k] * f
                帳[k] -= v
                有失 = True
                前物 = k
                步.append(f'短句：完蛋／消耗 {m.group(2)} of 當下 {k} → −{_數字(v) or v}')
                continue
            m = re.fullmatch(f'(?:([Aa]nother )?({_量X})|(?i:{_分RX})|([Aa]ll)) (?:of(them|the [a-z][a-z \\-]*?|(?:his|her|their) [a-z][a-z \\-]*?)|([a-z][a-z \\-]*?))? (?:{_被失})(?: [^\\d]*)?', c)
            if m:
                k = 找物(m.group(5) or m.group(6))
                if k is None:
                    _除錯('物品帳 被動', c)
                    return None
                if m.group(2):
                    v = _值(m.group(2))
                else:
                    f = Fraction(1) if m.group(4) else _分(m.group(3))
                    if f is None or f > 1:
                        return None
                    v = 帳[k] * f
                帳[k] -= v
                有失 = True
                前物 = k
                步.append(f'短句：完蛋（被動）{k} −{_數字(v) or v}')
                continue
            if not re.search('\\d|\\b(?:half|third|quarter|fourth|fifth|all|rest|remaining|twice|double|triple)\\b', c, re.I):
                if re.search('\\b(?:some|several|a few|many|more)\\b', c, re.I):
                    return None
                mv = re.fullmatch(f'({_名}) (?:comes|came) over|({_名}) (?:visits|visited|stops by|stopped by)(?: [a-z ]+)?', c)
                if mv:
                    來訪.add(mv.group(1) or mv.group(2))
                步.append(f'短句：背景（沒有量）：{c}')
                continue
            _除錯('物品帳', c)
            return None
    if not 帳 or not 有失:
        return None
    mq = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:does|did|will|would|do) (?:{_主}) (?:need|have to buy|need to buy|have to use|use|need to use)(?: to buy)? to (cover|make|fill|feed|bake|decorate|frost|top|build) (?:the remaining|the rest of the|the|all the|all|these|those|all of the|her|his|their) ([a-z][a-z \\-]*?)\\?', 問)
    if mq:
        if not 人.綁(re.search(f'(?:does|did|will|would|do) ({_主}) ', 問).group(1)):
            return None
        k = 找物(mq.group(3))
        u = 用量.get(_頭(mq.group(3)))
        if k is None or not u or _頭(u[0]) != _頭(_物名(mq.group(1))) or (u[2] and u[2] != mq.group(2)) or (帳[k] < 0):
            return None
        v = 帳[k] * u[1]
        return _ok(v, 步 + [f'所求：剩 {k} {_數字(帳[k])}×每個 {_數字(u[1])} {u[0]}＝{_數字(v) or v}'])
    mq = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:are|were|is|was|will be|would be) (?:left|remaining|still there|there now|still left|left over|there)(?: (?:in|on) (?:the|his|her|their) ([a-z][a-z \\-]*?))?(?: now| in the end| at the end| in all)?\\?', 問) or re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:remain|remained|are still in|still remain)(?: (?:in|on) (?:the|his|her|their) ([a-z][a-z \\-]*?))?(?: now)?\\?', 問) or re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:does|did|will|would|do) (?:{_主}) (?:have|still have|have left|now have)(?: left| now| remaining| in all| in total| altogether| then)?(?: (?:in|on) (?:the|his|her|their) ([a-z][a-z \\-]*?))?(?: (?:by|at) the end of [a-z \\-A-Z]+| now| after [^?\\d]*)?\\?', 問)
    if not mq:
        mq2 = re.fullmatch(f'How many (?:are|were) (?:left|remaining)\\?|How many (?:does|did) (?:{_主}) have (?:left|now)\\?', 問)
        if not mq2 or len(帳) != 1:
            return None
        k = next(iter(帳))
    else:
        m主 = re.search(f'(?:does|did|will|would|do) ({_主}) ', 問)
        if m主 and m主.group(1).lower() not in _代詞 and (人.S is None):
            return None
        if m主 and (not 人.綁(m主.group(1))):
            return None
        k = 找物(mq.group(1))
        if k is None or _頭(_物名(mq.group(1))) != _頭(k):
            return None
        if sum((1 for kk in 帳 if _頭(kk) == _頭(k))) > 1 and _物名(mq.group(1)) not in 帳:
            return None
        if mq.group(2) and (not 容器 or _頭(mq.group(2)) != _頭(容器)):
            return None
    v = 帳[k]
    if v < 0:
        return None
    if len(帳) == 1:
        __import__('事實旁路').吐表(q, '使用者規則一:物品族', lambda: _物品帳鏈表(步, k, v))
    return _ok(v, 步 + [f'所求：剩 {k}＝{_數字(v) or v}'])

def _物品帳鏈表(步, k, v):
    import 事實旁路 as 旁
    鏈 = []
    for x in 步:
        if x.startswith('短句：背景'):
            continue
        m = re.fullmatch('短句：起點 (.+?)＝([\\d./]+)', x)
        if m and (not 鏈) and (m.group(1) == k):
            鏈.append(f'起點＝{m.group(2)} {k}')
            continue
        m = re.fullmatch('短句：(?:得到|別人給) (.+?) \\+([\\d./]+)', x)
        if m and (not 鏈) and (m.group(1) == k) and x.startswith('短句：得到'):
            鏈.append(f'起點＝{m.group(2)} {k}')
            continue
        if m and 鏈 and (m.group(1) == k):
            鏈.append(f'＋ {m.group(2)}')
            continue
        m = re.fullmatch('短句：(?:完蛋／消耗|完蛋（被動）|.+? 從主角拿走) (.+?) −([\\d./]+)', x)
        if m and 鏈 and (m.group(1) == k):
            鏈.append(f'− {m.group(2)}')
            continue
        return None
    if len(鏈) < 2:
        return None
    表 = 旁.帳鏈表(鏈, '使用者規則一:物品族')
    import 因果模擬 as CS
    r = CS.模擬(表)[0]
    return 表 if r.get('判') == '答' and Fraction(r['值']) == Fraction(v) else None

def _分數詞(s):
    s = s.lower().strip()
    s = re.sub('(\\d+/\\d+)(?:rds?|ths?|nds?|sts?)\\b', '\\1', s)
    if s in ('an eighth', 'one eighth', '1 eighth'):
        return Fraction(1, 8)
    m = re.fullmatch('(?:an?|one|1) (half|third|fourth|quarter|fifth|sixth|seventh|eighth|ninth|tenth)', s)
    序 = {'half': 2, 'third': 3, 'fourth': 4, 'quarter': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
    if m:
        return Fraction(1, 序[m.group(1)])
    return _分(s)
_分數RX = '(\\d+/\\d+(?:rds?|ths?|nds?|sts?)?|\\d+(?:\\.\\d+)?%|an? (?:half|third|fourth|quarter|fifth|sixth|seventh|eighth|ninth|tenth)|one (?:half|third|fourth|quarter|fifth|sixth|seventh|eighth|ninth|tenth)|half|two thirds|three quarters)'

def 各取合計(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    群, 單, 物, 步 = ([], None, None, [])
    群名 = []
    動詞 = '(?:get|gets|eat|eats|need|needs|receive|receives|drink|drinks|take|takes|require|requires|use|uses|weigh|weighs|cost|costs|have|has|hold|holds|carry|carries|make|makes|earn|earns|read|reads|lay|lays)'
    for s in 句:
        s0 = re.sub('^(?:[A-Z][a-z]+|She|He|They) (?:has|have|had|owns|keeps|feeds|bought|buys) ', '', s.rstrip('.'))
        s0 = re.sub('^(?:Her|His|Their|The) ', '', s0)
        m = re.fullmatch(f'({_量X}|one|two|three|four|five|six|seven|eight|nine|ten|an?) ([A-Za-z][a-z \\-]*?)(?:,)? (?:which |who |that )?each {動詞} ({_量X}|one|an?|half an?|half) ([a-z]+)(?: of ([a-z][a-z \\-]*?))?', s0) or re.fullmatch(f'({_量X}|one|two|three|four|five|six|seven|eight|nine|ten|an?) ([A-Za-z][a-z \\-]*?) {動詞} ({_量X}|one|an?|half an?|half) ([a-z]+)(?: of ([a-z][a-z \\-]*?))? each', s0)
        if m:
            n = _數詞值(m.group(1)) if not re.fullmatch(_量X, m.group(1)) else _值(m.group(1))
            mv = m.group(3)
            v = Fraction(1, 2) if mv.startswith('half') else Fraction(1) if mv in ('one', 'a', 'an') else _值(mv)
            u = _單(m.group(4))
            if 單 and u != 單:
                return None
            單 = u
            if m.group(5):
                x = _頭(m.group(5))
                if 物 and x != 物:
                    return None
                物 = x
            群.append((n, v))
            群名.append(m.group(2))
            步.append(f'短句：each 倒裝：{_數字(n)} 個 {m.group(2)} 每個 {_數字(v) or v} {u} → {_數字(n * v) or n * v}')
            continue
        if _背景(s, '\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|each)\\b'):
            步.append(f'短句：背景：{s}')
            continue
        _除錯('各取合計', s)
        return None
    if len(群) < 2:
        return None
    mq = re.fullmatch(f'How (?:much|many) ([a-z][a-z \\-]*?) (?:does|do|did|will|would) (?:[A-Z][a-z]+|she|he|they) (?:have to |need to )?(?:give|feed|use|need|buy|serve|provide)(?: to)?(?: (?:her|his|their|the|all) [a-z][a-z \\-]*?)?(?: in total| altogether| in all| total| each day| every day| a day| per day)?\\?', 問) or re.fullmatch(f'How (?:much|many) ([a-z][a-z \\-]*?) (?:do|does|did|will) (?:they|the [a-z]+|all the [a-z]+) (?:get|eat|need|receive|drink|use)(?: in total| altogether| in all)?\\?', 問)
    if not mq:
        return None
    w = _頭(mq.group(1))
    if w != 單 and w != 物:
        return None
    if _四開():
        mg = re.search('\\b(?:to|for) (?:her|his|their|the|all the) ([a-z][a-z \\-]*?)(?: in total| altogether| in all| total| each day| every day| a day| per day)?\\?$', 問) or re.search('\\b(?:do|does|did|will) (?:the|all the) ([a-z][a-z \\-]*?) (?:get|eat|need|receive|drink|use)\\b', 問)
        if mg:
            中 = [i for i, g in enumerate(群名) if _頭(g) == _頭(mg.group(1))]
            if len(中) == 1:
                n, x = 群[中[0]]
                return _ok(n * x, 步 + [f'所求：問句點名 {群名[中[0]]} 那一群＝{_數字(n)}×{_數字(x) or x}＝{_數字(n * x) or n * x} {單}'])
            if len(中) > 1:
                return None
    v = sum((n * x for n, x in 群))
    return _ok(v, 步 + [f'所求：Σ 群數×每個＝{_數字(v) or v} {單}'])
_序 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'last': 99}

def 距離段(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    段 = {}
    K, 單, 步 = (None, None, [])
    點 = '(?:the )?(?:(first|second|third|fourth|fifth|sixth|last) (?:[a-z]+ )?(?:store|stop|station|house|shop|town|city|point|checkpoint|tree|gas station|place)?|his house|her house|their house|home|work|school|the office|([a-z]+) (?:store|stop|station))'

    def 點鍵(x):
        x = x.strip().lower()
        x = re.sub('^the ', '', x)
        m = re.match('(first|second|third|fourth|fifth|sixth|last)\\b', x)
        if m:
            return _序[m.group(1)]
        if re.match('(?:his|her|their) house|home', x):
            return 0
        if re.match('work|school|the office|office', x):
            return 100
        return None

    def 正段(a, b):
        A, B = (點鍵(a), 點鍵(b))
        if A is None or B is None or A == B:
            return None
        if K:
            A = K if A == 99 else A
            B = K if B == 99 else B
        return (min(A, B), max(A, B))
    for s in 句:
        s0 = s.rstrip('.')
        m = re.fullmatch(f'({_名}) (?:drives|drove|walks|walked|rides|rode|passes|passed|goes|went|runs|ran) (?:past|by) ({_量X}) ([a-z][a-z \\-]*?) on (?:his|her|their) way (?:to|from) (?:work|school|the office)', s0)
        if m:
            K = int(_值(m.group(2)))
            步.append(f'短句：路過 {K} 個 {m.group(3)} → 段數＝{K + 1}')
            continue
        m = re.fullmatch(f'The distance (?:between|from) (.+?) (?:and|to) (.+?) is ({_量X}) (miles|kilometers|km|meters|feet|blocks)', s0)
        if m:
            k = 正段(m.group(1), m.group(2))
            if not k or k in 段 or (單 and 單 != m.group(4)):
                return None
            單 = m.group(4)
            段[k] = _值(m.group(3))
            步.append(f'短句：距離({k[0]}→{k[1]})＝{m.group(3)}')
            continue
        m = re.fullmatch(f'The distance (?:between|from) (.+?) (?:and|to) (.+?) is {_分數RX} (longer|shorter|more|less|farther|further) than (?:the distance (?:between|from) )?(.+)', s0)
        if m:
            k = 正段(m.group(1), m.group(2))
            f = _分數詞(m.group(3))
            ref = m.group(5)
            mr = re.fullmatch('(?:the )?first (?:two|2) [a-z]+', ref)
            if mr:
                rk = (1, 2)
            else:
                mr = re.fullmatch('(.+?) (?:and|to) (.+)', ref)
                rk = 正段(mr.group(1), mr.group(2)) if mr else None
            if not k or k in 段 or f is None or (rk not in 段):
                return None
            v = 段[rk] * (1 + f) if m.group(4) in ('longer', 'more', 'farther', 'further') else 段[rk] * (1 - f)
            段[k] = v
            步.append(f"短句：距離({k[0]}→{k[1]})＝{_數字(段[rk])}×(1{('＋' if v > 段[rk] else '−')}{f})＝{_數字(v) or v}（分數倍的多出）")
            continue
        m = re.fullmatch(f'The distance (?:between|from) (.+?) (?:and|to) (.+?) and (?:the distance (?:between|from) )?(?:the )?(.+?) (?:and|to) (.+?) (?:is|are) the same, ({_量X}) (miles|kilometers|km|meters|feet|blocks)', s0)
        if m:
            k1, k2 = (正段(m.group(1), m.group(2)), 正段(m.group(3), m.group(4)))
            if not k1 or not k2 or k1 in 段 or (k2 in 段) or (單 and 單 != m.group(6)):
                return None
            單 = m.group(6)
            段[k1] = 段[k2] = _值(m.group(5))
            步.append(f'短句：兩段共用同一個值：({k1[0]}→{k1[1]})＝({k2[0]}→{k2[1]})＝{m.group(5)}')
            continue
        _除錯('距離段', s0)
        return None
    if not 段 or not 單:
        return None
    mq = re.fullmatch(f"How (?:long|far)(?: in {單})? is ({_名})'s (?:commute|trip|drive|walk|ride)(?: to (?:work|school))?(?:,? in {單})?\\?", 問) or re.fullmatch(f'How (?:many {單}|far) (?:does|did) ({_名}|he|she) (?:drive|travel|walk|ride|commute)(?: to (?:work|school))?(?: in total| altogether)?\\?', 問)
    if not mq:
        return None
    if K is not None:
        需 = {(0, 1)} | {(i, i + 1) for i in range(1, K)} | {(K, 100)}
        if set(段) != 需:
            return None
    v = sum(段.values())
    return _ok(v, 步 + [f'所求：各段相加＝{_數字(v) or v} {單}'])

def 頻率覆蓋(q):
    p = _拆(q)
    if not p or len(p[0]) != 1:
        return None
    句, 問 = p
    s = 句[0].rstrip('.')
    m = re.fullmatch(f'(.*?)\\b(?:spends?|spent|uses?|used) ({_量X}) (minutes|hours) (?:each|every|a|per) day ([a-z]+ing)(?: (?:on |the )?([a-z][a-z \\-]*))?', s)
    if not m:
        return None
    前 = re.sub('\\b(?:1[89]|20)\\d\\d\\b', '', m.group(1))
    前 = re.sub('\\b\\d+\\s*[–\\-]\\s*\\d+ years? old\\b', '', 前)
    if re.search('\\d', 前):
        return None
    n, u, 動, 物 = (_值(m.group(2)), m.group(3), m.group(4), m.group(5) or '')
    mq = re.fullmatch(f'How many (minutes|hours) (?:do|does|did|will|would) (?:these |the |those )?[a-z][a-z \\-]*? ([a-z]+) ([a-z][a-z \\-]*?) in ({_量X}) weeks? if (?:they|he|she) (?:are|is) (?:only )?(?:allowed|able|permitted) to ([a-z]+) ([a-z][a-z \\-]*?) ({_量X}) days (?:a|per|each) week\\?', 問)
    if not mq:
        return None
    if not 動.startswith(mq.group(2)[:4]) or not 動.startswith(mq.group(5)[:4]) or (物 and (mq.group(3) != 物 or mq.group(6) != 物)):
        return None
    W, K = (_值(mq.group(4)), _值(mq.group(7)))
    if K > 7:
        return None
    tot = n * K * W
    v = 換算(tot, u, mq.group(1))
    if v is None:
        return None
    return _ok(v, [f'短句：每天 {_數字(n)} {u} {動} {物}', f'短句：頻率假設 {_數字(K)} days a week 蓋掉 each day；{_數字(W)} 週', f'所求：{_數字(n)}×{_數字(K)}×{_數字(W)}＝{_數字(tot)} {u} → {_數字(v) or v} {mq.group(1)}'])

def 持續事件(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    總, 單, 率, 步 = (None, None, None, [])
    for s in 句:
        s0 = re.sub('^(?:During|In|At|On) [^,]+, ', '', s.rstrip('.'))
        m = re.fullmatch(f'({_量X}) ([a-z][a-z \\-]*?) (?:were|was|are) (?:shown|played|aired|broadcast|held|given|performed|run|presented|screened)(?: [a-z ]+?)?,? (?:each )?lasting ({_量X}) (seconds|minutes|hours|days)(?: each)?', s0)
        if m:
            if 總 is not None:
                return None
            n, d = (_值(m.group(1)), _值(m.group(3)))
            總, 單 = (n * d, m.group(4))
            步.append(f'短句：{m.group(1)} 個連續事件（{m.group(2)}），每個持續 {m.group(3)} {單} → 總時長 {_數字(總)} {單}')
            continue
        m1 = re.fullmatch(f'(?:One|1|A|Each) (second|minute|hour|day) of ([a-z][a-z \\-]*?) costs? ({_金X})', s0)
        m2 = re.fullmatch(f'(?:[A-Z]?[a-z][a-z \\-]*?) costs? ({_金X}) (?:per|a|an|each) (second|minute|hour|day)', s0)
        if m1 or m2:
            u, pr = (m1.group(1), _金值(m1.group(3))) if m1 else (m2.group(2), _金值(m2.group(1)))
            率 = (u, pr)
            步.append(f'短句：每 {u} 成本 {_數字(pr)}')
            continue
        _除錯('持續事件', s0)
        return None
    if 總 is None:
        return None
    if re.fullmatch('(?:What (?:was|is|will be) the (?:total )?cost of [a-z][a-z \\-]*|How much (?:did|does|will) (?:it|they|the [a-z ]+) cost(?: [a-z ]+)?)\\?', 問):
        if not 率:
            return None
        t = 換算(總, 單, 率[0])
        if t is None:
            return None
        v = t * 率[1]
        return _ok(v, 步 + [f'所求：成本＝{_數字(t)} {率[0]}×{_數字(率[1])}＝{_數字(v) or v}'])
    m = re.fullmatch('How (?:long|many (seconds|minutes|hours))(?: in total| altogether)? (?:were|was|did) [a-z][a-z \\-]*?(?: (?:shown|played|last))?(?: in total| altogether| for)?\\?', 問)
    if m:
        v = 換算(總, 單, m.group(1)) if m.group(1) else 總
        return _ok(v, 步 + [f'所求：總時長＝{_數字(v) or v}']) if v is not None else None
    return None

def 定比減重(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    起 = 帳 = None
    步, 人 = ([], _人())
    for s in 句:
        子們 = [s.rstrip('.')] if re.match('Over the (?:next|following) ', s) else _子句(s)
        for c in 子們:
            c = re.sub('^(?:then|also) ', '', c)
            c = re.sub('\\b(?:then|also) ', '', c)
            m = re.fullmatch(f'({_主}) (?:started|starts|began|begins)(?: out)?(?: the year| the month)? (?:weighing|at) ({_量X}) (pounds|kilograms|kg|lbs)', c) or re.fullmatch(f'({_主}) (?:weighs|weighed|weighted) ({_量X}) (pounds|kilograms|kg|lbs)(?: at the (?:start|beginning) of the year)?', c)
            if m:
                if not 人.綁(m.group(1)) or 起 is not None:
                    return None
                起 = 帳 = _值(m.group(2))
                步.append(f'短句：起點體重＝{m.group(2)}')
                continue
            m = re.fullmatch(f'({_主}) (gained|gains|put on|lost|loses) ({_量X}) (pounds|kilograms|kg|lbs)', c)
            if m:
                if not 人.綁(m.group(1)) or 帳 is None:
                    return None
                v = _值(m.group(3))
                帳 += v if m.group(2) in ('gained', 'gains', 'put on') else -v
                步.append(f'短句：{m.group(2)} {m.group(3)} → {_數字(帳)}')
                continue
            m = re.fullmatch(f'({_主}) (?:grew|grows) ({_量X}) (?:inches|inch|feet|centimeters|cm)', c)
            if m:
                步.append('短句：長高（身高，不進體重帳）')
                continue
            m = re.fullmatch(f'Over the (?:next|following) ({_量X}) (months|weeks|years),? ({_主}) (?:lost|loses) {_分數RX} of (?:his|her|their) (?:body )?weight (?:every|each) (month|week|year)', c)
            if m:
                if not 人.綁(m.group(3)) or 帳 is None or _單(m.group(2)) != m.group(5):
                    return None
                K, f = (_值(m.group(1)), _分數詞(m.group(4)))
                if f is None or not 0 < f < 1:
                    return None
                基 = 帳
                另 = 基 * (1 - f) ** int(K)
                帳 = 基 - 基 * f * K
                步.append(f'短句：每{m.group(5)}失去 {m.group(4)}（讀法①以開始減的那一刻 {_數字(基)} 為基準）：{_數字(基)}−{_數字(K)}×{_數字(基 * f) or 基 * f}＝{_數字(帳) or 帳}')
                步.append(f'【通報：爭議題另一讀法② 每期以當時體重為基準：{_數字(基)}×(1−{f})^{_數字(K)}＝{_數字(另) or float(另)}】')
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('定比減重', c)
            return None
    if 起 is None or not any(('讀法①' in x for x in 步)):
        return None
    m = re.fullmatch(f'How much less does ({_主}) weigh now than (?:at the (?:beginning|start) of the year|(?:he|she) did at the (?:beginning|start)(?: of the year)?)\\?', 問)
    if m and 人.綁(m.group(1)):
        return _ok(起 - 帳, 步 + [f'所求：起點−現在＝{_數字(起)}−{_數字(帳)}'])
    m = re.fullmatch(f'How much does ({_主}) weigh now\\?', 問)
    if m and 人.綁(m.group(1)):
        return _ok(帳, 步 + [f'所求：現在＝{_數字(帳)}'])
    return None
_數名RX = '(\\$ ?\\d[\\d,]*(?:\\.\\d+)?|\\$ ?\\.\\d+|\\d[\\d,]*(?:\\.\\d+)?)(?: ([a-z]+(?: of [a-z]+)?))?'
_計數名 = '(?:tests?|quizzes|quiz|exams?|days?|weeks?|months?|years?|games?|matches|rounds?|students?|people|persons|friends|children|kids|players|members|subjects|classes|trips|hours|nights|times|books|stores|bags|boxes|baskets|teams|groups|rows|shelves|weekends?)'

def _碼序(s):
    return [d['碼'] for d in 抽碼(s)]

def 碼平均(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    問碼 = _碼序(問)
    if 410 not in 問碼 or any((c in 問碼 for c in (401, 402, 403, 404, 406, 407, 408, 409))):
        return None
    if re.search('\\b(?:more|less|fewer|than|percent|%|ratio|times|twice|half|difference)\\b', q, re.I):
        return None
    體 = ' '.join(句)
    體碼 = _碼序(體)
    if any((c in 體碼 for c in (401, 402, 403, 404, 405, 406, 407, 408, 409, 411, 417))):
        return None
    虛 = {'and', 'on', 'in', 'at', 'for', 'of', 'to', 'the', 'a', 'an', 'each', 'per', 'or', 'but', 'with', 'from', 'by', 'than', 'more', 'less', 'is', 'was', 'are', 'were'}
    值們 = [(m.group(1), '' if (m.group(2) or '').split(' ')[0].lower() in 虛 else (m.group(2) or '').lower()) for m in re.finditer(_數名RX, 體)]
    if len(值們) < 2:
        return None
    步 = [f'碼序列：問句 {問碼}（410 平均）；題身 {體碼}']
    mq = re.fullmatch('(?:On average, )?(?:What (?:is|was|will be) (?:the|his|her|their|its) average(?: number of)? ([a-z][a-z \\-]*?)|How (?:many|much) ([a-z][a-z \\-]*?) (?:did|does|do|will) [A-Za-z][a-z ]*? [a-z]+ (?:on average )?(?:per|each|a|every) ([a-z]+)(?: on average)?|How (?:many|much) ([a-z][a-z \\-]*?) (?:did|does|do|will) [A-Za-z][a-z ]*? [a-z]+ on average)(?: (?:per|each|a|every) ([a-z]+))?(?: [a-z ]+)?\\?', 問)
    if not mq:
        return None
    份 = mq.group(3) or mq.group(5)
    if 份:
        份們 = [(v, u) for v, u in 值們 if u and _單(u.split()[0]) == _單(份)]
        if len(份們) != 1:
            return None
        量們 = [(v, u) for v, u in 值們 if (v, u) != 份們[0]]
        單們 = {_單(u.split()[0]) if u else '' for _, u in 量們}
        問名 = mq.group(2) or ''
        if 單們 != {_頭(問名)} and 單們 != {_單(問名.split()[0]) if 問名 else ''}:
            return None
        if len(單們) != 1 or (any((v.startswith('$') for v, _ in 量們)) and (not all((v.startswith('$') for v, _ in 量們)))):
            return None
        總 = sum((_金值(v) if v.startswith('$') else _值(v) for v, _ in 量們))
        n = _值(份們[0][0])
        if not n:
            return None
        return _ok(總 / n, 步 + [f'短句：總＝{_數字(總)}；份數＝{份們[0][0]} {份}', f'所求：平均＝總÷份＝{_數字(總 / n) or 總 / n}'])
    if 410 in 體碼:
        return None
    數 = [(_金值(v) if v.startswith('$') else _值(v), u, v.startswith('$')) for v, u in 值們]
    計 = [x for x in 數 if x[1] and re.fullmatch(_計數名, x[1].split()[0]) and (x[0] == len(數) - 1)]
    if len(計) > 1:
        return None
    量 = [x for x in 數 if not 計 or x is not 計[0]]
    錢 = {x[2] for x in 量}
    單 = {_單(x[1].split()[0]) if x[1] else '' for x in 量}
    if len(錢) != 1 or len(單) != 1:
        return None
    問名 = mq.group(1) or mq.group(2) or mq.group(4) or ''
    if 單 != {''} and _頭(問名) not in 單 and (_單(問名.split()[0] if 問名 else '') not in 單):
        return None
    if len(量) < 2:
        return None
    v = sum((x[0] for x in 量)) / len(量)
    return _ok(v, 步 + [f"短句：值們＝{'、'.join((_數字(x[0]) or str(x[0]) for x in 量))}" + (f'；計數詞 {計[0][1]} 只當個數' if 計 else ''), f'所求：平均＝Σ÷{len(量)}＝{_數字(v) or v}'])

def 碼上限(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    碼 = _碼序(' '.join(句) + ' ' + 問)
    if 409 not in 碼 and 407 not in 碼 and (not re.search('\\b(?:the most|maximum number|greatest number|largest number)\\b', 問)):
        return None
    步 = [f'碼序列：{碼}']
    cap = 容 = 物 = 總 = B = pr = None
    for s in 句:
        s0 = s.rstrip('.')
        m = re.fullmatch(f'(?:Each|Every|One|A|An|The) ([a-z][a-z \\-]*?) (?:can|could|will) (?:only )?(?:hold|carry|fit|seat|take|store|contain|accommodate)(?: (?:at most|no more than|a maximum of|up to|only))? ({_量X}) ([a-z][a-z \\-]*?)(?: (?:at a time|at once|each))?', s0) or re.fullmatch(f'(?:Each|Every|One|A|An|The) ([a-z][a-z \\-]*?) (?:holds|carries|fits|seats|has room for) (?:(?:at most|no more than|a maximum of|up to) )?({_量X}) ([a-z][a-z \\-]*?)', s0)
        if m:
            if cap is not None:
                return None
            容, cap, 物 = (m.group(1), _值(m.group(2)), m.group(3))
            步.append(f'短句：容量({容})＝{m.group(2)} {物}（碼 {_碼序(s0)}）')
            continue
        m = re.fullmatch(f'(?:There (?:are|were) ({_量X}) ([a-z][a-z \\-]*?)(?: [a-z ]+)?|(?:{_主}) (?:has|had|have|needs to (?:pack|move|carry|ship|transport|store|seat)|wants to (?:pack|move|carry|ship|transport|store|seat)|must (?:pack|move|carry|ship|transport)) ({_量X}) ([a-z][a-z \\-]*?)(?: [a-z ]+)?)', s0)
        if m and (not re.search('\\$', s0)):
            if 總 is not None:
                return None
            總 = _值(m.group(1) or m.group(3))
            物2 = m.group(2) or m.group(4)
            步.append(f'短句：總量＝{_數字(總)} {物2}')
            if 物 and _頭(物2) != _頭(物):
                return None
            物 = 物 or 物2
            continue
        m = re.fullmatch(f'(?:{_主}) (?:has|had|have|can spend|has saved|saved)(?: (?:at most|no more than|up to|a maximum of|only))? ({_金X})(?: to spend)?(?: [a-z ]+)?', s0)
        if m:
            B = _金值(m.group(1))
            步.append(f'短句：預算＝{_數字(B)}')
            continue
        m = re.fullmatch(f'(?:Each|One|A|An|The) ([a-z][a-z \\-]*?) costs? ({_金X})', s0)
        if m:
            物, pr = (m.group(1), _金值(m.group(2)))
            步.append(f'短句：單價({物})＝{_數字(pr)}')
            continue
        return None
    mq = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:are|will be|would be|is) (?:needed|required)(?: [a-z ]+)?\\?|How many ([a-z][a-z \\-]*?) (?:does|do|will|would|must|should) (?:{_主}|they|the [a-z]+) (?:need|have to use|have to rent|need to rent|need to buy|have to buy|use)(?: at least)?(?: [a-z ]+)?\\?|What is the (?:least|minimum|smallest) number of ([a-z][a-z \\-]*?) (?:needed|required)(?: [a-z ]+)?\\?', 問)
    if mq and cap and (總 is not None):
        c = mq.group(1) or mq.group(2) or mq.group(3)
        if _頭(c) != _頭(容):
            return None
        v = -(-總 // cap)
        return _ok(v, 步 + [f'所求：⌈{_數字(總)}÷{_數字(cap)}⌉＝{_數字(v)}【進位】'])
    mq = re.fullmatch(f'(?:What is the (?:most|maximum|greatest|largest) number of ([a-z][a-z \\-]*?) (?:{_主}|they) can (?:buy|afford|purchase)|How many ([a-z][a-z \\-]*?) can (?:{_主}|they) (?:buy|afford|purchase)(?: at most| with (?:his|her|their|the) money)?|At most,? how many ([a-z][a-z \\-]*?) can (?:{_主}|they) (?:buy|afford|purchase))\\?', 問)
    if mq and B is not None and pr and (not cap):
        x = mq.group(1) or mq.group(2) or mq.group(3)
        if _頭(x) != _頭(物):
            return None
        v = Fraction(B // pr)
        return _ok(v, 步 + [f'所求：⌊{_數字(B)}÷{_數字(pr)}⌋＝{_數字(v)}【捨去餘數】'])
    return None
_小數RX = '(?:\\d[\\d,]*(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|an?)'
_詞非and = "(?!and\\b)[a-z']+"
_倍RX = '(twice|double|half|three times|four times|five times|\\d+(?:\\.\\d+)? times)'

def _倍值(w):
    w = w.lower()
    if w in ('twice', 'double'):
        return Fraction(2)
    if w == 'half':
        return Fraction(1, 2)
    m = re.fullmatch('(\\w+(?:\\.\\d+)?) times', w)
    if m:
        return _數詞值(m.group(1)) if not re.fullmatch('[\\d.]+', m.group(1)) else _值(m.group(1))
    return None

def _數們(s):
    return re.findall('\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+', s)

def _錢單位(q, 問):
    分 = re.search('\\d (?:cents?)\\b', q)
    元 = re.search('\\$|\\bdollars?\\b|\\bbucks\\b|-dollar', q)
    return 100 if re.search('\\bcents?\\b', 問) or (分 and (not 元)) else 1

def _問拆(問):
    條, Q = _問前(問)
    if 條 is None:
        m = re.fullmatch('If (.+?) ((?:how|what)\\b.+\\?)', 問, re.I)
        if m:
            條, Q = (m.group(1), m.group(2)[0].upper() + m.group(2)[1:])
    return (條, Q)
_次詞 = '(?:each|every|per|a) (practice|session|day|morning|evening|night|lesson|class|workout|game|shift|time)|(daily)'
_次詞六 = '(?:each|every|per|a) (?:(?!and\\b|of\\b)[a-z]+ )?(practice|session|day|morning|evening|night|lesson|class|workout|game|shift|time|ride|run|trip|visit|walk|swim|hike|round|match)|(daily)'
_次詞六times = ('ride', 'run', 'trip', 'visit', 'walk', 'swim', 'hike', 'round', 'match')

def 週頻帳(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    W = None
    m = re.match(f'(?:After|In|Over) ({_量X}) weeks?, (.+)', 問)
    if m:
        W, 問 = (_值(m.group(1)), m.group(2)[0].upper() + m.group(2)[1:])
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    量 = 單 = 次 = None
    頻 = None
    群 = Fraction(1)
    年週 = None
    人 = _人()
    用 = 0
    步 = []
    for s in 全:
        s = s.rstrip('.')
        mt = re.search(f',? ({_量X}) (days|times) (?:a|per|each) week$', s)
        if mt and 量 is None and (not re.match('(?:If )?(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey) (?:is|are) closed', s)):
            if 頻 is not None:
                return None
            頻 = (_值(mt.group(1)), mt.group(2))
            用 += 1
            s = s[:mt.start()]
            步.append(f'短句：頻率 {mt.group(1)} {mt.group(2)} a week')
        m = re.fullmatch(f'(?:If )?({_主}) (?:(?!closed\\b|off\\b|not\\b)[a-z]+ ){{0,3}}?({_量X}) (days|times) (?:a|per|each) week', s)
        if m and 量 is not None:
            if not 人.綁(m.group(1)) or 頻 is not None:
                return None
            頻 = (_值(m.group(2)), m.group(3))
            用 += 1
            步.append(f'短句：頻率假設 {m.group(2)} {m.group(3)} a week（蓋掉 daily／each）')
            continue
        m = re.fullmatch(f'(?:If )?({_主}|(?:the|his|her|their) [a-z]+) (?:is|are) closed ({_量X}) days (?:a|per|each) week', s)
        if m:
            if 頻 is not None:
                return None
            頻 = (7 - _值(m.group(2)), 'days')
            用 += 1
            步.append(f'短句：每週休 {m.group(2)} 天 → 開 {_數字(頻[0])} 天（週＝7 天）')
            continue
        m = re.fullmatch(f'The (?:school )?(?:year|season|term|semester) is ({_量X}) weeks long', s)
        if m:
            年週 = _值(m.group(1))
            用 += 1
            步.append(f'短句：一期＝{m.group(1)} 週')
            continue
        m = re.fullmatch(f'({_主}) has ({_量X}) ([a-z]+) and they each (?:get|gets|eat|drink|need|use|take|have) ({_小數RX}) ([a-z][a-z \\-]*?)(?: (?:in|for|with|at) (?:their|the) [a-z ]+)?', s)
        if m and 量 is None:
            if not 人.綁(m.group(1)):
                return None
            群 = _值(m.group(2))
            量, 單, 次 = (_數詞值(m.group(4)) if not re.fullmatch(_量X, m.group(4)) else _值(m.group(4)), _頭(m.group(5)), None)
            用 += 1 + bool(re.fullmatch(_量X, m.group(4)))
            步.append(f'短句：{m.group(2)} {m.group(3)} 各 {m.group(4)} {m.group(5)}（each 倒裝）')
            continue
        m = re.fullmatch(f'({_主}) (?:buys|gets|pays for|orders) (?:an?|one) ([a-z][a-z \\-]*?),? (?:for|at) ({_金X})(?:,? [a-z][a-z ,]*)?', s)
        if m and 量 is None:
            if not 人.綁(m.group(1)):
                return None
            量, 單, 次 = (_金值(m.group(3)), '$', None)
            用 += 1
            步.append(f'短句：每次買 {m.group(2)} {m.group(3)}')
            continue
        m = re.fullmatch(f'(?:It|Each (?:one|[a-z]+)) (?:uses|takes|needs|requires) ({_量X}) ([a-z]+)(?: of [a-z][a-z \\-]*)?', s)
        if m and 量 is not None and (單 != '$'):
            量, 單 = (量 * _值(m.group(1)), _單(m.group(2)))
            用 += 1
            步.append(f'短句：每個用 {m.group(1)} {m.group(2)} → 每次 {_數字(量) or 量} {單}')
            continue
        m = re.fullmatch(f'(?:[A-Z][a-z]+ )?(?:[a-z]+ )?(?:sells? for|costs?|is|are) ({_金X}) (?:per|a|an|each) ([a-z]+)', s)
        if m and 量 is not None and (單 == _單(m.group(2))):
            量, 單 = (量 * _金值(m.group(1)), '$')
            用 += 1
            步.append(f'短句：每 {m.group(2)} {m.group(1)} → 每次 ${_數字(量) or 量}')
            continue
        m = re.fullmatch(f"({_主}) ([a-z]+)(?: {_詞非and})*? (?:for )?({_量X}) ([a-z]+)(?: {_詞非and})*? (?:{(_次詞六 if _六開() else _次詞)})((?: {_詞非and})*?)(?:,? and (?:[a-z' ]+? )?(?:for )?{_倍RX} (?:that amount of time|that amount|as long|as much|that long|that|as many [a-z]+)(?: [a-z' ]+)?)?", s)
        if m and 量 is None:
            if not 人.綁(m.group(1)):
                return None
            量, 單, 次 = (_值(m.group(3)), _單(m.group(4)), m.group(5) or m.group(6))
            用 += 1
            步.append(f'短句：每{次} {m.group(2)} {m.group(3)} {m.group(4)}')
            if m.group(8):
                k = _倍值(m.group(8))
                if k is None:
                    return None
                if re.search('\\d', m.group(8)):
                    用 += 1
                步.append(f'短句：第二個活動＝{m.group(8)}×{_數字(量)} → 每{次} 共 {_數字(量 * (1 + k)) or 量 * (1 + k)} {單}')
                量 = 量 * (1 + k)
            continue
        if _背景(s):
            步.append(f'短句：背景：{s}')
            continue
        _除錯('週頻帳', s)
        return None
    if 量 is None or 頻 is None:
        return None
    K, 類 = 頻
    if 類 == 'times' and 次 not in ('practice', 'session', 'lesson', 'class', 'workout', 'game', 'shift', 'time') + (_次詞六times if _六開() else ()):
        return None
    if 類 == 'days' and 次 not in (None, 'day', 'morning', 'evening', 'night', 'daily'):
        return None
    if K <= 0 or (K > 7 and 類 == 'days'):
        return None
    if W is None:
        mw = re.search(f'\\b(?:in|over|for) ({_量X}) weeks\\b', Q)
        if mw:
            W = _值(mw.group(1))
            用 += 1
        elif re.search('\\b(?:in (?:a|one|1) week|weekly|per week|each week|every week|a week)\\b', Q):
            W = Fraction(1)
            用 += bool(re.search('\\b1 week\\b', Q))
        elif 年週 is not None and re.search('\\b(?:entire|whole|the) (?:school )?(?:year|season|term|semester)\\b', Q):
            W = 年週
    else:
        用 += 1
    if W is None or (年週 is not None and W != 年週):
        return None
    if 用 != len(_數們(_正(q))):
        return None
    tot = 量 * K * W * 群
    if 單 == '$':
        if not re.search('\\bhow much\\b(?: money)?.*\\b(?:spend|spent|pay|paid|cost)\\b|\\bhow (?:much|many dollars)\\b', Q, re.I):
            return None
        v = tot
        單問 = '$'
    else:
        mq = re.search('\\b(?:how many|total number of|how much) ([a-z]+(?: [a-z]+)?) ', Q, re.I)
        if not mq:
            return None
        w = mq.group(1).split()
        單問 = _單(w[-1]) if len(w) == 2 and _單(w[-1]) == 單 else _單(w[0])
        if 單問 == 單:
            v = tot
        else:
            v = 換算(tot, 單, 單問)
            if v is None:
                return None
    m主 = re.search(f'\\b(?:does|do|did|will|would|has|have) ({_主})\\b', Q)
    if m主 and (not 人.綁(m主.group(1))):
        return None
    算 = f'{_數字(量) or 量}×{_數字(K)}×{_數字(W)}' + (f'×{_數字(群)}' if 群 != 1 else '')
    return _ok(v, 步 + [f'短句：期數 {_數字(W)} 週', f"所求：每次×每週次數×週數{('×群數' if 群 != 1 else '')}＝{算}＝{_數字(tot) or tot} {單}" + (f' → {_數字(v) or v} {單問}' if v != tot else '')])
_時單 = '(seconds?|minutes?|hours?|days?)'

def _時率單(w):
    w = w.lower().replace('-', ' ')
    if w in ('half hour', 'half an hour'):
        return (Fraction(1, 2), 'hour')
    if w in ('quarter hour', 'quarter of an hour'):
        return (Fraction(1, 4), 'hour')
    m = re.fullmatch(f'(?:({_量X}) )?(second|minute|hour|day)s?', w)
    if m:
        return (_值(m.group(1)) if m.group(1) else Fraction(1), m.group(2))
    return None

def 持續列(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    群RX = f'({_量X}) ([a-z][a-z \\-]*?),? (?:each lasting|lasting|that each last|which each last|each of which lasts?|that lasts?|which lasts?) ({_量X}) {_時單}( each| apiece)?'
    總, 單, 用, 步 = (Fraction(0), None, 0, [])
    率 = 長 = 次 = 週 = None
    人 = _人()
    群詞 = []
    for s in 全:
        s = s.rstrip('.')
        群們 = list(re.finditer(群RX, s))
        if 群們:
            餘 = re.sub(群RX, ' ', s)
            if re.search('\\d', 餘):
                return None
            for g in 群們:
                if 'each' not in g.group(0) and 'apiece' not in g.group(0):
                    return None
                u = _單(g.group(4))
                n, d = (_值(g.group(1)), _值(g.group(3)))
                if 單 and u != 單:
                    d = 換算(d, u, 單)
                    if d is None:
                        return None
                else:
                    單 = u
                總 += n * d
                群詞.append((g.group(2), n * d))
                用 += 2
                步.append(f'短句：{g.group(1)} 個 {g.group(2)}，每個持續 {g.group(3)} {g.group(4)} → {_數字(n * d) or n * d} {單}')
            continue
        for c in [x.strip() for x in re.split(',? and (?=the [a-z]+ lasts?\\b)|, and |,? and (?=(?:he|she|they|[A-Z][a-z]+) )', s) if x.strip()]:
            m = re.fullmatch(f"(?:(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|(?:[A-Z][a-z]+'s |[Hh]is |[Hh]er |[Tt]heir )?{_親}) )?(?:pays?|paid|charges?|charged|earns?|earned|makes?|made|gets?|got)(?: (?:the|her|his|their) [a-z]+)? ({_金X}) (?:for every|for each|for an?|per|every|an?) ((?:{_量X} )?(?:half[ \\-]hour|half an hour|quarter[ \\-]hour|seconds?|minutes?|hours?))(?: of [a-z][a-z ]*)?", c)
            if m:
                if 率:
                    return None
                r = _時率單(m.group(2))
                if r is None:
                    return None
                率 = (_金值(m.group(1)), r)
                用 += 1 + bool(re.match('\\d', m.group(2)))
                步.append(f'短句：時間率 {m.group(1)} 每 {m.group(2)}')
                continue
            m = re.fullmatch(f'(?:the|each|every) ([a-z]+) (?:lasts|lasted|takes|took) ({_量X}) {_時單}', c, re.I)
            if m:
                if 長:
                    return None
                長 = (_值(m.group(2)), _單(m.group(3)), _單(m.group(1)))
                用 += 1
                步.append(f'短句：每次 {m.group(1)} 持續 {m.group(2)} {m.group(3)}')
                continue
            m = re.fullmatch(f'({_主}) (?:is |are )?(?:taking|takes|take|has|have|attends?|attending|goes to|going to) ({_小數RX}) ([a-z]+) (?:per|a|each|every) week', c)
            if m:
                if not 人.綁(m.group(1)) or 次:
                    return None
                次 = (_數詞值(m.group(2)) if not re.fullmatch(_量X, m.group(2)) else _值(m.group(2)), _單(m.group(3)))
                用 += bool(re.fullmatch(_量X, m.group(2)))
                步.append(f'短句：每週 {m.group(2)} {m.group(3)}')
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('持續列', c)
            return None
    mw = re.search(f'\\b(?:in|over|for|after) ({_量X}) weeks\\b', Q)
    if mw:
        週 = _值(mw.group(1))
        用 += 1
    if 用 != len(_數們(_正(q))):
        return None
    if 單 and (not 率) and (not 長):
        if not 總:
            return None
        mg = re.search('\\b(?:on|watching|playing|attending|for|listening to) (?:the |his |her |their |all the )?([a-z]+)\\?$', Q) if _四開() and len(群詞) > 1 else None
        if mg:
            中 = [x for x in 群詞 if _頭(x[0]) == _頭(mg.group(1))]
            if len(中) != 1:
                return None
            總 = 中[0][1]
            步.append(f'短句：問句點名 {中[0][0]} → 只算那一群 {_數字(總) or 總} {單}')
        mq = re.search('\\b(?:How many|total number of|How much) (seconds|minutes|hours|days)\\b', Q, re.I)
        if mq:
            v = 換算(總, 單, mq.group(1))
        elif re.match('How long\\b', Q):
            v = 總
        else:
            return None
        if v is None:
            return None
        return _ok(v, 步 + [f'所求：總時長 Σ 個數×每個＝{_數字(總) or 總} {單}' + (f' → {_數字(v) or v} {mq.group(1)}' if mq and v != 總 else '')])
    if 率 and 長 and 次 and 週 and (not 單):
        if 次[1] != 長[2] or not re.search('\\bhow much\\b|\\bhow many dollars\\b', Q, re.I) or (not re.search('\\b(?:earn|make|pay|cost|spend|get)\\b', Q)):
            return None
        pr, (k, ru) = 率
        段 = 換算(長[0], 長[1], ru)
        if 段 is None:
            return None
        v = 段 / k * pr * 次[0] * 週
        return _ok(v, 步 + [f'短句：每次 {_數字(長[0])} {長[1]}＝{_數字(段 / k) or 段 / k} 個計費單位', f'所求：{_數字(段 / k) or 段 / k}×{_數字(pr)}×每週 {_數字(次[0])} 次×{_數字(週)} 週＝{_數字(v) or v}'])
    return None

def _件項(b):
    b = b.strip()
    m = re.fullmatch(f'({_量X}) (?:\\"([A-Za-z][\\w ]*?),?\\" )?([a-z][a-z \\-]*?)(?:,? (?:that|which) each costs? ({_金X})| (?:that|which) costs? ({_金X}) each| at ({_金X})(?: each| apiece| a piece)?| for ({_金X}) (?:each|apiece|a piece))?', b)
    if not m:
        return None
    pr = next((_金值(x) for x in m.group(4, 5, 6, 7) if x), None)
    return (_值(m.group(1)), m.group(3), pr, (m.group(2) or '').lower() or None)

def 件價合計(q):
    q = _正二(q)
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    件, 價, 步 = ([], {}, [])
    前物 = None
    加收 = Fraction(0)
    折 = None
    模 = None
    用 = 0
    人 = _人()
    for s in 全:
        s = re.sub('^(?:At|In|On) (?:a |an |the )?[a-z][a-z \\-]*?, ', '', s.rstrip('.'))
        s = re.sub('^(?:Last|This) (?:week|month|year|weekend),? ', '', s)
        塊 = [x for x in re.split(f',? and (?=(?:he|she|they|{_名}|\\d[\\d,]* [a-z]+ each) )|, and (?=the )|, (?=the [a-z][a-z ]*? (?:costs?|was|were|is|are) )', s) if x.strip()]
        for c in 塊:
            c = re.sub('\\b(?:last|this) (?:week|month|year|weekend)$', '', c).strip()
            m = re.fullmatch(f'({_主}) (?:gets|got|receives|received) an? ({_量X})% discount on (?:all|everything|the total|the (?:whole )?(?:purchase|order|bill))[a-z ]*', c)
            if m:
                if not 人.綁(m.group(1)) or 折 is not None:
                    return None
                折 = _值(m.group(2)) / 100
                用 += 1
                步.append(f'短句：全部打 {m.group(2)}% 折扣')
                continue
            m = re.fullmatch(f'({_主}) ([a-z]+) (?:one|a|an|each) ([a-z]+) and (?:charges|earns|gets paid|makes|is paid|gets) ({_金X})', c)
            if m:
                if not 人.綁(m.group(1)) or 模 == '買':
                    return None
                模 = '賣'
                k = _單(m.group(3))
                價[k] = _金值(m.group(4))
                用 += 1
                步.append(f'短句：{m.group(2)} 一件 {k} 收 {m.group(4)}')
                continue
            m = re.fullmatch(f'({_主}) (?:also )?(buys|bought|buy|purchases|purchased|orders|ordered|sent|sends|used|uses|got|gets|picked up) (.+?)(?: (?:at|from) (?:the|a) [a-z][a-z ]*)?', c)
            if m:
                if not 人.綁(m.group(1)) or 模 == '賣':
                    return None
                模 = '買'
                體 = m.group(3)
                if not re.search('\\d', 體):
                    if re.search('\\b(?:them|it)\\b', 體):
                        步.append(f'短句：背景：{c}')
                        continue
                    if 前物:
                        return None
                    前物 = 體.split(' for ')[0].strip()
                    步.append(f'短句：買 {前物}（件數後面給）')
                    continue
                for b in re.split(',? and |, ', 體):
                    mf = re.fullmatch(f'({_量X}) for [A-Za-z][A-Za-z ]*', b.strip())
                    if mf and 前物:
                        件.append((_值(mf.group(1)), 前物, None, None))
                        用 += 1
                        步.append(f'短句：{mf.group(1)} 件 {前物}（{b.strip()}）')
                        continue
                    r = _件項(b)
                    if r is None:
                        _除錯('件價合計 買', b)
                        return None
                    件.append(r)
                    用 += 1 + (r[2] is not None)
                    步.append(f'短句：買 {_數字(r[0])} {r[1]}' + (f' 每件 {_數字(r[2])}' if r[2] is not None else ''))
                continue
            m = re.fullmatch('(.+?) (?:were|was) sold', c)
            if m and re.search('\\d', m.group(1)):
                if 模 == '買':
                    return None
                模 = '賣'
                for b in re.split(',? and |, ', m.group(1)):
                    r = _件項(b)
                    if r is None:
                        return None
                    件.append(r)
                    用 += 1 + (r[2] is not None)
                    步.append(f'短句：賣出 {_數字(r[0])} {r[3] or r[1]}')
                continue
            m = re.fullmatch(f'({_主}) ([a-z]+) (?:one|a|an|each) ([a-z]+)', c)
            if m and (not re.search('\\d', c)):
                步.append(f'短句：背景（一件＝{m.group(3)}）：{c}')
                前物 = 前物 or m.group(3)
                continue
            m = re.fullmatch(f'({_主}) (?:charges|charged|earns|earned|gets|got|makes|made|is paid|gets paid)( an?)? ({_金X})(?: (?:per|for each|for every|for one|each|a|an) ([a-z]+))?', c)
            if m and (m.group(4) or 前物):
                if not 人.綁(m.group(1)) or 模 == '買':
                    return None
                模 = '賣'
                k = _單(m.group(4) or 前物)
                if k in 價:
                    return None
                價[k] = _金值(m.group(3))
                用 += 1
                步.append(f'短句：每 {k} 收 {m.group(3)}')
                continue
            m = re.fullmatch(f'({_主}) (?:mowed|mows|washed|cleaned|walked|sold|sells|delivered|tutored|painted|fixed|repaired|baked|made) ({_量X}) ([a-z][a-z \\-]*)', c)
            if m and 模 == '賣':
                if not 人.綁(m.group(1)):
                    return None
                件.append((_值(m.group(2)), m.group(3), None, None))
                用 += 1
                步.append(f'短句：做了 {m.group(2)} {m.group(3)}')
                continue
            m = re.fullmatch(f'({_量X}) ([a-z]+) each (?:gave|paid|tipped|handed) (?:him|her|them) (?:an? )?({_金X})(?: tip| bonus| extra)?', c)
            if m and 模 == '賣':
                v = _值(m.group(1)) * _金值(m.group(3))
                加收 += v
                用 += 2
                步.append(f'短句：each 倒裝：{m.group(1)} {m.group(2)} 各給 {m.group(3)} → {_數字(v)}')
                continue
            m = re.fullmatch(f'(?:[Tt]he |[Ee]ach |[Oo]ne |[Aa]n? )?(?:[a-z][a-z \\-]*?,? \\"([A-Za-z][\\w ]*?),?\\",? |([a-z][a-z \\-]*?) )(?:costs?|was|were|is|are|sells for|sell for|is priced at|are priced at)(?: only)? (?:({_量X}) for )?({_金X})( each| apiece| a piece)?', c)
            if m:
                k = (m.group(1) or '').lower() or m.group(2)
                pr = _金值(m.group(4))
                if m.group(3):
                    pr = pr / _值(m.group(3))
                    用 += 1
                if k in 價:
                    return None
                價[k] = pr
                用 += 1
                步.append(f'短句：價 {k}＝{_數字(pr) or pr}' + ('（一組平均）' if m.group(3) else ''))
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('件價合計', c)
            return None
    if not 件 or 用 != len(_數們(' '.join(全))) or re.search('\\d', re.sub('\\bthese \\d+ ', '', Q)):
        return None

    def 同(物, 名):
        if 名 and 名 in 價:
            return [名]
        return [k for k in 價 if _物鍵(k) == _物鍵(物) or _頭(k) == _頭(物)]
    同配 = {k for n, 物, pr, 名 in 件 if pr is None for k in 同(物, 名)}
    用價 = set()
    項值 = []
    for n, 物, pr, 名 in 件:
        if pr is None:
            候 = 同(物, 名) or [k for k in 價 if k not in 同配 and _屬於(物, k)]
            if len(候) != 1:
                return None
            pr = 價[候[0]]
            用價.add(候[0])
        項值.append(n * pr)
    if set(價) - 用價:
        return None
    倍 = _錢單位(q, Q)
    項值 = [x * 倍 for x in 項值]
    加收 *= 倍
    合 = sum(項值)
    if 模 == '賣':
        if 折 is not None:
            return None
        if re.fullmatch("What (?:is|was) the difference (?:in|between) [a-z' ]*earnings(?: (?:on|from|for) (?:the|these|those)(?: \\d+)? [a-z]+)?(?: (?:last|this) (?:week|month|year))?\\?", Q):
            if len(項值) != 2 or 加收:
                return None
            v = abs(項值[0] - 項值[1])
            return _ok(v, 步 + [f'所求：兩項收入差＝|{_數字(項值[0])}−{_數字(項值[1])}|'])
        if re.fullmatch(f'How (?:much|many dollars)(?: money)? (?:did|does|will) ({_主}) (?:earn|make)(?: in total| in all| altogether)?(?: [a-z]+ing [a-z ]+)?(?: (?:last|this) (?:week|month|year|weekend))?\\?', Q):
            v = 合 + 加收
            return _ok(v, 步 + [f'所求：收入＝Σ 件數×每件 {_數字(合)}' + (f'＋{_數字(加收)}' if 加收 else '')])
        return None
    if 模 != '買' or 加收:
        return None
    v = 合 * (1 - (折 or 0))
    if re.fullmatch(f'(?:How (?:much|many dollars)(?: money)? (?:did|does|will|would) (?:{_主}) (?:spend|pay)(?: in all| in total| altogether| total)?(?: (?:on|for) [a-z][a-z ]*)?(?: at the [a-z ]+)?|What (?:is|was) the total (?:amount|cost)(?: (?:that )?(?:{_主}) (?:spends|spent|pays|paid))?)\\?', Q):
        if len(件) < 2 and 折 is None and (not 件[0][0] > 1):
            return None
        點 = re.search(' on (?:the |his |her |their |some )?([a-z][a-z ]*?)(?: at the [a-z ]+)?\\?$', Q)
        if 點 and _八開() and (not _八點名合(點.group(1), [物 for _, 物, _, _ in 件])):
            return None
        if _四八開() and len(件) >= 2:
            點2 = re.search(' (?:on|for) (?:the |his |her |their |those |these )?([a-z][a-z \\-]*?)(?: at the [a-z ]+)?\\?$', Q)
            if 點2:
                x = 點2.group(1)
                中 = [i for i, (_, 物, _, 名) in enumerate(件) if _物鍵(物) == _物鍵(x) or _頭(物) == _頭(x) or (名 and 名 == x.lower())]
                if 中 and len(中) < len(件):
                    v2 = sum((項值[i] for i in 中)) * (1 - (折 or 0))
                    return _ok(v2, 步 + [f'所求：只算點名的 {x}＝{_數字(v2) or v2}（其他項不算）'])
                if not 中 and (not _八點名合(x, [物 for _, 物, _, _ in 件])):
                    return None
        return _ok(v, 步 + [f'所求：Σ 件數×單價＝{_數字(合) or 合}' + (f'×(1−{_數字(折) or float(折)})' if 折 else '') + f'＝{_數字(v) or v}'])
    if 折 and _四開():
        if re.fullmatch(f'How much (?:money )?(?:did|does|will|would) (?:{_主}) save(?: with the discount| because of the discount| in total)?\\?|How much (?:is|was) the discount\\?', Q):
            return _ok(合 * 折, 步 + [f'所求：省下＝{_數字(合) or 合}×{_數字(折) or float(折)}＝{_數字(合 * 折) or 合 * 折}'])
        if re.fullmatch('How much (?:do|did|would) (?:the|all the) (?:items|things|purchases) cost before the discount\\?|What (?:is|was) the total (?:cost|price) before the discount\\?', Q):
            return _ok(合, 步 + [f'所求：打折前＝Σ 件數×單價＝{_數字(合) or 合}'])
    return None

def 工時反推(q):
    q = _正二(q)
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    w = None
    每件 = {}
    數 = {}
    用, 步 = (0, [])
    人 = _人()
    for s in 全:
        for c in [x.strip() for x in re.split(',? and (?=(?:he|she|they|the|a|an) )', s.rstrip('.')) if x.strip()]:
            m = re.fullmatch(f'({_主}) (?:makes|earns|gets paid|is paid|charges|made|earned) ({_金X}) (?:an|per|every|each|a) hour(?: [a-z]+ing(?: [a-z ]+)?)?', c)
            if m:
                if not 人.綁(m.group(1)) or w is not None:
                    return None
                w = _金值(m.group(2))
                用 += 1
                步.append(f'短句：時薪 {m.group(2)}')
                continue
            m = re.fullmatch(f'There (?:is|was) an? ({_金X}) ([a-z][a-z \\-]*?) fee for (?:each|every) ([a-z][a-z \\-]*?)(?: (?:that |which )?(?:he|she|they) [a-z]+)?', c) or re.fullmatch(f'(?:Each|Every) ([a-z][a-z \\-]*?) (?:costs|has a fee of|has an? [a-z]+ fee of) ({_金X})', c)
            if m:
                if m.re.pattern.startswith('There'):
                    pr, y = (_金值(m.group(1)), m.group(3))
                else:
                    pr, y = (_金值(m.group(2)), m.group(1))
                每件[_物鍵(y)] = pr
                用 += 1
                步.append(f'短句：每件 {y} 費用 {_數字(pr)}')
                continue
            m = re.fullmatch(f'(?:If )?({_主}) (?:is applying to|applies to|is going to apply to|wants to apply to|plans to apply to|will apply to|is applying for|wants to buy|needs to buy|plans to buy) ({_量X}) ([a-z][a-z \\-]*)', c)
            if m:
                if not 人.綁(m.group(1)):
                    return None
                數[_頭(m.group(3))] = _值(m.group(2))
                用 += 1
                步.append(f'短句：件數 {m.group(2)} {m.group(3)}')
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('工時反推', c)
            return None
    if w is None or not 每件 or 用 != len(_數們(' '.join(全))) or re.search('\\d', Q):
        return None
    要 = Fraction(0)
    for y, n in 數.items():
        候 = [k for k in 每件 if _頭(k) == y or y in k.split()]
        if len(候) != 1:
            return None
        要 += n * 每件[候[0]]
    if len(數) != len(每件):
        return None
    m = re.fullmatch(f"How many hours (?:will|does|do|would|must|should) ({_主}) (?:need to|have to) [a-z]+(?: [a-z]+)? (?:to (?:cover|pay for|pay|afford|earn))(?: [a-z' ]+)?\\?", Q)
    if not m or not 人.綁(m.group(1)):
        return None
    v = 要 / w
    if v.denominator != 1:
        return None
    return _ok(v, 步 + [f'短句：要付＝Σ 件數×每件＝{_數字(要)}', f'所求：要付÷時薪＝{_數字(要)}÷{_數字(w)}＝{_數字(v)} 小時'])

def 容量需求(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    容 = 需 = None
    用, 步 = (0, [])
    for s in 句:
        s = s.rstrip('.')
        m = re.fullmatch(f'(?:A|An|Each|One|The) ([a-z][a-z \\-]*?) (?:needs|takes|requires) ({_量X}) ([a-z]+)(?: of [a-z]+)? to be (?:full|filled(?: up)?)', s) or re.fullmatch(f'(?:A|An|Each|One|The) ([a-z][a-z \\-]*?) (?:holds|can hold|contains|has a capacity of) ({_量X}) ([a-z]+)(?: of [a-z]+)?', s)
        if m:
            if 容:
                return None
            容 = (m.group(1), _值(m.group(2)), _單(m.group(3)))
            用 += 1
            步.append(f'短句：每個 {m.group(1)} 容量 {m.group(2)} {m.group(3)}')
            continue
        m = re.search(f'\\bfor ({_量X}) ([a-z]+),? (?:who|that|which) (?:each )?(?:drink|drinks|need|needs|use|uses|eat|eats) ({_量X}) ([a-z]+)(?: of [a-z]+)?(?: (?:in a|in one|per|a|each|every) day| daily| each)?$', s)
        if m and (not re.search('\\d', s[:m.start()])):
            if 需:
                return None
            需 = (_值(m.group(1)) * _值(m.group(3)), _單(m.group(4)))
            用 += 2
            步.append(f'短句：{m.group(1)} {m.group(2)} 各 {m.group(3)} {m.group(4)} → 需求 {_數字(需[0])} {需[1]}')
            continue
        if _背景(s):
            步.append(f'短句：背景：{s}')
            continue
        _除錯('容量需求', s)
        return None
    if not 容 or not 需 or 容[2] != 需[1] or (用 != len(_數們(' '.join(句)))) or re.search('\\d', 問):
        return None
    if _四開():
        mt = re.fullmatch('How many ([a-z]+)(?: of [a-z]+)? (?:do|does|will|would) (?:the|all the|these|all) ([a-z]+) (?:drink|need|use|eat)(?: in total| altogether| in all)?(?: (?:in a|in one|per|a|each|every) day| daily)?\\?', 問)
        if mt and _單(mt.group(1)) == 需[1]:
            return _ok(需[0], 步 + [f'所求：總需求＝{_數字(需[0])} {需[1]}（不除容量）'])
    m = re.match('How many ([a-z][a-z \\-]*?) (?:will|does|do|would|must|should|are|is) ', 問)
    if not m or _頭(m.group(1)) != _頭(容[0]) or (not re.search('\\b(?:fill|filled|need|needed|use|used)\\b', 問)):
        return None
    if re.search('\\b(?:week|weeks|month|months|year|years)\\b', 問):
        return None
    if 需[0] % 容[1] and (not re.search('\\bneed(?:ed)?\\b', 問)):
        return None
    v = -(-需[0] // 容[1])
    return _ok(Fraction(v), 步 + [f'所求：⌈需求 {_數字(需[0])}÷容量 {_數字(容[1])}⌉＝{v}' + ('【不整除取上整】' if 需[0] % 容[1] else '')])
_人類 = {'people', 'person', 'student', 'adult', 'child', 'kid', 'teacher', 'parent', 'guest', 'player', 'passenger', 'visitor', 'rider', 'worker'}

def _同類(a, b):
    a, b = (_頭(a), _頭(b))
    return a == b or (a in _人類 and b in _人類 and bool({'people', 'person'} & {a, b}))

def _百合(s):
    return re.sub('\\b([1-9])00 ([1-9]\\d?)\\b', lambda m: str(int(m.group(1)) * 100 + int(m.group(2))), s)

def 容量分裝(q):
    t = _百合(_正(q))
    p = _拆(t) or (([], t) if t.endswith('?') and t.count('?') == 1 and (not re.search('[.!]\\s', t)) and t.startswith('If ') else None)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    容 = None
    總 = None
    器數 = None
    已 = None
    同時 = None
    用, 步 = (0, [])
    for s in 全:
        s = re.sub("^(?:At|In|On) (?:the |a )?[a-z' ]+?, ", '', s.rstrip('.'))
        s = re.sub("^([A-Z][a-z]+), [A-Z][a-z]+'s [a-z]+, ", '\\1 ', s)
        for c in [x.strip() for x in re.split(',? and (?=(?:there|each|every|a|an|the) )', s) if x.strip()]:
            c = re.sub('^If ', '', c)
            m = re.fullmatch(f'({_量X}) ([a-z]+) can (?:ride|sit (?:in|on)|fit (?:in|on)|be seated (?:in|on)) (?:the|a) [A-Za-z][A-Za-z ]*? at (?:the same time|a time|once)', c)
            if m and 同時 is None:
                同時 = (_值(m.group(1)), m.group(2))
                用 += 1
                步.append(f'短句：同時能坐 {m.group(1)} {m.group(2)}（總容量）')
                continue
            m = re.fullmatch(f'(?:[Tt]here (?:are|is) )?({_量X}) ([a-z]+) (?:on|in) the [A-Za-z ]+? right now', c)
            if m and 已 is None:
                已 = (_值(m.group(1)), m.group(2))
                用 += 1
                步.append(f'短句：已經在上面 {m.group(1)} {m.group(2)}')
                continue
            m = re.fullmatch(f"(?:[Aa]n?|[Ee]ach|[Ee]very|[Oo]ne|[Tt]he)(?: full)? ([A-Za-z][A-Za-z' \\-]*?)(?: (?:in|on|at) (?:the|his|her|their|a) [A-Za-z ]+)? (?:can hold|holds|can seat|seats|can fit|can carry)(?: a maximum of| up to| at most)? ({_量X}) ([A-Za-z][a-z \\-]*?)(?: (?:per|in each|for each) ([a-z]+))?", c)
            if m:
                if 容:
                    return None
                器 = m.group(4) or m.group(1)
                if m.group(4) and (not re.search('\\b(?:ride|wheel)\\b', m.group(1))):
                    return None
                容 = (_頭(器), _值(m.group(2)), m.group(3))
                用 += 1
                步.append(f'短句：每個 {器} 裝 {m.group(2)} {m.group(3)}')
                continue
            m = re.fullmatch(f'[Tt]here (?:are|were|is) ({_量X}) ([a-z][a-z \\-]*?) and ({_量X}) ([a-z][a-z \\-]*?) (?:going|attending|waiting|coming)(?: [a-z ]+)?', c) or re.fullmatch(f'there (?:are|were) ({_量X}) ([a-z]+) and ({_量X}) ([a-z]+) going', c)
            if m and 總 is None:
                if not (_頭(m.group(2)) in _人類 and _頭(m.group(4)) in _人類):
                    return None
                總 = (_值(m.group(1)) + _值(m.group(3)), 'people')
                用 += 2
                步.append(f'短句：總共 {m.group(1)}＋{m.group(3)} 人')
                continue
            m = re.fullmatch(f"[Tt]here (?:are|were|is) ({_量X}) ([A-Za-z][a-z \\-]*?)(?: (?:going|attending|waiting|coming|at|in|on)(?: [a-z' ]+)?)?", c) or re.fullmatch(f'(?:(?!The\\b|An?\\b|Its?\\b|Each\\b|Every\\b)[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Yy]ou|[Aa] company|[Tt]he company)(?: [a-z]+){{0,3}}? (?:has|had|have|buys|bought|needed to move|need to move|needs to move|collected all|collected|has to move|had to move|wants to display|has to pack) ({_量X}) ([a-z][a-z \\-]*?)(?: (?:to put (?:away|into [a-z]+)|scattered [a-z ]+|across town|he wants to display|in [a-z ]+|and (?:placed|put|packed) them (?:in|into) [a-z]+))?', c)
            if m and 總 is None:
                總 = (_值(m.group(1)), m.group(2))
                用 += 1
                步.append(f'短句：總量 {m.group(1)} {m.group(2)}')
                continue
            m = re.fullmatch(f"(?:[Tt]he|[Ii]ts?) ([A-Za-z][A-Za-z' \\-]*?)(?: in [A-Za-z ]+)? (?:has|have) ({_量X}) ([a-z][a-z \\-]*?)", c) or re.fullmatch(f'({_名}|[Hh]e|[Ss]he|[Tt]hey) (?:has|have|had|bought|buys) ({_量X}) ([a-z]+) of [a-z]+', c)
            if m and 器數 is None:
                器數 = (_值(m.group(2)), _頭(m.group(3)))
                用 += 1
                步.append(f'短句：有 {m.group(2)} 個 {m.group(3)}')
                continue
            m = re.fullmatch(f'[Tt]here (?:are|is) ({_量X}) ([A-Za-z]+) already in the ([a-z]+)', c)
            if m and 已 is None:
                已 = (_值(m.group(1)), m.group(2))
                用 += 1
                步.append(f'短句：已經有 {m.group(1)} {m.group(2)}')
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('容量分裝', c)
            return None
    if 容 is None or 用 != len(_數們(' '.join(全))) or re.search('\\d', Q):
        return None
    器, N, 物 = 容
    if 總:
        if not _同類(總[1], 物):
            return None
        M = 總[0]
        m = re.fullmatch('How many ([a-z][a-z \\-]*?) (?:will|would|does|do|did|should|must) (?:he|she|they|you|we|[A-Z][a-z]+|the [a-z]+) (?:need|need to (?:make|use|buy|order|rent))(?: [a-z ]+)?\\?', Q) or re.fullmatch('How many ([a-z][a-z \\-]*?) (?:are|is) (?:needed|required)(?: [a-z ]+)?\\?', Q) or re.fullmatch('How many ([a-z][a-z \\-]*?) are full to hold all the [a-z ]+\\?', Q)
        if m and (_頭(m.group(1)) == 器 or (_頭(m.group(1)) == 'trip' and re.search('\\b(?:move|carry|bring|take)\\b', ' '.join(全)))):
            v = -(-M // N)
            return _ok(Fraction(v), 步 + [f'所求：⌈{_數字(M)}÷{_數字(N)}⌉＝{v}' + ('【不整除取上整：多出來的也要一個】' if M % N else '')])
        m = re.fullmatch('How many ([a-z][a-z \\-]*?) (?:were|are|will be|would be) (?:fully filled|full|filled(?: up)?|completely filled)\\?', Q)
        if m and _頭(m.group(1)) == 器:
            v = M // N
            return _ok(Fraction(v), 步 + [f'所求：裝滿的＝⌊{_數字(M)}÷{_數字(N)}⌋＝{v}'])
        m = re.fullmatch('How many ([a-z][a-z \\-]*?) (?:are|is|will be) (?:there )?in the (?:([a-z][a-z \\-]*?) that (?:is|was) not full|unfilled ([a-z][a-z \\-]*?))\\?', Q) or (re.fullmatch('How many ([a-z][a-z \\-]*?) (?:are|is|will be|will sit) (?:there )?(?:at|on|in) the (?:([a-z][a-z \\-]*?) that (?:is|was) not full|([a-z][a-z \\-]*?) that is not full)\\?', Q) if _四開() else None)
        if not m and _四開() and (總[1] == 'people'):
            mt = re.fullmatch('How many (?:people|persons) (?:are|were|will be) (?:going|attending|coming|waiting)(?: in total| altogether| in all)?\\?', Q)
            if mt:
                return _ok(M, 步 + [f'所求：總人數＝{_數字(M)}'])
        if m and _同類(m.group(1), 物) and (_頭(m.group(2) or m.group(3)) == 器):
            r = M % N
            return _ok(Fraction(r), 步 + [f'所求：沒滿的那個＝{_數字(M)} mod {_數字(N)}＝{_數字(r)}']) if r else None
        m = re.fullmatch('How many more ([a-z][a-z \\-]*?) (?:would|will|do|does) (?:they|he|she|you|we|[A-Z][a-z]+) need to fill(?: up)? the last ([a-z][a-z \\-]*?)\\?', Q)
        if m and _同類(m.group(1), 物) and (_頭(m.group(2)) == 器):
            r = M % N
            return _ok(Fraction(N - r), 步 + [f'所求：最後一個還差＝{_數字(N)}−({_數字(M)} mod {_數字(N)})＝{_數字(N - r)}']) if r else None
        m = re.fullmatch("How many ([a-z][a-z \\-]*?) (?:won't|will not|can't|cannot|will not be able to) (?:get on|ride|fit|get in)(?: [a-z ]+)?\\?", Q)
        if m and _同類(m.group(1), 物) and (器數 is None):
            return _ok(M - N, 步 + [f'所求：上不去＝{_數字(M)}−{_數字(N)}']) if M > N else None
        return None
    if 器數 and 器數[1] == 器:
        m = re.fullmatch('How many (?:total )?([a-z][a-z \\-]*?) can (?:ride|sit|fit|be seated|go|get on)(?: [A-Za-z ]+)?\\?', Q)
        if m and _同類(m.group(1), 物) and (not 已):
            v = N * 器數[0]
            return _ok(v, 步 + [f'所求：{_數字(器數[0])} 個×每個 {_數字(N)}＝{_數字(v)}'])
        m = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:does|do|did) ({_名}|he|she|they) have(?: in total| in all| altogether)?\\?', Q)
        if m and _同類(m.group(1), 物) and (not 已) and re.search(f'^{re.escape(m.group(2))}\\b|\\b(?:he|she|they)\\b', ' '.join(全), re.I):
            v = N * 器數[0]
            return _ok(v, 步 + [f'所求：{_數字(器數[0])} 個×每個 {_數字(N)}＝{_數字(v)}'])
        m = re.fullmatch('How many more ([a-z][a-z \\-]*?) can (?:join|ride|get on|fit|sit)(?: [A-Za-z ]+)?\\?', Q)
        if m and 已 and _同類(m.group(1), 物) and _同類(已[1], 物):
            v = N * 器數[0] - 已[0]
            return _ok(v, 步 + [f'所求：還能上＝{_數字(器數[0])}×{_數字(N)}−{_數字(已[0])}＝{_數字(v)}']) if v > 0 else None
        return None
    if 同時 and _同類(同時[1], 物) and (not 器數) and (not 總) and (not 已):
        m = re.fullmatch('How many ([a-z][a-z \\-]*?) does the [A-Za-z ]+? have\\?', Q)
        if m and _頭(m.group(1)) == 器:
            v = 同時[0] / N
            return _ok(v, 步 + [f'所求：總容量 {_數字(同時[0])}÷每個 {_數字(N)}＝{_數字(v)}']) if v.denominator == 1 else None
    if 已 and _同類(已[1], 物):
        m = re.fullmatch('How many more ([A-Za-z][a-z \\-]*?) can be (?:put|placed|added|stored)(?: in(?:to)? the [a-z]+)?\\?', Q)
        if m and _同類(m.group(1), 物):
            return _ok(N - 已[0], 步 + [f'所求：還能放＝{_數字(N)}−{_數字(已[0])}']) if N > 已[0] else None
    return None

def 問單容器(X, Q):
    if os.environ.get('每個之中單容器', '1') == '0':
        return False
    頭 = _頭(X)
    if 頭 and os.environ.get('單容器部分詞', '1') != '0':
        部分詞 = re.compile('\\b(?:in|on|from|at|inside) (?:(?:just|any|only|exactly) )?one of (?:the|these|those|her|his|their) ((?:[a-z-]+ ){0,3}[a-z-]+)(?=[?.,!]|$)', re.I)
        m = 部分詞.search(Q)
        if m and _頭(m.group(1).lower()) == 頭:
            return True
        if os.environ.get('單容器部分詞後綴', '1') != '0' and (not re.search('\\b(?:and|plus|combined|together)\\b', Q, re.I)):
            詞幹 = re.sub('\\s+(?:(?:right |immediately |just )?(?:before|after|when|once)\\s+.+|at (?:that time|first|the (?:start|end))|now|then|initially|originally|in total)[?.,!]*$', '', Q.strip(), flags=re.I)
            m = 部分詞.search(詞幹)
            if m and _頭(m.group(1).lower()) == 頭:
                return True
    return bool(頭 and re.search(f'\\b(?:in|on|from|at) (?:the|a|an|one|each|every|that) (?:[a-z-]+ ){{0,3}}{re.escape(頭)}\\b', Q, re.I))

def 每個之中(q):
    p = _拆(_百合(_正(q)))
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    量 = 單 = None
    器 = {}
    剩 = None
    段 = []
    用, 步 = (0, [])
    人 = _人()
    for s in 全:
        s = s.rstrip('.')
        m = re.fullmatch(f'({_名}|[Hh]e|[Ss]he|[Tt]hey) (?:has|have|had|owns) ({_量X}) ([a-z][a-z \\-]*)', s)
        if m and 量 is None:
            if not 人.綁(m.group(1)):
                return None
            器[_頭(m.group(3))] = _值(m.group(2))
            用 += 1
            步.append(f'短句：有 {m.group(2)} {m.group(3)}')
            continue
        m = re.search(f"\\b({_量X}) ([a-z][a-z \\-]*?) (?:from|on|in|at) each of (?:the |her |his |their )?(?:({_量X}) )?([a-z][a-z' \\-]*?)(?: (?:of|in) the [a-z ]+)?(?: daily| every day| each day)?$", s) or re.search(f'\\beach of the ({_量X}) ([a-z][a-z \\-]*?) (?:contained|contains|had|has|held|holds) ({_量X}) ([a-z][a-z \\-]*)$', s)
        if m and 量 is None:
            前 = s[:m.start()]
            if re.search('\\d', 前) or re.search('\\bfor\\b', 前[-6:]):
                return None
            if m.re.pattern.startswith('\\beach'):
                K, X, N, Y = (_值(m.group(1)), m.group(2), _值(m.group(3)), m.group(4))
                用 += 2
            else:
                N, Y, X = (_值(m.group(1)), m.group(2), m.group(4))
                if m.group(3):
                    K = _值(m.group(3))
                    用 += 2
                else:
                    K = 器.get(_頭(X))
                    if K is None:
                        return None
                    用 += 1
            if K > 1 and 問單容器(X, Q):
                return None
            量, 單 = (N * K, _頭(Y.split(' of ')[0]) if ' of ' in Y and _頭(Y.split(' of ')[0]) in ('sack', 'box', 'bag', 'basket', 'crate') else _頭(Y))
            步.append(f'短句：{_數字(K)} 個 {X} 每個 {_數字(N)} {Y} → {_數字(量)} {單}')
            continue
        m = re.fullmatch(f'(?:[Ee]ach|[Ee]very) ([a-z]+) (?:has|contains|holds|had) ({_量X}) ([a-z][a-z \\-]*?)(?: in it| inside)?', s)
        if m and 量 is not None and (_頭(m.group(1)) == 單):
            段.append((量, 單))
            量, 單 = (量 * _值(m.group(2)), _頭(m.group(3)))
            用 += 1
            步.append(f'短句：每個 {m.group(1)} {m.group(2)} {m.group(3)} → {_數字(量)} {單}')
            continue
        m = re.fullmatch(f'Now the [a-z]+ have a total(?: of)? ({_量X}) ([a-z]+) still on them', s)
        if m and 量 is not None and (_頭(m.group(2)) == 單):
            剩 = _值(m.group(1))
            用 += 1
            步.append(f'短句：還在上面 {m.group(1)} {m.group(2)}')
            continue
        if _背景(s):
            步.append(f'短句：背景：{s}')
            continue
        _除錯('每個之中', s)
        return None
    if 量 is None or 用 != len(_數們(' '.join(全))) or re.search('\\d', Q):
        return None
    m = re.match('How many ([a-z][a-z \\-]*?) (?:are|were|is|will|would|did|does|do|should|can)\\b', Q)
    if m and _四開() and (剩 is None) and (_頭(m.group(1)) != 單) and (not re.search('\\b(?:each|per|left|more|less|fewer|remain|remaining|initially|at first)\\b', Q)):
        中 = [x for x in 段 if x[1] == _頭(m.group(1))]
        if len(中) == 1 and re.fullmatch('How many [a-z][a-z \\-]*? (?:are there|were there)(?: in all| in total| altogether)?\\?', Q):
            return _ok(中[0][0], 步 + [f'所求：鏈的前段 {_數字(中[0][0])} {中[0][1]}'])
    if not m or _頭(m.group(1)) != 單 or re.search('\\b(?:each|per|left|more|less|fewer|remain|remaining)\\b', Q):
        return None
    if re.search('\\b(?:initially|at first|in the beginning|originally|at the start)\\b', Q):
        if 剩 is None:
            return None
        return _ok(量 + 剩, 步 + [f'所求：起初＝摘的 {_數字(量)}＋還在上面 {_數字(剩)}'])
    return _ok(量, 步 + [f'所求：{_數字(量)} {單}'])
_起RX = '(?:starts?|started|begins?|began)(?: the (?:week|day|month|semester|year|season))? with (?:an? (?:pack|box|crate|bag|jar|stack|batch|bundle|basket) of )?|(?:stocked|stocks|had|has|have|picked|bought|buys|got|received|baked|made|collected)(?: an? (?:pack|box|crate|bag|jar|stack|batch|bundle|basket) of)? |keeps an? [a-z]+ (?:holding|with|of) '
_出動 = '(?:sold|sells|gave away|gives away|ate|eats|used|uses|snacked on|snacks on|lost|loses|donated|donates|threw away|throws away|gave out|hands out|handed out)'
_各取動 = '(?:purchased|bought|took|borrowed|received|got|grabbed|picked up|checked out|ate)'

def 庫存帳(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    帳 = 物 = 主 = None
    給 = None
    群 = []
    四 = _四開()
    用, 步 = (0, [])
    for s in 句:
        s = s.rstrip('.')
        for c in [x.strip() for x in re.split(',? and then |, then |,? and later |,? and (?=(?:he|she|they) )|, (?=handing )', s) if x.strip()]:
            c = re.sub('^(?:[Tt]hen|[Ll]ater),? ' if 四 else '^(?:then|later) ', '', c)
            m = re.fullmatch(f"(?:(?:{_名}|Mr [A-Z][a-z]+|Mrs [A-Z][a-z]+|Ms [A-Z][a-z]+)|(?:An?|The) [a-z][a-z ]*?) (?:{_起RX}{('|collects |gathers ' if 四 else '')})({_量X}) ([a-z][a-z \\-]*?)(?: (?:for|on|from|at|in) [a-z][a-z ]*)?", c)
            if m and 帳 is None:
                帳, 物 = (_值(m.group(1)), m.group(2))
                主 = c.split()[0] if re.match(_名, c) else None
                用 += 1
                步.append(f'短句：起點 {m.group(1)} {物}')
                continue
            if 帳 is None:
                return None
            m = re.fullmatch(f'(?:{_主}|Mr [A-Z][a-z]+) (?:then |later )?{_出動} ({_量X})(?: of them| ([a-z][a-z \\-]*?))?(?: (?:at|as|during|for|to|on|in) [a-z][a-z ]*)?', c)
            if m and (not m.group(2) or _頭(m.group(2)) == _頭(物)):
                if _四七開() and 主 and (c.split()[0] != 主) and (c.split()[0].lower() not in _代詞) and (c.split()[0] != 'Mr'):
                    _除錯('庫存帳 流出主詞≠帳主', c)
                    return None
                帳 -= _值(m.group(1))
                用 += 1
                步.append(f'短句：流出 {m.group(1)} → {_數字(帳)}')
                continue
            m = re.fullmatch(f'({_量X}) ([a-z]+) each {_各取動} ({_量X}) ([a-z][a-z \\-]*?)(?: (?:for|from|at|on|in|during) [A-Za-z][A-Za-z ]*)?', c)
            if m and _頭(m.group(4)) in (_頭(物), _頭(物.split(' of ')[0])):
                v = _值(m.group(1)) * _值(m.group(3))
                帳 -= v
                用 += 2
                群.append((m.group(2), v))
                步.append(f'短句：each 倒裝 {m.group(1)} {m.group(2)}×{m.group(3)}＝{_數字(v)} 流出 → {_數字(帳)}')
                continue
            m = re.fullmatch(f'(?:(?:{_主}|Mr [A-Z][a-z]+) )?(?:then )?(?:handed|hands|gave|gives|passed|passes|handing) half of (?:the remaining(?: [a-z]+)?|what (?:is|was) left|what remains|what remained|the [a-z]+ (?:he|she|they) still (?:has|had)|the rest) to (?:her|his|their|a|the) ([a-z][a-z ]*)', c) if 四 else re.fullmatch(f'(?:{_主}|Mr [A-Z][a-z]+ )?(?:then )?(?:handed|hands|gave|gives|passed|passes|handing) half of (?:the remaining(?: [a-z]+)?|what (?:is|was) left|the [a-z]+ (?:he|she|they) still (?:has|had)|the rest) to (?:her|his|their|a|the) ([a-z][a-z ]*)', c)
            m = m or re.fullmatch(f'(?:{_主} )?(?:then )?splits what (?:is|was) left evenly', c) or re.fullmatch(f'handing one half to (?:her|his|their) ([a-z][a-z ]*)', c)
            if m:
                if 'splits' in c:
                    步.append('短句：剩下的平分兩半')
                    continue
                if 給 is not None:
                    return None
                給 = (帳 / 2, m.group(1))
                帳 -= 給[0]
                步.append(f'短句：剩下的一半給 {m.group(1)} → {_數字(給[0]) or 給[0]}')
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('庫存帳', c)
            return None
    if 帳 is None or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問):
        return None
    m = re.fullmatch('How many ([a-z][a-z \\-]*?) did (?:the |her |his |their )?([a-z][a-z ]*?) (?:get|receive)\\?', 問) or re.fullmatch('How many did (?:the |her |his |their )?([a-z][a-z ]*?) (?:get|receive)\\?', 問)
    if m:
        誰 = m.group(m.lastindex)
        if 給 is None or _頭(誰) != _頭(給[1]) or (m.lastindex == 2 and _頭(m.group(1)) != _頭(物)):
            return None
        return _ok(給[0], 步 + [f'所求：{給[1]} 收到＝{_數字(給[0]) or 給[0]}']) if 給[0].denominator == 1 else None
    m = re.fullmatch('How many ([a-z][a-z \\-]*?) (?:are|is|were) (?:left|remaining|still there)(?: (?:at|in) the [a-z ]+)?\\?', 問) or re.fullmatch('How many ([a-z][a-z \\-]*?) (?:remain|are left)(?: (?:at|in) the [a-z ]+)?\\?', 問) or re.fullmatch('How many ([a-z][a-z \\-]*?) does the [a-z ]+ still have\\?', 問)
    if m and 給 is None and (_頭(m.group(1)) in (_頭(物), _頭(物.split(' of ')[0]))):
        return _ok(帳, 步 + [f'所求：剩＝{_數字(帳)}']) if 帳 >= 0 else None
    if not 四 or any((x.startswith('短句：背景：') for x in 步)):
        return None
    m = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:does|did) ({_名}|he|she|they) (?:have|still have) (?:left|now|remaining)\\?', 問)
    if m and _頭(m.group(1)) in (_頭(物), _頭(物.split(' of ')[0])) and (m.group(2).lower() in _代詞 or m.group(2) == 主):
        return _ok(帳, 步 + [f'所求：帳主還剩＝{_數字(帳) or 帳}']) if 帳 >= 0 and 帳.denominator == 1 else None
    m = re.fullmatch('How many ([a-z][a-z \\-]*?) did (?:the|all the|these|those|all) ([a-z]+) (?:buy|purchase|take|borrow|receive|get|grab|pick up|check out|eat)(?: in total| altogether| in all)?\\?', 問)
    if m and len(群) == 1 and (_頭(m.group(2)) == _頭(群[0][0])) and (_頭(m.group(1)) in (_頭(物), _頭(物.split(' of ')[0]))):
        return _ok(群[0][1], 步 + [f'所求：{群[0][0]} 共拿走＝{_數字(群[0][1])}'])
    return None
_比詞 = {'taller': 1, 'higher': 1, 'longer': 1, 'heavier': 1, 'older': 1, 'faster': 1, 'bigger': 1, 'larger': 1, 'shorter': -1, 'lower': -1, 'lighter': -1, 'younger': -1, 'slower': -1, 'smaller': -1}
_多名 = '(?:[A-Z][a-z]+(?: [A-Z][a-z]+){0,2})'

def 比較鏈(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    邊 = []
    單 = None
    已知 = None
    前 = None
    用, 步 = (0, [])
    for s in list(句) + ([條] if 條 else []):
        s = s.rstrip('.')
        段們 = re.split(', who ', s)
        m0 = re.fullmatch(f"({_多名}|It|He|She) (?:is|are) ({_量X}) ([a-z ]+?) ({'|'.join(_比詞)}) than ({_多名})", 段們[0])
        if m0:
            a = 前 if m0.group(1) in ('It', 'He', 'She') else m0.group(1)
            if a is None:
                return None
            鏈 = [(a, m0)]
            for t in 段們[1:]:
                mt = re.fullmatch(f"(?:is|are) ({_量X}) ([a-z ]+?) ({'|'.join(_比詞)}) than ({_多名})", t)
                if not mt:
                    return None
                鏈.append((鏈[-1][1].group(鏈[-1][1].lastindex), mt))
            for a, mm in 鏈:
                g = mm.groups()
                n, u, w, b = (g[1], g[2], g[3], g[4]) if len(g) == 5 else g
                if 單 and u != 單:
                    return None
                單 = u
                邊.append((a, b, _值(n) * _比詞[w]))
                用 += 1
                步.append(f"短句：{a}＝{b}{('＋' if _比詞[w] > 0 else '−')}{n} {u}")
            continue
        m = re.fullmatch(f'({_多名}) is the [a-z]+ [a-z ]+', s)
        if m and (not re.search('\\d', s)):
            前 = m.group(1)
            步.append(f'短句：背景：{s}')
            continue
        m = re.fullmatch(f'({_多名}) (?:is|travels at|moves at|runs at|goes) ({_量X}) ([a-z ]+?)(?: tall| high| long| old| heavy)?', s)
        if m and 已知 is None:
            已知 = (m.group(1), _值(m.group(2)), m.group(3))
            用 += 1
            步.append(f'短句：{m.group(1)}＝{m.group(2)} {m.group(3)}')
            continue
        _除錯('比較鏈', s)
        return None
    if not 邊 or not 已知 or 已知[2] != 單 or (用 != len(_數們(' '.join(list(句) + ([條] if 條 else []))))):
        return None
    值 = {已知[0]: 已知[1]}
    for _ in range(len(邊) + 1):
        for a, b, d in 邊:
            if b in 值 and a not in 值:
                值[a] = 值[b] + d
            elif a in 值 and b not in 值:
                值[b] = 值[a] - d
    m = re.fullmatch(f'How (?:tall|high|fast|long|old|heavy) is ({_多名})(?:, in [a-z ]+)?\\?', Q)
    if not m or m.group(1) not in 值:
        return None
    mu = re.search(', in ([a-z ]+)\\?$', Q)
    if mu and mu.group(1) != 單:
        return None
    return _ok(值[m.group(1)], 步 + [f'所求：{m.group(1)}＝{_數字(值[m.group(1)]) or float(值[m.group(1)])} {單}'])
_期首 = '^(?:(?:In|During|By|For) )?(?:[Tt]he )?(?:first|second|third|fourth|fifth|next|following|final|last) (?:year|month|week|day),? |^(?:[Tt]he )?(?:year|month|week) after that,? |^To begin,? |^In year \\d+,? |^(?:Then|Next|After that|Later),? '
_放動 = '(?:bought|buys|set out|sets out|placed|places|hung|hangs|hanging|added|adds|purchased|purchases|put|puts|built|builds|made|makes|created|creates|planted|plants)'
_毀動 = '(?:smashed|knocked|knocked down|knocked over|broke|destroyed|ruined|cracked|blew away|blew down|ate)'

def 期帳(q):
    p = _拆(q)
    if not p or len(p[0]) < 3:
        return None
    句, 問 = p
    帳 = 物 = None
    損 = None
    用, 步 = (0, [])
    for s in 句:
        s = re.sub(_期首, '', s.rstrip('.'))
        s = re.sub('^(?:(?:In|During) (?:the )?(?:first|second|third|fourth|fifth|final|last|next) (?:year|month|week)|To begin),? ', '', s)
        for c in [x.strip() for x in re.split(',? though |,? but |, which |, and (?=they )|,? and (?=(?:set|put|placed|hung) them )', s) if x.strip()]:
            c = re.sub(' (?:during|in) the (?:first|second|third|fourth|final|last|next) (?:year|month|week)$', '', c)
            m = re.fullmatch(f'(?:{_主}|Mr [A-Z][a-z]+|Mrs [A-Z][a-z]+) (?:then |also )?(?:started by |began by )?{_放動} ({_量X}) (?:(more|additional|new|extra) )?([a-z][a-z \\-]*?)(?: (?:there|on [a-z ]+|in [a-z ]+|to [a-z ]+|outside))?', c)
            if m and ' as many ' not in c:
                if 帳 is None:
                    if m.group(2):
                        return None
                    帳, 物 = (_值(m.group(1)), m.group(3))
                elif _頭(m.group(3)) != _頭(物):
                    return None
                else:
                    帳 += _值(m.group(1))
                用 += 1
                損 = None
                步.append(f'短句：放 {m.group(1)} {m.group(3)} → {_數字(帳)}')
                continue
            if 帳 is None:
                if _背景(c):
                    步.append(f'短句：背景：{c}')
                    continue
                return None
            m = re.fullmatch(f'(?:{_主}|Mr [A-Z][a-z]+) (?:then )?([a-z]+) the (?:number|amount) of ([a-z][a-z \\-]*?)(?: [a-z ]+)?', c)
            if m and 倍數詞(m.group(1)) and (_頭(m.group(2)) == _頭(物)):
                帳 *= 倍數詞(m.group(1))
                步.append(f'短句：{m.group(1)} → {_數字(帳)}')
                continue
            m = re.fullmatch(f'(?:[A-Za-z]+ )?(?:[a-z]+ ){{0,4}}?{_毀動}(?: down| over| off)? ({_量X}) of them(?: off| down| over)?', c)
            if m:
                v = _值(m.group(1))
                帳 -= v
                損 = v
                用 += 1
                步.append(f'短句：完蛋 {m.group(1)} → {_數字(帳)}')
                continue
            m = re.fullmatch(f'(?:{_主}|Mr [A-Z][a-z]+) (?:then )?{_放動} (twice|thrice|half|\\d+ times) as many (?:new |replacement |more )?([a-z][a-z \\-]*?) as (?:had|were|was)(?: been)? (?:smashed|shattered|broken|destroyed|lost|knocked [a-z]+|damaged|cracked|ruined|eaten|blown away)(?: (?:the (?:previous|prior) (?:year|month|week)|the (?:year|month|week) before|before))?(?: [a-z ]+)?', c)
            if m:
                if 損 is None or _頭(m.group(2)) != _頭(物):
                    return None
                k = {'twice': 2, 'thrice': 3, 'half': Fraction(1, 2)}.get(m.group(1)) or _值(m.group(1).split()[0])
                帳 += k * 損
                用 += bool(re.match('\\d', m.group(1)))
                步.append(f'短句：補 {m.group(1)}×上一筆完蛋 {_數字(損)} → {_數字(帳)}')
                損 = None
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('期帳', c)
            return None
    if 帳 is None or 用 != len(_數們(' '.join(句))):
        return None
    Q = re.sub('^(?:After (?:these|the) \\d+ (?:years|months|weeks),? |When the \\d+ (?:years|months|weeks) were over,? )', '', 問)
    Q = re.sub(' at the end of the \\d+ (?:years|months|weeks)\\?$', '?', Q)
    if re.search('\\d', Q):
        return None
    m = re.fullmatch('[Hh]ow many ([a-z][a-z \\-]*?) (?:were|are|was) (?:there )?(?:in|on|hanging on|at) (?:his|her|their|the) [a-z ]+\\?', Q)
    if not m or _頭(m.group(1)) != _頭(物) or 帳 < 0:
        return None
    return _ok(帳, 步 + [f'所求：期末 {物}＝{_數字(帳)}'])
_行動 = '(?:rowed|rows|walked|walks|ran|runs|drove|drives|biked|bikes|cycled|cycles|swam|swims|hiked|hikes|traveled|travels|travelled|sailed|sails|covered|covers|went|goes|jogged|jogs|paddled|paddles)'

def 段程累加(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    段, 全程, 單, 用, 步 = ([], None, None, 0, [])
    人 = _人()
    for s in 句:
        s = re.sub('^(?:Starting in the morning|In the morning|First|Then|After that|Later),? ', '', s.rstrip('.'))
        for c in [x.strip() for x in re.split(',? and (?=(?:was|is|then|he|she|they) )|, only (?:stopping|resting|pausing)[a-z ]*? before |,? before |, then ', s) if x.strip()]:
            c = re.sub(' (?:on|during) (?:a|the)(?: [a-z]+){1,3}$', '', re.sub('^(?:then|and then|also) ', '', c))
            m = re.fullmatch(f'(?:({_主}) )?(?:{_行動} and )?(?:was|is) ({_量X}) (miles|kilometers|km|meters|feet|yards) (?:away )?from (?:his|her|their|the) (?:starting point|start|house|home|camp)', c)
            if m:
                if m.group(1) and (not 人.綁(m.group(1))):
                    return None
                段.append(_值(m.group(2)))
                單 = 單 or m.group(3)
                用 += 1
                步.append(f'短句：已走 {m.group(2)} {m.group(3)}（離起點）')
                continue
            m = re.fullmatch(f'(?:({_主}) )?(?:continued|went on|kept going|{_行動})(?: for)? (?:another|an additional|a further) ({_量X}) (miles|kilometers|km|meters|feet|yards)(?: [a-z ]+)?', c)
            if m:
                if m.group(1) and (not 人.綁(m.group(1))):
                    return None
                if 單 and m.group(3) != 單:
                    return None
                段.append(_值(m.group(2)))
                單 = 單 or m.group(3)
                用 += 1
                步.append(f'短句：再加 {m.group(2)} {m.group(3)}')
                continue
            m = re.fullmatch(f'(?:({_主}) )?(?:covering|covered|traveling|travelling|traveled|walking|walked|rowing|rowed|running|ran|driving|drove|finishing|finished|completing|completed|{_行動}) the (?:remaining|last|final) ({_量X}) (miles|kilometers|km|meters|feet|yards)(?: [a-z ]+)?', c)
            if m:
                if 單 and m.group(3) != 單:
                    return None
                段.append(_值(m.group(2)))
                單 = 單 or m.group(3)
                用 += 1
                步.append(f'短句：最後一段（the remaining＝行程剩下的那段，動詞是走完它 → 加）{m.group(2)} {m.group(3)}')
                continue
            m = re.fullmatch(f'(?:The|His|Her|Their) (?:trip|journey|route|race|course|hike|ride) is ({_量X}) (miles|kilometers|km|meters|feet|yards)(?: long)?', c)
            if m and 全程 is None:
                全程 = _值(m.group(1))
                單 = 單 or m.group(2)
                用 += 1
                步.append(f'短句：全程 {m.group(1)} {m.group(2)}')
                continue
            m = re.fullmatch(f'({_主}) (?:then )?{_行動}(?: for)? ({_量X}) (miles|kilometers|km|meters|feet|yards)(?: [a-z ]+)?', c)
            if m:
                if not 人.綁(m.group(1)) or (單 and m.group(3) != 單):
                    return None
                段.append(_值(m.group(2)))
                單 = 單 or m.group(3)
                用 += 1
                步.append(f'短句：走 {m.group(2)} {m.group(3)}')
                continue
            if _背景(c):
                步.append(f'短句：背景：{c}')
                continue
            _除錯('段程累加', c)
            return None
    if len(段) < 2 or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問):
        return None
    Σ = sum(段)
    if re.fullmatch("What(?:'s| is| was) the total distance (?:covered|traveled|travelled|rowed|walked|run|driven)(?: by [A-Za-z ]+)?(?: on (?:his|her|their|the) [a-z]+)?\\?", 問) or re.fullmatch(f'How (?:far|many (?:miles|kilometers|meters|feet|yards)) did ({_主}) (?:{_行動}|travel|go|cover)(?: in total| altogether| in all)?(?: [a-z ]+)?\\?', 問):
        if 全程 is not None:
            return None
        return _ok(Σ, 步 + [f"所求：全部段相加＝{'＋'.join((_數字(x) for x in 段))}＝{_數字(Σ)} {單}"])
    if 全程 is not None and re.fullmatch('How (?:many (?:miles|kilometers|meters|feet|yards)|far) (?:are|is|does (?:he|she|they) (?:still )?have)(?: still)? (?:left|remaining)(?: to [a-z]+)?\\?', 問):
        v = 全程 - Σ
        return _ok(v, 步 + [f'所求：剩下＝全程 {_數字(全程)}−已走 {_數字(Σ)}＝{_數字(v)}（問 remaining／left＝減）']) if v >= 0 else None
    return None
_疊動 = '(?:stack|store|put|pack|place|arrange|stock|fit|shelve)'

def 層疊容量(q):
    t = _正(q)
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    人 = _人()
    總 = 容 = None
    步, 用 = ([], 0)
    for s in 句:
        s = s.rstrip('.')
        m = re.fullmatch(f'({_主}) (?:needs|has|wants|needed|had) to {_疊動} ({_量X}) ([a-z]+)', s)
        if m and 總 is None:
            if not 人.綁(m.group(1)):
                return None
            總 = (_值(m.group(2)), m.group(3))
            用 += 1
            步.append(f'短句：總量 {m.group(2)} {m.group(3)}')
            continue
        m = re.fullmatch(f'(?:On|In) each ([a-z]+), ({_主}) can {_疊動} ({_量X}) ([a-z]+)(?: [a-z\\-]+)? and ({_量X}) (?:sets|rows|stacks|columns|piles|layers) of (?:[a-z\\-]+ )*?([a-z]+)(?: (?:side by side|side-by-side|next to each other|in a row|across|vertically|horizontally))?', s)
        if m and 容 is None:
            if not 人.綁(m.group(2)) or _頭(m.group(4)) != _頭(m.group(6)):
                return None
            容 = (m.group(1), _值(m.group(3)) * _值(m.group(5)), m.group(4))
            用 += 2
            步.append(f'短句：每個 {m.group(1)} 容量＝{m.group(3)}×{m.group(5)}＝{_數字(容[1])} {m.group(4)}（一疊 A 個 × 並排 B 疊）')
            continue
        _除錯('層疊容量', s)
        return None
    if not 總 or not 容 or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問) or (_頭(總[1]) != _頭(容[2])):
        return None
    m = re.fullmatch('How many ([a-z]+) (?:does|will|would|do) ([A-Za-z]+) need(?: [a-z ]+)?\\?', 問)
    if not m and _四開():
        mt = re.fullmatch(f'How many ([a-z]+) (?:can|could|does|will) ({_主}) {_疊動} (?:on|in) each ([a-z]+)\\?', 問)
        if mt and _頭(mt.group(1)) == _頭(容[2]) and (_頭(mt.group(3)) == _頭(容[0])) and 人.綁(mt.group(2)):
            return _ok(容[1], 步 + [f'所求：每個 {容[0]} 裝＝{_數字(容[1])} {容[2]}'])
    if not m or _頭(m.group(1)) != _頭(容[0]) or (not 人.綁(m.group(2))) or (容[1] <= 0):
        return None
    v = -(-總[0] // 容[1])
    return _ok(v, 步 + [f'所求：要幾個 {容[0]}＝⌈{_數字(總[0])}÷{_數字(容[1])}⌉＝{_數字(v)}（要裝得下全部 → 進位）'])
族們 = (('花錢平均', 花錢平均), ('完蛋均分', 完蛋均分), ('活動累加', 活動累加), ('製造用量', 製造用量), ('高度鏈', 高度鏈), ('放入帳', 放入帳), ('剩餘分給', 剩餘分給), ('百分比其餘', 百分比其餘), ('新舊交易', 新舊交易), ('每期時間', 每期時間), ('逐期倍增', 逐期倍增), ('超過折扣', 超過折扣), ('交易帳', 交易帳), ('物品帳', 物品帳), ('各取合計', 各取合計), ('距離段', 距離段), ('頻率覆蓋', 頻率覆蓋), ('持續事件', 持續事件), ('定比減重', 定比減重), ('碼平均', 碼平均), ('碼上限', 碼上限), ('反推帳', 反推帳), ('店賣', 店賣), ('容量分數', 容量分數), ('分段計價', 分段計價), ('週頻帳', 週頻帳), ('持續列', 持續列), ('件價合計', 件價合計), ('工時反推', 工時反推), ('容量需求', 容量需求), ('容量分裝', 容量分裝), ('每個之中', 每個之中), ('庫存帳', 庫存帳), ('比較鏈', 比較鏈), ('期帳', 期帳), ('段程累加', 段程累加), ('層疊容量', 層疊容量))
第二任族 = {'交易帳', '物品帳', '各取合計', '距離段', '頻率覆蓋', '持續事件', '定比減重', '碼平均', '碼上限', '反推帳', '店賣', '容量分數', '分段計價'}
第三任族 = {'週頻帳', '持續列', '件價合計', '工時反推', '容量需求', '容量分裝', '每個之中', '庫存帳', '比較鏈', '期帳', '段程累加', '層疊容量'}
觸發詞 = {'花錢平均': {'to spend on'}, '完蛋均分': {430}, '活動累加': {440}, '製造用量': {441}, '高度鏈': {442}, '放入帳': {443}, '剩餘分給': {412}, '找零': {422}, '百分比其餘': {'%'}, '目標帳': {430, 411, 446}, '店帳': {447}, '新舊交易': {423}, '每期時間': {416, 'every day for', 'a day for', 'each day for'}, '逐期倍增': {415}, '超過折扣': {417}, '交易帳': {420, 421, 422, 423, '$', 'dollars', 'cents', 'dollar'}, '物品帳': {430, 450, 412, 451, 'left', 'remain', 'remains', 'remaining', 'have'}, '各取合計': {451, 'each'}, '距離段': {452, 453, 454}, '頻率覆蓋': {455}, '持續事件': {456}, '定比減重': {'weight every', 'weight each'}, '碼平均': {410}, '碼上限': {409, 407, 'the most', 'maximum number'}, '反推帳': {'some'}, '店賣': {447, 'off each', 'sells each'}, '容量分數': {'capacity', 'to be full'}, '分段計價': {'per night', 'per day'}, '週頻帳': {455, 'a week', 'per week', 'weekly', 'week'}, '持續列': {456, 'lasting', 'last', 'lasts'}, '件價合計': {451, 'each', '$', 'dollars', 'cents', 'at'}, '工時反推': {'an hour', 'per hour', 'a hour'}, '容量需求': {'to be full', 'to be filled'}, '容量分裝': {'can hold', 'holds', 'can seat', 'can fit', 'can carry', 'can ride'}, '每個之中': {'each of'}, '庫存帳': {'each', 'half of', 'what is left', 'what was left', 'left', 'remain', 'still have'}, '比較鏈': {'taller than', 'higher than', 'faster than', 'older than', 'heavier than', 'longer than', 'shorter than', 'slower than', 'younger than'}, '期帳': {430, 450, 'as many', 'smashed', 'knocked', 'cracked'}, '段程累加': {'another', 'remaining', 'starting point'}, '層疊容量': {'on each', 'in each'}}
族來源 = {'花錢平均': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第3條（錢和花錢）＋第1條（平均）', '實作': '使用者規則線第一任'}, '完蛋均分': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第2條（東西掉到地上＝完蛋）', '實作': '使用者規則線第一任'}, '活動累加': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第4條（活動轉成事件；K times as many）', '實作': '使用者規則線第一任'}, '製造用量': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第5條（製造句）', '實作': '使用者規則線第一任'}, '高度鏈': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第6條（tall＝物理高度）', '實作': '使用者規則線第一任'}, '放入帳': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第7條（放入）＋第8條（定期好處）', '實作': '使用者規則線第一任'}, '剩餘分給': {'誰': '使用者', '時間': '12-04 01:37', '依據': ' 12-04 01:37 第1條（what is left＝剩餘）', '實作': '使用者規則線第一任'}, '找零': {'誰': '使用者', '時間': '12-04 01:37', '依據': ' 12-04 01:37 第2條（零錢／找零／付錢）', '實作': '使用者規則線第一任'}, '百分比其餘': {'誰': '使用者', '時間': '12-04 01:37', '依據': ' 12-04 01:37 第5條（百分比分類＋其餘）', '實作': '使用者規則線第一任'}, '目標帳': {'誰': '使用者', '時間': '12-04 01:37', '依據': ' 12-04 01:37 第6條（created／placed on）＋第7條（quadrupled 倍數詞根）＋第8條（完蛋擴充：扣指定量、搶救加回）', '實作': '使用者規則線第一任'}, '店帳': {'誰': '使用者', '時間': '12-04 01:37', '依據': ' 12-04 01:37 第10條（A has 的 A 可以是組織／商店）', '實作': '使用者規則線第一任'}, '新舊交易': {'誰': '使用者', '時間': '12-04 01:56', '依據': ' 12-04 01:56（新舊替換；交易＝現付＋延遲付 owes）', '實作': '使用者規則線第一任'}, '每期時間': {'誰': '使用者', '時間': '12-04 01:56', '依據': ' 12-04 01:56（時間單位直接寫成詞：週＝7 天；on each of X）', '實作': '使用者規則線第一任'}, '逐期倍增': {'誰': '使用者', '時間': '12-04 01:56', '依據': ' 12-04 01:56（num-X 通式；Every subsequent＝之後每期重複）', '實作': '使用者規則線第一任'}, '超過折扣': {'誰': '（使用者授權）', '時間': '12-04 02:11', '依據': ' 12-04 02:11（照建議）：exceeds N＝超過 N 的部分', '實作': '使用者規則線第一任'}, '交易帳': {'誰': '使用者', '時間': '12-04 01:05／01:37／01:56', '依據': ' 12-04 01:05 第3條（錢和花錢）、01:37 第2條（零錢／找零／付錢）、01:56（交易＝現付＋延遲付）；放寬自 花錢平均／找零', '實作': '使用者規則線第二任'}, '物品帳': {'誰': '使用者', '時間': '12-04 01:05／01:37／02:53', '依據': ' 12-04 01:05 第2條（完蛋）＋第5條（製造用量）、01:37「完蛋概念擴充」（broke／threw away 都連到完蛋，沒說明就扣掉）、02:53 each 的倒裝；放寬自 完蛋均分／剩餘分給／目標帳／製造用量', '實作': '使用者規則線第二任'}, '各取合計': {'誰': '使用者', '時間': '12-04 02:53', '依據': ' 12-04 02:53 each 的倒裝（train-3159）', '實作': '使用者規則線第二任'}, '距離段': {'誰': '使用者', '時間': '12-04 02:53', '依據': ' 12-04 02:53 三個基礎詞：distance between／2/3 longer than／is the same, N（train-1759）', '實作': '使用者規則線第二任'}, '頻率覆蓋': {'誰': '使用者', '時間': '12-04 02:53', '依據': ' 12-04 02:53 頻率假設蓋掉 each day（train-770）', '實作': '使用者規則線第二任'}, '持續事件': {'誰': '使用者', '時間': '12-04 02:53', '依據': ' 12-04 02:53 lasting＝N 個連續事件各持續 M（train-1044）', '實作': '使用者規則線第二任'}, '定比減重': {'誰': '使用者', '時間': '12-04 02:19／02:53', '依據': ' 12-04 02:19 爭議題（train-483 兩讀法）＋02:53 雙意題要教會至少一種讀法；答讀法①、通報讀法②', '實作': '使用者規則線第二任'}, '碼平均': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第1條（算術與不等式：平均 average／on average／mean）；用高層碼 410 序列比對', '實作': '使用者規則線第二任'}, '碼上限': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第1條（at most／no more than／at least）；用高層碼 409／407 序列比對', '實作': '使用者規則線第二任'}, '反推帳': {'誰': '使用者', '時間': '12-04 01:05／01:37', '依據': ' 12-04 01:05 第2條（完蛋）＋01:37 第1條（剩餘＝當下餘量）：帳倒著問（起點或一筆事件 some、終態已知）', '實作': '使用者規則線第二任'}, '店賣': {'誰': '使用者', '時間': '12-04 01:37', '依據': ' 12-04 01:37 第10條（A has 的 A 可以是商店）＋01:05 第3條（錢）：店每件賺 X×賣 N', '實作': '使用者規則線第二任'}, '容量分數': {'誰': '', '時間': '12-04 03:47', '依據': '47 手拆 train-646（capacity of N 跟 needs N to be full 同一個容量概念；F of its capacity；If 子句當事實＝ 12-04 01:56）', '實作': '使用者規則線第二任'}, '週頻帳': {'誰': '使用者', '時間': '12-04 02:53', '依據': ' 12-04 02:53 頻率（頻率假設蓋掉 each day）＋each 倒裝；放寬自 頻率覆蓋（NIM／GSM 拒答 times a week／closed N days a week／After N weeks）', '實作': '使用者規則線第三任'}, '持續列': {'誰': '使用者', '時間': '12-04 02:53', '依據': ' 12-04 02:53 lasting（N 個連續事件各持續 M）；放寬自 持續事件（多群 plus、each lasting、$ for every half-hour 時間率）', '實作': '使用者規則線第三任'}, '件價合計': {'誰': '使用者', '時間': '12-04 01:05／02:53', '依據': ' 12-04 01:05 第3條（錢）＋02:53 each 倒裝（that each cost／N 人 each gave）；錯題公開區 train-3463／1521／1193／489／65', '實作': '使用者規則線第三任'}, '工時反推': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 第3條（錢和花錢）：要付÷時薪；錯題公開區 train-3035', '實作': '使用者規則線第三任'}, '容量需求': {'誰': '', '時間': '12-04', '依據': '容量概念（47 train-646 capacity／to be full）＋人數×每人需求；錯題公開區 train-2128', '實作': '使用者規則線第三任'}, '容量分裝': {'誰': '', '時間': '12-04', '依據': '容量概念（can hold／can seat）：要幾個取上整、裝滿幾個取下整、餘數、還差；外池拒答 can hold 族', '實作': '使用者規則線第三任'}, '每個之中': {'誰': '使用者', '時間': '12-04 01:56', '依據': ' 12-04 01:56 on each of X＝X 裡每一個（×N）＋02:53 each 倒裝；for each of 不收（可能是每項一組）', '實作': '使用者規則線第三任'}, '庫存帳': {'誰': '', '時間': '12-04', '依據': '第六輪 NIM 變形（店帳／剩餘分給 種子換說法）＋ what is left＝剩餘、A has 的 A 可以是商店、02:53 each 倒裝', '實作': '使用者規則線第三任'}, '比較鏈': {'誰': '使用者', '時間': '12-04 01:05', '依據': ' 12-04 01:05 比高度很常出現＋算術詞「比較」；第六輪 NIM 變形（高度鏈 種子換多字名、換 faster）', '實作': '使用者規則線第三任'}, '期帳': {'誰': '使用者', '時間': '12-04 01:37', '依據': ' 12-04 01:37 created／placed、倍數詞根、完蛋擴充；第六輪 NIM 變形（目標帳 種子換情境詞）', '實作': '使用者規則線第三任'}, '段程累加': {'誰': '', '時間': '12-04 :47', '依據': '47 手拆 train-1349：was N away from starting point＝已走；another＝再加；cover the remaining N＝最後一段要加；問 remaining／left＋全程＝減', '實作': '使用者規則線第三任'}, '層疊容量': {'誰': '', '時間': '12-04 :47', '依據': '47 手拆 train-1384：On each shelf can stack A … and B sets of …＝每個容量 A×B；How many shelves does he need＝⌈總÷容量⌉；問 on each＝不除', '實作': '使用者規則線第三任'}, '分段計價': {'誰': '', '時間': '12-04 03:47', '依據': '47 手拆 train-1834（序數列天數；shares with N friends＝N＋1 人分攤；$X total＝整組價）＋ 12-04 01:05 第3條（錢和花錢）', '實作': '使用者規則線第二任'}}
螺旋宣告 = [{'名': '使用者規則一·花錢平均', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['預算', '購買', '剩', '平均'], '寫': ['交卷'], '開關': '--不要使用者規則一花錢平均', '來源': ''}, {'名': '使用者規則一·完蛋均分', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': ['擁有', '均分', '完蛋'], '寫': ['交卷'], '開關': '--不要使用者規則一完蛋均分', '來源': ''}, {'名': '使用者規則一·活動累加', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': ['事件', '倍數'], '寫': ['交卷'], '開關': '--不要使用者規則一活動累加', '來源': ''}, {'名': '使用者規則一·製造用量', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['做出', '速率', '屬於'], '寫': ['交卷'], '開關': '--不要使用者規則一製造用量', '來源': ''}, {'名': '使用者規則一·高度鏈', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['屬性', '比較'], '寫': ['交卷'], '開關': '--不要使用者規則一高度鏈', '來源': ''}, {'名': '使用者規則一·放入帳', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': ['存起來', '增加', '百分比'], '寫': ['交卷'], '開關': '--不要使用者規則一放入帳', '來源': ''}, {'名': '使用者規則一·剩餘分給', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': ['擁有', '用掉', '剩下', '送出'], '寫': ['交卷'], '開關': '--不要使用者規則一剩餘分給', '來源': ''}, {'名': '使用者規則一·找零', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['購買', '單價', '付出'], '寫': ['交卷'], '開關': '--不要使用者規則一找零', '來源': ''}, {'名': '使用者規則一·百分比其餘', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['擁有', '佔比', '剩下'], '寫': ['交卷'], '開關': '--不要使用者規則一百分比其餘', '來源': ''}, {'名': '使用者規則一·目標帳', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': ['做出', '存起來', '倍數', '壞掉'], '寫': ['交卷'], '開關': '--不要使用者規則一目標帳', '來源': ''}, {'名': '使用者規則一·店帳', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['擁有', '賣出', '買進'], '寫': ['交卷'], '開關': '--不要使用者規則一店帳', '來源': ''}, {'名': '使用者規則一·新舊交易', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 5, '吃': ['賣出', '付出', '延遲付', '倍數'], '寫': ['交卷'], '開關': '--不要使用者規則一新舊交易', '來源': ''}, {'名': '使用者規則一·每期時間', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['速率', '時間單位', '全稱'], '寫': ['交卷'], '開關': '--不要使用者規則一每期時間', '來源': ''}, {'名': '使用者規則一·逐期倍增', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': ['倍數', '定期事件', '門檻'], '寫': ['交卷'], '開關': '--不要使用者規則一逐期倍增', '來源': ''}, {'名': '使用者規則一·超過折扣', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 3, '吃': ['單價', '超過', '打折'], '寫': ['交卷'], '開關': '--不要使用者規則一超過折扣', '來源': '（照建議）'}] + [{'名': f'使用者規則一·{名}', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': 吃, '寫': ['交卷'], '開關': f'--不要使用者規則一{名}（使用者規則二=0 全關第二任族）', '來源': '使用者規則線第二任'} for 名, 吃 in (('交易帳', ['擁有', '購買', '付出', '收入', '找零']), ('物品帳', ['擁有', '完蛋', '消耗', '得到', '用量']), ('各取合計', ['全稱', '倍數']), ('距離段', ['距離', '比較']), ('頻率覆蓋', ['速率', '頻率']), ('持續事件', ['事件', '持續']), ('定比減重', ['比例', '定期事件']), ('碼平均', ['平均']), ('碼上限', ['不等式', '容量']), ('反推帳', ['擁有', '完蛋', '未知']), ('店賣', ['組織主詞', '賣出']), ('容量分數', ['容量', '比例']), ('分段計價', ['付出', '分攤', '時間單位']))] + [{'名': f'使用者規則一·{名}', '檔': '英文樣板_使用者規則一.py', '層': 'L₁', '階': 4, '吃': 吃, '寫': ['交卷'], '開關': f'--不要使用者規則一{名}（使用者規則三=0 全關第三任族）', '來源': '使用者規則線第三任'} for 名, 吃 in (('週頻帳', ['頻率', '速率', '全稱']), ('持續列', ['事件', '持續', '速率']), ('件價合計', ['購買', '單價', '全稱']), ('工時反推', ['付出', '速率']), ('容量需求', ['容量', '全稱']), ('容量分裝', ['容量', '取整']), ('每個之中', ['全稱', '倍數']), ('庫存帳', ['擁有', '送出', '剩下']), ('比較鏈', ['比較']), ('期帳', ['做出', '倍數', '完蛋']), ('段程累加', ['距離', '剩下']), ('層疊容量', ['容量', '取整']))]

def 觸發(名, q):
    t = q.lower()
    for w in 觸發詞.get(名, ()):
        if isinstance(w, int):
            if w in 碼集(q):
                return True
        elif w in t if ' ' in w or not w.isalpha() else re.search(f'\\b{w}\\b', t):
            return True
    return False

def 試(q):
    if 全關():
        return None
    if os.environ.get('使用者規則四') != '0':
        return _族試(q)
    關二 = os.environ.get('使用者規則二') == '0'
    關三 = os.environ.get('使用者規則三') == '0'
    for 名, f in 族們:
        if f'--不要使用者規則一{名}' in sys.argv or (關二 and 名 in 第二任族) or (關三 and 名 in 第三任族) or (not 觸發(名, q)):
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
_序倍 = {'second': 2, 'other': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_幣 = {'penny': 1, 'pennies': 1, 'nickel': 5, 'nickels': 5, 'dime': 10, 'dimes': 10, 'quarter': 25, 'quarters': 25, 'half-dollar': 50, 'half-dollars': 50}

def _N詞(s):
    s = s.strip().lower()
    if re.fullmatch(_量X, s):
        return _值(s)
    return _數詞值(s) if re.fullmatch(_數詞, s) else None

def 容量用量(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    人 = 天 = 率 = 容 = None
    用, 步 = (0, [])
    for s in 句:
        s = s.rstrip('.')
        m = re.fullmatch(f'({_量X}) (?:families|groups|teams|classes|couples) of ({_量X}) (?:people|persons|members|students|friends)(?: [a-z ]+?)?(?: for ({_量X}) days)?', s) or re.fullmatch(f'({_量X}) (?:people|persons|friends|students|campers|guests)()(?: [a-z ]+?)?(?: for ({_量X}) days)?', s)
        if m and 人 is None:
            人 = _值(m.group(1)) * (_值(m.group(2)) if m.group(2) else 1)
            用 += 1 + bool(m.group(2))
            if m.group(3):
                天 = _值(m.group(3))
                用 += 1
            步.append(f'短句：人數＝{m.group(1)}' + (f'×{m.group(2)}' if m.group(2) else '') + f'＝{_數字(人)}' + (f'；{m.group(3)} 天' if m.group(3) else ''))
            continue
        m = re.fullmatch(f'(?:Everyone|Every person|Each person|Each of them|They each|Each guest|Each camper) (?:uses|use|needs|need|goes through) ({_量X}) ([a-z][a-z \\-]*?) (?:a|per|each) day(?: [a-z ,]+)?', s)
        if m and 率 is None:
            率 = (_值(m.group(1)), _頭(m.group(2)))
            用 += 1
            步.append(f'短句：每人每天 {m.group(1)} {m.group(2)}')
            continue
        m = re.fullmatch(f'(?:The|A|An|Each) ([a-z][a-z \\-]*?) can (?:hold|wash|fit|take|carry) ({_量X}) ([a-z][a-z \\-]*?) (?:per|in each|in one|each|a) (load|trip|batch|cycle|run)', s)
        if m and 容 is None:
            容 = (_值(m.group(2)), _頭(m.group(3)), m.group(4))
            用 += 1
            步.append(f'短句：容量 每 {m.group(4)} {m.group(2)} {m.group(3)}')
            continue
        _除錯('容量用量', s)
        return None
    if not (人 and 天 and 率 and 容) or 率[1] != 容[1] or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問):
        return None
    m = re.fullmatch('How many (loads|trips|batches|cycles|runs)(?: of [a-z]+)? (?:will it take|does it take|are needed|will be needed|will they need|do they need)(?: to [a-z ]+)?\\?', 問)
    if not m or _單(m.group(1)) != 容[2]:
        return None
    總 = 人 * 率[0] * 天
    v = -(-總 // 容[0])
    return _ok(Fraction(v), 步 + [f'短句：總量＝{_數字(人)}×{_數字(率[0])}×{_數字(天)}＝{_數字(總)} {率[1]}', f'所求：⌈{_數字(總)}÷{_數字(容[0])}⌉＝{v}'])

def 每第N個(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    容 = 隔 = None
    用, 步 = (0, [])
    for s in 全:
        s = s.rstrip('.')
        m = re.search(f'\\bin (?:bulk )?([a-z]+(?: [a-z]+)?) of ({_量X}) ([a-z]+)$', s)
        if m and 容 is None and re.match('(?:The|A|An|[A-Z][a-z]+) ', s):
            容 = (m.group(1), _值(m.group(2)), _頭(m.group(3)))
            用 += 1
            步.append(f'短句：每個 {m.group(1)} 裝 {m.group(2)} {m.group(3)}')
            continue
        m = re.fullmatch('every (second|other|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) ([a-z]+) (?:buys|gets|takes|orders) (?:a|one) ([a-z]+)(?: of [a-z ]+)?', s, re.I)
        if m and 隔 is None:
            隔 = (_序倍[m.group(1).lower()], _頭(m.group(2)), _頭(m.group(3)))
            步.append(f'短句：每 {隔[0]} 個 {m.group(2)} 買 1 個 {m.group(3)}')
            continue
        if _背景(s):
            步.append(f'短句：背景：{s}')
            continue
        return None
    if not 容 or not 隔 or 隔[2] != 容[2]:
        return None
    m = re.fullmatch(f'How many ([a-z]+(?: [a-z]+)?)(?: of [a-z ]+)? (?:will|does|do|should|would) (?:the [a-z]+|they|he|she) need to (?:order|buy|get)(?: for (?:their|the|its) ({_量X})(?: [a-z]+)* ([a-z]+))\\?', Q)
    if not m or _頭(m.group(1)) != _頭(容[0]) or _頭(m.group(3)) != 隔[1] or (用 + 1 != len(_數們(' '.join(全) + ' ' + Q))):
        return None
    人 = _值(m.group(2))
    件 = 人 / 隔[0]
    if 件.denominator != 1:
        return None
    v = -(-件 // 容[1])
    return _ok(Fraction(v), 步 + [f'短句：{_數字(人)} 個 {隔[1]}÷{隔[0]}＝{_數字(件)} {隔[2]}', f'所求：⌈{_數字(件)}÷{_數字(容[1])}⌉＝{v} {容[0]}'])

def 容量剩餘(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    人 = 件 = 重 = 容 = None
    用, 步 = (0, [])
    for s in 句:
        s = s.rstrip('.')
        m = re.fullmatch(f'There (?:are|were) ({_量X}) (people|persons|passengers|students|travelers|tourists)(?: [a-z ]+)?', s)
        if m and 人 is None:
            人 = _值(m.group(1))
            用 += 1
            步.append(f'短句：{m.group(1)} 人')
            continue
        m = re.fullmatch(f'(?:They|The [a-z]+) each (?:have|has|bring|brings|carry|carries) ({_量X}) ([a-z]+)(?: of [a-z]+)?', s)
        if m and 人 and (件 is None):
            件 = (人 * _值(m.group(1)), _頭(m.group(2)))
            用 += 1
            步.append(f'短句：each 倒裝 每人 {m.group(1)} {m.group(2)} → {_數字(件[0])}')
            continue
        m = re.fullmatch(f'Each (?:of (?:their|the|these) )?([a-z]+) weighs(?: the maximum weight allowed,| the maximum,)? ({_量X}) ([a-z]+)', s)
        if m and 件 and (_頭(m.group(1)) == 件[1]) and (重 is None):
            重 = (_值(m.group(2)), _單(m.group(3)))
            用 += 1
            步.append(f'短句：每個 {m.group(1)} {m.group(2)} {m.group(3)}')
            continue
        m = re.fullmatch(f'The ([a-z]+) can (?:hold|carry|take)(?: a total(?: [a-z]+)*? of| up to)? ({_量X}) ([a-z]+)', s)
        if m and 容 is None:
            容 = (m.group(1), _值(m.group(2)), _單(m.group(3)))
            用 += 1
            步.append(f'短句：{m.group(1)} 總容量 {m.group(2)} {m.group(3)}')
            continue
        return None
    if not (人 and 件 and 重 and 容) or 重[1] != 容[2] or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問):
        return None
    m = re.fullmatch('How many more ([a-z]+)(?: at (?:the )?maximum weight)? can the ([a-z]+) (?:hold|carry|take)\\?', 問)
    if not m or _頭(m.group(1)) != 件[1] or (not (_頭(容[0]).endswith(_頭(m.group(2))) or _頭(m.group(2)).endswith(_頭(容[0])))):
        return None
    餘 = 容[1] - 件[0] * 重[0]
    if 餘 < 0:
        return None
    v = 餘 // 重[0]
    return _ok(Fraction(v), 步 + [f'短句：已用＝{_數字(件[0])}×{_數字(重[0])}＝{_數字(件[0] * 重[0])}', f'所求：⌊({_數字(容[1])}−{_數字(件[0] * 重[0])})÷{_數字(重[0])}⌋＝{v}'])

def 硬幣找零(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    付 = 找 = None
    物 = None
    步 = []
    for s in 句:
        s = s.rstrip('.')
        m = re.fullmatch(f'({_名}|He|She|They) (?:pays|paid|pay) for (?:a|an|the|his|her) ([a-z][a-z \\-]*?) (?:with|using) (.+)', s)
        if m and 付 is None:
            物 = m.group(2)
            付 = 0
            for b in re.split(',? and |, ', m.group(3)):
                mb = re.fullmatch(f'({_量X}|an?|one|two|three|four|five|six|seven|eight|nine|ten) ([a-z\\-]+)', b.strip())
                if not mb or mb.group(2) not in _幣:
                    return None
                n = _N詞(mb.group(1)) if mb.group(1) not in ('a', 'an') else Fraction(1)
                if n is None:
                    return None
                付 += n * _幣[mb.group(2)]
                步.append(f'短句：{mb.group(1)} {mb.group(2)}＝{_數字(n * _幣[mb.group(2)])} cents')
            continue
        m = re.fullmatch(f'(?:{_名}|He|She|They) (?:got|gets|received|receives) ({_量X}) cents? back(?: in change)?', s)
        if m and 找 is None:
            找 = _值(m.group(1))
            步.append(f'短句：找零 {m.group(1)} cents')
            continue
        return None
    if 付 is None or 找 is None:
        return None
    m = re.fullmatch('How many cents did the ([a-z][a-z \\-]*?) cost\\?', 問)
    if not m or _頭(m.group(1)) != _頭(物) or 付 <= 找:
        return None
    return _ok(付 - 找, 步 + [f'所求：價＝付款 {_數字(付)}−找零 {_數字(找)}＝{_數字(付 - 找)} cents'])

def 每隔期(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    隔 = 期 = 價 = None
    物 = None
    步 = []
    for s in 句:
        s = s.rstrip('.')
        m = re.fullmatch(f'(?:{_名}|He|She|They) (?:writes|paints|makes|builds|releases|publishes|finishes|records) (?:a|an|one) ([a-z]+) every ({_量X}) (days|weeks|months)', s)
        if m and 隔 is None:
            物, 隔 = (_頭(m.group(1)), (_值(m.group(2)), _單(m.group(3))))
            步.append(f'短句：每 {m.group(2)} {m.group(3)} 一個 {m.group(1)}')
            continue
        for c in [x.strip() for x in re.split(' and (?=has |have |had |earns |earned |makes |made )', s)]:
            m = re.fullmatch(f'(?:(?:{_名}|He|She|They) )?(?:has|have|had) been [a-z]+ing for ({_量X}) (years|months)', c)
            if m and 期 is None:
                期 = (_值(m.group(1)), _單(m.group(2)))
                步.append(f'短句：持續 {m.group(1)} {m.group(2)}')
                continue
            m = re.fullmatch(f'(?:(?:{_名}|He|She|They) )?(?:has |have )?(?:earned|earns|made|makes|gets|got) (?:an average of )?({_金X}) (?:per|for each|each|a) ([a-z]+)', c)
            if m and 價 is None and 物 and (_頭(m.group(2)) == 物):
                價 = _金值(m.group(1))
                步.append(f'短句：每個 {m.group(2)} {m.group(1)}')
                continue
            if _背景(c) and len(句) > 2:
                步.append(f'短句：背景：{c}')
                continue
            return None
    if not (隔 and 期 and 價) or len(_數們(' '.join(句))) != 3 or re.search('\\d', 問):
        return None
    if not re.fullmatch(f'How much (?:money )?(?:has|have|did|does) (?:{_名}|he|she|they) (?:made|make|earned|earn)(?: [a-z]+ing)?(?: in total| so far| altogether)?\\?', 問):
        return None
    長 = 換算(期[0], 期[1], 隔[1])
    if 長 is None:
        return None
    次 = 長 / 隔[0]
    if 次.denominator != 1:
        return None
    v = 次 * 價
    return _ok(v, 步 + [f'短句：次數＝{_數字(長)} {隔[1]}÷{_數字(隔[0])}＝{_數字(次)}', f'所求：{_數字(次)}×{_數字(價)}＝{_數字(v) or v}'])

def 首期不同(q):
    p = _拆(q)
    if not p or len(p[0]) != 1:
        return None
    s, 問 = (p[0][0].rstrip('.'), p[1])
    m = re.fullmatch(f'({_名}) ([a-z]+) ({_量X}) ([a-z]+) (?:a|per|each|every) (year|month|week|day)', s)
    if not m:
        return None
    S, V, R, X, 期 = (m.group(1), m.group(2), _值(m.group(3)), _頭(m.group(4)), m.group(5))
    mq = re.fullmatch(f'How many ([a-z]+) (?:will|would|does|did) {re.escape(S)} ([a-z]+) in ({_量X}) {期}s if in the first {期} (?:{re.escape(S)}|he|she|they) (?:only )?([a-z]+) ({_量X}) ([a-z]+)\\?', 問)
    if not mq or _頭(mq.group(1)) != X or _頭(mq.group(6)) != X or (_單(mq.group(2)) != _單(V) and mq.group(4) != V):
        return None
    N, F = (_值(mq.group(3)), _值(mq.group(5)))
    if N < 1 or N.denominator != 1:
        return None
    v = F + (N - 1) * R
    return _ok(v, [f'短句：每 {期} {_數字(R)} {X}', f'短句：第一個 {期} 只有 {_數字(F)}', f'所求：{_數字(F)}＋({_數字(N)}−1)×{_數字(R)}＝{_數字(v)}'])

def 倍後日產(q):
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    數 = 率 = None
    X = None
    用, 步 = (0, [])
    for s in 全:
        s = s.rstrip('.')
        m = re.fullmatch(f'({_名}) (?:buys|bought|has|had|gets|got|starts with|started with) ({_量X}) ([a-z]+)', s)
        if m and 數 is None:
            數, X = (_值(m.group(2)), _頭(m.group(3)))
            用 += 1
            步.append(f'短句：起點 {m.group(2)} {m.group(3)}')
            continue
        m = re.fullmatch(f'(After (?:{_量X} |a |one |two |three )?(?:years?|months?|weeks?|days?), )?(?:{_名}|he|she|they|He|She|They) (?:has|had|now has) ({_量X}|twice|three|four|five|six|seven|eight|nine|ten) times as many ([a-z]+) as (?:he|she|they) (?:started with|had at first|bought)', s)
        if m and 數 is not None and (_頭(m.group(3)) == X):
            k = _N詞(m.group(2)) if m.group(2) != 'twice' else Fraction(2)
            if k is None:
                return None
            數 *= k
            用 += bool(re.fullmatch(_量X, m.group(2))) + bool(m.group(1) and re.search('\\d', m.group(1)))
            步.append(f'短句：變成 {m.group(2)} 倍 → {_數字(數)} {X}')
            continue
        m = re.fullmatch(f'each ([a-z]+) (?:lays|produces|gives|makes) ({_量X}) ([a-z]+) (?:a|per|each) day', s, re.I)
        if m and _頭(m.group(1)) == X and (率 is None):
            率 = (_值(m.group(2)), _頭(m.group(3)))
            用 += 1
            步.append(f'短句：每個 {X} 每天 {m.group(2)} {m.group(3)}')
            continue
        return None
    if 數 is None or 率 is None or 用 != len(_數們(' '.join(全))) or re.search('\\d', Q):
        return None
    m = re.fullmatch(f'How many ([a-z]+) (?:does|will|do|did) (?:{_名}|he|she|they) (?:currently )?(?:collect|get|gather|have) (every|each|per|a) (week|day)\\?', Q)
    if not m or _頭(m.group(1)) != 率[1]:
        return None
    天 = 7 if m.group(3) == 'week' else 1
    v = 數 * 率[0] * 天
    return _ok(v, 步 + [f'所求：{_數字(數)}×{_數字(率[0])}×{天}＝{_數字(v)}'])

def 價表賣(q):
    p = _拆(_正二(q))
    if not p:
        return None
    句, 問 = p
    價, 賣, 步 = ({}, [], [])
    for s in 句:
        s = s.rstrip('.')
        m = re.fullmatch(f'(?:{_名}|He|She|They) (?:charges|charged|sells|sold) (\\$\\d.+)', s)
        if m and (not 價):
            for b in re.split(',? and |, ', m.group(1)):
                mb = re.fullmatch('(\\$\\d[\\d,]*(?:\\.\\d+)?) (?:for|per) (?:her |his |their |a |an |each |one )?(?:pair of )?([a-z][a-z \\-]*)', b)
                if not mb:
                    return None
                價[_頭(mb.group(2))] = _金值(mb.group(1))
                步.append(f'短句：價 {mb.group(2)}＝{mb.group(1)}')
            continue
        s1 = re.sub('^(?:Over|During|On|In|Last|This) [a-z ]+?, ', '', s)
        m = re.fullmatch(f'(?:{_名}|he|she|they|He|She|They) (?:sold|sells) (.+)', s1)
        if m and 價 and (not 賣):
            for b in re.split(',? and |, ', m.group(1)):
                b = b.strip()
                mb = re.fullmatch(f'({_量X}) ([a-z][a-z \\-]*)', b)
                if mb and _頭(mb.group(2)) in 價:
                    賣.append((_值(mb.group(1)), 價[_頭(mb.group(2))], mb.group(2)))
                    continue
                mb = re.fullmatch(f'(?:received|got|took) ({_量X}) orders? for (?:a|an) [a-z \\-]+? (?:that|which) (?:{_名}|he|she|they) charged (\\$\\d[\\d,]*(?:\\.\\d+)?)(?: for)?', b)
                if mb:
                    賣.append((_值(mb.group(1)), _金值(mb.group(2)), 'order'))
                    continue
                return None
            for n, pr, w in 賣:
                步.append(f'短句：賣 {_數字(n)} {w}×{_數字(pr)}')
            continue
        if _背景(s):
            步.append(f'短句：背景：{s}')
            continue
        return None
    if not 價 or not 賣 or re.search('\\d', 問):
        return None
    if not re.fullmatch(f'How much (?:money )?did (?:{_名}|he|she|they) (?:make|earn)(?: (?:over|during|on|in|last|this) [a-z ]+)?\\?', 問):
        return None
    v = sum((n * pr for n, pr, _ in 賣))
    return _ok(v, 步 + [f'所求：Σ 件數×價＝{_數字(v) or v}'])
_次數詞 = _規.值('週期·次數·字', '次')

def 兩方案比價(q):
    p = _拆(_正二(q))
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = list(句) + ([條] if 條 else [])
    方, 時, 次, 步 = ([], None, None, [])
    用 = 0
    for s in 全:
        s = s.rstrip('.')
        for m in re.finditer('charges? (?:\\$(\\d[\\d,]*(?:\\.\\d+)?)(?:/| per | an | a )hour)(?:,? but (?:also )?charges? an? (?:extra|additional) \\$(\\d[\\d,]*(?:\\.\\d+)?) for each time ([a-z ]+?)(?: at (?:her|him|them))?(?=$|,))?', s):
            前 = s[:m.start()]
            新 = bool(re.search('\\bnew\\b', 前[-60:]))
            方.append({'新': 新, '率': _值(m.group(1)), '附': _值(m.group(2)) if m.group(2) else None, '事': m.group(3)})
            用 += 1 + bool(m.group(2))
            步.append(f"短句：方案（{('新' if 新 else '舊')}）時薪 {m.group(1)}" + (f'＋每次 {m.group(3)} 加 {m.group(2)}' if m.group(2) else ''))
        mh = re.search(f'\\bfor ({_量X}) hours\\b', s)
        if mh and 時 is None and (not re.search('charges?', s)):
            時 = _值(mh.group(1))
            用 += 1
            步.append(f'短句：每次請 {mh.group(1)} 小時')
        mt = re.search(f"\\b([a-z]+) (?:usually |often |always )?([a-z]+) ({_規.編譯('週期·次數·字')}|({_量X}) times) (?:per|each|every|a) ([a-z]+)", s)
        if mt and 次 is None:
            次 = (_次數詞.get(mt.group(3)) or _值(mt.group(4)), mt.group(2))
            用 += bool(mt.group(4))
            步.append(f'短句：{mt.group(1)} {mt.group(2)} 每次 {_數字(次[0])} 回')
    if len(方) != 2 or sum((x['新'] for x in 方)) != 1 or 時 is None or (用 != len(_數們(' '.join(全)))) or re.search('\\d', Q):
        return None
    for x in 方:
        if x['附'] is not None:
            if 次 is None or _單(次[1]) not in {_單(w) for w in x['事'].split()}:
                return None
            x['總'] = x['率'] * 時 + x['附'] * 次[0]
        else:
            x['總'] = x['率'] * 時
    新 = next((x for x in 方 if x['新']))
    舊 = next((x for x in 方 if not x['新']))
    步.append(f"短句：舊方案＝{_數字(舊['總'])}；新方案＝{_數字(新['總'])}")
    m = re.fullmatch('How much (less|more|cheaper) will the (new|old|current) ([a-z]+) cost\\?|How much will the (new|old|current) ([a-z]+) cost\\?', Q)
    if not m:
        return None
    if m.group(4):
        x = 新 if m.group(4) == 'new' else 舊
        return _ok(x['總'], 步 + [f"所求：{('新' if x is 新 else '舊')}方案總價＝{_數字(x['總'])}"])
    a, b = (新, 舊) if m.group(2) == 'new' else (舊, 新)
    v = b['總'] - a['總'] if m.group(1) in ('less', 'cheaper') else a['總'] - b['總']
    if v <= 0:
        return None
    return _ok(v, 步 + [f'所求：兩方案差＝{_數字(v)}'])
_新子 = {'兩方案比價': 兩方案比價, '容量用量': 容量用量, '每第N個': 每第N個, '容量剩餘': 容量剩餘, '硬幣找零': 硬幣找零, '每隔期': 每隔期, '首期不同': 首期不同, '倍後日產': 倍後日產, '價表賣': 價表賣}
_新子觸發 = {'兩方案比價': {'/hour', 'per hour', 'an hour'}, '容量用量': {'per load', 'per trip', 'a day'}, '每第N個': {'every second', 'every other', 'every third', 'every fourth', 'every fifth', 'every tenth'}, '容量剩餘': {'can hold', 'maximum'}, '硬幣找零': {'quarter', 'dime', 'nickel', 'penn'}, '每隔期': {'every'}, '首期不同': {'first year', 'first month', 'first week'}, '倍後日產': {'times as many', 'a day'}, '價表賣': {'charges', 'charged', 'sold'}}
合族 = {'平均族': ('花錢平均', '碼平均'), '比較族': ('高度鏈', '比較鏈'), '庫存族': ('剩餘分給', '店帳', '庫存帳'), '件價族': ('找零', '件價合計', '硬幣找零', '價表賣', '兩方案比價'), '期帳族': ('目標帳', '期帳'), '交易族': ('新舊交易', '交易帳'), '週期族': ('每期時間', '頻率覆蓋', '週頻帳', '每隔期', '首期不同', '倍後日產'), '物品族': ('物品帳', '反推帳'), '路程族': ('距離段', '段程累加'), '持續族': ('持續事件', '持續列'), '容量族': ('碼上限', '容量分數', '容量需求', '容量分裝', '層疊容量', '容量用量', '每第N個', '容量剩餘')}
合族說法 = {'平均族': {'average', 'mean', 'on average'}, '比較族': {'taller', 'shorter', 'higher', 'longer', 'older', 'younger', 'heavier', 'faster', 'slower'}, '庫存族': {'what is left', 'what was left', 'the rest', 'what remains', 'customers', 'each bought', 'each borrowed'}, '件價族': {'each', '$', 'change', 'bill'}, '期帳族': {'year', 'doubled', 'tripled', 'quadrupled', 'the number of'}, '交易族': {'$', 'dollars', 'cents', 'owes', 'paid'}, '週期族': {'a week', 'a day', 'every day', 'each day', 'daily', 'weekly', 'times a', 'on each of'}, '物品族': {'left', 'remain', 'some', 'at first', 'initially'}, '路程族': {'miles', 'kilometers', 'distance', 'another', 'remaining'}, '持續族': {'lasting', 'last', 'lasts', 'each lasting'}, '容量族': {'capacity', 'hold', 'holds', 'seat', 'fit', 'at most', 'no more than', 'maximum', 'to be full', 'on each', 'in each'}}
_子族 = dict(族們)
_子族.update(_新子)
_屬 = {子: 合 for 合, 子們 in 合族.items() for 子 in 子們}
停用族 = {'找零'}

def _子關(子):
    return 子 in 停用族 or f'--不要使用者規則一{子}' in sys.argv or (os.environ.get('使用者規則二') == '0' and 子 in 第二任族) or (os.environ.get('使用者規則三') == '0' and 子 in 第三任族)

def _合觸發(合, q):
    if any((觸發(子, q) for 子 in 合族[合])):
        return True
    t = q.lower()
    詞 = set(合族說法.get(合, ())) | {w for 子 in 合族[合] for w in _新子觸發.get(子, ())}
    return any((w in t if ' ' in w or not w.isalpha() else re.search(f'\\b{w}\\b', t) for w in 詞))

def _合族解(合):

    def f(q):
        for 子 in 合族[合]:
            if _子關(子):
                continue
            try:
                r = _子族[子](q)
            except Exception:
                r = None
            if r is not None:
                return (子, r)
        return None
    f.__name__ = 合
    return f

def _排四():
    out, 見 = ([], set())
    for 名, f in 族們:
        合 = _屬.get(名)
        if 合 is None:
            out.append((名, f, None))
        elif 合 not in 見:
            見.add(合)
            out.append((合, _合族解(合), 合))
    return out
族們四 = _排四()

def _五開():
    return os.environ.get('使用者規則五') != '0'
_容器詞 = '(?:box|boxes|bag|bags|jar|jars|basket|baskets|bucket|buckets|bin|bins|drawer|drawers|crate|crates|bowl|bowls|tank|tanks|pond|ponds|fridge|cooler|closet|chest|case|cases|carton|cartons|tray|trays|shelf|shelves|bookshelf|vase|vases|cup|cups|pot|pots|bottle|bottles|cage|cages|aquarium|piggy bank|bank|container|containers|pencil case|toolbox|backpack|purse|wallet|envelope|envelopes|packet|packets|pack|packs|barrel|barrels|sack|sacks|pail|pails|cabinet|cabinets|locker|lockers|library|room|classroom|parking lot|garage|bus|train|car|boat|room)'
_主五 = f'(?:{_名}|[Hh]e|[Ss]he|[Tt]hey|I|We|[Ss]omeone|(?:[Aa]|[Aa]n|[Tt]he|[Hh]is|[Hh]er|[Tt]heir) [a-z]+(?: [a-z]+)?)'
_修飾 = '(?:(?:new|more|extra|other|additional|fresh|old|used|broken|spare) )?'
_出詞 = '(?:takes|took|taken|take|removes|removed|remove|pulls|pulled|pull|gets|got|get|grabs|grabbed|grab|picks|picked|pick)'
_入詞 = '(?:puts|put|places|placed|place|adds|added|add|drops|dropped|drop|throws|threw|throw|tosses|tossed|toss|stuffs|stuffed|slips|slipped|returns|returned|return)'

def _五句(句):
    out = []
    for s in 句:
        s = s.rstrip('.')
        for c in re.split(f',? and then |, then |,? and (?=(?:{_主五} )?(?:then )?(?:{_出詞}|{_入詞})\\b)', s):
            c = re.sub('^(?:[Tt]hen|[Ll]ater|[Nn]ext|[Aa]fter that|[Ff]inally),? ', '', c.strip())
            if c:
                out.append(c)
    return out

def 容器進出(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    帳 = 物 = 器 = None
    用, 步 = (0, [])
    for c in _五句(句):
        if 帳 is None:
            m = re.fullmatch(f"(?:[Aa]n?|[Tt]he|{_名}'s|[Hh]is|[Hh]er|[Tt]heir) ({_容器詞}) (?:holds|held|has|had|contains|contained|is filled with|was filled with|has room for) ({_量X}) ([a-z][a-z \\-]*?)(?: in it)?", c) or re.fullmatch(f"There (?:are|were|is|was) ({_量X}) ([a-z][a-z \\-]*?) in (?:an?|the|{_名}'s|his|her|their) ({_容器詞})", c)
            if not m:
                return None
            if c.startswith('There'):
                帳, 物, 器 = (_值(m.group(1)), m.group(2), m.group(3))
            else:
                器, 帳, 物 = (m.group(1), _值(m.group(2)), m.group(3))
            用 += 1
            步.append(f'短句：有({器}, {物}, {_數字(帳)})（帳主是容器）')
            continue
        器RX = f'(?:the|that|this|his|her|their|its) (?:{_頭(器)}|{器})'
        m = re.fullmatch(f'(?:{_主五} )?(?:then )?{_出詞} (?:out )?({_量X})(?: of them| {_修飾}([a-z][a-z \\-]*?))?(?: out)?(?: (?:out of|from|of) ([a-z][a-z ]*))?', c)
        if m and re.search('\\b(?:out|from|remove[sd]?)\\b', c):
            n, x, 處 = m.groups()
            if 處 and (not re.fullmatch(器RX, 處)):
                return None
            if x and _頭(x) != _頭(物):
                return None
            帳 -= _值(n)
            用 += 1
            步.append(f'短句：拿出 {n}（對 {器} 是失）→ {_數字(帳)}')
            continue
        m = re.fullmatch(f'(?:{_主五} )?(?:then |also )?{_入詞} (?:in |back )?({_量X}) {_修飾}([a-z][a-z \\-]*?)(?: back)? (?:into|in|inside|to) ({器RX}|[a-z ]+)', c) or re.fullmatch(f'({_量X}) {_修飾}([a-z][a-z \\-]*?) (?:are|were|is|was) (?:put|placed|added|dropped|returned) (?:back )?(?:into|in|to) ({器RX}|[a-z ]+)', c)
        if m:
            if not re.fullmatch(器RX, m.group(3)) or _頭(m.group(2)) != _頭(物):
                return None
            帳 += _值(m.group(1))
            用 += 1
            步.append(f'短句：放入 {m.group(1)}（對 {器} 是得）→ {_數字(帳)}')
            continue
        m = re.fullmatch(f'({_量X}) {_修飾}([a-z][a-z \\-]*?) (?:are|were|is|was) (?:taken|removed|pulled) (?:out )?(?:of|from) ({器RX})', c)
        if m:
            if _頭(m.group(2)) != _頭(物):
                return None
            帳 -= _值(m.group(1))
            用 += 1
            步.append(f'短句：拿出 {m.group(1)}（對 {器} 是失）→ {_數字(帳)}')
            continue
        _除錯('容器進出', c)
        return None
    if 帳 is None or len(步) < 2 or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問) or (帳 < 0):
        return None
    器RX = f'(?:the|that|this|his|her|their|its) (?:{_頭(器)}|{器})'
    m = re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:are|is) (?:there )?(?:left |now |still )?(?:in|inside) {器RX}(?: now| at the end| altogether| in total)?\\?', 問) or re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:does|will) {器RX} (?:have|contain|hold)(?: now| left| at the end)?\\?', 問) or re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:are|is) (?:left|remaining) in {器RX}(?: now)?\\?', 問)
    if not m or _頭(m.group(1)) != _頭(物):
        return None
    return _ok(帳, 步 + [f'所求：{器} 裡的 {物}（現在）＝{_數字(帳)}'])
_得詞五 = '(?:collects|collected|has|had|have|picks|picked|bakes|baked|buys|bought|gathers|gathered|makes|made|gets|got|receives|received|harvests|harvested|catches|caught|grows|grew|owns|finds|found|baked)'
_分詞五 = '(?:puts|put|packs|packed|places|placed|divides|divided|splits|split|shares|shared|distributes|distributed|arranges|arranged|sorts|sorted|packages|packaged|stores|stored|separates|separated)'

def 均分裝(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    cs = _五句(句)
    if len(cs) < 2 or re.search('\\d', 問):
        return None
    m = re.fullmatch(f'{_主五} (?:{_得詞五}) ({_量X}) ([a-z][a-z \\-]*?)(?: (?:from|in|at|on|for) [a-z][a-z ]*)?', cs[0]) or re.fullmatch(f'There (?:are|were) ({_量X}) ([a-z][a-z \\-]*?)(?: (?:in|on|at) [a-z][a-z ]*)?', cs[0])
    if not m:
        return None
    N, 物 = (_值(m.group(1)), m.group(2))
    m = re.fullmatch(f'(?:{_主五} )?(?:then )?({_分詞五}) (?:them|all of them|the {_修飾}([a-z][a-z \\-]*?)|all (?:the )?(?:({_量X}) )?([a-z][a-z \\-]*?)|the ({_量X}) ([a-z][a-z \\-]*?))( equally| evenly)? (?:into|in|among|between|onto|on|across) ({_量X}) ([a-z][a-z \\-]*?)( equally| evenly)?', cs[1])
    if not m:
        _除錯('均分裝', cs[1])
        return None
    if __import__('os').environ.get('讀英文四七剩餘', '1') != '0' and re.search('(?i)\\b(?:remaining|rest|leftover|left over|remainder)\\b', cs[1]):
        return None
    動, x1, n2, x2, n3, x3, 均1, K, 器, 均2 = m.groups()
    x = x1 or x2 or x3
    n = n2 or n3
    if x and _頭(x) != _頭(物):
        return None
    if n and _值(n) != N:
        return None
    if not (均1 or 均2 or re.fullmatch('divide[sd]?|divided|split|splits|share[sd]?|shared', 動)):
        return None
    K = _值(K)
    if not K or N % K:
        return None
    器頭 = _頭(器)
    v = N / K
    步 = [f'短句：有({物}, {_數字(N)})', f'短句：{動} them（＝{物}）均分到 {_數字(K)} {器}', f'短句：每 {器頭}＝{_數字(N)}÷{_數字(K)}＝{_數字(v)}']
    多 = 0
    for c in cs[2:]:
        m = re.fullmatch(f'(?:[Tt]hen |[Ll]ater |[Aa]fter that,? )?(?:each|Each) ([a-z][a-z \\-]*?)([a-z]+(?: away| up)?) ({_量X})(?: more)?(?: {_修飾}([a-z][a-z \\-]*?))?(?: (?:of them|in [a-z ]+|on [a-z ]+|at [a-z ]+))?', c)
        if not m or _頭(m.group(1)) != 器頭 or (m.group(4) and _頭(m.group(4)) != _頭(物)):
            return None
        號 = _各增減.get(m.group(2).lower())
        if 號 is None:
            return None
        v += 號 * _值(m.group(3))
        多 += 1
        步.append(f"短句：each {器頭} {m.group(2)} {m.group(3)}（{('得' if 號 > 0 else '失')}）→ 每 {器頭} {_數字(v)}")
    if len(_數們(' '.join(句))) != (3 if n else 2) + 多 or v < 0:
        return None
    m = re.fullmatch('How many(?: ([a-z][a-z \\-]*?))? (?:are|is|were|will be|would be|go|went|will go|did .+? put|does .+? put|will .+? put) (?:there |left |now )?(?:in|into|on|inside) each ([a-z][a-z \\-]*?)(?: now)?\\?', 問) or re.fullmatch('How many(?: ([a-z][a-z \\-]*?))? (?:does|did|will|would|can) each ([a-z][a-z \\-]*?) (?:have|get|hold|contain|receive|have left|have now|still have|end up with)(?: left| now| in the end)?\\?', 問)
    if not m or _頭(m.group(2)) != 器頭 or (m.group(1) and _頭(m.group(1)) != _頭(物)):
        return None
    return _ok(v, 步 + [f'所求：每 {器頭}＝{_數字(v)}'])
_各增減 = {**{w: -1 for w in 'loses lost lose gives gave give eats ate eat uses used use spends spent breaks broke drops dropped sells sold donates donated'.split()}, **{w: -1 for w in ('gives away', 'gave away', 'throws away', 'threw away', 'uses up', 'used up')}, **{w: 1 for w in 'gets got get receives received finds found buys bought earns earned collects collected picks picked'.split()}, **{w: 1 for w in ('picks up', 'picked up')}}
_排詞 = '(?:rows?|levels?|floors?|tiers?|sections?|shelves|shelf|tables?|layers?|stories|storeys?|decks?|aisles?|columns?|blocks?|zones?|wings?|cars?|carriages?)'
_用詞 = '(?:taken|occupied|filled|used|booked|reserved|sold|full)'
_空詞 = '(?:empty|available|free|unoccupied|vacant|open|unused|unsold|not taken|not occupied|still available|still empty|still free|left)'
_訂詞 = '(?:booked|reserved|booked up|pre-booked)'
_未訂詞 = '(?:unreserved|unbooked|not booked|not reserved)'
_九時 = '(?: (?:for tonight|tonight|right now|now|today|at the moment|currently|for today|this evening))?'

def 總量已用(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    總 = 物 = None
    已 = 空 = 訂 = None
    用, 步 = (0, [])
    for c in [x.rstrip('.') for x in 句]:
        m = re.fullmatch(f"(?:(?:[Aa]n?|[Tt]he|{_名}'s) [a-z][a-z ]*? (?:has|had|have)|There (?:are|were)) ({_量X}) ({_排詞})(?: of ([a-z][a-z \\-]*?))?(?: with|, each with|, with| and there are| and each (?:{_排詞}) has) ({_量X}) ([a-z][a-z \\-]*?)(?:(?: in| on)? (?:each|every|per|a) ({_排詞})| each)?", c)
        if m and 總 is None:
            R, 排, x0, C, x, 排2 = m.groups()
            if x0 and _頭(x0) != _頭(x) or (排2 and _單(排2) != _單(排)):
                return None
            總, 物 = (_值(R) * _值(C), x)
            用 += 2
            步.append(f'短句：總 {物}＝{R} {排} × {C}＝{_數字(總)}')
            continue
        m = re.fullmatch(f"(?:(?:[Aa]n?|[Tt]he|{_名}'s) [a-z][a-z ]*? (?:has|had|have|holds|can hold|seats|can seat)|There (?:are|were)) ({_量X}) ([a-z][a-z \\-]*?)(?: in (?:the|a|an) [a-z ]+)?", c)
        if m and 總 is None:
            總, 物 = (_值(m.group(1)), m.group(2))
            用 += 1
            步.append(f'短句：總 {物}＝{_數字(總)}')
            continue
        if 總 is None:
            return None
        m = re.fullmatch(f'(?:Only )?({_量X})(?: of (?:the|them|these|those))?(?: ([a-z][a-z \\-]*?))? (?:are|were|is|was|have been|has been|are already|were already) ({_用詞}|{_空詞}' + (f'|{_未訂詞})' + _九時 if _九開() else ')'), c)
        if m:
            n, x, 態 = m.groups()
            if x and _頭(x) != _頭(物):
                return None
            if _九開() and re.fullmatch(f'{_訂詞}|{_未訂詞}', 態):
                if 訂 is not None:
                    return None
                訂 = _值(n) if re.fullmatch(_訂詞, 態) else -_值(n)
                步.append(f'短句：預訂 {n}（{態}；預訂狀態，不是現在的佔用）')
                用 += 1
                continue
            if re.fullmatch(_用詞, 態):
                if 已 is not None:
                    return None
                已 = _值(n)
                步.append(f'短句：已用 {n}（{態}）')
            else:
                if 空 is not None:
                    return None
                空 = _值(n)
                步.append(f'短句：剩 {n}（{態}）')
            用 += 1
            continue
        _除錯('總量已用', c)
        return None
    if _九開() and 訂 is not None:
        if 總 is None or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問):
            return None
        m = re.fullmatch(f'How many(?: of the| of them)?(?: ([a-z][a-z \\-]*?))? (?:are|were|is|will be|remain) (?:still )?({_訂詞}|{_未訂詞}|{_用詞}|{_空詞}){_九時}\\?', 問)
        if not m or (m.group(1) and _頭(m.group(1)) != _頭(物)):
            return None
        態 = m.group(2)
        if re.fullmatch(f'{_訂詞}|{_未訂詞}', 態):
            v = (總 - 訂 if 訂 >= 0 else -訂) if re.fullmatch(_未訂詞, 態) else 訂 if 訂 >= 0 else 總 + 訂
            說 = f"預訂欄：總 {_數字(總)}、預訂 {(_數字(訂) if 訂 >= 0 else '未訂 ' + _數字(-訂))}"
        else:
            if (已 is None) == (空 is None):
                return None
            問用 = bool(re.fullmatch(_用詞, 態))
            v = (總 - 空 if 空 is not None else 已) if 問用 else 總 - 已 if 已 is not None else 空
            說 = f'佔用欄（預訂數不用）：總 {_數字(總)}'
        if v < 0:
            return None
        return _ok(v, 步 + [f'所求：{說}＝{_數字(v)}'])
    if 總 is None or (已 is None) == (空 is None) or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問):
        return None
    m = re.fullmatch(f'How many(?: of the| of them)?(?: ([a-z][a-z \\-]*?))? (?:are|were|is|will be|remain) ({_用詞}|{_空詞})(?: now)?\\?', 問) or re.fullmatch(f'How many(?: ([a-z][a-z \\-]*?))? (?:are|were) (?:still )?(left|remaining|unused|available)(?: in [a-z ]+)?\\?', 問)
    if not m or (m.group(1) and _頭(m.group(1)) != _頭(物)):
        return None
    問用 = bool(re.fullmatch(_用詞, m.group(2)))
    if 問用 and 空 is not None:
        v = 總 - 空
        說 = f'已用＝總−剩＝{_數字(總)}−{_數字(空)}'
    elif not 問用 and 已 is not None:
        v = 總 - 已
        說 = f'剩＝總−已用＝{_數字(總)}−{_數字(已)}'
    else:
        return None
    if v < 0:
        return None
    return _ok(v, 步 + [f'所求：{說}＝{_數字(v)}'])
_出詞五 = '(?:sells|sold|gives away|gave away|eats|ate|uses|used|donates|donated|loses|lost|gives out|gave out|hands out|handed out|throws away|threw away)'
_時片 = '(?: (?:in|on|at|during) (?:the )?(?:morning|afternoon|evening|night|[A-Z][a-z]+day|first day|second day|next day|weekend|lunch|break))?'

def 分次減(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    帳 = 物 = None
    用, 步 = (0, [])
    for s in 句:
        s = s.rstrip('.')
        if 帳 is None:
            m = re.fullmatch(f'{_主五} (?:{_得詞五}|bakes|makes|cooks|knits|sews) ({_量X}) ([a-z][a-z \\-]*?)(?: (?:for|from|in|at|on) [a-z][a-z ]*)?', s)
            if not m:
                return None
            帳, 物 = (_值(m.group(1)), m.group(2))
            用 += 1
            步.append(f'短句：起點 {m.group(1)} {物}')
            continue
        m = re.fullmatch(f'(?:{_主五} )?(?:then |also )?({_出詞五}) (.+)', s)
        if not m:
            _除錯('分次減', s)
            return None
        for it in re.split(',? and (?:then )?|, ', m.group(2)):
            k = re.fullmatch(f'{_分RX} of (?:them|the {_修飾}([a-z][a-z \\-]*?)|(?:the )?(?:rest|remaining(?: [a-z]+)?|what (?:is|was) left)){_時片}', it)
            if k:
                if k.group(2) and _頭(k.group(2)) != _頭(物):
                    return None
                f = _分(k.group(1))
                if f is None or f > 1:
                    return None
                減 = 帳 * f
                用 += len(_數們(k.group(1)))
            else:
                k = re.fullmatch(f'({_量X})(?: of them| {_修飾}([a-z][a-z \\-]*?)){_時片}', it)
                if not k or (k.group(2) and _頭(k.group(2)) != _頭(物)):
                    return None
                減 = _值(k.group(1))
                用 += 1
            帳 -= 減
            步.append(f'短句：{m.group(1)} {it} → −{_數字(減) or 減}＝{_數字(帳) or 帳}')
    if 帳 is None or len(步) < 2 or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問) or (帳 < 0) or (帳.denominator != 1):
        return None
    m = re.fullmatch('How many ([a-z][a-z \\-]*?) (?:are|were|is|was) (?:left|remaining|left over|still left)\\?', 問) or re.fullmatch('How many ([a-z][a-z \\-]*?) (?:remain|are left)\\?', 問) or re.fullmatch(f'How many ([a-z][a-z \\-]*?) (?:does|did|will) (?:{_名}|he|she|they|the [a-z]+) (?:have|still have) (?:left|remaining|now)\\?', 問)
    if not m or _頭(m.group(1)) != _頭(物):
        return None
    return _ok(帳, 步 + [f'所求：剩＝{_數字(帳)}'])
_折RX = '(?:is|was|are|were|goes|went|has been) (?:on sale |marked down |discounted )?(?:for |by |at )?(\\d+(?:\\.\\d+)?)% (?:off|discount|cheaper|less)|(?:is|was|are|were) (?:on sale |offered )?(?:with|at) (?:a |an )?(\\d+(?:\\.\\d+)?)% (?:discount|off)|(?:is|was|are|were|has been|have been) (?:discounted|marked down|reduced) by (\\d+(?:\\.\\d+)?)%|(?:has|have|gets|got) (?:a |an )?(\\d+(?:\\.\\d+)?)% (?:discount|off)'

def 打折價(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p or len(p[0]) != 2:
        return None
    句, 問 = p
    m = re.fullmatch(f"(?:[Aa]n?|[Tt]he|{_名}'s|[Hh]is|[Hh]er) ([a-z][a-z \\-]*?) (?:costs|cost|is priced at|was priced at|sells for|is|was) {_錢}\\.?", 句[0])
    if not m:
        return None
    物, P = (m.group(1), _值(m.group(2)))
    s = 句[1].rstrip('.')
    k = re.fullmatch(f'(?:[Ii]t|[Tt]he {_修飾}([a-z][a-z \\-]*?)|[Tt]hey) (?:{_折RX})(?: today| this week| now)?', s)
    if not k or (k.group(1) and _頭(k.group(1)) != _頭(物)):
        return None
    率 = _值(next((g for g in k.groups()[1:] if g))) / 100
    if 率 >= 1 or len(_數們(' '.join(句))) != 2 or re.search('\\d', 問):
        return None
    m = re.fullmatch(f'How much (?:does|do|will|would|did) (?:the|this|that|it|a|they|those|these) ?([a-z][a-z \\-]*?)? ?(?:cost|sell for)(?: now| after the (?:discount|sale)| on sale| with the discount| during the sale)\\?', 問) or re.fullmatch('What is the (?:sale|new|discounted) price(?: of the ([a-z][a-z \\-]*?))?\\?', 問) or re.fullmatch('How much is the ([a-z][a-z \\-]*?) (?:now|on sale|after the discount)\\?', 問)
    if m:
        if m.group(1) and _頭(m.group(1)) != _頭(物):
            return None
        v = P * (1 - 率)
        return _ok(v, [f'短句：{物} 原價 {_數字(P)}', f'短句：打 {_數字(率 * 100)}% off → ×(1−{_數字(率 * 100)}%)', f'所求：{_數字(P)}×{_數字(1 - 率) or 1 - 率}＝{_數字(v) or v}'])
    m = re.fullmatch('How much (?:money )?(?:is|will be|would be|can be) saved\\?|How much (?:is|was) the discount\\?|How much (?:will|would|does|did) (?:[A-Z][a-z]+|he|she|they|you) save\\?', 問)
    if m:
        v = P * 率
        return _ok(v, [f'短句：{物} 原價 {_數字(P)}', f'所求：省＝{_數字(P)}×{_數字(率 * 100)}%＝{_數字(v) or v}'])
    return None
_取得詞 = '(?:buy|buys|bought|purchase|purchases|purchased|procure|procures|procured|snap up|snaps up|snapped up|pick up|picks up|picked up|obtain|obtains|obtained|get hold of|gets hold of|got hold of|take|takes|took|invest|invests|invested|invest in|pay for|pays for|paid for|acquire|acquires|acquired|get|gets|got|gather|gathers|gathered|collect|collects|collected|receive|receives|received|order|orders|ordered)'
_袋詞 = '(?:bags?|boxes|box|packs?|packets?|crates?|baskets?|cartons?|cases?|jars?|bottles?|sacks?|bundles?|bunches|bunch|trays?|containers?|buckets?)'

def 袋均分(q):
    if not _五開():
        return None
    t = re.sub('\\s+', ' ', _正(q)).strip()
    t = re.sub('\\s+([.?])', '\\1', t)
    a = re.search(f'(?:^|[.?] )({_名}) ({_取得詞}) ({_量X}) ({_袋詞}) of (\\S+?)\\.', t)
    b = re.search(f'(?:^|[.?] )[Hh]ow many (\\S+?) (?:are |were |will be )?(?:there )?in each ({_袋詞})\\?', t)
    c = re.search(f'(?:^|[.?] )If (?:total ({_量X}) (\\S+?) ({_名}) ({_取得詞})|({_名}) ({_取得詞}) (?:a total of|in total|total) ({_量X}) (\\S+?))\\.?$', t)
    if not (a and b and c):
        return None
    人, 動, N, 袋, X = a.groups()
    if c.group(1):
        T, X2, 人2 = (c.group(1), c.group(2), c.group(3))
    else:
        人2, T, X2 = (c.group(5), c.group(7), c.group(8))
    同物 = lambda u, v: _單(u) == _單(v) if re.fullmatch('[A-Za-z\\-]+', u + v) else u == v
    if 人2 != 人 or not 同物(X, X2) or (not 同物(X, b.group(1))) or (_單(b.group(2)) != _單(袋)):
        return None
    if len(_數們(t)) != 2:
        return None
    N, T = (_值(N), _值(T))
    if not N:
        return None
    v = T / N
    return _ok(v, [f'短句：{人} {動} {_數字(N)} {袋} of {X}（{_數字(N)} 個 {_單(袋)}）', f'短句：If 條件：{X} 總共 {_數字(T)}', f'所求：每 {_單(袋)}＝{_數字(T)}÷{_數字(N)}＝{_數字(v) or v}' + ('（不整除，照題給數字答分數）' if v.denominator != 1 else '')])
_五子 = {'容器進出': 容器進出, '均分裝': 均分裝, '總量已用': 總量已用, '分次減': 分次減, '打折價': 打折價, '袋均分': 袋均分}
_五觸發 = {'容器進出': {'takes out', 'took out', 'take out', 'into the', 'out of', 'puts', 'put', 'removes', 'removed'}, '均分裝': {'equally', 'evenly', 'divides', 'divided', 'split', 'shares', 'shared'}, '總量已用': {'taken', 'occupied', 'filled', 'empty', 'available', 'vacant', 'booked', 'reserved', 'used', 'free', 'unoccupied', 'unused'}, '分次減': {'half of', 'third of', 'quarter of', '% of', 'of them'}, '打折價': {'% off', 'discount', 'discounted', 'marked down', 'on sale', 'reduced by', '% discount'}, '袋均分': {'in each'}}
_子族.update(_五子)
_新子觸發.update(_五觸發)
合族['容器族'] = tuple(_五子)
族們四 = 族們四 + [('容器族', _合族解('容器族'), '容器族')]
_名們RX = f'((?:{_名}, )*{_名},? and {_名})'

def _拆五(q):
    p = _拆(q)
    if p:
        return p
    s = [x.strip() for x in 題文正規.切句(_正(q), '舊前瞻錢數') if x.strip()]
    if len(s) < 2 or any(('?' in x for x in s)):
        return None
    if re.match('(?:[Cc]alculate|[Ff]ind|[Dd]etermine|[Cc]ompute|[Ww]ork out)\\b', s[-1]) or (s[-1].startswith('If ') and re.search(', (?:calculate|find|determine|compute|work out)\\b', s[-1])):
        return (s[:-1], s[-1].rstrip('.') + '?')
    return None

def _數集(s):
    out = set()
    for x in re.findall('\\d[\\d,]*(?:\\.\\d+)?/\\d+|\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+', s):
        if '/' in x:
            a, b = x.split('/')
            out.add(Fraction(_值(a), _值(b)))
        else:
            out.add(_值(x))
    return out
_倍詞RX = '(twice|half|double|triple|\\d+(?:\\.\\d+)? times)'

def _名列(s):
    return [x.strip() for x in re.split(',? and |, ', s) if x.strip()]

def _比(s):
    return [Fraction(x) for x in s.split(':')] if re.fullmatch('\\d+(?::\\d+)+', s) else None

def 比例分(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    群 = {}
    用, 步 = (0, [])
    比 = None
    for c in [x.rstrip('.') for x in 句]:
        m = re.fullmatch('The ratio of ([a-z]+(?: [a-z]+)?) to ([a-z]+(?: [a-z]+)?)(?: (?:at|in|on) (?:the|a) [a-z ]+)? (?:is|was|are|were) (\\d+:\\d+)', c)
        if m and 比 is None:
            比 = (m.group(1), m.group(2), _比(m.group(3)))
            用 += 2
            步.append(f'短句：比例 {m.group(1)}:{m.group(2)}＝{m.group(3)}')
            continue
        m = re.fullmatch(f'There (?:are|were) ({_量X}) ([a-z]+)(?: (?:at|in|on) (?:the|a) [a-z ]+)?', c) or re.fullmatch(f'({_量X}) ([a-z]+) (?:were|are|came|attended)(?: (?:at|in|to|on) (?:the|a) [a-z ]+)?', c)
        if m and 比:
            x = m.group(2)
            if _頭(x) not in (_頭(比[0]), _頭(比[1])) or 群:
                return None
            n = _值(m.group(1))
            if _頭(x) == _頭(比[1]):
                群[比[1]] = n
                群[比[0]] = n * 比[2][0] / 比[2][1]
            else:
                群[比[0]] = n
                群[比[1]] = n * 比[2][1] / 比[2][0]
            用 += 1
            步.append(f'短句：{x}＝{m.group(1)} → {比[0]}＝{_數字(群[比[0]])}、{比[1]}＝{_數字(群[比[1]])}')
            continue
        m = re.fullmatch(f'The ([a-z]+) (?:were|was|are|is) (\\d+(?:\\.\\d+)?%|half|a third|a quarter|\\d+/\\d+) of the (?:number|total number) of ([a-z]+)', c) or re.fullmatch(f'There (?:were|are) {_倍詞RX} as many ([a-z]+) as ([a-z]+)()', c)
        if m and 群:
            if c.startswith('There'):
                k, C, A = (_倍值(m.group(1)), m.group(2), m.group(3))
            else:
                C, k, A = (m.group(1), _分(m.group(2)), m.group(3))
            A = next((g for g in 群 if _頭(g) == _頭(A)), None)
            if A is None or k is None or C in 群:
                return None
            群[C] = 群[A] * k
            用 += len(_數們(c))
            步.append(f'短句：{C}＝{_數字(k) or k}×{A}＝{_數字(群[C])}')
            continue
        m = re.fullmatch(f'{_名們RX} (?:all )?(?:share|shared|split|divide|divided) ({_量X}) ([a-z]+)(?: (?:divided|split|shared))?(?: (?:between|among) them)? in the ratio (?:of )?(\\d+(?::\\d+)+)', c)
        if m:
            人, N, x, r = (_名列(m.group(1)), _值(m.group(2)), m.group(3), _比(m.group(4)))
            if len(人) != len(r) or 群:
                return None
            for a, b in zip(人, r):
                群[a] = N * b / sum(r)
            比 = ('', '', r)
            用 += 1 + len(r)
            步.append(f"短句：{N} {x} 依 {m.group(4)} 分給 {'、'.join(人)} → " + '、'.join((f'{a} {_數字(群[a])}' for a in 人)))
            continue
        m = re.fullmatch(f'(?:If )?({_名}) (?:gives|gave|hands|handed) ({_名}) (half|a third|a quarter|\\d+/\\d+|{_量X}) of (?:her|his|their) ([a-z]+)', c)
        if m and 群:
            a, b = (m.group(1), m.group(2))
            if a not in 群 or b not in 群:
                return None
            v = 群[a] * _分(m.group(3)) if _分(m.group(3)) is not None else _值(m.group(3))
            群[a] -= v
            群[b] += v
            用 += len(_數們(c))
            步.append(f'短句：{a} 給 {b} {_數字(v)} → {a} {_數字(群[a])}、{b} {_數字(群[b])}')
            continue
        if _背景(c):
            步.append(f'短句：背景：{c}')
            continue
        _除錯('比例分', c)
        return None
    if not 群 or 比 is None or 用 != len(_數們(' '.join(句))) or re.search('\\d', Q):
        return None
    if any((v.denominator != 1 or v < 0 for v in 群.values())):
        return None
    m = re.fullmatch('How many (?:people|persons|individuals) (?:were|are|attended|came)(?: (?:at|in|to) the [a-z ]+)?(?: in total| altogether)?\\?', Q)
    if m and 比[0]:
        v = sum(群.values())
        return _ok(v, 步 + [f'所求：全部＝' + '＋'.join((_數字(x) for x in 群.values())) + f'＝{_數字(v)}'])
    m = re.fullmatch(f"(?:How many ([a-z]+) (?:does|did|will|would) ({_名}) have(?: now| in total| left)?|[Ww]hat(?:'s| is) the total number of ([a-z]+) (?:that )?({_名}) (?:has|had|will have)(?: now)?)\\?", Q)
    if m:
        誰 = m.group(2) or m.group(4)
        if 誰 in 群:
            return _ok(群[誰], 步 + [f'所求：{誰} 有＝{_數字(群[誰])}'])
        return None
    m = re.fullmatch('How many ([a-z]+) (?:were|are) (?:there|at the [a-z ]+)\\?', Q)
    if m:
        g = next((g for g in 群 if _頭(g) == _頭(m.group(1))), None)
        if g:
            return _ok(群[g], 步 + [f'所求：{g}＝{_數字(群[g])}'])
    return None

def 新勝率(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = ' '.join((x.rstrip('.') for x in 句)) + (' ' + 條.rstrip(',') if 條 else '')
    m = re.search(f'(?:has |have |had )?played ({_量X}) (games?|matches?|rounds?)(?: of [a-z]+)? and (?:has )?won (\\d+(?:\\.\\d+)?%|{_量X})(?: of them| of those)?', 全)
    if not m:
        return None
    N = _值(m.group(1))
    勝 = N * _分(m.group(3)) if m.group(3).endswith('%') else _值(m.group(3))
    後 = re.search(f"(?:If (?:he|she|they|{_名}) )?(?:plays|play|played) ({_量X}) more {m.group(2).rstrip('s')}e?s? and (loses|lose|lost|wins|win|won) ({_量X})(?: of them)?", 全)
    if not 後 or 勝.denominator != 1:
        return None
    M, k = (_值(後.group(1)), _值(後.group(3)))
    if k > M:
        return None
    勝2 = 勝 + (M - k if 後.group(2).startswith('los') else k)
    if len(_數們(全)) != 4 or not re.fullmatch('[Ww]hat (?:is|will be|would be) (?:his|her|their) (?:new )?(?:overall )?win(?:ning)? (?:percentage|rate|percent)\\?', Q):
        return None
    v = 勝2 / (N + M) * 100
    return _ok(v, [f'短句：先 {_數字(N)} 場 勝 {_數字(勝)}', f'短句：再 {_數字(M)} 場 {後.group(2)} {_數字(k)} → 勝 {_數字(勝2)}', f'所求：{_數字(勝2)}÷{_數字(N + M)}×100＝{_數字(v) or v}'])

def 轉售利潤(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句))
    後 = re.search(f'(?:The|the) ([a-z ]+?) (?:sells|sold|resells|resold) (?:them|it|those|the [a-z]+) for \\$?({_量X}) (more|less) than {_倍詞RX} (?:that|that much|as much|what (?:he|she|they) paid)', 全) or re.search(f'(?:The|the) ([a-z ]+?) (?:sells|sold|resells|resold) (?:them|it|those|the [a-z]+) for {_倍詞RX} (?:that|that much|as much)()()', 全)
    if not 後:
        return None
    m = re.search('(?:sold|sells|sell) (?:[a-z]+ ){0,3}(?:to (?:an?|the|his|her) [a-z ]+? )?for \\$?(\\d[\\d,]*(?:\\.\\d+)?)\\$?', 全[:後.start()])
    if not m:
        return None
    P = _值(m.group(1))
    if 後.group(3):
        B, K, 向, M = (後.group(1), _值(後.group(2)), 後.group(3), _倍值(後.group(4)))
        賣 = M * P + (K if 向 == 'more' else -K)
    else:
        B, M = (後.group(1), _倍值(後.group(2)))
        賣 = M * P
        K = None
    if M is None or len(_數們(全)) != (2 if K is not None else 1) + (1 if re.search('\\d times', 後.group(0)) else 0):
        return None
    m2 = re.fullmatch(f'How much (?:does|did|will) (?:the |that )?([a-z ]+?) (?:profit|make in profit|earn in profit)\\?|How much profit (?:does|did|will) (?:the |that )?([a-z ]+?) make\\?', 問)
    if not m2 or _頭(m2.group(1) or m2.group(2)) != _頭(B):
        return None
    v = 賣 - P
    if v <= 0:
        return None
    return _ok(v, [f'短句：{B} 買進價＝{_數字(P)}', f'短句：{B} 賣價＝{_數字(M)}×{_數字(P)}' + (f"{('＋' if 後.group(3) == 'more' else '−')}{_數字(K)}" if K is not None else '') + f'＝{_數字(賣)}', f'所求：利潤＝{_數字(賣)}−{_數字(P)}＝{_數字(v)}'])

def 分數多時(q):
    if not _五開():
        return None
    p = _拆五(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句)) + ' ' + 問
    m = re.search(f'takes ({_量X}) (hours?|minutes?|days?|weeks?) to (?:develop|make|build|paint|write|finish|complete|bake|create|knit|sew|fix|clean) an? ([a-z]+)', 全)
    多 = re.search('takes (\\d+/\\d+|\\d+(?:\\.\\d+)?%|half|a third|a quarter) (?:times )?more time|takes (\\d+/\\d+|\\d+(?:\\.\\d+)?%|half|a third|a quarter) (?:times )?longer', 全)
    if not m or not 多:
        return None
    N, U, X = (_值(m.group(1)), m.group(2), m.group(3))
    F = _分(多.group(1) or 多.group(2))
    件 = re.search(f'(?:gave|gives|assigned|assigns|asked) (?:her|his|their) [a-z]+(?:, [A-Z][a-z]+,)? ({_量X}) ([a-z]+)s?\\b()()', 全) or re.search(f'()()({_量X}) ({_頭(X)})s? (?:to (?:develop|make|build|create))', 全)
    if F is None or not 件:
        return None
    K = _值(件.group(1) or 件.group(3))
    if _頭(件.group(2) or 件.group(4)) != _頭(X):
        return None
    if _數集(全) != {N, K} | ({F} if re.search('\\d', 多.group(0)) else set()):
        return None
    if not re.search(f'(?:total|how many) (?:number of )?{U}', 問, re.I):
        return None
    每 = N * (1 + F)
    v = 每 * K
    return _ok(v, [f'短句：每 {X} {_數字(N)} {U}', f'短句：多 {_數字(F) or F} 倍時間 → 每件 {_數字(N)}×(1＋{F})＝{_數字(每)}', f'所求：{_數字(每)}×{_數字(K)}＝{_數字(v)}'])

def 集合補(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    m = re.fullmatch('If (.+?), ((?:[a-z]+ )*?how .+)', 問)
    條, Q = (m.group(1), m.group(2)) if m else (None, 問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    全 = T = None
    群, 關 = ({}, [])
    補 = None
    用, 步 = (0, [])
    for c in [x.rstrip('.') for x in 句]:
        m = re.search(f'\\b(?:all (?:of )?the|There (?:are|were)|has|have|had) ({_量X}) ([a-z]+)\\b', c)
        if m and T is None and (not re.search('times as many|some ', c)):
            T, 全 = (_值(m.group(1)), m.group(2))
            用 += 1
            步.append(f'短句：全體 {全}＝{m.group(1)}')
            continue
        m = re.search(f'(?:has|have|had|There (?:are|were)) {_倍詞RX} as many ([a-z]+) as ([a-z]+)\\b', c)
        if m:
            關.append((m.group(2), _倍值(m.group(1)), m.group(3)))
            用 += len(_數們(c))
            步.append(f'短句：{m.group(2)}＝{m.group(1)}×{m.group(3)}')
            continue
        m = re.fullmatch('There (?:are|were|is) (?:also )?(?:some|a few|several) ([a-z]+)(?: (?:at|in) [a-z ]+)?', c)
        if m and 補 is None:
            補 = m.group(1)
            步.append(f'短句：{補}＝未知（補集）')
            continue
        m = re.fullmatch(f'(?:If )?[Tt]here (?:are|were|is) ({_量X}) ([a-z]+)(?: (?:at|in) [a-z ]+)?', c)
        if m:
            群[m.group(2)] = _值(m.group(1))
            用 += 1
            步.append(f'短句：{m.group(2)}＝{m.group(1)}')
            continue
        if _背景(c):
            步.append(f'短句：背景：{c}')
            continue
        _除錯('集合補', c)
        return None
    if T is None or 補 is None or (not 群) or (用 != len(_數們(' '.join(句)))) or re.search('\\d', Q):
        return None
    for A, k, B in 關:
        Bk = next((g for g in 群 if _頭(g) == _頭(B)), None)
        if Bk is None or k is None or any((_頭(g) == _頭(A) for g in 群)):
            return None
        群[A] = 群[Bk] * k
    if any((_頭(g) == _頭(補) for g in 群)):
        return None
    if not all((_同(g, 全) or _屬於(_頭(g), _頭(全)) for g in list(群) + [補])):
        return None
    m = re.search('\\bhow many ([a-z]+)\\b', Q, re.I)
    if not m or _頭(m.group(1)) != _頭(補):
        return None
    v = T - sum(群.values())
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, 步 + [f'所求：{補}＝{_數字(T)}−' + '−'.join((_數字(x) for x in 群.values())) + f'＝{_數字(v)}'])

def 倍總反推(q):
    if not _五開():
        return None
    p = _拆五(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句))
    m = re.search(f"(?:[Hh]is|[Hh]er|[Tt]heir|{_名}'s) ({_量X}) ([a-z]+) (?:decided to |agreed to |each )?(?:contribute|contributed|chip in|chipped in|pay|paid|donate|donated) (?:an? )?(?:equal|same) (?:amount|sum)", 全)
    n = re.search(f'({_名}|[Hh]e|[Ss]he) (?:added|adds|put in|puts in|contributed|contributes|gave|gives) \\$({_量X})(?: to the (?:contribution|pot|fund|collection|total))?,? (?:making|bringing|so that) the total(?: [a-z]+)? (?:is |was |became )?{_倍詞RX} (?:as much as|what) (?:he|she|{_名}) (?:contributed|added|gave|put in)', 全)
    if not m or not n:
        return None
    K, A, M = (_值(m.group(1)), _值(n.group(2)), _倍值(n.group(3)))
    雜 = re.sub(f'\\b{_量X} (?:weeks?|days?|months?|years?|hours?) (?:after|before|ago|later)\\b', '', 全)
    if M is None or _數集(雜) != {K, A} | ({M} if re.search('\\d', n.group(3)) else set()):
        return None
    if not re.search("\\beach (?:of [A-Za-z']+ )?(?:" + m.group(2) + '|' + _單(m.group(2)) + ')\\b.*\\b(?:contribute|contributed|pay|paid|donate|donated|give|gave)', 問) and (not re.search("\\beach (?:of (?:the|his|her|their|[A-Z][a-z]+'s) )?(?:" + m.group(2) + '|' + _單(m.group(2)) + ')\\b', 問)):
        return None
    總 = M * A
    v = (總 - A) / K
    if v <= 0:
        return None
    return _ok(v, [f'短句：總＝{_數字(M)}×{_數字(A)}＝{_數字(總)}', f'短句：{_數字(K)} {m.group(2)} 共＝{_數字(總)}−{_數字(A)}＝{_數字(總 - A)}', f'所求：每人＝{_數字(總 - A)}÷{_數字(K)}＝{_數字(v) or v}'])

def 用量賣(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句))
    起 = re.search(f'\\b(?:has|had|have|bought|buys) ({_量X}) ([a-z]+) of ([a-z]+)\\b', 全)
    段 = re.findall(f'({_量X}) ([a-z]+)(?: of ([a-z]+))? (?:will be used |is used |are used |)?to (?:make|bake|build|sew|knit|cook|produce) ([a-z]+),? (?:which|that|each of which) (?:require|requires|need|needs|use|uses|take|takes) (\\d+/\\d+|{_量X}) ([a-z]+)(?: of [a-z]+)?(?: each)?', 全)
    價 = re.findall('(?:the )?([a-z]+) for \\$(\\d[\\d,]*(?:\\.\\d+)?) each', 全)
    if not 段 or not 價:
        return None
    數 = {}
    用 = set()
    for A, U, X, Y, b, U2 in 段:
        if _單(U) != _單(U2) or (起 and _單(U) != _單(起.group(2))):
            return None
        b = _值(b) if '/' not in b else Fraction(*map(int, b.split('/')))
        n = _值(A) / b
        if n.denominator != 1:
            return None
        數[_頭(Y)] = (Y, n)
    if 起 and sum((_值(A) for A, *_ in 段)) != _值(起.group(1)):
        return None
    錢 = 0
    步 = [f'短句：{A} {U}÷{b}＝{_數字(數[_頭(Y)][1])} {Y}' for A, U, X, Y, b, U2 in 段]
    if {_頭(y) for y, _ in 價} != set(數):
        return None
    用集 = {_值(起.group(1))} if 起 else set()
    for A, U, X, Y, b, U2 in 段:
        用集 |= {_值(A), _值(b) if '/' not in b else Fraction(*map(int, b.split('/')))}
    用集 |= {_值(pr) for _, pr in 價}
    if _數集(全) != 用集:
        return None
    for y, pr in 價:
        Y, n = 數[_頭(y)]
        錢 += n * _值(pr)
        步.append(f'短句：{Y} {_數字(n)}×${pr}')
    if not re.fullmatch(f'How much (?:money )?(?:will|would|does|did|can) (?:{_名}|he|she|they) (?:earn|make|get|receive)(?: in total| altogether| from (?:the )?[a-z ]+)?\\?', 問):
        return None
    return _ok(錢, 步 + [f'所求：合計＝{_數字(錢) or 錢}'])
_五公 = {'比例分': 比例分, '新勝率': 新勝率, '轉售利潤': 轉售利潤, '分數多時': 分數多時, '集合補': 集合補, '倍總反推': 倍總反推, '用量賣': 用量賣}
_五公觸發 = {'比例分': {'ratio'}, '新勝率': {'win percentage', 'winning percentage', 'win rate'}, '轉售利潤': {'profit'}, '分數多時': {'more time', 'longer'}, '集合補': {'also some', 'are some', 'were some'}, '倍總反推': {'equal amount', 'same amount'}, '用量賣': {'require', 'requires'}}
_子族.update(_五公)
_新子觸發.update(_五公觸發)
合族['公開五族'] = tuple(_五公)
族們四 = 族們四 + [('公開五族', _合族解('公開五族'), '公開五族')]
_項RX = f'({_量X}) (more )?([a-z][a-z\\-]*?)( (?:of|on|in|at|from|for|during) [A-Za-z][A-Za-z ]*?)?'

def _詞根(w):
    w = w.lower()
    for suf in ('ied', 'ed', 'es', 's', 'ing'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w

def 列舉合計(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p or len(p[0]) != 1:
        return None
    句, 問 = (p[0][0].rstrip('. '), p[1])
    if re.search('\\b(?:than|times|twice|half|each|per|every)\\b', 句):
        return None
    項, 主, 動 = ([], None, None)
    m = re.fullmatch(f'({_名}|He|She|They) ([a-z]+(?: [a-z]+){{0,3}}?) ((?:{_量X}) .+)', 句)
    m2 = re.fullmatch(f'({_名}) ([a-z]+) ({_量X}) ([a-z][a-z\\-]*?) and ({_名}) ([a-z]+) ({_量X}) ([a-z][a-z\\-]*?)(?: (?:from|to|at|in|on) [a-z][a-z ]*)?', 句)
    if m2:
        a, v1, n1, x1, b, v2, n2, x2 = m2.groups()
        if v1 != v2 or _單(x1) != _單(x2):
            return None
        主, 動 = ((a, b), v1)
        項 = [(_值(n1), x1, a), (_值(n2), x2, b)]
    elif m:
        主, 動 = ((m.group(1),), m.group(2))
        for it in re.split(', and |, | and ', m.group(3)):
            k = re.fullmatch(_項RX, it)
            if not k:
                return None
            項.append((_值(k.group(1)), k.group(3), (k.group(4) or '').strip()))
        if len(項) < 2 or len({_單(x) for _, x, _ in 項}) != 1:
            return None
    else:
        return None
    if len(_數們(句)) != len(項) or re.search('\\d', 問):
        return None
    X = 項[0][1]
    問 = re.sub('\\s+\\?', '?', 問)
    動詞們 = [w for w in 動.split() if w not in ('with', 'to', 'tag')] or [動]
    尾 = '(?: (?:altogether|in total|in all|together|combined|total))?'
    在 = '(?: (?:in|at|to) the [a-z ]+)?'

    def 對動(qv):
        qv = qv.split()[-1]
        return any((_詞根(qv)[:4] == _詞根(w)[:4] for w in 動詞們)) or (qv in ('have', 'get') and 動詞們[0] in ('brought', 'got', 'had', 'had to'))

    def 對人(誰):
        if not 誰:
            return len(主) == 2
        if len(主) == 1:
            return 誰 == 主[0] or 誰.lower() in _代詞
        return 誰 in (f'{主[0]} and {主[1]}', f'{主[1]} and {主[0]}', 'they')

    def 找(w):
        w = re.sub('^(?:on|in|at|during|of) (?:the )?', '', w.strip())
        w = re.sub(' homework$', '', w)
        中 = [x for x in 項 if (x[2] == w if len(主) == 2 else re.search(f'\\b{re.escape(w)}\\b', x[2]))]
        return 中[0] if len(中) == 1 else None

    def 回(選, 說):
        v = sum((x[0] for x in 選)) if 說 == '和' else 選[0][0] - 選[1][0]
        if v < 0:
            return None
        式 = '＋'.join((_數字(n) for n, _, _ in 選)) if 說 == '和' else f'{_數字(選[0][0])}−{_數字(選[1][0])}'
        return _ok(v, [f"短句：{'、'.join(主)} {動}：" + '｜'.join((f'{_數字(n)} {x} {r}'.strip() for n, x, r in 項)), f'所求：{式}＝{_數字(v)}'])
    k = re.fullmatch(f'How many more ([a-z][a-z\\-]*)(?: of ([a-z ]+?) than ([a-z ]+?))? (?:did|does|do) ({_名}|he|she|they) ([a-z]+(?: to [a-z]+)?)(?: with| to)?(?: ((?:on|in|at|during) [a-z ]+?) than ((?:on|in|at|during) [a-z ]+?)| than ({_名}))?{在}\\?', 問)
    if k:
        if _單(k.group(1)) != _單(X) or not 對動(k.group(5)):
            return None
        if k.group(2):
            a, b = (找(k.group(2)), 找(k.group(3)))
            if not 對人(k.group(4)):
                return None
        elif k.group(6):
            a, b = (找(k.group(6)), 找(k.group(7)))
            if not 對人(k.group(4)):
                return None
        elif k.group(8) and len(主) == 2:
            a, b = (找(k.group(4)), 找(k.group(8)))
        else:
            return None
        return 回([a, b], '差') if a and b and (a is not b) else None
    k = re.fullmatch(f'How many ([a-z][a-z\\-]*)(?: of ([a-z ]+?))? (?:did|does|do) ({_名}|he|she|they|{_名} and {_名}) ([a-z]+(?: to [a-z]+)?)(?: with| to)?(?: ((?:on|in|at|during) (?!all\\b|total\\b|the park\\b)[a-z ]+?))?{尾}{在}\\?', 問) or re.fullmatch(f'How many ([a-z][a-z\\-]*)()() (?:were|are|was) ([a-z]+){尾}(?: from [a-z ]+)?()\\?', 問)
    if not k or _單(k.group(1)) != _單(X) or (not 對動(k.group(4))) or (not 對人(k.group(3))):
        return None
    選段 = k.group(2) or k.group(5)
    if 選段 and len(主) == 1:
        選 = [找(w) for w in re.split(',? and |, ', 選段)]
        if None in 選 or len({id(x) for x in 選}) != len(選):
            return None
        return 回(選, '和')
    if k.group(5) and len(主) == 2:
        return None
    return 回(項, '和')

def 合計減部分(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句))
    a = re.search(f'\\b[Tt]ogether,? (?:their|the|both) ([a-z][a-z ]*?) (weighed|weigh|weighs|cost|costs|measured|measure|totaled|were|was) \\$?({_量X})(?: ([a-z]+))?', 全)
    if not a:
        return None
    X, V, T, U = a.groups()
    b = re.search(f"\\b({_名})'s ([a-z][a-z ]*?) (?:{V}|weighed|cost|measured|were|was) \\$?({_量X})(?: ([a-z]+))?", 全)
    if not b or _頭(b.group(2)) != _頭(X) or (b.group(4) or '') != (U or ''):
        return None
    if len(_數們(全)) != 2 or re.search('\\d', 問):
        return None
    知, 他 = (_值(b.group(3)), _值(T) - _值(b.group(3)))
    d = re.fullmatch('How much more (?:did|do|does) (.+?) (?:weigh|cost|measure) than (.+?)\\?', 問)
    if d and 他 > 0:

        def 份(s):
            s = s.strip()
            if re.fullmatch(f"(?:his|her|{re.escape(b.group(1))}'s)(?: {re.escape(X)}| {re.escape(b.group(2))})?|his|hers|{re.escape(b.group(1))}'s|{re.escape(b.group(1))}", s):
                return 知
            if re.fullmatch(f"(?:his|her|their) [a-z]+'s(?: [a-z ]+)?", s):
                return 他
            return None
        a1, a2 = (份(d.group(1)), 份(d.group(2)))
        if a1 is None or a2 is None or (a1 == a2 and d.group(1) == d.group(2)) or (a1 - a2 <= 0):
            return None
        return _ok(a1 - a2, [f'短句：合計 {X}＝{T}', f'短句：{b.group(1)} 的＝{b.group(3)}；另一份＝{_數字(他)}', f'所求：{_數字(a1)}−{_數字(a2)}＝{_數字(a1 - a2)}'])
    c = re.fullmatch(f"How (?:much|many [a-z]+) (?:did|do|does) (?:his|her|their|the|{_名}'s) ([a-z]+)'s ([a-z][a-z ]*?) (?:weigh|cost|measure)\\?|How (?:much|many [a-z]+) (?:did|do|does) ({_名})'s ([a-z][a-z ]*?) (?:weigh|cost|measure)\\?", 問)
    if not c:
        return None
    誰, 物2 = (c.group(1), c.group(2)) if c.group(1) else (c.group(3), c.group(4))
    if 誰 == b.group(1) or _頭(物2) != _頭(X):
        return None
    v = _值(T) - _值(b.group(3))
    if v <= 0:
        return None
    return _ok(v, [f'短句：合計 {X}＝{T}', f'短句：{b.group(1)} 的＝{b.group(3)}', f'所求：{誰} 的＝{T}−{b.group(3)}＝{_數字(v)}'])

def 距率時(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p or len(p[0]) != 1:
        return None
    s, 問 = (p[0][0].rstrip('.'), p[1])
    m = re.fullmatch(f'({_名}|He|She|They) ([a-z]+) ({_量X}) ([a-z]+) at (?:a (?:speed|rate|pace) of )?({_量X}) ([a-z]+) (?:per|an|a|each) (hour|minute|second|day)', s)
    if not m or _單(m.group(4)) != _單(m.group(6)) or re.search('\\d', 問):
        return None
    k = re.fullmatch(f'How (?:long|many ({m.group(7)})s) (?:did|does|will|would) ({_名}|he|she|they) ([a-z]+)(?: for)?\\?', 問)
    if not k or _詞根(k.group(3))[:4] != _詞根(m.group(2))[:4] or (not (k.group(2) == m.group(1) or k.group(2).lower() in _代詞)):
        return None
    v = _值(m.group(3)) / _值(m.group(5))
    return _ok(v, [f'短句：{m.group(1)} {m.group(2)} {m.group(3)} {m.group(4)}，速率 {m.group(5)} {m.group(6)}/{m.group(7)}', f'所求：時間＝{m.group(3)}÷{m.group(5)}＝{_數字(v) or v} {m.group(7)}s'])
_來詞 = {'came to join them': 1, 'joined them': 1, 'came': 1, 'arrived': 1, 'landed': 1, 'flew away': -1, 'flew off': -1, 'left': -1, 'went away': -1, 'ran away': -1}

def 多類帳(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p or len(p[0]) < 2:
        return None
    句, 問 = p
    s0 = 句[0].rstrip('.')
    m = re.fullmatch(f'(?:There (?:are|were) )?((?:{_量X} [a-z]+(?:, | and |, and ))*{_量X} [a-z]+) (?:were|are|was|is)? ?([a-z]+ing )?(on|in|at|under|near) the ([a-z ]+)', s0)
    if not m:
        return None
    類 = {}
    用 = 0
    for it in re.split(', and |, | and ', m.group(1)):
        n, x = it.split(' ', 1)
        if _單(x) in 類:
            return None
        類[_單(x)] = _值(n)
        用 += 1
    步 = [f'短句：{m.group(4)} 上 ' + '、'.join((f'{x} {_數字(v)}' for x, v in 類.items()))]
    來RX = '|'.join(sorted(_來詞, key=len, reverse=True))
    for s in 句[1:]:
        s = s.rstrip('.')
        k = re.fullmatch(f'((?:{_量X} (?:more )?[a-z]+(?:, | and |, and ))*{_量X} (?:more )?[a-z]+) ({來RX})(?: (?:on|to|from) the [a-z ]+)?', s)
        if not k:
            return None
        號 = _來詞[k.group(2)]
        for it in re.split(', and |, | and ', k.group(1)):
            n, x = re.fullmatch(f'({_量X}) (?:more )?([a-z]+)', it).groups()
            if 號 < 0 and _單(x) not in 類:
                return None
            類[_單(x)] = 類.get(_單(x), 0) + 號 * _值(n)
            用 += 1
            步.append(f"短句：{x} {('＋' if 號 > 0 else '−')}{n} → {_數字(類[_單(x)])}")
    if len(_數們(' '.join(句))) != 用 or re.search('\\d', 問) or min(類.values()) < 0:
        return None
    k = re.fullmatch(f'How many more ([a-z]+) than ([a-z]+) (?:are|were) (?:[a-z]+ing )?(?:on|in|at|under|near) the {re.escape(m.group(4))}(?: now)?\\?', 問)
    if k:
        a, b = (類.get(_單(k.group(1))), 類.get(_單(k.group(2))))
        if a is None or b is None or a < b or (k.group(1) == k.group(2)):
            return None
        return _ok(a - b, 步 + [f'所求：{_數字(a)}−{_數字(b)}＝{_數字(a - b)}'])
    k = re.fullmatch(f'How many ([a-z]+)(?: and ([a-z]+))? (?:are|were) (?:[a-z]+ing )?(?:on|in|at|under|near) the {re.escape(m.group(4))}(?: now| altogether| in all| in total)?\\?', 問)
    if k:
        要 = [x for x in k.groups() if x]
        if any((_單(x) not in 類 for x in 要)) or len(set(要)) != len(要):
            return None
        v = sum((類[_單(x)] for x in 要))
        return _ok(v, 步 + [f'所求：' + '＋'.join((_數字(類[_單(x)]) for x in 要)) + f'＝{_數字(v)}'])
    return None

def 每日多類(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句))
    m = re.search(f'\\b(?:they|he|she|[A-Z][a-z]+) ([a-z]+) ({_量X}) ([a-z]+) of ([a-z]+) ([a-z]+) and ({_量X}) \\3 of ([a-z]+) \\5 (?:per|a|each|every) (day|week|hour|month)\\b', 全)
    if not m or len(_數們(全)) != 2:
        return None
    動, A, 袋, k1, X, B, k2, 期 = m.groups()
    率 = {k1: _值(A), k2: _值(B)}
    if k1 == k2:
        return None
    k = re.fullmatch(f'How many more {袋} of ([a-z]+) {X} than ([a-z]+) {X} (?:are|were|do they) [a-z]+ (?:per|a|each|every) {期}\\?', 問)
    if k:
        a, b = (率.get(k.group(1)), 率.get(k.group(2)))
        if a is None or b is None or a < b:
            return None
        return _ok(a - b, [f'短句：每 {期} {k1} {A}、{k2} {B} {袋}', f'所求：{_數字(a)}−{_數字(b)}＝{_數字(a - b)}'])
    k = re.fullmatch(f'How many {袋} of (?:([a-z]+) )?{X} will they have after ({_量X}) {期}s?(?: of [a-z]+)?\\?', 問)
    if k:
        a = 率.get(k.group(1)) if k.group(1) else sum(率.values())
        if a is None:
            return None
        v = a * _值(k.group(2))
        return _ok(v, [f'短句：每 {期} {k1} {A}、{k2} {B} {袋}', f'所求：{_數字(a)}×{k.group(2)}＝{_數字(v)}'])
    return None

def 其餘補(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    m = re.fullmatch(f'(?:{_主五} (?:has|have|had|owns|bought)|There (?:are|were)) ({_量X}) ((?:pieces of )?[a-z]+)(?: (?:on|in|at) (?:a|an|the) [a-z ]+)?\\.', 句[0])
    if not m or len(句) != 2:
        return None
    T, X = (_值(m.group(1)), m.group(2))
    s = 句[1].rstrip('.')
    k = re.fullmatch('(.+?),? and the (?:rest|others|remaining ones|remainder) (?:are|were) ([a-z]+)', s) or re.fullmatch('(.+?) the (?:rest|others) (?:are|were) ([a-z]+)', s)
    if not k:
        return None
    類 = {}
    for it in re.split(', and |, | and ', k.group(1)):
        j = re.fullmatch(f'({_量X})(?: of them| {re.escape(X)}| ([a-z]+) {re.escape(X)})? (?:are|were|is|was) ([a-z]+)', it) or re.fullmatch(f'({_量X}) ()([a-z]+) {re.escape(X)}', it) or re.fullmatch(f'There (?:are|were) ({_量X}) ()([a-z]+)', it)
        if not j:
            return None
        類[j.group(3)] = _值(j.group(1))
    餘 = k.group(2)
    if 餘 in 類 or len(_數們(' '.join(句))) != len(類) + 1 or re.search('\\d', 問):
        return None
    j = re.fullmatch(f'How many ([a-z]+)(?: ([a-z]+))? (?:are|were|does|did|do) (?:there|{_名}|he|she|they|the [a-z ]+?)(?: have)?(?: (?:on|in|at) (?:the|that|this) [a-z ]+)?\\?', 問)
    if not j:
        return None
    詞 = [w for w in j.groups() if w]
    if 詞[0] != 餘 or (len(詞) == 2 and _單(詞[1]) != _單(X)) or (len(詞) == 1 and False):
        return None
    v = T - sum(類.values())
    if v < 0:
        return None
    return _ok(v, [f'短句：全部 {X}＝{_數字(T)}', '短句：' + '、'.join((f'{a} {_數字(n)}' for a, n in 類.items())) + f'；其餘＝{餘}', f'所求：{_數字(T)}−' + '−'.join((_數字(n) for n in 類.values())) + f'＝{_數字(v)}'])

def 包加零(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    包 = 每 = None
    零 = 吃 = 0
    列 = None
    用 = 0
    X = None
    for s in [x.rstrip('.') for x in 句]:
        m = re.fullmatch(f'{_主五} (?:has|had|have|bought|buys) ({_量X}) ({_袋詞}|packages?) of ([a-z]+)(?: each one having ({_量X}) ([a-z]+))?', s)
        if m and 包 is None:
            包, X = (_值(m.group(1)), m.group(3))
            用 += 1
            if m.group(4):
                if _單(m.group(5)) != _單(X):
                    return None
                每 = _值(m.group(4))
                用 += 1
            continue
        m = re.fullmatch(f'(?:Each|each) (?:pack|package|box|bag|carton|case) (?:has|had|contains|contained|holds|held) ({_量X}) ([a-z]+)(?: in it)?|There (?:are|were) ({_量X}) ([a-z]+) in each (?:pack|package|box|bag|carton|case)', s)
        if m and 包 is not None and (每 is None):
            n, x = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            if _單(x) != _單(X) and x not in ('pieces', 'piece'):
                return None
            每 = _值(n)
            用 += 1
            continue
        m = re.fullmatch(f'{_主五} (?:also )?(?:has|had|have) ({_量X}) extra (?:pieces of )?([a-z]+)', s)
        if m and 包 is not None:
            if _單(m.group(2)) != _單(X):
                return None
            零 += _值(m.group(1))
            用 += 1
            continue
        m = re.fullmatch(f'{_主五} (?:ate|eats|used|uses|lost|loses|gave away) ({_量X}) ([a-z]+)', s)
        if m and 包 is not None:
            if _單(m.group(2)) != _單(X):
                return None
            吃 += _值(m.group(1))
            用 += 1
            continue
        m = re.fullmatch(f'{_主五} (?:was|is) placing (?:her|his|their) ([a-z]+) into rows with ({_量X}) ([a-z]+) in each row', s)
        if m and 列 is None and (_單(m.group(1)) == _單(m.group(3))):
            列 = _值(m.group(2))
            用 += 1
            continue
        return None
    if 包 is None or 每 is None or 用 != len(_數們(' '.join(句))) or re.search('\\d', 問):
        return None
    總 = 包 * 每 + 零 - 吃
    步 = [f'短句：{_數字(包)} 包 × 每包 {_數字(每)} {X}' + (f'＋零 {_數字(零)}' if 零 else '') + (f'−吃 {_數字(吃)}' if 吃 else '') + f'＝{_數字(總)}']
    if 總 < 0:
        return None
    if re.fullmatch(f'How many ([a-z]+)(?: of [a-z]+)? (?:does|did|do) (?:{_名}|he|she|they) have(?: altogether| in all| in total| now| left)?\\?', 問) and _單(re.match('How many ([a-z]+)', 問).group(1)) in (_單(X), 'piece'):
        return _ok(總, 步 + [f'所求：{_數字(總)}'])
    if 吃 and re.fullmatch('How many(?: ([a-z]+))? (?:are|were) left\\?', 問) and (問.split()[2] in ('are', 'were') or _單(問.split()[2]) == _單(X)):
        return _ok(總, 步 + [f'所求：剩＝{_數字(總)}'])
    if 列 and re.fullmatch('How many rows (?:could|can|will|would) (?:she|he|they|[A-Z][a-z]+) make\\?', 問) and (總 % 列 == 0):
        return _ok(總 / 列, 步 + [f'所求：rows＝{_數字(總)}÷{_數字(列)}＝{_數字(總 / 列)}'])
    return None

def 剩工時(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句)) + ' ' + 問
    a = re.search(f'\\b(?:needs|needed|has|had|wants|wanted) to ([a-z]+) ({_量X}) ([a-z]+)', 全)
    b = re.search(f'\\b(?:has|had|have)? ?already ([a-z]+) ({_量X})(?: ([a-z]+))?', 全)
    c = re.search(f'\\b(?:[Ee]ach|[Ee]very) ([a-z]+) takes ({_量X}) (minutes?|hours?|days?|seconds?)', 全)
    if not (a and b and c):
        return None
    X = a.group(3)
    if b.group(3) and _單(b.group(3)) != _單(X) or _單(c.group(1)) != _單(X) or _詞根(b.group(1))[:3] != _詞根(a.group(1))[:3]:
        return None
    if len(_數們(全)) != 3 or not re.search('\\b(?:how long|how much longer|how many (?:minutes|hours|days|seconds))\\b.*\\bthe rest\\b', 問, re.I):
        return None
    T, N, M = (_值(a.group(2)), _值(b.group(2)), _值(c.group(2)))
    if N > T:
        return None
    v = (T - N) * M
    return _ok(v, [f'短句：要 {a.group(1)} {_數字(T)} {X}，已 {_數字(N)}', f'短句：每 {_單(X)} {_數字(M)} {c.group(3)}', f'所求：({_數字(T)}−{_數字(N)})×{_數字(M)}＝{_數字(v)}'])

def 吃後分包(q):
    if not _五開():
        return None
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句)) + ' ' + 問
    a = re.search(f'^(?:For [A-Z][a-z]+,? )?{_主五} (?:baked|bakes|made|makes|uploaded|uploads|picked|picks|has|had|bought|buys|collected|collects|received|receives|got|gets) ({_量X}) ((?:pieces of )?[a-z]+)', 全)
    if not a:
        return None
    T, X = (_值(a.group(1)), a.group(2))
    b = re.search(f'\\bate ({_量X}) of them\\b.*?\\bput ({_量X}) ([a-z]+) in each ([a-z]+)', 全)
    if b and re.search('\\bhow many ([a-z]+) could (?:she|he|they) make\\b', 全, re.I):
        if _單(b.group(3)) != _單(X) or len(_數們(全)) != 3:
            return None
        剩 = T - _值(b.group(1))
        M = _值(b.group(2))
        if 剩 < 0 or 剩 % M:
            return None
        return _ok(剩 / M, [f'短句：{_數字(T)} {X}，吃掉 {b.group(1)} → {_數字(剩)}', f'所求：{_數字(剩)}÷{b.group(2)}＝{_數字(剩 / M)} {b.group(4)}s'])
    b = re.search(f'\\b(?:ate|eats|handed out|hands out|gave away|gives away|sold|sells|used|uses) ({_量X})(?: (?:pieces|of them|[a-z]+))?(?: to [a-z]+)?,? (?:then |and )?(?:\\w+ )?(?:placed|put|decided to use|used|packed) the rest (?:into|to make|in) ([a-z]+)(?: with ({_量X}) in each ([a-z]+))?', 全)
    if b:
        M = _值(b.group(3)) if b.group(3) else None
        if M is None:
            c = re.search(f'\\b[Ii]f each ([a-z]+) (?:takes|needs|uses|requires) ({_量X}) ([a-z]+)', 全)
            if not c or _單(c.group(1)) != _單(b.group(2)) or _單(c.group(3)) != _單(X):
                return None
            M = _值(c.group(2))
        elif _單(b.group(4)) != _單(b.group(2)):
            return None
        if not re.search(f'\\bhow many {b.group(2)} (?:could|can|will|would) (?:she|he|they|[A-Z][a-z]+) make\\b', 問, re.I) or len(_數們(全)) != 3:
            return None
        剩 = T - _值(b.group(1))
        if 剩 < 0 or not M or 剩 % M:
            return None
        return _ok(剩 / M, [f'短句：{_數字(T)} {X}，拿走 {b.group(1)} → 其餘 {_數字(剩)}', f'所求：{_數字(剩)}÷{_數字(M)}＝{_數字(剩 / M)} {b.group(2)}'])
    b = re.search(f'\\bput ({_量X}) ([a-z]+) into one ([a-z]+) and put the rest into ({_量X})(?: different| other)? ([a-z]+)', 全)
    if b and re.search(f'\\bhow many ([a-z]+) (?:were|are) in each (?:of the {b.group(4)} )?{b.group(3)}s?\\b', 問, re.I):
        if len(_數們(全)) != 4 - (1 if b.group(4) in 問 else 0) and len(set(_數們(全))) != 3:
            return None
        剩 = T - _值(b.group(1))
        K = _值(b.group(4))
        if 剩 < 0 or 剩 % K:
            return None
        return _ok(剩 / K, [f'短句：{_數字(T)} {X}，一本放 {b.group(1)} → 剩 {_數字(剩)}', f'所求：{_數字(剩)}÷{b.group(4)}＝{_數字(剩 / K)}'])
    return None
_拿走詞 = '(?:spent|spends|sold|sells|ate|eats|saved|saves|handed out|hands out|gave away|gives away|used|uses|gave|gives|donated|lost|kept|keeps)'
_個位 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
_十位 = {w: 10 * i for i, w in enumerate('_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split(), 0) if w != '_'}

def _數詞轉(q):

    def 換(m):
        w = m.group(0).lower()
        if '-' in w:
            a, b = w.split('-', 1)
            return str(_十位[a] + _個位[b]) if a in _十位 and b in _個位 and (0 < _個位[b] < 10) else m.group(0)
        return str(_十位.get(w, _個位.get(w))) if w in _十位 or (w in _個位 and w not in ('one', 'zero')) else m.group(0)
    return re.sub('\\b(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|five|six|seven|eight|nine))?\\b|\\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen)\\b', 換, q, flags=re.I)

def 其餘分(q):
    if not _五開():
        return None
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = ' '.join((x.rstrip('.') for x in 句)) + (' If ' + 條.rstrip(',') if 條 else '')
    if not re.search('\\bthe rest\\b', 全) or re.search('\\d', Q):
        return None
    a = re.search(f'\\b(?:has|had|have|made|makes|bought|buys|received|receives|got|baked|picked)(?: a total of)? ({_量X}) ((?:pieces of )?[a-z]+)|\\bThere (?:are|were) ({_量X}) ((?:pieces of )?[a-z]+)', 全)
    if not a:
        return None
    T = _值(a.group(1) or a.group(3))
    X = a.group(2) or a.group(4)
    後 = 全[a.end():]
    b = re.search(f"\\b(?:If )?({_量X})(?: (?:of them|pieces|{re.escape(X.split()[-1])}))? (?:were|are|was|is|did not get picked|didn't get picked|left|did not come|didn't come)\\b|\\b{_拿走詞} ({_量X})(?: (?:of them|pieces|tickets|{re.escape(X.split()[-1])}))?|\\b(?:made|makes|has|had|have|bought|picked) ({_量X}) [a-z]+(?: [a-z]+)? and the rest\\b", 後)
    if not b:
        return None
    N = _值(b.group(1) or b.group(2) or b.group(3))
    剩 = T - N
    if 剩 < 0 or len(_數們(全)) not in (2, 3):
        return None
    步 = [f'短句：全部 {_數字(T)} {X}', f'短句：拿走／點名 {_數字(N)} → the rest＝{_數字(剩)}']
    c = re.search('\\bthe rest (?:of [a-z ]+? )?(?:are|were) ([a-z]+)\\b', 全)
    if c and len(_數們(全)) == 2:
        k = re.fullmatch(f'[Hh]ow many(?: {c.group(1)})?(?: ([a-z]+))? (?:are|were|did|does|do)(?: there| (?:she|he|they|{_名}) (?:make|have|get|buy))?(?: in [a-z ]+)?\\?', Q) or re.fullmatch(f'[Hh]ow many(?: ([a-z]+))? (?:are|were) {c.group(1)}\\?', Q)
        if k and (k.group(1) is None or _單(k.group(1)) == _單(X.split()[-1]) or k.group(1) == c.group(1) or re.search(f'{re.escape(a.group(0))} {re.escape(k.group(1))}\\b', 全)) and (c.group(1) in Q):
            return _ok(剩, 步 + [f'所求：the rest（{c.group(1)}）＝{_數字(剩)}'])
        return None
    if len(_數們(全)) != 3:
        return None
    c = re.search(f'\\bthe rest (?:of (?:the )?[a-z ]+? )?(?:were |was )?(?:put |divided |split |placed )?(?:into|over|among|between) ({_量X}) ([a-z]+)', 全)
    if c:
        K = _值(c.group(1))
        k = re.search(f'\\bhow many [a-z ]*?(?:would be |will be |are |were |did [a-z ]+ )?in each ([a-z]+)', Q, re.I)
        if not k or _單(k.group(1)) != _單(c.group(2)) or 剩 % K:
            return None
        return _ok(剩 / K, 步 + [f'所求：{_數字(剩)}÷{_數字(K)}＝{_數字(剩 / K)}'])
    c = re.search(f'\\bthe rest (?:of (?:his|her|their|the) ([a-z]+) )?(?:into|in)? ?([a-z]+)? ?(?:with|had) ({_量X}) (?:[a-z]+ )?(?:in|at|on) each ([a-z]+)', 全)
    if c:
        Y = c.group(4)
        M = _值(c.group(3))
        k = re.search(f'\\bhow many ([a-z]+) (?:could|can|did|does|do|will|would)\\b', Q, re.I)
        if not k or _單(k.group(1)) != _單(Y) or 剩 % M:
            return None
        return _ok(剩 / M, 步 + [f'所求：{_數字(剩)}÷{_數字(M)}＝{_數字(剩 / M)} {Y}'])
    c = re.search(f'\\b(?:use|used|spend|spent) the rest (?:on|to make|for|to buy) ([a-z]+)\\b', 全)
    d = re.search(f'\\b[Ii]f each ([a-z]+) (?:costs?|takes|needs|uses|requires) ({_量X}) ([a-z]+)', 全)
    if c and d and (_單(c.group(1)) == _單(d.group(1))) and (_單(d.group(3)) == _單(X.split()[-1])):
        M = _值(d.group(2))
        k = re.search(f'\\bhow many ([a-z]+) (?:could|can|did|does|do|will|would)\\b', Q, re.I)
        if not k or _單(k.group(1)) != _單(c.group(1)) or 剩 % M:
            return None
        return _ok(剩 / M, 步 + [f'所求：{_數字(剩)}÷{_數字(M)}＝{_數字(剩 / M)} {c.group(1)}'])
    return None
_長詞 = {'long': '長', 'length': '長', 'tall': '長', 'high': '長', 'height': '長', 'wide': '寬', 'width': '寬'}

def 矩形(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = ' '.join((x.rstrip('.') for x in 句)) + (' ' + 條.rstrip(',') if 條 else '')
    量, 單 = ({}, set())
    for m in re.finditer(f'\\b({_量X}) ([a-z]+?)(?:s|es)? (long|wide|tall|high)\\b', 全):
        k = _長詞[m.group(3)]
        if k in 量:
            return None
        量[k] = _值(m.group(1))
        單.add(_單(m.group(2)))
    for m in re.finditer(f'\\ba (length|width|height) of ({_量X}) ([a-z]+)', 全):
        k = _長詞[m.group(1)]
        if k in 量:
            return None
        量[k] = _值(m.group(2))
        單.add(_單(m.group(3)))
    m = re.search(f'\\b(?:a (?:total )?)?area of ({_量X}) square ([a-z]+)', 全)
    if m:
        量['面'] = _值(m.group(1))
        單.add(_單(m.group(2).rstrip('s')) if m.group(2) == 'feets' else _單(m.group(2)))
    單 = {'foot' if u in ('feet', 'feets') else u for u in 單}
    if len(單) != 1 or len(量) != 2 or len(_數們(全)) != 2 or re.search('\\d', Q):
        return None
    u = 單.pop()
    長, 寬, 面 = (量.get('長'), 量.get('寬'), 量.get('面'))
    步 = [f'短句：長方形 ' + '、'.join((f'{k} {_數字(v)}' for k, v in 量.items())) + f'（{u}）']
    t = Q.lower()
    if 面 is None:
        if re.search('\\barea\\b|\\bcover\\b|\\bsquare\\b|\\bcarpet\\b|\\bhow much (?:ground|space|floor)\\b', t) and (not re.search('\\bperimeter\\b|\\bmore\\b|\\blonger\\b', t)):
            v = 長 * 寬
            return _ok(v, 步 + [f'所求：面積＝{_數字(長)}×{_數字(寬)}＝{_數字(v)}'])
        if re.search('\\bperimeter\\b|\\bfence\\b.*\\baround\\b|\\baround\\b', t):
            v = 2 * (長 + 寬)
            return _ok(v, 步 + [f'所求：周長＝2×({_數字(長)}＋{_數字(寬)})＝{_數字(v)}'])
        if re.search('how much longer is (?:her|his|the|their|its) [a-z]+ than it is wide', t) and 長 > 寬:
            return _ok(長 - 寬, 步 + [f'所求：長−寬＝{_數字(長 - 寬)}'])
        return None
    已 = 長 if 長 is not None else 寬
    if re.search('\\b(?:how wide|width|how long|length|how tall|height)\\b', t):
        問長 = bool(re.search('\\b(?:how long|length|how tall|height)\\b', t))
        if 問長 == (長 is not None):
            return None
        v = 面 / 已
        return _ok(v, 步 + [f"所求：{('長' if 問長 else '寬')}＝面積÷另一邊＝{_數字(面)}÷{_數字(已)}＝{_數字(v) or v}"])
    return None

def 等分給(q):
    if not _五開():
        return None
    t = _數詞轉(_正(q))
    m = re.search(f'\\bgave (?:an )?equal (?:numbers?|amounts?) of ([a-z]+(?: [a-z]+)?)(?: and ([a-z]+))? to (?:his|her|their) ({_量X}) ([a-z]+)', t, re.I)
    if not m:
        return None
    K = _值(m.group(3))
    類 = [m.group(1)] + ([m.group(2)] if m.group(2) else [])
    T = {}
    for x in 類:
        a = re.search(f'\\b(?:had|has|have) ({_量X}) {re.escape(x)}\\b', t) or re.search(f'\\b({_量X}) {re.escape(x)}(?: initially)?\\b', t)
        if not a:
            return None
        T[x] = _值(a.group(1))
    留 = re.search(f'\\b(?:still had|still has|has|had) ({_量X}) (?:[a-z]+ )?left\\b', t)
    L = _值(留.group(1)) if 留 else 0
    吃剩 = bool(re.search('\\bate what was left\\b', t))
    if len(_數們(t)) != len(類) + 1 + (1 if 留 else 0):
        return None
    問 = re.split('(?<=[.?])\\s+|,\\s*(?=how\\b)', t)[-1]
    k = re.search(f'\\bhow many ([a-z]+(?: [a-z]+)?(?: and [a-z]+)?) did (?:each (?:person|friend|one|of them)|[A-Z][a-z]+ give to (?:his|her|their) [a-z]+|he give to his [a-z]+|she give to her [a-z]+)', 問, re.I)
    if not k:
        return None
    要 = [w for w in re.split(' and ', k.group(1))]
    if any((w not in T for w in 要)):
        return None
    if re.search('\\bgive to\\b', 問):
        if len(要) != 1 or not 留:
            return None
        v = T[要[0]] - L
        return _ok(v, [f'短句：{要[0]} {_數字(T[要[0]])}，剩 {_數字(L)}', f'所求：給出＝{_數字(T[要[0]])}−{_數字(L)}＝{_數字(v)}'])
    v = 0
    步 = []
    for w in 要:
        n = T[w] - (L if 留 else 0)
        if n < 0 or (n % K and (not 吃剩)):
            return None
        v += n // K
        步.append(f'短句：{w} {_數字(n)} 均分給 {_數字(K)} 人 → 每人 {_數字(n // K)}' + ('（零頭自己吃掉）' if n % K else ''))
    return _ok(v, 步 + [f'所求：每人＝{_數字(v)}'])

def 前後差(q):
    if not _五開():
        return None
    t = _正(q)
    前 = dict(((m.group(1), _值(m.group(2))) for m in re.finditer(f'({_名}) had \\$?({_量X})(?: dollars)?', t)))
    if not 前:
        return None
    後 = {}
    for m in re.finditer(f'({_名}|He|She) [a-z]+ [a-z]+(?: [a-z]+)? over the [a-z]+ and now has \\$?({_量X})(?: dollars)?', t):
        誰 = m.group(1)
        if 誰 in ('He', 'She'):
            if len(前) != 1:
                return None
            誰 = next(iter(前))
        後[誰] = _值(m.group(2))
    if not 後 or len(_數們(t)) != len(前) + len(後):
        return None
    問 = 題文正規.切句(t, '舊無驚嘆')[-1]
    k = re.fullmatch(f'How much (?:money )?did ({_名}|he|she) (?:make|earn|get)(?: [a-z]+ [a-z]+)? ?\\?', 問)
    if k:
        誰 = k.group(1) if k.group(1) in 前 else next(iter(前)) if len(前) == 1 else None
        if 誰 not in 後:
            return None
        v = 後[誰] - 前[誰]
        if v < 0:
            return None
        return _ok(v, [f'短句：{誰} 前 {_數字(前[誰])}、後 {_數字(後[誰])}', f'所求：{_數字(後[誰])}−{_數字(前[誰])}＝{_數字(v)}'])
    if re.fullmatch('How much money do they have together now ?\\?', 問) and len(前) == 2:
        v = sum((後.get(x, 前[x]) for x in 前))
        return _ok(v, [f'短句：現在 ' + '、'.join((f'{x} {_數字(後.get(x, 前[x]))}' for x in 前)), f'所求：合計＝{_數字(v)}'])
    return None

def 需差(q):
    if not _五開():
        return None
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    全 = ' '.join((x.rstrip('.') for x in 句))
    a = re.search(f'\\b({_名}|[Hh]e|[Ss]he|[Tt]hey) (?:needs|need|needed|wants|requires) ({_量X}) ([a-z]+)', 全)
    b = re.search(f'\\b({_名}|[Hh]e|[Ss]he|[Tt]hey) (?:has|have|had|already has|already have) ({_量X}) ([a-z]+)', 全)
    if not a or not b or _單(a.group(3)) != _單(b.group(3)) or (len(_數們(全)) != 2) or re.search('\\d', 問):
        return None
    人們 = {x for x in re.findall(_名, 全) if x not in ('He', 'She', 'They', 'If', 'How', 'The', 'A', 'An')}

    def 同人(x, y):
        x2 = x if x[0].isupper() and x not in ('He', 'She', 'They') else None
        y2 = y if y[0].isupper() and y not in ('He', 'She', 'They') else None
        if x2 and y2:
            return x2 == y2
        return len(人們) <= 1
    k = re.fullmatch(f'How many more ([a-z]+) (?:does|do|did|will) ({_名}|he|she|they) need(?: to [a-z ]+)?\\?', 問)
    if not k or _單(k.group(1)) != _單(a.group(3)) or (not 同人(a.group(1), b.group(1))) or (not 同人(a.group(1), k.group(2))):
        return None
    v = _值(a.group(2)) - _值(b.group(2))
    if v < 0:
        return None
    return _ok(v, [f'短句：{a.group(1)} 需要 {a.group(2)}、已有 {b.group(2)} {a.group(3)}', f'所求：{a.group(2)}−{b.group(2)}＝{_數字(v)}'])

def 每次票(q):
    if not _五開():
        return None
    t = _數詞轉(_正(q))
    m = re.search(f'\\bcosts? ({_量X}) ([a-z]+) (?:per|a|each|for each|for one) ([a-z]+)', t)
    if not m:
        return None
    N, U, 次 = (_值(m.group(1)), m.group(2), m.group(3))
    if not N:
        return None
    a = re.search(f'\\b[Ii]f (?:you|he|she|they|[A-Z][a-z]+) had ({_量X}) {re.escape(U)}', t)
    b = re.search(f'\\b[Ii]f ({_量X}) ([a-z]+) (?:were going to|want to|wanted to|are going to) {re.escape(次)}\\b', t)
    問 = re.split(',\\s*(?=how\\b)|(?<=[.?])\\s+', t)[-1]
    if a and len(_數們(t)) == 2:
        T = _值(a.group(1))
        if re.search(f'\\bhow many {re.escape(U)} would (?:you|he|she|they) have left\\b', 問, re.I):
            v = T % N
            return _ok(v, [f'短句：每 {次} {_數字(N)} {U}，有 {_數字(T)}', f'所求：{_數字(T)} mod {_數字(N)}＝{_數字(v)}'])
        if re.search('\\bhow many times could\\b', 問, re.I):
            v = T // N
            return _ok(v, [f'短句：每 {次} {_數字(N)} {U}，有 {_數字(T)}', f'所求：⌊{_數字(T)}÷{_數字(N)}⌋＝{_數字(v)}'])
    if b and len(_數們(t)) == 2 and re.search(f'\\bhow many {re.escape(U)} would they need\\b', 問, re.I):
        v = _值(b.group(1)) * N
        return _ok(v, [f'短句：每 {次} {_數字(N)} {U}，{b.group(1)} 人', f'所求：{b.group(1)}×{_數字(N)}＝{_數字(v)}'])
    return None
_原形 = {'made': 'make', 'had': 'have', 'bought': 'buy', 'picked': 'pick', 'baked': 'bake', 'collected': 'collect', 'found': 'find', 'got': 'get'}
_減動 = '(?:sold|ate|lost|gave away|used|deleted|threw away|spent|broke|donated)'

def 人多類帳(q):
    if not _五開():
        return None
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    句 = [re.sub('^(?:Later|Then|After that|Now),? ', '', s.rstrip('.')) for s in 句]
    i0 = next((i for i, s in enumerate(句) if re.search('\\d', s)), None)
    if i0 is None:
        return None
    m = re.fullmatch(f'({_名}|He|She|They|[A-Z][a-z]+) (had|has|made|bought|picked|baked|collected|got) ({_量X}) ([a-z][a-z ]*?) and ({_量X}) ([a-z][a-z ]*?)(?: (?:on|in|at) (?:a|an|the|his|her|their) ([a-z ]+))?', 句[i0])
    if not m:
        return None
    主, 起動 = (m.group(1), m.group(2))
    初 = {_單(m.group(4).split()[-1]): _值(m.group(3)), _單(m.group(6).split()[-1]): _值(m.group(5))}
    if len(初) != 2:
        return None
    現 = dict(初)
    末 = None
    用 = 2
    步 = [f'短句：{主} 起點 ' + '、'.join((f'{x} {_數字(v)}' for x, v in 初.items()))]
    代 = f'(?:{re.escape(主)}|he|she|they|He|She|They)'
    for s in 句[i0 + 1:]:
        k = re.fullmatch(f'{代} (?:added|adds|got|bought|received|found|put) ({_量X}) (?:more )?([a-z]+)(?: (?:to|on|in|into) (?:the|his|her|their) [a-z ]+)?', s) or re.fullmatch(f'(?:Her|His|Their) [a-z]+ gave (?:her|him|them) ({_量X}) ([a-z]+)(?: and (?:her|his|their) [a-z]+ gave (?:her|him|them) ({_量X}) ([a-z]+))?', s)
        if k:
            g = list(k.groups()) + [None, None]
            for n, x in ((g[0], g[1]), (g[2], g[3])):
                if n is None:
                    continue
                if _單(x) not in 現:
                    return None
                現[_單(x)] += _值(n)
                用 += 1
            步.append(f'短句：得 → ' + '、'.join((f'{x} {_數字(v)}' for x, v in 現.items())))
            continue
        k = re.fullmatch(f'(?:If )?{代} ({_減動}) ({_量X}) ([a-z]+)(?: and ({_量X}) ([a-z]+))?(?: [a-z ]+)?', s)
        if k:
            for n, x in ((k.group(2), k.group(3)), (k.group(4), k.group(5))):
                if n is None:
                    continue
                if _單(x) not in 現:
                    return None
                現[_單(x)] -= _值(n)
                用 += 1
            步.append(f'短句：{k.group(1)} → ' + '、'.join((f'{x} {_數字(v)}' for x, v in 現.items())))
            continue
        k = re.fullmatch(f'After [a-z]+ing some [a-z ]+? {代} (?:had|has) ({_量X}) ([a-z]+) and ({_量X}) ([a-z]+) left', s)
        if k and 末 is None:
            末 = {_單(k.group(2)): _值(k.group(1)), _單(k.group(4)): _值(k.group(3))}
            if set(末) != set(初):
                return None
            用 += 2
            步.append(f'短句：末量 ' + '、'.join((f'{x} {_數字(v)}' for x, v in 末.items())))
            continue
        return None
    if 用 != len(_數們(' '.join(句))) or re.search('\\d', Q):
        return None
    if min(現.values()) < 0:
        現 = None
    主RX = f'(?:{re.escape(主)}|{re.escape(主.lower())}|he|she|they)'
    k = re.fullmatch(f'How many more ([a-z]+) than ([a-z]+) (?:did|does|do) {主RX} ([a-z]+)(?: now)?\\?', Q)
    if k:
        a, b = (_單(k.group(1)), _單(k.group(2)))
        if a not in 初 or b not in 初 or a == b:
            return None
        if k.group(3) == _原形.get(起動, '') and k.group(3) != 'have':
            表 = 初
        elif k.group(3) == 'have' and 末 is None and (現 is not None):
            表 = 現
        else:
            return None
        v = 表[a] - 表[b]
        return _ok(v, 步 + [f'所求：{_數字(表[a])}−{_數字(表[b])}＝{_數字(v)}']) if v >= 0 else None
    k = re.fullmatch(f'How many more ([a-z]+(?: [a-z]+)?) than ([a-z]+(?: [a-z]+)?) were (?:on|in) (?:the|his|her|their) [a-z ]+\\?', Q)
    if k and 末 is None and (現 is not None):
        a, b = (_單(k.group(1).split()[-1]), _單(k.group(2).split()[-1]))
        if a not in 現 or b not in 現 or a == b:
            return None
        v = 現[a] - 現[b]
        return _ok(v, 步 + [f'所求：{_數字(現[a])}−{_數字(現[b])}＝{_數字(v)}']) if v >= 0 else None
    k = re.fullmatch(f'How many ([a-z]+) (?:does|do) {主RX} have(?: now| left)?\\?', Q)
    if k and 末 is None and (現 is not None) and (_單(k.group(1)) in 現) and (現 != 初):
        return _ok(現[_單(k.group(1))], 步 + [f'所求：{k.group(1)} 現在＝{_數字(現[_單(k.group(1))])}'])
    k = re.fullmatch(f'How many ([a-z]+) did {主RX} (delete|sell|eat|lose|use|give away|throw away)\\?', Q)
    if k and 末 is not None and (_單(k.group(1)) in 末):
        x = _單(k.group(1))
        v = 初[x] - 末[x]
        return _ok(v, 步 + [f'所求：{_數字(初[x])}−{_數字(末[x])}＝{_數字(v)}']) if v >= 0 else None
    return None

def 均分擇類(q):
    if not _五開():
        return None
    t = _數詞轉(_正(q))
    a = re.search(f'\\b(?:has|have|had) ({_量X}) ([a-z]+(?: of [a-z]+)?) and ({_量X}) ([a-z]+(?: of [a-z]+)?)', t)
    if not a:
        return None
    有 = {_單(a.group(2).split()[-1]): _值(a.group(1)), _單(a.group(4).split()[-1]): _值(a.group(3))}
    b = re.search(f'\\b(?:split|splits|divide|divides|share|shares|shared|divided) (?:a collection of |the |her |his |all the )?([a-z]+) (?:into|among|between|with) ({_量X}) ([a-z]+)', t) or re.search(f'\\b(?:is|was) inviting ({_量X}) ([a-z]+)()', t)
    if not b:
        return None
    if b.group(3) == '':
        K, 組, 類 = (_值(b.group(1)), b.group(2), None)
    else:
        類, K, 組 = (_單(b.group(1)), _值(b.group(2)), b.group(3))
    問 = re.split('(?<=[.?])\\s+|,\\s*(?=how\\b)', t)[-1]
    k = re.search(f'\\bhow many ([a-z]+) (?:will|does|do|did|would|can) each ([a-z]+) (?:get|have|receive)\\b', 問, re.I)
    if not k or _單(k.group(2)) != _單(組) or (類 and _單(k.group(1)) != 類) or (_單(k.group(1)) not in 有) or (len(_數們(t)) != 3):
        return None
    n = 有[_單(k.group(1))]
    if not K or n % K:
        return None
    v = n / K
    return _ok(v, [f'短句：有 ' + '、'.join((f'{x} {_數字(y)}' for x, y in 有.items())), f'短句：{k.group(1)} 均分給 {_數字(K)} {組}（另一類不分）', f'所求：{_數字(n)}÷{_數字(K)}＝{_數字(v)}'])
_二分快取 = []

def _二分邊(w):
    if not _二分快取:
        try:
            import json as _j
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '知識庫', '二分屬性.json')
            _二分快取.append(_j.load(open(p, encoding='utf-8'))['屬性'])
        except Exception:
            _二分快取.append([])
    for a in _二分快取[0]:
        if a.get('開關'):
            continue
        for i, 邊 in enumerate(a['值']):
            if w in 邊:
                return (a['名'], i)
    return None

def 二分補(q):
    if not _五開():
        return None
    t = _數詞轉(_正(q))
    if len(_數們(t)) != 2:
        return None
    a = re.search(f'(?:\\b(?:has|have|had|contains|holds) |\\bThere (?:are|were) )({_量X}) ([a-z]+)\\b', t)
    b = re.search(f'(?:^|[.,] )(?:Of these,? |Of them,? )?({_量X}) (?:of (?:the|them|these) )?([a-z]+ )?(?:are|were|is|was) ([a-z-]+)\\s*[.,]', t)
    k = re.search('How many(?: of (?:the|them|these))?(?: ([a-z]+))? (?:are|were|is) (?:still )?([a-z-]+)\\?', t)
    if not (a and b and k) or a.start() > b.start():
        return None
    X = _單(a.group(2))
    if b.group(2) and _單(b.group(2).strip()) != X:
        return None
    if k.group(1) and _單(k.group(1)) != X:
        return None
    e1, e2 = (_二分邊(b.group(3)), _二分邊(k.group(2)))
    if not e1 or not e2 or e1[0] != e2[0] or (e1[1] == e2[1]):
        return None
    N, M = (_值(a.group(1)), _值(b.group(1)))
    if M > N:
        return None
    v = N - M
    return _ok(v, [f'短句：全體 {X} {_數字(N)}', f'短句：{b.group(3)} {_數字(M)}（{e1[0]} 一邊）', f'所求：{k.group(2)}＝另一邊＝{_數字(N)}−{_數字(M)}＝{_數字(v)}'])
_五陳 = {'列舉合計': 列舉合計, '合計減部分': 合計減部分, '距率時': 距率時, '多類帳': 多類帳, '每日多類': 每日多類, '人多類帳': 人多類帳, '均分擇類': 均分擇類, '二分補': 二分補, '其餘補': 其餘補, '包加零': 包加零, '剩工時': 剩工時, '吃後分包': 吃後分包, '其餘分': 其餘分, '矩形': 矩形, '等分給': 等分給, '前後差': 前後差, '需差': 需差, '每次票': 每次票}
_五陳觸發 = {'列舉合計': {'altogether', 'in total', 'in all', ' and '}, '合計減部分': {'together'}, '距率時': {' per ', ' an hour', ' a minute'}, '多類帳': {'join them', 'joined them', 'flew away', 'came'}, '每日多類': {' per day', ' a day', ' per week'}, '其餘補': {'the rest', 'the others'}, '包加零': {'each pack', 'each package', 'each one having', 'extra'}, '剩工時': {'the rest'}, '吃後分包': {'the rest', 'in each package', 'in each'}, '其餘分': {'the rest'}, '矩形': {'area', 'perimeter', ' wide', 'a width of', 'a length of'}, '等分給': {'equal numbers', 'equal number', 'equal amounts'}, '前後差': {'now has'}, '需差': {'how many more'}, '每次票': {' per ride', ' per game', ' per turn'}, '人多類帳': {' and '}, '均分擇類': {'split', 'shares', 'share', 'inviting', 'divide'}, '二分補': {' are ', ' were '}}
_子族.update(_五陳)
_新子觸發.update(_五陳觸發)
合族['陳述五族'] = tuple(_五陳)
族們四 = 族們四 + [('陳述五族', _合族解('陳述五族'), '陳述五族')]

def _族試(q, 層=0):
    for 名, f, 合 in 族們四:
        if f'--不要使用者規則一{名}' in sys.argv:
            continue
        if 合:
            if not _合觸發(合, q):
                continue
            try:
                r = f(q)
            except Exception:
                r = None
            if r is not None:
                return (f'{合}·{r[0]}', r[1])
            continue
        if _子關(名) or not 觸發(名, q):
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    if 層 < 2 and '--不要使用者規則一問句變形' not in sys.argv:
        try:
            r = 問句變形(q, 層)
        except Exception:
            r = None
        if r is not None:
            return ('問句變形', r)
    return None
_單位表 = {'second': ('時', 1), 'minute': ('時', 60), 'hour': ('時', 3600), 'day': ('時', 86400), 'week': ('時', 604800), 'inch': ('長', 1), 'foot': ('長', 12), 'yard': ('長', 36), 'ounce': ('重', 1), 'pound': ('重', 16)}
_助 = '(?:did|does|do|will|would|can|could|has|have|had|is|are|was|were)'

def _單位名(w):
    w = w.lower()
    if w == 'feet':
        return 'foot'
    if w == 'inches':
        return 'inch'
    s = w[:-1] if w.endswith('s') else w
    return s if s in _單位表 else None

def _子問(前, 問, 層, 條=None):
    r = _族試(前 + ' ' + (f'If {條}, {問[0].lower()}{問[1:]}' if 條 else 問), 層 + 1)
    return None if r is None else r[1]['value']

def 問句變形(q, 層=0):
    q = _正二(_正(q))
    p = _拆(q)
    if not p:
        return None
    句, 問 = p
    前 = ' '.join(句)
    條, Q = _問拆(問)
    if 條:
        條 = 條.rstrip(',')
    m = re.fullmatch(f'How (many|much) more (?:([a-z][a-z \\-]*?) )?({_助}) ([A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|they) ([a-z]+)(.*?) than (?:(on|for|in|at|to|with) )?([A-Za-z][A-Za-z ]*?)\\?', Q)
    if m:
        多, X, 助, S, V, 餘, 介, Y = m.groups()
        頭 = f'How {多}' + (f' {X}' if X else '') + f' {助}'
        餘 = 餘.strip()
        if 介:
            if not 餘.startswith(介 + ' '):
                return None
            q1, q2 = (f'{頭} {S} {V} {餘}?', f'{頭} {S} {V} {介} {Y}?')
            說 = f'{餘}／{介} {Y}'
        else:
            if not re.fullmatch('[A-Z][a-z]+(?: [A-Z][a-z]+)?', Y) or (餘 and (not re.fullmatch('(?:in total|altogether|in all|in (?:a|one|the) [a-z]+|(?:on|in|for|at|during) [a-z ]+)', 餘))):
                return None
            q1, q2 = (f"{頭} {S} {V}{(' ' + 餘 if 餘 else '')}?", f"{頭} {Y} {V}{(' ' + 餘 if 餘 else '')}?")
            說 = f'{S}／{Y}'
        a, b = (_子問(前, q1, 層, 條), _子問(前, q2, 層, 條))
        if a is None or b is None or a <= b:
            return None
        return _ok(a - b, [f'問句變形：比較差 拆成兩個子問（{說}）', f'子問：{q1} → {_數字(a) or a}', f'子問：{q2} → {_數字(b) or b}', f'所求：{_數字(a) or a}−{_數字(b) or b}'])
    m = re.fullmatch(f'How many more ([a-z][a-z \\-]*?) than ([a-z][a-z \\-]*?) ({_助}) (.+?)\\?', Q)
    if m:
        A, B, 助, 餘 = m.groups()
        q1, q2 = (f'How many {A} {助} {餘}?', f'How many {B} {助} {餘}?')
        a, b = (_子問(前, q1, 層, 條), _子問(前, q2, 層, 條))
        if a is None or b is None or a <= b:
            return None
        return _ok(a - b, [f'問句變形：比較差 拆成兩個子問（{A}／{B}）', f'子問：{q1} → {_數字(a) or a}', f'子問：{q2} → {_數字(b) or b}', f'所求：{_數字(a) or a}−{_數字(b) or b}'])
    m = re.fullmatch(f'How (many|much) (?:([a-z][a-z \\-]*?) )?({_助}) ([A-Z][a-z]+) and ([A-Z][a-z]+) ([a-z]+)(.*?)\\?', Q)
    if m:
        多, X, 助, A, B, V, 餘 = m.groups()
        餘 = re.sub('\\s*\\b(?:in total|altogether|in all|combined|together)\\b', '', 餘).strip()
        if 餘 and (not re.fullmatch('(?:in (?:a|one|the) [a-z]+|(?:on|in|for|at|during) [a-z ]+)', 餘)):
            return None
        單助 = {'do': 'does', 'have': 'has', 'are': 'is', 'were': 'was'}.get(助, 助)
        頭 = f'How {多}' + (f' {X}' if X else '')
        q1, q2 = (f"{頭} {單助} {A} {V}{(' ' + 餘 if 餘 else '')}?", f"{頭} {單助} {B} {V}{(' ' + 餘 if 餘 else '')}?")
        a, b = (_子問(前, q1, 層, 條), _子問(前, q2, 層, 條))
        if a is None or b is None:
            return None
        return _ok(a + b, [f'問句變形：合計 拆成兩個子問（{A}／{B}）', f'子問：{q1} → {_數字(a) or a}', f'子問：{q2} → {_數字(b) or b}', f'所求：{_數字(a) or a}＋{_數字(b) or b}'])
    m = re.match('How (?:many|much) ([a-z]+)\\b', Q) or re.search(',? in ([a-z]+)\\?$', Q)
    U = _單位名(m.group(1)) if m else None
    if U:
        類 = _單位表[U][0]
        全 = 前 + ' ' + (條 or '')
        if re.search(f"\\b{U}s?\\b|\\b{('feet' if U == 'foot' else U + 'es')}\\b", 全):
            return None
        候 = {_單位名(w) for w in re.findall('\\d (?:[a-z]+-)?([a-z]+)\\b', 全)}
        候 = sorted((w for w in 候 if w and _單位表[w][0] == 類 and (w != U)), key=lambda w: _單位表[w][1])
        if not 候:
            return None
        V = 候[0]
        V詞 = {'foot': 'feet', 'inch': 'inches'}.get(V, V + 's')
        U詞 = m.group(1)
        Q2 = Q[:m.start(1)] + V詞 + Q[m.end(1):]
        v = _子問(前, Q2, 層, 條)
        if v is None:
            return None
        r = v * _單位表[V][1] / _單位表[U][1]
        if r <= 0 or (r * 10000).denominator != 1:
            return None
        return _ok(r, [f'問句變形：換單位 問 {U詞}，資訊段用 {V詞}', f'子問：{Q2} → {_數字(v) or v}', f'所求：{_數字(v) or v} {V詞}＝{_數字(r) or r} {U詞}'])
    return None

def _六開():
    return os.environ.get('使用者規則六') != '0'
_六得 = {'made': 'make', 'makes': 'make', 'make': 'make', 'had made': 'make', 'has made': 'make', 'baked': 'bake', 'bakes': 'bake', 'bought': 'buy', 'buys': 'buy', 'found': 'find', 'finds': 'find', 'received': 'receive', 'receives': 'receive', 'got': 'get', 'gets': 'get', 'picked up': 'pick up', 'picked': 'pick', 'picks': 'pick', 'collected': 'collect', 'won': 'win', 'wins': 'win', 'caught': 'catch', 'catches': 'catch', 'grew': 'grow', 'grows': 'grow', 'earned': 'earn', 'added': 'add', 'adds': 'add', 'gathered': 'gather', 'planted': 'plant'}
_六失 = {'sold': 'sell', 'sells': 'sell', 'ate': 'eat', 'eats': 'eat', 'gave away': 'give away', 'gives away': 'give away', 'gave': 'give', 'gives': 'give', 'threw away': 'throw away', 'throws away': 'throw away', 'lost': 'lose', 'loses': 'lose', 'used': 'use', 'uses': 'use', 'spent': 'spend', 'spends': 'spend', 'sent': 'send', 'sends': 'send', 'donated': 'donate', 'broke': 'break', 'gave out': 'give out', 'handed out': 'hand out', 'deleted': 'delete', 'deletes': 'delete'}
_六態 = {'had': 'have', 'has': 'have', 'have': 'have', 'brought': 'have'}
_六製 = {'make', 'bake'}
_六問動 = {v: '得' for v in _六得.values()} | {v: '失' for v in _六失.values()} | {'have': '態', 'bring': '態'}
_六原 = {'made': 'make', 'sold': 'sell', 'ate': 'eat', 'bought': 'buy', 'found': 'find', 'gave': 'give', 'threw': 'throw', 'lost': 'lose', 'received': 'receive', 'picked': 'pick', 'collected': 'collect', 'baked': 'bake', 'used': 'use', 'sent': 'send', 'spent': 'spend', 'brought': 'bring', 'got': 'get', 'won': 'win', 'caught': 'catch', 'grew': 'grow', 'earned': 'earn', 'added': 'add', 'had': 'have', 'has': 'have'}
_六停 = {'at', 'in', 'on', 'to', 'from', 'for', 'into', 'during', 'with', 'of', 'the', 'a', 'an', 'his', 'her', 'their', 'and', 'while', 'then', 'left', 'now', 'new', 'old', 'more', 'ones', 'them', 'some', 'more', 'than', 'those', 'initially', 'first', 'total', 'all', 'altogether', 'back', 'again', 'too', 'also', 'home', 'off', 'out', 'up', 'away', 'each', 'today', 'yesterday', 'later', 'instead'}
_六時 = '(?:in the (?:morning|afternoon|evening|night)|at night|on (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|yesterday|today|last week|this week)'
_六名外 = {'If', 'Then', 'Now', 'How', 'After', 'Later', 'He', 'She', 'They', 'The', 'A', 'An', 'At', 'In', 'On', 'Every', 'So', 'Also', 'What', 'Each', 'I', 'We', 'It', 'There', 'Finally', 'Next', 'During', 'While', 'When', 'Last', 'This', 'Yesterday', 'Today', 'For', 'Before', 'One', 'Later', 'Initially', 'Originally', 'Together'}

def _六物(np, 前):
    np = re.sub('\\b(?:new|old|more|extra|fresh)\\b', ' ', np)
    np = re.sub('\\s+', ' ', np).strip()
    if np in ('', 'of them', 'of the ones', 'of the old ones', 'ones', 'of those', 'of the new ones'):
        return 前
    m = re.fullmatch('([a-z]+) of ([a-z]+(?: [a-z]+)?)', np)
    if m and m.group(1) not in _六停 and (not set(m.group(2).split()) & _六停):
        return _單(m.group(1)) + ' of ' + m.group(2)
    w = np.split()
    if len(w) > 2 or any((x in _六停 for x in w)):
        return None
    return ' '.join(w[:-1] + [_單(w[-1])])

def _六量列(s, 前):
    out = []
    for part in re.split(',? and |, ', s):
        part = part.strip()
        t = re.search(f' ({_六時})$', part)
        時 = t.group(1) if t else None
        if t:
            part = part[:t.start()]
        m = re.fullmatch(f'({_量X}|some)(?: (.+?))?', part)
        if not m:
            return None
        n = None if m.group(1) == 'some' else _值(m.group(1))
        np = (m.group(2) or '').strip()
        np = re.sub('^(?:of the|of his|of her|of their) (?=\\S+$)', '', np) if np not in ('of them',) and (not np.startswith('of the old')) and (not np.startswith('of the new')) else np
        np = re.sub('(?<=[a-z]) (?:new|old) ones$', '', np) if not np.startswith('of ') else np
        x = _六物(np, 前)
        if x is None and (not re.fullmatch('(?:of )?(?:them|those|the (?:old |new )?ones|(?:old |new )?ones|more|new|extra)?', np)):
            return None
        out.append((x, n, 時))
        前 = x
    return out
_六被 = {'eaten': ('失', 'eat'), 'sold': ('失', 'sell'), 'used': ('失', 'use'), 'lost': ('失', 'lose'), 'broken': ('失', 'break'), 'given away': ('失', 'give away'), 'thrown away': ('失', 'throw away'), 'deleted': ('失', 'delete'), 'spent': ('失', 'spend'), 'bought': ('得', 'buy'), 'made': ('得', 'make'), 'baked': ('得', 'bake'), 'picked': ('得', 'pick'), 'found': ('得', 'find')}

def _六ing(w):
    for 表, 類 in ((_六失, '失'), (_六得, '得')):
        for v in set(表.values()):
            h = v.split()[0]
            g = (h[:-1] if h.endswith('e') and (not h.endswith('ee')) else h) + 'ing'
            if h in ('sell', 'spell'):
                g = h + 'ing'
            if h in ('get', 'win'):
                g = h + h[-1] + 'ing'
            if ' '.join([g] + v.split()[1:]) == w:
                return (類, v)
    return None

def _六子句(c, 主):
    c = c.strip().rstrip('.').strip()
    c = re.sub('^(?:if|then|later|after that|also|so|and)\\b,? ', '', c)
    if _七開():
        c = _七改(c)
        r7 = _七子句(c, 主)
        if r7:
            return r7
    時 = None
    m = re.search(f',? ({_六時})$', c)
    if m and len(re.findall(_六時, c)) == 1:
        時 = m.group(1)
        c = (c[:m.start()] + c[m.end():]).strip()
    主RX = f'(?:{主}|he|she|they)'
    末記 = bool(re.match('now\\b|still\\b', c))
    c = re.sub('^(?:now|then),? ', '', c)
    m = re.match('(?:(?:in|at|on) (?:a|an|the) [a-z]+ )?there (?:were|are|was|is)( now)? ', c)
    if m:
        末記 = 末記 or bool(m.group(1))
        c = 'had ' + c[m.end():]
    m = re.match(f'{主RX} ', c)
    if m:
        c = c[m.end():]
    elif re.match('[a-z]+ (?:had|has|have|made|sold|bought|ate|gave|got)\\b', c) and (not re.match('|'.join(map(re.escape, sorted(list(_六得) + list(_六失) + list(_六態), key=len, reverse=True))), c)):
        return None
    if re.match('still ', c):
        末記 = True
    c = re.sub('^(?:then|also|still|later|now) ', '', c)
    初記 = bool(re.search('\\b(?:initially|at first|in the beginning|originally)\\b', c))
    c = re.sub(',? (?:initially|at first|in the beginning|originally)\\b', '', c)
    c = re.sub('^(?:initially|originally) ', '', c)
    c = re.sub('^(?:during|at|in|on|after|before) the [a-z]+,? (?=\\d|some )', '', c)
    c = re.sub(' in stock$', '', c)
    m = re.fullmatch(f"({_量X}|some)(?: ([a-z]+(?: of [a-z]+)?))? (?:were|was|are|is|have been|had been|got) ({'|'.join(map(re.escape, _六被))})(?: (?:by|at|in|on|to|from|during) [a-z' ]+)?", c)
    if m:
        類, 原 = _六被[m.group(3)]
        n = None if m.group(1) == 'some' else _值(m.group(1))
        x = _六物(m.group(2), None) if m.group(2) else None
        return ('事', 類, 原, [(x, n, None)], 時, False)
    左記 = bool(re.search('\\bleft\\b', c))
    c = re.sub(' left\\b', '', c)
    多記 = bool(re.search('\\b\\d[\\d,.]* more\\b', c))
    for _ in range(2):
        c = re.sub(f",? (?!{_六時}$)(?:at|in|on|to|from|for|into|with) (?:the|his|her|their|a|an|him|them|it)(?: [a-z']+){{0,3}}$", '', c)
    c = re.sub(' (?:there|altogether|in total|in all|total)$', '', c)
    c = re.sub(' (?:back|again|too|also|instead)$', '', c)
    for v, 表, 類 in sorted([(v, 表, 類) for 表, 類 in ((_六態, '態'), (_六得, '得'), (_六失, '失')) for v in 表], key=lambda z: -len(z[0])):
        if True:
            if c.startswith(v + ' '):
                rest = c[len(v) + 1:]
                if 類 == '失' and 表[v] == 'give':
                    if re.match('(?:him|her|them|me|us) \\d[\\d,]* more\\b', rest):
                        return None
                    rest = re.sub('^(?:him|her|them|his [a-z]+|her [a-z]+|their [a-z]+) (?=\\d)', '', rest)
                量 = _六量列(rest, None)
                if not 量:
                    return None
                if 類 == '態':
                    if 時 or any((z[2] for z in 量)):
                        return None
                    if 末記 or 左記:
                        return ('末', 量, 時)
                    return ('起', 量, 時, 初記)
                if 左記:
                    return None
                return ('事', 類, 表[v], 量, 時, 多記)
    return None

def 事件帳(q):
    if not _六開():
        return None
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    m = re.fullmatch('How many(?: ([a-z]+(?: [a-z]+)?))? (?:does|do|did|would|will) (\\w+) need to (give away|sell|buy|get|find|eat|use) so that (?:he|she|they|\\w+) (?:will|would) have (\\d[\\d,]*)(?: ([a-z]+(?: [a-z]+)?))? left\\?', Q)
    if m:
        過去 = {'give away': 'gave away', 'sell': 'sold', 'buy': 'bought', 'get': 'got', 'find': 'found', 'eat': 'ate', 'use': 'used'}[m.group(3)]
        目物 = m.group(1) or m.group(5) or ''
        句 = 句 + [f'{m.group(2)} {過去} some of them.', f'Now {m.group(2)} has {m.group(4)} left.']
        Q = f'How many did {m.group(2)} {m.group(3)}?'
    else:
        目物 = ''
    名們 = {w for w in re.findall('(?<!\\d )\\b[A-Z][a-z]+\\b', ' '.join(句 + [Q])) if w not in _六名外 and (not (_七開() and w in _七時名))}
    if len(名們) == 1:
        主 = re.escape(next(iter(名們)).lower())
    elif not 名們:
        m = re.match(f"(?:in |at )?(?:a|an|the) (?:[a-z]+ )??([a-z]+)(?=,? (?:there|{'|'.join(map(re.escape, list(_六得) + list(_六失) + list(_六態)))})\\b)", 句[0].lower())
        if not m or m.group(1) in _六停:
            return None
        主 = f'(?:(?:a|an|the) (?:[a-z]+ )?{m.group(1)}|it)'
    else:
        return None
    if _七開():
        句 = [re.sub(f"(?i) in {主}'s [a-z]+", '', s) for s in 句]
    if re.search(f"\\b{主}'s\\b", ' '.join(句).lower()):
        return None
    動RX = '|'.join(map(re.escape, sorted(list(_六得) + list(_六失) + list(_六態), key=len, reverse=True)))
    起, 末, 事 = ({}, {}, [])
    末位 = {}
    無失 = set()
    聲明 = False
    用 = 0
    步 = []
    前類 = None
    製無多 = []
    首類 = set()
    for s in 句:
        s0 = s.lower().rstrip('.').strip()
        m = re.fullmatch(f'(?:{主}|he|she|they) (?:collects|likes to collect|loves to collect|collected|has some|had some) ([a-z ]+)', s0)
        if m and (not re.search('\\d', s0)):
            聲明 = True
            if ' and ' not in m.group(1):
                前類 = _六物(m.group(1), None)
            continue
        s0 = re.sub(f'\\b({主}|he|she|they) (?:then|also|later) ', '\\1 ', s0)
        if _七開():
            s0 = _七改(s0)
            m = re.search(',? (?:while|and) not having (lost|sold|used|given away|eaten|broken) (?:a single|any|one) ([a-z]+)$', s0)
            if m:
                無失.add(_單(m.group(2)))
                步.append(f'短句：not having {m.group(1)} any {m.group(2)} → {_單(m.group(2))} 沒有流出')
                s0 = s0[:m.start()]
            m = re.match(f"after some(?: of them)? ({'|'.join(map(re.escape, _七自失))}),? (.+)$", s0)
            if m:
                事.append(('失', _七自失[m.group(1)], 前類, None, None))
                步.append(f'短句：after some {m.group(1)} → 失（{_七自失[m.group(1)]}）?')
                s0 = m.group(2)
        m = re.match('after ([a-z]+ing(?: away| out)?) some(?: of them| of the [a-z]+| ((?!there\\b|he\\b|she\\b|they\\b|it\\b)[a-z]+(?: and [a-z]+)?))?(?: (?:in|at|on) (?:a|an|the) [a-z]+(?: [a-z]+)?)?,? (.+)$', s0)
        if m:
            g = _六ing(m.group(1))
            if g is None or (前類 is None and (not re.search('\\d', m.group(3)))):
                return None
            for w in m.group(2).split(' and ') if m.group(2) else [None]:
                事.append((g[0], g[1], _單(w) if w else None, None, None))
            步.append(f"短句：after {m.group(1)} some {m.group(2) or ''} → {g[0]}（{g[1]}）?")
            s0 = m.group(3)
        句時 = None
        m = re.search(f',? ({_六時})$', s0)
        if m and len(re.findall(_六時, s0)) == 1:
            句時 = m.group(1)
        子 = re.split(f',? (?:and then|while|then|and)\\s+(?=(?:(?:{主}|he|she|they) )?(?:then |also |still |later )?(?:{動RX}|some) )|, (?=(?:{主}|he|she|they) )|,? and (?=\\d[\\d,]* [a-z]+ (?:were|was|are|is) )', s0)
        for c in 子:
            r = _六子句(c, 主)
            if r is None:
                return None
            if r[0] == '事':
                _, 類, 動, 量, 時, 多記 = r
                if (動 in _六製 or not 事) and 類 == '得' and (not 多記):
                    製無多.append(動)
                時 = 時 or 句時
                量 = [(x if x is not None else 前類, n, t or 時) for x, n, t in 量]
                if any((x is None for x, _, _ in 量)):
                    return None
                if not 事:
                    首類.update((x for x, _, _ in 量))
                for x, n, t in 量:
                    事.append((類, 動, x, n, t))
                    用 += n is not None
                    前類 = x
                步.append(f'短句：{c.strip()} → {類}（{動}）' + '、'.join((f"{x} {('?' if n is None else _數字(n))}" + (f'［{t}］' if t else '') for x, n, t in 量)))
            elif r[0] == '起':
                if 起 or (事 and (not r[3])):
                    return None
                for x, n, _ in r[1]:
                    if x is None or n is None:
                        return None
                    if x in 起 and os.environ.get('起點同類合計', '1') != '0':
                        起[x] += n
                        用 += 1
                        前類 = x
                        continue
                    起[x] = n
                    用 += 1
                    前類 = x
                步.append(f'短句：起點 ' + '、'.join((f'{x} {_數字(n)}' for x, n, _ in r[1])))
            else:
                for x, n, _ in r[1]:
                    x = x or 前類
                    if x is None or n is None or x in 末:
                        return None
                    末[x] = n
                    末位[x] = len(事)
                    用 += 1
                步.append(f'短句：末量 ' + '、'.join((f'{x} {_數字(n)}' for x, n, _ in r[1] if x)))
    if not (事 or 起) or 用 != len(_數們(' '.join(句))):
        return None
    if _十二開():
        for x in list(末位):
            後 = [e for e in 事[末位[x]:] if e[2] == x]
            if not 後:
                continue
            if any((e[3] is None for e in 後)):
                return None
            末[x] = 末[x] + sum((e[3] if e[0] == '得' else -e[3] for e in 後))
            if 末[x] < 0:
                return None
            步.append(f'短句：末量句之後還有 {len(後)} 件事 → 最後的 {x}＝{_數字(末[x])}')
    類們 = set(起) | set(末) | {e[2] for e in 事 if e[2] is not None}
    for k in 類們:
        if ' of ' in k and (_單(k.split(' of ')[1].split()[-1]) in {c.split()[-1] for c in 類們 if c != k} or (re.search(f"\\b{re.escape(k.split(' of ')[1])}\\b", Q.lower()) and (not re.search(f"\\b{re.escape(k.split(' of ')[0])}", Q.lower())))):
            return None
    if any((e[2] is None for e in 事)):
        if len(類們) != 1:
            return None
        事 = [(a, b, x if x is not None else next(iter(類們)), n, t) for a, b, x, n, t in 事]
    問初 = bool(re.search('\\b(?:at first|initially|in the beginning|to begin with|at the start|start with)\\b', Q.lower()))
    製開 = not 起 and (not 聲明) and bool(製無多) and (not 問初)

    def 起值(x):
        if x in 起:
            return 起[x]
        return Fraction(0) if 製開 else None
    for x in 無失:
        if x not in 類們 or x in 末 or 起值(x) is None or any((e[2] == x and (e[0] == '失' or e[3] is None) for e in 事)):
            return None
        末[x] = 起值(x) + sum((e[3] for e in 事 if e[2] == x))

    def 解(x):
        s0 = 起值(x)
        未 = [i for i, e in enumerate(事) if e[2] == x and e[3] is None]
        值 = {i: e[3] for i, e in enumerate(事) if e[2] == x and e[3] is not None}
        n未 = len(未) + (s0 is None)
        if n未 == 0:
            if x in 末 and s0 + sum((v if 事[i][0] == '得' else -v for i, v in 值.items())) != 末[x]:
                return None
            return (s0, 值)
        if n未 > 1 or x not in 末:
            return None
        淨 = sum((v if 事[i][0] == '得' else -v for i, v in 值.items()))
        if s0 is None:
            s0 = 末[x] - 淨
            if s0 < 0:
                return None
        else:
            i = 未[0]
            v = (末[x] - s0 - 淨) * (1 if 事[i][0] == '得' else -1)
            if v <= 0:
                return None
            值[i] = v
        return (s0, 值)

    def 現(x):
        if x in 末:
            return 末[x]
        r = 解(x)
        if r is None:
            return None
        s0, 值 = r
        v = s0 + sum((v if 事[i][0] == '得' else -v for i, v in 值.items()))
        return v if v >= 0 else None

    def 動量(x, 動, 時=None):
        hit = [i for i, e in enumerate(事) if e[2] == x and e[1] == 動 and (時 is None or e[4] == 時)]
        if not hit:
            return None
        if all((事[i][3] is not None for i in hit)):
            return sum((事[i][3] for i in hit))
        r = 解(x)
        if r is None:
            return None
        return sum((r[1][i] for i in hit))
    if 目物 and (not (len(類們) == 1 and next(iter(類們)).split()[-1] == _單(目物.split()[-1]))):
        return None
    開類 = set(起) | set(末) | 首類
    if any((e[2] not in 開類 for e in 事)):
        return None
    for x in 類們:
        if x not in 末 and 起值(x) is not None and all((e[3] is not None for e in 事 if e[2] == x)):
            if 起值(x) + sum((e[3] if e[0] == '得' else -e[3] for e in 事 if e[2] == x)) < 0:
                return None
    q0 = Q.lower().rstrip('?').strip()
    q0 = re.sub('\\s+', ' ', q0)
    q0 = re.sub('\\b(?:originally|initially) have\\b', 'have at first', q0)
    q0 = re.sub('\\bhave (?:originally|initially)\\b', 'have at first', q0)
    if len(類們) == 1 and re.match('how many (?:did|does|do|were|was|would|will|are|is) ', q0):
        x1 = next(iter(類們))
        q0 = q0.replace('how many ', f"how many {(x1 if ' of ' in x1 else x1 + 's')} ", 1)
    m = re.fullmatch(f"how many ([a-z]+(?: of [a-z]+)?(?: [a-z]+)?) (?:were|was|have been|had been) ({'|'.join(map(re.escape, _六被))})(?: (?:by|at|in|on|during|from) [a-z' ]+)?", q0)
    if m and _六物(m.group(1), None) in 類們:
        x, v = (_六物(m.group(1), None), _六被[m.group(2)][1])
        hit = [e for e in 事 if e[2] == x and e[1] == v]
        a = None
        if hit and (not (len(hit) == 1 and hit[0][3] is not None)):
            r = 解(x) if any((e[3] is None for e in hit)) else None
            a = sum((e[3] if e[3] is not None else r[1][i] for i, e in enumerate(事) if e in hit)) if r or all((e[3] is not None for e in hit)) else None
        if a is None or a <= 0:
            return None
        return _ok(a, 步 + [f'所求：{v} {m.group(1)}＝{_數字(a)}'])
    主Q = f'(?:{主}|he|she|they)'
    物 = '[a-z]+(?: [a-z]+){0,2}'
    助 = '(?:did|does|do|would|will|could)'
    尾 = "(?: (?:at|in|on|to|from|for|into|with) (?:the|his|her|their|a|an)(?: [a-z']+){1,3})?"

    def 類(np):
        x = _六物(np, None)
        return x if x in 類們 else None

    def 原(v):
        w = v.strip().split()
        return ' '.join([_六原.get(w[0], w[0])] + w[1:]) if w else ''

    def 時抓(s):
        m = re.search(f'\\b({_六時})\\b', s or '')
        return m.group(1) if m else None
    答 = None
    m = re.fullmatch(f'how many more ({物}) {助} {主Q} ([a-z]+(?: away| up)?)(.*?) than (?:(?:those|what|the ones|the number) )?(?:(?:that )?{主Q} ([a-z]+(?: away| up)?))?(.*)', q0)
    if m and 類(m.group(1)) and (答 is None):
        x = 類(m.group(1))
        v1, v2 = (原(m.group(2)), 原(m.group(4) or m.group(2)))
        p1, p2 = (時抓(m.group(3)), 時抓(m.group(5)))
        if v1 == v2 and p1 == p2:
            return None

        def 量(v, p):
            if v in ('have',):
                return None
            return 動量(x, v, p)
        if v1 == 'have' or v2 == 'have':
            return None
        a, b = (量(v1, p1), 量(v2, p2))
        if a is None or b is None or a - b <= 0:
            return None
        答 = (a - b, f"所求：{v1}{('［' + p1 + '］' if p1 else '')} {_數字(a)} − {v2}{('［' + p2 + '］' if p2 else '')} {_數字(b)}＝{_數字(a - b)}")
    m = None if 答 else re.fullmatch(f'how many more ([a-z]+(?: of)?(?: [a-z]+){{0,2}}) than ([a-z]+(?: of)?(?: [a-z]+){{0,2}}) {助} {主Q} ([a-z]+(?: away| up)?)( now| left| in all| in total)?{尾}', q0)
    if m:
        x, y = (類(m.group(1)), 類(m.group(2)))
        if x and y is None and (' of ' in x):
            y = 類(x.split(' of ')[0] + 's of ' + m.group(2))
        v = 原(m.group(3))
        if not x or not y or x == y:
            return None
        if v == 'have':
            a, b = (現(x), 現(y))
        elif v in _六問動:
            a, b = (動量(x, v, 時抓(q0)), 動量(y, v, 時抓(q0)))
        else:
            return None
        if a is None or b is None or a - b <= 0:
            return None
        答 = (a - b, f'所求：{m.group(1)} {_數字(a)} − {m.group(2)} {_數字(b)}＝{_數字(a - b)}')
    m = None if 答 else re.fullmatch(f'how many ({物}) {助} {主Q} (?:still )?(?:have|has)( left| now| then| remaining| at first| initially| in the beginning| to begin with| at the start| in (?:his|her|their) collection(?: now)?)?', q0) or re.fullmatch(f'how many ({物}) (?:are|were|is|was)(?: there)?( left| remaining)(?: (?:in|on|at) (?:the|his|her|their) [a-z ]+)?', q0)
    if m and 類(m.group(1)):
        x = 類(m.group(1))
        尾2 = (m.group(2) or '').strip()
        if 尾2 in ('at first', 'initially', 'in the beginning', 'to begin with', 'at the start'):
            if x in 起:
                return None
            r = 解(x)
            if r is None or (起值(x) is not None and x not in 末):
                return None
            答 = (r[0], f'所求：{m.group(1)} 起點＝{_數字(r[0])}')
        else:
            if x in 末 or not any((e[2] == x for e in 事)):
                return None
            if x in 起 and len(事) == 1 and (事[0][0] == '得'):
                return None
            v = 現(x)
            if v is None:
                return None
            答 = (v, f'所求：{m.group(1)} 現量＝{_數字(v)}')
    m = None if 答 else re.fullmatch(f'how many ({物}) did {主Q} start with', q0)
    if m and 類(m.group(1)) and (類(m.group(1)) not in 起):
        r = 解(類(m.group(1)))
        if r is None:
            return None
        答 = (r[0], f'所求：{m.group(1)} 起點＝{_數字(r[0])}')
    m = None if 答 else re.fullmatch(f'how many ({物}) did {主Q} ([a-z]+(?: away| up)?)(?: in all| in total| altogether)?(.*)', q0)
    if m and 類(m.group(1)) and (原(m.group(2)) in _六問動 or (_七開() and any((e[1] == 原(m.group(2)) for e in 事)))) and (原(m.group(2)) != 'have'):
        x, v = (類(m.group(1)), 原(m.group(2)))
        剩 = m.group(3).strip()
        兩時 = re.fullmatch('in the (morning|afternoon|evening|night) and (?:in the )?(morning|afternoon|evening|night)', 剩)
        if 兩時:
            p1, p2 = ('in the ' + 兩時.group(1), 'in the ' + 兩時.group(2))
            a, b = (動量(x, v, p1), 動量(x, v, p2))
            if p1 == p2 or a is None or b is None:
                return None
            if os.environ.get('使用者規則十五') != '0' and any((e[2] == x and e[1] == v and (e[4] is None) for e in 事)):
                return None
            答 = (a + b, f'所求：{v} {m.group(1)}［{p1}］{_數字(a)}＋［{p2}］{_數字(b)}＝{_數字(a + b)}')
        else:
            if 剩 and (not re.fullmatch(f"(?:in the day|that day|in all|in total|altogether|{_六時}|(?:at|in|on|to|from|for) (?:the|his|her|their|a|an)(?: [a-z']+){{1,3}})", 剩)):
                return None
            p = 時抓(剩)
            hit = [e for e in 事 if e[2] == x and e[1] == v and (p is None or e[4] == p)]
            if not hit or (len(hit) == 1 and hit[0][3] is not None):
                return None
            a = 動量(x, v, p)
            if a is None or a < 0:
                return None
            答 = (a, f'所求：{v} {m.group(1)}' + (f'［{p}］' if p else '') + f'＝{_數字(a)}')
    if 答 is None and _七開():
        答 = _七問(q0, 類, 現, 動量, 解, 起值, 末, 事)
    if 答 is None:
        return None
    return _ok(答[0], 步 + [答[1]])
_六禁 = re.compile('\\b(?:than|total|some|each|per|times|twice|half|others|rest|altogether|left|if|average)\\b')

def _六段(s):
    s = s.lower().rstrip('.').strip()
    s = re.sub('^every day ', '', s)
    位 = [m for m in re.finditer('(?<![\\d.,])(\\d{1,3}(?:,\\d{3})+|\\d+)(\\.\\d{1,3})? ', s)]
    if not 位 or len(位) != len(_數們(s)):
        return [] if not 位 and (not _數們(s)) else None
    前 = s[:位[0].start()].strip().rstrip(',')
    前 = re.sub('^(?:[a-z]+) (?=[a-z])', '', 前, count=1) if 前 and (not re.match('(?:on|in|at|during) ', 前)) else 前
    out = []
    for i, m in enumerate(位):
        end = 位[i + 1].start() if i + 1 < len(位) else len(s)
        seg = s[m.end():end].strip().rstrip(',').strip()
        seg = re.sub(',? and$', '', seg).strip()
        k = re.match('(?:more )?([a-z]+)((?: (?:worth )?of [a-z]+)?)\\b ?(.*)$', seg)
        if not k:
            return None
        物 = _單(k.group(1)) + (' of ' + k.group(2).split()[-1] if k.group(2) else '')
        標 = re.sub('^and ', '', k.group(3)).strip()
        if ',' in 標:
            return None
        out.append((前, _值(m.group(1) + (m.group(2) or '')), 物, 標))
    return out

def 標籤列(q):
    if not _六開():
        return None
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    if any((re.match('(?i)(?:another|a different|a second|other|the other) ', s) for s in 句)):
        return None
    Q = 問.lower().rstrip('?').strip()
    if 問.lower().startswith('if ') or re.search('\\d', Q):
        return None
    m = re.match('how many (more )?([a-z]+)\\b(?: (?:worth )?of ([a-z]+))? (.+)$', Q)
    if not m:
        return None
    差, 問物 = (bool(m.group(1)), _單(m.group(2)) + (' of ' + m.group(3) if m.group(3) else ''))
    項 = []
    for s in 句:
        if _六禁.search(s.lower()):
            if re.search(f'\\b{re.escape(m.group(2))}\\b', s.lower()) or (re.search('\\d', s) is None and False):
                return None
            continue
        r = _六段(s)
        if r is None:
            return None
        項 += r
    項 = [x for x in 項 if x[2] == 問物]
    if len(項) < 2:
        return None
    標RX = '\\b(?:on|in|at|during) .+$'
    if 差:
        k = re.fullmatch('(.+?) than (.+)', m.group(4))
        if not k:
            return None
        t1 = re.search(標RX, k.group(1))
        t2 = re.search(標RX, re.sub('^(?:those |what |the ones )?(?:that )?(?:[a-z]+ )?(?:does|did|do|had|has|have|found|spent|spends) ', '', k.group(2)))
        if not t1 or not t2:
            return None
        t1, t2 = (t1.group(0), t2.group(0))
        if t1 == t2:
            return None

        def 找(t):
            hit = [x for x in 項 if re.search(f'(?:^| ){re.escape(t)}$', x[3]) and x[3][:len(x[3]) - len(t)].strip() in k.group(1)]
            return hit[0] if len(hit) == 1 else None
        a, b = (找(t1), 找(t2))
        if not a or not b or a is b or (a[1] - b[1] <= 0):
            return None
        return _ok(a[1] - b[1], [f'短句：{a[0]} {_數字(a[1])} {a[2]} ［{a[3]}］', f'短句：{b[0]} {_數字(b[1])} {b[2]} ［{b[3]}］', f'所求：［{t1}］{_數字(a[1])} − ［{t2}］{_數字(b[1])}＝{_數字(a[1] - b[1])}'])
    if not re.search('\\b(?:in all|altogether|in total|total)$', m.group(4)) or re.search(' and |,', m.group(4)):
        return None
    if len({x[0] for x in 項}) != 1 or not 項[0][0] or len(項) != len(_數們(' '.join(句))):
        return None
    if not all((re.fullmatch("(?:(?:on|in|at|during|for|from|to|into|this|last|next) [a-z' ]+)?", x[3]) for x in 項)):
        return None
    v = sum((x[1] for x in 項))
    return _ok(v, [f'短句：{x[0]} {_數字(x[1])} {x[2]} ［{x[3]}］' for x in 項] + [f'所求：同一動作各項合計＝{_數字(v)}'])

def 每組乘(q):
    if not _六開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    if len(_數們(t)) != 2 or re.search('\\d[\\d,]*\\.\\d|\\$|%|\\d/\\d', t):
        return None
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    Q = 問.lower()
    if re.search('\\b(?:each|every|per|left|more|need|needed|remain|after|before|if|than|average|share|split)\\b', Q):
        return None
    s = ' '.join(句).lower()
    if re.search('\\b(?:but|except|than|left|lost|gave|quit|equally|same number|same amount|share|split|divide|divided|some)\\b', s):
        return None
    詞 = '[a-z]+(?:-[a-z]+)?'
    G = X = N = M = None
    m = re.search(f'\\b(\\d+) ({詞})(?: ({詞}))?\\b[^.?]*?\\b(\\d+) ({詞}(?: {詞})?) (?:in|on|at|for|inside|around|going around|to) (?:each|every) ({詞})\\b', s)
    if m:
        g1 = {_單(m.group(2))} | ({_單(m.group(3))} if m.group(3) else set())
        if _單(m.group(6)) in g1:
            N, M, X, G = (m.group(1), m.group(4), m.group(5), m.group(6))
    if G is None:
        m = re.search(f'\\b(\\d+) ({詞}(?: {詞})?),? each (?:having|with|has|containing|holding|holds|contains|having about) (\\d+) ({詞}(?: {詞})?)\\b', s)
        if m:
            N, G, M, X = (m.group(1), m.group(2), m.group(3), m.group(4))
    if G is None:
        m = re.search(f'\\b(\\d+) ({詞}) (?:{詞} ){{1,3}}?(\\d+) ({詞}(?: {詞})?) each\\b', s)
        if m and (not re.search('[,.]', m.group(0))):
            N, G, M, X = (m.group(1), m.group(2), m.group(3), m.group(4))
    if G is None:
        return None
    xs = {_單(w) for w in X.split()}
    k = re.match(f'how (?:many|much) ({詞})(?: ({詞}))?\\b', Q)
    if not k:
        return None
    問們 = [_單(w) for w in k.groups() if w]
    if not (xs & set(問們) or ('time' in 問們 and xs & {'minute', 'hour'})):
        return None
    if _單(G) in 問們[:1]:
        return None
    v = _值(N) * _值(M)
    return _ok(v, [f'短句：{N} 個 {_單(G)}', f'短句：每個 {_單(G)} {M} {X}', f'所求：{N}×{M}＝{_數字(v)}'])

def 上位合計(q):
    if not _六開():
        return None
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    Q = 問.lower().rstrip('?').strip()
    if re.search('\\d', Q) or re.search('\\b(?:more|left|each|per|than|average|difference)\\b', Q):
        return None
    m = re.fullmatch('(?:how many (?:pieces of |kinds of |types of |items of )?([a-z]+(?: [a-z]+)?) (?:did|do|does|were|was|are|is|will|would|could)\\b.*?\\b(?:altogether|in all|in total|total|all together)|what (?:is|was) the total (?:number|amount) of ([a-z]+(?: [a-z]+)?) .*)', Q)
    if not m:
        return None
    類 = (m.group(1) or m.group(2)).strip()
    項 = []
    for s in 句:
        if _六禁.search(s.lower()) and re.search('\\d', s):
            return None
        r = _六段(s)
        if r is None:
            return None
        項 += r
    if len(項) < 2 or len(項) != len(_數們(' '.join(句))) or len({x[0] for x in 項 if x[0]}) > 1:
        return None
    if any((x[2] == _單(類.split()[-1]) or x[2].endswith(' ' + _單(類.split()[-1])) for x in 項)):
        return None
    if not all((re.fullmatch("(?:(?:on|in|at|during|for|from|to|into|this|last|next|the) [a-z' ]+)?", x[3]) for x in 項)):
        return None
    J = _集合()
    for x in 項:
        try:
            r = J.屬於(x[2].split()[-1], _單(類.split()[-1]))
        except Exception:
            return None
        if not (r and r.get('種') == '答' and (r.get('值') == 1)):
            return None
    v = sum((x[1] for x in 項))
    return _ok(v, [f'短句：{_數字(x[1])} {x[2]}（屬於 {類}）' for x in 項] + [f'所求：{類} 合計＝{_數字(v)}'])

def 均分每組(q):
    if not _六開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    Q = 問.lower().rstrip('?').strip()
    m = re.fullmatch('how many(?: ([a-z]+(?: [a-z]+)?))? (?:will|would|should|must|are|is|can|could|do|does|did)(?: there)?(?: [a-z]+){0,3}? (?:in|on|into|at|to) each ([a-z]+(?:-[a-z]+)?)(?: [a-z ]+)?', Q)
    if not m:
        return None
    s = ' '.join(句).lower()
    if re.search('\\$|%|\\d\\.\\d|\\b(?:more|than|left|every|per|total|some)\\b', s):
        return None
    if _八開() and re.search('\\b(?:the rest|rest of|remaining|remainder|what is left|leftover|left over)\\b', s):
        return None
    if not re.search('\\b(?:equally|evenly|equal|same number|same amount|divided|divide|split|put away in|placed|place|put them|stacks|live in)\\b', s + ' ' + Q):
        return None
    C = _單(m.group(2))
    數物 = []
    for k in re.finditer('(?<![\\d.,])(\\d[\\d,]*) ((?:[a-z]+-)?[a-z]+)(?: ([a-z]+))?', s):
        w1, w2 = (k.group(2), k.group(3))
        數物.append((_值(k.group(1)), _單(w1), _單(w2) if w2 else None))
    if len(數物) != len(_數們(s)):
        return None
    除 = [x for x in 數物 if x[1] == C or x[2] == C or x[1].endswith('-' + C)]
    if m.group(1):
        X = _單(m.group(1).split()[-1])
        被 = [x for x in 數物 if (x[1] == X or x[2] == X) and x not in 除]
    else:
        被 = [x for x in 數物 if x not in 除]
    if len(除) != 1 or len(被) != 1:
        return None
    if not m.group(1) and len(數物) != 2:
        return None
    N, M = (被[0][0], 除[0][0])
    if not M or N % M:
        return None
    v = N / M
    return _ok(v, [f'短句：總量 {_數字(N)} {被[0][1]}', f'短句：平均分進 {_數字(M)} 個 {C}', f'所求：每個 {C}＝{_數字(N)}÷{_數字(M)}＝{_數字(v)}'])
_六長物 = '(?:hair|pencil|rope|board|ribbon|stick|candle|plant|tree|string|wire|pole|beard)'
_六長位 = '(?:inches|inch|feet|foot|cm|centimeters|centimeter|meters|meter|yards|yard|mm)'

def 長度帳(q):
    if not _六開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip().lower()
    if not re.search(_六長物, t):
        return None
    數 = _數們(t)
    位 = re.findall(f'(?<![\\d.,])\\d[\\d,]*(?:\\.\\d+)? ({_六長位})\\b', t)
    if not 數 or len(位) != len(數) or len({_單(u) if u not in ('feet',) else 'foot' for u in 位}) != 1:
        return None
    U = 位[0]
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    Q = Q.lower().rstrip('?').strip()
    N = f'(\\d[\\d,]*(?:\\.\\d+)?) {U}'
    起 = 末 = None
    事 = []
    for s in 句:
        s = s.lower().rstrip('.').strip()
        s = re.sub('^(?:if|then|later|after that),? ', '', s)
        for c in re.split(',? (?:and then|then|and) (?=(?:he|she|it|they) |(?:cut|grew|grows|sharpen))|, (?=now )', s):
            c = re.sub('^(?:if|then|later) ', '', c.strip())
            m = re.fullmatch(f"(?:[a-z]+'s|his|her|the|a|an) (?:[a-z]+ )?{_六長物} (?:was|is|is now|was now) {N} long(?: initially| at first| before)?", c)
            if m and 起 is None and (not re.search('\\bnow\\b', c)) and (not 事):
                起 = _值(m.group(1))
                continue
            m = re.fullmatch(f"(?:now |after (?:a|the) haircut,? )?(?:[a-z]+'s |his |her |the |its )?(?:{_六長物}|it) (?:is|was) (?:now )?{N} long", c)
            if m and (re.search('\\bnow\\b|after', c) or 起 is not None):
                if 末 is not None:
                    return None
                末 = _值(m.group(1))
                if re.match('after (?:a|the) haircut', c):
                    事.append(None)
                continue
            m = re.fullmatch(f"(?:it|(?:[a-z]+'s |his |her |the )?{_六長物}) (?:again )?(?:grew|grows|grow|will grow) (?:by )?(\\d[\\d,]*(?:\\.\\d+)?) (?:more )?{U}", c)
            if m:
                事.append(_值(m.group(1)))
                continue
            m = re.fullmatch(f'(?:[a-z]+ )?(?:he |she |they )?(?:cut|cuts|sharpens|sharpened|sharpen|trimmed|trims) (?:off )?(?:{N}|(some) {U})(?: off)?(?: of (?:his|her|the) [a-z]+)?(?: on [a-z]+)?', c)
            if m:
                事.append(-_值(m.group(1)) if m.group(1) else None)
                continue
            m = re.fullmatch(f'(?:[a-z]+ )?(?:he |she )?(?:sharpens it|gets a haircut|got a haircut|cut it)', c)
            if m:
                事.append(None)
                continue
            return None
    if 起 is None and 末 is None:
        return None
    未 = [i for i, v in enumerate(事) if v is None]
    if len(未) + (起 is None) + (末 is None) != 1:
        if not (len(未) == 0 and 起 is not None and (末 is None)):
            return None
    淨 = sum((v for v in 事 if v is not None))
    if 起 is None:
        起 = 末 - 淨
    elif 末 is None and (not 未):
        末 = 起 + 淨
    elif 未:
        事[未[0]] = 末 - 起 - 淨
        if 事[未[0]] >= 0:
            return None
    if 末 < 0 or 起 <= 0:
        return None
    步 = [f'短句：起點 {_數字(起)} {U}', '短句：變化 ' + '、'.join((('+' if v > 0 else '−') + _數字(abs(v)) for v in 事)), f'短句：末量 {_數字(末)} {U}']
    if re.fullmatch("how long (?:is|will|would) (?:[a-z]+'s |his |her |the |it)?(?:[a-z]+ )?(?:" + _六長物[3:-1] + ')?(?: be)?(?: now| then| after [a-z ]+)?', Q):
        return _ok(末, 步 + [f'所求：現長＝{_數字(末)}']) if 事 else None
    if re.fullmatch("how long was (?:[a-z]+'s |his |her |the )?(?:" + _六長物[3:-1] + ')(?: before [a-z ]+| initially| at first| to begin with)', Q):
        return _ok(起, 步 + [f'所求：起點＝{_數字(起)}'])
    if re.fullmatch("how much (?:of (?:[a-z]+'s |his |her |the )?[a-z]+ )?(?:did (?:he|she|they|[a-z]+) (?:cut|sharpen|trim)(?: off)?(?: of (?:his|her|the) [a-z]+)?|got cut off|was cut off)", Q):
        剪 = -sum((v for v in 事 if v < 0))
        if 剪 <= 0 or any((v > 0 for v in 事)):
            return None
        return _ok(剪, 步 + [f'所求：剪掉＝{_數字(剪)}'])
    return None
_六進 = {'came in': 'come', 'came': 'come', 'come': 'come', 'joined': 'join', 'join': 'join', 'arrived': 'arrive', 'got on': 'get on', 'flew up': 'fly up', 'moved in': 'move in', 'came to live': 'come', 'came over': 'come'}
_六出 = {'left': 'leave', 'leave': 'leave', 'got off': 'get off', 'flew away': 'fly away', 'went away': 'go away', 'died': 'die', 'quit': 'quit', 'moved away': 'move away', 'leave': 'leave'}
_六動態 = '(?:living|sitting|riding|playing|swimming|standing|waiting|working|staying|parked|perched)'

def 場所帳(q):
    if not _六開():
        return None
    p = _拆(_數詞轉(_正(q)))
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    while 句 and (not re.search('\\d|\\bsome\\b', 句[0])):
        句 = 句[1:]
    if not 句 or re.search('\\b(?:each|per|every|times|twice|half|than|cost|costs|\\$|dollars?)\\b', ' '.join(句).lower()):
        return None
    進RX = '|'.join(map(re.escape, sorted(_六進, key=len, reverse=True)))
    出RX = '|'.join(map(re.escape, sorted(_六出, key=len, reverse=True)))
    物RX = '[a-z]+(?: [a-z]+)?'
    量RX = '(\\d[\\d,]*|some)'
    起, 末, 事 = ({}, {}, [])
    用 = 0
    步 = []
    for s in 句:
        s = s.lower().rstrip('.').strip()
        s = re.sub('^(?:if|then|later|now|finally|so)\\b,? ', '', s)
        s = re.sub('^(?:at|during|in|on|after|before) (?:the|a|an) [a-z]+(?: [a-z]+)?,? (?=\\d|some |another |there )', '', s)
        s = re.sub('^as they were [a-z ]+?, ', '', s)
        s = re.sub('^in [a-z]+ [a-z]+ (?=there )', '', s)
        上種 = None
        for c in re.split(',? (?:and then|and|while|then) (?=(?:another |some )?\\d|some |another |there )|, (?=\\d|some |another |there )', s):
            c = c.strip()
            c = re.sub('^(?:if|then|later|now|so)\\b,? ', '', c)
            if 上種 and re.fullmatch(f'{量RX} ({物RX})(?: (?:in|on|at|near) (?:the|a|an) [a-z ]+)?', c):
                c = ('there are ' if 上種 == '起' else 'there are now ') + c
            m = re.fullmatch(f'after {量RX} ({物RX}) ({出RX}|{進RX})(?: the [a-z]+)?(?:,? (.+))?', c)
            if m:
                c0 = f'{m.group(1)} {m.group(2)} {m.group(3)}'
                cs = [c0] + ([m.group(4)] if m.group(4) else [])
            else:
                cs = [c]
            for c in cs:
                終記 = bool(re.search('\\b(?:left|altogether|in the end|at the end(?: of [a-z ]+)?|now|still)\\b', c))
                初記 = bool(re.search('\\b(?:initially|at first|at the start(?: of [a-z ]+)?|in the beginning|to begin with|originally)\\b', c))
                c = re.sub(',? \\b(?:in the end|at the end(?: of the [a-z]+)?|at the start(?: of the [a-z]+)?|in the beginning|to begin with|initially|at first|originally|altogether)\\b', '', c)
                c原 = c
                for _ in range(2):
                    c = re.sub(",? (?:at|in|on|near|from|to|into|for|of) (?:the|a|an|his|her|their) [a-z' ]+$", '', c)
                c = re.sub(' (?:for (?:the )?winter|to [a-z]+|from the [a-z]+|that day|today)$', '', c)
                m = re.fullmatch(f'there (?:are|were|is|was)(?: still)?( now)? {量RX} ((?!left\\b)[a-z]+(?: (?!left\\b|{_六動態}\\b)[a-z]+)?)(?: {_六動態}(?: [a-z ]+)?)?( left| now)?', c) or re.fullmatch(f'{量RX} ({物RX}) (?:were|are) ({_六動態})( [a-z ]+)?', c)
                if m and m.re.pattern.startswith('there'):
                    now, n, x = (m.group(1), m.group(2), m.group(3))
                    x = ' '.join(x.split()[:-1] + [_單(x.split()[-1])])
                    if (now or 終記) and (not 初記):
                        if n == 'some' or x in 末:
                            return None
                        末[x] = _值(n)
                        用 += 1
                        步.append(f'短句：末量 {x} {n}')
                        上種 = '末'
                    else:
                        if x in 起 or (事 and (not 初記)):
                            return None
                        起[x] = None if n == 'some' else _值(n)
                        用 += n != 'some'
                        步.append(f'短句：起點 {x} {n}')
                        上種 = '起'
                    continue
                if m:
                    n, x = (m.group(1), m.group(2))
                    x = ' '.join(x.split()[:-1] + [_單(x.split()[-1])])
                    if x in 起 or 事:
                        return None
                    起[x] = None if n == 'some' else _值(n)
                    用 += n != 'some'
                    步.append(f'短句：起點 {x} {n}')
                    continue
                m = re.fullmatch(f'(?:another )?{量RX}(?: more| new| other)? ({物RX}) ({進RX}|{出RX})(?: [a-z ]+)?', c原)
                if m and (not re.search('\\b(?:the|a|an)\\b', m.group(2))):
                    n, x, v = (m.group(1), m.group(2), m.group(3))
                    x = ' '.join(x.split()[:-1] + [_單(x.split()[-1])])
                    類 = '得' if v in _六進 else '失'
                    原 = _六進.get(v) or _六出.get(v)
                    事.append((類, 原, x, None if n == 'some' else _值(n)))
                    用 += n != 'some'
                    步.append(f'短句：{n} {x} {v} → {類}')
                    continue
                m = re.fullmatch(f'{量RX} ({物RX}) (?:were|are) left', c)
                if m and m.group(1) != 'some':
                    x = ' '.join(m.group(2).split()[:-1] + [_單(m.group(2).split()[-1])])
                    if x in 末:
                        return None
                    末[x] = _值(m.group(1))
                    用 += 1
                    步.append(f'短句：末量 {x} {m.group(1)}')
                    continue
                return None
    if 用 != len(_數們(' '.join(句))) or not (事 or 末):
        return None
    類們 = set(起) | set(末) | {e[2] for e in 事}
    if any((a != b and _屬於(a, b) for a in 類們 for b in 類們)):
        return None

    def 解(x):
        s0 = 起.get(x)
        if x not in 起:
            s0 = None
        未 = [i for i, e in enumerate(事) if e[2] == x and e[3] is None]
        值 = {i: e[3] for i, e in enumerate(事) if e[2] == x and e[3] is not None}
        淨 = sum((v if 事[i][0] == '得' else -v for i, v in 值.items()))
        n未 = len(未) + (s0 is None)
        if n未 == 0:
            if x in 末 and s0 + 淨 != 末[x]:
                return None
            return (s0, 值, s0 + 淨)
        if n未 > 1 or x not in 末:
            return None
        if s0 is None:
            s0 = 末[x] - 淨
            if s0 < 0:
                return None
        else:
            i = 未[0]
            v = (末[x] - s0 - 淨) * (1 if 事[i][0] == '得' else -1)
            if v <= 0:
                return None
            值[i] = v
        return (s0, 值, 末[x])
    for x in 類們:
        r = 解(x)
        if r and r[2] < 0:
            return None
    q0 = re.sub('\\s+', ' ', Q.lower().rstrip('?').strip())

    def 類(np):
        w = np.split()
        x = ' '.join(w[:-1] + [_單(w[-1])])
        if x in 類們:
            return [x]
        if all((_屬於(c, x) for c in 類們)) and len(類們) > 1:
            return sorted(類們)
        return None

    def 量(xs, 何):
        tot = 0
        for x in xs:
            r = 解(x)
            if r is None:
                return None
            tot += r[0] if 何 == '起' else r[2]
        return tot
    m = re.fullmatch(f'how many more ({物RX}) ({進RX}|{出RX}|stayed behind|stayed|remained)(?: [a-z ]+?)? than (?:those |the ones )?(?:that |who |which )?({進RX}|{出RX}|stayed behind|stayed|remained)\\b.*', q0)
    if m and 類(m.group(1)) and (len(類(m.group(1))) == 1):
        x = 類(m.group(1))[0]
        r = 解(x)
        if r is None:
            return None

        def 取(v):
            if v in ('stayed behind', 'stayed', 'remained'):
                return r[2]
            原 = _六進.get(v) or _六出.get(v)
            hit = [i for i, e in enumerate(事) if e[2] == x and e[1] == 原]
            return sum((r[1][i] for i in hit)) if hit else None
        a, b = (取(m.group(2)), 取(m.group(3)))
        if a is None or b is None or a - b <= 0 or (m.group(2) == m.group(3)):
            return None
        return _ok(a - b, 步 + [f'所求：{m.group(2)} {_數字(a)} − {m.group(3)} {_數字(b)}＝{_數字(a - b)}'])
    m = re.fullmatch(f'how many ({物RX}) (?:are|were|was|is)(?: there)?(?: [a-z ]+?)?( at first| initially| to begin with| at the start| in the beginning)?', q0)
    if m and 類(m.group(1)):
        xs = 類(m.group(1))
        何 = '起' if re.search('\\b(?:at first|initially|to begin with|at the start|in the beginning)\\b', q0) else '末'
        if 何 == '末' and (not re.search('\\b(?:left|now|in the end|then|altogether|still|at the end|after)\\b', q0)) and (not 事):
            return None
        if 何 == '末' and all((x in 末 for x in xs)) and (len(xs) == 1):
            return None
        if 何 == '起' and all((x in 起 and 起[x] is not None for x in xs)):
            return None
        v = 量(xs, 何)
        if v is None or v < 0:
            return None
        return _ok(v, 步 + [f"所求：{('起點' if 何 == '起' else '現量')} {m.group(1)}＝{_數字(v)}"])
    m = re.fullmatch(f'how many ({物RX}) ({進RX}|{出RX})(?: [a-z ]+)?', q0)
    if m and 類(m.group(1)) and (len(類(m.group(1))) == 1):
        x = 類(m.group(1))[0]
        r = 解(x)
        原 = _六進.get(m.group(2)) or _六出.get(m.group(2))
        hit = [i for i, e in enumerate(事) if e[2] == x and e[1] == 原]
        if r is None or not hit or (len(hit) == 1 and 事[hit[0]][3] is not None):
            return None
        v = sum((r[1][i] for i in hit))
        return _ok(v, 步 + [f'所求：{m.group(2)} {m.group(1)}＝{_數字(v)}'])
    return None
_六陳 = {'事件帳': 事件帳, '標籤列': 標籤列, '每組乘': 每組乘, '上位合計': 上位合計, '均分每組': 均分每組, '長度帳': 長度帳, '場所帳': 場所帳}
_六陳觸發 = {'事件帳': {' sold ', ' ate ', ' gave ', ' threw away', ' lost ', ' found ', ' bought ', ' made ', ' received ', ' picked ', ' collected ', ' used ', ' sent ', ' baked '}, '標籤列': {'how many more', 'in all', 'altogether', 'in total'}, '每組乘': {' each ', ' every '}, '上位合計': {'altogether', 'in all', 'in total', 'total', 'all together'}, '均分每組': {'in each', 'into each', 'on each', 'to each'}, '長度帳': {' long'}, '場所帳': {'came', 'joined', 'left', 'got on', 'got off', 'flew', 'went away', 'arrived', 'died', 'quit'}}
_子族.update(_六陳)
_新子觸發.update(_六陳觸發)
合族['陳述六族'] = tuple(_六陳)
族們四 = 族們四 + [('陳述六族', _合族解('陳述六族'), '陳述六族')]

def _七開():
    return _六開() and os.environ.get('使用者規則七') != '0'
_七時名 = {'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Halloween', 'Christmas', 'Thanksgiving', 'Easter', 'Valentine', 'Another', 'But', 'However', 'Still', 'Meanwhile', 'Afterwards', 'Some', 'All', 'Only'}
_七自失 = {'died': 'die', 'left': 'leave', 'quit': 'quit', 'melted': 'melt', 'ran away': 'run away', 'flew away': 'fly away', 'wilted': 'wilt'}
_七包 = '(?:box|bag|pack|package|set|jar|bucket|basket|case|carton|bunch)'

def _七改(c):
    c = re.sub('^(?:after|during|at the end of|by the end of|before|over) (?:a|an|the) [a-z]+(?: [a-z]+)?,? (?=(?:he|she|they|some|only|\\d)\\b|[a-z]+ (?:had|has|got|gave|lost|sold)\\b)', '', c)
    c = re.sub(f'\\b(?:a|one) {_七包} of (?=\\d|some\\b)', '', c)
    c = re.sub('\\bonly (?=had\\b|has\\b)', '', c)
    c = re.sub('\\b((?:have|has|had) \\d[\\d,]* [a-z]+) to (?:sell|give away|spend|use)$', '\\1', c)
    c = re.sub(',? (?:in |on |during )?the (?:first|second|third|fourth|fifth|last|next|following) (?:week|day|month|year|round|hour)\\b', '', c)
    if re.search('\\b(?:initially|at first|originally|in the beginning)\\b', c):
        c = re.sub('\\bhad (?:grown|planted|bought|collected|picked|gotten|got|received) (?=\\d|some\\b)', 'had ', c)
    return c

def _七子句(c, 主):
    m = re.fullmatch(f"({_量X}|some)(?: ([a-z]+(?: [a-z]+)?))?(?: (?:in|on|at|of|from) [a-z' ]+?)? ({'|'.join(map(re.escape, _七自失))})", c)
    if m and m.group(3) != 'left':
        n = None if m.group(1) == 'some' else _值(m.group(1))
        x = _六物(m.group(2), None) if m.group(2) else None
        if m.group(2) and x is None:
            return None
        return ('事', '失', _七自失[m.group(3)], [(x, n, None)], None, False)
    m = re.fullmatch(f'(?:another )?({_量X})(?: ([a-z]+))? (?:are|were|was|is|got) (?:made into|turned into|used for|used in|used to make|cooked into) [a-z ]+', c)
    if m:
        x = _六物(m.group(2), None) if m.group(2) else None
        if m.group(2) and x is None:
            return None
        return ('事', '失', 'use', [(x, _值(m.group(1)), None)], None, False)
    m = re.fullmatch(f"({_量X}) ([a-z]+(?: [a-z]+)?) (?:were|are|was|is) (?:still )?left(?: (?:in|on|at) [a-z' ]+)?", c)
    if m:
        x = _六物(m.group(2), None)
        return ('末', [(x, _值(m.group(1)), None)], None) if x else None
    m = re.fullmatch(f'(?:(?:{主}|he|she|they) )?([a-z]+) ((?:some|{_量X}) more [a-z]+(?: and (?:(?:some|{_量X}) more )?[a-z]+)?) from (?:her|his|their|the|a|an) [a-z ]+', c)
    if m and m.group(1) not in _六態 and (m.group(1) not in _六失) and (not m.group(1).endswith('ing')):
        列 = re.sub('^some more ([a-z]+) and ([a-z]+)$', 'some more \\1 and some more \\2', m.group(2))
        量 = _六量列(列, None)
        if not 量:
            return None
        v = _六原.get(m.group(1), _六得.get(m.group(1), m.group(1)))
        return ('事', '得', v, 量, None, True)
    return None
_新子觸發['事件帳'] = set(_新子觸發['事件帳']) | {' cut ', ' died', ' grew ', ' got ', 'lost or given', ' left '}
_七留 = {'survived': '現', 'stayed': '現', 'stayed behind': '現', 'remained': '現', 'were left': '現', 'are left': '現'}

def _七問(q0, 類, 現, 動量, 解, 起值, 末, 事):

    def 量(x, w):
        w = w.strip()
        if w in _七留:
            return 現(x)
        v = _七自失.get(w) or _六原.get(w.split()[0], None)
        if v is None:
            return None
        if w in _七自失:
            v = _七自失[w]
        return 動量(x, v)
    動 = '(survived|stayed behind|stayed|remained|died|left|quit|melted|ran away|flew away)'
    m = re.fullmatch(f'how many more ([a-z]+) {動}(?: (?:in|during|after) the [a-z]+| the [a-z]+)? than (?:those|the ones|the number) (?:that|who|which) {動}(?: (?:in|during|after) the [a-z]+| the [a-z]+)?', q0)
    if m and 類(m.group(1)):
        x = 類(m.group(1))
        if m.group(2) == m.group(3):
            return None
        a, b = (量(x, m.group(2)), 量(x, m.group(3)))
        if a is None or b is None or a < 0 or (b < 0) or (a - b <= 0):
            return None
        return (a - b, f'所求：{m.group(2)} {_數字(a)} − {m.group(3)} {_數字(b)}＝{_數字(a - b)}')
    m = re.fullmatch("what(?:'s| is| was) the difference between (?:of )?the number of ([a-z]+) before ([a-z]+ing) and after \\2", q0)
    if m and 類(m.group(1)):
        x = 類(m.group(1))
        r, v = (解(x), 現(x))
        if r is None or v is None or r[0] - v <= 0:
            return None
        return (r[0] - v, f'所求：{m.group(1)} 起點 {_數字(r[0])} − 現量 {_數字(v)}＝{_數字(r[0] - v)}')
    m = re.fullmatch('how many ([a-z]+) (?:had been|have been|were|was) (lost|given away|sold|used|eaten|broken)(?: or (lost|given away|sold|used|eaten|broken))?', q0)
    if m and 類(m.group(1)) and m.group(3):
        x = 類(m.group(1))
        s0 = 起值(x)
        if s0 is None or x not in 末 or any((e[2] == x and e[0] == '得' and (e[3] is None) for e in 事)):
            return None
        進 = s0 + sum((e[3] for e in 事 if e[2] == x and e[0] == '得'))
        a = 進 - 末[x]
        if a <= 0:
            return None
        return (a, f'所求：流出合計＝起點＋得 {_數字(進)} − 末量 {_數字(末[x])}＝{_數字(a)}')
    m = re.fullmatch('how many more ([a-z]+) than ([a-z]+) (?:are|were) (?:there|left)(?: now)?(?: (?:in|on|at) (?:the|his|her|their) [a-z]+)?(?: now)?', q0)
    if m and 類(m.group(1)) and 類(m.group(2)) and (類(m.group(1)) != 類(m.group(2))):
        a, b = (現(類(m.group(1))), 現(類(m.group(2))))
        if a is None or b is None or a - b <= 0:
            return None
        return (a - b, f'所求：{m.group(1)} {_數字(a)} − {m.group(2)} {_數字(b)}＝{_數字(a - b)}')
    return None
_七詞 = '[a-z]+(?:-[a-z]+)?'
_七NP = f'{_七詞}(?: {_七詞}){{0,3}}?'
_七有 = '(?:has|have|had|takes|take|took|needs|need|needed|contains|contain|contained|holds|hold|held|can hold|could hold|can fit|could fit|gets|get|got|uses|use|used|requires|require|required|carries|carry|is filled with|was filled with|is to contain|will contain|should contain|would contain|has room for|can seat|seats|is stuffed with|comes with|came with|has a capacity of|had a capacity of|can carry|could carry)'
_七停 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'your', 'large', 'small', 'big', 'new', 'old', 'extra', 'more', 'full', 'same', 'different', 'of', 'and', 'each', 'every', 'there', 'he', 'she', 'they', 'it', 'we', 'i', 'you', 'them', 'him', 'is', 'are', 'was', 'were', 'be', 'to', 'in', 'on', 'for', 'with', 'per', 'at', 'that', 'which', 'who', 'total', 'all', 'some', 'many', 'much', 'how', 'if', 'then', 'so', 'but'}
_七片 = {'piece', 'pieces', 'bit', 'bits', 'kind', 'kinds', 'type', 'types'}
_七人 = {'student', 'people', 'person', 'kid', 'child', 'children', 'passenger', 'guest', 'friend', 'player', 'member', 'camper', 'customer', 'visitor', 'adult'}
_七同 = {'package': 'pack', 'packet': 'pack', 'people': 'person', 'children': 'child'}

def _七單(np):
    if not np:
        return None
    np = re.sub('^(?:(?:new|old|large|small|big|little|extra|fresh|empty|whole) )+', '', np)
    w = np.split()
    if not w:
        return None
    if any((x in _七停 or x.isdigit() for x in w)):
        if ' of ' in np and w[0] not in _七停:
            pass
        else:
            return None
    if ' of ' in np:
        a, b = np.split(' of ', 1)
        if not a or not b or a.split()[-1] in _七停 or (b.split()[-1] in _七停):
            return None
        h = b.split()[-1] if a.split()[-1] in _七片 else a.split()[-1]
    else:
        h = w[-1]
    h = _單(h)
    return _七同.get(h, h)
_七禁 = re.compile("\\$|%|\\d\\.\\d|\\d/\\d|\\b(?:but|left|lost|gave away|ate|eaten|quit|except|all but|than|twice|half|times|already|still|remaining|rest|broke|broken|didn't|did n't|didn ?'t|couldn't|could n't|not|only|fewer|less|minus|instead|another|others|other|either|equally|share|split|divided|average|percent|discard|discarded|wilted|died|used up|spent|sold|cost|costs|price|dollars?|cents?|ratio|years? old)\\b")

def _兩類聯立(q):
    t = re.sub('\\s+', ' ', q.lower())
    率們 = re.findall('\\beach ([a-z]+(?: [a-z]+)?) (?:has|have|had|is worth|costs?|weighs|holds|carries|seats|needs) (?:\\d+|\\w+) ([a-z]+)', t)
    G們 = {g for g, _ in 率們}
    X們 = {_單(x) for _, x in 率們}
    return len(G們) >= 2 and len(X們) == 1 and (len(re.findall('\\d+', t)) >= 4)

def 組量帳(q):
    if not _七開():
        return None
    if os.environ.get('組量帳兩類讓位', '1') != '0' and _兩類聯立(q):
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    if _七禁.search(' '.join(句).lower()) or re.search('[$%]|\\d\\.\\d|\\b(?:than|left|more|after|before|extra|average|remain)\\b', 問.lower()):
        return None
    率, 個, 額 = ([], {}, {})
    步, 未用 = ([], [])
    種說, 多種 = ({}, set())
    N = '(\\d[\\d,]*)'
    NP = _七NP
    for s in 句:
        s = s.lower().rstrip('.').strip()
        s = re.sub('^(?:if|then|so|also|and|now|together|in all|altogether),? ', '', s)
        s = re.sub('\\bcontaines\\b', 'contains', s) if False else s
        原s = s

        def 率加(G, X, M, 說):
            g, x = (_七單(G), _七單(X))
            if not g or not x or g == x:
                raise ValueError
            if _十開():
                舊 = [i for i, (g2, x2, _) in enumerate(率) if (g2, x2) == (g, x)]
                if 舊 and 種說.get((g, x), (None, ()))[0] == 說 and (X.strip() not in 種說[g, x][1]):
                    i = 舊[0]
                    率[i] = (g, x, 率[i][2] + _值(M))
                    種說[g, x] = (說, 種說[g, x][1] + (X.strip(),))
                    多種.add(x)
                    步.append(f'短句：每個 {g} 再 {M} {X.strip()}（同類分色，相加＝{_數字(率[i][2])} {x}）')
                    return ' ◆ '
                種說.setdefault((g, x), (說, (X.strip(),)))
            率.append((g, x, _值(M)))
            步.append(f'短句：每個 {g} {M} {x}（{說.strip()}）')
            return ' ◆ '

        def 個加(n, G, 說):
            g = _七單(G)
            if not g or g in 個:
                raise ValueError
            個[g] = _值(n)
            步.append(f'短句：{g} {n} 個（{說.strip()}）')
            return ' ◆ '
        try:
            s = re.sub(f'\\b(?:there (?:are|is|were|was) also |in addition,? |additionally,? |plus |an additional |another )(?:there (?:are|is|were|was) )?{N} ({NP})(?: (?:extra|more))?(?= (?:are|is|were|was|needed|for)\\b|$)|\\b{N} extra ({NP})(?=$| for| in| on| at)|\\b{N} ({NP}) extra\\b', lambda m: 額.__setitem__(_七單(m.group(2) or m.group(4) or m.group(6)), _值(m.group(1) or m.group(3) or m.group(5))) or 步.append(f'短句：額外 {m.group(1) or m.group(3) or m.group(5)} {m.group(2) or m.group(4) or m.group(6)}') or ' ◆ ' if _七單(m.group(2) or m.group(4) or m.group(6)) else m.group(0), s)
            s = re.sub(f'\\b{N} ({NP})(?: and {N} ({NP}))? in each of (?:the|his|her|their|its) {N} ({NP})(?=,| and |$)', lambda m: 個加(m.group(5), m.group(6), m.group(0)) + 率加(m.group(6), m.group(2), m.group(1), m.group(0)) + (率加(m.group(6), m.group(4), m.group(3), m.group(0)) if m.group(3) else ''), s)
            s = re.sub(f'\\b{N} ({NP}) (?:with|of) {N} ({NP})(?: and {N} ({NP}))? (?:in|on|at|inside) each ({NP})\\b', lambda m: 個加(m.group(1), m.group(2), m.group(0)) + 率加(m.group(7), m.group(4), m.group(3), m.group(0)) + (率加(m.group(7), m.group(6), m.group(5), m.group(0)) if m.group(5) else '') if _七單(m.group(2)) == _七單(m.group(7)) else m.group(0), s)
            s = re.sub(f'\\b(?:with|having|containing|holding|holds|has|have|had|put|puts|placed|places) {N} ({NP}) and {N} ({NP}) (?:in|on|inside|at|for|per|to) (?:each|every) ({NP})\\b', lambda m: 率加(m.group(5), m.group(2), m.group(1), m.group(0)) + 率加(m.group(5), m.group(4), m.group(3), m.group(0)), s)
            s = re.sub(f'\\binside each ({NP}) there (?:were|are|was|is) {N} ({NP})(?: and {N} ({NP}))?', lambda m: 率加(m.group(1), m.group(3), m.group(2), m.group(0)) + (率加(m.group(1), m.group(5), m.group(4), m.group(0)) if m.group(4) else ''), s)
            s = re.sub(f'\\b{N} ({NP}),? each (?:having|with|containing|holding|stuffed with|filled with|has|having the|with the|carrying) {N} ({NP})\\b', lambda m: 個加(m.group(1), m.group(2), m.group(0)) + 率加(m.group(2), m.group(4), m.group(3), m.group(0)), s)
            s = re.sub(f'\\beach ({_七詞}(?: {_七詞})?)(?: of {_七詞}(?: {_七詞})?)?(?: (?:she|he|they|we|i) (?:bought|made|had|has|got|ordered))?(?: in [a-z ]+?)? {_七有} {N} ({NP})(?: and {N} ({NP}))?(?: in it| in them| each)?(?= and |,|$)', lambda m: 率加(m.group(1), m.group(3), m.group(2), m.group(0)) + (率加(m.group(1), m.group(5), m.group(4), m.group(0)) if m.group(4) else ''), s)
            s = re.sub(f'\\beach ({_七詞}(?: {_七詞})?) (?:is|was) {N} ({_七詞}) (?:long|tall|wide|high)(?= and |,|$)', lambda m: 率加(m.group(1), m.group(3), m.group(2), m.group(0)), s)
            s = re.sub(f'\\b(?:gave|gives|give|handed|hands) each ({_七詞}(?: {_七詞})?) {N} ({NP})(?= and |,|$)', lambda m: 率加(m.group(1), m.group(3), m.group(2), m.group(0)), s)
            s = re.sub(f'\\b(?:it )?(?:took|takes) (?:[a-z]+ )?{N} ({NP}) to (?:finish|read|complete|make|build|fill|do) each ({NP})\\b', lambda m: 率加(m.group(3), m.group(2), m.group(1), m.group(0)), s)
            s = re.sub(f'\\b{N} ({NP}) (?:in|on|inside|for|per|to|into|at) (?:each|every|a|an|one|per) ({NP})(?= (?:in|on) (?:each|a|every)\\b|,| and |$)', lambda m: 率加(m.group(3), m.group(2), m.group(1), m.group(0)), s)
            s = re.sub(f'\\b{N} ({NP}) per ({NP})(?=,| and |$)', lambda m: 率加(m.group(3), m.group(2), m.group(1), m.group(0)), s)
            s = re.sub(f'\\b(?:in |on |to |for )?each of (?:the|his|her|their|its) {N} ({NP})(?=,| and |$)', lambda m: 個加(m.group(1), m.group(2), m.group(0)), s)
            s = re.sub(f'\\ba total of {N} ({NP})(?= in| for| on|,| and |$)', lambda m: 個加(m.group(1), m.group(2), m.group(0)), s)
            s = re.sub(f'\\b{N} ({NP})(?= in| for| on| to| at| from| that| which| who| this|,| and |$)', lambda m: 個加(m.group(1), m.group(2), m.group(0)), s)
        except ValueError:
            return None
        if _數們(s):
            return None
        if re.search('\\beach\\b|\\bper\\b|\\bevery\\b', s) and '◆' not in s and (not re.search('\\beach (?:house|block|row)\\b', 原s)):
            return None
    if not 率:
        return None
    Q = 問.lower().rstrip('?').strip()
    Q = re.sub('\\s+', ' ', Q)
    Q = re.sub(' (?:in total|in all|altogether|all together|total)\\b', '', Q)
    if re.search('\\d', Q):
        return None
    if 多種:
        修 = {w for (g, x), (_, 原們) in 種說.items() if x in 多種 for 原 in 原們 for w in 原.split()[:-1]}
        if 修 & set(re.findall('[a-z]+', Q)):
            return None
    單們 = {g for g, _, _ in 率} | {x for _, x, _ in 率} | set(個) | set(額)
    比 = None
    m = re.fullmatch(f'how (?:many|much) ({NP}) (?:(?:did|does|do|will|would|should|could|can|must|are|is|were|was) )?(?:there )?(?:[a-z]+ ){{0,3}}?(?:in |on |to |for |into |inside )?(?:each|every|per|a single|(?<=in |on )an?) ({_七詞}(?: {_七詞})?)(?: [a-z ]+)?', Q)
    if m and _七單(m.group(1)) in 單們 and (_七單(m.group(2)) in 單們):
        比 = (_七單(m.group(2)), _七單(m.group(1)))
    m2 = re.fullmatch(f'how (?:many|much) ({NP}) (?:did|does|do|will|would|should) each ({_七詞}(?: {_七詞})?) (?:need|have|take|get|contain|hold|use|require|receive)(?: [a-z ]+)?', Q)
    if m2 and _七單(m2.group(1)) in 單們 and (_七單(m2.group(2)) in 單們):
        比 = (_七單(m2.group(2)), _七單(m2.group(1)))
    問單 = []
    if 比 is None:
        if re.search('\\b(?:each|per|every)\\b', Q):
            return None
        m = re.fullmatch(f'how many ({NP}) and ({NP}) (?:did|does|do|will|would|are|is|were|was|can|could) .*', Q)
        if m and _七單(m.group(1)) in 單們 and (_七單(m.group(2)) in 單們):
            問單 = [_七單(m.group(1)), _七單(m.group(2))]
        else:
            m = re.fullmatch(f'how many ({NP}) (?:are|is|were|was|did|does|do|will|would|should|could|can|must|have|has|had)\\b.*', Q) or re.fullmatch(f'how many ({NP})', Q)
            if not m:
                return None
            u = _七單(m.group(1))
            頭字 = m.group(1).split()
            if len(頭字) > 1 and os.environ.get('讀英文十三問主詞', '1') != '0' and (頭字[0] in ('people', 'children') or re.fullmatch('[a-z]{3,}s', 頭字[0])) and (_七單(頭字[0]) in 單們) and (_七單(頭字[0]) != u):
                u = _七單(頭字[0])
            if u not in 單們:
                return None
            問單 = [u]
    人們 = [u for u in 個 if u in _七人]
    座 = [(g, x, v) for g, x, v in 率 if x == 'seat']
    if 座 and len(人們) == 1 and ('seat' not in 個) and 問單 and (問單[0] == 座[0][0]):
        個['seat'] = 個[人們[0]]
        步.append(f"短句：常識 一個 {人們[0]} 一個座位 → seat {_數字(個['seat'])}")
    n = dict(個)
    頂 = {x for _, x, _ in 率}

    def 傳(n):
        for _ in range(6):
            for g, x, v in 率:
                多入 = any((x2 == x and g2 != g for g2, x2, _ in 率))
                if 多入 and x in 額:
                    return False
                e = 額.get(x, 0)
                if g in n and x not in n:
                    n[x] = v * n[g] + e
                elif x in n and g not in n:
                    n[g] = (n[x] - e) / v
                elif g in n and x in n and (v * n[g] + e != n[x]) and (not x == 'seat'):
                    return False
        return True
    if any((u not in 單們 for u in 額)) or not 傳(n):
        return None
    if any((v.denominator != 1 for u, v in n.items() if u not in 問單)):
        return None
    if 比:
        G, X = 比
        if any((g == G and x == X for g, x, _ in 率)):
            return None
        if G in n and X in n and (not 額):
            v = n[X] / n[G]
        elif not 額 and (not 個):
            n2 = {G: Fraction(1)}
            if not 傳(n2) or X not in n2:
                return None
            v = n2[X]
            步.append(f'短句：取 1 個 {G} 來推')
        else:
            return None
        if v <= 0 or v.denominator != 1:
            return None
        return _ok(v, 步 + [f'所求：每個 {G} 的 {X}＝{_數字(v)}'])
    vs = []
    for u in 問單:
        if u not in n or (u in 個 and len(問單) == 1):
            return None
        v = n[u]
        if v.denominator != 1:
            組 = u in {g for g, _, _ in 率}
            if 組 and re.search('\\b(?:about|approximately|around|roughly|estimate)\\b', p[1].lower()):
                v = Fraction(math.floor(v + Fraction(1, 2)))
                步.append('（about／approximately：組數取最接近的整數）')
            elif 組 and re.search('\\b(?:need|needs|needed|required|necessary)\\b', Q):
                v = Fraction(math.ceil(v))
                步.append('（不整除：需要的組數進位）')
            elif 組 and re.search('\\b(?:can|could|fill|full|make|made)\\b', Q):
                v = Fraction(math.floor(v))
                步.append('（不整除：做得成的組數捨去）')
            else:
                return None
        vs.append(v)
    v = sum(vs)
    if v <= 0:
        return None
    for u in 個:
        if u not in {g for g, _, _ in 率} | 頂 and u not in 問單:
            if _十六開() and u == (人們[0] if 人們 else None) and ('seat' in n) and any((x == 'seat' for _, x, _ in 率)):
                continue
            if _十六開() and (not _十六別物(t, 問, u)):
                return None
            未用.append(f'【未用：干擾】{_數字(個[u])} {u}')
    return _ok(v, 步 + 未用 + [f"所求：{'＋'.join(問單)}＝{_數字(v)}"])

def _十六開():
    return os.environ.get('使用者規則十六') != '0'

def _十六別物(t, 問, u):
    形 = f'\\b{re.escape(u)}(?:s|es)?\\b' if not u.endswith('y') else f'\\b(?:{re.escape(u)}s?|{re.escape(u[:-1])}ies)\\b'
    if u == 'person':
        形 = '\\b(?:person|persons|people)\\b'
    elif u == 'child':
        形 = '\\b(?:child|children)\\b'
    return len(re.findall(形, t.lower())) == 1 and (not re.search(形, 問.lower()))
_七陳 = {'組量帳': 組量帳}
_子族.update(_七陳)
_新子觸發.update({'組量帳': {' each ', ' every ', ' per '}})
合族['陳述七族'] = tuple(_七陳)
族們四 = 族們四 + [('陳述七族', _合族解('陳述七族'), '陳述七族')]

def _八開():
    return _七開() and os.environ.get('使用者規則八') != '0'

def _九開():
    return _八開() and os.environ.get('使用者規則九') != '0'

def _十開():
    return _九開() and os.environ.get('使用者規則十') != '0'

def _八點名合(點, 物們):
    try:
        from 常識 import 集合 as J
    except Exception:
        return True
    x = _單(點.split()[-1])
    物們 = [_單(str(w).split()[-1]) for w in 物們 if w]
    if not 物們 or x in 物們 or x in ('item', 'thing', 'purchase', 'stuff', 'everything', 'grocery', 'groceries', 'supply', 'food', 'gift', 'present'):
        return True
    鏈 = J.上位鏈(x) or []
    名 = {a for a, _ in 鏈}
    if not 鏈 or 名 & {'event', 'social event', 'happening', 'act', 'activity', 'time period', 'abstraction', 'organization', 'meal'}:
        return True

    def 下(w):
        try:
            if J.屬於(w, x).get('值') == 1:
                return True
        except Exception:
            pass
        return x in {a for a, _ in J.上位鏈(w) or []}
    if all((下(w) for w in 物們)):
        return True
    近 = {a for a, _ in 鏈[:3]} - {'artifact', 'whole', 'object', 'physical entity', 'entity', 'instrumentality', 'matter', 'substance', 'abstraction'}
    兄弟 = any((近 & {a for a, _ in (J.上位鏈(w) or [])[:4]} for w in 物們))
    return not 兄弟
_八M = '\\$(\\d[\\d,]*(?:\\.\\d+)?)'
_八定 = {'a', 'an', 'the', 'some', 'many', 'his', 'her', 'new', 'several', 'one', 'few', 'more'}
_八尾 = '(?=$|[,;]|\\s+§|\\s+$| (?:and|to|at|from|in|on|for|with|after|before|but|so|which|that|as|of|because|then|while|each|there|he)\\b)'
_八NP = '((?:\\d+ )?(?:[a-z\\-]+ ){0,5}?[a-z][a-z\\-]*)'
_八同價 = '(?:,? each (?:one|[a-z]+) costing (?:him |her )?the same(?: amount of money| amount| price)?)'

def _八物(np):
    w = [x for x in (np or '').split() if x]
    n = None
    while w and (w[0] in _八定 or re.fullmatch('\\d+', w[0])):
        if re.fullmatch('\\d+', w[0]):
            n = Fraction(w[0])
        w = w[1:]
    if not w:
        return (None, n)
    return (_單(w[-1]), n)

def _八正(q):
    t = _正(q)
    t = re.sub('\\$ (?=\\d)', '$', t)
    t = re.sub('\\$?(\\d[\\d,]*(?:\\.\\d+)?) dollars?\\b', '$\\1', t)
    t = re.sub('\\$?(\\d[\\d,]*(?:\\.\\d+)?) more dollars?\\b', '$\\1 more', t)
    t = re.sub('(\\d)\\.00\\b', '\\1', t)
    if '$' not in t and re.search('\\bwon (?:\\d+|some) (?:more )?tickets\\b', t) and (not re.search('\\b(?:bought|buys|buy) \\d+ tickets\\b', t)):
        t = re.sub('\\b(\\d+) (more )?tickets?\\b', '$\\1 \\2', t)
        t = re.sub('\\bused (\\d+)\\b', 'spent $\\1', t)
        t = re.sub('\\band (\\d+) more to buy\\b', 'and $\\1 to buy', t)
        t = re.sub('\\bhow many tickets\\b', 'how much money', t, flags=re.I)
        t = re.sub('\\bhow many (would|does|did|will) (he|she) (have|still have)\\b', 'how much money \\1 \\2 \\3', t, flags=re.I)
        t = re.sub('\\bhow many more tickets did (\\w+) use\\b', 'how much more money did \\1 spend', t, flags=re.I)
        t = re.sub('\\bhow much more money did (\\w+) use\\b', 'how much more money did \\1 spend', t, flags=re.I)
        t = re.sub('\\s+', ' ', t).replace(' ,', ',').replace(' .', '.')
    return t
_六二旁人主 = '(?:^|, |; |\\band )(?:His|Her|Their|My|Our|his|her|their|my|our|A|An|a|an) (?:[a-z]+ )?(?:brother|sister|friend|mother|father|mom|dad|mum|son|daughter|cousin|aunt|uncle|neighbou?r|wife|husband|grandma|grandpa|grandmother|grandfather|classmate|roommate|partner|boss|coworker|parents|kid|child)s? (?:spent|spends|paid|pays|bought|buys|lost|loses|used|uses|gave|gives|donated|took|takes|ate|eats)\\b'

def 錢帳(q):
    if not _八開():
        return None
    t = _八正(q)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?') or any(('?' in x for x in 句[:-1])):
        return None
    問 = 句[-1]
    m = re.match('(?:If|When|After) ([^?]*?), ((?:how|what)\\b.*\\?)$', 問, re.I)
    陳 = 句[:-1]
    if m:
        陳 = 陳 + [m.group(1) + '.']
        問 = m.group(2)
    elif re.match('(?:If|When) ', 問) or '$' in 問 or re.search('\\d', 問):
        return None
    主 = set()
    for s in 陳:
        for x in re.finditer('(?:^|, |\\. |and |then |If |When |After |Before |After [a-z ]+, )((?:Mrs?|Ms|Dr) [A-Z][a-z]+|[A-Z][a-z]+)(?= (?:has|had|have|bought|buys|spent|spends|paid|saved|went|gets|got|received|was|is|wants|earned|found|visited|collected|withdrew|made))', s):
            if x.group(1) not in _六名外 and x.group(1) not in _七時名:
                主.add(x.group(1))
    if not 主:
        主 = {x for s in 陳 for x in re.findall("\\b([A-Z][a-z]+)'s (?:wallet|purse|pocket|piggy bank|bank account|savings account)", s)}
    if not 主:
        專 = {x for x in re.findall('\\b[A-Z][a-z]+\\b', ' '.join(陳) + ' ' + 問) if x not in _六名外 and x not in _七時名}
        if len(專) == 1 and re.search(f'\\b{next(iter(專))} (?:had |has )?(?:won|bought|spent|paid|has|had|saved|earned)\\b', ' '.join(陳)):
            主 = 專
    if len(主) > 1 or re.search('\\b(?:they|we|together)\\b', ' '.join(陳) + ' ' + 問, re.I):
        return None
    if '--不要讀解_六二旁人拿' not in sys.argv and os.environ.get('英文讀解_六二旁人拿', '1') != '0' and any(((k := re.search(_六二旁人主, s)) and (not re.search('(?i)\\b(?:him|her|them)\\b|\\bfor (?:his|her|their) \\w+', s[k.end():])) for s in 陳)):
        return None
    名 = next(iter(主)) if 主 else None

    def 低(s):
        s = s.lower()
        if 名:
            s = re.sub(f"\\b{re.escape(名.lower())}'s\\b", 'his', s)
            s = re.sub(f'\\b{re.escape(名.lower())}\\b', 'he', s)
        s = re.sub('\\bshe\\b', 'he', s)
        s = re.sub('\\bher(?= \\$)', 'him', s)
        s = re.sub('\\bher\\b', 'his', s)
        s = re.sub('\\bwith her\\b', 'with him', s)
        s = re.sub('\\bherself\\b', 'himself', s)
        return s
    起 = 末 = None
    得 = []
    得處 = []
    失 = []
    序事 = []
    位 = [0, 0]
    for 句序, s0 in enumerate(陳):
        s = 低(s0).rstrip('.')

        def 吃(rx, f):
            nonlocal s
            while True:
                k = re.search(rx, s)
                if not k:
                    return
                位[:] = [句序, k.start()]
                if f(k) is False:
                    raise ValueError
                s = s[:k.start()] + ' ' + '§' * max(1, k.end() - k.start() - 2) + ' ' + s[k.end():]
        try:
            後句 = bool(re.search('\\b(?:now|then|after|left)\\b', s))

            def f末(k):
                nonlocal 末
                if 末 is not None:
                    return False
                末 = _值(k.group(1))
            吃(f'\\bhe (?:has|had|have|was left with|is left with) {_八M}(?: left| remaining| left over)?(?: with him)?(?: now| then)?(?= |$|,)' if 後句 else '(?!)', f末)
            吃(f'\\bhe (?:has|had) {_八M} left\\b', f末)
            吃(f'\\bthere (?:were|was|are|is) (?:only |still )?{_八M} left(?: in his (?:wallet|purse|pocket|account|bank account|piggy bank))?', f末)

            def f起(k):
                nonlocal 起
                if 起 is not None:
                    return False
                起 = _值(k.group(1))
            吃(f'\\bhe (?:has|had) {_八M}(?: at the start| initially| at first| in the beginning| to spend| for his budget)?(?= |$|,)', f起)
            吃(f'\\b(?:with|having) {_八M}(?: for his budget| to spend)?', f起)
            吃(f'\\bthere (?:were|was|are|is) {_八M} in his (?:wallet|purse|pocket|account|bank account|piggy bank)(?: initially| at first| at the start)?', f起)
            吃(f'\\bhe (?:gets|got|was given) {_八M} to spend(?: at [a-z ]+)?', f起)
            吃(f'\\b(?:using|from) (?:the )?(?:initial )?{_八M}(?: (?:left|that [a-z ]+))?(?: (?:from |after )?buying (?:the )?[a-z]+)?', f起)

            def f得(k):
                for g in k.groups():
                    if g and re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?', g):
                        得.append(_值(g))
                        序事.append((位[0], 位[1], '得', _值(g)))

            def f得處(k):
                v = _值(k.group(1))
                得.append(v)
                得處.append((_單(k.group(2)), v))
                序事.append((位[0], 位[1], '得', v))
            吃(f'\\bhe (?:collected|withdrew|took out|got|received) {_八M}(?: more)? from (?:an? |the )?([a-z]+)', f得處)
            吃(f'(?<!\\bhe )\\b(?:gave|give|gives|have|has given|had given) him {_八M}', f得)
            吃(f'\\bhe (?:had )?(?:received|saved|earned|found|won|made) {_八M}(?:(?: (?:in|on|from) [a-z ]+?)?,? and {_八M}{_八尾})?', f得)
            吃(f'\\b(?:received|saved|won) {_八M}(?: more)?', f得)
            吃(f'\\b(?:has been saving|is saving|saves|wants|wanted|needs|needed|plans|planned|hopes|hoped|would like)(?: [a-z ]+?)? to buy {_八NP}{_八尾}', lambda k: None)

            def f失(物, 總=None, 單=None):
                x, n = _八物(物)
                for e in 失:
                    if e[1] is None and e[0] == x and (x is not None) and (總 is not None):
                        e[1], e[2], e[3] = (總, n if n is not None else e[2], 單)
                        return
                e = [x, 總, n, 單]
                失.append(e)
                序事.append((位[0], 位[1], '失', e))
            吃(f'\\bfor a total of {_八M},? he (?:bought|purchased) {_八NP}{_八同價}?{_八尾}', lambda k: f失(k.group(2), _值(k.group(1))))
            吃(f'\\b(?:bought|purchased|buys) {_八NP} for {_八M},? each one costing {_八M}', lambda k: f失(k.group(1), _值(k.group(2)), _值(k.group(3))))
            吃(f'\\b(?:bought|purchased|buys) {_八NP} for {_八M}{_八同價}', lambda k: f失(k.group(1), _值(k.group(2))))

            def f買(k):
                x, n = _八物(k.group(1))
                v = _值(k.group(2))
                if k.group(3):
                    if n is None:
                        return False
                    if not k.group(3).strip().startswith('each') and _八物(k.group(3).split()[-1])[0] != x:
                        return False
                    f失(k.group(1), v * n, v)
                else:
                    f失(k.group(1), v)
                if k.group(4):
                    f失(k.group(4), _值(k.group(5)))
            吃(f"\\b(?:bought|purchased|buys|paid for) {_八NP} for {_八M}( each(?! one){('' if os.environ.get('規則搶救一') == '0' else '| (?:a|an|per) [a-z]+' + chr(92) + 'b')})?(?:,? and {_八NP} for {_八M})?", f買)
            吃(f'\\b(?:spent|spends|spend|paid|paying) {_八M}(?: more)? (?:to buy|on|for|at|buying) {_八NP}{_八同價}?(?:,? and {_八M} (?:to buy|on|for|at|buying) {_八NP})?{_八尾}', lambda k: (f失(k.group(2), _值(k.group(1))), f失(k.group(4), _值(k.group(3))) if k.group(3) else None) and None)
            吃(f'\\b(?:spent|spends|spend|paid) {_八M}(?: more)?(?= |$|,)', lambda k: f失(None, _值(k.group(1))))
            吃(f'\\bthe {_八NP} (?:costs|cost) {_八M}', lambda k: f失(k.group(1), _值(k.group(2))))
            if os.environ.get('殘句量詞拒', '1') != '0':

                def f分(k):
                    f = {'half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'two thirds': Fraction(2, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'three quarters': Fraction(3, 4), 'a fifth': Fraction(1, 5), 'one fifth': Fraction(1, 5)}[k.group(1)]
                    if re.search('\\b(?:remaining|leftover|rest|left)\\b', k.group(0)) and (not 序事):
                        return False
                    序事.append((位[0], 位[1], '分', f))
                吃('\\bhe (?:gives|gave|donates|donated|spends|spent|loses|lost|uses|used|hands|handed) (half|one half|a third|one third|two thirds|a quarter|one quarter|a fourth|one fourth|three quarters|a fifth|one fifth) of (?:his|the) (?:remaining |leftover )?(?:money|cash|rest|amount|savings)(?: (?:he has |he had )?left)?(?: (?:to|on|for) (?!§)[a-z ]+)?$', f分)

            def f未(k):
                for g in (k.group(1), k.group(2)):
                    if g and (not any((e[1] is None and e[0] == _八物(g)[0] for e in 失))):
                        f失(g)
            吃('\\b(?:bought|buy|buying|purchased|to buy) (?!§)' + _八NP + f'(?: and {_八NP})?' + _八尾, f未)
            吃(f'\\bafter he (?:visited|went to) {_八NP}(?: and {_八NP})?{_八尾}', lambda k: (f失(k.group(1)), f失(k.group(2)) if k.group(2) else None) and None)
            吃('\\bafter (?:going )?shopping\\b', lambda k: f失(None))
        except ValueError:
            return None
        if re.search('\\d', s):
            return None
        if os.environ.get('殘句量詞拒', '1') != '0' and re.search('\\b(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|tenths?|twice|double|doubled|triple|tripled|thrice|percent)\\b|%|\\b(?:remaining|rest of (?:his|the) money|what (?:was|is) left)\\b', s):
            return None
    if not 失 and (not 得):
        return None
    if re.search('\\b(?:some|a little|a lot of|enough) money\\b', ' '.join(陳).lower()):
        return None
    Q = 低(問)
    未知 = [e for e in 失 if e[1] is None]
    步 = []
    if 起 is not None:
        步.append(f'短句：起點 ${_數字(起)}')
    for g in 得:
        步.append(f'短句：收入 +${_數字(g)}')
    for e in 失:
        步.append(f"短句：花費 {e[0] or '（沒說買什麼）'} " + (f'${_數字(e[1])}' if e[1] is not None else '？') + (f'（每個 ${_數字(e[3])}）' if e[3] else '') + (f'（{_數字(e[2])} 個）' if e[2] else ''))
    if 末 is not None:
        步.append(f'短句：末量 ${_數字(末)}')
    G = sum(得, Fraction(0))
    起預 = 起 if 起 is not None else Fraction(0) if 得 else None

    def 已知花():
        return sum((e[1] for e in 失 if e[1] is not None), Fraction(0))

    def 找(np):
        x, _ = _八物(np)
        hit = [e for e in 失 if e[0] == x]
        return hit[0] if len(hit) == 1 else None

    def 矛盾():
        if 起 is not None and 已知花() > 起 + G:
            步.append(f'【矛盾】起始錢 ${_數字(起)} 不夠付已知花費 ${_數字(已知花())}（題目數字矛盾；問的量用不到起始錢）')
            步.append(f'【未用：干擾】${_數字(起)}（起始錢）')
        elif 起 is not None:
            步.append(f'【未用：干擾】${_數字(起)}（起始錢）')
        if 末 is not None:
            步.append(f'【未用：干擾】${_數字(末)}（末量）')
    if re.fullmatch('how much (?:money )?(?:is|was|will be) left(?: with him)?\\?|how much (?:money )?(?:does|did|will|would) he have (?:left|now|then|left with him)\\?|what amount of money did he have then\\?|how much money (?:does|did) he have left\\?|how much (?:money )?(?:does|did) he have left with him\\?|how much (?:money )?(?:did|does|will|would) he end up with\\?|how much money (?:would|will|does|did) he (?:still )?have\\?', Q):
        if 末 is not None or 未知:
            return None
        if 起 is None:
            if not 得:
                return None
            步.append('【預設】起點沒說 → 0（使用者：沒提到的起始量預設為 0）')
        餘 = 起 or Fraction(0)
        剩值 = 餘 + G - 已知花()
        走 = 餘
        分步 = []
        for _, _, 類, x in sorted(序事, key=lambda z: (z[0], z[1])):
            if 類 == '分':
                分步.append(f'短句：再拿出當下 {_數字(走)} 的 {x} → {_數字(走 * (1 - x))}')
                走 = 走 * (1 - x)
                continue
            走 = 走 + x if 類 == '得' else 走 - x[1]
            if 走 < 0:
                return None
        if 分步:
            return _ok(走, 步 + 分步 + [f'所求：剩＝{_數字(走)}']) if 走 >= 0 else None
        if 剩值 < 0:
            return None
        return _ok(剩值, 步 + [f'所求：剩＝{_數字(餘)}＋{_數字(G)}−{_數字(已知花())}＝{_數字(剩值)}'])
    if any((z[2] == '分' for z in 序事)):
        return None
    if re.fullmatch("how much (?:money )?did he (?:have|start with)(?: initially| at first| at the start| in the beginning| before(?: [a-z ']+)?)\\?", Q):
        if 起 is not None or 末 is None or 未知:
            return None
        v = 末 - G + 已知花()
        if v < 0:
            return None
        return _ok(v, 步 + [f'所求：起點＝末量 {_數字(末)}−收入 {_數字(G)}＋花費 {_數字(已知花())}＝{_數字(v)}'])
    k = re.fullmatch('how much (?:money )?did (?:the |a |an |his |each |one )?([a-z][a-z \\-]*?) cost(?: him)?\\?|what (?:is|was) the (?:cost|price) of (?:each |the |one )?([a-z][a-z \\-]*?)\\?', Q)
    if k:
        np = k.group(1) or k.group(2)
        e = 找(np)
        if e is None:
            return None
        每 = bool(re.search('\\b(?:each|one|per)\\b', Q))
        if e[1] is not None:
            if 每 or (e[2] is not None and e[2] != 1):
                if not 每 or not e[2]:
                    return None
                v = e[1] / e[2]
                矛盾()
                return _ok(v, 步 + [f'所求：每個＝{_數字(e[1])}÷{_數字(e[2])}＝{_數字(v)}'])
            矛盾()
            return _ok(e[1], 步 + [f'所求：{e[0]} ${_數字(e[1])}'])
        if len(未知) != 1 or 起預 is None or 末 is None:
            return None
        v = 起預 + G - 已知花() - 末
        if v <= 0:
            return None
        return _ok(v, 步 + [f'所求：{e[0]}＝起點 {_數字(起預)}＋收入 {_數字(G)}−其他花費 {_數字(已知花())}−末量 {_數字(末)}＝{_數字(v)}'])
    k = re.fullmatch('how much (?:money )?did he (?:actually )?spend(?: in all| in total| total| altogether)?\\?|how much (?:money )?did he spend (?:to buy|on) ([a-z \\-]+?) and ([a-z \\-]+?)\\?', Q)
    if k:
        if k.group(1):
            a, b = (找(k.group(1)), 找(k.group(2)))
            if a is None or b is None or a is b or (a[1] is None) or (b[1] is None):
                return None
            v = a[1] + b[1]
            if len(失) != 2:
                return None
            矛盾()
            return _ok(v, 步 + [f'所求：{a[0]}＋{b[0]}＝{_數字(v)}'])
        if not 未知:
            v = 已知花()
            if len(失) < 2:
                return None
            if 起 is not None and 末 is not None and (起 + G - v != 末):
                return None
            if 起 is None or 末 is None:
                矛盾()
            return _ok(v, 步 + [f'所求：花費和＝{_數字(v)}'])
        if len(未知) != 1 or 起預 is None or 末 is None:
            return None
        v = 起預 + G - 末
        if v <= 0 or v < 已知花():
            return None
        return _ok(v, 步 + [f'所求：花費＝起點 {_數字(起預)}＋收入 {_數字(G)}−末量 {_數字(末)}＝{_數字(v)}'])

    def 品值(e):
        if e[1] is not None:
            return e[1]
        if len(未知) != 1 or 起預 is None or 末 is None:
            return None
        v = 起預 + G - 已知花() - 末
        if v <= 0:
            return None
        步.append(f'短句：{e[0]}＝起點 {_數字(起預)}＋收入 {_數字(G)}−其他花費 {_數字(已知花())}−末量 {_數字(末)}＝{_數字(v)}')
        return v
    k = re.fullmatch('how much (?:money )?did he spend (?:at|on|to buy) (?:the |a |an )?([a-z][a-z \\-]*?)\\?', Q)
    if k and (not re.search(' (?:and|than|or) ', k.group(1))):
        e = 找(k.group(1))
        v = None if e is None else 品值(e)
        if v is None:
            return None
        if e[1] is not None:
            矛盾()
        return _ok(v, 步 + [f'所求：{e[0]} ${_數字(v)}'])
    k = re.fullmatch('how much (?:more )?(?:money )?did he (spend|collect|get|withdraw) (?:to buy |on |at )?(?:the |a |an )?([a-z \\-]+?) than (?:he )?(?:did |(?:spent|collected|got|withdrew) )?(?:to buy |on |at )?(?:the |a |an )?([a-z \\-]+?)\\?', Q)
    if k:

        def 值(np, 收):
            if 收:
                h = [v for x, v in 得處 if x == _八物(np)[0]]
                return h[0] if len(h) == 1 else None
            e = 找(np)
            return None if e is None else 品值(e)
        收a = k.group(1) != 'spend'
        收b = bool(re.search('than (?:he )?(?:collected|got|withdrew)\\b', Q))
        a, b = (值(k.group(2), 收a), 值(k.group(3), 收b))
        if a is None or b is None or (收a == 收b and _八物(k.group(2))[0] == _八物(k.group(3))[0]):
            return None
        v = a - b
        if v <= 0:
            return None
        if not 未知:
            矛盾()
        return _ok(v, 步 + [f'所求：{k.group(2)} {_數字(a)}−{k.group(3)} {_數字(b)}＝{_數字(v)}'])
    k = re.fullmatch('how many ([a-z \\-]+?) did he buy\\?', Q)
    if k:
        e = 找(k.group(1))
        if e is None or e[1] is None or (not e[3]):
            return None
        v = e[1] / e[3]
        if v.denominator != 1 or v <= 0:
            return None
        矛盾()
        return _ok(v, 步 + [f'所求：個數＝總價 {_數字(e[1])}÷單價 {_數字(e[3])}＝{_數字(v)}'])
    return None
_八序 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'last': 99, 'next': 2}
_八序RX = '\\b(first|second|third|fourth|fifth|sixth|last|next)\\b'

def _八動(c):
    for w in c.split():
        if w in ('is', 'was', 'are', 'were', 'had', 'has', 'have'):
            return 'be'
        if re.fullmatch('[a-z]+ed', w) and w not in ('needed', 'required'):
            return w
        if w in ('sold', 'read', 'rode', 'made', 'won', 'lost', 'ran', 'spent', 'ate', 'drove', 'swam', 'wrote', 'got', 'built', 'put', 'puts', 'found', 'bought', 'caught', 'took', 'gave'):
            return w
    return None
_四七不規則 = {'sold': 'sell', 'read': 'read', 'rode': 'ride', 'made': 'make', 'won': 'win', 'lost': 'lose', 'ran': 'run', 'spent': 'spend', 'ate': 'eat', 'drove': 'drive', 'swam': 'swim', 'wrote': 'write', 'got': 'get', 'built': 'build', 'put': 'put', 'found': 'find', 'bought': 'buy', 'caught': 'catch', 'took': 'take', 'gave': 'give', 'drank': 'drink', 'threw': 'throw', 'flew': 'fly', 'grew': 'grow', 'saw': 'see', 'picked': 'pick', 'had': 'have', 'did': 'do', 'kept': 'keep', 'brought': 'bring', 'sang': 'sing', 'dug': 'dig', 'hit': 'hit', 'led': 'lead'}
_四七同義 = ({'serve', 'pour', 'give', 'hand', 'dish'}, {'score', 'get', 'earn', 'make', 'gain'}, {'collect', 'gather', 'pick'}, {'travel', 'drive', 'ride', 'go', 'walk', 'run', 'cover'}, {'sell'}, {'read'}, {'put', 'save', 'store', 'place', 'keep'})
_四七泛動 = {'have', 'do', 'need', 'total', 'be', 'use', 'make'}
_四七非人 = {'In', 'On', 'During', 'The', 'A', 'An', 'If', 'When', 'She', 'He', 'They', 'Her', 'His', 'It', 'There', 'At', 'After', 'Before', 'Then', 'This', 'That', 'Each', 'Every', 'Last', 'First', 'Next', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'How', 'What', 'For', 'From', 'To', 'With', 'Of', 'And', 'But', 'So', 'Mr', 'Mrs', 'Ms', 'Dr', 'One', 'Some', 'All', 'Over', 'Across', 'By', 'Over'}

def _四七原形(w):
    w = w.lower()
    if w in _四七不規則:
        return {_四七不規則[w]}
    out = {w}
    for a, b in (('ied', 'y'), ('ies', 'y'), ('ed', ''), ('d', ''), ('es', ''), ('s', '')):
        if w.endswith(a) and len(w) > len(a) + 2:
            r = w[:-len(a)] + b
            out.add(r)
            if a == 'ed' and len(r) > 2 and (r[-1] == r[-2]):
                out.add(r[:-1])
    return out

def _四七序綁(q):
    t = _正(q)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    問 = 句[-1]
    陳 = ' '.join(句[:-1])
    mi = re.match('(?:[Ii]f|[Ww]hen) ([^?]*?), ((?:[Hh]ow|[Ww]hat)\\b.*\\?)$', 問)
    if mi:
        陳 += ' ' + mi.group(1)
        問 = mi.group(2)
    名們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 陳) if w not in _四七非人}
    陳詞 = {_單(w) for w in re.findall('[a-z]+', 陳.lower())}
    m = re.search('\\b[Hh]ow (?:many|much) ((?:[a-z]+ ){0,4}?)(?:did|does|do|will|would|can|could|has|have|had|was|were|is|are)\\b ?(.*)$', 問)
    if not m:
        return True
    for w in m.group(1).split():
        if w in ('of', 'the', 'a', 'an', 'in', 'total', 'all', 'money', 'time', 'times') or w in _八虛:
            continue
        if _單(w) not in 陳詞:
            return False
    後 = m.group(2).split()
    if 後 and re.fullmatch('[A-Z][a-z]+', 後[0]) and (後[0] not in _四七非人):
        if 名們 != {後[0]}:
            return False
        後 = 後[1:]
    elif 後 and 後[0].lower() in ('he', 'she', 'they', 'it'):
        if len(名們) > 1:
            return False
        後 = 後[1:]
    elif 後 and 後[0].lower() in ('the', 'his', 'her', 'their'):
        後 = 後[2:] if len(後) > 1 else []
    if len(名們) > 1:
        return False
    if not 後:
        return True
    qv = 後[0].lower().rstrip('?')
    if qv in _四七泛動 or qv in ('in', 'on', 'during', 'altogether', 'total', 'together', 'combined', 'for', 'over', 'across', 'to', 'left'):
        return True
    陳動 = set().union(*(_四七原形(w) for w in re.findall('[a-z]+', 陳.lower())))
    if qv in 陳動:
        return True
    return any((qv in g and 陳動 & g for g in _四七同義))

def 序部分(q):
    r = _序部分本(q)
    if r is not None and _四七開() and (not _四七序綁(q)):
        _除錯('序部分 人物動詞綁不上', q[:80])
        return None
    return r

def _序部分本(q):
    if not _八開():
        return None
    t = _正(q)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    問 = 句[-1].lower()
    m = re.match('(?:if|when) ([^?]*?), ((?:how|what)\\b.*\\?)$', 問)
    陳 = [x.lower().rstrip('.!') for x in 句[:-1]]
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    if any(('?' in x for x in 陳)):
        return None
    子 = []
    for s in 陳:
        s = re.sub('(\\d),(\\d{3})', '\\1\\2', s)
        for c in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+|\\s+(?=the (?:first|second|third|fourth|fifth|last) [a-z]+ (?:is|was|had|has)\\b)|\\s+(?=(?:on|in|during) the (?:first|second|third|fourth|fifth|last|next) [a-z]+\\b)', s):
            if c.strip():
                子.append(c.strip())
    併 = []
    for c in 子:
        有數, 有序 = (bool(re.search('\\d', c)), bool(re.search(_八序RX, c)))
        if 併 and 有序 and (not 有數) and re.search('\\d', 併[-1]) and (not re.search(_八序RX, 併[-1])):
            併[-1] = 併[-1] + ' ' + c
        else:
            併.append(c)
    子 = 併
    部 = {}
    動 = set()
    序名 = set()
    K候 = []
    T = K = None
    T單 = K單 = None
    for c in 子:
        ns = re.findall('\\d+(?:\\.\\d+)?', c)
        os_ = re.findall(_八序RX, c)
        if ns and (re.search('\\b(?:more|less|fewer|than|times|twice|half)\\b', c) or re.search(_八序RX + ' name\\b', c)):
            return None
        if len(ns) > 1 and (not re.search('\\bhas \\d+ [a-z]+ across \\d+ [a-z]+', c)):
            return None
        if not ns:
            continue
        if os_:
            if len(set(os_)) != 1:
                return None
            o = _八序[os_[0]]
            if o in 部:
                return None
            n = Fraction(ns[0])
            k = re.search('\\d+(?:\\.\\d+)? (?:of an? )?([a-z]+)', c)
            部[o] = (n, _單(k.group(1)) if k else None)
            k = re.search(_八序RX + ' ([a-z]+)', c)
            if k:
                序名.add(_單(k.group(2)))
            v = _八動(c)
            if v and v != 'be':
                動.add(v)
            continue
        k = re.search('\\bhas (\\d+) ([a-z]+)(?: across (\\d+) ([a-z]+))?$', c)
        if k:
            K, K單 = (Fraction(k.group(1)), _單(k.group(2)))
            if k.group(3):
                T, T單 = (Fraction(k.group(3)), _單(k.group(4)))
            continue
        k = re.search('\\ba total of (\\d+(?:\\.\\d+)?) ([a-z]+)', c) or re.search('\\b(\\d+(?:\\.\\d+)?) ([a-z]+) (?:total|in total|altogether)$', c) or re.search('\\b(?:needs?|requires?) (\\d+(?:\\.\\d+)?) ([a-z]+)', c) or re.fullmatch('there (?:are|were) (\\d+(?:\\.\\d+)?) ([a-z]+) in [a-z ]+', c)
        if k and T is None:
            T, T單 = (Fraction(k.group(1)), _單(k.group(2)))
            continue
        k = re.search('\\b(?:built|building|has|had|have) (?:a |his |her |their )?(\\d+)[ -](?:story|day|part|chapter|round)\\b', c)
        if k and K is None:
            K = Fraction(k.group(1))
            continue
        k = re.search('\\b(\\d+) ([a-z]+)$', c)
        if k:
            K候.append((Fraction(k.group(1)), _單(k.group(2))))
            continue
        return None
    for n, w in K候:
        if w not in 序名 or K is not None:
            return None
        K = n
    if K單 and 序名 and (K單 not in 序名):
        return None
    if 99 in 部 and len(部) > 1:
        if K is None:
            return None
        部[int(K)] = 部.pop(99)
    if not 部 or len(動) > 1 or (動 & {'lost', 'spent', 'gave', 'ate'} and len(部) > 1 and (not 動 <= {'lost'})):
        return None
    單們 = {u for _, u in 部.values() if u}
    if len(單們) > 1:
        return None
    U = next(iter(單們)) if 單們 else None
    if T is not None and U and T單 and (T單 != U):
        return None
    步 = [f"短句：第{(o if o != 99 else '最後')}部分 {_數字(n)}{(' ' + u if u else '')}" for o, (n, u) in sorted(部.items())]
    if T is not None:
        步.append(f"短句：整體 {_數字(T)} {T單 or ''}")
    if K is not None:
        步.append(f'短句：共 {_數字(K)} 部分')
    qo = re.findall(_八序RX, 問)
    k = re.search(f"how many more [a-z ]*?\\bthe ({'|'.join(_八序)}) [a-z]+ [a-z ]*?than (?:the |on the |in the )?({'|'.join(_八序)})\\b", 問) or re.search(f"how many more [a-z ]*? (?:on|in|during) the ({'|'.join(_八序)}) [a-z]+ than (?:on |in |during )?the ({'|'.join(_八序)})\\b", 問)
    差 = re.search(f"difference between [a-z ]*?\\bthe ({'|'.join(_八序)}) [a-z]+ and (?:the )?({'|'.join(_八序)})\\b", 問)
    if k or 差:
        k = k or 差
        a, b = (部.get(_八序[k.group(1)]), 部.get(_八序[k.group(2)]))
        if a is None or b is None or a is b:
            return None
        v = a[0] - b[0] if not 差 else abs(a[0] - b[0])
        if v <= 0:
            return None
        return _ok(v, 步 + [f'所求：{k.group(1)} {_數字(a[0])}−{k.group(2)} {_數字(b[0])}＝{_數字(v)}'])
    問 = re.sub('^(?:altogether|in total|in all), ', '', 問) + (' altogether' if re.match('(?:altogether|in total|in all), ', 問) else '')
    if not re.match('how (?:many|much)\\b', 問) or re.search('\\b(?:more|less|fewer|left|remain|remaining)\\b', 問):
        return None
    if re.search('\\b(?:altogether|in total|total|totaled|in all|together|combined)\\b|\\bon the \\d+ [a-z]+\\b|\\bin the \\d+ [a-z]+\\b', 問) and (not qo):
        k = re.search('\\b(?:on |in )?the (\\d+) [a-z]+', 問)
        if k:
            K = Fraction(k.group(1)) if K is None or K == Fraction(k.group(1)) else None
            if K is None:
                return None
        if T is not None or len(部) < 2:
            return None
        if K is not None and K != len(部):
            return None
        if K is None and sorted(部) != list(range(1, len(部) + 1)):
            return None
        v = sum((n for n, _ in 部.values()))
        return _ok(v, 步 + [f"所求：合計＝{'＋'.join((_數字(n) for n, _ in 部.values()))}＝{_數字(v)}"])
    if len(set(qo)) == 1:
        o = _八序[qo[0]]
        if o == 99 and K is not None:
            o = int(K)
        if o in 部:
            return _ok(部[o][0], 步 + [f'所求：第{o}部分＝{_數字(部[o][0])}（題目直接給）'])
        if T is None:
            return None
        總數 = K if K is not None else max(max(部), o) if max(部) < 99 else None
        if 總數 is None or len(部) + 1 != 總數 or o > 總數:
            return None
        v = T - sum((n for n, _ in 部.values()))
        if v <= 0:
            return None
        return _ok(v, 步 + [f'所求：第{o}部分＝整體 {_數字(T)}−其他 {_數字(sum((n for n, _ in 部.values())))}＝{_數字(v)}'])
    return None
_八虛 = {'to', 'the', 'a', 'an', 'of', 'in', 'at', 'on', 'for', 'from', 'their', 'his', 'her', 'its', 'and', 'that', 'those', 'who', 'which', 'is', 'are', 'was', 'were', 'be', 'been', 'did', 'do', 'does', 'there', 'than', 'compared', 'more', 'how', 'many', 'about', 'spent', 'spend'}
_八組動 = '(?:[a-z]+ed|go|goes|went|stay|stays|like|likes|prefer|prefers|want|wants|chose|choose|ate|eat|eats|sold|took|take|takes|ran|run|came|come|got|get|read|wore|wear|drank|drink|has|have|had|are|were)'

def _八詞(vp):
    return {_單(w) for w in re.findall('[a-z]+', vp) if w not in _八虛}

def 分組帳(q):
    if not _八開():
        return None
    t = re.sub('(\\d),(\\d{3})', '\\1\\2', _正(q))
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    問 = 句[-1].lower()
    陳 = [x.lower().rstrip('.!') for x in 句[:-1]]
    m = re.match('(?:if|when) ([^?]*?), ((?:about )?how\\b.*\\?)$', 問)
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    組 = []
    關 = []
    T = None
    名 = None
    for s in 陳:
        if not re.search('\\d|\\bothers\\b|\\bthe rest\\b', s):
            continue
        s = re.sub('^(?:because of [a-z ]+?|during [a-z ]+?|in [a-z ]+?),? (?=[a-z]+ asked|\\d)', '', s)
        k = re.search('\\basked (\\d+) ([a-z]+) to\\b', s)
        if k:
            T, 名 = (Fraction(k.group(1)), _單(k.group(2)))
            continue
        k = re.fullmatch('the total number of ([a-z]+)(?: in [a-z ]+)? is (\\d+)', s)
        if k:
            T, 名 = (Fraction(k.group(2)), _單(k.group(1)))
            continue
        for c in re.split('\\s+while\\s+|,\\s*(?:and\\s+)?|\\s+and\\s+(?=(?:the other|the rest|others|\\d))', s):
            c = re.sub('^if ', '', c.strip())
            if not c:
                continue
            k = re.fullmatch(f'(\\d+) more (?:([a-z]+) )?({_八組動}\\b.*?) than (?:those (?:that|who) )?({_八組動}\\b.*)', c)
            if k:
                關.append((Fraction(k.group(1)), _八詞(k.group(3)), _八詞(k.group(4))))
                continue
            k = re.fullmatch(f'(?:the other |another )?(\\d+) (?:([a-z]+) )?(?:from [a-z ]+? )?({_八組動}\\b.*)', c)
            if k:
                if k.group(2):
                    n = _單(k.group(2))
                    if 名 and n != 名:
                        return None
                    名 = n
                組.append([Fraction(k.group(1)), k.group(3), _八詞(k.group(3))])
                continue
            k = re.fullmatch(f'(?:the )?(?:others|the rest|rest)(?: of (?:the|them) ?[a-z]*)? ({_八組動}\\b.*)', c)
            if k:
                組.append([None, k.group(1), _八詞(k.group(1))])
                continue
            if re.search('\\d', c):
                return None
    if len(組) < 2 or not 名 or sum((g[0] is None for g in 組)) > 1:
        return None
    共 = set.intersection(*[g[2] for g in 組])
    for g in 組:
        g[2] = g[2] - 共
        if not g[2]:
            return None

    def 找(vp):
        w = _八詞(vp) - 共
        hit = [g for g in 組 if g[2] & w]
        return hit[0] if len(hit) == 1 else None
    步 = [f'短句：組「{g[1]}」 ' + (_數字(g[0]) if g[0] is not None else '？') for g in 組]
    if T is not None:
        步.append(f'短句：整體 {_數字(T)} {名}')
    for d, a, b in 關:
        ga, gb = ([g for g in 組 if g[2] & a - 共], [g for g in 組 if g[2] & b - 共])
        if len(ga) != 1 or len(gb) != 1 or ga[0] is gb[0]:
            return None
        ga, gb = (ga[0], gb[0])
        if ga[0] is None and gb[0] is not None:
            ga[0] = gb[0] + d
        elif gb[0] is None and ga[0] is not None:
            gb[0] = ga[0] - d
        else:
            return None
        步.append(f'短句：「{ga[1]}」比「{gb[1]}」多 {_數字(d)}')
    未 = [g for g in 組 if g[0] is None]
    if 未:
        if T is None:
            return None
        未[0][0] = T - sum((g[0] for g in 組 if g[0] is not None))
        if 未[0][0] <= 0:
            return None
        步.append(f'短句：「{未[0][1]}」＝整體 {_數字(T)}−其他＝{_數字(未[0][0])}')
    elif T is not None:
        return None
    if any((g[0] <= 0 for g in 組)):
        return None
    k = re.fullmatch(f'how many more ([a-z]+) (.+?) (?:than|compared to) (?:those (?:that|who) )?(.+)\\?', 問)
    if k:
        if _單(k.group(1)) != 名:
            return None
        a, b = (找(k.group(2)), 找(k.group(3)))
        if a is None or b is None or a is b:
            return None
        v = a[0] - b[0]
        if v <= 0:
            return None
        return _ok(v, 步 + [f'所求：{_數字(a[0])}−{_數字(b[0])}＝{_數字(v)}'])
    k = re.fullmatch('(?:about )?how many ([a-z]+) (?:are|were) (?:there )?in [a-z ]+\\?|(?:about )?how many ([a-z]+) (?:participated|took part|were asked)\\b[a-z ]*\\?', 問)
    if k:
        if _單(k.group(1) or k.group(2)) != 名 or (未 and T is not None and (not 關)):
            return None
        v = sum((g[0] for g in 組))
        return _ok(v, 步 + [f"所求：合計＝{'＋'.join((_數字(g[0]) for g in 組))}＝{_數字(v)}"])
    k = re.fullmatch('(?:about )?how many ([a-z]+) (?:in [a-z ]+ )?(.+)\\?', 問)
    if k and (not re.search('\\b(?:more|less|fewer|than|total|altogether|in all)\\b', 問)):
        if _單(k.group(1)) != 名:
            return None
        g = 找(k.group(2))
        if g is None:
            return None
        return _ok(g[0], 步 + [f'所求：「{g[1]}」＝{_數字(g[0])}'])
    return None

def 需求帳(q):
    if not _八開():
        return None
    t = _正(q)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    問 = 句[-1].lower()
    陳 = [x.lower().rstrip('.!') for x in 句[:-1]]
    m = re.match('(?:if|when) ([^?]*?), (how\\b.*\\?)$', 問)
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    if len({w for w in re.findall('\\b(he|she)\\b', ' '.join(陳 + [問]))}) > 1:
        return None
    k = re.fullmatch('how many (more )?([a-z]+)(?: of ([a-z]+)(?: [a-z]+)?)? (?:does|do|did|will|should) (?:he|she|they) (already have|have|need|still need)(?: to [a-z ]+)?\\?', 問)
    if not k:
        return None
    U, W = (k.group(2), k.group(3))
    問H = 'have' in k.group(4)
    if 問H == bool(k.group(1)):
        return None
    T = N = None
    H = []
    干 = []
    for s in 陳:
        s = re.sub('^if ', '', s)
        for c in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+(?=(?:he|she|right|his|her|the|[a-z]+ gave)\\b)', s):
            c = c.strip()
            if not re.search('\\d', c):
                continue
            ns = re.findall('\\d+(?:\\.\\d+)?', c)
            if len(ns) != 1:
                return None
            v = Fraction(ns[0])
            k = re.search('\\d+(?:\\.\\d+)? ([a-z]+)(?: of ([a-z]+))?', c)
            u, w = (k.group(1), k.group(2)) if k else (None, None)
            縮 = {'g': 'gram', 'kg': 'kilogram', 'cm': 'centimeter', 'm': 'meter', 'km': 'kilometer', 'lb': 'pound', 'lbs': 'pound', 'oz': 'ounce', 'ml': 'milliliter', 'l': 'liter'}
            if u and 縮.get(u, _單(u)) != 縮.get(U, _單(U)) and (not (u in ('pieces', 'piece') and W is None)):
                return None
            if w and W and (w != W):
                干.append(f'【未用：干擾】{ns[0]} {u} of {w}')
                continue
            if re.search('\\b(?:requires?|required|will need|needs? a total of|need a total of)\\b', c):
                if T is not None:
                    return None
                T = v
            elif re.search('\\b(?:needs?|need)\\b', c) and re.search('\\bmore\\b|\\bjust\\b|\\bstill\\b|\\bright now\\b', c):
                if N is not None:
                    return None
                N = v
            elif re.search('\\b(?:has|have|had|currently has|already has|is at)\\b|\\bgave (?:him|her)\\b', c):
                H.append(v)
            else:
                return None
    if T is None:
        return None
    步 = [f'短句：需要總量 {_數字(T)} {U}'] + [f'短句：已有 +{_數字(h)}' for h in H] + ([f'短句：還差 {_數字(N)}'] if N is not None else []) + 干
    if 問H:
        if N is None or H:
            return None
        v = T - N
        if v <= 0:
            return None
        return _ok(v, 步 + [f'所求：已有＝{_數字(T)}−{_數字(N)}＝{_數字(v)}'])
    if N is not None or not H:
        return None
    v = T - sum(H)
    if v <= 0:
        return None
    return _ok(v, 步 + [f"所求：還差＝{_數字(T)}−{'−'.join((_數字(h) for h in H))}＝{_數字(v)}"])

def 兩類差(q):
    if not _八開():
        return None
    t = _正(q).lower()
    句 = [x.strip().rstrip('.') for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    問 = 句[-1]
    陳 = ' . '.join(句[:-1])
    a = re.search('\\bthere (?:are|were) (\\d+) ([a-z]+) and the rest (?:are|were) ([a-z]+)\\b', 陳)
    d = re.search('\\bthere (?:are|were) (\\d+) more ([a-z]+) than ([a-z]+)\\b', 陳)
    if not a or not d or len(re.findall('\\d+', 陳)) != 2:
        return None
    n, A, B = (Fraction(a.group(1)), _單(a.group(2)), _單(a.group(3)))
    D, X, Y = (Fraction(d.group(1)), _單(d.group(2)), _單(d.group(3)))
    if {X, Y} != {A, B}:
        return None
    b = n - D if X == A else n + D
    if b <= 0:
        return None
    步 = [f'短句：{A} {_數字(n)}，其餘是 {B}', f'短句：{X} 比 {Y} 多 {_數字(D)} → {B}＝{_數字(b)}']
    k = re.fullmatch('how many ([a-z]+) (?:are|were) (?:there )?(?:in [a-z ]+)?\\?', 問)
    if not k:
        return None
    w = _單(k.group(1))
    if w == B:
        return _ok(b, 步 + [f'所求：{B}＝{_數字(b)}'])
    if w in ('pupil', 'student', 'child', 'children', 'people', 'person', 'kid', 'member', 'total'):
        return _ok(n + b, 步 + [f'所求：全部＝{_數字(n)}＋{_數字(b)}＝{_數字(n + b)}'])
    return None
_八陳 = {'錢帳': 錢帳, '序部分': 序部分, '分組帳': 分組帳, '需求帳': 需求帳, '兩類差': 兩類差}
_子族.update(_八陳)
_新子觸發.update({'錢帳': {'$', 'dollar', 'dollars', 'tickets'}, '序部分': {'first', 'second', 'third', 'last'}, '分組帳': {' while ', 'the other', 'others', 'the rest'}, '需求帳': {'require', 'requires', 'required', 'need', 'needs'}, '兩類差': {'the rest'}})
合族['陳述八族'] = tuple(_八陳)
族們四 = 族們四 + [('陳述八族', _合族解('陳述八族'), '陳述八族')]
_九禁 = re.compile('\\b(?:each|every|per|times|twice|double|triple|half|than|fewer|less|ratio|same|some|percent|rest|remaining|remainder|all but|total|totally|altogether|dollars?|cents?|price|cost|costs|pay|paid|money|earn|sell|sold|equally|evenly|share|split|groups?|tables|minutes?|hours?|days?|weeks?|years?)\\b|\\$|%|\\d\\.\\d|/')
_九負 = re.compile("\\b(?:not|didn't|weren't|wasn't|don't|doesn't|aren't|isn't|wilted|rotten|broken|broke|spoiled|bad|unripe)\\b|n't\\b")
_九正 = re.compile('\\b(?:worked|work|working|good|got called back|were called back|ripe|fresh)\\b')
_九停 = {'at', 'in', 'on', 'to', 'from', 'for', 'by', 'before', 'after', 'during', 'with', 'into', 'were', 'was', 'are', 'is', 'did', 'do', 'does', 'got', 'get', 'work', 'leave', 'left', 'quit', 'downtown', 'away', 'back', 'though', 'yesterday', 'today', 'home', 'there', 'out'}
_九拿 = re.compile('^(?:only )?(?:\\d+) of (?:the|them|those|these)\\b(?: [a-z ]+?)? (?:leave|left|quit|went home|walked out)\\b')

def _替人買己物(低):
    if os.environ.get('部分扣除替人買讓位', '1') == '0':
        return False
    return bool(re.search('\\bof (?:his|her|their|my|its) own\\b', 低) or re.search('\\b(?:bought|buys|buy|got|gets|made|makes|picked|picks) \\d+ (?:[a-z\\-]+ ){0,3}?for (?:his|her|their|my) [a-z]+\\b(?! own)', 低) or re.search('\\bfor (?:himself|herself|themselves)\\b[^.?]*?\\band \\d+ (?:[a-z\\-]+ ){0,3}?for (?:his|her|their) [a-z]+', 低))

def 部分扣除(q):
    if not _九開():
        return None
    t = _正(q)
    t = re.sub('\\s+([,.?])', '\\1', t)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?') or any(('?' in x for x in 句[:-1])):
        return None
    問 = 句[-1]
    陳 = [x.rstrip('.') for x in 句[:-1]]
    m = re.match('(?:If|When) ([^?]*?), ((?:how|what)\\b.*\\?)$', 問, re.I)
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    elif re.match('(?:If|When) ', 問):
        return None
    原陳 = ' . '.join(陳)
    低陳 = 原陳.lower()
    低問 = 問.lower()
    if _替人買己物(低陳):
        return None
    if '--不要讀解_六二未做' not in sys.argv and os.environ.get('英文讀解_六二未做', '1') != '0' and re.search("\\b(?:was|were|is|are) (?:ready|going|about|planning|supposed|set) to\\b|\\b(?:planned|intended|meant|wanted|hoped) to\\b[^.]*\\bbut\\b|\\bbut (?:did not|didn't|never|then did not|decided not)\\b|\\bdid not (?:make|buy|bake|get|pick|add) any\\b", 低陳):
        return None
    if _九禁.search(低陳) or re.search('\\b\\d+ [a-z]+ of\\b', 低陳) or re.search('\\d', 低問):
        return None
    if not re.match('how many\\b', 低問) or re.search('\\b(?:than|total|in all|altogether|at first|initially|originally|to begin with|in the beginning|at the start|start with|each|per)\\b', 低問):
        return None
    子 = [c.strip() for c in re.split('\\s*(?:\\s\\.\\s|,|;|\\bbut\\b|\\band\\b|\\bthough\\b|\\bso\\b)\\s*', 低陳) if c.strip()]
    子 = [re.sub('^(?:if|when|then|later|so) ', '', c) for c in 子]
    部位 = [i for i, c in enumerate(子) if re.search('\\b\\d+ of (?:the|them|those|these|his|her|their)\\b', c)]
    if len(部位) != 1 or 部位[0] != len(子) - 1:
        return None
    部 = 子[-1]
    if len(re.findall('\\d+', 部)) != 1:
        return None
    mk = re.search("\\b(\\d+) of (?:the |them\\b|those\\b|these\\b|his |her |their )?([a-z' ]*)", 部)
    N = Fraction(mk.group(1))
    X字 = []
    for w in mk.group(2).split():
        if w in _九停 or w.endswith(('ed', "n't")):
            break
        X字.append(w)
    X = ' '.join(X字)
    整子 = 子[:-1]
    數們 = [Fraction(x) for c in 整子 for x in re.findall('\\d+', c)]
    if not 數們:
        return None
    T = sum(數們)
    if N >= T:
        return None
    if re.search('\\b(?:contains?|holds?|held|containing|packets?|packs?|boxes|bags|workbooks?)\\b', 低陳):
        return None
    頭們 = [_單(k.group(1)) for c in 整子 for k in re.finditer('\\b\\d+ (?:[a-z\\-]+ ){0,3}?([a-z]+s)\\b(?! of)', c)]
    if len(set(頭們)) > 1:
        類 = _單(X.split()[-1]) if X else None
        mq類 = re.match('how many (?:more )?(?:(?:good|bad|extra|fresh|working|new|old|plain) )?([a-z]+)', 低問)
        類們 = {x for x in (類, _單(mq類.group(1)) if mq類 else None) if x}
        if not any((all((_九屬(h, c) for h in 頭們)) for c in 類們)):
            return None
    主式 = bool(re.match('^(?:only )?\\d+ of\\b', 部))
    if 主式:
        if _九負.search(部):
            面 = '負'
        elif _九正.search(部):
            面 = '正'
        elif _九拿.match(部):
            面 = '拿'
        else:
            return None
    else:
        if not re.match('^(?:[a-z]+ ){0,3}?(?:he|she|they|you|we|i|the [a-z ]+?|[a-z]+) (?:later |only |had only |have only |has only |then |also |already |has already |have already |had already )?(?:deleted|finished|used|read|returned|drank|ate|borrowed|sent|washed|lost|donated|removed|broke|completed|solved|answered|cleaned|mailed|threw away|gave away|gave(?: [a-z]+){0,2}|took away|sold|spent)\\b', 部):
            return None
        if re.search('\\b(?:kept|keep|keeps)\\b', 部):
            return None
        面 = '拿'
    if X:
        xs = _單(X.split()[-1])
        整字 = {_單(w) for c in 整子 for w in re.findall('[a-z]+', c)}
        種 = {_單(k.group(1)) for c in 整子 for k in re.finditer('\\b\\d+ (?:[a-z]+ ){0,2}?([a-z]+s)\\b', c)}
        if xs not in 整字 and len(數們) < 2:
            return None
        if xs not in 整字 and len(種) < 2:
            return None
    問物 = re.match('how many (?:more )?(?:(?:good|bad|extra|fresh|working|new|old|plain) )?([a-z]+)', 低問)
    if 問物:
        w = 問物.group(1)
        if w not in ('did', 'do', 'does', 'are', 'were', 'is', 'was', 'will', 'would', 'can', 'could', 'should', 'extras', 'of', 'ones'):
            整字 = {_單(x) for c in 整子 for x in re.findall('[a-z]+', c)} | ({_單(X.split()[-1])} if X else set())
            if _單(w) not in 整字 and w not in ('students', 'people', 'kids', 'children'):
                return None
    主 = {x for x in re.findall('\\b([A-Z][a-z]+)(?= (?:had|has|have|took|bought|picked|got|received|made|was|is|ate|found|collected))', 原陳) if x not in _六名外}
    if len(主) > 1 and (re.search('\\b(?:he|she)\\b', 低問) or any((n in 問 for n in 主))):
        return None
    問負 = bool(re.search("\\b(?:bad|not|didn't|don't|doesn't|extra|extras|cut|unripe|rotten|broken)\\b|n't\\b", 低問))
    問正 = bool(re.search('\\b(?:good|working|fresh|ripe)\\b', 低問))
    問剩 = bool(re.search('\\b(?:left|still|end up|ended up|have to do|had to do|remaining|now|after that|be there|stay|keep)\\b', 低問))
    if 面 == '拿':
        ok = (問負 or 問剩) and (not 問正)
    elif 面 == '負':
        ok = (問正 or 問剩) and (not 問負)
    else:
        ok = 問負 and (not 問正)
    if not ok:
        return None
    名 = {'拿': '拿走的部分', '負': '壞的部分', '正': '好的部分'}[面]
    步 = [f"短句：整體 {'＋'.join((_數字(x) for x in 數們))}＝{_數字(T)}", f'短句：{名} {_數字(N)}（{部}）']
    return _ok(T - N, 步 + [f'所求：另一部分＝{_數字(T)}−{_數字(N)}＝{_數字(T - N)}'])
_九合禁 = re.compile("\\b(?:each|every|per|times|twice|double|triple|half|than|fewer|less|ratio|same|some|rest|remaining|remainder|left|lost|lose|loses|ate|eaten|sold|spent|broke|broken|used|missed|quit|removed?|threw|away|deleted|returned|borrowed|without|except|not|needs?|cost|costs|price|percent|average|between|of them|of the|rows?|columns?|apiece|only|use|uses|using|give away|gives away|failed|fails|fail|skipped|skips|skip|dropped|wasted|rejected|refused|cancell?ed|declined|forgot|forgotten|abandoned|lost|retired|unfinished|while|whereas|sat out|sits out|sit out|missed out)\\b|n't\\b|\\$|%|\\d\\.\\d|/|\\b(?:a|an) (?:minute|hour|day|week|month|year|dozen)\\b|\\b\\d+ [a-z]+ (?:long|tall|wide|deep|old|high|far|heavy|away|apart)\\b")
_九合停 = {'at', 'in', 'on', 'to', 'from', 'for', 'about', 'with', 'into', 'during', 'by', 'the', 'and', 'or', 'but', 'then', 'this', 'that', 'last', 'next', 'online', 'today', 'yesterday', 'if', 'he', 'she', 'they', 'we', 'i', 'you', 'were', 'was', 'are', 'is', 'had', 'has', 'have', 'did', 'too', 'as', 'so', 'while', 'when', 'his', 'her', 'their', 'its', 'a', 'an', 'of', 'later', 'before', 'after', 'tonight', 'there', 'it'}
_九加詞 = {'more', 'extra', 'additional', 'another', 'new', 'different', 'other'}
_九泛 = {'piece', 'item', 'kind', 'type', 'plate', 'bag', 'box', 'pack', 'thing'}

def _九屬(w, x):
    if not w or not x:
        return False
    if w == x:
        return True
    try:
        from 常識 import 集合 as J
        判 = J.屬於(w, x)
        if 判.get('值') == 1:
            return 判.get('方式') != '部分' or os.environ.get('讀英文十三部分非類', '1') == '0'
        return x in {a for a, _ in J.上位鏈(w) or []}
    except Exception:
        return False
_人給人式 = re.compile('(?i)\\b(?:gives?|gave|giving|hands?|handed|handing|pass(?:es|ed|ing)?|sends?|sent|lends?|lent|shares?|shared|trades?|traded|donates?|donated) (?:\\w+ ){0,2}?\\d+ (?:[a-z]+ )?(?:to|with) (?:[A-Z][a-z]+|him|her|them|(?:his|her|their|my) [a-z]+)\\b')

def 人給人(文):
    if os.environ.get('合計內部移轉讓位', '1') == '0':
        return False
    return bool(_人給人式.search(文 or ''))

def 純合計(q):
    if not _九開():
        return None
    if re.search('(?i)\\b(?:planned|plans|aimed|aims|hoped|hopes|intended|meant|expected|wanted|budgeted|was supposed|were supposed)\\s+to\\b|\\b(?:goal|target|quota|budget) of\\b', q) and re.search('(?i)\\b(?:extra|short|exceed\\w*|beyond|on top of|missed|over (?:her|his|their|the) (?:plan|goal))\\b', q):
        return None
    t = _正(q)
    t = re.sub('\\s+([,.?])', '\\1', t)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?') or any(('?' in x for x in 句[:-1])):
        return None
    問 = 句[-1]
    陳 = [x.rstrip('.') for x in 句[:-1]]
    m = re.match('(?:If|When) ([^?]*?), ((?:how|what)\\b.*\\?)$', 問, re.I)
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    elif re.match('(?:If|When) ', 問):
        return None
    原陳 = ' . '.join(陳)
    低陳 = 原陳.lower()
    低問 = 問.lower()
    if not re.search('\\b(?:total|in all|altogether|in total|combined)\\b', 低問) or re.search('\\d|\\bmore\\b|\\bthan\\b|\\beach\\b|\\bper\\b', 低問):
        return None
    起存通報 = None
    if os.environ.get('起存混撥出', '1') != '0' and re.search('\\b(?:had|has|have|held|contained|started with)\\s+\\d', 低陳):
        for 動作 in ('set aside', 'put aside', 'reserved', 'allocated'):
            if re.search(f'\\b{動作}\\s+\\d', 低陳) and re.search(f'\\b{動作}\\b', 低問):
                起存通報 = f'【通報：起存混撥出——問的是 {動作} 的合計，題身的起存（had N）不是撥出事件，合計可能把起存加進去了】'
                break
    if _九合禁.search(低陳):
        return None
    if 人給人(原陳):
        return None
    if _句成.子集描述句('. '.join(陳)):
        return None
    if os.environ.get('讀英文十四移轉守恆', '1') != '0' and re.search('\\b(?:mov|transfer|shift|pour|switch|relocat|carri|carry|put|puts|placed?|places|stack|pack|load|empt|dump|tip|swap)\\w*\\b[^.]*?\\b(?:from|out of|off)\\b[^.]*?\\b(?:to|into|onto|in|inside)\\b|\\b(?:mov|transfer|shift|pour|put|puts|placed?|places|load|empt|dump)\\w*\\b[^.]*?\\b(?:to|into|onto|inside)\\b[^.]*?\\b(?:from|out of|off)\\b', 低陳):
        return None
    if os.environ.get('純合計減少動詞', '1') not in ('0', 'false', 'False') and (re.search('\\b(?:left|remain|remains|remained|remaining)\\b', 低問) or (re.search('\\b(?:sells?|selling|eats?|eating|spends?|spending|breaks?|throws?|drops?|donates?|gives? away|giving away|uses? up|loses?|losing)\\b', 低陳) and (not re.search('\\b(?:sell|sold|sells|eat|ate|eats|eaten|spend|spent|spends|break|broke|broken|throw|threw|thrown|drop|dropped|donat\\w*|give|gave|lose|lost)\\b', 低問)))):
        return None
    if '--不要讀解_四六純合計給出' not in sys.argv and os.environ.get('英文讀解_四六無') != '1' and re.search('\\b(?:gave|gives|give|given|gifted|gifts|gift|donated|donates|donate|contributed|contributes|contribute|lent|lends|lend)\\b', 低陳) and (not re.search('\\b(?:gave|gives|give|given|gift\\w*|donat\\w*|contribut\\w*|lent|lends?)\\b', 低問)):
        return None
    if os.environ.get('A1七六合') != '0':
        _併76 = {'ran': 'run', 'drove': 'driv', 'swam': 'swim', 'rode': 'ride', 'cycl': 'bik'}
        _動76 = {_併76.get(w, w) for w in re.findall('\\b(walk|ran|run|jog|bik|cycl|driv|drove|swam|swim|skat|rode|ride|hik)\\w*', 低陳)}
        if len(_動76) >= 2 or re.search('\\b(?:back home|all the way back|way back|round trip|return(?:ed|s)? home)\\b', 低陳):
            return None
    mq = re.match("how many ((?:[a-z\\-']+ )*?)(?:total |in all |altogether )?(do|does|did|are|were|was|is|will|would|can|could|have|has|had) ([a-z]+)(?: ([a-z]+))?", 低問)
    if mq:
        Xw = [w for w in mq.group(1).split() if w not in ('total',)]
        主問 = mq.group(3)
        if 'and' in Xw or 'or' in Xw:
            return None
    else:
        mq = re.match("how many ((?:[a-z\\-']+ )*?[a-z\\-']+) (?:total |in all |altogether )?([a-z]+ed|came|went|took|ate|ran|rode)\\b", 低問)
        if not mq:
            return None
        Xw = mq.group(1).split()
        主問 = None
    if 主問 in ('his', 'her', 'their', 'my', 'your', 'its'):
        return None

    def 片(ws):
        if 'of' in ws:
            i = ws.index('of')
            return (_單(ws[i - 1]) if i else None, _單(ws[-1]) if i + 1 < len(ws) else None)
        return (_單(ws[-1]) if ws else None, None)
    X = 片(Xw)
    數們 = []
    前 = None
    前seq = []
    for k in re.finditer("\\b(\\d+)((?: [a-z\\-']+){0,6})", 低陳):
        ws = k.group(2).split()
        while ws and ws[0] in _九加詞:
            ws = ws[1:]
        seq, of = ([], [])
        i = 0
        while i < len(ws) and ws[i] not in _九合停:
            seq.append(ws[i])
            i += 1
        if i < len(ws) and ws[i] == 'of' and seq:
            j = i + 1
            while j < len(ws) and ws[j] not in _九合停:
                of.append(ws[j])
                j += 1
        複 = [w for w in seq if w.endswith('s') and (not w.endswith('ss'))]
        頭 = 複[0] if 複 else seq[-1] if seq else None
        物 = (_單(頭), _單(of[-1]) if of else None) if seq else 前
        if 物 is None and X[0] is not None:
            return None
        if not seq and 前 is not None:
            前字 = set(re.findall('[a-z]+', 低陳[:k.start()])[-3:])
            if not 前字 & {'and', 'another', 'made', 'bought', 'got', 'found', 'added', 'baked', 'picked', 'collected', 'received', 'caught', 'won', 'earned', 'took', 'sent', 'read', 'planted', 'scored', 'brought', 'had', 'has', 'have'}:
                return None
            if 前字 & {'but', 'though', 'although', 'yet'} and (not 前字 & {'made', 'bought', 'got', 'found', 'added', 'baked', 'picked', 'collected', 'received', 'caught', 'won', 'earned', 'took'}):
                return None
        if seq:
            前seq = seq
        if Xw and 'of' not in Xw and (len(Xw) > 1) and (not all((w in (seq or 前seq) for w in Xw[:-1]))):
            return None
        數們.append((Fraction(k.group(1)), 物))
        前 = 物
    if len(數們) < 2:
        return None
    尾字 = re.findall('[a-z]+', 低問[mq.end():])
    if 主問 is not None and (mq.group(4) is None or 主問 in ('the', 'a', 'an')) and 尾字:
        尾字 = 尾字[1:]
    限 = [w for w in 尾字 if len(w) >= 3 and w not in {'total', 'altogether', 'combined', 'there', 'they', 'them', 'their', 'have', 'with', 'from', 'into', 'this', 'that', 'during', 'together', 'after', 'before', 'about', 'all', 'the', 'and', 'for', 'out', 'too', 'now', 'him', 'her', 'his', 'its', 'you', 'she'}]
    if 限:
        子們 = re.split('\\s*(?:\\s\\.\\s|;)\\s*', 低陳)
        for 子句 in 子們:
            if re.search('\\d', 子句) and (not all((re.search(f'\\b{re.escape(w[:max(4, len(w) - 2)])}', 子句) for w in 限))):
                return None
            for 小 in re.split('\\s*(?:,|\\band\\b|\\bbut\\b)\\s*', 子句):
                if re.search('\\d', 小) and re.search('\\b(?:[a-z]+ed|went|saw|ate|took|ran|rode|made|got|did|won|brought|bought|caught|found|sent|swam|sang|drew|wrote)\\b', 小) and (not all((re.search(f'\\b{re.escape(w[:max(4, len(w) - 2)])}', 小) for w in 限))):
                    return None

    def 合(n物):
        if X[0] is None:
            return True
        h, o = n物 if n物 else (None, None)
        if X[0] in _九泛 and X[1]:
            if h == X[0]:
                return o is None or _九屬(o, X[1])
            return h != X[1] and _九屬(h, X[1])
        if not _九屬(h, X[0]):
            return False
        return not (o and X[1]) or _九屬(o, X[1])
    if X[0] is None:
        if len({物[0] if 物 else None for _, 物 in 數們}) > 1:
            return None
    elif not all((合(物) for _, 物 in 數們)):
        return None
    主 = {x for x in re.findall('\\b([A-Z][a-z]+)(?= (?:had|has|have|took|bought|picked|got|received|made|was|is|ate|found|collected|counted|sent|read|planted|baked|rode|started|already))', 原陳) if x not in _六名外}
    if len(主) > 1 and (主問 in ('he', 'she') or any((re.search(f'\\b{n}\\b', 問) for n in 主))):
        return None
    T = sum((n for n, _ in 數們))
    步 = [f"短句：{_數字(n)} {(物[0] if 物 else '')}" + (f' of {物[1]}' if 物 and 物[1] else '') for n, 物 in 數們]
    return _ok(T, 步 + [f"所求：合計＝{'＋'.join((_數字(n) for n, _ in 數們))}＝{_數字(T)}"] + ([起存通報] if 起存通報 else []))
_九個 = {**_數詞表.一到(19)}
_九十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}

def _九數正(t):

    def f(m):
        v = int(m.group(1))
        尾 = m.group(2).lower()
        if '-' in 尾:
            a, b = 尾.split('-', 1)
            return str(v + _九十[a] + _九個[b])
        return str(v + (_九十.get(尾) or _九個[尾]))
    詞 = '|'.join(list(_九十) + list(_九個))
    t = re.sub(f"\\b(\\d+00) ((?:{'|'.join(_九十)})-(?:{'|'.join((k for k, v in _九個.items() if v < 10))})|{詞})\\b", f, t, flags=re.I)
    return re.sub(f"\\b({'|'.join((k for k in _九個 if k != 'one'))}|{'|'.join(_九十)})\\b(?= [a-z]+s\\b)", lambda m: str(_九個.get(m.group(1).lower()) or _九十[m.group(1).lower()]), t)

def 補整除(q):
    if not _九開():
        return None
    t = _九數正(_正(q))
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t)
    t = re.sub('\\s+([,.?])', '\\1', t)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 and (not re.match('(?:If|When) [^?]*, (?:at least )?how many', 句[-1] if 句 else '', re.I)):
        return None
    if not 句 or not 句[-1].endswith('?') or any(('?' in x for x in 句[:-1])):
        return None
    問 = 句[-1]
    陳 = [x.rstrip('.') for x in 句[:-1]]
    m = re.match('(?:If|When) ([^?]*?), ((?:at least )?(?:how|what)\\b.*\\?)$', 問, re.I)
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    低陳 = ' . '.join(陳).lower()
    低問 = 問.lower()
    mq = re.match("(?:at least )?how many more ((?:[a-z\\-']+ )*?)(?:do|does|did|are|were|is|will|would|should|can|could|must)\\b", 低問)
    if not mq or re.search('\\d|\\bthan\\b|\\bleft\\b', 低問) or (not re.search('\\b(?:need|needs|needed|buy|purchase|purchased|pick|get|add|bake|make|have bought|sign up)\\b', 低問)):
        return None
    X = [w for w in mq.group(1).split() if w not in ('new',)]
    Xh = _單(X[-1]) if X else None
    數 = [(Fraction(k.group(1)), [w for w in k.group(2).split()]) for k in re.finditer("\\b(\\d+)((?: [a-z\\-']+){0,4})", 低陳)]
    if len(數) != 2 or re.search('\\b(?:than|left|remaining|already|lost|gave away|ate|sold|more than|times|twice|half|%)\\b|\\$|\\d\\.\\d|/', 低陳):
        return None

    def 物(ws):
        ws = [w for w in ws if w not in ('new', 'more', 'extra', 'different')]
        for w in ws:
            if w in ('of', 'to', 'for', 'into', 'onto', 'each', 'per', 'a', 'the', 'with', 'and', 'when', 'they', 'she', 'he', 'that', 'on', 'in'):
                break
            if w.endswith('s') and (not w.endswith('ss')):
                return _單(w)
        return _單(ws[0]) if ws else None
    步 = []
    率 = re.search('\\b(\\d+) ((?:[a-z]+ ){0,3}?)(?:each|for each|per|every) ([a-z]+)\\b', 低陳)
    if 率 and (not re.search('\\b(?:equal|equally|same|evenly)\\b', 低陳)):
        K = Fraction(率.group(1))
        k物 = 物(率.group(2).split())
        其 = [x for x in 數 if x[0] != K or 物(x[1]) != k物]
        if len(其) != 1:
            return None
        N, n物 = (其[0][0], 物(其[0][1]))
        if not k物 or n物 != k物 or (Xh and Xh != n物):
            return None
        步.append(f'短句：每 {率.group(3)} {_數字(K)} {k物}（每份式）')
    elif re.search('\\b(?:equal|equally|same number|same amount|evenly)\\b', 低陳):
        if Xh:
            中 = [x for x in 數 if 物(x[1]) == Xh]
            if len(中) != 1:
                return None
            N = 中[0][0]
            K = next((x[0] for x in 數 if x is not 中[0]))
            if 物(next((x[1] for x in 數 if x is not 中[0]))) == Xh:
                return None
        else:
            N, K = (max(數)[0], min(數)[0])
            if N == K:
                return None
        步.append(f'短句：{_數字(N)} 個要平分成 {_數字(K)} 份（equally／same number）')
    else:
        return None
    if K <= 1 or N.denominator != 1 or K.denominator != 1:
        return None
    v = -N % K
    if v == 0:
        return None
    return _ok(v, 步 + [f'所求：補到 {_數字(K)} 的倍數＝⌈{_數字(N)}÷{_數字(K)}⌉×{_數字(K)}−{_數字(N)}＝{_數字(v)}'])
_九陳 = {'部分扣除': 部分扣除, '純合計': 純合計, '補整除': 補整除}
_子族.update(_九陳)
_新子觸發.update({'部分扣除': {' of the ', ' of them', ' of those', ' of these', ' of her ', ' of his ', ' of their '}, '純合計': {'total', 'in all', 'altogether', 'combined'}, '補整除': {'how many more'}})
合族['陳述九族'] = tuple(_九陳)
族們四 = 族們四 + [('陳述九族', _合族解('陳述九族'), '陳述九族')]
_十禁 = re.compile('\\b(?:each|every|per|times|twice|double|triple|half|than|fewer|less|ratio|same (?:number|amount)|equally|evenly|share|split|percent|average|rest|remaining|remainder|wants?|wanted|plans?|planned|needs?|needed|would like|hopes?|if he had|if she had|cost|costs|price|instead|either|or|doubled|tripled|quadrupled|quintupled|halved|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?|fraction)\\b|\\b[a-z]+-(?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?\\b|%|\\d\\.\\d|/')
_十加動 = '(?:gets?|got|getting|finds?|found|receives?|received|buys?|bought|picks?|picked|collects?|collected|adds?|added|earns?|earned|wins?|won|makes?|made|bakes?|baked|catches?|caught|learns?|learned|loads?|loaded|puts?|put|places?|placed|stacks?|stacked|brings?|brought|takes?|took|saves?|saved|grows?|grew|plants?|planted|draws?|drew|cuts?|cut|is given|was given|were given|joins?|joined|came|comes|arrived?|arrives|went down|go down|signed up|scored|counted|ordered|prepared|sent|read|wrote|gives?|gave|hands?|handed)'
_十減動 = '(?:sold|sells?|lost|loses?|ate|eats?|gave away|gives away|used|uses?|traded in|trades in|broke|breaks|threw away|throws away|spent|spends|donated|donates?|removed?|removes|took away|takes away|ate up|popped|pops?|dropped|drops?)'
_十減被 = '(?:sold|eaten|lost|taken|used|broken|popped|removed|given away|thrown away|adopted|rented)'
_十代 = {'he', 'she', 'they', 'it', 'we', 'i', 'you'}
_十不規 = {'take': 'took', 'buy': 'bought', 'get': 'got', 'find': 'found', 'catch': 'caught', 'make': 'made', 'bring': 'brought', 'eat': 'ate', 'give': 'gave', 'go': 'went', 'come': 'came', 'grow': 'grew', 'draw': 'drew', 'win': 'won', 'sell': 'sold', 'lose': 'lost', 'run': 'ran', 'swim': 'swam', 'see': 'saw', 'write': 'wrote', 'sing': 'sang', 'fly': 'flew', 'throw': 'threw', 'build': 'built', 'spend': 'spent', 'send': 'sent'}

def _十名詞(ws):
    ws = [w for w in ws if w not in ('more', 'extra', 'additional', 'new', 'different', 'other', 'another')]
    if ws and ws[0] in ('ones', 'one'):
        return None
    頭 = None
    for w in ws:
        if w in ('of',):
            break
        if w in _九合停 or w in ('are', 'were', 'is', 'was', 'joined', 'joins', 'came', 'comes', 'went', 'rented', 'sold', 'eaten', 'lost') or (re.fullmatch('[a-z]+ed', w) and 頭):
            break
        頭 = w
        if w.endswith('s') and (not w.endswith('ss')):
            break
    return _單(頭) if 頭 else None

def _十修(ws):
    ws = [w for w in ws if w not in ('more', 'extra', 'additional', 'new', 'different', 'other', 'another')]
    修 = []
    for w in ws:
        if w in ('of',) or w in _九合停 or (w.endswith('s') and (not w.endswith('ss'))):
            break
        修.append(w)
    return tuple(修)

def _十同(物, X):
    if 物 == X or _九屬(物, X):
        return True
    人 = _七人 | {'boy', 'girl', 'man', 'woman', 'men', 'women', 'player', 'worker', 'teacher', 'parent', 'kid'}
    return X in ('people', 'person') and (物 in 人 or _單(物) in 人)

def 單帳增減(q):
    if not _十開():
        return None
    t = _九數正(_數詞轉(_正(q)))
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t)
    t = re.sub('\\s+([,.?])', '\\1', t).replace('’', "'")
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 1 or not 句[-1].endswith('?') or any(('?' in x for x in 句[:-1])):
        return None
    問 = 句[-1]
    陳 = [x.rstrip('.') for x in 句[:-1]]
    m = re.match('(?:If|When) ([^?]*?),? ((?:how|what)\\b.*\\?)$', 問, re.I)
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    elif re.match('(?:If|When) ', 問):
        return None
    if not 陳:
        return None
    低陳 = ' . '.join(陳).lower()
    低問 = 問.lower().rstrip('?').strip()
    if _十禁.search(低陳) or re.search('\\$', 低陳):
        return None
    if re.search('\\b(?:on|in|into|onto|at) (?:a |an |the )?(?:separate|different|second|nearby|spare) [a-z]+\\b|\\bleft (?:the |all the |every )?[a-z]+ (?:untouched|alone|as they were|as it was)\\b', 低陳):
        return None
    if os.environ.get('A1七六能力') != '0' and re.search('\\benough\\b[^.]*?\\bto [a-z]+|\\bleft to [a-z]+|\\broom (?:for|to)\\b|\\bspace for\\b|\\bcan (?:still )?(?:hold|fit|take)\\b', 低陳):
        return None
    if re.search('\\d|\\b(?:than|each|per|more|left to|need|needs|at first|initially|originally|to begin|begin with|start with|before|cost|spend|spent|old|long|far|tall)\\b', 低問):
        return None
    mq = re.fullmatch("how many ((?:[a-z\\-']+ ){0,3}?)(?:do|does|did|are|were|is|was|will|would|can|could|has|have|had)\\b ?(.*)", 低問)
    錢 = False
    if not mq:
        mq = re.fullmatch('how much (money) (?:do|does|did|will|would|has|have|had)\\b ?(.*)', 低問)
        錢 = bool(mq)
        if not mq:
            mq = re.fullmatch("how many ((?:[a-z\\-']+ )*?[a-z\\-']+) ((?:in all|in total|total|altogether)|(?:went|came|joined|ran|swam|[a-z]+ed)\\b.*)", 低問)
            if not mq:
                return None
    Xw = mq.group(1).split()
    X = 'dollar' if 錢 else _十名詞(Xw) if Xw else None
    if Xw and X is None:
        return None
    尾 = mq.group(2)
    尾 = re.sub('\\b(?:now|then|in all|in total|total|totaled|altogether|all together|together|after that|at the end|in the end)\\b', ' ', 尾)
    尾 = re.sub('\\s+', ' ', 尾).strip()
    陳字 = set(re.findall('[a-z]+', 低陳))
    有類 = {'end', 'have', 'has', 'had', 'know', 'hold', 'own', 'be', 'get', 'keep', 'do', 'did', 'there'}
    虛 = {'with', 'up', 'in', 'on', 'at', 'into', 'inside', 'onto', 'to', 'from', 'the', 'a', 'an', 'his', 'her', 'their', 'my', 'our', 'same', 'there', 'left'}
    詞 = 尾.split()
    問主 = 問動 = None
    for 長 in (4, 3, 2, 1, 0):
        if 長 >= len(詞) and 詞:
            continue
        主詞 = ' '.join(詞[:長])
        if 長 and (not re.fullmatch('there|the [a-z]+|[a-z]+ and (?:his|her|their) [a-z]+|[a-z]+ and [a-z]+|he|she|they|it|we|you|i|both|[a-z]+', 主詞)):
            continue
        if 長 == 1 and 主詞 not in _十代 | {'there', 'both', 'you'} and (主詞 not in {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', ' '.join(陳))}):
            continue
        if 長 >= 2 and (not (主詞.startswith('the ') or ' and ' in 主詞)):
            continue
        if not 詞:
            問主 = ''
            break
        動, 餘 = (詞[長], 詞[長 + 1:]) if 長 < len(詞) else (None, [])
        if 動 is None:
            continue
        if 動 not in 有類 and 動[:max(3, len(動) - 3)] not in 低陳 and (_十不規.get(動, '@') not in 陳字):
            continue
        if any((w not in 陳字 and w not in 虛 for w in 餘)):
            continue
        問主 = 主詞
        問動 = 動
        break
    if 問主 is None or (錢 and (not 問主)):
        return None
    問動 = 問動 if 詞 else None
    問群 = 問主 in ('they', 'we', 'the girls', 'the boys', 'the kids', 'the children', 'the friends', 'both') or ' and ' in 問主 or (not 問主 and bool(re.search('\\b(?:in all|total|altogether|together)\\b', 低問) or not re.match("how many [a-z\\-' ]*?(?:do|does|did|are|were|is|was|will|would|can|could|has|have|had)\\b", 低問)))
    子句 = [(i, re.sub('^(?:later|after that|also|so|now|finally|next|then)\\b,? ', '', c.strip())) for i, 句子 in enumerate(低陳.split(' . ')) for c in re.split('\\s*(?:,|;|\\band then\\b|\\bbut then\\b|\\bthen\\b|\\bbut\\b|\\band\\b(?= (?:[a-z]+ ){0,3}?(?:\\d|another|more)))\\s*', 句子) if c.strip()]
    子 = [c for _, c in 子句]
    原名 = [w for w in re.findall('\\b([A-Z][a-z]+)\\b', ' '.join(陳)) if w not in _六名外]
    名們 = list(dict.fromkeys((w.lower() for w in 原名)))
    起 = None
    起修 = ()
    主 = None
    帳, 步, 未用 = (Fraction(0), [], [])
    他加 = False
    上向 = None
    上句 = -1
    目介 = _規.編譯('移轉·目的介詞')
    問場 = re.search(f'\\b(?:{目介}) the (?:[a-z\\-]+ ){{0,2}}?([a-z\\-]+)(?: now| at the end| in the end)?$', 低問) if os.environ.get('讀英文三十六場所帳') not in ('0', 'false') else None
    上批 = None
    for 句號, c in 子句:
        if 句號 != 上句:
            上向 = None
            上句 = 句號
        數 = list(re.finditer("\\b(\\d+)((?: [a-z\\-']+){0,5})", c))
        if not 數:
            m1 = re.search(f'\\banother ([a-z]+) (?:came|comes|joined|joins|arrived|arrives|flew in|jumped in)\\b', c)
            if m1 and 起 is not None and (X is None or _單(m1.group(1)) == X):
                帳 += 1
                步.append(f'短句：再來 1（{c}）')
                continue
            if re.search('\\b(?:more|another|some|several|few|many)\\b', c):
                return None
            if X and 起 is not None and (X in {_單(w) for w in re.findall('[a-z]+', c)}):
                return None
            continue
        if len(數) != 1:
            return None
        k = 數[0]
        n = Fraction(k.group(1))
        後 = k.group(2).split()
        前 = c[:k.start()].strip()
        前字 = 前.split()
        物 = _十名詞(後)
        if 起 is None:
            if re.search('\\b(?:more|another|extra|additional)\\b', c) or re.search(f'\\b{_十減動}\\b', 前):
                return None
            if 物 is None:
                return None
            if X is None:
                X = 物
            if not _十同(物, X):
                return None
            if Xw and (not 錢) and any((w not in c.split() for w in Xw[:-1] if w not in ('of',) and (not w.endswith('s')))):
                return None
            起 = n
            帳 = n
            起修 = _十修(後)
            主 = next((w for w in 前字 if w in 名們), None) or ('there' if re.match('there\\b', 前) else None)
            if 主 is None and 前字[:1] and (前字[0] in ('he', 'she')):
                句首名 = {s.split()[0].lower() for s in 陳 if s.split() and s.split()[0].lower() in 名們}
                if len(句首名) == 1:
                    主 = 句首名.pop()
            步.append(f'短句：起點 {_數字(n)} {X}（{c}）')
            continue
        加 = bool(re.search('\\b(?:another|more|extra|additional)\\b', ' '.join(前字[-1:]) + ' ' + ' '.join(後[:1])))
        減 = bool(re.search(f'\\b{_十減動}$', 前) or re.search(f'^(?:[a-z]+ ){{0,2}}(?:are|were|was|is|got|get|have been|had been) {_十減被}\\b', ' '.join(後)))
        if 物 is not None and (not _十同(物, X)) and (not 加) and (not 減):
            if X in {_單(w) for w in c.split()} or not Xw:
                return None
            if not (後 and re.fullmatch('[a-z]+s', 後[-1] if len(後) == 1 else next((w for w in 後 if w.endswith('s')), '')) and re.search(f'\\b{_十加動}$', 前)):
                return None
            未用.append(f'【未用：干擾】{_數字(n)} {物}（帳外句：{c}）')
            continue
        if 物 is not None and (not _十同(物, X)):
            return None
        if 物 is not None and 物 != X and 起修 and (_十修(後) == 起修):
            return None
        承 = False
        if 加 and (not 前) and (not re.search(f'\\b{_十加動}\\b', ' '.join(後))) and (上向 is not None):
            承 = True
            加, 減 = (上向 == '+', 上向 == '-')
        if 加 == 減:
            return None
        if 加:
            if not 承 and re.search('\\b(?:has|have|had|is|are|was|were)$', 前) and (not re.search('\\bthere (?:is|are|was|were)$', 前)):
                return None
            if not 承 and (not re.search(f'\\b{_十加動}\\b', 前 + ' ' + ' '.join(後))):
                return None
            if not 承 and (not 前) and (not re.search(f'\\b{_十加動}\\b', ' '.join(後))):
                return None
            if re.search('\\bfor (?:his|her|their|my|our) [a-z]+|\\bfor (?!the\\b|a\\b|an\\b)[a-z]+$', c) and re.search('\\bfor (?:his|her|their|my|our) (?:friend|friends|sister|brother|mother|mom|father|dad|son|daughter|aunt|uncle|cousin|teacher|class)\\b', c):
                return None
            if re.search('\\b(?:gives?|gave|hands?|handed|sends?|sent|lends?|lent|shares?|shared)$', 前):
                return None
            誰 = next((w for w in 前字 if w in 名們), None)
            轉入 = bool(re.search(f"\\b(?:gives?|gave|hands?|handed|sends?|sent) (?:{主 or '@'}|him|her|them)\\b", 前) or re.search('\\bfrom\\b', c))
            if not 轉入 and 誰 and (誰 != 主):
                他加 = True
            if not 轉入 and re.search('\\b(?:his|her|their) (?:father|mother|dad|mom|sister|brother|friend|friends|son|daughter|parents)\\b|\\ba friend\\b|\\banother friend\\b', 前):
                他加 = True
            上向 = '+'
            if 上批 and 上批[0] == 句號 and (上批[1] == n) and re.search(f"\\b(?:{_規.編譯('組成·部分與全體·同批回指')})$", 前):
                帳 -= 上批[2]
                步.append(f'短句：all {_數字(n)} 回指同一批，前一筆不另計（{c}）')
            md = 問場 and re.search(f'\\b((?:{目介})) the ([a-z\\-]+)\\b', ' '.join(後))
            if md and _單(md.group(2)) != _單(問場.group(1)) and (re.fullmatch(_規.編譯('移轉·入向介詞'), md.group(1)) or re.search(f"\\b(?:{_規.編譯('移轉·放入動詞')})\\b", 前)):
                上批 = (句號, n, 0)
                未用.append(f'【未用：干擾】{_數字(n)} {X} 放到 {md.group(2)}，不是問的 {問場.group(1)}（{c}）')
                continue
            上批 = (句號, n, n)
            帳 += n
            步.append(f'短句：加 {_數字(n)}（{c}）' + ('（承前：同一個動作）' if 承 else ''))
        else:
            誰 = next((w for w in 前字 if w in 名們), None)
            if 誰 and 誰 != 主:
                return None
            帳 -= n
            if 帳 < 0:
                return None
            上向 = '-'
            步.append(f'短句：減 {_數字(n)}（{c}）' + ('（承前：同一個動作）' if 承 else ''))
    if 起 is None or len(步) < 2:
        return None
    if 問主 and 問主 not in _十代 and (問主 != 'there') and (not 問主.startswith('the ')) and (' and ' not in 問主):
        if 問主 != 主:
            return None
    if 他加 and (not 問群):
        return None
    if 問動 and 問動 not in 有類:

        def _有動(c):
            return 問動[:max(3, len(問動) - 3)] in c or _十不規.get(問動, '@') in c.split()
        if not (_有動(子[0]) or (問群 and any((_有動(c) for c in 子)))):
            return None
    if 帳 <= 0:
        return None
    return _ok(帳, 步 + 未用 + [f'所求：現在的 {X}＝{_數字(帳)}'])
_十陳 = {'單帳增減': 單帳增減}
_子族.update(_十陳)
_新子觸發.update({'單帳增減': {' more', 'another ', ' extra', 'end with', 'were sold', 'were eaten', 'are eaten'}})
合族['陳述十族'] = tuple(_十陳)
族們四 = 族們四 + [('陳述十族', _合族解('陳述十族'), '陳述十族')]

def _十一開():
    return _十開() and os.environ.get('使用者規則十一') != '0'
_十一禁 = re.compile('\\b(?:each|every|per|times|twice|double|doubled|triple|tripled|half|halves|ratio|equally|evenly|share|split|percent|average|rest|remainder|wants?|wanted|plans?|planned|needs?|needed|would like|either|or|instead|than|fewer|less|same|dozen|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|fraction|bags?|boxes|packs?|packages?|cartons?|groups?|rows?|remaining|trade|trades|traded|trading)\\b|\\b[a-z]+-(?:half|third|quarter|fourth|fifth|sixth|eighth|tenth)s?\\b|%|/')
_十一加根 = {'get', 'add', 'pick', 'receive', 'buy', 'come', 'join', 'arrive', 'collect', 'find', 'bring', 'put', 'stock', 'win', 'earn', 'save', 'make', 'bake', 'grow', 'plant', 'catch', 'order', 'harvest', 'gain', 'cut', 'load'}
_十一減根 = {'leave', 'lose', 'give', 'sell', 'eat', 'delete', 'remove', 'throw', 'let', 'spend', 'pay', 'use', 'send', 'take', 'drink', 'donate', 'break', 'wilt', 'die', 'fly', 'pop', 'drop', 'trade'}
_十一不規 = {'got': 'get', 'gets': 'get', 'getting': 'get', 'bought': 'buy', 'came': 'come', 'found': 'find', 'brought': 'bring', 'won': 'win', 'made': 'make', 'grew': 'grow', 'caught': 'catch', 'left': 'leave', 'lost': 'lose', 'gave': 'give', 'given': 'give', 'sold': 'sell', 'ate': 'eat', 'eaten': 'eat', 'threw': 'throw', 'thrown': 'throw', 'spent': 'spend', 'paid': 'pay', 'sent': 'send', 'took': 'take', 'taken': 'take', 'drank': 'drink', 'broke': 'break', 'broken': 'break', 'died': 'die', 'flew': 'fly', 'had': 'have', 'has': 'have', 'received': 'receive', 'used': 'use', 'cutting': 'cut', 'cuts': 'cut', 'putting': 'put', 'puts': 'put', 'lets': 'let', 'letting': 'let', 'giving': 'give', 'gives': 'give', 'taking': 'take', 'making': 'make', 'leaving': 'leave', 'selling': 'sell', 'paying': 'pay', 'stocked': 'stock'}
_十一起標 = '\\b(?:initially|originally|at first|at the start|to start with|to begin with|in the beginning|at the beginning|already (?:had|has|have))\\b'
_十一態標 = '\\b(?:now|still|left|currently|in the end|at the end|remain|remained|remains|only had|only has)\\b'

def _十一根(w):
    w = w.lower()
    if w in _十一不規:
        return _十一不規[w]
    for 尾, 換 in (('ied', 'y'), ('ies', 'y'), ('ing', ''), ('ed', ''), ('es', ''), ('s', '')):
        if w.endswith(尾) and len(w) - len(尾) >= 2:
            b = w[:-len(尾)] + 換
            if 尾 in ('ing', 'ed') and b[-1] == b[-2] and (b not in _十一加根 | _十一減根):
                b = b[:-1]
            if b in _十一加根 | _十一減根:
                return b
            if b + 'e' in _十一加根 | _十一減根:
                return b + 'e'
            return b
    return w

def _十一物(ws):
    ws = [w for w in ws if w not in ('more', 'extra', 'additional', 'new', 'another', 'yet')]
    if ws[:1] == ['of']:
        ws = ws[1:]
        if ws[:1] and ws[0] in ('them', 'those', 'these', 'it'):
            return (None, ())
        if ws[:1] and (ws[0] in ('the', 'his', 'her', 'their', 'its', 'my', 'our') or ws[0].endswith("'s")):
            ws = ws[1:]
    停 = _九合停 | {'left', 'now', 'still', 'go', 'away', 'off', 'out', 'up', 'down', 'back', 'altogether', 'total', 'came', 'come', 'joined', 'were', 'got', 'arrived', 'sitting', 'riding', 'living', 'unpacked', 'totally', 'inside'}
    頭, 修 = (None, [])
    for w in ws:
        if w == 'of' and 頭:
            break
        if w in 停 or re.fullmatch('\\d.*', w) or (re.search('(?:ed|en)$', w) and _十一根(w) in _十一加根 | _十一減根):
            break
        if 頭:
            修.append(頭)
        頭 = w
        if w.endswith('s') and (not w.endswith('ss')):
            break
    if 頭 in ('ones', 'one', 'them', 'it'):
        return (None, ())
    return (_單(頭), tuple(修)) if 頭 else (None, ())

def _十一動(c):
    詞 = c.split()
    for i, w in enumerate(詞):
        根 = _十一根(w)
        後 = 詞[i + 1] if i + 1 < len(詞) else ''
        後文 = ' '.join(詞[i + 1:])
        if w == 'left':
            前 = 詞[i - 1] if i else ''
            if re.search('\\b(?:has|have|had|is|are|was|were|be|been|with|still)\\b', ' '.join(詞[:i])) or 後 in ('over', 'with', 'on', 'in', 'at', 'unpacked'):
                continue
            if 前 and re.fullmatch('\\d+|some|them|they|people|children|[a-z]+s', 前):
                return ('減', 'leave')
            continue
        if 根 == 'give' or w in ('handed', 'hands'):
            if re.match('(?:him|her|them|me|us)\\b', 後文) and (not re.search('\\b(?:away|to)\\b', 後文)):
                return ('加入', 'give')
            return ('減', 'give')
        if w in ('borrowed', 'bought', 'sold', 'eaten', 'used', 'taken', 'rented', 'adopted', 'checked') and i and (詞[i - 1] in ('were', 'was', 'are', 'is', 'been')):
            if w == 'checked' and 後 != 'out':
                continue
            return ('減', _十一根(w))
        if w == 'got' and 詞[i + 1:i + 3] == ['rid', 'of']:
            return ('減', 'get rid')
        if 根 == 'take':
            return ('減', 'take') if re.search('\\b(?:out of|from|away|off)\\b', 後文) else (None, None)
        if 根 == 'cut':
            return ('加', 'cut') if re.search('\\bfrom\\b|\\bto put\\b', 後文) else (None, None)
        if 根 == 'get' and 後 == 'off':
            return ('減', 'get off')
        if 根 == 'fly' and 後 != 'away':
            continue
        if 根 == 'let' and 'go' not in 詞[i + 1:i + 4]:
            continue
        if 根 == 'put' and (not re.search('\\b(?:in|into|on)\\b', 後文)):
            continue
        if 根 in _十一減根:
            return ('減', 根)
        if 根 in _十一加根:
            return ('加', 根)
    return (None, None)
_十一非名 = {'Her', 'His', 'Their', 'My', 'Our', 'Its', 'Your', 'By', 'Because', 'As', 'From', 'Since', 'Until', 'Once', 'Some', 'Many', 'All', 'No', 'Not', 'Mrs', 'Mr', 'Ms', 'Dr', 'Halloween', 'Christmas', 'Easter', 'Thanksgiving', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Still', 'Unfortunately', 'Meanwhile', 'Yet', 'But', 'And', 'Only', 'Both', 'Using', 'Having', 'With', 'To', 'Of', 'Over', 'Under', 'Thereafter'}
_十一正推動 = {'sell', 'lose', 'give', 'eat', 'donate', 'throw', 'break', 'drop', 'pop', 'fly', 'leave', 'die', 'get rid', 'buy', 'find', 'receive', 'get', 'join', 'come', 'arrive', 'bake', 'make', 'win', 'collect', 'load', 'add', 'remove', 'delete', 'check'}

def _十一正推可(c, 根, 主, 問群):
    if 根 not in _十一正推動 or re.search('\\bback\\b', c):
        return False
    if re.search('\\b(?:is|are|was|were|been) ([a-z]+ed|[a-z]+en|made|sold|bought|taken)\\b', c) and 根 not in ('buy', 'sell', 'eat', 'check', 'add'):
        return False
    if sum((1 for w in c.split() if _十一根(w) in _十一加根 | _十一減根)) > 1 and (not re.search('\\bgot rid of\\b', c)):
        return False
    詞 = c.split()
    位 = next((i for i, w in enumerate(詞) if _十一根(w) == 根 or (根 == 'get rid' and w == 'got')), None)
    if 位 is None:
        return False
    前 = [w for w in 詞[:位] if w not in ('only', 'then', 'also', 'later', 'just', 'already', 'if', 'and', 'so', 'will', 'would', 'were', 'was', 'are', 'is', 'been', 'have', 'had')]
    主詞 = 前[-1] if 前 else ''
    if not 主詞 or 主詞 in ('he', 'she', 'they', 'it', 'i', 'we') or 主詞 == 主 or re.fullmatch('\\d+', 主詞) or (前 and re.fullmatch('\\d+', 前[0])):
        return True
    if 問群 and re.search('\\b(?:friend|sister|brother|mother|mom|father|dad|cousin)s?$', 主詞):
        return True
    return False

def 單帳反推(q):
    if not _十一開():
        return None
    t = _九數正(_數詞轉(_正(q)))
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t).replace('’', "'")
    t = re.sub("\\s+'s\\b", "'s", t)
    m = re.search('\\beither ([a-z]+) or ([a-z]+)( away)?\\b', t)
    if m and _十一根(m.group(1)) in _十一減根 and (_十一根(m.group(2)) in _十一減根):
        t = t[:m.start()] + m.group(1) + t[m.end():]
    t = re.sub('\\$ ?(\\d+)(?:\\.00)?\\b', '\\1 dollars', t)
    t = re.sub('\\s+([,.?])', '\\1', t)
    句 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?') or any(('?' in x for x in 句[:-1])):
        return None
    if re.search('\\$|\\d\\.\\d', t):
        return None
    問 = 句[-1].rstrip('?').strip()
    陳 = [x.rstrip('.!') for x in 句[:-1]]
    m = re.match('(?:If|When) ([^?]*?), ((?:how|what)\\b.*)$', 問, re.I) or re.match('(.*?), ((?:how|what)\\b.*)$', 問, re.I)
    if m:
        陳.append(m.group(1))
        問 = m.group(2)
    m = re.match('((?:how|what)\\b.*?) if (.+)$', 問, re.I)
    if m:
        陳.append(m.group(2))
        問 = m.group(1)
    if re.match('(?:If|When) ', 問):
        return None
    原陳 = ' . '.join(陳)
    低陳 = 原陳.lower()
    低問 = 問.lower().strip()
    if _十一禁.search(低陳) or re.search('\\b(?:each|per|times|half|percent|average)\\b|%', 低問):
        return None
    名們 = list(dict.fromkeys((w.lower() for w in re.findall('\\b([A-Z][a-z]+)\\b', 原陳 + ' ' + 問) if w not in _六名外 | _十一非名)))
    目標 = 問動 = None
    問物, 問修 = (None, ())
    錢 = False
    差 = None
    問群 = 他人 = False
    問名 = None
    if re.match("what'?s the difference between|what is the difference between", 低問):
        if not (re.search('\\bbefore\\b', 低問) and re.search('\\bafter\\b', 低問)):
            return None
        mm = re.search('number of ((?:[a-z]+ ){0,2}?[a-z]+) (?:before|that|which)', 低問)
        if mm:
            問物, 問修 = _十一物(mm.group(1).split())
        目標 = '差'
    else:
        mm = re.fullmatch("how many more ((?:[a-z\\-']+ ){0,3}?)(?:were|was|are|is) (?:there )?(?:on|in) the [a-z ]+? (before|now) [a-z ]*?than (?:there )?(?:are|were|was|is) (?:there )?(now|before)[a-z ]*", 低問)
        if mm:
            if {mm.group(2), mm.group(3)} != {'before', 'now'}:
                return None
            問物, 問修 = _十一物(mm.group(1).split()) if mm.group(1) else (None, ())
            目標, 差 = ('差', 1 if mm.group(2) == 'before' else -1)
        else:
            if re.search('\\bthan\\b', 低問):
                return None
            mm = re.fullmatch("how (many|much) (?:(more) )?((?:[a-z\\-']+ ){0,3}?)(did|does|do|were|was|had|has|have|is|are|will|would|could|can)\\b ?(.*)", 低問) or re.fullmatch("how (many|much) ()((?:[a-z\\-']+ ){0,2}?)()((?:[a-z]+ )?(?:had|has|have|left|came|joined|arrived|were|got)\\b.*)", 低問)
            if not mm:
                return None
            Xw = mm.group(3).split()
            if mm.group(1) == 'much' and (not Xw) and re.match('(?:[a-z]+ )?weigh\\b', mm.group(5) or ''):
                pass
            elif mm.group(1) == 'much':
                if Xw and Xw != ['money']:
                    return None
                錢 = True
                問物 = 'dollar'
            elif Xw:
                問物, 問修 = _十一物(Xw)
                if 問物 is None:
                    return None
            助 = mm.group(4) or ''
            尾 = mm.group(5) or ''
            if not 助 and re.match('(?:[a-z]+ )?left\\b', 尾):
                return None
            if re.search(_十一起標, 低問) or re.search('\\bbefore\\b', 低問):
                目標 = '起'
            尾詞 = 尾.split()
            for w in 尾詞:
                if w in 名們 or w in ('there', 'he', 'she', 'they', 'it', 'we', 'i', 'you', 'the'):
                    continue
                根 = _十一根(w)
                if 根 in _十一加根 or 根 in _十一減根 or 根 in ('have', 'cost', 'borrow', 'weigh'):
                    問動 = 'have' if 根 == 'weigh' else 根
                    break
            if 問動 is None and 助 in ('were', 'was', 'are', 'is') and (目標 == '起'):
                問動 = 'have'
            現式 = '(?:\\b(?:left|now|in all|in total|total|totaled|altogether)\\b)'
            if 問動 is None and 助 in ('were', 'was', 'are', 'is') and (目標 is None) and re.fullmatch('(?:there )?(?:(?:on|in|at) (?:the|his|her|their) [a-z]+ )?' + 現式 + '(?: [a-z ]+)?', 尾):
                問動, 目標 = ('have', '現')
            if 問動 is None and 助 in ('does', 'do', 'did', 'will', 'would') and re.search('\\b(?:hold|holds|contain|contains)\\b', 尾) and re.search(現式, 尾):
                問動, 目標 = ('have', '現')
            if 問動 is None:
                return None
            if 問動 == 'have' and 目標 is None:
                if 助 not in ('did', 'had') and (not re.match('(?:[a-z]+ )?had\\b', 尾)):
                    if not (助 in ('does', 'do', 'will', 'would', 'is', 'are') and re.search(現式, 尾)):
                        return None
                    目標 = '現'
                else:
                    目標 = '起'
            if 目標 is None and 助 in ('were', 'was', 'are', 'is') and re.fullmatch('(?:there )?left\\b.*', 尾) and (問動 == 'leave'):
                問動, 目標 = ('have', '現')
            前段 = []
            for w in 尾詞:
                if _十一根(w) == 問動:
                    break
                前段.append(w)
            if len([w for w in 前段 if w in 名們]) > 1 or 'and' in 前段:
                return None
            問群 = any((w in ('they', 'we', 'both') for w in 前段))
            問名 = next((w for w in 前段 if w in 名們), None)
    主詞式 = '|'.join(['he', 'she', 'they', 'it', 'we', 'i', 'there'] + 名們)
    原後 = {}

    def _切(s):
        s = re.sub('^(?:later|then|so|finally|also|but)\\b,? ', '', s)
        out = []
        for p in re.split('\\s*[,;]\\s*', s):
            p = p.strip()
            if not p:
                continue
            m = re.match('after (.+?) ((?:%s) (?:still |only |now )?(?:had|has|have|was|were|is|are|got|gets)\\b.*)$' % 主詞式, p)
            if m:
                out += [m.group(1), m.group(2)]
                原後[m.group(1)] = True
                continue
            if p.startswith('after '):
                原後[p[6:]] = True
            m = re.match('(.+?) (?:after|since) ((?:he|she|they|it|we|i) had [a-z]+ .+|[a-z]+ing .+)$', p) if not p.startswith('after ') else None
            if m:
                out += [m.group(2), m.group(1)]
                原後[m.group(2)] = True
                continue
            out.append(re.sub('^after ', '', p))
        res = []
        for p in out:
            部 = re.split(' and (?=(?:then |now |yet |also |so )?(?:he|she|they|it|there|now|then|yet|has|had|have|is|was|were|got|some|another|[a-z]+ed|[a-z]+ing|cut|put|let|sold|ate|gave|threw|took|lost|left|spent|drank|only (?:had|has|have)|still (?:had|has|have)|\\d+ [a-z]+ (?:left|came|joined|arrived|got|were))\\b)', p)
            for x in 部:
                段們 = x.split(' and ')
                合 = [段們[0]]
                for y in 段們[1:]:
                    首 = (y.split() or [''])[0]
                    if _十一根(首) in _十一加根 | _十一減根 and 首 not in ('cut', 'pop', 'drop', 'fly'):
                        合.append(y)
                    else:
                        合[-1] += ' and ' + y
                res += [z.strip() for z in 合 if z.strip()]
        return res
    子 = []
    for s in 陳:
        s = s.lower()
        s = re.sub('\\b(\\d+)((?: [a-z\\-]+){1,3}), (?:and )?(?=\\d+ )', '\\1\\2 and ', s)
        s = re.sub('\\b(\\d+)((?: [a-z\\-]+){1,3}), (?:and )?(?=\\d+ )', '\\1\\2 and ', s)
        子 += _切(s)
    記 = []
    主 = None
    有數主 = set()
    for c in 子:
        c = re.sub('^(?:then|now,|so|later|also|yet|but|and)\\s+', '', c).strip()
        if not c:
            continue
        數們 = []
        for k in re.finditer("\\b(\\d+)\\b((?: [a-z\\-']+){0,5})", c):
            物, 修 = _十一物(k.group(2).split())
            數們.append((Fraction(k.group(1)), 物, 修))
        未 = None if 數們 else re.search("\\b(?:some|a part)\\b(?: more)?((?: [a-z\\-']+){0,4})|\\bmore\\b((?: [a-z\\-']+){0,4})", c)
        if 數們 and re.search('\\bsome\\b|\\ba part of\\b', c):
            return None
        if 未 and (not 記) and re.search('\\b(?:was|were|is|are) [a-z]+ing\\b', c):
            continue
        向, 根 = _十一動(c)
        if not 向 and 記 and (記[-1][0] in ('加', '減', '未加', '未減')) and re.match('(?:some|\\d+)(?: more)?\\b', c) and (未 or len(數們) == 1):
            向, 根 = (記[-1][0][-1], 記[-1][2])
        外買 = bool(根 == 'buy' and 主 and re.search(f"\\bof {主}'s\\b", c))
        if 外買:
            向 = '減'
        if re.search('(?:^|\\bwhile |\\band )(?:his|her|their|my|our|a) (?:friend|friends|sister|brother|mother|mom|father|dad|son|daughter|parents|family|cousin)\\b(?! (?:gave|gives|handed|hands)\\b)', c) and (len(數們) > 1 or 向 in ('加', '減')) and (向 != '加入'):
            他人 = True
        詞 = c.split()
        主詞們 = [w for w in 詞 if w not in ('now', 'then', 'so', 'if', 'later', 'still', 'mr', 'mrs', 'ms', 'dr', 'for', 'halloween')][:1]
        誰 = 主詞們[0] if 主詞們 and 主詞們[0] in 名們 else None
        if 誰 and (數們 or 未) and (not re.search('\\b(?:gave|gives|giveed|handed) (?:him|her)\\b', c)):
            有數主.add(誰)
            if len(有數主) > 1 and (not 外買) and (not re.search('\\b(?:gave|gives|handed) (?:him|her)\\b', c)):
                return None
        態 = bool(數們) and (bool(re.search(_十一態標, c)) and bool(re.search('\\b(?:has|have|had|is|are|was|were|left with|weighs?|weighed)\\b', c)) and (根 in (None, 'leave')) or bool(re.fullmatch('\\d+ [a-z]+ (?:remained|remain|stayed)\\b.*', c)))
        起標 = bool(re.search(_十一起標, c)) or (not 向 and bool(re.search('\\b(?:had|has|have|was|were|weighed)\\b.*\\bbefore (?:beginning|starting)\\b', c)))
        他名 = [w for w in 名們 if w != 誰 and w != 主 and re.search(f"\\b{w}\\b(?!')", c)]
        if not 數們 and (not 未):
            if 向 or 原後.get(c):
                記.append(('隱', [], 根, c))
            continue
        if (態 or not 向 or 起標) and (他名 or (誰 and 主 and (誰 != 主)) or re.match('(?:his|her|their) [a-z]+ (?:now |still )?(?:has|have|had)\\b', c)):
            return None
        if 態 and (not 起標):
            記.append(('態', 數們, None, c))
            continue
        已事 = any((r[0] in ('加', '減', '未加', '未減', '態') for r in 記))
        if 起標 or (not 向 and (not 已事)) or (向 == '加' and (not (未 and 原後.get(c))) and (根 in ('buy', 'find', 'pick', 'collect', 'order', 'catch', 'harvest', 'bake', 'make', 'stock', 'receive', 'put', 'get', 'save', 'grow', 'plant')) and (not 已事) and (not any((r[0] == '起' for r in 記))) and (not re.search('\\b(?:more|another|extra)\\b', c))):
            if any((r[0] == '起' for r in 記)):
                舊 = next((r for r in 記 if r[0] == '起'))
                if not (起標 and 舊[2] in _十一加根 and (舊[1][0][0] is not None)):
                    return None
                記[記.index(舊)] = ('加',) + 舊[1:]
            if 未:
                物, 修 = _十一物((未.group(1) or 未.group(2) or '').split())
                記.append(('起', [(None, 物, 修)], 根, c))
            else:
                記.append(('起', 數們, 根, c))
            主 = 誰 or ('there' if re.match('there\\b', c) else None)
            continue
        if not 向:
            return None
        if 根 == 'put':
            return None
        if 目標 == '現' and (not 外買) and (not _十一正推可(c, 根, 主, 問群)):
            return None
        if 向 == '加' and re.search('\\bfor (?:his|her|their|my|our) (?:friend|friends|sister|brother|mother|mom|father|dad|son|daughter|family|class|teacher)\\b', c):
            return None
        mf = re.search('\\bfrom (?:the|her|his|their|its) ([a-z]+)', c)
        if 向 == '加' and mf and any((r[0] == '起' and re.search(f'\\b{mf.group(1)}\\b', r[3]) for r in 記)):
            return None
        if 外買:
            誰 = 主
        if 誰 and 主 and (主 != 'there') and (誰 != 主) and (向 != '加入'):
            return None
        if 向 == '加入':
            if 誰 and 誰 == 主 or re.match('(?:he|she|they|i|we)\\b', c):
                return None
            else:
                向 = '加'
        if 未:
            物, 修 = _十一物((未.group(1) or 未.group(2) or '').split())
            記.append(('未' + 向, [(None, 物, 修)], 根, c))
        else:
            記.append((向, 數們, 根, c))
    if not 記:
        return None
    X, X修 = (問物, 問修)
    if X is None:
        for 種 in ('態', '起'):
            物們 = [m[1] for r in 記 if r[0] == 種 for m in r[1] if m[1]]
            if 物們:
                X = 物們[0]
                break
    if X is None:
        return None
    if 錢 and (not any((m[1] == 'dollar' for r in 記 for m in r[1]))):
        return None
    for i, r in enumerate(記):
        if r[0] in ('未加', '未減') and r[1][0][1] is not None and (not _十同(r[1][0][1], X)) and 原後.get(r[3]):
            記[i] = ('隱', [], r[2], r[3])
    if not any((m[1] == X for r in 記 for m in r[1])):
        return None
    if 目標 == '差' and (not any((r[0] == '態' for r in 記))):
        return None

    def _合(物, 修, 嚴=False):
        if 物 is None:
            return True
        if not (物 == X if 嚴 else _十同(物, X)):
            return False
        return all((w in 修 for w in X修)) if X修 else True
    起們 = [r for r in 記 if r[0] == '起']
    事 = [r for r in 記 if r[0] != '起']
    今們 = [r for r in 事 if r[0] == '態' and re.search('\\b(?:now|currently)\\b', r[3])]
    if len(今們) == 1:
        事 = [r for r in 事 if r is not 今們[0]] + 今們
    if not 起們:
        if 目標 != '起':
            return None
        起們 = [('起', [(None, X, ())], None, '（沒寫起點：未知）')]
    未數 = 0
    步 = []
    a, b = (Fraction(0), 0)
    解 = 未句 = 隱差 = 起值 = None
    值們 = []
    for 種, 數們, 根, c in 起們 + 事:
        if 種 == '起' and 數們[0][0] is None:
            if 數們[0][1] is not None and (not _合(數們[0][1], 數們[0][2])):
                return None
            未數 += 1
            b = 1
            未句 = ('起', 根, c)
            步.append(f'短句：起點不知道＝u（{c}）')
        elif 種 in ('起', '加', '減', '態'):
            合們 = [m for m in 數們 if _合(m[1], m[2], 種 in ('加', '減'))]
            if not 合們 or (種 in ('加', '減') and len(合們) < len(數們)) or (種 == '態' and len(合們) > 1):
                return None
            n = sum((m[0] for m in 合們))
            if 種 == '起' and len(合們) > 1 and re.search(f'\\b{_十減動}\\b', c) and (os.environ.get('十一起點含減動不合', '1') != '0'):
                return None
            if 種 == '起':
                a = 起值 = n
                步.append(f'短句：起點 {_數字(n)} {X}（{c}）')
            elif 種 == '加':
                a += n
                步.append(f'短句：加 {_數字(n)}（{c}）')
            elif 種 == '減':
                a -= n
                步.append(f'短句：減 {_數字(n)}（{c}）')
            elif b:
                u = (n - a) / b
                if u <= 0 or (u.denominator != 1 and (not 錢)):
                    return None
                解 = u
                步.append(f'短句：現在 {_數字(n)}（{c}）→ 未知數 u＝{_數字(u)}')
                a, b = (n, 0)
            elif a != n:
                if 隱差 is not None or 未數:
                    return None
                隱差 = n - a
                步.append(f'短句：現在 {_數字(n)}（{c}）→ 跟帳差 {_數字(隱差)}（隱含的一次變化）')
                a = n
            else:
                步.append(f'短句：現在 {_數字(n)}（{c}，核對相符）')
        elif 種 in ('未加', '未減'):
            if 未數 or not _合(數們[0][1], 數們[0][2], True):
                return None
            未數 += 1
            b = 1 if 種 == '未加' else -1
            未句 = (種, 根, c)
            步.append(f"短句：{('加' if 種 == '未加' else '減')} 不知道多少＝u（{c}）")
        elif 種 == '隱':
            步.append(f'短句：{c}（花的量沒寫）')
            continue
        值們.append((a, b))
    if b or 未數 > 1 or (未數 == 1 and 解 is None) or (未數 == 0 and 隱差 is None and (目標 not in ('差', '現'))):
        return None
    if any(((aa + bb * 解 if bb else aa) < 0 for aa, bb in 值們)):
        return None
    if 他人 and (not 問群):
        return None
    if 問名 and any((r[0] == '起' and re.match('(?:they|we)\\b|[a-z]+ and [a-z]+\\b', r[3]) for r in 記)):
        return None
    if 目標 == '差':
        起 = 起值 if 起值 is not None else 解 if 未句 and 未句[0] == '起' else None
        if 起 is None:
            return None
        v = (起 - a) * 差 if 差 else abs(起 - a)
        if v <= 0:
            return None
        return _ok(v, 步 + [f'所求：前後差＝{_數字(v)}'])
    if 目標 == '起':
        if not 未句 or 未句[0] != '起':
            return None
        return _ok(解, 步 + [f'所求：起點＝{_數字(解)}'])
    if 目標 == '現':
        if 未數 or 隱差 is not None or (not any((r[0] in ('加', '減') for r in 記))) or (a <= 0) or (X == 'dollar') or 錢:
            return None
        if re.search('\\bleft\\b', 低問) and (not any((r[0] == '減' for r in 記))):
            return None
        if any((r[0] == '起' and len(r[1]) > 1 and any((not _合(m[1], m[2]) for m in r[1])) for r in 記)):
            return None
        if 他人 and (not 問群):
            return None
        return _ok(a, 步 + [f'所求：所有事件之後的 {X}＝{_數字(a)}'])
    if 未句 and 未句[0] == '起':
        if 問動 == 未句[1] or 問動 in ('get', 'receive'):
            return _ok(解, 步 + [f'所求：起點（問句動詞＝起點那件事）＝{_數字(解)}'])
        return None
    if 未句:
        種, 根, c = 未句
        if not (問動 == 根 or re.search(f'\\b{問動}', c) or (問動 == 'add' and 種 == '未加') or (問動 == 'cost' and 種 == '未減') or (問動 in ('get', 'receive') and 種 == '未加' and (根 == 'give'))):
            return None
        return _ok(解, 步 + [f"所求：不知道的那次{('加' if 種 == '未加' else '減')}＝{_數字(解)}"])
    隱們 = [r for r in 記 if r[0] == '隱']
    if not 隱們:
        return None
    if 問動 == 'cost':
        買 = [re.search('\\bbought (?:a|an) ([a-z]+(?: [a-z]+)?)$', r[3]) for r in 隱們]
        if len(隱們) != 1 or not 買[0] or _單(買[0].group(1).split()[-1]) not in {_單(w) for w in 低問.split()}:
            return None
    if 問動 in _十一減根 or 問動 == 'cost':
        v = -隱差
    elif 問動 in _十一加根:
        v = 隱差
    else:
        return None
    if v <= 0 or (v.denominator != 1 and (not 錢)):
        return None
    return _ok(v, 步 + [f"所求：隱含的那次{('減' if 問動 in _十一減根 or 問動 == 'cost' else '加')}＝{_數字(v)}"])
_十一陳 = {'單帳反推': 單帳反推}
_子族.update(_十一陳)
_新子觸發.update({'單帳反推': {'some', ' left', ' now', 'initially', 'originally', 'at first', 'at the start', 'to begin with', 'difference', 'more', 'before', 'currently', 'already', 'weigh'}})
合族['陳述十一族'] = tuple(_十一陳)
族們四 = 族們四 + [('陳述十一族', _合族解('陳述十一族'), '陳述十一族')]

def _十二開():
    return _十一開() and os.environ.get('使用者規則十二') != '0'
_十二人描 = {'woman', 'man', 'girl', 'boy', 'adult', 'child', 'kid', 'lady', 'gentleman', 'teenager', 'senior', 'baby', 'toddler'}
_十二泛 = {'item', 'thing', 'object'}

def _十二屬(x, C):
    x, C = (_單(x.split()[-1]), _單(C.split()[-1]))
    if x == C or C in _十二泛:
        return True
    J = _集合()
    try:
        r = J.屬於(x, C)
        if r and r.get('種') == '答' and (r.get('值') == 1):
            return True
        if x in _十二人描 and C not in _十二人描:
            r2 = J.屬於(C, 'person')
            return bool(r2 and r2.get('種') == '答' and (r2.get('值') == 1))
    except Exception:
        return False
    return False

def 每組多項(q):
    if not _十二開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    if len(_數們(t)) != 3 or re.search('\\d[\\d,]*\\.\\d|\\$|%|\\d/\\d', t):
        return None
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, 問 = _問拆(問)
    if 條:
        句 = 句 + [條.rstrip(',') + '.']
    Q = 問.lower()
    if re.search('\\b(?:each|every|per|left|more|need|needed|remain|after|before|than|average|share|split|buses|bus)\\b', Q):
        return None
    s = ' '.join(句).lower()
    if re.search("\\b(?:but|except|than|left|lost|gave|sold|ate|took|want|wants|don't|do n't|not|equally|same number|share|split|divide|divided|some|seats?)\\b", s):
        return None
    詞 = '[a-z]+(?:-[a-z]+)?'
    物 = f'{詞}(?: {詞})?'
    項 = f'(\\d+) ({物}) and (\\d+) ({物})'
    N = G = None
    m = re.search(f'{項} (?:in|on|at|for|inside) (?:each|every) ({詞}(?: {詞})?)\\b', s)
    if m:
        a, X, b, Y, g = m.groups()

        def _組(片):
            if not 片:
                return None
            ws = 片.group(2).split()
            for w in ws:
                if any((_單(w) == _單(x) for x in g.split())):
                    return (片.group(1), _單(w))
            return None
        前 = re.search(f'\\b(\\d+) ((?:{詞} ){{0,2}}{詞})\\b', s[:m.start()])
        後 = re.search(f'\\bhas (\\d+) ((?:{詞} ){{0,2}}{詞})\\b', s[m.end():])
        if 前:
            N, G = _組(前) or (None, None)
        elif 後:
            N, G = _組(後) or (None, None)
    else:
        m = re.search(f'{項} (?:in|on|at|for|inside) each of (?:his |her |their |the |its )?(\\d+) ({詞}(?: {詞})?)\\b', s)
        if m:
            a, X, b, Y, N, G = m.groups()
            G = G.split()[-1]
    if N is None:
        return None
    X1, Y1 = (_單(X.split()[-1]), _單(Y.split()[-1]))
    if X1 == Y1 or _單(G) in (X1, Y1):
        return None
    k = re.match(f'how many (?:total )?({物})(?: and ({物}))?\\b(.*)$', Q.rstrip('?').strip())
    if not k:
        return None
    A, B, 尾 = (k.group(1), k.group(2), k.group(3))
    _助字 = '(?:do|does|did|are|is|were|was|could|can|will|would|has|have|had|there)'
    A = re.sub(f' {_助字}$', '', A)
    B = re.sub(f' {_助字}$', '', B) if B else B
    if re.match(f'(?:total )?{_助字}\\b', A):
        return None
    A1 = _單(A.split()[-1]) if A.split()[-1] != 'total' else _單(A.split()[0])
    合計 = bool(re.search('\\b(?:total|altogether|in all|all together|combined)\\b', Q))
    if A1 == _單(G):
        return None
    if B:
        B1 = _單(B.split()[-1])
        if {A1, B1} != {X1, Y1}:
            return None
        v, 說 = (_值(N) * (_值(a) + _值(b)), f'{X}＋{Y}')
    elif A1 in (X1, Y1):
        n = a if A1 == X1 else b
        v, 說 = (_值(N) * _值(n), X if A1 == X1 else Y)
    else:
        if not 合計 or not (_十二屬(X1, A1) and _十二屬(Y1, A1)):
            return None
        v, 說 = (_值(N) * (_值(a) + _值(b)), f'{X}＋{Y}（都屬於 {A}）')
    return _ok(v, [f'短句：{N} 個 {_單(G)}', f'短句：每個 {_單(G)} 有 {a} {X} 和 {b} {Y}', f'所求：{N}×（{說}）＝{_數字(v)}'])
_十二容動 = '(?:has|have|had|contains?|contained|holds?|held|comes? with|came with|includes?|included)'

def 容器換算(q):
    if not _十二開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    t = re.sub('\\b([a-z]) - ([a-z])', '\\1-\\2', t, flags=re.I)
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = 句 + ([條.rstrip(',') + '.'] if 條 else [])
    if re.search('\\b(?:half|halves|third|thirds|fourth|fourths|quarter|quarters|fifth|fifths|twice|times|double|triple|percent|fraction|same number|same amount|equally|evenly|divided|split|share|shared|capacity|sets?)\\b|%|/|-(?:half|third|fourth|fifth|quarter)', t, re.I):
        return None
    率們 = {}
    詞 = '[a-z]+(?:-[a-z]+)?'
    留 = []
    for i, s in enumerate(全):
        片們 = re.split(',? and (?=(?:each|every) )', s.rstrip('.'), flags=re.I)
        得 = []
        for 片 in 片們:
            m = re.fullmatch(f'(?:If )?(?:each|every) ({詞}) {_十二容動} (\\d+) ({詞}(?: {詞})?)(?: in it| inside| in them)?', 片.strip(), re.I) or re.fullmatch(f'(?:If )?there (?:are|were) (\\d+) ({詞}(?: {詞})?) in (?:each|every) ({詞})', 片.strip(), re.I) or re.fullmatch(f'(?:If )?({詞}(?: - {詞}| {詞})?) (?:can be (?:purchased|bought)|come|comes|are sold|is sold|are packed|come packed) in ({詞}) of (\\d+)', 片.strip(), re.I)
            if not m:
                break
            if m.re.pattern.startswith('(?:If )?there'):
                K, X, C = (m.group(1), m.group(2), m.group(3))
            elif ' of (\\d+)' in m.re.pattern:
                X, C, K = m.groups()
                X = re.sub(' - ', '-', X)
            else:
                C, K, X = m.groups()
            得.append((_單(C), _值(K), X))
        if 得 and len(得) == len(片們):
            for C, K, X in 得:
                if C in 率們:
                    return None
                率們[C] = (K, X)
        else:
            留.append(s)
    if not 率們 or len({_單(x[1].split()[-1]) for x in 率們.values()}) != 1:
        return None
    X = next(iter(率們.values()))[1]
    Xs = _單(X.split()[-1])
    Ql = Q.lower()
    if any((re.search(f'\\bhow many (?:{詞} )?{C}(?:e?s)?\\b', Ql) for C in 率們)) or re.search('\\beach\\b|\\bper\\b', Ql) or Xs not in {_單(w) for w in re.findall('[a-z]+(?:-[a-z]+)?', Ql)}:
        return None
    剩 = 留
    if os.environ.get('容器換算每件留', '1') != '0' and any((re.search(f"\\b(?:each|every|per) (?:{'|'.join((re.escape(c) for c in 率們))})(?:e?s)?\\b", s, re.I) for s in 留)):
        return None
    換數 = [0]
    換值 = []
    分裝 = [False]

    def 換(m):
        換數[0] += 1
        C = _單(m.group(3))
        n = _值(m.group(1)) * 率們[C][0]
        換值.append(_數字(n))
        if re.search('(?i)\\binto\\s+$', m.string[:m.start()]):
            分裝[0] = True
        return f"{_數字(n)} {m.group(2) or ''}{X}"
    C群 = '|'.join((re.escape(c) for c in 率們))
    新 = [re.sub(f'\\b(\\d+) (more |extra |additional )?({C群})(?:e?s)?(?: of {詞}(?: {詞})?)?\\b', 換, s, flags=re.I) for s in 剩]
    if 分裝[0]:
        return None
    if 換數[0] < 1:
        return None
    if 條 and 全[-1] in 留:
        Q2 = f"If {新.pop().rstrip('.')}, {Q[0].lower()}{Q[1:]}"
    else:
        Q2 = Q
    新 = [re.sub(',? so (he|she|they|it|we|I)\\b', lambda m: '. ' + m.group(1).capitalize(), s) for s in 新]
    q2 = ' '.join(新 + [Q2])
    r = _十二重讀(q2)
    if r is None:
        return None
    過 = ' '.join((str(x) for x in r.get('過程', [])))
    if any((not re.search(f'(?<![\\d.]){re.escape(v)}(?![\\d.])', 過) for v in 換值)) or '【未用' in 過:
        return None
    return _ok(r['value'], [f'短句：每個 {C} 有 {_數字(K)} {X}（容器換算：{C} 數 × 每 {C} ＝ {X}）' for C, (K, X) in 率們.items()] + [f'改寫：{q2[:200]}'] + [x for x in r.get('過程', []) if not str(x).startswith('答：')])

def 每員乘(q):
    if not _十二開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = 句 + ([條.rstrip(',') + '.'] if 條 else [])
    if len(_數們(t)) not in (2, 3) or re.search('\\d[\\d,]*\\.\\d|\\$|%|\\d/\\d', t):
        return None
    詞 = '[a-z]+(?:-[a-z]+)?'
    率 = None
    帳句 = []
    for s in 全:
        m = re.fullmatch(f'(?:(?:If|In the game|In this game|At the start),? )?each ({詞})( left| remaining| still playing)? (?:had|has|have|started with|starts with|got|gets|received|receives) (\\d+) ({詞})\\.?', s, re.I)
        if m:
            if 率:
                return None
            率 = (_單(m.group(1)), bool(m.group(2)), _值(m.group(3)), m.group(4))
        else:
            帳句.append(s)
    if not 率 or len(帳句) != 1:
        return None
    Y率, 留, K, Z = 率
    s = 帳句[0].lower().rstrip('.')
    m = re.fullmatch(f'(?:there (?:were|are) |a group of )(\\d+) ({詞})\\b[^.,]*?(?:,? (?:when|and then|then|but|and) (\\d+) (more )?({詞}) (quit|left|joined|came|arrived|signed off|logged off|joined in)\\b.*)?', s)
    if not m:
        return None
    N, X, M, 更, Y, 動 = m.groups()
    人 = {_單(X), Y率} | ({_單(Y)} if Y else set())
    if len(人) > 1 and (not all((_十二屬(w, 'person') for w in 人))):
        return None
    if M:
        加 = 動 in ('joined', 'came', 'arrived', 'joined in')
        if not 加 and (not 留):
            return None
        if 加 and 留:
            return None
        n = _值(N) + _值(M) if 加 else _值(N) - _值(M)
        if n <= 0:
            return None
        帳說 = f"{N}{('＋' if 加 else '−')}{M}＝{_數字(n)}"
    else:
        if 留:
            return None
        n, 帳說 = (_值(N), N)
    Ql = Q.lower()
    if not re.match(f'how many {re.escape(Z.lower())}\\b.*\\b(?:total|totaled|in total|altogether|in all|combined|together)\\b', Ql) or re.search('\\b(?:each|per|left|lost|more)\\b', Ql):
        return None
    v = n * K
    return _ok(v, [f'短句：人數 {帳說}', f'短句：每個 {Y率} {_數字(K)} {Z}', f'所求：{_數字(n)}×{_數字(K)}＝{_數字(v)}'])
_十二補反 = {'asleep': {'awake'}, 'awake': {'asleep'}, 'broken': {'unbroken', 'good', 'whole'}, 'cracked': {'good', 'uncracked'}, 'scratched': {'good', 'unscratched'}, 'rotten': {'good', 'fresh'}, 'damaged': {'good', 'undamaged'}, 'dead': {'alive', 'living'}, 'absent': {'present'}, 'present': {'absent'}, 'wet': {'dry'}, 'dry': {'wet'}}

def 補集(q):
    if not _十二開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    t = re.sub('\\s+([,.?])', '\\1', t)
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    全 = ' '.join(句 + ([條.rstrip(',') + '.'] if 條 else [])).lower()
    if len(_數們(t)) != 2 or re.search('\\d[\\d,]*\\.\\d|\\$|%|\\d/\\d', t):
        return None
    詞 = '[a-z]+(?:-[a-z]+)?'
    ms = list(re.finditer('\\b\\d+\\b', 全))
    if len(ms) != 2:
        return None
    a, b = ms
    if re.search('\\b(?:each|every|per|times|twice|half|more|another|bought|sold|gave|lost|found|got|left|total|rest|than|some)\\b', 全[a.end():]) or re.search('\\b(?:each|every|per|times|twice|half|than|some)\\b', 全[:a.start()]):
        return None
    前 = re.search(f'^(?:.*?\\b)?(?:had|has|have|bought|found|collected|picked|made|baked|grew|received|there (?:are|were|is)|saw|counted|sent out|invited)\\s*$', 全[:a.start()])
    if not 前:
        return None
    k = re.match(f'((?:{詞} ){{0,2}}?{詞})(?= (?:at|in|on|from|for|but|if|and|of|to)\\b|[,.]|$)', 全[a.end():].strip())
    if not k:
        return None
    X = _單(k.group(1).split()[-1])
    後 = 全[b.end():].strip()
    中 = 全[a.end():b.start()]
    if not re.search('(?:\\.|,|\\bbut|\\bif|\\band)\\s*(?:if |only |then )?$', 中.strip() + ' ') and (not re.search('(?:\\.|,|but|if)\\s*(?:if |only )?$', 中.rstrip())):
        return None
    k2 = re.match(f'(?:of (?:them|those|these|the {詞}(?: {詞})?|his|her|its|their) )?(?:({詞}) )?(?:were|are|was|is|got|have been|had been) (?:a |an |all )?({詞})(?: up| out| off)?\\b(.*)$', 後)
    if not k2:
        return None
    部物, P, 尾 = (k2.group(1), k2.group(2), k2.group(3).strip(' .'))
    if 部物 and _單(部物) != X:
        return None
    if 尾 and (not re.fullmatch('(?:in|at|on|under|inside) (?:the |a )?[a-z ]+', 尾)):
        return None
    Ql = Q.lower().rstrip('?').strip()
    km = re.match(f'how many (?:of (?:them|the {詞}) )?(?:({詞}) )?({詞})\\b(.*)$', Ql)
    if not km:
        return None
    形, 物, 餘 = (km.group(1), km.group(2), km.group(3))
    if 物 in ('are', 'were', 'is', 'was', 'did', 'do', 'does'):
        形, 物, 餘 = (None, X, f' {物}{餘}')
    if _單(物) != X:
        return None
    根 = lambda w: re.sub('(?:ing|ed|en)$', '', w)
    P根 = 根(P)
    否 = re.search("\\bnot\\b|n't\\b", 餘)
    問字 = set(re.findall('[a-z]+', (形 or '') + ' ' + 餘))
    ok = 否 and any((根(w) == P根 for w in 問字)) or (形 and (形 == 'un' + P or 形 in _十二補反.get(P, ()))) or any((w in _十二補反.get(P, ()) or w == 'un' + P for w in 問字))
    if not ok or re.search('\\b(?:total|altogether|in all|left)\\b', 餘):
        return None
    N, M = (_值(a.group(0)), _值(b.group(0)))
    if M >= N:
        return None
    return _ok(N - M, [f'短句：整體 {_數字(N)} {X}', f'短句：其中 {_數字(M)} {P}', f'所求：另一部分（不是 {P}）＝{_數字(N)}−{_數字(M)}＝{_數字(N - M)}'])
_十二減 = {'sold': 'sell', 'sells': 'sell', 'sell': 'sell', 'threw away': 'throw away', 'throws away': 'throw away', 'throw away': 'throw away', 'got rid of': 'get rid of', 'gets rid of': 'get rid of', 'get rid of': 'get rid of', 'gave away': 'give away', 'gives away': 'give away', 'give away': 'give away', 'lost': 'lose', 'loses': 'lose', 'lose': 'lose', 'ate': 'eat', 'eats': 'eat', 'eat': 'eat', 'used': 'use', 'uses': 'use', 'use': 'use', 'donated': 'donate', 'donates': 'donate', 'donate': 'donate', 'graded': 'grade', 'grades': 'grade', 'grade': 'grade', 'deleted': 'delete', 'deletes': 'delete', 'delete': 'delete', 'spent': 'spend', 'spend': 'spend', 'broke': 'break', 'breaks': 'break', 'break': 'break', 'picked': 'pick', 'picks': 'pick', 'pick': 'pick', 'removed': 'remove', 'remove': 'remove', 'took out': 'take out', 'takes out': 'take out', 'take out': 'take out', 'drank': 'drink', 'drinks': 'drink', 'drink': 'drink', 'mailed': 'mail', 'mail': 'mail', 'sent': 'send', 'send': 'send', 'sends': 'send', 'returned': 'return', 'return': 'return'}
_十二加 = {'bought': 'buy', 'buys': 'buy', 'buy': 'buy', 'got': 'get', 'gets': 'get', 'get': 'get', 'found': 'find', 'finds': 'find', 'find': 'find', 'received': 'receive', 'receives': 'receive', 'receive': 'receive', 'made': 'make', 'makes': 'make', 'make': 'make', 'baked': 'bake', 'bakes': 'bake', 'bake': 'bake', 'collected': 'collect', 'collects': 'collect', 'collect': 'collect', 'added': 'add', 'adds': 'add', 'add': 'add', 'put': 'put', 'puts': 'put', 'won': 'win', 'wins': 'win', 'win': 'win', 'were turned in': 'turn in', 'are turned in': 'turn in', 'was turned in': 'turn in', 'picked up': 'pick up', 'picks up': 'pick up'}

def 條件單帳(q):
    if not _十二開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    t = re.sub('\\s+([,.?])', '\\1', t)
    t = re.sub('\\b([A-Za-z]+)\\d+\\b', '\\1x', t)
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    條, Q = _問拆(問)
    文 = ' '.join(句 + ([條.rstrip(',') + '.'] if 條 else []))
    if re.search('\\b(?:each|every|per|times|twice|double|triple|half|than|fewer|less|ratio|same|some|percent|rest|total|equally|evenly|share|split|dollars?|cents?|price|cost|money|wants?|plans?|planned|needs?|if each|instead|either|or|groups?|packages?|boxes|bags|packs?)\\b|\\$|%|/', 文, re.I):
        return None
    文 = re.sub('^(?:If|When) ', '', 文)
    動群 = '|'.join(sorted(set(_十二減) | set(_十二加), key=len, reverse=True))
    子 = [c.strip(' .') for c in re.split(f'\\.\\s+|,\\s*(?:and\\s+|but\\s+|then\\s+)?|\\s+(?:and|but)\\s+(?:then\\s+)?(?=(?:he|she|they|it|[A-Z][a-z]+|another|\\d+|{動群})\\b)|\\s+then\\s+', 文) if c.strip(' .')]
    子 = [re.sub('^(?:if|when|then|later|after that|but)\\s+', '', c, flags=re.I) for c in 子]
    if not 子 or sum((len(_數們(c)) for c in 子)) != len(_數們(文)):
        return None
    詞 = '[a-z]+(?:-[a-z]+)?'
    m0 = re.fullmatch(f'(?:(?:[Tt]he|[Aa]n?) ({詞}(?: {詞})?)|([A-Z][a-z]+(?: [A-Z][a-z]+)?)) (?:had|has|have|bought|collected|made|baked|grew|found|received|prepared|raised) (\\d+) ((?:{詞} ){{0,2}}?{詞})(?: (in|on|at) (?:the |a |his |her |their )?([a-z0-9]+(?: {詞})?))?(?: to (?:grade|read|do|finish|sell|deliver))?', 子[0])
    if not m0:
        return None
    主, 名, N, X, 介, 所 = m0.groups()
    主 = 主 or 名
    X單 = _單(X.split()[-1])
    if 名 and 名 in ('If', 'When', 'There'):
        return None
    帳 = _值(N)
    步 = [f'短句：起點 {N} {X}']
    用過 = False
    前動 = None
    for c in 子[1:]:
        if len(_數們(c)) != 1:
            return None
        if 前動 and re.fullmatch('\\d+(?: (?:yesterday|today|this [a-z]+|last [a-z]+|on [a-z]+|in the [a-z]+))?', c):
            c = f'{前動} {c}'
        if re.search(f'\\b(?:to|for|from) (?:his|her|their|[A-Z][a-z]+)\\b', c) and (not re.search('\\b(?:gave away|threw away|sold)\\b', c)):
            return None
        m = re.fullmatch(f'(?:(?:he|she|they|it|we|I|{re.escape(主)}) )?(?:also |later |only |then )?((?:{動群})) (\\d+)(?: ((?:more |new |old |extra )?(?:of them|of the (?:old |new )?{詞}|{詞})|more|new|old))?(?: (.*))?', c, re.I) or re.fullmatch(f'another (\\d+)()()( {詞})? (were turned in|came in|arrived|were added)', c, re.I)
        if not m:
            return None
        if m.re.pattern.startswith('another'):
            n, 動, 修, 尾 = (_值(m.group(1)), 'turn in', '', '')
            加 = True
        else:
            動字, n, 修, 尾 = (m.group(1).lower(), _值(m.group(2)), (m.group(3) or '').lower(), (m.group(4) or '').lower())
            前動 = 動字
            if 修 in ('yesterday', 'today') and (not 尾):
                修, 尾 = ('', 修)
            加 = 動字 in _十二加
            動 = (_十二加 if 加 else _十二減)[動字]
            if 動 == 'pick' and (not (所 and re.search('garden|tree|field|farm|orchard|patch|bush|vine', 所))):
                return None
            if 動 == 'put' and (not re.search('\\bin (?:the |a )?' + re.escape((所 or '#').split()[-1]), 尾)):
                return None
        物 = re.sub('^(?:(?:more|new|old|extra) )?(?:of them|of the(?: old| new)?)?\\s*', '', 修).strip()
        物 = '' if 物 in ('more', 'new', 'old', 'extra') else 物
        if 物:
            w = 物.split()[0] if 物.split()[0] in ('ones', 'one') else 物.split()[-1]
            if w not in ('ones', 'one') and _單(w) != X單:
                return None
        if 尾 and (not re.fullmatch("(?:that (?:didn't|did not|don't) fit|(?:yesterday|today|this [a-z]+|last [a-z]+|on [a-z]+|in the [a-z]+|from (?:the )?[a-z]+|in (?:the )?(?:bin|box|basket|jar))(?: (?:yesterday|today))?)", 尾)):
            return None
        帳 = 帳 + n if 加 else 帳 - n
        if 帳 < 0:
            return None
        步.append(f"短句：{('加' if 加 else '減')} {_數字(n)}（{c}）→ {_數字(帳)}")
        用過 = True
    if not 用過:
        return None
    Ql = Q.lower().rstrip('?').strip()
    km = re.fullmatch(f'how many(?: ({詞}(?: {詞})?))? (?:would|will|does|do|did|is|are|were) (?:there |it |they |he |she |{re.escape(主.lower())} )?(?:(?:still )?(?:have|has|be)(?: left)?(?: (?:then|now|after that|after today|(?:in|on|at) (?:the |a |his |her |their )?[a-z0-9]+(?: [a-z]+)?))?|(?:have|has) to (?:grade|do|read|finish)|be left(?: in (?:the )?[a-z]+)?|left)', Ql)
    if not km:
        return None
    if km.group(1):
        w = km.group(1).split()[-1]
        if _單(w) != X單 and (not _十二屬(w, X單)) and (not _十二屬(X單, w)):
            return None
    if re.search('\\b(?:altogether|in all|in total)\\b', Ql):
        return None
    if 帳.denominator != 1:
        return None
    return _ok(帳, 步 + [f'所求：{主} 的 {X}（事件後）＝{_數字(帳)}'])
_十二重讀中 = [False]

def _十二重讀(q2, 全路=False):
    if _十二重讀中[0]:
        return None
    import 英文讀解 as _ER
    _十二重讀中[0] = True
    try:
        try:
            r = _ER._解0(q2)
        except Exception:
            r = None
        if not r or r.get('status') != 'ok' or r.get('推測'):
            a = _族試(q2, 2)
            r = a[1] if a else None
        if 全路 and (not r or r.get('status') != 'ok' or r.get('推測')):
            try:
                r = _ER.解(q2)
            except Exception:
                r = None
    finally:
        _十二重讀中[0] = False
    if not r or r.get('status') != 'ok' or r.get('推測') or (r.get('value') is None) or (r['value'] <= 0):
        return None
    if '【未用' in ' '.join((str(x) for x in r.get('過程', []))):
        return None
    return r

def 說法正規重讀(q):
    if not _十二開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    t2 = re.sub('\\ba total of (?=\\d+ [^.?]*?\\d+ [^.?]*?\\band \\d+)', '', t)
    t2 = re.sub('\\b(How (?:many|much)(?: [a-z]+){0,3}?) (?:was|were) ((?:[A-Z][a-z]+|he|she|they|it|you|we)(?: [a-z]+)?) able to (\\w+)', '\\1 did \\2 \\3', t2)
    t2 = re.sub('(?<=[a-z0-9])\\. (?:He|She|They|It) then (?=[a-z])', ' and then ', t2)
    m = re.search('\\b(?:A|The) ([a-z]+) (?:starts|started|begins|began) with\\b', t2)
    if m:
        t2 = re.sub(f'(What (?:is|was) the (?:final|new|total) [a-z]+) in the {m.group(1)}\\?', '\\1?', t2)
    t2 = re.sub(',? and (?:they )?both (?:still )?(?:have|has) (?:some )?[a-z]+(?=\\s*[.?])', '', t2)
    if t2 == t:
        return None
    r = _十二重讀(t2, 全路=True)
    if r is None:
        return None
    return _ok(r['value'], [f'改寫（說法正規）：{t2[:200]}'] + [x for x in r.get('過程', []) if not str(x).startswith('答：')])
_十二序 = {'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12}

def 公倍公因(q):
    if not _十二開():
        return None
    from math import gcd
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    t = re.sub('\\bevery (' + '|'.join(_十二序) + ')\\b', lambda m: f'every {_十二序[m.group(1).lower()]}', t, flags=re.I)
    t = re.sub('\\b(\\d+)(?:st|nd|rd|th)\\b', '\\1', t)
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    if re.search('\\d[\\d,]*\\.\\d|\\$|%|\\d/\\d|\\b\\d+:\\d+', t) or re.search('\\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|week|month|year)s?\\b', t):
        return None
    數 = [m for m in re.finditer('\\b\\d[\\d,]*\\b', t) if not re.match(' (?:grade|graders?)\\b', t[m.end():])]
    vals = [int(m.group(0).replace(',', '')) for m in 數]
    if len(vals) >= 3:
        頭 = [i for i, m in enumerate(數) if vals[i] == len(vals) - 1 and re.match(' (?:of the )?(?:[a-z]+ )?[a-z]+s\\b', t[m.end():]) and (not re.search('\\b(?:of|every|in|by|measuring)\\s*$', t[:m.start()]))]
        if len(頭) == 1:
            del vals[頭[0]]
    if not 2 <= len(vals) <= 3 or min(vals) < 1:
        return None
    Q = 問.lower()
    全 = t.lower()
    import 英文讀解_A1九六 as _96
    if _96.擋公倍(全, Q):
        return None
    小問 = re.search("\\b(?:what is|what's|find) the (?:smallest|least|fewest|minimum|lowest) (?:possible )?(?:total )?(?:number|amount) of (?:each (?:type of |kind of )?)?([a-z]+(?: [a-z]+)?)", Q)
    再問 = re.search('\\b(?:again|together|same time|same day|side by side|meet)\\b', Q) and re.search('^(?:how many|after how many|in how many|after what time|how much time|how long)', Q)
    大問 = re.search("\\b(?:what is|what's|find) the (?:greatest|largest|maximum|biggest|longest|highest|most) (?:possible )?(?:number|length|size|width|amount|tile|square)\\b", Q) or re.search('^what is the (?:greatest|largest|maximum|biggest|longest) ', Q)
    if 小問 and (not 大問):
        x = 小問.group(1).split()[0]
        單位 = {_單(m) for m in re.findall('\\b(?:every|per|each|a|from every|on every) ([a-z]+)\\b', 全)}
        if _單(x) in {'package', 'pack', 'box', 'set', 'group', 'flock', 'container', 'bag', 'case', 'bundle', 'round', 'bowl', 'time', 'trip', 'day', 'table', 'game'} | 單位:
            return None
        if not re.search('\\b(?:same|equal|identical|equally)\\b', 全):
            return None
        if not re.search('\\b(?:packs?|packages?|groups?|flocks?|sets?|boxes|containers?|at a time|on every|in every|every|come with|comes with|cut into)\\b', 全):
            return None
        v = vals[0]
        for x in vals[1:]:
            v = v * x // gcd(v, x)
        return _ok(v, [f"短句：一組（一次）的量 {', '.join(map(str, vals))}", '短句：兩邊要一樣多 → 公倍數', f'所求：最小公倍數＝{v}'])
    if 再問 and (not 大問) and (not 小問):
        if os.environ.get('公倍_同步量義', '1') != '0':
            時間問 = re.search('^(?:(?:after |in )?how many (?:seconds?|minutes?|hours?|days?|weeks?)\\b|after what time|how much time|how long)', Q)
            週期量 = re.search('\\b(?:every \\d+|\\d+ (?:seconds?|minutes?|hours?|days?|weeks?)\\b)', 全)
            if not 時間問 and (not 週期量):
                return None
        if not re.search('\\bevery\\b|\\bcompletes?\\b|\\bin \\d+ (?:seconds|minutes|hours|days)\\b|\\btakes?\\b|\\btakes \\d+', 全):
            return None
        v = vals[0]
        for x in vals[1:]:
            v = v * x // gcd(v, x)
        return _ok(v, [f"短句：週期 {', '.join(map(str, vals))}", '短句：再一次同時 → 公倍數', f'所求：最小公倍數＝{v}'])
    if 大問 and (not 小問):
        if not re.search('\\b(?:identical|identically|same combination|same number|same length|same size|equal|equally|evenly|left over|leftover|without remainder|square|only one type|either|without mixing|same content)', 全):
            return None
        if re.search('\\b(?:how many|each team will|on each team)\\b', Q.split(',')[-1]) and (not Q.startswith('what')):
            return None
        if re.search('\\d+ (?:[a-z]+ )?by \\d+', 全) and (not re.search('\\b(?:tile|square|length|size|side)\\b', Q)):
            return None
        名們 = {w for s in 句 for w in re.findall('\\b([A-Z][a-z]+)\\b', s)} - {'If', 'The', 'A', 'An', 'What', 'How', 'She', 'He', 'They', 'Two', 'Three', 'At', 'In', 'For', 'With', 'To', 'By', 'There', 'This', 'That', 'It', 'Her', 'His', 'Each', 'After', 'On', 'When', 'Mr', 'Mrs', 'Ms', 'Dr', 'Since', 'While', 'But', 'And', 'So', 'Then', 'Their', 'One', 'Both'}
        if len(名們) >= 2 and (not re.search('\\b(?:they|both|together|each other|their)\\b', 全)):
            return None
        v = 0
        for x in vals:
            v = gcd(v, x)
        if v < 1 or (v == min(vals) and len(vals) == 2 and max(vals) % min(vals) and False):
            return None
        return _ok(v, [f"短句：要分成一樣、不剩的量 {', '.join(map(str, vals))}", '短句：分得一樣又不剩 → 公因數', f'所求：最大公因數＝{v}'])
    return None
_十二陳 = {'每組多項': 每組多項, '容器換算': 容器換算, '每員乘': 每員乘, '補集': 補集, '條件單帳': 條件單帳, '說法正規重讀': 說法正規重讀, '公倍公因': 公倍公因}
_子族.update(_十二陳)
_新子觸發.update({'每組多項': {' each '}, '容器換算': {'each ', 'every '}, '每員乘': {'each '}, '補集': {'not ', "n't", ' un', 'awake', 'asleep', 'good ', 'alive', 'dry', 'present', 'absent'}, '條件單帳': {'if ', 'would', ' will ', ' then', ' left'}, '說法正規重讀': {'a total of', 'able to', ' then ', 'both have', 'both still have', 'final'}, '公倍公因': {'smallest', 'least', 'fewest', 'minimum', 'again', 'together', 'same time', 'greatest', 'largest', 'maximum', 'longest', 'biggest'}})
合族['陳述十二族'] = tuple(_十二陳)
族們四 = 族們四 + [('陳述十二族', _合族解('陳述十二族'), '陳述十二族')]

def _十三開():
    return _十二開() and os.environ.get('使用者規則十三') != '0'
_十三動 = '(?:sets? aside|gives? away|gave away|throws? away|threw away|gives|gave|sells|sold|eats|ate|uses|used|divides|divided|splits|loses|lost|keeps|kept|buys|bought|spends|spent|takes|took|shares|shared|donates|donated|removes|removed|adds|added|packs|packed)'
_十三前忌 = {'of', 'than', 'at', 'by', 'is', 'are', 'was', 'were', 'times', 'to', 'from', 'page', 'number', 'grade', 'age', 'aged', 'about', 'for', 'after', 'before', 'until', 'every', 'each', 'per', 'over', 'under', 'or', 'the', 'be', 'been', 'with', 'into', 'only', 'just', 'between'}

def _十三補名(t):
    p = _拆(t)
    if not p:
        return t
    句, 問 = p
    陳 = ' '.join(句)
    if re.search('\\b(?:though|although|except|instead)\\b', 陳):
        return t
    名們, 先動 = ([], set())
    for m in re.finditer('(?<![\\$\\d.,])\\b(\\d[\\d,]*) ((?:[a-z]+ ){0,2}?[a-z]+s(?: of [a-z]+(?: [a-z]+)?)?)(?=[ .,?])', 陳):
        w = m.group(2).split()
        while w and w[-1] in _十三停:
            w.pop()
        if not w or any((x in _十三停 - {'of'} for x in w)) or w[-1] == 'of':
            continue
        名們.append(' '.join(w))
        先動.add((陳[:m.start()].split() or [''])[-1].lower())
    if not 名們 or len({_十三頭(x.split(' of ')[0]) for x in 名們}) != 1 or len(set(名們)) > 2:
        return t
    片 = min(名們, key=len) if len(set(名們)) == 2 and min(名們, key=len) in max(名們, key=len) else 名們[0]
    if len(set(名們)) == 2 and 片 not in max(名們, key=len):
        return t
    頭 = _十三頭(片.split(' of ')[0])
    if 頭 not in {_單(x) for x in re.findall('[a-z]+', 問.lower())}:
        return t

    def 補(m):
        前 = m.group(1)
        if 前.strip(' ,').lower() in _十三前忌 or re.match('[A-Z]', 前.strip(' ,')) or re.match('(?:skipped|missed|failed|lost|forgot|dropped|broke|refused)$', 前.strip(' ,').lower()):
            return m.group(0)
        if 前.strip(' ,').lower() not in 先動 | {'', 'and'}:
            return m.group(0)
        return f'{前}{m.group(2)} {片}'
    新 = re.sub('((?:\\b[a-zA-Z]+ )|(?<![\\d]), )(\\d+(?:,\\d{3})*)(?![\\d,]*(?:\\.\\d| ?%))(?!,\\d)(?!, ?\\d)(?!,? or \\d)(?=[.,?]| (?:in|on|this|that|while|as well|and|last|next|yesterday|today|during)\\b)', 補, 陳)
    if 新 == 陳:
        return t
    return 新 + ' ' + 問
_十三切動 = _十三動[:-1] + '|won|scored|picked|made|baked|came in|came|went|got on|got off|got|joined|arrived|ran|walked|read|found|counted|collected|left|stayed|boarded)'

def _十三切句(t):
    p = _拆(t)
    if not p:
        return t
    句, 問 = p
    新句 = []
    for s in 句:
        m = re.search('(,? but )', s)
        if not m or s.count(' and ') + s.count(' but ') != 1:
            新句.append(s)
            continue
        L, R = (s[:m.start()], s[m.end():].rstrip('.'))
        if not (re.search('\\d', L) and re.search('\\d', R)):
            新句.append(s)
            continue
        主 = re.match('(?:(?:In|On|During|At|By|After|Before) [^,]+, )?([A-Z][a-z]+|He|She|They|he|she|they)\\b', L)
        if 主 and re.match(f'{_十三切動} \\d+(?: of (?:them|those|these))?(?: (?:to|at|in|on|for) [a-z ]+)?$', R) and (主.group(1) not in {'There', 'The', 'A', 'An', 'It', 'This', 'That'}):
            新句 += [L + '.', f'{主.group(1)[0].upper() + 主.group(1)[1:]} {R}.']
            continue
        新句.append(s)
    新 = ' '.join(新句) + ' ' + 問
    return 新 if 新 != ' '.join(句) + ' ' + 問 else t
_十三像動 = _拆層.像動
_十三和句 = _拆層.and句展開

def _十三終態合(t2):
    p = _拆(t2)
    if not p:
        return True
    句, 問 = p
    q = re.match('How (?:many|much) (?:more |fewer )?([a-z]+(?: [a-z]+)?)', 問)
    if not q:
        return True
    X = _十三頭(q.group(1))
    for s in 句:
        for m in re.finditer('\\b(?:has|have|had|owns|keeps) (\\d[\\d,]*) ((?:[a-z]+ ){0,2}?[a-z]+?s?)\\b (?:left|now|remaining)', s):
            if _十三頭(m.group(2)) != X and X not in {_單(w) for w in m.group(2).split()}:
                return False
    return True

def 十三正規重讀(q):
    if not _十三開() or _替人買己物(q.lower()):
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    t = _拆層.斷詞空白(t)
    t0 = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    if re.search('\\d\\.\\d{6,}', t):
        return None
    t2 = _拆層.獨立若句(t)
    t2 = re.sub(f'\\b((?:starts?|started|begins?|began) with|has|had|have) (\\d[\\d,]*) ([a-z]+(?: (?!and\\b|or\\b|but\\b)[a-z]+)??) ({_十三動})(?=(?:\\d|aside|away|half|some|the |all |[a-z]+ more))', '\\1 \\2 \\3, \\4', t2)
    t2 = _十三補名(t2)
    t2 = _十三切句(t2)
    t和前 = t2
    t2 = _十四和分配(t2) if os.environ.get('使用者規則十四') != '0' else _十三和句(t2)
    拆了 = t2 != t和前
    if t2 != t and _十三補名(t2) != t2:
        t2 = _十三補名(t2)
    if t2 == t0 or not _十三終態合(t2):
        return None
    r = _十二重讀(t2, 全路=True)
    if r is None:
        return None
    if 拆了:
        程 = ' '.join((str(x) for x in r.get('過程', []) if not re.search('帳外句|拿掉|改寫|未用|干擾|丟失', str(x))))
        if any((not re.search(f'(?<![\\w.]){re.escape(n)}(?![\\d.])', 程) for n in re.findall('\\d+(?:\\.\\d+)?', t2.replace(',', '')))):
            return None
    return _ok(r['value'], [f'改寫（十三正規）：{t2[:200]}'] + [x for x in r.get('過程', []) if not str(x).startswith('答：')])
_十三錢 = '(?:\\$ ?(\\d[\\d,]*(?:\\.\\d+)?)|(\\d[\\d,]*(?:\\.\\d+)?) (?:dollars?|bucks))'
_十三容 = {'carton', 'box', 'bag', 'pack', 'package', 'bottle', 'can', 'jar', 'cup', 'bowl', 'slice', 'pair', 'basket', 'crate', 'bunch'}
_十三停 = {'about', 'for', 'to', 'in', 'on', 'at', 'from', 'and', 'with', 'of', 'that', 'which', 'each', 'the', 'a', 'an', 'but', 'while', 'if', 'as', 'is', 'was', 'has', 'this', 'his', 'its', 'does', 'plus', 'us', 'yes', 'less', 'times'}

def _十三頭(片):
    w = [x for x in re.findall('[a-z][a-z\\-]*', 片.lower())]
    return _單(w[-1]) if w else None

def 清單計價(q):
    if not _十三開():
        return None
    import collections
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    全 = t
    if re.search('\\b(?:cents?|left|change|remaining|discount|off|tax|tips?|budget|saved|half|twice|times|more than|less than|fewer|percent|average|per|a day|a week|every|each day|each week|each month|another|extra money|refund|return(?:ed)?|owes?|increase[sd]?|decrease[sd]?|raised?|reduced?|sale|instead)\\b|%', 全, re.I):
        return None
    if os.environ.get('英文讀解_六九', '1') != '0' and os.environ.get('英文讀解_六九_非買', '1') != '0' and re.search('\\b(?:spend|spent|pay|paid|cost)\\b', 問) and (re.search('\\b(?:has|owns?|owned|already (?:has|had|have|bought)|read|reads|saw|watched|borrowed|kept|found|received)\\s+(?:[a-z]+\\s+)?\\d', ' '.join(句), re.I) or re.search('\\bpaid for (?:her|his|their|its) own\\b', 全, re.I)):
        return None
    價們, 用 = ([], [])

    def 加價(鍵, m, g1, g2):
        v = m.group(g1) or m.group(g2)
        價們.append((_十三頭(鍵), Fraction(v.replace(',', '')), 鍵))
        用.append(m.span())
    for m in re.finditer(f"\\b[Ee]ach (?:({'|'.join(_十三容)}) of )?([a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:costs?|is|was|sells? for|sold for|is priced at|costs? (?:him|her|them)) {_十三錢}", t):
        加價(m.group(2), m, 3, 4)
    for m in re.finditer(f'\\b([A-Za-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:costs?|sold for|sells? for|were|are|was|is) {_十三錢} (?:each|apiece)\\b', t):
        加價(m.group(1), m, 2, 3)
    for m in re.finditer(f'\\bsells? (?:their |its |his |her |the )?([a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) for {_十三錢}(?: each| apiece)?', t):
        加價(m.group(1), m, 2, 3)
    for m in re.finditer(f'\\b(?:buying|selling) ([a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)(?: from (?:the |a )?[a-z ]+?)? for {_十三錢} (?:each|apiece)\\b', t):
        加價(m.group(1), m, 2, 3)
    for m in re.finditer(f'\\b[Tt]he ([a-z][a-z\\-]*) sold for {_十三錢}(?! each)', t):
        if _單(m.group(1)) == m.group(1).lower():
            加價(m.group(1), m, 2, 3)
    if not 價們:
        return None
    見 = {}
    for 頭, v, 鍵 in 價們:
        if 頭 in 見 and 見[頭] != v:
            return None
        見[頭] = v
    頭價 = 見
    在價 = lambda i: any((a <= i < b for a, b in 用))
    數量 = collections.defaultdict(Fraction)
    for m in re.finditer('(?<![\\$\\d.,])\\b(\\d[\\d,]*(?:\\.\\d+)?)\\b(?! ?%)', t):
        if 在價(m.start()):
            continue
        n = Fraction(m.group(1).replace(',', ''))
        if os.environ.get('英文讀解_六九', '1') != '0' and os.environ.get('英文讀解_六九_巢狀', '1') != '0' and re.search('\\bof\\s*$', t[:m.start()]):
            return None
        w = re.findall('[a-z][a-z\\-]*|[,.?;]', t[m.end():].lower())[:6]
        候 = []
        if len(w) >= 3 and _單(w[0]) in _十三容 and (w[1] == 'of'):
            片 = []
            for x in w[2:]:
                if not re.match('[a-z]', x) or x in _十三停:
                    break
                片.append(x)
            if 片:
                候 = [_單(片[-1])]
        else:
            for x in w[:3]:
                if not re.match('[a-z]', x) or x in _十三停:
                    break
                候.append(_單(x))
        中 = [h for h in 候 if h in 頭價]
        if len(中) != 1:
            return None
        數量[中[0]] += n
    if not 數量 or set(數量) != set(頭價) or sum(數量.values()) < 2:
        return None
    Q = 問
    主 = re.match('How much (?:money )?(?:more (?:money )?)?(?:did|does|do|will|would) ([A-Z][a-z]+)\\b', Q)
    if 主 and 主.group(1) not in {'They', 'We', 'You', 'He', 'She', 'I'}:
        別 = {x for x in re.findall('\\b([A-Z][a-z]+) (?:bought|buys|had|has|ordered|sold|got)\\b', ' '.join(句)) if x not in {'He', 'She', 'They', 'We', 'I', 'It'}}
        if 別 - {主.group(1)}:
            return None
    小 = lambda 頭們: sum((數量[h] * 頭價[h] for h in 頭們))
    m差 = re.search('\\bHow much more (?:money )?did .+? (?:spend|pay) on (?:the )?([a-z][a-z\\- ]*?) than (?:on )?(?:the )?([a-z][a-z\\- ]*?)\\?', Q)
    if m差:
        a, b = (_十三頭(m差.group(1)), _十三頭(m差.group(2)))
        if a not in 數量 or b not in 數量 or a == b or (len(數量) != 2):
            return None
        v = 小([a]) - 小([b])
        if v <= 0:
            return None
        return _ok(v, [f'短句：{h} {_數字(數量[h])} 件 × 單價 {_數字(頭價[h])}' for h in 數量] + [f'所求：{a} 小計 − {b} 小計＝{_數字(v)}'])
    if not re.match('How much (?:money )?(?:did|does|do|will|would) .+? (?:spend|pay|cost|make|earn|get|collect|receive)\\b', Q) and (not re.match('What (?:is|was) the total (?:cost|amount|price)\\b', Q)):
        return None
    if re.search('\\bmore\\b|\\beach\\b|\\bper\\b', Q):
        return None
    頭們 = list(數量)
    m限 = re.search('\\b(?:on|for|from selling|from) (?:the |all the |all |their |his |her )?([a-z][a-z\\- ]*?)(?: in all| altogether| in total| total)?\\?', Q)
    if m限:
        X = _十三頭(m限.group(1))
        if X in 數量:
            頭們 = [X]
        elif not all((_十二屬(h, X) for h in 數量)):
            return None
    v = 小(頭們)
    if v <= 0:
        return None
    return _ok(v, [f'短句：{h} {_數字(數量[h])} 件 × 單價 {_數字(頭價[h])}' for h in 頭們] + [f'所求：合計＝{_數字(v)}'])
_十三缺 = "(?:can not|cannot|can't|could not|couldn't|will not be able to|won't be able to|won't|will not|did not|didn't|do not want to|don't want to|do n't want to|does not want to|doesn't want to|are not able to|were not able to|weren't able to)"

def 缺席扣除(q):
    if not _十三開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    陳 = ' '.join(句)
    總們 = list(re.finditer('\\b(?:invited|invites|invite) (\\d+) ([a-z]+)\\b|\\bThere (?:are|were) (\\d+) ([a-z]+) (?:altogether|in total|in all|in the class|in the school|in (?:his|her|the) class)\\b', 陳))
    缺們 = list(re.finditer(f'\\b(\\d+) (?:of (?:them|the [a-z]+|those)|([a-z]+))? ?{_十三缺} (?:come|go|show up|attend|make it)\\b', 陳))
    if len(總們) != 1 or len(缺們) != 1:
        return None
    m = 總們[0]
    N, X = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
    N, X = (int(N), _單(X.split()[-1]))
    M = int(缺們[0].group(1))
    if 缺們[0].group(2) and _單(缺們[0].group(2)) != X and (not _十二屬(缺們[0].group(2), X)):
        return None
    if not 0 < M < N:
        return None
    用 = {m.span(1) if m.group(1) else m.span(3), 缺們[0].span(1)}
    餘 = []
    for k in re.finditer('\\b(\\d+)\\b(?: ([a-z]+))?', 陳):
        if k.span(1) in 用:
            continue
        if re.search('\\b(?:tenth|birthday|grade)\\b', k.group(2) or ''):
            continue
        名 = k.group(2)
        if 名 and _單(名) != X and (名 not in {'of', 'are', 'were', 'is', 'students', 'people'}) and re.match('[a-z]+s$', 名):
            continue
        餘.append(int(k.group(1)))
    if 餘 and sum(餘) != N:
        return None
    Q = 問.lower()
    if not re.search('^how many [a-z ]*?\\b(?:will be (?:there|at|going|attending|coming|on)|will (?:come|go|attend|be at)|came|come|showed up|attended|went|are going|were there|will there be|can come|can go|are coming|were at)\\b', Q):
        return None
    if re.search('\\b(?:tables?|cupcakes?|seats?|buses|cars?|each|more|left)\\b', Q):
        return None
    if not any((_單(w) == X or _十二屬(w, X) for w in re.findall('[a-z]+', Q.split(' will ')[0].split(' came')[0]))):
        return None
    v = N - M
    return _ok(v, [f'短句：全體／邀請 {N} {X}', f'短句：{M} 不能來（缺席）', f'所求：會到的＝{N} − {M}＝{v}'])
_十三陳 = {'十三正規重讀': 十三正規重讀, '清單計價': 清單計價, '缺席扣除': 缺席扣除}
_子族.update(_十三陳)
_新子觸發.update({'十三正規重讀': {'if ', ' has ', ' had ', ' have ', ' with ', ' and ', ' while ', 'as well', ', '}, '清單計價': {'each', '$', 'dollar', 'dollars', 'apiece'}, '缺席扣除': {'not come', 'not go', 'show up', "n't come", "n't go", 'not be able', 'not attend', 'want to go'}})
合族['陳述十三族'] = tuple(_十三陳)
族們四 = 族們四 + [('陳述十三族', _合族解('陳述十三族'), '陳述十三族')]

def _十四開():
    return _十三開() and os.environ.get('使用者規則十四') != '0'

def _十四重讀(原, 新, 族名, 附=()):
    if not 新 or 新 == 原:
        return None
    r = _十二重讀(新, 全路=True)
    if r is None:
        return None
    程 = ' '.join((str(x) for x in r.get('過程', [])))
    pp = _拆(新)
    問字 = {_單(w) for w in re.findall('[a-z]+', pp[1].lower())} if pp else set()
    for k in re.finditer('(?<![\\w.])(\\d+(?:\\.\\d+)?)(?: ([a-z]+))?', 新.replace(',', '')):
        n, 名 = (k.group(1), k.group(2))
        if 名 and len(名) > 2 and (名 not in {'of', 'more', 'less', 'fewer', 'times', 'each', 'per', 'on', 'in', 'at', 'to', 'for', 'and', 'with', 'from'}) and (_單(名) not in 問字) and (名 not in {'dollars', 'cents'}):
            continue
        n2 = n.rstrip('0').rstrip('.') if '.' in n else n
        if not re.search(f'(?<![\\w.]){re.escape(n2)}(?:\\.0+)?(?![\\d])', 程.replace(',', '')):
            return None
    return _ok(r['value'], [f'改寫（{族名}）：{新[:220]}'] + list(附) + [x for x in r.get('過程', []) if not str(x).startswith('答：')])
_十四非名 = {'The', 'A', 'An', 'On', 'In', 'At', 'That', 'This', 'These', 'Those', 'How', 'What', 'If', 'During', 'After', 'Before', 'Still', 'Because', 'To', 'Each', 'Every', 'There', 'It', 'He', 'She', 'They', 'We', 'I', 'You', 'His', 'Her', 'Their', 'Its', 'Our', 'My', 'Mr', 'Mrs', 'Ms', 'Dr', 'Then', 'When', 'While', 'Yesterday', 'Today', 'Tomorrow', 'Last', 'Next', 'Later', 'First', 'So', 'But', 'And', 'Also', 'Altogether', 'Together', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'One', 'Some', 'All', 'Both', 'Many', 'Most', 'Of', 'For', 'From', 'With', 'By'}

def _十四名們(s):
    return [m.group(1) for m in re.finditer("\\b([A-Z][a-z]+)\\b(?!')", s) if not _句成.不是人名(m.group(1), _十四非名, s, m.start())]

def 他們點名(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    m = re.match('How (?:many|much) ((?:[a-z]+ ){0,3}?[a-z]+) (?:did|do|does|will|would|could|can) they (?:all )?([a-z]+)\\b([^?]*)\\?$', 問)
    m2 = re.match('How (?:many|much) ((?:[a-z]+ ){0,3}?[a-z]+) (?:were|are|was) they able to ([a-z]+)\\b([^?]*)\\?$', 問)
    m = m or m2
    if not m:
        return None
    X, V, 尾 = (m.group(1), _十一根(m.group(2)), m.group(3))
    if V in {'have', 'be', 'need', 'want', 'get'}:
        return None
    新句 = []
    for s in 句:
        if not re.search('\\d', s):
            if re.search('\\band (?:her|his|their) [a-z]+', s):
                return None
            continue
        s = re.sub('^(?:That|This|The same) (?:day|morning|afternoon|evening|night),? ', '', s)
        w = re.match('(.*?\\b([A-Z][a-z]+) ([a-z]+) (\\d+) ((?:[a-z]+ ){0,3}?[a-z]+s)\\b)(?:,)? (?:while|and) ([A-Z][a-z]+) ([a-z]+) (\\d+)( [a-z]+s)?\\.$', s)
        if w and _十一根(w.group(3)) == _十一根(w.group(7)) and (w.group(2) not in _十四非名) and (w.group(6) not in _十四非名):
            新句 += [w.group(1) + '.', f"{w.group(6)} {w.group(7)} {w.group(8)} {(w.group(9) or ' ' + w.group(5)).strip()}."]
        else:
            新句.append(s)
    做者, 全名 = ([], [w for s in 句 for w in _十四名們(s)])
    for s in 新句:
        for k in re.finditer('\\b([A-Z][a-z]+|[Hh]e|[Ss]he) ([a-z]+) (\\d[\\d,]*)\\b', s):
            if _十一根(k.group(2)) != V:
                continue
            if k.group(1).lower() in {'he', 'she'} or k.group(1) in _十四非名:
                return None
            if k.group(1) not in 做者:
                做者.append(k.group(1))
    if len(做者) < 2 or set(全名) - set(做者):
        return None
    if re.search('\\b(?:each|both)\\b', ' '.join(新句), re.I):
        return None
    名串 = ' and '.join(做者) if len(做者) == 2 else ', '.join(做者[:-1]) + ' and ' + 做者[-1]
    新問 = f'How many {X} did {名串} {V}{尾}?'
    return _十四重讀(t, ' '.join(新句) + ' ' + 新問, '他們點名')

def 時長干擾(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    if not re.match('How many [a-z]+', 問) or re.search('\\b(?:minutes?|hours?|seconds?|days?|weeks?|long|time|faster|slower)\\b', 問):
        return None
    留, 附 = ([], [])
    for s in 句:
        if re.match('(?:It|That|This) took (?:(?:him|her|them|us|[A-Z][a-z]+) )?\\d[\\d.]* (?:minutes?|hours?|seconds?)\\b[^.]*\\.$', s) and (not re.search('\\b(?:each|per|every|for every)\\b', s)):
            附 += [f'【未用：干擾】數字 {n}（時長句：{s}）' for n in re.findall('\\d[\\d.]*', s)]
            continue
        留.append(s)
    if not 附 or not 留:
        return None
    return _十四重讀(t, ' '.join(留) + ' ' + 問, '時長干擾', 附)
_十四組織 = 'store|shop|company|school|team|museum|orchard|bakery|restaurant|library|farm|factory|club|office|zoo|theater|theatre|hospital|cafe|café|market|supermarket|mall|bank|hotel|business|firm|airline|stand|shelter|nursery|kitchen|cafeteria|gym|center|centre'
_十四人群 = '\\b(?:friends|people|children|kids|students|players|employees|workers|customers|girls|boys|men|women|members|family|families|parents|guests|volunteers|teachers|managers|farmers|visitors|fans|adults|campers|scouts|siblings|brothers|sisters|we|us|our|you|I)\\b'

def 組織代詞(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    m = re.match(f"(?:(?:So far|Today|Yesterday|Last [a-z]+|This [a-z]+),? )?(?:(?:A|An|The) (?:[a-z\\-]+ ){{0,2}}({_十四組織})|([A-Z][a-z]+)'s (?:[a-z\\-]+ ){{0,2}}({_十四組織})|The ([A-Z][a-z]+s))\\b", 句[0], re.I)
    if not m:
        return None
    if m.group(4):
        組, 複 = (f'the {m.group(4)}', True)
        主人 = set()
    else:
        組, 複 = (f'the {(m.group(1) or m.group(3)).lower()}', False)
        主人 = {m.group(2)} if m.group(2) else set()
    全 = ' '.join(句) + ' ' + 問
    if not re.search('\\b(?:they|them|their)\\b', 問, re.I) or re.search(_十四人群, 全):
        return None
    if re.search('\\b(?:they|their)\\b', ' '.join(句), re.I):
        return None
    if set(_十四名們(全)) - 主人 - ({m.group(4)} if m.group(4) else set()):
        return None
    if re.search('\\b(?:each|every)\\s+(?:of\\s+)?(?:them|they)\\b|\\bthey each\\b|\\bboth\\b', 全, re.I):
        return None

    def 換(s):
        if not 複:
            s = re.sub('\\b(do|Do) they\\b', lambda k: ('does' if k.group(1) == 'do' else 'Does') + f' {組}', s)
            s = re.sub('\\b(are|were|have) they\\b', lambda k: {'are': 'is', 'were': 'was', 'have': 'has'}[k.group(1)] + f' {組}', s)
            s = re.sub('(?<!did )(?<!does )(?<!would )(?<!will )(?<!could )(?<!can )(?<!should )(?<!might )\\b[Tt]hey (are|were|have|do|want|need|sell|make|use|buy|get|charge|serve)\\b', lambda k: f'{組} ' + {'are': 'is', 'were': 'was', 'have': 'has', 'do': 'does', 'want': 'wants', 'need': 'needs', 'sell': 'sells', 'make': 'makes', 'use': 'uses', 'buy': 'buys', 'get': 'gets', 'charge': 'charges', 'serve': 'serves'}[k.group(1)], s)
        s = re.sub('\\b[Tt]hey\\b', 組, s)
        s = re.sub('\\b[Tt]heir\\b', f"{組}'s", s)
        s = re.sub('(^|[.?!] )the ', lambda k: k.group(1) + 'The ', s)
        return s
    新句 = [換(s) for s in 句]
    新問 = 換(問)
    新問 = 新問[0].upper() + 新問[1:]
    return _十四重讀(t, ' '.join(新句) + ' ' + 新問, '組織代詞')

def 若句事實(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    m = re.match('If (.+?), ((?:how|what|then how)\\b.*\\?)$', 問, re.I)
    if not m:
        return None
    C, Q = (m.group(1).strip(), m.group(2))
    Q = re.sub('^then ', '', Q, flags=re.I)
    if re.search('\\b(?:they|their|we)\\b', Q, re.I) and re.search(',? and [A-Z]', C):
        return None
    if not re.search('\\d', C) or re.search("\\b(?:same|equal|equally|evenly|were to|wanted to|wants to|wishes|wish|plans?|planned|trying|tries|needs?|rate|ratio|each|every|per|remains|put|puts|placed|filled|has to|have to|had to|supposed|not|before|after|left with|initially|allowed|allows?|may|might|can|could|a week|a day|a month|a year)\\b|n't|%", C, re.I) or re.search('%|\\bpercent\\b|\\bper\\b|\\btimes\\b|\\bless\\b|\\bmore than\\b|\\bspeed\\b', ' '.join(句), re.I):
        return None
    主 = re.match("((?:[A-Z][a-z]+(?:'s [a-z]+)?|he|she|they|it|we|you|i|the [a-z]+)) ", C)
    子 = []
    for k, part in enumerate(re.split(',? and (?=(?:[A-Za-z]+ )?(?:[a-z]+ed|had|has|have|was|were|is|are|sold|bought|gave|got|made|took|ate|found|lost|spent|used|put|brought|left|won|read|drank|caught|grew|came)\\b|\\d)', C)):
        part = part.strip()
        if not part:
            return None
        if k and re.match('(?:[a-z]+ed|had|has|have|sold|bought|gave|got|made|took|ate|found|lost|spent|used|put|brought|left|won|read|drank|caught|grew|came)\\b', part):
            if not 主:
                return None
            part = 主.group(1) + ' ' + part
        子.append(part[0].upper() + part[1:] + '.')
    新 = ' '.join(句) + ' ' + ' '.join(子) + ' ' + Q[0].upper() + Q[1:]
    return _十四重讀(t, 新, '若句事實')
_十四錢 = '(?:\\$ ?(\\d[\\d,]*(?:\\.\\d+)?)|(\\d[\\d,]*(?:\\.\\d+)?) (?:dollars?|bucks|cents?))'

def _十四值(m, g1, g2):
    v = m.group(g1) or m.group(g2)
    x = Fraction(v.replace(',', ''))
    return x / 100 if re.search('\\bcents?\\b', m.group(0)) else x

def _十四位(w):
    if not w:
        return None
    w = w.strip().lower().split(' of ')[0]
    w = re.sub("'s$", '', w)
    return _單(w.split()[-1]) if w.split() else None

def 率帳(q):
    if not _十四開():
        return None
    import math
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    t = re.sub('(?<=[a-z])\\.(?=If\\b)', '. ', t)
    t = re.sub('\\b([a-z]) - ([a-z])', '\\1-\\2', t)
    p = _拆(t)
    if not p:
        if t.count('?') != 1 or not t.endswith('?') or re.search('[.!] ', t):
            return None
        p = ([], t)
    句, 問 = p
    條 = None
    m = re.match('(?:If|When) (.+?),? (?:then )?((?:how|what)\\b.*\\?)$', 問, re.I)
    if m:
        條, 問 = (m.group(1), m.group(2)[0].upper() + m.group(2)[1:])
    elif not 句:
        m = re.match('(.+?), ((?:how|what)\\b.*\\?)$', 問)
        if not m:
            return None
        句, 問 = ([m.group(1)], m.group(2)[0].upper() + m.group(2)[1:])
    子句 = []
    for s in 句 + ([條] if 條 else []):
        片 = [x.strip(' .') for x in re.split(',? and ', s) if x.strip(' .')]
        if len(片) > 1 and all((re.search('\\d|all but', x) for x in 片)):
            子句 += 片
        else:
            子句.append(s.strip(' .'))
    率 = []
    量 = []
    求件 = []
    全但 = None
    for c in 子句:
        c = re.sub('^If ', '', c)
        c = re.sub('^(?:While|During|At|In|On|For|After|Before|Last|This|Yesterday|Today)\\b[^,\\d]*, ', '', c)
        數們 = re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', c)
        吃 = 0
        k = re.search('\\b[Ii]t takes (\\d[\\d.]*) ([a-z]+(?: of [a-z]+)?) to (?:make|bake|build|sew) (?:a|an|one|each|1) ([a-z\\-]+)\\b(?: and (\\d[\\d.]*) ([a-z]+) for (?:a|an|one|each) ([a-z\\-]+))?', c)
        if k:
            率.append((_十四位(k.group(2).split(' of ')[0]), _十四位(k.group(3)), Fraction(k.group(1)), f'做 1 {k.group(3)} 要 {k.group(1)} {k.group(2)}'))
            吃 += 1
            if k.group(4):
                率.append((_十四位(k.group(5)), _十四位(k.group(6)), Fraction(k.group(4)), f'做 1 {k.group(6)} 要 {k.group(4)} {k.group(5)}'))
                吃 += 1
        if not k and 率 and 率[-1][3].startswith('做 1'):
            k = re.fullmatch('(\\d[\\d.]*) ([a-z]+) for (?:a|an|one|each) ([a-z\\-]+)', c)
            if k:
                率.append((_十四位(k.group(2)), _十四位(k.group(3)), Fraction(k.group(1)), f'做 1 {k.group(3)} 要 {k.group(1)} {k.group(2)}'))
                吃 += 1
        if not k and 求件 and 求件[-1][2]:
            k = re.fullmatch('(\\d+) ((?:[a-z\\-]+ ){0,2}[a-z\\-]+)', c)
            if k:
                求件.append((_十四位(k.group(2)), Fraction(k.group(1)), True))
                吃 += 1
        if not k:
            k = re.search('\\b(?:squeeze[sd]?|put|puts|pack(?:s|ed)?|fit(?:s)?) (\\d+) ([a-z\\-]+) (?:into|in) (?:a|an|one|each) ([a-z\\-]+)$', c)
            if k:
                率.append((_十四位(k.group(2)), _十四位(k.group(3)), Fraction(k.group(1)), f'每個 {k.group(3)} 裝 {k.group(1)} {k.group(2)}'))
                吃 += 1
        if not k:
            k = re.fullmatch('[Ee]ach ([a-z\\-]+)(?: came with [a-z ]+ and)? (?:had|has|contained|contains|held|holds) (\\d+) ([a-z\\-]+)', c)
            if k:
                率.append((_十四位(k.group(3)), _十四位(k.group(1)), Fraction(k.group(2)), f'每個 {k.group(1)} 有 {k.group(2)} {k.group(3)}'))
                吃 += 1
        if not k:
            k = re.search('\\b((?:[a-z\\-]+ ){0,2}[a-z\\-]+) (?:can|could) be (?:purchased|bought|sold) in (packages|packs|boxes|bags) of (\\d+)$', c, re.I)
            if k:
                率.append((_十四位(k.group(1)), _十四位(k.group(2)), Fraction(k.group(3)), f'每個 {k.group(2)} {k.group(3)} 個 {k.group(1)}'))
                吃 += 1
        if not k:
            k = re.search('\\beach ([a-z]+),? (?:you|he|she|they|I|we) gets? (\\d+) ([a-z]+)', c)
            if k:
                率.append((_十四位(k.group(3)), _十四位(k.group(1)), Fraction(k.group(2)), f'每個 {k.group(1)} 得 {k.group(2)} {k.group(3)}'))
                吃 += 1
        if not k:
            k = re.search(f'{_十四錢} for (\\d+) ([a-z\\-]+(?: of [a-z]+)?)$', c)
            if k and k.group(3) not in {'0', '1'}:
                率.append(('$', _十四位(k.group(4)), _十四值(k, 1, 2) / int(k.group(3)), f'{k.group(3)} {k.group(4)} 共 {_數字(_十四值(k, 1, 2))} 元'))
                吃 += 2
            else:
                k = None
        if not k:
            k = re.search('\\bcosts? (\\d+) ([a-z]+) for (?:each|a|an|one) ([a-z\\-]+)', c)
            if k:
                率.append((_十四位(k.group(2)), _十四位(k.group(3)), Fraction(k.group(1)), f'每個 {k.group(3)} 要 {k.group(1)} {k.group(2)}'))
                吃 += 1
        if not k:
            k = re.search('\\b(?:needs?|needed|uses?|used) (\\d[\\d.]*) ([a-z]+)(?: of [a-z]+)? to (?:make|bake|build) (\\d+|a|an|one) ([a-z\\- ]+?)(?: of [a-z]+)?$', c)
            if k:
                K = 1 if not k.group(3)[0].isdigit() else int(k.group(3))
                率.append((_十四位(k.group(2)), _十四位(k.group(4)), Fraction(k.group(1)) / K, f'做 {K} {k.group(4)} 要 {k.group(1)} {k.group(2)}'))
                吃 += 1 + (1 if k.group(3)[0].isdigit() else 0)
        if not k:
            k = re.search('\\beach ([a-z\\-]+) takes (\\d[\\d.]*) ([a-z]+)\\b', c)
            if k:
                率.append((_十四位(k.group(3)), _十四位(k.group(1)), Fraction(k.group(2)), f'每個 {k.group(1)} 要 {k.group(2)} {k.group(3)}'))
                吃 += 1
        if not k:
            k = re.search(f'\\b(?:get|buy|bought|purchased|sells?|selling)? ?(\\d+) ((?:[a-z\\-]+ ){{0,2}}?[a-z\\-]+?s?)(?: of [a-z ]+)? (?:for|cost|costs|were|was|are|is) {_十四錢}(?! each| apiece| per| a | an )', c)
            if k and k.group(1) not in {'0', '1'}:
                率.append(('$', _十四位(k.group(2)), _十四值(k, 3, 4) / int(k.group(1)), f'{k.group(1)} {k.group(2)} 共 {_數字(_十四值(k, 3, 4))} 元'))
                吃 += 2
            elif k:
                k = None
        if not k:
            k = re.search(f'\\bselling (?:them|([a-z]+)) (\\d+) for {_十四錢}', c)
            if k:
                率.append(('$', _十四位(k.group(1)) if k.group(1) else None, _十四值(k, 3, 4) / int(k.group(2)), f'{k.group(2)} 個 {_數字(_十四值(k, 3, 4))} 元'))
                吃 += 2
        if not k:
            k = re.search(f'\\b(?:[Ee]ach|[Oo]ne|[Aa]n?) ((?:[a-z\\-]+ ){{0,2}}?[a-z\\-]+)(?: in (?:a|the) [a-z]+)? (?:costs?|is|was) {_十四錢}$', c)
            if k:
                率.append(('$', _十四位(k.group(1)), _十四值(k, 2, 3), f'每個 {k.group(1)} {_數字(_十四值(k, 2, 3))} 元'))
                吃 += 1
        if not k:
            k = re.search('\\beach ([a-z]+) gets? (\\d+) ([^\\s,.?]+)', c)
            if k:
                率.append((_十四位(k.group(3)), _十四位(k.group(1)), Fraction(k.group(2)), f'每個 {k.group(1)} 得 {k.group(2)} {k.group(3)}'))
                吃 += 1
        if not k:
            k = re.search('\\beach ([a-z]+)(?: [a-z]+ed)? gives (?:you|him|her|them) (\\d+) ([a-z]+)', c)
            if k:
                率.append((_十四位(k.group(3)), _十四位(k.group(1)), Fraction(k.group(2)), f'每個 {k.group(1)} 給 {k.group(2)} {k.group(3)}'))
                吃 += 1
        if re.search('\\b[A-Z][a-z]+ and [A-Z][a-z]+ (?:want|wanted|decided|plan)', c):
            return None
        for k2 in re.finditer('\\bamong (\\d+) ([a-z]+)', c):
            量.append((_十四位(k2.group(2)), Fraction(k2.group(1)), f'{k2.group(1)} {k2.group(2)}'))
            吃 += 1
        k2 = re.search('\\ball but (\\d+)', c)
        if k2:
            全但 = Fraction(k2.group(1))
            吃 += 1
        if 吃 < len(數們):
            k3 = re.fullmatch(f"(?:All together |Altogether )?(?:[A-Z][a-z]+|mom|dad|[a-z]+'s [a-z]+|[Hh]e|[Ss]he|I|[Yy]ou|[Tt]hey|(?:[Aa]|[Aa]n|[Tt]he) [a-z ]+?) (?:has|had|have|received|bought|buys|got|saved up|used|filled up|filled) (?:a total of )?(\\d[\\d,]*(?:\\.\\d+)?) ((?:[a-z\\-]+ ){{0,2}}?[a-z\\-]+)(?: total| in total| of [a-z ]+?| in [a-z ]+| to [a-z ].*)?", c)
            k4 = re.fullmatch(f'(?:[A-Z][a-z]+|[Hh]e|[Ss]he|I|[Yy]ou|[Tt]hey) (?:has|had|have) {_十四錢}(?: to [a-z ]+)?', c)
            k5 = re.fullmatch(f'(?:[A-Z][a-z]+|[Hh]e|[Ss]he|I|[Yy]ou|[Tt]hey|(?:a|the) [a-z ]+?) (?:wanted|wants|needed|needs|decided) to (?:buy|make|get) (\\d+) ((?:[a-z\\-]+ ){{0,2}}?[a-z\\-]+)(?: and (\\d+) ([a-z\\-]+))?', c, re.I)
            k6 = re.fullmatch(f'(?:[A-Z][a-z]+|[Hh]e|[Ss]he|I|[Yy]ou|[Tt]hey|(?:a|the) [a-z ]+?) (?:wanted|wants|needed|needs) (\\d+) ((?:[a-z\\-]+ ){{0,2}}?[a-z\\-]+)(?: and (\\d+) ([a-z\\-]+))?', c, re.I)
            k7 = re.fullmatch(f'(?:[A-Z][a-z]+|[Hh]e|[Ss]he|I|[Yy]ou|[Tt]hey|(?:A|An|The) [a-z ]+?) (?:ended up )?(?:sold|selling|sells) (\\d+) ((?:[a-z\\-]+ ){{0,2}}[a-z\\-]+)', c)
            if not k7:
                k7 = re.fullmatch(f'(?:[A-Z][a-z]+|[Hh]e|[Ss]he|I|[Yy]ou|[Tt]hey) (?:bought|buys) (\\d+) ((?:[a-z\\-]+ ){{0,2}}[a-z\\-]+)', c) if re.search('\\b[Ee]ach [a-z\\-]+ (?:came with|had|has|contained|cost|costs)\\b', ' '.join(子句)) else None
            if k4 and 吃 == 0 and (len(數們) == 1):
                量.append(('$', _十四值(k4, 1, 2), '有 ' + k4.group(0)))
                吃 += 1
            elif (k5 or k6 or k7) and 吃 == 0:
                kk = k5 or k6 or k7
                求件.append((_十四位(kk.group(2)), Fraction(kk.group(1)), True))
                吃 += 1
                if kk.re.groups >= 4 and kk.group(3):
                    求件.append((_十四位(kk.group(4)), Fraction(kk.group(3)), True))
                    吃 += 1
            elif k3 and 吃 == 0 and (len(數們) == 1):
                量.append((_十四位(k3.group(2)), Fraction(k3.group(1).replace(',', '')), '有 ' + k3.group(0)))
                吃 += 1
        if 吃 != len(數們):
            return None
    Q = 問
    qm = re.search(f'\\bwith {_十四錢}\\??$|\\bwith (\\d[\\d,]*(?:\\.\\d+)?) ([a-z]+)(?: of [a-z]+)?\\?$', Q)
    if qm:
        if qm.group(1) or qm.group(2):
            量.append(('$', _十四值(qm, 1, 2), '問句 ' + qm.group(0)))
        else:
            量.append((_十四位(qm.group(4)), Fraction(qm.group(3).replace(',', '')), '問句 ' + qm.group(0)))
    qn = re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', Q)
    if len(qn) > (1 if qm else 0):
        k8 = re.search('\\b(?:buy|cost|for) (\\d+) ([a-z\\-]+(?: [a-z\\-]+)?)\\b|\\bwould (\\d+) ([a-z\\-]+(?: [a-z\\-]+)?) cost', Q)
        if not k8 or len(qn) != 1 + (1 if qm else 0):
            return None
        求件.append((_十四位(k8.group(2) or k8.group(4)), Fraction(k8.group(1) or k8.group(3)), True))
    if not 率:
        return None
    步 = [f'率帳：{x[3]}' for x in 率] + [f'量帳：{x[2]}' for x in 量]
    m1 = re.match("How many (?:entire |whole |full |complete )?([a-z\\-]+(?: [a-z\\-]+)?)(?: of [A-Za-z'\\-]+(?: [a-z]+)?)? (?:can|could) (?:be made|you|he|she|they|I|we|[A-Z][a-z]+)", Q) or re.match('(?:About|Approximately) how many ([a-z\\-]+(?: [a-z\\-]+)?) (?:can|could) ', Q) or re.match('How many() (?:can|could) (?:you|he|she|they|I|we|[A-Z][a-z]+) (?:buy|get|make)\\?$', Q)
    if m1 and len(率) == 1 and (len(量) == 1) and (not 求件) and (全但 is None):
        A, B, v, _ = 率[0]
        if m1.group(1) and _十四位(m1.group(1)) != B or 量[0][0] != A or B is None:
            return None
        n = 量[0][1] / v
        if n.denominator != 1:
            n2 = Fraction(math.floor(n))
            if n2 <= 0:
                return None
            return _ok(n2, 步 + [f'所求：{_數字(量[0][1])} ÷ {_數字(v) or v} ＝ {float(n):.4g} → 可數物捨去【捨去餘數】＝ {_數字(n2)}'])
        if n <= 0:
            return None
        return _ok(n, 步 + [f'所求：{_數字(量[0][1])} ÷ {_數字(v) or v} ＝ {_數字(n)}'])
    m2 = re.match('How much (?:money )?(?:would|will|does|did|should) (?:it|[a-z ]+?) (?:cost|need|have to pay|pay|spend|have earned|have made|earn|make)\\b', Q) or re.match('How much would \\d+ [a-z\\- ]+ cost', Q)
    if m2 and (not 求件) and 量 and all((x[0] != '$' for x in 量)) and 條 and all((x[2].startswith('有 ') and re.search('\\b(?:bought|got)\\b', x[2]) for x in 量)):
        求件 = [(x[0], x[1], True) for x in 量]
        量 = []
    if m2 and 求件 and all((a == '$' for a, _, _, _ in 率)) and (not 量) and (全但 is None):
        總, 用率 = (Fraction(0), set())
        for B, n, _ in 求件:
            v = [x for x in 率 if x[1] == B or x[1] is None]
            if len(v) != 1:
                return None
            用率.add(v[0][3])
            總 += n * v[0][2]
        if 總 <= 0 or len(用率) != len(率):
            return None
        return _ok(總, 步 + [f'所求：Σ 件數 × 單價 ＝ {_數字(總) or float(總)}'])
    m6 = re.match('How many ([a-z\\-]+)(?: of [a-z]+)? (?:did|does|will|would) (?:you|he|she|they|I|we|[A-Z][a-z]+) (?:buy|pack|get|have|put)(?: in all| total| in total| altogether)?\\?$', Q)
    if m6 and len(率) == 1 and (率[0][0] == _十四位(m6.group(1))) and (全但 is None):
        A, B, v, _ = 率[0]
        件 = [(b, n) for b, n, _ in 求件] + [(x[0], x[1]) for x in 量]
        if 件 and all((b == B for b, _ in 件)):
            n = sum((x for _, x in 件))
            return _ok(n * v, 步 + [f'所求：{_數字(n)} 個 {B} × 每個 {_數字(v)} {A} ＝ {_數字(n * v)}'])
    m7 = re.match('How many ([a-z\\-]+) (?:did|does|will|would) (?:you|he|she|they|I|we|[A-Z][a-z]+) (?:play|have|need|fill|use|make)\\?$', Q)
    if m7 and len(率) == 1 and (率[0][1] == _十四位(m7.group(1))) and (len(量) == 1) and (量[0][0] == 率[0][0]) and (not 求件) and (全但 is None):
        A, B, v, _ = 率[0]
        n = 量[0][1] / v
        if n.denominator == 1 and n > 0:
            return _ok(n, 步 + [f'所求：{_數字(量[0][1])} {A} ÷ 每個 {B} {_數字(v)} ＝ {_數字(n)}'])
        return None
    m3 = re.match('How many ([a-z]+)(?: of [a-z]+)? (?:would|will|does|do|did) (?:you|he|she|they|I|we|[A-Z][a-z]+) need', Q)
    if m3 and 求件 and (not 量) and (全但 is None):
        A = _十四位(m3.group(1))
        總 = Fraction(0)
        for B, n, _ in 求件:
            v = [x for x in 率 if x[1] == B and x[0] == A]
            if len(v) != 1:
                return None
            總 += n * v[0][2]
        if 總 <= 0 or len(求件) != len(率):
            return None
        return _ok(總, 步 + [f'所求：Σ 件數 × 每件用量 ＝ {_數字(總)}'])
    m4 = re.match('How many ([^\\s]+) (?:would|will|does|did) (?:you|he|she|they|I|we|[A-Za-z]+) (?:have|earn|get|make)\\b', Q) or re.match('How many ([^\\s]+) (?:[A-Za-z]+ )?(?:would|will) (?:have|earn|get)\\b', Q)
    if m4 and len(率) == 1 and (not 求件):
        A, B, v, _ = 率[0]
        if A not in {_十四位(m4.group(1)), None} and _十四位(m4.group(1)) != A:
            return None
        份 = [x for x in 量 if x[0] == B] if 全但 is None else []
        if 全但 is not None:
            總 = [x for x in 量 if x[0] == B]
            if len(總) != 1 or 全但 >= 總[0][1]:
                return None
            n = 總[0][1] - 全但
            步.append(f'all but {_數字(全但)}：{_數字(總[0][1])} − {_數字(全但)} ＝ {_數字(n)} 個 {B}')
        elif len(份) == 1 and len(量) == 1:
            n = 份[0][1]
        else:
            return None
        return _ok(n * v, 步 + [f'所求：{_數字(n)} × {_數字(v)} ＝ {_數字(n * v)}'])
    m5 = re.match('How much money (?:would|will|did) (?:you|he|she|they|[A-Z][a-z]+) (?:have )?(?:made|make|earned|earn)\\b', Q)
    if m5 and len(率) == 1 and (率[0][0] == '$') and (全但 is not None):
        總 = [x for x in 量 if x[0] == 率[0][1]]
        if len(總) != 1 or 全但 >= 總[0][1]:
            return None
        n = 總[0][1] - 全但
        return _ok(n * 率[0][2], 步 + [f'all but {_數字(全但)}：{_數字(總[0][1])} − {_數字(全但)} ＝ {_數字(n)}', f'所求：{_數字(n)} × {_數字(率[0][2])} ＝ {_數字(n * 率[0][2])}'])
    return None

def 十四說法正規(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', q).strip()
    t2 = re.sub(',? and ((?:how many|how much|what)\\b[^?]*\\?)$', lambda m: '. ' + m.group(1)[0].upper() + m.group(1)[1:], t)
    t2 = re.sub('\\b(\\d+) ([a-z]+s) of [a-z ]+? with (\\d+) ([a-z]+) on each [a-z]+\\b', '\\1 \\2 with \\3 \\4 on each', t2)
    t2 = re.sub('\\. ([A-Z][a-z]+|He|She) sells all (?:of )?the remaining [a-z]+ at ', lambda m: ', and sells the rest at ', t2)
    t2 = re.sub('\\bthe total revenue from the [a-z]+ sales\\?', 'the total revenue?', t2)
    名 = set(_十四名們(t2))
    if len(名) == 1:
        t2 = re.sub('\\bWhat are the earnings after the fee\\?', f"What are {next(iter(名))}'s earnings after the fee?", t2)
    t2 = re.sub(',? and then asks (?:for )?their combined age in (\\d+) years\\. What is the sum of their ages at that time\\?', '. What is their combined age in \\1 years?', t2)
    t2 = re.sub('\\breceives a (\\d+) percent discount\\b', 'gets a \\1 percent discount', t2)
    if not re.search('\\bdozens?\\b', 題文正規.切句(t2, '舊無問號')[-1]):
        t2 = re.sub('\\b(\\d+) dozen (?=[a-z])', lambda m: f'{int(m.group(1)) * 12} ', t2)
    t2 = re.sub('\\bthe total amount (?:[A-Z][a-z]+ )?paid for (?:both|all) (?:the )?items\\?', 'the total amount paid?', t2)
    if t2 == t:
        return None
    return _十四重讀(t, t2, '十四說法正規')

def 類別屬性(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    m = re.match('How many (legs|wheels|tires|arms|sides|feet) (?:do|does|did|are|were|will|would|can) ', 問)
    if not m:
        return None
    try:
        from 常識 import 集合 as J
        屬名 = J.屬性名(m.group(1))
    except Exception:
        return None
    if not 屬名:
        return None
    if re.search('\\d', 問) or re.search('\\b(?:missing|broken|lost|without|only|each|more|fewer|left|flat)\\b', ' '.join(句) + ' ' + 問):
        return None
    總, 步 = (Fraction(0), [])
    for s in 句:
        if not re.match('(?:I see|I saw|We see|There (?:are|were)|[A-Z][a-z]+ (?:has|had|saw|sees|counted)) ', s):
            return None
        項 = re.findall('(?<![\\w.])(\\d+) ((?:[a-z]+ ){0,1}?[a-z]+)(?=\\b(?: and|,| in| at| on| grazing| playing| sitting| parked|\\.|$))', s)
        if len(項) != len(re.findall('(?<![\\w.])\\d[\\d,.]*', s)) or not 項:
            return None
        for n, x in 項:
            r = J.屬性(_單(x.split()[-1]), 屬名, 用候選=False)
            if not r or r.get('種') != '答' or r.get('值') is None:
                return None
            總 += int(n) * r['值']
            步.append(f"短句：{n} {x} × 每個 {_數字(r['值'])} {m.group(1)}（{r['句']}）")
    if 總 <= 0:
        return None
    return _ok(總, 步 + [f'所求：Σ ＝ {_數字(總)} {m.group(1)}'])

def _十四錢片(s):
    out = []
    for m in re.finditer('\\$ ?(\\d[\\d,]*(?:\\.\\d+)?)|(\\d[\\d,]*(?:\\.\\d+)?) (cents?|dollars?|bucks)\\b|\\b(?:a|one) (one|two|five|ten|twenty|\\d+)[- ]dollar bill', s):
        if m.group(1):
            out.append((Fraction(m.group(1).replace(',', '')), 'dollars', m.span()))
        elif m.group(2):
            v = Fraction(m.group(2).replace(',', ''))
            out.append((v / 100, 'cents', m.span()) if m.group(3).startswith('cent') else (v, 'dollars', m.span()))
        else:
            w = m.group(4)
            v = {'one': 1, 'two': 2, 'five': 5, 'ten': 10, 'twenty': 20}.get(w) or int(w)
            out.append((Fraction(v), 'dollars', m.span()))
    return out

def _十四答單位(陳, 問, 預=None):
    q = 問.lower()
    if re.search('\\bcents?\\b', q):
        return ('cents', False)
    if re.search('\\bdollars?\\b|\\$', q):
        return ('dollars', False)
    單 = {u for _, u, _ in _十四錢片(陳)}
    if len(單) == 1:
        return (next(iter(單)), False)
    return (預 if 單 else None, True)

def 找零(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', _正(q)).strip()
    p = _拆(t)
    if not p:
        return None
    句, 問 = p
    if not re.match('How much change (?:should|will|would|did|does|do) [A-Za-z]+ (?:get|receive|get back|receive back)(?: back)?(?: in [a-z]+)?\\?$', 問):
        return None
    陳 = ' '.join(句)
    if re.search('\\b(?:each|per|apiece|a piece|every|a pound|a dozen|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|pairs?|packs?|boxes|bags|several|some|both)\\b', 陳, re.I):
        return None
    付, 價 = ([], [])
    for s in 句:
        片 = _十四錢片(s)
        if not 片:
            if re.search('\\d', s):
                return None
            continue
        for v, u, (a, b) in 片:
            前 = s[max(0, a - 40):a]
            if re.search('\\b(?:paid with|pays with|gave (?:the )?(?:clerk|cashier|store|seller|man|woman)|with)\\s+(?:a |an )?$', 前) or re.search('\\b(?:paid with|pays with|with) (?:a|an) $', 前) or (re.search('(?:a|one) $', 前) and re.search('bill', s[b:b + 6])):
                付.append((v, u))
            elif re.search('\\b(?:for|cost|costs|cost (?:him|her|them)|costing|was|were|is|paid|spent|spends|on)\\s*$', 前):
                價.append((v, u))
            else:
                return None
    if len(付) != 1 or not 價:
        return None
    差 = 付[0][0] - sum((v for v, _ in 價))
    if 差 <= 0:
        return None
    單位, 爭 = _十四答單位(陳, 問, 預=價[0][1])
    if 單位 is None or 爭:
        return None
    值 = 差 * 100 if 單位 == 'cents' else 差
    步 = [f'短句：付 {_數字(付[0][0])} 元', f"短句：價 {'＋'.join((_數字(v) or str(float(v)) for v, _ in 價))} 元", f'所求：找零＝{_數字(差) or float(差)} 元 → 答 {單位}（：沒說單位就用題目出現過的單位）']
    if 爭:
        另 = 差 if 單位 == 'cents' else 差 * 100
        步.append(f'【爭議】題目同時出現 cents 和 dollars，另一種單位的答案 {_數字(另) or float(另)} 也算對')
    return _ok(值, 步)

def 帶分數(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', q).strip()

    def 換(m):
        n, a, b = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if not 0 < a < b:
            return m.group(0)
        v = n + Fraction(a, b)
        s = _數字(v)
        return s if s and '.' in s and (Fraction(s) == v) else m.group(0)
    t2 = re.sub('(?<![\\w./$,:])(\\d+) (\\d+)/(\\d+)(?![\\w/]|[.,]\\d|[-‐‑–][A-Za-z])', 換, t)
    if t2 == t:
        return None
    return _十四重讀(t, t2, '帶分數')

def _十四和分配(t):
    p = _拆(t)
    if not p:
        return t
    句, 問 = p
    前名 = {_單(w) for w in re.findall('(?<![\\w.])\\d+ (?:[a-z]+ )?([a-z]+s)\\b', ' '.join(句))}
    主式 = '(.*?\\b(?:[A-Z][a-z]+|He|She|They|he|she|they))'
    新 = []
    for s in 句:
        m = re.fullmatch(主式 + ' ([a-z]+(?: away| up| out)?) (half|a third|one third|a quarter|one quarter|a fourth|\\d+%|\\d+/\\d+|all) of (the|his|her|their) ([a-z]+s) and (?:(?P<右限定>the|his|her|their) )?([a-z]+s)\\.', s)
        if m and m.group('右限定') not in (None, m.group(4)):
            新.append(s)
            continue
        if m and _單(m.group(5)) in 前名 and (_單(m.group(7)) in 前名) and (m.group(5) != m.group(7)) and (not re.search('\\bHow (?:many|much) [a-z]+ and [a-z]+\\b', 問)):
            短主 = re.sub('^.*\\b(?=(?:[A-Z][a-z]+|He|She|They|he|she|they)$)', '', m.group(1))
            新 += [f'{m.group(1)} {m.group(2)} {m.group(3)} of {m.group(4)} {m.group(5)}.', f'{短主[0].upper() + 短主[1:]} {m.group(2)} {m.group(3)} of {m.group(4)} {m.group(7)}.']
            continue
        m = re.fullmatch(主式 + ' ([a-z]+ed|bought|sold|made|ate|gave|took|found|lost|won|caught) and ([a-z]+ed|bought|sold|made|ate|gave|took|found|lost|won|caught) (\\d[\\d,]* [a-z ]+?)\\.', s)
        if m and m.group(2) != m.group(3):
            短主 = re.sub('^.*\\b(?=(?:[A-Z][a-z]+|He|She|They|he|she|they)$)', '', m.group(1))
            新 += [f'{m.group(1)} {m.group(2)} {m.group(4)}.', f'{短主[0].upper() + 短主[1:]} {m.group(3)} {m.group(4)}.']
            continue
        新.append(s)
    return _十三和句(' '.join(新) + ' ' + 問)

def and分配(q):
    if not _十四開():
        return None
    t = re.sub('\\s+', ' ', _數詞轉(_正(q))).strip()
    p = _拆(t)
    if not p or re.search('\\bHow (?:many|much) [a-z]+ and [a-z]+\\b', p[1]):
        return None
    t2 = _十四和分配(t)
    if t2 == t or t2 == _十三和句(t):
        return None
    return _十四重讀(t, t2, 'and分配')
_十四陳 = {'他們點名': 他們點名, 'and分配': and分配, '時長干擾': 時長干擾, '組織代詞': 組織代詞, '若句事實': 若句事實, '率帳': 率帳, '十四說法正規': 十四說法正規, '類別屬性': 類別屬性, '找零': 找零, '帶分數': 帶分數}
_子族.update(_十四陳)
_新子觸發.update({'他們點名': {' they '}, '時長干擾': {' took '}, '組織代詞': {'they ', ' them', 'their '}, '若句事實': {'if '}, '率帳': {'takes', 'to make', ' for $', ' cost', 'each ', 'among', 'all but', 'selling'}, '十四說法正規': {' and how', ' and what', ' on each ', 'the remaining', 'revenue', 'earnings', 'combined age', 'discount'}, '類別屬性': {'legs', 'wheels', 'tires', 'arms', 'sides', 'feet'}, '找零': {'change'}, '帶分數': {'/'}, 'and分配': {' and '}})
合族['陳述十四族'] = tuple(_十四陳)
族們四 = 族們四 + [('陳述十四族', _合族解('陳述十四族'), '陳述十四族')]

def _自測():
    p = os.path.join(HERE, '分層', '變形卡', '使用者規則一.jsonl')
    對 = 錯 = 0
    for l in open(p, encoding='utf-8'):
        if not l.strip():
            continue
        d = json.loads(l)
        a = 試(d['題'])
        得 = '拒' if a is None else _數字(a[1]['value'])
        ok = 得 == '拒' if d['期望'] == '拒' else a is not None and a[1]['value'] == Fraction(str(d['期望']))
        對 += ok
        錯 += not ok
        print('對' if ok else '錯', d['題號'], '期望', d['期望'], '得', 得, a[0] if a else '')
    print(f'自測 對 {對}／錯 {錯}')
    return 錯
if __name__ == '__main__':
    if '--自測' in sys.argv:
        sys.exit(1 if _自測() else 0)
    if '--自測星期' in sys.argv:
        壞 = 0
        for l in open(os.path.join(HERE, '分層', '變形卡', '使用者規則五_星期.jsonl'), encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                v = 星期天數(d['片'])
                ok = v is None if d['期望'] == '拒' else v == int(d['期望'])
                壞 += not ok
                print('對' if ok else '錯', d['題號'], '期望', d['期望'], '得', v)
        sys.exit(1 if 壞 else 0)
    if '--抽碼' in sys.argv:
        for x in sys.argv[1:]:
            if not x.startswith('--'):
                print([(d['碼'], d['名'], d['說法']) for d in 抽碼(x)])
        sys.exit(0)
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
