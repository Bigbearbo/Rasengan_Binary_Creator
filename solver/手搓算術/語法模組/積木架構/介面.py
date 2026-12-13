# -*- coding: utf-8 -*-
from __future__ import annotations
from dataclasses import dataclass, field
from fractions import Fraction
import json
介面版本 = 'v0'

@dataclass
class 題:
    資訊句: list
    句: list = field(default_factory=list)
    id: str | None = None

    @classmethod
    def 從資訊句(cls, objs, pid=None):
        texts = list(dict.fromkeys((o.get('原文') for o in objs if isinstance(o, dict) and o.get('原文'))))
        return cls(資訊句=list(objs), 句=texts, id=pid)

    @property
    def 原題(self):
        return ' '.join(self.句)

    def 含概念(self, *names):
        s = json.dumps(self.資訊句, ensure_ascii=False, default=str)
        return any((f'"{n}"' in s for n in names))

@dataclass
class 證書:
    積木: str
    關係: str
    用了行: list
    式: str | None = None
    註記: list = field(default_factory=list)

    def 轉dict(self):
        return {'積木': self.積木, '關係': self.關係, '用了行': list(self.用了行), '式': self.式, '註記': list(self.註記)}

@dataclass
class 候選:
    值: str
    證書: 證書
    原始: dict | None = None

    def 分數(self):
        return Fraction(str(self.值).replace(',', ''))

@dataclass
class 不知道:
    原因: str = ''

@dataclass
class 環境:
    B: object
    基底: dict
    解: object
    原解: object

class 積木:
    名 = ''
    說明 = ''
    擁有者 = ''
    版本 = '0'
    層 = 1
    舊開關 = None

    def 適用(self, 題, 基底) -> bool:
        return True

    def 解(self, 題, 環境):
        raise NotImplementedError

class 包裝積木(積木):
    註記前綴 = ''
    需要概念 = ()

    def 適用(self, 題, 基底):
        return not self.需要概念 or 題.含概念(*self.需要概念)

    def 解(self, 題, 環境):
        from . import 開關
        with 開關.暫設({self.舊開關: 1}):
            r = 環境.原解(題.資訊句)
        notes = [str(n) for n in r.get('註記') or []]
        mine = [n for n in notes if n.startswith(self.註記前綴)]
        if r.get('status') != 'ok' or not mine:
            return 不知道('功能沒出手' if r.get('status') == 'ok' else f"開了仍拒：{r.get('拒答原因')}")
        return 候選(值=str(r['value']), 原始=r, 證書=證書(積木=self.名, 關係=mine[0], 用了行=_方程句號(環境.B, 題.資訊句, self.舊開關), 式=r.get('prefix'), 註記=notes))

def _方程句號(B, objs, 開關名):
    from . import 開關
    try:
        with 開關.暫設({開關名: 1}):
            _, tr = B.solve_trace(objs)
        ns = {e['句'].get('句號') for e in tr.get('eqs') or [] if isinstance(e.get('句'), dict)}
        ns = sorted((n for n in ns if isinstance(n, int)))
        if ns:
            return ns
    except Exception:
        pass
    return sorted({o.get('句號') for o in objs if isinstance(o, dict) and isinstance(o.get('句號'), int)})
