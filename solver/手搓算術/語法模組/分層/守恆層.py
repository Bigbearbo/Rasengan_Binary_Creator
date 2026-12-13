# -*- coding: utf-8 -*-
from .底層 import 概念, 式
from . import 概念庫 as 庫
去處詞, 來源詞, 變狀態詞 = (庫.視圖('流出'), 庫.視圖('流入'), 庫.視圖('變狀態'))
去處詞_中, 變狀態詞_中 = (庫.視圖('流出', 'zh'), 庫.視圖('變狀態', 'zh'))
狀態名 = {c: r['標記']['狀態名'] for c, r in 庫.庫.items() if r['上位'] == '流出'}
結束狀態 = 庫.標記的('類', '結束狀態')
轉手類 = 庫.標記的('類', '轉手')
預設對象 = 'other'
例子 = ['吃下肚：蘋果不在桌上了，在吃的人肚子裡（消化中）——問「誰吃了多少」就是問這一格', '花掉的錢在對方手上', '便當吃完＝盒子變空（容器層）＋飯進了吃的人肚子（守恆層）']

def 去處格(物, 去處類):
    return f'{物}｜{去處類}'

def _登記(w, 主體, 物, 格主, 類):
    if not hasattr(w, '去處表'):
        w.去處表 = {}
    w.去處表.setdefault((主體, 物), [])
    if (格主, 類) not in w.去處表[主體, 物]:
        w.去處表[主體, 物].append((格主, 類))

@概念('流出')
def 流出(w, 主體, 物, 量, 去處類='減少', 對象=None, 時點=None):
    n = 式.常(量)
    if 去處類 in 轉手類:
        格主 = 主體
        if not hasattr(w, '轉手'):
            w.轉手 = []
        w.轉手.append((主體, 物, n, 去處類, 對象 if 對象 is not None else 預設對象))
    else:
        格主 = 對象 if 對象 is not None else 主體
    k = 去處格(物, 去處類)
    if 去處類 in set(變狀態詞.values()):
        from .分類層 import 類帳
        格主, k = (主體, 類帳(物, '狀態', 去處類))
    if (格主, k) not in w.階段:
        w.設(w.起(格主, k), 0)
    w.帳本(主體, 物, -n, 時點)
    w.帳本(格主, k, n)
    _登記(w, 主體, 物, 格主, k)
    return n

@概念('指認')
def 指認(w, 名):
    if not hasattr(w, '對象別名'):
        w.對象別名 = set()
    w.對象別名.add(名)
    return 名

@概念('收到')
def 收到(w, 對象, 物, 來自=None):
    名 = {對象} | ({預設對象} if 對象 in getattr(w, '對象別名', ()) else set())
    項 = [n for 主, 物2, n, 類, 到 in getattr(w, '轉手', []) if 物2 == 物 and 到 in 名 and (來自 is None or 主 == 來自)]
    return w.和(項) if 項 else 式.常(0)

@概念('交易')
def 交易(w, 主體, 錢, 金額, 貨=None, 數量=None, 對象=None):
    流出(w, 主體, 錢, 金額, '付出', 對象)
    if 貨 is not None and 數量 is not None:
        流入(w, 主體, 貨, 數量, '買進')
        if not hasattr(w, '轉手'):
            w.轉手 = []
        w.轉手.append((對象 if 對象 is not None else 預設對象, 貨, 式.常(數量), '賣出', 主體))
    return 式.常(金額)

@概念('流入')
def 流入(w, 主體, 物, 量, 來源類='增加', 時點=None):
    n = 式.常(量)
    k = 去處格(物, '來自' + 來源類)
    if (主體, k) not in w.階段:
        w.設(w.起(主體, k), 0)
    w.帳本(主體, 物, n, 時點)
    w.帳本(主體, k, n)
    return n

@概念('累計')
def 累計(w, 格主, 物, 去處類):
    if 去處類 in set(變狀態詞.values()):
        from .分類層 import 類帳
        return w.量(格主, 類帳(物, '狀態', 去處類))
    return w.量(格主, 去處格(物, 去處類))

@概念('總流出')
def 總流出(w, 主體, 物):
    return w.和([w.量(格主, k) for 格主, k in getattr(w, '去處表', {}).get((主體, 物), [])])

@概念('守恆')
def 守恆(w, 主體, 物):
    入 = [w.量(主體, k) for o, k in list(w.階段) if o == 主體 and k.startswith(去處格(物, '來自'))]
    return (w.和([w.量(主體, 物), 總流出(w, 主體, 物)]), w.和([w.起(主體, 物)] + 入))

def 動詞去處(原文):
    記, _ = 庫.找(原文, ('流出', '變狀態'))
    return 記['概念'] if 記 is not None else None
