# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import importlib
import json
import os
import re
from collections import namedtuple
from pathlib import Path
import 螺旋語 as 語
from 讀者寫行 import 字表 as _字表

@functools.lru_cache(maxsize=1)
def 登記() -> dict:
    return json.loads(Path(__file__).with_name('部件登記.json').read_text(encoding='utf-8'))

def 開(名: str) -> bool:
    部, 寫 = (登記()['接描述入口'], {x for x in re.split('[,、\\s]+', os.environ.get('吃基本行', '')) if x})
    if (外 := (寫 - {*部, '提到', '全部', '沒有'})):
        raise ValueError(f"部件登記.json 沒有這個部件：{'、'.join(sorted(外))}")
    return bool(寫 & {名, '全部'}) if 寫 else (部 | {'提到': 登記()['提到']})[名]['預設']

@functools.lru_cache(maxsize=64)
def 基本行(句: str) -> tuple:
    import 基本
    return tuple(基本.讀(句))

def _給基本行(部件):

    @functools.wraps(部件)
    def 讀(句: str) -> list:
        return [語.行('不懂', *(語.取欄([x], '不懂')[0] | {'原句': 句}).values()) if 語.種類(x) == '不懂' else x for x in 部件(list(基本行(str(句))))]
    return 讀

def 部件們() -> list:
    return [_給基本行(getattr(importlib.import_module(檔), 名)) for k, v in 登記()['接描述入口'].items() if 開(k) for 檔, 名 in [v['讀'].split(':')]]
東西 = namedtuple('東西', '字 類 位 多 開頭 就是 名')

def 開頭(類: str) -> str:
    return 類 if 類 in 登記()['型別對大類'] else 語.版本表()['運算大類'][類]

def 東西們(句: str, 基: list, 名們, 數位: set) -> list:
    import 換成問的單位
    字表 = _字表()
    詞 = {d['號']: d for d in 語.取欄(基, '詞')}
    角們, 動 = (語.取欄(基, '角'), {d['號']: d['原形'] for d in 語.取欄(基, '動')})
    有數 = {d['跟'] for d in 語.取欄(基, '數') if d['位'] and int(d['位']) in 數位}
    裡 = {r['號']: r['誰'] for r in 角們 if r['角色'] == '內' and r['號'] in 詞 and (r['誰'] in 詞)}
    一群 = {a for a in 裡 if 詞[a]['原形'] in 字表['一群的字']}
    併掉 = {裡[a] for a in 裡 if a not in 一群 and a in 有數 and (裡[a] not in 有數)}
    就是 = _就是誰(角們, 動, 詞)

    def 在(p, 名):
        return 名[0] <= p < 名[0] + len(名[1])

    def 在數裡(p, n):
        return n['位'] and int(n['位']) < p < int(n['位']) + len(n['原字'])

    def 修飾(號, 專):
        字們 = [(int(m['位']), m['修']) for m in 語.取欄(基, '修') if m['號'] == 號 and m['位'] and (m['寫的'] != '量詞') and (int(m['位']) < int(詞[號]['位'])) and (int(m['位']) not in 數位 | 詞位)]
        return [(p, 句[p:p + len(w)] if 專 else w) for p, w in sorted(字們) if w not in 字表['不算名字的形容詞']]
    詞位, 出 = ({int(d['位']) for d in 詞.values() if d['位']}, [])
    for 號, d in 詞.items():
        if 號 in 一群 | 併掉 or 就是.get(號) == '' or (not d['位']) or (d['原字'].lower() in 字表['不算東西的字']):
            continue
        位, 型 = (int(d['位']), d['型別'])
        專 = d['原字'][0].isupper() and d['原字'] == d['原形']
        if 位 in 數位 and d['原字'] != '$':
            continue
        修 = 修飾(號, 專)
        我 = next((n for n in 名們 if 在(位, n)), None)
        if not 我 and any((在(p, n) for p, _ in 修 for n in 名們)):
            continue
        修 = [] if d['原字'] == '$' else [(p, w) for p, w in 修 if not any((n[:2] != (我 or ())[:2] and 在(p, n) for n in 名們))]
        頭 = 字表['一樣的字'].get(d['原形'], d['原形'])
        字 = ' '.join([*(w for _, w in 修), 頭])
        if 號 in 裡 and 裡[號] in 併掉:
            內 = 裡[號]
            單 = 換成問的單位.單和質(f"{d['原字']} of x")[0]
            字 = ' '.join([*(w for _, w in 修), 單 or 頭, 'of', *(w for _, w in 修飾(內, False)), 詞[內]['原形']])
        if 我 and any((在數裡(我[0], n) for n in 語.取欄(基, '數'))):
            字 = ' '.join([*我[1].split()[:-1], d['原形']])
        人 = 就是.get(號)
        出.append(東西(字, 登記()['型別對大類'][型], min([位, *(p for p, _ in 修)]), d['單複'] == '多', 登記()['代號開頭'].get(型, 型), 詞[人]['原形'] if 人 else '', 我))
    return sorted(出, key=lambda x: x.位)

def _就是誰(角們, 動, 詞) -> dict:
    出 = {}
    for r in 角們:
        if r['角色'] == '樣' and 動.get(r['號']) == 'be' and (詞.get(r['誰'], {}).get('型別') == '人'):
            主們 = [x['誰'] for x in 角們 if x['號'] == r['號'] and x['角色'] == '主']
            if len(主們) > 1:
                出[r['誰']] = ''
            elif 主們 and 主們[0] in 詞:
                出[r['誰']] = 主們[0]
    return 出

def 卡們(句行: str, 基: list, 提過: dict, 誰寫: str) -> list:
    d = 語.取欄([句行], '句')[0]
    詞們, 出 = (語.取欄(基, '詞'), [])
    for 號, 字, 位 in re.findall('([^、=]+)=[^=]+=(.+?)(?:·多)?@(\\d+)', d['提到']):
        中 = [w for w in 詞們 if w['位'] and int(位) <= int(w['位']) < int(位) + max(len(字), len(w['原字']))]
        w = next((w for w in 中 if w['原形'] in 字.split(' of ')[0].split()), 中[-1] if 中 else None)
        因 = f'前面講過 {提過[號].字}' if 號 in 提過 else '新的'
        出.append(語.行('卡', 號, w['型別'] if w else '不明', 字, w['屬於'] if w else '', f"句{d['號']} {(w['號'] if w else '')}@{位}", 因 if w else 因 + '、基本行沒有，部件寫的', 誰寫))
    return 出

def 翻回(文: str, 行們: list) -> str:
    名 = {a: b for d in 語.取欄(行們, '句') for a, b in re.findall('([^、=]+)=[^=]+=(.+?)(?:·多)?@\\d+', d['提到'])}
    return re.sub('|'.join(map(re.escape, sorted(名, key=len, reverse=True))), lambda m: 名[m[0]], 文) if 名 else 文
