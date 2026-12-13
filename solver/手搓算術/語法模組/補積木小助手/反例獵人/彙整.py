# -*- coding: utf-8 -*-
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '主鏈結果.json'), encoding='utf-8'))['逐']
S = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, '收.jsonl'), encoding='utf-8') if l.strip()}
原 = {'syn-' + json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, '原題.jsonl'), encoding='utf-8') if l.strip()}
盲 = {'syn-' + json.loads(l)['題號']: json.loads(l)['groq'] for l in open(os.path.join(HERE, '盲算.jsonl'), encoding='utf-8') if l.strip()}
A_問句不符 = {f'syn-差多少-{i:02d}' for i in range(10)} | {f'syn-存錢目標-{i:02d}' for i in (1, 2, 4, 5, 7, 8, 9)}
B_有數沒用 = {'syn-同物不同單位-01', 'syn-同物不同單位-03', 'syn-同物不同單位-06', 'syn-同物不同單位-07', 'syn-if假設-06', 'syn-合計含扣掉-07'}
C_卡錯 = {'syn-平均-03', 'syn-平均-06', 'syn-平均-08', 'syn-別人的剩下-01'}
with open(os.path.join(HERE, '候選.jsonl'), 'w', encoding='utf-8') as f:
    for k, v in R.items():
        j = (v['判'] or {}).get('判')
        if j == '錯':
            定 = '主鏈缺守門：英文問句形狀（差／缺）跟 ask 不符卻照答；卡的 ask 也寫錯' if k in A_問句不符 else '主鏈錯：有事實行沒用到卻照答（舊層 全功能／寬／動詞量 沒有『沒用到的數要說原因』守門）' if k in B_有數沒用 else '卡錯（ask 帶算式或事實寫錯）' if k in C_卡錯 else '待查'
        else:
            定 = {'對': '對', '拒': '拒（不算反例）'}.get(j, str(j))
        x = S[k]
        f.write(json.dumps({'題號': k, '邊界': x['邊界'], '題': x['題'], '卡': x['卡'], 'minimax答': 原[k]['答'], 'groq答': 盲.get(k), '主鏈': v['判'], '答者': v['答者'], '判定': 定}, ensure_ascii=False) + '\n')
print('寫好', len(R))
