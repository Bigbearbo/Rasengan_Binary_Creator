# -*- coding: utf-8 -*-
import sys, os, json, re, random, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), HERE]
OUT_Q = os.path.join(HERE, '新題_換說_v2.json')
OUT_R = os.path.join(HERE, '結果_換說驗新題_v2.json')
OUT_擋 = os.path.join(HERE, '先驗題擋掉_v2.json')

def 做新題():
    import 解析 as J, 換說 as H
    from 分層 import 轉換層 as C
    P = {d['id']: d for d in json.load(open(sys.argv[1], encoding='utf-8'))}
    R = [json.loads(l) for l in open(os.path.join(GM, '正版卡', '正版卡_共用.jsonl'), encoding='utf-8') if l.strip()]
    判 = json.load(open(os.path.join(GM, '分層', 'result_正版卡100.json'), encoding='utf-8'))['寬']['逐題']
    out, 擋 = ([], [])
    for x in R:
        ps = J.parse(x['卡'])
        r0 = C.答(ps, 開=C.寬)
        if r0['status'] != 'ok':
            continue
        鎖 = H.鎖住的數(P[x['題號']]['question'])
        數 = sorted((v for v in H.可換的數(ps) if v.replace(',', '') not in 鎖), key=lambda v: -len(v))
        換 = {v: str(int(v.replace(',', '')) * 2) for v in 數 if int(v.replace(',', '')) * 2 not in {int(u.replace(',', '')) for u in 數}}
        if not 換:
            continue
        r = H.換說(ps, 換, P[x['題號']]['sentences'])
        if r['沒換成']:
            continue
        r1 = C.答(r['卡'], 開=C.寬)
        if r1['status'] != 'ok':
            continue
        壞 = H.先驗題(P[x['題號']]['question'], r['題目'])
        if 壞:
            擋.append({'id': x['題號'], '不過': 壞, '新題': r['題目']})
            continue
        out.append({'id': x['題號'], '原題': P[x['題號']]['question'], '新題': r['題目'], '原分層答': r0['value'], '新分層答': r1['value'], '鎖住沒換': {k: v for k, v in 鎖.items()}, '控制': '不變控制（數字換了、答案應該不變）' if r0['value'] == r1['value'] else None, '原題分層判': 判.get(x['題號'], {}).get('判'), '標': 判.get(x['題號'], {}).get('標')})
    json.dump(out, open(OUT_Q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(擋, open(OUT_擋, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('新題', len(out), '｜原題分層判對', sum((1 for o in out if o['原題分層判'] == '對')), '｜先驗題擋掉', len(擋), '｜不變控制', sum((1 for o in out if o['控制'])))

def 問():
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    from concurrent.futures import ThreadPoolExecutor
    Q = json.load(open(OUT_Q, encoding='utf-8'))
    res = json.load(open(OUT_R, encoding='utf-8')) if os.path.exists(OUT_R) else {}
    Q = Q + [{'id': q['id'] + '#原', '新題': q['原題']} for q in Q]
    todo = [q for q in Q if q['id'] not in res or res[q['id']].get('值') is None]

    def one(q):
        p = "Solve this math word problem. Think step by step briefly, then end with a final line exactly of the form 'ANSWER: <number>' (digits only, no units, no commas).\n\n" + q['新題']
        last = ''
        for t in range(4):
            try:
                txt = pool.ask('nvidia', p, max_tokens=4000, timeout=150)
                m = re.findall('ANSWER:\\s*\\$?(-?[\\d,]*\\.?\\d+)', txt or '')
                return (q['id'], {'值': m[-1].replace(',', '') if m else None, '原文尾': (txt or '')[-300:], '來源': 'nvidia'})
            except Exception as e:
                last = str(e)[:120]
                time.sleep(random.uniform(5, 12))
        return (q['id'], {'值': None, '錯': last})
    with ThreadPoolExecutor(3) as ex:
        for k, v in ex.map(one, todo):
            res[k] = v
            json.dump(res, open(OUT_R, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('完成', sum((1 for v in res.values() if v.get('值') is not None)), '/', len(Q))

def 計分():
    from fractions import Fraction as F
    Q = json.load(open(OUT_Q, encoding='utf-8'))
    res = json.load(open(OUT_R, encoding='utf-8')) if os.path.exists(OUT_R) else {}

    def 判(k, 標):
        v = (res.get(k) or {}).get('值')
        if v is None or 標 is None:
            return '拒'
        try:
            return '對' if F(v) == F(str(標).replace(',', '')) else '錯'
        except Exception:
            return '錯'
    import collections
    c = collections.Counter()
    控 = collections.Counter()
    for q in Q:
        a, b = (判(q['id'] + '#原', q['標']), 判(q['id'], q['新分層答']))
        c[a, b] += 1
        if q.get('控制'):
            控[a, b] += 1
    n = len(Q)
    print(f"題數 {n}｜配對通過（原題對＋變體對）{c['對', '對']}｜原對變體錯 {c['對', '錯']}｜原對變體沒答 {c['對', '拒']}｜原題就錯 {sum((v for (a, _), v in c.items() if a == '錯'))}｜原題沒答 {sum((v for (a, _), v in c.items() if a == '拒'))}")
    print('不變控制（答案不該變）', dict(控))
    print('注意：變體的「對」是和分層算的新答案比；原題分層判錯的題不該算進來，見每題的 原題分層判。')
{'做新題': 做新題, '問': 問, '計分': 計分}[sys.argv[2]]()
