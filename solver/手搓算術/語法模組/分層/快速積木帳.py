# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(MOD / '分層'))
帳檔 = Path(__file__).resolve().parent / '快速積木帳.jsonl'
門檻 = 5

def 組合(表文字):
    型們 = set()
    for 行 in 表文字.splitlines():
        行 = 行.split('#')[0].strip()
        m = re.match('^(?:若\\S+\\s+)?t[\\d.]+\\s+(\\w+)\\(', 行)
        if m:
            型們.add(m.group(1))
        elif 行.startswith('問 '):
            型們.add('問:' + ('不等' if re.search('最小整數|最大整數', 行) else '式' if re.search('[+\\-*/×÷]', 行[2:]) else '格'))
    return '＋'.join(sorted(型們))

def _判(表文字, 開, 接):
    import 因果模擬 as CS
    os.environ['通用求解'] = '1' if 開 else '0'
    os.environ['通用求解_接答'] = '1' if 接 else '0'
    try:
        rs = CS.模擬(表文字)
    except Exception as e:
        return ('例外', type(e).__name__)
    if not rs:
        return ('拒', '沒問')
    if len(rs) > 1:
        if all((r.get('判') == '答' for r in rs)):
            return ('答', ', '.join((str(r['值']) for r in rs)))
        壞 = next((r for r in rs if r.get('判') != '答'))
        return (壞.get('判'), 壞.get('拒因'))
    r = rs[0]
    return (r.get('判'), str(r['值']) if r.get('判') == '答' else r.get('拒因'))

def _同值(a, b):
    from fractions import Fraction as F
    try:
        return F(str(a).replace(',', '')) == F(str(b).replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return str(a).strip() == str(b).strip()

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    帳 = [json.loads(x) for x in open(a[0], encoding='utf-8')]
    標 = {}
    if '--題' in a:
        標 = {(d := json.loads(x))['號']: d.get('標') for x in open(a[a.index('--題') + 1], encoding='utf-8')}
    接 = '--接答' in a
    變 = Counter()
    例 = defaultdict(list)
    積 = defaultdict(lambda: {'對': 0, '錯': 0, '題': []})
    for d in 帳:
        e = d.get('事實表') or {}
        t = e.get('表')
        if not t:
            continue
        舊 = _判(t, False, False)
        新 = _判(t, True, 接)
        k = d['號']
        if 舊[0] == '答' and 新[0] == '答' and _同值(舊[1], 新[1]):
            種 = '同答'
        elif 舊[0] != '答' and 新[0] != '答':
            種 = '同拒'
        elif 舊[0] == '答':
            種 = '答→拒'
        elif k in 標:
            種 = '拒→答對' if _同值(新[1], 標[k]) else '拒→答錯'
        else:
            種 = '拒→答(無標)'
        if 舊[0] == '答' and 新[0] == '答' and (not _同值(舊[1], 新[1])):
            種 = '答→改答'
        變[種] += 1
        if 種 not in ('同答', '同拒') and len(例[種]) < 8:
            例[種].append({'號': k, '舊': 舊, '新': 新, '標': 標.get(k)})
        if 新[0] == '答' and k in 標:
            c = 積[組合(t)]
            if _同值(新[1], 標[k]):
                c['對'] += 1
                if len(c['題']) < 5:
                    c['題'].append(k)
            else:
                c['錯'] += 1
    print('通用求解重播：' + '、'.join((f'{k} {v}' for k, v in 變.most_common())) + f'（共 {sum(變.values())} 張表）')
    for 種, xs in 例.items():
        for x in xs:
            print(f"  [{種}] {x['號']} 舊={x['舊']} 新={x['新']} 標={x['標']}")
    if '--寫帳' in a:
        with open(帳檔, 'w', encoding='utf-8', newline='\n') as f:
            for 鍵, c in sorted(積.items(), key=lambda kv: -kv[1]['對']):
                f.write(json.dumps({'組合': 鍵, '對': c['對'], '錯': c['錯'], '候選積木': c['對'] >= 門檻 and c['錯'] == 0, '例題': c['題']}, ensure_ascii=False) + '\n')
        候 = sum((1 for c in 積.values() if c['對'] >= 門檻 and c['錯'] == 0))
        print(f'快速積木帳：{len(積)} 種事實組合，候選積木 {候} 種 → {帳檔}')
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
