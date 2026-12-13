# -*- coding: utf-8 -*-
import sys, json, re, time, random, collections
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
GRAM = HERE.parent.parent
sys.path.insert(0, str(GRAM / '英文階梯'))
sys.path.insert(0, str(GRAM))
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/三方討論')
規則 = [('連字號後空格', re.compile('[A-Za-z]- [a-z]')), ('空格在標點前', re.compile('[A-Za-z0-9] [,.;:!?](?=\\s|$)')), ('連續空格', re.compile('\\S  +\\S')), ('標點重複', re.compile('\\?\\.|\\.\\?|,,|\\.\\.(?!\\.)|\\?\\?|!!')), ('標點後無空格', re.compile('[a-z][,;][A-Za-z]|[a-z]\\.[A-Z][a-z]')), ('數字單位黏連', re.compile('\\b\\d+(?:\\.\\d+)?(?:kg|km|cm|mm|lb|lbs|oz|ml|pm|am|min|hr|hrs)\\b')), ('小寫句首', re.compile('[.?!] [a-z]{2,}')), ('符號前後空格異常', re.compile('\\$ \\d|\\d \\$|\\d ,\\d|\\( | \\)'))]

def 判(txt):
    t = txt.strip()
    出 = []
    for 名, r in 規則:
        m = r.search(t)
        if m:
            a = max(0, m.start() - 15)
            出.append((名, t[a:m.end() + 15]))
    if t.count('(') != t.count(')') or t.count('"') % 2:
        出.append(('括號引號不成對', t[:60]))
    if t and t[-1] not in '.?!"\')':
        出.append(('句尾無標點', t[-40:]))
    return 出

def 題源():
    out = []
    for i, l in enumerate(open(GRAM / '資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8')):
        out.append((f'gsm8k-train-{i}', json.loads(l)['question']))
    import 外池
    for 來, 號, 文, _ in 外池.外池題():
        out.append((f'{來}-{號}', 文))
    return out

def 掃():
    src = 題源()
    n = 0
    cnt = collections.Counter()
    with open(HERE / '候選.jsonl', 'w', encoding='utf-8') as f:
        for 號, 文 in src:
            hits = 判(文)
            if hits:
                n += 1
                for 名, 片 in hits:
                    cnt[名] += 1
                f.write(json.dumps({'題號': 號, '題文': 文, '候選': hits}, ensure_ascii=False) + '\n')
    print('總題', len(src), '有候選', n, dict(cnt))
提示 = 'You check math word problems for FORMAT errors only (stray spaces, wrong punctuation, typos, unbalanced quotes/brackets, glued units). Do NOT judge math or content.\nFor each numbered item, a flagged snippet is given from a problem. Decide if it is a real format error.\nReply one JSON object per line, nothing else:\n{{"i": <n>, "error": true|false, "kind": "<short english label>", "fixed": "<corrected snippet, only that snippet, numbers unchanged>"}}\n\n{題}\n'

def 叫判():
    import 免費AI池 as pool
    import 隱私篩 as P
    最多 = int(sys.argv[sys.argv.index('--最多') + 1]) if '--最多' in sys.argv else 1000
    rows = [json.loads(l) for l in open(HERE / '候選.jsonl', encoding='utf-8')]
    random.seed(7)
    byk = collections.defaultdict(list)
    for r in rows:
        byk[r['候選'][0][0]].append(r)
    for v in byk.values():
        random.shuffle(v)
    選 = []
    seen = set()
    while len(選) < 最多 and any(byk.values()):
        for k in list(byk):
            while byk[k]:
                r = byk[k].pop()
                if r['題號'] not in seen:
                    seen.add(r['題號'])
                    選.append(r)
                    break
            if len(選) >= 最多:
                break
    模型s = ['nvidia/nemotron-3.5-lightning-30b-a3b', 'z-ai/glm-5.3-flash', 'moonshotai/kimi-k3.1-pro']
    項 = []
    for r in 選:
        ok, _, _ = P.check(r['題文'])
        if not ok:
            continue
        for 名, 片 in r['候選'][:2]:
            項.append((r['題號'], 名, 片))
    out = HERE / '模型判讀.jsonl'
    done = set()
    if out.exists():
        for l in open(out, encoding='utf-8'):
            d = json.loads(l)
            done.add((d['題號'], d['類型'], d['原片段']))
    項 = [x for x in 項 if x not in done]
    calls = 0
    批 = 8
    with open(out, 'a', encoding='utf-8') as f:
        for k in range(0, len(項), 批):
            塊 = 項[k:k + 批]
            題 = '\n'.join((f'{i + 1}. [{名}] {片!r}' for i, (_, 名, 片) in enumerate(塊)))
            m = 模型s[calls % 3]
            try:
                r = pool.ask('nvidia', 提示.format(題=題), model=m, max_tokens=900, timeout=120, no_think=True)
            except Exception as e:
                print('呼叫失敗', repr(e)[:150])
                if '429' in repr(e) or 'rate' in repr(e).lower():
                    print('被限流，停手')
                    break
                time.sleep(20)
                calls += 1
                continue
            calls += 1
            got = {}
            for l in str(r).splitlines():
                mm = re.search('\\{.*\\}', l)
                if mm:
                    try:
                        d = json.loads(mm.group(0))
                        got[int(d['i'])] = d
                    except Exception:
                        pass
            for i, (號, 名, 片) in enumerate(塊):
                d = got.get(i + 1)
                if d:
                    f.write(json.dumps({'題號': 號, '類型': 名, '原片段': 片, '模型': m, 'error': d.get('error'), 'kind': d.get('kind'), 'fixed': d.get('fixed')}, ensure_ascii=False) + '\n')
            f.flush()
            print(k, len(got), '/', len(塊), m, flush=True)
            time.sleep(random.uniform(4, 9))
    print('呼叫次數', calls, '送出片段', len(項), '題', len(選))
if __name__ == '__main__':
    {'掃': 掃, '判': 叫判}[sys.argv[1]]()
