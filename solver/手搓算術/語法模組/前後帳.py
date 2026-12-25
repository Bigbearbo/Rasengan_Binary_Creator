# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import 數詞
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '前後帳.json').read_text(encoding='utf-8'))
_虛 = set(_表['虛'])
_英數 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_英數 |= 數詞.十
_分 = 數詞.分數值

class _不懂(Exception):
    pass

@lru_cache(maxsize=1)
def _動詞() -> dict:
    import 概念詞
    import 詞形
    import 每句出事實
    出 = {w: v for w, v in 每句出事實._方向().items()}
    for 類 in ('得', '失', '搬', '給', '有'):
        for v in _表[類]:
            頭, _, 尾 = v.partition(' ')
            for w in {頭, *概念詞.詞形(頭), *詞形.動詞變化(頭).values()}:
                出[f'{w} {尾}'.strip()] = 類
    出.update({'has': '有', 'had': '有', 'having': '有', 'gave': '給', 'given': '給', 'paid': '給', 'sent': '給', 'lent': '給', 'sold': '給', 'took': '失', 'taken': '失', 'left': None, 'held': '有', 'kept': '有', 'leaves': None, 'leave': None})
    return {k: v for k, v in 出.items() if v}

def _單(w: str) -> str:
    import 詞形
    return 詞形.幹(w) or w

class _事:

    def __init__(self, 變, 量, 向, 假=False):
        self.變, self.量, self.向, self.假, self.序 = (變, 量, 向, 假, None)

class _題:

    def __init__(self):
        self.誰們, self.事, self.述, self.近, self.物 = ([], [], [], None, None)
        self.群, self.所求, self.明說 = ([], None, False)
        self.名單, self.述形, self.事形, self.無形 = (set(), set(), set(), False)
        self.副, self.有現在, self.現在式 = (set(), None, False)
        self.直數 = set()

    def 記(self, 誰):
        if 誰 not in self.誰們:
            self.誰們.append(誰)
        return 誰

    def 代(self, 字: str, 前: list, 不是=()) -> str:
        import 每句出事實
        候 = [g for g in dict.fromkeys([*reversed(前), *reversed(self.誰們)]) if g not in 不是]
        if 字 in ('she', 'her', 'he', 'his', 'him'):
            要 = 'f' if 字 in ('she', 'her') else 'm'
            人 = [g for g in 候 if g in self.名單 or g in _表['人']]
            對 = [g for g in 人 if (每句出事實._人性別(g) if g in self.名單 else None) in (要, None)]
            確 = [g for g in 對 if g in self.名單 and 每句出事實._人性別(g) == 要]
            if len(確) == 1:
                return 確[0]
            if len(對) == 1:
                return 對[0]
            raise _不懂
        物 = [g for g in 候 if g not in self.名單 and g not in _表['人']]
        if len(物) != 1:
            raise _不懂
        return 物[0]
_時刻 = 'lunch|dinner|breakfast|noon|school|supper|midnight'
_數式 = '(?:\\d+(?:\\.\\d+)?|x)'

def _整字(s: str, 題: _題) -> list:
    出, i = ([], 0)
    詞 = re.findall("[A-Za-z]+(?:'s)?|\\d+/\\d+|\\d+(?:\\.\\d+)?|:", s)
    動 = _動詞()
    while i < len(詞):
        w, 低 = (詞[i], 詞[i].lower())
        下 = [x.lower() for x in 詞[i + 1:i + 4]]
        基 = re.sub("'s$", '', w)
        if 基 in 題.名單:
            出.append(('主', 題.記(基)))
        elif 低 in ('she', 'he', 'her', 'his', 'him', 'it', 'its') and (not (低 == 'it' and 下[:1] == ['is'])):
            出.append(('代', 低))
        elif 低 in ('a', 'an', 'one', 'two', 'three') and 下 and (re.sub('s$', '', 下[0]) in _分):
            出.append(('幾成', (F(1) if 低 in ('a', 'an') else F(_英數[低])) * _分[re.sub('s$', '', 下[0])]))
            i += 1
        elif re.fullmatch('\\d+/\\d+', 低):
            出.append(('幾成', F(低)))
        elif 低 == 'half':
            出.append(('幾成', F(1, 2)))
        elif re.fullmatch(_數式, 低):
            出.append(('數', None if 低 == 'x' else F(低)))
        elif 低 in _英數:
            v = _英數[低]
            if v >= 20 and 下 and (下[0] in _英數) and (0 < _英數[下[0]] < 10):
                v += _英數[下[0]]
                i += 1
            出.append(('數', F(v)))
        elif 低 in ('twice', 'double', 'triple'):
            出.append(('倍', F(3 if 低 == 'triple' else 2)))
        elif 低 in _表['分個'] and (出[-1:] and 出[-1] == ('字', 'the') or (下[:1] and _單(下[0]) in _表['容器'])) and (not (下[:1] and _單(下[0]) == 題.物)):
            出.append(('主', 題.記(低)))
            if 下 and _單(下[0]) in _表['容器']:
                i += 1
        elif _單(低) in _表['容器'] + _表['人'] and 低 == _單(低):
            出.append(('主', 題.記(低)))
        elif 下 and f'{低} {下[0]}' in 動:
            出.append(('動', 動[f'{低} {下[0]}']))
            i += 1
        elif 低 in 動:
            出.append(('動', 動[低]))
            if 動[低] in ('失', '給', '得') and 下 and (下[0] in ('away', 'out')):
                if 動[低] == '給':
                    出[-1] = ('動', '失')
                i += 1
        elif 低 in _表['名詞事件']:
            出.append(('名事', _表['名詞事件'][低]))
        else:
            出.append(('字', 低))
        i += 1
    前 = []
    同句 = {v for 類, v in 出 if 類 == '主'}
    for k, (類, v) in enumerate(出):
        if 類 == '代':
            出[k] = ('主', 題.代(v, 前, 同句 if v in ('she', 'he') else ()))
        if 出[k][0] == '主':
            前.append(出[k][1])
    return 出

def _查字(字們: list, 題: _題, 述=True):
    k = 0
    while k < len(字們):
        串 = []
        while k < len(字們) and 字們[k][0] == '字' and (字們[k][1] not in _虛) and (字們[k][1] != 'equal'):
            串.append(字們[k][1])
            k += 1
        if not 串:
            k += 1
            continue
        末 = _單(串[-1])
        if 字們[k - len(串) - 1:k - len(串)] and 字們[k - len(串) - 1][0] == '數' and (字們[k - len(串) - 1][1] is not None):
            題.直數.add(末)
            if len(題.直數) > 1:
                raise _不懂
        if 題.物 is None:
            題.物 = 末
        elif 末 != 題.物 and 末 not in 題.副:
            if 題.物 in _度量 and (not 題.副) and (len(串) == 1):
                題.副.add(末)
            elif 末 in _度量 and 題.物 not in _度量 and (not 題.副):
                題.副, 題.物 = ({題.物}, 末)
            else:
                raise _不懂
        if len(串) > 2:
            raise _不懂
        if 述:
            題.述形.add(串[0] if 串[:-1] else '')
        elif 串[:-1]:
            題.事形.add(串[0])

def _量在(字們, 題) -> tuple | None:
    數 = [v for 類, v in 字們 if 類 == '數']
    成 = [v for 類, v in 字們 if 類 == '幾成']
    if not 數 and (not 成) and (('字', 'some') in 字們):
        return ('x',)
    if len(數) + len(成) != 1:
        raise _不懂
    if 成:
        原 = any((w in (('字', 'original'), ('字', 'initial')) for w in 字們))
        return ('幾成', 成[0], None, 原)
    return ('x',) if 數[0] is None else ('數', 數[0])

def _讀事(s: str, 題: _題, 假=False, 問=False, 回指=False) -> _事 | None:
    if re.search('\\b(?:and|but|so|,) (?:(?:he|she|it|they|now|still|then) )*(?:(?:has|have|had) (?:only |just )?[\\w.]+ (?:[a-z]+ )?(?:left|remaining|now)\\b|(?:has|have|had|keeps?|kept) (?:only |just )?(?:\\d|(?:' + '|'.join(_英數) + ')\\b))', s):
        raise _不懂
    n = 1
    if (m := re.search(' each (week|day|month|year) for (\\w+) \\1s?$', s)):
        n = _英數.get(m[2]) or (int(m[2]) if m[2].isdigit() else None)
        if not n:
            raise _不懂
        s = s[:m.start()]
    s = re.sub('\\b(?:' + '|'.join(_表['以前']) + ")(?:'s)?\\b", ' ', s)
    序 = None
    if (m := re.search(f' (at|during|after|before) ({_時刻})\\b', s)):
        序 = {'before': 0, 'at': 1, 'during': 1, 'after': 2}[m[1]]
        s = s[:m.start()] + s[m.end():]
    字們 = _整字(s, 題)
    動們 = [v for 類, v in 字們 if 類 in ('動', '名事') and v != '有']
    if {('字', 'each'), ('字', 'both')} & set(字們):
        raise _不懂
    有數 = any((類 in ('數', '幾成') for 類, _ in 字們)) or ('字', 'some') in 字們
    if not 動們:
        raise _不懂
    if not 有數:
        if not 回指:
            raise _不懂
        向 = {'移': '搬', '給': '搬'}.get(動們[0], 動們[0])
        主 = [v for 類, v in 字們 if 類 == '主']
        對 = [e for e in 題.事 if (向 in (e.向, '搬') or e.向 == '搬') and (not 主 or any((g in 主 and (向 == '搬' or 號 == (1 if 向 == '得' else -1)) and (動們[0] != '給' or 號 == -1) for g, 號 in e.變)))]
        if len(對) != 1 or len(動們) > 1:
            raise _不懂
        return 對[0]
    if len(動們) != 1:
        raise _不懂
    _查字(字們, 題, 述=False)
    if any((類 == '倍' for 類, _ in 字們)):
        raise _不懂
    向, 量 = (動們[0], _量在(字們, 題))
    if n != 1:
        if 量[0] != '數':
            raise _不懂
        量 = ('數', 量[1] * n)
    位 = [k for k, (類, _) in enumerate(字們) if 類 in ('動',)]
    到 = 從 = 主 = 受 = None
    for k, (類, v) in enumerate(字們):
        if 類 != '主':
            continue
        前字 = [w for t, w in 字們[max(0, k - 2):k] if t == '字']
        if 'from' in 前字 or (向 == '失' and 'in' in 前字):
            從 = v
        elif 'to' in 前字 or 'into' in 前字 or 'in' in 前字:
            到 = v
        elif 位 and k > 位[0] and (字們[k - 1][0] == '動'):
            受 = v
        elif 位 and k < 位[0] and (主 is None):
            主 = v
        elif 量[0] == '幾成' or (字們[k + 1:k + 2] and 字們[k + 1][0] == '字'):
            主 = 主 or v
        else:
            raise _不懂
    if 向 == '給':
        if (到 or 受) and (主 or 題.近):
            甲, 乙 = (主 or 題.近, 到 or 受)
            變 = [(甲, -1), (乙, 1)]
            向 = '搬'
        elif 主 or 題.近:
            變, 向 = ([(主 or 題.近, -1)], '失')
        else:
            raise _不懂
    elif 向 == '搬':
        甲 = 從 or 主
        乙 = 到
        if 甲 and (not 乙) and (len(題.誰們) == 2):
            乙 = next((g for g in 題.誰們 if g != 甲))
        if not 甲 or not 乙 or 甲 == 乙:
            raise _不懂
        變 = [(甲, -1), (乙, 1)]
    elif 向 == '得':
        誰 = 到 if 到 and (not 主) else 主 or 到 or 題.近
        變 = [(誰, 1)] + ([(從, -1)] if 從 and 從 != 誰 else [])
        if 受 or (主 and 到 and (主 != 到)):
            raise _不懂
    elif 到 and (not 主) and (not 從):
        變 = [(到, 1)]
        向 = '得'
    else:
        誰 = 從 or 主 or 題.近
        變 = [(誰, -1)] + ([(到, 1)] if 到 and 到 != 誰 else [])
        if 受 or (主 and 從 and (主 != 從)):
            raise _不懂
    if any((g is None for g, _ in 變)):
        raise _不懂
    if len(變) == 2:
        向 = '搬'
    if 量[0] == '幾成':
        量 = ('幾成', 量[1], 變[0][0], 量[3])
        題.明說 = 題.明說 or 量[3]
    同 = [x for x in 題.事 if x.變 == 變 and x.量 == 量]
    if 同:
        if 問 and len(同) == 1:
            return 同[0]
        raise _不懂
    e = _事(變, 量, 向, 假)
    e.序 = 序
    題.事.append(e)
    return e

def _讀述(s: str, 時, 題: _題, 問=False):
    if (m := re.match('(two|three) ([a-z]+) (?:have|has|hold|contain|own) (?:counts )?(.+)$', s, re.I)):
        if _單(m[2].lower()) not in _表['容器'] + _表['人']:
            raise _不懂
        n, 餘 = (_英數[m[1].lower()], m[3])
        if re.match('(?:an )?equal (?:numbers?|counts?|amounts?)(?: of [a-z]+)?$', 餘):
            if (k := re.search('of ([a-z]+)$', 餘)):
                題.物 = _單(k[1])
            題.述.append((時, '群等', n))
            return
        if (k := re.match('(?:in|in the|in a) ratio (?:of )?(\\d+) ?: ?(\\d+)$', 餘)):
            題.述.append((時, '群比', (F(k[1]), F(k[2]))))
            return
        if (k := re.fullmatch(f'({_數式}) ([a-z]+)(?: altogether| in total| in all| combined)?', 餘)):
            題.物 = _單(k[2])
            題.述.append((時, '群和', n, F(k[1])))
            return
        raise _不懂
    if re.search('\\bequal (?:counts?|numbers?|amounts?)|\\b(?:counts?|numbers?|amounts?|boxes|shelves|bags) (?:would be |will be |are |be |become )?equal\\b|\\bsame number\\b', s):
        if re.search('\\d', s):
            raise _不懂
        名們 = [v for 類, v in _整字(s, 題) if 類 == '主']
        題.述.append((時, '等', 名們 if len(set(名們)) == 2 else None))
        return
    字們 = _整字(s, 題)
    if any((類 == '動' and v != '有' or 類 in ('名事', '幾成') for 類, v in 字們)):
        raise _不懂
    差問 = 問 and re.match('x more\\b', s) and [v for 類, v in 字們 if 類 == '主']
    if 差問 and len(set(差問)) == 2 and (('字', 'than') in 字們):
        _查字([z for z in 字們 if z != ('字', 'than')], 題)
        題.所求 = (時, 差問[0], 差問[1])
        return
    _查字(字們, 題)
    主們 = [v for 類, v in 字們 if 類 == '主']
    數 = [v for 類, v in 字們 if 類 == '數']
    倍 = [v for 類, v in 字們 if 類 == '倍']
    字 = [v for 類, v in 字們 if 類 == '字']
    if 'than' in 字 or 'as' in 字 or 倍:
        raise _不懂
    if not 數 and 'some' in 字 and 主們 and (not 問):
        題.近 = 主們[0]
        return
    if len(數) != 1:
        raise _不懂
    合 = {'both', 'together', 'combined', 'altogether', 'total'} & set(字)
    if not 主們 and 合 and {'they', 'both'} & set(字) and ('each' not in 字) and (數[0] is not None) and (not 問):
        題.述.append((時, '群和', 2, 數[0]))
        return
    if len(set(主們)) == 2 and 'and' in 字 and (數[0] is not None) and (not 問):
        if 'each' in 字:
            for g in dict.fromkeys(主們):
                題.述.append((時, '量', g, 數[0]))
        else:
            題.述.append((時, '和', list(dict.fromkeys(主們)), 數[0]))
        return
    if len(set(主們)) > 1 or 'each' in 字 or (合 and 主們 and (數[0] is None) and ('together' in 合)):
        raise _不懂
    if 問 and (合 or {'they', 'their', 'them'} & set(字)):
        if 主們 or len(題.誰們) != 2 or (not 合 - {'both'}) or ('more' in 字) or 題.所求:
            raise _不懂
        題.所求 = (時, 題.誰們[0], '加', 題.誰們[1])
        return
    誰 = 主們[0] if 主們 else 題.近
    if 誰 is None:
        raise _不懂
    題.近 = 誰
    if 數[0] is None:
        if not 問 or 題.所求:
            raise _不懂
        if re.match('x more\\b', s):
            if len(題.誰們) != 2:
                raise _不懂
            題.所求 = (時, 誰, next((g for g in 題.誰們 if g != 誰)))
        else:
            題.所求 = (時, 誰)
    else:
        題.述.append((時, '量', 誰, 數[0]))
_比 = re.compile('^(?P<甲>.+?) (?:has|have|had|holds?|held|contains?|contained|owns?|owned|is|was) (?:(?P<倍>twice|double|triple|half|(?:\\d+|[a-z]+) times) (?:as many|as much|the (?:number|count|amount))(?: [a-z]+)?(?: as| of| that of)?|(?P<n>\\d+|[a-z]+) (?P<向>more|fewer|less)(?: [a-z]+)? than|the same (?:number|amount)(?: of [a-z]+)? as) (?P<乙>.+)$', re.I)

def _讀比(s: str, 時, 題: _題) -> bool:
    m = _比.match(s)
    if not m:
        return False
    甲, 乙 = ([v for 類, v in _整字(m[k], 題) if 類 == '主'] for k in ('甲', '乙'))
    餘 = [w for k in ('甲', '乙') for 類, w in _整字(m[k], 題) if 類 != '主' and (not (類 == '字' and w in _虛)) and (not (類 == '動' and w == '有'))]
    if len(甲) != 1 or len(乙) != 1 or 甲 == 乙 or 餘:
        raise _不懂
    if m['倍']:
        b = m['倍'].lower().split()[0]
        k = {'twice': 2, 'double': 2, 'triple': 3, 'half': F(1, 2)}.get(b) or _英數.get(b) or int(b)
        題.述.append((時, '倍', 甲[0], 乙[0], F(k)))
    elif m['n']:
        n = _英數.get(m['n'].lower()) if not m['n'].isdigit() else int(m['n'])
        if n is None:
            raise _不懂
        題.述.append((時, '差', 甲[0], 乙[0], F(n if m['向'].lower() == 'more' else -n)))
    else:
        題.述.append((時, '倍', 甲[0], 乙[0], F(1)))
    題.近 = 甲[0]
    return True

def _去時(s: str) -> tuple:
    if re.search('(?i)(?<!\\w)(?:half|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?|\\d+/\\d+) of (?:the|its|his|her|their) (?:original|initial)\\b', s):
        return (s, None)
    低 = ' ' + s + ' '
    for 名 in ('起先', '現在'):
        for w in sorted(_表[名], key=len, reverse=True):
            if (m := re.search(f'(?i)\\b{w}\\b', 低)):
                補 = ' have ' if w.endswith('with') and w.split()[0] in ('start', 'started', 'starts', 'begin', 'began') or w == 'first have' else ' '
                return (re.sub('\\s+', ' ', 低[:m.start()] + 補 + 低[m.end():]).strip(' ,'), '起先' if 名 == '起先' else '末')
    return (s, None)

def 讀句(s: str, 題: _題, 問=False):
    s = s.strip(' ,.')
    s = re.sub('^(?:Then|then|Later|later|Next|next|So|and),? ', '', s)
    if 問 and (m := re.search(f' before (?:{_時刻})$', s)) and 題.事 and all((e.序 for e in 題.事)):
        題.明說 = True
        return _讀述(s[:m.start()], None, 題, 問)
    if re.search(f'\\b(?:at|during|after|before) (?:{_時刻})\\b', s) and (not 問):
        if (m := re.search(f' before (?:{_時刻})$', s)) and (not 題.事) and all((v == '有' for 類, v in _整字(s, 題) if 類 == '動')):
            題.明說 = True
            return _讀述(s[:m.start()], None, 題)
        return _分句(s, None, 題, 問)
    if not 問 and (m := re.match('(.+\\d.*?), (?:and|but|while) (.+? (?:has|had|have|owns?|contains?) .*\\d.*)$', s)) and (not re.match('(?i)(?:after|if|when|once|before)\\b', s)):
        讀句(m[1], 題)
        return 讀句(m[2], 題)
    if (m := re.match('(.+?),? (?:and|so|but) (now .+)$', s)):
        讀句(m[1], 題)
        return 讀句(m[2], 題, 問)
    if 問 and (m := re.search(',? (?:immediately |right |just )?after ([^,]+),? (?:and |but )?(?:immediately |right |just )?before (.+)$', s)):
        甲, 乙 = (_讀事(m[1], 題, 問=True, 回指=True), _讀事(m[2], 題, 問=True, 回指=True))
        題.明說 = True
        題.夾 = (甲, 乙)
        return _讀述(s[:m.start()], 甲, 題, 問)
    if (m := re.match('(?i)(after|if|when|once|before) ([^,]+), (.+)$', s)):
        return _掛(m[1].lower(), m[2], m[3], 題, 問)
    if (m := re.search('(?i) (?:to make|so that) (.+)$', s)) and re.search('\\bequal\\b', m[1]):
        e = _讀事(re.sub('\\b(?:must|should|need to|have to|has to|needs to|do|does)\\b', '', s[:m.start()]), 題, 假=True)
        題.明說 = True
        題.述.append((e, '等', None))
        if 問 and e.量 == ('x',):
            題.所求 = (e, None)
        return
    if (m := re.match('(?i)(.+?) (makes|make|would make|will make|made) ((?:the|their|both|its) .+)$', s)):
        if not re.search('\\bequal\\b', m[3]):
            raise _不懂
        e = _讀事(m[1], 題, 假=True)
        題.明說 = True
        題.述.append((e, '等', None))
        return
    if (m := re.search('(?i),? (immediately after|right after|after|before)(?: (.+))?$', s)):
        return _掛(m[1].lower().split()[-1], m[2] or '', s[:m.start()], 題, 問)
    s, 時 = _去時(s)
    if re.search('\\b(?:' + '|'.join(_表['以前']) + ')\\b', s):
        題.明說 = True
        if any((d[0] != '末' for d in 題.述)):
            if not 題.現在式 or 題.事 or re.search(f"(?i)\\b(?:{'|'.join(_分)})s?\\b", s):
                raise _不懂
            題.述 = [('末', *d[1:]) for d in 題.述]
        _讀事(s, 題)
        return
    題.現在式 = re.search('\\b(?:has|have|is|are|owns?|contains?|holds?)\\b', s) is not None
    _分句(s, 時, 題, 問)

def _切事(s: str, 題: _題) -> list:
    段們 = [s]
    for m in reversed(list(re.finditer(',? and then |,? then |,? and |; ', s))):
        頭, 尾 = (段們[0][:m.start()], 段們[0][m.end():])
        都有 = all((any((類 == '動' and v != '有' for 類, v in z)) and any((類 in ('數', '幾成') for 類, _ in z)) for z in (_整字(頭, 題), _整字(尾, 題))))
        if 都有:
            段們[0:1] = [頭, 尾]
    return 段們

def _時點(時, 題: _題, 問=False):
    if 時 == '起先':
        題.明說 = True
        return None
    if 時 == '末' and (not 問):
        return '末'
    if 問:
        假 = next((e for e in 題.事 if e.假), None)
        return ('前', 假) if 假 else '末'
    if 題.事 and 題.事[-1].假:
        return ('前', next((e for e in 題.事 if e.假)))
    return 題.事[-1] if 題.事 else None

def _分句(s, 時, 題, 問):
    點 = _時點(時, 題, 問)
    if not 問 and 時 == '末':
        題.有現在 = len(題.事)
        題.明說 = 題.明說 or bool(題.事)
    if _讀比(s, 點, 題):
        return
    if re.search('\\bequal\\b', s):
        return _讀述(s, 點, 題, 問)
    字們 = _整字(s, 題)
    if 問 and 題.事 and any((類 == '動' and v != '有' for 類, v in 字們)) and (not all((e.量 == ('x',) for e in 題.事))):
        _查字(字們, 題, 述=False)
        if [v for 類, v in 字們 if 類 == '數'] != [None] or any((類 in ('幾成', '倍') for 類, _ in 字們)) or {w for 類, w in 字們 if 類 == '字'} & {'more', 'than', 'together', 'total', 'altogether'}:
            raise _不懂
        題.明說 = True
        題.所求 = (_讀事(' '.join((w for w in s.split() if w != 'x')), 題, 回指=True), None)
        return
    if any((類 == '動' and v != '有' for 類, v in 字們)) and 問 and all((e.量 == ('x',) for e in 題.事)):
        題.明說 = True
        題.所求 = (_讀事(s, 題, 問=True), None)
        return
    if any((類 == '動' and v != '有' for 類, v in 字們)) and (not 問):
        if 時 == '末':
            raise _不懂
        if 時 == '起先' and any((類 == '幾成' for 類, _ in 字們)):
            主們 = [v for 類, v in 字們 if 類 == '主']
            有的 = [字們[i - 1][1] for i, x in enumerate(字們) if i and x == ('動', '有') and (字們[i - 1][0] == '主')]
            if not re.search(' of (?:the|his|her|their) ', s) or any((v != 主們[0] for v in 有的)):
                raise _不懂
            s = re.sub(' of (the|his|her|their) ', ' of \\1 original ', s, count=1)
        段們 = _切事(s, 題)
        for x in 段們:
            _讀事(re.sub('^then ', '', x), 題)
            題.近 = next((v for 類, v in _整字(x, 題) if 類 == '主'), 題.近)
        if 題.有現在 is not None:
            題.述 = [(題.事[題.有現在 - 1] if 題.有現在 else None, *d[1:]) if d[0] == '末' else d for d in 題.述]
            題.有現在 = None
        return
    _讀述(s, 點, 題, 問)

def _掛(字, 事文, 述文, 題: _題, 問):
    題.明說 = True
    述文, 時 = _去時(述文)
    if 時 == '起先' and 字 != 'before':
        raise _不懂
    if not 事文.strip():
        if 字 != 'before' or not 題.事:
            raise _不懂
        點 = None
    else:
        現 = 題.近
        主們 = list(dict.fromkeys((v for 類, v in _整字(述文, 題) if 類 == '主')))
        if 主們:
            題.近 = 主們[0]
        if len(主們) > 1:
            題.近 = 主們[-1] if re.search('(?i)\\b(?:has|have|had)$', 述文.strip()) else None
        if re.fullmatch('(?i)(?:both|all|the|these|those|two) ?(?:events?|changes?|moves?)?', 事文.strip()):
            if 字 == 'before':
                raise _不懂
            點 = '末'
        else:
            事文 = re.sub('(?i)\\b(giving|gave) (?:any|them|some|it) away\\b', '\\1 away', 事文)
            有主 = any((類 == '主' for 類, _ in _整字(事文, 題)))
            if 題.近 is None and (not 有主):
                raise _不懂
            es = []
            for x in _切事(事文, 題):
                es.append(_讀事(x, 題, 假=字 == 'if' or (字 == 'after' and re.search('\\bwill\\b', 述文) is not None), 問=問 and 字 != 'if', 回指=True))
            點 = es[-1] if 字 != 'before' else ('前', es[0])
        題.近 = 現 or 題.近
    if 問 and 字 == 'if' and (時 is None) and (點 is not None):
        pass
    if not 問 and (m := re.match('(.+\\d.*?),? and (.+? (?:has|had|have) .*\\d.*)$', 述文)):
        _讀述(m[1], 點, 題)
        return _讀述(m[2], 點, 題)
    if _讀比(述文, 點, 題):
        return
    if any((類 == '動' and v != '有' for 類, v in _整字(述文, 題))) and (not re.search('\\bequal\\b', 述文)):
        raise _不懂
    _讀述(述文, 點, 題, 問)

def _拔問(問: str) -> str:
    問 = 問.strip(' ?.')
    if (m := re.match('(?i)((?:after|if|when|once|before) [^,]+(?:, [^,]+)?), ((?:how|what|find) .+)$', 問)):
        return f'{m[1]}, {_拔問(m[2])}'
    if (m := re.match('(?i)how (?:many|much) (.+)$', 問)):
        return 'x ' + m[1]
    if (m := re.match('(?i)(?:what (?:is|was)|find) (.+)$', 問)):
        s = re.sub('(?i) in (?:liters|dollars|gallons|milliliters)$', '', m[1])
        return 'x ' + s
    raise _不懂

def 收尾(名, 行) -> str:
    return '\n'.join([f'名 {k} = {字} ; 量' for k, 字 in 名.items()] + ['名 物 = 東西 ; 物'] + 行)

def _寫(題: _題) -> tuple:
    名, 行, 格 = ({}, [], {})

    def 點(字):
        k = f'n{len(名) + 1}'
        名[k] = re.sub('\\W+', '_', 字)
        return k
    和 = lambda 整, 部: 行.append(f"t0 加總({', '.join((f'{x}.物' for x in [整, *部]))})")
    倍 = lambda a, b, k: 行.append(f't0 比較({a}, {b}, 物, 倍 {k})')
    定 = lambda a, v: 行.append(f't0 量({a}, 物, {v})')
    誰們 = 題.誰們
    for g in 誰們:
        格[g] = [點(f'{g}_起先')]
    量們 = []
    for i, e in enumerate(題.事):
        a = 點(f'第{i + 1}次')
        量們.append(a)
        if e.量[0] == '數':
            定(a, e.量[1])
        elif e.量[0] == '幾成':
            倍(a, 格[e.量[2]][0 if e.量[3] else -1], e.量[1])
        變 = dict(e.變)
        for g in 誰們:
            舊 = 格[g][-1]
            if g not in 變:
                格[g].append(舊)
                continue
            新 = 點(f'{g}_第{i + 1}次後')
            和(新, [舊, a]) if 變[g] > 0 else 和(舊, [新, a])
            格[g].append(新)

    def 位(時):
        if 時 is None:
            return 0
        if 時 == '末':
            return next((i for i, e in enumerate(題.事) if e.假), len(題.事))
        if isinstance(時, tuple):
            return 題.事.index(時[1])
        return 題.事.index(時) + 1

    def 全(n):
        if len(誰們) != n:
            raise _不懂
        return 誰們
    for 時, 類, *r in 題.述:
        i = 位(時)
        if 類 == '量':
            定2 = 點('題目給的')
            定(定2, r[1])
            倍(格[r[0]][i], 定2, 1)
        elif 類 in ('和', '群和'):
            t = 點('一共')
            定(t, r[1])
            和(t, [格[g][i] for g in (r[0] if 類 == '和' else 全(r[0]))])
        elif 類 in ('等', '群等'):
            g們 = r[0] if 類 == '等' and r[0] else 全(2 if 類 == '等' else r[0])
            for g in g們[1:]:
                倍(格[g][i], 格[g們[0]][i], 1)
        elif 類 == '群比':
            小, 大 = sorted(r[0])
            g們 = 全(2)
            if {'larger', 'smaller'} == set(g們):
                倍(格['larger'][i], 格['smaller'][i], 大 / 小)
            elif {'first', 'second'} == set(g們):
                倍(格['first'][i], 格['second'][i], r[0][0] / r[0][1])
            else:
                raise _不懂
        elif 類 == '倍':
            倍(格[r[0]][i], 格[r[1]][i], r[2])
        elif 類 == '差':
            行.append(f't0 比較({格[r[0]][i]}, {格[r[1]][i]}, 物, 差 {r[2]})')
    時, 誰, *他 = 題.所求
    if 他[:1] == ['加']:
        return (收尾(名, 行), f'{格[誰][位(時)]}.物 + {格[他[1]][位(時)]}.物', [f'{k}.物' for k in 名])
    if 他:
        return (收尾(名, 行), f'{格[誰][位(時)]}.物 - {格[他[0]][位(時)]}.物', [f'{k}.物' for k in 名])
    式 = 量們[題.事.index(時)] if 誰 is None else 格[誰][位(時)]
    return (收尾(名, 行), f'{式}.物', [f'{k}.物' for k in 名])

def 讀描述(描述: str) -> _題 | None:
    if re.search(_表['不碰'], 描述, re.I) or re.search('\\b(?:would|could|might|should)\\b(?! (?:make|be equal|have (?:equal|the same|twice|\\d)))', 描述):
        return None
    題 = _題()
    題.名單 = _名們(描述)
    for s in re.split('(?<=[.?!]) (?=[A-Z0-9])', 描述):
        if s.endswith('?'):
            return None
        s = re.sub(',? (?:and had no other changes|including (?:those|the ones|them)(?: that)? (?:he|she|they|it) (?:received|got|was given))', '', s)
        讀句(_起首(s, 題), 題)
    return 題

def _名們(文: str) -> set:
    常 = {'The', 'A', 'An', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'One', 'How', 'Find', 'What', 'After', 'Before', 'If', 'When', 'Once', 'She', 'He', 'They', 'It', 'Her', 'His', 'Their', 'Its', 'Both', 'Moving', 'Move', 'Removing', 'Adding', 'There', 'Then', 'Later', 'Next', 'In', 'On', 'At', 'All', 'Some', 'Half', 'And', 'But', 'So', 'Now', 'Today', 'Yesterday', 'Originally', 'Each', 'Another', 'Giving', 'Receiving', 'Transferring', 'Together', 'Altogether', 'Last', 'Selling', 'Losing', 'Buying', 'Finding', 'Taking', 'Eating', 'Spending', 'Winning'}
    import 每句出事實
    return {w for w in re.findall('\\b[A-Z][a-z]+\\b', 文) if w not in 常 | 每句出事實._句首功能詞()}

def _切(題文: str) -> tuple:
    文 = re.sub('\\s+', ' ', re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題文.strip())).replace('’', "'")
    m = re.match('(.+[.!]) ([A-Z].+)$', 文)
    return (m[1], m[2]) if m else (None, None)

def _讀(題文: str) -> _題 | None:
    描述, 問 = _切(題文)
    if not 描述 or re.search(_表['不碰'], 問, re.I) or (not (題 := 讀描述(描述))):
        return None
    題.名單 |= _名們(問)
    讀句(_拔問(問), 題, 問=True)
    if not 題.所求 or not 題.事 or (not 題.明說):
        return None
    說過 = {g for d in 題.述 for x in d[2:] for g in ([x] if isinstance(x, str) else x if isinstance(x, list) else [])} | {題.所求[1]}
    if any((len(e.變) == 1 and e.變[0][0] not in 說過 for e in 題.事)) and (not any((d[1].startswith('群') or (d[1] == '等' and (not d[2])) for d in 題.述))):
        return None
    形 = 題.述形 - {''}
    if len(題.述形) > 1 or (形 and (not 題.事形 <= 形)):
        return None
    if any((e.序 is not None for e in 題.事)):
        if any((e.序 is None for e in 題.事)) or any((d[0] not in (None, '末') for d in 題.述)):
            return None
        題.事.sort(key=lambda e: e.序)
    if (夾 := getattr(題, '夾', None)) and 題.事.index(夾[1]) != 題.事.index(夾[0]) + 1:
        return None
    return 題

def _起首(s: str, 題: _題) -> str:
    頭 = s.split(' ', 1)[0]
    return s if 頭 in 題.名單 else s[0].lower() + s[1:]

def _大數換成數字(題文: str) -> str | None:
    import 數
    for x in sorted(數.吃數(題文), key=lambda x: -x.起):
        if {w.rstrip('s') for w in re.findall('[a-z]+', x.字.lower())} & {*數詞.倍} and x.值.denominator == 1:
            if re.match('-[a-z]', 題文[x.迄:]):
                return None
            題文 = 題文[:x.起] + str(x.值) + 題文[x.迄:]
    return 題文

def 接(題文: str) -> dict | None:
    if (題文 := _大數換成數字(題文)) is None:
        return None
    try:
        題 = _讀(題文)
        if not 題:
            return None
        文, 式, 全 = _寫(題)
    except (_不懂, KeyError, IndexError, ValueError, StopIteration):
        return None
    import 交模擬算
    import 共用線
    import 因果模擬
    果們 = 因果模擬.模擬('\n'.join([文, f'問 {式}', *[f'問 {x}' for x in 全]]))
    值 = 交模擬算.轉成分數(果們[0].get('值')) if 果們[0].get('判') == '答' else None
    if 值 is None or 值 < 0:
        return None
    量 = _單(題.物 or '') in _度量
    for r in 果們[1:]:
        v = 交模擬算.轉成分數(r.get('值')) if r.get('判') == '答' else None
        if r.get('判') == '拒' or (v is not None and (v < 0 or (not 量 and v.denominator != 1))):
            return None
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': f'{文}\n問 {式}'}, 值, '前後帳', '變動前後各一格')
_度量 = {'liter', 'milliliter', 'gallon', 'cup', 'gram', 'kilogram', 'pound', 'ounce', 'dollar', 'meter', 'ton', 'quart', 'pint'}
自測例 = [('A tank contains 75 liters after a quarter of its water was removed. How much water did it contain before the removal?', '100'), ('Two boxes contain 70 balls altogether. Moving five balls from the first box to the second makes their counts equal. How many balls were in the first box originally?', '40'), ("Ada now has 26 coins. Ben had twice as many as Ada before she received 3 more. Find Ben's count before her receipt.", '46'), ('Ada gave Ben 7 cards. Ben now has 23 cards, including those he received. How many did Ben originally have?', '16'), ('Two boxes hold 84 balls. The first has twice as many as the second. How many balls must move from the first to the second to make the counts equal?', '14'), ("Ada has 14 coins. Ben has twice as many as Ada will have after receiving 5. Find Ben's current count.", '38'), ('Ada and Ben have 44 coins. If Ada gives Ben 3, both have equal counts. How many did Ada start with?', '25'), ('There are 148 peanuts in a jar. If Brock ate one-fourth of the peanuts and Bonita ate 29 peanuts, how many peanuts remain in the jar now?', None), ('A box has 20 balls after 5 blue balls were added. How many blue balls were in the box before?', None), ('Ada has 13 coins. She receives 5. How many coins does she have?', None), ('Tom needs 20 dollars before buying 3 books. How many books does Tom have?', None), ('Tom needs 20 books before buying 3 books. How many books does Tom have?', None), ('Tom had 30 stamps. He sold some and had 18 left. How many did he sell?', None), ('Tom gave 5 pens to Ben and twice that many to Sam. How many pens did Tom give to Sam?', None), ('Tom had 30 stamps. He sold some and kept 18. How many did he sell?', None), ('Mia had 50 dollars. She bought a book and had 38 dollars left. How much did she pay for the book?', None), ('Ada now has 13 coins. Ben received 5. How many did Ben have before?', None)]
if __name__ == '__main__':
    壞 = 0
    for q, 期 in 自測例:
        r = 接(q)
        if (r['答'] if r else None) != 期:
            壞 += 1
            print('✗', 期, r and r['答'], q)
    print(f'前後帳 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(1 if 壞 else 0)
