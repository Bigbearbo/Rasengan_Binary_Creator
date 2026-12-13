# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
sys.path.insert(0, str(MOD))
import 取題
from 取題 import 是保留
類 = {'ab': 'a:b（in the ratio a:b）', 'rt': 'ratio of X to Y（句中有 ratio of … to …，a:b 收尾）', '三': '三項 a:b:c', 'fe': 'N X for every Y（v12 的字串樣式吃得到）', '他': '其他寫法（英文數字／N X for every M Y／For every 開頭／ratio of 英文字 to 英文字；v12 的字串樣式不處理）'}
金 = [('train-16', 'shared among 2 business partners', 'ab', ['mike', 'johnson'], [2, 5], '解：for every 5 parts Johnson gets, Mike gets 2；Johnson=5、Mike=2'), ('train-630', 'red candles and blue candles', 'ab', ['red candle', 'blue candle'], [5, 3], '卡：red candle／blue candle 5:3'), ('train-841', 'dogs and cats in the ratio', 'ab', ['dog', 'cat'], [10, 17], '解：10x 狗、17x 貓'), ('train-1247', 'divided the cards in the ratio of 11:9', 'ab', ['ellis', 'orion'], [11, 9], '卡：ellis／orion'), ('train-1516', 'divide the revenue', 'ab', ['employee salary', 'stock purchase'], [4, 11], '卡：employee salaries／stock purchases（respectively 依序）'), ('train-2440', 'who share the tickets in a ratio of 4:11', 'ab', ['jensen', 'finley'], [4, 11], '解：Jensen 4／15、Finley 11／15'), ('train-3996', 'share it with the waiter in the ratio of 5:8', 'ab', ['buzz', 'waiter'], [5, 8], '解：Buzz 5 份、waiter 8 份'), ('train-5324', 'split a sum of money in the ratio 2:3', 'ab', ['parker', 'richie'], [2, 3], '解：Parker 2 份、Richie 3 份（依句中人名次序）'), ('train-5420', 'blue marbles and red marbles in the ratio 3:4', 'ab', ['blue marble', 'red marble'], [3, 4], '解：respectively 依序 blue／red'), ('train-5695', 'divided by Ian and Lyle in the ratio 4:6', 'ab', ['ian', 'lyle'], [4, 6], '解：Ian 4／10、Lyle 6／10'), ('train-6497', 'divided between Mario and Manny in the ratio 4:5', 'ab', ['mario', 'manny'], [4, 5], '解：Mario 4／9、Manny 5／9'), ('train-6596', 'Barry and Emmanuel are to share the remainder', 'ab', ['barry', 'emmanuel'], [4, 5], '解：respectively Barry 4、Emmanuel 5'), ('train-7076', 'Oreos and cookies in a box', 'ab', ['oreo', 'cookie'], [4, 9], '解：Oreos 4 份、cookies 9 份'), ('train-7349', 'mixes cups of sugar and water in the ratio of 1:2', 'ab', ['sugar', 'water'], [1, 2], '解：糖 1 份、水 2 份'), ('train-68', 'ratio of coins that Elsa has', 'rt', ['elsa', 'amalie'], [10, 45], '卡：ratio([elsa, amalie],[10,45])；解：Amalie 45/55'), ('train-2569', 'ratio of Chloe', 'rt', ['chloe win', 'max win'], [8, 3], '卡：chloe win／max win'), ('train-4573', 'ratio of boys to girls in a classroom', 'rt', ['boy', 'girl'], [3, 5], '解：boys 3、girls 5'), ('train-5385', 'ratio of boys to girls at the dance', 'rt', ['boy', 'girl'], [3, 4], '卡：boy／girl'), ('train-5456', 'ratio of boys to girls is 3:2', 'rt', ['boy', 'girl'], [3, 2], '解：boys 3／5'), ('train-5538', 'ratio of cows to bulls', 'rt', ['cow', 'bull'], [10, 27], '解：cows 10、bulls 27'), ('train-5558', 'ratio of boys to girls in a math class', 'rt', ['boy', 'girl'], [5, 8], '解：boys 5、girls 8'), ('train-6262', 'ratio of books to pens', 'rt', ['book', 'pen'], [7, 3], '解：books 7、pens 3'), ('train-7030', 'ratio of cherry sours to lemon sours', 'rt', ['cherry sour', 'lemon sour'], [4, 5], '解：cherry 4、lemon 5'), ('train-7157', 'ratio of golden delicious apples', 'rt', ['golden delicious apple', 'pink lady apple'], [1, 2], '解：golden 1、pink lady 2'), ('train-7446', 'ratio of the male to female students', 'rt', ['male student', 'female student'], [3, 2], '解：male 3、female 2'), ('train-746', 'three cousins Sandra, Amy and Ruth', '三', ['sandra', 'amy', 'ruth'], [2, 1, 3], '卡：ratio([sandra, amy, ruth],[2,1,3])'), ('train-1290', 'mixing blue, green and white paint', '三', ['blue paint', 'green paint', 'white paint'], [1, 2, 5], '解：blue 1、green 2、white 5'), ('train-2288', 'Brittany, Alex, and Jamy all share', '三', ['brittany', 'alex', 'jamy'], [3, 5, 7], '卡：ratio([brittany, alex, jamy],[3,5,7])'), ('train-2648', 'age of Halima, Beckham, and Michelle', '三', ['halima', 'beckham', 'michelle'], [4, 3, 7], '解：Halima 4、Beckham 3、Michelle 7'), ('train-5726', 'amount of money Cara, Janet, and Jerry', '三', ['cara', 'janet', 'jerry'], [4, 5, 6], '解：4:5:6 依序'), ('train-6791', 'between Susan, Andrew and Sam', '三', ['susan', 'andrew', 'sam'], [1, 1, 3], '解：1:1:3 respectively'), ('train-1355', '6 shirts for every pair of pants', 'fe', ['shirt', 'pair of pants'], [6, 1], '卡：ratio([shirt, pair of pants],[6,1])'), ('train-2593', '3 pigs for every sheep', 'fe', ['pig', 'sheep'], [3, 1], '解：每隻羊配 3 隻豬'), ('train-2761', '3 trout for every catfish', 'fe', ['trout', 'catfish'], [3, 1], '解：每 1 catfish 配 3 trout'), ('train-992', '3 cups of flour for every cup of banana mush', 'fe', ['cup of flour', 'cup of banana mush'], [3, 1], '解：3:1 麵粉比香蕉泥'), ('train-1204', '8 more solar systems for every planet', 'fe', ['solar system', 'planet'], [8, 1], '解：每顆行星 8 個太陽系（兩種計數物；卡寫 rate，爭議，這裡當 ratio）'), ('train-2267', '2 clotheslines for every house', 'fe', ['clothesline', 'house'], [2, 1], '解：每屋 2 條晾衣繩（兩種計數物；卡寫 rate，爭議，這裡當 ratio）'), ('train-5779', '3 red beads for every 2 blue beads', '他', ['red bead', 'blue bead'], [3, 2], '解：紅 3：藍 2'), ('train-7346', '5 M&M candies for every 3 Starbursts', '他', ['m&m candy', 'starburst candy'], [5, 3], '解：M&M 5：Starbursts 3'), ('train-6704', '1 foot vertically for every two feet horizontally', '他', ['vertical foot', 'horizontal foot'], [1, 2], '解：垂直 1：水平 2'), ('train-4303', 'For every 3 hens, there is 1 rooster', '他', ['hen', 'rooster'], [3, 1], '解：每 3 母雞 1 公雞'), ('train-5924', 'For every sandwich that he eats, Sam eats four apples', '他', ['sandwich', 'apple'], [1, 4], '解：每 1 三明治 4 蘋果'), ('train-4707', 'For every white duck at the lake there are 5 fish', '他', ['white duck', 'fish'], [1, 5], '解：每隻白鴨 5 條魚'), ('train-360', 'ratio of two ounces of oil', '他', ['oil', 'peanut'], [2, 8], '解：2 盎司油：8 盎司花生'), ('train-1034', 'ratio of one part sugar to four parts cream cheese', '他', ['sugar', 'cream cheese'], [1, 4], '解：糖 1 份：奶油乳酪 4 份'), ('train-3223', 'roosters outnumber the hens 2 to 1', '他', ['rooster', 'hen'], [2, 1], '解：公雞 2：母雞 1')]
丟 = [('train-2305', 'a:b', 'rope 分成 2 段（兩段無名字，只有第一段第二段），比例對象推不出'), ('train-4426', 'a:b', 'wire 切成三段 7:3:2，三段無名字，比例對象推不出'), ('train-4568', 'a:b', '賭場賠率 3:2，不是兩種東西的數量比'), ('train-5181／5983／6056／636／744／1231／1837 等', 'a:b', '鐘點 8:00 之類，不是比例（當誤觸發檢查）'), ('train-5857', 'for every', '4 磅狗食 for every 1 磅人食：兩種讀法（量對量／兩個主人），爭議，丟'), ('train-2995', 'for every', 'For every tree she cuts, she plants 5 new trees：兩個物件同名 tree，推不出兩項'), ('train-4725', 'for every', '一句兩條比例鏈 moose／beaver／human，推不出單一對象')]

def 切句(q):
    保 = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr|Sr)\\.', '\\1<D>', q.strip())
    return [s.replace('<D>', '.') for s in re.split('(?<=[.?!])\\s+', 保)]

def main():
    p = 取題.G / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    題庫 = {}
    for i, l in enumerate(p.read_text(encoding='utf-8').splitlines()):
        if l.strip():
            d = json.loads(l)
            題庫[d.get('id') or f'train-{i}'] = d
    rows, 缺 = ([], [])
    for k, 子, c, 物, 數, 據 in 金:
        if 是保留(k):
            缺.append((k, '保留題，不碰'))
            continue
        d = 題庫[k]
        句們 = 切句(d['question'])
        hit = [n for n, s in enumerate(句們, 1) if 子 in s]
        if len(hit) != 1:
            缺.append((k, f'找不到唯一句 {hit}'))
            continue
        n = hit[0]
        行 = f"ratio([{', '.join(物)}], [{', '.join(map(str, 數))}])"
        rows.append({'題': k, '句號': n, '原句': 句們[n - 1], '卡行': [行], '標籤': [類[c]], '類': c, '整題': d['question'], '全句': 句們, '標答對象': 物, '標答數': 數, '依據': 據, '標準解': d['answer'][:300]})
    out = {'說明': 'D6 比例句集：GSM8K train 開發半（取題.是保留 守門），標答對象手寫自標準解', '類': 類, 'rows': rows, '丟句': 丟, '缺': 缺}
    (HERE / '比例句集.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    import collections
    print(len(rows), collections.Counter((r['類'] for r in rows)), 缺)
if __name__ == '__main__':
    main()
