# -*- coding: utf-8 -*-
from __future__ import annotations
import contextvars
import json
import re
from fractions import Fraction as F
import 數詞
import 移轉字
import 載入
_表 = json.loads(載入.檔('概念/字表_先後.json').read_text(encoding='utf-8'))
_值 = _表['參考值']
_分字 = '|'.join(sorted(數詞.分母字, key=len, reverse=True))
_n = '(?:\\d+/\\d+|\\d+(?:\\.\\d+)?)'
_幾 = f'(?:(?P<b>\\d+)/(?P<c>\\d+)|(?P<p>\\d+(?:\\.\\d+)?)(?:%| percent)|(?P<n>\\d+(?:\\.\\d+)?)|(?:(?P<子>\\d+)[- ]|(?:an?|1) )?(?P<分>{_分字}))'
_不碰 = re.compile('\\b(?:each|every|per|average|ratio|probability|chance|years? (?:old|older|younger|ago)|taller|shorter|heavier|lighter|longer|faster|left|remain\\w*|discount|profit|interest|if [^,]* had|sells?|sold|buys?|bought|gives?|gave|loses?|lost|eats?|ate|spends?|spent|cost|costs|squared|digits?|consecutive|equally|area|perimeter)\\b|\\$', re.I)
_虛 = {'the', 'a', 'an', 'of', 'to', 'in', 'on', 'for', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'his', 'her', 'their', 'its', 'he', 'she', 'it', 'they', 'did', 'does', 'do', 'there', 'this', 'that', 'as', 'many', 'much', 'same', 'number', 'amount', 'only', 'own', 'at', 'by', 'with', 'what', 'how', 'but', 'and', 'also', 'all', 'sister', 'brother', 'friend', 'cousin'}
_挑 = contextvars.ContextVar('挑', default=0)
_兩讀 = contextvars.ContextVar('兩讀', default=None)

def _兩種(甲: str, 乙: str) -> int:
    if _兩讀.get() is not None and (甲, 乙) not in _兩讀.get():
        _兩讀.get().append((甲, 乙))
    return _挑.get()

class 讀不出(Exception):
    pass

def _單(w: str) -> str:
    from 一群分幾種 import _單 as 單
    return 單(w)
_名冊 = contextvars.ContextVar('量的式子_名冊', default=frozenset())

def _找名(題: str) -> frozenset:
    import 讀者寫行
    時 = {w for 組 in [讀者寫行.字表()['先後的月份'], *讀者寫行.字表()['先後的日子']] for w in 組}
    return frozenset((w for w in re.findall('(?<=[a-z,;] )[A-Z][a-z]+', 題) if w.lower() not in 時))

def _是名(w: str) -> bool:
    import 句子成分
    return bool(re.fullmatch('[A-Z][a-z]+', w)) and (w in _名冊.get() or 句子成分.是人名(w))
_還有式 = re.compile(f'\\b(?:twice|thrice|double|triple|quadruple|half|times|more|fewer|less|than|{_分字})\\b|\\d|%', re.I)
_人的 = {'age', 'weight', 'height', 'score', 'speed', 'did', 'does', 'do', 'has', 'have', 'had'}

def _複數(w: str) -> bool:
    import 文法部件
    return bool({'東西', '食物', '動物', '人', '容器', '植物', '穿戴'} & {*文法部件.型別(_單(w))})

def _鍵(片: str) -> frozenset:
    片 = 片.strip().rstrip('.,')
    if _還有式.search(片):
        raise 讀不出(片)
    if (m := re.match("^(?:[a-z ]* )?([A-Z][a-z]+)'s [a-z]+$", 片)) and _是名(m[1]):
        return frozenset([m[1]])
    if (m := re.search('\\b[a-z]+ (?:that |which )?(?:did )?([A-Z][a-z]+) ([a-z]+)$', 片)) and _是名(m[1]) and _是動(m[2]):
        return frozenset([m[1]])
    片 = re.sub("'s?\\b", '', 片)
    片 = re.split('\\b(?:in|on|at|there|he|she|they|it|you|I|that|which|who|from|during|of the|were|are|is|while|yesterday|today)\\b', re.sub('^(?:the |a |an |what )?(?:total )?(?:(?:number|amount) of )?', '', 片))[0].strip()
    詞 = 片.split()
    for i, w in enumerate(詞):
        後 = 詞[i + 1:]
        if _是名(w) and (not 後 or (len(後) <= 2 and (後[0] in _人的 or (_是動(後[0]) and (not (後[0].endswith('s') and _複數(後[0]))))))):
            return frozenset([w])
    字 = frozenset((_單(w.lower()) for w in re.findall('[A-Za-z]+', 片) if w.lower() not in _虛))
    if not 字 or len(字) > 4 or 字 <= {'month', 'week', 'year', 'day', 'time', 'morning', 'afternoon', 'evening', 'night', 'today', 'yesterday', 'last', 'first', 'second', 'third', 'next'} or re.search('\\d', 片):
        raise 讀不出(片)
    return 字

def _數(m) -> F:
    if m['b']:
        return F(int(m['b']), int(m['c']))
    if m['p']:
        return F(m['p']) / 100
    if m['n']:
        return F(m['n'])
    return F(int(m['子'] or 1), 數詞.分母字[m['分'].lower()])
_前綴 = [('多少', re.compile(f'^{_幾} (?:times )?(?P<前>(?:(?!(?:{_分字})\\b)[a-z]+ ){{0,2}}?)(?P<向>more|fewer|less)(?P<物>(?: [A-Za-z]+){{0,3}}?) than (?:did |does |do |what )?', re.I)), ('幾倍', re.compile(f'^(?:(?P<k>twice|thrice|double|triple|quadruple|half)|{_幾}(?P<次> times)?) (?:as (?:many|much|old|high|big|large)(?P<物>(?: [A-Za-z]+){{0,3}}?) as (?:did |does |do |there (?:are|were) )?|the (?:number|amount) of (?=\\S)|of (?=\\S)|(?=the |what |that |the sum|the total|\\d+ (?:more|less|fewer)|the |his |her |their |(?-i:[A-Z])|an? ))', re.I)), ('一堆', re.compile('^(?:the )?(?:(?:combined )?(?:sum|total|number)|combined [a-z]+)(?: number)?(?: of (?!.* and .* of )[a-z]+(?= (?:of|by|that|from|[A-Z])))?(?: (?:of|by|that|from|given by))? (?P<列>.+ and .+)$', re.I))]
_後綴 = re.compile(f'^(?P<甲>.+?),? (?:(?P<加>plus|and) (?P<a>{_n})(?: more| extra)?|(?P<減>minus|less) (?P<s>{_n}))$', re.I)

def 讀式(文: str, 底: int=0, 物們: list | None=None):
    文 = 文.strip().rstrip('.')
    物們 = 物們 if 物們 is not None else []
    for 名, 式 in _前綴:
        m = 式.match(文)
        if not m:
            continue
        if 名 == '一堆':
            return _堆(m['列'], 物們)
        if 名 == '幾倍' and m['n'] and (not m['次']):
            continue
        if m['物'] and m['物'].strip():
            物們.append(m['物'].strip())
        剩 = 文[m.end():]
        尾 = _後綴.match(剩)
        先內 = 尾 and _值['多少'] == _值[名] and (_兩種('先算前面的', '先算後面的') == 0)
        if 尾 and (_值['多少'] < _值[名] or 先內):
            裡 = _做(名, m, 讀式(尾['甲'], _值[名], 物們))
            return ('多', F(尾['a']), 裡) if 尾['加'] else ('少', F(尾['s']), 裡)
        return _做(名, m, 讀式(剩, _值[名], 物們))
    if (m := re.match('^(.+ and .+?)(?: (?:have|has|had|did|scored|made))? (?:' + '|'.join(_表['一堆的字']) + ')$', 文)) and _值['一堆'] >= 底:
        return _堆(m[1], 物們)
    if (尾 := _後綴.match(文)):
        裡 = 讀式(尾['甲'], _值['多少'], 物們)
        return ('多', F(尾['a']), 裡) if 尾['加'] else ('少', F(尾['s']), 裡)
    if re.fullmatch(_n, 文):
        return ('數', F(文))
    if re.search('\\d', 文):
        raise 讀不出(文)
    if (並 := re.match('^(.+?) and (.+)$', 文)) and 底 > _值['並列']:
        raise 讀不出('and 後面是另一件事：' + 並[2])
    return ('量', _鍵(文))

def _堆(列: str, 物們: list):
    們 = [讀式(x, _值['一堆'], 物們) for x in re.split(',? and |, ', 列)]
    式 = 們[0]
    for x in 們[1:]:
        式 = ('和', 式, x)
    return 式

def _做(名: str, m, 裡):
    if 名 == '多少':
        多 = m['向'].lower() == 'more'
        if m['n'] and re.match('^\\d+(?:\\.\\d+)? times ', m[0]):
            return ('倍', _數(m) if 多 else 1 / _數(m), 裡)
        if m['b'] and m['物'].strip():
            向, 分 = ('多' if 多 else '少', f"{m['b']}/{m['c']}")
            if _兩種(f"{向} {分} {m['物'].strip()}", f'{向}原本的 {分}') == 1:
                return ('倍', 1 + _數(m) if 多 else 1 - _數(m), 裡)
        if m['p'] or (m['分'] and (not m['前'].strip())):
            return ('倍', 1 + _數(m) if 多 else 1 - _數(m), 裡)
        return ('多' if 多 else '少', _數(m), 裡)
    倍 = 數詞.倍數詞.get((m['k'] or '').lower())
    return ('倍', F(倍) if 倍 else _數(m), 裡)

def _層(式) -> int:
    return 0 if 式[0] in ('量', '數') else 1 + max((_層(x) for x in 式[1:] if isinstance(x, tuple)))

def _鍵們(式) -> list:
    if 式[0] == '量':
        return [式[1]]
    return [k for x in 式[1:] if isinstance(x, tuple) for k in _鍵們(x)]

def _兩邊(s: str):
    if (m := re.match(f'^(?:(?:If|When) )?(?P<n>{_n}) is (?P<動>added|subtracted) (?:to|from) (?P<甲>.+?),? (?:the (?:result|answer|sum|difference) is|(?:it )?(?:gives|equals|is)) (?P<得>.+)$', s, re.I)):
        return (('多' if m['動'] == 'added' else '少', F(m['n']), 讀式(m['甲'])), 讀式(m['得']))
    if (m := re.match(f'^The (?:(?P<差>difference between (?P<甲>.+) and (?P<n>{_n}))|(?P<和>sum of (?P<丙>.+) and (?P<丁>.+?))) (?:is|equals) (?P<得>.+)$', s)):
        return (('少', F(m['n']), 讀式(m['甲'])) if m['差'] else ('和', 讀式(m['丙']), 讀式(m['丁'])), 讀式(m['得']))
    if (m := re.match(f'^(?:If )?(?P<式>{_n} (?:more|fewer|less) than .+?|(?:twice|half) .+?) (?:equals|gives|is|makes|matches) (?:the |exactly )*(?P<n>{_n})\\\\b'.replace('\\\\b', '\\b'), s, re.I)):
        return (讀式(m['式']), ('數', F(m['n'])))
    return None

def _照先後(文: str):
    動 = sorted(_表['動作'], key=len, reverse=True)
    m = re.match('^(?:If|When) (?:you|we|I|someone) (?:take (?P<起>(?!away)[^,]+?) and )?(?P<做>(?:' + '|'.join(動) + ')\\b.+?),? (?:you (?:get|have|end up with)|the (?:result|answer) is|it (?:is|equals)) (?P<得>.+)$', 文.rstrip('.'))
    if not m:
        return None
    式 = 讀式(m['起']) if m['起'] else None
    做 = re.sub('\\band then\\b|, then\\b', ' then', m['做'])
    for 段 in re.split(',? and |, | then ', re.sub(',? then (?!and)', ' then ', 做)):
        k = re.match('^(?P<動>' + '|'.join(動) + f')(?: (?P<數>{_n})(?: (?:to|from) (?P<甲>.+))?| (?P<乙>.+?)(?: by (?P<數二>{_n}))?)?(?: again)?$', re.sub('^(?:' + '|'.join(_表['接著做的字']) + ')\\b,? ', '', 段.strip()))
        if not k:
            raise 讀不出(段)
        種 = _表['動作'][k['動']]
        物 = k['甲'] or k['乙'] or ''
        if not re.fullmatch('(?:it|that|this|the result|the answer)?(?: again)?', 物):
            if 式 is not None:
                raise 讀不出(段)
            式 = 讀式(物)
        if 式 is None:
            raise 讀不出(段)
        數 = F(k['數'] or k['數二'] or 種[1]) if k['數'] or k['數二'] or len(種) > 1 else None
        if 數 is None:
            raise 讀不出(段)
        式 = {'倍': ('倍', 數, 式), '多': ('多', 數, 式), '少': ('少', 數, 式), '分': ('倍', 1 / 數, 式)}[種[0]]
    return (式, 讀式(m['得']))
_起 = f'(?:\\d|(?:an? )?(?:{_分字})\\\\b|(?:twice|thrice|double|triple|quadruple|half)\\b|the (?:sum|same)\\b)'.replace('\\\\b', '\\b')
_有幾個 = re.compile(f'^(?P<n>{_n})(?P<物>(?: (?!(?:more|fewer|less|than|times|as|percent|additional|extra|other|another)\\b)[A-Za-z-]+){{0,4}}?)(?: (?:in|on|at|during|from|yesterday|today|for|to)\\b[^\\d]*)?$')

def _切項(文: str) -> list:
    return [x for x in re.split(f',? (?:and|but) (?:also )?(?={_起})|, (?={_起})', 文) if x]

def _是動(w: str) -> bool:
    import 詞形
    return bool(詞形.動詞原形(w)) or w in ('is', 'are', 'was', 'were', 'has', 'have', 'had', 'did', 'does')

def _讀句(s: str, 前主: str):
    s = s.strip().rstrip('.')
    if (r := (_照先後(s) or _兩邊(s))):
        return ([(r[1], r[0])], 前主)
    if (m := (re.match(f'^(?P<前>.*?\\\\d.*?)(?:, (?:which|that) (?:is|was|were|equals) |\\\\s*[—–]\\\\s*(?:that is |that was |which is )?|, )(?P<後>(?:{_n}|{_n} times|{_n}%|twice|half|thrice|triple) .*\\\\b(?:than|as)\\\\b .+)$'.replace('\\\\', '\\'), s) if not _還有式.search(re.sub('\\d+', '', re.split(', (?:which|that) |—|–', s)[0])) else None)):
        出, 主 = _讀句(m['前'], 前主)
        後, _ = _讀句(('There are ' if not 出[0][0] or not _是名(出[0][0][0]) else 出[0][0][0] + ' has ') + m['後'], 主)
        if len(出) != 1 or len(後) != 1:
            raise 讀不出(s)
        return ([*出, (出[0][0], 後[0][1])], 主)
    s = re.sub('^(?:In|On|At|During|After|Before|From|For|This|Last|That|Over) [^,\\d]+, (?=\\S)', '', s)
    s = s[:1].upper() + s[1:]
    s = re.sub('\\b(?:only|exactly|just|about|a total of) (?=\\d)', '', s)
    m = re.search(f'(?:(?<= )|^){_起}', s, re.I)
    if not m:
        raise 讀不出(s)
    頭, 文 = (s[:m.start()].strip(), s[m.start():])
    詞 = 頭.split()
    名們 = [w for w in 詞 if _是名(re.sub("'s$", '', w))]
    if len(名們) > 1:
        raise 讀不出(s)
    if 名們:
        主 = re.sub("'s$", '', 名們[0])
    elif 詞 and 詞[0] in ('There', 'Here'):
        主 = ''
    elif 詞 and 詞[0] in ('He', 'She', 'They', 'It', 'We', 'I', 'You', 'That', 'This'):
        主 = 前主 or 詞[0]
    else:
        k = next((i for i in range(len(詞) - 1, 0, -1) if _是動(詞[i].lower())), len(詞))
        主 = ' '.join(詞[:k])
        if not 詞 or k == len(詞):
            raise 讀不出(s)
    出 = []
    for 項 in _切項(文):
        if (k := _有幾個.match(項)):
            出.append(([x for x in (主, (k['物'] or '').strip()) if x], ('數', F(k['n']))))
            continue
        物們 = []
        式 = 讀式(項, 0, 物們)
        if 式[0] == '量':
            raise 讀不出(s)
        出.append(([x for x in (主, 物們[0] if 物們 else '') if x], 式))
    return (出, 主 if 名們 else 前主)

class _算:

    def __init__(self, 問一題, 可分: bool=False):
        self.問, self.可分 = (問一題, 可分)

    def 問到(self, 題: str) -> F:
        果 = self.問(題)
        if 果['判'] != '答' or not re.fullmatch('\\d+(?:/\\d+)?' if self.可分 else '\\d+', str(果['答'])):
            raise 讀不出(題)
        return F(str(果['答']))

    def 做(self, 法: str, a: F, b: F) -> F:
        if a < 0 or b < 0 or (not self.可分 and (a.denominator != 1 or b.denominator != 1)):
            raise 讀不出('不是整數')
        if self.可分 and (a.denominator != 1 or b.denominator != 1 or 法 == '除'):
            if 法 in ('加', '減'):
                return self.問到(f"Tom has {a} cups of water. He {('gets' if 法 == '加' else 'uses')} {b} cups of water. How many cups of water does he have {('now' if 法 == '加' else 'left')}?") if b else a
            倍 = b if 法 == '乘' else 1 / b
            return self.問到(f'Tom has {a} cups of water. Ann has {倍} times as many cups of water as Tom. How many cups of water does Ann have?') if 倍 != 1 else a
        if 法 == '加':
            return self.問到(f'Tom has {a} marbles. He gets {b} more marbles. How many marbles does he have now?') if b else a
        if 法 == '減':
            return self.問到(f'Tom has {a} marbles. He gives away {b} marbles. How many marbles does he have left?') if b else a
        if 法 == '乘':
            return self.問到(f'There are {b} bags. Each bag has {a} marbles. How many marbles are there in all?') if b != 1 else a
        return self.問到(f'{a} marbles are shared equally among {b} children. How many marbles does each child get?') if b != 1 else a

    def 倍(self, k: F, v: F) -> F:
        return self.做('除', self.做('乘', v, F(k.numerator)), F(k.denominator))

    def 正(self, 式, 知: dict) -> F:
        if 式[0] == '數':
            return 式[1]
        if 式[0] == '量':
            return 知[式[1]]
        if 式[0] == '和':
            return self.做('加', self.正(式[1], 知), self.正(式[2], 知))
        v = self.正(式[2], 知)
        return self.倍(式[1], v) if 式[0] == '倍' else self.做('加' if 式[0] == '多' else '減', v, 式[1])

    def 倒(self, 式, 值: F, 知: dict) -> tuple:
        while 式[0] != '量':
            if 式[0] == '倍':
                值, 式 = (self.倍(1 / 式[1], 值), 式[2])
            elif 式[0] in ('多', '少'):
                值, 式 = (self.做('減' if 式[0] == '多' else '加', 值, 式[1]), 式[2])
            else:
                甲知 = all((k in 知 for k in _鍵們(式[1])))
                值, 式 = (self.做('減', 值, self.正(式[1] if 甲知 else 式[2], 知)), 式[2] if 甲知 else 式[1])
        return (式[1], 值)

def _袋(v: F) -> str:
    物 = 'marbles' if v.denominator == 1 else 'cups of water'
    return f'There are {v} {物} in a bag. How many {物} are in the bag?'

def _量東西(文: str) -> bool:
    import 換成問的單位
    們 = [w for w in re.findall('(?:(?<=\\d )|(?<=\\bmore )|(?<=\\bfewer )|(?<=\\bless ))([a-z]+)', 文) if w not in ('times', 'more', 'less', 'fewer', 'than', 'as', 'of', 'quarter', 'third', 'half')]
    return bool(們) and all((換成問的單位.倍(w, w) is not None for w in 們))

def _對(鍵: frozenset, 有: list):
    中 = [k for k in 有 if k == 鍵] or [k for k in 有 if 鍵 <= k or k <= 鍵]
    中 = 中 or [k for k in 有 if k & 鍵 and (not any((k & 鍵 & j for j in 有 if j != k)))]
    return 中[0] if len(中) == 1 else None

def _接起來(式們: list, 右鍵: list, 看主: bool) -> tuple:
    知, 關 = ({}, [])
    有 = list(dict.fromkeys(右鍵))
    兩頭 = [左 for 左, _ in 式們 if isinstance(左, list) and len(左) > 1]
    if not 看主 and any((_鍵(a[-1]) == _鍵(b[-1]) and a[0].lower() != b[0].lower() for i, a in enumerate(兩頭) for b in 兩頭[:i])):
        return ()
    for 左, 右 in 式們:
        if isinstance(左, list):
            if not 左:
                return ()
            鍵 = _鍵(左[0] if 看主 else 左[-1])
            左 = ('量', _對(鍵, 有) or 鍵)
            if 左[1] not in 有:
                有.append(左[1])
        if 右[0] == '數' and 左[0] == '量' and (len(式們) > 1):
            if 知.get(左[1], 右[1]) != 右[1]:
                return ()
            知[左[1]] = 右[1]
        else:
            關.append((左, 右))
    if len([1 for 左, 右 in 式們 if 右[0] == '數' and isinstance(左, list)]) > len(知):
        return ()
    合 = {k: _對(k, [x for x in 有 if x != k]) or k for k in 有}

    def 換鍵(式):
        return ('量', min(式[1], 合.get(式[1], 式[1]), key=lambda x: (len(x), sorted(x)))) if 式[0] == '量' else tuple((換鍵(x) if isinstance(x, tuple) else x for x in 式))
    知 = {換鍵(('量', k))[1]: v for k, v in 知.items()}
    關 = [(換鍵(a), 換鍵(b)) for a, b in 關]
    if any((set(_鍵們(a)) & set(_鍵們(b)) for a, b in 關)):
        return ()
    量們 = list(dict.fromkeys([*(k for 左, 右 in 關 for x in (左, 右) for k in _鍵們(x)), *知]))
    單 = len(關) == 1 and (not 知) and ('數' in (關[0][0][0], 關[0][1][0]))
    if 單 and 關[0][1][0] == '數':
        關 = [(關[0][1], 關[0][0])]
    if not 關 or (not 知 and (not 單)) or len(關) != len(量們) - len(知):
        return ()
    return (知, 關, 量們)

def _只買一次(題: str) -> str:
    買 = re.findall('\\b(?:buys?|bought)\\b', 題)
    return re.sub('\\b(?:buys?|bought) (?:a total of )?(?=\\d|[a-z]+teen\\b|[a-z]+ty\\b|a dozen)', 'has ', 題) if len(買) == 1 and (not re.search('\\$|\\b(?:dollars?|cents?|price|sells?|sold)\\b', 題)) else 題

def _換寫法(題: str) -> str:
    import 題文正規
    from 比例的說法 import _寫成數字
    出 = []
    句們 = [x.strip() for x in 題文正規.切句(_只買一次(題)) if x.strip()]
    for i, s in enumerate(句們):
        s = _寫成數字(s)
        if i < len(句們) - 1:
            if not _還有式.search(re.sub('\\bone\\b', '', s)) and len(句們) > 3 and re.match('^(?:He|She|They|It) (?:is|are|was|were) [a-z]+ing\\b', s):
                continue
            s = re.sub('^(?:Today|Yesterday|Now), (?=\\S)', '', s)
            s = re.sub('\\bthe same number of ([a-z]+(?: [a-z]+)?) as\\b', '1 times as many \\1 as', s)
            s = re.sub('\\b(\\d+) pairs of (?=[a-z])', lambda m: f'{int(m[1]) * 2} ', s)
            s = re.sub('\\b(\\d+) added to (?=\\d|twice|the |half)', '\\1 more than ', s)
            if (m := re.match('^(\\d.*\\bthan\\b.*|\\d+ times .*) (is|was|equals) ((?:the|his|her|their) number of [a-z ]+)\\.$', s)):
                s = f'{m[3][:1].upper()}{m[3][1:]} {m[2]} {m[1]}.'
        elif (m := re.match('^(?:Can|Could|Do) you [a-z ]*?(how many .+)\\?$', s)):
            s = f'H{m[1][1:]}?'
        出.append(s[:1].upper() + s[1:])
    return ' '.join(出)

def 先換(題: str, 問一題) -> str:
    if re.search('(?i)\\bhow old\\b[^?]*\\b(?:when|then|ago|later|from now|in \\w+ years?)\\b', 題):
        return ''
    們, 讀 = ([], [])
    記 = _兩讀.set(讀)
    try:
        for i in (0, 1):
            挑 = _挑.set(i)
            try:
                新 = _換(題, 問一題)
            finally:
                _挑.reset(挑)
            if i == 0 and (not 讀):
                return 新
            們.append(新)
    finally:
        _兩讀.reset(記)
    if len(讀) != 1 or not all(們):
        return ''
    果們 = [問一題(x) for x in 們]
    if any((x['判'] != '答' for x in 果們)):
        return ''
    答們 = [str(x['答']) for x in 果們]
    if 答們[0] != 答們[1]:
        from 事實種類 import 兩種都通
        raise 兩種都通(list(zip(讀[0], 答們)))
    return 們[0]

def _換(題: str, 問一題) -> str:
    import 句子成分
    import 題文正規
    from 比例的說法 import _寫成數字
    from 和差的認字 import 問成平句
    題 = re.sub('(?<=\\d) years old\\b', '', 題)
    題 = re.sub('\\b(?:(?:grows?|grew|rises?|rose) to|is|was) (\\d+(?:\\.\\d+)?(?:%| percent) of) (?:the (?:height|weight|length|size|mass|speed) of )?(?=(?:the |[A-Z]))', 'is \\1 ', 題)
    if not re.search('\\b(?:times|twice|thrice|double|triple|half|as many|as much|more|fewer|less|sum)\\b|\\bis \\d+(?:\\.\\d+)?(?:%| percent) of (?:the|[A-Z])', 題) or re.search('\\bat (?:least|most)\\b', 題):
        return ''
    if re.search('\\b(?:more|fewer|less|as many) [a-z]+ (?:than|as) (?:the )?other\\b', 題):
        return ''
    題 = _換寫法(題)
    import 換成問的單位
    量單 = [w for w in re.findall('(?<=\\d )[a-z]+', 題) if 換成問的單位.倍(w, w)]
    if any((換成問的單位.倍(量單[0], w) not in (None, 1) for w in 量單[1:])):
        return ''
    if _不碰.search(題):
        return ''
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 7 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    問 = 問成平句(句們[-1])
    身 = 句們[:-1]
    if (m := re.match('^(?:If|When|Given that) (.+), ((?:how|what)\\b.+\\?)$', 問)):
        身, 問 = ([*身, m[1][:1].upper() + m[1][1:] + '.'], m[2][:1].upper() + m[2][1:])
    身 = [y[:1].upper() + y[1:] for x in 身 for y in (re.split("(?<=[a-z\\d])(?<!^), (?:and |while |but )?(?=(?:[Tt]he )?[A-Z][a-z']+ (?:[a-z]+ )?[a-z]+ (?:\\d|half|twice|as|1/))|(?<=[a-z]) (?:and|while|but) (?=[A-Z][a-z']+ (?:[a-z]+ )?[a-z]+ (?:\\d|half|twice|as|1/))|,? (?:but|and|while) (?=there (?:are|were) )|,? (?:and|while|but) (?=(?:the|his|her|their) (?:[a-z]+ ){1,4}(?:\\d|half|twice|1/))|(?<=[a-z\\d]), (?=(?:the|his|her|their) (?:[a-z]+ ){1,4}(?:\\d|half|twice|1/))", re.sub('^(?:But|And|Then|Also),? ', '', x)) if not re.match('^(?:If|When) ', x) else [x])]
    if (m := re.match('^(Altogether|In total|In all|Together|Combined), (.+)\\?$', 問)):
        問 = m[2][:1].upper() + m[2][1:] + ' ' + m[1].lower() + '?'
    問 = re.sub('\\b(?:(?:all|the|those|these) )+(?:\\d+|whole) [a-z]+\\b', 'all of them', 問)
    問 = re.sub('\\b(?:the|all) \\d+(?=\\?| of them)', 'all of them', 問)
    if any((re.fullmatch('(?:[A-Z][a-z]+|If [A-Z][a-z]+)(?:, [A-Z][a-z]+)*,?\\.?', x.strip()) for x in 身)):
        return ''
    if re.search('\\d', 問) or not re.match('(?:How|What)\\b', 問):
        return ''
    if any((re.search('\\b(?:' + '|'.join([*_表['一堆的字'], 'in total', 'in all']) + ')\\b', x, re.I) and (not re.search('\\b(?:than|as)\\b', x)) for x in [*句們[:-1], *身])):
        return ''
    _名冊.set(_找名(' '.join([*身, 問])))
    if re.search('\\bweigh(?:s|ed)?\\b', 題):
        import 換成問的單位
        if any((換成問的單位.倍(w, w) is None for w in re.findall('(?<=\\d )([a-z]+)', ' '.join(身)) if w not in ('times', 'more', 'less', 'quarter', 'third', 'half', 'as'))):
            return ''
    try:
        式們, 前主 = ([], '')
        名們 = {w for x in 身 for w in re.findall('[A-Za-z]+', x) if _是名(w)}
        for s in 身:
            if not re.search('\\d|\\b(?:twice|thrice|double|triple|half|more|fewer|less|' + _分字 + ')\\b', s):
                continue
            if re.match('^(?:.*, )?\\d+ [a-z ]+\\.$', s) and int(re.search('\\d+', s)[0]) == len(名們) > 1:
                continue
            出, 前主 = _讀句(s, 前主)
            式們 += 出
        右鍵 = [k for 左, 右 in 式們 for k in _鍵們(右)]
        if not 右鍵:
            return ''

        def 是(片):
            try:
                return _鍵(片)
            except 讀不出:
                return frozenset()
        主們 = [是(左[0]) for 左, _ in 式們 if isinstance(左, list) and 左]
        物們 = [是(左[-1]) for 左, _ in 式們 if isinstance(左, list) and len(左) > 1]
        像主, 像物 = (len({k for k in 右鍵 if any((x and (x <= k or k <= x) for x in 們))}) for 們 in (主們, 物們))
        照人 = 像主 > 像物 or (像主 == 像物 and any((_是名(w) for k in 右鍵 for w in k)))
        for 看主 in (照人, not 照人):
            try:
                接 = _接起來(式們, 右鍵, 看主)
            except 讀不出:
                接 = ()
            if 接:
                break
        else:
            return ''
        知, 關, 量們 = 接
        照人 = 看主
        if (裝 := re.match('How many [a-z]+ of ([a-z]+)\\b', 問)) and 裝[1] not in ('the', 'them', 'these', 'those', 'his', 'her', 'their', 'all') and (_單(裝[1]) not in {_單(w) for w in re.findall('[a-z]+', ' '.join(身).lower())}):
            return ''
        只一層 = len(關) == 1 and max(_層(關[0][0]), _層(關[0][1])) <= 1
        if 只一層 and (物 := re.match('How many ([a-z]+)\\b', 問)) and (物[1] not in ('more', 'fewer', 'less')) and (_單(物[1]) not in {_單(w) for w in re.findall('[a-z]+', ' '.join(身).lower())}):
            return ''
        if 只一層 and 問一題(題).get('判') == '答':
            return ''
        算, 給 = (_算(問一題, _量東西(' '.join(身))), set(知))
        for _ in range(len(關)):
            for 左, 右 in 關:
                if 左[0] == '量' and 左[1] not in 知 and all((k in 知 for k in _鍵們(右))):
                    知[左[1]] = 算.正(右, 知)
                elif all((k in 知 for k in _鍵們(左))) and len([k for k in _鍵們(右) if k not in 知]) == 1:
                    k, v = 算.倒(右, 算.正(左, 知), 知)
                    知[k] = v
        if any((k not in 知 for k in 量們)):
            return ''
        問字 = {w if _是名(w) else _單(w.lower()) for w in re.findall('[A-Za-z]+', re.sub("'s\\b", '', 問))}
        問字 |= {w.lower() for w in 問字}
        合計 = re.search('\\b(?:in total|in all|altogether|total|combined|together|all of them)\\b', 問) is not None
        if (m := re.match('^How many (?:more|fewer) .+? than (.+)\\?$', 問)):
            後 = [k for k in 量們 if _對(k, [_鍵(m[1])])]
            前 = [k for k in 量們 if k not in 後 and k & {w if _是名(w) else _單(w.lower()) for w in re.findall('[A-Za-z]+', 問[:m.start(1)])} - set().union(*後)] if len(後) == 1 else []
            if len(前) != 1 or 合計:
                return ''
            a, b = sorted((知[前[0]], 知[後[0]]), reverse=True)
            v = 算.做('減', a, b)
            return _袋(v)
        if re.search('\\b(?:more|fewer|less|difference|additional|another|left|need\\w*)\\b', 問):
            return ''
        不知 = [k for k in 量們 if k not in 給]
        中 = [k for k in 不知 if k <= 問字] or [k for k in 不知 if k & 問字]
        if (點名 := {w for w in 名們 if w in 問字 and 句子成分.是人名(w)}) and 中 and (not any((點名 & k for k in 中))) and any((點名 & k for k in 給)):
            return ''
        if len(中) > 1:
            高 = max((len(k & 問字) / len(k) for k in 中))
            中 = [k for k in 中 if len(k & 問字) / len(k) == 高]
        共 = frozenset.intersection(*量們) if len(量們) > 1 else frozenset()
        if 共 & 問字 and (not any((k - 共 & 問字 for k in 量們))):
            合計 = True
        if 合計 or (not 名們 & set(re.findall('[A-Za-z]+', 問)) and 照人 and re.search('\\bthey\\b', 問)):
            if len({x for s in 身 if re.search('\\d', s) for w in re.findall('[a-z]+', s) if (x := 移轉字.得失(w))}) > 1:
                return ''
            點 = [k for k in 量們 if k <= 問字]
            if 0 < len(點) < len(量們):
                return ''
            if len([w for w in 名們 if 句子成分.是人名(w)]) > 1 and (not 照人):
                return ''
            v = 知[量們[0]]
            for k in 量們[1:]:
                v = 算.做('加', v, 知[k])
            return _袋(v)
        if len(中) != 1:
            return ''
        return _袋(知[中[0]])
    except 讀不出:
        return ''
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
