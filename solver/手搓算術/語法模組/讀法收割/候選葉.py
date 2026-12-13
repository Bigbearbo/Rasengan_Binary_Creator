# -*- coding: utf-8 -*-
import argparse
import collections
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
ROOT = MOD.parent
TREE_DIR = ROOT / '規則樹'
OUT_DIR = TREE_DIR / '葉子候選_讀法收割'
sys.path.insert(0, str(TREE_DIR))
import engine as E
MORPH = json.loads((MOD / '語形' / '語形表.json').read_text(encoding='utf-8'))
REV_V = collections.defaultdict(set)
for form, lst in MORPH['動詞例外'].items():
    for x in lst:
        REV_V[x['原形']].add(form)
REV_N = collections.defaultdict(set)
for form, lst in MORPH['名詞例外'].items():
    for b in lst:
        REV_N[b].add(form)
VERBS = set(MORPH['動詞原形'])
NOUNS = set(MORPH['名詞原形'])
FUNC = set(MORPH['功能詞'])
SPECIAL = {'be': ['is', 'are', 'was', 'were', 'be', 'been', "'s"], 'have': ['has', 'have', 'had'], 'do': ['do', 'does', 'did'], 'leave': ['left', 'leave', 'leaves'], 'remain': ['remaining', 'remain', 'remains', 'remained'], 'time': ['times', 'time']}
NEED = 3

def forms(w):
    if w in SPECIAL:
        return SPECIAL[w]
    if not re.fullmatch('[a-z]+', w) or w in FUNC:
        return [w]
    out = {w}
    if w in VERBS:
        out |= REV_V.get(w, set())
        irr = REV_V.get(w, set())
        out |= irr
        if w.endswith('e'):
            reg = {w + 's', w + 'd', w[:-1] + 'ing'}
        elif w.endswith('y') and w[-2:-1] not in 'aeiou':
            reg = {w[:-1] + 'ies', w[:-1] + 'ied', w + 'ing'}
        else:
            reg = {w + ('es' if re.search('(s|sh|ch|x|z)$', w) else 's'), w + 'ed', w + 'ing'}
        if irr:
            reg = {f for f in reg if not f.endswith(('ed', 'ing')) or not any((i.endswith(f[-3:]) for i in irr))}
        out |= reg
    if w in NOUNS and w not in ('money',):
        out |= REV_N.get(w, set()) or {w + ('es' if re.search('(s|sh|ch|x|z)$', w) else 's')}
        if w.endswith('y') and w[-2:-1] not in 'aeiou':
            out.add(w[:-1] + 'ies')
    return sorted(out, key=len, reverse=True)

def alt(ws):
    fs = sorted({f for w in ws for f in forms(w)}, key=len, reverse=True)
    return fs[0] if len(fs) == 1 else '(?:' + '|'.join((re.escape(f) for f in fs)) + ')'
SLOT = re.compile('〈(數|人|物|單位|時|代|詞:[^〉]+)(\\d*)〉')

def meaning(info):
    info = info.strip()
    m = re.fullmatch('have\\((〈(?:人|代)\\d*〉), (〈(?:物|單位)\\d+〉|usd), 〈數1〉, 〈時點〉\\)\\.', info)
    if m:
        mp = {m.group(1): '主體', '〈數1〉': '量'}
        if m.group(2) != 'usd':
            mp[m.group(2)] = '物'
        return ('意思/擁有', mp, '敘述', True)
    m = re.fullmatch('have\\((〈物\\d+〉), (〈(?:物|單位)\\d+〉), 〈數1〉, 〈時點〉\\)\\.', info)
    if m:
        return ('意思/擁有', {m.group(1): '主體@地點', m.group(2): '物', '〈數1〉': '量'}, '敘述', True)
    m = re.fullmatch('ask\\(have\\((〈(?:人|代)\\d*〉), (〈(?:物|單位)\\d+〉|usd), \\?, now\\)\\)\\.', info)
    if m:
        mp = {m.group(1): '主體'}
        if m.group(2) != 'usd':
            mp[m.group(2)] = '物'
        return ('意思/問擁有', mp, '問句', True)
    m = re.fullmatch('transfer\\((〈(?:人|代)\\d*〉), (〈(?:人|物)\\d+〉), (〈物\\d+〉), 〈數1〉, 〈時點〉\\)\\.', info)
    if m:
        return ('意思/轉移', {m.group(1): '給方', m.group(2): '收方', m.group(3): '物', '〈數1〉': '量'}, '敘述', True)
    head = re.match('(?:ask\\()?([a-z]+)\\(', info)
    name = {'differ': '比較差', 'times': '比較倍', 'price': '單價', 'rate': '速率', 'quantity': '數量', 'share': '比例份', 'change': '變化', 'partof': '部分整體', 'have': '擁有多筆'}.get(head.group(1) if head else '', head.group(1) if head else '?')
    return (f'意思/(待建){name}', {}, '問句' if info.startswith('ask(') else '敘述', False)

def pattern(tpl, mp, kind):
    toks = tpl.replace(',', ' ,').split()
    if kind == '問句':
        while toks and toks[-1] in ('leave', 'remain', 'now', 'left', 'remaining', '?'):
            toks.pop()
    out = []
    slots = {}
    for t in toks:
        if t in ('.', '?'):
            continue
        m = SLOT.fullmatch(t)
        if m:
            k = m.group(1)
            if k.startswith('詞:'):
                out.append(alt(k[2:].split('|')))
                continue
            role = mp.get(t)
            if role is None:
                if k == '數':
                    out.append('{量}')
                elif k in ('人', '代'):
                    out.append('<人>')
                elif k == '單位':
                    out.append('<單位>')
                else:
                    out.append('{形}[a-z]+')
                continue
            if role in slots:
                return None
            slots[role] = 1
            if role == '量':
                out.append('<量:量>')
            elif role == '主體@地點':
                out.append('{冠}<主體:地點>')
            elif role == '物':
                out.append('<物:單位>' if k == '單位' else '{形}<物:物品>')
            else:
                out.append(f'<{role}:人>')
            continue
        if t == ',':
            out[-1:] = [out[-1] + ',']
            continue
        out.append(alt([t]))
    need = {r for r in mp.values()}
    if set(slots) != need:
        return None
    s = ' '.join(out)
    s = s.replace(' <量:量>', ' <量:量>')
    if kind == '敘述':
        s += '{尾}'
    else:
        s += '(?: (?:now|left|remaining|in all|altogether|in total|then|still))*'
    return s

def pick():
    d = json.loads((HERE / '句型對照.json').read_text(encoding='utf-8'))
    chosen = []
    covered = set()
    for x in d['詞類合併']:
        if x['題數'] >= NEED:
            chosen.append(('詞類合併', x['子句模板'], x))
            covered |= set(x['合併自'])
    for x in d['子句模板']:
        if x['題數'] >= NEED and x['子句模板'] not in covered:
            chosen.append(('子句', x['子句模板'], x))
    for x in d['模板']:
        if x['題數'] >= NEED and x['資訊句模板'].startswith('ask('):
            e = re.sub('\\b(the|a|an)\\b ', '', x['英文模板']).rstrip('?. ')
            chosen.append(('整句問句', e, x))
    return chosen

def example_text(ex):
    return ex.get('子句') or ex['原句']

def build_leaves():
    leaves, skipped = ([], [])
    seq = collections.Counter()
    for level, tpl, x in pick():
        if '〈前文' in x['資訊句模板']:
            skipped.append({'模板': tpl, '資訊句模板': x['資訊句模板'], '原因': '資訊句用到前文（代名詞指回別句的物），單句葉子表達不了'})
            continue
        node, mp, kind, runnable = meaning(x['資訊句模板'])
        pat = pattern(tpl, mp, kind) if runnable else None
        if runnable and pat is None:
            skipped.append({'模板': tpl, '資訊句模板': x['資訊句模板'], '原因': '槽位對不齊（英文模板缺資訊句要的槽）'})
            runnable = False
        short = node.split('/')[-1].replace('(待建)', '')
        seq[short] += 1
        lid = f'{short}.收割-{seq[short]:02d}'
        pos = []
        for ex in x['範例']:
            t = example_text(ex)
            if t not in [p['句'] for p in pos]:
                pos.append({'句': t, '題號': ex['題號'], '資訊句': ex.get('資訊句')})
        leaf = {'id': lid, '上層': node, '種類': kind, '優先層': 4, '樣式': pat or '（待建：意思節點還沒有，先記模板）', '正例': [], '反例': [], '作者': 'Claude 子代理（讀法收割）', '建立': '2026-11-25', '說明': f"讀法收割候選（{level}）：DeepSeek 讀對且算對的讀法。英文模板「{tpl}」→ 資訊句「{x['資訊句模板']}」，{x['題數']} 題。優先層 4＝現有葉子都沒命中才用。", '來源': {'英文模板': tpl, '資訊句模板': x['資訊句模板'], '題數': x['題數'], '來源題號': x['來源題號'][:30], '合併自': x.get('合併自'), '原句與資訊句': pos[:5]}, '_可試跑': runnable}
        leaves.append((leaf, pos, mp))
    return (leaves, skipped)
NUM_RX = re.compile('\\$?\\d[\\d,]*(?:\\.\\d+)?|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred)\\b', re.I)

def bump(sent):
    m = NUM_RX.search(sent)
    if not m or not m.group(0)[-1].isdigit():
        return (None, None)
    raw = m.group(0)
    v = Fraction(raw.replace('$', '').replace(',', '')) + 1
    new = ('$' if raw.startswith('$') else '') + (str(int(v)) if v.denominator == 1 else str(float(v)))
    return (sent[:m.start()] + new + sent[m.end():], new.replace('$', '$'))

def validate(tree, leaf, pos):
    lid = leaf['id']
    kind = leaf['種類']
    good, bad, probs = ([], [], [])

    def hit(s):
        c = E.clause_text(s, tree)
        for lf, f in tree.matches(kind, c):
            if lf['id'] == lid:
                return f
        return None
    for p in pos:
        s = p['句'].rstrip(' .?')
        f = hit(s)
        if f is not None:
            good.append({'句': s, '欄位': {k: v for k, v in f.items() if k != '動'}})
        else:
            probs.append(f'收割原句沒命中：{s}')
    if good:
        s0 = good[0]['句']
        b, newv = bump(s0)
        if b:
            f = hit(b)
            if f is not None and newv and (f.get('量', '').replace('$', '') == newv.replace('$', '')):
                good.append({'句': b, '欄位': {'量': f['量']}, '對照': '改數→值跟著改'})
        n1 = NUM_RX.sub('some', s0, count=1) if kind == '敘述' else re.sub('^how (many|much)', 'how \\1 more', s0, count=1, flags=re.I)
        n2 = re.sub('^\\S+', 'each of them', s0, count=1) if kind == '敘述' else re.sub('\\b(have|has|had)\\b', 'give away', s0, count=1)
        for n in (n1, n2):
            if n == s0:
                continue
            if hit(n) is None:
                bad.append(n)
            else:
                probs.append(f'反例被命中（樣式太鬆）：{n}')
    return (good, bad, probs)

def rows():
    sys.path.insert(0, '__internal__/gsm8k-g1m3-wave68-20261125')
    import real_set_audit as R
    import evaluate as EV
    bank = ROOT / '題集'
    src = {'GSM8K-train': EV.TRAIN, 'SVAMP': bank / 'SVAMP/SVAMP.json', 'ASDiv': bank / 'ASDiv/ASDiv.xml', 'MAWPS': bank / 'MAWPS/calc-mawps_original-splits.jsonl'}
    for name, path in src.items():
        for rid, q, g in R.rows(name, path):
            yield (name, rid, q, g)

def trial(cands):
    base = E.load()
    cand = E.load(replace=cands)
    ids = {c['id'] for c in cands}
    per = {}
    rescued, newerr, clause_gain = ([], [], collections.Counter())
    leaf_clause = collections.Counter()
    for ds, rid, q, g in rows():
        c = per.setdefault(ds, {'題數': 0, '原讀對': 0, '原讀錯': 0, '後讀對': 0, '後讀錯': 0, '多讀懂子句': 0, '救回': 0, '新錯': 0})
        c['題數'] += 1
        text = E.normalize(q)
        parts = E.split_clauses(text) if text.endswith('?') else []
        for i, p in enumerate(parts):
            kind = '問句' if i == len(parts) - 1 else '敘述'
            p = cand.lead.sub('', p.rstrip('?')).strip(' ,')
            if not base.matches(kind, p):
                hits = [lf['id'] for lf, _ in cand.matches(kind, p) if lf['id'] in ids]
                if hits:
                    c['多讀懂子句'] += 1
                    for h in hits:
                        leaf_clause[h] += 1
        r0 = E.tree_translate(q, base, allow_convert=True)
        v0 = E.value(r0['en'], base.lex) if r0 else None
        r1 = E.tree_translate(q, cand, allow_convert=True)
        v1 = E.value(r1['en'], cand.lex) if r1 else None
        ok0, bad0 = (bool(r0) and v0 == g, bool(r0) and v0 != g)
        ok1, bad1 = (bool(r1) and v1 == g, bool(r1) and v1 != g)
        c['原讀對'] += ok0
        c['原讀錯'] += bad0
        c['後讀對'] += ok1
        c['後讀錯'] += bad1
        if ok1 and (not ok0):
            c['救回'] += 1
            rescued.append({'集': ds, 'id': rid, 'q': q[:300], 'en': r1['en'], '答': str(g)})
        if bad1 and (not bad0):
            c['新錯'] += 1
            used = [u['葉子'] for u in E.trace(q, cand)['走過'] if u.get('葉子') in ids]
            newerr.append({'集': ds, 'id': rid, 'q': q[:300], 'en': r1['en'], '值': str(v1), '答': str(g), '用到候選葉': used})
    return (per, rescued, newerr, leaf_clause)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--不試跑', action='store_true')
    a = ap.parse_args()
    leaves, skipped = build_leaves()
    base = E.load()
    OUT_DIR.mkdir(exist_ok=True)
    for old in OUT_DIR.glob('*.json'):
        old.unlink()
    runnable = []
    summary = []
    for leaf, pos, mp in leaves:
        ok = leaf.pop('_可試跑')
        if ok:
            tr = E.load(replace=[leaf])
            good, bad, probs = validate(tr, leaf, pos)
            leaf['正例'] = good or [{'句': p['句']} for p in pos[:3]]
            leaf['反例'] = bad
            if probs:
                leaf['檢查'] = probs
            if good and len(bad) >= 2:
                runnable.append(leaf)
            else:
                ok = False
                leaf['檢查'] = probs + ['正例沒命中或反例不足 2 個 → 不試跑']
        else:
            leaf['正例'] = [{'句': p['句'], '資訊句': p.get('資訊句')} for p in pos[:3]]
            s0 = pos[0]['句'] if pos else ''
            leaf['反例'] = [x for x in [NUM_RX.sub('some', s0, count=1), re.sub('^\\S+', 'each of them', s0, count=1)] if x != s0]
            leaf['反例說明'] = '待建意思節點；反例照「改數→some、改人→each of them 應拒」先列'
        leaf['試跑'] = '可' if ok else '否'
        (OUT_DIR / f"{leaf['id']}.json").write_text(json.dumps(leaf, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        summary.append({'id': leaf['id'], '上層': leaf['上層'], '試跑': leaf['試跑'], '英文模板': leaf['來源']['英文模板'], '資訊句模板': leaf['來源']['資訊句模板'], '題數': leaf['來源']['題數']})
    res = {'說明': '讀法收割候選葉（不在正式 葉子/）。試跑＝engine.load(replace=候選) 在記憶體裡加葉，跟原樹逐題比。', '作者': 'Claude 子代理（讀法收割）', '建立': '2026-11-25', '候選葉': summary, '略過': skipped, '可試跑片數': len(runnable)}
    print('候選葉', len(summary), '可試跑', len(runnable), '略過', len(skipped))
    if not a.不試跑 and runnable:
        per, rescued, newerr, lc = trial(runnable)
        bad_ids = {i for e in newerr for i in e['用到候選葉']}
        res['試跑'] = {'各庫': per, '救回樣本': rescued[:40], '新錯': newerr, '候選葉多讀懂子句': dict(lc.most_common()), '新錯涉及候選葉': sorted(bad_ids)}
        if bad_ids:
            keep = [l for l in runnable if l['id'] not in bad_ids]
            per2, rescued2, newerr2, lc2 = trial(keep)
            res['試跑_去掉新錯葉'] = {'拿掉': sorted(bad_ids), '各庫': per2, '救回樣本': rescued2[:40], '新錯': newerr2}
        print(json.dumps(res['試跑']['各庫'], ensure_ascii=False))
        print('新錯涉及', sorted(bad_ids))
        if 'Bash' and res.get('試跑_去掉新錯葉'):
            print('去掉後', json.dumps(res['試跑_去掉新錯葉']['各庫'], ensure_ascii=False))
    (OUT_DIR / '_試跑結果.json').write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('寫入', OUT_DIR)
if __name__ == '__main__':
    main()
