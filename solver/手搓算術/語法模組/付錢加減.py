# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 動作是
from 概念 import 字條
from 看表 import _文們, _換, _源們, 拆, 指揮帳, 看來源
我 = '付錢加減'

class _不行(Exception):
    pass

def _句號(f) -> int:
    return int(re.match('S(\\d+)', f[1])[1])

class _題:

    def __init__(self, 描述, 問句, 行們, 回條們):
        self.描述, self.問句 = (描述, 問句)
        帳 = 指揮帳(行們)
        self.填, self.提過 = (帳.填, 帳.提過)
        self.附 = [f for f in 帳.事實 if f[0] == '附加']
        號們, 空們 = ({f[1] for f in self.附}, {f[3] for f in self.附})

        def 留(x):
            種 = 語.種類(x)
            if 種 == '事實':
                return 拆(x)[1] not in 號們
            return not (種 in ('空', '填', '未定') and 語.取欄([x], 種)[0]['代號'] in 空們)
        源們 = _源們(行們)
        另加 = [語.行('丟', next((w for 格, _, w in _文們(源們[f[1]]) if 格 == '值')), '附加費，最後另外加', 我) for f in self.附]
        行們 = [x for x in 行們 if 留(x)] + 另加
        新 = 指揮帳(行們)
        self.事 = [_換(f, 新.填) for f in 新.事實]
        self.看, self.夾 = (看來源(新, _源們(行們)), 字條.夾(我, 回條們, 行們))

    def 是錢(self, o) -> bool:
        return getattr(self.提過.get(o), '類', '') == '錢'

    def 問(self, 句: str):
        答, 因 = self.夾.問(句, '帶 x 的一句')
        if 答 is None:
            raise _不行(f'原本付多少還不知道：{因}')
        return F(答)

    def _付的(self, f) -> bool:
        return self.看.動詞(f) in 動作是('買') or self.看.動詞(f) in 動作是('付錢')

    def 付帳的(self) -> str:
        寫的 = {self.填.get(f[3], f[3]) for f in self.附} - {'沒說'}
        做的 = {f[4] if self.看.動詞(f) in 動作是('買') else f[3] for f in self.事 if f[0] == '移轉' and self._付的(f)} - {'外'}
        人 = 寫的 or 做的
        if not 寫的 and len(人) > 1 and all((f[5] == '多成' and f[4] in _稅() for f in self._附字())):
            人 = {x for x in 人 if x in self.提過 and re.search(f'\\b{re.escape(self.提過[x].字)}\\b', self.問句)}
        if len(人) > 1 or (寫的 and 做的 and (not 寫的 <= 做的)) or any((x not in self.提過 for x in 人)):
            raise _不行('誰付的，不只一個人')
        付 = next(iter(人), '')
        for w in re.findall('(?<!^)\\b(?!(?:Mr|Mrs|Ms|Dr)\\b)[A-Z][a-z]+', self.問句):
            if 付 and w not in self.提過[付].字.split() and (not any((w in x.字.split() for x in self.提過.values() if x.類 != '人'))):
                raise _不行(f'{w} 付了多少，沒說')
        return 付

    def 名(self, 號) -> str:
        字 = self.提過[號].字
        return 字 if 字[:1].isupper() else f'The {字}'

    def 原本(self, 人: str) -> tuple:
        錢動 = [f for f in self.事 if f[0] in ('移轉', '取分') and 人 in f[3:5]] if 人 else [f for f in self.事 if f[0] in ('移轉', '取分')]
        if (別 := next((f for f in 錢動 if not self._付的(f) and self.是錢(f[5])), None)):
            raise _不行(f'{self.看.動詞(別)} 的錢算不算在帳單裡，沒說')
        動的 = [f for f in 錢動 if self._付的(f)]
        if any((f[5] == '多成' for f in self.附)) and any((f[0] == '率' and f[4] in self.提過 and (self.提過[f[4]].字.lower().split()[-1] in _名目們()) for f in self.事)):
            raise _不行('運費算不算在小費、稅裡面，沒說')
        if 動的:
            晚 = max(map(_句號, 動的))
            if any((f[4] not in _稅() and _句號(f) < 晚 and (self.填.get(f[3], f[3]) != '沒說') and (f[5] == '多成') for f in self._附字())):
                raise _不行('給完小費又買東西，小費照哪幾樣算，沒說')
            return (self.問(f'{self.名(人)} pays x dollars.'), True)
        價們 = [f for f in self.事 if f[0] == '率' and self.是錢(f[5])] + [f for f in self.事 if f[0] in ('價', '變價', '價比', '總價')]
        if any((f[0] == '變價' for f in 價們)) and all((f[0] in ('率', '變價') for f in 價們)) and (len((物們 := {f[4] if f[0] == '率' else f[3] for f in 價們})) == 1) and ((物 := next(iter(物們))) in self.提過) and (not self.提過[物].多) and (max((_句號(f) for f in 價們)) <= min((_句號(f) for f in self.附))):
            return (self.問(f'{self.名(物)} costs x dollars now.'), False)
        if len(價們) == 1 and 價們[0][0] == '率' and re.fullmatch('\\d+(?:\\.\\d+)?', str(價們[0][6])) and (幾 := self._幾個(價們[0][4])):
            return (F(價們[0][6]) * 幾, False)
        if len(價們) != 1 or 價們[0][0] != '率' or (not re.fullmatch('\\d+(?:\\.\\d+)?', str(價們[0][6]))) or self.提過[價們[0][4]].多:
            raise _不行('買了什麼、付了多少，沒說')
        import 接基本行
        from 基本.查 import 字的用處
        if any(('每一個' in 字的用處(w) for w in re.findall('[a-z]+', ' '.join(self.描述).lower()))):
            raise _不行('買幾個沒說')
        return (F(價們[0][6]), False)

    def _幾個(self, 物):
        import 詞形
        價句 = {_句號(f) for f in self.事 if f[0] == '率' and f[4] == 物}
        表上 = [F(f[5]) for f in self.事 if f[0] == '量' and f[4] == 物 and (_句號(f) in 價句) and re.fullmatch('\\d+', str(f[5]))]
        名 = self.提過[物].字.lower().split()[-1] if 物 in self.提過 else ''
        問的 = [F(n) for n, w in re.findall('\\b(\\d+) (?:[a-z]+ )?([a-z]+)\\b', self.問句) if 名 and (詞形.幹(w) or w) == (詞形.幹(名) or 名)]
        全 = 表上 + 問的
        return 全[0] if len(全) == 1 and len(re.findall('\\d+', self.問句)) == len(問的) else 0

    def _附字(self) -> list:
        return [[*f[:4], (self.提過[f[4]].字 if f[4] in self.提過 else str(f[4])).lower().split()[-1], *f[5:]] for f in self.附]

def _名目們() -> set:
    from 概念.附加費 import 名目們
    return 名目們()

def _稅() -> set:
    return {'tax', 'taxes'}

def _問什麼(題: _題) -> str:
    from 概念.附加費 import 字表, 名目們
    import 詞形
    字們 = [w.lower() for w in re.findall('[A-Za-z]+', 題.問句)]
    原 = {詞形.動詞原形(w) or w for w in 字們} | {*字們}
    if {*字們} & {'before', 'without', 'excluding', 'each', 'per', 'average', 'percent', 'percentage', 'more', 'less', 'change', 'back'}:
        raise _不行('問的不是整筆帳')
    from 概念.附加費 import 少付的名目
    from 概念.價錢 import 向
    if {*字們} & 少付的名目() or (re.match('(?i)by how (?:much|many)\\b', 題.問句) and any((向(w, True) for w in 原))):
        raise _不行('問的是少付的那一筆，不是整筆帳')
    from 概念 import 漲跌
    哪 = 漲跌.問哪次(題.問句)
    if 哪 and 哪[1] in ('降', '升') and (not {*字們} & 名目們()):
        raise _不行('問的是其中一次以後的價錢，不是整筆帳')
    if {*字們} & 名目們():
        return '付' if {*字們} & {'including', 'with', 'after', 'plus'} else '附'
    if {*字們} & {'left', 'remaining'} or ({'have'} <= 原 and 'to' not in 字們):
        return '剩'
    if 原 & {'pay', 'spend', 'cost', 'owe'} or {*字們} & {*字表()['帳單']}:
        return '付'
    raise _不行('有稅、小費，這樣問還不會算')

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    if not any((x.startswith('(附加 ') for x in 行們)):
        return None
    if re.match('(?i)how many (?!dollars|cents)', 問句):
        return None
    try:
        t = _題(描述, 問句, 行們, 回條們)
        要 = _問什麼(t)
        from 概念 import 漲跌
        if '加' in 漲跌.沒說幾(' '.join(描述)) and len(t.附) < 2 and any((f[4] in _稅() for f in t._附字())):
            raise _不行('還有一筆小費，沒說多少')
        if any((['性質', '含'] == x[:2] for f in t.附 for x in f if isinstance(x, list))):
            raise _不行('先收的那筆含前幾個，用了幾個沒說')
        成們 = [f for f in t.附 if f[5] == '多成']
        if len(成們) > 1:
            raise _不行('好幾個百分比，照加之前還是加之後的算，沒說')
        人 = t.付帳的()
        有價 = any((f[0] in ('率', '價', '變價', '價比', '總價') for f in t.事))
        原, 記了 = t.原本(人) if 成們 or 要 == '付' or 有價 else (F(0), True)
        加 = sum((原 * F(f[6]) if f[5] == '多成' else F(f[6]) for f in t.附), F(0))
        if 要 == '剩':
            剩, 因 = t.夾.問(問句, '原來那句')
            if 剩 is None:
                raise _不行(因)
            扣 = 加 if 記了 else 加 + 原
            值, 說 = (F(剩) - 扣, f'{剩}－{扣}')
            if 值 < 0:
                raise _不行('錢不夠付')
        elif 要 == '附':
            問的 = [f for f in t._附字() if f[4].rstrip('s') in {w.lower().rstrip('s') for w in re.findall('[A-Za-z]+', 問句)}]
            if len(問的) != len(t.附):
                raise _不行('問的是哪一種附加，分不清')
            值, 說 = (加, f'{原}×{成們[0][6]}' if 成們 else str(加))
        else:
            值, 說 = (原 + 加, f'{原}＋{加}')
    except _不行 as e:
        return {'判': '拒', '答': None, '因': f'付錢加減：{e}', '選': [], '表': '', '問行們': []}
    return {'判': '答', '答': 值, '因': '', '選': [語.行('選', '附加', 說, '、'.join((f'{f[4]} {f[6]}' for f in t._附字())), 我)], '表': '', '問行們': []}
