# -*- coding: utf-8 -*-
import collections, copy, json, random, re, sys, time
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1]
V2 = MOD / '讀題整合研究' / 'A方向' / '閱讀測驗v2'
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', MOD / '分層', V2):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 閱讀測驗v2 as M
import 寫法對齊 as W
import 或呼叫 as O
import 解析 as J
import 題文正規
import 範圍守門 as 守門
from 分層 import 常識工具 as K
from 取題 import 是保留, 取
收據 = Path('__internal__/RESULT-293-refusal-cards.json')
ULTRA = 'nvidia/nemotron-3-ultra-550b-a55b:free'
MINI = 'minimaxai/minimax-m3.1-flash'
快檔 = HERE / '快取_minimax.json'
卡檔 = HERE / '卡檔_補漏讀.jsonl'
統計檔 = HERE / 'result_造卡.json'

def _讀(p, 空):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else 空

def _存(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')

def 題們(前=None):
    d = json.loads(收據.read_text(encoding='utf-8'))['明細']
    train = [k for k in d if re.fullmatch('train-[0-9]+', k)]
    ids = [k for k in sorted(train, key=lambda k: int(k.split('-')[1])) if not 157 <= int(k.split('-')[1]) <= 290 and (not 是保留(k)) and 守門.可用(k, d[k]['原題'])]
    if 前:
        ids = ids[:前]
    來 = {}
    for k in ids:
        try:
            x = 取(k)
        except KeyError:
            continue
        批 = x['批次']
        來[k] = (f'{批}_寫手A' if 批.startswith('批次') else Path(批).stem, x['卡'])
    return ({k: d[k] for k in ids}, 來, ids)

def 問ultra(全句):
    try:
        return O.問(ULTRA, M.提示a(全句), 上限=700)
    except O.額度用完 as e:
        print('ultra 額度用完：', e)
        raise

def 問mini(全句, 快):
    k = '\n'.join(全句)
    if 快.get(k):
        return 快[k]
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    提示 = M.提示a(全句)
    ok, _p, _why = O.PRIV.check(提示)
    if not ok:
        return None
    o = None
    for _ in range(3):
        try:
            time.sleep(random.uniform(2.0, 4.0))
            o = pool.ask('nvidia', 提示, model=MINI, max_tokens=2000, timeout=240, no_think=True)
            if o:
                o = re.sub('<think>.*?</think>', '', o, flags=re.S).strip()
            break
        except Exception as e:
            print('  nim 重試：', type(e).__name__, str(e)[:80], flush=True)
            time.sleep(random.uniform(10, 30))
    if o:
        快[k] = o
    return o

def 全快():
    快 = {}
    for f in sorted(HERE.glob('快取_minimax*.json')):
        快.update(_讀(f, {}))
    return 快

def 讀(前=None, 家='兩', 檔名=None):
    d, _, ids = 題們(前)
    快 = 全快()
    寫檔 = HERE / (檔名 or 快檔.name)
    自 = _讀(寫檔, {})
    t0 = time.time()
    for i, k in enumerate(ids, 1):
        全句 = 題文正規.切句(d[k]['原題'], '縮寫合併')
        if 家 in ('兩', 'u'):
            try:
                問ultra(全句)
            except O.額度用完:
                break
        if 家 in ('兩', 'm') and (not 快.get('\n'.join(全句))):
            o = 問mini(全句, 自)
            if o:
                快['\n'.join(全句)] = o
        if i % 10 == 0:
            if 家 != 'u':
                _存(寫檔, 自)
            print(f'  讀{家} {i}/{len(ids)} {time.time() - t0:.0f}s', flush=True)
    if 家 != 'u':
        _存(寫檔, 自)

def 本體(line):
    s = str(line).strip()
    try:
        k = J._body_end(s)
    except Exception:
        k = len(s)
    return s[:k].strip().rstrip('.').strip()

def 正規(line):
    b = 本體(line).lower()
    b = re.sub('\\s+', '', b)
    return b

def 家行(回, 全句):
    if not 回:
        return {}
    改 = M.拆a(回, len(全句))
    行 = M.轉a(改)
    全行 = [l for v in 行.values() for l in v]
    原文 = ' '.join(全句)
    out = {}
    for n, ls in 行.items():
        n = int(n)
        out[n] = [W.對齊一行(l, W.規則們 + W.修補們, 全句[n - 1] if n <= len(全句) else '', 原文, 全行)[0] for l in ls]
    return out

def 常識行(卡):
    out = []
    for l in 卡 or []:
        if '常識' not in l or l.lstrip().startswith(('ask(', '參考算法(')):
            continue
        p = K.解析(l)
        if p is None:
            continue
        r = K.查(p[0], p[1], p[3])
        if r is None:
            continue
        v = r[0]
        out.append(f"have({p[0]}, {p[1]}, {(v.numerator if v.denominator == 1 else f'{v.numerator}/{v.denominator}')}, {p[3]}). 常識")
    return out
_數詞 = {'half': '1/2', 'twice': '2', 'double': '2', 'thrice': '3', 'triple': '3', 'quarter': '1/4', 'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10', 'eleven': '11', 'twelve': '12', 'fifteen': '15', 'twenty': '20', 'thirty': '30', 'forty': '40', 'fifty': '50', 'hundred': '100', 'dozen': '12'}

def _值(s):
    try:
        return F(s.replace(',', ''))
    except Exception:
        return None

def 缺數(原題, 行們):
    有 = set()
    for l in 行們:
        b = 本體(l)
        for m in re.finditer('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', b):
            v = _值(m.group(0))
            if v is not None:
                有.add(v)
        for w, v in _數詞.items():
            if re.search(f'\\b{w}\\b', b, re.I):
                有.add(F(v))
    缺 = []
    for m in re.finditer('\\$?(\\d[\\d,]*(?:\\.\\d+)?)(%?)|\\b(' + '|'.join(_數詞) + ')\\b', 原題, re.I):
        if m.group(1):
            v = _值(m.group(1))
            候 = {v, v / 100} if v is not None and m.group(2) else {v}
        else:
            if m.group(3).lower() == 'one':
                continue
            v = F(_數詞[m.group(3).lower()])
            候 = {v}
        if v is not None and (not 候 & 有):
            缺.append(m.group(0))
    return 缺

def 一題(k, x, 卡, 快):
    全句 = 題文正規.切句(x['原題'], '縮寫合併')
    u = O.問(ULTRA, M.提示a(全句), 上限=700)
    m = 快.get('\n'.join(全句))
    U, Mm = (家行(u, 全句), 家行(m, 全句))
    程 = list(x.get('讀出事實') or [])
    程句 = {int(n) for l in 程 for n in re.findall('#\\s*(\\d+)\\s*$', l)}
    補 = []
    記 = []
    for s in x.get('沒讀句') or []:
        n = int(s['句號'])
        if n in 程句:
            記.append({'句號': n, '狀': '程式已讀'})
            continue
        a, b = (U.get(n, []), Mm.get(n, []))
        if not a or not b:
            記.append({'句號': n, '狀': '有一家沒讀', 'ultra': a, 'minimax': b})
            continue
        if sorted(map(正規, a)) != sorted(map(正規, b)):
            記.append({'句號': n, '狀': '兩家不一致', 'ultra': a, 'minimax': b})
            continue
        原句 = s['原句'].replace('"', "'")
        新 = [f'{本體(l)}. "{原句}" #{n}' for l in a]
        補 += 新
        記.append({'句號': n, '狀': '收', '行': 新})
    所求 = (x.get('入口所求') or '').strip()
    卡新 = 程 + 補 + 常識行(卡)
    完整 = all((e['狀'] in ('收', '程式已讀') for e in 記))
    缺 = 缺數(x['原題'], 卡新)
    完整 = 完整 and (not 缺)
    if 所求 and 完整:
        q = x.get('所求原句', '').replace('"', "'")
        卡新.append(f'ask({所求}). "{q}"')
    return {'卡': 卡新, '補': 補, '記': 記, '有所求': bool(所求), '完整': 完整, '缺數': 缺, '回': {'ultra': u, 'minimax': m}, '全句': 全句}

def 造卡(前=None):
    d, 來, ids = 題們(前)
    O.只快取 = True
    快 = 全快()
    統 = collections.Counter()
    題統 = collections.Counter()
    逐 = {}
    with 卡檔.open('w', encoding='utf-8') as f:
        for k in ids:
            r = 一題(k, d[k], 來.get(k, ('', []))[1], 快)
            for e in r['記']:
                統[e['狀']] += 1
            題統['有補行'] += bool(r['補'])
            題統['有所求'] += r['有所求']
            題統['題'] += 1
            題統['漏讀句全補齊且有所求'] += r['完整'] and r['有所求']
            逐[k] = {'記': r['記'], '卡': r['卡']}
            f.write(json.dumps({'題號': k, '卡': r['卡']}, ensure_ascii=False) + '\n')
    _存(統計檔, {'題數': len(ids), '漏讀句': dict(統), '題': dict(題統), '兩家一致收件率': round(統['收'] / max(1, 統['收'] + 統['兩家不一致']), 3), '逐題': 逐})
    print('題', len(ids), dict(題統), '漏讀句', dict(統))
    print('ids=' + ','.join(ids))

def _換文(s, 表):
    return re.sub('(?<![\\w./])(\\d+)(?![\\w/])', lambda m: 表.get(m.group(1), m.group(1)), s)

def 變形(ids):
    d, 來, _ = 題們()
    if any((k not in d for k in ids)):
        raise SystemExit('指定題號不全在可用的開發題內')
    快 = 全快()
    out = {}
    c = collections.Counter()
    for k in ids:
        x = d[k]
        表 = M.換表(x['原題'])
        if not 表:
            out[k] = '換不了'
            c['換不了'] += 1
            continue
        O.只快取 = True
        r0 = 一題(k, x, 來.get(k, ('', []))[1], 快)
        x2 = copy.deepcopy(x)
        x2['原題'] = _換文(x['原題'], 表)
        if not 守門.可用(k, x2['原題']):
            out[k] = '變形範圍拒'
            c['變形範圍拒'] += 1
            continue
        for s in x2.get('沒讀句') or []:
            s['原句'] = _換文(s['原句'], 表)
        x2['讀出事實'] = [M._換(l, 表) for l in x.get('讀出事實') or []]
        全句 = 題文正規.切句(x2['原題'], '縮寫合併')
        O.只快取 = False
        try:
            問ultra(全句)
        except O.額度用完:
            break
        問mini(全句, 快)
        O.只快取 = True
        r1 = 一題(k, x2, 來.get(k, ('', []))[1], 快)
        期 = sorted((正規(M._換(本體(l), 表)) for l in r0['補']))
        得 = sorted((正規(本體(l)) for l in r1['補']))
        判 = '過' if 期 == 得 and r1['完整'] == r0['完整'] else '不過'
        c[判] += 1
        out[k] = {'判': 判, '表': 表, '原補': r0['補'], '變形補': r1['補'], '變形記': r1['記'], '變形題': x2['原題']}
        print(k, 判, flush=True)
    _存(HERE / '快取_minimax_變形.json', {k: v for k, v in 快.items()})
    _存(HERE / 'result_變形.json', {'統計': dict(c), '逐題': out})
    print(dict(c))

def 看(k):
    d, 來, _ = 題們()
    if k not in d:
        raise SystemExit('指定題號不在可用的開發題內')
    O.只快取 = True
    r = 一題(k, d[k], 來.get(k, ('', []))[1], 全快())
    print('原題：', d[k]['原題'])
    print('程式讀出：', d[k]['讀出事實'])
    print('入口所求：', d[k]['入口所求'])
    print('--- ultra 回：\n', r['回']['ultra'])
    print('--- minimax 回：\n', r['回']['minimax'])
    print('--- 記：', json.dumps(r['記'], ensure_ascii=False, indent=1))
    print('--- 卡：', json.dumps(r['卡'], ensure_ascii=False, indent=1))
    print('--- 正版卡事實（參照）：', json.dumps(d[k]['卡事實'], ensure_ascii=False, indent=1))

def _v4():
    sys.path.insert(0, str(MOD / '讀題整合研究' / '互轉中樞'))
    import v4讀
    return v4讀

def 一題v4(k, x, 卡):
    V = _v4()
    全句 = 題文正規.切句(x['原題'], '縮寫合併')
    程 = list(x.get('讀出事實') or [])
    程句 = {int(n) for l in 程 for n in re.findall('#\\s*(\\d+)\\s*$', l)}
    補 = []
    記 = []
    for s in x.get('沒讀句') or []:
        n = int(s['句號'])
        if n in 程句:
            記.append({'句號': n, '狀': '程式已讀'})
            continue
        句 = 全句[n - 1] if 0 < n <= len(全句) else s['原句']
        行 = V.讀_v4(句, x['原題'], n, 全句, 題號=k, 守門=False) or V.讀_v4(s['原句'], x['原題'], n, 全句, 題號=k, 守門=False)
        if not 行:
            記.append({'句號': n, '狀': 'v4沒讀'})
            continue
        外 = V.外來數(s['原句'], 行)
        if 外:
            記.append({'句號': n, '狀': '外來數擋下', 'v4': 行, '外來數': 外})
            continue
        行 = [l for l in 行 if not l.lstrip().startswith('ask(')]
        if not 行:
            記.append({'句號': n, '狀': 'v4只讀出所求'})
            continue
        原句 = s['原句'].replace('"', "'")
        新 = [f'{本體(l)}. "{原句}" #{n}' for l in 行]
        補 += 新
        記.append({'句號': n, '狀': '收', '行': 新})
    所求 = (x.get('入口所求') or '').strip()
    卡新 = 程 + 補 + 常識行(卡)
    缺 = 缺數(x['原題'], 卡新)
    完整 = all((e['狀'] in ('收', '程式已讀') for e in 記)) and (not 缺)
    if 所求 and 完整:
        q = x.get('所求原句', '').replace('"', "'")
        卡新.append(f'ask({所求}). "{q}"')
    return {'卡': 卡新, '補': 補, '記': 記, '有所求': bool(所求), '完整': 完整, '缺數': 缺}

def 造卡v4():
    d, 來, ids = 題們()
    V = _v4()
    ids = [k for k in ids if k not in V.訓練題號()]
    統 = collections.Counter()
    題統 = collections.Counter()
    逐 = {}
    with (HERE / '卡檔_補漏讀_v4.jsonl').open('w', encoding='utf-8') as f:
        for k in ids:
            r = 一題v4(k, d[k], 來.get(k, ('', []))[1])
            for e in r['記']:
                統[e['狀']] += 1
            題統['題'] += 1
            題統['有補行'] += bool(r['補'])
            題統['漏讀句全補齊且有所求'] += r['完整'] and r['有所求']
            逐[k] = {'記': r['記'], '卡': r['卡']}
            f.write(json.dumps({'題號': k, '卡': r['卡']}, ensure_ascii=False) + '\n')
    原 = {json.loads(l)['題號']: l for l in 卡檔.read_text(encoding='utf-8').splitlines() if l.strip()}
    (HERE / '卡檔_補漏讀_兩家_v4題.jsonl').write_text(''.join((原[k] + '\n' for k in ids if k in 原)), encoding='utf-8')
    (HERE / 'ids_v4.txt').write_text(','.join(ids), encoding='utf-8')
    _存(HERE / 'result_造卡_v4.json', {'題數': len(ids), '漏讀句': dict(統), '題': dict(題統), '逐題': 逐})
    print('題', len(ids), dict(題統), '漏讀句', dict(統))
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit()
    if a[0] == '造卡v4':
        造卡v4()
        sys.exit()
    n = int(a[1]) if len(a) > 1 and a[1].isdigit() else None
    {'讀': lambda: 讀(n), '讀u': lambda: 讀(n, 'u'), '讀m': lambda: 讀(n, 'm', '快取_minimax_2.json'), '造卡': lambda: 造卡(n), '看': lambda: 看(a[1]), '變形': lambda: 變形(a[1].split(','))}[a[0]]()
