# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 法
import 東西多大 as 大
from 讀者寫行 import 一句, 少
_屬 = 'length|width|height|depth|side|side length|area|perimeter|volume|radius|diameter|base'
_倍 = '(?:(?P<倍>[\\w./]+) times|(?P<倍字>twice|double|triple|half(?: of)?)|(?P<分>(?:an?|one|two|three|\\d+)[ -](?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?|\\d+/\\d+)(?: of)?)'
_倍值 = {'twice': '2', 'double': '2', 'triple': '3', 'half': '1/2', 'half of': '1/2'}
_形 = {'long': '長', 'wide': '寬', 'high': '高', 'tall': '高', 'deep': '高'}
_比形 = {'longer': '長', 'wider': '寬', 'higher': '高', 'taller': '高', 'deeper': '高'}
_東西 = f'(?:(?i:{大._冠}) )?{大._名字}'
_頭 = f'(?:(?P<代>It|Its)|(?:(?P<人>{大._人}|You) (?P<做>{大._做}|draw|draws) )?(?:(?i:{大._冠}) )?(?P<主>{大._名字}){大._地方},?(?: (?P<連>that|which))?)'
_式 = [('形', re.compile(f'^{_頭} (?P<是>is|are|was|were) (?:exactly )?{_倍} as (?P<甲形>long|wide|high|tall|deep) as (?P<又>it (?:is|was) )?(?P<乙形>long|wide|high|tall|deep)$')), ('形', re.compile(f'^{_頭} (?P<是>is|are|was|were) (?P<差>\\S+)[ -](?P<單>{大._單字}) (?P<甲比>longer|wider|higher|taller|deeper) than (?P<又>it (?:is|was) )?(?P<乙形>long|wide|high|tall|deep)$')), ('屬', re.compile(f'^(?:(?P<代>Its)|The|the) (?P<甲屬>{_屬})(?: of (?:(?i:{大._冠}) )?(?P<主>{大._名字}))? (?P<是>is|was|equals) (?:(?:exactly )?(?P<差>\\S+) (?P<單>{大._單字}) (?P<向>less|more|shorter|longer|greater|smaller|wider|narrower) than )?(?:{_倍} )?(?P<又>the |its |that of its )(?P<乙屬>{_屬})(?: of (?:(?i:{大._冠}) )?(?P<主又>{大._名字}))?(?: and (?P<倍2>[\\w./]+) times (?:the|its) (?P<乙屬2>{_屬}))?$')), ('塊', re.compile(f'^(?:The (?P<甲屬>area) of )?(?P<甲>{_東西}) (?P<是>is|was) (?:(?P<差>\\S+) (?P<單>{大._單字}) (?P<向>larger|bigger|smaller|more|less|greater) than )?(?:{_倍} (?P<大小>the (?:size|area) of |as (?:large|big) as )?)?(?P<乙前>the area of )?(?P<乙>{_東西})$')), ('合', re.compile(f'^The (?P<合>total|combined) (?P<甲屬>area|volume|perimeter) of (?P<甲>{_東西}) and (?P<乙>{_東西}) (?P<是>is) (?P<值>x)(?: (?P<單>{大._單字}))?$')), ('合', re.compile(f'^The (?P<合>total|combined) (?P<甲屬>area|volume|perimeter) of (?P<兩>(?:the )?(?:two|both) (?:the )?[a-z]+) (?P<是>is) (?P<值>x)(?: (?P<單>{大._單字}))?$')), ('差', re.compile(f'^The (?P<合>difference) in (?P<甲屬>area|volume|perimeter|length|width|height) between (?:(?P<兩>(?:the )?(?:two|both) (?:the )?[a-z]+)|(?P<甲>{_東西}) and (?P<乙>{_東西})) (?P<是>is) (?P<值>x)(?: (?P<單>{大._單字}))?$'))]
_少 = {'less', 'shorter', 'smaller', 'narrower'}

class _不是(Exception):
    pass

class _讀:

    def __init__(self, 句, 尾, m, 類):
        self.句, self.m, self.g, self.類 = (句, m, m.groupdict(), 類)
        self.筆 = 一句(句, '幾何量')
        self.依, self.用了 = ([], set())

    def 數(self, 組):
        d = next((d for d in self.筆.數 if d.位 == self.m.start(組) and d.字 == self.g[組]), None)
        if d is None or d.值 is None:
            raise _不是
        self.用了.add(d.位)
        return d

    def 名(self, 組, 誰='東西'):
        字 = self.g[組]
        if (k := re.match(f'(?i:{大._冠}) ', 字)):
            起 = self.m.start(組) + k.end()
        else:
            起 = self.m.start(組)
        名 = self.句[起:self.m.end(組)]
        if not 大._名字行(名) or (not k and (not 名[0].isupper()) and (組 in ('甲', '乙'))):
            raise _不是
        return self.筆.名(起, self.m.end(組))

    def 倍(self):
        if self.g.get('倍') or self.g.get('分'):
            return self.數('倍' if self.g.get('倍') else '分')
        if self.g.get('倍字'):
            字 = self.g['倍字'].split()[0]
            位 = self.m.start('倍字')
            self.用了.add(位)
            self.依.append(self.筆.名(位, 位 + len(字)))
            return _倍值[字]
        return '1'

    def 單(self, 維):
        if not self.g.get('單'):
            return '沒寫'
        u = 法._記號(f"¿ {self.g['單']}")
        if len(u) != 1 or u[0][0] != '量' or (not u[0][2]) or (u[0][2][3] != 維):
            raise _不是
        self.依.append(self.筆.名(*self.m.span('單')))
        return self.g['單'].replace(' ', '_').replace('-', '_')

    def 差(self):
        if not self.g.get('差'):
            return '0'
        d = self.數('差')
        if d.值 == 'x':
            raise _不是
        return 少(d) if self.g.get('向') in _少 else d

    def 主(self):
        if self.g.get('主'):
            名 = self.名('主')
            if self.g.get('人') and (not self.g.get('連')):
                raise _不是
            if self.g.get('主又') and self.g['主又'] != self.g['主']:
                raise _不是
            return 名
        代 = self.g.get('代')
        return self.筆.空('東西', self.m.start('代'), 代) if 代 else self.筆.空('東西')

    def 寫(self):
        g, 筆 = (self.g, self.筆)
        if self.類 == '形':
            甲性, 乙性 = (_形.get(g.get('甲形')) or _比形[g['甲比']], _形[g['乙形']])
            if 甲性 == 乙性:
                raise _不是
            主 = self.主()
            格 = ('尺寸比', 主, 甲性, 主, 乙性, self.倍(), self.差(), self.單(1))
        elif self.類 == '屬':
            甲性, 乙性 = (法._詞['屬'][g['甲屬']], 法._詞['屬'][g['乙屬']])
            維 = {'面積': 2, '體積': 3}.get(甲性, 1)
            if 甲性 == 乙性 or 維 != {'面積': 2, '體積': 3}.get(乙性, 1) or (not (g.get('倍') or g.get('倍字') or g.get('分') or g.get('差'))):
                raise _不是
            主 = self.主()
            格 = ('尺寸比', 主, 甲性, 主, 乙性, self.倍(), self.差(), self.單(維))
        elif self.類 == '塊':
            if not (g.get('倍') or g.get('倍字') or g.get('分') or g.get('差')) or not (g.get('差') or g.get('甲屬') or g.get('大小')):
                raise _不是
            if not g.get('差') and (not (g.get('甲屬') and (g.get('乙前') or g.get('大小') == 'the area of '))) and (not all((法._單數(g[k].split()[-1].lower()) in {*法._詞['面'], 'patch', 'land'} for k in ('甲', '乙')))):
                raise _不是
            格 = ('尺寸比', self.名('甲'), '面積', self.名('乙'), '面積', self.倍(), self.差(), self.單(2))
        else:
            性 = 法._詞['屬'][g['甲屬']]
            if g.get('兩'):
                甲 = 乙 = '兩個'
                for d in 筆.數:
                    if self.m.start('兩') <= d.位 < self.m.end('兩'):
                        self.用了.add(d.位)
                        甲 = d if d.值 == '2' else 甲
                        self.依 += [] if d.值 == '2' else [d]
                self.依.append(筆.名(self.m.end('兩') - len(g['兩'].split()[-1]), self.m.end('兩')))
            else:
                甲, 乙 = (self.名('甲'), self.名('乙'))
            格 = ('尺寸' + self.類, 甲, 乙, 性, self.單({'面積': 2, '體積': 3}.get(性, 1)), self.數('值'))
        又 = None
        if g.get('倍2'):
            又 = (*格[:4], 法._詞['屬'][g['乙屬2']], self.數('倍2'), '0', '沒寫')
            if 又[4] in (格[2], 格[4]) or 維 != 1:
                raise _不是
        if {d.位 for d in 筆.數} - self.用了:
            raise _不是
        筆.寫(格[0], *格[1:], 角色='尺寸相比', 依=tuple(self.依))
        if 又:
            筆.寫(*又, 角色='尺寸相比')
        return 筆.行們

def 讀(句: str) -> list:
    尾 = len(句.rstrip(' .'))
    for 類, 式 in _式:
        if (m := 式.match(句[:尾])):
            try:
                r = _讀(句, 尾, m, 類)
                r.寫()
                return 大.交代(r.筆, '相比')
            except _不是:
                continue
    return []
