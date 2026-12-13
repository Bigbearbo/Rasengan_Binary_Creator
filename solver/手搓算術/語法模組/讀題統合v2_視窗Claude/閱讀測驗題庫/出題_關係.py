# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections, itertools
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
起詞 = {'start', 'before', 'originally', 'initially', 'initial', 'at first', 'first', 'beginning', '起', 'at the start', 'original'}
末詞 = {'after', 'later', 'final', 'finally', 'end', 'at the end', 'in the end', 'remaining', 'left', 'now', '現在', 'today', 'afterwards'}
未 = ('?', '？')

def 讀(行):
    行 = str(行)
    m = re.search('"(.+)"\\s*#\\d+\\s*$', 行)
    句 = m.group(1) if m else None
    body = (行[:m.start()] if m else 行.split(' "')[0]).strip()
    body = re.sub('\\s*#\\s*\\S+\\s*$', '', body).strip().rstrip('.').strip()
    try:
        s, rest = J._expr(J._en_to_zh_punct(body), True)
        return (s if isinstance(s, dict) and (not rest.strip()) else None, 句, body)
    except Exception:
        return (None, 句, body)

def 是數(y):
    return isinstance(y, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', y.strip()) is not None

def 名(q):
    return tuple((y.strip().lower() for y in q if isinstance(y, str) and (not 是數(y)) and (y not in 未) and (y.strip() not in ('-', '—', ''))))

def 鍵(s):
    return (s['概念'], 名(s.get('參數', [])))

def 葉(x, 出):
    if isinstance(x, list):
        for y in x:
            葉(y, 出)
    elif isinstance(x, dict):
        q = x.get('參數', [])
        if any((y in 未 for y in q)) and (not any((isinstance(y, (dict, list)) for y in q))):
            出.append(鍵(x))
        else:
            葉(q, 出)

def 數葉(x, 出):
    if isinstance(x, list):
        for y in x:
            數葉(y, 出)
    elif isinstance(x, dict):
        數葉(x.get('參數', []), 出)
    elif 是數(x):
        出.add(x.strip().lstrip('$-').replace(',', ''))
算名 = {'加': '加', '減': '減', '乘': '乘', '除': '除'}

def 兄弟(x, 出):
    if isinstance(x, list):
        for y in x:
            兄弟(y, 出)
    elif isinstance(x, dict):
        q = x.get('參數', [])
        if x['概念'] in 算名:
            是葉 = lambda y: isinstance(y, dict) and any((z in 未 for z in y.get('參數', []))) and (not any((isinstance(z, (dict, list)) for z in y.get('參數', []))))
            直 = [(k2, 鍵(y)) for k2, y in enumerate(q) if 是葉(y)]
            for (i, a), (j, b) in itertools.combinations(直, 2):
                op = 算名[x['概念']]
                if op in ('減', '除') and i > 0 and (j > 0):
                    op = '加' if op == '減' else '乘'
                出.append((a, b, op))
        兄弟(q, 出)
出 = []
計 = collections.Counter()
答分 = collections.defaultdict(collections.Counter)

def 加題(d):
    出.append(d)
    計[d['型']] += 1
    答分[d['型']][d['答']] += 1
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        行們 = [讀(y) for y in x['卡']]
        原行 = [str(y) for y in x['卡']]
        事 = []
        算式 = None
        問 = None
        衍 = []
        for (s, 句, body), raw in zip(行們, 原行):
            if s is None:
                continue
            if raw.lstrip().startswith('參考算法') and s['參數']:
                算式 = s['參數'][0]
                continue
            if s['概念'] == '問題' and s['參數']:
                問 = (s['參數'][0], 句)
                if isinstance(s['參數'][0], dict) and (s['參數'][0]['概念'] in 算名 or any((isinstance(y, dict) for y in s['參數'][0].get('參數', [])))) and (算式 is None):
                    算式 = s['參數'][0]
                continue
            q = s['參數']
            if any((isinstance(y, (dict, list)) for y in q)):
                衍.append((鍵(s), q))
            數們 = [y for y in q if 是數(y)]
            if len(數們) == 1 and (not any((isinstance(y, (dict, list)) for y in q))):
                事.append((鍵(s), 數們[0], 句, body))
            if s['概念'] == '擁有' and len(q) >= 4 and 是數(q[2]) and isinstance(q[3], str) and 句:
                t = q[3].strip().lower()
                if t in 起詞 or t in 末詞:
                    加題({'題號': x['題號'], '句': 句, '型': '時點', '問': f'In this sentence, is {q[2]} the amount at the START (before the events) or at the END (after the events)?', '答': '起' if t in 起詞 else '末', '卡行': body})
            for k2, v in enumerate(q):
                if isinstance(v, dict) and v['概念'] in ('加', '減', '乘') and (len(v['參數']) == 2) and 句:
                    a, b = v['參數']
                    引 = [y for y in (a, b) if isinstance(y, dict) and any((z in 未 for z in y.get('參數', []))) and (not any((isinstance(z, dict) for z in y.get('參數', []))))]
                    數2 = [y for y in (a, b) if 是數(y)]
                    if len(引) == 1 and len(數2) == 1 and 名(引[0]['參數']):
                        n = 數2[0]
                        分數 = '/' in n or n.startswith('0.')
                        向 = {'加': '多', '減': '少' if 引[0] is a else '（數減別人）', '乘': '幾分之幾' if 分數 else '倍'}[v['概念']]
                        if 向 != '（數減別人）':
                            加題({'題號': x['題號'], '句': 句, '型': '比誰', '問': f'In this sentence, {n} describes a quantity compared to whose (or what) quantity?', '答': 名(引[0]['參數'])[0], '卡行': body})
                            加題({'題號': x['題號'], '句': 句, '型': '比的方向', '問': f'In this sentence, is the quantity {n} MORE than, {n} FEWER than, {n} TIMES, or the FRACTION {n} of the other quantity?', '答': 向, '卡行': body})
        if 問 and isinstance(問[0], dict) and 問[1] and (問[0]['概念'] not in 算名) and (not any((isinstance(y, (dict, list)) for y in 問[0].get('參數', [])))):
            n = 名(問[0]['參數'])
            if len(n) >= 2:
                加題({'題號': x['題號'], '句': 問[1], '型': '所求的主人', '問': 'Whose quantity (or the quantity of what) is this question asking for?', '答': n[0], '卡行': 'ask'})
                加題({'題號': x['題號'], '句': 問[1], '型': '所求的東西', '問': 'What kind of thing or unit is this question asking for?', '答': n[1], '卡行': 'ask'})
        if 算式 is not None and 事 and 問:
            用 = []
            葉(算式, 用)
            用 = set(用)
            對 = []
            兄弟(算式, 對)
            寫數 = set()
            數葉(算式, 寫數)
            for _ in range(8):
                頭們 = {(c, nn[:2]) for c, nn in 用}
                前 = (len(用), len(寫數))
                for k衍, q衍 in 衍:
                    if k衍 in 用 or (len(k衍[1]) >= 2 and (k衍[0], k衍[1][:2]) in 頭們):
                        新 = []
                        葉(q衍, 新)
                        用 |= set(新)
                        數葉([y for y in q衍 if isinstance(y, (dict, list))], 寫數)
                if (len(用), len(寫數)) == 前:
                    break
            用頭 = {(c, nn[:2]) for c, nn in 用}
            有用 = lambda k, n: k in 用 or (len(k[1]) >= 2 and (k[0], k[1][:2]) in 用頭) or n.strip().lstrip('$-').replace(',', '') in 寫數
            題文 = ' '.join(dict.fromkeys((s2 for _, _, s2, _ in 事 if s2))) + ' ' + (問[1] or '')
            for k, n, 句, body in 事:
                if 句:
                    加題({'題號': x['題號'], '句': 句, '題問': 問[1], '型': '用得到嗎', '問': f'To answer the question "{問[1]}", is the number {n} in this sentence needed?', '答': '用得到' if 有用(k, n) else '用不到', '卡行': body})
            事表 = {k: (n, 句, body) for k, n, 句, body in 事}
            已 = set()
            for a, b, op in 對:
                if a in 事表 and b in 事表 and (a != b) and ((a, b) not in 已):
                    已.add((a, b))
                    已.add((b, a))
                    加題({'題號': x['題號'], '句': 事表[a][1], '句2': 事表[b][1], '題問': 問[1], '型': '兩數的關係', '問': f'To answer "{問[1]}", how are {事表[a][0]} ("{事表[a][2]}") and {事表[b][0]} ("{事表[b][2]}") combined: ADDED, SUBTRACTED, MULTIPLIED or DIVIDED?', '答': op, '卡行': 事表[a][2] + ' ｜ ' + 事表[b][2]})
open(os.path.join(這, '題庫_關係.jsonl'), 'w', encoding='utf-8').write('\n'.join((json.dumps(o, ensure_ascii=False) for o in 出)) + '\n')
print('一共', len(出), '題，來自', len({o['題號'] for o in 出}), '道題目')
for 型, n in 計.most_common():
    最 = 答分[型].most_common(1)[0]
    種 = len(答分[型])
    print(f'  {型:<8}{n:>6} 題｜答案有 {種} 種｜全猜「{最[0]}」能對 {最[1] / n:.0%}' + (f'｜分布 {dict(答分[型].most_common(5))}' if 種 <= 6 else ''))
