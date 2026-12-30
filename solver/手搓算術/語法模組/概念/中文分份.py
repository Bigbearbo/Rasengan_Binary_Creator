# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
import 螺旋語 as 語
_字 = namedtuple('_字', '原 類 位 迄')

def _類(d) -> str:
    from 常識 import 中文數
    from 基本.中文.斷 import 表
    級 = d['級'].split('、')
    if '數' in 級:
        return '1' if 中文數.值(d['原字']) == '1' else 'N'
    if d['原字'] == 表['成']:
        return 'C'
    if d['原字'] in 表['介詞']['受'].split():
        return 'B'
    if d['原字'] in 表['分份']['幾份連在一起'].split():
        return 'F'
    for 名, 號 in (('量詞', 'M'), ('每', 'E'), ('的', 'D'), ('一樣', 'S'), ('動', 'V'), ('名', 'n'), ('人名', 'n'), ('性質', 'A'), ('顏色樣子', 'A')):
        if 名 in 級:
            return 號
    return 'o'

def _字們(行們) -> list:
    return [_字(d['原字'], _類(d), int(d['位']), int(d['位']) + len(d['原字'])) for d in sorted((d for d in 語.取欄(行們, '字') if d['位']), key=lambda d: int(d['位']))]

def _量種(字: str) -> str:
    from 基本.中文.斷 import 表
    return next((k for k, 們 in 表['量詞'].items() if 字 in 們.split()), '')

def _有(取, 頭尾, 字, 形, 份) -> str:
    a, b = 頭尾
    if 'AD' in 形[a:b]:
        i = 形.index('AD', a)
        return f"{份['有']}{取(a, i)}{份['的']}{取(i + 2, b)}"
    return f"{份['有']} {取(a, b)}"

def 補全(段: str, 行們, 讀=None) -> list:
    from 基本.中文.斷 import 表
    份 = 表['分份']
    字 = _字們(行們)
    形 = ''.join((x.類 for x in 字))
    取 = lambda a, b: 段[字[a].位:字[b - 1].迄] if b > a else ''
    切 = lambda x: x in 表['切小'].split()
    if (m := re.fullmatch('(?P<前>(?:n?B)?NMn|n?)(?P<每>E?)(?P<幾>N(?:Mn?|n))(?P<動>VC?)?1M', 形)):
        單位, 種 = (字[-1].原, _量種(字[-1].原))
        動 = 字[m.start('動')].原 if m['動'] else 份['沒寫動作'].get(種, '')
        if 種 in ('裝', '組') or (m['動'] and (切(動) or 單位 in 份['坐的'])):
            if 單位 in 份['坐的']:
                return [f"{取(*m.span('前'))}{份['每']} {取(*m.span('幾'))}{動}一{單位}{份['坐的'][單位]}"]
            尾 = f"{動}{表['成']}一{單位}"
            前 = 取(*m.span('前'))
            一份 = f"{份['每']} {取(*m.span('幾'))}{尾}"
            return [f"{份['有']} {前}", 一份] if m['前'].endswith('NMn') else [f'{前}{一份}']
    if (m := re.fullmatch('(?P<前>(?:n?B)NMn)(?P<動>V)C(?P<幾>N(?:Mn?|n))1M', 形)):
        頭 = 形.index('N')
        return [f"{份['有']} {取(頭, m.end('前'))}", f"{份['每']} {取(*m.span('幾'))}{字[m.start('動')].原}{表['成']}一{字[-1].原}"]
    if (m := re.fullmatch('(?:n?B)?(?P<前>NMn)(?P<分>o?VCNM)', 形)) and _量種(字[-1].原) == '組' or (m := re.fullmatch('n?B?(?P<前>1MNMA?Dn)(?P<分>.*VCS?.*)', 形)):
        return [_有(取, m.span('前'), 字, 形, 份), *補全((後 := 取(*m.span('分'))), 讀(後 + '。'))]
    if (m := re.search('(?P<動>V)?C?EM(?P<後動>V)?A?(?P<幾>NM)(?:DA?n)?$', 形)):
        單位 = 字[形.index('E') + 1].原
        動 = next((字[m.start(k)].原 for k in ('動', '後動') if m[k]), '')
        if 切(動) and _量種(字[m.end('幾') - 1].原) == '度量':
            一份 = f"{份['每']} {取(*m.span('幾'))}{動}{表['成']}一{單位}"
            前 = re.fullmatch('n?B(1MNMA?Dn)', 形[:m.start()])
            return [*([_有(取, 前.span(1), 字, 形, 份)] if 前 else []), 一份]
    if (m := re.search('(?P<動>[VJ])C(?:(?:n?S|SA)A?D(?P<幾>NM)|(?P<幾後>NM)SA?D?|(?P<等>N)F)$', 形)):
        幾 = 取(*m.span('幾')) or 取(*m.span('幾後')) or f"{取(*m.span('等'))}{份['一份']}"
        前 = 段[:字[m.start('動')].位]
        return [f"{前}{('' if 前.endswith(表['分得一樣多']) else 表['分得一樣多'])}{字[m.start('動')].原}{表['成']} {幾}"]
    return [段]

def 補全們(段們: list, 讀) -> list:
    from 基本.中文.斷 import 表
    出 = []
    for i, 段 in enumerate(段們):
        行 = 讀(段 + '。')
        if i + 1 < len(段們) and re.fullmatch('NMn|1MNMA?Dn', (形 := ''.join((x.類 for x in _字們(行))))) and re.search('^o?VC|^E?N(?:Mn?|n)(?:VC?)?1M$|^EM', ''.join((x.類 for x in _字們(讀(段們[i + 1] + '。'))))):
            出.append(_有(lambda a, b: 段[_字們(行)[a].位:_字們(行)[b - 1].迄], (0, len(形)), _字們(行), 形, 表['分份']))
            continue
        if 出 and 一樣大(行):
            字 = _字們(讀(出[-1] + '。'))
            形 = ''.join((x.類 for x in 字))
            if (m := re.search('VCNM$', 形)):
                位 = 字[m.start()].位
                出[-1] = 出[-1] if 出[-1][:位].endswith(表['分得一樣多']) else 出[-1][:位] + 表['分得一樣多'] + 出[-1][位:]
                continue
        出 += 補全(段, 行, 讀)
    return 出

def 一樣大(行們) -> bool:
    形 = ''.join((x.類 for x in _字們(行們)))
    return bool(re.fullmatch('EMo?SA?', 形))
