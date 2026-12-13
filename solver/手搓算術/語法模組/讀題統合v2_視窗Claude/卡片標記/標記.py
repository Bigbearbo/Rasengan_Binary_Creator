# -*- coding: utf-8 -*-
import sys, os, json, re, collections, datetime
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句')]
from fractions import Fraction as F
import 解析 as J
from 分層 import 閱讀測驗 as T, 轉換層 as C
大類表 = [('分層沒接這個概念', ('轉換層未涵蓋', '式子不支援')), ('有未讀句', ('有未讀句',)), ('卡寫壞', ('問題不是剛好一個', '不是數字', '格式例外', '參數個數不對', '擁有 時點不明', '變化量未知', '部分整體的部分', '主體帶量詞')), ('缺一格', ('解不出', '沒有這個帳', '沒有這個率', '沒有這個時點', '沒有這個單價', '同帳兩個起始', '部分的帳不明', '沒有這筆成本', '沒有這段時間', '換算表沒有')), ('有事實沒用到', ('有事實沒用到',)), ('互相矛盾', ('矛盾', '同一個整體有兩句')), ('答案不合理', ('非整數答案', '答案為負', '分母')), ('守門擋下', ('出處守門', '時間單位', '率沒有乘上量', '單位'))]

def 大類(why):
    for 名, 鍵 in 大類表:
        if any((k in why for k in 鍵)):
            return 名
    return '其他'

def 概念們(ps):
    out = collections.Counter()

    def 走(x):
        if isinstance(x, dict):
            out[x.get('概念')] += 1
            for q in x.get('參數', []):
                走(q)
        elif isinstance(x, list):
            for q in x:
                走(q)
    for s in ps:
        走(s)
    return dict(out)
if __name__ == '__main__':
    題 = json.load(open(sys.argv[1], encoding='utf-8'))
    標 = json.load(open(sys.argv[2], encoding='utf-8')) if sys.argv[2] != '-' else {}
    來源 = sys.argv[4] if len(sys.argv) > 4 else '輸入包讀法A'
    版 = '分層 v0.28 全功能（寬）＋層守門'
    今 = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    統 = collections.Counter()
    with open(sys.argv[3], 'w', encoding='utf-8') as f:
        for d in 題:
            行 = (d.get('reads', {}).get('A') or {}).get('lines') or []
            列 = {'題號': d['id'], '卡的來源': 來源, '行數': len(行), '有第二張卡': bool((d.get('reads', {}).get('B') or {}).get('lines')), '標記者': '視窗Claude', '用什麼判': 版, '時間': 今}
            try:
                ps = J.parse(行)
            except Exception as e:
                列.update(判定='讀不進來', 拒因大類='卡寫壞', 拒因=f'解析例外：{type(e).__name__}')
                f.write(json.dumps(列, ensure_ascii=False) + '\n')
                統['讀不進來', '卡寫壞'] += 1
                continue
            r = T.算(ps)
            未 = [re.sub('[：（(「].*', '', str(s['參數'][-1]))[:16] for s in ps if s.get('概念') == '未讀']
            列['概念'] = 概念們([s for s in ps if s.get('概念') != '未讀'])
            列['未讀句數'] = len(未)
            列['未讀理由'] = sorted(set(未))
            if r['status'] == 'ok':
                列['答'] = r['value']
                if d['id'] in 標:
                    try:
                        列['判定'] = '對' if F(r['value']) == F(str(標[d['id']]).replace(',', '')) else '錯'
                    except Exception:
                        列['判定'] = '算得出（標答不是數）'
                else:
                    列['判定'] = '算得出（沒對標答）'
                列['拒因大類'] = ''
            else:
                why = str(r.get('reason') or '')
                列.update(判定='拒', 拒因大類=大類(why), 拒因=why[:60])
            統[列['判定'], 列.get('拒因大類', '')] += 1
            f.write(json.dumps(列, ensure_ascii=False) + '\n')
    for k, v in sorted(統.items(), key=lambda kv: -kv[1]):
        print(v, k)
