# -*- coding: utf-8 -*-
import collections
import contextlib
import io
import json
import os
import random
import re
import sys
import time
import types
from pathlib import Path
本 = Path(__file__).resolve().parent.parent

def 進樹(M):
    os.chdir(M)
    sys.path[:0] = [str(M), str(M / '工具'), str(M.parents[1] / '團隊系統')]

def 收題(出, 補='600'):
    進樹(本)
    out = []
    for f in [本 / '分層' / f'{x}.txt' for x in ('已知錯答_1223', '使用者組合_1223_GPT第三批', '使用者泛化_1223_GPT第二批', '使用者回歸_1223_0046')]:
        題 = []
        for 行 in open(f, encoding='utf-8-sig'):
            if (m := re.match('\\s*Answer:\\s*(.*)', 行)):
                out.append({'檔': f.stem, '號': f"{f.stem}-{sum((o['檔'] == f.stem for o in out)) + 1}", '題': '\n'.join(題).strip(), '標': m[1].strip()})
                題 = []
            elif (行.strip() or 題) and (not 行.startswith('#')):
                題.append(行.rstrip('\n'))
    import ZeroGPU變形 as Y
    階 = Path(Y.M) / '英文階梯'
    尺 = [json.load(open(階 / f, encoding='utf-8')) for f in ('隨機池.json', '隨機池二.json')]
    驗 = {x for d in 尺 for x in d.get('驗收', [])}
    開 = {x for d in 尺 for x in d['開發']} - 驗
    池 = [s for s in Y.載種子池() if s['種子'] in 開]
    random.seed(456)
    out += [{'檔': '開發', '號': str(s['種子']), '題': s['題'], '標': s['答']} for s in random.sample(池, min(int(補), len(池)))]
    json.dump(out, open(出, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('收', len(out), dict(collections.Counter((o['檔'] for o in out))))

def 跑(題檔, 出檔, 樹=None):
    題們 = json.load(open(題檔, encoding='utf-8'))
    出 = open(出檔, 'w', encoding='utf-8')
    M = Path(樹) / '專案/手搓算術/語法模組' if 樹 else 本
    進樹(M)
    import 指揮前置 as Z
    if Path(Z.__file__).resolve().parent != M.resolve():
        sys.exit(f'載到別棵樹：{Z.__file__}')
    with contextlib.redirect_stdout(io.StringIO()):
        Z.事實表答(題們[0]['題'])
    總 = 0.0
    for i, t in enumerate(題們):
        t0 = time.perf_counter()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                r = Z.事實表答(t['題'])
        except Exception as e:
            r = {'判': '爆', '因': f'{type(e).__name__}: {e}'}
        秒 = time.perf_counter() - t0
        總 += 秒
        出.write(json.dumps({'號': f"{t['檔']}|{t['號']}", '秒': 秒, 'r': r, '末路': list(Z.末路), '末各源': list(Z.末各源), '末缺數源': list(Z.末缺數源)}, ensure_ascii=False, sort_keys=True, default=str) + '\n')
    出.close()
    print(M, '跑完', len(題們), f'平均 {總 / len(題們):.4f} 秒/題')

def 判(r, 標):
    import 跑檔
    標 = re.sub('(?<=\\d) +[A-Za-z][\\w/ .]*$', '', str(標).strip())
    if r['判'] != '答':
        return '對' if str(標).strip() == '拒' and r['判'] == '拒' else r['判']
    return '對' if str(標).strip() != '拒' and 跑檔._同(r['答'], 標) else '錯'

def 比(題檔, 前檔, 後檔):
    題 = json.load(open(題檔, encoding='utf-8'))
    前, 後 = ([json.loads(l) for l in open(p, encoding='utf-8')] for p in (前檔, 後檔))
    進樹(本)
    差, 變, 總 = (collections.Counter(), collections.defaultdict(list), {'前': collections.Counter(), '後': collections.Counter()})
    for a, b, t in zip(前, 後, 題, strict=True):
        assert a['號'] == b['號']
        for k in {k for k in set(a['r']) | set(b['r']) if a['r'].get(k) != b['r'].get(k)} | {k for k in ('末路', '末各源', '末缺數源') if a[k] != b[k]}:
            差[k] += 1
        x, y = (判(a['r'], t['標']), 判(b['r'], t['標']))
        總['前'][x] += 1
        總['後'][y] += 1
        if x != y or a['r'].get('答') != b['r'].get('答'):
            變[f'{x}→{y}'].append((a['號'], t['標'], a['r'], b['r'], t['題']))
    print('比了', len(題), '題；回傳欄有差', dict(差) or 0)
    for 名, 果 in (('前', 前), ('後', 後)):
        print(名, dict(總[名]), '平均', round(sum((x['秒'] for x in 果)) / len(果), 4), '秒/題')
    for k, v in 變.items():
        print('──', k, len(v), '題')
        for 號, 標, a, b, q in v:
            print(f"  {號}｜標 {標}｜前 {a.get('答')}（{a.get('答者')}）→ 後 {b.get('答')}（{b.get('答者') or str(b.get('因'))[:160]}）\n     {q[:260]!r}")

def 亂配(題檔, 前檔, 舊檔):
    題 = [t['題'] for t in json.load(open(題檔, encoding='utf-8'))]
    果 = [json.loads(l)['r'] for l in open(前檔, encoding='utf-8')]
    碼 = Path(舊檔).read_text(encoding='utf-8')
    進樹(本)
    舊 = types.ModuleType('舊指揮前置')
    舊.__file__ = str(本 / '指揮前置.py')
    exec(compile(碼, 舊.__file__, 'exec'), 舊.__dict__)
    import 指揮前置 as 新
    有表 = [i for i, r in enumerate(果) if r.get('表')]
    random.seed(5)
    數, 差 = (collections.Counter(), collections.Counter())

    def 試(f, *a):
        try:
            return f(*a)
        except Exception as e:
            return f'爆 {type(e).__name__}: {e}'

    def 對(名, *a):
        x, y = (試(getattr(舊, 名), *a), 試(getattr(新, 名), *a))
        數[名] += 1
        if repr(x) != repr(y):
            差[名] += 1
            if 差[名] <= 3:
                print('差', 名, [str(z)[:200] for z in a], '\n  舊', str(x)[:300], '\n  新', str(y)[:300])
    for i, q in list(enumerate(題))[::4]:
        for j in [i] + random.sample(有表, min(4, len(有表))):
            r = dict(果[j], 判='答', 答=果[j].get('答') or 7)
            表 = r.get('表') or ''
            對('_不及物沒消費', q, r)
            對('問句沒用到', q, 表)
            對('出口沒消費的數', q, [表])
            對('出口沒讀的句', q, [表], set())
            對('人數當物量', q, 表)
            對('回退全消費', q, dict(r))
            對('雙答排序', q, dict(r))
        for 名 in ('_模糊量', '_混類事件', '_整箱移出', '_跨日時刻', '_容量未知容器', '_不定持有', '_缺量並列', '_合作完工守門', '一句題', '題面正規化'):
            對(名, q)
    print('比了', dict(數), '\n有差', dict(差) or 0)
if __name__ == '__main__':
    {'收題': 收題, '跑': 跑, '比': 比, '亂配': 亂配}[sys.argv[1]](*(os.path.abspath(x) if re.search('\\.(json|jsonl|py)$', x) else x for x in sys.argv[2:]))
