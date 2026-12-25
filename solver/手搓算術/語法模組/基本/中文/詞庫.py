# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
from collections import Counter
from functools import lru_cache
from pathlib import Path
import 具名實體
from 常識 import 中文往上
_夾 = Path(__file__).resolve().parent
_缺 = Counter()
_不算兩種 = (('食物', '植物'), ('地方', '東西'))
_數頭 = '一二兩三四五六七八九十百千萬半幾每這那'

@lru_cache(1)
def _表() -> tuple:
    補 = json.loads((_夾 / '補表.json').read_text(encoding='utf-8'))
    翻 = lambda d: {w: k.split() for k, v in d.items() for w in v.split()}
    檔 = _夾 / 'COW詞表.json'
    return (json.loads(檔.read_text(encoding='utf-8')) if 檔.exists() else {}, 翻(補['整詞']), 翻(補['單字']), 補['假的']['開頭'].split(), set(補['不是東西']['詞'].split()))

@lru_cache(1)
def 補尾() -> set:
    return set(json.loads((_夾 / '對照表.json').read_text(encoding='utf-8'))['尾巴是一塊一塊的'].split())

def _cow(詞: str) -> list:
    全 = _表()[0].get(詞, {}).get('名', {})
    型 = {k: n for k, n in 全.items() if k != '不明'}
    頭 = max(型.values(), default=0)
    if 全.get('不明', 0) > 頭:
        return []
    return [k for k, n in 型.items() if n * 2 > 頭]

@lru_cache(1)
def _動物的家人() -> set:
    return set(json.loads((_夾 / '補表.json').read_text(encoding='utf-8'))['動物的家人'].split())

@lru_cache(20000)
def _查(詞: str) -> tuple:
    if not 詞:
        return ([], '', '')
    _, 整, 單, 假, 不是 = _表()
    if 詞 in 不是:
        return ([], '', '不是東西')
    if 詞 in 整:
        return (整[詞], 詞, '整詞')
    if (分 := 具名實體.中文拆(詞)) and (not _cow(詞)):
        return _查(分[0])
    if len(詞) > 2 and 詞[-1] in 補尾() and _查(詞[:-1])[0]:
        return _查(詞[:-1])
    if len(詞) > 2 and 詞[-1] in '們倆':
        return _查(詞[:-1])
    if len(詞) == 1:
        return (單[詞], 詞, '單字') if 詞 in 單 else (_cow(詞), 詞, 'COW')
    if (頭 := next((h for h in 假 if 詞.startswith(h) and 詞 != h), '')):
        型 = _查(詞[len(頭):])[0]
        if not {'地方', '人', '一群人'} & set(型):
            return (['容器'] if '容器' in 型 else ['東西'], 頭, '假的')
    for i in range(len(詞) - 1):
        z = 詞[i:]
        if i and z in 不是:
            return ([], z, '不是東西')
        if i and z in _動物的家人() and (_查(詞[:i])[0][:1] == ['動物']):
            return (['動物'], 詞[:i], '動物的家人')
        if (型 := (整.get(z) if i else None)):
            return (型, z, '整詞')
        if (型 := _cow(z)):
            return (型, z, 'COW')
    心 = 詞[-2] if 詞[-1] in '子兒' else 詞[-1]
    return (單[心], 心, '單字') if 心 in 單 else ([], '', '')

def 查(詞: str) -> dict:
    型, 靠, 從 = _查(詞)
    if not 型:
        _缺[詞] += 1
    for 要, 讓 in _不算兩種:
        if 要 in 型 and 讓 in 型:
            型 = [要, *(k for k in 型 if k not in (要, 讓))]
    分 = 具名實體.中文拆(詞) if 靠 and 靠 != 詞 else None
    return {'型別': list(型), '靠': 靠, '從': 從, '往上': 中文往上.往上(分[0] if 分 else 詞)}

@lru_cache(1)
def _量詞數哪種() -> dict:
    return {w: v.split() for k, v in json.loads((_夾.parent.parent / '常識' / '量詞配什麼.json').read_text(encoding='utf-8')).items() if k != '說明' for w in k.split()}

def 量詞說的(量詞: str) -> str:
    能 = _量詞數哪種().get(量詞, ['東西'])
    準 = [x for x in 能 if x[0] != '?']
    return 準[0] if len(準) == 1 else '東西' if 能 else ''

def 數得了(量詞: str, 詞: str) -> str:
    型 = 查(詞)['型別'][:1]
    if not 型:
        return '不知道'
    能 = _量詞數哪種().get(量詞)
    if 能 is None:
        return '是' if 型[0] in ('東西', '食物', '飲料', '讀物', '穿戴', '植物') else '否'
    return '是' if 型[0] in 能 else '不知道' if f'?{型[0]}' in 能 else '否'

def 屬於(詞: str, 類: str) -> str:
    return 中文往上.屬於(詞, 類, 查(詞)['型別'], 查(類)['型別'])

def 是動詞(詞: str) -> bool:
    return '動' in _表()[0].get(詞, {})

def 整詞們() -> list:
    return [*_表()[1], *_表()[4]]

def 詞表的長詞() -> list:
    對 = json.loads((_夾 / '對照表.json').read_text(encoding='utf-8'))
    開頭 = set(對['樣子從名詞拆']['字'].split()) | {x for v in 對['介詞'].values() for x in v.split()} | set(_數頭)
    return [*(w for w, v in _表()[0].items() if len(w) > 2 and v.get('名') and (not (w[0] in 開頭 and (w[0] in _數頭 or _查(w[1:])[0]))))]

def 收批(檔: str) -> int:
    if not _缺:
        return 0
    p = Path(檔)
    舊 = Counter(json.loads(p.read_text(encoding='utf-8'))) if p.exists() else Counter()
    新 = sum((w not in 舊 for w in _缺))
    暫 = p.with_name(p.name + f'.{os.getpid()}.tmp')
    暫.write_text(json.dumps(dict((舊 + _缺).most_common()), ensure_ascii=False, indent=0), encoding='utf-8')
    os.replace(暫, p)
    _缺.clear()
    return 新
