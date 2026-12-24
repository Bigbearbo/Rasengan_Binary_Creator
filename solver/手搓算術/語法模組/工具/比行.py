# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
_不比 = ('疑', '不懂', '沒用', '沒乘', '乘', '除')

def 倒(題檔: str, 幾題: int, 出檔: str) -> None:
    sys.path.insert(0, os.getcwd())
    import 螺旋語 as 語
    import 題文正規
    from 概念 import 傳行
    出 = []
    for 題 in _題們(題檔)[:幾題 or None]:
        句們 = [s for s in 題文正規.切句(題) if not s.endswith('?')]
        try:
            桌 = 傳行.傳(句們)
        except Exception as e:
            出.append({'句': 句們, '行': [], '當': f'{type(e).__name__} {str(e)[:80]}'})
            continue
        名 = [{d['號']: d['原字'] for 種 in ('詞', '代', '動', '字') for d in 語.取欄(行們, 種)} for 行們 in 桌.基本]
        行 = []
        for 誰, k, r in 桌.行:
            k, 種 = (傳行._在哪句(k, r), 傳行._種(r))
            這 = 名[k - 1] if 0 < k <= len(名) else {}
            換 = lambda w, 這=這: re.sub('[一-龥]+\\d+(?:@(\\d+))?', lambda m: (名[int(m[1]) - 1] if m[1] and int(m[1]) <= len(名) else 這).get(m[0].split('@')[0], m[0]), str(w))
            行.append([k, 種, {格: 換(w) for 格, w in 傳行._格(r).items() if 格 != '寫的'}])
        出.append({'句': 句們, '行': 行, '疑': [len(語.取欄(x, '疑')) for x in 桌.基本]})
    Path(出檔).write_text(json.dumps(出, ensure_ascii=False), encoding='utf-8')

def _題們(檔: str) -> list:
    出 = []
    for l in Path(檔).read_text(encoding='utf-8').splitlines():
        if l.strip():
            題 = l.split('\t', 1)[-1]
            出.append(題.rpartition('|')[0] or 題)
    return 出

def _數(格: dict) -> str:
    return next((f'{g}{格[g]}' for g in ('數位',) if 格.get(g)), '') or next((格[g] for g in ('值', '元', '差') if 格.get(g)), '')

def 比(舊: list, 新: list) -> tuple:
    計, 例 = (Counter(), defaultdict(list))
    for 甲, 乙 in zip(舊, 新):
        計['題'] += 1
        計['換版後當掉'] += bool(乙.get('當')) and (not 甲.get('當'))
        計['換版前當掉'] += bool(甲.get('當')) and (not 乙.get('當'))
        if 甲['句'] != 乙['句'] or 甲.get('當') or 乙.get('當'):
            計['沒比（當掉或切句不同）'] += 1
            continue
        for k, 種 in sorted({(r[0], r[1]) for r in 甲['行'] + 乙['行']}):
            if 種 in _不比:
                continue
            a, b = [[r[2] for r in x['行'] if r[:2] == [k, 種]] for x in (甲, 乙)]
            共 = set.intersection(*(set(d) for d in a + b))
            句 = 甲['句'][k - 1] if 0 < k <= len(甲['句']) else ' '.join(甲['句'])
            疑多 = 0 < k <= len(甲['疑']) and 乙['疑'][k - 1] > 甲['疑'][k - 1]
            for d in list(a):
                if (同 := next((e for e in b if all((e[g] == d[g] for g in 共))), None)):
                    (a.remove(d), b.remove(同))
                    計['一樣'] += 1
            for d in list(a):
                if (e := next((e for e in b if _數(e) and _數(e) == _數(d)), None)):
                    (a.remove(d), b.remove(e))
                    例[種, '改了'].append((句, d, e, sorted((g for g in 共 if d[g] != e[g])), 疑多))
            for d in a:
                例[種, '沒了'].append((句, d, None, [], 疑多))
            for d in b:
                例[種, '多了'].append((句, None, d, [], 疑多))
    return (計, 例)

def _跑(模組: str, 題檔: str, 幾題: int, 出: str):
    根 = Path(模組).resolve()
    環 = {**os.environ, 'PYTHONPATH': os.pathsep.join([str(根), str(根.parents[1] / '團隊系統')]), 'PYTHONDONTWRITEBYTECODE': '1'}
    藏 = {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {}
    return subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), '倒', str(Path(題檔).resolve()), str(幾題), 出], cwd=根, env=環, stderr=subprocess.PIPE, **藏)

def _短(d) -> str:
    return '—' if d is None else '｜'.join((f'{g}={w}' for g, w in d.items() if w))

def main(參: list) -> int:
    if 參[:1] == ['倒']:
        倒(參[1], int(參[2]), 參[3])
        return 0
    取 = lambda 名, 預: 參[參.index(名) + 1] if 名 in 參 else 預
    位 = [x for i, x in enumerate(參) if not x.startswith('--') and (i == 0 or not 參[i - 1].startswith('--'))]
    if len(位) < 3:
        print(__doc__)
        return 2
    幾題, 列, 只 = (int(位[3]) if len(位) > 3 else 300, int(取('--列', '6')), set(取('--只', '').split(',')) - {''})
    with tempfile.TemporaryDirectory() as 夾:
        檔們 = [str(Path(夾) / f'{n}.json') for n in ('舊', '新')]
        for p in [_跑(m, 位[2], 幾題, 檔) for m, 檔 in zip(位[:2], 檔們)]:
            錯 = p.communicate()[1]
            if p.returncode:
                print('跑不起來：', 錯.decode('utf-8', 'replace')[-600:])
                return 1
        計, 例 = 比(*(json.loads(Path(x).read_text(encoding='utf-8')) for x in 檔們))
    print('\u3000'.join((f'{k} {v}' for k, v in 計.items() if v)))
    表 = defaultdict(Counter)
    for (種, 樣), x in 例.items():
        表[種][樣] += len(x)
        表[種]['改了、沒有多寫疑'] += sum((樣 == '改了' and (not 疑) for *_, 疑 in x))
    for 種, c in sorted(表.items(), key=lambda t: -t[1]['改了']):
        print(f"{種}：改了 {c['改了']}（沒有多寫疑 {c['改了、沒有多寫疑']}）\u3000沒了 {c['沒了']}\u3000多了 {c['多了']}")
    for 樣 in ('改了', '沒了', '多了'):
        for (種, 這), x in sorted(例.items()):
            if 這 != 樣 or (只 and 種 not in 只):
                continue
            print(f'\n== {樣}：{種} {len(x)}')
            for 句, d, e, 格, 疑 in x[:列]:
                print(f'  {句[:160]}')
                print(f"     {'、'.join((f'{g}：{d[g]} → {e[g]}' for g in 格))}{('（多寫了疑）' if 疑 else '')}" if 樣 == '改了' else f'     {_短(d or e)}')
    if (存 := 取('--存', '')):
        Path(存).write_text(json.dumps({f'{a}｜{b}': x for (a, b), x in 例.items()}, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
