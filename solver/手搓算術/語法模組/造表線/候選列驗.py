# -*- coding: utf-8 -*-
import json, os, re, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 題文正規
_詞數 = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'twice': 2, 'double': 2, 'half': F(1, 2), 'dozen': 12, 'thirty': 30, 'twenty': 20, 'fifteen': 15}

def _數(s):
    try:
        return F(str(s).replace(',', '').replace('$', '').strip())
    except Exception:
        return None

def _句數(句):
    out = {F(x.replace(',', '')) for x in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', 句)}
    out |= {F(int(a), int(b)) for a, b in re.findall('\\b(\\d+)/(\\d+)\\b', 句)}
    out |= {F(v) for w, v in _詞數.items() if w not in ('a', 'an') and re.search('\\b' + w + '\\b', 句.lower())}
    return out

def _列數(列):
    out = set()
    for L in 列:
        L2 = re.sub('@t\\d+|\\bt\\d+ |[^\\W\\d]+\\d+(?==)|[人物處]\\d+', ' ', L.split('#')[0])
        L2 = re.sub('\\b[xy]\\d+\\b', ' ', L2)
        out |= {F(a) / F(b) for a, b in re.findall('(\\d+)/(\\d+)', L2)}
        out |= {F(x) for x in re.findall('(?<![\\w./])\\d+(?:\\.\\d+)?(?![\\w/])', L2)}
    return out - {F(0)}

def 驗(d):
    import 因果模擬 as CS
    import 點名圖
    out = {'題號': d.get('題號'), '區': d.get('區'), '過': False, '缺': []}
    for k in ('題號', '區', '題', '標答', '名', '句列', '問', '寫的人'):
        if d.get(k) in (None, '', []):
            out['缺'].append(f'少欄位 {k}')
    if out['缺']:
        return out
    題 = re.sub('\\s+', ' ', d['題']).strip()
    接 = re.sub('\\s+', ' ', ' '.join((x['句'] for x in d['句列']))).strip()
    問句 = 題文正規.切句(題, '舊一格')[-1]
    if 接 not in (題, 題[:len(題) - len(問句)].strip()):
        out['缺'].append('丁：句列的句子接起來不是原題（或原題去掉問句）')
    前數, 全列數 = (set(), set())
    for x in d['句列']:
        全列數 |= _列數(x.get('列') or [])
    for i, x in enumerate(d['句列'], 1):
        s = _句數(x['句'])
        前數 |= s
        r = _列數(x.get('列') or [])
        if r - 前數:
            out['缺'].append(f'丙：第 {i} 句的列裡有題目到這一句為止都沒出現的數 {sorted(map(str, r - 前數))}')
        少 = s - 全列數 - {F(1)}
        if 少 and '干擾' not in str(x.get('依據', '')):
            out['缺'].append(f'丙：第 {i} 句的數 {sorted(map(str, 少))} 整張表都沒用到（是干擾的話請在依據寫 干擾）')
    表 = '\n'.join(list(d['名']) + [L for x in d['句列'] for L in x.get('列') or []] + [d['問']])
    out['表'] = 表
    try:
        R = CS.模擬(表)
    except Exception as e:
        R = None
        out['缺'].append('甲：模擬例外 ' + repr(e)[:80])
    if R is not None:
        if not R or R[0].get('判') != '答':
            out['缺'].append('甲：表算不出來：' + str((R or [{}])[0].get('因') or (R or [{}])[0].get('說') or (R or [{}])[0])[:120])
        else:
            out['表答'] = str(R[0].get('值'))
            if _數(R[0].get('值')) != _數(d['標答']):
                out['缺'].append(f"甲：表算得 {R[0].get('值')}，標答 {d['標答']}")
            鏈 = set((int(x) for x in re.findall('行(\\d+)', ' '.join((str(c) for c in R[0].get('鏈') or [])))))
            try:
                漏 = 點名圖.判(表, 鏈)
            except Exception:
                漏 = []
            if 漏:
                out['缺'].append('乙：有列沒進推導鏈：' + '；'.join((str(x[1])[:50] for x in 漏[:3])))
    import 造表2 as Z

    def 樹(q, 金):
        try:
            v, t = Z.解(re.sub('\\s+', ' ', q).strip())
        except Exception as e:
            v, t = (None, '例外 ' + repr(e)[:50])
        if v is None:
            return {'判': '拒', '拒因': str(t).split('\n')[0][:80]}
        return {'判': '對' if _數(v) == _數(金) else '錯', '值': str(v)}
    out['樹'] = 樹(題, d['標答'])
    out['變形樹'] = [dict(樹(v['題'], v['標答']), 種=v.get('種')) for v in d.get('變形') or []]
    out['過'] = not out['缺']
    return out
if __name__ == '__main__':
    import collections
    L = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
    R = [驗(d) for d in L]
    c = collections.Counter()
    for r in R:
        c['候選列過' if r['過'] else '候選列不過'] += 1
        c['樹·' + (r.get('樹') or {}).get('判', '？')] += 1
        for v in r.get('變形樹') or []:
            c['變形·樹·' + v['判']] += 1
        print(r['題號'], r['區'], '過' if r['過'] else '不過', '| 樹', (r.get('樹') or {}).get('判'), (r.get('樹') or {}).get('拒因', ''), '|', '；'.join(r['缺'])[:200])
    print(dict(c))
    if len(sys.argv) > 2:
        json.dump(R, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
