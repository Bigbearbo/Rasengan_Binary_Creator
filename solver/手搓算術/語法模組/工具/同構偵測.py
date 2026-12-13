# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import os
import re
import sys
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
根 = HERE.parent
分層 = 根 / '分層'
白板 = 根.parents[2] / '白板'
索引檔 = 分層 / '同構_索引.json'
預設題集 = ('GPT新題_1207.jsonl', 'GPT外部回歸_1208.jsonl', 'GPT事件題_1208b.jsonl', 'GPT進階題_1208c.jsonl', 'GPT弱點變形_1208d.jsonl')
for _p in (HERE, 根 / '補積木小助手'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import 補積木小助手 as 積木
from 算式求值 import 逆推, 攤平, 樹字

def 開著():
    return os.environ.get('同構檢查', '1') != '0'

def 載題集(路):
    p = Path(路)
    if not p.is_absolute() and (not p.exists()):
        p = 分層 / p
    out = []
    for l in p.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        d = json.loads(l)
        號 = d.get('題號') or d.get('id')
        q = d.get('題目') or d.get('question')
        g = d.get('標答', d.get('answer'))
        if 號 and q:
            out.append({'集': p.stem, '號': 號, '題': q, '標': None if g is None else str(g), '歷史': str(d.get('Space答') or '')})
    return out

def 骨架(樹):
    if 樹 is None:
        return None
    樹 = 攤平(樹)
    if 樹[0] in ('floor', 'ceil'):
        return f'{樹[0]}(' + 積木.骨架(樹[1][0]) + ')'
    return 積木.骨架(樹)
_推 = None

def _推薦器():
    global _推
    if _推 is None:
        try:
            import 小助手推薦 as R
            _推 = (R, R.經驗特徵(R.讀經驗()))
        except Exception as e:
            _推 = (None, str(e))
    return _推

def 積木建議(sk, 題們=()):
    try:
        層, 元件, 塊, 說明, 介面 = 積木.判層(sk.replace('floor(', '').replace('ceil(', ''))
    except Exception:
        層, 元件, 塊, 說明, 介面 = ('—', '—', '—', '', '—')
    out = {'層': 層, '元件': 元件, '積木': 塊, '介面': 介面, '推薦': []}
    R, 特 = _推薦器()
    if R is None:
        return out
    for x in 題們:
        try:
            r = R.推薦(x['號'], '經驗', 特)
            out['推薦'].append(f"{x['號']}：{r['回話']}")
        except Exception:
            continue
        if len(out['推薦']) >= 2:
            break
    return out
_樣板名 = re.compile('(?<![\\w])((?:A1|A7|F2|G1|F1)[一二三四五六七八九十百零〇兩\\d]+|英文讀解_[^\\s，、：:；（）()]+)')

def 路線(r):
    路 = r.get('路') or '拒'
    字 = [str(x) for x in list(r.get('步驟') or ()) + list((r.get('讀解') or {}).get('過程', ()))]
    名們 = []
    for x in 字:
        if x.startswith('［倉鼠雙算］'):
            continue
        for m in _樣板名.finditer(x):
            名們.append(m.group(1))
    名們 = [x for x in 名們 if not x.endswith('守')]
    if not 名們:
        for x in r.get('觸發') or ():
            x = str(x)
            if x.startswith('英文讀解_') and (not x.endswith('守')):
                名們.append(x)
    樣 = 名們[-1] if 名們 else None
    if not 樣 and 路 == '英文讀解':
        讀法 = [str(x)[5:].split()[0] for x in r.get('觸發') or () if str(x).startswith('基本讀法 ')]
        if 讀法:
            樣 = '基本讀法·' + 讀法[-1]
    return f'{路}/{樣}' if 樣 else 路
_nlp = None

def nlp():
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load('en_core_web_sm')
    return _nlp
_主 = {'nsubj', 'nsubjpass', 'csubj'}
_受 = {'dobj', 'attr', 'oprd', 'dative'}

def _含數(span):
    return any((t.like_num or t.pos_ == 'NUM' or '/' in t.text for t in span))

def _介片(t):
    物 = [c for c in t.children if c.dep_ in ('pobj', 'pcomp')]
    if not 物:
        return f'介({t.lower_})'
    o = 物[0]
    頭 = '動名' if o.dep_ == 'pcomp' else '名'
    return f'介({t.lower_} ' + ('數 ' if _含數(list(o.subtree)) else '') + 頭 + ')'

def 句構(sent):
    root = sent.root
    件 = []
    for c in list(root.children) + [root]:
        if c is root:
            件.append((root.i, '動'))
            continue
        d = c.dep_
        if d in _主:
            角 = '主'
        elif d == 'expl':
            角 = '虛主'
        elif d in _受:
            角 = '受'
        elif d in ('acomp', 'xcomp', 'ccomp'):
            角 = '補' if d == 'acomp' else '從'
        elif d == 'prep':
            角 = _介片(c)
        elif d == 'advcl':
            角 = '狀從'
        elif d in ('advmod', 'npadvmod'):
            角 = '狀'
        elif d == 'conj':
            角 = '並'
        elif d == 'cc':
            角 = '連'
        elif d == 'punct':
            角 = c.text if c.text in ',;' else None
        else:
            角 = None
        if 角:
            起 = min((x.i for x in c.subtree)) if d not in ('conj', 'punct', 'cc') else c.i
            件.append((起, 角))
    件.sort()
    序 = [x for _, x in 件]
    標 = []
    if not sent.text.strip().endswith('?'):
        主位 = [c.i for c in root.children if c.dep_ in _主]
        受位 = [c.i for c in root.children if c.dep_ == 'dobj']
        有虛 = any((c.dep_ == 'expl' for c in root.children))
        if 主位 and 主位[0] > root.i and (not 有虛) and (root.lemma_ not in ('say', 'ask', 'reply')):
            標.append('主詞後置')
        elif not 主位 and (not 有虛) and any((c.dep_ == 'prep' and c.i < root.i for c in root.children)) and any((c.dep_ in ('attr', 'dobj', 'nsubj') and c.i > root.i for c in root.children)) and (root.lemma_ in ('be', 'lie', 'stand', 'sit', 'come', 'remain', 'hang', 'live')):
            標.append('主詞後置')
        if 主位 and 受位 and (受位[0] < 主位[0]):
            標.append('受詞前置')
        if 主位:
            for c in root.children:
                if c.dep_ == 'prep' and c.i < 主位[0] and _含數(list(c.subtree)):
                    標.append('前置介片含數')
                    break
    return (' '.join(序), 標)

def 題句構(q):
    doc = nlp()(q)
    out = []
    for s in doc.sents:
        if not s.text.strip():
            continue
        序, 標 = 句構(s)
        out.append({'句': s.text.strip(), '構': 序, '倒裝': 標})
    return out

def 跑題們(題們, 印=print):
    import 補規則 as B
    指 = B.版指紋()
    p = B.快取夾 / f'同構_{指[:16]}.jsonl'
    快 = {}
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                快[d['k']] = d['v']
    p.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for i, x in enumerate(題們):
        k = B._題指(x['題'])
        if k not in 快:
            try:
                r, _ = B.解一題(x['題'], 取讀解=True)
                v = {'答': None if r.get('答') is None else str(r['答']), '路線': 路線(r), '欄': r.get('欄')}
            except Exception as e:
                v = {'答': None, '路線': f'例外:{type(e).__name__}', '欄': '拒'}
            快[k] = v
            with open(p, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'k': k, 'v': v}, ensure_ascii=False) + '\n')
        x.update(快[k])
        x['判'] = B.外判(x['答'], x['標']) if x['標'] is not None else '—'
        if (i + 1) % 20 == 0:
            印(f'  …{i + 1}/{len(題們)}（{time.time() - t0:.0f}s）')
    return 題們

def _曾錯(x):
    return x['判'] == '錯' or '錯' in x.get('歷史', '')

def 分析(題們):
    for x in 題們:
        樹 = None
        if x['標'] not in (None, '拒'):
            try:
                樹 = 逆推(x['題'], x['標'])
            except Exception:
                樹 = None
        x['算式'] = 樹字(樹) if 樹 else None
        x['骨架'] = 骨架(樹) if 樹 else None
        try:
            x['句構'] = 題句構(x['題'])
        except Exception as e:
            x['句構'] = []
            x['句構錯'] = str(e)
    群 = collections.defaultdict(list)
    for x in 題們:
        if x['骨架']:
            群[x['骨架']].append(x)
    異路 = []
    for sk, xs in 群.items():
        路們 = sorted({x['路線'] for x in xs})
        if len(路們) >= 2:
            紅 = any((_曾錯(x) for x in xs)) and any((x['判'] == '對' and (not _曾錯(x)) for x in xs))
            異路.append({'骨架': sk, '紅': 紅, '路們': 路們, '題': xs, '建議': 積木建議(sk, xs)})
    異路.sort(key=lambda g: (not g['紅'], -len(g['題'])))
    倒 = [(x, s) for x in 題們 for s in x.get('句構', []) if s['倒裝']]
    return (群, 異路, 倒)

def _短(s, n=150):
    s = re.sub('\\s+', ' ', s)
    return s if len(s) <= n else s[:n] + '…'

def 寫報告(題們, 群, 異路, 倒, 集們, 秒):
    紅 = [g for g in 異路 if g['紅']]
    逆 = sum((1 for x in 題們 if x['骨架']))
    L = [f"# 同構異路（工具\\補規則.py 同構 產生；{time.strftime('%m-%d %H:%M')}；同構偵測一任）", '', '', '', f"- 題集：{'、'.join(集們)}；共 {len(題們)} 題（{秒:.0f}s）", f'- 算式骨架：逆推到參考算法 {逆} 題（題目數字＋標答 → 最簡四則；工具\\算式求值.逆推；骨架＝補積木小助手.骨架），骨架 {len(群)} 種', f'- 同構異路 {len(異路)} 群，其中 🔴（同骨架有對有錯；含題集記的 Space答 歷史錯）{len(紅)} 群', f"- 句構·倒裝 {len(倒)} 句，走 {len({x['路線'] for x, _ in 倒})} 條路線", '', '骨架讀法：N＝數字（分數、常數 1 也是 N）；sub(N,N)＝(1−分數)；加乘參數已排序、巢狀已攤平。路線＝引擎.解 的 路/樣板。', '建議積木＝補積木小助手.判層（層／世界元件／既有積木）；組內有正版卡的題另附 小助手推薦 候選（GPT 公開題沒有正版卡）。', '只通報；不改讀解器。', '', '## 同構異路（🔴 置頂）', '']
    for g in 異路:
        b = g['建議']
        L.append(f"### {('🔴 ' if g['紅'] else '')}`{g['骨架']}`（{len(g['題'])} 題；路線 {'、'.join(g['路們'])}）")
        L.append('')
        L.append(f"建議積木：{b['層']}｜元件 {b['元件']}｜積木 {b['積木']}｜介面 {b['介面']}" + ('｜小助手推薦 ' + '；'.join(b['推薦']) if b['推薦'] else ''))
        L.append('')
        L.append('| 題號 | 判 | 歷史 | 路線 | 參考算式 | 原句 |')
        L.append('|---|---|---|---|---|---|')
        for x in sorted(g['題'], key=lambda x: (not _曾錯(x), x['路線'])):
            L.append(f"| {x['號']} | {x['判']} | {x.get('歷史') or '—'} | {x['路線']} | {x['算式']} | {_短(x['題']).replace('|', '/')} |")
        L.append('')
    L += ['## 句構·倒裝（主詞後置／受詞前置／主詞前的介系詞片語含數字）', '', '給讀英文十八任做倒裝收編對照：同一種倒裝句走了哪些路線。', '']
    按構 = collections.defaultdict(list)
    for x, s in 倒:
        按構[tuple(s['倒裝']), s['構']].append((x, s))
    L.append('| 倒裝 | 句構骨架 | 題號 | 判 | 路線 | 句 |')
    L.append('|---|---|---|---|---|---|')
    for (標, 構), xs in sorted(按構.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        for x, s in xs:
            L.append(f"| {'＋'.join(標)} | `{構}` | {x['號']} | {x['判']} | {x['路線']} | {_短(s['句'], 110).replace('|', '/')} |")
    路計 = collections.Counter((x['路線'] for x, _ in 倒))
    L += ['', '倒裝句路線分布：' + '、'.join((f'{k} {v}' for k, v in 路計.most_common())), '']
    L += ['## 逆推不到（跳過）', '', '、'.join((x['號'] for x in 題們 if not x['骨架'])) or '—', '']
    (白板 / '同構異路.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    _換節(搶答節())

def 存索引(題們):
    idx = {'時間': time.strftime('%Y-%m-%d %H:%M'), '骨架': {}, '句構': {}}
    for x in 題們:
        e = {'號': x['號'], '路線': x['路線'], '判': x['判'], '題': _短(x['題'], 200)}
        if x['骨架']:
            idx['骨架'].setdefault(x['骨架'], []).append(e)
        for s in x.get('句構', []):
            idx['句構'].setdefault(s['構'], []).append({**e, '句': s['句'], '倒裝': s['倒裝']})
    索引檔.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding='utf-8')

def 同構(參, 印=print):
    import 補規則 as B
    例 = B._取旗(參, '--例')
    標 = B._取旗(參, '--標')
    if 例:
        提示(例, 標, 印=印) or 印('沒有同構的既有路線')
        return
    if B.資源危險():
        raise SystemExit('系統資源「危險」：不跑')
    集們 = 參 or list(預設題集)
    題們 = []
    for s in 集們:
        題們 += 載題集(s)
    印(f"同構：{len(題們)} 題（{'、'.join((Path(s).stem for s in 集們))}）；逐題 解一題（同程序，快取 版指紋＋題文）")
    t0 = time.time()
    跑題們(題們, 印=印)
    群, 異路, 倒 = 分析(題們)
    寫報告(題們, 群, 異路, 倒, [Path(s).stem for s in 集們], time.time() - t0)
    存索引(題們)
    紅 = [g for g in 異路 if g['紅']]
    印(f"同構異路 {len(異路)} 群（🔴 {len(紅)}）；倒裝 {len(倒)} 句／{len({x['路線'] for x, _ in 倒})} 條路線 → 白板\\同構異路.md、分層\\同構_索引.json")
    for g in 紅[:5]:
        印(f"  🔴 {g['骨架']}：" + '；'.join((f"{x['號']} {x['判']}{('(歷史錯)' if '錯' in x.get('歷史', '') else '')} {x['路線']}" for x in g['題'])))

def _讀索引():
    try:
        return json.loads(索引檔.read_text(encoding='utf-8'))
    except Exception:
        return None

def 提示(題文, 標=None, 本路=None, 印=print):
    if not 開著():
        return 0
    idx = _讀索引()
    if not idx:
        印('   同構：還沒有索引（先跑 補規則.py 同構）')
        return 0
    n = 0
    樹 = 逆推(題文, 標) if 標 not in (None, '拒') else None
    sk = 骨架(樹) if 樹 else None
    if sk:
        有 = [e for e in idx['骨架'].get(sk, []) if e['路線'] != 本路 and e['題'][:60] != _短(題文, 200)[:60]]
        路們 = collections.OrderedDict()
        for e in sorted(有, key=lambda e: e['判'] != '對'):
            路們.setdefault(e['路線'], e)
        for r, e in 路們.items():
            印(f"   同構已有路線 {r}（例句 {e['號']} {e['判']}：{_短(e['題'], 110)}），請接它而不是新開｜骨架 {sk}")
            n += 1
    try:
        for s in 題句構(題文):
            if not s['倒裝']:
                continue
            有 = [e for e in idx['句構'].get(s['構'], []) if e['路線'] != 本路]
            for r in sorted({e['路線'] for e in 有}):
                e = next((e for e in 有 if e['路線'] == r))
                印(f"   句構同構（{'＋'.join(s['倒裝'])}）已有路線 {r}（例句 {e['號']}：{_短(e['句'], 90)}），請接它而不是新開｜構 {s['構']}")
                n += 1
    except Exception as e:
        印(f'   句構沒跑成：{e}')
    return n

def 自動同構(名, 題號們=(), 例=None, 印=print):
    if not 開著():
        return
    import 補規則 as B
    印('\n-- 同構檢查（同構檢查=0 關；只通報）')
    題們 = []
    if 例:
        題們.append((例, None))
    for 號 in list(題號們)[:8]:
        try:
            _, _, q, g = B.查題(號)
            題們.append((q, g))
        except (SystemExit, Exception):
            continue
    if not 題們:
        印('   （沒有例題：給 --例 "題文" 或先 驗 出救的題）')
        return
    n = sum((提示(q, g, 印=印) for q, g in 題們))
    if not n:
        印('   沒有同構的既有路線')
_針 = None

def _探針():
    global _針
    import 補規則 as B
    if _針 is None:
        _針 = B.探針(B.白名單快取())
        _針.裝()
    return _針

def _樣板(路線名):
    return 路線名.split('/', 1)[-1] if '/' in 路線名 else 路線名

def _關候選(路線名, 讀過):
    樣 = _樣板(路線名)
    路 = 路線名.split('/', 1)[0]
    if 路 == '拒':
        return []
    樣候 = sorted((n for n in 讀過 if n == 樣 or n.startswith(樣 + '_'))) if '/' in 路線名 else []
    if 樣候:
        return [x for x in 樣候 if x == 樣] + [x for x in 樣候 if x != 樣]
    if 路 != '英文讀解' and 路 in 讀過:
        return [路]
    return []

def 搶答一題(q, 標=None, 輪上限=8, 試上限=10, 先關=()):
    import 補規則 as B
    針 = _探針()
    已關 = list(先關)
    out = []
    針.起()
    r, _ = B.解一題(q, [f'{n}=0' for n in 已關] or None, 取讀解=True)
    讀 = 針.停()
    for 輪 in range(1, 輪上限 + 1):
        名 = 路線(r)
        答 = None if r.get('答') is None else str(r['答'])
        列 = {'輪': 輪, '路線': 名, '答': 答, '判': B.外判(答, 標) if 標 is not None else '—', '關掉': None}
        out.append(列)
        if 答 is None:
            break
        候 = _關候選(名, 讀)[:試上限]
        換 = None
        for n in 候:
            針.起()
            r2, _ = B.解一題(q, [f'{x}=0' for x in 已關 + [n]], 取讀解=True)
            讀2 = 針.停()
            if 路線(r2) != 名 or (None if r2.get('答') is None else str(r2['答'])) != 答:
                換 = (n, r2, 讀2)
                break
        if not 換:
            列['關掉'] = f'（試 {len(候)} 個開關都關不掉）' if 候 else '（此路線沒有自己的開關，關不到）'
            break
        列['關掉'] = 換[0]
        已關.append(換[0])
        r, 讀 = (換[1], 讀 | 換[2])
    return out

def 族掃(q):
    import 英文讀解 as ER
    return [(n, str(int(v)) if float(v).is_integer() else str(v)) for n, v in ER.族掃全(q)]

def _接住(鏈):
    return [x for x in 鏈 if x['答'] is not None]

def 搶答(參, 印=print):
    import 補規則 as B
    批 = '--批' in 參
    if 批:
        參.remove('--批')
    前 = int(B._取旗(參, '--前', '30'))
    標 = B._取旗(參, '--標')
    if not 批:
        目標 = ' '.join(參).strip()
        if not 目標:
            raise SystemExit('搶答 "<句或題號>" [--標 答] ｜ 搶答 --批 [--前 30] [題集…]')
        q = 目標
        全 = {x['號']: x for s in 預設題集 for x in 載題集(s)}
        if 目標 in 全:
            q, 標 = (全[目標]['題'], 全[目標]['標'])
        elif re.fullmatch('[\\w-]+', 目標):
            _, _, q, 標 = B.查題(目標)
        t0 = time.time()
        鏈 = 搶答一題(q, 標)
        接 = _接住(鏈)
        印(f'搶答：{_短(q, 160)}')
        印(f'  這句有 {len(接)} 條路線都接得住' + ('（🔴 答案不同）' if len({x['答'] for x in 接}) > 1 else '') + f'；{time.time() - t0:.1f}s')
        for x in 鏈:
            印(f"   {x['輪']}. {x['路線']} → {x['答'] or '拒'}（{x['判']}）" + (('｜' + x['關掉'] if x['關掉'].startswith('（') else f"｜關 {x['關掉']} 再跑") if x['關掉'] else ''))
        族 = 族掃(q)
        印(f'  族掃（collect-all，英文樣板_* 族們 全掃、不早退）：{len(族)} 族命中' + ('（🔴 答案不同）' if len({v for _, v in 族}) > 1 else ''))
        for n, v in 族:
            印(f'   · {n} → {v}')
        return
    if B.資源危險():
        raise SystemExit('系統資源「危險」：不跑')
    集們 = 參 or list(預設題集)
    題們 = [x for s in 集們 for x in 載題集(s)]
    if 前:
        import random
        random.Random(1208).shuffle(題們)
        題們 = 題們[:前]
    印(f'搶答批：{len(題們)} 題')
    t0 = time.time()
    結 = []
    for i, x in enumerate(題們):
        結.append({'號': x['號'], '題': _短(x['題'], 200), '標': x['標'], '鏈': 搶答一題(x['題'], x['標']), '族': 族掃(x['題'])})
        if (i + 1) % 10 == 0:
            印(f'  …{i + 1}/{len(題們)}（{time.time() - t0:.0f}s）')
    秒 = time.time() - t0
    (分層 / '搶答表.json').write_text(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M'), '秒': round(秒), '題': 結}, ensure_ascii=False, indent=1), encoding='utf-8')
    _換節(搶答節())
    多 = sum((1 for r in 結 if len(_接住(r['鏈'])) >= 2))
    印(f'搶答：{len(結)} 題 {秒:.0f}s（每題 {秒 / max(1, len(結)):.1f}s）；≥2 條路線接得住 {多} 題 → 白板\\同構異路.md「搶答表」、分層\\搶答表.json')

def 搶答節():
    try:
        d = json.loads((分層 / '搶答表.json').read_text(encoding='utf-8'))
    except Exception:
        return []
    結 = d['題']
    對 = collections.Counter()
    for r in 結:
        路們 = sorted({_樣板(x['路線']) for x in _接住(r['鏈'])})
        for i in range(len(路們)):
            for j in range(i + 1, len(路們)):
                對[路們[i], 路們[j]] += 1
    分布 = collections.Counter((len(_接住(r['鏈'])) for r in 結))
    停 = collections.Counter((_樣板(r['鏈'][-1]['路線']).split('·')[0] for r in 結 if '沒有自己的開關' in (r['鏈'][-1]['關掉'] or '')))
    L = ['## 搶答表（工具\\補規則.py 搶答 --批；贏的路線關掉再跑、看誰接手，直到拒答；最多 8 輪）', '', f"{d['時間']}；{len(結)} 題、{d['秒']}s。。重疊最多的路線對＝收編第一順位。", '粒度＝引擎服務開關（同 看 --試關）：有開關的樣板／整條路關得到；基本讀法沒有各自開關，只能連同所在路線一起關。', '', '可接路線數分布：' + '、'.join((f'{k} 條 {v} 題' for k, v in sorted(分布.items()))), '', f'**下限警告**：{sum(停.values())} 題的鏈停在「此路線沒有自己的開關」（關不到讀法層，後面可能還有路線）：' + '、'.join((f'{k} {v}' for k, v in 停.most_common(8))) + '。要量到底，先給這些樣板／基本讀法各自的開關。', '', '| 重疊路線對 | 題數 |', '|---|---|']
    L += [f'| {a} ＋ {b} | {n} |' for (a, b), n in 對.most_common(15)] or ['| — | 0 |']
    族對 = collections.Counter()
    族多 = 0
    for r in 結:
        族 = r.get('族') or []
        贏 = _樣板(r['鏈'][0]['路線']) if r['鏈'] and r['鏈'][0]['答'] is not None else None
        名們 = sorted({n.split(':')[0] for n, _ in 族} | ({贏} if 贏 else set()))
        if len({n for n, _ in 族}) >= 2:
            族多 += 1
        for i in range(len(名們)):
            for j in range(i + 1, len(名們)):
                族對[名們[i], 名們[j]] += 1
    L += ['', f'族掃（collect-all：所有 英文樣板_* 的 族們 逐一直呼、不早退；吃原題，看不到前段改寫後的句子）：≥2 族命中 {族多} 題。贏家路線＋命中族 的重疊對：', '', '| 重疊（贏家／族所在樣板） | 題數 |', '|---|---|']
    L += [f'| {a} ＋ {b} | {n} |' for (a, b), n in 族對.most_common(15)] or ['| — | 0 |']
    L += ['', '| 題號 | 可接 | 🔴 | 鏈（路線:答〔關掉的開關〕） | 族掃命中 | 題 |', '|---|---|---|---|---|---|']
    for r in sorted(結, key=lambda r: (-len(_接住(r['鏈'])), -len(r.get('族') or []))):
        接 = _接住(r['鏈'])
        族 = r.get('族') or []
        紅 = '🔴' if len({x['答'] for x in 接} | {v for _, v in 族}) > 1 else ''
        鏈 = ' → '.join((f"{_樣板(x['路線'])}:{x['答'] or '拒'}" + (f"〔關 {x['關掉']}〕" if x['關掉'] and (not x['關掉'].startswith('（')) else x['關掉'] or '') for x in r['鏈']))
        族字 = '、'.join((f'{n}:{v}' for n, v in 族)) or '—'
        L.append(f"| {r['號']} | {len(接)} | {紅} | {鏈.replace('|', '/')} | {族字.replace('|', '/')} | {_短(r['題'], 90).replace('|', '/')} |")
    return L + ['']

def _換節(節):
    p = 白板 / '同構異路.md'
    s = p.read_text(encoding='utf-8') if p.exists() else ''
    s = re.sub('\\n## 搶答表.*?(?=\\n## (?!搶答表)|\\Z)', '', s, flags=re.S).rstrip('\n') + '\n'
    if 節:
        s += '\n' + '\n'.join(節) + '\n'
    p.write_text(s, encoding='utf-8')

def 搶答提示(名, 例, 印=print):
    if not 開著() or not 例:
        return 0
    import 補規則 as B
    r, _ = B.解一題(例, [f'{名}=0'], 取讀解=True)
    if r.get('答') is None:
        印(f'   搶答：關掉 {名} 後例題拒答 → 沒有別條路線接，不會搶答')
        return 0
    印(f"   已有 {路線(r)} 接（答 {r['答']}），這條會變成搶答：請收編進 {路線(r)}，或確認兩條只留一條")
    return 1
if __name__ == '__main__':
    同構(sys.argv[1:])
