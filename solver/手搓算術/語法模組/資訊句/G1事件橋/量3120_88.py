# -*- coding: utf-8 -*-
import collections
import json
import sys
import zipfile
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
if sys.argv[1] == '比':
    a, b = (json.loads(Path(p).read_text(encoding='utf-8')) for p in sys.argv[2:4])
    差 = {k: (a['逐題'][k], b['逐題'][k]) for k in a['逐題'] if (a['逐題'][k]['status'], a['逐題'][k]['value']) != (b['逐題'][k]['status'], b['逐題'][k]['value'])}
    print(json.dumps({'題數': [len(a['逐題']), len(b['逐題'])], '統計86': a['統計'], '統計88': b['統計'], '答案或狀態不同': len(差), '例': dict(list(差.items())[:5])}, ensure_ascii=False, indent=1))
    raise SystemExit(0 if not 差 and a['逐題'].keys() == b['逐題'].keys() else 1)
ver, rdir, jdir, zp, outp = sys.argv[1:6]
if ver == '86':
    import G1事件橋 as 橋
    rt = 橋.載入(rdir, jdir)
else:
    import G1事件橋88 as 橋
    import G1事件橋 as 橋86
    rt = 橋.載入(rdir, jdir)
z = zipfile.ZipFile(zp)
probs = [json.loads(l) for l in z.open('problems.jsonl')]
res = {}
for d in probs:
    b = 橋.答(d['reads']['A'].get('lines', []), rt)
    m = (橋 if ver == '86' else 橋86).合判(None, d['程式腦拒因'], b)
    res[d['id']] = {'status': b['status'], 'value': b['value'], 'reason': b['reason'][:80], '回話': b.get('回話'), '合判': m['status'], '合判值': m['value']}
gold = json.load(z.open('gold.json'))

def 判(v, k):
    try:
        return '對' if F(v) == F(str(gold[k]).replace(',', '')) else '錯'
    except Exception:
        return '錯'
cnt = collections.Counter()
for k, r in res.items():
    if r['status'] == 'ok':
        r['判'] = 判(r['value'], k)
        cnt['橋單獨_' + r['判']] += 1
    if r['合判'] == 'ok':
        r['合判判'] = 判(r['合判值'], k)
        cnt['合判_' + r['合判判']] += 1
回 = collections.Counter((r['回話'] for r in res.values() if r['回話'] and r['status'] != 'ok'))
out = {'版': ver, '統計': dict(cnt), '拒答回話前十': dict(回.most_common(10)), '未登記回話': sum((v for k, v in 回.items() if k == '(疑 例外 未登記)')), '逐題': res}
Path(outp).write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({k: out[k] for k in ('版', '統計', '拒答回話前十', '未登記回話')}, ensure_ascii=False))
