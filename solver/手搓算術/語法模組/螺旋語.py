# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import time
from pathlib import Path
表檔 = Path(__file__).resolve().parent / '螺旋語版本表.json'
_快: dict = {}
if getattr(re, '_MAXCACHE', 0) and re._MAXCACHE < 6000:
    re._MAXCACHE = 6000

def 版本表() -> dict:
    今 = time.monotonic()
    if 今 >= _快.get('下次看', 0) or _快.get('檔') is not 表檔:
        時 = 表檔.stat().st_mtime_ns
        if (_快.get('檔'), _快.get('時')) != (表檔, 時):
            _快.update(檔=表檔, 時=時, 表=json.loads(表檔.read_text(encoding='utf-8')))
        _快['下次看'] = 今 + 1
    return _快['表']

def 格式(版: int | None=None) -> dict:
    if 版 is None and _快.get('現') and (time.monotonic() < _快['下次看']) and (_快['檔'] is 表檔):
        return _快['現']
    表 = 版本表()
    _快['現'] = 表['格式'][str(表['現行格式'])]
    return 表['格式'][str(版)] if 版 else _快['現']

def 詞版(詞: str):
    d = 版本表()['詞'].get(詞)
    return (d['包'], d['起']) if d else None

def 狀態們() -> dict:
    return 版本表()['狀態']

def _認格式(首行: str):
    for 號 in sorted(map(int, 版本表()['格式']), reverse=True):
        頭 = 格式(號)['行頭']['版']
        if 首行.startswith(頭):
            包們 = {m[1]: int(m[2]) for m in re.finditer('(\\S+?)v(\\d+)', 首行[len(頭):])}
            if 包們.pop('格式', 1) == 號:
                return (號, 包們)
    raise ValueError(f"第一行要寫語言版本，例：{格式()['行頭']['版']}核心v1")

def 拆信(信: str) -> tuple[dict, list[str]]:
    行們 = 信.split('\n')
    號, 包們 = _認格式(行們[0])
    內 = [x for x in 行們[1:] if x.strip()]
    現 = 版本表()['現行格式']
    內 = 內 if 號 == 現 else [_換格式(x, 號, 現) for x in 內]
    交接 = 版本表().get('交接', {})
    if 交接 and (交接['包'] in 包們 or _有交接(內)) and (包們.get(交接['包']) != 交接['起']):
        raise ValueError('不支援或沒宣告交接版')
    return (包們, 內)

def _換格式(x: str, 從: int, 到: int) -> str:
    舊, 新 = (格式(從), 格式(到))
    種 = 種類(x, 從)
    if 種 not in 舊['行頭']:
        return x
    身 = x[len(舊['行頭'][種]):]
    if 種 not in 舊['欄']:
        return 新['行頭'][種] + 身
    值 = dict(zip(舊['欄'][種], 身.split(舊['分隔'], len(舊['欄'][種]) - 1)))
    return 新['行頭'][種] + 新['分隔'].join((值.get(k, '') for k in 新['欄'][種]))
_種過: dict = {}

def 種類(x: str, 格: int | None=None) -> str:
    if 格 is not None:
        return next((k for k, 頭 in 格式(格)['行頭'].items() if x.startswith(頭)), '事實')
    頭們 = 格式()['行頭']
    if _種過.get('頭們') is not 頭們 or len(_種過) > 20000:
        _種過.clear()
        _種過['頭們'] = 頭們
    if (有 := _種過.get((x,))) is None:
        有 = _種過[x,] = next((k for k, 頭 in 頭們.items() if x.startswith(頭)), '事實')
    return 有

def 取(行們: list[str], 種: str) -> list[str]:
    頭 = 格式()['行頭'][種]
    return [x[len(頭):] for x in 行們 if x.startswith(頭)]
_取過: dict = {}

def 取欄(行們: list[str], 種: str) -> list[dict]:
    f = 格式()
    if _取過.get('格') is not f or len(_取過) > 4000:
        _取過.clear()
        _取過['格'] = f
    鍵 = (種, tuple(行們))
    if (有 := _取過.get(鍵)) is None:
        頭 = f['行頭'][種]
        有 = _取過[鍵] = [拆(x)[1] for x in 鍵[1] if x.startswith(頭)]
    return [dict(d) for d in 有]
_拆過 = {}
帶乘號的 = {'數', '成', '份'}

def 拆(x: str) -> tuple[str, dict]:
    f = 格式()
    if _拆過.get('格') is not f:
        _拆過.clear()
        _拆過['格'] = f
    if (有 := _拆過.get((x,))) is not None:
        return (有[0], dict(有[1]))
    種 = 種類(x)
    欄 = f['欄'].get(種)
    if 欄 is None:
        raise ValueError(f'這種行沒有登記欄位：{x[:40]}')
    值 = x[len(f['行頭'][種]):].split(f['分隔'])
    if 種 in 帶乘號的 and len(值) == len(欄):
        i = 欄.index('值')
        欄, 值 = ([*欄, '乘'], [*值, '*' if 值[i].endswith('*') else ''])
        if 種 == '成' or '/' in 值[i] or ('怎麼跟' in 欄 and 值[欄.index('怎麼跟')] == '倍'):
            值[i] = 值[i].removesuffix('*')
    if len(值) != len(欄):
        raise ValueError(f'{種} 要 {len(欄)} 欄，這行有 {len(值)} 欄：{x[:80]}')
    if len(_拆過) > 20000:
        _拆過.clear()
        _拆過['格'] = f
    _拆過[x,] = (種, dict(zip(欄, 值)))
    return (種, dict(zip(欄, 值)))

def 幾倍(d: dict):
    from fractions import Fraction
    return Fraction(d['值'].removesuffix('*'))

def 改(x: str, **新) -> str:
    種, d = 拆(x)
    if (多 := (set(新) - set(d))):
        raise ValueError(f"{種} 沒有這幾欄：{'、'.join(sorted(多))}")
    return 行(種, *(新.get(k, v) for k, v in d.items()))

def 行(種: str, *值) -> str:
    f = 格式()
    欄 = f['欄'].get(種)
    if 欄 is None:
        return f['行頭'][種] + ' '.join(map(str, 值))
    if 種 in 帶乘號的 and len(值) == len(欄) + 1:
        i = 欄.index('值')
        值 = [f"{str(v).removesuffix('*')}{值[-1]}" if k == i else v for k, v in enumerate(值[:-1])]
    if len(值) != len(欄):
        raise ValueError(f"{種} 要 {len(欄)} 欄：{'、'.join(欄)}")
    淨 = [str(v).replace(f['分隔'], '／').replace('\n', ' ') for v in 值]
    if 種 == '掛' and 淨[欄.index('狀態')].split('=')[0] not in 狀態們():
        raise ValueError(f"狀態沒登記：{淨[欄.index('狀態')]}（先加進 螺旋語版本表.json）")
    return f['行頭'][種] + f['分隔'].join(淨)

def 事實詞(行們: list[str]) -> list[str]:
    出 = []
    for x in 行們:
        if 種類(x) == '事實' and (m := re.match('(?:t[\\d.]+ )?\\(?([^\\s(（)]+)', x)):
            出.append(m[1])
    return 出

def _有交接(行們):
    擴 = 版本表().get('交接', {})
    return 擴 and (any((種類(x) in 擴['出版本的行'] for x in 行們)) or any((d['線索'].startswith(f"{擴['包']}v") for d in 取欄(行們, '字條'))))

def 組信(行們: list[str]) -> str:
    高 = {'核心': 1}
    for w in 事實詞(行們):
        if (v := 詞版(w)):
            高[v[0]] = max(高.get(v[0], 0), v[1])
    交接 = 版本表().get('交接', {})
    if 交接 and _有交接(行們):
        高[交接['包']] = 交接['起']
    現 = 版本表()['現行格式']
    頭 = ([f'格式v{現}'] if 現 != 1 else []) + [f'{k}v{v}' for k, v in 高.items()]
    return '\n'.join([格式()['行頭']['版'] + ' '.join(頭), *行們])

class 不完整(ValueError):
    pass

def _包(層: int, 名: str, 行們: list[str], 幾件: int) -> list[str]:
    return [行('開', 層, 名, 幾件), *行們, 行('句號', 層, 名)]

def 組層(句們: list[tuple]) -> str:
    表 = 版本表()['分層']
    出 = []
    for 名, 原文, 行們 in 句們:
        段 = {'原文': 原文.split('\n')} if 原文 else {}
        for x in 行們:
            段.setdefault(表['歸'].get(種類(x), '讀到'), []).append(x)
        有 = [t for t in 表['標籤'] if t in 段]
        出 += _包(2, 名, [y for t in 有 for y in _包(1, t, 段[t], len(段[t]))], len(有))
    return '\n'.join([行('層', len(表['層名']), '、'.join(表['層名'])), *_包(3, '題', 出, len(句們))])

def 拆層(信: str) -> dict:
    行們, 表, i = (信.split('\n'), 版本表()['分層'], 1)
    if 行們[0] != 行('層', len(表['層名']), '、'.join(表['層名'])):
        raise 不完整('開頭沒說有幾層')

    def 開(層):
        nonlocal i
        d = 拆(行們[i])[1] if i < len(行們) and 種類(行們[i]) == '開' else {}
        if d.get('層') != str(層) or not d['幾件'].isdigit():
            raise 不完整(f'第 {i + 1} 行該開第 {層} 層')
        i += 1
        return (d['名'], int(d['幾件']))

    def 收(層, 名):
        nonlocal i
        if i >= len(行們) or 行們[i] != 行('句號', 層, 名):
            raise 不完整(f'第 {i + 1} 行該收第 {層} 層的 {名}')
        i += 1
    出 = {}
    題, 幾句 = 開(3)
    for _ in range(幾句):
        句, 幾段 = 開(2)
        if 句 in 出:
            raise 不完整(f'{句} 寫了兩次')
        出[句] = {}
        for _ in range(幾段):
            標, 幾行 = 開(1)
            if 標 not in 表['標籤'] or 標 in 出[句]:
                raise 不完整(f'「{標}」沒有這種段，或寫了兩次')
            出[句][標] = 行們[i:i + 幾行]
            i += 幾行
            收(1, 標)
        收(2, 句)
    收(3, 題)
    if i != len(行們):
        raise 不完整('題的句號後面還有東西')
    return 出

def 沒回的(拆好: dict) -> list[tuple]:
    問 = [(句, d['代號']) for 句, 段 in 拆好.items() for d in 取欄(段.get('詢問', []), '空')]
    答 = set()
    for 句, 段 in 拆好.items():
        for 代 in [d['代號'] for 種 in ('填', '選') for d in 取欄(段.get('答覆', []), 種)]:
            誰們 = [q for q in 問 if q[1] == 代]
            答 |= {(句, 代)} & {*誰們} or ({*誰們} if len(誰們) == 1 else set())
    return [q for q in 問 if q not in 答]
