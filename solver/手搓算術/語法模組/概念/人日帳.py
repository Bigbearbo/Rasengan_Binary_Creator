# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _咬合(題: str) -> tuple:
    from .認角色 import 讀數
    句們, 們, _ = 讀數(題)
    文 = ' '.join(句們)
    點 = [0]
    for 句 in 句們:
        點.append(點[-1] + len(句) + 1)
    位 = lambda x: 點[x.句] + x.起
    問起 = max((m.start() for m in re.finditer('(?i)\\bhow many\\b', 文)), default=-1)
    問 = 文[問起:]
    if 問起 < 0 or not _有('轉幾圈', 問) or _有('齒輪不碰', 文):
        return (None, '')
    齒們 = [x for x in 們 if 位(x) < 問起 and _有('幾齒', 文[位(x):位(x) + 40].split('.')[0]) and (not _有('轉幾圈', 文[位(x):位(x) + 25].split('.')[0]))]
    齒們 = [x for i, x in enumerate(齒們) if x.值 not in {y.值 for y in 齒們[:i]}]
    圈們 = [x for x in 們 if 位(x) < 問起 and x.值 is not None and all((x is not y for y in 齒們)) and _有('轉幾圈', 文[位(x):位(x) + 25].split('.')[0].split(',')[0])]
    if len(齒們) != 2 or len(圈們) != 1 or any((x.值 <= 0 for x in (*齒們, *圈們))):
        return (None, '')
    小, 大 = sorted(齒們, key=lambda x: x.值)
    名 = {}
    for x in 齒們:
        if (m := re.search('(?i)\\bgear ([A-Z]) (?:has|with)(?: about)? $', 文[:位(x)])):
            名[m[1].upper()] = x

    def 哪個(段: str):
        出 = [x for w, x in (('小的', 小), ('大的', 大), ('第一個', 齒們[0]), ('第二個', 齒們[1])) if _有(w, 段)]
        出 += [名[m[1].upper()] for m in re.finditer('(?i)\\bgear ([A-Z])\\b', 段) if m[1].upper() in 名]
        出 += [x for x in 齒們 if re.search(f'\\b{x.值}-(?:tooth|teeth|toothed)\\b', 段)]
        return 出[0] if len({id(x) for x in 出}) == 1 else None
    圈 = 圈們[0]
    頭 = max((文.rfind(k, 0, 位(圈)) for k in ('. ', ', ', 'If ', 'When ')))
    轉的, 問的 = (哪個(文[頭 + 1:位(圈)]), 哪個(re.sub('(?i)\\bhow many\\b', '', 問)))
    if 轉的 and 問的 is None and _有('另一個', 問):
        問的 = next((x for x in 齒們 if x is not 轉的))
    if 轉的 is None or 問的 is None or 轉的 is 問的:
        return (None, '')
    return (str(轉的.值 * 圈.值 / 問的.值), f'走過 {轉的.值 * 圈.值} 齒 ÷ {問的.值}')

def 答(題: str) -> tuple:
    if 題.isascii() and re.search('\\?\\s*$', 題) and _有('齒輪', 題):
        return _咬合(題)
    if not 題.isascii() or not re.search('\\?\\s*$', 題) or _有('不碰', 題) or (not _有('做事', 題)):
        return (None, '')
    from . import 一起做完
    from .合起來算 import _倍, _末, _是時間
    from .每份連著乘 import _原形, _是人
    from .認角色 import 讀數
    if 一起做完._有('分不了的事', 題):
        return (None, '')
    句們, 們, _ = 讀數(re.sub('\\b[23]-?D ', '', 題))
    們 = sorted((x for x in 們 if x.名), key=lambda x: (x.句, x.起))
    if not 3 <= len(們) <= 5 or not 句們:
        return (None, '')
    問 = re.split('(?i)(?=\\bhow (?:many|long|much)\\b)', 句們[-1])[-1]
    誰 = _問的人(問, 們) or next((_末(x.名) for x in 們 if _是人(_末(x.名))), '') or _做事的東西(句們, 們)
    種 = lambda x: '時' if _是時間(x.名) else '人' if 誰 and (_末(x.名) == 誰 or (_是人(誰) and _是人(_末(x.名)))) else '件'
    段們 = {}
    for x in 們:
        段們.setdefault(_第幾段(句們[x.句], x), []).append((種(x), x))
    齊 = [k for k, v in 段們.items() if {'人', '時'} <= {a for a, _ in v} and len({a for a, _ in v}) == len(v)]
    if len(齊) == 2 and (not 們[-1].句 == 齊[1][0]):
        return (None, '')
    舊 = dict(段們[齊[0]]) if 齊 else {}
    新 = [(a, x) for k, v in 段們.items() if 齊 and k != 齊[0] for a, x in v if not (a in 舊 and 舊[a].值 == x.值)]
    if not 舊 or not 新 or len({a for a, _ in 新}) != len(新) or any((x.值 <= 0 for x in 們)) or (('件' in 舊) != ('件' in dict(新)) and (not _問幾件(問, 舊))):
        return (None, '')
    新 = dict(新)
    if '件' in 舊 and '件' in 新 and (_末(舊['件'].名) != _末(新['件'].名)):
        return (None, '')
    人, 時 = (舊['人'].值, 舊['時'].值)
    件 = 新['件'].值 / 舊['件'].值 if '件' in 新 else 1
    if (m := _有('問多久', 問)) and '人' in 新 and ('時' not in 新):
        倍 = _倍(_原形(舊['時'].名), _原形(m['時'].lower())) if m['時'] else 1
        return (None, '') if 倍 is None else (str(人 * 時 * 件 / 新['人'].值 * 倍), f"{人 * 時} 個工 ÷ {新['人'].值}")
    倍 = _倍(_原形(舊['時'].名), _原形(新['時'].名)) if '時' in 新 else None
    if 倍 is None:
        return (None, '')
    if _問的人(問, 們) and '人' not in 新:
        得 = 人 * 時 * 倍 * 件 / 新['時'].值
        return (str(得), f"{人 * 時} 個工 ÷ {新['時'].值}") if 得.denominator == 1 else (None, '')
    if '人' in 新 and _問幾件(問, 舊):
        return (str(舊['件'].值 / (人 * 時 * 倍) * 新['人'].值 * 新['時'].值), f"一個工做 {舊['件'].值 / (人 * 時)}")
    return (None, '')

def _做事的東西(句們: list, 們: list) -> str:
    from .合起來算 import _是時間, _末
    段們 = {}
    for x in 們:
        段們.setdefault(_第幾段(句們[x.句], x), []).append(x)
    for 這 in 段們.values():
        物 = [_末(x.名) for x in 這 if not _是時間(x.名) and (not re.search(f"(?i){字()['做事']} (?:the |all |about )?$", 句們[x.句][:x.起]))]
        if len(物) < len(這) and 物 and (sum((_末(y.名) == 物[0] for y in 們)) == 2 or _問的人(句們[-1], 們) == 物[0]):
            return 物[0]
    return ''

def _第幾段(句: str, x) -> tuple:
    return (x.句, len(re.findall('(?i), | if | when | since ', 句[:x.起])))

def _問幾件(問: str, 舊: dict) -> bool:
    from .合起來算 import _末
    from .每份連著乘 import _原形
    m = _有('問幾個人', 問)
    return bool(m and '件' in 舊 and (_末(舊['件'].名) in {_原形(w) for w in m['誰'].lower().split()}))

def _問的人(問: str, 們: list) -> str:
    from .合起來算 import _是時間, _末
    from .每份連著乘 import _原形, _是人
    m = _有('問幾個人', 問)
    字們 = [_原形(w) for w in m['誰'].lower().split()] if m else []
    return next((_末(x.名) for x in 們 if _末(x.名) in 字們 and (not _是時間(x.名)) and (_是人(_末(x.名)) or _有('要幾個', 問))), '')
