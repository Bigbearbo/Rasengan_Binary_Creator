# -*- coding: utf-8 -*-
import sys, os, re, json, time, random, zipfile, hashlib, importlib.util
sys.dont_write_bytecode = True
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), os.path.join(HERE, '..'), '__internal__/三方討論', '__internal__/ai-call']
from 分層 import 正規句 as N, 轉換層 as C
import 隱私篩
import 閱讀測驗_叫模型_Claude代跑 as AD
spec = importlib.util.spec_from_file_location('試跑', os.path.join(HERE, '試跑.py'))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
模型 = 'nvidia/nemotron-3.5-lightning-30b-a3b'
ZIP = '__internal__/視窗AI(APP)用\\20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
快取檔 = os.path.join(HERE, 'result_改寫快取_nemotron.jsonl')
臂 = '列式' if '--列式' in sys.argv else '事件'
組 = '保留' if '--保留' in sys.argv else '22'
OUT = os.path.join(HERE, 'result_實測_nemotron.json' if (臂, 組) == ('事件', '22') else f'result_實測_nemotron_{臂}_{組}.json')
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
    for _ in range(30):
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

def 切句(raw):
    句們 = []
    for 行 in raw.splitlines():
        行 = re.sub('^\\s*(?:[-*•]+|\\d+[.)])\\s*', '', 行.strip()).strip('*` ')
        if not 行 or 行.startswith('#') or (行.lower().startswith(('here', 'rewritten', 'note', 'sure')) and 行.endswith(':')):
            continue
        行 = re.sub('\\b(Mr|Mrs|Ms|Dr)\\.', '\\1<D>', 行)
        for p in re.split('(?<=[a-z0-9%\\)][.?])\\s+(?=[A-Z])', 行):
            p = p.replace('<D>', '.').strip()
            if p:
                句們.append(p)
    return 句們
if __name__ == '__main__':
    probs = {d['id']: d['question'] for d in (json.loads(l) for l in zipfile.ZipFile(ZIP).open('problems.jsonl'))}
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))
    if 組 == '保留':
        spec2 = importlib.util.spec_from_file_location('保留題', os.path.join(HERE, '保留題.py'))
        H2 = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(H2)
        題們 = list(H2.題)
        屬 = {k: '保留' for k in 題們}
    else:
        題們 = list(S.寫得出) + list(S.寫不出)
        屬 = {k: '寫得出' if k in S.寫得出 else '寫不出' for k in 題們}
    out = []
    if 臂 == '列式':
        _f = getattr(N, '樣子說明_列式', None)
        if _f is None:
            _p = os.path.join(HERE, '列式提示.py')
            if not os.path.exists(_p):
                raise SystemExit('還沒有列式提示')
            _s = importlib.util.spec_from_file_location('列式提示', _p)
            _m = importlib.util.module_from_spec(_s)
            _s.loader.exec_module(_m)
            _f = _m.樣子說明
        說明 = _f()
    else:
        說明 = N.樣子說明()
    assert all((k.startswith('train-') for k in 題們))
    for k in 題們:
        文 = 說明 + '\n\nProblem:\n' + probs[k] + '\n\nRewritten sentences (one per line, nothing else):'
        raw = 叫(文)
        句們 = 切句(raw)
        卡 = N.讀(句們) if 句們 else []
        未讀 = [x['參數'][0] for x in 卡 if x['概念'] == '未讀']
        r = C.答(卡, 開=C.寬, 行守門=C.層守門(卡)) if 卡 else {'status': 'refused', 'reason': '沒有句子'}
        判 = '拒' if r['status'] != 'ok' else '對' if F(str(r['value'])) == F(str(gold[k]).replace(',', '')) else '錯'
        out.append({'題號': k, '屬': 屬[k], '原題': probs[k], '模型改寫': 句們, '讀得進': bool(卡) and (not 未讀), '未讀句': 未讀, '卡': [f"{x['概念']}{x['參數']}" for x in 卡], '判': 判, '答': r.get('value'), '拒因': r.get('reason'), '標答': str(gold[k])})
        print(k, 判, '未讀%d' % len(未讀), '答', r.get('value'), '標答', gold[k], flush=True)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print('共', len(out), '讀得進', sum((o['讀得進'] for o in out)), Counter((o['判'] for o in out)))
