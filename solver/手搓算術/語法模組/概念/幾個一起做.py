# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 拆兩句
import 詞形
from 基本.查 import 字式
_段 = 字式('一段時間')
_每 = 字式('每一個')
_同款 = f"(?:{字式('一樣的一批')}|equal)"
_照樣 = f"(?:all )?(?:work(?:ing|s)? )?at (?:the|a|this|that) (?:same )?(?:{字式('一直一樣的')} )?(?:rate|pace|speed)(?: (?:{_每}|for (?:{_每})|as before)(?: [a-z]+)?)?"
_一樣的 = re.compile(f'^(?P<前>(?:It (?:takes|took) |If )?(?:\\d+|[A-Za-z]+(?:-[a-z]+)?) ){_同款} (?P<後>[a-z]+s .*\\b(?:{_段})s?\\b.*)$')
_尾巴照樣 = re.compile(f'^(?P<前>.*\\b(?:{_段})s?\\b[^,]*), {_照樣}\\.$')
_一隊 = re.compile(f'^(?P<頭>(?:An?|The) (?:team|crew|group|set) of )(?P<群>(?:\\d+|[a-z]+) [a-z]+s) (?P<動>[a-z]+s) (?P<後>\\d.*\\b(?:{_段})s?\\b.*)$')

def 拆(句: str) -> list:
    if not 句.isascii() or 句.rstrip().endswith('?'):
        return []
    if (m := _尾巴照樣.match(句)):
        return 拆兩句.寫(句, [(0, m.end('前')), '.'])
    if (m := _一樣的.match(句)):
        return 拆兩句.寫(句, [(0, m.end('前')), (m.start('後'), len(句))])
    if (m := _一隊.match(句)) and (原 := 詞形.動詞原形(m['動'])) and (原 != m['動']):
        return 拆兩句.寫(句, [(m.start('群'), m.end('群')), ' ', 原, ' ', (m.start('後'), len(句))])
    return []
