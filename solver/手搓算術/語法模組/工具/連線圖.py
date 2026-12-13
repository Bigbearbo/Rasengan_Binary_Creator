# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
import collections
import json
import re
import sys
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
預設根 = HERE.parent
跳過 = {'__pycache__', '封存', '發布複本', '三線鏡像', '.git'}
數字詞 = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million'.split()
量詞 = 'dozen dozens pair pairs couple score scores gross half halves third thirds quarter quarters fourth fourths fifth fifths sixth seventh eighth ninth tenth twice double triple thrice once'.split()
單位詞 = 'second seconds minute minutes min mins hour hours hr hrs day days week weeks month months year years decade decades century cent cents penny pennies nickel nickels dime dimes dollar dollars inch inches foot feet ft yard yards mile miles meter meters metre metres centimeter centimeters cm kilometer kilometers km gram grams kilogram kilograms kg pound pounds lb lbs ounce ounces oz liter liters litre litres ml gallon gallons quart quarts pint pints cup cups'.split()
看詞 = {w: '數字詞' for w in 數字詞} | {w: '量詞' for w in 量詞} | {w: '單位詞' for w in 單位詞}
_看鍵 = set(看詞) | {f'a {w}' for w in 量詞} | {f'an {w}' for w in 量詞}
資料檔 = ('數字詞表.json', '字卡.jsonl', '字卡_擴充.jsonl', '詞表.json', '呼叫帳.jsonl', '讀不懂帳.jsonl', '訂正帳.jsonl')
提供者檔 = set()

def _是正本(相對: str) -> bool:
    return 相對 in ('數詞.py',) or 相對.startswith(('介面/', '單位/')) or 相對 in 提供者檔

def _值(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and (not isinstance(n.value, bool)):
        return str(n.value)
    if isinstance(n, ast.Constant) and isinstance(n.value, str) and re.fullmatch('\\d+(/\\d+)?', n.value):
        return n.value
    if isinstance(n, ast.Call) and getattr(n.func, 'id', getattr(n.func, 'attr', '')) in ('F', 'Fraction') and (len(n.args) == 2) and all((isinstance(a, ast.Constant) for a in n.args)):
        a, b = (n.args[0].value, n.args[1].value)
        return f'{a}/{b}'
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div) and isinstance(n.left, ast.Constant) and isinstance(n.right, ast.Constant):
        return f'{n.left.value}/{n.right.value}'
    return None

def _正本值(根: Path):
    值 = collections.defaultdict(dict)
    try:
        t = ast.parse((根 / '數詞.py').read_text(encoding='utf-8'))
        for n in t.body:
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Dict):
                名 = getattr(n.targets[0], 'id', '?')
                for k, v in zip(n.value.keys, n.value.values):
                    if isinstance(k, ast.Constant) and isinstance(k.value, str) and _值(v):
                        值[k.value][f'數詞.{名}'] = _值(v)
    except Exception:
        pass
    try:
        d = json.loads((根 / '介面' / '數字詞表.json').read_text(encoding='utf-8'))
        for w, e in d.get('名詞', {}).items():
            if isinstance(e, dict) and e.get('值') not in (None, ''):
                值[w]['數字詞表.名詞'] = str(e['值'])
    except Exception:
        pass
    try:
        for 行 in (根 / '介面' / '字卡.jsonl').read_text(encoding='utf-8').splitlines():
            c = json.loads(行)
            v = (c.get('概念') or {}).get('值')
            if v not in (None, ''):
                值[c['字']]['字卡'] = str(v)
    except Exception:
        pass
    return 值

def _字典詞(根: Path):
    try:
        表 = json.loads((根 / '介面' / '詞表.json').read_text(encoding='utf-8'))
    except Exception:
        return {}
    out = {}
    for 碼, d in 表.items():
        if 碼.startswith('_') or not isinstance(d, dict) or '版' not in d:
            continue
        提供 = []
        for 版, 定 in d['版'].items():
            if '提供' in 定:
                模, 函 = 定['提供'].rsplit(':', 1)
                提供.append((模.split('/')[-1], 函, 版))
        out[碼] = {'說明': (d.get('說明') or '')[:60], '提供': 提供, '現行': d.get('現行')}
    return out

def _掃檔(路: Path, 相對: str, 字典: dict, 邊: list, 計: collections.Counter):
    try:
        src = 路.read_text(encoding='utf-8')
        樹 = ast.parse(src)
    except Exception:
        計['解析失敗'] += 1
        return
    計['檔'] += 1
    本模 = 路.stem
    載模 = set()
    for n in ast.walk(樹):
        if isinstance(n, ast.Import):
            載模 |= {a.name.split('.')[-1] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            載模.add((n.module or '').split('.')[-1])
            載模 |= {a.name for a in n.names}
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and (len(n.value) < 120):
            m = re.search('(提供_\\w+)(?:\\.py)?', n.value)
            if m:
                載模.add(m.group(1))
    叫行 = set()
    for n in ast.walk(樹):
        if isinstance(n, ast.Call) and getattr(n.func, 'attr', getattr(n.func, 'id', '')) == '叫' and n.args and isinstance(n.args[0], ast.Constant) and (n.args[0].value in 字典):
            邊.append({'節點': '詞:' + n.args[0].value, '種': '叫', '檔': 相對, '行': n.lineno})
            叫行.add((n.args[0].value, n.lineno))
    for n in ast.walk(樹):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            v = n.value
            if v in 字典 and (v, n.lineno) not in 叫行 and (not 相對.startswith('介面/')):
                邊.append({'節點': '詞:' + v, '種': '提到', '檔': 相對, '行': n.lineno})
            if len(v) < 200:
                for f in 資料檔:
                    if f in v and (not 相對.startswith('介面/')) and ('\n' not in v):
                        邊.append({'節點': '資料:' + f, '種': '讀資料', '檔': 相對, '行': n.lineno})
        名 = n.attr if isinstance(n, ast.Attribute) else n.id if isinstance(n, ast.Name) else None
        if 名:
            for 碼, d in 字典.items():
                for 模, 函, _版 in d['提供']:
                    if 名 == 函 and 模 in 載模 and (模 != 本模) and (not 相對.startswith('介面/')):
                        邊.append({'節點': '詞:' + 碼, '種': '繞過', '檔': 相對, '行': n.lineno, '經': f'{模}.{函}'})
    父名 = {}
    for n in ast.walk(樹):
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            t = n.targets[0] if isinstance(n, ast.Assign) else n.target
            名 = getattr(t, 'id', None) or getattr(t, 'attr', None) or '?'
            if n.value is not None:
                父名[id(n.value)] = 名
                for c in ast.walk(n.value):
                    父名.setdefault(id(c), 名)
    for n in ast.walk(樹):
        詞值 = []
        if isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and isinstance(k.value, str) and (k.value.lower().strip() in _看鍵):
                    詞值.append((k.value.lower().strip(), _值(v)))
            有值 = any((v for _, v in 詞值))
            if not 詞值 or (not 有值 and len(詞值) < 2):
                continue
        elif isinstance(n, (ast.Set, ast.List, ast.Tuple)):
            詞值 = [(e.value.lower(), None) for e in n.elts if isinstance(e, ast.Constant) and isinstance(e.value, str) and (e.value.lower() in 看詞)]
            if len(詞值) < 2:
                對 = [e for e in n.elts if isinstance(e, ast.Tuple) and len(e.elts) == 2 and all((isinstance(x, ast.Constant) and isinstance(x.value, str) for x in e.elts))]
                詞值 = []
                for e in 對:
                    for w in re.findall('[a-z]+', e.elts[0].value.lower().replace('\\b', ' ')):
                        if 看詞.get(w) == '量詞':
                            詞值.append((w, e.elts[1].value[:20]))
                if len(對) < 2 or not 詞值:
                    continue
                邊.append({'節點': '表', '種': '寫死', '檔': 相對, '行': n.lineno, '名': 父名.get(id(n), '?'), '形': '改寫表', '詞': dict(詞值), '正本': _是正本(相對)})
                continue
        else:
            continue
        邊.append({'節點': '表', '種': '寫死', '檔': 相對, '行': n.lineno, '名': 父名.get(id(n), '?'), '形': type(n).__name__, '詞': dict(詞值), '正本': _是正本(相對)})

def 建(根: Path, 含=None):
    字典 = _字典詞(根)
    正本 = _正本值(根)
    提供者檔.clear()
    提供者檔.update((f'{模}.py' for 碼, d in 字典.items() if 碼.startswith(('詞.', '識.', '算.')) for 模, _f, _v in d['提供']))
    邊, 計 = ([], collections.Counter())
    for 路 in sorted(根.rglob('*.py')):
        相對 = 路.relative_to(根).as_posix()
        部 = 相對.split('/')
        if any((p in 跳過 for p in 部[:-1])) or 部[-1].startswith('連線圖'):
            continue
        if 含 and len(部) > 1 and (部[0] not in 含):
            continue
        _掃檔(路, 相對, 字典, 邊, 計)
    節點 = {}
    for 碼, d in 字典.items():
        節點['詞:' + 碼] = {'種': '字典詞', '說明': d['說明'], '提供': [f'{m}:{f}' for m, f, _ in d['提供']]}
    for f in 資料檔:
        節點['資料:' + f] = {'種': '資料檔'}
    寫死詞 = collections.defaultdict(list)
    for e in 邊:
        if e['種'] == '寫死':
            for w, v in e['詞'].items():
                寫死詞[w].append({'檔': e['檔'], '行': e['行'], '名': e['名'], '正本': e['正本'], '值': None if e['形'] == '改寫表' else v})
    for w, 處 in 寫死詞.items():
        基 = w[2:] if w.startswith('a ') else w[3:] if w.startswith('an ') else w
        正 = 正本.get(基, {})
        非正本 = [p for p in 處 if not p['正本']]
        可 = set(正.values()) | {f'1/{v}' for v in 正.values() if v.isdigit()}
        for p in 非正本:
            if p['值'] and 正:
                p['比正本'] = '同值' if p['值'] in 可 else '不同值'
        節點['寫死:' + w] = {'種': 看詞.get(基, '量詞'), '正本值': 正, '處數': len(非正本), '檔數': len({p['檔'] for p in 非正本}), '同值': sum((p.get('比正本') == '同值' for p in 非正本)), '不同值': sum((p.get('比正本') == '不同值' for p in 非正本))}
        比 = {(p['檔'], p['行']): p.get('比正本') for p in 非正本 if p.get('比正本')}
        for e in 邊:
            if e['種'] == '寫死' and w in e['詞'] and ((e['檔'], e['行']) in 比):
                e.setdefault('比正本', {})[w] = 比[e['檔'], e['行']]
    for e in 邊:
        if e['種'] == '寫死':
            e['節點'] = '表:' + e['檔'] + ':' + str(e['行'])
    return {'產生': datetime.now().strftime('%m-%d %H:%M'), '根': str(根), '計': dict(計), '節點': 節點, '邊': 邊}

def 摘要(圖) -> str:
    節點, 邊 = (圖['節點'], 圖['邊'])
    L = [f"# 連線圖（#466；`工具\\連線圖.py` 產生，{圖['產生']}，別手改）", '', '一份事實兩種輸出：`連線圖.json`（全部節點與邊）、本頁（摘要）。重產：`python -B -X utf8 工具\\連線圖.py`。', f"掃了 {圖['計'].get('檔', 0)} 檔（解析失敗 {圖['計'].get('解析失敗', 0)}）。只讀 AST，不跑引擎。", '']
    L += ['## 一、每個字典詞被誰用', '', '| 字典詞 | 叫 | 提到 | 繞過介面 | 用到的檔（前 6） |', '|---|---|---|---|---|']
    依詞 = collections.defaultdict(list)
    for e in 邊:
        if e['節點'].startswith('詞:'):
            依詞[e['節點']].append(e)
    排 = sorted((k for k in 節點 if k.startswith('詞:')), key=lambda k: -len({e['檔'] for e in 依詞[k]}))
    for k in 排:
        es = 依詞[k]
        c = collections.Counter((e['種'] for e in es))
        檔們 = []
        for e in es:
            s = f"`{e['檔']}:{e['行']}`" + ('（繞）' if e['種'] == '繞過' else '')
            if s not in 檔們:
                檔們.append(s)
        L.append(f"| `{k[2:]}` | {c['叫']} | {c['提到']} | {c['繞過']} | {'、'.join(檔們[:6]) or '（沒人用）'} |")
    L += ['', '讀字典資料檔（沒走 介面.叫）：', '']
    for f in 資料檔:
        es = [e for e in 邊 if e['節點'] == '資料:' + f]
        if es:
            L.append(f'- `{f}`：' + '、'.join(sorted({f"`{e['檔']}:{e['行']}`" for e in es})[:8]))
    寫死 = {k: v for k, v in 節點.items() if k.startswith('寫死:')}
    表邊 = [e for e in 邊 if e['種'] == '寫死' and (not e['正本'])]
    有正本表 = [e for e in 表邊 if any((_基(w) in 圖_正本詞(節點) for w in e['詞']))]
    L += ['', '## 二、寫死詞表（重複＝該改查字典）', '', f"非正本的寫死表 {len(表邊)} 份（{len({e['檔'] for e in 表邊})} 檔）；其中含「正本已有值的詞」的 {len(有正本表)} 份（主線＝語法模組根目錄 {sum(('/' not in e['檔'] for e in 有正本表))} 份，{len({e['檔'] for e in 有正本表 if '/' not in e['檔']})} 檔）。", '量詞表含 dozen 且寫了值的（主線）：' + ('、'.join((f"`{e['檔']}:{e['行']}` {e['名']}" for e in 表邊 if '/' not in e['檔'] and e['詞'].get('dozen'))) or '（無）'), '正本＝數詞.py、介面\\（字卡／數字詞表）、單位\\、字典詞的提供者檔（' + '、'.join(sorted(提供者檔)) + '）。', '', '### 量詞（dozen／pair／score／half／quarter…）逐詞', '', '| 詞 | 正本值 | 寫死處數 | 檔數 | 同值／不同值 | 位置（前 8） |', '|---|---|---|---|---|---|']
    for k in sorted(寫死, key=lambda k: -寫死[k]['處數']):
        d = 寫死[k]
        if d['種'] != '量詞' or not d['處數']:
            continue
        w = k[3:]
        非 = [e for e in 表邊 if w in e['詞']]
        非.sort(key=lambda e: ('/' in e['檔'], e['詞'][w] is None))
        位 = '、'.join((f"`{e['檔']}:{e['行']}`{e['名']}" + (f"={e['詞'][w]}" if e['詞'][w] else '') for e in 非[:8]))
        正 = '；'.join((f'{s}={v}' for s, v in d['正本值'].items())) or '—'
        L.append(f"| {w} | {正} | {d['處數']} | {d['檔數']} | {d['同值']}／{d['不同值']} | {位} |")
    for 種 in ('單位詞', '數字詞'):
        列 = sorted(((k[3:], v['處數'], v['檔數']) for k, v in 寫死.items() if v['種'] == 種 and v['處數']), key=lambda x: -x[1])
        L += ['', f'### {種}（處數／檔數，前 25）', '', '、'.join((f'{w} {n}／{f}' for w, n, f in 列[:25])) or '（無）']
    L += ['', '### 寫死表最多的檔（前 15）', '', '| 檔 | 表數 | 例 |', '|---|---|---|']
    依檔 = collections.defaultdict(list)
    for e in 表邊:
        依檔[e['檔']].append(e)
    for f, es in sorted(依檔.items(), key=lambda x: -len(x[1]))[:15]:
        例 = es[0]
        L.append(f"| `{f}` | {len(es)} | 行 {例['行']} `{例['名']}`：{', '.join(list(例['詞'])[:5])} |")
    L += ['', '## 三、下一步（要量測的，本輪不跑）', '', '- 提交前檢查 R16 升級：新增行的寫死詞若在本圖「正本值」有值 → 提醒「改查 詞.數字名詞／數詞.py」並列出那列。', '- 改某張字卡／某個字典詞時，提交推送用本圖列出受影響模組，只重跑碰到這些模組的題（接 #380）。', '- 繞過介面的邊逐條改成 介面.叫；改前後兩臂 0 新錯。', '']
    return '\n'.join(L)

def _基(w):
    return w[2:] if w.startswith('a ') else w[3:] if w.startswith('an ') else w

def 圖_正本詞(節點):
    return {k[3:] for k, v in 節點.items() if k.startswith('寫死:') and v['正本值']}

def main(argv):
    根, 含, 出 = (預設根, None, None)
    i = 0
    while i < len(argv):
        if argv[i] == '--根':
            根 = Path(argv[i + 1])
            i += 2
        elif argv[i] == '--含':
            含 = set(argv[i + 1].split(','))
            i += 2
        elif argv[i] == '--出':
            出 = Path(argv[i + 1])
            i += 2
        else:
            print(__doc__)
            return 2
    出 = 出 or 根 / '連線圖'
    圖 = 建(根, 含)
    行們 = ['{', f""" "產生": {json.dumps(圖['產生'])}, "根": {json.dumps(圖['根'], ensure_ascii=False)}, "計": {json.dumps(圖['計'], ensure_ascii=False)},""", ' "節點": {']
    行們 += [f'  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)},' for k, v in 圖['節點'].items()]
    行們[-1] = 行們[-1].rstrip(',')
    行們 += [' },', ' "邊": [']
    行們 += [f'  {json.dumps(e, ensure_ascii=False)},' for e in 圖['邊']]
    行們[-1] = 行們[-1].rstrip(',')
    行們 += [' ]', '}']
    Path(str(出) + '.json').write_text('\n'.join(行們) + '\n', encoding='utf-8', newline='\n')
    json.loads(Path(str(出) + '.json').read_text(encoding='utf-8'))
    Path(str(出) + '.md').write_text(摘要(圖), encoding='utf-8', newline='\n')
    c = collections.Counter((e['種'] for e in 圖['邊']))
    print(f"連線圖：{圖['計']}；邊 {dict(c)} → {出}.json／.md")
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
