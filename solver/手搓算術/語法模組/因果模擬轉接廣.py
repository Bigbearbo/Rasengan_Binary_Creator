# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction as F
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_詞層 = str(Path(HERE).resolve().parents[1] / '倉鼠' / '詞層')
螺旋宣告 = {'名': '因果模擬轉接·擴覆蓋（事件框架事件→事實表；追蹤算式→骨架表）', '種類': '讀題→事實表 轉接（只讀別人輸出）', '檔': '語法模組\\因果模擬轉接廣.py', '註': '#438 十三任；量測用，不進主答欄'}

def _開():
    return os.environ.get('轉接擴覆蓋', '1') not in ('0', 'false', 'False')

def _未知帳開():
    return os.environ.get('事件框架未知帳', '1') != '0'

def _字(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def _題數(q):
    out = []
    for m in re.finditer('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', q):
        try:
            out.append(F(m.group().replace(',', '')))
        except (ValueError, ZeroDivisionError):
            pass
    return out

def _文數集(q):
    s = set(_題數(q))
    try:
        sys.path.insert(0, _詞層) if _詞層 not in sys.path else None
        import 讀法轉卡 as RK
        s |= RK._題文數(q)
    except Exception:
        pass
    return s

def _拆回(v, q):
    ns = list(dict.fromkeys(_題數(q)))
    積 = [(a, b) for i, a in enumerate(ns) for b in ns[i + 1:] if a * b == v]
    if len(積) == 1:
        return f'{_字(積[0][0])} * {_字(積[0][1])}'
    和 = [(a, b) for i, a in enumerate(ns) for b in ns[i + 1:] if a + b == v]
    if len(和) == 1 and (not 積):
        return f'{_字(和[0][0])} + {_字(和[0][1])}'
    return None

class _表:

    def __init__(self, q):
        self.q = q
        self.文數 = _文數集(q)
        self.名 = {}
        self.行 = []
        self.量行 = []
        self.t = 0
        self.格們 = []
        self.候 = []
        self.註 = set()
        self.容 = {}
        self.有初 = set()
        self.每 = {}
        self.花 = set()

    def 問候選(self):
        E = self.t
        格 = [(p, o) for p, o in self.格們 if p != '外']
        out = list(self.候) + [f'{p}.{o}@t{E}' for p, o in 格]
        for p in dict.fromkeys((p for p, _ in 格)):
            os_ = [o for q, o in 格 if q == p]
            if len(os_) > 1:
                out.append(' + '.join((f'{p}.{o}@t{E}' for o in os_)))
        for o in dict.fromkeys((o for _, o in 格)):
            ps = [p for p, q in 格 if q == o]
            if len(ps) > 1:
                out.append(' + '.join((f'{p}.{o}@t{E}' for p in ps)))
        for a in 格:
            for b in 格:
                if a != b and (a[0] == b[0] or a[1] == b[1]):
                    out.append(f'{a[0]}.{a[1]}@t{E} - {b[0]}.{b[1]}@t{E}')
        for p, o in 格:
            if E > 0:
                out.append(f'{p}.{o}@t0 - {p}.{o}@t{E}')
        if E > 0 and _未知帳開():
            out += [f'{p}.{o}@t0' for p, o in 格]
        return list(dict.fromkeys(out))

    def 碼(self, 字, 類):
        if 字 in ('外界', '外'):
            return '外'
        k = (類, 字)
        if k not in self.名:
            n = sum((1 for c, _ in self.名 if c == 類)) + 1
            self.名[k] = f"{('人' if 類 == '人' else '物')}{n}"
        return self.名[k]

    def 格(self, 人, 物, t=None):
        p, o = (self.碼(人, '人'), self.碼(物, '物'))
        if (p, o) not in self.格們:
            self.格們.append((p, o))
        return f'{p}.{o}@t{(self.t if t is None else t)}'

    def 數(self, s):
        s = str(s).strip()
        v = F(s)
        if v in self.文數 or abs(v) in self.文數:
            return _字(v)
        r = _拆回(v, self.q)
        if r:
            self.註.add('衍生拆回')
            return r
        self.註.add('題外數')
        return _字(v)

    def 加(self, s):
        self.行.append(s)

def _關(關):
    return f'   # 關={關}' if os.environ.get('比較關係標', '1') != '0' else ''

def _轉事件(T, 事件們):
    for E in 事件們:
        e = E.get('事件') or {}
        型 = e.get('型')
        if not 型:
            continue
        if 型 == 'HAVE':
            T.加(f"t{T.t} 量({T.碼(e['人'], '人')}, {T.碼(e['物'], '物')}, {T.數(e['量'])})")
            T.格(e['人'], e['物'])
            T.有初.add(T.碼(e['物'], '物'))
        elif 型 == 'CONTAIN':
            持 = [p for p, o in T.格們 if o == T.碼(e['容器'], '物')]
            if not 持:
                raise ValueError('CONTAIN 沒有持有容器的格')
            T.容[T.碼(e['物'], '物')] = T.碼(e['容器'], '物')
            T.每[T.碼(e['物'], '物')] = (T.碼(e['容器'], '物'), T.數(e['每']))
            for p in 持:
                人 = next((k[1] for k, c in T.名.items() if c == p))
                T.加(f"t{T.t} 比較({T.格(人, e['物'])}, {p}.{T.碼(e['容器'], '物')}@t{T.t}, 量, 倍 {T.數(e['每'])}){_關('每份')}")
        elif 型 in ('TRANSFER', 'BUY', 'SPEND', 'KEEP'):
            比量 = f"{e['比']}×帳" if '量' not in e and '比' in e and _未知帳開() else None
            if 型 == 'TRANSFER':
                源, 目, 物, 量 = (e['源'], e['目'], e['物'], 比量 or str(e['量']))
            elif 型 == 'BUY':
                源, 目, 物, 量 = ('外界', e['人'], e['物'], str(e['量']))
            elif 型 == 'SPEND':
                源, 目, 物, 量 = (e['人'], '外界', e['物'], 比量 or str(e['量']))
                T.花.add(T.碼(物, '物'))
            else:
                源, 目, 物, 量 = (e['人'], '外界', e['物'], f"{_字(1 - F(e['比']))}×帳")
            前 = T.t
            T.t += 1
            m = re.fullmatch('(.+?)×(\\d+)', 目)
            if m:
                目 = m.group(1)
            容 = T.容.get(T.碼(物, '物'))
            if 量.startswith('the rest'):
                值 = T.格(源, 物, 前)
            elif '×帳' in 量:
                值 = f"{T.數(量.split('×')[0])} * {T.格(源, 物, 前)}"
            elif 容 and 源 not in ('外界', '外') and re.search('\\beach\\b', str(E.get('句', '')), re.I) and ((T.碼(源, '人'), 容) in T.格們):
                值 = f"{T.數(量)} * {T.碼(源, '人')}.{容}@t{前}"
            else:
                值 = T.數(量.split('／')[0])
            src = T.碼(源, '人')
            dst = T.碼(目, '人')
            T.加(f"t{T.t} 移轉({src} -> {dst}, {T.碼(物, '物')}, {值})")
            if src != '外':
                T.格(源, 物)
            if dst != '外':
                T.格(目, 物)
            for 內, (外容, 每) in list(T.每.items()):
                if 外容 == T.碼(物, '物'):
                    for p in (src, dst):
                        if p != '外' and (p, 外容) in T.格們:
                            T.格們.append((p, 內)) if (p, 內) not in T.格們 else None
                            T.加(f"t{T.t} 比較({p}.{內}@t{T.t}, {p}.{外容}@t{T.t}, 量, 倍 {每}){_關('每份')}")
            mm = re.search('／(\\d+)$', 量)
            if mm and m:
                n = f'每份{len(T.量行) + 1}'
                T.量行.append(f'量 {n} = ?')
                T.加(f't{T.t} 比較({T.格(目, 物)}, {n}, 量, 倍 {T.數(mm.group(1))})')
                T.候.insert(0, n)
        elif 型 == 'COMPARE':
            if '倍' not in e and (not ('差' in e and _未知帳開())):
                raise ValueError('COMPARE 不是倍')
            甲 = T.格(e['人'], e['物'])
            乙 = T.格(e['對'], e.get('比') or e['物'])
            if '倍' in e:
                T.加(f"t{T.t} 比較({甲}, {乙}, 量, 倍 {T.數(e['倍'])}){_關('比較')}")
            else:
                T.加(f"t{T.t} 比較({甲}, {乙}, 量, 差 {T.數(e['差'])})")
        elif 型 == 'SUBSET':
            子 = e['子集']
            if '量' in e:
                T.加(f"t{T.t} 量({T.碼(e['人'], '人')}, {T.碼(子, '物')}, {T.數(e['量'])})")
                T.格(e['人'], 子)
            elif '比' in e:
                T.加(f"t{T.t} 比較({T.格(e['人'], 子)}, {T.格(e['人'], e['物'])}, 量, 倍 {T.數(e['比'])}){_關('部分')}")
            else:
                raise ValueError('SUBSET 沒有量／比')
        elif 型 == 'SUM':
            部 = ', '.join((T.格(p, e['物']) for p in e['人']))
            T.加(f"t{T.t} 加總({T.數(e['量'])}, {部})")
        else:
            raise ValueError(f'事件型 {型} 未轉')

def 事件框架表(q):
    import 事件框架 as EF
    import 因果模擬 as CS
    原 = EF.讀者
    接 = {}

    class 接讀者(原):

        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            接['R'] = self
    EF.讀者 = 接讀者
    try:
        d = EF.讀(q)
    except Exception as ex:
        return {'表': None, '未轉因': f'事件框架例外 {type(ex).__name__}'}
    finally:
        EF.讀者 = 原
    答 = d.get('答')
    if 答 is None or 'R' not in 接:
        return {'表': None, '未轉因': '事件框架拒：' + str(d.get('拒因', ''))[:50]}
    W = 接['R'].W
    if W.方程 and (not _未知帳開()):
        return {'表': None, '未轉因': '事件框架帳有未知方程（本版只轉照時間往前的帳）'}
    T = _表(q)
    try:
        _轉事件(T, W.事件)
    except (KeyError, ValueError, ZeroDivisionError) as ex:
        return {'表': None, '未轉因': f'事件未轉：{ex}'[:60]}
    名行 = []
    for (類, 字), c in sorted(T.名.items(), key=lambda x: (x[0][0], int(re.sub('\\D', '', x[1])))):
        名行.append(f'名 {c} = {字} ; ' + ('人' if 類 == '人' else '可分 起始0' + (' 可負' if c in T.花 and c not in T.有初 else '')))
    頭 = '# 來源：事件框架事件（因果模擬轉接廣 ①）\n' + '\n'.join(名行 + T.量行 + T.行)
    候 = T.問候選()
    try:
        答F = F(str(答))
    except (ValueError, ZeroDivisionError):
        return {'表': None, '未轉因': '讀者答不是數'}
    for c in 候:
        表 = 頭 + f'\n問 {c}\n'
        try:
            r = CS.模擬(表)[0]
        except Exception:
            continue
        if r.get('判') == '答' and F(r['值']) == 答F:
            return {'表': 表, '來源': '事件框架事件', '未轉因': None, '讀者答': str(答), '註': sorted(T.註 | {'問依讀者答值對格'})}
    return {'表': None, '未轉因': '事件框架表模擬不出讀者答', '草表': 頭}

def 追蹤骨架表(q, 讀者值=None):
    if _詞層 not in sys.path:
        sys.path.insert(0, _詞層)
    import 讀法轉卡 as RK
    import 英文讀解 as ER
    import 因果模擬 as CS
    換 = RK._追模組們()
    for m, 名 in 換:
        setattr(m, 名, RK.追)
    try:
        r = ER.解(q)
    except Exception as ex:
        return {'表': None, '未轉因': f'追蹤例外 {type(ex).__name__}'}
    finally:
        for m, 名 in 換:
            setattr(m, 名, F)
    v = r.get('value')
    if r.get('status') != 'ok' or v is None:
        return {'表': None, '未轉因': '追蹤重讀沒答'}
    if 讀者值 is not None and F(v) != F(str(讀者值)):
        return {'表': None, '未轉因': '追蹤重讀值不同'}
    if not isinstance(v, RK.追) or v.式[0] == '數':
        return {'表': None, '未轉因': '答案沒帶算式'}
    葉名, 量行, 關行 = ({}, [], [])
    k = [0]

    def 走(t):
        if t[0] == '數':
            x = F(t[1])
            if x not in 葉名:
                葉名[x] = f'a{len(葉名) + 1}'
                量行.append(f'量 {葉名[x]} = {_字(x)} ; 命名數字')
            return 葉名[x]
        k[0] += 1
        r = f'r{k[0]}'
        量行.append(f'量 {r} = ? ; 可負')
        if t[0] == 'neg':
            a = 走(t[1])
            關行.append(f't0 加總(0, {r}, {a})')
            return r
        a, b = (走(t[1]), 走(t[2]))
        if t[0] == '+':
            關行.append(f't0 加總({r}, {a}, {b})')
        elif t[0] == '-':
            關行.append(f't0 加總({a}, {r}, {b})')
        elif t[0] == '*':
            關行.append(f't0 比較({r}, {a}, 量, 倍 {b})')
        elif t[0] == '/':
            關行.append(f't0 比較({a}, {r}, 量, 倍 {b})')
        return r
    根 = 走(v.式)
    外 = [x for x in 葉名 if abs(x) not in _文數集(q)]
    表 = '# 來源：追蹤算式骨架（因果模擬轉接廣 ②；角色＝運算角色，不是題意角色）\n' + '\n'.join(sorted(量行, key=lambda s: (not s.startswith('量 a'), s)) + 關行) + f'\n問 {根}\n'
    try:
        rr = CS.模擬(表)[0]
        ok = rr.get('判') == '答' and F(rr['值']) == F(v)
    except Exception:
        ok = False
    if not ok:
        return {'表': None, '未轉因': '骨架表模擬不出讀者值', '草表': 表}
    return {'表': 表, '來源': '追蹤骨架', '未轉因': None, '讀者答': str(v), '註': ['部分追蹤'] if 外 else ['完整追蹤']}

def 表角色(表):
    sys.path.insert(0, _詞層) if _詞層 not in sys.path else None
    import 角色正規 as RN
    try:
        return [(_字(v), r, o, n) for v, r, o, n in RN.事實角色們(表)]
    except Exception:
        return []

def 讀廣(題文):
    d = _讀廣(題文)
    d['角色們'] = 表角色(d['表']) if d.get('表') else []
    return d

def _讀廣(題文):
    import 因果模擬轉接 as TJ
    d = {'表': None, '來源': None, '未轉因': None, '停求解': False, '註': [], '層': None}
    r = TJ.讀(題文)
    主值 = (r.get('主') or {}).get('value') if (r.get('主') or {}).get('status') == 'ok' else None
    if r.get('表'):
        return dict(d, 表=r['表'], 來源=r.get('來源'), 層='主讀法')
    因們 = [str(r.get('未轉因'))]
    r2 = TJ.讀(題文, 停求解=True)
    if r2.get('表'):
        return dict(d, 表=r2['表'], 來源=r2.get('來源'), 停求解=True, 層='停求解')
    因們.append(str(r2.get('未轉因')))
    if not _開():
        return dict(d, 未轉因='｜'.join(因們))
    for f, 層 in ((lambda: 事件框架表(題文), '事件框架'), (lambda: 追蹤骨架表(題文, 主值), '追蹤骨架')):
        x = f()
        if x.get('表'):
            return dict(d, 表=x['表'], 來源=x['來源'], 註=x.get('註', []), 層=層)
        因們.append(str(x.get('未轉因')))
    return dict(d, 未轉因='｜'.join(因們))
