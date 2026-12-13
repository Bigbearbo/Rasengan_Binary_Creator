# -*- coding: utf-8 -*-
import itertools
import os
import re
import subprocess
import sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
詞層 = '__internal__/詞層'
for _p in (HERE, 詞層):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import 因果模擬 as CS
import 詞表 as W
import 組譯 as A
import 參考 as R
EXE = os.path.join(詞層, 'word_run.exe')
無窗 = 134217728
聯立上限 = None

def _聯立上限():
    if 聯立上限 is not None:
        return 聯立上限
    return 4 if os.environ.get('聯立五元', '1') in ('0', 'false', 'False') else 5
螺旋宣告 = {'名': '因果模擬倉鼠（事實表 → 倉鼠詞程式；VM 算、VM 守門）', '種類': '倉鼠執行層 VM 版（參考版＝因果模擬.py）', '檔': '語法模組\\因果模擬倉鼠.py', '寫': ['量', '式常', '式加', '式減', '式乘', '式除', '方程', '反解一次', '減積', '核等', '比跳', '整數守門', '式進位', '式捨去', '交值'], '守': ['移轉值 ≥ 0', '格值 ≥ 0（可負除外）', '可數不可分 整數', '比較 大／小', '多餘方程 核等'], '註': '#423 第二任；驗收 測試_因果模擬倉鼠.py（VM＝參考版 逐題）'}

def _變們(n):
    return set(CS._變們(n))

def _零折(n):
    k = n[0]
    if k in ('數', '變'):
        return n
    if k == '負':
        a = _零折(n[1])
        return ('數', F(0)) if a == ('數', F(0)) else ('負', a)
    a, b = (_零折(n[1]), _零折(n[2]))
    if k == '*' and (a == ('數', F(0)) or b == ('數', F(0))):
        return ('數', F(0))
    if k == '/' and a == ('數', F(0)) and (b[0] == '數') and (b[1] != 0):
        return ('數', F(0))
    return (k, a, b)

def _零折方程們(方程們):
    if os.environ.get('退化式未定', '1') in ('0', 'false', 'False'):
        return 方程們
    out = []
    for e in 方程們:
        樹 = _零折(e.樹)
        if 樹 == e.樹:
            out.append(e)
            continue
        左右 = tuple((_零折(x) for x in e.左右)) if e.左右 else e.左右
        out.append(CS.式子(樹, e.行號, e.原文, 左右, e.種))
    return out

def _次(n, 未):
    k = n[0]
    if k == '數':
        return 0
    if k == '變':
        return 1 if n[1] in 未 else 0
    if k == '負':
        return _次(n[1], 未)
    a, b = (_次(n[1], 未), _次(n[2], 未))
    if k in '+-':
        return max(a, b)
    if k == '*':
        return a + b
    if k == '/':
        return 99 if b else a
    return 99

def 規劃(方程們, 預設們=(), 參=None):
    已 = set(預設們)
    步們, 剩 = ([], list(方程們))
    依參 = set()

    def 走(可參):
        進總 = False
        while True:
            進 = False
            知 = 已 | ({參} if 可參 and 參 else set())
            for e in list(剩):
                缺 = e.變們 - 知 - 已
                if len(缺) == 1:
                    v = next(iter(缺))
                    if _次(e.樹, {v}) == 1:
                        if e.變們 & (依參 | {參}) - {None}:
                            if not 可參:
                                continue
                            依參.add(v)
                        步們.append(('解', e, v))
                        已.add(v)
                        剩.remove(e)
                        進 = 進總 = True
            if 進:
                continue
            候 = [e for e in 剩 if e.變們 - 知 and _次(e.樹, e.變們 - 知) <= 1 and (可參 or not e.變們 & (依參 | {參}) - {None})][:20]
            for k in range(2, _聯立上限() + 1):
                for 組 in itertools.combinations(候, k):
                    未 = set().union(*(e.變們 - 知 for e in 組))
                    if len(未) == k and all((_次(e.樹, 未) <= 1 for e in 組)):
                        vs = sorted(未)
                        if any((e.變們 & (依參 | {參}) - {None} for e in 組)):
                            依參.update(vs)
                        步們.append(('聯', list(組), vs))
                        已.update(vs)
                        for e in 組:
                            剩.remove(e)
                        進 = 進總 = True
                        break
                if 進:
                    break
            if not 進:
                return 進總
    走(False)
    if 參:
        走(True)
    for e in 剩:
        if not e.變們 - 已 and (not e.變們 & (依參 | {參}) - {None}):
            步們.append(('核', e))
    return (步們, 已, 依參)

class 編器:

    def __init__(self):
        self.格, self.格號 = ([], {})
        self.常數, self.常號 = ([], {})
        self.程式 = []
        self.備忘 = {}
        self.零 = self.常格(F(0))
        self.一 = self.常格(F(1))
        self.暫 = 0

    def 格位(self, 名):
        if 名 not in self.格號:
            self.格號[名] = len(self.格)
            self.格.append(名)
        return self.格號[名]

    def 新暫(self, 提示='暫'):
        self.暫 += 1
        return self.格位(f'{提示}{self.暫}')

    def 常(self, v):
        v = F(v)
        if v not in self.常號:
            self.常號[v] = len(self.常數)
            self.常數.append(v)
        return self.常號[v]

    def 詞(self, 名, *參):
        self.程式.append([W.詞號[名], *參])
        return len(self.程式) - 1

    def 常格(self, v):
        k = ('常', F(v))
        if k not in self.備忘:
            c = self.格位(f'數{F(v)}')
            self.詞('式常', c, self.常(v))
            self.備忘[k] = c
        return self.備忘[k]

    def 式(self, n, 代, 到=None):
        k = n[0]
        if k == '數':
            c = self.常格(n[1])
            if 到 is not None:
                self.詞('方程', 到, c)
                return 到
            return c
        if k == '變':
            c = 代[n[1]]
            if 到 is not None and 到 != c:
                self.詞('方程', 到, c)
                return 到
            return c
        鍵 = (repr(self._代入(n, 代)),)
        if 到 is None and 鍵 in self.備忘:
            return self.備忘[鍵]
        if k == '負':
            a = self.式(n[1], 代)
            r = 到 if 到 is not None else self.新暫()
            self.詞('式減', r, self.零, a)
        else:
            a, b = (self.式(n[1], 代), self.式(n[2], 代))
            r = 到 if 到 is not None else self.新暫()
            self.詞({'+': '式加', '-': '式減', '*': '式乘', '/': '式除'}[k], r, a, b)
        if 到 is None:
            self.備忘[鍵] = r
        return r

    def _代入(self, n, 代):
        if n[0] == '變':
            return ('格', 代[n[1]])
        if n[0] == '數':
            return n
        return (n[0],) + tuple((self._代入(c, 代) if isinstance(c, tuple) else c for c in n[1:]))

    def 拒門(self, 因):
        c = self.格位(f'拒:{因}')
        self.詞('式常', c, self.常(0))
        return c

    def 守非負(self, c, 因):
        g = self.拒門(因)
        k = len(self.程式)
        self.詞('比跳', self.零, c, self.常(k + 2))
        self.詞('核等', self.新暫('核'), g, self.一)

    def 守比(self, a, b, 向, 因):
        if 向 == '小':
            a, b = (b, a)
        g = self.拒門(因)
        k = len(self.程式)
        self.詞('比跳', a, b, self.常(k + 2))
        self.詞('比跳', self.零, self.零, self.常(k + 3))
        self.詞('核等', self.新暫('核'), g, self.一)

    def 編果(self):
        return {'格': self.格, '常數': self.常數, '程式': self.程式}

def _編步(g, 步, 代, 改名=lambda v: v):
    if 步[0] == '解':
        e, v = (步[1], 步[2])
        vc = g.格位(改名(v))
        左右 = e.左右
        if 左右:
            for 甲, 乙 in (左右, 左右[::-1]):
                if 甲 == ('變', v) and v not in _變們(乙):
                    g.式(乙, 代, 到=vc)
                    代[v] = vc
                    return
        c0 = g.式(e.樹, {**代, v: g.零})
        c1 = g.式(e.樹, {**代, v: g.一})
        係 = g.新暫('係')
        g.詞('式減', 係, c1, c0)
        g.詞('反解一次', vc, g.零, 係, c0)
        代[v] = vc
    elif 步[0] == '聯':
        組, vs = (步[1], 步[2])
        n = len(vs)
        M = []
        結構 = []
        for e in 組:
            c0 = g.式(e.樹, {**代, **{u: g.零 for u in vs}})
            列 = []
            for j, u in enumerate(vs):
                if u in e.變們:
                    cj = g.式(e.樹, {**代, **{w: g.一 if w == u else g.零 for w in vs}})
                    a = g.新暫('係')
                    g.詞('式減', a, cj, c0)
                    列.append(a)
                else:
                    列.append(None)
            右 = g.新暫('右')
            g.詞('式減', 右, g.零, c0)
            M.append(列 + [右])
            結構.append({j for j in range(n) if 列[j] is not None})
        用 = set()
        主 = {}
        for j in range(n):
            p = next((i for i in range(n) if i not in 用 and j in 結構[i]), None)
            if p is None:
                raise CS.拒(f'聯立塊結構奇異（{vs}）')
            用.add(p)
            主[j] = p
            for i in range(n):
                if i == p or j not in 結構[i]:
                    continue
                f = g.新暫('因')
                g.詞('式除', f, M[i][j], M[p][j])
                for jj in list(結構[p]) + [n]:
                    if jj == j:
                        continue
                    前 = M[i][jj] if M[i][jj] is not None else g.零
                    新 = g.新暫('消')
                    g.詞('減積', 新, 前, f, M[p][jj])
                    M[i][jj] = 新
                    if jj < n:
                        結構[i].add(jj)
                M[i][j] = None
                結構[i].discard(j)
        for j, u in enumerate(vs):
            p = 主[j]
            vc = g.格位(改名(u))
            g.詞('式除', vc, M[p][n], M[p][j])
            代[u] = vc
    elif 步[0] == '核':
        e = 步[1]
        左, 右 = e.左右 if e.左右 else (e.樹, ('數', F(0)))
        g.詞('核等', g.新暫('核'), g.式(左, 代), g.式(右, 代))

def _目標樹(表, 問, 查格):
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
            raise CS.拒(f'問句的「{n[1]}」是實體，要寫 實體.什麼')
        if k == '負':
            return ('負', 解樹(n[1]))
        return (k, 解樹(n[1]), 解樹(n[2]))
    if 不等:
        左, 右 = (解樹(CS.讀式(不等.group(3), 表)), 解樹(CS.讀式(不等.group(5), 表)))
        樹 = ('-', 左, 右) if 不等.group(4) in ('>=', '≥') else ('-', 右, 左)
        return (樹, ('小' if 不等.group(1) == '最小整數' else '大', 不等.group(2)))
    return (解樹(CS.讀式(s, 表)), None)

def 編一(表, 建, 樹, 不等, 預設們):
    方程們, 變資訊, 移轉值們, 檢查們, 起始候選, 查格 = 建
    n名 = 不等[1] if 不等 else None
    步們, 已, 依參 = 規劃(方程們, 預設們, n名)
    目標變 = _變們(樹)
    缺 = 目標變 - 已 - ({n名} if n名 else set())
    自由 = None
    if 缺 and (not 不等):
        候 = sorted({v for e in 方程們 for v in e.變們} - 已, key=lambda v: (not v.endswith('@t0'), v))[:10]
        for c in 候:
            步2, 已2, 依2 = 規劃(方程們, 預設們, c)
            if 目標變 - 已2 - {c}:
                continue
            用 = {id(s[1]) for s in 步2 if s[0] in ('解', '核')} | {id(e) for s in 步2 if s[0] == '聯' for e in s[1]}
            if any((id(e) not in 用 and e.變們 <= 已2 | {c} and e.變們 & (依2 | {c}) for e in 方程們)):
                continue
            步們, 已, 依參, 自由 = (步2, 已2, 依2, c)
            break
        缺 = 目標變 - 已 - ({自由} if 自由 else set())
    if 缺:
        return (None, '未定：還缺 ' + '、'.join(sorted(缺)))
    if n名 and n名 in 已:
        return (None, f'不等式的 {n名} 被方程定死了')
    g = 編器()
    代 = {}
    for v in 預設們:
        c = g.格位(v)
        g.詞('量', c, g.常(0))
        代[v] = c
    for 步 in 步們:
        if 步[0] == '核' or not set([步[2]] if 步[0] == '解' else 步[2]) & 依參:
            _編步(g, 步, 代)
    if not 不等 and 自由:
        T = []
        for pv in (0, 1, 2):
            代2 = dict(代)
            代2[自由] = g.常格(F(pv))
            for 步 in 步們:
                if 步[0] != '核' and set([步[2]] if 步[0] == '解' else 步[2]) & 依參:
                    _編步(g, 步, 代2, 改名=lambda v, 尾=f'#p{pv}': v + 尾)
            T.append(g.式(樹, 代2))
        核格 = g.格位(f'自由核:{自由}')
        g.詞('方程', 核格, T[0])
        for t in T[1:]:
            g.詞('核等', g.新暫('核'), 核格, t)
        T[0] = 核格
    for vt, L in 移轉值們:
        if _變們(vt) <= set(代) and (not _變們(vt) & 依參):
            c = g.式(vt, 代)
            g.守非負(c, f'第{L.號}行 移轉值負')
            if L.型 == '移動' and {'可數', '不可分'} <= 表['名們'].get(L.參[1], {}).get('標', set()):
                g.詞('整數守門', c)
    for v in sorted(代):
        if v in 依參:
            continue
        什 = 變資訊.get(v)
        if 什 is None:
            q = 表['量們'].get(v)
            if q and '可負' not in q['註']:
                g.守非負(代[v], f'量 {v} 負')
            if q and '可數不可分' in q['註']:
                g.詞('整數守門', 代[v])
            continue
        標 = 表['名們'].get(什, {}).get('標', set())
        if '可負' not in 標:
            g.守非負(代[v], f'{v} 負')
            if '可數' in 標 and '不可分' in 標:
                g.詞('整數守門', 代[v])
    for Ab, Bb, 向, L in 檢查們:
        if _變們(Ab) | _變們(Bb) <= set(代) and (not (_變們(Ab) | _變們(Bb)) & 依參):
            g.守比(g.式(Ab, 代), g.式(Bb, 代), 向, f'第{L.號}行 比較{向}不成立')
    if not 不等 and 自由:
        g.詞('交值', T[0])
        return ({**g.編果(), '自由': 自由}, None)
    if not 不等:
        g.詞('交值', g.式(樹, 代))
        return (g.編果(), None)
    T = []
    for 值, 尾 in ((g.零, '#n0'), (g.一, '#n1')):
        代2 = dict(代)
        代2[n名] = 值
        for 步 in 步們:
            if 步[0] != '核' and set([步[2]] if 步[0] == '解' else 步[2]) & 依參:
                _編步(g, 步, 代2, 改名=lambda v, 尾=尾: v + 尾)
        T.append(g.式(樹, 代2))
    係 = g.新暫('係')
    g.詞('式減', 係, T[1], T[0])
    向 = 不等[0]
    門 = g.拒門('取邊界 方向不合')
    k = len(g.程式)
    if 向 == '小':
        g.詞('比跳', 係, g.零, g.常(k + 2))
    else:
        g.詞('比跳', g.零, 係, g.常(k + 2))
    g.詞('比跳', g.零, g.零, g.常(k + 3))
    g.詞('核等', g.新暫('核'), 門, g.一)
    邊 = g.格位(n名 + '邊界')
    g.詞('反解一次', 邊, g.零, 係, T[0])
    答 = g.格位(n名)
    g.詞('式進位' if 向 == '小' else '式捨去', 答, 邊)
    g.詞('交值', 答)
    return (g.編果(), None)

def 跑VM(編果):
    pkg = A.包(編果)
    out = subprocess.run([EXE], input=pkg, capture_output=True, text=True, encoding='utf-8', creationflags=無窗 if os.name == 'nt' else 0).stdout.strip()
    m = re.match('(ANS|REFUSE) (.+?) STEPS (\\d+)', out)
    r = {'判': m.group(1), '值': m.group(2), '步': int(m.group(3))} if m else {'判': 'ERR', '值': out, '步': 0}
    p = R.跑(編果)
    r['參考同'] = p['判'] == r['判'] and (r['判'] != 'ANS' or F(p['值']) == F(r['值']))
    try:
        r['回話'] = A.鼠說(編果, r)
    except Exception:
        r['回話'] = None
    return r

def 編倉鼠(文字或表, 覆寫=None, 懶=False):
    表 = CS.讀表(文字或表) if isinstance(文字或表, str) else 文字或表
    for k, v in (覆寫 or {}).items():
        表['量們'][k]['值'] = F(v)
    移們, 組們 = CS._同拍組(表)

    def 鍵(x):
        return (x[0].號, x[1], x[2], x[3])
    候選序們 = [dict()]
    if 組們:
        候選序們 = []
        for 組合 in itertools.product(*[list(itertools.permutations(g)) for g in 組們]):
            d = {}
            for 排 in 組合:
                for i, x in enumerate(排):
                    d[鍵(x)] = (0, i)
            候選序們.append(d)
            if len(候選序們) >= 24:
                break
    out = []
    for 序鍵 in 候選序們:
        展, 關 = CS._展開(表)
        序 = {id(x): 序鍵.get(鍵(x), (x[0].子 or 0, i)) for i, x in enumerate(展)}
        建 = CS._建(表, 展, 關, 序)
        建 = (_零折方程們(建[0]),) + tuple(建[1:])
        描 = '；'.join((f't{g[0][0].時}：' + ' 先 '.join((f'{x[1]}→{x[2]}' for x in sorted(g, key=lambda x: 序鍵[鍵(x)]))) for g in 組們)) if 組們 else ''
        各問 = []
        for 問 in 表['問們']:
            try:
                樹, 不等 = _目標樹(表, 問, 建[5])
            except CS.拒 as ex:
                各問.append({'問': 問['原文'], '試們': [], '未定因': None, '拒因': str(ex)})
                continue
            q = {'問': 問['原文'], '未定因': None, '拒因': None}
            for 名, e in 表['名們'].items():
                if '不可數' in e['標'] and (not any((t.startswith('單位=') for t in e['標']))) and any((re.search(f'(?<![\\w]){re.escape(名)}(?![\\w])', L.原文) for L in 表['行們'])):
                    q['拒因'] = f'{名} 不可數、題目沒寫單位' + ('【常識預設：名詞屬性】' if '常識標' in e['標'] else '')
                    break

            def 試(q=q, 建=建, 樹=樹, 不等=不等):
                出過 = False
                for k in range(0, len(建[4]) + 1):
                    for 組 in itertools.combinations(建[4], k):
                        try:
                            e, 因 = 編一(表, 建, 樹, 不等, list(組))
                        except CS.拒 as ex:
                            e, 因 = (None, str(ex))
                        if e is None:
                            q['未定因'] = q['未定因'] or 因
                            continue
                        if not e.get('自由'):
                            出過 = True
                        yield (list(組), e)
                    if k == 0 and 出過:
                        return
            q['試們'] = 試() if 懶 else list(試())
            各問.append(q)
        out.append((描, 各問))
    return out

def 模擬VM(文字或表, 覆寫=None):
    全 = 編倉鼠(文字或表, 覆寫, 懶=True)
    全部 = []
    for 描, 各問 in 全:
        結們 = []
        for q in 各問:
            if q['拒因']:
                結們.append({'問': q['問'], '判': '拒', '值': None, '拒因': q['拒因'], 'VM': []})
                continue
            結 = None
            守因 = None
            跑們 = []
            for 組, e in q['試們']:
                r = 跑VM(e)
                跑們.append((組, e, r))
                if r['判'] == 'ANS':
                    結 = {'問': q['問'], '判': '答', '值': F(r['值']), '拒因': None, '推測': [f'{v} 起始預設 0' for v in 組]}
                    break
                停因 = str(r['回話'] or r['值'])
                矛盾 = os.environ.get('退化式未定', '1') not in ('0', 'false', 'False') and '(矛盾 格' in 停因 and ('自由核' not in 停因)
                if e.get('自由') and '拒:' not in 停因 and (not 矛盾):
                    q['未定因'] = q['未定因'] or f"未定：所求依 {e['自由']}（VM 三點不等）"
                    continue
                守因 = 守因 or 停因 + (f"（在常識預設 {'、'.join(組)} = 0 之下）" if 組 else '')
                if e.get('自由') and (not 組):
                    break
            if 結 is None:
                if 守因:
                    結 = {'問': q['問'], '判': '拒', '值': None, '拒因': 守因}
                else:
                    結 = {'問': q['問'], '判': '未定', '值': None, '拒因': q['未定因']}
            結['VM'] = 跑們
            結們.append(結)
        全部.append((描, 結們))
    if len(全部) == 1:
        return 全部[0][1]
    out = []
    for qi in range(len(全部[0][1])):
        值們 = [(描, 結們[qi]) for 描, 結們 in 全部]
        r = dict(值們[0][1])
        if len({x['值'] for _, x in 值們}) > 1:
            r['判'], r['值'] = ('歧義', None)
            r['候選'] = [(描, x['值'], x['判']) for 描, x in 值們]
            r['VM'] = [y for _, x in 值們 for y in x['VM']]
        out.append(r)
    return out

def 印程式(編果):
    表 = W.詞們
    out = []
    for i, ins in enumerate(編果['程式']):
        w = 表[ins[0]]
        參 = []
        for (種, _), a in zip(w['槽'], ins[1:]):
            參.append(str(編果['常數'][a]) if 種 == 'k' else 編果['格'][a])
        out.append(f"{i:3d} {w['詞']}(" + ', '.join(參) + ')')
    return '\n'.join(out)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding='utf-8') as f:
            for r in 模擬VM(f.read()):
                print(r['問'], r['判'], r['值'], r.get('拒因') or '')
                for 組, e, x in r.get('VM', []):
                    print(印程式(e))
                    print('VM', x['判'], x['值'], x['步'], '參考同' if x['參考同'] else '參考不同')
