# -*- coding: utf-8 -*-
import os
import sys
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import 集合表 as 集
結果 = []

def 驗(名, 實, 期):
    結果.append((名, 實 == 期, 實, 期))

def 新():
    return 集.表()

def 第30題(總, 紅份, 藍份):
    t = 新()
    jar = t.新('物', 總, [], '句0', 'marbles')
    red = t.取(jar, 紅份, '句1', 'red marbles')
    非紅 = t.差(jar, red, '句2', 'marbles that are not red')
    blue = t.取(非紅, 藍份, '句2', 'blue marbles')
    green = t.差(非紅, blue, '句2', 'green marbles')
    return (t.數(green), t.數(blue), t.數(非紅))
驗('第30題 綠', 第30題(60, F(1, 3), F(1, 4))[0], 30)
驗('第30題 藍', 第30題(60, F(1, 3), F(1, 4))[1], 10)
驗('第30題 非紅', 第30題(60, F(1, 3), F(1, 4))[2], 40)
驗('第30題換數 綠', 第30題(90, F(1, 3), F(1, 4))[0], 45)
驗('第30題換份 綠', 第30題(80, F(1, 4), F(1, 3))[0], 40)
驗('第30題不整除→拒', 第30題(50, F(1, 3), F(1, 4))[0], None)

def 排容(全, a, b, 交=None, 互斥=False):
    t = 新()
    U = t.新('人', 全, [], '句0', 'students')
    A = t.新('人', a, [], '句1', 'students who like A')
    B = t.新('人', b, [], '句1', 'students who like B')
    t.關(A, '子集', U)
    t.關(B, '子集', U)
    if 互斥:
        t.標互斥(A, B)
    if 交 is not None:
        t.交(A, B, '句2', 'like both', 交)
    聯 = t.聯(A, B)
    都不 = t.差(U, 聯, '問', 'neither')
    return (t.數(都不), t.數(聯))
驗('排容 neither', 排容(30, 18, 15, 7)[0], 4)
驗('排容 聯', 排容(30, 18, 15, 7)[1], 26)
驗('排容換數 neither', 排容(40, 25, 20, 10)[0], 5)
驗('排容 交未知→拒', 排容(30, 18, 15)[0], None)
驗('排容 交未知 聯→拒', 排容(30, 18, 15)[1], None)
驗('互斥 直接相加', 排容(30, 10, 12, 互斥=True)[1], 22)
驗('互斥 neither', 排容(30, 10, 12, 互斥=True)[0], 8)
驗('聯大於全集→拒', 排容(20, 18, 15, 1)[0], None)

def 只A(a, b, 交):
    t = 新()
    A = t.新('人', a, [], '', 'A')
    B = t.新('人', b, [], '', 'B')
    k = t.交(A, B, '', 'both', 交)
    return t.數(t.差(A, k, '', 'only A'))
驗('只 A', 只A(18, 15, 7), 11)
驗('只 A 換數', 只A(30, 12, 5), 25)

def 杯子(箱, 每, 壞每):
    t = 新()
    cups = t.新('物', 箱 * 每, [], '句0', 'cups')
    壞 = t.取(cups, 箱 * 壞每, '句1', 'damaged cups')
    好 = t.補(cups, 壞, '問', 'undamaged cups')
    return (t.數(好), t.加總([好, 壞]), t.加總([cups, 壞]))
驗('第23題 完好', 杯子(3, 8, 2)[0], 18)
驗('第23題換數 完好', 杯子(4, 10, 3)[0], 28)
驗('互補兩狀態可加回全', 杯子(3, 8, 2)[1], 24)
驗('子集不加回母集→拒', 杯子(3, 8, 2)[2], None)

def 全除(包, 每, k):
    t = 新()
    packs = t.新('物', 包, [], '句0', 'packs')
    opened = t.排除(packs, k, '句1', 'opened packs')
    n = t.數(opened)
    return None if n is None else n * 每
驗('第26題 all but 2', 全除(6, 5, 2), 20)
驗('all but 換數', 全除(9, 4, 3), 24)
驗('all but 超過→拒', 全除(2, 5, 3), None)

def 剩下(總, 走, 再取):
    t = 新()
    birds = t.新('物', 總, [], '句0', 'birds')
    飛走 = t.取(birds, 走, '句1', 'birds that flew out')
    剩 = t.差(birds, 飛走, '句1', 'remaining birds')
    子 = t.取(剩, 再取, '句1', '4 of the remaining birds')
    return (t.數(剩), t.數(子), t.是子集(子, birds))
r = 剩下(18, 5, 4)
驗('第24題 剩下', r[0], 13)
驗('第24題 4 of the remaining', r[1], 4)
驗('第24題 子集鏈仍屬母', r[2], True)
驗('取超過剩下→拒', 剩下(10, 8, 5)[1], None)

def 名字子集():
    t = 新()
    roses = t.新('物', 40, [], '', 'roses')
    red = t.新('物', 15, [], '', 'red roses')
    daisies = t.新('物', 20, [], '', 'daisies')
    t.標互斥(roses, daisies)
    return (t.是子集(red, roses), t.加總([red, roses]), t.加總([roses, daisies]))
r = 名字子集()
驗('red roses ⊂ roses（同中心詞）', r[0], True)
驗('子群不加回（red roses+roses）→拒', r[1], None)
驗('互斥可加（roses+daisies）', r[2], 60)
t = 新()
r1 = t.新('物', 40, [], '', 'rose')
r2 = t.新('物', 15, [], '', 'rose')
t.標互斥(r1, r2)
驗('同名兩節點 是子集→None（分不出）', t.是子集(r2, r1), None)
驗('同名兩節點 即使標互斥也不加→None', t.加總([r1, r2]), None)
驗('同名兩節點 可相加→False', t.可相加(r1, r2), False)
r3 = t.新('物', 15, [], '', 'red rose')
驗('修飾語保留時 red rose⊂rose 照判', t.是子集(r3, r1), True)
t = 新()
x = t.新('物', 10, [], '', 'x')
驗('運算接不存在節點→None 不丟例外', t.差(x, '沒有這個'), None)
驗('數 不存在節點→None', t.數('沒有'), None)
os.environ['集合運算'] = '0'
驗('開關關 → 數 回 None', 第30題(60, F(1, 3), F(1, 4))[0], None)
os.environ.pop('集合運算')
驗('詞表 the rest', (集.運算詞('the rest') or {}).get('運算'), '補')
驗('詞表 都', (集.運算詞('都') or {}).get('運算'), '交')
驗('詞表 all but', (集.運算詞('all but') or {}).get('運算'), '排除')
t = 新()
a = t.新('物', 5, [], '', 'a')
b = t.取(a, 2, '', 'b')
驗('輸出 節點欄位不變', sorted(t.輸出()['節點'][1].keys()), sorted(['ID', '型別', '基數', '成員', '來源', '名', '屬']))
壞 = [x for x in 結果 if not x[1]]
for 名, ok, 實, 期 in 結果:
    if not ok:
        print('✗', 名, '實', 實, '期', 期)
print(('全過' if not 壞 else '有錯') + f' {len(結果) - len(壞)}/{len(結果)}')
sys.exit(1 if 壞 else 0)
