# -*- coding: utf-8 -*-
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 換成問的單位
from 事實種類 import 一種, 分不清, 攤, 登記
_表 = json.loads(Path(__file__).with_name('混合讀者.json').read_text(encoding='utf-8'))
_單位式 = re.compile(f"^({'|'.join(sorted(_表['單位'], key=len, reverse=True))}) of (.+)$", re.I)
_餘 = '其餘'

def _料名(字: str) -> str:
    m = _單位式.match(字)
    return ' '.join((w for w in (m[2] if m else 字).lower().split() if w not in _表['形容']))

def _已佔滿(整, 有, 成) -> bool:
    try:
        全 = F(str(整[0][5]))
        數 = [F(str(f[5])) for f, _ in 有]
        率 = [F(str(f[5])) for f, _ in 成]
        return 全 > 0 and all((n >= 0 for n in 數)) and all((0 <= r <= 1 for r in 率)) and (sum(數) + 全 * sum(率) == 全)
    except (ValueError, ZeroDivisionError, IndexError):
        return False

class _混帳:

    def __init__(self, 看, f):
        self.看, self.f, self.行, self.未, self.t = (看, f, [], 0, 0)
        self.動 = []
        self.杯們, self.單們, self.料號, self.倒掉 = ({}, set(), {}, {})

    def 號(self, 頭, 名, 類):
        號 = f'混{頭}{名}'
        self.看.提過.setdefault(號, next(iter(self.看.提過.values()))._replace(號=號, 類=類, 字=號 + '/份', 位=0))
        return 號

    def 料(self, 名):
        return self.料號.setdefault(名, self.號('料', chr(65 + len(self.料號)), '物品'))

    def 未知(self):
        self.未 += 1
        return f'k9{self.未:03d}'

    def 寫(self, 種, t, *參, 角='混', 時=''):
        g = [種, f'{self.f[1]}混{len(self.行) + self.未 * 100}', f't{t}', *參]
        self.看.抄來源(self.f, g, 角, 時)
        self.行.append(g)

    def 格(self, 杯, 名, t=None):
        return f'{杯}.{self.料(名)}@t{(self.t if t is None else t)}'

    def 等於(self, 值, 格們, t=None):
        self.寫('加總', self.t if t is None else t, 值, ['部', *格們])

    def 幾成(self, 小, 大, 成, t=None):
        self.寫('比較', self.t if t is None else t, 小, 大, next(iter(self.料號.values())), '倍', 成)

    def 總(self, 杯):
        k = self.未知()
        self.等於(k, [self.格(杯, 名) for 名 in self.杯們[杯]])
        return k

    def 起(self, 件們, 字='A'):
        杯 = self.號('杯', 字, '容器')
        整 = [f for f, r in 件們 if r[0] == '整']
        有 = [(f, n) for f, r in 件們 for n in [_料名(self.字(f))] if r[0] == '有']
        成 = [(f, _料名(self.字(f))) for f, r in 件們 if r[0] == '成']
        名們 = [n for _, n in 有 + 成]
        if len(整) > 1 or len(set(名們)) != len(名們) or (成 and (not 整)) or (not 名們):
            raise 分不清('這一杯本來有什麼，沒說清楚')
        self.杯們[杯] = 名們 + ([_餘] if 整 and (not _已佔滿(整, 有, 成)) else [])
        for f, n in 有:
            self.寫('量', 0, 杯, self.料(n), f[5])
        if 整:
            self.等於(整[0][5], [self.格(杯, n, 0) for n in self.杯們[杯]], 0)
        for f, n in 成:
            k = self.未知()
            self.幾成(k, 整[0][5], f[5], 0)
            self.等於(k, [self.格(杯, n, 0)], 0)
        return 杯

    def 字(self, f):
        return next((w for 格, _, w in self.看.文們(f) if 格 == '物'), '')

    def 做(self, 杯, f, r):
        種, 名 = (r[0], _料名(self.字(f)))
        料們 = self.杯們[杯]
        if 種 == '到成':
            if 名 not in 料們:
                raise 分不清(f'這一杯沒說有 {名}')
            k = self.未知()
            self.幾成(k, self.總(杯), f[5])
            self.等於(k, [self.格(杯, 名)])
            return
        if 種 == '攪':
            return
        self.t += 1
        if 種 == '加':
            if 名 not in 料們:
                self.寫('量', 0, 杯, self.料(名), '0')
                料們.append(名)
                self.補過 = {*getattr(self, '補過', ()), 名} if _餘 in 料們 else getattr(self, '補過', set())
            self.寫('移轉', self.t, '外', 杯, self.料(名), f[5])
            self.記動(名, True, f[5])
        elif 種 == '去':
            if 名 not in 料們 and _餘 not in 料們:
                raise 分不清(f'這一杯沒說有 {名}')
            self.寫('移轉', self.t, 杯, '外', self.料(名 if 名 in 料們 else _餘), f[5])
            self.記動(名 if 名 in 料們 else _餘, False, f[5])
        else:
            率 = f[5]
            if 種 == '倒':
                self.t -= 1
                全, 率 = (self.總(杯), self.未知())
                self.幾成(f[5], 全, 率)
                self.t += 1
            for n in 料們:
                k = self.倒掉[n] = self.未知()
                self.幾成(k, self.格(杯, n, self.t - 1), 率, self.t - 1)
                self.寫('移轉', self.t, 杯, '外', self.料(n), k)
                self.記動(n, False, k)

    def 記動(self, 名, 進, 值):
        if self.動 is not None:
            self.動.append((名, 進, 值))

    def 併(self, 甲, 乙):
        self.動 = None
        新 = self.號('杯', 'C', '容器')
        self.t += 1
        原料 = self.杯們[甲] + self.杯們[乙]
        self.杯們[新] = list(dict.fromkeys((n for n in 原料 if n != _餘))) + ([_餘] if _餘 in 原料 else [])
        for n in self.杯們[新]:
            self.寫('量', 0, 新, self.料(n), '0')
        for 舊 in (甲, 乙):
            for n in self.杯們[舊]:
                k = self.未知()
                self.等於(k, [self.格(舊, n, 0)], 0)
                self.寫('移轉', self.t, 舊, 新, self.料(n), k)
        return 新

    def 抄回(self, 杯, 末, 處們):
        看, 變過 = (self.看, self.t > 0)
        已有 = {tuple(f[3:5]) for f in 看.帳.事實 if f[0] == '量' and 'x' not in 攤(f)}
        正名 = {m[2].lower() for x in 看.提過.values() if (m := _單位式.match(x.字))}
        for 物, x in list(看.提過.items()):
            if 物.startswith('混') or x.類 == '人':
                continue
            m = _單位式.match(x.字)
            if m and {_表['單位'][m[1].lower()]} != self.單們:
                continue
            名 = _料名(x.字)
            if m and m[2].lower() != 名 and (名 in 正名):
                continue
            們 = self.杯們[杯] if 名 in _表['混的東西'] else [名] if 名 in self.杯們[杯] and 名 not in getattr(self, '補過', ()) else []
            for 處 in 處們 if 們 else ():
                if (處, 物) in 已有 and (not 變過) or 處 == 物:
                    continue
                k = self.未知()
                self.等於(k, [self.格(杯, n) for n in 們])
                if 變過:
                    if not any((f[0] in ('量', '裝載') and tuple(f[3:5]) == (處, 物) and ('x' not in 攤(f)) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
                        k0 = self.未知()
                        self.等於(k0, [self.格(杯, n, 0) for n in 們]) if self.動 is not None else None
                        self.寫('量', 0, 處, 物, k0) if self.動 is not None else None
                    if self.動 is None:
                        self.寫('移轉', 末, '外', 處, 物, self.未知())
                    for n, 進, 值 in self.動 or ():
                        if n in 們:
                            self.寫('移轉', 末, *(('外', 處) if 進 else (處, '外')), 物, 值)
                self.寫('量', 末, 處, 物, k, 時='現在' if 變過 else '')

def _分(看):
    帳 = 看.帳
    問句 = {f[1].split('.')[0] for f in 帳.事實 if {'x', '-x'} & set(攤(f))}
    件們 = [(看.換(f, 帳.填), 看.源們[f[1]][4].split('·')) for f in 帳.事實 if f[0] == '混']
    return ([x for x in 件們 if x[0][1].split('.')[0] not in 問句], [x for x in 件們 if x[0][1].split('.')[0] in 問句])

def _攤開(看, f, 抄=True):
    述, 問 = _分(看)
    帳 = _混帳(看, f)
    別的 = [g for g in 看.帳.事實 if g[0] not in ('混', '量', '早於', '裝載') and ['性質', '上限'] not in g and ('x' not in 攤(g))]
    if 別的:
        raise 分不清('混合以外還有別的增減，還不會合在一起算')
    帳.單們 = {r[1] for _, r in 述 + 問 if len(r) > 1 and r[1] in _表['單位'].values()}
    底, 事 = ([x for x in 述 if x[1][0] in ('整', '成', '有')], [x for x in 述 if x[1][0] not in ('整', '成', '有')])
    處們 = {x[0][3] for x in 底 if x[0][3] != '外'}
    for g in 看.帳.事實:
        if (g[0] == '量' or (g[0] == '裝載' and 看.源們[g[1]][4] == '也許滿')) and 'x' not in 攤(g):
            g = 看.換(g, 看.帳.填)
            單 = (_單位式.match(看.叫(g[4])) or [None, 看.叫(g[4])])[1].lower()
            if 單 not in _表['單位'] or (g[3] in 看.提過 and 看.提過[g[3]].類 == '人'):
                raise 分不清(f'{看.叫(g[3])} 的 {看.叫(g[4])} 是不是在那一杯裡，沒說')
            if (名 := 看.叫(g[4]).lower().split())[-1] in _表['混的東西'] and len(名) > 3:
                raise 分不清(f'{看.叫(g[4])} 裡面各有多少，沒說')
            帳.單們.add(_表['單位'][單])
            處們.add(g[3])
            底.append((['混', g[1], g[2], g[3], g[4], g[5]], ['有']))
    if len(帳.單們) > 1:
        raise 分不清('單位不一樣，還不會換')
    if any((g[0] == '量' and 看.叫(g[4]).lower() in _表['單位'] for g in 看.帳.事實 if 'x' not in 攤(g))) and any((r[0] in ('成', '到成', '問成', '問份') for _, r in 述 + 問)):
        raise 分不清('只說幾公升、沒說裝什麼，算不出幾成')
    帳.字 = lambda f: 看.叫(f[4]) if f[1] in 量號 else _混帳.字(帳, f)
    量號 = {g[1] for g in 看.帳.事實 if g[0] in ('量', '裝載')}
    乙 = [x for x in 底 if '杯乙' in x[1]]
    杯 = 帳.起([x for x in 底 if x not in 乙])
    if 乙:
        杯 = 帳.併(杯, 帳.起(乙, 'B'))
    elif len(處們) > 1:
        raise 分不清('有兩杯，沒說倒在一起')
    for g, r in 事:
        帳.做(杯, g, r)
    return (帳, 杯, 問, 處們)

def _叫杯(看, 處們) -> set:
    那裡們 = [f for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '量' and f[3] == '那裡']
    沒說在哪 = {'那裡'} if 那裡們 and all(('x' in 攤(f) for f in 那裡們)) else set()
    return 沒說在哪 | {號 for 號, x in 看.提過.items() if not 號.startswith('混') and x.類 != '人' and (號 in 處們 or x.字.lower() in {*_表['混的東西'], 'container'})}

@登記
class 混(一種):
    名, 是事件, 看同問, 重播欄 = ('混', True, True, ('處', '物', '值'))

    def 帳格(self, 參):
        return [(參[0], 參[1])] if '外' not in 參[:2] else []

    def 變成(self, f, 看):
        if 看.問:
            return [f]
        述, _ = _分(看)
        if f[1] != 述[0][0][1]:
            return []
        帳, 杯, _, 處們 = _攤開(看, f)
        末 = max((int(g[2][1:]) for g in 看.帳.事實))
        帳.抄回(杯, max(末, 帳.t), _叫杯(看, 處們))
        return 帳.行

    def 接手(self, 要, 事們, 看):
        if 要[0] != '量' or 要[4] not in 看.提過:
            return False
        單, _, 質 = 看.叫(要[4]).lower().partition(' of ')
        處們 = {f[3] for f in 事們 if f[0] == '量'}
        處 = next(iter(處們)) if 要[3] in ('那裡', '外') and len(處們) == 1 else 要[3]
        if 處 in 看.提過 and 看.提過[處].類 == '人':
            return False
        裡 = {f[4]: 換成問的單位.單和質(看.叫(f[4])) for f in 事們 if f[0] == '量' and f[3] == 處 and (f[4] in 看.提過)}
        return ((質 or 單) == 'mixture' or ((質 or 單) == 'liquid' and all(('容量' in 換成問的單位._單位(u).dim for u, _ in 裡.values() if u)))) and len(裡) > 1 and (len({u for u, _ in 裡.values()}) == 1) and all((u and w for u, w in 裡.values())) and (not 質 or 換成問的單位.倍(next(iter(裡.values()))[0], 單) == 1)

    def 找(self, 要, 事們, 看):
        if 要[0] == '量':
            return (' + '.join(dict.fromkeys((f'{f[3]}.{f[4]}@t{看.現}' for f in 事們 if f[0] == '量' and f[3] in ({要[3]} if 要[3] not in ('那裡', '外') else {g[3] for g in 事們 if g[0] == '量'})))), '')
        種 = 看.源們[要[1]][4].split('·')[0]
        起初 = 要[2] == 't0'
        if 起初 and 種 not in ('問成', '問份', '問量'):
            return (None, '問的是一開始，還沒做')
        述, _ = _分(看)
        f = 述[0][0] if 述 else 要
        帳, 杯, 問, 處們 = _攤開(看, f)
        if 起初 and 帳.動 is None:
            return (None, '問的是混合前哪一杯，還沒讀到')
        時 = 0 if 起初 else 帳.t
        同 = [x for x in 問 if x[0][1] != 要[1]]
        if 種 in ('問成', '問份'):
            名 = _料名(帳.字(要))
            if 名 not in 帳.杯們[杯] or 名 in getattr(帳, '補過', ()):
                return (None, f'這一杯沒說有多少 {名}')
            if not 述:
                事們 += 帳.行
            return (f"{('100 * ' if 種 == '問成' else '')}{帳.格(杯, 名, 時)} / ({' + '.join((帳.格(杯, n, 時) for n in 帳.杯們[杯]))})", '')
        if 種 == '問量':
            if _料名(帳.字(要)) not in 帳.杯們[杯] or _料名(帳.字(要)) in getattr(帳, '補過', ()):
                return (None, '這一杯沒說有這種東西')
            名, 處 = (_料名(帳.字(要)), 看.叫(要[3]).lower())
            if 處 in ('portion', 'bucket'):
                return (帳.倒掉[名], '') if not 起初 and 處 == 'portion' and (名 in 帳.倒掉) else (None, '倒出來的那份沒說')
            if 處 != '外' and 要[3] not in _叫杯(看, 處們):
                return (None, f'不知道 {處} 是不是那一杯')
            return (帳.格(杯, 名, 時), '')
        if 種 in ('加', '去') and (not 同):
            中 = [g for g, r in 述 if r[0] == 種 and _料名(帳.字(g)) == _料名(帳.字(要))]
            return (str(中[0][5]), '') if len(中) == 1 else (None, '表上沒有這件事' if not 中 else '說了不只一次')
        if 種 in ('加', '去') and [r[0] for _, r in 同] == ['到成']:
            舊, k = (len(帳.行), 'k9999')
            帳.未 += 500
            帳.做(杯, [*要[:5], k], [種])
            帳.做(杯, 同[0][0], ['到成'])
            事們 += 帳.行[舊:] if 述 else 帳.行
            return (k, '')
        return (None, '這種問法還不會')
