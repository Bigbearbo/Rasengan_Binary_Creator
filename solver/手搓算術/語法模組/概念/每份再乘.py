# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(文: str, 們) -> bool:
    return any((re.search(f'(?i)(?<![\\w-]){re.escape(w)}(?![\\w-])', 文) for w in 們))

def _名(文: str) -> set:
    import 詞形
    from 還剩幾個要做 import _單數
    出 = []
    for w in re.findall('[a-z-]+', 文.lower())[:3]:
        if w in ('of', 'per', 'in', 'for', 'to', 'and', 'at', 'on', 'are', 'is', 'do', 'does', 'will', 'can') or (出 and _單數(出[-1]) != 出[-1] and 詞形.查動詞(w)):
            break
        出.append(w)
    return {_單數(w) for w in ([w for w in 出 if _單數(w) != w] or 出[-1:])[:1]}

def 照題(題: str) -> str:
    份, 量, 換, 缺 = _認(題)
    return f'{份} boxes cost {量} dollars. How many dollars do {換} boxes cost?' if 換 and (not 缺) else 題

def 缺什麼(題: str) -> str:
    return _認(題)[3]

def _認(題: str) -> tuple:
    import 接基本行
    import 文法部件
    import 英文拆接
    import 題文正規
    沒有 = ('', '', '', '')
    題2 = 英文拆接.大數字(題, 2)
    *身, 問 = 題文正規.切句(題2) or ['']
    大小不同 = re.search('(?i)\\bof different [a-z]+\\b', 題2)
    if not 身 or 接基本行.中文題(題) or re.search('[%$/]|\\d\\.\\d|\\d:\\d', 題2) or _有(re.sub('(?i)\\bat (?:the|this|that) [^,.?]*|\\bof different [a-z]+|\\bat the same price each', '', 題2), 字()['不是照比例']):
        return 沒有
    數 = lambda t: list(re.finditer('(?<![\\w.-])\\d+(?![\\w-])', t))
    有數 = [s for s in 身 if re.search('\\d', s)]
    if len(有數) != 1 or not (前 := 數(有數[0])) or len((後 := 數(問))) != 1:
        return 沒有
    名們, 換名 = ([_名(有數[0][m.end():]) for m in 前], _名(問[後[0].end():]))
    照比例 = _有(題2, 字()['一樣多']) or any((re.search(f'(?i)\\b{w}s?\\b', 問) for w in 字()['幾份就幾倍']))
    if len(前) == 1 and 換名 and (換名 == 名們[0]) and re.search('(?i)\\bsame (?:price|weight|size|cost)\\b', 有數[0]) and re.search('(?i)\\bhow (?:much|many)\\b', 問):
        return (前[0][0], '', 後[0][0], f"題目沒說 {前[0][0]} 個 {''.join(換名)} 一共多少")
    if len(前) != 2 or not 換名 or (換名 == 名們[0]) == (換名 == 名們[1]):
        return 沒有
    份 = 0 if 換名 == 名們[0] else 1
    量名 = 名們[1 - 份]
    問的 = re.search('(?i)\\bhow many ((?:[a-z-]+ ?){1,3})', 問)
    if 問的 and _名(問的[1]) != 量名 or (not 問的 and (not re.search('(?i)\\bhow (?:much|heavy|far)\\b', 問))) or (not 照比例):
        return 沒有
    if _是時間(量名) or (_是時間(名們[份]) and '人' in 文法部件.型別(''.join(量名))):
        return 沒有
    return (前[份][0], 前[1 - 份][0], 後[0][0], f"{大小不同[0][3:]}：每個 {''.join(換名)} 不一樣，題目沒說別的有多少" if 大小不同 else '')

def _是時間(名: set) -> bool:
    from 事實_做量 import _單位
    return any((_單位(w)[0] == '時' for w in 名))
