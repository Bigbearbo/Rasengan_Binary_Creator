# -*- coding: utf-8 -*-
import sys, json, re
from collections import Counter, defaultdict
sys.path.insert(0, '__internal__/資訊句')
sys.stdout.reconfigure(encoding='utf-8')
import 填表_引導閱讀 as R
import 填表讀題 as T
R.REPLAY = True
side = R.C._side()
old = json.loads((T.OUTD / '引導閱讀_回覆.json').read_text(encoding='utf-8'))
keys = list(old['155']['題'])
gpt = T.解析回覆(R.C.GPT_REPLY.read_text(encoding='utf-8'))
S, gold, s351 = R.C._gold()

def silver_rows(k):
    if k not in gpt:
        return None
    t = T.出表(side['題'][k]['q'])
    rg = T.跑(t, T.解析表(gpt[k]), 覆蓋線=False, G1影子=False)
    if rg['status'] != 'ok' or R.P2._judge(rg, side['題'][k], gold, S, s351) != '對':
        return None
    return {x['id']: (list(x['cells']) + ['-'] * 6)[:6] for x in T.解析表(gpt[k])}

def stub(prompt):
    if 'one letter' in prompt:
        return 'Answer: A'
    m = re.search('Sentence: "([^"]+)"', prompt)
    n = re.search('In this sentence, "([^"]+)" is the number', prompt)
    if m and n:
        after = m.group(1).split(n.group(1), 1)[-1].split()
        return 'Answer: ' + ' '.join(after[:3]).strip('.,')
    if m:
        return 'Answer: ' + m.group(1).split()[0]
    return 'Answer: A'
SIL = {k: silver_rows(k) for k in keys}
NOMIN = {'he', 'she', 'they', 'i', 'we', 'you'}
LEAK = re.compile("\\bNone\\b|-'s\\b| _ |about None|\\b_'s\\b")

def audit(v3, QS, SILV):
    R.V3 = v3
    items = []
    P = {k: R.題(k, q) for k, q in QS.items()}
    for step in ('1', '2', 'build', '3', '4', '5'):
        if step == 'build':
            for p in P.values():
                p.build_rows()
            continue
        todo = [(p, x) for p in P.values() for x in getattr(p, 'q' + step)()]
        outs = [stub(x[1]) for _, x in todo]
        for (p, x), o in zip(todo, outs):
            items.append((p, step, x))
            getattr(p, 'a' + step)(x[0], x[1], o, *x[2:])
    cls = Counter()
    ex = {}
    per = []
    for p, step, x in items:
        cell, prompt = (x[0], x[1])
        opts = x[2] if len(x) > 2 else None
        kind = x[3] if len(x) > 3 else None
        tail = prompt.split('\n\n', 1)[-1]
        r = p.rows.get(cell, {})
        tags = []
        if LEAK.search(tail):
            tags.append('②渲染：內部值外漏')
        sil = SILV.get(p.k)
        if step == '1':
            c = next((c for c in p.t['子句'] if c['id'] == cell), None)
            first = (re.findall('[A-Za-z]+', c['text']) or [''])[0].lower() if c else ''
            roles = [w for w in p.t['候選']['things'] if re.search(f'\\b(her|his|their)\\s+{re.escape(w)}\\b', (c or {}).get('text', '').lower())]
            if 'Who is this sentence about' in tail and (first in R.PRON or roles):
                tags.append('①意圖：問『這句關於誰』有歧義（代名詞／句中另有角色名詞）')
            m = re.search('who is "([^"]+)"\\?', tail)
            if m and c:
                x = m.group(1).lower()
                ws = [w.lower() for w in re.findall('[A-Za-z]+', c['text'])]
                nxt = ws[1] if len(ws) > 1 else ''
                cand = set(p.t['候選']['who']) | set(p.t['候選']['things']) | set(p.t['候選']['units'])
                if x not in NOMIN or ws[:1] != [x] or nxt in cand or (nxt.rstrip('s') in cand):
                    tags.append(f'①意圖：問代名詞「{m.group(1)}」但它不是主詞')
            m = re.search('"([^"]+)" means whose ', tail)
            if m and c and any((re.search(f'\\b{re.escape(w)}\\b', c['text'].lower()) for w in p.t['候選']['who'])):
                tags.append(f'①意圖：問所有格「{m.group(1)}」但句中有人名')
        if step == '3' and kind != '方向':
            if r.get('action') in R.EVENT_ACT:
                tags.append('①意圖：事件句問 start/now')
            if sil and cell in sil and opts:
                g = sil[cell][4].strip().lower()
                if g not in ('', '_') and g not in [o.lower() for o in opts]:
                    tags.append(f'③選項：銀標準 when={g} 不在選單')
        if step == '4':
            for o in opts or []:
                m = re.search('(S\\w+)$', o)
                b = m.group(1) if m else None
                if b and (not (p.rows.get(b, {}).get('who') and p.rows.get(b, {}).get('what'))):
                    tags.append('①意圖：關係基準列的人物／物品未定')
                    break
            if sil and cell in sil:
                g = sil[cell][5].strip().lower()
                gn = re.sub('\\s+', ' ', g)
                if gn not in ('-', '', '_') and (not any((re.sub('\\s+', ' ', o.lower()) == gn for o in opts or []))):
                    tags.append(f'③選項：銀標準 relation「{g}」不在選單')
        if step == '5' and sil and ('Q' in sil):
            g = re.sub('\\s+', ' ', sil['Q'][5].strip().lower())
            if g not in ('', '_') and (not any((re.sub('\\s+', ' ', o.lower()) == g for o in opts or []))):
                tags.append(f'③選項：銀標準所求「{g}」不在選單')
        for tg in tags or ['一致']:
            key = tg.split('：')[0] + '：' + tg.split('：')[1].split('（')[0].split('「')[0].split(' ')[0] if tg != '一致' else '一致'
            cls[key] += 1
            ex.setdefault(key, {'題': p.k, '步': step, '格': cell, '英文': tail[:400]})
        per.append({'題': p.k, '步': step, '格': cell, '類': tags or ['一致']})
    return ({'題數': len(QS), '提問數': len(items), '分類': dict(cls), '例': ex}, per)
out = {}
Q50 = {k: side['題'][k]['q'] for k in keys}
QRW = {k: v['q'] for k, v in R.改寫考卷().items()}
BAD1 = {}
for name, QS, SILV in (('50題', Q50, SIL), ('66改寫', QRW, {})):
    for v3 in (False, True):
        s, per = audit(v3, QS, SILV)
        tag = name + ('新版V3' if v3 else '舊版v2')
        out[tag] = s
        if v3:
            BAD1[name] = sorted({f"{x['題']} {x['格']}" for x in per if any((t.startswith('①') for t in x['類']))})
            print('V3③', name, json.dumps([x for x in per if any((t.startswith('③') for t in x['類']))], ensure_ascii=False))
        print('=====', tag, '題', s['題數'], '提問', s['提問數'])
        for k, n in sorted(s['分類'].items(), key=lambda x: -x[1]):
            print(f'  {k}: {n}')
print('V3 ①意圖不符格', json.dumps(BAD1, ensure_ascii=False))
json.dump(out, open(str(T.OUTD / '稽核_引導閱讀_意圖vs說出口.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for tag in ('50題舊版v2',):
    for k, e in out[tag]['例'].items():
        if k == '一致':
            continue
        print('---', tag, k, e['題'], e['格'])
        print(e['英文'].replace('\n', ' ⏎ ')[:350])
