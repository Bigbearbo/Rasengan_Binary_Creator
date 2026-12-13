# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
預設探針 = os.path.join(MOD, '分層', '使用者範例運算', '步驟通用性探針.jsonl')
標記 = {'①集合': ['〔人物集合', '〔物品集合', '〔集合', '成員帳', '並列綁定'], '②擁有': ['〔擁有〕', '框架：擁有'], '③數量單位': ['〔數量 '], '④所有格量': ['〔所有格量'], '⑤比例': ['〔比例詞〕', '比：左'], '⑥移轉事件': ['框架：移轉', '（同一事件）'], '⑦問差時點': ['〔差詞〕']}

def _同(a, b):
    try:
        from fractions import Fraction
        return Fraction(str(a).replace(',', '').replace('$', '')) == Fraction(str(b))
    except (ValueError, ZeroDivisionError):
        return str(a).strip().lower() == str(b).strip().lower()

def 做事者(r, 步們):
    全 = '\n'.join(步們)
    誰 = []
    if '拆解第 8 步' in 全:
        誰.append('拆解第8步')
    m = re.findall('概念觸發·[^：]*：([^）]+)）', 全)
    if m:
        誰.append('概念:' + '/'.join(sorted(set(m))))
    樣 = re.findall('（([^（）]{2,40}?樣板)）', 全)
    if 樣:
        誰.append('樣板:' + 樣[-1])
    路 = str(r.get('路') or '')
    if '造表' in 路 or 路 == '樹' or r.get('造表線'):
        誰.append('樹' if '造表' in 路 or 路 == '樹' else '樹(旁)')
    if '【網】' in 全:
        誰.append('網')
    return 誰 or [f'其他:{路}']

def main(a):
    if a and a[0] in ('-h', '--help'):
        print(__doc__)
        return
    檔 = a[0] if a and (not a[0].startswith('--')) else 預設探針
    開 = {}
    if '--開關' in a:
        for x in a[a.index('--開關') + 1:]:
            if x.startswith('--'):
                break
            k, _, v = x.partition('=')
            開[k] = v
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', **開})
    sys.path.insert(0, MOD)
    os.chdir(MOD)
    import 引擎
    探們 = [json.loads(l) for l in open(檔, encoding='utf-8') if l.strip()]
    出 = []
    for p in 探們:
        try:
            r = 引擎.解(p['題'])
            步們 = [str(x) for x in r.get('步驟') or []]
        except Exception as e:
            r, 步們 = ({'欄': '例外', '答': None, '拒因': type(e).__name__}, [])
        全 = '\n'.join(步們)
        標們 = p.get('標記') or 標記.get(p['步驟'], [])
        有標 = any((re.search(x, 全) for x in 標們))
        答對 = r.get('欄') == '主' and r.get('答') is not None and _同(r.get('答'), p['標答'])
        if 有標:
            判 = '套上' if 答對 else '套錯'
        else:
            判 = '沒套·別路答對' if 答對 else '沒套·失敗'
        誰 = 做事者(r, 步們)
        出.append({**p, '判': 判, '答': None if r.get('答') is None else str(r.get('答')), '欄': r.get('欄'), '做事': 誰, '拒因': str(r.get('拒因') or '')[:120], '相關步驟': [s[:200] for s in 步們 if any((re.search(x, s) for x in 標們))][:3]})
        print(f"{p['號']:>3} {p['步驟']:<6} {判:<8} 答 {出[-1]['答']}／標 {p['標答']}  {'＋'.join(誰)}  ｜{p['位置']}", flush=True)
    print('\n步驟 × 判（8 位置）：')
    表 = collections.defaultdict(collections.Counter)
    for x in 出:
        表[x['步驟']][x['判']] += 1
    步驟們 = list(dict.fromkeys((x['步驟'] for x in 出)))
    for k in 步驟們:
        print(f'  {k}：' + '，'.join((f'{j} {n}' for j, n in 表[k].most_common())))
    print('\n不通用點（同一步驟：某些位置有套上、某些位置沒套）：')
    for k in 步驟們:
        套 = [x for x in 出 if x['步驟'] == k and x['判'] == '套上']
        沒 = [x for x in 出 if x['步驟'] == k and x['判'].startswith('沒套')]
        if 套 and 沒:
            print(f"  {k}：套上 {[x['號'] for x in 套]}；沒套 " + '；'.join((f"{x['號']}（{x['位置']}，{x['判']}，{'＋'.join(x['做事'])}）" for x in 沒)))
    if '--出' in a:
        open(a[a.index('--出') + 1], 'w', encoding='utf-8').write('\n'.join((json.dumps(x, ensure_ascii=False) for x in 出)) + '\n')
if __name__ == '__main__':
    main(sys.argv[1:])
