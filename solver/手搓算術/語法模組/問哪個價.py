# -*- coding: utf-8 -*-
import re
from collections import namedtuple
from functools import lru_cache
import 題文正規
import 文法部件
import 詞形
from 事實種類 import 分不清
from 概念.價錢 import _主線, 一筆錢, 向, 字表
問價 = namedtuple('問價', '哪 幾 向 物 說', defaults=('',))
_空字 = set('how much many what is was are were will would does do did can could the a an it its them they their this that those by of for in on to at with from if had been be being money dollar dollars price prices cost costs worth amount total pay paid pays spend spent charge charged go went come came gone get got you one someone somebody anyone customer customers shopper shoppers buyer buyers person people store shop seller each every all altogether there buying'.split())
_拿 = set('taken took take knocked knock marked mark'.split())
_介 = '(?:at|for|after|with|during|including|following|because of|thanks to|under|before|without|excluding|on|in)'
_冠 = '(?:the|this|that|its|their|any|a)'
_數 = {**{w: i for i, w in enumerate('one two three four five six seven eight nine ten eleven twelve'.split(), 1)}}

def _方向(w: str) -> str:
    if (v := 向(w)):
        return v
    原 = 詞形.動詞原形(w) or w
    return 向(原, True) if 原 != w or any((w in _主線()[k] for k in ('升', '使升', '降', '使降'))) else ''

def _是名字(文: str) -> set:
    return {w for w in re.findall('\\b(?:an?|the|each|\\d+) ([a-z]+)\\b', 文) if 詞形.動詞原形(w) not in (None, w) and 文法部件.型別(w)}

def _說哪個(段: str) -> str:
    字們 = re.findall('[a-z]+', 段)
    原字 = set(字表()['原來']) | set(字表()['最早'])
    if not ({'price', 'prices', 'cost', 'rate', 'sale', 'deal', 'change'} & set(字們) or any((_方向(w) for w in 字們))):
        return ''
    if 字們[0] in ('before', 'without', 'excluding'):
        return '' if set(字們) & (原字 | {'new'}) else '原'
    if 原字 & set(字們):
        return '原'
    return '現' if 'sale' in 字們 or 'deal' in 字們 or 字們[0] in ('after', 'with', 'including', 'following') or set(字們) & set(字表()['現在']) or any((_方向(w) for w in 字們)) else ''

@lru_cache(4096)
def 讀(問: str):
    文 = 問.lower().strip().rstrip('?').replace('marked-down', 'discounted').replace('marked down price', 'discounted price')
    if '?' not in 問 or '$' in 文 or re.search('\\d\\s*%|\\d\\.\\d|\\bhow many (?!dollars)', 文):
        return None
    哪們, 說 = (set(), [])
    文 = re.sub('\\boff (?=(?:the|its) (?:original|regular|old|usual|normal|full|initial) (?:price|cost)\\b)', 'off off ', 文)
    文 = re.sub('\\b(?:than|from|compared to|below|above|off) (?:it (?:was|did|cost) )?(?:before|(?:the|its) (?:original|regular|old|usual|normal|full|initial) (?:price|cost))\\b', ' ', 文)

    def 收(m):
        if re.fullmatch('with (?:(?:the|a|an|their|its) )?[a-z-]+(?: [a-z-]+)? costs?', m[0]) and (not any((_方向(w) for w in m[0].split()[1:-1]))):
            return m[0]
        if (是 := _說哪個(m[0])):
            哪們.add(是)
            說.append(m[0])
        return ' ／ ' if 是 else m[0]
    文 = re.sub(f'\\b{_介} (?:{_冠} )?(?:(?!{_介}\\b)[a-z-]+ ){{0,2}}?(?:price|cost|rate|sale|deal|discount|markdown|reduction|decrease|increase|markup|raise|rise|hike|drop|fall|cut|change|coupon)\\b(?! of (?:the )?(?:discount|increase))', 收, 文)
    文 = re.sub('\\bthe ([a-z-]+) (price|cost)\\b', lambda m: 哪們.add(是) or ' price ' if (是 := _說哪個('at ' + m[0])) else m[0], 文)
    for 字, 是 in (('now|today|currently|on sale', '現'), ('before|originally|initially|normally|regularly|usually|at first', '原')):
        if re.search(f'\\b(?:{字})\\b', 文):
            哪們.add(是)
            文 = re.sub(f'\\b(?:{字})\\b', ' ／ ', 文)
    名們 = _是名字(文)
    幾, 向們, 物, 前 = ([], set(), [], '')
    for w in re.findall("[a-z'-]+|\\d+|／", 文):
        if w.isdigit() or (w in _數 and w != 'one'):
            幾.append(int(w) if w.isdigit() else _數[w])
        elif w == '／' or w in _空字 or (w in _拿 and re.search('\\boff\\b', 文)):
            pass
        elif w not in 名們 and (v := _方向(w)):
            向們.add(v)
        elif not 物 or 前 == '物':
            物.append(w)
            前 = '物'
            continue
        else:
            return None
        前 = ''
    if len(向們) > 1 or len(幾) > 1 or (幾 and (幾[0] < 1 or not 物)) or (len(物) > 3):
        return None
    幾 = 幾[0] if 幾 else 1
    if 向們:
        return 問價('差', 幾, 向們.pop(), ' '.join(物))
    return 問價(哪們.pop(), 幾, '', ' '.join(物), 說[0] if 說 else '') if len(哪們) == 1 and re.search('\\b(?:costs?|prices?|pays?|paid|spend|spent|charged?|worth|total|much)\\b', 文) else None
_買 = re.compile('(?i)\\b(?:buys?|bought|purchase[sd]?|orders?|ordered|pays?|paid|spends?|spent|has|have|had|earns?|gets?|got|saves?|saved)\\b')
_有稅 = re.compile('^(?P<頭>(?:An?|The|Each|One) [a-z -]+ (?:costs?|is|sells for|is priced at) (?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars))(?:,)? plus (?:an? )?(?P<成>\\d+(?:\\.\\d+)?%) (?:sales )?tax\\.$')
_錢 = '\\$\\d+(?:\\.\\d+)?'
_帶減元 = re.compile('(?i)^(An? [a-z -]+? (?:costs?|is|sells for) \\$\\d+(?:\\.\\d+)?) with an? (\\$\\d+(?:\\.\\d+)?) (?:discount|markdown|reduction)\\.$')
_照原價打 = re.compile('(?i)(?:(?<=discount)|(?<=markdown)|(?<=increase)|(?<=reduction)) (?:on|off|from|of|over) (?:its|the) (?:original|regular|usual|normal|full|initial|list) (?:price|cost)(?=[,.])')
_減元 = re.compile(f'^(?:After an? (?P<甲>{_錢}) (?P<乙>[a-z]+), )?(?P<物>[Aa]n?|[Tt]he) (?P<名>[a-z]+(?: [a-z]+){{0,2}}?) (?:sells for|costs?|is|was) (?P<價>{_錢})(?: after an? (?P<丙>{_錢}) (?P<丁>[a-z]+))?\\.$')

def _拆減元(句: str) -> list:
    m = _減元.match(句)
    if not m or bool(m['甲']) == bool(m['丙']) or (not (v := _方向(m['乙'] or m['丁']))):
        return [句]
    return [f"The price of a {m['名']} {('rises' if v == '漲' else 'drops')} by {m['甲'] or m['丙']}.", f"The {m['名']} costs {m['價']} now."]

def 短問(看: 問價) -> str:
    物 = 看.物 or 'it'
    幾個 = f'{看.幾} {物}' if 看.幾 > 1 else f'the {物}' if 看.物 else 'it'
    做 = 'do' if 看.幾 > 1 else 'does'
    if 看.哪 == '差' and 看.幾 == 1:
        return f"By how much did the price{(' of the ' + 物 if 看.物 else '')} {('rise' if 看.向 == '漲' else 'drop')}?"
    if 看.哪 == '差':
        return f'A buyer buys {幾個}. How much does the buyer save?' if 看.向 == '跌' else ''
    if 看.哪 == '原':
        if 看.幾 > 1:
            return f'How much did {幾個} cost originally?'
        return f"What was the price {('before the ' + 看.說.split()[-1] if 看.說.startswith(('before', 'without')) else 'originally')}?" if 看.說 else ''
    return f'How much {做} {幾個} cost now?'
_均價 = re.compile("(?i)^(?:their|the|the (?P<物>[a-z]+)'|these) average (?:price|cost)(?: (?:per|for each|of each|for one) [a-z]+| of (?:the|these) [a-z]+)? (?:is|was) (?P<錢>\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)(?: (?:each|apiece|per [a-z]+))?\\.$|^(?:the|these) [a-z]+ (?:have|had) an average (?:price|cost) of (?P<錢二>\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)(?: each| apiece)?\\.$")

def 均價(題: str) -> str:
    import 詞形
    import 題文正規
    *身, 問 = 題文正規.切句(re.sub(',? and (?=(?:their|the) average (?:price|cost))', '. ', re.sub("\\bWhat's\\b", 'What is', 題))) or ['']
    身 = [x[:1].upper() + x[1:] for x in 身]
    中 = [i for i, x in enumerate(身) if _均價.match(x)]
    if len(身) != 2 or len(中) != 1 or (not re.search('(?i)\\b(?:total|combined|sum of (?:their|the) (?:prices|costs)|altogether|in all|all (?:of )?(?:the|\\d+))\\b', 問)) or re.search('(?i)\\baverage\\b|\\d', 問):
        return 題
    別 = 身[1 - 中[0]]
    數 = re.findall('\\b(\\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty) (?:[a-z]+ )?([a-z]+)\\b', 別, re.I)
    if len(re.findall('\\d+|\\b(?:more|fewer|less|half|twice)\\b', 別)) > 1 or len(數) != 1:
        return 題
    m = _均價.match(身[中[0]])
    物 = next((w for w in re.search(f'(?i)\\b{數[0][0]} ((?:[a-z]+ ){{0,2}}[a-z]+)', 別)[1].split() if 詞形.幹(w) not in (None, w)), '')
    人 = re.search('\\b(?!It\\b|At\\b|The\\b|In\\b|A\\b|From\\b|On\\b)[A-Z][a-z]+\\b', 別)
    return f"Each pen costs {m['錢'] or m['錢二']}. {(人[0] if 人 else 'Tom')} buys {數[0][0]} pens. How much does {(人[0] if 人 else 'Tom')} spend?" if 物 else 題

def 照題(題: str) -> str:
    from 概念 import 漲跌
    *前們, 問 = 題文正規.切句(題)
    前們 = [y for x in 前們 for y in 題文正規.切句(_帶減元.sub('\\1. The price drops by \\2.', _照原價打.sub('', x)))]
    描 = ' '.join(前們)
    if re.search('(?i)\\b(?:his|her|their|my) (?:[a-z]+ )?savings\\b', 描):
        return 題
    if not 1 <= len(前們) <= 3 or _買.search(描) or re.search('(?<=[a-z,] )[A-Z][a-z]', 描 + ' ' + 問) or (not re.search('\\$|\\bdollars?\\b', 描)):
        return 題
    if 漲跌.問哪次(問) and len(re.findall('\\d+(?:\\.\\d+)?|\\bhalf\\b', 描)) > 2:
        return 題
    if (m := (_有稅.match(前們[-1]) if 'tax' in 問 else None)):
        前們, 問 = ([*前們[:-1], m['頭'] + '.', f"The price rises by {m['成']}."], re.sub('(?:\\bthe )?(?:\\bsales )?\\btax\\b', 'the increase', 問))
    elif re.search('(?i)\\btax', 題) or not re.search('\\d+(?:\\.\\d+)?(?:%| percent)|\\bhalf\\b|\\$\\d', 描) or (not any((_方向(w) for w in {*re.findall('[a-z]+', 描.lower())} - _是名字(描.lower())))):
        return 題
    if not (看 := 讀(問)) or (看.物 and (not _說過(看.物, 描) or 一筆錢(看.物.split()[-1]) == '是')):
        return 題
    if 看.哪 == '差' and len(re.findall('\\d+(?:\\.\\d+)?', 描)) > 2:
        return 題
    if 看.哪 == '現' and re.search('(?i)\\b(?:was|were) [^.]*\\b(?:off|on sale)\\b[^.]*\\b(?:yesterday|last (?:week|month))\\b', 描):
        raise 分不清('昨天的特價，現在還有沒有，題目沒說')
    if 看.幾 > 1 and 看.哪 != '原' and re.search('(?i)\\b(?:coupon|voucher|rebate)', 描) and ('%' not in 描) and (' percent' not in 描) and (not re.search('(?i)\\b(?:each|every)\\b', 描)):
        raise 分不清('一張券買好幾個，是每一個都便宜，還是一共便宜一次，題目沒說')
    return ' '.join([*(y for x in 前們 for y in _拆減元(x)), 新]) if (新 := 短問(看)) else 題

def _說過(物: str, 描: str) -> bool:
    頭 = 物.split()[-1]
    return any((w == 頭 or w in 詞形.詞形們(頭) or 頭 in 詞形.詞形們(w) or (w.rstrip('s') == 頭.rstrip('s')) for w in re.findall('[a-z-]+', 描.lower())))

def 換句(問: str) -> list:
    return [f'{看.幾} {看.物} cost x dollars.'] if (看 := 讀(問)) and 看.哪 == '原' and (看.幾 > 1) else []

def 問原價幾個(問: str) -> int:
    return 看.幾 if (看 := 讀(問)) and 看.哪 == '原' and (看.幾 > 1) else 0
