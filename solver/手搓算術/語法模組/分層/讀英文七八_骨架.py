# -*- coding: utf-8 -*-
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
骨表 = [('雙所求', '\\b(?:how (?:many|much)|what)\\b[^?]*?,? and (?:how (?:many|much)|what)\\b'), ('差 more…than', '\\bhow (?:many|much) (?:more|fewer|less)\\b|\\bhow much (?:longer|shorter|taller|older|younger|bigger|heavier|faster|cheaper|higher)\\b|\\bdifference\\b'), ('剩 left／remain', '\\b(?:left|remain(?:s|ing|ed)?|still (?:have|has|need|needs))\\b'), ('時長 how long／how many 時', '\\bhow long\\b|\\bhow much time\\b|\\bhow many (?:seconds|minutes|hours|days|weeks|months|years)\\b'), ('百分／分數', '%|\\bpercent(?:age)?\\b|\\bwhat fraction\\b|\\bwhat portion\\b'), ('平均', '\\baverage\\b|\\bmean\\b'), ('需要 need／have to', '\\bneed(?:s|ed)? to\\b|\\bhave to\\b|\\bhas to\\b|\\bmust\\b|\\bneed\\b|\\bneeds\\b'), ('錢 cost／pay／money', '\\bhow much (?:money|cash)\\b|\\bhow many dollars\\b|\\b(?:cost|costs|pay|paid|spend|spent|earn|earned|make|made|save|charge|worth|price|profit|income|revenue)\\b|\\$'), ('每 each／per', '\\b(?:each|per|every)\\b'), ('合計 total／in all', '\\b(?:total|in all|altogether|combined|together|in total)\\b'), ('倍／比', '\\b(?:times|twice|half|ratio)\\b'), ('how many X 一般', '\\bhow many\\b'), ('how much X 一般', '\\bhow much\\b'), ('what is／find …', '\\b(?:what|find|calculate|determine|compute)\\b')]

def 問句(q):
    句 = re.split('(?<=[.?!])\\s+(?=[A-Z\\"\'])', q.strip())
    問 = 句[-1]
    for t in reversed(句):
        if '?' in t:
            問 = t
            break
    return (問, ' '.join((x for x in 句 if x is not 問)))

def 骨架(問):
    import 所求
    條, 主 = 所求.拆條件(問)
    for 名, pat in 骨表:
        if re.search('(?i)' + pat, 主):
            return (名, 主)
    return ('其他（無 how／what）', 主)

def 讀得出(問, 身):
    try:
        import 所求
        r = 所求.解析(問, 身)
        return r.單位 is not None or r.時未定
    except Exception:
        return None

def 補丟失(題們, 快取檔):
    快 = {}
    if Path(快取檔).exists():
        快 = {d['題號']: d for d in map(json.loads, open(快取檔, encoding='utf-8'))}
    缺 = [d for d in 題們 if d['題號'] not in 快]
    if 缺:
        import 服務量測 as 服
        from 引擎服務 import 呼叫
        檔 = 服.釘連線(服.連線檔())
        with open(快取檔, 'a', encoding='utf-8') as f:
            for d in 缺:
                try:
                    r = 呼叫(檔, '/er', {'question': d['題']})['result']['r']
                except Exception as e:
                    print(f"/er 失敗（停手）{d['題號']}：{e}", flush=True)
                    break
                過 = r.get('過程') or []
                e = {'題號': d['題號'], '丟失': sum((1 for x in 過 if '【丟失】' in x)), 'er拒因': r.get('拒因'), '丟句': [x for x in 過 if '【丟失】' in x][:3]}
                快[d['題號']] = e
                f.write(json.dumps(e, ensure_ascii=False) + '\n')
                f.flush()
    for d in 題們:
        e = 快.get(d['題號']) or {}
        d['_丟'] = e.get('丟失')

def main():
    a = sys.argv
    檔們 = [x for i, x in enumerate(a[1:], 1) if not x.startswith('--') and x.endswith('.jsonl') and (a[i - 1] != '--er')]
    例數 = int(sys.argv[sys.argv.index('--例') + 1]) if '--例' in sys.argv else 3
    只群 = sys.argv[sys.argv.index('--群') + 1] if '--群' in sys.argv else None
    題們 = []
    for 檔 in 檔們:
        for d in map(json.loads, open(檔, encoding='utf-8')):
            if d['判'] == '拒' and (d.get('拒因') or '').startswith('問句讀不出所求'):
                題們.append(d)
    if '--er' in sys.argv:
        補丟失(題們, sys.argv[sys.argv.index('--er') + 1])
        if '--只淨' in sys.argv:
            題們 = [d for d in 題們 if d.get('_丟') == 0]
    群 = defaultdict(list)
    for d in 題們:
        問, 身 = 問句(d['題'])
        名, 主 = 骨架(問)
        d['_問'], d['_讀'] = (主, 讀得出(問, 身))
        群[名].append(d)
    print(f'問句讀不出所求 共 {len(題們)} 題（' + '、'.join((f'{k} {v}' for k, v in Counter((d['尺'] for d in 題們)).items())) + '）')
    for 名, L in sorted(群.items(), key=lambda kv: -len(kv[1])):
        if 只群 and 只群 not in 名:
            continue
        讀 = sum((1 for d in L if d['_讀']))
        淨 = sum((1 for d in L if d.get('_丟') == 0))
        print(f'\n## {名}：{len(L)} 題（所求層讀得出 {讀}；題身全讀 {淨}；' + '、'.join((f'{k} {v}' for k, v in Counter((d['尺'] for d in L)).items())) + '）')
        for d in L[:例數]:
            print(f"   {d['尺']} {d['題號']} 標={d['標']} 讀={('Y' if d['_讀'] else 'n')} 丟={d.get('_丟')}｜{d['_問'][:150]}")
if __name__ == '__main__':
    main()
