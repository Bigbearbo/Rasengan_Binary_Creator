# -*- coding: utf-8 -*-
from contextlib import nullcontext
import json
import os
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))
import 引擎請求開關 as _請求
名單檔 = HERE / '候選規則' / '候選層_上線.json'
團隊 = Path('__internal__/團隊系統')
_快 = {}
_中 = []

def 開():
    if '--不要候選層' in sys.argv:
        return False
    if '--要候選層' in sys.argv:
        return True
    e = _請求.指定('候選層_開')
    if e in ('0', '1'):
        return e == '1'
    e = os.environ.get('候選層')
    if e in ('0', '1'):
        return e == '1'
    if '開' not in _快:
        try:
            sys.path.insert(0, str(團隊))
            import 團隊參數
            _快['開'] = bool(int(團隊參數.get('候選層_開', 1)))
        except Exception:
            _快['開'] = True
    return _快['開']

def 名單():
    try:
        return json.load(open(名單檔, encoding='utf-8'))['上線']
    except Exception:
        return []
_341們 = ('搶救-27e8d04e', '搶救-e0a344d8')

def 規則們():
    if str(_請求.取('候選層_341停', '0')) == '1':
        return [c for c in _規則們() if c.get('id') not in _341們]
    return _規則們()

def _規則們():
    if '規' not in _快:
        out = []
        for x in 名單():
            p = HERE / '候選規則' / x['出處檔']
            try:
                for l in open(p, encoding='utf-8'):
                    if l.strip():
                        c = json.loads(l)
                        if c.get('id') == x['id'] and c.get('狀態') == '可上線':
                            out.append(c)
                            break
            except OSError:
                pass
        _快['規'] = out
    return _快['規']

def _C():
    if 'C' not in _快:
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import 候選規則產生器 as C
        _快['C'] = C
    return _快['C']

def 掛(q, r, 解, *, 事件=None):
    if r.get('欄') != '拒' or _中 or (not 開()):
        return r
    try:
        們 = 規則們()
        if not 們:
            return r
        C = _C()
        for c in 們:
            with 事件.收集(True) if 事件 is not None else nullcontext() as 嘗試:
                x = C.觸發(c, q)
                if x is None:
                    continue
                _中.append(1)
                try:
                    r2 = 解(x[0])
                finally:
                    _中.pop()
            if r2.get('欄') == '主':
                採用 = dict(r2, 步驟=list(r2.get('步驟') or []) + [f"（候選層 {c['id']}：{c.get('說明', '')}｜{x[0][:160]}）"], 標記=list(r2.get('標記') or []) + ['【候選層】'])
                if 事件 is not None:
                    族 = f"候選層:{c['id']}"
                    值 = str(r2['答'])
                    路量 = 採用.get('_事件來源') or f"{r2['路']}取值"
                    來源 = next((e['輸出'][路量] for e in reversed(嘗試) if 路量 in e['輸出']), None)
                    事件.接(嘗試, 取代=True)
                    事件.記(族, C.觸發, {'原文': q, '規則ID': c['id']}, {'候選層取值': 值, '改寫文': x[0]}, (路量,) if 來源 == 值 else (), 規則資料=c)
                    採用['族'] = 族
                    採用['_事件來源'] = '候選層取值'
                return 採用
    except Exception:
        return r
    return r
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '列':
        print(f'開={開()}；准上線 {len(名單())} 筆，讀到規則 {len(規則們())} 條')
        for c in 規則們():
            print(' ', c['id'], c['拼法'], c['說明'])
    elif a and a[0] == '解' and (len(a) > 1):
        C = _C()
        r0 = C.解(a[1])
        r = 掛(a[1], r0, C.解)
        print(json.dumps({k: str(v) if k == '答' else v for k, v in r.items() if k in ('答', '欄', '路', '拒因', '步驟')}, ensure_ascii=False, indent=1))
    else:
        print(__doc__)
