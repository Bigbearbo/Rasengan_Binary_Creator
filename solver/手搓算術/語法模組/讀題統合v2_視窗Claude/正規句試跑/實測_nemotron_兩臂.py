# -*- coding: utf-8 -*-
import sys, os, re, json, time, random, zipfile, hashlib, importlib.util, collections
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), os.path.join(HERE, '..'), '__internal__/三方討論', '__internal__/ai-call']
from 分層 import 正規句 as N
import 隱私篩
import 閱讀測驗_叫模型_Claude代跑 as AD

def 載(名):
    s = importlib.util.spec_from_file_location(名, os.path.join(HERE, 名 + '.py'))
    m = importlib.util.module_from_spec(s)
    sys.argv = sys.argv[:1]
    s.loader.exec_module(m)
    return m
S = 載('試跑')
H2 = 載('保留題')
L = 載('量_兩種寫法')
模型 = 'nvidia/nemotron-3.5-lightning-30b-a3b'
ZIP = '__internal__/視窗AI(APP)用\\20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
快取檔 = os.path.join(HERE, 'result_改寫快取_nemotron_兩臂.jsonl')
OUT = os.path.join(HERE, 'result_實測_nemotron_兩臂.json')
快取 = {}
if os.path.exists(快取檔):
    for l in open(快取檔, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            快取[r['h']] = r['raw']

def 叫(文):
    h = hashlib.sha1((模型 + '\n' + 文).encode('utf-8')).hexdigest()
    if h in 快取:
        return 快取[h]
    ok, t, why = 隱私篩.check(文, max_len=12000)
    if not ok or t != 文:
        raise RuntimeError('隱私篩不送 ' + str(why))
    for _ in range(40):
        try:
            time.sleep(random.uniform(2, 5))
            c, _f, _u = AD.nvidia(文, 模型, 2500)
            raw = re.sub('<think>.*?</think>', '', c or '', flags=re.S).strip()
            with open(快取檔, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'h': h, 'raw': raw, '文': 文}, ensure_ascii=False) + '\n')
            快取[h] = raw
            return raw
        except Exception as e:
            m = str(e)
            print('失敗', m[:100], flush=True)
            if 'daily' in m.lower() or 'reserve' in m.lower():
                raise SystemExit('額度到')
            time.sleep(70)
    raise SystemExit('連續失敗')
if __name__ == '__main__':
    probs = {d['id']: d['question'] for d in (json.loads(l) for l in zipfile.ZipFile(ZIP).open('problems.jsonl'))}
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))
    屬 = {k: '寫得出' if k in S.寫得出 else '寫不出' for k in list(S.寫得出) + list(S.寫不出)}
    屬.update({k: '保留' for k in H2.題})
    assert all((k.startswith('train-') for k in 屬))
    out = []
    for k in 屬:
        列 = {'題號': k, '屬': 屬[k], '原題': probs[k], '標答': str(gold[k])}
        for w in ('事件', '列式'):
            raw = 叫(N.提示(probs[k], w))
            v, why, 值 = L.判(raw, probs[k], gold[k])
            句們 = N.切句(raw)
            卡 = N.讀(句們) if len(句們) >= 2 else []
            列[w] = {'判': v, '因': why, '值': 值, '改寫': 句們, '讀得進': bool(卡) and (not any((x['概念'] == '未讀' for x in 卡))), '未讀句': [x['參數'][0] for x in 卡 if x['概念'] == '未讀'], '卡': [f"{x['概念']}{x['參數']}" for x in 卡]}
            print(k, w, v, why[:50], flush=True)
        out.append(列)
        json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for w in ('事件', '列式'):
        print(w, collections.Counter((o[w]['判'] for o in out)), '讀得進', sum((o[w]['讀得進'] for o in out)))
