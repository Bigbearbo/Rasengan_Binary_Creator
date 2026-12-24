# -*- coding: utf-8 -*-
import sys, random, collections, re
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
R = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
每型 = int(sys.argv[2]) if len(sys.argv) > 2 else 24
寫 = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 12: 'twelve', 15: 'fifteen', 20: 'twenty'}
人們 = {'常見名': ['Tom', 'Mia', 'Ben', 'Lucy'], '少見名': ['Priya', 'Kofi', 'Ingrid', 'Mateo'], '稱呼': ['Mr. Lee', 'Mrs. Gray'], '親屬': ['My brother', 'Her uncle'], '職業': ['The baker', 'A teacher']}
物們 = {'規則': ['apples', 'pens', 'stickers'], '不規則': ['mice', 'geese', 'loaves'], '兩個字': ['toy cars', 'ice cubes'], '帶顏色': ['red marbles', 'blue cups']}
數法 = {'數字': str, '寫成字': lambda n: 寫.get(n, str(n))}

def 抽(d):
    k = R.choice(list(d))
    return (k, R.choice(d[k]))

def 出(型):
    人軸, 人 = 抽(人們)
    他軸, 他 = 抽({k: v for k, v in 人們.items() if k in ('常見名', '少見名')})
    while 他 == 人:
        他 = R.choice(人們[他軸])
    物軸, 物 = 抽(物們)
    數軸 = R.choice(list(數法))
    N = 數法[數軸]
    a, b, c = (R.choice([12, 15, 20]), R.choice([3, 5, 7]), R.choice([2, 4, 6]))
    小 = 人[0].lower() + 人[1:] if 人軸 in ('親屬', '職業') else 人
    小 = 小.replace('a teacher', 'the teacher')
    說軸 = R.choice([0, 1, 2])
    if 型 == '拿走剩幾個':
        動 = ['gives {b} {物} to {他}', 'loses {b} {物}', 'sells {b} of them'][說軸]
        q = f'{人} has {N(a)} {物}. {小[0].upper() + 小[1:]} {動.format(b=N(b), 物=物, 他=他)}. How many {物} does {小} have left?'
        答 = a - b
    elif 型 == '得到有幾個':
        動 = ['buys {b} more {物}', 'finds {b} more', 'gets {b} {物} from {他}'][說軸]
        q = f'{人} has {N(a)} {物}. Then {小} {動.format(b=N(b), 物=物, 他=他)}. How many {物} does {小} have now?'
        答 = a + b
    elif 型 == '兩人一共':
        q = f'{人} has {N(a)} {物} and {他} has {N(b)} {物}. ' + ['How many {0} do they have altogether?', 'How many {0} do they have in all?', 'What is the total number of {0}?'][說軸].format(物)
        答 = a + b
    elif 型 == '比多少':
        q = f'{人} has {N(a)} {物}. {他} has {N(b)} {物}. ' + [f'How many more {物} does {小} have than {他}?', f'How many fewer {物} does {他} have than {小}?', f'What is the difference between the numbers of {物} they have?'][說軸]
        答 = a - b
    elif 型 == '多幾個是幾個':
        q = f'{人} has {N(a)} {物}. {他} has {N(b)} ' + ['more {0} than {1}', 'fewer {0} than {1}', 'more than {1}'][說軸].format(物, 小) + f'. How many {物} does {他} have?'
        答 = a - b if 說軸 == 1 else a + b
    elif 型 == '每個裡幾個':
        q = [f'There are {N(c)} boxes. Each box has {N(b)} {物}. How many {物} are there in all?', f'{人} has {N(c)} bags with {N(b)} {物} in each bag. How many {物} does {小} have?', f'{人} puts {N(b)} {物} in each of {N(c)} baskets. How many {物} does {小} put in the baskets?'][說軸]
        答 = b * c
    elif 型 == '平分':
        t = b * c
        q = [f'{人} shares {t} {物} equally among {N(c)} friends. How many {物} does each friend get?', f'{t} {物} are divided equally into {N(c)} groups. How many {物} are in each group?', f'{人} packs {t} {物} into bags of {N(b)}. How many bags does {小} need?'][說軸]
        答 = c if 說軸 == 2 else b
    elif 型 == '買東西花多少':
        q = [f'{人} buys {N(b)} {物}. Each one costs {N(c)} dollars. How much does {小} spend?', f'{物[0].upper() + 物[1:]} cost ${c} each. How much do {N(b)} {物} cost?', f'{人} bought {N(b)} {物} for ${c} each. How much did {小} pay in total?'][說軸]
        答 = b * c
    elif 型 == '找錢':
        q = f'{人} has ${a}. {小[0].upper() + 小[1:]} ' + [f'spends ${b} on {物}. How much money does {小} have left?', f'buys some {物} for ${b}. How many dollars are left?', f'pays ${b} for lunch. How much money is left?'][說軸]
        答 = a - b
    else:
        倍 = ['twice as many', 'three times as many', 'half as many'][說軸]
        a = 12 if 說軸 == 2 else a
        q = f'{人} has {N(a)} {物}. {他} has {倍} {物} as {小}. How many {物} does {他} have?'
        答 = [a * 2, a * 3, a // 2][說軸]
    抽樣 = (人軸, 他軸, 物軸, 說軸)
    return (q, 答, 題面軸(q, *抽樣, 人, 他, 物))

def 題面軸(q, 人軸, 他軸, 物軸, 說軸, 人, 他, 物):
    文 = q.lower()
    軸 = [f'說法{說軸 + 1}']
    if 人.lower() in 文:
        軸.append(人軸)
    if 他.lower() in 文:
        軸.append('第二人物' + 他軸)
    if 物.lower() in 文:
        軸.append('東西' + 物軸)
    有數 = bool(re.search('\\b[0-9]+\\b', 文))
    有字 = bool(set(re.findall('[a-z]+', 文)).intersection(寫.values()))
    if 有數 and 有字:
        軸.append('混用')
    elif 有字:
        軸.append('寫成字')
    elif 有數:
        軸.append('數字')
    return tuple(軸)
型們 = ['拿走剩幾個', '得到有幾個', '兩人一共', '比多少', '多幾個是幾個', '每個裡幾個', '平分', '買東西花多少', '找錢', '幾倍']
if __name__ == '__main__':
    import 指揮
    總 = collections.Counter()
    軸計 = collections.defaultdict(collections.Counter)
    例 = []
    for 型 in 型們:
        計 = collections.Counter()
        for _ in range(每型):
            q, 答, 軸 = 出(型)
            r = 指揮.解一題(q)
            我 = r.get('答')
            k = '拒' if 我 is None else '對' if str(我) == str(答) else '錯'
            計[k] += 1
            總[k] += 1
            for x in 軸:
                軸計[x][k] += 1
            if k != '對':
                例.append((k, 型, 答, 我, q, str(r.get('因'))[:70]))
        print(型, dict(計), flush=True)
    print('合計', dict(總))
    for x, c in sorted(軸計.items(), key=lambda t: -t[1]['對'] / sum(t[1].values())):
        print(f"{x}: 對 {c['對']}/{sum(c.values())} 錯 {c['錯']}")
    for e in sorted(例, key=lambda e: e[0] != '錯')[:45]:
        print(*e, sep=' | ')
