# -*- coding: utf-8 -*-
import collections, json, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 逐句量尺 as Q
_縮句檔 = MOD / '讀題統合v2_視窗Claude' / 'W109對照' / '縮句.py'
_src = _縮句檔.read_text(encoding='utf-8')
_src = _src[:_src.index('句們 = []')]
_src = re.sub('^G = .*$', 'G = ' + repr(str(MOD)), _src, flags=re.M)
_縮 = {}
exec(compile(_src, str(_縮句檔), 'exec'), _縮)
分句 = _縮['分句']
import spacy
nlp = spacy.load('en_core_web_sm', disable=['ner'])
概說 = json.load(open(MOD / '知識庫' / '概念說法.json', encoding='utf-8'))
詞到概 = collections.defaultdict(list)
for r in 概說['概念']:
    for w in r['說法'].get('en', []):
        w = w.lower().replace('_', ' ')
        if r['概念'] not in 詞到概[w]:
            詞到概[w].append(r['概念'])
W109 = json.load(open(MOD / '讀題統合v2_視窗Claude' / 'W109對照' / '同義詞候選_從W109.json', encoding='utf-8'))['候選']
W109詞 = collections.defaultdict(set)
for 概, 詞們 in W109.items():
    for w, _n in 詞們:
        W109詞[w.lower()].add(概)
_詞形快 = {}

def 原形(w):
    w = w.lower()
    if w not in _詞形快:
        d = nlp(w)
        _詞形快[w] = d[0].lemma_.lower() if len(d) else w
    return _詞形快[w]

def 主動詞(doc):
    root = [t for t in doc if t.dep_ == 'ROOT']
    if root and root[0].pos_ in ('VERB', 'AUX'):
        return root[0]
    for t in doc:
        if t.pos_ == 'VERB':
            return t
    for t in doc:
        if t.pos_ == 'AUX':
            return t
    return None
from . import 詞表 as _W
錢詞 = _W.錢詞_動詞收表
時詞 = {'hour', 'minute', 'day', 'week', 'month', 'year', 'second', 'night', 'morning', 'afternoon', 'evening', 'weekend'}
容器詞 = {'pack', 'box', 'bag', 'bottle', 'jar', 'can', 'carton', 'basket', 'bunch', 'dozen', 'pair', 'set', 'piece', 'cup', 'slice', 'crate', 'case', 'bundle', 'roll', 'sheet', 'plate', 'bowl', 'tray', 'packet', 'container', 'load', 'batch', 'pile', 'half', 'third', 'quarter', 'fourth', 'fifth', 'percent', '%', 'part', 'portion', 'fraction', 'lot', 'number', 'amount', 'group', 'row', 'stack'}
人代 = {'he', 'she', 'they', 'him', 'her', 'them', 'i', 'you', 'we', 'me', 'us'}

def 黏of(t):
    if t is None:
        return None
    if t.lemma_.lower() in 容器詞 or t.like_num or re.fullmatch('\\d+/\\d+', t.text):
        for c in t.children:
            if c.dep_ == 'prep' and c.lower_ == 'of':
                for g in c.children:
                    if g.dep_ == 'pobj':
                        return g
    return t

def 物型(t):
    if t is None:
        return '－'
    t = 黏of(t)
    l = t.lemma_.lower()
    if l in 錢詞 or t.text == '$' or (t.i > 0 and t.doc[t.i - 1].text == '$') or any((c.text == '$' for c in t.children)):
        return '錢'
    if l in 時詞:
        return '時間'
    if t.pos_ == 'PROPN' or l in 人代 or t.ent_type_ == 'PERSON':
        return '人'
    if t.like_num:
        return '數'
    return '物'

def 動詞鍵(v):
    preps = [c for c in v.children if c.dep_ in ('prep', 'dative', 'prt') and c.lower_ not in ('of',)]
    p = preps[0] if preps else None
    受 = [c for c in v.children if c.dep_ in ('dobj', 'attr', 'oprd', 'acomp')]
    if p is not None and p.dep_ == 'dative' and (p.pos_ != 'ADP'):
        介, 介後 = ('（間接受詞）', p)
    else:
        介 = p.lower_ if p is not None else None
        介後 = next((g for g in p.children if g.dep_ == 'pobj'), None) if p is not None else None
    o = 物型(受[0]) if 受 else 物型(介後) if 介後 is not None and 介 != '（間接受詞）' else '－'
    主 = next((c for c in v.children if c.dep_ in ('nsubj', 'nsubjpass', 'expl')), None)
    return (f"{v.lemma_.lower()}|{介 or ''}＋{o}", 黏of(主).lemma_.lower() if 主 is not None else None, 黏of(介後).lemma_.lower() if 介後 is not None else None, 介)

def 拆分句(句):
    cs = 分句(句) or [句]
    out = []
    for c in cs:
        doc = nlp(c)
        v = 主動詞(doc)
        鍵, 主, 介後, 介 = 動詞鍵(v) if v else (None, None, None, None)
        out.append({'文': c, 'doc': doc, '動': 鍵, '原形': v.lemma_.lower() if v else None, '主': 主, '介後': 介後, '介': 介, '數': Q._句數(c)})
    return out

def 參數們(line):
    m = re.match('\\s*[^()]*\\((.*)\\)', line.split('. "')[0])
    if not m:
        return []
    s, d, cur, out = (m.group(1), 0, '', [])
    for ch in s:
        if ch == ',' and d == 0:
            out.append(cur.strip().lower())
            cur = ''
            continue
        d += ch == '('
        d -= ch == ')'
        cur += ch
    out.append(cur.strip().lower())
    return out

def 角色(c, line):
    a = 參數們(line)

    def 找(w):
        if not w:
            return None
        for i, x in enumerate(a):
            if re.search('\\b' + re.escape(w) + 's?\\b', x):
                return i
        return None
    return (找(c['主']), 找(c['介後']) if c['介'] else None, c['介'])

def 謂詞(line):
    m = re.match('\\s*([A-Za-z_][\\w\\- ]*?)\\(', line)
    return m.group(1).strip().lower() if m else None

def 卡概念(line):
    objs = Q._物([line])
    return objs[0].get('概念') if objs else None

def 行概念(line):
    p = 謂詞(line)
    if p and p in 詞到概:
        return (詞到概[p][0], p)
    k = 卡概念(line)
    if not k:
        return (None, p)
    return ('持有' if k == '擁有' else '卡:' + k, p)

def 配對(pair, 分):
    out = []
    for line in pair['卡行']:
        nums = [n for n in Q._行字面數(line)]
        c = None
        if nums:
            hit = [x for x in 分 if x['動'] and all((n in x['數'] for n in nums))]
            if len(hit) == 1:
                c = hit[0]
        if c is None:
            p = 謂詞(line)
            pv = 原形(p) if p else None
            cs = [x for x in 分 if x['動']]
            m = [x for x in cs if x['原形'] == pv]
            if pv and len(m) == 1:
                c = m[0]
            elif len(cs) == 1 and (not nums or len(分) == 1):
                c = cs[0]
        if c is None:
            continue
        概, p = 行概念(line)
        if not 概:
            continue
        out.append((c, 概, 卡概念(line), p, line))
    return out

def 收表(rows):
    by = collections.defaultdict(list)
    for r in rows:
        by[r['動']].append(r)
    表, 歧 = ({}, {})
    for v, rs in by.items():
        c = collections.Counter((r['概'] for r in rs))
        top, n = c.most_common(1)[0]
        題數 = len({r['題'] for r in rs if r['概'] == top})
        卡數 = sum((1 for r in rs if r['概'] == top))
        比 = n / len(rs)
        例 = [r for r in rs if r['概'] == top][:2]
        卡概 = collections.Counter((r['卡概'] for r in rs if r['概'] == top)).most_common(1)[0][0]
        謂 = collections.Counter((r['謂'] for r in rs if r['概'] == top)).most_common(1)[0][0]
        角 = collections.Counter((r['角'] for r in rs if r['概'] == top and r['謂'] == 謂)).most_common(1)[0][0]
        if 卡數 >= 3 and 題數 >= 2 and (比 >= 0.8):
            表[v] = {'概念': top, '卡概念': 卡概, '常見謂詞': 謂, '次數': 卡數, '題數': 題數, '佔比': round(比, 3), '角色': {'主詞→卡參數': 角[0], (角[2] or '介系詞') + '後→卡參數': 角[1]}, '例': [{'題': r['題'], '句': r['句'], '卡': r['卡']} for r in 例]}
        elif len(rs) >= 3:
            歧[v] = {'次數': len(rs), '分布': dict(c.most_common()), '例': [{'題': r['題'], '句': r['句'], '卡': r['卡'], '概念': r['概']} for 概, _ in c.most_common(2) for r in [x for x in rs if x['概'] == 概][:1]]}
    return (表, 歧)

def 比現有(v, 概):
    v = v.split('|')[0]
    現 = set()
    for w in {v, v + 's', v + 'es', v + 'ed'}:
        現 |= set(詞到概.get(w, []))
    if not 現:
        現比 = '新增'
    elif 概 in 現:
        現比 = '相同'
    else:
        現比 = '衝突（現有：' + '、'.join(sorted(現)) + '）'
    w = set()
    for x in {v, v + 's', v + 'es', v + 'ed'}:
        w |= W109詞.get(x, set())
    return (現比, '兩邊都有' + ('、同概念' if 概 in w else '（W109：' + '、'.join(sorted(w)) + '）') if w else '')
_fn = {}
_常見FE = {'Money', 'Seller', 'Buyer', 'Recipient', 'Donor', 'Source', 'Goal', 'Rate', 'Unit', 'Time', 'Duration', 'Theme', 'Goods', 'Payer', 'Payee'}

def 框架(lemma):
    if not lemma:
        return []
    if lemma not in _fn:
        try:
            from nltk.corpus import framenet as fn
            lus = fn.lus('(?i)^' + re.escape(lemma) + '\\.v$')
        except Exception:
            lus = []
        out = []
        for lu in lus:
            f = lu.frame
            core = [n for n, fe in f.FE.items() if fe.coreType in ('Core', 'Core-Unexpressed')]
            other = [n for n, fe in f.FE.items() if fe.coreType not in ('Core', 'Core-Unexpressed') and n in _常見FE]
            out.append({'frame': f.name, '核心FE': core, '常見非核心FE': other})
        _fn[lemma] = out
    return _fn[lemma]
_詞數 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100, 'dozen': 12}

def _數(t):
    s = t.text.replace(',', '')
    try:
        float(s)
        return s
    except ValueError:
        pass
    return str(_詞數[t.lower_]) if t.lower_ in _詞數 else None

def _名詞(t):
    h = t.head
    if t.dep_ in ('nummod', 'quantmod') and h.pos_ in ('NOUN', 'PROPN'):
        return 黏of(h).lemma_.lower()
    for x in t.doc[t.i + 1:t.i + 4]:
        if x.pos_ in ('NOUN', 'PROPN'):
            return x.lemma_.lower()
    return None

def 補讀器(表):

    def 讀(句, 整題, 句號, 全句):
        base = Q.共用程式讀題(句, 整題, 句號, 全句)
        if base:
            return base
        out = []
        for c in 拆分句(句):
            e = 表.get(c['動']) if c['動'] else None
            if not e:
                continue
            doc = c['doc']
            subj = next((t.lemma_.lower() for t in doc if t.dep_ in ('nsubj', 'nsubjpass', 'expl')), '-')
            if subj in ('there',):
                subj = '-'
            per = None
            m = re.search('\\b(?:per|each|every|a|an)\\s+([a-z]+)\\b', c['文'].lower())
            if m:
                per = 原形(m.group(1))
            for t in doc:
                n = _數(t) if t.like_num or t.text.replace(',', '').replace('.', '').isdigit() else None
                if n is None:
                    continue
                money = t.i > 0 and doc[t.i - 1].text == '$'
                noun = 'dollar' if money else _名詞(t) or '-'
                k = e['卡概念']
                if k == '擁有':
                    out.append(f'have({subj}, {noun}, {n}, -)')
                elif k == '單價':
                    item = next((x.lemma_.lower() for x in doc if x.dep_ in ('nsubj', 'dobj', 'pobj') and x.pos_ == 'NOUN'), noun)
                    out.append(f'price({item}, {n})')
                elif k == '速率' and per:
                    out.append(f'rate({subj}, {noun}, {n}, {per})')
        return out
    return 讀

def main():
    前 = int(sys.argv[sys.argv.index('--前') + 1]) if '--前' in sys.argv else None
    t0 = time.time()
    pairs, b2, 常識, 問 = Q.對照(前)
    保留內 = [p for p in pairs if int(p['題'].split('-')[1]) in Q.保留]
    pairs = [p for p in pairs if int(p['題'].split('-')[1]) not in Q.保留]
    b2 = b2 + 保留內
    資料 = (pairs, [], 常識, 問)
    rows = []
    對不齊 = 0
    總行 = 0
    全動 = collections.Counter()
    for i, p in enumerate(pairs, 1):
        分 = 拆分句(p['原句'])
        for x in 分:
            if x['原形']:
                全動[x['原形']] += 1
        got = 配對(p, 分)
        總行 += len(p['卡行'])
        對不齊 += len(p['卡行']) - len(got)
        for c, 概, 卡概, 謂, line in got:
            rows.append({'題': p['題'], '句': p['原句'], '卡': line.split('. "')[0], '動': c['動'], '原形': c['原形'], '概': 概, '卡概': 卡概, '謂': 謂, '角': 角色(c, line), '驗收組': int(p['題'].split('-')[1]) % 10 <= 2})
        if i % 1000 == 0:
            print(f'  {i}/{len(pairs)} {time.time() - t0:.0f}s 配到 {len(rows)}', flush=True)
    表, 歧 = 收表(rows)
    for v, e in 表.items():
        e['跟現有表'], e['跟W109候選'] = 比現有(v, e['概念'])
    for v, e in 表.items():
        e['FrameNet 框架'] = 框架(v.split('|')[0])
    for v, e in 歧.items():
        e['FrameNet 框架'] = 框架(v.split('|')[0])
    收原形 = {k.split('|')[0] for k in 表}
    沒收 = {v: n for v, n in 全動.items() if v not in 收原形}
    有框 = {v: n for v, n in 沒收.items() if 框架(v)}
    配框 = [r for r in rows if 框架(r['原形']) and r['謂'] and 框架(原形(r['謂']))]
    同框 = [r for r in 配框 if {f['frame'] for f in 框架(r['原形'])} & {f['frame'] for f in 框架(原形(r['謂']))}]
    非同字 = [r for r in 配框 if 原形(r['謂']) != r['原形']]
    非同字同框 = [r for r in 非同字 if r in 同框]
    內容 = [r for r in 配框 if r['謂'] not in ('have', 'rate', 'price', 'ask', 'change', 'more', 'subset', 'rest', 'ratio', 'percent')]
    內容同框 = [r for r in 內容 if r in 同框]
    FN = {'主幹動詞原形（全部分句）': {'種類': len(全動), '次數': sum(全動.values())}, '收表已涵蓋': {'種類': len(收原形 & set(全動)), '次數': sum((n for v, n in 全動.items() if v in 收原形))}, '沒收進表、但 FrameNet 有動詞框架（能多覆蓋）': {'種類': len(有框), '次數': sum(有框.values()), '佔沒收進的次數%': round(100 * sum(有框.values()) / max(1, sum(沒收.values())), 1), '前10': sorted(有框.items(), key=lambda kv: -kv[1])[:10]}, '沒收進、FrameNet 也查不到': {'種類': len(沒收) - len(有框), '次數': sum(沒收.values()) - sum(有框.values()), '前10': sorted(((v, n) for v, n in 沒收.items() if v not in 有框), key=lambda kv: -kv[1])[:10]}, '框架和正版卡謂詞一致率': {'定義': '句子動詞的框架和卡上謂詞（當動詞查）的框架有交集；分母＝兩邊都查得到框架的配對', '配對數': len(配框), '一致': len(同框), '一致率%': round(100 * len(同框) / max(1, len(配框)), 1), '其中謂詞≠句子動詞（非照抄）': {'配對數': len(非同字), '一致': len(非同字同框), '一致率%': round(100 * len(非同字同框) / max(1, len(非同字)), 1)}, '其中卡用內容動詞（不算 have／rate／price 等結構謂詞）': {'配對數': len(內容), '一致': len(內容同框), '一致率%': round(100 * len(內容同框) / max(1, len(內容)), 1)}, '例_一致': [{'句': r['句'], '動': r['原形'], '卡': r['卡']} for r in 非同字同框[:2]], '例_不一致': [{'句': r['句'], '動': r['原形'], '卡': r['卡']} for r in 非同字 if r not in 同框][:2]}}
    統 = collections.Counter((e['跟現有表'].split('（')[0] for e in 表.values()))
    W重 = sum((1 for e in 表.values() if e['跟W109候選']))
    W同 = sum((1 for e in 表.values() if '同概念' in e['跟W109候選']))
    out = {'_meta': {'說明': '從正版卡自動收的「主幹動詞（原形）→ 概念」候選；只是候選，要人審過才併進 概念說法.json。', '依據': '視窗Claude 吸收方案_樹怎麼縮_20261130.md 第五節；終端機 Claude 11-30 主討論；', '產生': '分層\\動詞概念收表.py（Claude子代理-動詞概念收表 11-30）', '鍵': '動詞原形|介系詞＋受詞型（錢／時間／人／物／數／－）；「數詞／分數／容器＋of＋名詞」黏成一塊，受詞型看 of 後面的名詞（Codex 00:33、Gemini 00:34）', '角色': '主詞、介系詞後的名詞各對到卡上常見謂詞的第幾個參數（0 起算；None＝對不到）', '門檻': '同一鍵 ≥3 張卡、≥2 題配到同一概念，且佔該鍵 ≥80%', 'FrameNet 框架': 'nltk FrameNet 1.7 查動詞原形的 .v 詞彙單位：框架名、核心 FE（含 Core-Unexpressed）、常見非核心 FE；只查表，讀題器沒用它（）', '概念名': '概念說法.json 的概念名；卡上謂詞不在表裡時用解析概念（擁有→持有，其餘「卡:單價」「卡:速率」…）', '不含': '批次2（train-157～290 保留集）'}, '收表': dict(sorted(表.items(), key=lambda kv: -kv[1]['次數'])), '歧義': dict(sorted(歧.items(), key=lambda kv: -kv[1]['次數']))}
    json.dump(out, open(MOD / '知識庫' / '概念說法_候選_從正版卡.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    b2行 = sum((len(p['卡行']) for p in b2))
    R = {'句數': len(pairs), '卡行': 總行, '配到的對': len(rows), '對不齊的行': 對不齊, '鍵種類（動詞,介系詞＋受詞型）': len({r['動'] for r in rows}), '動詞原形種類': len({r['原形'] for r in rows}), '收進': len(表), '收進的動詞原形': len({k.split('|')[0] for k in 表}), '歧義': len(歧), '收表跟現有表': dict(統), '收表跟W109候選重疊': W重, '其中同概念': W同, '批次2（保留集，只報總數）': {'句數': len(b2), '卡行': b2行}, 'FrameNet': FN, '收表秒': round(time.time() - t0, 1)}
    print(json.dumps(R, ensure_ascii=False))
    if '--不量' not in sys.argv:
        組表, _ = 收表([r for r in rows if not r['驗收組']])
        驗 = [p for p in pairs if int(p['題'].split('-')[1]) % 10 <= 2]
        資驗 = (驗, [], 常識, 問)
        前_驗 = Q.量(Q.共用程式讀題, '共用程式讀題（驗收組）', 資料=資驗)
        後_驗 = Q.量(補讀器(組表), '＋候選表補讀（驗收組，表只用收表組收）', 資料=資驗)
        前_全 = Q.量(Q.共用程式讀題, '共用程式讀題（全量）', 資料=資料)
        後_全 = Q.量(補讀器(表), '＋候選表補讀（全量，表用全部收；有洩漏，只當上限）', 資料=資料)

        def 摘(r):
            return {'名稱': r['名稱'], '統計': r['統計'], '依標籤': {k: {x: v[x] for x in ('句數', '一致%', '部分%', '讀錯%', '沒讀%')} for k, v in r['依標籤'].items()}, '例': {k: v[:2] for k, v in r['例'].items()}}
        R['量效益'] = {'驗收組前': 摘(前_驗), '驗收組後': 摘(後_驗), '全量前': 摘(前_全), '全量後': 摘(後_全), '驗收組收表動詞數': len(組表)}
        for r in (前_驗, 後_驗, 前_全, 後_全):
            print(r['名稱'], r['統計'])
    R['例_收表'] = next(({'動詞': v, **e} for v, e in out['收表'].items() if e['跟現有表'] == '新增'), None)
    R['例_歧義'] = next(({'動詞': v, **e} for v, e in out['歧義'].items()), None)
    json.dump(R, open(HERE / 'result_動詞概念收表.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    main()
