# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import re
import sys
from copy import deepcopy
from fractions import Fraction as F
from math import prod
from pathlib import Path
HERE = Path(__file__).resolve().parent

class 拒(Exception):
    pass
_RT = {}

def 載入(a86_dir, 解析_dir):
    if _RT:
        return _RT
    a86 = Path(a86_dir)
    sys.path[:0] = [str(a86), str(a86 / 'independent'), str(解析_dir)]
    importlib.import_module('bootstrap86')
    _RT['M'] = importlib.import_module('contact_prepared86')
    _RT['fx'] = importlib.import_module('fixtures77')
    _RT['ad'] = importlib.import_module('adapter86')
    _RT['J'] = importlib.import_module('解析')
    return _RT
_整數部 = '(?:\\d+|\\d{1,3}(?:,\\d{3})+)'
_分組數 = re.compile(f'[+-]?{_整數部}(?:\\s*/\\s*{_整數部}|(?:\\.[\\d_]*)?(?:[eE][+-]?[\\d_]+)?)')

def num(x):
    if isinstance(x, (int, F)):
        return F(x)
    s = str(x).strip()
    百分比 = s.endswith('%')
    if 百分比:
        s = s[:-1].rstrip()
    if ',' in s:
        if not _分組數.fullmatch(s):
            raise 拒(f'不是數字：{x}')
        s = s.replace(',', '')
    try:
        值 = F(s)
    except (ValueError, ZeroDivisionError):
        raise 拒(f'不是數字：{x}') from None
    return 值 / 100 if 百分比 else 值

def 概(x):
    return x.get('概念') if isinstance(x, dict) else None

def 帳名(o, i):
    return f'{o}｜{i}'

class 轉換:

    def __init__(self, 外部來源=True):
        self.外部來源 = 外部來源
        self.初 = {}
        self.明列期初 = set()
        self.物 = {}
        self.事件 = []
        self.問 = None
        self.提到 = set()

    def 常(self, x):
        c = 概(x)
        if c is None:
            if x in ('？', '?', '—', '-'):
                raise 拒('初態有未知值')
            return num(x)
        p = x['參數']
        if c == '擁有':
            o, i, v, t = (p + ['—'])[:4]
            if v not in ('？', '?') or t not in ('起', '—'):
                raise 拒('初態式只能讀 擁有(…，？，起)')
            k = 帳名(o, i)
            if k not in self.初:
                raise 拒(f'讀到還沒給初態的帳：{k}')
            return self.初[k]
        if c == '乘' and len(p) > 2:
            return prod((self.常(term) for term in p))
        if c == '加':
            return sum((self.常(term) for term in p), F(0))
        if c == '減':
            return self.常(p[0]) - sum((self.常(term) for term in p[1:]), F(0))
        if c in ('乘', '除'):
            a, b = (self.常(p[0]), self.常(p[1]))
            if c == '除' and b == 0:
                raise 拒('除以 0')
            return a * b if c == '乘' else a / b
        if c == '負':
            return -self.常(p[0])
        raise 拒(f'初態式不支援：{c}')

    def 量(self, x, 物):
        c = 概(x)
        if c is None:
            v = num(x)
            if v < 0:
                raise 拒('事件量是負數')
            return ('amount', 'unit', str(v))
        p = x['參數']
        if c == '擁有':
            o, i, v, t = (p + ['—'])[:4]
            if v not in ('？', '?'):
                raise 拒('事件量裡的 擁有 要是 ？')
            if i != 物:
                raise 拒(f'事件量混物：{i}／{物}')
            k = 帳名(o, i)
            if k not in self.初 or (t == '起' and k not in self.明列期初):
                raise 拒(f'事件讀到沒有初態的帳：{k}')
            if t == '起':
                return ('amount', 'unit', str(self.初[k]))
            if t in ('現在', '—'):
                return ('stock', k)
            raise 拒(f'事件量時點不支援：{t}')
        if c == '乘':
            if len(p) > 2:
                量項 = [term for term in p if 概(term) is not None]
                if len(量項) > 1:
                    raise 拒('事件量不支援：乘有多個非純數字項')
                倍率 = prod((num(term) for term in p if 概(term) is None))
                if not 量項:
                    return self.量(str(倍率), 物)
                return ('scale', str(倍率), self.量(量項[0], 物))
            a, b = p
            if 概(a) is None:
                return ('scale', str(num(a)), self.量(b, 物))
            if 概(b) is None:
                return ('scale', str(num(b)), self.量(a, 物))
            raise 拒('乘 兩邊都不是常數')
        if c == '除' and 概(p[1]) is None and (num(p[1]) != 0):
            return ('scale', str(1 / num(p[1])), self.量(p[0], 物))
        if c in ('加', '減'):
            op = 'add' if c == '加' else 'sub'
            total = self.量(p[0], 物)
            for term in p[1:]:
                total = (op, total, self.量(term, 物))
            return total
        raise 拒(f'事件量不支援：{c}')

    def 開帳(self, k, 物):
        if k in self.物 and self.物[k] != 物:
            raise 拒('帳戶物不一致')
        self.物[k] = 物
        self.初.setdefault(k, F(0))

    def 吃(self, ss):
        rest = []
        for s in ss:
            c = 概(s)
            if c == '未讀':
                raise 拒('有未讀句')
            if c == '擁有':
                o, i, v, t = (s['參數'] + ['—'])[:4]
                if t not in ('起', '—'):
                    raise 拒(f'擁有 時點不是起：{t}')
                k = 帳名(o, i)
                val = self.常(v)
                if val < 0:
                    raise 拒('初態是負數')
                if k in self.初 and self.初[k] != val:
                    raise 拒(f'同帳兩個初態：{k}')
                self.初[k] = val
                self.明列期初.add(k)
                self.物[k] = i
                self.提到.add(o)
            elif c in ('移轉', '變化'):
                p = s['參數']
                self.提到.add(p[0])
                if c == '移轉':
                    self.提到.add(p[1])
                rest.append(s)
            elif c == '問題':
                if self.問 is not None:
                    raise 拒('兩個問題')
                self.問 = s['參數'][0]
            else:
                raise 拒(f'橋未涵蓋：{c}')
        if self.問 is None:
            raise 拒('沒有問題句')
        有初態主體 = {k.split('｜')[0] for k in self.初}
        for s in rest:
            c, p = (概(s), s['參數'])
            if c == '移轉':
                a, b, i, v = p[:4]
                if len(p) > 4 and p[4] not in ('—', '-'):
                    raise 拒(f'移轉 時點不支援：{p[4]}')
                ka, kb = (帳名(a, i), 帳名(b, i))
                q = self.量(v, i)
                self.開帳(kb, i)
                if ka in self.初:
                    eff = [(ka, 'sub', q), (kb, 'add', deepcopy(q))]
                elif self.外部來源 and a not in 有初態主體:
                    eff = [(kb, 'add', q)]
                else:
                    raise 拒(f'給方沒有這種東西的帳：{ka}')
                self.事件.append(eff)
            else:
                o, i, v = p[:3]
                if len(p) > 3 and p[3] not in ('—', '-'):
                    raise 拒(f'變化 時點不支援：{p[3]}')
                k = 帳名(o, i)
                if 概(v) == '負':
                    op, q = ('sub', self.量(v['參數'][0], i))
                elif 概(v) is None and num(v) < 0:
                    op, q = ('sub', self.量(str(-num(v)), i))
                else:
                    op, q = ('add', self.量(v, i))
                self.開帳(k, i)
                self.事件.append([(k, op, q)])
        if not self.事件:
            raise 拒('沒有事件（不用模擬）')

    def case(self):
        prog = [{'id': f'e{n}', 'when': {'at': str(n)}, 'priority': n, 'selected': True, 'sources': ['資訊句橋'], 'call': {'fn': 'stock', 'effects': eff}} for n, eff in enumerate(self.事件, 1)]
        inv = {k: str(v) for k, v in self.初.items()}
        h = str(len(prog) + 1)
        return {'a81_type_overrides': [], 'actors': {'A': {'legs': [['1', '0']], 'start': '0'}, 'B': {'legs': [['1', '0']], 'start': '1'}}, 'barriers': [], 'boundary_order': 'contacts_feedback_barriers', 'capacities': {}, 'clock_fractional': True, 'contact_order': ['A_B'], 'delay_types': {}, 'domains': {k: 'continuous' for k in inv}, 'feedbacks': [], 'horizon': h, 'id': '橋', 'inventory': inv, 'program': prog, 'program_container': 'list', 'expected_lower_container': 'list', 'request_overrides': {}, 'rules': [{'event': None, 'id': 'A_B', 'include_initial': False, 'pair': ['A', 'B'], 'sources': ['資訊句橋']}], 'source_roles': {}, 'template_program': prog, 'type_overrides': [], 'work_program': [], 'workflow_program': []}

    def 問值(self, x, 終, 初):
        c = 概(x)
        if c is None:
            return num(x)
        p = x['參數']
        if c == '擁有':
            o, i, v, t = (p + ['—'])[:4]
            if not isinstance(v, str) or not v.startswith(('？', '?')):
                raise 拒('問題不支援：擁有值必須是所求')
            k = 帳名(o, i)
            if k not in 終:
                raise 拒(f'問到沒有的帳：{k}')
            if t in ('現在', '—'):
                return 終[k]
            if t == '起':
                if k not in self.明列期初:
                    raise 拒(f'讀到還沒給初態的帳：{k}')
                return 初[k]
            raise 拒(f'問題時點不支援：{t}')
        if c == '乘' and len(p) > 2:
            return prod((self.問值(term, 終, 初) for term in p))
        if c == '加':
            return sum((self.問值(term, 終, 初) for term in p), F(0))
        if c == '減':
            return self.問值(p[0], 終, 初) - sum((self.問值(term, 終, 初) for term in p[1:]), F(0))
        if c in ('乘', '除'):
            a, b = (self.問值(p[0], 終, 初), self.問值(p[1], 終, 初))
            if c == '除' and b == 0:
                raise 拒('除以 0')
            return a * b if c == '乘' else a / b
        if c == '負':
            return -self.問值(p[0], 終, 初)
        raise 拒(f'問題不支援：{c}')
放行拒因前綴 = ('LLM 失敗', '無讀取成功')

def 可補答(程式腦拒因):
    return bool(程式腦拒因) and all((str(r).startswith(放行拒因前綴) for r in 程式腦拒因))

def 合判(程式腦答, 程式腦拒因, 橋結果):
    if 程式腦答 is not None:
        if 橋結果['status'] == 'ok' and F(橋結果['value']) != F(str(程式腦答)):
            return {'status': '拒', 'value': None, '來源': '衝突', 'reason': f"程式腦 {程式腦答} vs G1 {橋結果['value']}"}
        return {'status': 'ok', 'value': str(程式腦答), '來源': '程式腦' + ('＋G1同值' if 橋結果['status'] == 'ok' else '')}
    if 橋結果['status'] == 'ok' and 可補答(程式腦拒因):
        return {'status': 'ok', 'value': 橋結果['value'], '來源': 'G1事件橋'}
    return {'status': '拒', 'value': None, '來源': '拒', 'reason': 橋結果.get('reason') or '程式腦語意守門拒答，橋不補'}

def 答(lines, rt, 外部來源=False):
    J, M, fx, ad = (rt['J'], rt['M'], rt['fx'], rt['ad'])
    t = 轉換(外部來源)
    try:
        t.吃(J.parse(lines))
        case = t.case()
        world, request, keys, *_ = ad.translate(case, fx)
        request['program'] = deepcopy(request['program'])
        r = M.simulate(world, **request)
        if r['status'] != 'complete':
            raise 拒(f"G1 {r['status']}：{r.get('reason')}")
        fin = r['final']
        bad = [e for e, st in fin['events'].items() if st['status'] != 'fired']
        if bad:
            raise 拒(f'G1 事件沒成功：{bad}')
        order = list(r['keys']) if r.get('keys') and len(r['keys']) == len(fin['stock']) else None
        inv_keys = [keys[k] for k in case['inventory']]
        if order is None:
            order = inv_keys
        back = {tuple(v): k for k, v in keys.items()}
        終 = {back[tuple(k)]: F(v) for k, v in zip(order, fin['stock'])}
        val = t.問值(t.問, 終, t.初)
        return {'status': 'ok', 'value': str(val), 'reason': '', 'events': len(t.事件)}
    except 拒 as e:
        return {'status': '拒', 'value': None, 'reason': str(e), 'events': len(t.事件)}
