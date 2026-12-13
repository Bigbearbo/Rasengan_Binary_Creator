# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))
sys.path.insert(0, str(HERE))
import 校正卡 as K
FILL = PARENT / '填表讀題'
FB = PARENT / '讀法修補' / '回饋修正'
CODEX_CARDS = Path('__internal__/POS20-REVIEWED-CARDS.json')
CODEX_FIVE = Path('__internal__/FIVE-CASE-TRACE.json')

def _原版本(P, lines):
    import 讀法修補 as M
    want = [(int(a), K.正規(b)) for a, b in lines]
    for s, d in P['源'].items():
        for v in ('A', 'B'):
            x = d.get(v)
            if x and x.get('rows') and ([(a, K.正規(b)) for a, b in M.從rows(x['rows'])] == want):
                return f'{s}/{v}'
    return None

def _重現(pid, sents, lines):
    e, _, fix = K.評(sents, lines)
    return {'程式腦': e.get('value'), 'status': e['status'], '判': K.判(pid, e), '用了修補': (fix or {}).get('動作')}

def _變形統計(items):
    c = Counter((x for x in items))
    return {k: c.get(k, 0) for k in ('對', '錯', '拒', '換不出')}

def 收_352():
    import 填表讀題 as T
    PR = K._pr()
    side = json.loads(T.SIDE.read_text(encoding='utf-8'))
    cache = json.loads((FILL / '第2輪_初始快取.json').read_text(encoding='utf-8'))
    T.數字表v2 = True
    T._TAB.clear()
    var = defaultdict(list)
    for k, r in cache.items():
        if side['題'][k]['批'] == '變形':
            var[side['題'][k].get('原題') or k.rsplit('-v', 1)[0]].append(r.get('判'))
    n = Counter()
    for k, r in cache.items():
        info = side['題'][k]
        if info['批'] == '變形' or r.get('判') != '對' or (not K._可用(k)):
            continue
        P = PR[k]
        r2 = T.跑(T.出表(info['q']), T.解析表(r['回覆']), 覆蓋線=False)
        same = [tuple(x) for x in r2.get('lines') or []] == [tuple(x) for x in r['lines']]
        new = [(int(a), b) for a, b in r['lines']]
        old = [(int(a), b) for a, b in info['lines']]
        rep = _重現(k, P['句'], new)
        if rep['判'] != '對':
            n['重現不對（不收）'] += 1
            continue
        src = _原版本(P, old) or ('Qwen(ZeroGPU)/A' if info['批'] == 'B' else '?')
        vs = _變形統計(var.get(k, []))
        st = '已驗' if K.變形判定(vs) else '候選'
        ev = {'實驗': '#352 填表第2輪（新編譯器＋v2 數字表；同一份視窗GPT 首輪回覆重編）', '檔': '資訊句/填表讀題/第2輪_初始快取.json', '重編一致': same, '重現': rep, '凍結後判對': True, '變形': vs | {'來源': '#352 變形批（填表讀）' if var.get(k) else '未做'}}
        K.登記卡(k, old, new, src, ev, '視窗GPT 填表＋Claude子代理（#352 填表讀題）', st, 來源='#352填表')
        n[st] += 1
    return (dict(n), var)

def _350_一份(det_name, res_section, 變形題, 實驗, 誰):
    PR = K._pr()
    res = json.loads((FB / 'result.json').read_text(encoding='utf-8'))
    det = json.loads((FB / det_name).read_text(encoding='utf-8'))
    sec = res if res_section is None else res[res_section]
    vmap = defaultdict(list)
    for x in 變形題:
        if str(x.get('型', '')).startswith('變形'):
            vmap[x['題號']].append(x['判'])
    n = Counter()
    for b, v in sec['批'].items():
        ids = v.get('變化題號', {}).get('拒→對') or []
        if not ids:
            ids = (v.get('救_只Nemotron') or []) + (v.get('救_兩者') or [])
        for p in ids:
            if not K._可用(p):
                continue
            hist = det.get(f'{b}|{p}') or []
            if isinstance(hist, dict):
                g0 = (_GLM_DET.get(f'{b}|{p}') or [None])[0]
                hist = [g0, hist] if g0 else []
            h = next((x for x in reversed(hist) if x.get('status') == 'ok'), None)
            if not h or h['回合'] == 0 or (not h.get('lines')):
                n['沒有可用的改後卡'] += 1
                continue
            P = PR[p]
            old = [(int(a), x) for a, x in hist[0]['lines']]
            new = [(int(a), x) for a, x in h['lines']]
            rep = _重現(p, P['句'], new)
            if rep['判'] != '對':
                n['重現不對（不收）'] += 1
                continue
            src = 'Qwen(ZeroGPU)/A' if b == 'B' else _原版本(P, old) or '視窗DeepSeek/A'
            vs = _變形統計(vmap.get(p, []))
            st = '已驗' if K.變形判定(vs) else '候選'
            ev = {'實驗': 實驗, '檔': f'資訊句/讀法修補/回饋修正/{det_name}', '回合': h['回合'], '重現': rep, '凍結後判對': True, '變形': vs | {'來源': '回饋修正 換數字（程式換數＋模型從零讀 v7＋回饋）'}}
            K.登記卡(p, old, new, src, ev, 誰, st, 來源='#350回饋修正')
            n[st] += 1
    return dict(n)
_GLM_DET = {}

def 收_350():
    res = json.loads((FB / 'result.json').read_text(encoding='utf-8'))
    _GLM_DET.update(json.loads((FB / '逐題.json').read_text(encoding='utf-8')))
    out = {'glm': _350_一份('逐題.json', None, res['換數字重跑']['題'], '#350 回饋修正 v1（glm，指正模式）', '小模型 glm-5.3-flash＋Claude子代理（#350 回饋修正）')}
    try:
        nm = res['Nemotron 對照']
        out['Nemotron'] = _350_一份('逐題_nemotron.json', 'Nemotron 對照', nm['換數字']['題'], '#350 回饋修正 Nemotron 對照（nemotron-3-ultra，指正模式）', '小模型 nemotron-3-ultra＋Claude子代理（#350 回饋修正）')
    except Exception as e:
        out['Nemotron'] = f'略過：{type(e).__name__} {str(e)[:80]}'
    return out

def 收_R6(var352):
    import 讀法修補 as M
    res = json.loads((FB / 'result.json').read_text(encoding='utf-8'))['R6 跨句歸位']
    items = M.量B()
    n = Counter()
    for p in res['批']['B']['變化']['R6']['救']:
        if p not in items or not K._可用(p):
            n['讀不到原讀法'] += 1
            continue
        sents, x, q = items[p]
        old = M.從rows(x['rows'])
        on = dict(M._REPAIR_FORCE, R6=1)
        r = M.修補(sents, old, on)
        if r['status'] != 'ok' or not r.get('修補'):
            n['重跑 R6 沒修出'] += 1
            continue
        new = [(int(a), b) for a, b in r['修補']['lines']]
        rep = _重現(p, sents, new)
        if rep['判'] != '對':
            n['重現不對（不收）'] += 1
            continue
        vs = _變形統計(var352.get(p, []))
        st = '已驗' if K.變形判定(vs) else '候選'
        ev = {'實驗': '#350 R6 跨句歸位（數字無出處的行，句號改到數字所在句）', '檔': '資訊句/讀法修補/回饋修正/result.json「R6 跨句歸位」', '修補動作': r['修補'].get('動作'), '重現': rep, '凍結後判對': True, '變形': vs | {'來源': '#352 變形批：R6 救回題的程式換數字變形，視窗GPT 填表獨立讀' if var352.get(p) else '未做'}}
        K.登記卡(p, old, new, 'Qwen(ZeroGPU)/A', ev, '程式（讀法修補 R6）＋Claude子代理（#350 讀法修補器）', st, 來源='R6跨句歸位')
        n[st] += 1
    return dict(n)

def 收_codex():
    PR = K._pr()
    d = json.loads(CODEX_CARDS.read_text(encoding='utf-8'))
    have = {(r['題號'], r['來源']) for r in K.參考卡()}
    src = '電腦Codex POS20-REVIEWED-CARDS.json（g1-a12-form-cache-20261128，status=human_annotation_draft）'
    rows, n = ([], Counter())
    for c in d['cards']:
        p = c['id']
        if not K._可用(p) or (p, src) in have:
            n['略過'] += 1
            continue
        P = PR.get(p)
        text = ' '.join(c['sentences'])
        bad = []
        for f in c['facts_events_constraints']:
            for x in re.findall('\\d+(?:\\.\\d+)?(?:/\\d+)?', f['relation']):
                if x not in text.replace(',', ''):
                    bad.append(f"#{f['sentence']} 的 {x} 不在原文")
        amb = c.get('ambiguity_or_assumption') or ''
        wide = (P or {}).get('基準', {}).get('寬', {})
        wj = K.判(p, wide) if P else '?'
        conflict = bad + ([f'歧義註記：{amb}'] if re.search('兩讀|可能|或', amb) else []) + ([f'現行寬層判{wj}（此卡是對照組，應為對）'] if wj != '對' else [])
        rows.append({'類': '參考卡', 'id': K._key(p, src), '題號': p, '來源': src, '內容': c, '狀態': '已驗', '說明': '人工核對的中文關係卡（不是資訊句，程式腦不能直接吃）；取卡不套，只附在 --查', '現行寬層判': wj, '衝突': conflict, '誰抓到': '電腦Codex（人工核對）', '時間': K._now(), '登記者': K.WHO})
        n['收'] += 1
        n['有衝突或歧義'] += bool(conflict)
    K._append(rows)
    return dict(n)

def 收_v5v7():
    PR = K._pr()
    five = json.loads(CODEX_FIVE.read_text(encoding='utf-8'))['cases']
    note = {'train-7171': '電腦Codex 11-27：G1 兩版 OR 會放過 40；鎖成 #351 反例，裁定時核對所求涵蓋完整 4 小時'}
    n = Counter()
    for p in five:
        if not K._可用(p):
            continue
        P = PR[p]
        old = K.底卡(p, 'v7', 'A')
        r_old = _重現(p, P['句'], old or [])
        new = r_new = None
        for v in ('A', 'B'):
            c = K.底卡(p, 'v5', v)
            if c:
                r = _重現(p, P['句'], c)
                if r['判'] == '對':
                    new, r_new = (c, r | {'v5讀': v})
                    break
        if not new:
            n['v5 兩讀單讀都不對（不收）'] += 1
            continue
        ev = {'實驗': '電腦Codex G1 五題交叉重播（v5 卡對、v7 卡 4 拒 1 錯）', '檔': str(CODEX_FIVE), '重現': r_new, 'v7 原卡重現': r_old, '凍結後判對': True, '變形': {'對': 0, '錯': 0, '拒': 0, '換不出': 0, '來源': '未做'}, '注意': note.get(p)}
        K.登記卡(p, old or [], new, 'v7/A', ev, '電腦Codex（G1 五題交叉重播）', '候選', 來源='v5補v7')
        n['候選'] += 1
    return dict(n)

def 全收():
    out = {}
    a, var = 收_352()
    out['#352 填表'] = a
    out['#350 回饋修正'] = 收_350()
    out['R6 跨句歸位'] = 收_R6(var)
    out['電腦Codex 20 張'] = 收_codex()
    out['v5 對 v7 拒 5 題'] = 收_v5v7()
    out['統計'] = K.統計()
    return out

def 量(題=None, 寫=True):
    import pickle
    import 回歸差集 as D
    PR = K._pr()
    G = K.載入()
    ids = sorted(題 or {g['題號'] for g in G.values()}, key=lambda s: int(s.split('-')[-1]))
    arms = {'v7原卡': {}, 'v7＋校正（已驗）': {}, 'v7＋校正（含候選）': {}}
    rows = []
    for p in ids:
        P = PR[p]
        base = K.底卡(p, 'v7', 'A')
        r0 = K.評(P['句'], base)[0] if base else {'status': 'refused', 'value': None, '拒答原因': '沒有 v7 卡'}
        t1, t2 = (K.取卡(p), K.取卡(p, 含候選=True))
        r1 = K.評(P['句'], t1['lines'])[0] if t1['lines'] else r0
        r2 = K.評(P['句'], t2['lines'])[0] if t2['lines'] else r0
        for name, r in zip(arms, (r0, r1, r2)):
            arms[name][p] = {'q': P['q'], '基準': {lv: {'status': r['status'], 'value': r.get('value')} for lv in D.等級}}
        rows.append({'題': p, 'v7': K.判(p, r0), '已驗': K.判(p, r1), '含候選': K.判(p, r2), '套用': [x['方式'] for x in t1['套用']], '套用含候選': [x['方式'] for x in t2['套用']]})
    tmp = HERE / '_量'
    tmp.mkdir(exist_ok=True)
    paths = {}
    for name, d in arms.items():
        paths[name] = tmp / f'{name}.pkl'
        paths[name].write_bytes(pickle.dumps(d))
    out = {'題數': len(ids), '說明': '單讀 A；卡 → 回饋修正._評全（build 守門＋程式腦＋預設修補 R1/R3）；題＝校正紀錄裡有更正的題', '對錯拒': {k: dict(Counter((r[{'v7原卡': 'v7', 'v7＋校正（已驗）': '已驗', 'v7＋校正（含候選）': '含候選'}[k]] for r in rows))) for k in arms}}
    for name in ('v7＋校正（已驗）', 'v7＋校正（含候選）'):
        res = D.compare(paths['v7原卡'], paths[name])
        out[f'回歸差集 v7原卡→{name}'] = {'摘要': D.摘要(res, '寬'), '計數': res['寬']['計數'], '題': [{k: x[k] for k in ('題', '變化', '前', '後')} for x in res['寬']['題']]}
    out['逐題'] = rows
    if 寫:
        (HERE / '量測_v0.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    return out
