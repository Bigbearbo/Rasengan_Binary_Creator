# -*- coding: utf-8 -*-
import importlib
import inspect
import json
import sys
層名 = ['買賣層', '行程層', '產出層', '比例層', '容器層', '守恆層', '分類層']

def 收集():
    out = []
    for 名 in 層名:
        m = importlib.import_module(f'{__package__}.{名}')
        概念們 = [(n, f) for n, f in vars(m).items() if callable(f) and getattr(f, '概念名', None) and getattr(getattr(f, '原', None), '__module__', '').endswith(名)]
        seen = set()
        列 = []
        for n, f in 概念們:
            if f.概念名 in seen:
                continue
            seen.add(f.概念名)
            列.append({'概念': f.概念名, '函式': n})
        詞 = {k: v for k, v in vars(m).items() if k.endswith('詞') and isinstance(v, dict)}
        out.append({'層': 名, '說明': (m.__doc__ or '').strip().splitlines()[0], '概念': 列, '詞': 詞, '例子': getattr(m, '例子', [])})
    return out
if __name__ == '__main__':
    t = 收集()
    if sys.argv[1:] == ['json']:
        print(json.dumps(t, ensure_ascii=False, indent=1))
    else:
        for L in t:
            print(f"## {L['層']}｜{L['說明']}")
            print('概念：' + '、'.join((c['概念'] for c in L['概念'])))
            for k, v in L['詞'].items():
                print(f'{k}：' + '、'.join((f'{a}＝{b}' for a, b in v.items())))
            if L['例子']:
                print('例子：' + '；'.join(L['例子']))
            print()
        from . import 概念庫 as 庫
        print('## 概念庫（一個概念一筆；說法掛在概念上）')
        for 名, r in 庫.庫.items():
            標 = ''.join((f'｜{k}＝{v}' for k, v in r['標記'].items()))
            print(f"- {名}（{r['層']}／{r['上位']}{標}）：" + '、'.join(r['說法']['en']) + ('｜' + '、'.join(r['說法']['zh']) if r['說法']['zh'] else ''))
        多 = sorted({w for (l, w), cs in 庫._詞.items() if len(cs) > 1})
        print('一個詞連到不只一個概念的：' + '、'.join((f"{w}→{'／'.join((c['概念'] for c in 庫.查(w)))}" for w in 多)))
