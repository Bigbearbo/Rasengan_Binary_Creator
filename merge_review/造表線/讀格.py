# -*- coding: utf-8 -*-
import json, os, sys, re, random, copy
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
Z = Z2.Z
import 英文讀解 as ER
全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
R = [json.loads(l) for l in open('句級結果.jsonl')]
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 11)
random.shuffle(R)
上限 = int(sys.argv[2]) if len(sys.argv) > 2 else 45
n = 0

def 帳(T):
    return {'價': dict(getattr(T, '價', {})), '買': [dict(b) for b in getattr(T, '買', [])], '每': [dict(e) for e in T.每], '率': [{k: v for k, v in r.items()} for r in T.率], '調': list(getattr(T, '調', [])), '付': getattr(T, '付', None), '屬和': getattr(T, '屬和', None)}
Z2.追蹤帳 = 帳
寫 = 棄 = 0
for r in R:
    q = re.sub('\\s+', ' ', 全[int(r['題號'].split('-')[1])]['question']).strip()
    Z2.追蹤 = []
    try:
        Z2.造(q)
    except Exception as e:
        pass
    for s, 行, b0, b1, 因, 名表 in Z2.追蹤:
        if not re.search('\\d', s):
            continue
        名 = {v[0]: k for k, v in 名表.items()}
        換 = lambda x: re.sub('(人|處|物)\\d+', lambda m: 名.get(m.group(0), m.group(0)).replace('物:', ''), str(x))
        出 = [換(x) for x in 行]
        if b1:
            for k in b1:
                if b1[k] != b0[k]:
                    新_ = [x for x in b1[k] if x not in b0[k]] if isinstance(b1[k], list) else {a: c for a, c in b1[k].items() if b0[k].get(a) != c} if isinstance(b1[k], dict) else b1[k]
                    出.append('〔' + k + '〕' + 換(新_))
        n += 1
        if 出:
            寫 += 1
            print(f'{n:3d} {s[:120]}\n      → ' + ' ; '.join(出)[:230])
        else:
            棄 += 1
            print(f"{n:3d} {s[:120]}\n      ✗ {因 or '（沒有寫出任何列）'}")
        if n >= 上限:
            break
    if n >= 上限:
        break
Z2.追蹤 = None
print('有數字的短句', n, '寫出', 寫, '沒寫', 棄)
