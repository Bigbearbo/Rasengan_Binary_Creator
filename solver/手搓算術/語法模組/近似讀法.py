# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import difflib
import json
import os
import re
import sys
import tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
開關名 = '近似讀法'
槽位 = {'NUM', 'NOUN', 'PROPN', 'PRON'}
框架 = {'VERB', 'ADJ', 'ADV'}
方向 = {'ADP', 'CCONJ', 'SCONJ', 'PART', 'AUX'}
守詞 = {'twice', 'half', 'more', 'less', 'fewer', 'back', 'away', 'again', 'each', 'per', 'only', 'not', 'never', 'no', 'already', 'still', 'left', 'remaining', 'total', 'altogether', 'every', 'all', 'both', 'another', 'extra', 'other', 'first', 'last', 'next', 'before', 'after', 'then', 'also', 'times', 'double', 'triple'}
門檻 = {'詞網': 0.8, '向量': 0.5}

def 開():
    return os.environ.get(開關名, '通報') != '0'
_nlp = []

def nlp():
    if not _nlp:
        try:
            import spacy
            _nlp.append(spacy.load('en_core_web_md', disable=['ner']))
        except Exception:
            _nlp.append(None)
    return _nlp[0]

def 切句(q):
    return [s for s in re.split('(?<=[.!?])\\s+', q.strip()) if s.strip()]

def _列(doc):
    return [(t.text, t.whitespace_, t.lemma_.lower(), t.pos_, t.tag_, t.dep_) for t in doc]

def 骨(列):
    return tuple((f'{d}/{p}' for _, _, _, p, _, d in 列 if p != 'PUNCT'))

def 槽序(列):
    return tuple((p if p != 'PRON' else 'PRON' for _, _, _, p, _, _ in 列 if p in 槽位))
_wn = []

def _詞網():
    if not _wn:
        try:
            from nltk.corpus import wordnet as wn
            wn.synsets('give', pos='v')
            _wn.append(wn)
        except Exception:
            _wn.append(None)
    return _wn[0]
_同類 = []

def _詞網同類(a, b):
    if not _同類:
        try:
            sys.path.insert(0, str(HERE / '工具'))
            import 訂正吸收 as 訂
            _同類.append(訂.詞網同類)
        except Exception:
            _同類.append(None)
    f = _同類[0]
    return f(a, b)[0] == '同類' if f else False
_快 = {}

def 詞近(a, b, pos, 臂):
    if a == b:
        return 1.0
    k = (a, b, pos, 臂)
    if k in _快:
        return _快[k]
    v = 0.0
    if 臂 == '向量':
        n = nlp()
        va, vb = (n.vocab[a], n.vocab[b])
        if va.has_vector and vb.has_vector:
            v = float(va.similarity(vb))
    else:
        wn = _詞網()
        p = {'VERB': 'v', 'ADJ': 'a', 'ADV': 'r'}.get(pos)
        if wn and p:
            A, B = (wn.synsets(a, p)[:4], wn.synsets(b, p)[:4])
            if set(A) & set(B):
                v = 1.0
            elif p == 'v' and A and B and _詞網同類(a, b):
                v = 0.8
            elif p == 'a' and any((y in x.similar_tos() or x in y.similar_tos() for x in A for y in B)):
                v = 0.8
            elif A and B:
                v = max((x.wup_similarity(y) or 0 for x in A for y in B))
    _快[k] = v
    return v

def 句庫檔(題們):
    import hashlib
    h = hashlib.sha1(json.dumps([k for k, _ in 題們], ensure_ascii=False).encode()).hexdigest()[:12]
    return Path(tempfile.gettempdir()) / f'近似讀法_句庫_{h}.jsonl'

def 建句庫(題們):
    p = 句庫檔(題們)
    if p.exists():
        return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
    n = nlp()
    句們 = [(k, s) for k, q in 題們 for s in 切句(q)]
    out, 見 = ([], set())
    for (k, s), doc in zip(句們, n.pipe((s for _, s in 句們), batch_size=256)):
        列 = _列(doc)
        鍵 = (骨(列), tuple((x[2] for x in 列 if x[3] in 框架)))
        if 鍵 in 見:
            continue
        見.add(鍵)
        out.append({'號': k, '列': 列, '骨': list(骨(列)), '槽': list(槽序(列))})
    with open(p, 'w', encoding='utf-8') as f:
        for d in out:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    return out

class 庫:

    def __init__(self, 句們):
        self.桶 = collections.defaultdict(list)
        self.詞 = collections.Counter()
        for d in 句們:
            self.桶[tuple(d['槽'])].append(d)
            for x in d['列']:
                if x[3] in 框架:
                    self.詞[x[2]] += 1

def 套框(s列, k列, 臂):
    sp = [i for i, x in enumerate(s列) if x[3] != 'PUNCT']
    kp = [i for i, x in enumerate(k列) if x[3] != 'PUNCT']
    sm = difflib.SequenceMatcher(None, [f'{s列[i][5]}/{s列[i][3]}' for i in sp], [f'{k列[i][5]}/{k列[i][3]}' for i in kp], autojunk=False)
    骨分 = sm.ratio()
    if 骨分 < 0.6:
        return None
    對 = {}
    for a, b, n in sm.get_matching_blocks():
        for j in range(n):
            對[kp[b + j]] = sp[a + j]
    已對s = set(對.values())
    for i in sp:
        if i not in 已對s:
            t = s列[i]
            if t[3] in 槽位 or (t[3] in 框架 and t[2] in 守詞) or t[3] in ('VERB', 'ADJ') or (t[3] in 方向) or (t[2] in 守詞):
                return None
    out, 換們, 詞分 = ([], [], [])
    for i, t in enumerate(k列):
        if i in 對:
            s = s列[對[i]]
            if s[3] in 槽位 or s[3] == 'DET':
                out.append((s[0], t[1]))
            elif s[2] == t[2]:
                out.append((s[0], t[1]))
            elif s[3] in 方向 or s[2] in 守詞 or t[2] in 守詞:
                return None
            elif s[3] in 框架:
                if s[3] == 'VERB' and s[4] != t[4]:
                    return None
                v = 詞近(s[2], t[2], s[3], 臂)
                if v < 門檻[臂]:
                    return None
                詞分.append(v)
                換們.append(f'{s[0]}→{t[0]}（{臂} {v:.2f}）')
                out.append((t[0], t[1]))
            else:
                out.append((s[0], t[1]))
        elif t[3] == 'PUNCT':
            out.append((t[0], t[1]))
        elif t[3] in 槽位 or t[3] in 框架 or t[2] in 守詞:
            return None
        else:
            out.append((t[0], t[1]))
    if not 換們:
        return None
    文 = ''.join((a + b for a, b in out)).strip()
    if 文 and s列 and s列[0][0][:1].isupper():
        文 = 文[0].upper() + 文[1:]
    return (骨分 + sum(詞分) / len(詞分), 文, 換們)

def 近鄰(s, 句庫: 庫, 臂, 排除號=None, 上限=3):
    doc = nlp()(s)
    s列 = _列(doc)
    候 = []
    for d in 句庫.桶.get(tuple(槽序(s列)), ()):
        if 排除號 and d['號'] == 排除號:
            continue
        r = 套框(s列, d['列'], 臂)
        if r:
            候.append((r[0], r[1], r[2], d))
    候.sort(key=lambda x: -x[0])
    out, 見 = ([], set())
    for c in 候:
        if c[1] not in 見:
            見.add(c[1])
            out.append(c)
        if len(out) >= 上限:
            break
    return (out, s列)

def 讀(q, 解, 句庫: 庫, 臂, 排除號=None, 試次=6):
    句們 = 切句(q)
    排 = []
    for i, s in enumerate(句們):
        doc = nlp()(s)
        生 = sum((1 for t in doc if t.pos_ in 框架 and 句庫.詞[t.lemma_.lower()] < 2))
        排.append((-生, i))
    排.sort()
    次 = 0
    for _, i in 排:
        鄰, _ = 近鄰(句們[i], 句庫, 臂, 排除號)
        for 分, 文, 換, d in 鄰:
            if 次 >= 試次:
                return None
            次 += 1
            q2 = ' '.join(句們[:i] + [文] + 句們[i + 1:])
            try:
                r = 解(q2)
            except Exception:
                continue
            if r.get('欄') == '主' and r.get('答') is not None:
                return {'答': str(r['答']), '改寫題': q2, '句': 句們[i], '改寫句': 文, '近鄰': ''.join((a + b for a, b, *_ in d['列'])).strip(), '近鄰題': d['號'], '換': 換, '分': round(分, 3)}
    return None
_庫 = []

def 預設庫():
    if not _庫:
        try:
            import 引擎
            p = HERE / '分層' / '儀表_觸發_外池.jsonl'
            對 = {json.loads(l)['題號'] for l in p.read_text(encoding='utf-8').splitlines() if l.strip() and json.loads(l)['判'] == '對'}
            題 = [(k, q) for k, q, g, _ in 引擎.題集('外池') if k in 對]
            _庫.append(庫(建句庫(題)))
        except Exception:
            _庫.append(None)
    return _庫[0]

def 掛(q, r, 解, 臂='詞網'):
    if r.get('欄') != '拒' or not 開() or nlp() is None:
        return r
    try:
        庫0 = 預設庫()
        if 庫0 is None:
            return r
        c = 讀(q, 解, 庫0, 臂)
        if c:
            r = dict(r)
            r['近似讀法候選'] = c
            r['通報'] = list(r.get('通報') or []) + [f"【近似讀法候選】{c['答']}（{c['句'][:60]} ≈ 已會句「{c['近鄰'][:60]}」；{'、'.join(c['換'])}）"]
    except Exception:
        return r
    return r

def _取數(s):
    return sorted((round(float(x.replace(',', '')), 6) for x in re.findall('-?\\d+(?:,\\d{3})*(?:\\.\\d+)?', str(s))))

def _判(答, 標):
    if 答 is None:
        return '拒'
    if str(標) == '拒':
        return '錯'
    try:
        from fractions import Fraction
        return '對' if abs(float(Fraction(str(答))) - float(Fraction(str(標).replace(',', '').replace('$', '').strip()))) < 1e-06 else '錯'
    except Exception:
        return '對' if _取數(答) == _取數(標) else '錯'

def 量題():
    out = []
    for d in map(json.loads, (HERE / '分層' / 'GPT外部回歸_1208.jsonl').read_text(encoding='utf-8').splitlines()):
        out.append(('外部回歸', d['題號'], d['題目'], d['標答'], None))
    for l in (HERE / '分層' / 'GPT新題_1207.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            d = json.loads(l)
            out.append(('GPT開發', d['題號'], d['題目'], d['標答'], None))
    import 引擎
    外 = {k: (q, g) for k, q, g, _ in 引擎.題集('外池')}
    見 = set()
    for l in (HERE / '分層' / '邊界探測_結果.jsonl').read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        d = json.loads(l)
        if d['判'] != '讀不懂' or d['擾動'] in ('數字改大', '反例_計畫') or d['尺'] != '外池' or (d['題號'] not in 外):
            continue
        q, g = 外[d['題號']]
        if d['句'] not in q or str(d.get('原值')) != str(g).replace(',', ''):
            continue
        q2 = q.replace(d['句'], d['新句'], 1)
        if q2 in 見:
            continue
        見.add(q2)
        out.append(('換說法', f"{d['題號']}·{d['擾動']}", q2, g, d['題號']))
    return out

def 量(上限=None):
    import time
    sys.path.insert(0, str(HERE))
    os.chdir(HERE)
    os.environ.setdefault('引擎後備秒', '0')
    import 引擎
    t0 = time.time()
    庫0 = 預設庫()
    if 庫0 is None:
        sys.exit('句庫建不起來（先跑 規則儀表.py 跑 產生 儀表_觸發_外池.jsonl）')
    print(f'句庫 {sum((len(v) for v in 庫0.桶.values()))} 句（{time.time() - t0:.0f} 秒）', flush=True)
    題們 = 量題()
    if 上限:
        題們 = 題們[:上限]

    def 解(x):
        return 引擎.解(x)
    出 = HERE / '分層' / '儀表_近似讀法_量.jsonl'
    計 = collections.defaultdict(collections.Counter)
    with open(出, 'w', encoding='utf-8') as f:
        for n, (集, 號, q, g, 排) in enumerate(題們, 1):
            r = 引擎.解(q)
            主 = r.get('答') if r.get('欄') == '主' else None
            if 主 is not None:
                計[集]['主有答'] += 1
                continue
            計[集]['主拒'] += 1
            if str(g) == '拒':
                計[集]['標答拒'] += 1
            列 = {'集': 集, '題號': 號, '標': g, '題': q}
            for 臂 in ('詞網', '向量'):
                c = 讀(q, 解, 庫0, 臂, 排除號=排)
                判 = _判(c['答'] if c else None, g)
                計[集][f'{臂}{判}'] += 1
                列[臂] = dict(c or {}, 判=判)
            f.write(json.dumps(列, ensure_ascii=False, default=str) + '\n')
            if n % 25 == 0:
                print(f'  {n}/{len(題們)} {time.time() - t0:.0f} 秒', flush=True)
    print(f'\n| 集 | 主讀法拒 | (a)詞網 對 | (a)錯 | (a)沒找到 | (b)向量 對 | (b)錯 | (b)沒找到 |')
    print('|---|---|---|---|---|---|---|---|')
    合 = collections.Counter()
    for 集, c in 計.items():
        合.update(c)
        print(f"| {集} | {c['主拒']} | {c['詞網對']} | {c['詞網錯']} | {c['詞網拒']} | {c['向量對']} | {c['向量錯']} | {c['向量拒']} |")
    print(f"| 合計 | {合['主拒']} | {合['詞網對']} | {合['詞網錯']} | {合['詞網拒']} | {合['向量對']} | {合['向量錯']} | {合['向量拒']} |")
    print(f'→ {出}（{time.time() - t0:.0f} 秒）')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '量':
        量(int(a[a.index('--上限') + 1]) if '--上限' in a else None)
    elif len(a) >= 2 and a[0] == '試':
        sys.path.insert(0, str(HERE))
        os.chdir(HERE)
        import 引擎
        庫0 = 預設庫()
        for 臂 in ('詞網', '向量'):
            print(臂, json.dumps(讀(a[1], lambda x: 引擎.解(x), 庫0, 臂), ensure_ascii=False, indent=1))
    else:
        print(__doc__)
