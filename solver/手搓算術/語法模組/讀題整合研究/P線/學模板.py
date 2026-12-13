# -*- coding: utf-8 -*-
import collections, json, re, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', MOD / '分層', HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 逐句量尺 as Q
import 取題
import 句卡模板 as SK
import 盤點
from 分層 import 正版卡翻譯 as T, 方言 as D
門檻 = float(next((a.split('=')[1] for a in sys.argv if a.startswith('--門檻=')), 0.9))
最少題 = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--最少題=')), 2))
也學子句 = '--也學子句' in sys.argv
寫法唯一 = '--寫法唯一' in sys.argv
sys.path.insert(0, str(MOD / '正版卡' / '老實卡'))
import 正規化卡 as NC
量判正規 = '--量判=正規' in sys.argv or '--學判=正規' in sys.argv
學判正規 = '--學判=正規' in sys.argv
判量 = NC.判句 if 量判正規 else Q.判句
判學 = NC.判句 if 學判正規 else Q.判句

def 準備(pairs, 主線讀=None):
    out, why = ([], collections.Counter())
    if not SK.卡字面:
        cnt = collections.defaultdict(set)
        for p in pairs:
            try:
                for w in SK.卡上沒寫的字(p['原句'], T.翻(list(p['卡行']))):
                    cnt[w].add(p['題'])
            except Exception:
                pass
        SK.卡字面.update((w for w, s in cnt.items() if len(s) >= 5))
    前 = collections.defaultdict(list)
    for p in pairs:
        p = {**p, '前文': list(前[p['題']]), '前文讀': [x for k in range(1, p['句號']) for x in (主線讀 or {}).get((p['題'], k), [])]}
        前[p['題']] += list(p['卡行'])
        try:
            tl = T.翻(list(p['卡行']))
            objs = D.讀卡(tl)
        except Exception:
            why['方言例外'] += 1
            out.append({**p, '翻': None, '模': None})
            continue
        if not objs or any((o.get('概念') == '未讀' for o in objs)):
            why['方言轉不了'] += 1
            out.append({**p, '翻': None, '模': None})
            continue
        r, w = SK.抽(p['原句'], tl, p['全句'], p['句號'], p['整題'], p['前文'])
        單 = []
        if r is not None:
            單.append({'句': p['原句'], '卡行': tl, '模': r})
        if r is None or 也學子句:
            子們 = SK.拆(p['原句'])
            配 = SK.配行(子們, tl) if len(子們) > 1 or 子們[0] != p['原句'] else None
            if 配:
                for z, ls in zip(子們, 配):
                    if not ls:
                        continue
                    rz, wz = SK.抽(z, ls, p['全句'], p['句號'], p['整題'], p['前文'])
                    單.append({'句': z, '卡行': ls, '模': rz})
                    why['子句' + ('抽到' if rz else wz)] += 1
        why['整句抽到' if r is not None else w] += 1
        out.append({**p, '翻': tl, '模': r, '單': 單})
    return (out, why)

def _字面(句模):
    return {x for x in 句模 if not x.startswith('{') and x not in ',;:' and ('|' not in x)}

def _詞集(s):
    return {SK.原形(t) for t, k, _ in SK.切(s) if k in ('W', 'C')}
_不併 = {'DET', 'POSS', 'than', 'as', 'more', 'less', 'fewer', 'and', 'or', 'each', 'per', 'every', 'not', 'no', 'of', 'to', 'from', 'if', 'when'}

def 併(by):
    for _ in range(3):
        groups = collections.defaultdict(set)
        for key, (卡, xs) in by.items():
            for i, t in enumerate(key):
                if t.startswith('{') or t in ',;:' or t in _不併 or any((a in _不併 for a in t.split('|'))):
                    continue
                groups[key[:i] + ('*',) + key[i + 1:], 卡, i].add(key)
        done, new = (set(), {})
        for (mask, 卡, i), keys in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            keys = [k for k in keys if k not in done]
            if len(keys) < 2:
                continue
            alt = '|'.join(sorted({a for k in keys for a in k[i].split('|')}))
            nk = mask[:i] + (alt,) + mask[i + 1:]
            new[nk] = (卡, [x for k in keys for x in by[k][1]])
            done.update(keys)
        if not new:
            break
        by = {k: v for k, v in by.items() if k not in done}
        for k, v in new.items():
            if k in by:
                by[k] = (v[0], by[k][1] + v[1])
            else:
                by[k] = v
    return by

def 學(ps):
    by0 = collections.defaultdict(list)
    考點 = []
    for p in ps:
        單 = p.get('單') or []
        子 = [u for u in 單 if u['句'] != p['原句']]
        if not 子 or p.get('模') is not None:
            考點.append((p['原句'], p['卡行'], p))
        考點 += [(u['句'], u['卡行'], p) for u in 子]
        for u in 單:
            if u['模']:
                by0[u['模'][0]].append({**u, '題': p['題'], 'p': p})
    by = {}
    for 句模, xs in by0.items():
        c = collections.Counter((x['模'][1] for x in xs))
        卡模, _ = c.most_common(1)[0]
        if 學判正規 and len(c) > 1:
            分 = {}
            for k in c:
                e = next((x for x in xs if x['模'][1] == k))
                tp = {'句': list(句模), '卡': list(k), '槽': dict(e['模'][3]), '來源': {a: b for a, b in e['模'][2].items() if a in e['模'][3]}}
                對題 = set()
                for x in xs:
                    pp = x['p']
                    d = SK.讀詳(x['句'], pp['全句'], pp['句號'], [tp], pp['前文'], 拆開=False)
                    if d and '行' in d and (判學(d['行'], x['卡行']) == '一致'):
                        對題.add(x['題'])
                分[k] = (len(對題), c[k])
            卡模 = max(分, key=分.get)
        if 寫法唯一 and any((len({x['題'] for x in xs if x['模'][1] == k}) >= 2 for k in c if k != 卡模)):
            continue
        by[句模] = (卡模, [x for x in xs if x['模'][1] == 卡模])
    by = 併(by)
    cands = []
    for 句模, (卡模, xs) in by.items():
        ex = xs[0]
        句l, 卡l, 槽 = (list(句模), list(卡模), dict(ex['模'][3]))
        for nm, d in list(槽.items()):
            if d.get('種') not in ('X', 'P'):
                continue
            字們 = {x['模'][3].get(nm, {}).get('字') for x in xs}
            深 = max((c[:c.index('{' + nm + '}')].count('(') - c[:c.index('{' + nm + '}')].count(')') for c in 卡l if '{' + nm + '}' in c), default=0)
            if len(字們) == 1 and None not in 字們 and (深 >= 2):
                w = next(iter(字們))
                句l = [y for t in 句l for y in ([SK.原形(z) for z in w.split()] if t == '{' + nm + '}' else [t])]
                卡l = [c.replace('{' + nm + '}', w) for c in 卡l]
                del 槽[nm]
        cands.append({'句': 句l, '卡': 卡l, '槽': 槽, '來源': {k: v for k, v in ex['模'][2].items() if k in 槽}, '例': ex['句'], '例題': ex['題']})
    詞 = [(_詞集(s), s, g, p) for s, g, p in 考點]
    keep = []
    for tp in cands:
        need = _字面(tp['句'])
        ok, bad, okq = (0, 0, set())
        for ws, s, g, p in 詞:
            if not need <= ws:
                continue
            d = SK.讀詳(s, p['全句'], p['句號'], [tp], p['前文'], 拆開=False)
            if not d or '行' not in d:
                continue
            r = 判學(d['行'], g)
            if r == '一致':
                ok += 1
                okq.add(p['題'])
            elif r is not None:
                bad += 1
        if len(okq) >= 最少題 and ok / max(1, ok + bad) >= 門檻:
            keep.append({**tp, '學習對': ok, '學習錯': bad, '學習題': len(okq)})
    keep.sort(key=lambda t: (-t['學習題'], -len(t['句'])))
    return (keep, len(cands))

def 量(ps, tps, 主線):
    tot, by, 救 = (collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter())
    合, 基 = (collections.Counter(), collections.Counter())
    合g, 基g = (collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter))
    例 = collections.defaultdict(list)
    for p in ps:
        d = SK.讀詳(p['原句'], p['全句'], p['句號'], tps, p['前文讀'])
        pred = d['行'] if d and '行' in d else []
        r = 判量(pred, p['卡行'])
        if r is None:
            continue
        g = 盤點.大群(盤點.群(p['原句'], p['卡行']))
        tot[r] += 1
        by[g][r] += 1
        m = 主線.get((p['題'], p['句號']))
        if m in ('沒讀',):
            救[r] += 1
        if m:
            合[r if m == '沒讀' else m] += 1
            合g[g][r if m == '沒讀' else m] += 1
            基[m] += 1
            基g[g][m] += 1
        if r != '沒讀' and len(例[r]) < 6:
            例[r].append({'題': p['題'], '原句': p['原句'], '讀出': pred, '卡': p['卡行'], '模板': d.get('模板'), '來源': d.get('來源'), '主線': m})
    return {'統計': Q._比(tot), '依群': {g: Q._比(c) for g, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values()))}, '主線沒讀的句': Q._比(救), '主線現況': Q._比(基), '主線＋句卡（補沒讀）': Q._比(合), '依群 主線→合': {g: [Q._比(基g[g]), Q._比(合g[g])] for g in 基g}, '例': dict(例)}
_新值 = [13, 17, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73]

def 換數字(ps, tps):
    試 = 對 = 0
    錯例 = []
    for p in ps:
        d = SK.讀詳(p['原句'], p['全句'], p['句號'], tps, p['前文讀'])
        if not d or '行' not in d or 判量(d['行'], p['卡行']) != '一致':
            continue
        s = p['原句']
        if re.search('\\d\\s*/\\s*\\d|%', s):
            continue
        nums = list(dict.fromkeys(re.findall('(?<![\\w.])\\$?(\\d+(?:\\.\\d+)?)(?![\\w])', s)))
        nums = [x for x in nums if Fraction(x) not in (0, 1, 2)]
        if not nums:
            continue
        mp = dict(zip(nums, map(str, _新值)))

        def sub(t):
            return re.sub('(?<![\\w./])(\\d+(?:\\.\\d+)?)(?![\\w/])', lambda m: mp.get(m.group(1), m.group(1)), t)
        s2 = sub(s)
        卡2 = [sub(l) for l in p['卡行']]
        試 += 1
        d2 = SK.讀詳(s2, p['全句'], p['句號'], tps, p['前文讀'])
        r = 判量(d2['行'] if d2 and '行' in d2 else [], 卡2)
        if r == '一致':
            對 += 1
        elif len(錯例) < 5:
            錯例.append({'原句換後': s2, '讀出': d2, '卡換後': 卡2})
    return {'試': 試, '仍一致': 對, '錯例': 錯例}

def main():
    sys.path.insert(0, '__internal__/團隊系統')
    from 排程守門 import 守門
    who = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--who=')), 'P線')
    守門(who, 'P線 學句卡模板（兩折，輕：不載程式腦，約 2 分）', mb=400, 分=5, 重=False)
    if '--不要前文物' in sys.argv:
        SK.前文物開 = False
    t0 = time.time()
    pairs, b2, _, _ = Q.對照()
    dev = [p for p in pairs if not 取題.是保留(p['題'])]
    hold = [p for p in pairs if 取題.是保留(p['題'])] + b2
    主線, 主線讀 = ({}, {})
    f = HERE / '逐句_主線現況.jsonl'
    if f.exists():
        for l in f.read_text(encoding='utf-8').splitlines():
            x = json.loads(l)
            if 量判正規:
                x['判'] = 判量([str(y) for y in x['讀出']], x['卡行']) or x['判']
            主線[x['題'], x['句號']] = x['判']
            主線讀[x['題'], x['句號']] = [y for y in x['讀出'] if not y.endswith('()')]
    ps, why = 準備(dev, 主線讀)
    print('準備', dict(why), round(time.time() - t0), flush=True)
    res = {'門檻': 門檻, '最少題': 最少題, '開發句': len(dev), '準備': dict(why), '折': {}}
    for k in (0, 1):
        學集 = [p for p in ps if int(p['題'].split('-')[1]) % 2 == k]
        考集 = [p for p in ps if int(p['題'].split('-')[1]) % 2 != k]
        tps, nc = 學(學集)
        r = 量(考集, tps, 主線)
        r['換數字'] = 換數字(考集, tps)
        r['模板'] = len(tps)
        r['候選'] = nc
        res['折'][f"學{'偶奇'[k]}考{'奇偶'[k]}"] = r
        print(k, '模板', len(tps), '/', nc, r['統計'], '主線沒讀:', r['主線沒讀的句'], '換數字', {a: b for a, b in r['換數字'].items() if a != '錯例'}, round(time.time() - t0), flush=True)
    if '--寫表' in sys.argv:
        tps, nc = 學(ps)
        表 = next((Path(a.split('=', 1)[1]) for a in sys.argv if a.startswith('--表=')), SK.表檔)
        表.write_text(json.dumps({'說明': '句卡模板.py 的表；只從開發卡學（P線\\學模板.py --寫表）', '門檻': 門檻, '最少題': 最少題, '卡字面': sorted(SK.卡字面), '模板': tps}, ensure_ascii=False, indent=1), encoding='utf-8')
        hps, _ = 準備(hold)
        hc = collections.Counter()
        for p in hps:
            d = SK.讀詳(p['原句'], p['全句'], p['句號'], tps)
            r = 判量(d['行'] if d and '行' in d else [], p['卡行'])
            if r:
                hc[r] += 1
        res['全表'] = {'模板': len(tps), '候選': nc, '保留（只報總數）': Q._比(hc)}
        print('全表', len(tps), '保留', Q._比(hc), flush=True)
    res['秒'] = round(time.time() - t0, 1)
    名 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--名=')), '')
    (HERE / f'result_學模板{名}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
