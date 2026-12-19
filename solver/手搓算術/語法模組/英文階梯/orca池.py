# -*- coding: utf-8 -*-
import json
import random
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
import sys
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
原始 = Path('__internal__/orca_raw.jsonl')
池檔 = HERE / 'orca池.json'
種子 = 20261205
每批 = 2000
_數 = re.compile('(?<![\\w.])-?\\$?(\\d{1,3}(?:,\\d{3})+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?)(?:\\s*/\\s*(\\d+))?(?![\\w])(?!\\s*(?:st|nd|rd|th)\\b)')

def _值(m):
    try:
        a = Fraction(m.group(1).replace(',', ''))
        if m.group(2):
            if int(m.group(2)) == 0:
                return None
            a = a / int(m.group(2))
        if m.group(0).lstrip('$').startswith('-'):
            a = -a
        return a
    except Exception:
        return None

def _數們(s):
    return [v for v in (_值(m) for m in _數.finditer(s)) if v is not None]

def _字(v):
    if v.denominator == 1:
        return str(v.numerator)
    f = float(v)
    s = f'{f:.6f}'.rstrip('0').rstrip('.')
    return s if Fraction(s) == v or len(s) <= 10 else str(v)

def 抽標答(q, a):
    a = a.strip()
    b = re.findall('\\\\boxed\\{([^{}]*)\\}', a)
    if b:
        v = _數們(b[-1])
        if len(set(v)) == 1:
            return (_字(v[0]), None)
    段 = [x for x in re.split('\\n\\s*\\n|\\n', a) if x.strip()]
    if not 段:
        return (None, '空解答')
    句們 = [s for s in 題文正規.切句(段[-1].strip(), '舊前瞻大寫括號') if s.strip()]
    尾 = 句們[-1] if 句們 else 段[-1]
    值們 = list(dict.fromkeys(_數們(尾)))
    if not 值們:
        return (None, '末句無數')
    題值 = set(_數們(q))
    剩 = [v for v in 值們 if v not in 題值]
    if len(剩) == 1:
        return (_字(剩[0]), None)
    if not 剩 and len(值們) == 1:
        return (_字(值們[0]), None)
    return (None, '多候選' if len(剩) > 1 else '末句只有題目數')

def 建():
    sys.path.insert(0, str(MOD))
    import 抽題
    相 = 抽題.相似檢查()
    列, 因計 = ([], {})
    for l in open(原始, encoding='utf-8'):
        d = json.loads(l)
        g, 因 = 抽標答(d['question'], d['answer'])
        if g is None:
            因計[因] = 因計.get(因, 0) + 1
            continue
        近 = 1 if 相.相似(d['question']) else 0
        列.append([d['id'], g, 近])
    random.Random(種子).shuffle(列)
    池 = {'說明': 'Orca-Math 200k 題池（MIT）；列＝[題號, 標答, 近似封存(GSM8K test 6-gram≥0.3)]；第 N 批＝列[(N-1)*每批:N*每批]；題文讀 原始檔', '來源': 'microsoft/orca-math-word-problems-200k@29255d1770cc4eac66e5e7fa378cba542c026350', '授權': 'MIT', '原始檔': str(原始), '種子': 種子, '每批': 每批, '收': len(列), '剔除': 因計, '近似封存數': sum((x[2] for x in 列)), '列': 列}
    池檔.write_text(json.dumps(池, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f"收 {len(列)}；剔除 {因計}；近似封存 {池['近似封存數']}；批數 {(len(列) + 每批 - 1) // 每批}")

def 載():
    return json.load(open(池檔, encoding='utf-8'))

def 批列(n):
    池 = 載()
    return 池['列'][(n - 1) * 池['每批']:n * 池['每批']]

def 題集(n):
    列 = 批列(n)
    要 = {x[0]: x for x in 列}
    文 = {}
    for l in open(原始, encoding='utf-8'):
        d = json.loads(l)
        if d['id'] in 要:
            文[d['id']] = d['question']
    return [(x[0], 文[x[0]], x[1], f'orca批{n}') for x in 列]

def 解答(n):
    要 = {x[0] for x in 批列(n)}
    out = {}
    for l in open(原始, encoding='utf-8'):
        d = json.loads(l)
        if d['id'] in 要:
            out[d['id']] = d['answer']
    return out

def 已用批號():
    d = 載().get('已用批號') or {}
    for n, 誰 in (('1', '逆推（第一任）'), ('2', '逆推（第二任）')):
        d.setdefault(n, {'用途': 誰, '時間': '2026-12-05'})
    return d

def 分配(用途, n=None, 前=None):
    池 = 載()
    用 = 已用批號()
    總批 = (池['收'] + 池['每批'] - 1) // 池['每批']
    if n is None:
        n = next((k for k in range(1, 總批 + 1) if str(k) not in 用))
    if not 1 <= n <= 總批:
        raise SystemExit(f'批號 {n} 超出範圍 1～{總批}')
    舊 = 用.get(str(n)) or {}
    用[str(n)] = dict(舊, 用途=用途 if not 舊 or 舊.get('用途') == 用途 else f"{舊['用途']}＋{用途}", 時間=time.strftime('%Y-%m-%d %H:%M'), **{'前': 前} if 前 else {})
    池['已用批號'] = dict(sorted(用.items(), key=lambda kv: int(kv[0])))
    tmp = 池檔.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(池, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    tmp.replace(池檔)
    return n

def 近似封存(n):
    return {x[0] for x in 批列(n) if x[2]}
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '建':
        建()
    elif a and a[0] == '狀態':
        p = 載()
        print({k: v for k, v in p.items() if k != '列'})
    else:
        print(__doc__)
