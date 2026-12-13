# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import Counter
from fractions import Fraction
import threading
from . import 開關
from .介面 import 候選, 環境, 題, 不知道
_鎖 = threading.RLock()

def 證書覆核(題, c, 基底):
    try:
        c.分數()
    except Exception:
        return f'候選值不是數：{c.值!r}'
    z = c.證書
    if not z or not z.關係:
        return '證書沒寫關係'
    有 = {o.get('句號') for o in 題.資訊句 if isinstance(o, dict)}
    if not z.用了行 or not set(z.用了行) <= 有:
        return f'證書的行對不上題目：{z.用了行}'
    if c.原始:
        if c.原始.get('status') != 'ok':
            return f"附帶結果狀態不是 ok：{c.原始.get('status')!r}"
        if c.原始.get('value') is None:
            return '附帶結果 status=ok 但 value 是空的'
        try:
            if Fraction(str(c.原始['value'])) != c.分數():
                return f"候選值 {c.值} 與附帶結果 {c.原始['value']} 不一致"
        except Exception:
            return f"附帶結果的值不是數：{c.原始.get('value')!r}"
    return None

class 合併器:

    def __init__(self, B, 積木們, 比對=True, 覆核=()):
        self.B = B
        self.積木們 = sorted(積木們, key=lambda b: (b.層, b.名))
        self.比對 = 比對
        self.覆核 = [證書覆核, *覆核]
        self.原solve = None
        self.統計 = Counter()
        self.紀錄 = []
        self.目前題 = None
        self._舊覆蓋 = None

    def 安裝(self):
        if self.原solve is not None:
            return self
        if getattr(self.B.solve, '_積木合併', False):
            raise RuntimeError('這個程式腦已經裝過合併層')
        關 = {b.舊開關: 0 for b in self.積木們 if b.舊開關}
        self._舊覆蓋 = {k: 開關.現況().get(k) for k in 關}
        開關.設(關)
        self.原solve = self.B.solve

        def solve(sentences):
            return self.解(sentences)
        solve._積木合併 = True
        self.B.solve = solve
        return self

    def 卸載(self):
        if self.原solve is None:
            return
        self.B.solve = self.原solve
        self.原solve = None
        開關.設(self._舊覆蓋 or {})

    def 解(self, objs, 層上限=None):
        with _鎖:
            return self._解(objs, 層上限)

    def _解(self, objs, 層上限):
        基底 = self.原solve(objs)
        塊 = [b for b in self.積木們 if 層上限 is None or b.層 < 層上限]
        if not 塊 or (基底.get('status') == 'ok' and (not self.比對)):
            return 基底
        t = 題.從資訊句(objs, self.目前題)
        頂層 = 層上限 is None
        候選們, 棄 = ([], [])
        for b in 塊:
            if not b.適用(t, 基底):
                continue
            env = 環境(B=self.B, 基底=基底, 原解=self.原solve, 解=lambda o, _L=b.層: self.解(o, 層上限=_L))
            try:
                c = b.解(t, env)
            except Exception as e:
                self.統計[f'例外/{b.名}'] += 1
                棄.append((b.名, f'例外 {type(e).__name__}: {e}'))
                continue
            if c is None or isinstance(c, 不知道):
                continue
            if not isinstance(c, 候選):
                棄.append((b.名, '回傳不是候選'))
                continue
            why = next((w for f in self.覆核 if (w := f(t, c, 基底))), None)
            if why:
                self.統計[f'覆核拒/{b.名}'] += 1
                棄.append((b.名, why))
                continue
            候選們.append((b, c))
        if 基底.get('status') == 'ok':
            異 = [(b, c) for b, c in 候選們 if c.分數() != Fraction(str(基底['value']))]
            if 異:
                if 頂層:
                    self._記('衝突', 基底, 候選們)
                return dict(基底, status='refused', value=None, prefix=None, 拒答類='多義', 拒答原因='積木衝突：程式腦 ' + str(基底['value']) + ' vs ' + '、'.join((f'{b.名} {c.值}' for b, c in 異)))
            if 候選們:
                if 頂層:
                    self.統計['已答＋積木同值'] += 1
                return dict(基底, 積木={'判定': '程式腦已答，積木同值', '證書': [c.證書.轉dict() for _, c in 候選們]})
            return 基底
        if not 候選們:
            return 基底
        值 = {c.分數() for _, c in 候選們}
        if len(值) > 1:
            if 頂層:
                self._記('不唯一', 基底, 候選們)
            return dict(基底, 積木={'判定': '候選值不唯一，照舊拒', '候選': [(b.名, c.值) for b, c in 候選們]})
        b, c = 候選們[0]
        if c.原始 and c.原始.get('value') is not None:
            try:
                同 = Fraction(str(c.原始['value'])) == c.分數()
            except Exception:
                同 = False
            if not 同:
                if 頂層:
                    self._記('原始值不符', 基底, 候選們)
                return dict(基底, 積木={'判定': f"候選值 {c.值} 與附帶結果 {c.原始.get('value')} 不一致，照舊拒", '採用': None, '候選': [(b.名, c.值)]})
        if 頂層:
            self._記('採用', 基底, 候選們)
        out = dict(c.原始) if c.原始 else {'status': 'ok', 'value': str(c.值), 'prefix': c.證書.式, '未讀': [], '拒答原因': None, '方程': [], '拒答類': None, '缺口': [], '註記': list(c.證書.註記)}
        out['積木'] = {'判定': '程式腦拒答，候選值唯一且過覆核 → 採用', '採用': b.名, '基底拒因': 基底.get('拒答原因'), '證書': [x.證書.轉dict() for _, x in 候選們], '棄': 棄}
        return out

    def _記(self, 類, 基底, 候選們):
        self.統計[類] += 1
        for b, _ in 候選們:
            self.統計[f'{類}/{b.名}'] += 1
        self.紀錄.append({'題': self.目前題, '類': 類, '基底': {'status': 基底.get('status'), 'value': 基底.get('value'), '拒答原因': 基底.get('拒答原因')}, '候選': [{'積木': b.名, '值': c.值, '證書': c.證書.轉dict()} for b, c in 候選們]})
