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

@lru_cache(4096)
def 會做出東西(原形: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('make.v.03', 'create_from_raw_material.v.01', 'create_by_mental_act.v.01') for s in wn.synsets(原形, 'v')[:3] for p in s.hypernym_paths() for h in p))

@lru_cache(4096)
def 是作品(物: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('creation.n.02', 'communication.n.02', 'representation.n.02') for s in wn.synsets(物, 'n')[:3] for p in s.hypernym_paths() for h in p))

@lru_cache(4096)
def 做出來的(原形: str, 物: str) -> bool:
    from 詞網帳 import wn
    有上位 = lambda 們, 名: any((h.name() in 名 for s in 們 for p in s.hypernym_paths() for h in p))
    if 原形 in ('take', 'shoot', 'capture', 'record', 'draw'):
        圖 = ('picture.n.01', 'photograph.n.01', 'drawing.n.01', 'painting.n.01')
        影 = ('video_recording.n.01', 'movie.n.01', 'video.n.01')
        聲 = ('song.n.01', 'recording.n.01', 'sound_recording.n.01')
        類 = 圖 + ('drawing.n.02', 'artwork.n.01') if 原形 == 'draw' else 圖[:2] + 影
        if 原形 == 'record':
            類 += 聲
        return 有上位(wn.synsets(物, 'n')[:3], 類)
    from 概念 import 場合動詞
    if 場合動詞.照字(原形, 物) == '失':
        return False
    做 = ('make.v.03', 'create_from_raw_material.v.01', 'create_by_mental_act.v.01')
    return 會做出東西(原形) and (是作品(物) or (有上位(wn.synsets(原形, 'v')[:1], 做) and 有上位(wn.synsets(物, 'n')[:1], ('artifact.n.01',))))

@lru_cache(4096)
def 是一組的成員(物: str, 處: str) -> bool:
    from 詞網帳 import wn
    成員 = {詞.rsplit('_', 1)[-1] for s in wn.synsets(處, 'n')[:3] for m in s.member_meronyms() for 詞 in m.lemma_names()}
    return 物 in 成員

@lru_cache(4096)
def 只說怎麼做(字: str) -> bool:
    import re
    from 詞網帳 import wn
    義們 = wn.synsets(字.lower().replace('-', ''), 'r')
    if not 義們:
        return False
    說 = 義們[0].definition()
    return bool(re.match('(?:in an? [a-z ]*(?:manner|way|fashion)|with(?:out)? |at a steady)', 說)) and (not re.search('\\b(?:others?|equal|times?|half|number|amount)\\b', 說))
