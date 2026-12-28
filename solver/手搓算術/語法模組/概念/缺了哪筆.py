# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_不歸 = (None, '不歸它', [])
_錢 = '(?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?[- ]dollars?)'
_數 = '\\d+(?:\\.\\d+)?'
_沒數 = '(?:some|a few|several|a certain amount of|part of)'

def _說(話: str) -> tuple:
    from 事實種類 import 題目沒說
    return (None, 題目沒說(話), [])

def _幾個數(文: str) -> int:
    return len(re.findall(_數, 文))

def 答(題: str) -> tuple:
    import 題文正規
    from 比例的說法 import _寫成數字
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 句們 or len(句們) > 4 or (not 句們[-1].endswith('?')) or any((x.endswith('?') for x in 句們[:-1])):
        return _不歸
    if re.search("(?i)\\b(?:if|unless|not|never|twice|half|double|triple|times|same|average of the)\\b|n't\\b", ' '.join(句們)):
        return _不歸
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    return next((x for 做 in (_找錢, _折超過, _價錢, _平均, _手上, _換算) if (x := 做(身, 問))), _不歸)

def 問別種量(題: str) -> str:
    import 題文正規
    from 事實種類 import 分不清
    句們 = 題文正規.切句(題)
    if len(句們) > 1 and 'by how many' in 句們[-1].lower() and (因 := _問別種量(' '.join(句們[:-1]), 句們[-1])):
        raise 分不清(因)
    return 題

def _找錢(文: str, 問: str):
    if not re.search('(?i)\\bhow (?:much|many)\\b.*\\bchange\\b|\\bwhat is (?:the|his|her) change\\b', 問) or _幾個數(問):
        return None
    買 = re.search('\\b(?:buys?|bought|purchase[sd]?|orders?|ordered|pa(?:ys|id) for) (.+?)(?=(?:,? and|,)? (?:pays?|paid|paying|hand(?:s|ed)?|gives?|gave)\\b|\\. |\\.$)', 文)
    if not 買 or len(re.findall('\\b(?:buys?|bought|purchase[sd]?|orders?|ordered|pa(?:ys|id) for)\\b', 文)) != 1 or re.search('(?i)\\b(?:discount|off|coupon|tax|tip|fee|total|altogether|costs?|cost|priced)\\b', 文):
        return None
    外 = 文[:買.start()] + ' ◯ ' + 文[買.end():]
    for 段 in re.split(',? and |, ', 買[1]):
        if re.fullmatch(f'an? {_錢} [a-z]+(?: [a-z]+)?', 段.strip()):
            continue
        if not (m := re.fullmatch(f'(?P<幾>{_數}|{_沒數}|an?|the) (?P<物>[a-z]+(?: [a-z]+)?)(?P<價> (?:for|at) {_錢}(?: each| apiece)?)?', 段.strip())):
            return None
        if not m['價']:
            if re.search(f"\\b{re.escape(re.sub('s$', '', m['物'].split()[-1]))}", 外):
                return None
            return _說(f"題目沒說 {m['物']} 多少錢")
        if re.fullmatch(_沒數, m['幾']):
            return _說(f"題目沒說買了幾個 {m['物']}")
    付 = re.search(f'\\b(?:pays?|paid|paying|hands?|handing|handed|gives?|gave)\\b[^.]*?({_錢})', 外)
    買的 = [m for 段 in re.split(',? and |, ', 買[1]) if (m := re.fullmatch(f'an? ({_錢}) [a-z]+(?: [a-z]+)?', 段.strip()))]
    if 付 and _幾個數(外) == 1 and (len(買的) == len(re.split(',? and |, ', 買[1]))):
        元 = lambda s: float(re.search(_數, s)[0])
        if (要 := sum((元(m[1]) for m in 買的))) > 元(付[1]):
            return _說(f'付的 {元(付[1]):g} 元不夠買 {要:g} 元的東西，沒有錢可以找')
    if not _幾個數(外) and (not re.search('\\b(?:pays?|paid|paying|hands?|handing|gives?|gave|with)\\b', 外)):
        return _說('題目沒說付了多少錢')
    return None

def _折超過(文: str, 問: str):
    們 = re.findall(f'({_數})(?:%| percent)', 文)
    if len(們) == 1 and float(們[0]) > 100 and (not _幾個數(問)):
        from 價錢說法 import _往
        if re.search('(?i)\\b(?:price|cost|costs|sells?|dollars?)\\b|\\$', 文) and _往(文.replace(們[0], ' ')) == '跌':
            return _說(f'價錢最多少掉 100%，題目說少了 {們[0]}%')
    return None
_變 = '(?:on sale|cheaper|discount(?:ed)?|sale|reduc\\w+|marked (?:down|up)|markup|markdown|increase[sd]?|decrease[sd]?|price (?:cut|drop|increase)|coupon|rebate|(?:rises?|rose|drops?|dropped|falls?|fell|goes up|went up|goes down|went down))'

def _價錢(文: str, 問: str):
    import 價錢說法
    錢們, 成們 = (re.findall(_錢, 文), re.findall(價錢說法._成, 文))
    if _幾個數(問) or _幾個數(re.sub(f'{_錢}|{價錢說法._成}', '', 文)) or (not re.search('(?i)\\b(?:price|cost|costs|pay|much is|sell for)\\b', 問)) or re.search('(?i)\\b(?:buys?|bought|tax|tip|each|per|than)\\b', 文 + 問):
        return None
    問原 = bool(價錢說法._問原價.match(問))
    問付 = bool(re.match('(?i)^how much (?:did|does|will|would) (?:he|she|they|[A-Z][a-z]+|the customer) pay\\?$', 問)) and bool(re.search('\\b(?:coupon|discount|voucher)\\b', 文))
    if not (問原 or 問付 or 價錢說法._問的是現在(問)) or not re.search(f'(?i)\\b{_變}\\b|\\boff\\b', 文):
        return None
    if len(錢們) == 1 and (not 成們) and (not re.search(f'(?i){re.escape(錢們[0])} (?:off|discount|coupon|rebate|increase|markup|markdown)|\\bby {re.escape(錢們[0])}|\\bto {re.escape(錢們[0])}|\\bon sale for\\b|\\bnow\\b', 文)):
        if 問原 and (not re.search('(?i)\\b(?:after|following|sale price|at a (?:discount|reduced price)) *\\b', 文)):
            return None
        if not 問原 and re.search('(?i)\\b(?:after|following)\\b', 文):
            return None
        漲 = re.search('(?i)\\b(?:increase\\w*|markup|marked up|rises?|rose|goes up|went up)\\b', 文)
        return _說('題目沒說漲了多少' if 漲 else '題目沒說便宜多少')
    if 成們 and (not 錢們) and (len(成們) == 1):
        return _說('題目沒說現在賣多少錢，原來多少算不出來' if 問原 else '題目沒說原來多少錢')
    return None

def _平均(文: str, 問: str):
    import 平均說法 as 平
    import 文法部件
    全 = f'{文} {問}'
    if not re.search(f'(?i)\\b{平._均}\\b', 全) or 平._不碰.search(re.sub('(?i)\\btotal\\b', '', 文 + ' ' + re.sub('(?i)\\b(?:at least|at most|more than|less than)\\b', '', 問))):
        return None
    串 = 平._串.search(文)
    群 = next((m for 樣 in 平._平均句 if (m := 樣.search(文))), None)
    問均 = re.search(f'(?i)\\b{平._均}\\b', 問)
    if re.search(f'(?i)\\b(?:target|goal|desired) (?:score|{平._均})\\b|\\b(?:raise|reach|improve|bring up) (?:his|her|their|the) (?:[a-z]+ )?{平._均}\\b', 問) and (not _幾個數(問)) and (not 群):
        return _說('題目沒說目標的平均是多少')
    if 群 and re.search(f'(?i)^how many (?:of the )?(?:\\d+ )?(?:[a-z]+ ){{0,2}}(?:people|[a-z]+s) .*\\b(?:at least|at most|above|below|over|under|more than|less than|exactly)\\b', 問):
        return _說('題目只說平均，沒說每一個是多少')
    if 群:
        個, 剩 = (平._整(群['個']), 文[:群.start()] + ' ◯ ' + 文[群.end():])
        if (m := 平._串.search(剩)) and (not 問均) and re.search('(?i)\\b(?:last|other|missing|remaining|final|[a-z]+th)\\b', 問):
            有 = len(re.findall(平._值, m[0]))
            外 = [x for x in re.findall(_數, 剩.replace(m[0], ''))]
            if 個 - 有 > 1 and all((int(float(x)) == 有 for x in 外)):
                return _說(f'一共 {個} 個，題目只說了 {有} 個是多少，還差 {個 - 有} 個')
        elif not m and 問均 and re.search('(?i)\\b(?:new|now)\\b', 問) and re.search(f'(?i)\\b(?:joins?|joined|added|another|one more|{平._序})\\b', 剩) and (not [x for x in re.findall(_數, 剩) if int(float(x)) != 1]):
            return _說('題目沒說新的那一個是多少')
        return None
    if 串 and (物 := re.search('(?i)\\baverage number of ([a-z]+)', 問)) and re.match(f'(?i)^(?:\\d+|[a-z]+) {物[1]} [a-z]+ {re.escape(串[0])}', 文) and (not re.search(f'(?i)\\b{物[1]}\\b', 文[串.start():])):
        return _說(f'題目只說這一群 {物[1]} 裝了多少，沒說別群有幾個 {物[1]}')
    if 串 and 問均 and (not _幾個數(文.replace(串[0], ''))) and (len(平._串.findall(文)) == 1) and (每 := re.search('(?i)\\b(?:per|each|every|a) ([a-z]+)\\b', 問)) and ('時間' in 文法部件.型別(每[1])) and (not _幾個數(問)):
        from 讀者寫行 import 字表 as 共用字表
        if not re.search(f'(?i)\\b{每[1]}s?\\b', 文) and (not {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', 文)} & {*共用字表()['哪天的字']}):
            return _說(f'題目沒說是幾個 {每[1]} 做的')
    return None

def _手上(文: str, 問: str):
    import 句子成分
    m = re.match(f"^(?P<誰>[A-Z][a-z]+)(?:'s [a-z ]+)? (?:has|had|holds|contains|is|was)\\b[^.]*?(?P<有>{_錢})[^.]*\\. ", 文 + ' ')
    if not m or not re.search('(?i)\\b(?:left|now|remain\\w*|balance|still)\\b', 問) or (not re.search('(?i)\\b(?:money|dollars|much|balance|budget)\\b', 問)) or _幾個數(問) or re.search('(?i)\\b(?:spen[dt]|need|more|than)\\b', 問):
        return None
    後 = 文[m.end():].strip()
    if not 後 and _幾個數(文) == 1 and (k := re.search('\\bbefore (?:the bank|[a-z]+|he|she|paying) (?:deducted|charged|took|paid|paying)?[^.\\d]*\\b(?P<費>fee|tax|fine|bill|charge)\\b', 文)):
        return _說(f"題目沒說 {k['費']} 是多少")
    人們 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 後) if 句子成分.是人名(w) and w != m['誰']]
    if not 後 or 後.count('.') != 1:
        return None
    if 人們 and _幾個數(文) == 2 and re.match(f'^(?:His|Her) [a-z]+ {人們[0]} (?:spends?|spent|pays?|paid) {_錢}\\.?$', 後) and (m['誰'] in 問):
        return _說(f"題目沒說 {人們[0]} 花的是不是 {m['誰']} 的錢")
    if 人們 and re.match(f'^{人們[0]} (?:buys|bought|purchases|purchased) an? [^.]*{_錢}[^.]*\\.?$', 後) and (m['誰'] in 問) and (人們[0] not in 問) and (m['誰'] not in 後):
        return _說(f"題目沒說 {人們[0]} 花的是不是 {m['誰']} 的錢")
    if 人們 or _幾個數(文) != 1:
        return None
    if (k := re.match('^(?:He|She|They|[A-Z][a-z]+) (?:buys?|bought) (?:an?|the|some) (?P<物>[a-z]+(?: [a-z]+)?)(?: (?:for|with) (?:it|him|her)[a-z]*)?\\.$', 後)):
        return _說(f"題目沒說 {k['物']} 多少錢")
    if (k := re.match(f'^(?:He|She|They|The bank|[A-Z][a-z]+) (?P<動>[a-z]+) (?:{_沒數}(?: of)?(?: (?:it|the|his|her))? ?(?:money|cash|dollars)?|an? (?:[a-z]+ )?(?P<費>fee|tax|fine|bill|charge|tip))\\b[^.\\d]*\\.$', 後)):
        import 文法部件
        import 詞形
        型 = 文法部件.動型(詞形.動詞原形(k['動']) or k['動'])[0]
        if k['費']:
            return _說(f"題目沒說 {k['費']} 是多少")
        return _說('題目沒說用掉多少' if 型 in ('用掉', '交出去', '用錢換進來') or k['動'].startswith('withdr') else '題目沒說那筆錢是多少')
    return None

def _問別種量(文: str, 問: str):
    import 換算說法 as 換
    from 概念 import 升降
    m = re.match('(?i)^by how many (?P<單>[a-z]+) (?:did|does|has|had|will|is|was) (?:it|the [a-z ]+?|its [a-z ]+?) (?P<動>[a-z]+)(?: (?:up|down))?\\b[^?]*\\?$', 問)
    單們 = {x.lower() for x in re.findall('\\b\\d+(?:\\.\\d+)? ([a-z]+)\\b', 文)}
    if not m or len(單們) != 1 or _幾個數(文) < 2 or (not 換._種(m['單'])):
        return ''
    有, 要 = (單們.pop(), m['單'].lower())
    種 = '溫度' if 有 in ('degrees', 'degree') else 換._種(有)
    if not 種 or 種 == 換._種(要) or (not (升降._往哪(m['動'].lower(), '') or m['動'].lower() == 'change')):
        return ''
    return f'題目說的是 {有}，問的是 {要}，不是同一種量'

def _換算(文: str, 問: str):
    import 換算說法 as 換
    全 = f'{文} {問}'.strip()
    量 = [x for x in 換._量.finditer(全) if x['元'] or 換._種(x['單'])]
    if len(量) == 1 and _幾個數(全) == 1 and (m := re.match('(?i)^how many (?P<單>[a-z]+) (?P<怎>long|tall|high|wide|deep|heavy)\\b', 問)) and 換._種(m['單']) and (換._種(量[0]['單'] or 'dollar') != 換._種(m['單'])) and re.search('(?i)\\b(?:weighs?|is|holds?|costs?|lasts?)\\b', 文):
        return _說(f"題目沒說{dict(long='多長', tall='多高', high='多高', wide='多寬', deep='多深', heavy='多重')[m['怎'].lower()]}")
    if len(量) != 1 or _幾個數(全) != (2 if 量[0]['單二'] else 1) or re.search('(?i)\\b(?:each|every|per|more|than|total|minutes?|hours?)\\b', 全):
        return None
    if (m := re.match('(?i)^how many (?P<物>[a-z]+s) can (?:be filled|be made|be cut|it fill|he fill|she fill|(?:it|he|she) (?:cut|make))\\b', 問)):
        單 = 換._種(m['物'])
        if m['物'] != 'cups' and 單:
            return None
        return _說(f"題目沒說一個 {re.sub('s$', '', m['物'])} 多大")
    if re.search(f'(?i)\\b(?:left|remain\\w*)\\b', 問) and re.search(f'\\. (?:He|She|They|(?:A|The) [a-z]+|[A-Z][a-z]+) [a-z]+ (?:off |out |away )?(?:{_沒數}(?: of)?(?: (?:it|the))?|a (?:piece|bit|part|little))\\b[^.\\d]*\\.$', 文):
        return _說('題目沒說拿掉多少')
    return None
