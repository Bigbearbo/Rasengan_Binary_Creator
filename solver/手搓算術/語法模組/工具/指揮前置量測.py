# -*- coding: utf-8 -*-
import collections
import importlib.util
import json
import os
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
os.chdir(MOD)
os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1'})

def _載(名, 檔):
    s = importlib.util.spec_from_file_location(名, MOD / '工具' / 檔)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def 尺題(名):
    if 名 in ('公開集', '隨機開發'):
        K = _載('Kaggle兩臂', 'Kaggle兩臂.py')
        集 = K._預設集()[1] if 名 == '公開集' else []
        return [{'號': d['號'], '文': d['題'], '標': d['標']} for d in K.建尺(名, 集)]
    跑 = _載('跑檔', '跑檔.py')
    return [{'號': t['號'], '文': t['文'], '標': t['標']} for t in 跑.讀檔(str(MOD / 名) if not os.path.isabs(名) else 名)]

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return
    import 引擎
    import 指揮前置 as 指
    跑 = _載('跑檔', '跑檔.py')
    前 = int(a[a.index('--前') + 1]) if '--前' in a else None
    出 = Path(a[a.index('--出') + 1]) if '--出' in a else MOD / '分層' / '指揮前置比對帳.jsonl'
    尺們 = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in ('--前', '--出'))]
    帳 = open(出, 'w', encoding='utf-8')
    for 尺 in 尺們:
        題們 = 尺題(尺)[:前] if 前 else 尺題(尺)
        判計, 比計, 類計, 例 = (collections.Counter(), collections.Counter(), collections.Counter(), {})
        路計 = collections.Counter()
        for t in 題們:
            事 = 指.事實表答(t['文'])
            try:
                路 = 引擎.解(t['文'])
            except Exception as e:
                路 = {'欄': '例外', '拒因': type(e).__name__}
            標 = t['標']
            if 事['判'] == '答':
                判 = '答' if 標 is None else '對' if 跑._同(事['答'], 標) else '錯'
            else:
                判 = '拒'
                類計[事['類']] += 1
                例.setdefault(事['類'], (t['號'], 事['因'][:90]))
            判計[判] += 1
            if 判 in ('對', '錯', '答'):
                路計[f"{(指.末路[0] if 指.末路 else '前段')}·{判}"] += 1
            比 = 指.比對(事, 路)
            比計[比] += 1
            例.setdefault(判, (t['號'], f"答 {事['答']}／標 {標}｜{(事['表'].splitlines()[-1] if 事['表'] else '')}"))
            例.setdefault(比, (t['號'], f"事實表 {事['答']}／路線 {(路.get('答') if 路.get('欄') == '主' else '拒')}"))
            帳.write(json.dumps({'號': t['號'], '尺': 尺, '事實表': {'判': 判, '答': None if 事['答'] is None else str(事['答']), '類': 事['類'], '因': 事['因'][:200], '表': 事['表']}, '路線': {'欄': 路.get('欄'), '答': None if 路.get('答') is None else str(路.get('答'))}, '比對': 比, '警告': 比 == '答案不同'}, ensure_ascii=False) + '\n')
        總 = len(題們)
        雙 = 比計['同答'] + 比計['答案不同']
        print(f"【{尺}】{總} 題｜事實表 對 {判計['對']}／錯 {判計['錯']}／拒 {判計['拒']}" + (f"／答(無標) {判計['答']}" if 判計['答'] else '') + f'｜同步率 {指.同步率(比計)}｜雙方有答 {雙}/{總}')
        print('  路（#483）：' + '、'.join((f'{k} {v}' for k, v in sorted(路計.items()))))
        print('  比對：' + '、'.join((f'{k} {比計[k]}' for k in ('同答', '答案不同', '只事實表答', '只路線答', '都拒'))))
        print('  拒類：' + '、'.join((f'{k} {v}' for k, v in 類計.most_common())))
        for k in ('對', '錯', '同答', '答案不同', '只事實表答', '只路線答', '漏讀', '關係讀錯', '表對但解不出'):
            if k in 例:
                print(f'    例·{k}：{例[k][0]} {例[k][1]}')
    帳.close()
    print(f'帳：{出}')
if __name__ == '__main__':
    main(sys.argv[1:])
