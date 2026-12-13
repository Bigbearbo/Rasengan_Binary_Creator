# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import concurrent.futures as cf
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import re
import sys
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / '規則樹'))
import 解析
import 程式腦
程式腦.engine_value('1')
import 讀題_LLM as R
import 補缺口
import 資訊句輸出 as O
import engine as E
import 混合入口_守門 as G
if str(HERE.parent) not in sys.path:
    sys.path.append(str(HERE.parent))
from 積木架構 import 主線 as 積木主線
if __name__ == '__main__' and sys.argv[1:2] == ['視窗GPT']:
    from contextlib import redirect_stdout
    with redirect_stdout(sys.stderr):
        積木主線.裝(程式腦)
else:
    積木主線.裝(程式腦)
WHO = 補缺口.WHO
RULE_VERSION = '規則樹 資訊句輸出.py（①替身）'

def _span(q, text, start=0):
    i = q.lower().find(text.lower().strip(), start)
    return None if i < 0 else [i, i + len(text.strip())]

def 規則接頭(pid, q):
    sents = R.sentences(q)
    qn = ' '.join(sents)
    spans, at = ([], 0)
    for s in sents:
        sp = _span(qn, s, at) or [at, at + len(s)]
        spans.append(sp)
        at = sp[1]
    norm = [E.normalize(s) for s in sents]
    rd = O.read(qn)
    objs = O.lower(rd['資訊句']) if rd['資訊句'] else []
    clauses = {}
    for o in objs:
        c = clauses.setdefault(o['句號'], {'原文': o['原文'], '物件': [], '未讀': []})
        (c['未讀'] if o['概念'] == '未讀' else c['物件']).append(o)
    q_clause = None
    if rd['拒答'] is None:
        q_clause = max(clauses) if clauses else None
    elif rd['子句']:
        pass
    owner, cur = ({}, 0)
    for k in sorted(clauses):
        t = clauses[k]['原文'].rstrip('?').strip()
        hit = next((i for i in range(cur, len(sents)) if t and t in norm[i]), None)
        if hit is None:
            tw = set(re.findall('[a-z]+', t))
            sc = [(len(tw & set(re.findall('[a-z]+', norm[i]))), -i) for i in range(cur, len(sents))]
            hit = -max(sc)[1] if sc else len(sents) - 1
        owner[k], cur = (hit, hit)
    rows = []
    for i, s in enumerate(sents):
        ks = [k for k in sorted(clauses) if owner[k] == i]
        info = [x for k in ks for x in 解析.render([{kk: v for kk, v in o.items() if not kk.startswith('_')} for o in clauses[k]['物件']], '英')]
        info = [re.sub('\\s*#\\d+\\s*$', '', x) for x in info]
        gaps = []
        for k in ks:
            for u in clauses[k]['未讀']:
                sp = _span(qn, u['原文'], spans[i][0]) or spans[i]
                gaps.append({'位置': sp, '缺的關係': str(u['參數'][1]), '原文': u['原文']})
        is_q = i == len(sents) - 1 and '?' in s
        if is_q and (q_clause is None or owner.get(q_clause) != i):
            st = '問句未讀'
            if rd['拒答'] and (not rd['拒答'].startswith(('沒有問句葉子', '問句'))):
                gaps.append({'位置': spans[i], '缺的關係': '規則整題拒讀：' + rd['拒答']})
        elif not ks:
            st = '未讀'
            gaps.append({'位置': spans[i], '缺的關係': '規則沒有子句' if not rd['拒答'] else '規則整題拒讀：' + rd['拒答']})
        elif gaps and info:
            st = '部分'
        elif gaps:
            st = '未讀'
        else:
            st = '讀懂'
        row = {'句號': i + 1, '原文': s, '位置': spans[i], '資訊句': info, '狀態': st}
        if gaps:
            row['缺口'] = gaps
        rows.append(row)
    return {'題號': pid, '原文': qn, '句': rows, '規則版本': RULE_VERSION}
PRON = 程式腦.PRON_ALL

def _toks(text):
    raw = re.findall("[A-Za-z][A-Za-z'\\-]*", text or '')
    out = set()
    for w in raw:
        w = re.sub("'s$", '', w)
        for p in re.split("[-']", w):
            if p:
                out.add(程式腦.word(p))
                out.add(p.lower())
    return out
GENERIC = set('total all both group class team family everyone everybody together combined sum whole rest remainder other others\nday days week weekday weekdays weekend month year hour minute morning afternoon evening night today tomorrow yesterday tonight\nmonday tuesday wednesday thursday friday saturday sunday first second third fourth fifth last next previous\nstart end now before after original new old each per shop store market'.split())
_BASIC = None

def _basic():
    global _BASIC
    if _BASIC is None:
        try:
            d = json.loads((HERE.parent / '知識庫' / '基礎詞.json').read_text(encoding='utf-8'))
            _BASIC = {k.lower() for k in d.get('詞', {})}
        except Exception:
            _BASIC = set()
    return _BASIC

def _common(w):
    b = _basic()
    return w in b or (w.endswith('ing') and (w[:-3] in b or w[:-3] + 'e' in b)) or (w.endswith('s') and w[:-1] in b)
BASE_SLOTS = {'比較倍': (1,), '比較差': (1,), '移轉': (1,)}

def 主體守門(o, sents):
    c, a = (o.get('概念'), o.get('參數', []))
    if c in ('比較倍', '比較差') and len(a) >= 2 and isinstance(a[0], str) and isinstance(a[1], str) and (程式腦.word(a[0]) == 程式腦.word(a[1])):
        return f'補句比較自己跟自己：{a[0]}'
    if c not in 程式腦.ROLE_SLOTS:
        return None
    n = o.get('句號')
    if not isinstance(n, int) or not 1 <= n <= len(sents):
        return '補句句號不明'
    whole = ' '.join(sents)
    here = _toks(sents[n - 1])
    prior = _toks(' '.join(sents[:n - 1]))
    alltoks = _toks(whole)
    people = 程式腦._role_names(whole)
    pron = bool({w.lower() for w in re.findall('[A-Za-z]+', sents[n - 1])} & PRON)
    elided = not 程式腦._role_names(sents[n - 1])
    for i in 程式腦.ROLE_SLOTS[c]:
        x = a[i] if i < len(a) else None
        if not isinstance(x, str) or x in 程式腦.NONE or x in ('外', '？', 'outside', '全部') or 程式腦.is_unknown(x) or (程式腦.num(x) is not None) or (not re.search('[A-Za-z]', x)):
            continue
        parts = [p for p in re.split('[\\s:_\\-\\d]+', x) if p]
        ws = {程式腦.word(p) for p in parts} | {p.lower() for p in parts}
        if ws & here or ((pron or elided) and ws & prior) or ws & GENERIC:
            continue
        if i in BASE_SLOTS.get(c, ()) and ws & prior:
            continue
        if not ws & alltoks and any((_common(w) for w in ws)):
            continue
        if ws & alltoks and (not ws & people):
            continue
        if ws & alltoks:
            return f'補句主體無出處：{x}（第 {n} 句講的不是這個人）'
        return f'補句主體無出處：{x}（全題原文都沒有）'
    return None

def _unread(text, why, n):
    return {'概念': '未讀', '參數': [text, why], '原文': text, '句號': n, '出處': '逐字', '來源': '規則'}

def 合併(j, fr):
    sents = [s['原文'] for s in j['句']]
    conf = 補缺口.parse_confirmed(j)
    objs = list(conf)
    left, guard = ([], [])
    for s in fr['句']:
        if s['狀態'] == '讀懂':
            continue
        n = s['句號']
        st = s.get('補狀態')
        fills, blocked = ([], False)
        for f in s.get('補句') or []:
            o = dict(f['物件'], 來源='DeepSeek', 句號=n)
            g = 主體守門(o, sents)
            if g:
                guard.append({'句號': n, '補句': f['資訊句'], '守門': g})
                blocked = True
                o = dict(R.unread(s['原文'], g, n), 來源='DeepSeek', 守門提及=sorted({程式腦.word(x) for x in o.get('參數', [])[:3] if isinstance(x, str) and 程式腦.word(x)}))
            fills.append(o)
        held = [dict(u, 來源='DeepSeek') for u in s.get('補擋下') or []]
        objs += fills + held
        if blocked:
            st = '補句主體守門擋下'
        resolved = st in ('補上', 'skip') and (not any((o['概念'] == '未讀' for o in fills)))
        if not resolved:
            for g in s.get('缺口') or []:
                t = g.get('原文') or j['原文'][g['位置'][0]:g['位置'][1]]
                if s['狀態'] != '問句未讀':
                    objs.append(_unread(t, f"缺口未補（{st}）：{g.get('缺的關係')}", n))
            left.append({'句號': n, '狀態': s['狀態'], '補狀態': st, '說明': s.get('補說明')})
    return (objs, guard, left)

def _src_note(objs, r):
    k = Counter((o.get('來源', '規則') for o in objs if o['概念'] not in ('未讀',)))
    ds = sorted({o['句號'] for o in objs if o.get('來源') == 'DeepSeek' and o['概念'] != '未讀'})
    return f"規則 {k.get('規則', 0)} 句＋DeepSeek 補 {k.get('DeepSeek', 0)} 句" + (f"（#{'、#'.join(map(str, ds))}）" if ds else '')

def 一讀(j, 變體='A', 呼叫=None):
    fr = 補缺口.補(j, 呼叫=呼叫, 變體=變體)
    objs, guard, left = 合併(j, fr)
    sents = [s['原文'] for s in j['句']]
    clean = [{k: v for k, v in o.items() if k != '來源'} for o in objs]
    try:
        r = 程式腦.solve(clean)
    except Exception as e:
        r = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': f'例外：{type(e).__name__}: {e}', '拒答類': '資料不足', '缺口': []}
    if r['status'] == 'ok':
        free = {Fraction(x) for x in r.get('免用字面') or []}
        miss = [x for x in R.unused_literals(sents, clean, r['prefix']) if abs(Fraction(x)) not in free]
        kept = [o for o in clean if not (free and R.literals(o) and ({abs(Fraction(x)) for x in R.literals(o)} <= free))]
        uf = None if miss else R.unused_fact(kept, r['value']) if R.ABLATE else None
        why = None
        cents = any((str(n).startswith('B13 預算扣支出再均分') for n in r.get('註記') or [])) and (Fraction(r['value']) * 100).denominator == 1
        unused = f"有字面數沒用到：{', '.join(map(str, miss[:3]))}" if miss else f'有資訊句沒用到：{uf}' if uf else None
        if unused and (not R.未用要拒(miss)):
            r = dict(r, 註記=list(r.get('註記') or []) + [R.未用註記(unused)])
            unused = None
        if unused:
            why = unused
        elif Fraction(r['value']).denominator != 1 and (not cents):
            why = f"非整數答案：{r['value']}"
        else:
            try:
                import 探索模式 as X
                g = X.語意守門(sents, clean)
                why = g[0] if g else None
            except Exception:
                why = None
        if why:
            r = dict(r, status='refused', value=None, prefix=None, 拒答原因=why, 拒答類=r.get('拒答類') or '守門')
    note = _src_note(objs, r)
    notes = list(r.get('註記') or []) if r['status'] == 'ok' else []
    bn = r.get('標註') if r['status'] == 'ok' else None
    return {'變體': 變體, 'status': r['status'], 'value': r.get('value'), 'prefix': r.get('prefix'), '拒答原因': r.get('拒答原因'), '拒答類': r.get('拒答類'), '缺口': r.get('缺口') or [], '標註': f"{r['value']}（{note}）" + (f'；{bn}' if bn else '') if r['status'] == 'ok' else None, '來源': note, '註記': notes, 'objs': clean, '資訊句': [{'句號': o['句號'], '來源': o.get('來源', '規則'), '行': 解析.render([{k: v for k, v in o.items() if k != '來源'}], '英')[0]} for o in objs], '補句守門': guard, '留下缺口': left, '補': fr['補'], '補狀態': {s['句號']: s.get('補狀態') for s in fr['句'] if s['狀態'] != '讀懂'}, **({'積木': r['積木'], '積木採用': 積木主線.採用名(r), '積木證書': 積木主線.證書(r)} if r.get('積木') else {})}

def 補齊(j):
    if j.get('句'):
        return j
    sents = R.sentences(j['原文'])
    rows, at = ([], 0)
    for i, s in enumerate(sents, 1):
        sp = _span(j['原文'], s, at) or [at, at + len(s)]
        at = sp[1]
        st = '問句未讀' if i == len(sents) and '?' in s else '未讀'
        rows.append({'句號': i, '原文': s, '位置': sp, '資訊句': [], '狀態': st, '缺口': [{'位置': sp, '缺的關係': '規則整題未讀：' + str(j.get('題界未定') or '沒有句子')}]})
    return {**j, '句': rows}

def 解(j, 呼叫=None, 變體=('A', 'B'), 放行=None, 未用資訊=None):
    if 未用資訊 is not None:
        tok = R._未用資訊.set(未用資訊)
        try:
            return 解(j, 呼叫, 變體, 放行)
        finally:
            R._未用資訊.reset(tok)
    '兩種提示各補一次，兩讀都 ok 且同值才作答（同 v5 正式的 0 錯答條件）；只給一個變體就單讀。\n    放行（Claude子代理（放寬放行）11-26，／13:18）：None＝讀題_LLM.放行預設（"收斂"）；"嚴"＝舊條件；\n    "中"＝一讀 ok、另一讀只因格式／有資訊句沒用到／有字面數沒用到而拒也收（final["放行"]＝"單讀放行"）；\n    "寬"＝一讀 ok、另一讀拒都收（"單讀放行(寬)"）；"收斂"＝中＋兩讀不一致時只有一讀過計算收斂就收那讀（"計算收斂"）。\n    早停同 讀題_LLM.要讀B。'
    j = 補齊(j)
    shadow_sn = None
    if 小網路影子:
        try:
            import 小網路補句
            shadow_sn = 小網路補句.影子(j)
        except Exception as e:
            shadow_sn = {'status': 'refused', '拒答原因': f'影子例外：{type(e).__name__}: {e}'}
    reads = []
    for v in 變體:
        if reads and (not R.要讀B(reads[-1], 放行)):
            break
        reads.append(一讀(j, v, 呼叫))

    def 定(reads):
        if len(reads) > 1 and (not R.要讀B(reads[0], 放行)):
            reads = reads[:1]
        oks = [x for x in reads if x['status'] == 'ok']
        use, tag, _ = R.放行裁定(reads[0], reads[1] if len(reads) > 1 else None, 放行) if len(變體) == 2 else (None, None, None)
        if use is not None and tag != '兩讀同值':
            other = reads[1] if use is reads[0] else reads[0]
            final = {'status': 'ok', 'value': use['value'], 'prefix': use['prefix'], '標註': use['標註'], '拒答原因': None, '註記': list(use.get('註記') or []), '放行': tag, '另一讀拒因': f"補讀{other['變體']}：{other['拒答原因']}" if other['status'] != 'ok' else f"補讀{other['變體']}：值 {other['value']} 沒過計算收斂：{'；'.join(other.get('收斂') or [])}"}
        elif len(oks) == len(變體) and len({Fraction(x['value']) for x in oks}) == 1:
            final = {'status': 'ok', 'value': oks[0]['value'], 'prefix': oks[0]['prefix'], '標註': oks[0]['標註'], '拒答原因': None, '註記': list(dict.fromkeys((n for x in oks for n in x.get('註記') or [])))}
        elif len(oks) == len(變體):
            final = {'status': 'refused', 'value': None, '拒答原因': '兩次補讀答值不一致', '註記': []}
        else:
            bad = next((x for x in reads if x['status'] != 'ok'))
            final = {'status': 'refused', 'value': None, '拒答原因': f"補讀{bad['變體']}：{bad['拒答原因']}", '拒答類': bad.get('拒答類'), '缺口': bad.get('缺口'), '註記': []}
        return final
    if 積木主線.合併器(程式腦):
        final, 註 = 積木主線.混合整題(reads, 定, 放行 or R.放行預設)
        if 註:
            final['積木整題'] = 註
    else:
        final = 定(reads)
    cost = sum((x['補'].get('花費') or 0 for x in reads))
    tin = sum((x['補'].get('token入') or 0 for x in reads))
    cost0 = sum((x['補'].get('原花費') or x['補'].get('花費') or 0 for x in reads))
    tin0 = sum((x['補'].get('原token入') or x['補'].get('token入') or 0 for x in reads))
    return {'題號': j.get('題號'), 'final': final, '讀': reads, '花費': cost, 'token入': tin, '原花費': cost0, '原token入': tin0, '全讀懂': all((s['狀態'] == '讀懂' for s in j['句'])), '小網路影子': shadow_sn}
小網路影子 = False
逐句多路強制 = None
逐句多路例外 = []
W109事件強制 = None

def _W109事件開():
    on = W109事件強制
    if on is None:
        on = 積木主線.開關.讀('W109事件_開', 0)
    return on is True or on == 1 or on == '1'
具名閱讀合計強制 = None

def _具名閱讀合計開():
    on = 具名閱讀合計強制
    if on is None:
        on = 積木主線.開關.讀('具名閱讀合計_開', 0)
    return on is True or on == 1 or on == '1'

def _逐句多路(q, 含拒答=False, *, 英文補讀=0):
    try:
        if str(HERE.parent) not in sys.path:
            sys.path.append(str(HERE.parent))
        import 逐句多路 as ML
        on = ML.開() if 逐句多路強制 is None else 逐句多路強制
        if not (on or 英文補讀) or not q:
            return None
        r = ML.讀(q, 英文補讀=英文補讀) if 英文補讀 else ML.讀(q)
    except Exception as e:
        逐句多路例外.append(f'{type(e).__name__}: {e}')
        return None
    return r if 含拒答 or r['status'] == 'ok' else None

def _規則先答_正規化(q, 規則根=None):
    try:
        if str(HERE.parent) not in sys.path:
            sys.path.append(str(HERE.parent))
        import 逐句多路 as ML
        if not q or not ML.說法正規化開():
            return None
        q2, lg = ML.P.說法正規化(q)
        if not lg:
            return None
        rf = G.規則先答(q2, 規則根)
    except Exception as e:
        逐句多路例外.append(f'說法正規化 {type(e).__name__}: {e}')
        return None
    return {**rf, '說法正規化': {'改寫': q2, '記錄': [x[0] for x in lg]}} if rf and rf['通過'] else None

def 入口(j, 題目=None, 呼叫=None, 變體=('A', 'B'), 規則先答=True, 規則根=None, 放行=None, 未用資訊=None, *, 視窗GPT=None):
    英文補讀 = 0
    if 視窗GPT is not None:
        if 視窗GPT in ('共同目標', 'RPG課程'):
            from 視窗GPT接線.入口接線 import 執行
            return 執行(視窗GPT, j, 程式腦)
        if 視窗GPT not in ('英文影子', '英文試接'):
            raise ValueError(f'未知的視窗 GPT 入口：{視窗GPT}')
        英文補讀 = 1 if 視窗GPT == '英文影子' else 2
    if 未用資訊 is not None:
        tok = R._未用資訊.set(未用資訊)
        try:
            return 入口(j, 題目, 呼叫, 變體, 規則先答, 規則根, 放行, 視窗GPT=視窗GPT)
        finally:
            R._未用資訊.reset(tok)
    '#335 接線（Claude子代理，11-26；接點照電腦Codex replay_current_shadow.py:64-66）：\n      ① W103 規則先答：來源證書 closed_source 且計畫算出值 → 直接作答，不叫 DeepSeek（路由「規則先答」）；\n      ② 未過 → 原混合流程 解()；\n      ③ 混合已作答 → 現金基準守門（分率基準沒綁、投資倍數與本金不明）擋下就拒答，缺口保留原文跨度。\n    題目＝原題（給規則先答與守門算跨度用；沒給就用接頭原文）。'
    q = 題目 or j.get('原文') or ''
    with 積木主線.暫停():
        rf = G.規則先答(q, 規則根) if 規則先答 else None
    if rf and rf['通過']:
        v = rf['value']
        return {'題號': j.get('題號'), '路由': '規則先答', '規則先答': rf, '現金守門': None, '讀': [], 'final': {'status': 'ok', 'value': v, 'prefix': None, '拒答原因': None, '標註': f"{v}（{rf.get('規則版本', '規則')} 規則先答：事實與所求全對上原文跨度）", '註記': []}, '花費': 0, 'token入': 0, '原花費': 0, '原token入': 0, '全讀懂': None}
    with 積木主線.暫停():
        逐句選項 = {'英文補讀': 英文補讀} if 英文補讀 else {}
        逐句 = _逐句多路(q, 含拒答=True, **逐句選項) if 規則先答 else None
        ml = 逐句 if 逐句 and 逐句['status'] == 'ok' else None
        rf2 = _規則先答_正規化(q, 規則根) if ml is None and 規則先答 else None
        if ml is None and rf2 is None and 逐句 and _W109事件開():
            if 規則根 is None or Path(規則根).resolve() == G.預設規則根.resolve():
                try:
                    from 混合入口_W109事件 import 讀 as 讀分送
                    ml = 讀分送(q, 逐句.get('原子', []), 規則根)
                except Exception as e:
                    逐句多路例外.append(f'W109事件 {type(e).__name__}: {e}')
        if ml is None and rf2 is None and 逐句 and _具名閱讀合計開():
            if 規則根 is None or Path(規則根).resolve() == G.預設規則根.resolve():
                try:
                    from 混合入口_具名閱讀合計 import 讀 as 讀閱讀合計
                    if (閱讀 := 讀閱讀合計(q)) is not None:
                        ml = {'status': 'ok', 'value': 閱讀['value'], 'lines': 閱讀['lines'], '具名閱讀合計': 閱讀}
                except Exception as e:
                    逐句多路例外.append(f'具名閱讀合計 {type(e).__name__}: {e}')
    if rf2 is not None:
        rf = rf2
        v = rf['value']
        return {'題號': j.get('題號'), '路由': '規則先答（說法正規化）', '規則先答': rf, '現金守門': None, '讀': [], 'final': {'status': 'ok', 'value': v, 'prefix': None, '拒答原因': None, '標註': f"{v}（{rf.get('規則版本', '規則')} 規則先答，讀正規化後的說法）", '註記': []}, '花費': 0, 'token入': 0, '原花費': 0, '原token入': 0, '全讀懂': None}
    if ml is not None:
        if ml.get('W109事件'):
            路由, 方法 = ('W109事件', 'W109 具名分送：原文證據與帳本一致')
        elif ml.get('具名閱讀合計'):
            路由, 方法 = ('具名閱讀合計', '暫解：具名閱讀合計，原文比例與比較差已綁定')
        else:
            路由, 方法 = ('逐句多路', '逐句多路：每句卡／構式／W109 一路讀出或一致')
        h = {'題號': j.get('題號'), '路由': 路由, '規則先答': rf, '現金守門': None, '讀': [], '逐句多路': ml, 'final': {'status': 'ok', 'value': ml['value'], 'prefix': None, '拒答原因': None, '標註': f"{ml['value']}（{方法}）" + ''.join((f'；{x}' for x in ml.get('註記', []) if x.startswith('多義'))), '註記': list(ml.get('註記', []))}, '花費': 0, 'token入': 0, '原花費': 0, '原token入': 0, '全讀懂': None}
        if (c := G.現金基準守門(q)):
            h['現金守門'], h['路由'] = (c, 路由 + '＋現金守門擋下')
            h['final'] = {'status': 'refused', 'value': None, 'prefix': None, '守門前值': ml['value'], '拒答原因': f"現金基準守門：{c['守門']}（{'、'.join(c['原文'])}）", '拒答類': '守門', '註記': [], '缺口': [{'位置': sp, '原文': t, '缺的關係': c['守門']} for sp, t in zip(c['跨度'], c['原文'])]}
        return h
    h = 解(j, 呼叫=呼叫, 變體=變體, **{'放行': 放行} if 放行 else {})
    h['規則先答'], h['路由'], h['現金守門'] = (rf, '混合', None)
    if 英文補讀 and 逐句 is not None:
        h['逐句多路'] = 逐句
    if h['final']['status'] == 'ok' and (c := G.現金基準守門(q)):
        h['現金守門'] = c
        h['路由'] = '混合＋現金守門擋下'
        h['final'] = {'status': 'refused', 'value': None, 'prefix': None, '守門前值': h['final']['value'], '拒答原因': f"現金基準守門：{c['守門']}（{'、'.join(c['原文'])}）", '拒答類': '守門', '註記': [], '缺口': [{'位置': sp, '原文': t, '缺的關係': c['守門']} for sp, t in zip(c['跨度'], c['原文'])]}
    return h
V5_FORMAL = HERE / '探索模式全量_正式_W70前1000_v5_B10語意守門_20261126.json'
OUT = HERE / '混合讀題_影子_W70前1000_20261126.json'

def 純規則(q):
    try:
        r = O.solve(q)
    except Exception as e:
        return {'status': 'refused', 'value': None, '拒答原因': f'例外 {type(e).__name__}'}
    return {'status': 'ok' if r.get('value') is not None and (not r.get('拒答')) else 'refused', 'value': r.get('value'), '拒答原因': r.get('拒答')}
CODEX_READER = Path('__internal__/hybrid-reader')

def codex接頭(pid, q):
    if str(CODEX_READER) not in sys.path:
        sys.path.insert(0, str(CODEX_READER))
    import reader
    return reader.packet(q, pid)

def 純規則_接頭(j):
    x = 一讀(補齊(j), 'A', 呼叫=lambda s, u: '')
    return {'status': x['status'], 'value': x['value'], '拒答原因': x['拒答原因']}

def shadow(n, cap, workers, rule='替身'):
    import v5全量 as V
    import 探索模式 as X
    probs = {json.loads(x)['id']: json.loads(x)['question'] for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()}
    v5 = {t['id']: t for t in json.loads(V5_FORMAL.read_text(encoding='utf-8'))['題']}
    ids = sorted((i for i in V.front1000() if i not in R.V5_EXAMPLE_IDS and i in v5), key=lambda i: int(i.split('-')[1]))[:n]
    print(f'{len(ids)} 題', flush=True)
    out, spent = ({}, [0.0])
    stop = [False]
    packets = {}
    if rule == 'codex':
        t0 = time.time()
        for k, i in enumerate(ids, 1):
            try:
                packets[i] = codex接頭(i, probs[i])
            except Exception as e:
                packets[i] = None
                print(f'codex接頭失敗 {i}: {type(e).__name__} {e}', flush=True)
            if k % 100 == 0:
                print(f'接頭 {k}/{len(ids)} {time.time() - t0:.0f}s', flush=True)

    def one(i):
        if stop[0]:
            return (i, None)
        q = probs[i]
        j = packets.get(i) if rule == 'codex' else 規則接頭(i, q)
        if j is None:
            return (i, None)
        h = 入口(j, 題目=q)
        spent[0] += h['花費']
        if spent[0] >= cap:
            stop[0] = True
        return (i, {'規則': 純規則_接頭(j) if rule == 'codex' else 純規則(q), '混合': h, '接頭': j})
    t0 = time.time()
    with cf.ThreadPoolExecutor(min(workers, 4)) as ex:
        for k, (i, r) in enumerate(ex.map(one, ids), 1):
            if r is not None:
                out[i] = r
            if k % 50 == 0:
                print(f'{k}/{len(ids)} 花 ${spent[0]:.4f} {time.time() - t0:.0f}s', flush=True)
    gold = X.load_gold()

    def jd(st, v, g):
        if st != 'ok':
            return '拒'
        try:
            return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
        except Exception:
            return '錯'
    rows = {}
    for i, r in out.items():
        h = r['混合']
        rows[i] = {'純規則': jd(r['規則']['status'], r['規則']['value'], gold[i]), 'DeepSeek整題': jd(v5[i]['final']['status'], v5[i]['final'].get('value'), gold[i]), '規則＋補句': jd(h['final']['status'], h['final'].get('value'), gold[i]), '混合值': h['final'].get('value'), '混合標註': h['final'].get('標註'), 'gold': gold[i], '狀態數': dict(Counter((s['狀態'] for s in r['接頭']['句'])))}
    S = {'題數': len(rows), '①': rule, '說明': 'W70 未解開發題前 1,000 新題扣 v5 例子 8 題（992）；①用規則樹 資訊句輸出.py 替身；DeepSeek 整題＝v5 正式（A、B 兩讀＋B10＋語意守門）快取結果；規則＋補句＝本檔 解()（A、B 兩補讀）。', '停在上限': stop[0]}
    for k in ('純規則', 'DeepSeek整題', '規則＋補句'):
        c = Counter((rows[i][k] for i in rows))
        S[k] = {'對': c['對'], '錯': c['錯'], '拒': c['拒']}
    S['花費'] = {'DeepSeek整題_原花費美元': round(sum((v5[i].get('cost', 0) for i in rows)), 4), 'DeepSeek整題_token入': sum((v5[i].get('token入', 0) for i in rows)), '規則＋補句_本輪實花美元': round(sum((out[i]['混合']['花費'] for i in rows)), 4), '規則＋補句_原花費美元': round(sum((out[i]['混合']['原花費'] for i in rows)), 4), '規則＋補句_token入': sum((out[i]['混合']['原token入'] for i in rows)), '純規則': 0}
    S['接頭狀態（句）'] = dict(sum((Counter(rows[i]['狀態數']) for i in rows), Counter()))
    S['接頭題型'] = dict(Counter(('全讀懂' if out[i]['混合']['全讀懂'] else '有讀到' if rows[i]['狀態數'].get('讀懂', 0) + rows[i]['狀態數'].get('部分', 0) else '全沒讀' for i in rows)))
    S['錯題'] = {k: [i for i in rows if rows[i][k] == '錯'] for k in ('純規則', 'DeepSeek整題', '規則＋補句')}
    S['交叉'] = dict(Counter((f"{rows[i]['DeepSeek整題']}→{rows[i]['規則＋補句']}" for i in rows)))
    S['補句守門擋下'] = sum((len(x['補句守門']) for i in out for x in out[i]['混合']['讀']))
    S['拒答原因前10'] = Counter((re.split('[：:（(「]', re.sub('^補讀[AB]：', '', str(out[i]['混合']['final'].get('拒答原因'))))[0][:24] for i in rows if rows[i]['規則＋補句'] == '拒')).most_common(10)
    out_path = OUT if rule == '替身' else HERE / '混合讀題_影子_W70前1000_Codex規則W99_20261126.json'
    out_path.write_text(json.dumps({'統計': S, '題': {i: {**rows[i], '混合': out[i]['混合'], '接頭': out[i]['接頭'], '純規則結果': out[i]['規則']} for i in rows}}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(S, ensure_ascii=False, indent=1, default=str))
    return S

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('一題')
    p.add_argument('q')
    p.add_argument('--英文補讀', choices=('英文影子', '英文試接'))
    p = sub.add_parser('視窗GPT')
    p.add_argument('能力', choices=('共同目標', 'RPG課程'))
    p.add_argument('輸入', type=Path, help='結構化 JSON 檔')
    p = sub.add_parser('影子')
    p.add_argument('--n', type=int, default=992)
    p.add_argument('--上限', type=float, default=0.5)
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--規則', choices=['替身', 'codex'], default='替身')
    a = ap.parse_args()
    if a.cmd == '一題':
        j = 規則接頭('一題', a.q)
        print(json.dumps(j, ensure_ascii=False, indent=1))
        h = 入口(j, 題目=a.q, 視窗GPT=a.英文補讀) if a.英文補讀 else 解(j)
        for x in h['讀']:
            print(x['變體'], x['status'], x['value'], x['拒答原因'], x['來源'])
            for ln in x['資訊句']:
                print('   ', ln['來源'], ln['行'])
        if a.英文補讀 and '逐句多路' in h:
            print(json.dumps(h['逐句多路'], ensure_ascii=False))
        print(h['final'])
    elif a.cmd == '視窗GPT':
        req = json.loads(a.輸入.read_text(encoding='utf-8'))
        print(json.dumps(入口(req, 視窗GPT=a.能力), ensure_ascii=False))
    else:
        shadow(a.n, a.上限, a.workers, a.規則)
if __name__ == '__main__':
    main()
