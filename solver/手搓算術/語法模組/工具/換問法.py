# -*- coding: utf-8 -*-
import collections, json, os, re, sys
from fractions import Fraction
from multiprocessing import Pool
sys.path[:0] = ['.']
if '--中文' in sys.argv:
    os.environ['吃基本行'] = '中文'
裝 = ('容器', '地方', '車')

def 誰和什麼(句們, 基本行, 語) -> tuple:
    誰, 物, 打算 = (collections.OrderedDict(), collections.OrderedDict(), False)
    for s in 句們:
        行 = 基本行(s)
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        修 = collections.defaultdict(list)
        打算 |= any((d['情形'] in ('打算', '還沒') for d in 語.取欄(行, '動')))
        for m in 語.取欄(行, '修'):
            if m['寫的'] == '修飾' and (not re.search('\\d|^(?:another|more|other|extra|additional)$', str(m['修']))):
                修[m['號']].append(m['修'])
        數的 = {x.split('｜')[4] for x in 行 if x.startswith('數｜') and len(x.split('｜')) > 4}
        for 號, d in 詞.items():
            字 = d['原字']
            if 號 in 數的:
                if d['型別'] not in ('人', '錢', '時間', '單位') and (d['單複'] == '多' or not 字.isascii()):
                    物.setdefault(' '.join([*修[號], 字]) if 字.isascii() else 字, d['原形'])
            elif d['型別'] == '人' and (not 字.isascii() or 字[:1].isupper()):
                誰.setdefault(字, True)
            elif d['型別'] in 裝 and 修[號] and (d['單複'] != '多'):
                誰.setdefault('the ' + ' '.join([*修[號], 字]) if 字.isascii() else ''.join([*修[號], 字]), False)
    return (list(誰.items()), list(物), 打算)

def 問句們(誰, 物, 文) -> list:
    出 = []
    中 = not 物.isascii()
    for w, 人 in 誰:
        if 中:
            出 += [('各', w, f"{w}{('' if 人 else '裡')}現在有幾個{物}？"), ('各', w, f"{w}{('' if 人 else '裡')}最後有幾個{物}？")]
        elif 人:
            出 += [('各', w, f'How many {物} does {w} have now?'), ('各', w, f'How many {物} does {w} have in the end?')]
        else:
            在 = (m[1] if (m := re.search('\\b(in|on) ' + re.escape(w), 文, re.I)) else 'in').lower()
            出 += [('各', w, f'How many {物} are {在} {w} now?'), ('各', w, f'How many {物} are {在} {w} in the end?')]
    if len(誰) > 1 and len({人 for _, 人 in 誰}) == 1:
        出.append(('全', '', f'他們現在一共有幾個{物}？' if 中 and 誰[0][1] else f'現在一共有幾個{物}？' if 中 else f'How many {物} do they have altogether now?' if 誰[0][1] else f'How many {物} are there altogether now?'))
    return 出

def 值(a):
    try:
        return Fraction(str(a).replace('$', '').replace(',', '').split()[0])
    except Exception:
        return a

def 打架(問答: list, 原問: str, 原答) -> list:
    各 = collections.OrderedDict()
    全 = None
    出 = []
    for 種, w, 問, a in 問答:
        if a is None:
            continue
        if 種 == '全':
            全 = 值(a)
        else:
            各.setdefault(w, []).append(值(a))
        if 原答 is not None and re.sub(' now\\b| in the end\\b| left\\b|\\W', '', 問.lower()) == re.sub(' now\\b| in the end\\b| left\\b|\\W', '', 原問.lower()) and (值(a) != 值(原答)):
            出.append('跟原題不同')
    if any((len(set(v)) > 1 for v in 各.values())):
        出.append('說法不同')
    人數 = len({w for 種, w, _, _ in 問答 if 種 == '各'})
    if 全 is not None and len(各) == 人數 > 1 and all((isinstance(v[0], Fraction) for v in 各.values())) and isinstance(全, Fraction) and (sum((v[0] for v in 各.values())) != 全):
        出.append('加不起來')
    return list(dict.fromkeys(出))

def 跑(q):
    import 接基本行 as j, 螺旋語 as 語, 指揮, 描述入口 as D
    from 概念 import 行成事實

    def 解(x):
        try:
            a = D.解(x, 用=[行成事實.讀]).get('答') if '--只新零件' in sys.argv else D.解(x).get('答') if '--中文' in sys.argv else 指揮.解一題(x).get('答')
        except Exception:
            a = None
        return None if a is None else str(a)
    try:
        if q.isascii() or not re.search('[一-龥]', q):
            段 = re.split('(?<=[.?!])\\s+', q.strip())
            描, 原問 = (段[:-1], 段[-1])
        else:
            描, 原問, _ = j.中文切題(q)
        文 = ' '.join(描) if q.isascii() else ''.join(描)
        誰, 物們, 打算 = 誰和什麼(描, j.基本行, 語)
    except Exception:
        return None
    if not 誰 or not 物們 or len(誰) > 5:
        return None
    原答, 出 = (解(q), [])
    for 物 in 物們[:3]:
        問答 = [(種, w, 問, 解(文 + (' ' if q.isascii() else '') + 問)) for 種, w, 問 in 問句們(誰, 物, 文) if not (打算 and re.search('in the end|最後', 問))]
        出.append({'物': 物, '問答': [x[1:] if x[0] == '各' else ('全部', *x[2:]) for x in 問答], '打架': 打架(問答, 原問, 原答)})
    return {'題': q, '原答': 原答, '換': 出}

def 自測():
    問 = [('各', 'Mia', 'How many pens does Mia have now?', '5'), ('各', 'Mia', 'How many pens does Mia have in the end?', '5'), ('各', 'Leo', 'x', '3'), ('各', 'Leo', 'x', None), ('全', '', 'y', '9')]
    assert 打架(問, 'z?', None) == ['加不起來']
    問[-1] = ('全', '', 'y', '8 pens')
    assert 打架(問, 'z?', None) == []
    assert 打架(問, 'How many pens does Mia have?', '8') == ['跟原題不同']
    問[1] = (*問[1][:3], '8')
    assert 打架(問, 'z?', None) == ['說法不同']
    問[1] = (*問[1][:3], None)
    問[2] = (*問[2][:3], None)
    問[-1] = ('全', '', 'y', '9')
    assert 打架(問, 'z?', None) == [], '有人不答就不能說加不起來'
    print('自測過')
if __name__ == '__main__':
    if '--自測' in sys.argv:
        自測()
        sys.exit()
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if re.search('驗收|留考|保留|盲|封|雙號', sys.argv[1]):
        sys.exit('這個檔名是考題或保留的，不跑')
    題 = list(dict.fromkeys((d.get('題') or d.get('題目') for d in map(json.loads, filter(str.strip, open(sys.argv[1], encoding='utf-8'))))))
    if '--最多' in sys.argv:
        題 = 題[:int(sys.argv[sys.argv.index('--最多') + 1])]
    C, 例 = (collections.Counter(), collections.defaultdict(list))
    with Pool(2) as p, open(sys.argv[2], 'w', encoding='utf-8') as f:
        for r in p.imap(跑, 題, chunksize=4):
            if not r:
                C['問不出來（沒有人或盒子、沒有數得出的東西）'] += 1
                continue
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
            f.flush()
            C['有換問'] += 1
            for x in r['換']:
                C['問了幾句'] += len(x['問答'])
                C['答了幾句'] += sum((y[-1] is not None for y in x['問答']))
                for k in x['打架']:
                    C['打架·' + k] += 1
                    例[k].append((r['題'], r['原答'], x))
    print('用', '只用新零件' if '--只新零件' in sys.argv else '描述入口、中文開' if '--中文' in sys.argv else '正式版', dict(C))
    for k, v in 例.items():
        print('—', k, len(v))
        for q, a, x in v[:12]:
            print('   ', q[:230], '｜原答', a, '｜', '；'.join((f'{y[0]} {y[-1]}' for y in x['問答'])))
