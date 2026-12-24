# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
if __package__:
    from .跑檔 import 判分
else:
    from 跑檔 import 判分
_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def 讀題(檔: str) -> list:
    出 = []
    for d in map(json.loads, open(檔, encoding='utf-8')):
        if '描述' in d:
            出 += [(f"{d['名']}#{i}", d['描述'] + ' ' + q, 標) for i, (q, 標) in enumerate(d['問'], 1)]
        else:
            出.append((d['題號'], d['題目'], d['標答']))
    with open(os.path.join(_根, '英文階梯', '標答修正.jsonl'), encoding='utf-8') as f:
        兩答 = {x['題號']: '&'.join(map(str, x['可接受'])) for x in map(json.loads, filter(str.strip, f)) if len(x.get('可接受') or []) > 1}
    return [(號, 題, 兩答.get(號, 標)) for 號, 題, 標 in 出]

def 判(r: dict, 標) -> str:
    return 判分('例外' if r.get('出錯') else r['判'], r.get('答'), 標, 答們=r.get('答們'), 收據=r)

def 查叫誰(題: str, 查: bool) -> dict:
    if not 查:
        return {'檢查': False}
    try:
        import 題文正規
        from 概念 import 傳行
        句們 = [x for x in 題文正規.切句(題, '縮寫合併') if not x.strip().endswith('?')]
        return {'檢查': True, '漏叫': [list(x) for x in 傳行.傳(句們).漏叫()]} if 句們 else {'檢查': False, '因': '只有問句'}
    except Exception as e:
        return {'檢查': False, '因': repr(e)[:80]}

def 印叫誰(收據們: list) -> None:
    查過 = [(號, x['漏叫']) for 號, x in 收據們 if x['檢查']]
    漏 = [(號, x) for 號, x in 查過 if x]
    print(f'叫誰：檢查過 {len(查過)} 題（零漏叫 {len(查過) - len(漏)}、有漏叫 {len(漏)}），未檢查 {len(收據們) - len(查過)} 題')
    for 號, x in 漏[:20]:
        print(f'  漏叫 {號}｜' + '；'.join((f'{a}：{c}' for a, _, c in x)))

def 跑(題檔: str, 出檔: str, *旗) -> None:
    sys.path[:0] = [_根]
    題檔, 出檔 = (os.path.abspath(題檔), os.path.abspath(出檔))
    os.chdir(_根)
    os.environ['詞類帳寫'] = '0'
    import 描述入口
    計, 因計, 叫們 = (collections.Counter(), collections.Counter(), [])
    with open(出檔, 'w', encoding='utf-8', newline='\n') as f:
        for 號, 題, 標 in 讀題(題檔):
            try:
                r = 描述入口.解(題)
            except Exception as e:
                r = {'判': '當掉', '答': None, '因': repr(e)[:200], '行們': [], '問行們': [], '選': []}
            果 = 判(r, 標)
            計[果] += 1
            if 果 == '拒':
                因計[re.sub('：.*', '', r['因'])] += 1
            if 果 in ('錯', '例外'):
                print(f"{果} {號}｜{題}｜標 {標}｜答 {r['答']} {r['因']}", flush=True)
            叫們.append((號, 查叫誰(題, '--查叫誰' in 旗)))
            f.write(json.dumps({'題號': 號, '叫誰': 叫們[-1][1], '題': 題, '標': 標, '果': 果, '答': str(r['答']), '因': r['因'], '行': [*r['行們'], '──', *r['問行們'], *r['選']]}, ensure_ascii=False) + '\n')
    print('合計 ' + '、'.join((f'{k} {v}' for k, v in 計.most_common())))
    for k, v in 因計.most_common(12):
        print(f'  拒 {v}｜{k}')
    印叫誰(叫們)

def 比(前檔: str, 後檔: str) -> int:
    前, 後 = ({d['題號']: d for d in map(json.loads, open(x, encoding='utf-8'))} for x in (前檔, 後檔))
    同號 = [k for k in 前 if k in 後]
    變 = [k for k in 同號 if any((前[k][x] != 後[k][x] for x in ('行', '答', '因', '標', '果')))]
    for k in 變:
        a, b = (前[k], 後[k])
        print(f"{k}｜{a['題']}｜標 {a['標']}\n   {a['果']} {a['答']} {a['因']}\n → 標 {b['標']}｜{b['果']} {b['答']} {b['因']}")
        for 記, 甲, 乙 in (('－', a['行'], b['行']), ('＋', b['行'], a['行'])):
            for x in 甲:
                if x not in 乙:
                    print(f'      {記} {x}')
    print(f'{len(同號)} 題都有（只有前 {len(前) - len(同號)}、只有後 {len(後) - len(同號)}）；行、答案、拒因、標答或判定有變 {len(變)} 題；' + '、'.join((f'{x[0]}→{x[1]} {n}' for x, n in collections.Counter(((前[k]['果'], 後[k]['果']) for k in 變 if 前[k]['果'] != 後[k]['果'])).most_common())))
    return 1 if 變 else 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit({'跑': 跑, '比': 比}[sys.argv[1]](*sys.argv[2:4 + (sys.argv[1] == '跑')]))
