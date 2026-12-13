# -*- coding: utf-8 -*-
import sys, json, re, time, random, zipfile, hashlib, collections, copy
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
GM = HERE.parent.parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(GM), str(GM / '資訊句'), '__internal__/三方討論']
import 解析 as J
from 分層 import 閱讀測驗 as T
import 閱讀測驗_叫模型_Claude代跑 as AD
import 隱私篩
模型 = 'nvidia/nemotron-3.5-lightning-30b-a3b'
for i, a in enumerate(sys.argv):
    if a == '--模型':
        模型 = sys.argv[i + 1]
簡 = 'nim_' + 模型.split('/')[-1]
ZIP = '__internal__/視窗AI(APP)用\\20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
R1 = HERE / '回覆_qwen3.8-27b.jsonl'
舊快取 = HERE / '回覆_測驗_nemotron-3.5-lightning.jsonl'
快取檔 = HERE / f'回覆_測驗_{簡}_v032.jsonl'
OUT = HERE / f'result_閱讀測驗測驗_{簡}_v032.json'
快取 = {}
for _f in (舊快取, 快取檔):
    if _f.exists():
        for l in _f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                r = json.loads(l)
                快取[r['h']] = r['raw']
呼叫 = [0]

def 叫(文, cap):
    h = hashlib.sha1((模型 + '\n' + 文).encode('utf-8')).hexdigest()
    if h in 快取:
        return 快取[h]
    ok, t, why = 隱私篩.check(文, max_len=12000)
    if not ok or t != 文:
        raise RuntimeError('隱私篩不送 ' + str(why))
    for k in range(40):
        try:
            time.sleep(random.uniform(1, 3))
            c, fin, u = AD.nvidia(文, 模型, cap)
            呼叫[0] += 1
            raw = re.sub('<think>.*?</think>', '', c or '', flags=re.S).strip()
            with 快取檔.open('a', encoding='utf-8') as f:
                f.write(json.dumps({'h': h, 'raw': raw, '文': 文}, ensure_ascii=False) + '\n')
            快取[h] = raw
            return raw
        except Exception as e:
            m = str(e)
            print('失敗', m[:100], flush=True)
            if 'reserve' in m.lower() or 'daily limit' in m.lower():
                raise SystemExit('額度到')
            time.sleep(75)
    raise SystemExit('連續失敗')

def 卡(txt):
    ls = [l.strip() for l in str(txt or '').splitlines() if re.match('\\s*[a-z_]+\\(', l)]
    return J.parse(ls) if ls else []

def 做(parsed, 題目, log):

    def f(q):
        if q['型'] == '填':
            raw = 叫(q['給模型'], 12)
            m = re.search('-?\\d[\\d,]*\\.?\\d*', raw)
            a = m.group(0).replace(',', '').rstrip('.') if m else raw
            log.append({'種': q.get('種'), '型': '填', '文': q['給模型'], '回': raw, '期望': q.get('期望'), '答': a})
            return a
        raw = 叫(q['給模型'], 8)
        m = re.match('\\W*([ABCDEF])\\b', raw or '', re.I)
        顯 = m.group(1).upper() if m else '?'
        log.append({'種': q.get('種'), '型': '選', '反序': bool(q.get('反序')), '文': q['給模型'], '回': raw, '答': 顯, '期望': q.get('期望')})
        return 顯
    return T.測驗(parsed, f, 'en', 題目, 8)

def 對錯(r, g):
    if r['status'] != 'ok':
        return '拒'
    return '對' if F(str(r['value'])) == F(str(g).replace(',', '')) else '錯'

def 主():
    probs = {d['id']: d['question'] for d in (json.loads(l) for l in zipfile.ZipFile(ZIP).open('problems.jsonl'))}
    rs = [json.loads(l) for l in R1.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    結 = {}
    for r in rs:
        key = r['key']
        pid = key.split('|')[0]
        assert pid.startswith('train-')
        ps = 卡(r['answer'])
        log = []
        try:
            d = 做(ps, probs[pid], log)
            row = {'原結果': {k: d['原結果'].get(k) for k in ('status', 'value')}, '結果': {k: d['結果'].get(k) for k in ('status', 'value')}, '改了': d['改了'], '不一致': d['不一致'], '可疑': [list(x) for x in d['可疑']], '沒問': d['沒問'], '紀錄': log}
        except SystemExit:
            raise
        except Exception as e:
            row = {'錯誤': repr(e)[:150], '紀錄': log}
        結[key] = row
        print(key, len(log), row.get('改了'), row.get('不一致'), row.get('可疑'), row.get('沒問'), flush=True)
        彙(結)
    彙(結, True)

def 彙(結, 終=False):
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))
    轉, 列 = (collections.Counter(), collections.defaultdict(list))
    合 = collections.Counter()
    逐 = {}
    for key, d in 結.items():
        if '錯誤' in d:
            逐[key] = {'錯誤': d['錯誤']}
            continue
        g = gold[key.split('|')[0]]
        前, 後 = (對錯(d['原結果'], g), 對錯(d['結果'], g))
        轉[前 + '→' + 後] += 1
        列[前 + '→' + 後].append(key)
        合['沒問'] += d['沒問']
        合['不一致'] += d['不一致']
        合['可疑'] += len(d['可疑'])
        合['改了'] += d['改了']
        逐[key] = {'前': 前, '後': 後, '改了': d['改了'], '不一致': d['不一致'], '可疑': d['可疑'], '沒問': d['沒問'], '答': [l['答'] for l in d['紀錄']]}
    總 = {'模型': 模型, '卡數': len(結), '改卡成效': dict(轉), '明細': dict(列), '合計': dict(合), '錯誤卡': [k for k, d in 結.items() if '錯誤' in d], '呼叫數本次': 呼叫[0], '逐卡': 逐, '紀錄': {k: d.get('紀錄') for k, d in 結.items()}}
    OUT.write_text(json.dumps(總, ensure_ascii=False, indent=1), encoding='utf-8')
    if 終:
        print(json.dumps({k: v for k, v in 總.items() if k not in ('逐卡', '紀錄', '明細')}, ensure_ascii=False))
if __name__ == '__main__':
    主()
