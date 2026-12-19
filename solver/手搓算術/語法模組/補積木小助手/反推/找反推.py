# -*- coding: utf-8 -*-
import sys, json, re
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(G), str(G / '資訊句')]
import 題文正規
from 分層 import 拆所求 as S
from 取題 import 開發題
卡, 題, 來源 = ({}, {}, {})
for x in 開發題():
    k, 批 = (x['題號'], x['批次'])
    卡[k], 題[k] = (x['卡'], x['題目'])
    來源[k] = f'{批}_寫手A' if 批.startswith('批次') else Path(批).stem
結果檔 = G / '分層' / ('result_正版卡全部_只問未知.json' if '--翻譯' in sys.argv else 'result_正版卡全部_方言_只問未知.json')
d = json.loads(結果檔.read_text(encoding='utf-8'))
主欄 = [k for k in d['結果'] if not k.endswith('（拆不了另報）')][-1]
逐 = d['結果'][主欄]['逐題（不含批次2）']
層因 = d['各層拒因（不含批次2）']
反推字 = re.compile('\\b(originally|at first|initially|in the beginning|at the beginning|to begin with|to start with|start(ed)? with|before|had .{0,40}\\bif\\b|how many .{0,60}\\b(did|does) .{0,40}\\b(have|has|had)\\b|what (is|was) the (original|initial)|what number|the number|how old)\\b', re.I)

def 是反推(k):
    q = 題.get(k, '')
    tail = 題文正規.切句(q, '舊無問號')[-1] if q else ''
    行 = 卡.get(k, [])
    try:
        ls, _, 狀 = S.拆卡(list(行))
    except Exception:
        ls, 狀 = (行, '例外')
    ask = [l for l in ls if str(l).lstrip().startswith('ask(')]
    a = ask[0] if ask else ''
    有eq = any((str(l).lstrip().startswith(('equation(', 'eq(')) for l in 行))
    起問 = bool(re.search(',\\s*\\?\\s*,\\s*(start|before|initial|originally|first|begin)', a))
    return (起問 or 有eq or bool(反推字.search(tail)), ls, 狀, a, 有eq, 起問)
n = 0
類 = {'起問': 0, 'eq': 0, '字': 0}
for k, r in 逐.items():
    if k not in 卡 or r['判'] != '拒':
        continue
    ok, ls, 狀, a, 有eq, 起問 = 是反推(k)
    if not ok and '--全部' not in sys.argv:
        continue
    n += 1
    類['起問'] += 起問
    類['eq'] += 有eq
    類['字'] += not 起問 and (not 有eq)
    if '--少' in sys.argv:
        continue
    print('=' * 30, k, 來源[k], '標', r['標'], '拆', 狀)
    print('Q:', 題.get(k, '?'))
    for l in ls:
        print('   ', re.sub('\\s*".*', '', str(l))[:160])
    print('  拒:', (r.get('拒因') or '')[:120])
print('候選', n, 類, file=sys.stderr)
