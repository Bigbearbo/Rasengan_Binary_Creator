# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 表() -> dict:
    return json.loads(Path(__file__).with_name('結果.json').read_text(encoding='utf-8'))

def 原字(字: str) -> str:
    低 = 字.lower()
    return 低[:-2] if 低.endswith('ly') else 低

@lru_cache(1)
def 對錯字() -> frozenset:
    果 = 表()['事']['考題']['結果']
    return frozenset((w for 樣 in ('對', '錯') for w in 果[樣] if w != 'miss'))

def 對錯的另一邊(字: str) -> frozenset:
    果 = 表()['事']['考題']['結果']
    return frozenset((w for 甲, 乙 in (('對', '錯'), ('錯', '對')) if 字.lower() in 果[甲] and 字.lower() != 'miss' for w in 果[乙] if w != 'miss'))

def 哪一種(動: str, 物: str) -> list:
    import 詞形
    *前, 末 = str(物).strip('"').replace('·', ' ').lower().split() or ['']
    末, 出 = (原字(末) if 原字(末) in 對錯字() else 末, [])
    if 動 == 'miss' and 末 in 對錯字():
        return [('考題', 樣) for 樣, 們 in 表()['事']['考題']['結果'].items() if 動 in 們]
    for 事, 卡 in 表()['事'].items():
        if 末 in 對錯字():
            出 += [(事, 樣) for 樣, 們 in 卡['結果'].items() if 末 in 們 and (not 前 or (前[-1:] and (詞形.幹(前[-1]) or 前[-1]) in 卡['東西']))]
        elif not 末 or (詞形.幹(末) or 末) in 卡['東西']:
            出 += [(事, 樣) for 樣, 們 in 卡['結果'].items() if 動 in 們] or [(事, '全部')] * (bool(末) and 動 in 卡['全部'])
    return 出

def 哪一種名詞(物: str) -> list:
    import 詞形
    末 = (str(物).lower().split() or [''])[-1]
    return [(事, 樣) for 事, 卡 in 表()['事'].items() for 樣, 們 in 卡.get('名詞', {}).items() if (詞形.幹(末) or 末) in 們]

def 在說(題: str) -> str:
    import re
    import 詞形
    字們 = {x for w in re.findall('[a-z]+', 題.lower()) for x in (w, 詞形.幹(w) or w, 詞形.動詞原形(w) or w)}
    for 事, 卡 in 表()['事'].items():
        if 字們 & {*卡['東西']} and 字們 & {*卡['全部']} and 字們 & {w for 們 in 卡['結果'].values() for w in 們}:
            return 事
    return ''
