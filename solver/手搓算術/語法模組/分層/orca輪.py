# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 候選規則產生器 as C
出夾 = C.出夾
每輪上限 = 10
罰 = 10
_原試 = C._試
推進記 = collections.defaultdict(list)
當前 = [None]

def _試包(c, q, g, k):
    結, q新, 新卡 = _原試(c, q, g, k)
    if 結 == '推進':
        推進記[當前[0]].append((c, q新, 新卡))
        return ('推進*', q新, 新卡)
    return (結, q新, 新卡)
C._試 = _試包
_改快 = {}

def 改寫(q, 收):
    鍵 = (q, tuple(((c['id'], c.get('句型'), tuple(c.get('除外詞') or ())) for c in 收)))
    if 鍵 not in _改快:
        for c in 收:
            x = C.觸發(c, q)
            if x is not None:
                q = x[0]
        _改快[鍵] = q
    return _改快[鍵]
_解快 = {}

def 解(q):
    if q not in _解快:
        _解快[q] = C.解(q)
    return _解快[q]

def 層解(q, 收, r0):
    if r0.get('欄') != '拒':
        return r0
    前 = [c for c in 收 if not c.get('後備')]
    if len(前) < len(收):
        r = 層解(q, 前, r0)
        if r.get('欄') == '主':
            return r
    q2 = 改寫(q, 收)
    if q2 == q:
        return r0
    r = 解(q2)
    return r if r.get('欄') == '主' else r0

def 臂差(題們, 收, c, 原):
    import 等價檢查 as 對拍
    import 規則驗收
    觸 = []
    for 號, q, g in 題們:
        if C.觸發(c, 改寫(q, 收)) is not None:
            觸.append((號, q, g))
    if not 觸:
        return {'觸發': 0, '救': [], '差': [], '狀態': '無觸發'}
    舊, 新, 標 = ({}, {}, {})
    for 號, q, g in 觸:
        if 號 not in 原:
            原[號] = 解(q)
        r舊 = 層解(q, 收, 原[號])
        r新 = 層解(q, 收 + [c], 原[號])
        舊[號], 新[號], 標[號] = (C._行(r舊, q), C._行(r新, q), g)
    頭 = {'格式': 對拍.SCHEMAS['快照'], '版': C.版(), '口徑': C.口徑()}
    S舊, S新 = (dict(頭, 題=舊), dict(頭, 題=新))
    救 = [號 for 號 in 標 if 舊[號]['欄'] == '拒' and C.答對(新[號], 標[號])]
    if 救:
        期望 = {'格式': '補答期望-v1', '口徑': 頭['口徑'], '題': {號: {'題面SHA256': 舊[號]['題面SHA256'], '答': str(Fraction(str(標[號]).replace(',', ''))), '路': 新[號]['路']} for 號 in 救}}
        r = 規則驗收.補答(S舊, S新, 期望)
        return {'觸發': len(觸), '救': r.get('已驗補答') or [], '差': [x['題號'] for x in r.get('範圍外差異') or []], '狀態': r['狀態']}
    d = 對拍.compare_traces(S舊, S新)
    return {'觸發': len(觸), '救': [], '差': [x['題號'] for x in d.get('差異') or []], '狀態': d['狀態']}
_尺 = {}

def 外尺題(尺):
    if 尺 not in _尺:
        見 = set()
        _尺[尺] = ([(號, q, g) for 號, q, g, _s in C._引擎().題集(尺) if not (號 in 見 or 見.add(號))], {})
    return _尺[尺]

def 合鍵(c):
    return (c['拼法'], c['觸發詞'], c['句型'], c['右'])

def 試一題(號, q, g, 卡們, 試記, 深度, 推進前=None):
    當前[0] = 號
    if 深度 == 2:
        c1, q新, 新卡 = 推進前
        out = []
        for c2 in 試一題(號 + '#2', q新, g, 新卡 or [], 試記, 1):
            組 = {'拼法': c1['拼法'] + '+' + c2['拼法'], '組件': [c1, c2], '觸發詞': c1['觸發詞'] + '＋' + c2['觸發詞'], '左說': c1['左說'] + '＋' + c2['左說'], '句型': c1['句型'] + '＋' + c2['句型'], '右': c1['右'] + '＋' + c2['右'], '依據': c1['依據'] + '；' + c2['依據'], '上位族': c1['上位族'] + '＋' + c2['上位族'], '共用動作': c1['共用動作'] + '＋' + c2['共用動作'], '卡住句': c1['卡住句'], '句序': c1['句序'], '細': '', '說明': '組合：' + c1['說明'] + '；' + c2['說明']}
            x = C.觸發(組, q)
            if x and C.答對(解(x[0]), g):
                out.append(組)
        return out
    out = []
    if 卡們:
        c, 結, _q, _k = C._拼一層(號, q, g, 卡們, 試記, [])
        if c is not None and 結 == '對':
            out.append(c)
        out += C.拼de(號, q, g, 卡們, 試記)
    out += C.拼fg(號, q, g, 卡們, 試記)
    return out

def 主線解壓():
    try:
        sys.path.insert(0, str(C.團隊))
        import 團隊參數
        return '1' if int(團隊參數.get('子句解壓_開', 1)) else '0'
    except Exception:
        return '1'

def 附取(基線檔):
    p = C.工作夾 / 基線檔.replace('基線_', '附_', 1)
    try:
        return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError):
        return {}

def 三類(號們, 附, 疑壞, 分歧=None):
    號們 = set(號們)
    歧 = sorted((號 for 號 in 號們 if (附.get(號) or {}).get('雙解') or 號 in (分歧 or {})))
    矛 = sorted((號 for 號 in 號們 if (附.get(號) or {}).get('矛盾')))
    壞 = sorted(號們 & set(疑壞))
    return {'標答壞': len(壞), '歧義': len(歧), '歧義中拼法分歧': len(號們 & set(分歧 or {})), '題文矛盾': len(矛), '例': {'標答壞': 壞[:5], '歧義': 歧[:5], '題文矛盾': 矛[:5]}}

def _差數(c):
    return len((c.get('orca') or {}).get('差') or []) + sum((v.get('差', 0) for v in (c.get('外尺') or {}).values()))

def 反向偵測(批, 候們, 標, 跳過):
    import orca存疑
    題候 = collections.defaultdict(list)
    for c in 候們:
        for 號 in c.get('原救題') or []:
            題候[號].append(c)
    新 = []
    for 號, cs in 題候.items():
        if 號 in 跳過 or not all((c.get('狀態') == '待人修' and _差數(c) >= 3 and (not c.get('長尾正常')) and (c['拼法'] in 怪拼) for c in cs)):
            continue
        證 = [{'id': c['id'], '拼法': c['拼法'], '說明': c['說明'][:60], '範圍外差': _差數(c), '差例': (c.get('orca') or {}).get('差', [])[:3]} for c in cs]
        if orca存疑.標疑壞(批, 號, 標[號], 證):
            新.append(號)
        跳過.add(號)
    return 新
敗檔 = 出夾 / '失敗簽名.jsonl'

def 敗載():
    return [json.loads(l) for l in open(敗檔, encoding='utf-8') if l.strip()] if 敗檔.exists() else []

def 敗中(c, 敗們):
    for f in 敗們:
        if f['觸發詞'] != c['觸發詞'] or f['右'] != c['右']:
            continue
        if f['拼法'] == c['拼法'] and (f['句型'] == c['句型'] or f.get('窄')):
            return f
        if c['拼法'] == 'b寬' and f['拼法'] == 'b':
            return f
    return None

def 敗記(c, 門, 批):
    x = {k: c.get(k) for k in ('拼法', '觸發詞', '句型', '右')}
    x.update(窄=bool(c.get('窄')), 門=門, 批=批, id=c.get('id'), 差例=(c.get('orca') or {}).get('差', [])[:3], 時間=time.strftime('%Y-%m-%d %H:%M'))
    with open(敗檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(x, ensure_ascii=False) + '\n')

def 可窄(c):
    if c.get('組件'):
        return all((可窄(x) for x in c['組件']))
    return c['拼法'] in ('a', 'b', 'b寬') and c.get('細') and (c['細'] != c['句型'])

def 撞排除(c, 層, 排除號, 文, 反例池):
    撞 = [號 for 號 in 排除號 if 號 in 文 and C.觸發(c, 改寫(文[號], 層)) is not None]
    for t in 反例池:
        x = C.觸發(c, t)
        if x is None:
            continue
        r0 = 解(t)
        if r0.get('欄') == '拒' and 解(x[0]).get('欄') == '主':
            撞.append('反例:' + t[:50])
    return 撞
怪拼 = ('a', 'b', 'b寬')

def 找例外(救文們, 差文們, 上限=2):
    詞 = lambda s: set((w for w in re.findall('[a-z]+', s.lower()) if len(w) > 2))
    救詞 = set().union(*[詞(t) for t in 救文們]) if 救文們 else set()
    剩 = [詞(t) for t in 差文們]
    選 = []
    while 剩 and len(選) < 上限:
        計 = collections.Counter((w for s in 剩 for w in s if w not in 救詞))
        if not 計:
            return None
        w = max(計, key=lambda k: (計[k], k))
        選.append(w)
        剩 = [s for s in 剩 if w not in s]
    return 選 if not 剩 else None

def 交叉(試記):
    對, 錯 = (collections.defaultdict(set), collections.defaultdict(set))
    for x in 試記:
        號 = x['題號'].split('#')[0]
        族 = x['拼法'].replace('寬', '')
        if x['結'] == '對':
            對[號].add(族)
        elif x['結'] == '錯':
            錯[號].add(族)
    高 = {號 for 號 in 對 if len(對[號]) >= 2 and (not 錯[號])}
    分 = {號: {'對': sorted(對[號]), '錯': sorted(錯[號] - 對[號])} for 號 in 對 if 錯[號] - 對[號]}
    return (高, 分)

def 驗(批, 前=None):
    import os
    import orca池
    import orca存疑
    t0 = time.time()
    批 = orca池.分配(f'驗前{前}' if 前 else '驗', 批, 前)
    C.題集名[0] = f'orca批{批}' + (f'前{前}' if 前 else '')
    C.基線解壓[0] = 主線解壓()
    os.environ['子句解壓'] = C.基線解壓[0]
    題們4, 快照 = C.刷()
    附 = 附取(f"基線_{快照['版']}_{C.口徑()[:8]}.json")
    近 = orca池.近似封存(批)
    計 = collections.Counter()
    錯們, 拒們 = ([], [])
    for 號, q, g, _s in 題們4:
        r = 快照['題'][號]
        if r['欄'] == '主':
            if C.答對(r, g):
                計['對'] += 1
            else:
                計['錯'] += 1
                錯們.append({'題號': 號, '引擎答': r.get('答'), 'Orca標答': g, '路': r.get('路'), '基線': f"驗 {快照['版']}"})
        elif r['欄'] == '拒':
            計['拒'] += 1
            if 號 not in 近:
                拒們.append({'題號': 號, '批': 批, '拒因': (r.get('拒因') or '')[:80]})
        else:
            計[r['欄']] += 1
    新錯 = orca存疑.記錯答(批, 錯們)
    池檔 = Path(orca池.HERE) / 'orca池_逆推題池.jsonl'
    有 = {json.loads(l)['題號'] for l in open(池檔, encoding='utf-8') if l.strip()} if 池檔.exists() else set()
    加 = [x for x in 拒們 if x['題號'] not in 有]
    with open(池檔, 'a', encoding='utf-8') as f:
        for x in 加:
            f.write(json.dumps(dict(x, 時間=time.strftime('%Y-%m-%d %H:%M')), ensure_ascii=False) + '\n')
    類 = 三類([x[0] for x in 題們4], 附, orca存疑.跳過們())
    帳 = {'時間': time.strftime('%Y-%m-%d %H:%M'), '批': 批, '前': 前, '題數': len(題們4), '版': 快照['版'], **{k: 計[k] for k in ('對', '錯', '拒')}, '通報': 計['通報'], '錯答進存疑帳': 新錯, '拒答進題池': len(加), '近似封存不進題池': sum((1 for x in 題們4 if x[0] in 近)), '差題三類': 類, '秒': round(time.time() - t0)}
    with open(Path(orca池.HERE) / 'orca池_驗帳.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(帳, ensure_ascii=False) + '\n')
    print('驗 ' + json.dumps(帳, ensure_ascii=False), flush=True)
    return 帳

def 卡們取(號, q現, q原, r, 卡表0):
    if q現 == q原:
        return 卡表0.get(號) or []
    return C.卡住句(q現, r.get('拒因'))

def 跑(批, 最多輪=5, 最少輪=2, 接續=False):
    global 出夾
    t0 = time.time()
    if not 批:
        出夾 = C.工作夾 / '自測輪'
        出夾.mkdir(parents=True, exist_ok=True)
    C.題集名[0] = f'orca批{批}' if 批 else '自測'
    C.拼de開[0] = True
    C.鏈深 = 1
    C.基線解壓[0] = 主線解壓()
    import os
    os.environ['子句解壓'] = C.基線解壓[0]
    舊基 = sorted(C.工作夾.glob(f'基線_*_{C.口徑()[:8]}.json'), key=lambda p: p.stat().st_mtime) if 批 else []
    if 批:
        import orca池
        orca池.分配('逆推', 批)
    if 舊基 and time.time() - 舊基[-1].stat().st_mtime < 12 * 3600:
        import orca池
        題們4 = orca池.題集(批)
        快照 = json.load(open(舊基[-1], encoding='utf-8'))
        基線檔 = 舊基[-1].name
        print(f'① 沿用基線 {舊基[-1].name}', flush=True)
    else:
        題們4, 快照 = C.刷()
        基線檔 = f"基線_{快照['版']}_{C.口徑()[:8]}.json"
    附 = 附取(基線檔)
    import orca存疑
    跳過 = orca存疑.跳過們() if 批 else set()
    疑壞 = []
    貢 = collections.defaultdict(lambda: collections.Counter())
    敗們 = 敗載()
    排除號, 反例池, 分歧全 = (set(), [], {})
    巡 = collections.Counter()
    近 = set()
    if 批:
        import orca池
        近 = orca池.近似封存(批)
    題們 = [(號, q, g) for 號, q, g, _s in 題們4 if 號 not in 近]
    文 = {號: q for 號, q, _g in 題們}
    標 = {號: g for 號, _q, g in 題們}
    原 = {號: {**快照['題'][號], '答': 快照['題'][號]['答']} for 號 in 文}
    計0 = collections.Counter((r['欄'] for r in 原.values()))
    主對0 = sum((1 for 號 in 文 if C.答對(原[號], 標[號])))
    拒0 = [號 for 號 in 文 if 原[號]['欄'] == '拒']
    print(f"① orca批{批} 基線：主 {計0['主']}（合 Orca 標答 {主對0}）／通報 {計0['通報']}／拒 {計0['拒']}（{time.time() - t0:.0f} 秒）", flush=True)
    卡表0 = C.卡表取(拒0, 文, 快照)
    代指 = C.代指統計(拒0, 卡表0)
    print(f'② 卡住句表完成；代指段統計 {代指}', flush=True)
    收檔 = 出夾 / f'orca收_批{批}.jsonl'
    帳檔 = 出夾 / 'orca輪帳.jsonl'
    收 = [json.loads(l) for l in open(收檔, encoding='utf-8') if l.strip()] if 接續 and 收檔.exists() else []
    累提, 累收 = (0, len(收))
    import 候選層
    底 = [c for c in 候選層.規則們() if c['id'] not in {x['id'] for x in 收}] if 批 else []
    底號 = {c['id'] for c in 底}
    收 = 底 + 收
    print(f'② 底層（已准上線）{len(底)} 條：{sorted(底號)}', flush=True)
    解答們 = {}
    老計 = collections.Counter()
    輪 = 0
    深度 = 1
    上輪推進 = {}
    while 輪 < 最多輪:
        輪 += 1
        t1 = time.time()
        現, 現文 = ({}, {})
        for 號 in 拒0:
            現文[號] = 改寫(文[號], 收)
            現[號] = 層解(文[號], 收, 原[號])
        現拒全 = [號 for 號 in 拒0 if 現[號]['欄'] == '拒']
        現拒 = [號 for 號 in 現拒全 if 號 not in 跳過]
        層救 = sum((1 for 號 in 拒0 if C.答對(現[號], 標[號])))
        試記, 草 = ([], [])
        推進記.clear()
        if 深度 == 1:
            for n, 號 in enumerate(現拒, 1):
                卡們 = 卡們取(號, 現文[號], 文[號], 現[號], 卡表0)
                for c in 試一題(號, 現文[號], 標[號], 卡們, 試記, 1):
                    c['救題'] = [號]
                    草.append(c)
                if n % 100 == 0:
                    print(f"   輪{輪} 深1 試 {n}/{len(現拒)}：差一條 {len({c['救題'][0] for c in 草})} 題（{time.time() - t1:.0f} 秒）", flush=True)
            上輪推進 = {號: v[0] for 號, v in 推進記.items() if 號 in set(現拒)}
        else:
            for n, (號, 前) in enumerate(上輪推進.items(), 1):
                if 號 not in 現拒:
                    continue
                for c in 試一題(號, 現文[號], 標[號], [], 試記, 2, 推進前=前):
                    c['救題'] = [號]
                    草.append(c)
        試題 = {x['題號'].split('#')[0] for x in 試記}
        差一條 = {c['救題'][0] for c in 草}
        各拼 = {}
        for p in sorted({x['拼法'] for x in 試記}, key=len):
            xs = [x for x in 試記 if x['拼法'] == p]
            各拼[p] = {'試題': len({x['題號'] for x in xs}), '推進題': len({x['題號'] for x in xs if x['結'] in ('推進', '推進*')}), '對題': len({x['題號'] for x in xs if x['結'] == '對'})}
        合 = {}
        for c in 草:
            k = 合鍵(c)
            if k in 合:
                合[k]['救題'] = sorted(set(合[k]['救題']) | set(c['救題']))
            else:
                合[k] = c
        候們 = list(合.values())
        for n, c in enumerate(候們, 1):
            c['id'] = f'orca{批}-輪{輪}-{n:03d}'
            c['開關'] = f"候選規則_{c['id']}"
            c['原救題'] = list(c['救題'])
            貢[c['拼法']]['候選'] += 1
        累提 += len(候們)
        print(f'③ 輪{輪}（深度 {深度}）：現拒 {len(現拒)}、試 {len(試題)} 題、差一條 {len(差一條)} 題、候選 {len(候們)} 條；各拼法 {各拼}', flush=True)
        orca題 = [(號, 文[號], 標[號]) for 號 in 拒0]
        高, 分 = 交叉(試記)
        巡['高信心題'] += len(高)
        巡['分歧題'] += len(set(分) - set(分歧全))
        分歧全.update(分)
        for c in 候們:
            c['交叉'] = {'高信心': sorted(set(c['原救題']) & 高), '分歧': sorted(set(c['原救題']) & set(分))}
            f = 敗中(c, 敗們)
            if f:
                c['狀態'], c['待人修因'], c['敗中'] = ('待人修', [f"失敗約束：{f['拼法']}｜{f['觸發詞']}→{f['右']} 已在 {f.get('id')} 因 {f.get('門')} 失敗"], True)
                巡['失敗約束跳過'] += 1
                continue
            d = 臂差(orca題, 收, c, 原)
            c['orca'] = d
            c['分數'] = len(d['救']) - 罰 * len(d['差'])
        候們.sort(key=lambda c: (-c.get('分數', -10 ** 9), -len((c.get('orca') or {}).get('救') or [])))
        本收 = []
        for c in 候們:
            因 = []
            if c.get('敗中'):
                continue
            if len(本收) >= 每輪上限:
                c['狀態'], c['待人修因'] = ('待人修', ['本輪已收滿 10 條'])
                continue
            d = 臂差(orca題, 收 + 本收, c, 原) if 本收 else c['orca']
            c['orca'] = d
            if not d['救']:
                c['狀態'], c['待人修因'] = ('待人修', ['已收層上救 0 題（被先收的規則蓋掉或換讀不對）'])
                continue
            if d['差'] and 可窄(c):
                w = C.窄(c)
                巡['窄化試'] += 1
                撞 = 撞排除(w, 收 + 本收, 排除號 | set(d['差']), 文, 反例池)
                if 撞:
                    c['窄化'] = f'窄化仍撞排除集 {len(撞)}：{撞[:3]}'
                else:
                    d2 = 臂差(orca題, 收 + 本收, w, 原)
                    c['窄化'] = f"窄化救 {len(d2['救'])} 差 {len(d2['差'])}"
                    if d2['救'] and (not d2['差']):
                        巡['窄化過'] += 1
                        排除號 |= set(d['差'])
                        c.update(w)
                        c['orca'] = d = d2
            if d['差']:
                層 = 收 + 本收
                改壞 = []
                for 號 in d['差'][:20]:
                    r前, r後 = (層解(文[號], 層, 原[號]), 層解(文[號], 層 + [c], 原[號]))
                    類 = '碰撞' if r前.get('欄') == '主' else '長尾'
                    誰 = [x['id'] for x in 層 if C.觸發(x, 文[號]) is not None] if 類 == '碰撞' else []
                    改壞.append({'題號': 號, '類': 類, '原答者': 誰 or ([r前.get('路')] if 類 == '碰撞' else []), '前': [r前.get('欄'), str(r前.get('答'))], '後': [r後.get('欄'), str(r後.get('答'))], '標答': 標[號]})
                類們 = {x['類'] for x in 改壞}
                c['長尾'] = {'類': '＋'.join(sorted(類們, key=['碰撞', '長尾'].index)), '改壞': 改壞, '修': []}
                if '碰撞' in 類們:
                    c2 = dict(c, 後備=True)
                    d2 = 臂差(orca題, 層, c2, 原)
                    c['長尾']['後備後'] = {'救': len(d2['救']), '差': len(d2['差'])}
                    if d2['救'] and len(d2['差']) < len(d['差']):
                        c.update(c2)
                        c['orca'] = d = d2
                        c['長尾']['修'].append('後備')
                if d['差'] and c['拼法'] not in 怪拼:
                    w = 找例外([改寫(文[x], 層) for x in d['救']], [改寫(文[x], 層) for x in d['差']])
                    c['長尾']['例外詞'] = w
                    if w:
                        c2 = dict(c, 除外詞=w)
                        d2 = 臂差(orca題, 層, c2, 原)
                        c['長尾']['例外後'] = {'救': len(d2['救']), '差': len(d2['差'])}
                        if d2['救'] and (not d2['差']):
                            c.update(c2)
                            c['orca'] = d = d2
                            c['長尾']['修'].append('除外詞')
            if d['差']:
                排除號 |= set(d['差'])
                因.append(f"orca 範圍外變動 {len(d['差'])} 題 {d['差'][:3]}")
            elif 排除號 or 反例池:
                撞 = 撞排除(c, 收 + 本收, set(), 文, 反例池)
                if 撞:
                    巡['撞排除擋'] += 1
                    因.append(f'反例回灌：觸發排除集合 {len(撞)} 題 {撞[:3]}')
            if c['交叉']['分歧']:
                巡['分歧降級'] += 1
                因.append(f"多拼法分歧：{[(號, 分[號]) for 號 in c['交叉']['分歧'][:2]]}")
            q0 = 改寫(文[d['救'][0]], 收 + 本收)
            卡 = C.造卡(c, q0, 標[d['救'][0]])
            c['卡'], 卡因 = C.驗卡(c, 卡)
            因 += 卡因
            缺卡 = [x for x in c['卡'] if x['類'] == '換數字' and (not x.get('題'))]
            if 缺卡 and 批:
                if not 解答們:
                    import orca池
                    解答們.update(orca池.解答(批))
                範圍外 = [x['題'] for x in c['卡'] if x['類'] == '反例' and x.get('題')]
                範圍外 += [文[號] for 號 in 現拒 if 號 not in d['救'] and C.觸發(c, 改寫(文[號], 收 + 本收)) is None][:1]
                老卡, 摘 = (None, {})
                for 號0 in d['救'][:4]:
                    老卡, 摘 = C.老師卡對照(c, 號0, 改寫(文[號0], 收 + 本收), 標[號0], 解答們.get(號0), 範圍外)
                    摘 = dict(摘, 種子=號0)
                    if 老卡:
                        break
                c['老師卡對照'] = 摘
                老計['試'] += 1
                老計[摘.get('狀態', '?')] += 1
                if 老卡:
                    c['卡'] = [老卡 if x is 缺卡[0] else x for x in c['卡']]
                    因 = [x for x in 因 if not x.startswith('換數字卡')]
            if not any((x['類'] == '換數字' and x.get('過') for x in c['卡'])):
                因.append('換數字卡沒過或造不出：' + '；'.join((x.get('缺因', '') for x in c['卡'] if x['類'] == '換數字' and x.get('缺因'))) + (f"；老師卡對照 {c['老師卡對照'].get('狀態')}" if c.get('老師卡對照') else ''))
            外 = {}
            if not 因:
                for 尺 in C.外尺們:
                    尺題, 尺原 = 外尺題(尺)
                    C.題集名[0] = 尺
                    try:
                        外[尺] = 臂差(尺題, 收 + 本收, c, 尺原)
                    finally:
                        C.題集名[0] = f'orca批{批}' if 批 else '自測'
                    if 外[尺]['差']:
                        因.append(f"外尺 {尺} 範圍外變動 {len(外[尺]['差'])} 題 {外[尺]['差'][:3]}")
            c['外尺'] = {k: {'觸發': v['觸發'], '救': len(v['救']), '差': len(v['差'])} for k, v in 外.items()}
            救 = len(d['救']) + sum((len(v['救']) for v in 外.values()))
            錯 = len(d['差']) + sum((len(v['差']) for v in 外.values()))
            c['淨效益'] = {'救': 救, '錯': 錯, '過': 錯 * 罰 <= 救}
            if not c['淨效益']['過']:
                因.append(f'淨效益不過：錯 {錯} ＞ 救 {救}/10')
            c['救題'] = d['救']
            反例池 += [x['題'] for x in c.get('卡') or [] if x.get('類') == '反例' and x.get('題') and (x['題'] not in 反例池)]
            L = c.get('長尾')
            if L and (any((x['類'] == '換數字' and x.get('過') for x in c['卡'])) and c['拼法'] not in 怪拼 or '碰撞' in L['類']):
                c['長尾正常'] = True
                修好 = bool(L['修']) and (not 因)
                巡[f"帳:{L['類']}"] += 1
                巡[f"帳修好:{L['類']}"] += 修好
                with open(出夾 / '長尾反例帳.jsonl', 'a', encoding='utf-8') as f:
                    f.write(json.dumps({'id': c['id'], '來源': f'orca輪 批{批}（大題庫逆推線第三任）', '時間': time.strftime('%Y-%m-%d %H:%M'), '類': L['類'], '拼法': c['拼法'], '說明': c['說明'], '句型': c['句型'], '救題': d['救'], '改壞': L['改壞'], '修法': L['修'], '例外詞': L.get('例外詞'), '後備後': L.get('後備後'), '例外後': L.get('例外後'), '修好重過三道門': 修好, '其他因': 因[:3]}, ensure_ascii=False) + '\n')
            if 因:
                c['狀態'], c['待人修因'] = ('待人修', 因)
                門 = '範圍外差' if d['差'] else '外尺差' if any((v['差'] for v in (c.get('外尺') or {}).values())) else '淨效益' if not c['淨效益']['過'] else None
                if 門 and 批:
                    敗記(c, 門, 批)
                    敗們.append({**{k: c.get(k) for k in ('拼法', '觸發詞', '句型', '右', 'id')}, '窄': bool(c.get('窄')), '門': 門})
            else:
                c['狀態'], c['待人修因'] = ('可上線', [])
                c['信心'] = '高' if c['交叉']['高信心'] else '一般'
                本收.append(c)
            print(f"   ⑤ {c['id']} [{c['拼法']}] {c['說明'][:70]}｜救 {len(d['救'])}｜差 {len(d['差'])}｜外尺 {c['外尺']}｜{c['狀態']} {因[:1]}", flush=True)
        本疑 = 反向偵測(批, 候們, 標, 跳過) if 批 else []
        疑壞 += 本疑
        if 本疑:
            print(f"   ⑤' 差題反向偵測：標答疑壞 {len(本疑)} 題 {本疑[:5]}", flush=True)
        for c in 本收:
            貢[c['拼法']]['收'] += 1
            貢[c['拼法']]['救'] += len(c['救題'])
        欄 = ('id', '拼法', '句型', '觸發詞', '左說', '右', '說明', '依據', '救題', '原救題', '交叉', '窄化', '信心', '敗中', '窄', '長尾', '長尾正常', '除外詞', '後備', '分數', 'orca', '外尺', '淨效益', '卡', '狀態', '待人修因', '開關', '卡住句', '組件', '條目', '上位族', '共用動作', '老師卡對照')
        with open(出夾 / f'orca輪_批{批}_輪{輪}.jsonl', 'w', encoding='utf-8') as f:
            for c in 候們:
                f.write(json.dumps({k: c.get(k) for k in 欄}, ensure_ascii=False, default=str) + '\n')
        收 += 本收
        累收 += len(本收)
        with open(收檔, 'w', encoding='utf-8') as f:
            for c in 收:
                if c['id'] not in 底號:
                    f.write(json.dumps({k: c.get(k) for k in 欄}, ensure_ascii=False, default=str) + '\n')
        帳 = {'時間': time.strftime('%Y-%m-%d %H:%M'), '批': f'orca批{批}', '輪': 輪, '深度': 深度, '版': 快照['版'], '基線': {'主': 計0['主'], '主合標答': 主對0, '拒': 計0['拒']}, '輪初已收層救': 層救, '現拒': len(現拒), '試題數': len(試題), '差一條題數': len(差一條), '候選條數': len(候們), '收條數': len(本收), '救題數': len({x for c in 本收 for x in c['救題']}), '範圍外變動數': sum((len(c['orca']['差']) + sum((v['差'] for v in (c.get('外尺') or {}).values())) for c in 本收)), '累計收': 累收, '累計提': 累提, '累計自學率': f'{累收}/{累提}' if 累提 else '0/0', '各拼法': 各拼, '收': [c['id'] + '｜' + c['說明'][:60] for c in 本收], '底層': sorted(底號), '老師卡對照': dict(老計), '跳過疑壞': len(現拒全) - len(現拒), '本輪標答疑壞': 本疑, '巡查累計': dict(巡), '排除集合': len(排除號), '反例池': len(反例池), '各拼收': {p: {'收': sum((1 for c in 本收 if c['拼法'] == p)), '救': sum((len(c['救題']) for c in 本收 if c['拼法'] == p))} for p in sorted({c['拼法'] for c in 本收})}, '近似封存剔除': len(近), '基線子句解壓': C.基線解壓[0], '秒': round(time.time() - t1)}
        老計.clear()
        with open(帳檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(帳, ensure_ascii=False) + '\n')
        print(f"⑥ 輪帳 {json.dumps({k: 帳[k] for k in ('輪', '深度', '試題數', '差一條題數', '收條數', '救題數', '範圍外變動數', '累計自學率', '秒')}, ensure_ascii=False)}", flush=True)
        if not 本收:
            if 深度 == 1 and 上輪推進:
                深度 = 2
                continue
            break
        else:
            深度 = 1
    終 = {號: 層解(文[號], 收, 原[號]) for 號 in 文}
    終救 = sum((1 for 號 in 拒0 if C.答對(終[號], 標[號])))
    終計 = collections.Counter((r['欄'] for r in 終.values()))
    底層救 = sum((1 for 號 in 拒0 if C.答對(層解(文[號], 底, 原[號]), 標[號]))) if 底 else 0
    終主對 = sum((1 for 號 in 文 if C.答對(終[號], 標[號])))
    摘 = {'時間': time.strftime('%Y-%m-%d %H:%M'), '批': f'orca批{批}', '輪數': 輪, '基線': dict(計0), '基線主合標答': 主對0, '已收': len(收) - len(底), '底層': sorted(底號), '底層救': 底層救, '已收層救': 終救, '已收層後': dict(終計), '已收層後主合標答': 終主對, '代指段統計': 代指, '累計自學率': f'{累收}/{累提}' if 累提 else '0/0', '近似封存剔除': len(近), '基線子句解壓': C.基線解壓[0], '差題三類': 三類(文, 附, set(疑壞) | {x for x in 跳過 if x in 文}, 分歧全), '各拼貢獻': {p: dict(v) for p, v in sorted(貢.items())}, '巡查': dict(巡), '拼法分歧例': dict(list(分歧全.items())[:5]), '基線檔': 基線檔, '秒': round(time.time() - t0)}
    (出夾 / f'orca批{批}_摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    自學率記(摘, 累提, 累收, 終救)
    print('⑦ 摘要 ' + json.dumps(摘, ensure_ascii=False), flush=True)

def 自學率記(摘, 提, 收, 救):
    p = 出夾 / '自學率.jsonl'
    日 = time.strftime('%Y-%m-%d')
    舊 = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if p.exists() else []
    鑰 = (日, 摘['批'])
    前列 = next((x for x in 舊 if (x.get('日期'), x.get('題集', '隨機開發')) == 鑰), {})
    列 = {'日期': 日, '題集': 摘['批'], '拒答題': 摘['基線'].get('拒'), '提出': 提, '自提自驗可上線': 收, '救題': 救, '輪數': 摘['輪數'], '裁定開': 前列.get('裁定開', 0), '程式版': 'orca輪 v1'}
    舊 = [x for x in 舊 if (x.get('日期'), x.get('題集', '隨機開發')) != 鑰] + [列]
    p.write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 舊)), encoding='utf-8')

def _接服務(a):
    if '--本機' in a:
        return False
    sys.path.insert(0, str(C.MOD))
    import 服務量測
    檔 = 服務量測.連線檔(a)
    if not 檔 or 服務量測.服務在(檔) is None:
        if '--服務' in a:
            sys.exit('orca輪 驗 --服務：找不到常駐服務（引擎服務.py 啟動）')
        return False
    開關 = {x: True for x in C.引擎開關}
    遠們 = {}

    def 遠(解壓):
        k = '1' if 解壓 else C.基線解壓[0]
        if k not in 遠們:
            遠們[k] = 服務量測.遠端解(檔, None, dict(開關, 子句解壓=k == '1'))
        return 遠們[k]

    def 解(q, 解壓=False):
        try:
            return 遠(解壓)(q)
        except Exception as e:
            return {'答': None, '欄': '拒', '路': None, '步驟': [], '標記': [], '拒因': f'服務例外 {type(e).__name__}'}
    x = 遠(False)
    C.解 = 解
    C.版 = lambda: f'{x.程式版[:9]}r{x.規則版[:6]}'
    print(f'orca 驗：走常駐服務（程式 {x.程式版[:12]}／規則 {x.規則版[:12]}；--本機 改本程序跑）', flush=True)
    return True

def main():
    a = sys.argv[1:]
    if a and a[0] == '驗':
        批s = a[a.index('--批') + 1] if '--批' in a else '下'
        批 = None if 批s in ('下', 'next', 'auto') else int(批s)
        前 = int(a[a.index('--前') + 1]) if '--前' in a else None
        if not _接服務(a):
            try:
                sys.path.insert(0, str(C.團隊))
                import 排程守門
                排程守門.守門('orca驗', f"orca 驗 批{批s} 前{前 or '全'}（只引擎驗）", mb=900, 分=40)
            except SystemExit:
                raise
            except Exception as e:
                print('（排程守門 沒接上：', type(e).__name__, str(e)[:80], '）', flush=True)
        驗(批, 前)
        return
    if not a or a[0] != '跑':
        print(__doc__)
        return
    批 = int(a[a.index('--批') + 1]) if '--批' in a else 1
    try:
        sys.path.insert(0, str(C.團隊))
        import 排程守門
        排程守門.守門('orca輪', f'orca批{批} 逆推輪（候選規則產生器外層）', mb=1100, 分=90)
    except SystemExit:
        raise
    except Exception as e:
        print('（排程守門 沒接上：', type(e).__name__, str(e)[:80], '）', flush=True)
    跑(批, 最多輪=int(a[a.index('--輪') + 1]) if '--輪' in a else 5, 最少輪=int(a[a.index('--最少輪') + 1]) if '--最少輪' in a else 2, 接續='--接續' in a)
if __name__ == '__main__':
    main()
