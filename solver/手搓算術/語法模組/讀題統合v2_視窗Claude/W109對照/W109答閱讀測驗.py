# -*- coding: utf-8 -*-
import sys, os, re, json, pickle, collections
這 = os.path.dirname(os.path.abspath(__file__))
庫 = os.path.join(這, '..', '閱讀測驗題庫', '題庫.jsonl')
hit = pickle.load(open(sys.argv[1], 'rb'))
數字詞 = {w: str(i) for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
數字詞.update({'thirty': '30', 'forty': '40', 'fifty': '50', 'sixty': '60', 'a': '1', 'an': '1', 'half': '1/2', 'twice': '2', 'dozen': '12'})

def 數形(v):
    v = v.strip().lower().lstrip('$').rstrip('%.').replace(',', '')
    v = 數字詞.get(v, v)
    return v.rstrip('0').rstrip('.') if re.fullmatch('\\d+\\.\\d+', v) else v

def 字(s):
    return {re.sub('(ies|es|s)$', '', w) for w in re.findall('[a-z0-9]+', re.sub("'s\\b", '', str(s).lower()))} - {'of', 'the', 'a', 'an', ''}
代 = {'he', 'she', 'they', 'it', 'we', 'i', 'you', 'his', 'her', 'their', 'him', 'them'}
格 = {'主人': ['who', 'owner', 'actor', 'person', 'buyer', 'seller', 'name', 'subject', 'giver', 'worker', 'holder', 'agent'], '東西': ['item', 'unit', 'u', 'goods', 'product', 'kind', 'object', 'items', 'noun', 'thing', 'material'], '給誰': ['recipient', 'target', 'other', 'receiver', 'to', 'b'], '每什麼': ['per', 'period', 'basis', 'each', 'time', 'duration', 'unit']}
統 = collections.defaultdict(collections.Counter)
例 = collections.defaultdict(list)
模組 = collections.defaultdict(collections.Counter)
for l in open(庫, encoding='utf-8'):
    o = json.loads(l)
    型 = o['型']
    if 型 not in 格:
        continue
    統[型]['題數'] += 1
    n = 數形(o['數'])
    答 = collections.Counter()
    有數 = False
    源 = {}
    for mod, g in hit.get(o['句'], []):
        if not any((數形(v) == n for v in g.values())):
            continue
        有數 = True
        for k in 格[型]:
            if k in g and 數形(g[k]) != n and (len(g[k].split()) <= 5):
                答[g[k].strip().lower()] += 1
                源.setdefault(g[k].strip().lower(), mod)
                break
    if not 有數:
        continue
    統[型]['有句型讀到這個數'] += 1
    if not 答:
        continue
    統[型]['句型有這一格'] += 1
    猜 = 答.most_common(1)[0][0]
    if 型 == '主人' and 字(猜) <= 代 | {'hi'}:
        統[型]['這一格是代名詞（單句接不回人名）'] += 1
        continue
    對 = bool(字(猜) & 字(o['答']))
    統[型]['格子填的是名字'] += 1
    統[型]['其中掛對'] += 對
    模組[型][re.sub('^wave\\d+_', '', 源[猜])] += 1
    if not 對 and len(例[型]) < 25:
        例[型].append({'句': o['句'][:130], '數': o['數'], '卡上': o['答'], 'W109 格子': 猜, '模組': 源[猜]})
出 = {}
for 型, c in 統.items():
    出[型] = dict(c)
    a, b = (c['其中掛對'], c['格子填的是名字'])
    print(f"{型}：{c['題數']} 題｜有句型讀到這個數 {c['有句型讀到這個數']}（{c['有句型讀到這個數'] / c['題數']:.0%}）｜句型有這一格 {c['句型有這一格']}｜代名詞 {c['這一格是代名詞（單句接不回人名）']}｜填名字 {b}，掛對 {a}＝{a / max(b, 1):.0%}")
    print('   出力最多的模組：', 模組[型].most_common(8))
for 型 in ('主人', '給誰'):
    for e in 例[型][:6]:
        print('  錯例', 型, '｜', e['句'][:90], '｜卡', e['卡上'], '｜W109', e['W109 格子'], f"[{e['模組']}]")
json.dump({'成績': 出, '錯例': 例, '出力模組': {k: v.most_common(30) for k, v in 模組.items()}}, open(os.path.join(這, 'result_W109答閱讀測驗.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
