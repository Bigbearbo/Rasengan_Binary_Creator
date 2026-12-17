# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(MOD / '工具'))
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/實驗047')
os.chdir(MOD)
os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1'})
import importlib.util

def _載(名, 檔):
    s = importlib.util.spec_from_file_location(名, MOD / '工具' / 檔)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
帳檔 = Path('__internal__/m64帳.jsonl')
尺們 = ('公開集', '隨機開發')
系統提示 = 'You are a careful teacher who writes "fact tables" (事實表) for math word problems. A fact table is a small line-based program that a deterministic causal simulator executes. You output ONLY the table: no answer, no arithmetic result, no explanation, no markdown fence.\n\nHard rules\n- Never compute the final answer yourself and never write a derived value that the problem does not state. Unknown quantities are written as `?` or as expressions the simulator solves (e.g. `x * 3`, `9 * k1`).\n- Common-sense constants become explicit known-quantity lines, e.g. `量 k1 = 12 ; 常識：1 dozen = 12`, `量 f1 = 4 ; 常識：cow legs`.\n- Each sentence of the problem becomes one or more fact lines in order (sentence order = time order). Every number in the problem should be used.\n- The last line is exactly one question line starting with `問 ` (two questions allowed only if the problem asks for two things).\n\nLanguage (四公理 + helpers)\n名 人1 = Tom ; 人                        name a person/entity (代號 = original word ; tags)\n名 物1 = apple ; 可數 不可分              name an item (tags: 可數 不可數 可分 不可分; 錢: `名 錢 = dollar ; 可分 起始0`)\n名 處1 = garden ; 位置                    a place\n量 x1 = 12 ; 註                          named quantity (known value) ; unknown: `量 x2 = ?`\nt0 量(人1, 物1, x1)                       holding: 人1.物1@t0 = x1 (x1 may be a literal like 12 or an expression)\nt1 移轉(人1 -> 人2, 物1, 5)               transfer; `外` = outside the story: `移轉(外 -> 人1, 物1, 3)`, `移轉(人1 -> 外, 物1, 3)`\nt1 移動(處1 -> 處2, 物1, 4)               move between places\nt1 比較(A, B, 物1, 差 N)                  A - B = N  (N may be negative)\nt1 比較(A, B, 物1, 倍 k)                  A = B * k  (k may be a fraction like 1/2 or a name)\nt0 加總(整, 部1, 部2, …)                  整 = 部1 + 部2 + …\nt1 經過(Δ, 年齡)                          every entity with that attribute gets +Δ (age problems; one time point per offset)\nt1 重複(n, 移轉(外 -> 人1, 物1, x))        n repeated equal transfers (rates)\nt1 取分(甲 -> 乙, 物1, 1/4)               take a fraction of the previous-step stock\nt0 率(總, 底, 物1, 每份值)                 總 = 底 * 每份值 (e.g. per minute)\nt0 積(總, 甲, 乙, 物1)                     總 = 甲 * 乙 (area = side * side)\nt0 整除(總, 每份, 商, 餘)                  總 = 每份*商 + 餘, 商 an integer\n問 人1.物1@t1                            question: cell expression, may use + - * / and parentheses\n問 最小整數 n : n * x2 >= x1             ceiling-type question (最大整數 with <=)\nCells are `entity.item@time`, e.g. `人1.物1@t1`. A comparison/total line sits at the time it holds; stock persists across time points. Use a `背 text` line for irrelevant background numbers.\n\nExample 1 (problem: Emma started with 12 dollars. Her brother held three times the amount she had. What was their combined total?)\n名 人集合A = emma ; 人\n名 人集合B = emma的brother ; 人\n名 物1 = dollar ; 可分 起始0\n量 s1 = ?\nt0 量(人集合A, 物1, 12)\nt0 比較(人集合B.物1@t0, 人集合A.物1@t0, 物1, 倍 3)\nt0 加總(s1, 人集合A.物1@t0, 人集合B.物1@t0)\n問 s1\n\nExample 2 (problem: Lucy possessed 8 more apples than Jack. Given that Jack had 15, how many did Lucy own?)\n名 人集合A = Jack ; 人\n名 人集合B = Lucy ; 人\n名 物1 = apple ; 可數 不可分\nt0 比較(人集合A, 人集合B, 物1, 差 -8)\nt0 量(人集合A, 物1, 15)\n問 人集合B.物1\n\nExample 3 (problem: David had 50 dollars and spent 12. How much does he have left?)\n名 人集合A = david ; 人\n名 物1 = dollar ; 可分 起始0\nt0 量(人集合A, 物1, 50)\nt1 移轉(人集合A -> 外, 物1, 12)\n問 人集合A.物1@t1\n'
群規則 = [('E 整題模板(比例鏈/調價/線性)', '\\b(discount|% off|tax|depreciat|value|per year|a year|sale price|percent more|percent less)\\b|%.*%'), ('F 工具配方(平均/周長/面積/工作率)', '\\b(average|mean|perimeter|area|rectang|square|workers?|pipe|fill(s|ed)? a tank|work rate|hours to)\\b'), ('I 列舉合計/並列', '\\b(legs|wheels|altogether)\\b.*\\d+ \\w+, \\d+|\\d+ \\w+, \\d+ \\w+,? and \\d+'), ('C 分數/百分比/占比', '\\b(half|third|fourth|fifth|sixth|seventh|eighth|quarter|\\d+/\\d+|fraction|percent|%|-sevenths|-ninths)\\b|\\bthree-|two-thirds'), ('D 率/單價/時間帳', '\\b(each|per|every|hours?|minutes?|a day|per day|per week|rate|price|cost)\\b'), ('A1 剩餘問句殼', '\\b(left|remain\\w*|still need|leftover)\\b'), ('B 比較句(倍數/差)', '\\b(more than|less than|fewer than|times|twice|double|triple|as many as|half as|older|younger|taller|heavier)\\b'), ('G 事件句(被動/who子句/多事件)', '\\b(who|were|was|gave|received|sold|bought|ate|lost|found)\\b'), ('H 長題多步混合', '\\b(change|tip|total cost|how many .* (can|will)|enough|need)\\b')]

def 判群(文):
    f = 文.lower()
    for 名, p in 群規則:
        if re.search(p, f):
            return 名
    return 'A2 其他問句殼'

def 要拒的題():
    拒 = set()
    for l in 帳檔.open(encoding='utf-8'):
        d = json.loads(l)
        if d['尺'] in 尺們 and d['事實表']['判'] == '拒':
            拒.add((d['尺'], d['號']))
    return 拒

def 提問(文):
    return 'Problem:\n' + 文.strip() + '\n\nWrite the fact table now (only the table lines, ending with the 問 line). Do not state or compute the final answer.'

def 清表(t):
    t = t.strip()
    t = re.sub('^```\\w*\\n?|\\n?```$', '', t).strip()
    return '\n'.join((l.rstrip() for l in t.splitlines() if l.strip()))

def main(a):
    前 = int(a[a.index('--前') + 1]) if '--前' in a else None
    模型 = a[a.index('--模型') + 1] if '--模型' in a else 'claude-sonnet-5-5'
    出 = Path(a[a.index('--出') + 1]) if '--出' in a else MOD / '分層' / '老師事實表_1217.jsonl'
    預算 = float(a[a.index('--預算') + 1]) if '--預算' in a else 40.0
    續 = '--續' in a
    輪上限 = int(a[a.index('--輪') + 1]) if '--輪' in a else 3
    import 呼叫
    import 免費AI池 as P
    if 模型 not in 呼叫.PRICE and 模型 in P.PRICE:
        呼叫.PRICE[模型] = P.PRICE[模型]
    import 指揮前置 as 指
    跑 = _載('跑檔', '跑檔.py')
    量 = _載('指揮前置量測', '指揮前置量測.py')
    拒集 = 要拒的題()
    題們 = []
    for 尺 in 尺們:
        for t in 量.尺題(尺):
            if (尺, t['號']) in 拒集 and t['標'] is not None:
                題們.append({**t, '尺': 尺})
    題們.sort(key=lambda t: (t['尺'], str(t['號'])))
    if 前:
        甲 = [t for t in 題們 if t['尺'] == 尺們[0]]
        乙 = [t for t in 題們 if t['尺'] == 尺們[1]]
        題們 = [x for p in zip(甲, 乙) for x in p][:前]
    已 = set()
    if 續 and 出.exists():
        for l in 出.open(encoding='utf-8'):
            d = json.loads(l)
            已.add((d['尺'], d['號']))
    題們 = [t for t in 題們 if (t['尺'], t['號']) not in 已]
    print(f'待送 {len(題們)} 題（事實表拒＋有標答）', flush=True)
    鎖 = threading.Lock()
    累 = {'usd': 0.0, 'n': 0, '停': False}
    f = open(出, 'a' if 續 else 'w', encoding='utf-8')

    def 做(t):
        if 累['停']:
            return
        r = {'號': t['號'], '尺': t['尺'], '題': t['文'], '標答': str(t['標']), '群': 判群(t['文']), '模型': 模型}
        提 = 提問(t['文'])
        總錢 = 0.0
        for 輪 in range(1, 輪上限 + 1):
            try:
                文, i, o, usd, 停 = 呼叫.anthropic(模型, 系統提示, 提, max_tokens=3000, effort='low' if 輪 == 1 else 'medium')
            except Exception as e:
                r.update({'表': r.get('表', ''), '驗收結果': '呼叫失敗', '因': f'{type(e).__name__}: {str(e)[:150]}', '輪數': 輪})
                break
            總錢 += usd
            表 = 清表(文)
            r.update({'表': 表, '輪數': 輪})
            try:
                結 = 指._模擬(表)
            except Exception as e:
                結 = {'判': '例外', '拒因': f'{type(e).__name__}: {e}'}
            if 結.get('判') == '答':
                if 跑._同(str(結.get('值')), t['標']):
                    r.update({'驗收結果': '算對', '算出': str(結.get('值')), '因': ''})
                    break
                r.update({'驗收結果': '值不同', '算出': str(結.get('值')), '因': f"算出 {結.get('值')}／標 {t['標']}"})
                回饋 = f"The simulator computed {結.get('值')} from your table, which does not match the reference result. Re-read the problem and fix the table (relation direction, missing or extra quantity, time point, common-sense constant)."
            else:
                因 = str(結.get('拒因') or 結.get('判'))
                類 = '解析失敗' if 結.get('判') == '例外' else '矛盾或未定'
                r.update({'驗收結果': 類, '因': 因[:200]})
                回饋 = f'The simulator could not use your table: {因[:300]}. Fix it so every unknown is determined by the facts and the syntax follows the language spec.'
            提 = 提問(t['文']) + '\n\nYour previous table:\n' + 表 + '\n\n' + 回饋 + ' Output the corrected table only.'
        r['花費'] = round(總錢, 5)
        with 鎖:
            累['usd'] += r.get('花費', 0)
            累['n'] += 1
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
            f.flush()
            if 累['usd'] >= 預算:
                累['停'] = True
    with ThreadPoolExecutor(int(a[a.index('--緒') + 1]) if '--緒' in a else 4) as ex:
        list(ex.map(做, 題們))
    f.close()
    統計(出)

def 統計(出):
    rs = [json.loads(l) for l in Path(出).open(encoding='utf-8')]
    n = len(rs)
    對 = sum((r['驗收結果'] == '算對' for r in rs))
    解 = sum((r['驗收結果'] in ('算對', '值不同', '矛盾或未定') for r in rs))
    錢 = sum((r.get('花費', 0) for r in rs))
    print(f'送 {n}｜表可解析/模擬有結果 {解}｜算對 {對}（{對 / max(n, 1):.1%}）｜花費 ${錢:.3f}')
    print('驗收結果：', dict(collections.Counter((r['驗收結果'] for r in rs))))
    g = collections.defaultdict(lambda: [0, 0])
    for r in rs:
        g[r['群']][0] += 1
        g[r['群']][1] += r['驗收結果'] == '算對'
    for k, (a, b) in sorted(g.items()):
        print(f'  {k}：送 {a} 算對 {b}')
    因 = collections.Counter((re.sub('\\d+', 'N', r['因'])[:60] for r in rs if r['驗收結果'] not in ('算對',)))
    print('錯因前五：', 因.most_common(5))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--只統計':
        統計(sys.argv[2])
    else:
        main(sys.argv[1:])
