# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 概念.類別卡 import 是一種
from 常識 import 集合
from 看表 import 原字們, 指揮帳, 換空格, 源們
from 讀者寫行 import 字表
import 詞形
我, _那裡 = ('整理_裡面的', '那裡')

def _鍵(g: list, 源: dict) -> tuple:
    動 = 詞形.動詞原形(源[g[1]][4].split('·')[0]) or 源[g[1]][4] if g[1] in 源 else ''
    if g[0] in ('量', '裝載'):
        return ('量', g[3], '', '')
    if g[0] == '移轉':
        return ('移轉', g[3], g[4], 動)
    return ('做量', g[3], 詞形.動詞原形(str(g[4])) or g[4], '') if g[0] == '做量' else ()

def _幾個(g: list) -> str:
    return str(g[5] if g[0] in ('量', '裝載') else g[6])

class _一題:

    def __init__(self, 行們):
        self.帳, self.源 = (指揮帳(行們), 源們(行們))
        self.表 = [換空格(g, self.帳.填) for g in self.帳.事實]
        天 = {*字表()['哪天的字']}
        self.天 = {k: {w for x in 們 for w in x.字.lower().split() if {*x.字.lower().split()} & 天} for k, 們 in self.帳.提到們}

    def 句(self, g) -> int:
        return int(g[1][1:].split('.')[0])

    def 哪天(self, g) -> set:
        return self.天.get(self.句(g), set())

    def 名(self, g) -> str:
        return str(g[5]).replace('·', ' ').lower() if g[0] == '做量' else self.帳.提過[g[4] if g[0] in ('量', '裝載') else g[5]].字.lower() if (g[4] if g[0] in ('量', '裝載') else g[5]) in self.帳.提過 else ''

    def 裡面的(self, 大, 小) -> bool:
        甲, 乙, 早, 晚 = (self.名(大), self.名(小), self.哪天(大), self.哪天(小))
        if not 甲 or not 乙 or (not 早 <= 晚):
            return False
        頭 = 詞形.單(甲)
        return 甲 == 乙 and bool(早) and (早 < 晚) or (甲 != 乙 and (乙.endswith((' ' + 甲, ' ' + 頭)) or bool(是一種(乙.split()[-1], 頭))))

    def 一群切成(self, 大, 們) -> list:
        人 = lambda g: g[0] == '量' and g[4] in self.帳.提過 and (self.帳.提過[g[4]].類 in ('人', '一群人'))
        塊 = [詞形.單(self.名(g).split()[-1]) for g in 們 if 人(g)]
        return [g for g in 們 if 人(g)] if len(塊) > 1 and 人(大) and all((集合.同一刀(a, b) for i, a in enumerate(塊) for b in 塊[i + 1:])) else []

    def 湊成的(self, 大) -> list:
        鍵, i = (_鍵(大, self.源), self.表.index(大))
        if not 鍵 or not _幾個(大).isdigit():
            return []
        同 = lambda g: (k := _鍵(g, self.源)) and (k == 鍵 or (k[0] == 鍵[0] == '量' and _那裡 in (k[1], 鍵[1])))
        別句 = [g for g in self.表 if g is not 大 and 同(g) and _幾個(g).isdigit() and (self.句(g) != self.句(大))]
        小 = [g for g in 別句 if self.裡面的(大, g)] or self.一群切成(大, 別句)
        if len(小) < 2 or sum((int(_幾個(g)) for g in 小)) != int(_幾個(大)) or any((self.裡面的(a, b) for a in 小 for b in 小 if a is not b)):
            return []
        位 = [i, *(self.表.index(g) for g in 小)]
        間 = [g for g in self.表[min(位):max(位)] if g is not 大 and g not in 小]
        if 鍵[0] == '量' and any((g[0] == '移轉' and g[5] == 大[4] for g in self.表[max(位):])):
            return []
        if any((g[0] in ('移轉', '比較', '比做量') for g in 間)) or (_鍵(大, self.源)[0] != '量' and i > min(位)):
            return []
        return 小

def _改在(行: str, 哪裡: str, 憑: str) -> str:
    if 語.種類(行) == '填' and (d := 語.取欄([行], '填')[0])['填了'] == _那裡:
        return 語.行('填', d['代號'], 哪裡, f'{憑} 說那裡一共有幾個，剛好是這幾個', 哪裡, 我)
    if 語.種類(行) == '未定' and {*(d := 語.取欄([行], '未定')[0])['候選'].split()} == {哪裡, _那裡}:
        return 語.行('填', d['代號'], 哪裡, f'{憑} 說那裡一共有幾個，剛好是這幾個', 哪裡, 我)
    return 行

def _乘過了(行們: list, 題: _一題) -> str:
    乘 = {(int(d['號']), m[1]) for d in 語.取欄(行們, '拆') if (m := re.search('＝(\\d+)×', d['補的']))}
    for i, g in enumerate(題.表):
        if g[0] == '量' and (題.句(g) + 1, _幾個(g)) in 乘 and any((f[0] == '量' and f[3:5] == g[3:5] and _幾個(f).isdigit() and (int(_幾個(f)) > int(_幾個(g))) for f in 題.表[:i])):
            return g[1]
    return ''

def 收起(行們: list) -> list:
    題 = _一題(行們)
    if (號 := _乘過了(行們, 題)):
        return 收起([*(x for x in 行們 if not x.startswith((f'(量 {號} ', f'(源 {號} '))), 語.行('丟', _幾個(next((g for g in 題.表 if g[1] == 號))), '是前面那些裡的幾個，已經乘好了', 我)])
    for 大 in 題.表:
        if (小 := 題.湊成的(大)):
            號 = 大[1]
            出 = [x for x in 行們 if not x.startswith((f'({大[0]} {號} ', f'(源 {號} '))]
            文 = next((w for 格, _, w in 原字們(題.源[號]) if 格 == '值'), _幾個(大)) if 號 in 題.源 else _幾個(大)
            if _鍵(大, 題.源)[0] == '量' and 大[3] != _那裡 and any((g[3] == _那裡 for g in 小)):
                出 = [_改在(x, 大[3], 號) for x in 出]
            return 收起([*出, 語.行('丟', 文, f"就是 {' '.join((g[1] for g in 小))} 合起來那 {_幾個(大)} 個", 我)])
    return 行們
