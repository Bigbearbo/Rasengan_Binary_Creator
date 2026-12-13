# -*- coding: utf-8 -*-
import sys
import types
from . import 開關
from .介面 import 候選, 積木, 證書, 不知道
from .合併層 import 合併器

def 假腦(答):
    B = types.SimpleNamespace()
    B.solve = lambda objs: {'status': 'ok', 'value': str(答), 'prefix': str(答), '註記': []} if 答 is not None else {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': '缺值：測試', '註記': []}
    return B

class 玩具(積木):

    def __init__(self, 名, 值, 行=(1,), 關係='玩具關係', 爆=False):
        self.名, self._值, self._行, self._關係, self._爆 = (名, 值, list(行), 關係, 爆)

    def 解(self, 題, 環境):
        if self._爆:
            raise RuntimeError('壞掉')
        if self._值 is None:
            return 不知道('沒把握')
        return 候選(值=str(self._值), 證書=證書(積木=self.名, 關係=self._關係, 用了行=self._行, 式=str(self._值)))
OBJS = [{'概念': '擁有', '參數': ['tom', 'apple', '3', '起'], '原文': 'Tom has 3 apples.', '句號': 1}, {'概念': '問題', '參數': [{'概念': '擁有', '參數': ['tom', 'apple', '？', '現在']}], '原文': 'How many?', '句號': 2}]

def 跑(答, 塊, **k):
    B = 假腦(答)
    m = 合併器(B, 塊, **k).安裝()
    r = B.solve(OBJS)
    m.卸載()
    return (r, m)

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ok = []

    def 驗(名, 條件):
        ok.append(bool(條件))
        print(('過 ' if 條件 else '敗 ') + 名)
    r, _ = 跑(5, [玩具('甲', 5)])
    驗('程式腦已答＋積木同值 → 照程式腦答、記證據', r['status'] == 'ok' and r['value'] == '5' and ('積木' in r))
    r, m = 跑(5, [玩具('甲', 6)])
    驗('程式腦已答＋積木異值 → 拒（衝突）', r['status'] == 'refused' and r['拒答原因'].startswith('積木衝突') and (m.統計['衝突'] == 1))
    r, _ = 跑(5, [玩具('甲', None)])
    驗('程式腦已答＋積木不知道 → 原樣', r['status'] == 'ok' and '積木' not in r)
    r, m = 跑(None, [玩具('甲', 7)])
    驗('程式腦拒＋唯一候選 → 採用，帶證書', r['status'] == 'ok' and r['value'] == '7' and (r['積木']['採用'] == '甲') and (r['積木']['證書'][0]['用了行'] == [1]))
    r, _ = 跑(None, [玩具('甲', 7), 玩具('乙', '7.0')])
    驗('程式腦拒＋兩塊同值 → 採用，兩份證書', r['status'] == 'ok' and len(r['積木']['證書']) == 2)
    r, m = 跑(None, [玩具('甲', 7), 玩具('乙', 8)])
    驗('程式腦拒＋候選不唯一 → 照舊拒', r['status'] == 'refused' and r['拒答原因'] == '缺值：測試' and (m.統計['不唯一'] == 1))
    r, m = 跑(None, [玩具('甲', 7, 行=(9,))])
    驗('證書的行不在題目裡 → 覆核拒', r['status'] == 'refused' and m.統計['覆核拒/甲'] == 1)
    r, m = 跑(None, [玩具('甲', 7, 關係='')])
    驗('證書沒寫關係 → 覆核拒', r['status'] == 'refused')
    r, m = 跑(None, [玩具('甲', 7)], 覆核=[lambda t, c, b: '外掛覆核說不行'])
    驗('呼叫端加掛的覆核擋得住', r['status'] == 'refused' and m.統計['覆核拒/甲'] == 1)
    r, m = 跑(None, [玩具('甲', 7, 爆=True), 玩具('乙', 8)])
    驗('一塊積木丟例外 → 當不知道，別塊照常', r['status'] == 'ok' and r['value'] == '8' and (m.統計['例外/甲'] == 1))
    B = 假腦(5)
    原 = B.solve
    m = 合併器(B, [玩具('甲', 5)]).安裝()
    m.卸載()
    驗('卸載還原 solve', B.solve is 原)

    class 帶開關(玩具):
        舊開關 = '積木自測_不存在的參數'
    開關.清()
    m = 合併器(假腦(None), [帶開關('甲', 7)]).安裝()
    驗('安裝時在程式內關掉舊開關', 開關.讀('積木自測_不存在的參數', 1) == 0)
    with 開關.暫設({'積木自測_不存在的參數': 1}):
        裡 = 開關.讀('積木自測_不存在的參數', 0)
    驗('暫設 區塊內改、出來還原', 裡 == 1 and 開關.讀('積木自測_不存在的參數', 1) == 0)
    m.卸載()
    驗('卸載後覆蓋拿掉（回到共用 json／預設）', 開關.讀('積木自測_不存在的參數', 9) == 9)
    print(f'{sum(ok)}/{len(ok)}')
    sys.exit(0 if all(ok) else 1)
if __name__ == '__main__':
    main()
