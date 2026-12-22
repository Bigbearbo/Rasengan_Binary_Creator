# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
import 螺旋語 as 語
_規則 = [dict(r, 式=re.compile(r['式']), 問不含=re.compile(r['問不含'], re.I) if r.get('問不含') else None) for r in json.loads((Path(__file__).resolve().parent / '標準說法.json').read_text(encoding='utf-8'))['規則']]

def _三單(動: str) -> str:
    import 詞形
    原 = 詞形.動詞原形(動)
    if 原 and 原 != 動:
        return 動
    return 詞形._取預設庫().第三稱(動)

def _代名是主詞(句: str) -> bool:
    代 = re.search('\\b(he|she)\\b', 句)
    人們 = [w for w in dict.fromkeys(re.findall('\\b[A-Z][a-z]+\\b', 句)) if w not in ('Before', 'After')]
    if not 代 or len(人們) < 2:
        return True
    import 每句出事實
    性 = [每句出事實._人性別(p) for p in 人們]
    要 = 'm' if 代[1] == 'he' else 'f'
    return 性[0] == 要 and all((s and s != 要 for s in 性[1:]))

def _換一句(句: str, 問: str):
    for r in _規則:
        m = r['式'].match(句)
        if not m or (r['問不含'] and r['問不含'].search(問)):
            continue
        if not _代名是主詞(句):
            continue
        import 詞形

        def 填(x):
            種, 號 = (x[1], int(x[2]))
            字 = m[號]
            return 詞形.幹(字) or 字 if 種 == '單' else _三單(字) if 種 == '三單' else 字
        return (re.sub('\\{(單|三單)?(\\d)\\}', 填, r['換']), r['狀態'])
    return (句, None)

def 換(信: str) -> str:
    _, 行們 = 語.拆信(信)
    if 語.取(行們, '不懂'):
        return 信
    句們 = re.split('(?<=[.!?])\\s+', ' '.join(語.取(行們, '文')).strip())
    出, 掛們 = ([], [])
    for i, 句 in enumerate(句們, 1):
        新, 狀 = _換一句(句, 句們[-1])
        出.append(新)
        if 狀:
            掛們.append(語.行('掛', f'句{i}', 句.split()[0], 狀, 句))
    return 語.組信([語.行('文', ' '.join(出)), *[x for x in 行們 if 語.種類(x) != '文'], *掛們]) if 掛們 else 信

def 照題(題: str) -> str:
    if '\n' in 題.strip():
        return 題
    _, 行們 = 語.拆信(換(語.組信([語.行('文', 題.strip())])))
    return 語.取(行們, '文')[0] if 語.取(行們, '掛') else 題
