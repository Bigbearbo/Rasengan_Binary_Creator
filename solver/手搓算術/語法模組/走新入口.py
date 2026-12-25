# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
import 約略量
import 答案整理
import 答題顯示
import 數量正規
import 是誰的
import 題文正規
import 寫了沒讀進去
from 鎖追加_入口 import 追加
清單 = Path(__file__).resolve().parent / '介面' / '新舊答案不同.jsonl'

def 開著() -> bool:
    return os.environ.get('走新入口', '1') == '1'

def 選(題: str, 舊: dict) -> dict:
    if not 開著():
        return 舊
    新 = 約略量.答(題, 新路)
    原 = 新
    新 = 寫了沒讀進去.交卷前(數量正規.正規(題)[0], 新)
    if 原.get('判') == '答' != 新.get('判') and 舊.get('判') == '答' and 一樣(原['答'], 舊['答']):
        return dict(舊, 判='拒', 答=None, 因=新['因'], 類=新['類'], 來源=新['來源'], 單位=None, 答顯示=None, 答句=None)
    因, 舊源, 問剩 = (str(新.get('因') or ''), str(舊.get('來源')), re.search('(?i)\\b(?:left|remain\\w*)\\b', 題文正規.切句(題)[-1]))
    if 舊.get('判') == '答' and (是誰的.他的地方說不清(因) or (舊源.startswith(('每句出事實', '樹讀者', '思考迴圈讀格')) and 是誰的.說不清是誰的(因) and ('那幾個' not in 因) and (not 是誰的.從容器拿的(因))) or (舊源.startswith(('份與整體', '卡:')) and (not 問剩) and 是誰的.題目沒說(因) and ('那幾個' not in 因))):
        return dict(舊, 判='拒', 答=None, 因=新['因'], 類=新['類'], 來源='走新入口', 單位=None, 答顯示=None, 答句=None)
    if 新.get('說了算') and 舊.get('判') == '答':
        return dict(舊, 判='拒', 答=None, 因=新['因'], 類='分不清', 來源='走新入口', 單位=None, 答顯示=None, 答句=None)
    if 新.get('判') != '答':
        return 寫了沒讀進去.沒懂的那句動到所問(題, dict(舊, 新路={k: 新[k] for k in ('因', '當掉') if 新.get(k)}))
    if 舊.get('判') == '答' and (not 一樣(新['答'], 舊['答'])):
        追加(str(清單), json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M'), '題': 題, '新': 新['答'], '舊': str(舊['答']), '舊來源': 舊.get('來源'), '新表': 新['表']}, ensure_ascii=False))
        return dict(舊, 判='拒', 答=None, 因=f"新舊兩條路答案不同（新 {新['答']}、舊 {舊['答']}）", 類='新舊不同', 來源='走新入口', 單位=None, 答顯示=None, 答句=None)
    return 新

def 新路(題: str) -> dict:
    import 描述入口
    import 螺旋語 as 語
    r = 描述入口.解(題)
    行們 = [*r['行們'], *r['問行們']]
    if r['判'] != '答' or 語.取欄(行們, '不懂'):
        沒懂 = 語.取欄(行們, '不懂')
        return {'判': '拒', '答': None, '因': r['因'] or f"有句子沒讀懂：{str(沒懂[0].get('原句') or 沒懂[0])[:120]}", '類': '漏讀', '來源': '描述入口', '表': '', '當掉': r.get('出錯'), '說了算': 說了算(r)}
    果 = {'判': '答', '答': str(r['答']), '因': '', '類': '答', '來源': '描述入口', '表': '\n'.join([*行們, str(r['表'])])}
    果['答者'] = 答案整理.哪條路答的(果)
    return 答題顯示.加顯示(題, 果)

def 說了算(r: dict) -> str:
    return '' if r.get('出錯') else r.get('說了算') or ''

def 一樣(甲, 乙) -> bool:
    try:
        return Fraction(str(甲)) == Fraction(str(乙))
    except (ValueError, ZeroDivisionError):
        return str(甲).strip().lower() == str(乙).strip().lower()
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    幾 = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    行們 = 清單.read_text(encoding='utf-8').splitlines() if 清單.is_file() else []
    print(f'共 {len(行們)} 筆，最後 {min(幾, len(行們))} 筆：')
    for 行 in 行們[-幾:]:
        x = json.loads(行)
        print(f"新 {x['新']}｜舊 {x['舊']}（{x['舊來源']}）｜{x['題']}")
