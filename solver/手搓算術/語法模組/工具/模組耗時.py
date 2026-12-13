# -*- coding: utf-8 -*-
import collections
import cProfile
import json
import os
import pstats
import subprocess
import sys
import time
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _參(a, 名, 預設=None):
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預設

def main(a):
    數, 種子, 池 = (int(_參(a, '--數', 60)), _參(a, '--種子', '1212'), _參(a, '--池', 'GPT,GSM'))
    開 = {}
    if '--開關' in a:
        for x in a[a.index('--開關') + 1:]:
            if x.startswith('--'):
                break
            k, _, v = x.partition('=')
            開[k] = v
    出檔 = os.path.join(os.environ.get('TEMP', MOD), f'模組耗時_抽_{種子}.jsonl')
    subprocess.run([sys.executable, '-B', '-X', 'utf8', os.path.join(MOD, '工具', '抽樣.py'), '抽', '--數', str(數), '--種子', 種子, '--池', 池, '--出', 出檔], check=True, capture_output=True)
    題們 = [json.loads(l) for l in open(出檔, encoding='utf-8') if l.strip()]
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', **開})
    sys.path.insert(0, MOD)
    os.chdir(MOD)
    import 引擎
    自身 = collections.Counter()
    出現 = collections.defaultdict(set)
    每題 = []
    for t in 題們:
        pr = cProfile.Profile()
        s = time.perf_counter()
        pr.enable()
        try:
            引擎.解(t['文'])
        except Exception:
            pass
        pr.disable()
        每題.append((time.perf_counter() - s, t['k']))
        st = pstats.Stats(pr)
        是我 = lambda f: '語法模組' in f[0] or f[0].startswith(MOD)
        備 = {}
        未知 = {'（標準庫／內建，找不到專案呼叫者）': 1.0}

        def 歸(f, 深=0, 路=()):
            if 是我(f):
                return {os.path.basename(f[0]): 1.0}
            if f in 備:
                return 備[f]
            if 深 > 6 or f in 路 or f not in st.stats:
                return 未知
            呼們 = st.stats[f][4]
            總 = sum((v[1] for v in 呼們.values()))
            if not 呼們 or 總 == 0:
                備[f] = 未知
                return 未知
            out = collections.Counter()
            for 呼, v in 呼們.items():
                for m, r in 歸(呼, 深 + 1, 路 + (f,)).items():
                    out[m] += r * v[1] / 總
            備[f] = dict(out)
            return 備[f]
        for f, (_cc, _nc, tt, _ct, _cs) in st.stats.items():
            for 名, r in 歸(f).items():
                自身[名] += tt * r
                出現[名].add(t['k'])
    總 = sum((x for x, _ in 每題)) or 1
    秒們 = sorted((x for x, _ in 每題))
    p = lambda q: 秒們[min(len(秒們) - 1, int(q * len(秒們)))]
    行們 = [f"# 模組耗時（{time.strftime('%m-%d %H:%M')}，{len(題們)} 題，池 {池}，種子 {種子}，開關 {開 or '預設'}）", f'每題秒數：平均 {總 / len(每題):.2f}、p50 {p(0.5):.2f}、p90 {p(0.9):.2f}、最大 {秒們[-1]:.2f}（總 {總:.1f}s）', '', '| 模組 | 自身秒數 | 佔比 | 每題平均 ms | 出現題數 |', '|---|---|---|---|---|']
    for 名, s in 自身.most_common(int(_參(a, '--前', 20))):
        行們.append(f'| {名} | {s:.2f} | {s / 總:.0%} | {s / len(題們) * 1000:.0f} | {len(出現[名])} |')
    行們 += ['', '最慢 5 題（題號）：' + '、'.join((f'{k} {x:.1f}s' for x, k in sorted(每題, reverse=True)[:5]))]
    文 = '\n'.join(行們)
    print(文)
    if _參(a, '--出'):
        open(_參(a, '--出'), 'w', encoding='utf-8').write(文 + '\n')
if __name__ == '__main__':
    main(sys.argv[1:])
