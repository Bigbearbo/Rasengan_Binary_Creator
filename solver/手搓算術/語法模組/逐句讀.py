# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.append(str(HERE))
_NUMW = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_NUM = '(?:\\d+(?:\\.\\d+)?|' + '|'.join(sorted(_NUMW, key=len, reverse=True)) + ')'
_ART = re.compile('^(?:a|an|the)\\s+', re.I)

def _n(tok):
    t = tok.lower()
    if t in _NUMW:
        return _NUMW[t]
    return float(t) if '.' in t else int(t)

def _name(x):
    x = _ART.sub('', x.strip().lower())
    return re.sub('\\s+', ' ', x).strip(' .,;')

class _Fail(Exception):

    def __init__(self, kind, why):
        super().__init__(why)
        self.kind, self.why = (kind, why)

def _清單(txt, 報告, 允許or=False):
    txt = txt.strip().strip('.')
    if re.search('\\bor\\b', txt, re.I) and (not 允許or):
        raise _Fail('讀不出', '清單含 or（選一的說法），這一欄不收')
    out = []
    for part in re.split('\\s*,\\s*(?:and\\s+)?|\\s+and\\s+', txt):
        part = part.strip()
        if not part:
            continue
        m = re.match(f'^({_NUM})\\s+(.+)$', part, re.I)
        if m:
            k = _n(m.group(1))
            nm = _name(m.group(2))
        else:
            signed = re.match(f'^(?:[-+−–]\\s*|(?:minus|negative|plus)\\s+){_NUM}(?=\\s|$)', part, re.I)
            if signed or re.match('^[-+−–]\\s*\\d|^\\d', part):
                raise _Fail('讀不出', f'數量寫法不合法：「{part}」（只收非負整數或小數；負數、分數、混寫不收）')
            k, nm = (1, _name(part))
            報告.append(f'缺數量：{nm} 沒寫數量，當 1')
        if k == 0:
            raise _Fail('矛盾', f'數量 0（{nm}）：要表示沒有請寫 nothing')
        if isinstance(k, float) or k > 999:
            報告.append(f'可疑數字：{nm} 數量 {k}')
        if re.search('\\b(as|for|to|with|at|in|from|by|using|when|if)\\b', nm):
            raise _Fail('讀不出', f'物名「{nm}」含介詞，句型不認得')
        out.append((nm, k))
    if not out:
        raise _Fail('讀不出', '清單是空的')
    return out

def _fmt(items):
    return '[' + ', '.join((f'{a}:{b}' for a, b in items)) + ']'

def _alts(txt):
    return [_name(x) for x in re.split('\\s*,\\s*(?:or\\s+)?|\\s+or\\s+', txt.strip()) if x.strip()]
_NOTHING = re.compile('^(?:nothing|none|no items?)$', re.I)

def _效果(txt, 報告):
    eff = []
    for part in re.split('\\s+and\\s+|\\s*,\\s*', txt.strip()):
        part = part.strip()
        if not part:
            continue
        m = re.match(f'^(lose|take|suffer)\\s+({_NUM})\\s+(hp|health)$', part, re.I)
        if m:
            eff.append(f'hp:-{_n(m.group(2))}')
            continue
        m = re.match(f'^(restore|recover|heal|gain|regain)\\s+({_NUM})\\s+(hp|health)$', part, re.I)
        if m:
            eff.append(f'hp:+{_n(m.group(2))}')
            continue
        m = re.match('^(?:gain|get|obtain|receive|earn)\\s+(.+)$', part, re.I)
        if m:
            for nm, k in _清單(m.group(1), 報告):
                eff.append(f'{nm}:+{k}')
            continue
        raise _Fail('讀不出', f'不認得的效果「{part}」')
    return eff

def _條件(txt):
    m = re.match(f'^at least ({_NUM}) (hp|health) is missing$', txt.strip(), re.I)
    if m:
        return f'missing_hp>={_n(m.group(1))}'
    m = re.match(f'^at least ({_NUM}) (hp|health)$', txt.strip(), re.I)
    if m:
        return f'hp>={_n(m.group(1))}'
    raise _Fail('讀不出', f'不認得的條件「{txt}」')

def _指令(s, scope, 報告):
    t = s.strip().rstrip('.!').strip()
    m = re.match('^(?:craft|make|brew|smelt)\\s+(.+?)\\s+from\\s+(.+?)\\s+(by hand|(?:at|on|in|using)\\s+(?:a|an|the)?\\s*.+)$', t, re.I)
    if m:
        outs, ins = (_清單(m.group(1), 報告), _清單(m.group(2), 報告))
        via = m.group(3).lower()
        via = 'hand' if via == 'by hand' else _name(re.sub('^(?:at|on|in|using)\\s+', '', via))
        return [f'craft({_fmt(outs)}, {_fmt(ins)}, {via})']
    m = re.match('^(?:harvest|mine|gather|collect|chop)\\s+(.+?)\\s+(?:with|using)\\s+(.+?)\\s+to\\s+(?:obtain|get|gain|receive)\\s+(.+)$', t, re.I)
    if m:
        tools = _alts(m.group(2))
        gain = _清單(m.group(3), 報告)
        return [f"harvest({_name(m.group(1))}, tool=[{'|'.join(tools)}], gain={_fmt(gain)})"]
    m = re.match('^against\\s+(.+?)\\s+in\\s+(.+?)\\s+stance,\\s*(.+)$', t, re.I)
    if m:
        enemy, stance, rest = (_name(m.group(1)), _name(m.group(2)), m.group(3))
        m2 = re.match(f'^keep at least ({_NUM}) (?:hp|health) after (battle|fight|combat)$', rest, re.I)
        if m2:
            return [f'keep(hp>={_n(m2.group(1))}, after={m2.group(2).lower()}, vs={enemy}, stance={stance})']
        m2 = re.match('^use\\s+(.+?)\\s+to\\s+(.+)$', rest, re.I)
        if m2:
            return [f"battle({enemy}, stance={stance}, tool={_name(m2.group(1))}, effect=[{', '.join(_效果(m2.group(2), 報告))}])"]
        raise _Fail('讀不出', '戰鬥句後半不認得')
    m = re.match('^use\\s+(.+?)\\s+to\\s+(.+?)(?:\\s+when\\s+(.+))?$', t, re.I)
    if m:
        items = _清單(m.group(1), 報告)
        eff = _效果(m.group(2), 報告)
        cond = f', when=[{_條件(m.group(3))}]' if m.group(3) else ''
        return [f"use({', '.join((f'{a}, {b}' for a, b in items))}, effect=[{', '.join(eff)}]{cond})"]
    m = re.match(f'^(?:recover|restore|heal)\\s+({_NUM})\\s+(hp|health)(?:\\s+at\\s+(.+?))?(?:\\s+using\\s+(.+))?$', t, re.I)
    if m:
        at = f', at={_name(m.group(3))}' if m.group(3) else ''
        cost = f', cost={_fmt(_清單(m.group(4), 報告))}' if m.group(4) else ''
        return [f'recover(hp, {_n(m.group(1))}{at}{cost})']
    m = re.match('^before\\s+(.+?),\\s*(keep|carry|have|bring)\\s+at least\\s+(.+)$', t, re.I)
    if m:
        act, verb, rest = (_name(m.group(1)), m.group(2).lower(), m.group(3))
        m2 = re.match(f'^({_NUM})\\s+(hp|health)$', rest, re.I)
        if m2:
            return [f'keep(hp>={_n(m2.group(1))}, before={act})']
        out = [f'carry({a}>={b}, before={act})' for a, b in _清單(rest, 報告)]
        return out
    m = re.match('^the\\s+next\\s+(\\w+)\\s+is\\s+(?:in|at|near)\\s+(.+)$', t, re.I)
    if m:
        place = _name(m.group(2))
        return _方向(scope, [f'direction(next {m.group(1).lower()}, {place})'], 'next', None)
    m = re.match('^(?:look|search)\\s+for\\s+(.+?)\\s+(?:in|at|near)\\s+(.+)$', t, re.I)
    if m:
        item = _name(m.group(1))
        return _方向(scope, [f'look_for({item}, {_name(m.group(2))})'], 'material', item)
    m = re.match('^(?:for\\s+quest\\s+(\\w+),\\s*)?(bring|take|deliver|receive|get|reward)\\s+(.+?)(?:\\s+for\\s+quest\\s+(\\w+))?$', t, re.I)
    if m and (m.group(1) or m.group(4) or m.group(2).lower() in ('bring', 'receive')):
        q1, verb, body, q2 = (m.group(1), m.group(2).lower(), m.group(3), m.group(4))
        if re.search('\\s+as\\s+(?:a\\s+)?reward$', body, re.I):
            body, verb = (re.sub('\\s+as\\s+(?:a\\s+)?reward$', '', body, flags=re.I), 'reward')
        if q1 and q2 and (q1 != q2):
            raise _Fail('矛盾', f'句內兩個任務號 {q1}／{q2}')
        qid = q1 or q2 or (scope or {}).get('quest')
        if not qid:
            報告.append('缺任務號：句子和 scope 都沒有 quest')
            raise _Fail('讀不出', '缺任務號')
        if scope and scope.get('quest') and (q1 or q2) and ((q1 or q2) != scope['quest']):
            raise _Fail('矛盾', f"句子任務 {q1 or q2} 與 scope.quest={scope['quest']} 不同")
        field = 'take' if verb in ('bring', 'take', 'deliver') else 'reward'
        if scope and scope.get('field') and (scope['field'] != field):
            raise _Fail('矛盾', f"句子是 {field}（{verb}），scope.field={scope['field']}")
        if _NOTHING.match(body.strip()):
            return ([f'quest({qid}, {field}, [])'], '空清單')
        return [f'quest({qid}, {field}, {_fmt(_清單(body, 報告))})']
    return None

def _方向(scope, 行, topic, item):
    sc = scope or {}
    if sc.get('topic') and sc['topic'] != topic:
        raise _Fail('矛盾', f"句子是 {topic} 類，scope.topic={sc['topic']}")
    if item and sc.get('item') and (sc['item'] != item):
        raise _Fail('矛盾', f"句子物品 {item} 與 scope.item={sc['item']} 不同")
    return 行

def _數學讀(句們, 求解=True):
    import 逐句多路 as M
    import 共用前處理 as P
    res = {}
    texts = []
    for _, s in 句們:
        t = s.strip()
        if t and t[0].islower():
            t = t[0].upper() + t[1:]
        if not re.search('[.!?]$', t):
            t += '.'
        texts.append(t)
    full = ' '.join(texts) + ' How many are there?'
    if len(P.sentences(full)) != len(texts) + 1:
        for (i, s), t in zip(句們, texts):
            res.update(_數學讀([(i, s)], 求解) if len(句們) > 1 else {i: ([], '讀不出', ['切句數對不上，單句也讀不出'])})
        return res
    try:
        r = M._讀(full) if 求解 else M._讀(full, 求解=False)
    except Exception as e:
        for i, _ in 句們:
            res[i] = ([], '讀不出', [f'逐句多路例外：{type(e).__name__}: {e}'])
        return res
    rows = {}
    for row in r.get('逐句', []):
        if row.get('問句前段'):
            continue
        rows[row['句號']] = row
    for j, (i, s) in enumerate(句們, 1):
        k = j
        row = rows.get(k)
        rep = []
        if row is None:
            res[i] = ([], '讀不出', rep + ['逐句多路沒有這句的紀錄'])
            continue
        判 = row.get('判', '')
        路 = row.get('路', {})
        if 判.startswith('用'):
            line_sets = {tuple(v) for v in 路.values()}
            lines = list(next(iter(路.values()))) if 路 else []
            if not any(lines):
                res[i] = ([], '空', rep + [f'{判}但事實行是空的（例：構式: []），不算已讀'])
            else:
                res[i] = (lines, '讀出', rep + [f"路：{'／'.join(路)}"])
        elif 判 == '衝突':
            res[i] = ([], '矛盾', rep + [f"各路讀法衝突：{'／'.join(路)}"])
        else:
            res[i] = ([], '讀不出', rep + ['沒有一路讀出（未知句型）'])
    return res

def _問句(s):
    return s.strip().endswith('?')
_概念名 = {'擁有': 'have', '變化': 'change', '移轉': 'transfer', '問題': 'ask', '比較差': 'differ', '比較倍': 'times', '方程': 'equation', '乘': 'mul', '加': 'add', '減': 'sub', '除': 'div', '每組': 'per', '單價': 'price', '購買': 'buy', '遺失': 'lose', '產出': 'make'}

def _節點(x):
    if isinstance(x, dict):
        return f"{_概念名.get(x.get('概念'), x.get('概念'))}({', '.join((_節點(a) for a in x.get('參數', [])))})"
    if isinstance(x, (list, tuple)):
        return '[' + ', '.join((_節點(a) for a in x)) + ']'
    return str(x)

def _正規句讀(s):
    try:
        import importlib
        Z = importlib.import_module('分層.正規句')
        r = Z.讀一句(s)
    except Exception:
        return None
    if not r:
        return None
    for x in r:
        for a in (x.get('參數') or [])[:1]:
            if isinstance(a, str) and ' ' in a:
                ws = a.split()
                if not all((re.search('\\b' + re.escape(w) + '\\b', s, re.I) and re.search('\\b' + re.escape(w.capitalize()) + '\\b', s) for w in ws)):
                    return None
    return [_節點(x) for x in r]
_END = '[.?!。？！]'

def _切(text):
    import 共用前處理 as P
    t = text if text else ''
    out, 黏 = ([], [])
    for s in P.sentences(t) if t.strip() else []:
        parts = re.split(f'(?<=[A-Za-z]{{2}}[.?!])(?<!\\bMr.)(?<!\\bDr.)(?<!\\bMs.)(?<!\\bSt.)(?<!\\bJr.)(?<!\\bSr.)(?<!\\bMrs.)(?=[A-Z][a-z])|(?<={_END})(?=[㐀-鿿])', s)
        parts = [x.strip() for x in parts if x and x.strip()]
        細 = []
        for x in parts:
            cut, last = ([], 0)
            for m in re.finditer('(?<=[A-Za-z0-9][.?!])\\s+(?=[a-z]{2,})', x):
                前 = x[last:m.start()]
                if re.search('(?:\\b(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|vs|etc|approx|no|e\\.g|i\\.e|cf|inc)\\.|\\b[a-z]\\.)$', 前, re.I) or re.search('\\b[A-Za-z]\\.[A-Za-z]\\.$', 前):
                    continue
                cut.append(x[last:m.start()])
                last = m.end()
            cut.append(x[last:])
            細 += cut
        parts = [y.strip() for y in 細 if y.strip()]
        out += parts
        黏 += [len(parts) > 1] * len(parts)
    return (out, 黏)
_變化詞 = re.compile('\\b(?:now|then|later|after|before|more|another|again|bought|buys?|gave|gives?|ate|eats?|lost|loses?|found|finds?|each|every|earlier|today|yesterday|tomorrow|used|spent|sold|sells?|got|gets?)\\b', re.I)

def _矛盾(out):
    seen = {}
    for i, row in enumerate(out):
        if row['狀態'] != '讀出':
            continue
        for ln in row['事實行']:
            m = re.match('^(?:\\d+\\.\\s*)?have\\(([^,()]+), ([^,()]+), (-?[\\d.]+)(?:, ([^)]*))?\\)', ln)
            if m and (not _變化詞.search(row['句'])):
                tm = (m.group(4) or '-').strip()
                tm = '初始' if tm in ('-', 'start', '—', '') else tm
                key = ('have', m.group(1), m.group(2), tm)
                val = m.group(3)
            else:
                m = re.match('^(not\\()?(like|want|need|dislike)\\(([^()]*)\\)\\)?$', ln)
                if not m:
                    continue
                key = (m.group(2), m.group(3), '')
                val = 'not' if m.group(1) else 'yes'
            if key in seen and seen[key][1] != val:
                j = seen[key][0]
                why = f'矛盾：第 {j + 1} 句與第 {i + 1} 句對 {key[:3]} 說法相反（{seen[key][1]} vs {val}）'
                for k in (j, i):
                    if why not in out[k]['報告']:
                        out[k]['報告'].append(why)
            else:
                seen.setdefault(key, (i, val))

def _交付ok(狀態):
    if '--不要交付檢查' in sys.argv:
        return True
    return 狀態 == '讀出'

def _主線答(題):
    try:
        import 考v2_程式讀題 as K
        a = K.主線(題)
    except Exception as e:
        return (None, f'主線例外 {type(e).__name__}: {str(e)[:80]}')
    if a.get('status') == 'ok':
        return (a.get('value'), f"主線答 {a.get('value')}（{a.get('路由')}）")
    return (None, f"主線沒答：{a.get('路由')}｜{a.get('逐句多路拒因')}")

def 讀(text, scope=None, *, 數學=True, 算答案=True):
    from 言語行為 import 讀 as 說, 粗讀
    import 單句題 as SQ
    sents, 黏 = _切(text)
    if not sents:
        return [{'句': text or '', '事實行': [], '狀態': '空', '報告': ['輸入是空字串或只有空白／標點，沒有句子可讀' if (text or '').strip() == '' else '沒有可讀內容']}]
    out = [None] * len(sents)
    待數學 = []
    for i, s in enumerate(sents):
        rep = ['句號後沒有空格，已黏句切開' if 黏[i] else None]
        rep = [x for x in rep if x]
        row = {'句': s, '事實行': [], '狀態': '讀不出', '報告': rep}
        out[i] = row
        if not re.search('[A-Za-z0-9㐀-鿿]', s):
            row['狀態'], _ = ('空', rep.append('只有標點，沒有內容'))
            continue
        缺號 = False
        疑 = s.rstrip().endswith('?')
        try:
            g = _指令(s.rstrip().rstrip('?').rstrip() if 疑 else s, scope, rep)
        except _Fail as f:
            rep.append(f.why)
            if f.why == '缺任務號':
                缺號, g = (True, None)
            else:
                row['狀態'] = f.kind
                continue
        except Exception as e:
            rep.append(f'規則例外：{type(e).__name__}: {e}')
            g = None
        if g is not None:
            lines, 狀態 = g if isinstance(g, tuple) else (g, '讀出')
            if 疑 and lines:
                lines = [f'ask(whether, {x})' for x in lines]
                rep.append('疑問語氣：受控句型加問號，讀成是非問 ask(whether, …)，問號不進欄位')
            row['事實行'], row['狀態'] = (lines, 狀態)
            continue
        try:
            sq = SQ.拆(s)
        except Exception as e:
            rep.append(f'拆句例外：{type(e).__name__}: {e}')
            sq = None
        if sq:
            row['拆'] = sq
            rep.append(f"單句題（{sq['型']}）：拆成 {len(sq['事實'])} 個事實子句＋問句；{sq['事實'] + [sq['問句']]}")
            row['_sq'] = sq
            for k, f in enumerate(sq['事實']):
                待數學.append(((i, k), f))
            continue
        try:
            r = 說(s, rep)
        except Exception as e:
            rep.append(f'言語行為層例外：{type(e).__name__}: {e}')
            r = None
        if r:
            row['事實行'], row['狀態'] = (r[0], '讀出')
            rep.append('言語行為層')
            continue
        if _問句(s):
            zl = _正規句讀(s)
            if zl:
                row['事實行'], row['狀態'] = (zl, '讀出')
                rep.append('問句：借用 分層.正規句.讀一句 讀出')
            else:
                rep.append('問句：問句詞表（how many／what／where／who／when／why）和正規句都沒對上這個問法，沒讀出（不是因為句數）')
            continue
        待數學.append((i, s))
    if 待數學:
        if 數學:
            res = _數學讀(待數學, 求解=算答案)
            for key, (lines, st, rep) in res.items():
                if isinstance(key, tuple):
                    i, k = key
                    row = out[i]
                    row.setdefault('_子', {})[k] = (lines, st, rep)
                    continue
                out[key]['事實行'], out[key]['狀態'] = (lines, st)
                out[key]['報告'] += rep
                if st != '讀出':
                    zl = _正規句讀(out[key]['句'])
                    if zl:
                        out[key]['事實行'], out[key]['狀態'] = (zl, '讀出')
                        out[key]['報告'].append('借用 分層.正規句.讀一句 讀出（逐句多路沒讀出）')
                        continue
                    rr = 粗讀(out[key]['句'], out[key]['報告'])
                    if rr:
                        out[key]['事實行'], out[key]['狀態'] = (rr[0], '讀出')
                    elif st == '讀不出' and (not any(('未知' in x or '沒有' in x for x in out[key]['報告']))):
                        out[key]['報告'].append('未知句型：受控指令、言語行為、數學讀法都沒讀出')
        else:
            for key, _ in 待數學:
                if not isinstance(key, tuple):
                    out[key]['報告'].append('未知句型：不是受控指令句（數學=False，沒走逐句多路）')
    for i, row in enumerate(out):
        sq = row.pop('_sq', None)
        if sq is None:
            continue
        sub = row.pop('_子', {})
        lines, 全 = ([], True)
        for k in range(len(sq['事實'])):
            ln, st, rp = sub.get(k, ([], '讀不出', ['沒有讀']))
            lines += ln
            全 = 全 and st == '讀出'
            row['報告'] += [x for x in rp if not x.startswith('缺問句')]
        q = 說(sq['問句'], row['報告'])
        if q:
            lines += q[0]
        else:
            row['報告'].append(f"問句子句沒對上問句詞表：{sq['問句']}")
        row['事實行'], row['狀態'] = (lines, '讀出' if 全 and lines else '讀不出')
        if 算答案 and 數學 and (not _交付ok(row['狀態'])):
            row['答'] = None
            row['報告'].append('交付檢查：有子句讀不出，不輸出答案（讀英文線第三任 12-03；--不要交付檢查 可關）')
        elif 算答案 and 數學:
            v, why = _主線答(SQ.重組(sq))
            if v is None:
                v2, why2 = _主線答(row['句'])
                if v2 is not None:
                    v, why = (v2, f'拆後主線沒答；原句直接交主線：{why2}')
            row['答'] = v
            row['報告'].append(why)
    if 算答案 and 數學 and any(黏) and (len(sents) >= 2) and (not any(('拆' in r for r in out))) and (not all((_交付ok(r['狀態']) for r in out))):
        out[-1]['答'] = None
        out[-1]['報告'].append('交付檢查：有子句讀不出，不輸出答案（黏句整題交主線也不給）')
    elif 算答案 and 數學 and any(黏) and (len(sents) >= 2) and (not any(('拆' in r for r in out))):
        v, why = _主線答(' '.join(sents))
        out[-1]['答'] = v
        out[-1]['報告'].append('黏句修復後整題交主線：' + why)
    _矛盾(out)
    return out
if __name__ == '__main__':
    import json
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('text')
    ap.add_argument('--scope', default='{}')
    ap.add_argument('--who', default='')
    a = ap.parse_args()
    print(json.dumps(讀(a.text, json.loads(a.scope)), ensure_ascii=False, indent=1))
