# -*- coding: utf-8 -*-
import collections, hashlib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv, sys.argv = (sys.argv, sys.argv[:1])
import 閱讀測驗v2 as V
sys.argv = _argv
Q, C = (V.Q, V.C)
UL = 'nvidia/nemotron-3-ultra-550b-a55b:free'
QW = 'qwen3-8b（ZeroGPU）'
OUT = HERE / 'result_D1.json'
停 = set('the a an and or but of to in on at for with from by is are was were be been has have had do does did how many much what who whom which that this these those it its he she they them his her their him you your we our i my me if then than each every per all some more less total there here will would can could should not no yes as so also after before when while into out up down over about'.split())
數詞 = '\\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|thousand|half|twice|double|triple|dozen|quarter|third)\\b'
_類 = {'錢': '\\$|\\b(dollars?|cents?|cost|costs|pay|paid|pays|price|prices|spend|spent|earn|earns|earned|sell|sold|charge|charges|fee|money|buy|bought|save|saved)\\b', '時間': '\\b(hours?|minutes?|days?|weeks?|months?|years?|mph|seconds?)\\b', '距離': '\\b(miles?|km|kilometers?|meters?|feet|mph|away|far|drive|drives|walk|walks)\\b', '年紀': '\\b(old|older|younger|age|ages|years old)\\b', '總數': '\\b(total|in all|altogether|together|sum|whole|remaining|rest)\\b'}
_代 = '\\b(it|they|them|he|she|his|her|their|its)\\b'

def 字根(句):
    s = 句.lower()
    根 = {Q._根(w) for w in re.findall('[a-z]+', s) if len(w) > 2 and w not in 停}
    根 |= {'類:' + k for k, r in _類.items() if re.search(r, s)}
    return 根

def 有數(句):
    return bool(re.search('\\d', 句) or re.search(數詞, 句.lower()))

def 相依(全句):
    問 = [i for i, s in enumerate(全句, 1) if '?' in s] or [len(全句)]
    已 = set(問)
    根 = set().union(*(字根(全句[i - 1]) for i in 問))
    while True:
        新 = {i for i, s in enumerate(全句, 1) if i not in 已 and 有數(s) and (字根(s) & 根 or (re.search(_代, s.lower()) and (i - 1 in 已 or i + 1 in 已)))}
        if not 新:
            return 已
        已 |= 新
        for i in 新:
            根 |= 字根(全句[i - 1])
_引 = re.compile('(\\w+)\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*[,)]')

def _鍵(pred, a, b):
    return (pred.strip().lower(), a.strip().lower(), b.strip().lower())

def 標答用到(卡):
    行們 = []
    for l in 卡:
        m = re.search('#(\\d+)\\s*$', l)
        行們.append((l, int(m.group(1)) if m else None))
    根 = [l for l, _ in 行們 if l.startswith('參考算法(') or (l.startswith('ask(') and re.search('\\b(mul|div|add|sub)\\(', l))]
    if not 根:
        return None
    引 = set()
    for l in 根:
        引 |= {_鍵(*m) for m in _引.findall(l.split('"')[0])}
    用 = set()
    while True:
        加 = False
        for i, (l, n) in enumerate(行們):
            if i in 用 or l.startswith(('ask(', '參考算法(')):
                continue
            m = _引.match(l)
            if m and _鍵(*m.groups()) in 引:
                用.add(i)
                加 = True
                引 |= {_鍵(*x) for x in _引.findall(l.split('"')[0][m.end():])}
        if not 加:
            break
    out = collections.defaultdict(bool)
    for i, (l, n) in enumerate(行們):
        if n is not None and (not l.startswith(('ask(', '參考算法('))):
            out[n] |= i in 用
    return dict(out)

def _讀b(模):
    return V._讀(V.檔(f'b|{模}'), {}).get(f'b|{模}', {})

def 跑qwen():
    AQ = V._接問()
    Qw, zerogpu = (AQ.Qw, AQ.zerogpu)

    def 問(p, 臂):
        k = Qw.指紋(p)
        if k in Qw.快:
            return re.sub('<think>.*?</think>', '', Qw.快[k]['回'] or '', flags=re.S).strip()
        if p not in Qw.待:
            Qw.待.append(p)
        raise AQ.待答()
    AQ.問 = 問
    樣 = V._讀(V.樣本檔, None)
    rows = 樣['rows']
    程 = V._讀(V.讀檔, {})['程式']
    目 = [p for p in rows if V.程式狀(程[f"{p['題']}#{p['句號']}"]) != '讀']
    key = f'b|{QW}'
    for 輪 in range(1, 11):
        Qw.待.clear()
        d = {}
        for p in 目:
            上文 = ' '.join(p['全句'][:p['句號']])
            try:
                行, 不, 步 = AQ.讀一句(上文, p['原句'], 'v7', 'qwen')
            except AQ.待答:
                continue
            except Exception as e:
                行, 不, 步 = (None, f'例外 {type(e).__name__}', [])
            d[f"{p['題']}#{p['句號']}"] = {'行': 行 or [], '不': 不, '問': sum((1 for s in 步 if '答' in s)), '步': 步}
        print(f"  第 {輪} 輪：答完 {len(d)}／{len(目)}，新題 {len(Qw.待)}，ZeroGPU 今天 {zerogpu._today_used()['今天秒數']} 秒", flush=True)
        V._存(V.檔(key), {key: d})
        if not Qw.待:
            break
        try:
            outs, _sk = zerogpu.ask_batch(list(Qw.待), max_new_tokens=Qw.設定['max_new_tokens'])
        except RuntimeError as e:
            print('  ZeroGPU 停：', e, flush=True)
            break
        with Qw.CACHE.open('a', encoding='utf-8') as f:
            for p, o in zip(Qw.待, outs):
                if o is None:
                    continue
                列 = {'指紋': Qw.指紋(p), '家': 'zerogpu', '模型': Qw.模型, '提示雜湊': hashlib.sha256(p.encode()).hexdigest()[:16], '設定': Qw.設定, '版': 'v7', '回': o}
                Qw.快[列['指紋']] = 列
                f.write(json.dumps(列, ensure_ascii=False) + '\n')

def 判():
    樣 = V._讀(V.樣本檔, None)
    rows = 樣['rows']
    程 = V._讀(V.讀檔, {})['程式']
    sid = lambda p: f"{p['題']}#{p['句號']}"
    目 = [p for p in rows if V.程式狀(程[sid(p)]) != '讀']
    R, _, _ = C.卡們()
    依 = {k: 相依(p['全句']) for p in rows for k in [p['題']]}
    金 = {k: 標答用到(R[k]) for k in 依}
    混 = collections.Counter()
    for p in rows:
        g = 金[p['題']]
        if g is None or p['句號'] not in g or '?' in p['原句']:
            continue
        混[('判相依' if p['句號'] in 依[p['題']] else '判不相依') + '／' + ('標答用到' if g[p['句號']] else '標答沒用到')] += 1
    臂們 = {'ultra': _讀b(UL), 'Qwen3-8B': _讀b(QW), '全否（對照）': _讀b('全否')}
    表 = {}
    for 名, B in 臂們.items():
        if not B:
            continue
        rs = [p for p in 目 if sid(p) in B]
        for 版 in ('v7 每句都問', 'v8 只問相依'):
            問 = (lambda p: True) if 版.startswith('v7') else lambda p: p['句號'] in 依[p['題']]
            取 = lambda p: B[sid(p)].get('行') or [] if 問(p) else []
            全, 逐 = V.量讀(rs, 取)
            用 = [p for p in rs if (金[p['題']] or {}).get(p['句號'])]
            用r, _ = V.量讀(用, 取)
            表[f'{名}｜{版}'] = {'句數': len(rs), '問題數': sum((B[sid(p)]['問'] for p in rs if 問(p))), '全部句': 全['總'], '標答用到的句': 用r['總']}
    U = 臂們['ultra']
    鎖 = 問格 = 0
    for v in U.values():
        for s in v.get('步', []):
            if '程式鎖' in s:
                鎖 += 1
            elif '答' in s:
                問格 += 1
    無格 = sum((1 for p in 目 if sid(p) in U and (not U[sid(p)]['步'])))
    品 = {'每句問幾題（v7）': round(問格 / max(1, len(U)), 2), '被程式鎖死沒問的格子比例': round(鎖 / max(1, 鎖 + 問格), 3), '沒有對應格型的句子比例': round(無格 / max(1, len(U)), 3)}
    例 = []
    for p in 目:
        g = (金[p['題']] or {}).get(p['句號'])
        if p['句號'] not in 依[p['題']] and g is False and (sid(p) in U):
            例.append({'題': p['題'], '句': p['原句'], '問句': [s for s in p['全句'] if '?' in s][:1], '卡行': p['卡行'][:2], 'ultra v7 步驟': U[sid(p)]['步'], 'ultra 讀成': U[sid(p)]['行']})
    out = {'相依判斷 vs 標答（400 句、可判的題）': dict(混), '臂': 表, '出題品質': 品, '例（v8 省下的問）': 例[:5]}
    V._存(OUT, out)
    print(json.dumps({k: v for k, v in out.items() if k != '例（v8 省下的問）'}, ensure_ascii=False, indent=1))
    print(json.dumps(例[:2], ensure_ascii=False, indent=1))
if __name__ == '__main__':
    {'qwen': 跑qwen, '判': 判}[sys.argv[1]]()
