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
            出 += [類(部._上位([x])), '一群人' if 部._上位([x]) & set(部.字表()['一群']) else '']
    return tuple(dict.fromkeys((k for k in 出 if k)))

def 候選們(句, 文, 行們):
    return [語.行('候', 號(t), k, '大寫的字' if t.text[0].isupper() else '詞網', '候選們') for t in 文 if 是詞(t) and t.text.isalpha() and (len((們 := 候選(t.text if t.pos_ == 'PROPN' else t.text.lower()))) > 1) for k in 們]

def 替身(字: str, 型: str, 句: str) -> str:
    import 詞形
    們 = 表()['替身']['大寫' if 字[:1].isupper() else '小寫'].get(型)
    if not 們:
        raise ValueError(f'基本讀者：沒有「{型}」的替身（基本/登記.json 替身）')
    新 = next((x for x in 們 if x.lower() not in 句.lower()), 們[0])
    if 字[:1].islower() and (詞形.幹(字) or 字) != 字:
        return 新 + ('es' if 新.endswith(('x', 's', 'ch', 'sh')) else 's')
    return 新
