# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
from 基本.查 import 動作是
from . import 價錢, 升降
_錢 = '\\$ ?\\d[\\d.]*|\\d[\\d.]* (?:dollars?|cents?)'
_冠 = '(?:an?|the|his|her|their|its|my|our|some)'
_名 = '(?:[a-z-]+ ){0,2}?[a-z-]+'
_接 = '(?:,? (?:though|although|even though|but|yet|when|after)|,? (?:which|that))'
_幾成 = '(?:\\d[\\d.]*(?:%| percent)|\\d+/\\d+|half|(?:an?|one|two|three) (?:half|thirds?|quarters?|fourths?|fifths?|tenths?))'
_一進一出 = re.compile(f'^(?P<物>(?:An?|The|Some|His|Her|Their) {_名}|[A-Z][a-z-]+)(?: (?:that|which) (?:was|were|had been)| (?:was|were))?,? (?P<買>[a-z-]+)(?P<起> up)? (?:for|at) (?P<進>{_錢}),? (?:and |but |then )*(?:(?:was|were|got|is|are) )?(?:(?:later|then|soon) )?(?P<賣>[a-z-]+)(?: again| off)? (?:for|at) (?P<出>{_錢}|\\d[\\d.]*)\\.$')
_它花了 = re.compile(f'^(?P<誰>[A-Z][a-z]+|The [a-z]+) (?P<動>[a-z]+) (?P<冠>{_冠}) (?P<物>{_名}?)(?P<放> go)? for (?P<出>{_錢}){_接} (?:(?:it|they) )?(?:had )?(?:originally |first )?cost (?:(?:him|her|them|it) )?(?P<進>{_錢}|\\d[\\d.]*)\\.$')
_付折後 = re.compile(f'^(?:[A-Z][a-z]+|He|She|They|The [a-z]+) [a-z]+(?: [a-z]+)? (?P<錢>{_錢}) (?:for|on) (?:{_冠} )?(?P<物>{_名}),? (?:(?:that|which) (?:was|were|is|are) )?(?:(?P<標>[a-z]+) )?(?:(?P<小>down|up|by|down by|up by|at|with) )?(?P<成>{_幾成})(?P<少> off)?\\.$')
_折在前 = re.compile(f'^(?:With|At|After) (?P<成>{_幾成}) (?P<少>off|price|discount),? (?P<冠>an?|the|his|her|their) (?P<物>{_名}) (?:is|are|was|were|costs?|[a-z]+(?: up)? (?:for|to|at)) (?:only |just )?(?P<錢>{_錢})\\.$')
_折在後 = re.compile(f'^(?P<冠>An?|The|His|Her|Their) (?P<物>{_名}) (?:is|are|was|were|costs?|[a-z]+(?: up)? (?:for|to|at)) (?:only |just )?(?P<錢>{_錢}),? (?:with|at|after) (?P<成>{_幾成}) (?P<少>off|price)\\.$')
_標價變 = re.compile(f'^(?P<冠>An?|The) (?P<錢>\\d[\\d.]*)[- ](?P<元>dollar|cent) (?P<物>{_名}) (?P<動>[a-z]+)(?: in price)?(?: (?P<向>up|down))?(?: by)? (?P<多>{_幾成}|{_錢})\\.$')
_一個多少 = re.compile(f'^(?P<前>.*?\\b\\d+ (?P<物>[a-z]+)(?: of [a-z -]+?)?,? (?:for|at) (?:{_錢})) (?:an?|per|the) (?P<單>[a-z]+)\\.$')
_沒說誰 = re.compile(f'^(?P<物>(?:An?|The) {_名}) (?:is|was|were|are|has been|had been) (?:(?:later|then|first) )?(?P<動>[a-z]+) (?:for|at) (?P<錢>{_錢})\\.$')
_拿的, _換錢的 = ({'get.v.01', 'take.v.04', 'seize.v.01'}, {'sell.v.01', 'sell.v.02', 'deal.v.06', 'exchange.v.01', 'trade.v.01', 'offload.v.01'})
_花了誰 = re.compile(f'^(?!Each |Every |One )(?P<物>[A-Z0-9][a-z0-9]*(?: [a-z-]+){{0,4}}?) costs? (?P<誰>him|her|them|me|us|you|[A-Z][a-z]+|the [a-z]+) (?P<錢>{_錢}|\\$[\\d.]*\\d)\\.$')
_幾 = '(?:\\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_買那些 = re.compile(f'^(?P<誰>[A-Z][a-z]+|The [a-z]+) (?P<動>[a-z]+) (?P<物>(?:the|his|her|their) (?:[a-z]+ )?[a-z]+s) for (?P<錢>{_錢}|\\$[\\d.]*\\d)\\.$')
_價是 = re.compile(f'^The (?:total |combined )?(?:price|cost) (?:of|for) (?P<物>{_幾} [^,]*?) (?:is|was|were|came to) (?P<錢>{_錢}|\\$[\\d.]*\\d)\\.$')
_特價中 = re.compile('^(?:An?|The|One) (?:[a-z]+ ){1,3}?(?:had|has|was having|is having|held) an? (?:[a-z-]+ )*?(?:sale|deal|promotion|special) (?:where|in which) (?P<句>.+)$')
_買得到 = re.compile(f'^(?:[A-Z][a-z]+|you|people|customers|The [a-z]+) (?:can|could) (?:buy|purchase|get) (?P<物>{_幾} [a-z -]+?) for (?P<錢>{_錢}|\\$[\\d.]*\\d)\\.$')
_剩的花掉 = re.compile(f'^(?:(?:Then|Finally|Later|After that),? )?(?P<誰>[A-Z][a-z]+|he|she|they|the [a-z]+) (?:then |also )?(?P<動>spends?|spent|uses?|used|pays?|paid) (?:the|his|her|their) (?:other|remaining|last|final|leftover) (?P<錢>{_錢}|\\$[\\d.]*\\d)(?P<後>(?: (?:on|for|to) [^,]+)?)\\.$')
_用券買 = re.compile('^(?P<前>(?P<誰>[A-Z][a-z]+|The [a-z]+) [a-z]+ [^,]*?\\b\\d+ [^,]+?),? (?:with|using) (?P<券>an? (?:\\$\\d[\\d.]*|\\d[\\d.]*-dollar)(?: off)? (?:coupon|voucher|discount))\\.$')
_變後的 = '(?:increased|new|resulting|raised|higher|lower|reduced|discounted|marked|current|marked-up|new higher|new lower)'
_再變 = re.compile(f'^(?P<前>(?:Then )?(?:[Ii]t|[Tt]he [a-z ]+?|[Ii]ts [a-z ]+?) (?:then |later )?(?:is |was )?(?P<動>[a-z]+)(?: (?P<向>up|down))?(?: again)? by (?P<成>{_幾成})) of (?:the|its|that|this) {_變後的} (?:price|cost|value|size|amount|total|number|level)\\.$')
_標價多少的 = re.compile(f'^(?:The|An?|His|Her) [a-z]+ (?P<動>[a-z]+) (?:(?P<冠>an?|the) (?P<物>{_名}) (?:costing|priced at|worth|that costs?) (?P<錢>{_錢}|\\$[\\d.]*\\d)|an? (?P<錢二>{_錢}|\\$[\\d.]*\\d|\\d[\\d.]*-dollar) (?P<物二>[a-z]+))(?: (?P<向>up|down))? by (?P<成>{_幾成})\\.$')
_把它標高 = re.compile(f'^(?:The|An?|His|Her) [a-z]+ (?P<動>marks?|marked) (?P<物>it|them|the {_名}|the price) (?P<向>up|down)(?: by)? (?P<成>{_幾成}|{_錢}|\\$[\\d.]*\\d)\\.$')
_比成本 = re.compile(f'^(?:Its|The) (?P<價>(?:selling|marked|sale|retail|list|new) price) (?:is|was) (?:set (?:at )?)?(?P<成>{_幾成}|{_錢}|\\$[\\d.]*\\d) (?:(?P<向>above|below|over|under) (?:the |its )?(?:cost|cost price|purchase price)|(?P<比>higher|lower|more|less)(?: than (?:the|its) (?:cost|cost price|purchase price))?)\\.$')
_加在成本 = re.compile(f'^(?:The|An?|His|Her) [a-z]+ (?P<加>adds?|added|takes?|took) (?P<成>{_幾成}) (?:to|off|from) (?:the|an?) (?P<錢>{_錢}|\\$[\\d.]*\\d|\\d[\\d.]*-dollar) (?:cost|price) of (?P<冠>an?|the) (?P<物>{_名})\\.$')
_賺賠賣 = re.compile(f'^(?:(?:The|An?|His|Her) [a-z]+|[A-Z][a-z]+|He|She|They) (?P<動>[a-z]+) (?P<物>it|them|the {_名}|each|each one) (?:at|for|with) an? (?P<賺>profit|gain|loss) of (?P<錢>{_錢}|\\$[\\d.]*\\d)(?P<每> each| per [a-z]+)?\\.$')
_成本少 = re.compile(f'^(?P<冠>An?|The) (?P<物>{_名}) (?:costing|that costs?|that cost) (?P<錢>{_錢}|\\$[\\d.]*\\d) (?:is|was) (?P<動>[a-z]+) for (?P<差>{_錢}|\\$[\\d.]*\\d) (?P<比>less|more) than (?:the |its )?cost(?: price)?\\.$')
_付錢買一個 = re.compile(f'^(?P<誰>[A-Z][a-z]+|He|She|They|(?:The|An?) [a-z]+) (?P<動>pays?|paid) (?P<錢>{_錢}|\\$[\\d.]*\\d) for (?P<冠>an?) (?P<物>{_名})\\.$')
_帳單分 = re.compile(f'^(?:An?|The|Their) (?:[a-z]+ )?(?:bill|check|cost|total|fee|prize|profit|reward|expense|payment) of (?P<錢>{_錢}|\\$[\\d.]*\\d) (?:is|was) (?:split|shared|divided) (?:up )?(?P<均>equally|evenly) (?:among|between|by) (?P<人>\\d+ [a-z]+)\\.$')
_連自己 = re.compile('^(?P<前>.+ for )(?:him|her|them|himself|herself|themselves) and (?P<後>(?:his|her|their) [a-z]+\\.)$')
_錢字 = '\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars?|cents?)'
_一樣 = re.compile(f'(?P<數>an?|one|{_幾}) (?P<物>(?:[a-z-]+ (?:of )?){{0,3}}?[a-z-]+)(?: \\(|,)?(?P<前每> each)? (?:(?P<付>for|at)|(?:(?:that|which) )?(?:(?:is|are|was|were) )?(?:costing|costs?|worth|(?:priced|valued|marked|sold|selling) (?:at|for)|at an? (?:price|cost) of)|(?<=\\() ?) ?(?P<錢>{_錢字})(?P<後每>,? (?:each|apiece|a piece|per [a-z]+))?\\)?')
_下一樣 = re.compile(',? and |, |\\.$')
_買一串 = re.compile('^(?P<誰>(?:The |An? |His |Her |Their |My )?[A-Za-z]+) (?P<動>[a-z]+(?: up)?) (?=an? |\\d|[a-z]+ [a-z])')
_主格 = {'him': 'He', 'her': 'She', 'them': 'They', 'me': 'I', 'us': 'We', 'you': 'You'}

@lru_cache(maxsize=1024)
def _往(字: str) -> str:
    import 文法部件
    import 詞形
    原 = 詞形.動詞原形(字) or 字
    if 原 in 動作是('賣') or 原.removeprefix('re') in 動作是('賣'):
        return '賣'
    if 原 in 動作是('買'):
        return '買'
    if 原 in 動作是('付錢') or 'contract.v.01' in 文法部件.動的老大(原, 1):
        return ''
    上 = 文法部件.動的老大(原)
    return '賣' if 上 & _換錢的 else '買' if 上 & _拿的 else ''

def 想賣就當賣了(問: str) -> str:
    m = re.match('^(?P<頭>If [^,?]*?)\\b(?:wants?|wanted|decides?|decided|plans?|planned|were|was|is|are) to (?P<動>[a-z]+)\\b(?P<後>[^?]*, how (?:much|many)\\b[^?]*\\b(?:could|would|will|can) [^?]*\\b(?:earn|make|get|receive|collect)\\b[^?]*\\?)$', 問)
    if not m or _往(m['動']) != '賣':
        return 問
    from 詞形通用 import 生
    return f"{m['頭']}{生(m['動'], 'v', '過')}{m['後']}"

def _成(字: str) -> str:
    import 基本
    v = next((d for x in [f'The pen is {字} off.'] for d in _數(基本.讀(x))), None) if '%' not in 字 and 'percent' not in 字 else F(re.match('[\\d.]+', 字)[0]) / 100
    if v is None:
        return ''
    百 = v * 100
    return f'{float(百):g}%' if 百.denominator in (1, 2, 4, 5, 8, 10) else str(v)

def _數(行們: list) -> list:
    import 螺旋語 as 語
    return [F(d['值'].rstrip('*')) for d in 語.取欄(行們, '數') if d['值'].rstrip('*').replace('/', '').replace('.', '').isdigit() and '/' in d['值']]

def _一樣一件(句: str) -> list:
    from 補省略 import 段
    頭 = _買一串.match(句)
    if not 頭 or not (往 := ('買' if 頭['動'].endswith(' up') else _往(頭['動']))):
        return []
    們, 位 = ([], 頭.end())
    while (m := _一樣.match(句, 位)):
        們.append(m)
        if not (接 := _下一樣.match(句, m.end())):
            return []
        位 = 接.end()
    if 位 != len(句) or not 們 or (len(們) == 1 and (not 們[0]['前每']) and ('worth' not in 們[0][0])):
        return []
    import 詞形
    誰, 動 = ((頭['誰'] + ' ', 頭.start('誰')), (頭['動'], 頭.start('動')))
    if 往 == '買' and (詞形.動詞原形(頭['動']) or 頭['動']) not in 動作是('買') and any(('worth' not in m[0] for m in 們)):
        動 = ('bought', 動[1])
    出 = []
    for m in 們:
        每 = m['前每'] or m['後每']
        出.append((段([*((x[0], x[1] if m is 們[0] else None) for x in (誰, 動, (' ', None))), (m['數'], m.start('數')), (' ', None), (m['物'], m.start('物')), (' for ' if m['付'] else ' costing ', None), (m['錢'], m.start('錢')), (' each' if 每 else '', None), ('.', None)]), [] if m is 們[0] else [('主', 頭['誰'], 頭.start('誰')), ('動', 動[0], 動[1])]))
    return 出

def 切(句: str) -> list:
    import 單位換算
    from 補省略 import 段
    元 = lambda m, 格: [(m[格], m.start(格)), *([] if re.search('\\$|dollar|cent', m[格]) else [(' dollars', None)])]
    位 = lambda m, 格: (m[格], m.start(格))
    if (串 := _一樣一件(句)):
        return 串
    if (m := _一進一出.match(句)) and _往(m['賣']) == '賣' and (_往(m['買']) == '買' or (m['起'] and (not _往(m['買'])))):
        物 = re.sub('^(?:An?|The|Some|His|Her|Their) ', '', m['物'])
        物位, 多 = (m.end('物') - len(物), 物[:1].isupper() or m['物'].startswith('Some'))
        物 = 物[:1].lower() + 物[1:]
        return [(段([('Someone bought ' + ('some ' if 多 else 'a '), None), (物, 物位), (' for ', None), *元(m, '進'), ('.', None)]), []), (段([('Someone sold the ', None), (物, 物位), (' for ', None), *元(m, '出'), ('.', None)]), [])]
    if (m := _沒說誰.match(句)) and (往 := _往(m['動'])):
        冠, 物 = m['物'].split(' ', 1)
        return [(段([('Someone ' + ('bought ' if 往 == '買' else 'sold ') + 冠.lower() + ' ', None), (物, m.end('物') - len(物)), (' for ', None), 位(m, '錢'), ('.', None)]), [])]
    if (m := _它花了.match(句)) and (_往(m['動']) == '賣' or m['放']):
        return [(段([位(m, '誰'), (' bought a ', None), 位(m, '物'), (' for ', None), *元(m, '進'), ('.', None)]), []), (段([位(m, '誰'), (' sold the ', None), 位(m, '物'), (' for ', None), *元(m, '出'), ('.', None)]), [])]
    if (m := _付折後.match(句)) and (m['標'] or m['少']) and (成 := _成(m['成'])):
        向 = '跌' if m['少'] or 'down' in (m['小'] or '') else '漲' if 'up' in (m['小'] or '') else 價錢.向(m['標'] or '', True)
        if 向 == '跌':
            return [(段([('The ', None), 位(m, '物'), (' cost ', None), 位(m, '錢'), (' after a ', None), (成, m.start('成')), (' discount.', None)]), [])]
    if (m := (_折在前.match(句) or _折在後.match(句))) and (not (m['少'] == 'price' and m['成'] != 'half')) and (成 := _成(m['成'])):
        return [(段([('The ', None), 位(m, '物'), (' costs ', None), 位(m, '錢'), (' after a ', None), (成, m.start('成')), (' discount.', None)]), [])]
    if (m := _標價變.match(句)) and (向 := ({'up': '漲', 'down': '跌'}.get(m['向'] or '') or 價錢.向(m['動'], True) or {'升': '漲', '降': '跌'}.get(升降.往哪(m['動']) or ''))) in ('漲', '跌'):
        多 = _成(m['多']) if re.fullmatch(_幾成, m['多']) else m['多']
        return [(段([('A ', None), 位(m, '物'), (' costs ', None), 位(m, '錢'), (f" {m['元']}s.", None)]), []), (段([('The price of the ', None), 位(m, '物'), (' goes up by ' if 向 == '漲' else ' goes down by ', None), (多, m.start('多')), ('.', None)]), [])] if 多 else []
    if (m := _特價中.match(句)):
        起 = m.start('句')
        return [(段([(塊, None if 原 is None else 原 + 起) for 塊, 原 in x.塊]), 連) for x, 連 in 切(m['句'])] or [(段([(m['句'][:1].upper() + m['句'][1:], 起)]), [])]
    if (m := (_花了誰.match(句) or ((那些 := _買那些.match(句)) and _往(那些['動']) == '買' and 那些))):
        誰, 物 = (m['誰'], m['物'])
        小 = 物 if 物[:1].isdigit() else 物[:1].lower() + 物[1:]
        return [(段([(_主格.get(誰, 誰[:1].upper() + 誰[1:]), m.start('誰')), (' paid ', None), 位(m, '錢'), (' for ', None), (小, m.start('物')), ('.', None)]), [])]
    if (m := (_價是.match(句) or _買得到.match(句))) and (not re.search('\\b(?:each|every|per)\\b', m['物'])):
        return [(段([位(m, '物'), (' cost ', None), 位(m, '錢'), ('.', None)]), [])]
    if (m := _剩的花掉.match(句)):
        人 = (m['誰'][:1].upper() + m['誰'][1:], m.start('誰'))
        return [(段([人, (' had ', None), 位(m, '錢'), (' left.', None)]), []), (段([人, (' spent ', None), 位(m, '錢'), 位(m, '後'), ('.', None)]), [])]
    if (m := _用券買.match(句)):
        return [(段([位(m, '前'), ('.', None)]), []), (段([位(m, '誰'), (' used ', None), 位(m, '券'), ('.', None)]), [])]
    if (m := _再變.match(句)) and ({'up': '漲', 'down': '跌'}.get(m['向'] or '') or 價錢.向(m['動'], True) or 升降.往哪(m['動'])):
        return [(段([位(m, '前'), ('.', None)]), [])]
    import 詞形
    一個 = lambda 名: (詞形.幹(名.split()[-1]) or 名.split()[-1]) == 名.split()[-1]
    漲 = lambda 向, 動='': {'up': '漲', 'above': '漲', 'over': '漲', 'higher': '漲', 'more': '漲', 'down': '跌', 'below': '跌', 'under': '跌', 'lower': '跌', 'less': '跌'}.get(向 or '') or 價錢.向(動, True)
    成 = lambda m, 格='成': (_成(m[格]) if re.fullmatch(_幾成, m[格]) else m[格], m.start(格))
    變 = lambda 物, 向, 多: (段([('The price of ', None), *物, (' goes up by ' if 向 == '漲' else ' goes down by ', None), 多, ('.', None)]), [])
    價 = lambda 冠, 物, 錢: (段([(冠, None), 物, (' costs ', None), (re.sub('-dollar$', ' dollars', 錢[0]), 錢[1]), ('.', None)]), [])
    if (m := _標價多少的.match(句)) and (向 := 漲(m['向'], m['動'])) in ('漲', '跌'):
        物 = 位(m, '物') if m['物'] else ('item', m.start('物二')) if m['物二'] in ('price', 'cost') else 位(m, '物二')
        return [價('An ' if 物[0][0] in 'aeiou' else 'A ', 物, 位(m, '錢' if m['錢'] else '錢二')), 變([('the ', None), 物], 向, 成(m))]
    if (m := _把它標高.match(句)):
        return [變([位(m, '物')] if m['物'] not in ('the price', 'it', 'them') else [('it', m.start('物'))], 漲(m['向']), 成(m))]
    if (m := _比成本.match(句)):
        return [(段([('Its price goes up by ' if 漲(m['向'] or m['比']) == '漲' else 'Its price goes down by ', None), 成(m), ('.', None)]), [])]
    if (m := _加在成本.match(句)):
        return [價('An ' if m['物'][0] in 'aeiou' else 'A ', 位(m, '物'), 位(m, '錢')), 變([('the ', None), 位(m, '物')], '漲' if m['加'].startswith('add') else '跌', 成(m))]
    if (m := _付錢買一個.match(句)) and getattr(單位換算.單位(m['物'].split()[-1]), 'dim', '') != '時間':
        return [(段([位(m, '誰'), (' buys ' if m['動'].startswith('pay') else ' bought ', None), 位(m, '冠'), (' ', None), 位(m, '物'), (' for ', None), 位(m, '錢'), ('.', None)]), [])]
    if (m := _帳單分.match(句)):
        return [(段([位(m, '人'), (' split ', None), 位(m, '錢'), (' evenly.', None)]), [])]
    if (m := _賺賠賣.match(句)) and _往(m['動']) == '賣' and (m['每'] or (m['物'] != 'them' and 一個(m['物']))):
        return [(段([('Its price goes down by ' if m['賺'] == 'loss' else 'Its price goes up by ', None), 位(m, '錢'), ('.', None)]), [])]
    if (m := _成本少.match(句)) and _往(m['動']) == '賣':
        return [價(m['冠'] + ' ', 位(m, '物'), 位(m, '錢')), 變([('the ', None), 位(m, '物')], 漲(m['比']), 位(m, '差'))]
    if (m := _連自己.match(句)):
        return [(段([位(m, '前'), 位(m, '後')]), [])]
    if (m := _一個多少.match(句)):
        import 詞形
        import 數詞
        if (詞形.幹(m['物']) or m['物']) == m['單'] and (m['單'] not in 數詞.單位型 or m['單'] in 數詞.一組當一件):
            return [(段([位(m, '前'), (' each.', None)]), [])]
    return []
