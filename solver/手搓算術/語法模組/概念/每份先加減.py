# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _那半句(句: str, x) -> str:
    點 = [0, *(m.end() for m in re.finditer(f"(?i){字()['分界']}", 句)), len(句)]
    頭, 尾 = next(((a, b) for a, b in zip(點, 點[1:]) if a <= x.起 < b))
    return 句[頭:尾]

def _是那幾份(段: str, 份: str, 全: str) -> bool:
    from .每份連著乘 import _原形, _是人
    if not (m := _有('每個什麼', 段)):
        return bool(_有('各', 段))
    前頭 = []
    for w in m['後'].lower().split():
        r = _原形(w)
        if r in (份, 'one') or r == 'them' or (_是人(份) and _是人(r)):
            return all((v in 全 for v in 前頭))
        前頭.append(w)
    return False

def _多還是少(句: str, x) -> int:
    段, 後 = (_那半句(句, x), 句[x.迄:])
    if _有('從每個', 段):
        return -1
    if _有('給的', 段) and _有('給每個', 後):
        return 1
    少, 多 = (bool(_有('少了', 段)), bool(_有('多了', 段)))
    return 0 if 少 == 多 else 1 if 多 else -1

def _問那些變的(句們: list, 本, 變, 名們: set) -> bool:
    from .每份連著乘 import _原形, _是人
    字們 = lambda x: {_原形(w) for w in re.findall('[a-z]+', re.sub("\\bnot [a-z]+|\\b[a-z]+n't [a-z]+", '', x.lower())) if not _是人(w)} - {_原形(w) for w in 字()['小字']} - 名們
    return bool(字們(_那半句(句們[變.句], 變)) - 字們(_那半句(句們[本.句], 本)) & 字們(re.split('(?i)\\bhow (?:many|much)\\b|\\bnumber of\\b', 句們[-1])[-1]))

def _分三種(句們: list, 們: list, 問句: str):
    from .合起來算 import _是時間, _末
    from .每份連著乘 import _原形
    問字 = [_原形(w) for w in re.findall('[a-z]+', re.split('(?i)\\bhow (?:many|much)\\b', 問句)[-1].lower())]
    同 = lambda a, b: a == b or (min(len(a), len(b)) > 3 and (a.endswith(b) or b.endswith(a)))
    身 = [x for x in 們 if x.名 and x.句 < len(句們) - 1]
    物 = next((_末(x.名) for w in 問字 for x in 身 if 同(_末(x.名), w) and sum((同(_末(y.名), w) for y in 身)) >= 2), None)
    if not 物:
        return None
    們 = sorted(們, key=lambda x: (x.句, x.起))
    東, 別 = ([x for x in 們 if 同(_末(x.名), 物)], {x.值 for x in 們 if not 同(_末(x.名), 物) and (not _是時間(x.名))})
    if len(別) != 1 or len(東) != 2 or any((x.句 == len(句們) - 1 for x in 東)) or (東[0].句 == 東[1].句 and (not _有('每份', 句們[東[0].句][:東[1].起]))):
        return None
    本, 變 = 東
    份 = next((_末(x.名) for x in 們 if x.值 in 別 and (not 同(_末(x.名), 物)) and (not _是時間(x.名))))
    前文 = ' '.join(句們[:本.句 + 1]).lower()
    if not 份 and (m := _有('每個什麼', 句們[變.句])):
        前字 = {_原形(w) for w in re.findall('[a-z]+', 前文)}
        份 = next((_原形(w) for w in m['後'].lower().split() if _原形(w) in 前字), 'one' if m['後'].split()[0] == 'one' else '')
    if not 份 or not _有('每份', 句們[本.句]) or ((名 := _有('問誰', 問句)) and 名['名'].lower() not in 前文):
        return None
    向 = _多還是少(句們[變.句], 變)
    if not 向 and _有('剩', 問句) and (not _有('多了', _那半句(句們[變.句], 變))):
        向 = -1
    只一 = bool(_有('只有一個', 句們[變.句]))
    這 = _那半句(句們[變.句], 變) if 變.句 == 本.句 else 句們[變.句]
    if not 向 and _問那些變的(句們, 本, 變, {物, 份}):
        向 = -1
    if not 向 or (not 只一 and (not _是那幾份(這, 份, 前文))) or (本.句 != 變.句 and _多還是少(句們[本.句], 本) < 0):
        return None
    return (別.pop(), 本.值, (變.值, 向, 只一), _問那些變的(句們, 本, 變, {物, 份}) and (not _有('剩', 問句)))

def 答(題: str) -> tuple:
    題 = 題.replace('—', ', ')
    if not 題.isascii() or not re.search('\\?\\s*$', 題):
        return (None, '')
    from .認角色 import 讀數
    題 = re.sub(f"(?i){字()['沒變的']}", '', 題)
    if _有('不碰', 題):
        return (None, '')
    句們, 們, _ = 讀數(題)
    問句 = 句們[-1] if 句們 else ''
    if len(句們) < 2 or _有('問別的', 問句) or (not (得 := _分三種(句們, 們, 問句))):
        return (None, '')
    幾, 本, (變, 向, 只一), 問變的 = 得
    if 幾.denominator != 1 or 幾 < 2 or (向 < 0 and 變 > 本):
        return (None, '')
    後 = 本 + 向 * 變
    不是 = _有('不是那樣的', 問句) if 向 < 0 else None
    if not 不是 and (問變的 or (_有('問拿走的' if 向 < 0 else '問多的', 問句) and (not _有('剩', 問句)))):
        return (None, '') if 只一 or _有('問每一個', 問句) else (str(變 * 幾), f'每份變 {變} × {幾} 份')
    if not 不是 and (not _有('問剩的', 問句)) and (not _有('一共', 問句)):
        return (None, '')
    if _有('問每一個', 問句):
        return (None, '') if 只一 else (str(後), f'每份 {本} 變成 {後}')
    if 只一:
        return (str(本 * 幾 + 向 * 變), f'{本} × {幾}，只有一份變 {向 * 變}')
    return (str(後 * 幾), f'每份 {本} 變成 {後}，× {幾} 份')
