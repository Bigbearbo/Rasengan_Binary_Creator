# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
import 螺旋語 as 語
_錢 = '\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?[- ]dollars?'
_成 = '\\d+(?:\\.\\d+)?(?:%| percent)'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: '(?:' + '|'.join(v) + ')' for k, v in 載入.表('概念/退和減.json').items() if k != '說明'}

def _店們(文: str) -> str:
    import 載入
    from 大類小類 import 屬於
    買賣 = 載入.表('概念/一進一出.json')
    們 = {w for w in re.findall('[a-z]+', 文.lower()) if w in 買賣['自己人'] or re.fullmatch(字表()['店補'], w) or any((w == 類 or 屬於(w, 類) for 類 in 買賣['賣東西的地方']))}
    return '(?:' + '|'.join(sorted(們)) + ')' if 們 else '(?!)'

def _值(字: str) -> F:
    return F(re.search('\\d+(?:\\.\\d+)?', 字)[0])

def _合(前: str, 後: str) -> str:
    前 = re.sub('(?i)(?:[,;]| and| but| then| though| although| before| after| when| who| later| so)*\\s*$', '', 前.rstrip())
    後 = 後.lstrip(' ,;')
    後 = re.sub('(?i)^(?:and|but|then|when|so|before|after) ', '', 後)
    return f'{前}, {後}' if 前 and re.search('\\w', 後) else 前 + 後 if 前 else 後[:1].upper() + 後[1:]

def _退(文: str) -> tuple:
    from . import 買單
    表, 店字 = (字表(), _店們(文))
    錢回來 = f"(?:(?:for|to get|and (?:{表['拿到']})|{表['拿到']}|with) (?:a |an |the |his |her |their |that |its |all )?(?:of )?(?:his |her |their )?(?:full |complete |total )?(?:refund|reimbursement|money back|money)(?: for (?:them|it|those))?)"
    店 = f'(?: (?:to|at) the (?:[a-z]+ )?{店字}| right away| immediately| the following day| the same day| because [^,.\\\\d]*| the next (?:day|week)| later| (?:un[a-z]+ )?afterwards?)'
    物 = '(?: of (?:them|(?:the|his|her|their|those|these) (?P<甲>[a-z-]+(?: [a-z-]+){0,2}?)|those|these|(?:the|his|her|their) (?P<丙>[a-z-]+(?: [a-z-]+){0,2}?))| (?P<乙>(?!back\\b|for\\b|to\\b|and\\b|later\\b|the\\b|right\\b|because\\b|that\\b|at\\b|some\\b)[a-z-]+(?: (?!back\\b|for\\b|to\\b|and\\b|later\\b|the\\b|right\\b|because\\b|that\\b|at\\b|some\\b)[a-z-]+){0,2}?))?'
    頭 = '(?P<主>\\b(?:(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+) )?(?:(?:later|then|only|also|soon|had to|decided to) )*)'
    if (m := re.search(f"(?i)(?:^|, |\\. )(?:when |since |because |as )?(?P<幾>\\d+)(?: of (?:the|them|his|her|their|these|those)(?: [a-z]+)?| [a-z]+)? (?:were|was|had|have|are|did not|didn't|turned out|proved|seemed|looked) [^,\\d]*,? (?:(?:so|and) )?(?:he|she|they|[a-z]+) (?:{表['還']}|{表['拿']}) (?:them|it|those|these|those (?P=幾)(?: [a-z]+)?|the (?P=幾)(?: [a-z]+)?)(?: back)?(?:{店}|,? {錢回來})*(?=$|[,.;])", 文)):
        return (_合(文[:m.start()], 文[m.end():]), [語.行('單退', '它', m['幾'])])
    if re.search(f"(?i)\\b{表['還']} (?:some|several|a few|a couple|a handful|many)\\b", 文) or re.search(f"(?i)\\b{表['還']} the (?!(?:{店字}|rest|other)\\b)[a-z]+ (?:ones|[a-z]+s)\\b", 文):
        return (文, [語.行('不懂', '買單', '題目沒說：退了幾個沒說', '')])
    if (m := re.search(f"{頭}{表['還']} (?:both (?:of them|items|things)|everything|all (?:of )?(?:the )?(?:items|things))(?P<尾>(?:{店}|,? {錢回來})*)(?=$|[,.;])", 文)):
        return (_合(文[:m.start()], 文[m.end():]), [語.行('單退', '全都', '全部')])
    if (m := re.search(f"{頭}{表['還']} (?:them all|(?:all|both) (?:of )?(?:them|(?:(?:the|his|her|their|those) )?(?P<甲>(?!of\\b|the\\b)[a-z-]+(?: [a-z-]+)?)))(?P<尾>(?:{店}|,? {錢回來})*)(?=$|[,.;])", 文)):
        return (_合(文[:m.start()], 文[m.end():]), [語.行('單退', 買單._名(m['甲'])[0] if m['甲'] else '它', '全部')])
    for 式, 要錢 in ((f"{頭}{表['還']} (?:those |these |the |all |only |just )?(?P<幾>\\d+){物}(?: back)?(?P<尾>(?:{店}|,? {錢回來})*)(?=$|[,.;]| and\\b| but\\b| then\\b)", False), (f"{頭}{表['帶回']} back (?:only |just )?(?P<幾>\\d+){物}(?P<尾>(?:{店}|,? {錢回來}| that [^,.\\d]*)*)(?=$|[,.;]| and\\b| but\\b| then\\b)", False), (f"{頭}{表['拿']} (?P<幾>\\d+){物} back(?P<尾>(?:{店}|,? {錢回來})*)(?=$|[,.;]| and\\b| but\\b| then\\b)", True)):
        for m in re.finditer(式, 文):
            if 要錢 and (not re.search(f'(?i)refund|money|{店字}', m['尾'])):
                continue
            名 = (m['甲'] or m['乙'] or m['丙'] or '').strip()
            return (_合(文[:m.start()], 文[m.end():]), [語.行('單退', 買單._名(名)[0] if 名 and 名.split()[-1] not in ('one', 'ones') and (not _泛稱(買單._名(名)[0])) else '它', m['幾'])])
    return (文, [])

def _誰的(文: str) -> str:
    from .何時一樣 import 名們
    import 接基本行
    有 = 名們(接基本行.基本行(文.strip() + ' has money.')) if re.search('[A-Z]', 文) else []
    return 有[0] if 有 else ''

def _送(文: str) -> tuple:
    from . import 買單
    表 = 字表()
    if (兩 := re.fullmatch('(?P<前>[^\\d$]*\\d+ [^\\d$]*?),? and (?P<後>\\d+ [^\\d$]*)', 文)):
        頭 = re.match('[^\\d$]*', 文)[0]
        甲們, 乙們 = (_送(兩['前'])[1], _送(頭 + 兩['後'])[1])
        return ('', 甲們 + 乙們) if 甲們 and 乙們 else (文, [])
    m = re.fullmatch(f"(?P<前>[^\\d$]*\\b){表['用掉']} (?:away )?(?P<幾>\\d+)(?: of (?:them|those|(?:the|his|her|their|those) (?P<甲>[a-z-]+(?: [a-z-]+)??))| (?P<乙>[a-z-]+(?: [a-z-]+)??))?(?: of (?:the |his |her |their )?[a-z]+)?(?: away)?(?: (?:to|as|at|on|in|for|with|that|because|during|before|after|when|right|and)\\b[^\\d$]*)?", 文)
    if not m or re.search('(?i)\\b(?:sold|sells?|paid|pays?|buys?|bought|money|dollars?|back)\\b', 文):
        return (文, [])
    名 = (m['甲'] or m['乙'] or '').strip()
    return ('', [語.行('送掉', 買單._名(名)[0] if 名 else '它', m['幾'])])

def _滿額(文: str) -> tuple:
    表 = 字表()
    減 = re.search(f'(?i)(?P<多少>{_成}|{_錢})(?: [a-z]+)? (?:off|discount)\\b', 文) or re.search(f'(?i)\\b(?:discount|reduction) of (?P<多少>{_成}|{_錢})', 文)
    錢們 = [m for m in re.finditer(_錢, 文) if not 減 or not 減.start() <= m.start() < 減.end()]
    if not 減 or len(錢們) != 1 or (not (re.search(f"(?i)\\b{表['整單']}\\b", 文) or re.search('(?i)\\bspen[dt]s?\\b', 文))) or re.search('(?i)\\b(?:each|every|per|first|next|additional) (?!order|purchase|bill)', 文):
        return (文, [])
    門 = 錢們[0]
    左, 右 = (文[:門.start()].rstrip(), 文[門.end():])
    if re.search(f"(?i)\\b{表['超過']}(?: a total of)?$", 左):
        剛好 = '不算'
    elif re.search('(?i)\\bat least$|\\breach(?:es)?$', 左) or re.match('(?i) or (?:more|higher|above|over)\\b', 右):
        剛好 = '算'
    else:
        return (文, [])
    if re.search('\\d', re.sub(f'{_成}|{_錢}', '', 文)):
        return (文, [])
    成 = re.fullmatch(f'(?i){_成}', 減['多少'])
    return ('', [語.行('滿減', str(_值(門[0])), 剛好, '成' if 成 else '元', str(_值(減['多少']) / (100 if 成 else 1)))])

def _身上(文: str) -> tuple:
    表 = 字表()
    放 = f"(?: (?:in (?:cash|(?:his|her|their|the) (?:[a-z]+ )?{表['身上']})|to spend(?: on [a-z ]+?)?|to (?:the|a) [a-z]+(?: [a-z]+)??|with (?:him|her|them)|to start(?: with)?))"
    這些錢 = re.findall(_錢, 文)
    if len(這些錢) == 1 and (re.match('(?:He|She|They)\\b', 文) or _誰的(文[:文.find(這些錢[0])])) and (not re.search('\\d', re.sub(_錢, '', 文))) and (not re.search(f"(?i)(?<!\\w)(?:{表['不是身上']})(?!\\w)", 文)):
        return ('', [語.行('帶錢', '' if re.match('(?:He|She|They)\\b', 文) else _誰的(文[:文.find(這些錢[0])]), str(_值(這些錢[0])))])
    for 式 in (f"(?i)^(?:with|starting with|starting out with|beginning with|having) (?P<錢>{_錢})(?: [a-z' ]+)?, ", f"(?i)(?:(?<=^)|(?<=, )|(?<=\\band ))(?P<主>(?!and\\b|but\\b|so\\b)(?:[a-z']+ ){{1,3}}?){表['手上']} (?:only |just |a total of )?(?P<錢>{_錢})(?P<放>{放}*)(?=$|[,.;]| (?:and|when|before|but|so)\\b)"):
        for m in re.finditer(式, 文):
            主 = (m.groupdict().get('主') or '').strip()
            if 主 and re.search('(?i)\\b(?:each|every|and|the store|the shop|tag|price)\\b', 主):
                continue
            後 = 文[m.end():]
            if 主 and re.match('(?i),? and (?!(?:he|she|they|[A-Z])\\b)', 後) and (not re.match(',? and [A-Z]', 後)):
                後 = f'{主} ' + re.sub('(?i)^,? and ', '', 後)
            return (_合(文[:m.start()], 後), [語.行('帶錢', _誰的(主) or _誰的(後), str(_值(m['錢'])))])
    return (文, [])

def 說了滿多少(題: str) -> bool:
    import 題文正規
    return any((_滿額(段.strip().rstrip('. '))[1] for 句 in 題文正規.切句(題) for 段 in (句, *re.split(', (?:and|but) ', 句)) if ' off' in 段 or 'discount' in 段))

def 平常價(文: str) -> str:
    表 = 字表()
    文 = re.sub(f"(?i)\\b(?:has|have|had) an? {表['平常']} {表['價']} of (?={_錢})", 'cost ', 文)
    return re.sub(f"(?i),? {表['平常地']} (?=(?:costs?|sells? for|sold for|(?:is|are) (?:priced|marked) at) {_錢})", ' ', 文)

def _泛稱(字: str) -> bool:
    return bool(re.fullmatch(f"{字表()['什麼都算']}|{字表()['淡的']}s?", 字.split()[-1] if 字 else ''))

def 不是同一樣(甲: str, 乙: str) -> bool:
    from 大類小類 import 屬於
    甲, 乙 = (x.split()[-1] if x else '' for x in (甲, 乙))
    if len(甲) > 4 and len(乙) > 4 and (甲[:-2] == 乙[:len(甲) - 2]):
        return False
    if not 甲 or not 乙 or 甲 == 乙 or _泛稱(甲) or _泛稱(乙):
        return False
    import 單位換算
    from .逐筆認 import 字表 as 包字
    if any((單位換算.單位(x) or re.fullmatch(包字()['包'], x) for x in (甲, 乙))):
        return False
    return not 屬於(甲, 乙) and (not 屬於(乙, 甲))

def _哪樣少收(前: str, 後: str, 塊: str='off') -> str:
    from . import 買單
    後 = 後 if 'off' in 塊 else ''
    m = re.match('(?i) ?(?:of )?(?:(?:each|every|all|the|its|their) )*(?P<物>[a-z][a-z-]*(?: [a-z][a-z-]*){0,2}?)(?=$|[,.;]| (?:and|at|in|on|when|during|for|this|that|from|until|before|with|if|because|as|his|her|their)\\b)', 後) or re.search('(?i)(?:^|, |where |and |but )(?:(?:all|every|each|the|an?) )*(?P<物>[a-z][a-z-]*(?: [a-z][a-z-]*){0,2}?) (?:(?:is|are|was|were)(?: now| all| on sale for| marked| on sale at)?|at [^,]*(?:is|are|was|were)) ?$', 前)
    名 = 買單._名(m['物'])[0] if m else ''
    return '' if _泛稱(名) else 名

def _減(文: str) -> tuple:
    表 = 字表()
    多少 = f'(?P<多少>{_成}|{_錢})'
    每 = '(?: (?:per|for each|for every|on each|on every|from each|from every) [a-z-]+(?: [a-z-]+)?)'
    if (m := re.search(f"(?i)(?:,? (?:and|but))?(?: (?:is|are|was|were))?(?: now)? ?\\b(?:sold|sells?|costs?|priced|offered|available|marked down|{表['減了']}|(?:drops?|dropped|falls?|fell|goes|went)(?: down)?)(?: now)?(?: at| for| to)? (?P<多少>{_成}) of (?:the|its|their|that|this) (?:{表['平常']} )?(?:{表['價']}|amount)\\b", 文)):
        前 = re.sub('(?i)^(?:it|they|now|today|the (?:store|shop))$', '', re.sub('(?i)\\b(?:formerly|originally|previously|used to)\\b ?', '', 文[:m.start()]).strip())
        return (_合(前 if re.search('\\d', 前) else '', 文[m.end():]), [語.行('單減', '成', str(1 - _值(m['多少']) / 100), '' if re.search('\\d', 前) else _哪樣少收(前 + ' are', ' ', 'off'))])
    if (m := re.search(f"(?i)\\b{表['減了']} (?P<中>(?:(?:its|the|all|their|every|each) )?(?:[^,;]*?)) by {多少}(?= |$|[,.;])", 文)):
        文 = f"{文[:m.start()]}{re.sub('(?i)^(?:all|their|its)(?: of)? ', '', m['中'])} discounted by {m['多少']}{文[m.end():]}"
    for 式 in (f"(?i)(?:(?:is|are|was|were) )?{表['減了']} by {多少}(?P<每>{每}| each| apiece)?", f"(?i)\\b{表['減']} (?:the |its |their )?(?P<它>{表['價']} (?:of (?:each|every) [a-z]+ )?|)by {多少}(?P<每>{每}| each| apiece)?", f"(?i)(?:\\b{表['拿掉']} )?(?:an? )?{多少} {表['減']}(?: off| on| from)?(?P<每>{每}| each| every)?", f"(?i)\\b{表['拿掉']} {多少} from the {表['價']} of (?P<每>each|every)(?= [a-z])", f"(?i)(?:(?:is|are|was|were) )?(?:on sale |{表['拿掉']} )?(?:(?:for|at|with|a|an) )*{多少}[ -]off(?! (?:coupon|deal|sale)? ?(?:when|for))(?P<每>{每}|(?: (?:of )?(?:each|every|all|the price of (?:each|every))\\b(?: (?:item|thing|one|single one)\\b)?)?)"):
        if (m := re.search(式, 文)):
            字 = m['多少']
            if re.fullmatch(f'(?i){_成}', 字):
                行 = 語.行('單減', '成', str(_值(字) / 100), _哪樣少收(文[:m.start()].rstrip() + (' are' if re.match('(?i)(?:is|are|was|were) ', m[0]) else ''), 文[m.end():], m[0]))
            else:
                右 = 文[m.end():]
                一個 = bool((m['每'] or '').strip()) or bool(re.match(f"(?i) (?:from )?(?:its|the|their|an?|each|every) (?:[a-z-]+'s )?{表['平常']} ", 右)) or bool(re.search('(?i)\\b(?:every|each) [a-z\\d $-]+$', 文[:m.start()]))
                if not 一個:
                    return (文, [語.行('不懂', '買單', '少收的那筆，是每個都少還是整單少一次，沒說', '')])
                行 = 語.行('單減', '元', str(_值(字)), _哪樣少收(文[:m.start()].rstrip() + (' are' if re.match('(?i)(?:is|are|was|were) ', m[0]) else ''), 文[m.end():], m[0]))
            尾 = (m['每'] or '').strip()
            留 = re.sub('(?i)^(?:per|for each|for every|on each|on every|from each|from every)\\b.*|^(?:of )?(?:all|each|every|the price of (?:each|every))(?: (?:item|thing|one|single one))?$|^each$|^apiece$', '', 尾)
            接 = 'each ' if re.fullmatch('(?i)(?:of )?(?:each|every|the price of (?:each|every))', 尾) else ''
            後 = 文[m.end():].lstrip()
            if 接 and (名 := re.match('(?i)[a-z][a-z-]*(?: [a-z][a-z-]*){0,2}?(?=$|[,.;]| (?:and|but|on|during|this|at|in|for|when)\\b)', 後)):
                接, 後 = ('', 後[名.end():])
            return (_合(文[:m.start()], f'{留} {接}{後}'.strip()), [行])
    return (文, [])

def _幾個照幾成(文: str) -> tuple:
    from . import 買單
    from 基本.查 import 字式
    表, 誰的 = (字表(), '(?:the |its |their |that )?')
    全 = f"{誰的}{表['平常']} {表['價']}"
    半 = f"{誰的}half(?:[- ]price| off| {誰的}(?:{表['平常']} )?{表['價']})"
    少 = f"(?:{半}|(?P<付>{_成}) of {誰的}(?:{表['平常']} )?{表['價']}|(?P<減>{_成}) off)"
    付幾成 = lambda m: F(1, 2) if not (m['付'] or m['減']) else _值(m['付']) / 100 if m['付'] else 1 - _值(m['減']) / 100
    數 = lambda 字: 字 if 字.isdigit() else '1'
    沒說 = f"(?:{字式('沒說幾個')})"
    if (m := re.search(f'(?i),? (?:(?:and|with|but) )?(?P<幾>\\d+|one) of (?:them|which|these|those)(?: (?:were|was|are|is))? (?:at |for )?{少}(?=$|[,.;]| and\\b)', 文)):
        return (_合(文[:m.start()], 文[m.end():]), [語.行('單折', '它', 數(m['幾']), str(付幾成(m)))])
    件們 = list(re.finditer(f'(?i)\\b(?P<幾>\\d+|(?:a|the) (?:second|2nd) (?:one|1)|another|one|{沒說}|an?)(?: (?!at\\b|for\\b)(?P<物>[a-z-]+(?: (?!at\\b|for\\b)[a-z-]+)?))? (?:at|for) (?:(?P<全>{全})|{少})(?=$|[,.;]| and\\b| but\\b| plus\\b)', 文))
    if not any((not m['全'] for m in 件們)) or (not any((m['全'] for m in 件們)) and all((m['減'] for m in 件們))):
        return (文, [])
    if any((re.fullmatch(沒說, m['幾'].lower()) for m in 件們)):
        return (文, [語.行('不懂', '買單', '題目沒說：買了幾個沒說', '')])
    名們 = [買單._名(m['物'])[0] if m['物'] and m['物'] not in ('one', 'ones', 'more', 'others') else '' for m in 件們]
    折 = [語.行('單折', 名 or next(filter(None, 名們), '它'), 數(m['幾']), str(付幾成(m))) for m, 名 in zip(件們, 名們) if not m['全']]
    if len({*名們} - {''}) < 2:
        夾 = [文[a.end():b.start()].strip(' ,').lower() for a, b in zip(件們, 件們[1:])]
        if any((x not in ('and', 'plus', 'but', '', 'and then') for x in 夾)):
            return (文, [語.行('不懂', '買單', '打折的跟沒打折的是不是同一次買的，看不出來', '')])
        物 = next((m['物'] for m, 名 in zip(件們, 名們) if 名), 'of them')
        return (f"{文[:件們[0].start()]}{sum((int(數(m['幾'])) for m in 件們))} {物}{文[件們[-1].end():]}", 折)
    if len({*名們}) < len(名們):
        return (文, [語.行('不懂', '買單', '哪幾個打折，看不出來', '')])
    for m in reversed(件們):
        文 = f"{文[:m.start()]}{數(m['幾'])} {m['物']}{文[m.end():]}"
    return (文, 折)

def _是人(字: str) -> bool:
    from 大類小類 import 屬於
    from . import 買單
    return 字.lower() in ('him', 'her', 'them') or 屬於(買單._幹(字.lower()), 'person')

def _少一次(文: str) -> tuple:
    表 = 字表()
    if re.search('(?i)\\b(?:if|when|orders? (?:over|of|above)|(?:voucher|coupon|refund|rebate)s? (?:on|for|with|per) (?:each|every|[a-z]+$))\\b', 文):
        return (文, [])
    主 = '(?:,? (?:and|but|then|later|after that,?|afterwards?,?))*(?:(?:^| )(?:he|she|they|(?:the|a) [a-z]+|[A-Z][a-z]+))?(?: (?:then|later|also))*'
    式們 = (f"(?:,? (?:is|was|were|are) reduced(?: once)? by|{主} (?:uses?|used|applies|applied|has|had|redeem(?:s|ed)?|with)) (?:an?|one|his|her|their) (?P<多少>{_錢})(?: off)? {表['抵一次']}(?: (?:once|one time|on the (?:order|bill|total|purchase)|at (?:the )?checkout))*", f"{主} {表['拿到']}(?: back)? an? (?:partial |cash |small )?{表['退錢']} of (?P<多少>{_錢})", f'{主} (?:returns?|returned|refunds?|refunded|gives? back|gave back) (?P<多少>{_錢}) (?:back )?to (?:(?:the |a )?(?P<人>[a-z]+)|[A-Z][a-z]+)')
    for 式 in 式們:
        if (m := re.search(f'(?i:{式})(?=$|[,.;])', 文)):
            if (人 := m.groupdict().get('人')) and (not _是人(人)):
                continue
            return (_合(文[:m.start()], 文[m.end():]), [語.行('滿減', '0', '算', '元', str(_值(m['多少'])))])
    return (文, [])

def _原價(文: str) -> tuple:
    表 = 字表()
    文 = re.sub(f"(?i),? {表['平常地']} ((?:[a-z]+ ){{1,2}})({_錢})(?=$|[,;.]| (?:and|but|though|while)\\b)", ' \\1\\2 each', 文)
    文 = re.sub(f"(?i),? {表['平常地']}\\b", '', 文)
    文 = re.sub(f"(?i)^{表['平常地']},? ", '', 文)
    文 = re.sub(f"(?i)(?:(?:\\b(?:an?|the|during|in|on|this|that|with|today's) )*\\b(?:[a-z]+ )??\\b{表['淡的']}\\b)(?! (?:price|prices)\\b)", ' ', 文)
    文 = re.sub('\\s+', ' ', 文).strip()
    if (m := re.search(f"(?i)(?:(?:from|off|of|on) )?(?:(?:its|the|their|an?|each|every) )?(?:(?P<物>[a-z-]+)'s )?(?:{表['平常']} (?P<錢>{_錢}) {表['價']}|{表['平常']} {表['價']} (?:of|at) (?P<錢二>{_錢}))\\b", 文)):
        return (_合(文[:m.start()], 文[m.end():]), [語.行('單價', '它', str(_值(m['錢'] or m['錢二'])), '1', '')])
    if len(re.findall(_錢, 文)) == 1 and (m := re.search(f'(?i)(?:\\b(?:all|of|on|the|its|their|to|at) )*(?P<錢>{_錢}) (?!(?:each|every|per|an?|apiece|and|for|on|in|at|to|when|if)\\b)(?P<物>[a-z][a-z -]*)', 文)):
        from . import 逐筆認
        if (名 := 逐筆認._名(m['物'])):
            return (_合(文[:m.start()], ''), [語.行('單價', 名, str(_值(m['錢'])), '1', '')])
    return (文, [])

def 抽(文: str) -> tuple:
    文, 出 = (文.strip().rstrip('. '), [])
    原 = 文
    文, 折 = _幾個照幾成(文)
    if any((語.種類(x) == '不懂' for x in 折)):
        return (原, 折)
    if 折:
        餘, 別 = 抽(文)
        return (餘, [*折, *別])
    文, 少 = _少一次(文)
    if 少:
        餘, 別 = 抽(文)
        return (re.sub('(?i)^(?:the|his|her|their) (?:bill|total|order) (?:for|of) (?=\\d+ [a-z])', 'He buys ', 餘), [*少, *別])
    if (頭字 := 文[:1]).isupper() and re.match(f"{字表()['還']} \\d", 頭字.lower() + 文[1:]):
        文 = f'They {頭字.lower()}{文[1:]}'
    if re.search(f"(?i)\\b{字表()['還']} \\d", 文):
        文 = re.sub('(?i),? (?:and|then) (?:gives?|gave|giving) (?:their |the |those )?([a-z]+) (?:an? |their )?(?:full )?(?:refunds?|money back)', lambda m: '' if _是人(m[1]) else m[0], 文)
        文 = re.sub('(?<=[a-z]) at (?:the|their|its) (?:full )?(?:purchase |original )?price$', '', 文)
    文, 退 = _退(文)
    if any((語.種類(x) == '不懂' for x in 退)):
        return (原, 退)
    if not re.search('\\d', 原):
        return ('', 退) if 退 and re.fullmatch('(?i)\\W*(?:later|then|afterwards?|after that|the next (?:day|week)|that (?:evening|afternoon|night)|unfortunately|however)?\\W*', 文) else (原, [])
    if not 退:
        for 一種 in (_滿額, _送):
            餘, 行 = 一種(文)
            if 行:
                return (餘, 行)
    if not 退:
        文, 減 = _減(文)
        if 減 and re.search(f"(?i)\\b{字表()['條件']}\\b", 原):
            return (原, [])
        if any((語.種類(x) == '不懂' for x in 減)):
            return (原, 減)
        if 減:
            文, 價 = _原價(文)
            出 += [*減, *價]
    文, 手 = _身上(文)
    出 += [*退, *手]
    return (文, 出) if 出 else (原, [])

def 比誰(文: str) -> tuple:
    花 = '(?:spen[dt]|pa(?:y|id))'
    if (m := re.search(f'(?:[Hh]ow much|[Hh]ow many) (?P<向>more|less|fewer)(?: money| dollars)? (?:did|does|will|do) (?P<甲>[A-Z][a-z]+) {花} than (?P<乙>[A-Z][a-z]+)\\b', 文)):
        return ('差', m['甲'], m['乙']) if m['向'] == 'more' else ('差', m['乙'], m['甲'])
    if (m := re.search(f'[Hh]ow (?:much(?: money)?|many dollars) (?:did|do|will) (?P<甲>[A-Z][a-z]+) and (?P<乙>[A-Z][a-z]+) {花}\\b', 文)):
        return ('共', m['甲'], m['乙'])
    return ()

def 問(文: str) -> tuple:
    表 = 字表()
    文 = 文.strip().rstrip('? ')
    if re.search(f"(?i)\\b{表['收入']}\\b", 文) and (not re.search('\\d|(?i:\\b(?:each|per|if|more|less)\\b)', 文)):
        return ('', 語.行('求單', '共', '', '', '元', ''))
    if re.search('(?i)\\b(?:sav(?:es?|ed|ings?))\\b', 文) and re.search(f"(?i)\\b(?:how (?:much|many {表['錢字']})|what (?:is|are|was|were))\\b", 文) and (not re.search('(?i)\\b(?:left|percent|each|per|if .* instead)\\b|%', 文)):
        餘 = re.sub('(?i)\\b(?:how much(?: money)?(?: in dollars)?|how many dollars|what (?:is|are|was|were) (?:the |his |her |their )?(?:total |combined )?savings?|(?:is |are )?sav(?:es?|ed|ings?))\\b', '', 文)
        return (餘, 語.行('求單', '省', '', '', '元', ''))
    if re.search(f"(?i)\\b{表['淨']}\\b", 文) and re.search('(?i)\\b(?:how much|how many dollars|what (?:is|was))\\b', 文) and re.search('(?i)\\b(?:spen[dt]|spending|spends|pa(?:ys?|id)|paying|costs?|bill)\\b', 文) and (not re.search('\\d', 文)):
        return ('', 語.行('求單', '共', '', '', '元', ''))
    if re.search('(?i)\\bhow (?:much(?: money| cash)?|many dollars)\\b', 文) and re.search(f"(?i)\\b{表['剩錢']}\\b", 文) and (not re.search('\\d', 文)):
        return ('', 語.行('求單', '找', '', '', '元', ''))
    if re.search('(?i)\\b(?:what|how much) (?:is |was )?(?:(?:his|her|their|the) )?(?:(?:remaining|final|new|ending) )?balance\\b', 文) and (not re.search('\\d', 文)):
        return ('', 語.行('求單', '找', '', '', '元', ''))
    if re.search('(?i)\\b(?:(?:net|effective|final|actual) (?:cost|price|amount)|amount (?:(?:he|she|they|[A-Z][a-z]+) )?(?:paid|spent|due|owed))\\b', 文) and (not re.search('\\d|(?i:\\b(?:each|per)\\b)', 文)):
        return ('', 語.行('求單', '共', '', '', '元', ''))
    if (m := re.search(f"(?i)\\bhow many (?!{表['錢字']}\\b)(?P<物>[a-z-]+(?: [a-z-]+){{0,3}}?) (?:d[a-z]+|are|is|were|will|has|have) ", 文 + ' ')) and re.search(f"(?i)\\b{表['留著']}\\b", 文) and (not re.search('\\d', 文)):
        from . import 買單
        return ('', 語.行('求單', '留', *買單._名(m['物']), '元', ''))
    return (文, '')
