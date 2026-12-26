# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 事實種類
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 拿, 攤, 登記
_無 = '無'

def _先後(f):
    return tuple((int(x) for x in re.findall('\\d+', f[1])))

def _都(看):
    return [看.換(f, 看.帳.填) for f in 看.帳.事實]

def _單(字: str) -> str:
    from 尺寸句 import _單數
    return '' if 字 == _無 else 'dollar' if 字 == '$' else _單數(字.lower().replace('·多', '').replace('_', ' '))

def _哪類(單位: str) -> str:
    from 單位換算 import 數後單位
    from 基本.查 import 查行
    return 查行.量什麼(數後單位(_單(單位))) if 單位 != _無 else ''

def _正名(單位: str) -> str:
    from 基本.查 import 查行
    from 單位換算 import 數後單位
    return 查行.正名(數後單位(_單(單位))) if _哪類(單位) else ''

def _何時(f) -> str:
    質 = 性質(f)
    return {'原': '起初', '現': '現在', '過': '過去'}.get(質.get('那時'), '') or ('時:' + 質['何時'].strip('"').lower() if 質.get('何時') else '')

def _原問句(看) -> str:
    return next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')

def _是那種(甲: str, 乙: str, 看) -> bool:
    import 是誰的
    return 甲 in 看.提過 and 乙 in 看.提過 and (甲 != 乙) and any((是誰的.算在裡面(x, y, 看.提過) for x, y in ((甲, 乙), (乙, 甲))))

def _詞們(字: str) -> list:
    from 尺寸句 import _單數
    return [_單數(w) for w in re.findall('[a-z]+', 字.lower()) if w not in ('the', 'a', 'an', 'of', 'in', 'is', 'are', 'was', 'at', 'by', '自己')]

def _本來叫(號: str, 看) -> str:
    from 概念.升降 import 早晚
    if 號 not in 看.提過:
        return 號
    if 看.叫(號).lower() == 'number':
        個 = list(dict.fromkeys((g[3] for g in _都(看) if g[0] == '量值' and g[5] == '個數')))
        return 個[0] if len(個) == 1 else 號
    頭, _, 後 = 看.叫(號).partition(' ')
    中 = [h for h, x in 看.提過.items() if x.字.lower() == 後.lower()] if 後 and 早晚(頭) else []
    return 中[0] if len(中) == 1 else 號

def _拆時候(名: str) -> tuple:
    from 到哪 import _是時間, _第幾
    頭, _, 後 = 名.partition(' ')
    return (頭.lower(), 後) if 後 and _是時間(頭.lower()) and (not _第幾(頭)) else ('', 名)

class _格:

    def __init__(self, f, 看):
        self.f, self.時, 名 = (f, _何時(f), f[0])
        self.變 = 名 == '升降'
        self.哪種 = '' if self.變 else f[5] if 名 == '量值' else ''
        if 名 in ('量值', '升降'):
            self.量, self.誰, self.單, self.值 = (f[3], f[4], *(f[7:9] if self.變 else f[6:8]))
            self.單 = 看.叫(self.單) if self.單 in 看.提過 else self.單
            self.向, self.型 = f[5:7] if self.變 else ('', '')
        elif 名 == '尺寸':
            self.量, self.誰, self.哪種, self.單, self.值 = (f[3], _無, f[4], f[5], f[6])
        else:
            self.量, self.誰, self.哪種, self.單, self.值 = (f[3], _無, '重', 看.叫(f[4]), f[5])
        self.量 = _本來叫(self.量, 看)
        if self.量 in 看.提過 and 看.提過[self.量].類 not in ('人', '動物'):
            頭, 名 = _拆時候(看.叫(self.量))
            前, _, 主 = 名.partition(' of ')
            名 = 前 if self.誰 in 看.提過 and 主.lower() == 看.叫(self.誰).lower() else 名
            self.量 = next((h for h, x in 看.提過.items() if _拆時候(x.字)[1].lower() == 名.lower()), self.量)
            self.時 = self.時 if self.時.startswith('時:') or not 頭 else '時:' + 頭
        if self.誰 != _無 and self.量 in 看.提過:
            import 同名
            底 = 同名.底名(看.叫(self.量))
            self.量 = next((h for h, x in 看.提過.items() if 同名.底名(x.字) == 底), self.量)

    @property
    def 名們(self) -> set:
        return {self.量, self.誰} - {_無}

def _是格(f, 看) -> bool:
    if f[0] == '量值' and f[5] == '各個':
        return False
    return f[0] in ('量值', '升降', '尺寸') or (f[0] == '量' and (not 性質(f)) and (_哪類(看.叫(f[4])) == '重量') and (' of ' not in 看.叫(f[4])))

def _剪接(f, 看):
    if f[0] != '移轉' or (f[3] == '外') == (f[4] == '外') or _哪類(看.叫(f[5])) != '長度' or (' of ' in 看.叫(f[5])):
        return None
    全 = _都(看)
    長的 = {g[3] for g in 全 if g[0] == '尺寸' and _哪類(g[5]) == '長度'}
    if len(長的) != 1 or any((g[0] == '量' and g[4] == f[5] for g in 全)) or ((手 := (f[3] if f[4] == '外' else f[4])) not in 長的 and 看.提過.get(手) is not None and (看.提過[手].類 != '人')):
        return None
    return ['升降', f[1], f[2], 長的.pop(), _無, '降' if f[4] == '外' else '升', '差', 看.叫(f[5]), f[6]]

def 換變多少(問句: str, 單位: str='') -> list:
    import 詞形
    import 問句還原
    句, 量 = (問句.strip().rstrip('?').strip(), "((?:the |a |an |his |her |its |their |[A-Z][a-z]+'s )?[A-Za-z][a-z' ]*?)")
    大 = lambda s: s[0].upper() + s[1:]
    if (m := re.fullmatch(f'(?i:by )?(?i:how) (?:much|many ([a-z]+)) did {量} ([a-z]+)(?: (up|down))?( by)?', 句)) and 詞形.動詞原形(m[3]) == m[3]:
        動, 量, 位 = (問句還原._形('did', m[3]) + (' ' + m[4] if m[4] else ''), m[2], m[1])
    elif (m := re.fullmatch(f'(?i:by how) (?:much|many ([a-z]+)) (was|were) {量} ([a-z]+)', 句)) and 詞形.動詞原形(m[4]) != m[4]:
        動, 量, 位 = (f'{m[2]} {m[4]}', m[3], m[1])
    elif (m := re.fullmatch(f'(?i:what (?:is|was)) the (increase|decrease|rise|drop|fall) in {量}', 句)):
        動, 量, 位 = (問句還原._形('did', m[1]), m[2] if re.match("(?i)(?:the|his|her|its|their|[A-Z][a-z]+'s) ", m[2]) else 'the ' + m[2], None)
    else:
        return []
    return [f"{大(量)} {動} by x{(' ' + (位 or 單位) if 位 or 單位 else '')}."]

def _格們(看, 事們=None) -> list:
    格們 = sorted((_格(g, 看) for f in (_都(看) if 事們 is None else 事們) for g in [_剪接(f, 看) or f] if _是格(g, 看)), key=lambda g: _先後(g.f))
    for k, g in enumerate(格們):
        們 = {x.誰 for x in 格們[:k] if x.量 == g.量} - {_無}
        if g.誰 == _無 and len(們) == 1:
            g.誰 = 們.pop()
    return 格們

def _說的是一堆(f, 看) -> bool:
    if f[0] != '升降' or any((g[0] in ('量值', '尺寸') for g in _都(看))):
        return False
    if f[6] == '倍' and (f[4] == _無 and (f[3] not in 看.提過 or 看.提過[f[3]].類 == '未定') or _就是手上那堆(f, 看)):
        return True
    return f[8] != 'x' and (f[6] in ('成', '倍') or (f[6] in ('差', '到', '沒說') and f[7] == _無)) and _是幾個(f[3], 看)

def _就是手上那堆(f, 看) -> bool:
    import 事實_變倍
    from 概念 import 升降 as 概
    名, 有 = (看.叫(f[3]).lower(), 事實_變倍.誰有(看, 除=f[1]))
    if f[4] != _無 and 名 not in 概.總稱() and (名 != 'number'):
        return any((p == f[4] and (看.叫(o).lower().split()[-1] in 概.記的是(名) or 看.叫(o).lower()[:4] == 名[:4] or 看.同類(f[3], [o])) for p, o in 有))
    return f[4] != _無 or 名 in 概.總稱() or any((f[3] in (p, o) or 看.同類(f[3], [o]) for p, o in 事實_變倍.誰有(看, 除=f[1])))

def _扯得上(甲: str, 乙: str, 看) -> bool:
    if 甲 not in 看.提過 or 乙 not in 看.提過 or 甲 == 乙:
        return True
    x, y = (看.提過[甲], 看.提過[乙])
    活的 = ('人', '組織', '動物')
    return '未定' in (x.類, y.類) or (x.類 in 活的 and y.類 in 活的) or x.字.lower()[:4] == y.字.lower()[:4] or bool(看.同類(甲, [乙]) or 看.同類(乙, [甲]))

def _是幾個(號: str, 看) -> bool:
    import 事實_變倍
    import 詞形
    from 概念 import 升降 as 概
    if 號 not in 看.提過:
        return False
    字 = 看.叫(號).lower()
    from 概念 import 行成事實
    return 行成事實.是一群(字) or 字 in {*概.總稱(), 'number', 'count', 'total', 'amount'} or 詞形.幹(字) in 概.總稱() or any((o == 號 for _, o in 事實_變倍.誰有(看)))

def _裝的(f, 看):
    import 事實_容量
    import 事實_變倍
    import 換成問的單位
    if f[0] != '升降' or f[6] != '差':
        return None
    有 = dict.fromkeys([*事實_變倍.誰有(看, 除=f[1]), *(x for g in _都(看) for x in 事實_容量.當作有(g, 看))])
    裡 = [(p, o) for p, o in 有 if p == f[3] and ' of ' in 看.叫(o)]
    return 裡[0] if len(裡) == 1 and 換成問的單位.倍(看.叫(裡[0][1]).split(' of ')[0], 看.叫(f[7])) == 1 else None

def _一直在變(誰, 單位, 看):
    們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '做流') if g[3] == 誰 and _單(看.叫(g[5])) == _單(單位)]
    return 們[0] if len(們) == 1 else None

def _另一個(甲: str, 乙: str) -> bool:
    import 同名
    return 同名.底名(甲) == 同名.底名(乙)

def _屬性(g, 看) -> str:
    from 概念.大小 import _種
    字 = 看.叫(g.量).split()[-1].lower() if g.量 in 看.提過 else ''
    return '重' if 字 == 'weight' else _種(字) or '' if 字 else ''

def _說的是它(甲, 乙, 看) -> bool:
    if 甲.誰 != 乙.量 or 甲.量 not in 看.提過:
        return False
    種 = _屬性(甲, 看)
    return bool(種) and (乙.哪種 == 種 or (乙.變 and _哪類(乙.單) == ('重量' if 種 == '重' else '長度')))

def _併叫法(問, 問名: str, 格們: list, 看) -> list:
    名 = {g.量: 看.叫(g.量).lower() for g in [*格們, 問] if g.量 in 看.提過}
    if not 問名:
        return 格們
    長們 = {k for k, v in 名.items() if any((v.endswith(' ' + w) and (not _另一個(v, w)) for w in 名.values())) and (k == 問.量 or v.endswith(' ' + 問名))}
    if len(長們) != 1:
        return 格們
    長 = 長們.pop()
    短們 = {k for k, v in 名.items() if k != 長 and 名[長].endswith(' ' + v)}
    if any((g.量 in 短們 and (not g.變 or g.誰 != _無) for g in 格們)) or (長 == 問.量 and (not any((g.量 == 長 for g in 格們)))):
        return 格們
    for g in 格們:
        if g.量 in 短們 or g.量 == 長:
            g.量 = 問.量
        if g.誰 in 短們 or g.誰 == 長:
            g.誰 = 問.量
    return 格們

def _同一個(問, 格們, 看) -> list:
    類, 問名 = (_哪類(問.單), 看.叫(問.量).lower() if 問.量 in 看.提過 else '')
    格們 = _併叫法(問, 問名, 格們, 看)
    for g in 格們:
        if g.變 and g.誰 == _無 and (種 := _屬性(g, 看)) and (not any((x.量 == g.量 and (not x.變) for x in 格們))):
            們 = {x.量 for x in 格們 if x.哪種 == 種}
            if len(們) == 1:
                g.誰 = 們.pop()
            elif 們 & 問.名們:
                raise 分不清(f'{看.叫(g.量)} 變了，是誰的沒說')
    for g in 格們:
        名 = 看.叫(g.量).lower() if g.量 in 看.提過 else ''
        if 問名 and 名 and (g.量 != 問.量) and (not _另一個(名, 問名)) and (名.endswith(' ' + 問名) or 問名.endswith(' ' + 名)):
            頭 = min(名, 問名, key=len)
            if len({看.叫(h.量).lower() for h in [*格們, 問] if h.量 in 看.提過 and 看.叫(h.量).lower().endswith(' ' + 頭)}) == 1:
                舊 = g.量
                主 = {h.誰 for h in 格們 if h.量 in 看.提過 and 看.叫(h.量).lower().endswith(頭)} - {_無}
                for h in 格們:
                    h.量, h.誰 = (問.量 if h.量 == 舊 else h.量, 問.量 if h.誰 == 舊 else h.誰)
                g.誰 = 主.pop() if g.誰 == _無 and len(主) == 1 and g.變 and (問.量 not in 主) else g.誰
                continue
            raise 分不清(f'{名} 和 {問名} 是不是同一個，沒說')
    是它 = lambda g: g.量 == 問.量 or _說的是它(問, g, 看) or _說的是它(g, 問, 看)
    格們 = [g for g in 格們 if 是它(g) or '空' in g.量 + g.誰]
    格們 = [g for g in 格們 if not (類 and _哪類(g.單)) or _哪類(g.單) == 類]
    if any(('空' in x for g in 格們 for x in g.名們 if g.變 or g.量 == 問.量)):
        raise 分不清('變的是哪一個量，沒說清楚')
    格們 = [g for g in 格們 if '空' not in g.量 and 是它(g)]
    主們 = {g.誰 for g in 格們 if g.量 == 問.量 and g.誰 != _無}
    if len(主們) > 1 or (問.誰 != _無 and 主們 and (問.誰 not in 主們)):
        if 問.誰 == _無:
            raise 分不清('好幾個人或地方都有這個量，問的是哪一個沒說')
        if any((g.誰 == _無 and g.量 == 問.量 for g in 格們)):
            raise 分不清('有一句沒說是誰的')
        格們 = [g for g in 格們 if g.誰 == 問.誰 or g.量 == 問.誰]
    種們 = {g.哪種 for g in 格們} - {'', '自己', '個數'}
    if len(種們) > 1:
        if any((g.變 for g in 格們)) or not 問.哪種 or 問.哪種 == '自己':
            raise 分不清('高、長都說了，變的是哪一個沒說')
        格們 = [g for g in 格們 if g.哪種 == 問.哪種]
    if len({_正名(g.單) or _單(g.單) for g in [*格們, 問]} - {'', 'x'}) > 1:
        raise 分不清('單位不一樣，還不會換')
    return sorted(格們, key=lambda g: _先後(g.f))

def _另外寫的(量, 值, 看) -> bool:
    import 分開說
    if 量[0] != '量' or 值[0] != '量值' or 值[3] not in 看.提過:
        return False
    句號 = lambda f: int(f[1][1:].split('.')[0].split('裡')[0])
    頭 = lambda x: 看.叫(x).lower().partition(' of ')[0]
    if any((g[0] == '升降' and g[3] != 值[3] and (頭(g[3]) == 頭(值[3])) for g in 看.帳.事實 if g[3] in 看.提過)):
        return False
    return 看.叫(值[3]).lower().partition(' of ')[0] in 分開說._裡面的是() and 句號(量) == 句號(值) + 1 and (str(量[5]) in map(str, 值)) and (看.換(量, 看.帳.填)[3] == 看.換(值, 看.帳.填)[4] or 看.叫(看.換(量, 看.帳.填)[3]).lower() == 看.叫(看.換(值, 看.帳.填)[4]).lower())

class _串:

    def __init__(self, 格們):
        self.值, self.時 = ([None], [set()])
        self.步 = []
        self.說過 = False
        組們 = []
        for g in 格們:
            前 = 組們[-1] if 組們 else []
            if g.變 and 前 and 前[0].變 and ((_先後(前[0].f)[0], 前[0].向) == (_先後(g.f)[0], g.向)) and (g.型 not in {x.型 for x in 前}):
                前.append(g)
            else:
                組們.append([g])
        for k, 組 in enumerate(組們):
            if 組[0].變:
                self._變(組)
            else:
                self._是(組[0], any((x[0].變 for x in 組們[k:])))
        self._推()

    def _填(self, i, 值) -> None:
        if self.值[i] not in (None, 值):
            raise 分不清('同一個時候說了兩個值')
        self.值[i] = 值

    def _走一步(self, 步, 時='') -> None:
        self.步.append(步)
        self.值.append(None)
        self.時.append({時} if 時 else set())

    def _變(self, 組) -> None:
        有 = {g.型: g for g in 組}
        時 = 組[0].時
        if 時 == '起初':
            raise 分不清('什麼時候變的，沒說清楚')
        if '從' in 有:
            self._填(len(self.值) - 1, F(有['從'].值))
            if '到' in 有 and 有['到'].時 != 有['從'].時:
                self.時[-1] |= {有['從'].時} if 有['從'].時.startswith('時:') else set()
                時 = 有['到'].時
        主 = 有.get('差') or 有.get('成') or 有.get('倍') or 有.get('到') or 有.get('沒說')
        if 主 is None:
            raise 分不清('只說從多少變起')
        self._走一步((主.向, 主.型, F(主.值) if 主.型 in ('差', '成', '倍') else None), 時 if 時.startswith('時:') else '')
        if '到' in 有:
            self._填(len(self.值) - 1, F(有['到'].值))
        self.說過 = False

    def _是(self, g, 後面還變) -> None:
        值, 時 = (F(g.值), g.時)
        if 時 == '起初':
            self._填(0, 值)
            self.時[0].add(時)
            return
        if 時 == '現在' and 後面還變 and (not self.步):
            raise 分不清('現在的值寫在變化前面，是變之前還是之後沒說')
        if 時 == '過去' and self.步 and (self.步[-1][1] != '另說'):
            raise 分不清('是變之前還是變之後的，沒說')
        if 時.startswith('時:') and self.說過 and self.時[-1] and (時 not in self.時[-1]):
            self._走一步(('', '另說', None), 時)
        elif 時 == '現在' and self.時[-1] & {'起初', '過去'}:
            self._走一步(('', '另說', None), 時)
        elif 時.startswith('時:') or (時 == '過去' and (not self.步)):
            self.時[-1].add(時)
        self._填(len(self.值) - 1, 值)
        self.說過 = True

    def _推(self) -> None:
        for _ in range(len(self.步) + 1):
            for i, (向, 型, 多) in enumerate(self.步):
                甲, 乙 = (self.值[i], self.值[i + 1])
                號 = 1 if 向 == '升' else -1
                if 型 == '差':
                    if 甲 is not None:
                        self._填(i + 1, 甲 + 號 * 多)
                    elif 乙 is not None:
                        self._填(i, 乙 - 號 * 多)
                elif 型 in ('成', '倍') and (比 := (多 if 型 == '倍' else 1 + 號 * 多)) > 0:
                    if 甲 is not None:
                        self._填(i + 1, 甲 * 比)
                    elif 乙 is not None:
                        self._填(i, 乙 / 比)
        for i, (向, _, _) in enumerate(self.步):
            甲, 乙 = (self.值[i], self.值[i + 1])
            if 向 in ('升', '降') and None not in (甲, 乙) and ((乙 - 甲) * (1 if 向 == '升' else -1) <= 0):
                raise 分不清('說升卻變少，或說降卻變多')

    def 差(self, i):
        向, 型, 多 = self.步[i]
        if 型 == '差':
            return 多 if 向 == '升' else -多
        return None if None in self.值[i:i + 2] else self.值[i + 1] - self.值[i]

class _升降類(一種):
    整句歸我 = True

    def 可寫(self, 文們):
        return {_無, '升', '降', '變', '差', '成', '倍', '到', '從', '沒說', '自己', '個數', '各個', '長', '寬', '高', '重', '邊'}

    def 旁邊的人(self, 參, 代):
        return [p for p in 參[:2] if p not in (代, _無)] if 代 in 參 else None

    def 補(self, 空, f, 看):
        if 空['缺'] == '數' and 空['原字']:
            from 概念.升降 import 幾倍
            字 = 空['原字'].split('@')[0]
            return (值, f'{字} 就是 {值} 倍') if (值 := 幾倍(字)) else None
        if 空['代號'] == f[4] and 空['原字'].split('@')[0].lower() == 'its':
            們 = list(dict.fromkeys((g.量 if g.誰 == _無 else g.誰 for g in _格們(看) if g.f[1] != f[1] and (not g.量.startswith('空')) and (not g.誰.startswith('空')))))
            return (們[0], '量過的只有這一樣') if len(們) == 1 else None
        if 空['代號'] != f[3]:
            return None
        單 = _格(f, 看).單
        格們 = [g for g in _格們(看) if g.f[1] != f[1] and (not g.量.startswith('空')) and (單 == _無 or g.單 == _無 or _單(g.單) == _單(單))]
        字 = 空['原字'].split('@')[0].lower()
        if 字 not in ('it', ''):
            return None
        中 = list(dict.fromkeys(((g.量, g.誰) for g in 格們)))
        if not 中 and 單 == _無:
            import 事實_變價
            if (有價 := 事實_變價.有價的(看)):
                return (有價[0], '講過多少錢的只有這一樣') if len(有價) == 1 else (None, '變的是哪一樣的價錢，沒說清楚')
        if not 中 and 字 == '' and (_哪類(單) == '長度') and (len((整 := {f2[4] for f2 in _都(看) if f2[0] == '量' and f2[4] in 看.提過 and (' of ' in 看.叫(f2[4])) and (_正名(看.叫(f2[4]).split(' of ')[0]) == _正名(單))})) == 1):
            return (整.pop(), '只說過這一樣有幾公分')
        if len({量 for 量, _ in 中}) != 1 or len({誰 for _, 誰 in 中} - {_無}) > 1:
            return (None, '變的是哪一個量，沒說清楚') if 中 else None
        return (中[0][0], '講過多少的只有這一個量')

    def 接手(self, 要, 事們, 看):
        return 要[0] in ('量值', '升降') or self._問它(要, 看) is not None

    @staticmethod
    def _問它(問, 看):
        if 問[0] == '尺寸' and any((f[0] in ('量值', '升降') or _剪接(f, 看) for f in 看.事們)):
            return _格(問, 看)
        if 問[0] != '量':
            return None
        if ' of ' in 看.叫(問[4]) and any((f[0] == '升降' or _剪接(f, 看) for f in 看.事們)):
            單, _, 物 = 看.叫(問[4]).lower().partition(' of ')
            們 = [g for g in _都(看) if g[0] == '尺寸' and _正名(g[5]) == _正名(單) != '' and (_單(看.叫(g[3]).split(' of ')[-1]) == _單(物))]
            if len({g[3] for g in 們}) == 1 and '剩下' in 看.問法:
                q = _格(們[0], 看)
                q.f, q.值, q.時 = (問, 'x', '現在')
                return q
        if _是格(問, 看):
            return _格(問, 看) if any((f[0] in ('量值', '升降') for f in 看.事們)) else None
        for g in _格們(看, 看.事們):
            if g.變 and g.量 == 問[3] and (g.單 != _無) and (_單(g.單) == _單(看.叫(問[4]))):
                q = _格(['升降', *問[1:3], g.量, g.f[4], '變', '到', g.f[7], 'x'], 看)
                q.f, q.變, q.時 = (問, False, '現在' if 問[2] == '現在' else '起初' if 問[2] == '起初' else '')
                return q
            if g.f[0] == '量值' and (g.哪種 == '個數' and g.量 == 問[4] or (g.誰 == 問[3] and g.單 != _無 and (_單(g.單) == _單(看.叫(問[4]))))):
                q = _格(g.f, 看)
                q.f, q.值, q.時 = (問, 'x', '現在' if 問[2] == '現在' else '起初' if 問[2] == '起初' else '')
                return q
        return None

    def 有得問(self, 行們):
        import 看表
        帳 = 看表.指揮帳(行們)
        們 = [f[6 if f[0] == '量值' else 7] for f in 帳.事實 if f[0] in ('量值', '升降')]
        self.單位們 = sorted({_單(帳.提過[x].字 if x in 帳.提過 else x) for x in 們 if x != _無})
        return bool(們)

    def 換問句(self, 問句):
        import 問句還原
        if (們 := 換變多少(問句)):
            return 們
        句, 量 = (問句.strip().rstrip('?').strip(), "((?:the |a |an |his |her |its |their |[A-Z][a-z]+'s )?[A-Za-z][a-z' ]*?)")
        if (m := re.fullmatch(f'(?i:how much) (does|did) {量} weigh( now| at first)?', 句)):
            們 = [u for u in self.單位們 if _哪類(u) == '重量']
            return [f"{m[2][0].upper()}{m[2][1:]} {問句還原._形(m[1], 'weigh')} x {們[0]}s{m[3] or ''}."] if len(們) == 1 else []
        if (m := re.fullmatch("(?i:what) (is|was) (his|her|its|[A-Z][a-z]+'s|(?:the|his|her) [a-z]+'s) (?:(new|final|current|original|initial) )?weight( now| at first| in [A-Z][a-z]+)?(?: in [a-z]+)?", 句)) and len((們 := [u for u in self.單位們 if _哪類(u) == '重量'])) == 1:
            誰 = {'his': 'He', 'her': 'She', 'its': 'It'}.get(m[2], m[2].removesuffix("'s"))
            尾 = m[4] or {'original': ' at first', 'initial': ' at first', None: ''}.get(m[3], ' now')
            return [f"{誰[0].upper()}{誰[1:]} {('weighs' if m[1] == 'is' else 'weighed')} x {們[0]}s{尾}."]
        if (m := re.fullmatch("(?i:what) (is|was) (?i:the) weight of ((?:the |his |her )?[A-Za-z][a-z' ]*?)( now| at first| (?:in|on|at) [A-Za-z]+)?", 句)) and len((們 := [u for u in self.單位們 if _哪類(u) == '重量'])) == 1:
            return [f"{m[2][0].upper()}{m[2][1:]} {('weighs' if m[1] == 'is' else 'weighed')} x {們[0]}s{m[3] or ''}."]
        if (m := re.fullmatch(f'(?i:what) (is|was) {量} (now|at first|(?:before|after) the [a-z]+|after (?:that|this|(?:those|these) [a-z ]+)|at the end|in the end|then|at [a-z]+|in the [a-z]+|(?:in|on) [A-Z][a-z]+)', 句)):
            尾 = ' at first' if m[3].startswith('before') else ' at the end' if m[3].split()[0] == 'after' or m[3] == 'then' else ' ' + m[3]
            return [f'{m[2][0].upper()}{m[2][1:]} {m[1]} x{尾}.']
        return []

    def 可以負(self, f, 帳) -> bool:
        from 基本.查 import 用處的字
        號 = 帳.填.get(f[3], f[3])
        字 = 帳.提過[號].字 if 號 in 帳.提過 else str(號)
        return f[0] == '量值' and bool({*字.lower().split()} & 用處的字('會有零下的'))

    def 沒算到(self, f, 要, 看):
        if self.接手(要, [], 看) or _說的是一堆(f, 看) or _裝的(f, 看):
            return None
        import 事實_變價
        if f[0] == '升降' and 事實_變價.算得進(f, 看) and 拿('變價').接手(要, [], 看):
            return None
        if f[0] == '升降' and f[7] == _無 and (not any((g[0] in ('量值', '尺寸') for g in _都(看)))) and any((_扯得上(f[3], o, 看) for _, o in 看.帳格(要))):
            return f'{看.叫(f[3])} 變了，前面沒說過它是多少，不知道跟問的有沒有關係'
        if f[0] == '量值' and any((_另外寫的(x, f, 看) for x in 看.帳.事實)) and (not any((x[0] == '升降' and 看.換(x, 看.帳.填)[3] == 看.換(f, 看.帳.填)[3] for x in 看.帳.事實))):
            return None
        if f[0] == '量值' and f[5] == '各個':
            return f"{(看.叫(f[3]) if f[3] in 看.提過 else '一個一個')} 說了好幾個，這樣問還不會算"
        g = _格(f, 看)
        量的 = {w for x in (*g.名們, g.單) for w in _詞們(看.叫(x) if x in 看.提過 else x)}
        說得清 = _哪類(g.單) or _單(g.單) == 'degree' or g.誰 != _無 or (g.哪種 == '個數') or g.變
        if 說得清 and (not 量的 & {*_詞們(_原問句(看))}) and (not g.名們 & {*攤(要[3:])}) and (not any((_是那種(x, y, 看) for x in g.名們 for y in 攤(要[3:])))):
            return None
        if 要[0] == '目標' and f[1] in [g[1] for g in 事實種類.拿('目標')._那段路(要[4], 要[6], 看)]:
            return None
        return '一個量變了多少讀懂了，這樣問還不會算'

    def 找(self, 要, 事們, 看):
        if 要[0] == '尺寸' and ('合計' in 看.帳.問法 or (要[3] in 看.提過 and 看.提過[要[3]].多)):
            raise 分不清('好幾條一共多長，裡面有一條變過，還不會算')
        q = self._問它(要, 看) or _格(要, 看)
        q.單 = _無 if q.單 == 'x' else q.單
        格們 = _格們(看, 事們)
        if 要[0] == '量' and q.量 == 要[3]:
            for g in 格們:
                if g.量 == 要[4] and g.變:
                    g.量, g.誰, g.單 = (q.量, q.誰, q.單 if g.型 in ('差', '到', '從') else g.單)
        格們 = _同一個(q, 格們, 看)
        單位 = {_單(g.單) for g in 格們} - {''}
        for f in 事們:
            if not _是格(f, 看) and (not _剪接(f, 看)) and (f[0] != '做') and (not any((_另外寫的(f, x, 看) for x in 看.帳.事實))) and (q.名們 & {*攤(f[3:])} or 單位 & {_單(看.叫(x) if x in 看.提過 else str(x)) for x in 攤(f[3:])}):
                raise 分不清('這個量還有別的事，先後或加減還不會算')
        if any((f[0] == '早於' for f in 看.帳.事實)):
            raise 分不清('這個量的先後寫在別句，還不會排')
        串 = _串(格們)
        return self._問差(q, 串) if q.變 else self._問值(q, 串, _原問句(看))

    @staticmethod
    def _問差(q, 串):
        if q.型 != '差' or q.時 not in ('',):
            raise 分不清('這樣問變了多少還不會')
        差們 = [串.差(i) for i in range(len(串.步))]
        if None in 差們 or not 差們:
            raise 分不清('變了多少算不出來')
        合 = [d for d in 差們 if (d > 0) == (q.向 == '升') and d]
        if len(合) == 1 or (合 and len(合) == len(差們)):
            return (str(sum((abs(d) for d in 合))), '')
        raise 分不清('升降了好幾次，問哪一次沒說' if 合 else '沒有這樣變過')

    @staticmethod
    def _問值(q, 串, 原句):
        末 = len(串.值) - 1
        from 基本.查 import 用處的字
        說 = lambda 處: any((w in 原句 for w in 用處的字(處) if not w.isascii()))
        if not q.時 and len((提 := {t for 時 in 串.時 for t in 時 if re.search(f'\\b{re.escape(t[2:])}\\b', 原句.lower())})) == 1:
            q.時 = 提.pop()
        if len(串.步) > 1 and (m := re.search('(?i)\\b(?:before|after) the ([a-z]+)\\b', 原句)) and (not m[1].endswith('s')):
            raise 分不清('變了好幾次，問的是哪一次的前後，沒說')
        if q.時.startswith('時:'):
            們 = [i for i, 時 in enumerate(串.時) if q.時 in 時]
            if len(們) != 1:
                raise 分不清('那個時候是多少，沒說')
            i = 們[0]
        elif q.時 == '起初' or 說('一開始') or re.search('(?i)\\b(?:before|at first|originally|initially)\\b', 原句):
            i = 0
        elif q.時 == '現在' or 說('現在') or (not 末) or re.search('(?i)\\b(?:is|are|does|do|after|finally|in the end|at the end|then)\\b', 原句):
            i = 末
        else:
            raise 分不清('問的是變之前還是之後，沒說')
        if 串.值[i] is None:
            raise 分不清('這個量那時候是多少，推不出來')
        return (str(串.值[i]), '')

    def 入簿(self, 號, t, 參, 簿):
        return

@登記
class 量值(_升降類):
    名, 重播欄 = ('量值', ('量', '誰的', '哪種', '單位', '值'))

    def 變成(self, f, 看):
        if 看.問 and f[7] == 'x' and (流 := _一直在變(f[3], f[6], 看)) and any((g[0] == '量' and g[3:5] == [流[3], 流[5]] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
            return [['量', *f[1:3], 流[3], 流[5], 'x']]
        if not 看.問 or f[7] != 'x' or 看.叫(f[3]).lower().split()[-1] != 'speed' or any((g[0] in ('量值', '升降') and 'x' not in 攤(g) for g in _都(看))):
            return super().變成(f, 看)
        誰們 = {g[3] for g in _都(看) if g[0] in ('做量', '做率', '做流') and 'x' not in 攤(g)}
        if f[4] == _無 and len(誰們) != 1 or (f[4] != _無 and f[4] not in 誰們):
            return super().變成(f, 看)
        g = ['做率', *f[1:3], next(iter(誰們)) if f[4] == _無 else f[4], 'speed', 'speed', 'speed', 'x']
        看.抄來源(f, g, '走')
        return [g]

@登記
class 升降(_升降類):
    名, 是事件, 重播欄 = ('升降', True, ('量', '誰的', '向', '型', '單位', '值'))

    def 沒算到(self, f, 要, 看):
        f = 看.換(f, 看.帳.填)
        return None if f[6] == '差' and self._那一堆少了(f, 看) else super().沒算到(f, 要, 看)

    def _那一堆少了(self, f, 看):
        主們 = {g[3] for g in _都(看) if g[0] == '量' and g[4] == f[3] and ('x' not in g)}
        if f[6] != '差' or not 主們 or ' of ' not in 看.叫(f[3]):
            return []
        if len(主們) > 1:
            raise 分不清('從誰的那一份，沒說')
        主 = 主們.pop()
        g = ['移轉', f'{f[1]}剪', f[2], *((主, '外') if f[5] == '降' else ('外', 主)), f[3], f[8]]
        if f[1] in 看.源們:
            看.抄來源(f, g, '剪掉' if f[5] == '降' else '接上')
        return [g]

    def 變成(self, f, 看):
        if 看.問 and f[6] == '差' and (f[8] == 'x') and (流 := _一直在變(f[3], f[7], 看)):
            出 = ['移轉', f[1] + '問', f[2], *(('外', 流[3]) if f[5] == '升' else (流[3], '外')), 流[5], 'x']
            看.抄來源(f, 出, __import__('詞形').動詞原形(流[4]) or 流[4])
            return [出]
        return self._那一堆(f, 看)

    def _那一堆(self, f, 看):
        import 事實_變倍
        if (剪 := self._那一堆少了(看.換(f, 看.帳.填), 看)):
            return 剪
        if not 看.問 and (裡 := _裝的(f, 看)):
            return [['移轉', *f[1:3], *((裡[0], '外') if f[5] == '降' else ('外', 裡[0])), 裡[1], f[8]]]
        if 看.問 or not _說的是一堆(f, 看):
            return super().變成(f, 看)
        有 = [o for _, o in 事實_變倍.誰有(看, 除=f[1])]
        們 = 事實_變倍.誰有(看, 物=f[3] if f[3] in 有 else '', 誰=f[4] if f[4] != _無 else '', 除=f[1])
        if len(們) != 1:
            raise 分不清('變幾倍的是哪一堆，' + ('有好幾堆' if 們 else '前面沒說'))
        if not any((g[0] == '量' and 們[0] in 看.帳格(g) for g in _都(看))) and any((g[0] == '移轉' and (g[3], g[5]) == 們[0] for g in _都(看))):
            raise 分不清('變的是手上有幾個，還是賣掉（給出去）幾個，沒說')
        if f[6] == '沒說':
            raise 分不清('只說變多變少，沒說變了多少')
        if f[6] == '到':
            raise 分不清('那一堆變到幾個，還不會接')
        if f[6] == '差':
            return [['移轉', *f[1:3], *((們[0][0], '外') if f[5] == '降' else ('外', 們[0][0])), 們[0][1], f[8]]]
        倍 = f[8] if f[6] == '倍' else str(1 + F(f[8]) * (-1 if f[5] == '降' else 1))
        return [['變倍', *f[1:3], *們[0], 倍]]
