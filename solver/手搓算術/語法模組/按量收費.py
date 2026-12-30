# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 單位換算
import 基本
import 螺旋語 as 語
import 詞形
from 基本 import 查
from 看表 import 指揮帳, 換
我 = '按量收費'
_數 = '\\d+(?:/\\d+|\\.\\d+)?'

def _原(字: str) -> str:
    字 = str(字).lower()
    return 詞形.幹(字) or 字

def _講價錢(原形: str) -> bool:
    return 原形 in ('charge', 'cost', 'be', 'rent')

def _幾倍(這: str, 那: str):
    if _原(這) == _原(那):
        return F(1)
    倍 = 單位換算.倍(_原(這), _原(那))
    return F(倍) if 倍 else None

class _表:

    def __init__(self, 行們: list):
        帳 = 指揮帳(行們)
        self.提過, self.事 = (帳.提過, [換(f, 帳.填) for f in 帳.事實])
        self.費名 = ''
        self.剩 = []
        self.價, self.量, self.費, self.付 = ([], [], [], [])
        動詞 = {m[1]: m[2] for x in 行們 if isinstance(x, str) and (m := re.match('\\(源 (\\S+) \\S+ 句\\d+ (\\S+) ', x))}
        賣的 = {f[4] for f in self.事 if f[0] == '率' and self._是錢(f[5]) and self._是數(f[6])}
        有費 = any((f[0] == '附加' for f in self.事))
        self.店 = {f[3] for f in self.事 if f[0] == '做率'}
        for f in self.事:
            if f[0] == '做率' and self._是錢字(f[5]) and _講價錢(詞形.動詞原形(str(f[4])) or str(f[4])) and self._是數(f[7]) and (len(f) == 8):
                self.價.append((_原(f[6]), F(f[7])))
            elif f[0] == '率' and self._是錢(f[5]) and self._是數(f[6]) and (len(f) == 7) and (self._是量的單位(f[4]) or (有費 and self.字(f[4]).lower().split()[-1] not in _帳單())):
                self.價.append((_原(self.字(f[4])), F(f[6])))
            elif f[0] == '做量' and self._是數(f[6]) and (not self._是錢字(f[5])):
                self.量.append((f[3], _原(f[5]), F(f[6]), 詞形.動詞原形(str(f[4])) or str(f[4])))
            elif f[0] == '附加' and f[5] == '差' and self._是數(f[6]):
                self.費名 = self.字(f[4]).lower()
                self.費.append((F(f[6]), F(str(next((x[2] for x in f if isinstance(x, list) and x[:2] == ['性質', '含']), 0)).strip('"'))))
            elif f[0] == '找錢' and self._是數(f[5]):
                self.付.append(F(f[5]))
            elif f[0] == '移轉' and f[5] in 賣的 and self._是數(f[6]) and ('外' in f[3:5]) and (動詞.get(f[1]) in ('use', 'order', 'want', 'need') or 動詞.get(f[1]) in 查.動作是('買')):
                self.量.append((f[4] if f[3] == '外' else f[3], _原(self.字(f[5])), F(f[6]), 動詞[f[1]]))
            elif f[0] == '率' and self._是錢(f[5]) and self._是數(f[3]) and (not self._是數(f[6])):
                self.付.append(F(f[3]))
            elif f[0] == '移轉' and f[3] == '外' and (str(f[6]) == '1') and any((g[0] == '率' and g[4] == f[5] and self._是數(g[3]) for g in self.事)):
                continue
            elif f[0] == '移轉' and f[4] in {'外', *self.店} and self._是錢(f[5]) and self._是數(f[6]) or (f[0] == '率' and self._是錢(f[5]) and self._是數(f[6]) and (self.字(f[4]).lower().split()[-1] in _帳單())):
                self.付.append(F(f[6]))
            elif any((self._是數(x) or self._是錢(x) for x in f[3:])):
                self.剩.append(f)

    def 一趟的(self, 問句: str):
        from 大類小類 import 屬於
        事 = [x for x in self.價 if any((屬於(x[0].split()[-1], k) for k in ('act', 'event', 'travel')))]
        if len(self.價) == 2 and len(事) == 1 and (not self.付) and (not self.量) and re.search(f'(?i)\\bhow (?:many|long|far)\\b', 問句):
            self.價.remove(事[0])
            self.付.append(事[0][1])

    def 字(self, o) -> str:
        return self.提過[o].字 if isinstance(o, str) and o in self.提過 else str(o)

    def _是錢(self, o) -> bool:
        return isinstance(o, str) and getattr(self.提過.get(o), '類', '') == '錢'

    @staticmethod
    def _是錢字(字) -> bool:
        return _原(字) in ('dollar', 'cent', '$')

    @staticmethod
    def _是數(x) -> bool:
        return bool(re.fullmatch(_數, str(x)))

    def _是量的單位(self, o) -> bool:
        return getattr(self.提過.get(o), '類', '') in ('時間', '單位')

def _帳單() -> set:
    from 概念.附加費 import 字表
    return {*字表()['帳單']}

def _看問句(問句: str, 單: str) -> tuple:
    from 概念.附加費 import 名目們
    行們 = 基本.讀(問句)
    取 = lambda 種: 語.取欄(行們, 種)
    詞, 動們, 字們 = ({d['號']: d for d in 取('詞')}, 取('動'), {w.lower() for w in re.findall('[A-Za-z]+', 問句)})
    if len((問 := 取('問'))) != 1 or 字們 & {'each', 'per', 'every', 'average', 'left', 'more', 'less', 'before', 'without', 'than', 'percent'}:
        return ('', [], 0)
    目 = 詞.get(問[0]['什麼'], {})
    if 'change' in 字們:
        return ('找', [], len([d for d in 取('數') if re.search('\\d', d['值'])]))
    數們 = [d for d in 取('數') if re.search('\\d', d['值']) and d['原字'].lower() not in ('a', 'an', 'the', 'one')]
    說的 = []
    for d in 數們:
        if not re.fullmatch(_數, d['值']):
            continue
        修 = [m['修'] for m in 取('修') if m['號'] == d['跟'] and int(m['位'] or 0) == int(d['位']) + len(d['原字']) + 1]
        單位字 = 修[0] if d['怎麼跟'] == '修' and 修 else 詞.get(d['跟'], {}).get('原形', '')
        if 單位字 and _幾倍(單位字, 單) is not None:
            說的.append((單位字, F(d['值'])))
    if 目.get('型別') in ('時間', '度量') or (目.get('原形') and _幾倍(目['原形'], 單) is not None):
        return ('量' if _幾倍(目['原形'], 單) == 1 else '', 說的, len(數們))
    錢事 = any((d['原形'] in 查.動作是('付錢') or _講價錢(d['原形']) for d in 動們)) or 字們 & (_帳單() | 名目們())
    問錢 = 目.get('型別') == '錢' or 目.get('原形', '') in _帳單() | 名目們() or (not 目 and ({'how', 'much'} <= 字們 or ('what' in 字們 and any((d['原形'] == 'cost' for d in 動們)))))
    return ('錢' if 錢事 and 問錢 else '', 說的, len(數們))

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    if any((re.search('\\d', d['原句']) for d in 語.取欄(行們, '不懂'))):
        return None
    表 = _表(行們)
    表.一趟的(問句)
    if len(表.價) != 1 or 表.剩 or len(表.費) > 1:
        return None
    單, 每 = 表.價[0]
    要, 說的, 幾個 = _看問句(問句, 單)
    費, 含 = 表.費[0] if 表.費 else (F(0), F(0))
    if not 要 or 幾個 != len(說的) or (' ' in 表.費名 and 表.費名 in 問句.lower()):
        return None
    if 要 == '量':
        if len(表.付) != 1 or 表.量 or 說的 or (表.付[0] <= 費):
            return None
        值, 式 = ((表.付[0] - 費) / 每 + 含, f'({表.付[0]} － {費}) ÷ {每} ＋ {含}')
    else:
        用的 = 表.量
        if (問誰 := [人 for 人 in {x[0] for x in 用的} if re.search(f'\\b{re.escape(表.字(人))}\\b', 問句)]):
            用的 = [x for x in 用的 if x[0] in 問誰]
        量們 = [(x[1], x[2]) for x in 用的] + 說的
        做的 = {x[3] for x in 用的}
        if not 量們 or len(表.付) != (要 == '找') or len({x[0] for x in 用的}) > 1 or (len(量們) > 1 and (費 or 說的 or (len(做的) > 1 and 用的[0][0] not in 表.店))):
            return None
        倍們 = [_幾倍(單位, 單) for 單位, _ in 量們]
        if None in 倍們:
            return None
        共 = sum((n * 倍 for (_, n), 倍 in zip(量們, 倍們)), F(0))
        值, 式 = (每 * max(共 - 含, F(0)) + 費, f'{每} × ({共} － {含}) ＋ {費}')
        if 要 == '找':
            if 表.付[0] < 值:
                return None
            值, 式 = (表.付[0] - 值, f'{表.付[0]} － ({式})')
    return {'判': '答', '答': 值, '因': '', '選': [語.行('選', '按量收費', 式, f'每 {單} {每}，先收 {費}，含 {含}', 我)], '表': f'一共 ＝ {式}', '問行們': []}
