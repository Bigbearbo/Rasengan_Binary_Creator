# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import subprocess
import sys
import time
from fractions import Fraction
這 = os.path.dirname(os.path.abspath(__file__))
M = '__internal__/語法模組'
if M not in sys.path:
    sys.path.insert(0, M)
if 這 not in sys.path:
    sys.path.insert(1, 這)
os.environ.setdefault('結果沿用', '0')
os.environ.setdefault('讀不懂自動報', '0')
參賽 = {}
全域工具 = {'思考迴圈': ('思考迴圈', None), '事件框架': ('事件框架', '讀'), '指稱連回': ('指稱連回', '縮寫連回')}

def 登記(名, 吐, 檔們):
    參賽[名] = {'吐': 吐, '檔': 檔們}
_叫 = collections.Counter()

def _包工具():
    import importlib
    for 名, (模, 函) in 全域工具.items():
        try:
            m = importlib.import_module(模)
        except Exception:
            continue
        函們 = [函] if 函 else [n for n in ('解', '思考', '跑', '求解') if callable(getattr(m, n, None))]
        for f名 in 函們:
            原 = getattr(m, f名, None)
            if not callable(原) or getattr(原, '_比賽包', False):
                continue

            def 包(*a, _原=原, _名=名, **k):
                _叫[_名] += 1
                return _原(*a, **k)
            包._比賽包 = True
            setattr(m, f名, 包)

def _值字(v):
    if v is None:
        return None
    try:
        f = Fraction(str(v))
        return str(int(f)) if f == int(f) else str(float(f))
    except (ValueError, ZeroDivisionError):
        return str(v)

def 讀解吐(題, 底):
    import 因果模擬轉接 as TJ
    r = TJ.讀(題)
    主 = r.get('主') or {}
    v = 主.get('value') if isinstance(主, dict) else None
    return {'答': _值字(v), '判': '答' if v is not None else '拒', '表': r.get('表'), '說': (r.get('未轉因') or '')[:80]}

def 樹吐(題, 底):
    import 三線_造表線 as Z
    z = Z.造表(題)
    return {'答': _值字(z.get('值')), '判': '答' if z.get('值') is not None else '拒', '表': z.get('表'), '說': str(z.get('說') or '')[:80]}
登記('讀解', 讀解吐, ['英文讀解.py', '英文讀解_比率表.py', '因果模擬轉接.py'])
登記('樹', 樹吐, ['三線_造表線.py', '造表線/造表2.py'])

def 共用底(題):
    import 吸附寫表 as W
    w = W.寫表(題)
    try:
        import 吸附 as 吸
        r = 吸.讀(題)
        概 = sorted({k['概念'] for k in r['關係'][:-1]}) if r['關係'] else []
        問 = r['關係'][-1]['概念'] if r['關係'] and r['關係'][-1].get('問') else '?'
        關數 = len(r['關係'])
    except Exception:
        概, 問, 關數 = ([], '?', 0)
    分類 = w['路'] if w['路'] != '帳' else '＋'.join(概) + '→問' + 問 if 概 else '未分類'
    覆蓋 = 1.0 if w['表'] else 0.0 if not 關數 else max(0.0, 1 - len(w['缺']) / 關數)
    return {'表': w['表'], '草表': w.get('草表'), '缺': w['缺'], '分類': 分類, '覆蓋': 覆蓋}

def 模擬(表):
    if not 表:
        return {'判': '無表', '答': None, '因': ''}
    import 因果模擬 as CS
    try:
        結 = CS.模擬(表)
    except Exception as e:
        return {'判': '例外', '答': None, '因': f'{type(e).__name__}: {str(e)[:80]}'}
    if not 結:
        return {'判': '無結果', '答': None, '因': ''}
    r0 = 結[0]
    return {'判': r0.get('判'), '答': _值字(r0.get('值')) if r0.get('判') == '答' else None, '因': str(r0.get('拒因') or '')[:80]}

def _名對(表):
    out = {}
    for l in (表 or '').splitlines():
        m = re.match('\\s*名\\s+(\\S+)\\s*=\\s*([^;#]+)', l)
        if m:
            out[m.group(1)] = m.group(2).strip().lower()
    return out

def 合併(底表, 線表們):
    if not 底表:
        return (None, [])
    底名 = {v: k for k, v in _名對(底表).items()}
    已有 = {}
    for l in 底表.splitlines():
        m = re.match('t0 量\\((\\S+), (\\S+), ([^)#]+)\\)', l.strip())
        if m:
            已有[m.group(1), m.group(2)] = m.group(3).strip()
    補, 衝 = ([], [])
    問行 = [l for l in 底表.splitlines() if l.startswith('問 ')]
    主體 = [l for l in 底表.splitlines() if not l.startswith('問 ')]
    for 線, 表 in 線表們.items():
        if not 表:
            continue
        對 = {k: 底名.get(v) for k, v in _名對(表).items()}
        for l in 表.splitlines():
            m = re.match('t0 量\\((\\S+), (\\S+), (?:[A-Za-z]\\w*=)?([\\d./]+)\\)', l.strip())
            if not m:
                continue
            e, x, v = (對.get(m.group(1)), 對.get(m.group(2)), m.group(3))
            if not e or not x:
                continue
            if (e, x) in 已有:
                if 已有[e, x] != v and (not re.search('[A-Za-z]', 已有[e, x])):
                    衝.append(f'{e}.{x}@t0：共用底 {已有[e, x]}／{線} {v}')
                continue
            補.append(f't0 量({e}, {x}, {v}) # 由 {線} 補')
            已有[e, x] = v
    return ('\n'.join(主體 + 補 + 問行), 衝)

def 判(答, 標們):
    if 答 is None:
        return '拒'
    for t in 標們:
        try:
            if abs(float(Fraction(str(答))) - float(Fraction(str(t).replace(',', '')))) < 1e-06:
                return '對'
        except (ValueError, ZeroDivisionError):
            if str(答).strip().lower() == str(t).strip().lower():
                return '對'
    return '錯'

def 跑一題(d):
    題 = d['題']
    標們 = [str(x) for x in d.get('可接受') or [d['標']] if str(x) != '拒']
    底 = 共用底(題)
    rec = {'題': 題, '標': d['標'], '集': d.get('集'), '分類': 底['分類'], '覆蓋': 底['覆蓋'], '線': {}}
    線表們 = {}
    for 名, 線 in 參賽.items():
        _叫.clear()
        t0 = time.time()
        try:
            o = 線['吐'](題, 底)
        except Exception as e:
            o = {'答': None, '判': '拒', '表': None, '說': f'例外 {type(e).__name__}'}
        工具 = sorted(_叫)
        模 = 模擬(o.get('表'))
        線表們[名] = o.get('表')
        rec['線'][名] = {'自答': o.get('答'), '自判': 判(o.get('答'), 標們), '表答': 模['答'], '表判': 判(模['答'], 標們) if 模['判'] in ('答',) else '無表' if 模['判'] == '無表' else '拒', '表因': 模['因'], '工具': 工具, '秒': round(time.time() - t0, 2), '說': o.get('說')}
    合表, 衝 = 合併(底['表'], 線表們)
    合 = 模擬(合表)
    底模 = 模擬(底['表'])
    rec['底答'], rec['底判'] = (底模['答'], 判(底模['答'], 標們) if 底模['判'] == '答' else '無表' if 底模['判'] == '無表' else '拒')
    rec['合答'], rec['合判'], rec['衝突'] = (合['答'], 判(合['答'], 標們) if 合['判'] == '答' else '無表' if 合['判'] == '無表' else '拒', 衝)
    try:
        import 吸附 as _吸
        y = _吸.解(題)
        rec['吸附解答'] = _值字(y.get('值')) if y and y.get('值') is not None else None
    except Exception:
        rec['吸附解答'] = None
    rec['表吸不同'] = rec['吸附解答'] is not None and rec['底答'] != rec['吸附解答']
    return rec

def 好改(檔們, 天=7):
    次, 行 = (0, 0)
    for f in 檔們:
        p = subprocess.run(['git', '-C', M, 'log', f'--since={天} days ago', '--numstat', '--format=@%h', '--', f], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
        次 += p.count('@')
        for l in p.splitlines():
            m = re.match('(\\d+)\\s+(\\d+)\\s', l)
            if m:
                行 += int(m.group(1)) + int(m.group(2))
    return {'近7天提交': 次, '改動行': 行}

def 題集(檔們=None):
    import importlib.util
    spec = importlib.util.spec_from_file_location('全掃', M + '/工具/吸附層全掃.py')
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    out = []
    if 檔們:
        for p in 檔們:
            for d in T.讀檔(__import__('pathlib').Path(p)):
                out.append(dict(d, 集=os.path.basename(p)))
        return out
    for 名, 列 in T.預設題():
        if 名 in ('公開集', '隨機開發'):
            continue
        out += [dict(d, 集=名) for d in 列]
    g = '__internal__/英文小學_Gemini_1214b.jsonl'
    if os.path.exists(g):
        for l in open(g, encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                out.append({'題': d['題目'], '標': d['標答'], '集': 'Gemini_1214b'})
    return out

def _片(arg):
    片, 共, 題們 = arg
    _包工具()
    out = []
    for i, d in enumerate(題們):
        if i % 共 == 片:
            out.append(跑一題(d))
    try:
        import 三線_造表線 as Z
        Z.收工()
    except Exception:
        pass
    return out

def _讀解自有規則():
    try:
        原 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文讀解_實現性.py'), encoding='utf-8').read()
    except OSError:
        return '讀解自有實現性規則：讀不到 英文讀解_實現性.py'
    開關們 = sorted(set(re.findall('os\\.environ\\.get\\("(實現性[^"]*)"', 原)))
    return f"讀解自有實現性規則 {len(開關們)} 條（{'、'.join(開關們)}；同義已補進吸附的照留，第 3 步隨讀解答案出口退役）"

def 出表(recs, 出夾):
    線們 = list(參賽)
    L = [f"# 比賽表（{time.strftime('%m-%d %H:%M')}，{len(recs)} 題）", '', '欄位：自＝該線自己的答案；表＝因果模擬用該線事實算；合＝共用底＋各線靜態事實合併後因果模擬。', '']
    L.append('| 線 | 自 對／錯／拒 | 表 對／錯／拒（無表） | 獨有對 | 叫全域工具題數（叫了後對） | 近7天提交／改動行 |')
    L.append('|---|---|---|---|---|---|')
    for 線 in 線們:
        c自 = collections.Counter((r['線'][線]['自判'] for r in recs))
        c表 = collections.Counter((r['線'][線]['表判'] for r in recs))
        獨 = sum((1 for r in recs if r['線'][線]['自判'] == '對' and all((r['線'][o]['自判'] != '對' for o in 線們 if o != 線))))
        叫 = [r for r in recs if r['線'][線]['工具']]
        叫對 = sum((1 for r in 叫 if r['線'][線]['自判'] == '對'))
        g = 好改(參賽[線]['檔'])
        L.append(f"| {線} | {c自['對']}／{c自['錯']}／{c自['拒']} | {c表['對']}／{c表['錯']}／{c表['拒']}（{c表['無表']}） | {獨} | {len(叫)}（{叫對}） | {g['近7天提交']}／{g['改動行']} |")
    c底 = collections.Counter((r['底判'] for r in recs))
    c合 = collections.Counter((r['合判'] for r in recs))
    覆 = sum((r['覆蓋'] for r in recs)) / max(1, len(recs))
    L += ['', f"共用底（吸附＋集合，不算勝負）：覆蓋率 平均 {覆:.0%}、寫滿 {sum((1 for r in recs if r['覆蓋'] == 1.0))} 題；共用底表 對／錯／拒 {c底['對']}／{c底['錯']}／{c底['拒'] + c底['無表']}", f"合併表：對／錯／拒 {c合['對']}／{c合['錯']}／{c合['拒'] + c合['無表']}；有衝突格 {sum((1 for r in recs if r['衝突']))} 題", f"事實表 vs 吸附.解 不同：{sum((1 for r in recs if r.get('表吸不同')))} 題（吸附.解 有答 {sum((1 for r in recs if r.get('吸附解答') is not None))} 題；第 3 步驗收＝歸 0，吸附.解 出口才退役）", _讀解自有規則(), '']
    工具計 = collections.Counter(((線, t) for r in recs for 線 in 線們 for t in r['線'][線]['工具']))
    L += ['全域工具叫用（題數）：' + '；'.join((f'{線}·{t} {n}' for (線, t), n in sorted(工具計.items()))), '']
    分 = collections.defaultdict(list)
    for r in recs:
        分[r['分類']].append(r)
    列們 = []
    for k, rs in 分.items():
        行 = {'分類': k, '題數': len(rs)}
        for 線 in 線們:
            c = collections.Counter((r['線'][線]['自判'] for r in rs))
            行[線] = c
        行['有錯'] = any((行[線]['錯'] for 線 in 線們))
        列們.append(行)
    列們.sort(key=lambda x: (not x['有錯'], -x['題數']))
    L += ['## 分類×線（有錯答的分類排最前面＝先除）', '', '| 分類 | 題數 | ' + ' | '.join((f'{線} 對／錯／拒' for 線 in 線們)) + ' |', '|---|---|' + '---|' * len(線們)]
    for 行 in 列們[:80]:
        L.append(f"| {行['分類'][:60]} | {行['題數']} | " + ' | '.join((f"{行[線]['對']}／{行[線]['錯']}／{行[線]['拒']}" for 線 in 線們)) + ' |')
    建議 = {}
    for 行 in 列們:
        n = 行['題數']
        錯率 = {線: 行[線]['錯'] / n for 線 in 線們}
        if n < 5:
            建議[行['分類']] = {'選': '不選、讓位', '因': '題數 <5', '題數': n, '錯率': 錯率}
            continue
        零 = [線 for 線 in 線們 if 行[線]['錯'] == 0]
        if not 零:
            建議[行['分類']] = {'選': '不選、讓位', '因': '兩線都有錯答', '題數': n, '錯率': 錯率}
            continue
        選 = max(零, key=lambda 線: 行[線]['對'])
        建議[行['分類']] = {'選': 選, '題數': n, '錯率': 錯率, '對': {線: 行[線]['對'] for 線 in 線們}}
    L += ['', '## 錯答逐題（先除）', '']
    for r in recs:
        for 線 in 線們:
            if r['線'][線]['自判'] == '錯':
                L.append(f"- [{線}] 答 {r['線'][線]['自答']} 標 {r['標']}｜{r['分類'][:40]}｜{r['題'][:140]}")
    L += ['', '## 衝突格', '']
    for r in recs:
        if r['衝突']:
            L.append(f"- {'；'.join(r['衝突'])}｜{r['題'][:120]}")
    os.makedirs(出夾, exist_ok=True)
    open(os.path.join(出夾, '比賽表.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    json.dump(建議, open(os.path.join(出夾, '選線建議.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    with open(os.path.join(出夾, '比賽逐題.jsonl'), 'w', encoding='utf-8') as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
    return '\n'.join(L[:14])

def _參(名, 預=None):
    return sys.argv[sys.argv.index(名) + 1] if 名 in sys.argv and sys.argv.index(名) + 1 < len(sys.argv) else 預
if __name__ == '__main__':
    from multiprocessing import Pool
    os.chdir(M)
    集 = _參('--集')
    題們 = 題集(集.split(',') if 集 else None)
    if _參('--限'):
        題們 = 題們[:int(_參('--限'))]
    共 = min(2, int(_參('--分片', '1')))
    with Pool(共) as p:
        recs = [x for 片 in p.map(_片, [(k, 共, 題們) for k in range(共)]) for x in 片]
    print(出表(recs, _參('--出', os.path.join(M, '分層', '比賽'))))
