# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
from pathlib import Path
這裡 = Path(__file__).resolve().parent
sys.path.insert(0, str(這裡.parent))
import 取題
import 能力階梯 as LA
import 螺旋宣告 as D
考檔 = 這裡 / '前瞻考.jsonl'

def 實際階(題號):
    return LA.分階(取題.取(題號)['卡'])[0]

def 候選們(推薦句):
    s = str(推薦句 or '')
    if s.startswith('(疑'):
        m = re.search('候選 (.*)\\)\\s*$', s)
        return m.group(1).split() if m else []
    if s.startswith('(答'):
        t = s.split()
        return t[2:3]
    return []

def 塊名(實際塊, 宣告們):
    s = str(實際塊 or '')
    名們 = sorted((d['名'] for d in 宣告們 if d['名'] in s), key=len, reverse=True)
    return 名們[0] if 名們 else None
_推時快取 = {}

def 推時宣告(commit):
    if not commit or not re.fullmatch('[0-9a-f]{6,40}', str(commit)):
        return None
    if commit not in _推時快取:
        import subprocess

        def 讀(p):
            x = subprocess.run(['git', '-C', str(這裡), 'show', f'{commit}:./{p}'], capture_output=True)
            return json.loads(x.stdout.decode('utf-8')) if x.returncode == 0 else None
        j = 讀('../螺旋宣告.json')
        if j is None:
            _推時快取[commit] = None
        else:
            宣 = list(j['宣告'])
            ls = subprocess.run(['git', '-C', str(這裡.parent), 'ls-tree', '--name-only', commit, '宣告/'], capture_output=True)
            for 名 in ls.stdout.decode('utf-8').split():
                v = 讀('../' + 名)
                宣 += [c for c in (v if isinstance(v, list) else [v]) if isinstance(c, dict)]
            _推時快取[commit] = 宣
    return _推時快取[commit]

def 判一列(r, 宣告們=None):
    宣告們 = 宣告們 if 宣告們 is not None else D.產生()['宣告']
    宣 = {d['名']: d for d in 宣告們}
    候 = 候選們(r.get('推薦'))
    實 = 實際階(r['題號'])
    塊 = 塊名(r.get('實際塊'), 宣告們)
    判 = '同' if 塊 and 塊 in 候 else '近' if r.get('h') == 實 else '錯'
    推時 = 推時宣告(r.get('commit')) or 宣告們
    污 = [c for c in 候 if r['題號'] in D.來源洞們(c, 推時)]
    宣階 = (宣.get(塊) or {}).get('階')
    參考 = r.get('登記階', r.get('實際階') if r.get('實際階裁判') is None else None)
    不一致 = [f'{k} {v}≠照卡 {實}' for k, v in (('登記階', 參考), ('宣告階', 宣階)) if isinstance(v, int) and v != 實 and (not (k == '宣告階' and 實 in ((宣.get(塊) or {}).get('混階') or [])))]
    救前 = 救在推前(r)
    if 救前:
        污 = 污 + [f'推之前已救（{救前}）']
    import os
    判版 = (os.environ.get('鎖版跑') or '')[:8] or '沒鎖版（工作區）'
    return dict(實際塊名=塊, 實際階=實, 實際階裁判=f'能力階梯.分階(卡) {LA.裁判版}', 判版=判版, 登記階=參考, 宣告階=宣階, 判=判, 污染=污, 階不一致=不一致)

def 救在推前(r):
    救, 推 = (str(r.get('救於') or ''), str(r.get('commit') or ''))
    if not (re.fullmatch('[0-9a-f]{6,40}', 救) and re.fullmatch('[0-9a-f]{6,40}', 推)):
        return None
    import subprocess
    x = subprocess.run(['git', '-C', str(這裡), 'merge-base', '--is-ancestor', 救, 推], capture_output=True)
    return 救 if x.returncode == 0 else None

def 讀():
    return [json.loads(l) for l in 考檔.read_text(encoding='utf-8').splitlines() if l.strip()]

def cmd_判(a):
    宣告們 = D.產生()['宣告']
    列們 = 讀()
    計, 污計, 見 = (collections.Counter(), collections.Counter(), set())
    只 = a[a.index('--只') + 1] if '--只' in a else None
    for r in 列們:
        if not r.get('實際塊'):
            continue
        if 只 and 只 not in str(r.get('記錄者', '')) + str(r.get('狀態', '')):
            continue
        j = 判一列(r, 宣告們)
        舊判 = r.get('判')
        if '--寫回' in a:
            if 舊判 and (not str(舊判).startswith(j['判'])):
                r['判_舊'] = 舊判
            r.update(j)
        if r['題號'] not in 見:
            見.add(r['題號'])
            (污計 if j['污染'] else 計)['半前瞻' if '半前瞻' in r.get('狀態', '') else '前瞻', j['判']] += 1
        print(r['題號'], j['實際塊名'], f"推h{r.get('h')} 照卡{j['實際階']}", j['判'], '污染' + str(j['污染']) if j['污染'] else '', '；'.join(j['階不一致']), f'（舊判：{舊判}）' if 舊判 else '')
    未 = sum((1 for r in 列們 if not r.get('實際塊')))
    print('乾淨：', dict(計), '｜污染另計：', dict(污計), f'｜未救（還沒判）{未} 列')
    if '--寫回' in a:
        考檔.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in 列們)), encoding='utf-8')
        print('已寫回', 考檔)

def cmd_填(a):
    題, 塊 = (a[0], a[1])
    列們 = 讀()
    for r in 列們:
        if r['題號'] == 題 and (not r.get('實際塊')):
            r['實際塊'] = 塊
            if len(a) > 2 and a[2].isdigit():
                r['登記階'] = int(a[2])
            if '--救於' in a:
                r['救於'] = a[a.index('--救於') + 1]
    考檔.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in 列們)), encoding='utf-8')
    print('已填', 題, 塊, '→ 再跑 判 --寫回')
if __name__ == '__main__':
    sys.path.insert(0, '__internal__/團隊系統')
    import 鎖版跑 as _鎖版跑
    _鎖版跑.自動鎖(__file__)
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    {'判': cmd_判, '填': cmd_填}.get(a[0] if a else '', lambda _: print(__doc__))(a[1:])
