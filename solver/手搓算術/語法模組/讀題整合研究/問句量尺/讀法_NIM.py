# -*- coding: utf-8 -*-
import sys, json, re, time, random
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/三方討論')
import 免費AI池 as pool
import 隱私篩 as P
出 = HERE / '讀法_NIM結果.json'
提示 = 'For each numbered question below, say WHO the answer belongs to, WHAT is being counted, and WHEN.\nReply with exactly one JSON object per line, nothing else:\n{{"i": <number>, "owner": "<first name in lowercase, or - if the question names no person; never guess for he/she/they>", "item": "<the thing counted, singular noun, lowercase; use usd for money>", "time": "<now | start | left | end | ->"}}\ntime: left = what remains; start = what was there at first; end = after everything; now = currently; - = not said.\n\n{題}\n'

def main():
    a = sys.argv
    模型 = a[a.index('--模型') + 1] if '--模型' in a else None
    批 = int(a[a.index('--批') + 1]) if '--批' in a else 8
    D0 = json.loads((HERE / '標準_300.json').read_text(encoding='utf-8'))
    qs = [x['問句'] for x in D0 if not (x['主'] == '名值' or any((c in x['物'] for c in '·,()')))]
    結 = json.loads(出.read_text(encoding='utf-8')) if 出.exists() else {}
    結 = {q: v for q, v in 結.items() if v}
    待 = [q for q in qs if q not in 結]
    擋 = 0
    可 = []
    for q in 待:
        ok, txt, why = P.check(q)
        if ok:
            可.append(txt)
        else:
            擋 += 1
    print('待問', len(待), '隱私篩擋', 擋)
    for k in range(0, len(可), 批):
        塊 = 可[k:k + 批]
        題 = '\n'.join((f'{i + 1}. {q}' for i, q in enumerate(塊)))
        try:
            r = pool.ask('nvidia', 提示.format(題=題), model=模型, max_tokens=900, timeout=120, no_think=True)
        except Exception as e:
            print('呼叫失敗', repr(e)[:120])
            time.sleep(20)
            continue
        got = {}
        for l in str(r).splitlines():
            m = re.search('\\{.*\\}', l)
            if m:
                try:
                    d = json.loads(m.group(0))
                    got[int(d['i'])] = [str(d.get('owner', '-')).lower(), str(d.get('item', '')).lower(), str(d.get('time', '-')).lower()]
                except Exception:
                    pass
        for i, q in enumerate(塊):
            if got.get(i + 1):
                結[q] = got[i + 1]
        if not got:
            print('這批沒解析出來，前 200 字：', repr(r)[:200], flush=True)
        出.write_text(json.dumps(結, ensure_ascii=False, indent=1), encoding='utf-8')
        print(k, '收', len(got), '/', len(塊))
        time.sleep(random.uniform(4, 9))
if __name__ == '__main__':
    main()
