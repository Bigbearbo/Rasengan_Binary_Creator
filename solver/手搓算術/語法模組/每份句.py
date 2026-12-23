# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 改寫守恆
import 題文正規
_夾 = Path(__file__).resolve().parent
_字 = re.compile("\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?%?|[A-Za-z]+(?:-[A-Za-z]+)*(?:'s|')?|[^\\sA-Za-z\\d]")

@lru_cache(maxsize=1)
def _表() -> dict:
    out = {}
    for l in open(_夾 / '英文階梯' / '概念表_分' / '每份句.jsonl', encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            out[d['表']] = out.get(d['表'], frozenset()) | frozenset(d['詞'])
    return out

@lru_cache(maxsize=1)
def _類表() -> dict:
    return json.loads((_夾 / '知識庫' / '名詞類別_WordNet.json').read_text(encoding='utf-8')).get('詞') or {}

def _幹(w: str) -> str:
    import 每句出事實
    return 每句出事實._幹(w.lower())

def _可當容器(w: str) -> bool:
    d = _類表().get(w.lower()) or _類表().get(_幹(w)) or {}
    return d.get('類別') not in _表()['不收容器類'] and (d.get('子類') != '度量單位' or '可數人造物' in (d.get('其他義類別') or []))

def _是數(w: str) -> bool:
    return bool(re.fullmatch('\\d+(?:,\\d{3})*(?:\\.\\d+)?', w))

def _得(w: str) -> bool:
    import 每句出事實
    return 每句出事實._方向().get(w.lower()) == '得'
_功能 = None

def _停(w: str) -> bool:
    global _功能
    if _功能 is None:
        表 = _表()
        _功能 = set().union(*(表[k] for k in ('每', '每後置', '裝', '持', '放', '需', '在', '帶', '冠', '虛', '不當修飾'))) | {'at', 'for', 'to', 'from', 'by', 'per', 'he', 'she', 'they', 'it', 'who', 'then', 'but', 'if', 'when', 'after', 'before', 'as'}
    return w.lower() in _功能 or not w[0].isalpha() or w[0].isupper()

def _複(w: str) -> bool:
    w = w.lower()
    return _幹(w) != w and (not w.endswith(('ss', 'ed', 'ing')))

def _片語們(詞: list[str]) -> list[dict]:
    out, i = ([], 0)
    while i < len(詞):
        if _是數(詞[i]):
            j = i + 1
            if j < len(詞) and 詞[j].lower() in _表()['放'] | _表()['裝'] and _複(詞[j]):
                out.append({'頭': i, '尾': j + 1, '數': 詞[i], '修': [], '名': 詞[j].lower()})
                i = j + 1
                continue
            while j < len(詞) and j - i <= 3 and (not _停(詞[j])):
                j += 1
                if _複(詞[j - 1]):
                    break
            if j > i + 1 and (_複(詞[j - 1]) or float(詞[i].replace(',', '')) <= 1):
                out.append({'頭': i, '尾': j, '數': 詞[i], '修': [w.lower() for w in 詞[i + 1:j - 1]], '名': 詞[j - 1].lower()})
            i = j
        else:
            i += 1
    return out

def _補名(s: str) -> str:
    m = re.search('(?i),? (?:with |and )?(\\d+) (?=(?:in|into|on|to) each\\b)', s)
    名 = re.findall('\\b(?:the|his|her|their) ([a-z]+s)\\b', s)
    if not m or len(名) != 1 or (not _複(名[0])):
        return s
    新 = re.sub('\\b(?:the|his|her|their) ' + 名[0] + '\\b ?', '', s[:m.start()] + s[m.end():], count=1)
    c = re.search('(?i)(?:in|into|on|to) each\\b *', 新)
    新 = 新[:c.start()].rstrip(' ,') + 新[c.end():]
    k = re.search('\\b(?:in|into|inside|on|onto) (?=\\d)', 新)
    return f'{新[:k.start()]}{m[1]} {名[0]} {k[0]}each of {新[k.end():]}' if k else s

def _主(詞: list[str]) -> str | None:
    if len(詞) == 1 and re.fullmatch('[A-Z][a-z]+', 詞[0]):
        return 詞[0]
    if len(詞) == 2 and 詞[0].lower() in _表()['冠'] and re.fullmatch('[a-z]+', 詞[1]):
        return ' '.join(詞)
    if len(詞) == 2 and re.fullmatch("[A-Z][a-z]+'s", 詞[0]) and re.fullmatch('[a-z]+', 詞[1]):
        return 'The ' + 詞[1]
    return None

def _一句(s: str) -> dict | None:
    表 = _表()
    s = _補名(s)
    詞 = _字.findall(s.strip().rstrip('.'))
    if sum((any((c.isdigit() for c in w)) for w in 詞)) != 2:
        return None
    片 = _片語們(詞)
    if len(片) != 2:
        return None
    每們 = [i for i, w in enumerate(詞) if w.lower() in 表['每'] | 表['每後置'] | {'per'}]
    if len(每們) != 1:
        return None
    k = 每們[0]
    用 = {k}
    後 = 詞[k + 1:]
    j = k + 1
    if 後 and 後[0].lower() == 'one':
        用.add(j)
        j += 1
    所有 = None
    if j < len(詞) and 詞[j].lower() == 'of':
        用.add(j)
        j += 1
        if j < len(詞) and (詞[j].lower() in 表['冠'] or 詞[j].endswith("'s")):
            所有 = 詞[j][:-2] if 詞[j].endswith("'s") else None
            用.add(j)
            j += 1
        C = next((p for p in 片 if p['頭'] == j), None)
    elif j < len(詞) and (not _停(詞[j])):
        C = next((p for p in 片 if _幹(p['名']) == _幹(詞[j])), None)
        用.add(j)
    else:
        C = 片[0]
        if C['頭'] > k:
            return None
        if C['尾'] == k and 片[1]['頭'] == k + 2 and (詞[k + 1].lower() in 表['在']) and any((w.lower() in 表['放'] for w in 詞[:C['頭']])):
            C = 片[1]
    if C is None:
        return None
    X = 片[0] if C is 片[1] else 片[1]
    for p in 片:
        用 |= set(range(p['頭'], p['尾']))
    餘 = [i for i in range(len(詞)) if i not in 用]
    動位 = next((i for i in 餘 if 詞[i].lower() in 表['持'] | 表['放'] | 表['裝'] | 表['用'] or _得(詞[i])), None)
    主, 動 = (None, None)
    if 動位 is not None and all((i in 餘 for i in range(動位))) and (動位 > 0):
        主 = _主(詞[:動位])
        if not 主:
            return None
        動 = 詞[動位].lower()
        if 動 not in 表['持'] | 表['放'] | 表['用'] and (not _得(動)):
            return None
        餘 = [i for i in 餘 if i > 動位]
    容 = 表['裝'] | 表['需'] | 表['在'] | 表['帶'] | 表['冠'] | 表['虛'] | {','}
    if 動 in 表['放']:
        容 = 容 | 表['附']
    需 = any((詞[i].lower() in 表['需'] for i in 餘))
    被 = 主 is None and (not 所有) and any((詞[i].lower() in ('were', 'was', 'are', 'is') for i in 餘))
    if 被 and (放 := [i for i in 餘 if 詞[i].lower() in 表['放']]):
        動, 餘 = (詞[放[0]].lower(), [i for i in 餘 if i != 放[0]])
    地 = None
    if [i for i in 餘 if 詞[i].lower() not in 容] and C['尾'] < len(詞) and (詞[C['尾']].lower() in 表['在'] | {'at'}):
        段 = [i for i in range(C['尾'], len(詞)) if i not in 用]
        段 = 段[:next((n for n, i in enumerate(段) if n and 詞[i].lower() in 表['裝']), len(段))]
        if len(段) == 3 and 段[-1] - 段[0] == 2 and (詞[段[1]].lower() in 表['冠'] or 詞[段[1]].endswith("'s")) and (not _停(詞[段[2]])):
            地, 餘 = (詞[段[2]].lower(), [i for i in 餘 if i not in 段])
    if any((詞[i].lower() not in 容 and _幹(詞[i]) != _幹(X['名']) for i in 餘)):
        return None
    if 主 is None and 所有:
        主, 動 = (所有, 'has')
    return {'主': 主, '動': 動, 'N': C['數'], 'C': C['名'], '修C': C['修'], 'M': X['數'], 'X': X['名'], '修X': X['修'], '地': 地, '需': 需}

def _每句(s: str) -> dict | None:
    表 = _表()
    詞 = _字.findall(s.strip().rstrip('.'))
    if sum((any((c.isdigit() for c in w)) for w in 詞)) != 1:
        return None
    片 = _片語們(詞)
    每們 = [i for i, w in enumerate(詞) if w.lower() in 表['每'] | {'per'}]
    if len(片) != 1 or len(每們) != 1:
        return None
    X, k = (片[0], 每們[0])
    用 = {k} | set(range(X['頭'], X['尾']))
    C, j = (None, k + 1)
    if j < len(詞) and 詞[j].lower() == 'of':
        用.add(j)
        j += 1
        if j < len(詞) and 詞[j].lower() in 表['冠']:
            用.add(j)
            j += 1
    if j < len(詞) and j not in 用 and (not _停(詞[j])):
        C = 詞[j].lower()
        用.add(j)
        if j + 1 < len(詞) and j + 1 not in 用 and (not _停(詞[j + 1])):
            C = 詞[j + 1].lower()
            用.add(j + 1)
    容 = 表['裝'] | 表['需'] | 表['在'] | 表['虛'] | {',', 'of'}
    if any((詞[i].lower() not in 容 for i in range(len(詞)) if i not in 用)):
        return None
    需 = any((詞[i].lower() in 表['需'] for i in range(len(詞)) if i not in 用))
    return {'C': C, 'M': X['數'], 'X': X['名'], '修X': X['修'], '需': 需}

def _修飾唯一(題: str, 名: str, 修: list[str]) -> bool:
    if not 修:
        修 = []
    幹 = _幹(名)
    詞 = _字.findall(題)
    for i, w in enumerate(詞):
        if i and w[0].isalpha() and (_幹(w) == 幹) and 詞[i - 1][0].isalpha():
            前 = 詞[i - 1].lower()
            if not _停(詞[i - 1]) and 前 not in 修 and (前 not in ('many',)):
                return False
    return True

def _寫(主, 動, d) -> str:
    if 主:
        return f"{主[0].upper() + 主[1:]} {動} {d['N']} {d['C']} with {d['M']} {d['X']} each."
    if d.get('地'):
        return f"The {d['地']} has {d['N']} {d['C']} with {d['M']} {d['X']} each."
    return f"There are {d['N']} {d['C']} with {d['M']} {d['X']} each."

def 正規(題: str) -> tuple[str, list[str]]:
    import 思考迴圈_方程 as 方
    表 = _表()
    if not re.search('(?i)\\b(?:each|every|per|apiece)\\b', 題):
        return (題, [])
    原 = 題
    題 = re.sub('\\s+', ' ', 題.strip())
    題 = re.sub('(?i)\\b(each|every) (?:single )?one of\\b', '\\1 of', 題)
    題 = re.sub('(?<=[a-z]),? and (each|every)(?= [a-z]+ (?:' + '|'.join(sorted(表['裝'])) + ') )', lambda m: '. ' + m[1].capitalize(), 題)
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2 or re.search('(?i)\\b(?:more|fewer|less|many|much)\\b[^.?!]*\\b(?:than|as)\\b|\\binstead\\b|\\bwould\\b', 題):
        return (原, [])
    出, 規 = (list(句們), [])

    def 可(d, i) -> bool:
        if not _可當容器(d['C']) or _幹(d['C']) == _幹(d['X']) or (not _修飾唯一(題, d['C'], d['修C'])) or (not _修飾唯一(題, d['X'], d['修X'])):
            return False
        if d['動'] in 表['用']:
            return False
        if d.get('需') and sum((any((_幹(w) == _幹(d['X']) for w in re.findall('[a-z]+', x))) for x in 句們[:-1])) != 1:
            return False
        if d.get('地') and d['主']:
            return False
        if d['動'] in ('keeps', 'keep', 'consists', 'contains', 'holds', 'includes', 'houses'):
            d['動'] = 'has'
        elif d['動'] in ('kept', 'consisted', 'contained', 'held', 'included', 'housed'):
            d['動'] = 'had'
        if d['動'] in 表['放']:
            if any((_幹(w) == _幹(d['X']) for x in 句們[:i] for w in re.findall('[a-z]+', x))):
                return False
            if any((re.search('(?i)\\b(?:left|remain\\w*|rest|over|start\\w*|beginning|originally|initially)\\b', x) for x in 句們[i + 1:-1])) or re.search('(?i)\\b(?:start\\w*|beginning|originally|initially|before|at first)\\b', 句們[-1]):
                return False
            d['動'] = 'has' if d['動'] in ('puts', 'places', 'packs', 'arranges', 'loads', 'stacks', 'fills', 'stores', 'slips') else 'had'
        return True
    for i, s in enumerate(句們[:-1]):
        if 出[i] is None or not re.search('\\d|\\b[a-z]*(?:one|two|three|four|five|six|seven|eight|nine|ten|twelve)\\b', s, re.I):
            continue
        s = 方._數正規(s)
        if re.search('(?i)\\b(?:each|every|per|apiece)\\b', s):
            d = _一句(s)
            if d and 可(d, i):
                新 = _寫(d['主'], d['動'], d)
                if 新 != s:
                    出[i] = 新
                    規.append('每份一句')
            continue
        if i + 1 >= len(句們) - 1:
            continue
        b = _每句(方._數正規(句們[i + 1]))
        if not b:
            continue
        a = _有句(s, b)
        if not a:
            continue
        d = dict(a, M=b['M'], X=b['X'], 修X=b['修X'], 需=b['需'])
        if 可(d, i):
            出[i], 出[i + 1] = (_寫(d['主'], d['動'], d), None)
            規.append('每份兩句')
    if not 規:
        return (原, [])
    for i, s in enumerate(句們[:-1]):
        if 出[i] == s and re.search('\\d', s) and re.search('(?i)\\b(?:each|every|per|apiece)\\b', s) and (not re.search('(?i)^[^,]*\\d+ (?:more )?[a-z]+ (?:to|into|in|on|onto|from|out of) each [a-z]+\\s*\\.?$', s)):
            return (原, [])
    新題 = ' '.join((x for x in 出 if x))
    ok = 改寫守恆.數字守恆(題, 新題)[0] and (not 改寫守恆.相鄰重複(新題, 題))
    return (新題, list(dict.fromkeys(規))) if ok else (原, [])

def _有句(s: str, b: dict) -> dict | None:
    表 = _表()
    詞 = _字.findall(s.strip().rstrip('.'))
    片 = _片語們(詞)
    if len(片) != 1 or sum((any((c.isdigit() for c in w)) for w in 詞)) != 1:
        return None
    C = 片[0]
    if b['C'] and _幹(b['C']) != _幹(C['名']):
        return None
    頭, 尾 = (詞[:C['頭']], 詞[C['尾']:])
    if 尾 and (not (len(尾) == 2 and 尾[0].lower() == 'of' and (_幹(尾[1]) == _幹(b['X'])))):
        return None
    if [w.lower() for w in 頭] in (['there', 'are'], ['there', 'were']):
        return {'主': None, '動': None, 'N': C['數'], 'C': C['名'], '修C': C['修']}
    if 頭 and 頭[-1].lower() == 'of' and (len(頭) > 2) and (頭[-2].lower() in ('consists', 'consisted')):
        頭 = 頭[:-1]
    if len(頭) >= 2 and (頭[-1].lower() in 表['持'] or _得(頭[-1])) and _主(頭[:-1]):
        return {'主': _主(頭[:-1]), '動': 頭[-1].lower(), 'N': C['數'], 'C': C['名'], '修C': C['修']}
    return None

def 放出(題: str):
    import 思考迴圈_方程 as 方
    表 = _表()
    題 = re.sub('(?i)\\b(each|every) (?:single )?one of\\b', '\\1 of', re.sub('\\s+', ' ', 題.strip()))
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 3 or not re.search('(?i)\\b(?:left|left over|leftover|remain|remains|remaining)\\b', 句們[-1]) or re.search('(?i)\\b(?:start\\w*|beginning|originally|initially|before|at first)\\b', 句們[-1]):
        return None
    if len(句們) == 3 and (m := re.match('(?i)^(?:he|she|they) (?:had|started with|began with) (\\d+ [a-z]+)(?: at first| to start with| before)?\\.$', 句們[1])) and _一句(方._數正規(句們[0])):
        主 = _一句(方._數正規(句們[0]))['主']
        if 主:
            句們 = [f'{主[0].upper() + 主[1:]} had {m[1]}.', 句們[0], 句們[2]]
    for i, s in enumerate(句們[1:-1], 1):
        d = _一句(方._數正規(s))
        if not d or d['需'] or (not d['主']) or (d['動'] not in 表['放'] | 表['用']) or (not _可當容器(d['C'])):
            continue
        if any((_幹(w) == _幹(d['C']) for w in re.findall('[a-z]+', 句們[-1]))) or not _修飾唯一(題, d['X'], d['修X']):
            return None
        前 = [p for x in 句們[:i] for p in _片語們(_字.findall(方._數正規(x))) if _幹(p['名']) == _幹(d['X'])]
        if len(前) != 1:
            return None
        新 = f"{d['主'][0].upper() + d['主'][1:]} {('gives' if d['動'].endswith('s') else 'gave')} {d['M']} {d['X']} to each of {d['N']} {d['C']}."
        新題 = ' '.join(句們[:i] + [新] + 句們[i + 1:])
        return (新題, 前[0]['數']) if 改寫守恆.數字守恆(題, 新題)[0] else None
    return None
_份式 = re.compile('\\b(?P<n>[\\d.,]*\\d) [a-z]+ with (?P<m>[\\d.,]*\\d) [a-z]+ each\\b|\\b(?P<m2>[\\d.,]*\\d) [a-z]+ to each of (?P<n2>[\\d.,]*\\d) [a-z]+')

def 乘積註(題: str, 表: str) -> str:
    from fractions import Fraction as F
    在 = {F(x) for x in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w.])', 表 or '')}
    補 = []
    for m in _份式.finditer(題):
        n, k = (F((m[a] or m[b]).replace(',', '')) for a, b in (('n', 'n2'), ('m', 'm2')))
        if n * k in 在:
            補.append(f'# 每份 {n} {k}')
    return '\n'.join([表 or ''] + 補)
