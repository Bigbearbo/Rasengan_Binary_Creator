# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import importlib
import json
import os
import re
import threading
from fractions import Fraction as F
from pathlib import Path
_MOD = Path(__file__).resolve().parent
_卡夾 = _MOD / '宣告' / '能力卡'
_帳檔 = _MOD / '分層' / '靠樣板算帳.jsonl'
_鎖 = threading.Lock()
_卡快 = None
_帳見 = None

def 開():
    return os.environ.get('思考迴圈_指揮', '1') not in ('0', 'false', 'False')

def 卡們():
    global _卡快
    if _卡快 is None:
        out = []
        for p in sorted(_卡夾.glob('*.json')):
            try:
                c = json.loads(p.read_text(encoding='utf-8'))
            except Exception:
                continue
            if c.get('名') and c.get('入口函式'):
                out.append(c)
        out.sort(key=lambda c: c.get('序', 50))
        _卡快 = out
    return _卡快

def _函(s):
    m, f = s.split(':', 1)
    return getattr(importlib.import_module(m), f)

def _中(卡, 問, 本):
    線 = 卡.get('線索') or {}
    if 卡.get('開關') and os.environ.get(卡['開關'], '1') in ('0', 'false', 'False'):
        return False
    if 線.get('問') and (not any((re.search(p, 問) for p in 線['問']))):
        return False
    if 線.get('題') and (not any((re.search(p, 本) for p in 線['題']))):
        return False
    return True

def _切(q):
    q = re.sub('\\b([ap])\\.m\\.(?!\\s+[A-Z])', '\\1m', q.strip(), flags=re.I)
    m = re.search('([^.!?]*\\?)\\s*$', q.strip())
    return (q, '') if not m else (q[:m.start()].strip(), m.group(1).strip())

def _改寫(q):
    try:
        import 思考迴圈 as T
        if not T._四開('思考迴圈_實現性'):
            return q
        from 英文讀解_實現性 import 正規
        x = 正規(q)
        return x[0] if x else q
    except Exception:
        return q

def 記帳(題, 所求, 事實, 樣板, 缺):
    global _帳見
    if os.environ.get('指揮_記帳', '1') in ('0', 'false', 'False'):
        return
    鍵 = hashlib.md5(題.encode('utf-8')).hexdigest()[:12]
    with _鎖:
        if _帳見 is None:
            _帳見 = set()
            if _帳檔.exists():
                for l in _帳檔.read_text(encoding='utf-8').splitlines():
                    try:
                        _帳見.add(json.loads(l).get('鍵'))
                    except Exception:
                        pass
        if 鍵 in _帳見:
            return
        _帳見.add(鍵)
        try:
            with open(_帳檔, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'鍵': 鍵, '題': 題[:400], '所求': 所求, '事實': 事實[:12], '樣板': 樣板, '缺': 缺[:6]}, ensure_ascii=False) + '\n')
        except OSError:
            pass

def _模擬(表):
    try:
        import 因果模擬
        r = 因果模擬.模擬(表)[0]
        return r.get('值') if r.get('判') == '答' else None
    except Exception:
        return None

def _卡試(卡, q):
    import 思考迴圈 as T
    import 思考迴圈_翻成交換格式 as 翻
    try:
        x = _函(卡['入口函式'])(q)
    except Exception as e:
        return (None, [f"{卡['名']}：讀題例外 {type(e).__name__}"])
    if not x:
        return (None, [f"{卡['名']}：缺 {'／'.join(卡.get('缺回報') or ['（讀不出）'])}"])
    簿 = 翻._簿(T)
    交 = False
    if x.get('記') is not None and 卡.get('交事實'):
        try:
            交 = _函(卡['交事實'])(簿, x['記'], F(x['答']))
        except Exception as e:
            簿.未交.append((卡['名'], f'交事實例外 {type(e).__name__}'))
    elif x.get('記') is None:
        簿.未交.append((卡['名'], '工具還沒交事實紀錄'))
    行們, 表 = 簿.輸出(None) if 簿.事實 or 簿.量名 else ([], '')
    值 = _模擬(表) if 交 and (not 簿.未交) else None
    x = dict(x)
    if 值 is not None and F(值) == F(x['答']):
        x['來源'] = '因果模擬'
    else:
        缺 = [f'{a}：{b}' for a, b in 簿.未交] or (['解題區拒或答不同'] if 交 else ['沒交事實'])
        x['來源'] = f"靠樣板:{卡['名']}"
        記帳(q, 簿.問, 表.splitlines(), f"積木:{卡['名']}", 缺)
    x['事實表'] = 表
    return (x, [])

def 解(q, 讀回=None, 深=6):
    import 思考迴圈 as T
    if not 開():
        return T.想(q, 讀回, 深)
    本, 問 = _切(q)
    改 = None
    缺們 = []
    for 卡 in 卡們():
        if not _中(卡, 問, 本):
            continue
        if 卡.get('讀改寫後'):
            改 = _改寫(q) if 改 is None else 改
            題 = 改
        else:
            題 = q
        x, 缺 = _卡試(卡, 題)
        缺們 += 缺
        if x is None:
            continue
        T.末內部.clear()
        T.末內部.update(題=q, 積木=x)
        out = {'答': x['答'], '步': list(x.get('步') or []), '工具': list(x.get('工具') or []), '讀回': x.get('讀回') or [], '卡': None, '拒因': '', '來源': x['來源'], '事實表': x['事實表'], '指揮': {'派': 卡['名'], '缺': 缺們}}
        因 = T._狀態子集加總(q, out)
        if 因:
            out['候選答'], out['答'], out['拒因'] = (out['答'], None, 因)
        return out
    out = T.想(q, 讀回, 深)
    out['指揮'] = {'派': '思考迴圈.想（未拆）', '缺': 缺們}
    if out.get('答') is None:
        return out
    try:
        import 思考迴圈_翻成交換格式 as 翻
        f = 翻.翻成交換格式(T.末內部.get('題') or q, 答=out['答'])
    except Exception:
        f = None
    if f and f.get('表') and (not f.get('未交')) and ((v := _模擬(f['表'])) is not None) and (F(v) == F(out['答'])):
        out['來源'], out['事實表'] = ('因果模擬', f['表'])
    else:
        out['來源'] = '靠樣板:思考迴圈.想'
        x = T.末內部.get('積木') or {}
        名 = '→'.join(x.get('工具') or []) or ('讀格工具樹' if T.末內部.get('T') is not None else '?')
        記帳(q, (f or {}).get('所求') if f else None, ((f or {}).get('表') or '').splitlines(), 名, [f'{a}：{b}' for a, b in (f or {}).get('未交') or []] or ['解題區拒或答不同'])
    return out
