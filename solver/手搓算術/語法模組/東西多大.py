# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 尺寸句 as 法
import 文法部件
from 讀者寫行 import 一句, 字表
_單字 = '(?:(?:square|sq\\.?|cubic|cu\\.?)[ -])?[A-Za-z]+'
_是 = '(?:each (?:is|are|measures?|measured)|(?:is|are|measures?) each|is|are|was|were|will be|measures?|measured|has (?:(?:internal|inside|inner|interior) )?dimensions of|have dimensions of|has sides of|has edges of|has|had|has an area of|has an area equal to)'
_冠 = '(?:an?|the|his|her|their|its|my|our|one|this|that|each|every)'
_名字 = "(?:[A-Z][a-z]+ [A-Z](?![A-Za-z])|[A-Za-z][A-Za-z'’-]*)(?: (?:of )?[a-z][a-z'’-]*){0,3}?"
_地方 = "(?: out back| in (?:(?:Mrs?|Ms|Dr)\\.? )?[A-Z][a-z]+'s [a-z]+| (?:in|on|at|near|behind|in front of|outside|next to) (?:the|his|her|their|its|my|a|an|that same|this)(?: [a-z']+){1,2}?(?: of (?:his|her|the|their) [a-z]+)?)?"
_做 = '|'.join(sorted((*法._詞['做出'], 'draws', 'drew', 'draw', 'made', 'creates', 'created', 'constructed', 'constructs', 'assembled', 'wants to build', 'wants to make', 'wants to paint', 'needs to make', 'needs to build', 'needs to paint', 'needs to cover', 'decides to build', 'decided to build', 'is making', 'sees', 'saw', 'uses', 'used', 'have', 'had', 'buys', 'rents', 'carves', 'carved'), key=len, reverse=True))
_人 = '(?:You|(?:(?:Mrs?|Ms|Dr)\\.? )?[A-Z][a-z]+|(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er) [a-z]+)'
_站 = [re.compile(x) for x in (f'^(?P<冠>{_冠} )?(?P<主>{_名字})(?P<地>{_地方}),? (?P<是>{_是}) (?P<多>.+)$'.replace(f'(?P<冠>{_冠} )', f'(?P<冠>(?i:{_冠}) )'), f'^(?P<代>It|They|He|She) (?P<是>{_是}) (?P<多>.+)$', f'^There (?:is|was) (?P<冠>an? )(?P<主>{_名字})(?P<地>{_地方}),? (?P<連>that|which) (?P<是>{_是}) (?P<多>.+)$', f"^(?P<人>{_人}) (?P<做>{_做}) (?P<冠>{_冠} )(?P<主>{_名字})(?P<地>{_地方}),? (?P<連>that|which)(?: |(?='s))(?P<是>{_是}|'s) (?P<多>.+)$", f'^(?P<人>{_人}) (?P<做>{_做}) (?P<冠>{_冠} )(?P<主>{_名字}) (?P<多>\\d.+)$', f'^(?P<人>{_人}) (?P<做>{_做}) (?P<冠>an? )(?P<前>\\d\\S*[ -](?:[a-z]+[ -])?(?:by|x) ?-?\\d\\S*[ -][a-z]+|\\d\\S* [a-z]+ (?:long|wide|tall|high))[ ,](?P<主>{_名字})$')]
_面字 = '(?: (?P<大>large|big|in size|in area|of (?:space|land|area)))?'

def _量(筆, d):
    起 = d.位 + len(d.字)
    m = re.match(f'[ -]?({_單字})', 筆.句[起:])
    for 字 in (m[1], m[1].split()[0]) if m else ():
        try:
            u = 法._記號(f'¿ {字}')
        except Exception:
            continue
        if len(u) == 1 and u[0][0] == '量' and u[0][2]:
            頭 = 起 + m.start(1)
            return (筆.名(頭, 頭 + len(字)), u[0][2][3], 頭 + len(字))
    return None

def _多大(筆, 起, 迄):
    句, 件, 看過, p = (筆.句, [], [], 起)
    while p < 迄:
        d = next((d for d in 筆.數 if d.位 == p and d.值 is not None), None)
        if d is None:
            return None
        量, 後 = (_量(筆, d), p + len(d.字))
        單, 維 = (None, 0)
        if 量:
            單, 維, 後 = 量
        形 = None
        if (m := re.match(' (long|wide|broad|high|tall|deep|thick)\\b', 句[後:迄])):
            形 = m[1]
            看過.append(('哪種', 後 + 1, 後 + m.end()))
            後 += m.end()
        elif (m := re.match(' in (length|width|height|depth)\\b', 句[後:迄])):
            形 = m[1]
            看過.append(('哪種', 後 + 4, 後 + m.end()))
            後 += m.end()
        elif (m := re.match(' (?:on|per|to) (?:each |a )?(side)\\b', 句[後:迄])):
            形 = 'side'
            看過 += [('哪種', 後 + 1 + k.start(), 後 + 1 + k.end()) for k in re.finditer('\\S+', 句[後 + 1:後 + m.end()])]
            後 += m.end()
        elif 維 == 2 and (m := re.match(_面字, 句[後:迄])) and m['大']:
            看過.append(('哪種', 後 + 1, 後 + m.end()))
            後 += m.end()
        件.append((d, 單, 維, 形))
        if 後 >= 迄:
            break
        m = re.match('(?:,? and |, | by |-by-| ?[x*×] ?)', 句[後:迄])
        if not m:
            return None
        if m[0].strip() in ('x', '*', '×'):
            看過.append(('乘', 後 + m.start() + m[0].index(m[0].strip()), 後 + m.start() + m[0].index(m[0].strip()) + 1))
        件.append('乘' if 'and' not in m[0] and ',' not in m[0] else '又')
        p = 後 + m.end()
    量們, 接 = (件[::2], set(件[1::2]))
    if len(件) % 2 == 0 or not 量們 or len(量們) > 3 or (len(接) > 1):
        return None
    if 量們[-1][1] is None and 量們[-1][0].值 != 'x':
        return None
    末單, 末維 = 量們[-1][1:3]
    出 = []
    形們 = [x[3] for x in 量們]
    if len(量們) == 1:
        d, 單, 維, 形 = 量們[0]
        if 形 is None and 維 == 1 and re.search('has (?:sides|edges) of $', 句[:起]):
            形 = 'side'
        if 形 is None:
            return ([('面積', d, 單)], 看過) if 維 == 2 else None
        種 = '邊' if 形 == 'side' else {'length': '長', 'width': '寬', 'height': '高', 'depth': '高'}.get(形) or 法._詞['形'][形]
        return ([(種, d, 單)], 看過) if 維 in (0, 1) else None
    if any((x[2] not in (0, 1) for x in 量們)) or any((x[1] is None and x[2] == 0 and (接 == {'又'}) for x in 量們)):
        return None
    if all((x is None for x in 形們)) and 接 == {'乘'}:
        種們 = ['長', '寬', '高'][:len(量們)]
    else:
        表 = {'long': '長', 'length': '長', 'wide': '寬', 'broad': '寬', 'width': '寬', 'high': '高', 'tall': '高', 'height': '高', 'thick': '高', 'deep': '深', 'depth': '深'}
        種們 = [表.get(x) for x in 形們]
        if 種們.count(None) == 1 and 接 == {'乘'}:
            餘 = [x for x in ('長', '寬', '高')[:len(量們)] if x not in 種們]
            種們 = [x or (餘[0] if len(餘) == 1 else None) for x in 種們]
        if '深' in 種們:
            餘 = [x for x in ('高', '長', '寬') if x not in 種們]
            種們 = [餘[0] if x == '深' and (len(種們) == 3 or 餘[0] == '高') else x for x in 種們]
    if None in 種們 or '深' in 種們 or len(set(種們)) != len(種們):
        return None
    for 種, (d, 單, _維, _形) in zip(種們, 量們):
        出.append((種, d, 單 or 末單))
    return (出, 看過)
_屬字 = 'side length|edge length|length|width|height|depth|area|perimeter|volume|radius|diameter'

def _幾樣(筆, 起, 迄):
    件, 看過, p = ([], [], 起)
    while p < 迄:
        m = re.match(f'(?:an? |the )?(?P<屬>{_屬字}) (?P<接>of|measuring) ', 筆.句[p:迄])
        d = m and next((d for d in 筆.數 if d.位 == p + m.end() and d.值 not in (None, 'x')), None)
        量 = d and _量(筆, d)
        if not 量 or 量[1] != {'area': 2, 'volume': 3}.get(m['屬'], 1):
            return None
        件.append((法._詞['屬'][m['屬']], d, 量[0]))
        看過.append(('哪種', p + m.start('屬'), p + m.end('屬')))
        p = 量[2]
        if p < 迄:
            k = re.match(',? and |, ', 筆.句[p:迄])
            if not k:
                return None
            p += k.end()
    return (件, 看過) if 件 and len({x[0] for x in 件}) == len(件) else None

def _是實物(字):
    if 法._單數(字.lower()) in {*法._圖形名, 'rectangle'}:
        return True
    型 = set(文法部件.型別(字))
    return bool(型) and (not 型 <= {'時間', '度量', '錢', '單位'})
_屬 = re.compile(f"^(?:The (?:(?P<合>total|combined) )?(?P<屬>area|perimeter|boundary|side|shorter side|longer side|volume|length|width|height) of (?P<冠>(?i:{_冠}) )?(?P<主>{_名字})|(?:The |His |Her |Their )?(?P<主2>[A-Za-z][A-Za-z'’ -]*?['’]s? [a-z ]+?|[a-z ]+?)['’]s (?P<屬2>area|perimeter|volume|length|width|height)) (?P<是>is|was|equals|measures) (?P<數>\\S+)(?P<餘> .+)?$")

def _屬性多少(句, 尾):
    m = _屬.match(句[:尾])
    if not m:
        return []
    筆, g, h = (一句(句, '幾何量'), '主' if m['主'] else '主2', '屬' if m['屬'] else '屬2')
    每 = tuple((d for d in 筆.數 if d.值 is None and d.字.lower() in ('each', 'every')))
    數 = [d for d in 筆.數 if d not in 每 and (not (m['冠'] and d.位 == m.start('冠') and (d.字.lower() == 'one')))]
    if len(數) != 1 or 數[0].位 != m.start('數') or 數[0].值 is None or (m['冠'] is None and m['主'] and (not m['主'][0].isupper())) or (not _名字行(m[g], m['屬'] and (not m['冠']))):
        return []
    if m['屬'] == 'side' and (not {w.lower() for w in m[g].split()} & {*法._圖形名, *法._詞['形容'], 'rectangle'} - {'rectangular', 'rectangle'}):
        return []
    量 = _量(筆, 數[0])
    if (m['餘'] or '') and (not 量 or 量[2] != 尾) or (not m['餘'] and 數[0].值 != 'x'):
        return []
    單 = 量[0] if 量 else None
    筆.寫('尺寸', 筆.名(*m.span(g)), 法._詞['屬'][m[h]], 單.字.replace(' ', '_') if 單 else '沒寫', 數[0], 角色='尺寸', 依=(*((單,) if 單 else ()), *每))
    筆.用到組(m, 0, {h: '哪種', '是': '動', '合': '合計'})
    if (m['冠'] or '').strip().lower() == 'one':
        筆.用到('隨便一個', m.start('冠'), m.start('冠') + 3)
    if m[g].lower().startswith('other '):
        筆.用到('另外那一個', m.start(g), m.start(g) + 5)
    return 筆.行們

def 交代(筆, 說):
    格 = {i for x in 筆.行們 if x.startswith('(源') or x.startswith('空') for p, w in [*re.findall('\\(文 \\S+?@(\\d+) "([^"]*)"\\)', x), *((b, a) for a, b in re.findall('｜([^｜@]+)@(\\d+)｜', x))] for i in range(int(p), int(p) + len(w))}
    數位 = {i for d in 筆.數 for i in range(d.位, d.位 + len(d.字))}
    for m in re.finditer("[A-Za-z]+(?:[-'][A-Za-z]+)*", 筆.句):
        if m.start() not in 格 | 數位:
            筆.用到(說, *m.span())
    return 筆.行們
_佔 = re.compile(f'^(?:(?P<冠>(?i:{_冠}) ))?(?P<主>{_名字}) (?P<動>covers?|covered|takes? up|took up|occup(?:y|ies|ied)) (?P<多>\\S+[ -]{_單字}|(?:one|two|three|four|five)[ -][a-z]+s?|\\d+/\\d+|\\d+ ?(?:%|percent)) of (?P<冠2>(?i:{_冠}) )(?P<整>{_名字})$')
_裝滿 = re.compile(f'^(?P<多>\\S+ (?:cubic [a-z]+|liters?|gallons?|milliliters?)) of (?P<物>[a-z]+) (?P<動>fills?|will fill|can fill|(?:is|are) needed to fill) (?P<冠>(?i:{_冠}) )(?P<主>{_名字})$')
_蓋地 = re.compile(f'^(?:(?P<冠>(?i:{_冠}) ))?(?P<主>{_名字}) (?P<動>covers?|covered|takes? up|took up|occup(?:y|ies|ied)) (?P<多>\\S+[ -]{_單字}) of (?:the )?(?P<地>ground|land)$')

def _佔或裝滿(句, 尾):
    if (m := _蓋地.match(句[:尾])) and _名字行(m['主']):
        筆 = 一句(句, '幾何量')
        d = next((d for d in 筆.數 if d.位 == m.start('多') and d.值 is not None), None)
        量 = d and _量(筆, d)
        if 量 and 量[1] == 2 and (量[2] == m.end('多')) and (len(筆.數) == 1):
            筆.寫('尺寸', 筆.名(*m.span('主')), '面積', 量[0].字.replace(' ', '_').replace('-', '_'), d, 角色='尺寸', 依=(量[0],))
            return 交代(筆, '尺寸的說法')
    for 式 in (_佔, _裝滿):
        m = 式.match(句[:尾])
        if not m or not _名字行(m['主']) or (not _名字行(m.groupdict().get('整') or 'a')):
            continue
        筆 = 一句(句, '幾何量')
        d = next((d for d in 筆.數 if d.位 == m.start('多') and d.值 is not None), None)
        if 式 is _佔 and d and ('/' in str(d.值)) and (0 < F(d.值) < 1) and (len(d.字.rstrip()) >= m.end('多') - m.start('多') - 8) and (len(筆.數) == 1):
            筆.寫('佔', 筆.名(*m.span('整')), 筆.名(*m.span('主')), '全部的', d, 角色='佔掉幾分之幾')
            return 交代(筆, '尺寸的說法')
        量 = d and _量(筆, d)
        每 = tuple((x for x in 筆.數 if x.值 is None and x.字.lower() in ('each', 'every')))
        if not 量 or 量[2] != m.end('多') or 每 or [x for x in 筆.數 if x is not d]:
            continue
        單 = 量[0].字.replace(' ', '_').replace('-', '_')
        if 式 is _佔:
            if 量[1] != 2:
                continue
            筆.寫('佔', 筆.名(*m.span('整')), 筆.名(*m.span('主')), 單, d, 角色='佔掉', 依=(量[0],))
        else:
            筆.寫('尺寸', 筆.名(*m.span('主')), '體積', 單, d, 角色='尺寸', 依=(量[0],))
        return 交代(筆, '尺寸的說法')
    return []

def _名字行(主, 專名=False):
    詞 = 主.split(' ')
    虛 = {*字表()['不能當作看過就好的字'], *字表()['虛字'], *字表()['代名詞'], *字表()['名字裡不能丟的字'], *法.圍名禁詞(), 'now', 'today', 'area', 'perimeter', 'volume', 'length', 'width', 'height', 'side', 'sides', 'base', 'radius', 'diagonal', 'hypotenuse', 'scale', 'map', 'water', 'out', 'back'} - {'of', 'a', 'an', 'the', 'one', 'old', 'heavy'}
    if 詞[0].lower() == 'other' and len(詞) > 1:
        詞 = 詞[1:]
    return not any((w.lower() in 虛 for w in 詞)) and 詞[-1] != 'of'

def 讀(句: str) -> list[str]:
    尾 = len(句.rstrip(' .'))
    if (m := re.fullmatch('The amount for the whole thing is (?P<值>x)(?: (?P<單>[a-z]+))?', 句[:尾])):
        筆 = 一句(句, '幾何量')
        筆.寫('尺寸', 筆.空('東西'), '用量', m['單'] or '沒寫', next((d for d in 筆.數 if d.字 == 'x')), 角色='用量', 依=(筆.名(*m.span('單')),) if m['單'] else ())
        return 交代(筆, '用量')
    if (行們 := (_屬性多少(句, 尾) or _佔或裝滿(句, 尾))):
        return 行們
    for 式 in _站:
        m = 式.match(句[:尾])
        if not m:
            continue
        組 = m.groupdict()
        筆 = 一句(句, '幾何量')
        每 = tuple((d for d in 筆.數 if d.值 is None and d.字.lower() in ('each', 'every')))
        起, 迄 = m.span('多') if 組.get('多') else m.span('前')
        起 += 8 * 句.startswith('exactly ', 起)
        for 後 in (' each', ' in size'):
            if 句[起:迄].endswith(後):
                迄 -= len(後)
        if (人 := (組.get('人') or '').split(' '))[0] and 組['做'] in ('has', 'have', 'had') and 人[-1][0].islower() and (not 文法部件._是人(人[-1])):
            continue
        量 = _幾樣(筆, 起, 迄) if 組.get('是') in ('has', 'had') else _多大(筆, 起, 迄)
        if not 量:
            continue
        件們, 看過 = 量
        用 = {d.位 for _, d, _ in 件們} | {d.位 for d in 每}
        主 = 組.get('主')
        一 = tuple((d for d in 筆.數 if 組.get('冠') and d.位 == m.start('冠') and (d.字.lower() == 'one')))
        if {d.位 for d in 筆.數} - 用 - {d.位 for d in 一}:
            continue
        if 主:
            詞 = 主.split(' ')
            代號 = re.fullmatch('[A-Z][a-z]+ [A-Z]', 主)
            if not _名字行(主) or not (代號 or (主[0].isupper() and len(詞) == 1 and (m.start('主') == 0) and (not 組.get('冠'))) or len(件們) > 1 or _是實物(詞[-1])):
                continue
            if not 組.get('冠') and (not (主[0].isupper() and (代號 or len(詞) == 1 or re.search("['’]s?$", 詞[0])))) or re.search('\\b(?:that|which|who)\\b', 組.get('地') or ''):
                continue
            誰 = 筆.名(*m.span('主'))
        else:
            誰 = 筆.空({'It': '東西', 'They': '誰或什麼'}.get(組['代'], '人'), m.start('代'), 組['代'])
        for k, (種, d, 單) in enumerate(件們):
            字 = '沒寫' if 單 is None else 單.字.replace(' ', '_').replace('-', '_')
            筆.寫('尺寸', 誰, 種, 字, d, 角色='尺寸', 依=(*(() if 單 is None else (單,)), *((*每, *一) if k == 0 else ())))
        筆.用到組(m, 0, {'是': '動', '地': '地方', '連': '接', '人': '誰做的', '做': '動'})
        for x in 看過:
            筆.用到(*x)
        if 句[:尾].endswith(' in size'):
            筆.用到('哪種', 尾 - 7, 尾)
        return 筆.行們
    return []
