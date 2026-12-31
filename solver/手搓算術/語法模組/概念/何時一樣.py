# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
我 = '何時一樣'
_數 = re.compile('(?<![\\w.])(?:\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?)[- ]dollars?\\b|(?P<丙>\\d+(?:\\.\\d+)?)\\b)', re.I)
_錢字 = '\\$|\\bdollars?\\b'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: '(?:' + '|'.join(v) + ')' for k, v in 載入.表('概念/何時一樣.json').items() if k != '說明'}

def _有(格: str, 文: str):
    return re.search(f'(?i)\\b{字表()[格]}\\b', 文)

def 名們(底) -> list:
    import 句子成分
    import 螺旋語 as 語
    號們 = {d['位']: d['原字'] for d in 語.取欄(底 or [], '字') if re.fullmatch('[A-Z\\d]', d['原字'])}
    出 = []
    for d in 語.取欄(底 or [], '詞'):
        if (號 := 號們.get(str(int(d['位']) + len(d['原字']) + 1) if d['位'].isdigit() else '')):
            出.append(f"{d['原字']} {號}")
        elif d['型別'] == '人' and 句子成分.是人名(d['原字']):
            出.append(d['原字'])
    return 出

def _誰(半: str, 名們: list) -> str:
    if re.match(f"{字表()['接上句']}\\b", 半):
        return '接'
    return next((名 for 名 in 名們 if 半.lower().startswith(名.lower() + ' ')), '')

def _求(文: str) -> list:
    import 螺旋語 as 語
    from . import 固定加每次
    if (差 := (re.search('(?i)\\bhow much (?:more|less|cheaper)\\b', 文) and re.search('(?i)\\b(?:for|at|after|with|in) (?P<幾>\\d+) (?P<什>[a-z]+)\\b', 文))):
        誰多 = re.search('(?i:\\bhow much (?P<向>more|less) (?:does|did|do|will|would|has|had)) (?P<誰>[A-Z][a-z]+)\\b[^?]*\\bthan\\b', 文)
        return [語.行('求一樣', '差', 固定加每次._單(差['什']), f"{誰多['向'].lower()} {誰多['誰']}" if 誰多 else ''), 語.行('第幾次', 差['幾'])] if len(re.findall('\\d+', 文)) == 1 and (not re.search('(?i)\\b(?:each|per|every)\\b', 文)) else []
    文 = re.sub('(?i)\\b(?:the )?(?:2|two|both) (?=(?:[a-z]+ )?(?:options|plans|vendors|companies|shops|stores|choices|offers|ways)\\b)', 'the ', 文)
    文 = re.sub('\\b[A-Z]-(?=[a-z])', '', 文)
    if (起 := re.search(f"(?i)\\b{字表()['最少幾個']} (?:(?:whole|integer)(?:-number)? )?(?:number of )?(?P<什>[a-z]+) (?:at|for|after|beyond) which (?:the )?(?P<誰>first|second|other)\\b[^,.?]*? (?:is|becomes|costs?|will be|would be) (?:cheaper|less|the cheaper [a-z]+)\\b", 文)):
        return [語.行('求一樣', '開始便宜', '' if 起['什'].lower() in ('distance', 'amount', 'number', 'time', 'length') else 固定加每次._單(起['什']), 'first' if 起['誰'].lower() == 'first' else 'second')]
    if re.search('\\d', 文) or _有('問別的', 文):
        return []
    樣 = '回本' if _有('回本', 文) else '一樣' if _有('一樣', 文) else ''
    m = re.search('(?i)\\b(?:how many|(?:number|distance|time|length) (?:of|in)) (?:total |whole |full |extra )?(?P<還>more |additional )?(?P<什>[a-z]+)', 文)
    if not 樣 or (not m and (not re.match('(?i)when\\b', 文))):
        return []
    什麼 = 固定加每次._單(m['什']) if m else ''
    if m and m['什'].lower() in ('more', 'must', 'does', 'will', 'should'):
        什麼 = ''
    if 樣 == '回本' and _有('賣', 文):
        樣 = '賣到回本'
    return [語.行('求一樣', 樣, 什麼, '還要' if m and (m['還'] or m['什'].lower() == 'more') else '')]

def _往下(段: str) -> bool:
    import 文法部件
    import 詞形
    向們 = {文法部件.動向(原) for w in re.findall('[a-z]+', 段.lower()) if (原 := 詞形.動詞原形(w)) and 原 not in ('have', 'be', 'cost', 'charge')}
    return ('失' in 向們 or bool(_有('往下', 段))) and '得' not in 向們

def 讀(句: str, 底=None) -> list:
    import 買進賣出
    import 拔問
    import 先算再問
    import 螺旋語 as 語
    文, 找 = (' '.join(先算再問.句們(句)), 買進賣出.數在哪(句, 底))
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        return _求(句)
    原字們 = {w for k in ('數', '字', '詞') for d in 語.取欄(底 or [], k) for w in d['原字'].lower().split()}
    文 = re.sub('(?<![\\w.$/])1(?= [a-z])', 'one', 文) if 'one' in 原字們 else 文
    if not re.search('\\d', 文):
        return []
    if re.search('%|\\bpercent\\b', 文) or _有('不碰', 文):
        return [語.行('不懂', 我, '有幾成、前幾個不算那種，不歸這裡', '')]
    文 = re.sub('\\b[A-Z]-(?=[a-z])', '', 文)
    if (行 := (_換便宜(文, 找) or _賣(文, 找))):
        return 行
    出, 找 = ([], 買進賣出.數在哪(句, 底))
    if len(re.findall('\\d+', 文)) == 1 and 'two' in 原字們 and (not re.search(_錢字, 文)) and (not _有('有', 文)):
        return []
    for k, 半 in enumerate(re.split('(?:,|;)? ?\\b(?:and|while|but|whereas) (?=(?:[Aa]nother|the (?:other|second)|[A-Z][a-z]+) [A-Za-z])|; |(?<=\\d dollars) or (?=(?:a (?:flat )?fee of )?\\$?\\d)', re.sub('(?i)\\beither (?=.* or )', '', 文))):
        行 = _一邊(半[:1].upper() + 半[1:], k, 名們(底), 找)
        if not 行:
            return [語.行('不懂', 我, '有一個數看不出是起頭還是每次', '')]
        出 += 行
    return 出

def _換便宜(文: str, 找) -> list:
    import 螺旋語 as 語
    from 基本.查 import 字式
    們 = list(_數.finditer(文))
    if len(們) != 3 or not all((m['甲'] or m['乙'] for m in 們)) or (not _有('本錢', 文[:們[0].start()])) or (not re.fullmatch(f"(?i).*\\b[a-z]+(?: down)? (?:the (?:cost|price|fare) of )?{字式('每一個')} [a-z]+(?: (?:cost|price|fare))? from ", 文[們[0].end():們[1].start()])) or (文[們[1].end():們[2].start()].strip() != 'to'):
        return []
    本, 高, 低 = (m['甲'] or m['乙'] for m in 們)
    if F(高) <= F(低):
        return []
    return [語.行('本錢', 本, *找(本)), 語.行('一個', '賣', 高, '', *找(高)), 語.行('一個', '做', 低, '', *找(低))]

def _賣(文: str, 找) -> list:
    import 螺旋語 as 語
    出 = []
    for m in _數.finditer(文):
        前, 後, 錢 = (文[:m.start()], 文[m.end():], m['甲'] or m['乙'])
        前段 = re.split('(?i)[,;]| and | but ', 前)[-1]
        一次 = _每(文[:m.start()], 文[m.start():], m)
        每 = 一次 if _有('賣', 前段) else None
        每 = 每 or re.search(f"(?i)\\b{字表()['賣']} (?:each|every|one|an?|the) [a-z]+(?: [a-z]+)? (?:for|at) $", 前)
        每 = 每 or re.match('(?i) (?:each|apiece|per [a-z]+|a piece)\\b', 後) or re.match('(?i)(?:each|every|one|an?) [a-z]+(?: [a-z]+)? (?:costs?|sells?|is sold|is priced|takes?)\\b', 文)
        if not 錢:
            if _有('賣了', 前段) and re.match('(?i)(?: [a-z]+)?(?: so far| already)?[.,]?$', 後):
                出.append(語.行('賣了', m['丙'], *找(m['丙'])))
                continue
            return []
        if 每 and (_有('賣', 前段) or re.match(f"(?i)[^.,;]*?\\b{字表()['門票']}\\b", 前段)):
            出.append(語.行('一個', '賣', 錢, '', *找(錢)))
        elif (每 or 一次) and (_有('做', 後[:24]) or _有('做', 前段) or (_有('賣', 文[m.end():]) and (re.search('(?i)\\bcosts? $', 前段) or _有('本錢', 前)))):
            出.append(語.行('一個', '做', 錢, '', *找(錢)))
        elif not 每 and (_有('本錢', 前段) or _有('本錢在後', 後[:40])) and (not 一次):
            出.append(語.行('本錢', 錢, *找(錢)))
        else:
            return []
    return 出

def _一邊(半: str, k: int, 名們: list, 找) -> list:
    import 螺旋語 as 語
    出, 誰 = ([], _誰(半, 名們))
    if (m := re.search('(?i)\\b(?<!no )(?<!without )(?:an?|the|some) (?:[a-z-]+ )?(?:fee|deposit|charge)\\b(?! of (?:\\$|\\d))', 半)):
        return []
    們 = list(_數.finditer(半))
    切 = [0, *(m.end() for m in 們[:-1]), len(半)]
    for i, m in enumerate(們):
        前, 寫 = (半[切[i]:m.start()], m['甲'] or m['乙'] or m['丙'])
        尾 = 半[m.start():們[i + 1].start() if i + 1 < len(們) else len(半)]
        每 = _每(半[:m.start()] if i == 0 else '', 尾, m)
        下 = bool(not _有('收錢', 半) and (not re.search('(?i)\\bfor ?$', 前)) and _往下(re.split('(?i)[,;]| and | but ', 前)[-1] + ' ' + re.split('(?i)[,;]| and | but ', 尾)[0]))
        出.append(語.行('一邊', '每' if 每 else '起', ('-' if 下 and 每 else '') + 寫, 每, str(k), 誰, *找(寫)))
        if 下 and (not 每):
            if not (m['甲'] or m['乙']) or not _有('本錢', 前):
                return []
            出[-1] = 語.行('本錢', 寫, *找(寫))
        if (m['甲'] or m['乙']) and 語.種類(出[-1]) == '一邊':
            出.append(語.行('是錢', 語.拆(出[-1])[1]['位']))
        出 += [語.行('收進來', 語.拆(出[-1])[1]['位'])] if _有('收', re.split('(?i)[,;]| and | but ', 前)[-1]) else []
    if len(們) > 2 and (not any((語.拆(x)[1]['格'] == '起' for x in 出))):
        return []
    return 出

def _每(頭: str, 尾: str, m) -> str:
    from 基本.查 import 字式
    from . import 固定加每次
    if (後 := (re.match(f"(?i)(?:(?! and | but )[^,;.$\\d])*?(?: ?/ ?|\\b(?:per|for each|for every|{字式('每一個')}|every) )([a-z]+)\\b", 尾[m.end() - m.start():]) or re.match('(?i)(?: (?!for\\b|on\\b|to\\b)[a-z]+)? an? ([a-z]+)\\b', 尾[m.end() - m.start():]))):
        return 固定加每次._單(後[1])
    頭 = re.search(f"(?i)\\b(?:{字式('每一個')}|a single) ([a-z]+) [^,;]*$", 頭)
    return 固定加每次._單(頭[1]) if 頭 else ''

class _不會(ValueError):
    pass

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    求 = 語.取欄(行們, '求一樣')[0]
    try:
        次 = next((F(d['幾']) for d in 語.取欄(行們, '第幾次')), None)
        值, 怎 = _回本(*(語.取欄(行們, k) for k in ('本錢', '一個', '賣了', '一邊')), 求, {d['位'] for d in 語.取欄(行們, '收進來')}, {d['位'] for d in 語.取欄(行們, '是錢')}) if 求['問'].endswith('回本') else _一樣([*語.取欄(行們, '一邊'), *({**d, '格': '起', '每什麼': '', '邊': '0', '誰': ''} for d in 語.取欄(行們, '本錢'))], 求, 次) if not (語.取(行們, '一個') or 語.取(行們, '賣了')) else _錯('說的是賣東西，問的是兩邊一樣')
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求一樣', str(值), 怎, 我)]

def _錯(因: str):
    raise _不會(因)

def _回本(本們, 個們, 了們, 邊們, 求, 收們=(), 錢們=()) -> tuple:
    if any((d['位'] not in 錢們 for d in 邊們)):
        _錯('有一個數不是錢')
    賣, 做 = ([F(d['多少']) for d in 個們 if d['格'] == x] for x in ('賣', '做'))
    if (求['問'] == '賣到回本' or 收們 or 個們) and 邊們:
        if any((d['格'] == '起' and d['位'] in 收們 for d in 邊們)):
            _錯('有一筆錢看不出是賣的、做的，還是本錢')
        做, 賣 = (做 + [abs(F(d['多少'])) for d in 邊們 if d['格'] == '每' and d['位'] not in 收們], 賣 + [F(d['多少']) for d in 邊們 if d['位'] in 收們])
        本 = [F(d['多少']) for d in 本們] + [F(d['多少']) for d in 邊們 if d['格'] == '起']
    elif 邊們 and (not 個們):
        起, 每 = ([F(d['多少']) for d in 邊們 if d['格'] == x] for x in ('起', '每'))
        本, 賣 = ([F(d['多少']) for d in 本們] + 起, 每)
    else:
        本 = [F(d['多少']) for d in 本們]
    if not 本 or len(賣) != 1 or len(做) > 1 or (len(了們) > 1):
        _錯('本錢、一個賣多少，沒有剛好說清楚')
    賺, 全 = (賣[0] - sum(做), sum(本))
    if 賺 <= 0:
        _錯('賣一個沒有賺，永遠回不了本')
    n = 全 / 賺
    n = F(-(-n.numerator // n.denominator))
    if bool(了們) != (求['還要'] == '還要'):
        _錯('已經賣了幾個、還要幾個，兩邊對不起來')
    n -= F(了們[0]['幾']) if 了們 else 0
    return (n, f"{全} ÷ ({賣[0]}{''.join((f' − {x}' for x in 做))})") if n > 0 else _錯('已經回本了')

def _一樣(行們, 求, 次=None) -> tuple:
    import 單位換算
    邊們, 名到 = ([], {})
    for d in 行們:
        句 = d['位'].rpartition('@')[2]
        鍵 = 名到.get(d['誰']) if d['誰'] and d['誰'] != '接' else 邊們[-1]['鍵'] if d['誰'] == '接' and 邊們 else None
        鍵 = 鍵 or (句, d['邊'])
        if d['誰'] and d['誰'] != '接':
            名到[d['誰']] = 鍵
        邊 = next((x for x in 邊們 if x['鍵'] == 鍵), None)
        if not 邊:
            邊 = {'鍵': 鍵, '行': []}
            邊們.append(邊)
        邊['行'].append(d)
    if len(邊們) != 2:
        _錯(f'要剛好兩邊，這裡有 {len(邊們)} 邊')
    單們 = {d['每什麼'] for d in 行們 if d['格'] == '每'}
    單 = 求['什麼'] if 求['什麼'] in 單們 else next(iter(單們)) if len(單們) == 1 and (not 求['什麼']) else _錯(f"每 {求['什麼']} 多多少，沒說")
    線 = []
    for 邊 in 邊們:
        每 = [F(d['多少']) for d in 邊['行'] if d['格'] == '每' and d['每什麼'] == 單]
        起 = [F(d['多少']) for d in 邊['行'] if d['格'] == '起' or d['每什麼'] != 單]
        if len(每) > 1 or len(起) > 1 or (not 每 and (not 起)):
            _錯('有一邊說的不是一筆起頭加每次一樣多')
        線.append((sum(起, F(0)), sum(每, F(0))))
    (甲起, 甲每), (乙起, 乙每) = 線
    if 次 is not None:
        差 = 甲起 + 甲每 * 次 - 乙起 - 乙每 * 次
        向, _, 問誰 = 求['還要'].partition(' ')
        if 問誰 in 名到 and (差 > 0) != ((名到[問誰] == 邊們[0]['鍵']) == (向 == 'more')):
            _錯('跟問的相反')
        差 = abs(差)
        return (差, f'{次} 次的時候差') if 差 else _錯('那時候一樣多')
    if 甲每 == 乙每:
        _錯('兩邊每次一樣多，差的一直是那麼多')
    n = (乙起 - 甲起) / (甲每 - 乙每)
    if 求['問'] == '開始便宜':
        if n < 0 or (甲每 < 乙每) != (求['還要'] == 'first'):
            _錯('問的那邊不是後來才比較便宜')
        return (F(n.numerator // n.denominator + 1), f'({乙起} − {甲起}) ÷ ({甲每} − {乙每})，再多一次')
    if n <= 0 or min(甲起 + 甲每 * n, 乙起 + 乙每 * n) < 0:
        _錯('越差越多，不會一樣')
    if n.denominator != 1 and (not ((u := 單位換算.單位(單)) and (not any((d['誰'] and d['多少'].startswith('-') for d in 行們))) and u)):
        _錯('算出來不是整個的')
    return (n, f'({乙起} − {甲起}) ÷ ({甲每} − {乙每})')

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
