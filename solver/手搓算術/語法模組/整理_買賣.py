# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 動作是, 數是
from 事實種類 import 性質
from 看表 import 事實們, 指揮帳, 換空格, 源們, 看來源
我 = '整理_買賣'
交接版 = 1
_規則 = {'買價': '那一次的單價', '賣價': '那一次的單價', '買進': '單價乘幾個', '賣出': '單價乘幾個', '退錢': '單價乘退幾個', '共買': '每一筆加起來', '共賣': '每一筆加起來', '開銷': '說的就是費用', '全部花': '買的加費用', '現金淨': '收的減付的', '共賺': '收的減付的', '已賣賺': '賣掉的收入減本錢', '賺一件': '賣價減買價'}
_買, _賣 = (動作是('買'), 動作是('賣'))
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')

def _表() -> dict:
    import 載入
    return 載入.表('整理_買賣.json')

def _名目(義: str) -> set:
    import 載入
    表 = 載入.表('名目.json')
    return {*表['費'], 'cost'} if 義 == '開銷' else {k for k, v in 表['整筆'].items() if v == 義}

def _句(g: list) -> int:
    return int(g[1][1:].split('.')[0])

class _一題:

    def __init__(self, 行們: list):
        self.帳, self.源 = (指揮帳(行們), 源們(行們))
        self.表 = [換空格(g, self.帳.填) for g in self.帳.事實]
        self.看, self.賣的每個 = (看來源(self.帳, self.源), {})
        self.原句 = {int(d['號']): d['原句'] for d in 語.取欄(行們, '拆') if d['號'].isdigit()}
        self.補的 = {int(d['號']): d['補的'] for d in 語.取欄(行們, '拆') if d['號'].isdigit()}
        self.價位 = {k: int(m[1]) for k, v in self.補的.items() if (m := re.search('價=[^@]*@(\\d+)', v))}
        錢 = lambda o: o in self.帳.提過 and self.帳.提過[o].類 == '錢'
        件們 = [['移轉', *g[1:6], f'成{g[6]}'] if g[0] == '取分' and _數.fullmatch(str(g[6])) else g for g in self.表]
        self.次們 = [g for g in 件們 if g[0] == '移轉' and g[1] in self.源 and (g[5] in self.帳.提過) and (not 錢(g[5])) and (g[3] == '外' and g[4] in self.帳.提過 and (self.動(g) in _買) or (g[4] == '外' and g[3] in self.帳.提過 and (self.動(g) in _賣)))]
        率們 = [g for g in self.表 if g[0] == '率' and 錢(g[5])]
        買家 = {self.人(g) for g in self.次們}
        for g in 率們:
            if self.說的動作(g) == '賣' and g[4] in self.帳.提過 and (len(買家) == 1) and (not any((_句(h) == _句(g) for h in self.次們))) and ([h[3] for h in self.次們 if h[5] == g[4]] == ['外']):
                self.賣的每個[g[1] + '賣'] = g
        self.次們 += [['移轉', 號, g[2], *買家, '外', g[4], '全部'] for 號, g in self.賣的每個.items()]
        self.價們 = [g for g in 率們 if _數.fullmatch(str(g[6])) and (not _數.fullmatch(str(g[3])))]
        for g in 率們:
            幾 = [h for h in self.表 if h[0] == '量' and _句(h) == _句(g) and (h[4] == g[4]) and _數.fullmatch(str(h[5]))] or [h[1:] for h in self.次們 if _句(h) == _句(g) and h[5] == g[4] and _數.fullmatch(str(h[6]))]
            if _數.fullmatch(str(g[3])) and (not _數.fullmatch(str(g[6]))) and (len(幾) == 1) and F(str(幾[0][5])):
                self.價們.append([*g[:6], str(F(str(g[3])) / F(str(幾[0][5])))])

    def 說的動作(self, p) -> str:
        import 詞形
        字們 = {詞形.動詞原形(字.lower()) or 字.lower() for 格, _, 字 in self.看.文們(p) if 格 == '依'}
        向 = {'買' for w in 字們 if w in _買} | {'賣' for w in 字們 if w in _賣}
        return 向.pop() if len(向) == 1 else ''

    def 動(self, g) -> str:
        if g[1] in self.賣的每個:
            return 'sell'
        return self.源[g[1]][4].split('·')[0]

    def 人(self, g) -> str:
        return g[4] if g[3] == '外' else g[3]

    def 綁(self, p: list):
        for 號, g in self.賣的每個.items():
            if g[1] == p[1]:
                return next((h for h in self.次們 if h[1] == 號))
        句, 原, 說 = (_句(p), self.原句.get(_句(p)), self.說的動作(p))
        物 = p[4] if p[4] in self.帳.提過 else ''
        同物 = [g for g in self.次們 if (not 物 or g[5] == 物) and g[1] not in self.賣的每個 and (not 說 or (g[3] == '外') == (說 == '買'))]
        同句 = [g for g in 同物 if _句(g) == 句]
        前段 = [g for g in 同物 if _句(g) < 句 and 原 and (self.原句.get(_句(g)) == 原)]
        們 = 同句 or [g for g in 前段 if _句(g) == max(map(_句, 前段))] or (同物 if 物 and len(同物) == 1 else [])
        if 物 and len(們) > 1:
            位 = next((w for 格, w, _ in self.看.文們(p) if 格 == '每'), -1) if 同句 else -1 if self.補的.get(_句(們[0])) else self.價位.get(句, -1)
            在 = [(self.寫在(g), g) for g in 們 if 0 <= self.寫在(g) < 位]
            們 = [max(在)[1]] if 在 and len({w for w, _ in 在}) == len(在) else []
        return 們[0] if len(們) == 1 else None

    def 寫在(self, g) -> int:
        return min((位 for 格, 位, _ in self.看.文們(g) if 格 == '值'), default=-1)

    def 幾個(self, g: list):
        if {'每個', '共幾個'} & {*性質(g)}:
            return None
        if _數.fullmatch(str(g[6])):
            return F(str(g[6]))
        別的 = [h for h in self.表 if h[1] != g[1] and h[0] in ('移轉', '量', '取分', '裝載') and (g[5] in h[3:6])]
        買的 = [h for h in self.次們 if h[3] == '外' and h[4] == g[3] and (h[5] == g[5])]
        成 = F(1) if g[6] == '全部' else F(g[6][1:]) if str(g[6]).startswith('成') else None
        return F(str(買的[0][6])) * 成 if 成 and 別的 == 買的 and (len(買的) == 1) and _數.fullmatch(str(買的[0][6])) else None

def _開銷(題: _一題, 綁的: set) -> list | None:
    出 = []
    for p in 題.價們:
        if p[1] in 綁的:
            continue
        if p[4] not in 題.帳.提過 or 題.帳.提過[p[4]].字.lower().split()[-1] not in _名目('開銷'):
            return None
        出.append(p)
    return 出

def 補(行們: list, 回=None) -> list:
    if any((x.startswith('(收支 ') for x in 行們)):
        return []
    題 = _一題(行們)
    人們 = {題.人(g) for g in 題.次們}
    if len(人們) != 1 or not 題.價們:
        return []
    綁 = {}
    for p in 題.價們:
        if (g := 題.綁(p)) is not None:
            綁.setdefault(g[1], []).append(p)
    花 = _開銷(題, {p[1] for 們 in 綁.values() for p in 們})
    數 = {g[1]: 題.幾個(g) for g in 題.次們}
    if 花 is None or any((len(綁.get(g[1], ())) != 1 or not 數[g[1]] for g in 題.次們)):
        return []
    (人,), 錢們 = (人們, {p[5] for p in 題.價們})
    if any((g[0] == '移轉' and g[1] not in 數 and (g[5] in {h[5] for h in 題.次們}) and (not _數.fullmatch(str(g[6]))) for g in 題.表)):
        return []
    if len(錢們) != 1:
        return []
    if any((g[0] == '找錢' or (g[0] == '移轉' and g[5] in 錢們 and (g[4] == 人)) for g in 題.表)):
        return []
    錢, 末, 出, 共 = (錢們.pop(), 題.次們[-1], [], {'買': [], '賣': []})
    真的號 = {k: g[1] for k, g in 題.賣的每個.items()}

    def 寫(號, t, 哪種, 物, 值, 憑, 時=()):
        憑 = list(dict.fromkeys((真的號.get(x, x) for x in 憑)))
        出.append(f"(收支 {號} {t} {人} {哪種} {物} {錢} {值}{''.join((f' (性質 時 {chr(34)}{x}{chr(34)})' for x in sorted(時)))})")
        出.append(f'''(源 {號} {我} 句{號[1:].split('.')[0]} {哪種} _ (文 依@0 "{' '.join(憑)}"))''')
        出.append(語.行('衍生', 號, ' '.join(憑), _規則[哪種], 我))
    for g in 題.次們:
        p, 向, 時 = (綁[g[1]][0], '買' if g[3] == '外' else '賣', 題.看.哪天(g))
        寫(g[1] + '價', g[2], 向 + '價', g[5], p[6], [p[1]], 時)
        寫(g[1] + '錢', g[2], 向 + ('進' if 向 == '買' else '出'), g[5], F(str(p[6])) * 數[g[1]], [g[1], p[1]], 時)
        共[向].append((F(str(p[6])) * 數[g[1]], g, p))
    算過的 = {p[1] for p in 題.價們}
    別的錢 = any((錢 in map(str, g[3:]) and g[1] not in 算過的 and (g[0] not in ('量', '做')) for g in 題.表))
    退 = [(g, {str(p[6]) for _, h, p in 共['買'] if h[5] == g[5]}) for g in 題.表 if g[0] == '移轉' and g[1] in 題.源 and ('·退錢' in 題.源[g[1]][4]) and (g[3] == 人)]
    別的錢 |= any((len(價) != 1 or not _數.fullmatch(str(g[6])) for g, 價 in 退)) or bool(退 and 共['賣'])
    for g, 價 in () if 別的錢 else 退:
        寫(g[1] + '退', g[2], '退錢', g[5], F(*價) * F(str(g[6])), [g[1], *(h[1] + '價' for _, h, _ in 共['買'] if h[5] == g[5])])
    for 向, 們 in () if 別的錢 else 共.items():
        if 們:
            退了 = sum((F(*價) * F(str(g[6])) for g, 價 in 退)) if 向 == '買' else 0
            寫(們[-1][1][1] + '共', (退[-1][0] if 退 else 們[-1][1])[2], '共' + 向, '無', sum((x for x, *_ in 們)) - 退了, [*(g[1] + '錢' for _, g, _ in 們), *(g[1] + '退' for g, _ in 退)])
    for p in 花:
        寫(p[1] + '花', p[2], '開銷', p[4], p[6], [p[1]])
    if 花 and 共['買'] and (not 別的錢):
        寫(末[1] + '全', 末[2], '全部花', '無', sum((x for x, *_ in 共['買'])) + sum((F(str(p[6])) for p in 花)), [x[1][1] + '錢' for x in 共['買']] + [p[1] for p in 花])
    if 共['買'] and 共['賣'] and (not 別的錢):

        def 各物件數(筆們):
            合計 = {}
            for _, g, _ in 筆們:
                物 = g[5]
                合計[物] = 合計.get(物, 0) + 數[g[1]]
            return 合計
        買的, 賣的 = (各物件數(共['買']), 各物件數(共['賣']))
        憑 = [x[1][1] + '錢' for 們 in 共.values() for x in 們] + [p[1] for p in 花]
        淨 = sum((x for x, *_ in 共['賣'])) - sum((x for x, *_ in 共['買'])) - sum((F(str(p[6])) for p in 花))
        寫(末[1] + '淨', 末[2], '現金淨', '無', 淨, 憑)
        買價 = {物: {str(p[6]) for _, g, p in 共['買'] if g[5] == 物} for 物 in 賣的}
        壞的 = {}
        for g in 題.表:
            if g[0] == '移轉' and g[4] == '外' and (g[1] not in 數) and _數.fullmatch(str(g[6])):
                物 = g[5] if g[5] in 買的 else next(iter(買的)) if len(買的) == 1 and str(g[5]).startswith('空') else ''
                壞的[物] = 壞的.get(物, 0) + F(str(g[6]))
        if 買的 == 賣的 or (壞的 and 買的 == {物: 賣的.get(物, 0) + 壞的.get(物, 0) for 物 in {**賣的, **壞的}}):
            寫(末[1] + '賺', 末[2], '共賺', '無', 淨, 憑)
        elif not 花 and all((買的.get(物, 0) >= 幾 and len(買價[物]) == 1 for 物, 幾 in 賣的.items())):
            寫(末[1] + '賺', 末[2], '已賣賺', '無', sum((x for x, *_ in 共['賣'])) - sum(((幾 + 壞的.get(物, 0)) * F(*買價[物]) for 物, 幾 in 賣的.items())), 憑)
        if 買的.keys() == 賣的.keys() and len(共['買']) == len(共['賣']) == 1:
            寫(末[1] + '賺一', 末[2], '賺一件', 末[5], F(str(共['賣'][0][2][6])) - F(str(共['買'][0][2][6])), [共['賣'][0][2][1], 共['買'][0][2][1]])
    return 出

def 讀(問的基本行: list, 行們: list, 回=None) -> list:
    import 詞形
    收 = [f for f in 事實們(行們) if f[0] == '收支']
    要 = [d for d in 語.取欄(問的基本行, '數') if d['值'] == 'x']
    if not 收 or len(要) != 1:
        return []
    看到 = [int(m[1]) for d in 語.取欄(問的基本行, '問法') if (m := re.fullmatch('看到t(\\d+)', d['字']))]
    if 看到 and 看到[0] < max((int(f[2][1:]) for f in 收)):
        return []
    帳, 表 = (指揮帳(行們), _表())
    名 = lambda o: 詞形.單(帳.提過[o].字.lower()) if o in 帳.提過 else ''
    詞 = {d['號']: d for d in 語.取欄(問的基本行, '詞')}
    動 = [d['原形'].lower() for d in 語.取欄(問的基本行, '動') if d['原形'].lower() not in ('be', *表['不算在內的動作'])]
    不看 = {r['誰'] for d in 語.取欄(問的基本行, '動') if d['原形'].lower() in 表['不算在內的動作'] for r in 語.取欄(問的基本行, '角') if r['號'] == d['號'] and r['角色'] == '受'}
    人, 物們, 時, 賺, 次, 收入, 一次, 問價 = (收[0][3], set(), set(), False, '', False, False, False)
    幾 = {d['跟']: d for d in 語.取欄(問的基本行, '數') if d['值'] != 'x'}
    from 讀者寫行 import 字表
    for 號, d in 詞.items():
        字 = d['原形'].lower()
        if 號 in 不看 or d['型別'] == '錢':
            continue
        if 字 in _名目('賺'):
            賺 = True
        elif 字 in _名目('收'):
            收入 = True
        elif 字 in _名目('花') and (not any((f[4] == '開銷' and 名(f[5]).split()[-1] == 字 for f in 收))):
            問價 = True
        elif 字 in 表['一次買賣的名字']:
            一次 = True
        elif 字 in 字表()['哪天的字']:
            時.add(字)
        elif (同 := {f[5] for f in 收 if 名(f[5]) == 詞形.單(字)}):
            物們 |= 同
        elif 字 in _名目('開銷') and len((同 := {f[5] for f in 收 if f[4] == '開銷' and 名(f[5]).split()[-1] == 字})) == 1:
            物們 |= 同
        elif 詞形.單(字) != 名(人):
            return []
    數字 = {w for d in 幾.values() for w in d['原字'].lower().split()}
    if any((d['原形'].lower() not in {*表['不影響的字'], *數字, *(w for o in 物們 for w in 帳.提過[o].字.lower().split())} for d in 語.取欄(問的基本行, '字'))) or len(物們) > 1 or len(動) > 1:
        return []
    件 = [d for 號, d in 幾.items() if 號 in 詞 and (詞[號]['原形'].lower() in 表['一次買賣的名字'] or 詞形.單(詞[號]['原形'].lower()) in {名(o) for o in 物們})]
    件 = [d for d in 件 if d['原字'].lower() != 'the']
    if len(件) > 1 or (len(幾) > len(件) and any((d['原字'].lower() not in ('the', 'a', 'an') for d in 幾.values() if d not in 件))):
        return []
    幾件 = '' if not 件 else '1' if 數是(件[0], '每一個') or 件[0]['原字'].lower() in ('a', 'an') else 件[0]['值']
    物 = 物們.pop() if 物們 else '無'
    有的種 = {f[4] for f in 收}
    從賣的 = any((r['角色'] == '從' and r['誰'] in 詞 and (詞[r['誰']]['原形'].lower() in 表['一次買賣的名字']) for r in 語.取欄(問的基本行, '角')))
    又買又賣 = {'共買', '共賣'} <= 有的種
    動 = 動[0] if 動 else ''
    if (物, '開銷') in {(f[5], f[4]) for f in 收} and (not 賺) and (not 收入) and (not 幾件):
        種, 次 = ('開銷', '')
    elif 賺:
        種, 次 = ('賺一件', 幾件) if 幾件 else ('共賺' if '共賺' in 有的種 else '已賣賺', '')
        物 = next((f[5] for f in 收 if f[4] == '賺一件'), 物) if 幾件 else '無'
    elif 動 in 動作是('付錢') or 動 in _買 or (問價 and (not 動) and (not 又買又賣 or (物 != '無' and 幾件 == ''))):
        種, 次 = ('買價', 幾件) if 幾件 else ('買進', '') if 物 != '無' else ('共買', '')
        種 = '賣價' if 種 == '買價' and '買價' not in 有的種 else 種
    elif 收入 or 動 in 動作是('收到') or 動 in _賣 or (動 in 動作是('收錢') and (not 又買又賣 or 從賣的)):
        種, 次 = ('賣價', 幾件) if 幾件 and (not 一次) else ('賣出', '') if 物 != '無' else ('共賣', '')
    else:
        return []
    if 種 == '共買' and '開銷' in 有的種:
        種 = '全部花'
    if 時 and 種 in ('共買', '共賣'):
        種, 物 = ({'共買': '買進', '共賣': '賣出'}[種], '任何')
    if not any((f[4] == 種 and 物 in (f[5], '任何') for f in 收)):
        return []
    性 = ''.join([f' (性質 次 "{次}")' if 次 not in ('', '1') else '', *(f' (性質 時 "{x}")' for x in sorted(時))])
    n = max((_句(f) for f in 事實們(行們)), default=0) + 1
    文 = ''.join((f''' (文 次@{d['位']} "{d['原字']}")''' for d in 件))
    return [f'(收支 S{n}.1 t{帳.t + 1} {人} {種} {物} {收[0][6]} x{性})', f'(源 S{n}.1 {我} 句{n} 問 _{文})']
