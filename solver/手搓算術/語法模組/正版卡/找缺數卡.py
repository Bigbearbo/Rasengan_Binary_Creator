# -*- coding: utf-8 -*-
import json, glob, re, sys
from pathlib import Path
from fractions import Fraction as F
卡夾 = Path('__internal__/正版卡')
數 = re.compile('(?<![\\w.])-?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.])')

def 值(s):
    try:
        return F(s)
    except (ValueError, ZeroDivisionError):
        return None
out = []
for f in sorted(卡夾.glob('批次*_寫手A.jsonl')):
    m = re.match('批次(\\d+)_', f.name)
    if not m or int(m.group(1)) < 16:
        continue
    for l in f.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        x = json.loads(l)
        參 = [s for s in x['卡'] if s.lstrip().startswith('參考算法(')]
        if not 參:
            continue
        事 = ' '.join((re.sub('"[^"]*"', '', s) for s in x['卡'] if not s.lstrip().startswith('參考算法(')))
        有 = {值(t) for t in re.findall('(?<=[(,])\\s*(-?\\d+(?:\\.\\d+)?(?:/\\d+)?)\\s*(?=[,)])', 事)} - {None}
        式 = re.sub('#\\s*\\d+\\s*$', '', 參[-1])
        缺 = sorted({t for t in 數.findall(式) if 值(t) not in 有 and 值(t) not in (F(1), F(100))})
        if 缺:
            out.append({'題號': x['題號'], '檔': f.name, '缺的數': 缺, '參考算法': 參[-1]})
print(len(out))
Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
