# -*- coding: utf-8 -*-
import json
import os
import sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
sys.path.insert(0, MOD)
sys.path.insert(0, os.path.join(MOD, '分層'))
os.environ.setdefault('英文讀解', '1')
import 英文讀解 as ER
七例 = [('train-46', '練琴（頻率句讀成 rate＋動詞加總＋量綱鏈）'), ('train-144', '肉販（規格＋來源序數＋未知量 a＋列等式）'), ('train-213', '番茄（主詞群 they＋while 拆兩子句＋比較指回同時點＋時段小計）'), ('train-870', '烤蛋糕（製作＝各步驟加總＋usually 預設值＋One day 只覆寫一步）'), ('train-983', '身高（屬性函數 tall(x)＋符號單位 ”＋問句換單位 feet）'), ('train-1009', '短吻鱷（Half／The rest＋子集百分比＋補集推測）'), ('train-1107', '金幣（worth 價值等同＋起始錢預設 0＋賣出／付款交易事件）')]
題文 = {'train-1107': ('Roman the Tavernmaster has $20 worth of gold coins. He sells 3 gold coins to Dorothy. After she pays him, he has $12. How many gold coins does Roman have left?', '2')}

def _顯(v):
    return str(v.numerator) if v.denominator == 1 else str(float(v)) + f'（= {v}）'

def 一題(號, 題, 標, 說明=''):
    r = ER.解(題)
    out = [f'{號}\u3000標答 {標}\u3000{說明}', f'【原句】{題}', '【短句與變數】']
    等 = []
    所 = []
    for x in r['過程']:
        if x.startswith('等式：'):
            等.append(x)
        elif x.startswith('所求：'):
            所.append(x)
        elif x.startswith('答：'):
            pass
        else:
            out.append('  ' + x)
    for x in 所:
        out.append('  ' + x)
    out.append('【等式】' if 等 else '【等式】（直接由短句的等式／加總算，沒有另外列方程）')
    for x in 等:
        out.append('  ' + x)
    if r['status'] != 'ok':
        out.append(f"【答】拒答（{r['拒因']}）\u3000【判】拒")
        return ('\n'.join(out), None)
    v = r['value']
    try:
        對 = v == Fraction(str(標))
    except Exception:
        對 = False
    out.append(f'【答】{_顯(v)}' + ('\u3000（推測：猜測補位用了補集）' if r['推測'] else '') + f"\u3000【判】{('對' if 對 else '錯 ★')}")
    return ('\n'.join(out), 對)

def main():
    路徑 = sys.argv[1] if len(sys.argv) > 1 else '__internal__/英文拆解_解題過程_使用者六例.txt'
    sc = os.path.join(MOD, '英文階梯', '使用者六例題.json')
    d = json.load(open(sc, encoding='utf-8')) if os.path.exists(sc) else {}
    塊, 判 = ([], [])
    for 號, 說 in 七例:
        q, g = 題文.get(號) or d.get(號) or (None, None)
        if not q:
            continue
        t, ok = 一題(號, q, g, 說)
        塊.append(t)
        判.append(ok)
    var = []
    p = os.path.join(MOD, '分層', '變形卡', '讀英文三_七例.jsonl')
    vo = 0
    for ln in open(p, encoding='utf-8'):
        c = json.loads(ln)
        r = ER.解(c['題'])
        好 = r['status'] == 'ok' and r['value'] == Fraction(c['期望'])
        vo += 好
        var.append(f"  {('對' if 好 else '錯/拒')}\u3000{c['題號']}\u3000期望 {c['期望']}\u3000讀英文讀解答 {(_顯(r['value']) if r['status'] == 'ok' else '拒（' + r['拒因'] + '）')}\u3000〔{c['說明']}〕")
    頭 = ['使用者七例解題過程（讀英文線第三任 12-03）', '方法＝使用者的拆法：英文 → 短句＋命名變數 → 等式 → 解方程；所求是動詞就動詞加總。純程式，不叫模型，詞從 英文階梯\\概念詞表.json 查。', f'成績：七例 對 {sum((1 for x in 判 if x))}／錯 {sum((1 for x in 判 if x is False))}／拒 {sum((1 for x in 判 if x is None))}；變形題（換數字換名字、870 配對）對 {vo}／{len(var)}', '=' * 70]
    尾 = ['', '=' * 70, '變形題（期望值手算）'] + var
    open(路徑, 'w', encoding='utf-8').write('\n'.join(頭) + '\n' + '\n\n'.join(塊) + '\n' + '\n'.join(尾) + '\n')
    print(路徑, [x for x in 判], f'{vo}/{len(var)}')
if __name__ == '__main__':
    main()
