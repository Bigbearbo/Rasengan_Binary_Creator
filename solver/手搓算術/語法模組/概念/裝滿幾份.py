# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 詞形

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字表()[項]}', 文)

def 換問(題: str) -> str:
    for 樣, 換 in 字表()['換問']:
        題 = re.sub(f'(?i){樣}', 換, 題)
    return 題

def 幾個一組(題: str) -> str:
    return re.sub('\\b(The [a-z]+|They|The rest|The others) (?:form|formed|make up|line up in|stand in) ((?:equal )?(?:teams|groups|lines|rows|circles)) of (?=\\d)', '\\1 are split into \\2 of ', 題)

def 問的沒提過(題: str) -> bool:
    import 文法部件
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.match('(?i)how many ([a-z]+) (?:are|were|will|does|do|did|must|should)\\b.*\\b(?:need|needed|required|buy)\\b', 問)
    if not m or ' if ' in 問 or (not {'食物', '動物'} & {*文法部件.型別(詞形.幹(m[1]) or m[1])}):
        return False
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    return 幹(m[1]) not in {幹(w) for w in ' '.join(身).replace('.', ' ').replace(',', ' ').split()}

def 料不合(題: str) -> bool:
    import 基本
    import 螺旋語 as 語
    import 題文正規
    句們 = 題文正規.切句(題)
    詞 = [{d['原形']: d['原字'] for d in 語.取欄(基本.讀(句), '詞')} for 句 in 句們]
    料 = {原 for 句, 們 in zip(句們[1:], 詞[1:]) for 原, 字 in 們.items() if re.search(f'(?i)\\b(?:meters?|feet|foot|inch(?:es)?|yards?|centimeters?|cm) of {re.escape(字)}\\b', 句)}
    return len(句們) == 3 and bool(料 - {*詞[0]})

def 不算剩的(題: str) -> str:
    return re.sub(f"(?i){字表()['不算剩的']}", '', 題) if re.search('(?i)\\b(?:full|filled|complete)\\b', 題) else 題

def 幾個一盒(題: str) -> str:
    import 詞形通用
    return re.sub(f"(?i){字表()['幾個一盒']}", lambda m: f"{m[1]} in {詞形通用.生(m[3], 'n', '複')} of {m[2]}", 題)

def 散的也是(題: str) -> str:
    式 = re.compile(f"(?i){字表()['散的']}")
    其餘 = 式.sub(' ', 題).lower().replace('?', ' ').replace('.', ' ').replace(',', ' ').split()
    們 = 式.findall(題)
    if not 們 or {*字表()['散的字']} & {*其餘} or (not {物.lower() for _, 物 in 們} <= {*其餘}) or _有('散的不動', 題):
        return 題
    return 式.sub('\\1 \\2', 題)

def 問哪個(問句: str) -> str:
    if _有('問缺幾個', 問句) and (not _有('空幾格', 問句)):
        return ''
    for 種 in ('空幾格', '剩幾個', '滿的裡面', '最後一份', '一份幾個', '滿幾份'):
        if _有(種, 問句):
            return 種
    return ''

def _問別種(問句: str, 問物: str, 總們: list, 全: str) -> bool:
    from 常識 import 集合
    from 概念 import 認角色 as 角
    問字 = 問句.lower()
    點 = [any((re.search(f'\\b{re.escape(w)}\\b', 問字) for w in x.串)) for x in 總們 if x.串]
    if len(總們) > 1 and any(點) and (not (all(點) and len(點) == len(總們))):
        return True
    物 = 問物.split()[-1].lower() if 問物 else ''
    return bool(物 and 總們 and all((x.名 and (not 角._同(物, x.名)) for x in 總們))) and (not re.search(f'(?i)\\b{re.escape(物)}', 全)) and (物 not in 字表()['什麼都能叫']) and (not any((集合.屬於(x.名, 物)['值'] for x in 總們)))

def _兩個數(題: str) -> tuple:
    from 概念 import 認角色 as 角
    題 = 換問(題)
    if not 題.isascii() or not 題.rstrip().endswith('?'):
        return (None, '')
    句們, 們, 問 = 角.讀數(題)
    問的 = 問哪個(句們[-1]) if 句們 else ''
    if not 問的 or _有('不碰', re.sub(f"(?i){字表()['可以有']}", ' ', ' '.join(句們))):
        return (None, '')
    值們 = {x.值 for x in 們}
    if 問的 == '空幾格' and len(們) == 3 and (len(值們) == 3):
        認 = [角._是一份(x, 句們[x.句], ' '.join(句們)) for x in 們]
        份 = [x for x, k in zip(們, 認) if k[0] == '一份' and k[1] == max((k[1] for k in 認))]
        if len(份) != 1:
            return (None, '')
        別 = [x for x in 們 if x is not 份[0]]
        物 = [x for x in 別 if 角._同(x.名, 份[0].名)]
        字們 = {詞形.幹(w) or w for w in (w.strip('.,;?') for w in 句們[份[0].句].lower().split())}
        器 = [x for x in 別 if x not in 物 and x.型 not in ('時間', '錢', '長度') and (x.名 in 字們)]
        if len(器) != 1 or len(物) != 1:
            return (None, '')
        空 = 器[0].值 * 份[0].值 - 物[0].值
        return (str(空), f'裝得下 {器[0].值 * 份[0].值}，放了 {物[0].值}') if 空 >= 0 else (None, '')
    if len(值們) < len(們) and any((x.值 == y.值 and x.名 and y.名 and (not 角._同(x.名, y.名)) for i, x in enumerate(們) for y in 們[:i])):
        return (None, '')
    if len(值們) != 2 or not (得 := 角._總和份(句們, 們, 可以不夠=問的 == '滿的裡面')):
        return (None, '')
    總, 份, 種 = 得
    if 種 == '幾份':
        return (str(總 // 份), f'{總} 平分成 {份} 份') if 問的 == '一份幾個' and 總 % 份 == 0 else (None, '')
    if 問[0] and any((角._同(問[0], x.名) for x in 們)) and (問的 == '滿幾份') or 問的 == '一份幾個':
        return (None, '')
    if 問的 in ('剩幾個', '滿的裡面', '最後一份') and any((x.值 == 份 and _有('一直在走', 句們[x.句]) for x in 們)):
        return (None, '')
    if 問的 in ('剩幾個', '滿的裡面', '最後一份') and _都不同種(問[0], 們):
        return (None, '')
    滿 = 總 // 份
    if 問的 == '剩幾個' and _問別種(句們[-1], 問[0], [x for x in 們 if x.值 == 總], ' '.join(句們[:-1])):
        return (None, '')
    if 問的 == '空幾格':
        return (str(-(-總 // 份) * 份 - 總), f'要 {-(-總 // 份)} 份，一份 {份}，放了 {總}') if _有('剛好夠裝', ' '.join(句們)) else (None, '')
    if 問的 == '最後一份':
        return (str(總 % 份 or 份), f'裝滿 {滿} 份，剩下的在最後一份') if _有('全部裝', ' '.join(句們)) else (None, '')
    return (str({'滿幾份': 滿, '滿的裡面': 滿 * 份, '剩幾個': 總 % 份}[問的]), f'總共 {總}、一份 {份}，裝滿 {滿} 份')

def 問滿的裡面(題: str) -> bool:
    import 題文正規
    return 題.isascii() and 問哪個(換問((題文正規.切句(題) or [''])[-1])) == '滿的裡面'

def 只數滿的(題: str) -> tuple:
    from 概念 import 認角色 as 角
    import 題文正規
    問句 = (題文正規.切句(題) or [''])[-1]
    return 角.答(題) if 題.isascii() and 問哪個(換問(問句)) == '滿的裡面' else (None, '')

def _都不同種(問的: str, 們: list) -> bool:
    from 單位換算 import 單位
    from 常識 import 集合
    from 概念 import 認角色 as 角
    return bool(問的) and 問的 not in 字表()['通稱'] and (not 單位(問的)) and all((x.名 and (not 角._同(問的, x.名)) and (問的 not in x.串) and (not 集合.屬於(x.名, 問的)['值']) for x in 們))

def _是一份(x, 句: str, 全: str) -> str:
    from 概念 import 認角色 as 角
    前, 後 = (句[:x.起], 句[x.迄:])
    if _有('說幾份在前', 前) or (_有('說幾份在後', 後) and x.型 in ('人', '一群人')) or (x.型 in ('人', '一群人') and _有('一人一樣多', 全) and (not re.search('(?i)\\bof $', 前)) and ('each team' not in 全.lower())):
        return '幾份'
    種, 準 = 角._是一份(x, 句, 全)
    if 種 and 準 >= 3 or _有('說一份在前', 前) or _有('說一份在後', 後):
        return 種 if 種 and 準 >= 3 else '一份'
    return ''

def 分成一份一份(題: str) -> tuple:
    import 基本
    import 螺旋語 as 語
    from 概念 import 認角色 as 角
    題 = 換問(題)
    if not 題.isascii() or not 題.rstrip().endswith('?'):
        return (None, '')
    句們, 們, 問 = 角.讀數(題)
    們 = [x for i, x in enumerate(們) if not (_有('又說一次', 句們[x.句][:x.起]) and any((y.值 == x.值 and y.名 == x.名 for y in 們[:i])))]
    if not 2 <= len(們) <= 3 or any((x.值 <= 0 or x.值.denominator != 1 for x in 們)):
        return (None, '')
    全, 問句 = (' '.join(句們), 句們[-1])
    if (m := re.search('(?i)(?:^|, ?)(?:about |at least |then )?(how (?:many|much)\\b.*)$', 問句)):
        問句 = m[1]
    if _有('分份不碰', 全) or any((x.型 == '錢' for x in 們)) or re.search('\\b[A-Z][a-z]+,? and [A-Z][a-z]+\\b.*\\b(?:each|apiece)\\b', 全) or _有('要超過', 問句) or 角._沒說過([*句們[:-1], re.sub('(?i)\\bhow many (?:more|entire|full|complete|whole|empty|extra) ', 'how many ', 問句)], 問[0], True):
        return (None, '')
    認 = [_是一份(x, 句們[x.句], 全) for x in 們]
    if all(認) and len(們) == 2:
        認 = [k if _有('說一份在前', 句們[x.句][:x.起]) else '' for x, k in zip(們, 認)]
    一堆 = [i for i, x in enumerate(們) if re.search('(?i)\\b(?:into|in) (?:groups|teams|rows|lines|pairs) of $', 句們[x.句][:x.起])]
    if len(一堆) == 1 and all((x.型 in ('人', '一群人') for i, x in enumerate(們) if i != 一堆[0])):
        認 = ['一份' if i == 一堆[0] else '' for i in range(len(們))]
    份們, 總們 = ([x for x, k in zip(們, 認) if k], [x for x, k in zip(們, 認) if not k])
    if len(份們) != 1 or not 總們:
        return (None, '')
    份, 種 = (份們[0], next((k for k in 認 if k)))
    總 = 總們[0].值
    if len(總們) == 2:
        甲, 乙 = 總們
        中 = 句們[甲.句][甲.迄:乙.起] if 甲.句 == 乙.句 else ''
        if _有('少掉的', 句們[乙.句][乙.迄:]) and (not 乙.名 or 角._同(甲.名, 乙.名)):
            總 = 甲.值 - 乙.值
        elif 甲.句 != 乙.句 and 句們[甲.句][:甲.起] == 句們[乙.句][:乙.起] and (甲.名 == 乙.名) and (甲.串 != 乙.串) and ({*份.串} <= {*甲.串} & {*乙.串}):
            總 = 甲.值 + 乙.值
        elif 甲.句 == 乙.句 and (角._同(甲.名, 乙.名) or (甲.型 in ('人', '一群人') and 乙.型 in ('人', '一群人') and re.search('(?i)\\b(?:they|people|students|children|everyone)\\b', ' '.join(句們[甲.句 + 1:])))) and re.fullmatch(' (?:[a-z-]+ ){0,3}[a-z]+,? and ', 中):
            總 = 甲.值 + 乙.值
        else:
            return (None, '')
        問修 = {*re.findall('[a-z]+', re.split('(?i)\\bhow (?:many|much)\\b', 問句)[-1].lower())}
        if 問修 & ({*甲.串} ^ {*乙.串}):
            return (None, '')
    N = 份.值
    from 概念 import 平分
    if 種 == '幾份' and (_有('還有自己', 全) or 平分.自己也分(全)):
        return (None, '')
    if 總 <= N:
        return (None, '')
    from 單位換算 import 單位
    同單位 = bool(單位(份.名 or '')) and 單位(份.名) == 單位(總們[0].名 or '')
    if 種 == '一份' and 份.名 and (not 角._同(份.名, 總們[0].名)) and (not 同單位) and (份.名 not in 總們[0].串):
        return (None, '')
    if 種 == '一份' and _有('問剩', 問句) and any((d['原形'] in ('require', 'need') for d in 語.取欄(基本.讀(句們[份.句]), '動'))) and (not 角._有('裝到不能再裝', ' '.join([*句們[:-1], 問句]))) and (not re.search('(?i)\\b(?:unused|wasted|can|could)\\b', ' '.join([*句們[:-1], 問句]))):
        return (None, '')
    怎 = f"總共 {總}，{('一份 ' + str(N) if 種 == '一份' else '分給 ' + str(N))}"
    if 種 == '一份' and (_有('問剩', 問句) or _有('問缺幾個', 問句) or _有('問最後', 問句)) and _都不同種(問[0], 們):
        return (None, '')
    問東西 = bool(問[0]) and (any((角._同(問[0], x.名) for x in 總們)) or bool(re.match('(?i)how much\\b', 問句)))
    if 種 == '一份' and re.match('(?i)how many (?:trips|loads)\\b', 問句) and re.match('(?i) (?:[a-z]+ ){0,2}(?:at a time|at once|per trip|each trip|in (?:one|a|each) trip)\\b', 句們[份.句][份.迄:]):
        return (str(-(-總 // N)), 怎 + '，要跑幾趟')
    if _有('問缺幾個', 問句):
        return (str(-總 % N), 怎 + '，補到剛好還缺')
    if _有('問最後', 問句) and 種 == '一份':
        return (str(總 % N or N), 怎 + '，最後一份')
    if _有('問剩', 問句) and any((d['原形'] == 'use' for d in 語.取欄(基本.讀(句們[份.句]), '動'))):
        return (None, '')
    if _有('問剩', 問句) and (問東西 or not 問[0]):
        if _問別種(問句, 問[0], 總們, ' '.join(句們[:-1])):
            return (None, '')
        if _有('一直在走', 句們[份.句]) or (種 == '一份' and _有('給出去', 全)):
            return (None, '')
        return (str(總 % N), 怎 + '，剩下')
    if 種 == '幾份':
        可 = 總 % N == 0 or (_有('一樣多個', 全) and (not _有('全給完', 全)) and (總們[0].型 not in ('食物', '度量', '時間', '錢', '液體', '不明', '')))
        一人 = _有('問一人幾個', 問句) and 問東西
        if 一人 and 可 and 總 % N:
            from .分不完 import 餘行
            return (str(F(總, N)), 餘行(總, N))
        return (str(總 // N), 怎 + '，一個人') if 一人 and 可 else (None, f'題目說 {總} 個全部分給 {N}、每份一樣多，可是分不盡' if 一人 and 總 % N and _有('一樣多個', 全) and _有('全給完', 全) else '')
    份的字 = {d['原形'].lower() for d in 語.取欄(基本.讀(句們[份.句]), '詞') if d['位'] and 份.迄 <= int(d['位']) <= 份.迄 + 24}
    if 問東西 or not re.match('(?i)how many\\b', 問句) or (問[0] and 問[0].split()[-1].lower() in 份的字 and (問[0].split()[-1].lower() not in {總們[0].名, *總們[0].串}) and (not re.search(f'(?i)\\b(?:in|on|per|for|at|of) (?:each|every) {re.escape(問[0].split()[-1])}', 句們[份.句]))):
        return (None, '')
    if _有('問裝滿的', 問句) and (not re.search('(?i)\\b(?:must|has to|have to|needs? to|should) [^?]*\\b(?:buy|order|get)\\b', 問句)):
        return (str(總 // N), 怎 + '，裝滿幾份')
    return (str(-(-總 // N)), 怎 + '，要幾份') if _有('問要幾份', 問句) else (None, '')

def _單位不同(題: str) -> bool:
    from 單位換算 import 單位
    from 概念 import 認角色 as 角
    們 = {(單位(x.名) or x).english for x in 角.讀數(換問(題))[1] if 單位(x.名)}
    問 = re.search('(?i)\\bhow many ([a-z]+)', 換問(題))
    return len(們) > 1 or (bool(們) and bool(問) and (單位(問[1]) is not None) and (單位(問[1]).english not in 們))

def 只知道至少(題: str) -> bool:
    import 題文正規
    return bool(_有('只知道至少', ' '.join(題文正規.切句(題)[:-1])))
_名單 = '[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+'
_各人 = (re.compile(f'(?<!\\S)(?P<名>{_名單}) (?:each|both) (?P<動>[a-z]+) (?P<數>\\d+) (?P<物>[a-z]+)(?: [a-z][A-Za-z ]*)?\\.'), re.compile(f'(?<!\\S)Each of (?P<名>{_名單}) (?P<動>[a-z]+) (?P<數>\\d+) (?P<物>[a-z]+)(?: [a-z][A-Za-z ]*)?\\.'), re.compile(f'(?<!\\S)(?P<名>{_名單}) (?P<動>[a-z]+) (?P<數>\\d+) (?P<物>[a-z]+) (?:each|apiece)\\.'), re.compile(f'(?<!\\S)(?P<數>\\d+) (?P<物>[a-z]+) each were (?P<動>[a-z]+) by (?P<名>{_名單})\\.'))
_一人 = re.compile('([A-Z][a-z]+) ([a-z]+) (\\d+) ([a-z]+)\\.')

def 各人合起來(題: str) -> str:
    import 句子成分
    import 文法部件
    import 題文正規
    句們 = 題文正規.切句(題)
    for i, 句 in enumerate(句們[:-1]):
        if (m := next((m for 式 in _各人 if (m := 式.fullmatch(句))), None)):
            名們, 起, 迄, 共 = (re.findall('[A-Z][a-z]+', m['名']), i, i + 1, None)
            共 = len(名們) * int(m['數'])
            動, 物 = (m['動'], m['物'])
        elif (m := _一人.fullmatch(句)):
            組 = [m]
            for 後 in 句們[i + 1:-1]:
                if not (x := _一人.fullmatch(後)) or (x[2], x[4]) != (m[2], m[4]):
                    break
                組.append(x)
            名們, 起, 迄, 共 = ([x[1] for x in 組], i, i + len(組), sum((int(x[3]) for x in 組)))
            動, 物 = (m[2], m[4])
        else:
            continue
        他 = ' '.join([*句們[:起], *句們[迄:]])
        if len(set(名們)) < 2 or len(set(名們)) != len(名們) or (not all((句子成分.是人名(n) for n in 名們))) or any((re.search(f'\\b{n}\\b', 他) for n in 名們)) or re.search('(?i)\\b(?:he|she|his|her|each (?:one|of them))\\b', 他) or any(('人' in 文法部件.型別(w) for w in re.findall('(?i)\\beach ([a-z]+)', 他))):
            return 題
        return ' '.join([*句們[:起], f'They {動} {共} {物}.', *句們[迄:]])
    return 題

def 先合(題: str, 問一題) -> str:
    from 概念 import 認角色 as 角
    題 = re.sub("\\bWhat's\\b", 'What is', 題)
    新 = 各人合起來(題) if 題.isascii() else 題
    return 新 if 新 != 題 and 角.答(新)[0] is not None else ''

def 說全給完(題: str) -> bool:
    return bool(_有('全給完', 題))

def 分不盡(題: str) -> str:
    得 = 分成一份一份(不算剩的(各人合起來(題))) if _有('全給完', 題) else (None, '')
    return 得[1] if 得[0] is None and '分不盡' in 得[1] else ''

def 答(題: str) -> tuple:
    if 只知道至少(題):
        return (None, '')
    題 = 不算剩的(各人合起來(題))
    得 = _兩個數(題)
    得 = 得 if 得[0] is not None else 分成一份一份(題)
    return (None, '') if 得[0] is not None and _單位不同(題) else 得
