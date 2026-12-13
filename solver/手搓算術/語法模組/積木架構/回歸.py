# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import hashlib
import json
import os
import pickle
import subprocess
import sys
import tempfile
import time
import types
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
模組 = HERE.parent
資訊句 = 模組 / '資訊句'
鎖檔 = HERE / '回歸輸出' / '大回歸.鎖'
已知強制 = ('補缺強制', '_RULE_FORCE')

def 解設定(text):
    開, 塊 = ({}, [])
    for part in [p.strip() for p in (text or '').split(',') if p.strip()]:
        if part.startswith('+'):
            塊.append(part[1:])
        elif '=' in part:
            k, v = part.split('=', 1)
            try:
                開[k.strip()] = int(v)
            except ValueError:
                開[k.strip()] = v.strip().replace('|', ',')
        else:
            raise SystemExit(f'設定看不懂：{part!r}（要 名=0／名=1 或 +積木名）')
    return {'開關': 開, '積木': 塊}
載入指紋 = {}

def _載入時指紋():
    out = {}
    for d in (模組 / '積木架構' / '插件', 模組 / '分層'):
        if d.is_dir():
            for p in sorted(d.glob('*.py')):
                out[f'{d.name}/{p.name}'] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    kb = 模組 / '知識庫'
    if kb.is_dir():
        for p in sorted(kb.glob('*.json')):
            out[f'知識庫/{p.name}'] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    return out

def 套用(cfg, B=None):
    sys.path.insert(0, str(模組))
    from 積木架構 import 開關, 註冊表, 合併層
    _凍(cfg)
    開關.設(cfg['開關'])
    if not cfg['積木']:
        return None
    if B is None:
        raise SystemExit('這個模式沒有程式腦可裝合併層')
    if getattr(B.solve, '_積木主線', False):
        raise SystemExit('這一臂 積木_主線 已裝插件又 +積木；要比積木請在這一臂寫 積木_主線=（空）')
    塊 = 註冊表.取(cfg['積木'])
    載入指紋.update(_載入時指紋())
    撞 = [b.舊開關 for b in 塊 if b.舊開關 and cfg['開關'].get(b.舊開關)]
    if 撞:
        raise SystemExit(f'同一臂同時開了舊開關又啟用它的積木：{撞}')
    return 合併層.合併器(B, 塊).安裝()

def _凍(cfg):
    sys.path.insert(0, str(模組))
    from 積木架構 import 開關
    if cfg.get('快照檔') and 開關.快照() is None:
        開關.凍結(json.loads(Path(cfg['快照檔']).read_text(encoding='utf-8')))

def 載腦(G, path=None):
    real = 資訊句 / '程式腦.py'
    src = Path(path).read_text(encoding='utf-8') if path else real.read_text(encoding='utf-8')
    sys.path.insert(0, str(資訊句))
    mod = types.ModuleType('程式腦')
    mod.__file__ = str(real)
    sys.modules['程式腦'] = mod
    exec(compile(src, str(path or real), 'exec'), mod.__dict__)
    G.B = mod
    import 讀題_LLM as _R
    import 探索模式 as _X
    G.R, G.X = (_R, _X)
    _R.use_prompt('v5')
    mod.engine_value('1')
    return src

def _收據(cfg, src, B, 合):
    from 積木架構 import 開關, 註冊表
    強 = {n: dict(getattr(B, n)) for n in 已知強制 if isinstance(getattr(B, n, None), dict) and getattr(B, n)}
    from 積木架構 import 主線
    主合 = 主線.合併器(B)
    實裝 = sorted((b.名 for z in (合, 主合) if z for b in z.積木們))
    預期 = None
    if isinstance(cfg['開關'].get(主線.參數名), str):
        預期 = sorted((b.名 for b in 註冊表.取(主線._拆(cfg['開關'][主線.參數名]) + list(cfg['積木']))))
    return {'設定': cfg, '行程內開關': 開關.現況(), '實際裝的插件': 實裝, '預期插件': 預期, '參數快照': 開關.快照(), '程式腦SHA256': hashlib.sha256(src.encode()).hexdigest()[:16], '插件指紋': dict(載入指紋) if cfg['積木'] else {}, '插件指紋_跑完時': _載入時指紋() if cfg['積木'] else {}, '程式腦自帶強制': 強, '合併統計': dict(合.統計) if 合 else {}, '合併紀錄': 合.紀錄 if 合 else [], '時間': time.strftime('%m-%d %H:%M')}

def _裝掃描器(cfg, brain_path):
    _凍(cfg)
    from 積木架構 import 開關
    開關.設(cfg['開關'])
    sys.path.insert(0, str(資訊句))
    import 缺一塊全掃 as S
    orig = S.setup
    st = {}

    def setup(online=False):
        if online:
            raise SystemExit('回歸只用存檔讀題')
        loader = S.G.load_brain
        S.G.load_brain = lambda rev='HEAD': st.__setitem__('src', 載腦(S.G, brain_path))
        try:
            orig(False)
        finally:
            S.G.load_brain = loader
        for n in 已知強制:
            if isinstance(getattr(S.B, n, None), dict) and getattr(S.B, n):
                raise SystemExit(f'程式腦.{n} 不是空的：{getattr(S.B, n)}')
        st['合'] = 套用(cfg, S.B)
    S.setup = setup
    return (S, st)

def 工_卡3120(out, cfg, brain_path):
    S, st = _裝掃描器(cfg, brain_path)
    sys.path.insert(0, str(資訊句 / '程式腦補缺'))
    import 卡重判 as K
    import 範圍守門
    S.setup()
    P, gold = K.載入()
    P = [d for d in P if 範圍守門.可用(d['id'], d['question'])]
    res = {}
    for d in P:
        if st['合']:
            st['合'].目前題 = d['id']
        res.update(K.題判([d], gold))
    Path(out).write_text(json.dumps({'結果': res, '收據': _收據(cfg, st['src'], S.B, st['合'])}, ensure_ascii=False, default=str), encoding='utf-8')
    print('卡3120', dict(Counter((v['判'] for v in res.values()))), flush=True)
衝突策略 = os.environ.get('積木衝突策略', '照基底')

def 整題層合併(S, pkl):
    import copy
    R = pickle.loads(Path(pkl).read_bytes())
    計 = Counter()
    for k, P in R.items():
        補 = [(src, v, y) for src, d in P['源'].items() for v, y in d.items() if y and y.get('積木採用')]
        if not 補:
            continue
        B0 = copy.deepcopy(P)
        for src, v, y in 補:
            B0['源'][src][v] = dict(y, status='refused', value=None, 拒答原因='（整題層合併：基底此讀拒答）')
        單 = P['基準']
        新 = {}
        for lv in 單:
            b = S.problem_final(B0, lv)
            if b['status'] == 'ok':
                異 = sorted({str(y['value']) for _, _, y in 補} - {str(b['value'])})
                if 異 and 衝突策略 == '拒':
                    新[lv] = {'status': 'refused', 'value': None, '放行': '整題層合併：插件衝突', '拒答原因': f"積木衝突：基底整題 {b['value']} vs 插件讀 {'、'.join(異)}"}
                    計[f'{lv}/衝突拒'] += 1
                elif 異:
                    新[lv] = dict(b, 放行=str(b.get('放行')) + '（基底整題已答；插件衝突只記錄）', 積木衝突=f"基底 {b['value']} vs 插件讀 {'、'.join(異)}")
                    計[f'{lv}/衝突照基底'] += 1
                else:
                    新[lv] = dict(b, 放行=str(b.get('放行')) + '（基底整題已答）')
                    計[f'{lv}/照基底'] += 1
            else:
                新[lv] = 單[lv]
                計[f'{lv}/基底拒→插件放行' if 單[lv]['status'] == 'ok' else f'{lv}/仍拒'] += 1
        P['基準_單讀'], P['基準'] = (單, 新)
    raw = pickle.dumps(R)
    Path(pkl).write_bytes(raw)
    rc = Path(str(pkl) + '.開關.json')
    if rc.exists():
        p = json.loads(rc.read_text(encoding='utf-8'))
        p['結果SHA256'], p['整題層合併'] = (hashlib.sha256(raw).hexdigest(), True)
        rc.write_text(json.dumps(p, ensure_ascii=False), encoding='utf-8')
    Path(str(pkl) + '.整題層合併.json').write_text(json.dumps(dict(計), ensure_ascii=False), encoding='utf-8')
    print('整題層合併：', dict(計), flush=True)

def 工_955(out, cfg, brain_path):
    S, st = _裝掃描器(cfg, brain_path)
    out = Path(out)
    S.PKL, S.GAPS = (out, Path(str(out) + '.gaps.json'))
    _slim = S.slim
    _setup = S.setup

    def setup(online=False):
        _setup(online)
        if not st['合']:
            return
        B, Rd = (S.B, S.R)
        記 = []
        _solve = B.solve

        def solve(objs, *a, **k):
            r = _solve(objs, *a, **k)
            記.append((objs, r.get('積木') if isinstance(r, dict) else None))
            return r

        def 包(f):

            def g(*a, **k):
                記.clear()
                r = f(*a, **k)
                if isinstance(r, dict):
                    hit = [z for o, z in 記 if o is r.get('objs')]
                    if hit and hit[0]:
                        r['積木'] = hit[0]
                return r
            return g
        B.solve = solve
        Rd.read_once, Rd.read_once_ext = (包(Rd.read_once), 包(Rd.read_once_ext))
    S.setup = setup

    def slim(r):
        z = _slim(r)
        j = str((r.get('積木') or {}).get('判定') or '')
        z['積木採用'] = r.get('status') == 'ok' and '採用' in j and ('不一致' not in j) and ('照舊拒' not in j)
        return z
    S.slim = slim
    S.cmd_scan(object())
    if st['合']:
        整題層合併(S, out)
    Path(str(out) + '.收據.json').write_text(json.dumps(_收據(cfg, st['src'], S.B, st['合']), ensure_ascii=False, default=str), encoding='utf-8')

def _別的回歸():
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-Command', 'Get-CimInstance Win32_Process -Filter "name like \'python%\'" | ForEach-Object { "$($_.ProcessId)`t$($_.CommandLine)" }'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30)
    except Exception:
        return []
    me = str(os.getpid())
    key = ('回歸', '全掃', '卡重判', '跑全部測試', '量補缺')
    return [l.strip()[:200] for l in r.stdout.splitlines() if any((k in l for k in key)) and (not l.startswith(me + '\t')) and ('積木架構.回歸' not in l)]

class 大回歸鎖:

    def __init__(self, 誰):
        self.誰 = 誰

    def __enter__(self):
        鎖檔.parent.mkdir(parents=True, exist_ok=True)
        said = False
        while True:
            try:
                fd = os.open(str(鎖檔), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, f"{os.getpid()}\t{self.誰}\t{time.strftime('%m-%d %H:%M:%S')}".encode('utf-8'))
                os.close(fd)
                break
            except FileExistsError:
                try:
                    if time.time() - 鎖檔.stat().st_mtime > 3 * 3600:
                        鎖檔.unlink()
                        continue
                    if not said:
                        print('有人在跑大回歸，排隊中：', 鎖檔.read_text(encoding='utf-8', errors='replace'), flush=True)
                        said = True
                except OSError:
                    pass
                time.sleep(20)
        別 = _別的回歸()
        if 別:
            print('注意：有別的 python 回歸行程在跑（不是走這個入口的），記憶體自己看：', *別, sep='\n  ', flush=True)
        return self

    def __exit__(self, *a):
        try:
            鎖檔.unlink()
        except OSError:
            pass

def _跑臂(kind, out, cfg, brain_path):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8')
    t = time.time()
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-m', '積木架構.回歸', '_工', kind, str(out), json.dumps(cfg, ensure_ascii=False), brain_path or '-'], cwd=模組, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        raise SystemExit(f'這一臂失敗（{cfg}）：\n{r.stdout[-800:]}\n{r.stderr[-2400:]}')
    print(f"  臂 {cfg} 完成 {time.time() - t:.0f}s｜{(r.stdout.strip().splitlines()[-1][:200] if r.stdout.strip() else '')}", flush=True)

def 比_卡3120(a, b):
    A, Bq = (json.loads(Path(p).read_text(encoding='utf-8')) for p in (a, b))
    ra, rb = (A['結果'], Bq['結果'])
    if set(ra) != set(rb):
        raise SystemExit('兩臂題號不齊')
    鍵 = lambda v: (v['判'], str(v['值']), {k: (x['status'], str(x['value'])) for k, x in v['讀'].items()})
    diff = [{'題': k, '前': {'判': ra[k]['判'], '值': ra[k]['值']}, '後': {'判': rb[k]['判'], '值': rb[k]['值']}, '標': ra[k]['標'], '前讀': ra[k]['讀'], '後讀': rb[k]['讀']} for k in ra if 鍵(ra[k]) != 鍵(rb[k])]
    return {'題數': len(ra), '前': dict(Counter((v['判'] for v in ra.values()))), '後': dict(Counter((v['判'] for v in rb.values()))), '逐題不一致': len(diff), '不一致題': diff, '收據': {'前': A['收據'], '後': Bq['收據']}}

def 比_955(a, b, 判分=True):
    ra, rb = (pickle.loads(Path(p).read_bytes()) for p in (a, b))
    if set(ra) != set(rb):
        raise SystemExit('兩臂題號不齊')
    lvs = ('嚴', '中', '收斂', '寬')
    out = {'題數': len(ra), '逐題不一致': {}, '不一致題': {}, '逐讀不一致': 0}
    for lv in lvs:
        d = [{'題': k, '前': (ra[k]['基準'][lv]['status'], ra[k]['基準'][lv].get('value')), '後': (rb[k]['基準'][lv]['status'], rb[k]['基準'][lv].get('value'))} for k in ra if (ra[k]['基準'][lv]['status'], str(ra[k]['基準'][lv].get('value'))) != (rb[k]['基準'][lv]['status'], str(rb[k]['基準'][lv].get('value')))]
        out['逐題不一致'][lv], out['不一致題'][lv] = (len(d), d[:200])
        out[f'答題數_{lv}'] = {'前': sum((ra[k]['基準'][lv]['status'] == 'ok' for k in ra)), '後': sum((rb[k]['基準'][lv]['status'] == 'ok' for k in rb))}
    讀差 = []
    for k in ra:
        for src in set(ra[k]['源']) | set(rb[k]['源']):
            for v in ('A', 'B'):
                x, y = ((r[k]['源'].get(src) or {}).get(v) for r in (ra, rb))
                kx, ky = ((z['status'], str(z.get('value'))) if z else None for z in (x, y))
                if kx != ky:
                    讀差.append({'題': k, '源': src, '讀': v, '前': kx, '後': ky, '前拒因': x and x.get('拒答原因'), '後拒因': y and y.get('拒答原因')})
    out['逐讀不一致'], out['不一致讀'] = (len(讀差), 讀差[:200])
    out['收據'] = {s: json.loads(Path(str(p) + '.收據.json').read_text(encoding='utf-8')) for s, p in (('前', a), ('後', b))}
    if 判分:
        sys.path.insert(0, str(資訊句))
        import 回歸差集 as D
        res = D.compare(a, b, ())
        out['判分差集'] = {lv: {'摘要': D.摘要(res, lv), '計數': res[lv]['計數'], '題': res[lv]['題']} for lv in lvs}
    return out

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    argv = sys.argv[1:]
    if argv[:1] == ['_工']:
        kind, out, cfg, bp = argv[1:5]
        {'卡3120': 工_卡3120, '955': 工_955}[kind](out, json.loads(cfg), None if bp == '-' else bp)
        return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('模式', choices=('卡3120', '955', '跑'))
    ap.add_argument('--前', default=None)
    ap.add_argument('--後', default=None)
    ap.add_argument('--設', default='')
    ap.add_argument('--出', help='放兩臂原始輸出的資料夾（預設系統暫存夾）')
    ap.add_argument('--存', help='比對結果另存 json')
    ap.add_argument('--程式腦', help='後臂改用這個檔的程式腦原始碼（前臂用主線工作區）')
    ap.add_argument('--不判分', action='store_true')
    ap.add_argument('--誰', default='(沒寫)')
    ap.add_argument('--快照', help='重現用：改用這份存好的整份團隊參數（先前結果旁的 *.參數快照.json），不讀共用 json')
    rest = []
    if '--' in argv:
        i = argv.index('--')
        argv, rest = (argv[:i], argv[i + 1:])
    a = ap.parse_args(argv)
    if a.模式 == '跑':
        if not rest:
            raise SystemExit('跑 模式要給腳本：… 跑 --設 "…" -- 腳本.py 參數')
        cfg = 解設定(a.設)
        from 積木架構 import 開關
        開關.凍結(json.loads(Path(a.快照).read_text(encoding='utf-8')) if a.快照 else None)
        print(f"參數快照 {開關.快照()['凍結SHA256'][:16]}（這個行程不再讀共用 json）", flush=True)
        B = None
        if cfg['積木']:
            sys.path.insert(0, str(資訊句))
            import 程式腦 as B
            print('注意：只有用 import 程式腦 的腳本吃得到合併層', flush=True)
        套用(cfg, B)
        import runpy
        sys.argv = rest
        sys.path.insert(0, str(Path(rest[0]).resolve().parent))
        runpy.run_path(rest[0], run_name='__main__')
        return
    if a.前 is None or a.後 is None:
        raise SystemExit('要給 --前 與 --後 兩臂的設定')
    前, 後 = (解設定(a.前), 解設定(a.後))
    outdir = Path(a.出) if a.出 else Path(tempfile.mkdtemp(prefix='積木回歸_'))
    outdir.mkdir(parents=True, exist_ok=True)
    ext = 'json' if a.模式 == '卡3120' else 'pkl'
    pa, pb = (outdir / f'前.{ext}', outdir / f'後.{ext}')
    from 積木架構 import 開關
    整份 = json.loads(Path(a.快照).read_text(encoding='utf-8')) if a.快照 else 開關.讀共用檔()
    快照檔 = outdir / '參數快照.json'
    快照檔.write_text(json.dumps(整份, ensure_ascii=False, indent=1), encoding='utf-8')
    指紋 = 開關.資料指紋(整份)
    前['快照檔'] = 後['快照檔'] = str(快照檔)
    with 大回歸鎖(a.誰):
        _跑臂(a.模式, pa, 前, None)
        _跑臂(a.模式, pb, 後, a.程式腦)
        res = 比_卡3120(pa, pb) if a.模式 == '卡3120' else 比_955(pa, pb, not a.不判分)
    裝 = {s: res['收據'][s].get('實際裝的插件') for s in ('前', '後')}
    print(f"實際裝的插件：前 {裝['前']}｜後 {裝['後']}", flush=True)
    for s in ('前', '後'):
        預 = res['收據'][s].get('預期插件')
        if 預 is not None and 預 != 裝[s]:
            raise SystemExit(f'{s}臂 預期插件 {預}，實際裝了 {裝[s]}：覆蓋沒生效，這次比對作廢')
    兩 = {s: res['收據'][s]['參數快照'] for s in ('前', '後')}
    if not all((v and v['凍結SHA256'] == 指紋 for v in 兩.values())):
        raise SystemExit('參數快照沒生效：兩臂凍結的指紋和主行程拍的不同')
    名 = sorted(set(兩['前']['生效值']) | set(兩['後']['生效值']))
    差 = {k: [兩['前']['生效值'].get(k), 兩['後']['生效值'].get(k)] for k in 名 if 兩['前']['生效值'].get(k) != 兩['後']['生效值'].get(k)}
    res = {'模式': a.模式, '前設定': a.前, '後設定': a.後, '後臂程式腦': a.程式腦 or '主線工作區', '誰': a.誰, '參數': {'凍結SHA256': 指紋, '來源': a.快照 or '共用 團隊參數.json（開跑時拍一次）', '兩臂生效值不同的參數（前,後）': 差, '說明': '兩臂釘在同一份整份快照；每臂的完整生效值在 收據.前／後.參數快照.生效值。重現：--快照 <存檔>.參數快照.json'}, **res}
    if a.存:
        Path(a.存).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
        Path(a.存 + '.參數快照.json').write_text(json.dumps(整份, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'參數快照 {指紋[:16]}｜兩臂生效值不同的參數（前,後）：{差}')
    if a.模式 == '卡3120':
        print(f"卡3120：{res['題數']} 題｜前 {res['前']}｜後 {res['後']}｜逐題不一致 {res['逐題不一致']}")
        for d in res['不一致題'][:20]:
            print('  ', d['題'], d['前'], '→', d['後'], '標', d['標'])
    else:
        print(f"955：{res['題數']} 題｜逐題不一致（嚴／中／收斂／寬）{res['逐題不一致']}｜逐讀不一致 {res['逐讀不一致']}")
        for lv, v in (res.get('判分差集') or {}).items():
            print('  ', v['摘要'])
        for d in res['不一致讀'][:20]:
            print('  ', d)
    print('原始輸出：', outdir)
if __name__ == '__main__':
    main()
