# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from fractions import Fraction as F
from functools import lru_cache
import 題文正規
from 基本.查 import 字式
我 = '分段價'
_錢 = re.compile('\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?)[- ](?:dollars?|bucks)\\b|(?P<分>\\d+(?:\\.\\d+)?) cents?\\b')
_每 = re.compile('(?i)^ ?(?:each|apiece|(?:per|an?|for (?:each|every)|each|every) [a-z]+)\\b')
_數 = re.compile('(?<![\\w.$])\\d+(?:\\.\\d+)?(?![\\w%]|\\.\\d)')

@lru_cache(None)
def 字表() -> dict:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '分段價.json'), encoding='utf-8') as f:
        return {k: re.compile('(?i)\\b(?:' + '|'.join(v) + ')') for k, v in json.load(f).items() if k != '說明'}

def _錢的(m) -> str:
    return m['甲'] or m['乙'] or m['分'] + '分'

def _幾元(值: str, 都分: bool) -> F:
    return F(值.removesuffix('分')) / (100 if 值.endswith('分') and (not 都分) else 1)

def _格們(文: str) -> list:
    有價 = lambda s: _錢.search(s) or 字表()['幾倍價'].search(s)
    塊, 位 = ([[0, '']], 0)
    for x in re.split('(?i)(,? (?:and(?! a half)|but|while|or) |, )', 文):
        if re.fullmatch('(?i),? (?:and|but|while|or) |, ', x) and 有價(塊[-1][1]):
            塊.append([位 + len(x), ''])
        else:
            塊[-1][1] += x
        位 += len(x)
    合 = []
    for 起, 段 in 塊:
        if 合 and (not 有價(段)):
            合[-1][1] = 文[合[-1][0]:起 + len(段)]
        else:
            合.append([起, 段])
    出 = []
    for 起, 段 in 合:
        們 = list(_錢.finditer(段))
        if len(們) > 1:
            return []
        出 += [(起, m, bool(_每.match(段[m.end():])), 段) for m in 們] or [(起, None, True, 段)] * bool(字表()['幾倍價'].search(段))
    return 出

def _條件(段: str):
    表 = 字表()
    for 格, 補 in (('不到', (None, -1)), ('至多', (None, 0)), ('至少', (0, None)), ('超過', (1, None))):
        if (m := 表[格].search(段)):
            k = next((i for i, x in enumerate(m.groups(), 1) if x))
            n = int(m[k])
            return (n + 補[0], None, m, k) if 補[0] is not None else (0, n + 補[1], m, k)
    return None

def 看幾個定價(題: str) -> bool:
    import 先算再問 as 先
    import 螺旋語 as 語
    句們 = 先.句們(題)[:-1]
    if not any((_條件(x) for x in 句們)) or not any((_錢.search(x) for x in 句們)):
        return False
    段們 = {d['哪段'] for x in 句們 for d in 語.取欄(讀(x), '段價')}
    return '全' in 段們 or ('頭' in 段們 and bool(段們 & {'後', '接'}))

def _幾倍(字: str) -> F:
    import 數詞
    頭 = 字.lower().split()[0]
    return F(3, 2) if 頭 == 'time' else F(頭) if 頭[0].isdigit() else F(數詞.倍數詞[頭])
from 詞形 import 單 as _單

def 讀(句: str, 底=None) -> list:
    import 螺旋語 as 語
    import 先算再問
    import 單位換算
    import 大類小類
    from 概念 import 價錢是誰的
    表 = 字表()
    原 = re.sub('(?i)\\bbuy-([a-z\\d]+)-get-([a-z\\d]+)-free\\b', 'buy \\1 get \\2 free', 句)
    原 = re.sub('(?i),? (?:and )?the (?:offer|deal|discount) applies once (?:per|for each|for every) (?:complete |full )?(?:group|set) of [a-z\\d]+', '', 原)
    原 = re.sub('(?i)\\bbuy ([a-z\\d]+ [a-z]+) (at (?:\\$ ?[\\d.]+|[\\d.]+ dollars) each),? and get\\b', '\\2, buy \\1 and get', 原)
    文 = ' '.join(先算再問.句們(原))
    文 = 表['送反'].sub('buy \\2 get \\1 free', 文)
    找 = _找位(句, 底)

    def 是什麼(位們) -> str:
        return 價錢是誰的.幾個什麼(底, int(位們.split()[0])) if 位們 else ''
    出, 用掉 = ([], [])
    if 表['前幾個'].search(文):
        文 = re.sub('(?i)\\b(?:nothing|no (?:charge|fee|money))\\b', '$0', 文)
        文 = re.sub('(?i)(\\bfirst (?:\\d+ )?[a-z]+(?: (?:is|are))?) (?:for )?free\\b(?: of charge)?', '\\1 $0', 文)
    import 拔問
    問 = 句.rstrip().endswith('?') or 拔問.是問(句)
    if 問 and 表['問能拿幾個'].search(文):
        付 = re.search('(?i)\\b(?:for|with|paying for) (?:only )?(?:\\$ ?(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars|(\\d+) [a-z]+)\\??$', 文.strip())
        return [語.行('段付', '個' if 付[3] else '錢', 付[1] or 付[2] or 付[3]), 語.行('求段價', '拿幾個', '', '')] if 付 else []
    if 問:
        if not 表['問共'].search(文) or 表['不問'].search(文) or re.search('(?i)%|\\bpercent|\\bhalf\\b', 文):
            return []
        出.append(語.行('求段價', '分' if re.search('(?i)\\bcents\\b', 文) else '元' if re.search('(?i)\\bdollars?\\b', 文) else '', '', ''))
    if (m := (None if 問 else 表['送'].search(文))):
        買, 送 = [x for x in m.groups() if x][:2]
        什麼 = re.match('(?i)[a-z ]+\\d+ (?!get\\b|and\\b)([a-z]+)', m[0])
        出.append(語.行('段送', 買, 送, *找(買, 送)))
        出 += [語.行('段送物', _單(什麼[1]), '', '')] if 什麼 else []
        用掉.append(m.span())
        文 = 文[:m.start()] + ' ' * (m.end() - m.start()) + 文[m.end():]
    if (m := (None if 問 else 表['免費幾個'].search(文))):
        出.append(語.行('段送', '', m[1], *找(m[1])))
        用掉.append(m.span())
        文 = 文[:m.start()] + ' ' * (m.end() - m.start()) + 文[m.end():]
    for 起, 錢, 每, 段 in [] if 問 else _格們(文):
        行, 錯 = _一格(段, 錢, 每)
        if 錯:
            return [語.行('不懂', 我, 錯, '')]
        值, 每個, 哪段, 下, 上, 單, 數們, 區們 = 行
        位們 = 找(*數們)
        if 錢 and 哪段 in '平全':
            每什麼 = re.match('(?i) ?(?:per|an?|for (?:each|every)) ([a-z]+)\\b', 段[錢.end():])
            單 = _單(每什麼[1]) if 每什麼 else 價錢是誰的.誰的價(底, int(位們[1].split()[0])) if 位們[1] else ''
        出.append(語.行('段價', 值, 每個, 哪段, 下, 上, 單, *位們))
        if 錢 and 哪段 in '頭後' and (論 := re.match(f"(?i) ?(?:an?|(?:for )?{字式('每一個')}) ([a-z]+)\\b", 段[錢.end():])) and (not 表['再多的'].match(段[錢.end():].lstrip())) and 大類小類.屬於(_單(論[1]), 'period') and (_單(論[1]) != 單):
            出.append(語.行('段期', 哪段, _單(論[1])))
        用掉 += [(起 + a, 起 + b) for a, b in 區們]
    for m in _數.finditer(文):
        if any((a <= m.start() < b for a, b in 用掉)) or _錢.match(文, m.start()):
            continue
        if (錢 := next((x for x in _錢.finditer(文) if x.start() <= m.start() < x.end()), None)):
            return [語.行('不懂', 我, f'{錢[0]} 是哪一段的價錢，看不出來', '')]
        尾 = re.match('[- ]([A-Za-z]+)', 文[m.end():])
        寫的 = _單(尾[1]) if 尾 and 尾[1] not in ('in', 'at', 'for', 'of', 'if', 'cost', 'costs') else ''
        位們 = 找(m[0])
        多或量 = 寫的 and (尾[0][0] == '-' or 寫的 != 尾[1].lower() or 單位換算.單位(寫的))
        出.append(語.行('段數', m[0], 寫的 if not 寫的 or 尾[0][0] == '-' or 寫的 == 'pair' else 是什麼(位們[1]) or (寫的 if 多或量 else ''), *位們))
    if not 問 and re.search('(?i)%|\\bpercent\\b|\\bhalf\\b(?<!and a half)', re.sub('(?i)time and a half', '', 文)) and 出:
        return [語.行('不懂', 我, '幾成那些，這裡不管', '')]
    return 出

def _找位(句: str, 底):
    import 買進賣出
    一個 = 買進賣出.數在哪(句, 底)

    def 找(*數們) -> tuple:
        們 = [x for x in map(一個, 數們) if x[0]]
        return (' '.join((x[0].replace(' ', '') for x in 們)), ' '.join((x[1] for x in 們)))
    return 找

def _一格(段: str, 錢, 每: bool) -> tuple:
    import 大類小類
    表 = 字表()
    倍 = '' if 錢 else 表['幾倍價'].search(段)
    值 = _錢的(錢) if 錢 else f'{_幾倍(倍[1])}倍'
    數們, 區們 = ([錢['甲'] or 錢['乙'] or 錢['分']] if 錢 else [], [錢.span()] if 錢 else [倍.span()])
    論 = re.match(f"(?i) ?(?:an?|(?:for )?{字式('每一個')}) ([a-z]+)\\b", 段[錢.end():]) if 錢 else None
    寫 = '每' if 每 else '整'
    整的 = lambda 單: '整' if 論 and 單 and (_單(論[1]) != 單) and 大類小類.屬於(_單(論[1]), 'period') else 寫

    def 有(m, k):
        數們.append(m[k])
        區們.append(m.span(k))
        return m[k]
    後 = 表['再多的'].search(段)
    if (m := 表['前幾個'].search(段)) and (not (後 and 後.start() <= m.start() < 後.end())):
        頭 = 有(m, 1) if m[1] else '1'
        單 = _單(m[2] or m[3] or '')
        return ((值, 整的(單), '頭', '', 頭, 單, 數們, 區們), '')
    if (m := 表['接著幾個'].search(段)):
        return ((值, 寫, '接', '', 有(m, 1), _單(m[2]), 數們, 區們), '')
    if 後:
        幾 = _數.search(後[0]) or re.search('\\d+(?=st\\b|nd\\b|rd\\b|th\\b)', 後[0])
        for m in re.finditer('\\d+(?=st\\b|nd\\b|rd\\b|th\\b)', 後[0]):
            數們.append(m[0])
            區們.append((後.start() + m.start(), 後.start() + m.end()))
        for m in _數.finditer(段, 後.start(), 後.end()):
            有(re.compile('(\\d+)').match(段, m.start()), 1)
        if (滿 := 表['不滿一個也算'].search(段)):
            區們.append(滿.span())
        return ((值, '進' if 滿 else '每', '後', 幾[0] if 幾 else '', '', '', 數們, 區們), '')
    if (m := 表['包含'].search(段)):
        return ((值, '整', '頭', '', 有(m, 1), _單(m[2]), 數們, 區們), '')
    if (條 := _條件(段)):
        下, 上, m, k = 條
        有(m, k)
        if 表['看整筆'].search(段) or re.search('(?i)\\bor (?:more|fewer|less)\\b|\\b(?:fewer|less) than\\b|\\bat least\\b', 段):
            return ((值, 寫, '全', str(下), '' if 上 is None else str(上), '', 數們, 區們), '')
        if not 下:
            單 = _單((re.match(' ([a-z]+)', 段[m.end(k):]) or ['', ''])[1])
            return ((值, 整的(單), '頭', '', str(上), 單, 數們, 區們), '')
        return ((值, '每', '後', str(下 - 1), '', '', 數們, 區們), '')
    from 概念 import 收費
    if 錢 and (not 每) and re.match(f"(?i) ?(?:flat |fixed )?(?:[a-z]+ )?{收費.字表()['費']}\\b", 段[錢.end():]):
        return ((值, '整', '底', '', '', '', 數們, 區們), '')
    return ((值, 寫, '平', '', '', '', 數們, 區們), '')

class _不會(ValueError):

    def __init__(self, 因, 沒說=False):
        super().__init__(因)
        self.沒說 = 沒說

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    價們, 問 = (語.取欄(行們, '段價'), 語.取欄(行們, '求段價')[0]['問'])
    if 問 == '拿幾個':
        try:
            值, 怎 = _拿幾個(價們, *(語.取欄(行們, k) for k in ('段送', '段付')))
        except _不會 as e:
            return [語.行('不懂', 我, str(e), '')]
        return [語.行('補好', '求段價', str(值), 怎, 我)]
    try:
        行們, 期數 = _幾期(行們)
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    都分 = 問 != '元' and all((d['值'].endswith('分') or d['值'].endswith('倍') for d in 價們))
    try:
        值, 怎 = _算([{**d, '值': d['值'] if d['值'].endswith('倍') else str(_幾元(d['值'], 都分))} for d in 價們], *(語.取欄(行們, k) for k in ('段送', '段數', '段送物')))
    except _不會 as e:
        return [語.行('不懂', 我, f'題目沒說：{e}' if e.沒說 else str(e), '')]
    if 問 == '分' and (not 都分):
        值 *= 100
    return [語.行('補好', '求段價', str(值 * 期數), f'({怎})×{期數}' if 期數 != 1 else 怎, 我)]

def _幾期(行們: list) -> tuple:
    import 螺旋語 as 語
    價們 = 語.取欄(行們, '段價')
    單們 = {d['單'] for d in 價們 if d['哪段'] == '頭'}
    期們 = {d['哪段']: d['什麼'] for d in 語.取欄(行們, '段期') if d['什麼'] not in 單們}
    if not 期們:
        return (行們, 1)
    if len({*期們.values()}) > 1:
        raise _不會('兩段算錢的日子不一樣')
    期 = next(iter(期們.values()))
    是期 = lambda x: 語.種類(x) == '段數' and 語.拆(x)[1]['單'] == 期
    數 = [F(語.拆(x)[1]['幾個']) for x in 行們 if 是期(x)]
    if len(數) > 1 or (數 and 數[0] != 1 and any((d['哪段'] not in 期們 for d in 價們))):
        raise _不會(f'幾個 {期}，哪幾筆每 {期} 都要付，看不出來')
    return ([x for x in 行們 if not 是期(x)], 數[0] if 數 else 1)

def _拿幾個(價們: list, 送們: list, 付們: list) -> tuple:
    if len(送們) != 1 or not 送們[0]['買'] or len(付們) != 1:
        raise _不會('買幾送幾、付多少，沒有剛好說清楚')
    付 = F(付們[0]['多少'])
    if 付們[0]['錢或個'] == '錢':
        if len(價們) != 1 or 價們[0]['哪段'] != '平':
            raise _不會('一個多少錢，沒說清楚')
        付 = 付 // _幾元(價們[0]['值'], False)
    買, 送 = (int(送們[0]['買']), int(送們[0]['送']))
    return (付 + 付 // 買 * 送, f'付 {付} 個，每 {買} 個送 {送} 個')

def _算(價們: list, 送們: list, 數們: list, 物們: list=()) -> tuple:
    from 概念.價錢是誰的 import 同一樣
    段 = {k: [d for d in 價們 if d['哪段'] == k] for k in '頭接後全平底'}
    只頭 = len(段['頭']) == len(價們) - len(段['底']) == len(數們) == 1 and 段['頭'][0]['單'] and (段['頭'][0]['單'].split()[0] in 數們[0]['單'].split())
    if not 送們 and (not 段['全']) and (not 只頭) and (not (段['頭'] and (段['後'] or 段['接']))):
        raise _不會('沒有說分段，不歸這裡')
    if not 送們 and len(數們) == 2 and 段['頭'] and (數們[0]['幾個'] == 段['頭'][0]['上']) and (not 數們[0]['單'] or 數們[0]['位'].rpartition('@')[2] == 段['頭'][0]['位'].rpartition('@')[2]):
        數們 = 數們[1:]
    if not 數們 and 段['頭'] and 段['接'] and (not 段['後']):
        數們 = [{'幾個': str(sum((F(d['上']) for d in (段['頭'][0], *段['接'])))), '單': ''}]
    if len(數們) > 1 or len(送們) > 1:
        raise _不會('個數說了不只一個，看不出是哪一個')
    單們 = sorted({d['單'] for d in (*價們, *物們, *數們) if d['單']})
    一樣 = 同一樣 if 送們 or 段['平'] or 段['全'] else lambda a, b: set(a.split()) <= set(b.split()) or set(b.split()) <= set(a.split())
    if not all((一樣(a, b) for a in 單們 for b in 單們)):
        raise _不會(f"說的不是同一種東西：{'、'.join(單們)}")
    n = F(數們[0]['幾個']) if 數們 else None
    if 送們:
        if 段['平'] != 價們 or len(價們) > 1:
            raise _不會('送的時候價錢不只一種')
        if not 價們:
            raise _不會('沒說一個多少錢', True)
        if n is None:
            raise _不會('沒說拿幾個', True)
        if not 送們[0]['買']:
            if 價們[0]['每'] != '每' or n <= F(送們[0]['送']):
                raise _不會('送的比拿的還多，或價錢不是一個的')
            return ((n - F(送們[0]['送'])) * F(價們[0]['值']), f"付 {n - F(送們[0]['送'])} 個 × {價們[0]['值']}")
        買, 送 = (int(送們[0]['買']), int(送們[0]['送']))
        if 買 < 1 or 送 < 1 or n.denominator != 1:
            raise _不會('買幾個送幾個，數不對')
        組, 零 = divmod(int(n), 買 + 送)
        if 零 > 買:
            raise _不會('最後那幾個是買的還是送的，說不準')
        付 = 組 * 買 + 零
        return (付 * F(價們[0]['值']), f"付 {付} 個 × {價們[0]['值']}")
    if n is None:
        raise _不會('沒說一共幾個', not 段['接'])
    if 段['全']:
        return _看整筆(段, n)
    if len(段['頭']) != 1 or len(段['後']) > 1 or 段['平']:
        raise _不會('哪一段一個多少，說得不清楚')
    頭 = 段['頭'][0]
    共, 到, 式 = (sum((F(d['值']) for d in 段['底']), F(0)), F(0), [d['值'] for d in 段['底']])
    for d in (頭, *段['接']):
        多 = min(max(n - 到, F(0)), F(d['上']))
        到 += F(d['上'])
        if d['每'] == '整' and (d is 頭 or 頭['每'] == '整'):
            共 += F(d['值']) if 多 else 0
            式 += [d['值']] if 多 else []
        elif 多:
            共 += 多 * F(d['值'])
            式.append(f"{多}×{d['值']}")
    剩 = n - 到
    if 剩 > 0:
        if not 段['後']:
            raise _不會(f'超過 {到} 以後一個多少，沒說', True)
        後 = 段['後'][0]
        if 後['下'] and F(後['下']) != 到:
            raise _不會('兩段接不起來')
        值 = F(後['值'][:-1]) * F(頭['值']) if 後['值'].endswith('倍') else F(後['值'])
        if 後['每'] == '進':
            剩 = F(-(-剩 // 1))
        elif 剩.denominator != 1 and 頭['每'] == '整':
            raise _不會('不滿一個的怎麼算，沒說', True)
        共 += 剩 * 值
        式.append(f'{剩}×{值}')
    return (共, '＋'.join(式))

def _看整筆(段: dict, n: F) -> tuple:
    if 段['頭'] or 段['接'] or 段['後'] or (len(段['平']) > 1):
        raise _不會('哪一段一個多少，說得不清楚')
    中 = [d for d in 段['全'] if int(d['下']) <= n <= (int(d['上']) if d['上'] else 10 ** 9)] or 段['平']
    if len(中) != 1:
        raise _不會(f'買 {n} 個算哪一種價錢，沒說', True)
    if 中[0]['每'] != '每':
        raise _不會('是一個的價錢還是整筆的，看不出來')
    return (n * F(中[0]['值']), f"{n}×{中[0]['值']}")

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
