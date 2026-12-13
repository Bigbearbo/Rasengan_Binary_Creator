# -*- coding: utf-8 -*-
import argparse, collections, json, os, re, sys, time
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(MOD), str(MOD / '工具'), str(MOD / '分層'), str(MOD.parent.parent / '團隊系統')]
try:
    import 無窗
except Exception:
    pass
import 句型卡 as 卡
import 取題
階 = MOD / '英文階梯'
帳檔 = 階 / '高級訂正帳.jsonl'
待審檔 = 階 / '高級訂正_待審卡.jsonl'
概念檔 = 階 / '概念表.jsonl'
_動re = re.compile('\\b([a-z]+(?:ed|s)?)\\b')

def 卡點(d):
    s = d['丟'][0]
    因 = re.sub('[：:].*', '', d.get('拒因') or '')[:10]
    w = [x for x in re.findall("[A-Za-z']+", s)[1:4] if x.lower() not in {'the', 'a', 'an', 'of', 'and'}]
    return 因 + '|' + ' '.join(w[:2]).lower()

def _隨機開發題():
    尺 = json.load(open(階 / '隨機池.json', encoding='utf-8'))
    要 = set(尺['開發'])
    out = {}
    p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    for i, l in enumerate(open(p, encoding='utf-8')):
        if l.strip():
            d = json.loads(l)
            k = d.get('id') or f'train-{i}'
            if k in 要:
                m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
                out[k] = (d['question'], m.group(1).replace(',', '') if m else None)
    return out

def 選題(丟句檔, 題數, 每點=3):
    out, 計 = ([], collections.Counter())
    題庫 = _隨機開發題()
    for l in open(丟句檔, encoding='utf-8'):
        d = json.loads(l)
        if len(d.get('丟') or []) != 1:
            continue
        k = 卡點(d)
        if 計[k] >= 每點:
            continue
        if d['題號'] not in 題庫:
            continue
        try:
            if 取題.是保留(d['題號']):
                continue
        except Exception:
            continue
        d['題目'], d['標答'] = (題庫[d['題號']][0], 題庫[d['題號']][1] or d.get('標'))
        計[k] += 1
        out.append(d)
        if len(out) >= 題數:
            break
    return out
_不規則 = {'took': 'take', 'taken': 'take', 'gave': 'give', 'given': 'give', 'made': 'make', 'ate': 'eat', 'eaten': 'eat', 'paid': 'pay', 'spent': 'spend', 'sent': 'send', 'brought': 'bring', 'came': 'come', 'left': 'leave', 'lost': 'lose', 'grew': 'grow', 'grown': 'grow', 'bought': 'buy', 'sold': 'sell', 'baked': 'bake', 'joined': 'join', 'used': 'use'}

def 讀概念表():
    L = []
    for l in open(概念檔, encoding='utf-8'):
        if l.strip():
            try:
                L.append(json.loads(l))
            except ValueError:
                pass
    return L

def _詞形(詞):
    w = 詞.split()
    if len(w) > 1:
        return re.escape(詞)
    b = re.escape(詞)
    alts = [b, b + 's', b + 'es', b + 'ed', b + 'd', b + 'ing'] + [re.escape(k) for k, v in _不規則.items() if v == 詞]
    return '(?:' + '|'.join(alts) + ')'

def 程式路(句, 表):
    命 = []
    for x in 表:
        if re.search('\\b' + _詞形(x['詞']) + '\\b', 句, re.I):
            命.append((x['詞'], x['概念'], x))
    if not 命:
        return {'命中': [], '改寫': None, '因': '概念表沒有這句的概念詞'}
    概念們 = [c for _, c, _ in 命]
    if '模態' in 概念們:
        詞 = [w for w, c, _ in 命 if c == '模態'][0]
        if re.search('\\b(?:but|and)\\b.*\\b(?:made|bought|got|took|gave)\\b', 句, re.I):
            return {'命中': 命, '改寫': None, '因': f'模態「{詞}」後面還接實際動作，程式路不拆'}
        return {'命中': 命, '改寫': '', '因': f'模態「{詞}」：計畫／未發生不進帳 → 整句不讀'}
    數 = re.findall('\\b\\d+(?:\\.\\d+)?\\b', 句)
    if len(數) != 1:
        return {'命中': 命, '改寫': None, '因': f'概念 {概念們[0]} 但句中數量 {len(數)} 個（v1 只拼一個數）'}
    m = re.match("^\\s*((?:[A-Z][\\w']*\\s?){1,3}|(?:He|She|They|It|We|I)\\b)", 句)
    主 = m.group(1).strip() if m else None
    物m = re.search(re.escape(數[0]) + '\\s+(?:more\\s+|new\\s+|of\\s+(?:the|his|her|their)\\s+)?([a-z]+)', 句)
    物 = 物m.group(1) if 物m else None
    if not (主 and 物):
        return {'命中': 命, '改寫': None, '因': '找不到主詞或物名'}
    命 = [c for c in 命 if c[1] in ('移轉', '變化')] or 命
    詞, 概, x = 命[0]
    if 概 not in ('移轉', '變化'):
        return {'命中': 命, '改寫': None, '因': f'概念 {概}（{詞}）程式路 v1 只拼移轉／變化'}
    方向 = str(x.get('槽位對應') or '') + str(x.get('條件') or '') + str(x.get('例') or '')
    減 = 概 == '變化' and re.search('減|decrease|shrink|lose|drop', 方向 + 詞, re.I)
    if 概 == '移轉':
        去 = (x.get('槽位對應') or {}).get('去處', '')
        出 = '主詞' not in str(去) and 去 not in ('', None)
        改 = f"{主} {('gives away' if 出 else 'gets')} {數[0]} {('' if 出 else 'more ')}{物}."
    else:
        改 = f"{主} {('loses' if 減 else 'gets')} {數[0]} {('' if 減 else 'more ')}{物}."
    return {'命中': 命, '改寫': 改, '因': f'{概}（{詞}）→ 標準句'}
_卡例 = '名: each 拆兩句\n當: 有(L)\n  L = <人1> and <人2> each <V> <N> <物>\n則: L ⇒ <人1> <V> <N> <物>. <人2> <V> <N> <物>.\n例: Lily and her brother each read 12 pages. How many pages did they read altogether? => 24\n例: Sam and his sister each baked 9 muffins. How many muffins did they bake in all? => 18\n\n名: 摘取視同拿走\n當: 有(L)\n  L = <人> picked <K> of them [<時間>]\n則: L ⇒ <人> took <K> <前文物> away from the <前文容器> [<時間>]\n例: A farmer had 160 tomatoes in his garden. He picked 56 of them yesterday. How many tomatoes were left in the garden? => 104\n例: Leo had 90 apples in his orchard. He picked 35 of them today. How many apples were left in the orchard? => 55'
_概念名 = '移轉(來源,去處,物,量)／消耗／產生／變化(物,屬性,量,方向)／模態(發生|計畫|否定)／比較／分配／速率／時距／順位／部分與全體／上位詞／條件／函式鏈'
_問 = 'A rule-based reader of English math word problems reads every sentence except ONE, which it cannot parse.\nWrite ONE rewrite card that turns sentences shaped like the stuck one into simpler sentences the reader already handles\n(simple facts like "X has N Y.", "X gets N more Y.", "X gives N Y to Z.", "X buys N Y for $P each.", "X spends $N.").\n\nProblem: {題}\nStuck sentence: {句}\n{逐字}\nCard format (slots are <名稱>; [ ] = optional words; N, K, M are numbers; ∅ means delete the sentence):\n{格式}\n\nRules:\n- The card must be GENERAL: use slots for people, numbers and nouns, never this problem\'s literal values.\n- Keep every number; do not compute the answer of this problem.\n- The rewrite may NOT introduce new literal numbers (not even 1). Only reuse number slots, or write arithmetic on slots,\n  e.g. <K>×(<N>÷<M>). Words like "each", "a", "one" in the original count as numbers only if written in the sentence.\n- Patterns are plain English with slots; use ASCII punctuation only. Use ONLY these slot names (no others):\n  <人>, <人1>, <人2>  = a capitalized name, or he/she/they/I/we, or "the/his/her/their + noun"\n  <N>, <M>, <K>, <K1>, <K2> = a plain number (write "<K>%" for a percent, "$<N>" for money)\n  <物>, <物1>, <物2>  = 1-3 lowercase words\n  <V> = one verb;  <時間> = a time word like "yesterday";  <句> = any other words (use for descriptions, at most once)\n  Reusing the same slot name twice means "must be the same words".\n- Arithmetic in the rewrite must be in parentheses, e.g. (<N>×(100−<K>)÷100).\n- Give 2 lines "例:" with NEW short problems of your own (not this one) ending "=> <answer>", and 1 line "反例:" with a similar-looking sentence the card must NOT change.\n- Every "例:" problem MUST contain a sentence that YOUR OWN pattern matches (we test each example against your card and drop the ones it does not rewrite);\n  the answer after "=>" must be a plain number only (no words, no "$", no formulas).\n- Then one line "概念: <one of: {概念}>, or NEW:<name>" naming the meaning of the stuck sentence.\n- Then one line "改寫: <the stuck sentence rewritten by your card>".\nDo NOT repeat the two example cards above; write only your ONE new card. Reply with the card lines only.'

def 逐字句(q, 句):
    try:
        import 英文讀解 as ER
        片們 = ER._切句(q)
    except Exception:
        片們 = [x for x in re.split('(?<=[.?!])\\s+', q) if x]

    def 正(x):
        x = re.sub('\\b(' + '|'.join(_數詞) + ')\\b', lambda m: str(_數詞[m.group(1).lower()]), x, flags=re.I)
        return re.sub('[^\\w]', '', x.lower())
    目 = 正(句)
    原 = next((x for x in 片們 if 正(x) == 目), None) or next((x for x in 片們 if 目 and 目[:30] in 正(x)), None)
    if not 原:
        return ''
    out = f'The stuck sentence, VERBATIM from the problem (copy words and punctuation exactly; your pattern must match THIS text):\n"{原}"'
    子 = [x.strip() for x in re.split(',\\s+(?:and|but|then|so)\\s+|;\\s*|\\s+and then\\s+', 原) if len(x.strip()) > 12]
    if len(原) > 90 and len(子) > 1:
        out += '\nIt is long. Its clauses are:\n' + '\n'.join((f'- "{x}"' for x in 子)) + '\nYour pattern may cover just ONE clause (the one the reader cannot parse); the rest of the sentence may stay as it is.'
    return out + '\n'
_例卡名 = {'each 拆兩句', '摘取視同拿走'}
_例句型 = {'<人1> and <人2> each <V> <N> <物>', '<人> picked <K> of them [<時間>]'}
_追 = 'Your rewrite card failed these checks:\n{敗}\nHere is the card:\n{卡}\nFix the card (narrow the pattern or change the rewrite). Same format, same rules, reply with card lines only.'
模型帳 = collections.defaultdict(lambda: collections.Counter())
_OR_模型 = 'nvidia/nemotron-3-ultra-550b-a55b:free'

def _叫OR(prompt):
    sys.path.insert(0, '__internal__/openrouter-worker')
    import worker
    rec, _p = worker.run({'messages': [{'role': 'user', 'content': prompt}], 'model': _OR_模型, 'max_tokens': 1500, 'data_classification': 'public_or_synthetic', 'reasoning_enabled': False})
    if not rec.get('success'):
        raise RuntimeError(str(rec.get('error'))[:120])
    回 = rec['response']['choices'][0]['message'].get('content') or ''
    if not 回.strip():
        raise RuntimeError('模型回空白')
    return re.sub('<think>.*?</think>', '', 回, flags=re.S)

def 叫(prompt, 間=3.5, 順序=('or', 'nim', 'groq')):
    import 訂正吸收 as 訂
    sys.path.insert(0, '__internal__/三方討論')
    import 隱私篩
    ok, _送, 因 = 隱私篩.check(prompt)
    if not ok:
        return (None, f'隱私篩擋下：{因}')
    錯 = []
    for 家 in 順序:
        名 = {'or': 'OR:' + _OR_模型.split('/')[-1], 'nim': 'NIM輪流', 'groq': 'groq'}[家]
        模型帳[名]['叫'] += 1
        try:
            if 家 == 'or':
                回 = _叫OR(prompt)
            else:
                time.sleep(間)
                _家, 回 = 訂._叫模型(prompt, 家們=('nvidia',) if 家 == 'nim' else ('groq',))
            模型帳[名]['回'] += 1
            return (回, 名)
        except Exception as e:
            錯.append(f'{名}:{str(e)[:60]}')
    return (None, '模型叫不到：' + '｜'.join(錯))

def _淨(l):
    l = l.replace('\xa0', ' ').replace('\u3000', ' ')
    for a, b in (('，', ','), ('；', ';'), ('：', ':') if False else ('', ''), ('（', '('), ('）', ')'), ('“', '"'), ('”', '"'), ('’', "'")):
        if a:
            l = l.replace(a, b)
    l = re.sub('^\\s*[-*]\\s+', '', l)
    l = re.sub('^\\s*\\*\\*(.+?)\\*\\*', '\\1', l)
    return l.rstrip()
_數槽詞 = re.compile('^(?:[A-Z]|[A-Z]\\d+|數\\w*|量\\w*|百分\\w*|比例\\w*|價\\w*|num\\w*|number\\w*|rate\\w*|price\\w*|percent\\w*|pct\\w*|amount\\w*|count\\w*|total\\w*|qty\\w*|quantity\\w*|cost\\w*|n\\d*|m\\d*|k\\d*)$', re.I)
_句槽詞 = re.compile('^(?:描述\\w*|說明\\w*|子句\\w*|修飾\\w*|其他\\w*|desc\\w*|phrase\\w*|clause\\w*|rest\\w*|detail\\w*|extra\\w*|appositive\\w*)$', re.I)
_人槽詞 = re.compile('^(?:person\\w*|name\\w*|who|subj\\w*|agent\\w*|名字\\w*|主詞\\w*)$', re.I)

def 槽正(卡行):
    全 = '\n'.join(卡行)
    已 = set(re.findall('<([^<>|.\\s]+)>', 全))
    對, 號, 句用 = ({}, [1, 1], False)
    for n in sorted(已):
        if 卡._槽型(n) != '名' or n.startswith('前文') or n.startswith('物') or n.startswith('時'):
            continue
        if _人槽詞.match(n) and (not re.fullmatch('[A-Z]', n)):
            while f'人{號[1]}' in 已:
                號[1] += 1
            對[n] = f'人{號[1]}'
            已.add(對[n])
            號[1] += 1
        elif _數槽詞.match(n):
            while f'K{號[0]}' in 已:
                號[0] += 1
            對[n] = f'K{號[0]}'
            已.add(對[n])
            號[0] += 1
        elif _句槽詞.match(n) and (not 句用) and ('句' not in 已):
            對[n] = '句'
            句用 = True
    out = []
    for l in 卡行:
        for a, b in 對.items():
            l = l.replace(f'<{a}>', f'<{b}>')
        if re.match('^\\s*則\\s*[:：]', l):

            def 包(m):
                t, 尾 = (m.group(1), m.group(2))
                if '<' not in t or not re.search('[×÷+−*/]|(?<=[\\d>)])-(?=[\\d<(])', t):
                    return m.group(0)
                t = t.replace('*', '×').replace('/', '÷')
                t = re.sub('(?<=[\\d>)])-(?=[\\d<(])', '−', t)
                if not (t.startswith('(') and t.endswith(')')):
                    t = f'({t})'
                return t + 尾
            l = re.sub('(?<!\\S)([\\w<>()×÷+−*/.\\-]*<[^>]+>[\\w<>()×÷+−*/.\\-]*?)([.,;]?)(?=\\s|$)', 包, l)
        out.append(l)
    return (out, 對)

def 配診斷(q, c):
    句們 = [s for s in re.split('(?<=[.?!])\\s+', q) if s.strip()]
    訊 = []
    for 名, 式 in (c.get('定義') or {}).items():
        try:
            rx, _ = 卡.編句型(式)
        except Exception as ex:
            訊.append(f'Pattern {名} = "{式}" cannot be compiled: {ex}')
            continue
        if any((rx.search(s) for s in 句們)):
            continue
        詞 = 式.split()
        到 = 0
        for i in range(len(詞), 0, -1):
            try:
                r2, _ = 卡.編句型(' '.join(詞[:i]))
            except Exception:
                continue
            if any((r2.search(s) for s in 句們)):
                到 = i
                break
        壞 = 詞[到] if 到 < len(詞) else ''
        實 = ''
        if 到:
            try:
                r2, _ = 卡.編句型(' '.join(詞[:到]))
                m2 = next((m for m in (r2.search(s) for s in 句們) if m), None)
                if m2:
                    實 = m2.string[m2.end():m2.end() + 45].strip()
            except Exception:
                pass
        型 = ''
        m = re.fullmatch('\\[?<([^>]+)>\\]?\\W*', 壞)
        if m:
            t = 卡._槽型(m.group(1))
            型 = {'名': ' (a <名> slot only matches 1-3 lowercase words)', '人': ' (<人> matches a capitalized name or he/she/they)', '數': ' (<N>/<K> match a plain number like 75, not 75% or $5)', '動': ' (<V> matches one verb)'}.get(t, '')
        訊.append(f'''Pattern {名} = "{式}" does not match any sentence; it matches up to "{' '.join(詞[:到])}" and fails at "{壞}"{型}.''' + (f' At that point the sentence actually says: "{實}". Copy those words literally, or use <句> for capitalized/long phrases.' if 實 else ' Not even the start matches: copy the sentence\'s first words literally (e.g. "They both").'))
    return '\n'.join(訊)

def 解析模型卡(回):
    行 = [_淨(l) for l in (回 or '').splitlines() if l.strip() and (not l.strip().startswith('```'))]
    行 = [l for l in 行 if not re.match('^\\s*卡式樣|^\\s*Card\\b', l)]
    行, _對 = 槽正(行)
    行 = [l for l in 行 if not re.match('^\\s*例\\s*[:：]', l) or re.search('=>\\s*\\$?-?[\\d,]+(?:\\.\\d+)?\\s*$', l)]
    概念 = next((re.sub('^\\s*概念\\s*[:：]\\s*', '', l) for l in 行 if re.match('^\\s*概念\\s*[:：]', l)), '')
    改寫 = next((re.sub('^\\s*改寫\\s*[:：]\\s*', '', l) for l in 行 if re.match('^\\s*改寫\\s*[:：]', l)), '')
    卡行 = [l for l in 行 if not re.match('^\\s*(概念|改寫)\\s*[:：]', l)]
    卡們 = 卡.解析卡們(卡行)
    卡們 = [x for x in 卡們 if (x.get('名') or '').strip() not in _例卡名 and (not set((x.get('定義') or {}).values()) & _例句型)]
    if not 卡們:
        return (None, 概念, 改寫, '模型回的不是卡（或只抄了範例卡）', 卡行)
    c, 錯 = 卡.編譯(卡們[0])
    return (c if not 錯 else None, 概念, 改寫, '；'.join(錯) if 錯 else '', 卡行)

def 試例(c):
    好, 壞 = ([], [])
    for e in c.get('例') or []:
        題, _答 = 卡._期(e)
        try:
            新, _記 = 卡.套卡(題, c)
        except Exception:
            新 = None
        (好 if 新 and 新 != 題 else 壞).append(e)
    if not 壞:
        return (c, '') if 好 else (None, "Your card has no valid example line. Each example must end with '=> <plain number>' and must be rewritten by your own card.")
    if not 好:
        return (None, 'None of your example problems is rewritten by your own card (the pattern does not match them or the rewrite is rejected): ' + ' | '.join((x[:110] for x in 壞[:2])) + '. Fix the examples so that every example contains a sentence your pattern matches.')
    c2 = _換卡(c, 例=好)
    return (c2, '') if c2 else (c, '')

def 換句(q, 句, 新):
    for s in (句.rstrip('.') + '.', 句):
        if s in q:
            out = q.replace(s, (新 or '').strip())
            return re.sub('\\s+', ' ', out).replace(' .', '.').strip()

    def 正(x):
        x = re.sub('\\b(' + '|'.join(_數詞) + ')\\b', lambda m: str(_數詞[m.group(1).lower()]), x, flags=re.I)
        return re.sub('[^\\w]', '', x.lower())
    目 = 正(句)
    for s in re.split('(?<=[.?!])\\s+', q):
        if 正(s) == 目 or (len(目) > 20 and 正(s).startswith(目[:-2])):
            return re.sub('\\s+', ' ', q.replace(s, (新 or '').strip())).replace(' .', '.').strip()
    return None
_數詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}

def _主(r):
    return 卡._主答(r)

def 一題(d, 表, 追輪=3, 門三秒=180):
    q, 句, g = (d['題目'], d['丟'][0], d['標答'])
    rec = {'題號': d['題號'], '題目': q, '卡點': 卡點(d), '卡住的句': 句, '標答': g, '時間': time.strftime('%Y-%m-%d %H:%M')}
    p = 程式路(句, 表)
    rec['程式路'] = {'命中': [f'{w}→{c}' for w, c, _ in p['命中']], '改寫': p['改寫'], '因': p['因']}
    qp = 換句(q, 句, p['改寫']) if p['改寫'] is not None else None
    if p['改寫'] is not None and qp is None:
        rec['程式路']['因'] += '；原題找不到這句（數字正規化差異）'
    rp = 卡._關卡解(qp) if qp else None
    rec['程式路']['答'] = _主(rp) if rp else None
    回, 家 = 叫(_問.format(題=q, 句=句, 逐字=逐字句(q, 句), 格式=_卡例, 概念=_概念名))
    rec['模型路'] = {'家': 家}
    c, 概念, 改寫, 錯, 卡行 = 解析模型卡(回) if 回 else (None, '', '', 家, [])
    rec['模型路'].update(概念=概念, 改寫=改寫, 卡=卡行[:14], 編譯錯=錯)
    qm, rm = (None, None)
    for 輪 in range(配輪 + 1):
        if c:
            c1, 例敗 = 試例(c)
            if c1 is None:
                敗 = 例敗
                新, 記 = (q, {})
            else:
                if len(c1.get('例') or []) != len(c.get('例') or []):
                    rec['模型路']['例丟'] = rec['模型路'].get('例丟', 0) + len(c.get('例') or []) - len(c1.get('例') or [])
                c = c1
                留 = set(c.get('例') or [])
                卡行 = [l for l in 卡行 if not re.match('^\\s*例\\s*[:：]', l) or re.sub('^\\s*例\\s*[:：]\\s*', '', l).strip() in 留]
                新, 記 = (卡.拆解鏈(q, [c])[0], 卡.套卡(q, c)[1])
                if 新 != q:
                    break
                敗 = 配診斷(q, c) if not (記 or {}).get('成立') else f"The pattern matches, but the rewrite is rejected: {(記 or {}).get('錯')}"
        elif 回:
            敗 = f'The card cannot be parsed/compiled: {錯}'
        else:
            break
        if 輪 == 配輪:
            break
        回2, 家2 = 叫(_追.format(敗=敗 + f'\nStuck sentence: "{句}"', 卡='\n'.join(卡行)))
        rec['模型路'].setdefault('配追', []).append({'輪': 輪 + 1, '敗': 敗[:300], '家': 家2})
        if not 回2:
            break
        c2, 概2, 改2, 錯2, 卡行2 = 解析模型卡(回2)
        if 卡行2:
            c, 錯, 卡行 = (c2, 錯2, 卡行2)
            rec['模型路'].update(卡=卡行[:14], 編譯錯=錯, 改寫=改2 or 改寫)
    if c:
        模型帳[家]['編出'] += 1
        _新, 記 = 卡.套卡(q, c)
        新, 鏈 = 卡.拆解鏈(q, [c])
        qm = 新 if 新 != q else None
        rec['模型路']['套上'] = 新 != q
        rec['模型路']['套卡記'] = {k: v if k != '命中' else str(v)[:200] for k, v in (記 or {}).items() if k in ('成立', '錯', '改', '命中')}
        rec['模型路']['改寫題'] = (qm or '')[:600]
        if qm:
            模型帳[家]['配上'] += 1
        rm = 卡._關卡解(qm) if qm else None
    rec['模型路']['答'] = _主(rm) if rm else None
    有概念 = bool(p['命中'])
    rec['缺型'] = '缺說法' if 有概念 else '缺概念'
    if not 有概念:
        rec['缺的概念'] = 概念 or '（模型沒給）'
    a1, a2 = (rec['程式路']['答'], rec['模型路']['答'])
    rec['兩路一致'] = a1 is not None and a2 is not None and 卡._等(a1, a2)
    rec['原題對'] = {'程式路': a1 is not None and 卡._等(a1, g), '模型路': a2 is not None and 卡._等(a2, g)}
    rec['門'] = None
    門 = None
    rec['追問輪數'] = 0
    rec['進門路'] = '兩路一致' if rec['兩路一致'] else '單路（程式路無答）' if 單路進門 and a1 is None and (a2 is not None) else None
    if not rec['進門路'] and c and rec['模型路'].get('套上'):
        rec['進門路'] = '補門（卡已配上原句、原題另有卡點）'
    if rec['進門路'] and c:
        門 = 卡.三道門(c, 門三秒上限=門三秒)
        模型帳[家]['進門'] += 1
        rec['門'] = {'狀態': 門['狀態'], '門': 門['門'], '救': 門['救'], '害': 門['害'], '救題': 門['救題'][:10], '害題': 門['害題'][:5]}
        for 輪 in range(1, 追輪 + 1):
            if 門['狀態'] == '上線':
                break
            敗 = [x for x in 門['回條'] if '❌' in x or '害' in x][:6]
            回2, 家2 = 叫(_追.format(敗='\n'.join(敗), 卡='\n'.join(卡行)))
            rec['追問輪數'] = 輪
            if not 回2:
                break
            c2, _, _, 錯2, 卡行2 = 解析模型卡(回2)
            if not c2:
                rec.setdefault('追問紀錄', []).append(f'第{輪}輪：{錯2[:80]}')
                continue
            卡行, c = (卡行2, c2)
            門 = 卡.三道門(c, 門三秒上限=門三秒)
            rec.setdefault('追問紀錄', []).append(f"第{輪}輪：{門['狀態']} 門{門['門']} 救{門['救']} 害{門['害']}")
            rec['門'] = {'狀態': 門['狀態'], '門': 門['門'], '救': 門['救'], '害': 門['害'], '救題': 門['救題'][:10], '害題': 門['害題'][:5]}
        if 門['狀態'] != '上線' and 門['救'] > 0 and (門['害'] > 門['救'] / 10):
            長 = 長條件(c, 門)
            rec['長出的條件'] = 長['條件']
            rec['每次加條件後救害變化'] = 長['變化']
            if 長.get('新卡'):
                c = 長['新卡']
                門 = 長['門']
                卡行 = 卡行 + [f"# 長出的條件：{長['條件']}"]
                rec['門'] = {'狀態': 門['狀態'], '門': 門['門'], '救': 門['救'], '害': 門['害'], '救題': 門['救題'][:10], '害題': 門['害題'][:5]}
        if 門['狀態'] == '上線':
            模型帳[家]['過門'] += 1
            with open(待審檔, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'卡行': 卡行, '狀態': '待審（三道門全過，等看品質）', '題號': d['題號'], '門': rec['門'], '時間': rec['時間'], '出處': '高級訂正線第一任'}, ensure_ascii=False) + '\n')
    rec['錯型'] = 錯型(rec)
    g = rec.get('門') or {}
    if g and g.get('救', 0) > 0:
        rec['實題效果'] = {'救': g['救'], '害': g['害'], '救題': g.get('救題'), '害題': g.get('害題'), '長出的條件': rec.get('長出的條件'), '條件變化': rec.get('每次加條件後救害變化'), '各尺': [x for x in 門.get('回條') or [] if '門三' in x][:6] if 門 else None}
    if rec['錯型'] != '過門' and 求助包 is not None:
        求助包.加(rec, 卡行)
    return rec
求助包 = None
配輪 = 3
單路進門 = True
_停詞 = set('the a an and or of to in on for at by with from his her their its he she they it is was were are be has have had then each every this that these those as so but if all some more than'.split())
_尺快 = {}

def _尺題文(名號):
    名, 號 = 名號.split('/', 1)
    號 = re.split('[：:]', 號)[0].strip()
    if 名 not in _尺快:
        try:
            _尺快[名] = {str(x[0]): x[1] for x in 卡._尺題(名)}
        except BaseException:
            _尺快[名] = {}
    return _尺快[名].get(號)

def _換卡(c, 定義=None, 當=None, 例=None):
    d = {k: v for k, v in c.items() if k in ('名', '定義', '當', '則', '除外', '例', '反例')}
    if 例 is not None:
        d['例'] = 例
    if 定義 is not None:
        d['定義'] = 定義
    if 當 is not None:
        d['當'] = 當
    d['則'] = [f'{a} ⇒ {b}' for a, b in c['則']] if c.get('則') and isinstance(c['則'][0], tuple) else c.get('則')
    c2, 錯 = 卡.編譯(d)
    return None if 錯 else c2

def 候選條件(c, 救們, 害們):

    def 命中(q):
        return (卡.套卡(q, c)[1] or {}).get('命中') or []
    救命, 害命 = ([命中(q) for q in 救們], [命中(q) for q in 害們])
    out = []

    def 槽值(hs):
        v = {}
        for h in hs:
            for s, x in (h.get('槽') or {}).items():
                v.setdefault((h['句型'], s), x)
        return v
    救值, 害值 = ([槽值(h) for h in 救命], [槽值(h) for h in 害命])
    鍵們 = sorted({k for v in 救值 + 害值 for k in v})
    for i, a in enumerate(鍵們):
        for b in 鍵們[i + 1:]:
            if a[1] == b[1] or 卡._槽型(a[1]) != 卡._槽型(b[1]):
                continue
            同救 = all((v[a].lower() == v[b].lower() for v in 救值 if a in v and b in v))
            異害 = sum((1 for v in 害值 if a in v and b in v and (v[a].lower() != v[b].lower())))
            if 同救 and 異害 and any((a in v and b in v for v in 救值)):
                定義 = dict(c['定義'])
                定義[b[0]] = re.sub(f'<{re.escape(b[1])}>', f'<{a[1]}>', 定義[b[0]])
                c2 = _換卡(c, 定義=定義)
                if c2:
                    out.append((f'同槽：{b[0]} 的 <{b[1]}> 必須等於 {a[0]} 的 <{a[1]}>', c2))

    def 詞們(q, hs):
        句們 = re.split('(?<=[.?!])\\s+', q)
        ks = {h['句'] - 1 for h in hs if isinstance(h.get('句'), int)}
        txt = ' '.join((句們[k] for k in ks if 0 <= k < len(句們))) or q
        return {w for w in re.findall('[a-z]{3,}', txt.lower()) if w not in _停詞}
    救詞 = set().union(*[詞們(q, h) for q, h in zip(救們, 救命)]) if 救們 else set()
    計 = collections.Counter((w for q, h in zip(害們, 害命) for w in 詞們(q, h) - 救詞))
    for w, _n in 計.most_common(4):
        定義 = dict(c['定義'])
        x = f'除{len(定義)}'
        定義[x] = w
        c2 = _換卡(c, 定義=定義, 當=f"({c.get('當') or ''}) 且 非 有({x})")
        if c2:
            out.append((f'且 非 有(「{w}」)', c2))
    return out

def 量救害(c, 救們, 害們):
    s = sum((1 for q in 救們 if 卡.拆解鏈(q, [c])[0] != q))
    h = sum((1 for q in 害們 if 卡.拆解鏈(q, [c])[0] != q))
    return (s, h)

def 選條件(c, 救們, 害們):
    量們 = []
    for 說, c2 in 候選條件(c, 救們, 害們):
        s, h = 量救害(c2, 救們, 害們)
        量們.append((說, c2, s, h))
    可 = [x for x in 量們 if x[2] > 0 and x[3] <= x[2] / 10]
    best = max(可, key=lambda x: (x[2], -x[3])) if 可 else None
    return (best, [(說, s, h) for 說, _c, s, h in 量們])

def 長條件(c, 門, 門三秒=180):
    救們 = [q for q in (_尺題文(x) for x in 門.get('救題') or []) if q]
    害們 = [q for q in (_尺題文(x) for x in 門.get('害題') or []) if q]
    變化 = [f"原卡：門三 救{門['救']} 害{門['害']}（可看尺逐題 救{len(救們)} 害{len(害們)}）"]
    if not 害們:
        return {'條件': '長尾待人看（害題在只總數尺，沒有逐題名單）', '變化': 變化}
    best, 量們 = 選條件(c, 救們, 害們)
    變化 += [f'候選 {說}：離線 救{s} 害{h}' for 說, s, h in 量們[:6]]
    if not best:
        return {'條件': '長尾待人看（單一條件分不開；拆卡 v2 再做）→ 交 #418', '變化': 變化}
    說, c2, s, h = best
    門2 = 卡.三道門(c2, 門三秒上限=門三秒)
    變化.append(f"採用 {說}：三道門 {門2['狀態']} 救{門2['救']} 害{門2['害']}")
    return {'條件': 說, '變化': 變化, '新卡': c2, '門': 門2}

def 驗收時距():
    p = Path('__internal__/RESULT.json')
    d = json.loads(p.read_text(encoding='utf-8'))
    c, 錯 = 卡.編譯({'名': '故意放寬所求事件槽位', '定義': {'D': '<人> kept the <物> going for <N> minutes', 'Q': 'When did <人> finish the <物2>'}, '當': '有(D) 且 問句 ∈ {Q}', '則': ['D ⇒ <人> spent <N> minutes on the <物>']})
    assert not 錯, 錯
    救們 = [f['question'] for f in d['fixtures'] if f['expected_rewrite'] and f['loose']['text']]
    害們 = [f['question'] for f in d['fixtures'] if not f['expected_rewrite'] and f['loose']['text']]
    print('放寬卡：', 量救害(c, 救們, 害們), '（救, 害）')
    best, 量們 = 選條件(c, 救們, 害們)
    for x in 量們:
        print('  候選', x)
    print('採用：', best[0] if best else None, '→ 救/害', best[2:] if best else None)
    for f in d['fixtures']:
        if best:
            新 = 卡.拆解鏈(f['question'], [best[1]])[0]
            print(f"  {f['case']}：期望改={f['expected_rewrite']} 實際改={新 != f['question']}")
    return best

def 重分類(帳, 表):
    rs = [json.loads(l) for l in open(帳, encoding='utf-8')]
    out = []
    for r in rs:
        if r.get('缺型') != '缺概念':
            continue
        p = 程式路(r['卡住的句'], 表)
        out.append((r['題號'], '缺說法' if p['命中'] else '缺概念', [f'{w}→{c}' for w, c, _ in p['命中']], r['卡住的句'][:90]))
    return out

def 錯型(rec):
    p, m = (rec['程式路'], rec['模型路'])
    if rec.get('進門路') or rec['兩路一致']:
        if rec['門'] and rec['門']['狀態'] == '上線':
            return '過門'
        門 = (rec['門'] or {}).get('門') or {}
        return '門' + ''.join((k for k, v in 門.items() if not v)) + '沒過'
    if m.get('編譯錯'):
        return '模型卡編不出'
    if m.get('套上') is False:
        記 = m.get('套卡記') or {}
        if not 記.get('成立'):
            return '模型卡條件不成立（句型配不到原句）'
        因 = str(記.get('錯') or '')
        return '模型卡改寫被擋：' + ('守恆' if '守恆' in 因 else '填不出' if '填不出' in 因 else '暫留' if '暫留' in 因 else 因[:12])
    if m.get('答') is None and m.get('套上'):
        return '模型改寫後仍拒'
    if p['答'] is None and p['改寫'] is None:
        return '程式路無解（' + ('缺概念' if rec['缺型'] == '缺概念' else '概念有、拼不出') + '）'
    if p['答'] is None:
        return '程式改寫後仍拒'
    return '兩路答案不同'
丟句三檔 = 階 / '高級訂正_丟句三.jsonl'
問句層檔 = 階 / '高級訂正_問句層清單.jsonl'
_問句因 = re.compile('問句讀不出所求|問句的條件讀不出|沒有問題句')

def _服務解(q):
    import 引擎服務
    return 引擎服務.呼叫(str(卡.連線檔), '/solve', {'question': q, 'options': {}}, timeout=120)['result']

def _丟句們(r):
    讀 = r.get('讀解') or {}
    見, out = (set(), [])
    for x in list(讀.get('過程') or []) + list(讀.get('通報') or []) + list(讀.get('通報過程') or []):
        if str(x).startswith('【丟失】第'):
            s = re.sub('^【丟失】第 \\d+ 句讀不出（[^）]*），裡面的數量沒進等式：', '', x).strip()
            if s not in 見:
                見.add(s)
                out.append(s)
    return out

def 選題三(上限=0, 出=丟句三檔, 問層出=問句層檔):
    題庫 = _隨機開發題()
    n收 = n問 = n拒 = n多 = 0
    with open(出, 'w', encoding='utf-8') as fo, open(問層出, 'w', encoding='utf-8') as fq:
        for k, (q, g) in 題庫.items():
            try:
                if 取題.是保留(k):
                    continue
                r = _服務解(q)
            except Exception:
                continue
            if r.get('欄') == '主':
                continue
            n拒 += 1
            丟 = _丟句們(r)
            if len(丟) != 1:
                n多 += 1
                continue
            q2 = 換句(q, 丟[0], '')
            if not q2:
                continue
            try:
                r2 = _服務解(q2)
            except Exception:
                continue
            因2 = r2.get('拒因') or '' if r2.get('欄') != '主' else ''
            row = {'題號': k, '丟': 丟, '拒因': (r.get('拒因') or '')[:80], '標': g, '拿掉後': '答' if r2.get('欄') == '主' else 因2[:100]}
            if 因2 and _問句因.search(因2):
                n問 += 1
                fq.write(json.dumps({**row, '題': q}, ensure_ascii=False) + '\n')
            else:
                n收 += 1
                fo.write(json.dumps(row, ensure_ascii=False) + '\n')
            if 上限 and n收 >= 上限:
                break
    print(f'隨機開發拒答 {n拒}｜丟句數≠1 的 {n多}｜只卡一句且問句讀得出（收）{n收}｜問句層 {n問}', flush=True)
    return (n拒, n多, n收, n問)
包夾 = 階 / '高級訂正_求助包'
層帳檔 = 階 / '高級訂正_求助層帳.jsonl'
群組草稿檔 = 階 / '高級訂正_群組草稿.md'
攢包題數, 攢包分鐘, 包上限 = (3, 15, 10)
_規則 = ('Rules:' + _問.split('Rules:', 1)[1].rsplit('Do NOT repeat', 1)[0]).replace('{概念}', _概念名)

def 記層帳(層, 叫, 回, 卡數, 進門, 過門, 美元=0.0, 秒=0.0, 註='', 記算力=True):
    row = {'時間': time.strftime('%Y-%m-%d %H:%M'), '層': 層, '叫': 叫, '回': 回, '卡': 卡數, '進門': 進門, '過門': 過門, '美元': 美元, '秒': 秒, '註': 註}
    with open(層帳檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
    if 記算力:
        try:
            import 算力帳
            算力帳.add({'任務': '子代理:訂正', '執行者': {'免費': '免費模型', 'Sonnet': 'Claude', '群組': '群組'}.get(層, 層), '模型': {'免費': 'nemotron(OR)/NIM/groq', 'Sonnet': 'sonnet', '群組': '-'}.get(層, 層), '工單': '419', '美元': 美元 if 層 != '免費' else 0.0, '用量%': None, '通過': 過門 > 0, '秒': 秒, '時間': row['時間'], '註': f'高級訂正第三輪 {層}層：叫{叫}回{回}卡{卡數}進門{進門}過門{過門}；{註}'[:200]})
        except Exception as e:
            print('（算力帳記帳失敗：', e, '）')
    return row

class 求助包類:

    def __init__(self):
        self.待 = []
        self.t0 = None
        self.已送 = []
        包夾.mkdir(exist_ok=True)

    def 加(self, rec, 卡行):
        if self.t0 is None:
            self.t0 = time.time()
        self.待.append({'題號': rec['題號'], '卡住的句': rec['卡住的句'], '逐字': 逐字句(rec.get('題目') or '', rec['卡住的句']), '題': rec.get('題目') or '', '錯型': rec.get('錯型'), '免費層的卡': 卡行[:14], '免費層的失敗': (rec.get('模型路') or {}).get('套卡記') or {}, '門回條': ((rec.get('門') or {}).get('狀態'), (rec.get('門') or {}).get('救'), (rec.get('門') or {}).get('害')), '改寫題': (rec.get('模型路') or {}).get('改寫題')})
        if len(self.待) >= 攢包題數 or time.time() - self.t0 >= 攢包分鐘 * 60:
            self.送()

    def 送(self):
        if not self.待:
            return None
        批, self.待, self.t0 = (self.待[:包上限], self.待[包上限:], time.time() if self.待[包上限:] else None)
        名 = f"包_{time.strftime('%m%d-%H%M%S')}_{len(self.已送) + 1}"
        (包夾 / f'{名}.json').write_text(json.dumps(批, ensure_ascii=False, indent=1), encoding='utf-8')
        (包夾 / f'{名}.prompt.txt').write_text(包題文(批), encoding='utf-8')
        self.已送.append(名)
        print('攢包 →', 名, f'{len(批)} 題', flush=True)
        return 名

def 包題文(批):
    L = ['A rule-based reader of English math word problems reads every sentence except the ONE listed for each problem below.', 'A cheaper free model already tried to write a rewrite card and failed (its card and the failure are shown). For EACH problem write ONE new, GENERAL rewrite card (slots, no literal values from the problem).', 'Output format: for each problem, a line `=== <problem id> ===` and then the card lines (and the 概念 / 改寫 lines) only. No commentary.', '', 'Card format (slots are <名稱>; [ ] = optional words; N, K, M are numbers; ∅ means delete the sentence):', _卡例, '', _規則, '']
    for x in 批:
        L += [f"##### problem id: {x['題號']}", f"Problem: {x['題']}", f"Stuck sentence: {x['卡住的句']}", x.get('逐字') or '', f"Why the free model's card failed: {x['錯型']} {json.dumps(x['免費層的失敗'], ensure_ascii=False)[:300]}", 'Its card:', *x['免費層的卡'], '']
    return '\n'.join(L)

def 收卡(包名, 回覆檔, 層='Sonnet', 美元=0.0, 秒=0.0, 門三秒=180):
    批 = json.loads((包夾 / f'{包名}.json').read_text(encoding='utf-8'))
    字 = Path(回覆檔).read_text(encoding='utf-8')
    段們 = {}
    for m in re.finditer('^=+\\s*(\\S+?)\\s*=+\\s*$(.*?)(?=^=+\\s*\\S+?\\s*=+\\s*$|\\Z)', 字, flags=re.M | re.S):
        段們[m.group(1)] = m.group(2)
    卡數 = 進門 = 過門 = 0
    未解 = []
    題庫 = _隨機開發題()
    for x in 批:
        段 = 段們.get(x['題號'])
        if not 段:
            未解.append({**x, '層結果': '沒回卡'})
            continue
        c, 概念, 改寫, 錯, 卡行 = 解析模型卡(段)
        q = (題庫.get(x['題號']) or ('', None))[0] or x['題']
        if not c:
            未解.append({**x, '層結果': '卡編不出：' + 錯})
            continue
        卡數 += 1
        c1, 敗 = 試例(c)
        if c1 is None:
            未解.append({**x, '層結果': '例配不上自己的卡'})
            continue
        c = c1
        留 = set(c.get('例') or [])
        卡行 = [l for l in 卡行 if not re.match('^\\s*例\\s*[:：]', l) or re.sub('^\\s*例\\s*[:：]\\s*', '', l).strip() in 留]
        新, 記 = 卡.套卡(q, c)
        if not 新 or 新 == q:
            未解.append({**x, '層結果': '卡配不上原句：' + str((記 or {}).get('錯') or '不成立')[:80]})
            continue
        進門 += 1
        門 = 卡.三道門(c, 門三秒上限=門三秒)
        長 = None
        if 門['狀態'] != '上線' and 門['救'] > 0 and (門['害'] > 門['救'] / 10):
            長 = 長條件(c, 門, 門三秒)
            if 長.get('新卡'):
                c, 門 = (長['新卡'], 長['門'])
                卡行 = 卡行 + [f"# 長出的條件：{長['條件']}"]
        if 門['狀態'] == '上線':
            過門 += 1
            with open(待審檔, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'卡行': 卡行, '長出的條件': (長 or {}).get('條件'), '狀態': '待審（三道門全過，等看品質）', '題號': x['題號'], '門': {'救': 門['救'], '害': 門['害'], '門': 門['門'], '救題': 門['救題'][:10]}, '時間': time.strftime('%Y-%m-%d %H:%M'), '出處': f'高級訂正線第二任（{層}層）'}, ensure_ascii=False) + '\n')
        else:
            未解.append({**x, '層結果': f"三道門 {門['狀態']} 門{門['門']} 救{門['救']} 害{門['害']}" + (f"｜長條件：{長['條件']}" if 長 else '')})
        print(f"  {x['題號']}：{門['狀態']} 救{門['救']} 害{門['害']} {(長 or {}).get('條件') or ''}", flush=True)
    記層帳(層, 1, len(段們), 卡數, 進門, 過門, 美元, 秒, f'包 {包名}：{len(批)} 題，未解 {len(未解)}')
    (包夾 / f'{包名}.未解.json').write_text(json.dumps(未解, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{層}層 包 {包名}：題 {len(批)}｜回卡 {卡數}｜進門 {進門}｜過門 {過門}｜未解 {len(未解)}', flush=True)
    return 未解

def 群組草稿(包名們):
    L = [f"# 高級訂正 #419 第三輪：要請群組幫忙的題（草稿，{time.strftime('%Y-%m-%d %H:%M')}，未貼文）", '', '免費模型與 Sonnet 都沒寫出能過三道門的卡。每題附：原句、為什麼前兩層沒過。想請大家看：這句該用什麼零件／概念接？', '']
    n = 0
    for 名 in 包名們:
        p = 包夾 / f'{名}.未解.json'
        if not p.exists():
            continue
        for x in json.loads(p.read_text(encoding='utf-8')):
            n += 1
            L += [f"### {x['題號']}", f"- 題：{x['題']}", f"- 卡住的句：{x['卡住的句']}", f"- 免費層：{x.get('錯型')}", f"- Sonnet 層：{x.get('層結果')}", '']
    群組草稿檔.write_text('\n'.join(L), encoding='utf-8')
    print(f'群組草稿 {n} 題 → {群組草稿檔}')
    return n

def 摘要(recs, 出):
    n = len(recs)
    一致 = sum((r['兩路一致'] for r in recs))
    進門 = [r for r in recs if r['門']]
    過 = [r for r in 進門 if r['門']['狀態'] == '上線']
    救 = sum((r['門']['救'] for r in 進門))
    害 = sum((r['門']['害'] for r in 進門))
    型 = collections.Counter((r['錯型'] for r in recs))
    缺 = collections.Counter((r['缺型'] for r in recs))
    缺概念 = collections.defaultdict(list)
    for r in recs:
        if r['缺型'] == '缺概念':
            缺概念[(r.get('缺的概念') or '?').split(',')[0].strip()[:40]].append(r)
    L = [f"# #419 高級訂正 v1 一輪帳（{time.strftime('%Y-%m-%d %H:%M')}）", '', f"題 {n}｜模型給卡 {sum((1 for r in recs if r['模型路'].get('卡')))}｜兩路一致 {一致}｜進三道門 {len(進門)}｜全過（標待審）{len(過)}｜救 {救}｜害 {害}", f"缺型：缺說法 {缺['缺說法']} 題｜缺概念 {缺['缺概念']} 題", '', '## 錯型', *[f'- {k}：{v}' for k, v in 型.most_common()], '', '## 缺概念清單（交 #418：讀英文六十三／Codex 補骨架）', '']
    for k, rs in sorted(缺概念.items(), key=lambda kv: -len(kv[1])):
        L.append(f'- **{k}**（{len(rs)} 題）')
        for r in rs[:2]:
            L.append(f"  - {r['題號']}：{r['卡住的句'][:160]}")
    L += ['', '## 分模型（叫／回／編出卡／配上原句／進門／過門）']
    for 名, n in 模型帳.items():
        L.append(f"- {名}：叫 {n['叫']}｜回 {n['回']}｜編出 {n['編出']}｜配上 {n['配上']}｜進門 {n['進門']}｜過門 {n['過門']}｜過門率 {n['過門'] / n['進門']:.0%}" if n['進門'] else f"- {名}：叫 {n['叫']}｜回 {n['回']}｜編出 {n['編出']}｜配上 {n['配上']}｜進門 0")
    長 = [r for r in recs if r.get('長出的條件')]
    if 長:
        L += ['', '## 長出的條件']
        for r in 長:
            L.append(f"- {r['題號']}：{r['長出的條件']}")
            L += [f'  - {x}' for x in r.get('每次加條件後救害變化') or []]
    L += ['', '## 逐題（一行）']
    for r in recs:
        L.append(f"- {r['題號']}｜{r.get('缺型')}｜{r.get('錯型')}｜程式路 {r['程式路'].get('答')}｜模型路 {r['模型路'].get('答')}｜標 {r['標答']}｜{r['卡住的句'][:90]}" + (f"｜例外 {r['例外'][:80]}" if r.get('例外') else ''))
    Path(出).write_text('\n'.join(L), encoding='utf-8')

def main():
    global 帳檔, 求助包
    os.environ.setdefault('卡禁本機', '1')
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['跑', '驗收時距', '重分類', '重摘要', '補門', '選題三', '收卡', '群組草稿'])
    ap.add_argument('--包')
    ap.add_argument('--回覆檔')
    ap.add_argument('--層', default='Sonnet')
    ap.add_argument('--美元', type=float, default=0.0)
    ap.add_argument('--秒', type=float, default=0.0)
    ap.add_argument('--上限', type=int, default=0)
    ap.add_argument('--題數', type=int, default=30)
    ap.add_argument('--試', type=int, default=0)
    ap.add_argument('--丟句檔')
    ap.add_argument('--摘要', default=str(階 / '高級訂正帳_摘要.md'))
    ap.add_argument('--門三秒', type=int, default=180)
    ap.add_argument('--帳', default=str(帳檔))
    ap.add_argument('--輪名', default='第二輪')
    a = ap.parse_args()
    表 = 讀概念表()
    if a.cmd == '選題三':
        選題三(a.上限)
        return
    if a.cmd == '收卡':
        收卡(a.包, a.回覆檔, a.層, a.美元, a.秒, a.門三秒)
        return
    if a.cmd == '群組草稿':
        群組草稿(a.包.split(','))
        return
    if a.cmd == '驗收時距':
        驗收時距()
        return
    if a.cmd == '重摘要':
        recs = [r for r in (json.loads(l) for l in open(a.帳, encoding='utf-8')) if r.get('輪', '第一輪') == a.輪名]
        for r in recs:
            m = r.get('模型路') or {}
            家 = m.get('家') or '?'
            if str(家).startswith('模型叫不到'):
                家 = '全部叫不到'
            模型帳[家]['叫'] += 1 + len(m.get('配追') or [])
            模型帳[家]['回'] += (1 if m.get('卡') else 0) + sum((1 for x in m.get('配追') or [] if x.get('家') and (not str(x['家']).startswith('模型叫不到'))))
            模型帳[家]['編出'] += 1 if m.get('卡') and (not m.get('編譯錯')) else 0
            模型帳[家]['配上'] += 1 if m.get('套上') else 0
            模型帳[家]['進門'] += 1 if r.get('門') else 0
            模型帳[家]['過門'] += 1 if (r.get('門') or {}).get('狀態') == '上線' else 0
        摘要(recs, a.摘要)
        print('摘要 →', a.摘要, len(recs), '題')
        return
    if a.cmd == '補門':
        rows = [r for r in (json.loads(l) for l in open(a.帳, encoding='utf-8')) if r.get('輪') == a.輪名 and (r.get('模型路') or {}).get('套上')]
        for i, r in enumerate(rows, 1):
            m = r['模型路']
            cs = 卡.解析卡們(m['卡'])
            cs = [x for x in cs if (x.get('名') or '').strip() not in _例卡名]
            c, 錯 = 卡.編譯(cs[0]) if cs else (None, ['沒卡'])
            out = {'題號': r['題號'], '輪': a.輪名 + '補門', '卡住的句': r['卡住的句'], '標答': r['標答'], '缺型': r.get('缺型'), '程式路': r['程式路'], '模型路': {k: m.get(k) for k in ('家', '概念', '卡', '改寫題', '答')}, '兩路一致': False, '進門路': '補門（卡已配上原句、原題另有卡點）', '時間': time.strftime('%Y-%m-%d %H:%M')}
            if 錯:
                out.update(門=None, 錯型='補門：卡編不出')
            else:
                try:
                    門 = 卡.三道門(c, 門三秒上限=a.門三秒)
                    out['門'] = {'狀態': 門['狀態'], '門': 門['門'], '救': 門['救'], '害': 門['害'], '救題': 門['救題'][:10], '害題': 門['害題'][:5]}
                    if 門['狀態'] != '上線' and 門['救'] > 0 and (門['害'] > 門['救'] / 10):
                        長 = 長條件(c, 門, a.門三秒)
                        out['長出的條件'], out['每次加條件後救害變化'] = (長['條件'], 長['變化'])
                        if 長.get('新卡'):
                            門 = 長['門']
                            out['門'] = {'狀態': 門['狀態'], '門': 門['門'], '救': 門['救'], '害': 門['害'], '救題': 門['救題'][:10], '害題': 門['害題'][:5]}
                    if 門['狀態'] == '上線':
                        with open(待審檔, 'a', encoding='utf-8') as f:
                            f.write(json.dumps({'卡行': m['卡'], '長出的條件': out.get('長出的條件'), '狀態': '待審（三道門全過，等看品質）', '題號': r['題號'], '門': out['門'], '時間': out['時間'], '出處': '高級訂正線第一任'}, ensure_ascii=False) + '\n')
                    out['錯型'] = '過門' if 門['狀態'] == '上線' else '門' + ''.join((k for k, v in (門['門'] or {}).items() if not v)) + '沒過'
                    out['回條'] = 門['回條'][:8]
                except Exception as e:
                    out.update(門=None, 錯型='補門例外', 例外=repr(e)[:200])
            with open(帳檔, 'a', encoding='utf-8') as f:
                f.write(json.dumps(out, ensure_ascii=False) + '\n')
            g = out.get('門') or {}
            print(f"[{i}/{len(rows)}] {r['題號']} {out['錯型']} 救{g.get('救')} 害{g.get('害')} {out.get('長出的條件') or ''}", flush=True)
        return
    if a.cmd == '重分類':
        out = 重分類(a.帳, 表)
        n = collections.Counter((x[1] for x in out))
        print(f"第一輪缺概念 {len(out)} 題 → 概念表 {len(表)} 行重比：缺說法 {n['缺說法']}｜仍缺概念 {n['缺概念']}")
        for x in out:
            print('  ', *x)
        return
    帳檔 = Path(a.帳)
    題們 = 選題(a.丟句檔, a.試 or a.題數)
    print(f'選題 {len(題們)}；概念表 {len(表)} 行', flush=True)
    求助包 = 求助包類()
    t起 = time.time()
    recs = []
    for i, d in enumerate(題們, 1):
        try:
            r = 一題(d, 表, 門三秒=a.門三秒)
        except Exception as e:
            r = {'題號': d['題號'], '卡點': 卡點(d), '卡住的句': d['丟'][0], '標答': d['標答'], '例外': repr(e)[:200], '程式路': {'答': None, '改寫': None}, '模型路': {}, '兩路一致': False, '門': None, '缺型': '?', '錯型': '例外'}
        r['輪'] = a.輪名
        recs.append(r)
        with open(帳檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(f"[{i}/{len(題們)}] {r['題號']} {r.get('缺型')} {r.get('錯型')} 程式 {r['程式路'].get('答')} 模型 {r['模型路'].get('答')} 標 {r['標答']}", flush=True)
    求助包.送()
    摘要(recs, a.摘要)
    for 名, n in 模型帳.items():
        記層帳('免費', n['叫'], n['回'], n['編出'], n['進門'], n['過門'], 0.0, time.time() - t起, f'{名}；{a.輪名}；進包 {len(求助包.已送)} 包', 記算力=True)
    print('摘要 →', a.摘要, '；求助包', 求助包.已送, flush=True)
if __name__ == '__main__':
    main()
