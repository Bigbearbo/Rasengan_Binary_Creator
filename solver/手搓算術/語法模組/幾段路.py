# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _式(類: str) -> str:
    return f"\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b"

def _有(類: str, 文: str):
    return re.search('(?i)' + _式(類), 文)

def 走一樣遠(文: str) -> bool:
    return bool(_有('一樣遠', 文))

def _風水不動(文: str):
    from 基本.查 import 字式
    return re.search(f"(?i)\\b(?:{字式('沒在流')})[ -](?:air|water)\\b", 文)

class _聽不懂(Exception):
    pass

def _寫(值: F) -> str:
    import 換成問的單位
    if 值 <= 0:
        raise _聽不懂
    母 = 值.denominator
    for 質 in (2, 5):
        while 母 % 質 == 0:
            母 //= 質
    if 母 != 1:
        raise _聽不懂
    return 換成問的單位._寫數(值)

def _寫不成(值: F) -> bool:
    try:
        return not _寫(值)
    except _聽不懂:
        return True

def _清(題: str) -> str:
    import 單位換算
    import 換成問的單位
    import 長方水箱
    文 = 換成問的單位.寫全(單位換算.速率全名(re.sub('\\s+', ' ', re.sub('(?<=\\d)(?=(?:km|miles?|meters?|kilometers?|hours?|minutes?|mph)\\b)', ' ', re.sub('\\([^()]*\\)', ' ', 題))).strip()))
    文 = re.sub('\\b(miles?|feet|meters?|kilometers?|km|m)/(second|minute|hour)\\b', '\\1 per \\2', 文)
    文 = 長方水箱.寫成數(re.sub('(?i)\\b(?:an? |1 |one )?half(?: of)?(?: an?| of an)?[ -](hour|minute)\\b', '0.5 \\1s', 文))
    文 = re.sub('(?i)\\b(\\d+) and (?:a|one|1)[ -](?:half|1/2) (?=(?:hour|minute|mile)s\\b)', '\\1.5 ', 文)
    文 = re.sub('\\b(\\d+(?:\\.\\d+)?) hours? and (\\d+) minutes?\\b', lambda m: f'{_寫(F(m[1]) + F(m[2]) / 60)} hours' if int(m[2]) % 3 == 0 else m[0], 文)
    return re.sub('(?i)\\b(first|next|last|takes?|took|lasts?|lasted|for an?|in an?|1|one|for the next) (hour|minute)\\b(?! (?:later|after|before|earlier))', lambda m: f"{re.sub('(?i) ?(?:an?|1|one)$', '', m[1])} 1 {m[2]}s".strip(), 文)

def _幾倍(字: str) -> F:
    import 數詞
    字 = 字.lower()
    return F(數詞.倍數詞[字]) if 字 in 數詞.倍數詞 else F(list(數詞.一到(12)).index(w) + 1 if (w := 字.split()[0]) in 數詞.一到(12) else w)

def _詞們(句: str) -> list:
    import 兩個在動
    出 = []

    def 沒數(式, 種, 值):
        出.extend(((m.start(), m.end(), 種, 值(m), '') for m in re.finditer('(?i)' + 式, 句)))
    import 數詞
    倍 = '|'.join([*數詞.倍數詞, f"(?:{'|'.join(list(數詞.一到(12))[1:])}|\\d+) times"])
    沒數(f'\\b(?P<倍>{倍}) as long\\b', '時', lambda m: ('倍', _幾倍(m['倍'])))
    沒數(f'\\b(?P<倍>{倍}) (?:the|that|his|her|its) (?:average )?(?:speed|pace|rate)\\b|\\b(?P<二>{倍}) as fast\\b', '速', lambda m: ('倍', _幾倍(m['倍'] or m['二'])))
    沒數(f'\\b(?P<倍>{倍}) (?:as far|the distance|that distance)\\b', '長', lambda m: ('倍', _幾倍(m['倍'])))
    沒數(_式('一樣快'), '速', lambda m: ('倍', F(1)))
    沒數(_式('一樣遠'), '長', lambda m: ('倍', F(1)))
    沒數(_式('全程的一半'), '半', lambda m: ('半',))
    沒數(_式('剩下的路'), '半', lambda m: ('餘',))
    for 起, 迄, 值, 種, 單 in 兩個在動.數們(句):
        if any((a <= 起 < b for a, b, *_ in 出)):
            continue
        if 種 == '個':
            if 句[起:迄].lower() in ('first', 'second') or re.match('(?i)(?:first|second)\\b', 句[起:]):
                continue
            raise _聽不懂
        出.append((起, 迄, 種, F(str(值)), 單))
    出.sort(key=lambda x: x[0])
    return [x for i, x in enumerate(出) if not any((y is not x and y[0] <= x[0] and (x[1] <= y[1]) and ((y[0], y[1]) != (x[0], x[1])) for y in 出))]

def _名(片: str, 句頭: bool) -> str:
    import 文法部件
    if (m := re.search("\\b[A-Z][a-z]+'s [a-z]+\\b(?= (?:can |will )?(?:[a-z]+s|[a-z]+ed|drove|ran|rode|[a-z]+)\\b(?<!to))", 片)):
        return m[0]
    for m in re.finditer('\\b[A-Z][a-z]+\\b', 片):
        if not (句頭 and m.start() == 0) or ('人' in 文法部件.型別(m[0]) and m[0] not in ('He', 'She', 'They', 'It')):
            if m[0] not in _字()['不是名字'] and (not _有('星期', m[0])):
                return m[0]
    if re.search('(?i)\\banother(?= (?:[a-z]+s|[a-z]+ed|began|left)\\b)', 片):
        return 'another'
    if (m := re.search('(?i)\\b(?:(?:his|her|their) (?:friend |brother |sister )?[A-Za-z]+|another [a-z]+|the (?:other|second|first) (?!half|part|leg|hour|day|time|trip|\\d)[a-z]+)\\b(?= (?:[a-z]+s|[a-z]+ed|drove|ran|can|leaves|is)\\b)', 片)):
        return m[0].lower()
    return ''

def _動作(句: str) -> str:
    import 詞形
    們 = [詞形.動詞原形(m[1]) or m[1] for m in re.finditer('(?<!the )(?<!\\ba )(?<!his )(?<!her )(?<!same )\\b([a-z]+)\\b', 句)]
    return next((w for w in 們 if _有('怎麼去', w)), '')

def _在走(句: str) -> bool:
    import 兩個在動
    return bool(_有('花時間', 句)) or any((兩個在動.會走(w) for w in re.findall('\\b[a-z]+\\b', 句)))

def _不同事(甲: str, 乙: str) -> bool:
    a, b = (_動作(甲), _動作(乙))
    return bool(a and b and (a != b))

class _表:

    def __init__(self, 問):
        self.段, self.全, self.問一題, self.風, self.誰, self.長位, self.時位, self.全誰 = ([], {}, 問, None, '', '', '', '')

    def 定單位(self, 詞們, 問句):
        import 換成問的單位 as 換
        長 = [m[1] for m in [re.search('(?i)\\bhow many (?:more |fewer |total )?([a-z]+)', 問句), re.search('(?i)\\b(?:how far(?: apart)?|distance(?: between them)?) in ([a-z]+)\\b', 問句), re.search('(?i)\\bin ([a-z]+)(?: per [a-z]+)?\\?$', 問句)] if m]
        自 = [單.split()[0] for _, _, 種, _, 單 in 詞們 if 種 in ('速', '長') and 單]
        問時 = re.findall('(?i)\\b(?:per|an|each|every) (hour|minute|second)\\b', 問句)
        時 = [*問時, *(單.split()[-1] if 種 == '速' else 單 for _, _, 種, _, 單 in sorted(詞們, key=lambda x: x[2] != '速') if 種 in ('速', '時') and 單)]
        if not 自:
            raise _聽不懂
        時 = 時 or ['hours']
        self.長位 = next((x for x in 長 if 換.倍(x, 自[0]) is not None), 自[0])
        self.時位 = 時[0] if 問時 or any((種 == '速' and 單 for _, _, 種, _, 單 in 詞們)) else next((x for x in 時 if x.startswith('hour')), 時[0])
        self.要時 = next((x for x in 長 if 換.倍(x, 時[0]) is not None), 時[0])

    def 倍(self, 從, 到):
        import 換成問的單位 as 換
        if (n := 換.倍(從, 到)) is None:
            raise _聽不懂
        return n

    def 換(self, 種, 值, 單):
        if not isinstance(值, F):
            return 值
        if 種 == '速':
            return 值 * self.倍(單.split()[0], self.長位) / self.倍(單.split()[-1], self.時位)
        return 值 * self.倍(單, self.長位 if 種 == '長' else self.時位)

    def 算(self, 句: str) -> F:
        果 = self.問一題(句)
        if 果['判'] != '答':
            raise _聽不懂
        return F(str(果['答']))

    def 補(self, 段):
        長, 時 = (self.長位, self.時位)
        單 = re.sub('s$', '', 時)
        if '長' not in 段 and '速' in 段 and ('時' in 段):
            if 時.startswith('hour') and (段['時'] * 60).denominator == 1 and _寫不成(段['時']):
                段['長'] = self.算(f"Tom drives {_寫(段['速'] / 60)} {_多(長)} per minute for {_寫(段['時'] * 60)} minutes. How many {_多(長)} does Tom drive?")
                return 段
            段['長'] = self.算(f"Tom drives {_寫(段['速'])} {_多(長)} per {單} for {_寫(段['時'])} {_多(時)}. How many {_多(長)} does Tom drive?")
        elif '時' not in 段 and '速' in 段 and ('長' in 段):
            段['時'] = self.算(f"Tom drives {_寫(段['長'])} {_多(長)} at {_寫(段['速'])} {_多(長)} per {單}. How many {_多(時)} does Tom drive?")
        elif '速' not in 段 and '長' in 段 and ('時' in 段):
            段['速'] = self.算(f"Tom drives {_寫(段['長'])} {_多(長)} in {_寫(段['時'])} {_多(時)}. How many {_多(長)} per {單} does Tom drive?")
        return 段

    def 差(self, 甲, 乙) -> F:
        return self.算(f'Tom has {_寫(甲)} points. Tom loses {_寫(乙)} points. How many points does Tom have now?') if 甲 > 乙 else self.不行()

    def 和(self, 們) -> F:
        return 們[0] if len(們) == 1 else self.算(' '.join((f'Tom drives {_寫(x)} miles.' for x in 們)) + ' How many miles does Tom drive in all?')

    def 不行(self):
        raise _聽不懂

def _多(單: str) -> str:
    import 兩個在動
    return 兩個在動.幾個的(單)

def _讀(句們: list, 表: _表, 問的: bool=False) -> None:
    for 句 in 句們:
        詞們, 前迄, 新句 = (_詞們(句), 0, True)
        import 每項乘幾次
        主 = '' if 問的 or not 詞們 else 每項乘幾次.主詞(句)
        主 = '' if re.search('\\baway\\b', 句) or ' and ' in 主 or _有('路上的話', 主) or _有('水和風', 主) or re.search('\\d|\\b(?:first|second|next|last)\\b', 主) or all((w.title() in _字()['不是名字'] for w in 主.split())) else 主
        for i, (起, 迄, 種, 值, 單) in enumerate(詞們):
            前, 後 = (句[前迄:起], 句[迄:詞們[i + 1][0] if i + 1 < len(詞們) else len(句)])
            值 = 表.換(種, 值, 單) if 種 != '半' else 值
            誰 = _名(前, 前迄 == 0) or (主 if 前迄 == 0 else '')
            換人 = bool(誰 and 表.誰 and (誰 != 表.誰))
            表.誰 = 誰 or 表.誰
            if 種 == '速' and (_有('水和風', 前[-40:]) or re.match('(?i) (?:[a-z]+ )?' + _式('水和風'), 後)):
                if 表.風 is not None:
                    raise _聽不懂
                表.風, 前迄 = (值, 迄)
                continue
            if 種 == '長' and isinstance(值, F) and (not 問的) and (種 not in 表.全) and re.search('(?i)' + _式('要走的全程') + '(?: [a-z]+){0,3} $', 前):
                表.全[種], 前迄, 表.全誰 = (值, 迄, 誰)
                continue
            if 種 in ('長', '時') and isinstance(值, F) and (not (問的 and any((d.get(種) == 值 for d in 表.段)))) and (re.match('(?i),? (?:[a-z]+ )?' + _式('一趟'), 後) or re.search('(?i)(?:^|\\b(?:the|an?|his|her|their|its|this|that)\\b(?: [a-z0-9.-]+){0,3}?) ' + _式('一趟') + ' (?:is|was|takes|took|lasts|lasted|covers|will take|will be|for|of' + ('|in' if 表.全 else '') + ')(?: exactly| about)? $', 前)) and (種 not in 表.全) and (not _有('一樣遠', 前)):
                表.全[種], 前迄 = (值, 迄)
                continue
            if 種 == '時' and isinstance(值, F) and (_有('沒在走', 前) or _有('沒在走', re.split('[,;]| and ', 後)[0])):
                if _有('算在裡面', 前):
                    raise _聽不懂
                表.段.append({'歇': True, '時': 值, '誰': 表.誰, '問': 問的})
                前迄 = 迄
                continue
            if 種 == '時' and isinstance(值, F) and _有('他們', 前) and (len((只 := [d for d in 表.段 if set(d) & {'速', '時', '長', '半'} == {'速'}])) == 2):
                for d in 只:
                    d['時'] = 值
                前迄 = 迄
                continue
            if 種 == '時' and (not 問的) and (len(詞們) == 1) and 表.段 and (not _在走(句)):
                raise _聽不懂
            if _有('他們', 前):
                raise _聽不懂
            現 = 表.段[-1] if 表.段 else None
            上 = 現
            格 = {'半': '半'}.get(種, 種)
            夠了 = lambda d: sum((k in d for k in ('速', '時', '長', '半'))) >= 2
            if 現 is None or (問的 and (not 現['問'])) or 現.get('歇') or 換人 or (格 in 現) or 夠了(現) or (新句 and 現.get('句') != 句 and (len(詞們) > 1 or (種 != '速' and '速' not in 現) or _有('然後', 前))) or (現.get('誰') != 表.誰):
                現 = {'誰': 表.誰, '句': 句, '問': 問的}
                表.段.append(現)
            elif 現.get('句') != 句 and _不同事(現['句'], 句):
                raise _聽不懂
            if isinstance(值, tuple) and 值[0] == '倍':
                比 = next((d for d in reversed(表.段[:-1] if 現 is 表.段[-1] else 表.段) if not d.get('歇')), None)
                if 比 is None:
                    raise _聽不懂
                值 = 表.補(比).get(種)
                if 值 is None:
                    raise _聽不懂
                值 = 值 * 詞們[i][3][1]
            現[格] = 值
            新句, 前迄 = (False, 迄)

def _攤(表: _表) -> None:
    半們 = [d for d in 表.段 if '半' in d]
    if not 半們:
        return
    if not 表.全 and 表.段[0] not in 半們 and (len((有 := [k for k in ('時', '長') if k in 表.段[0]])) == 1) and ('速' not in 表.段[0]):
        表.全[有[0]] = 表.段.pop(0)[有[0]]
    if len(表.全) != 1:
        raise _聽不懂
    (種, 全), = 表.全.items()
    for d in 半們:
        if d['半'] == ('半',):
            d[種] = 全 / 2
    for d in 半們:
        if d['半'] == ('餘',):
            別 = [x for x in 表.段 if x is not d and (not x.get('問空'))]
            d[種] = 表.差(全, 表.和([表.補(x)[種] if 種 in 表.補(x) else 表.不行() for x in 別]))

def _問哪種(問: str) -> str:
    問 = re.sub('(?i), in [a-z ]+(?=[,?])', '', 問)
    if _有('問平均', 問) and (not re.search('(?i)\\b(?:how fast|what speed)\\b.*\\baverage\\b', 問)):
        return '平均'
    if re.search('(?i)\\bapart\\b|\\bseparation\\b|\\bbetween them\\b', 問):
        return '離多遠'
    if re.search("(?i)\\bhow many [a-z]+ (?:per|an?|each|every) (?:hour|minute|second)\\b|\\bhow fast\\b|\\b(?:at )?what (?:speed|rate)\\b|\\bwhat (?:is|was|must be|should be) (?:[a-z']+ ){1,3}speed\\b", 問):
        return '多快'
    import 兩個在動
    m = re.search('(?i)\\b(?:how|what) (?:(?P<遠>far|much (?:farther|further))|(?P<久>long|much (?:longer|more time|less time|time))|many (?P<更>(?:more|fewer|total) )?(?P<單>[a-z]+))\\b', 問)
    if not m:
        if re.search('(?i)\\bwhat (?:is|was) (?:the|his|her|its) (?:total )?(?:(?:travel|driving|walking|riding|elapsed) time|time|duration(?: of (?:the|his|her|its) [a-z ]+)?)\\b', 問):
            return '久'
        return '遠' if re.search('(?i)\\bwhat total distance\\b|\\bwhat (?:is|was) the (?:(?:total|remaining|difference in) )?(?:distance|miles|kilometers)\\b', 問) else ''
    return '遠' if m['遠'] or (m['單'] and 兩個在動.是長度(m['單'])) else '久' if m['久'] or (m['單'] and 兩個在動.是時間(m['單'])) else ''

def _問別的(問: str, 身: str) -> bool:
    身 = 身.lower()
    有 = lambda w: w in 身 or re.sub('s$', '', w) in 身 or re.search('(?i)^' + _式('路上的話'), w)
    if any((not 有(w.lower()) for w in re.findall('(?i)\\b(?:the|his|her|its|their|an?) ([a-z]+)', 問))) or any((not 有(w.lower()) for w in re.findall('\\b[A-Z][a-z]+\\b', 問[1:]))):
        return True
    哪段 = {m.lower() for m in re.findall('(?i)\\bon the ([a-z]+)', 問)}
    return bool(哪段 and 哪段 != {m.lower() for m in re.findall('(?i)\\bon the ([a-z]+)', 身)} or (_有('星期', 問) and _有('星期', 身)))

def 先算(題: str, 問一題) -> str:
    if re.search('[\\u4e00-\\u9fff$%:]', 題) or not re.search('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\\b', 題):
        return ''
    try:
        return _先算(題, 問一題)
    except _聽不懂:
        return ''

def _先算(題: str, 問一題) -> str:
    import 題文正規
    文 = re.sub('(?i)\\b(?:Their|The) (?:separation|distance between them|gap) (?:increases|grows|widens) at [^.]*\\. ?', '', _清(題))
    if not re.search(f"(?i)\\d [a-z]+ of (?:an?|the|his|her) \\d+(?:\\.\\d+)?[ -][a-z]+ {_式('一趟')}", 文) and (not re.search('(?i)(?:miles|meters|feet|yards|blocks|inches|kilometers) (?:per|an?|each|every) [a-z]+', 文)) and (not re.search('(?i)\\bspeed\\b|\\brate\\b|\\bpace\\b', 文)):
        return ''
    if _有('看不懂', 文):
        return ''
    *句, 問 = 題文正規.切句(文)
    import 問句讀法
    問 = re.sub(f"(?i)^(?:{'|'.join((re.escape(w) for w in 問句讀法.載()['命令詞']))}) ((?:its|the|his|her|their) [^?]+?)[.?]$", 'What is \\1?', 問)
    if not 句 or not 問.endswith('?'):
        return ''
    if (m := re.match('(?i)if (?P<件>[^?]*?), (?P<問>(?:how|what|at what) [^?]*\\?)$', 問)) and (not _有('換成', m['件'])):
        句, 問 = ([*句, m['件'][0].upper() + m['件'][1:] + '.'], m['問'])
    種 = _問哪種(問)
    if re.search(f"(?i)\\b(?:first|second|third|fourth) (?:{'|'.join(__import__('基本.查', fromlist=['用處的字']).用處的字('一段路'))})\\b", 問):
        return ''
    if not 種 or _問別的(問, ' '.join(句)):
        return ''
    import 兩個在動
    身的 = [x for s in 句 for x in _詞們(s)]
    問的 = _詞們(問)
    表 = _表(問一題)
    表.文 = 文
    表.定單位([*身的, *問的], 問)
    _讀(句, 表)
    原來有風 = 表.風 is not None
    段前 = len(表.段)
    _讀([問], 表, True)
    if 表.風 is not None and (原來有風 or _風水不動(' '.join(句))):
        順, 逆 = (_有('順著', 文), _有('逆著', 文))
        if bool(順) == bool(逆) or len([d for d in 表.段[:段前] if '速' in d]) != 1:
            return ''
        d = next((d for d in 表.段[:段前] if '速' in d))
        if 逆 and d['速'] <= 表.風:
            from 事實種類 import 分不清, 題目沒說
            raise 分不清(題目沒說('逆向抵消了自己的速度，走不到前面的目的地'))
        d['速'] = 表.和([d['速'], 表.風]) if 順 else 表.差(d['速'], 表.風)
    只問回 = bool(re.search('(?i)\\b(?:return (?:journey|trip|leg)|way back)\\b', 問) and (not _有('一共', 問)) and (not re.search('(?i)\\bround trip\\b', 問)))
    if 種 != '多快':
        表.段[段前:] = [d for d in 表.段[段前:] if set(d) & {'速', '時', '長', '半'} != {'半'} and (not (只問回 and set(d) & {'速', '時', '長', '半'} == {'長'}))]
    新, 段 = (表.段[段前:], 表.段[:段前])
    _攤(表) if not (種 == '多快' and 新) else None
    return _寫題(表, 種, 問, [d for d in 段 if d in 表.段], 新)

def _寫題(表: _表, 種: str, 問: str, 段: list, 新: list) -> str:
    長, 時 = (_多(表.長位), _多(表.時位))
    單 = re.sub('s$', '', 時)
    走 = [d for d in 段 if not d.get('歇')]
    歇 = [d for d in 段 if d.get('歇')]
    誰們 = list(dict.fromkeys((d['誰'] for d in 走)))
    if 表.全誰 and any((d['誰'] != 表.全誰 for d in 走)):
        return ''

    def 齊(d):
        表.補(d)
        if not all((k in d for k in ('速', '時', '長'))):
            raise _聽不懂
        return d

    def 那格(d, 格):
        表.補(d)
        return d[格] if 格 in d else 表.不行()

    def 時字(v):
        return _寫(v * 表.倍(表.時位, 表.要時))
    要 = _多(表.要時)

    def 一共遠(們):

        def 一段(d):
            原樣 = '長' not in d and '速' in d and ('時' in d) and (not _寫不成(d['時'])) and (not _寫不成(d['速']))
            return f"Tom drives {_寫(d['速'])} {長} per {單} for {_寫(d['時'])} {時}." if 原樣 else f"Tom drives {_寫(那格(d, '長'))} {長}."
        return ' '.join((一段(d) for d in 們)) + f" How many {長} does Tom drive{(' in all' if len(們) > 1 else '')}?"

    def 一共久(們):
        return ' '.join((f"Tom drives for {時字(那格(d, '時') if not d.get('歇') else d['時'])} {要}." for d in 們)) + f' How many {要} does Tom drive in all?'
    if len(新) > 1 or any((d.get('歇') for d in 新)):
        return ''
    問段 = 新[0] if 新 else None
    if 走 and len(誰們) == 1 and (做 := _動作(問)) and (都 := ({_動作(d['句']) for d in 走} - {''})) and (做 not in 都 or len(都) > 1):
        走 = [d for d in 走 if _動作(d['句']) == 做] if 做 in 都 else 表.不行()
    if 種 == '平均' and len(誰們) == 1 and (not 問段) and (len(走) > 1):
        全遠, 全久 = (表.和([齊(d)['長'] for d in 走]), 表.和([d['時'] for d in 走]))
        if 歇:
            if _有('算進去', 問):
                全久 = 表.和([全久, *(d['時'] for d in 歇)])
            elif not _有('不算進去', 問):
                return ''
        return f'Tom drives {_寫(全遠)} {長} in {_寫(全久)} {時}. How many {長} per {單} does Tom drive?'
    if 種 == '離多遠':
        if 問段 and set(問段) & {'速', '時', '長', '半'} == {'時'} and (len(走) == 2) and (not any(('時' in d for d in 走))):
            for d in 走:
                d['時'] = 問段['時']
            問段 = None
        if len(走) != 2 or 問段 or 歇 or (not _有('同一個地方', 表.文)) or re.search('(?i)\\b(?:later|head start)\\b', 表.文):
            return ''
        甲, 乙 = sorted((齊(d)['長'] for d in 走), reverse=True)
        if _有('反方向', 表.文):
            return f'Tom drives {_寫(甲)} {長}. Tom drives {_寫(乙)} {長}. How many {長} does Tom drive in all?'
        return f'Tom has {_寫(甲)} points. Sam has {_寫(乙)} points. How many more points does Tom have than Sam?' if _有('同方向', 表.文) and 甲 >= 乙 else ''
    if _有('省下', 問) and set(表.全) == {'長'} and (len(走) == 2) and all((set(d) & {'速', '時', '長', '半'} == {'速'} for d in 走)):
        for d in 走:
            d['長'] = 表.全['長']
        走.sort(key=lambda d: -d['速'])
        誰們 = [*誰們, '']
    相差 = re.search('(?i)\\bdifference\\b', 問)
    差 = 相差 or (re.search('(?i)\\b(?:more|fewer|farther|further|longer|less|save[sd]?)\\b', 問) and re.search('(?i)\\bthan\\b|\\bsave[sd]?\\b', 問))
    比誰 = [n for n in 誰們 if n and re.search(f'\\b{re.escape(n)}\\b', 問)]
    if not 差 and len(誰們) == 2 and (len(比誰) == 1) and (種 in ('遠', '久')) and re.search('(?i)\\bhow (?:much|many) (?:more|farther|further|longer)\\b', 問):
        差, 問 = (True, f'{問[:-1]} than {next((n for n in 誰們 if n not in 比誰))}?')
    if 種 in ('遠', '久') and 差 and (not 問段) and (not 歇):
        格 = {'遠': '長', '久': '時'}[種]
        if _有('省下', 問) and 表.全:
            甲, 乙 = (齊(d)[格] for d in 走)
        elif len(誰們) == 2 and (先 := [n for n in 誰們 if re.search(f'\\b{re.escape(n)}\\b', 問)]) and (len(先) == 2):
            先.sort(key=lambda n: 問.find(n))
            甲, 乙 = (表.和([齊(d)[格] for d in 走 if d['誰'] == n]) for n in 先)
        elif len(誰們) == 1 and len(走) == 2 and re.search('(?i)\\bfirst\\b.*\\b(?:second|last|next)\\b', 問):
            甲, 乙 = (齊(d)[格] for d in 走)
        else:
            return ''
        if re.search('(?i)\\b(?:less|fewer|save[sd]?)\\b', 問):
            甲, 乙 = (乙, 甲)
        if 相差 and 甲 < 乙:
            甲, 乙 = (乙, 甲)
        if 甲 <= 乙:
            return ''
        甲, 乙 = (時字(x) if 種 == '久' else _寫(x) for x in (甲, 乙))
        return f'Tom has {甲} points. Sam has {乙} points. How many more points does Tom have than Sam?'
    if 種 == '久' and len(誰們) == 2 and (not (差 or 問段 or 歇)) and (走[-1]['誰'] == 誰們[1]) and (set(走[-1]) & {'速', '時', '長', '半'} == {'速'}) and ([d for d in 走 if d['誰'] == 誰們[1]] == 走[-1:]) and re.search('(?i)\\bto the [a-z]+', 問):
        走[-1]['長'] = 表.和([齊(d)['長'] for d in 走[:-1]])
        return 一共久(走[-1:])
    if 差 or len(誰們) > 1:
        return ''
    if 種 == '多快':
        if 問段 and _有('平均', 問) and ('速' in 問段) and ('時' in 問段) and 走 and (not 歇):
            全久 = 表.和([*(齊(d)['時'] for d in 走), 問段['時']])
            全遠 = 表.補({'速': 問段['速'], '時': 全久})['長']
            剩遠, 剩久 = (表.差(全遠, 表.和([d['長'] for d in 走])), 問段['時'])
        elif len(表.全) == 2 and 走 and (not 歇) and (_有('剩下的路', 問) or _有('問剩的', 問)):
            剩遠 = 表.差(表.全['長'], 表.和([齊(d)['長'] for d in 走]))
            剩久 = 表.差(表.全['時'], 表.和([d['時'] for d in 走]))
        elif len(走) > 1 and (not 歇) and 問段 and _有('一樣遠', 問) and ('速' not in 走[-1]) and _有('一樣遠', 走[-1]['句']):
            剩遠, 剩久 = (齊(走[-1])['長'], 走[-1]['時'])
        elif len(走) == 1 and (not 歇) and (not 問段) and (not 表.全) and ('速' not in 走[0]):
            剩遠, 剩久 = (齊(走[0])['長'], 走[0]['時'])
        else:
            return ''
        return f'Tom drives {_寫(剩遠)} {長} in {_寫(剩久)} {時}. How many {長} per {單} does Tom drive?'
    if 種 not in ('遠', '久'):
        return ''
    格 = {'遠': '長', '久': '時'}[種]
    if 問段 and _有('問剩的', 問):
        if 格 not in 表.全 or 歇 or len(走) != 1 or (格 in 問段) or (格 in 走[0]):
            return ''
        走, 問段 = ([表.補({**走[0], **{k: 問段[k] for k in ('速', '時', '長') if k in 問段}})], None)
    if 問段:
        有 = [k for k in ('速', '時', '長') if k in 問段]
        if len(有) == 1 and 有 != [格] and (len((同 := [d for d in 走 if d.get(有[0]) == 問段[有[0]]])) == 1) and (not 歇):
            return 一共遠(同) if 種 == '遠' else 一共久(同)
        if len(有) == 2 and 格 not in 問段 and (not 走 or _有('換成', 問)):
            return 一共遠([問段]) if 種 == '遠' else 一共久([問段])
        if len(有) != 1 or 有 == [格] or 歇 or (not 走):
            return ''
        末 = 走[-1]
        if 有 == ['速'] and len(走) == 1 and (種 == '久'):
            補 = {'速': 問段['速'], '長': 齊(末)['長'], '誰': 末['誰']}
        elif 有 != ['速'] and (len(走) == 1 or _有('這樣快', 問)):
            表.補(末)
            if '速' not in 末:
                return ''
            補 = {'速': 末['速'], 有[0]: 問段[有[0]], '誰': 末['誰']}
        else:
            return ''
        return 一共遠([補]) if 種 == '遠' else 一共久([補])
    if not 走:
        return ''
    if _有('問剩的', 問):
        if 格 not in 表.全 or (歇 and 種 == '久'):
            return ''
        return f"Tom has {(時字(表.全[格]) if 種 == '久' else _寫(表.全[格]))} points. " + ' '.join((f"Tom loses {(時字(那格(d, 格)) if 種 == '久' else _寫(那格(d, 格)))} points." for d in 走)) + ' How many points does Tom have now?'
    if 表.全 and (not any(('半' in d for d in 段))):
        if len(表.全) == 1 and len(走) == 1 and (sum((k in 走[0] for k in ('速', '時', '長'))) == 1) and ('速' in 走[0]):
            走[0].update(表.全)
        elif 種 == '遠' and set(表.全) == {'長'} and all(('長' in d or ('速' in d and '時' in d) for d in 走)):
            pass
        else:
            return ''
    if len(走) > 1 and _有('另外一天', 表.文) and (not _有('一共', 問)):
        走 = 走[-1:]
    if len(走) > 1 and re.search('(?i)\\b(?:return (?:journey|trip|leg)|way back)\\b', 問) and (not _有('一共', 問)) and (not re.search('(?i)\\bround trip\\b', 問)):
        if not (_有('一樣遠', 走[-1]['句']) or re.search('(?i)\\b(?:return|back)\\b', 走[-1]['句'])):
            return ''
        走 = 走[-1:]
        歇 = []
    if len(走) > 1 and (去 := re.search('(?i)\\bto (?:the|his|her|their) (?!end|finish|destination|last|second|start|nearest)([a-z]+)|\\bto (?-i:([A-Z][a-z]+))', 問)):
        走 = [d for d in 走 if re.search(f'(?i)\\b{去[1] or 去[2]}\\b', d['句'])]
        if len(走) != 1 or not re.search('(?i)' + _式('一趟') + ' to ', 問):
            return ''
    if 種 == '遠':
        return 一共遠(走)
    if 歇 and (not (_有('算進去', 問) or _有('不算進去', 問))):
        return ''
    return 一共久([*走, *(歇 if _有('算進去', 問) else [])])

def _晚出發相距(題: str, 問一題) -> str:
    import 兩個在動
    import 題文正規
    文 = _清(re.sub('(?i)\\ban? (\\d+)-(minute|hour) head start\\b', '\\1 \\2s head start', 題))
    文 = re.sub('(?i)\\b(?:one|an|1) (hour|minute) (later|after)\\b', '1 \\1s \\2', 文)
    if re.search('[\\u4e00-\\u9fff$%:]', 題) or not _有('同一個地方', 文) or (not re.search('(?i)\\blater\\b|\\bhead start\\b', 文)):
        return ''
    同向, 反向 = (bool(_有('同方向', 文)), bool(_有('反方向', 文)))
    if 同向 == 反向:
        return ''
    *句, 問 = 題文正規.切句(文)
    if not 句 or not 問.endswith('?') or _問哪種(問) != '離多遠':
        return ''
    身 = ' '.join(句)
    身數 = 兩個在動.數們(身)
    問數 = 兩個在動.數們(問)
    速 = [x for x in 身數 if x[3] == '速']
    晚時 = [x for x in 身數 if x[3] == '時']
    問時 = [x for x in 問數 if x[3] == '時']
    if len(速) != 2 or len(晚時) != 1 or len(身數) != 3 or (len(問時) != 1) or (len(問數) != 1):
        return ''
    起, 迄, 晚值, _, 晚單 = 晚時[0]
    if re.match('(?i) later\\b', 身[迄:]):
        頭 = 身.rfind('. ', 0, 起) + 1
        尾 = 身.find('. ', 迄) + 1 or len(身)
        後們 = [x for x in 速 if 頭 <= x[0] < 尾]
        後們 = [x for x in 後們 if x[0] > 迄] if len(後們) == 2 else 後們
    elif (m := re.search('([A-Za-z]+) (?:gets|has|had|got|is given|receives) \\S+ [a-z]+ head start', 身)):
        先們 = [x for x in 速 if re.search(f'(?i)\\b{m[1]}\\b', 身[身.rfind('. ', 0, x[0]) + 1:x[0]])]
        後們 = [x for x in 速 if x not in 先們] if len(先們) == 1 else []
    else:
        return ''
    if len(後們) != 1:
        return ''
    後速 = 後們[0]
    先速 = next((x for x in 速 if x is not 後速))
    先句 = 身[身.rfind('. ', 0, 先速[0]) + 1:身.find('. ', 先速[0]) + 1 or len(身)]
    後句 = 身[身.rfind('. ', 0, 後速[0]) + 1:身.find('. ', 後速[0]) + 1 or len(身)]
    表 = _表(問一題)
    表.定單位([(*x[:2], x[3], x[2], x[4]) for x in [*身數, *問數]], 問)
    晚 = 表.換('時', F(str(晚值)), 晚單)
    過 = 表.換('時', F(str(問時[0][2])), 問時[0][4])
    m = re.search('(?i)\\bafter (?:the )?(?P<名>[a-z]+(?: [a-z]+)?) (?:leaves|left|starts|started|departs|departed)\\b', 問)
    名 = m['名'].lower() if m else ''
    算先 = bool(名 and re.search(f'(?i)\\b{re.escape(名)}\\b', 先句) and (not re.search(f'(?i)\\b{re.escape(名)}\\b', 後句)))
    if 算先:
        if 過 < 晚:
            return ''
        先時, 後時 = (過, 表.差(過, 晚))
    else:
        先時, 後時 = (表.和([過, 晚]), 過)
    先遠 = 表.補({'速': 表.換('速', F(str(先速[2])), 先速[4]), '時': 先時})['長']
    後遠 = 表.補({'速': 表.換('速', F(str(後速[2])), 後速[4]), '時': 後時})['長']
    長 = _多(表.長位)
    if 反向:
        return f'Tom drives {_寫(先遠)} {長}. Tom drives {_寫(後遠)} {長}. How many {長} does Tom drive in all?'
    甲, 乙 = sorted((先遠, 後遠), reverse=True)
    return f'Tom has {_寫(甲)} points. Sam has {_寫(乙)} points. How many more points does Tom have than Sam?'

def 補路程(題: str, 問一題, 原: dict) -> dict:
    import 答案整理
    問 = 題.rsplit('.', 1)[-1]
    if re.search('(?i)\\b(?:apart|separation|between them)\\b', 問) and _有('同一個地方', 題):
        同向, 反向 = (bool(_有('同方向', 題)), bool(_有('反方向', 題)))
        晚 = bool(re.search('(?i)\\blater\\b|\\bhead start\\b', 題))
        if 同向 or (反向 and 晚):
            try:
                新 = _晚出發相距(題, 問一題) if 晚 else 先算(題, 問一題)
            except _聽不懂:
                新 = ''
            if 新 and (後 := 問一題(新)).get('判') == '答':
                return 後
    if not _有('一樣遠', 題) or not re.search('(?i)\\b(?:returns?|retraces?|[a-z]+ back|makes? a return)\\b', 題):
        return 原
    if re.search('(?i)\\b(?:average|speed|rate|pace|how fast|how long|minutes|hours|seconds)\\b', 問):
        return 原
    新 = 先算(題, 問一題)
    if not 新:
        return 原
    後 = 問一題(新)
    if 後.get('判') != '答':
        return 原
    if 原.get('判') != '答':
        return 後 if '要再算一次' in str(原.get('因') or '') else 原
    try:
        原數 = F(str(原['答']))
    except Exception:
        return 原
    return 後 if 答案整理.一樣(str(後['答']), str(原數 * 2)) else 原

def 晚出發(題: str, 問一題) -> str:
    try:
        return _晚出發(題, 問一題)
    except _聽不懂:
        return ''

def _晚出發(題: str, 問一題) -> str:
    import 兩個在動
    import 題文正規
    文 = re.sub('(?i)\\b(?:one|an|1) (hour|minute) later\\b', '1 \\1s later', 題)
    文 = _清(re.sub('(?i)\\ban? (\\d+)-(minute|hour) head start\\b', '\\1 \\2s head start', 文))
    if re.search('[\\u4e00-\\u9fff$%:]', 題) or not _有('追', 文) or (not re.search('(?i)\\blater\\b|\\bhead start\\b', 文)) or re.search('(?i)\\b(?:opposite|toward|towards|not|rests?|stops?|apart)\\b', 文):
        return ''
    *句, 問 = 題文正規.切句(文)
    身 = ' '.join(句)
    數們 = 兩個在動._數們(身)
    速 = [x for x in 數們 if x[3] == '速']
    時 = [x for x in 數們 if x[3] == '時']
    if len(速) != 2 or len(時) != 1 or len(數們) != 3 or re.search('\\d', 問) or (not 問.endswith('?')) or (len({x[4] for x in 速}) != 1):
        return ''
    起, 迄, 晚, _, 單 = 時[0]
    if re.match('(?i) later\\b', 身[迄:]):
        頭 = 身.rfind('. ', 0, 起) + 1
        尾 = 身.find('. ', 迄) + 1 or len(身)
        後 = [x for x in 速 if 頭 <= x[0] < 尾]
        後 = [x for x in 後 if x[0] > 迄] if len(後) == 2 else 後
    elif (m := re.search('([A-Za-z]+) (?:gets|has|had|got|is given|receives) \\S+ [a-z]+ head start', 身)):
        先 = [x for x in 速 if re.search(f'(?i)\\b{m[1]}\\b', 身[身.rfind('. ', 0, x[0]) + 1:x[0]])]
        後 = [x for x in 速 if x not in 先] if len(先) == 1 else []
    else:
        return ''
    if len(後) != 1:
        return ''
    表 = _表(問一題)
    表.定單位([(*x[:2], x[3], x[2], x[4]) for x in 數們], 問)
    快 = 表.換('速', F(str(後[0][2])), 後[0][4])
    慢 = 表.換('速', F(str(next((x for x in 速 if x is not 後[0]))[2])), 後[0][4])
    if 快 <= 慢:
        return ''
    領先 = 表.補({'速': 慢, '時': 表.換('時', F(str(晚)), 單)})['長']
    每 = 表.差(快, 慢)
    長, 時名 = (_多(表.長位), _多(表.時位))
    短 = re.sub('s$', '', 時名)
    if re.search('(?i)\\bhow (?:far|many (?:miles|kilometers|meters|feet))\\b', 問):
        追 = 表.補({'長': 領先, '速': 每})['時']
        return f'Tom drives {_寫(快)} {長} per {短} for {_寫(追)} {時名}. How many {長} does Tom drive?'
    if not re.search('(?i)\\bhow (?:long|many (?:hours|minutes|seconds)|much time)\\b', 問) or re.search('(?i)\\bafter (?:the )?(?:first|noon)\\b|\\bfirst [a-z]+ (?:left|leaves|starts)\\b', 問):
        return ''
    if 表.要時 != 表.時位:
        追 = 表.補({'長': 領先, '速': 每})['時']
        要 = _多(表.要時)
        return f'Tom drives for {_寫(追 * 表.倍(表.時位, 表.要時))} {要}. How many {要} does Tom drive in all?'
    return f'Tom drives {_寫(領先)} {長} at {_寫(每)} {長} per {短}. How many {時名} does Tom drive?'
寫數 = _寫
聽不懂 = _聽不懂
