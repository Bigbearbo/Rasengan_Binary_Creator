# -*- coding: utf-8 -*-
import collections, json, re, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / '資訊句')]
from 分層 import 快驗 as Q
結果檔 = HERE / '全卡補驗_結果.json'
排程 = '__internal__/記憶體排程.py'

def 待驗():
    if not Q.待驗檔.exists():
        return []
    return [json.loads(l) for l in Q.待驗檔.read_text(encoding='utf-8').splitlines() if l.strip()]

def 寫回(列們):
    Q.待驗檔.write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 列們)), encoding='utf-8')

def 閒(新鮮分=40):
    狀, 觀 = ('', None)
    try:
        for l in open('__internal__/使用者電腦狀態.md', encoding='utf-8'):
            if l.startswith('- 狀態：'):
                狀 = l
            elif l.startswith('- 觀測時間：'):
                觀 = l.split('：', 1)[1].strip()[:19]
    except OSError:
        return False
    if 觀:
        try:
            if time.time() - time.mktime(time.strptime(觀, '%Y-%m-%dT%H:%M:%S')) > 新鮮分 * 60:
                return False
        except ValueError:
            return False
    return '閒置' in 狀

def 可跑():
    h = int(time.strftime('%H'))
    if h < 7:
        return (True, '00～07 點')
    if 閒():
        return (True, '使用者閒置')
    return (False, '使用者在用電腦（或狀態檔過期）、也不是 00～07 點')
等閒鎖 = HERE / '全卡補驗_等閒.pid'
等閒記 = HERE / '全卡補驗_等閒.log'

def _活著(pid):
    r = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True, errors='replace')
    return str(pid) in (r.stdout or '')

def 等閒中():
    try:
        pid = int(等閒鎖.read_text(encoding='utf-8').split()[0])
    except (OSError, ValueError, IndexError):
        return None
    return pid if _活著(pid) else None

def 等閒(每分=5, 最多時=20):
    舊 = 等閒中()
    if 舊:
        print(f'已有 全卡補驗 等閒 在等（pid {舊}），不重開')
        return
    等閒鎖.write_text(f"{__import__('os').getpid()} {time.strftime('%Y-%m-%d %H:%M')}", encoding='utf-8')
    try:
        到 = time.time() + 最多時 * 3600
        while time.time() < 到:
            if not [x for x in 待驗() if x.get('狀態') == '待驗' and x.get('commit') and x.get('基準')]:
                print(time.strftime('%H:%M'), '沒有待驗，結束', flush=True)
                return
            ok, 因 = 可跑()
            if ok:
                print(time.strftime('%H:%M'), f'可以跑（{因}）→ 全卡補驗', flush=True)
                跑()
                return
            time.sleep(每分 * 60)
        print(time.strftime('%H:%M'), f'等了 {最多時} 小時都沒閒置，結束（下一批 實驗小助手 會再開）', flush=True)
    finally:
        try:
            if 等閒鎖.read_text(encoding='utf-8').split()[0] == str(__import__('os').getpid()):
                等閒鎖.unlink()
        except OSError:
            pass

def 背景等閒():
    舊 = 等閒中()
    if 舊:
        return f'已有 等閒 在等（pid {舊}）'
    import os
    旗 = 134217728 | 512
    cmd = [sys.executable, '-B', '-X', 'utf8', str(HERE / '全卡補驗.py'), '等閒']
    out = open(等閒記, 'a', encoding='utf-8')
    for 加 in (16777216, 0):
        try:
            p = subprocess.Popen(cmd, cwd=str(HERE.parent), stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=旗 | 加, close_fds=True)
            return f'已開 全卡補驗 等閒（pid {p.pid}；紀錄 {等閒記.name}）'
        except OSError:
            continue
    return '等閒 開不起來'

def _保留總數(臂結果檔, 開=None):
    d = json.loads(Path(臂結果檔).read_text(encoding='utf-8'))
    欄 = d['結果'][Q._主欄(d['結果'])]
    開 = set(Q.開發題()) if 開 is None else 開
    c = collections.Counter(欄['統計'])
    逐 = 欄['逐題（不含批次2）']
    缺 = 開 - set(逐)
    if 缺:
        raise ValueError(f'開發題 {len(缺)} 題沒有逐題列（例 {sorted(缺)[:3]}），保留總數會混進開發題 → 不寫帳')
    if sum(c.values()) < len(逐):
        raise ValueError(f'統計筆數 {sum(c.values())} 少於逐題 {len(逐)} 列 → 不寫帳')
    for k, v in 逐.items():
        if k in 開:
            c[v['判']] -= 1
    if any((n < 0 for n in c.values())):
        raise ValueError(f'保留總數算出負數（統計與逐題對不上）：{dict(c)}')
    return {k: n for k, n in c.items() if n}

def _彙總(A, B, fa, fb, 開, ma=None, mb=None):
    A = {k: v for k, v in A.items() if k in 開}
    B = {k: v for k, v in B.items() if k in 開}
    轉, 例 = Q.比(A, B)
    return ({'開發': {'基': dict(collections.Counter((v['判'] for v in A.values()))), '終': dict(collections.Counter((v['判'] for v in B.values()))), '變動': 轉, '例': 例}, '保留（只報總數）': {'基': _保留總數(fa, 開), '終': _保留總數(fb, 開)}, '峰值MB': [ma, mb]}, B)

def 彙總自檢():
    import tempfile
    k開 = next(iter(Q.開發題()))
    開 = {k開}
    逐 = {k開: {'判': '對', '值': 1}, 'X14自檢-保留題': {'判': '拒', '值': None}}
    合 = {'結果': {'主鏈': {'統計': {'對': 1, '拒': 2}, '各批': {}, '逐題（不含批次2）': 逐}}}
    with tempfile.TemporaryDirectory(prefix='全卡補驗自檢_') as t:
        f = Path(t) / 'result_自檢.json'
        f.write_text(json.dumps(合, ensure_ascii=False), encoding='utf-8')
        try:
            r, _ = _彙總(逐, 逐, f, f, 開)
        except Exception as e:
            raise SystemExit(f'全卡補驗 彙總自檢失敗（不開兩臂）：{type(e).__name__}: {e}')
        缺 = {'結果': {'主鏈': {'統計': {'對': 1, '拒': 2}, '各批': {}, '逐題（不含批次2）': {'X14自檢-保留題': {'判': '拒', '值': None}}}}}
        f.write_text(json.dumps(缺, ensure_ascii=False), encoding='utf-8')
        try:
            _保留總數(f, 開)
            raise SystemExit('全卡補驗 彙總自檢：開發題缺逐題列沒被擋（不開兩臂）')
        except ValueError:
            pass
    if r['保留（只報總數）']['基'] != {'拒': 2} or r['開發']['基'] != {'對': 1} or r['開發']['變動']:
        raise SystemExit(f'全卡補驗 彙總自檢結果不對（不開兩臂）：{r}')
    return True

def 全卡一路(基, 終, 路, 旗=()):
    夾 = Path(__import__('tempfile').mkdtemp(prefix='全卡補驗_'))
    argv = Q.路們[路] + list(旗) + [f'--標籤=全卡補驗{路}']
    pa, oa = Q.開臂(f'基{路}', 基, None, None, argv, 夾)
    pb, ob = Q.開臂(f'終{路}', 終, None, None, argv, 夾)
    A, _, ma = Q.讀臂(pa, oa)
    B, _, mb = Q.讀臂(pb, ob)
    fa = max(oa.glob('result_*.json'), key=lambda q: q.stat().st_mtime)
    fb = max(ob.glob('result_*.json'), key=lambda q: q.stat().st_mtime)
    return _彙總(A, B, fa, fb, set(Q.開發題()), ma, mb)

def 找元凶(題們, 列們, 路, 旗=()):
    夾 = Path(__import__('tempfile').mkdtemp(prefix='全卡補驗找_'))
    argv = Q.路們[路] + list(旗) + [f'--標籤=找{路}']
    out = {}
    前 = None
    for x in 列們:
        p, o = Q.開臂(f"{x['commit']}{路}", x['commit'], None, 題們, argv, 夾)
        try:
            R, _, _ = Q.讀臂(p, o)
        except SystemExit as e:
            print(f"  找元凶：{x['commit']} 跑不起來，跳過（{str(e).strip().splitlines()[-1][:120]}）")
            continue
        for k in 題們:
            if k not in out and R.get(k, {}).get('判') == '錯':
                out[k] = x['commit']
        前 = x['commit']
    return out

def 跑(排程號=None, 強制=False):
    列們 = 待驗()
    待 = [x for x in 列們 if x.get('狀態') == '待驗' and x.get('commit') and x.get('基準')]
    手寫 = [x for x in 列們 if x.get('狀態') == '待驗' and (not x.get('commit'))]
    if 手寫:
        print(f"  另有 {len(手寫)} 筆手寫登記（沒有 commit／基準，例如 {手寫[0].get('誰', '?')}）不在自動補驗範圍，照它寫的 驗法 另跑")
    if not 待:
        print('沒有待驗')
        return
    建覆蓋 = '--不建覆蓋' not in sys.argv
    彙總自檢()
    ok, 因 = 可跑()
    if not 強制 and (not ok):
        raise SystemExit(因 + '；晚點再跑（或 `全卡補驗.py 等閒` 自動等）')
    if 排程號:
        subprocess.run([sys.executable, 排程, '開始', 排程號], capture_output=True)
    else:
        Q.排程('全卡補驗', '全卡補驗 待驗 commit（只問未知 兩路×兩臂）', 700, 25 if 建覆蓋 else 10)
    t0 = time.time()
    基, 終 = (待[0]['基準'], 待[-1]['commit'])
    報 = {'基準': 基, '終點': 終, 'commit們': [x['commit'] for x in 待], '時間': time.strftime('%Y-%m-%d %H:%M'), '路': {}, '元凶': {}, '鎖版': {'基': Q.git('rev-parse', 基).strip(), '終': Q.git('rev-parse', 終).strip(), '註': '臂量的是 commit，不含未提交' + ('' if not Q.git('status', '--porcelain', '--', '*.py').strip() else '（啟動時工作區有未提交的 .py）')}}
    旗 = sorted({f for x in 待 for f in x.get('旗', [])})
    報['旗'] = 旗
    try:
        for 路 in ('方言', '翻譯'):
            r, _ = 全卡一路(基, 終, 路, 旗)
            報['路'][路] = r
            新錯 = [k for t in ('對→錯', '拒→錯') for k in r['開發']['例'].get(t, [])]
            if r['開發']['變動'].get('對→錯', 0) + r['開發']['變動'].get('拒→錯', 0) > len(新錯):
                print(f'  {路}：新錯超過 5 題，只追前 5 題的元凶')
            if 新錯:
                報['元凶'][路] = 找元凶(新錯, 待, 路, 旗)
        if 建覆蓋:
            try:
                from 分層 import 細選 as XS
                報['覆蓋大檢'] = XS.大檢覆蓋(終)
            except (Exception, SystemExit) as e:
                報['覆蓋大檢'] = f'失敗：{type(e).__name__}: {str(e)[:150]}'
                print('  覆蓋大檢', 報['覆蓋大檢'], flush=True)
    finally:
        if 排程號:
            subprocess.run([sys.executable, 排程, '結束', 排程號], capture_output=True)
    報['秒'] = round(time.time() - t0, 1)
    壞 = {c for 路 in 報['元凶'].values() for c in 路.values()}
    for x in 列們:
        if x.get('狀態') == '待驗' and x.get('commit'):
            x['狀態'] = '全卡新錯' if x['commit'] in 壞 else '全卡通過'
            x['全卡補驗'] = 報['時間']
    寫回(列們)
    結果檔.write_text(json.dumps(報, ensure_ascii=False, indent=1), encoding='utf-8')
    for 路, r in 報['路'].items():
        print(f"{路}：開發 {r['開發']['基']} → {r['開發']['終']}\u3000變動 {r['開發']['變動'] or '無'}；保留（總數）{r['保留（只報總數）']['基']} → {r['保留（只報總數）']['終']}")
    for 路, m in 報['元凶'].items():
        for k, c in m.items():
            print(f'  {路} 新錯 {k} ← {c}')
    print(f"{len(待)} 個 commit；{('全部通過' if not 壞 else '有新錯：' + '、'.join(sorted(壞)))}；{報['秒']} 秒")
if __name__ == '__main__':
    a = sys.argv[1:]
    kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
    if a[:1] == ['看']:
        for x in 待驗():
            print(x.get('commit', '（手寫）'), x.get('狀態'), x.get('登記'), '基準', x.get('基準') or x.get('舊版REF'), '；'.join(x.get('注意', [])))
    elif a[:1] == ['申請']:
        不建 = '--不建覆蓋' in a
        命令 = f"python -B -X utf8 {HERE / '全卡補驗.py'} 跑" + (' --不建覆蓋' if 不建 else '')
        r = subprocess.run([sys.executable, '-X', 'utf8', 排程, '申請', '--who', '全卡補驗', '--what', '全卡補驗 待驗 commit（只問未知 兩路×兩臂）', '--mem', '700', '--min', '10' if 不建 else '25', '--cmd', 命令], capture_output=True, text=True, encoding='utf-8', errors='replace')
        print((r.stdout or '').strip() or (r.stderr or '').strip())
    elif a[:1] == ['跑']:
        跑(kv.get('--排程'), '--強制' in a)
    elif a[:1] == ['等閒']:
        等閒(float(kv.get('--每', 5)), float(kv.get('--最多', 20)))
    elif a[:1] == ['背景等閒']:
        print(背景等閒())
    elif a[:1] == ['可跑']:
        print(*可跑(), '；等閒中 pid', 等閒中())
    else:
        print(__doc__)
