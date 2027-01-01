# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_時 = '(?P<時>second|minute|hour|day)s?'
_幾成 = '(?P<成>\\d+/\\d+|\\d+(?:\\.\\d+)?%|half|(?:one|two|three|four|five|seven)[- ](?:half|thirds?|fourths?|quarters?|fifths?|sixths?|eighths?|tenths?)|a (?:third|quarter|fourth|fifth))'

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

@lru_cache(None)
def _單位(w: str) -> str:
    import 單位換算
    u = 單位換算.單位(w)
    return u.english[1] if u and (u.dim.startswith('容量') or u.english[0] == 'ounce') and (w.lower().rstrip('s') != 'cup') else ''

@lru_cache(None)
def _原(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) or w.lower()

def _往哪(片: str) -> int:
    import 文法部件
    片 = re.sub(f'(?i)\\bin \\S+ {_時}\\b', '', 片)
    裡, 外 = (bool(re.search(f'(?i)\\b(?:{x})\\b', 片)) for x in ('in|into', 'out|from'))
    if 裡 != 外:
        return 1 if 裡 else -1
    裡, 外 = (_有('水往裡', 片), _有('水往外', 片))
    if bool(裡) != bool(外):
        return 1 if 裡 else -1
    向 = {{'得': 1, '失': -1}.get(文法部件.動向(_原(w)), 0) for w in re.findall('[a-z]+', 片)} - {0}
    return 向.pop() if len(向) == 1 else 1 if re.search('(?i)\\badd(?:s|ed|ing)?\\b', 片) and (not 向) else 0

class _聽不懂(Exception):
    pass

def _換成數(文: str) -> str:
    import 數詞
    分 = {**數詞.分母值, 'halve': 數詞.分母值['half']}
    個 = 數詞.一到(9)
    文 = re.sub(f'(?i)\\b({數詞.串(數詞.十)})(?:-({數詞.串(個)}))?\\b(?=[ -](?!of\\b))', lambda m: str(數詞.十[m[1].lower()] + (個[m[2].lower()] if m[2] else 0)), 文)
    整 = {w: n for n, w in enumerate(數詞.一到(20), 1)}
    文 = re.sub('(?i)\\b(an?|one|two|three|four|five|seven)[- ](' + '|'.join(分) + ')s?\\b(?! (?:hour|minute|an?)\\b)', lambda m: f'{整.get(m[1].lower(), 1)}/{分[m[2].lower()]}', 文)
    文 = re.sub("(?i)(?<![\\d/])\\bhalf(?= (?:full|empty|(?:of )?(?:(?:its|the|their) (?:[a-z']+ )?)?capacity)\\b)", '1/2', 文)
    return re.sub(f"(?i)\\b({'|'.join(sorted(整, key=len, reverse=True))})\\b(?=[ -](?!of\\b))", lambda m: str(整[m[1].lower()]) if m[1].lower() != 'one' else m[0], 文)

def _聽(文: str, 問: str) -> dict:
    出 = {'滿': '', '有': '', '都行': '', '成': [], '流': [], '過': '', '小': '', '幾': '', '小名': '', '小向': 0, '桶': '', '水': '', '單位': set(), '時': set(), '動': [], '連': False, '裡面的': False, '一共': False}
    整 = f'{文} ❓{問}' if 文 else f'❓{問}'
    界 = [0, *[m.end() for m in re.finditer('(?i)[,;.] (?:(?:and|but|while|then|if) )*|,? (?:and|but|while|then) |❓', 整)], len(整)]
    用過 = set()
    主桶 = next((w for w in re.findall('[a-z]+', 整) if _是桶(w) and (not _單位(w)) and (not _有('空', w))), '')

    def 往哪(片):
        別桶 = re.search('(?i)\\binto (?:an?|his|her|some|the) (?:[a-z]+ )?([a-z]+)', 片)
        if 別桶 and _是桶(別桶[1]) and 主桶 and (別桶[1] != 主桶):
            return -1
        return _往哪(片)

    def 放(格, 值):
        if 出[格] and 出[格] != 值:
            raise _聽不懂
        出[格] = 值
    數們 = [*re.finditer('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+|/\\d+)?%?', 整)]
    for i, m in enumerate(數們):
        if m.start() in 用過:
            continue
        頭, 尾 = (max((x for x in 界 if x <= m.start())), min((x for x in 界 if x >= m.end())))
        前 = 整[max(頭, 數們[i - 1].end() if i else 0):m.start()]
        片, 後 = (整[頭:尾], 整[m.end():尾])
        在問 = '❓' in 整[:m.start()]
        寫 = m[0].replace(',', '')
        if '/' in 寫 or 寫.endswith('%'):
            if re.match("(?i) of (?:its|the|their)(?: [a-z']+)? capacity (?:is |still )?(?:empty|free|unused)\\b", 後):
                出['成'].append((寫, False, 在問))
            elif _有('水占著', 前) and re.match("(?i) of (?:(?:that|this|its|the)(?: [a-z']+)? capacity\\b|(?:an?|the) (?P<桶>[a-z]+)\\b)", 後):
                出['成'].append((寫, True, 在問))
            elif re.match('(?i) (?:of the way |already )?(?:full|filled)\\b', 後) or re.match("(?i) (?:of )?(?:(?:its|the|their)(?: [a-z']+)? )?capacity\\b", 後):
                出['成'].append((寫, True, 在問))
            elif re.match('(?i) empty\\b', 後):
                出['成'].append((寫, False, 在問))
            else:
                raise _聽不懂
            continue
        if (t := re.match(f'[ -]{_時}\\b', 後)):
            if '/' in 寫 or re.search('(?i)\\bevery $', 前):
                raise _聽不懂
            放('過', 寫)
            出['時'].add(t['時'])
            continue
        u = re.match('(?P<連>-| )(?:more |full )?(?P<單>[a-z]+)\\b', 後)
        單 = _單位(u['單']) if u else ''
        if not 單:
            名 = re.match('(?i) (?:(?:full|small|large|big|equal|empty|identical) )*(?P<名>[a-z]+s)\\b', 後)
            緊 = i + 1 < len(數們) and 整[m.end():數們[i + 1].start()] == ' '
            if 緊 or 名:
                放('幾', 寫)
                continue
            raise _聽不懂
        出['單位'].add(單)
        餘 = 後[u.end():]
        if (流 := re.match(f"(?i)(?: of [a-z]+)?(?: of water)?(?: [a-z]+| (?:is|are|was|were) [a-z]+(?: (?:by|from|out of) it)?(?: through an? [a-z]+)?| (?:leaks?|leaked|drains?|flows?) out(?: of it)?)?? (?:per|{字式('每一個')}|an?) {_時}\\b", 餘)):
            向 = 往哪(前 + ' ' + 餘[流.end():]) or 往哪(片)
            if not 向:
                raise _聽不懂
            出['流'].append((向, 寫, 流['時']))
            出['時'].add(流['時'])
            continue
        if u['連'] == '-':
            名 = re.match('(?i) (?P<形>(?:[a-z]+ )??(?:[a-z]+ )??)(?P<名>[a-z]+)\\b', 餘)
            詞 = 餘.split()
            名 = next((w.strip('.,?') for w in 詞[:3] if _是桶(w.strip('.,?')) or w.strip('.,?') in ('pool', 'drum', 'sink', 'cooler', 'pond', 'mug', 'mugs', 'pool', 'drums', 'coolers')), '') if 名 else ''
            if not 名:
                raise _聽不懂
            用一個 = bool(re.search('(?i)\\b(?:using|with|into|in) an? $', 前)) and 出['滿'] and ('empty' not in 前)
            if 用一個 or (名.endswith('s') and 名 != 'glass'):
                放('小', 寫)
                放('小名', 名 if 名.endswith('s') else 名 + 's')
                出['小向'] = 出['小向'] or _小的向(整, m.start(), 片)
            else:
                放('滿', 寫)
                放('桶', 名)
                出['連'] = True
                if (水 := re.search(f'\\b{名} of (?!the\\b)([a-z]+)', 餘)):
                    出['水'] = 水[1]
            continue
        水 = re.match('(?i) of (?!the\\b|its\\b)([a-z]+)', 餘)
        if not 出['都行'] and re.match('(?i)(?: of [a-z]+)? (?:is|are|was|were|can be) (?:held|contained) by\\b', 餘):
            放('都行', 寫)
            出['裡面的'] = bool(水)
            continue
        if 水:
            出['水'] = 水[1]
        if re.search('(?i)\\beach\\b', 片) and (re.search('(?i)\\beach\\b', 餘) or re.search('(?i)\\beach (?:hold|fill|can|contain)', 前) or re.search('(?i)\\bhold(?:ing)? $', 前)) or re.search('(?i)s (?:of|holding|that (?:each )?hold) $', 前):
            放('小', 寫)
            if (名 := re.search('(?i)\\b([a-z]+s)(?: that|,)?(?: of| each)?(?: hold(?:ing)?| can hold)? $', 前)):
                放('小名', 名[1])
                出['小向'] = 出['小向'] or _小的向(整, m.start(), 片)
            continue
        if re.search('(?i)\\ba total of $', 前) and (向 := 往哪(片)):
            出['動'].append((向, 寫))
            出['一共'] = True
        elif re.match(f"(?i)(?: of [a-z]+)? when (?:it is |it's |they are )?(?:only )?{_幾成} (?:full|filled|empty)\\b", 餘):
            放('有', 寫)
        elif re.search(f'(?i)\\b{_幾成} (?:full|filled),?(?: and| so)?(?: it)?(?: now| currently)? [a-z]+ $', 整[:m.start()]):
            放('有', 寫)
        elif _尾(前, '裝滿是') or re.match('(?i)(?: of [a-z]+)? when (?:it is |completely )?full\\b', 餘):
            放('滿', 寫)
        elif _尾(前, '裝著'):
            放('有', 寫)
            出['一共'] = 出['一共'] or _尾(前, '本來裝著')
            if 出['流'] and (not re.search('(?i)\\balready \\S+ $', 前)):
                raise _聽不懂
        elif _尾(前, '都行'):
            放('都行', 寫)
            if 水 and 出['流']:
                raise _聽不懂
            出['裡面的'] = bool(水)
        elif re.search('(?i)\\bfull $', 前):
            放('滿', 寫)
            出['成'].append(('1', True, False))
        elif (向 := 往哪(片)):
            出['動'].append((向, 寫))
        else:
            raise _聽不懂
    if len(出['成']) == 1 and len(出['動']) == 1 and (not (出['滿'] or 出['有'] or 出['都行'])) and re.search('(?i)\\d[^❓]*\\b(?:is|was|becomes) (?:now |then )?(?:completely |totally )?full\\b', 文[文.rfind(出['動'][0][1]):]):
        出['成'].append(('100%', True, False))
    if len(出['單位']) != 1 and (not (出['成'] and (not 出['單位']) and (_問哪種(問, 出) in ('空幾成', '滿幾成')))):
        raise _聽不懂
    出['各'] = int(出['幾']) if 出['幾'] and len(出['流']) == 1 and (not 出['小']) and re.search('(?i)\\d (?:[a-z]+ )?[a-z]+s (?:can )?each\\b|\\beach of\\b', 文) else 0
    return 出

@lru_cache(None)
def _同一種單位(題: str) -> str:
    import 單位換算
    們 = {}
    for m in re.finditer('\\b(\\d+(?:\\.\\d+)?)([ -])([a-z]+)\\b', 題):
        if _單位(m[3]):
            u = 單位換算.單位(m[3])
            們[u.english[1]] = u
    if len(們) != 2 or len({u.dim for u in 們.values()}) != 1:
        return 題
    小 = min(們.values(), key=lambda u: u.factor)

    def 換(m):
        u = 單位換算.單位(m[3]) if _單位(m[3]) else None
        if not u or u.english[1] == 小.english[1]:
            return m[0]
        from fractions import Fraction
        值 = Fraction(m[1]) * Fraction(u.factor) / Fraction(小.factor)
        return f"{值}{m[2]}{小.english[1 if m[2] == ' ' else 0]}" if 值.denominator == 1 else m[0]
    if re.search(f'(?i)\\bhow (?:many|much) (?:more )?{next((u for u in 們.values() if u is not 小)).english[1]}\\b', 題):
        return 題
    return re.sub('\\b(\\d+(?:\\.\\d+)?)([ -])([a-z]+)\\b', 換, 題)

def _尾(前: str, 類: str) -> bool:
    return bool(re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))}) (?:only |just )?$", 前))

@lru_cache(None)
def _型別(w: str) -> frozenset:
    import 文法部件
    return frozenset(文法部件.型別(w))

@lru_cache(None)
def _是桶(w: str) -> bool:
    import 文法部件
    import 詞形
    return '容器' in 文法部件.型別(w.lower()) or '容器' in 文法部件.型別(詞形.幹(w.lower()) or w)

def _小的向(整: str, 起: int, 片: str) -> int:
    後 = 整[起:]
    return 1 if re.search('(?i)\\b(?:poured|emptied|dumped|go|goes|added) into (?:an? |the |it\\b)', 後.split('❓')[0]) else -1
_從幾到幾 = '(?P<起>^|(?<=[.?] ))(?:An addition of (?P<加>\\d+(?:\\.\\d+)? [a-z]+)|Adding (?P<加二>\\d+(?:\\.\\d+)? [a-z]+)(?: to (?:a|the) [a-z]+)?) (?:raises|raised|brings|brought|increases|increased) (?:the|its) (?:[a-z]+ )?level from (?P<從>\\d+(?:\\.\\d+)?(?:%| percent)) to (?P<到>\\d+(?:\\.\\d+)?(?:%| percent))(?: (?:of (?:(?:the|its) )?(?:(?:total|full) )?capacity|full))?\\.'

def _寫完整(文: str) -> str:
    import 換成問的單位
    新 = re.sub('(?<=[a-zA-Z])/(min|hr|sec)\\b', lambda m: ' per ' + {'min': 'minute', 'hr': 'hour', 'sec': 'second'}[m[1]], 文)
    新 = re.sub('(?<=\\d )(hr|min|sec)s?\\b\\.?(?= |$)', lambda m: {'hr': 'hours', 'min': 'minutes', 'sec': 'seconds'}[m[1]], re.sub('\\b(hr|min)s\\.(?= [A-Z])', '\\1s .', 新)).replace(' . ', '. ')
    新 = re.sub(_從幾到幾, lambda m: f"{m['起'] or ''}A tank is {m['從']} full. Adding {m['加'] or m['加二']} makes it {m['到']} full.", 新)
    新 = re.sub('\\banother (?=\\d+(?:\\.\\d+)? [a-z]+ (?:makes|made|brings|brought) it\\b)', '', 新)
    新 = re.sub('\\banother (?=(?:pipe|hose|pump|tap|faucet|drain)\\b)', 'a ', 新)
    新 = re.sub('\\b([Hh]ow many (?:more )?)L\\b', '\\1liters', 新)
    新 = re.sub(f'(?<![a-z,] )\\b(?:Every|Each) {_時}(?P<久> for \\S+ [a-z]+)?, (?P<事>[^.,]*\\d[^.]*)\\.', lambda m: f"{m['事'][0].upper()}{m['事'][1:]} every {m['時']}{m['久'] or ''}.", 新)
    寫 = _換成數(新)
    return 換成問的單位.寫全(寫) if 寫 != 文 else 文

def _問寫一種(問: str) -> str:
    import 問句讀法
    命 = '|'.join((re.escape(w) for w in 問句讀法.載()['命令詞']))
    if (m := re.match('(?i)^what volume(?: of [a-z]+)?,? (?:in ([a-z]+),? )?(?:(?:still )?(?:has|needs) to|must)(?: still)? be (?:poured|added|put)(?: in)?(?: for| to) (?:fill )?(?:the [a-z]+|it)(?: to be (?:completely )?full)?\\?$', 問)):
        return f"How many more {m[1] or 'liters'} are needed to fill it?"
    問 = re.sub('^In (the [a-z]+)(?: now)?, (?i:how) (many|much) (.+?) (is|are)(?: there)?(?: now)?\\?$', 'How \\2 \\3 \\4 in \\1 now?', 問)
    問 = re.sub('(?i)(?<=water)(?:, in [a-z]+,)? that (the [a-z]+) (?:holds|has|contains)(?: now| at this point)?(?=[.?])', ' in \\1', 問)
    return re.sub(f'(?i)^(?:(?:{命})|what (?:is|was)) (?P<什>(?:the|its) .+?)[.?]$', lambda m: f"{m['什']}?", 問)

def _問哪種(問: str, 出: dict) -> str:
    q = re.match('(?i)(?:after|by) [^,]+, (?P<餘>(?:how|what volume) .+)$', 問)
    問 = q['餘'] if q else re.sub('(?i), in [a-z]+(?=[,?])', '', 問)
    問 = re.sub('(?i)^(?:after|in) (?=how )', '', 問)
    if (m := re.match('(?i)(?:how (?:many|much) percent|what (?:percentage|percent|per cent|fraction)) of (?:the|its) [a-z ]+? (?:is|are) (?:still |now )?(?P<怎>empty|full|filled|unfilled|not filled|not full)\\?$', 問)):
        return '' if 'fraction' in 問 else '滿幾成' if m['怎'] in ('full', 'filled') else '空幾成'
    if re.match('(?i)how (?:long|much time) (?:until|before|till|will it be (?:until|before)|will it take (?:until|for|to)|(?:will|does|would) it take (?:to|until|for)|to)\\b', 問) or re.match('(?i)the time (?:required|needed|taken|it takes|it will take|until|to)\\b', 問):
        return '久'
    if re.match('(?i)(?:the|its) (?:[a-z]+ )?capacity\\b|how (?:much|many [a-z]+)(?: of [a-z]+| [a-z]+)? (?:can|could|will|would) (?:the [a-z ]+|it) hold\\b(?! now)', 問):
        return '滿'
    if re.match('(?i)the (?:total )?(?:volume|amount) of (?:the )?[a-z]+(?: (?:in|inside|contained in) (?:the [a-z]+|it))?(?: now)?\\??$', 問):
        return '有'
    if re.match('(?i)what volume (?:of [a-z]+ )?(?:is|was) (?:left|there now|now in)\\b', 問):
        return '有'
    m = re.match('(?i)how (?P<多>many|much)(?: (?P<更>more))?(?: (?P<修>full|total|\\d+-[a-z]+))? ?(?P<物>[a-z]+)?', 問)
    if not m:
        return ''
    物 = m['物'] or ''
    if re.fullmatch(_時, 物.lower() + ('' if 物.endswith('s') else 's')):
        return '久'
    if m['多'] == 'many' and (not _單位(物)):
        return '杯' if _是桶(物) or 物 == 出['小名'] else ''
    if len(出['成']) == 2:
        return '成' if _有('問動了多少', 問) else ''
    if m['更'] or _有('問還能裝', 問):
        return '空'
    if re.search('(?i)\\b(?:has|have|had) (?:it |the [a-z]+ )?(?:been )?(?:lost|leaked|gained|drained|used|added|poured|removed|left the)\\b|^how (?:many|much) [a-z ]+? (?:(?:will|would|do|does|did|have|has) )?(?:leak|drain|flow|spill|drip|evaporate)(?:s|ed)?\\b(?! into\\b)', 問):
        return ''
    return '有' if _有('問現在', 問) else ''

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff$]', 題):
        return 題
    寫 = _寫完整(題)
    出 = _照題(寫)
    return 題 if 出 == 寫 else 出

def _照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff$]', 題) or not re.search('\\d|half|third|quarter|(?:twen|thir|for|fif|six|seven|eigh|nine)ty\\b', 題) or (not any((_單位(w) for w in set(re.findall('[A-Za-z]+', 題)))) and (not re.search('(?i)\\bpercent(?:age)? of (?:the|its) ', 題))):
        return 題
    句 = re.split('(?<=[A-Za-z\\d][.?!]) (?=[A-Z])', re.sub('\\s+', ' ', 題.strip()))
    問, 身 = (句.pop(), ' '.join(句))
    問 = _問寫一種(re.sub('^To (fill|empty) (the [a-z]+|it), (?i:how) (.+)\\?$', 'How \\3 to \\1 \\2?', re.sub('(?i)^how long, in [a-z]+,', 'How long', 問)))
    if not 問.endswith('?') or _有('看不懂', 身) or _有('看不懂', 問) or __import__('概念.多久到幾公升', fromlist=['問']).問流了多少(問):
        return 題
    try:
        if not _每句都聽懂(_換成數(身)) or len({x.lower() for x in re.findall('\\b(?:liters?|gallons?|milliliters?|ounces?|quarts?|pints?|full|' + '|'.join(sorted({w for w in re.findall('[a-z]+', 題) if _單位(w)})) + ') of (?!the\\b|its\\b|empty\\b|it\\b|liquid\\b)([a-z]+)', 題)}) > 1:
            return 題
        if (裝 := re.search('\\bof (?!(?:an?|the|its|that|this)\\b)([a-z]+)', 身)) and any((m[1].lower() != 裝[1] and {'食物', '飲料', '東西'} & {*_型別(m[1].lower())} and (not _型別(m[1].lower()) & {'人', '一群人', '容器'}) for m in re.finditer('(?:^|[.] )([A-Z][a-z]+) (?=(?:flows|leaks|drips|pours|drains|runs|seeps|gushes|streams|trickles) )', _換成數(身)))):
            水的 = [x for x in re.split('(?<=[a-z\\d]\\.) (?=[A-Z])', _換成數(身)) if re.search('\\d', x) and re.search(f'\\bof {裝[1]}\\b', x)]
            if len(水的) == 1 and (本 := re.fullmatch('(?:A|The) [a-z]+ (?:contains|has|holds) (\\d+(?:\\.\\d+)?) ([a-z]+) of [a-z]+\\.?', 水的[0])) and re.match(f'(?i)how (?:many [a-z]+|much) (?:of )?{裝[1]}\\b', 問):
                return f'A tank has {本[1]} {本[2]} of {裝[1]}. How many {本[2]} of {裝[1]} are in the tank?'
            return 題
        身, 問 = _同一種單位(f'{_換成數(身)} ❓ {_換成數(問)}').split(' ❓ ')
        聽 = _聽(身, 問)
        return _寫(聽, _問哪種(問, 聽), 身, 問) or 題
    except _聽不懂:
        return 題

def 都是水(題: str) -> str:
    種 = '(?i)\\bof (?!the |this |that |its |his |her |their )((?:[a-z]+ )?[a-z]*water)\\b'
    名們 = {m[1].lower() for m in re.finditer(種, 題)}
    if len(名們) < 2 or 'water' not in 名們 or _有('看不懂', 題):
        return 題
    問 = re.split('(?<=[A-Za-z\\d][.?!]) (?=[A-Z])', 題.strip())[-1]
    問的 = re.findall('(?i)\\b(?:[a-z]+ )?[a-z]*water\\b', 問)
    if len(問的) != 1 or not re.fullmatch('(?i)of water', 問的[0]):
        return 題
    身 = re.sub(種, 'of water', 題.strip()[:-len(問)].strip())
    同 = f'{身} {問}'
    if _有('說先後的', 題) or not _每句都聽懂(_換成數(身)):
        return 同
    try:
        聽 = _聽(_換成數(身), 問)
        return _寫({**聽, '一共': True}, _問哪種(問, 聽), 身, 問) or 同
    except _聽不懂:
        return 同

def _寫(聽: dict, 要: str, 身: str, 問: str) -> str:
    單 = next(iter(聽['單位']), '')
    if len(聽['成']) == 2 and len(聽['動']) == 1 and (not (聽['滿'] or 聽['有'] or 聽['都行'] or 聽['小'] or 聽['流'])) and re.search('(?i)\\bcapacity\\b|\\bhold\\b|\\bwhen (?:it is )?full\\b', 問):
        (甲, 正, _), (乙, 正二, _) = 聽['成']
        向, 多 = 聽['動'][0]
        return f"The tank is {甲} full. {多} {單} are {('added' if 向 > 0 else 'removed')}. Now the tank is {乙} full. How many {單} does the tank hold?" if 正 and 正二 and ((_多少(乙) > _多少(甲)) == (向 > 0)) else ''
    水 = 'water'
    滿, 有, 成, 小 = (聽['滿'], 聽['有'], 聽['成'], 聽['小'])
    if 聽['都行']:
        if not 滿 and (有 or 成 or (not 聽['裡面的']) or (要 == '空') or (要 == '久' and any((向 > 0 for 向, _, _ in 聽['流']))) or re.search('(?i)\\bempty\\b', 身)):
            滿 = 聽['都行']
        elif not 有 and 聽['裡面的']:
            有 = 聽['都行']
        else:
            return ''
    空的 = bool(re.search('(?i)\\bempty\\b(?! space)', 身)) and (not any((not 是 for _, 是, _ in 成)))
    全滿 = not 成 and (not 有) and bool(re.search('(?i)\\b(?:is|was) full\\b|\\b(?:a|the) full (?=\\d|[a-z])', 身)) or [x[:2] for x in 成] == [('1', True)]
    if 全滿:
        有, 成 = (滿, [])
        if not 滿:
            return ''
    時 = next(iter(聽['時']), '')
    if 要 in ('空幾成', '滿幾成'):
        if len(成) != 1 or 有 or 聽['動'] or 聽['流'] or 小 or 聽['幾'] or 聽['過']:
            return ''
        份 = _多少(成[0][0]) * 100
        return f"There are 100 parts. {份} parts are {('full' if 成[0][1] else 'empty')}. What percent of the parts are {('full' if 要 == '滿幾成' and 成[0][1] else 'empty' if 要 == '空幾成' and (not 成[0][1]) else 'not full' if 成[0][1] else 'not empty')}?" if 份.denominator == 1 else ''
    if len(成) == 1 and (not (滿 or 聽['動'] or 聽['流'] or 小 or 聽['幾'] or 聽['過'])) and (那時 := (有 or (聽['都行'] and re.search('(?i)\\bwhen\\b', 身) and 聽['都行']))) and ((還要 := (要 == '空' and bool(re.search('(?i)\\b(?:fill|full|filled)\\b', 問)))) or 要 == '滿' or re.match('(?i)how (?:many|much) [a-z]+ (?:of [a-z]+ )?(?:can|does|do|will|would|could) (?:it|the [a-z]+) (?:hold|contain|store)(?: in all| in total)?(?: (?:when|if)(?: it is)? (?:completely |totally )?(?:full|filled))?\\?$', 問)):
        滿成 = 成[0][0] if 成[0][1] else 1 - _多少(成[0][0])
        if 還要:
            幾 = _多少(成[0][0]) if 成[0][1] else 滿成
            return f'The ratio of water to space is {幾.numerator} to {幾.denominator - 幾.numerator}. There are {那時} {單} of water. How many {單} of space are there?' if 0 < 幾 < 1 else ''
        return f'The tank is {滿成} full. The tank has {那時} {單} in it. What is the capacity of the tank?'
    if not 要 or 要 == '滿' or len(聽['時']) > 1 or (空的 and (有 or 成)):
        return ''
    if 聽['動'] and (有 or 空的) and (not (聽['流'] or 小 or 聽['幾'] or 成)) and (要 == '有') and 聽['一共']:
        剩 = float(有 or 0)
        for 向, 多 in 聽['動']:
            剩 += 向 * float(多)
            if 剩 < 0 or (滿 and 剩 > float(滿)):
                return ''
        事 = ' '.join((f"The tank {('gains' if 向 > 0 else 'loses')} {多} {單} of {水}." for 向, 多 in 聽['動']))
        return f"A tank has {有 or '0'} {單} of {水}. {事} How many {單} of {水} are in the tank now?"
    if len(聽['流']) == 1 and len(聽['動']) == 1 and 有 and (要 == '有') and 聽['過'].isdigit() and (1 <= int(聽['過']) <= 12) and (not (滿 or 成 or 小 or 聽['幾'] or 空的)):
        事 = [聽['流'][0][:2]] * int(聽['過']) + 聽['動']
        if float(有) + sum((向 * float(多) for 向, 多 in 事[:-1])) < 0:
            return ''
        return f'A tank has {有} {單} of {水}. ' + ' '.join((f"The tank {('gains' if 向 > 0 else 'loses')} {多} {單} of {水}." for 向, 多 in 事)) + f' How many {單} of {水} are in the tank now?'
    if 聽['動'] or (聽['流'] and 聽['幾'] and (not 1 < 聽['各'] <= 6)):
        return ''
    if 要 == '久' and [向 for 向, _, _ in sorted(聽['流'])] == [-1, 1] and 滿 and (not (成 or 聽['幾'] or 小 or 聽['過'])) and re.search('(?i)\\b(?:fill|full|filled)\\b', 問) and re.search(f'(?i)\\bhow long\\b|\\btime\\b|\\b{時}s?\\b', 問):
        流 = ' '.join((f"The tank {('gains' if 向 > 0 else 'loses')} {多} {單} every {時}." for 向, 多, _ in 聽['流']))
        return f"A tank holds {滿} {單}. The tank has {有 or '0'} {單}. {流} How many {時}s does it take to fill the tank?" if 有 or 空的 else ''
    if (要 == '久' or (要 == '空' and re.search('(?i)\\bfill\\b', 問))) and any((在問 for _, _, 在問 in 成)):
        return ''
    if 要 == '久' and len(成) == 1 and 滿 and (len(聽['流']) == 1) and (not (有 or 聽['幾'] or 小 or 聽['過'])):
        向, 多, _ = 聽['流'][0]
        滿嗎 = bool(re.search('(?i)\\b(?:fill|full)\\b', 問))
        if (向 > 0) != 滿嗎 or (not 滿嗎 and (not re.search('(?i)\\b(?:empty|drain)\\b', 問))) or (not re.search(f'(?i)\\bhow long\\b|\\btime\\b|\\b{時}s?\\b', 問)):
            return ''
        還 = 成[0][0] if 成[0][1] else 1 - _多少(成[0][0])
        return f"A tank holds {滿} {單}. The tank is {還} full. The tank {('gains' if 向 > 0 else 'loses')} {多} {單} every {時}. How many {時}s does it take to {('fill' if 向 > 0 else 'empty')} the tank?"
    if 要 == '久':
        if len(聽['流']) != 1 or 聽['幾'] or 小 or 成 or 聽['過'] or (not 時) or re.search('(?i)\\b(?:half|halfway|thirds?|quarters?|fourths?|fifths?|eighths?|tenths?|percent)\\b|%|/', 問):
            return ''
        向, 多, _ = 聽['流'][0]
        if not re.search(f'(?i)\\b{時}s?\\b|^how long\\b|^the time\\b', 問):
            return ''
        總 = 滿 if 空的 or (向 < 0 and (not 有) and 聽['連']) else 有 if 向 < 0 and (not 滿 or 有 == 滿) else ''
        if 總:
            return f'Tom moves {多} {單} every {時}. How many {時}s does Tom need to move {總} {單}?'
        return f'A tank holds {滿} {單}. The tank has {有} {單}. The tank gains {多} {單} every {時}. How many {時}s does it take to fill the tank?' if 滿 and 有 and (向 > 0) else ''
    if 聽['流']:
        if 聽['過'] and (not 0 <= float(有 or (0 if 空的 else 滿 or 0)) + sum((向 * float(多) for 向, 多, _ in 聽['流'])) * (聽['各'] or 1) * float(聽['過']) <= float(滿 or 'inf')):
            return ''
        if 要 != '有' or 小 or 成 or (not 聽['過']) or (not (有 or 空的 or 滿)):
            return ''
        起 = 有 or ('0' if 空的 else 滿)
        if 聽['各']:
            聽['流'] = 聽['流'] * 聽['各']
        流 = ' '.join((f"The tank {('gains' if 向 > 0 else 'loses')} {多} {單} of {水} every {時}." for 向, 多, _ in 聽['流']))
        return f"A tank has {起} {單} of {水}. {流} How many {單} of {水} are in the tank after {聽['過']} {時}s?" if len(聽['流']) <= 2 or 聽['各'] else ''
    if 聽['過']:
        return ''
    if 小:
        名 = 聽['小名']
        if 要 == '杯' and (not 聽['幾']) and (not 成) and 名 and (總 := (有 or 滿 or 聽['都行'])) and (not (有 and 滿 and (有 != 滿))):
            import 詞形
            if re.search('(?i)\\bneed(?:ed|s)?\\b|\\brequired\\b', 問) and (not re.search('(?i)\\bfull\\b', 問)):
                return f'Each {詞形.幹(名) or 名} holds {小} {單}. How many {名} are needed to hold {總} {單}?'
            return f'Tom has {總} {單} of {水}. Each {詞形.幹(名) or 名} holds {小} {單} of {水}. How many {名} does Tom fill?'
        if not 聽['幾'] or 成 or (not 1 <= int(聽['幾']) <= 12) or (int(聽['幾']) * float(小) > float(有 or 滿 or 0)):
            return ''
        if 聽['小向'] > 0 and 要 == '空' and 滿 and (空的 or not 有):
            return f'A tank holds {滿} {單}. The tank has {小} {單}. ' + f'The tank gets {小} {單}. ' * (int(聽['幾']) - 1) + f'How many more {單} are needed to fill the tank?'
        if 聽['小向'] < 0 and 要 == '有' and (總 := (有 or 滿)):
            return f'Tom has {總} {單} of {水}. ' + f'Tom uses {小} {單} of {水}. ' * int(聽['幾']) + f'How many {單} of {水} does Tom have left?'
        return ''
    if 聽['幾'] or not 滿:
        return ''
    if 要 == '成':
        (甲, 正, _), (乙, 正二, _) = 成
        return f"A tank holds {滿} {單}. The tank is {甲} full. Now the tank is {乙} full. How many {單} are {('added' if _多少(乙) > _多少(甲) else 'removed')}?" if 正 and 正二 else ''
    if len(成) == 1 and (not 有):
        怎 = f'The tank is {(成[0][0] if 成[0][1] else 1 - _多少(成[0][0]))} full.'
    elif 有 and (not 成) and (要 == '空'):
        怎 = f'The tank has {有} {單}.'
    else:
        return ''
    return f'A tank holds {滿} {單}. {怎} ' + (f'How many {單} are in the tank?' if 要 == '有' else f'How many more {單} are needed to fill the tank?')

def _每句都聽懂(身: str) -> bool:
    身 = re.sub('(?i)\\b(?:an?|the) [a-z ]+ has an unknown capacity\\. ', '', 身)
    if len(re.findall(f'{_幾成} (?:full|of)', 身)) == 2:
        return True
    return all((re.search('\\d', x) or not _有('跟水有關', x) or re.fullmatch('(?i)(?:it|(?:the|an?) [a-z ]+) (?:is|was|starts|started)(?: out)?(?: now| initially| completely)? (?:empty|full)\\.?', x.strip()) for x in re.split('(?<=[a-z\\d][.;]) ', 身) if x.strip()))

def _多少(成: str):
    from fractions import Fraction
    return Fraction(成.rstrip('%')) / (100 if 成.endswith('%') else 1)
往哪 = _往哪
寫完整 = _寫完整
