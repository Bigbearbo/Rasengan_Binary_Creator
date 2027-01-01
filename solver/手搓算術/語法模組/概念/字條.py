# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import hashlib
import 螺旋語 as 語
最多幾張 = 30
缺資料 = '缺資料'
_夾 = '‖'

class 等回條(Exception):

    def __init__(self, 條們: list, 用表=None):
        super().__init__('等回條')
        self.條們, self.用表 = (條們, 用表)

class 夾:

    def __init__(self, 誰: str, 行們=(), 用表=None):
        self.誰, self.行們, self.用表 = (誰, list(行們), 用表)
        self.表號 = '' if 用表 is None else '@' + hashlib.md5('\n'.join(map(str, 用表)).encode('utf-8')).hexdigest()[:16]
        self.號們 = {(d['問什麼'], d['線索']): d['號'] for d in 語.取欄(self.行們, '字條') if d['號'].partition('@')[2] == self.表號[1:]}
        self.回 = {d['號']: d for d in 語.取欄(self.行們, '回條')}

    def 先問(self, 話們, 線索: str='') -> None:
        if (新 := [x for x in dict.fromkeys(話們) if (x, 線索) not in self.號們]):
            raise 等回條([語.行('字條', f"{len(語.取欄(self.行們, '字條')) + i}{self.表號}", self.誰, x, 線索) for i, x in enumerate(新, 1)], self.用表)

    def 問(self, 話: str, 線索: str='') -> tuple:
        self.先問([話], 線索)
        d = self.回.get(self.號們[話, 線索], {'答': 缺資料, '為什麼': '沒有人回'})
        return (None, d['為什麼']) if d['答'] == 缺資料 else (d['答'], '')

    def 索取(self, 號: str, 欄: str, 種: str='事實欄') -> tuple:
        import 交接
        return self.問(號, 交接.線索(種, 欄))

    def 幾個(self, 話: str):
        答, 因 = self.問(話, '有幾個')
        if 因.startswith('兩邊'):
            raise ValueError(因)
        return None if 答 is None else F(答)

    def 怎麼讀(self, 句: str) -> list:
        幾, _ = self.問(句, '別支怎麼讀')
        出, 號 = ([[] for _ in range(int(幾 or 0))], self.號們[句, '別支怎麼讀'])
        for d in 語.取欄(self.行們, '附回'):
            if d['號'] == 號:
                出[int(d['第幾份'])].append(d['那一行'].replace(_夾, 語.格式()['分隔']))
        return 出

def 收發(叫, 誰來答) -> tuple:
    行們 = []
    while True:
        try:
            return (叫(行們), 行們)
        except 等回條 as 等:
            if len(語.取欄(行們, '字條')) + len(等.條們) > 最多幾張:
                raise ValueError(f'問了超過 {最多幾張} 張字條，停') from None
            for 條 in 等.條們:
                d = 語.取欄([條], '字條')[0]
                答, 因 = 誰來答(d, 等.用表)
                附 = [語.行('附回', d['號'], k, x.replace(語.格式()['分隔'], _夾)) for k, 們 in enumerate(答) for x in 們] if isinstance(答, list) else []
                行們 += [條, 語.行('回條', d['號'], 缺資料 if 答 is None else len(答) if isinstance(答, list) else 答, 因 if 答 is not None else 因 or '沒說為什麼'), *附]
