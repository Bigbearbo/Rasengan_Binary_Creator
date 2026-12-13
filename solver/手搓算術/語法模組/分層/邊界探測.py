# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import collections
import hashlib
import json
import os
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(根))
sys.path.insert(0, str(根.parents[1] / '團隊系統'))
try:
    import 無窗
except Exception:
    pass
種類們 = ('同義動詞', '單複互換', '過去改現在', '插入片語', '主動改被動', '子句換順序', '名字換代名詞', '數字改大', '反例_計畫')
白板 = 根.parents[2] / '白板'
_語形 = json.loads((根 / '語形' / '語形表.json').read_text(encoding='utf-8'))
_過去, _分詞 = ({}, {})
for 形, 列 in _語形.get('動詞例外', {}).items():
    for d in 列:
        原 = d.get('原形')
        if d.get('形') in ('過去', '過去或過去分詞'):
            _過去.setdefault(原, 形)
        if d.get('形') in ('過去分詞', '過去或過去分詞'):
            _分詞.setdefault(原, 形)
_不規則現 = {'be': 'is', 'have': 'has', 'do': 'does', 'go': 'goes'}
_人名 = json.loads((根 / '知識庫' / '人名性別.json').read_text(encoding='utf-8'))
_女, _男 = (set(_人名.get('女名', ())), set(_人名.get('男名', ())))

def _尾規(lem, 尾):
    if 尾 == 's':
        if re.search('[^aeiou]y$', lem):
            return lem[:-1] + 'ies'
        if re.search('(s|x|z|ch|sh|o)$', lem):
            return lem + 'es'
        return lem + 's'
    if lem.endswith('e'):
        return lem + 'd'
    if re.search('[^aeiou]y$', lem):
        return lem[:-1] + 'ied'
    if re.search('^[^aeiou]*[aeiou][^aeiouwxy]$', lem):
        return lem + lem[-1] + 'ed'
    return lem + 'ed'

def 變形(lem, tag):
    if tag == 'VBD':
        return {'be': 'was'}.get(lem) or _過去.get(lem) or _尾規(lem, 'ed')
    if tag == 'VBN':
        return {'be': 'been'}.get(lem) or _分詞.get(lem) or _過去.get(lem) or _尾規(lem, 'ed')
    if tag == 'VBZ':
        return _不規則現.get(lem) or _尾規(lem, 's')
    if tag == 'VBG':
        return (lem[:-1] if lem.endswith('e') and (not lem.endswith('ee')) else lem) + 'ing'
    return lem

def _概念同義():
    d = json.loads((根 / '知識庫' / '概念說法.json').read_text(encoding='utf-8'))
    表 = {}
    for c in d.get('概念', ()):
        if c.get('層') != '守恆層' and c.get('概念') != '持有':
            continue
        原們 = []
        for w in c.get('說法', {}).get('en', ()):
            if ' ' in w or '_' in w:
                continue
            l = _原形(w)
            if l and l not in 原們:
                原們.append(l)
        for l in 原們:
            表.setdefault(l, [x for x in 原們 if x != l])
    return 表
_反過去 = {}

def _原形(w):
    w = w.lower()
    if not _反過去:
        for 形, 列 in _語形.get('動詞例外', {}).items():
            for d in 列:
                _反過去.setdefault(形, d.get('原形'))
    if w in _反過去:
        return _反過去[w]
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if w.endswith('ed') or w.endswith('es'):
        return None
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w
_同義表 = None
_多義 = {'be', 'have', 'do', 'take', 'get', 'make', 'go', 'put', 'set', 'keep', 'run', 'come', 'turn', 'hold', 'let'}

def 同義(lem):
    global _同義表
    if _同義表 is None:
        _同義表 = _概念同義()
    try:
        from nltk.corpus import wordnet as wn
    except Exception:
        wn = None
    if _同義表.get(lem):
        候 = _同義表[lem]
        if wn is not None:
            義 = set(wn.synsets(lem, pos='v'))
            for x in 候:
                if 義 & set(wn.synsets(x, pos='v')):
                    return (x, '概念說法')
        return (候[0], '概念說法')
    if wn is None or lem in _多義:
        return (None, None)
    try:
        ss = wn.synsets(lem, pos='v')
        if len(ss) > 12:
            return (None, None)
        for s in ss[:2]:
            for l in s.lemma_names():
                if l != lem and '_' not in l and l.isalpha():
                    return (l, 'WordNet')
    except Exception:
        pass
    return (None, None)
_構 = None

def 單數(w):
    global _構
    if _構 is None:
        sys.path.insert(0, str(根 / '語形'))
        import 構詞 as _k
        _k._存 = lambda *a, **k: None
        _構 = _k
    try:
        return _構.單數(w)
    except Exception:
        return None
_nlp = None

def nlp(s):
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load('en_core_web_sm')
    return _nlp(s)

def _接(toks, 換):
    out = []
    for t in toks:
        x = 換.get(t.i, t.text)
        out.append(x + (t.whitespace_ if x != '' else ''))
    return re.sub('\\s+', ' ', ''.join(out)).strip()

def _句首大寫(s):
    return s[:1].upper() + s[1:] if s else s

def _主動詞(doc):
    for t in doc:
        if t.dep_ == 'ROOT' and t.pos_ in ('VERB', 'AUX'):
            return t
    return None

def _主詞單數(v):
    for c in v.children:
        if c.dep_ in ('nsubj', 'nsubjpass'):
            if c.lower_ in ('i', 'you', 'we', 'they') or c.tag_ in ('NNS', 'NNPS'):
                return False
            if any((x.dep_ == 'conj' for x in c.children)):
                return False
            return True
    return True

def 擾_同義動詞(s, ctx):
    doc = nlp(s)
    for t in doc:
        if t.pos_ == 'VERB' and t.tag_ in ('VBD', 'VBZ', 'VBP', 'VB', 'VBN', 'VBG'):
            新l, 源 = 同義(t.lemma_.lower())
            if 新l:
                新 = 變形(新l, t.tag_ if t.tag_ != 'VBP' else 'VB')
                return (_接(doc, {t.i: 新}), f'{t.text}→{新}（{源}）')
    return None

def 擾_單複互換(s, ctx):
    doc = nlp(s)
    for t in doc:
        if t.tag_ == 'NNS' and any((c.dep_ == 'nummod' and c.like_num for c in t.children)):
            單 = 單數(t.lower_)
            if 單 and 單 != t.lower_:
                return (_接(doc, {t.i: 單}), f'{t.text}→{單}')
    return None

def 擾_過去改現在(s, ctx):
    doc = nlp(s)
    換 = {}
    for t in doc:
        if t.tag_ == 'VBD':
            v = t if t.dep_ not in ('aux', 'auxpass') else t.head
            lem = t.lemma_.lower()
            if lem == 'be':
                新 = 'is' if _主詞單數(v) else 'are'
                if t.lower_ == 'were' and _主詞單數(v):
                    新 = 'are'
            else:
                新 = 變形(lem, 'VBZ') if _主詞單數(v) else lem
            換[t.i] = 新
    if not 換:
        return None
    return (_接(doc, 換), '、'.join((f'{doc[i].text}→{x}' for i, x in 換.items())))

def 擾_插入片語(s, ctx):
    doc = nlp(s)
    if int(hashlib.md5(s.encode()).hexdigest(), 16) % 2 == 0:
        v = _主動詞(doc)
        if v is not None and v.pos_ == 'VERB' and (v.lemma_ != 'be') and (v.i > 0) and (doc[0].lower_ != 'there') and (doc[v.i - 1].dep_ not in ('aux', 'neg', 'auxpass')):
            return (_接(doc, {v.i: 'happily ' + v.text}), '動詞前插 happily')
    m = re.match('^(.*?)([.!]?)$', s)
    return (m.group(1).rstrip() + ' on Monday' + m.group(2), '句尾插 on Monday')
_受格 = {'he': 'him', 'she': 'her', 'i': 'me', 'we': 'us', 'they': 'them'}

def 擾_主動改被動(s, ctx):
    doc = nlp(s)
    v = _主動詞(doc)
    if v is None or v.pos_ != 'VERB' or v.tag_ not in ('VBD', 'VBZ', 'VBP'):
        return None
    主 = [c for c in v.children if c.dep_ == 'nsubj']
    受 = [c for c in v.children if c.dep_ == 'dobj']
    if len(主) != 1 or len(受) != 1 or any((c.dep_ in ('dative', 'aux', 'neg') for c in v.children)):
        return None
    主, 受 = (主[0], 受[0])
    主片 = doc[主.left_edge.i:主.right_edge.i + 1]
    受片 = doc[受.left_edge.i:受.right_edge.i + 1]
    if 主片.end != v.i or 受片.start != v.i + 1 or 主片.start != 0:
        return None
    if not any((t.like_num for t in 受片)):
        return None
    lem = v.lemma_.lower()
    if lem in ('be', 'have'):
        return None
    複 = 受.tag_ in ('NNS', 'NNPS') or any((t.like_num and t.lower_ not in ('1', 'one') for t in 受片))
    be = ('were' if 複 else 'was') if v.tag_ == 'VBD' else 'are' if 複 else 'is'
    施 = _受格.get(主片.text.lower(), 主片.text) if len(主片) == 1 else 主片.text
    後 = doc[受片.end:].text
    新 = f"{_句首大寫(受片.text)} {be} {變形(lem, 'VBN')} by {施}"
    if 後 and (not 後.startswith(('.', '!', ','))):
        新 += ' '
    新 += 後
    return (re.sub('\\s+([.,!])', '\\1', 新), f"{v.text}→{be} {變形(lem, 'VBN')} by")
_從屬 = '(?:When|If|After|Before|Since|Because|Although|While|Once|As soon as)'

def 擾_子句換順序(s, ctx):
    m = re.match(f'^({_從屬}) ([^,]+), (.+?)([.!]?)$', s)
    if m:
        主 = m.group(3)
        return (f'{_句首大寫(主)} {m.group(1).lower()} {m.group(2)}{m.group(4)}', '從屬子句移到句尾')
    m = re.match(f'^(.+?),? ({_從屬.lower()}) (.+?)([.!]?)$', s)
    if m and ',' not in m.group(3):
        主 = m.group(1)
        首 = nlp(主)[0]
        if not (首.text == 'I' or 首.pos_ == 'PROPN'):
            主 = 主[:1].lower() + 主[1:]
        return (f'{_句首大寫(m.group(2))} {m.group(3)}, {主}{m.group(4)}', '句尾從屬子句移到句首')
    return None

def 擾_名字換代名詞(s, ctx):
    前 = ctx['前文']
    m = re.match("^([A-Z][a-z]+)\\b(?!')", s)
    if not m or not 前:
        return None
    名 = m.group(1)
    if not re.search(f'\\b{名}\\b', 前):
        return None
    k = 名.lower()
    代 = 'She' if k in _女 else 'He' if k in _男 else None
    if not 代:
        return None
    return (代 + s[len(名):], f'{名}→{代}')

def 擾_數字改大(s, ctx):
    m = None
    for m in re.finditer('(?<![\\d.,/$])(\\d+)(?![\\d.,/]\\d)', s):
        break
    if not m:
        return None
    n = int(m.group(1))
    if n == 0:
        return None
    新 = str(n * 10)
    return (s[:m.start()] + 新 + s[m.end():], f'{n}→{新}', (m.group(1), 新))

def 擾_反例_計畫(s, ctx):
    doc = nlp(s)
    v = _主動詞(doc)
    if v is None or v.pos_ != 'VERB' or v.tag_ not in ('VBD', 'VBZ'):
        return None
    lem = v.lemma_.lower()
    if lem in ('be', 'have', 'do', 'want', 'need', 'plan', 'like', 'hope', 'wish', 'intend', 'decide') or any((c.dep_ in ('aux', 'neg', 'auxpass') for c in v.children)):
        return None
    pre = 'planned to' if v.tag_ == 'VBD' else 'plans to'
    return (_接(doc, {v.i: f'{pre} {lem}'}), f'{v.text}→{pre} {lem}')
擾動函式 = {'同義動詞': 擾_同義動詞, '單複互換': 擾_單複互換, '過去改現在': 擾_過去改現在, '插入片語': 擾_插入片語, '主動改被動': 擾_主動改被動, '子句換順序': 擾_子句換順序, '名字換代名詞': 擾_名字換代名詞, '數字改大': 擾_數字改大, '反例_計畫': 擾_反例_計畫}
_ER = _事 = _引擎 = None

def _載():
    global _ER, _事, _引擎
    if _ER is None:
        os.chdir(根)
        import 英文讀解 as ER
        import 規則事件 as 事
        import 引擎
        _ER, _事, _引擎 = (ER, 事, 引擎)

def 讀(q):
    _載()
    with _事.收集(True) as ev:
        try:
            r = _ER.解(q)
        except Exception as e:
            r = {'status': 'error', '拒因': f'{type(e).__name__}: {e}'[:200]}
    ok = r.get('status') == 'ok'
    v = r.get('value') if ok else None
    句事 = collections.OrderedDict()
    其他 = []
    for e in ev:
        if e['規則'].startswith('基本讀法 '):
            k = _正句(e['輸入'].get('句', ''))
            句事[k] = (e['規則'][5:], e['輸出'].get('新增步驟', []))
        elif e['規則'] not in ('引擎採用',):
            其他.append(e['規則'])
    未用 = set()
    for x in r.get('過程', ()) if ok else ():
        if '【未用' in str(x):
            未用 |= set(re.findall('數字 (\\d[\\d.,/]*)', str(x)))
    return {'ok': ok, '值': None if v is None else str(v), '拒因': '' if ok else str(r.get('拒因', ''))[:160], '句事': 句事, '其他規則': list(dict.fromkeys(其他)), '未用數': 未用}

def 反例分(題, 新句, r):
    import 英文讀解_實現性 as _實
    問 = re.findall('[^.!?]*\\?', 題)
    數 = set(re.findall('\\d[\\d.,/]*\\d|\\d', 新句))
    if 數 and 數 <= r.get('未用數', set()):
        return '干擾'
    態 = _實.問句時態(問[-1]) if 問 else ''
    if 態 == '會':
        return '合理_問未來'
    if 態 == '現':
        return '合理_現在式'
    return '太寬'

def _正句(s):
    return re.sub('\\s+', ' ', s.strip().rstrip('.!').lower())

def _抹號(步們):
    out = []
    for x in 步們:
        x = re.sub('\\b([snaxv])\\d+\\b', '\\1#', str(x))
        out.append(x)
    return out

def _句規則(讀果, s):
    k = _正句(s)
    if k in 讀果['句事']:
        return 讀果['句事'][k]
    for kk, v in 讀果['句事'].items():
        if kk and kk in k and (len(kk) >= 0.5 * len(k)):
            return v
    return None

def 起點(句數, 每題上限=2, 每規則上限=60):
    _載()
    from 句子成分 import 切句
    import random
    池 = []
    for 名 in ('開發', '外池', '隨機開發'):
        for 號, q, g, 階 in _引擎.題集(名):
            池.append((名, 號, q, g))
    random.Random(1207).shuffle(池)
    出, 規計, 看 = ([], collections.Counter(), 0)
    for 尺, 號, q, g in 池:
        if len(出) >= 句數:
            break
        看 += 1
        r0 = 讀(q)
        if not r0['ok']:
            continue
        if _引擎.判(Fraction(r0['值']), g) != '對':
            continue
        句們 = [x.strip() for x in 切句(q, 模式='句號') if x.strip()]
        取 = 0
        for i, s in enumerate(句們):
            if s.endswith('?') or not re.search('\\d', s) or s not in q:
                continue
            sr = _句規則(r0, s)
            if not sr:
                continue
            if 規計[sr[0]] >= 每規則上限:
                continue
            出.append({'尺': 尺, '題號': 號, '題': q, '句': s, '句序': i, '前文': ' '.join(句們[:i]), '規則': sr[0], '步驟': sr[1], '值': r0['值'], '其他規則': r0['其他規則']})
            規計[sr[0]] += 1
            取 += 1
            if 取 >= 每題上限 or len(出) >= 句數:
                break
    print(f'起點：看 {看} 題，取 {len(出)} 句；規則 {len(規計)} 種', flush=True)
    return 出

def 判(起, 種, 結果, 新句, 數換=None):
    r = 讀(起['題'].replace(起['句'], 新句, 1))
    新規 = _句規則(r, 新句)
    rec = {'新句': 新句, '新值': r['值'], '新規則': 新規[0] if 新規 else None, '拒因': r['拒因']}
    if 種 == '數字改大':
        舊, 新 = 數換
        if 新規:
            期 = [re.sub(f'(?<![\\d.]){舊}(?![\\d.])', 新, x) for x in _抹號(起['步驟'])]
            if _抹號(新規[1]) == 期:
                rec['判'] = '同義'
                if not r['ok']:
                    rec['註'] = '句讀法只換數字；整題拒是後段（負數／非整數）'
                return rec
        if not r['ok']:
            rec['判'] = '讀不懂'
            return rec
        rec['判'] = '同義' if r['值'] != 起['值'] else '讀成不同'
        rec['註'] = '句步驟不合，退回看值' if 新規 else '找不到句事件，看值'
        return rec
    if not r['ok']:
        rec['判'] = '讀不懂' if 種 != '反例_計畫' else '有分辨'
        return rec
    if 種 == '反例_計畫':
        rec['判'] = 反例分(起['題'], 新句, r) if r['值'] == 起['值'] else '有分辨'
        return rec
    rec['判'] = '同義' if r['值'] == 起['值'] else '讀成不同'
    return rec

def 主():
    ap = argparse.ArgumentParser()
    ap.add_argument('--句數', type=int, default=300)
    ap.add_argument('--擾動', nargs='*', default=list(種類們))
    ap.add_argument('--每句', type=int, default=5, help='每句最多幾種擾動（反例另計）')
    ap.add_argument('--出', default=str(根 / '分層' / '邊界探測_結果.jsonl'))
    ap.add_argument('--地圖', default=str(白板 / '邊界地圖.md'))
    a = ap.parse_args()
    t0 = time.time()
    起們 = 起點(a.句數)
    列 = []
    for k, 起 in enumerate(起們):
        ctx = {'前文': 起['前文']}
        做 = 0
        for 種 in a.擾動:
            if 種 != '反例_計畫' and 做 >= a.每句:
                continue
            try:
                x = 擾動函式[種](起['句'], ctx)
            except Exception as e:
                x = None
                print('擾動錯', 種, type(e).__name__, e, flush=True)
            if not x or x[0] == 起['句']:
                continue
            新句, 說 = (x[0], x[1])
            rec = 判(起, 種, None, 新句, x[2] if len(x) > 2 else None)
            if 種 != '反例_計畫':
                做 += 1
            列.append({'尺': 起['尺'], '題號': 起['題號'], '句': 起['句'], '規則': 起['規則'], '擾動': 種, '改': 說, '原值': 起['值'], **rec})
        if (k + 1) % 50 == 0:
            print(f'  {k + 1}/{len(起們)} 句，變形 {len(列)}，{time.time() - t0:.0f}s', flush=True)
    Path(a.出).write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 列)), encoding='utf-8')
    地圖(列, Path(a.地圖), len(起們), a)
    print(f'完：{len(起們)} 句、{len(列)} 變形；{time.time() - t0:.0f}s；逐筆 {a.出}；地圖 {a.地圖}')

def 地圖(列, 檔, 句數, a):
    群 = collections.defaultdict(list)
    for x in 列:
        群[x['規則'], x['擾動']].append(x)
    正 = [x for x in 列 if x['擾動'] != '反例_計畫']
    反 = [x for x in 列 if x['擾動'] == '反例_計畫']
    錯 = [x for x in 正 if x['判'] != '同義']
    寬 = [x for x in 反 if x['判'] == '太寬']
    種計 = collections.defaultdict(lambda: [0, 0, 0])
    for x in 正:
        c = 種計[x['擾動']]
        c[1] += 1
        c[0] += x['判'] != '同義'
        c[2] += x['判'] == '讀不懂'
    規計 = collections.defaultdict(lambda: [0, 0, collections.Counter()])
    for x in 正:
        c = 規計[x['規則']]
        c[1] += 1
        if x['判'] != '同義':
            c[0] += 1
            c[2][x['擾動']] += 1
    L = [f'# 邊界地圖（邊界探測一任 12-07；`分層\\邊界探測.py` 產生）', '', '。', '做法：主讀法（英文讀解）答對的題，取有「基本讀法」事件的陳述句，每句只改一處，再讀一次比對。只畫地圖，不改規則。', '判法：非數字擾動要「仍讀得出、整題值不變」；數字改大要「該句步驟只換數字」（找不到句事件時看值有沒有變）；', '反例（過去式→planned to）要「值變或拒」，值不變＝規則太寬。規則＝該句命中的 `基本讀法 <函式> <型>` 事件。', '', f'## 總數', '', f"- 起點句 {句數}；變形 {len(正)}（另反例 {len(反)}）；讀錯或讀不懂 {len(錯)}（讀不懂 {sum((x['判'] == '讀不懂' for x in 錯))}、讀成不同 {sum((x['判'] == '讀成不同' for x in 錯))}）", f'- 反例被讀成相同（太寬）：{len(寬)}／{len(反)}', '- 限制：起點偏 MAWPS／ASDiv 短句（GSM8K train 答對的少）；名字換代名詞、子句換順序樣本少；「讀成不同」以整題值判，同義動詞來自 概念說法.json（不夠才 WordNet），少數換字本身不自然（例 stays→remains 算合理、told→stated 偏牽強），看例子再決定要不要提。', '', '## 各擾動種類', '', '| 擾動 | 失敗／總數 | 其中讀不懂 |', '|---|---|---|']
    for 種 in 種類們:
        if 種 in 種計:
            c = 種計[種]
            L.append(f'| {種} | {c[0]}／{c[1]} | {c[2]} |')
    L += ['', '## 往上提候選（最窄的前 10 條規則；總數 ≥ 5，按失敗率）', '', '| # | 規則 | 失敗／總數 | 卡在哪種擾動 |', '|---|---|---|---|']
    候 = sorted(((r, c) for r, c in 規計.items() if c[1] >= 5), key=lambda rc: (-rc[1][0] / rc[1][1], -rc[1][1]))
    for i, (r, c) in enumerate(候[:10], 1):
        L.append(f"| {i} | `{r}` | {c[0]}／{c[1]} | {'、'.join((f'{k} {v}' for k, v in c[2].most_common()))} |")
    L += ['', '## 太寬（反例讀成相同）', '']
    for r, n in collections.Counter((x['規則'] for x in 寬)).most_common():
        L.append(f"- `{r}`：{n}／{sum((1 for x in 反 if x['規則'] == r))}")
    for x in 寬[:4]:
        L.append(f"  - 例：「{x['句']}」→「{x['新句']}」 值 {x['原值']} → {x['新值']}")
    L += ['', '## 各群（規則 × 擾動；只列有失敗的群）', '']
    for (r, 種), xs in sorted(群.items(), key=lambda kv: (-sum((x['判'] not in ('同義', '有分辨') for x in kv[1])), kv[0])):
        失 = [x for x in xs if x['判'] not in ('同義', '有分辨')]
        if not 失:
            continue
        L.append(f'### `{r}` × {種}：{len(失)}／{len(xs)}')
        for x in 失[:2]:
            L.append(f"- [{x['判']}] {x['題號']}：「{x['句']}」→「{x['新句']}」 值 {x['原值']} → {x['新值'] or '拒'}" + (f"；新規則 `{x['新規則']}`" if x.get('新規則') and x['新規則'] != r else '') + (f"；拒因 {x['拒因'][:80]}" if x.get('拒因') else ''))
        L.append('')
    檔.write_text('\n'.join(L) + '\n', encoding='utf-8')
if __name__ == '__main__':
    主()
