# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
_種 = {}

class 分不清(Exception):
    pass

class 題目沒說(str):
    pass

class 沒做過(str):
    pass

def 登記(類):
    _種[類.名] = 類()
    return 類

def 拿(名: str):
    from 讀者寫行 import 字表
    for 檔 in 字表()['事實種類們'] if 名 not in _種 else ():
        importlib.import_module(檔)
    return _種.get(名) or 一種(名)

def 全部() -> list:
    from 讀者寫行 import 字表
    檔們 = 字表()['事實種類們']
    for 檔 in 檔們:
        importlib.import_module(檔)
    return sorted(_種.values(), key=lambda 種: 檔們.index(type(種).__module__) if type(種).__module__ in 檔們 else len(檔們))

def 攤(x) -> list:
    return [z for y in x for z in 攤(y)] if isinstance(x, (list, tuple)) else [x]

def 是性質(x) -> bool:
    return isinstance(x, (list, tuple)) and x[0] == '性質'

def 性質(格們) -> dict:
    return {x[1]: x[2].strip('"') if len(x) > 2 else '' for x in 格們 if 是性質(x)}

class 一種:
    名, 是事件, 不進帳, 搬東西, 說有多少, 看同問, 整句歸我, 重播欄 = ('', False, False, False, False, False, False, ())
    可以只算一段 = False
    說每一個 = False
    分單複 = True

    def __init__(self, 名: str=''):
        self.名 = self.名 or 名

    def 發生(self, 參) -> bool:
        return self.是事件

    def 帳格(self, 參):
        return []

    def 少掉(self, 參):
        return []

    def 可寫(self, 文們):
        return set()

    def 定時刻(self, 參, t):
        return 參

    def 哪個動作(self, 參, 角色: str) -> str:
        return 角色.split('·')[0]

    def 旁邊的人(self, 參, 代):
        return [p for p, _ in self.帳格(參) if p != 代] if 代 in 攤(參) else None

    def 補(self, 空, f, 看):
        return None

    def 後面才說(self, f, 代, 帳) -> set:
        return set()

    def 挑(self, 空, f, 候, 看):
        return 候

    def 整理(self, 事們, 要, 看):
        return (事們, 要)

    def 變成(self, f, 看):
        if any(('+' in str(x) for x in 攤(f[3:]))):
            raise 分不清('好幾個人一起，每個人各多少')
        return [f]

    def 跟這問有關(self, 參, 問物, 填):
        return None

    def 不指什麼(self, 參):
        return False

    def 不受影響(self, 要, 做們):
        return False

    def 會動到錢(self, 參):
        return False

    def 沒算到(self, f, 要, 看):
        return f'讀懂了，但還不會把「{self.名}」算進帳' if type(self) is 一種 else None

    def 找(self, 要, 事們, 看):
        return (None, f'還不會拿「{self.名}」去表上對')

    def 換問句(self, 問句):
        return []

    def 有得問(self, 行們):
        return True

    def 算用到(self, 字, 問句, 要):
        return False

    def 接手(self, 要, 事們, 看):
        return False

    def 入簿(self, 號, t, 參, 簿):
        簿.寫(self.名, 號, t, *map(簿.值, 參))
