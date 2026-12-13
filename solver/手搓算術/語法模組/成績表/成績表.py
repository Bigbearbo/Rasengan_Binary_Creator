# -*- coding: utf-8 -*-
import collections
import contextlib
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import time
import traceback
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
TEAM = '__internal__/團隊系統'
誰 = 'Space一'
預算點 = ('0', '1', '3', 'N')

def _參(名, 預=None):
    return next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith(f'--{名}=')), 預)

def 叫小模型(預算, 題目, 程式讀):
    raise NotImplementedError(f'預算 {預算} 回還沒實作（只有 0 回）')

def _主線():
    for p in (MOD / '讀題整合研究', MOD, MOD / '資訊句', MOD / '句法讀題'):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import 考v2_程式讀題 as K
    return K

def 判(st, v, g):
    if st != 'ok':
        return '拒'
    try:
        if isinstance(v, str) and ':' in v:
            if str(MOD) not in sys.path:
                sys.path.insert(0, str(MOD))
            import 事件框架_時間帳
            j = 事件框架_時間帳.時刻判(v, g)
            if j is not None:
                return j
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def _引擎():
    if str(MOD) not in sys.path:
        sys.path.insert(0, str(MOD))
    import 引擎
    return 引擎

def 解一題(K, q, 預算='0'):
    if 預算 != '0':
        return 叫小模型(預算, q, None)
    if '--不要引擎' not in sys.argv:
        try:
            e = _引擎().解(q)
        except Exception as ex:
            return {'status': 'refused', 'value': None, '路由': f'例外：{type(ex).__name__}: {str(ex)[:80]}', '回數': 0, '字數': 0}
        v = None if e['答'] is None else e['答'] if isinstance(e['答'], str) else str(e['答'].numerator) if e['答'].denominator == 1 else str(e['答'])
        return {'status': 'ok' if e['欄'] == '主' else 'refused', 'value': v if e['欄'] == '主' else None, '通報答': v if e['欄'] == '通報' else None, '欄': e['欄'], '路由': f"引擎·{e['路'] or '拒'}", '標記': e['標記'], 'lines': e['步驟'], '回數': 0, '字數': 0}
    try:
        r = K.主線(q)
    except Exception as e:
        return {'status': 'refused', 'value': None, '路由': f'例外：{type(e).__name__}: {str(e)[:80]}', '回數': 0, '字數': 0}
    r = dict(r)
    r['回數'], r['字數'] = (0, 0)
    return r

def 題集(名):
    sys.path.insert(0, str(MOD))
    import 取題 as Q
    if 名 == '開發':
        return [(d['題號'], d['題目'], d.get('標答'), d['批次']) for d in Q.開發題(標答=True)]
    if 名 == '保留':
        表, 題, 標 = (Q._表(), Q._題目(), Q._標答())
        out = []
        for k in sorted(表, key=lambda s: int(s.split('-')[-1]) if s.split('-')[-1].isdigit() else 0):
            if not Q.是保留(k):
                continue
            if not Q.保留批次.search(表[k]['檔']):
                continue
            out.append((k, 題.get(k, {}).get('題目', ''), 標.get(k), 表[k]['批次']))
        return out
    raise SystemExit(f'題集只有 開發／保留：{名}')

def 題集SHA(rows):
    h = hashlib.sha256()
    for k, q, g, _ in sorted(rows):
        h.update(json.dumps([k, q, g], ensure_ascii=False).encode('utf-8'))
    return h.hexdigest()[:16]

def 臂(名, 出):
    量檔 = MOD / '分層' / '量_正版卡全部.py'
    s = 量檔.read_text(encoding='utf-8')
    s, n = re.subn('\\((?:Path\\(__file__\\)\\.resolve\\(\\)\\.parent|_出夾\\(\\)) / \\("result_', '(Path(__成績出) / ("result_', s)
    if n != 1:
        raise SystemExit(f'量檔出檔改不動（{n}）')
    tmp = Path(tempfile.mkdtemp(prefix='成績表臂_'))
    try:
        os.chdir(MOD)
        sys.argv = [str(量檔)] + (['--只問未知'] if 名 == '只問未知' else ['--照參考算法']) + ['--方言'] + ([f"--只題={_參('臂只題')}"] if _參('臂只題') else [])
        g = {'__name__': '__main__', '__file__': str(量檔), '__快驗題': None, '__成績出': str(tmp)}
        with open(tmp / 'log.txt', 'w', encoding='utf-8') as lf, contextlib.redirect_stdout(lf):
            exec(compile(s, str(量檔), 'exec'), g)
        out, gold = (g['out'], g['標答表']())
        主欄 = [k for k in out if '拆不了' not in k and (not k.endswith('＋路由'))][-1]
        結 = {}
        for k, r in out[主欄].items():
            結[k] = 判('ok' if r.get('status') == 'ok' else '拒', r.get('value'), gold.get(k))
        Path(出).write_text(json.dumps({'臂': 名, '主欄': 主欄, '判': 結}, ensure_ascii=False), encoding='utf-8')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def 跑診斷臂():
    sys.path.insert(0, TEAM)
    import 安全啟動
    res = {}
    for 名 in ('只問未知', '給算式'):
        d = Path(tempfile.mkdtemp(prefix='成績表診斷_'))
        出 = d / '判.json'
        t = time.time()
        rc, 輸 = 安全啟動.跑([sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), f'--臂={名}', f'--臂出={出}'], str(d / 'log.txt'), 3600, cwd=str(MOD))
        if rc != 0 or not 出.exists():
            shutil.rmtree(d, ignore_errors=True)
            raise SystemExit(f'診斷臂 {名} 失敗（rc={rc}）：{輸[-1500:]}')
        res[名] = json.loads(出.read_text(encoding='utf-8'))
        shutil.rmtree(d, ignore_errors=True)
        print(f"診斷臂 {名} 完成 {round(time.time() - t)} 秒；主欄 {res[名]['主欄'][-30:]}", flush=True)
    return res

def 診斷(k, 臂結):
    if not 臂結:
        return None
    a = 臂結['只問未知']['判'].get(k)
    b = 臂結['給算式']['判'].get(k)
    if a is None or b is None:
        return '無診斷'
    if a == '對':
        return '讀錯'
    if b == '對':
        return '想不出算法'
    return '算錯'

def _版():
    sys.path.insert(0, TEAM)
    import 鎖版跑
    return 鎖版跑.版資訊(str(MOD))

def 跑題集(名, 預算, 臂結, 數=None):
    K = _主線()
    rows = 題集(名)
    if 數 and 名 == '開發':
        rows = rows[:數]
    t0 = time.time()
    計 = collections.Counter()
    通計 = collections.Counter()
    診計 = collections.Counter()
    路計 = collections.Counter()
    批計 = collections.defaultdict(collections.Counter)
    逐 = []
    for i, (k, q, g, 批) in enumerate(rows):
        r = 解一題(K, q, 預算)
        j = 判(r.get('status'), r.get('value'), g)
        計[j] += 1
        if r.get('欄') == '通報':
            通計[判('ok', r.get('通報答'), g)] += 1
        路計[re.sub('（放行.*', '', str(r.get('路由')))[:40] if j != '拒' else '拒'] += 1
        批計['批次2' if re.fullmatch('批次0*2', 批) else '批次25以後' if 名 == '保留' else '開發'][j] += 1
        d = 診斷(k, 臂結) if j != '對' else None
        if d:
            診計[f'{j}：{d}'] += 1
            診計[d] += 1
        if 名 == '開發':
            讀 = r.get('lines') or r.get('證書')
            逐.append({'題號': k, '英文': q, '程式讀出': 讀 if isinstance(讀, list) else str(讀)[:600] if 讀 else None, '路由': r.get('路由'), '答': r.get('value'), '標答': g, '判': j, '診斷': d, '欄': r.get('欄'), '通報答': r.get('通報答'), '標記': r.get('標記'), '正版卡臂': {'遮算式': 臂結['只問未知']['判'].get(k), '給算式': 臂結['給算式']['判'].get(k)} if 臂結 else None})
        if (i + 1) % 200 == 0:
            print(f'  {名} {i + 1}/{len(rows)} {dict(計)} {round(time.time() - t0)} 秒', flush=True)
    答 = 計['對'] + 計['錯']
    out = {'說明': '從英文到答案（人寫正版卡不當輸入，只當診斷標準答案）；拒答分開報，不合成一個分數。', '流程': '英文題目 → 引擎（語法模組\\引擎.py）：① 英文讀解（短句＋命名變數＋等式，倉鼠 VM 雙算核對）→ ② 程式讀題主線（W109 規則先答→逐句多路→現金守門→積木補答→程式腦）→ ③ 混合入口（W109事件等，不叫模型）→ 主答欄答／拒；主答欄拒但英文讀解有算出值（有【丟失】／【未用】）→ 通報欄另列' if '--不要引擎' not in sys.argv else '英文題目 → ① 程式自己讀（讀題整合研究\\考v2_程式讀題.主線：W109 規則先答→逐句多路→現金守門→積木補答）→ 程式腦 → 答／拒', '預算': f'{預算} 回', '小模型': None if 預算 == '0' else 'Qwen3-8B（未實作）', '提示版本': None, '題集': 名, '題數': len(rows), '凍結': {'版': _版(), '題集SHA': 題集SHA(rows), '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '診斷臂主欄': {n: 臂結[n]['主欄'] for n in 臂結} if 臂結 else None}, '總數': {'對': 計['對'], '錯': 計['錯'], '拒': 計['拒']}, '成績': f"總 {len(rows)}：答 {計['對'] + 計['錯']}／對 {計['對']}／錯 {計['錯']}／拒 {計['拒']}", '通報欄': {'說明': '主答欄拒、但英文讀解算得出值（有【丟失】／【未用】）照答另列；不算進上面的對／錯', '答': 通計['對'] + 通計['錯'], '對': 通計['對'], '錯': 通計['錯']}, '答了的對幾成': round(計['對'] / 答, 4) if 答 else None, '對率（全部）': round(計['對'] / len(rows), 4) if rows else None, '平均每題小模型回數': 0, '平均每題小模型字數': 0, '診斷': {'說明': '錯＋拒的題，照正版卡兩臂分：讀錯＝遮算式正版卡解得對；想不出算法＝遮算式不對但給算式對；算錯＝給算式也不對', '讀錯': 診計['讀錯'], '想不出算法': 診計['想不出算法'], '算錯': 診計['算錯'], '無診斷': 診計['無診斷'], '錯題分': {x: 診計[f'錯：{x}'] for x in ('讀錯', '想不出算法', '算錯', '無診斷')}, '拒題分': {x: 診計[f'拒：{x}'] for x in ('讀錯', '想不出算法', '算錯', '無診斷')}} if 臂結 else None, '分組': {b: dict(v) for b, v in 批計.items()}, '路由（答了的）': dict(路計) if 名 == '開發' else None, '秒': round(time.time() - t0)}
    if 名 == '開發':
        out['逐題'] = 逐
    else:
        out['逐題'] = '保留集不寫逐題（只報總數與分類計數）'
        out.pop('路由（答了的）')
    版 = (out['凍結']['版'].get('commit') or 'nogit')[:8]
    尾 = f'_試{數}' if 數 and 名 == '開發' else ''
    p = HERE / f'成績_{版}_{名}_{預算}回{尾}.json'
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(f"{名} {預算}回：{out['成績']}（主答欄）；通報欄 答 {out['通報欄']['答']}／對 {通計['對']}／錯 {通計['錯']}；診斷 {out['診斷'] and {x: out['診斷'][x] for x in ('讀錯', '想不出算法', '算錯')}} → {p}", flush=True)
    return p

def main():
    臂名 = _參('臂')
    if 臂名:
        臂(臂名, _參('臂出'))
        return 0
    sys.path.insert(0, TEAM)
    import 鎖版跑
    鎖版跑.自動鎖(__file__)
    預算 = _參('預算', '0')
    if 預算 not in 預算點:
        raise SystemExit(f'--預算 只能是 {預算點}')
    if 預算 != '0':
        叫小模型(預算, None, None)
    from 排程守門 import 守門
    守門(誰, '成績表 0回 開發＋保留＋正版卡兩臂診斷', mb=900, 分=30)
    集 = [_參('題集')] if _參('題集') else ['開發', '保留']
    數 = int(_參('數')) if _參('數') else None
    臂結 = None if '--不診斷' in sys.argv else 跑診斷臂()
    for 名 in 集:
        跑題集(名, 預算, 臂結, 數)
    return 0
if __name__ == '__main__':
    sys.exit(main())
