# -*- coding: utf-8 -*-
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from fractions import Fraction
import re
_當題 = ContextVar('引擎等價快取', default=None)
_數 = re.compile('(?<![\\w.])([0-9]{1,7})(?!\\w|\\.\\d)')
兩槽乘法 = ('mul', 0, 1)
每次乘次數和 = ('mul_sum', 0, 1, 2)

@dataclass(frozen=True)
class 帳本算式:
    鍵: tuple
    槽: tuple
    算式: tuple

    def 驗算(self, 舊式):
        if 舊式 != self.算式:
            raise ValueError('帳本算式與新讀法不同')
        if 舊式 == 每次乘次數和:
            每次, 甲, 乙 = self.槽
            return 每次 * (甲 + 乙)
        左, 右 = self.槽
        return 左 * 右

@dataclass(frozen=True)
class 乘積:
    鍵: tuple
    槽: tuple
    說法: tuple

    def 驗算(self, 算式):
        if 算式 != 兩槽乘法:
            raise ValueError('不支援的快取算式')
        _, a, b = 算式
        左, 右 = (self.槽[a], self.槽[b])
        值 = 左 * 右
        if 值 <= 0 or 值 / 左 != 右:
            raise ValueError('乘積無法按新槽驗算')
        return (值, f'{self.說法[0]}×{self.說法[1]}')

def 當題():
    return _當題.get()

@contextmanager
def 服務題(表, 版本鍵, 題, 容量):
    state = None if 版本鍵 is None or len(題) > 800 else _請求(表, 版本鍵, 題, 容量)
    token = _當題.set(state)
    try:
        yield state
    finally:
        _當題.reset(token)

class _請求:

    def __init__(self, 表, 版本鍵, 題, 容量):
        self.表 = 表
        self.版本鍵 = 版本鍵
        self.題 = ' '.join(題.split())
        self.容量 = 容量
        self.證據 = None

    def 立案(self, 題, 量們, 目標):
        if ' '.join(題.split()) != self.題:
            return None
        片 = _數.split(self.題)
        if len(片) != 5:
            return None
        槽 = tuple((Fraction(片[i]) for i in (1, 3)))
        if any((值 <= 0 for 值 in 槽)) or 槽 != tuple((x[0] for x in 量們)):
            return None
        子句 = {}
        綁定 = []
        for x in 量們:
            角色 = tuple((('子句', 子句.setdefault(w, len(子句))) if w.startswith('#子句') else ('詞', w) for w in sorted(x[3])))
            綁定.append((tuple(sorted(x[1])), 角色, x[4]))
        鍵 = (self.版本鍵, 'A1八七兩槽乘積-v1', tuple(片[::2]), tuple(綁定), tuple(sorted(目標)))
        return 乘積(鍵, 槽, tuple((x[2] for x in 量們)))

    def 取(self, 方案):
        return self.表.get(方案.鍵)

    def 立案帳本(self, 題, 讀法, 槽, 綁定, 算式):
        if ' '.join(題.split()) != self.題:
            return None
        if (算式, len(槽)) not in ((兩槽乘法, 2), (每次乘次數和, 3)):
            return None
        if any((v <= 0 or v.denominator != 1 for v in 槽)):
            return None
        片 = _數.split(self.題)
        if len(片) != 2 * len(槽) + 1 or any((re.search('[0-9]', part) for part in 片[::2])):
            return None
        if sorted((Fraction(part) for part in 片[1::2])) != sorted(槽):
            return None
        鍵 = (self.版本鍵, 讀法, tuple(片[::2]), 綁定, 算式)
        return 帳本算式(鍵, 槽, 算式)

    def 觀察(self, 方案, 步, 值, 舊槽, 算式=兩槽乘法):
        self.證據 = (方案, 步, 值, 舊槽, 算式)

    def 採用(self, 結果):
        if self.證據 is None or 結果.get('欄') != '主' or 結果.get('路') != '英文讀解':
            return None
        from 分層.等價檢查 import trace, 文件指紋
        方案, 步, 值, 舊, 算式 = self.證據
        try:
            public = trace(結果)
        except (ValueError, ZeroDivisionError):
            return None
        if 步 not in public['步驟'] or public['答'] != str(值):
            return None
        if 舊 is None:
            self.表[方案.鍵] = (算式, 方案.槽)
            self.表.move_to_end(方案.鍵)
            if len(self.表) > self.容量:
                self.表.popitem(last=False)
            return None
        self.表.move_to_end(方案.鍵)
        算式, 舊槽 = 舊
        return {'class': 文件指紋(方案.鍵), 'template': list(算式), 'seed_slots': [str(v) for v in 舊槽], 'slots': [str(v) for v in 方案.槽], 'verified_value': str(值)}
