# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 數是
_依 = '片語：'
_檔 = Path(__file__).resolve().parents[1] / '英文階梯' / '概念表_分' / '片語.jsonl'

@lru_cache(1)
def 表() -> tuple:
    return tuple((json.loads(x) for x in _檔.read_text(encoding='utf-8').splitlines() if x.strip()))

@lru_cache(1)
def _動詞們() -> frozenset:
    return frozenset((d['動'] for d in 表()))

def _全部的幾成(行們: list) -> list:
    成 = {d['跟'] for d in 語.取欄(行們, '數') if d['怎麼跟'] == '其中' and '/' in d['值']}
    return [x for x in 行們 if not (成 and 語.種類(x) == '數' and ((d := 語.拆(x)[1])['跟'] in 成) and (d['怎麼跟'] == '幾個') and 數是(d, '全部'))]

def 認(行們: list, 句: str) -> list:
    行們 = _全部的幾成(行們)
    動們 = [d for d in 語.取欄(行們, '動') if d['原形'] in _動詞們() and d['位']]
    for 動 in 動們:
        if (對 := _對上(動, 行們)):
            行們 = _改寫(動, *對, 行們, 句)
    return 行們

def 說的是(行們: list, 號: str) -> str:
    return next((d['依據'][len(_依):] for d in 語.取欄(行們, '類') if d['號'] == 號 and d['依據'].startswith(_依)), '')

def 有(句: str) -> bool:
    import 接基本行
    字們 = {w.lower().strip('.,') for w in 句.split()}
    return any((d['受'] and 字們 & _寫法(d['受']) for d in 表())) and any((d['依據'].startswith(_依) for d in 語.取欄(接基本行.基本行(句), '類')))

@lru_cache(None)
def _寫法(名: str) -> frozenset:
    import 詞形通用
    return frozenset((名, 詞形通用.生(名, 'n', '多')))

def _對上(動: dict, 行們: list):
    角 = [r for r in 語.取欄(行們, '角') if r['號'] == 動['號']]
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    if any((r['寫的'] == '被動' for r in 角)) or not any((r['角色'] == '主' and r['誰'] != '空' for r in 角)):
        return None
    受們 = [r['誰'] for r in 角 if r['誰'] in 詞 and r['角色'] in ('受', '到') and (r['依據'] in ('受詞', '兩個受詞'))]
    if 受們 and (詞[受們[0]]['單複'] == '多' or any((d['跟'] == 受們[0] and (not 數是(d, '一個')) for d in 語.取欄(行們, '數')))):
        return None
    for 條 in 表():
        if 條['動'] != 動['原形'] or bool(條['受']) != bool(受們) or (條['受'] and (len(受們) != 1 or 詞[受們[0]]['原形'] != 條['受'])):
            continue
        去 = next((r for r in 角 if r['依據'] in 條['介'] and r['誰'] in 詞 and (詞[r['誰']]['型別'] in 條['後'])), None)
        if 去:
            return (條, 受們[0] if 受們 else '', 去['誰'], 去)
    return None

def _改寫(動: dict, 條: dict, 受: str, 哪裡: str, 去: dict, 行們: list, 句: str) -> list:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    跟著 = {受, *(r['誰'] for r in 語.取欄(行們, '角') if 受 and r['號'] == 受 and (r['角色'] == '屬'))} - {''}
    出 = []
    for x in 行們:
        種, d = 語.拆(x)
        if 種 == '類' and d['號'] == 動['號']:
            出.append(語.行('類', 動['號'], 條['類'], _依 + 條['概念'], '動作歸類'))
        elif 種 == '疑' and (d['號'] == 動['號'] or (受 and (not d['號']) and (d['為什麼'] == '兩個零件說法不同'))):
            continue
        elif 條['概念'] == '往某地' and (種 == '角' and (d['號'] == 動['號'] and d['誰'] == 哪裡 or d['號'] == 哪裡) or (種 in ('詞', '提到') and d['號'] == 哪裡)):
            continue
        elif 種 == '角' and d['號'] == 動['號'] and (d['誰'] == 哪裡) and (d['依據'] == 去['依據']):
            出.append(語.行('角', 動['號'], '到', 哪裡, 去['依據'], '片語'))
        elif 受 and (種 == '角' and (d['號'] == 受 or d['誰'] == 受) or (種 in ('數', '修') and {d.get('跟'), d.get('號')} & {受}) or (種 in ('詞', '代', '提到') and d['號'] in 跟著)):
            continue
        else:
            出.append(x)
    if 條['概念'] == '往某地':
        起 = int(動['位']) + len(動['原字']) + 1
        出.append(語.行('用處', 哪裡, '詞組裡的字', 句[起:int(詞[哪裡]['位']) + len(詞[哪裡]['原字'])], 起, '片語'))
    if 受:
        起 = int(動['位']) + len(動['原字']) + 1
        出.append(語.行('用處', 受, '詞組裡的字', 句[起:int(詞[受]['位']) + len(詞[受]['原字'])], 起, '片語'))
    return 出
