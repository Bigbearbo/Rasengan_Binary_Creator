# -*- coding: utf-8 -*-
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
_判的 = ('對', '錯', '不會')

def 讀題(檔: str) -> list:
    出 = []
    for i, 行 in enumerate(Path(檔).read_text(encoding='utf-8-sig').splitlines()):
        格 = [x.strip() for x in 行.split('|', 2)]
        if len(格) == 3 and all(格) and (not 行.startswith('#')):
            出.append((f'{Path(檔).stem}#{i + 1}', *格))
    return 出

def 判(標: str, r: dict) -> str:
    from 工具.對答案 import 同
    if 標 in ('拒', '不答'):
        return '錯' if r.get('答') is not None else '對' if r.get('態') == '拒答' else '不會'
    return ('對' if 同(str(r['答']), 標) else '錯') if r.get('答') is not None else '不會'

def 卡哪種(r: dict) -> str:
    話 = str(r.get('卡在哪') or '')
    if r.get('答') is not None or r.get('態') == '拒答':
        return ''
    return next((種 for 字, 種 in (('出錯', '當掉'), ('問句還讀不懂', '問句沒看懂'), ('這種問法', '問句沒看懂'), ('還讀不懂', '有一句沒看懂'), ('檢查沒過', '算出來又擋下'), ('讀懂了', '都看懂了，不會算')) if 字 in 話), '說不出卡在哪')

def 考一題(題號: str, 概念: str, 標: str, 題: str, 封了: bool) -> dict:
    import 指揮
    try:
        r = 指揮.解一題(題)
    except Exception as e:
        r = {'答': None, '態': '不會', '卡在哪': f'程式出錯了：{type(e).__name__}'}
    果 = {'號': 題號, '概念': 概念, '封': 封了, '判': 判(標, r), '賴': 標 not in ('拒', '不答') and r.get('態') == '拒答', '卡類': 卡哪種(r)}
    if not 封了:
        果.update(標=標, 答=None if r.get('答') is None else str(r['答']), 題=題, 卡=r.get('缺什麼') or r.get('卡在哪') or '')
    return 果

def _收(檔們: list) -> list:
    果們 = [json.loads(行) for f in 檔們 for 行 in Path(f).read_text(encoding='utf-8').splitlines() if 行.strip()]
    return [{**x, '判': '對' if x['判'] == '會' else x['判']} for x in 果們]

def 考(檔們: list, 封: list, 存: str='', 份: str='0/1') -> list:
    果們 = _收([f for f in 檔們 if f.endswith('.jsonl')])
    k, n = map(int, 份.split('/'))
    題們 = [(*x, 封了) for 封了, 們 in ((False, 檔們), (True, 封)) for f in 們 if not f.endswith('.jsonl') for x in 讀題(f)][k::n]
    出檔 = open(存, 'w', encoding='utf-8') if 存 else None
    for x in 題們:
        果們.append(考一題(*x))
        if 出檔:
            出檔.write(json.dumps(果們[-1], ensure_ascii=False) + '\n')
            出檔.flush()
    if 出檔:
        出檔.close()
    return 果們

def 印(果們: list, 前們: list, 全: bool) -> str:

    def 數(們: list) -> dict:
        出 = defaultdict(lambda: dict.fromkeys((*_判的, '賴'), 0))
        for x in 們:
            for 鍵 in ((x['概念'], x['封']), ('合計', x['封'])):
                出[鍵][x['判']] += 1
                出[鍵]['賴'] += x['賴']
        return 出
    現, 前, 行 = (數(果們), 數(前們), [])
    for 名 in [*dict.fromkeys((x['概念'] for x in 果們)), '合計']:
        for 封, 叫 in ((False, ''), (True, '封存 ')):
            if (鍵 := (名, 封)) in 現:
                c = 現[鍵]
                從 = f"{前[鍵]['對']} → " if 鍵 in 前 else ''
                行.append(f"{名}｜{叫}{sum((c[k] for k in _判的))} 種，對 {從}{c['對']}、錯 {c['錯']}、不會 {c['不會']}" + (f"（裡面 {c['賴']} 題說成題目沒說）" if c['賴'] else ''))
        for 封 in (False, True) if 名 == '合計' else ():
            if (類們 := Counter((x.get('卡類') for x in 果們 if x['封'] == 封 and x['判'] == '不會' and x.get('卡類')))):
                行.append(f"  {('封存 ' if 封 else '')}不會的卡在：" + '、'.join((f'{k} {n}' for k, n in 類們.most_common())))
        if 全:
            行 += [f"    {('錯 ' + x['答'] if x['判'] == '錯' else '不會')} 標 {x['標']} ｜ {x['題'][:170]} ｜ {x['卡'][:110]}" for x in 果們 if x['概念'] == 名 and (not x['封']) and (x['判'] != '對')]
    return '\n'.join(行)

def 印格子(果們: list, 前們: list) -> str:
    行 = []
    for 封, 叫 in ((False, '公開'), (True, '封存')):
        們, 前 = ([x for x in L if x['封'] == 封] for L in (果們, 前們))
        if not 們:
            continue
        格 = lambda L: [all((x['判'] == '對' for x in g)) for g in _分(L, lambda x: x['概念']).values()]
        對 = lambda L: sum((x['判'] == '對' for x in L))
        從 = lambda f, L: f'{f(L)} → ' if L else ''
        行.append(f"{叫}：{len(們)} 題，對 {從(對, 前)}{對(們)}、錯 {從(lambda L: sum((x['判'] == '錯' for x in L)), 前)}{sum((x['判'] == '錯' for x in 們))}；{len(格(們))} 格，會 {從(lambda L: sum(格(L)), 前)}{sum(格(們))} 格")
        for i, 頭 in ((1, '寫法'), (0, '題型')):
            前分 = _分(前, lambda x: x['概念'].split('・')[i])
            排 = sorted(_分(們, lambda x: x['概念'].split('・')[i]).items(), key=lambda kv: 對(kv[1]) / len(kv[1]))
            行.append(f'  照{頭}：' + '、'.join((f'{k} {從(對, 前分.get(k, []))}{對(v)}／{len(v)}' + (f'（錯 {e}）' if (e := sum((x['判'] == '錯' for x in v))) else '') for k, v in 排)))
    return '\n'.join(行)

def _分(們: list, 鍵) -> dict:
    出 = defaultdict(list)
    for x in 們:
        出[鍵(x)].append(x)
    return 出

def _自測() -> None:
    果 = [{'概念': '還剩', '封': False, '判': '會', '賴': False}, {'概念': '還剩', '封': False, '判': '錯', '賴': False, '標': '5', '答': '6', '題': 'a', '卡': ''}, {'概念': '還剩', '封': True, '判': '不會', '賴': True}]
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        (p := Path(d, 'a.jsonl')).write_text('\n'.join(map(json.dumps, 果)), encoding='utf-8')
        果 = _收([str(p)])
        (p := Path(d, 'b.txt')).write_text('# 說明\n還剩|5|How many?\n少一格|5\n', encoding='utf-8')
        assert 讀題(str(p)) == [('b#2', '還剩', '5', 'How many?')]
    出 = 印(果, 果[1:], True)
    assert '還剩｜2 種，對 0 → 1、錯 1、不會 0' in 出 and '還剩｜封存 1 種，對 0 → 0、錯 0、不會 1（裡面 1 題說成題目沒說）' in 出 and ('錯 6 標 5 ｜ a' in 出), 出
    assert [判('5', {'答': '5'}), 判('5', {'答': '6'}), 判('5', {'答': None, '態': '拒答'}), 判('拒', {'答': None, '態': '拒答'}), 判('拒', {'答': None, '態': '不會'}), 判('拒', {'答': '3'})] == ['對', '錯', '不會', '對', '不會', '錯']
    網 = [{'概念': f'買賣・{寫}', '封': True, '判': 判, '賴': False} for 寫, 判 in (('被動', '對'), ('被動', '錯'), ('倒裝', '對'))]
    assert '3 題，對 2、錯 1；2 格，會 1 格' in 印格子(網, []) and '被動 1／2（錯 1）、倒裝 1／1' in 印格子(網, []), 印格子(網, [])
    print('考說法 自測：過 12／敗 0')
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    os.environ['詞類帳寫'] = '0'
    欄, 現 = (defaultdict(list), '檔')
    for 字 in sys.argv[1:]:
        if 字.startswith('--'):
            現 = 字[2:]
            欄[現]
        else:
            欄[現].append(字)
    要全 = '全' in 欄['檔']
    檔們 = [x for x in 欄['檔'] if x != '全']
    if 檔們 or 欄['封']:
        果們 = 考(檔們, 欄['封'], *(欄['存'][:1] or ['']), *(欄['份'][:1] or ['0/1']))
        print(印格子(果們, _收(欄['比'])) if '格子' in 欄 else 印(果們, _收(欄['比']), 要全))
    else:
        _自測()
