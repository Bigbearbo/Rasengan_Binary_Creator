# -*- coding: utf-8 -*-
import json
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
from pathlib import Path
import 數詞 as _數詞表
import 題文正規
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.append(str(_HERE))
_參快取 = []
_中 = []

def 開():
    if '--不要讀解_補集代指' in sys.argv:
        return False
    if '--要讀解_補集代指' in sys.argv:
        return True
    e = os.environ.get('補集代指')
    if e in ('0', '1'):
        return e == '1'
    if _參快取:
        return _參快取[0]
    try:
        sys.path.insert(0, str(_HERE.parent.parent / '團隊系統'))
        import 團隊參數
        v = bool(int(團隊參數.get('補集代指_開', 1)))
    except Exception:
        v = False
    _參快取.append(v)
    return v
_讀前快 = []

def 讀前開():
    if '--不要讀解_補集代指讀前' in sys.argv:
        return False
    if '--要讀解_補集代指讀前' in sys.argv:
        return True
    e = os.environ.get('補集代指_讀前')
    if e in ('0', '1'):
        return e == '1'
    if _讀前快:
        return _讀前快[0]
    try:
        sys.path.insert(0, str(_HERE.parent.parent / '團隊系統'))
        import 團隊參數
        v = bool(int(團隊參數.get('補集代指_讀前', 0)))
    except Exception:
        v = False
    _讀前快.append(v)
    return v
_表快 = []

def 詞表():
    if not _表快:
        _表快.append(json.load(open(_HERE / '知識庫' / '補集詞.json', encoding='utf-8')))
    return _表快[0]
_數字 = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100}
_分母 = {'half': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_分 = '(?:(?:a|one|two|three|four)[\\s-]+)?(?:half|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|\\d+\\s*/\\s*\\d+(?:th|rd|nd)?|\\d+(?:\\.\\d+)?\\s*(?:%|percent)'
_錢 = '\\$\\s?(\\d[\\d,]*(?:\\.\\d+)?)|(\\d[\\d,]*(?:\\.\\d+)?)\\s*(?:dollars?|bucks)\\b'
_減動 = 'spend|spends|spent|spending|pay|pays|paid|give|gives|gave|given|use|uses|used|put|puts|invest|invests|invested|donate|donates|donated|lose|loses|lost|eat|eats|ate|sell|sells|sold|send|sends|sent|lend|lends|lent|throw|throws|threw|drink|drinks|drank|allocate|allocates|allocated|set aside|sets aside|budget|budgets|budgeted'
_得動 = 'has|had|have|earns|earned|gets|got|receives|received|saved|saves|won|wins|inherited|inherits|collects|collected|starts with|started with|with'
_人代 = {'he': 'his', 'she': 'her', 'they': 'their', 'him': 'his', 'her': 'her', 'them': 'their'}
_非名 = {'The', 'A', 'An', 'If', 'On', 'In', 'At', 'After', 'Before', 'When', 'Then', 'Each', 'Every', 'His', 'Her', 'Their', 'Its', 'He', 'She', 'They', 'It', 'There', 'This', 'That', 'These', 'Those', 'What', 'How', 'Out', 'Of', 'For', 'From', 'During', 'Last', 'Next', 'Today', 'Yesterday', 'Tomorrow', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Mr', 'Mrs', 'Ms', 'Dr', 'Over', 'Meanwhile', 'Since', 'While', 'Later', 'Also', 'But', 'And', 'So', 'Now', 'Once', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Half', 'All', 'Some', 'Both', 'To', 'As', 'With', 'By', 'Find', 'Calculate', 'Determine', 'Christmas', 'Halloween', 'Easter', 'Valentine'}
_餘 = re.compile("\\b(?:what(?:\\s+is|\\s+was|'s) (?:left|remaining|leftover)(?: over)?|what (?:remains|remained)|what (?:he|she|they) (?:has|had|have) left|the remainder(?: of (?:the|his|her|their) money)?|the rest of (?:the|his|her|their) money|the leftover money|the money (?:that )?(?:is |was )?left(?: over)?|the remaining amount(?: of money)?|the left ?over amount)\\b", re.I)
_分代 = re.compile(f'\\b(?P<f>{_分}) of (?P<r>(?:that|this) (?:amount|money|sum|cash)(?: of money)?|that|this|it)\\b', re.I)
_同 = re.compile('\\bthe same (?:amount|sum)(?: of money)?\\b(?!\\s+(?:as|of|per|each|for each|in each|to each|every|on each|that|which))', re.I)

def _切句(q):
    t = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr|Sr)\\.', '\\1<點>', q)
    句們 = [s.replace('<點>', '.') for s in 題文正規.切句(t.strip(), '舊前瞻錢數') if s.strip()]
    return 句們

def _錢值(s):
    m = re.search(_錢, s)
    if not m:
        return None
    return Fraction((m.group(1) or m.group(2)).replace(',', ''))

def _分值(f):
    f = f.lower().strip()
    m = re.fullmatch('(\\d+)\\s*/\\s*(\\d+)(?:th|rd|nd)?', f)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent)', f)
    if m:
        return Fraction(m.group(1)) / 100
    ws = re.split('[\\s-]+', f)
    n = 1
    if len(ws) == 2:
        n = 1 if ws[0] in ('a', 'one') else _數字.get(ws[0], None)
        if n is None:
            return None
    d = _分母.get(ws[-1].rstrip('s'))
    if d is None:
        return None
    return Fraction(n, d)
_性快 = []

def _性別(名):
    if not _性快:
        try:
            d = json.load(open(_HERE / '知識庫' / '人名性別.json', encoding='utf-8'))
            _性快.append(({x: 'f' for x in d.get('女名', [])}, {x: 'm' for x in d.get('男名', [])}))
        except Exception:
            _性快.append(({}, {}))
    f, m = _性快[0]
    n = 名.lower()
    return 'f' if n in f and n not in m else 'm' if n in m and n not in f else None

def _主詞(句, 人們, 見過, 鎖=None):
    頭 = re.split('\\b(?:has|had|have|is|was|are|were|spends?|spent|gets?|got|earns?|earned|buys?|bought|gives?|gave|pays?|paid|receives?|received|saves?|saved|wins?|won|decides?|decided|wants?|wanted|uses?|used|makes?|made|puts?|invests?|invested)\\b', 句, 1)[0]
    m = re.match('\\s*(?:(?:Then|Later|Next|Now|After that|Afterwards|Finally|Also|So|But|And|However),?\\s+)?(he|she|He|She)\\b', 頭)
    if m:
        性 = 'm' if m.group(1).lower() == 'he' else 'f'
        if _句成.代名統一開():
            return _句成.代名鎖定(m.group(1), 見過, _性別, {} if 鎖 is None else 鎖)['指']
        if len(人們) == 1:
            return 人們[0]
        同 = {p for p in 見過 if _性別(p) == 性}
        未 = {p for p in 見過 if _性別(p) is None}
        return next(iter(同)) if len(同) == 1 and (not 未) else None
    名們 = [m.group(1) for m in re.finditer("\\b([A-Z][a-z]{2,})\\b(?!')", 頭) if not _句成.不是人名(m.group(1), _非名, 句, m.start()) or (_句成.人名統一開() and _句成.大寫稱謂(m.group(1)))]
    if 名們 and _句成.人名統一開():
        連 = {i for i in range(1, len(名們)) if re.search('\\b' + re.escape(名們[i - 1]) + '[ \\t]+' + re.escape(名們[i]) + '\\b', 頭)}
        名們 = [p for i, p in enumerate(名們) if not (i in 連 and _句成.名姓留前(名們[i - 1], p)) and (not (i + 1 in 連 and (not _句成.名姓留前(p, 名們[i + 1]))))]
    if len(名們) >= 1 and (not re.search('\\band\\b', 頭)):
        return 名們[-1]
    return None

def _人名們(q):
    out = []
    for 句 in _切句(q):
        for m in re.finditer('(?<![.?!]\\s)(?<!^)\\b([A-Z][a-z]{2,})\\b', ' ' + 句):
            pass
    for m in re.finditer('\\b([A-Z][a-z]{2,})\\b', q):
        w = m.group(1)
        if _句成.不是人名(w, _非名, q, m.start()) and (not (_句成.人名統一開() and _句成.大寫稱謂(w) and (not re.search('\\b(?:his|her|their|my|our|your|the|a)\\s+$', q[:m.start()], re.I)))):
            continue
        if w not in out:
            out.append(w)
    if _句成.人名統一開():
        out = _句成.併同人(out, q, _性別)[0]
    return out

def _代所有(主, 句, 前句們):
    文 = ' '.join(前句們[-2:] + [句]).lower()
    有 = [p for p in ('he', 'she', 'they') if re.search(f'\\b{p}\\b', 文)]
    if len(有) == 1:
        return _人代[有[0]]
    for p, a in (('his', 'his'), ('her', 'her'), ('their', 'their')):
        if re.search(f'\\b{p}\\b', 文):
            return a
    return None

class _帳:

    def __init__(self):
        self.餘 = {}
        self.起 = {}
        self.起來源 = {}
        self.事 = {}
        self.其他量 = []
        self.壞 = set()

    def 起始(self, 主, v, 來源=None):
        self.起[主] = v
        if 來源 is not None:
            self.起來源[來源] = 主
        self.餘[主] = v
        self.事[主] = 0

    def 減(self, 主, v):
        if 主 not in self.餘:
            return False
        self.餘[主] = None if v is None or self.餘[主] is None else self.餘[主] - v
        self.事[主] += 1
        return True

def _錢們(句):
    out = []
    for m in re.finditer(_錢, 句):
        後 = 句[m.end():m.end() + 30].lower()
        率 = bool(re.match('\\s*(?:a|an|per|each|every)\\s+(?:week|day|month|year|hour|minute|night|piece|item|unit|ticket|person|kg|pound|box|bag)\\b|\\s*/|\\s*each\\b|\\s*apiece\\b', 後))
        out.append((m.start(), m.end(), Fraction((m.group(1) or m.group(2)).replace(',', '')), 率))
    return out

def 解(題):
    綁 = []
    try:
        q2 = _代指(題, 綁)
        q3 = _補集(q2, 綁)
        q3 = _除外(q3, 綁)
        q3 = _時點件數(q3, 綁)
        q3 = _二分問句(q3, 綁)
    except Exception as e:
        綁.append({'型': '例外', '拒': f'{type(e).__name__}: {e}'})
        return (題, 綁)
    return (q3, 綁)

def _代指(題, 綁):
    句們 = _切句(題)
    if not 句們:
        return 題
    人們 = _人名們(題)
    帳 = _帳()
    新句們 = []
    見過 = []
    鎖 = {}
    有改 = False
    for i, 句 in enumerate(句們):
        問 = 句.rstrip().endswith('?')
        主 = _主詞(句, 人們, 見過, 鎖)
        for p in re.findall('\\b([A-Z][a-z]{2,})\\b', 句):
            if p in 人們 and p not in 見過:
                見過.append(p)
        原句 = 句
        if 問:
            新句們.append(句)
            continue
        錢們 = _錢們(句)
        m = _同.search(句)
        if m:
            前 = [x for x in 錢們 if x[1] <= m.start() and (not x[3])]
            來源 = '同句'
            if not 前 and i > 0:
                前 = [x for x in _錢們(句們[i - 1]) if not x[3]]
                來源 = '前一句'
                前文 = 句們[i - 1]
            else:
                前文 = 句
            比較 = re.search('\\b(?:both|each|all|they|together)\\b', 句[:m.start()], re.I) and (not 前)
            比較 = 比較 or re.search('\\b(?:each|every|cost|costs|costing|costed|that|which)\\b[^.,;]{0,30}$', 句[:m.start()], re.I)
            if len(前) == 1 and (not 比較):
                字 = 前文[前[0][0]:前[0][1]]
                if not 字.startswith('$'):
                    字 = 字.strip()
                句 = 句[:m.start()] + 字 + 句[m.end():]
                綁.append({'型': '同量', '原字': m.group(0), '綁到': 字, '值': str(前[0][2]), '主人': 主, '單位': '錢', '句': i, '來源': 來源, '改寫成': 字})
                有改 = True
            else:
                綁.append({'型': '同量', '原字': m.group(0), '拒': f'候選 {len(前)} 個', '句': i, '改寫成': None})
            錢們 = _錢們(句)
        句 = _掃句(句, i, 主, 帳, 綁, 人們, 句們[:i], 錢們, 句 == 原句)
        if 句 != 原句:
            有改 = True
        新句們.append(句)
    if not 有改:
        return 題
    return ' '.join(新句們)
_事式 = re.compile(f'\\b(?P<v>{_減動})\\b(?P<x>[^.;!?]*?)(?=,\\s*(?:and|then|but)\\b|\\s+and\\s+(?:then\\s+)?(?:he|she|they|[A-Z][a-z]+)?\\s*(?:{_減動}|{_得動})\\b|[.;!?]|$)', re.I)

def _掃句(句, i, 主, 帳, 綁, 人們, 前句們, 錢們, 保留原位=True):
    事們 = list(_事式.finditer(句))
    事區 = [(m.start(), m.end()) for m in 事們]
    起主 = 主 if 主 in 人們 else 人們[0] if len(人們) == 1 else 主
    for s, e, v, 率 in 錢們:
        在事 = any((a <= s < b for a, b in 事區))
        if 率 or 在事:
            if not 在事:
                帳.其他量.append((主, v, i, 率))
            continue
        前段 = 句[:s].lower()
        if re.search(f'\\b(?:{_得動}|surprised \\w+ with|gave (?:him|her|them)|ticket for|worth|for)\\b[^,.]*$', 前段) and 起主:
            if 起主 not in 帳.起:
                帳.起始(起主, v, (i, s, e) if 保留原位 else None)
            else:
                帳.其他量.append((起主, v, i, 率))
        else:
            帳.其他量.append((主, v, i, 率))
    新 = 句
    位移 = 0
    for m in 事們:
        x = m.group('x')
        段頭 = m.start('x') + 位移
        mm = _分代.search(x)
        if mm:
            f = _分值(mm.group('f'))
            句前 = 句[:段頭 - 位移 + mm.start()]
            同句 = [x for x in _錢們(句前) if not x[3]]
            if len(同句) == 1 and f is not None and (帳.起來源.get((i, 同句[0][0], 同句[0][1])) is None) and (主 in 帳.餘) and (主 not in 帳.壞):
                字 = 句前[同句[0][0]:同句[0][1]].strip()
                換 = f"{mm.group('f')} of {字}"
                a, b = (段頭 + mm.start(), 段頭 + mm.end())
                新 = 新[:a] + 換 + 新[b:]
                位移 += len(換) - (mm.end() - mm.start())
                綁.append({'型': '分數代指', '原字': mm.group(0), '綁到': '同句前面唯一的字面錢', '值': str(同句[0][2]), '主人': 主, '單位': '錢', '句': i, '改寫成': 換})
                帳.減(主, 同句[0][2] * f)
                continue
            候 = _代候選(帳, 前句們, 句前)
            if len(候) == 1 and f is not None:
                種, 值, 誰 = 候[0]
                if 種 == '起始' and 誰 == 主 and (帳.事.get(誰, 0) == 0):
                    所 = _代所有(誰, 句, 前句們) or 'the'
                    換 = f"{mm.group('f')} of {所} money"
                    a, b = (段頭 + mm.start(), 段頭 + mm.end())
                    新 = 新[:a] + 換 + 新[b:]
                    位移 += len(換) - (mm.end() - mm.start())
                    綁.append({'型': '分數代指', '原字': mm.group(0), '綁到': f'{誰} 的起始錢', '值': str(值), '主人': 誰, '單位': '錢', '句': i, '改寫成': 換})
                    帳.減(誰, 值 * f)
                    continue
                綁.append({'型': '分數代指', '原字': mm.group(0), '綁到': f'{種}', '值': str(值), '主人': 誰, '句': i, '改寫成': None, '拒': '綁到的不是主人當下的全部（不改寫）'})
            else:
                綁.append({'型': '分數代指', '原字': mm.group(0), '拒': f'候選 {len(候)} 個', '句': i, '改寫成': None})
            帳.減(主, None) if 主 in 帳.餘 else None
            帳.壞.add(主)
            continue
        mm = _餘.search(x)
        if mm:
            f = None
            fm = re.search(f'({_分}) of\\s*$', x[:mm.start()], re.I)
            if fm:
                f = _分值(fm.group(1))
            誰們 = [w for w in 帳.餘 if 帳.事.get(w, 0) > 0]
            誰 = 主 if 主 in 帳.餘 else None
            前段 = x[:mm.start()]
            v0 = _錢值(前段)
            if 誰 and v0 is not None and re.search('\\$?\\d[\\d,.]*[^$\\d]*\\b(?:and|then)\\b', 前段, re.I):
                帳.減(誰, v0)
            if 誰 and 帳.事.get(誰, 0) > 0 and (誰 not in 帳.壞):
                值 = 帳.餘[誰]
                換 = 'the remaining money'
                a, b = (段頭 + mm.start(), 段頭 + mm.end())
                新 = 新[:a] + 換 + 新[b:]
                位移 += len(換) - (b - a)
                綁.append({'型': '時點餘額', '原字': mm.group(0), '綁到': f'{誰} 第 {帳.事[誰]} 個事件後的餘額', '值': None if 值 is None else str(值), '主人': 誰, '單位': '錢', '句': i, '改寫成': 換})
                帳.減(誰, None if 值 is None or f is None else 值 * f)
                continue
            因 = '主人不明（或主人沒有起始量）' if not 誰 else '前面有代指沒綁定，餘額不可信' if 誰 in 帳.壞 else '前面沒有用掉的事件'
            綁.append({'型': '時點餘額', '原字': mm.group(0), '拒': 因, '句': i, '改寫成': None, '候選主人': 誰們})
            if 主 in 帳.餘:
                帳.減(主, None)
            continue
        v = _錢值(x)
        if 主 in 帳.餘:
            fm = re.search(f'({_分}) of (?:his|her|their|the) (?:remaining )?money\\b', x, re.I)
            if v is not None:
                帳.減(主, v)
            elif fm and 帳.餘[主] is not None:
                f = _分值(fm.group(1))
                帳.減(主, None if f is None else 帳.餘[主] * f)
            elif re.search('\\b(?:money|it|that)\\b', x, re.I):
                帳.減(主, None)
    return 新

def _代候選(帳, 前句們, 句前):
    候 = []
    for i, 句 in enumerate([*前句們, 句前]):
        for a, b, v, 率 in _錢們(句):
            if 率:
                continue
            誰 = 帳.起來源.get((i, a, b))
            if 誰 is not None and 帳.起[誰] == v:
                候.append(('起始', v, 誰))
            else:
                候.append(('其他', v, None))
    return 候

def _補集(q, 綁):
    if re.search('\\bboth\\b', q, re.I):
        if re.search('\\b(?:Of|Out of) the\\b', q):
            綁.append({'型': '補集', '拒': '兩個子集重疊（both）：走既有容斥，不改寫', '改寫成': None})
        return q
    規 = 詞表().get('句型', [])
    if not re.search('\\b(?:Of|Out of) the\\b', q):
        return q
    try:
        sys.path.insert(0, str(_HERE / '工具'))
        import 句型改寫 as JX
    except Exception:
        return q
    新們 = []
    for 句 in _切句(q):
        if re.match('(?:Of|Out of) the (?:\\d|(?:%s)\\b)' % '|'.join(_數字), 句) and (not 句.rstrip().endswith('?')):
            s2, 用 = JX.改寫迴圈(句, 規, 解壓=False)
            if s2 != 句:
                s2 = re.sub('\\s+([.,?!])', '\\1', s2)
                for u in 用:
                    綁.append({'型': '補集', '原字': u, '綁到': '全部＝Of／Out of 的那一群（字面數）', '改寫成': s2})
                句 = s2
        新們.append(句)
    q2 = ' '.join(新們)
    return q2 if any((b.get('型') == '補集' and b.get('改寫成') for b in 綁)) else q
_數詞 = '\\d+|' + '|'.join(sorted(_數字, key=len, reverse=True))
_除式 = re.compile(f'\\b(?P<all>[Aa]ll)(?: of)? (?P<obj>them|the (?P<n1>[a-z]+)|(?P<pos>his|her|their) (?P<n2>[a-z]+)) except(?: for)? (?P<N>{_數詞})\\b(?! *(?:[a-z]+ +)?(?:who|which|that|of)\\b)')

def _數值(w):
    return int(w) if w.isdigit() else _數字.get(w.lower())

def _單(n):
    return n[:-1] if n.endswith('s') and (not n.endswith('ss')) else n

def _除外(q, 綁):
    if not re.search('\\bexcept\\b', q, re.I):
        return q
    句們 = _切句(q)
    有改 = False
    for i, 句 in enumerate(句們):
        m = _除式.search(句)
        if not m or 句.rstrip().endswith('?'):
            continue
        if len(re.findall(f'\\b(?:{_數詞})\\b', 句, re.I)) != 1:
            綁.append({'型': '除外', '原字': m.group(0), '拒': '句中還有別的數（例外改值？）', '句': i, '改寫成': None})
            continue
        N = _數值(m.group('N'))
        名 = m.group('n1') or m.group('n2')
        if 名:
            候 = [(int(x.group(1)), x.group(2)) for s in 句們[:i] for x in re.finditer('\\b(\\d+) ([a-z]+)\\b', s) if _單(x.group(2)) == _單(名)]
        else:
            候 = [(int(x.group(1)), x.group(2)) for x in re.finditer('\\b(\\d+) ([a-z]+)\\b', 句們[i - 1])] if i else []
            候 = [x for x in 候 if x[1] not in ('percent', 'dollars', 'minutes', 'hours', 'days', 'years', 'times')]
        if len(候) != 1 or N is None or 候[0][0] <= N:
            綁.append({'型': '除外', '原字': m.group(0), '拒': f'全部候選 {len(候)} 個', '句': i, '改寫成': None})
            continue
        T, 名詞 = 候[0]
        值 = T - N
        if m.group('obj') == 'them':
            換 = f'{值} of them'
        elif m.group('pos'):
            換 = f"{值} of {m.group('pos')} {m.group('n2')}"
        else:
            換 = f"{值} {m.group('n1')}"
        新句 = 句[:m.start()] + 換 + 句[m.end():]
        if m.group('all')[0] == 'A' and m.start() == 0:
            新句 = 新句[0].upper() + 新句[1:]
        句們[i] = 新句
        有改 = True
        綁.append({'型': '除外', '原字': m.group(0), '綁到': f'全部 {T} {名詞} − {N}', '值': str(值), '除數': str(N), '句': i, '改寫成': 換})
    return ' '.join(句們) if 有改 else q
_件得 = 'has|had|have|collects|collected|starts with|started with|bought|buys|picks|picked|gets|got|owns|owned|baked|bakes|made|makes'

def _時點件數(q, 綁):
    拒們 = [b for b in 綁 if b.get('型') == '時點餘額' and (not b.get('改寫成'))]
    if not 拒們:
        return q
    句們 = _切句(q)
    人們 = _人名們(q)
    主們, 見過, 鎖 = ([], [], {})
    for s in 句們:
        主們.append(_主詞(s, 人們, 見過, 鎖))
        for p in re.findall('\\b([A-Z][a-z]{2,})\\b', s):
            if p in 人們 and p not in 見過:
                見過.append(p)
    起 = [(i, x.group(1), x.group(2)) for i, s in enumerate(句們) for x in re.finditer(f'\\b(?:{_件得})\\s+(\\d[\\d,]*)\\s+([a-zA-Z]+)\\b', s) if not re.match('(?:dollars?|cents?|bucks|percent|times|hours?|minutes?|days?|weeks?|months?|years?)$', x.group(2), re.I)]
    if len(起) != 1:
        return q
    起句, _n, 名詞 = 起[0]
    有改 = False
    for b in 拒們:
        i = b.get('句')
        if i is None or i < 起句 or 主們[起句] is None or (主們[i] != 主們[起句]):
            continue
        段 = ' '.join(句們[起句:i + 1])
        後 = 段[段.find(名詞) + len(名詞):]
        m = _餘.search(句們[i])
        if not m or not m.group(0).lower().startswith('what') or (not re.search(f'\\b(?:{_減動})\\b[^.?!]*?(?:\\d|\\bof them\\b)', 後[:max(0, len(後) - (len(句們[i]) - m.start()))], re.I)):
            continue
        換 = f'the remaining {名詞}'
        句們[i] = 句們[i][:m.start()] + 換 + 句們[i][m.end():]
        b.update({'改寫成': 換, '綁到': f'起始 {名詞}（第 {起句} 句）之後的餘額', '單位': 名詞, '拒': None})
        有改 = True
    return ' '.join(句們) if 有改 else q
_量詞 = '\\d+(?:\\.\\d+)?\\s*(?:%|percent)|\\d+|half|(?:a|one|two|three)[\\s-]+(?:thirds?|quarters?|fourths?|fifths?)|' + '|'.join(sorted(_數字, key=len, reverse=True))
_二分快 = []

def _二分名詞對():
    if _二分快:
        return _二分快[0]
    對們 = []
    for d in 詞表().get('二分屬性補', {}).get('對', []):
        if d.get('名') in ('男女孩', '男女人'):
            對們.append(d['值'])
    try:
        B = json.load(open(_HERE / '知識庫' / '二分屬性.json', encoding='utf-8'))
        for d in B.get('屬性', []):
            if d.get('名') in ('性別', '成幼'):
                對們.append([[w for w in 邊 if ' ' not in w and '-' not in w] for 邊 in d['值']])
    except Exception:
        pass
    表 = {}
    for a, b in 對們:
        for w in a:
            表[w] = (a, b)
        for w in b:
            表[w] = (b, a)
    _二分快.append(表)
    return 表

def _二分問句(q, 綁):
    句們 = _切句(q)
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return q
    問 = 句們[-1]
    表 = _二分名詞對()
    m = re.match('(?P<pre>(?:.*?,\\s*)?[Hh]ow many )(?P<B>[a-z]+)\\b(?P<rest>[^?]*)\\?\\s*$', 問)
    if not m or m.group('B') not in 表 or re.search('\\d', m.group('rest')):
        return q
    B邊, A邊 = 表[m.group('B')]
    身 = 句們[:-1]
    B式 = '\\b(?:%s)\\b' % '|'.join(map(re.escape, B邊))
    A式 = '|'.join(map(re.escape, sorted(A邊, key=len, reverse=True)))
    量式 = f'\\b(?:{_量詞})\\b'
    if any((re.search(B式, s, re.I) and re.search(量式, s, re.I) for s in 身)):
        return q
    A們 = [(i, x) for i, s in enumerate(身) for x in re.finditer(f'(?P<qty>{_量詞})(?: of (?:them|the [a-z]+|(?:his|her|their) [a-z]+))? (?P<be>are|were) (?P<A>{A式})\\b', s, re.I)]
    if len(A們) != 1:
        if A們:
            綁.append({'型': '二分問句', '原字': m.group('B'), '拒': f'A 邊數量句 {len(A們)} 個', '改寫成': None})
        return q
    i, x = A們[0]
    排除 = set(B邊) | set(A邊) | {'percent', 'times', 'dollars', 'minutes', 'hours', 'days', 'weeks', 'months', 'years'}
    候 = []
    for s in 身[:i] + [身[i][:x.start()]]:
        for y in re.finditer(f"\\b(?:\\d+|{'|'.join(_數字)}) ([a-z]+s)\\b", s):
            if y.group(1) not in 排除 and y.group(1) not in 候:
                候.append(y.group(1))
    if len(候) != 1:
        綁.append({'型': '二分問句', '原字': m.group('B'), '拒': f'全部名詞候選 {len(候)} 個', '改寫成': None})
        return q
    全 = 候[0]
    rest = m.group('rest').strip()
    if rest and (not re.fullmatch('(?:are|were) (?:there|in (?:the|his|her|their) [a-z]+)(?: [a-z]+)?', rest, re.I)):
        if not any((rest.lower() in s.lower() and re.search(B式, s, re.I) and (not re.search(量式, s, re.I)) for s in 身)):
            綁.append({'型': '二分問句', '原字': m.group('B'), '拒': '問句 B 有述語、題身沒有 B 的定義句', '改寫成': None})
            return q
    換 = f"{m.group('pre')}{全} {x.group('be').lower()} not {x.group('A')}?"
    句們[-1] = 換
    綁.append({'型': '二分問句', '原字': m.group('B'), '綁到': f"全部 {全} − {x.group('A')}（{x.group('qty')}）", '句': len(句們) - 1, '改寫成': 換})
    return ' '.join(句們)

def _收(q, q2, r2, ER):
    if r2.get('status') != 'ok' or r2.get('推測') or r2.get('value') is None:
        return (False, '沒答')
    v = Fraction(str(r2['value']))
    if v < 0:
        return (False, '負數')
    程 = [str(x) for x in r2.get('過程', ())]
    if any(('主答欄晉升' in x or '【未用' in x or '【推測】' in x for x in 程)):
        return (False, '過程有晉升／未用／推測')
    if v.denominator != 1 and re.search('\\bhow many\\b', q2.split('.')[-1], re.I):
        return (False, 'how many 答非整數')
    數 = lambda s: sorted(re.findall('\\d[\\d,]*(?:\\.\\d+)?', s))
    if not set(數(q)) <= set(數(q2)):
        return (False, '改寫丟了數')
    import 英文讀解_數字出處 as _出處

    def 擾(x):
        _中.append(1)
        try:
            return ER._出處擾動解(x)
        finally:
            _中.pop()
    沒, 錢干 = _出處.缺(q2, r2, ER.EJ.數字詞, 擾)
    if 沒 or 錢干:
        return (False, f'數沒角色 {沒 or 錢干}')
    return (True, '')
_代型 = ('同量', '分數代指', '時點餘額', '除外', '例外')

def 前處理(q):
    try:
        q2, 綁 = 解(q)
    except Exception:
        return (q, [])
    if q2 == q:
        return (q, 綁)
    if any((b.get('型') in _代型 and (not b.get('改寫成')) for b in 綁)):
        return (q, 綁)
    if any((b.get('型') == '時點餘額' and b.get('改寫成') for b in 綁)):
        q2 = re.sub('\\b(?:a|one) quarter of the remaining money\\b', '1/4 of the remaining money', q2)

        def 補動(m):
            v = re.findall(f'\\b({_減動})\\b', m.group(1), re.I)
            return m.group(0) if not v else f'{m.group(1)}{m.group(2)}{v[-1]} {m.group(3)}'
        q2 = re.sub(f'([^.?!]*?\\$\\d[^.?!]*?)(\\band then |, then )((?:{_分}) of the remaining money)', 補動, q2, flags=re.I)
    數 = lambda s: set(re.findall('\\d[\\d,]*(?:\\.\\d+)?', s))
    除 = {b['除數'] for b in 綁 if b.get('型') == '除外' and b.get('改寫成')}
    if not 數(q) <= 數(q2) | 除:
        return (q, 綁)
    return (q2, 綁)
_量綱單位 = {'長度': ('foot', 'feet', 'inch', 'inches', 'yard', 'yards', 'mile', 'miles', 'meter', 'meters', 'metre', 'metres', 'centimeter', 'centimeters', 'millimeter', 'millimeters', 'kilometer', 'kilometers', 'km', 'cm', 'mm', 'm', 'ft', 'blocks', 'block'), '時間': ('second', 'seconds', 'minute', 'minutes', 'hour', 'hours', 'day', 'days', 'week', 'weeks', 'month', 'months', 'year', 'years'), '重量': ('pound', 'pounds', 'ounce', 'ounces', 'gram', 'grams', 'kilogram', 'kilograms', 'kg', 'g', 'lb', 'lbs', 'oz', 'ton', 'tons'), '容量': ('liter', 'liters', 'litre', 'litres', 'milliliter', 'milliliters', 'ml', 'gallon', 'gallons', 'quart', 'quarts', 'pint', 'pints', 'cup', 'cups'), '溫度': ('degree', 'degrees'), '錢': ('dollar', 'dollars', 'cent', 'cents')}
_量綱名詞 = {'長度': ('distance', 'length', 'height', 'width', 'depth', 'perimeter', 'circumference'), '時間': ('time', 'duration'), '重量': ('weight',), '容量': ('volume', 'capacity'), '溫度': ('temperature',), '錢': ('cost', 'price', 'bill', 'fee', 'fare'), '面積': ('area',)}
_量綱句 = re.compile('^(?P<代>It|it|That|that|This|this) (?P<動>is|was|measures|measured|weighs|weighed|costs|cost|lasts|lasted|took|takes|came to|comes to) (?:about |only |exactly |approximately |around |just )?(?P<量>\\$\\s?\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)?(?: (?P<單>square [a-z]+|[a-z]+))?)(?: (?P<形>long|wide|tall|high|deep|heavy|away|in total|in all|altogether))?\\s*[.!]?$')
_名片介 = "(?: (?:from|to|of|between|across|around|along|and) (?:the |her |his |their |its |my |our |a |an )?[A-Za-z'’]+(?: (?!(?:from|to|of|between|across|around|along|and|is|was|were|are)\\b)[a-z]+)?)*"

def 量綱開():
    if '--不要讀解_量綱代指' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('量綱代指')
    except Exception:
        v = os.environ.get('量綱代指')
    return str(v) not in ('0', 'False', 'false')

def _維度(m):
    if m.group('量').startswith('$'):
        return '錢'
    u = (m.group('單') or '').lower()
    if u.startswith('square '):
        return '面積'
    for k, v in _量綱單位.items():
        if u in v:
            return k
    return None

def 量綱代指(q):
    句們 = _切句(q)
    if len(句們) < 2:
        return (q, [], [])
    綁們, 報們, 改 = ([], [], {})
    for i, s in enumerate(句們[1:], 1):
        m = _量綱句.match(s.strip())
        if not m:
            continue
        維 = _維度(m)
        if 維 is None:
            continue
        名們 = []
        量們 = 0
        for j in range(i - 1, -1, -1):
            前 = 句們[j]
            for n in re.finditer('\\b(?:[Tt]he|[Hh]er|[Hh]is|[Tt]heir|[Ii]ts|[Mm]y|[Oo]ur) (?:total |whole |entire )?(?:' + '|'.join(_量綱名詞.get(維, ())) + ')\\b' + _名片介, 前):
                名們.append((j, n.group(0)))
            if 維 == '錢':
                量們 += len(re.findall('\\$\\s?\\d', 前))
            else:
                量們 += len(re.findall('\\b\\d[\\d,]*(?:\\.\\d+)? (?:' + '|'.join(_量綱單位.get(維, ())) + ')\\b', 前))
        原字 = m.group('代')
        if len(名們) == 1 and 量們 == 0:
            片 = 名們[0][1]
            片 = re.sub('^[A-Za-z]+', 'The' if 原字[0].isupper() else 'the', 片)
            新 = 片 + s.strip()[len(原字):]
            改[i] = 新
            綁們.append({'型': '量綱代指', '原字': 原字, '維度': 維, '綁到': 名們[0][1], '句': s.strip(), '改寫成': 新})
            報們.append(f"代指：{原字}（{m.group('量')}＝{維}）→ {名們[0][1]}（第 {名們[0][0] + 1} 句）")
        else:
            因 = '前面沒有同維度名詞' if not 名們 else f'同維度候選 {len(名們)} 個名詞＋{量們} 個量'
            綁們.append({'型': '量綱代指', '原字': 原字, '維度': 維, '綁到': None, '句': s.strip(), '改寫成': None, '拒': 因})
            報們.append(f"代指未綁：{原字}（{m.group('量')}＝{維}）{因}")
    if not 改:
        return (q, 綁們, 報們)
    q2 = q
    for i, 新 in 改.items():
        q2 = q2.replace(句們[i].strip(), 新, 1)
    return (q2, 綁們, 報們)
_趟動 = '(?:walk|run|drive|ride|travel|jog|swim|bike|cycle|skate|hike)'

def 趟數開():
    if '--不要讀解_距離趟數' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('距離趟數')
    except Exception:
        v = os.environ.get('距離趟數')
    return str(v) not in ('0', 'False', 'false')

def 距離趟數(q):
    if re.search('\\b(?:back|round[- ]trips?|returns?|returned|both ways|there and back)\\b', q, re.I):
        return (q, [])
    句們 = _切句(q)
    if len(句們) < 2 or not 句們[-1].strip().endswith('?'):
        return (q, [])
    問 = 句們[-1].strip()
    距 = [(i, m) for i, s in enumerate(句們[:-1]) for m in [re.match('^The distance from (?:the |her |his |their |my |our )?[a-z ]+? to (?:the |her |his |their |my |our )?(?P<B>[a-z ]+?) (?:is|was|measures|measured) (?:about |exactly )?(?P<D>\\d+(?:\\.\\d+)?) (?P<U>[a-z]+)\\s*\\.?$', s.strip())] if m]
    if len(距) != 1:
        return (q, [])
    i, m = 距[0]
    U = m.group('U')
    if U not in _量綱單位['長度']:
        return (q, [])
    mq = re.match('^How (?:many|much) (?P<U>[a-z]+) (?:will|would|does|did|do|can) (?P<P>(?:Mr|Mrs|Ms|Dr)\\. [A-Z][a-z]+|[A-Z][a-z]+|he|she|they|you|we) (?P<V>' + _趟動 + ')\\b', 問)
    if not mq or mq.group('U') != U:
        return (q, [])
    頭 = m.group('B').split()[-1]
    mk = re.search('\\b(?:goes|go|went|walks|walk|runs|run|drives|drive|rides|ride|travels|travel) to (?:the |her |his |their |my |our )?(?:[a-z]+ )*?' + re.escape(頭) + ' (?P<k>\\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) times\\b', 問)
    if not mk:
        return (q, [])
    P = mq.group('P')
    主 = P if P[0].isupper() else None
    if 主 is None:
        人 = re.match('^((?:Mr|Mrs|Ms|Dr)\\. [A-Z][a-z]+|[A-Z][a-z]+)\\b', 句們[0].strip())
        if not 人 or 人.group(1) in ('The', 'It', 'A', 'An', 'There', 'This'):
            return (q, [])
        主 = 人.group(1)
    V = mq.group('V')
    V3 = V + ('es' if V.endswith(('sh', 'ch', 's', 'x', 'z', 'o')) else 's')
    新句 = f"{主} {V3} {m.group('D')} {U} on each trip."
    新問 = 問[:mk.start()] + f"makes {mk.group('k')} trips" + 問[mk.end():]
    q2 = q.replace(句們[i].strip(), 新句, 1).replace(問, 新問, 1)
    if q2 == q:
        return (q, [])
    return (q2, [f"距離趟數：{句們[i].strip()} → {新句}；{mk.group(0)} → makes {mk.group('k')} trips（單程每趟 {m.group('D')} {U}）"])

def 掛(q, r):
    if r.get('status') == 'ok' or _中 or (not 開()):
        return r
    try:
        q2, 綁 = 解(q)
    except Exception:
        return r
    if q2 == q:
        return r
    import 英文讀解 as ER
    _中.append(1)
    try:
        r2 = ER.解(q2)
    except Exception:
        return r
    finally:
        _中.pop()
    try:
        收, 因 = _收(q, q2, r2, ER)
    except Exception:
        return r
    if not 收:
        return r
    綁說 = '；'.join((f"{b.get('原字')}→{b.get('改寫成')}（{b.get('綁到')}={b.get('值')}）" for b in 綁 if b.get('改寫成')))
    return dict(r2, 過程=list(r2.get('過程', [])) + [f'（補集代指：{綁說}｜{q2[:200]}）'])
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            q2, b = 解(a)
            print(q2)
            for x in b:
                print('  ', json.dumps(x, ensure_ascii=False))
