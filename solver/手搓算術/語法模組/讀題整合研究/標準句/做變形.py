# -*- coding: utf-8 -*-
import json, random, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
random.seed(348)
src = sys.argv[1] if len(sys.argv) > 1 else '樣本_200.jsonl'
rows = [json.loads(l) for l in open(HERE / src, encoding='utf-8')]
新名 = ['Zara', 'Omar', 'Priya', 'Mateo', 'Lena', 'Kofi', 'Ingrid', 'Tariq', 'Noor', 'Bruno', 'Yuki', 'Sven']
新數 = [13, 17, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67]
數 = re.compile('(?<![\\w.$])(\\d+)(?![\\w])')

def 大寫名(s):
    return {w for w in re.findall('\\b[A-Z][a-z]{2,}\\b', s)}
停 = {'The', 'She', 'His', 'Her', 'They', 'Each', 'How', 'There', 'That', 'This', 'When', 'After', 'Before', 'What', 'Then', 'If', 'For', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February'}

def 換(r):
    句 = r['原句']
    數們 = 數.findall(句)
    if not 數們 or re.search('\\b(one|two|three|four|five|six|seven|eight|nine|ten|twice|half|dozen|double|triple|quarter|third|thrice)\\b', 句, re.I):
        return None
    if '$' in 句 and False:
        return None
    名們 = sorted((大寫名(句) | 大寫名(' '.join(r['前文']))) - 停)
    卡 = ' '.join(r['卡行']).lower()
    名們 = [n for n in 名們 if n.lower() in 卡]
    if not 名們:
        return None
    mp = dict(zip(名們, random.sample(新名, len(名們))))
    nm = {}
    pool = 新數[:]
    random.shuffle(pool)
    for d in 數們:
        if d not in nm:
            nm[d] = str(pool.pop()) if int(d) > 2 else d

    def 替名(s):
        for o, n in mp.items():
            s = re.sub('\\b' + o + '\\b', n, s)
        return s

    def 替名小(s):
        for o, n in mp.items():
            s = re.sub('\\b' + o.lower() + '\\b', n.lower(), s)
        return s

    def 替數(s):
        return 數.sub(lambda m: nm.get(m.group(1), m.group(1)), s)
    新 = dict(r)
    新['原句'] = 替數(替名(句))
    新['前文'] = [替名(x) for x in r['前文']]
    新['全句'] = [替名(x) for x in r['全句']]
    新['全句'][r['句號'] - 1] = 新['原句']
    新['卡行'] = [替名小(替數(l)) for l in r['卡行']]
    新['id'] = r['id'] + '~變'
    新['來源id'] = r['id']
    新['換'] = {'名': mp, '數': nm}
    return 新
out = []
if len(sys.argv) > 2:
    優 = json.load(open(HERE / sys.argv[2], encoding='utf-8'))
    rows = [r for r in rows if r['id'] in 優] + [r for r in rows if r['id'] not in 優]
for r in rows:
    x = 換(r)
    if x:
        out.append(x)
if len(sys.argv) <= 2:
    random.shuffle(out)
out = out[:20]
(HERE / '變形_20.jsonl').write_text('\n'.join((json.dumps(x, ensure_ascii=False) for x in out)), encoding='utf-8')
print(len(out))
for x in out[:5]:
    print(x['原句'], '|', x['卡行'][0][:90])
