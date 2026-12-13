# -*- coding: utf-8 -*-
import json, random, os
R = random.Random(1205)
HERE = os.path.dirname(os.path.abspath(__file__))
名 = ['Ann', 'Ben', 'Cara', 'Dev', 'Eli', 'Fay', 'Gus', 'Hana', 'Ivan', 'Jo', 'Kim', 'Leo', 'Mona', 'Ned', 'Ola', 'Pia']
物 = ['sticker', 'coin', 'marble', 'card', 'stamp', 'seed', 'pencil', 'bead']
out = []

def add(類, 種, 句們, 期, 備=''):
    卡 = [f'{p}. "{s}" #{i + 1}' for i, (p, s) in enumerate(句們)]
    out.append({'題號': f'變形-獵1205-{len(out) + 1:03d}', '期望': str(期), '來源': '程式', '原題': 備, '種': 類 + '·' + 種, '題': ' '.join((s for _, s in 句們)), '卡': 卡})

def pick(k):
    return R.sample(名, k)

def 一():
    return R.choice(物)

def n(a, b):
    return R.randint(a, b)
for i in range(3):
    a = pick(1)[0]
    o = 一()
    s, r, t = (n(5, 40), n(2, 9), n(3, 15))
    L = a.lower()
    add('時間鏈', '加', [(f'have({L}, {o}, {s}, start)', f'{a} has {s} {o}s.'), (f'rate({L}, {o}, {r}, day)', f'{a} collects {r} {o}s every day.'), (f'ask(have({L}, {o}, ?, after {t} days))', f'How many {o}s does {a} have after {t} days?')], s + r * t)
for i in range(3):
    a = pick(1)[0]
    o = 一()
    r, t = (n(2, 6), n(3, 10))
    s = r * t + n(0, 30)
    L = a.lower()
    add('時間鏈', '減', [(f'have({L}, {o}, {s}, start)', f'{a} starts with {s} {o}s.'), (f'rate({L}, {o}, {r}, day)', f'{a} gives away {r} {o}s each day.'), (f'ask(have({L}, {o}, ?, after {t} days))', f'How many {o}s are left after {t} days?')], s - r * t)
for i in range(2):
    a = pick(1)[0]
    o = 一()
    s, r, w = (n(10, 50), n(1, 5), n(2, 4))
    L = a.lower()
    add('時間鏈', '週換天', [(f'have({L}, {o}, {s}, start)', f'{a} has {s} {o}s.'), (f'rate({L}, {o}, {r}, day)', f'{a} buys {r} {o}s a day.'), ('have(week, day, 7, -)', 'A week has 7 days.'), (f'ask(have({L}, {o}, ?, after {w} weeks))', f'How many {o}s will {a} have after {w} weeks?')], s + r * 7 * w)
for i in range(2):
    a = pick(1)[0]
    s, r, h = (n(20, 90), n(2, 8), n(1, 4))
    L = a.lower()
    v = s - r * 60 * h
    add('時間鏈', '時換分(多半減到負)', [(f'have({L}, page, {s}, start)', f'{a} has {s} pages left to read.'), (f'rate({L}, page, {r}, minute)', f'{a} reads {r} pages every minute.'), ('have(hour, minute, 60, -)', 'An hour has 60 minutes.'), (f'ask(have({L}, page, ?, after {h} hours))', f'How many pages are left after {h} hours?')], v if v >= 0 else '拒')
for i in range(2):
    a = pick(1)[0]
    s, r, y = (n(50, 300), n(5, 30), n(1, 3))
    L = a.lower()
    add('時間鏈', '年換月', [(f'have({L}, dollar, {s}, already)', f'{a} already has ${s}.'), (f'rate({L}, dollar, {r}, month)', f'{a} saves ${r} each month.'), ('have(year, month, 12, -)', 'A year has 12 months.'), (f'ask(have({L}, dollar, ?, after {y} years))', f'How much money will {a} have after {y} years?')], s + r * 12 * y)
for i in range(2):
    a = pick(1)[0]
    s, r1, r2, w = (n(100, 400), n(2, 6), n(2, 4), n(2, 6))
    L = a.lower()
    v = s - r1 * r2 * w
    add('時間鏈', '兩層速率減', [(f'have({L}, dollar, {s}, start)', f'{a} has ${s}.'), (f'rate(spend, dollar, {r1}, visit)', f'{a} spends ${r1} each visit.'), (f'rate(visit, visit, {r2}, week)', f'{a} visits {r2} times a week.'), (f'ask(have({L}, dollar, ?, after {w} weeks))', f'How much money is left after {w} weeks?')], v if v >= 0 else '拒')
add('時間鏈', '邊界-減到負', [('have(tess, cookie, 12, start)', 'Tess has 12 cookies.'), ('rate(tess, cookie, 3, day)', 'She eats 3 cookies a day.'), ('ask(have(tess, cookie, ?, after 9 days))', 'How many cookies does she have after 9 days?')], '拒')
add('時間鏈', '邊界-單位對不上', [('have(vic, coin, 20, start)', 'Vic has 20 coins.'), ('rate(vic, coin, 2, day)', 'He finds 2 coins a day.'), ('ask(have(vic, coin, ?, after 5 weeks))', 'How many coins does he have after 5 weeks?')], '拒')
add('時間鏈', '邊界-缺期初', [('rate(wes, coin, 4, day)', 'Wes finds 4 coins a day.'), ('ask(have(wes, coin, ?, after 6 days))', 'How many coins does he have after 6 days?')], '拒')
add('時間鏈', '邊界-多餘擁有(別物)', [('have(xia, coin, 10, start)', 'Xia has 10 coins.'), ('have(xia, button, 7, start)', 'She also has 7 buttons.'), ('rate(xia, coin, 2, day)', 'She finds 2 coins a day.'), ('ask(have(xia, coin, ?, after 4 days))', 'How many coins does she have after 4 days?')], 18)
add('時間鏈', '邊界-多餘擁有(別人)', [('have(yan, coin, 10, start)', 'Yan has 10 coins.'), ('have(zed, coin, 7, start)', 'Zed has 7 coins.'), ('rate(yan, coin, 2, day)', 'Yan finds 2 coins a day.'), ('ask(have(yan, coin, ?, after 4 days))', 'How many coins does Yan have after 4 days?')], 18)
add('時間鏈', '邊界-問別人', [('have(yan, coin, 10, start)', 'Yan has 10 coins.'), ('rate(yan, coin, 2, day)', 'Yan finds 2 coins a day.'), ('ask(have(zed, coin, ?, after 4 days))', 'How many coins does Zed have after 4 days?')], '拒')
add('時間鏈', '邊界-速率主人不同', [('have(yan, coin, 10, start)', 'Yan has 10 coins.'), ('rate(zed, coin, 3, day)', 'Zed finds 3 coins a day.'), ('ask(have(yan, coin, ?, after 4 days))', 'How many coins does Yan have after 4 days?')], '拒')
add('時間鏈', '反轉-問期初', [('have(abe, coin, 50, after 4 days)', 'After 4 days Abe has 50 coins.'), ('rate(abe, coin, 5, day)', 'He finds 5 coins every day.'), ('ask(have(abe, coin, ?, start))', 'How many coins did he have at the start?')], 30)
add('時間鏈', '反轉-問天數', [('have(bea, coin, 10, start)', 'Bea has 10 coins.'), ('rate(bea, coin, 5, day)', 'She finds 5 coins a day.'), ('ask(have(bea, day, ?, -))', 'How many days until she has 40 coins?')], 6)
add('時間鏈', '邊界-上限', [('have(cy, seed, 30, start)', 'Cy has 30 seeds.'), ('rate(cy, seed, 4, day)', 'He plants 4 seeds a day, up to 20 seeds in total.'), ('ask(have(cy, seed, ?, after 7 days))', 'How many seeds are left after 7 days?')], '拒')
add('時間鏈', '加減並存', [('have(dee, dollar, 80, start)', 'Dee has $80.'), ('rate(dee, dollar, 10, week)', 'She earns $10 a week.'), ('rate(spend, dollar, 4, week)', 'She spends $4 a week.'), ('ask(have(dee, dollar, ?, after 5 weeks))', 'How much will she have after 5 weeks?')], 110)
add('時間鏈', '事件夾雜', [('have(eve, bead, 20, start)', 'Eve has 20 beads.'), ('buy(eve, bead, 5)', 'She buys 5 more beads.'), ('rate(eve, bead, 2, day)', 'She uses 2 beads a day.'), ('ask(have(eve, bead, ?, after 3 days))', 'How many beads are left after 3 days?')], 19)
for i in range(3):
    a = pick(1)[0]
    x, y, z, p = (n(10, 40), n(10, 40), n(5, 30), n(2, 9))
    L = a.lower()
    tot = x + y + z
    期 = tot // p if tot % p == 0 else '拒'
    add('均分', '合三物', [(f'have({L}, apple, {x}, -)', f'{a} has {x} apples.'), (f'have({L}, pear, {y}, -)', f'{a} has {y} pears.'), (f'have({L}, plum, {z}, -)', f'{a} has {z} plums.'), (f'have(group, person, {p}, -)', f'There are {p} people in the group.'), (f'ask(rate({L}, fruit, ?, person))', 'If each person gets the same number of fruits, how many fruits does each person get?')], 期)
for i in range(2):
    a = pick(1)[0]
    p = n(2, 9)
    x = p * n(2, 6)
    y = p * n(1, 5)
    L = a.lower()
    add('均分', '合兩物整除', [(f'have({L}, pen, {x}, -)', f'{a} bought {x} pens.'), (f'have({L}, marker, {y}, -)', f'{a} bought {y} markers.'), (f'have(team, student, {p}, -)', f'There are {p} students on the team.'), (f'ask(rate({L}, item, ?, student))', 'If the items are shared equally, how many items does each student receive?')], (x + y) // p)
for i in range(2):
    a = pick(1)[0]
    p = n(2, 8)
    k = n(3, 15)
    each = n(2, 9)
    tot = k + p * each
    L = a.lower()
    add('均分', '留下', [(f'have({L}, ball, {tot}, start)', f'{a} had {tot} balls.'), (f'have({L}, ball, {k}, kept)', f'{a} kept {k} balls and split the rest evenly among {p} friends.'), (f'have({L}, friend, {p}, -)', f'{a} kept {k} balls and split the rest evenly among {p} friends.'), (f'ask(rate({L}, ball, ?, friend))', 'How many balls did each friend get?')], each)
add('均分', '增-now減start', [('have(jan, card, 12, start)', 'Jan had 12 cards.'), ('have(jan, card, 40, now)', 'Now Jan has 40 cards.'), ('have(jan, cousin, 7, -)', 'She shares the new cards equally with her 7 cousins.'), ('ask(rate(jan, card, ?, cousin))', 'How many new cards does each cousin get?')], 4)
add('均分', '邊界-不整除', [('have(kai, cookie, 10, -)', 'Kai has 10 cookies.'), ('have(kai, candy, 12, -)', 'Kai has 12 candies.'), ('have(family, person, 7, -)', 'There are 7 people.'), ('ask(rate(kai, treat, ?, person))', 'If each person gets the same number, how many treats does each person get?')], '拒')
add('均分', '邊界-問單一物', [('have(lu, cookie, 42, -)', 'Lu has 42 cookies.'), ('have(lu, candy, 63, -)', 'Lu has 63 candies.'), ('have(family, person, 7, -)', 'There are 7 people.'), ('ask(rate(lu, cookie, ?, person))', 'How many cookies will each person get?')], 6)
add('均分', '邊界-同物兩行', [('have(max, cookie, 42, -)', 'Max has 42 cookies.'), ('have(max, cookie, 14, -)', 'Max also has 14 more cookies.'), ('have(family, person, 7, -)', 'There are 7 people.'), ('ask(rate(max, cookie, ?, person))', 'If each person gets the same number, how many cookies does each person get?')], 8)
add('均分', '邊界-人數為零', [('have(nia, cookie, 12, -)', 'Nia has 12 cookies.'), ('have(nia, candy, 6, -)', 'Nia has 6 candies.'), ('have(group, person, 0, -)', 'Nobody is in the group.'), ('ask(rate(nia, treat, ?, person))', 'If each person gets the same number, how many treats does each person get?')], '拒')
add('均分', '邊界-多餘事件', [('have(oz, cookie, 12, -)', 'Oz has 12 cookies.'), ('have(oz, candy, 6, -)', 'Oz has 6 candies.'), ('buy(oz, cookie, 6)', 'He buys 6 more cookies.'), ('have(group, person, 6, -)', 'There are 6 people.'), ('ask(rate(oz, treat, ?, person))', 'If each person gets the same number, how many treats does each person get?')], 4)
add('均分', '邊界-留下比原有多', [('have(pam, bead, 8, start)', 'Pam had 8 beads.'), ('have(pam, bead, 20, kept)', 'She kept 20 beads.'), ('have(pam, friend, 4, -)', 'She shared the rest equally among 4 friends.'), ('ask(rate(pam, bead, ?, friend))', 'How many beads did each friend get?')], '拒')
add('均分', '邊界-錢混物', [('have(quin, dollar, 30, -)', 'Quin has $30.'), ('have(quin, cookie, 10, -)', 'Quin has 10 cookies.'), ('have(group, person, 5, -)', 'There are 5 people.'), ('ask(rate(quin, thing, ?, person))', 'If each person gets the same, how much does each person get?')], '拒')
add('均分', '反轉-問人數', [('have(rob, cookie, 24, -)', 'Rob has 24 cookies.'), ('have(rob, candy, 12, -)', 'Rob has 12 candies.'), ('rate(rob, treat, 4, person)', 'Each person gets 4 treats.'), ('ask(have(group, person, ?, -))', 'How many people are there?')], 9)
for i in range(3):
    a = pick(1)[0]
    c1, q1, c2, q2, cn, qn = (n(2, 9), n(2, 6), n(3, 12), n(1, 4), n(2, 8), n(2, 6))
    L = a.lower()
    T = c1 * q1 + c2 * q2 + cn * qn
    add('總額', '兩段已知', [(f'have({L}, usd, {T}, -)', f'For ${T} {a} bought {q1} pens at ${c1} each, {q2} books at ${c2} each and some notebooks.'), (f'have({L}, pen, {q1}, -)', f'{a} bought {q1} pens.'), (f'price(pen, {c1})', f'Each pen costs ${c1}.'), (f'have({L}, book, {q2}, -)', f'{a} bought {q2} books.'), (f'price(book, {c2})', f'Each book costs ${c2}.'), (f'have({L}, notebook, {qn}, -)', f'{a} also bought {qn} notebooks at one price.'), (f'ask(rate({L}, usd, ?, notebook))', 'How much did each notebook cost?')], cn)
for i in range(2):
    a = pick(1)[0]
    c1, q1, cn, qn = (n(2, 9), n(2, 6), n(2, 8), n(2, 6))
    L = a.lower()
    T = c1 * q1 + cn * qn
    add('總額', '一段已知', [(f'have({L}, usd, {T}, -)', f'{a} spent ${T} on {q1} cups at ${c1} each and some plates.'), (f'have({L}, cup, {q1}, -)', f'{a} bought {q1} cups.'), (f'price(cup, {c1})', f'Each cup costs ${c1}.'), (f'have({L}, plate, {qn}, -)', f'{a} bought {qn} plates, all at the same price.'), (f'ask(rate({L}, usd, ?, plate))', 'How much did each plate cost?')], cn)
add('總額', '邊界-不整除', [('have(rae, usd, 50, -)', 'Rae spent $50 on 3 cups at $4 each and some plates.'), ('have(rae, cup, 3, -)', 'Rae bought 3 cups.'), ('price(cup, 4)', 'Each cup costs $4.'), ('have(rae, plate, 5, -)', 'Rae bought 5 plates, all at the same price.'), ('ask(rate(rae, usd, ?, plate))', 'How much did each plate cost?')], '拒')
add('總額', '邊界-段超過總額', [('have(sol, usd, 20, -)', 'Sol spent $20 on 4 cups at $6 each and some plates.'), ('have(sol, cup, 4, -)', 'Sol bought 4 cups.'), ('price(cup, 6)', 'Each cup costs $6.'), ('have(sol, plate, 2, -)', 'Sol bought 2 plates, all at the same price.'), ('ask(rate(sol, usd, ?, plate))', 'How much did each plate cost?')], '拒')
add('總額', '邊界-問已知品項', [('have(tam, usd, 40, -)', 'Tam spent $40 on 3 cups at $6 each and some plates.'), ('have(tam, cup, 3, -)', 'Tam bought 3 cups.'), ('price(cup, 6)', 'Each cup costs $6.'), ('have(tam, plate, 2, -)', 'Tam bought 2 plates.'), ('ask(have(tam, usd, ?, cup))', 'How much did Tam spend on cups?')], 18)
add('總額', '邊界-多一段未知', [('have(uma, usd, 60, -)', 'Uma spent $60 on 3 cups at $6 each, 2 plates and 4 bowls.'), ('have(uma, cup, 3, -)', 'Uma bought 3 cups.'), ('price(cup, 6)', 'Each cup costs $6.'), ('have(uma, plate, 2, -)', 'Uma bought 2 plates.'), ('have(uma, bowl, 4, -)', 'Uma bought 4 bowls.'), ('ask(rate(uma, usd, ?, bowl))', 'How much did each bowl cost?')], '拒')
add('總額', '邊界-找零', [('have(val, usd, 100, -)', 'Val paid $100 for 5 hats at $8 each and 3 bags and got $10 change.'), ('have(val, hat, 5, -)', 'Val bought 5 hats.'), ('price(hat, 8)', 'Each hat costs $8.'), ('have(val, bag, 3, -)', 'Val bought 3 bags.'), ('have(val, usd, 10, change)', 'She got $10 change.'), ('ask(rate(val, usd, ?, bag))', 'How much did each bag cost?')], 50 / 3 if False else '拒')
add('總額', '需要量-卡路里(整除)', [('want(wil, calorie, 700, dinner)', 'Wil wants 700 calories for dinner.'), ('have(roll, calorie, 90, -)', 'A roll has 90 calories.'), ('have(bowl of soup, calorie, 170, -)', 'A bowl of soup has 170 calories.'), ('have(wil, roll, 4, -)', 'If he eats 4 rolls, how many bowls of soup should he add?'), ('ask(put(wil, bowl of soup, ?))', 'If he eats 4 rolls, how many bowls of soup should he add?')], 2)
add('總額', '需要量-頁數', [('need(xan, page, 100, week)', 'Xan needs to read 100 pages this week.'), ('have(chapter, page, 12, -)', 'A chapter has 12 pages.'), ('have(article, page, 4, -)', 'An article has 4 pages.'), ('have(xan, chapter, 6, -)', 'If she reads 6 chapters, how many articles should she read?'), ('ask(put(xan, article, ?))', 'If she reads 6 chapters, how many articles should she read?')], 7)
add('總額', '需要量-不整除', [('need(xan, page, 100, week)', 'Xan needs to read 100 pages this week.'), ('have(chapter, page, 12, -)', 'A chapter has 12 pages.'), ('have(article, page, 5, -)', 'An article has 5 pages.'), ('have(xan, chapter, 6, -)', 'If she reads 6 chapters, how many articles should she read?'), ('ask(put(xan, article, ?))', 'If she reads 6 chapters, how many articles should she read?')], '拒')
for i in range(3):
    a, b = pick(2)
    o = 一()
    sa, sb, m = (n(10, 30), n(5, 20), n(2, 9))
    A, B = (a.lower(), b.lower())
    add('移轉', '給出-問收方末', [(f'have({A}, {o}, {sa}, start)', f'{a} has {sa} {o}s.'), (f'have({B}, {o}, {sb}, start)', f'{b} has {sb} {o}s.'), (f'give({A}, {B}, {o}, {m})', f'{a} gives {b} {m} {o}s.'), (f'ask(have({B}, {o}, ?, end))', f'How many {o}s does {b} have now?')], sb + m)
for i in range(2):
    a, b = pick(2)
    o = 一()
    sa, sb, m = (n(10, 30), n(5, 20), n(2, 9))
    A, B = (a.lower(), b.lower())
    add('移轉', '給出-問給方末', [(f'have({A}, {o}, {sa}, start)', f'{a} has {sa} {o}s.'), (f'have({B}, {o}, {sb}, start)', f'{b} has {sb} {o}s.'), (f'give({A}, {B}, {o}, {m})', f'{a} gives {b} {m} {o}s.'), (f'ask(have({A}, {o}, ?, end))', f'How many {o}s does {a} have now?')], sa - m)
a, b = ('Hal', 'Ira')
add('移轉', '邊界-給比有多', [('have(hal, pen, 3, start)', 'Hal has 3 pens.'), ('have(ira, pen, 4, start)', 'Ira has 4 pens.'), ('give(hal, ira, pen, 5)', 'Hal gives Ira 5 pens.'), ('ask(have(hal, pen, ?, end))', 'How many pens does Hal have now?')], '拒')
add('移轉', '邊界-收方沒原有', [('have(hal, pen, 9, start)', 'Hal has 9 pens.'), ('give(hal, ira, pen, 5)', 'Hal gives Ira 5 pens.'), ('ask(have(ira, pen, ?, end))', 'How many pens does Ira have now?')], 5)
add('移轉', '反轉-問給方原有', [('have(hal, pen, 4, end)', 'Hal has 4 pens left.'), ('give(hal, ira, pen, 5)', 'Hal gave Ira 5 pens.'), ('ask(have(hal, pen, ?, start))', 'How many pens did Hal have at first?')], 9)
add('移轉', '反轉-問收方原有', [('have(ira, pen, 12, end)', 'Ira now has 12 pens.'), ('give(hal, ira, pen, 5)', 'Hal gave Ira 5 pens.'), ('ask(have(ira, pen, ?, start))', 'How many pens did Ira have at first?')], 7)
add('移轉', '邊界-第三人', [('have(hal, pen, 9, start)', 'Hal has 9 pens.'), ('have(jon, pen, 2, start)', 'Jon has 2 pens.'), ('give(hal, ira, pen, 5)', 'Hal gives Ira 5 pens.'), ('ask(have(jon, pen, ?, end))', 'How many pens does Jon have now?')], 2)
add('移轉', '邊界-不同物', [('have(hal, pen, 9, start)', 'Hal has 9 pens.'), ('have(ira, pencil, 4, start)', 'Ira has 4 pencils.'), ('give(hal, ira, pen, 5)', 'Hal gives Ira 5 pens.'), ('ask(have(ira, pencil, ?, end))', 'How many pencils does Ira have now?')], 4)
add('拿走', 'steal-問被偷方末', [('have(mia, bone, 4, start)', 'Mia has 4 bones.'), ('take(rex, mia, bone, 3)', 'Rex steals 3 bones from Mia.'), ('ask(have(mia, bone, ?, end))', 'How many bones does Mia have left?')], 1)
add('拿走', 'take-問拿方末', [('have(mia, bone, 4, start)', 'Mia has 4 bones.'), ('have(rex, bone, 6, start)', 'Rex has 6 bones.'), ('take(rex, mia, bone, 3)', 'Rex takes 3 bones from Mia.'), ('ask(have(rex, bone, ?, end))', 'How many bones does Rex have now?')], 9)
add('拿走', '翻倍後被拿', [('have(juno, toy, 5, start)', 'Juno has 5 toys.'), ('give(owner, juno, toy, have(juno, toy, ?, start))', 'Her owner gives her enough toys to double her toys.'), ('take(neighbor, juno, toy, 3)', "The neighbor takes 3 of Juno's toys."), ('ask(have(juno, toy, ?, end))', 'How many toys does Juno have remaining?')], 7)
add('拿走', '問起始', [('have(sid, berry, ?, start)', 'Sid had some berries.'), ('take(sid, tia, berry, 4)', 'Sid took 4 berries from Tia.'), ('have(sid, berry, 15, end)', 'Now Sid has 15 berries.'), ('ask(have(sid, berry, ?, start))', 'How many berries did Sid have at first?')], 11)
add('拿走', '邊界-拿太多', [('have(mia, bone, 2, start)', 'Mia has 2 bones.'), ('take(rex, mia, bone, 5)', 'Rex takes 5 bones from Mia.'), ('ask(have(mia, bone, ?, end))', 'How many bones does Mia have left?')], '拒')
add('拿走', '邊界-問無關人', [('have(mia, bone, 4, start)', 'Mia has 4 bones.'), ('have(zoe, bone, 8, start)', 'Zoe has 8 bones.'), ('take(rex, mia, bone, 3)', 'Rex takes 3 bones from Mia.'), ('ask(have(zoe, bone, ?, end))', 'How many bones does Zoe have?')], 8)
add('拿走', '邊界-不同物', [('have(mia, bone, 4, start)', 'Mia has 4 bones.'), ('have(mia, toy, 6, start)', 'Mia has 6 toys.'), ('take(rex, mia, toy, 3)', 'Rex takes 3 toys from Mia.'), ('ask(have(mia, bone, ?, end))', 'How many bones does Mia have?')], 4)
add('拿走', '兩次拿走', [('have(mia, bone, 10, start)', 'Mia has 10 bones.'), ('take(rex, mia, bone, 3)', 'Rex takes 3 bones from Mia.'), ('take(sam, mia, bone, 2)', 'Sam takes 2 bones from Mia.'), ('ask(have(mia, bone, ?, end))', 'How many bones does Mia have left?')], 5)
json.dump(out, open(os.path.join(HERE, '卡_程式.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out))
