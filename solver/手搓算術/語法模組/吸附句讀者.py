# -*- coding: utf-8 -*-
from __future__ import annotations
import copy
import re
import 題文正規
from fractions import Fraction as F

def _載表():
    import json
    import os
    檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '吸附句讀.jsonl')
    表 = {}
    for l in open(檔, encoding='utf-8'):
        if l.strip():
            o = json.loads(l)
            if '反義' in o:
                表[o['表']] = [(re.compile(a), re.compile(b), re.compile(c) if c else None) for a, b, c in o['反義']]
                continue
            表[o['表']] = re.compile(o['式']) if '式' in o else {k: F(v) for k, v in o['對'].items()} if '對' in o else set(o['詞'])
    return 表
_表 = _載表()
_不安全句, _率詞, _比例of = (_表['不安全句'], _表['率詞'], _表['比例of'])
_花失動詞, _錢失動詞, _錢得動詞 = (_表['花失動詞'], _表['錢失動詞'], _表['錢得動詞'])
_流向失, _流向得, _短語得, _短語失 = (_表['流向失'], _表['流向得'], _表['短語得'], _表['短語失'])
_佔用詞, _空位詞, _剩餘問詞 = (_表['佔用詞'], _表['空位詞'], _表['剩餘問詞'])
_前修飾, _後修飾 = (_表['前修飾'], _表['後修飾'])
_場所容器詞, _佔用客體詞, _人代名 = (_表['場所容器詞'], _表['佔用客體詞'], _表['人代名'])
_分數詞, _錢名詞, _非人名首詞 = (_表['分數詞'], _表['錢名詞'], _表['非人名首詞'])
_起帳消耗詞, _剩餘泛稱 = (_表['起帳消耗詞'], _表['剩餘泛稱'])
_收受者後, _收受者前 = (_表['收受者後'], _表['收受者前'])
_否定佔用, _場館介詞, _時點詞 = (_表['否定佔用'], _表['場館介詞'], _表['時點詞'])
_反義對 = _表['補集反義對']
_報價句, _全買 = (_表['報價句'], _表['報價全買'])
_剩到時問 = _表['剩到時問']

def _幹(w: str) -> str:
    import 每句出事實 as M
    return M._幹(w)

def _確保有帳(讀者, 主: str, 物: str, 初始=None):
    實 = 讀者.簿.人號(主)
    物號 = 讀者.簿.物號(物)
    if (主, 物) not in 讀者.見:
        讀者.見.add((主, 物))
        if 初始 is not None:
            ID = f'A0.{len(讀者.簿.事實) + 1}'
            讀者.簿.事實.append(('量', ID, 0, 實, 物號, 初始))
            讀者.簿.行角色[ID] = '初始量（吸附句讀）'
    return (實, 物號)

def _找錢數格(讀者):
    未接 = getattr(讀者, '未接', set()) or set()
    結果 = []
    for (句號, pos), c in 讀者.簿.數格.items():
        名 = c.get('量名') or c.get('格')
        if 名 in 未接 and c.get('物') == 'dollar':
            結果.append((句號, pos, 名, c))
    結果.sort(key=lambda t: (t[0], t[1]))
    return 結果

def _句內局部子句(s: str, pos: int) -> str:
    左 = s[:pos]
    m左 = list(re.finditer('(?i)(?:,|;|\\band\\b|\\bbut\\b|\\bthen\\b|\\bwhile\\b)', 左))
    起 = m左[-1].end() if m左 else 0
    右 = s[pos:]
    m右 = re.search('(?i)(?:,|;|\\band\\b|\\bbut\\b|\\bthen\\b|\\bwhile\\b|[.?!])', 右)
    止 = pos + m右.start() if m右 else len(s)
    子 = s[起:止].strip()
    if not (_錢得動詞.search(子) or _錢失動詞.search(子)):
        return s[:止].strip()
    return 子

def _判錢方向(子句: str) -> str | None:
    得 = bool(_錢得動詞.search(子句))
    失 = bool(_錢失動詞.search(子句))
    if 失 and (not 得):
        return '失'
    if 得 and (not 失):
        return '得'
    if 失 and 得:
        m失 = list(_錢失動詞.finditer(子句))
        m得 = list(_錢得動詞.finditer(子句))
        if m失[-1].start() > m得[-1].start():
            return '失'
        if m得[-1].start() > m失[-1].start():
            return '得'
    return None

def _推錢帳主(讀者) -> str | None:
    for 主, 物 in 讀者.見:
        if 物 == 'dollar':
            return 主
    if 讀者.末名:
        return 讀者.末名
    if 讀者.見:
        主們 = {主 for 主, _ in 讀者.見}
        if len(主們) == 1:
            return next(iter(主們))
    if getattr(讀者, '句們', None):
        m = re.match('^\\s*([A-Z][a-z]+)\\b', 讀者.句們[0])
        if m and m.group(1).lower() not in _非人名首詞:
            return m.group(1)
    return None

def _升帳懸空錢(讀者, 截止句號: int | None=None) -> tuple[str, str] | None:
    for idx, sent in enumerate(讀者.句們[:-1]):
        if 截止句號 is not None and idx >= 截止句號:
            continue
        if _不安全句.search(sent) or _率詞.search(sent):
            return None
    錢列 = _找錢數格(讀者)
    if 截止句號 is not None:
        錢列 = [x for x in 錢列 if x[0] < 截止句號]
    if not 錢列:
        return None
    主 = _推錢帳主(讀者)
    if not 主:
        return None
    向列 = []
    for 句號, pos, 名, c in 錢列:
        if 句號 < 0 or 句號 >= len(讀者.句們):
            return None
        原句 = 讀者.句們[句號]
        if _不安全句.search(原句) or _率詞.search(原句):
            return None
        if re.search('(?i)\\b(?:his|her|their|my|its|our|your)\\s+\\$?\\s*$', 原句[:pos]) or _比例of.search(原句):
            return None
        mp = _報價句.search(原句)
        if mp:
            if sum((bool(_報價句.search(t)) for t in 讀者.句們[:-1])) >= 2 and (not any((_全買.search(t) for t in 讀者.句們[:-1]))):
                return None
            幹 = _幹(mp.group(1).lower())
            for j, t in enumerate(讀者.句們[:-1]):
                if j == 句號:
                    continue
                if re.search('(?i)\\bof each\\b', t) or any((_幹(m.group(2).lower()) == 幹 and F(m.group(1)) != 1 for m in re.finditer('(?i)\\b(\\d+(?:\\.\\d+)?)\\s+(?:[a-z]+\\s+)?([a-z]+)', t))):
                    return None
        子 = _句內局部子句(原句, pos)
        向 = _判錢方向(子)
        if not 向:
            return None
        向列.append((句號, pos, 名, 向))
    新開 = (主, 'dollar') not in 讀者.見
    實, 物號 = _確保有帳(讀者, 主, 'dollar', 初始=F(0) if 新開 else None)
    for 句號, pos, 名, 向 in 向列:
        讀者.t += 1
        ID = f'A{句號}.{len(讀者.簿.事實) + 1}'
        if 向 == '得':
            讀者.簿.事實.append(('移轉', ID, 讀者.t, '外', 實, 物號, 名))
        else:
            讀者.簿.事實.append(('移轉', ID, 讀者.t, 實, '外', 物號, 名))
        讀者.簿.行角色[ID] = f'錢帳{向}（吸附句讀）'
        讀者.未接.discard(名)
    if not 讀者.末名:
        讀者.末名 = 主
    return (主, 'dollar')

def _全快照(讀者):
    import 每句出事實 as M
    return (M._簿快照(讀者), copy.deepcopy(getattr(讀者, '率量', None)), getattr(讀者, '末名', None), dict(getattr(讀者.簿, '行角色', {}) or {}))

def _全還原(讀者, 快):
    import 每句出事實 as M
    M._簿還原(讀者, 快[0])
    if 快[1] is None:
        if hasattr(讀者, '率量'):
            del 讀者.率量
    else:
        讀者.率量 = copy.deepcopy(快[1])
    讀者.末名 = 快[2]
    if hasattr(讀者.簿, '行角色'):
        讀者.簿.行角色.clear()
        讀者.簿.行角色.update(快[3])

def _分式():
    詞 = '|'.join((re.escape(k).replace('\\-', '[- ]').replace('\\ ', '[- ]') for k in sorted(_分數詞, key=len, reverse=True)))
    return f'(?:(?P<分子>\\d+)\\s*/\\s*(?P<分母>\\d+)|(?P<百>\\d+(?:\\.\\d+)?)\\s*(?:%|percent)|(?P<詞>{詞}))'

def _分值(m) -> F | None:
    if m.group('分子'):
        return F(int(m.group('分子')), int(m.group('分母')))
    if m.group('百'):
        return F(m.group('百')) / 100
    k = re.sub('[- ]+', ' ', m.group('詞').lower())
    return next((v for 詞, v in _分數詞.items() if re.sub('[- ]+', ' ', 詞) == k), None)

def _消耗(v: str) -> bool:
    return v.lower() in _起帳消耗詞

def _讀分數起帳句(讀者, 句號: int, 句: str) -> str | None:
    import 每句出事實 as M
    if _率詞.search(句):
        return '吸附句讀·起帳：含率詞'
    淨 = re.sub('(?i)^\\s*(?:and|then|but)\\s+', '', _前修飾.sub('', 句.strip()))
    分 = _分式()
    主詞 = '(?P<主>[A-Z][a-z]+)\\s+(?P<動>[a-z]+)\\s+'
    被動 = '\\s+(?:was|were)\\s+(?P<被>[a-z]+)\\b'
    m = re.match(f'(?i){分}\\s+of\\s+the\\s+original\\s+(?P<N>\\d+)\\s+(?P<單>[a-z]+)' + 被動, 淨)
    剩 = None
    if not m:
        剩 = re.match(f'(?i){分}\\s+of\\s+the\\s+(?:remaining|remainder|rest)(?:\\s+(?P<名>[a-z]+))?' + 被動, 淨) or re.match(f'{主詞}(?i:{分})\\s+of\\s+the\\s+(?:remaining|remainder|rest)(?:\\s+(?P<名>[a-z]+))?\\b', 淨)
        if not 剩:
            return '吸附句讀·起帳：非分數起帳句型'
    mm = m or 剩
    動 = mm.groupdict().get('被') or mm.groupdict().get('動')
    if not 動 or not _消耗(動):
        return '吸附句讀·起帳：動詞不是消耗詞'
    r值 = _分值(mm)
    if r值 is None or not F(0) < r值 < F(1):
        return '吸附句讀·起帳：比例不在 (0, 1)'
    數們 = M._數們(句)
    偏 = 句.find(淨)
    比段 = (偏 + mm.start('分子' if mm.group('分子') else '百' if mm.group('百') else '詞'), 偏 + mm.end('分母' if mm.group('分子') else '百' if mm.group('百') else '詞'))
    比數 = [x for x in 數們 if x[0] is not None and 比段[0] <= x[0] < 比段[1]]
    if m:
        N位 = 偏 + m.start('N')
        N數 = [x for x in 數們 if x[0] == N位]
        if len(N數) != 1 or len(比數) + 1 != len(數們):
            return '吸附句讀·起帳：句裡有比例和 N 以外的數'
        是錢 = bool(N數[0][4]) or _幹(m.group('單')) == 'dollar'
        物 = 'dollar' if 是錢 else _幹(m.group('單'))
        同單 = [x for s in 讀者.句們 for x in M._數們(s) if (x[4] if 是錢 else x[5] and _幹(x[5]) == 物)]
        if len(同單) != 1:
            return f'吸附句讀·起帳：開帳的 N 不是該單位唯一的數（{len(同單)}）'
        問 = 讀者.句們[-1] if 讀者.句們 else ''
        mq = re.search('(?i)\\b(?:in|on|at)\\s+the\\s+([a-z]+)\\s*\\?', 問)
        主 = mq.group(1) if mq else 物
        if any((o == 物 for _, o in 讀者.見)):
            return '吸附句讀·起帳：同物已有帳，不另開'
        讀者.量(句號, N數[0], 主, 物, '持有', t=0)
    else:
        末 = 讀者.簿.事實[-1] if 讀者.簿.事實 else None
        if not 末 or 末[0] not in ('取分', '移轉') or 末[4] != '外':
            return '吸附句讀·起帳：the remaining 前一筆不是同帳取走'
        實, 物號 = (末[3], 末[5])
        候 = [(p, o) for p, o in 讀者.見 if 讀者.簿.人號(p) == 實 and 讀者.簿.物號(o) == 物號]
        if len(候) != 1:
            return '吸附句讀·起帳：the remaining 對不到唯一帳'
        主, 物 = 候[0]
        名 = (剩.group('名') or '').lower()
        if 名 and 名 not in _剩餘泛稱 and (_幹(名) != _幹(物)) and (not re.search(f'(?i)\\b{re.escape(物)}s?\\s+of\\s+{re.escape(名)}\\b', 讀者.原文 or '')):
            return '吸附句讀·起帳：the remaining 的物跟上一筆不同'
        if 剩.groupdict().get('主'):
            w = 剩.group('主')
            w = 讀者.末名 if w.lower() in _人代名 else w
            if not w or w.lower() != 主.lower():
                return '吸附句讀·起帳：the remaining 的主詞跟上一筆帳不同'
        if len(比數) != len(數們):
            return '吸附句讀·起帳：句裡有比例以外的數'
    實, 物號 = (讀者.簿.人號(主), 讀者.簿.物號(物))
    讀者.t += 1
    ID = f'A{句號}.{len(讀者.簿.事實) + 1}'
    讀者.簿.事實.append(('取分', ID, 讀者.t, 實, '外', 物號, r值))
    for x in 比數:
        讀者.登記(句號, x, f'{實}.{物號}@t{讀者.t}', 主, 物, '取分', ID)
    讀者.簿.行角色[ID] = '分數起帳取走（吸附句讀）'
    讀者.見.add((主, 物))
    if 主[:1].isupper():
        讀者.末名 = 主
    return None

def _讀分數消耗句(讀者, 句號: int, 句: str) -> str | None:
    import 每句出事實 as M
    if _率詞.search(句) or re.search('(?i)\\b(?:each|both|respectively)\\b', 句):
        return '吸附句讀·S1：含分配詞，拒猜'
    if not _花失動詞.search(句):
        return '吸附句讀·S1：無消耗動詞'
    數們 = M._數們(句)
    m分 = re.search('(?i)\\b(\\d+)\\s*/\\s*(\\d+)\\s+of\\b', 句)
    m百 = re.search('(?i)\\b(\\d+(?:\\.\\d+)?)\\s*(?:%|percent)\\s+of\\b', 句)
    m詞 = None
    for 詞 in sorted(_分數詞.keys(), key=len, reverse=True):
        m = re.search(f'(?i)\\b{re.escape(詞)}\\s+of\\b', 句)
        if m:
            m詞 = (詞, _分數詞[詞], m)
            break
    if not (m分 or m百 or m詞):
        return '吸附句讀·S1：無分數或百分比 of 結構'
    if m分:
        if len(數們) not in (1, 2):
            return '吸附句讀·S1：分數句數目不符'
        if len(數們) == 2 and (not (int(數們[0][2]) == int(m分.group(1)) and int(數們[1][2]) == int(m分.group(2)))):
            return '吸附句讀·S1：分數句含額外無關數字'
        r值 = F(int(m分.group(1)), int(m分.group(2)))
        m後 = 句[m分.end():]
    elif m百:
        if len(數們) != 1:
            return '吸附句讀·S1：百分比句數目非 1'
        r值 = F(m百.group(1)) / F(100)
        m後 = 句[m百.end():]
    else:
        if len(數們) != 0:
            return '吸附句讀·S1：文字分數句含多餘數字'
        r值 = m詞[1]
        m後 = 句[m詞[2].end():]
    if not F(0) < r值 < F(1):
        return '吸附句讀·S1：比例不在 (0, 1)'
    m受 = re.match('(?i)\\s*(?:(it|them)\\b|(?:his|her|their|its|the)\\s+(?:remaining\\s+|rest\\s+of\\s+the\\s+)?([a-z]+)\\b)', m後)
    if not m受:
        return '吸附句讀·S1：of 後對象不明'
    分起 = (m分 or m百 or m詞[2]).start()
    if _收受者後.match(m後[m受.end():]) or _收受者前.search(句[:分起]):
        return '吸附句讀·S1：有收受者（to X／雙受詞），是移轉不是消耗，不讀'
    代 = (m受.group(1) or '').lower()
    名 = _幹(m受.group(2)) if m受.group(2) else None
    是錢 = 名 in _錢名詞
    if (是錢 or 代 == 'it') and _找錢數格(讀者):
        _升帳懸空錢(讀者, 截止句號=句號)
    候 = []
    if 是錢:
        候 = [(主, 物) for 主, 物 in 讀者.見 if 物 == 'dollar']
    elif 名:
        候 = [(主, 物) for 主, 物 in 讀者.見 if _幹(物) == 名]
    else:
        候 = list(讀者.見)
    if len(候) > 1:
        m主 = re.match('^\\s*([A-Z][a-z]+)\\b', 句)
        if m主:
            w = m主.group(1)
            if w.lower() in ('they', 'them', 'their'):
                return '吸附句讀·S1：多帳下複數代詞指向不明，拒猜'
            if w.lower() in _人代名 and 讀者.末名:
                w = 讀者.末名
            縮 = [x for x in 候 if x[0].lower() == w.lower()]
            if len(縮) == 1:
                候 = 縮
    if len(候) != 1:
        return f'吸附句讀·S1：目標帳不唯一（{len(候)}）'
    主, 物 = 候[0]
    r值 = M._分原換算(讀者, 主, 物, r值, 句, 百=bool(m百))
    if isinstance(r值, str):
        return '吸附句讀·S1：' + r值
    實, 物號 = (讀者.簿.人號(主), 讀者.簿.物號(物))
    讀者.t += 1
    ID = f'A{句號}.{len(讀者.簿.事實) + 1}'
    讀者.簿.事實.append(('取分', ID, 讀者.t, 實, '外', 物號, r值))
    讀者.簿.行角色[ID] = '分數消耗（吸附句讀）'
    for x in 數們:
        讀者.登記(句號, x, f'{實}.{物號}@t{讀者.t}', 主, 物, '取分', ID)
    return None

def _讀修飾語單數移轉(讀者, 句號: int, 句: str) -> str | None:
    import 每句出事實 as M
    if _率詞.search(句):
        return '吸附句讀·S2：含率詞交率卡'
    數們 = M._數們(句)
    if len(數們) != 1:
        return '吸附句讀·S2：僅處理單數句'
    if re.search('(?i)\\b(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?|\\d+/\\d+)\\b[^.]*?\\bof\\b', 句):
        return '吸附句讀·S2：句裡還有分數片語（a quarter of the X were sold, and 6 arrived），不是單數句'
    x = 數們[0]
    if re.match("(?i)\\s*(?:am|pm|a\\.m\\.|p\\.m\\.|o'clock)\\b", 句[x[1]:]):
        return '吸附句讀·S2：唯一數為時刻'
    淨 = _前修飾.sub('', 句).strip()
    淨 = _後修飾.sub('', 淨).strip()
    if not 淨:
        return '吸附句讀·S2：淨句為空'
    向 = None
    if _短語得.search(淨) and (not _短語失.search(淨)):
        向 = '得'
    elif _短語失.search(淨) and (not _短語得.search(淨)):
        向 = '失'
    else:
        方向表 = M._方向()
        動詞向 = set()
        for w in re.findall('[a-z]+', 淨.lower()):
            d = 方向表.get(w)
            if d in ('得', '失'):
                動詞向.add(d)
        if len(動詞向) == 1:
            向 = next(iter(動詞向))
        elif not 動詞向 and re.search('(?i)\\breturns?|returned\\b', 淨):
            if not re.search('(?i)\\bto\\s+[A-Z][a-z]+\\b', 淨):
                if any((主.lower() in _場所容器詞 for 主, _ in 讀者.見)):
                    向 = '得'
    if not 向:
        return '吸附句讀·S2：方向未明'
    後文 = 句[x[1]:]
    m物 = re.match('(?i)\\s*(?:more\\s+|additional\\s+|extra\\s+|new\\s+|other\\s+)?([a-z]+)\\b', 後文)
    物幹 = _幹(m物.group(1)) if m物 else None
    候 = [(主, 物) for 主, 物 in 讀者.見 if 物幹 and _幹(物) == 物幹]
    if not 候 and len(讀者.見) == 1 and re.match('(?i)\\s*(?:more\\b|of\\s+them\\b|[.,;]|$)', 後文):
        候 = list(讀者.見)
    if len(候) > 1:
        m主 = re.match('^\\s*([A-Z][a-z]+)\\b', 淨)
        if m主:
            w = m主.group(1)
            if w.lower() in _人代名 and 讀者.末名:
                w = 讀者.末名
            縮 = [t for t in 候 if t[0].lower() == w.lower()]
            if len(縮) == 1:
                候 = 縮
    if len(候) != 1:
        return f'吸附句讀·S2：既有帳不唯一（{len(候)}）'
    主, 物 = 候[0]
    m受 = re.search('(?i)\\bto\\s+([A-Z][a-z]+)\\b', 淨)
    if m受 and any((p.lower() == m受.group(1).lower() and p != 主 for p, _ in 讀者.見)):
        return '吸附句讀·S2：涉及雙人既有帳轉帳，拒猜'
    實, 物號 = (讀者.簿.人號(主), 讀者.簿.物號(物))
    val = F(x[2])
    讀者.t += 1
    ID = f'A{句號}.{len(讀者.簿.事實) + 1}'
    if 向 == '得':
        讀者.簿.事實.append(('移轉', ID, 讀者.t, '外', 實, 物號, val))
    else:
        讀者.簿.事實.append(('移轉', ID, 讀者.t, 實, '外', 物號, val))
    讀者.簿.行角色[ID] = f'修飾語移轉·{向}（吸附句讀）'
    讀者.登記(句號, x, f'{實}.{物號}@t{讀者.t}', 主, 物, '事件量', ID)
    return None

def _讀被動佔用句(讀者, 句號: int, 句: str) -> str | None:
    import 每句出事實 as M
    if _率詞.search(句) or not _佔用詞.search(句):
        return '吸附句讀·S3：非佔用句'
    if not re.search('(?i)\\b(?:are|were|is|was|have\\s+been|had\\s+been)\\b', 句):
        return '吸附句讀·S3：無被動／狀態系動詞'
    數們 = M._數們(句)
    if len(數們) != 1:
        return '吸附句讀·S3：非單數佔用句'
    x = 數們[0]
    m物 = re.match('(?i)\\s*([a-z]+)\\b', 句[x[1]:])
    if not m物:
        return '吸附句讀·S3：數後無名詞'
    詞 = m物.group(1).lower()
    if 詞 not in _佔用客體詞 and (not any((_幹(物) == _幹(詞) for _, 物 in 讀者.見))):
        return '吸附句讀·S3：非佔用客體或既有容器物'
    名 = 讀者.簿.新量名('佔')
    讀者.簿.量名[名] = F(x[2])
    讀者.未接.add(名)
    if not hasattr(讀者, '率量') or 讀者.率量 is None:
        讀者.率量 = []
    讀者.率量.append({'名': 名, '單位': 詞, '每': None, '知': True, '詞': re.findall('[a-z]+', 句.lower()), '散': True, '佔用': True, '主': None, '向': None})
    讀者.登記(句號, x, 名, '', _幹(詞), '佔用量', f'A{句號}.occ')
    return None

def 讀句(讀者, 句號: int, 句: str) -> str | None:
    if _不安全句.search(句):
        return '吸附句讀：含比較／假設／計畫詞，拒答'
    快 = _全快照(讀者)
    for fn in (_讀分數起帳句, _讀分數消耗句, _讀修飾語單數移轉, _讀被動佔用句):
        因 = fn(讀者, 句號, 句)
        if 因 is None:
            return None
        _全還原(讀者, 快)
    return '吸附句讀：無匹配安全句型'

def _佔用原句(讀者, 佔名: str) -> str:
    值 = 讀者.簿.量名.get(佔名)
    原 = getattr(讀者, '原文', '') or ''
    身 = [s for s in 題文正規.切句(原) if s and (not s.endswith('?'))]
    if 值 is None:
        return ' '.join(身).lower()
    數 = str(值.numerator) if getattr(值, 'denominator', 1) == 1 else str(float(值))
    含 = [s for s in 身 if re.search(f'(?<![\\d.]){re.escape(數)}(?![\\d])', s.replace(',', ''))]
    return (含[0] if len(含) == 1 else ' '.join(身)).lower()

def _佔用綁定(佔句: str | None, 問句: str, 主: str, 問物: str, 多場館=None) -> str | None:
    if 佔句 is None:
        return None
    if _否定佔用.search(佔句):
        return '吸附句讀·Q1：佔用句是否定／空位（不是佔用量，不扣）'
    主幹 = {_幹(w) for w in re.findall('[a-z]+', str(主).lower())}
    for 文 in (佔句, 問句.lower()):
        for m in [*_場館介詞.finditer(文), *(多場館.finditer(文) if 多場館 else ())]:
            v = m.group(1).lower()
            if v in _時點詞 or _幹(v) == 問物 or v in ('total', 'all', 'use', 'it', 'them'):
                continue
            if _幹(v) not in 主幹:
                return f'吸附句讀·Q1：場館不同（{v} 不是容量帳 {主}）'
    時 = lambda 文: {w for w in re.findall('[a-z]+', 文.lower()) if w in _時點詞}
    if 時(佔句) != 時(問句):
        return f'吸附句讀·Q1：佔用句與問句時點不同（{sorted(時(佔句))}／{sorted(時(問句))}）'
    return None

def _讀空位補集問(讀者, 問句: str) -> str | None:
    if not re.search('(?i)\\bhow\\s+many\\b', 問句):
        return '吸附句讀·Q1：非空位問句'
    反 = None if _空位詞.search(問句) else next(((b, c) for a, b, c in _反義對 if a.search(問句)), None)
    if not _空位詞.search(問句) and (not 反):
        return '吸附句讀·Q1：非空位問句'
    if 反:
        m1 = None
        m2 = re.search('(?i)\\bhow\\s+many\\s+([a-z]+)\\s+(?:are|were)\\s+(?:still\\s+)?(\\w+(?:\\s+\\w+)?)\\s*(?:today|now)?\\s*\\?', 問句)
        if m2 and (not next((a for a, b, c in _反義對 if a.search(問句))).search(m2.group(2))):
            m2 = None
    else:
        m1 = re.search('(?i)\\bhow\\s+many\\s+(?:empty|vacant|unoccupied|available|unused|free|open|unfilled)\\s+([a-z]+)\\b', 問句)
        m2 = re.search('(?i)\\bhow\\s+many\\s+([a-z]+)\\s+(?:are|were|remain|are\\s+left)\\s+(?:still\\s+)?(?:empty|vacant|unoccupied|available|unused|free|open|unfilled)\\b', 問句)
    問物 = _幹((m1 or m2).group(1)) if m1 or m2 else None
    if not 問物:
        return '吸附句讀·Q1：無法辨識空位物名'
    候帳 = [(主, 物) for 主, 物 in 讀者.見 if _幹(物) == 問物]
    if len(候帳) != 1:
        return f'吸附句讀·Q1：容量帳不唯一（{len(候帳)}）'
    主, 物 = 候帳[0]
    實, 物號 = (讀者.簿.人號(主), 讀者.簿.物號(物))
    未接 = getattr(讀者, '未接', set()) or set()
    率量 = getattr(讀者, '率量', []) or []
    佔名 = None
    要清未接 = set()
    不佔 = None
    不佔們 = set()
    if not 反:
        for item in 率量:
            名 = item.get('名')
            if 名 in 未接 and item.get('散') and (_幹((item.get('單位') or '').lower()) != 問物) and _表['不佔位狀態'].search(' '.join([' '.join(item.get('詞') or []), _佔用原句(讀者, 名) or ''])):
                不佔們.add(名)
    if len(不佔們) == 1:
        不佔 = next(iter(不佔們))
    if len(未接 - 不佔們) == 1 and len(不佔們) <= 1:
        for item in 率量:
            名 = item.get('名')
            if 名 in 未接 - 不佔們 and item.get('散'):
                詞列 = ' '.join(item.get('詞') or [])
                單位 = (item.get('單位') or '').lower()
                if 反 and 反[0].search(詞列) and (_幹(單位) == 問物):
                    佔名 = 名
                    要清未接 = {名}
                    break
                if not 反 and (item.get('佔用') or _佔用詞.search(詞列) or 單位 in _佔用客體詞):
                    佔名 = 名
                    要清未接 = {名} | 不佔們
                    break
    if 佔名 is None and 未接:
        率候 = [f for f in 讀者.簿.事實 if f[0] == '率' and f[3] in 未接 and (f[5] == 物號)]
        if len(率候) == 1:
            _, _, _, 總名, 底名, _, _ = 率候[0]
            if 未接.issubset({總名, 底名}):
                佔名 = 總名
                要清未接 = {總名, 底名}
    if 佔名 is None and (not 未接):
        他帳 = [(p, o) for p, o in 讀者.見 if (p, o) != (主, 物)]
        if len(他帳) == 1:
            佔主, 佔物 = 他帳[0]
            if _幹(佔物) in _佔用客體詞 or 佔物.lower() in _佔用客體詞:
                佔名 = f'{讀者.簿.人號(佔主)}.{讀者.簿.物號(佔物)}'
    if 佔名 is None and (不佔 and 未接 == {不佔} or not 未接) and any((f[0] == '移轉' and f[3] == 實 and (f[5] == 物號) for f in 讀者.簿.事實)):
        空名 = 讀者.簿.新量名('空')
        讀者.簿.量名[空名] = None
        ID = f'AQ.{len(讀者.簿.事實) + 1}'
        最後t = max((f[2] for f in 讀者.簿.事實 if f[0] == '移轉'))
        讀者.簿.事實.append(('加總', ID, 最後t, f'{實}.{物號}', [空名]))
        讀者.簿.行角色[ID] = '空位補集（吸附句讀；不佔位人數是干擾）'
        if 不佔:
            讀者.未接.discard(不佔)
        讀者.簿.問 = 空名
        return None
    if 佔名 is None:
        return f'吸附句讀·Q1：找不到唯一佔用量（未接={len(未接)}）'
    佔句 = _佔用原句(讀者, 佔名) if 佔名 in (getattr(讀者.簿, '量名', {}) or {}) else None
    if 反 and 佔句 is None:
        return '吸附句讀·Q1：反義補集找不到佔用原句'
    綁 = _佔用綁定(佔句, 問句, 主, 問物, 反[1] if 反 else None)
    if 綁:
        return 綁
    空名 = 讀者.簿.新量名('空')
    讀者.簿.量名[空名] = None
    ID = f'AQ.{len(讀者.簿.事實) + 1}'
    最後t = 0
    for f in 讀者.簿.事實:
        if f[0] == '移轉':
            最後t = max(最後t, f[2])
    讀者.簿.事實.append(('加總', ID, 最後t, f'{實}.{物號}', [佔名, 空名]))
    讀者.簿.行角色[ID] = '空位補集（吸附句讀）'
    for k in 要清未接:
        讀者.未接.discard(k)
    讀者.簿.問 = 空名
    return None

def _讀剩餘收攏問(讀者, 問句: str) -> str | None:
    if not _剩餘問詞.search(問句):
        return '吸附句讀·Q2：非剩餘問句'
    if _空位詞.search(問句):
        return '吸附句讀·Q2：空位問句由 Q1 處理'
    未接 = getattr(讀者, '未接', set()) or set()
    if not 未接:
        return '吸附句讀·Q2：無懸空量'
    已處理率 = False
    率事實 = [f for f in 讀者.簿.事實 if f[0] == '率' and f[3] in 未接]
    for f in 率事實:
        _, fid, _, 總名, 底名, 物號, _ = f
        m句 = re.match('^[A-Za-z]+(\\d+)\\.', str(fid))
        if not m句:
            return '吸附句讀·Q2a：無法回查率句號'
        句號 = int(m句.group(1))
        if 句號 < 0 or 句號 >= len(讀者.句們):
            return '吸附句讀·Q2a：句號越界'
        原句 = 讀者.句們[句號]
        if _不安全句.search(原句):
            return '吸附句讀·Q2a：率句含不安全詞'
        物名 = next((k for k, v in 讀者.簿.物.items() if v == 物號), None)
        if not 物名:
            return '吸附句讀·Q2a：查無率物名'
        for ff in 讀者.簿.事實:
            if ff[0] == '取分':
                mf = re.match('^[A-Za-z]+(\\d+)\\.', str(ff[1]))
                if mf and int(mf.group(1)) > 句號:
                    return '吸附句讀·Q2a：後續含取分事件，不可延後接帳'
        if 物名 == 'dollar':
            向 = _判錢方向(原句)
            if not 向:
                return '吸附句讀·Q2a：錢率句方向不明'
        else:
            失 = bool(_流向失.search(原句))
            得 = bool(_流向得.search(原句))
            if 失 == 得:
                return '吸附句讀·Q2a：率句流向不明或衝突'
            向 = '失' if 失 else '得'
        候帳 = [(主, 物) for 主, 物 in 讀者.見 if 物 == 物名]
        if len(候帳) != 1:
            return f'吸附句讀·Q2a：同物帳不唯一（{len(候帳)}）'
        主, 物 = 候帳[0]
        實 = 讀者.簿.人號(主)
        讀者.t += 1
        ID = f'AQ.{len(讀者.簿.事實) + 1}'
        if 向 == '失':
            讀者.簿.事實.append(('移轉', ID, 讀者.t, 實, '外', 物號, 總名))
        else:
            讀者.簿.事實.append(('移轉', ID, 讀者.t, '外', 實, 物號, 總名))
        讀者.簿.行角色[ID] = f'率流{向}（吸附句讀）'
        讀者.未接.discard(總名)
        讀者.未接.discard(底名)
        已處理率 = True
    已處理錢 = False
    if _找錢數格(讀者):
        if re.search('(?i)\\b(?:how\\s+much\\s+money|how\\s+many\\s+dollars|how\\s+much\\s+(?:does|did|will|is|has)\\s+[a-z]+\\s+have\\s+left)\\b', 問句):
            res = _升帳懸空錢(讀者)
            if res is not None:
                已處理錢 = True
    if not (已處理率 or 已處理錢):
        return '吸附句讀·Q2：無可安全收攏之懸空量'
    if getattr(讀者, '未接', None):
        return f'吸附句讀·Q2：仍有未接量 {sorted(讀者.未接)[:3]}'
    if re.search('(?i)\\b(?:money|dollars?)\\b', 問句):
        候 = [(主, 物) for 主, 物 in 讀者.見 if 物 == 'dollar']
    else:
        m問 = re.search('(?i)\\bhow\\s+(?:many|much)\\s+(?:liters?\\s+of\\s+|kilograms?\\s+of\\s+|kg\\s+of\\s+|gallons?\\s+of\\s+|pounds?\\s+of\\s+)?([a-z]+)\\b', 問句)
        問物 = _幹(m問.group(1)) if m問 else None
        候 = [(主, 物) for 主, 物 in 讀者.見 if 問物 and _幹(物) == 問物]
        if not 候 and len(讀者.見) == 1:
            候 = list(讀者.見)
    if len(候) != 1:
        return f'吸附句讀·Q2：所求帳不唯一（{len(候)}）'
    主, 物 = 候[0]
    m時 = _剩到時問.search(問句.strip())
    if m時:
        u, n, w = (m時['u'] or m時['u2'], m時['n'] or m時['n2'], m時['w'] or m時['w2'])
        if len(率事實) != 1 or 已處理錢:
            return '吸附句讀·Q2：剩到時問只收恰好一條率、沒有錢'
        f率 = 率事實[0]
        原句 = 讀者.句們[int(re.match('^[A-Za-z]+(\\d+)\\.', str(f率[1])).group(1))]
        from 世界事實 import 量綱
        if 量綱(u)[0] != '時間' or not re.search('(?i)\\b(?:every|per|each|an?|one)\\s+' + re.escape(_幹(u)) + '\\b', 原句):
            return '吸附句讀·Q2：剩到時問的時間單位跟率的底不同'
        if w and _幹(w) != _幹(物) and (量綱(w)[1] != 量綱(物)[1]):
            return '吸附句讀·Q2：剩到時問的單位跟帳的物不同'
        實, 物號 = (讀者.簿.人號(主), 讀者.簿.物號(物))
        ID = f'AQ.{len(讀者.簿.事實) + 1}'
        讀者.簿.事實.append(('量', ID, 讀者.t, 實, 物號, F(n)))
        讀者.簿.行角色[ID] = '剩到時問末量（吸附句讀）'
        讀者.簿.問 = f率[4]
        return None
    讀者.簿.問 = f'{讀者.簿.人號(主)}.{讀者.簿.物號(物)}'
    return None

def _讀量詞剩餘問(讀者, 問句: str) -> str | None:
    m = re.search('(?i)\\bhow\\s+many\\s+([a-z]+)\\s+of\\s+([a-z]+)\\s+(?:are|is|were|was)\\s+(?:still\\s+)?(?:left|remaining)\\b(?:\\s+(?:in|on|at)\\s+the\\s+([a-z]+))?\\s*\\?', 問句)
    if not m:
        return '吸附句讀·Q4：非量詞剩餘問句'
    if getattr(讀者, '未接', None):
        return '吸附句讀·Q4：有未接量'
    候 = [(p, o) for p, o in 讀者.見 if _幹(o) in (_幹(m.group(1)), _幹(m.group(2)))]
    if len(候) != 1:
        return f'吸附句讀·Q4：帳不唯一（{len(候)}）'
    主, 物 = 候[0]
    實, 物號 = (讀者.簿.人號(主), 讀者.簿.物號(物))
    if not any((f[0] == '取分' and f[3] == 實 and (f[5] == 物號) and ('分數起帳' in str(讀者.簿.行角色.get(f[1], ''))) for f in 讀者.簿.事實)):
        return '吸附句讀·Q4：帳不是分數起帳開的'
    if m.group(3) and _幹(m.group(3)) != _幹(主):
        return '吸附句讀·Q4：問的位置不是帳主'
    讀者.簿.問 = f'{讀者.簿.人號(主)}.{讀者.簿.物號(物)}'
    return None

def 讀問(讀者, 問句: str) -> str | None:
    快 = _全快照(讀者)
    for fn in (_讀空位補集問, _讀剩餘收攏問, _讀量詞剩餘問):
        因 = fn(讀者, 問句)
        if 因 is None:
            return None
        _全還原(讀者, 快)
    return '吸附句讀：問句不歸吸附卡'
