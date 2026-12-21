# -*- coding: utf-8 -*-
from __future__ import annotations

class 子表:

    def __init__(self):
        self.紀錄: list[dict] = []
        self.已展開: set = set()

    def 記(self, 領域: str, 實體鍵: tuple, 屬性: str, 量號, 出處句, 物號=None, 註=None) -> dict:
        if not (isinstance(實體鍵, tuple) and len(實體鍵) == 2):
            raise ValueError(f'實體鍵要 (型別, 名稱或序號)：{實體鍵!r}')
        if isinstance(量號, (int, float)) and (not isinstance(量號, bool)):
            raise ValueError('子表不存數值；數值寫主表 簿.量名，這裡只放量號')
        r = {'領域': 領域, '實體鍵': 實體鍵, '屬性': 屬性, '量號': 量號, '物號': 物號, '出處句': 出處句, '註': 註}
        self.紀錄.append(r)
        return r

    def 查(self, 領域=None, 實體鍵=None, 屬性=None) -> list[dict]:
        return [r for r in self.紀錄 if (領域 is None or r['領域'] == 領域) and (實體鍵 is None or r['實體鍵'] == 實體鍵) and (屬性 is None or r['屬性'] == 屬性)]

    def 末(self, 領域, 實體鍵, 屬性):
        rs = self.查(領域, 實體鍵, 屬性)
        return rs[-1] if rs else None

    def 列實體(self, 領域) -> list:
        out = []
        for r in self.紀錄:
            if r['領域'] == 領域 and r['實體鍵'] not in out:
                out.append(r['實體鍵'])
        return out

    @staticmethod
    def 實體(簿, 型別: str, 名) -> tuple:
        if isinstance(名, str) and 名 in getattr(簿, '人', {}):
            return ('人', 簿.人[名])
        return (型別, 名.lower() if isinstance(名, str) else 名)

    def 展開過(self, 公理: str, 鍵) -> bool:
        return (公理, 鍵) in self.已展開

    def 標展開(self, 公理: str, 鍵):
        self.已展開.add((公理, 鍵))

    def 綁問(self, 領域, 屬性, 物號=None, 實體鍵=None):
        rs = [r for r in self.查(領域, 實體鍵, 屬性) if 物號 is None or r['物號'] in (None, 物號)]
        實們 = []
        for r in rs:
            if r['實體鍵'] not in 實們:
                實們.append(r['實體鍵'])
        if not 實們:
            return (None, f'【不支援】子表沒有 {領域}.{屬性}')
        if len(實們) > 1:
            return (None, f'【規則守門】問句沒指明是哪一個（{領域} 有 {len(實們)} 個實體都有 {屬性}）')
        return (rs[-1]['量號'], None)

    def 快照(self):
        return (len(self.紀錄), set(self.已展開))

    def 還原(self, 快):
        n, 展 = 快
        del self.紀錄[n:]
        self.已展開 = set(展)

def 取(簿) -> 子表:
    t = getattr(簿, '子表', None)
    if not isinstance(t, 子表):
        t = 子表()
        簿.子表 = t
    return t
