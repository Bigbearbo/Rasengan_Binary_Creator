# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
from 分層 import 概念庫 as 庫
from 分層.詞形 import 詞組單數
類表 = {}
for c, r in 庫.庫.items():
    for w in r['說法'].get('en', []):
        類表.setdefault(w.lower(), r['上位'])
錢 = {'dollar', 'dollars', 'usd', 'cent', 'cents', 'money', '$'}
未 = ('?', '？')

def 字(s):
    return frozenset((詞組單數(w) for w in re.sub('[^a-z0-9 ]', ' ', str(s).lower()).split())) - {'of', 'the', 'a', 'an'}

def 像(a, b):
    a, b = (字(a), 字(b))
    return bool(a) and bool(b) and (a <= b or b <= a)

def 讀(body):
    try:
        s, rest = J._expr(J._en_to_zh_punct(body.strip().rstrip('.')), True)
    except Exception:
        return None
    if not isinstance(s, dict):
        return None
    q = s['參數']
    名 = [y for y in q if isinstance(y, str) and (not re.fullmatch('\\$?-?[\\d.,/%]+', y.strip())) and (y not in 未) and (y.strip() not in ('-', '—', ''))]
    謂 = J.EN.get(s['概念'], s['概念']).lower()
    d = {'謂': 謂, '概': s['概念'], '名': 名, '主': 名[0] if 名 else '', '物': 名[1] if len(名) > 1 else '', '每': None, '類': 類表.get(謂)}
    if s['概念'] == '速率':
        d['每'] = 名[2] if len(名) > 2 else None
    if s['概念'] == '單價':
        d['主'], d['物'], d['每'] = ('', 'dollar', 名[0] if 名 else None)
    if 謂 in ('give', 'transfer') and len(名) >= 3:
        d['物'] = 名[2]
        d['類'] = '流出'
    if s['概念'] == '變化':
        數 = [y for y in q if isinstance(y, str) and re.fullmatch('-?[\\d.,/%]+', y.strip())]
        d['類'] = '流出' if 數 and 數[0].strip().startswith('-') else '流入'
    return d
問卡 = {}
for f in glob.glob(G + '/正版卡/批次*_寫手A.jsonl'):
    for l in open(f, encoding='utf-8'):
        if l.strip():
            x = json.loads(l)
            for 行 in x['卡']:
                if str(行).lstrip().startswith('ask('):
                    m = re.match('\\s*ask\\(\\s*(\\w+)\\((.*)\\)\\s*\\)', str(行).split(' "')[0].strip().rstrip('.'))
                    if m and '(' not in m.group(2):
                        問卡[x['題號']] = [t.strip() for t in m.group(2).split(',') if t.strip() not in ('?', '-')]

def 答(a, b, 問句, 問名):
    問 = (問句 or '').lower()
    問物 = 問名[1] if len(問名) > 1 else ''
    減詞 = '\\b(left|remain|remaining|more|fewer|less|difference|change|still|short|need|profit|save[sd]?|older|younger|taller|rest|other|last|not)\\b'
    for x, y in ((a, b), (b, a)):
        if x['謂'] == 'have' and [n.lower() for n in x['名'][:2]] == ['whole', 'part']:
            return ('減', '整體是 1：1 − 其中一部分')
        if x['謂'] == 'have' and x['名'] and (x['名'][0].lower() in ('percent', 'percentage')) and (len(x['名']) > 1) and (x['名'][1].lower() in ('whole', 'percent', 'hundred')):
            return ('除', '百分比：÷ 100')
    if a['概'] == '單價' and b['概'] == '單價' and (not (len(a['名']) > 1 and len(b['名']) > 1 and (a['名'][0] == b['名'][0]))):
        return ('減' if re.search(減詞, 問) else '加', '兩個價錢（都是錢）：加起來或比差')
    if a['謂'] == b['謂'] and len(a['名']) == len(b['名']) >= 2 and (sum((1 for m, n in zip(a['名'], b['名']) if m.lower() != n.lower())) == 1) and (not a['每']) and (not b['每']):
        return ('減' if re.search(減詞, 問) else '加', '同一家（同一個謂詞、只差一格名字）：加起來或比差')
    for x, y in ((a, b), (b, a)):
        if x['每'] and (像(y['物'], x['每']) or 像(y['主'], x['每'])) and (not y['每']):
            return ('乘', '率（或單價）× 對得上「每什麼」的量')
        if x['每'] and (not y['每']) and 像(y['物'], x['物']) and (x['概'] == '單價' or 像(問物, x['每']) or re.search('how (many|long)\\b', 問)):
            return ('除', '同一種東西的量 ÷ 率＝要幾個「每什麼」')
    if a['每'] and b['每']:
        if 像(a['物'], b['每']) or 像(b['物'], a['每']):
            return ('乘', '兩個率接起來（甲的東西＝乙的每什麼）')
        if 像(a['物'], b['物']):
            return ('減' if re.search('\\b(more|fewer|less|faster|slower|difference|profit|save)\\b', 問) else '加', '兩個率、同一種東西：合起來或比差')
        return ('乘', '兩個率（預設）')
    for x, y in ((a, b), (b, a)):
        if x['主'] and 像(x['主'], y['物']) and (not 像(x['物'], y['物'])):
            return ('乘', '裝在裡面：每個 X 有幾個 Y × X 有幾個')
    同物 = 像(a['物'], b['物'])
    同主 = a['主'] and a['主'].lower() == b['主'].lower()
    if 同物:
        類 = {a['類'], b['類']}
        if 同主 and ('流出' in 類 or '用掉' in 類) and (a['概'] == '擁有' or b['概'] == '擁有'):
            return ('減', '同一本帳：有的 − 流出的')
        if 同主 and '流入' in 類 and (a['概'] == '擁有' or b['概'] == '擁有'):
            return ('加', '同一本帳：有的 ＋ 流入的')
        if re.search('\\b(left|remain|remaining|more|fewer|less|difference|change|still|short|need|profit|save[sd]?|older|younger|taller)\\b', 問):
            return ('減', '同一種東西＋問句問剩下／差多少')
        return ('加', '同一種東西：加起來')
    if 字(a['物']) & 錢 and 字(b['物']) & 錢:
        return ('減' if re.search('\\b(left|change|profit|more|save|remain|difference|short|need)\\b', 問) else '加', '都是錢')
    return ('乘', '不同種的東西（預設乘）')
題 = [json.loads(l) for l in open(os.path.join(這, '題庫_關係.jsonl'), encoding='utf-8') if l.strip()]
題 = [o for o in 題 if o['型'] == '兩數的關係']
總 = collections.Counter()
分答 = collections.defaultdict(collections.Counter)
規 = collections.defaultdict(collections.Counter)
混 = collections.Counter()
逐 = []
for o in 題:
    x, y = o['卡行'].split(' ｜ ')
    a, b = (讀(x), 讀(y))
    if a is None or b is None:
        總['讀不進卡行'] += 1
        continue
    猜, 用 = 答(a, b, o.get('題問'), 問卡.get(o['題號'], []))
    對 = 猜 == o['答']
    總['題'] += 1
    總['對'] += 對
    分答[o['答']]['題'] += 1
    分答[o['答']]['對'] += 對
    規[用]['用'] += 1
    規[用]['對'] += 對
    混[o['答'], 猜] += 1
    逐.append({'題號': o['題號'], '卡行': o['卡行'], '題問': o.get('題問'), '答': o['答'], '猜': 猜, '規則': 用})
半 = collections.defaultdict(collections.Counter)
for o in 逐:
    k = '題號單數（看過錯例調的）' if int(o['題號'].split('-')[1]) % 2 else '題號雙數（同上）'
    半[k]['題'] += 1
    半[k]['對'] += o['猜'] == o['答']
print(f"兩數的關係 {總['題']} 題｜概念層答對 {總['對']}＝{總['對'] / 總['題']:.0%}（笨底線：看單位 62%、全猜乘 51%）｜讀不進卡行 {總['讀不進卡行']}")
for k in ('乘', '加', '減', '除'):
    print(f"  答案是{k}：{分答[k]['對']}／{分答[k]['題']}＝{分答[k]['對'] / max(分答[k]['題'], 1):.0%}")
print('每條規則：')
for k, v in sorted(規.items(), key=lambda t: -t[1]['用']):
    print(f"  {v['用']:>5} 次、對 {v['對'] / v['用']:.0%}｜{k}")
print('答錯最多的（正確→猜成）：', [(f'{a}→{b}', n) for (a, b), n in 混.most_common() if a != b][:6])
json.dump({'總': dict(總), '各答案': {k: dict(v) for k, v in 分答.items()}, '各規則': {k: dict(v) for k, v in 規.items()}, '逐題': 逐}, open(os.path.join(這, 'result_程式腦_兩數的關係.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
