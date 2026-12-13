# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
from 分層 import 圈
from 分層.詞形 import 詞組單數 as 單
未 = ('?', '？')

def 讀(行):
    m = re.search('"(.+)"\\s*#\\d+\\s*$', str(行))
    句 = m.group(1) if m else ''
    body = re.sub('\\s*"(.+)"\\s*#\\d+\\s*$', '', str(行)).split(' "')[0].strip()
    body = re.sub('\\s*#\\s*\\S+\\s*$', '', body).strip().rstrip('.').strip()
    try:
        s, rest = J._expr(J._en_to_zh_punct(body), True)
        return (s if isinstance(s, dict) and (not rest.strip()) else None, 句)
    except Exception:
        return (None, 句)

def 是數(y):
    return isinstance(y, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', y.strip()) is not None

def 名(q):
    return [y.strip().lower() for y in q if isinstance(y, str) and (not 是數(y)) and (y not in 未) and (y.strip() not in ('-', '—', ''))]

def 是葉(z):
    return isinstance(z, dict) and any((y in 未 for y in z.get('參數', []) if isinstance(y, str))) and (not any((isinstance(y, (dict, list)) for y in z.get('參數', []))))
虛 = set('many much more total all the a an of in on at to do does did is are was were will would have has had there altogether'.split())

def 問名(句):
    m = re.search('how (?:many|much) (?:more |total |different |of the |of )?([a-z][a-z\\- ]*?) (?:does|do|did|is|are|was|were|will|would|can|could|has|have|had|should|must|in|on|at|altogether|total|combined)\\b', 句.lower())
    if not m:
        return None
    ws = [w for w in m.group(1).split() if w not in 虛]
    return 單(ws[-1]) if ws else None
題文 = {}
for f in glob.glob(G + '/正版卡/批次*_題目.jsonl'):
    for l in open(f, encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            題文[d['題號']] = d.get('題目') or d.get('question') or ''
對 = collections.defaultdict(lambda: {'次': 0, '線索': collections.Counter(), '例': []})
同輩 = collections.Counter()
計 = collections.Counter()

def 記(小, 大, 線索, k):
    小, 大 = (單(小.strip().lower()), 單(大.strip().lower()))
    if not 小 or not 大 or 小 == 大 or (len(小) < 2) or (len(大) < 3) or re.search('\\d', 小 + 大):
        return
    e = 對[小, 大]
    e['次'] += 1
    e['線索'][線索] += 1
    if k not in e['例'] and len(e['例']) < 4:
        e['例'].append(k)
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    b = int(re.search('批次(\\d+)', f).group(1))
    if b > 24:
        continue
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        計['卡'] += 1
        行 = [(str(y), *讀(y)) for y in x['卡']]
        參 = next((s for raw, s, _ in 行 if s and raw.lstrip().startswith('參考算法')), None)
        問 = next(((s, 句) for raw, s, 句 in 行 if s and s['概念'] == '問題'), None)
        事 = [s for raw, s, _ in 行 if s and s['概念'] != '問題' and (not raw.lstrip().startswith('參考算法'))]
        if not 問 or not isinstance(問[0]['參數'][0], dict):
            continue
        z = 問[0]['參數'][0]
        Z = 問名(問[1])
        式 = 參['參數'][0] if 參 else z
        while isinstance(式, dict) and 式['概念'] not in J.NARY and (not 是葉(式)) and (len([y for y in 式.get('參數', []) if isinstance(y, dict)]) == 1):
            式 = [y for y in 式['參數'] if isinstance(y, dict)][0]
        物們 = [n[1] for n in (名(s['參數']) for s in 事) if len(n) >= 2]
        if Z:
            計['問句抓得到中心詞'] += 1
            if isinstance(式, dict) and 式['概念'] == '加' and all((是葉(y) for y in 式['參數'])):
                物位 = lambda y: 2 if J.EN.get(y['概念'], y['概念']).lower() in ('give', 'gave', 'send', 'transfer') and len(名(y['參數'])) >= 3 else 1
                項物 = [名(y['參數'])[物位(y)] for y in 式['參數'] if len(名(y['參數'])) >= 2]
                if len(項物) == len(式['參數']) and len(set(項物)) >= 2:
                    計['甲：問句＋加總的卡'] += 1
                    for i in set(項物):
                        記(i, Z, '甲', k)
            for i in set(物們):
                ws = [單(w) for w in i.split()]
                if len(ws) >= 2 and ws[-1] == Z:
                    記(i, Z, '乙', k)
        t = 題文.get(k, '').lower()
        for m in re.finditer('([a-z]+)(?:, ([a-z]+))?,? and other ([a-z]+)', t):
            for g in (m.group(1), m.group(2)):
                if g:
                    記(g, m.group(3), '丙', k)
        for m in re.finditer('([a-z]+) (?:such as|including|like) ([a-z]+)(?:, ([a-z]+))?(?:,? (?:and|or) ([a-z]+))?', t):
            for g in m.groups()[1:]:
                if g and g not in 虛:
                    記(g, m.group(1), '丙', k)
        組 = collections.defaultdict(set)
        for s in 事:
            n = 名(s['參數'])
            if len(n) >= 2 and any((是數(y) for y in s['參數'] if isinstance(y, str))):
                組[s['概念'], n[0], tuple(n[2:])].add(單(n[1]))
        for g in 組.values():
            if 2 <= len(g) <= 6:
                for a in g:
                    for c in g:
                        if a < c:
                            同輩[a, c] += 1

def wn對(小, 大):
    上 = 圈._上位(小)
    if 上 is None:
        return None
    if not 上 and (not 圈._上位(小.split()[-1])):
        return 'WordNet 沒有這個詞'
    return '一致' if 大 in 上 or {'people': 'person'}.get(大, 大) in 上 or 小.split()[-1] == 大 else '不一致'
評 = collections.defaultdict(collections.Counter)
列 = []
for (小, 大), e in 對.items():
    主線 = e['線索'].most_common(1)[0][0]
    r = wn對(小, 大)
    評[主線][r] += 1
    評['全部'][r] += 1
    列.append({'小': 小, '大': 大, '次': e['次'], '線索': dict(e['線索']), '例': e['例'], 'WordNet': r})
列.sort(key=lambda d: -d['次'])
print(dict(計))
print('挖到的（小, 大）配對：', len(列), '｜同輩配對：', len(同輩))
for 線, c in 評.items():
    print(f"  線索 {線}：{sum(c.values())} 對｜WordNet 一致 {c['一致']}、不一致 {c['不一致']}、WordNet 沒有這個詞 {c['WordNet 沒有這個詞']}")
大計 = collections.Counter()
for d in 列:
    大計[d['大']] += 1
print('最常被當成大類的字：', 大計.most_common(30))
print('WordNet 不一致的前 40：', [(d['小'], d['大'], d['次'], ''.join(d['線索'])) for d in 列 if d['WordNet'] == '不一致'][:40])
自 = [{'小': d['小'], '大': d['大'], '次': d['次'], '例': d['例'], 'WordNet': d['WordNet']} for d in 列 if '甲' in d['線索'] and d['大'] not in ('total', 'altogether', 'together', 'one', 'thing', 'number', 'amount')]
json.dump({'_meta': {'說明': '自己學的類別關係：從正版卡批次 1～24 挖的（問句問 how many Z、算式是幾種東西相加 → 每種東西是 Z 的一種）。分層\\圈.py 最先查這裡，再查 類別概念.json，都沒有才現查 WordNet。重建：讀題統合v2_視窗Claude\\自學類別\\挖.py', '': '11-30 04:07「那我們應該建立自己的版本，沒有才查wordnet，正卡上有很多資訊，加上題目，很適合拿來研究和給程式找規律」', '建的人': '視窗Claude', '日期': '2026-11-30', '注意': 'WordNet 欄只是對照：不一致的不一定錯（trombone → person 是題目的用法）。每筆只出現一兩次，還沒人工看過。'}, '關係': 自}, open(os.path.join(G, '知識庫', '類別概念_自學.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('存進 知識庫\\類別概念_自學.json：', len(自), '筆')
json.dump({'統計': dict(計), '評分': {k: dict(v) for k, v in 評.items()}, '配對': 列, '同輩': [[a, c, n] for (a, c), n in 同輩.most_common()]}, open(os.path.join(這, 'result_自學類別.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
