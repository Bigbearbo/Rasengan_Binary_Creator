# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt, prod
from pathlib import Path
import 數詞
import 螺旋語 as 語
from 事實種類 import 題目沒說
from .傳行 import 清憑
我 = '符合條件的數'
_最多試 = 100000

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(None)
def _式們(類: str) -> tuple:
    位名 = '|'.join(sorted(數詞.位名, key=len, reverse=True))
    return tuple(((項, re.compile(f"(?:(?<=\\s)|^){式.replace('@', 位名)}(?=\\s|,|$)")) for 項, 式 in 字表()[類]))

def 問的是號碼(問: str) -> bool:
    return bool(re.search(字表()['問號碼'], re.sub('(?i)^what (?:fraction|part|percent|percentage) of (?:the|these|those)', 'how many', 問).rstrip('?').lower()))

def _換成串(句: str, 底: list) -> tuple:
    數們 = sorted(((int(d['位']), d['原字'], F(d['值'])) for d in 語.取欄(底, '數') if d['位'] and d['值'].replace('/', '').isdigit() and (d['原字'].lower() not in ('a', 'an', 'one', 'twice', 'half', 'both', 'double', 'none', 'no'))))
    串, 尾, 值, 位 = ('', 0, [], [])
    for 起, 字, v in 數們:
        if 起 < 尾:
            continue
        串, 尾 = (串 + 句[尾:起] + '#' + (' dollars' if 字[:1] == '$' and 'nearest' in 句 else ''), 起 + len(字))
        值.append(v)
        位.append(起)
    串 = (串 + 句[尾:]).replace('"', '').replace('“', '').replace('”', '')
    串 = re.sub('(?i) (?:also|itself|marching|(?<!all )together)(?=[ .,?])', '', 串)
    串 = re.sub('(?i)\\b(the number of [a-z]+) (?:she|he|they|it|we|i|you) [a-z]+ (?=is |was )', '\\1 ', 串)
    串 = re.sub('(?i)^together,? (?=there |they )', 'all together ', 串)
    串 = re.sub('(?i)^(?:so |can you |could you |please )+', '', 串)
    串 = re.sub("(?i)\\b(the (?:[a-z]{3,}er|[a-z]{3,}est|first|last|middle)) (?:[a-z]+'s age|[a-z]+ number)\\b", '\\1 number', 串)
    for 式 in 字表()['就是它']:
        串 = re.sub(f'(?i)(?<!\\bone )(?<!\\btwo )(?<!# )\\b{式}\\b', 'it', 串)
    串 = re.sub('(?i)\\b(digits?) of (?:the|this|that|my|his|her) (?:original |exact )?number(?= is | are )', '\\1', 串)
    串 = re.sub('(?i)\\bsuccessive (?=(?:[a-z]+ ){0,2}(?:numbers|integers)\\b)', 'consecutive ', 串)
    return (' '.join(串.lower().rstrip('.?!').replace(',', ' , ').split()).replace(' ,', ','), 值, 位)

class _讀者:

    def __init__(self, 串: str, 值: list, 位: list):
        self.串, self.原串, self.值, self.位 = (串, 串, 值, 位)
        self.號 = [m.start() for m in re.finditer('#', 串)]
        self.行, self.誰們, self.組名 = ([], [], '')

    def 分開問句(self) -> tuple:
        m = re.search('(?:^|, |; |: )(?:so )?(?:at (?:least|most) )?(?:what|which|how|find)\\b.*$', self.串)
        起 = m.start() if m else 0 if self.串.split(' ', 1)[0] in _命令() else len(self.串)
        return (self.串[:起], re.sub('^(?:so )', '', self.串[起:].lstrip(',;: ')))

    def 寫(self, 項, 甲='', 乙='', 丙='', 名='', 誰=None, 用=(), 起=0):
        self.行.append(((起, 誰), 語.行('符合', 項, 甲, 乙, 丙, '?' if 誰 is None else 誰, 名, ' '.join((str(self.值[i]) for i in 用)), ' '.join((str(self.位[i]) for i in 用)))))

    def 寫好(self, 問起=None) -> list:
        出 = []
        for (起, 誰), 行 in sorted(self.行, key=lambda x: x[0][0]):
            if 誰 is None:
                前 = max((x for x in self.誰們 if x[0] <= 起), default=(0, 0, ''))
                行 = 行.replace('｜?｜', f"｜{('' if 問起 is not None and 前[0] >= 問起 and (前[2] in ('大', '小', '中')) else 前[2])}｜", 1)
            出.append(行)
        return 出

    def 配(self, 類: str, 做) -> None:
        for 項, 式 in _式們(類):
            while (m := 式.search(self.串)):
                用 = [i for i, p in enumerate(self.號) if m.start() <= p < m.end()]
                做(項, m, [self.值[i] for i in 用], 用)
                self.串 = self.串[:m.start()] + '~' * (m.end() - m.start()) + self.串[m.end():]

def _幾倍(字: str, 值: list) -> tuple:
    return (F(數詞.倍數詞[字]), 值) if 字 in 數詞.倍數詞 else (值[0], 值[1:])

def _配全部(r: _讀者) -> None:
    位名 = 數詞.位名

    def 編號(項, m, v, 用):
        幾, 到 = (v[:-2], v[-1] - v[-2] + 1)
        r.寫('編號' if not 幾 or 幾[0] == 到 else '沒讀', *v[-2:], 名=' '.join(_字們(m[1].replace('#', ' '))), 誰='', 用=用, 起=m.start())
        return True

    def 群(項, m, v, 用):
        if 項 in ('其中', '另外'):
            r.誰們.append((m.start(), m.end(), {'其中': '一個', '另外': '另一個'}[項]))
            return True
        字 = (m[1] or '').strip()
        r.寫('有幾個', v[0] if v else 2, 項, 字 if 項 == '連續' else '', 用=用, 起=m.start())
        if 項 != '連續' and (字 or 'primes' in m[0]):
            r.寫({'prime': '質數', 'even': '偶數', 'odd': '奇數'}[字 or 'prime'], 誰='都', 起=m.start())
        return True

    def 範圍(項, m, v, 用):
        if 項 == '夾中':
            r.寫('大於', v[0], 用=用[:1], 起=m.start())
            r.寫('小於', v[1], 用=用[1:2], 起=m.start())
        elif 項 == '含一頭':
            後 = v[2] == v[1]
            if not 後 and v[2] != v[0]:
                return False
            r.寫('介', v[0] - (not 後), v[1] + 後, 用=用, 起=m.start())
            r.寫('至多' if 後 else '至少', v[2], 用=用[2:], 起=m.start())
        else:
            r.寫(項, *v[:2], 用=用, 起=m.start())
        return True

    def 整除(項, m, v, 用):
        if 項 in ('任倍', '都不倍', '剛一倍', '倍但不'):
            r.寫(項, *v, 用=用, 起=m.start())
            return True
        for i, x in zip(用, v):
            r.寫(項, x, 用=[i], 起=m.start())
        return True

    def 餘(項, m, v, 用):
        r.寫('餘', *(v if 項 == '除餘' else (v[1], v[0])), 用=用, 起=m.start())
        return True

    def 樣(項, m, v, 用):
        r.寫(項, 起=m.start())
        return True

    def 位(項, m, v, 用):
        組 = [g for g in m.groups() if g is not None]
        寫 = lambda *格, **別: r.寫(*格, 起=m.start(), **別)
        if 項 in ('位和', '位積'):
            if len(v) > 1:
                寫('幾位', v[0], 用=用[:-1])
            寫(項, v[-1], 用=用[-1:])
        elif 項 == '幾位':
            寫(項, v[0], 用=用)
        elif 項 == '位都距':
            寫('位距', 0, v[-1], 1, 用=用[-1:])
        elif 項 == '位末':
            寫('位是', 0, v[0], 用=用)
        elif 項 == '位是' and len(v) == 2:
            寫('幾位', v[0], 用=用[:1])
            寫(項, 位名[組[0]], v[1], 用=用[1:])
        elif 項 == '位是':
            寫(項, 位名[組[0]], v[0], 用=用)
        elif 項 in ('位減', '位減反'):
            減, 被減 = (組[0], 組[1]) if 項 == '位減' else (組[1], 組[0])
            寫('位差', 位名[被減], v[0], 位名[減], 用=用)
        elif 項 == '位差':
            寫(項, 位名[組[0]], v[0] if 組[1] in ('more', 'greater', 'larger') else -v[0], 位名[組[2]], 用=用)
        elif 項 == '位和單':
            寫('位和偶' if 組[0] == 'even' else '位和奇')
        elif 項 == '位距':
            寫(項, 位名[組[0]], v[0], 位名[組[1]], 用=用)
        elif 項 == '位比':
            寫(項, 位名[組[0]], 1 if 組[1] not in ('less', 'smaller') else -1, 位名[組[2]])
        elif 項 == '位單':
            寫('位偶' if 組[0] == 'even' else '位奇', 位名[組[1]])
        elif 項 == '位倍':
            寫(項, 位名[組[0]], _幾倍(組[1], v)[0], 位名[組[2]], 用=用)
        else:
            寫('位差', 位名[組[0]], 0, 位名[組[1]])
        return True

    def 兩數(項, m, v, 用):
        if 項 == '倍是':
            r.寫('倍是', _幾倍(m[1], v)[0], 用=用, 起=m.start())
        else:
            r.寫('等於', v[-1], 誰='差', 用=用, 起=m.start())
        return True

    def 分組(項, m, v, 用):
        if (組 := re.search('([a-z]+) of #|# (?:to|in|per) (?:a|an|each|every) ([a-z]+)|(?:among|between|with|to|into) # ([a-z]+)', m[0])):
            r.組名 = (r.組名 + ' ' + next((g for g in 組.groups() if g))).strip()
        餘 = 0 if 項 == '組整' else {'one': 1, 'none': 0, 'no': 0}.get(m[1])
        if 項 == '組缺':
            餘 = v[0] - (v[1] if 餘 is None else 餘)
        r.寫('餘', v[0], v[1] if 餘 is None else 餘, 名='~', 用=用, 起=m.start())
        return True

    def 誰(項, m, v, 用):
        r.誰們.append((m.start(), m.end(), 項))
        return True

    def 捨(項, m, v, 用):
        if 項 == '位同':
            for x, i in zip(v, 用):
                r.寫('幾位', x, 用=[i], 起=m.start())
            r.寫(項, 起=m.start())
        elif 項 in ('捨位', '捨果', '末幾位'):
            r.寫(項, *v, 用=用, 起=m.start())
        else:
            位, 成 = 用[::-1] if 項 == '捨到反' else 用
            名 = re.match('# ((?!when|if|to|after|once|on|in|at|for)[a-z]+)', r.原串[r.號[成]:])
            r.寫('捨到', r.值[位], r.值[成], next((g.strip() for g in m.groups() if g), ''), 名=名[1] if 名 else '', 用=用, 起=m.start())
        return True
    for 類, 做 in (('編號', 編號), ('位', 位), ('餘', 餘), ('分組', 分組), ('群', 群), ('兩數', 兩數), ('捨', 捨), ('整除', 整除), ('範圍', 範圍), ('樣', 樣), ('誰', 誰)):
        r.配(類, 做)
    if r.號 and r.串[r.號[0]] == '#' and (r.值[0] == 2) and {'和', '積', '差'} & {x[2] for x in r.誰們} and (not any(('｜有幾個｜' in 行 for _, 行 in r.行))) and all((r.號[0] < x[0] for x in r.誰們)):
        r.寫('有幾個', 2, '幾個', 用=[0], 起=r.號[0])
        r.串 = r.串[:r.號[0]] + '~' + r.串[r.號[0] + 1:]
    if r.行 and re.search('\\bare both\\b|, both\\b|\\band both (?:[a-z]+ )*are\\b', r.串) and (not any(('｜有幾個｜' in 行 for _, 行 in r.行))):
        r.寫('有幾個', 2, '幾個')
    for i, p in enumerate(r.號):
        前 = max((x for x in r.誰們 if x[1] <= p), default=None)
        if r.串[p] == '#' and 前 and 前[2] and ('#' not in r.串[前[1]:p]) and (len((中 := _字們(r.串[前[1]:p]))) <= 6) and (not {*中} & {*字表()['危險']}):
            r.寫('等於', r.值[i], 用=[i], 起=p)
            r.串 = r.串[:p] + '~' + r.串[p + 1:]

def 讀(句: str, 底: list) -> list:
    import 拔問
    串, 值, 位 = _換成串(句, 底)
    r = _讀者(串, 值, 位)
    問 = 句.endswith('?') or 拔問.是問(句)
    要哪個 = ''
    if (m := re.search(',? (?:and )?(?:you|we|i|they) (?:need|want) the (even|odd) (?:one|number)\\b', r.串)):
        要哪個, r.串 = ({'even': '偶的', 'odd': '奇的'}[m[1]], r.串[:m.start()] + '~' * (m.end() - m.start()) + r.串[m.end():])
    前, 問串 = r.分開問句() if 問 else (r.串, '')
    _配全部(r)
    if not 問 and (not r.行) and _給掉了(底, r, True) and {d['號'] for d in 語.取欄(底, '動')} & {d['號'] for d in 語.取欄(底, '角') if d['角色'] == '主'}:
        return [語.行('符合', '動過', '', '', '', '', '', '', '')]
    沒讀 = [] if 問 else [語.行('符合', '沒讀', '', '', '', '', '', '', '')]
    if any((r.串[p] == '#' for p in r.號)):
        return 沒讀
    剩字 = _字們(r.串[:len(前)] if 問 else r.串)
    行們 = r.寫好(len(前) if 問 else None)
    if {*剩字} & {*字表()['危險']} - ({*字表()['量名']} if any(('｜捨到｜' in x for x in 行們)) else set()):
        return 沒讀 if r.行 else []
    名 = ''
    if not 行們 and (not 問) and (not 要哪個):
        return [語.行('符合', '閒話', '', '', '', '', '', '', '')] if not 值 and (not _給掉了(底, r)) else []
    名 = _說的是什麼(底, r) if 行們 else ''
    if 名 is None:
        return 沒讀
    出 = [語.行('符合', *(d[k] for k in ('項', '甲', '乙', '丙', '誰')), '~' + 組 if d['名'] == '~' and (組 := r.組名) else d['名'] or 名, d['數'], d['位']) for x in 行們 for d in [語.拆(x)[1]]]
    if 問:
        出 += [語.行('符合', '要的是', 要哪個, '', '', '', '', '', '')] if 要哪個 else []
        求 = _讀問(_字們(r.串[len(前):]), 問串, _先說的(r, len(前)), bool(re.match('[,; ]*(?:what|which) ~', r.串[len(前):])))
        if 求 and re.search('\\b(?:on|in) it$', 問串):
            求 = 語.改(求, 何='它')
        名字 = '、'.join(sorted({d['憑'] for d in 語.取欄(底, '提到') if d['怎麼'] == '名字'}))
        問 = 語.拆(求)[1] if 求 else {}
        多的 = {*_字們(r.串[len(前):])} - {*字表()['可有可無'], *字表()['數幾個的字'], *_命令(), *問.get('名', '').split()}
        出 += [語.行('符合', '問有沒讀的', '、'.join(sorted(多的)), '', '', '', '', '', '')] if 多的 else []
        return [*出, 語.改(求, 數=名字)] if 求 else []
    名字 = '、'.join(sorted({d['憑'] for d in 語.取欄(底, '提到') if d['怎麼'] == '名字'}))
    if 出 and (編 := re.match('(?:the |all |some |his |her )*([a-z]+)(?: [a-z ]+)? (?:is|are|were) numbered(?: consecutively)? (?:from )?~+$', r.串.strip())):
        出.append(語.行('符合', '編號', 編[1], '', '', '', '', '', ''))
    if 名字 and 出:
        出.append(語.行('符合', '說的是', 名字, '', '', '', '', '', ''))
    if 要哪個:
        出.append(語.行('符合', '要的是', 要哪個, '', '', '', '', '', ''))
    return [*出, *(x for d in 語.取欄(底, '疑') for x in 清憑(底, d, 我))]

def _字們(串: str) -> list:
    return [w for w in re.split('[~,\\s]+', 串) if w and w != '#']

def _給掉了(底: list, r: _讀者, 也拿=False) -> bool:
    import 文法部件
    import 詞形
    沒配到 = {*_字們(r.串)}
    動 = {d['原形'] for d in 語.取欄(底, '動') if d['原字'].lower() in 沒配到} - {'be', 'have', *字表()['分的動作'], *字表()['想著']}
    return any((文法部件.動型(詞形.動詞原形(v) or v)[0] in ('交出去', '用掉', '用錢換出去', *(('拿到', '用錢換進來') if 也拿 else ())) for v in 動))

def _說的是什麼(底: list, r: _讀者) -> str | None:
    from .排著 import _單位 as 單位是
    if all((語.拆(行)[1]['名'] == '~' for _, 行 in r.行)):
        return ''
    if _給掉了(底, r):
        return None
    沒配到 = {*_字們(r.串)}
    詞 = sorted(((int(d['位']), d) for d in 語.取欄(底, '詞') if d['位'] and d['原形'] not in ('number', 'integer', 'page')), key=lambda x: x[0])
    if (m := re.search('\\bnumbers? of (?:[a-z]+ )*?([a-z]+)\\b', r.原串)):
        for _, d in 詞:
            if d['原字'].lower() == m[1]:
                return d['原形']
    範圍的 = [int(x) for (_, _), 行 in r.行 for d in [語.拆(行)[1]] if d['項'] in ('介', '到', '大於', '小於', '至少', '至多', '倍數') and d['名'] != '~' for x in d['位'].split()]
    if not 範圍的:
        return ''
    後 = [d for p, d in 詞 if p > max(範圍的) and d['原字'].lower() in 沒配到 and (not any((max(範圍的) < x < p for x in r.位)))]
    if not 後 or 單位是(後[0]['原形'])[0] or (not re.search(f"#(?: [a-z]+){{0,2}} {re.escape(後[0]['原字'].lower())}\\b", r.原串)):
        return ''
    return 後[0]['原形']

@lru_cache(1)
def _命令() -> frozenset:
    import 拔問
    return frozenset((w for x in [*拔問.命令詞(), 'name'] for w in x.lower().split())) - {'a', 'for', 'me', 'out', 'down'}

def _先說的(r: _讀者, 起: int) -> str:
    表 = 字表()
    們 = [(m.start(), m[0]) for m in re.finditer('[a-z]+', r.串[起:])] + [(m.start() + a - 起, m[0]) for a, b, 誰 in r.誰們 if a >= 起 and 誰 in ('大', '小', '中') for m in re.finditer('[a-z]+', r.原串[a:b])]
    return next((k for _, w in sorted(們) for k in ('最大', '最小', '中間') if w in 表['問' + k]), '那個')

def _讀問(剩字: list, 問串: str, 何: str, 緊接條件: bool) -> str:
    表, 原字 = (字表(), _字們(問串.replace('#-digit', ' ').replace('#', ' ')))
    字 = {*原字}
    for w, 合 in 表['問合起來'].items():
        if re.search(f'^(?:what is|find) (?:the|their) {w}\\b(?! of (?:its|the) digits)', 問串):
            何 = 合
    if 何 == '那個' and re.search('^(?:what|which|find|name)\\b.*\\b(?:the|those|these|both|their)(?: #| two| three)? (?:[a-z]+ ){0,2}(?:numbers|integers|primes)$', 問串) and ('sum' not in 字) and ('product' not in 字):
        何 = '都'
    if 何 == '那個' and (奇偶 := re.search('\\bthe (even|odd) (?:one|number|integer)\\b', 問串)):
        何 = {'even': '偶的', 'odd': '奇的'}[奇偶[1]]
    if 何 in ('最大', '最小') and (m := re.search('\\b(?:whole |possible |exact |actual )*number of ([a-z]+(?: [a-z]+)??)(?= (?:that|it|he|she|they|you|the|who|which|could|can|there|in|at|on)\\b|$)', 問串)):
        return 語.行('求符合', 何, m[1], '', '') if not {*剩字} & {*表['危險']} - {*表['問最大'], *表['問最小'], *表['量名']} else ''
    險 = {*表['危險']} - {*表['問最大'], *表['問最小'], *表['問合起來']}
    if {*剩字} & 險:
        return ''
    if re.search('^how old are [a-z]+ and [a-z]+$', 問串):
        何 = '都'
    if 原字[:2] == ['how', 'old']:
        return 語.行('求符合', 何, '', '', '')
    if (m := re.search('^at (least|most) how many (?:whole )?([a-z]+)', 問串)):
        return 語.行('求符合', {'least': '最小', 'most': '最大'}[m[1]], m[2], '', '')
    if (m := re.match(f"(?:what is|{'|'.join([*_命令(), 'count'])}) the number of (?=(?:[a-z]+ ){{0,3}}(?:numbers|integers|multiples|factors|divisors|primes)\\b)", 問串)):
        原字 = ['how', 'many', *_字們(問串[m.end():])]
    if 原字[:1] == ['count'] or 原字[:2] == ['how', 'many']:
        原字 = ['how', 'many', *(w for w in 原字[1:] if w not in ('all', 'the', 'how', 'many'))] if 原字[0] == 'count' else 原字
        if (m := re.search(表['問號碼'], ' '.join((w for w in re.split('[ ~]+', 問串) if w)))):
            return 語.行('求符合', '號幾個', m[1], '', '')
        if any((w.startswith('whole-') for w in 原字[2:])):
            return 語.行('求符合', '幾個', '', '', '')
        後 = [w for w in 原字[2:] if w not in ('even', 'odd', 'whole', 'positive', 'prime', 'different')]
        名 = 後[0] if 後 else ''
        段 = []
        for w in 後:
            if w in ('are', 'is', 'were', 'was', 'does', 'do', 'did', 'in', 'can', 'could', 'has', 'have', 'will', 'of', 'at', 'on'):
                break
            段.append(w)
        if 名 in ('numbers', 'integers', 'multiples', 'factors', 'divisors', 'primes'):
            本來 = {*m[0].split()} if (m := re.search('\\bcould (?:it|the (?:exact |actual |original )?(?:number|count)) of [a-z]+(?: [a-z]+)? be\\b', 問串)) else set()
            if {*剩字} - {*表['可有可無'], *表['數幾個的字'], *_命令(), *本來}:
                return ''
            return 語.行('求符合', '幾個', '', '', '')
        if re.search('\\b(?:in|on|at|from) each [a-z]+$|\\beach [a-z]+ (?:has|have|hold|get|buy|bought)$', 問串):
            return 語.行('求符合', '都', ' '.join(段), '', '')
        return 語.行('求符合', '那個', ' '.join(段), '', '') if 何 == '那個' and 段 else ''
    if not 原字 or 原字[0] not in {'what', 'which', *_命令()} or (not 緊接條件 and (not 字 & {'sum', 'product', 'difference', *表['用號碼叫的'], *表['問最大'], *表['問最小']})):
        return ''
    return '' if re.search('\\bnumber of\\b', 問串) else 語.行('求符合', 何, '', '', '')

def 自己交代完(行們: list) -> bool:
    return any((語.種類(x) == '補好' for x in 行們))

def 補(行們: list, 回條們=()) -> list:
    求 = 語.取欄(行們, '求符合')[0]
    try:
        值, 怎 = _算(求, [d for d in 語.取欄(行們, '符合') if d['項'] != '有一個'])
    except ValueError as e:
        return [語.行('不懂', 我, e.args[0] if e.args else '', '')]
    return [語.行('補好', '求符合', str(值), 怎, 我)]

def _合(d: dict, n, 含頭尾: bool) -> bool:
    甲, 乙 = (F(d[k]) if d[k] not in ('', '連續', '幾個') else None for k in ('甲', '乙'))
    項 = d['項']
    比 = {'大於': n > 甲, '小於': n < 甲, '至少': n >= 甲, '至多': n <= 甲, '等於': n == 甲} if 甲 is not None else {}
    if 項 in 比:
        return 比[項]
    if 項 in ('介', '到'):
        return 甲 <= n <= 乙 if 含頭尾 or 項 == '到' else 甲 < n < 乙
    if F(n).denominator != 1 or n < 1:
        return False
    n = int(n)
    位 = lambda k: n // 10 ** int(k) % 10
    match 項:
        case '捨到':
            return (n + 甲 / 2) // 甲 * 甲 == 乙 and {'up': n < 乙, 'down': n > 乙}.get(d['丙'], True)
        case '末幾位':
            return n % 10 ** int(甲) == 乙
        case '位同':
            return len({*str(n)}) == 1
        case '倍數':
            return n % 甲 == 0
        case '任倍' | '都不倍' | '剛一倍':
            return (n % 甲 == 0) + (n % 乙 == 0) in {'任倍': (1, 2), '都不倍': (0,), '剛一倍': (1,)}[項]
        case '倍但不':
            return n % 甲 == 0 and n % 乙 != 0
        case '不倍':
            return n % 甲 != 0
        case '因數':
            return 甲 % n == 0
        case '餘':
            return n % 甲 == 乙
        case '偶數':
            return n % 2 == 0
        case '奇數':
            return n % 2 == 1
        case '質數':
            return n > 1 and all((n % k for k in range(2, isqrt(n) + 1)))
        case '平方數':
            return isqrt(n) ** 2 == n
        case '立方數':
            return round(n ** (1 / 3)) ** 3 == n
        case '幾位':
            return len(str(n)) == 甲
        case '位是':
            return 位(甲) == 乙
        case '位和':
            return sum(map(int, str(n))) == 甲
        case '位積':
            return prod(map(int, str(n))) == 甲
        case '位差':
            return 位(甲) - 位(d['丙']) == 乙
        case '位和偶':
            return sum(map(int, str(n))) % 2 == 0
        case '位和奇':
            return sum(map(int, str(n))) % 2 == 1
        case '位偶':
            return 位(甲) % 2 == 0
        case '位奇':
            return 位(甲) % 2 == 1
        case '位距':
            return abs(位(甲) - 位(d['丙'])) == 乙
        case '位比':
            return (位(甲) - 位(d['丙'])) * 乙 > 0
        case '位倍':
            return 位(甲) == 位(d['丙']) * 乙
    raise ValueError(f'{項} 還不會試')

def _到頂(d: dict) -> F | None:
    if d['項'] in ('小於', '至多', '因數', '等於'):
        return F(d['甲'])
    if d['項'] in ('介', '到'):
        return F(d['乙'])
    if d['項'] == '捨到':
        return F(d['乙']) + F(d['甲'])
    return F(10 ** int(d['甲']) - 1) if d['項'] == '幾位' else None

def _量(組: tuple, 誰: str) -> list:
    if 誰 in ('', '都', '一個'):
        return list(組)
    return [{'和': sum, '積': prod, '差': lambda x: max(x) - min(x), '大': max, '小': min, '中': lambda x: sorted(x)[len(x) // 2]}[誰](組)]

def _全合(們: list, 組: tuple, 含: bool) -> bool:
    甲們, 乙們 = ([d for d in 們 if d['誰'] == 誰] for 誰 in ('一個', '另一個'))
    if 乙們:
        if len(組) != 2 or not any((all((_合(d, a, 含) for d in 甲們)) and all((_合(d, b, 含) for d in 乙們)) for a, b in (組, 組[::-1]))):
            return False
        們 = [d for d in 們 if d not in 甲們 and d not in 乙們]
    return all((max(組) == min(組) * F(d['甲']) if d['項'] == '倍是' else (any if d['誰'] == '一個' else all)((_合(d, n, 含) for n in _量(組, d['誰']))) for d in 們))

def _一個數(們: list, 何: str):
    頂 = [x for d in 們 if (x := _到頂(d)) is not None]
    if not 頂 and 何 != '最小' or (頂 and min(頂) > _最多試):
        raise ValueError(題目沒說('最大到多少，沒說'))
    return ((n,) for n in range(1, int(min(頂) if 頂 else _最多試) + 1))

def _連續的(們: list, 幾: int, 奇偶: str):
    隔 = 2 if 奇偶 else 1
    界 = [d for d in 們 if _到頂(d) is not None]
    if not 界:
        raise ValueError(題目沒說('連續幾個數，最大到多少沒說'))
    for a in range(2 if 奇偶 == 'even' else 1, _最多試, 隔):
        組 = tuple((a + 隔 * i for i in range(幾)))
        if any((max(_量(組, d['誰'])) > _到頂(d) for d in 界)):
            return
        yield 組

def _兩個(們: list):
    等 = {d['誰']: F(d['甲']) for d in 們 if d['項'] == '等於'} | {'倍': F(d['甲']) for d in 們 if d['項'] == '倍是'}
    if 等.get('倍', 2) <= 1:
        raise ValueError('倍數不對')
    if '和' in 等 and '差' in 等:
        return [((等['和'] + 等['差']) / 2, (等['和'] - 等['差']) / 2)]
    if '倍' in 等 and ('和' in 等 or '差' in 等):
        小 = 等['和'] / (等['倍'] + 1) if '和' in 等 else 等['差'] / (等['倍'] - 1)
        return [(小 * 等['倍'], 小)]
    if '積' in 等:
        積 = 等['積']
        if 積.denominator != 1 or 積 > _最多試 ** 2:
            raise ValueError('積太大或不是整數')
        return [(int(積) // b, b) for b in range(1, isqrt(int(積)) + 1) if 積 % b == 0]
    頂 = [_到頂(d) for d in 們 if d['誰'] in ('和', '大', '都') and _到頂(d) is not None]
    if not 頂 or min(頂) > 1000:
        raise ValueError(題目沒說('兩個數的關係只說了一樣，定不下來'))
    return ((a, b) for a in range(1, int(min(頂)) + 1) for b in range(1, a + 1))

def _算(求: dict, 們: list) -> tuple:
    if 求['何'] == '它':
        求 = {**求, '何': next(({'大': '最大', '小': '最小', '中': '中間'}[d['誰']] for d in reversed(們) if d['誰'] in ('大', '小', '中')), '那個')}
    沒讀的 = [d['甲'] for d in 們 if d['項'] == '問有沒讀的']
    們 = [d for d in 們 if d['項'] != '問有沒讀的']
    編 = [d for d in 們 if d['項'] == '編號']
    if (求['何'] == '號幾個') != (len(編) == 1) or (編 and (not any((_同(w, 求['名']) or (len(求['名']) > 3 and w.endswith(求['名'])) for w in 編[0]['名'].split())))):
        raise ValueError('不是一個一號，或問的不是那些號碼')
    if 編:
        求 = {**求, '何': '幾個', '名': ''}
        們 = [{**d, '項': '到' if d['項'] == '編號' else d['項'], '名': ''} for d in 們]
    群 = [d for d in 們 if d['項'] == '有幾個']
    if (編 := [d['甲'] for d in 們 if d['項'] == '編號']):
        們 = [d for d in 們 if d['項'] != '編號']
        if 求['何'] == '那個' and 求['名']:
            if len(編) != 1 or 沒讀的 or (not _同(編[0], 求['名'])):
                raise ValueError('問的和編了號的不是同一種東西，或問的有字沒讀懂')
            求 = {**求, '何': '幾個', '名': ''}
    if 求['何'] == '那個' and (要的 := next((d['甲'] for d in 們 if d['項'] == '要的是'), '')):
        求 = {**求, '何': 要的}
    if any((d['項'] == '動過' for d in 們)):
        raise ValueError('後來又拿走或加進來，還不會')
    if any((d['項'] == '沒讀' for d in 們)):
        raise ValueError('有一句沒全讀懂')
    人們 = [{*d['甲'].split('、')} for d in 們 if d['項'] == '說的是']
    問人 = {*求['數'].split('、')} - {''}
    if 問人 and any((not x & 問人 for x in 人們)) or (not 問人 and 人們 and (not set.intersection(*人們))):
        raise ValueError(題目沒說(f"說的是 {'、'.join(sorted(set().union(*人們)))}，問的是別人"))
    們 = [d for d in 們 if d['項'] not in ('有幾個', '閒話', '要的是', '說的是')]
    if not 們:
        raise ValueError(題目沒說('這個數有什麼條件，沒說'))
    捨位, 捨果 = ([d for d in 們 if d['項'] == 項] for 項 in ('捨位', '捨果'))
    if 捨果 and (not 捨位) and (到 := {d['乙'] for d in 們 if d['項'] == '捨到'}) and ({d['甲'] for d in 捨果} <= 到):
        們, 捨果 = ([d for d in 們 if d not in 捨果], [])
    if 捨位 or 捨果:
        if len({d['甲'] for d in 捨位}) != 1 or len({d['甲'] for d in 捨果}) != 1:
            raise ValueError(題目沒說('四捨五入到哪一位、變成多少，沒說全'))
        們 = [d for d in 們 if d not in 捨位 and d not in 捨果] + [{**捨位[0], '項': '捨到', '乙': 捨果[0]['甲']}]
    if any((d['項'] == '捨到' and F(d['乙']) % F(d['甲']) for d in 們)):
        raise ValueError('四捨五入以後不會是這個數')
    連著的 = any((d['乙'] == '連續' for d in 群))
    名們 = {d['名'] for d in 們 if d['名'] and d['名'][0] != '~' and (d['項'] != '捨到' or 求['名'])} if not 群 or 連著的 else set()
    if len(名們) > 1 or (not 連著的 and bool(名們) != bool(求['名'])) or (求['名'] and (not all((_同(x, 求['名']) for x in 名們)))):
        raise ValueError('問的和前面說的不是同一種東西')
    if 求['名'] and any((_同(w, 求['名']) for d in 們 if d['名'][:1] == '~' for w in d['名'][1:].split())):
        raise ValueError('問的是分成幾組，不是有幾個')
    if 名們 and 連著的:
        們 = [{**d, '誰': '和'} if d['誰'] == '' and d['名'] and (d['名'][0] != '~') else d for d in 們]
    if 名們 and (not 群) and ({d['誰'] for d in 們} <= {'', '和'}):
        們 = [{**d, '誰': ''} for d in 們]
    if any((d['項'][:2] in ('位和', '位積', '位差', '位倍', '位距', '位比', '位偶', '位奇') for d in 們)) and (not any((_到頂(d) is not None for d in 們))):
        raise ValueError(題目沒說('幾位數沒說'))
    if any((d['項'] == '餘' and F(d['乙']) >= F(d['甲']) for d in 們)):
        raise ValueError('餘數比除數還大')
    關 = any((d['誰'] in ('和', '積', '差', '大', '小', '中', '一個', '另一個') or d['項'] == '倍是' for d in 們))
    幾 = max((int(F(d['甲'])) for d in 群), default=2 if 關 else 1)
    連 = [d for d in 群 if d['乙'] == '連續']
    if 連 and (not 2 <= 幾 <= 20) or (not 連 and 幾 > 2):
        raise ValueError('好幾個數，不是連續的，還不會')
    if 幾 == 1 and 關 or (求['何'] in ('和', '積', '差', '中間') and 幾 == 1):
        raise ValueError('一個數，卻說了和、差')
    候 = lambda: _連續的(們, 幾, next((d['丙'] for d in 連 if d['丙']), '')) if 連 else _兩個(們) if 幾 == 2 else _一個數(們, 求['何'])
    挑 = {'最大': max, '最小': min, '中間': lambda x: sorted(x)[len(x) // 2], '和': sum, '積': prod, '差': lambda x: max(x) - min(x), '偶的': lambda x: _只有(x, 0), '奇的': lambda x: _只有(x, 1), '都': lambda x: ', '.join(map(str, sorted(x)))}
    if 幾 > 1 and 求['何'] not in 挑:
        raise ValueError(題目沒說('好幾個數，沒說問的是哪一個'))
    if 求['何'] == '中間' and 幾 % 2 == 0:
        raise ValueError('中間有兩個')
    得 = []
    for 含 in (False, True):
        合的 = []
        for 組 in 候():
            if _全合(們, 組, 含) and min(組) > 0:
                合的.append(組)
                if 幾 == 1 and 求['何'] == '最小':
                    break
        答們 = {len(合的)} if 求['何'] == '幾個' else {挑[求['何']](x) for x in 合的} if 幾 > 1 else {挑.get(求['何'], max)([x[0] for x in 合的])} if 合的 and 求['何'] != '那個' else {x[0] for x in 合的}
        得.append((答們, 合的))
    (答們, 合的), (答二, _) = 得
    if 答們 != 答二 and 求['何'] == '那個' and ((len(答二) == 1) != (len(答們) == 1)):
        答們 = 答二 if len(答二) == 1 else 答們
    elif 答們 != 答二:
        raise ValueError(題目沒說('between 的頭尾算不算，答案不一樣'))
    if len(答們) != 1:
        raise ValueError(題目沒說(f"符合的有 {len(答們)} 個（{'、'.join(map(str, sorted(答們)[:4]))}），沒說是哪一個" if 答們 else '沒有一個數全部符合'))
    return (next(iter(答們)), f"一個一個試，符合的：{'；'.join(('、'.join(map(str, x)) for x in 合的[:3]))}")

def _只有(組: tuple, 餘: int):
    們 = [x for x in 組 if x % 2 == 餘]
    if len(們) != 1:
        raise ValueError(題目沒說('那幾個數裡不只一個是（或沒有）這樣的'))
    return 們[0]

def _同(甲: str, 乙: str) -> bool:
    import 詞形
    if ' ' in 乙:
        return any((_同(甲, w) for w in 乙.split()))
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    return 幹(甲) == 幹(乙)
