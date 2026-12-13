# -*- coding: utf-8 -*-
import sys, json, re, time, random, zipfile, hashlib, collections, copy
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
V2 = HERE.parent
GM = V2.parent
sys.path[:0] = [str(HERE), str(V2), str(GM), str(GM / '資訊句'), '__internal__/三方討論']
import 解析 as J
from 分層 import 閱讀測驗 as T
import 閱讀測驗_叫模型_Claude代跑 as AD
import 隱私篩
模型 = 'google/gemma-4-31b-it:free'
上限 = 10 ** 9
for i, a in enumerate(sys.argv):
    if a == '--模型':
        模型 = sys.argv[i + 1]
    if a == '--上限':
        上限 = int(sys.argv[i + 1])
簡 = 模型.split('/')[-1].replace(':free', '')
ZIP = '__internal__/視窗AI(APP)用\\20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
R1 = HERE / '回覆_qwen3.8-27b.jsonl'
快取檔 = HERE / f'回覆_閱讀測驗對話_{簡}.jsonl'
OUT = HERE / f'result_閱讀測驗對話_{簡}.json'
負卡 = 'train-6806|有經驗'
呼叫數 = [0]
快取 = {}
if 快取檔.exists():
    for l in 快取檔.read_text(encoding='utf-8').splitlines():
        if l.strip():
            r = json.loads(l)
            快取[r['h']] = r

class 用完(Exception):
    pass

def 叫(文):
    h = hashlib.sha1((模型 + '\n' + 文).encode('utf-8')).hexdigest()
    if h in 快取:
        return 快取[h]['raw']
    ok, t, why = 隱私篩.check(文, max_len=12000)
    if not ok or t != 文:
        raise RuntimeError('隱私篩不送 ' + str(why))
    if 呼叫數[0] >= 上限:
        raise 用完()
    for k in range(40):
        try:
            time.sleep(random.uniform(1, 3))
            c, fin, u = AD.openrouter(文, 模型, 8)
            呼叫數[0] += 1
            raw = re.sub('<think>.*?</think>', '', c or '', flags=re.S).strip()
            with 快取檔.open('a', encoding='utf-8') as f:
                f.write(json.dumps({'h': h, 'raw': raw, '模型': 模型}, ensure_ascii=False) + '\n')
            快取[h] = {'raw': raw}
            return raw
        except Exception as e:
            m = str(e)
            print('失敗', m[:110], flush=True)
            if 'reserve' in m.lower() or 'daily limit' in m.lower():
                raise 用完()
            time.sleep(75)
    raise 用完()

def 字母(raw):
    m = re.match('\\W*([ABC])\\b', raw or '', re.I)
    return m.group(1).upper() if m else '?'

def 對調(q):
    ks = list(q['選項'])
    vs = [q['選項'][k] for k in ks][::-1]
    新 = copy.deepcopy(q)
    新['選項'] = {k: v for k, v in zip(ks, vs)}
    新['_反'] = {k: ks[len(ks) - 1 - i] for i, k in enumerate(ks)}
    return 新

def 卡(txt):
    ls = [l.strip() for l in str(txt or '').splitlines() if re.match('\\s*[a-z_]+\\(', l)]
    return J.parse(ls) if ls else []

def 對話(parsed, 對調否=False, 壞值=None):
    log = []

    def f(q):
        q2 = 對調(q) if 對調否 else q
        if 壞值 is not None and q['來源'] == '確認':
            q2 = copy.deepcopy(q2)
            q2['問'] = re.sub('That gives [^\\n]*?\\. Is this', f'That gives {壞值}. Is this', q2['問'])
        文 = T.題文(q2)
        raw = 叫(文)
        l = 字母(raw)
        orig = q2.get('_反', {}).get(l, l)
        log.append({'來源': q['來源'], '題文': 文, '回': raw, '字母': l, '原字母': orig})
        return orig
    try:
        r = T.對話(parsed, f, 語='en', 最多=4)
    except TypeError as e:
        return {'錯誤': '說不出白話：' + str(e)[:60], 'log': log}
    return {'紀錄': log, '停': r['停'], '狀態': r['結果'].get('status'), '值': r['結果'].get('value'), 'log': log}

def 主():
    rs = [json.loads(l) for l in R1.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    gold = None
    結 = {}
    try:
        for r in rs:
            key = r['key']
            ps = 卡(r['answer'])
            row = {}
            a0 = T.算(ps) if ps else {'status': '拒', 'value': None}
            row['卡'] = {'狀態': a0['status'], '值': a0.get('value')}
            if a0['status'] == 'ok':
                pass
            row['正序'] = 對話(ps)
            row['對調'] = 對話(ps, 對調否=True)
            ok = a0['status'] == 'ok'
            if ok:
                try:
                    壞 = str(int(F(str(a0['value']))) + random.Random(key).choice([1, 2, 3, 7, 10]))
                except Exception:
                    壞 = '999'
                row['人造負例'] = 對話(ps, 壞值=壞)
                row['壞值'] = 壞
            結[key] = row
            print(key, row['卡'], [x['字母'] for x in row['正序'].get('log', [])], [x['字母'] for x in row['對調'].get('log', [])], flush=True)
    except 用完:
        print('停在額度／上限', flush=True)
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))
    彙(結, gold)

def 對錯(狀態, 值, g):
    return '拒' if 狀態 != 'ok' else '對' if F(str(值)) == F(str(g).replace(',', '')) else '錯'

def 彙(結, gold):
    總 = {'模型': 模型, '呼叫數本次': 呼叫數[0], '題數': len(結)}
    字母數 = {'正序': collections.Counter(), '對調': collections.Counter()}
    逐 = {}
    負 = []
    停題 = []
    原對 = {}
    人造 = collections.Counter()
    for key, row in 結.items():
        pid = key.split('|')[0]
        g = gold[pid]
        基 = 對錯(row['卡']['狀態'], row['卡']['值'], g)
        for 式 in ('正序', '對調'):
            for x in row[式].get('log', []):
                if x['來源'] == '確認':
                    字母數[式][x['原字母'] if 式 == '正序' else '顯示' + x['字母']] += 1
        逐[key] = {'卡原判': 基, '壞值': row.get('壞值')}
        for 式 in ('正序', '對調', '人造負例'):
            if 式 in row:
                d = row[式]
                逐[key][式] = {'字母': [x['字母'] for x in d.get('log', [])], '停': d.get('停'), '狀態': d.get('狀態'), '值': d.get('值'), '錯誤': d.get('錯誤')}
        for 式 in ('正序', '對調'):
            d = row[式]
            if d.get('停'):
                停題.append({'key': key, '式': 式, '停': d['停'], '卡原判': 基, '字母': [x['字母'] for x in d['log']], '最後題': d['log'][-1]['題文'][:600]})
        if 基 == '對':
            原對[key] = {}
            for 式 in ('正序', '對調'):
                d = row[式]
                if d.get('錯誤'):
                    原對[key][式] = '說不出白話（未問）'
                elif d.get('停'):
                    原對[key][式] = '拒（停：' + d['停'] + '）'
                else:
                    原對[key][式] = 對錯(d['狀態'], d['值'], g)
        if '人造負例' in row:
            d = row['人造負例']
            c = [x for x in d.get('log', []) if x['來源'] == '確認']
            if c:
                人造[c[0]['字母']] += 1
    if 負卡 in 結:
        d = 結[負卡]
        負 = {'卡原判': 逐[負卡]['卡原判'], '正序字母': [x['字母'] for x in d['正序'].get('log', [])], '對調字母(顯示)': [x['字母'] for x in d['對調'].get('log', [])], '對調原字母': [x['原字母'] for x in d['對調'].get('log', [])]}
    一致 = 0
    有 = 0
    顯示A = 0
    顯示 = 0
    for key, row in 結.items():
        for 式 in ('正序', '對調'):
            for x in row[式].get('log', []):
                顯示 += 1
                顯示A += x['字母'] == 'A'
        a = [x['原字母'] for x in row['正序'].get('log', [])]
        b = [x['原字母'] for x in row['對調'].get('log', [])]
        if a and b:
            有 += 1
            一致 += a[0] == b[0]
    總.update({'1_負例': {'已知錯卡': 負, '人造負例_確認題回答分布(A=照樣確認)': dict(人造)}, '2_順序': {'顯示成A的比例': f'{顯示A}/{顯示}', '第一題內容一致(正序vs對調)': f'{一致}/{有}', '確認題字母分布': {k: dict(v) for k, v in 字母數.items()}}, '3_停題': 停題, '4_原本答對': 原對, '4_統計': {式: dict(collections.Counter((v.get(式) for v in 原對.values()))) for 式 in ('正序', '對調')}})
    總['逐卡'] = 逐
    OUT.write_text(json.dumps(總, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in 總.items() if k not in ('逐卡', '3_停題', '4_原本答對')}, ensure_ascii=False))
if __name__ == '__main__':
    主()
