# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
造表目錄 = Path(os.environ.get('三線_造表目錄') or (str(HERE / '造表線') if (HERE / '造表線' / '造表2.py').is_file() else '__internal__/zb'))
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

def _去人修飾(題文):
    try:
        import 吸附 as _吸
        過程 = _吸.讀(題文)['過程']
    except Exception:
        return 題文
    for x in 過程:
        m = re.match('^(\\S+) (.+?) → 人（\\1，(?:地點)?修飾吸掉）', x)
        if not m:
            continue
        字們 = m.group(2).split()
        式 = '\\b' + re.escape(m.group(1)) + ' ' + ' '.join(('(?:(?:the|a|an) )?' + re.escape(w) for w in 字們)) + '\\b'
        題文 = re.sub(式, m.group(1), 題文)
    指 = [re.match('^(he|she) → 〔對應〕→ (\\S+)｜', x, re.I) for x in 過程]
    指 = [m for m in 指 if m]
    處 = list(re.finditer('\\b(?:he|she|He|She)\\b', 題文))
    if 指 and len(指) == len(處) and all((m.group(1).lower() == p.group(0).lower() for m, p in zip(指, 處))):
        for m, p in reversed(list(zip(指, 處))):
            名 = re.search('\\b' + re.escape(m.group(2)) + '\\b', 題文, re.I)
            if not 名 or not 名.group(0)[:1].isupper():
                return 題文
            題文 = 題文[:p.start()] + 名.group(0) + 題文[p.end():]
    return 題文

def 造表(題文, 句們=None, 部分=False):
    z = _造表一次(題文, 句們, True)
    if isinstance(z, dict) and z.get('值') is None and (句們 is None) and (os.environ.get('借吸附讀句', '1') not in ('0', 'false', 'False')):
        缺 = (z.get('部分') or {}).get('缺句') or []
        if 缺:
            try:
                import 吸附借讀 as _借
                新題, 說 = _借.樹改寫(題文, 缺, (z.get('部分') or {}).get('表') or '')
            except Exception:
                新題, 說 = (None, '')
            if 新題:
                z2 = _造表一次(新題, None, 部分)
                if isinstance(z2, dict) and z2.get('值') is not None:
                    z2['借讀'] = 說
                    z2['說'] = f"{z2.get('說') or 'ok'}（吸附借讀：{說}）"
                    return z2
    if isinstance(z, dict) and (not 部分):
        z.pop('部分', None)
    return z

def _造表一次(題文, 句們=None, 部分=False):
    if not 開():
        return {'值': None, '說': '造表線關（三線_造表線=0 或沒有造表目錄）'}
    題文 = _去人修飾(題文)
    import queue
    try:
        if _工['p'] is None or _工['p'].poll() is not None:
            _起()
        p, q = (_工['p'], _工['q'])
        _工['n'] += 1
        rid = _工['n']
        p.stdin.write(json.dumps({'id': rid, '題': 題文, '句們': 句們 or [], '部分': bool(部分)}, ensure_ascii=False) + '\n')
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
    try:
        import site
        _us = site.getusersitepackages()
        if _us and _us not in sys.path:
            sys.path.append(_us)
    except Exception:
        pass
    import 載入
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
        r = {'id': case.get('id'), '值': None if 值 is None else str(值), '走過': [list(x) for x in Z2.走過], '還原': [str(x[-1])[:120] for x in getattr(Z2, '還原記', [])][:12], '載入': 載入.情況()}
        if 值 is not None:
            try:
                import 事實表 as _事實表
                是, 因 = _事實表.族_存量移轉現在(表或說, getattr(Z2, '列源', None), getattr(Z2, '列源號', None), getattr(Z2, '原句們', None), getattr(Z2, '未實現列', None))
                r['族'] = {'存量移轉現在': bool(是), '不是的原因': 因}
            except Exception as e:
                r['族'] = {'存量移轉現在': False, '不是的原因': f'判族失敗 {type(e).__name__}'}
            r['通報'] = [str(x)[:160] for x in getattr(Z2, '通報記', [])][:8]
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
        if 值 is None and case.get('部分'):
            r['部分'] = _部分表(Z2, case['題'], case.get('句們') or [], 對句)
        elif 值 is None and os.environ.get('造表線_讀表列', '1') != '0':
            try:
                學 = _讀學到表列(Z2, case['題'], case.get('句們') or [], 對句)
            except Exception:
                學 = None
            if 學:
                r.update(值=學['值'], 說='ok（樹＋學到的表列）', 表=學['表'], 學到表列=學['線們'])
        out.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
        out.flush()

def _讀學到表列(Z2, 題, 句們, 對句):
    import importlib
    if os.path.join(str(HERE), '介面') not in sys.path:
        sys.path.append(os.path.join(str(HERE), '介面'))
    R = importlib.import_module('提供_讀不懂')
    回們 = R.表列們(題)
    if not 回們:
        return None
    部 = _部分表(Z2, 題, 句們, 對句)
    樹表, 缺們 = (部.get('表'), 部.get('缺句') or [])
    if not isinstance(樹表, str) or not 缺們 or 部.get('守'):
        return None

    def 正(s):
        return re.sub('[^a-z0-9]+', ' ', str(s).lower()).strip()
    用 = []
    for c in 缺們:
        x = next((x for x in 回們 if 正(x['句']) and (正(x['句']) == 正(c.get('句')) or (正(c.get('子句')) and 正(c.get('子句')) in 正(x['句'])))), None)
        if x is None:
            return None
        if x not in 用:
            用.append(x)
    L = importlib.import_module('讀不懂迴路')
    表 = L.併表(樹表, [l for x in 用 for l in x['表列']])
    import 因果模擬 as CS
    結 = CS.模擬(表)
    if len(結) != 1 or 結[0].get('判') != '答' or 結[0].get('值') is None:
        return None
    if not any((k in str(x) for x in 結[0].get('鏈') or [] for k in ('重複', '移轉', '比較', '加總', '移動'))):
        return None
    return {'值': str(結[0]['值']), '表': 表, '線們': sorted({x['線'] for x in 用})}

def _部分表(Z2, 題, 句們, 對句):
    import contextlib
    缺, 背列, 句列 = ([], [], {})
    原寫態, 原模式 = (Z2._寫態, Z2.模式)
    try:
        import 概念觸發 as _概
    except Exception:
        _概 = None
    try:
        import 字組 as _字
        _指回率 = '|'.join((re.escape(w) for w in _字.字('指回率')))
    except Exception:
        _指回率 = ''

    def 寫態(T, s):
        for _名, f in _概.依序('陳述', s) if _概 else []:
            try:
                v = f(s)
            except Exception:
                v = None
            if v and v.get('列'):
                背列.append(v['列'] + '        # 陳述：' + s[:60])
                return None
        if _指回率 and re.search('\\b(?:' + _指回率 + ')\\b', s, re.I):
            號 = 對句(s, 句們) if 句們 else Z2._當前句號[0]
            原 = Z2.原句們[號 - 1] if isinstance(號, int) and 0 < 號 <= len(Z2.原句們) and (not 句們) else ''
            缺.append({'句號': 號, '子句': s, '句': 原, '因': '指回前面的率（樹不接率）'})
            raise Z2.Z.放棄('指回前面的率')
        n0 = len(T.行)
        try:
            v = 原寫態(T, s)
            號 = 對句(s, 句們) if 句們 else Z2._當前句號[0]
            句列.setdefault(號, []).extend(T.行[n0:])
            return v
        except Exception as e:
            號 = 對句(s, 句們) if 句們 else Z2._當前句號[0]
            原 = Z2.原句們[號 - 1] if isinstance(號, int) and 0 < 號 <= len(Z2.原句們) and (not 句們) else ''
            缺.append({'句號': 號, '子句': s, '句': 原, '因': str(e)[:80]})
            raise
    Z2._寫態, Z2.模式 = (寫態, '全放')
    try:
        with contextlib.redirect_stdout(sys.stderr):
            表, 說 = Z2.造(題)
    except Exception as e:
        表, 說 = (None, f'例外 {type(e).__name__}: {str(e)[:80]}')
    finally:
        Z2._寫態, Z2.模式 = (原寫態, 原模式)
    缺號 = {c.get('句號') for c in 缺 if c.get('句號') is not None}
    拿掉 = {str(L).split('#')[0].strip() for k in 缺號 for L in 句列.get(k, [])}
    if isinstance(表, str) and 拿掉:
        表 = '\n'.join((L for L in 表.splitlines() if L.split('#')[0].strip() not in 拿掉))
    if isinstance(表, str) and 背列:
        表 = '\n'.join(背列) + '\n' + 表
    缺文 = ' '.join((str(c.get('子句')) + ' ' + str(c.get('句')) for c in 缺)).lower()
    守 = []
    for x in getattr(Z2, '放過記', []):
        x = str(x)
        m = re.search('有記號沒被格子取走（(\\w+)', x)
        if x.startswith('跳句') or (m and re.search('\\b' + m.group(1).lower() + '\\b', 缺文)):
            continue
        守.append(x[:80])
    return {'表': 表, '說': 說, '陳述': 背列, '缺句': 缺, '守': 守[:8]}
if __name__ == '__main__' and sys.argv[1:2] == ['--工人']:
    _工人(Path(sys.argv[2]))
