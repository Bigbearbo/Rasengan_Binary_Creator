# -*- coding: utf-8 -*-
import sys, json, random, collections, math
from fractions import Fraction
sys.path[:0] = ['.']
內建 = {'人': '常見(200)=Tom,Mia ; 沒聽過(200)=Zyra,Bexley ; 多義(50)=May,Will,Grant,Rose ; 稱呼(20)=Mr. Hill,Coach Lee,Dr. Snow ; 親戚(20)=Aunt May,Uncle Bill', '乙': '常見(200)=Ben,Ann ; 沒聽過(200)=Quill,Chidi ; 多義(50)=June,Mark,Hope ; 稱呼(20)=Mrs. Rivers,Coach Diaz ; 親戚(20)=Aunt Joy,his brother', '物': '一般(500)=pens,marbles ; 不規則(20)=mice,geese ; 兩個字(300)=toy cars,bus tickets ; 帶顏色(100)=red balls,blue kites ; 裝東西的(30)=boxes,jars', 'x': '數字=40,88,112', 'y': '數字=5,9,13 ; 寫成字=five,nine,thirteen ; 打=a dozen,two dozen', 'z': '數字=3,4,7 ; 寫成字=three,four,seven'}
數詞 = dict(three=3, four=4, five=5, seven=7, nine=9, thirteen=13, **{'a dozen': 12, 'two dozen': 24})

def 讀型(檔):
    for 段 in open(檔, encoding='utf-8').read().split('\n\n'):
        d = dict(((a.strip(), b.strip()) for a, _, b in (l.partition(':') for l in 段.splitlines()) if b.strip() and (not a.startswith('#'))))
        if '題' in d:
            yield d

def 類(s):
    出 = {}
    for c in s.split(';'):
        a, _, b = c.partition('=')
        名, _, n = a.strip().rstrip(')').partition('(')
        出[名.strip()] = (int(n or 1), [x.strip() for x in b.split(',')])
    return 出

def 值(s):
    try:
        return Fraction(str(s).replace('$', '').replace(',', '').split()[0])
    except (ValueError, IndexError):
        return None

def 考(指揮, d, 選):
    題 = d['題']
    for k, v in 選.items():
        題 = 題.replace('{%s}' % k, v)
    題 = 題[0].upper() + 題[1:]
    try:
        a = 指揮.解一題(題).get('答')
    except Exception as e:
        return ('當', 題, type(e).__name__)
    if d['答'] == '拒':
        return ('對' if a is None else '錯', 題, a)
    數 = {k: Fraction(數詞.get(選[k], 選[k])) for k in 'xyz' if k in 選}
    準 = eval(d['答'], {'__builtins__': {}, 'F': Fraction}, 數)
    return ('拒' if a is None else '對' if 值(a) == 準 else '錯', 題, a)

def 量(指揮, d, 抽=40, 種子=1):
    軸 = {k: 類(d.get(k, 內建.get(k, ''))) for k in dict.fromkeys(list(內建) + list(d)) if '{%s}' % k in d['題']}
    底 = {k: next(iter(v.values()))[1][0] for k, v in 軸.items()}
    錯, 會, 記 = ([], {}, {})

    def 問(選):
        t = tuple(選.items())
        if t not in 記:
            記[t] = 考(指揮, d, 選)
        if 記[t][0] in ('錯', '當') and 記[t] not in 錯:
            錯.append(記[t])
        return 記[t][0]
    大 = lambda k, 類們: sum((軸[k][c][0] for c in 類們))
    print('\n【%s】底題：%s' % (d.get('名', '?'), 問(底)))
    缺 = {}
    for k, cs in 軸.items():
        果 = {c: [問({**底, k: v}) for v in vs] for c, (_, vs) in cs.items()}
        會[k] = [c for c, r in 果.items() if set(r) == {'對'}]
        缺[k] = [c for c in 果 if c not in 會[k]]
        if len(cs) > 1 or 缺[k]:
            print('  %s：會 %d／%d%s' % (k, 大(k, 會[k]), 大(k, cs), '\u3000缺：' + '、'.join(('%s %d（抽 %d 對 %d%s）' % (c, cs[c][0], len(果[c]), 果[c].count('對'), '、有錯' if '錯' in 果[c] else '') for c in 缺[k])) if 缺[k] else ''))
    rnd = random.Random(種子)
    c = collections.Counter()
    看 = set()
    if all(會.values()):
        for _ in range(抽 * 20):
            g = tuple(((k, rnd.choice(會[k])) for k in 軸))
            if g in 看 or len(看) >= 抽:
                continue
            選 = {k: rnd.choice(軸[k][x][1]) for k, x in g}
            if '人' in 選 and 選['人'] == 選.get('乙'):
                continue
            看.add(g)
            c[問(選)] += 1
    n = sum(c.values())
    率 = c['對'] / n if n else 0
    全 = math.prod((大(k, v) for k, v in 軸.items()))
    有 = round(math.prod((大(k, 會[k]) for k in 軸)) * 率)
    像 = [d[k] for k in d if k.startswith('像')]
    像判 = collections.Counter()
    像不對 = []
    for 段 in 像:
        題, _, 答 = 段.partition('=>')
        for m in range(8):
            選 = {k: 底[k] if m == 0 else rnd.choice(rnd.choice(list(v.values()))[1]) for k, v in 軸.items()}
            if '人' in 選 and 選['人'] == 選.get('乙'):
                continue
            j, q, a = 考(指揮, {'題': 題.strip(), '答': 答.strip()}, 選)
            像判[j] += 1
            if j != '對':
                像不對.append((j, q, a))
    壞 = 像判['錯'] + 像判['當']
    if 像:
        print('  對照（長得像但不同）：對 %d、答錯 %d、當掉 %d、漏答 %d%s%s' % (像判['對'], 像判['錯'], 像判['當'], 像判['拒'], '\u3000→ 這一型先不算會，該分開的沒分開' if 壞 else '', '\u3000（全部漏答，等於沒驗到）' if 像判['拒'] and (not 像判['對']) else ''))
    else:
        print('  ！沒附對照，不知道有沒有把該分開的混在一起')
    for j, q, a in 像不對[:3]:
        print('    對照%s：%s → %s' % ({'錯': '答錯', '當': '當掉', '拒': '漏答'}[j], q, a))
    if 壞:
        有 = 0
        錯 += [x for x in 像不對 if x[0] != '拒']
    print('  全部約 %s 種；會的類疊起來抽 %d 種：對 %d、錯 %d、當掉 %d、拒 %d → 估計會 %s 種（%.0f%%）' % (f'{全:,}', n, c['對'], c['錯'], c['當'], c['拒'], f'{有:,}', 100 * 有 / 全))
    for j, 題, a in 錯[:2]:
        print('    答錯：%s → %s' % (題, a))
    if 問(底) != '對':
        return (全, 有, len(錯), {('底題', '【%s】先會最簡單的那一題' % d.get('名', '?')): (1, 1.0)}, 軸)
    多 = {(k, x): (軸[k][x][0], 軸[k][x][0] * math.prod((大(m, 會[m]) for m in 軸 if m != k)) * (率 or 1) / 全) for k in 軸 for x in 缺[k]}
    return (全, 有, len(錯), 多, 軸)
if __name__ == '__main__':
    import 指揮
    併 = {'乙': '人', 'x': '數', 'y': '數', 'z': '數'}
    率檔 = json.load(open(sys.argv[4], encoding='utf-8'))['出現率'] if len(sys.argv) > 4 else {}
    r = []
    缺 = collections.defaultdict(set)
    有 = collections.defaultdict(set)
    份 = {}
    for d in 讀型(sys.argv[1]):
        名 = d.get('名', '?')
        x = 量(指揮, d, int((sys.argv[2:3] or [40])[0]), int((sys.argv[3:4] or [1])[0]))
        r.append(x)
        for k, cs in x[4].items():
            for c, (大, _) in cs.items():
                有[併.get(k, k), c].add(名)
                份[併.get(k, k), c] = (大, 大 / sum((n for n, _ in cs.values())))
        for k, c in x[3]:
            缺[併.get(k, k), c].add(名)
    print('\n合計 %d 型：平均會 %.0f%%；答錯 %d 題' % (len(r), 100 * sum((x[1] / x[0] for x in r)) / len(r), sum((x[2] for x in r))))

    def 出現(k, c):
        if '%s・%s' % (k, c) in 率檔:
            return (率檔['%s・%s' % (k, c)], '數過')
        if k in 率檔:
            return ({t: v * 份.get((k, c), (1, 1))[1] for t, v in 率檔[k].items()}, '整軸數過、類照大小分')
        return (None, '沒數過')
    行 = []
    for (k, c), 型 in 缺.items():
        成 = len(型) / max(len(有.get((k, c), 型)), 1)
        p, 哪 = 出現(k, c)
        行.append((max((v * 成 for v in p.values())) if p else -1, k, c, 型, 成, p, 哪))
    print('\n先補哪一類＝出現率 × 用到它的題型裡幾成還不會（每 100 題約碰到幾題；低中高＝難度）')
    for _, k, c, 型, 成, p, 哪 in sorted(行, key=lambda z: -z[0]):
        print('  %s・%s：%s（%d／%d 型不會：%s；%s）' % (k, c, '\u3000'.join(('%s %.1f' % (t, 100 * v * 成) for t, v in p.items())) if p else '—', len(型), len(有.get((k, c), 型)), '、'.join(sorted(型)), 哪))
