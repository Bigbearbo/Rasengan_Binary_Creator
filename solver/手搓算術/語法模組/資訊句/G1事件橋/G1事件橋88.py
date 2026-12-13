# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import sys
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import G1事件橋 as 橋86
開關名 = 'G1事件橋88'
螺旋宣告 = ['積木(G1事件橋.帳本, 階:L2, 吃(擁有 移轉 變化 問題), 禁(未讀 其他概念 時點非起), 寫(帳本共(拍, 事件ID) 交卷), 守(G1透支擋 合判閘), 算(G1模擬, 版=A88 拍=句序))', '積木(G1重複事件.展開, 階:L3, 吃(repeat 起拍 拍距 instances), 禁(until 無限系列 連續流量), 寫(帳本共(拍, 事件ID)), 守(原生事件≤32 拍距>0), 算(repeat_lowering88, 純展開=原生事件))', '積木(G1重複事件.長老日常, 階:L4, 吃(打招呼 語氣 連續天數), 禁(揮手 未登記語氣), 寫(帳本共(拍, 事件ID) 交卷), 守(外呼.長老.友善 外呼.長老 白名單 手寫A87對照), 算(G1模擬, 每日一拍 拍距=1 漏拍或不友善歸零))', '積木(G1停止工作.A87, 階:L3, 吃(stop_work cancel), 禁(隱含退款 整組取消), 寫(帳本共(拍, 事件ID)), 守(父版逐位元組), 算(stop_lowering87, 只當A88父層 入口無呼叫點))', '積木(G1重複事件.記憶日常, 階:L4, 吃(打招呼 語氣 屬於 屬性 關係值), 禁(七日獎外傳 未分類NPC), 寫(帳本共(拍, 事件ID) 交卷), 守(外呼.NPC.友善 外呼.記憶.連 外呼.長老.記得 手寫A87對照), 算(G1模擬, 每日一拍 關係只加不扣 門檻guard))']

def 開():
    try:
        import 團隊參數
        return bool(int(團隊參數.get(開關名, 0)))
    except Exception:
        return False
_RT = {}

def 載入(a88_dir, 解析_dir, 倉鼠詞層_dir=None):
    if _RT:
        return _RT
    a88 = Path(a88_dir)
    sys.path[:0] = [str(a88), str(a88 / 'independent'), str(解析_dir)]
    importlib.import_module('bootstrap88')
    _RT['M'] = importlib.import_module('contact_repeat88')
    _RT['P87'] = importlib.import_module('contact_stop87')
    _RT['fx'] = importlib.import_module('fixtures77')
    _RT['ad'] = importlib.import_module('adapter88')
    _RT['J'] = importlib.import_module('解析')
    if 倉鼠詞層_dir:
        sys.path.insert(0, str(倉鼠詞層_dir))
        _RT['外呼'] = importlib.import_module('外呼')
    return _RT

def 回話(reason):
    r = str(reason)
    head, _, tail = r.partition('：')
    tail = tail.strip().replace(' ', '_')
    表 = {'有未讀句': '(缺 讀法 未讀句)', '初態有未知值': '(缺 格 期初)', '沒有問題句': '(缺 格 所求)', '兩個問題': '(疑 歧義 所求 兩個問題)', '沒有事件（不用模擬）': '(疑 範圍 無事件 候選 程式腦)', '初態是負數': '(疑 答型 期初 負數)', '除以 0': '(矛盾 除數 0)'}
    if r.startswith('(') and r.endswith(')'):
        return r
    if head in 表:
        return 表[head]
    if head == '橋未涵蓋':
        return f'(疑 範圍 {tail} 候選 程式腦)'
    if head in ('擁有 時點不是起', '變化 時點不支援', '移轉 時點不支援', '事件量時點不支援', '問題時點不支援'):
        return f'(疑 歧義 時點 {tail})'
    if head in ('讀到還沒給初態的帳', '事件讀到沒有初態的帳', '問到沒有的帳', '給方沒有這種東西的帳'):
        return f'(缺 事實 have({tail}, ?))'
    if head == '同帳兩個初態':
        return f'(矛盾 期初 {tail})'
    if head.startswith('G1') and 'NEGATIVE' in r:
        return '(矛盾 負餘額 G1透支)'
    if head.startswith('G1'):
        return '(疑 例外 G1未完成)'
    if head in ('初態式不支援', '事件量不支援', '問題不支援', '初態式只能讀 擁有(…，？，起)', '事件量混物', '事件量裡的 擁有 要是 ？', '乘 兩邊都不是常數', '不是數字', '事件量是負數', '帳戶物不一致'):
        return f"(疑 範圍 式 {tail or head.replace(' ', '_')})"
    return '(疑 例外 未登記)'
_幾何 = {'a81_type_overrides': [], 'actors': {'A': {'legs': [['1', '0']], 'start': '0'}, 'B': {'legs': [['1', '0']], 'start': '1'}}, 'barriers': [], 'boundary_order': 'contacts_feedback_barriers', 'capacities': {}, 'clock_fractional': True, 'contact_order': ['A_B'], 'delay_types': {}, 'feedbacks': [], 'program_container': 'list', 'expected_lower_container': 'list', 'expected_repeat_lower_container': 'list', 'request_overrides': {}, 'source_roles': {}, 'type_overrides': [], 'work_program': [], 'workflow_program': [], 'a87_fraction_time_ids': [], 'a81_fraction_time_ids': [], 'repeat_input_types': []}

def _case(inv, high, flat, horizon, src):
    c = deepcopy(_幾何)
    c.update(id='橋88', inventory=inv, domains={k: 'continuous' for k in inv}, horizon=str(horizon), program=deepcopy(flat), template_program=deepcopy(flat), stop_program=deepcopy(flat), repeat_program=deepcopy(high), rules=[{'event': None, 'id': 'A_B', 'include_initial': False, 'pair': ['A', 'B'], 'sources': [src]}])
    return c

def _跑(rt, case, mod):
    world, request, keys, *_ = rt['ad'].translate(case, rt['fx'])
    r = rt[mod].simulate(world, **request)
    return (r, keys)

def _手寫87(case):
    c = deepcopy(case)
    c['repeat_program'] = deepcopy(case['stop_program'])
    return c

def _終態(r, keys, inv):
    fin = r['final']
    order = list(r['keys']) if r.get('keys') and len(r['keys']) == len(fin['stock']) else [keys[k] for k in inv]
    back = {tuple(v): k for k, v in keys.items()}
    return {back[tuple(k)]: F(v) for k, v in zip(order, fin['stock'])}

def 答(lines, rt, 外部來源=False):
    t = 橋86.轉換(外部來源)
    try:
        t.吃(rt['J'].parse(lines))
        prog = t.case()['program']
        inv = {k: str(v) for k, v in t.初.items()}
        r, keys = _跑(rt, _case(inv, prog, prog, len(prog) + 1, '資訊句橋'), 'M')
        if r['status'] != 'complete':
            raise 橋86.拒(f"G1 {r['status']}：{r.get('reason')}")
        bad = [e for e, st in r['final']['events'].items() if st['status'] != 'fired']
        if bad:
            raise 橋86.拒(f'G1 事件沒成功：{bad}')
        val = t.問值(t.問, _終態(r, keys, inv), t.初)
        return {'status': 'ok', 'value': str(val), 'reason': '', 'events': len(t.事件), '回話': f'(答 所求 {val} 依據 (G1事件橋.帳本 拍{len(t.事件)}))'}
    except 橋86.拒 as e:
        return {'status': '拒', 'value': None, 'reason': str(e), 'events': len(t.事件), '回話': 回話(e)}
連續, 果子, 獎次 = ('連續', '果子', '獎次')
_一 = ['amount', 'unit', '1']

def _段(天們):
    out = []
    for d, 天 in enumerate(天們, 1):
        key = None if 天 is None else tuple(天)
        if out and out[-1][1] == key:
            out[-1][2] += 1
        else:
            out.append([d, key, 1])
    return out

def 日常程式(天們, 外呼):
    src = ['長老場景']
    high, flat = ([], [])
    日 = []
    for 天 in 天們:
        if 天 is None:
            日.append(None)
            continue
        友 = 外呼.呼('長老.友善', list(天), [])
        if '拒' in 友:
            return 友['拒']
        日.append(tuple(天) if 友['值'] else None)
    for d0, 參, n in _段(日):
        if 參 is None:
            for d in range(d0, d0 + n):
                row = {'id': f'漏{d}', 'when': {'at': str(d)}, 'priority': d * 10 + 2, 'selected': True, 'sources': src, 'call': {'fn': 'stock', 'effects': [[連續, 'sub', ['stock', 連續]]], 'guard': ['cmp', 'ge', ['stock', 連續], _一]}}
                high.append(deepcopy(row))
                flat.append(row)
            continue
        平日 = 外呼.呼('長老', list(參), [1])
        if '拒' in 平日:
            return 平日['拒']
        第七 = 外呼.呼('長老', list(參), [7])
        給, 獎 = (F(平日['值']), F(第七['值']) - F(平日['值']))
        greet = {'fn': 'stock', 'effects': [[連續, 'add', _一]] + ([[果子, 'add', ['amount', 'unit', str(給)]]] if 給 else [])}
        blocks = [('招', greet, 0)]
        if 獎:
            blocks.append(('獎', {'fn': 'stock', 'effects': [[果子, 'add', ['amount', 'unit', str(獎)]], [獎次, 'add', _一]], 'guard': ['cmp', 'eq', ['stock', 連續], ['amount', 'unit', '7']]}, 1))
        for 名, call, off in blocks:
            inst = [{'id': f'{名}{d}', 'priority': d * 10 + off} for d in range(d0, d0 + n)]
            high.append({'repeat': {'when': {'at': str(d0)}, 'period': '1', 'selected': True, 'call': deepcopy(call), 'sources': src}, 'instances': inst})
            for d in range(d0, d0 + n):
                flat.append({'id': f'{名}{d}', 'when': {'at': str(d)}, 'priority': d * 10 + off, 'selected': True, 'sources': src, 'call': deepcopy(call)})
    if len(flat) > 32:
        return '(疑 範圍 拍 原生事件超過32)'
    return (high, flat)

def 日常(天們, 問, rt):
    if 問 not in ('果子', '獎勵'):
        return {'status': '拒', 'value': None, '回話': f'(疑 範圍 所求 {問})'}
    p = 日常程式(天們, rt['外呼'])
    if isinstance(p, str):
        return {'status': '拒', 'value': None, '回話': p}
    high, flat = p
    inv = {連續: '0', 果子: '0', 獎次: '0'}
    if not flat:
        return {'status': '拒', 'value': None, '回話': '(疑 範圍 無事件 候選 程式腦)'}
    case = _case(inv, high, flat, len(天們) + 1, '長老場景')
    r88, keys = _跑(rt, case, 'M')
    r87, _ = _跑(rt, _手寫87(case), 'P87')
    if r88['status'] != 'complete':
        return {'status': '拒', 'value': None, '回話': '(疑 例外 G1未完成)', 'reason': str(r88.get('reason'))}
    ok_skip = {e for e, st in r88['final']['events'].items() if st['status'] == 'skipped' and (e.startswith('獎') or e.startswith('漏'))}
    bad = [e for e, st in r88['final']['events'].items() if st['status'] != 'fired' and e not in ok_skip]
    if bad:
        return {'status': '拒', 'value': None, '回話': '(疑 例外 G1未完成)', 'reason': f'事件沒成功：{bad}'}
    終 = _終態(r88, keys, inv)
    終87 = _終態(r87, keys, inv) if r87['status'] == 'complete' else None
    v = 終[果子] if 問 == '果子' else 終[獎次]
    if 終87 is None or 終87 != 終:
        v87 = None if 終87 is None else 終87[果子] if 問 == '果子' else 終87[獎次]
        return {'status': '拒', 'value': None, '回話': f'(矛盾 所求 {v} 與 {v87})'}
    return {'status': 'ok', 'value': str(v), '回話': f'(答 所求 {v} 依據 (G1重複事件.長老日常 拍{len(天們)}))', '拍': len(天們), '原生事件': len(flat), 'repeat區塊': sum((1 for h in high if 'repeat' in h)), '跳過': sorted(ok_skip), '終態': {k: str(x) for k, x in 終.items()}}
記憶日常所求 = ('果子', '關係', '連續', '情報')
關係, 情報 = ('關係', '情報')

def 記憶日常程式(天們, 外呼, 問, NPC='elder', 物='fruit', 世界句=()):
    if 問 not in 記憶日常所求:
        return f'(疑 範圍 所求 {問})'
    if NPC == 'elder' and 問 == '果子':
        return 日常程式(天們, 外呼)
    if NPC != 'elder' and 問 == '情報':
        return f"(疑 範圍 所求 {NPC.replace(' ', '_')} 長老才有)"
    src = ['記憶日常']
    友工具 = '長老.友善' if NPC == 'elder' else 'NPC.友善'
    好 = F(0)
    if 問 == '果子':
        記憶 = importlib.import_module('記憶')
        r = 外呼.呼('記憶.連', [NPC, 記憶.規則名(['friendly talk', 物])] + list(世界句), [])
        if '拒' in r:
            return r['拒']
        好 = F(r['值'])
    門檻們 = []
    if 問 == '情報':
        for k in range(1, len(天們) + 1):
            r = 外呼.呼('長老.記得', [], [k, 1])
            if '拒' in r:
                return r['拒']
            if F(r['值']) == 1:
                門檻們.append(k)
    日 = []
    for 天 in 天們:
        if 天 is None:
            日.append(None)
            continue
        友 = 外呼.呼(友工具, list(天), [])
        if '拒' in 友:
            return 友['拒']
        日.append(tuple(天) if 友['值'] else None)
    high, flat = ([], [])
    for d0, 參, n in _段(日):
        if 參 is None:
            for d in range(d0, d0 + n):
                row = {'id': f'漏{d}', 'when': {'at': str(d)}, 'priority': d * 10 + 2, 'selected': True, 'sources': src, 'call': {'fn': 'stock', 'effects': [[連續, 'sub', ['stock', 連續]]], 'guard': ['cmp', 'ge', ['stock', 連續], _一]}}
                high.append(deepcopy(row))
                flat.append(row)
            continue
        greet = {'fn': 'stock', 'effects': [[連續, 'add', _一], [關係, 'add', _一]] + ([[果子, 'add', ['amount', 'unit', str(好)]]] if 好 else [])}
        blocks = [('招', greet, 0)]
        for j, k in enumerate(門檻們):
            blocks.append((f'記{k}_', {'fn': 'stock', 'effects': [[情報, 'add', _一]], 'guard': ['cmp', 'eq', ['stock', 關係], ['amount', 'unit', str(k)]]}, 1 + j))
        for 名, call, off in blocks:
            inst = [{'id': f'{名}{d}', 'priority': d * 10 + off} for d in range(d0, d0 + n)]
            high.append({'repeat': {'when': {'at': str(d0)}, 'period': '1', 'selected': True, 'call': deepcopy(call), 'sources': src}, 'instances': inst})
            for d in range(d0, d0 + n):
                flat.append({'id': f'{名}{d}', 'when': {'at': str(d)}, 'priority': d * 10 + off, 'selected': True, 'sources': src, 'call': deepcopy(call)})
    if len(flat) > 32:
        return '(疑 範圍 拍 原生事件超過32)'
    return (high, flat)

def 記憶日常(天們, 問, rt, NPC='elder', 物='fruit', 世界句=()):
    if NPC == 'elder' and 問 == '果子':
        return 日常(天們, 問, rt)
    p = 記憶日常程式(天們, rt['外呼'], 問, NPC, 物, 世界句)
    if isinstance(p, str):
        return {'status': '拒', 'value': None, '回話': p}
    high, flat = p
    inv = {連續: '0', 果子: '0', 關係: '0', 情報: '0'}
    if not flat:
        return {'status': '拒', 'value': None, '回話': '(疑 範圍 無事件 候選 程式腦)'}
    case = _case(inv, high, flat, len(天們) + 1, '記憶日常')
    r88, keys = _跑(rt, case, 'M')
    r87, _ = _跑(rt, _手寫87(case), 'P87')
    if r88['status'] != 'complete':
        return {'status': '拒', 'value': None, '回話': '(疑 例外 G1未完成)', 'reason': str(r88.get('reason'))}
    ok_skip = {e for e, st in r88['final']['events'].items() if st['status'] == 'skipped' and (e.startswith('記') or e.startswith('漏'))}
    bad = [e for e, st in r88['final']['events'].items() if st['status'] != 'fired' and e not in ok_skip]
    if bad:
        return {'status': '拒', 'value': None, '回話': '(疑 例外 G1未完成)', 'reason': f'事件沒成功：{bad}'}
    終 = _終態(r88, keys, inv)
    終87 = _終態(r87, keys, inv) if r87['status'] == 'complete' else None
    欄 = {'果子': 果子, '關係': 關係, '連續': 連續, '情報': 情報}[問]
    v = 終[欄]
    if 終87 is None or 終87 != 終:
        return {'status': '拒', 'value': None, '回話': f'(矛盾 所求 {v} 與 {(None if 終87 is None else 終87[欄])})'}
    return {'status': 'ok', 'value': str(v), '回話': f'(答 所求 {v} 依據 (G1重複事件.記憶日常 拍{len(天們)}))', '拍': len(天們), '原生事件': len(flat), 'repeat區塊': sum((1 for h in high if 'repeat' in h)), '跳過': sorted(ok_skip), '終態': {k: str(x) for k, x in 終.items()}}

def 日常卡(lines, rt):
    組譯 = importlib.import_module('組譯')
    try:
        r = 組譯.日常卡讀(lines)
    except 組譯.拒 as e:
        return {'status': '拒', 'value': None, '回話': getattr(e, '回話', str(e))}
    if r['NPC'] == 'elder' and r['問'] in ('果子', '獎勵'):
        return 日常(r['天們'], r['問'], rt)
    return 記憶日常(r['天們'], r['問'], rt, r['NPC'], r['物'], r['世界句'])
