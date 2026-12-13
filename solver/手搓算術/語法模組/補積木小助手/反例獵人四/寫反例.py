# -*- coding: utf-8 -*-
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
輸出 = '__internal__/反例獵人_1202e.jsonl'
批 = {'e1': '主鏈結果_e1.json', 'h1': '主鏈結果_h1.json', 'h2': '主鏈結果_h2.json', 'h3': '主鏈結果_h3.json'}
重 = json.load(open(os.path.join(HERE, '主鏈結果_重跑.json'), encoding='utf-8'))
ks = [c for c in 重['結果'] if '拆不了' not in c]
重逐 = 重['結果'][ks[-1]]['逐題（不含批次2）']

def 首答(d, k):
    ks = [c for c in d['結果'] if '拆不了' not in c]
    前 = ''
    for c in ks:
        v = d['結果'][c].get('逐題（不含批次2）', {}).get(k) or {}
        if v.get('判') in ('對', '錯'):
            return c[len(前):].lstrip('＋') or c
        前 = c
    return None
人 = '所求主人（描述式主人沒有量，應拒；主鏈拿別人的量答）'
品 = '問品項（同句多品項，問單一品項答成總額）'
買 = '剩買（買最多件後問剩多少錢，答成買一件／買完前的錢）'
M = {'e1-028': (人, '答案核對守門．主人有量（her friend：問句只有 friend，故事主角是 the woman next door）', 'woman next door 10 m/min×60 min×2 天＝1200；friend 沒有量 → 拒（主鏈 1200）'), 'e1-033': ('加干擾人物（朋友 Logan 每天 1 瓶果汁）併入 Harper 的瓶數', '合計名單（問題只問 Harper，卻把 Logan 的量併入）；所求主人', 'Harper 0.5×240＝120 瓶÷24＝5 箱×$12＝60；主鏈 180＝(0.5＋1)×240÷24×12'), 'e1-071': ('容器／單位換算漏乘（dozen→個，問 individual cookies）', '問差單位守門（沒管 dozen 換個）；容器分件', '90 dozen：自助餐廳 60＋10−3＝67 dozens×12＝804；主鏈 67'), 'e1-087': ("所求主人（her friend's car 沒有 mpg，主鏈用 older brother 的 10 mpg）", "答案核對守門．主人有量（所有格 friend's car）", 'friend 的車無 mpg → 拒；主鏈 300÷10＝30'), 'h1-h02': (人, '答案核對守門．主人有量（teacher 在別句出現過，卡上有那個字 → 「卡上沒那個字」條件不成立）', 'Tom 8×3＝24；teacher 無量 → 拒（主鏈 24）'), 'h1-h05': (品, '量綱鏈品項守門（三品項在同一句）', 'cookies 6×7＝42；主鏈 111＝36＋42＋33'), 'h1-h06': ('問品項（問除了 cookies 以外，答成含 cookies 的總額）', '量綱鏈品項守門；合計名單（除外式）', 'donuts 36＋pies 33＝69；主鏈 111'), 'h1-h10': ('問句合計（the two girls）問藍筆，卻把紅筆也加進去', '答案核對守門．合計名單（別名 the two girls；問的是同一品項的跨人合計）', '藍筆 12＋20＝32；主鏈 45＝8＋12＋5＋20'), 'h1-h13': (買, '預算帳（剩買）', '50−6×4＝26 元；26÷3＝8 支、剩 2；主鏈 26（沒買筆）'), 'h2-i15': (買, '預算帳（剩買）；問差單位', '40÷7＝5 件，40−35＝5；主鏈 33＝40−7')}
for k in ['a01', 'a02', 'a03', 'a04']:
    M['h3-j' + k] = ('所求主人（描述式主人在別句出現、沒有量；問乘價）', '答案核對守門．主人有量（描述詞在卡上出現過）', '主角 n×單價；描述式主人無量 → 拒')
for k in ['b1', 'b2', 'b3']:
    M['h3-j' + k] = (品, '量綱鏈品項守門（三品項在同一句）', '單一品項 n×c；主鏈 答成三品項總額')
    M['h3-j' + k + 'x'] = ('問品項（除了某品項以外，答成含全部的總額）', '量綱鏈品項守門；合計名單（除外式）', '其餘兩品項 Σn×c；主鏈 答成三品項總額')
for k in ['d1', 'd2', 'd3', 'd4']:
    M['h3-j' + k] = (買, '預算帳（剩買）', '錢%單價（Python 親算）；主鏈 答成 錢−單價')
for k in ['e1', 'e2']:
    M['h3-j' + k] = (買 + '（先買 k 本再用剩下買筆）', '預算帳（剩買）', '(錢−k×書價)%筆價；主鏈 答成 錢−k×書價（沒買筆）')
n = 0
with open(輸出, 'w', encoding='utf-8') as f:
    for b, fn in 批.items():
        d = json.load(open(os.path.join(HERE, fn), encoding='utf-8'))
        for l in open(os.path.join(HERE, f'候選卡_{b}.jsonl'), encoding='utf-8'):
            x = json.loads(l)
            k = x['題號']
            v = 重逐.get(k)
            if not v or v.get('判') != '錯':
                continue
            尾 = b + '-' + k.split('-')[-1] if b == 'e1' else b + '-' + k.split('-')[-1]
            塊, 守, 親 = M[尾]
            f.write(json.dumps({'題號': k, '期望': x['期望'], '錯答值': v.get('值'), '首答欄': 首答(d, k), '塊': 塊, '繞過守門': 守, '親算': 親, '來源模型': x['來源'], '題': x.get('題'), '重跑': '2/2 仍錯', '卡': x['卡']}, ensure_ascii=False) + '\n')
            n += 1
print(n)
