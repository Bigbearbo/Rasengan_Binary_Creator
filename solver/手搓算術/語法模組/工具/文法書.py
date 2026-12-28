# -*- coding: utf-8 -*-
import json
import re
import sys
import time
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(根))
欄們 = {'敘述': '可以這樣說', '問句': '可以這樣問', '像但不是': '長得像，意思不一樣', '不能用': '少一個數，該拒答', '倒推': '反過來問'}

def 填(式: str, 格: dict) -> str:
    多 = {'box': 'boxes'}.get(格['組'], 格['組'] + 's')
    return re.sub('\\{([^{}]+)\\}', lambda m: str(格[m[1]]), 式.replace('{組}s', 多))

def 整題(型: str, 欄: str) -> bool:
    return 欄 == '倒推' or bool(re.search('\\. .*\\?$', 型))

def 題們(書: dict):
    for 概 in 書['概念']:
        for 欄 in 欄們:
            for 型 in 概[欄]:
                型, 答式 = 型 if isinstance(型, list) else (型, None if 欄 == '不能用' else 概['答'])
                組 = []
                for i, 數 in enumerate(概['填']):
                    格 = {'A': 書['人'][i][0], 'B': 書['人'][i][1], 'X': 書['東西'][i], 'X大': 書['東西'][i].capitalize(), '組': 書['組'][i], **數}
                    是問 = 欄 == '問句' or 型.rstrip().endswith('?')
                    題 = 型 if 整題(型, 欄) else 概['題架'].replace('{句}', 概['平常句'] if 是問 else 型).replace('{問}', 型 if 是問 else 概['平常問'])
                    帶, 答式2 = 界線(答式)
                    答 = 答式 and eval(答式2, {'__builtins__': {}}, {k: F(v) for k, v in 數.items()})
                    組.append((re.sub('\\s+', ' ', 填(題, 格)).strip(), 答 if 答 is None or not 帶 else f'{帶} {答}'))
                yield (概['概念'], 欄, 型, 組)

def 界線(答式) -> tuple:
    m = re.match('(at least|at most|about|more than|less than) (.+)', str(答式 or ''))
    return (m[1], m[2]) if m else ('', 答式)

def 考(題: str, 標, 誰=None) -> str:
    import 指揮
    果 = (誰 or 指揮.解一題)(題)
    答 = 果.get('答')
    帶, 標 = 界線(標) if isinstance(標, str) else ('', 標)
    標 = F(標) if 標 is not None else None
    if 答 is not None and 帶 != 界線(果.get('答顯示'))[0]:
        return f"錯 {果.get('答顯示')}"
    if 答 is None:
        return '對' if 標 is None else '不會'
    try:
        return '對' if 標 is not None and F(re.sub('[,$]|:00$|%$', '', str(答).split()[0])) == 標 else f'錯 {答}'
    except ValueError:
        return f'錯 {答}'

def 誰會(題: str, 標, 果: str) -> str:
    if 果 != '對' or 標 is None:
        return 果
    import 描述入口
    return '讀者' if 考(題, 標, 描述入口.讀者自己) == '對' else '零件'

def 看(型: str) -> str:
    叫 = {'A': '人A', 'B': '人B', 'X': '東西', 'X大': '東西', '組': '容器'}
    return re.sub('\\{([^{}]+)\\}s?', lambda m: 叫.get(m[1], '數' + m[1]) + ('s' if m[0].endswith('s') and m[1] != '組' else ''), 型)

def 總(果們: list) -> str:
    if all((x in ('對', '讀者', '零件') for x in 果們)):
        return '會' if '對' in 果們 else '會・讀者' if set(果們) == {'讀者'} else '會・零件'
    return next((x for x in 果們 if x.startswith('錯')), '不會')

def 收來的() -> list:
    出 = [json.loads(x) for x in (根 / '分層/文法書_收來的.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    return [x for x in 出 if not x.get('爭議')]

def 代數欄(概: dict, 型: str='', 欄: str='敘述', 答式: str='') -> tuple:
    import sympy
    import 代數版
    是問, 答式 = (欄 == '問句' or 型.rstrip().endswith('?'), 界線(答式 or 概['答'])[1])
    格 = {'A': '人物A', 'B': '人物B', 'X': '物品A', 'X大': '物品A', '組': '容器A', **{k: f'代數{k}' for k in 概['填'][0]}}
    題 = 型 if 整題(型, 欄) else 概['題架'].replace('{句}', 概['平常句'] if 是問 or not 型 else 型).replace('{問}', 型 if 是問 else 概['平常問'])
    r = 代數版.答(re.sub('\\s+', ' ', re.sub('\\{([^{}]+)\\}', lambda m: 格[m[1]], 題.replace('{組}s', '{組}').replace('{X}s', '{X}'))).strip())
    if r['式'] is None:
        return (f"換不成：{r['因']}", '', r['代題'], r)
    符 = {k: sympy.Symbol(f'代數{k}', positive=True) for k in 概['填'][0]}
    整 = re.fullmatch('\\((\\w)\\+(\\w)-1\\)//(\\w)', 答式)
    標 = sympy.ceiling(符[整[1]] / 符[整[3]]) if 整 else sympy.Mod(符[答式[0]], 符[答式[2]]) if '%' in 答式 else sympy.sympify(答式, locals=符)
    拆餘 = lambda e: e.replace(sympy.Mod, lambda a, b: a - b * sympy.floor(a / b))
    同 = sympy.simplify(拆餘(r['式']) - 拆餘(標)) == 0 or (str(r['式']).startswith('ceiling') and sympy.simplify(r['式'].args[0] - 標) == 0)
    return (f"{r['式']}；" + '、'.join((f'{n} 是{t}' for n, t in r['代數'].items())) + ''.join((f'；{x}' for x in r['條件'])), r['證'] if 同 else '跟標準公式不一樣', r['代題'], r)

def 代數每句(書: dict, 要: list, 隨: int) -> None:
    import 代數版
    全, 驗 = (Counter(), Counter())
    for 概 in 書['概念']:
        if 要 and 概['概念'] not in 要:
            continue
        算 = Counter()
        for 欄 in ('敘述', '問句', '像但不是', '倒推'):
            for x in 概[欄]:
                型, 答式 = x if isinstance(x, list) else (x, '')
                if 答式 is None:
                    continue
                行, 證, 題, r = 代數欄(概, 型, 欄, 答式)
                算[證 or '換不成'] += 1
                if 證 in ('', '跟標準公式不一樣', '兩次讀法不同'):
                    print(f"   {概['概念']}｜{證 or '－'}｜{題}｜{行}")
                elif 隨:
                    果, 壞 = 代數版.隨機驗(r, 隨)
                    驗 += 果
                    for b in 壞:
                        print(f"   {概['概念']}｜{b[0]}｜{題}｜{b[1]}｜答 {b[2]}、該 {b[3]}｜{b[4]}")
        全 += 算
        print(f"{概['概念']}：{dict(算)}", flush=True)
    print('合計：', dict(全), '\u3000隨機：', dict(驗) if 隨 else '沒跑')

def 代數整題(題們: list, 隨: int) -> None:
    import sympy
    import 代數版
    全, 驗 = (Counter(), Counter())
    for 題, 標 in 題們:
        if 標 is None or isinstance(標, str) or 考(題, 標) != '對':
            全['不考（該拒、有界線的字、本來就不會）'] += 1
            continue
        r = 代數版.答(題)
        if r['式'] is None:
            全['換不成'] += 1
            if '讀不懂' not in r['因'] and '超過' not in r['因'] and ('沒有數字' not in r['因']):
                print(f"   換不成｜{題}｜{r['因']}", flush=True)
            continue
        原 = {sympy.Symbol(名, positive=True): int(m[1]) for 名, m in zip(r['代數'], 代數版.數字.finditer(題))}
        if r['式'].subs(原) != sympy.Rational(標.numerator, 標.denominator):
            全['算式不是這個意思'] += 1
            print(f"   算式不是這個意思｜{題}｜該 {標}，算式 {r['式']} 代回去是 {r['式'].subs(原)}", flush=True)
            continue
        全[r['證']] += 1
        果, 壞 = 代數版.隨機驗(r, 隨)
        驗 += 果
        for b in 壞:
            print(f"   {b[0]}｜{r['代題']}｜{b[1]}｜答 {b[2]}、該 {b[3]}｜{b[4]}", flush=True)
    print('合計：', dict(全), '\u3000隨機：', dict(驗))

def main(argv: list) -> int:
    書 = json.loads((根 / '文法書.json').read_text(encoding='utf-8'))
    選 = {argv[i]: argv[i + 1] for i in range(len(argv) - 1) if argv[i] in ('--寫', '--出題', '--精簡', '--隨機', '--整題', '--份')}
    要 = [x for x in argv if not x.startswith('--') and x not in 選.values()]
    if '--出題' in 選:
        行 = [f"{概}・{欄}・{n}|{('拒' if 標 is None else 標)}|{題}" for n, (概, 欄, 型, 組) in enumerate(題們(書)) for 題, 標 in 組]
        Path(選['--出題']).write_text('\n'.join(行) + '\n', encoding='utf-8')
        print(len(行), '題')
        return 0
    if '--精簡' in 選:
        章 = {x: k for k, 們 in 書['章'].items() for x in 們}
        冊 = {}
        for 概, 欄, 型, 組 in 題們(書):
            冊.setdefault(概, {}).setdefault(欄, []).append(f"| `{看(型)}` | {組[0][0]} | {('拒答' if 組[0][1] is None else 組[0][1])} |")
        出 = ['# 英文數學題的說法（24 章）\n\n人A、人B、東西、容器換成什麼都一樣，數N 是隨便一個數。同一欄裡的句型意思一樣、答案一樣。\n']
        for 概, 列 in sorted(冊.items(), key=lambda x: list(書['章']).index(章.get(x[0], next(iter(書['章']))))):
            出.append(f"\n## {章.get(概, '')}・{概}")
            for 欄, 名 in 欄們.items():
                if 欄 in 列:
                    出 += [f'\n**{名}**\n\n| 句型 | 例句 | 該答 |\n|---|---|---|', *列[欄]]
        Path(選['--精簡']).write_text('\n'.join(出) + '\n', encoding='utf-8')
        print(sum((len(x) for 列 in 冊.values() for x in 列.values())), '種')
        return 0
    if '--整題' in 選:
        行們 = [(d['題'], d['答']) for d in 收來的()] if 選['--整題'] == '收來的' else [(x.split('|')[-1], x.split('|')[-2]) for x in Path(選['--整題']).read_text(encoding='utf-8').splitlines() if x.count('|')]
        第, 共 = map(int, 選.get('--份', '0/1').split('/'))
        代數整題([(題, F(標.replace(',', ''))) for 題, 標 in 行們[第::共] if re.fullmatch('-?[\\d,]+(?:/\\d+|\\.\\d+)?', 標)], int(選.get('--隨機', 2)))
        return 0
    if '--代數' in argv and '--每句' in argv:
        代數每句(書, 要, int(選.get('--隨機', 0)))
        return 0
    if '--代數' in argv:
        代 = {x['概念']: 代數欄(x) for x in 書['概念'] if not 要 or x['概念'] in 要}
        for 名, (行, 證, 題, _) in 代.items():
            print(f"{名}｜{證 or '－'}｜{行}")
        print('合計：', dict(Counter((證 or '換不成' for _, 證, *_ in 代.values()))))
        return 0
    頁 = {}
    for 概, 欄, 型, 組 in 題們(書):
        if not 要 or 概 in 要:
            果們 = [誰會(題, 標, 考(題, 標)) for 題, 標 in 組]
            壞 = next((i for i, x in enumerate(果們) if x not in ('對', '讀者', '零件')), 0)
            頁.setdefault(概, []).append((欄, 型, 總(果們), 組[壞][0], 組[壞][1]))
    數 = lambda 列: (sum((x[2].startswith('會') for x in 列)), len(列), sum((x[2].startswith('錯') for x in 列)))
    關 = {x['概念']: x['關係'] for x in 書['概念']}
    章 = {x: k for k, 們 in 書['章'].items() for x in 們}
    代 = {x['概念']: 代數欄(x) for x in 書['概念'] if x['概念'] in 頁} if '--寫' in 選 else {}
    頭, 身, 讀者們 = ([], [], {})
    for 概, 列 in sorted(頁.items(), key=lambda x: list(章).index(x[0]) if x[0] in 章 else 99):
        格 = {欄: 數([x for x in 列 if x[0] == 欄]) for 欄 in 欄們}
        寫 = [f'{a}／{b}' + (f'（錯 {c}）' if c else '') if b else '－' for a, b, c in 格.values()]
        print(f'{概}：' + '\u3000'.join((f'{欄} {x}' for 欄, x in zip(欄們, 寫))))
        說 = [x for x in 列 if x[0] in ('敘述', '問句')]
        讀 = sum((x[2] == '會・讀者' for x in 說))
        讀者們[概] = (讀, len(說))
        print(f'   讀者自己 {讀}／{len(說)}' + ('\u3000這一類讀者會了' if 讀 >= 0.8 * len(說) else ''))
        頭.append(f"| {章.get(概, '')} | {概} | {('✔ ' if 讀 >= 0.8 * len(說) else '')}{讀}／{len(說)} | " + ' | '.join(寫) + ' |')
        身.append(f'\n## {概}\n\n{關[概]}')
        if 概 in 代:
            行, 證, 題, _ = 代[概]
            身.append(f"\n**數字換成代數**：{題}\n\n{('還' + 行 if not 證 else f'{行}（{證}）')}")
        for 欄, 名 in 欄們.items():
            if (有 := [x for x in 列 if x[0] == 欄]):
                身.append(f'\n**{名}**\n\n| 句型 | 例句 | 該答 | 現在 |\n|---|---|---|---|')
                身 += [f"| `{看(型)}` | {題} | {('拒答' if 標 is None else 標)} | {(果 if 果 in ('會', '會・讀者') else f'**{果}**')} |" for _, 型, 果, 題, 標 in 有]
        if 要:
            for 欄, 型, 果, 題, 標 in 列:
                if not 果.startswith('會') or ('--誰' in argv and 果 == '會・零件'):
                    print('  ', 果, 看(型), '｜', 題)
    頭 += [] if 要 else [f'| {k} | （還沒寫） |' + ' － |' * (len(欄們) + 1) for k, 們 in 書['章'].items() if not 們]
    全 = {欄: 數([x for 列 in 頁.values() for x in 列 if x[0] == 欄]) for 欄 in 欄們}
    合 = '\u3000'.join((f'{名} {全[欄][0]}／{全[欄][1]}（錯 {全[欄][2]}）' for 欄, 名 in 欄們.items()))
    會類 = sum((a >= 0.8 * b for a, b in 讀者們.values()))
    合 = f'**讀者自己會 {會類}／{len(讀者們)} 類**（說法和問法有八成自己讀懂才算，不靠換整題的零件、不靠舊路）。整套一起算：' + 合
    print('合計：' + 合)
    收 = []
    if '--收來的' in argv:
        帳 = {}
        for d in 收來的():
            標 = None if d['答'] in ('拒', '不答', '拒答') else d['答'] if 界線(d['答'])[0] else F(str(d['答']).split()[0].replace(',', ''))
            帳.setdefault(d['關係'], []).append((d, 考(d['題'], 標)))
        收 = ['\n# 收來的整題\n\n別人寫的，一句只改一個地方（同＝答案一樣；異＝改了意思就不同）。只列還不會和答錯的。\n\n| 關係 | 同：對／全部 | 異：對／全部 | 答錯 |\n|---|---|---|---|']
        細, 共 = ([], Counter())
        for 名, 列 in 帳.items():
            算 = Counter(((d['種'], '對' if r == '對' else '不會' if r == '不會' else '錯') for d, r in 列))
            共 += 算
            收.append(f"| {名} | {算['同', '對']}／{sum((v for (k, _), v in 算.items() if k == '同'))} | {算['異', '對']}／{sum((v for (k, _), v in 算.items() if k == '異'))} | {算['同', '錯'] + 算['異', '錯']} |")
            if (壞 := [(d, r) for d, r in 列 if r != '對']):
                細.append(f'\n## 收來的：{名}\n\n| | 改了哪裡 | 題目 | 該答 | 現在 |\n|---|---|---|---|---|')
                細 += [f"| {d['種']} | {d['改']} | {d['題']} | {d['答']} | {r} |" for d, r in 壞]
        收 += 細
        print('收來的：' + '\u3000'.join((f'{k}・{r} {v}' for (k, r), v in sorted(共.items()))))
    if '--寫' in 選:
        Path(選['--寫']).write_text('\n'.join([f"# 文法書：同一個概念的各種說法（程式產生，不要手改）\n\n。{time.strftime('%m-%d %H:%M')} 用 `工具/文法書.py --收來的 --寫` 產生；加說法改 `文法書.json`。\n", f'{合}\n\n人A、人B、東西、容器換成什麼都一樣，數N 是隨便一個數。每種句型填三組去考，三組都對才寫「會」。會・讀者＝讀者自己讀懂；**會・零件**＝要靠零件換成別的題才會；**不會**、**錯** 照實印。\n', '| 章（ 貼的目錄） | 概念 | 讀者自己（說法＋問法） | ' + ' | '.join(欄們.values()) + ' |\n|---|---|---|' + '---|' * len(欄們), *頭, *身, *收]) + '\n', encoding='utf-8')
    return 0
if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
