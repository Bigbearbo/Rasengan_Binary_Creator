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

def _數學讀(句們):
    import 逐句多路 as M
    import 題文正規
    res = {}
    texts = [s for _, s in 句們]
    try:
        r = M._讀(' '.join(texts) + ' How many are there?')
    except Exception as e:
        for i, _ in 句們:
            res[i] = ([], '讀不出', [f'逐句多路例外：{type(e).__name__}: {e}'])
        return res
    rows = {}
    ss = 題文正規.切句(' '.join(texts) + ' How many are there?', '縮寫合併')
    for row in r.get('逐句', []):
        if row.get('問句前段'):
            continue
        rows[row['句號']] = row
    idx = {}
    for k, sent in enumerate(ss[:-1], 1):
        idx[sent] = k
    for i, s in 句們:
        k = idx.get(題文正規.切句(s, '縮寫合併')[0]) if 題文正規.切句(s, '縮寫合併') else None
        row = rows.get(k)
        rep = ['缺問句：單句模式，不影響這句的讀法']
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

def 讀(text, scope=None, *, 數學=True):
    import 題文正規
    sents = 題文正規.切句(text, '縮寫合併') if text and text.strip() else []
    out = [None] * len(sents)
    待數學 = []
    for i, s in enumerate(sents):
        rep = []
        row = {'句': s, '事實行': [], '狀態': '讀不出', '報告': rep}
        out[i] = row
        try:
            g = _指令(s, scope, rep)
        except _Fail as f:
            row['狀態'] = f.kind
            rep.append(f.why)
            continue
        except Exception as e:
            rep.append(f'規則例外：{type(e).__name__}: {e}')
            g = None
        if g is None:
            if _問句(s):
                rep.append('問句：單句入口不讀問句（整題請走主線）')
            else:
                待數學.append((i, s))
            continue
        lines, 狀態 = g if isinstance(g, tuple) else (g, '讀出')
        row['事實行'], row['狀態'] = (lines, 狀態)
    if 待數學:
        if 數學:
            for i, (lines, st, rep) in _數學讀(待數學).items():
                out[i]['事實行'], out[i]['狀態'] = (lines, st)
                out[i]['報告'] += rep
        else:
            for i, _ in 待數學:
                out[i]['報告'].append('未知句型：不是受控指令句（數學=False，沒走逐句多路）')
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
