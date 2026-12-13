# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究' / 'A方向', MOD / '分層'):
    sys.path.insert(0, str(p))
import 逐句量尺 as Q
import 句卡模板 as SK
題 = [('換名數', [], 'Omar has 37 marbles.', ['have(omar, marble, 37, -)']), ('換名數', [], 'Kalani has 53 seashells and 29 pebbles.', ['have(kalani, seashell, 53, -)', 'have(kalani, pebble, 29, -)']), ('換名數', [], 'There are 41 chairs in the hall.', ['have(hall, chair, 41, -)']), ('換名數', [], 'Each notebook costs $7.', ['price(notebook, 7)']), ('換說法', [], 'A notebook costs $7.', ['price(notebook, 7)']), ('換名數', [], 'Priya bought 19 mangoes.', ['buy(priya, mango, 19, -)']), ('換說法', [], 'Priya purchased 19 mangoes.', ['buy(priya, mango, 19, -)']), ('換名數', [], 'Tobias writes 6 poems every week.', ['rate(tobias, poem, 6, week)']), ('代名詞接前文', ['Mira collects stamps.'], 'She has 23 stamps.', ['have(mira, stamp, 23, -)']), ('比較', [], 'Omar has 13 more marbles than Lena.', ['have(omar, marble, add(have(lena, marble, ?, -), 13), -)']), ('倍數', [], 'Priya has 4 times as many stickers as Ben.', ['have(priya, sticker, mul(4, have(ben, sticker, ?, -)), -)']), ('倍數', [], 'Ben has twice as many stickers as Priya.', ['have(ben, sticker, mul(2, have(priya, sticker, ?, -)), -)']), ('比較', [], 'Zara is 11 inches taller than Maya.', ['have(zara, inch, add(have(maya, inch, ?, -), 11), -)']), ('比較', [], 'Maya is 11 inches shorter than Zara.', ['have(maya, inch, sub(have(zara, inch, ?, -), 11), -)']), ('反轉', [], 'Lena has 13 more marbles than Omar.', ['have(lena, marble, add(have(omar, marble, ?, -), 13), -)']), ('反轉', [], 'Ben has 4 times as many stickers as Priya.', ['have(ben, sticker, mul(4, have(priya, sticker, ?, -)), -)']), ('反轉', [], 'Jo gave 3 apples to Mia.', ['give(jo, mia, apple, 3)']), ('反轉', [], 'Mia gave 3 apples to Jo.', ['give(mia, jo, apple, 3)']), ('反例', [], 'Omar does not have 37 marbles.', None), ('反例', [], 'Omar has 37 more marbles than Lena has stickers.', None), ('反例', [], 'Zara is twice as tall as Maya.', ['have(zara, inch, mul(2, have(maya, inch, ?, -)), -)'])]

def main():
    out, c = ([], {})
    for 種, 前, 句, 期 in 題:
        全 = 前 + [句]
        d = SK.讀詳(句, 全, len(全))
        got = d['行'] if d and '行' in d else []
        if 期 is None:
            r = '對（沒讀）' if not got else '錯（不該讀）'
        else:
            j = Q.判句(got, 期)
            r = '對' if j == '一致' else '沒讀' if not got else '錯'
        c.setdefault(種, {}).setdefault(r, 0)
        c[種][r] += 1
        out.append({'種': 種, '句': 句, '讀出': got, '期望': 期, '判': r, '模板': (d or {}).get('模板'), '來源': (d or {}).get('來源')})
        print(f'{r:6s} {種:6s} {句} → {got}')
    (HERE / 'result_變形.json').write_text(json.dumps({'統計': c, '逐題': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(c, ensure_ascii=False))
if __name__ == '__main__':
    main()
