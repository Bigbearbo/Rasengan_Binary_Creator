# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 拔問
import 數詞
import 詞形
import 題文正規
from 概念.價錢 import 一筆錢, 向, 字表
_成字 = {'half': F(1, 2), 'a half': F(1, 2), 'one-half': F(1, 2), 'a third': F(1, 3), 'one-third': F(1, 3), 'one third': F(1, 3), 'two-thirds': F(2, 3), 'two thirds': F(2, 3), 'a quarter': F(1, 4), 'one-quarter': F(1, 4), 'one quarter': F(1, 4), 'a fourth': F(1, 4), 'one-fourth': F(1, 4), 'one fourth': F(1, 4), 'three-quarters': F(3, 4), 'three quarters': F(3, 4), 'three-fourths': F(3, 4), 'three fourths': F(3, 4), 'a fifth': F(1, 5), 'one-fifth': F(1, 5), 'one fifth': F(1, 5), 'two-fifths': F(2, 5), 'a tenth': F(1, 10), 'one-tenth': F(1, 10)}
_錢 = '(?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?[- ]dollars?)'
_成 = '(?:\\d+(?:\\.\\d+)?(?:%| percent)|\\b(?:' + '|'.join(sorted(map(re.escape, _成字), key=len, reverse=True)) + ')\\b)'
_哪個 = '|'.join(sorted({*(w for w in 字表()['原來']), 'marked', 'listed'}))
_停 = '(?:will|would|can|comes|came|is|are|was|were|has|have|had|by|for|with|during|at|on|in|from|to|of|that|which|and|or|if|when|after|before|now|today|drops?|falls?|rises?|sells?|costs?|goes|gets|this|each|every|per|down|off)'
_名 = f'(?:(?:pair|set|pack|box|bottle|bag) of )?(?:(?!{_停}\\b)[a-z][a-z-]*)(?: (?!{_停}\\b)[a-z][a-z-]*){{0,2}}'
_冠 = '(?:[Aa]n?|[Tt]he|[Ii]ts|[Hh]is|[Hh]er|[Tt]heir|[Tt]hat|[Tt]his)'
_價前 = [re.compile(f'\\b{_冠} (?:(?:{_哪個}) )?(?P<價>{_錢}) (?:(?:{_哪個}) )?(?:price|cost)(?: tag)? (?:of|for|on) (?:an?|the|each) (?P<物>{_名})'), re.compile(f'\\b{_冠} (?:(?:{_哪個}) )?(?P<價>{_錢}) (?:(?:{_哪個}) )?(?P<己>price|cost)\\b(?! (?:of|for|on)\\b)'), re.compile(f'\\b{_冠} (?P<價>{_錢}) (?!off\\b|discount|coupon|rebate|markdown|reduction|voucher|sale|fee|bill|increase|decrease|drop|cut|gift|credit|raise|tip|tax|deposit|budget|per\\b)(?P<物>{_名})')]
_標價 = re.compile(f'^(?:(?P<冠>An?|The|Each|Every|One) )?(?P<物>[A-Za-z][a-z-]*(?: of)?(?: (?!{_停}\\b|(?:regularly|normally|usually|originally|typically|initially|priced|that|costing)\\b)[a-z][a-z-]*){{0,3}}),?(?: (?:is|are|was|were))?(?: (?:that|which))?(?: (?:regularly|normally|usually|originally|typically|initially))? (?:costs?|costing|sells? for|selling for|(?:is |was )?priced at|(?:is |was )?marked|goes for|retails? for|with (?:an? )?(?:[a-z]+ )?price of|(?:has|had) (?:an? )?(?:[a-z]+ )?price of) (?P<價>{_錢})(?P<各> each| apiece)?(?:,? and |,? but |, | |(?=\\.))(?P<尾>.*)$')
_剩成 = re.compile(f'\\b(?:at|for|pays?|paid) (?:only )?(?P<成>{_成}) of (?:its|the|their|his|her) (?:{_哪個}) (?:price|cost)\\b')
_不碰 = re.compile("(?i)\\b(?:if|unless|except|whether|only|either|each additional|second|third pair|members?(?! card)|students? (?:get|receive)|seniors?|children|up to|or more|not|never|n't|instead|than|another|twice|times|tax|tip|fee|shipping|then|again|next|per)\\b|\\bfor (?:[a-z]+ )?(?:customers|buyers of)\\b|n't\\b")

def _值(字: str) -> F:
    字 = re.sub('^1[- ](?=[a-z])', 'one-', 字.lower().strip())
    if (m := re.fullmatch('(\\d+) ?/ ?(\\d+)', 字)):
        return F(int(m[1]), int(m[2]))
    if (m := re.fullmatch('(\\d+)[- ]([a-z]+?)s?', 字)) and m[2] in 數詞.分母值:
        return F(int(m[1]), 數詞.分母值[m[2]])
    return _成字[字] if 字 in _成字 else F(re.sub('[^\\d.]', '', 字)) / 100

def _寫成(x: F) -> str:
    百 = x * 100
    return f'{float(百):g}%' if 百.denominator in (1, 2, 4, 5, 10) else f'{x.numerator}/{x.denominator}'

def _往(句: str) -> str:
    出, 字們 = (set(), re.findall('[a-z]+', 句.lower()))
    for w in 字們:
        if w in ('offer', 'offers', 'a', 'sale', 'on', 'for', 'is', 'in', 'the', 'price') or w in 字表()['原來']:
            continue
        原 = 詞形.動詞原形(w) or w
        if (v := ('跌' if 原 == 'remove' else 向(w) or (向(原, True) if 原 != w else ''))):
            出.add(v)
    return 出.pop() if len(出) == 1 else ''
_不算數 = re.compile('(?i)\\b(?:tomorrow|will be|next (?:day|week|month|year)|is over|are over|ended|expired|back to|almost|nearly|every (?:day|week|month|year)|and (?:its|his|her|their|the|an?) [a-z]+ (?:is|are)|(?:the )?full price)\\b')
_哪裡賣 = re.compile('(?i:\\bonline\\b|\\bin[- ]stores?\\b|\\b(?:the |its )?store price\\b|\\bat home\\b)|\\b(?:in|at) (?:Store )?[A-Z][A-Za-z]*')

def _講的不是這個(前們: list, 問: str) -> bool:
    描 = ' '.join(前們)
    if _不算數.search(描):
        return True
    甲, 乙 = ({x.lower() for x in _哪裡賣.findall(y)} for y in (描, 問))
    return bool(乙 - 甲) or (bool(甲 - 乙) and 'online shop' not in 描.lower() and ('online store' not in 描.lower()))

def _讀一句(句: str):
    if _不碰.search(句) or re.search('(?i)\\b(?:after|following|once|already|includ\\w+|reflect\\w*|two|three|four|five|six)\\b', re.sub(f'(?i){_成}', '', 句)):
        return None
    物, 價, 剩 = ('', '', 句)
    if (m := _標價.match(句)):
        物, 價, 剩 = (m['物'], m['價'] + (' each' if m['各'] else ''), m['尾'])
    else:
        for 樣 in _價前:
            if (m := 樣.search(句)):
                價 = m['價']
                if '己' in m.re.groupindex:
                    if not (頭 := re.match(f'^(?:An?|The) (?P<物>{_名}) (?:is|was|has|had|drops|fell|falls|sells)\\b', 句)):
                        return None
                    物 = 頭['物']
                    剩 = 句[:m.start()] + 'its regular price' + 句[m.end():]
                else:
                    物 = m['物']
                    剩 = 句[:m.start()] + ('its regular price' if 'price' in m[0] or 'cost' in m[0] else 'it') + 句[m.end():]
                break
    if 物 and (物.split()[-1] in 字表()['按期付的'] or 一筆錢(物.split()[-1]) == '是'):
        return None
    if 價 and (not re.search(f'\\d|{_成}', 剩)):
        return None
    剩 = re.sub('\\b(cut|reduced|slashed) in half\\b', '\\1 by half', 剩)
    if (m := _剩成.search(剩)):
        值 = 1 - _值(m['成'])
        變, 剩 = (f'The price drops by {_寫成(值)}.', 剩[:m.start()] + 剩[m.end():])
        return (物, 價, 變) if 0 < 值 < 1 and (not re.search(f'\\d|{_成}', 剩)) else None
    數們 = re.findall(f'{_錢}|{_成}', 剩)
    if len(數們) != 1 or re.search('\\d', re.sub(f'{_錢}|{_成}', '', 剩)) or (not (v := _往(剩.replace(數們[0], ' ')))):
        return None
    if re.search(f'\\bto (?:only )?{re.escape(數們[0])}', 剩):
        return None
    if not 價 and (not re.search('(?i)\\b(?:price|cost|discount|off|coupon|rebate|markdown|sale)\\b', 剩)):
        return None
    值 = re.sub('[- ]dollars?', ' dollars', 數們[0]) if re.fullmatch(_錢, 數們[0]) else _寫成(_值(數們[0]))
    return (物, 價, f"The price {('drops' if v == '跌' else 'rises')} by {值}.")
_形容 = '(?:sale|reduced|new|final|discounted|student|net|current|resulting|adjusted|marked-down|promotional|selling|lower|total|monthly|weekly|yearly|annual)'
_問現在 = [re.compile(f'(?i)^what (?:is|was|will be) (?:the|its|their) (?:{_形容} )+(?:price|cost)(?: (?:of|for) (?:the|an?) [a-z -]+)?(?: after (?:the|this) [a-z ]+)?\\?$'), re.compile('(?i)^what (?:is|was|will be) (?:the|its|their) (?:price|cost)(?: (?:of|for) (?:the|an?) [a-z -]+?)? (?:after (?:the|this) [a-z ]+|now|today)\\?$'), re.compile('(?i)^how much (?:does|do|will|would) (?:it|they|the [a-z -]+?) (?:cost|sell for)(?: you)?(?: now| today| this week| on sale| after (?:the|this) [a-z ]+| during [a-z ]+)?\\?$'), re.compile('(?i)^how much (?:is|are) (?:it|they|(?:the|an?) [a-z -]+?)(?: now| today| this week| on sale| after (?:the|this) [a-z ]+)?\\?$'), re.compile('(?i)^(?:how much|what) did (?:you|she|he|[A-Z][a-z]+|the (?:buyer|customer|shopper)) (?:pay|spend)(?: for (?:it|them|the [a-z -]+))?(?: in total)?\\?$'), re.compile('(?i)^(?:how much|what) (?:does|do|will|would|must) (?:you|she|he|(?:an?|the) (?:buyer|customer|shopper|person)) pay(?: for (?:it|them|(?:the|an?|one) [a-z -]+))?(?: now| today| after (?:the|this) [a-z ]+| in total)?\\?$')]
_只說價 = re.compile(f'^(?:The (?:(?:{_哪個}) )?price of (?:an?|the|one) (?P<甲>{_名}) (?:is|was)|(?:An?|The|One) (?P<乙>{_名}) (?:is|was)) (?P<價>{_錢})\\.$')
_買 = re.compile(f'^(?:[A-Z][a-z]+|She|He|They) (?:buys?|bought) (?:\\d+|two|three|four|five|six|seven|eight|nine|ten) (?P<物>[a-z]+(?: [a-z]+)?)\\.$')
_問變了 = re.compile('(?i)^(?:how much|what) (?:is|was) the (?:amount of the )?(?:price )?(?P<字>increase|markup|raise|hike|rise|decrease|drop|cut|reduction|markdown|discount)(?: in (?:price|dollars))?\\?$')

def _問的是現在(問: str) -> bool:
    剩 = re.sub(f'(?i)\\bafter (?:the|this) [a-z ]+|\\b{_形容} (?=(?:price|cost)\\b)|\\bon sale\\b', ' ', 問.lower())
    return any((樣.match(問) for 樣 in _問現在)) and (not any((向(w) or w in ('original', 'originally', 'before', 'difference', 'change', 'savings', 'percent') for w in re.findall('[a-z]+', 剩))))

def _短名(物: str) -> str:
    return re.sub('^(?:pair|set|pack|box|bottle|bag) of ', '', 物[0].lower() + 物[1:])
_命令 = 拔問._或('命令')
_問原價 = re.compile(f"(?i)^(?:(?:what|how much) (?:was|is) (?:the|its|their|his|her) (?:[a-z]+'s )?(?:{_哪個}|old|usual|full) (?:price|cost|selling price)\\b[^?.$\\d]*[?.]|{_命令} (?:the|its) (?:[a-z]+'s )?(?:{_哪個}|old|usual|full) (?:price|cost)\\b[^?.$\\d]*[?.]|(?:what|how much) (?:did|was|were) [^?$\\d]*\\b(?:originally|before|at first|initially)\\b[^?$\\d]*\\?|(?:what|how much) (?:was|were) (?:the|its) price before [^?$\\d]*\\?)$")
_是現價 = re.compile(f'(?i)(?:{_錢}).*\\b(?:after|following|which is|that was|thanks to)\\b|\\b(?:after|following|with) .*(?:{_錢})|\\b(?:now|today|to|paid|pays|sale for)\\b[^.]*?(?:{_錢})')

def _照原價(前們: list, 問: str) -> str:
    描 = ' '.join(前們)
    錢們, 成們 = (re.findall(_錢, 描), re.findall(_成, 描))
    if re.search('(?i)\\b(?:two|three|four|five|six|each|both)\\b', 描):
        return ''
    if _不碰.search(re.sub('(?i)\\bif (?=she|he|they)', '', 描)) or re.search('\\d', re.sub(f'{_錢}|{_成}', '', 描)) or len(錢們) + len(成們) != 2 or (not 錢們):
        return ''
    if re.search(f'(?i)\\b(?:originally|initially|normally|usually|regularly)\\b|\\b(?:{_哪個}) (?:price|cost)[a-z ]* (?:is|was|of) ', 描):
        return ''
    if 成們:
        價, 變 = (錢們[0], 成們[0])
    else:
        變們 = [x for x in 錢們 if re.search(f'(?i){re.escape(x)}(?: price)? (?:off|discount|coupon|rebate|markdown|increase|raise|markup|reduction|cut|drop|decrease)\\b|\\bby {re.escape(x)}', 描)]
        if len(變們) != 1 or 錢們[0] == 錢們[1]:
            return ''
        變 = 變們[0]
        價 = next((x for x in 錢們 if x != 變))
    剩 = 描.replace(變, ' ◯ ', 1)
    if re.search(f'(?i)\\b(?:at|for|to|pays?|paid) (?:only )?{re.escape(變)} of\\b', 描) or not (向字 := _往(剩.replace(價, ' '))):
        return ''
    if not _是現價.search(描) or (re.search(f'(?i)\\b(?:was|were|cost|costing|priced at) {re.escape(價)}', 描) and (not re.search('(?i)\\b(?:after|following|now)\\b', 描))):
        return ''
    值 = re.sub('[- ]dollars?', ' dollars', 變) if re.fullmatch(_錢, 變) else _寫成(_值(變))
    return f"The price of a coat {('rises' if 向字 == '漲' else 'drops')} by {值}. The coat costs {re.sub('[- ]dollars?', ' dollars', 價)} now. What was the original price?"
_後來的成 = re.compile(f'(?i)(?P<成>{_成}) of (?:the|its) (?:increased|decreased|reduced|new|higher|lower|raised|marked-down|resulting|current) (?:price|value|cost|amount)\\b')
_問差原來 = re.compile(f'(?i)^(?:by )?how (?:many dollars|much)(?: (?P<前>[a-z]+))? is (?:the|its) (?:final|new|current|ending|resulting|latest) (?:price|value|cost)(?: (?P<後>[a-z]+)(?: than)?| than) (?:the|its) (?:{_哪個}|initial|starting|first)(?: (?:price|value|cost))?\\?$|^what is the (?P<差>difference) between (?:the|its) (?:{_哪個}|initial|starting) (?:price|value|cost)? ?and (?:the|its) (?:final|new|current|ending) (?:price|value|cost)\\?$')

def _跟原來差(前們: list, 問: str) -> str:
    if not (q := _問差原來.match(問)):
        return ''
    import 量的說法 as 量
    身 = [re.sub('^A pair of ', 'A ', re.sub('(?<=\\d),(?=\\d{3}\\b)| worth(?= \\$)', '', _後來的成.sub(lambda m: m['成'], x))) for x in 前們]
    if not (本 := 量._讀本來(身[0])) or 本[3] != 'dollars':
        return ''
    _, 名們, 值, 單, 段們 = 本
    名們 = [*名們, 'price', 'cost']
    for s in 身[1:]:
        if (們 := 量._各段(s, 單, 名們)) is None:
            return ''
        段們 = 段們 + 們
    字 = (q['前'] or q['後'] or '').lower()
    往 = {'below': 'lower', 'under': 'lower', 'less': 'lower', 'lower': 'lower', 'cheaper': 'lower', 'above': 'higher', 'over': 'higher', 'more': 'higher', 'higher': 'higher'}.get(字, '')
    if len(段們) < 2 or (not 往 and (not q['差'])):
        return ''
    出 = [f'The price was {值} dollars.'] + [f"{('Then the' if i else 'The')} price {('increased' if 向 == '升' else 'decreased')} by {多}." for i, (向, 多, _) in enumerate(段們)]
    return ' '.join([*出, 'What is the difference between the original price and the price now?' if q['差'] else f'How much {往} is the final price than the original price?'])
_有錢買 = re.compile(f'^(?P<誰>[A-Z][a-z]+|(?:A|The) [a-z]+) (?:has|had) (?P<錢>{_錢})(?: in (?:cash|savings|his wallet|her wallet))?(?:,? (?:and|then|and then)|\\. (?:(?P<再>He|She|They|[A-Z][a-z]+|The [a-z]+))) (?:buys|bought|purchases|purchased) (?P<買>an? .+)\\.$')
_問剩錢 = re.compile('(?i)^how (?:much(?: money)?|many dollars) (?:does|do|did|will|would) (?:he|she|they|[a-z]+|the [a-z]+) (?:still )?have(?: left| now| remaining| left over)?(?: (?:after|afterwards?)[a-z ]*)?\\?$|^how (?:much(?: money)?|many dollars) (?:is|are|was|were) left(?: over)?\\?$|^how (?:much money|many dollars) remains?\\?$')

def _折了再買(前們: list, 問: str) -> str:
    描 = ' '.join(前們)
    if not _問剩錢.match(問) or not (m := _有錢買.match(描)):
        return ''
    再 = m['再'] or ''
    if 再 and 再 not in ('He', 'She', 'They') and (再.lower() != re.sub('^A ', 'The ', m['誰']).lower()):
        return ''
    買 = re.sub('(?i)\\bon sale (?:for|at) (?=\\d+(?:%| percent) off)', 'at ', m['買'])
    if not (讀 := _讀一句(買[0].upper() + 買[1:] + '.')) or not 讀[0] or (not 讀[1]) or (len(re.findall(f'{_錢}|{_成}', 描)) != 3):
        return ''
    if not 讀[2].startswith('The price drops'):
        return ''
    元 = lambda x: re.sub('[^0-9.]', '', x)
    return f"A jacket costs {元(讀[1])} dollars. {讀[2]} Tom has {元(m['錢'])} dollars. Tom buys 1 jacket. How much money does Tom have left?"
_折完的 = re.compile(f'^(?:An?|The) (?P<物>{_名}) (?:costs?|sells for|is) (?P<價>{_錢}) after (?:an? )?(?P<成>{_成}) (?:discount|markdown|reduction|off)(?: (?:on|from|off|of) (?:its|the) (?:(?:{_哪個}) )?price)?\\.$')

def _問折完的(前們: list, 問: str) -> str:
    if len(前們) != 1 or not (m := _折完的.match(前們[0])):
        return ''
    if re.match('(?i)^how (?:much|many dollars) (?:was|were|is|are) (?:taken|knocked|cut) off(?: the (?:original |regular )?price)?\\?$', 問):
        return f"The {m['物']} costs {m['價']} after a {m['成']} discount. How much does the buyer save?"
    n = re.match(f'(?i)^(?:what|how much) (?:would|will|do|does) (?P<幾>\\d+|two|three|four|five|six|seven|eight|nine|ten) (?P<物>[a-z]+(?: [a-z]+)?) cost(?: in total)? (?:at|with|after) (?:the|this) (?:{_形容} )?(?:price|discount|markdown|reduction)\\?$', 問)
    if not n or 詞形.幹(n['物'].split()[-1].lower()) != 詞形.幹(m['物'].split()[-1].lower()):
        return ''
    return f"A hat costs {re.sub('[^0-9.]', '', m['價'])} dollars. How much do {n['幾']} hats cost?"

def 折了再買(題: str) -> str:
    *前們, 問 = 題文正規.切句(題) or ['']
    return 1 <= len(前們) <= 2 and (_折了再買(前們, 問) or _問折完的(前們, 問)) or 題

def 照題(題: str) -> str:
    *前們, 問 = 題文正規.切句(題)
    if (m := re.match('(?i)^(if (?:she|he|they) (?:paid|pays) [^,]+), (.+\\?)$', 問)):
        if (換 := (_照原價([*前們, m[1] + '.'], m[2]) if _問原價.match(m[2]) else '')):
            return 換
    if 前們 and len(前們) <= 4 and (換 := _跟原來差(前們, 問)):
        return 換
    問原 = bool(_問原價.match(問))
    if 前們 and len(前們) <= 2 and 問原 and (換 := _照原價(前們, 問)):
        return 換
    if not 前們 or not 問.endswith('?') or len(前們) > 3 or _不碰.search(問.replace(' on sale', '')):
        return 題
    if _講的不是這個(前們, 問):
        return 題
    買 = [x for x in 前們 if _買.match(x)]
    前們 = [x for x in 前們 if x not in 買]
    if len(買) > 1 or (買 and 題文正規.切句(題)[len(前們)] != 買[0]) or (not 1 <= len(前們) <= 2):
        return 題
    if len(前們) == 1:
        讀 = _讀一句(前們[0])
        if not 讀 or not 讀[0] or (not 讀[1]):
            return 題
        物, 價, 變 = 讀
    else:
        if re.search('\\bwas\\b', 前們[1]) and _只說價.match(前們[1]) and (not re.search(_錢, 前們[0])) and (not re.search('(?i)\\b(?:now|today)\\b', 前們[1])):
            前們 = [前們[1], 前們[0]]
        if (m := _只說價.match(前們[0])):
            物, 價 = (m['甲'] or m['乙'], m['價'])
        elif (m := _標價.match(前們[0])) and (not m['尾'].strip('.')):
            物, 價 = (m['物'], m['價'] + (' each' if m['各'] else ''))
        else:
            return 題
        讀 = _讀一句(前們[1])
        if not 讀 or 讀[1] or 物.split()[-1] in ('salary', 'wage') or re.search('(?i)\\b(?:one|total|purchase|order|entire|whole)\\b', 前們[1]):
            return 題
        變 = 讀[2]
    名 = _短名(物)
    多 = 名 != 物[0].lower() + 物[1:] or (價.endswith(' each') and 名.endswith('s'))
    幾個 = bool(買 or re.search(f'\\d|\\b(?:two|three|four|five|six|seven|eight|nine|ten)\\b', 問))
    if 幾個 and '%' not in 變 and ('/' not in 變) and (not re.search('(?i)\\beach\\b', ' '.join(前們))):
        return 題
    if 問原:
        return 題 if 幾個 or 買 else f"The {名} {('cost' if 多 else 'costs')} {re.sub('[- ]dollars?', ' dollars', 價).replace(' each', '')}. How much {('do' if 多 else 'does')} the {名} cost?"
    if not 幾個 and (m := _問變了.match(問)) and (向(m['字']) == ('漲' if ' rises ' in 變 else '跌')):
        問 = f"By how much did the price {('rise' if ' rises ' in 變 else 'drop')}?"
    elif not 幾個 and _問的是現在(問):
        問 = f"How much {('do' if 多 else 'does')} the {名} cost now?"
    return ' '.join([f"The {名} {('cost' if 多 else 'costs')} {re.sub('[- ]dollars?', ' dollars', 價)}.", 變, *買, 問])

def 裡面裝的錢(題: str) -> str:
    m = re.search('(?i)\\b((?:an?|each|the|one|every) [a-z]+) (?:with|containing) (?:\\$ ?\\d[\\d.]*|\\d[\\d.]* dollars?)(?: (?:in|inside)(?: (?:it|of it))?)? (?=(?:costs?|sells for|is sold for) (?:\\$ ?\\d|\\d[\\d.]* dollars?))', 題)
    import 題文正規
    問 = 題文正規.切句(題)[-1]
    return 題[:m.start()] + m[1] + ' ' + 題[m.end():] if m and m.end() < 題.rfind(問) and (not re.search('(?i)\\b(?:in|inside|really|contains?|hold|profit|more|less|left|gain|lose)\\b', 問)) else 題
寫成 = _寫成
值 = _值
往 = _往
讀一句 = _讀一句
成 = _成
哪個 = _哪個
命令 = _命令
問剩錢 = _問剩錢
錢 = _錢
講的不是這個 = _講的不是這個
問原價 = _問原價
問的是現在 = _問的是現在
