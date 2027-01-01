# -*- coding: utf-8 -*-
from __future__ import annotations
import math
import os
import re
import 題文正規
import sys
import time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import 思考迴圈_目標 as G
import 思考迴圈_時點 as 時點
import 思考迴圈_百分 as 百分
import 思考迴圈_價目 as 價目
import 數詞 as _數詞表
螺旋宣告 = {'名': '思考迴圈（手段目的分析：工具登記＋往回鏈＋每步一句英文＋讀回核對）', '檔': '語法模組\\思考迴圈.py', '吃': ['題文（主讀法拒答的題）'], '算': ['格（主體, 單位, 事件）', '目標格', '工具：需要→產出', '往回鏈子目標'], '守': ['每步讀回一致才採用', '題中每個數都要讀進格、都要用到（資訊守恆）'], '註': '#425 第一任'}

def 開():
    return os.environ.get('思考迴圈', '1') not in ('0', 'false', 'False')

def _表():
    from 單位 import 表 as T
    return T
_單位正名 = {'mph': 'mile/hour', 'kph': 'kilometer/hour', 'km/h': 'kilometer/hour', 'kmh': 'kilometer/hour'}
_時長維 = {'時間'}
_長度維 = {'長度英制', '長度公制'}

def _單(w):
    w = w.lower().strip(' .,')
    if w in _單位正名:
        return _單位正名[w]
    m = re.fullmatch('(square|sq\\.?|cubic) (\\w+)', w)
    if m:
        return ('cubic ' if m.group(1) == 'cubic' else 'square ') + _單(m.group(2))
    T = _表()
    u = T.fixed_table().lookup(w)
    if u is not None and u.dim != '個數':
        return u.english[0]
    return T.singular(w)

def _維(單):
    if '/' in 單:
        return '率'
    u = _表().fixed_table().lookup(單)
    return u.dim if u is not None else None

def _倍率(單):
    u = _表().fixed_table().lookup(單)
    return u.factor if u is not None else None

def _複(單):
    if '/' in 單:
        return 單
    if 單.startswith(('square ', 'cubic ')):
        a, b = 單.split(' ', 1)
        return f'{a} {_複(b)}'
    u = _表().fixed_table().lookup(單)
    if u is not None and u.dim != '個數':
        return u.english[1]
    if 單 in ('person',):
        return 'people'
    if 單.endswith(('s', 'sh', 'ch', 'x')):
        return 單 + 'es'
    if 單.endswith('y') and len(單) > 2 and (單[-2] not in 'aeiou'):
        return 單[:-1] + 'ies'
    if 單.endswith('f') and 單 in ('shelf', 'loaf', 'leaf'):
        return 單[:-1] + 'ves'
    return 單 + 's'

def _數字串(v):
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    x = float(v)
    return f'{x:g}' if abs(x * 100 - round(x * 100)) < 1e-09 else f'{v.numerator}/{v.denominator}'

def _量說(v, 單):
    if 單 == 'dollar':
        return f'${_數字串(v)}'
    if 單 == 'age':
        return f'age {_數字串(v)}'
    if '/' in 單:
        a, b = 單.split('/')
        return f'{_量說(v, a)} per {b}'
    return f'{_數字串(v)} {(單 if F(v) == 1 else _複(單))}'
_數詞 = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100}
for _t, _v in (('sixty', 60), ('seventy', 70), ('eighty', 80), ('ninety', 90), ('thirteen', 13), ('fourteen', 14), ('sixteen', 16), ('seventeen', 17), ('eighteen', 18), ('nineteen', 19), ('zero', 0)):
    _數詞[_t] = _v
for _t in ('twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'):
    for _u in ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'):
        _數詞[f'{_t}-{_u}'] = _數詞[_t] + _數詞[_u]
_倍詞 = {'twice': F(2), 'double': F(2), 'thrice': F(3), 'triple': F(3), 'half': F(1, 2)}
_N = '(?:\\d[\\d,]*(?:\\.\\d+)?|' + '|'.join(sorted(_數詞, key=len, reverse=True)) + ')'
_停 = {'of', 'per', 'a', 'an', 'each', 'every', 'to', 'in', 'on', 'for', 'and', 'or', 'that', 'which', 'who', 'is', 'are', 'was', 'were', 'than', 'more', 'fewer', 'less', 'at', 'from', 'with', 'by', 'if', 'the', 'it', 'he', 'she', 'they', 'his', 'her', 'their', 'times', 'as', 'but', 'so', 'will', 'would', 'can', 'could', 'does', 'did', 'do', 'has', 'have', 'had', 'off', 'into', 'out', 'left', 'after', 'before', 'during', 'while', 'when', 'total', 'all', 'how', 'what', 'this', 'these', 'those', 'its', 'him', 'them', 'be', 'been', 'being', 'then', 'there', 'about', 'over', 'long', 'tall', 'wide', 'high', 'deep', 'old', 'heavy', 'big', 'away', 'up', 'down', 'back', 'worth'}
_非名 = {'The', 'A', 'An', 'If', 'It', 'How', 'What', 'Each', 'Every', 'In', 'On', 'During', 'After', 'Then', 'She', 'He', 'They', 'His', 'Her', 'Their', 'There', 'This', 'That', 'These', 'Those', 'When', 'While', 'For', 'At', 'From', 'Of', 'And', 'But', 'So', 'Some', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'To', 'Is', 'Are', 'Was', 'Were', 'Do', 'Does', 'Did', 'Can', 'Will', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Mr', 'Mrs', 'Ms', 'Dr', 'MPH', 'I', 'We', 'You', 'Last', 'Next', 'Today', 'Yesterday', 'Tomorrow', 'Among', 'With', 'By', 'Since', 'As', 'Before', 'Over', 'Half', 'All', 'Both', 'Any', 'Most', 'Many', 'Several', 'Mother', 'Father', 'Mom', 'Dad', 'Another', 'Other', 'Later', 'Finally', 'Now', 'Meanwhile', 'Also', 'Only', 'Still', 'Calculate', 'Find', 'Determine', 'Compute', 'Work', 'Figure', 'Given', 'Assuming', 'Suppose'}
_數樣 = re.compile('\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?|\\b(?:' + '|'.join(sorted(_數詞, key=len, reverse=True)) + '|half|twice|double|triple|thrice|once|quarter|dozen|percent|(?:a|one|two|three) (?:third|fourth|fifth|sixth|eighth|tenth)s?)\\b', re.I)
_變化詞 = re.compile('\\b(left|remain\\w*|still|more|less|fewer|now|after|average|change|save[sd]?|end|rest|profit|longer|shorter|before|increase\\w*|decrease\\w*|difference|extra|lose|lost|spent|spend|older|younger|ago|percent|percentage|fraction|ratio|exceed\\w*|surpass\\w*|beat|short|miss(?:ed)?)\\b', re.I)
_助 = {'does', 'did', 'do', 'will', 'can', 'could', 'would', 'is', 'are', 'were', 'was', 'has', 'have', 'had', 'should', 'must', 'may', 'might', 'shall', 'need', 'needs'}
_泛動 = {'have', 'has', 'had', 'get', 'got', 'make', 'made', 'there', 'total', 'altogether', 'all', 'combined', 'together', 'both', 'need', 'needed', 'in', 'now', 'then', 'they', 'he', 'she', 'we', 'you', 'i', 'it', 'his', 'her', 'their'}
_代名 = {'he', 'she', 'his', 'her', 'him', 'they', 'them', 'their', 'i', 'we', 'you', 'my', 'our'}
_不規則動 = {'went', 'came', 'ate', 'gave', 'took', 'made', 'got', 'saw', 'sold', 'bought', 'did', 'ran', 'swam', 'flew', 'drove', 'rode', 'wrote', 'sang', 'put', 'found', 'spent', 'won', 'lost', 'grew', 'drew', 'threw', 'caught', 'brought', 'kept', 'sat', 'stood', 'met', 'paid', 'said', 'told', 'knew', 'began', 'broke', 'chose', 'fell', 'felt', 'held', 'hid', 'led', 'lent', 'slept', 'split'}
_ly名 = {'family', 'supply', 'butterfly', 'jelly', 'belly', 'lily', 'ally', 'rally', 'assembly', 'bully', 'holly', 'folly', 'monopoly', 'anomaly', 'dragonfly', 'firefly', 'gadfly', 'housefly', 'melancholy', 'panoply', 'reply', 'doily', 'trolly', 'gully', 'jolly'}

def _副(w):
    w = w.lower()
    return w.endswith('ly') and len(w) > 4 and (w not in _ly名)

def _值(s):
    s = s.lower().replace(',', '')
    return F(_數詞[s]) if s in _數詞 else F(s)

class 帳:

    def __init__(self):
        self.格 = {}
        self.關係 = []
        self.共用 = []
        self.數 = []
        self.目標 = None
        self.動 = {}
        self.物名 = {}
        self.未讀 = []
        self.問拒 = None
        self.面 = []
        self.問文 = ''
        self.全文 = ''
        self.人 = set()
        self.爭議 = None
        self.否定 = None
        self.衍生 = None
        self.時點 = {}
        self.句文 = {}
        self.剩類 = None
        self.均 = []
        self.倍事 = []
        self.起未知 = {}

    def 有(self, 主, 單):

        def 對(k0):
            if k0 == 主:
                return True
            if '/' in 單:
                return k0 == '*' or 主 == '*'
            return 主.startswith('片語:') and k0 == '*'
        return [(k, v) for k, v in self.格.items() if k[1] == 單 and 對(k[0])]

    def 單人化(self):
        人 = {k[0] for k in self.格 if k[0] != '*' and (not k[0].startswith('片語:'))} | {r['a'] for r in self.關係} | {r['b'] for r in self.關係}
        if self.目標 and self.目標[0] not in ('*',) and (not self.目標[0].startswith('片語:')):
            人.add(self.目標[0])
        if len(人) != 1:
            return
        p = next(iter(人))
        for k in list(self.格):
            if k[0] == '*' and '/' not in k[1]:
                self.格[p, k[1], k[2]] = self.格.pop(k)
                for d in self.數:
                    if d.get('格') == k:
                        d['格'] = (p, k[1], k[2])
                self.面 = [tuple(((p, k[1], k[2]) if x == k else x for x in 面)) for 面 in self.面]
                for c in self.格.values():
                    if c.get('倍') and c['倍'][1] == k:
                        c['倍'] = (c['倍'][0], (p, k[1], k[2]))
        if self.目標 and self.目標[0] == '*':
            self.目標 = (p, self.目標[1])

def _同主(a, b):
    return a == b or a == '*' or b == '*'

def _切句(q):
    return [s.strip() for s in 題文正規.切句(q, '舊') if s and s.strip()]
_物大寫 = set()

def _名們(句):
    out = []
    for m in re.finditer('\\b([A-Z][a-z]+)\\b', 句):
        w = m.group(1)
        if w not in _非名 and w not in _物大寫:
            out.append((m.start(), w))
    return out

def _四開(名):
    return os.environ.get(名, '1') not in ('0', 'false', 'False')

def _容錯(q):
    if not _四開('思考迴圈_容錯'):
        return q
    q = re.sub('(?<![\\w.])(' + _N + ') and a half\\b', lambda m: _數字串(_值(m.group(1)) + F(1, 2)), q, flags=re.I)
    if _四開('思考迴圈_所求'):
        q = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr)\\.\\s+', '\\1 ', q)
    return re.sub('(\\d)\\s*/\\s*(mph|kph|km/h)\\b', '\\1 \\2', q, flags=re.I)

def _十正規(q):
    if not _四開('思考迴圈_十正規'):
        return q
    q = re.sub('(?:^|(?<=[.!?] ))(O)f (those|these|the|her|his|their) ([a-z]+(?: [a-z]+)?), (' + _N + '(?: percent|%)|half|(?:a|one|two|three) (?:third|quarter|fourth|fifth)s?|\\d+/\\d+) ', lambda m: f'{m.group(4)[0].upper() + m.group(4)[1:]} of {m.group(2)} {m.group(3)} ', q)
    m = re.search('(?P<h>(?:How many dollars|How much(?: money)?|What amount(?: in dollars)?) (?:does|would|will|did) it cost(?: (?P<p>[A-Z][a-z]+|him|her|them))?) to (?:buy|purchase|get) (?P<n>' + _N + ') (?P<x>[a-z]+(?: [a-z]+)?)\\s*\\?\\s*$', q)
    if m:
        誰 = m['p'] if m['p'] and m['p'][0].isupper() else None
        q = q[:m.start()] + (f"{誰} buys {m['n']} {m['x']}. " if 誰 else f"{m['n'][0].upper() + m['n'][1:]} {m['x']} are bought. ") + m['h'] + '?'
    q = re.sub('\\b(did|does|do|will|would) one ([a-z]+) cost\\b', '\\1 each \\2 cost', q)
    q = re.sub('\\b(price|cost) of (?:one|a single) ([a-z]+)\\b', '\\1 of each \\2', q)
    q = re.sub('\\bWhat (?:is|was) the (?:price|cost) of each ([a-z]+)(?: in dollars)?\\s*\\?\\s*$', 'How many dollars does each \\1 cost?', q)
    q = re.sub('(?:^|(?<=[.!?] ))(?:They|We|The [a-z]+) (?:form|formed|are split into|are divided into|are grouped into|split into) (team|group)s of (' + _N + ') ([a-z]+)\\.', lambda m: f'Each {m[1]} has {m[2]} {m[3]}.', q)
    q = re.sub('\\b(' + _N + ') ([a-z]+) (?:who are |that are )?(?:split|divided|grouped) into (team|group)s of (' + _N + ')(?: \\2)?\\.', lambda m: f'{m[1]} {m[2]}. Each {m[3]} has {m[4]} {m[2]}.', q)
    return q

def _問中重述(b, 句0):
    略 = set()
    if not _四開('思考迴圈_容錯'):
        return 略
    for m in re.finditer('\\b(?:in|during|for|over) (?:those|these|the|that|all) (?P<n>' + _N + ') (?P<u>[a-z]+)', 句0, re.I):
        u = _單(m['u'])
        值們 = [c['值'] for k, c in b.格.items() if k[1] == u and c['來源'] == '題' and (not c.get('合計'))]
        if len(值們) >= 2 and sum(值們) == _值(m['n']):
            略.add(m.start('n'))
    return 略

def _比較主(句0, 名, pos):
    前 = [(p, w) for p, w in 名 if p < pos]
    if _四開('思考迴圈_兩比較'):
        關 = [w for p, w in 前 if re.match(',?\\s+who\\b', 句0[p + len(w):])]
        if 關 and (not re.search('\\b(?:than|as)\\b', 句0[句0.find(關[-1] + ' who') if 關[-1] + ' who' in 句0 else 句0.find(關[-1] + ', who'):pos])):
            return 關[-1]
        前 = [(p, w) for p, w in 前 if not re.search('\\b(?:than|as)\\s+$', 句0[:p])] or 前
    return 前[-1][1] if 前 else None

def 讀格(q):
    q = 百分.正規(_十正規(_容錯(q)))
    q, 打說 = 時點.打換(q)
    q, 組說 = 時點.組數(q)
    q, 區說 = 時點.年齡區間(q)
    import 思考迴圈_流水 as 流
    q, 混說 = 流.混單位正規(q)
    b = 帳()
    b.前說 = 打說 + 組說 + 區說 + 混說
    if 時點.讀鐘差(q, b):
        return b
    if 時點.年齡題(q) and 時點.讀年齡(q, b):
        return b
    _物大寫.clear()
    _物大寫.update(re.findall('\\b\\d(?:[,.]?\\d)*\\s+([A-Z][a-z]+)\\b', q))
    b.全文 = q
    b.人 = {w for _, w in _名們(q)}
    mc = re.search('\\b(?:' + '|'.join(sorted(_數詞, key=len, reverse=True)) + '|a|one)[ -](?:hundred|thousand|million)\\b', q, re.I)
    if mc:
        try:
            from 句子成分 import 複合數詞正規
            q2, 修們 = 複合數詞正規(q)
        except Exception:
            q2, 修們 = (q, [])
        if 修們:
            q = b.全文 = q2
            b.前說 = list(b.前說 or []) + [f'{原} is {新}.' for 原, 新 in 修們]
            mc = re.search('\\b(?:' + '|'.join(sorted(_數詞, key=len, reverse=True)) + '|a|one)[ -](?:hundred|thousand|million)\\b', q, re.I)
    if mc:
        b.未讀.append((0, mc.group(0)))
    m = re.search('\\b(?:each|every|a|one|the) [a-z]+ (?:is|measures|has an area of) (\\d+(?:\\.\\d+)?) square ([a-z]+)', q, re.I)
    if m and re.search('\\bby\\b', q):
        b.爭議 = f'{m.group(0)}：可讀成 {m.group(1)} 平方{m.group(2)}，也可讀成 {m.group(1)} {m.group(2)} 見方（兩種讀法）'
    句們 = []
    切 = _切句(q)
    if 切 and (not 切[-1].rstrip().endswith('?')) and _四開('思考迴圈_所求') and G.命令問句(切[-1]):
        切[-1] = 切[-1].rstrip(' .!') + '?'
    for s in 切:
        m = re.match('(?P<c>.+?),\\s*(?P<q>(?:how|what|which|who|when|at what|in how|calculate|find|determine|compute|work out|figure out)\\b.*\\?)\\s*$', s, re.I) if s.rstrip().endswith('?') else None
        mh = re.match('\\s*(?P<q>(?:how|what)\\b[^?]*?)\\s*,?\\s+if\\s+(?P<c>[^?]*\\d[^?]*)\\?\\s*$', s, re.I) if s.rstrip().endswith('?') and _四開('思考迴圈_問後條件') else None
        if mh:
            條們 = [x.strip() for x in re.split(',?\\s+and\\s+(?=[A-Z][a-z]+\\s)|,\\s*(?=[A-Z][a-z]+\\s)', mh['c']) if x.strip()]
            句們 += [x[0].upper() + x[1:].rstrip(' ,') + '.' for x in 條們] + [mh['q'][0].upper() + mh['q'][1:].rstrip(' ,') + '?']
        elif m:
            句們 += [re.sub('^(?:If|When|Since|Given that|Assuming)\\s+', '', m['c']) + '.', m['q'][0].upper() + m['q'][1:]]
        elif os.environ.get('讀英文十五假設相等', '1') != '0' and (not s.rstrip().endswith('?')) and (re.match('\\s*(?:If|Suppose|Supposing)\\b[^.?!]*\\b(?:will|would|could)\\b', s) or re.search('\\b(?:would|will)\\b[^.?!]*\\bif\\b', s)):
            b.未讀.append((0, s.strip()))
        elif not s.rstrip().endswith('?') and re.search(';\\s+[A-Z]', s):
            句們 += [x.strip().rstrip('.') + '.' for x in re.split(';\\s+(?=[A-Z])', s) if x.strip()]
        else:
            句們.append(s)
    前主 = '*'
    前物 = None
    見人 = set()
    親們 = set()
    if _四開('思考迴圈_親屬') and 句們 and 句們[-1].rstrip().endswith('?'):
        親們 = {x.lower() for x in re.findall('\\b(?:his|her|their) (' + _親屬 + ')\\b', 句們[-1], re.I)}
    for i, 句 in enumerate(句們):
        問 = 句.rstrip().endswith('?')
        句0 = re.sub('\\$\\s+(?=\\d)', '$', 句)
        句0 = re.sub('(\\$\\d[\\d,]*(?:\\.\\d+)?)\\s+dollars?\\b', '\\1', 句0)
        名 = _名們(句0)
        主 = 名[0][1] if 名 and len({w for _, w in 名}) == 1 else '*' if 名 else None
        if 主 == '*' and (not 問) and _四開('思考迴圈_句首主詞'):
            首 = re.match('\\s*(?:(?:Then|Later|Next|Finally|After that|First|Today|Yesterday),?\\s+)?([A-Z][a-z]+)\\b', 句0)
            if 首 and 首.group(1) == 名[0][1] and all((re.search('\\b(?:to|from|for|with|gives?|gave|hands?|handed|pass(?:es)?|passed|sends?|sent|lends?|lent|shares? with|shared with)\\s+(?:(?:his|her|their) (?:friend|brother|sister|cousin|neighbor|classmate) )?$', 句0[:起], re.I) for 起, w in 名[1:] if w != 名[0][1])):
                主 = 名[0][1]
        if 主 is None:
            if _四開('思考迴圈_兩比較') and len(見人) >= 2 and re.search('\\b(?:they|their|them)\\b', 句0, re.I) and (not re.search('\\b(?:he|she|his|her|him|i|we)\\b', 句0, re.I)):
                主 = '*'
            elif re.search('\\b(he|she|his|her|they|their|i|we)\\b', 句0, re.I):
                主 = 前主
            else:
                主 = '*'
        if 親們 and (not 名):
            mq = re.match('\\s*(?:His|Her|Their) (' + _親屬 + ')\\b', 句0)
            if mq and mq.group(1).lower() in 親們:
                主 = 親名(mq.group(1))
        見人.update((w for _, w in 名))
        if 問:
            if _四開('思考迴圈_群'):
                mg = re.search('\\b(?:the (?P<n>' + _N + ')(?: of them| (?:boys|girls|men|women|friends|kids|children|people|siblings|brothers|sisters|students|players))|both (?:of them|boys|girls|men|women|friends|kids|children|siblings|brothers|sisters))\\b', 句0)
                if mg and len(見人) >= 2 and (not mg['n'] or _值(mg['n']) == len(見人)):
                    句0 = 句0[:mg.start()] + 'they' + 句0[mg.end():]
                    名 = _名們(句0)
            _讀問(b, 句0, 主, 名, 前主)
            略 = _問中重述(b, 句0)
            if b.衍生 and (b.衍生.get('b') == '平均' or b.衍生.get('種') == '均') and b.衍生.get('群數'):
                略 |= {m.start(1) for m in re.finditer('\\b(' + _N + ') of them\\b', 句0, re.I)}
            for m in _數樣.finditer(句0):
                if m.group(0).lower() == 'percent' and 百分.開():
                    continue
                if m.start() not in 略:
                    b.未讀.append((i, m.group(0)))
            continue
        事 = i
        b.句文[i] = 句0
        已用 = set()
        if _四開('思考迴圈_起量未知'):
            import 規則語言 as _規語
            for m in re.finditer('\\b([A-Z][a-z]+) (?:' + _規語.編譯('量·持有動詞') + ') (?:' + _規語.編譯('比較·差') + ')\\b([^,;.?!]*)', 句0):
                if m.group(1) not in _非名 and (not re.search('\\d', m.group(2))):
                    b.起未知[m.group(1)] = m.group(0)
        mx = re.search("\\b(?:not|unavailable|except|excluding|broken|closed|missing|cancel+ed|none)\\b|n't\\b", 句0, re.I)
        if mx and b.否定 is None:
            b.否定 = f'{mx.group(0)}（{句0[:60]}）'
            b.否定句 = i

        def 記(主_, 單_, v, 起, 止, 合=False):
            k = (主_, 單_, 事)
            if k in b.格:
                k = (主_, 單_, f'{事}.{len(b.格)}')
            左 = max(句0.rfind(',', 0, 起), 句0.rfind(' and ', 0, 起), 0)
            右們 = [x for x in (句0.find(',', 止), 句0.find(' and ', 止), 句0.find('.', 止)) if x >= 0]
            b.格[k] = {'值': F(v), '來源': '題', '句': i, '合計': 合, '片': 句0[左:min(右們) if 右們 else len(句0)].lower(), '位': 起, '後': 句0[止:止 + 14].lower()}
            if '/' not in 單_ and 單_ != '分':
                b.格[k]['向'] = G.向(句0, 起, 主_, 錢=單_ == 'dollar')
                if 主_ == '*' and _四開('思考迴圈_移轉'):
                    mt = re.match('\\s*(?:(?:Then|Later|Next|Finally|After that),? )?(?:a|an|another|the other|one|a second|a third|the next) (?:[a-z]+ ){1,2}?(?:picks? up|picked up|takes?|took|collects?|collected|carries|carried|loads?|loaded|removes?|removed|gets?|got|boards?|boarded)\\b', 句0[:起], re.I)
                    池 = [c for kk, c in b.格.items() if kk[1] == 單_ and kk[0] == '*' and (c.get('向') == '起') and re.match('\\s*(?:There (?:are|were|is|was)|At first,? there)', b.句文.get(c['句'], '') or '', re.I)]
                    if mt and 池:
                        b.格[k]['向'] = '出'
                        b.格[k]['移轉'] = True
                    elif mt:
                        b.格[k]['向'] = None
            if '/' in 單_ and re.search('\\b(?:extra|additional|plus|also)\\b', 句0, re.I):
                b.格[k]['加價'] = True
            b.數.append({'句': i, '字': 句0[起:止], '格': k})
            已用.update(range(起, 止))
        for m in re.finditer('(?<![\\w.$])(?P<a>' + _N + ')(?: (?P<u1>[a-z]+))? (?:long )?by (?P<b>' + _N + ') (?P<u>[a-z]+)\\b', 句0, re.I):
            u = _單(m['u'])
            if _維(u) not in _長度維 or (m['u1'] and _單(m['u1']) != u) or m.start('a') in 已用:
                continue
            記(主, u, _值(m['a']), m.start('a'), m.end('u1') if m['u1'] else m.end('a'))
            k1 = b.數[-1]['格']
            記(主, u, _值(m['b']), m.start('b'), m.end('u'))
            b.面.append((k1, b.數[-1]['格'], u))
        for m in re.finditer('(?P<n>\\$?' + _N + ')(?P<u>(?: [a-z\\-]+){0,2}?) (?P<d>more|less|fewer)(?P<u2>(?: [a-z\\-]+){0,2}?) than (?P<k>twice|double|triple|thrice|half|(?P<kn>' + _N + ") times)(?P<mid>(?: [a-z\\-]+){0,4}?) (?P<b>[A-Z][a-z]+)(?:'s?(?P<u4> [a-z\\-]+)?)?", 句0):
            內 = [w for w in (m['mid'] or '').split() if w not in ('as', 'many', 'much', 'the', 'number', 'amount', 'of') and (not _副(w))]
            us = [[w for w in x.split() if not _副(w)][-1] for x in (m['u4'], m['u'], m['u2']) if x and [w for w in x.split() if not _副(w)]] + 內
            if len(內) > 1 or len({_單(x) for x in us}) > 1 or m['b'] in _非名 or (m.start('n') in 已用):
                continue
            a = _前名(名, m.start()) or 主
            if a == m['b']:
                continue
            單_ = 'dollar' if m['n'].startswith('$') else _單(us[0]) if us else None
            k = _倍詞.get(m['k'].lower()) if not m['kn'] else _值(m['kn'])
            n = _值(m['n'].lstrip('$'))
            b.關係.append({'種': '倍差', 'a': a, 'b': m['b'], '單': 單_, '維': None, 'k': k, 'c': n if m['d'] == 'more' else -n, '句': i})
            b.數.append({'句': i, '字': m['n'], '關': len(b.關係) - 1})
            b.數.append({'句': i, '字': m['k'], '關': len(b.關係) - 1, '詞': True})
            已用.update(range(m.start('n'), m.end('n')))
            已用.update(range(m.start('k'), m.end('k')))
        for m in re.finditer('[Ii]t takes (?P<p>[A-Z][a-z]+) (?P<n>' + _N + ') (?P<u>hours?|minutes?|days?|seconds?|weeks?)(?: to (?P<v>[a-z]+) (?:the|a|his|her|their) (?P<o>[a-z]+))?', 句0):
            p = m['p']
            記(p, _單(m['u']), _值(m['n']), m.start('n'), m.end('u'))
            o = m['o'] or 前物
            if o:
                b.物名[p, 事] = o
                _共(b, o, p, 事)
                前物 = o
            if m['v']:
                b.動[p] = m['v']
            前主 = p
        for m in re.finditer('(?P<p>[A-Z][a-z]+) (?P<v>[a-z]+)s? (?:the|a|his|her) (?P<o>[a-z]+) in (?P<n>' + _N + ') (?P<u>hours?|minutes?|days?)', 句0):
            if m.start('n') in 已用:
                continue
            p = m['p']
            記(p, _單(m['u']), _值(m['n']), m.start('n'), m.end('u'))
            b.物名[p, 事] = m['o']
            _共(b, m['o'], p, 事)
            b.動[p] = m['v']
            前物 = m['o']
        for m in re.finditer('(?P<k>twice|double|triple|half|(?P<n>' + _N + ') times) as (?P<w>fast|far|long|many|much)(?P<u>(?: [a-z\\-]+){0,2}?)? as (?P<b>[A-Z][a-z]+|him|her|them)', 句0):
            if m.start() in 已用:
                continue
            if re.match("\\s*(?:,\\s*)?(?:and|plus|,)\\s+[A-Z][a-z]+(?:'s)?\\s*(?:combined|together|put together)?", 句0[m.end():]):
                continue
            a = _比較主(句0, 名, m.start()) or 主
            bb = m['b'] if m['b'][0].isupper() else 前主
            k = _倍詞.get(m['k'].lower()) if not m['n'] else _值(m['n'])
            單_ = _單(m['u'].split()[-1]) if m['u'] and m['u'].strip() else None
            種 = '速' if m['w'] == 'fast' else None
            b.關係.append({'種': '倍', 'a': a, 'b': bb, '單': 單_, '維': 種, 'k': k, 'c': F(0), '句': i})
            if m['n']:
                b.數.append({'句': i, '字': m['n'], '關': len(b.關係) - 1})
                已用.update(range(m.start('n'), m.end('n')))
            else:
                b.數.append({'句': i, '字': m['k'], '關': len(b.關係) - 1, '詞': True})
                已用.update(range(m.start('k'), m.end('k')))
        for m in re.finditer('(?P<n>\\$?' + _N + ')(?P<u>(?: [a-z\\-]+){0,2}?) (?P<d>more|fewer|less)(?P<u2>(?: [a-z\\-]+){0,2}?) than ' + ('(?:(?:did|does|do|has|had|have|was|is|were) )?' if _四開('思考迴圈_平均') else '') + '(?P<b>[A-Z][a-z]+|him|her|them)', 句0):
            a = _比較主(句0, 名, m.start()) or 主
            bb = m['b'] if m['b'][0].isupper() else 前主
            n = _值(m['n'].lstrip('$'))
            u = [w for w in (m['u'] or m['u2'] or '').split() if not _副(w)]
            單_ = 'dollar' if m['n'].startswith('$') else _單(u[-1]) if u else None
            c = n if m['d'] == 'more' else -n
            b.關係.append({'種': '差', 'a': a, 'b': bb, '單': 單_, '維': None, 'k': F(1), 'c': c, '句': i})
            b.數.append({'句': i, '字': m['n'], '關': len(b.關係) - 1})
            已用.update(range(m.start('n'), m.end('n')))
        if _四開('思考迴圈_兩比較'):
            for rel in b.關係:
                if rel['句'] == i and rel['單'] is None and (rel['維'] is None):
                    兄 = {r2['單'] for r2 in b.關係 if r2['句'] == i and r2['a'] == rel['a'] and r2['單']}
                    if len(兄) == 1:
                        rel['單'] = 兄.pop()
            mo = re.match('\\s*One (?P<u2>[a-z]+)(?: of [a-z]+)? (?:used|uses|needs|needed|holds|held|contains|contained|takes|took|requires|required|has|had|calls for|called for) (?P<n>' + _N + ') (?P<u1>[a-z]+)\\b', 句0)
            if mo and mo.start('n') not in 已用 and (_維(_單(mo['u2'])) is None) and (mo['u2'] not in ('day', 'time', 'week', 'month', 'year')):
                記(主, f"{_單(mo['u1'])}/{_單(mo['u2'])}", _值(mo['n']), mo.start('n'), mo.end('u1'))
                已用.update(range(句0.index('One'), 句0.index('One') + 3))
        附位 = set()
        if _四開('思考迴圈_附帶'):
            for m in re.finditer('(?<![\\w.$])(?P<n>' + _N + ')(?: of (?:these|them|those|the [a-z]+) (?:were|are))?(?P<x>(?: [a-z\\-]+){1,2}?),? (?P<f>half|(?:a|one|two|three) (?:third|quarter|fourth|fifth)s?|\\d+%|\\d+/\\d+) of (?:which|them|these|those) (?:also )?(?:had|have|has|came with|come with|included|include|includes|contained|contain|contains|were sold with|got) (?:a |an |one |free |some )*(?P<y>[a-z\\-]+)', 句0, re.I):
                if m.start('n') in 已用:
                    continue
                fs = m['f'].lower()
                if fs == 'half':
                    f = F(1, 2)
                elif fs.endswith('%'):
                    f = F(fs[:-1]) / 100
                elif '/' in fs:
                    f = F(fs)
                else:
                    a, d = fs.split(' ', 1)
                    f = F(_數詞.get(a, 1), {'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5}[d.rstrip('s')])
                xs = [w for w in m['x'].split() if w.lower() not in _停]
                n = _值(m['n'])
                if not xs or (f * n).denominator != 1 or (not 0 < f < 1):
                    continue
                X, Y = (_單(xs[-1]), _單(m['y']))
                if X == Y:
                    continue
                記(主, X, n, m.start('n'), m.end('x'))
                xk = b.數[-1]['格']
                記(主, Y, f * n, m.start('f'), m.end('f'))
                yk = b.數[-1]['格']
                b.格[yk].update(倍=(f, xk), 加=F(0), 附帶=f"{m['f'][0].upper() + m['f'][1:]} of the {_量說(n, X)} came with a {Y}, so there are {_數字串(f)} × {_數字串(n)} = {_量說(f * n, Y)}.")
                已用.update(range(m.start('n'), m.end('y')))
                附位.add(m.start('f'))
        均群 = None
        if _四開('思考迴圈_平均') and re.search('\\baverag', 句0, re.I):
            mg = re.search('\\b(?:the|all|all of the|these|those|all of) (?P<n>' + _N + ')(?: of them| [a-z]+)? (?:averaged?|averages|have an average|had an average)\\b', 句0, re.I)
            if mg:
                均群 = _值(mg['n'])
                已用.update(range(mg.start('n'), mg.end('n')))
            ma = re.search('\\baverage (?:number|amount) of (?P<u>[a-z]+)\\b[^.,;]*?\\b(?:is|was|were|are|will be) (?P<n>\\$?' + _N + ')(?! *[a-z])', 句0, re.I)
            if ma and ma.start('n') not in 已用:
                b.均.append({'主': 主, '單': 'dollar' if ma['n'].startswith('$') else _單(ma['u']), '值': _值(ma['n'].lstrip('$')), '句': i, '群': 均群, '文': 句0, '位': ma.start('n')})
                b.數.append({'句': i, '字': ma['n'], '均': len(b.均) - 1})
                已用.update(range(ma.start('n'), ma.end('n')))
        if _四開('思考迴圈_剩類'):
            mr = re.search('\\b(?:the remaining|the rest of the|the rest|all the other|the other)(?: (?P<u>[a-z]+))? (?:were|are|was|is) (?:all )?(?P<y>[a-z]+)\\b', 句0, re.I)
            if mr and mr['y'].lower() not in ('the', 'a', 'an', 'not', 'being', 'given', 'left', 'used', 'sold', 'for', 'in', 'on') and (not mr['y'].endswith('ed')):
                mo = re.search('\\bof (?:the|these|those) ([a-z]+)\\b', 句0[:mr.start()], re.I) if not mr['u'] else None
                b.剩類 = {'句': i, '單': _單(mr['y']), '總單': _單(mr['u']) if mr['u'] else _單(mo.group(1)) if mo else None, '主': 主}
        if _四開('思考迴圈_倍事'):
            for m in re.finditer('\\b(?P<v>doubles|doubled|triples|tripled|quadruples|quadrupled)\\s+(?:the (?:number|amount) of\\s+|(?:his|her|their|its|my|our)\\s+)(?:(?:his|her|their|the)\\s+)?(?P<x>[a-z]+)\\b', 句0, re.I):
                k = {'doub': 2, 'trip': 3, 'quad': 4}[m['v'].lower()[:4]]
                x = m['x'].lower()
                b.倍事.append({'句': i, '位': m.start(), 'k': F(k), '單': 'dollar' if x in ('money', 'cash', 'savings') else _單(x), '主': 主, '字': m['v']})
        if _四開('思考迴圈_群'):
            for m in re.finditer('\\b(?P<s>him|her|himself|herself|themselves|them|me|myself|us|ourselves|[A-Z][a-z]+) and (?:his|her|their|my|our) (?P<n>' + _N + ')(?P<o> other)?(?: (?:best|close|younger|older|little|big|good|school|new))? (?P<g>friends|siblings|brothers|sisters|cousins|classmates|kids|children|sons|daughters|roommates|teammates|coworkers|colleagues|neighbors)\\b', 句0):
                if m.start('n') in 已用 or (m['s'][0].isupper() and (m['s'] in _非名 or m['s'] in _物大寫)):
                    continue
                n = _值(m['n'])
                記(主, 'person', n + 1, m.start('n'), m.end('g'))
                b.格[b.數[-1]['格']]['群'] = True
                誰 = 主 if m['s'][0].islower() and 主 not in ('*', None) else m['s'][0].upper() + m['s'][1:]
                b.前說 = list(b.前說 or []) + [f"{誰} and {_數字串(n)} {m['g']} make {_數字串(n)} + 1 = {_數字串(n + 1)} people."]
            m = re.search('\\b(?:with|among|between) (?:their|our) (?P<n>' + _N + ') other (?P<g>friends|people|classmates|kids|children|cousins)\\b', 句0)
            人數 = len(見人)
            if m and m.start('n') not in 已用 and (人數 >= 2) and re.search('\\b(?:share|shared|sharing|split|divide|divided)\\b', 句0, re.I):
                n = _值(m['n'])
                記(主, 'person', n + 人數, m.start('n'), m.end('g'))
                b.格[b.數[-1]['格']]['群'] = True
                b.前說 = list(b.前說 or []) + [f"The {_數字串(人數)} of them and their {_數字串(n)} other {m['g']} make {_數字串(人數)} + {_數字串(n)} = {_數字串(n + 人數)} people."]
        倍待 = _倍指找(句0, 已用, 名) if _四開('思考迴圈_倍指') else []
        倍待 += 百分.找(b, 句0, i, 已用, 名, 主)
        百關位 = {句0.find(d['字']) for d in b.數 if d.get('句') == i and '關' in d and d['字'].endswith('%')}
        G.記時(b, i, 句0)
        n0 = len(b.數)
        G.讀分數(b, 句0, i, 主, 已用, 記)
        分位 = {b.格[d['格']]['位'] for d in b.數[n0:]}
        各筆 = _各筆主(句0, 名, 已用) if _四開('思考迴圈_各筆') and 主 == '*' else {}
        for m in re.finditer('(?<![\\w.\\-])(?P<n>\\$?' + _N + ')\\b(?!-)', 句0, re.I):
            if m.start() in 已用 or m.start('n') in 已用:
                continue
            try:
                v = _值(m['n'].lstrip('$'))
            except Exception:
                continue
            後 = 句0[m.end():]
            字們 = re.findall('[A-Za-z][A-Za-z\\-/]*|\\d[\\d,]*(?:\\.\\d+)?|[^\\sA-Za-z\\d]', 後)
            取, j = ([], 0)
            if m['n'].startswith('$'):
                單1 = 'dollar'
                if 字們[:1] and 字們[0].lower() in ('dollar', 'dollars'):
                    j = 1
            else:
                人名 = {w for _, w in 名}
                while j < len(字們) and len(取) < 3 and re.fullmatch('[A-Za-z][A-Za-z\\-/]*', 字們[j]) and (字們[j].lower() not in _停) and (not (取 and (字們[j] in 人名 or 字們[j].lower() in _不規則動 or re.search('[a-z]{2}(?:ing|ed)$', 字們[j])))) and (not _副(字們[j])):
                    取.append(字們[j])
                    j += 1
                if 取 and 取[0].lower() in ('mph', 'km/h', 'kph'):
                    單1, 取 = (_單位正名[取[0].lower()], 取[:1])
                    j = 1
                elif len(取) >= 2 and 取[-2].lower() in ('square', 'cubic'):
                    單1 = _單(' '.join(取[-2:]))
                elif 取:
                    單1 = _單(取[-1])
                    if 單1 in ('piece', 'kind', 'type', 'bunch', 'pair', 'bag', 'box') and 字們[j:j + 1] == ['of']:
                        k2 = j + 1 + (1 if 字們[j + 1:j + 2] == ['the'] else 0)
                        xs = []
                        while k2 < len(字們) and len(xs) < 2 and 字們[k2].isalpha() and (字們[k2].lower() not in _停):
                            xs.append(字們[k2])
                            k2 += 1
                        if xs and 單1 in ('piece', 'kind', 'type', 'bunch', 'pair'):
                            單1, j = (_單(xs[-1]), k2)
                    elif 字們[j:j + 1] == ['of'] and j + 1 < len(字們) and 字們[j + 1].isalpha() and (字們[j + 1].lower() not in _停):
                        k2 = j + 1
                        while k2 < len(字們) and k2 < j + 3 and 字們[k2].isalpha() and (字們[k2].lower() not in _停):
                            k2 += 1
                        j = k2
                else:
                    單1 = None
            u2, 夾數 = (None, None)
            rest = 字們[j:j + 8]
            low = [w.lower() for w in rest]
            k3 = 0
            if low[:1] and low[0] in ('off', 'on', 'in', 'for', 'to', 'from', 'into'):
                k3 = 1
                if _四開('思考迴圈_合流') and low[0] == 'to' and (len(low) > 3) and (low[1] not in _停) and (low[2] in ('each', 'every', 'per')):
                    k3 = 2
            if len(low) > k3 + 1 and low[k3] in ('per', 'a', 'an', 'each', 'every'):
                if low[k3] in ('a', 'an') and (not (_維(_單(rest[k3 + 1])) in _時長維 or k3 == 0)):
                    pass
                else:
                    k4 = k3 + 1
                    if low[k4:k4 + 2] == ['of', 'the'] and len(rest) > k4 + 3:
                        try:
                            夾數 = (rest[k4 + 2], _值(rest[k4 + 2]))
                        except Exception:
                            夾數 = None
                        k4 += 3
                    if k4 + 1 < len(rest) and low[k4] in ('square', 'cubic') and rest[k4 + 1].isalpha():
                        u2 = f'{low[k4]} {rest[k4 + 1]}'
                    elif k4 < len(rest) and rest[k4].isalpha() and (low[k4] not in _停):
                        u2 = rest[k4]
                        if k4 + 1 < len(rest) and rest[k4 + 1].isalpha() and (low[k4 + 1] not in _停) and (not low[k4 + 1].endswith('ed')) and (low[k4 + 1] not in ('sold', 'made', 'bought')):
                            u2 = rest[k4 + 1]
            if u2 is None and 單1 is not None and ('/' not in 單1):
                mm = re.search('\\b(?:[Ee]ach|[Ee]very) ([A-Za-z\\-]+)(?: ([a-z\\-]+)(?= (?:has|have|is|are|was|were|contains|holds|weighs|costs|needs|uses|takes|requires|comes|can|will)\\b))?', 句0[:m.start()])
                if mm and mm.group(1) not in _非名 and (mm.group(1).lower() not in _停) and (_單(mm.group(1)) != 單1):
                    u2 = mm.group(1)
                    if mm.group(2) and mm.group(2) not in _停 and (mm.group(2) not in _助) and (mm.group(2) not in _不規則動) and (not re.search('(?:ed|ing|s)$', mm.group(2))) and (_單(mm.group(2)) != 單1):
                        u2 = mm.group(2)
            if u2 is None and 單1 == 'dollar' and low[:1] and (low[0] in ('each', 'apiece')) and (len(low) < 2 or not low[1][:1].isalpha()) and _四開('思考迴圈_十正規'):
                mm2 = re.search('(?<![\\w\\-])([a-z][a-z\\-]*) (?:for|at) $', 句0[:m.start('n')])
                if mm2 and mm2.group(1) not in _停 and (mm2.group(1) not in ('them', 'it', 'one', 'all', 'sale')) and (not _副(mm2.group(1))) and (not re.search('(?:ed|ing)$', mm2.group(1))) and (_單(mm2.group(1)) != mm2.group(1).lower()) and (not re.search('(?<![\\w.])(?:' + _N + ')(?: [a-z\\-]+){0,2} $', 句0[:mm2.start()], re.I)):
                    u2 = mm2.group(1)
            if 單1 is None and (not m['n'].startswith('$')):
                單1 = G.省略單位(b, 句0, m.start('n'), 主)
            if 單1 is None and (not m['n'].startswith('$')) and (not 取) and 字們[j:j + 1] and _副(字們[j]):
                us = {k[1] for k in b.格 if '/' not in k[1] and k[1] != '分' and (_維(k[1]) is None) and (k[1] != 'dollar')} | {r['單'] for r in b.關係 if r['單'] and '/' not in r['單'] and (_維(r['單']) is None) and (r['單'] != 'dollar')}
                單1 = us.pop() if len(us) == 1 else None
            if 單1 is None:
                continue
            止 = m.end()
            if '/' in 單1:
                記(主, 單1, v, m.start('n'), 止)
                continue
            if u2:
                記(主, f'{單1}/{_單(u2)}', v, m.start('n'), 止)
                if 夾數:
                    st = 句0.find(' ' + 夾數[0] + ' ', m.end())
                    if st >= 0:
                        記(主, _單(u2), 夾數[1], st + 1, st + 1 + len(夾數[0]))
                continue
            合 = bool(re.search('\\b(a total of|in total|in all|altogether|combined)\\b', 句0, re.I))
            成員 = list(dict.fromkeys((w for _, w in 名)))
            記('*' if 合 and len(成員) >= 2 else 各筆.get(m.start('n'), 主), 單1, v, m.start('n'), 止)
            if 合:
                k = b.數[-1]['格']
                b.格[k]['合計'] = True
                if len(成員) >= 2:
                    b.格[k]['成員'] = 成員
        n1 = len(b.數)
        for w in 倍待:
            _倍指定(b, w, 句0, i, 主, 記)
        分位 |= {b.格[d['格']]['位'] for d in b.數[n1:] if d.get('格') in b.格} | 百關位 | 附位
        if _四開('思考迴圈_所求'):
            for d in b.數:
                k = d.get('格')
                if not (k in b.格 and b.格[k]['句'] == i and ('/' not in k[1])):
                    continue
                前文 = 句0[:b.格[k].get('位', 0)]
                if _四開('思考迴圈_平均') and (re.search('\\baverage[ds]?(?: of)?\\s*\\$?$', 前文, re.I) or re.search('\\baverage\\b[^.,;]*?\\b(?:is|was|were|are|will be)\\s*\\$?$', 前文, re.I)):
                    c = b.格.pop(k)
                    b.均.append({'主': k[0], '單': k[1], '值': c['值'], '句': i, '群': 均群, '文': 句0, '位': c.get('位', 0)})
                    d.pop('格')
                    d['均'] = len(b.均) - 1
                elif re.search('\\baverage(?: of)?\\s*\\$?$', 前文, re.I):
                    b.未讀.append((i, d['字']))
        時點.週次(b, i, 句0)
        for m in _數樣.finditer(句0):
            if (m.start() in 已用 or m.start() + 1 in 已用) and (not re.search('[/%]', m.group(0)) or m.start() in 分位):
                continue
            b.未讀.append((i, m.group(0)))
        if re.match('\\s*[A-Z][a-z]+ and [A-Z][a-z]+ (?:shared?|split|divided?)\\b[^.?!]*\\bequally\\b', 句0) and (not any((d.get('句') == i and (b.格.get(d.get('格')) or {}).get('群') for d in b.數))) and (not any((x.get('句') == i for x in b.均))):
            b.未讀.append((i, 句0.strip()))
        if 名:
            前主 = 名[0][1]
            v = re.search('\\b' + 名[0][1] + ' ([a-z]+)s?\\b', 句0)
            if v and 名[0][1] not in b.動 and (v.group(1) not in ('is', 'wa', 'ha', 'take', 'want', 'need')):
                b.動[名[0][1]] = v.group(1)
    G.補目標(b)
    b.單人化()
    return b
_倍字 = '(?P<k>twice|double|triple|thrice|half|(?P<kn>' + _N + ') times)'
_時指 = '(?:yesterday|before|earlier|last (?:week|month|year|time)|the (?:day|week|month|year) before|the previous (?:day|week|month|year)|(?:he|she|they|it|i|we) (?:did|does|do|had|has|have|was|were)(?: \\w+)?(?: (?:on|in|at|last|the) [a-z]+(?: [a-z]+)?)?)'

def _倍指找(句0, 已用, 名):
    out = []
    人 = {w for _, w in 名}
    樣們 = [('as', _倍字 + ' as (?P<w>many|much)(?P<u>(?: (?!as\\b|than\\b)[a-z\\-]+){0,3})(?: as (?:(?P<t>' + _時指 + ')|(?:the |his |her |their |of )?(?P<y>[a-z][a-z\\-]*(?: [a-z\\-]+)?)))?(?=[ ,.;!?]|$)'), ('that', _倍字 + ' (?:that|this)(?: (?P<w>amount|many|much|number|sum|distance|price|cost|figure|total|long|far))?(?P<u>(?: [a-z\\-]+){0,2}?)(?=[ ,.;!?]|$)'), ('what', _倍字 + ' what (?:he|she|they|it|i|we) (?:\\w+)'), ('the', _倍字 + ' the (?P<w>number|amount|price|cost|weight|length|distance|height|size) of (?:the |his |her |their )?(?P<y>[a-z][a-z\\-]*(?: [a-z\\-]+)?)'), ('差', '(?P<k>\\$' + _N + '|a dollar|one dollar)(?P<kn>) (?P<d>more|less|cheaper) than (?:the|a|an|his|her|their) (?P<y>[a-z][a-z\\-]*(?: [a-z\\-]+)?)')]
    for 種, 樣 in 樣們:
        for m in re.finditer(樣, 句0, re.I):
            if any((p in 已用 for p in range(m.start('k'), m.end('k')))):
                continue
            if 種 == '差':
                n = F(1) if 'dollar' in m['k'].lower() else _值(m['k'].lstrip('$'))
                已用.update(range(m.start('k'), m.end('k')))
                out.append({'種': 種, 'k': F(1), 'c': n if m['d'].lower() == 'more' else -n, '起': m.start('k'), '止': m.end('k'), '字': m['k'], 'u': [], 'y': m['y'].split(), 't': False, 'w': 'price'})
                continue
            y = m.groupdict().get('y') or ''
            if y and y.split()[0].lower() in ('he', 'she', 'they', 'it', 'i', 'we', 'you'):
                y = ''
            if y and (y.split()[0] in 人 or y.split()[0][:1].isupper() or y.split()[0] in ('him', 'her', 'them', 'me', 'us')):
                continue
            k = _倍詞.get(m['k'].lower()) if not m['kn'] else _值(m['kn'])
            if not k:
                continue
            已用.update(range(m.start('k'), m.end('k')))
            out.append({'種': 種, 'k': k, '起': m.start('k'), '止': m.end('k'), '字': m['k'], 'u': (m.groupdict().get('u') or '').split(), 'y': y.split(), 't': bool(m.groupdict().get('t')), 'w': (m.groupdict().get('w') or '').lower(), '尾': re.split('[,.;!?]| and ', 句0[m.end():])[0].lower()})
    return out

def _倍指定(b, w, 句0, i, 主, 記):
    前格 = [(k, c) for k, c in b.格.items() if c['來源'] == '題' and '/' not in k[1] and (k[1] != '分') and (c['句'] < i or (c['句'] == i and c.get('位', 0) < w['起']))]
    if w.get('錨位') is not None:
        前格 = [(k, c) for k, c in b.格.items() if c['來源'] == '題' and '/' not in k[1] and (k[1] != '分') and (c['句'] == i) and (c.get('位') == w['錨位'])]
        if len(前格) != 1:
            b.未讀.append((i, w['字']))
            return
        ak, ac = 前格[0]
        v = ac['值'] / w['k'] if w.get('反') else w['k'] * ac['值']
        if _維(ak[1]) is None and ak[1] != 'dollar' and (F(v).denominator != 1):
            b.未讀.append((i, w['字']))
            return
        記(主, ak[1], v, w['起'], w['止'])
        _百標(b, b.數[-1]['格'], w, ak)
        return

    def 名單(ws):
        取 = []
        for x in ws:
            if x.lower() in _停 or x.lower() in _助 or x.lower() in _不規則動 or re.search('[a-z]{2}(?:ed|ing)$', x.lower()) or x[:1].isupper():
                break
            取.append(x)
        return _單(取[-1]) if 取 else None
    U = 名單(w['u'])
    錨 = []
    if w['種'] in ('as', 'the', '差') and w['y']:
        Y = 名單(w['y'])
        if w['w'] in ('price', 'cost'):
            for yw in reversed([x for x in w['y'] if x.lower() not in _停]):
                錨 = [(k, c) for k, c in 前格 if k[1] == 'dollar' and re.search('\\b' + re.escape(yw[:max(3, len(yw) - 1)].lower()), c.get('片', ''))]
                if 錨:
                    break
            U = 'dollar'
        else:
            錨 = [(k, c) for k, c in 前格 if k[1] == Y]
            if w['種'] == 'the':
                U = U or Y
            if _四開('思考迴圈_倍基') and w['種'] in ('the', 'as'):
                if not 錨 and Y and (_維(Y) is None):
                    頭 = [x for x in w['y'] if x.lower() not in _停 and (not x[:1].isupper())][:1]
                    if 頭 and 頭[0].lower() in ('number', 'amount', 'total', 'sum', 'quantity', 'price', 'cost'):
                        頭 = []
                    if 頭 and w['種'] == 'as' and (U is not None):
                        頭 = []
                    if 頭:
                        錨 = [(k, c) for k, c in 前格 if re.search('\\b' + re.escape(頭[0][:max(3, len(頭[0]) - 1)].lower()), c.get('片', '')) and (not re.search('\\b' + re.escape(頭[0][:max(3, len(頭[0]) - 1)].lower()), c.get('後', '')[:3]))]
                        if len(錨) == 1 and w['種'] == 'the':
                            U = 錨[0][0][1]
                if len(錨) > 1 and w.get('尾'):
                    修 = [x for x in re.findall('[a-z]{3,}', w['尾']) if x not in _停 and x not in _助 and (x not in _不規則動) and (not re.search('(?:ed|ing)$', x))]
                    if 修:
                        錨2 = [(k, c) for k, c in 錨 if all((re.search('\\b' + re.escape(x), c.get('片', '')) for x in 修))]
                        if len(錨2) == 1:
                            錨 = 錨2
    else:
        cand = [(k, c) for k, c in 前格 if U is None or k[1] == U]
        if w['w'] in ('price', 'cost'):
            cand = [(k, c) for k, c in cand if k[1] == 'dollar']
        if cand:
            錨 = [max(cand, key=lambda kc: (kc[1]['句'], kc[1].get('位', 0)))]
    if len(錨) != 1:
        b.未讀.append((i, w['字']))
        return
    ak, ac = 錨[0]
    if U and U != ak[1] and (w.get('種') == 'as') and w.get('y') and (w['y'][0].lower() in ('first', 'second', 'third', 'fourth', 'other', 'last', 'smaller', 'larger', 'bigger', 'older', 'newer')):
        b.未讀.append((i, w['字']))
        return
    U = U or ak[1]
    if _維(U) != _維(ak[1]) or (_維(U) is not None and U != ak[1]):
        b.未讀.append((i, w['字']))
        return
    c = w.get('c', F(0))
    if w['k'] * ac['值'] + c < 0:
        b.未讀.append((i, w['字']))
        return
    if '百' in w and _維(U) is None and (U != 'dollar') and (F(w['k'] * ac['值']).denominator != 1):
        b.未讀.append((i, w['字']))
        return
    記(主, U, w['k'] * ac['值'] + c, w['起'], w['止'])
    nk = b.數[-1]['格']
    b.格[nk]['倍'] = (w['k'], ak)
    b.格[nk]['加'] = c
    if b.格[nk].get('向') is None and ac.get('向') and (b.格[nk]['句'] == ac['句']):
        b.格[nk]['向'] = ac['向']
    if '百' in w:
        _百標(b, nk, w, ak)

def _百標(b, nk, w, ak):
    c = b.格[nk]
    c.update(倍=(w['k'] if not w.get('反') else 1 / w['k'], ak), 加=F(0), 百=w['百'], 百種=w.get('說種', ''), 百上=w.get('上'))
    c['向'] = b.格[ak].get('向') if b.格[ak]['句'] == c['句'] else None
    if w.get('取代'):
        if w.get('反'):
            c['被取代'] = True
            c['百反'] = True
            c['向'] = None
        else:
            b.格[ak]['被取代'] = True
            c['百變'] = w['k']

def _各筆主(句0, 名, 已用):
    數們 = [m for m in re.finditer('(?<![\\w.\\-])\\$?' + _N + '\\b(?!-)', 句0, re.I) if m.start() not in 已用]
    out = {}
    for m in 數們:
        前 = [(p, w) for p, w in 名 if p < m.start()]
        if not 前:
            return {}
        p, w = 前[-1]
        中 = 句0[p + len(w):m.start()]
        if not re.fullmatch('\\s+(?:[a-z]+\\s+){1,3}\\$?', 中) or re.search('\\b(?:than|as|from|to|with|of|for|and|or|by|each)\\b', 中) or re.search('\\b[A-Z][a-z]+(?:,|,? and|\\s*&)\\s*$', 句0[:p]):
            return {}
        out[m.start()] = w
    return out if len(set(out.values())) >= 2 else {}

def _前名(名, pos):
    前 = [w for p, w in 名 if p < pos]
    return 前[-1] if 前 else None

def _共(b, 物, 主, 事):
    for g in b.共用:
        if g['物'] == 物:
            g['主們'].add((主, 事))
            return
    b.共用.append({'物': 物, '主們': {(主, 事)}})

def _讀問(b, 句, 主, 名, 前主):
    s = 句
    b.問文 = s
    in單 = re.search('\\(in ([A-Za-z/ ]+)\\)', s)
    主們 = [w for _, w in 名]
    問主 = 主們[-1] if 主們 else '*' if not re.search('\\b(he|she|his|her)\\b', s, re.I) else 前主
    if len(set(主們)) >= 2 and _四開('思考迴圈_句首主詞') and re.search('\\b[A-Z][a-z]+ and [A-Z][a-z]+\\b', s) and re.search('\\b(?:altogether|in all|together|in total|combined|total|both)\\b', s, re.I):
        問主 = '*'
    mm = re.search('\\b(?:does|did|do|will|can|could|would|is|are|were|was|has|have|had)\\s+(?P<s>(?:his|her|their|the|its)\\s+[a-z ]+?)\\s+[a-z]+\\b', s)
    if mm and (not 主們) and (not re.match('(?:the )?(?:total|whole|entire)\\b', mm['s'])):
        問主 = '片語:' + mm['s']
    low = s.lower()
    if _四開('思考迴圈_群') and any((c.get('群') for c in b.格.values())):
        low = re.sub('\\beach (?:one )?of (?:them|us|you)\\b|\\beach one\\b|\\beach person\\b', 'each person', low)
        low = re.sub('\\b(?:get|receive|have|eat|take) each\\s*\\?$', lambda x: x.group(0).replace('each', 'each person'), low)
        low = re.sub('\\b(they|we|friends) each (get|receive|have|eat|take)\\b', '\\1 \\2 each person', low)
    變 = _變化詞.search(low)
    g = G.起問(b, low, 問主)
    if g:
        b.衍生 = g
        b.目標 = (問主, g.get('單'))
        return
    if 百分.開() and 百分.問百分(low):
        b.目標 = (問主, 'percent')
        return
    if 變 and 變.group(0) == 'before' and 百分.開() and any((c.get('被取代') for c in b.格.values())):
        變 = None
    if not 變:
        g = 時點.剩動(b, low, 問主)
        if g:
            b.衍生 = g
            b.目標 = (問主, g.get('單'))
            return
    if 變 or re.search('\\b(?:on|by|after) (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\\b', low):
        g = G.讀目標(b, s, 問主, low)
        if g:
            b.衍生 = g
            b.目標 = (g.get('主') or 問主, g.get('單'))
            return
    if 變 and _四開('思考迴圈_合流') and (變.group(0) in ('spend', 'spent')) and re.search('\\bhow much (?:money )?(?:does|did|do|will|would)\\b', low) and (len(_變化詞.findall(low)) == 1) and _期(low):
        b.目標 = (問主, 'dollar')
        b.問詞 = []
        return
    if 變:
        b.目標 = (問主, None)
        b.問拒 = 變.group(0)
        return
    合 = bool(re.search('\\b(in total|altogether|in all|combined|total|together|both)\\b', low))
    b.問合 = 合
    mw = re.search('\\bhow (?:many|much)\\b(.*)', low)
    b.問詞 = re.findall('[a-z][a-z\\-]+', mw.group(1)) if mw else []
    if re.search('\\b(they|them|their)\\b', low) and 合:
        問主 = '*'
    單_ = None
    m = re.search('how many (?P<np>.*)', low)
    mn = re.search("\\b[Ww]hat (?:is|was|will be) the (?:total )?number of (?:(?P<p>[A-Z][a-z]+)'s? )?(?P<u>[a-z\\-]+)", s)
    if mn and (not m):
        單_ = _單(mn['u'])
        if mn['p'] and mn['p'] not in _非名:
            問主 = mn['p']
    elif m:
        字 = re.findall('[a-z][a-z\\-]*', m['np'])
        ws, j = ([], 0)
        while j < len(字) and len(ws) < 3 and (字[j] not in _停) and (字[j] not in _助) and (not 字[j].endswith('ed')) and (not (ws and 字[j] in _不規則動)):
            if 字[j] != 'total':
                ws.append(字[j])
            j += 1
        單_ = _單(' '.join(ws[-2:])) if len(ws) >= 2 and ws[-2] in ('square', 'cubic') else _單(ws[-1]) if ws else None
        if 單_ and 字[j:j + 1] == ['per'] and (len(字) > j + 1):
            單_ = f'{單_}/{_單(字[j + 1])}'
        rr = ' '.join(字[j:])
        mm = re.search('\\b(?:per|each|every|a|an|in a|in each) ([a-z\\-]+)\\??$', rr.strip(' ?'))
        if 單_ and '/' not in 單_ and mm and (_單(mm.group(1)) != 單_) and (mm.group(1) not in ('total',)):
            單_ = f'{單_}/{_單(mm.group(1))}'
    elif re.search('how much (?:money|did|does|do|will|would|is|are|was|were|has|have|had|more|less|in)\\b', low) or ('how much' in low and '$' in s):
        單_ = 'dollar'
        mm = re.search('\\b(?:per|each|every|a|an|in a|in each) ([a-z\\-]+)\\??$', low.strip(' ?'))
        if mm and mm.group(1) not in ('total',):
            單_ = f'dollar/{_單(mm.group(1))}'
    elif re.search('\\b(what speed|how fast|what (?:is|was) (?:the |his |her |their )?(?:average )?speed|what rate)\\b', low):
        單_ = '速'
    elif 'how far' in low:
        單_ = '長'
    elif re.search('\\bhow long (?:is|are|was|were|will be|would be)\\b.*\\b(?:sides?|edges?|pieces?|rope|ribbon|board|wire|fence|string)\\b', low):
        單_ = '長'
    elif 'how long' in low:
        單_ = '時'
    mm = re.search('\\b(?:per|each|every) ([a-z\\-]+)', low)
    if mm and 單_ and ('/' not in 單_) and (單_ not in ('速', '長', '時')) and (_單(mm.group(1)) != 單_):
        單_ = f'{單_}/{_單(mm.group(1))}'
    if in單 and 單_ in ('速', '長', '時', None):
        u = in單.group(1).strip().lower()
        單_ = _單位正名.get(u) or (_單(u) if ' per ' not in u else f"{_單(u.split(' per ')[0])}/{_單(u.split(' per ')[1])}")
    if 單_ is None:
        b.待推 = True
        if re.search('\\b(?:combined|total|altogether|in all|together)\\b', low):
            b.問合 = True
    if 單_ and '/' not in 單_ and (not 合) and _四開('思考迴圈_現有') and getattr(b, '倍事', None) and re.fullmatch('how many [a-z ]+? (?:does|do) (?:he|she|they|it|i|we|[a-z]+) (?:have|own)\\s*\\?', low.strip()):
        g = {'種': '剩', '主': 問主, '單': 單_, '時': None}
        if G.時序帳(b, 問主 if 問主 != '*' else '*', 單_) is not None:
            b.衍生 = g
    b.目標 = (問主, 單_)

class 工具:

    def __init__(self, 名, 需要, 產出, 來源, 函式, 成本=1):
        self.名, self.需要, self.產出, self.來源, self.函式, self.成本 = (名, 需要, 產出, 來源, 函式, 成本)
工具關聯 = {}

def _率們(b, 主, 單1=None, 單2=None):
    out = []
    for k, c in b.格.items():
        if '/' not in k[1] or not _同主(k[0], 主):
            continue
        a, d = k[1].split('/')
        if (單1 is None or a == 單1) and (單2 is None or d == 單2):
            out.append((k, c))
    return out

def _佔位率們(b, 主, 單, 位):
    維們 = _時長維 if 單 == '時' else _長度維
    out = []
    for rk, c in _率們(b, 主):
        a, d = rk[1].split('/')
        if _維((a, d)[位]) in 維們:
            out.append((rk, c))
    return out

def _候_率乘求總(b, 目):
    主, 單 = 目
    if '/' in 單:
        return
    佔 = 單 in ('時', '長')
    組 = {}
    for rk, _ in _佔位率們(b, 主, 單, 0) if 佔 else _率們(b, 主, 單1=單):
        組.setdefault(rk[1], []).append(rk)
    下 = {}
    if not 佔:
        for rk, _ in _率們(b, 主):
            a, d = rk[1].split('/')
            if a != 單 and _上位子集(a, 單):
                下.setdefault(f'{單}/{d}', []).append(rk)
    for 率單, 下們 in 下.items():
        組[率單] = 組.get(率單, []) + 下們
    for 率單, rks in 組.items():
        底 = 率單.split('/')[1]
        出 = 率單.split('/')[0]
        if 率單 in 下:
            if len(rks) >= 2:
                yield {'需': [(主 if 主 != '*' else rks[0][0], 底)], '率們': rks, '需格': rks, '求': '總', '單': 出, '上位': 率單, '算': lambda 值們, rks=rks: sum((b.格[k]['值'] for k in rks)) * 值們[0]}
            continue
        if len(rks) >= 2 and all((b.格[k].get('加價') for k in rks[1:])):
            yield {'需': [(主 if 主 != '*' else rks[0][0], 底)], '率們': rks, '需格': rks, '求': '總', '單': 出, '算': lambda 值們, rks=rks: sum((b.格[k]['值'] for k in rks)) * 值們[0]}
            continue
        for rk in rks:
            yield {'需': [(主 if 主 != '*' else rk[0], 底)], '率': rk, '求': '總', '單': 出, '算': lambda 值們, rk=rk: b.格[rk]['值'] * 值們[0]}

def _候_率乘求底(b, 目):
    主, 單 = 目
    if '/' in 單:
        return
    if 單 in ('時', '長'):
        for rk, _ in _佔位率們(b, 主, 單, 1):
            總, 底 = rk[1].split('/')
            if b.格[rk]['值']:
                yield {'需': [(主 if 主 != '*' else rk[0], 總)], '率': rk, '求': '底', '單': 底, '算': lambda 值們, rk=rk: 值們[0] / b.格[rk]['值']}
        return
    for rk, _ in _率們(b, 主, 單2=單):
        總 = rk[1].split('/')[0]
        if b.格[rk]['值'] == 0:
            continue
        yield {'需': [(主 if 主 != '*' else rk[0], 總)], '率': rk, '求': '底', '算': lambda 值們, rk=rk: 值們[0] / b.格[rk]['值']}
_泛稱 = {'item', 'thing', 'dessert', 'treat', 'snack', 'object', 'toy', 'fruit', 'animal', 'pet', 'piece', 'sweet', 'good', 'supply'}

def _候_率乘求率(b, 目):
    主, 單 = 目
    if 單 == '速':
        單們 = sorted({k[1] for k in b.格 if '/' in k[1] and _維(k[1].split('/')[1]) in _時長維}) or ['mile/hour']
        if len(單們) != 1:
            return
        單 = 單們[0]
        b.目標 = (b.目標[0], 單) if b.目標 and b.目標[1] == '速' else b.目標
    if 單.count('/') != 1:
        return
    a, d = 單.split('/')
    if _四開('思考迴圈_群') and d == 'person':
        群們 = [k for k, c in b.格.items() if c.get('群') and k[1] == 'person' and _同主(k[0], 主)]
        文 = b.句文.get(b.格[群們[0]]['句'], '') if len(群們) == 1 else ''
        if re.search("\\b(?:the remaining|the rest|the remainder|the leftover|what(?:'s| is| was) left)\\b", 文, re.I):
            gk = 群們[0]
            s2 = re.sub('\\b(?:wants?|wanted|plans?|planned|decides?|decided|hopes?|hoped) to\\b', lambda mm: ' ' * len(mm.group(0)), 文)
            改 = {}
            for k, c in b.格.items():
                if c.get('句') == b.格[gk]['句'] and k[1] == a and (c.get('向') is None) and (s2 != 文):
                    改[k] = G.向(s2, c.get('位', 0), k[0])
            for k, v in 改.items():
                b.格[k]['向'] = v
            x = G.時序帳(b, 主 if 主 != '*' else gk[0], a, 至=b.格[gk]['句'])
            if not (x and x[0] and (len(x[1]) >= 2)):
                for k in 改:
                    b.格[k]['向'] = None
            if x and x[0] and (len(x[1]) >= 2):
                tot, 用, 步, _ = x
                yield {'需': [], '需格': list(用) + [gk], '求': '率', '單': 單, '總值': tot, '前步': 步, '群格': gk, '剩': True, '算': lambda 值們, tot=tot, gk=gk: tot / b.格[gk]['值']}
            return
        if len(群們) == 1:
            gk = 群們[0]
            部 = [k for k, c in b.格.items() if k[1] == a and c['來源'] == '題' and _同主(k[0], 主)]
            if len(部) >= 2 and (not any((b.格[k].get('合計') or b.格[k].get('向') == '出' or b.格[k].get('倍') for k in 部))) and (not any((r['單'] == a for r in b.關係))):
                tot = sum((b.格[k]['值'] for k in 部))
                yield {'需': [], '需格': 部 + [gk], '求': '率', '單': 單, '總值': tot, '群格': gk, '前步': [f"All the {_複(a)} together: {' + '.join((_量說(b.格[k]['值'], a) for k in 部))} = {_量說(tot, a)}."], '算': lambda 值們, tot=tot, gk=gk: tot / b.格[gk]['值']}
    yield {'需': [(主, a), (主, d)], '求': '率', '單': 單, '算': lambda 值們: 值們[0] / 值們[1] if 值們[1] else None}
    if _四開('思考迴圈_率總') and (not b.有(主, a)) and (單 not in ('速',)):

        def 維0(u):
            x = _維(u)
            return None if x == '個數' else x
        維a = 維0(a)
        總們 = [k for k, c in b.格.items() if c['來源'] == '題' and '/' not in k[1] and (k[1] not in (d, '分', 'percent')) and (not c.get('合計')) and _同主(k[0], 主) and ((k[1] == 'dollar') == (a == 'dollar')) and (維0(k[1]) == 維a) and (維a is None or k[1] == a)]
        if len(總們) == 1 and b.有(主, d) and (not any((r['單'] == 總們[0][1] for r in b.關係))):
            tk = 總們[0]
            yield {'需格': [tk], '需': [(主, d)], '求': '率', '單': 單, '總格': tk, '算': lambda 值們, tk=tk: b.格[tk]['值'] / 值們[0] if 值們[0] else None}
        elif len(總們) >= 2 and a in _泛稱 and (維a is None) and b.有(主, d) and (not any((r['單'] in {k[1] for k in 總們} for r in b.關係))) and (len({k[1] for k in 總們}) == len(總們)):
            yield {'需格': 總們, '需': [(主, d)], '求': '率', '單': 單, '總格們': 總們, '算': lambda 值們, 總們=總們: sum((b.格[k]['值'] for k in 總們)) / 值們[0] if 值們[0] else None}

def _候_同物共用(b, 目):
    主, 單 = 目
    if _維(單) not in _長度維 and 單 not in ('長',):
        return
    for g in b.共用:
        有我 = [x for x in g['主們'] if x[0] == 主]
        if not 有我:
            continue
        for 他, _事 in g['主們']:
            if 他 != 主:
                yield {'需': [(他, 單)], '物': g['物'], '算': lambda 值們: 值們[0]}

def _候_單位換算(b, 目):
    主, 單 = 目
    if '/' in 單:
        a, d = 單.split('/')
        fa, fd = (_倍率(a), _倍率(d))
        for k, c in b.格.items():
            if '/' not in k[1] or not _同主(k[0], 主) or k[1] == 單:
                continue
            a2, d2 = k[1].split('/')
            if a2 == a and _維(d2) == _維(d) and fd and _倍率(d2):
                yield {'需': [(主, k[1])], '算': lambda 值們, f=fd / _倍率(d2): 值們[0] * f}
        return
    f = _倍率(單)
    if f is None or '貨幣' in (_維(單) or ''):
        return
    橋 = _四開('思考迴圈_單位橋')
    for k, c in b.格.items():
        if '/' in k[1] or k[1] == 單 or (not (k[0] == 主 or (橋 and 主.startswith('片語:') and (k[0] == '*')))):
            continue
        f2 = _倍率(k[1])
        if f2 and _維(k[1]) == _維(單):
            yield {'需': [(主, k[1])], '算': lambda 值們, f2=f2: 值們[0] * f2 / f}
    if 主 == '*' and _四開('思考迴圈_全體換算'):
        for u in sorted({k[1] for k in b.格 if '/' not in k[1] and k[1] != 單 and (k[0] != '*') and (not k[0].startswith('片語:'))}):
            f2 = _倍率(u)
            if f2 and _維(u) == _維(單):
                yield {'需': [('*', u)], '算': lambda 值們, f2=f2: 值們[0] * f2 / f}

def _候_合計(b, 目):
    主, 單 = 目
    if '/' in 單:
        return
    if not getattr(b, '問合', False):
        return
    部 = [k for k, c in b.格.items() if k[1] == 單 and c['來源'] == '題' and (not c['合計']) and (主 == '*' or k[0] == 主) and (not c.get('被取代'))]
    if any((re.match('\\s*(?:[a-z\\-]+\\s+)?(?:more|less|fewer|cheaper|longer|shorter|older|younger)\\b', b.格[k].get('後', '')) for k in 部)):
        return
    修 = [w for w in getattr(b, '問詞', ()) if w not in _停 and w not in _助 and (_單(w) != 單) and (w not in _泛動)]
    if 主 == '*' and _四開('思考迴圈_句首主詞'):
        修 = [w for w in 修 if w not in {str(k[0]).lower() for k in b.格}]
    if any((not all((re.search('\\b' + re.escape(w[:max(3, len(w) - 2)]), b.格[k].get('片', '')) for w in 修)) for k in 部)):
        return
    if _四開('思考迴圈_內部移轉'):
        群 = {w.lower() for w in getattr(b, '問詞', ())} | {k[0].lower() for k in b.格 if k[0] != '*'}
        點名 = {w.lower() for w in getattr(b, '問詞', ())} & {str(k[0]).lower() for k in b.格}
        if len(點名) >= 2:
            群 = 點名
        留 = []
        for k in 部:
            文 = (b.格[k].get('片', '') + b.格[k].get('後', '')).lower()
            m = re.search('\\b(?:give|gives|gave|given|giving|lend|lends|lent|hand|hands|handed|pass|passes|passed|send|sends|sent|donate|donates|donated)\\b(?:[^.]*?\\bto\\s+([a-z]+)|\\s+([a-z]+)\\s+(?:\\$?\\d|another|some))', 文)
            if not m:
                留.append(k)
                continue
            收 = m.group(1) or m.group(2)
            if 主 != '*' and (not re.search('\\b(?:and|they|their|both|together|altogether|combined)\\b', ' '.join(getattr(b, '問詞', ())), re.I)) or 收 not in 群:
                return
        內 = [k for k in 部 if k not in 留]
        部 = 留
    else:
        內 = []
    if len(部) >= 2 and (not any((c['合計'] for k, c in b.格.items() if k[1] == 單))):
        yield {'需格': 部, '需': [], '另用': 內, '算': lambda 值們, 部=部: sum((b.格[k]['值'] for k in 部))}

def _候_組成差(b, 目):
    主, 單 = 目
    總 = [k for k, c in b.格.items() if k[1] == 單 and c['合計']]
    if len(總) != 1 or 主 == '*':
        return
    他 = [k for k, c in b.格.items() if k[1] == 單 and (not c['合計']) and (k[0] != 主) and (k[0] != '*')]
    if not 他:
        return
    yield {'需格': 總 + 他, '需': [], '算': lambda 值們, 總=總, 他=他: b.格[總[0]]['值'] - sum((b.格[k]['值'] for k in 他))}

def _候_組成剩類(b, 目):
    主, 單 = 目
    r = b.剩類
    if not r or not _四開('思考迴圈_剩類') or '/' in 單 or (r['單'] != 單):
        return
    總 = [k for k, c in b.格.items() if c['來源'] == '題' and c.get('合計') and ('/' not in k[1]) and (r['總單'] is None or k[1] == r['總單'])]
    if not 總 and r['總單']:
        總 = [k for k, c in b.格.items() if c['來源'] == '題' and k[1] == r['總單'] and (not c.get('倍'))]
    if len(總) != 1:
        return
    tk = 總[0]
    部, 用, 說 = ([], [tk], [])
    for fk, fc in b.格.items():
        if fk[1] != '分' or fc['來源'] != '題' or fc['句'] > r['句']:
            continue
        if any((k[1] not in ('分',) and '/' not in k[1] and (k != tk) and (c['來源'] == '題') and (c['句'] == fc['句']) for k, c in b.格.items())):
            continue
        if fc.get('向') == '出':
            return
        v = fc['值'] * b.格[tk]['值']
        部.append((fk, v))
        用.append(fk)
        說.append(f"{_數字串(fc['值'])} of the {_量說(b.格[tk]['值'], tk[1])} is {_數字串(fc['值'])} × {_數字串(b.格[tk]['值'])} = {_量說(v, tk[1])} of another kind.")
    for k, c in b.格.items():
        if c['來源'] != '題' or k == tk or '/' in k[1] or (k[1] in ('分', 'dollar', 'person', 單)) or c.get('倍') or c.get('合計') or (_維(k[1]) is not None):
            continue
        v = c['值']
        分們 = [fk for fk, fc in b.格.items() if fk[1] == '分' and fc['句'] == c['句'] and (fc['來源'] == '題')]
        if 分們:
            if len(分們) != 1 or b.格[分們[0]].get('向') != '出' or (not re.search('\\b(?:discard\\w*|thrown? (?:away|out)|threw (?:away|out)|removed|returned|taken out|broken)\\b', b.句文.get(c['句'], ''), re.I)):
                return
            f = b.格[分們[0]]['值']
            v = v * (1 - f)
            用.append(分們[0])
            說.append(f"{_數字串(f)} of the {_量說(c['值'], k[1])} were discarded, so {_數字串(c['值'])} × (1 − {_數字串(f)}) = {_量說(v, k[1])} count.")
        部.append((k, v))
        用.append(k)
    if not 部:
        return
    if _四開('思考迴圈_剩類子群'):
        件 = [k for k, _ in 部 if k[1] != '分']
        try:
            from 集合表 import 表 as _集表
            t = _集表()
            名們 = [_帶修飾名(b, k) for k in 件]
            if None in 名們 or len(set(名們)) < len(名們):
                return
            ids = [t.新('集合', b.格[k]['值'], [], f"句{b.格[k]['句']}", n) for k, n in zip(件, 名們)]
            判 = [t.是子集(x, y) for x in ids for y in ids if x != y]
            if any((v is None or v for v in 判)):
                return
        except Exception:
            return
        if any((re.search('\\b(?:of (?:the|these|those|them)|among (?:the|them|these|those))\\b', b.句文.get(b.格[k]['句'], ''), re.I) and b.格[k]['句'] != b.格[tk]['句'] for k in 件)):
            return
    剩 = b.格[tk]['值'] - sum((v for _, v in 部))
    if 剩 <= 0:
        return
    說.append(f"Out of {_量說(b.格[tk]['值'], tk[1])}, {' + '.join((_量說(v, tk[1] if k[1] == '分' else k[1]) for k, v in 部))} are other kinds, so the remaining {_數字串(b.格[tk]['值'])} − {_數字串(sum((v for _, v in 部)))} = {_量說(剩, 單)}.")
    另 = [k for k, c in b.格.items() if k[1] == 單 and c['來源'] == '題' and _同主(k[0], 主)]
    問句全 = 題文正規.切句(b.全文)[-1]
    if 另 and (not (getattr(b, '問合', False) or re.search('\\b(?:in total|altogether|in all|combined)\\b', 問句全, re.I))):
        return
    if 另:
        說.append(f"Adding the other {_複(單)}: {_數字串(剩)} + {' + '.join((_數字串(b.格[k]['值']) for k in 另))} = {_量說(剩 + sum((b.格[k]['值'] for k in 另)), 單)}.")
    yield {'需格': 用 + 另, '需': [], '說們': 說, '算': lambda 值們, 剩=剩, 另=另: 剩 + sum((b.格[k]['值'] for k in 另))}
_修停 = {'and', 'or', 'are', 'is', 'were', 'was', 'in', 'on', 'at', 'of', 'the', 'there', 'with', 'while', 'but', 'to', 'for', 'that', 'which', 'more', 'other'}

def _帶修飾名(b, k):
    頭 = k[1]
    for d in b.數:
        if d.get('格') != k:
            continue
        句 = b.句文.get(d.get('句'), '') or b.全文
        頭式 = re.escape(頭) + '(?:e?s)?' if not 頭.endswith('y') else re.escape(頭[:-1]) + '(?:y|ies)'
        for m in re.finditer('(?<![\\w.$])' + re.escape(str(d.get('字'))) + '\\s+((?:[a-z\\-]+\\s+){0,2}?)' + 頭式 + '\\b', 句, re.I):
            修 = [w for w in m.group(1).lower().split()]
            if any((w in _修停 for w in 修)):
                continue
            return ' '.join(修 + [頭])
    return None

def _上位子集(小, 大):
    try:
        from 分層 import 圈
        return 圈.是子集(小, 大) or (圈.是子集(小[:-1], 大) if 小.endswith('oe') else None)
    except Exception:
        return None

def _候_上位合計(b, 目):
    主, 單 = 目
    if not _四開('思考迴圈_上位') or '/' in 單 or b.有(主, 單) or (not getattr(b, '問合', False)):
        return
    部 = [k for k, c in b.格.items() if c['來源'] == '題' and '/' not in k[1] and (k[1] not in ('分', 'dollar', 'percent', 單)) and (_維(k[1]) is None) and (主 == '*' or k[0] == 主 or k[0] == '*') and (not c.get('群'))]
    if len(部) < 2 or any((b.格[k].get('合計') or b.格[k].get('向') == '出' for k in 部)) or any((r['單'] for r in b.關係)):
        return
    依 = {k: _上位子集(k[1], 單) for k in 部}
    if not all(依.values()):
        return
    yield {'需格': 部, '需': [], '依': 依, '算': lambda 值們, 部=部: sum((b.格[k]['值'] for k in 部))}

def _面每件47(b, k1, u):
    if os.environ.get('思考迴圈_面積每件', '1') in ('0', 'false', 'False'):
        return None
    i = b.格.get(k1, {}).get('句')
    if i is None or i not in b.句文:
        return None
    m = re.search('\\b(\\d+|two|three|four|five|six|seven|eight|nine|ten) ([a-z]+s),? (?:each |each one |measuring |each measuring )?\\d+(?:\\.\\d+)? [a-z]+ (?:long )?by \\d', b.句文[i], re.I)
    return _單(m.group(2)) if m else None

def _候_面積(b, 目):
    主, 單 = 目
    if not 單 or not 單.startswith('square '):
        return
    邊單 = 單[len('square '):]
    for k1, k2, u in b.面:
        if not _同主(k1[0], 主):
            continue
        每件 = _面每件47(b, k1, u)
        if 每件:
            if 邊單 == f'{u}/{每件}':
                yield {'需格': [k1, k2], '需': [], '邊': (k1, k2, u), '算': lambda 值們, k1=k1, k2=k2: b.格[k1]['值'] * b.格[k2]['值']}
            continue
        if u == 邊單:
            f = F(1)
        elif _倍率(u) and _倍率(邊單) and (_維(u) == _維(邊單)):
            f = F(_倍率(u)) / F(_倍率(邊單))
        else:
            continue
        yield {'需格': [k1, k2], '需': [], '邊': (k1, k2, u), '算': lambda 值們, k1=k1, k2=k2, f=f: b.格[k1]['值'] * b.格[k2]['值'] * f * f}

def _常識每件(物, 屬):
    try:
        from 分層 import 常識工具 as C
    except Exception:
        return None
    a, b0 = (C.單數(物), C.單數(屬))
    if (a, b0) in C._表:
        return F(C._表[a, b0])
    值們 = {F(e['換算']['值']) for e in C._知識庫() if '值' in e.get('換算', {}) and C.單數(e['換算'].get('單位', '')) == b0 and (a in [C.單數(w) for w in e.get('詞', [])])}
    return 值們.pop() if len(值們) == 1 else None

def _候_常識屬性(b, 目):
    主, 單 = 目
    if '/' in 單 or _維(單) is not None or 單 in ('速', '長', '時') or any((k[1].split('/')[0] == 單 for k in b.格)):
        return

    def 我的(k):
        if 主 == '*' or _同主(k[0], 主):
            return True
        return 主.startswith('片語:') and re.search('\\b' + re.escape(k[1][:max(3, len(k[1]) - 1)]), 主) is not None
    項 = [(k, _常識每件(k[1], 單)) for k, c in b.格.items() if '/' not in k[1] and c['來源'] == '題' and 我的(k)]
    if not 項 or any((v is None for _, v in 項)):
        return
    if 單 in _身體 and (b.人 or re.search('\\b(?:son|daughter|father|mother|brother|sister|friend|wife|husband|family|he|she|they)\\b', b.全文, re.I)) and (not all((re.search('\\b' + re.escape(k[1][:max(3, len(k[1]) - 1)]), b.問文.lower()) for k, _ in 項))):
        return
    yield {'需格': [k for k, _ in 項], '需': [], '每件': 項, '算': lambda 值們, 項=項: sum((b.格[k]['值'] * v for k, v in 項))}
_身體 = {'leg', 'arm', 'eye', 'hand', 'head', 'wing', 'ear', 'finger', 'toe', 'tail', 'foot', 'paw', 'nose', 'mouth'}
_正多邊 = {'square': 4, 'equilateral triangle': 3, 'regular pentagon': 5, 'pentagon': 5, 'regular hexagon': 6, 'hexagon': 6, 'octagon': 8, 'regular octagon': 8}

def _候_周長(b, 目):
    主, 單 = 目
    全 = ' '.join((c.get('片', '') for c in b.格.values())) + ' ' + b.問文.lower()
    形 = [k for k in sorted(_正多邊, key=len, reverse=True) if re.search('\\b' + k + '\\b', 全)]
    if not 形 or not (單 == '長' or _維(單) in _長度維):
        return
    n = F(_正多邊[形[0]])
    問周 = 'perimeter' in b.問文.lower()
    for k, c in b.格.items():
        if '/' in k[1] or c['來源'] != '題' or _維(k[1]) not in _長度維 or (單 != '長' and k[1] != 單):
            continue
        if not 問周 and 'perimeter' in c.get('片', '') and re.search('\\bsides?\\b', b.問文.lower()):
            yield {'需格': [k], '需': [], '單': k[1], '形': (形[0], n, '邊'), '算': lambda 值們, k=k: b.格[k]['值'] / n}
        elif 問周 and re.search('\\bsides?\\b', c.get('片', '')):
            yield {'需格': [k], '需': [], '單': k[1], '形': (形[0], n, '周'), '算': lambda 值們, k=k: b.格[k]['值'] * n}

def _關單(b, rel, 主):
    if rel['單']:
        return [rel['單']]
    if rel['維'] == '速':
        return sorted({k[1] for k in b.格 if '/' in k[1] and _維(k[1].split('/')[1]) in _時長維})
    return sorted({k[1] for k in b.格 if k[0] == 主})

def _只送出47(b, 人, u):
    if __import__('引擎請求開關').取('讀英文四七倍數送出') in (False, 0, '0', 'false'):
        return False
    格們 = [v for k, v in b.格.items() if k[0] == 人 and k[1] == u and (v.get('來源') == '題')]
    return bool(格們) and all((v.get('向') == '出' for v in 格們))

def _候_比較(b, 目):
    主, 單 = 目
    for rel in b.關係:
        if 單 == '速' and rel['維'] != '速':
            continue
        if rel['a'] == rel['b']:
            continue
        if rel['a'] == 主:
            for u in _關單(b, rel, rel['b']):
                if 單 in (u, '速') and _只送出47(b, rel['b'], u):
                    continue
                if 單 in (u, '速'):
                    yield {'需': [(rel['b'], u)], '關': rel, '向': '正', '單': u, '算': lambda 值們, rel=rel: rel['k'] * 值們[0] + rel['c']}
        if rel['b'] == 主:
            for u in _關單(b, rel, rel['a']):
                if 單 in (u, '速') and rel['k']:
                    yield {'需': [(rel['a'], u)], '關': rel, '向': '反', '單': u, '算': lambda 值們, rel=rel: (值們[0] - rel['c']) / rel['k']}

def _候_聯立(b, 目):
    主, 單 = 目
    if '/' in 單 or 主 == '*':
        return
    from 分層 import 帳 as L
    方程, 用 = ([], [])
    for k, c in b.格.items():
        if k[1] == 單 and c.get('合計') and (len(c.get('成員') or ()) >= 2):
            式 = L.一次式(-c['值'], {m: F(1) for m in c['成員']})
            方程.append(式)
            用.append(k)
    if not 方程:
        return
    關們 = [rel for rel in b.關係 if rel['種'] in ('倍', '差', '倍差') and rel['單'] in (單, None) and (rel['維'] is None)]
    for rel in 關們:
        方程.append(L.一次式(-rel['c'], {rel['a']: F(1), rel['b']: -rel['k']}))
    for k, c in b.格.items():
        if k[1] == 單 and (not c.get('合計')) and (c['來源'] == '題') and (k[0] != '*'):
            方程.append(L.一次式(-c['值'], {k[0]: F(1)}))
            用.append(k)
    if 主 not in {m for 式 in 方程 for m in 式 if m is not None}:
        return
    try:
        x = L.化簡所求(方程, L.一次式(F(0), {主: F(1)}))
    except Exception:
        return
    式 = x.get('式') if isinstance(x, dict) else None
    if x.get('狀態') == '矛盾' or not 式 or (not L.是常數(式)):
        return
    yield {'需格': 用, '需': [], '關們': 關們, '方程數': len(方程), '算': lambda 值們, v=F(式.get(None, 0)): v}

def _候_分段率乘(b, 目):
    主, 單 = 目
    if not _四開('思考迴圈_容錯') or '/' in 單 or 單 in ('速', '時'):
        return
    組 = {}
    for rk, _ in _佔位率們(b, 主, 單, 0) if 單 == '長' else _率們(b, 主, 單1=單):
        if b.格[rk]['來源'] == '題':
            組.setdefault(rk[1], []).append(rk)
    for 率單, rks in 組.items():
        if len(rks) < 2:
            continue
        底 = 率單.split('/')[1]
        底們 = [k for k, c in b.格.items() if k[1] == 底 and c['來源'] == '題' and (not c.get('合計')) and _同主(k[0], 主)]
        if len(底們) != len(rks):
            continue
        對 = []
        for rk in rks:
            同句 = [k for k in 底們 if b.格[k]['句'] == b.格[rk]['句']]
            if len(同句) != 1:
                break
            對.append((rk, 同句[0]))
        if len(對) != len(rks) or len({k for _, k in 對}) != len(對):
            continue
        yield {'需格': [x for p in 對 for x in p], '需': [], '段': 對, '單': 率單.split('/')[0], '算': lambda 值們, 對=對: sum((b.格[rk]['值'] * b.格[k]['值'] for rk, k in 對))}

def _候_各人合計(b, 目):
    主, 單 = 目
    if not _四開('思考迴圈_兩比較') or 主 != '*' or '/' in 單 or (單 in ('速', '長', '時')):
        return
    if any((k[0] == '*' and k[1] == 單 for k in b.格)):
        return
    if not re.search('\\b(?:they|them|their|altogether|in total|in all|combined|together|total)\\b', b.問文, re.I):
        return
    人 = {k[0] for k in b.格 if k[1] == 單 and k[0] != '*' and (not k[0].startswith('片語:'))}
    for rel in b.關係:
        if rel['單'] == 單:
            人 |= {rel['a'], rel['b']}
    if len(人) < 2:
        return
    點 = {w for _, w in _名們(b.問文)} & (人 | b.人)
    if len(點) >= 2:
        if not 點 <= 人:
            return
        人 = 點
    人們 = sorted(人)
    yield {'需': [(p, 單) for p in 人們], '人們': 人們, '算': lambda 值們: sum(值們)}
_期換 = {('year', 'month'): 12, ('year', 'week'): 52, ('year', 'day'): 365, ('week', 'day'): 7, ('month', 'month'): 1}

def _期(s):
    s = s.lower()
    ps = {m.group(1) for m in re.finditer('\\b(?:every|per|each|a|an|in a|in one|for a|for one) (day|week|month|year)\\b', s)}
    ps |= {{'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year', 'annually': 'year', 'annual': 'year'}[m.group(0)] for m in re.finditer('\\b(?:daily|weekly|monthly|yearly|annually|annual)\\b', s)}
    return ps.pop() if len(ps) == 1 else None

def _期倍(問期, 率期):
    if 問期 == 率期:
        return F(1)
    if (問期, 率期) in _期換:
        return F(_期換[問期, 率期])
    return None

def _候_合流(b, 目):
    主, 單 = 目
    if not _四開('思考迴圈_合流') or '/' in 單 or 單 in ('速', '長', '時'):
        return
    rks = [rk for rk, c in _率們(b, 主, 單1=單) if c['來源'] == '題']
    底們 = {}
    for rk in rks:
        底們.setdefault(rk[1].split('/')[1], []).append(rk)
    if len(底們) < 2 or any((len(v) != 1 for v in 底們.values())):
        return
    對 = []
    for 底, (rk,) in 底們.items():
        if _維(底) in _時長維:
            return
        件 = [k for k, c in b.格.items() if k[1] == 底 and c['來源'] == '題' and (not c.get('合計')) and _同主(k[0], 主) and (not re.search('\\b(?:every|per|each)\\s*$', b.句文.get(c['句'], '')[:c.get('位', 0)], re.I))]
        if len(件) != 1:
            return
        對.append((rk, 件[0]))
    問期 = _期(b.問文)
    率期們 = {_期(b.句文.get(b.格[rk]['句'], '')) for rk, _ in 對}
    if len(率期們) != 1:
        return
    率期 = 率期們.pop()
    if 問期 is None and 率期 is None:
        倍 = F(1)
    elif 問期 is None or 率期 is None:
        return
    else:
        倍 = _期倍(問期, 率期)
        if 倍 is None:
            return
    yield {'需格': [x for p in 對 for x in p], '需': [], '段': 對, '期': (問期, 率期, 倍), '單': 單, '算': lambda 值們, 對=對, 倍=倍: 倍 * sum((b.格[rk]['值'] * b.格[k]['值'] for rk, k in 對))}
_不規則原 = {'rode': 'ride', 'sent': 'send', 'ate': 'eat', 'ran': 'run', 'swam': 'swim', 'drove': 'drive', 'wrote': 'write', 'made': 'make', 'bought': 'buy', 'sold': 'sell', 'flew': 'fly', 'won': 'win', 'threw': 'throw', 'caught': 'catch', 'took': 'take', 'saw': 'see', 'found': 'find', 'spent': 'spend', 'grew': 'grow', 'drew': 'draw', 'sang': 'sing', 'built': 'build', 'read': 'read', 'baked': 'bake', 'walked': 'walk', 'hit': 'hit', 'scored': 'score', 'earned': 'earn', 'collected': 'collect', 'picked': 'pick', 'caught': 'catch', 'biked': 'bike', 'jogged': 'jog', 'hiked': 'hike', 'slept': 'sleep', 'taught': 'teach', 'fed': 'feed', 'dug': 'dig', 'cut': 'cut'}

def _原形(w):
    w = w.lower()
    if w in _不規則原:
        return _不規則原[w].rstrip('e')
    for suf, rep in (('ies', 'y'), ('ied', 'y'), ('ing', ''), ('ed', ''), ('es', ''), ('s', '')):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[:-len(suf)] + rep
            break
    return w.rstrip('e')
_時修 = '\\b(?:on (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|in (?:january|february|march|april|may|june|july|august|september|october|november|december)|this (?:morning|afternoon|evening|week|month|year)|(?:first|second|third|last|next|final) (?:\\w+)|yesterday|today|tomorrow|at (?:lunch|dinner|breakfast|night))\\b'

def _候_同動合計(b, 目):
    主, 單 = 目
    if not _四開('思考迴圈_同動合計') or '/' in 單 or 單 in ('速', '長', '時') or getattr(b, '問合', False) or (主 == '*') or 主.startswith('片語:'):
        return
    q = b.問文.lower()
    mv = re.search('\\b(?:did|does|do|will|has|have|had)\\s+(?:' + re.escape(主.lower()) + '|he|she|they)\\s+([a-z]+)\\b', q)
    if not mv or mv.group(1) in _泛動 or mv.group(1) in _助:
        return
    動 = _原形(mv.group(1))
    if re.search(_時修, q) or re.search('\\b(?:each|per|every|left|now|still|more|than)\\b', q):
        return
    部 = [k for k, c in b.格.items() if k[1] == 單 and c['來源'] == '題' and (k[0] == 主) and (not c.get('被取代'))]
    if len(部) < 2 or any((b.格[k].get('合計') or b.格[k].get('向') == '出' for k in 部)):
        return
    修 = {_原形(w) for w in re.findall('[a-z]{3,}', q) if w not in _停 and w not in _助 and (w not in ('how', 'many', 'much', mv.group(1))) and (_單(w) != 單) and (w != 主.lower())}
    for k in 部:
        句詞 = {_原形(w) for w in re.findall('[A-Za-z]+', b.句文.get(b.格[k]['句'], ''))}
        if 動 not in 句詞 or not 修 <= 句詞:
            return
    片詞 = [{_原形(w) for w in re.findall('[A-Za-z]+', re.split(',| and |\\.|;', b.句文.get(b.格[k]['句'], '')[b.格[k].get('位', 0):] + '.')[0])} for k in 部]
    if any((any((w in s for s in 片詞)) and (not all((w in s for s in 片詞))) for w in 修)):
        return
    yield {'需格': 部, '需': [], '算': lambda 值們, 部=部: sum((b.格[k]['值'] for k in 部))}
_序詞 = '\\b(?:third|fourth|fifth|sixth|seventh|last|other|remaining|next|final)\\b'

def _候_平均反推(b, 目):
    主, 單 = 目
    if not _四開('思考迴圈_平均') or '/' in 單 or 單 in ('速', '長', '時'):
        return
    均們 = [(j, g) for j, g in enumerate(b.均) if g['單'] == 單]
    if len(均們) != 1:
        return
    j, g = 均們[0]
    題格 = [k for k, c in b.格.items() if k[1] == 單 and c['來源'] == '題' and (not c.get('合計')) and (not c.get('被取代'))]
    if re.search(_序詞, b.問文, re.I):
        他 = 題格
    elif 主 == '*' or 主.startswith('片語:'):
        return
    else:
        if any((k[0] == 主 for k in 題格)):
            return
        他 = [k for k in 題格 if k[0] != 主]
    if not 他:
        return
    n, 容 = (g['群'], None)
    if n is None:
        for w in re.findall('\\b(?:in|per|of|for|across|among) (?:the|each|all|his|her|their|these|those|all the) ([a-z]+)', g['文'], re.I):
            cs = [k for k, c in b.格.items() if k[1] == _單(w) and c['來源'] == '題' and (k[1] != 單) and ('/' not in k[1])]
            if len(cs) == 1:
                容 = cs[0]
                n = b.格[容]['值']
                break
    if n is None and 主 != '*' and (not 主.startswith('片語:')) and all((k[0] not in ('*',) and (not k[0].startswith('片語:')) for k in 他)) and (len({k[0] for k in 他}) == len(他)) and re.search('\\b(?:they|the (?:' + '|'.join(_數詞) + ')|all|them)\\b', g['文'], re.I):
        n = F(len(他) + 1)
    if n is None or n != len(他) + 1:
        return
    yield {'需格': 他 + ([容] if 容 else []), '需': [], '均': j, '筆': n, '他': 他, '算': lambda 值們, g=g, n=n, 他=他: max(g['值'] * n - sum((b.格[k]['值'] for k in 他)), F(0)) or None}
工具表 = [工具('平均反推', '題給平均＋筆數＋其餘各筆', '缺的那一筆（合計＝平均×筆數）', '八任；部分與整體（合計－其餘）', _候_平均反推, 成本=2), 工具('同動合計', '同一人同一動作的各筆量（問句同動詞、不限時段）', '合計量', '八任；英文讀解 動詞加總', _候_同動合計, 成本=2), 工具('分支合流', '幾組 率(U/X_i)＋X_i 件數（跨句靠物配對）', 'Σ 率×件數（×週期換算）', '五任；#359 缺口 3', _候_合流, 成本=1), 工具('分段率乘', '同一人幾段的 率＋底（同句配對）', '各段 率×底 的合計', '四任；速率\\模組.py 求總量策略 逐段', _候_分段率乘, 成本=2), 工具('各人合計', '每個人的量（各自往回鏈求）', '全體合計', '四任；英文讀解 動詞加總（全體）', _候_各人合計, 成本=3), 工具('率乘·求總', '率(U1/U2)＋底量(U2)（同底幾筆加價單價先合計）', '總量(U1)', '速率\\模組.py 求總量策略；英文讀解 頻率鏈', _候_率乘求總, 成本=1), 工具('率乘·求底', '率(U1/U2)＋總量(U1)（除不盡：need 進位／full 捨去）', '底量(U2)', '速率\\模組.py 求尺度策略', _候_率乘求底, 成本=1), 工具('率乘·求率（含平分）', '總量(U1)＋底量(U2)', '率(U1/U2)', '速率\\模組.py 求速率策略；平分＝每人量', _候_率乘求率, 成本=1), 工具('同物共用', '同一物體另一次移動的長度', '這次移動的長度', '事實表移轉 同路共長（概念子檔線第十三任）', _候_同物共用, 成本=1), 工具('單位換算', '同維度另一單位的量', '目標單位的量', '單位\\表.py 固定單位表（常識預設 量詞）', _候_單位換算, 成本=1), 工具('合計', '同主體同單位的各筆量', '合計量', '英文讀解 動詞加總', _候_合計, 成本=1), 工具('組成差', '合計＋其餘部分', '缺的那一部分', '部分與整體\\模組.py；帳本反解', _候_組成差, 成本=5), 工具('上位合計', '各小類的量（每一類都是問句大類的子集）', '大類合計（the total number of animals）', '九任；分層\\圈.是子集（學過的類別／WordNet 上位）', _候_上位合計, 成本=2), 工具('組成剩類', '合計＋其餘各類（丟掉的先扣）＋the remaining X were Y', 'Y 類的量（in total 再加同物別筆）', '九任；部分與整體（合計－其餘）', _候_組成剩類, 成本=5), 工具('比較（倍／差）', '比較句另一端的量', '這一端的量（倍差句 N less than twice B 也收；已知結果可反推基準）', '因果模擬 比較(A,B,什麼,結果)', _候_比較, 成本=1), 工具('面積', '長方形兩邊（N U by M U）', '面積（square U）', '二任；核心詞層試拆第七輪 train-1437', _候_面積, 成本=1), 工具('常識每件', '每種物的件數（每件幾個題目省略）', 'Σ 件數×每件（腳數／輪數…）', '分層\\常識工具 小表＋知識庫\\換算.json（常識預設查表）', _候_常識屬性, 成本=2), 工具('周長', '正多邊形的周長（或邊長）', '邊長（或周長）', '常識：正 n 邊形 n 邊等長（square 4）', _候_周長, 成本=2), 工具('聯立', '合計句＋比較句（兩格分開算不出）', '其中一格', '分層\\帳.化簡所求（高斯消去；因果模擬／聯立五元 同一份）', _候_聯立, 成本=10), 工具('百分比', '同單位兩筆量（部分／全體，或變化前／後）', '百分比（percent）', '六任；思考迴圈_百分', 百分._候_百分比, 成本=1), 工具('價目合計', '題中的錢格（單價／單買價）＋件數格（each／名詞片語配對）', '錢合計（Σ 件數×單價）', '七任；思考迴圈_價目；時序帳 _買們 的配法推廣', 價目._候_價目, 成本=2)]
工具表.sort(key=lambda t: t.成本)

def 列工具():
    行 = []
    for i, t in enumerate(工具表, 1):
        行.append(f'{i}. {t.名}｜需要：{t.需要}｜產出：{t.產出}｜成本 {t.成本}｜來源：{t.來源}')
    return 行

def _動(b, 主):
    v = b.動.get(主)
    return v if v and v.isalpha() and (not v.endswith('ed')) and (v not in _不規則動) else None

def _說(b, 名, 主, 單, 值, 候, 需值):
    P = 主 if 主 != '*' and (not 主.startswith('片語:')) else 'They'
    if 名.startswith('率乘'):
        if 候['求'] == '率':
            r_單, r = (單, 值)
            a, d = 單.split('/')
            if '總格們' in 候:
                tot, base = (sum((b.格[k]['值'] for k in 候['總格們'])), 需值[0])
                說 = f"All the {_複(a)} together: {' + '.join((_量說(b.格[k]['值'], k[1]) for k in 候['總格們']))} = {_量說(tot, a)}; shared by {_量說(base, d)}, each {d} gets {_數字串(tot)} ÷ {_數字串(base)} = {_量說(值, a)}."
                讀 = f'{P} has {_量說(tot, a)}. {P} shares them equally among {_量說(base, d)}. How many {_複(a)} does each {d} get?' if _維(d) not in _時長維 else f'{P} gets {_量說(tot, a)} in {_量說(base, d)}. How many {_複(a)} does {P} get per {d}?'
                return (說, _它們(讀), tot / base if base else 值)
            if '總值' in 候:
                tot, base = (候['總值'], b.格[候['群格']]['值'])
                說 = ' '.join(候['前步']) + f" {('The remaining' if '剩' in 候 else 'The')} {_量說(tot, a)} are shared equally by {_量說(base, d)}, so each {d} gets {_數字串(tot)} ÷ {_數字串(base)} = {_量說(值, a)}."
                讀 = f'{P} has {_量說(tot, a)}. {P} shares them equally among {_量說(base, d)}. How many {_複(a)} does each {d} get?'
                return (說, _它們(讀), tot / base if base else 值)
            tot, base = (b.格[候['總格']]['值'], 需值[0]) if '總格' in 候 else (需值[0], 需值[1])
        else:
            if '率們' in 候:
                r_單, r = (候.get('上位') or 候['率們'][0][1], sum((b.格[k]['值'] for k in 候['率們'])))
            else:
                rk = 候['率']
                r_單, r = (rk[1], b.格[rk]['值'])
            a, d = r_單.split('/')
            if 候['求'] == '總':
                tot, base = (值, 需值[0])
            else:
                tot, base = (需值[0], 值)
        if '率們' in 候 and 候.get('上位'):
            加 = ' + '.join((_量說(b.格[k]['值'], k[1].split('/')[0]) for k in 候['率們']))
            說 = f'Each {d} has {加} = {_量說(r, a)} and there are {_量說(base, d)}, so there are {_量說(tot, a)}.'
            讀 = f'{P} has {_量說(base, d)}. Each {d} has {_量說(r, a)}. How many {_複(a)} does {P} have?'
            return (說, 讀, tot)
        if '率們' in 候:
            加 = ' + '.join((_量說(b.格[k]['值'], a) for k in 候['率們']))
            說 = f'Each {d} costs {加} = {_量說(r, a)} and {P} has {_量說(base, d)}, so it comes to {_量說(tot, a)}.'
            讀 = f'{P} buys {_量說(base, d)}. Each {d} costs {_量說(r, a)}. How much money does {P} spend?' if a == 'dollar' else None
            return (說, 讀, tot)
        if _維(a) in _長度維 and _維(d) in _時長維:
            v = _動(b, 主) or 'travel'
            說 = f'{P} {v}s {_量說(r, a)} per {d} for {_量說(base, d)}, so {P} {v}s {_量說(tot, a)}.'
            讀 = f'{P} {v}s {_量說(r, a)} per {d} for {_量說(base, d)}. How many {_複(a)} does {P} {v}?'
            return (說, 讀, tot)
        if a == 'dollar':
            說 = f'Each {d} is ${_數字串(r)} and {P} has {_量說(base, d)}, so they are worth {_量說(tot, a)}.'
            讀 = f'{P} buys {_量說(base, d)}. Each {d} costs ${_數字串(r)}. How much money does {P} spend?'
            return (說, 讀, tot)
        說 = f'Each {d} has {_量說(r, a)} and there are {_量說(base, d)}, so there are {_量說(tot, a)}.'
        讀 = f'{P} has {_量說(base, d)}. Each {d} has {_量說(r, a)}. How many {_複(a)} does {P} have?'
        return (說, 讀, tot)
    if 名 == '同物共用':
        說 = f"{P} goes along the same {候['物']}, so {P} also covers {_量說(值, 單)}."
        return (說, None, 值)
    if 名 == '單位換算':
        說 = f"{_量說(需值[0], 候['需'][0][1])} is {_量說(值, 單)}."
        讀 = None
        return (說, 讀, 值)
    if 名 == '分段率乘':
        段們 = 候['段']
        a, d = 段們[0][0][1].split('/')
        v = _動(b, 主) or 'travel'
        句們 = [f"{P} {v}s {_量說(b.格[rk]['值'], a)} per {d} for {_量說(b.格[k]['值'], d)}." for rk, k in 段們] if _維(a) in _長度維 else [f"{P} gets {_量說(b.格[rk]['值'], a)} per {d} for {_量說(b.格[k]['值'], d)}." for rk, k in 段們]
        式 = ' + '.join((f"{_數字串(b.格[rk]['值'])} × {_數字串(b.格[k]['值'])}" for rk, k in 段們))
        說 = '. Then '.join((s[:-1] for s in 句們)) + f', so in total {式} = {_量說(值, a)}.'
        讀 = ' '.join(句們) + (f' How many {_複(a)} does {P} {v} in total?' if _維(a) in _長度維 else f' How many {_複(a)} does {P} get in total?')
        return (說, 讀, 值)
    if 名 == '分支合流':
        對 = 候['段']
        問期, 率期, 倍 = 候['期']
        支 = [f"{_量說(b.格[k]['值'], k[1])} × {_量說(b.格[rk]['值'], 單)} each = {_量說(b.格[rk]['值'] * b.格[k]['值'], 單)}" for rk, k in 對]
        小 = sum((b.格[rk]['值'] * b.格[k]['值'] for rk, k in 對))
        說 = 'Each kind separately: ' + '; '.join(支) + f'. Together that is {_量說(小, 單)}'
        說 += f' per {率期}, and a {問期} has {_數字串(倍)} {(_複(率期) if 倍 != 1 else 率期)}, so {_數字串(倍)} × {_數字串(小)} = {_量說(值, 單)}.' if 倍 != 1 else '.'
        if 單 == 'dollar':
            讀 = ' '.join((f"{P} buys {_量說(b.格[k]['值'], k[1])}. Each {k[1]} costs {_量說(b.格[rk]['值'], 單)}." for rk, k in 對)) + f' How much money does {P} spend?'
        else:
            讀 = ' '.join((f"{P} has {_量說(b.格[k]['值'], k[1])}. Each {k[1]} has {_量說(b.格[rk]['值'], 單)}." for rk, k in 對)) + f' How many {_複(單)} are there in total?'
        return (說, 讀, 小)
    if 名 == '各人合計':
        人們 = 候['人們']
        說 = 'Adding everyone: ' + ' + '.join((f'{p} {_量說(x, 單)}' for p, x in zip(人們, 需值))) + f' = {_量說(值, 單)} in total.'
        讀 = f'{人們[0]} has {_量說(需值[0], 單)}. ' + ' '.join((f'{p} has {_量說(x, 單)}.' for p, x in zip(人們[1:], 需值[1:]))) + f' How many {_複(單)} do they have in total?'
        return (說, 讀, 值)
    if 名 in ('合計', '同動合計'):
        部 = [b.格[k]['值'] for k in 候['需格']]
        說 = f"Adding {' and '.join((_量說(x, 單) for x in 部))} gives {_量說(值, 單)} in total."
        讀 = f'{P} has {_量說(部[0], 單)}. ' + ' '.join((f'{P} gets {_量說(x, 單)} more.' for x in 部[1:])) + f' How many {_複(單)} does {P} have now?'
        主們 = [k[0] for k in 候['需格']]
        if 主 == '*' and len(set(主們)) == len(主們) >= 2 and all((p != '*' and (not str(p).startswith('片語:')) for p in 主們)) and _四開('思考迴圈_句首主詞'):
            讀 = ' '.join((f'{p} has {_量說(x, 單)}.' for p, x in zip(主們, 部))) + f' How many {_複(單)} do they have in total?'
        return (說, 讀, 值)
    if 名 == '組成差':
        總 = b.格[候['需格'][0]]['值']
        他 = [(k[0], b.格[k]['值']) for k in 候['需格'][1:]]
        說 = f"Out of {_量說(總, 單)} in total, {', '.join((f'{p} has {_量說(v, 單)}' for p, v in 他))}, so {P} has {_量說(值, 單)}."
        讀 = f'{P} had {_量說(總, 單)}. {P} gave away {_量說(sum((v for _, v in 他)), 單)}. How many {_複(單)} does {P} have left?'
        return (說, 讀, 值)
    if 名 == '面積':
        k1, k2, u = 候['邊']
        說 = f"The {_量說(b.格[k1]['值'], u)} by {_量說(b.格[k2]['值'], u)} space is a rectangle, so its area is {_數字串(b.格[k1]['值'])} × {_數字串(b.格[k2]['值'])} = {_量說(值, 單)}."
        讀 = f"A rectangle is {_量說(b.格[k1]['值'], u)} long and {_量說(b.格[k2]['值'], u)} wide. What is its area in {_複(單)}?" if 單 == f'square {u}' else None
        return (說, 讀, 值)
    if 名 == '常識每件':
        項 = 候['每件']
        每 = '; '.join((f'each {k[1]} has {_量說(v, 單)}' for k, v in 項))
        式 = ' + '.join((_數字串(b.格[k]['值']) + ' × ' + _數字串(v) for k, v in 項))
        說 = f'By common sense {每}, so {式} = {_量說(值, 單)}.'
        k, v = 項[0]
        讀 = f"{P} has {_量說(b.格[k]['值'], k[1])}. Each {k[1]} has {_量說(v, 單)}. How many {_複(單)} are there?" if len(項) == 1 else None
        return (說, 讀, 值)
    if 名 == '周長':
        形, n, 向 = 候['形']
        if 向 == '邊':
            說 = f"A {形} has {_數字串(n)} equal sides, so each side is {_量說(需值[0] if 需值 else b.格[候['需格'][0]]['值'], 單)} ÷ {_數字串(n)} = {_量說(值, 單)}."
        else:
            說 = f"A {形} has {_數字串(n)} equal sides, so the perimeter is {_數字串(n)} × {_量說(b.格[候['需格'][0]]['值'], 單)} = {_量說(值, 單)}."
        return (說, None, 值)
    if 名.startswith('比較') and 候['關']['種'] == '倍差':
        rel, u = (候['關'], 候['單'])
        k, c = (rel['k'], rel['c'])
        a值 = 值 if 候['向'] == '正' else 需值[0]
        b值 = 需值[0] if 候['向'] == '正' else 值
        倍字 = 'twice' if k == 2 else 'half' if k == F(1, 2) else f'{_數字串(k)} times'
        關句 = f"{rel['a']} has {_數字串(abs(c))} {('more' if c > 0 else 'fewer')} {_複(u)} than {倍字} as many as {rel['b']}"
        if 候['向'] == '正':
            說 = f"{關句}: {_數字串(k)} × {_數字串(b值)} {('+' if c > 0 else '−')} {_數字串(abs(c))} = {_量說(a值, u)}."
        else:
            說 = f"{關句}, so {rel['b']} has ({_數字串(a值)} {('−' if c > 0 else '+')} {_數字串(abs(c))}) ÷ {_數字串(k)} = {_量說(b值, u)}."
        讀 = f"{rel['b']} has {_量說(b值, u)}. {關句}. How many {_複(u)} does {rel['a']} have?" if '/' not in u else None
        return (說, 讀, a值)
    if 名.startswith('比較'):
        rel, u = (候['關'], 候['單'])
        他 = rel['b'] if 候['向'] == '正' else rel['a']
        if rel['種'] == '倍' and rel.get('時'):
            t, k = (rel['時'], rel['k'])
            tb = rel.get('時b', t)
            a值 = 值 if 候['向'] == '正' else 需值[0]
            b值 = 需值[0] if 候['向'] == '正' else 值
            when = f"in {_量說(t, 'year')}" if t > 0 else f"{_量說(-t, 'year')} ago"
            右 = f"({_數字串(b值)} {('+' if tb > 0 else '−')} {_數字串(abs(tb))})" if tb else f'{_數字串(b值)} (now)'
            說 = f"{when} {rel['a']} is {_數字串(k)} times as old as {rel['b']}{('' if tb else ' is now')}: {_數字串(a值)} {('+' if t > 0 else '−')} {_數字串(abs(t))} = {_數字串(k)} × {右}, so {(P if 候['向'] == '正' else rel['b'])} is {_數字串(值)} now."
            return (說[0].upper() + 說[1:], None, a值)
        if rel['種'] == '倍':
            if 候['向'] == '正':
                說 = f"{rel['a']} has {_數字串(rel['k'])} times what {rel['b']} has: {_數字串(rel['k'])} × {_量說(需值[0], u)} = {_量說(值, u)}."
            else:
                說 = f"{rel['a']} has {_數字串(rel['k'])} times what {rel['b']} has, so {rel['b']} has {_量說(需值[0], u)} ÷ {_數字串(rel['k'])} = {_量說(值, u)}."
            a值 = 值 if 候['向'] == '正' else 需值[0]
            b值 = 需值[0] if 候['向'] == '正' else 值
            if '/' in u:
                讀 = None
            elif u == 'age':
                讀 = f"{rel['b']} is {_數字串(b值)} years old. {rel['a']} is {_數字串(rel['k'])} times as old as {rel['b']}. How old is {rel['a']}?"
            else:
                讀 = f"{rel['b']} has {_量說(b值, u)}. {rel['a']} has {_數字串(rel['k'])} times as many {_複(u)} as {rel['b']}. How many {_複(u)} does {rel['a']} have?"
            return (說, 讀, a值)
        c = rel['c']
        a值 = 值 if 候['向'] == '正' else 需值[0]
        b值 = 需值[0] if 候['向'] == '正' else 值
        if u == 'age':
            說 = f"{rel['a']} is {_量說(abs(c), 'year')} {('older' if c > 0 else 'younger')} than {rel['b']} (the gap never changes), so {(P if 候['向'] == '正' else rel['b'])} is {_數字串(值)} now."
            讀 = f"{rel['b']} is {_數字串(b值)} years old. {rel['a']} is {_量說(abs(c), 'year')} {('older' if c > 0 else 'younger')} than {rel['b']}. How old is {rel['a']}?"
            return (說, 讀, a值)
        說 = f"{rel['a']} has {_量說(abs(c), u)} {('more' if c > 0 else 'fewer')} than {rel['b']}, so {P} has {_量說(值, u)}."
        讀 = f"{rel['b']} has {_量說(b值, u)}. {rel['a']} has {_量說(abs(c), u)} {('more' if c > 0 else 'fewer')} than {rel['b']}. How many {_複(u)} does {rel['a']} have?" if '/' not in u else None
        return (說, 讀, a值)
    if 名 == '平均反推':
        g = b.均[候['均']]
        tot = g['值'] * 候['筆']
        他 = [b.格[k]['值'] for k in 候['他']]
        mo = re.search('\\bthe ' + _序詞 + '(?: [a-z]+)?', b.問文, re.I)
        誰 = mo.group(0) if mo else P if 主 != '*' and (not 主.startswith('片語:')) else 'the missing one'
        說 = f"The average is {_量說(g['值'], 單)} over {_數字串(候['筆'])}, so together they make {_數字串(g['值'])} × {_數字串(候['筆'])} = {_量說(tot, 單)}; the others have {' + '.join((_數字串(x) for x in 他))} = {_量說(sum(他), 單)}, so {誰} has {_量說(tot, 單)} − {_量說(sum(他), 單)} = {_量說(值, 單)}."
        讀 = f'{P} needs {_量說(tot, 單)}. {P} has {_量說(sum(他), 單)}. How many more {_複(單)} does {P} need?'
        return (說, _它們(讀), 值)
    if 名 == '組成剩類':
        return (' '.join(候['說們']), None, 值)
    if 名 == '上位合計':
        部 = 候['需格']
        說 = f"{', '.join((_複(k[1]) for k in 部))} are all {_複(單)}, so {P} has {' + '.join((_量說(b.格[k]['值'], k[1]) for k in 部))} = {_量說(值, 單)}."
        說 += ' (' + '; '.join((f'{k[1]}: {v}' for k, v in 候['依'].items())) + ')'
        return (說, None, 值)
    if 名 == '百分比':
        return 百分.說百分比(b, 候, 值)
    if 名 == '價目合計':
        return 價目.說(b, 候, 值, P)
    if 名 == '聯立':
        說 = f"Putting the {候['方程數']} facts about {_複(單)} together as equations, {P} has {_量說(值, 單)}."
        return (說, None, 值)
    return (f'{P} has {_量說(值, 單)}.', None, 值)

def _它們(s):
    if not s:
        return s
    s = s.replace('They has ', 'They have ').replace('does They ', 'do they ').replace('They buys ', 'They buy ')
    return re.sub('\\bThey (\\w+?)s\\b(?= )', lambda m: 'They ' + m.group(1) if m.group(1) not in ('ha', 'i', 'wa') else m.group(0), s)

def 讀回_英文讀解(題):
    try:
        import 英文讀解 as ER
        r = ER.解(題)
        return F(r['value']) if r.get('status') == 'ok' else None
    except Exception:
        return None

def _取整(b, 名, 目, 值):
    if not 名.startswith('率乘·求底') or 目 != b.目標:
        return None
    q = b.問文.lower()
    if re.search('\\b(?:needs?|needed|required?|at least|minimum)\\b', q):
        v = F(math.ceil(值))
        return (v, f'A part of a {目[1]} still takes a whole {目[1]}, so round up to {_數字串(v)}.')
    if re.search('\\b(?:full|complete|whole)\\b|\\bcan (?:\\w+ )?(?:make|fill|buy|afford|get|pack|serve|sew|bake)\\b', q):
        v = F(math.floor(值))
        return (v, f'Only whole {_複(目[1])} count, so round down to {_數字串(v)}.')
    return None

class _想:

    def __init__(self, b, 讀回, 深=6):
        self.b, self.讀回, self.深 = (b, 讀回, 深)
        self.步, self.工具, self.讀回帳, self.缺 = ([], [], [], [])
        self.用 = set()
        self.試 = 0
        self.見 = set()
        self.重複 = []
        self.花 = []
        self.鏈 = []
        self.解 = {}

    def 值(self, 主, 單):
        有 = self.b.有(主, 單)
        if any((x[1].get('被取代') for x in 有)):
            原 = bool(百分.問原樣.search(self.b.問文))
            有 = [x for x in 有 if bool(x[1].get('被取代')) == 原] or 有
        if len(有) == 2 and 百分.開():
            有 = 百分.子集(self.b, 有)
        if 主 != '*':
            有 = [x for x in 有 if x[0][0] == 主] or [x for x in 有 if not x[1].get('合計')]
        if len(有) == 1:
            return (有[0][0], 有[0][1]['值'])
        return (None, None)

    def 求(self, 目, 層=0, 路=()):
        k, v = self.值(*目)
        if k is not None and 層 == 0 and (k == getattr(self, '跳頂', None)):
            k = None
        if k is not None:
            if self.b.格[k]['來源'] == '題':
                self.用.add(k)
            self.解[目] = k
            return v
        if 層 >= self.深 or 目 in 路 or self.試 > 400:
            return None
        狀 = (目, frozenset(self.b.格))
        if 狀 in self.見:
            self.重複.append(目)
            return None
        self.見.add(狀)
        起試, 起秒 = (self.試, time.perf_counter())
        for t in 工具表:
            for 候 in list(t.函式(self.b, 目)):
                self.試 += 1
                單 = 候.get('單') if t.名.startswith('率乘·求率') else 目[1]
                需值 = []
                ok = True
                for 需 in 候['需']:
                    x = self.求(需, 層 + 1, 路 + (目,))
                    if x is None:
                        ok = False
                        self.缺.append((層 + 1, 需, t.名))
                        break
                    需值.append(x)
                if not ok:
                    continue
                for k in 候.get('需格', ()):
                    self.用.add(k)
                for k in 候.get('另用', ()):
                    self.用.add(k)
                if '率' in 候:
                    self.用.add(候['率'])
                if '均' in 候:
                    self.用.add(('均', 候['均']))
                for rel in ([候['關']] if '關' in 候 else []) + list(候.get('關們', ())):
                    self.用.add(('關', id(rel)))
                try:
                    值 = 候['算'](需值)
                except (ZeroDivisionError, TypeError):
                    值 = None
                if 值 is None:
                    continue
                單 = 單 or 目[1]
                整說, 原值 = (None, 值)
                if 單 not in ('速', '長', '時', 'percent') and all((_維(x) is None for x in 單.split('/'))) and (F(值).denominator != 1):
                    整 = _取整(self.b, t.名, 目, 值)
                    if 整 is None:
                        self.讀回帳.append({'句': f'{_量說(值, 單)} is not a whole number of {_複(單)}', '讀回題': None, '判': '可數非整數，不採用'})
                        continue
                    值, 整說 = 整
                if 單 in ('速', '長', '時'):
                    單 = 候.get('單') or 單
                說, 讀題, 應 = _說(self.b, t.名, 目[0], 單, 原值, 候, 需值)
                if 整說:
                    說 = f'{說} {整說}'
                說, 讀題 = (_它們(說), _它們(讀題))
                讀判 = '未讀回'
                if 讀題 and self.讀回:
                    got = self.讀回(讀題)
                    讀判 = '讀不出' if got is None else '一致' if F(got) == F(應) else f'不一致（讀回 {got}）'
                self.讀回帳.append({'句': 說, '讀回題': 讀題, '判': 讀判})
                if 讀判.startswith('不一致'):
                    continue
                新k = (目[0], 單, f'步{len(self.步) + 1}')
                self.b.格[新k] = {'值': F(值), '來源': t.名, '句': None, '合計': False}
                self.鏈.append({'工具': t.名, '目': 目, '單': 單, '需': list(候['需']), '需值': list(需值), '需格': list(候.get('需格', ())), '需鍵': [self.解.get(tuple(n)) for n in 候['需']], '值': F(值), '新k': 新k, '候': 候})
                self.解[目] = 新k
                self.步.append(說)
                self.工具.append(t.名)
                self.花.append({'工具': t.名, '試': self.試 - 起試, '秒': round(time.perf_counter() - 起秒, 4), '成本': t.成本})
                return F(值)
        return None
_取得動 = '(?:buys?|bought|purchases?|purchased|gets?|got|orders?|ordered|picks? up|picked up|makes?|made|bakes?|baked|brings?|brought|knits?|knitted|sews?|sewed)'

def _代人買錯帳(b):
    if not _四開('思考迴圈_代人買'):
        return None
    全 = getattr(b, '全文', '') or ''
    for s in 題文正規.切句(全):
        if not re.search('\\b' + _取得動 + '\\b', s, re.I):
            continue
        for m in re.finditer('(?<![\\w.$])(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) for (?:(?:his|her|their|my|our|the) )?(?:(?:Aunt|Uncle|Grandma|Grandpa|Mr\\.?|Mrs\\.?|Ms\\.?|Dr\\.?|Cousin) )?(?P<p>[A-Z][a-z]+|' + _親屬 + ')\\b', s):
            if not re.search('\\b' + _取得動 + '\\b', s[:m.start()], re.I):
                continue
            受 = m.group('p').lower()
            for d in b.數:
                if d.get('字') == m.group('n') and '格' in d:
                    主 = str(d['格'][0]).lower()
                    if 主 != 受 and (not 主.endswith(' ' + 受)):
                        return f"〔代人買〕{m.group('n')} {m.group('x')} 是買給 {m.group('p')} 的，讀格記到 {d['格'][0]} 的帳上；讀不準，讓位"
    return None

def _事件量沒寫(q):
    if not _四開('思考迴圈_事件量沒寫'):
        return None
    import 思考迴圈_目標 as _G
    本 = 題文正規.切句(q.strip(), '舊問句前')[0] if q.strip().endswith('?') else q
    for 子 in re.split('[.;,]|\\b(?:and then|and|then|but)\\b', 本):
        if re.search('\\b(?:some|several|a few|a couple of|a number of|a bunch of)\\b', 子, re.I) and (not re.search('\\d', 子)) and _G._動樣.search(子) and (not re.search('\\b(?:some of (?:them|it)|some time|sometimes)\\b', 子, re.I)):
            m = _G._動樣.search(子)
            if m.group('出') or m.group('入'):
                return f'〔事件量沒寫〕「{子.strip()[:50]}」這筆進出沒有數，帳排不出'
    問 = q.strip()[len(本):] if q.strip().endswith('?') else ''
    if re.search('\\bby how (?:many|much)\\b|\\bhow (?:many|much) (?:[a-z]+ )?(?:more|fewer|less|short|over|under)\\b', 問, re.I):
        for 子 in re.split('[.;,]|\\b(?:and then|and|then|but|yet)\\b', 本):
            if re.search('\\b(?:fell|fall|falls|falling|came|was|were) short of\\b|\\bexceed(?:ed|s)?\\b|\\bsurpass(?:ed|es)?\\b|\\bwent over\\b', 子, re.I) and (not re.search('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[a-z]+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)\\b', 子, re.I)):
                return f'〔事件量沒寫〕「{子.strip()[:50]}」差多少沒有數'
    return None

def _上限當存量(q, b):
    if not _四開('思考迴圈_上限數'):
        return None
    try:
        from 英文讀解 import _上限數
    except Exception:
        return None
    for d in b.數:
        if '格' not in d:
            continue
        k = d['格']
        if '/' in str(k[1]):
            continue
        if k[1] == 'age' and b.格.get(k, {}).get('合計'):
            continue
        try:
            v = b.格[k]['值']
        except (KeyError, TypeError):
            continue
        try:
            if _上限數(q, v):
                return f"〔上限數〕{d.get('字')} 是上限／容量（at most／can hold／up to …），不是存量；讀不準，讓位"
        except Exception:
            continue
    return None
_狀態詞 = '(?:damaged|broken|defective|cracked|chipped|rotten|spoiled|spoilt|torn|faulty|dented|bruised|leaking|expired|moldy|stale|burnt|burned)'
_狀態問 = re.compile('\\b(?:un(?:damaged|broken|cracked|spoiled|torn|opened|used|sold)|not (?:' + _狀態詞 + ')|(?:good|usable|intact|working|fresh|whole|perfect)\\b)', re.I)

def _狀態子集加總(q, out):
    if not _四開('思考迴圈_狀態子集'):
        return None
    問 = 題文正規.切句(q)[-1]
    身 = q[:len(q) - len(問)]
    if not (_狀態問.search(問) and re.search('\\b' + _狀態詞 + '\\b', 身, re.I)):
        return None
    工 = '→'.join(out.get('工具') or [])
    if re.search('乘法鏈|合計|加總|時序帳|同動|上位|率總|附帶|各筆', 工) or any((re.search('\\b(?:altogether|in all|more|plus|total)\\b|\\+', str(s)) for s in out.get('步') or [])):
        return f'〔狀態子集〕所求是狀態子集（{_狀態問.search(問).group(0)}），題中另一狀態（{re.search(_狀態詞, 身, re.I).group(0)}）不能加進來；讀不準，讓位'
    return None

def 想(q, 讀回=None, 深=6):
    out = _想本(q, 讀回, 深)
    if out.get('答') is not None:
        因 = _狀態子集加總(q, out)
        if 因:
            out['候選答'], out['答'], out['拒因'] = (out['答'], None, 因)
    return out
末內部 = {}

def _想本(q, 讀回=None, 深=6):
    末內部.clear()
    末內部['題'] = q
    out = {'答': None, '步': [], '工具': [], '讀回': [], '卡': None, '拒因': ''}
    try:
        import 思考迴圈_方程 as _方
        x = _方.計畫對實際(q)
    except Exception:
        x = None
    if x:
        out.update(答=x['答'], 步=x['步'], 工具=x['工具'])
        末內部['積木'] = x
        return out
    if _四開('思考迴圈_實現性'):
        try:
            from 英文讀解_實現性 import 正規 as _實現正規
            x = _實現正規(q)
        except Exception:
            x = None
        if x:
            q = x[0]
    if _四開('思考迴圈_餘數'):
        import 思考迴圈_餘數 as 餘
        x = 餘.求(q)
        if x:
            out.update(答=x['答'], 步=x['步'], 工具=x['工具'])
            末內部['積木'] = x
            return out
    import 思考迴圈_流水 as 流
    x = 流.求(q)
    if x:
        out.update(答=x['答'], 步=x['步'], 工具=x['工具'])
        末內部['積木'] = x
        return out
    import 思考迴圈_分數 as 分
    import 思考迴圈_方程 as 方
    for f in (價目.求, 分.求, 方.求):
        try:
            x = f(q)
        except Exception:
            x = None
        if x:
            out.update(答=x['答'], 步=x['步'], 工具=x['工具'], 讀回=x.get('讀回') or [])
            末內部['積木'] = x
            return out
    try:
        b = 讀格(q)
    except Exception as e:
        out['拒因'] = f'讀格例外 {type(e).__name__}'
        return out
    out['格'] = {f'{k[0]}.{k[1]}@{k[2]}': _數字串(c['值']) for k, c in b.格.items()}
    out['目標'] = b.目標
    代 = _代人買錯帳(b) or _上限當存量(q, b) or _事件量沒寫(q)
    if 代:
        out['拒因'] = 代
        return out
    if not b.目標 or not b.目標[1]:
        out['拒因'] = '讀不出問句的目標格' + (f'（問句有變化詞 {b.問拒}，沒有對應工具）' if b.問拒 else '')
        return out
    if b.未讀:
        out['拒因'] = f"有數讀不進格：{'、'.join((s for _, s in b.未讀[:4]))}"
        return out
    起未知 = [w for w in b.起未知 if re.search(f'\\b{w}\\b', b.問文 or '')]
    if 起未知:
        out['拒因'] = f'所求者起量未知：{b.起未知[起未知[0]]}'
        return out
    if b.爭議:
        out['拒因'] = f'爭議題（兩種讀法）：{b.爭議}'
        return out
    否定待查 = None
    if b.否定:
        if _四開('思考迴圈_否定細'):
            否定待查 = getattr(b, '否定句', None)
        else:
            out['拒因'] = f'陳述有否定／排除（{b.否定}），這一版沒有排除工具'
            return out
    T = _想(b, 讀回, 深)
    末內部.update(題=q, b=b, T=T)
    if b.剩類 and _四開('思考迴圈_剩類') and (b.目標[1] == b.剩類['單']) and (not b.衍生):
        T.跳頂 = T.值(*b.目標)[0]
    if b.衍生 and b.衍生.get('種') == '年齡':
        v = 時點.求(T, b)
    elif b.衍生 and b.衍生.get('種') == '鐘差':
        v = 時點.求鐘差(T, b)
    elif b.衍生:
        v = G.求衍生(T, b)
    else:
        v = G.部分問(T, b)
    if v is None and (not b.衍生):
        v = T.求(b.目標)
        k0 = T.值(*b.目標)[0]
        if v is not None and (not T.步) and (not (k0 and b.格[k0].get('倍'))):
            v2 = G.反向求(T, b)
            if v2 is not None:
                v = v2
    倍說 = []
    待 = [k for k in T.用 if isinstance(k, tuple) and k in b.格 and b.格[k].get('倍')]
    while 待:
        k = 待.pop()
        kk, ak = b.格[k]['倍']
        if ak not in T.用:
            T.用.add(ak)
            if b.格[ak].get('倍'):
                待.append(ak)
        c = b.格[k].get('加') or F(0)
        if '附帶' in b.格[k]:
            倍說.insert(0, b.格[k]['附帶'])
        elif '百種' in b.格[k]:
            倍說.insert(0, 百分.說(b, k))
        elif c:
            倍說.insert(0, f"{_量說(abs(c), k[1])} {('more' if c > 0 else 'less')} than the earlier {_量說(b.格[ak]['值'], ak[1])} is {_數字串(b.格[ak]['值'])} {('+' if c > 0 else '−')} {_數字串(abs(c))} = {_量說(b.格[k]['值'], k[1])}.")
        else:
            倍說.insert(0, f"{_數字串(kk)} times the earlier {_量說(b.格[ak]['值'], ak[1])} is {_數字串(kk)} × {_數字串(b.格[ak]['值'])} = {_量說(b.格[k]['值'], k[1])}.")
    T.步 = list(getattr(b, '前說', []) or []) + 時點.時說們(b, T.用) + 倍說 + T.步
    所求 = getattr(b, '所求說', None)
    out.update(步=([f'The question asks for {_複(b.目標[1])} ({所求}).'] if 所求 else []) + T.步, 工具=T.工具, 讀回=T.讀回帳, 花=T.花, 試=T.試)
    if v is None:
        if T.重複 and (not T.缺):
            out['卡'] = f'同一目標同一份事實又出現（{T.重複[0][0]}.{T.重複[0][1]}），沒有新資訊可用'
        elif T.缺:
            層, 需, 名 = max(T.缺, key=lambda x: x[0])
            out['卡'] = f'卡在第 {層} 層：{名} 缺 {需[0]}.{需[1]}'
        else:
            out['卡'] = '第 1 步：沒有工具的產出＝目標格 ' + f'{b.目標[0]}.{b.目標[1]}'
        out['拒因'] = out['卡']
        return out
    題數 = [d for d in b.數 if '格' in d]
    沒用 = [d['字'] for d in 題數 if d['格'] not in T.用]
    關沒用 = [d['字'] for d in b.數 if '關' in d and ('關', id(b.關係[d['關']])) not in T.用]
    關沒用 += [d['字'] for d in b.數 if '均' in d and ('均', d['均']) not in T.用]
    if 沒用 or 關沒用:
        out['拒因'] = f"資訊守恆：題中的數沒用到 {'、'.join((沒用 + 關沒用)[:4])}"
        out['候選答'] = v
        return out
    if 否定待查 is not None and (not any((d.get('句') == 否定待查 and ('格' in d or '關' in d or '均' in d) for d in b.數))):
        out['拒因'] = f'陳述有否定／排除（{b.否定}），那句沒有數，排除的部分讀不出'
        out['候選答'] = v
        return out
    if not T.步:
        out['拒因'] = '目標格題目已給，沒走任何一步（不算思考出的答）'
        return out
    if F(v).denominator != 1 and all((F(b.格[d['格']]['值']).denominator == 1 for d in 題數)):
        out['拒因'] = f'答 {_數字串(v)} 不是整數、題中數都是整數（可能要取整，這一版沒有取整工具）'
        out['候選答'] = v
        return out
    out['答'] = v
    return out

def 通報可進(r):
    return r.get('欄') == '通報' and _四開('思考迴圈_通報重想') and ('資訊丟失' in str(r.get('拒因') or ''))

def 掛(q, r, 讀回=None):
    if not 開() or not (r.get('欄') == '拒' or 通報可進(r)):
        return r
    import 思考迴圈_方程 as _方程
    import 思考迴圈_題面 as _題面
    _方程._拒記.clear()
    q = _題面.正規(q)
    if os.environ.get('思考迴圈_指揮', '1') not in ('0', 'false', 'False'):
        import 思考迴圈_指揮 as _指揮
        x = _指揮.解(q, 讀回=讀回 or 讀回_英文讀解)
    else:
        x = 想(q, 讀回=讀回 or 讀回_英文讀解)
    if x['答'] is None:
        r.setdefault('步驟', []).append(f"［思考迴圈］沒解出：{x['拒因']}")
        卡 = _方程.拒因們()
        if 時點.年齡題(q) and x.get('拒因'):
            卡['年齡線'] = x['拒因']
        if not 卡:
            卡 = {'沒卡接手': '進場了，沒有一張卡認出題型（派工線索沒對上）'}
        if 卡 and os.environ.get('思考迴圈_拒因可見', '1') != '0':
            r['拒因'] = (str(r.get('拒因') or '') + '；' + '；'.join((f'思考迴圈·{k}：{v}' for k, v in 卡.items()))).lstrip('；')
        return r
    if os.environ.get('思考迴圈_讀回嚴格', '1') != '0' and any((d['判'] != '一致' for d in x['讀回'] if d['讀回題'])):
        r.setdefault('步驟', []).append('［思考迴圈］有一步讀回不是一致，不採用')
        return r
    欄 = os.environ.get('思考迴圈_欄', '主')
    v = x['答']
    表 = 原拼寫表(q)
    群 = _they指向(讀格(q), q) if re.search('\\b(?:they|their)\\b', q, re.I) else None
    步 = ['［思考迴圈］手段目的分析（工具：' + '→'.join(x['工具']) + '）'] + [f'  {照原文(_群說(s, 群, None), 表)}' for s in x['步']]
    if x.get('來源'):
        r['思考迴圈來源'] = x['來源']
    if 欄 == '主':
        r.update(欄='主', 路='思考迴圈', 答=v)
        r['步驟'] = list(r.get('步驟') or []) + 步
        r.setdefault('標記', []).append('【思考迴圈】')
    else:
        r['通報答'] = v
        r.setdefault('步驟', []).extend(步)
    return r

def 逐句標示(q, r, 過程):

    def 舊標(s):
        return '❌' if '【丟失】' in s or '沒答' in s or '讀不出' in s else '⚠️' if '【推測】' in s or '【缺常識】' in s or '【預設】' in s else '✅'
    表 = 原拼寫表(q)
    接手 = r.get('路') == '思考迴圈' and r.get('欄') == '主' and (r.get('答') is not None)
    if not 接手:
        return [(舊標(str(s)), 照原文(str(s), 表)) for s in 過程]
    try:
        b = 讀格(q)
        x = 想(q, 讀回=None)
    except Exception:
        b, x = (None, {'步': []})
    群 = _they指向(b, q) if b is not None else None
    out = [('🧭', '作答路（思考迴圈）：' + _作答鏈(b, x, 群, 表))]
    for s in x.get('步', []):
        out.append(('✅', 照原文(_群說(s, 群, b), 表)))
    out.append(('🩺', '診斷（主讀法那一段，不影響上面的答案）：'))
    for s in 過程:
        s = str(s)
        m = re.match('【丟失】第 (\\d+) 句讀不出[^：]*：(.+)$', s)
        if m:
            out.append(('  ↪', f'主讀法第 {m.group(1)} 句讀不出 → 思考迴圈讀成：{照原文(m.group(2).strip(), 表)} → {照原文(_句讀法(b, m.group(2).strip()), 表)}'))
        elif s.startswith('沒答'):
            out.append(('  ↪', f"主讀法拒→思考迴圈接手（主讀法卡在：{照原文(s.split('：', 1)[-1], 表)}）"))
        elif '【推測】問句的 they' in s and 群:
            out.append(('  ↪', f"問句的 they＝{群[0]}（同句並列／前文的人：{'、'.join(群[1])}）；主讀法原本推成一個人，不採用"))
        else:
            out.append(('  ' + 舊標(s), 照原文(s, 表)))
    return out

def 原拼寫表(q):
    表 = {}
    for m in re.finditer("\\b([A-Z][A-Za-z'’\\-]*[a-z][A-Za-z\\-]*)\\b", q or ''):
        w = m.group(1)
        if w in _非名 and w not in ('May', 'Will', 'Mark', 'Bill', 'Grant', 'Rose', 'Jack', 'Sue'):
            continue
        表.setdefault(w.lower(), w)
    return 表

def 照原文(s, 表):
    if not 表 or not s:
        return s
    return re.sub("(?<![\\w$])([a-z][a-z'’\\-]*)(?![\\w])", lambda m: 表.get(m.group(1), m.group(1)), s)
_親屬 = '(?:mother|father|mom|dad|brother|sister|son|daughter|grandmother|grandfather|grandma|grandpa|uncle|aunt|cousin|wife|husband|friend|friends|parents|kids|children)'

def 親名(w):
    return w[:1].upper() + w[1:].lower()

def _they指向(b, q):
    句們 = _切句(q)
    if not 句們 or not re.search('\\b(?:they|their|them|both)\\b', 句們[-1], re.I):
        return None
    們 = []
    for s in 句們[:-1]:
        m = re.match('\\s*([A-Z][a-z]+) and ((?:his|her|their) ' + _親屬 + '|[A-Z][a-z]+)\\b', s)
        if m:
            return (f'{m.group(1)} and {m.group(2)}', [m.group(1), m.group(2)])
        m = re.match('\\s*(?:(His|Her) (' + _親屬 + ')|([A-Z][a-z]+))\\b', s)
        m = m and type('M', (), {'group': lambda self, n, m=m: {1: m.group(3), 2: m.group(1), 3: m.group(2)}[n]})()
        if m:
            x = m.group(1) if m.group(1) and m.group(1) not in _非名 else f'{m.group(2).lower()} {m.group(3)}' if m.group(2) else None
            if x and x not in 們:
                們.append(x)
    if len(們) >= 2:
        return (' and '.join(們), 們)
    return None

def _群說(s, 群, b):
    if not 群:
        return s
    for p in 群[1][:1]:
        s = re.sub('\\b' + re.escape(p) + ' needs\\b', f'{群[0]} need', s)
        s = re.sub('\\balready has\\b', 'already have', s)
        s = re.sub('\\b' + re.escape(p) + ' still needs\\b', 'they still need', s)
    return s

def _作答鏈(b, x, 群, 表):
    if b is None:
        return '（見下面各步）'
    節 = []
    for i in sorted(b.句文):
        for k, c in sorted(((k, c) for k, c in b.格.items() if c.get('句') == i and c.get('來源') == '題'), key=lambda kc: kc[1].get('位', 0)):
            句 = re.sub('\\s*[.!]$', '', b.句文[i]).strip()
            if c.get('倍'):
                kk, ak = c['倍']
                節.append(f"{句}＝{_數字串(kk)} × {_量說(b.格[ak]['值'], ak[1])} = {_量說(c['值'], k[1])}")
            elif re.search('\\b(?:needs?|wants?|costs?|goal)\\b', c.get('片', '')) and c.get('向') is None:
                節.append(f"{句}（要 {_量說(c['值'], k[1])}）")
            else:
                節.append(句 if _量說(c['值'], k[1]).replace(' ', '') in 句.replace(' ', '') else f"{句}（{_量說(c['值'], k[1])}）")
    for s in x.get('步', []):
        m = re.search('needs? (.+?) and already ha(?:s|ve) (.+?), so .*? still needs? (.+?)\\.$', s)
        if m:
            誰 = 群[0] if 群 else '已有'
            節.append(f'{誰} 合計 {m.group(2)}')
            節.append(f'還差 {m.group(3)}')
        elif not re.search('\\btimes the earlier\\b|^\\d[\\d.,/]* dozen is', s):
            節.append(s.rstrip('.'))
    return 照原文(' → '.join(節), 表)

def _句讀法(b, 句):
    沒 = '思考迴圈另外讀進（見思考迴圈步驟）'
    if b is None:
        return 沒
    key = re.sub('\\W+', ' ', 句.lower()).strip()[:30]
    句號 = [i for i, t in b.句文.items() if key and key in re.sub('\\W+', ' ', str(t).lower())]
    if not 句號:
        return 沒
    i = 句號[0]
    說們 = []
    for k, c in b.格.items():
        if c.get('句') != i or c.get('來源') != '題':
            continue
        if c.get('百種'):
            說們.append(百分.說(b, k).rstrip('.'))
        elif c.get('倍'):
            kk, ak = c['倍']
            說們.append(f"{_數字串(kk)} × {_數字串(b.格[ak]['值'])} = {_量說(c['值'], k[1])}")
        else:
            說們.append(f"讀成 {_量說(c['值'], k[1])}")
    for rel in b.關係:
        if rel.get('句') == i:
            說們.append(f"{rel['a']} 和 {rel['b']} 的比較（{('×' + _數字串(rel['k']) if rel['種'] == '倍' else ('+' if rel['c'] > 0 else '') + _數字串(rel['c']))}）")
    return '；'.join(說們) or 沒

def _印(x):
    print('目標：', x.get('目標'))
    print('格：', x.get('格'))
    print('工具：', '→'.join(x['工具']))
    for s in x['步']:
        print(f'  {s}')
    for d in x['讀回']:
        print(f"  讀回 {d['判']}：{d['讀回題']}")
    print('答：', x['答'], '｜', x['拒因'])
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == '列工具':
        print('\n'.join(列工具()))
    elif a[0] == '想':
        讀回 = None if '--不讀回' in a else 讀回_英文讀解
        _印(想(a[1], 讀回=讀回))
