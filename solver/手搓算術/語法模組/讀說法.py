# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
import 數詞
_表 = json.loads((Path(__file__).resolve().parent / '讀說法.json').read_text(encoding='utf-8'))

def _或(k):
    return '(?:' + '|'.join(sorted(map(re.escape, _表[k]), key=len, reverse=True)) + ')'
_數詞 = 'one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve'
_數 = f'(?:\\$?\\d[\\d,]*(?:\\.\\d+)?|{_數詞})'
_份 = f'(?:(?:{_數詞}|a)[ -](?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|half|\\d+/\\d+|\\d+(?:\\.\\d+)?(?:%| percent)|{_數})'
_名 = '[A-Z][A-Za-z]*(?: [A-Z])?'
_糊 = re.compile('\\b(?:some|several|a few|many of|most)\\b', re.I)
_助 = {'is': 'be', 'are': 'be', 'was': 'be', 'were': 'be', 'has': 'have', 'have': 'have', 'had': 'have', 'do': 'do', 'does': 'do', 'did': 'do'}
_冠 = {'the', 'a', 'an', 'his', 'her', 'its', 'their', 'my', 'our', 'each', 'every'}
_代 = {'he', 'she', 'it', 'they', 'we', 'i', 'you'}
_掛頭 = re.compile('^(?:Given|If|When|While|After|Before|Although|Though|With|Without|Suppose|Since|As|Because|Assuming|Once|Until)\\b')
_複物 = '(?:[a-z]*[a-z]s|children|people|men|women|geese|mice|fish|sheep|deer)'
_先後字 = '|'.join(map(re.escape, _表['先後']))
_沒做 = re.compile('\\b(?:needs?|needed|must|should|has to|have to|had to|wants?|wanted|plans?|planned|hopes?|hoped|expects?|expected|tries|tried|decides?|decided|supposed|not|never|can|could|will|would|may|might)\\b')

def _原形(w):
    import 詞形
    return _助.get(w) or 詞形.動詞原形(w)

def _單(w):
    import 詞形
    return 詞形.幹(w) or w

def _冠單(w):
    return ('an ' if w[0] in 'aeiou' else 'a ') + w

def _值(s):
    import 數
    s = s.replace(',', '')
    v = s if re.fullmatch('\\d+(?:\\.\\d+)?', s) else 數.取值(s.lower())
    return None if v is None else str(v)

def _大(s):
    return s[:1].upper() + s[1:]

def _小(s):
    w = s.split(' ')[0]
    return s if w.lower() not in _冠 | _代 - {'i'} | set(_數詞.split('|')) | {'half'} else s[:1].lower() + s[1:]

def 主動賓(句: str):
    詞 = 句.rstrip('.!').split(' ')
    首 = re.sub('\\W', '', 詞[0])
    for i in range(1, min(len(詞), 9)):
        w, 前 = (詞[i], 詞[i - 1])
        if not re.fullmatch('[a-z]+', w) or 前.lower() in _冠 | {'of', 'and', 'or', 'in', 'on', 'at', 'for', 'to', 'with', 'new', 'more'} or re.search('\\d|,', 前):
            continue
        r = _原形(w)
        if not r:
            continue
        複 = 首.lower() in ('they', 'we', 'i', 'you') or 'and' in 詞[:i] or (bool(re.search('[a-z]s$|children|people|men|women$', 前)) and 前[:1].islower())
        if w == r and (not 複) and (w not in _助):
            過 = w in ('read', 'put', 'cut', 'hit', 'set', 'let', 'cost')
            if not 過:
                continue
        if w != r and w.endswith('ing'):
            continue
        if w not in _助 and w.endswith('s') and 複 and (w != r) and (首.lower() not in ('everyone',)) and ('and' in 詞[:i]):
            continue
        return (' '.join(詞[:i]), w, ' '.join(詞[i + 1:]))
    return None

def _複主(主):
    return 主.lower() in ('they', 'we', 'i', 'you') or ' and ' in 主 or (bool(re.search('(?:[a-z]s|children|people|men|women)$', 主) and re.search('(?:^|\\s)[a-z]+$', 主)) and (not re.match('(?i)(?:a|an|each|every|one) ', 主)))

def _配(動, 主, 像=None):
    import 詞形
    r = _原形(動) or 動
    if r == 'be':
        return ('were' if _複主(主) else 'was') if 像 in ('was', 'were') else 'are' if _複主(主) else 'is'
    過 = 像 and 像 not in ('has', 'have', 'is', 'are') and (not (像 == _原形(像) or (像.endswith('s') and _原形(像) + 's' in (像, 像[:-2] + 's')) or 像 == 詞形._取預設庫().第三稱(_原形(像) or 像)))
    if 過 or 像 in ('had', 'was', 'were', 'did'):
        v = 詞形.動詞變化(r)
        return 'had' if r == 'have' else v.get('過') or r
    return r if _複主(主) else 'has' if r == 'have' else 詞形._取預設庫().第三稱(r)

def _數物(句):
    import 每句出事實
    出 = []
    for m in re.finditer(f'(?i)(?<![\\w.$/])({_數}) (?:[a-z]+ )?([a-z]+s|children|people|men|women)\\b', 句):
        if 每句出事實._幹(m[2].lower()) not in _單位() and m[2].lower() not in ('is', 'was', 'has', 'does', 'times'):
            出.append((m[1], m[2]))
    return 出

def _單位():
    import 句法解壓
    return 句法解壓._單元

def _指前面(句, 前, 題):
    m = re.match(f"^(.+?),? (?:and |with )?({_份}) of ({_或('指前面那群')}) (.+)$", 句)
    if not m or _掛頭.match(句):
        return None
    群 = {n for _, n in _數物(m[1])}
    if len(群) != 1:
        return None
    y = 群.pop()
    if re.search(f',? (?:and|while|but) {_名} [a-z]+ .*\\b{_數}\\b', m[4]):
        return None
    if (k := re.match(f'^((?:{_名}|he|she|it|they|(?:the|his|her|their) [a-z]+)) ([a-z]+)( [^.]*)?\\.?$', m[4])) and _原形(k[2]):
        份, 餘 = (f' {_小(m[2])} of the {y}', k[3] or '')
        return ([m[1].rstrip(',') + '.', f'{_大(k[1])} {k[2]}' + (餘 + 份 if 餘.strip() in ('him', 'her', 'them', 'me', 'us') else 份 + 餘) + '.'], {'字': m[3], '義': '指前面那群', '甲': m[2], '乙': y})
    尾 = re.sub(f",? and ({_份}) of {_或('指前面那群')} ", lambda k: f'. {_大(k[1])} of the {y} ', m[4])
    return ([m[1].rstrip(',') + '.', *_切(f'{_大(m[2])} of the {y} {尾}')], {'字': m[3], '義': '指前面那群', '甲': m[2], '乙': y})

def _那個(句, 前, 題):
    m = re.search('(?i)\\b(the|an?) ((?:[a-z]+ )?[a-z]+) of (.+)$', 句)
    k = m and re.search(f"\\b({_或('那個')}) of\\b", m[3])
    if not k or re.search('(?i)\\bthan$', 句[:m.start(3) + k.start()].rstrip()):
        return None
    屬 = m[2]
    全 = 句[:m.start(3) + k.start()] + 'the ' + 屬 + ' of' + 句[m.start(3) + k.end():]
    兩 = re.split(f",? {_或('兩件事並列')} (?=the {re.escape(屬)} of )", 全, maxsplit=1)
    if len(兩) != 2 or re.search('\\d.* (?:more|less|fewer|greater|longer|shorter|taller|heavier|lighter|older|younger|higher|lower)\\.?$', 句) or re.search('\\b(?:sum|difference|total|average|product|between)\\b', 兩[0]) or (not re.search('\\d|\\b(?:%s)\\b' % _數詞, 兩[0])) or _掛頭.match(句) or (not 主動賓(兩[1]) and (not re.search(f" of {_名} {_或('屬性動')} ", 兩[1]))):
        return None
    return ([_屬性句(_句(x)) for x in 兩], {'字': k[1], '義': '同一個屬性', '甲': 屬, '乙': 兩[1]})

def _屬性句(句):
    m = re.match(f"^The ({_或('屬性')}) of (.+?) {_或('屬性動')} (.*\\d.*)\\.$", 句)
    if not m:
        return 句
    if m[1] == 'price':
        return f'{_大(m[2])} costs {m[3]}.'
    屬 = {'side': 'side length', 'edge': 'edge length'}.get(m[1], m[1])
    return f"{_大(m[2])} has {('an' if 屬[0] in 'aeiou' else 'a')} {屬} of {m[3]}."

def _先後(句, 前, 題):
    m = re.match(f'^(.+?)(?:,? (?:just|right|shortly|(?:an?|one|two|three|\\d+|a few|some) (?:second|minute|hour|day|week|month|year)s?))?,? ({_先後字}) ([a-z]+ing)( .+)\\.$', 句)
    if not m or _掛頭.match(句) or _沒做.search(m[1]) or re.search(', (?:while|and|but|whereas|so|then) |;| (?:while|because|if|when|can|could|will|would) ', m[1]) or re.search(', ', m[4]):
        return None
    頭 = 主動賓(re.sub('^(?:Meanwhile|Then|Later|Next|First|Yesterday|Today|(?:On|In) [A-Z]?[a-z]+), ', '', m[1]))
    if not 頭 or not re.search(f'\\b{_數}\\b', m[4]) or (not (r := _原形(m[3]))):
        return None
    主, 動, 賓 = 頭
    物 = re.match(f'^((?:out |away |up )?)(?:(?:of )?(?:its|their|his|the) )?(.*)$', m[4].strip())
    if r in _表['收進來']:
        n = re.match(f'^({_數}) (?:new |more |additional |extra )?([a-z]+)$', 物[2])
        if not n:
            return None
        後 = f"{_大(n[1])} new {n[2]} join {_小(re.sub('^(?:An?|a|an) ', 'the ', 主))}."
    else:
        代 = re.sub('^(?:An?|a|an) ', 'The ', 主)
        受 = 物[2]
        if re.match('(?:him|her|them)\\b(?! own)', 受) and (not re.match(f'her (?!{_數}\\b)', 受)):
            別 = [n for n in dict.fromkeys(re.findall('\\b[A-Z][a-z]+\\b', m[1])) if n not in 主.split()]
            if len(別) != 1 or 受.startswith('them'):
                return None
            受 = 別[0] + 受[3:]
        受 = re.sub('\\band ([a-z]+ing)\\b', lambda k: 'and ' + (_配(_原形(k[1]), 主, 動) if _原形(k[1]) else k[1]), 受)
        後 = f'{代} {_配(r, 主, 動)} {物[1]}{受}.'
    return ([m[1] + '.', 後], {'字': m[2], '義': '先後', '甲': m[1], '乙': 後})

def _整體裡(句, 前, 題):
    m = re.match(f"^{_或('整體裡').replace('(?:', '(?i:', 1)} (?:the |these |its |his |her |their )?(?:total of )?({_數}) ((?:(?!already|currently)[a-z]+ )?{_複物})(?: (?:already|currently))?(?: ((?:in|at|on) (?:a|an|the|his|her|their) [a-z]+(?: [a-z]+)?))?, ({_份}) (.+)$", 句)
    if not m or m[2].split()[-1] in _單位() or re.match('(?:dollars|and|or|times|more|fewer|less|of|percent|other|others)\\b', m[5]):
        return None
    y = m[2]
    尾 = re.sub(f'(,? and |, )({_份}) (?=(?:are|were|is|was|have|has|had)\\b)', f'\\g<1>\\g<2> of the {y} ', m[5])
    if re.match(f'(?:are|were|is|was) [a-z]+ing {re.escape(y)}\\b', m[5]):
        return None
    出 = [f'{_大(m[4])} of the {y} {尾}']
    if not any((n.split()[-1] == y.split()[-1] and _值(k) == _值(m[1]) for s in 前 for k, n in _數物(s))):
        處 = re.match('(?:in|at|on) (?:a|an|the) (.+)$', m[3] or '')
        出.insert(0, f"{('An' if 處[1][0] in 'aeiou' else 'A')} {處[1]} has {m[1]} {y}." if 處 else f"There are {m[1]} {y}{(' ' + m[3] if m[3] else '')}.")
    return (出, {'字': 'of', '義': '整體裡的', '甲': m[4], '乙': f'{m[1]} {y}'})

def _每對(句, 前, 題):
    if _糊.search(題):
        return None
    物 = '([a-z]+(?: (?!in\\b|at\\b|on\\b)[a-z]+)?)'
    每 = f"{_或('對每')} {_或('每')} (?:({_數}) )?{物}"
    尾處 = '(?: (?:in|at|on) (?:an?|the|his|her|their) [a-z]+)?'
    m = re.match(f'^(?i:{每}){尾處},? (?:there (?:are|were|is|was)|(?:the|a) [a-z]+ (?:has|have|had)|we have) ({_數}) {物}{尾處}\\.$', 句)
    if m:
        頭, a, x, b, y = (None, m[1], m[2], m[3], m[4])
    else:
        m = re.match(f'^(?:(.+?)(?:,? (?:with|and there are|and has|including)|:) |There (?:are|were) |(?:A|An|The) [a-z]+ (?:has|have|had) )({_數}) {物} {每}{尾處}\\.$', 句)
        if not m:
            return None
        頭, b, y, a, x = (m[1], m[2], m[3], m[4], m[5])
    a, b = (_值(a or '1'), _值(b))
    if not a or not b or a == '1' or {_單(x.split()[-1]), _單(y.split()[-1])} & set(_單位()) or ('$' in 句):
        return None
    if re.search('(?:ed|ing)$', x) or re.search('(?:ed|ing)$', y) or _掛頭.match(句):
        return None
    if 頭 and (not _數物(頭)):
        return None
    頭句 = [頭 + '.'] if 頭 else []
    頭句 = [re.sub(', all of which (are|were) ', lambda k: f'. The {_數物(h)[-1][1]} {k[1]} ', h) if ', all of which ' in h else h for h in 頭句]
    return ([*頭句, f'The ratio of {x} to {y} is {a}:{b}.'], {'字': 'every', '義': '比', '甲': x, '乙': y, '比': f'{a}:{b}'})

def _各照順序(句, 前, 題):
    m = re.match(f"^(.+?),? {_或('各照順序')}\\.$", 句)
    if not m:
        return None
    s = m[1]
    串 = lambda 元: f'{元}(?:, {元})*,? and {元}'
    值 = f'(?:\\$?\\d[\\d,]*(?:\\.\\d+)?%?|{_數詞})'
    量 = re.search(f"({串(f'{值}(?: [a-z]+)?')})((?: [a-z]+)*)$", s)
    人 = re.search(f"({串('(?:[A-Z][a-z]+(?: [A-Z])?|(?:an?|the) [a-z]+)')})", s)
    if not 量 or not 人 or 人.end() > 量.start():
        return None
    拆 = lambda t: re.split(',? and |, ', t)
    甲們, 量們 = (拆(人[1]), 拆(量[1]))
    if len(甲們) != len(量們):
        return None
    首量 = 量們[-1].split(' ', 1)
    單 = ' ' + 首量[1] if len(首量) > 1 else ''
    量們 = [x if ' ' in x else x + 單 for x in 量們]
    頭, 中 = (s[:人.start()], s[人.end():量.start()].strip())
    出 = []
    for a, n in zip(甲們, 量們):
        動 = 中.split(' ')
        if not 頭.strip():
            if not _原形(動[0]):
                return None
            餘 = re.sub('\\b([a-z]+s) of$', lambda k: _冠單(_單(k[1])) + ' of', re.sub('^((?:side|edge) )(length)s of$', 'a \\1\\2 of', ' '.join(動[1:]))) if re.search('s of$', ' '.join(動[1:])) else ' '.join(動[1:])
            出.append(f"{_大(a)} {(_配(動[0], a, 動[0]) + ' ' + 餘).strip()} {n}{量[2]}.")
        else:
            k = re.match('^(The) ([a-z ]+) of $', 頭)
            if not k or 動[0] not in _助:
                return None
            出.append(_屬性句(f"The {' '.join(k[2].split()[:-1] + [_單(k[2].split()[-1])])} of {a} {_配(動[0], a, 動[0])} {n}{量[2]}."))
    return (出, {'字': 'respectively', '義': '照順序對', '甲': 甲們, '乙': 量們})

def _也一樣(句, 前, 題):
    做 = '(does|do|did|is|are|was|were|has|have|had)'
    誰 = f'({_名}(?: and {_名})?|(?:his|her|the) [a-z]+)'
    式 = [f"^(.+?)(?:,|;)? (?:and )?(?:{_或('也一樣前')}) {做} {誰}\\.$", f"^(.+?)(?:,|;)? and {誰} {做} {_或('也一樣後')}(?: thing)?\\.$"]
    單句 = [f'^So {做} {誰}\\.$', f"^{誰} {做} {_或('也一樣後')}(?: thing)?\\.$"]
    源 = None
    for i, p in enumerate(式):
        if (m := re.match(p, 句)):
            源, 誰們, 留 = (m[1], m[3] if i == 0 else m[2], True)
            break
    else:
        for i, p in enumerate(單句):
            if (m := re.match(p, 句)) and 前:
                源, 誰們, 留 = (前[-1].rstrip('.'), m[2] if i == 0 else m[1], False)
                break
    k = 源 and 主動賓(源)
    if not k or re.search('\\b(?:as (?:many|much|old|tall|long|far|fast|big|heavy)|than)\\b', 源) or _掛頭.match(源) or (not re.search(f'\\b{_數}\\b', k[2])) or re.search("\\b(?:not|never)\\b|n't", 源):
        return None
    受 = k[2]
    if re.search('\\b(?:his|her|its|their)\\b', 受):
        if re.search('\\b[A-Z][a-z]+\\b', 受) or not re.match(_名 + '$', 誰們) or (not re.match(_名 + '$', k[0])):
            return None
        受 = re.sub('\\b(?:his|her)\\b', 誰們 + "'s", 受)
    return (([源 + '.'] if 留 else []) + [f'{_大(誰們)} {_配(k[1], 誰們, k[1])} {受}.'], {'字': 'so', '義': '同一件事換人', '甲': 誰們, '乙': 源})
_給同物 = re.compile(f"^(?P<誰>{_名}|He|She|The [a-z]+) (?P<v>[a-z]+) (?P<n>\\d+) (?P<x>[a-z]+s) to (?P<a>[A-Za-z' ]+?)(?P<接>\\.|,? and (?P<餘>.+))$")
_倍給 = re.compile(f"^(?P<倍>half|twice|double|triple|(?:{_數詞}) times|\\d+ times) (?:{_或('那麼多')}|as many)(?: (?P<y>[a-z]+s))? to (?P<b>[A-Za-z' ]+)\\.$")

def _同人那麼多(句, 前, 題):
    後, 源, 留 = (None, _給同物.match(句), True)
    if 源 and 源['餘']:
        後 = _倍給.match(源['餘'])
    elif 前 and (源 := _給同物.match(前[-1])) and (not 源['餘']):
        m = re.match(f'^(?P<誰>{_名}|He|She|The [a-z]+) (?P<v>[a-z]+) (?P<餘>.+)$', 句)
        後, 留 = (m and m['v'] == 源['v'] and (m['誰'] in (源['誰'], 'He', 'She')) and _倍給.match(m['餘']), False)
    if not 後:
        return None
    n, 倍 = (int(源['n']), 後['倍'])
    if 倍 == 'half' and n % 2:
        return None
    值 = n // 2 if 倍 == 'half' else n * (數詞.倍數詞.get(倍) or int(_值(倍.split()[0])))
    頭 = [f"{源['誰']} {源['v']} {源['n']} {源['x']} to {源['a']}."] if 留 else []
    return ([*頭, f"{源['誰']} {源['v']} {值} {後['y'] or 源['x']} to {後['b']}."], {'字': 'that many', '義': '同一個人再給一次', '倍': 倍, '值': 值})

def _自己那麼多(句, 前):
    from 補空格 import _性別
    m = re.search(f"\\b(?P<倍>half|twice|double|triple|(?:{_數詞}) times|\\d+ times) (?:of )?(?:{_或('那麼多')}|as (?:many|much))(?: (?:of )?(?P<物>[a-z]+s))?(?= (?:on|in|during|at|the next|the following|yesterday|today|last|this)\\b)", 句)
    if not m:
        return None
    頭 = []
    if (分 := re.match('^(?P<源>.+?),? (?:and|but)(?: then)? $', 句[:m.start()])):
        頭, 源, 我 = ([分['源'] + '.'], 分['源'] + '.', None)
    else:
        源, 我 = (前[-1] if 前 else '', 主動賓(句))
        if not 我:
            return None
    k, 物 = (源 and 主動賓(源), re.findall(f'(?<![\\w.$/])({_數}) ([a-z]+s)\\b', 源))
    if not k or len(物) != 1 or (m['物'] and m['物'] != 物[0][1]):
        return None
    if 我 and (not (我[1] == k[1] and (我[0] == k[0] or (我[0].lower() in _代 and _性別(k[0]) in ({'he': 'm', 'she': 'f'}.get(我[0].lower()), None))))):
        return None
    倍 = {'double': 'twice', 'triple': 'three times'}.get(m['倍'], m['倍'])
    後 = f'{倍} as many {物[0][1]}{句[m.end():]}'
    return ([*頭, f'{k[0]} {k[1]} {後}' if 頭 else 句[:m.start()] + 後], {'字': 'that many', '義': '倍', '甲': k[0], '乙': k[0], '倍': 倍})

def _那麼多(句, 前, 題):
    m = re.search(f"\\b(half|twice|double|triple|{_數詞} times|\\d+ times|\\d+/\\d+)(?: of)? {_或('那麼多')}(?: (?:of )?([a-z]+s))?", 句)
    if (自己 := _自己那麼多(句, 前)):
        return 自己
    if not m:
        return None
    分 = re.match(f'^(.+?),? (?:and|while|but|whereas) (?={_名} [a-z])', 句[:m.start()])
    頭, 源 = ([], 前[-1] if 前 else '')
    if 分 and _數物(分[1]) and (not _掛頭.match(句)):
        頭, 源 = ([分[1] + '.'], 分[1] + '.')
        句 = 句[分.end():]
        m = re.search(m.re, 句)
    k, 我 = (源 and 主動賓(re.sub('^[A-Z][^,\\d]*, ', '', 源)), 主動賓(句))
    if not k or not 我 or _數物(句[:m.start()]) or (我[0].lower() in _代) or (k[0].lower() in _代) or (not re.match(_名 + '$', 我[0])) or (我[0] == k[0]) or (not re.match(_名 + '$', k[0])):
        return None
    物 = _數物(源) or re.findall(f'(?<![\\w.$/])({_數}) ([a-z]+s)\\b', 源)
    if len(物) != 1 or (m[2] and m[2] != 物[0][1]):
        return None
    倍 = {'double': 'twice', 'triple': 'three times'}.get(m[1], m[1])
    return ([*頭, 句[:m.start()] + f'{倍} as many {物[0][1]} as {k[0]}' + 句[m.end():]], {'字': 'that many', '義': '倍', '甲': 我[0], '乙': k[0], '倍': 倍})

def _後來(句, 前, 題):
    m = re.match(f"^((?:How|What|Who)\\b.*?),? {_或('後來')}\\?$", 句)
    if m and re.match('How much\\b', 句) and re.search('(?i)\\bin the end\\?$', 句):
        return None
    return ([m[1] + ' now?'], {'字': 'afterward', '義': '現在'}) if m else None

def _動詞就是(句, 前, 題):
    import 詞形
    for 片, 換 in _表['動詞就是'].items():
        動, 介 = 片.split()
        形 = 詞形.動詞變化(動) or {}
        if re.search(f'\\b{動}\\b(?! {介}\\b)', _切(題)[-1]):
            continue
        for 格 in ('三', '過', '原'):
            v = 形.get(格)
            m = v and re.search(f'\\b{v} {介} (?={_數}\\b)', 句)
            if m:
                新 = (詞形.動詞變化(換) or {}).get(格) or 換
                return ([句[:m.start()] + 新 + ' ' + 句[m.end():]], {'字': 片, '義': '就是 ' + 換})
            m = v and re.search(f'\\b{v} ({_數}) of (?:them|those|these) {介}(?=[.,?!]|$| and\\b)', 句)
            if m:
                新 = (詞形.動詞變化(換) or {}).get(格) or 換
                return ([句[:m.start()] + f'{新} {m[1]}' + 句[m.end():]], {'字': 片, '義': '就是 ' + 換})
    return None

def _多遠(句, 前, 題):
    if not 句.endswith('?'):
        return None
    複 = {'kilometer': 'kilometers', 'mile': 'miles', 'meter': 'meters', 'foot': 'feet', 'yard': 'yards'}
    單 = {複.get(w, w) for w in _表['長度單位'] if re.search(f'\\d {w}\\b|\\b{w} (?:per|an) ', 題)}
    新, 標 = (句, {'字': 'in N more', '義': 'in another N'})
    if len(單) == 1 and (not re.search(f"\\bin {_或('長度單位')}\\b", 句)):
        u = next(iter(單))
        新 = re.sub('\\b([Hh])ow far (?=(?:does|did|do|can|will|could|would) )', lambda m: f'{m[1]}ow many {u} ', 句)
        if 新 != 句:
            標 = {'字': 'how far', '義': '幾' + u}
    新 = re.sub(f'\\bin ({_數}) more (?=(?:hours|minutes|days)\\b)', 'in another \\1 ', 新)
    return ([新], 標) if 新 != 句 else None

def _錢剩多少(句, 前, 題):
    if not re.match(f"^How much money {_或('剩')}(?: over)?\\?$", 句):
        return None
    import 句子成分
    人 = {w for s in 前 for i, w in enumerate(re.findall("[A-Za-z']+", s)) if w[:1].isupper() and 句子成分.是人名(w)}
    if len(人) != 1 or re.search('\\b(?:his|her|their) (?:mother|father|mom|dad|sister|brother|friend|aunt|uncle)\\b', 題):
        return None
    return ([f'How much money does {人.pop()} have left?'], {'字': 'remains', '義': '那個人剩的'})
_元 = '(?:\\$\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)? (?:dollars?|cents))'

def _附加名(題: str) -> str:
    from 概念.附加費 import 名目們
    return f"(?:[a-z]+ )?(?:{'|'.join(sorted(map(re.escape, 名目們()), key=len, reverse=True))})"

def _還沒加的(句, 前, 題):
    import 題文正規
    名, 多少 = (_附加名(題), f'(?P<多>{_元}|\\d+(?:\\.\\d+)?(?:%| percent))')
    字 = _或('還沒加')
    價 = f'[^,.?$]*?{_元}'
    m = re.match(f'^(?P<主>{價}),? {字} (?:an? |the ){多少} (?P<名>{名})\\.$', 句) or re.match(f"^{字.replace('(?:', '(?i:', 1)} (?:an? |the ){多少} (?P<名>{名}), (?P<主>{價})\\.$", 句) or re.match(f'^(?P<主前>[^,.?$]+?) adds (?:an? |the ){多少} (?P<名>{名}) to (?:an?|the) (?P<帳>bill|total|order) of (?P<元>{_元})\\.$', 句)
    if m and (有 := re.match(f'^(?P<人>[A-Z][a-z]+|The [a-z]+) (?:has|had) {_元}$', m.groupdict().get('主') or '')) and re.search(f"(?i)\\b(?:now|{_或('剩')[3:-1]}|left|remaining)\\b", 題文正規.切句(題)[-1]):
        return ([m['主'], f"{有['人']} spends {m['多']} of the money" if m['多'][-1] in '%t' and 'dollar' not in m['多'] and ('cent' != m['多'][-4:]) else f"{有['人']} pays {m['多']}"], {'字': 'before', '義': f"後來付了 {m['名']}"})
    if m and m.groupdict().get('主') and (not re.search(f" {_或('多少錢的動')} (?:\\$|\\d)", m['主']) or re.match(f"^{_或('每')}\\b", m['主'], re.I)):
        return None
    if m:
        d = m.groupdict()
        return ([d['主'] if d.get('主') else f"The {d['帳']} is {d['元']}", f"The {d['名']} is {d['多']}"], {'字': 'before', '義': f"還沒加 {d['名']}"})
    if (m := re.match(f"^(?P<主>{價}),? (?:and )?{_或('含在裡面')} (?:an? |the ){多少} (?P<名>{名})\\.$", 句)) and _問最後付多少(題文正規.切句(題)[-1], 題):
        return ([m['主']], {'字': 'including', '義': f"{m['名']} 已經在裡面，問的是一共付多少"})
    m = re.match(f'^(?P<主>{價}) {字} (?:the )?(?P<名>{名})\\.$', 句)
    if m and re.search(f"\\b{re.escape(m['名'].split()[-1])}\\b[^.?]*\\d|\\d[^.?]*\\b{re.escape(m['名'].split()[-1])}\\b", 題.replace(句, '')):
        return ([m['主']], {'字': 'before', '義': f"{m['名']} 另外說了"})
    return None

def _問最後付多少(句: str, 題: str) -> str:
    末, 付, 物 = (_或('最後的'), _或('要付的'), _或('最後要付'))
    if re.match(f'^(?:What|How much) (?:is|was|will be) the (?:{末} )?(?:{物} {付}|amount)\\?$', 句) or re.match('^How much (?:must|should|will) be paid(?: in total| in all| altogether)?\\?$|^How much (?:do|must|should|will) you pay(?: in total| in all| altogether)?\\?$', 句):
        return 'How much is paid in total?'
    return 'What is the total cost?' if re.match(f"^How much (?:does|did|will) [^?]+? cost(?: in total)?,? {_或('加了以後')} (?:the )?{_附加名(題)}\\?$", 句) else ''

def _最後要付(句, 前, 題):
    if not 句.endswith('?') or not any((re.search(f'\\b{_附加名(題)}\\b', s) and re.search('\\d', s) for s in 前)):
        return None
    if (m := re.match(f'^How much more (?:do|does|did|must|will) [^?]+? pay because of (?:the |this |that )?(?P<名>{_附加名(題)})\\?$', 句)):
        return ([f"How much is the {m['名']}?"], {'字': 'because of', '義': f"多付的就是 {m['名']}"})
    新 = _問最後付多少(句, 題)
    return ([新], {'字': 'payable', '義': '加了以後一共付多少'}) if 新 and 新 != 句 else None
讀法們 = [_同人那麼多, _整體裡, _指前面, _那個, _先後, _每對, _各照順序, _也一樣, _那麼多, _後來, _動詞就是, _多遠, _錢剩多少, _還沒加的, _最後要付]

def _句(s):
    s = s.strip().rstrip(',')
    return _大(s if s[-1:] in '.!?' else s + '.')

def _切(題):
    return [x for x in re.split('(?<=[.!?])\\s+', 題.strip()) if x]

def 讀(題: str) -> dict:
    出, 筆 = ([], [])
    for i, 句 in enumerate(_切(題), 1):
        待, 深 = ([句], 0)
        while 待:
            s = 待.pop(0)
            r = None
            if 深 < 8 and (not _糊.search(s)):
                for f in 讀法們:
                    r = f(s, 出, 題)
                    if r:
                        break
            if r and r[0] != [s]:
                筆.append({'句': i, **r[1]})
                待 = [_句(x) for x in r[0]] + 待
                深 += 1
            else:
                出.append(s)
    return {'句們': 出, '筆': 筆}

def 照題(題: str) -> str:
    if '\n' in 題.strip():
        return 題
    r = 讀(題)
    return ' '.join(r['句們']) if r['筆'] else 題
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        r = 讀(q)
        print(' '.join(r['句們']))
        print('  ', r['筆'])
