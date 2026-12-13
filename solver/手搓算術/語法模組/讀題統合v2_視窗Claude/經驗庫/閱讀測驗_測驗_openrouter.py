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
模型 = 'nvidia/nemotron-3.5-lightning:free'
for i, a in enumerate(sys.argv):
    if a == '--模型':
        模型 = sys.argv[i + 1]
簡 = 模型.split('/')[-1].replace(':free', '')
ZIP = '__internal__/視窗AI(APP)用\\20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
R1 = HERE / '回覆_qwen3.8-27b.jsonl'
快取檔 = HERE / f'回覆_測驗_{簡}.jsonl'
OUT = HERE / f'result_閱讀測驗測驗_{簡}.json'
快取 = {}
if 快取檔.exists():
    for l in 快取檔.read_text(encoding='utf-8').splitlines():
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
            c, fin, u = AD.openrouter(文, 模型, cap)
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

def 做(parsed, 題目, 對調否, log):

    def f(q):
        if q['型'] == '填':
            raw = 叫(q['給模型'], 12)
            m = re.search('-?\\d[\\d,]*\\.?\\d*', raw)
            a = m.group(0).replace(',', '').rstrip('.') if m else raw
            log.append({'種': q.get('種'), '型': '填', '文': q['給模型'], '回': raw, '期望': q.get('期望'), '答': a})
            return a
        q2 = q
        反 = None
        if 對調否:
            ks = list(q['選項'])
            vs = [q['選項'][k] for k in ks][::-1]
            q2 = dict(q, 選項=dict(zip(ks, vs)))
            反 = {k: ks[len(ks) - 1 - i] for i, k in enumerate(ks)}
            文 = T.測驗題文(q2, T.短文(parsed, 題目), 'en')
        else:
            文 = q['給模型']
        raw = 叫(文, 8)
        m = re.match('\\W*([ABCDEF])\\b', raw or '', re.I)
        顯 = m.group(1).upper() if m else '?'
        原 = 反.get(顯, 顯) if 反 else 顯
        log.append({'種': q.get('種'), '型': '選', '文': 文, '回': raw, '顯示字母': 顯, '答': 原, '期望': q.get('期望')})
        return 原
    try:
        return T.測驗(parsed, f, 'en', 題目, 8)
    except SystemExit:
        raise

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
        row = {}
        for 式, 反 in (('正序', False), ('對調', True)):
            log = []
            try:
                d = 做(ps, probs[pid], 反, log)
                row[式] = {'原結果': {k: d['原結果'].get(k) for k in ('status', 'value')}, '結果': {k: d['結果'].get(k) for k in ('status', 'value')}, '改了': d['改了'], '紀錄': log, '不同': [bool(x[2]) for x in d['紀錄']]}
            except SystemExit:
                raise
            except Exception as e:
                row[式] = {'錯誤': repr(e)[:150], '紀錄': log}
        結[key] = row
        x = row['正序']
        print(key, len(x.get('紀錄', [])), '改', x.get('改了'), [l['答'] for l in x.get('紀錄', [])], flush=True)
        彙(結)
    彙(結, True)

def 彙(結, 終=False):
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))
    總 = {'模型': 模型, '卡數': len(結)}
    轉 = {式: collections.Counter() for 式 in ('正序', '對調')}
    列 = {式: collections.defaultdict(list) for 式 in ('正序', '對調')}
    題數 = collections.Counter()
    顯示 = collections.Counter()
    期望字母 = collections.Counter()
    不同數 = {式: [0, 0] for 式 in ('正序', '對調')}
    逐 = {}
    for key, row in 結.items():
        g = gold[key.split('|')[0]]
        逐[key] = {}
        for 式 in ('正序', '對調'):
            d = row[式]
            if '錯誤' in d:
                逐[key][式] = {'錯誤': d['錯誤']}
                continue
            前, 後 = (對錯(d['原結果'], g), 對錯(d['結果'], g))
            轉[式][前 + '→' + 後] += 1
            列[式][前 + '→' + 後].append(key)
            for l, 不 in zip(d['紀錄'], d['不同']):
                不同數[式][0] += 1
                不同數[式][1] += 不
                if l['型'] == '選':
                    顯示[式 + '_顯示' + l['顯示字母']] += 1
                    期望字母[式 + '_期望' + str(l['期望'])] += 1
            逐[key][式] = {'前': 前, '後': 後, '改了': d['改了'], '答': [l['答'] for l in d['紀錄']], '期': [l['期望'] for l in d['紀錄']]}
    總['1_改卡成效'] = {式: dict(轉[式]) for 式 in 轉}
    總['1_改卡明細'] = {式: dict(列[式]) for 式 in 列}
    總['2_回答和卡不同(題數/總題)'] = {式: f'{不同數[式][1]}/{不同數[式][0]}' for 式 in 不同數}
    總['3_偏A_顯示字母分布'] = dict(顯示)
    總['3_期望字母分布'] = dict(期望字母)
    總['4_負例train-6806'] = {k: 逐.get(k) for k in ('train-6806|有經驗', 'train-6806|無經驗')}
    總['呼叫數本次'] = 呼叫[0]
    總['逐卡'] = 逐
    OUT.write_text(json.dumps(總, ensure_ascii=False, indent=1), encoding='utf-8')
    if 終:
        print(json.dumps({k: v for k, v in 總.items() if k != '逐卡'}, ensure_ascii=False))
if __name__ == '__main__':
    主()
