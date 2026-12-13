# -*- coding: utf-8 -*-
import collections
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.dirname(HERE)
團隊 = '__internal__/團隊系統'
sys.path[:0] = [G, 團隊]
誰 = os.environ.get('S線身分', 'Claude子代理-S線第七任')

def _鎖():
    import 鎖版跑
    if not os.environ.get('鎖版跑'):
        我的 = [os.path.join(HERE, f) for f in os.listdir(HERE) if f.endswith('.py')]
        舊 = [p for p in os.environ.get('鎖版磁碟', '').split(os.pathsep) if p.strip()]
        os.environ['鎖版磁碟'] = os.pathsep.join(舊 + 我的)
    鎖版跑.自動鎖(__file__)
    return 鎖版跑.版資訊(__file__)

def _鎖版源(p):
    版 = os.environ.get('鎖版跑')
    if not 版:
        return open(p, encoding='utf-8').read()
    import subprocess
    d = os.path.dirname(os.path.abspath(p))
    根 = subprocess.run(['git', '-C', d, 'rev-parse', '--show-toplevel'], capture_output=True).stdout.decode('utf-8').strip()
    rel = os.path.relpath(os.path.abspath(p), 根).replace(os.sep, '/')
    r = subprocess.run(['git', '-C', 根, 'show', f'{版}:{rel}'], capture_output=True)
    if r.returncode:
        raise SystemExit(f'鎖版 {版[:8]} 沒有 {rel}')
    return r.stdout.decode('utf-8')

def 主鏈(題們, 方言):
    量 = os.path.join(G, '分層', '量_正版卡全部.py')
    s = _鎖版源(量)
    s, n1 = re.subn('\\n(\\s+)R\\[x\\["題號"\\]\\] = x', lambda m: '\n' + m.group(1) + "if x['題號'] not in __快驗題: continue\n" + m.group(1) + 'R[x["題號"]] = x', s, count=1)
    s, n2 = re.subn('\\((?:Path\\(__file__\\)\\.resolve\\(\\)\\.parent|_出夾\\(\\)) / \\("result_', '(Path(__快驗出) / ("result_', s)
    s, n3 = re.subn('\\ndef 跑\\(f, x, 欄, 名\\):(\\r?\\n)', lambda m: '\ndef 跑(f, x, 欄, 名):' + m.group(1) + "    __import__('說式').原卡 = tuple(map(str, x['卡']))" + m.group(1), s, count=1)
    if n1 != 1 or n2 != 1 or (n3 != 1 and "說式').原卡" not in s and ('說式.原卡' not in s)):
        raise SystemExit(f'量檔改不動（濾題 {n1}、出檔 {n2}、原卡 {n3}）')
    g = os.path.normcase(os.path.abspath(G))
    for k, m in list(sys.modules.items()):
        f = getattr(m, '__file__', None) or ''
        if f and os.path.normcase(os.path.abspath(f)).startswith(g + os.sep) and (not k.startswith('說式')):
            del sys.modules[k]
    sys.modules.pop('分層', None)
    出 = tempfile.mkdtemp(prefix='說式影子_')
    舊argv, 舊cwd, 舊path = (sys.argv, os.getcwd(), list(sys.path))
    卡檔旗 = ['--卡檔=' + os.path.abspath(a.split('=', 1)[1]) for a in 舊argv if a.startswith('--卡檔=')]
    ns = {'__name__': '__main__', '__file__': 量, '__快驗題': set(題們), '__快驗出': 出}
    try:
        os.chdir(G)
        sys.argv = [量, '--只問未知'] + (['--方言'] if 方言 else []) + (['--算式卡'] if '--算式卡' in 舊argv else []) + 卡檔旗
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            exec(compile(s, 量, 'exec'), ns)
    finally:
        sys.argv = 舊argv
        os.chdir(舊cwd)
        sys.path[:] = 舊path
        shutil.rmtree(出, ignore_errors=True)
        import 說式
        說式.原卡 = None
    out = ns['out']
    主欄 = [k for k in out if not k.endswith('（拆不了另報）')][-1]
    res = dict(out[主欄])
    for k, r in out.get(主欄 + '（拆不了另報）', {}).items():
        res[k] = dict(r, 拆不了=True)
    return (主欄, res)

def 塊名(r):
    d = str(r.get('依據') or '')
    m = re.match('([^\\s（：:，,；]{2,12})（暫解', d)
    名 = m.group(1) if m else r.get('積木') or '全功能'
    if r.get('展開後積木'):
        名 += '→' + str(r['展開後積木'])
    return 名

def 比(r):
    from 說式 import 式 as S
    式字 = r.get('式')
    if not isinstance(式字, str) or not 式字.strip():
        return ('沒有式', None)
    try:
        樹 = S.讀式(式字)
    except S.沒有詞 as e:
        return ('沒有詞', str(e))
    except S.解析不了 as e:
        return ('解析不了', str(e))
    v = S.跑(樹)
    if v['判'] != 'ANS':
        return ('VM拒', v['值'])
    try:
        same = F(v['值']) == F(str(r.get('value')).replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return ('不一致', f"value 不是數：{r.get('value')}")
    return ('一致' if same else '不一致', {'VM': v['值'], '積木': r.get('value'), '步': v['步'], '樹': S.樹字(樹), 'VM種': v['VM']})

def 重比():
    p = os.path.join(HERE, '影子_結果.json')
    總 = json.load(open(p, encoding='utf-8'))
    for 路, R in 總['路'].items():
        計, 塊, 因, 例 = (collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter(), collections.defaultdict(list))
        for k, x in R['逐題'].items():
            類, 細 = 比({'式': x['式'], 'value': x['value']})
            x['類'], x['樹'] = (類, 細.get('樹') if isinstance(細, dict) else None)
            計[類] += 1
            塊[x['塊']][類] += 1
            if 類 in ('解析不了', '沒有詞', 'VM拒'):
                因[re.sub('[0-9./]+', 'N', str(細))[:40]] += 1
            if len(例[類]) < 5:
                例[類].append({'題': k, '塊': x['塊'], '式': x['式'][:160], '細': 細})
        R.update({'三數': {'一致': 計['一致'], '不一致': 計['不一致'], '解析不了': 計['解析不了'] + 計['沒有詞'] + 計['沒有式']}, '細': dict(計), '逐塊': {b: dict(c) for b, c in sorted(塊.items(), key=lambda z: -sum(z[1].values()))}, '解析不了原因': dict(因.most_common(20)), '例': dict(例)})
        print(路, '答出', sum(計.values()), dict(計))
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(總, f, ensure_ascii=False, indent=1)

def main():
    if '--只重比' in sys.argv:
        return 重比()
    資 = _鎖()
    a = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in sys.argv[1:] if '=' in x}
    路們 = a.get('--路', '方言,翻譯').split(',')
    if '--不排程' not in sys.argv:
        from 排程守門 import 守門
        守門(誰, '說式影子掃（主鏈開發卡 ' + '＋'.join(路們) + '，式→VM 比 value）', mb=700, 分=8, 重=True)
    import 取題 as T
    題們 = [k for k in T._表() if not T.是保留(k)]
    print(f"版 {str(資['commit'])[:8]}（{('鎖版' if 資['鎖版'] else '沒鎖版')}）；開發題 {len(題們)}", flush=True)
    總 = {'版': 資, '路': {}}
    for 路 in 路們:
        主欄, res = 主鏈(題們, 路 == '方言')
        計 = collections.Counter()
        塊 = collections.defaultdict(collections.Counter)
        因 = collections.Counter()
        例 = collections.defaultdict(list)
        逐 = {}
        for k in sorted(res, key=lambda s: int(s.split('-')[-1]) if s.split('-')[-1].isdigit() else 0):
            r = res[k]
            if r.get('status') != 'ok':
                continue
            類, 細 = 比(r)
            名 = 塊名(r)
            計[類] += 1
            塊[名][類] += 1
            if 類 in ('解析不了', '沒有詞', 'VM拒'):
                因[re.sub('[0-9./]+', 'N', str(細))[:40]] += 1
            if len(例[類]) < 5:
                例[類].append({'題': k, '塊': 名, '式': str(r.get('式'))[:160], '細': 細})
            逐[k] = {'塊': 名, '類': 類, '式': str(r.get('式'))[:300], 'value': r.get('value'), '樹': 細.get('樹') if isinstance(細, dict) else None, '說式': r.get('說式'), 'VM答': bool(r.get('說'))}
        總['路'][路] = {'主欄': 主欄, '答出': sum(計.values()), '三數': {'一致': 計['一致'], '不一致': 計['不一致'], '解析不了': 計['解析不了'] + 計['沒有詞'] + 計['沒有式']}, '細': dict(計), '逐塊': {b: dict(c) for b, c in sorted(塊.items(), key=lambda x: -sum(x[1].values()))}, '解析不了原因': dict(因.most_common(20)), '例': dict(例), '逐題': 逐}
        進 = collections.Counter((塊名(r) for r in res.values() if r.get('status') == 'ok' and r.get('說')))
        總['路'][路]['VM答'] = {'題數': sum(進.values()), '答出': sum(計.values()), '逐塊': dict(進.most_common()), '未說': dict(collections.Counter((str(r.get('說式'))[:40] for r in res.values() if r.get('status') == 'ok' and r.get('說式') and (not r.get('說')))))}
        洗 = sorted(((k, 塊名(r), str(r.get('說式'))) for k, r in res.items() if r.get('status') == 'ok' and any((w in str(r.get('說式') or '') for w in ('洗白', '推出來的')))))
        總['路'][路]['洗白'] = 洗
        print(路, '答出', sum(計.values()), dict(計), '｜VM 答', sum(進.values()), dict(進.most_common()), flush=True)
        print(路, '洗白（擋成未說）', len(洗), 洗[:20], flush=True)
        if '--兩臂' in sys.argv:
            import 說式
            說式.開 = False
            try:
                _, res2 = 主鏈(題們, 路 == '方言')
            finally:
                說式.開 = True
            差 = [(k, res[k].get('status'), res[k].get('value'), res2.get(k, {}).get('status'), res2.get(k, {}).get('value')) for k in res if (res[k].get('status'), res[k].get('value')) != (res2.get(k, {}).get('status'), res2.get(k, {}).get('value'))]
            總['路'][路]['兩臂差'] = 差
            print(路, '兩臂 格', len(res), '差', len(差), 差[:10], flush=True)
    with open(os.path.join(HERE, '影子_結果.json'), 'w', encoding='utf-8') as f:
        json.dump(總, f, ensure_ascii=False, indent=1)
if __name__ == '__main__':
    main()
