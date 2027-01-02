# -*- coding: utf-8 -*-
from __future__ import annotations
import contextlib
import functools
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
import 模式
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

def 選(題: str, 叫舊路) -> dict:

    def 舊的() -> dict:
        with 舊路裡():
            try:
                return 叫舊路()
            except Exception as e:
                return {'判': '拒', '答': None, '因': f'舊路當掉：{type(e).__name__} {e}', '類': '當掉', '來源': '舊路', '表': '', '當掉': traceback.format_exc(limit=-3)}
    if not 開著():
        return 舊的()
    try:
        新 = 約略量.答(題, 新路)
    except Exception as e:
        新 = {'判': '拒', '答': None, '因': f'新路當掉：{type(e).__name__} {e}', '類': '當掉', '來源': '描述入口', '表': '', '當掉': traceback.format_exc(limit=-3)}
    if 新.get('判') == '答' and (not 新.get('換簡單')):
        好 = 寫了沒讀進去.交卷前(數量正規.正規(題)[0], 新, 新路=True)
        if 好.get('判') == '答':
            if os.environ.get('核對舊路') == '1':
                _核對(題, 好, 舊的())
            return 好
    r = _選(題, 舊的(), 新) if 模式.用舊版() else _只用新的(題, 新)
    過 = 新.get('過程') or {}
    if r.get('判') == '答' and str(r.get('來源')) != '描述入口':
        過 = {'哪一次': f"舊路：{r.get('來源')}", '因': [], '行們': str(r.get('表') or '').splitlines(), '問行們': [], '選': [], '路由': [], '零件': '', '前幾次': [*過.get('前幾次', []), dict(過, 前幾次=[])] if 過 else []}
    r = dict(r, 過程=過)
    return dict(r, 沒說=新['沒說'], **{'兩種': 新['兩種']} if 新.get('兩種') else {}) if r.get('判') != '答' and 新.get('沒說') else r

def _只用新的(題: str, 新: dict) -> dict:
    檢 = lambda r: 寫了沒讀進去.交卷前(數量正規.正規(題)[0], r, 新路=True)
    後 = 檢(新)
    if 後.get('判') != '答' and 後.get('閒話') and ((閒 := 寫了沒讀進去.沒懂的那句動到所問(題, 檢(後['閒話']))).get('判') == '答'):
        return 閒
    return 後 if 後.get('判') == '答' else dict(後, 新路={k: 後[k] for k in ('因', '當掉') if 後.get(k)})

def _核對(題: str, 新: dict, 舊: dict) -> None:
    if 舊.get('判') == '答' and (not 一樣(新['答'], 舊['答'])):
        追加(str(清單), json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M'), '題': 題, '新': 新['答'], '舊': str(舊['答']), '舊來源': 舊.get('來源'), '新表': str(新.get('表') or '')}, ensure_ascii=False))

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

def _逐句讀(題: str) -> dict:
    import 描述入口
    r = 描述入口.解(題)
    if r['判'] != '答' and (not 說了算(r)):
        import 換了還分得出
        from 概念 import 名字說短
        if (短 := 名字說短.照題(題)) != 題 and (not 換了還分得出.丟了(名字說短.照題, 題, 短)) and (not 換了還分得出.變成真的(題, 短)) and ((再 := 描述入口.解(短))['判'] == '答'):
            return {**再, '換簡單': 短}
    if (換 := _換簡單(題, r)):
        import 標準說法
        import 換了還分得出
        試 = {}
        for 換法, 怎麼換 in ((換, lambda q: _換簡單(q, r)), (_只換問句(題, 換), lambda q: _只換問句(q, _換簡單(q, r))), (標準說法.照題(題), 標準說法.照題)):
            試.setdefault(換法, 怎麼換)
        for 換法, 怎麼換 in 試.items():
            if 換法 and (not 換了還分得出.變成真的(題, 換法)) and (not 換了還分得出.漏了數(怎麼換, 題, 換法)) and ((再 := 描述入口.解(換法))['判'] == '答'):
                return {**再, '換簡單': 換法}
    return r

def _只留問的人(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or 題.count('?') != 1:
        return 題
    from 概念 import 跟帳無關
    *描述, 問 = 題文正規.切句(題)
    丟 = 跟帳無關.別的東西(描述, 問) if len(描述) > 1 else {}
    描述 = [s for i, s in enumerate(描述) if i not in 丟]
    人丟 = 跟帳無關.別人的(描述, 問) if len(描述) > 1 else {}
    描述 = [s for i, s in enumerate(描述) if i not in 人丟]
    return ' '.join([*描述, 問]) if 丟 or 人丟 else 題

def 新路(題: str) -> dict:
    帶 = {}
    return {**_新路(題, 帶), **帶}

def _記過程(帶: dict, r: dict, 哪一次: str) -> None:
    if 帶.get('過程'):
        帶['過程']['前幾次'], 前 = ([], [*帶['過程'].get('前幾次', []), 帶['過程']])
    else:
        前 = []
    帶['過程'] = {'哪一次': 哪一次, **{k: r.get(k) or [] for k in ('因', '行們', '問行們', '選', '路由')}, '零件': str((r.get('旁答') or {}).get('因') or ''), '前幾次': 前}

def _新路(題: str, 帶: dict) -> dict:
    import 描述入口
    import 換成問的單位
    import 螺旋語 as 語
    from 概念 import 分不完, 沒說幾個
    題 = 沒說幾個.補一樣多(題)
    r = _逐句讀(題)
    帶.update({k: r.get(k) or [] for k in ('問過', '來往')})
    _記過程(帶, r, '換過說法再讀' if r.get('換簡單') else '照原題讀')
    if (少 := _只留問的人(題)) != 題:
        if not (r['判'] == '答' or r.get('題目沒說')):
            r = _逐句讀(少)
            _記過程(帶, r, '只留跟問的人有關的句子')
        題 = 少
    r = 描述入口.交卷看餘數(題, r)
    if (缺 := 沒說幾個.少了什麼(換成問的單位.寫全(題))):
        return {'閒話': None, '判': '拒', '答': None, '因': 缺, '類': '漏讀', '來源': '描述入口', '表': '', '當掉': None, '說了算': 缺, '沒說': 缺, '少算': set()}
    if r['判'] != '答' and (not 說了算(r)) and (not r.get('少算')) and (not r.get('題目沒說') or str(r['因']).startswith('沒說要裝幾個')):
        from 概念 import 一起做完, 試每一種, 認角色
        import 每一次
        題 = 認角色.問成問句(換成問的單位.換成一種(換成問的單位.寫全(題)))
        if (少 := (認角色.少了什麼(題) or __import__('概念.缺條件拒答', fromlist=['沒說從幾到幾']).沒說從幾到幾(*(lambda 們: (們[:-1], 們[-1]))(題文正規.切句(題))) or 一起做完.少了什麼(題) or 試每一種.少了什麼(題) or 每一次.少了什麼(題))):
            return {'閒話': None, '判': '拒', '答': None, '因': 少, '類': '漏讀', '來源': '描述入口', '表': '', '當掉': None, '說了算': 少, '沒說': 少, '少算': set()}
        import 比例的說法
        角, 怎麼認 = (None, 動) if (動 := 比例的說法.動過的比(題)) else _問完再挑(題, 描述入口.解)
        if 角 is None and 怎麼認:
            return {'閒話': None, '判': '拒', '答': None, '因': 怎麼認, '類': '新舊不同', '來源': '描述入口', '表': '', '當掉': None, '說了算': '', '沒說': '', '少算': set()}
        if (後 := _後備讀得完(題, 角)):
            r, 角 = (後, None)
            _記過程(帶, r, '後備的說法')
        餘 = 0
        if 角 is not None and (沒看 := _沒看那句(題, 角)):
            return {'閒話': None, '判': '拒', '答': None, '因': f'這一句沒讀懂，也沒算進去：{沒看}', '類': '漏讀', '來源': '描述入口', '表': '', '當掉': None, '說了算': '', '沒說': '', '少算': set()}
        if 角 is not None and 分不完.是餘行(怎麼認):
            角, 餘, 因 = 分不完.怎麼答(題, 怎麼認)
            if 角 is None:
                return {'閒話': None, '判': '拒', '答': None, '因': 因, '類': '漏讀', '來源': '描述入口', '表': '', '當掉': None, '說了算': 因, '沒說': 因, '少算': set()}
        if 角 is not None:
            _記過程(帶, {'行們': str(怎麼認).splitlines()}, '認角色：只看每個數當什麼')
            return 答題顯示.加顯示(題, {'判': '答', '答': str(角), '因': '', '類': '答', '來源': '描述入口', '表': 怎麼認, '少算': set(), '答者': '認角色', '餘': 餘})
    改 = _有數沒用到(題, r) if r['判'] == '答' and (not r.get('每個數都用到了')) else ()
    if 改 and (not 語.取欄([*r['行們'], *r['問行們']], '不懂')) and (not _漏的就是問的那種(題, r)):
        r = {**r, '行們': [*r['行們'], 語.行('選', '沒用到的數', '、'.join(map(str, _沒用到哪些(題, r))) or '說不出是哪個', f'認角色猜 {改[0]}，每句都讀懂了，照讀者的', '指揮')]}
        改 = ()
    if 改:
        _記過程(帶, {'行們': str(改[1]).splitlines()}, '有數沒用到，改聽認角色')
        return 答題顯示.加顯示(題, {'判': '答', '答': 改[0], '因': '', '類': '答', '來源': '描述入口', '表': 改[1], '少算': set(), '答者': '認角色'})
    行們 = [*r['行們'], *r['問行們']]
    if r['判'] != '答' or 語.取欄(行們, '不懂'):
        沒懂 = 語.取欄(行們, '不懂')
        閒話 = {'判': '答', '答': str(r['答']), '因': '', '類': '答', '來源': '描述入口', '表': '\n'.join([*行們, str(r['表'])]), '少算': r.get('少算') or set()} if r['判'] == '答' and _開場的閒話(行們) else None
        return {'閒話': 閒話, '判': '拒', '答': None, '因': r['因'] or (f"有句子沒讀懂：{str(沒懂[0].get('原句') or 沒懂[0])[:120]}" if 沒懂 else '每句都讀了，問的那件事在表上算不出來'), '類': '漏讀', '來源': '描述入口', '表': '', '當掉': r.get('出錯'), '說了算': 說了算(r), '兩種': r.get('兩種'), '沒說': 題目沒說(r), '少算': set() if r.get('出錯') else r.get('少算') or set()}
    果 = {'判': '答', '答': str(r['答']), '因': '', '類': '答', '來源': '描述入口', '表': '\n'.join([*行們, str(r['表'])]), '少算': r.get('少算') or set()}
    if r.get('餘'):
        果['餘'] = r['餘']
    if r.get('換簡單'):
        果['換簡單'] = r['換簡單']
    if r.get('換過'):
        果['換過'] = r['換過']
    if r.get('量單位'):
        果['量單位'] = r['量單位']
    if any((d['代號'] == '只看一個' for d in 語.取欄(r.get('選') or [], '選'))):
        果['先讀一個'] = True
    if r.get('看了時候'):
        果.update(看了時候=r['看了時候'], 不看時候=r['不看時候'], 補了0=any((d['代號'].endswith('@t0') for d in 語.取欄(r['選'], '填'))))
    果['答者'] = 答案整理.哪條路答的(果)
    return 答題顯示.加顯示(題, 果)

def _沒用到哪些(題: str, r: dict) -> list:
    import 描述入口
    return 讀得多.漏了(題, str(r['答']), lambda q: str(x['答']) if (x := 描述入口.解(q))['判'] == '答' else None)

def _漏的就是問的那種(題: str, r: dict) -> bool:
    import 描述入口
    import 看表
    import 螺旋語 as 語
    from 事實種類 import 拿
    事, 問 = (看表.事實們(r['行們']), 看表.事實們(r['問行們']))
    填 = {d['代號']: d['填了'] for d in 語.取欄([*r['行們'], *r['問行們']], '填')}
    東西 = lambda f: {o for _, o in 拿(f[0]).帳格(f[3:])}
    問的 = {o for f in 問 if 'x' in f for o in 東西(f)}
    漏 = 讀得多.漏了(題, str(r['答']), lambda q: str(x['答']) if (x := 描述入口.解(q))['判'] == '答' else None, str(r.get('表') or '')) if 問的 else []
    要全部 = any(({'合計', '剩下'} & {*str(d).split('｜')} for d in r['問行們'] if d.startswith('問法｜')))
    在別處 = {d['代號'] for d in 語.取欄(r['行們'], '歸') if d['哪種'] == '在哪'}
    問誰 = {h for f in 問 if 'x' in f for h, _ in 拿(f[0]).帳格(f[3:])}
    事 = [f for f in 事 if not (f[1] in 在別處 and 問誰 and (not 問誰 & {填.get(h, h) for h, _ in 拿(f[0]).帳格(f[3:])}))]
    return any((str(n) in map(str, f) and (要全部 or 東西(f) & 問的) for n in 漏 for f in 事))

def _讀者自己算完的(r: dict) -> bool:
    末 = (str(r['表']).strip().splitlines() or [''])[-1]
    return not 末 or (末.startswith('問 ') and 末[2:].strip().replace('/', '').replace('.', '').isdigit())

def _後備讀得完(題: str, 角) -> dict:
    import 描述入口
    if not 描述入口._先不換.get():
        return {}
    牌 = 描述入口._先不換.set(frozenset())
    try:
        後 = 描述入口.解(題)
        算 = lambda q: str(x['答']) if (x := 描述入口.解(q))['判'] == '答' else None
        return dict(後, 每個數都用到了=True) if 後['判'] == '答' and (角 is None or not _同數(後['答'], 角)) and (not 讀得多.漏了(題, str(後['答']), 算)) else {}
    finally:
        描述入口._先不換.reset(牌)

def _要算進去(數, 名: str | None, 其他: str) -> bool:
    import 讀者寫行
    import 詞形
    if not 數.值:
        return False
    別的 = [d for 句 in 題文正規.切句(其他) for d in 讀者寫行.數們(句)]
    if any((d.值 == 數.值 for d in 別的)) or (名 is None and str(數.值) == '1'):
        return False
    if not str(數.值).isdigit() or not 名:
        return True
    return 詞形.幹(名.split()[-1].lower()) in {詞形.幹(w.lower()) for w in re.findall('[A-Za-z]+', 其他)}

def _動作不明(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 讀者寫行
    import 文法部件
    from 概念 import 動作
    if 接基本行.中文題(句) or not 讀者寫行.數們(句):
        return False
    return any((動作.看(d['原形']).哪種 == '不明' and (not 文法部件.型別(d['原形'])) for d in 語.取欄(接基本行.基本行(句), '動')))

def _後面那個字(句: str, 數, 其他: str):
    import 詞形
    字們 = re.findall('[a-z]+', 句[數.位 + len(數.字):].lower())[:1]
    return next((w for w in 字們 if 詞形.幹(w) in {詞形.幹(x.lower()) for x in re.findall('[A-Za-z]+', 其他)}), None)

def _沒看那句(題: str, 角) -> str:
    import 描述入口
    import 換了還分得出
    import 讀者寫行
    身 = 題文正規.切句(題)
    if (不明 := next((s for s in 身[:-1] if _動作不明(s)), '')):
        return 不明
    from 概念 import 認角色
    名們 = {str(x.值): x.名 for x in 認角色.讀數(題)[1]}
    from 概念 import 每一個裡面壞幾個
    其中 = 每一個裡面壞幾個.說其中(身[:-1], 身[-1])
    for 句 in 身[:-1]:
        其他 = ' '.join((x for x in 身 if x is not 句))
        if any((_要算進去(d, 名們.get(str(d.值)) or _後面那個字(句, d, 其他), 其他) for d in 讀者寫行.數們(句))) and (句 in 其中 or not 換了還分得出.只說有(句)):
            別 = _問完再挑(其他, 描述入口.解)[0]
            if 別 is not None and _同數(別, 角):
                return 句
    return ''

def _前一句就說了(題: str, 答) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or 接基本行.中文題(題):
        return False
    前, 問 = (list(接基本行.基本行(s)) for s in 句們[-2:])
    字 = lambda 行: {(d.get('原形') or d['原字']).lower() for 種 in ('詞', '動', '字', '代') for d in 語.取欄(行, 種)} | {d['修'].lower() for d in 語.取欄(行, '修')}
    說的 = [d['值'] for d in 語.取欄(前, '數')]
    if 語.取欄(前, '動') and any((d['情形'] == '發生' for d in 語.取欄(前, '動'))) and ('left' not in 字(問)):
        return False
    return 說的 == [str(答)] and any((d['值'] == 'x' for d in 語.取欄(問, '數'))) and (字(問) - {'many', 'much', 'how', 'there'} <= 字(前))

def _有數沒用到(題: str, r: dict) -> tuple:
    import 換成問的單位
    import 幾個配幾個
    from 概念 import 一進一出, 認角色
    import 子句分開
    import 分開說
    if 分開說.做了的那幾個(題) != 題:
        return ()
    from 概念 import 做了的才花
    if 做了的才花.換(題) != 題:
        return ()
    from 概念 import 整盒沒了
    if 整盒沒了.只看那幾盒(題):
        return ()
    if _前一句就說了(題, r['答']) or any((d.startswith('選｜問的就是那句｜') for d in r.get('選') or ())):
        return ()
    from 概念 import 每一個都這樣
    from 讀者寫行 import 數們
    題 = 每一個都這樣.其中一個人(題)
    if 每一個都這樣.問其中一個(題) != 題 and sum((x.值 not in (None, '1', 'x') for s in 題文正規.切句(題) for x in 數們(s))) == 2:
        return ()
    if __import__('看表').只問一處([*(r.get('行們') or ()), *(r.get('問行們') or ())]):
        return ()
    if _讀者自己算完的(r):
        return ()
    from 概念 import 每一個都這樣
    換 = 認角色.問成問句(每一個都這樣.問其中一個(換成問的單位.換成一種(換成問的單位.寫全(一進一出.還沒到手就少的(一進一出.還在同一間(幾個配幾個.只分那筆(子句分開.沒送到(題))))))))
    角, 怎麼認 = _問完再挑(換, _逐句讀, r)
    return () if 角 is None or _同數(角, r['答']) else (角, 怎麼認)

@functools.lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _問完再挑(題: str, 解, 逐句: dict | None=None) -> tuple:
    import importlib
    from 概念 import 分不完

    def 問(名):
        支 = importlib.import_module('概念.' + 名)
        return lambda q: 支.答(q)
    import 一題內記住

    def 逐句答(q):
        x = 一題內記住.取('逐句答', (getattr(解, '__module__', ''), getattr(解, '__qualname__', ''), q), lambda: 解(q))
        return (str(x['答']), str(x.get('表') or '')) if x['判'] == '答' else (None, '')
    選手 = {名: 問(名) for 名 in 字表()['看角色的' if 逐句 is None else '每個數都交代的']}
    if 逐句 is None:
        import 先算再問
        from 概念 import 佔幾成問
        選手 |= {'佔幾成問': lambda q: 佔幾成問.答(q, lambda x: 逐句答(x)[0]), '先算再問': lambda q: 先算再問.答幾成(q, 解)}
    候 = {名: 得 for 名, 算 in 選手.items() if (得 := 算(題))[0] is not None}
    if not 候 and 逐句 is None:
        from 概念 import 語序放正
        if (補 := 語序放正.先補好(題)) != 題:
            候 = {名: 得 for 名, 算 in 選手.items() if (得 := 算(補))[0] is not None}
    整 = {名: 得 for 名, 得 in 候.items() if not 分不完.是餘行(得[1])}
    候 = 整 if 整 or 逐句 is not None else 候
    if not 候:
        return (None, '')
    堆 = []
    for 名 in sorted(候):
        堆們 = [d for d in 堆 if _同數(候[d[0]][0], 候[名][0]) and (not 分不完.是餘行(候[名][1]) or 候[d[0]][1] == 候[名][1])]
        堆們[0].append(名) if 堆們 else 堆.append([名])
    if len(堆) > 1:
        return (None, '兩邊答得不一樣：' + '、'.join((f"{'／'.join(d)} {(候[d[0]][1] if 分不完.是餘行(候[d[0]][1]) else 候[d[0]][0])}" for d in 堆)))
    們 = 堆[0]
    if 逐句 is None or _同數(候[們[0]][0], 逐句['答']):
        return 候[們[0]]
    if not 讀得多.漏了(題, str(逐句['答']), lambda q: 逐句答(q)[0], '\n'.join([*map(str, 逐句.get('行們') or ()), *map(str, 逐句.get('問行們') or ()), str(逐句.get('表') or '')])):
        return (None, '')
    讀漏 = 讀得多.漏了(題, str(逐句['答']), lambda q: 逐句答(q)[0])
    return next((候[名] for 名 in 們 if 讀得多.漏得少(讀得多.漏了(題, 候[名][0], lambda q, 名=名: 選手[名](q)[0]), 讀漏)), (None, ''))

def _同數(甲, 乙) -> bool:
    from fractions import Fraction as F
    try:
        return F(str(甲)) == F(str(乙))
    except ValueError:
        return str(甲) == str(乙)

def _開場的閒話(行們: list) -> bool:
    import 描述入口
    import 螺旋語 as 語
    有數 = next((i for i, x in enumerate(行們) if x.startswith('(') and (not x.startswith(('(源', '(做 ')))), -1)
    return all((語.種類(x) != '不懂' or (i < 有數 and 語.拆(x)[1]['詞'] == 描述入口.無關) for i, x in enumerate(行們)))

def _換簡單(題: str, r: dict) -> str:
    import 描述入口
    import 指揮
    import 螺旋語 as 語
    沒懂 = 語.取欄([*r['行們'], *r['問行們']], '不懂') or r.get('出錯') or str(r['因']).startswith(('問句換不成描述', '表對上了但算不出', '表上沒有', '沒說要裝幾個', '問平均')) or ('表上沒有這件事' in str(r['因']))
    if r['判'] == '答' or not 沒懂 or 說了算(r) or (r.get('題目沒說') and (not str(r['因']).startswith('沒說要裝幾個'))) or r.get('少算') or 描述入口.接基本行.中文題(題):
        return ''
    正, _, 拒因, _ = 指揮.把題說完整(題, 給新版=True)
    return '' if 拒因 or 正.split() == 題.split() else 正

def _只換問句(題: str, 換: str) -> str:
    import 題文正規
    原, 新 = (題文正規.切句(x.strip()) for x in (題, 換))
    return ' '.join([*原[:-1], 新[-1]]) if len(原) > 1 and 新 and (原[-1] != 新[-1]) and 新[-1].endswith('?') else ''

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
