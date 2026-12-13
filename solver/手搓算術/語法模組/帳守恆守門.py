# -*- coding: utf-8 -*-
import os
import re
_關 = ('0', 'false', 'False')

def _開(名):
    return os.environ.get(名, '1') not in _關
_數詞 = '(?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|dozens?|hundreds?)'

def _值(s):
    try:
        from fractions import Fraction
        return Fraction(str(s).replace(',', ''))
    except Exception:
        return None

def _拒(r, 因, 標):
    原 = r.get('答')
    r['欄'], r['答'] = ('拒', None)
    r['拒因'] = f'帳守恆守門：{因}'
    步 = r.get('步驟')
    if isinstance(步, list):
        步.append(f'［帳守恆守門］原答 {原} 改拒：{因}')
    標們 = r.get('標記')
    if isinstance(標們, list):
        標們.append(標)
    return r
_屬性 = {'head', 'leg', 'wheel', 'tail', 'eye', 'ear', 'wing', 'horn', 'paw', 'hoof', 'hooves', 'tire', 'tyre', 'antenna', 'antennae', 'nose', 'beak', 'fin'}

def _屬幹(w):
    w = w.lower()
    if w in ('hooves', 'antennae'):
        return w
    return re.sub('s$', '', w)

def 屬性量相加(q, 答):
    if 答 is None:
        return None
    t = re.sub('\\s+', ' ', q)
    m問 = re.search('(?i)\\bhow many ([a-z ]+?)(?: (?:are|were|is|was|do|does|did|can|will|would|have|has|had|in|on|at|there)\\b|\\?)', t)
    if m問 and {_屬幹(w) for w in m問.group(1).split()} & _屬性:
        return None
    份 = []
    for m in re.finditer('(?i)(?<![\\w.])(\\d+) ([a-z]+)(?: ([a-z]+))?', t):
        for w in (m.group(2), m.group(3)):
            if w and _屬幹(w) in _屬性:
                份.append((m.group(1), _屬幹(w)))
                break
    if len(份) < 2 or len({n for _, n in 份}) < 2:
        return None
    v們 = [_值(x) for x, _ in 份]
    if None in v們 or _值(答) != sum(v們):
        return None
    return '屬性量不相加：' + '、'.join((f'{x} {n}' for x, n in 份)) + ' 是每個物身上的屬性個數、不是同一種物，不能相加'
_持有 = '(?:has|had|have|owns|owned|keeps|kept|holds|held|collects|collected|got|gets)'
_無 = re.compile("(?i)\\b(?:no|none|nothing|zero|empty|not|never|without)\\b|n't\\b")

def 起點有寫(q, r):
    步 = [str(x) for x in r.get('步驟') or []]
    預們 = [m for x in 步 for m in [re.match('【預設】(\\S+) 的 (.+?) 起點沒說，預設 0', x)] if m]
    if not 預們:
        return None
    句們 = [s.strip() for s in re.split('(?<=[.!?])\\s+', re.sub('\\s+', ' ', q)) if s.strip()]
    陳 = [s for s in 句們 if not s.endswith('?')]
    for m in 預們:
        S, X = (m.group(1), m.group(2))
        if not any((re.match(f'所求：{re.escape(S)} 的 {re.escape(X)}', x) for x in 步)):
            continue
        X頭 = X.split()[-1]
        for s in 陳:
            if re.search(f'(?i)\\b{_數詞}\\b', s) or _無.search(s):
                continue
            if not re.match(f'(?i){re.escape(S)} (?:also |still |already |only )?{_持有}\\b', s):
                continue
            if re.search(f'(?i)\\b{re.escape(X頭[:max(3, len(X頭) - 1)])}', s) or re.search('(?i)\\b(?:some|more|fewer|less|many|few|several|plenty|a lot|lots)\\b', s):
                return f'起點有寫卻預設 0：{s}＝{S} 的 {X} 起點存在但沒給數，問的正是 {S} → 資訊不足'
    return None
_狀態 = re.compile('(?:(?:At the same time|At that time|At that moment|Meanwhile),? )?([A-Z][a-z]+) (has|had|owns|owned) (?:exactly |only |just )?(\\d+) ([a-z]+(?: [a-z]+)?)(?: (?:at the same time|at that time|at that moment))?')
_狀態頭 = re.compile('(?:(?:At the same time|At that time|At that moment|Meanwhile),? )?[A-Z][a-z]+ (?:has|had|have|owns|owned) ')

def _同帳掃(文):
    句們 = [s.strip() for s in re.split('(?<=[.!?])\\s+', re.sub('\\s+', ' ', 文)) if s.strip()]
    見, 重 = ({}, [])
    for i, s in enumerate(句們):
        if not _狀態頭.match(s):
            見.clear()
            continue
        m = _狀態.fullmatch(s.rstrip('.'))
        if not m:
            continue
        鍵 = (m.group(1).lower(), m.group(2).lower(), m.group(4).lower())
        v = _值(m.group(3))
        if 鍵 in 見:
            重.append((i, m.group(1), m.group(4), 見[鍵], v))
        見[鍵] = v
    return (句們, 重)

def 同帳兩值(q, r, 答):
    文們 = [q] + [re.sub('^改寫(?:後重讀)?：', '', str(x)) for x in r.get('步驟') or [] if re.match('改寫(?:後重讀)?：', str(x))]
    for 文 in 文們:
        for _, 名, 物, v0, v in _同帳掃(文)[1]:
            if v0 != v:
                return f'同帳兩值：{名} 的 {物} 同一時點既是 {v0} 又是 {v}（題目自相矛盾）'
            if 答 is not None and _值(答) != v:
                return f'同帳兩值：{名} 的 {物} 說了兩次都是 {v}，是同一個帳、不是兩筆'
    return None

def 同帳合併(文):
    句們, 重 = _同帳掃(文) if _開('同帳兩值') else ([], [])
    矛 = next((f'同帳兩值矛盾：{名} 的 {物} 同一時點既是 {v0} 又是 {v}' for _, 名, 物, v0, v in 重 if v0 != v), None)
    if 矛 or not 重:
        return (文, 矛)
    return (' '.join((s for i, s in enumerate(句們) if i not in {i for i, *_ in 重})), None)

def _報(r, 因, 標):
    r['通報'] = [*(r.get('通報') or ()), f"帳守恆提醒：{因}（照答 {r.get('答')}）"]
    步 = r.get('步驟')
    if isinstance(步, list):
        步.append(f"［帳守恆提醒］{因}（照答 {r.get('答')}，只通報）")
    標們 = r.get('標記')
    if isinstance(標們, list):
        標們.append(標)
    return r

def _啟發可擋():
    return os.environ.get('帳守恆可擋', '0') not in _關
長尾例外 = {'屬性量不相加': ('守恆·長尾·狀態改變', '守恆·長尾·生長生產', '守恆·長尾·消耗'), '同帳兩值': ('守恆·長尾·狀態改變', '守恆·長尾·生長生產', '守恆·長尾·消耗')}

def _長尾(條, q):
    if os.environ.get('守恆長尾例外', '1') in _關:
        return None
    try:
        import 規則語言
    except Exception:
        return None
    for 節 in 長尾例外.get(條, ()):
        p = 規則語言.例外(節, q)
        if p:
            return f'{節}：{p}'
    return None

def _定律(r, q, 條, 因, 標):
    尾 = _長尾(條, q)
    if 尾:
        return _報(r, f'{因}；命中長尾例外 {尾}，降成只通報', 標)
    return _拒(r, 因, 標)

def 守主答(q, r):
    if r.get('欄') not in ('主', '通報') or r.get('答') is None:
        return r
    try:
        import 方向綁定
        r = 方向綁定.出口(q, r)
    except Exception:
        pass
    答 = r.get('答')
    if _開('屬性量不相加'):
        因 = 屬性量相加(q, 答)
        if 因:
            return _定律(r, q, '屬性量不相加', 因, '【屬性量不相加】')
    if _開('起點有寫不預設'):
        因 = 起點有寫(q, r)
        if 因:
            return _拒(r, 因, '【起點有寫】') if _啟發可擋() else _報(r, 因, '【帳守恆提醒·起點有寫】')
    if _開('同帳兩值'):
        因 = 同帳兩值(q, r, 答)
        if 因:
            return _定律(r, q, '同帳兩值', 因, '【同帳兩值】')
    if _開('放入不是得'):
        因 = 放入當得(q, r)
        if 因:
            return _拒(r, 因, '【放入不是得】') if _啟發可擋() else _報(r, 因, '【帳守恆提醒·放入不是得】')
    return r
_放動 = '(?:puts?|placed|places|drops?|dropped|packs?|packed|stores?|stored)'

def 放入當得(q, r):
    步 = [str(x) for x in r.get('步驟') or []]
    t = re.sub('\\s+', ' ', q)
    for x in 步:
        m = re.match(f'短句：([a-z]+) {_放動} n\\d+\\((\\d+)\\) (.+?)（得）', x)
        if not m:
            continue
        S, n, X = (m.group(1), m.group(2), m.group(3))
        if not any((re.match(f'所求：{re.escape(S)} 的 {re.escape(X)}', y) for y in 步)):
            continue
        if re.search(f'(?i)\\b{_放動} {n} (?:[a-z]+ )?{re.escape(X.split()[-1][:max(3, len(X.split()[-1]) - 1)])}[a-z]* (?:into|in|inside) (?:an? |the |one |her |his |their )?(?:empty |new )?[a-z]+\\b', t):
            return f'放入不是得：{S} 把 {n} {X} 放進容器＝位置轉移（{S} 少、容器多），讀解卻記成 {S} 得 {n}'
    答 = r.get('答')
    try:
        from fractions import Fraction
        答 = Fraction(str(答))
    except Exception:
        return None
    放們 = list(re.finditer(f'(?i)\\b{_放動} (\\d+) (?:[a-z]+ )?([a-z]+?)s? (?:into|in|inside) (?:an? |the |one |her |his |their )?(?:empty |new )?[a-z]+\\b', t))
    放們 += list(re.finditer(f'(?i)\\b(?:into|inside) (?:an? |the )?(?:empty |new )?[a-z]+, [^.?!]*?\\b{_放動} (\\d+) (?:[a-z]+ )?([a-z]+?)s?\\b', t))
    for mp in 放們:
        n, 物 = (Fraction(mp.group(1)), mp.group(2).lower())
        for mh in re.finditer(f'(?i)\\b(?:has|had|have|owns|owned) (\\d+) (?:[a-z]+ )?{re.escape(物)}(?:s|es)?\\b(?! (?:in|inside|on) )', t):
            if mh.start() != mp.start() and Fraction(mh.group(1)) + n == 答:
                return f'放入不是得：放進容器的 {n} 是手上 {mh.group(1)} 的一部分（位置轉移），不能再相加成 {答}'
    return None
