# -*- coding: utf-8 -*-
import sys, os, json, re
臂 = sys.argv[1] if len(sys.argv) > 1 else '0'
MOD = '__internal__/語法模組'
sys.path.insert(0, MOD)
os.chdir(MOD)
os.environ['四七零'] = 臂
os.environ['拆解層'] = '1'
os.environ['降解重跑_記帳'] = '0'
import 引擎
import 英文讀解 as E
import 拆解前處理 as P
例 = [('例一', 'Carolyn practices the piano for 20 minutes a day and the violin for three times as long. If she practice six days a week, how many minutes does she spend practicing in a month with four weeks?', ['Carolyn practices the piano 20 minutes a day (a)', 'Carolyn practices the violin 3×a a day', 'she practices 6 days a week', 'a month = 4 weeks', '問 每月總分鐘']), ('例二', "The owner of a Turkish restaurant wanted to prepare traditional dishes for an upcoming celebration. She ordered ground beef, in four-pound packages, from three different butchers. The following morning, the first butcher delivered 10 packages. A couple of hours later, 7 packages arrived from the second butcher. Finally, the third butcher's delivery arrived at dusk. If all the ground beef delivered by the three butchers weighed 100 pounds, how many packages did the third butcher deliver?", ['owner 目標 prepare dishes（背景）', 'owner ordered ground beef from 3 butchers', '1 package = 4 pounds', 'butcher1 delivered 10 packages', 'butcher2 delivered 7 packages', 'butcher3 delivered a packages', 'total weight = 100', '問 a']), ('例三', 'Mike and Ted planted tomatoes. In the morning, Mike planted 50 tomato seeds while Ted planted twice as much as Mike. In the afternoon, Mike planted 60 tomato seeds while Ted planted 20 fewer tomato seeds than Mike. How many tomato seeds did they plant altogether?', ['(Mike and Ted) planted tomatoes', '[morning] Mike planted 50', '[morning] Ted planted 2×Mike', '[afternoon] Mike planted 60', '[afternoon] Ted planted Mike−20', '問 they=A+B 總共']), ('例四', "Matthew, the baker, arrives at work early every morning to make his famous caramel-apple coffee cakes for the day. It usually takes Matthew 1 hour to assemble ingredients, 1.5 hours to bake the cakes, and another 1 hour to decorate each cake with cinnamon sprinkles. One day, Matthew's oven failed to reach the correct temperature and it took twice as long for the cakes to bake as they usually take. On that day, how long did it take, in hours, for Matthew to make his famous caramel-apple coffee cakes?", ['Matthew makes cakes（背景）', 'assemble takes 1 hour', 'bake takes 1.5 hours', 'decorate takes 1 hour', '[one day] oven failed（原因）', '[one day] bake takes 2× usual', '問 當天三步總時間']), ('例五', 'Carter is twice as tall as his 24" tall dog. Betty is 12" shorter than Carter. How tall is Betty in feet?', ['dog is 24 tall', 'Carter = 2×dog', 'Betty = Carter−12', '問 Betty（feet）']), ('例六', 'Lagoon island is populated by alligators. Half the alligators are male. The rest are female. Among the females, 40% are juveniles. There are 15 adult females. How many male alligators are there?', ['island has alligators A（背景）', 'male = 0.5A', 'female = rest = A−male', 'juvenile females = 40% females', 'adult females = 15', '問 male']), ('例七', 'Roman the Tavernmaster has $20 worth of gold coins. He sells 3 gold coins to Dorothy. After she pays him, he has $12. How many gold coins does Roman have left?', ['Roman has a gold coins worth $20', 'Roman sells 3 coins to Dorothy', 'Dorothy pays Roman', '[after] Roman has $12', '問 coins left']), ('例八', "Frank is walking through a corn maze. He has already spent 45 minutes inside. He has done 4 other corn mazes and finished those in 50 minutes on average. How much longer can he spend inside if he wants to ensure that his average doesn't go above 60 minutes per maze?", ['Frank walks in maze L1（背景）', 'Frank spent 45 minutes in L1', 'Frank has done 4 other mazes', 'their average = 50 minutes', '問 x，條件 avg ≤ 60']), ('例九', "Grace is filling her pool in the backyard with a hose that sprays 50 gallons/hour. She waited for 3 hours but the pool wasn't full, so she decides to add another hose that sprays 70 gallons/hour, and after 2 more hours the pool is full. How much water can Grace's pool contain?", ['Grace fills pool with hose1', 'hose1 sprays 50 gallons/hour', 'she waited 3 hours', "pool wasn't full", 'she adds hose2', 'hose2 sprays 70 gallons/hour', 'after 2 more hours pool is full', '問 pool 容量']), ('例十', 'Paul made 68 dollars mowing lawns and 13 dollars weed eating. If he only spent 9 dollar a week, how long would the money last him?', ['Paul made 68 dollars mowing lawns', 'Paul made 13 dollars weed eating', 'Paul spends 9 dollars a week', '問 能撐幾週']), ('例十一', 'Marlee has 12 guests coming to her Halloween party. Each table will hold 3 guests. How many tables will Marlee need?', ["12 guests come to Marlee's party", 'each table holds 3 guests', '問 tables']), ('例十二', 'A restaurant made 9 hamburgers to serve during lunch . Only 3 were actually served . How many hamburgers were over from lunch ?', ['restaurant made 9 hamburgers [lunch]', '3 hamburgers were served（補名詞）', '問 剩（over from=之後）']), ('例十三', "It took Amanda 3 hours to stroll to Kimberly's house at 2 miles per hour. How far is it between Amanda's house and Kimberly's house?", ["Amanda strolled to Kimberly's house", 'it took 3 hours', 'speed = 2 miles per hour', '問 距離']), ('例十四', 'Mrs. Hilt gave 2 pieces of candy to each student in the group. The group had a total of 9 students in it. How many pieces of candy did Mrs. Hilt give away?', ['Mrs. Hilt gave 2 candy to each student（in group）', 'group has 9 students', '問 總給出']), ('例十五', 'Lucy put sixty-eight shells in her bucket. She found some more shells and now she has eighty-nine shells. How many more did she find?', ['Lucy put 68 shells in bucket', 'Lucy found some more shells', 'now Lucy has 89 shells', '問 found'])]

def 讀(q):
    報 = []
    短 = P.拆(q, 報)
    w = E.世界()
    行 = []
    for s in 短:
        if s.rstrip().endswith('?'):
            行.append((s, '問', None))
            continue
        try:
            k = '讀' if E.讀一句(s, w, 原句=False)[0] else '✗'
        except Exception as e:
            k = '例外'
            print(f'  例外 {type(e).__name__}: {e} ｜ {s}', flush=True)
        行.append((s, k, bool(re.search('\\d', s))))
    return (短, 報, 行)
總 = {'句': 0, '讀': 0, '數句': 0, '數讀': 0, '例外': 0}
組總 = dict(總)

def 計(T, 行):
    for s, k, 數 in 行:
        if k == '問':
            continue
        T['句'] += 1
        T['讀'] += k == '讀'
        T['例外'] += k == '例外'
        if 數:
            T['數句'] += 1
            T['數讀'] += k == '讀'
出 = []
一致 = []
for 名, q, 使 in 例:
    短, 報, 行 = 讀(q)
    計(總, 行)
    print(f"\n== {名}（拆步：{'、'.join(dict.fromkeys(報)) or '沒拆'}）")
    for s, k, _ in 行:
        print(f'  我們 [{k}] {s}')
    for u in 使:
        print(f'  使用者 · {u}')
    我數 = sum((1 for _, k, _ in 行 if k != '問'))
    他數 = sum((1 for u in 使 if not u.startswith('問')))
    一致.append(名) if 我數 == 他數 else None
    print(f'  條數 我們 {我數}／使用者 {他數}' + ('（一致）' if 我數 == 他數 else ''))
    出.append({'例': 名, '我們': [[s, k] for s, k, _ in 行], '使用者': 使, '拆步': 報})
for l in open(os.path.join(MOD, '分層', '變形卡', '使用者組合測_1212.jsonl'), encoding='utf-8'):
    if not l.strip():
        continue
    d = json.loads(l)
    _, _, 行 = 讀(d['題'])
    計(組總, 行)
    出.append({'例': d['題號'], '我們': [[s, k] for s, k, _ in 行]})

def 率(T):
    return f"{T['讀']}/{T['句']}（{T['讀'] / max(1, T['句']):.0%}）；含數字句 {T['數讀']}/{T['數句']}（{T['數讀'] / max(1, T['數句']):.0%}）；執行例外 {T['例外']}（另計，不算讀不懂）"
print(f"\n【四七零={臂}】與使用者短句條數一致：{len(一致)}/15（{'、'.join(一致)}）")
print(f'【四七零={臂}】短句讀懂率 例一～十五：{率(總)}')
print(f'【四七零={臂}】短句讀懂率 組合測 105：{率(組總)}')
json.dump(出, open(os.path.join(MOD, '分層', f'短句讀懂率_{臂}.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
