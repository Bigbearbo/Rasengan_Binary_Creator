# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import namedtuple
from functools import lru_cache
動作 = namedtuple('動作', '原 手上 東西 自己 成對 哪種')
_在哪 = {'交出去': '在別人那', '用錢換出去': '在別人那', '用掉': '沒了', '放': '在放的地方', '拿到': '在他那', '用錢換進來': '在他那', '做出': '在他那'}

@lru_cache(4096)
def 看(原: str, 小詞: tuple=()) -> 動作:
    import 字義
    import 移轉字
    import 文法部件
    原 = 原.lower()
    片 = next((f'{原} {x}' for x in 小詞 if 文法部件.動向(f'{原} {x}') or 字義.進出方向(f'{原} {x}')), 原)
    類 = 文法部件.動型(原, 小詞=小詞)[0]
    手上 = 文法部件.動向(片) or ('得' if 類 in 文法部件._得的 else '失' if 類 in 文法部件._失的 else '')
    if 原 in 移轉字.字['放進去'] or 類 == '放':
        手上, 類 = ('看情況', '放')
    自己 = {'得': '進來', '失': '離開'}.get(字義.進出方向(片), '')
    成對 = tuple(dict.fromkeys((b for 甲, 乙 in 移轉字.字['成對'] for a們, b們 in ((甲, 乙), (乙, 甲)) if 片 in a們 or 原 in a們 for b in b們)))
    return 動作(片, 手上, _在哪.get(類, ''), 自己, 成對, 類)

def 漏了哪張() -> list:
    import 字義
    import 移轉字
    import 文法部件
    出 = []
    for 原 in sorted({*移轉字.地方字('自己來'), *移轉字.地方字('自己走')}):
        該, 有 = ('得' if 原 in 移轉字.地方字('自己來') else '失', 字義.進出方向(原))
        if 原 in 移轉字.地方字('自己來') and 原 in 移轉字.地方字('自己走'):
            continue
        if 有 != 該:
            出.append((原, f"在那裡的表說{該}，自己進出的表{('說' + 有 if 有 else '沒有')}"))
    for 原 in 移轉字.字['放進去']:
        if 文法部件.動型(原)[0] != '放':
            出.append((原, f'放進去的表有，動型說是 {文法部件.動型(原)[0]}'))
    for 甲, 乙 in 移轉字.字['成對']:
        for w in (*甲, *乙):
            if not 看(w).手上 and (not 看(w).自己) and (not 看(w.split()[0], tuple(w.split()[1:])).自己):
                出.append((w, '成對的表有，不知道是多了還少了'))
    return 出
