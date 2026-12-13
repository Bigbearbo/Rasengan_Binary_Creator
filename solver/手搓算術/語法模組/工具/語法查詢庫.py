# -*- coding: utf-8 -*-
import collections
import gzip
import json
import os
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
庫夾 = MOD / '知識庫' / '語法查詢庫'
句檔 = 庫夾 / '句子.jsonl.gz'
狀態檔 = 庫夾 / '狀態.json'
快照存檔 = 庫夾 / '引擎快照.json'
for p in (MOD, MOD / '英文階梯', MOD / '句法讀題'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
團隊 = Path('__internal__/團隊系統')
POS = {'NUM', 'NOUN', 'VERB', 'PROPN', 'ADJ', 'ADV', 'ADP', 'DET', 'PRON', 'AUX', 'PUNCT', 'CCONJ', 'SCONJ', 'PART', 'INTJ', 'SYM', 'X'}
TAG = {k: k for k in 'VBG VBD VBN VBZ VBP VB NN NNS NNP NNPS JJ JJR JJS RB RBR RBS IN CD DT PRP WRB WDT WP MD TO CC'.split()}
TAG['GER'] = 'VBG'

def _題們():
    import 取題
    out, 擋 = ([], 0)
    for t in 取題.開發題():
        pid = t['題號']
        if not pid.startswith('train-') or 取題.是保留(pid):
            擋 += 1
            continue
        out.append(('開發', pid, t['題目']))
    import 外池
    for s, pid, text, _g in 外池.外池題():
        out.append(('外池', pid, text))
    return (out, 擋)

def 建():
    t0 = time.time()
    try:
        sys.path.insert(0, str(團隊))
        import 排程守門
        排程守門.守門('語法查詢庫建置員', '語法查詢庫 建（spaCy 剖開發＋外池）', mb=900, 分=3, 優先='中', 直跑MB=1500)
    except SystemExit:
        raise
    except Exception as e:
        print('（排程守門 沒接上：', type(e).__name__, str(e)[:80], '）')
    import spacy
    import 共用前處理 as P
    nlp = spacy.load('en_core_web_sm', disable=['ner'])
    題們, 擋 = _題們()
    句們 = []
    for 來, pid, text in 題們:
        for i, s in enumerate((x for x in P.SPLIT_RE.split(text.strip()) if x.strip())):
            句們.append((來, pid, i, s.strip()))
    庫夾.mkdir(parents=True, exist_ok=True)
    n = 0
    with gzip.open(句檔, 'wt', encoding='utf-8', newline='\n') as f:
        docs = nlp.pipe((x[3] for x in 句們), batch_size=64)
        for (來, pid, i, s), d in zip(句們, docs):
            tok = [[t.text, t.lemma_.lower(), t.pos_, t.tag_, t.dep_, t.head.i, 1 if t.whitespace_ else 0] for t in d]
            f.write(json.dumps({'題號': pid, '來源': 來, '句序': i, '原句': s, 'tok': tok}, ensure_ascii=False) + '\n')
            n += 1
    秒 = round(time.time() - t0, 1)
    print(f"建庫完成：{n} 句、{len(題們)} 題（開發 {sum((1 for x in 題們 if x[0] == '開發'))}、外池 {sum((1 for x in 題們 if x[0] == '外池'))}；保留／非 train 擋掉 {擋}）｜{秒} 秒｜{句檔}（{句檔.stat().st_size // 1024} KB）")
    (庫夾 / '建庫紀錄.json').write_text(json.dumps({'句': n, '題': len(題們), '秒': 秒, '時間': time.strftime('%Y-%m-%d %H:%M:%S'), 'spacy': spacy.__version__}, ensure_ascii=False), encoding='utf-8')
    if 快照存檔.exists():
        狀態(str(快照存檔))

def 舊帳狀態():
    st = {}
    fs = sorted((MOD / '成績表').glob('成績_*_開發_0回.json'), key=lambda p: p.stat().st_mtime)
    if fs:
        for r in json.load(open(fs[-1], encoding='utf-8')).get('逐題', []):
            st[r['題號']] = {'對': '對', '錯': '錯', '拒': '拒'}.get(r.get('判'), '其他')
    for n in ('簡單', '複雜'):
        p = MOD / '英文階梯' / f'拒答_{n}.jsonl'
        if p.exists():
            for l in open(p, encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    if d.get('尺') == '外池':
                        st[d['題號']] = '拒'
    狀態檔.write_text(json.dumps({'來源': f"舊帳暫代（{(fs[-1].name if fs else '-')}＋拒答帳；會過時，請用引擎快照更新）", '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '狀態': st}, ensure_ascii=False), encoding='utf-8')
    print(f'舊帳暫代狀態：{len(st)} 題 {dict(collections.Counter(st.values()))}')

def 狀態(路徑):
    try:
        d = json.load(open(路徑, encoding='utf-8'))
    except (OSError, ValueError) as e:
        sys.exit(f'讀不了 {路徑}：{e}（沒寫任何檔）')
    對照 = {'O': '對', 'R': '對', 'D': '對', 'X': '錯', '-': '拒', 'B': '其他'}
    if isinstance(d.get('快照'), dict):
        d = d['快照']
    st = {}
    for 尺 in ('開發', '開發半', '外池'):
        v = d.get(尺)
        if not isinstance(v, dict) or not isinstance(v.get('ids'), list) or (not isinstance(v.get('判'), str)) or (len(v['ids']) != len(v['判'])):
            continue
        for pid, c in zip(v['ids'], v['判']):
            st[pid] = 對照.get(c, '其他')
    if not st:
        sys.exit(f'{路徑} 讀到 0 題（格式認不得；要 開發／開發半／外池 各有 ids＋判，可包在 "快照" 裡）。沒寫任何檔。')
    if Path(路徑).resolve() != 快照存檔.resolve():
        快照存檔.write_text(json.dumps({k: d[k] for k in ('開發', '開發半', '外池') if k in d}, ensure_ascii=False), encoding='utf-8')
    舊 = 讀狀態()
    合 = dict(舊)
    合.update(st)
    狀態檔.write_text(json.dumps({'來源': f'{路徑}（新快照 {len(st)} 題；其餘 {len(合) - len(st)} 題沿用舊值）', '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '狀態': 合}, ensure_ascii=False), encoding='utf-8')
    st = 合
    print(f'狀態已更新：{len(st)} 題 {dict(collections.Counter(st.values()))}')

def 讀庫(來源=None):
    if not 句檔.exists():
        sys.exit('庫還沒建：先跑 語法查詢庫.py 建')
    with gzip.open(句檔, 'rt', encoding='utf-8') as f:
        for l in f:
            r = json.loads(l)
            if 來源 and r['來源'] != 來源:
                continue
            yield r

def 讀狀態():
    try:
        return json.load(open(狀態檔, encoding='utf-8'))['狀態']
    except (OSError, ValueError, KeyError):
        return {}
_NUMW = set('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million half dozen'.split())

def _元素(e):
    if e == '*':
        return '*'
    if e == 'ANY':
        return lambda t: True
    if e.startswith('lemma:'):
        s = set(e[6:].lower().split('|'))
        return lambda t: t[1] in s
    if e.startswith('dep:'):
        s = set(e[4:].split('|'))
        return lambda t: t[4] in s
    alts = e.split('|') if len(e) > 1 else [e]
    fs = []
    for a in alts:
        if a == 'NUM':
            fs.append(lambda t: t[2] == 'NUM' or t[3] == 'CD' or t[0].lower() in _NUMW or bool(re.fullmatch('[\\d.,/$%]+', t[0])))
        elif a in POS:
            fs.append(lambda t, a=a: t[2] == a)
        elif a in TAG:
            fs.append(lambda t, a=TAG[a]: t[3] == a)
        else:
            fs.append(lambda t, a=a.lower(): t[0].lower() == a)
    return lambda t: any((f(t) for f in fs))

def _序列(s):
    return [_元素(x) for x in s.split()]

def _配(seq, toks, i, j=0):
    while j < len(seq):
        e = seq[j]
        if e == '*':
            if j == len(seq) - 1:
                return True
            for k in range(i, len(toks) + 1):
                if _配(seq, toks, k, j + 1):
                    return True
            return False
        if i >= len(toks) or not e(toks[i]):
            return False
        i += 1
        j += 1
    return True

def _配尾(seq, toks):
    for i in range(len(toks) + 1):
        if _配吃盡(seq, toks, i, 0):
            return True
    return False

def _配吃盡(seq, toks, i, j):
    if j == len(seq):
        return i == len(toks)
    e = seq[j]
    if e == '*':
        return any((_配吃盡(seq, toks, k, j + 1) for k in range(i, len(toks) + 1)))
    return i < len(toks) and e(toks[i]) and _配吃盡(seq, toks, i + 1, j + 1)

def 編簡寫(模式):
    條 = [c.strip() for c in re.split('\\s{2,}|;|；|\\|\\|', 模式) if c.strip()]
    檢 = []
    for c in 條:
        if c == '問句':
            檢.append(lambda tk: bool(tk) and tk[-1][0] == '?')
            continue
        m = re.match('^(首|含|末|動詞|根|邊)\\s*[:：]\\s*(.*)$', c)
        if not m:
            sys.exit(f'看不懂的條件：{c!r}（要 首:／含:／末:／動詞:／根:／邊:／問句）')
        k, v = m.groups()
        if k == '首':
            sq = _序列(v)
            檢.append(lambda tk, sq=sq: _配(sq, tk, 0))
        elif k == '含':
            sq = _序列(v)
            檢.append(lambda tk, sq=sq: any((_配(sq, tk, i) for i in range(len(tk)))))
        elif k == '末':
            sq = _序列(v)
            檢.append(lambda tk, sq=sq: _配尾(sq, tk))
        elif k == '動詞':
            s = set(v.lower().split('|'))
            檢.append(lambda tk, s=s: any((t[4] == 'ROOT' and t[1] in s for t in tk)))
        elif k == '根':
            s = set(v.upper().split('|'))
            檢.append(lambda tk, s=s: any((t[4] == 'ROOT' and t[2] in s for t in tk)))
        elif k == '邊':
            鏈 = [x.strip() for x in v.split('>')]
            檢.append(lambda tk, 鏈=鏈: _有邊(tk, 鏈))
    return lambda tk: all((f(tk) for f in 檢))

def _有邊(tk, 鏈):

    def 找(i, k):
        if k == len(鏈):
            return True
        return any((t[5] == i and j != i and (t[4] == 鏈[k]) and 找(j, k + 1) for j, t in enumerate(tk)))
    return any((t[4] == 鏈[0] and 找(i, 1) for i, t in enumerate(tk)))

def 編JSON(模式):
    import spacy
    from spacy.matcher import DependencyMatcher
    from spacy.tokens import Doc
    from spacy.vocab import Vocab
    pat = json.loads(模式)
    if isinstance(pat, dict):
        pat = pat.get('pattern') or pat.get('json') or [pat]
    if pat and isinstance(pat[0], dict):
        pat = [pat]
    voc = Vocab()
    m = DependencyMatcher(voc)
    m.add('q', pat)

    def 檢(tk):
        words = [t[0] for t in tk]
        heads = [t[5] for t in tk]
        d = Doc(voc, words=words, spaces=[bool(t[6]) for t in tk], pos=[t[2] for t in tk], tags=[t[3] for t in tk], lemmas=[t[1] for t in tk], heads=heads, deps=[t[4] for t in tk])
        return bool(m(d))
    return 檢

def 查(模式, 例=10, 來源=None, 只看=None):
    檢 = 編JSON(模式) if 模式.lstrip()[:1] in '{[' else 編簡寫(模式)
    st = 讀狀態()
    中 = []
    總 = 0
    for r in 讀庫(來源):
        總 += 1
        if 檢(r['tok']):
            中.append(r)
    if 只看:
        中 = [r for r in 中 if st.get(r['題號'], '未知') == 只看]
    題集 = {}
    for r in 中:
        題集.setdefault(r['題號'], st.get(r['題號'], '未知'))
    分 = collections.Counter(題集.values())
    print(f'模式：{模式}')
    print(f"符合 {len(中)} 句（庫共 {總} 句）｜所屬 {len(題集)} 題｜對 {分.get('對', 0)}／拒 {分.get('拒', 0)}／錯 {分.get('錯', 0)}" + (f"／其他 {分['其他']}" if 分.get('其他') else '') + (f"／狀態未知 {分['未知']}" if 分.get('未知') else ''))
    for r in 中[:例]:
        print(f"  [{r['題號']}｜{題集[r['題號']]}｜句{r['句序'] + 1}] {r['原句']}")
    return 中
_類比快 = {}
_nlp快 = {}

def _骨(t):
    text, lem, pos, tag = (t[0], t[1], t[2], t[3])
    if pos == 'NUM' or tag == 'CD' or re.fullmatch('\\$?\\d[\\d.,/%]*', text) or (text.lower() in _NUMW):
        return 'NUM'
    if pos in ('PROPN', 'PRON', 'NOUN', 'ADJ'):
        return pos
    if pos == 'VERB':
        return 'v:' + lem
    return text.lower()

def 說法跨(tok):
    out = []
    for i, t in enumerate(tok):
        if t[2] == 'VERB' or (t[2] == 'ADJ' and t[4] in ('acomp', 'ROOT')):
            j = i + 1
            if j < len(tok) and tok[j][4] == 'prt' and (tok[j][5] == i):
                j += 1
            out.append((i, j))
    return out

def 骨架(tok, i, j):
    return (tuple((_骨(t) for t in tok[:i])) + ('<說法>',) + tuple((_骨(t) for t in tok[j:])), tok[i][2], tok[i][3], tok[i][4])

def _說(tok, i, j):
    return ''.join((t[0] + (' ' if t[6] else '') for t in tok[i:j])).strip().lower()

def 類比索引():
    if '索引' not in _類比快:
        st = 讀狀態()
        idx = {}
        for r in 讀庫():
            if st.get(r['題號']) != '對':
                continue
            tk = r['tok']
            for i, j in 說法跨(tk):
                idx.setdefault(骨架(tk, i, j), []).append((r['題號'], r['原句'], _說(tk, i, j), ' '.join((t[1] for t in tk[i:j]))))
        _類比快['索引'] = idx
    return _類比快['索引']

def 剖(句們):
    if 'nlp' not in _nlp快:
        import spacy
        _nlp快['nlp'] = spacy.load('en_core_web_sm', disable=['ner'])
    return [[[t.text, t.lemma_.lower(), t.pos_, t.tag_, t.dep_, t.head.i, 1 if t.whitespace_ else 0] for t in d] for d in _nlp快['nlp'].pipe(句們)]

def 類比查(tok, i, j, 排除題=None):
    說 = _說(tok, i, j)
    return [x for x in 類比索引().get(骨架(tok, i, j), []) if x[0] != 排除題 and x[2] != 說]

def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    if a[0] == '建':
        建()
    elif a[0] == '狀態':
        舊帳狀態() if a[1] == '--舊帳' else 狀態(a[1])
    elif a[0] == '查':
        if len(a) < 2:
            sys.exit('用法：查 <模式>')

        def 參(k, d=None):
            return a[a.index(k) + 1] if k in a else d
        查(a[1], int(參('--例', 10)), 參('--來源'), 參('--只看'))
    else:
        print(__doc__)
if __name__ == '__main__':
    main()
