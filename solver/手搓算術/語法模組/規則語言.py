# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 概念詞 as _K

def 編譯(節點: str, 位置: str | None=None, 不分大小寫: bool=False) -> str:
    return _K.正規i(節點, 位置=位置) if 不分大小寫 else _K.正規(節點, 位置=位置)

def 例外(節點: str, 文: str):
    return _K.例外(節點, 文)

def 值(節點: str, 欄: str, 位置: str | None=None) -> dict:
    return _K.值表(節點, 欄, 位置=位置)

def 說法(節點: str) -> list[str]:
    return _K.說法(節點)

def 佔位(句型: str) -> str:
    節們 = _K.節點們()

    def 換(m):
        n = m.group(1)
        return '(?i:' + 編譯(n) + ')' if n in 節們 else m.group(0)
    return re.sub('\\{([^{}]+)\\}', 換, 句型)
if __name__ == '__main__':
    print(編譯('時序·全'))
    print(佔位('{人A} {時序·全}? {運算·倍} as many'))
