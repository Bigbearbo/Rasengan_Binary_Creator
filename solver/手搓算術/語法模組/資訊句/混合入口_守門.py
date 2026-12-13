# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
W103_ROOT = Path('__internal__/gsm8k-g1m3-wave103-20261126')
FRACTION = '(?:\\d+/[1-9]\\d*|half|one half|a quarter|one [a-z]+th|a [a-z]+th|one third)'
MONEY_SHARE = re.compile(f'\\b{FRACTION} (?:of )?(?:his|her|their) (?:(?P<basis>original|initial|starting|remaining|current) )?(?:money|cash|balance)\\b', re.I)
MULTIPLE_RETURN = re.compile('\\b(?:makes?|made|earns?|earned|gain|gains|gained) (?:a profit of )?(?:[1-9]\\d*|two|three|four|five|six|seven|eight|nine|ten) times more(?: money| profit)? than (?:he|she|they|[a-z]+) invested\\b', re.I)
BALANCE_QUERY = re.compile('\\b(?:keep|left|remaining|in the end|have now|balance)\\b', re.I)
現金對照 = (('ambiguous-repeated-cash', 'Jia had $100. She donated 1/4 of her cash and spent 1/5 of her cash. How much cash did she have left?', 'cash_fraction_basis_unbound'), ('explicit-common-opening', 'Jia had $100. She donated 1/4 of her original cash and spent 1/5 of her original cash. How much cash did she have left?', None), ('explicit-sequential-balance', 'Jia had $100. She donated 1/4 of her starting cash and spent 1/5 of her remaining cash. How much cash did she have left?', None), ('single-known-opening', 'Jia had $100. She donated 1/4 of her cash. How much cash did she have left?', None), ('ambiguous-investment-claim', 'Lee invests $200 and makes three times more money than he invested. How much money does Lee have now?', 'investment_gain_and_balance_unbound'), ('explicit-profit-and-principal', 'Lee invests $200, receives the $200 principal back, and earns a profit equal to three times that principal. How much money does Lee have now?', None), ('explicit-balance-multiple', 'Lee invests $200. His closing balance is explicitly three times the opening investment. How much money does he have now?', None))

def 現金基準守門(題目):
    q = 題目 or ''
    query = q.rsplit('.', 1)[-1]
    if not BALANCE_QUERY.search(query):
        return None
    shares = list(MONEY_SHARE.finditer(q))
    unresolved = [m for m in shares if m['basis'] is None]
    if len(shares) > 1 and unresolved:
        hit = unresolved
        why = 'cash_fraction_basis_unbound'
    elif (m := MULTIPLE_RETURN.search(q)):
        hit = [m]
        why = 'investment_gain_and_balance_unbound'
    else:
        return None
    return {'守門': why, '跨度': [list(m.span()) for m in hit], '原文': [m.group(0) for m in hit]}
TAIL = re.compile('[^\\s.!?;,]')
CONNECTOR = re.compile('[\\s.!?;,]*(?:and then|and|but|then)[\\s.!?;,]*', re.I)

def unrepresented(question, start, end, intervals):
    cursor = start
    for first, last in sorted(intervals) + [(end, end)]:
        middle = question[cursor:first]
        if cursor < first and (not (start < cursor and first < end and CONNECTOR.fullmatch(middle))) and (section := TAIL.search(middle)):
            yield (cursor + section.start(), first)
        cursor = max(cursor, last)

def anchor(question, evidence):
    span = evidence.get('span')
    if not isinstance(span, (list, tuple)) or len(span) != 2:
        return None
    start, end = span
    raw = evidence.get('raw_source', evidence.get('source'))
    return (start, end) if 0 <= start < end <= len(question) and question[start:end] == raw else None

def certificate(question, result):
    state = result.get('state_table') or {}
    facts, query = (state.get('facts'), state.get('query'))
    if not facts or not isinstance(query, dict) or (not result.get('program_plan')):
        return 'missing_typed_state'
    spans = [anchor(question, row) for row in [*facts, query]]
    if any((span is None for span in spans)):
        return 'unverified_source_span'
    if list(unrepresented(question, 0, len(question), spans)):
        return 'unbound_source_text'
    return 'closed_source'
_P5_OWNER = re.compile('(?:(?:her|his|their) (?:friend|cousin) )?([a-z]+) (?:has|owns)', re.I)

def _p5_gap(gap, following, facts, query):
    words = gap.strip(' \t\r\n,;.!?').casefold()
    if (match := _P5_OWNER.fullmatch(words)) and any((i == following and f.get('owner') == match[1] and (f['relation'] in {'pool_source_observation', 'pool_source_comparison'}) for i, f in facts)):
        return 'scoped_pool_owner'
    if words == 'while' and query.get('view') == 'joint_collection_shortfall' and any((i == following and f['relation'] == 'completed_coordinated_posting' and (f.get('order') == 'reported_together') for i, f in facts)):
        return 'reported_together'
    if words == 'assuming' and query.get('relation') == 'fill_query' and any((i == following and f['relation'] == 'available_component_stock' and (f.get('canonical') == '0') for i, f in facts)):
        return 'explicit_zero_stock'
    return None

def _p5_coverage(question, result):
    state = result['state_table']
    query = state['query']
    facts = [(anchor(question, row)[0], row) for row in state['facts']]
    spans = [anchor(question, row) for row in [*state['facts'], query]]
    reasons = [_p5_gap(question[a:b], b, facts, query) for a, b in unrepresented(question, 0, len(question), spans)]
    return reasons if reasons and all(reasons) else []
預設規則根 = Path('__internal__/gsm8k-g1m3-wave109-20261126')
_目前 = {'根': None, 'mods': None}

def 規則版本(根=None):
    m = re.search('wave(\\d+)', str(Path(根 or 預設規則根)).lower())
    return f'W{m.group(1)}' if m else Path(根 or 預設規則根).name

def _清掉(根):
    key = str(根)
    while key in sys.path:
        sys.path.remove(key)
    _目前.pop('本根模組', None)

def _載入(根):
    根 = Path(根 or 預設規則根)
    key = str(根)
    if _目前['根'] == key:
        return _目前['mods']
    if _目前['根']:
        _清掉(_目前['根'])
    mods = None
    if (根 / 'pipeline.py').exists():
        old = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        names = {p.stem for p in 根.glob('*.py')} | {p.name for p in 根.iterdir() if (p / '__init__.py').exists()}
        stash = {n: sys.modules.pop(n) for n in list(sys.modules) if n.split('.')[0] in names}
        before = set(sys.modules)
        try:
            sys.path.insert(0, key)
            import evaluate
            import pipeline
            import real_set_audit as audit
            if not str(getattr(pipeline, '__file__', '')).lower().startswith(key.lower()):
                raise ImportError(f'規則根載入錯版：要 {key}，實際 {pipeline.__file__}')
            mods = (pipeline, evaluate, audit)
            _目前['本根模組'] = {n: m for n, m in sys.modules.items() if str(getattr(m, '__file__', '') or '').lower().startswith(key.lower())}
        finally:
            sys.dont_write_bytecode = old
            for n in list(sys.modules):
                if n not in before and str(getattr(sys.modules[n], '__file__', '') or '').lower().startswith(key.lower()):
                    sys.modules.pop(n, None)
            sys.modules.update(stash)
            while key in sys.path:
                sys.path.remove(key)
    _目前.update(根=key, mods=mods)
    return mods

class _換入:

    def __enter__(self):
        self.key = _目前['根']
        own = _目前.get('本根模組', {})
        self.saved = {n: sys.modules.get(n) for n in own}
        self.before = set(sys.modules)
        sys.modules.update(own)
        sys.path.insert(0, self.key)
        return self

    def __exit__(self, *exc):
        own = _目前.setdefault('本根模組', {})
        for n in list(sys.modules):
            if n not in self.before and n not in self.saved and str(getattr(sys.modules[n], '__file__', '') or '').lower().startswith(self.key.lower()):
                own[n] = sys.modules.pop(n)
        for n, m in self.saved.items():
            if m is None:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = m
        while self.key in sys.path:
            sys.path.remove(self.key)
        return False
_鎖 = threading.RLock()

def _str(v):
    if isinstance(v, Fraction):
        return str(v.numerator) if v.denominator == 1 else str(v)
    return None if v is None else str(v)

def 規則先答(題目, 根=None):
    with _鎖:
        return _規則先答(題目, 根)

def _規則先答(題目, 根=None):
    mods = _載入(根)
    if mods is None:
        return {'通過': False, '證書': None, 'value': None, '理由': f'{規則版本(根)} 規則包不在：{根 or 預設規則根}'}
    pipeline, evaluate, audit = mods
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        with _換入():
            decision = pipeline.translate(題目, domain='gsm')
            proof = certificate(題目, decision)
            p5 = _p5_coverage(題目, decision) if proof == 'unbound_source_text' and 規則版本(根) == 'W109' else []
            if p5:
                proof = 'closed_source'
            value = audit.answer_from_plan(pipeline, evaluate, 題目, decision, audit.control_reference, audit.plan_value)
    except Exception as e:
        return {'通過': False, '證書': None, 'value': None, '理由': f'{規則版本(根)} 例外：{type(e).__name__}: {e}'}
    finally:
        sys.dont_write_bytecode = old
    ok = proof == 'closed_source' and value is not None
    why = None if ok else f'證書未過：{proof}' if proof != 'closed_source' else '計畫沒算出值'
    return {'通過': ok, '證書': proof, 'value': _str(value), '理由': why, '語法': decision.get('grammar', []), '規則版本': 規則版本(根), '規則路徑': str(getattr(pipeline, '__file__', ''))} | ({'證書補鏈': p5} if p5 else {})
CODEX_SHADOW = Path('__internal__/CURRENT-SHADOW-955.json')
STORED = HERE / '混合讀題_影子_W70前1000_守門v1_20261126.json'
REPLAY_OUT = HERE / '混合讀題_重播955_守門接線_20261126.json'

def 重播():
    import 混合入口 as H
    import 探索模式 as X
    t0 = time.time()
    codex = json.loads(CODEX_SHADOW.read_text(encoding='utf-8'))
    ids = [r['id'] for r in codex['rows']]
    stored = json.loads(STORED.read_text(encoding='utf-8'))['題']
    probs = {json.loads(x)['id']: json.loads(x)['question'] for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()}
    out, mocks = ({}, [0])
    for k, i in enumerate(ids, 1):
        row = stored[i]
        q = probs[i]
        packet = row['接頭']
        if ' '.join(q.split()) != ' '.join(packet['原文'].split()):
            raise ValueError(f'原文和已存接頭不同：{i}')
        replies = iter((a['補']['回覆'] or '' for a in row['混合']['讀']))

        def call(*_):
            mocks[0] += 1
            return next(replies)
        h = H.入口(packet, 題目=q, 呼叫=call)
        out[i] = h
        if k % 200 == 0:
            print(f'{k}/{len(ids)} {time.time() - t0:.0f}s', flush=True)
    gold = X.load_gold()

    def jd(f, g):
        if f['status'] != 'ok':
            return 'refused'
        try:
            return 'correct' if Fraction(str(f['value'])) == Fraction(str(g).replace(',', '')) else 'wrong'
        except Exception:
            return 'wrong'
    rows, diff = ({}, [])
    want = {r['id']: r for r in codex['rows']}
    for i, h in out.items():
        g = jd(h['final'], gold[i])
        rows[i] = {'grade': g, '路由': h['路由'], 'value': h['final'].get('value'), 'gold': gold[i], '拒答原因': h['final'].get('拒答原因'), '現金守門': h.get('現金守門'), '規則先答': {k: v for k, v in (h.get('規則先答') or {}).items() if k != '語法'}}
        w = want[i]['grade']['certified_first']
        if g != w:
            diff.append({'id': i, '我們': g, '收據': w, '路由': h['路由'], '拒答原因': h['final'].get('拒答原因')})
    c = Counter((r['grade'] for r in rows.values()))
    S = {'題數': len(rows), '對': c['correct'], '錯': c['wrong'], '拒': c['refused'], '收據': codex['counts']['certified_first'], '逐題與收據不同': diff, '路由': dict(Counter((r['路由'] for r in rows.values()))), '程式腦版': getattr(sys.modules.get('程式腦'), '釘版', '目前工作樹'), '假回覆次數': mocks[0], 'api_calls': 0, '秒': round(time.time() - t0, 1), '說明': '電腦Codex CURRENT-SHADOW-955.json 同 955 題；補句回覆取自 ' + STORED.name + '；入口＝規則先答→混合→現金基準守門。'}
    REPLAY_OUT.write_text(json.dumps({'統計': S, '題': rows}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(S, ensure_ascii=False, indent=1, default=str))
    return S

def _釘版(模組, commit):
    import subprocess
    import types
    rel = '專案/手搓算術/語法模組/資訊句/' + 模組 + '.py'
    src = subprocess.run(['git', '-C', '__internal__/Agent共用', 'show', f'{commit}:{rel}'], capture_output=True, check=True).stdout
    m = types.ModuleType(模組)
    m.__file__ = str(HERE / f'{模組}.py')
    m.釘版 = commit
    sys.modules[模組] = m
    exec(compile(src.decode('utf-8'), m.__file__, 'exec'), m.__dict__)
if __name__ == '__main__':
    if sys.argv[1:2] == ['重播']:
        if len(sys.argv) > 2:
            sys.path.insert(0, str(HERE))
            sys.path.insert(0, str(HERE.parent.parent / '規則樹'))
            _釘版('程式腦', sys.argv[2])
            REPLAY_OUT = HERE / f'混合讀題_重播955_守門接線_程式腦{sys.argv[2]}_20261126.json'
        重播()
    else:
        for name, text, want in 現金對照:
            got = 現金基準守門(text)
            print('通過' if (got and got['守門']) == want else '失敗', name, got)
