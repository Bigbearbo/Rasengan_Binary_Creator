# -*- coding: utf-8 -*-
import json
import sys
import time
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for _p in (MOD, MOD / '英文階梯', HERE.parent, MOD / '資訊句', HERE, HERE / '86類'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
sys.path.insert(0, '__internal__/團隊系統')
_欄 = ('對', '錯', '拒', '程式異常', '樣板歧義')

def _歧義表() -> dict:
    p = HERE / '樣板歧義.json'
    return json.loads(p.read_text(encoding='utf-8')).get('模板') or {} if p.exists() else {}

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _同(a, b):
    try:
        return Fraction(str(a).replace(',', '')) == Fraction(str(b).replace(',', ''))
    except Exception:
        return str(a).strip() == str(b).strip()

def _異常因(r) -> str | None:
    if not isinstance(r, dict) or not r:
        return '空回覆'
    判 = r.get('判')
    if 判 == '答':
        return None if r.get('答') is not None else '判＝答卻沒有答'
    if 判 == '拒':
        return None
    return f'未知狀態 判={判!r}'

def _零():
    return {k: 0 for k in _欄}

def 量(題們, 指揮前置, 明細=None):
    類表 = defaultdict(lambda: {**_零(), '錯例': []})
    熱 = defaultdict(_零)
    歧義 = _歧義表()
    for t in 題們:
        try:
            r = 指揮前置.事實表答(t['題目'])
            異 = _異常因(r)
        except Exception as e:
            r = {'判': None, '答': None, '因': f'例外 {type(e).__name__}: {str(e)[:120]}'}
            異 = r['因']
        if 異:
            結 = '程式異常'
            r = dict(r) if isinstance(r, dict) else {}
            r['因'] = f"〔程式異常〕{異}｜{r.get('因') or ''}"
        else:
            拒 = r.get('判') == '拒'
            if t['應拒']:
                結 = '對' if 拒 else '錯'
            elif 拒:
                結 = '樣板歧義' if t['模板名'] in 歧義 else '拒'
            else:
                結 = '對' if _同(r.get('答'), t['標答']) else '錯'
        for 表, 鍵 in ((類表, t['模板名']), (熱, t['格'])):
            表[鍵][結] += 1
        if 明細 is not None and 結 != '對':
            明細.append({'結': 結, '格': t['格'], '模板名': t['模板名'], '題': t['題目'], '標答': t['標答'], '答': r.get('答'), '因': r.get('因'), '來源': r.get('來源'), '變形ID': t.get('變形ID')})
        if 結 != '對' and len(類表[t['模板名']]['錯例']) < 3:
            例 = {'結': 結, '格': t['格'], '題': t['題目'], '標答': t['標答'], '答': r.get('答'), '因': r.get('因')}
            if t.get('變形ID'):
                例['變形ID'] = t['變形ID']
                例['原題'] = t.get('原題目')
            類表[t['模板名']]['錯例'].append(例)
    總 = _零()
    for v in 類表.values():
        for k in 總:
            總[k] += v[k]
    基 = {g: dict(熱.get(g, _零())) for g in ('C0×S0', 'C0×S1', 'C1×S0')}
    return {'題數': len(題們), '總': 總, '基礎三格': 基, '類別': {k: v for k, v in 類表.items()}, '熱圖': {k: v for k, v in sorted(熱.items())}}

def 印(名, 版, 種子, 每類, out, 細=True):
    print(f"== {名}｜版號 {版} 種子 {種子} 每類 {每類} 題數 {out['題數']} 類數 {len(out['類別'])} 總 {out['總']}")
    print('基礎三格', out['基礎三格'])
    if 細:
        for k, v in out['類別'].items():
            print(f"  {k}: 對{v['對']} 錯{v['錯']} 拒{v['拒']} 程式異常{v['程式異常']}" + (f" 樣板歧義{v['樣板歧義']}" if v.get('樣板歧義') else ''))
    else:
        壞 = [(k, v) for k, v in out['類別'].items() if v['錯'] or v['程式異常']]
        零對 = [k for k, v in out['類別'].items() if v['對'] == 0]
        print(f'  有錯／異常的類 {len(壞)}：' + '；'.join((f"{k} 錯{v['錯']} 異{v['程式異常']}" for k, v in 壞)))
        print(f'  一題都沒對的類 {len(零對)}')
    print('C×S 熱圖（對/錯/拒/程式異常）')
    for k, v in out['熱圖'].items():
        print(f"  {k}: {v['對']}/{v['錯']}/{v['拒']}/{v['程式異常']}" + (f"（樣板歧義 {v['樣板歧義']}）" if v.get('樣板歧義') else ''))
    n = 0
    for k, v in out['類別'].items():
        for e in v['錯例']:
            if n < 3 and e['結'] == '錯':
                print('錯例', k, e)
                n += 1
    for k, v in out['類別'].items():
        for e in v['錯例']:
            if e['結'] == '程式異常':
                print('程式異常例', k, e)

def 新86介面():
    夾 = HERE / '86類'
    from 類別尺句型變形介面 import 類別尺句型變形介面
    return 類別尺句型變形介面(詞庫路徑=夾 / '命名槽位詞庫_正式87筆.jsonl', 樣板路徑=夾 / '命名化概念樣板庫_v2_86類_含資訊原語.jsonl', 句型庫路徑=夾 / '通用句型變形樣板庫_v7_r2_全保施事.jsonl', 引擎路徑=夾 / '命名化樣板引擎_v3_r2.py', 套用器路徑=夾 / '句型變形套用器_v3.py')

def main():
    種子 = int(_參('--種子', int(time.time()) % 1000000))
    每類 = int(_參('--每類', 10))
    組們 = [x for x in (_參('--組', '舊16,新86,新86變形') or '').split(',') if x]
    明細檔 = _參('--明細')
    明細 = {g: [] if 明細檔 else None for g in ('舊16', '新86', '新86變形')}
    import 指揮前置
    try:
        import 版本表
        版 = 版本表.版號()[0]
    except Exception:
        版 = 'v?'
    if '舊16' in 組們:
        from 類別尺引擎 import 命名化樣板引擎
        out = 量(命名化樣板引擎().生成題組(每模板組數=每類, 種子=種子), 指揮前置, 明細['舊16'])
        out = {'版號': 版, '種子': 種子, '每類': 每類, **out}
        p = HERE / f'結果_{版}.json'
        p.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
        印('舊16', 版, 種子, 每類, out)
        print('寫', p)
    新 = {}
    if '新86' in 組們 or '新86變形' in 組們:
        介面 = 新86介面()
        if '新86' in 組們:
            新['新86'] = {'每類': 每類, **量(介面.引擎.生成題組(每模板組數=每類, 種子=種子), 指揮前置, 明細['新86'])}
            印('新86（原生 S0/S1/S2）', 版, 種子, 每類, 新['新86'], 細=False)
        if '新86變形' in 組們:
            新['新86變形'] = {'每類': 2, **量(介面.生成題組(每模板組數=2, 種子=種子, 含S2複合=True), 指揮前置, 明細['新86變形'])}
            印('新86變形（句型變形 S1/S2）', 版, 種子, 2, 新['新86變形'], 細=False)
        p = HERE / f'結果_{版}_86類.json'
        p.write_text(json.dumps({'版號': 版, '種子': 種子, **新}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
        print('寫', p)
    if 明細檔:
        with open(明細檔, 'w', encoding='utf-8', newline='\n') as f:
            for g, xs in 明細.items():
                for x in xs or []:
                    f.write(json.dumps({'組': g, **x}, ensure_ascii=False, default=str) + '\n')
        print('明細', 明細檔)
if __name__ == '__main__':
    main()
