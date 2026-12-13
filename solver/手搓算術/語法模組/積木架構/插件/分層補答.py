# -*- coding: utf-8 -*-
from fractions import Fraction
import copy
import importlib.util
from pathlib import Path
from ..介面 import 候選, 積木, 證書, 不知道
_G = Path(__file__).resolve().parents[2]
_J = None

def _解析():
    global _J
    if _J is None:
        s = importlib.util.spec_from_file_location('解析_分層補答', _G / '資訊句' / '解析.py')
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        _J = m
    return _J
_運 = {'加': '加', '減': '減', '乘': '乘', '除': '除'}

def _數(x):
    v = Fraction(str(x).replace(',', ''))
    s = '' if v >= 0 else '負號 '
    v = abs(v)
    return s + (str(v.numerator) if v.denominator == 1 else f'除 {v.numerator} {v.denominator}')

def _值位(p):
    return 1 if p.get('概念') == '單價' else 2

def _樹(e, 換=None):
    if isinstance(e, dict):
        c = e.get('概念')
        a = e.get('參數', [])
        if c in _運:
            if len(a) < 2:
                raise ValueError(f'{c} 參數不到兩個')
            子 = [_樹(x, 換) for x in a]
            if c in ('加', '乘'):
                return ' '.join([c] * (len(子) - 1) + 子)
            if len(子) != 2:
                raise ValueError(f'{c} 參數不是兩個')
            return f'{c} {子[0]} {子[1]}'
        if c == '負' and len(a) == 1:
            return '負號 ' + _樹(a[0], 換)
        k = _值位(e)
        if len(a) > k:
            return _樹(a[k], 換)
        raise ValueError(f'取不到值：{c}')
    if 換:
        v = Fraction(str(e).replace(',', ''))
        if v in 換:
            if 換[v] is None:
                raise ValueError(f'值 {v} 對到兩種來源（解出的量／原文的數），證書有歧義')
            return 換[v]
    return _數(e)

def 英式前序(expr, 換=None):
    J = _解析()
    o = J.parse_one(f'ask({expr}).')
    if o.get('概念') != '問題' or not o.get('參數'):
        raise ValueError('英文式解析不出來')
    return _樹(o['參數'][0], 換)

def 解代入表(解式值, 已知值):
    已知 = {Fraction(str(v)) for v in 已知值}
    表 = {}
    for v, s in 解式值:
        v = Fraction(str(v))
        if v in 已知 or (v in 表 and 表[v] != s):
            表[v] = None
        else:
            表[v] = s
    return 表

def 鏈前序(因子):
    上, 下 = ([], [])
    for _, e, v in 因子:
        if v is None:
            raise ValueError('因子沒有值')
        for _ in range(abs(int(e))):
            (上 if int(e) > 0 else 下).append(_數(v))
    if not 上:
        上 = ['1']
    a = ' '.join(['乘'] * (len(上) - 1) + 上)
    if not 下:
        return a
    b = ' '.join(['乘'] * (len(下) - 1) + 下)
    return f'除 {a} {b}'

def 比例前序(式):
    out = []
    for t in (x.strip() for x in str(式).split('×')):
        if t.startswith('(') and '−' in t:
            x, y = t.strip('() ').split('−', 1)
            out.append(f'減 {_數(x.strip())} {_數(y.strip())}')
            continue
        try:
            out.append(_數(t))
        except (ValueError, ZeroDivisionError):
            if '⊂' not in t:
                raise ValueError(f'看不懂的段：{t[:30]}')
    if len(out) < 2:
        raise ValueError('比例鏈式不到兩個數')
    return ' '.join(['乘'] * (len(out) - 1) + out)

def 卡行(objs):
    J = _解析()
    out = []
    for o in objs:
        s = J._one(o, True)
        src, 文 = (o.get('出處'), o.get('原文'))
        if 文 and src == '逐字' and (o.get('句號') is not None):
            尾 = f" {J._quote(文, True)} #{o['句號']}"
        elif 文:
            尾 = f' {J._quote(文, True)}'
        else:
            尾 = ' 出處（無）'
        out.append(s + '.' + 尾)
    return out

def _用了行(objs):
    ns = set()
    for o in objs:
        if not isinstance(o, dict) or o.get('概念') in ('問題', '未讀', '輸出格式'):
            continue
        if isinstance(o.get('句號'), int):
            ns.add(o['句號'])
    return sorted(ns)

class _分層積木(積木):
    擁有者 = 'Claude子代理-積木搬程式腦（#361）'
    版本 = '0.1'
    層 = 1
    吃 = '卡'
    拆 = False

    def 適用(self, 題, 基底):
        return 基底.get('status') != 'ok' and (not str(基底.get('拒答原因') or '').startswith('未讀跟所求有關'))

    def _答(self, x):
        raise NotImplementedError

    def _式(self, r):
        raise NotImplementedError

    def 解(self, 題, 環境):
        from 分層 import 轉換層
        objs = copy.deepcopy(題.資訊句)
        try:
            if self.拆:
                from 分層 import 拆所求
                kl, _, 狀 = 拆所求.拆卡(卡行(objs))
                x = _解析().parse(kl) if self.吃 == '句' else kl
            else:
                x = objs if self.吃 == '句' else 卡行(objs)
        except Exception as e:
            return 不知道(f'資訊句轉卡行失敗：{type(e).__name__}')
        r = self._答(x)
        if not isinstance(r, dict) or r.get('status') != 'ok':
            return 不知道(str((r or {}).get('reason') or '分層積木拒答')[:120])
        try:
            式 = self._式(r)
            if 轉換層.算式(式) != Fraction(str(r['value'])):
                return 不知道('前序式算回去和答案不一致')
        except Exception as e:
            return 不知道(f'寫不成前序式：{type(e).__name__}: {str(e)[:60]}')
        行 = _用了行(objs)
        if not 行:
            return 不知道('沒有有句號的事實')
        return 候選(值=str(r['value']), 證書=證書(積木=self.名, 關係=f'分層\\{self.本體} 算出（{self.說明}）', 用了行=行, 式=式, 註記=[f"{self.名}：{str(r.get('問句說法') or r.get('依據') or '')[:80]}"]))

class 分層_多步換算(_分層積木):
    名 = '分層_多步換算'
    本體 = '多步換算.py'
    說明 = '量綱乘除鏈：用不到的量說得出原因（被引用／被吸收）或補一個常識單位換算'
    吃 = '句'

    def _答(self, x):
        from 分層 import 多步換算
        擋 = _多步缺連結(x)
        if 擋:
            return {'status': '拒', 'reason': 擋}
        r = 多步換算.答(x)
        if isinstance(r, dict) and r.get('status') == 'ok':
            擋 = _多步量詞(x, r)
            if 擋:
                return {'status': '拒', 'reason': 擋}
        return r

    def _式(self, r):
        return 鏈前序(r['因子'])
_量詞 = {'dozen', 'dozens', 'score', 'pair', 'pairs', 'gross'}

def _多步缺連結(objs):
    for o in objs:
        if not isinstance(o, dict) or o.get('概念') in ('問題', '未讀', '輸出格式'):
            continue
        if any((isinstance(a, dict) for a in o.get('參數', []))):
            return '多步換算（插件）：卡上有值是式子的事實行，乘除鏈接不到（缺連結）'
    return None

def _多步量詞(objs, r):
    用 = ' '.join((str(x) for x in r.get('換算') or [])).lower()
    for o in objs:
        if not isinstance(o, dict) or o.get('概念') in ('問題', '未讀', '輸出格式'):
            continue
        for a in o.get('參數', []):
            if isinstance(a, str) and a.strip().lower() in _量詞 and (a.strip().lower().rstrip('s') not in 用):
                return f'多步換算（插件）：卡上有計數單位 {a}，鏈沒換算它'
    return None

class 分層_問句差多(_分層積木):
    名 = '分層_問句差多'
    本體 = '問句差多.py'
    說明 = '問句「A 比 B 多／少多少」或「還差多少」→ 兩邊相減'

    def _答(self, x):
        from 分層 import 問句差多
        return 問句差多.答(x)

    def _式(self, r):
        return 英式前序(r['式'])

class 分層_問句合計(_分層積木):
    名 = '分層_問句合計'
    本體 = '問句合計.py'
    說明 = '所求沒指定主人、問句是合計說法 → 同物各份相加'

    def _答(self, x):
        from 分層 import 問句合計
        return 問句合計.答(x)

    def _式(self, r):
        return 英式前序(r['式'])

class 分層_比例鏈(_分層積木):
    名 = '分層_比例鏈'
    本體 = '比例鏈.py'
    說明 = '總數 × 一串 subset 比例（或 ×（1 − 比例））→ 問句點名的那一小群'
    拆 = True

    def _答(self, x):
        from 分層 import 比例鏈
        r = 比例鏈.答(x)
        if isinstance(r, dict) and r.get('status') == 'ok':
            擋 = _對立總數(r)
            if 擋:
                return {'status': '拒', 'reason': 擋}
        return r

    def _式(self, r):
        return 比例前序(r['式'])
_對立 = [{'boy', 'girl'}, {'male', 'female'}, {'man', 'woman'}, {'men', 'women'}, {'son', 'daughter'}, {'adult', 'child'}]

def _對立總數(r):
    import re as _re
    m = _re.search('總數 \\w+\\(([^,()]+), ([^,()]+),', str(r.get('依據') or ''))
    if not m:
        return None
    物 = m.group(2).strip().lower()
    特 = [t.split('⊂')[0].strip().lower() for t in str(r.get('式') or '').split('×') if '⊂' in t]
    for f in 特:
        for 對 in _對立:
            if any((w in 對 for w in 物.split())) and any((w in 對 for w in f.split())) and (set(物.split()) & 對 != set(f.split()) & 對):
                return f'比例鏈（插件）：總數數的是 {物}，跟目標特徵 {f} 是對立的兩群（總數不是整群）'
    return None

class _解方程積木(_分層積木):
    拆 = True

    def _試們(self):
        from 分層 import 問句差多
        return [('問句差多', 問句差多.答, '全'), ('問句差多', 問句差多.答, '左')]

    def _式(self, r):
        if r.get('前序'):
            return r['前序']
        return 英式前序(r['內式'], 解代入表(r.get('解式值') or [], r.get('已知值') or []))

class 分層_反解一次(_解方程積木):
    名 = '分層_反解一次'
    本體 = '反解一次.py'
    說明 = '同一格寫了兩筆定義 → 第二筆當約束解一次方程組（再交 所求／並列合計／問句差多）'

    def _答(self, x):
        from 分層 import 反解一次
        return 反解一次.答(x, self._試們(), 帶式=True)

class 分層_方程反推(_解方程積木):
    名 = '分層_方程反推'
    本體 = '方程反推.py'
    說明 = 'equation 行＋值是式子的事實 → 一次方程組解出具名量（再交 所求／具名合計／問句差多）'

    def _答(self, x):
        from 分層 import 方程反推
        return 方程反推.答(x, self._試們(), 帶式=True)
積木們 = [分層_多步換算(), 分層_比例鏈(), 分層_反解一次(), 分層_方程反推()]
