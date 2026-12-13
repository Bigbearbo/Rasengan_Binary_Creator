# -*- coding: utf-8 -*-
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
INFO = HERE.parent / '資訊句'
items = json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))
W = json.loads((HERE / '結果_W109.json').read_text(encoding='utf-8'))
K = json.loads((HERE / '結果_構式.json').read_text(encoding='utf-8'))
g1 = json.loads((INFO / '填表讀題' / 'result_G1影子_改寫.json').read_text(encoding='utf-8'))['逐題']

def g1判(x):
    if x['型'] == '原':
        return '對'
    k, i = x['id'].split('#r')
    return g1[k]['改寫'][int(i) - 1]['判']

def 判同(v, g):
    try:
        return Fraction(str(v)) == Fraction(str(g))
    except Exception:
        return False
路徑 = {'G1影子 A49–A67': lambda x: (g1判(x), None), 'W109 規則先答（證書過才答＝主線現行）': lambda x: (W[x['id']]['判_證書過才答'], W[x['id']]['value'] if W[x['id']]['通過'] else None), 'W109 不看證書（只看計畫值）': lambda x: (W[x['id']]['判_不看證書'], W[x['id']]['value']), '#348 構式讀題 純程式 門檻0.7': lambda x: (K['門檻0.7']['逐題'][x['id']]['判'], K['門檻0.7']['逐題'][x['id']]['值或理由']), '#348 構式讀題 純程式 門檻0.6': lambda x: (K['門檻0.6']['逐題'][x['id']]['判'], K['門檻0.6']['逐題'][x['id']]['值或理由'])}
表, 逐題 = ({}, {x['id']: {'型': x['型'], '標答': x['標答']} for x in items})
orig = {x['id']: x for x in items if x['型'] == '原'}
for nm, f in 路徑.items():
    c = {'原': Counter(), '改': Counter()}
    stored_diff = []
    for x in items:
        j, v = f(x)
        c[x['型']][j] += 1
        逐題[x['id']][nm] = j
        if x.get('修正') and v is not None and (j != '拒') and 判同(v, x['存檔標答']):
            stored_diff.append(x['id'])
        if x.get('修正') and j == '對':
            stored_diff.append(x['id'] + '（對修正值）')
    keep = Counter()
    for x in items:
        if x['型'] == '改' and 逐題[x['原']][nm] == '對':
            keep[逐題[x['id']][nm]] += 1
    表[nm] = {'原題 對/錯/拒': [c['原']['對'], c['原']['錯'], c['原']['拒']], '改寫 對/錯/拒': [c['改']['對'], c['改']['錯'], c['改']['拒']], '原題對→改寫 仍對/變錯/變拒': [keep['對'], keep['錯'], keep['拒']], '原題對→改寫仍對比例': round(keep['對'] / max(sum(keep.values()), 1), 3) if keep else None, '答對但與存檔標答不同（修正題）': stored_diff}

def 聯集(x, names):
    js = [逐題[x['id']][n] for n in names]
    if '錯' in js:
        return '錯'
    return '對' if '對' in js else '拒'
for nm, names in {'聯集 G1＋W109證書': ['G1影子 A49–A67', 'W109 規則先答（證書過才答＝主線現行）'], '聯集 G1＋W109不看證書＋構式0.7': ['G1影子 A49–A67', 'W109 不看證書（只看計畫值）', '#348 構式讀題 純程式 門檻0.7']}.items():
    c = {'原': Counter(), '改': Counter()}
    for x in items:
        c[x['型']][聯集(x, names)] += 1
    表[nm] = {'原題 對/錯/拒': [c['原']['對'], c['原']['錯'], c['原']['拒']], '改寫 對/錯/拒': [c['改']['對'], c['改']['錯'], c['改']['拒']]}
句層 = {}
for th in ('門檻0.7', '門檻0.6'):
    E = K[th]['逐題']
    for typ in ('原', '改'):
        X = [x['id'] for x in items if x['型'] == typ]
        句層[f'{th}｜{typ}'] = {'原子句': sum((E[i]['原子句'] for i in X)), '讀出': sum((E[i]['讀出'] for i in X)), '讀出率': round(sum((E[i]['讀出'] for i in X)) / max(sum((E[i]['原子句'] for i in X)), 1), 3), '整題缺口0': sum((E[i]['缺口'] == 0 for i in X)), '缺口1': sum((E[i]['缺口'] == 1 for i in X)), '問句讀出': sum((E[i]['ask'] is not None for i in X))}
W證書 = Counter(((x['型'], W[x['id']]['證書']) for x in items))
out = {'作者': 'Claude子代理-程式讀題整合研究', '日期': '2026-11-28', '考卷': {'原題': len(orig), '改寫': sum((x['型'] == '改' for x in items)), '標答品質': '改寫標答＝NIM 模型寫的算式本機重算；視窗Gemini 09:10 抽查 4 筆錯（已修正：train-2030 r1=21/2、r2=7；train-4925 r2=70；train-439 r1=56）、train-1153 兩筆題意不成立（已排除）。其餘未逐題人工核，錯／對的數字有標答誤差風險；拒答數不受影響。', '原題值': 'G1 影子判對的值（含 155 題的改數版 -vN）'}, '共同考卷': 表, '構式句子層': 句層, 'W109證書分布': {f'{a}｜{b}': n for (a, b), n in W證書.items()}, '逐題': 逐題}
rn = HERE / 'result_人名表統一.json'
if rn.exists():
    r = json.loads(rn.read_text(encoding='utf-8'))
    out['低風險合併試驗_人名表統一'] = {'現行': r['現行'], '人名統一開': r['人名統一開'], '1577判變': r['變化']['1577 判變'], '判斷': '不合併：句子讀出 +48，但 1577 整題 救1 壞1 多錯1（淨 −1），考卷整題 0 變化'}
out['主線改檔'] = '無（只交研究程式與報告）'
(HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k: v for k, v in out.items() if k != '逐題'}, ensure_ascii=False, indent=1))
