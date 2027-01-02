# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
import builtins
import collections as C
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import io
import tokenize
from fractions import Fraction
from pathlib import Path
此 = Path(__file__).resolve().parent
表 = json.loads((此 / '守設計.json').read_text(encoding='utf-8'))
規 = {r['名']: r for r in 表['規則']}

def 自己載(f):
    if f.樹 is None or Path(f.相).name == '載入.py':
        return
    中 = re.compile('[一-龥]')
    for n in ast.walk(f.樹):
        if isinstance(n, ast.Import) and any((a.name == '團隊參數' for a in n.names)) or (isinstance(n, ast.ImportFrom) and n.module == '團隊參數'):
            yield (n.lineno, ast.unparse(n))
        elif isinstance(n, ast.Try) and any((h.type is None or re.search('Exception|ImportError|ModuleNotFoundError', ast.unparse(h.type)) for h in n.handlers)) and (not any((isinstance(y, ast.Raise) for h in n.handlers for y in ast.walk(h)))):
            for x in n.body:
                if isinstance(x, (ast.Import, ast.ImportFrom)) and 中.search(ast.unparse(x)) and ('團隊參數' not in ast.unparse(x)):
                    yield (x.lineno, '默默吃掉 ' + ast.unparse(x))

def 自己擋(f):
    if f.樹 is None or Path(f.相).name == '擋下.py':
        return
    空 = lambda v: isinstance(v, ast.Constant) and v.value is None
    拒 = lambda v: isinstance(v, ast.Constant) and v.value == '拒'
    for n in ast.walk(f.樹):
        if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'dict' and n.args:
            格 = {k.arg: k.value for k in n.keywords}
        elif isinstance(n, ast.Dict) and None in n.keys:
            格 = {k.value: v for k, v in zip(n.keys, n.values) if isinstance(k, ast.Constant)}
        else:
            continue
        if 拒(格.get('判')) and 空(格.get('答')):
            yield (n.lineno, ast.unparse(n)[:90])
寫死路徑 = re.compile('\\s*[A-Za-z]:[\\\\/]+[^\\s\\\\/]')
略 = re.compile('^(?:測試_|支線|_舊版|舊版|外包|網路讀題|影子入口|正版卡|入口體檢|英文讀解|英文樣板|思考迴圈|小網路|小千問|讀法收割|資訊句|造表線|倉鼠|工具/|分層/|發布)|/測試|帳\\.json|__pycache__|_備份|連線圖|能力階梯')
家 = re.compile('^(?:常識|知識庫|單位|語形|介面)/')
數字樣 = re.compile('^(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|thousand|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|sixty|seventy|eighty|ninety|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|half|quarter|twice|double|triple|thrice|once|couple|dozen|pair|score|day|week|month|year|hour|minute|km|cm|mm|meter|centimeter|kilometer|foot|feet|inch|yard|mile|gram|kilogram|kg|ounce|pound|liter|milliliter|gallon|quart|pint|cup|ton|penny|pennies|nickel|dime|cent|dollar|triangle|square|pentagon|hexagon|octagon|chicken|cow|dog|cat|spider|rabbit|bicycle|tricycle|car|truck|duck|bird|horse|pig|sheep|goat|monday|january)s?$')

class 檔:

    def __init__(我, 根: Path, 相: str):
        我.相, 我.路 = (相, 根 / 相)
        我.文 = 我.路.read_text(encoding='utf-8-sig')
        我.行 = 我.文.split('\n')
        我.樹 = ast.parse(我.文) if 相.endswith('.py') else None
        if 我.樹 is None:
            json.loads(我.文)
        我.放行 = {}
        for t in tokenize.generate_tokens(io.StringIO(我.文).readline) if 我.樹 and '守設計放行' in 我.文 else ():
            if t.type == tokenize.COMMENT and '守設計放行' in t.string:
                我.放行[t.start[0]] = t.string.partition('守設計放行')[2].strip(' ：:，。')
        我.說明, 我.自測 = (set(), [])
        if 我.樹:
            for n in ast.walk(我.樹):
                if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant):
                    我.說明.add(id(n.body[0].value))
            我.自測 = [(n.lineno, n.end_lineno) for n in ast.walk(我.樹) if isinstance(n, ast.FunctionDef) and '自測' in n.name or (isinstance(n, ast.Assign) and ast.unparse(n.targets[0]).startswith('自測')) or (isinstance(n, ast.If) and '__main__' in ast.unparse(n.test))]

    def 在自測(我, 號):
        return any((a <= 號 <= b for a, b in 我.自測))

    def 字串們(我):
        if 我.樹 is None:

            def 走(x, 路):
                if isinstance(x, str):
                    yield (路, x)
                elif isinstance(x, list):
                    if len(x) > 2 and all((isinstance(y, str) for y in x)):
                        yield (路, ' | '.join(x))
                    else:
                        for y in x:
                            yield from 走(y, 路)
                elif isinstance(x, dict):
                    if len(x) > 2:
                        yield (路, ' | '.join(x))
                    for k, v in x.items():
                        if k != '說明':
                            yield from 走(v, 路 + '/' + k)
            yield from 走(json.loads(我.文), '')
            return
        for n in ast.walk(我.樹):
            if 我.在自測(getattr(n, 'lineno', 0)):
                continue
            if isinstance(n, (ast.Set, ast.List, ast.Tuple)) and len(n.elts) > 2 and all((isinstance(e, ast.Constant) and isinstance(e.value, str) for e in n.elts)):
                yield (n.lineno, ' | '.join((e.value for e in n.elts)))
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and (id(n) not in 我.說明):
                yield (n.lineno, n.value)

def 檔們(根: Path, 限=None) -> dict:
    出 = {}
    for p in sorted([*根.glob('*.py'), *根.glob('*.json'), *根.glob('教材/**/*.py'), *根.glob('教材/**/觸發.json'), *根.glob('概念/**/*.py'), *根.glob('概念/**/*.json'), *根.glob('基本/**/*.py')]):
        相 = p.relative_to(根).as_posix()
        if 限 is not None and 相 not in 限 or 略.search(相) or 家.search(相) or (p.stat().st_size > 2000000):
            continue
        try:
            出[相] = 檔(根, 相)
        except (SyntaxError, ValueError):
            continue
    return 出

def 讀者名(根: Path) -> tuple:
    p = 根 / '描述入口.json'
    if not p.exists():
        return (set(), set())
    d = json.loads(p.read_text(encoding='utf-8'))
    讀 = {x.split(':')[0].split('.')[-1] for x in d['讀者們'] + d['拆句們'] + d.get('看表拆句們', []) + [d['沒人認才叫']]}
    return (讀, {x.split('.')[-1] for x in d['事實種類們']})

def 方言們(根: Path) -> dict:
    return {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((根 / '工具' / '方言表').glob('*.json'))}

def 沒定義的呼叫(f: 檔) -> list:
    if f.樹 is None or any((isinstance(n, ast.ImportFrom) and n.names[0].name == '*' for n in ast.walk(f.樹))):
        return []
    有 = set(dir(builtins))
    for n in ast.walk(f.樹):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            有.add(n.name)
        elif isinstance(n, ast.arg):
            有.add(n.arg)
        elif isinstance(n, ast.alias):
            有.add((n.asname or n.name).split('.')[0])
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            有.add(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            有.add(n.name)
    return [n for n in ast.walk(f.樹) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and (n.func.id not in 有)]

def 找方言(表們: dict, 誰, 名: str, 幾個: int):
    有 = {t: x for t, d in 表們.items() for x in d['寫法'] if x['寫'] == 名 and len(x['收']) == 幾個}
    for t in (誰, '共用'):
        if t in 有:
            return (有[t], t)
    return (next(iter(有.values())) if 誰 is None and 有 else None, '、'.join(有))

def 換方言(f: 檔, 表們: dict, 誰: str) -> tuple:
    改, 沒換, 匯 = ([], [], [])
    起點, 段 = ([0], f.文.encode('utf-8'))
    for l in f.行:
        起點.append(起點[-1] + len(l.encode('utf-8')) + 1)

    def 位(n):
        return (起點[n.lineno - 1] + n.col_offset, 起點[n.end_lineno - 1] + n.end_col_offset)
    佔 = []
    for n in sorted(沒定義的呼叫(f), key=lambda n: (n.lineno, n.col_offset)):
        x, 在 = 找方言(表們, 誰, n.func.id, len(n.args))
        if x is None and (not 在):
            continue
        原, (起, 迄) = (ast.unparse(n), 位(n))
        因 = f'你的表和共用都沒有這種寫法，{在} 的表裡有。要用就加進你的表' if x is None else '看不出你要哪個意思：' + x['問'] if not x['換成'] else '只收照順序給的東西' if n.keywords or any((isinstance(a, ast.Starred) for a in n.args)) else '包在另一個方言裡面，換完外面再跑一次' if any((a <= 起 < b for a, b in 佔)) else ''
        if 因:
            沒換.append({'檔': f.相, '行': n.lineno, '規則': '方言還沒換', '因': 因 + f'（{原}）'})
            continue
        佔.append((起, 迄))
        新 = re.sub('〔(\\w+)〕', lambda m: 段[slice(*位(n.args[x['收'].index(m[1])]))].decode('utf-8'), x['換成'])
        改.append((起, 迄, 新, 原, '方言還沒換', n.lineno))
        匯.append(x['匯入'])
    return (改, 沒換, 匯)

def 記方言(根: Path, 誰: str, 換了: list):
    p = 根 / '工具' / '方言表' / f'{誰}.json'
    d = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {'誰': 誰, '寫法': [], '換過': []}
    for x in 換了:
        舊 = next((y for y in d['換過'] if (y['原本'], y['換成']) == (x['原本'], x['換成'])), None)
        if 舊 is None:
            d['換過'].append((舊 := {'原本': x['原本'], '換成': x['換成'], '規則': x['規則'], '次': 0}))
        舊 |= {'次': 舊['次'] + 1, '最近': time.strftime('%Y-%m-%d'), '檔': x['檔']}
    存表(p, d)

def 存表(p: Path, d: dict):
    p.parent.mkdir(parents=True, exist_ok=True)
    排 = lambda t: '[\n' + ',\n'.join(('  ' + json.dumps(x, ensure_ascii=False) for x in t)) + '\n ]' if t else '[]'
    p.write_text('{\n' + ',\n'.join((f' {json.dumps(k, ensure_ascii=False)}: {(排(v) if isinstance(v, list) else json.dumps(v, ensure_ascii=False))}' for k, v in d.items())) + '\n}\n', encoding='utf-8', newline='\n')

def 看方言(根: Path) -> int:
    表們, 錯 = (方言們(根), 0)
    共 = 表們.setdefault('共用', {'誰': '共用', '寫法': [], '換過': []})
    鍵 = lambda x: (x['寫'], len(x['收']))
    for t, d in 表們.items():
        for k, c in C.Counter(map(鍵, d['寫法'])).items():
            if c > 1:
                錯, _ = (1, print(f'！{t} 的表裡 {k[0]} 寫了 {c} 次，一種寫法只能有一個意思，請留一個'))
        for x in d['寫法']:
            if x['換成'] and set(re.findall('〔(\\w+)〕', x['換成'])) != set(x['收']) or (not x['換成'] and (not x.get('問'))):
                錯, _ = (1, print(f"！{t} 的 {x['寫']}：換成 裡的〔〕跟 收 對不上，或不能換卻沒寫要問什麼"))
    人 = C.defaultdict(list)
    for t, d in 表們.items():
        for x in d['寫法']:
            人[鍵(x)].append((t, x))
    搬 = []
    for k, 列 in 人.items():
        意 = {(x['換成'], x['匯入']) for _, x in 列}
        if len(意) > 1:
            print(f'！{k[0]} 每個人的意思不一樣：' + '；'.join((f"{t} 是 {x['換成'] or '要問'}" for t, x in 列)) + '。各用各的，不能進共用')
            錯 = 錯 or any((t == '共用' for t, _ in 列))
        elif len(列) > 1:
            搬.append((k, 列))
    if 搬 and (not 錯):
        for k, 列 in 搬:
            print(f"{k[0]}：{'、'.join((t for t, _ in 列))} 都這樣寫" + ('，請在工作樹跑一次，會搬到共用' if 是正本(根) else ' → 搬到共用'))
            if not 是正本(根):
                if not any((t == '共用' for t, _ in 列)):
                    共['寫法'].append(列[0][1] | {'原本誰的': '、'.join((t for t, _ in 列))})
                for t, x in 列:
                    if t != '共用':
                        表們[t]['寫法'].remove(x)
        if not 是正本(根):
            for t, d in 表們.items():
                存表(根 / '工具' / '方言表' / f'{t}.json', d)
    for t, d in 表們.items():
        print(f"\n[{t}] {len(d['寫法'])} 種寫法，換過 {sum((x['次'] for x in d['換過']))} 次")
        for x in d['寫法']:
            print(f"  {x['寫']}({'、'.join(x['收'])}) → {x['換成'] or '不換，問：' + x['問']}｜{x['意思']}")
        for x in sorted(d['換過'], key=lambda x: -x['次'])[:10]:
            print(f"  換過 {x['次']} 次：{x['原本'][:70]} → {x['換成'][:70]}")
    return int(錯)

def 數值(n):
    try:
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and (not isinstance(n.value, bool)):
            return n.value
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -數值(n.operand)
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            return 數值(n.left) / 數值(n.right)
        if isinstance(n, ast.Call) and getattr(n.func, 'id', getattr(n.func, 'attr', '')) in ('F', '_F', 'Fraction'):
            return Fraction(*[Fraction(a.value) if isinstance(a, ast.Constant) and isinstance(a.value, str) else 數值(a) for a in n.args])
    except Exception:
        pass
    return None

def 字數表們(f: 檔):
    if f.樹 is None:

        def 走(x, 路):
            if isinstance(x, dict):
                d = {k: v for k, v in x.items() if isinstance(v, (int, float)) and (not isinstance(v, bool)) or (isinstance(v, str) and re.fullmatch('-?\\d+(?:[./]\\d+)?', v))}
                if d:
                    yield (路 or '/', d, None)
                for k, v in x.items():
                    yield from 走(v, 路 + '/' + k)
            elif isinstance(x, list):
                for y in x:
                    yield from 走(y, 路)
        yield from 走(json.loads(f.文), '')
        return
    for n in ast.walk(f.樹):
        if isinstance(n, ast.Dict) and (not f.在自測(n.lineno)):
            d = {k.value: 數值(v) for k, v in zip(n.keys, n.values) if isinstance(k, ast.Constant) and isinstance(k.value, str)}
            if d and len(d) == len(n.keys) and (None not in d.values()):
                yield (n.lineno, d, n)

def 查類別(根):
    sys.path.insert(0, str(根))
    from 詞網帳 import wn
    記 = {}

    def 類(w):
        if w not in 記:
            出 = set()
            for x in wn.synsets(w, 'n')[:2]:
                上 = {h.name() for p in x.hypernym_paths() for h in p}
                出 |= {k for k, v in 表['類別'].items() if v in 上}
            記[w] = 出
        return 記[w]
    return 類

def 查(根: Path, 限=None, 母: Path=None, 名單: Path=None) -> list:
    根, 出 = (Path(根).resolve(), [])
    母 = Path(母).resolve() if 母 else 根
    全, (讀, 事), 方 = (檔們(根, 限), 讀者名(Path(名單) if 名單 else 母), 方言們(母))
    類 = None
    頭們, 重 = 行頭表(母)
    動作字 = 共用動作字(母)
    共用件 = {名: 共 for 共, d in json.loads(Path(__file__).with_name('共用零件.json').read_text(encoding='utf-8'))['零件'].items() for 名 in d['別名']}

    def 記(名, f, 行, 鍵, 話):
        因 = f.放行.get(行) if f.樹 else None
        放 = bool(因) and (not 因.startswith('同上')) and (名 != '又開一張動詞表' or '寫出去' in 因) or (not f.樹 and isinstance(行, int) and (0 < 行 <= len(f.行)) and ('守設計放行' in f.行[行 - 1]))
        if 名 not in 表['例外'].get(Path(f.相).name, []) and (not 放):
            出.append({'規則': 名, '檔': f.相, '行': 行, '鍵': 鍵, '話': 話, '文': f.行[行 - 1].strip() if isinstance(行, int) and 0 < 行 <= len(f.行) else str(行)})
    if 限 is None or '螺旋語版本表.json' in 限:
        頭, 重 = 行頭表(根)
        出 += [{'規則': '一種行兩個意思', '檔': '螺旋語版本表.json', '行': k, '鍵': f"{k}:{'、'.join(v or [])}", '話': f"{k}：{'、'.join(v or ['沒寫欄'])}", '文': k} for k, v in 頭.items()]
        出 += [{'規則': '一種行兩個意思', '檔': '螺旋語版本表.json', '行': k, '鍵': '重:' + k, '話': f'{k} 在表裡寫了兩次，後面的把前面的蓋掉', '文': '重:' + k} for k in 重]
    if (限 is None or '描述入口.json' in 限) and (根 / '描述入口.json').exists():
        for 名 in json.loads((根 / '描述入口.json').read_text(encoding='utf-8')).get('先問一題', []):
            出.append({'規則': '零件拿著解題器', '檔': '描述入口.json', '行': 名, '鍵': 名, '話': f'{名} 收整題＋解題器', '文': 名})
    import importlib.util
    叫檔 = importlib.util.spec_from_file_location('叫了沒有的', Path(__file__).with_name('叫了沒有的.py'))
    叫沒有 = importlib.util.module_from_spec(叫檔)
    叫檔.loader.exec_module(叫沒有)
    叫沒有.換根(母)
    for 相, f in 全.items():
        幹 = Path(相).stem
        if f.樹:
            for 行, 模, 名 in 叫沒有.查(根 / 相):
                記('叫了沒有的函式', f, 行, f'{模}.{名}', f'{模} 裡沒有 {名}')
            for x in ast.walk(f.樹):
                if isinstance(x, ast.FunctionDef) and x.name in 共用件:
                    記('共用的又寫一份', f, x.lineno, x.name, f'{x.name}：用 {共用件[x.name]}')
        是讀, 是家 = (幹 in 讀 or 幹 in 事, 家.search(相))
        if f.樹 and (相.startswith('概念/') or (幹.endswith('部件') and 幹 != '文法部件')):
            for 行, 式 in 比英文字(f):
                記('部件自己比英文字', f, 行, 式, 式[:90])
            for 名, 行, 段 in 不走協議(f):
                記(名, f, 行, 段, 段[:90])
            for 行, s in f.字串們():
                if 頭們 and isinstance(行, int) and (m := re.match('([一-龥]{1,3})｜', s)) and (m[1] not in 頭們):
                    記('行沒登記', f, 行, m[1], m[1] + '｜')
        for 行, d, _ in 字數表們(f):
            字 = [w for w in d if 數字樣.match(w.lower())]
            if len(字) >= 2 and len(字) * 2 >= len(d):
                for w in 字:
                    記('字數表', f, 行, w.lower(), w)
        for n in 沒定義的呼叫(f) if 方 else []:
            x, 在 = 找方言(方, None, n.func.id, len(n.args))
            if x or 在:
                記('方言還沒換', f, n.lineno, ast.unparse(n), ast.unparse(n))
        if f.樹 and 列小字的檔.search(相) and (not 幹.startswith('測試_')):
            for 行, 用處, 們 in 自己列小字(f, 母):
                記('零件自己列小字', f, 行, f"{用處}:{' '.join(們)}", f"{'、'.join(們)}（{用處}）")
        if not 幹.startswith('測試_'):
            for 行, 話 in 伸手拿的(f, 母) if f.樹 else ():
                記('伸手拿別人的內部', f, 行, 話, 話)
            for 行, 們 in 又開動詞表(f, 動作字):
                記('又開一張動詞表', f, 行, ' '.join(們), f"{'、'.join(們[:8])}{('…' if len(們) > 8 else '')}（{len(們)} 個字共用表都有）")
        if 是讀 or (f.樹 and 相.startswith('概念/') and (not 幹.startswith('測試_'))):
            if 類 is None:
                try:
                    類 = 查類別(母)
                except Exception as e:
                    print(f'（詞網載不進來，「列名單」這條沒查：{e!r}）')
                    類 = lambda w: set()
            for 行, s in f.字串們():
                c = C.defaultdict(set)
                for w in set(re.findall('(?<![\\\\\\[a-z-])[a-z]{3,}(?![a-z])', s.lower())):
                    for k in 類(w):
                        c[k].add(w)
                for k, ws in c.items():
                    if len(ws) >= 3:
                        for w in ws:
                            記('列名單', f, 行, f'{k}:{w}', w)
        if 是讀:
            for 行, s in f.字串們():
                if s.count('(?P<') >= 3:
                    記('整句樣板', f, 行, s, s[:90])
            for 行, s in f.字串們():
                for k, r in 表['通用詞'].items():
                    if 幹 in 讀 and re.search(r, s, re.I):
                        記('通用詞自己寫一份', f, 行, k, k)
                if isinstance(行, int) and len(s.split()) >= 7 and re.search('\\d', s) and re.search('[a-z][.?]$', s) and (not re.search('[\\\\(\\[|{]', s)):
                    記('把整題寫死在程式裡', f, 行, s, s[:70])
            if f.樹 and 幹 in 讀:
                for 碼, 話 in 偷看(f):
                    記('偷看', f, 碼, 話, 話)
        for 名, r in 規.items():
            if '式' not in r or (r['範圍'] == '讀者' and (not 是讀)) or 是家:
                continue
            if r['查在'] == '字':
                for 行, s in f.字串們():
                    if (m := re.search(r['式'], s)):
                        記(名, f, 行, m[0].lower(), m[0])
            elif f.樹:
                for i, l in enumerate(f.行, 1):
                    碼 = l.split('  #')[0]
                    if (m := re.search(r['式'], 碼)) and (not f.在自測(i)) and (not 碼.lstrip().startswith('#')) and (not any((a <= i <= b for a, b in _說明行(f)))):
                        記(名, f, i, 碼.strip(), 碼.strip()[:90])
        if f.樹:
            for 行, 名 in 寫兩次的表(f):
                記('同一張表寫兩次', f, 行, 名, f'{名} 整張設了兩次，前面那張不算數')
            if 零件的檔.search(相):
                for 行, 段 in 看全表(f):
                    記('零件看全表', f, 行, 段, 段[:90])
            for 行, 在, 名 in 同名的(f):
                記('同一層兩個同名函式', f, 行, f'{在}.{名}', f'{在} 裡的 {名} 寫了兩次，前面那個不會跑')
            if 拆名字的檔.search(相):
                for 名, 行, 段 in 又做一次文法(f):
                    記(名, f, 行, 段, 段[:90])
            for 行, s in f.字串們():
                if isinstance(行, int) and 寫死路徑.match(s):
                    記('路徑寫死', f, 行, s, s[:90])
            for 行, 話 in 自己載(f):
                記('載入沒走載入', f, 行, 話, 話)
            for 行, 話 in 自己擋(f):
                記('擋法各寫各的', f, 行, 話, 話)
            if 新路.search(相):
                for 行, 名 in 讀開關(f):
                    if 名 not in 表['開關准用']:
                        記('新路偷加開關', f, 行, 名, f'讀環境變數 {名}')
        if f.樹 and '/' not in 相:
            說 = ast.get_docstring(f.樹) or ''
            if not re.search('[A-Z][a-z]+ [a-z]+ .*[.?]', 說):
                記('新檔說明沒有例題', f, 1, '檔', 相)
        if f.樹 and 相.startswith('概念/') and (not 幹.startswith('測試_')) and (not re.search('從舊的搬：\\S|舊的沒有[^\\n：]*：\\S|舊的有 [^\\n]*重寫（[\\d-]+ 補查）', ast.get_docstring(f.樹) or '')):
            記('沒寫從哪支舊的搬', f, 1, '檔', 相)
    return 出

def _說明行(f):
    return [(n.lineno, n.end_lineno) for n in ast.walk(f.樹) if id(n) in f.說明]

def 行頭表(根: Path) -> tuple:
    p, 重 = (根 / '螺旋語版本表.json', [])
    if not p.exists():
        return ({}, 重)

    def 收(對):
        重.extend((k for k, c in C.Counter((k for k, _ in 對)).items() if c > 1))
        return dict(對)
    d = json.loads(p.read_text(encoding='utf-8'), object_pairs_hook=收)
    f = d['格式'][str(d['現行格式'])]
    return ({k: f['欄'].get(k) for k in f['行頭']}, 重)
列小字的檔 = re.compile('^(?:概念/|事實_|移轉部件\\.py$|文法部件\\.py$|看表\\.py$|讀者寫行\\.py$)')

def 自己列小字(f: 檔, 母: Path):
    檔們2 = [p for p in (母 / '基本' / '登記.json', Path(__file__).resolve().parents[1] / '基本' / '登記.json') if p.exists()]
    if not 檔們2:
        print('（基本/登記.json 找不到，「零件自己列小字」這條沒查）')
        return
    表 = json.loads(檔們2[0].read_text(encoding='utf-8'))['用處']
    用處 = {k: set(v) for k, v in 表.items() if isinstance(v, list) and len(v) > 1}
    for n in ast.walk(f.樹):
        if isinstance(n, (ast.Tuple, ast.Set, ast.List)) and len(n.elts) > 1 and all((isinstance(e, ast.Constant) and isinstance(e.value, str) for e in n.elts)) and (not f.在自測(n.lineno)):
            字 = {e.value.lower() for e in n.elts}
            名 = max(用處, key=lambda k: len(用處[k] & 字))
            同 = sorted(用處[名] & 字)
            if len(同) > 1 and len(同) * 2 >= len(字):
                yield (n.lineno, 名, 同)

def 共用動作字(母: Path) -> set:
    出 = set()
    for 名 in ('移轉_得失.jsonl', '移轉_不動帳.jsonl', '移轉_動詞列.jsonl'):
        for 根 in (母, Path(__file__).resolve().parents[1]):
            if (p := (根 / '英文階梯' / '概念表_分' / 名)).exists():
                出 |= {d['詞'].lower() for d in (json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.startswith('{')) if str(d.get('細類')).startswith('移轉·') and str(d.get('詞', '')).isascii()}
                break
    return 出

def 又開動詞表(f: 檔, 共用: set):
    for 行, s in f.字串們():
        字 = {w.strip().lower() for w in (s.split(' | ') if ' | ' in s else s.split() if re.fullmatch('[a-z]+(?: [a-z]+){3,}', s) else [])} - {''}
        同 = sorted(字 & 共用)
        if len(同) >= 4 and len(同) * 2 > len(字):
            yield (行, 同)

def 伸手拿的(f: 檔, 母: Path):
    我 = f.相.rsplit('/', 1)[-1][:-3].removeprefix('試算_')
    名 = {}

    def 是別支(模: str) -> bool:
        return 模.split('.')[-1].removeprefix('試算_') != 我 and (母 / (模.replace('.', '/') + '.py')).exists()
    for n in ast.walk(f.樹):
        if isinstance(n, ast.Import):
            名.update({a.asname or a.name.split('.')[0]: a.name for a in n.names})
        elif isinstance(n, ast.ImportFrom) and n.module and (not n.level):
            for a in n.names:
                名[a.asname or a.name] = f'{n.module}.{a.name}'
                if a.name.startswith('_') and 是別支(n.module):
                    yield (n.lineno, f"{n.module.split('.')[-1]}.{a.name}")
    for n in ast.walk(f.樹):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and (n.value.id in 名) and n.attr.startswith('_') and (not n.attr.startswith('__')) and 是別支(名[n.value.id]):
            yield (n.lineno, f"{名[n.value.id].split('.')[-1]}.{n.attr}")

def 比英文字(f: 檔):
    for n in ast.walk(f.樹):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and (getattr(n.func.value, 'id', '') == 're') and n.args and (not f.在自測(n.lineno)):
            式 = ast.unparse(n.args[0])
            if re.search('[a-z]{2,}', re.sub('\\\\\\\\?[a-zA-Z]|\\[[^\\]]*\\]|\\?P<[^>]*>|\\{[^}]*\\}|^[rf]+(?=[\'\\"])', '', 式)):
                yield (n.lineno, 式)

def 不走協議(f: 檔):
    for n in ast.walk(f.樹):
        行 = getattr(n, 'lineno', 0)
        if not 行 or f.在自測(行) or (not isinstance(n, ast.Call)):
            continue
        名 = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, 'id', '')
        首 = n.args[0].value if n.args and isinstance(n.args[0], ast.Constant) else None
        if 名 in ('split', 'rsplit', 'partition', 'rpartition') and 首 == '｜' or (名 == 'join' and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Constant) and (n.func.value.value == '｜')):
            yield ('自己拆行拼行', 行, ast.unparse(n))
        if 名 in ('取', '取欄', '看') and any((isinstance(a, ast.Constant) and a.value == '問' for a in n.args)):
            yield ('零件讀問行', 行, ast.unparse(n))
        if isinstance(n.func, ast.Attribute) and getattr(n.func.value, 'id', '') == 're' and any((isinstance(x, ast.Name) and x.id in ('句', '原句') or (isinstance(x, ast.Attribute) and x.attr in ('句', '原句')) for a in n.args[1:] for x in ast.walk(a))):
            yield ('回頭從原句找', 行, ast.unparse(n))

def 偷看(f: 檔):
    讀 = next((n for n in f.樹.body if isinstance(n, ast.FunctionDef) and n.name == '讀'), None)
    if 讀 and ([a.arg for a in 讀.args.args] != ['句'] or 讀.args.vararg or 讀.args.kwarg or 讀.args.kwonlyargs):
        yield (讀.lineno, '讀() 只能收一個參數：句')
    for n in ast.walk(f.樹):
        名 = n.attr if isinstance(n, ast.Attribute) else n.arg if isinstance(n, ast.arg) else ''
        if 名 in {'原題', '句們', '全文', '題文', '題身', '整題', '問句', '問題', '末句'} and (not f.在自測(n.lineno)):
            yield (n.lineno, f'碰到 {名}')
新路 = re.compile('^(?:概念/|基本/|描述入口|接基本行|走新入口|事實_|事實種類|補空格|問句還原|讀者寫行)')

def 讀開關(f: 檔):
    for n in ast.walk(f.樹):
        名 = None
        if isinstance(n, ast.Call) and n.args and re.search('(?:environ\\.get|\\bgetenv)$', ast.unparse(n.func)):
            名 = n.args[0]
        elif isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load) and ast.unparse(n.value).endswith('environ'):
            名 = n.slice
        elif isinstance(n, ast.Compare) and isinstance(n.ops[0], (ast.In, ast.NotIn)) and ast.unparse(n.comparators[0]).endswith('environ'):
            名 = n.left
        if 名 is not None and (not f.在自測(n.lineno)):
            yield (n.lineno, 名.value if isinstance(名, ast.Constant) else ast.unparse(名))

def 寫兩次的表(f: 檔):
    見 = set()
    for n in f.樹.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and any((isinstance(x, (ast.List, ast.Tuple, ast.Dict, ast.Set)) and len(getattr(x, 'elts', None) or getattr(x, 'keys', [])) >= 2 for x in ast.walk(n.value))):
            名 = n.targets[0].id
            if 名 in 見 and (not any((isinstance(x, ast.Name) and x.id == 名 for x in ast.walk(n.value)))):
                yield (n.lineno, 名)
            見.add(名)
零件的檔 = re.compile('^(?:概念/|事實_|問句還原|[^/]*讀者\\.py$)')
_全表 = {'帳', '前文', '前', '源們', '還有幾個', '抄來源'}

def 看全表(f: 檔):
    for n in ast.walk(f.樹):
        行 = getattr(n, 'lineno', 0)
        if not 行 or f.在自測(行):
            continue
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and (n.value.id == '看') and (n.attr in _全表):
            yield (行, ast.unparse(n))
        if isinstance(n, ast.Import) and any((a.name in ('指揮', '交模擬算') for a in n.names)) or (isinstance(n, ast.ImportFrom) and n.module in ('指揮', '交模擬算')):
            yield (行, ast.unparse(n))
拆名字的檔 = re.compile('^(?:概念/|描述入口|接基本行|走新入口|事實_|行成事實|是誰的|同名|補空格|換成問的單位)')

def 又做一次文法(f: 檔):
    for n in ast.walk(f.樹):
        行 = getattr(n, 'lineno', 0)
        if not 行 or f.在自測(行):
            continue
        if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Call) and (getattr(n.value.func, 'attr', '') in ('split', 'rsplit')) and (not (n.value.args and isinstance(n.value.args[0], ast.Constant) and (n.value.args[0].value not in (None, ' ')))):
            if ast.unparse(n.slice) in ('-1', '0', ':-1', '1:'):
                yield ('名字又拆一次', 行, ast.unparse(n))
        if isinstance(n, ast.Call):
            名 = getattr(n.func, 'attr', '') or getattr(n.func, 'id', '')
            有空格 = any((isinstance(a, ast.BinOp) and any((isinstance(x, ast.Constant) and isinstance(x.value, str) and (x.value[:1] == ' ' or x.value[-1:] == ' ') for x in ast.walk(a))) for a in n.args))
            if 名 == '詞頭' or (名 in ('endswith', 'startswith') and 有空格):
                yield ('名字又拆一次', 行, ast.unparse(n))
            if 名 in ('nlp', '_nlp'):
                yield ('句子又剖一次', 行, ast.unparse(n))
        if isinstance(n, ast.Attribute) and n.attr in ('dep_', 'pos_', 'tag_'):
            yield ('句子又剖一次', 行, ast.unparse(n))

def 同名的(f: 檔):
    for 層 in [f.樹, *(n for n in ast.walk(f.樹) if isinstance(n, ast.ClassDef))]:
        見 = set()
        for n in 層.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and (not any((re.search('\\.(?:setter|deleter|getter|register)\\b|overload', ast.unparse(x)) for x in n.decorator_list))) and (n.name != '_'):
                if n.name in 見:
                    yield (n.lineno, getattr(層, 'name', '最外層'), n.name)
                見.add(n.name)
交代期限 = '2026-12-27'

def 欠交代(d: dict, 今天: str) -> tuple:
    if d.get('預設'):
        return ('', False)
    if (缺 := [k for k in ('為什麼關', '哪天再看') if not str(d.get(k) or '').strip()]):
        return ('沒寫 ' + '、'.join(缺), 今天 > 交代期限)
    日 = str(d['哪天再看'])
    try:
        if time.strftime('%Y-%m-%d', time.strptime(日, '%Y-%m-%d')) != 日:
            raise ValueError
    except ValueError:
        return (f'哪天再看 寫「{日}」看不懂，要寫成 2026-12-27 這種', True)
    return (f"{日} 就該看了：{d['為什麼關']}", True) if 日 < 今天 else ('', False)

def 過期開關(根: Path, 今天: str) -> list:
    p = Path(根, '部件登記.json')
    if not p.is_file():
        return []
    出 = []
    for n, d in json.loads(p.read_text(encoding='utf-8')).get('部件', {}).items():
        欠, 擋 = 欠交代(d, 今天)
        if 擋:
            出.append({'規則': '開關過期', '檔': '部件登記.json', '行': n, '鍵': n, '話': f"{n}（{d.get('主人') or '沒寫主人'}）{欠}", '文': n})
    return 出

def 提交多的(庫, 檔們_: list, 今天: str='') -> list:
    import tempfile
    根 = Path(庫, '專案', '手搓算術', '語法模組').resolve()
    限 = [p.relative_to(根).as_posix() for p in (Path(x).resolve() for x in 檔們_) if p.is_relative_to(根) and p.exists()]
    if not 限:
        return []
    舊檔 = lambda 相: r.stdout if (r := subprocess.run(['git', '-C', str(根), 'show', 'HEAD:./' + 相], capture_output=True)).returncode == 0 else None
    with tempfile.TemporaryDirectory(prefix='守設計_') as t:

        def 放(相):
            if (b := 舊檔(相)) is not None:
                p = Path(t, 相)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b)
        放('描述入口.json')
        新讀 = set().union(*讀者名(根)) - set().union(*讀者名(Path(t)))
        限 += [p.relative_to(根).as_posix() for 幹 in sorted(新讀) for p in 根.glob(f'**/{幹}.py') if p.relative_to(根).as_posix() not in 限]
        for 相 in 限:
            放(相)
        過 = 過期開關(根, 今天 or time.strftime('%Y-%m-%d')) if any((x.endswith('.py') or x == '部件登記.json' for x in 限)) else []
        return 新多的(查(根, set(限)), 查(Path(t), set(限), 母=根, 名單=Path(t))) + 過

def 新多的(新: list, 舊: list) -> list:
    舊有, 舊頭 = ({x['檔'] for x in 舊}, {x['文'] for x in 舊 if x['規則'] == '一種行兩個意思'})
    新 = [x for x in 新 if (x['規則'] != '一種行兩個意思' or x['文'] in 舊頭 or x['鍵'].startswith('重:')) and (not (x['規則'] == '新檔說明沒有例題' and x['檔'] in 舊有))]
    鍵 = lambda x: (x['規則'], x['檔'], x['鍵'])
    總, 行 = (C.Counter(map(鍵, 舊)), C.Counter(((*鍵(x), x['文']) for x in 舊)))
    剩 = []
    for x in 新:
        if 行[(k := (*鍵(x), x['文']))]:
            行[k] -= 1
            總[鍵(x)] -= 1
        else:
            剩.append(x)
    出 = []
    for x in 剩:
        if 總[鍵(x)] > 0:
            總[鍵(x)] -= 1
        else:
            出.append(x)
    return 出

def 印(報: list) -> int:
    g = C.OrderedDict()
    for x in 報:
        g.setdefault(x['規則'], C.OrderedDict()).setdefault((x['檔'], x['行']), []).append(x['話'])
    擋 = 0
    for 名 in 規:
        if 名 not in g:
            continue
        r = 規[名]
        擋 += r['等級'] == '擋'
        print(f"\n[{r['等級']}] {名}：{len(g[名])} 處{('（能幫你換一部分，用 換）' if r.get('自動') else '')}\n  {r.get('誰', '使用者')}：{r['原話']}\n  改成：{r['改成']}")
        for (檔名, 行), 話 in list(g[名].items())[:40]:
            print(f"  - {檔名} {('L' + str(行) if isinstance(行, int) else 行)}｜{'、'.join(dict.fromkeys(話))[:110]}")
        if len(g[名]) > 40:
            print(f'  … 還有 {len(g[名]) - 40} 處')
    if not g:
        print('沒有違反設計')
    return 1 if 擋 else 0

def 換字數表(節, d: dict, 數詞) -> str | None:
    if set(d) <= {'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth'}:
        return None
    段 = []
    for w, v in d.items():
        名 = next((t for t in ('個', '十', '倍', '倍數詞', '分母值', '成組詞', '合稱', '冠') if w in getattr(數詞, t, {}) and getattr(數詞, t)[w] == v and (type(getattr(數詞, t)[w]) is type(v))), None)
        if 名 is None:
            return None
        if 段 and 段[-1][0] == 名:
            段[-1][1].append(w)
        else:
            段.append((名, [w]))

    def 寫(名, 字):
        return f"{{w: 數詞.{名}[w] for w in ({', '.join((json.dumps(w) for w in 字))},)}}"
    return 寫(*段[0]) if len(段) == 1 else '{' + ', '.join(('**' + 寫(*s) for s in 段)) + '}'

def 模組樣(根: Path, 名: str) -> dict:
    碼 = "import sys,json,types,re\nsys.path.insert(0,sys.argv[1])\nimport importlib\nm=importlib.import_module(sys.argv[2])\ndef 樣(v):\n return repr(sorted(v,key=repr)) if isinstance(v,(set,frozenset)) else v.pattern if isinstance(v,re.Pattern) else repr(v)\nprint('〔樣〕'+json.dumps({k:樣(v) for k,v in vars(m).items() if not k.startswith('__') and k!='數詞' and isinstance(v,(int,float,str,tuple,list,dict,set,frozenset,re.Pattern))},ensure_ascii=False))"
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-W', 'ignore', '-c', 碼, str(根), 名], cwd=根, capture_output=True, text=True, encoding='utf-8', timeout=300)
    行 = [l for l in r.stdout.split('\n') if l.startswith('〔樣〕')]
    return json.loads(行[0][3:]) if 行 else {'載不進來': r.stderr.strip()[-300:]}

def 跑測試(根: Path, 名: str) -> tuple:
    p = 根 / f'測試_{名}.py'
    if not p.exists():
        return ('無自測', [])
    try:
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-W', 'ignore', str(p)], cwd=根, capture_output=True, text=True, encoding='utf-8', timeout=900)
    except subprocess.TimeoutExpired:
        return ('失敗', ['跑超過 15 分鐘'])
    行 = [re.sub('\\d+(?:\\.\\d+)? ?(?:毫?秒|ms|s)\\b', '', l) for l in r.stdout.strip().split('\n')]
    return ('失敗', 行 + r.stderr.strip().split('\n')[-1:]) if r.returncode else ('通過', 行)

def 比測試(前: tuple, 後: tuple) -> str:
    if 後[0] == '失敗':
        return '自測沒過：' + '／'.join(後[1][-2:])[-160:]
    if 前[0] == '通過' and 前[1] != 後[1]:
        差 = next((f'{x}\u3000→\u3000{y}' for x, y in zip(前[1], 後[1]) if x != y), f'{len(前[1])} 行變 {len(後[1])} 行')
        return '自測結果變了：' + 差[:200]
    return ''

def 是正本(根: Path) -> bool:
    for p in [根, *根.parents]:
        if (p / '.git').exists():
            return (p / '.git').is_dir()
    return False

def 加匯入(文: str, 句們: list) -> str:
    樹 = ast.parse(文)
    已 = {ast.unparse(n) for n in 樹.body if isinstance(n, (ast.Import, ast.ImportFrom))}
    要 = [x for x in dict.fromkeys(句們) if x not in 已]
    if not 要:
        return 文
    首 = next((n.lineno for n in 樹.body if isinstance(n, (ast.Import, ast.ImportFrom)) and getattr(n, 'module', '') != '__future__'), None)
    行們 = 文.split('\n')
    位 = 首 - 1 if 首 else max([n.end_lineno for n in 樹.body if isinstance(n, ast.Expr) or getattr(n, 'module', '') == '__future__'], default=0)
    行們[位:位] = [x + '          # 守設計加的：都從共用的地方拿' for x in 要]
    return '\n'.join(行們)

def 撞名的(f: 檔, 匯: list) -> set:
    要 = {x.split(' import ')[-1].removeprefix('import ').split(' as ')[-1].strip() for x in 匯}
    用 = {n.id for n in ast.walk(f.樹) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} | {n.name for n in ast.walk(f.樹) if isinstance(n, (ast.FunctionDef, ast.ClassDef))} | {n.arg for n in ast.walk(f.樹) if isinstance(n, ast.arg)}
    return 要 & 用

def 試換(根: Path, 夾: Path, 相: str, f: 檔, 改: list, 匯: list, 方: bool) -> tuple:
    名, 在外層 = (Path(相).stem, '/' not in 相)

    def 不(因):
        return ([], [{'檔': 相, '行': x[5], '規則': x[4], '因': 因} for x in 改])
    if (撞 := 撞名的(f, 匯)):
        return 不(f"這支自己有東西也叫 {'、'.join(撞)}，換了會撞名，要人改")
    前樣, 前測 = ({}, ('無自測', []))
    if not 方:
        前樣, 前測 = (模組樣(根, 名) if 在外層 else {}, 跑測試(根, 名))
        if '載不進來' in 前樣:
            return 不('這支換之前就載不進來，不敢動：' + 前樣['載不進來'][-120:])
        if 前測[0] == '失敗':
            return 不('自測換之前就沒過，換了看不出是誰弄壞的，先修好再換：' + '／'.join(前測[1][-2:])[-160:])
    備 = 夾 / ('原檔_' + 相.replace('/', '_'))
    先 = f.路.read_bytes()
    if not 備.exists():
        備.write_bytes(先)
    體 = f.文.encode('utf-8')
    for 起, 迄, 新, *_ in sorted(改, reverse=True):
        體 = 體[:起] + 新.encode('utf-8') + 體[迄:]
    壞, 後測 = ('', ('無自測', []))
    try:
        f.路.write_text(加匯入(體.decode('utf-8'), 匯), encoding='utf-8', newline='\r\n' if b'\r\n' in 先 else '\n')
        後樣 = 模組樣(根, 名) if 在外層 else {}
        if 方:
            壞 = '換完載不進來：' + 後樣['載不進來'][-160:] if '載不進來' in 後樣 else ''
        elif 後樣 != 前樣:
            壞 = '換完表的內容變了：' + '、'.join((k for k in {*前樣, *後樣} if 前樣.get(k) != 後樣.get(k)))
        if not 壞:
            後測 = 跑測試(根, 名)
            壞 = 比測試(前測, 後測)
    except Exception as e:
        壞 = repr(e)
    if 壞:
        f.路.write_bytes(先)
        return 不('試換後改回去了。' + 壞)
    驗 = {'字數表': '值、型別、順序都一樣', '方言還沒換': '照方言表換，載得進來'}.get(改[0][4], '詞網帳 收的字比 nltk 少，請再跑你的題') + f'；自測：{後測[0]}'
    return ([{'檔': 相, '行': x[5], '規則': x[4], '原本': x[3], '換成': x[2], '備份': 備.name, '驗': 驗} for x in 改], [])

def 換(根: Path, 舊根: Path, 誰: str, 出夾: Path) -> int:
    if 是正本(根):
        print('這裡是主線正本，不給自動換。請在自己的工作樹或補丁套好的副本上跑。')
        return 2
    夾 = 出夾 / f"守設計報告_{time.strftime('%m%d_%H%M%S')}"
    夾.mkdir(parents=True)
    換了, 沒換 = ([], [])
    方, 舊們 = (方言們(根), 檔們(舊根))
    for 相, f in 檔們(根).items() if 方 else []:
        if 相 in 舊們 and 舊們[相].文 == f.文:
            continue
        改, 不, 匯 = 換方言(f, 方, 誰)
        沒換 += 不
        if 改:
            甲, 乙 = 試換(根, 夾, 相, f, 改, 匯, True)
            換了 += 甲
            沒換 += 乙
    sys.path.insert(0, str(根))
    import 數詞
    報 = 新多的(查(根), 查(舊根))
    報 = [x for x in 報 if x['規則'] != '方言還沒換' or not any(((y['檔'], y['規則'], y['行']) == (x['檔'], x['規則'], x['行']) for y in 沒換))]
    for 相 in dict.fromkeys((x['檔'] for x in 報 if 規[x['規則']].get('自動') and x['規則'] != '方言還沒換')):
        f, 名 = (檔(根, 相), Path(相).stem)
        該 = {(x['規則'], x['行']) for x in 報 if x['檔'] == 相}
        改 = []
        if f.樹 is None:
            沒換 += [{'檔': 相, '行': 行, '規則': 規名, '因': '資料檔不自動換，請搬到常識後改成去問'} for 規名, 行 in sorted(該, key=str) if 規[規名].get('自動')]
            continue
        位元 = [l.encode('utf-8') for l in f.行]
        起點 = [0]
        for b in 位元:
            起點.append(起點[-1] + len(b) + 1)
        for 行, d, n in 字數表們(f):
            if ('字數表', 行) not in 該:
                continue
            新 = 換字數表(n, d, 數詞)
            if 新 is None:
                沒換.append({'檔': 相, '行': 行, '規則': '字數表', '因': '共用的表沒有這些字，或同一個字的數字、寫法不一樣（third 是 3 還是 1/3；penny 1 是值 1 分還是 1 枚），要人決定：' + '、'.join((f'{w}={v}' for w, v in list(d.items())[:12]))})
            else:
                改.append((起點[n.lineno - 1] + n.col_offset, 起點[n.end_lineno - 1] + n.end_col_offset, 新, ast.unparse(n), '字數表', 行))
        for i, l in enumerate(f.行, 1):
            if ('直接查外面的詞網', i) in 該:
                if not (根 / f'測試_{名}.py').exists():
                    沒換.append({'檔': 相, '行': i, '規則': '直接查外面的詞網', '因': '詞網帳 收的字比 nltk 少，這支又沒有自測檔，換了不知道會不會變。請自己改成 from 詞網帳 import wn，再跑你的題'})
                elif (m := re.fullmatch('(\\s*)from nltk\\.corpus import wordnet(?: as (\\w+))?(\\s*(?:#.*)?)', l)):
                    新 = f'{m[1]}from 詞網帳 import wn' + (f" as {m[2] or 'wordnet'}" if (m[2] or 'wordnet') != 'wn' else '') + m[3]
                    改.append((起點[i - 1], 起點[i - 1] + len(位元[i - 1]), 新, l.strip(), '直接查外面的詞網', i))
                else:
                    沒換.append({'檔': 相, '行': i, '規則': '直接查外面的詞網', '因': '不是單純的匯入，要人改'})
        if 改:
            甲, 乙 = 試換(根, 夾, 相, f, 改, ['import 數詞'] if any((x[4] == '字數表' for x in 改)) else [], False)
            換了 += 甲
            沒換 += 乙
    if 換了:
        記方言(根, 誰, 換了)
    已 = {(x['檔'], x['規則'], x['行']) for x in 換了 + 沒換}
    剩 = [x for x in 報 if (x['檔'], x['規則'], x['行']) not in 已]
    指 = {相: hashlib.sha256((根 / 相).read_bytes()).hexdigest() for 相 in {x['檔'] for x in 換了}}
    果 = {'給': 誰, '時': time.strftime('%Y-%m-%d %H:%M'), '根': str(根), '換了': 換了, '沒換': 沒換, '還要你改': 剩, '換後指紋': 指, '讀了': not 換了}
    (夾 / '報告.json').write_text(json.dumps(果, ensure_ascii=False, indent=1), encoding='utf-8')
    文 = 報告文(果, 夾)
    (夾 / '報告.md').write_text(文, encoding='utf-8')
    print(文)
    碼 = 印(剩) if 剩 else 0
    return 1 if any((x['規則'] == '方言還沒換' for x in 沒換)) else 碼

def 報告文(果, 夾) -> str:
    出 = [f"摘要：【{果['給']}】守設計動了你的檔 {len({x['檔'] for x in 果['換了']})} 個、{len(果['換了'])} 處；{len(果['沒換'])} 處想換但沒把握，沒動；還有 {len(果['還要你改'])} 處要你自己改。", '']
    if 果['換了']:
        出.append('## 已經換掉的，請逐處看過')
        for x in 果['換了']:
            出 += [f"- {x['檔']} 原本第 {x['行']} 行（{x['規則']}）", f"  - 原本：`{x['原本'][:220]}`", f"  - 換成：`{x['換成'][:220]}`", f"  - 驗過：{x['驗']}"]
        出 += ['', f'''看完請跑：守設計.py 知道了 "{夾 / '報告.json'}"''', f'''不要這樣換：守設計.py 還原 "{夾 / '報告.json'}"''', '']
    if 果['沒換']:
        出 += ['## 沒有動，原因'] + [f"- {x['檔']} {('第 ' + str(x['行']) + ' 行' if isinstance(x['行'], int) else x['行'])}（{x['規則']}）：{x['因']}" for x in 果['沒換']] + ['']
    return '\n'.join(出)

def 還原(報告: Path) -> int:
    果 = json.loads(報告.read_text(encoding='utf-8'))
    根, 壞 = (Path(果['根']), 0)
    for 相, 備 in {x['檔']: x['備份'] for x in 果['換了']}.items():
        if hashlib.sha256((根 / 相).read_bytes()).hexdigest() != 果['換後指紋'][相]:
            print(f'{相}：換完之後你又改過，不敢蓋掉。原檔在 {報告.parent / 備}，請自己對')
            壞 = 1
            continue
        (根 / 相).write_bytes((報告.parent / 備).read_bytes())
        print(f'{相}：改回去了')
    果['讀了'] = True
    報告.write_text(json.dumps(果, ensure_ascii=False, indent=1), encoding='utf-8')
    return 壞

def 沒讀的(出夾: Path, 根: Path):
    for p in sorted(出夾.glob('守設計報告_*/報告.json')):
        果 = json.loads(p.read_text(encoding='utf-8'))
        if not 果['讀了'] and 果['根'] == str(根):
            print(f"！有一份換檔報告你還沒按「知道了」：{p}（{len(果['換了'])} 處，給 {果['給']}）")

def _改過的(根: Path, 舊根: Path) -> set:
    名們 = {p.relative_to(r).as_posix() for r in (根, 舊根) for 樣 in ('*.py', '*.json', '*/*.py') for p in r.glob(樣) if '__pycache__' not in p.parts}
    讀 = lambda p: p.read_bytes().replace(b'\r\n', b'\n') if p.exists() else None
    return {n for n in 名們 if 讀(根 / n) != 讀(舊根 / n)}

def 主(a: list) -> int:

    def 取(名, 預=None):
        return a[a.index(名) + 1] if 名 in a else 預
    if len(a) < 2 or a[0] not in ('看', '換', '還原', '知道了', '方言'):
        print(__doc__)
        return 2
    if a[0] == '還原':
        return 還原(Path(a[1]))
    if a[0] == '知道了':
        p = Path(a[1])
        果 = json.loads(p.read_text(encoding='utf-8'))
        果['讀了'] = True
        p.write_text(json.dumps(果, ensure_ascii=False, indent=1), encoding='utf-8')
        print('記下了')
        return 0
    if a[0] == '方言':
        return 看方言(Path(a[1]).resolve())
    根, 出夾 = (Path(a[1]).resolve(), Path(取('--放', os.getcwd())).resolve())
    沒讀的(出夾, 根)
    if a[0] == '換':
        if '--比' not in a or '--誰' not in a:
            print('換 要給 --比 <改之前的語法模組> 和 --誰 <你的編號>')
            return 2
        return 換(根, Path(取('--比')).resolve(), 取('--誰'), 出夾)
    舊根 = Path(取('--比')).resolve() if '--比' in a else None
    改的 = _改過的(根, 舊根) if 舊根 else None
    報 = 查(根, 改的)
    if '--比' not in a:
        報 = [x for x in 報 if x['規則'] != '一種行兩個意思' or x['鍵'].startswith('重:')]
    果 = 印(新多的(報, 查(舊根, 改的)) if 舊根 else 報)
    if '--比' in a:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import 誰自己認
        誰自己認.印提醒(誰自己認.比夾(根, Path(取('--比')).resolve()))
        import 有沒有現成
        有沒有現成.印(有沒有現成.比(根, Path(取('--比')).resolve()))
    return 果
if __name__ == '__main__':
    raise SystemExit(主(sys.argv[1:]))
