# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter, OrderedDict
import json
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
APP = Path('__internal__/視窗AI(APP)用')
KB = HERE.parent / '知識庫' / '換算.json'
WHO = 'Claude子代理（混合讀題）'
DEFAULT_IN = HERE / '混合讀題_影子_W70前1000_20261126.json'
GUARD_WORDS = ('數字無出處', '角色無出處', '引用的角色無出處', '補句主體無出處', '數字與單位不符', '純字面運算', '格式', 'skip 但句中有數', 'LLM 漏寫', '時間邊界', '速率分母')
NUM_PAIR = re.compile('(\\$)?(\\d[\\d,]*(?:\\.\\d+)?)(\\s*%| percent)?(?:[\\s-]+(?:of\\s+)?([A-Za-z]+))?')

def _norm(t):
    t = re.sub('\\d[\\d,./]*', 'N', str(t))
    t = re.sub('[\\"\'“”]', '', t)
    return re.sub('\\s+', ' ', t).strip()[:60]

def classify(g, why):
    w = str(g.get('缺什麼') or '')
    if w.startswith('缺知識'):
        m = re.match('缺知識：([A-Za-z][A-Za-z \\-]*?)(?: 換算| 的語境| 是一組| 查不到|→|（|：|$)', w)
        return ('缺知識', '缺知識：' + (m.group(1) if m else _norm(w[4:])))
    if w.startswith('缺綁定'):
        m = re.search('提到 (\\S+)|有 .+?(?:每|單價|換算)', w)
        return ('缺綁定', '缺綁定：' + _norm(re.sub('句#\\d+ ?', '', w[4:]))[:40])
    if w.startswith('條件矛盾'):
        return ('條件矛盾', '條件矛盾')
    if w.startswith('守門'):
        return ('守門', _norm(w)[:30])
    if w.startswith(('缺結構', '解題器不支援')):
        return ('缺組合', _norm(w)[:50])
    if w.startswith(('句型未支援', '出處守門')):
        r = w.split('：', 1)[1] if '：' in w else w
        if r.startswith('缺口未補'):
            return (None, None)
        if any((r.startswith(x) for x in GUARD_WORDS)) or w.startswith('出處守門'):
            return ('守門', '守門：' + re.split('[：:（(]', r)[0])
        return ('缺組合', '讀不出的關係：' + _norm(r)[:40])
    if w.startswith(('資料不足', '缺 ')):
        return ('資料不足', '資料不足：' + _norm(re.sub('（.*', '', re.sub('^資料不足：', '', w)))[:30])
    return ('資料不足', _norm(w)[:30])

def gaps_of(t):
    reads = t['混合']['讀']
    bad = [x for x in reads if x['status'] != 'ok']
    if not bad:
        return None
    x = bad[0]
    return (x, x.get('缺口') or [], x.get('拒答原因') or '')

def collect(T):
    keys = OrderedDict()
    for pid, t in T.items():
        if t['混合']['final']['status'] == 'ok':
            continue
        got = gaps_of(t)
        if not got:
            continue
        x, gaps, why = got
        ks = OrderedDict()
        for g in gaps:
            c, k = classify(g, why)
            if c:
                ks.setdefault((c, k), g)
        if not ks:
            for g in gaps:
                m = re.search('缺口未補（(.+?)）：(.*)', str(g.get('缺什麼') or ''))
                if m:
                    ks.setdefault(('缺組合', f'補句沒補出（{m.group(1)}）'), g)
        if not ks:
            k = '答案守門：' + re.split('[：:]', why)[0]
            ks['守門', k] = {'句號': None, '原文': None, '缺什麼': why}
        for (c, k), g in ks.items():
            e = keys.setdefault(k, {'類': c, '鍵': k, '只差這一個': 0, '出現題數': 0, '例': []})
            e['出現題數'] += 1
            e['只差這一個'] += len(ks) == 1
            if len(e['例']) < 5:
                e['例'].append({'題號': pid, '句號': g.get('句號'), '原文': g.get('原文'), '缺什麼': g.get('缺什麼'), '只差這一個': len(ks) == 1, '讀': x['變體'], '該句資訊句': [ln['行'] for ln in x['資訊句'] if ln['句號'] == g.get('句號')][:4]})
    rank = sorted(keys.values(), key=lambda e: (-e['只差這一個'], -e['出現題數'], e['鍵']))
    return rank

def _facts(src, lines):
    out = {}
    for k, m in enumerate(NUM_PAIR.finditer(src or ''), 1):
        tok = m.group(0).strip()
        val = m.group(2).replace(',', '')
        unit = 'dollar' if m.group(1) else 'percent' if m.group(3) else (m.group(4) or '').lower() or None
        role = None
        for ln in lines:
            mm = re.match('\\s*([a-z]+)\\((.*)\\)\\.', ln.split(' "')[0])
            if mm and re.search(f'(?<![\\d.]){re.escape(val)}(?![\\d.])', mm.group(2)):
                role = f'{mm.group(1)}.arg'
                break
        out[f'n{k}'] = {'source': src, 'token': tok, 'value': val, 'role': role or '待建造助手判定', 'unit': unit or '待判定'}
    return out

def contracts(rank, date, top):
    C = []
    for e in [x for x in rank if x['類'] == '缺組合'][:top]:
        cid = f'auto_gap_{date}_{len(C) + 1:02d}'
        ex = e['例']
        C.append({'id': cid, 'name': cid, 'adapter': 'source_bound_semantic_frame', 'strict_gap': None, 'meaning': f"自動候選（未人工檢查）：{e['鍵']}。DeepSeek 補句或規則樹讀不出、程式腦沒有對應概念／式子；只差這一個的題 {e['只差這一個']}、出現 {e['出現題數']} 題。請建造助手判斷是真缺組合還是改寫可繞過。", 'target': 'qty', 'params': {}, 'required_slots': [], 'constraints': {'source_bound': '每個數值槽都要是原文子字串（admission.bind：source in question、token in source）', 'role_required': True, 'scope': '同一題、同一時點；跨句引用要帶句號'}, 'ops': ['add', 'sub', 'mul', 'div'], 'max_nodes': 7, 'premises': ['數字出處、單位綁定、角色出處三道守門照舊（程式腦 B4／B10＋混合入口補句主體守門）'], 'preserve_source_slots': ['原文', '句號', '位置'], 'admission_cases': [{'source': x['題號'], 'question_sentence': x['原文'], '句號': x['句號'], 'reader_lines': x['該句資訊句'], '缺什麼': x['缺什麼'], 'facts': _facts(x['原文'], x['該句資訊句'])} for x in ex], '排序': {'只差這一個': e['只差這一個'], '出現題數': e['出現題數']}})
    doc = {'version': 1, '作者': f'{WHO}，{date}，#334 缺口推薦器 v1／#335', '說明': '缺口推薦器自動產生：程式腦拒答類＝缺結構（含讀不出的關係）的缺口，依「只差這一個就能解」排序。格式沿用 CONTRACTS_v4缺組合（id/name/adapter/meaning/params/required_slots/constraints/ops/max_nodes），另加 admission_cases：admission.py 要的語義框架 facts（source／token／value／role／unit）。params／required_slots 留空，請建造助手依例子決定；不含標準答案。', '來源': '混合讀題影子對照（W70 未解開發題前 1,000 新題，GSM8K train；test 與盲測不讀）', 'contracts': C}
    p = APP / f'CONTRACTS_自動_缺組合_{date}.json'
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    return (p, len(C))

def knowledge(rank, date, write):
    d = json.loads(KB.read_text(encoding='utf-8'))
    have = {w.lower() for e in d['換算'] for w in e.get('詞', [])}
    nid = max((e.get('id', 0) for e in d['換算'])) + 1
    added = []
    for e in [x for x in rank if x['類'] == '缺知識']:
        w = e['鍵'].split('：', 1)[1].split('→')[0].strip()
        if not w or w.lower() in have or len(w) > 30:
            continue
        g = e['例'][0]
        m = re.search('知識庫：(.+?)）', g.get('缺什麼') or '')
        rec = {'id': nid, '詞': [w], '語境': '待驗證', '換算': None, '線索': [], '反線索': [], '來源': f"缺口推薦器 v1 自動加（{WHO} {date}）：{e['出現題數']} 題拒答缺知識，例 {g['題號']}「{g.get('原文')}」", '已在單位表': False, '狀態': '未驗證', '候選內容': m.group(1) if m else None}
        added.append(rec)
        have.add(w.lower())
        nid += 1
    if write and added:
        d['換算'] += added
        KB.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    return added

def bindings(rank, date):
    rows = [{'鍵': e['鍵'], '只差這一個': e['只差這一個'], '出現題數': e['出現題數'], '讀法候選': [{'題號': x['題號'], '句號': x['句號'], '原文': x['原文'], '缺什麼': x['缺什麼'], '讀到的': x['該句資訊句']} for x in e['例']]} for e in rank if e['類'] == '缺綁定']
    p = HERE / f'缺綁定_讀法候選_{date}.json'
    p.write_text(json.dumps({'作者': WHO, '說明': '程式腦拒答「缺綁定」：句子讀到了，但量沒接到所求。給讀題提示／規則葉改讀法用。', '清單': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    return (p, len(rows))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('輸入', nargs='?', default=str(DEFAULT_IN))
    ap.add_argument('--日期', default='20261126')
    ap.add_argument('--前', type=int, default=30)
    ap.add_argument('--不寫知識庫', action='store_true')
    a = ap.parse_args()
    T = json.loads(Path(a.輸入).read_text(encoding='utf-8'))['題']
    rank = collect(T)
    cp, nc = contracts(rank, a.日期, a.前)
    kb = knowledge(rank, a.日期, not a.不寫知識庫)
    bp, nb = bindings(rank, a.日期)
    S = {'拒答題': sum((1 for t in T.values() if t['混合']['final']['status'] != 'ok')), '缺口種類': len(rank), '依類': dict(Counter((e['類'] for e in rank))), '前10': [{k: e[k] for k in ('類', '鍵', '只差這一個', '出現題數')} for e in rank[:10]], '前5_缺組合': [{k: e[k] for k in ('鍵', '只差這一個', '出現題數')} for e in rank if e['類'] == '缺組合'][:5], '轉建造助手': {'檔': str(cp), '條數': nc}, '知識庫新加（未驗證）': [r['詞'][0] for r in kb], '缺綁定讀法候選': {'檔': str(bp), '條數': nb}, '知識庫線索候選': [{'詞': e['鍵'].split('：', 1)[1], '題數': e['出現題數'], '例句': [x['原文'] for x in e['例'][:3]], '說明': e['例'][0]['缺什麼']} for e in rank if e['類'] == '缺知識' and '語境' in (e['例'][0]['缺什麼'] or '')]}
    out = HERE / f'缺口推薦_{a.日期}.json'
    out.write_text(json.dumps({'統計': S, '排序': rank}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(S, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
