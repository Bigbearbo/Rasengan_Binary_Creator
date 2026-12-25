# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 法
import 數詞
import 幾何寫行
import 東西多大 as 大
from 基本 import 查
from 補省略 import 段
_數 = '(?:\\d[\\d.,/]*|\\.\\d+|' + '|'.join(數詞.一到(12)) + ')'
_冠 = f'(?P<冠>(?i:an?|the|his|her|their|its|my|our|this|that)|(?:all |the )?{_數}) '
_非 = '(?!(?:an?|the|his|her|their|its|my|our|in|on|at|for|with|and|that|which|inside|outside|out|back|front|right|left|end|side)\\b)'
_字 = f"{_非}[a-z][a-z'’-]*"
_名 = f'(?P<主>{_字}(?: (?:of )?{_字}){{0,2}}?)'
_長 = '[a-z]+'
_幾乘 = f'{_數}(?:[ -]?{_長})?(?: ?-?(?:by|x)-? ?{_數}[ -]?{_長}| by {_數}[ -]?{_長} by {_數}[ -]?{_長})'
_帶句 = re.compile(f"(?<![\\w-]){_冠}{_名}(?P<地>(?: (?:on|in|inside|near|behind) (?:it|them|the [a-z]+))?)(?P<逗>,?) (?P<連>that|which)(?P<是>'s| is| are| was| were| each| measures?| measured| will be)(?P<又> each| measure| about)? (?P<多>\\.?\\d.*)$")
_每字 = '|'.join(sorted(查.用處的字('每一個')))
_帶邊 = re.compile(f'(?<![\\w-]){_冠}{_名},? (?:with|(?:which|that) has) (?P<邊>(?:sides?|a side|a side length|side lengths) of {_數} {_長}(?: (?:{_每字}))?)(?=[,.]| (?:in|on|is|inside|at|near)\\b|$)')
_前掛 = re.compile(f'(?<![\\w-]){_冠}(?:(?P<形>small|large|square|rectangular|big) )?(?P<多>{_幾乘}|{_數}[ -]square[ -][a-z]+) {_名}(?= (?:for|on|in|with|made|to|of his|of her|and)\\b|[,.]|$)')
_不拆 = re.compile("(?i)\\b(?:not|never|no|if|unless|without|instead|or|than|cuts?|cutting|removes?d?|digs?|dug|tears?|carves?d?|except|worth|increases?d?|reduces?d?)\\b|n't\\b")

def _原樣(句):
    return [(段([(句, 0)]), [])]

def _讀得懂(文) -> bool:
    行們 = 幾何寫行.讀(文)
    return bool(行們) and (not any((x.startswith('不懂') for x in 行們)))

def _多大句(句, m, 迄, 是='is') -> 段:
    冠 = m['冠']
    頭 = ('The ', None) if re.match(f'(?:a|an|all .*|the {_數}|{_數})$', 冠.lower()) else (冠[0].upper() + 冠[1:] + ' ', m.start('冠'))
    名 = 句[m.start('主'):m.end('主')]
    return 段([頭, (名, m.start('主')), (f' {是} ', None), (句[m.start('多'):迄], m.start('多')), ('.', None)])
_有塊 = '(?P<塊>(?i:an?) (?:[^,.]*?,? (?:which|that) has )?[^,.]*?\\d[^,.]*?)'
_在哪 = [re.compile(f'(?i)there is {_有塊}(?: (?P<怎>in|inside|within|in the middle of|in the center of) (?P<整>it|(?:the|a|an) [a-z ]+))$'), re.compile(f'(?i)(?P<怎>in|inside|within)(?: of)? (?P<整>it|(?:the|a|an) [a-z ]+),? there is {_有塊}$'), re.compile(f'(?P<整>(?i:it|(?:the|an?) [a-z ]+?)) (?i:contains|has) {_有塊}(?: (?i:inside(?: it)?|in it))?$'), re.compile(f'(?i){_有塊} is (?P<怎>cut out of|cut from|removed from|located in|located inside|dug in|built in) (?P<整>it|(?:the|a|an) [a-z ]+)$')]

def _換成在裡面(句: str, 尾: int) -> list:
    文 = 句[:尾]
    for 式 in _在哪:
        if not (m := 式.fullmatch(文)) or _不拆.search(re.sub('(?i)\\bcuts? (?:out|from)\\b', '', 文)):
            continue
        塊, 整 = ((m.start('塊'), m.end('塊')), (m.start('整'), m.end('整')))
        冠 = 句[塊[0]:塊[1]]
        整文 = re.sub('(?i)^an? ', 'the ', 句[整[0]:整[1]])
        整文 = 整文[0].lower() + 整文[1:]
        帶 = re.search(',? (?:which|that) has ', 冠)
        身 = [(句[塊[0] + 1:塊[0] + 帶.start()], 塊[0] + 1), (' with ', None), (句[塊[0] + 帶.end():塊[1]], 塊[0] + 帶.end())] if 帶 else [(句[塊[0] + 1:塊[1]], 塊[0] + 1)]
        新 = 段([(冠[0].upper(), 塊[0]), *身, (' is in ', None), (整文, 整[0] if 整文.lower() == 句[整[0]:整[1]].lower() else None), ('.', None)])
        if any((x.startswith('(佔 ') for x in 幾何寫行.讀(str(新)))):
            return [(新, [])]
    return []

def 切(句: str) -> list:
    尾 = len(句.rstrip(' .'))
    if (換 := _換成在裡面(句, 尾)):
        return 換
    if (m := re.match('(?i)(?:the|an?) (?P<整>[a-z ]+?) (?:that|which) is (?P<多>[^,]*?\\d[^,]*?) (?=contains |has )', 句[:尾])):
        一 = 段([('The ', None), (m['整'], m.start('整')), (' is ', None), (m['多'], m.start('多')), ('.', None)])
        餘 = 段([(句[:m.end('整')], 0), (句[m.end('多'):尾], m.end('多')), ('.', None)])
        後 = _再切(餘)
        if _讀得懂(str(一)) and [str(x) for x, _ in 後] != [str(餘)]:
            return [(一, []), *後]
    if 句.rstrip().endswith('?') or re.search('(?<![\\w-])x(?![\\w-])', re.sub('\\d ?x ?\\d', '', 句)) or ':' in 句 or _讀得懂(句):
        return _原樣(句)
    for m in re.finditer(',? and |; |, while |,? while ', 句[:尾]):
        前, 後 = (段([(句[:m.start()], 0), ('.', None)]), 句[m.end():尾])
        if (k := re.match('that of ', 後)):
            屬 = re.match('(?i)the ([a-z ]+?) of ', 句)
            二 = 屬 and 段([('The ', None), (屬[1], None), (後[4:], m.end() + 4), ('.', None)])
        else:
            二 = 段([(後, m.end()), ('.', None)])
        if 二 and 大.讀(str(前)) and 大.讀(str(二)):
            return [(前, []), (二, [])]
        if 二 and 大.讀(str(前)) and _換成在裡面(str(二), len(str(二)) - 1):
            return [(前, []), *_再切(二)]
    if (m := _帶句.search(句[:尾])):
        複 = m['主'].endswith('s') and (not m['主'].endswith('ss'))
        切開 = re.fullmatch('(?i).*\\bcuts? ', 句[:m.start()]) and re.search(' into .*\\b(?:squares?|pieces|cubes?)$', 句[:尾])
        if (切開 or not _不拆.search(句[:m.start()])) and m.start() > 0 and (複 == (m['是'].strip() in ('are', 'were', 'each', 'measure') or (m['是'].strip() in ('measured', 'will be') and 複))):
            是 = {"'s": 'is'}.get(m['是'].strip(), m['是'].strip()) + (m['又'] or '')
            是 = 'each measure' if 是 == 'each measure' else 是
            for 迄 in [尾, *sorted((k.start() for k in re.finditer('(?:,? and |, | for | to | in | on | at | into )', 句[:尾]) if k.start() > m.start('多')), reverse=True)]:
                一 = _多大句(句, m, 迄, 是)
                if _讀得懂(str(一)):
                    後 = 句[迄:尾]
                    if 切開 and (not 後.startswith(' into ')):
                        continue
                    if re.match(f',? and (?:\\d|{_數}\\b)| at (?:one|its|the)\\b', 後):
                        return _原樣(句)
                    return [(一, []), *_再切(段([(句[:m.end('地')], 0), (後, 迄), ('.', None)]))]
    if (m := _帶邊.search(句[:尾])) and m.start('冠') > 0 and (not _不拆.search(句[:尾])):
        一 = 段([('The ', None), (句[m.start('主'):m.end('主')], m.start('主')), (' has ', None), (句[m.start('邊'):m.end('邊')], m.start('邊')), ('.', None)])
        if _讀得懂(str(一)):
            餘 = 段([(句[:m.end('主')], 0), (句[m.end('邊'):尾], m.end('邊')), ('.', None)])
            return [(一, [])] if re.fullmatch('(?i)there is an? [a-z ]+\\.', str(餘)) else [(一, []), *_再切(餘)]
    切們 = [] if _不拆.search(句[:尾]) else [m for m in _前掛.finditer(句[:尾]) if m.start() > 0]
    if len({法._單數(m['主'].split()[-1]) for m in 切們}) < len(切們):
        return _原樣(句)
    件, 塊, p = ([], [], 0)
    for m in 切們:
        一 = _多大句(句, m, m.end('多'), 'are' if m['主'].endswith('s') else 'is')
        if not _讀得懂(str(一)):
            return _原樣(句)
        件.append((一, []))
        塊 += [(句[p:m.start('多')], p)]
        p = m.start('主')
    if not 件:
        return _原樣(句)
    return [*件, (段([*塊, (句[p:尾], p), ('.', None)]), [])]

def _再切(餘: 段) -> list:
    文 = str(餘)
    件 = 切(文)
    if len(件) == 1 and str(件[0][0]) == 文:
        return [(餘, [])]
    return [(段([(字, 餘.原位(p) if p is not None else None) for 字, p in 一.塊]), 留) for 一, 留 in 件]
