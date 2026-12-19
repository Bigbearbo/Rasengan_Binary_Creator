# -*- coding: utf-8 -*-
import re
from fractions import Fraction
from 分層.詞形 import 單數 as _單
import 數詞 as _數詞表
import 題文正規
_分 = {'half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'two thirds': Fraction(2, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'three quarters': Fraction(3, 4)}
_分RE = '(?:' + '|'.join(sorted(_分, key=len, reverse=True)) + '|\\d+/\\d+|\\d+(?:\\.\\d+)?%)'
_出 = 'give|eat|lose|sell|use|remove|drain|donate|mail|spend|let|take|pour|move|transfer|send|hand|pass|put|place|throw'
_入 = 'receive|buy|get|find|fold|make|bake|pick|pump|add|collect|earn|win'
_動 = f'(?:{_出}|{_入}|keep)(?:s|es)?\\b'
_自走 = '(?:run|fly|flie|roll|fall|walk|swim|hop)s? (?:away|off)\\b[^,.]*'
_名 = '(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey)'
_詞 = '(?!(?:to|into|from|for|with|on|in|and|then|at|of|before|after|by|during|until|over)\\b)[a-z]+'
_數詞 = {**_數詞表.一到(12)}

def _開():
    return __import__('引擎請求開關').取('讀英文三十八相對量') in (None, True, 1, '1', 'true')

def _三單(ger):
    s = __import__('英文讀解')._lem(ger)
    return s + ('es' if re.search('(?:s|sh|ch|x|o)$', s) else 's')

def 時序(題):
    代 = lambda 主: 主.lower() if 主 in ('He', 'She', 'They', 'he', 'she', 'they') else 主
    大 = lambda x: x[0].upper() + x[1:]
    t = re.sub(f'\\bBefore (?P<g>[a-z]+ing) (?P<A>[^,]+), (?P<主>{_名}) (?P<B>[^.?]+)\\.', lambda m: f"{大(m['主'])} {m['B']}. Then {代(m['主'])} {_三單(m['g'])} {m['A']}.", 題)
    t = re.sub(f'\\bAfter (?P<g>[a-z]+ing) (?P<A>[^,]+), (?P<主>{_名}) (?P<B>[^.?]+)\\.', lambda m: f"{大(m['主'])} {_三單(m['g'])} {m['A']}. Then {代(m['主'])} {m['B']}.", t)
    return re.sub(f'(?<![A-Za-z,] )\\b(?P<主>{_名}) (?P<B>[a-z]+s\\b[^.?,]*?) after (?P<g>[a-z]+ing) (?P<A>[^.?,]+)(?P<尾>,[^.?]*)?\\.', lambda m: m.group(0) if re.search('\\b(?:and|then)\\s*$', m['B']) else f"{大(m['主'])} {_三單(m['g'])} {m['A']}. Then {代(m['主'])} {m['B']}{m['尾'] or ''}.", t)

def _有相對(題):
    return re.search(f'(?i)\\ball (?:but|except)\\b|\\bexcept \\d|\\b{_分RE} (?:of|as many)\\b|\\bthe rest\\b|\\b(?:before|after) [a-z]+ing\\b', 題)

def 落地(題):
    if not _開() or not _有相對(題):
        return (題, [])
    try:
        return _落地(題)
    except (KeyError, ValueError, ZeroDivisionError, TypeError, IndexError):
        return (題, [])

def _落地(題):
    報 = []
    t = 時序(題)
    句們 = 題文正規.切句(t.strip(), '舊')
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return (題, [])
    帳, 物, 新 = ({}, [None, None, set()], [])
    末主 = [None]
    for i, 句 in enumerate(句們[:-1]):
        if 報 and (not any((_有相對(x) for x in 句們[i:-1]))):
            新.extend(句們[i:-1])
            break
        s = 句.rstrip('.')
        if not re.search('\\b(?:one|a) (?:third|quarter|fourth|half)\\b', s):
            s = re.sub('\\b(' + '|'.join(_數詞) + ')\\b(?= (?!(?:thirds?|quarters?|fourths?|fifths?|halves)\\b)[a-z])', lambda m: str(_數詞[m[1].lower()]), s, flags=re.I)
        m = re.match(f'(?:Out of|Of) (?:the )?(\\d+) ({_詞}(?: {_詞})?) (?:on|in|at) (?:a|an|the) ([a-z]+), (.+)$', s)
        if m:
            _記物(物, m[2])
            帳[m[3]] = Fraction(m[1])
            新.append(f'There are {m[1]} {m[2]} on the {m[3]}.')
            s = m[4]
        m = re.fullmatch(f'There (?:are|is) (\\d+) ({_詞}(?: {_詞})?) (?:on|in|at) (?:a|an|the) ([a-z]+)', s)
        if m:
            _記物(物, m[2])
            帳[m[3]] = Fraction(m[1])
            新.append(s + '.')
            continue
        m = re.fullmatch(f'Starting with (\\d+ [^,\\d]+), ({_名}) (?:first )?(.+)|({_名}) starts with (\\d+ [^,\\d]+), (?:and )?(.+)', s)
        if m and (起 := _起帳(f'{m[2] or m[4]} has {m[1] or m[5]}', 帳, 物, 末主)):
            新.append(起 + '.')
            s, 起 = (f'{m[2] or m[4]} {m[3] or m[6]}', None)
        else:
            起 = _起帳(s, 帳, 物, 末主)
        if 起 is not None:
            新.append(起 + '.')
            continue
        if not 帳 or not 物[0]:
            return (題, [])
        改 = _事件(s, 帳, 物, 末主, 報)
        if 改 is None:
            return (題, [])
        新.append(改)
    if not 報:
        return (題, [])
    if t != 題:
        報.insert(0, '時序')
    return (' '.join(新 + [句們[-1]]), 報)
_泛修 = {'more', 'additional', 'new', 'extra', 'other', 'remaining', 'of', 'her', 'his', 'their', 'the', 'its', 'own'}

def _記物(物, x):
    ws = x.lower().split()
    頭, 修 = (ws[-1], {w for w in ws[:-1] if w not in _泛修})
    if 物[0] is None:
        物[0], 物[1], 物[2] = (_單(頭), x, 修)
    elif _單(頭) != 物[0] or (修 and 修 != 物[2]):
        raise ValueError('兩種物')

def _核物(物, 詞串):
    ws = [w for w in re.findall('[a-z]+', (詞串 or '').lower())]
    停 = {'to', 'into', 'from', 'for', 'with', 'on', 'in', 'and', 'then', 'at', 'of', 'each', 'away', 'back', 'off', 'out', 'up', 'over'}
    名 = []
    for w in ws:
        if w in 停:
            break
        名.append(w)
        if len(名) == 3:
            break
    if not 名:
        return True
    while 名 and _單(名[-1]) != 物[0]:
        名.pop()
    if not 名:
        return False
    修 = {w for w in 名[:-1] if w not in _泛修}
    return not 修 or 修 == 物[2]

def _起帳(s, 帳, 物, 末主):
    段 = re.split(',? and (?=(?:(?i:a|an|the) )?[A-Za-z]+ (?:has|have|had|holds|contains)\\b)', s)
    出 = []
    for x in 段:
        起動 = 'has|have|had|holds|contains' + ('|bakes|baked|makes|made|buys|bought|collects|collected|picks|picked' if not 帳 else '')
        m = re.fullmatch(f'((?i:a |an |the )?[A-Za-z]+(?: [a-z]+)?) ({起動}) (\\d+)(?: ({_詞}(?: {_詞}){{0,3}}))?(?: of [a-z]+)?(?: (?:on|in|at|for) [^\\d]+)?', x)
        比 = re.fullmatch(f'([A-Z][a-z]+) (has|had) ({_分RE}|twice|\\d+ times) as many(?: ({_詞}(?: {_詞})?))? as ([A-Z][a-z]+)', x)
        if m:
            主 = re.sub('(?i)^(?:a|an|the) ', '', m[1]).lower()
            if m[4]:
                _記物(物, m[4])
            elif not 物[0]:
                return None
            帳[主] = Fraction(m[3])
            if m[1][0].isupper() and (not re.match('(?i)(?:a|an|the) ', m[1])):
                末主[0] = 主
            出.append(x)
        elif 比 and 比[5].lower() in 帳:
            if 比[4]:
                _記物(物, 比[4])
            末主[0] = 比[1].lower()
            f = 比[3]
            f = Fraction(2) if f == 'twice' else Fraction(int(f.split()[0])) if f.endswith('times') else _分值(f)
            q = 帳[比[5].lower()] * f
            if q.denominator != 1:
                raise ValueError('不是整數')
            帳[比[1].lower()] = q
            出.append(f'{比[1]} {比[2]} {q} {物[1]}')
        else:
            return None
    return ', and '.join(出) if 出 else None

def _分值(f):
    f = f.lower()
    return _分[f] if f in _分 else Fraction(f[:-1]) / 100 if f.endswith('%') else Fraction(f)

def _誰(詞, 帳, 末主):
    w = re.sub('^(?:the|a|an|her|his|their) ', '', 詞.lower())
    if w in ('they', 'their', 'them'):
        return None
    if w in ('he', 'she', 'his', 'her', 'him'):
        return 末主[0]
    return w if w in 帳 else None

def _事件(s, 帳, 物, 末主, 報):
    件們 = re.split(f'(?:, (?:and )?| and )then |,? and (?:afterwards? |next |later |then )?(?=(?:{_動}|{_分RE} of|all (?:but|except)))|, (?={_動})', s)
    主, 主字, 動, 留 = (None, '', None, None)
    出 = []
    for 件 in 件們:
        件 = re.sub('^(?i:then|first|next|afterward|afterwards|later),? ', '', 件.strip())
        件 = re.sub('^(?:In|During) the (?:morning|afternoon|evening)(?:,? |, then )|^(?:On|By) [A-Z][a-z]+day,? ', '', 件)
        件 = 件[0].upper() + 件[1:] if re.match('(?:he|she|they|it) ', 件) else 件
        qm = re.fullmatch(f'(?i:all) (?:but|except) (\\d+)((?: {_詞})*?) ({_自走})|(?i:every) ([a-z ]+?) except (\\d+) ({_自走})', 件)
        if qm:
            qm = (None, qm[1] or qm[6], qm[3] or qm[7], qm[2] if qm[1] else qm[5])
            擁 = [k for k in 帳]
            if len(擁) != 1 or not _核物(物, qm[3]):
                return None
            q = 帳[擁[0]] - int(qm[1])
            帳[擁[0]] -= q
            報.append('整體減保留')
            走 = re.sub('^(\\w+?)(?:ies|s)\\b', lambda x: x[1] + ('y' if x[0].endswith('ies') else ''), qm[2])
            出.append(('', f'{q} {物[1]} {走}'))
            continue
        m = re.fullmatch(f'(?:(?P<主>{_名}|(?:the|a) [a-z]+(?: [a-z]+)?|[Ww]orkers) )?(?:then )?(?P<動>[a-z]+)(?P<餘>.*)', 件)
        if m and m['主'] is None and re.match(f'{_分RE} of|all (?:but|except)', 件) and 動:
            m = re.fullmatch('(?P<主>)(?P<動>)(?P<餘>.*)', ' ' + 件)
            餘, 本動 = (m['餘'], 動)
        elif m and re.fullmatch(_動, m['動']):
            if m['主']:
                主字 = m['主']
                主 = _誰(主字, 帳, 末主) if 主字.lower() != 'workers' else 主
                if 主 and 主字[0].isupper() and (主字 not in ('He', 'She', 'They', 'Workers')):
                    末主[0] = 主
            if 主 is None and len(帳) == 1:
                主 = next(iter(帳))
            if 主 is None and (not re.fullmatch(f'(?:{_入})(?:s|es)?', m['動'])):
                return None
            本動, 餘 = (m['動'], m['餘'])
        else:
            return None
        if re.search(f'\\b{_動}', 餘) or len(re.findall('\\b\\d+\\b|\\b(?:half|third|quarter|fourth)\\b', 餘)) > 1:
            return None
        if re.fullmatch('keeps?', 本動):
            km = re.match(' (?:only )?(\\d+)\\b([a-z ]*)', 餘)
            if not km or 主 is None or (not _核物(物, km[2])):
                return None
            留 = (主, int(km[1]))
            continue
        源 = 主
        來 = re.search('\\b(?:from|out of) ((?:the |a )?[A-Za-z]+)', 餘)
        來 = _誰(來[1], 帳, 末主) if 來 else None
        取入 = bool(re.fullmatch('takes?', 本動))
        if 取入 and (not 來):
            return None
        if 來 and 來 != 主:
            源 = 來
        rest = re.search(f'\\bthe rest(?: of (?:the|his|her|their) ({_詞}(?: {_詞})?))?', 餘)
        if rest and rest[1] and (not _核物(物, rest[1])):
            return None
        已q = None
        fm = re.search(f'\\b({_分RE}) of (?:(?:all )?(?:his|her|their|its|the) (?:(remaining|new total of|total|original|initial|starting) )?({_詞}(?: {_詞})?)|what (?:is left|remains)|them|it)', 餘)
        if fm and fm[2] in ('original', 'initial', 'starting'):
            return None
        if fm and fm[3] and (fm[3] != 'rest') and (not _核物(物, fm[3])):
            return None
        if fm and fm[3] == 'rest':
            基 = 帳[源] - 留[1] if 留 and 留[0] == 源 else 帳[源]
            已q = 基 * _分值(fm[1])
            if 已q.denominator != 1:
                return None
            餘 = 餘[:fm.start()] + f'{已q} {物[1]}' + 餘[fm.end():]
            報.append('分數量')
            留 = None
        elif rest:
            已q = 帳[源] - (留[1] if 留 and 留[0] == 源 else 0)
            餘 = 餘[:rest.start()] + f'{已q} {物[1]}' + 餘[rest.end():]
            報.append('整體減保留')
            留 = None
        elif (am := re.search(f'\\ball (?:but|except) (\\d+)((?: {_詞}){{0,2}})', 餘)):
            if not _核物(物, re.sub('^ of (?:the|his|her|their) ', ' ', am[2])):
                return None
            已q = 帳[源] - int(am[1])
            餘 = 餘[:am.start()] + f'{已q} {物[1]}' + 餘[am.end():]
            報.append('整體減保留')
        elif fm:
            已q = 帳[源] * _分值(fm[1])
            if 已q.denominator != 1:
                return None
            餘 = 餘[:fm.start()] + f'{已q} {物[1]}' + 餘[fm.end():]
            報.append('分數量')
        量們 = re.findall('\\b(\\d+)\\b((?: [a-z]+){0,3})', 餘)
        if not 量們 or len(量們) > 1 or (not _核物(物, 量們[0][1])):
            return None
        q = Fraction(量們[0][0]) if 已q is None else 已q
        if q < 0 or (帳[源] - q < 0 and (not re.fullmatch(f'(?:{_入})(?:s|es)?', 本動)) and (not 取入)):
            return None
        if ' ' in 物[1]:
            餘 = re.sub(f'\\b(\\d+) ((?:more|additional|new|extra) )?{物[1].split()[-1]}\\b', lambda x: f"{x[1]} {x[2] or ''}{物[1]}", 餘)
        放 = '|in|on|onto' if re.fullmatch('(?:put|place|pour|move|transfer)s?', 本動) else ''
        to = re.search(f'\\b(?:to|into{放}) ((?:the |a |her |his )?[A-Za-z]+(?: [a-z]+)?)', 餘)
        目 = _誰(to[1], 帳, 末主) if to else None
        雙 = re.match(' ([A-Z][a-z]+|him|her) (?=\\d)', 餘) if re.fullmatch('(?:give|hand|pass|send|mail)s?', 本動) else None
        if 雙:
            目 = _誰(雙[1], 帳, 末主)
            if 目 is None:
                return None
        if re.fullmatch(f'(?:{_入})(?:s|es)?', 本動) or 取入:
            if 主 is None:
                return None
            if 源 != 主:
                帳[源] -= q
            帳[主] += q
        else:
            帳[源] -= q
            if 目 is not None:
                帳[目] += q
        動 = 本動
        出.append((主字, f'{本動}{餘}'.strip()))
    if not 出:
        return None
    t = '. Then '.join((x if not w or re.match(f'\\d|{_名} ', x) else f"{(w.lower() if w in ('He', 'She', 'They') and i else w)} {x}" for i, (w, x) in enumerate(出)))
    return t[0].upper() + t[1:] + '.'
