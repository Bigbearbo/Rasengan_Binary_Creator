# -*- coding: utf-8 -*-
from __future__ import annotations
import calendar
import re
import 數詞
import 螺旋語 as 語
from 基本.查 import 字式, 用處的字
_數 = '\\d+(?:\\.\\d+)?'
_名 = '[a-z]+(?: [a-z]+)?'
_盒 = '[a-z]+(?:es|s)'
_每箱有 = f"^(?P<前>(?:(?i:{字式('每一個')}) (?:(?:one )?of (?:the )?(?:\\d+|[a-z]+) )?|(?:There are )?(?:\\d+|[A-Za-z]+) (?=[a-z]+ (?:{字式('每一個')}) ))(?P<盒>[a-z]+)(?: (?:{字式('每一個')}))? (?:has|had|have|holds?|held|contains?|contained|carry|carries|carried) (?:\\d+|[a-z]+) (?P<物>[a-z]+)),? including "
_反 = {'shorter': 'longer', 'longer': 'shorter', 'taller': 'shorter', 'smaller': 'larger', 'larger': 'smaller', 'heavier': 'lighter', 'lighter': 'heavier'}
_星期 = '|'.join(calendar.day_name)
_每 = f"(?i:{字式('每一個')})"
_另外 = '(?:(?:more|additional|extra|other|loose|spare|single) )?'
_列們 = (('^(?P<前>(?:An?|The|[A-Z]).+?),? with (?P<邊>(?:one|1) (?:of (?:its|the) )?(?:[a-z]+ )?sides?) (?P<後>(?:(?:built|running|set|placed) )?(?:right |directly )?(?:along|against|beside|next to) .+)\\.$', ('{前}', '{邊} is {後}')), ('^(?P<前>.+ (?:with|has) sides) that (?:are|measure) (?P<後>\\d+ [a-z]+)(?: long)?\\.$', ('{前} of {後}',)), ('^(?P<前>.+ (?:with|has|having)) (?P<幾>\\d+)-(?P<單>[a-z]+) sides\\.$', ('{前} sides of {幾} {單}',)), (f"^(?P<前>.+) measures (?P<幾>\\d+) (?P<單>[a-z]+) (?:on|along) (?:{字式('每一個')}) side\\.$", ('{前} has sides of {幾} {單}',)), (f'^(?P<前>.*\\b(?:[Oo]n|[Ll]ast|[Tt]his) (?:{_星期})) (?P<後>[A-Z][a-z]+ (?!and\\b)[a-z]+ .+)\\.$', ('{前}, {後}',)), (_每箱有 + '(?:1|one|an?) (?P<樣>[a-z]+) (?P<一>[a-z]+)\\.$', ('{前}', '1 {一} in each {盒單} is {樣}')), (_每箱有 + '(?P<幾>\\d+|[a-z]+) (?P<樣>[a-z]+) (?:(?P=物)|ones)\\.$', ('{前}', '{幾} {物} in each {盒單} are {樣}')), (_每箱有 + '(?P<一個>1|one|an?) (?P<類>[a-z]+)\\.$', ('{前}', '1 {物單} in each {盒單} is {類}')), (_每箱有 + '(?P<幾>\\d+|[a-z]+) (?P<類>[a-z]+)\\.$', ('{前}', '{幾} {物} in each {盒單} are {類}')), (_每箱有.replace(',? including ', ', (?:exactly |only |just )?') + '(?P<幾>1|one) of (?:which is|them) (?P<樣>[a-z]+)\\.$', ('{前}', '1 {物單} in each {盒單} is {樣}')), (_每箱有.replace(',? including ', ', (?:exactly |only |just )?') + '(?P<幾>\\d+|[a-z]+) of (?:which are|whom are|them) (?P<樣>[a-z]+)\\.$', ('{前}', '{幾} {物} in each {盒單} are {樣}')), (f'^(?P<前>(?P<誰>An?|The) (?P<誰的>[a-z]+(?: [a-z]+)?) (?P<有>has|had|holds?|held|contains?|contained) (?P<裝的>(?:\\d+|[a-z]+) [a-z]+ of (?:\\d+|[a-z]+) (?:[a-z]+ )?(?P<物>[a-z]+))),? (?:and|plus) (?:another|an additional|an extra) (?P<多>\\d+|[a-z]+) (?:[a-z]+ )??(?P=物)\\.$', ('{誰} {誰的} has {裝的} and {多} {物}',)), (f"^(?P<前>.*?(?:\\d+|[a-z]+) (?:[a-z]+ )?(?P<盒>[a-z]+)),? (?:with|containing|holding) (?P<裝>(?:\\d+|[a-z]+) [a-z ]+? and (?:\\d+|[a-z]+) [a-z ]+?) (?:(?:in|on|inside) (?i:{字式('每一個')})(?: of them)?|(?:(?:in|on|inside) )?(?i:{字式('每一個')}) (?P<盒再>[a-z]+))\\.$", ('{前}', 'Each {盒單} has {裝}')), (f"^(?P<前>.*\\d.*?),? with (?:exactly |only |just )?(?P<一種>(?P<一幾>\\d+|[a-z]+) (?P<一樣>[a-z]+) (?P<一物>[a-z]+)) (?:in|on|inside|at) (?i:{字式('每一個')}) (?P<盒>[a-z]+)\\.$", ('{前}', 'Each {盒單} has {一種}')), ('^There (?:is|was) (?:1|one|an?) (?P<盒>[a-z]+) with (?P<幾>\\d+|[a-z]+) (?P<物>[a-z]+) (?:in|on) it\\.$', ('The {盒} has {幾} {物}',)), (f"^No (?P<物>[a-z]+) (?P<在>in|on|at) (?:any|{字式('每一個')}) (?P<盒>[a-z]+) (?P<後>(?:is|are|was|were) [a-z]+)\\.$", ('0 {物} {在} each {盒單} {後}',)), ('^(?P<前>.*\\d.*?),? (?:with|and) no (?:[a-z]+ )?(?:of )?(?:any )?other (?:[a-z]+)(?: [a-z]+)?\\.$', ('{前}',)), ('^(?:Exactly |Only |Just )?(?P<幾>\\d+|[a-z]+) of all (?:of )?(?:the|these|those) (?P<物>[a-z]+) (?P<後>(?:are|were) [a-z]+)\\.$', ('{幾} of the {物} {後}',)), ('^(?P<幾>\\d+|[A-Za-z]+) (?P<什麼>[a-z]+) per (?P<盒>[a-z]+) (?P<後>(?P<做>[a-z]+)(?: .+)?)\\.$', ('{幾} {什麼} in each {盒單} {後}',)), (f"^(?P<前>(?i:{字式('每一個')}) (?!of\\b)[a-z]+(?: [a-z]+)? (?:has|had|gets?|got|holds?|contains?|carries|carried|receives?|received)) (?:an?|(?:its|his|her|their) own) (?P<後>(?!few\\b|lot\\b|couple\\b|dozen\\b|pair\\b|total\\b|number\\b|set\\b|pack\\b|box\\b|bag\\b)[a-z]+(?: [a-z]+)?(?:(?:,| and) .+)?)\\.$", ('{前} 1 {後}',)), (f'^(?:An?|The|One) [a-z]+(?: [a-z]+)? (?P<要>needs|requires|uses|takes) (?P<量>(?:{_數}|\\d+/\\d+|\\d+ \\d+/\\d+|[a-z]+) [a-z]+(?: of [a-z]+(?: [a-z]+)?)?) (?:for (?P<每>one|a|an|1|each|every)|per) (?P<份>[a-z]+)\\.$', ('Each {份} needs {量}',)), (f"^(?:There (?:are|were)|(?:An?|The) [a-z]+(?: of| has| had)) (?P<幾>\\d+|[a-z]+) (?P<群>[a-z]+),? (?:with|has|have) (?P<甲>\\d+|[a-z]+) (?P<什麼>[a-z]+) (?:and|plus) (?:exactly |only |just )?(?P<乙>\\d+|one) (?:separate |distinct |different )?(?P<另>[a-z]+) (?:(?:assigned to|on|in|at|for) )?(?:{字式('每一個')}) (?P<單>[a-z]+)\\.$", ('There are {幾} {群}', 'Each {單} has {甲} {什麼} and {乙} {另}')), (f'^(?P<前>(?P<頭>(?:There (?:are|were)|[^,\\d]+? (?:has|have|had|holds?|held|contains?|contained|carries|carry|carried))) (?:\\d+|[a-z]+) (?P<內>[a-z]+)),? (?:each )?with (?P<裡>(?:\\d+|[a-z]+) [a-z ]+?) (?:in|on|at|around|inside|along|beside|by|for|under) {_每} (?P<內單>[a-z]+),? (?:and|plus|as well as)(?: also| another)? (?P<外>\\d+|[a-z]+) {_另外}(?P<外物>(?!.*\\b{_每}\\b)[a-z][a-z -]*)\\.$', ('{前}', 'Each {內單} has {裡}', '{頭後} {外} {另外寫}{外物寫}')), (f'^(?P<前>{_每} [a-z]+(?: [a-z]+)? (?:has|had|holds?|contains?|carries)(?P<也> also)?) (?P<外>\\d+|[a-z]+) (?:more|additional|extra) (?P<外物>[a-z]+(?: (?:near|by|in|on|at|along|against|outside|beside|under|behind) (?:the|an?|its) [a-z ]+|(?(也)|(?!))))\\.$', ('{前} {外} additional {外物寫}',)), (f'^(?P<前>.+ {_數} [a-z]+),? followed by (?P<後>(?:another |an? |{_數} ).+)\\.$', ('{前} and then {後}',)), (f'^(?P<甲頭>(?:An?|The) [a-z]+) (?P<一>[^,]+?{_數} [a-z]+), (?P<中>(?!then\\b|\\d)[^,]+?{_數} [a-z]+), then (?P<後>(?!\\d)[^,]+?{_數} [a-z]+)\\.$', ('{甲頭} {一}', 'It {中}', 'Then it {後}')), (f"^(?P<前>[A-Z][^.?]* )(?:{字式('每一個')}) one of (?P<後>(?:the |his |her |their )?(?:\\d+|[a-z]+) [a-z]+.*)\\.$", ('{前}each of {後}',)), ('^Every one of (?P<後>(?:the |his |her |their )?(?:\\d+|[a-z]+) [a-z]+ (?!.*\\bincluding\\b).*)$', ('Each of {後}',)), (f'^(?P<前>There (?:are|were) {_數} .+), (?:with|including) (?P<多>{_數} (?:more|fewer) {_名} than {_名})\\.$', ('{前}', 'There are {多}')), (f'^(?P<前>.+ )an? (?P<人>[a-z]+) (?:aged|who is) (?P<歲>\\d+)(?: years old)?(?P<後>,? .+)?\\.$', ('A {人} is {歲} years old', '{前}the {人}{後}')), (f'^To (?:complete|finish|fill) (?:an?|the|her|his|their) (?:set|collection|pack|album|box) of (?P<全>{_數} (?P<物>{_名})), (?P<誰>[A-Z][a-z]+|[Ss]he|[Hh]e) (?:still )?(?:lacks|needs|is missing|is short) (?P<缺>\\d+)(?: more)?(?: (?P=物))?\\.$', ('{誰} needs {缺} more {物} to have {全}',)), (f'^(?P<誰>An? [a-z]+) of (?P<全>\\d+ (?P<物>[a-z]+)) has (?P<甲>\\d+) (?P<甲樣>[a-z]+) (?P=物) and (?P<乙>\\d+) (?P<乙樣>[a-z]+) (?P=物)\\.$', ('{誰} has {全}', '{甲} {物} are {甲樣} {物}', '{乙} {物} are {乙樣} {物}')), (f'^(?P<甲>[Tt]he (?P<甲樣>shorter|longer|taller|smaller|larger|heavier|lighter) (?P<物>[a-z]+)) (?:is|measures) (?P<長>{_數} [a-z]+(?: long| tall)?), which is (?P<差>{_數} [a-z]+) (?P<向>less|more|shorter|longer) than (?:the (?:length|height) of )?(?P<乙>the [a-z]+ (?P=物))\\.$', ('{甲} is {長}', '{乙} is {差} {反向} than {甲後面}')), (f'^(?!.*\\b(?:is|are|was|were)\\b)(?:An? |The )?(?:[a-z]+ )*?[a-z]+ (?P<物>{_名}) in (?P<盒>{_盒}) of (?P<幾>\\d+)\\.$', ('Each {盒單} has {幾} {物}',)), (f'^(?P<甲>An? {_名}) (?P<有>holds|has|contains) (?P<數>\\d+ (?P<物>[a-z]+)),? and (?P<乙>an? {_名}) (?:holds|has|contains) (?P<多>\\d+) (?P<向>more|fewer)\\.$', ('{甲} {有} {數}', '{乙} {有} {多} {向} {物} than the {甲後}')), (f'^The number of (?P<物>{_名}) (?P<在>(?:in|on|at) (?:an?|the) [a-z]+) (?P<動>rose|grew|increased|fell|dropped|decreased) by (?P<幾>\\d+), reaching (?P<後>\\d+)\\.$', ('The number of {物} {在} {動} by {幾}', 'Now there are {後} {物} {在}')))
_先換的 = tuple((列 for 列 in _列們 if any((x in 列[0] for x in ('<什麼>', 'which', '<一種>', ' one of (?P<後>(?:the', ' it\\.', '^No ')))))
_插進來的每 = re.compile(f'(?P<盒>\\b(?:\\d+|[a-z]+) (?:[a-z]+ )?{_盒}), {_每} (?:with|containing|holding|carrying|having) (?P<裡>(?:\\d+|[a-z]+) (?:[a-z]+ )?[a-z]+?)(?: (?:in|inside|on) (?:it|them))?(?:(?P<接>, and )(?=(?:\\d+|[a-z]+) [a-z])|(?=[.]$))')

def _每放後面(句: str) -> str:
    from 讀者寫行 import 數們
    有數 = lambda 文: len(數們(文)) == 1
    return _插進來的每.sub(lambda m: f"{m['盒']} with {m['裡']} each{(' and ' if m['接'] else '')}" if 有數(m['盒']) and 有數(m['裡']) else m[0], 句)
_幾個 = f'(?:\\d+|an?|{數詞.串(數詞.整數詞())})'
_一段裝著 = re.compile(f'\\b(?P<幾>{_幾個}) (?P<盒>(?:[a-z-]+ )?[a-z]+) (?P<裝>with|containing|holding|(?:that|which) (?:holds?|contains?|has|have|held|contained|had)) (?P<裡>{_幾個} (?:[a-z-]+ ){{0,2}}?[a-z]+)(?P<每> each)?(?=,? and {_幾個} [a-z]|, {_幾個} [a-z]|\\.$)')

def _只有一盒也寫每(句: str) -> str:
    import 接基本行
    from 讀者寫行 import 數們
    們 = list(_一段裝著.finditer(句))
    if len(們) < 2 or not any((not m['每'] for m in 們)):
        return 句
    是一 = lambda w: w in ('a', 'an', 'one', '1')
    活的 = {d['原字'] for d in 語.取欄(接基本行.基本行(句), '詞') if d['型別'] in ('人', '一群人', '動物')}
    if any((not m['每'] and (not 是一(m['幾'])) or m['盒'].split()[-1] in 活的 or (not (是一(m['幾']) or len(數們(m['幾'] + ' ' + m['盒'])) == 1)) or (len(數們(m['裡'])) != 1) for m in 們)):
        return 句
    return _一段裝著.sub(lambda m: f"{('1' if 是一(m['幾']) else m['幾'])} {m['盒']} with {m['裡']} each", 句)

def _地點倒裝並列(句: str) -> list:
    import 文法還原
    from 詞形 import 動詞原形, 動詞變化
    if ', and ' not in 句 or not 句.endswith('.'):
        return []
    介式 = '(?:' + '|'.join((re.escape(w) for w in sorted(文法還原.地點的小字(), key=len, reverse=True))) + ')'
    地片 = f"(?P<介>(?i:{介式})) (?P<處>(?:(?:the|a|an|his|her|their) (?:[a-z]+ )?[a-z]+(?: of (?:the|a|an|his|her|their) (?:[a-z]+ )?[a-z]+)?|{字式('每一個')} [a-z]+(?: (?:{字式('往後')}|{字式('後面那個')}|{介式}))?)),? (?P<動>[a-z]+) (?P<量>\\d+(?: {字式('比多少')})? (?:[a-z-]+ ){{0,2}}?[a-z-]+(?: {字式('在跟別的比')} {介式} (?:the|a|an|his|her|their) (?:[a-z]+ )?[a-z]+)?)"
    ms = [re.fullmatch(地片, x) for x in 句[:-1].split(', and ', 1)]
    if not all(ms):
        return []
    出 = []
    for m in ms:
        動, 介 = (m['動'], m['介'].lower())
        原 = 動詞原形(動) or 動
        if not 文法還原.待在那裡(原, 介):
            return []
        是 = 'were' if 動 == 'were' or 動詞變化(原).get('過') == 動 else 'are'
        出.append(f"{介[0].upper()}{介[1:]} {m['處']}, there {是} {m['量']}.")
    return 出

def 先換(句: str) -> list:
    句 = _只有一盒也寫每(_每放後面(句))
    from . import 收費
    from 概念.哪樣的價錢 import 一價一句, 句首不是人
    if (段們 := (幾個到一組(句) or 一價一句(句) or 兩段各多快(句) or _地點倒裝並列(句))):
        return 段們
    from 概念.每次一樣多 import 換句
    句 = 下一小時(賺到的(換句(一個都沒(句首不是人(句) or 句))))
    段們 = 收費.每個都收(句) or 照句(句, _先換的)
    return [y for x in [str(x) for x, *_ in 段們] or [句] for y in _從每盒拿走(會動(x))]
_每盒少 = re.compile(f"^(?P<前>\\w+ [a-z]+) (?:in|on) (?P<每>{字式('每一個')}) (?P<盒>[a-z]+) (?P<是>is|are|was|were) (?P<動>[a-z]+)(?:\\.|,? and (?P<後>\\d+|[a-z]+) (?P<餘>.+))$")

def _從每盒拿走(句: str) -> list:
    from 基本.查 import 動作類
    from 詞形 import 動詞原形
    from 讀者寫行 import 數們
    m = _每盒少.match(句)
    if not m or not 數們(m['前']) or 動作類(動詞原形(m['動']) or '') != '用錢換出去' or (m['後'] and (not 數們(m['後']))):
        return [句]
    return [f"{m['前']} {m['是']} {m['動']} from {m['每']} {m['盒']}.", *([f"{m['後'][0].upper()}{m['後'][1:]} {m['餘']}"] if m['後'] else [])]

def 一個都沒(句: str) -> str:
    沒字, 有字 = (用處的字('一個都沒有'), set(句[:-1].split()))
    if not 句.endswith('.') or 'until' in 有字 or (not 沒字 & 有字 and 'any' not in 有字):
        return 句
    import 基本
    import 螺旋語 as 語
    from 基本 import 查
    from 補省略 import 是動詞尾巴
    行 = 基本.讀(句)
    受 = {d['誰'] for d in 語.取欄(行, '角') if d['角色'] == '受'}
    動們 = 語.取欄(行, '動')
    if not 沒字 & 有字:
        return _一個都沒做(句, 行, 動們)
    沒 = [d for d in 語.取欄(行, '數') if d['原字'] in 沒字 and d['位']] or [d for d in 語.取欄(行, '字') if d['原字'] in 沒字 and d['位']]
    if len(沒) != 1 or any((int(d['位']) > int(沒[0]['位']) for d in 動們)) or (not {沒[0].get('跟'), 沒[0].get('號')} & 受):
        return 句
    if (近 := [d for d in 語.取欄(行, '動') if d['位'].isdigit()]) and 查.動作類(max(近, key=lambda d: int(d['位']))['原形']) in ('有', '放'):
        return 句
    位 = int(沒[0]['位'])
    前, 後 = (句[:位].rstrip(), 句[位 + len(沒[0]['原字']):-1].strip())
    頭, _, 尾 = 後.rpartition(' ')
    if 是動詞尾巴(尾):
        前, 後 = (f'{前} {尾}', 頭)
    return f"{前} 0 {後 or 'of them'}."

def 下一小時(句: str) -> str:
    if not 用處的字('接著那一段') & set(句.lower().split()) or 句.rstrip().endswith('?'):
        return 句
    import 基本
    import 螺旋語 as 語
    from 單位換算 import 時間單位
    行 = 基本.讀(句)
    時 = {d['號']: d for d in 語.取欄(行, '詞') if d['型別'] == '時間' and d['位'].isdigit()}
    幾 = {d['跟'] for d in 語.取欄(行, '數') if d['跟'] in 時}
    修 = {d['號'] for d in 語.取欄(行, '修') if d['修'].lower() in 用處的字('接著那一段')}
    們 = [d for h, d in 時.items() if h in 修 and h not in 幾 and (d['單複'] == '單') and (d['原形'] in 時間單位())]
    import 單位換算
    角 = 語.取欄(行, '角')
    那天做的 = {b['誰'] for a in 角 if a['角色'] == '時' for b in 角 if b['號'] == a['號'] and b['角色'] == '久' and (a['誰'] in 時) and (b['誰'] in 時) and (時[a['誰']]['原形'] in 時間單位()) and ((單位換算.倍(時[a['誰']]['原形'], 時[b['誰']]['原形']) or 0) > 1)}
    們, 幾 = ([d for d in 們 if not 那天做的], 幾 - 那天做的)
    每 = {d['跟'] for d in 語.取欄(行, '數') if d['原字'].lower() in 用處的字('每一個')}
    if not any((時[x]['原形'] in 時間單位() for x in 幾 - 每)):
        return 句
    for 起 in sorted((int(d['位']) for d in 們), reverse=True):
        句 = 句[:起] + '1 ' + 句[起:]
    return 句

def 說要的(句: str) -> tuple:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    詞, 動 = ({d['號']: d['原字'] for d in 語.取欄(行, '詞')}, {d['號']: d['原形'] for d in 語.取欄(行, '動')})
    數 = {d['跟'] for d in 語.取欄(行, '數') if d['怎麼跟'] != '編號'}
    受 = {d['誰']: 動.get(d['號']) for d in 語.取欄(行, '角') if d['角色'] == '受'}
    return ({詞[h] for h in 數 if h in 詞 and 受.get(h) in 用處的字('說要幾個')}, {詞[h] for h in 數 if h in 詞})

def 那些換成(句: str, 名: str) -> str:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    動, 代們 = ({d['號']: d['原形'] for d in 語.取欄(行, '動')}, {d['號'] for d in 語.取欄(行, '代') if d['原字'].lower() == 'them'})
    那 = [d for d in 語.取欄(行, '數') if d['跟'] in 代們 and d['怎麼跟'] == '其中']
    有 = any((d['角色'] == '受' and d['誰'] in 代們 and (動.get(d['號']) in ('have', 'get', 'find', 'buy', 'pick', 'make')) for d in 語.取欄(行, '角')))
    return 句.replace(' of them', ' ' + 名, 1) if len(那) == 1 and 有 else 句

def 賺到的(句: str) -> str:
    if not 用處的字('做事多拿的') & set(句[:-1].lower().split()):
        return 句
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    賞 = {d['號'] for d in 語.取欄(行, '詞') if d['原形'].lower() in 用處的字('做事多拿的')}
    受 = {d['號'] for d in 語.取欄(行, '角') if d['角色'] == '受' and d['誰'] in 賞}
    動 = next((d for d in 語.取欄(行, '動') if d['號'] in 受 and d['原形'] in ('get', 'receive')), None)
    if not 動:
        return 句
    賺 = 'earned' if 動['時態'] == '過去' else 'earns' if 動['原字'].endswith('s') else 'earn'
    return 句[:int(動['位'])] + 賺 + 句[int(動['位']) + len(動['原字']):]

def _一個都沒做(句: str, 行: list, 動們: list) -> str:
    import 詞形
    import 螺旋語 as 語
    動們 = [d for d in 動們 if d['情形'] == '沒做']
    受 = {d['誰'] for d in 語.取欄(行, '角') if d['角色'] == '受' and 動們 and (d['號'] == 動們[0]['號'])}
    數們 = [d for d in 語.取欄(行, '數') if d['位'] and d['原字'] == 'any']
    if len(動們) != 1 or 動們[0]['時態'] != '過去' or len(數們) != 1 or (數們[0]['跟'] not in 受):
        return 句
    動, 位 = (動們[0], int(數們[0]['位']))
    前 = 句[:int(動['位'])].rstrip()
    頭 = next((前[:-len(x)].rstrip() for x in ('did not', "didn't") if 前.endswith(x)), '')
    if not 頭 or not (過 := 詞形.動詞變化(動['原形']).get('過')):
        return 句
    return f"{頭} {過}{句[int(動['位']) + len(動['原字']):位]}0{句[位 + len('any'):]}"

def 兩段各多快(句: str) -> list:
    import 基本
    import 數詞
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    行 = 基本.讀(句) if ' for ' in 句 and 句.isascii() and 句.endswith('.') else []
    動 = 語.取欄(行, '動')
    角 = 語.取欄(行, '角')
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    數 = {d['跟']: int(d['位']) for d in 語.取欄(行, '數') if d['位'].isdigit() and d['值'].replace('.', '', 1).isdigit() and (d['原字'].lower() not in ('a', 'an'))}
    動號 = {d['號'] for d in 動}
    每的 = {d['號'] for d in 角 if d['角色'] == '每'}
    快 = sorted({(數[d['誰']], d['誰']) for d in 角 if d['號'] in 動號 and d['角色'] in ('量', '受', '為') and (d['誰'] in 數) and (d['誰'] in 每的 or d['號'] in 每的) and (d['誰'] in 詞) and (詞[d['誰']]['型別'] != '時間')})
    久 = sorted((數[d['誰']] for d in 角 if d['號'] in 動號 and d['角色'] == '久' and (d['誰'] in 數)))
    每們 = {d['誰'] for d in 角 if d['角色'] == '每'}
    if len({d['位'] for d in 動}) != 1 or len(快) != 2 or (not 1 <= len(久) <= 2) or (len(數) != 2 + len(久)) or (len(每們) != 2) or (詞[快[0][1]]['原形'] != 詞[快[1][1]]['原形']):
        return []
    甲, 乙 = (位 - 3 if 句[:位].endswith(' at ') else 位 for 位, _ in 快)
    在 = 句[甲:].startswith('at ')
    if int(動[0]['位']) > 甲 or (len(久) == 2 and (not 久[0] < 乙 < 久[1])) or (len(久) == 1 and ' for ' in (句[甲:乙] if 久[0] > 乙 else 句[乙:])):
        return []
    頭, 中 = (句[:甲].rstrip(), 句[甲:乙].rstrip(' ,'))
    移 = ''
    if (mv := re.search('(?:,?\\s+(?:and|then))?\\s+(?:for\\s+)?(?P<尾>(?:another|one|\\d+(?:\\.\\d+)?)\\s+(?P<u>[a-z]+))$', 中, re.I)) and any((d['型別'] == '時間' and d['原字'].lower() == mv['u'].lower() for d in 詞.values())):
        尾 = re.sub('(?i)^another\\s+', '1 ', mv['尾'])
        移 = f' for {尾}'
        中 = 中[:mv.start()].rstrip(' ,')
    while '接著' in 字的用處(中.split()[-1]) or 中.endswith((' and', ' then', ',')):
        中 = 中.rpartition(' ')[0].rstrip(' ,')
    的 = f"the{頭[頭.index(' '):]}" if 頭.split()[0].lower() in ('a', 'an', 'the') else 頭 if any((d['位'] == '0' and d['型別'] == '人' for d in 詞.values())) else 頭[0].lower() + 頭[1:]
    後 = ('at ' if 在 and (not 句[乙:].startswith('at ')) else '') + 句[乙:]
    if 移:
        後 = re.sub('\\.$', f'{移}.', 後)
        的 = re.sub('\\s+for\\s+(?:one|a|an|\\d+(?:\\.\\d+)?)\\s+[a-z]+$', '', 的, flags=re.I)
    return [f'{頭} {中}.', f'Then {的} {後}']

def 幾個到一組(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    if ' to a' not in 句:
        return []
    行 = 基本.讀(句)
    詞們 = {d['號']: d for d in 語.取欄(行, '詞')}
    數們 = [d for d in 語.取欄(行, '數') if d['位']]
    省 = [d for d in 數們 if d['怎麼跟'] == '省略' and d['值'].isdigit() and (d['原字'].lower() not in ('a', 'an'))]
    組 = [詞們[d['跟']] for d in 語.取欄(行, '數') if d['原字'] in ('a', 'an') and d['跟'] in 詞們 and 省 and (int(d['位']) == int(省[0]['位']) + len(省[0]['原字']) + 4)]
    有 = [(d, 詞們[d['跟']]) for d in 數們 if d['跟'] in 詞們 and d['值'].isdigit() and (d['原字'].lower() not in ('a', 'an')) and (詞們[d['跟']]['單複'] == '多')]
    if len(省) != 1 or len(組) != 1 or len(有) != 1 or (len(語.取欄(行, '動')) != 1) or (int(有[0][0]['位']) > int(省[0]['位'])):
        return []
    if 句[int(省[0]['位']) + len(省[0]['原字']):].rstrip('. ') != f" to {句[int(省[0]['位']) + len(省[0]['原字']) + 4:].split(' ')[0]} {組[0]['原字']}":
        return []
    幾, 物 = 有[0]
    if 物['原形'] == 組[0]['原形']:
        return []
    頭句 = f"There are {幾['原字']} {物['原字']}." if int(幾['位']) <= 4 else 句[:int(省[0]['位'])].rstrip(' ,') + '.'
    return [頭句, f"Each {組[0]['原字']} has {省[0]['原字']} {物['原字']}."]
_非 = re.compile('^(?P<問>How [a-z]+) non-(?P<非>[a-z]+) (?P<物>[a-z]+) (?P<是>are|were) (?:there|left)(?P<尾>(?: in all| in total| altogether)?)\\?$')

def 問先換(問: str) -> str:
    from 概念.每次一樣多 import 換問
    問 = 換問(問)
    return 會動(_非.sub('\\g<問> \\g<物> \\g<是> not \\g<非>?', 問))
_動不動 = re.compile(f"^(?P<頭>(?:How [a-z]+|\\d+|[A-Za-z]+) (?P<物>[a-z]+)(?: in {字式('每一個')} [a-z]+)?)(?: still)? (?P<否>(?:do|does|did) not |(?:do|does|did)n't )?(?P<動>[a-z]+)(?P<點>[.?])$")

def 會動(句: str) -> str:
    import 載入
    import 文法部件
    from 詞形 import 動詞原形, 單
    m = _動不動.match(句)
    態 = 載入.表('常識/兩半.json')['會動'].get(動詞原形(m['動']) or m['動']) if m else None
    if not 態 or '人' in 文法部件.型別(單(m['物'])):
        return 句
    是 = 'is' if 單(m['物']) == m['物'] else 'are'
    return f"{m['頭']} {是} {('not ' if m['否'] else '')}{態}{m['點']}"

def 各有一個(句: str) -> list:
    return 照句(句, tuple((列 for 列 in _列們 if 列[1] in (('{前} 1 {後}',), ('{前} {外} additional {外物寫}',)))))

def _是一個(後: str) -> bool:
    from 常識.常識預設 import 名詞標
    from 詞形 import 單
    名 = re.split(',| (?:and|for|of|in|on|at|with|to|from|that|which|each|every)\\b', 後)[0].split()[-1]
    import 文法部件
    標 = 名詞標(名).split()
    少量 = 後.startswith('little ') and '可數' not in 標
    return 單(名) == 名 and '不可數' not in 標 and ('錢' not in 文法部件.型別(名)) and (not 少量)

def _說形狀又說多大(句: str) -> list:
    import 接基本行
    from 概念.只算幾邊 import 說形狀
    行 = 接基本行.基本行(句)
    分 = {種: 語.取欄(行, 種) for 種 in ('詞', '動', '角')}
    詞 = {w['號']: w for w in 分['詞']}
    for 動 in [g for g in 分['動'][1:] if g['位']]:
        誰 = next((詞.get(g['誰']) for g in 分['角'] if g['號'] == 動['號'] and g['依據'] == '前面那個名詞'), None)
        尾 = re.compile('.+?(?=,? with (?:an? |sides |edges ).*\\d|\\.$)').match(句, int(動['位']))
        if not 誰 or 誰['單複'] != '單' or (not 誰['位']) or (not 尾):
            continue
        位 = int(誰['位'])
        if not (字 := re.compile('[A-Z][a-z]+ [A-Z]\\b|[A-Za-z]+').match(句, 位)):
            continue
        名 = (位, 字.end())
        是 = [] if 動['原形'] == 'be' else ['is ']
        if not 說形狀(f"The {句[slice(*名)]} {''.join(是)}{尾[0]}."):
            continue
        截 = re.search('(?: (?:that|which)(?: (?:is|was))?)? $', 句[:int(動['位'])]).start()
        出 = [[(0, 截)], ['The ', 名, ' ', *是, 尾.span()]]
        if (後 := re.compile(',? with (.+)\\.$').match(句, 尾.end())):
            出.append(['The ', 名, ' has ', 後.span(1)])
        return 出
    for m in re.finditer(',? (?P<接>with|that) (?P<後>.*\\d.*)\\.$', 句):
        前 = 句[:m.start()] + '.'
        if not 說形狀(前) or not (動 := next(iter(語.取欄(接基本行.基本行(前), '動')), None)) or (not 動['位']):
            continue
        迄 = re.search('(?: (?:is|was))? $', 句[:int(動['位'])]).start()
        冠 = re.match('An? ', 句)
        return [[(0, m.start())], [*(['The '] if 冠 else []), (冠.end() if 冠 else 0, 迄), ' has ' if m['接'] == 'with' else ' ', m.span('後')]]
    return []

def 照句(句: str, 列們=()) -> list:
    import 單位換算
    import 拆兩句
    import 文法部件
    from 詞形 import 動詞原形, 單
    from 讀者寫行 import 數們
    if not 列們 and (兩件 := _說形狀又說多大(句)):
        return 拆兩句.寫(句, *兩件)
    for 式, 寫法 in 列們 or _列們:
        if not (m := re.match(式, 句)):
            continue
        if 寫法 == ('{前} 1 {後}',) and (not _是一個(m['後'])):
            continue
        if '群' in m.groupdict() and '單' in m.groupdict() and (單(m['群']) != m['單']):
            continue
        if '外' in m.groupdict() and (not 數們(m['外'])) or ('內單' in m.groupdict() and (單(m['內']) != m['內單'] or not 數們(m['裡']) or m['內單'] in 單位換算.時間單位())):
            continue
        補 = {}
        if '外' in m.groupdict() and ' by the ' in m['外物']:
            補['外物寫'] = m['外物'].replace(' by the ', ' near the ')
        if '內單' in m.groupdict():
            誰 = re.match(f'(?:(?P<冠>An?) |(?P<幾個>\\d+|[A-Za-z]+) (?P<們>[a-z]+) {_每} )?(?P<其餘>.*?)(?P<動> ?[a-z]+)$', m['頭'])
            單數 = 誰['幾個'] and 數們(誰['幾個'])
            頭 = f"Each {單(誰['們'])}" if 單數 else ('The ' if 誰['冠'] else '') + (誰['其餘'] if not 誰['幾個'] else m['頭'].rsplit(' ', 1)[0])
            補['另外寫'] = '' if 誰['冠'] or 誰['其餘'].lower().startswith('the ') else 'additional '
            補['頭後'] = m['頭'] if m['頭'].startswith('There ') else f"{頭} {('has' if 單數 or not m['頭'].endswith(('have', 'carry')) else 'have')}" if 補['另外寫'] else f'{頭} gets'
        if '反向' in ''.join(寫法):
            補['反向'] = _反[m['甲樣']]
            補['甲後面'] = m['甲'][0].lower() + m['甲'][1:]
        if '盒' in m.groupdict():
            補['盒單'] = 單(m['盒'])
            if m.groupdict().get('做') and {'錢', '度量', '時間'} & set(文法部件.型別(單(m['什麼']))):
                continue
            if m.groupdict().get('做') and (not (動詞原形(m['做']) or m['做'] in ('do', 'does', 'did'))):
                continue
            if '什麼' in m.groupdict() and 補['盒單'] in 單位換算.時間單位():
                continue
        if '裝' in m.groupdict():
            兩段 = m['裝'].split(' and ')
            if m['盒再'] not in (None, 補['盒單']) or not all(((d := 數們(x)) and d[0].位 == 0 for x in 兩段)) or (not 數們(m['前'])) or (補['盒單'] in 單位換算.時間單位()):
                continue
        if '多' in m.groupdict() and '誰的' in m.groupdict() and (not 數們(m['多'])):
            continue
        if '類' in m.groupdict() or ('樣' in m.groupdict() and '物' in m.groupdict() and ('盒' in m.groupdict())):
            補['物單'] = 單(m['物'])
            if '幾' in m.groupdict() and (not (數們(m['幾']) and str(數們(m['幾'])[0].值).isdigit())) or ('一' in m.groupdict() and m['一'] not in (補['物單'], m['物'])):
                continue
        if '乙' in m.groupdict() and '甲' in m.groupdict() and (' ' in m['甲']):
            補['甲後'] = m['甲'].split(' ', 1)[1]
        if '一種' in m.groupdict() and 單(m['一物']) in {單(w) for w in re.findall('[a-z]+', m['前'])}:
            補['是那樣'] = 'is' if 單(m['一物']) == m['一物'] else 'are'
            寫法 = ('{前}', '{一幾} {一物} in each {盒單} {是那樣} {一樣}')

        def 塊(寫: str) -> list:
            出 = []
            for x in re.split('(\\{[^}]+\\})', 寫):
                名 = x[1:-1] if x.startswith('{') else ''
                名 = '外物' if 名 == '外物寫' and 名 not in 補 else 名
                if 名 in 補:
                    出.append(補[名])
                elif 名:
                    if m[名]:
                        出.append(m.span(名))
                elif x:
                    出.append(x)
            return 出
        出 = 拆兩句.寫(句, *map(塊, 寫法))
        if m.groupdict().get('每'):
            出[0][1].append(('就是每一個', m['每'], m.start('每')))
        return 出
    return []
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for x in sys.argv[1:]:
        print(x, '→', *(y for y, *_ in 照句(x)))
