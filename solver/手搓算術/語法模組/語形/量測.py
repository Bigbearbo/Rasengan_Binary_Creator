# -*- coding: utf-8 -*-
import json, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if str(HERE.parent) not in sys.path:
    sys.path.append(str(HERE.parent))
import 題文正規
import 還原 as R

def main():
    corpus = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    t = R.表()
    lower_seen = set()
    for texts in corpus.values():
        for q in texts:
            lower_seen.update((w for w in re.findall('[a-z]+', q)))
    stat = {'名詞': Counter(), '動詞': Counter()}
    fail = {'名詞': Counter(), '動詞': Counter()}
    per = {}
    ex = []
    tense = Counter()
    for name, texts in corpus.items():
        pc = {'名詞': Counter(), '動詞': Counter()}
        for q in texts:
            for s in 題文正規.切句(q, '舊'):
                tense[R.句時態(s)['時態']] += 1
                for r in R.還原(s):
                    w = r['原字'].lower()
                    if not w.isalpha() or w in t['_功能'] or r['詞性'] == '助':
                        continue
                    if r['原字'][0].isupper() and w not in lower_seen:
                        continue
                    kinds = []
                    if len(w) >= 3 and w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))) or w in t['名詞例外']:
                        kinds.append('名詞')
                    if len(w) >= 4 and w.endswith('ed') or (len(w) >= 5 and w.endswith('ing')) or w in t['動詞例外']:
                        kinds.append('動詞')
                    for k in kinds:
                        if r['詞性'] == '其他':
                            res = '失敗'
                            fail[k][w] += 1
                        elif r['詞性'] == 'n':
                            res = '名詞複數' if r['數'] in ('複', '兩可') else '原形詞'
                        else:
                            res = '原形詞' if r['形'] == '原形' else '動詞變化'
                        if r['兩可']:
                            stat[k]['其中標兩可'] += 1
                        stat[k][res] += 1
                        stat[k]['總'] += 1
                        pc[k]['總'] += 1
                        pc[k]['成功'] += res != '失敗'
        per[name] = {k: {'總': v['總'], '成功率': round(v['成功'] / max(v['總'], 1), 4)} for k, v in pc.items()}
    out = {'_說明': __doc__, '全部': {}, '各庫': per, '句時態分布': dict(tense.most_common()), '失敗前20': {}}
    for k in stat:
        tot = stat[k]['總']
        out['全部'][k] = dict(stat[k], 成功率=round(1 - stat[k]['失敗'] / max(tot, 1), 4))
        out['失敗前20'][k] = fail[k].most_common(20)
    both = Counter()
    for k in fail:
        both.update(fail[k])
    out['失敗前20']['合併'] = both.most_common(20)
    (HERE / '量測結果.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({x: out[x] for x in ('全部', '各庫', '句時態分布')}, ensure_ascii=False))
    print('失敗前20', out['失敗前20']['合併'])
if __name__ == '__main__':
    main()
