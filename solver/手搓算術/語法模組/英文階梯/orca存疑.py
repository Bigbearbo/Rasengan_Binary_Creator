# -*- coding: utf-8 -*-
import json
import random
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
帳 = HERE / 'orca標答存疑.jsonl'
工作 = MOD / '分層' / '候選規則' / '_工作'
模型們 = ('nvidia', 'groq')

def _分(x):
    try:
        return Fraction(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None

def _基線(批):
    sys.path.insert(0, str(MOD / '分層'))
    import 候選規則產生器 as C
    C.題集名[0] = f'orca批{批}'
    檔們 = []
    for 壓 in ('0', '1'):
        C.基線解壓[0] = 壓
        檔們 += list(工作.glob(f'基線_*_{C.口徑()[:8]}.json'))
    鍵 = '／'.join(sorted({p.stem.split('_')[-1] for p in 檔們})) or C.口徑()[:8]
    檔們 = sorted(檔們, key=lambda p: p.stat().st_mtime)
    if not 檔們:
        sys.exit(f'找不到 orca批{批} 基線快照（{鍵}）；先跑 候選規則產生器.py 跑 --題集 orca批{批}')
    return (json.load(open(檔們[-1], encoding='utf-8')), 檔們[-1].name)
保留來源 = ('逆推疑壞', '驗錯答')

def 標疑壞(批, 號, 標答, 證據):
    列們 = 讀()
    for x in 列們:
        if x.get('題號') == 號:
            if x.get('逆推跳過'):
                return False
            x.update({'逆推跳過': True, '逆推證據': 證據, '類': x.get('類') if x.get('重算') else '標答疑壞（逆推）'})
            寫(列們)
            return True
    列們.append({'題號': 號, '批': 批, '引擎答': None, 'Orca標答': 標答, '來源': '逆推疑壞', '類': '標答疑壞（逆推）', '逆推跳過': True, '逆推證據': 證據, '時間': time.strftime('%Y-%m-%d %H:%M')})
    寫(列們)
    return True

def 跳過們():
    return {x['題號'] for x in 讀() if x.get('逆推跳過')}

def 記錯答(批, 列們新):
    列們 = 讀()
    有 = {x['題號'] for x in 列們}
    加 = [dict(x, 批=批, 來源='驗錯答', 時間=time.strftime('%Y-%m-%d %H:%M')) for x in 列們新 if x['題號'] not in 有]
    if 加:
        寫(列們 + 加)
    return len(加)

def 讀():
    return [json.loads(l) for l in open(帳, encoding='utf-8') if l.strip()] if 帳.exists() else []

def 寫(列們):
    帳.write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 列們)), encoding='utf-8')

def 記(批):
    import orca池
    快, 名 = _基線(批)
    標 = {x[0]: x[1] for x in orca池.批列(批)}
    列們 = 讀()
    舊 = [x for x in 列們 if x.get('批') != 批 or x.get('來源') in 保留來源]
    本批舊列 = {x['題號']: x for x in 列們 if x.get('批') == 批 and x.get('來源') not in 保留來源}
    新 = []
    for 號, r in 快['題'].items():
        if r.get('欄') != '主' or 號 not in 標:
            continue
        a, g = (_分(r.get('答')), _分(標[號]))
        if a is None or g is None or a != g:
            目前 = {'題號': 號, '批': 批, '引擎答': r.get('答'), 'Orca標答': 標[號], '路': r.get('路'), '基線': 名}
            新.append(_沿用覆核(目前, 本批舊列.get(號)))
    寫(舊 + 新)
    print(f"orca批{批}：主答欄 {sum((1 for r in 快['題'].values() if r.get('欄') == '主'))} 題，其中 ≠ Orca 標答 {len(新)} 筆 → {帳.name}")

def _沿用覆核(目前, 舊):
    if not 舊 or '重算' not in 舊 or any((舊.get(k) != v for k, v in 目前.items())):
        return 目前
    結 = 舊['重算']
    if not isinstance(結, dict) or any((not isinstance(結.get(名), dict) for 名 in 模型們)):
        return 目前
    票 = {名: (結[名].get('答'), 結[名].get('誤')) for 名 in 模型們}
    類 = _覆核傾向(目前['引擎答'], 目前['Orca標答'], 票)
    return {**目前, '重算': 結, '類': 類}
提示 = "Solve this math word problem. Think briefly, then give the final answer as a single number on the last line in the form 'ANSWER: <number>' (no units).\n\nProblem: {q}"
_整數 = '(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)'
_數值 = f'[+-]?(?:{_整數}(?:\\.[0-9]+)?|\\.[0-9]+)'
_答案行 = re.compile(f'ANSWER:\\s*\\$?({_數值}(?:\\s*/\\s*[+-]?[0-9]+)?)')

def _取重算答(回覆):
    行們 = (回覆 or '').strip().splitlines()
    m = _答案行.fullmatch(行們[-1].strip()) if 行們 else None
    if not m:
        return (None, '末行無完整 ANSWER')
    分子, _, 分母 = re.sub('\\s+', '', m[1]).replace(',', '').partition('/')
    try:
        return (str(Fraction(分子) / int(分母) if 分母 else Fraction(分子)), None)
    except (ValueError, ZeroDivisionError):
        return (None, 'ANSWER 不是有效數值')

def _問(名, q):
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    try:
        t = pool.ask(名, 提示.format(q=q), max_tokens=1500, timeout=120)
        return _取重算答(t)
    except Exception as e:
        return (None, f'{type(e).__name__}: {str(e)[:80]}')

def _覆核傾向(引擎答, 標答, 重算):
    引擎, 標 = (_分(引擎答), _分(標答))
    if 引擎 is None or 標 is None or 引擎 == 標:
        return '未定'
    if any((重算[名][1] for 名 in 模型們)):
        return '未定'
    模型答 = tuple((_分(重算[名][0]) for 名 in 模型們))
    if 模型答 == (標, 標):
        return '偏原標答待核'
    if 模型答 == (引擎, 引擎):
        return '偏引擎待核'
    return '未定'

def 重算(批, 數):
    import orca池
    列們 = 讀()
    候 = [x for x in 列們 if x.get('批') == 批 and '重算' not in x]
    已 = sum((1 for x in 列們 if x.get('批') == 批 and '重算' in x))
    抽 = random.Random(20261205).sample(候, min(max(數 - 已, 0), len(候)))
    文 = {x[0]: x[1] for x in orca池.題集(批)}
    for n, x in enumerate(抽, 1):
        q = 文[x['題號']]
        結 = {}
        for 名 in 模型們:
            結[名] = _問(名, q)
            time.sleep(random.uniform(3, 7))
        類 = _覆核傾向(x['引擎答'], x['Orca標答'], 結)
        x['重算'] = {名: {'答': v, '誤': e} for 名, (v, e) in 結.items()}
        x['類'] = 類
        print(f"{n}/{len(抽)} {x['題號']} 引擎 {x['引擎答']} 標 {x['Orca標答']} 模型 {[v for v, _ in 結.values()]} → {類}", flush=True)
        寫(列們)
    統計()

def 統計():
    import collections
    列們 = 讀()
    for 批 in sorted({x.get('批') for x in 列們}):
        c = collections.Counter((x.get('類', '未抽') for x in 列們 if x.get('批') == 批))
        print(f'orca批{批}：存疑 {sum(c.values())} 筆；{dict(c)}')
if __name__ == '__main__':
    a = sys.argv[1:]
    批 = int(a[a.index('--批') + 1]) if '--批' in a else 1
    if a and a[0] == '記':
        記(批)
    elif a and a[0] == '重算':
        重算(批, int(a[a.index('--數') + 1]) if '--數' in a else 50)
    elif a and a[0] == '統計':
        統計()
    else:
        print(__doc__)
