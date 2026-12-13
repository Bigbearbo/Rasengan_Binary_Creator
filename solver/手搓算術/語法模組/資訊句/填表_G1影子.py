# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 填表讀題 as T
PACKDIR = Path('__internal__/視窗AI(APP)用')
PACKS = {49: ('G1_A49_雙方庫存守恆與155題補讀錯誤重建_20261128_重播包.zip', '108b986ec2149f5522bcca639d078abb2ccdefeaa1ea38f8506977abd471ca5c'), 50: ('G1_A50_複合關係拆解與既有積木接線_20261128_重播包.zip', 'f5f2639ca3eb2362b9b989bed90f429677cf9cd80e365203633b2d6740df93d6'), 51: ('G1_A51_關係候選原文錨定與運算元追溯_20261128_重播包.zip', '2edb76d132c8e34119baba2df47410a3349f5391c6574ade012e0155d4763064'), 52: ('G1_A52_數字角色辨認與單價數量接線_20261128_重播包.zip', 'e58a517de990fd36cc9d8fac6852fe6cc509e5db23ad420a959e33a319af2e7a'), 53: ('G1_A53_單位鏈搜尋與期間換算_20261128_重播包.zip', '9b5a414da6b04e2efc69ad02499b1cfc2156780eef94ecfa4225eb84bc72c17d'), 54: ('G1_A54_可逆單位鏈與分帳合併_20261128_重播包.zip', '0b4bb198dc2ec71690a3bbfa26a16ea7efd96b040b593ed71e19fe8139f86da4'), 55: ('G1_A55_連字量詞與原文證據相容_20261128_重播包.zip', 'fa6bcc3c061c1110a39a0d616959e10597b5c112a9738718f23391be65eb0a27'), 56: ('G1_A56_多層分組容量與歧義保留_20261128_重播包.zip', '07306bc4b5631bd41cde0657f366db17b6bedb51690d1dc56e185f0dca6a7ba6'), 57: ('G1_A57_局部容量積木與跨題關係圖_20261128_重播包.zip', '7d5e73eeb3632b428265ac7f5ac900fe21ca2d5bd5f399bf05d8d82e5536faf5'), 58: ('G1_A58_獨立庫存合併與分組關係重用_20261128_重播包.zip', '6656a136964ba408f0039f833b3e3d00ad0fb10afd849d0dc138469add770b4f'), 59: ('G1_A59_重新分裝與整數容量證書_20261128_重播包.zip', 'daa8023f0fcb7eca46661e7a31bbc69319f11721c455315337237aff59348be3'), 60: ('G1_A60_推導量接原生均分與最小採購_20261128_重播包.zip', 'f602ad38eca4f8cfd29e67bd471a966320c29b812027ea9addb2fa8d8152ebf9'), 61: ('G1_A61_多規格採購搜尋與最低成本_20261128_重播包.zip', '5a7d65802f3d723042304f993bb9886ff0a57146e141470f2106cb4beeacea56'), 62: ('G1_A62_庫存缺額與跨期間採購組合_20261128_重播包.zip', '6dcf4929094c9122e5d40079434d74680367ae0ee9776f4f3d825ae02e3f05a8'), 63: ('G1_A63_預算反向搜尋與最大採購量_20261128_重播包.zip', 'f8d7d8bfbfe696421949f49095d3922a3fa82bfb39b649aff91d840064119bcd'), 64: ('G1_A64_時間序列收支與行動可行性_20261128_重播包.zip', 'c7e16db5f5774fc28d6ed3f0fc400c1bd19497de37186db059db87d60b8e8cda'), 65: ('G1_A65_偏序事件搜尋與多資源可行性_20261128_重播包.zip', 'f2e1da1968e36a62540b8fb41d6fe3fa1901af081ca147ea3f082bd099d33af4'), 66: ('G1_A66_最少資源補充與Pareto事件規劃_20261128_重播包.zip', 'bef047e097bd722645e4e941b5e92f191e486baf1e3935fb58ebc49de59db670'), 67: ('G1_A67_資源補充採購與預算生產規劃_20261128_重播包.zip', '4eb207e8f4b19f4a38270de31e492c09a02adb9ac0b19618345dfbbc9f82d4cb'), 73: ('G1_A73_群組量與每組量參照分離_20261128_重播包.zip', 'c5dd9e443be33fba38d23e6e7055cbda4c4eedf4334a558a11a81420bc5ad65a'), 74: ('G1_A74_整體子集與餘集參照_20261128_重播包.zip', 'aa173ae2082bbe990ac445136091e837b3e6441f94ba61726c135a73347e824d'), 75: ('G1_A75_群組子集組合與改寫檢驗_20261128_重播包.zip', '3b9cab4631840f4ff0123a2fd1f53f30eebb8c64761711ad91c9116b92ee76a7')}
VER = 'A49-A75'
DRIVER = HERE / 'G1影子_驅動.py'
CACHE = T.OUTD / 'G1影子_候選.json'
OUT = T.OUTD / 'result_G1影子.json'
CODEX = Path('__internal__/g1-a49-a50-frozen-20261128')
CODEX51 = Path('__internal__/g1-a51-frozen-20261128')
CODEX55 = Path('__internal__/g1-shadow-a55-20261128')
CODEX58 = Path('__internal__/g1-a56-a57-20261128')
CODEX59 = Path('__internal__/g1-a59-frozen-20261128')
CODEXW = Path('__internal__/work')
必拒 = ('train-5523', 'train-5440', 'train-803', 'train-7177', 'train-6793')
CACHE3120 = T.OUTD / 'G1影子_候選_3120.json'
OUT3120 = T.OUTD / 'result_G1影子_3120.json'

def 開():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('填表G1影子', 0)))
    except Exception:
        return False

def _sha(s):
    return VER + ':' + hashlib.sha256(s.encode('utf-8')).hexdigest()

def _load_cache():
    return json.loads(CACHE.read_text(encoding='utf-8')) if CACHE.exists() else {}

def 算候選(texts, sents=None, cache_path=None):
    cache_path = cache_path or CACHE
    sents = sents or {}
    cache = json.loads(cache_path.read_text(encoding='utf-8')) if cache_path.exists() else {}

    def key(k):
        return _sha(texts[k] + ('\x00' + '\x00'.join(sents[k]) if k in sents else ''))
    need = {k: t for k, t in texts.items() if key(k) not in cache}
    if need:
        raw = {}
        for v, (name, want) in PACKS.items():
            raw[v] = (PACKDIR / name).read_bytes()
            if hashlib.sha256(raw[v]).hexdigest() != want:
                raise RuntimeError(name + ' sha256 和 Codex 凍結版不同，不用')
        for v in range(50, 68):
            if zipfile.ZipFile(PACKDIR / PACKS[v][0]).read(f'parent_A{v - 1}.zip') != raw[v - 1]:
                raise RuntimeError(f'A{v} 內的 parent_A{v - 1}.zip 和 J 槽 A{v - 1} 包不同，不用')
        if zipfile.ZipFile(PACKDIR / PACKS[75][0]).read('parent_A74.zip') != raw[74]:
            raise RuntimeError('A75 內的 parent_A74.zip 和 J 槽 A74 包不同，不用')
        got = {k: [] for k in need}
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            inp = d / 'in.json'
            inp.write_text(json.dumps([{'id': k, 'text': t, **({'sentences': sents[k]} if k in sents else {})} for k, t in need.items()], ensure_ascii=False), encoding='utf-8')
            for mode, v in (('主', 60), ('採購', 67), ('A73', 73), ('A74', 74), ('A75', 75)):
                pack = d / f'a{v}'
                pack.mkdir()
                zipfile.ZipFile(PACKDIR / PACKS[v][0]).extractall(pack)
                outp = d / f'out{v}.json'
                r = subprocess.run([sys.executable, '-I', '-B', str(DRIVER), mode, str(pack), str(inp), str(outp)], cwd=str(d), capture_output=True, text=True, encoding='utf-8', timeout=7200)
                if r.returncode:
                    raise RuntimeError(f'G1 驅動（{mode}）失敗：' + r.stderr[-800:])
                for k, cs in json.loads(outp.read_text(encoding='utf-8')).items():
                    got[k] += cs
        cache = {k: v for k, v in cache.items() if k.startswith(VER + ':')}
        for k in need:
            cache[key(k)] = got[k]
        cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding='utf-8')
    return {k: cache[key(k)] for k in texts}

def _quotes(p):
    for sec in ('facts', 'relations', 'semantic_premises'):
        for x in p.get(sec) or []:
            if x.get('span'):
                yield (sec, x['span'])
    if p.get('goal', {}).get('span'):
        yield ('goal', p['goal']['span'])

def 所求覆核(t, p, 錨=None):
    if p is None:
        if not 錨:
            return '沒有 packet 也沒有數字錨'
        if any((t['q'][a:b] != q for q, (a, b) in ((x['quote'], x['span']) for x in 錨))):
            return '數字錨不在原文該位置'
        return None
    if p.get('question') != t['q']:
        return '候選原文和本題不同'
    g = p.get('goal') or {}
    a, b = g.get('span') or [None, None]
    if a is None or t['q'][a:b] != g.get('quote'):
        return 'goal 引句不在原文該位置'
    qs = t['sents'][t['qn'] - 1]
    pos = t['q'].rfind(qs)
    if pos < 0 or b <= pos or a >= pos + len(qs):
        return 'goal 不在問句'
    if t['Q'].strip().rstrip('?.') not in g['quote'] and g['quote'].strip().rstrip('?.') not in qs:
        return 'goal 和本題所求（Q 子句）對不上'
    return None

def 期間覆核(t, p, 錨=None):
    from 填表期間覆蓋 import _requirements
    reqs = list(dict.fromkeys(_requirements(t)))
    if not reqs:
        return []
    if p is None:
        facts = [x['span'] for x in 錨 or []]
        units = set()
    else:
        facts = [x['span'] for x in p.get('facts') or [] if x.get('span')]
        units = {str(n.get('unit', '')).lower() for n in (p.get('nodes') or {}).values()}
    gaps = []
    for r in reqs:
        i = t['q'].find(r.phrase)
        hit = i >= 0 and any((a < i + len(r.phrase) and b > i for a, b in facts))
        if not hit and r.unit not in units:
            gaps.append(r.phrase)
    return gaps

def _frac(v):
    try:
        return Fraction(str(v))
    except (ValueError, ZeroDivisionError):
        return None

def 套用(t, out, cands=None):
    if cands is None:
        cands = 算候選({'_': t['q']})['_']
    ok = [c for c in cands if c.get('status') == 'ok' and _frac(c.get('value')) is not None]
    vals = sorted({_frac(c['value']) for c in ok})
    info = {'候選': [{k: c.get(k) for k in ('版', 'kind', 'status', 'value')} for c in cands]}
    res = dict(out)
    res['G1影子'] = info
    if not ok:
        info['狀態'] = '無候選'
        return res
    if len(vals) > 1:
        info['狀態'] = '多候選（不唯一）'
        return res
    v = vals[0]
    bad = [why for c in ok if (why := 所求覆核(t, c.get('packet'), c.get('錨')))]
    gaps = sorted({g for c in ok for g in 期間覆核(t, c.get('packet'), c.get('錨'))})
    if bad or gaps:
        info['狀態'] = '守門擋'
        info['擋'] = bad + ['期間：' + g for g in gaps]
        return res
    info['值'] = str(v)
    conds = [x.get('premise') for c in ok for x in (c.get('packet') or {}).get('semantic_premises') or [] if x.get('assumption_class') == 'conditional']
    if conds:
        info['條件'] = sorted(set(conds))
    if out.get('status') == 'ok':
        bv = _frac(out.get('value'))
        if bv == v:
            info['狀態'] = '一致（程式腦已答，不覆蓋）'
        else:
            info['狀態'] = '衝突→拒'
            res.update(status='refused', value=None, 擋前值=out.get('value'), 拒答原因=f"G1影子衝突：程式腦 {out.get('value')}，G1 {v}")
        return res
    info['狀態'] = '採用（程式腦拒答）'
    res.update(status='ok', value=int(v) if v.denominator == 1 else float(v), 來源='G1', G1前狀態=out.get('status'), G1前拒答原因=out.get('拒答原因'))
    return res

def _codex_frozen():
    d = json.loads((CODEX / 'FROZEN-PREDICTIONS.json').read_text(encoding='utf-8'))
    out = {k: v['candidate'] for k, v in d['candidates'].items()}
    d51 = json.loads((CODEX51 / 'LOCAL-SHADOW-SCORE.json').read_text(encoding='utf-8'))
    out.update({k: v['frozen_candidate'] for k, v in d51['cases'].items()})
    d55 = json.loads((CODEX55 / 'A52-A55-SCORE.json').read_text(encoding='utf-8'))
    out.update({k: v['value'] for k, v in d55['changes'].items()})
    d58 = json.loads((CODEX58 / 'A56-A58-SCORE.json').read_text(encoding='utf-8'))
    out.update({k: v['value'] for k, v in d58['candidates'].items() if v['cohort'] == '155'})
    d73 = json.loads((CODEXW / 'g1-a73-20261128/A73-SCORE.json').read_text(encoding='utf-8'))
    out.update({k: str(v['values'][0]) for k, v in d73['scored'].items() if '155' in v.get('batches', [])})
    out.update({k: v for k, v in _codex_a74().items() if k in _ids155()})
    out.update({k: v for k, v in _codex_a75().items() if k in _ids155()})
    return out

def _codex_a75():
    d = json.loads((CODEXW / 'g1-a75-audit-20261128/A74-A75-SCORE.json').read_text(encoding='utf-8'))
    return {k: str(v['value']) for k, v in d['a75_candidates'].items()}

def _codex_a74():
    d = json.loads((CODEXW / 'g1-a74-20261128/A74-SCORE.json').read_text(encoding='utf-8'))
    return {k: str(v['value']) for k, v in d['candidate_values'].items()}

def _ids155():
    import 填表_改錯 as G
    base = json.loads(G.OUT.read_text(encoding='utf-8'))['Qwen首輪_修正後']
    return {k for k, r in base.items() if r.get('判') == '拒' and r['status'] not in ('沒回', '格式錯')}

def _codex_3120():
    d58 = json.loads((CODEX58 / 'A56-A58-SCORE.json').read_text(encoding='utf-8'))
    out = {k: v['value'] for k, v in d58['candidates'].items() if v['cohort'] == '3120'}
    d59 = json.loads((CODEX59 / 'A59-SCORE.json').read_text(encoding='utf-8'))
    out[d59['id']] = d59['candidate']
    for rel in ('g1-a60-entry-20261128/A60-SCORE.json', 'g1-a60-a61-frozen-20261128/A61-SCORE.json', 'g1-a62-frozen-20261128/A62-SCORE.json', 'g1-a63-a65-frozen-20261128/A63-A65-SCORE.json', 'g1-a66-frozen-20261128/A66-SCORE.json', 'g1-a67-frozen-20261128/A67-SCORE.json', 'g1-a73-20261128/A73-SCORE.json'):
        d = json.loads((CODEXW / rel).read_text(encoding='utf-8'))
        for k, v in (d.get('candidates') or d.get('cases') or d.get('scored') or {}).items():
            out[k] = str(v.get('value', v.get('candidate', (v.get('values') or [None])[0])))
    out.update(_codex_a74())
    out.update(_codex_a75())
    return out

def _codex_3120_標答不符():
    bad = {}
    for f in CODEXW.glob('g1-a6*/A6*-SCORE.json'):
        d = json.loads(f.read_text(encoding='utf-8'))
        for k, v in (d.get('candidates') or d.get('cases') or {}).items():
            if v.get('matches') is False:
                bad[k] = {'候選': str(v.get('value', v.get('candidate'))), '標答': v.get('label'), '收據': f.parent.name}
    return bad

def _語料3120():
    import io
    raw = (PACKDIR / PACKS[58][0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PACKS[58][1]:
        raise RuntimeError('A58 sha 不符')
    z = zipfile.ZipFile(io.BytesIO(raw))
    for v in range(57, 45, -1):
        z = zipfile.ZipFile(io.BytesIO(z.read(f'parent_A{v}.zip')))
    rows = [json.loads(x) for x in z.read('source45.jsonl').decode('utf-8').split('\n') if x.strip()]
    assert len(rows) == 3120 and all((r['id'].startswith('train-') for r in rows))
    return rows

def cmd_一般化():
    import 填表_改錯 as G
    import 填表_選擇題 as C
    rows = _語料3120()
    texts = {r['id']: r['question'] for r in rows}
    cands = 算候選(texts, {r['id']: r['sentences'] for r in rows}, CACHE3120)
    base = json.loads(G.OUT.read_text(encoding='utf-8'))['Qwen首輪_修正後']
    S, gold, _ = C._gold()
    per, cnt = ({}, {'3120 去掉 155 題': Counter(), '與 155 題重疊': Counter()})
    for k, t in texts.items():
        cs = cands[k]
        if not any((c.get('status') == 'ok' for c in cs)):
            continue
        tab = T.出表(t)
        r = 套用(tab, {'status': 'refused', 'value': None, '拒答原因': '無表（3120 一般化：只看 G1）'}, cs)
        grp = '與 155 題重疊' if k in base else '3120 去掉 155 題'
        j = '拒' if r['status'] != 'ok' else '對' if S.judge(r['value'], gold[k]) == '對' else '錯'
        cnt[grp][j] += 1
        cnt[grp]['G1：' + r['G1影子']['狀態']] += 1
        per[k] = {'組': grp, '判': j, '值': r.get('value'), 'G1': r['G1影子']}
    fz = _codex_3120()
    mine = {k: v['值'] for k, v in per.items() if v['判'] in ('對', '錯')}
    out = {'說明': '3120 題 train 開發語料（A46 source45，自帶切句）跑 G1 A49～A75 影子入口；沒有程式腦的表，全部當程式腦拒答，只看 G1：唯一值＋所求覆核＋期間覆核才採。標答在候選算完後才讀。不碰 test。', '統計': {g: dict(c) for g, c in cnt.items()}, '全表（3120 題）': (lambda n155: {g: {'題數': n, '對': cnt[g]['對'], '錯': cnt[g]['錯'], '拒（含無候選）': n - cnt[g]['對'] - cnt[g]['錯']} for g, n in (('3120 去掉 155 題', len(texts) - n155), ('與 155 題重疊', n155))})(sum((k in base for k in texts))), '新錯（3120 去掉 155 題）': sorted((k for k, v in per.items() if v['判'] == '錯' and v['組'] == '3120 去掉 155 題')), '錯（與 155 重疊）': sorted((k for k, v in per.items() if v['判'] == '錯' and v['組'] == '與 155 題重疊')), '依版本（採用的）': dict(Counter(('+'.join(sorted({c['版'] for c in v['G1']['候選'] if c['status'] == 'ok'})) for v in per.values() if v['判'] in ('對', '錯')))), 'Codex 3120 對帳': {'Codex': fz, '一致': sorted((k for k in fz if mine.get(k) is not None and _frac(mine[k]) == _frac(fz[k]))), 'Codex 有我沒採': {k: [fz[k], per.get(k, {}).get('G1', {}).get('狀態')] for k in fz if k not in mine}, '我採了 Codex 沒有': sorted((k for k in mine if k not in fz and per[k]['組'] == '3120 去掉 155 題')), '收據候選≠標答': _codex_3120_標答不符()}, '必拒確認': {k: per.get(k, {'判': '拒', 'G1': {'狀態': '無候選'}})['G1'].get('狀態') + '／' + per.get(k, {'判': '拒'})['判'] for k in 必拒}, '逐題': per}
    OUT3120.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '逐題'}, ensure_ascii=False, indent=1))

def _反例():
    d = json.loads((CODEX / 'A49-INDEPENDENT-CONTROLS.json').read_text(encoding='utf-8'))
    texts = {}
    for i, c in enumerate(d['cases']):
        texts[f'syn{i}'] = c['synthetic_prompt']
        texts[f'mut{i}'] = c['changed_relation_prompt']
    got = 算候選(texts)
    rows = []
    for i, c in enumerate(d['cases']):
        pos = {str(x['value']) for x in got[f'syn{i}'] if x['status'] == 'ok'}
        neg = [x for x in got[f'mut{i}'] if x['status'] == 'ok']
        rows.append({'family': c['family'], '合成題候選': sorted(pos), '預期': c['independent_expected'], '改關係後候選': [x['value'] for x in neg], '改關係→拒': not neg})
    return rows

def cmd_評():
    import 填表_改錯 as G
    import 填表_選擇題 as C
    side = C._side()
    base = json.loads(G.OUT.read_text(encoding='utf-8'))['Qwen首輪_修正後']
    ids = [k for k, r in base.items() if r.get('判') == '拒' and r['status'] not in ('沒回', '格式錯')]
    rq = json.loads((T.OUTD / 'result_閱讀問.json').read_text(encoding='utf-8'))['重編逐題']
    tabs = {k: T.出表(side['題'][k]['q']) for k in ids}
    cands = 算候選({k: tabs[k]['q'] for k in ids})
    stages = {'補讀前': {k: base[k] for k in ids}, '補讀後': {k: rq.get(k, base[k]) for k in ids}}
    S, gold, s351 = C._gold()
    sub = {'題': {k: side['題'][k] for k in ids}}
    report = {}
    for name, brain in stages.items():
        b = {k: {kk: vv for kk, vv in r.items() if kk != '判'} for k, r in brain.items()}
        b = C._評(sub, b, S, gold, s351)
        after = C._評(sub, {k: 套用(tabs[k], b[k], cands[k]) for k in ids}, S, gold, s351)
        trans = {'原題': Counter(), '改數': Counter()}
        for k in ids:
            grp = '改數' if side['題'][k]['批'] == '變形' else '原題'
            if b[k]['判'] != after[k]['判']:
                trans[grp][f"{b[k]['判']}→{after[k]['判']}"] += 1
        report[name] = {'接前': C._tab(sub, b), '接後': C._tab(sub, after), '變化': {g: dict(c) for g, c in trans.items()}, '救（拒→對）': sorted((k for k in ids if b[k]['判'] == '拒' and after[k]['判'] == '對')), '新錯': sorted((k for k in ids if after[k]['判'] == '錯' and b[k]['判'] != '錯')), '錯→拒': sorted((k for k in ids if b[k]['判'] == '錯' and after[k]['判'] == '拒')), 'G1狀態': dict(Counter((after[k]['G1影子'].get('狀態') for k in ids))), '逐題': {k: {'接前': [b[k]['status'], b[k].get('value'), b[k]['判']], '接後': [after[k]['status'], after[k].get('value'), after[k]['判']], 'G1': after[k]['G1影子']} for k in ids if after[k]['G1影子'].get('狀態') != '無候選'}}
    fz = _codex_frozen()
    mine = {}
    for k in ids:
        vs = {str(_frac(c['value'])) for c in cands[k] if c['status'] == 'ok' and _frac(c['value']) is not None}
        if vs:
            mine[k] = sorted(vs)
    recon = {'Codex凍結候選數': len(fz), '我這邊有候選': len(mine), '一致': sorted((k for k in fz if mine.get(k) == [fz[k]])), '不一致': {k: [mine.get(k), fz.get(k)] for k in set(fz) | set(mine) if mine.get(k) != [fz.get(k)]}}
    out = {'說明': 'G1 A49～A75 影子解題器接在 填表讀題.跑() 之後（團隊參數 填表G1影子 預設 0）。程式腦拒答＋唯一候選＋所求覆核＋期間覆核 → 採 G1；程式腦已答只比對、衝突→拒。補讀前＝Qwen 首輪現行入口；補讀後＝再加閱讀問短答映射。', '題數': len(ids), '兩段': report, 'Codex對帳': recon, '改關係反例': _反例(), '注意': 'A49～A75 的來源語法是看過這批開發題後寫的全文句型（窄），救題是開發集數字，不代表一般化。'}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    show = {k: v for k, v in out.items() if k != '兩段'}
    show['兩段'] = {n: {kk: vv for kk, vv in r.items() if kk != '逐題'} for n, r in report.items()}
    print(json.dumps(show, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'評': cmd_評, '一般化': cmd_一般化}[sys.argv[1]]()
