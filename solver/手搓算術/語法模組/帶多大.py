# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 法
import 幾何寫行
import 東西多大 as 大
from 補省略 import 段
_數 = '(?:\\d[\\d.,/]*|\\.\\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve)'
_冠 = f'(?P<冠>(?i:an?|the|his|her|their|its|my|our|this|that)|(?:all |the )?{_數}) '
_非 = '(?!(?:an?|the|his|her|their|its|my|our|in|on|at|for|with|and|that|which|inside|outside|out|back|front|right|left|end|side)\\b)'
_字 = f"{_非}[a-z][a-z'’-]*"
_名 = f'(?P<主>{_字}(?: (?:of )?{_字}){{0,2}}?)'
_長 = '(?:inch(?:es)?|foot|feet|ft|cm|centimeters?|meters?|m|yards?|yd|miles?|km|in)'
_幾乘 = f'{_數}(?:[ -]?{_長})?(?: ?-?(?:by|x)-? ?{_數}[ -]?{_長}| by {_數}[ -]?{_長} by {_數}[ -]?{_長})'
_帶句 = re.compile(f"(?<![\\w-]){_冠}{_名}(?P<地>(?: (?:on|in|inside|near|behind) (?:it|them|the [a-z]+))?)(?P<逗>,?) (?P<連>that|which)(?P<是>'s| is| are| was| were| each| measures?| measured| will be)(?P<又> each| measure| about)? (?P<多>\\.?\\d.*)$")
_前掛 = re.compile(f'(?<![\\w-]){_冠}(?:(?P<形>small|large|square|rectangular|big) )?(?P<多>{_幾乘}|{_數}[ -]square[ -](?:foot|feet|meters?|inch|yards?)) {_名}(?= (?:for|on|in|with|made|to|of his|of her|and)\\b|[,.]|$)')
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

def 切(句: str) -> list:
    尾 = len(句.rstrip(' .'))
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
    return [(餘, [])]
