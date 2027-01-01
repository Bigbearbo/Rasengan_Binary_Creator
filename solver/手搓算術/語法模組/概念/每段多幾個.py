# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 單位換算
import 數詞
import 詞形
from 基本.查 import 字式
_主 = '(?:[A-Z][a-z]+(?: [A-Z]\\b)?|(?:[Tt]he|[Hh]is|[Hh]er|[Aa]n?) (?:[a-z]+ )??[a-z]+)'
_段 = f"(?:{字式('一段時間')})"
_每段 = f"(?:an?|per|{字式('每一個')}) (?P<段>{_段})"
_數 = '\\$?\\d+(?:\\.\\d+)?'
_物 = '[a-z]+(?: (?!more|less|fewer|than|an?\\b|per|each|every)[a-z]+)?'
_本來 = re.compile(f'^(?P<主>{_主}) (?P<動>[a-z]+) (?P<幾>{_數})(?: (?P<物>{_物}))? {_每段}\\.$')
_多 = '(?P<多>more|less|fewer|extra)'
_比們 = [re.compile(f'^(?P<主>That is|This is|It is|{_主})(?: (?P<動>[a-z]+))? {中} than (?P<誰>{_主})(?: (?:does|did|earns?|makes?|is|do))?{尾}\\.$') for 中, 尾 in ((f'(?P<幾>{_數})(?: (?P<物>{_物}))? {_多} {_每段}', ''), (f'(?P<幾>{_數})(?: (?P<物>{_物}))? {_每段} {_多}', ''), (f'(?P<幾>{_數}) {_多} (?P<物>{_物}) {_每段}', ''), (f'(?P<幾>{_數}) {_多} (?P<物>{_物})', f' {_每段}'), (f'(?P<幾>{_數})(?: (?P<物>{_物}))? {_多}', f' {_每段}'))]
_倍 = '(?P<倍>twice|half|(?P<倍數>\\d+|three|four|five) times) as (?:much|many|fast)'
_倍們 = [re.compile(f'^(?P<主>{_主}) (?P<動>[a-z]+) {_倍}(?: (?P<物>{_物}))?{中} as (?P<誰>{_主})(?: (?:does|did|do))?{尾}\\.$') for 中, 尾 in ((f' {_每段}', ''), ('', f' {_每段}'))]

def _人(w: str) -> str:
    return re.sub('^(?:the|an?|his|her) ', '', w.lower())

def _寫(v: F, 錢: bool) -> str:
    if v.denominator == 1:
        return str(v)
    return f'{float(v):.2f}'.rstrip('0') if 錢 and (v * 100).denominator == 1 else ''

def _拆(句們: list) -> list:
    出 = []
    for s in 句們:
        m = re.match('^(?P<前>.+?),? (?:and|while|but) (?P<後>.+)$', s)
        後 = m and m['後'][0].upper() + m['後'][1:]
        出 += [m['前'] + '.', 後] if m and (_哪種比(後) or _本來.match(後)) and _本來.match(m['前'][0].upper() + m['前'][1:] + '.') else [s]
    return 出

def _哪種比(s: str):
    return next((m for 式 in (*_比們, *_倍們) if (m := 式.match(s))), None)

def 換(描述們: list, 問: str) -> tuple:
    if (改 := _循環統一換(描述們, 問)):
        return 改
    if (改 := _多態循環換(描述們, 問)):
        return 改
    if (改 := _等差統一換(描述們, 問)):
        return 改
    if not any((_哪種比(s) or re.search(' (?:than|as) [A-Zth]', s) for s in 描述們)):
        return _做的快慢(描述們, 問)
    句們 = _拆(描述們)
    比 = [(i, m) for i, s in enumerate(句們) if (m := _哪種比(s))]
    if len(比) != 1:
        return (描述們, 問)
    i, m = 比[0]
    欄 = m.groupdict()
    本 = [(k, b) for k, s in enumerate(句們) if k != i and (b := _本來.match(s)) and (b['段'] == m['段'])]
    指前 = m['主'] in ('That is', 'This is', 'It is')
    if 指前 and (not (本 and 本[-1][0] == i - 1)):
        return (描述們, 問)
    乙 = 本[-1][1]['主'] if 指前 else m['主']
    甲本 = [b for _, b in 本 if _人(b['主']) == _人(m['誰'])]
    乙本 = [b for _, b in 本 if _人(b['主']) == _人(乙)]
    if len(甲本) + len(乙本) != 1 or _人(乙) == _人(m['誰']):
        return (描述們, 問)
    b, 倒 = ((甲本 or 乙本)[0], not 甲本)
    錢 = b['幾'].startswith('$') or (b['物'] or '').startswith('dollar')
    物 = 欄.get('物') or ''
    if 物 and 物 not in ('money', 'as') and (not (錢 and 物.startswith('dollar'))) and (詞形.單(物.split()[-1]) != 詞形.單((b['物'] or '').split()[-1] if b['物'] else '')):
        return (描述們, 問)
    原 = F(b['幾'].lstrip('$'))
    if 欄.get('倍'):
        k = {'twice': F(2), 'half': F(1, 2)}.get(m['倍']) or F({'three': 3, 'four': 4, 'five': 5}.get(m['倍數'], m['倍數']))
        v = 原 / k if 倒 else 原 * k
    else:
        差 = F(m['幾'].lstrip('$')) * (1 if m['多'] in ('more', 'extra') else -1)
        v = 原 - 差 if 倒 else 原 + 差
    if v <= 0 or not (寫 := _寫(v, 錢)):
        return (描述們, 問)
    誰 = m['誰'] if 倒 else 乙
    新 = f"{誰[0].upper()}{誰[1:]} {b['動']} {('$' if b['幾'].startswith('$') else '')}{寫}{(' ' + b['物'] if b['物'] else '')} {('an' if m['段'] == 'hour' else 'a')} {m['段']}."
    return _做的快慢([*句們[:i], 新, *句們[i + 1:]], 問)
_裝得快 = re.compile(f'\\b(fills?|filled)(?= {_數} [a-z]+(?: [a-z]+)? (?:an?|per|each|every) {_段}\\b)')

def _做的快慢(描述們: list, 問: str) -> tuple:
    新 = [_裝得快.sub(lambda m: {'fill': 'make', 'fills': 'makes', 'filled': 'made'}[m[1]], s) for s in 描述們]
    if 新 == 描述們 or any((re.search('\\bfill(?:s|ed)?\\b', s) for s in 新)) or (not re.search('^How many .*\\bfill(?:ed)?\\b', 問)):
        return (描述們, 問)
    return (新, re.sub('\\b(?:(are|were|be) )?fill(?:ed)?\\b', lambda m: f'{m[1]} made' if m[1] else 'make', 問))
_數詞表 = {'zero': 0, **{w: v for w, v in 數詞.整數詞(打=False).items() if v <= 20}}
_序詞表 = {**{w: k for k, w in enumerate(數詞.第幾字) if w}, 'bottom': 1}
_格詞 = f"row|layer|level|tier|step|term|number|shelf|box|{字式('一段時間')}"
_數詞式 = f"(?:\\d+(?:\\.\\d+)?|{'|'.join(_數詞表)})"
_序詞式 = f"(?:{'|'.join(_序詞表)}|\\d+(?:st|nd|rd|th))"
_正整詞 = f"(?:\\d+|{'|'.join((w for w, v in _數詞表.items() if v))})"

def _轉數(s: str):
    s = s.lower().strip()
    if s in _數詞表:
        return F(_數詞表[s])
    if s in _序詞表:
        return F(_序詞表[s])
    if (m := re.match('^(\\d+(?:\\.\\d+)?)(?:st|nd|rd|th)?$', s)):
        return F(m[1])
    return None

def _序後綴(n: int) -> str:
    return {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10 if n % 100 not in (11, 12, 13) else 0, 'th')

def _寫數(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else str(float(v))

def _抽項表(全: str) -> tuple:
    項表 = {}
    格 = ''
    物 = ''
    子句們 = [c.strip() for c in re.split('[.;]|,\\s*(?:and\\s+)?|\\band\\b', 全) if c.strip()]
    式前 = re.compile(f'(?i)\\b(?:(?:the )?(?P<序1>{_序詞式}) (?P<格1>{_格詞})|(?P<格2>{_格詞}) (?P<號2>{_正整詞})) (?:has|have|contains?|holds?) (?P<量>{_數詞式})(?: (?P<物>[a-z]+))?\\b')
    式後 = re.compile(f'(?i)(?P<量>{_數詞式}) (?P<物>[a-z]+(?:-[a-z]+)?) (?:(?:tall|long|high|wide|heavy|are|is|[a-z]+(?:s|ed|ing)?) )?(?:in|on|at)?\\s*(?:(?:the )?(?P<序1>{_序詞式}) (?P<格1>{_格詞})|(?P<格2>{_格詞}) (?P<號2>{_正整詞}))\\b')
    式起 = re.compile(f'(?i)\\b(?:starts|begins) (?:at|with) (?P<量>{_數詞式})\\b')
    for c in 子句們:
        for m in 式前.finditer(c):
            if re.search(f"(?i)\\b{字式('比多少')}\\b", c[m.end('量'):m.end('量') + 12]):
                continue
            idx = _轉數(m['序1'] or m['號2'])
            val = _轉數(m['量'])
            if idx is not None and val is not None and (idx.denominator == 1):
                項表[int(idx)] = val
                格 = 格 or (m['格1'] or m['格2']).lower()
                if m['物'] and m['物'].lower() not in ('and', 'or', 'in', 'on', 'with', 'more', 'less', 'fewer'):
                    物 = 物 or m['物'].lower()
        for m in 式後.finditer(c):
            if re.fullmatch(f"(?i){字式('比多少')}|extra", m['物']):
                continue
            idx = _轉數(m['序1'] or m['號2'])
            val = _轉數(m['量'])
            if idx is not None and val is not None and (idx.denominator == 1):
                項表[int(idx)] = val
                格 = 格 or (m['格1'] or m['格2']).lower()
                物 = 物 or m['物'].lower()
    if not 項表:
        if (m := 式起.search(全)):
            val = _轉數(m['量'])
            if val is not None:
                項表[1] = val
                格 = 'number'
                物 = 'numbers'
    return (項表, 格, 物)

def _抽公差(全: str) -> tuple:
    m_多 = re.search(f'(?i)\\b(?P<量>{_數詞式}) (?P<向>more|fewer|less) (?:[a-z]+ )?than (?:in )?(?:the )?(?:previous|prior|preceding|{_格詞} (?:before|below))', 全)
    if m_多:
        d = _轉數(m_多['量'])
        if d is not None:
            d = d if m_多['向'].lower() == 'more' else -d
            m_後 = re.search(f'(?i)\\b(?:each of )?the next (?P<多項>{_正整詞}) (?:{_格詞})s?\\b', 全)
            總 = 1 + int(_轉數(m_後['多項'])) if m_後 else None
            return (d, 總)
    m_增 = re.search(f'(?i)\\bwith (?P<量>{_數詞式}) (?P<向>more|fewer|less) [a-z]+ in (?:each|every) (?:{_格詞})\\b', 全)
    if m_增:
        d = _轉數(m_增['量'])
        if d is not None:
            return (d if m_增['向'].lower() == 'more' else -d, None)
    m_升 = re.search(f'(?i)\\b(?P<動>goes up|rises|increases|adds?|grows?|decreases|drops|goes down|falls|subtracts?|shrinks?)(?: by)? (?P<量>{_數詞式})(?: [a-z]+(?:-[a-z]+)?)? (?:(?:for|in|to get) (?:each|every)|each|every)\\b', 全)
    if m_升:
        d = _轉數(m_升['量'])
        if d is not None:
            降 = m_升['動'].lower() in ('decreases', 'drops', 'goes down', 'falls', 'subtract', 'subtracts', 'shrink', 'shrinks')
            return (-d if 降 else d, None)
    m_短 = re.search(f'(?i)\\b(?:each|every) (?:{_格詞}) (?:up|down|above|below|after|later|next) has (?P<量>{_數詞式}) (?P<向>more|fewer|less)\\b', 全)
    if m_短:
        d = _轉數(m_短['量'])
        if d is not None:
            return (d if m_短['向'].lower() == 'more' else -d, None)
    return (None, None)

def _等差統一換(描述們: list, 問: str):
    全 = ' '.join(描述們)
    問幾 = re.search(f'(?i)\\b(?:how (?:many [a-z]+(?:-[a-z]+)?|tall|long|high|wide) (?:are|is|does|did) (?:.*?\\b(?:in|on|at)\\s+)?|what is )(?:the )?(?:(?P<序1>{_序詞式}) (?:{_格詞})|(?:{_格詞}) (?P<號2>{_正整詞}))\\b', 問)
    問合 = bool(re.search(f'(?i)\\b(?:in all|total|altogether|in the (?P<總詞>{_正整詞}) (?:{_格詞})s)\\b', 問))
    if not 問幾 and (not 問合):
        return None
    項表, 格, 物 = _抽項表(全)
    if not 項表 or not 格:
        return None
    d, 總項 = _抽公差(全)
    續 = bool(re.search('(?i)\\b(?:and so on|pattern continues|continues)\\b', 全))
    if d is None:
        if len(項表) >= 3 and 續:
            鍵 = sorted(項表.keys())
            差們 = {(項表[鍵[i + 1]] - 項表[鍵[i]]) / (鍵[i + 1] - 鍵[i]) for i in range(len(鍵) - 1)}
            if len(差們) == 1:
                d = next(iter(差們))
        if d is None:
            return None
    鍵 = sorted(項表.keys())
    if len(鍵) >= 2:
        if any((項表[鍵[i + 1]] - 項表[鍵[i]] != d * (鍵[i + 1] - 鍵[i]) for i in range(len(鍵) - 1))):
            return None
    k0 = 鍵[0]
    a1 = 項表[k0] - d * (k0 - 1)
    if a1 < 0:
        return None
    物 = 物 or ('numbers' if 格 == 'number' else 'items')
    if 問幾:
        k = int(_轉數(問幾['序1'] or 問幾['號2']))
        if k < 1:
            return None
        if 格 == 'number':
            列 = ', '.join((_寫數(a1 + d * i) for i in range(4)))
            return ([f'A pattern begins {列}.'], f'What is the {k}{_序後綴(k)} number?')
        a2 = a1 + d
        a3 = a1 + 2 * d
        return ([f'There are {_寫數(a1)} {物} in the first {格}, {_寫數(a2)} {物} in the second {格}, and {_寫數(a3)} {物} in the third {格}.', 'The pattern continues.'], f'How many {物} are in the {k}{_序後綴(k)} {格}?')
    if 問合:
        m_問總 = re.search(f'(?i)\\bin the (?P<總詞>{_正整詞}) (?:{_格詞})s\\b', 問)
        N = 總項 or (int(_轉數(m_問總['總詞'])) if m_問總 else None)
        if N is None:
            return None
        格複 = 格 + 's' if not 格.endswith('s') else 格
        詞 = 'fewer' if d < 0 else 'more'
        return ([f'There are {N} {格複} of {物}.', f'The bottom {格} has {_寫數(a1)} {物} and each {格} above has {_寫數(abs(d))} {詞} {物}.'], f'How many {物} are there in all?')
    return None

def _循環統一換(描述們: list, 問: str):
    if len(描述們) != 1:
        return None
    s = 描述們[0]
    m_問 = re.search('(?i)(?:for )?how many (?P<u問>days?|hours?|minutes?) (?:does|is) (?P<誰>the [a-z]+|she|he|it) (?P<動>work|run|on)\\b.*?in (?P<N>\\d+) (?P<u總>days?|hours?|minutes?|weeks?)\\?', 問)
    if not m_問:
        return None
    u問單 = m_問['u問'].lower().rstrip('s')
    u總單 = m_問['u總'].lower().rstrip('s')
    N = int(m_問['N'])
    if u問單 == 'day' and u總單 == 'week':
        N *= 7
        u總單 = 'day'
    if u問單 != u總單:
        return None
    a = b = T = None
    主 = ''
    動 = m_問['動'].lower()
    if (m1 := re.match(f'^(?P<主>(?:A |The )?[A-Z]?[a-z]+) (?:works|runs|is on(?: for)?) (?P<a>\\d+) {u問單}s?(?:,? and)?(?: then)? (?:rests|stops|(?:is )?off(?: for)?) (?P<b>\\d+) {u問單}s?(?:,? (?:over and over|again and again))?\\.$', s)):
        主, a, b = (m1['主'], int(m1['a']), int(m1['b']))
        T = a + b
    elif (m2 := re.match(f'^(?P<主>A [a-z]+) has a (?P<T>\\d+)-{u問單} schedule that repeats: (?P<a>\\d+) {u問單}s? (?:on|running|working)(?:,| and)(?: then)? (?P<b>\\d+) {u問單}s? (?:off|resting|idle)\\.$', s)):
        主, T, a, b = (m2['主'], int(m2['T']), int(m2['a']), int(m2['b']))
        if a + b != T:
            return None
    elif (m3 := re.match(f'^Every (?P<T>\\d+) {u問單}s? (?P<主>(?:a |the )?[a-z]+) (?:works|runs|is on(?: for)?) (?P<a>\\d+) {u問單}s?(?:,? and)? (?:is off|rests|stops) (?P<b>\\d+) {u問單}s?\\.$', s)):
        T, 主, a, b = (int(m3['T']), m3['主'][0].upper() + m3['主'][1:], int(m3['a']), int(m3['b']))
        if a + b != T:
            return None
    if not 主 or T <= 0 or N % T != 0:
        return None
    if 動 == 'on':
        動動詞, 誰輸出 = ('work', m_問['誰'])
        動三 = 'works'
    else:
        動動詞, 誰輸出 = (動, m_問['誰'])
        動三 = {'work': 'works', 'run': 'runs'}[動]
    return ([f'{主} {動三} {a} {u問單}s in every {T} {u問單}s.'], f'In {N} {u問單}s, how many {u問單}s does {誰輸出} {動動詞}?')
_數詞片段 = f"(?:\\d+(?:\\.\\d+)?|{'|'.join(sorted((w for w in 數詞.整數詞(打=False)), key=len, reverse=True))})"
_時間詞 = f"(?:{字式('一段時間')})s?"
_循環提示 = re.compile('(?i)\\b(?:again and again|over and over|repeating|repeats?(?: a \\d+[- ]' + _時間詞 + ' cycle| the cycle| every \\d+ ' + _時間詞 + ')?|alternates?)\\b')
_狀態詞 = '[a-z]+(?:-[a-z]+)?'
_態先式 = re.compile(f'(?i)\\b(?P<態>{_狀態詞}) for (?P<量>{_數詞片段}) (?P<單>{_時間詞})\\b')
_時先式 = re.compile(f'(?i)\\b(?P<量>{_數詞片段}) (?P<單>{_時間詞}) (?:of )?(?P<態>{_狀態詞})\\b')
_停用狀態 = frozenset({'and', 'or', 'then', 'for', 'in', 'on', 'of', 'to', 'a', 'an', 'the', 'over', 'again', 'each', 'every', 'per', 'total', 'all', 'cycle', 'cycles', 'repeating', 'repeats', 'repeat', 'followed', 'by', 'it', 'is', 'are', 'was', 'were', 'does', 'did', 'with', 'from', 'at', 'after', 'before', 'if', 'when', 'during', 'within', 'next', 'first', 'last', 'more', 'less'})
_寫明週期式 = re.compile(f'(?i)\\b(?:(?P<量1>{_數詞片段})[- ](?P<單1>{_時間詞}) cycle|repeats? every (?P<量2>{_數詞片段}) (?P<單2>{_時間詞}))\\b')
_總窗式 = re.compile(f'(?i)\\b(?:in|over|during|for|within|out of) (?:the )?(?:first |next )?(?P<量>{_數詞片段}) (?P<單>{_時間詞})\\b')
_問時式 = re.compile(f'(?i)^(?:(?:in|over|during|for) (?:the )?(?:first |next )?{_數詞片段} {_時間詞},?\\s*)?(?:for )?how many (?P<單>{_時間詞})\\b')

def _抽循環態(句: str) -> tuple[list[tuple[str, F]], str] | None:
    態先 = []
    for m in _態先式.finditer(句):
        態 = m['態'].lower()
        if 態 in _停用狀態 - {'on'}:
            continue
        量 = _轉數(m['量'])
        單 = 詞形.單(m['單'].lower())
        if 量 is None or 量 <= 0:
            return None
        態先.append((m.start(), 態, 量, 單))
    時先 = []
    if len(態先) < 2:
        for m in _時先式.finditer(句):
            態 = m['態'].lower()
            if 態 in _停用狀態 - {'on'}:
                continue
            if 態 in ('every', 'each', 'a', 'an', 'the', 'this', 'that', 'it', 'he', 'she', 'they', 'there'):
                continue
            量 = _轉數(m['量'])
            單 = 詞形.單(m['單'].lower())
            if 量 is None or 量 <= 0:
                return None
            時先.append((m.start(), 態, 量, 單))
    項 = 態先 if len(態先) >= 2 else 時先
    if len(項) < 2:
        return None
    單位們 = {x[3] for x in 項}
    if len(單位們) != 1:
        return None
    return ([(x[1], x[2]) for x in 項], next(iter(單位們)))

def _多態循環換(描述們: list, 問: str) -> tuple | None:
    if not 描述們 or not _問時式.search(問.strip()):
        return None
    循環句 = []
    for i, s in enumerate(描述們):
        if _循環提示.search(s) and (res := _抽循環態(s)):
            循環句.append((i, res[0], res[1]))
    if len(循環句) != 1:
        return None
    主序, 態們, 循單 = 循環句[0]
    週期 = sum((量 for _, 量 in 態們), F(0))
    if 週期 <= 0:
        return None
    m_寫週 = _寫明週期式.search(描述們[主序])
    if m_寫週:
        寫量 = _轉數(m_寫週['量1'] or m_寫週['量2'])
        寫單 = 詞形.單((m_寫週['單1'] or m_寫週['單2']).lower())
        倍數 = 單位換算.倍(寫單, 循單)
        if 寫量 is None or 倍數 is None or 寫量 * 倍數 != 週期:
            return None
    m_問 = _問時式.search(問.strip())
    問單 = 詞形.單(m_問['單'].lower())
    問對循 = 單位換算.倍(問單, 循單)
    if 問對循 is None:
        return None
    總窗 = None
    for 文 in (問, *(s for k, s in enumerate(描述們) if k != 主序)):
        m_窗 = _總窗式.search(文)
        if m_窗:
            窗量 = _轉數(m_窗['量'])
            窗單 = 詞形.單(m_窗['單'].lower())
            窗對循 = 單位換算.倍(窗單, 循單)
            if 窗量 is None or 窗對循 is None:
                return None
            總窗 = 窗量 * 窗對循
            break
    if 總窗 is None or 總窗 <= 0:
        return None
    圈數 = 總窗 / 週期
    if 圈數.denominator != 1:
        return None
    態集合 = {態 for 態, _ in 態們}
    問尾 = _問時式.sub('', 問.strip())
    問尾 = _總窗式.sub('', 問尾)
    命中 = [態 for 態 in 態集合 if re.search(f'(?i)\\b{re.escape(態)}\\b', 問尾)]
    if len(命中) != 1:
        return None
    目標態 = 命中[0]
    每圈循量 = sum((量 for 態, 量 in 態們 if 態 == 目標態), F(0))
    每圈問量 = 每圈循量 / 問對循
    if 每圈問量.denominator != 1:
        return None
    單位複 = 問單 + 's' if not 問單.endswith('s') else 問單
    新描述 = [f'There are {int(圈數)} cycles.', f'Each cycle has {int(每圈問量)} {單位複} of {目標態}.']
    新問 = f'How many {單位複} of {目標態} are there?'
    return (新描述, 新問)
