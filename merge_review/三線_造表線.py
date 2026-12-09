# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
造表目錄 = Path(os.environ.get('三線_造表目錄', '__internal__/zb'))
關閉檔 = HERE / '分層' / '造表線關閉.json'
逾時 = float(os.environ.get('三線_造表逾時', '60'))
_基本枝 = {('量', '持有'), ('問句', '一格')}

def 開():
    return os.environ.get('三線_造表線', '1') != '0' and (造表目錄 / '造表2.py').is_file()

def 簽名(走過):
    s = sorted({f'{a}/{b}' for a, b in (tuple(x) for x in 走過 or []) if (a, b) not in _基本枝})
    return ' + '.join(s) or '（只有基本枝）'

def 已關(走過):
    try:
        關 = json.loads(關閉檔.read_text(encoding='utf-8'))
    except Exception:
        return None
    k = 簽名(走過)
    return next((x for x in 關 if x.get('簽名') == k), None)

def 登記關閉(走過, 題號, 題, 答, 標答, 表):
    try:
        關 = json.loads(關閉檔.read_text(encoding='utf-8'))
    except Exception:
        關 = []
    k = 簽名(走過)
    if any((x.get('簽名') == k for x in 關)):
        return
    關.append({'簽名': k, '題號': 題號, '題': str(題)[:300], '造表答': str(答), '標答': str(標答), '表': 表, '由': '倉鼠自學二十二任 門檻：造表線 採用且錯 一題就關'})
    關閉檔.parent.mkdir(parents=True, exist_ok=True)
    關閉檔.write_text(json.dumps(關, ensure_ascii=False, indent=1), encoding='utf-8')
_工 = {'p': None, 'q': None, 'n': 0}

def 收工():
    p = _工['p']
    _工['p'] = None
    if p is None:
        return
    try:
        if p.poll() is None:
            try:
                p.stdin.write(json.dumps({'收工': True}) + '\n')
                p.stdin.flush()
                p.stdin.close()
                p.wait(timeout=5)
            except Exception:
                pass
        if p.poll() is None:
            p.kill()
            p.wait(timeout=5)
    except Exception:
        pass

def _起():
    import atexit
    import queue
    import subprocess
    import threading
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    p = subprocess.Popen([sys.executable, '-I', '-B', '-X', 'utf8', str(Path(__file__).resolve()), '--工人', str(造表目錄)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8', bufsize=1, creationflags=flags)
    q = queue.Queue()

    def 讀(f=p.stdout, qq=q):
        for line in f:
            qq.put(line)
        qq.put(None)
    threading.Thread(target=讀, daemon=True).start()
    if not _工.get('已註冊'):
        atexit.register(收工)
        _工['已註冊'] = True
    _工.update(p=p, q=q)

def 造表(題文, 句們=None):
    if not 開():
        return {'值': None, '說': '造表線關（三線_造表線=0 或沒有造表目錄）'}
    import queue
    try:
        if _工['p'] is None or _工['p'].poll() is not None:
            _起()
        p, q = (_工['p'], _工['q'])
        _工['n'] += 1
        rid = _工['n']
        p.stdin.write(json.dumps({'id': rid, '題': 題文, '句們': 句們 or []}, ensure_ascii=False) + '\n')
        p.stdin.flush()
        while True:
            try:
                line = q.get(timeout=逾時)
            except queue.Empty:
                收工()
                return {'值': None, '說': f'造表工人逾時 {逾時:g}s'}
            if line is None:
                收工()
                return {'值': None, '說': '造表工人結束沒回覆'}
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get('id') == rid:
                r.pop('id', None)
                return r
    except Exception as e:
        收工()
        return {'值': None, '說': f'造表工人失敗 {type(e).__name__}'}

def 轉格(z, 句們=None):
    import 三線合併 as T
    名, 格們 = T._格自表(z['表'], None, z.get('來源') or [])
    句 = {r['句號']: r['原文'] for r in 句們 or []}
    for g in 格們:
        if g['角色'] == '問':
            g['句號'] = (句們 or [{}])[-1].get('句號')
            g['片段'] = str(句.get(g['句號'], '')).rstrip('?')
        else:
            g['片段'] = T._片段(句.get(g['句號'], ''), None if g.get('量') is None else T.F(g['量']))
        g['來源們'] = ['造表線']
    return (名, 格們)

def _工人(目錄):
    import contextlib
    os.environ['語法模組'] = str(HERE)
    sys.path[:0] = [str(目錄)]
    sys.path.append(str(HERE))
    out = sys.stdout
    with contextlib.redirect_stdout(sys.stderr):
        import 造表2 as Z2
        try:
            import 英文讀解 as _ER
            數字詞 = _ER.EJ.數字詞
        except Exception:

            def 數字詞(s):
                return s
    記 = []
    原寫 = Z2._寫

    def 寫(T, s):
        n0 = len(T.行)
        try:
            return 原寫(T, s)
        finally:
            記.append((s, list(T.行[n0:])))
    Z2._寫 = 寫

    def 數(s):
        return set(re.findall('\\d+(?:\\.\\d+)?', re.sub('(?<=\\d),(?=\\d{3})', '', s)))

    def 對句(子句, 句們):
        n = 數(子句)
        w = set(re.findall('[a-z]+', 子句.lower()))
        best, bs = (None, 0)
        for r in 句們[:-1] if len(句們) > 1 else 句們:
            t = 數字詞(r['原文'])
            if n and (not n <= 數(t)):
                continue
            sc = len(n & 數(t)) * 10 + len(w & set(re.findall('[a-z]+', t.lower())))
            if sc > bs:
                best, bs = (r['句號'], sc)
        return best
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            case = json.loads(raw)
        except Exception as e:
            out.write(json.dumps({'id': None, '值': None, '說': f'壞 JSON {e}'}, ensure_ascii=False) + '\n')
            out.flush()
            continue
        if case.get('收工'):
            break
        del 記[:]
        with contextlib.redirect_stdout(sys.stderr):
            try:
                值, 表或說 = Z2.解(case['題'])
            except Exception as e:
                值, 表或說 = (None, f'造表例外 {type(e).__name__}: {str(e)[:100]}')
        r = {'id': case.get('id'), '值': None if 值 is None else str(值), '走過': [list(x) for x in Z2.走過], '還原': [str(x[-1])[:120] for x in getattr(Z2, '還原記', [])][:12]}
        if 值 is None:
            r['說'] = str(表或說).split('\n')[0][:200]
            r['表'] = '\n'.join(str(表或說).split('\n')[1:]) or None
        else:
            r['說'] = 'ok'
            r['表'] = 表或說
            行源 = {}
            for 子句, 行們 in 記:
                h = 對句(子句, case.get('句們') or [])
                for L in 行們:
                    行源.setdefault(L.split('#')[0].strip(), (h, 子句))
            來源 = []
            for i, L in enumerate(表或說.splitlines(), 1):
                k = L.split('#')[0].strip()
                if k in 行源 and 行源[k][0] is not None:
                    來源.append({'line': i, 'origin': {'event_id': 行源[k][0]}, '子句': 行源[k][1]})
            r['來源'] = 來源
        out.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
        out.flush()
if __name__ == '__main__' and sys.argv[1:2] == ['--工人']:
    _工人(Path(sys.argv[2]))
