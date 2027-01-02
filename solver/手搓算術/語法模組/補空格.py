# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
import json
import re
from functools import lru_cache
from pathlib import Path
import 接基本行
import 螺旋語 as 語
from 讀者寫行 import 字表

def 找人(提到們: list, 不能是=(), 缺: str='人') -> list:
    出 = {}
    for 句號, 們 in 提到們:
        for x in 們:
            if x.類 in 語.版本表()['缺'][缺] and x.號 not in 不能是:
                出.setdefault(x.號, f'句{句號} 提到')
    return list(出.items())

def 找東西(有的: list, 提到們: list) -> list:
    出 = {}
    for 號, 事 in 有的:
        出.setdefault(號, f'{事} 有的')
    if not 出:
        for 句號, 們 in 提到們:
            for x in 們:
                if x.類 in 語.版本表()['缺']['東西']:
                    出.setdefault(x.號, f'句{句號} 提到')
    return list(出.items())

def 找省了什麼(字: str, 句: str, 值: str, 現有, 少過: bool) -> list:
    補法 = 字表()['省了什麼'].get(字.lower(), {})
    if '剩' in 補法 and 少過 and (現有 is not None) and (str(現有) == 值):
        return [('剩', f'算出來正好還有 {值}')]
    if '走' in 補法 and (線索 := [w for w in re.findall('[a-z]+', 句.lower()) if w in 字表()['走的線索']]):
        return [('走', f'句子裡有 {線索[0]}')]
    return [(x, '兩種都可能') for x in 補法 if x != '剩']
_其中 = {'some', 'others', 'other', 'both', 'all', 'many', 'most', 'few', 'several', 'one', 'ones', 'another', 'none', 'neither', 'either', 'each'}

def 分類別(空: dict, 候選: list, 提過: dict, 已知: dict={}) -> list:
    原 = 空['原字'].split('@')[0].lower().split(' ')[-1]
    代 = {} if 原 in ('hers', 'theirs') else 字表()['代名詞'].get(原, {})
    類們 = set(語.版本表()['缺'][空['缺']])
    中文量 = 空['缺'] == '東西' and bool(re.fullmatch('[\\u4e00-\\u9fff]+', 原)) and (原 not in 字表()['代名詞'])
    候選 = [(h, 因) for h, 因 in 候選 if 提過[h].類 in (類們 & set(代['類']) if '類' in 代 else 類們) or (空['缺'] == '東西' and (not 原 or 中文量) and 因.endswith('有的') and (空.get('動') not in 配類表()['不對人做']))]
    if 中文量:
        from 基本.中文 import 詞庫
        就叫 = [(h, 因) for h, 因 in 候選 if 提過[h].字 == 原]
        候選 = 就叫 or [(h, 因) for h, 因 in 候選 if 詞庫.數得了(原, 提過[h].字) != '否']
        候選 = [(h, 因) for h, 因 in 候選 if 詞庫.數得了(原, 提過[h].字) == '是'] or 候選
    天 = {w.lower() for w in 字表()['哪天的字']}
    候選 = [(h, 因) for h, 因 in 候選 if 提過[h].類 == '人' or 提過[h].字.lower() not in 天]
    if 空['缺'] == '東西' and (not 原) and (len(候選) > 1) and (空.get('動') in ('have', 'own')):
        散 = {_尾字(提過[h].字): 因.split('.')[0] for h, 因 in 候選 if ' of ' not in 提過[h].字}
        候選 = [(h, 因) for h, 因 in 候選 if ' of ' not in 提過[h].字 or 散.get(_尾字(提過[h].字), 因.split('.')[0]) == 因.split('.')[0]]
    if 原 in _其中:
        候選 = [(h, 因) for h, 因 in 候選 if not 提過[h].字[0].isupper()]
        if 原 != 'one' and (群 := [(h, 因) for h, 因 in 候選 if 提過[h].多]):
            候選 = 群
    if 空['缺'] == '誰或什麼' and (not 代.get('指地方')):
        候選 = _做得來(空, 候選, 提過) or (候選 if 原 == 'it' else [])
    if 空.get('角') == '受':
        if 空['缺'] == '東西' and 代.get('好幾個') and (原 not in _其中):
            候選 = [c for c in 候選 if 提過[c[0]].多] or 候選
        候選 = _配動作(空.get('動'), 候選, 提過, bool(原) or 空.get('誰') != '做了讀者')
    if 代.get('好幾個') and 原 not in _其中:
        群 = [(h, 因 + '、好幾個') for h, 因 in 候選 if 提過[h].多]
        if 空['缺'] == '東西' or (空.get('角') in ('受', '旁') and 群):
            return 群
        各 = [h for h, _ in 候選 if not 提過[h].多 and 提過[h].類 in 語.版本表()['缺']['人']]
        if not 群 and len((隊 := [h for h in 各 if 提過[h].類 == '組織'])) == 1:
            return [(隊[0], dict(候選)[隊[0]] + '、一群人就是好幾個')]
        if not 群 and len(各) == 1 and re.fullmatch('[A-Z][a-z]+s', 提過[各[0]].字) and (not 是人名(提過[各[0]].字)):
            return [(各[0], dict(候選)[各[0]] + '、名字就是好幾個')]
        return 群 + ([('+'.join(sorted(各)), '前面提過的這幾個人')] if len(各) > 1 else [])
    if 原 in ('it', 'its') and (單 := [(h, 因) for h, 因 in 候選 if not 提過[h].多]):
        候選 = 單
    if not (要 := 代.get('性別')):
        return 候選
    別 = {h: 提過[h].稱 and _性別(提過[h].稱) or _性別(提過[h].字) or 已知.get(h) for h, _ in 候選}
    if (對 := [(h, 因 + '、性別對得上') for h, 因 in 候選 if 別[h] == 要]):
        return 對 + [(h, 因) for h, 因 in 候選 if 別[h] is None and (接基本行.是中文(提過[h].字) and 提過[h].類 == '人' or (提過[h].字[0].isupper() and all((提過[x].字[0].isupper() for x, _ in 對))))]
    return [(h, 因) for h, 因 in 候選 if 別[h] is None and (not 提過[h].多)]

def _尾字(字: str) -> str:
    import 詞形
    w = 字.lower().split()[-1]
    return 詞形.幹(w) or w

def _做得來(空: dict, 候選: list, 提過: dict) -> list:
    主, 人 = (配類表()['主'], 語.版本表()['缺']['人'])
    if 空.get('角') in ('受', '旁'):
        return 候選
    if (要 := 配類表()['主的種類'].get(空.get('動'))) and (中 := [(h, 因 + f"、會{空['動']}的") for h, 因 in 候選 if 提過[h].類 in 人 and (提過[h].類 != '動物' and 'person.n.01' in 要 or _屬於(提過[h].字, [x for x in 要 if x != 'person.n.01']))]):
        return 中
    if 空.get('動') == 'be':
        種 = '人' if 空.get('形') in 主['人的樣子'] else '都可'
    else:
        種 = '人' if 空.get('有受') else next((k for k in ('東西', '都可') if 空.get('動') in 主[k]), '人')
    return 候選 if 種 == '都可' else [(h, 因 + f"、{空.get('動')} 做得來") for h, 因 in 候選 if (提過[h].類 in 人) == (種 == '人')]

def _配動作(動, 候選: list, 提過: dict, 有字: bool=True) -> list:
    要 = 配類表()['受'].get(動)
    if not 要:
        return 候選
    配 = {h: _屬於(提過[h].字, 要) for h, _ in 候選}
    return [(h, 因 + f'、{動} 配得上') for h, 因 in 候選 if 配[h]] or [(h, 因) for h, 因 in 候選 if 配[h] is None] or ([(h, 因) for h, 因 in 候選 if 提過[h].類 != '時間'] if 有字 else [])

def 裝在裡面的(動, 候選: list, 帳) -> list:
    要 = 配類表()['受'].get(動)
    if not 要 or not 候選 or any((_屬於(帳.提過[h].字, 要) is not False for h, _ in 候選)):
        return []
    底 = {h for h, _ in 候選}
    return list(dict.fromkeys(((o, f'{f[1]} 裝在裡面的') for f in 帳.事實 if f[0] == '率' and 底 & {*帳.可能是(f[4])} for o in 帳.可能是(f[5]) if o in 帳.提過 and _屬於(帳.提過[o].字, 要))))

def _屬於(字: str, 要: list):
    from 詞網帳 import wn
    頭 = 字.lower().split(' of ')[-1].split()[-1]
    if (補 := 配類表()['字補'].get(頭)):
        return bool(set(補) & set(要))
    義 = [s for w in dict.fromkeys((頭, 頭 + 's')) for s in wn.synsets(w, 'n')[:2]]
    return any((x.name() in 要 for s in 義 for p in s.hypernym_paths() for x in p)) if 義 else None

@lru_cache(maxsize=1)
def 配類表() -> dict:
    return json.loads((Path(__file__).resolve().parent / '動作配類.json').read_text(encoding='utf-8'))

def 動詞原形(字: str) -> str:
    import 詞形
    r = 詞形.查動詞(字.lower())
    return r['原形'] if r else 字.lower()

def 是地方(字: str) -> bool:
    return bool(_屬於(字, 配類表()['地方']))

def 是人名(字: str) -> bool:
    from 每句出事實 import _人性別
    return _人性別(字) is not None

def 性別(字: str):
    return _性別(字)

def _性別(字: str):
    from 每句出事實 import _人性別
    if 接基本行.是中文(字):
        from 基本.中文 import 詞庫
        義 = 詞庫._表()[0].get(字, {}).get('義') or ''
        return next((性 for 性, 們 in 字表()['稱呼性別'].items() if any((字.endswith(x) for x in 們))), None) or (義 and _性別(義.split('.')[0].replace('_', ' '))) or None
    頭, 尾 = (字.lower().split()[0].rstrip('.'), 字.lower().split()[-1])
    稱 = 字表()['稱呼性別']
    return next((性 for 性, 們 in 稱.items() if 頭 in 們 or 尾 in 們), None) or _人性別(字)

def 不會是他(人: str, 代: str) -> bool:
    格, 他 = (字表()['代名詞'].get(代.lower()) or {}, _性別(人) if 人[:1].isupper() else None)
    return bool(他) and (格['性別'] != 他 if 格.get('性別') else bool(格.get('好幾個')))
性別 = _性別

def 看問句(候選們: dict, 試) -> list:
    出 = []
    for 組 in itertools.product(*候選們.values()):
        選 = dict(zip(候選們, 組))
        if (果 := 試(選)) is not None:
            出.append((選, 果))
    return 出

def 有這樣東西的(f, 帳) -> list:
    import 詞形

    def 同(o):
        return o in f[3:] or (f[0] == '做量' and 詞形.幹(str(f[5]).split('·')[-1].lower()) == 帳.提過[o].字.lower().split()[-1])
    們 = list(dict.fromkeys((帳.填.get(g[3], g[3]) for g in 帳.事實 if (物 := (g[4] if g[0] in ('量', '裝載') else g[5] if g[0] == '比較' else None)) in 帳.提過 and 同(物) and (g[3] in 帳.提過) and ('x' not in g))))
    return [('+'.join(們), '有這樣東西的那幾個')] if len(們) > 1 else []

def 每一個都有的(f, 帳) -> list:
    from 事實種類 import 性質
    們 = list(dict.fromkeys((帳.填.get(g[3], g[3]) for g in 帳.事實 if g[0] == '量' and len(g) > 6 and 性質(g).get('每個') and ('x' not in g) and (g[4] in f[3:]) and (g[3] in 帳.提過))))
    return [('+'.join(們), '每一個都有的那幾種')] if 們 else []

def 都做過的(f, 選的: str, 行們: list, 前行們: list, 句: str, 帳) -> list:
    import 接基本行
    import 螺旋語 as 語
    import 詞形
    from 看表 import _源們
    if f[0] not in ('量', '移轉') or not any((d['角色'] == '共' for d in 語.取欄(接基本行.基本行(句), '角'))):
        return []
    源們 = _源們([*前行們, *行們])
    做 = lambda g: 詞形.動詞原形((w := 源們[g[1]][4].split('·')[0]).lower()) or w.lower() if g[0] == '移轉' else ''
    空位 = next((i for i, x in enumerate(f) if str(x).startswith('空')))
    人 = 語.版本表()['缺']['人']
    們 = {帳.填.get(g[空位], g[空位]) for g in 帳.事實 if g[0] == f[0] and g[1] != f[1] and (len(g) >= len(f)) and all((x == y or str(y).startswith('空') for i, (x, y) in enumerate(zip(g[3:len(f) - 1], f[3:-1]), 3) if i != 空位)) and (做(g) == 做(f))}
    們 = sorted((x for x in 們 if x in 帳.提過 and (帳.提過[x].類 in 人 or (f[0] == '移轉' and 帳.提過[x].類 not in ('時間', '度量', '錢')))))
    return [('+'.join(們), '做過這件事的那幾個')] if len(們) > 1 and 選的 in 們 else []

def 載著的地方(行們, 帳, 物) -> set:
    from 看表 import _源們, 事實們
    源們 = _源們(行們)
    return {帳.填.get(f[3], f[3]) for f in 事實們(行們) if f[0] == '裝載' and f[4] == 物 and (源們[f[1]][4] == '載著')}

def 剩的是原來有的(成: list, 問行們: list, 帳) -> list:
    import 螺旋語 as 語
    問空 = {d['代號'] for d in 語.取欄(問行們, '空') if d['缺'] == '人' and (not d['原字'])}
    if len(問空) != 1 or not any(('剩下' in str(d) for d in 語.取欄(問行們, '問法'))):
        return 成
    空, = 問空
    本來有 = {帳.填.get(g[3], g[3]) for g in 帳.事實 if g[0] == '量' and 'x' not in g}
    只收過 = {帳.填.get(g[4], g[4]) for g in 帳.事實 if g[0] == '移轉'} - 本來有
    if any((選.get(空) not in 本來有 | 只收過 for 選, _ in 成)):
        return 成
    留 = [x for x in 成 if x[0].get(空) in 本來有]
    return 留 if len({x[0].get(空) for x in 留}) == 1 else 成

def 他還是前一句的他(成: list, 行們: list, 帳) -> list:
    import 螺旋語 as 語
    好 = [x for x in 成 if x[1][0] is not None]
    if not 好 or any((x[1][0] is None and '還缺 起' not in str(x[1][2]) for x in 成)) or len(好) == len(成):
        return 成
    空們 = [(d['代號'], d['原字'].split('@')[0].lower()) for d in 語.取欄(行們, '空') if d['缺'] == '人' and d['原字']]
    字 = dict(空們)
    性 = lambda w: 字表()['代名詞'].get(w, {}).get('性別')
    for 代 in 帳.未定:
        if 代 not in 字:
            return 成
        前 = [帳.填[號] for 號, w in 空們[:[號 for 號, _ in 空們].index(代)] if (w == 字[代] or (性(w) and 性(w) == 性(字[代]))) and 號 in 帳.填]
        if not 前 or any((x[0].get(代) != 前[-1] for x in 好)):
            return 成
    return 好

def 剛說的那幾樣(問: str, 物: str) -> bool:
    return bool(re.search(f'(?i)\\bof (?:these|those) (?:[a-z]+ )?{re.escape(物)}(?:e?s)?\\b', 問))

def 前面的他是(行們: list, 帳) -> dict:
    import 螺旋語 as 語
    性 = lambda w: 字表()['代名詞'].get(w, {}).get('性別')
    本來有 = {帳.填.get(g[3], g[3]) for g in 帳.事實 if g[0] == '量' and 'x' not in g}
    出, 上 = ({}, {})
    for d in 語.取欄(行們, '空'):
        if d['缺'] != '人' or not (哪種 := 性(d['原字'].split('@')[0].lower())):
            continue
        代, 們 = (d['代號'], {*帳.未定.get(d['代號'], ())})
        if 代 in 帳.填:
            上[哪種] = 帳.填[代]
        elif 上.get(哪種) in 們 and 們 & 本來有 == {上[哪種]}:
            出[代] = 上[哪種]
    return 出

def 本人是(行們: list, 帳) -> dict:
    import 螺旋語 as 語
    本來有 = {帳.填.get(g[3], g[3]) for g in 帳.事實 if g[0] == '量' and 'x' not in g} or {帳.填.get(g[4], g[4]) for g in 帳.事實 if g[0] == '移轉' and g[3] == '外' and ('x' not in g) and (len({帳.填.get(h[3], h[3]) for h in 帳.事實 if h[0] == '移轉' and h[3] != '外'}) == 1)}
    誰的 = {d['代號']: d['值'].lower() for d in 語.取欄(行們, '歸') if d['哪種'] == '誰的'}
    名 = lambda x: 帳.提過[x].字.lower()
    是他的誰 = lambda y, x: 誰的.get(y, '').startswith('代詞 ') or 誰的.get(y) == 名(x) or 誰的.get(x) == 名(y)
    出 = {}
    for d in 語.取欄(行們, '空'):
        們 = {*帳.未定.get(d['代號'], ())}
        if d['缺'] == '人' and d['原字'] and (len(們) > 1) and (們 <= {*帳.提過}) and (len((有 := (們 & 本來有))) == 1) and all((是他的誰(y, x) for x in 有 for y in 們 - 有)):
            出[d['代號']], = 有
    return 出

def 說的是本人(成: list, 行們: list, 帳) -> list:
    for 代, 他 in {**前面的他是(行們, 帳), **本人是(行們, 帳)}.items():
        留 = [x for x in 成 if x[0].get(代) == 他]
        成 = 留 if any((r[0] is not None for _, r in 留)) else 成
    return 成
