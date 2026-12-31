# -*- coding: utf-8 -*-
import itertools
import os
import re
import sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from 分層 import 帳
from 比較 import 不等式 as 不等式模
螺旋宣告 = {'名': '因果模擬（事實表執行器：四公理＋時間推狀態＋代數命名）', '種類': '倉鼠執行層參考版（Python）；倉鼠 VM 版見 編倉鼠()', '檔': '語法模組\\因果模擬.py', '吃': ['量（擁有）', '移轉', '比較', '加總', '經過', '重複', '取分', '率', '積', '整除', '若（條件範圍）', '問（含 上整／下整）'], '版本': '核心 v3＋整除＝v2＋取分、率、上整／下整、積、整除（#478，12-15；整除 12-17）', '算': ['每格「實體.什麼@時點」一個變數', '移轉＝狀態轉移方程', '比較／加總／量＝關係方程', '帳.化簡所求 解'], '守': ['移轉值 ≥ 0', '格值 ≥ 0（標 可負 除外）', '可數不可分 要整數', '比較 大／小 不矛盾', '方程不矛盾', '同拍順序有歧義 → 列候選'], '註': '#423 第一任；驗收在 測試_因果模擬.py'}
公理 = {'量', '擁有', '移轉', '移動', '比較', '加總'}
高級詞 = {'經過', '重複'}
狀態事件 = {'移轉': '屬於', '移動': '位置'}

class 拒(Exception):
    pass

class 非線性(Exception):
    pass

def _值(s):
    s = s.strip()
    if s in ('?', '？'):
        return None
    if s.endswith('%'):
        return F(s[:-1]) / 100
    return F(s)
_行內量 = re.compile('([A-Za-z][A-Za-z0-9_]*)\\s*=\\s*(\\?|？|-?\\d+(?:\\.\\d+)?(?:/\\d+)?%?)')
_時 = re.compile('^t(\\d+)(?:\\.(\\d+))?$')

class 行:

    def __init__(self, 號, 原文, 世界, 時, 子, 型, 參):
        self.號, self.原文, self.世界, self.時, self.子, self.型, self.參 = (號, 原文, 世界, 時, 子, 型, 參)

def _切參(s):
    out, 深, 起 = ([], 0, 0)
    for i, c in enumerate(s):
        if c in '(（':
            深 += 1
        elif c in ')）':
            深 -= 1
        elif c in ',，' and 深 == 0:
            out.append(s[起:i].strip())
            起 = i + 1
    out.append(s[起:].strip())
    return out
_標類 = {'人', '群', '容器', '屬性', '可數', '不可數', '可分', '不可分', '位置', '物'}

def _常識標(字):
    try:
        from 常識 import 常識預設 as D
        return D.名詞標(字)
    except Exception:
        return ''

def 讀表(文字):
    表 = {'名們': {}, '量們': {}, '行們': [], '問們': [], '背景': [], '整除們': []}
    for 號, 原 in enumerate(文字.splitlines(), 1):
        s = re.split('\\s#', 原, maxsplit=1)[0].strip()
        if not s or s.startswith('#'):
            continue
        頭, _, 身 = s.partition(' ')
        身 = 身.strip()
        if 頭 == '名':
            左, _, 右 = 身.partition('=')
            字, _, 標 = 右.partition(';')
            表['名們'][左.strip()] = {'字': 字.strip(), '標': set(標.split()), '號': 號}
            if not 表['名們'][左.strip()]['標'] & _標類:
                補 = _常識標(字.strip())
                if 補:
                    表['名們'][左.strip()]['標'] |= set(補.split()) | {'常識標'}
            continue
        if 頭 == '量':
            左, _, 右 = 身.partition('=')
            v, _, 註 = 右.partition(';')
            表['量們'][左.strip()] = {'值': _值(v), '註': 註.strip(), '號': 號}
            continue
        if 頭 == '背':
            表['背景'].append((號, 身))
            continue
        if 頭 == '問':
            世界 = ''
            m = re.match('^若(\\w+)\\s*[:：]\\s*(.*)$', 身)
            if m:
                世界, 身 = (m.group(1), m.group(2))
            身 = _展開問整(身, 號, 表)
            表['問們'].append({'號': 號, '原文': 原.strip(), '世界': 世界, '式': 身})
            continue
        世界 = ''
        m = re.match('^若(\\w+)$', 頭)
        if m:
            世界 = m.group(1)
            頭, _, 身 = 身.partition(' ')
            身 = 身.strip()
        m = _時.match(頭)
        if not m:
            raise 拒(f'第{號}行 時點寫法看不懂：{頭}（要 t0、t1、t1.2）')
        時, 子 = (int(m.group(1)), int(m.group(2)) if m.group(2) else None)
        for n, v in _行內量.findall(身):
            if n in 表['量們'] and 表['量們'][n]['值'] != _值(v):
                raise 拒(f'第{號}行 量 {n} 重複命名且值不同')
            表['量們'].setdefault(n, {'值': _值(v), '註': '行內', '號': 號})
        身 = _行內量.sub(lambda m: m.group(1), 身)
        m = re.match('^(\\S+?)\\s*[（(](.*)[)）]$', 身)
        if not m:
            raise 拒(f'第{號}行 事件寫法看不懂：{身}')
        型, 參 = (m.group(1), _切參(m.group(2)))
        if 型 == '整除':
            _登整除(表, 號, 原.strip(), 時, 子, 參)
            continue
        if 型 in 高級詞v3:
            for L in _展開v3(型, 參, 號, 原.strip(), 世界, 時, 子, 表):
                表['行們'].append(L)
            continue
        if 型 not in 公理 | 高級詞:
            raise 拒(f'第{號}行 事件型別「{型}」不是四公理（量／移轉（移動）／比較／加總）或已登記的高級詞（經過／重複／取分／率／積／整除）')
        表['行們'].append(行(號, 原.strip(), 世界, 時, 子, '量' if 型 == '擁有' else 型, 參))
    if any((re.search('@\\s*t\\d+\\.\\d+', q['式']) for q in 表['問們'])):
        seen = set()
        for raw in 文字.splitlines():
            m = re.match('^\\s*(名|量)\\s+([^=]+)=', raw)
            if m:
                k = (m[1], m[2].strip())
                if k in seen:
                    raise 拒('子拍表重複宣告')
                seen.add(k)
        if '【預設】' in 文字:
            raise 拒('子拍所求不採推測初態')
    return 表
高級詞v3 = {'取分', '率', '積'}

def _新量(表, 名, 號):
    if 名 in 表['量們']:
        raise 拒(f'第{號}行 高級詞展開的量名 {名} 已被用掉')
    表['量們'][名] = {'值': None, '註': '高級詞展開', '號': 號}
    return 名

def _展開v3(型, 參, 號, 原文, 世界, 時, 子, 表):
    if 型 == '取分':
        if len(參) != 3:
            raise 拒(f'第{號}行 取分 要寫成 取分(甲 -> 乙, 什麼, 分數)')
        兩 = [x.strip() for x in re.split('\\s*(?:->|→)\\s*', 參[0])]
        if len(兩) != 2 or (兩[0] == '外') == (兩[1] == '外'):
            raise 拒(f'第{號}行 取分 兩端要恰好一端是 外（從帳上拿出去或加進帳）')
        if 子 is not None or 時 < 1:
            raise 拒(f'第{號}行 取分 的基準是前一拍的帳，要寫在 t1 以後的整數拍')
        基 = 兩[0] if 兩[1] == '外' else 兩[1]
        g = _新量(表, f'取分{號}', 號)
        return [行(號, 原文, 世界, 時, 子, '比較', [g, f'{基}.{參[1]}@t{時 - 1}', 參[1], f'倍 {參[2]}']), 行(號, 原文, 世界, 時, 子, '移轉', [f'{兩[0]} -> {兩[1]}', 參[1], g])]
    if 型 == '率':
        if len(參) != 4:
            raise 拒(f'第{號}行 率 要寫成 率(總, 底, 什麼, 每份值)')
        return [行(號, 原文, 世界, 時, 子, '比較', [參[0], 參[1], 參[2], f'倍 {參[3]}'])]
    if 型 == '積':
        if len(參) != 4:
            raise 拒(f'第{號}行 積 要寫成 積(總, 甲, 乙, 什麼)')
        return [行(號, 原文, 世界, 時, 子, '比較', [參[0], 參[1], 參[3], f'倍 {參[2]}'])]
    raise 拒(f'第{號}行 高級詞 {型} 沒有展開規則')

def _登整除(表, 號, 原文, 時, 子, 參):
    參 = [x.strip() for x in 參]
    旗 = '餘非零' in 參
    參 = [x for x in 參 if x != '餘非零']
    if len(參) not in (4, 5):
        raise 拒(f'第{號}行 整除 要寫成 整除(總, 每份, 商, 餘[, 進位商][, 餘非零])')
    for n in 參[2:]:
        if not re.fullmatch('[A-Za-z\\u4e00-\\u9fff][\\w\\u4e00-\\u9fff]*', n):
            raise 拒(f'第{號}行 整除 的商／餘／進位商 要是量名：{n}')
        表['量們'].setdefault(n, {'值': None, '註': '整除', '號': 號})
    表['整除們'].append({'號': 號, '原文': 原文, '時': 時, '子': 子, '總': 參[0], '每份': 參[1], '商': 參[2], '餘': 參[3], '進': 參[4] if len(參) == 5 else None, '餘非零': 旗})

def _定一值(表, 式):
    try:
        return _值(式)
    except (ValueError, ZeroDivisionError):
        pass
    if 式 in 表['量們'] and 表['量們'][式]['值'] is not None:
        return 表['量們'][式]['值']
    子表 = dict(表)
    子表['問們'] = [{'號': 0, '原文': f'問 {式}', '世界': '', '式': 式}]
    子表['整除們'] = []
    try:
        r = 模擬(子表)[0]
    except 拒:
        return None
    return r['值'] if r['判'] == '答' else None

def _整除定(表):
    for d in 表['整除們']:
        q = 表['量們'][d['商']]['值']
        r = 表['量們'][d['餘']]['值']
        每 = _定一值(表, d['每份'])
        if 每 is None or 每 <= 0:
            return f"整除 的每份定不了或不是正數（{d['原文']}）"
        總 = _定一值(表, d['總'])
        if 總 is None:
            if q is None or r is None:
                return f"整除 的總定不了、商和餘也沒都給（不唯一）（{d['原文']}）"
            if q.denominator != 1 or q < 0 or (not 0 <= r < 每):
                return f"整除 給的商／餘不合（{d['原文']}）"
            表['行們'].append(行(d['號'], d['原文'], '', d['時'] or 0, d['子'], '加總', [d['總'], f'{每} * {q}', str(r)]))
        else:
            if 總 < 0:
                return f"整除 的總是負的（{d['原文']}）"
            商 = 總 // 每
            餘 = 總 - 每 * 商
            for n, v in ((d['商'], F(商)), (d['餘'], 餘)):
                if 表['量們'][n]['值'] is not None and 表['量們'][n]['值'] != v:
                    return f"整除 算出 {n}＝{v}，跟題目給的 {表['量們'][n]['值']} 矛盾"
                表['量們'][n]['值'] = v
            q, r = (F(商), 餘)
        if d['餘非零'] and r == 0:
            return f"整除 餘＝0（剛好分完，「還差幾個湊滿」有兩種讀法）（{d['原文']}）"
        if d['進']:
            表['量們'][d['進']]['值'] = q + (1 if r > 0 else 0)
    表['整除們'] = []
    return None

def _展開問整(式, 號, 表):
    m = re.match('^(上整|下整)\\s+(.+?)\\s*[÷/]\\s*(.+)$', 式.strip())
    if not m:
        return 式
    商, 餘, 進 = (_新量(表, f'{k}{號}', 號) for k in ('整商', '整餘', '整進'))
    表['整除們'].append({'號': 號, '原文': f'整除({m.group(2).strip()}, {m.group(3).strip()}, {商}, {餘}, {進})', '時': None, '子': None, '總': m.group(2).strip(), '每份': m.group(3).strip(), '商': 商, '餘': 餘, '進': 進, '餘非零': False})
    return 進 if m.group(1) == '上整' else 商
_TOK = re.compile('\\s*(\\d+(?:\\.\\d+)?%?|>=|<=|[+\\-*/()×÷（）]|[^\\s+\\-*/()×÷（）<>]+)')

def _切詞(s):
    out, pos = ([], 0)
    s = s.strip()
    while pos < len(s):
        m = _TOK.match(s, pos)
        if not m or m.end() == pos:
            raise 拒(f'式子看不懂：{s}')
        out.append(m.group(1))
        pos = m.end()
    return [{'×': '*', '÷': '/', '（': '(', '）': ')'}.get(t, t) for t in out]

def 讀式(s, 表):
    詞 = _切詞(re.sub('\\s*@\\s*', '@', s))
    i = [0]

    def 看():
        return 詞[i[0]] if i[0] < len(詞) else None

    def 吃():
        t = 詞[i[0]]
        i[0] += 1
        return t

    def 式():
        a = 項()
        while 看() in ('+', '-'):
            op = 吃()
            a = (op, a, 項())
        return a

    def 項():
        a = 因()
        while 看() in ('*', '/'):
            op = 吃()
            a = (op, a, 因())
        return a

    def 因():
        t = 看()
        if t is None:
            raise 拒(f'式子不完整：{s}')
        if t == '-':
            吃()
            return ('負', 因())
        if t == '(':
            吃()
            a = 式()
            if 吃() != ')':
                raise 拒(f'括號不配：{s}')
            return a
        吃()
        if re.fullmatch('\\d+(?:\\.\\d+)?%?', t):
            return ('數', _值(t))
        return _原子(t, 表)
    a = 式()
    if 看() is not None:
        raise 拒(f'式子多出「{看()}」：{s}')
    return a

def _原子(t, 表):
    基, _, 時 = t.partition('@')
    時值 = None
    if 時:
        m = _時.match(時)
        if not m:
            raise 拒(f'時點寫法看不懂：{t}')
        if m.group(2) is not None:
            raise 拒(f'子拍引用需保留子序，不能降成整拍：{t}')
        時值 = int(m.group(1))
    if '.' in 基:
        實, _, 什 = 基.partition('.')
        return ('格', 實, 什, 時值)
    if 基 in 表['量們']:
        return ('量', 基)
    if 基 in 表['名們'] or 基 == '外':
        return ('實', 基, 時值)
    raise 拒(f'「{t}」沒有命名（要先寫 量 {t} = 值 或 名 {t} = …）')

def _有格(n):
    if n[0] == '格':
        return True
    return any((_有格(c) for c in n[1:] if isinstance(c, tuple)))

def _印(n):
    k = n[0]
    if k == '數':
        return str(n[1])
    if k == '變':
        return n[1]
    if k == '負':
        return '−' + _印(n[1])
    a, b = (_印(n[1]), _印(n[2]))
    if k in '*/':
        a = f'({a})' if n[1][0] in '+-' else a
        b = f'({b})' if n[2][0] in '+-*/' and (not (k == '*' and n[2][0] == '*')) else b
    return f"{a} {('×' if k == '*' else '÷' if k == '/' else k)} {b}"

class 式子:

    def __init__(self, 樹, 行號, 原文, 左右=None, 種='方程'):
        self.樹, self.行號, self.原文, self.左右, self.種 = (樹, 行號, 原文, 左右, 種)
        self.變們 = set(_變們(樹))

def _變們(n):
    if n[0] == '變':
        yield n[1]
    for c in n[1:]:
        if isinstance(c, tuple):
            yield from _變們(c)

def _展開(表):
    移們, 關們 = ([], [])
    有什麼 = {}
    for L in 表['行們']:
        for p in L.參:
            for m in re.finditer('([^\\s,()+\\-*/×÷@]+)\\.([^\\s,()+\\-*/×÷@]+)', p):
                有什麼.setdefault(m.group(2), []).append(m.group(1))
        if L.型 == '量':
            有什麼.setdefault(L.參[1], []).append(L.參[0])
        if L.型 == '比較':
            for 側 in L.參[:2]:
                if 側.split('@')[0] in 表['名們']:
                    有什麼.setdefault(L.參[2], []).append(側.split('@')[0])
    for L in 表['行們']:
        if L.型 in 狀態事件 or L.型 == '重複':
            參 = L.參
            倍 = None
            if L.型 == '重複':
                m = re.match('^移轉\\s*[（(](.*)[)）]$', 參[1])
                if not m:
                    raise 拒(f'第{L.號}行 重複(n, 移轉(…)) 寫法看不懂')
                倍 = 讀式(參[0], 表)
                參 = _切參(m.group(1))
            兩 = re.split('\\s*(?:->|→)\\s*', 參[0])
            if len(兩) != 2 or len(參) < 3:
                raise 拒(f"第{L.號}行 {(L.型 if L.型 in 狀態事件 else '移轉')} 要寫成 {(L.型 if L.型 in 狀態事件 else '移轉')}(甲 -> 乙, 什麼, 值)")
            if L.型 in 狀態事件:
                是位置 = [s.strip() != '外' and '位置' in 表['名們'].get(s.strip(), {}).get('標', set()) for s in 兩]
                if L.型 == '移動' and (not all((p or s.strip() == '外' for p, s in zip(是位置, 兩)))):
                    raise 拒(f'第{L.號}行 移動 改的是位置：兩端要是 位置（名 行標 位置）或 外')
                if L.型 == '移轉' and any(是位置):
                    raise 拒(f'第{L.號}行 移轉 改的是屬於：位置不能擁有東西（改寫成 移動）')
            值 = 讀式(參[2], 表)
            if 倍 is not None:
                值 = ('*', 值, 倍)
            由 = 參[3].replace('由', '').strip() if len(參) > 3 else None
            移們.append((L, 兩[0].strip(), 兩[1].strip(), 參[1], 值, 由))
        elif L.型 == '經過':
            值 = 讀式(L.參[0], 表)
            什 = L.參[1]
            for 實 in dict.fromkeys(有什麼.get(什, [])):
                移們.append((L, '外', 實, 什, 值, None))
        else:
            關們.append(L)
    return (移們, 關們)

def _世界們(表):
    return [''] + sorted({L.世界 for L in 表['行們'] if L.世界})

def _建(表, 移們, 關們, 序, 帳收=None):
    名們 = 表['名們']
    全時 = sorted({L.時 for L in 表['行們']} | {0})
    T0 = 全時[0]
    起點 = {w: min((L.時 for L in 表['行們'] if L.世界 == w)) for w in _世界們(表) if w}
    T0有步 = {(甲 if s == 0 else 乙) + '.' + 什 for L, 甲, 乙, 什, 值, 由 in 移們 if L.時 == T0 for s in (0, 1)}
    方程們, 鍵們 = ([], set())
    變資訊 = {}
    移轉值們 = []
    檢查們 = []
    起始 = {}

    def 起名(格):
        if 格 not in 起始:
            起始[格] = f"{格}@{('始' if 格 in T0有步 else 't' + str(T0))}"
            變資訊[起始[格]] = 格.split('.', 1)[1]
        return 起始[格]

    def 加(e):
        k = (repr(e.樹), e.行號)
        if k not in 鍵們:
            鍵們.add(k)
            方程們.append(e)
    查格 = {}
    有子拍問 = any((re.search('@\\s*t\\d+\\.\\d+', q['式']) for q in 表['問們']))
    for w in _世界們(表):
        st = 起點.get(w, 10 ** 9)
        步們 = [x for x in 移們 if x[0].世界 in ('', w)]
        步們.sort(key=lambda x: (x[0].時, 序.get(id(x), 0)))
        次數 = {}
        for L, 甲, 乙, 什, 值, 由 in 步們:
            for 實 in (甲, 乙):
                if 實 != '外':
                    次數[實 + '.' + 什, L.時] = 次數.get((實 + '.' + 什, L.時), 0) + 1
        史 = {}
        子史 = {} if 有子拍問 else None
        已 = {}

        def 前(格, 史=史):
            return 史[格][-1][1] if 格 in 史 else 起名(格)

        def 末(格, t, 史=史, 子史=子史):
            v = None
            if isinstance(t, tuple):
                for tt, n in 子史.get(格, []):
                    if tt <= t:
                        v = n
                return v or 起名(格)
            for tt, n in 史.get(格, []):
                if tt <= t:
                    v = n
            return v or 起名(格)

        def 解樹(n, 取):
            k = n[0]
            if k == '數':
                return n
            if k == '量':
                return ('變', n[1]) if 表['量們'][n[1]]['值'] is None else ('數', 表['量們'][n[1]]['值'])
            if k == '格':
                return ('變', 取(n[1] + '.' + n[2], n[3]))
            if k == '實':
                raise 拒(f'「{n[1]}」是實體，這裡要寫 實體.什麼')
            if k == '負':
                return ('負', 解樹(n[1], 取))
            return (k, 解樹(n[1], 取), 解樹(n[2], 取))
        for L, 甲, 乙, 什, 值, 由 in 步們:
            前綴 = f'若{w}:' if w and L.時 >= st else ''
            當下 = lambda 格, t: 前(格) if t is None else 末(格, t)
            v樹 = 解樹(值, 當下)
            移轉值們.append((v樹, L))
            if 帳收 is not None:
                帳筆 = {'world': w, 'tick': L.時, 'suborder': L.子 or 0, 'line': L.號, 'text': L.原文, 'source': 甲, 'destination': 乙, 'item': 什, 'amount_tree': v樹, 'updates': []}
            for 實, 號 in ((甲, -1), (乙, 1)):
                if 實 == '外':
                    continue
                格 = 實 + '.' + 什
                p = 前(格)
                已[格, L.時] = 已.get((格, L.時), 0) + 1
                n = 次數[格, L.時]
                新 = f'{前綴}{格}@t{L.時}' + (f'#{已[格, L.時]}' if 已[格, L.時] < n else '')
                史.setdefault(格, []).append((L.時, 新))
                if 子史 is not None:
                    子史.setdefault(格, []).append(((L.時, L.子 or 0), 新))
                變資訊[新] = 什
                樹 = ('-', ('-', ('變', 新), ('變', p)), v樹) if 號 > 0 else ('+', ('-', ('變', 新), ('變', p)), v樹)
                加(式子(樹, L.號, L.原文, (('變', 新), ('+' if 號 > 0 else '-', ('變', p), v樹))))
                if 帳收 is not None:
                    帳筆['updates'].append((格, p, 新, 號))
            if 帳收 is not None:
                帳收.append(帳筆)
        for L in 關們:
            if L.世界 not in ('', w) or (L.世界 == '' and w and (L.時 >= st)):
                continue
            取 = lambda 格, t, L=L: 末(格, L.時 if t is None else t)

            def 側(tok, 什, 取=取):
                b = tok.split('@')[0].strip()
                if b in 名們 and b not in 表['量們'] and ('.' not in b):
                    t = tok.partition('@')[2]
                    return ('變', 取(b + '.' + 什, int(t[1:]) if t else None))
                return 解樹(讀式(tok, 表), 取)
            if L.型 == '量':
                if len(L.參) < 3:
                    raise 拒(f'第{L.號}行 量 要寫成 量(主體, 什麼, 值)')
                左 = 側(L.參[0], L.參[1])
                右 = 解樹(讀式(L.參[2], 表), 取)
            elif L.型 == '比較':
                if len(L.參) != 4:
                    raise 拒(f'第{L.號}行 比較 要寫成 比較(A, B, 什麼, 結果)')
                A, B = (側(L.參[0], L.參[2]), 側(L.參[1], L.參[2]))
                結 = L.參[3].strip()
                m = re.match('^(差|倍)\\s*(.+)$', 結)
                if m and m.group(1) == '差':
                    左, 右 = (A, ('+', B, 解樹(讀式(m.group(2).replace('＋', '').lstrip('+'), 表), 取)))
                elif m:
                    左, 右 = (A, ('*', B, 解樹(讀式(m.group(2).lstrip('×*'), 表), 取)))
                elif 結 in ('大', '小'):
                    檢查們.append((A, B, 結, L))
                    continue
                elif 結 == '等':
                    左, 右 = (A, B)
                else:
                    raise 拒(f'第{L.號}行 比較結果要寫 差 N／倍 k／大／小／等')
            elif L.型 == '加總':
                左 = 側(L.參[0], '')
                部 = [解樹(讀式(p, 表), 取) for p in L.參[1:]]
                右 = 部[0]
                for p in 部[1:]:
                    右 = ('+', 右, p)
            加(式子(('-', 左, 右), L.號, L.原文, (左, 右)))
        查格[w] = 末
    起始候選 = [v for 格, v in 起始.items() if '起始0' in 名們.get(格.split('.', 1)[1], {}).get('標', set())]
    return (方程們, 變資訊, 移轉值們, 檢查們, 起始候選, 查格)

def _lin(n, 知):
    k = n[0]
    if k == '數':
        return 帳.一次式(n[1])
    if k == '變':
        return 帳.一次式(知[n[1]]) if n[1] in 知 else 帳.一次式(0, {n[1]: 1})
    if k == '負':
        return 帳.倍(_lin(n[1], 知), -1)
    a, b = (_lin(n[1], 知), _lin(n[2], 知))
    if k == '+':
        return 帳.加(a, b)
    if k == '-':
        return 帳.加(a, b, -1)
    if k == '*':
        if 帳.是常數(a):
            return 帳.倍(b, a[None])
        if 帳.是常數(b):
            return 帳.倍(a, b[None])
        raise 非線性
    if k == '/':
        if 帳.是常數(b) and b[None] != 0:
            return 帳.倍(a, 1 / b[None])
        raise 非線性
    raise 拒(f'不認得的運算 {k}')

def _值樹(n, 知):
    k = n[0]
    if k == '數':
        return F(n[1])
    if k == '變':
        return F(知[n[1]])
    if k == '負':
        return -_值樹(n[1], 知)
    a, b = (_值樹(n[1], 知), _值樹(n[2], 知))
    if k == '+':
        return a + b
    if k == '-':
        return a - b
    if k == '*':
        return a * b
    if k == '/':
        return a / b
    raise 拒(f'不認得的運算 {k}')

def _解(方程們, 知=None):
    知 = dict(知 or {})
    while True:
        線 = []
        for e in 方程們:
            try:
                線.append(_lin(e.樹, 知))
            except 非線性:
                pass
        if 帳.化簡所求(線, 帳.一次式(0))['狀態'] == '矛盾':
            return None
        新 = False
        for v in sorted({k for f in 線 for k in f if k is not None} - set(知)):
            r = 帳.化簡所求(線, 帳.一次式(0, {v: 1}))
            if r['狀態'] == '唯一':
                知[v] = r['式'][None]
                新 = True
        if not 新:
            return (知, 線)

def _可數量們(表):
    名們 = 表['名們']

    def 可數(物):
        return {'可數', '不可分'} <= 名們.get(str(物).strip(), {}).get('標', set())
    out = {}
    for L in 表['行們']:
        if L.型 == '比較' and len(L.參) >= 4 and 可數(L.參[2]):
            型, _, 值 = str(L.參[3]).strip().partition(' ')
            for n, 硬 in [(L.參[0], True), (值, 型 == '差')] + ([(L.參[1], True)] if 型 == '差' else []):
                n = str(n).strip()
                if n in 表['量們'] and (硬 or n not in out):
                    out[n] = (str(L.參[2]).strip(), 硬)
    變 = True
    while 變:
        變 = False
        for L in 表['行們']:
            if L.型 != '加總':
                continue
            們 = [str(n).strip() for n in L.參 if str(n).strip() in 表['量們']]
            if len(們) != len(L.參):
                continue
            硬物 = next((out[n][0] for n in 們 if n in out and out[n][1]), None)
            軟物 = next((out[n][0] for n in 們 if n in out), None)
            for n in 們:
                if 硬物 is not None and (n not in out or not out[n][1]):
                    out[n] = (硬物, True)
                    變 = True
                elif 硬物 is None and 軟物 is not None and (n not in out):
                    out[n] = (軟物, False)
                    變 = True
    return out

def _守(知, 變資訊, 移轉值們, 檢查們, 表, 目標=()):
    for 樹, L in 移轉值們:
        try:
            f = _lin(樹, 知)
        except 非線性:
            continue
        if 帳.是常數(f) and f[None] < 0:
            return f'第{L.號}行 移轉值 {f[None]} 是負的（方向寫反或角色綁錯）：{L.原文}'
        if L.型 == '移動' and 帳.是常數(f) and (f[None].denominator != 1) and ({'可數', '不可分'} <= 表['名們'].get(L.參[1], {}).get('標', set())):
            return f'第{L.號}行 移動值 {f[None]} 不是整數（{L.參[1]} 可數不可切，只能分堆）：{L.原文}'
    可數量 = _可數量們(表)
    for v, x in 知.items():
        什 = 變資訊.get(v)
        if 什 is None:
            q = 表['量們'].get(v)
            if q and '可負' not in q['註'] and (x < 0):
                return f"量 {v} 解出 {x} 是負的（第{q['號']}行）"
            if q and '可數不可分' in q['註'] and (x.denominator != 1):
                return f"量 {v} 解出 {x} 不是整數（第{q['號']}行 可數不可分）"
            if q and v in 可數量 and (可數量[v][1] or v in 目標) and (x.denominator != 1):
                return f'量 {v} 解出 {x} 不是整數（{可數量[v][0]} 可數不可分，經比較／加總連到）'
            continue
        標 = 表['名們'].get(什, {}).get('標', set())
        if x < 0 and '可負' not in 標:
            return f'{v} 解出 {x} 是負的（{什} 沒標 可負）'
        常 = '【常識預設：名詞屬性】' if '常識標' in 標 else ''
        if '可數' in 標 and '不可分' in 標 and (x.denominator != 1):
            return f'{v} 解出 {x} 不是整數（{什} 可數不可分）{常}'
        if '不可數' in 標 and (not any((t.startswith('單位=') for t in 標))):
            return f'{v}：{什} 不可數、題目沒寫單位（不可數名詞沒有個體，要度量單位）{常}'
    for A, B, 向, L in 檢查們:
        try:
            a, b = (_lin(A, 知), _lin(B, 知))
        except 非線性:
            continue
        if 帳.是常數(a) and 帳.是常數(b) and (not (a[None] > b[None] if 向 == '大' else a[None] < b[None])):
            return f'第{L.號}行 比較 {向} 不成立（{a[None]} vs {b[None]}）'
    return None

def _鏈(方程們, 知, 起點變, 預設們):
    已 = set(預設們)
    步們 = []
    來源 = {v: None for v in 預設們}
    剩 = list(方程們)
    while True:
        進 = False
        for e in list(剩):
            缺 = [v for v in e.變們 if v not in 已]
            if len(缺) == 1 and 缺[0] in 知:
                步們.append(([e], 缺))
                來源[缺[0]] = len(步們) - 1
                已.add(缺[0])
                剩.remove(e)
                進 = True
        if 進:
            continue
        組 = [e for e in 剩 if any((v not in 已 for v in e.變們)) and all((v in 知 for v in e.變們))]
        if not 組:
            break
        新 = sorted({v for e in 組 for v in e.變們 if v not in 已})
        步們.append((組, 新))
        for v in 新:
            來源[v] = len(步們) - 1
            已.add(v)
        for e in 組:
            剩.remove(e)
    要, 待 = (set(), [v for v in 起點變 if v in 來源])
    相連 = {}
    for i, e in enumerate(剩):
        for v in e.變們 - 知.keys():
            相連.setdefault(v, []).append(i)
    取用 = set()
    待查 = list(起點變)
    while 待查:
        for i in 相連.pop(待查.pop(), ()):
            if i not in 取用:
                取用.add(i)
                待查.extend(剩[i].變們)
    待.extend((v for i in 取用 for v in 剩[i].變們 if v in 來源))
    while 待:
        v = 待.pop()
        i = 來源.get(v)
        if i is None or i in 要:
            continue
        要.add(i)
        for e in 步們[i][0]:
            待 += [u for u in e.變們 if u not in 步們[i][1]]
    out = [f'常識預設（起始0）：{v} = 0【推測：題目沒給起始值】' for v in 預設們]
    for i, e in enumerate(剩):
        if i in 取用:
            左, 右 = e.左右 if e.左右 else (e.樹, ('數', F(0)))
            out.append(f"行{e.行號}｜{e.原文.split(' #')[0].strip()}｜{_印(左)} = {_印(右)}｜（含未知 {'、'.join(sorted((v for v in e.變們 if v not in 知)))}，代入所求）")
    for i, (組, 新) in enumerate(步們):
        if i not in 要:
            continue
        頭 = '聯立 ' if len(組) > 1 else ''
        for j, e in enumerate(組):
            左, 右 = e.左右 if e.左右 else (e.樹, ('數', F(0)))
            尾 = f"｜∴ {'，'.join((f'{v} = {知[v]}' for v in 新))}" if j == len(組) - 1 else ''
            out.append(f"{頭}行{e.行號}｜{e.原文.split(' #')[0].strip()}｜{_印(左)} = {_印(右)}{尾}")
    return out

def _明示子拍所求(表, 問):
    s = 問['式']
    if not re.search('@\\s*t\\d+\\.\\d+', s):
        return None
    m = re.fullmatch('\\s*([^\\s.@]+)\\.([^\\s.@]+)\\s*@\\s*t(\\d+)\\.(\\d+)\\s*', s)
    if not m or len(表['問們']) != 1 or 問['世界'] or 表['背景']:
        raise 拒('子拍所求目前只收單格實際世界')
    a, o, tick, sub = m.groups()
    tick, sub = (int(tick), int(sub))
    if tick <= 0 or sub <= 0 or a not in 表['名們'] or (o not in 表['名們']):
        raise 拒('子拍所求格或時點未定')
    if any(({'起始0', '常識標', '可負'} & n['標'] for n in 表['名們'].values())):
        raise 拒('子拍所求需明示初態及物品屬性')
    if any(('【預設】' in L.原文 for L in 表['行們'])):
        raise 拒('子拍所求不採推測初態')
    cells = set()
    groups = {}
    endpoints = set()

    def cell(x, y):
        if x == '外' or x not in 表['名們'] or y not in 表['名們'] or ('.' in x) or ('.' in y):
            raise 拒('子拍帳戶未綁定')
        tags = 表['名們'][y]['標']
        if not ({'可數', '不可分'} <= tags or '可分' in tags) or {'可分', '不可分'} <= tags or {'可數', '不可數'} <= tags:
            raise 拒('子拍物品屬性不明')
        return (x, y)

    def qty(s):
        e = 讀式(s, 表)
        v = e[1] if e[0] == '數' else 表['量們'].get(e[1], {}).get('值') if e[0] == '量' else None
        if v is None or v < 0 or v.denominator != 1 or ('@' in s):
            raise 拒('子拍只收明示非負整數量')
    for L in 表['行們']:
        if L.世界 or len(L.參) != 3 or L.型 not in {'量', '移轉', '移動'}:
            raise 拒('子拍事件範圍外')
        p = L.參
        if L.型 == '量':
            if L.時 != 0 or L.子 is not None:
                raise 拒('子拍只收期初觀測')
            k = cell(*p[:2])
            qty(p[2])
            if k in cells:
                raise 拒('重複期初量')
            cells.add(k)
        else:
            if L.時 <= 0:
                raise 拒('子拍事件須晚於期初')
            ends = re.split('\\s*(?:->|→)\\s*', p[0])
            qty(p[2])
            if len(ends) != 2 or ends[0] == ends[1]:
                raise 拒('子拍事件端點')
            endpoints.update((cell(x, p[1]) for x in ends if x != '外'))
            groups.setdefault(L.時, []).append(L.子)
    if not endpoints <= cells or (a, o) not in cells:
        raise 拒('子拍缺期初量')
    for t, seq in groups.items():
        if len(seq) > 1 and (None in seq or len(set(seq)) != len(seq)) or any((x is not None and x <= 0 for x in seq)):
            raise 拒('子拍順序缺失或重複')
    if sub not in groups.get(tick, []):
        raise 拒('未找到指定子拍')
    return ('格', a, o, (tick, sub))

def _問一(表, 問, 方程們, 變資訊, 移轉值們, 檢查們, 起始候選, 查格):
    w = 問['世界']
    末時 = max([L.時 for L in 表['行們'] if L.世界 in ('', w)] or [0])
    s = 問['式']
    不等 = re.match('^(最小整數|最大整數)\\s+(\\w+)\\s*[:：]\\s*(.+?)\\s*(>=|<=|≥|≤)\\s*(.+)$', s)

    def 解樹(n):
        k = n[0]
        if k == '數':
            return n
        if k == '量':
            return ('變', n[1]) if 表['量們'][n[1]]['值'] is None else ('數', 表['量們'][n[1]]['值'])
        if k == '格':
            return ('變', 查格[w](n[1] + '.' + n[2], 末時 if n[3] is None else n[3]))
        if k == '實':
            raise 拒(f'問句的「{n[1]}」是實體，要寫 實體.什麼')
        if k == '負':
            return ('負', 解樹(n[1]))
        return (k, 解樹(n[1]), 解樹(n[2]))
    if 不等:
        取, n名 = (不等.group(1), 不等.group(2))
        左, 右 = (解樹(讀式(不等.group(3), 表)), 解樹(讀式(不等.group(5), 表)))
        樹 = ('-', 左, 右) if 不等.group(4) in ('>=', '≥') else ('-', 右, 左)
    else:
        子拍 = _明示子拍所求(表, 問)
        樹 = 解樹(子拍 if 子拍 is not None else 讀式(s, 表))
    目標變 = set(_變們(樹))

    def 驗聯立限制(線, 知):
        for A, B, 向, L in 檢查們:
            try:
                差 = _lin(('-', A, B), 知)
            except 非線性:
                continue
            if 帳.是常數(差):
                continue
            解差 = 帳.化簡所求(線, 差)
            if 解差['狀態'] == '唯一':
                差值 = 解差['式'][None]
                if 差值 <= 0 if 向 == '大' else 差值 >= 0:
                    return f'第{L.號}行 比較 {向} 不成立（聯立後差為 {差值}）'
        return None

    def 試(預設):
        加 = [式子(('-', ('變', v), ('數', F(0))), 0, '常識預設 起始0') for v in 預設]
        r = _解(方程們 + 加)
        if r is None:
            return (None, '方程矛盾')
        知, 線 = r
        if 檢查們 and (衝突 := 驗聯立限制(線, 知)):
            return (None, 衝突)

        def 通用(舊值, 舊因):
            if 不等 or (舊值 is None and 預設):
                return None
            import 通用求解
            return 通用求解.核對([e.樹 for e in 方程們 + 加 if e.種 == '方程'], 樹, 舊值, 舊因)

        def 舊不答(因0):
            k = 通用(None, 因0)
            if k and k['判'] == '新答':
                知2 = dict(知, **k['知'])
                因2 = _守(知2, 變資訊, 移轉值們, 檢查們, 表, 目標變)
                if 因2:
                    return (None, f'{因2}（通用求解）')
                return ((k['值'], 知2, 預設), None)
            return (None, 因0)
        try:
            f = _lin(樹, 知)
        except 非線性:
            return 舊不答('所求是兩個未知相乘（非線性），解不出')
        rr = 帳.化簡所求(線, f)
        剩 = {k: x for k, x in rr['式'].items() if k is not None and x}
        if 不等 and set(剩) != {n名}:
            return (None, f'不等式除了 {n名} 還缺：{sorted(set(剩) - {n名})}')
        if not 不等 and rr['狀態'] != '唯一':
            return 舊不答('未定：還缺 ' + '、'.join(sorted(剩)))
        if not 不等:
            k = 通用(rr['式'][None], None)
            if k and k['判'] == '拒':
                return (None, k['因'])
        因 = _守(知, 變資訊, 移轉值們, 檢查們, 表, 目標變)
        if 因:
            return (None, 因)
        if not 不等 and rr['式'][None].denominator != 1:
            try:
                原式 = _lin(樹, {})
            except 非線性:
                原式 = {}
            if 目標變 and 原式 and all((k.denominator == 1 for k in 原式.values())) and all(({'可數', '不可分'} <= 表['名們'].get(變資訊.get(v), {}).get('標', set()) for v in 目標變)):
                return (None, f"可數不可分的合計或差應是整數，得到 {rr['式'][None]}")
        if 不等:
            try:
                值 = 不等式模.取邊界(rr['式'][None], 剩[n名], '小' if 取 == '最小整數' else '大', 整=True)
            except Exception as ex:
                return (None, f'取邊界拒：{ex}')
            問['_化簡'] = f"{rr['式'][None]} + {剩[n名]}×{n名}"
            return ((值, 知, 預設), None)
        return ((rr['式'][None], 知, 預設), None)
    結, 因 = 試([])
    if 結 is None and 因.startswith(('未定', '不等式除了')):
        守因 = None
        for k in range(1, len(起始候選) + 1):
            for 組 in itertools.combinations(起始候選, k):
                結, 因2 = 試(list(組))
                if 結 is not None:
                    break
                if not 因2.startswith(('未定', '不等式除了')) and 守因 is None:
                    守因 = f"{因2}（在常識預設 {'、'.join(組)} = 0 之下）"
            if 結 is not None:
                break
        if 結 is None and 守因:
            因 = 守因
    if 結 is None:
        return {'問': 問['原文'], '判': '未定' if 因.startswith(('未定', '不等式除了')) else '拒', '值': None, '拒因': 因, '鏈': [], '推測': []}
    值, 知, 預設 = 結
    if 不等:
        目標變 |= {n名}
    鏈 = _鏈(方程們, 知, 目標變, 預設)
    鏈.append(f"問｜{問['原文']}｜" + (f"{取} {n名}：{_印(樹)} ≥ 0 ⇒ {問.get('_化簡')} ≥ 0 ⇒ {n名} = {值}（比較.不等式.取邊界）" if 不等 else f'{_印(樹)} = {值}'))
    return {'問': 問['原文'], '判': '答', '值': 值, '拒因': None, '鏈': 鏈, '推測': [f'{v} 起始預設 0' for v in 預設]}

def _同拍排法(組, 表):
    前筆 = {}
    前序 = {}
    for i, (行, 甲, 乙, 物, 值, _) in enumerate(組):
        if 值[0] != '量':
            continue
        定值 = 表['量們'].get(值[1], {}).get('值')
        if 定值 is None:
            continue
        鍵 = (行.世界, 甲, 乙, 物, 定值)
        if 鍵 in 前筆:
            前序[i] = 前筆[鍵]
        前筆[鍵] = i

    def 排(剩, 已排):
        if not 剩:
            yield 已排
            return
        for i in sorted(剩):
            if 前序.get(i) not in 剩:
                yield from 排(剩 - {i}, 已排 + (組[i],))
    yield from 排(set(range(len(組))), ())

def _同拍組(表):
    移們, _ = _展開(表)
    組們 = {}
    for x in 移們:
        組們.setdefault(x[0].時, []).append(x)
    out = []
    for t, xs in sorted(組們.items()):
        if len(xs) >= 2 and any((_有格(x[4]) for x in xs)) and (not all((x[0].子 is not None for x in xs))):
            out.append(xs)
    return (移們, out)

def _移動移轉並存(表):

    def 端(L):
        try:
            甲, 乙 = re.split('->|→', L.參[0])
        except (ValueError, IndexError, AttributeError):
            return (set(), None)
        實 = {x.strip().split('.隨身')[0].strip() for x in (甲, 乙)} - {'外', '外界', ''}
        return (實, L.參[1].strip() if len(L.參) > 1 else None)
    動, 轉 = (set(), set())
    for L in 表.get('行們', []):
        if L.型 in ('移動', '移轉'):
            實們, 物 = 端(L)
            (動 if L.型 == '移動' else 轉).update(((e, 物) for e in 實們))
    共 = sorted(動 & 轉)
    return f'{共[0][0]}·{共[0][1]}' if 共 else ''

def 模擬(文字或表, 覆寫=None):
    表 = 讀表(文字或表) if isinstance(文字或表, str) else 文字或表
    for k, v in (覆寫 or {}).items():
        表['量們'][k]['值'] = F(v)
    if 表.get('整除們'):
        表 = dict(表, 量們={k: dict(v) for k, v in 表['量們'].items()}, 行們=list(表['行們']), 整除們=list(表['整除們']))
        因 = _整除定(表)
        if 因:
            return [{'問': 問['原文'], '判': '拒', '值': None, '拒因': 因, '鏈': [], '推測': []} for 問 in 表['問們']]
    if (並 := _移動移轉並存(表)) and os.environ.get('因果模擬_移動移轉並存讓位', '1') != '0':
        因 = f'移動與移轉並存（{並}），移轉連帶位置未實作'
        return [{'問': 問['原文'], '判': '拒', '值': None, '拒因': 因, '鏈': [], '推測': []} for 問 in 表['問們']]
    for L in 表.get('行們', []):
        if L.型 in ('移轉', '移動') and L.參:
            兩 = [x.strip().split('.隨身')[0].strip() for x in re.split('->|→', str(L.參[0]))]
            if len(兩) == 2 and 兩[0] == 兩[1] and (兩[0] not in ('外', '外界', '')):
                return [{'問': 問['原文'], '判': '拒', '值': None, '拒因': f'移轉給自己（{兩[0]}→{兩[0]}）＝讀錯', '鏈': [], '推測': []} for 問 in 表['問們']]
    移們, 組們 = _同拍組(表)

    def 鍵(x):
        return (x[0].號, x[1], x[2], x[3])
    候選序們 = [dict()]
    if 組們:
        排們 = [list(itertools.islice(_同拍排法(g, 表), 25)) for g in 組們]
        候選序們 = []
        for 組合 in itertools.product(*排們):
            d = {}
            for 排 in 組合:
                for i, x in enumerate(排):
                    d[鍵(x)] = (0, i)
            候選序們.append(d)
            if len(候選序們) > 24:
                break
    未驗完 = len(候選序們) > 24
    全部 = []
    for 序鍵 in 候選序們[:24]:
        展, 關 = _展開(表)
        序 = {id(x): 序鍵.get(鍵(x), (x[0].子 or 0, i)) for i, x in enumerate(展)}
        建 = _建(表, 展, 關, 序)
        結們 = []
        for 問 in 表['問們']:
            try:
                結們.append(_問一(表, 問, *建))
            except 拒 as ex:
                結們.append({'問': 問['原文'], '判': '拒', '值': None, '拒因': str(ex), '鏈': [], '推測': []})
        描 = '；'.join((f't{g[0][0].時}：' + ' 先 '.join((f'{x[1]}→{x[2]}' for x in sorted(g, key=lambda x: 序鍵[鍵(x)]))) for g in 組們)) if 組們 else ''
        全部.append((描, 結們))
    if len(全部) == 1:
        return 全部[0][1]
    out = []
    for qi in range(len(表['問們'])):
        值們 = [(描, 結們[qi]) for 描, 結們 in 全部]
        異 = {r['值'] for _, r in 值們}
        r = dict(值們[0][1])
        if len(異) > 1:
            r['判'] = '歧義'
            r['值'] = None
            r['候選'] = [(描, x['值'], x['判']) for 描, x in 值們]
            r['拒因'] = '同拍事件順序沒指定，順序不同答案不同（補上 t1.1／t1.2 明示順序）'
        elif 未驗完:
            r.update(判='拒', 值=None, 鏈=[], 推測=[], 拒因='同拍順序未驗完，只試了24種，請明示事件先後')
        elif r['判'] != '拒':
            r['推測'] = r.get('推測', []) + ['同拍順序不影響答案']
        out.append(r)
    return out

def 所問用到的表(文字: str) -> str | None:
    原們 = 文字.splitlines()
    表 = 讀表(文字)
    用 = {問['號'] for 問 in 表['問們']}

    def 走(問文: str) -> bool:
        結們 = 模擬(問文)
        for r in 結們:
            用.update((int(m[1]) for s in r['鏈'] if (m := re.match('(?:聯立 )?行(\\d+)｜', s)) and 0 < int(m[1]) <= len(原們)))
        return bool(結們) and all((r['判'] == '答' for r in 結們))
    if not 走(文字):
        return None
    無問 = ['' if n in 用 and re.match('\\s*問\\s', s) else s for n, s in enumerate(原們, 1)]
    while True:
        字們 = {w for n in 用 for w in re.findall('\\w+', re.split('\\s#', 原們[n - 1])[0])}
        新 = {d['號'] for d in (*表['量們'].values(), *表['名們'].values()) if d['號'] not in 用 and re.match('\\s*[名量]\\s+(\\w+)', 原們[d['號'] - 1]) and (re.match('\\s*[名量]\\s+(\\w+)', 原們[d['號'] - 1])[1] in 字們)}
        除們 = [d for d in 表['整除們'] if d['號'] not in 用 and {d['商'], d['餘'], d['進']} & 字們]
        if not 新 and (not 除們):
            return '\n'.join((s for n, s in enumerate(原們, 1) if n in 用))
        用 |= 新 | {d['號'] for d in 除們}
        for d in 除們:
            for 式 in (d['總'], d['每份']):
                走('\n'.join([*無問, f'問 {式}']))

def 完整順序帳(文字):
    import hashlib
    out = {'scope': 'native_explicit_order_v0', 'table_sha256': hashlib.sha256(文字.encode()).hexdigest() if type(文字) is str else None, 'branch': 'actual', 'complete': False, 'ledger': [], 'events': [], 'status': 'unverified', 'answer_authorized': False, 'source_semantics_verified': False}
    try:
        if type(文字) is not str or not 0 < len(文字) <= 100000 or len(文字.splitlines()) > 256:
            raise 拒('帳表範圍')
        if '【預設】' in 文字:
            raise 拒('不採預設初態')
        decl = set()
        for raw in 文字.splitlines():
            m = re.match('^\\s*(名|量)\\s+([^=]+)=', raw)
            if m:
                key = (m[1], m[2].strip())
                if key in decl:
                    raise 拒('重複宣告')
                decl.add(key)
        p = 讀表(文字)
        names = p['名們']
        amounts = p['量們']
        rows = p['行們']
        if p['背景'] or '外' in names or set(names) & set(amounts) or any((r.世界 for r in rows)) or any((q['世界'] for q in p['問們'])):
            raise 拒('只收單一實際世界')
        if any(({'起始0', '常識標', '可負'} & n['標'] for n in names.values())):
            raise 拒('初態或屬性未明')
        initial = {}
        groups = {}
        endpoint_cells = set()

        def cell(a, o):
            if a == '外' or a not in names or o not in names or any((c in a + o for c in '.@#')) or (a in amounts) or (o in amounts):
                raise 拒('未定帳戶')
            tags = names[o]['標']
            if not ('可分' in tags or {'可數', '不可分'} <= tags) or {'可分', '不可分'} <= tags or {'可數', '不可數'} <= tags or ('不可數' in tags):
                raise 拒('物性未明或矛盾')
            return a + '.' + o

        def amount_tree(n, allow_cell):
            k = n[0]
            if k == '數':
                return
            if k == '量':
                if n[1] not in amounts or amounts[n[1]]['值'] is None:
                    raise 拒('事件量未明')
                return
            if k == '格' and allow_cell and (len(n) == 4) and (n[3] is None):
                endpoint_cells.add(cell(n[1], n[2]))
                return
            if k == '負':
                amount_tree(n[1], allow_cell)
                return
            if k in ('+', '-', '*', '/'):
                amount_tree(n[1], allow_cell)
                amount_tree(n[2], allow_cell)
                return
            raise 拒('量式超出已知當下狀態')
        for r in rows:
            if len(r.參) != 3 or r.型 not in {'量', '移轉', '移動'}:
                raise 拒('事件類型未支援')
            a = r.參
            if '@' in a[2]:
                raise 拒('量式時點引用未支援')
            e = 讀式(a[2], p)
            if r.型 == '量':
                if r.時 != 0 or r.子 is not None:
                    raise 拒('非期初觀測')
                k = cell(a[0], a[1])
                if k in initial:
                    raise 拒('重複期初')
                amount_tree(e, False)
                initial[k] = r.號
            else:
                if r.時 <= 0 or (r.子 is not None and r.子 <= 0):
                    raise 拒('事件時點未支援')
                ends = re.split('\\s*(?:->|→)\\s*', a[0])
                if len(ends) != 2 or ends[0] == ends[1]:
                    raise 拒('移轉端點未支援')
                endpoint_cells.update((cell(x, a[1]) for x in ends if x != '外'))
                amount_tree(e, True)
                groups.setdefault(r.時, []).append(r.子)
        if not initial or not endpoint_cells <= set(initial):
            raise 拒('缺明示期初')
        if len(initial) > 24 or sum(map(len, groups.values())) > 32:
            raise 拒('帳本預算未支援')
        if any((len(g) > 1 and (None in g or len(set(g)) != len(g)) for g in groups.values())):
            raise 拒('同拍順序未明或重複；不宣稱已窮舉')
        move, rel = _展開(p)
        capture = []
        order = {id(x): (x[0].子 or 0, i) for i, x in enumerate(move)}
        eq, info, mov, checks, defaults, lookup = _建(p, move, rel, order, 帳收=capture)
        if len(capture) != len(move) or len(move) != sum(map(len, groups.values())):
            raise 拒('事件帳覆蓋未明')
        solved = _解(eq)
        if solved is None:
            raise 拒('方程矛盾')
        know, _ = solved
        why = _守(know, info, mov, checks, p)
        if why:
            raise 拒(why)
        if any((not 帳.是常數((f := _lin(e.樹, know))) or f[None] != 0 for e in eq)):
            raise 拒('方程未完全核實')
        cur = {k: lookup[''](k, 0) for k in initial}

        def vals(v):
            if any((x not in know for x in v.values())):
                raise 拒('狀態未明')
            return {k: str(know[x]) for k, x in sorted(v.items())}
        ledger = [{'tick': 0, 'suborder': 0, 'stocks': vals(cur), 'source_lines': sorted(initial.values())}]
        events = []
        for ev in capture:
            if ev['world'] != '' or not ev['updates']:
                raise 拒('分支或空事件未明')
            before = vals(cur)
            prior = dict(cur)
            x = _lin(ev['amount_tree'], know)
            if not 帳.是常數(x) or x[None] < 0:
                raise 拒('事件量未定')
            amount = x[None]
            for k, old, new, sign in ev['updates']:
                if cur.get(k) != old or new not in know or know[new] != know[old] + sign * amount:
                    raise 拒('原子更新未核實')
                if sign < 0 and know[old] < amount:
                    raise 拒('事件資源不足')
                if {'可數', '不可分'} <= names[k.split('.', 1)[1]]['標'] and amount.denominator != 1:
                    raise 拒('不可分物量非整數')
                cur[k] = new
            after = vals(cur)
            events.append({'tick': ev['tick'], 'suborder': ev['suborder'], 'source_lines': [ev['line']], 'source_text': ev['text'], 'source': ev['source'], 'destination': ev['destination'], 'item': ev['item'], 'amount': str(amount), 'before': before, 'after': after, 'before_versions': prior, 'after_versions': dict(cur), 'status': 'ok'})
            ledger.append({'tick': ev['tick'], 'suborder': ev['suborder'], 'stocks': after, 'source_lines': [ev['line']]})
        out.update(status='known', complete=True, ledger=ledger, events=events, initial_sources=initial, order_scope='one_explicit_branch', events_expected=len(move))
    except (拒, 非線性, ValueError, TypeError, KeyError, IndexError, AttributeError, ZeroDivisionError) as e:
        out['reason'] = str(e) or type(e).__name__
    return out
ARITY = {'量': 4, '移轉': 5, '移動': 5, '比較': 6, '加總': 3, '經過': 3, '重複': 3, '問': 1, '名': 3, '取分': 5, '率': 5, '積': 5, '整除': 7}

def 螺旋式(L):
    t = f't{L.時}' + (f'.{L.子}' if L.子 else '')
    p = [x.replace(' ', '') for x in L.參]
    if L.型 in 狀態事件:
        甲, 乙 = re.split('->|→', p[0])
        s = f'({L.型} {t} {甲} {乙} {p[1]} {p[2]})'
    elif L.型 == '比較':
        結 = p[3]
        m = re.match('^(差|倍)(.+)$', 結)
        s = f'(比較 {t} {p[0]} {p[1]} {p[2]} {m.group(1)} {m.group(2)})' if m else f'(比較 {t} {p[0]} {p[1]} {p[2]} 序 {結})'
    elif L.型 == '加總':
        s = f"(加總 {t} {p[0]} (部 {' '.join(p[1:])}))"
    elif L.型 == '量':
        s = f'(量 {t} {p[0]} {p[1]} {p[2]})'
    elif L.型 == '整除':
        s = f"(整除 {t} {' '.join((p + ['_'] * 6)[:6])})"
    else:
        s = f"({L.型} {t} {' '.join(p)})"
    return f'(若 {L.世界} {s})' if L.世界 else s

def 編倉鼠(表):
    import 因果模擬倉鼠
    return 因果模擬倉鼠.編倉鼠(表)

def 印(結們):
    out = []
    for r in 結們:
        out.append(f"■ {r['問']} → {r['判']} {(r['值'] if r['值'] is not None else '')} {('｜' + r['拒因'] if r.get('拒因') else '')}")
        for c in r.get('候選', []) or []:
            out.append(f'   候選：{c[0]} → {c[1]}')
        out += ['   ' + x for x in r['鏈']]
        if r.get('推測'):
            out.append('   推測：' + '；'.join(r['推測']))
    return '\n'.join(out)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding='utf-8') as f:
            print(印(模擬(f.read())))
