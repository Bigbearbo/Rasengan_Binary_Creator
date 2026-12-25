# -*- coding: utf-8 -*-
from functools import lru_cache
import 螺旋語 as 語
from 基本.共用 import 號, 是詞, 表

@lru_cache(maxsize=4096)
def 候選(字: str) -> tuple:
    import 文法部件 as 部
    from 詞網帳 import wn
    出, 型表, 低 = ([], 部.字表()['型別'], 字.lower())
    類 = lambda 上: next((k for k in 部.字表()['主型先後'] if k in 型表 and 上 & set(型表[k])), '')
    義們 = 部._義(低)
    專 = [set(部._上位(x.instance_hypernyms())) for x in 義們 if x.instance_hypernyms()]
    通 = [x for x in 義們 if not x.instance_hypernyms()]
    if 字[:1].isupper():
        出 += [] if any((部._上位([x]) & set(表()['星期往上查']) for x in 通)) else ['人']
        出 += ['地方'] if any((上 & set(表()['地名往上查']) for 上 in 專)) else []
        通 = [x for x in 通 if 部._上位([x]) & set(表()['月份星期往上查'])]
    次 = [sum((l.count() for l in x.lemmas() if l.name().lower() in (低, x.name().split('.')[0]))) for x in 通]
    for i, x in enumerate(通[:5]):
        if i == 0 or sum(次) < 5 or 次[i] * 10 >= sum(次):
            出 += [類(部._上位([x])), '一群人' if 部._上位([x]) & set(部.字表()['一群']) else '', '活動' if 部._上位([x]) & set(表()['活動往上查']) else '']
    出 += [k for k, 們 in 配()['也是'].items() if k != '說明' and 低 in 們.split()]
    return tuple(dict.fromkeys((k for k in 出 if k)))

@lru_cache(maxsize=4096)
def 各類(字: str) -> dict:
    import 文法部件 as 部
    型表, 出 = (部.字表()['型別'], {k: [] for k in 候選(字)})
    for x in 部._平常的義(字):
        上 = 部._上位([x])
        k = next((k for k in 部.字表()['主型先後'] if k in 型表 and 上 & set(型表[k])), '一群人' if 上 & set(部.字表()['一群']) else '')
        if k in 出:
            出[k].append(x)
    return 出

@lru_cache(maxsize=4096)
def 有過(字: str, 型: str) -> bool:
    import 文法部件 as 部
    要 = set(部.字表()['型別'].get(型, ()))
    return any((部._上位([x]) & 要 for x in 部._義(字)))

@lru_cache(maxsize=1024)
def 也是身體(字: str) -> bool:
    import 文法部件 as 部
    return any(('body_part.n.01' in 部._上位([x]) for x in 部._義(字)))

@lru_cache(maxsize=1)
def 配() -> dict:
    import json
    from pathlib import Path
    表 = json.loads((Path(__file__).resolve().parents[1] / '常識' / '動作配什麼.json').read_text(encoding='utf-8'))
    return {k: {動: 型 for 型, 們 in v.items() for 動 in 們.split()} if k in ('受', '主', '帶', '載人的', '裝活的') else {動: {型 for 型, 們 in v.items() if 型 != '說明' and 動 in 們.split()} for 們 in v.values() for 動 in 們.split()} if k == '不接' else v for k, v in 表.items()}

@lru_cache(maxsize=4096)
def 配動詞(格: str, 做: str):
    from 詞網帳 import wn
    表 = 配().get(格, {})
    if 做 in 表 or 格 not in ('受', '不接'):
        return 表.get(做)
    return next((表[w] for x in wn.synsets(做, 'v')[:1] for w in x.lemma_names() if w in 表), None)

def _不成個(義) -> bool:
    import 文法部件 as 部
    return 義.lexname() == 'noun.substance' or 'meat.n.01' in 部._上位([義])

@lru_cache(maxsize=4096)
def 成個(字: str, 型: str) -> str:
    次 = lambda x: sum((l.count() for l in x.lemmas() if l.name().lower() == 字))
    義們 = 各類(字).get(型, [])
    們 = [_不成個(x) for x in [x for x in 義們 if 次(x)] or 義們]
    if 配()['只有單數'].get(字) == 型:
        return '不能數'
    return '能數' if not any(們) else '不能數' if all(們) else '都有'

@lru_cache(maxsize=4096)
def 平常就是(字: str) -> str:
    import 文法部件 as 部
    if (補 := 部._平常是(字)):
        return 補
    次 = {k: sum((l.count() for x in v for l in x.lemmas() if l.name().lower() == 字)) for k, v in 各類(字).items()}
    首 = 部.主型(字) if not any(次.values()) else max(次, key=次.get, default='')
    別 = {k: v for k, v in 次.items() if k != 首}
    if 首 in 次 and 次[首] >= 4 and (次[首] >= 4 * sum(別.values())):
        return 首
    return 首 if 首 in 次 and 次[首] >= sum(別.values()) and (set(別) <= set(配()['不算兩種'].get(首, '').split())) else ''

def 候選們(句, 文, 行們):
    import 詞形
    return [語.行('候', 號(t), k, '大寫的字' if t.text[0].isupper() else '詞網', '候選們') for t in 文 if 是詞(t) and t.text.isalpha() and (len((們 := 候選(t.text if t.pos_ == 'PROPN' else 詞形.幹(t.text.lower()) or t.text.lower()))) > 1) for k in 們]

def 替身(字: str, 型: str, 句: str) -> str:
    import 詞形
    們 = 表()['替身']['大寫' if 字[:1].isupper() else '小寫'].get(型)
    if not 們:
        raise ValueError(f'基本讀者：沒有「{型}」的替身（基本/登記.json 替身）')
    新 = next((x for x in 們 if x.lower() not in 句.lower()), 們[0])
    if 字[:1].islower() and (詞形.幹(字) or 字) != 字:
        return 新 + ('es' if 新.endswith(('x', 's', 'ch', 'sh')) else 's')
    return 新
