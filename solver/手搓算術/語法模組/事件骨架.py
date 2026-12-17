# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
事件們 = {'洗衣': {'觸發': '\\b(?:wash(?:es|ed|ing)?|laundry|launder(?:s|ed|ing)?|dryer|washer|washing machine|dry(?:ing)? cycle|gentle cycle)\\b', '動': '(?:wash|dry|launder|fold|iron)', '量詞': '(?:piles?|loads?|batch(?:es)?|baskets?|cycles?)', '時單位': '(?:minutes?|hours?)', '角色': {'主': '做事的人', '件類': '要洗的東西（任何名詞）', '時長': '每類洗一次多久', '量詞數': '每類幾份（預設 1）'}, '關係': '總時長＝Σ 時長(件類)×量詞數(件類)；件類間 倍／差'}, '烘焙': {'觸發': '\\b(?:bake[sd]?|baking|baker|oven|cookies?|muffins?|cupcakes?|bread|loaf|loaves|pies?|cakes?)\\b', '量詞': '(?:batch(?:es)?|trays?|sheets?|pans?)', '角色': {'主': '烤的人', '件類': '烤的東西（任何名詞）', '量詞數': '幾盤／幾批'}, '關係': '（待補：每盤件數×盤數＝總件數，走 世界事實 率／整除）'}}
_數詞 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'a': 1, 'an': 1}
_倍詞 = {'twice': Fraction(2), 'double': Fraction(2), 'half': Fraction(1, 2), 'three times': Fraction(3), 'four times': Fraction(4), 'thrice': Fraction(3)}

def _事件(讀者):
    文 = getattr(讀者, '原文', '') or ''
    for 名, d in 事件們.items():
        if not all((k in d for k in ('動', '量詞', '時單位'))):
            continue
        if re.search(d['觸發'], 文, re.I):
            return (名, d)
    return (None, None)

def _類(w: str) -> str:
    import 每句出事實 as M
    return M._幹(w.lower())

def _狀(讀者):
    if not hasattr(讀者, '事件狀'):
        讀者.事件狀 = {'類們': [], '份': {}, '單': None}
    return 讀者.事件狀

def _時物(讀者, 類):
    return 讀者.簿.物號(f'{類} time')

def _主人(讀者):
    文 = getattr(讀者, '原文', '') or ''
    m = re.match('\\s*([A-Z][a-z]+)\\b', 文)
    return m.group(1) if m else 'They'

def 事件句(讀者, 句號, 句):
    名, d = _事件(讀者)
    if not d:
        return '【漏讀】不是已登記的事件'
    import 每句出事實 as M
    數 = M._數們(句)
    狀 = _狀(讀者)
    主 = _主人(讀者)
    人 = 讀者.簿.人號(主)
    s = 句.strip().rstrip('.')
    m = re.search('\\b' + d['量詞'] + '\\b.*?\\bwith (?P<列>(?:(?:a|an|one|two|three|\\d+) (?:' + d['量詞'] + ' )?(?:for|of) [a-z ]+?(?:,\\s*|\\s+and\\s+|,\\s*and\\s+|$))+)', s, re.I)
    if m:
        項們 = re.findall('(?P<n>a|an|one|two|three|\\d+) (?:' + d['量詞'] + ' )?(?:for|of) (?P<x>[a-z]+)', m.group('列'), re.I)
        if len(項們) >= 2:
            for n, x in 項們:
                狀['類們'].append(_類(x))
                狀['份'][_類(x)] = Fraction(_數詞.get(n.lower(), n) if not n.isdigit() else int(n))
            for x in 數:
                讀者.登記(句號, x, '份數', 主, 'pile', '事件量詞數', f'S{句號}.0')
            return None
    m = re.search('\\binto (?P<n>\\d+|two|three|four) ' + d['量詞'] + '\\s*:?\\s*(?P<列>[a-z ,]+)$', s, re.I)
    if m:
        項們 = [_類(w) for w in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m.group('列').strip()) if w.strip()]
        if len(項們) >= 2 and len(數) == 1 and (數[0][2] == len(項們)):
            for x in 項們:
                狀['類們'].append(x.split()[-1])
                狀['份'][x.split()[-1]] = Fraction(1)
            讀者.登記(句號, 數[0], '份數', 主, 'pile', '事件量詞數', f'S{句號}.0')
            return None
    m = re.match('^(?:The|Her|His|Their|A load of|Each load of|One load of) (?P<x>[a-z]+(?: [a-z]+)?) (?:take|takes|took|need|needs) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>' + d['時單位'] + ')(?: to ' + d['動'] + ')?$', s, re.I) or re.match('^It (?:takes|took) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>' + d['時單位'] + ') to ' + d['動'] + ' (?:the |her |his |their )?(?P<x>[a-z]+(?: [a-z]+)?)$', s, re.I) or re.match('^(?:Washing|Drying) (?:the |her |his )?(?P<x>[a-z]+(?: [a-z]+)?) (?:takes|took) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>' + d['時單位'] + ')$', s, re.I)
    if m and len(數) == 1:
        類 = _類(m['x'].split()[-1])
        if 類 not in 狀['類們']:
            狀['類們'].append(類)
            狀['份'].setdefault(類, Fraction(1))
        單 = M._幹(m['u'].lower())
        if 狀['單'] and 狀['單'] != 單:
            return '【漏讀】事件時長單位不一致'
        狀['單'] = 單
        讀者.量(句號, 數[0], 主, f'{類} time', '事件時長')
        return None
    m = re.match('^The (?P<x>[a-z]+) (?:take|takes|took) (?P<k>twice|half|double|thrice|three times|four times|\\d+ times) as long as (?:the )?(?P<y>[a-z]+)(?: to ' + d['動'] + ')?$', s, re.I)
    if m and (not 數) or (m and len(數) == 1 and re.match('\\d+ times', m['k'])):
        X, Y = (_類(m['x']), _類(m['y']))
        k = _倍詞.get(m['k'].lower()) or Fraction(int(m['k'].split()[0]))
        for 類 in (X, Y):
            if 類 not in 狀['類們']:
                狀['類們'].append(類)
                狀['份'].setdefault(類, Fraction(1))
        if 數:
            讀者.登記(句號, 數[0], '比較倍', 主, f'{X} time', '比較倍', f'S{句號}.0')
        ID = f'S{句號}.{len(讀者.簿.事實) + 1}'
        讀者.簿.事實.append(('比較', ID, 讀者.t, f'{人}.{_時物(讀者, X)}', f'{人}.{_時物(讀者, Y)}', _時物(讀者, X), '倍', k))
        讀者.見.update({(主, f'{X} time'), (主, f'{Y} time')})
        return None
    m = re.match('^The (?P<x>[a-z]+) (?:take|takes|took) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>' + d['時單位'] + ') (?P<w>less|more|fewer|longer|shorter)(?: time)?(?: to ' + d['動'] + ')? than (?:the )?(?P<y>[a-z]+)(?: (?:do|does|did))?$', s, re.I)
    if m and len(數) == 1:
        X, Y = (_類(m['x']), _類(m['y']))
        for 類 in (X, Y):
            if 類 not in 狀['類們']:
                狀['類們'].append(類)
                狀['份'].setdefault(類, Fraction(1))
        號 = -1 if m['w'].lower() in ('less', 'fewer', 'shorter') else 1
        ID = f'S{句號}.{len(讀者.簿.事實) + 1}'
        讀者.簿.事實.append(('比較', ID, 讀者.t, f'{人}.{_時物(讀者, X)}', f'{人}.{_時物(讀者, Y)}', _時物(讀者, X), '差', 號 * 數[0][2]))
        讀者.登記(句號, 數[0], f'比較@t{讀者.t}', 主, f'{X} time', '比較差', ID)
        讀者.見.update({(主, f'{X} time'), (主, f'{Y} time')})
        return None
    if not 數 and re.search(d['觸發'], s, re.I):
        return None
    return '【漏讀】事件骨架讀不出這句'

def 事件問(讀者, 問句):
    名, d = _事件(讀者)
    if not d:
        return '【不支援】不是已登記的事件'
    狀 = _狀(讀者)
    if len(狀['類們']) < 2:
        return '【不支援】事件件類不到兩類'
    s = 問句.strip()
    m = re.match('^How (?:many (?P<u>' + d['時單位'] + ')|long)(?: in)?(?: total| altogether| in all| in total)? (?:will|does|did|would) it take(?: (?:for )?(?:her|him|them|[A-Z][a-z]+))?(?: in total)? to ' + d['動'] + ' (?:everything|all (?:of )?(?:the |her |his )?(?:[a-z]+)|them all|(?:the |her |his )?(?:laundry|clothes))(?: in total| altogether)?\\?$', s, re.I)
    if not m:
        return '【不支援】事件問句型還沒做'
    import 每句出事實 as M
    if m['u'] and 狀['單'] and (M._幹(m['u'].lower()) != 狀['單']):
        return '【不支援】問的時間單位跟題給不同'
    主 = _主人(讀者)
    人 = 讀者.簿.人號(主)
    部 = []
    for 類 in dict.fromkeys(狀['類們']):
        格 = f'{人}.{_時物(讀者, 類)}'
        n = 狀['份'].get(類, Fraction(1))
        if n == 1:
            部.append(格)
        else:
            g = 讀者.簿.新量名('g')
            讀者.簿.量名[g] = None
            讀者.簿.事實.append(('比較', f'Q.{len(讀者.簿.事實) + 1}', 讀者.t, g, 格, _時物(讀者, 類), '倍', n))
            部.append(g)
    G = 讀者.簿.新量名('g')
    讀者.簿.量名[G] = None
    讀者.簿.事實.append(('加總', f'Q.{len(讀者.簿.事實) + 1}', 讀者.t, G, 部))
    讀者.簿.問 = G
    return None
