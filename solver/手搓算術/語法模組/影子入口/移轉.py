# -*- coding: utf-8 -*-
import argparse, json, os, re, sys
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
GM_DIR = HERE.parent
DEFAULT_ENTRY = '__internal__/gsm8k-g1m3-wave67-20261125'
TIME_RANK = [('\\blast (?:week|month|year)\\b', -30), ('\\btwo days ago\\b|\\bthe day before yesterday\\b', -20), ('\\byesterday\\b', -10), ('\\bthis morning\\b|\\bearlier today\\b', 0), ('\\btoday\\b|\\bthis afternoon\\b', 1), ('\\btonight\\b|\\bthis evening\\b', 2), ('\\btomorrow\\b', 10)]

def load_gm():
    sys.path.insert(0, str(GM_DIR))
    import api
    return api

def load_entry(path):
    sys.dont_write_bytecode = True
    sys.path.insert(0, path)
    import pipeline
    return pipeline

def time_rank(sentence):
    s = sentence.lower()
    for rx, r in TIME_RANK:
        m = re.search(rx, s)
        if m:
            return (r, m.group(0))
    return None

def order_events(bound):
    tags = [time_rank(s) for _, s in bound]
    idx = list(range(len(bound)))
    if all((t is None for t in tags)):
        return (idx, None)
    if any((t is None for t in tags)):
        return (None, '只有部分事件有時間詞，先後不確定')
    for i in idx:
        for j in idx:
            if i < j and tags[i][0] == tags[j][0] and (tags[i][1] != tags[j][1]):
                return (None, f'「{tags[i][1]}」和「{tags[j][1]}」可能重疊，先後不確定')
    return (sorted(idx, key=lambda i: (tags[i][0], i)), None)

def sentences(q):
    return [x.strip() for x in 題文正規.切句(q) if x.strip()]

def chain_of(rel):
    facts = rel.get('facts') or []
    own = [f for f in facts if f.get('relation') == '擁有']
    chg = [f for f in facts if f.get('relation') == '變化']
    if len(own) != 1 or not chg or len(own) + len(chg) != len(facts):
        return None
    key = (own[0].get('subject'), own[0].get('item'))
    if any(((f.get('subject'), f.get('item')) != key for f in chg)):
        return None
    q = rel.get('query') or {}
    if (q.get('relation'), q.get('subject'), q.get('item')) != ('擁有', key[0], key[1]):
        return None
    return (own[0], chg)
IN_VERBS = '\\b(?:bought|buys|buy|received|receives|got|gets|found|finds|earned|earns|picked|picks|won|wins|made|makes|collected|collects|added|adds|gained|gains)\\b'
OUT_VERBS = '\\b(?:sold|sells|sell|gave|gives|give|lost|loses|ate|eats|used|uses|spent|spends|donated|donates|threw|throws|removed|removes|paid|pays)\\b'
HOLD_RX = '\\b(?:had|has|have|owned|owns|started with|starts with)\\b'

def bind_events(question, chg, own=None):
    sents = [s for s in sentences(question) if not s.endswith('?')]
    used = set()
    if own is not None:
        q0 = str(own['quantity'])
        holds = [i for i, s in enumerate(sents) if re.search(f'\\b{re.escape(q0)}\\b', s) and re.search(HOLD_RX, s.lower()) and (not re.search(IN_VERBS + '|' + OUT_VERBS, s.lower()))]
        if len(holds) != 1:
            return None
        used.add(holds[0])
    out = []
    for f in chg:
        verbs = IN_VERBS if f.get('direction') == '加' else OUT_VERBS
        cand = [i for i, s in enumerate(sents) if i not in used and re.search(f"\\b{re.escape(str(f['quantity']))}\\b", s) and re.search(verbs, s.lower())]
        if len(cand) != 1:
            return None
        used.add(cand[0])
        out.append((f, sents[cand[0]]))
    return out

def _q(x):
    s = str(x).strip()
    try:
        return (Fraction(s), s)
    except (ValueError, ZeroDivisionError):
        sys.path.insert(0, str(GM_DIR.parent / '規則樹'))
        import engine as T
        return (Fraction(T.value(s)), s)

def shadow(question, base, gm):
    try:
        return _shadow(question, base, gm)
    except Exception as e:
        return {'接手': False, '原因': f'影子內部例外：{type(e).__name__} {e}'[:200]}

def _shadow(question, base, gm):
    rel = (base or {}).get('relations') or {}
    if not isinstance(rel, dict):
        return {'接手': False, '原因': 'relations 不是單一關係表'}
    got = chain_of(rel)
    if not got:
        return {'接手': False, '原因': '不是單一持有者的擁有＋變化鏈'}
    own, chg = got
    bound = bind_events(question, chg, own)
    if not bound:
        return {'接手': False, '原因': '變化事件對不回原句'}
    order, why = order_events(bound)
    if order is None:
        return {'接手': False, '原因': why}
    owner, item = (str(own['subject']), str(own['item']))
    value, prefix = _q(own['quantity'])
    levels, steps = ([value], [])
    for t, i in enumerate(order):
        f, sent = bound[i]
        card = {'before': {'id': f's{t}', 'owner': owner, 'entity': item, 'time': t}, 'after': {'id': f's{t + 1}', 'owner': owner, 'entity': item, 'time': t + 1}, 'phase': 'completed', 'evidence': sent}
        card['recipient' if f.get('direction') == '加' else 'sender'] = owner
        try:
            qv, qp = _q(f['quantity'])
            r = gm.transfer.relate(card, {'before': value, 'quantity': qv}, 'after', prefixes={'before': prefix, 'quantity': qp})
        except gm.Refusal as e:
            return {'接手': True, 'kind': 'reject', '原因': str(e), '庫存': [str(v) for v in levels], '順序': [bound[j][1] for j in order]}
        value, prefix = (r['value'], r['prefix'])
        levels.append(value)
        steps.append({'句': sent, '方向': r.get('direction'), '前綴': prefix})
    return {'接手': True, 'kind': 'answer', 'en': prefix, 'value': str(value), '庫存': [str(v) for v in levels], '順序': [bound[j][1] for j in order], '步驟': steps}

def full(entry, out):
    gm, p = (load_gm(), load_entry(entry))
    import real_set_audit as R
    import evaluate as E
    sys.path.insert(0, str(GM_DIR.parent / '規則樹'))
    import engine as T
    bank = p.SHARED / '題集'
    sources = {'GSM8K-train': E.TRAIN, 'SVAMP': bank / 'SVAMP/SVAMP.json', 'ASDiv': bank / 'ASDiv/ASDiv.xml', 'MAWPS': bank / 'MAWPS/calc-mawps_original-splits.jsonl'}
    rep = {'入口': entry, '庫': {}}

    def val(en):
        try:
            return T.value(en)
        except Exception:
            return None
    for name, path in sources.items():
        st = {'題數': 0, '影子接手': 0, '結果相同': 0, '不同': 0, '救回': 0, '弄壞': 0, '兩邊都錯': 0, '差異': []}
        for cid, q, gold in R.rows(name, path):
            st['題數'] += 1
            try:
                base = p.translate(q, domain='gsm')
            except Exception:
                continue
            new = shadow(q, base, gm)
            if not new.get('接手'):
                continue
            st['影子接手'] += 1
            ov = val(base.get('en')) if base.get('en') else None
            nv = Fraction(new['value']) if new.get('kind') == 'answer' else None
            if ov == nv:
                st['結果相同'] += 1
                continue
            st['不同'] += 1
            oo, no = (ov is not None and ov == gold, nv is not None and nv == gold)
            tag = '救回' if no and (not oo) else '弄壞' if oo and (not no) else '兩邊都錯'
            st[tag] += 1
            st['差異'].append({'id': cid, 'q': q, 'gold': str(gold), '原版': base.get('en'), '原版值': str(ov), '影子': new.get('en') or new.get('kind'), '影子值': new.get('value'), '影子原因': new.get('原因'), '判定': tag})
        rep['庫'][name] = st
        print(f"{name}：{st['題數']} 題，影子接手 {st['影子接手']}，結果相同 {st['結果相同']}，不同 {st['不同']}（救回 {st['救回']}／弄壞 {st['弄壞']}／兩邊都錯 {st['兩邊都錯']}）", flush=True)
    open(out, 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1, default=str))

def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd')
    ap.add_argument('file', nargs='?')
    ap.add_argument('--入口', default=DEFAULT_ENTRY)
    ap.add_argument('--出', default=None)
    a = ap.parse_args(argv)
    if a.cmd == '全量':
        return full(a.入口, a.出 or str(HERE / '收據-移轉-四庫全量.json'))
    gm, p = (load_gm(), load_entry(a.入口))
    data = json.load(open(a.file, encoding='utf-8'))
    rows, ok_old, ok_new = ([], 0, 0)
    for c in data['cases']:
        base = p.translate(c['q'])
        new = shadow(c['q'], base, gm)
        exp = c.get('expected', {})
        old_kind = 'answer' if base and base.get('en') else 'reject'
        old_val = None
        if base and base.get('en'):
            try:
                old_val = str(gm.comparison._calc(gm.comparison._read_prefix(base['en']))) if hasattr(gm.comparison, '_read_prefix') else None
            except Exception:
                old_val = None
        new_kind = new.get('kind', old_kind) if new.get('接手') else old_kind
        new_val = new.get('value') if new.get('接手') else old_val

        def good(kind, val):
            return kind == exp.get('kind') and (kind == 'reject' or str(val) == str(exp.get('value')))
        go, gn = (good(old_kind, old_val), good(new_kind, new_val))
        lv_exp = (c.get('inventory_audit') or {}).get('levels')
        lv_ok = None if not lv_exp else [str(x) for x in lv_exp] == new.get('庫存')
        ok_old += go
        ok_new += gn and lv_ok is not False
        rows.append({'id': c['id'], 'q': c['q'], '預期': exp, '原版': {'en': base.get('en') if base else None, 'kind': old_kind, 'value': old_val}, '影子': new, '原版對': go, '影子對': gn, '逐步庫存對': lv_ok})
    rep = {'入口': a.入口, '題數': len(rows), '原版通過': ok_old, '影子通過（含逐步庫存）': ok_new, '逐題': rows}
    out = json.dumps(rep, ensure_ascii=False, indent=1)
    if a.出:
        open(a.出, 'w', encoding='utf-8').write(out)
    print(f'原版 {ok_old}／{len(rows)}；影子 {ok_new}／{len(rows)}')
    for r in rows:
        print(f"  {r['id']}：原版 {r['原版']['en']}（{('對' if r['原版對'] else '錯')}）→ 影子 {r['影子'].get('en') or r['影子'].get('kind')}｜庫存 {r['影子'].get('庫存')}（{('對' if r['影子對'] else '錯')}）")
if __name__ == '__main__':
    main(sys.argv[1:])
