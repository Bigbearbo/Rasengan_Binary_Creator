# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _小字(文: str) -> set:
    return set(文.lower().replace(',', ' ').replace('.', ' ').split())

def _讀(句: str) -> tuple:
    import 基本
    行 = 基本.讀(句)
    return ({d['號']: d for d in 語.取欄(行, '詞') if d['位']}, 語.取欄(行, '動'), 語.取欄(行, '角'))

def _尾巴(句: str) -> tuple:
    if not 句.endswith('.') or not _小字(句) & set(字()['也']):
        return ()
    詞, 動們, 角 = _讀(句)
    if not 動們 or (末 := 動們[-1])['原形'] not in 字()['助'] or 末['情形'] != '發生':
        return ()
    主們 = [詞[d['誰']] for d in 角 if d['號'] == 末['號'] and d['角色'] == '主' and (d['誰'] in 詞)]
    if not 主們 or (len(主們) > 1 and any((d['型別'] != '人' for d in 主們))):
        return ()
    起 = min(int(主們[0]['位']), int(末['位']))
    後面 = _小字(句[起:]) - {d['原字'].lower() for d in 主們} - {末['原字'].lower(), 'and', 'the', 'thing', 'as'}
    if not _小字(句[起:]) & set(字()['也']) and (not _小字(句[:起]) & {'so'}) or 後面 - set(字()['也']):
        return ()
    if 'well' in _小字(句[起:]) and ' as well' not in 句[起:]:
        return ()
    前 = 句[:起].rstrip()
    for 尾 in ('so', 'and', ','):
        前 = 前[:-len(尾)].rstrip() if 前.lower().endswith(尾) and (尾 == ',' or 前[:-len(尾)][-1:] in ('', ' ')) else 前
    return (前 + '.' if 前 else '', [d['原字'] for d in 主們], 末)

def _再做一次(前: str, 誰們: list, 助: dict) -> list:
    詞, 動們, 角 = _讀(前)
    if len(動們) != 1 or 動們[0]['情形'] not in ('發生', '能', '打算', '還沒') or _小字(前) & set(字()['是別人的']) or (not any((c.isdigit() for c in 前))):
        return []
    主 = [詞[d['誰']] for d in 角 if d['號'] == 動們[0]['號'] and d['角色'] == '主' and (d['誰'] in 詞)]
    if len(主) != 1 or 主[0]['型別'] != '人' or int(主[0]['位']):
        return []
    述 = 前[len(主[0]['原字']):]
    頭 = 述.split()[0].lower()
    if (頭 in 字()['助'] or 助['原形'] != 'do') and 頭 != 助['原字'].lower() or (助['原形'] == 'do' and 助['時態'] != 動們[0]['時態']):
        return []
    return [w + 述 for w in 誰們]

def _一樣多(句: str, 前: str) -> str:
    if not 前 or not 句.endswith((' the same number.', ' the same amount.')):
        return 句
    import 基本
    行 = 基本.讀(前)
    受 = {d['誰'] for d in 語.取欄(行, '角') if d['角色'] == '受'}
    有數 = {d['跟'] for d in 語.取欄(行, '數') if d['值'].isdigit()}
    物 = [d['原字'] for d in 語.取欄(行, '詞') if d['號'] in 受 & 有數]
    return f'{句[:-1]} of {物[0]}.' if len(物) == 1 else 句

def 照題(題: str) -> str:
    import 題文正規
    if not 題.isascii() or not _小字(題) & {*字()['也'], 'same'} or len((句們 := 題文正規.切句(題))) < 2:
        return 題
    新 = 換(句們[:-1])
    return ' '.join([*新, 句們[-1]]) if 新 != 句們[:-1] else 題

def 換(句們: list) -> list:
    出 = []
    for 句 in 句們:
        句 = _一樣多(句, 出[-1] if 出 else '')
        if (尾 := _尾巴(句)):
            前, 誰們, 助 = 尾
            if (再 := _再做一次(前 or (出[-1] if 出 else ''), 誰們, 助)):
                出 += [前] * bool(前) + 再
                continue
        出.append(句)
    return 出
