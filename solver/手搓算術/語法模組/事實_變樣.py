# -*- coding: utf-8 -*-
import functools
from 事實種類 import 一種, 分不清, 登記

@functools.lru_cache(maxsize=512)
def 同一組樣子(甲: str, 乙: str) -> bool:
    from 詞網帳 import wn
    色 = lambda w: any((h.name() == 'color.n.01' for s in wn.synsets(w, 'n')[:2] for p in s.hypernym_paths() for h in p))
    if 甲 == 乙:
        return False
    from 常識 import 兩半
    return 色(甲) and 色(乙) or 兩半.換得過去(甲, 乙)

def 是樣子(字: str) -> bool:
    from 詞網帳 import wn
    return any((s.pos() in 'as' for s in wn.synsets(字)))

@登記
class 變樣(一種):
    名, 是事件, 重播欄 = ('變樣', True, ('誰', '物品', '條', '值'))

    def 帳格(self, 參):
        return [(參[0], 參[1])]

    def 補(self, 空, f, 看):
        if 空['缺'] != '人' or 空['原字']:
            return None
        換 = 看.帳.填.get
        有 = list(dict.fromkeys((換(p, p) for g in 看.帳.事實 if g[0] in ('量', '移轉') and g[1] != f[1] and ('x' not in g) for p, o in 看.帳格(g) if 換(o, o) == 換(f[4], f[4]))))
        return (有[0], '只有這裡有這種東西') if len(有) == 1 else None

    def 變成(self, f, 看):
        誰, 物, 新, 值 = f[3:7]
        新 = 新.strip('"').lower()
        字 = 看.叫(物).lower().split()
        舊 = [w for w in 字[:-1] if 同一組樣子(w, 新)]
        問 = next((看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' in g), None)
        問物 = [o for _, o in 看.帳格(問) if o in 看.提過] if 問 else []
        if len(舊) > 1:
            raise 分不清(f'{看.叫(物)} 原來是什麼樣子，分不出來')
        if not 舊:
            有 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and (誰, 物) in 看.帳格(g) and ('x' not in g)]
            return [['份', f[1], 有[-1][2] if 有 else f[2], 誰, 物, 新, 值]]
        換成 = lambda o: 看.叫(o).lower().split() == [新 if w == 舊[0] else w for w in 字]
        藍 = next((o for o in 看.提過 if 換成(o)), None)
        if 問物 and (not {*問物} & {物, 藍}):
            return []
        出 = [['移轉', *f[1:3], 誰, '外', 物, 值], *([['移轉', f[1] + '成', f[2], '外', 誰, 藍, 值]] if 藍 else [])]
        for g in 出[1:]:
            看.抄來源(f, g, '變樣')
        return 出
