# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_詞 = json.loads((Path(__file__).resolve().parent / '分裝比例.json').read_text(encoding='utf-8'))
_數 = '\\d+(?:\\.\\d+)?'
_名 = '[A-Z][a-z]+'

def _形們(動們):
    import 詞形
    庫 = 詞形._取預設庫()
    出 = set()
    for v in 動們:
        出 |= {v, 庫.第三稱(v), v + 'ed', v + 'd', v + 'ped', v + 't'} | ({v} if v in ('put', 'split', 'cut') else set())
    出 |= {'sawed', 'splits'}
    return '|'.join(sorted(map(re.escape, 出), key=len, reverse=True))

def _單(x):
    import 詞形
    頭 = x.split()
    return ' '.join(頭[:-1] + [詞形.幹(頭[-1]) or 頭[-1]])

def _是單位(x):
    return bool(x) and {x.split()[-1], _單(x.split()[-1])} & set(_詞['不是東西的單位'])

def _有數(s):
    return bool(re.search('\\d', s))

def _分裝(句們):
    式 = re.compile(f"^(?P<前>.*?\\b(?:{_形們(_詞['分裝動詞'])})\\b(?P<受>.*?)) into (?P<組>(?:[a-z]+ )?[a-z]+s) of (?P<n>\\d+)(?P<物> [a-z]+(?: [a-z]+)?)?(?: each)?\\.$")
    if re.search('\\b(?:remainder|full|extra)\\b', 句們[-1]):
        return 句們
    if re.search('\\bleft\\b(?! over)', 句們[-1]):
        return 句們
    出, 變 = ([], False)
    for i, s in enumerate(句們[:-1]):
        m = 式.match(s)
        物 = (m['物'] or '').strip() if m else ''
        if 物 == 'each':
            物 = ''
        物 = re.sub(' each$', '', 物)
        if m and re.search(f"\\b\\d+ (?:of (?:the|these|those|his|her) )?(?:{m['組']}|{_單(m['組'])})\\b", ' '.join(句們[i + 1:-1])):
            m = None
        if not m or _是單位(物) or re.search("\\b(?:equal|each|every|if|not|never|some)\\b|n't", m['前'], re.I):
            出.append(s)
            continue
        if not 物:
            受 = re.sub('^ (?:all |the rest of |the remaining |(?:her|his|their|the|its) )*', ' ', m['受'])
            c = re.match(f' (?:{_數} )?((?:[a-z]+ )?[a-z]+s)$', 受) or re.match(f'^{_數} ((?:[a-z]+ )?[a-z]+s) (?:is|are|was|were) [a-z]+$', m['前'])
            if c and (not c[1] in ('them', 'these', 'those', 'his', 'hers', 'this')):
                物 = c[1]
            else:
                前名 = {x for t in 句們[:i] for x in re.findall(f'\\b{_數} ((?:[a-z]+ )?[a-z]+s)\\b', t)}
                物 = 前名.pop() if len(前名) == 1 else ''
        import 數詞
        成組 = set(數詞.成組詞) | set(數詞.倍) | {x + 's' for x in 數詞.倍}
        while 物 and 物.split()[0] in 成組 | {'of'}:
            物 = ' '.join(物.split()[1:])
        if 物 and set(物.split()) & 成組:
            物 = ''
        if not 物 or _是單位(物):
            出.append(s)
            continue
        出 += [f"{m['前']} into {m['組']}.", f"Each {_單(m['組'])} has {m['n']} {(_單(物) if m['n'] == '1' else 物)}."]
        變 = True
    return 出 + 句們[-1:] if 變 else 句們

def _等份(句們):
    if not re.match('^How long (?:is|was|will) (?:each|one)(?: of the)? [a-z]+(?: be)?\\?$', 句們[-1]):
        return 句們
    單 = '|'.join(_詞['長度單位'])
    身 = ' '.join(句們[:-1])
    位 = {next((k for k, v in _詞['長度單位'].items() if x in (k, v))) for x in re.findall(f"\\b({單}|{'|'.join(_詞['長度單位'].values())})\\b", 身)}
    if len(位) != 1 or not re.search('\\binto \\d+ equal\\b', 身):
        return 句們
    u = _詞['長度單位'][next(iter(位))]
    出 = []
    for s in 句們[:-1]:
        m = re.match(f"^((?:{_名}|He|She|They|[Tt]he [a-z]+) (?:{_形們(_詞['切動詞'])})) (a|the|an) ({_數})[- ](?:{單}|{'|'.join(_詞['長度單位'].values())})(?:[- ]long)? ([a-z]+) into (\\d+) equal ([a-z]+)\\.$", s)
        出 += [f'{m[2].capitalize()} {m[4]} is {m[3]} {u} long.', f'{m[1]} it into {m[5]} equal {m[6]}.'] if m else [s]
    return 出 + [re.sub('^How long', f'How many {u} long', 句們[-1])]

def _連自己(句們):
    import 數詞
    字 = {**數詞.整數詞(百=False, 打=False), **數詞.冠, 'another': 1}
    自, 份 = ('(?:himself|herself|itself|themselves|myself|yourself)', f"(?P<n>\\d+|{'|'.join(字)}) (?:other |of (?:his|her|their|my|your) )?(?P<x>[a-z]+)")
    式 = f"\\b(between|among|amongst) (?:{自} and (?:(?:his|her|their|my|your|the) )?{份}|(?:(?:his|her|their|my|your|the) )?{份.replace('<n>', '<n2>').replace('<x>', '<x2>')} and {自})(?= *[.,;?]| each| equally| evenly)"
    人 = lambda n, x: f'among {int(字.get(n, n)) + 1} {x}' if int(字.get(n, n)) > 1 else 'among 2 people'
    return [re.sub(式, lambda m: 人(m['n'] or m['n2'], m['x'] or m['x2']), s) for s in 句們]

def _點名平分(句們):
    if len(句們) != 2:
        return 句們
    身, 問 = 句們
    串 = f'({_名}(?:, {_名})*,? and {_名})'
    物 = f'({_數}) ((?:[a-z]+ )?[a-z]+)'
    動 = _形們(_詞['平分動詞'])
    m = re.match(f'^(?P<前>){物} (?:is|are|was|were) (?:equally )?(?:{動}|shared|divided) (?:equally |evenly )?(?:between|among) {串}\\.$', 身) or re.match(f'^(?P<前>(?:{_名}|(?:The|A) [a-z]+)) (?:{動}|shared|divided) {物} (?:equally|evenly) (?:between|among) {串}\\.$', 身)
    if m:
        n, x, 們 = (m[2], m[3], m[4])
    else:
        m = re.match(f'^{串} (?:{動}|shared|divided) {物} (?:equally|evenly)\\.$', 身)
        if not m:
            return 句們
        n, x, 們 = (m[2], m[3], m[1])
    if 'equally' not in 身 and 'evenly' not in 身:
        return 句們
    人 = re.findall(_名, 們)
    if len(set(人)) != len(人):
        return 句們
    q = re.match(f"^How many ([a-z ]+?) (?:does|did|will) ({_名}|each (?:person|child|one|friend)|each of them) (?:{'|'.join(_詞['得到動詞'])})\\?$", 問)
    if not q or q[1] != x or (q[2][0].isupper() and q[2] not in 人):
        return 句們
    return [f'{n} {x} are shared equally among {len(人)} people.', f'How many {x} does each person get?']

def _總數句(s):
    m = re.match(f'^There (?:are|were) \\d+ ([a-z]+s)(?: in (?:the|a|an) [a-z ]+)?\\.$', s)
    return m[1] if m else None

def _每N中K(句們):
    身, 問 = (句們[:-1], 句們[-1])
    if len(身) != 2:
        return 句們
    i = next((k for k, s in enumerate(身) if re.match('^\\d+ (?:out )?of every \\d+ ', s)), None)
    if i is None or not (物 := _總數句(身[1 - i])):
        return 句們
    m = re.match(f'^(\\d+) (?:out )?of every (\\d+) (?:of the )?{物} (.+)\\.$', 身[i])
    if not m or int(m[1]) > int(m[2]) or _有數(m[3]) or re.search('\\b(?:and|or|but|while)\\b', m[3]):
        return 句們
    問 = re.sub("\\b(do|does|did|are|is|were)n't\\b", '\\1 not', 問)
    問 = re.sub('^How many (?=(?:of them )?(?:are|do|were|did)\\b)(?:of them )?', f'How many {物} ', 問)
    問 = re.sub('^How many of the ', 'How many ', 問)
    if (g := re.match('^How many ([a-z]+) are there(?: in [a-z ]+)?\\?$', 問)) and m[3] == f'are {g[1]}':
        問 = f'How many {物} are {g[1]}?'
    return [身[1 - i], f'{m[1]}/{m[2]} of the {物} {m[3]}.', 問]

def _N中K(句們):
    if len(句們) != 2 or re.search('\\b(?:' + '|'.join(_詞['第三種可能']) + ')\\b', ' '.join(句們), re.I):
        return 句們
    身, 問 = 句們
    m = re.match(f'^(\\d+) out of (?:the )?(\\d+) ([a-z]+s) (are|were) ([a-z]+)\\.$', 身)
    if m and int(m[1]) <= int(m[2]):
        k, n, x, be, 性 = m.groups()
        q = re.match(f"^How many (?:of the )?(?:{x} )?(?:of them )?(?:are|were)(?:n't| not) {性}\\?$", 問)
        if q:
            return [f'There are {n} {x}.', f'{k}/{n} of the {x} are {性}.', f'How many {x} are not {性}?']
        if re.match(f'^What (?:percent|percentage) of the {x} (?:are|were) {性}\\?$', 問):
            return [f'What percent of {n} is {k}?']
        return 句們
    for t in _詞['兩樣結果']:
        尾 = '|'.join(t['尾'])
        m = re.match(f"^((?:{_名}|(?:The|A) [a-z]+)) (?:{'|'.join(t['動'])}) (\\d+) out of (?:the |his |her )?(\\d+) ([a-z ]+s)" + (f' (?:{尾})' if 尾 else '') + '(?: on [a-z ]+)?\\.$', 身)
        if not m or int(m[2]) > int(m[3]) or (t.get('物') and m[4] not in t['物']):
            continue
        k, n, x = (m[2], m[3], m[4])
        原x, x = (x, x.split()[-1])
        主 = f'(?:he|she|they|{m[1]}|{m[1].lower()}|the [a-z]+)'
        if re.match(f"^How many (?:{原x} |of the {原x} |{x} )?(?:did|does|do) {主} (?:(?:get|answer) )?(?:{'|'.join(t['問反'])})\\?$", 問) or re.match(f"^How many (?:{x} )?(?:were|are) (?:{'|'.join(t['問反'])})\\?$", 問):
            return [f'There are {n} {x}.', f"{k}/{n} of the {x} are {t['合']}.", f"The rest are {t['反']}.", f"How many {x} are {t['反']}?"]
        if re.match(f'^What (?:percent|percentage)(?: of (?:the )?{原x})? (?:did|does) {主} (?:get|answer|make)(?: (?:{尾}))?\\?$', 問):
            return [f'What percent of {n} is {k}?']
    return 句們

def _切(題):
    return [s for s in re.split('(?<=[.!?])\\s+', 題.strip()) if s]

def 照題(題: str) -> str:
    if '\n' in 題.strip() or not re.search('\\b(?:into|between|among|share[sd]?|split|out of|of every|divided?)\\b', 題):
        return 題
    原 = _切(題)
    m = re.match('^If ([^,?]+), (how [^?]+\\?)$', 原[-1])
    句們 = 原[:-1] + ([m[1][0].upper() + m[1][1:] + '.', 'How' + m[2][3:]] if m else [原[-1]])
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return 題
    新 = 句們
    for f in (_連自己, _分裝, _等份, _點名平分, _每N中K, _N中K):
        新 = f(新)
    return ' '.join(新) if 新 != 句們 else 題

def 兩頭問(題: str, 問主線, 原題: str=''):
    句們 = _切(題)
    問 = (_切(原題) or 句們)[-1] if 句們 else ''
    if len(句們) < 2 or not re.match('^What (?:is|was|will be) the difference (?:between|in)\\b', 問):
        return None
    身 = ' '.join(句們[:-1])
    import 句子成分
    人 = [p for p in dict.fromkeys(re.findall(f'\\b{_名}\\b', 身)) if 句子成分.是人名(p)]
    if len(人) != 2:
        return None
    a, b = 人
    物 = re.match('^What is the difference (?:between|in) (?:their|the) numbers? of ([a-z]+s)(?: now)?\\?$', 問) or re.match(f'^What is the difference between the number of ([a-z]+s) (?:that )?(?:{a} and {b}|{b} and {a}|they)(?: each)? (?:have|has)(?: now)?\\?$', 問) or re.match(f"^What is the difference between (?:{a}|{b})'s (?:number of )?([a-z]+s) and (?:{a}|{b})'s(?: number of)?(?: [a-z]+s)?\\?$", 問)
    if not 物 and re.match('^What is the difference (?:between|in) their (?:amounts? of )?money(?: now)?\\?$', 問):
        物 = [None, 'dollars']
    if not 物:
        return None
    得 = []
    for x, y in ((a, b), (b, a)):
        新 = f"{身} How many more {物[1]} does {x} have than {y}{(' now' if ' now?' in 問 else '')}?"
        r = 問主線(新)
        if isinstance(r, dict) and r.get('判') == '答':
            得.append(r)
    return 得[0] if len(得) == 1 else None
