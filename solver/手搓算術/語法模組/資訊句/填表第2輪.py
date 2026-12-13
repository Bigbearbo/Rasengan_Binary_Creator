# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 填表讀題 as T
OUT = T.OUTD / 'result_第2輪.json'
CACHE = T.OUTD / '第2輪_初始快取.json'
CODEX = Path('__internal__/reviewed-cases.psv')
STEM = '20261128_給視窗GPT_352第2輪_{}_題目'
每份上限 = 400000

def _judge(r, info, gold, S, side351):
    if r['status'] == '沒回':
        return '沒回'
    if r['status'] != 'ok':
        return '拒'
    g = gold.get(info['題號']) if info['批'] != '變形' else side351['變形'][info['題號']]['標答']
    return '對' if S.judge(r['value'], g) == '對' else '錯'

def 重跑(rep, side, v2=True):
    T.數字表v2 = v2
    T._TAB.clear()
    out = {}
    for key, info in side['題'].items():
        ans = rep.get(key)
        if not ans or not T.解析表(ans):
            out[key] = {'status': '沒回'}
            continue
        rows = T.解析表(ans)
        r = T.跑(T.出表(info['q']), rows, 覆蓋線=False)
        out[key] = r | {'回覆': ans}
    return out

def 分類(r):
    errs = r.get('錯') or []
    why = str(r.get('拒答原因') or '')
    if r['status'] == '編不出' or errs:
        e = errs[0] if errs else {'格': '', '問': ''}
        m = e['問']
        if 'does not exist; valid rows' in m or 'is not a clause id' in m:
            return ('模型填錯', '子句 id 不存在（自編 S4／S5）')
        if 'is not a row id' in m or re.search("'(split|diff|left|n\\d+).*Q[a-z]", m, re.I):
            return ('編譯器bug', '問句輔助列 Qx 不認')
        if m.startswith('number is ? but relation is empty'):
            return ('模型填錯', 'number=? 又沒寫 relation')
        if 'needs its number' in m:
            return ('模型填錯', 'cost／per／takes 列沒給 N#')
        if 'no takes-row' in m:
            return ('模型填錯', 'Q takes 沒 relation、也沒同 who 的 takes 列')
        if 'per' in m and 'but this row asks for' in m:
            return ('選單缺項', '速率當總量用（每週 X 元 → 共幾元：缺「× 期數」）')
        if 'but this row asks for' in m:
            return ('選單缺項', '類別上下位（man→person、pig→animal、lemon→fruit）')
        if m.startswith('action '):
            return ('模型填錯', 'action 不在選單（' + re.sub("action '([^']*)'.*", '\\1', m) + '…）')
        if 'not in the menu' in m:
            return ('選單缺項', 'relation 不在選單（' + re.sub("relation '([a-z]+).*", '\\1', m) + '…）')
        if 'pronoun' in m:
            return ('模型填錯', 'who 填代名詞')
        if 'part of something' in m:
            return ('選單缺項', '給出一部分（gives + part of）')
        if 'is not a number id' in m:
            return ('模型填錯', 'number 格不是 N#')
        if 'not a fraction' in m:
            return ('模型填錯', 'part 用了非分數')
        return ('其他編譯錯', e['格'] + '：' + m[:40])
    if '週期事件只算一次' in why:
        return ('選單缺項', '週期／每天重複（缺 repeat N 次）')
    if '沒有問題句' in why:
        return ('編譯器bug', 'ask 行被守門擋（數字無出處／純字面）')
    if '找不到量' in why or '找不到目標' in why or '指代' in why:
        return ('程式腦守門層', '程式腦找不到量／指代（物名或單位對不上）')
    if '解題器' in why:
        return ('程式腦守門層', '解題器 unsupported／矛盾／欠定')
    if '有字面數沒用到' in why:
        return ('模型填錯', '有原文數字沒用到')
    if '未讀跟所求有關' in why:
        return ('程式腦守門層', '某行被守門擋成未讀')
    if '答案為負' in why or '非整數' in why:
        return ('程式腦守門層', '答案層守門（負數／非整數）')
    return ('程式腦守門層', why[:24])

def 原因表(res):
    tab = defaultdict(lambda: {'題': 0, '例': None})
    for key, r in res.items():
        if r['status'] in ('ok', '沒回'):
            continue
        lay, cls = 分類(r)
        x = tab[lay, cls]
        x['題'] += 1
        if x['例'] is None:
            x['例'] = {'題號': key, '錯或拒因': (r.get('錯') or [{}])[0].get('問') or r.get('拒答原因'), '回覆': r.get('回覆', '').strip().splitlines()[:8]}
    rows = [{'層': k[0], '類': k[1], **v} for k, v in tab.items()]
    rows.sort(key=lambda x: -x['題'])
    return rows

def cmd_重編(paths):
    import 讀法修補 as Mx
    S = Mx.setup()
    side = json.loads(T.SIDE.read_text(encoding='utf-8'))
    side351 = T._載351()
    rep = T.解析回覆('\n'.join((Path(p).read_text(encoding='utf-8') for p in paths)))
    old = json.loads((T.OUTD / 'result_gpt.json').read_text(encoding='utf-8'))['逐題']
    r1 = 重跑(rep, side, v2=False)
    r2 = 重跑(rep, side, v2=True)
    gold = S.X.load_gold()
    tab = {}
    for name, res in (('第1輪原判（舊編譯器＋v1 數字表）', old), ('新編譯器＋v1 數字表', r1), ('新編譯器＋v2 數字表（＋語境標籤、not-math）', r2)):
        c = Counter()
        for key, r in res.items():
            j = _judge(r, side['題'][key], gold, S, side351)
            c[j] += 1
            c['編不出'] += r.get('status') == '編不出'
            if res is not old:
                r['判'] = j
        tab[name] = dict(c)
    chg = {'v2 數字表帶來': [], '編譯器修正帶來': []}
    for key in side['題']:
        if r1[key].get('判') != old[key].get('判'):
            chg['編譯器修正帶來'].append(f"{key}：{old[key].get('判')}→{r1[key].get('判')}")
        if r2[key].get('判') != r1[key].get('判') or r2[key].get('status') != r1[key].get('status'):
            chg['v2 數字表帶來'].append(f"{key}：{r1[key].get('status')}/{r1[key].get('判')}→{r2[key].get('status')}/{r2[key].get('判')}")
    cv = {'擋下錯答': [], '誤擋對答': [], '答出題數': 0}
    for key, r in r2.items():
        if r.get('判') in ('對', '錯'):
            cv['答出題數'] += 1
            if r.get('覆蓋擋'):
                cv['擋下錯答' if r['判'] == '錯' else '誤擋對答'].append({'題號': key, '沒被吃掉': [(c['子句'], c['數字'], c['提到所求']) for c in r['覆蓋擋']]})
    cv['淨效益'] = len(cv['擋下錯答']) - len(cv['誤擋對答'])
    T.數字表v2 = False
    T._TAB.clear()
    n1 = {k: len(T.出表(v['q'])['數字']) for k, v in side['題'].items()}
    T.數字表v2 = True
    T._TAB.clear()
    add = {k: [f"{x['id']}={x['值']}({x['字']})" for x in T.出表(v['q'])['數字'][:] if int(x['id'][1:]) > n1[k]] for k, v in side['題'].items()}
    add = {k: v for k, v in add.items() if v}
    res = {'作者': T.WHO, '日期': '2026-11-28', '同一份回覆': [str(p) for p in paths], '三種編法': tab, '變化': chg, 'v2 數字表新編號': {'題數': len(add), '筆數': sum((len(v) for v in add.values())), '清單': add}, '原因表（新編譯器＋v2，仍失敗的題）': 原因表(r2), '#326 覆蓋線（不擋，量如果擋）': cv, '守門缺口': 'triples／quadrupled 編成 3／4 後 build 的「數字無出處」不認（讀題_LLM 守門層，不是我的檔）'}
    CACHE.write_text(json.dumps(r2, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    prev = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    prev.update({'重編': res})
    OUT.write_text(json.dumps(prev, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if k not in ('v2 數字表新編號',)}, ensure_ascii=False, default=str)[:6000])
    print('v2 新編號', res['v2 數字表新編號']['題數'], res['v2 數字表新編號']['筆數'])

def _order(rows_text):
    return [m.group(1) for m in re.finditer('^\\s*(S\\d+[a-z]?\\w*|Q\\w*)\\s*\\|', rows_text, re.M)]

def 首缺格(r):
    qs = r.get('聚焦') or []
    if not qs:
        return []
    order = {k: i for i, k in enumerate(_order(r.get('回覆', '')))}
    return [min(qs, key=lambda q: (order.get(q['列'], 999), qs.index(q)))]

def A12(r):
    qs = r.get('聚焦') or []
    if not qs:
        return []
    dg = r.get('依賴圖') or {}
    cone, dist = (set(dg.get('所求列') or []), dg.get('距離') or {})
    why = str(r.get('拒答原因') or '').lower()
    named = set(re.findall('([a-z][a-z ]*)/', why)) | set(re.findall('/([a-z][a-z ]*)', why))
    inside = [q for q in qs if q['列'] == 'Q' or q['列'] in cone]
    if not inside:
        return [{'列': 'Q', '格': 'relation', '問': 'the answer must come from the rows; which rows does the question use, and how (sum of / diff of / product of / left of …)? Fill the Q relation (and any row it needs).'}]

    def rank(q):
        hit = any((n.strip() and n.strip() in r.get('回覆', '').lower() and (q['列'] in r.get('回覆', '')) for n in named))
        return (0 if hit else 1, dist.get(q['列'], 0 if q['列'] == 'Q' else 9), q['列'])
    return [min(inside, key=rank)]

def _codex():
    out = {}
    if not CODEX.exists():
        return out
    for line in CODEX.read_text(encoding='utf-8-sig').splitlines()[1:]:
        p = line.split('|')
        if len(p) >= 4 and p[1] == 'ask':
            out[p[0]] = {'clue': p[2], '問': p[3]}
    return out

def _相關(q, r):
    dg = r.get('依賴圖') or {}
    return q['列'] == 'Q' or q['列'] in set(dg.get('所求列') or [])

def cmd_出題(paths):
    side = json.loads(T.SIDE.read_text(encoding='utf-8'))
    if not CACHE.exists():
        cmd_重編(paths)
    res = json.loads(CACHE.read_text(encoding='utf-8'))
    T.數字表v2 = True
    T._TAB.clear()
    cx = _codex()
    stat = {'首缺格': Counter(), 'A12': Counter()}
    plans = {'首缺格': {}, 'A12': {}}
    for key, r in res.items():
        if r.get('status') in ('ok', '沒回'):
            continue
        for name, fn in (('首缺格', 首缺格), ('A12', A12)):
            if key in cx:
                qs = [{'列': 'Q', '格': 'meaning', '問': cx[key]['問'] + f''' (source: "{cx[key]['clue']}")''', '來源': 'Codex A12 定點'}]
                stat[name]['Codex 定點題'] += 1
            else:
                qs = fn(r)
            plans[name][key] = qs
            st = stat[name]
            st['題'] += 1
            st['問格'] += len(qs)
            st['缺口總數'] += len(r.get('聚焦') or [])
            st['問的格在所求範圍'] += sum((_相關(q, r) for q in qs))
    same = sum((1 for k in plans['首缺格'] if plans['首缺格'][k] == plans['A12'][k]))
    files = {}
    for name, plan in plans.items():
        secs = []
        for key, qs in plan.items():
            t = T.出表(side['題'][key]['q'])
            ask = '\n'.join((f"- {q['列']} {q['格']}: {q['問']}" for q in qs))
            secs.append(f"## {key}\n{T.表文字(t)}\nYour round-1 table:\n```\n{res[key]['回覆'].strip()}\n```\nThe program asks ONE thing:\n{ask}\nReply with the full corrected table under ### {key} 填表 (change only what the question needs; keep every other row as it was).\n")
        head = T.說明.split('## Two filled examples')[0].replace(T.GPT_STEM.replace('題目', '回覆'), STEM.format(name).replace('題目', '回覆')) + '\n## Round 2\nEach problem shows your round-1 table and ONE question from the program. Answer it by correcting the table. New number ids may appear in the number table (numbers the program missed in round 1, e.g. ratios 4:11, $.50, 2/3rds, one-third); old ids did not change.\nRow ids Qx/Qb… (helper rows for the question sentence) are now accepted.\n\n'
        parts, cur = ([], head)
        for s in secs:
            if len((cur + s).encode('utf-8')) > 每份上限 and cur != head:
                parts.append(cur)
                cur = head + s
            else:
                cur += s
        parts.append(cur)
        names = []
        for i, txt in enumerate(parts, 1):
            stem = STEM.format(name)
            nm = T.GPT_DIR / (f'{stem}.md' if len(parts) == 1 else f'{stem}_{i}of{len(parts)}.md')
            nm.write_text(txt, encoding='utf-8')
            names.append((nm.name, len(txt.encode('utf-8'))))
        files[name] = names
    prev = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    prev['第2輪題包'] = {'說明': '初始快取＝第 1 輪 GPT 回覆用新編譯器＋v2 數字表重編後仍拒的題；兩策略每題都只問 1 格；Codex A12 對照的 14 題（ask）兩份都用 Codex 的定點問法。', '統計': {k: dict(v) | {'所求相關比例': round(v['問的格在所求範圍'] / max(v['問格'], 1), 3)} for k, v in stat.items()}, '兩策略問同一格的題': same, '檔': files, '計畫': plans}
    OUT.write_text(json.dumps(prev, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(prev['第2輪題包']['統計'], ensure_ascii=False), '同格', same, files)

def cmd_匯入(name, paths):
    import 讀法修補 as Mx
    S = Mx.setup()
    side = json.loads(T.SIDE.read_text(encoding='utf-8'))
    side351 = T._載351()
    res1 = json.loads(CACHE.read_text(encoding='utf-8'))
    plan = json.loads(OUT.read_text(encoding='utf-8'))['第2輪題包']['計畫'][name]
    rep = T.解析回覆('\n'.join((Path(p).read_text(encoding='utf-8') for p in paths)))
    T.數字表v2 = True
    T._TAB.clear()
    frozen = {}
    for key in plan:
        ans = rep.get(key)
        if not ans or not T.解析表(ans):
            frozen[key] = {'status': '沒回'}
            continue
        frozen[key] = T.跑(T.出表(side['題'][key]['q']), T.解析表(ans)) | {'回覆': ans}
    gold = S.X.load_gold()
    c, ids = (Counter(), defaultdict(list))
    for key, r in frozen.items():
        j = _judge(r, side['題'][key], gold, S, side351)
        r['判'] = j
        c[j] += 1
        if j in ('對', '錯'):
            ids['救' if j == '對' else '新錯'].append(key)
        if j == '對' and side['題'][key]['批'] != '變形':
            sys.path.insert(0, str(HERE / '校正卡'))
            import 校正卡
            校正卡.自動登記(key, side['題'][key]['lines'], r['lines'], f'#352 填表第2輪 {name}', '視窗GPT 填表', '#352填表第2輪', 檔='資訊句/填表讀題/result_第2輪.json「第2輪判分」')
    prev = json.loads(OUT.read_text(encoding='utf-8'))
    prev.setdefault('第2輪判分', {})[name] = {'統計': dict(c), '救': ids['救'], '新錯': ids['新錯'], '舊對變錯': '不適用（第 2 輪只問第 1 輪被拒的題，舊對的題沒有重問）', '原因表': 原因表(frozen), '逐題': frozen}
    OUT.write_text(json.dumps(prev, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(name, dict(c), '救', ids['救'], '新錯', ids['新錯'])
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--重編', nargs='+')
    ap.add_argument('--出題', nargs='+')
    ap.add_argument('--匯入', nargs='+')
    a = ap.parse_args()
    if a.重編:
        cmd_重編(a.重編)
    elif a.出題:
        cmd_出題(a.出題)
    elif a.匯入:
        cmd_匯入(a.匯入[0], a.匯入[1:])
