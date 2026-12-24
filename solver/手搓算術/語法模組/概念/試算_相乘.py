# -*- coding: utf-8 -*-
import 基本
import 螺旋語 as 語
from 概念 import 傳行, 相乘
from 概念.每個帶幾 import _是一種

def 答(題):
    import 題文正規
    句 = [x.strip() for x in 題文正規.切句(題)]
    if len(句) < 2 or not 句[-1].endswith('?') or sum((x.endswith('?') for x in 句)) != 1:
        return (None, '不是剛好一個問句在最後', [])
    桌 = 傳行.傳(句[:-1])
    行 = [r for _, _, r in 桌.行]
    if (因 := (桌.擋([]) or 桌.漏的數())):
        return (None, f'擋：{因}', 行)
    數 = len(桌.每個數())
    問 = 基本.讀(句[-1])
    數們, 詞 = (語.取欄(問, '數'), {d['號']: d for d in 語.取欄(問, '詞')})
    x = [d for d in 數們 if d['值'] == 'x']
    if len(x) != 1 or len(數們) != 1 or 語.取欄(問, '要') or any(('比較' in d.values() for d in 語.取欄(問, '字'))) or any((d['角色'] == '剩' for d in 語.取欄(問, '角'))):
        return (None, '問句不是單純問幾個', 行)
    的, 類 = (詞.get(x[0]['跟'], {}), {d['類'] for d in 語.取欄(問, '類')})
    if 的.get('型別') == '錢' or (not 的 and x[0]['原字'].lower() == 'how much' and 類 & {'用掉', '交出去', '用錢換進來', '用錢換出去', '是'}):
        要 = '錢'
    elif 的:
        要 = 的['原形']
    else:
        return (None, '問的東西不清楚', 行)
    們 = [d for d in 桌.取('乘') if not d['每'] and (not d['情形']) and (d['物'] == 要 or (要 != '錢' != d['物'] and (_是一種(d['物'], 要) or 相乘._換(1, d['物'], 要))))]
    全 = [d for d in 們 if len(d['從'].split()) == 數]
    if len(全) != 1:
        return (None, f'候選 {len(們)} 個，用到全部 {數} 個數的 {len(全)} 個', 行)
    v = 相乘.F(全[0]['值'])
    return (str(相乘._換(v, 全[0]['物'], 要) or v) if 要 != '錢' else str(v), '', 行)
