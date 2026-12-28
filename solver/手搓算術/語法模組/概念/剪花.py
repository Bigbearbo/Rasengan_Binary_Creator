# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 載入

def _字() -> dict:
    return 載入.表('概念/剪花.json')

@lru_cache(None)
def _是剪(w: str) -> bool:
    import 文法部件
    import 詞形
    原 = 詞形.動詞原形(w) or w
    return 原 in _字()['剪'] or any((x in 文法部件.動型(原, False, ())[1] for x in _字()['同一個意思']))

@lru_cache(None)
def _是花(w: str) -> bool:
    import 詞形
    from 常識 import 集合
    單 = 詞形.幹(w) or w
    return 單 != w and 集合.屬於(單, _字()['剪下來就是'], 用候選=False)['值'] == 1

def _長在那裡(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d['型別'] for d in 語.取欄(行, '詞')}
    return '地方' in 詞.values() and (not {'人', '一群人', '容器'} & {*詞.values()})

def 照題(題: str) -> str:
    import 接基本行
    import 詞形
    import 題文正規
    from 詞形通用 import 生
    if 接基本行.中文題(題):
        return 題
    句們, 換過 = (題文正規.切句(題), set())
    for i, s in enumerate(句們[:-1]):
        for m in re.finditer('\\b(?P<動>[a-z]+) (?P<數>\\d+) (?P<樣>(?:[a-z]+ )??)(?P<花>[a-z]+)\\b(?! (?P<後>[a-z]+))?', s):
            後 = re.match(' ([a-z]+)', s[m.end():])
            if not _是剪(m['動']) or not _是花(m['花']) or (後 and 後[1] in _字()['不是剪下來']):
                continue
            前 = [x for x in 句們[:i] if re.search(f"\\b\\d+ (?:[a-z]+ )?{m['花']}\\b", x)]
            if 前 and (not all(map(_長在那裡, 前))):
                continue
            原 = 詞形.動詞原形(m['動']) or m['動']
            換過.add(原)
            態 = '現在三單' if m['動'] != 原 and m['動'].endswith('s') else '過去' if m['動'] != 原 or re.match('(?:He|She|It|[A-Z][a-z]+) $', s[:m.start()]) else '原形'
            句們[i] = re.sub(f"\\b{m['動']}(?= \\d)", 生(_字()['摘'], 'v', 態), s, count=1)
            break
    if 換過 and (not 句們[-1].endswith('.')):
        句們[-1] = re.sub('\\b[a-z]+\\b', lambda m: 生(_字()['摘'], 'v', '原形') if m[0] in 換過 else m[0], 句們[-1])
    return ' '.join(句們)
