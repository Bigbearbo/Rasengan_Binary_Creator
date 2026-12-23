# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
_數 = '\\d[\\d,./]*'
_問 = re.compile('(?i)\\bhow (?:many|much) (?:[a-z]+ of )?(?P<np>[a-z]+(?: [a-z]+){0,2}?) (?=(?:do|does|did|are|were|is|was|will|would|can|remain|remained|now|left|in|on)\\b)')
_界 = {'the', 'those', 'these', 'of', 'his', 'her', 'their', 'its', 'my', 'our', 'all', 'each', 'every', 'a', 'an', 'many', 'much', 'some', 'any'}

@lru_cache(maxsize=1)
def _表() -> dict:
    import 概念詞
    d = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '短稱.json').read_text(encoding='utf-8'))
    離 = set()
    for v in d['離手']:
        頭, _, 尾 = v.partition(' ')
        離 |= {(w, 尾) for w in {頭, *概念詞.詞形(頭)}}
    return {'離手': 離, '另': set(d['另有所指']), '不算': set(d['不算修飾']), '不是修飾': set(d['不是修飾'])}

def _向(s: str):
    import 每句出事實
    詞 = re.findall('[a-z]+', s.lower())
    集 = {v for w in 詞 if (v := 每句出事實._方向().get(w))}
    if any((w in 詞 and (not 尾 or 尾 in 詞) for w, 尾 in _表()['離手'])):
        集.add('失')
    return 集.pop() if len(集) == 1 else None

def _找(s: str, 頭: str):
    import 每句出事實
    出, 表, 向 = ([], _表(), 每句出事實._方向())
    for m in re.finditer(f'(?i)\\b{re.escape(頭)}\\b', s):
        前 = re.findall(f"{_數}|[A-Za-z'-]+|[^\\sA-Za-z\\d]", s[:m.start()])[-3:]
        修 = []
        while 前 and (not (re.fullmatch(_數, 前[-1]) or 前[-1].lower() in _界 or 前[-1].endswith("'s"))):
            修.insert(0, 前.pop())
        清 = 前 and all((re.fullmatch('[A-Za-z][A-Za-z-]*', w) and w.lower() not in 表['不是修飾'] and (w.lower() not in 向) for w in 修))
        if 清 and any((w.lower() not in 表['不算'] for w in 修)) and (not (re.fullmatch(_數, 前[-1]) or 前[-1].lower() in ('many', 'much', 'of', 'the', 'those', 'these'))):
            清 = False
        出.append((m.start(), tuple((w.lower() for w in 修)) if 清 else None, 前[-1].lower() if 前 else ''))
    return 出

def 照題(題: str) -> tuple[str, list]:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not (m := _問.search(句們[-1])):
        return (題, [])
    頭 = m['np'].split()[-1]
    表 = _表()
    處 = [(i, *x) for i, s in enumerate(句們) for x in _找(s, 頭)]
    if len(處) < 2 or any((x[2] is None for x in 處)):
        return (題, [])
    處 = [(i, a, tuple((w for w in 修 if w not in 表['不算'])), 界) for i, a, 修, 界 in 處]
    全 = {x[2] for x in 處 if x[2]}
    if len(全) != 1 or not 處[0][2] or 處[0][0] == len(句們) - 1 or (not re.search(_數, 句們[處[0][0]])):
        return (題, [])
    全稱 = 全.pop()
    if any((w in 表['另'] for w in 全稱)):
        return (題, [])
    單 = 頭[:-1] if 頭.endswith('s') else 頭
    if not 處[-1][2] and re.search(f'(?i)\\b{re.escape(單)}s? [a-z]+', ' '.join(句們[:-1])) and any((re.match('(?i)[a-z]+s\\b', s[k.end():].strip()) for s in 句們[:-1] for k in re.finditer(f'(?i)\\b{re.escape(單)}\\b', s))):
        return (題, [])
    出, 記 = (list(句們), [])
    for i, a, 修, 界 in reversed(處):
        if 修:
            continue
        if i < len(句們) - 1 and 界 not in ('the', 'those', 'these') and (_向(句們[i]) != '失'):
            return (題, [])
        記.append(句們[i][a:a + len(頭)])
        出[i] = 出[i][:a] + ' '.join(全稱) + ' ' + 出[i][a:]
    return (' '.join(出), 記) if 記 else (題, [])

def 接(題: str, 解, 因: str=''):
    if 因.startswith(('【規則守門】', '【條件不足】', '【份與整體】')):
        return None
    新, 記 = 照題(題)
    if not 記:
        return None
    r = 解(新)
    if not (isinstance(r, dict) and r.get('判') == '答'):
        import 共用線
        r = 共用線.接(新, str((r or {}).get('因') or ''))
    if not (isinstance(r, dict) and r.get('判') == '答'):
        return None
    return dict(r, 短稱=f'把後面的 {記[0]} 讀成前面說的同一種：{新}', 來源=f"短稱｜{r.get('來源') or ''}")
自測例 = [('Nella has 6 trays with 8 clay beads on each tray. She uses 13 of the beads. How many clay beads does she have left?', 'Nella has 6 trays with 8 clay beads on each tray. She uses 13 of the clay beads. How many clay beads does she have left?'), ('A jug contains 3 liters of pear juice. Devan pours out 650 milliliters. How many milliliters of juice remain in the jug?', 'A jug contains 3 liters of pear juice. Devan pours out 650 milliliters. How many milliliters of pear juice remain in the jug?'), ('Maren has 73 felt stars. She puts 8 stars on each of 4 banners. How many felt stars does she have left?', 'Maren has 73 felt stars. She puts 8 felt stars on each of 4 banners. How many felt stars does she have left?'), ('Ann has 40 red pens. She buys 10 pens. How many red pens does she have now?', None), ('Ann has 40 red pens and 30 blue pens. She gives 20 pens to Bob. How many red pens does she have left?', None), ('Ann has 40 pens. She gives 20 red pens to Bob. How many pens does she have left?', None), ('Ann has 40 red pens. Bob has 10 pens. How many pens do they have?', None), ('There are 6 red toys and 5 toy cars on a table. How many toys are on the table?', None), ('Ann has 40 red pens. She loses 10 other pens. How many red pens does she have left?', None)]
if __name__ == '__main__':
    壞 = 0
    for q, 期 in 自測例:
        r = 照題(q)
        if r[0] != (期 or q):
            壞 += 1
            print('✗', q, '\n  ', r)
    print(f'短稱 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(1 if 壞 else 0)
