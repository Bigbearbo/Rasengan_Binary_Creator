# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE, MOD / '英文階梯', MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import 抽題
import Kaggle兩臂
判定檔 = Kaggle兩臂.判定檔
切半檔 = 抽題.切半檔
要判類 = ('驗收半', '隨機驗收', '保留')

def _現在():
    return time.strftime('%m-%d %H:%M')

def 配對():
    import 兩臂 as T
    import 外池
    掃 = Kaggle兩臂.掃描器()
    掃.判放 = set()
    抽 = 掃.抽
    驗號 = {Kaggle兩臂._sha12(q): (號, 階) for 半, 階, 號, q, _ in 外池.切半題() if 半 == '驗收'}
    卡們 = T.題池(守門=False)
    out = []
    for t in 卡們:
        if not 掃.查文(t['文']):
            continue
        w = 抽._詞(t['文'])
        我 = {' '.join(w[i:i + 抽.N_GRAM]) for i in range(len(w) - 抽.N_GRAM + 1)}
        我h = {抽._h(x) for x in 我}
        for j, (src, s, h) in enumerate(掃.禁):
            n = len((我h if src == 'test' else 我) & s)
            r = n / max(1, len(s))
            if r >= 0.8:
                號, 階 = 驗號.get(h, (None, None)) if src == '驗收半' else (None, None)
                out.append(dict(k=t['k'], 卡sha12=Kaggle兩臂.卡文雜湊(t['文']), 類=src, 禁j=j, 禁sha12=h, 禁號=號, 階=階, 禁覆=round(r, 3), 我覆=round(n / max(1, len(我)), 3)))
    return (掃, 卡們, out)

def _禁文(sha12):
    import 外池
    m = {}
    for 半, _, _, q, _ in 外池.切半題():
        if 半 == '驗收':
            m[Kaggle兩臂._sha12(q)] = q
    for l in open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8'):
        if l.strip():
            q = json.loads(l)['question']
            h = Kaggle兩臂._sha12(q)
            if h in sha12:
                m[h] = q
    return {h: m[h] for h in sha12 if h in m}
_題 = 'You are an independent reviewer checking test-set contamination for a math word-problem project.\nProblem A is a practice card written by the developers. Problem B is a held-out evaluation problem they must not train on.\nAutomatic n-gram overlap flagged the pair. Decide:\n- "derived": A was written by copying or rewriting B (same scenario/entities/story with small edits or changed numbers).\n- "coincidental": they only share common phrasing or a standard textbook template; the scenario, entities or question differ in a way that suggests independent writing (e.g. sibling problems that a dataset itself generated from one seed).\n{來由}Problem A:\n{A}\n\nProblem B:\n{B}\n\nReply with ONE JSON object only: {{"verdict": "derived" | "coincidental", "reason": "one short line in Traditional Chinese, describe the difference/similarity abstractly, do NOT quote problem B"}}'
第一判官 = (('openai', None), ('openai', None), ('nvidia', 'moonshotai/kimi-k3.1-pro'), ('groq', None))
第二判官 = (('nvidia', 'moonshotai/kimi-k3.1-pro'), ('google', None), ('nvidia', 'nvidia/nemotron-3.5-lightning-30b-a3b'), ('nvidia', 'moonshotai/kimi-k3.1-pro'))

def _叫(prompt, 家們=第一判官):
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    錯 = None
    for 家, 型 in 家們:
        try:
            if 家 == 'openai':
                回 = pool.ask(家, prompt, max_tokens=2000, timeout=180, paid=True)
            elif 家 == 'nvidia':
                回 = pool.ask(家, prompt, model=型, max_tokens=600, timeout=120, no_think=True)
            else:
                回 = pool.ask(家, prompt, max_tokens=600, timeout=120)
            回 = re.sub('<think>.*?</think>', '', 回 or '', flags=re.S)
            m = re.search('\\{.*\\}', 回, re.S)
            if not m:
                raise ValueError('沒有 JSON')
            d = json.loads(m.group(0))
            v = {'derived': '衍生', 'coincidental': '剛好像'}.get(str(d.get('verdict', '')).strip().lower())
            if not v:
                raise ValueError('判定不是 derived／coincidental')
            return (v, str(d.get('reason', '')).strip().splitlines()[0][:200] if d.get('reason') else '', f"{家}:{型 or '預設'}")
        except Exception as e:
            錯 = e
            time.sleep(5)
    raise RuntimeError(f'判官叫不到：{type(錯).__name__}')

def _遮(理由, 禁q):
    w = re.findall('[a-z0-9]+', 禁q.lower())
    片 = {' '.join(w[i:i + 5]) for i in range(len(w) - 4)}
    r = re.findall('[a-z0-9]+', 理由.lower())
    if any((' '.join(r[i:i + 5]) in 片 for i in range(len(r) - 4))):
        return '（理由引用禁題原文，已遮）'
    return 理由

def _已判():
    s = set()
    if 判定檔.exists():
        for l in 判定檔.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                s.add((d['卡sha12'], d['禁sha12']))
    return s

def _來由(k, 卡文們):
    m = re.search('(svamp-chal-\\d+|mawps-[A-Za-z0-9]{16}|asdiv-nluds-\\d+|train-\\d+)', k)
    if not m:
        return ''
    號 = m.group(1)
    q = 卡文們.get(號)
    return f'The developers say card A was adapted from this development problem (allowed):\n{q}\n\n' if q else ''

def 判(上限=None, 乾跑=False):
    掃, 卡們, 對 = 配對()
    劃 = 抽題.劃分()
    import 外池
    開發文 = {號: q for 半, _, 號, q, _ in 外池.切半題() if 半 == '開發' and 號 not in 劃['驗收']}
    開發文.update({號: q for _, 號, q, _ in 外池.外池題()})
    已 = _已判()
    待 = [o for o in 對 if o['類'] in 要判類 and o['禁sha12'] and ((o['卡sha12'], o['禁sha12']) not in 已)]
    print(f"配對 {len(對)}；要判類 {sum((o['類'] in 要判類 for o in 對))}；待判 {len(待)}（test {sum((o['類'] == 'test' for o in 對))} 對不判：使用者定永久排除）", flush=True)
    if 乾跑 or not 待:
        return
    卡文 = {t['k']: t['文'] for t in 卡們}
    禁 = _禁文({o['禁sha12'] for o in 待})
    n = 0
    for o in 待[:上限] if 上限 else 待:
        q = 禁.get(o['禁sha12'])
        if not q:
            continue
        v, 由, 型 = _叫(_題.format(A=卡文[o['k']], B=q, 來由=_來由(o['k'], 開發文)))
        rec = {'時間': _現在(), '卡': o['k'], '卡sha12': o['卡sha12'], '禁類': o['類'], '禁號': o['禁號'], '禁sha12': o['禁sha12'], '階': o['階'], '禁覆': o['禁覆'], '我覆': o['我覆'], '判定': v, '理由': _遮(由, q), '模型': 型, '單': 475}
        with open(判定檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        n += 1
        print(f"  {o['k']} vs {o['類']}:{o['禁號'] or o['禁sha12']} → {v}", flush=True)
    print(f'判完 {n} 對 → {判定檔.name}')

def _移(號們, 由, 乾跑):
    d = json.loads(切半檔.read_text(encoding='utf-8'))
    搬 = collections.Counter()
    for 階, v in d['階'].items():
        for 號 in sorted(set(v['驗收']) & set(號們)):
            v['驗收'].remove(號)
            v['開發'] = sorted(set(v['開發']) | {號})
            d.setdefault('移回開發', []).append({'題號': 號, '階': 階, '由': 由, '時間': _現在(), '單': 475})
            搬[階] += 1
    print(f'移回開發 {sum(搬.values())} 題：' + '、'.join((f'{k} {n}' for k, n in 搬.items())) + ('（乾跑，沒寫）' if 乾跑 else ''))
    if 搬 and (not 乾跑):
        切半檔.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding='utf-8')
    return 搬

def 曝光(乾跑=False):
    import 取題
    驗 = 抽題.劃分()['驗收']
    卡 = set(取題._表())
    a = _移(驗 & 卡, '正版卡開發卡（題塊帳本當開發題配出、寫手做過卡）', 乾跑)
    try:
        放 = {x['題號'] for x in json.loads(Kaggle兩臂.放行檔.read_text(encoding='utf-8')).get('放行', [])}
    except (OSError, ValueError):
        放 = set()
    b = _移(驗 - 卡 & 放, '題文已寫進引擎檔（Kaggle兩臂_放行 12-09 記帳）', 乾跑)
    return a + b

def _帳():
    m = collections.defaultdict(list)
    if 判定檔.exists():
        for l in 判定檔.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                m[x['卡sha12'], x['禁sha12']].append(x)
    return m

def 複核(乾跑=False):
    import 兩臂 as T
    帳 = _帳()
    待 = [(k, rs) for k, rs in 帳.items() if all((r['判定'] == '剛好像' for r in rs)) and (not any((r.get('輪') == '複核' for r in rs)))]
    print(f'剛好像待複核 {len(待)} 對' + ('（乾跑）' if 乾跑 else ''), flush=True)
    if 乾跑 or not 待:
        return
    卡文 = {t['k']: t['文'] for t in T.題池(守門=False)}
    禁 = _禁文({k[1] for k, _ in 待})
    import 外池
    劃 = 抽題.劃分()
    開發文 = {號: q for 半, _, 號, q, _ in 外池.切半題() if 半 == '開發' and 號 not in 劃['驗收']}
    開發文.update({號: q for _, 號, q, _ in 外池.外池題()})
    同 = 0
    for (卡h, 禁h), rs in 待:
        r0 = rs[-1]
        q, a = (禁.get(禁h), 卡文.get(r0['卡']))
        if not q or not a:
            print(f"  {r0['卡']}：題文找不到，略過", flush=True)
            continue
        v, 由, 型 = _叫(_題.format(A=a, B=q, 來由=_來由(r0['卡'], 開發文)), 第二判官)
        rec = {**{k: r0[k] for k in ('卡', '卡sha12', '禁類', '禁號', '禁sha12', '階', '禁覆', '我覆')}, '時間': _現在(), '判定': v, '理由': _遮(由, q), '模型': 型, '輪': '複核', '單': 475}
        with open(判定檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        同 += v == '剛好像'
        print(f"  {r0['卡']} vs {r0['禁號']}：第一 剛好像／第二 {v}", flush=True)
    print(f'複核 {len(待)} 對，一致 {同}（一致率 {同}/{len(待)}）；不一致的當衍生，接著跑 套')

def 套(乾跑=False):
    衍 = {rs[-1]['禁號'] for rs in _帳().values() if any((r['判定'] == '衍生' for r in rs)) and rs[-1]['禁類'] == '驗收半' and rs[-1]['禁號']}
    return _移(抽題.劃分()['驗收'] & 衍, '判官判衍生（任一判官判衍生；卡改寫自這題）', 乾跑)

def 近似(乾跑=False):
    import 外池
    掃 = Kaggle兩臂.掃描器()
    抽 = 掃.抽
    驗 = [(s, h) for src, s, h in 掃.禁 if src == '驗收半' and s]
    舊 = 抽題.劃分()['近似驗收半']
    列 = [('外池', 號, q) for _, 號, q, _ in 外池.外池題(含近似=True)] + [('開發半', 號, q) for 半, _, 號, q, _ in 外池.切半題(含近似=True) if 半 == '開發']
    中 = {}
    for 池, 號, q in 列:
        w = 抽._詞(q)
        我 = {' '.join(w[i:i + 抽.N_GRAM]) for i in range(len(w) - 抽.N_GRAM + 1)}
        if any((len(我 & s) / len(s) >= 0.8 for s, _ in 驗)):
            中[號] = 池
    print(f'近似驗收半：{len(中)} 題（{dict(collections.Counter(中.values()))}；原 {len(舊)}）' + ('（乾跑）' if 乾跑 else ''))
    if not 乾跑:
        d = json.loads(切半檔.read_text(encoding='utf-8'))
        d['近似驗收半'] = [{'題號': k, '池': v, '由': '近似驗收半（資料集自身近似題，6-gram 覆蓋 ≥0.8）', '單': 475} for k, v in sorted(中.items())]
        切半檔.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding='utf-8')
    return 中

def 數():
    d = json.loads(切半檔.read_text(encoding='utf-8'))
    for 階, v in d['階'].items():
        print(f"  {階}：驗收 {len(v['驗收'])}／開發 {len(v['開發'])}")
    源 = collections.Counter()
    for 階, v in d['階'].items():
        源[階.split()[0]] += len(v['驗收'])
    print('  各來源驗收半：' + '、'.join((f'{k} {n}' for k, n in 源.items())) + f'；合計 {sum(源.values())}')

def _main(a):
    if not a:
        print(__doc__)
        return 0
    乾 = '--乾跑' in a
    if a[0] == '找':
        _, _, 對 = 配對()
        print(f'配對 {len(對)}：', dict(collections.Counter(((o['類'], o['階']) for o in 對))))
    elif a[0] == '判':
        上 = int(a[a.index('--上限') + 1]) if '--上限' in a else None
        判(上, 乾)
    elif a[0] == '曝光':
        曝光(乾)
    elif a[0] == '近似':
        近似(乾)
    elif a[0] == '複核':
        複核(乾)
    elif a[0] == '套':
        套(乾)
    elif a[0] == '數':
        數()
    else:
        print(__doc__)
        return 1
    return 0
if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
