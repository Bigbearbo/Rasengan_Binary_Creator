# -*- coding: utf-8 -*-
from __future__ import annotations
import contextlib
import json
import os
import re
import sys
import time
import traceback
from pathlib import Path
import 約略量
import 答案整理
import 答題顯示
import 讀得多
import 擋下
import 數量正規
import 是誰的
import 題文正規
import 寫了沒讀進去
from 答案整理 import 一樣, 漏看時候
from 概念 import 舊件
from 鎖追加_入口 import 追加
清單 = Path(__file__).resolve().parent / '介面' / '新舊答案不同.jsonl'

def 開著() -> bool:
    return os.environ.get('走新入口', '1') == '1'

def 選(題: str, 舊: dict) -> dict:
    if not 開著():
        return 舊
    try:
        新 = 約略量.答(題, 新路)
    except Exception as e:
        新 = {'判': '拒', '答': None, '因': f'新路當掉：{type(e).__name__} {e}', '類': '當掉', '來源': '描述入口', '表': '', '當掉': traceback.format_exc(limit=-3)}
    r = _選(題, 舊, 新)
    return dict(r, 沒說=新['沒說']) if r.get('判') != '答' and 新.get('沒說') else r

def _選(題: str, 舊: dict, 新: dict) -> dict:
    原 = 新
    新 = 寫了沒讀進去.交卷前(數量正規.正規(題)[0], 新, 新路=True)
    if 原.get('判') == '答' != 新.get('判') and 舊.get('判') == '答' and 一樣(原['答'], 舊['答']):
        return 擋下.擋(舊, 新['因'], 新['類'], 新['來源'])
    因, 舊源, 問剩 = (str(新.get('因') or ''), str(舊.get('來源')), re.search('(?i)\\b(?:left|remain\\w*)\\b', 題文正規.切句(題)[-1]))
    if 舊.get('判') == '答' and (是誰的.他的地方說不清(因) or (舊源.startswith(('每句出事實', '樹讀者', '思考迴圈讀格')) and 是誰的.說不清是誰的(因) and ('那幾個' not in 因) and (not 是誰的.從容器拿的(因))) or (舊源.startswith(('份與整體', '卡:')) and (not 問剩) and 是誰的.題目沒說(因) and ('那幾個' not in 因))):
        return 擋下.擋(舊, 新['因'], 新['類'], '走新入口')
    if 因.startswith('兩邊答得不一樣') and 舊.get('判') == '答':
        return 擋下.擋(舊, 因, '新舊不同', '走新入口')
    if 新.get('說了算') and 舊.get('判') == '答':
        return 擋下.擋(舊, 新['因'], '分不清', '走新入口')
    if 新.get('判') != '答' and 舊.get('判') == '答' and any((一樣(x, 舊['答']) for x in 新.get('少算') or ())):
        return 擋下.擋(舊, f"只算到其中一份（原答 {舊['答']}）：{因}", '漏讀', '走新入口')
    if 舊.get('判') == '答' and '說的是' in 因 and ('，前面沒講過）' in 因):
        return 擋下.擋(舊, 新['因'], '關係讀錯', '走新入口')
    if 舊.get('判') == '答' and '還沒有寫法：只圍一部分' in 因:
        return 擋下.擋(舊, 新['因'], '漏讀', '走新入口')
    if 新.get('判') != '答':
        if 新.get('閒話') and 舊.get('判') != '答' and (舊.get('算出') is None):
            閒 = 寫了沒讀進去.沒懂的那句動到所問(題, 寫了沒讀進去.交卷前(數量正規.正規(題)[0], 新['閒話'], 新路=True))
            if 閒.get('判') == '答':
                return 閒
        退 = 寫了沒讀進去.沒懂的那句動到所問(題, dict(舊, 新路={k: 新[k] for k in ('因', '當掉') if 新.get(k)}))
        return 請舊件(題, 退) if 退.get('判') == '答' and (not _舊路裡) and 舊件.開著() else 退
    if 新.get('換簡單') and (舊.get('判') == '答' and (not 一樣(新['答'], 舊['答'])) or (舊.get('判') != '答' and 舊.get('算出') is not None and 一樣(新['答'], 舊['算出']))):
        return dict(舊, 新路={'因': f"換成標準說法以後新版答 {新['答']}"})
    if 舊.get('判') == '答' and (not 一樣(新['答'], 舊['答'])) and any((一樣(x, 舊['答']) for x in 新['少算'])):
        return 新
    if 舊.get('判') == '答' and (not 一樣(新['答'], 舊['答'])) and (不能聽 := (讀得多.聽新的嗎(題, 新, 再算) or ('' if 漏看時候(新, 舊) or 讀得多.舊的少讀了(題, 新, str(舊['答']), 再算, 舊算) else '兩邊都讀了、答案不同，沒有證據說舊路少讀'))):
        追加(str(清單), json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M'), '題': 題, '新': 新['答'], '舊': str(舊['答']), '舊來源': 舊.get('來源'), '為什麼不聽': 不能聽, '新表': 新['表']}, ensure_ascii=False))
        return 擋下.擋(舊, f"新舊兩條路答案不同（新 {新['答']}、舊 {舊['答']}）", '新舊不同', '走新入口')
    return 新
_舊路裡: list = []

@contextlib.contextmanager
def 舊路裡():
    _舊路裡.append(1)
    try:
        yield
    finally:
        _舊路裡.pop()

def 新版算(好, 題: str='') -> dict:
    import 描述入口 as 入
    import 指揮
    帳, 事們 = (入.指揮帳(好.行們), 入.事實們(好.行們))
    簿 = 入._成簿(事們, 帳.提過, 好.問, 入._源們(好.行們))
    簿.物註.update(dict.fromkeys(好.可分, '可分'))
    簿.量註.update(dict.fromkeys(好.可負, '可負'))
    _, 表, r = 指揮.收事實交模擬(題, 簿)
    return {**r, '表': 表}

def 請舊件(題: str, 舊: dict) -> dict:
    件 = 舊件.接(題, str(舊.get('表') or ''), str(舊.get('來源') or ''), 新版算)
    if 件['判'] != '答':
        return dict(舊, 舊件={'判': 件['判'], '因': 件['因']})
    if not 一樣(件['答'], 舊['答']):
        return 擋下.擋(件, f"舊表翻成新行，算出來不一樣（新 {件['答']}、舊 {舊['答']}）", '新舊不同', '舊件')
    件 = 寫了沒讀進去.交卷前(數量正規.正規(題)[0], 件, 新路=True)
    if 件.get('判') != '答':
        return dict(舊, 舊件={'判': '擋', '因': str(件.get('因') or '')})
    return {**件, **{k: 舊[k] for k in ('新路', '約略', '約略答') if k in 舊}, '舊件': {'判': '答', '因': ''}}

def 舊算(題: str):
    import 指揮
    原 = os.environ.get('走新入口')
    os.environ['走新入口'] = '0'
    try:
        r = 指揮.解一題(題)
    except Exception:
        return None
    finally:
        os.environ.pop('走新入口') if 原 is None else os.environ.__setitem__('走新入口', 原)
    return str(r['答']) if r.get('判') == '答' else None

def 再算(題: str):
    try:
        r = 約略量.答(題, 新路)
    except Exception:
        return None
    return str(r['答']) if r.get('判') == '答' else None

def 新路(題: str) -> dict:
    import 描述入口
    import 螺旋語 as 語
    r = 描述入口.解(題)
    if (換 := _換簡單(題, r)) and (再 := 描述入口.解(換))['判'] == '答':
        r = {**再, '換簡單': 換}
    行們 = [*r['行們'], *r['問行們']]
    if r['判'] != '答' or 語.取欄(行們, '不懂'):
        沒懂 = 語.取欄(行們, '不懂')
        閒話 = {'判': '答', '答': str(r['答']), '因': '', '類': '答', '來源': '描述入口', '表': '\n'.join([*行們, str(r['表'])]), '少算': r.get('少算') or set()} if r['判'] == '答' and _開場的閒話(行們) else None
        return {'閒話': 閒話, '判': '拒', '答': None, '因': r['因'] or f"有句子沒讀懂：{str(沒懂[0].get('原句') or 沒懂[0])[:120]}", '類': '漏讀', '來源': '描述入口', '表': '', '當掉': r.get('出錯'), '說了算': 說了算(r), '沒說': 題目沒說(r), '少算': set() if r.get('出錯') else r.get('少算') or set()}
    果 = {'判': '答', '答': str(r['答']), '因': '', '類': '答', '來源': '描述入口', '表': '\n'.join([*行們, str(r['表'])]), '少算': r.get('少算') or set()}
    if r.get('換簡單'):
        果['換簡單'] = r['換簡單']
    if r.get('看了時候'):
        果.update(看了時候=r['看了時候'], 不看時候=r['不看時候'], 補了0=any((d['代號'].endswith('@t0') for d in 語.取欄(r['選'], '填'))))
    果['答者'] = 答案整理.哪條路答的(果)
    return 答題顯示.加顯示(題, 果)

def _開場的閒話(行們: list) -> bool:
    import 描述入口
    import 螺旋語 as 語
    有數 = next((i for i, x in enumerate(行們) if x.startswith('(') and (not x.startswith(('(源', '(做 ')))), -1)
    return all((語.種類(x) != '不懂' or (i < 有數 and 語.拆(x)[1]['詞'] == 描述入口.無關) for i, x in enumerate(行們)))

def _換簡單(題: str, r: dict) -> str:
    import 描述入口
    import 指揮
    import 螺旋語 as 語
    沒懂 = 語.取欄([*r['行們'], *r['問行們']], '不懂') or r.get('出錯') or str(r['因']).startswith('問句換不成描述')
    if r['判'] == '答' or not 沒懂 or 說了算(r) or r.get('題目沒說') or r.get('少算') or 描述入口.接基本行.中文題(題):
        return ''
    正, _, 拒因, _ = 指揮.把題說完整(題, 給新版=True)
    return '' if 拒因 or 正.split() == 題.split() else 正

def 說了算(r: dict) -> str:
    return '' if r.get('出錯') else r.get('說了算') or ''

def 題目沒說(r: dict) -> str:
    因 = str(r.get('說了算') or '')
    return '' if r.get('出錯') or 因 == '兩邊答得不一樣' else str(r.get('因') or 因) if r.get('題目沒說') else 因
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    幾 = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    行們 = 清單.read_text(encoding='utf-8').splitlines() if 清單.is_file() else []
    print(f'共 {len(行們)} 筆，最後 {min(幾, len(行們))} 筆：')
    for 行 in 行們[-幾:]:
        x = json.loads(行)
        print(f"新 {x['新']}｜舊 {x['舊']}（{x['舊來源']}）｜{x['題']}")
