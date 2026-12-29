# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import os
import re
import sys
語法 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def 結構(行們: list, 問行們: list) -> tuple:
    import 螺旋語 as 語
    全 = [*行們, *問行們]
    填 = {d['代號']: d['填了'] for d in 語.取欄(全, '填')}
    叫, 數 = ({}, {})

    def 名(字: str) -> str:
        for _ in range(4):
            字 = 填.get(字, 字)
        if 字.startswith('空'):
            return '沒寫'
        if (m := re.fullmatch('(人集合|錢|時間|單位|物品|容器|地方|未分類|組織|動物)?[A-Z]{1,2}', 字)):
            類 = {'人集合': '人', '錢': '錢', '時間': '時'}.get(m[1], '物')
            return 叫.setdefault(字, f'{類}{1 + sum((v[0] == 類 for v in 叫.values()))}')
        if re.fullmatch('k\\d+', 字):
            return 叫.setdefault(字, f"未{1 + sum((v[0] == '未' for v in 叫.values()))}")
        if re.fullmatch('-?\\d+(?:[./]\\d+)?', 字):
            return 字 if 字 in ('0', '1') else 數.setdefault(字, ('成' if '/' in 字 else '數') + str(1 + len(數)))
        return 字

    def 一行(行: str) -> str:
        身 = re.sub(' \\((?:性質|文) [^()]*\\)', '', 行.strip()[1:-1])
        段 = 身.split()
        return ' '.join([段[0], *(名(x) for x in 段[1:] if not re.fullmatch('S\\d[\\d.]*|t\\d+', x))])
    事 = lambda 們: [一行(x) for x in 們 if x.startswith('(') and (not x.startswith('(源'))]
    身 = 事(行們)
    return ((*身, *('問 ' + x for x in 事(問行們))), len({d['原句'] for d in 語.取欄(全, '不懂')}))

def 粗(構: list) -> tuple:
    身 = [re.sub('"[^"]*"', '字', x) for x in 構]
    身 = [' '.join(('字' if re.fullmatch('[a-z_-]+', w) and w != 'x' else re.sub('^人(?=\\d)', '物', w) for w in x.split())) for x in 身]
    號: dict = {}
    換 = lambda x: re.sub('(物|數|成|未|錢|時)\\d+', lambda m: 號.setdefault(m[0] + x[:1] * 0, f'{m[1]}{1 + sum((k[0] == m[1] for k in 號))}'), x)
    排 = sorted([x for x in 身 if not x.startswith('問 ')], key=lambda x: re.sub('\\d+', '', x))
    return tuple([換(x) for x in 排] + [換(x) for x in 身 if x.startswith('問 ')])

def 讀(題: str) -> dict:
    import 描述入口
    果 = 描述入口.讀者自己(題)
    行, 不懂 = 結構(果.get('行們') or [], 果.get('問行們') or [])
    import 螺旋語 as 語
    句 = [[d['原句'], str(d.get('詞'))] for d in 語.取欄([*(果.get('行們') or []), *(果.get('問行們') or [])], '不懂')]
    return {'題': 題, '判': 果['判'], '答': str(果['答']), '結構': list(行), '不懂': 不懂, '不懂句': 句, '因': str(果.get('因'))[:200]}

def 差一行(甲: list, 乙: list) -> str:
    多, 少 = (collections.Counter(乙), collections.Counter(甲))
    加, 減 = (list((多 - 少).elements()), list((少 - 多).elements()))
    return ' '.join([*(f'＋{x}' for x in 加), *(f'－{x}' for x in 減)]) if 1 <= len(加) + len(減) and max(len(加), len(減)) == 1 else ''

def _載(檔: str) -> list:
    return [json.loads(x) for x in open(檔, encoding='utf-8') if x.strip()]

def 建(存: str, 檔們: list) -> None:
    from 對答案 import 同
    with open(存, 'w', encoding='utf-8', newline='\n') as f:
        for 檔 in 檔們:
            for 行 in open(檔, encoding='utf-8'):
                if '|' not in 行:
                    continue
                標, 題 = 行.strip().split('|', 1)
                r = 讀(題)
                r['對'] = '拒' in 標 if r['判'] != '答' else any((同(r['答'], x) for x in 標.split('&') if x != '拒'))
                f.write(json.dumps({**r, '標': 標, '檔': os.path.basename(檔)}, ensure_ascii=False) + '\n')

def 數(檔們: list) -> None:
    題們 = [x for f in 檔們 for x in _載(f)]
    整 = [x for x in 題們 if x['判'] == '答' and (not x['結構'])]
    懂 = [x for x in 題們 if x['判'] == '答' and x['結構']]
    for x in 題們:
        x['結構'] = 粗(x['結構'])
    組 = collections.defaultdict(list)
    for x in 懂:
        組[tuple(x['結構'])].append(x)
    print(f"整題零件自己算完、沒留事實行的 {len(整)} 題（對 {sum((x['對'] for x in 整))}），比不了")
    print(f"共 {len(題們)} 題；讀者自己整題讀懂、答得出 {len(懂)} 題（對 {sum((x['對'] for x in 懂))}），分成 {len(組)} 種結構；只出現一次的 {sum((len(v) == 1 for v in 組.values()))} 種")
    for 構, 們 in sorted(組.items(), key=lambda kv: -len(kv[1]))[:12]:
        print(f"\n{len(們)} 題（對 {sum((x['對'] for x in 們))}）  {'｜'.join(構)}\n    例：{們[0]['題'][:150]}")
    沒 = [x for x in 題們 if x['判'] != '答']
    差 = sum((any((差一行(x['結構'], list(k)) for k in 組)) for x in 沒 if x['結構']))
    print(f'\n沒答的 {len(沒)} 題裡，跟某個會的結構只差一行的 {差} 題')

def 比(檔: str, 題: str) -> None:
    這, 庫 = (讀(題), [x for x in _載(檔) if x['判'] == '答' and x['結構']])
    for x in (這, *庫):
        x['結構'] = 粗(x['結構'])
    print('這題：' + '｜'.join(這['結構']))
    if (同樣 := [x for x in 庫 if x['結構'] == 這['結構']]):
        print(f"見過：{len(同樣)} 題，對 {sum((x['對'] for x in 同樣))}。例：{同樣[0]['題'][:150]}")
        return
    近 = collections.Counter((s for x in 庫 if (s := 差一行(這['結構'], x['結構']))))
    print('\n'.join((f'只差一行（{n} 題）：{s}' for s, n in 近.most_common(5))) or '沒見過，也沒有只差一行的')
if __name__ == '__main__':
    os.environ.setdefault('詞類帳寫', '0')
    sys.stdout.reconfigure(encoding='utf-8')
    引 = sys.argv[1:]
    if 引 and 引[0] in ('建', '數', '比'):
        引 = [引[0], *(os.path.abspath(x) if os.path.exists(x) or x.endswith('.jsonl') else x for x in 引[1:])]
    os.chdir(語法)
    sys.path[:0] = [語法, os.path.join(語法, '工具')]
    if 引[:1] == ['看']:
        r = 讀(引[1])
        print(r['判'], r['答'], '\n' + '\n'.join(r['結構']))
    elif 引[:1] == ['建']:
        建(引[1], 引[2:])
    elif 引[:1] == ['數']:
        數(引[1:])
    elif 引[:1] == ['比']:
        比(引[1], 引[2])
    else:
        print(__doc__)
