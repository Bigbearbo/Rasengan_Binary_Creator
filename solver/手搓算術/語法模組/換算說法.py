# -*- coding: utf-8 -*-
import re
import 單位換算
import 拔問
import 數詞
import 題文正規
_字數 = {k: v for k, v in 數詞.整數詞(百=False, 打=False).items()}
_N = '(?:\\d+(?:\\.\\d+)?|' + '|'.join(sorted(_字數, key=len, reverse=True)) + ')'
_U = '[a-z]+'
_量 = re.compile(f'(?i)(?<![\\w.$-])(?P<數>{_N})[- ](?P<單>{_U})(?:(?:,? and |, | )(?P<數二>{_N})[- ](?P<單二>{_U}))?\\b|\\$(?P<元>\\d+(?:\\.\\d+)?)')
_只問 = re.compile(f'(?i)^how many (?P<小>{_U}) (?:are|is|equal|make(?: up)?|do|does)(?: there)? ?(?:in|equal to|equal)? ?(?P<量>(?:{_N}[- ]{_U}(?: and {_N}[- ]{_U})?|\\$\\d+(?:\\.\\d+)?))(?: (?:make|equal|have|contain))?\\?$')
_一份問 = re.compile(f'(?i)^how many (?P<份>{_N}[- ]{_U}) (?:[a-z]+ )?(?P<物>[a-z]+s) (?P<中>[a-z ]*?)(?P<量>{_N}[- ]{_U}|\\$\\d+(?:\\.\\d+)?)(?: of (?P<料>[a-z ]+))?\\?$')
_一份句 = re.compile(f'(?i)^(?:an?|the) (?P<量>{_N}-{_U}) (?:[a-z]+ ){{1,2}}(?:fills?|is (?:poured|divided|split|used) (?:into|to fill)|can fill|makes) (?P<份>{_N}-{_U}) (?:[a-z]+ )?(?P<物>[a-z]+s)\\.$')
_掉 = re.compile('(?i)\\b(?:off|out|away|down)\\b')
_不碰 = re.compile("(?i)\\b(?:at least|at most|close to|about|around|nearly|almost|roughly|up to|over|approximately|each|every|per|more|than|adds?|gains?|another|twice|half|percent|average|total|if|not|never|then|again)\\b|%|n't\\b")
_句 = {'長': ('A rope is {量} long.', 'How many {小} long is the rope?'), '重量': ('A bag weighs {量}.', 'How many {小} does the bag weigh?'), '時間': ('A movie is {量} long.', 'How many {小} long is the movie?'), '容': ('A jug holds {量} of water.', 'How many {小} of water does the jug hold?'), '錢': ('Tom has {量}.', 'How many {小} does he have?')}
_剩 = {'長': ('Tom has {量} of rope.', 'Tom uses {去} of rope.', 'How many {小} of rope does Tom have left?'), '重量': ('Tom has {量} of rice.', 'Tom eats {去} of rice.', 'How many {小} of rice does Tom have left?'), '容': ('Tom has {量} of water.', 'Tom drinks {去} of water.', 'How many {小} of water does Tom have left?'), '時間': ('Tom has {量} of rice.', 'Tom eats {去} of rice.', 'How many {小} of rice does Tom have left?')}

def _拿掉的(字: str) -> bool:
    import 文法部件
    import 詞形
    return bool(_掉.search(字)) or any((文法部件.動型(詞形.動詞原形(w) or w)[0] in ('用掉', '交出去') for w in re.findall('[a-z]+', 字.lower()) if 詞形.查動詞(w)))

def _種(單: str) -> str:
    u = 單位換算.單位(單.lower())
    return next((k for k, 名 in {'長': '長度', '重量': '重量', '時間': '時間', '容': '容量', '錢': '貨幣'}.items() if 名 in u.dim), '') if u else ''

def _值(字: str) -> str:
    return 字 if 字[0].isdigit() else str(_字數[字.lower()])

def _複(單: str) -> str:
    單 = 單.lower()
    return {'foot': 'feet', 'inch': 'inches'}.get(單) or (單 if 單.endswith('s') or 單 == 'feet' else 單 + 's')

def _寫量(字: str, 成: str='') -> tuple:
    from fractions import Fraction as F
    m = _量.fullmatch(字.strip())
    if not m:
        return ('', '')
    if m['元']:
        return (f"{m['元']} dollars", '錢')
    種 = _種(m['單'])
    數, 單 = (F(_值(m['數'])), m['單'])
    if m['單二']:
        if not 種 or _種(m['單二']) != 種 or (not (倍 := 單位換算.倍(m['單'], m['單二']))):
            return ('', '')
        數, 單 = (數 * F(倍) + F(_值(m['數二'])), m['單二'])
    if 成 and (倍 := 單位換算.倍(單, 成)):
        數, 單 = (數 * F(倍), 成)
    return (f'{float(數):g} {_複(單)}' if 種 else '', 種)
_圖 = '(?:map|blueprint|floor plan|plan|drawing|scale drawing|scale model|model|diagram|sketch|chart)'
_尺句 = [re.compile(x) for x in (f'(?i)^(?:on|in) (?:an?|the|this) (?:[a-z]+ )?{_圖}, (?P<甲>{_N}[- ]{_U}) (?:represents?|stands? for|equals?|means|shows|is|corresponds? to|is equal to) (?P<乙>{_N}[- ]{_U})(?: in real life| in reality| on the ground)?\\.$', f'(?i)^(?:the )?(?:scale (?:of|on|for) (?:an?|the|this) (?:[a-z]+ )?{_圖}|{_圖} scale|scale) (?:is|shows that|says that|reads) (?P<甲>{_N}[- ]{_U}) (?:to|=|represents?|equals?|is|for|for every) (?P<乙>{_N}[- ]{_U})\\.$', f'(?i)^(?:an?|the|this) (?:[a-z]+ )?{_圖} (?:scale shows that|has a scale of|uses a scale of|is drawn to a scale of|is drawn so that|uses|shows) (?P<甲>{_N}[- ]{_U}) (?:to represent|to|=|represents?|equals?|is|for|for every) (?P<乙>{_N}[- ]{_U})\\.$', f'(?i)^(?P<甲>{_N}[- ]{_U}) (?:on|in) (?:an?|the|this) (?:[a-z]+ )?{_圖} (?:represents?|stands? for|equals?|means|is|corresponds? to) (?P<乙>{_N}[- ]{_U})(?: in real life| in reality| on the ground)?\\.$')]
_倒尺句 = [re.compile(x) for x in (f'(?i)^(?:an?|the|this) (?:[a-z]+ )?{_圖} (?:has|uses|is drawn (?:to|at)|shows) (?:a scale of )?(?P<乙>{_N}[- ]{_U}) (?:for every|for each|per|to every|to) (?P<甲>(?:{_N}[- ])?{_U})\\.$', f'(?i)^(?:each|every) (?P<甲>{_U}) (?:on|in) (?:an?|the|this) (?:[a-z]+ )?{_圖} (?:represents?|stands? for|equals?|means|is|shows) (?P<乙>{_N}[- ]{_U})(?: in real life| in reality| on the ground)?\\.$', f'(?i)^(?:on|in) (?:an?|the|this) (?:[a-z]+ )?{_圖}, (?:each|every) (?P<甲>{_U}) (?:represents?|stands? for|equals?|means|is|shows) (?P<乙>{_N}[- ]{_U})\\.$')]
_後面說尺 = re.compile(f'(?i)^(?P<前>.+ (?:on|in) an? (?:[a-z]+ )?{_圖}) (?:where|on which|in which|whose scale is) (?P<尺>{_N}[- ]{_U} (?:represents?|stands? for|equals?|means|is|to) {_N}[- ]{_U})\\.$')
_問幾格 = re.compile(f'(?i)^how many (?P<單>{_U}) (?:(?:on|in) the {_圖} )?(?:represents?|stands? for|shows?|would represent|equals?|correspond to) (?P<量>{_N}[- ]{_U})(?: (?:on|in) the {_圖})?\\?$')
_哪裡都行 = [re.compile(x) for x in (f'(?i)\\b(?P<甲>{_N}[- ]{_U})(?: (?:on|in) (?:an?|the|this) (?:[a-z]+ )?{_圖})? (?:represent(?:s|ed)?|st(?:ands?|ood) for|correspond(?:s|ed)? to) (?P<乙>{_N}[- ]{_U})\\b', f'(?i)\\b(?P<乙>{_N}[- ]{_U}) (?:is|are|was|were) represented by (?P<甲>{_N}[- ]{_U})\\b', f'(?i)\\brepresented by (?P<甲>{_N}[- ]{_U})(?: (?:on|in) (?:an?|the|this) (?:[a-z]+ )?{_圖})? (?:is|are|was|were) (?P<乙>{_N}[- ]{_U})\\b')]

def _有長(句: str) -> bool:
    return any((x['單'] and _種(x['單']) == '長' for x in _量.finditer(句)))

def _排成一樣(句們: list) -> list:
    *前們, 問 = 句們
    文 = ' '.join(前們)
    if not re.search(f'(?i)\\b{_圖}\\b', 文):
        return 句們
    中 = [m for x in _哪裡都行 for m in x.finditer(文)]
    if len(中) != 1:
        return 句們
    餘 = re.sub('(?i)\\bin (?:19|20)\\d\\d\\b', '', 文[:中[0].start()] + ' ◯ ' + 文[中[0].end():])
    餘 = [x for x in 題文正規.切句(re.sub(', there\\b', '. There', 餘)) if re.search('\\d', x) or _有長(x)]
    return [f"On a map, {中[0]['甲']} represents {中[0]['乙']}.", *(re.sub('\\s*◯\\s*', ' ', x).strip() for x in 餘), 問]
_問多遠 = re.compile(f'(?i)^(?:how (?:many (?P<單>{_U}) (?:apart|long|wide|tall|high|far|away|is|are)|far|long|wide|tall|high)\\b|what (?:is|was|would be) (?:the|its|their) (?:[a-z]+ )*?(?:distance|length|width|height)\\b|what (?:distance|length)\\b|how many (?P<單二>{_U}) separate[sd]?\\b|in [a-z]+, what (?:is|was) the (?:[a-z]+ )*?(?:distance|length)\\b|between them, what (?:is|was) the (?:[a-z]+ )*?distance\\b)')

def 比例尺(題: str) -> str:
    try:
        return _比例尺(題) or 題
    except (KeyError, ValueError, IndexError, TypeError):
        return 題

def _比例尺(題: str) -> str:
    題 = re.sub(f'(?i)\\b({_N}) and a half (?=[a-z]+s\\b)', lambda m: f'{float(_值(m[1])) + 0.5:g} ', 題)
    句們 = 題文正規.切句(題)
    if 句們 and (m := re.match(f"(?i)^{拔問._或('命令')} (.+)\\.$", 句們[-1])):
        句們[-1] = f'What is {m[1]}?'
    if 句們 and (m := _後面說尺.match(句們[0])):
        句們[:1] = [f"On a map, {m['尺'].replace(' to ', ' represents ')}.", m['前'] + '.']
    if not 2 <= len(句們) <= 4 or not 句們[-1].endswith('?') or re.search("(?i)\\b(?:square|cubic|area|perimeter|volume|each|total|altogether|combined|then|another|more|less|than|if|not|hours?|minutes?|cost|round trip)\\b|\\$|%|n't\\b", re.sub('(?i)\\b(?:for every|for each|each|per) (?=[a-z]+(?:\\.| (?:on|in) (?:an?|the)\\b))|\\b(?:each|every) (?=[a-z]+ (?:represents?|stands?|equals?|means|is|shows)\\b)', '', ' '.join(句們))):
        return ''
    m = next((m for x in (*_尺句, *_倒尺句) if (m := x.match(句們[0]))), None)
    if not m or len(句們) > 3 or any((not re.search('\\d', x) and (not _有長(x)) for x in 句們[1:-1])):
        句們 = _排成一樣(句們)
        m = next((m for x in _尺句 if (m := x.match(句們[0]))), None)
    問 = 句們[-1]
    if m and m.re in _倒尺句:
        m = {'甲': m['甲'] if _量.fullmatch(m['甲'].replace('-', ' ')) else f"1 {m['甲']}", '乙': m['乙']}
    if m and len(句們) in (2, 3) and (單問 := re.fullmatch(f'(?i)How many ({_U}) does (?:one|1) ({_U}) represent\\?', 問)):
        左, 右 = (_量.fullmatch(m[k].replace('-', ' ')) for k in ('甲', '乙'))
        if 左 and 右 and (not 左['單二']) and (not 右['單二']) and all((_種(w) == '長' for w in (左['單'], 右['單'], *單問.groups()))):

            def 名稱(w):
                return 單位換算.單位(w.lower()).english[1]
            if 名稱(左['單']) == 名稱(單問[2]) and 名稱(右['單']) == 名稱(單問[1]):
                問 = f'How many {單問[1]} long is the real road?'
                句們 = [句們[0], f'A road is 1 {單問[2]} long on the map.', 問]
    if m and (幾 := _問幾格.match(問)):
        句們, 問 = ([句們[0], f"A road is {幾['量']} long.", f"How many {幾['單']} long is the road on the map?"], f"How many {幾['單']} long is the road on the map?")
    if not m or not (q := _問多遠.match(問)):
        return ''
    剩 = ' '.join(句們[1:])
    量們 = [x for x in _量.finditer(剩) if not x['元'] and _種(x['單'])]
    量 = 量們[0] if len(量們) == 1 else None
    if not 量 or 量['單二'] or _種(量['單']) != '長' or (len(re.findall('\\d+(?:\\.\\d+)?', 剩)) > (1 if 量['數'][0].isdigit() else 0)):
        return ''
    甲, 乙 = (_量.fullmatch(m[k].replace('-', ' ')) for k in ('甲', '乙'))
    if _種(甲['單']) != '長' or _種(乙['單']) != '長':
        return ''
    名 = lambda x: 單位換算.單位(x.lower()).english[1]
    if float(單位換算.倍(甲['單'], 乙['單'])) * float(_值(甲['數'])) > float(_值(乙['數'])):
        甲, 乙 = (乙, 甲)
    圖單, 實單, 量單 = (名(甲['單']), 名(乙['單']), 名(量['單']))
    if 圖單 == 實單 or 量單 not in (圖單, 實單):
        return ''
    問單 = next((名(w) for w in ([q['單'] or q['單二']] if q['單'] or q['單二'] else re.findall('(?i)\\bin ([a-z]+)', 問)) if _種(w) == '長'), '')
    if (q['單'] or q['單二']) and (not 問單):
        return ''
    圖上的 = 量單 == 圖單
    if re.search(f'(?i)\\b(?:on|in) the (?:[a-z]+ )?{_圖}\\b', 問.replace(量[0], '')) and 圖上的 and (len(句們) == 3) or (re.search('(?i)\\b(?:actual|real|really|reality)\\b', 問) and (not 圖上的)):
        return ''
    if 問單 and (not 圖上的) and (問單 == 實單) or (問單 == 圖單 and 圖上的):
        return ''
    寫 = lambda x: f"{_值(x['數'])} {單位換算.單位(x['單'].lower()).english[0 if _值(x['數']) == '1' else 1]}"
    尺 = f"On a map, {寫(甲)} {('represents' if _值(甲['數']) == '1' else 'represent')} {寫(乙)}."
    if 圖上的:
        return f'{尺} A road is {寫(量)} long on the map. How many {問單 or 實單} long is the road?'
    return f'{尺} A road is {寫(量)} long. How many {問單 or 圖單} long is the road on the map?'

def 照題(題: str) -> str:
    try:
        return _照題(題) or 題
    except (KeyError, ValueError, IndexError, TypeError):
        return 題

def _照題(題: str) -> str:
    句們 = 題文正規.切句(題)
    if not 句們 or not 句們[-1].endswith('?') or len(句們) > 3:
        return ''
    if len(句們) == 1:
        if (m := _只問.match(句們[0])):
            量, 種 = _寫量(m['量'])
            if not 量 or _種(m['小']) != 種:
                return ''
            甲, 乙 = _句[種]
            return f"{甲.format(量=量)} {乙.format(小=m['小'].lower())}"
        if (m := _一份問.match(句們[0])) and (not re.search('\\d', m['中'])) and (not _不碰.search(m['中'])):
            return _分(m['量'], m['份'], m['物'])
        return ''
    if len(句們) == 2 and (m := _一份句.match(句們[0])) and re.match(f"(?i)how many {m['物']} can (?:it|be)\\b[a-z ]*\\?$", 句們[1]):
        return _分(m['量'], m['份'], m['物'])
    return _拿掉(句們)

def _分(量: str, 份: str, 物: str) -> str:
    (寫, 種), (小, 種二) = (_寫量(量), _寫量(份))
    if not 種 or 種 != 種二:
        return ''
    if 種 == '錢':
        return f'Tom has {寫}. Each coin is worth {小}. How many coins does he have?'
    大 = _寫量(量, 小.split()[-1])[0]
    return f'Tom has {大} of water. Each cup holds {小}. How many cups can he fill?' if 種 == '容' else f'Tom has {大} of rice. Each packet holds {小}. How many packets can he fill?'

def _拿掉(句們: list) -> str:
    *前們, 問 = 句們
    if (m := re.match('(?i)^(after .+?), (how many .+\\?)$', 問)):
        前們, 問 = ([*前們, m[1] + '.'], m[2])
    描 = ' '.join(前們)
    m = re.match(f'(?i)^how many (?P<小>{_U}) (?:(?:are|is) (?:left|remaining|there now)|remain|early did (?:he|she) finish|does it have left|of [a-z]+ (?:are left|remain))\\?$', 問)
    們 = list(_量.finditer(描))
    們 = [x for x in 們 if x['元'] or _種(x['單'])]
    if not m or len(們) != 2 or _不碰.search(描) or (len(re.findall(f'(?i)\\b{_N}\\b', 描)) != sum((2 if x['單二'] else 1 for x in 們))):
        return ''
    中 = 描[們[0].end():們[1].start()] + '｜' + re.split('[.,]', 描[們[1].end():])[0]
    (大, 種), (去, 種二) = (_寫量(們[0][0], m['小']), _寫量(們[1][0], m['小']))
    if not 種 or 種 != 種二 or _種(m['小']) != 種 or (not (_拿掉的(中) or 'early' in 問)) or (種 not in _剩):
        return ''
    if 種 == '時間' and 'early' not in 問:
        return ''
    if float(大.split()[0]) < float(去.split()[0]):
        return ''
    if 種 == '時間':
        大, 去, 小 = (re.sub(' [a-z]+$', ' grams', x) for x in (大, 去, 'x x'))
        return f'Tom has {大} of rice. Tom eats {去} of rice. How many grams of rice does Tom have left?'
    甲, 乙, 丙 = _剩[種]
    return f"{甲.format(量=大)} {乙.format(去=去)} {丙.format(小=m['小'].lower())}"

def _比例尺說得出(題: str, 句: str) -> str:
    import 題文正規
    *_, 問 = 題文正規.切句(題) or ['']
    return '要換的長度寫在問句裡，這條路用不到' if re.search('\\d', 問) and len(re.findall('\\d+(?:\\.\\d+)?', 句)) == 1 and (not re.search('(?i)\\b(?:scale|represents?|equals?|stands? for|shows?)\\b', 句)) else ''
比例尺.說得出 = _比例尺說得出
