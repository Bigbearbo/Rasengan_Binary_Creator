# -*- coding: utf-8 -*-
import hashlib
import json
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
說法 = '說法表.jsonl'
訂正 = '訂正候選.jsonl'
句型 = '說法表_使用者卡.jsonl'
資料名 = (說法, 訂正, 句型)
_現用 = ContextVar('引擎規則資料', default=None)

def _列(原文):
    for i, line in enumerate(原文.splitlines(), 1):
        if line.strip():
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f'第 {i} 行須為物件')
            yield row

@dataclass(frozen=True)
class 版本:
    版號: str
    說法文: str
    訂正文: str
    句型文: str | None = None
    _快取: dict = field(default_factory=dict, repr=False, compare=False)

    def 文(self, 名):
        if 名 == 說法:
            return self.說法文
        if 名 == 訂正:
            return self.訂正文
        if 名 == 句型:
            return self.句型文 if self.句型文 is not None else ''
        raise KeyError(名)

    def 封存列(self):
        if self.句型文 is None:
            return [self.說法文, self.訂正文]
        return [self.說法文, self.訂正文, self.句型文]

def 建版(說法文, 訂正文, 句型文=None):
    檔案 = [說法文, 訂正文] if 句型文 is None else [說法文, 訂正文, 句型文]
    for 名, 原文 in zip(資料名, 檔案):
        if not isinstance(原文, str):
            raise ValueError(f'{名} 須為文字')
        try:
            list(_列(原文))
        except ValueError as e:
            raise ValueError(f'{名}：{e}') from e
    payload = json.dumps(檔案, ensure_ascii=False, separators=(',', ':'))
    版號 = hashlib.sha256(payload.encode('utf-8')).hexdigest()
    return 版本(版號, 說法文, 訂正文, 句型文)

@contextmanager
def 用(版):
    token = _現用.set(版)
    try:
        yield
    finally:
        _現用.reset(token)

def 現用():
    return _現用.get()

def 快取(鍵, 建):
    版 = 現用()
    if 版 is None:
        return 建()
    if 鍵 not in 版._快取:
        版._快取[鍵] = 建()
    return 版._快取[鍵]

def 逐列(名):
    return _列(現用().文(名))
