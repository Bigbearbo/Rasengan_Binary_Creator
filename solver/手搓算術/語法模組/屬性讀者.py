# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
import 文法部件
from 讀者寫行 import 一句, 字表
_字 = json.loads(Path(__file__).with_name('屬性讀者.json').read_text(encoding='utf-8'))

def _或(們):
    return '(?:' + '|'.join(sorted(map(re.escape, 們), key=len, reverse=True)) + ')'
_冠 = '(?:(?:[Aa]n?|[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts|[Mm]y|[Oo]ne|[Tt]his|[Tt]hat|[Aa]nother|[Ee]ach) )'
_誰 = f'(?:(?P<代>\\b(?:[Hh]e|[Ss]he|[Ii]t))(?= )|{_冠}(?P<主>(?:[a-z]+ ){{0,2}}?[a-z]+)|(?P<名>(?:[A-Z][a-z]+ )?[A-Z][a-z]+))'
_數 = '(?P<數>\\S+(?: \\S+)?)'
_式們 = [('重量', re.compile(f"{_誰},?(?: (?:that|which))? {_或(_字['重'])} {_數} (?P<物>{_或(_字['重單位'])})(?= |[.,]|$)")), ('重量', re.compile(f"(?<![\\w'])(?P<主>[a-z]{{3,}}) {_或(_字['重'])} {_數} (?P<物>{_或(_字['重單位'])})(?= |[.,]|$)")), ('重量', re.compile(f"(?P<數>\\S+)[- ](?P<物>{_或(_字['重單位'])}) (?P<主>[a-z]+)\\b(?!(?: that)? (?:is|was|contains?) \\S+(?:%| percent))")), ('年齡', re.compile(f'{_誰},?(?: who)? (?:is|was|are|turned|turns) {_數} (?P<物>years?|months?|weeks?|days?) old\\b')), ('年齡', re.compile('(?P<數>\\S+)-(?P<物>year)-old (?P<名>[A-Z][a-z]+)\\b')), ('門牌', re.compile(f"{_誰} {_或(_字['住'])} at (?P<數>\\d+) (?P<物>(?:[A-Z][a-z]+ )+{_或(_字['街'])})\\b")), ('門牌', re.compile(f"{_誰} {_或(_字['住'])} (?:in|on|at) (?P<物>{_或(_字['房'])}|{_或([w.capitalize() for w in _字['房']])}) (?P<數>\\d+)\\b"))]
_讓 = re.compile(f"(?i)\\b{_或(_字['讓開'])}\\b")

def 讀(句: str) -> list[str]:
    中 = []
    for 角, 式 in _式們:
        for m in 式.finditer(句):
            if not any((a <= m.start('數') < b for *_x, a, b in 中)):
                中.append((角, m, m.start('數'), m.end('物')))
    if not 中:
        return []
    筆 = 一句(句, '屬性讀者')
    if (k := re.match('(?P<人>(?:The |His |Her )?[A-Za-z]+) (?P<有>has|have|had|owns|owned) (?=an? \\S+[- ])', 句)) and 中[0][1].start('數') == k.end() + 2 + 句.startswith('an ', k.end()):
        筆.用到組(k, 0, {'人': '誰的', '有': '動'})
    for 角, m, *_x in sorted(中, key=lambda x: x[1].start('數')):
        數 = [d for d in 筆.數 if m.start('數') <= d.位 < m.end('數')]
        段頭 = max((句.rfind(x, 0, m.start()) for x in (', ', ' and ', ' but '))) + 1
        段尾 = min([i for x in (' and ', ', ', ' but ') if (i := 句.find(x, m.end())) >= 0] or [len(句)])
        if _讓.search(句[段頭:段尾]) or len(數) != 1 or 數[0].值 is None or (m['數'] != 數[0].字):
            return []
        if 角 == '重量' and m.start('主') > m.start('數') and (not set(文法部件.型別(m['主'])) - {'時間', '讀物', '度量', '錢', '單位'}):
            return []
        if 角 != '門牌' and m.groupdict().get('主') and re.search('(?i)\\b(?:who|which|that|and|is|has|in|of|to)\\b', m['主']):
            return []
        g = '主' if m.groupdict().get('主') else '名'
        if m.groupdict().get(g) and any((d.位 + len(d.字) <= m.start(g) and re.fullmatch(' (?:of (?:the |his |her |their )?)?', 句[d.位 + len(d.字):m.start(g)]) for d in 筆.數)):
            return []
        if m.groupdict().get('主') and any((m.start('主') <= d.位 < m.end('主') for d in 筆.數)):
            return []
        if (代 := m.groupdict().get('代')) is not None:
            主 = 筆.空('東西' if 代.lower() == 'it' else '人', m.start('代'), 代)
        else:
            主 = 筆.名(*m.span(g))
        筆.寫('標號' if 角 == '門牌' else '量', 主, 筆.名(*m.span('物')), 數[0], 角色=角)
        for 說, a, b in (('哪種屬性', m.end(g) if m.start(g) >= 0 and m.end(g) < m.start('數') else m.end('代') if 代 is not None else m.start('數'), m.start('數')), ('哪種屬性', m.end('物'), m.end())):
            for k in re.finditer('[A-Za-z]+', 句[a:b]):
                if a + k.start() not in {d.位 for d in 數}:
                    筆.用到(說, a + k.start(), a + k.end())
    return 筆.行們
