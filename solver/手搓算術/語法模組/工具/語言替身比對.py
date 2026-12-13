# -*- coding: utf-8 -*-
import json
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
MOD = Path(__file__).resolve().parents[1]
if str(MOD) not in sys.path:
    sys.path.insert(0, str(MOD))
import 語言替身 as 替
資料 = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _試(f):
    try:
        return f()
    except Exception as e:
        return f'!{type(e).__name__}'

def _i(xs):
    return [x.i for x in xs]

def 字指紋(t, doc):
    head = t.head
    return (t.i, t.text, t.orth_, t.whitespace_, t.text_with_ws, t.idx, len(t), str(t), repr(t), t.lemma_, t.pos_, t.tag_, t.dep_, head.i, t.has_head(), t.ent_type_, t.ent_iob_, t.ent_iob, t.ent_kb_id_, t.ent_id_, t.norm_, t.lower_, t.shape_, t.prefix_, t.suffix_, t.lang_, str(t.morph), t.morph.to_dict(), list(t.morph), len(t.morph), t.morph.get('Number'), t.morph.get('VerbForm'), t.morph.get('Tense'), 'Number=Sing' in t.morph, tuple((getattr(t, n) for n in 替.旗名)), t.lex.orth_, t.lex.text, t.lex.is_stop, t.lex.like_num, t.lex.lower_, t.n_lefts, t.n_rights, t.left_edge.i, t.right_edge.i, _i(t.lefts), _i(t.rights), _i(t.children), _i(t.subtree), _i(t.ancestors), _i(t.conjuncts), _試(lambda: (t.sent.start, t.sent.end, t.sent.text)), t.is_sent_start, t.is_sent_end, t.sent_start, _試(lambda: t.nbor().i), _試(lambda: t.nbor(-1).i), head.is_ancestor(t), t.is_ancestor(head), t == head, t != head, t < head, t <= head, t > head, t >= head, t == None, t != None, doc[t.i] is t, doc[t.i] == t, t.head is t, head == doc[head.i])

def 段指紋(s):
    return (s.start, s.end, s.start_char, s.end_char, len(s), s.text, s.text_with_ws, repr(s), s.orth_, s.lemma_, s.label_, s.kb_id_, s.id_, _試(lambda: s.root.i), _試(lambda: (s.sent.start, s.sent.end)), _試(lambda: [(x.start, x.end) for x in s.sents]), [(e.start, e.end, e.label_) for e in s.ents], _試(lambda: [(c.start, c.end) for c in s.noun_chunks]), _試(lambda: _i(s.conjuncts)), _i(s.lefts), _i(s.rights), s.n_lefts, s.n_rights, _i(s.subtree), _i(s), _試(lambda: s[0].i), _試(lambda: s[-1].i), _試(lambda: (s[1:].start, s[1:].end)), _試(lambda: s.ent_id_), s == s, s != s)

def 文指紋(doc):
    n = len(doc)
    out = [n, doc.text, str(doc), doc.text_with_ws, doc.lang_, tuple((_試(lambda a=a: doc.has_annotation(a)) for a in ('DEP', 'TAG', 'POS', 'LEMMA', 'MORPH', 'SENT_START', 'ENT_IOB'))), tuple((_試(lambda a=a: doc.has_annotation(a, require_complete=True)) for a in ('DEP', 'SENT_START', 'ENT_IOB'))), [字指紋(t, doc) for t in doc], [段指紋(s) for s in doc.sents], _試(lambda: [段指紋(c) for c in doc.noun_chunks]), [段指紋(e) + (e.label_,) for e in doc.ents], _試(lambda: doc[-1].i), _試(lambda: doc[n].i), _試(lambda: doc[-2:].text), _試(lambda: doc[5:2].text), _試(lambda: doc[0:n:2].text)]
    for a in range(n):
        out.append(段指紋(doc[a:min(n, a + 3)]))
    for t in doc:
        L = len(t.text)
        for 對 in ('strict', 'contract', 'expand'):
            for s0, e0 in ((t.idx, t.idx + L), (t.idx + 1, t.idx + L + 2), (t.idx, t.idx + L + 1), (t.idx - 1, t.idx + L)):
                r = _試(lambda: doc.char_span(s0, e0, alignment_mode=對))
                out.append(r if isinstance(r, str) or r is None else (r.start, r.end, r.text))
    return out

def 主():
    import spacy
    from spacy.tokens import Doc
    前 = int(_參('--前', '0') or 0)
    批 = int(_參('--批', '200'))
    nlp = spacy.load('en_core_web_sm')
    題 = [json.loads(l)['question'] for l in open(資料, encoding='utf-8') if l.strip()]
    if 前:
        題 = 題[:前]
    計 = {'題': 0, '段': 0, '同': 0, '異A': 0, '異B': 0, '異題': 0, 'token': 0}
    異例 = []
    t0 = time.time()
    for b0 in range(0, len(題), 批):
        for qi in range(b0, min(len(題), b0 + 批)):
            q = 題[qi]
            整 = nlp(q)
            文們 = list(dict.fromkeys([q] + [s.text for s in 整.sents]))
            題異 = False
            for 文 in 文們:
                真 = 整 if 文 == q else nlp(文)
                真指 = 文指紋(真)
                純 = 替.轉純(真)
                A = 替.Doc(替.解純(替.壓純(純)))
                B純 = 替.轉純(Doc(nlp.vocab).from_bytes(真.to_bytes(exclude=['tensor'])))
                B = 替.Doc(替.解純(替.壓純(B純)))
                計['段'] += 1
                計['token'] += len(真)
                okA = 文指紋(A) == 真指
                okB = 文指紋(B) == 真指
                if okA and okB:
                    計['同'] += 1
                    continue
                題異 = True
                for 名, 替doc, ok in (('A', A, okA), ('B', B, okB)):
                    if ok:
                        continue
                    計['異' + 名] += 1
                    if len(異例) < 20:
                        fa, fb = (文指紋(替doc), 真指)
                        欄 = [k for k in range(max(len(fa), len(fb))) if k >= len(fa) or k >= len(fb) or fa[k] != fb[k]]
                        細 = ''
                        if 7 in 欄:
                            for x, y in zip(fa[7], fb[7]):
                                if x != y:
                                    細 = [j for j in range(len(x)) if x[j] != y[j]]
                                    break
                        異例.append({'題序': qi, '路': 名, '頂層欄': 欄[:10], 'token欄': 細})
            計['題'] += 1
            計['異題'] += 題異
        print(f"{time.strftime('%H:%M:%S')} 到第 {計['題']} 題 {time.time() - t0:.0f} 秒 {計}", flush=True)
    結 = {'計': 計, '異例': 異例, '秒': round(time.time() - t0)}
    print(json.dumps(結, ensure_ascii=False), flush=True)
    出 = _參('--出')
    if 出:
        Path(出).write_text(json.dumps(結, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    主()
