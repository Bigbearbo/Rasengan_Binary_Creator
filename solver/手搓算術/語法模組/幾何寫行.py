# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 尺寸句 as 法
import 幾何量讀者 as 認
import 尺寸相比
import 東西多大
import 占位讀者
import 切成幾份
import 形狀的邊
import 面和底
import 螺旋語
from 基本 import 查
from 讀者寫行 import 一句
_性 = {'長', '寬', '高', '邊', '其他邊', '最後一邊', '每一邊', '周長', '面積', '底面積', '表面積', '體積', '水深', '水量', '半徑', '直徑', '底', '圖長', '實長', '剩面積', '稜和', '空', '底周', '用量'}
_冠 = {'a', 'an', 'the', 'his', 'her', 'their', 'its', 'my', 'our', 'one', 'each', 'every', 'another', 'this', 'that', 'of', 'is', 'has', 'in', 'and', 'on', 'by', 'with', 'to', 'covers', 'cover', 'around', 'inside'}
_單 = '(?:(?:square|cubic) )?[A-Za-z]+(?:\\^?[23²³])?'

class _放不下(Exception):
    pass

class _不是地(Exception):
    pass

def _拆行(行):
    return re.findall('(?:新|舊)?"[^"]*"\\S*|[^\\s()]+', 行)

def _詞尾(句, 位) -> int:
    return re.compile('[A-Z][a-z]+ [A-Z]\\b|[A-Za-z]+').match(句, 位).end()

def _名位(筆, 詞, 從=0):
    n = 詞.split()
    式 = '[ -]'.join((re.escape(w) for w in n[:-1] + [n[-1][:-1] if len(n[-1]) > 3 and n[-1][-1] in 'yfe' else n[-1]]))
    們 = [m for m in re.finditer(f'(?i)(?<![\\w-]){式}[a-z]*', 筆.句) if 法._單數(m[0].split()[-1].lower()) == 法._單數(n[-1]) and m.start() >= 從]
    if not 們:
        raise _放不下(f'找不到 {詞}')
    起, 迄 = 們[0].span()
    if 筆.句[起].isupper() and (尾 := _詞尾(筆.句, 起)) > 迄:
        return 筆.名(起, 尾)
    if (m := re.search('(?:piece|sheet|plot|patch|block) of $', 筆.句[:起])):
        起 = m.start()
    while (m := re.search("([A-Za-z]+(?:-[A-Za-z]+)*(?:'s)?) $", 筆.句[:起])):
        if m[1].lower() in _冠 or 法._單位(m[1].lower()) or m[1].lower() in 法._數字 or any((d.位 <= m.start() < d.位 + len(d.字) for d in 筆.數)):
            break
        起 = m.start()
    return 筆.名(起, 迄)

class _寫手:

    def __init__(self, 句, 行們):
        self.筆 = 一句(句, '幾何量')
        self.空原 = {x.split('｜')[1]: x.split('｜')[2:4] for x in 行們 if x.startswith('空')}
        self.空號, self.用 = ({}, [])
        兩地 = '"點"' in ' '.join(行們)
        一 = re.match('(?i)one [a-z]+ (?:is|has|that)\\b', 句)
        self.多 = tuple((d for d in self.筆.數 if 一 and d.位 == 0 or (d.值 is None and d.字.lower() in ('each', 'every', 'all', 'rest', 'both')) or (兩地 and d.字.lower() == 'two')))

    def 主(self, 格):
        if 格.startswith('空'):
            種, 原 = self.空原[格]
            if 格 not in self.空號:
                m = re.search('\\b[Ii]ts?\\b', self.筆.句) if 原 == 'It' else None
                self.空號[格] = self.筆.空('東西', m.start(), m[0]) if m else self.筆.空('東西')
            return self.空號[格]
        if (m := re.match('(?:新|舊)?"([^"]*)"', 格)):
            if m[1] == '點':
                m = re.search('(?:(?<=[Tt]wo )|(?<=[Tt]he )|(?<=[Tt]hese ))[a-z]+(?= (?:are|is) )', self.筆.句)
                if not m:
                    raise _放不下('兩點之間')
                return self.筆.名(*m.span())
            return _名位(self.筆, m[1])
        raise _放不下(格)

    def 值(self, 字):
        m = re.match('x|-?\\d+(?:/\\d+)?', 字)
        if not m:
            raise _放不下(字)
        對 = [d for d in self.筆.數 if d.值 is not None and (d.值 == m[0] or (d.值 != 'x' and m[0] != 'x' and (F(d.值) == F(m[0]))))]
        對 = [d for d in 對 if d not in self.用] or 對
        if not 對:
            raise _放不下(f'數 {m[0]} 對不回原文')
        d = next((x for x in 對 if self.單位(x)), 對[0]) if len(字) > len(m[0]) else 對[0]
        self.用.append(d)
        return d

    def 單位(self, d, 次方=1):
        尾 = self.筆.句[d.位 + len(d.字):]
        隔 = re.match('(?:(?:,? and |, | by |-by-)[\\d./]+)*', 尾).end()
        for m in [m for m in [re.match(f'[ -]?({_單})', 尾[隔:])] if m]:
            for 長 in (m[1], m[1].split()[0]):
                try:
                    if (u := 法._記號(f'¿ {長}')) and len(u) == 1 and (u[0][0] == '量') and u[0][2]:
                        起 = d.位 + len(d.字) + 隔 + m.start(1)
                        return self.筆.名(起, 起 + len(長))
                except Exception:
                    pass
        return None

    def 寫(self, 種, *格, 單=None, 角):
        多, self.多 = (self.多, ())
        self.筆.寫(種, *格, 角色=角, 依=(*self.依, *(x for x in 多 if x not in self.依), *([單] if 單 else [])))

    @staticmethod
    def 字(單):
        return 單.字.replace(' ', '_') if 單 else '沒寫'

    def 一行(self, 行):
        種, _號, *格 = _拆行(行)
        self.依 = ()
        剩 = '剩下' in 格
        if 種 == '量' and 格[0] == '圓周率':
            m = re.search('(?i)\\bpi\\b|π', self.筆.句)
            if not m:
                raise _放不下('圓周率')
            self.寫('尺寸', '圓周率', '值', '沒寫', self.值(格[2]), 單=self.筆.名(*m.span()), 角='尺寸')
        elif 種 == '比較' and 格[1:4] == ['水量', '體積', '倍']:
            d = self.值(格[4])
            self.寫('尺寸', self.主(格[0]), '幾分滿', '沒寫', d, 角='尺寸')
        elif 種 == '環':
            d = self.值(格[2])
            單 = self.單位(d)
            self.寫('尺寸', self.主(格[0]), '環寬', self.字(單), d, 單=單, 角='尺寸')
            self.寫('圍', self.主(格[0]), self.主(格[1]), 角='圍起來')
        elif 種 == '量':
            主, 性, 值, *尾 = 格
            性 = 性.split('·')[0]
            if 性 in {'邊', '每一邊'}:
                邊詞 = list(re.finditer('(?i)\\bsides?\\b', self.筆.句))
                if len(邊詞) == 1:
                    邊 = 邊詞[0]
                    每詞 = tuple((x for x in self.筆.數 if x.字.lower() in {'all', *查.用處的字('每一個')}))
                    指定 = tuple((x for x in self.筆.數 if f'共{x.值}' in 尾 and x.位 < 邊.start() and (not self.筆.句[x.位 + len(x.字):邊.start()].strip())))
                    if 每詞 or 指定:
                        self.依 = (self.筆.名(*邊.span()), *指定, *每詞)
            扣 = next((x[2:-1] for x in 尾 if x.startswith('扣')), None)
            if 性 not in _性 or ('每邊一樣' in 尾 and 性 != '周長'):
                raise _放不下(' '.join([性, *尾]))
            if 剩 and '^2' not in 值 and 格[0].startswith('空') and (not 扣) and (not re.search('(?i)\\b(?:area|space|land|uncovered|covered|planted|painted|painting|plants|plant)\\b', self.筆.句)):
                raise _放不下('剩下的是不是面積')
            d = self.值(值)
            主 = self.主(主)
            單 = self.單位(d)
            if 性 == '邊' and (m := re.search('(?<![\\d.])(\\d+(?:\\.\\d+)?)(?: ?[a-z]+)? by (\\1)(?![\\d.])', self.筆.句)) and (m.start() == d.位):
                self.多 = (*self.多, self.筆.名(*m.span(2)))
            self.寫('尺寸', 主, '剩面積' if 剩 else 性, self.字(單), d, 單=單, 角='尺寸')
            if 扣:
                self.寫('扣', 主, _名位(self.筆, 扣), 角='扣掉')
        elif 種 == '圍':
            物, 對, *尾 = 格
            if 對 == '一部分':
                raise _放不下('只圍一部分')
            籬 = _名位(self.筆, 物.strip('"'))
            if 尾:
                d = self.值(尾[0])
                單 = self.單位(d)
                if not 對.startswith('空'):
                    self.寫('圍', 籬, self.主(對), 角='圍起來')
                self.寫('尺寸', 籬, '圍長', self.字(單), d, 單=單, 角='圍起來')
            else:
                self.寫('圍', 籬, self.主(對), 角='圍起來')
        elif 種 == '移轉' and 格[1] == '外':
            d = self.值(格[3])
            m = re.search('(?i)\\b(?:fenc(?:e|ing)|ropes?|gate|opening|gap)\\b', self.筆.句)
            if not m:
                raise _放不下('缺口')
            單 = self.單位(d)
            self.寫('尺寸', self.筆.名(*m.span()), '缺口', self.字(單), d, 單=單, 角='沒圍的一段')
        elif 種 == '整除':
            整, 小, _形, 值 = 格
            d = self.值(值)
            m = next((m for m in re.finditer('[a-z]+', self.筆.句) if 法._單數(m[0]) == 小.strip('"')), None)
            if not m:
                raise _放不下('切成什麼')
            單 = self.單位(d)
            多的 = [x for x in self.筆.數 if x not in self.用]
            self.多 = (*self.多, *(x for x in 多的 if x.值 == d.值))
            self.寫('切', self.主(整), self.筆.名(*m.span()), self.字(單), d, 單=單, 角='切小塊')
        elif 種 == '移轉':
            來, 去, 性, 值, *尾 = 格
            if 值 == '它的面積':
                self.寫('佔', self.主(來), self.主(去), '整塊', '1', 角='佔掉')
                return
            if '"' not in 去:
                raise _放不下('缺口')
            d = self.值(值)
            來, 去, 單 = (self.主(來), self.主(去), self.單位(d))
            if not 單:
                raise _放不下('沒寫單位')
            件 = int(尾[0][1:]) if 尾 else 1
            if 件 > 1:
                self.依 = tuple((x for x in self.筆.數 if x.值 == str(件) and x != d))
                if 件 > 12 or not self.依:
                    raise _放不下('每個各佔')
            for _ in range(件):
                self.寫('佔', 來, 去, self.字(單), d, 單=單, 角='佔掉')
        elif 種 == '取分':
            來, 去, 性, 值, *尾 = 格
            來, 去 = (self.主(來), self.主(去))
            if not isinstance(來, str) and 來.字.split()[-1] != 法._單數(來.字.split()[-1]):
                raise _不是地
            d = self.值(值) if 值 != '1' else '1'
            self.寫('佔', 來, 去, '剩下的' if 剩 else '全部的', d, 角='佔掉幾分之幾')
        else:
            raise _放不下({'量': '圓周率'}.get(種, 種))

def _比例(句):
    筆 = 一句(句, '幾何量')
    數 = [d for d in 筆.數 if d.值 not in (None, 'x')]
    if (m := re.search('(?<!\\d)1 ?: ?(\\d[\\d,]*)(?!\\d)', 句)):
        數 = [d for d in 筆.數 if d.位 in (m.start(), m.start(1))]
        if len(數) == 2 and 數[0].值 == '1':
            筆.寫('尺寸', '地圖', '圖長', '沒寫', 數[0], 角色='比例尺')
            筆.寫('尺寸', '地圖', '實長', '沒寫', 數[1], 角色='比例尺')
            return _交代(筆)
    if len(數) != 2:
        raise _放不下('比例')
    手 = _寫手.__new__(_寫手)
    手.筆 = 筆
    前, 後 = 數
    甲, 乙 = [手.單位(d) for d in 數]
    if not 甲 or not 乙:
        raise _放不下('沒寫單位的比例')
    大 = [法._記號(f'¿ {u.字}')[0][2] for u in (甲, 乙)]
    圖在前 = re.search('(?i)\\b(?:represents?|stands? for|equals?|is equal to|corresponds? to|means|=|to|is|for every|for)\\b', 句[前.位:後.位])
    if not 圖在前 or (大[0] == 大[1] and 前.值 == 後.值):
        raise _放不下('比例的方向')
    if re.search('(?i)\\bfor (?:every|each)\\b', 句[前.位:後.位]) and (not re.search('(?i)\\b(?:map|drawing|plan|model)\\b', 句)):
        raise _放不下('比例的方向')
    每 = [d for d in 筆.數 if d.值 is None and d.字.lower() in ('every', 'each')]
    for 哪, 單, d in (('圖長', 甲, 前), ('實長', 乙, 後)):
        筆.寫('尺寸', '地圖', 哪, 手.字(單), d, 角色='比例尺', 依=(單, *(每 if 哪 == '圖長' else ())))
    return _交代(筆)

def _交代(筆):
    格 = {i for x in 筆.行們 if x.startswith('(源') for p, w in re.findall('\\(文 \\S+?@(\\d+) "([^"]*)"\\)', x) for i in range(int(p), int(p) + len(w))}
    數位 = {i for d in 筆.數 for i in range(d.位, d.位 + len(d.字))}
    for m in re.finditer("[A-Za-z]+(?:[-'][A-Za-z]+)*", 筆.句):
        if m.start() not in 格 | 數位:
            筆.用到('尺寸的說法', *m.span())
    for d in 筆.數:
        if d.字 == 'one' and d.位 not in 格 and 筆.句[:d.位].endswith(' of '):
            筆.用到('隨便一個', d.位, d.位 + 3)
    return 筆.行們
交代 = _交代

def _通用(句) -> list:
    if (行們 := (形狀的邊.讀(句) or 尺寸相比.讀(句) or 東西多大.讀(句))):
        return 行們
    for m in re.finditer(',? (?:and|while|but) (?=(?:the|its|it) )', 句):
        if (甲 := (尺寸相比.讀(句[:m.start()]) or 東西多大.讀(句[:m.start()]))) and (乙 := (尺寸相比.讀((後 := (句[m.end()].upper() + 句[m.end() + 1:]))) or 東西多大.讀(後))):
            return _接兩半(句, m.end(), 甲, 乙)
    if set(re.findall('[a-z]+', 句.lower())) & 切成幾份.動詞們():
        return 切成幾份.讀(句)
    return []

def _接兩半(句: str, 起: int, 甲: list, 乙: list) -> list:
    n, k = (sum((x.startswith('(源') for x in 甲)), sum((x.startswith('空｜') for x in 甲)))
    乙 = [re.sub('^\\((\\S+) (\\d+) ', lambda x: f'({x[1]} {int(x[2]) + n} ', re.sub('空(\\d+)', lambda x: f'空{int(x[1]) + k}', re.sub('@(\\d+)', lambda x: f'@{int(x[1]) + 起}', x))) for x in 乙]
    乙 = [x.replace(f'@{起} "{句[起].upper()}', f'@{起} "{句[起]}').replace(f'｜{句[起].upper()}', f'｜{句[起]}') if f'@{起}' in x else x for x in 乙]
    全 = 甲 + 乙
    return [x for x in 全 if x.startswith('(')] + [x for x in 全 if not x.startswith('(')]

def 剩下的說法(句: str) -> str:
    剩, *別 = 法._詞['剩']
    剩字 = '|'.join([*別, *(w for w in 查.用處的字('其餘') if not w.startswith('other'))])
    句 = re.sub(f'(?i)\\b(area|volume) of the (?:{剩字}) of (the [a-z]+)', f'\\1 of \\2 {剩}', 句)
    句 = re.sub(f'(?i)\\b(area|volume) of the (?:{剩字}) ([a-z]+)', f'\\1 of the \\2 {剩}', 句)
    句 = re.sub(f'(?i)\\bthe (?:{剩字}) (area|volume) of (the [a-z]+)', f'the \\1 of \\2 {剩}', 句)
    if (m := re.fullmatch('(?i)(?:how long is|what is(?: the length of)?) (?:the|its) diagonal(?: of (?P<誰>(?:the|this) [a-z ]+?))?(?P<尾> in [a-z]+)?\\s*\\?', 句.strip())):
        return f"What is the length of {('the diagonal of ' + m['誰'] if m['誰'] else 'its diagonal')}{m['尾'] or ''}?"
    if (m := re.fullmatch(f'(?i)what (?:area of|is the area of) (the [a-z ]+?)(?: (?:that|which) is| is)? not covered(?P<誰> by [a-z ]+?)?\\s*\\?', 句.strip())):
        return f"How much of {m[1]} is not covered{m['誰'] or ''}?"
    return re.sub(f'(?i)\\b(area|volume) of (the [a-z]+) (?:that|which) (?:is )?(?:{剩}|{剩字})(?= in\\b| is\\b|\\s*[.?]|$)', f'\\1 of \\2 {剩}', 句)

def _少圍的(句: str) -> list[str]:
    from 概念 import 只算幾邊
    if (形 := 只算幾邊.說形狀(句)):
        筆 = 一句(句, '幾何量')
        尾 = _詞尾(句, 形[0])
        筆.寫('尺寸', 筆.名(形[0], 尾) if ' ' in 句[形[0]:尾] else _名位(筆, 句[形[0]:尾].lower(), 形[0]), '形' + 形[1], '沒寫', '1', 角色='形狀', 依=tuple((d for d in 筆.數 if d.值 == '1')))
        return _交代(筆)
    if (各邊 := 只算幾邊.各邊多長(句)):
        筆 = 一句(句, '幾何量')
        地 = 筆.空('東西') if 各邊[0] is None else 筆.名(各邊[0], _詞尾(句, 各邊[0]))
        if len(各邊[1]) == 3 and 各邊[0] is not None:
            筆.寫('尺寸', 地, '形triangle', '沒寫', '1', 角色='形狀')
        字的 = tuple((d for d in 筆.數 if not d.字[0].isdigit()))
        for 位, 單位 in 各邊[1]:
            單 = 筆.名(單位, _詞尾(句, 單位))
            筆.寫('尺寸', 地, '邊', 單.字, next((d for d in 筆.數 if d.位 == 位)), 角色='尺寸', 依=(單, *字的))
        return _交代(筆)
    if (每邊 := 只算幾邊.每邊多長(句)) and (每邊[0] is not None or not 只算幾邊.前面數過邊.get()):
        筆 = 一句(句, '幾何量')
        地, 單 = (筆.名(位, _詞尾(句, 位)) if 位 is not None else 空 for 位, 空 in ((每邊[0], 筆.空('東西') if 每邊[0] is None else None), (每邊[2], None)))
        筆.寫('尺寸', 地, 每邊[3] if 每邊[3] != '邊' else '每一邊' if 每邊[0] is not None and 法.單位單數(地.字.lower()) in 法.說尺寸的字('多邊') else '邊', 單.字 if 單 else '沒寫', next((d for d in 筆.數 if d.位 == 每邊[1])), 角色='尺寸', 依=(*(d for d in 筆.數 if not d.字[0].isdigit() and d.字 != 'x'), *([單] if 單 else [])))
        return _交代(筆)
    if (圍 := 只算幾邊.圍了誰(句)):
        筆 = 一句(句, '幾何量')
        籬, 地 = (筆.名(位, _詞尾(句, 位)) for 位 in 圍[:2])
        if 圍[2]:
            筆.寫('尺寸', 地, '形' + 圍[2], '沒寫', '1', 角色='形狀')
        筆.寫('圍', 籬, 地, 角色='圍起來', 依=tuple(筆.數))
        return _交代(筆)
    if not 只算幾邊.少圍的(句):
        return []
    靠, 門們 = (只算幾邊.靠著的(句), 只算幾邊.門們(句))
    筆 = 一句(句, '幾何量')
    數 = {d.位: d for d in 筆.數}
    字的 = tuple((d for d in 筆.數 if not d.字[0].isdigit()))
    if 靠:
        邊 = 筆.名(*re.search('(?i)\\bsides?\\b', 句).span())
        量 = None if 門們 else re.search('(?i)\\b(\\d[\\d./]*)[- ]([a-z]+)(?:[- ](?:long|wide))? sides?\\b', 句)
        件 = 字的 or tuple((d for d in 筆.數 if d.值 == str(靠[1]) and d.位 < 邊.位))
        for _ in range(靠[1] if 量 else 0):
            單 = 筆.名(*量.span(2))
            筆.寫('尺寸', 邊, '缺口', 單.字, 數[量.start(1)], 角色='沒圍的一段', 依=(*件, 單))
        if not 量:
            筆.寫('尺寸', 邊, '不圍', {'長邊': '長', '短邊': '寬'}.get(靠[0], '邊') if 靠[1] else '沒寫', str(靠[1] or 1), 角色='沒圍的一段', 依=件)
    for 幾, 位, 單位 in 門們:
        單 = 筆.名(單位, re.compile('[A-Za-z]+').match(句, 單位).end())
        門 = 筆.名(*next((m.span() for m in re.finditer('[a-z]+', 句) if 法.是缺口(法.單位單數(m[0])))))
        件 = tuple((d for d in 筆.數 if d.值 in (str(幾), str(sum((x[0] for x in 門們)))) and d.位 not in {x[1] for x in 門們}))
        for _ in range(幾):
            筆.寫('尺寸', 門, '缺口', 單.字, 數[位], 角色='沒圍的一段', 依=(*字的, *(d for d in 件 if d not in 字的), 單))
    return _交代(筆)

def _後半圍一圈(句: str) -> list[str]:
    for m in re.finditer(', (?:with|and) (?=an? )', 句):
        後 = 句[m.end()].upper() + 句[m.end() + 1:]
        if (乙 := _圍一圈(後)) and any(('環寬' in x for x in 乙)) and (甲 := 讀(句[:m.start()] + '.')) and (not any((x.startswith('不懂') for x in 甲))):
            return _接兩半(句, m.end(), 甲, 乙)
    return []

def _塗幾面(句: str) -> list[str]:
    import 接基本行
    from 概念 import 圍一圈, 塗幾面
    底 = 接基本行.基本行(句)
    if (問的 := 塗幾面.問(底)):
        筆 = 一句(句, '幾何量')
        單 = 筆.名(句.index('square '), int(問的[0]['位']) + len(問的[0]['原字'])) if 問的[0] else None
        筆.寫('尺寸', 筆.空('東西'), 問的[1], 單.字.replace(' ', '_') if 單 else '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='尺寸', 依=((單,) if 單 else ()) + tuple((d for d in 筆.數 if d.字 != 'x')))
        return _交代(筆)
    if not (得 := 塗幾面.看(底)):
        return []
    東西, 幾, 值, 不塗 = 得
    筆 = 一句(句, '幾何量')
    其 = re.search('\\b(?:it|its)\\b', 句, re.I)
    誰 = 筆.名(int(東西['位']), _詞尾(句, int(東西['位']))) if 東西 else 筆.空('東西', 其.start(), 其[0]) if 其 else 筆.空('東西')
    幾格 = next((d for d in 筆.數 if d.位 == int(幾[0]['位'])), None)
    多 = [d for d in 筆.數 if d is not 幾格 and d.值 is not None and d.字[0].isdigit() and (d.字.lower() not in ('a', 'an', 'one'))]
    單 = re.compile('[ -]([a-z]+)').match(句, 多[0].位 + len(多[0].字)) if len(多) == 1 else None
    if len(多) > 1 or (多 and (not (單 and 圍一圈.是長度(單[1]) and re.search('\\b(?:side|sides|edge|edges)\\b', 句)))):
        return []
    格 = lambda w: 筆.名(*re.search(f'\\b{w}\\b', 句).span())
    筆.寫('尺寸', 誰, '幾面', '沒寫', 幾格 if 幾格 and 幾格.值 == str(值) else str(值), 角色='尺寸', 依=(*(d for d in 筆.數 if d not in 多 and (d is not 幾格 or d.值 != str(值))), *(格(w) for w in 不塗)))
    if 多:
        單 = 筆.名(*單.span(1))
        筆.寫('尺寸', 誰, '邊', 單.字, 多[0], 角色='尺寸', 依=(單,))
    return _交代(筆)

def _挖掉(句: str) -> list[str]:
    import 接基本行
    from 概念 import 挖掉
    if not (得 := 挖掉.看(接基本行.基本行(句))):
        return []
    小, 小邊, 整, 整邊 = 得
    筆 = 一句(句, '幾何量')

    def 名(d):
        起 = int(d['位'])
        前 = re.search('(?:^|(?<=\\s))(interior|inner|smaller|small|larger|large|bigger|big) $', 句[:起])
        return 筆.名(前.start(1) if 前 else 起, int(d['位']) + len(d['原字']))
    其 = re.search('\\bits?\\b', 句)
    塊 = 名(整) if 整 else 筆.空('東西', 其.start(), 其[0]) if 其 else 筆.空('東西')
    小名 = 名(小)
    for 物, 邊 in ((塊, 整邊), (小名, 小邊)):
        if 邊:
            單 = 筆.名(int(邊[1]['位']), int(邊[1]['位']) + len(邊[1]['原字']))
            筆.寫('尺寸', 物, '邊', 單.字, next((d for d in 筆.數 if d.位 == int(邊[0]['位']))), 角色='尺寸', 依=(單,))
    筆.寫('佔', 塊, 小名, '整塊', '1', 角色='挖掉', 依=tuple((d for d in 筆.數 if d.值 is None)))
    return _交代(筆)

def _鋪滿(句: str) -> list[str]:
    import 接基本行
    from 概念 import 鋪滿
    if not (得 := 鋪滿.看(接基本行.基本行(句))):
        return []
    地, 地邊, 片, 片邊 = 得
    筆 = 一句(句, '幾何量')
    格 = lambda d: 筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    數 = lambda n: next((d for d in 筆.數 if d.位 == int(n['位'])))
    其 = re.search('\\bit\\b', 句, re.I)
    塊 = 格(地) if 地 else 筆.空('東西', 其.start(), 其[0]) if 其 else 筆.空('東西')
    if 地邊:
        單 = 格(地邊[1])
        筆.寫('尺寸', 塊, '邊', 單.字, 數(地邊[0]), 角色='尺寸', 依=(單,))
    單 = 格(片邊[1])
    筆.寫('切', 塊, 格(片), 單.字, 數(片邊[0]), 角色='鋪滿', 依=(單, *(d for d in 筆.數 if d.值 is None)))
    return _交代(筆)

def _幾塊合問(句: str) -> list[str]:
    import 接基本行
    from 概念 import 幾塊合問
    if not (得 := 幾塊合問.問(接基本行.基本行(句))):
        return []
    種, 們, 幾, 單, 圍 = 得
    if not 圍 and any((x.startswith('(尺寸合 ') for x in _通用(句))):
        return []
    筆 = 一句(句, '幾何量')
    格 = lambda d: 筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    x, 物 = (next((d for d in 筆.數 if d.字 == 'x')), 格(們))
    m = re.search(f'\\bx (square [a-z]+)|\\bin (square [a-z]+)', 句)
    單 = 筆.名(*m.span(1 if m[1] else 2)) if m and 種 == '面積' else 格(單) if 單 else None
    依 = (*((單,) if 單 else ()), *(d for d in 筆.數 if d is not x))
    if 圍:
        筆.寫('圍', 格(圍), 物, 角色='圍起來')
        筆.寫('尺寸', 格(圍), '圍長', 單.字 if 單 else '沒寫', x, 角色='尺寸', 依=依)
    else:
        筆.寫('尺寸', 物, 種, 單.字.replace(' ', '_') if 單 else '沒寫', x, 角色='尺寸', 依=依)
    return _交代(筆)

def _邊變幾倍(句: str) -> list[str]:
    import 接基本行
    from 概念 import 邊變幾倍
    底 = 接基本行.基本行(句)
    if (差 := 邊變幾倍.問差(底)):
        筆 = 一句(句, '幾何量')
        種, 塊, 單 = 差
        m = re.search(' in ((?:square |cubic )?[a-z]+) is x\\.$', 句) if 單 else None
        依 = (筆.名(*m.span(1)),) if m else ()
        筆.寫('尺寸', 筆.名(int(塊['位']), int(塊['位']) + len(塊['原字'])) if 塊 else 筆.空('東西'), 種 + '差', m[1].replace(' ', '_') if m else '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='尺寸', 依=依)
        return _交代(筆)
    問的 = 邊變幾倍.問(底)
    得 = None if 問的 else 邊變幾倍.看(底)
    if not 問的 and (not 得):
        return []
    筆 = 一句(句, '幾何量')
    if 問的:
        筆.寫('尺寸', 筆.空('東西'), 問的 + '變', '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='尺寸')
        return _交代(筆)
    格們, 倍, 塊, 寫 = 得
    格 = lambda d: 筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    數 = next((d for d in 筆.數 if d.位 == int(寫['位'])), None)
    誰 = 格(塊) if 塊 else 筆.空('東西')
    for 種 in 格們:
        筆.寫('尺寸', 誰, 種 + '變', '沒寫', 數 or str(倍), 角色='尺寸', 依=(*(() if 數 else (格(寫),)), *(d for d in 筆.數 if d.字.lower() in {'both', *查.用處的字('全部'), *查.用處的字('每一個')})))
    return _交代(筆)

def _稜架(句: str) -> list[str]:
    import 接基本行
    from 概念 import 圍一圈, 稜架
    底 = 接基本行.基本行(句)
    if (說 := 稜架.說稜(底)):
        筆 = 一句(句, '幾何量')
        物, 數, 單, 稜 = 說
        名 = 筆.名(int(物['位']), _詞尾(句, int(物['位'])))
        數格 = next((d for d in 筆.數 if d.位 == int(數['位'])))
        if 單:
            單 = 筆.名(int(單['位']), int(單['位']) + len(單['原字']))
            筆.寫('尺寸', 名, '一條邊' if 物['原形'] not in ('cube', 'square') else '邊', 單.字, 數格, 角色='尺寸', 依=(單, *(d for d in 筆.數 if d.字.lower() in 查.用處的字('每一個'))))
        else:
            筆.寫('量', 名, 筆.名(int(稜['位']), int(稜['位']) + len(稜['原字'])), 數格, 角色='有')
        return _交代(筆)
    問的 = 稜架.問(底)
    得 = None if 問的 else 稜架.看(底)
    if not 問的 and (not 得):
        return []
    筆 = 一句(句, '幾何量')
    格 = lambda d: 筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    if 問的:
        單 = 格(問的[0])
        筆.寫('尺寸', 格(問的[1]) if 問的[1] else 筆.空('東西'), '稜和', 單.字, next((d for d in 筆.數 if d.字 == 'x')), 角色='尺寸', 依=(單, *(d for d in 筆.數 if d.字 != 'x')))
        return _交代(筆)
    多 = [d for d in 筆.數 if d.字[0].isdigit()]
    單 = re.compile('[ -]([a-z]+)').match(句, 多[0].位 + len(多[0].字)) if len(多) == 1 else None
    if len(多) > 1 or (多 and (not (單 and 圍一圈.是長度(單[1]) and re.search('\\b(?:sides?|edges?)\\b', 句)))):
        return []
    筆.寫('尺寸', 格(得[0]), '沿稜', '沒寫', '1', 角色='尺寸', 依=(*([格(得[1])] if 得[1] else []), *(d for d in 筆.數 if d not in 多)))
    if 多 and (not 得[1]):
        return []
    if 多:
        單 = 筆.名(*單.span(1))
        筆.寫('尺寸', 格(得[1]), '邊', 單.字, 多[0], 角色='尺寸', 依=(單,))
        if 得[0] is 得[1] and any((m['號'] == 得[1]['號'] and 法.圖形是哪種(m['修'].lower()) == '正方體' for m in 螺旋語.取欄(底, '修'))):
            筆.寫('尺寸', 格(得[1]), '形正方體', '沒寫', '1', 角色='尺寸')
    return _交代(筆)

def _沿邊放(句: str) -> list[str]:
    import 接基本行
    from 概念 import 沿邊放
    底 = 接基本行.基本行(句)
    if (問的 := 沿邊放.問(底)):
        筆 = 一句(句, '幾何量')
        物, 地 = (筆.名(int(d['位']), int(d['位']) + len(d['原字'])) for d in 問的)
        筆.寫('量', 地, 物, next((d for d in 筆.數 if d.字 == 'x')), 角色='有')
        return _交代(筆)
    if not (得 := 沿邊放.看(底)):
        return []
    物, 地, 們, 角上 = 得
    筆 = 一句(句, '幾何量')
    格 = lambda d: 筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    數 = {d.位: d for d in 筆.數}
    有數 = {int(n['位']) for n, _ in 們 if n}
    if not 有數 <= {*數}:
        return []
    別的 = tuple((d for d in 筆.數 if d.位 not in 有數))
    for n, 幾邊 in 們:
        筆.寫('沿邊', 格(物), 格(地) if 地 else 筆.空('東西'), 數[int(n['位'])] if n else '沒寫', str(幾邊) if 幾邊 else '沒寫', 角上 if isinstance(角上, str) else '算' if 角上 else '沒寫', 角色='有', 依=別的)
        別的 = ()
    return _交代(筆)

def _圍一圈(句: str) -> list[str]:
    import 接基本行
    from 概念 import 圍一圈
    底 = 接基本行.基本行(句)
    if (繞 := 圍一圈.繞幾圈(底)):
        筆 = 一句(句, '幾何量')
        繩, 地 = (筆.名(int(d['位']), int(d['位']) + len(d['原字'])) if d else None for d in 繞[:2])
        其 = re.search('\\bits?\\b', 句)
        圈 = next((d for d in 筆.數 if d.位 == int(繞[2]['位'])), None)
        塊 = 地 or (筆.空('東西', 其.start(), 其[0]) if 其 else 筆.空('東西'))
        邊長 = [(d, m) for d in 筆.數 if d is not 圈 and d.字[0].isdigit() and (m := re.compile('[ -]([a-z]+)').match(句, d.位 + len(d.字))) and 圍一圈.是長度(m[1])]
        筆.寫('圍', 繩, 塊, 角色='圍起來', 依=tuple((d for d in 筆.數 if d is not 圈 and d not in [x for x, _ in 邊長])))
        for d, m in 邊長:
            單 = 筆.名(*m.span(1))
            筆.寫('尺寸', 塊, '邊', 單.字, d, 角色='尺寸', 依=(單,))
        筆.寫('尺寸', 繩, '圈數', '沒寫', 圈 or 繞[2]['值'].strip('*'), 角色='尺寸')
        return _交代(筆)
    得, 求 = (圍一圈.看(底), 圍一圈.問(底))
    if not 得 and (not 求):
        return []
    筆 = 一句(句, '幾何量')
    格 = lambda d, 鍵: 筆.名(int(d['位']), int(d['位']) + len(d[鍵]))
    if 求:
        種, 們 = 求
        x = next((d for d in 筆.數 if d.字 == 'x'))
        m = re.search(f'\\bx ({_單})', 句)
        單 = 筆.名(*m.span(1)) if m and 圍一圈.是長度(m[1].split()[-1]) else None
        單字 = 單.字.replace(' ', '_') if 單 else '沒寫'
        依 = (單,) if 單 else ()
        if 種 == '合':
            筆.寫('尺寸合', *(格(d, '原字') for d in 們), '面積', 單字, x, 角色='尺寸', 依=依)
        else:
            筆.寫('尺寸', 格(們[-1], '原字') if 們 else 筆.空('東西'), 種, 單字, x, 角色='尺寸', 依=依)
        return _交代(筆)
    圈, 寬, 單, 內, 裡外 = 得
    圈 = 格(圈, '原字')
    if 寬:
        單 = 格(單, '原字' if '原字' in 單 else '修')
        數 = next((d for d in 筆.數 if d.位 == int(寬['位'])), None)
        if 數 is None:
            return []
        筆.寫('尺寸', 圈, '環寬' if 裡外 == '外' else '內環寬', 單.字, 數, 角色='尺寸', 依=(單, *(d for d in 筆.數 if d != 數)))
    筆.寫('圍', 圈, 格(內, '原字') if 內 and '原形' in 內 else 筆.空('東西'), 角色='圍起來')
    return _交代(筆)

def _折成形狀(句: str) -> list[str]:
    import 接基本行
    from 概念 import 折成形狀
    if not (得 := 折成形狀.看(接基本行.基本行(句))):
        return []
    筆 = 一句(句, '幾何量')
    料, 形, 長, 幾個 = 得
    料 = 筆.空('東西') if not 料 else 筆.名(int(料['位']), int(料['位']) + len(料['原字'])) if '原形' in 料 else 筆.空('東西', int(料['位']), 料['原字'])
    形 = 筆.名(int(形['位']), int(形['位']) + len(形['原字']))
    數 = next((d for d in 筆.數 if d.位 == int(長[0]['位']))) if 長 else None
    if 長:
        單 = 筆.名(int(長[1]['位']), int(長[1]['位']) + len(長[1]['原字']))
        筆.寫('尺寸', 料, '長', 單.字, 數, 角色='尺寸', 依=(單,))
    for _ in range(int(幾個['值']) if isinstance(幾個, dict) else 1):
        筆.寫('圍', 料, 形, 角色={'每': '一個一個圍', '盡量': '圍到不夠'}.get(幾個 if isinstance(幾個, str) else '', '圍起來'), 依=tuple((d for d in 筆.數 if d is not 數)))
    return _交代(筆)

def _挖幾個(句: str) -> list[str]:
    from 概念 import 形狀的說法
    if not (得 := 形狀的說法.挖幾個(句)):
        return []
    筆 = 一句(句, '幾何量')
    筆.寫('佔', 筆.名(*得[2]) if 得[2] else 筆.空('東西', 得[3], 'it'), 筆.名(*得[1]), '整塊', next((d for d in 筆.數 if d.位 == 得[0])), 角色='挖掉')
    return _交代(筆)

def _拼成(句: str) -> list[str]:
    from 概念 import 拼起來
    if not (得 := 拼起來.組成(句)):
        return []
    整, 塊, 幾 = 得
    筆 = 一句(句, '幾何量')
    筆.寫('佔', 筆.名(*整), 筆.名(*塊), '一部分', '1' if 幾 is None else next((d for d in 筆.數 if d.位 == 幾)), 角色='組成')
    return _交代(筆)

def _全部多大(句: str) -> list[str]:
    import 接基本行
    from 概念 import 拼起來
    if (定 := 拼起來.固定問法(句)):
        筆 = 一句(句, '幾何量')
        單 = 筆.名(*定[1]) if 定[1] else None
        筆.寫('尺寸', 筆.空('東西'), 定[0], 單.字.replace(' ', '_') if 單 else '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='尺寸', 依=(*((單,) if 單 else ()), *(d for d in 筆.數 if d.位 == 定[2])))
        return _交代(筆)
    if not (得 := 拼起來.全部(接基本行.基本行(句))):
        return []
    種, 單 = 得
    筆 = 一句(句, '幾何量')
    m = re.search('\\bx ((?:square|cubic) [a-z]+)|\\bin ((?:square|cubic) [a-z]+)', 句) if 單 else None
    單 = 筆.名(*m.span(1 if m[1] else 2)) if m else None
    if 種 == '長' and (m := re.search('\\bx ([a-z]+)\\.$|\\bin ([a-z]+) is x\\.$', 句)):
        單 = 筆.名(*m.span(1 if m[1] else 2))
    筆.寫('尺寸', '外', 種, 單.字.replace(' ', '_') if 單 else '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='全部', 依=(單,) if 單 else ())
    return _交代(筆)
_沿著排 = re.compile('^x (?P<塊>[a-z]+s) are needed along the (?:(?:longer|long|shorter|short) side|(?:length|width)(?: of the [a-z]+(?: [a-z]+)?)?)\\.$')

def _沿邊排幾個(句: str) -> list[str]:
    if not (m := _沿著排.match(句)):
        return []
    筆 = 一句(句, '幾何量')
    筆.寫('尺寸', 筆.名(*m.span('塊')), '個數', '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='切小塊')
    return _交代(筆)

def 讀(句: str) -> list[str]:
    if (行們 := _沿邊排幾個(句)):
        return 行們
    if re.search('\\bsides? .*\\b(?:longer|shorter)\\b', 句) and (比 := 尺寸相比.讀(句)):
        return 比
    if (行們 := (_圍一圈(句) or _後半圍一圈(句) or _塗幾面(句) or _沿邊放(句) or _稜架(句) or _折成形狀(句) or _挖掉(句) or _鋪滿(句) or _全部多大(句) or _幾塊合問(句) or _邊變幾倍(句) or _拼成(句) or _挖幾個(句))):
        return 行們
    if (說 := (形狀的邊.說兩邊(句) or 面和底.讀(句) or _少圍的(句))):
        return 說
    if (m := re.fullmatch('It is cut into (x) ([a-z]+)\\.', 句)):
        筆 = 一句(句, '幾何量')
        筆.寫('尺寸', 筆.名(*m.span(2)), '個數', '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='切小塊')
        return _交代(筆)
    if (m := re.fullmatch('The water in it is (x) ((?:cubic )?[a-z]+)\\.', 句)):
        筆 = 一句(句, '幾何量')
        單 = 筆.名(*m.span(2))
        筆.寫('尺寸', 筆.空('東西'), '水量', m[2].replace(' ', '_'), next((d for d in 筆.數 if d.字 == 'x')), 角色='尺寸', 依=(單,))
        return _交代(筆)
    if 剩下的說法(句) != 句:
        return []
    行們 = 認.讀(句)
    if not 行們:
        return _通用(句)
    if 行們[0].startswith('不懂'):
        return 行們
    if any(('"幾分滿"' in x or re.search('^\\(比較 .* 水量 體積 倍 ', x) for x in 行們)) and 占位讀者.讀(句):
        return []
    if (又 := next((_拆行(x)[2] for x in 行們 if '同一筆' in x), None)):
        行們 = [re.sub('(\\(移轉 #\\d+ )空\\d+', lambda m: m[1] + 又, x) for x in 行們]
    事 = [x for x in 行們 if x.startswith('(')]
    if re.search('(?i)\\b(?:can|could) (?:hold|contain)\\b|\\bcapacity\\b|\\bholds up to\\b', 句) and (not re.search('\\bx\\b', 句)):
        return []
    if len(事) == 1 and (' 水量 ' in 事[0] and re.search('(?i)\\bof (?:[a-z]+)', 句) or ' 個數 ' in 事[0]) and 事[0].startswith('(量'):
        return []
    try:
        if len(事) == 1 and 事[0].startswith('(率'):
            return _比例(句)
        if re.search('(?i)\\banother\\b(?! side)', 句):
            raise _放不下('another')
        手 = _寫手(句, 行們)
        for x in 事:
            手.一行(x)
        return _交代(手.筆)
    except _不是地:
        return []
    except _放不下 as e:
        return _通用(句) or 一句(句, '幾何量').不懂(f'還沒有寫法：{e}')
