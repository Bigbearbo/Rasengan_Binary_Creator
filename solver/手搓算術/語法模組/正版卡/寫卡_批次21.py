# -*- coding: utf-8 -*-
import json, time
from pathlib import Path
這裡 = Path(__file__).parent
題 = {json.loads(l)['題號']: json.loads(l) for l in (這裡 / '批次21_題目.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
PCT = 'have(percent, whole, 100, -) @c'
ONE = 'have(whole, part, 1, -) @c'
C = {}
N = {}
C['train-2991'] = ['have([del, juan], orange, 107, -) @1', 'rate(del, orange, 23, day) @2', 'have(del, day, 2, -) @2', 'rest(juan, orange, have([del, juan], orange, ?, -)) @2', 'ask(have(juan, orange, ?, -)) @3', '參考算法(sub(have([del, juan], orange, ?, -), mul(rate(del, orange, ?, day), have(del, day, ?, -)))) @3']
N['train-2991'] = '新謂詞：rest'
C['train-2992'] = ['go(wade, rest stop) @1', 'buy(wade, food, -, road) @1', 'buy(wade, sandwich, count(now, for the road, in the evening)) @2', 'buy(wade, drink, 2) @3', 'price(drink, dollar, 4) @4', 'spend(wade, dollar, 26, total) @4', 'ask(price(sandwich, dollar, ?)) @4', '參考算法(div(sub(spend(wade, dollar, ?, total), mul(buy(wade, drink, ?), price(drink, dollar, ?))), buy(wade, sandwich, ?))) @4']
N['train-2992'] = '新謂詞：go、buy、spend'
C['train-2993'] = ['threshold(store, sell, 1000, dollar, over) @1', 'discount(store, amount of the sell over, 10, percent) @1', PCT, 'buy(john, item, 7) @2', 'price(item, dollar, 200) @2', 'ask(cost(john, order, ?, after discount)) @3', '參考算法(sub(mul(buy(john, item, ?), price(item, dollar, ?)), mul(sub(mul(buy(john, item, ?), price(item, dollar, ?)), threshold(store, sell, ?, dollar, over)), div(discount(store, amount of the sell over, ?, percent), have(percent, whole, ?, -))))) @3']
N['train-2993'] = '新謂詞：threshold、discount、cost'
C['train-2994'] = ['roll(dog, mud) @1', 'spend(nadine, minute, 10, hosing) @2', 'shampoo(nadine, dog, 3, time) @2', 'rate(nadine, minute, 15, shampoo) @2', 'ask(spend(nadine, minute, ?, cleaning total)) @3', '參考算法(add(spend(nadine, minute, ?, hosing), mul(shampoo(nadine, dog, ?, time), rate(nadine, minute, ?, shampoo)))) @3']
N['train-2994'] = '新謂詞：roll、shampoo'
C['train-2995'] = ['cut(amiyah, tree) @1', 'rate(amiyah, new tree, 5, tree she cuts) @2', 'have(farm, tree, 400, before) @3', 'cut(amiyah, tree, 20, percent) @3', PCT, 'ask(have(farm, tree, ?, after)) @3', '參考算法(add(sub(have(farm, tree, ?, before), mul(have(farm, tree, ?, before), div(cut(amiyah, tree, ?, percent), have(percent, whole, ?, -)))), mul(mul(have(farm, tree, ?, before), div(cut(amiyah, tree, ?, percent), have(percent, whole, ?, -))), rate(amiyah, new tree, ?, tree she cuts)))) @3']
N['train-2995'] = '新謂詞：cut'
C['train-2996'] = ['rate(car, gallon, 4, mile) @1', 'drive(dream, mile, 400, today) @2', 'drive(dream, mile, add(drive(dream, mile, ?, today), 200), tomorrow) @2', 'ask(consume(car, gallon, ?)) @2', '參考算法(mul(rate(car, gallon, ?, mile), add(drive(dream, mile, ?, today), drive(dream, mile, ?, tomorrow)))) @2']
N['train-2996'] = '新謂詞：drive、consume'
C['train-2997'] = ['have(video, hour, 100, -) @1', 'speed(lila, 2, average speed) @2', 'speed(roger, average speed) @3', 'have(average speed, time, 1, -) @c', 'watch([lila, roger], video, 6) @4', 'ask(watch([lila, roger], hour, ?, total)) @4', '參考算法(add(mul(watch([lila, roger], video, ?), div(have(video, hour, ?, -), speed(lila, ?, average speed))), mul(watch([lila, roger], video, ?), div(have(video, hour, ?, -), have(average speed, time, ?, -))))) @4']
N['train-2997'] = '新謂詞：speed、watch；照字面：兩倍速看 6 支各 50 小時'
C['train-2998'] = ['rate(katherine, hour, 20, website) @1', 'more(naomi, time, 1/4, katherine) @2', ONE, 'give(katherine, naomi, website, 30) @3', 'ask(take(naomi, hour, ?, 30 websites)) @3', '參考算法(mul(give(katherine, naomi, website, ?), mul(rate(katherine, hour, ?, website), add(have(whole, part, ?, -), more(naomi, time, ?, katherine))))) @3']
N['train-2998'] = '新謂詞：more、take；1/4 times more 讀成多 1/4（×1.25）'
C['train-2999'] = ['have(george, marble, 50, -) @1', 'count(white, yellow, green, red) @1', 'have(george, white marble, mul(1/2, have(george, marble, ?, -)), -) @2', 'have(george, yellow marble, 12, -) @2', PCT, 'have(george, green ball, sub(have(george, yellow marble, ?, -), mul(have(george, yellow marble, ?, -), div(50, have(percent, whole, ?, -)))), -) @3', 'ask(have(george, red marble, ?, -)) @4', '參考算法(sub(have(george, marble, ?, -), add(have(george, white marble, ?, -), have(george, yellow marble, ?, -), have(george, green ball, ?, -)))) @4']
N['train-2999'] = 'green balls 視為 green marbles'
C['train-3000'] = ['have(pole, meter, 20, before) @1', 'change(pole, percent, -30) @2', PCT, 'ask(have(pole, meter, ?, after)) @3', '參考算法(sub(have(pole, meter, ?, before), mul(have(pole, meter, ?, before), div(30, have(percent, whole, ?, -))))) @3']
N['train-3000'] = ''
C['train-3001'] = ['have(jamie, other lady, 4, -) @1', 'have(jamie, self, 1, -) @c', 'walk(lady, mile, 3, together) @2', 'rate(jamie, additional mile, 2, day) @3', 'have(jamie, day, 6, -) @3', 'walk(sue, mile, mul(1/2, mul(rate(jamie, additional mile, ?, day), have(jamie, day, ?, -))), 6 days) @3', 'rate(lady, route, 6, week) @4', 'ask(walk(lady, mile, ?, total)) @4', '參考算法(add(mul(add(have(jamie, other lady, ?, -), have(jamie, self, ?, -)), walk(lady, mile, ?, together), rate(lady, route, ?, week)), mul(rate(jamie, additional mile, ?, day), have(jamie, day, ?, -)), walk(sue, mile, ?, 6 days))) @4']
N['train-3001'] = '新謂詞：walk；照字面：5 人每人每天 3 英里×6 天＝90，加 Jamie 12、Sue 6＝108。另一讀法：together 的 3 英里只算一次（3×6＋12＋6＝36）'
C['train-3002'] = ['make(brenda, tray of banana pudding, 3) @1', 'have(tray, wafer cookie, 80, -) @2', 'have(box, cookie, 60, -) @3', 'price(box, dollar, 3.50) @4', 'ask(cost(brenda, dollar, ?, just enough boxes)) @5', '參考算法(mul(ceil(div(mul(make(brenda, tray of banana pudding, ?), have(tray, wafer cookie, ?, -)), have(box, cookie, ?, -))), price(box, dollar, ?))) @5']
N['train-3002'] = '新謂詞：make、ceil'
C['train-3003'] = ['measure(river, foot, ?, mid-May) @1', 'have(river, foot, add(have(river, foot, ?, mid-May), 10), mid-June) @2', 'have(river, foot, mul(3, have(river, foot, ?, mid-June)), mid-July) @3', 'have(river, foot, 45, mid-July) @4', 'ask(have(river, foot, ?, mid-May)) @4', '參考算法(sub(div(have(river, foot, ?, mid-July), 3), 10)) @4']
N['train-3003'] = '新謂詞：measure；three times deeper 讀成 ×3'
C['train-3004'] = ['choose(bill, blueberry muffin, raspberry muffin) @1', 'price(carton of blueberry, dollar, 5.00) @2', 'have(carton of blueberry, ounce, 6, -) @2', 'price(carton of raspberry, dollar, 3.00) @2', 'have(carton of raspberry, ounce, 8, -) @2', 'make(bill, batch of muffin, 4) @3', 'have(batch, ounce of fruit, 12, -) @3', 'ask(save(bill, dollar, ?, raspberries instead of blueberries)) @3', '參考算法(sub(mul(div(mul(make(bill, batch of muffin, ?), have(batch, ounce of fruit, ?, -)), have(carton of blueberry, ounce, ?, -)), price(carton of blueberry, dollar, ?)), mul(div(mul(make(bill, batch of muffin, ?), have(batch, ounce of fruit, ?, -)), have(carton of raspberry, ounce, ?, -)), price(carton of raspberry, dollar, ?)))) @3']
N['train-3004'] = '新謂詞：choose、save；48 盎司剛好整除，不用 ceil'
C['train-3005'] = ['go([aitana, jayda], silverlake flea market) @1', ONE, 'spend(aitana, dollar, mul(spend(jayda, dollar, ?), add(have(whole, part, ?, -), 2/5))) @2', 'spend(jayda, dollar, 400) @3', 'ask(spend([aitana, jayda], dollar, ?, together)) @3', '參考算法(add(spend(jayda, dollar, ?), spend(aitana, dollar, ?))) @3']
N['train-3005'] = '2/5 times more 讀成多 2/5（×1.4）；另一讀法 ×2/5'
C['train-3006'] = ['have(shop, flavor, 100, -) @1', 'try(gretchen, flavor, mul(1/4, have(shop, flavor, ?, -)), 2 years ago) @2', 'try(gretchen, flavor, mul(2, try(gretchen, flavor, ?, 2 years ago)), last year) @2', 'ask(try(gretchen, flavor, ?, this year)) @3', '參考算法(sub(have(shop, flavor, ?, -), add(try(gretchen, flavor, ?, 2 years ago), try(gretchen, flavor, ?, last year)))) @3']
N['train-3006'] = '新謂詞：try'
C['train-3007'] = ['buy(emily, art supplies, 20, dollar) @1', 'buy(emily, skirt, 2) @1', 'same(skirt, cost) @1', 'spend(emily, dollar, 50, total) @2', 'ask(price(skirt, dollar, ?)) @3', '參考算法(div(sub(spend(emily, dollar, ?, total), buy(emily, art supplies, ?, dollar)), buy(emily, skirt, ?))) @3']
N['train-3007'] = '新謂詞：same'
C['train-3008'] = ['ratio(head, snake length, 1/10) @1', 'have(snake, foot, 10, -) @2', 'ask(have(rest of its body, foot, ?, -)) @2', '參考算法(sub(have(snake, foot, ?, -), mul(ratio(head, snake length, ?), have(snake, foot, ?, -)))) @2']
N['train-3008'] = ''
C['train-3009'] = ['have(old bridge, lane, 5, -) @1', 'rate(old bridge, vehicle, 2000, month) @1', 'scale(new bridge, capacity, 2, old bridge) @2', PCT, 'rate(new bridge, vehicle, add(rate(old bridge, vehicle, ?, month), mul(rate(old bridge, vehicle, ?, month), div(60, have(percent, whole, ?, -)))), month) @2', 'have(year, month, 12, -) @c', 'ask(have([old bridge, new bridge], vehicle, ?, year)) @3', '參考算法(mul(add(rate(old bridge, vehicle, ?, month), rate(new bridge, vehicle, ?, month)), have(year, month, ?, -))) @3']
N['train-3009'] = '新謂詞：scale；5 lane、twice capacity 沒用到'
C['train-3010'] = ['rate(laundry machine, pound, 5, load) @1', 'weigh(shirt, 4, pound, 1) @2', 'weigh(pair of pants, 2, pound, 1) @2', 'wash(jon, shirt, 20) @3', 'wash(jon, pants, 20) @3', 'ask(have(jon, load of laundry, ?, -)) @3', '參考算法(ceil(div(add(div(wash(jon, shirt, ?), weigh(shirt, ?, pound, 1)), div(wash(jon, pants, ?), weigh(pair of pants, ?, pound, 1))),rate(laundry machine, pound, ?, load)))) @3']
N['train-3010'] = '新謂詞：weigh（件數, 單位, 重）、wash；20 pants 視為 20 pairs'
C['train-3011'] = ['train(thomas, gym) @1', 'rate(thomas, hour, 5, day) @2', 'have(month, day, 30, -) @2', 'train(thomas, day, 12, next) @3', 'ask(spend(thomas, hour, ?, training total)) @3', '參考算法(mul(rate(thomas, hour, ?, day), add(have(month, day, ?, -), train(thomas, day, ?, next)))) @3']
N['train-3011'] = '新謂詞：train'
C['train-3012'] = ['bake(amber, cake) @1', 'invite(amber, friend, 8) @2', 'want(friend, slice of cake, 2, each) @2', 'have(cake, slice, 6, -) @3', 'bake(amber, cake, 4) @4', 'eat(amber, slice, 3) @4', 'ask(have(amber, slice, ?, left over)) @4', '參考算法(sub(mul(bake(amber, cake, ?), have(cake, slice, ?, -)), add(mul(invite(amber, friend, ?), want(friend, slice of cake, ?, each)), eat(amber, slice, ?)))) @4']
N['train-3012'] = '新謂詞：bake、invite、want、eat'
C['train-3013'] = ['lift(john, weight) @1', 'bench press(john, pound, 15, rep) @2', 'have(set, rep, 10, -) @2', 'do(john, set, 3) @2', 'ask(move(john, weight, ?, total)) @3', '參考算法(mul(bench press(john, pound, ?, rep), have(set, rep, ?, -), do(john, set, ?))) @3']
N['train-3013'] = '新謂詞：lift、bench press、do、move'
C['train-3014'] = ['take(travis, bowl, 638) @1', 'fee(home goods store, dollar, 100) @2', 'rate(home goods store, dollar, 3, bowl delivered safely) @2', 'rate(travis, dollar, 4, bowl lost or broken) @3', 'lose(travis, bowl, 12) @4', 'break(travis, bowl, 15) @4', 'rest(bowl delivered safely, bowl, take(travis, bowl, ?)) @4', 'ask(pay(travis, dollar, ?)) @4', '參考算法(sub(add(fee(home goods store, dollar, ?), mul(rate(home goods store, dollar, ?, bowl delivered safely), sub(take(travis, bowl, ?), add(lose(travis, bowl, ?), break(travis, bowl, ?))))), mul(rate(travis, dollar, ?, bowl lost or broken), add(lose(travis, bowl, ?), break(travis, bowl, ?))))) @4']
N['train-3014'] = '新謂詞：take、fee、lose、break、rest、pay'
C['train-3015'] = ['have(sam, dime, 19, start) @1', 'have(sam, quarter, 6, start) @1', 'buy(sam, candy bar, 4) @2', 'price(candy bar, dime, 3) @2', 'buy(sam, lollipop, 1) @2', 'price(lollipop, quarter, 1) @2', 'have(dime, cent, 10, -) @c', 'have(quarter, cent, 25, -) @c', 'ask(have(sam, cent, ?, left)) @3', '參考算法(sub(add(mul(have(sam, dime, ?, start), have(dime, cent, ?, -)), mul(have(sam, quarter, ?, start), have(quarter, cent, ?, -))), add(mul(buy(sam, candy bar, ?), price(candy bar, dime, ?), have(dime, cent, ?, -)), mul(buy(sam, lollipop, ?), price(lollipop, quarter, ?), have(quarter, cent, ?, -))))) @3']
N['train-3015'] = ''
C['train-3016'] = ['have(pool, foot long, 10, -) @1', 'have(pool, foot wide, 8, -) @1', 'have(pool, foot deep, 6, -) @1', 'rate(chlorine, quart, div(1, 120), cubic feet of water) @2', 'price(chlorine, dollar, 3, quart) @3', 'ask(spend(gary, dollar, ?, chlorine)) @3', '參考算法(mul(mul(have(pool, foot long, ?, -), have(pool, foot wide, ?, -), have(pool, foot deep, ?, -)), rate(chlorine, quart, ?, cubic feet of water), price(chlorine, dollar, ?, quart))) @3']
N['train-3016'] = '長×寬×深＝立方呎是常識公式，沒另起行'
C['train-3017'] = ['have(mandy, year, 3, -) @1', 'have(brother, year, mul(4, have(mandy, year, ?, -)), -) @2', 'have(sister, year, sub(have(brother, year, ?, -), 5), -) @3', 'ask(difference(mandy, sister, year, ?)) @4', '參考算法(sub(have(sister, year, ?, -), have(mandy, year, ?, -))) @4']
N['train-3017'] = '新謂詞：difference'
C['train-3018'] = ['rate(kara, ounce of water, 4, time she takes her medication) @1', 'have(dose, tablet, 1, -) @2', 'rate(kara, time, 3, day) @2', 'follow(kara, week, 1, first) @3', 'forget(kara, time, 2, second week) @3', 'have(week, day, 7, -) @c', 'have(two weeks, week, 2, -) @4', 'ask(drink(kara, ounce of water, ?, two weeks)) @4', '參考算法(mul(sub(mul(rate(kara, time, ?, day), have(week, day, ?, -), have(two weeks, week, ?, -)), forget(kara, time, ?, second week)), rate(kara, ounce of water, ?, time she takes her medication))) @4']
N['train-3018'] = '新謂詞：follow、forget、drink'
C['train-3019'] = ['have(janelle, green marble, 26, start) @1', 'buy(janelle, bag of blue marble, 6) @2', 'have(bag, marble, 10, -) @3', 'give(janelle, friend, green marble, 6) @4', 'give(janelle, friend, blue marble, 8) @4', 'ask(have(janelle, marble, ?, now)) @5', '參考算法(sub(add(have(janelle, green marble, ?, start), mul(buy(janelle, bag of blue marble, ?), have(bag, marble, ?, -))), add(give(janelle, friend, green marble, ?), give(janelle, friend, blue marble, ?)))) @5']
N['train-3019'] = ''
C['train-3020'] = ['rate(local, dollar, 20, kg of fish) @1', 'catch(erica, fish, mul(2, catch(erica, fish, ?, past four months)), today) @2', 'catch(erica, kg of fish, 80, past four months) @3', 'ask(earn(erica, dollar, ?, past four months including today)) @3', '參考算法(mul(add(catch(erica, kg of fish, ?, past four months), catch(erica, fish, ?, today)), rate(local, dollar, ?, kg of fish))) @3']
N['train-3020'] = '新謂詞：catch、earn'
C['train-3021'] = ['use(jessica, piece of paper, 8) @2', 'have(paper, ounce, 1/5, each) @2', 'have(envelope, ounce, 2/5, -) @2', 'rate(jessica, stamp, 1, ounce) @3', 'ask(need(jessica, stamp, ?)) @4', '參考算法(mul(ceil(add(mul(use(jessica, piece of paper, ?), have(paper, ounce, ?, each)), have(envelope, ounce, ?, -))), rate(jessica, stamp, ?, ounce))) @4']
N['train-3021'] = '新謂詞：use、need'
C['train-3022'] = ['more(tommy home, worth, 25, percent, bought for) @1', 'sell(tommy, home) @2', 'price(new house, dollar, 500000) @2', "loan(tommy, percent, 75, can't pay) @3", PCT, ONE, 'ask(price(first house, dollar, ?, bought for)) @3', "參考算法(div(mul(price(new house, dollar, ?), div(sub(have(percent, whole, ?, -), loan(tommy, percent, ?, can't pay)), have(percent, whole, ?, -))), add(have(whole, part, ?, -), div(more(tommy home, worth, ?, percent, bought for), have(percent, whole, ?, -))))) @3"]
N['train-3022'] = '新謂詞：sell、loan；賣舊屋的錢＝新屋 25%'
C['train-3023'] = ['have(lola, dollar, 9, allowance) @1', 'have(dora, dollar, 9, allowance) @1', 'buy([lola, dora], deck of playing cards, 10, dollar) @1', 'price(box of stickers, dollar, 2) @1', 'split([lola, dora], box, evenly) @1', 'count(lola, dora) @1', 'ask(get(dora, pack of stickers, ?)) @2', '參考算法(div(div(sub(add(have(lola, dollar, ?, allowance), have(dora, dollar, ?, allowance)), buy([lola, dora], deck of playing cards, ?, dollar)), price(box of stickers, dollar, ?)), count(lola, dora))) @2']
N['train-3023'] = '新謂詞：split、get；假設剩下的錢全買貼紙、pack＝box'
C['train-3024'] = ['have(cat, pound, 7, first) @1', 'have(cat, pound, 10, second) @1', 'have(dog, pound, mul(2, add(have(cat, pound, ?, first), have(cat, pound, ?, second))), -) @2', 'ask(have(dog, pound, ?, -)) @2', '參考算法(mul(2, add(have(cat, pound, ?, first), have(cat, pound, ?, second)))) @2']
N['train-3024'] = ''
C['train-3025'] = ['transport(store, vegetable, crate and carton) @1', 'have(crate, kilogram, 4, -) @2', 'have(carton, kilogram, 3, -) @2', 'have(load, crate, 12, -) @3', 'have(load, carton, 16, -) @3', 'ask(have(load, kilogram, ?, -)) @3', '參考算法(add(mul(have(load, crate, ?, -), have(crate, kilogram, ?, -)), mul(have(load, carton, ?, -), have(carton, kilogram, ?, -)))) @3']
N['train-3025'] = '新謂詞：transport'
C['train-3026'] = ['have(carla, sunflower, 6, -) @1', 'have(carla, dandelion, 8, -) @1', 'have(sunflower, seed, 9, plant) @2', 'have(dandelion, seed, 12, plant) @2', PCT, 'ask(percent(carla seed, dandelion, ?)) @3', '參考算法(mul(div(mul(have(carla, dandelion, ?, -), have(dandelion, seed, ?, plant)), add(mul(have(carla, sunflower, ?, -), have(sunflower, seed, ?, plant)), mul(have(carla, dandelion, ?, -), have(dandelion, seed, ?, plant)))), have(percent, whole, ?, -))) @3']
N['train-3026'] = '新謂詞：percent'
C['train-3027'] = ['have(mary, mystery book library) @1', 'have(mary, mystery book, 72, beginning of the year) @2', 'rate(book club, book, 1, month) @3', 'have(year, month, 12, -) @c', 'buy(mary, book, 5, bookstore) @4', 'buy(mary, book, 2, yard sales) @4', 'give(daughter, mary, book, 1) @5', 'give(mother, mary, book, 4) @5', 'donate(mary, book, 12) @6', 'sell(mary, book, 3) @6', 'ask(have(mary, book, ?, end of the year)) @7', '參考算法(sub(add(have(mary, mystery book, ?, beginning of the year), mul(rate(book club, book, ?, month), have(year, month, ?, -)), buy(mary, book, ?, bookstore), buy(mary, book, ?, yard sales), give(daughter, mary, book, ?), give(mother, mary, book, ?)), add(donate(mary, book, ?), sell(mary, book, ?)))) @7']
N['train-3027'] = '新謂詞：donate；another book 寫成 1'
C['train-3028'] = ["have(mark's beach, sandcastle, 20, -) @1", "have(sandcastle, tower, 10, mark's beach) @1", "have(jeff's beach, castle, mul(3, have(mark's beach, sandcastle, ?, -)), -) @2", "have(castle, tower, 5, jeff's beach) @2", "ask(have([mark's beach, jeff's beach], sandcastle and tower, ?, -)) @3", "參考算法(add(have(mark's beach, sandcastle, ?, -), mul(have(mark's beach, sandcastle, ?, -), have(sandcastle, tower, ?, mark's beach)), have(jeff's beach, castle, ?, -), mul(have(jeff's beach, castle, ?, -), have(castle, tower, ?, jeff's beach)))) @3"]
N['train-3028'] = ''
C['train-3030'] = ['have(friend, count, 3, -) @1', 'watch(friend, short video, 411, together) @1', 'watch(kelsey, video, add(watch(ekon, video, ?), 43)) @2', 'watch(ekon, video, sub(watch(uma, video, ?), 17)) @3', 'ask(watch(kelsey, video, ?)) @4', '參考算法(add(div(sub(watch(friend, short video, ?, together), add(43, 17)), have(friend, count, ?, -)), 43)) @4']
N['train-3030'] = '三元聯立：Ekon＝(411−60)/3'
C['train-3031'] = ['have(tall tuna, fish, mul(2, have(jerk tuna, fish, ?, -)), -) @1', 'have(jerk tuna, fish, 144, -) @2', 'ask(have([tall tuna, jerk tuna], fish, ?, together)) @2', '參考算法(add(have(tall tuna, fish, ?, -), have(jerk tuna, fish, ?, -))) @2']
N['train-3031'] = 'one hundred forty-four 寫成 144'
C['train-3032'] = ['harvest(tedra, kg, 400, wednesday) @2', 'harvest(tedra, kg, mul(1/2, harvest(tedra, kg, ?, wednesday)), thursday) @2', 'harvest(tedra, kg, 2000, wednesday thursday and friday) @3', 'give(tedra, friend, kg, 700) @4', 'ask(have(tedra, kg, ?, friday remaining)) @4', '參考算法(sub(sub(harvest(tedra, kg, ?, wednesday thursday and friday), add(harvest(tedra, kg, ?, wednesday), harvest(tedra, kg, ?, thursday))), give(tedra, friend, kg, ?))) @4']
N['train-3032'] = '新謂詞：harvest'
C['train-3033'] = ['transport(tornado, car, 200, foot) @1', 'blow(lawn chair, foot, mul(2, transport(tornado, car, ?, foot))) @2', 'fly(birdhouse, foot, mul(3, blow(lawn chair, foot, ?))) @3', 'ask(fly(birdhouse, foot, ?)) @4', '參考算法(mul(3, mul(2, transport(tornado, car, ?, foot)))) @4']
N['train-3033'] = '新謂詞：blow、fly'
C['train-3034'] = ['vote(eliot, mul(2, vote(shaun, ?))) @1', 'vote(shaun, mul(5, vote(randy, ?))) @1', 'vote(randy, 16) @2', 'ask(vote(eliot, ?)) @2', '參考算法(mul(2, mul(5, vote(randy, ?)))) @2']
N['train-3034'] = '新謂詞：vote'
C['train-3035'] = ['rate(linda, dollar, 10.00, hour) @1', 'fee(college application, dollar, 25.00) @2', 'apply(linda, college, 6) @3', 'ask(babysit(linda, hour, ?)) @3', '參考算法(div(mul(fee(college application, dollar, ?), apply(linda, college, ?)), rate(linda, dollar, ?, hour))) @3']
N['train-3035'] = '新謂詞：apply、babysit'
C['train-3036'] = ['sale(school, book, yearly) @1', "subset(lovely's book, two-fifths, 2/5) @2", 'price(two-fifths, dollar, 2.50) @2', 'price(rest, dollar, 2) @2', ONE, 'have(lovely, book, 10, -) @3', 'ask(earn(lovely, dollar, ?)) @3', "參考算法(add(mul(have(lovely, book, ?, -), subset(lovely's book, two-fifths, ?), price(two-fifths, dollar, ?)), mul(have(lovely, book, ?, -), sub(have(whole, part, ?, -), subset(lovely's book, two-fifths, ?)), price(rest, dollar, ?)))) @3"]
N['train-3036'] = '新謂詞：sale、subset'
C['train-3037'] = ['subset(aquarium visitor, fell ill, 40/100) @1', ONE, 'have(aquarium, visitor, 500, -) @2', 'ask(have(visitor, did not fall ill, ?)) @2', '參考算法(mul(have(aquarium, visitor, ?, -), sub(have(whole, part, ?, -), subset(aquarium visitor, fell ill, ?)))) @2']
N['train-3037'] = ''
C['train-3038'] = ['have(typical earth day, hour, 24, -) @c', 'travel(starship conundrum, hour, sub(mul(2, have(typical earth day, hour, ?, -)), 8), planet x to planet y) @1', 'have(planet x to planet y, parsec, 4000, -) @2', 'ask(speed(starship conundrum, parsec per hour, ?)) @2', '參考算法(div(have(planet x to planet y, parsec, ?, -), travel(starship conundrum, hour, ?, planet x to planet y))) @2']
N['train-3038'] = '新謂詞：travel、speed'
C['train-3040'] = ['have(tim, year, 5, -) @1', 'have(rommel, year, mul(3, have(tim, year, ?, -)), -) @2', 'have(jenny, year, add(have(rommel, year, ?, -), 2), -) @3', 'ask(difference(tim, jenny, year, ?)) @4', '參考算法(sub(have(jenny, year, ?, -), have(tim, year, ?, -))) @4']
N['train-3040'] = 'thrice 寫成 3'
C['train-3041'] = ['have(trip, day, 3, -) @1', 'drive(wendy, mile, 125, first day) @1', 'drive(wendy, mile, 223, second day) @1', 'drive(wendy, mile, 493, trip total) @2', 'ask(drive(wendy, mile, ?, third day)) @2', '參考算法(sub(drive(wendy, mile, ?, trip total), add(drive(wendy, mile, ?, first day), drive(wendy, mile, ?, second day)))) @2']
N['train-3041'] = ''
C['train-3042'] = ['drive(andy, salt lake city, los angeles) @1', 'have(salt lake city to las vegas, mile, 420, -) @2', 'have(las vegas to los angeles, mile, 273, -) @3', 'drive(andy, hour, 11) @4', 'ask(speed(andy, mile per hour, ?, average minimum)) @5', '參考算法(div(add(have(salt lake city to las vegas, mile, ?, -), have(las vegas to los angeles, mile, ?, -)), drive(andy, hour, ?))) @5']
N['train-3042'] = ''
C['train-3043'] = ['have(mark, button, 14, start) @1', 'give(shane, mark, button, mul(3, have(mark, button, ?, start))) @2', 'give(mark, sam, button, mul(1/2, add(have(mark, button, ?, start), give(shane, mark, button, ?)))) @3', 'ask(have(mark, button, ?, end)) @4', '參考算法(sub(add(have(mark, button, ?, start), give(shane, mark, button, ?)), give(mark, sam, button, ?))) @4']
N['train-3043'] = '照字面假設 Mark 真的給了 Sam 一半'
C['train-3044'] = ['make(tom, lasagna, all his beef) @1', 'ratio(noodle, beef, 2) @2', 'have(tom, beef, 10, pound) @3', 'have(tom, lasagna noodle, 4, pound) @4', 'have(package, pound, 2, -) @4', 'ask(buy(tom, package, ?)) @5', '參考算法(div(sub(mul(ratio(noodle, beef, ?), have(tom, beef, ?, pound)), have(tom, lasagna noodle, ?, pound)), have(package, pound, ?, -))) @5']
N['train-3044'] = '新謂詞：ratio'
C['train-3045'] = ['order(school organizers, roll of tickets, 30) @1', 'have(roll, ticket, 100, -) @2', PCT, ONE, 'buy(4th graders, ticket, 30, percent) @3', 'buy(5th graders, ticket, 50, percent of the remaining) @3', 'buy(6th graders, ticket, 100) @4', 'ask(have(ticket, left unsold, ?)) @5', '參考算法(sub(mul(sub(mul(order(school organizers, roll of tickets, ?), have(roll, ticket, ?, -)), mul(mul(order(school organizers, roll of tickets, ?), have(roll, ticket, ?, -)), div(buy(4th graders, ticket, ?, percent), have(percent, whole, ?, -)))), sub(have(whole, part, ?, -), div(buy(5th graders, ticket, ?, percent of the remaining), have(percent, whole, ?, -)))), buy(6th graders, ticket, ?))) @5']
N['train-3045'] = '新謂詞：order'
C['train-3046'] = ['run(kekai, sundae booth) @1', 'make(kekai, sundae, 40, monday) @2', 'put(kekai, m&m, 6, each sundae monday) @2', 'make(kekai, sundae, 20, tuesday) @3', 'put(kekai, m&m, 10, each sundae tuesday) @3', 'have(m&m pack, m&m, 40, -) @4', 'ask(use(kekai, m&m pack, ?)) @4', '參考算法(div(add(mul(make(kekai, sundae, ?, monday), put(kekai, m&m, ?, each sundae monday)), mul(make(kekai, sundae, ?, tuesday), put(kekai, m&m, ?, each sundae tuesday))), have(m&m pack, m&m, ?, -))) @4']
N['train-3046'] = '新謂詞：run、put'
C['train-3047'] = ['price(ticket, dollar, 10) @1', 'have(auditorium, row, 20, -) @2', 'have(row, seat, 10, -) @2', 'sell(play, seat, 3/4) @3', 'ask(earn(play, dollar, ?)) @3', '參考算法(mul(have(auditorium, row, ?, -), have(row, seat, ?, -), sell(play, seat, ?), price(ticket, dollar, ?))) @3']
N['train-3047'] = ''
C['train-3048'] = ['walk out(substitute teacher, 50, percent, after 1 hour) @1', 'have(teaching, hour, 1, -) @1', 'quit(remainder, 30, percent, before lunch) @2', PCT, 'show up(substitute teacher, 60, 7 AM) @3', 'ask(have(substitute teacher, left, ?, after lunch)) @3', '參考算法(mul(show up(substitute teacher, ?, 7 AM), div(sub(have(percent, whole, ?, -), walk out(substitute teacher, ?, percent, after 1 hour)), have(percent, whole, ?, -)), div(sub(have(percent, whole, ?, -), quit(remainder, ?, percent, before lunch)), have(percent, whole, ?, -)))) @3']
N['train-3048'] = '新謂詞：walk out、quit、show up'
C['train-3050'] = ['buy(janet, muffin, some) @1', 'price(muffin, cent, 75) @2', 'pay(janet, dollar, 20) @3', 'change(janet, dollar, 11) @3', 'have(dollar, cent, 100, -) @c', 'ask(buy(janet, muffin, ?)) @4', '參考算法(div(mul(sub(pay(janet, dollar, ?), change(janet, dollar, ?)), have(dollar, cent, ?, -)), price(muffin, cent, ?))) @4']
N['train-3050'] = 'change 在這裡是找零'
C['train-3051'] = ['cost(cat, dollar, 50, ready for adoption) @1', 'cost(adult dog, dollar, 100, ready for adoption) @1', 'cost(puppy, dollar, 150, ready for adoption) @1', 'adopt(cat, 2) @2', 'adopt(adult dog, 3) @2', 'adopt(puppy, 2) @2', 'ask(cost(them, dollar, ?, ready)) @2', '參考算法(add(mul(adopt(cat, ?), cost(cat, dollar, ?, ready for adoption)), mul(adopt(adult dog, ?), cost(adult dog, dollar, ?, ready for adoption)), mul(adopt(puppy, ?), cost(puppy, dollar, ?, ready for adoption)))) @2']
N['train-3051'] = '新謂詞：adopt；150 原文沒寫 dollars，照前文當 dollar'
C['train-3052'] = ['bring(hannah, dollar, 30, county fair) @1', 'spend(hannah, dollar, mul(1/2, bring(hannah, dollar, ?, county fair)), rides) @2', 'spend(hannah, dollar, 5, dessert) @2', 'ask(have(hannah, dollar, ?, left)) @3', '參考算法(sub(bring(hannah, dollar, ?, county fair), add(spend(hannah, dollar, ?, rides), spend(hannah, dollar, ?, dessert)))) @3']
N['train-3052'] = '新謂詞：bring'
C['train-3054'] = ["have(father's side, member, 10, -) @1", PCT, "have(mother's side, member, add(have(father's side, member, ?, -), mul(have(father's side, member, ?, -), div(30, have(percent, whole, ?, -)))), -) @2", 'ask(have(people, count, ?, total)) @3', "參考算法(add(have(father's side, member, ?, -), have(mother's side, member, ?, -))) @3"]
N['train-3054'] = '照字面不含 John 本人＝23；另一讀法加 John＝24'

def 展(pid, s):
    t, tag = s.rsplit(' @', 1)
    if tag == 'c':
        return f'{t} #常識'
    k = int(tag)
    if t.startswith('參考算法('):
        return f'{t} #{k}'
    句 = 題[pid]['sentences'][k - 1]
    return f'{t}. {json.dumps(句, ensure_ascii=False)} #{k}'
assert set(C) == set(題), (set(題) - set(C), set(C) - set(題))
時 = time.strftime('%Y-%m-%d %H:%M')
with (這裡 / '批次21_寫手A.jsonl').open('w', encoding='utf-8') as f:
    for pid in 題:
        卡 = [展(pid, s) for s in C[pid]]
        assert sum((x.startswith('ask(') for x in 卡)) == 1 and sum((x.startswith('參考算法(') for x in 卡)) == 1, pid
        f.write(json.dumps({'題號': pid, '寫卡人': 'Claude子代理-正版卡批次21寫手', '時間': 時, '盲寫': True, '卡': 卡, '備註': N.get(pid, '')}, ensure_ascii=False) + '\n')
print(len(C))
