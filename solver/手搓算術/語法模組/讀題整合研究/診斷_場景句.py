# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', HERE):
    sys.path.insert(0, str(p))
import 逐句多路 as M
P = M.P

def 沒讀出(q):
    M.說法正規化強制 = True
    M.場景句強制 = '關' not in sys.argv
    r = M.讀(q)
    if r['status'] == 'ok':
        return (r, [])
    q2 = (r.get('說法正規化') or {}).get('改寫') or q
    r2 = M._讀(q2)
    bad = [x['原句'] for x in r2.get('逐句', []) if x.get('判') in ('沒讀出', '衝突')]
    return (r2, bad)

def main():
    sp = json.loads((HERE / '考卷v2_AB切分.json').read_text(encoding='utf-8'))
    A = set(sp['A'])
    exam = json.loads((HERE / '考卷v2.json').read_text(encoding='utf-8'))
    rows = [(x['id'], x['改寫']) for x in exam['題'] if x['原'] in A]
    if '950' in sys.argv:
        sv = json.loads((HERE / 'W109關係普查_全量.json').read_text(encoding='utf-8'))['逐題']
        old = json.loads((HERE / 'result_說法正規化.json').read_text(encoding='utf-8'))['W109有表未證書']
        ok = {c['題'] for c in old['改變'] if c['開'] == '對'}
        offi = [json.loads(x) for x in open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')]
        rows += [(p, offi[int(p.split('-')[1])]['question']) for p, v in sv.items() if v['證書'] != 'closed_source' and p not in ok]
    out, cnt = ([], collections.Counter())
    for rid, q in rows:
        r, bad = 沒讀出(q)
        for s in bad:
            w = ' '.join(s.split()[:2]).lower()
            k = 'there be' if re.match('there (is|are|was|were)\\b', s, re.I) else '無數字' if not re.search('\\d|\\b(one|two|three|four|five|six|seven|eight|nine|ten|half|twice|thrice|dozen)\\b', s, re.I) else '介系詞開頭' if re.match('(of|with|in|on|at|for|after|during|out of)\\b', s, re.I) else 'has/contains' if re.search('\\b(has|have|contains?|holds?|includes?)\\b', s, re.I) else '其他'
            cnt[k] += 1
            out.append({'題': rid, '類': k, '句': s})
    print(dict(cnt))
    (HERE / '診斷_場景句.json').write_text(json.dumps({'計數': dict(cnt), '句': out}, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
