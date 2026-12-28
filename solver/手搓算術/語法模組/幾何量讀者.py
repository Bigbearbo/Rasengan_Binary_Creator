# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 圖
import 螺旋語

def _數(v):
    if v[0] != '量':
        return str(v[1])
    return ('x' if v[1] is None else str(v[1])) + ('' if not v[2] else v[2][0] + ('' if v[2][3] == 1 or 'liter' in v[2][0] else f'^{v[2][3]}'))

class _交:

    def __init__(self):
        self.行, self.空 = ([], {})

    def 缺(self, 種, 原字='沒寫'):
        if (種, 原字) not in self.空:
            self.空[種, 原字] = f'空{len(self.空) + 1}'
        return self.空[種, 原字]

    def 加(self, 詞, *格):
        self.行.append(f"({詞} #{len(self.行) + 1} {' '.join(map(str, 格))})")

    def 誰(self, 誰, 種='東西'):
        if 誰 is None:
            return self.缺(種)
        if isinstance(誰, tuple):
            return f'舊"{圖._單數(誰[1])}"'
        if 誰['冠'] == 'it':
            return self.缺('東西', 'It')
        新 = '新' if 誰['冠'] in ('a', 'an', 'another', '數', None) else '舊'
        形 = f"：{誰['形']}" if 誰['形'] else ''
        件 = f"×{誰['件']}" if 誰['件'] != 1 else ''
        return f'''{新}"{誰['名']}"{形}{件}'''

    def 全(self):
        return self.行 + [f'空｜{號}｜{種}｜{原}' for (種, 原), 號 in self.空.items()]

def _成行(交: _交, 事):
    類 = 事[0]
    if 類 == '兩':
        _成行(交, 事[1])
        _成行(交, 事[2])
    elif 類 in ('述', '自大'):
        誰, 性 = (事[1], 事[2] if 類 == '述' else (('屬', '面積' if 事[2][2][3] == 2 else '體積', 事[2]),))
        x0 = 性[0][1]
        w = 交.誰(誰, '裝東西的' if x0 in ('水深', '水量', '空', '體積') else '整塊' if x0 in ('面積', '剩') or isinstance(x0, tuple) else '東西')
        for _, x, v in 誰['性'] if isinstance(誰, dict) else ():
            交.加('量', w, x, _數(v))
        for _, x, v in 性:
            if isinstance(x, tuple):
                交.加('量', w, '面積', _數(v), '剩下', f'扣"{x[1]}"')
            elif x == '剩':
                交.加('量', w, '面積', _數(v), '剩下')
            else:
                交.加('量', w, x, _數(v), *(['自己'] if 類 == '自大' else []))
    elif 類 == '比例':
        if 事[1] == 1:
            raise 說不通('比例 1')
        交.加('率', '實長', '圖長', 事[1])
    elif 類 == 'π':
        交.加('量', '圓周率', '值', 事[1])
    elif 類 == '換算':
        交.加('換算', _數(事[1]), _數(事[2]))
    elif 類 == '線':
        交.加('量', 交.誰(事[1], '線'), 事[2], _數(事[3]))
    elif 類 == '佔':
        _, 種, 件, 多, 底 = 事
        w = 交.誰(底) if isinstance(底, dict) else 交.缺('整塊')
        if 多[0] == '量':
            交.加('移轉', w, f'"{種}"', '面積', _數(多), *([f'×{件}'] if 件 > 1 else []))
        else:
            交.加('取分', w, f'"{種}"', '面積', 多[1], *(['剩下'] if 底 == '剩' else []), *([f'×{件}'] if 件 > 1 else []))
    elif 類 == '同佔':
        交.加('取分', 交.誰(事[3]) if isinstance(事[3], dict) else 交.缺('整塊'), f'"{事[1]}"', '面積', 事[2][1], '同一筆')
    elif 類 == '含':
        if not 事[2]['性']:
            raise 說不通('沒有尺寸')
        for _, x, v in 事[1]['性'] if 事[1] else ():
            交.加('量', 交.誰(事[1], '整塊'), x, _數(v))
        w = 交.誰(事[2])
        for _, x, v in 事[2]['性']:
            交.加('量', w, x, _數(v))
        交.加('移轉', 交.誰(事[1], '整塊') if 事[1] else 交.缺('整塊'), w, '面積', '它的面積')
    elif 類 == '餘':
        交.加('取分', 交.缺('整塊'), f'"{事[1]}"', '面積', 1, '剩下')
    elif 類 == '剩':
        交.加('量', 交.誰(事[3]) if isinstance(事[3], dict) else 交.缺('整塊'), '面積', _數(事[2]), '剩下', *([f'扣"{事[1]}"'] if 事[1] else []))
    elif 類 == '滿':
        交.加('比較', 交.誰(事[1], '裝東西的'), '水量', '體積', '倍', 事[2])
    elif 類 == '缺口':
        交.加('移轉', '"fence"', '外', '長', _數(事[1]))
    elif 類 == '圍':
        _, 物, 不滿, 空, 對 = (*事, None)[:5]
        對 = '一部分' if 不滿 else f'舊"{對}"' if 對 else 交.缺('整塊')
        交.加('圍', f'"{物}"', 對, *([_數(空)] if 空 else []))
    elif 類 == '環':
        交.加('環', f'"{事[1]}"', 交.缺('整塊'), _數(事[2]))
    elif 類 == '切':
        交.加('整除', 交.缺('整塊' if 事[2] == 'squares' else '裝東西的'), f'"{圖._單數(事[1])}"', '平' if 事[2] == 'squares' else '立', _數(事[3]))
    elif 類 == '塊數':
        交.加('量', f'舊"{圖._單數(事[1])}"', '個數', 'x')
    else:
        raise 說不通(類)

class 說不通(Exception):
    pass

def _補單位(記):
    出, 單 = ([], None)
    for x in reversed(記):
        if x[0] == '量' and x[2]:
            單 = x[2]
        elif x[0] == '數' and 單:
            x = ('量', x[1], 單)
        elif x[0] == '字' and x[1] not in (',', 'and'):
            單 = None
        出.append(x)
    return 出[::-1]

def _多邊(句2):
    記 = _補單位(圖._記號(句2))
    字們 = [x[1] for x in 記 if x[0] == '字']
    集, 名們 = (set(字們), [圖._單數(w) for w in 字們 if 圖._單數(w) in 圖._詞['多邊']])
    形們 = [圖._單數(w) for w in 字們 if 圖._單數(w) in 圖._詞['多邊'] or 圖._單數(w) == 'square']
    交 = _交()

    def 指(名, 前字們):
        return f'''{('新' if 前字們 & {'a', 'an'} else '舊')}"{名}"'''
    if len(形們) == 2 and 形們[0] != 形們[1] and 集 & {'side', 'sides'}:
        i, j = [k for k, w in enumerate(字們) if 圖._單數(w) in 形們][:2]
        甲, 乙 = (指(形們[0], set(字們[max(0, i - 2):i])), 指(形們[1], set(字們[max(i + 1, j - 3):j]) - ({'a'} if 'side' in 字們[i + 1:j] and 字們[j - 1] != 'a' else set())))
        可 = set(圖._詞['邊的字']) | {'share', 'shares', 'sharing', 'common', 'exactly', 'same', 'as', 'to'}
        if not all((w in 可 or 圖._單數(w) in 形們 for w in 字們)) or any((x[0] == '量' for x in 記)) or any((x[0] == '數' and x[1] != 1 for x in 記)):
            return None
        if 集 & {'share', 'shares', 'sharing', 'common'}:
            交.加('同一', 甲, '邊', 乙, '邊')
            return 交.全()
        if 'as' in 集 and 集 & {'long', 'same'}:
            交.加('比較', 甲, '一條邊', 乙, '邊', '倍', 1)
            return 交.全()
        return None
    量們 = [x for x in 記 if x[0] == '量']
    if 'perimeter' in 集 and len(量們) == 1:
        if set(字們) & {'figure', 'shape', 'outline'} and all((w in 圖._詞['合圖'] or w in ('the', 'of', 'is', 'perimeter', 'a', 'by', 'two', 'shapes') for w in 字們)):
            交.加('量', '合起來的圖', '周長', _數(量們[0]))
            return 交.全()
        if len(名們) == 1 and all((w in ('a', 'an', 'the', 'of', 'is', 'has', 'perimeter', 'with', 'regular', 'equilateral') or 圖._單數(w) in 名們 for w in 字們)):
            w = 指(名們[0], set(字們[:字們.index(名們[0])]))
            交.加('量', w, '周長', _數(量們[0]), *(['每邊一樣'] if 集 & {'regular', 'equilateral'} else []))
            return 交.全()
        return None
    if not 量們 or len(名們) > 1 or (not 集 & {'side', 'sides'}) or (not all((w in 圖._詞['邊的字'] or 圖._單數(w) in 名們 for w in 字們))):
        return None
    if not 名們 and 集 & {'each', 'every'} and ('side' in 集) and (len(量們) == 1) and (not any((x[0] == '數' for x in 記))) and (集 <= {'each', 'every', 'side', 'is', 'measures', 'long', 'has', 'a', 'length', 'of'}):
        交.加('量', 指('side', set()), '長', _數(量們[0]))
        return 交.全()
    if not 名們 and 'square' in 集 or (not 名們 and (not 集 & {'other', 'remaining', 'third', 'last', 'another'})):
        return None
    幾 = [int(x[1]) for x in 記 if x[0] == '數']
    w = 指(名們[0], set(字們[:字們.index(next((x for x in 字們 if 圖._單數(x) == 名們[0])))])) if 名們 else 交.缺('有邊的圖形', 'It' if 集 & {'it', 'its'} else '沒寫')
    if 集 & {'base', 'height'}:
        return None
    每邊 = any((a in {'each', 'all', 'every'} and b in {'side', 'sides'} for a, b in zip(字們, 字們[1:])))
    每 = 集 & {'equilateral', 'regular'} or (每邊 and len(量們) == 1 and (not 幾)) or (len(量們) == 1 and 'sides' in 集 and (not 幾) and (not 集 & {'other', 'remaining'}))
    if 每:
        if len(量們) != 1 or 集 & {'other', 'remaining'}:
            raise 說不通('每一邊')
        交.加('量', w, '每一邊', _數(量們[0]))
        return 交.全()
    哪 = '其他邊' if 集 & {'other', 'remaining'} else '最後一邊' if 集 & {'third', 'last'} else '邊'
    n = next((k for k in 幾 if k > 1), None)
    if n and len(量們) == 1 and (集 & {'equal', 'each'} or 哪 == '其他邊'):
        量們 = 量們 * n
    if n and n != len(量們) or (哪 == '最後一邊' and len(量們) != 1):
        raise 說不通('幾條邊跟幾個數對不上')
    for k, v in enumerate(量們, 1):
        交.加('量', w, f'{哪}·{k}', _數(v), f'共{len(量們)}')
    return 交.全()

def _一段(句):
    句2 = re.sub('(?<![\\w-])x(?![\\w-])', '¿', 句)
    人名 = {w.lower() for w in re.findall('(?<=[a-z,] )[A-Z][a-z]+', 句)}
    if (m := re.match(f"(?:(?:Mrs?|Ms|Dr)\\.? |Uncle |Aunt |Coach )?([A-Z][a-z]+) (?:{'|'.join(圖._詞['人的動作'])})\\b", 句)):
        人名 |= {m[1].lower(), 'mr', 'mrs', 'ms', 'dr', 'coach'}
    if (邊 := _多邊(句2)) is not None:
        return [邊]
    好 = {}
    for 事 in 圖._句(圖._記號(句2), None, 人名).句():
        交 = _交()
        try:
            _成行(交, 事)
        except 說不通:
            continue
        好.setdefault('\n'.join(交.全()), (交.全(), 事))
    if len(好) > 1 and any((事[0] == '佔' for _, 事 in 好.values())):
        好 = {k: v for k, v in 好.items() if v[1][0] != '自大'}
    if len(好) > 1 and any((事[0] == '線' for _, 事 in 好.values())):
        它 = any((isinstance(事[1], dict) and 事[1]['冠'] == 'it' for _, 事 in 好.values()))
        好 = {k: v for k, v in 好.items() if v[1][0] != ('線' if 它 else '述')}
    return [r for r, _ in 好.values()]

def _接(甲, 乙):
    n = sum((x.startswith('(') for x in 甲))
    k = sum((x.startswith('空｜') for x in 甲))
    乙 = [re.sub('(?<![0-9])#(\\d+)', lambda m: f'#{int(m[1]) + n}', re.sub('空(\\d+)', lambda m: f'空{int(m[1]) + k}', x)) for x in 乙]
    全 = 甲 + 乙
    return [x for x in 全 if x.startswith('(')] + [x for x in 全 if not x.startswith('(')]

def 讀(句: str) -> list[str]:

    def 走(s):
        們 = _一段(s)
        if len(們) == 1:
            return 們[0]
        if len(們) > 1:
            raise 說不通('兩種讀法：' + ' ／ '.join((x[0] for x in 們))[:150])
        for 先, 後 in 圖.拆法(s):
            try:
                if (a := 走(先)) and (b := 走(後)):
                    return _接(a, b)
            except 說不通:
                continue
        return []
    try:
        return 走(句.strip())
    except 說不通 as e:
        return [螺旋語.行('不懂', '幾何量讀者', str(e).replace('｜', '／'), 句)]
