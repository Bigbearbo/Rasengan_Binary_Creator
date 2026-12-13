# -*- coding: utf-8 -*-
import collections, hashlib, json, random, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv, sys.argv = (sys.argv, sys.argv[:1])
import 逐句閱讀測驗 as X
import 逐句_qwen臂 as Qw
sys.argv = _argv
import zerogpu
OUT = HERE / '接問_結果.json'
L = 'ABCDEFGHIJ'

class 待答(Exception):
    pass

def 問(p, 臂):
    if 臂 == 'nemotron':
        return X.問(p)
    if 臂 == '先驗':
        return 'A'
    if 臂 == '全否':
        return 'no'
    k = Qw.指紋(p)
    if k in Qw.快:
        t = Qw.快[k]['回'] or ''
        return re.sub('<think>.*?</think>', '', t, flags=re.S).strip()
    if p not in Qw.待:
        Qw.待.append(p)
    raise 待答()
_上 = 'buys?|bought|gets?|got|receives?|received|earns?|earned|finds?|found|adds?|added|collects?|collected|wins?|won|picks?|picked|gains?|gained|grows?|grew|saves?|saved|makes?|made|bakes?|baked|catch(?:es)?|caught|borrows?|borrowed|orders?|ordered|grabs?|grabbed|harvests?|harvested'
_下 = 'uses?|used|tore|tears?|burst|bursts|loses?|lost|spends?|spent|eats?|ate|eaten|gives?|gave|given|sells?|sold|breaks?|broke|broken|drinks?|drank|pays?|paid|donates?|donated|throws?|threw|removes?|removed|took out|takes out|drops?|dropped|returns?|returned|leaves?|left|lends?|lent|melts?|melted|dies?|died|pops?|popped|ran out'
_比 = '\\b(more|less|fewer|times|twice|thrice|than|half as|as many|as much|longer|shorter|older|younger|taller|heavier|cheaper|faster|slower|double|triple)\\b'
_每 = '\\b(per|each|every|average)\\b|/\\s*[a-z]+|\\ban?\\s+(hour|day|week|month|year|minute|night|morning|time|trip|piece|pound|item|person)\\b|\\b(daily|weekly|monthly|hourly|yearly|annually)\\b'

def 方向(句, x):
    前 = ' '.join(re.findall("[a-z']+", 句[:x['起']].lower())[-4:])
    後 = ' '.join(re.findall("[a-z']+", 句[x['起'] + len(x['字']):].lower())[:4])
    w = 前 + ' | ' + 後
    if re.search('\\b(' + _下 + ')\\b', w):
        return -1
    if re.search('\\b(' + _上 + ')\\b', w):
        return 1
    return None

def 附每(句, x):
    d = X.鎖定每(句, x)
    if d:
        return d
    後 = 句[x['起'] + len(x['字']):].lower()
    m = re.match("\\s*(?:[a-z\\-']+\\s+){0,3}?(?:per|each|every|an?)\\s+([a-z]+)", 後) or re.match("\\s*(?:[a-z\\-']+\\s*)?/\\s*([a-z]+)", 後)
    if m and m.group(1) not in X._停 and (m.group(1) not in ('lot', 'few', 'little', 'total', 'box', 'bag', 'pack')):
        return re.sub('s$', '', m.group(1))
    if re.match("\\s*(?:[a-z\\-']+\\s+){0,3}?each\\b", 後):
        return 'one'
    前 = 句[:x['起']].lower()
    m = re.search("\\b(?:each|every|per)\\s+([a-z]+)\\s+(?:[a-z']+\\s+){0,3}$", 前)
    if m and m.group(1) not in X._停:
        return re.sub('s$', '', m.group(1))
    return None

def 每候(句, 物):
    c = []
    for m in re.finditer('\\b(?:per|each|every|an?)\\s+(?:single\\s+)?([a-z]+)', 句.lower()):
        w = re.sub('s$', '', m.group(1))
        if w not in X._停 and w not in c and (w != 物) and (w not in ('lot', 'few', 'little', 'total')):
            c.append(w)
    for m in re.finditer('/\\s*([a-z]+)', 句.lower()):
        w = m.group(1)
        if w not in c and w != 物:
            c.append(w)
    for w in X.單位詞 + X.時間單位詞:
        if re.search('\\b' + w + 's?\\b', 句.lower()) and w not in c and (w != 物):
            c.append(w)
    return c[:6]

def 物候(句, x):
    c = [x['物']]
    後 = re.split('[,.;:?!]', 句[x['起'] + len(x['字']):])[0].lower()
    m = re.match('\\s*([a-z\\-]+)\\s+of\\s+([a-z\\-]+(?:\\s+[a-z\\-]+)?)', 後)
    if m:
        for w in (m.group(2), m.group(1)):
            w = re.sub('s$', '', w.strip())
            if w not in c and w not in X._停:
                c.append(w)
    return [w for w in c if w][:4]
版們 = {'v2': {'頭': 'Read the passage, then answer one short question about ONE sentence. Do not solve the problem.', '尾': 'Answer with one letter only.\nAnswer:', '種': {'有': 'how many {物} there are, or how much someone has (an amount or a size)', '率': 'an amount for EACH one (for each {每})', '價': 'the price or cost of one {物}', '變': '{物} that someone gets, buys, uses, loses or spends (the amount changes)', '比': 'a comparison with another amount (more than, less than, times as many)', '部': 'a part or percent of a group'}, '種問': 'In this sentence, what does "{N}" describe?', '重問': 'Look only at the words right next to "{N}" in this sentence. Which one is it?', '每問': '"{N} {物}" is for each what?', '增問': 'Because of this sentence, does {主} end up with more {物} or less {物}?', '誰問': 'In this sentence, whose {物} is "{N}"?', '比基問': '"{N}" is compared with whom or what?', '比式問': 'How does "{N}" compare?'}}
版們['v3'] = dict(版們['v2'], 排序='先驗', 程式鎖每=True, 驗增減=False, 問數=3)

def 先驗(句, x, ks):
    s, 後 = (句.lower(), 句[x['起'] + len(x['字']):].lower()[:40])
    pri = []
    if x['百'] or x['值'].denominator != 1:
        pri.append('部')
    if re.match("\\s*(?:[a-z\\-']+\\s+){0,2}?(more|less|fewer|times|longer|shorter|older|younger|taller|than)\\b", 後):
        pri.append('比')
    if x['錢'] or 'cent' in x['物']:
        if re.search('\\b(cost|costs|price|priced|each|apiece|per|charges?)\\b|\\bfor \\$', s):
            pri.append('價')
    if 附每(句, x):
        pri.append('率')
    if 方向(句, x) is not None and (not re.search('\\b(has|have|had|there (?:are|is|were|was))\\b', s)):
        pri.append('變')
    pri.append('有')
    return [k for k in pri if k in ks] + [k for k in ks if k not in pri]

def 雜湊(版):
    return hashlib.sha256(json.dumps(版們[版], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]

def 選(上文, 句, 題, 選項, 版, 臂):
    v = 版們[版]
    opts = list(選項) + ['Other: none of these fits']
    body = '\n'.join((f'{L[i]}. {o}' for i, o in enumerate(opts)))
    p = f'''{v['頭']}\n\nPassage: {上文}\n\nSentence: "{句}"\n\nQuestion: {題}\n{body}\n\n{v['尾']}'''
    t = 問(p, 臂) or ''
    m = re.search('\\b([A-J])\\b', t.strip().split('\n')[0] if t.strip() else '') or re.search('\\b([A-J])\\b', t)
    if not m:
        return (None, t)
    i = L.index(m.group(1))
    return (None if i >= len(opts) - 1 else i, t)

def 可種(句, x, 版):
    s = 句.lower()
    k = ['有']
    if 附每(句, x) or re.search(_每, s):
        k.append('率')
    if x['錢'] or re.search('\\b(cost|costs|price|priced|charges?|sells? for|for \\$)\\b', s):
        k.append('價')
    if 方向(句, x) is not None or re.search('\\b(' + _上 + '|' + _下 + ')\\b', s):
        k.append('變')
    if re.search(_比, s):
        k.append('比')
    if x['百'] or x['值'].denominator != 1 or re.search('\\b(of the|of them|of his|of her|of their|percent)\\b', s):
        k.append('部')
    return k

def 驗種(句, x, 種, 鎖, v=None):
    if 種 is None:
        return 'Other／看不懂'
    d = 附每(句, x)
    if 種 == '有' and d and (d != x['物']):
        return f'數字自己帶「每 {d}」，不是存量'
    if 種 == '有' and (v or {}).get('驗增減', True) and (方向(句, x) is not None) and (not re.search('\\b(has|have|had|there (?:are|is|were|was))\\b', 句.lower())):
        return '數字旁邊有增減動詞，不是存量'
    if 種 == '率' and (not (d or 每候(句, x['物']))):
        return '說是每…但句中沒有每什麼'
    if 種 == '變' and 方向(句, x) is None and (x['錢'] is False) and (not re.search('\\b(' + _上 + '|' + _下 + ')\\b', 句.lower())):
        return '說是增減但句中沒有增減動詞'
    return None

def 讀一句(上文, 句, 版, 臂):
    v = 版們[版]
    數們 = X.抽數(句) if v.get('問數') else X.抽數(句)[:4]
    已種 = []
    步 = []
    if not 數們:
        return (None, '轉不出', 步)
    人 = X.名字們(上文, 句)
    行 = []
    for x in 數們:
        N = x['字'].strip()
        鎖 = {'數': X._vs(x['值']), '物': x['物']}
        物s = 物候(句, x)
        if len(物s) >= 2:
            i, raw = 選(上文, 句, f'In this sentence, what does "{N}" count or measure?', 物s, 版, 臂)
            步.append({'格': '物', '問': N, '選項': 物s, '答': raw, '驗': '過' if i is not None else 'Other'})
            if i is not None:
                鎖['物'] = 物s[i]
        ks = 可種(句, x, 版)
        if v.get('排序') == '先驗':
            ks = 先驗(句, x, ks)
        繼 = v.get('問數') and 數們.index(x) >= v['問數']
        if 繼 or (v.get('程式鎖每') and 附每(句, x) and (附每(句, x) != 'one')):
            種 = '率' if not 繼 else next((t for xx, t in reversed(已種) if xx['錢'] == x['錢']), 已種[-1][1] if 已種 else '有')
            步.append({'格': '種類', '問': N, '程式鎖': 種, '由': '繼承' if 繼 else '數字自帶每'})
            ks = None
        每s = [w for w in 每候(句, 鎖['物'])]

        def 選項們(ks):
            return [v['種'][k].format(物=鎖['物'], 每='/'.join(每s[:3]) or 'one') for k in ks]
        if ks is not None:
            種 = None
        for 次, 題 in enumerate([v['種問'], v['重問']] if ks is not None else []):
            順 = ks if 次 == 0 else ks[1:] + ks[:1] if v.get('排序') == '先驗' else ks[::-1]
            i, raw = 選(上文, 句, 題.format(N=N), 選項們(順), 版, 臂)
            候 = 順[i] if i is not None else None
            why = 驗種(句, x, 候, 鎖, v)
            步.append({'格': '種類', '問': N, '第幾次': 次 + 1, '選項': 順, '答': raw, '驗': why or '過'})
            if why is None:
                種 = 候
                break
        if 種 is None:
            return (None, '拒', 步)
        鎖['種'] = 種
        已種.append((x, 種))
        主候 = [n for n in 人 if n.lower() != 鎖['物']]
        主 = 主候[0] if 主候 else 'it'
        if 種 in ('有', '率', '變', '比', '部') and len(主候) >= 2:
            i, raw = 選(上文, 句, v['誰問'].format(物=鎖['物'], N=N), 主候, 版, 臂)
            步.append({'格': '誰', '問': N, '選項': 主候, '答': raw, '驗': '過' if i is not None else 'Other'})
            if i is not None:
                主 = 主候[i]
        鎖['誰'] = 主
        if 種 == '有':
            行.append(f"have({主}, {鎖['物']}, {鎖['數']}, -)")
        elif 種 == '價':
            行.append(f"price({(鎖['物'] if 鎖['物'] != 'dollar' else 'item')}, {鎖['數']}, each)")
        elif 種 == '部':
            行.append(f"subset({主}, {鎖['物']}, {鎖['數']})")
        elif 種 == '率':
            d = 附每(句, x)
            cs = [w for w in 每s if w != 鎖['物'] and w != 主.lower()]
            if d and d != 'one':
                每 = d
                步.append({'格': '每', '問': N, '程式鎖': d})
            elif len(cs) == 1:
                每 = cs[0]
            elif cs:
                每 = None
                for 次 in range(2):
                    i, raw = 選(上文, 句, v['每問'].format(N=N, 物=鎖['物']) if 次 == 0 else f'Which word comes right after "each", "per" or "every" for "{N}"?', cs, 版, 臂)
                    步.append({'格': '每', '問': N, '第幾次': 次 + 1, '選項': cs, '答': raw, '驗': '過' if i is not None else 'Other'})
                    if i is not None:
                        每 = cs[i]
                        break
                if 每 is None:
                    return (None, '拒', 步)
            else:
                return (None, '轉不出', 步)
            行.append(f"rate({主}, {鎖['物']}, {鎖['數']}, {每})")
        elif 種 == '變':
            向 = 方向(句, x)
            if 向 is None:
                i, raw = 選(上文, 句, v['增問'].format(主=主, 物=鎖['物']), [f"more {鎖['物']}", f"less {鎖['物']}"], 版, 臂)
                步.append({'格': '增減', '問': N, '答': raw, '驗': '過' if i is not None else 'Other'})
                if i is None:
                    return (None, '拒', 步)
                向 = 1 if i == 0 else -1
            else:
                步.append({'格': '增減', '問': N, '程式鎖': 向})
            行.append(f"change({主}, {鎖['物']}, {('' if 向 > 0 else '-')}{鎖['數']})")
        elif 種 == '比':
            基候 = [n for n in 人 if n != 主] or ['before']
            基 = 基候[0]
            if len(基候) >= 2:
                i, raw = 選(上文, 句, v['比基問'].format(N=N), 基候, 版, 臂)
                步.append({'格': '比基', '問': N, '選項': 基候, '答': raw})
                if i is None:
                    return (None, '拒', 步)
                基 = 基候[i]
            i, raw = 選(上文, 句, v['比式問'].format(N=N), ['that many MORE', 'that many LESS', 'that many TIMES'], 版, 臂)
            步.append({'格': '比式', '問': N, '答': raw})
            if i is None:
                return (None, '拒', 步)
            ref, n = (f"have({基}, {鎖['物']}, ?, -)", 鎖['數'])
            e = [f'add({ref}, {n})', f'sub({ref}, {n})', f'mul({n}, {ref})'][i]
            行.append(f"have({主}, {鎖['物']}, {e}, -)")
    return (行, None, 步)
版們['v4'] = {'頭': 'Read the passage, then answer one short question about ONE sentence. Do not solve the problem.', '每問': 'In this sentence, is "{N}" an amount for EACH ONE of something (like per hour, each box, every day)? If yes, write that one thing, using one word from the sentence. If no, write no.', '每重問': 'Finish with one word from the sentence, or write no: "{N} {物} for each ___"', '價問': 'In this sentence, is "{N}" the price of ONE single thing? Answer yes or no.', '比問': 'In this sentence, is "{N}" how much MORE, how much LESS, or how many TIMES compared with another amount? Answer more, less, times, or no.', '變問': 'Is "{N} {物}" something {主} already has, or something {主} gets or loses in this sentence? Answer has, gets, or loses.', '誰問': 'In this sentence, whose {物} is "{N}"? Answer with one name or word from the sentence.', '尾': 'Answer:'}

def 短(上文, 句, 題, 版, 臂):
    v = 版們[版]
    p = f'''{v['頭']}\n\nPassage: {上文}\n\nSentence: "{句}"\n\nQuestion: {題}\n{v['尾']}'''
    t = (問(p, 臂) or '').strip()
    t = re.sub('^(answer\\s*:)\\s*', '', t, flags=re.I).strip().split('\n')[0].strip(' ."\'*').lower()
    return t

def 讀一句_開放(上文, 句, 版, 臂):
    v = 版們[版]
    數們 = X.抽數(句)
    步, 行, 已種 = ([], [], [])
    if not 數們:
        return (None, '轉不出', 步)
    人 = X.名字們(上文, 句)
    字們 = set(re.findall('[a-z]+', 句.lower()))
    for j, x in enumerate(數們):
        N, 物, 數 = (x['字'].strip(), x['物'], X._vs(x['值']))
        主候 = [n for n in 人 if n.lower() != 物]
        主 = 主候[0] if 主候 else 'it'
        if j >= 3:
            種, 參 = next(((t, p) for xx, t, p in reversed(已種) if xx['錢'] == x['錢']), 已種[-1][1:])
            步.append({'格': '種類', '問': N, '程式鎖': 種, '由': '繼承'})
        else:
            ks = 可種(句, x, 版)
            種, 參 = ('有', None)
            if '率' in ks:
                for 次 in range(2):
                    a = 短(上文, 句, (v['每問'] if 次 == 0 else v['每重問']).format(N=N, 物=物), 版, 臂)
                    w = re.sub('s$', '', (re.findall('[a-z]+', a) or [''])[-1 if a.startswith('yes') else 0])
                    if a.startswith('no'):
                        驗 = '過(否)'
                    elif w and (w in 字們 or w + 's' in 字們) and (w != 物) and (w not in X._停):
                        驗 = '過'
                        種, 參 = ('率', w)
                    else:
                        驗 = f'「{w}」不在句中或等於數的物'
                    步.append({'格': '每', '問': N, '第幾次': 次 + 1, '答': a, '驗': 驗})
                    if 驗.startswith('過'):
                        break
                else:
                    return (None, '拒', 步)
            if 種 == '有' and '價' in ks:
                a = 短(上文, 句, v['價問'].format(N=N), 版, 臂)
                步.append({'格': '價', '問': N, '答': a, '驗': '過' if a[:3] in ('yes', 'no') else '答非所問'})
                if a.startswith('yes'):
                    種 = '價'
            if 種 == '有' and '比' in ks:
                a = 短(上文, 句, v['比問'].format(N=N), 版, 臂)
                步.append({'格': '比', '問': N, '答': a})
                if a[:4] in ('more', 'less') or a.startswith('times'):
                    種, 參 = ('比', a[:4])
            if 種 == '有' and '變' in ks:
                a = 短(上文, 句, v['變問'].format(N=N, 物=物, 主=主), 版, 臂)
                步.append({'格': '增減', '問': N, '答': a})
                if a.startswith('get'):
                    種, 參 = ('變', 1)
                elif a.startswith('lose'):
                    種, 參 = ('變', -1)
            if 種 == '有' and '部' in ks and (x['百'] or x['值'].denominator != 1):
                種 = '部'
        已種.append((x, 種, 參))
        if len(主候) >= 2 and j < 3:
            a = 短(上文, 句, v['誰問'].format(N=N, 物=物), 版, 臂)
            hit = [n for n in 主候 if n.lower() in a]
            步.append({'格': '誰', '問': N, '答': a, '驗': '過' if hit else '不在候選'})
            if hit:
                主 = hit[0]
        if 種 == '有':
            行.append(f'have({主}, {物}, {數}, -)')
        elif 種 == '價':
            行.append(f"price({(物 if 物 != 'dollar' else 'item')}, {數}, each)")
        elif 種 == '部':
            行.append(f'subset({主}, {物}, {數})')
        elif 種 == '率':
            行.append(f'rate({主}, {物}, {數}, {參})')
        elif 種 == '變':
            行.append(f"change({主}, {物}, {('' if 參 > 0 else '-')}{數})")
        elif 種 == '比':
            基 = next((n for n in 人 if n != 主), 'before')
            ref = f'have({基}, {物}, ?, -)'
            e = {'more': f'add({ref}, {數})', 'less': f'sub({ref}, {數})'}.get(參, f'mul({數}, {ref})')
            行.append(f'have({主}, {物}, {e}, -)')
    return (行, None, 步)
版們['v5'] = dict(版們['v4'], 變問='In this sentence, does {主} lose, use up, spend, or give away "{N} {物}"? Answer yes or no.', 五=True)
版們['v6'] = dict(版們['v5'], 六=True)
版們['v7'] = dict(版們['v6'], 不問每=True)

def 讀一句_五(上文, 句, 版, 臂):
    v = 版們[版]
    數們 = X.抽數(句)
    步, 行, 已種 = ([], [], [])
    if not 數們:
        return (None, '轉不出', 步)
    人 = X.名字們(上文, 句)
    合每 = set()
    for m in re.finditer('\\b(?:per|each|every|an?)\\s+(?:single\\s+)?([a-z]+)|/\\s*([a-z]+)', 句.lower()):
        合每.add(re.sub('s$', '', m.group(1) or m.group(2)))
    for x2 in 數們:
        d = 附每(句, x2)
        if d:
            合每.add(d)
    合每 -= X._停 | {'lot', 'few', 'little', 'total', 'one'}
    for j, x in enumerate(數們):
        N, 物, 數 = (x['字'].strip(), x['物'], X._vs(x['值']))
        主候 = [n for n in 人 if n.lower() != 物]
        主 = 主候[0] if 主候 else 'it'
        if j >= 3:
            種, 參 = next(((t, p) for xx, t, p in reversed(已種) if xx['錢'] == x['錢']), 已種[-1][1:])
            步.append({'格': '種類', '問': N, '程式鎖': 種, '由': '繼承'})
        else:
            ks = 可種(句, x, 版)
            種, 參 = ('有', None)
            if x['百'] or x['值'].denominator != 1:
                種 = '部'
                步.append({'格': '種類', '問': N, '程式鎖': '部', '由': '百分比／分數'})
            if 種 == '有' and '價' in ks:
                a = 短(上文, 句, v['價問'].format(N=N), 版, 臂)
                步.append({'格': '價', '問': N, '答': a, '驗': '過' if a[:3] in ('yes', 'no') else '答非所問'})
                if a.startswith('yes'):
                    種 = '價'
            d = 附每(句, x)
            if v.get('六') and 種 == '有' and (d == 'one'):
                種, 參 = ('價', None) if x['錢'] else ('率', 'one')
                步.append({'格': '種類', '問': N, '程式鎖': 種, '由': '數後 each'})
            if 種 == '有' and d and (d != 'one') and (d != 物):
                種, 參 = ('率', d)
                步.append({'格': '每', '問': N, '程式鎖': d, '由': '數字自帶每'})
            elif 種 == '有' and 合每 - {物} and (not v.get('不問每')):
                for 次 in range(2):
                    a = 短(上文, 句, (v['每問'] if 次 == 0 else v['每重問']).format(N=N, 物=物), 版, 臂)
                    w = re.sub('s$', '', (re.findall('[a-z]+', a) or [''])[-1 if a.startswith('yes') else 0])
                    if a.startswith('no'):
                        驗 = '過(否)'
                    elif w in 合每 and w != 物:
                        驗 = '過'
                        種, 參 = ('率', w)
                    else:
                        驗 = f'「{w}」不是句中 per／each／every 後的字'
                    步.append({'格': '每', '問': N, '第幾次': 次 + 1, '選項來源': sorted(合每), '答': a, '驗': 驗})
                    if 驗.startswith('過'):
                        break
                else:
                    return (None, '拒', 步)
            if 種 == '有' and '比' in ks:
                a = 短(上文, 句, v['比問'].format(N=N), 版, 臂)
                步.append({'格': '比', '問': N, '答': a})
                if a[:4] in ('more', 'less') or a.startswith('times'):
                    種, 參 = ('比', a[:4])
            if 種 == '有' and 方向(句, x) == -1:
                a = 短(上文, 句, v['變問'].format(N=N, 物=物, 主=主), 版, 臂)
                步.append({'格': '增減', '問': N, '答': a})
                if a.startswith('yes'):
                    種, 參 = ('變', -1)
        已種.append((x, 種, 參))
        if 種 == '有':
            行.append(f'have({主}, {物}, {數}, -)')
        elif 種 == '價':
            行.append(f"price({(物 if 物 != 'dollar' else 'item')}, {數}, each)")
        elif 種 == '部':
            後 = 句[x['起'] + len(x['字']):].lower()
            if v.get('六') and re.match('\\s*(?:of|percent of)\\s+(?:the|all|them|his|her|their)\\b', 後):
                行.append(f'subset({主}, {物}, {數})')
            else:
                行.append(f'percent({主}, {物}, {數})')
        elif 種 == '率':
            行.append(f'rate({主}, {物}, {數}, {參})')
        elif 種 == '變':
            行.append(f'change({主}, {物}, -{數})')
        elif 種 == '比':
            基 = next((n for n in 人 if n != 主), 'before')
            ref = f'have({基}, {物}, ?, -)'
            e = {'more': f'add({ref}, {數})', 'less': f'sub({ref}, {數})'}.get(參, f'mul({數}, {ref})')
            行.append(f'have({主}, {物}, {e}, -)')
    return (行, None, 步)
_原讀一句 = 讀一句

def 讀一句(上文, 句, 版, 臂):
    if 版們[版].get('五'):
        return 讀一句_五(上文, 句, 版, 臂)
    return (讀一句_開放 if 版們[版].get('每問', '').startswith('In this sentence, is') else _原讀一句)(上文, 句, 版, 臂)

def 驗收集(Q, R, 寫, 開發):
    rows, _ = X.讀不出句們(Q, R, 寫)
    見 = {(r['題'], r['句號']) for r in 開發}
    rest = [r for r in rows if (r['題'], r['句號']) not in 見]
    rnd = random.Random(X.SEED + 50)
    rnd.shuffle(rest)
    return rest[:50]

def 跑(rows, 版, 臂, 輪上限=10):
    計 = collections.Counter()
    for 輪 in range(1, 輪上限 + 1):
        Qw.待.clear()
        for r in rows:
            try:
                讀一句(r['上文'], r['句'], 版, 臂)
            except 待答:
                pass
        print(f'  {版}/{臂} 第 {輪} 輪：新題 {len(Qw.待)}', flush=True)
        if not Qw.待 or 臂 != 'qwen':
            break
        try:
            outs, sk = zerogpu.ask_batch(list(Qw.待), max_new_tokens=Qw.設定['max_new_tokens'])
        except RuntimeError as e:
            print('  ZeroGPU 停：', e, flush=True)
            break
        計['新呼叫'] += sum((o is not None for o in outs))
        with Qw.CACHE.open('a', encoding='utf-8') as f:
            for p, o in zip(Qw.待, outs):
                if o is None:
                    continue
                列 = {'指紋': Qw.指紋(p), '家': 'zerogpu', '模型': Qw.模型, '提示雜湊': hashlib.sha256(p.encode()).hexdigest()[:16], '設定': Qw.設定, '版': 版, '回': o}
                Qw.快[列['指紋']] = 列
                f.write(json.dumps(列, ensure_ascii=False) + '\n')
    逐 = []
    類計 = collections.Counter()
    型計 = collections.defaultdict(collections.Counter)
    for r in rows:
        gold = X.C.解(X.T.翻(r['卡']))
        try:
            行, 不, 步 = 讀一句(r['上文'], r['句'], 版, 臂)
        except 待答:
            行, 不, 步 = (None, '未答', [])
        類 = 不 if 不 else X.判(行, gold)
        類計[類] += 1
        型計[r['類']][類] += 1
        逐.append({'題': r['題'], '句號': r['句號'], '句': r['句'], '類': r['類'], '卡': r['卡'], '行': 行, '判': 類, '步': 步})
    n = len(rows)
    return {'版': 版, '臂': 臂, '提示雜湊': 雜湊(版), '四類': dict(類計), '對率': round(類計['對'] / n, 3), '錯率': round(類計['錯'] / n, 3), '拒率': round((類計['拒'] + 類計['轉不出']) / n, 3), '平均每句問幾題': round(sum((sum((1 for s in x['步'] if '答' in s)) for x in 逐)) / n, 2), '依句型': {c: dict(v) for c, v in 型計.items()}, '呼叫': dict(計), '逐句': 逐}

def main():
    args = sys.argv[1:]
    臂 = next((a for a in ('nemotron', '先驗', '全否') if a in args), 'qwen')
    驗收 = '驗收' in args
    vs = [a for a in args if a in 版們]
    pick = json.loads((HERE / '抽200.json').read_text(encoding='utf-8'))
    rows = pick
    if 驗收:
        Q, G = X.C.官方()
        R, _, 寫 = X.C.卡們()
        rows = 驗收集(Q, R, 寫, pick)
        (HERE / '驗收50.json').write_text(json.dumps(rows, ensure_ascii=False), encoding='utf-8')
    old = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {'版次': {}}
    for v in vs:
        t0 = time.time()
        res = 跑(rows, v, 臂)
        res['秒'] = round(time.time() - t0, 1)
        res['ZeroGPU 今天'] = zerogpu._today_used()
        old['版次'][f"{v}|{臂}|{('驗收50' if 驗收 else '開發200')}"] = res
        print(v, 臂, '驗收50' if 驗收 else '開發200', res['四類'], '對率', res['對率'], '每句問', res['平均每句問幾題'], res['ZeroGPU 今天'], flush=True)
        OUT.write_text(json.dumps(old, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
