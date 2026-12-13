# -*- coding: utf-8 -*-
import sys, os, json, collections
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(HERE))
os.environ.setdefault('英文讀解', '1')
import 英文讀解 as ER
import 外池

def _F(v):
    try:
        return Fraction(str(v))
    except Exception:
        return None

def _保留(號):
    if not str(號).startswith('train-'):
        return False
    try:
        import 取題
        return 取題.是保留(號)
    except BaseException:
        return True

def 上次數():
    p = HERE / '搶答衝突.jsonl'
    if not p.exists():
        return None
    with open(p, encoding='utf-8') as f:
        return sum((1 for x in f if x.strip()))

def 跑():
    return main()

def main():
    上限 = None
    if '--上限' in sys.argv:
        上限 = int(sys.argv[sys.argv.index('--上限') + 1])
    題們 = [(s, pid, q, g) for s, pid, q, g in 外池.外池題()]
    題們 += [('開發:' + 階, 號, q, g) for 半, 階, 號, q, g in 外池.切半題() if 半 == '開發']
    if 上限:
        題們 = 題們[:上限]
    out = []
    源計 = collections.defaultdict(lambda: [0, 0])
    for s, pid, q, g in 題們:
        r = ER.解(q)
        答們, 採 = ER._搶答們(q, r)
        值們 = {_F(v) for _, v in 答們 if _F(v) is not None}
        if len(值們) < 2:
            continue
        gF = _F(g)
        rec = dict(題號=pid, 來源=s, 標答=str(g), 採用=str(採), 採用對=_F(採) == gF if 採 is not None else None, 答們=[dict(源=源, 值=str(v), 對=_F(v) == gF) for 源, v in 答們])
        if not _保留(pid):
            rec['題'] = q
        for 源, v in 答們:
            源計[源][0 if _F(v) == gF else 1] += 1
        out.append(rec)
    新 = ''.join((json.dumps(rec, ensure_ascii=False) + '\n' for rec in out))
    p = HERE / '搶答衝突.jsonl'
    try:
        舊 = p.read_text(encoding='utf-8') if p.exists() else None
    except Exception:
        舊 = None
    if 舊 != 新 and (not (舊 is None and 新 == '')):
        with open(p, 'w', encoding='utf-8') as f:
            f.write(新)
    print(f"題 {len(題們)}；搶答衝突 {len(out)}（採用對 {sum((1 for x in out if x['採用對']))}／採用錯 {sum((1 for x in out if x['採用對'] is False))}／採用拒 {sum((1 for x in out if x['採用對'] is None))}）")
    for 源, (對, 錯) in sorted(源計.items(), key=lambda x: -sum(x[1])):
        print(f'  {源}：衝突題裡 對 {對}／錯 {錯}')
    return len(out)
if __name__ == '__main__':
    main()
