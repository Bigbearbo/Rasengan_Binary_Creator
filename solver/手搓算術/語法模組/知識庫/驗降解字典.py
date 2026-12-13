# -*- coding: utf-8 -*-
import hashlib
import json
import random
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
根 = HERE.parent
sys.path.insert(0, str(根))
import 英文讀解_降解 as JJ
取樣數 = 30
種子 = 20261205

def _參(名, 預設=None):
    a = sys.argv
    for i, x in enumerate(a):
        if x == 名 and i + 1 < len(a):
            return a[i + 1]
        if x.startswith(名 + '='):
            return x.split('=', 1)[1]
    return 預設

def 池():
    from 取題 import 是保留
    尺 = json.load(open(根 / '英文階梯' / '隨機池.json', encoding='utf-8'))
    驗收 = set(尺['驗收'])
    p = 根 / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    out = []
    for i, l in enumerate(open(p, encoding='utf-8')):
        if not l.strip():
            continue
        k = f'train-{i}'
        if 是保留(k) or k in 驗收:
            continue
        d = json.loads(l)
        m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
        out.append((k, d['question'], m.group(1).replace(',', '') if m else None))
    return (out, 尺)

class 跑者:

    def __init__(self, 快取檔, 載全=True):
        import 英文讀解 as ER
        self.ER = ER
        self.檔 = 快取檔
        self.快 = {}
        for f in sorted(HERE.glob('降解字典_驗證快取_*.jsonl')) if 載全 else [快取檔] if 快取檔.exists() else []:
            for l in open(f, encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    self.快[d['k']] = (d['s'], d['v'])
        self.fh = open(快取檔, 'a', encoding='utf-8')

    def 解(self, q):
        k = hashlib.sha1(q.encode('utf-8')).hexdigest()
        if k in self.快:
            return self.快[k]
        try:
            r = self.ER.解(q)
            ok = r.get('status') == 'ok'
            v = str(r.get('value')) if ok else ''
            s = 'ok' if ok else 'refuse'
        except Exception as e:
            s, v = ('refuse', f'例外:{type(e).__name__}')
        self.快[k] = (s, v)
        self.fh.write(json.dumps({'k': k, 's': s, 'v': v}, ensure_ascii=False) + '\n')
        self.fh.flush()
        return (s, v)

def 同(a, b, gold=None):
    return a[0] == b[0] == 'ok' and _數(a[1]) == _數(b[1])

def _數(s):
    try:
        return Fraction(s)
    except Exception:
        return None

def 對(res, gold):
    if res[0] != 'ok' or gold is None:
        return False
    x, g = (_數(res[1]), _數(gold))
    return x is not None and g is not None and (abs(float(x) - float(g)) < 1e-06)

def 變句(r, q):
    for s in re.split('(?<=[.?!])\\s+', q):
        if JJ.套(r, s) != s:
            return s
    return ''

def 卡文(r, a, b, 目標=False):
    卡 = r['卡']
    ps = JJ.規則形(r['原'])
    if 目標:
        t = JJ.目標形[r['降']]
        形 = t[0] if 卡.get('用現在式') else t[1]
    else:
        形 = ps[0] if 卡.get('用現在式') else ps[1]
    return 卡['模板'].replace('{V}', 形).format(a=a, b=b)

def 驗一筆(r, 池們, 跑):
    out = {'id': r['id']}
    ids = [(k, q, g) for k, q, g in 池們 if JJ.套(r, q) != q]
    out['題數'] = len(ids)
    因 = []
    rnd = random.Random(f"{種子}-{r['id']}")
    樣 = ids[:] if len(ids) <= 取樣數 else rnd.sample(ids, 取樣數)
    對題, 拒題, 錯題 = ([], [], [])
    救, 壞, 新錯, 原對變 = ([], [], [], [])
    for k, q, g in 樣:
        b = 跑.解(q)
        q2 = JJ.套(r, q)
        a = 跑.解(q2)
        if 對(b, g):
            對題.append(k)
            if not 同(a, b):
                原對變.append((k, '拒' if a[0] != 'ok' else f'{b[1]}→{a[1]}'))
        elif b[0] != 'ok':
            拒題.append(k)
            if 對(a, g):
                救.append(k)
            elif a[0] == 'ok':
                新錯.append((k, a[1]))
        else:
            錯題.append(k)
            if 對(a, g):
                救.append(k)
    out.update(取樣=len(樣), 原對=len(對題), 原拒=len(拒題), 原錯=len(錯題), 救題=len(救), 救題題號=救[:10], 原對變=原對變, 拒變錯=新錯)
    out['出處'] = ''
    for k, q, g in ids:
        s = 變句(r, q)
        if s:
            out['出處'] = f'{k}：{s}'
            break
    if not ids:
        因.append('train 非保留題裡沒出現這個說法（無從驗證）')
    if 原對變:
        因.append(f'原本答對的題替換後變了 {len(原對變)} 題（例 {原對變[0]}）')
    if 新錯:
        因.append(f'原本拒答的題替換後答錯 {len(新錯)} 題（例 {新錯[0]}）')
    卡結 = []
    卡 = r.get('卡')
    if 卡:
        for a_, b_ in 卡['數字組']:
            if r['型'] == '動詞':
                文 = 卡文(r, a_, b_)
                基準文 = 卡文(r, a_, b_, 目標=True)
            else:
                文 = 卡['模板'].format(a=a_, b=b_)
                基準文 = None
            gold = eval(卡['答式'], {}, {'a': a_, 'b': b_})
            新 = JJ.套(r, 文)
            改了 = 新 != 文
            原答 = 跑.解(文)
            新答 = 跑.解(新)
            基準 = 跑.解(基準文) if 基準文 else None
            基準會 = 基準 is None or 對(基準, gold)
            卡結.append({'數字': [a_, b_], '改了': 改了, '原卡對': 對(原答, gold), '降後對': 對(新答, gold), '基準會': 基準會, '降後': 新[:90]})
            if not 改了:
                因.append(f'換數字卡 {a_},{b_} 規則沒觸發')
            elif 基準會 and (not 對(新答, gold)):
                因.append(f'換數字卡 {a_},{b_} 降解後沒答對（得 {新答}，應 {gold}；降後句：{新[:80]}）')
    out['卡'] = 卡結
    out['卡救'] = sum((1 for c in 卡結 if c['降後對'] and (not c['原卡對'])))
    反結 = []
    for s in r.get('反例', []):
        s2 = JJ.套(r, s)
        反結.append({'句': s, '不動': s2 == s})
        if s2 != s:
            因.append(f'反例被誤改：{s} → {s2}')
    out['反例'] = 反結
    if not 因:
        out['狀態'] = '可用'
        if out['原對'] < 3 and out['題數'] > out['取樣']:
            pass
    else:
        out['狀態'] = '待人修'
    out['原因'] = 因
    out['原對驗題數'] = out['原對']
    return out

def 驗():
    池們, _ = 池()
    草 = json.load(open(HERE / '降解字典_草稿.json', encoding='utf-8'))['規則']
    分 = _參('--分', '0/1')
    i, n = [int(x) for x in 分.split('/')]
    只 = set((_參('--只') or '').split(',')) - {''}
    mine = [r for j, r in enumerate(草) if j % n == i and (not 只 or r['id'] in 只)]
    跑 = 跑者(HERE / f'降解字典_驗證快取_{i}.jsonl')
    結檔 = HERE / f'降解字典_驗證_{i}.json'
    結 = json.load(open(結檔, encoding='utf-8')) if 結檔.exists() else {}
    t0 = time.time()
    for r in mine:
        if r['id'] in 結 and (not 只):
            continue
        結[r['id']] = 驗一筆(r, 池們, 跑)
        json.dump(結, open(結檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        x = 結[r['id']]
        print(f"[{time.time() - t0:5.0f}s] {r['id']}: 題數{x['題數']} 取樣{x['取樣']} 原對{x['原對']} 救題{x['救題']} 卡救{x['卡救']} → {x['狀態']} {x['原因'][:1]}", flush=True)

def 合併():
    草 = json.load(open(HERE / '降解字典_草稿.json', encoding='utf-8'))['規則']
    驗 = {}
    for f in sorted(HERE.glob('降解字典_驗證_*.json')):
        驗.update(json.load(open(f, encoding='utf-8')))
    規則 = []
    for r in 草:
        v = 驗.get(r['id'])
        新 = {k: r[k] for k in ('id', '型', '原', '降', '領域', '條件') if k in r}
        for k in ('模式', '函式', '映射組', '後接', '保留複數', '分大小寫'):
            if k in r:
                新[k] = r[k]
        新['左句型'] = r['原']
        新['右句型'] = r['降'] if r['型'] == '動詞' or r.get('降') else r.get('函式') or ''
        新['左'], 新['右英'] = (新['左句型'], 新['右句型'])
        新['槽位'] = sorted(set(re.findall('\\\\(\\d)|\\{(\\d)\\}', r.get('降', '')) and [a or b for a, b in re.findall('\\\\(\\d)|\\{(\\d)\\}', r.get('降', ''))]))
        if v:
            新['出處'] = v['出處']
            新['狀態'] = v['狀態']
            新['救題'] = v['救題'] + v['卡救'] * 0
            新['驗證'] = {k: v[k] for k in ('題數', '取樣', '原對', '原拒', '原錯', '救題題號', '卡救') if k in v}
            新['驗證']['換數字卡'] = [{'數字': c['數字'], '降後對': c['降後對'], '基準會': c['基準會']} for c in v['卡']]
            新['驗證']['反例不動'] = all((c['不動'] for c in v['反例']))
            if v['原因']:
                新['原因'] = v['原因']
        else:
            新['狀態'] = '待人修'
            新['原因'] = ['尚未驗證']
            新['救題'] = 0
        新['反例'] = r.get('反例', [])
        新['卡'] = r.get('卡')
        規則.append(新)
    規則.sort(key=lambda x: -x.get('驗證', {}).get('題數', 0))
    meta = {'說明': '降解字典：把 GSM8K train 出現、引擎還不會的字詞／片語，改寫成引擎已會讀的簡單說法；讀題前先替換一次。模組 英文讀解_降解.py，開關 降解字典（預設關）。只有 狀態＝可用 且 救題≥1 的筆會被套用。', '產生': '建降解字典.py（草稿）→ 驗降解字典.py（自動驗證）；12-05 降解字典第一任', '統計': {'筆': len(規則), '可用': sum((1 for r in 規則 if r['狀態'] == '可用')), '可用且有救題': sum((1 for r in 規則 if r['狀態'] == '可用' and r['救題'] >= 1)), '待人修': sum((1 for r in 規則 if r['狀態'] == '待人修'))}}
    條目 = []
    前不 = ['the', 'a', 'an', 'his', 'her', 'their', 'our', 'my', 'its', 'some', 'these', 'those', 'many', 'more', 'all', 'of', 'to']
    後 = ['數字', '$', 'a', 'an', 'the', 'another', 'some', 'all', 'half', 'one', 'two', 'three', 'more', 'them', 'it', 'his', 'her', 'their']
    for r in 規則:
        if r['型'] != '動詞' or r['狀態'] != '可用':
            continue
        s3, _, _, _ = JJ.規則形(r['原'])
        t = JJ.目標形[r['降']]
        for 左, 右 in ((s3, t[0]), (r['原'], r['降'])):
            條目.append({'id': f"{r['id']}|{左}", '左句型': 左, '右句型': 右, '槽位': [], '領域': r['領域'], '出處': '降解字典', '條件': {'後接': 後, '前字不是': 前不}, '救題': r['救題']})
    (HERE / '降解字典_句型.json').write_text(json.dumps({'說明': '共用改寫引擎格式（句型改寫.py）；由 降解字典.json 的動詞筆轉出', '條目': 條目}, ensure_ascii=False, indent=1), encoding='utf-8')
    (HERE / '降解字典.json').write_text(json.dumps({'_meta': meta, '規則': 規則}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(meta['統計'])

def 量():
    名 = _參('--題集', '隨機開發')
    if 名 != '隨機開發':
        sys.exit('只准 隨機開發（驗收 400 不在這裡跑）')
    池們, 尺 = 池()
    全 = {k: (q, g) for k, q, g in 池們}
    號們 = [k for k in 尺['開發'] if k in 全]
    臂 = _參('--臂', '關')
    壓 = _參('--壓', '0') == '1'
    if 壓:
        import os
        os.environ['子句解壓'] = '1'
    標 = 臂 + ('壓' if 壓 else '')
    規則們 = None
    if 臂 == '開':
        JJ.載入.cache_clear()
        規則們 = list(JJ.載入())
        print(f'開臂：套用 {len(規則們)} 筆', flush=True)
    跑 = 跑者(HERE / f'降解字典_量快取_{標}.jsonl', 載全=False)
    c = {'對': 0, '錯': 0, '拒': 0}
    逐 = {}
    t0 = time.time()
    for k in 號們:
        q, g = 全[k]
        用到 = []
        if 臂 == '開':
            q, 用到 = JJ.降解(q, 規則們)
        res = 跑.解(q)
        判 = '對' if 對(res, g) else '拒' if res[0] != 'ok' else '錯'
        c[判] += 1
        逐[k] = {'判': 判, '用': 用到, '答': res[1]}
    print(f"[{time.time() - t0:.0f}s] 隨機開發 {len(號們)} 題，降解{臂}{('＋子句解壓' if 壓 else '')}：答 {c['對'] + c['錯']}／對 {c['對']}／錯 {c['錯']}／拒 {c['拒']}")
    (HERE / f'降解字典_量_{標}.json').write_text(json.dumps({'總': c, '逐題': 逐}, ensure_ascii=False), encoding='utf-8')
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'驗': 驗, '合併': 合併, '量': 量}.get(cmd, lambda: sys.exit(__doc__))()
