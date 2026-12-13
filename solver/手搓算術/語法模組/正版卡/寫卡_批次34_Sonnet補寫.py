# -*- coding: utf-8 -*-
import json
from pathlib import Path
這裡 = Path(__file__).parent
題 = {json.loads(l)['題號']: json.loads(l) for l in (這裡 / '批次34_題目.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
C = '常識'
卡 = {}
卡['svamp-chal-89'] = [('have(paco, cookie, 12, start)', 1), ('have(paco, cookie, 16, ate)', 2), ('give(paco, friend, cookie, 21)', 2), ('ask(have(paco, cookie, ?, gave more than ate))', 3), ('參考算法(sub(give(paco, friend, cookie, ?), have(paco, cookie, ?, ate)))', 3)]
卡['svamp-chal-97'] = [('have(ed, marble, 29, more than doug)', 1), ('have(ed, marble, 17, lost)', 2), ('ask(have(ed, marble, ?, more than doug then))', 3), ('參考算法(sub(have(ed, marble, ?, more than doug), have(ed, marble, ?, lost)))', 3)]
卡['svamp-chal-211'] = [('have(baker, cake, 170, made)', 1), ('have(baker, cake, 78, sold)', 2), ('have(baker, cake, 31, bought)', 2), ('ask(have(baker, cake, ?, sold more than bought))', 3), ('參考算法(sub(have(baker, cake, ?, sold), have(baker, cake, ?, bought)))', 3)]
卡['svamp-chal-281'] = [('have(jessie, kilogram, 9, now)', 1), ('have(jessie, kilogram, 62, lost first week)', 2), ('have(jessie, kilogram, 140, lost second week)', 2), ('ask(have(jessie, kilogram, ?, before starting to jog))', 3), ('參考算法(add(have(jessie, kilogram, ?, now), have(jessie, kilogram, ?, lost first week), have(jessie, kilogram, ?, lost second week)))', 3)]
卡['svamp-chal-288'] = [('have(jack, email, 9, morning)', 1), ('have(jack, email, 10, afternoon)', 1), ('have(jack, email, 7, evening)', 1), ('ask(have(jack, email, ?, morning more than evening))', 2), ('參考算法(sub(have(jack, email, ?, morning), have(jack, email, ?, evening)))', 2)]
卡['svamp-chal-290'] = [('have(buckingham palace, painting, 71, -)', 2), ('have(buckingham palace, visitor, 557, that day)', 3), ('have(buckingham palace, visitor, 188, previous day)', 4), ('have(buckingham palace, day, 57, -)', 5), ('ask(have(buckingham palace, visitor, ?, within 57 days))', 5), ('參考算法(add(have(buckingham palace, visitor, ?, that day), have(buckingham palace, visitor, ?, previous day)))', 5)]
卡['svamp-chal-314'] = [('have(katie, ds game, 81, -)', 1), ('have(friend, game, 59, -)', 1), ('ask(have(katie, game, ?, more than friend))', 2), ('參考算法(sub(have(katie, ds game, ?, -), have(friend, game, ?, -)))', 2)]
卡['svamp-chal-322'] = [('have(baker, cake, 99, made)', 1), ('have(baker, cake, 167, bought)', 2), ('have(baker, cake, 89, sold)', 2), ('ask(have(baker, cake, ?, bought more than sold))', 3), ('參考算法(sub(have(baker, cake, ?, bought), have(baker, cake, ?, sold)))', 3)]
卡['svamp-chal-351'] = [('have(haley, tree, 13, died)', 1), ('have(haley, tree, 3, grown initially)', 2), ('ask(have(haley, tree, ?, died more than survived))', 3), ('參考算法(sub(have(haley, tree, ?, died), have(haley, tree, ?, grown initially)))', 3)]
卡['svamp-chal-356'] = [('rate(adam, action figure, 10, shelf)', 1), ('have(room, action figure, 8, hold)', 2), ('ask(have(room, shelf, ?, total))', 3), ('參考算法(div(have(room, action figure, ?, hold), rate(adam, action figure, ?, shelf)))', 3)]
卡['svamp-chal-379'] = [('have(jake, peach, sub(have(steven, peach, ?, -), 3), -)', 1), ('have(jake, apple, add(have(steven, apple, ?, -), 10), -)', 1), ('have(steven, peach, 12, -)', 2), ('have(steven, apple, 15, -)', 2), ('ask(have(steven, apple, ?, more than peach))', 3), ('參考算法(sub(have(steven, apple, ?, -), have(steven, peach, ?, -)))', 3)]
卡['svamp-chal-399'] = [('have(marco and dad, pound, 35, together)', 2), ('have(marco, pound, 13, -)', 3), ('ask(have(dad, pound, ?, more than marco))', 4), ('參考算法(sub(sub(have(marco and dad, pound, ?, together), have(marco, pound, ?, -)), have(marco, pound, ?, -)))', 4)]
卡['svamp-chal-425'] = [('rate(razorback shop, dollar, 51, t-shirt)', 1), ('rate(razorback shop, dollar discount, 8, t-shirt)', 2), ('have(razorback shop, t-shirt, 130, sold)', 2), ('ask(have(razorback shop, dollar, ?, selling t-shirt))', 3), ('參考算法(mul(sub(rate(razorback shop, dollar, ?, t-shirt), rate(razorback shop, dollar discount, ?, t-shirt)), have(razorback shop, t-shirt, ?, sold)))', 3)]
卡['svamp-chal-455'] = [('have(ryan, hour, 6, learning english)', 1), ('have(ryan, hour, 7, learning chinese)', 1), ('ask(have(ryan, hour, ?, chinese more than english))', 2), ('參考算法(sub(have(ryan, hour, ?, learning chinese), have(ryan, hour, ?, learning english)))', 2)]
卡['svamp-chal-462'] = [('have(recipe, flour cup, 12, -)', 2), ('have(recipe, sugar cup, 14, -)', 2), ('have(recipe, salt cup, 7, -)', 2), ('have(mary, flour cup, 2, put in)', 3), ('ask(have(mary, cup, ?, flour more than salt to add))', 4), ('參考算法(sub(sub(have(recipe, flour cup, ?, -), have(mary, flour cup, ?, put in)), have(recipe, salt cup, ?, -)))', 4)]
卡['svamp-chal-566'] = [('have(you, bag, 14, -)', 1), ('have(you, cookie, 28, total)', 2), ('have(you, candy, 86, total)', 2), ('ask(have(you, bag, ?, -))', 3), ('參考算法(have(you, bag, ?, -))', 3)]
卡['svamp-chal-603'] = [('rate(razorback shop, dollar, 115, jersey)', 1), ('rate(razorback shop, dollar, 25, t-shirt)', 1), ('have(razorback shop, t-shirt, 113, sold)', 2), ('have(razorback shop, jersey, 78, sold)', 2), ('ask(have(jersey, dollar, ?, more than t-shirt))', 3), ('參考算法(sub(rate(razorback shop, dollar, ?, jersey), rate(razorback shop, dollar, ?, t-shirt)))', 3)]
卡['svamp-chal-652'] = [('have(recipe, flour cup, 9, -)', 2), ('have(recipe, sugar cup, 11, -)', 2), ('have(mary, flour cup, 4, put in)', 3), ('ask(have(mary, cup, ?, sugar more than flour to add))', 4), ('參考算法(sub(have(recipe, sugar cup, ?, -), sub(have(recipe, flour cup, ?, -), have(mary, flour cup, ?, put in))))', 4)]
卡['svamp-chal-688'] = [('have(fence, bird, 3, first)', 1), ('change(fence, bird, 2, came)', 2), ('change(fence, stork, 6, came)', 2), ('ask(have(fence, stork, ?, more than bird))', 3), ('參考算法(sub(change(fence, stork, ?, came), add(have(fence, bird, ?, first), change(fence, bird, ?, came))))', 3)]
卡['svamp-chal-722'] = [('have(lawrence county, kid, 898051, -)', 1), ('have(lawrence county, kid, 629424, go to camp)', 2), ('ask(have(lawrence county, kid, ?, stay home))', 3), ('參考算法(sub(have(lawrence county, kid, ?, -), have(lawrence county, kid, ?, go to camp)))', 3)]
卡['svamp-chal-771'] = [('have(recipe, sugar cup, 9, -)', 2), ('have(recipe, flour cup, 14, -)', 2), ('have(recipe, salt cup, 40, -)', 2), ('have(mary, flour cup, 4, put in)', 3), ('ask(have(mary, cup, ?, flour more than sugar to add))', 4), ('參考算法(sub(sub(have(recipe, flour cup, ?, -), have(mary, flour cup, ?, put in)), have(recipe, sugar cup, ?, -)))', 4)]
卡['svamp-chal-800'] = [('have(dan, dollar, 2, -)', 1), ('have(dan, dollar, 6, candy bar)', 2), ('have(dan, dollar, 3, chocolate)', 2), ('ask(have(dan, dollar, ?, candy bar more than chocolate))', 3), ('參考算法(sub(have(dan, dollar, ?, candy bar), have(dan, dollar, ?, chocolate)))', 3)]
卡['svamp-chal-811'] = [('have(recipe, flour cup, 6, -)', 2), ('have(recipe, sugar cup, 13, -)', 2), ('have(mary, flour cup, 8, more than sugar to add)', 4), ('ask(have(mary, flour cup, ?, to add))', 5), ('參考算法(add(have(recipe, sugar cup, ?, -), have(mary, flour cup, ?, more than sugar to add)))', 5)]
卡['svamp-chal-832'] = [('have(lawrence county, kid, 202958, went to camp)', 1), ('have(lawrence county, kid, 777622, stay home)', 1), ('ask(have(lawrence county, kid, ?, stayed home more than went to camp))', 2), ('參考算法(sub(have(lawrence county, kid, ?, stay home), have(lawrence county, kid, ?, went to camp)))', 2)]
卡['svamp-chal-887'] = [('have(danny, bottle cap, 6, threw away)', 2), ('have(danny, bottle cap, 50, found)', 2), ('have(danny, bottle cap, 60, now)', 3), ('ask(have(danny, bottle cap, ?, found more than threw away))', 4), ('參考算法(sub(have(danny, bottle cap, ?, found), have(danny, bottle cap, ?, threw away)))', 4)]
卡['svamp-chal-895'] = [('rate(debby, bottle, 109, day)', 2), ('have(debby, day, 74, last)', 3), ('ask(have(debby, bottle, ?, bought))', 4), ('參考算法(mul(rate(debby, bottle, ?, day), have(debby, day, ?, last)))', 4)]
卡['svamp-chal-912'] = [('have(baker, cake, 157, made)', 1), ('have(baker, pastry, 169, made)', 1), ('have(baker, cake, 158, sold)', 2), ('have(baker, pastry, 147, sold)', 2), ('ask(have(baker, cake, ?, sold more than pastry))', 3), ('參考算法(sub(have(baker, cake, ?, sold), have(baker, pastry, ?, sold)))', 3)]
卡['svamp-chal-978'] = [('have(david, push-up, add(have(zachary, push-up, ?, -), 36), -)', 1), ('have(david, crunch, sub(have(zachary, crunch, ?, -), 33), -)', 1), ('have(zachary, push-up, 58, -)', 2), ('have(zachary, crunch, 33, -)', 2), ('ask(have(zachary, push-up, ?, more than crunch))', 3), ('參考算法(sub(have(zachary, push-up, ?, -), have(zachary, crunch, ?, -)))', 3)]
卡['svamp-chal-986'] = [('have(rachel, page math homework, 11, -)', 1), ('have(rachel, page reading homework, 2, -)', 1), ('have(rachel, page biology homework, 3, -)', 1), ('ask(have(rachel, page, ?, math more than biology))', 2), ('參考算法(sub(have(rachel, page math homework, ?, -), have(rachel, page biology homework, ?, -)))', 2)]
卡['svamp-chal-989'] = [('rate(melissa, point, 109, game)', 1), ('rate(melissa, bonus point, 82, game)', 2), ('have(melissa, game, 79, -)', 3), ('ask(have(melissa, point, ?, 79 games))', 3), ('參考算法(mul(add(rate(melissa, point, ?, game), rate(melissa, bonus point, ?, game)), have(melissa, game, ?, -)))', 3)]

def 行(s, n):
    if s.startswith('參考算法('):
        return f'{s} #{n}'
    if n == C:
        return f'{s} #常識'
    return f'''{s}. "{題[k]['sentences'][n - 1]}" #{n}'''
出 = []
for k, v in 卡.items():
    出.append({'題號': k, '寫卡人': 'Claude(Sonnet 5.5)子代理-免費起草卡（盲寫）', '盲寫': True, '卡': [行(s, n) for s, n in v], '備註': ''})
(這裡 / '批次34_Sonnet補寫.jsonl').write_text('\n'.join((json.dumps(x, ensure_ascii=False) for x in 出)) + '\n', encoding='utf-8')
print(len(出))
