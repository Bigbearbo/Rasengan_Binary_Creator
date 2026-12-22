# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
import 螺旋語 as 語
_規則 = [dict(r, 式=re.compile(r['式']), 問不含=re.compile(r['問不含'], re.I) if r.get('問不含') else None, 問含=re.compile(r['問含'], re.I) if r.get('問含') else None, 題式=re.compile(r['題式'], re.M) if r.get('題式') else None) for r in json.loads((Path(__file__).resolve().parent / '標準說法.json').read_text(encoding='utf-8'))['規則']]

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

def _換一句(句: str, 問: str, 題: str=''):
    for r in _規則:
        m = re.search('(?i)' + r['式'].pattern, 句) if r.get('中') else r['式'].match(句)
        if not m or (r['問不含'] and r['問不含'].search(問)) or (r['問含'] and (not r['問含'].search(問))):
            continue
        題m = r['題式'].search(題) if r['題式'] else None
        if r['題式'] and (not 題m):
            continue
        if not _代名是主詞(句):
            continue
        import 詞形

        def 填(x):
            種, 號 = (x[1], x[2])
            字 = m[int(號)] if 號.isdigit() else 題m[號]
            if 種 == '複':
                return {'foot': 'feet', 'inch': 'inches'}.get(字, 字 if 字.endswith('s') else 字 + 's')
            return 詞形.幹(字) or 字 if 種 == '單' else _三單(字) if 種 == '三單' else 字[:1].upper() + 字[1:] if 種 == '大' else 字
        新 = re.sub('\\{(單|三單|複|大)?(\\d|[^\\d{}]+)\\}', 填, r['換'])
        if r.get('中'):
            新 = 句[:m.start()] + (新[:1].upper() + 新[1:] if m[0][:1].isupper() else 新) + 句[m.end():]
            if r['式'].search(新):
                return (_換一句(新, 問, 題)[0], r['狀態'])
        return (新, r['狀態'])
    return (句, None)

def 換(信: str) -> str:
    _, 行們 = 語.拆信(信)
    if 語.取(行們, '不懂'):
        return 信
    句們 = re.split('(?<=[.!?])\\s+', ' '.join(語.取(行們, '文')).strip())
    出, 掛們 = ([], [])
    for i, 句 in enumerate(句們, 1):
        新, 狀 = _換一句(句, 句們[-1], ' '.join(句們))
        for _ in range(2):
            再, 狀2 = _換一句(新, 句們[-1], ' '.join(句們)) if 狀 and 狀.startswith('說法') else (新, None)
            if not 狀2 or 再 == 新:
                break
            新 = 再
        出.append(新)
        if 狀:
            掛們.append(語.行('掛', f'句{i}', 句.split()[0], 狀, 句))
    return 語.組信([語.行('文', ' '.join(出)), *[x for x in 行們 if 語.種類(x) != '文'], *掛們]) if 掛們 else 信

def 照題(題: str) -> str:
    if '\n' in 題.strip():
        return 題
    _, 行們 = 語.拆信(換(語.組信([語.行('文', 題.strip())])))
    return 語.取(行們, '文')[0] if 語.取(行們, '掛') else 題
