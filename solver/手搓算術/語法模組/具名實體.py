# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
表 = json.loads((Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '具名實體.json').read_text(encoding='utf-8'))
_號 = 表['代號']
_一 = re.compile("(?<![A-Za-z'’-])(?P<類>[A-Za-z]{2,}) (?P<號>" + _號 + ')(?![A-Za-z0-9-])')

def 找(文: str, 類詞=None) -> list:
    出 = []
    for m in _一.finditer(文 or ''):
        類 = m['類'].lower()
        if 類詞 is None or 類 in 類詞:
            出.append((m.start(), m.end(), 類, m['號']))
    return 出

def 名(類: str, 號: str) -> str:
    return f'{類[:1].upper()}{類[1:].lower()} {號}'

def 拆(名字: str):
    m = _一.fullmatch((名字 or '').strip())
    return (m['類'].lower(), m['號']) if m else None

def 心(名字: str) -> str:
    分 = 拆(名字)
    return 分[0] if 分 else (名字 or '').strip().lower().split()[-1]
_中號 = f"(?:{_號}|[{表['中文代號']}])"
_中前 = re.compile(f'(?P<號>{_中號}) ?(?P<類>[\\u4e00-\\u9fff]+)')
_中後 = re.compile(f'(?P<類>[\\u4e00-\\u9fff]+) ?(?P<號>{_中號})')

def 中文號(句: str, i: int, 後面能數=lambda 尾: False) -> str:
    字 = 句[i:i + 1]
    if not re.fullmatch(_中號, 字):
        return ''
    if 字.isascii():
        m = re.match('(\\d*) ?(.*)', 句[i + 1:])
        if re.match('[A-Za-z0-9]', 句[i - 1:i] if i else '') or re.match('[A-Za-z]', 句[i + 1:]) or (m[1] and (not 後面能數(m[2]))):
            return ''
    return 字

def 中文拆(詞: str):
    m = _中前.fullmatch(詞 or '') or _中後.fullmatch(詞 or '')
    return (m['類'], m['號']) if m else None
