# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from math import prod
from pathlib import Path
import 數詞
import 螺旋語 as 語
from 基本.共用 import 表 as 登記表
from 基本.查 import 查行, 用處的字
from . import 放在一起, 每一個裡面
我 = '在裡面'
外 = '外'
_走 = ('移動', '放', '拿到', '交出去', '用掉', '用錢換出去', '用錢換進來')
_不是剛好 = ('不到', '最多', '最少', '不只', '大約', '比多少')
字表 = {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}
_不分 = 字表['不分']

def 放在哪一角(尾: str):
    import 文法部件
    字們 = 尾.lower().split()
    if len(字們) < 3 or len(字們) > 4 or 字們[0] not in 字表['在旁邊'] or (字們[1] not in ('the', 'a', 'an')):
        return None
    型 = 文法部件.型別(字們[-1])
    if 字們[-1] in 字表['一角'] or ({'家具', '東西', '容器'} & {*型} and '地方' not in 型):
        return (字們[-1], False)
    return (字們[-1], True) if '地方' in 型 else None

class 不懂(Exception):
    pass

class 堆:

    def __init__(self, 根, 修=(), 幾=None, 在=None, 是人=False):
        self.根, self.修, self.幾, self.在, self.是人, self.怎麼走 = (根, frozenset(修), 幾, 在, 是人, '')
        self.待過 = []
        self.誰的 = ''
        self.少自 = None

    def 往外(self) -> list:
        出, x = ([], self)
        while isinstance(x, 堆):
            出.append(x)
            x = x.少自.在 if x.少自 is not None else x.在
        return 出 + ([外] if x == 外 else [])

    def 少的(self):
        return next((y for y in self.往外() if y != 外 and y.少自 is not None), None)

class 盤:

    def __init__(self):
        self.堆們, self.每, self.走過 = ([], {}, {})

    def 找(self, 根, 修=(), 裡=None) -> list:
        修 = frozenset(修) - _不分
        return [x for x in self.堆們 if not x.少的() and x.根 == 根 and (修 <= x.修) and (裡 is None or 裡 in x.往外()[1:])]

    def 新(self, 根, 修=(), 幾=None, 在=None, 是人=False) -> 堆:
        x = 堆(根, frozenset(修) - _不分, 幾, 在, 是人)
        self.堆們.append(x)
        for 底修, 物, 物修, n in self.每.get(根, []):
            if 底修 <= x.修:
                self.新(物, 物修, n, x)
        return x

    def 裡面(self, x) -> list:
        return [y for y in self.堆們 if y.在 is x]

    def 分(self, x, n) -> 堆:
        if x.幾 is None or n > x.幾:
            raise 不懂(f'{x.根} 只有 {x.幾} 個，要動 {n} 個')
        if n == x.幾:
            return x
        y = 堆(x.根, x.修, n, x.在, x.是人)
        x.幾 -= n
        self.堆們.append(y)
        for z in self.裡面(x):
            self._抄(z, y)
        return y

    def _抄(self, z, 到):
        w = 堆(z.根, z.修, z.幾, 到, z.是人)
        self.堆們.append(w)
        for v in self.裡面(z):
            self._抄(v, w)

    def 說(self) -> list:
        出 = []
        for x in self.堆們:
            if (員 := self.裡面(x)):
                出.append(語.行('集', f'集{len(出) + 1}', '放在一起', ' '.join([*sorted(x.修), x.根]), ' '.join((f"{'_'.join([*sorted(y.修), y.根])}×{y.幾}" for y in 員 if y.幾 != 0)), ''))
        return 出

    def 跟著走(self, 第幾句: int) -> list:
        出 = []

        def 往裡(x, 走幾):
            for y in self.裡面(x):
                出.append((y.根, y.幾, 走幾))
                往裡(y, 走幾 * y.幾 if y.幾 is not None else None)
        for x, n in self.走過.get(第幾句, []):
            往裡(x, n)
        return 出

    def 算進(self, 哪裡, 根, 修=(), 全=False) -> list:
        出 = []
        修 = frozenset(修) - _不分
        for x in self.找(根, 修) + [x for x in self.堆們 if x.根 == 根 and x.少的()]:
            鏈, 負 = (x.往外(), x.少的())
            if 負:
                袋 = 負.少自
                if 哪裡 is not None and 哪裡 not in 負.往外()[1:] and (袋 not in 哪裡.往外()):
                    continue
                if 哪裡 is not None and 哪裡 not in 負.往外()[1:] and (not (哪裡 is 袋 and 全)) or not 修 <= x.修:
                    raise 不懂(f'{根} 是從哪一個 {袋.根} 裡面少的，沒說')
                出.append((x, tuple((y.幾 for y in reversed(鏈[:鏈.index(負) + 1])))))
                continue
            if 哪裡 is not None:
                if 哪裡 not in 鏈[1:]:
                    continue
                鏈 = 鏈[:鏈.index(哪裡) + 全]
            數 = [y.幾 for y in 鏈 if y != 外 and (not y.是人)]
            if any((n is None for n in 數)):
                raise 不懂(f'{next((y.根 for y in 鏈 if y != 外 and y.幾 is None))} 有幾個，沒說')
            出.append((x, tuple(reversed(數))))
        return 出

    def 少(self, x, n) -> 堆:
        鏈 = [y for y in x.往外() if y != 外 and (not y.是人)]
        袋 = [y for y in 鏈[1:] if y.幾 != 1][-1]
        if any((y.幾 is None for y in 鏈)):
            raise 不懂(f'{x.根} 一共幾個，沒說')
        if n > prod((y.幾 for y in 鏈)) + sum((z.幾 for z in self.堆們 if z.少自 is 袋 and z.根 == x.根)):
            raise 不懂(f'{x.根} 沒有 {n} 個可以拿')
        負, 出 = (堆(x.根, x.修, -n), 堆(x.根, x.修, n))
        負.少自, 出.待過 = (袋, x.往外()[1:])
        self.堆們 += [負, 出]
        for z in self.裡面(x):
            self._抄(z, 負)
            self._抄(z, 出)
        return 出

class _句:

    def __init__(self, 行們, 盤):
        if any((not d['位'] for d in 語.取欄(行們, '動'))):
            raise 不懂('有個動作沒寫在哪裡')
        self.料, self.盤, self.行們 = (查行(行們), 盤, 行們)
        self.詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
        self.字 = {d['號']: d['原字'].lower() for d in 語.取欄(行們, '字')}
        self.代 = {d['號']: d for d in 語.取欄(行們, '代')}
        self.角 = 語.取欄(行們, '角')
        self.數 = {}
        for n in 語.取欄(行們, '數'):
            self.數.setdefault(n['跟'], []).append(n)
        self.動了 = set()
        self.看過 = set()
        self.離開的 = set()
        self.舊, self.認過 = (list(盤.堆們), {})
        self.提到 = {d['號']: d['怎麼'] for d in 語.取欄(行們, '提到')}

    def 誰(self, 號, *色) -> list:
        return [a['誰'] for a in self.角 if a['號'] == 號 and a['角色'] in 色]

    def 根(self, 號) -> str:
        if 號 not in self.詞:
            raise 不懂(f"{self.代.get(號, {}).get('原字') or '有個東西'} 是什麼，沒讀到")
        return 放在一起._根(self.詞[號]['原形'])

    def 修(self, 號) -> set:
        return {d['修'].lower() for d in 語.取欄(self.行們, '修') if d['號'] == 號} | {n['值'] for n in self.數.get(號, []) if n['怎麼跟'] == '編號'}

    def 全部(self, 號) -> list:
        值 = [n['值'] for n in self.數.get(號, [])]
        if self.詞[號]['單複'] != '多' or self.提到.get(號) != '前面的' or 值 not in ([], ['both'], ['all']):
            return []
        們 = [x for x in self.盤.找(self.根(號), self.修(號)) if x in self.舊]
        if len(們) < 2 or any((x.在 is not None or x.怎麼走 for x in 們)) or (值 == ['both'] and [x.幾 for x in 們] != [1, 1]):
            return []
        self.看過.add(號)
        return 們

    def 幾個(self, 號):
        self.看過.add(號)
        們 = [n for n in self.數.get(號, []) if n['怎麼跟'] != '編號' and n['值'] not in ('every', 'each', 'x')]
        if len(們) > 1 or (們 and (not re.fullmatch('\\d+', 們[0]['值']))):
            raise 不懂(f"{self.詞[號]['原字']} 的數看不懂")
        return (int(們[0]['值']), 們[0]['怎麼跟'] == '其中') if 們 else (None, False)

    def 都用到(self) -> None:
        for 號, 們 in self.數.items():
            for n in 們:
                if 號 not in self.看過 and re.match('[\\d.]+$', n['值']) and (n['原字'].lower() not in 數詞.冠):
                    raise 不懂(f"{n['原字']} 沒用到")

    def 說幾個(self, 號) -> bool:
        return self.幾個(號)[0] is not None

    def 是人(self, 號) -> bool:
        if any((n['怎麼跟'] == '編號' for n in self.數.get(號, []))):
            return False
        return 號 in self.代 or (號 in self.詞 and (self.詞[號]['型別'] == '人' or (self.詞[號]['原字'][:1].isupper() and self.詞[號]['位'] == '0' and (self.詞[號]['型別'] == '不明')) or self.提到.get(號) == '名字'))

    def 人(self, 號) -> 堆:
        if 號 in self.代:
            們 = [x for x in self.盤.堆們 if x.是人]
            if len(們) != 1 or self.代[號]['線索'] in ('多', '東西 單'):
                raise 不懂(f"{self.代[號]['原字']} 是誰，分不出來")
            return 們[0]
        名 = self.詞[號]['原字'].lower()
        if (修 := (self.修(號) - 字表['不分'])) and self.提到.get(號) == '名字':
            raise 不懂(f"{名} 前面的 {'、'.join(sorted(修))} 沒看懂")
        return next((x for x in self.盤.堆們 if x.是人 and x.根 == 名), None) or self.盤.新(名, 幾=1, 是人=True)

    def 地方(self, 號, 可新=True) -> 堆:
        if 號 not in self.認過:
            self.認過[號] = 那 = self._地方(號, 可新)
            主 = self.主人(號)
            if 主 and 那.誰的 not in ('', 主):
                raise 不懂(f"{self.詞[號]['原字']} 是誰的那一個，分不出來")
            那.誰的 = 那.誰的 or 主
        return self.認過[號]

    def 主人(self, 號) -> str:
        return next((self.詞[a['誰']]['原字'].lower() for a in self.角 if a['號'] == 號 and a['角色'] == '屬' and (a['誰'] in self.詞) and self.是人(a['誰'])), '')

    def _地方(self, 號, 可新) -> 堆:
        if self.是人(號):
            return self.人(號)
        n, _ = self.幾個(號)
        們 = [x for x in self.盤.找(self.根(號), self.修(號)) if x.在 != 外]
        if n == 1 and any((x.幾 != 1 for x in 們)) or (not 們 and self.提到.get(號) in ('前面的', '第幾個') and any((x in self.舊 for x in self.盤.找(self.根(號))))):
            raise 不懂(f"{self.詞[號]['原字']} 是哪一個，分不出來")
        新的 = self.修(號) & 字表['別的'] or (n == 1 and any((d['原字'].lower() in 數詞.冠 for d in self.數.get(號, []))))
        if 新的 or not 們:
            if not 可新:
                raise 不懂(f"{self.詞[號]['原字']} 沒講過")
            return self.盤.新(self.根(號), self.修(號), n or 1)
        if len(們) != 1 or (們[0].幾 != 1 and self.詞[號]['單複'] == '單'):
            raise 不懂(f"{self.詞[號]['原字']} 不只一個，不知道是哪一個")
        return 們[0]

def 讀全(行們們: list) -> 盤:
    盤們 = 盤()
    for k, 一句 in enumerate(行們們, 1):
        try:
            _讀一句(盤們, _句(一句, 盤們), 一句, k)
        except 不懂 as e:
            raise 不懂(f'第 {k} 句：{e}') from None
    return 盤們

def _讀一句(盤, s, 一句, k) -> None:
    if (不準 := [d['字'] if '字' in d else 種 for 種 in _不是剛好 for d in 語.取欄(一句, '用處') if 種 in d.values() and any((n['跟'] in s.詞 and n['原字'].lower() not in 數詞.冠 for n in 語.取欄(一句, '數')))]):
        if not any((d['情形'] == '能' for d in 語.取欄(一句, '動'))):
            raise 不懂(f'數字不是剛好這麼多（{不準[0]}）')
    if any((len([x for x in s.誰(d['號'], '主') if s.是人(x)]) > 1 for d in 語.取欄(一句, '類') if d['類'] in ('有', '是'))):
        raise 不懂('說的不只一個人')
    if any((d['角色'] == '比' for d in s.角)) or 語.取欄(一句, '旁'):
        raise 不懂('還說了跟別人比，或別人也做了一樣的事')
    if (少的 := next((n['原字'] for n in 語.取欄(一句, '數') if n['跟'] in s.詞 and s.修(n['跟']) & 用處的字('比多少') - 用處的字('又一份')), '')):
        raise 不懂(f'少 {少的} 個是跟前面比的，不是有這麼多')
    from .沿邊放 import 看 as 沿邊看
    if 沿邊看(一句):
        raise 不懂('說的是每一邊幾個，不是那裡一共幾個')
    字們 = {d['號']: d['原字'] for d in 語.取欄(一句, '字')}
    if (空的 := next((字們[d['誰']] for d in s.角 if d['角色'] == '受' and d['誰'] in 字們 and (d['誰'] not in s.詞) and 字們[d['誰']].isalpha()), '')):
        raise 不懂(f'{空的} 是什麼，看不懂')
    類 = {d['號']: d['類'] for d in 語.取欄(一句, '類')}
    情 = {d['號']: d['情形'] for d in 語.取欄(一句, '動')}
    if not 情:
        raise 不懂('沒有動作')
    from 常識 import 兩半
    原, 載 = ({d['號']: d['原形'].lower() for d in 語.取欄(一句, '動')}, [])
    for 動, 種 in 類.items():
        if 種 == '移動' and 情[動] == '發生' and (not s.誰(動, '到', '從', '處')) and (not 盤.堆們) and any((x in s.詞 and (not s.是人(x)) for x in s.誰(動, '主'))):
            類[動], 載 = ('有', [(x, m) for x in s.誰(動, '主') for m in s.誰(動, '受')])
        elif s.誰(動, '受') and 兩半.是卸下(原[動]):
            類[動] = '移動'
            s.離開的.add(動)
    if set(情) - set(類):
        raise 不懂('有個動作不知道是哪一類')
    if _平均放(盤, s, 類, 情):
        return s.都用到()
    裝 = []
    for d in 語.取欄(每一個裡面.讀全([一句]), '每份'):
        底號, 物號 = (d['底號'].split('@')[0], d['物號'].split('@')[0])
        s.看過.add(物號)
        if d['底幾個'] != '1' or d['怎麼'] != '裝' or d['每多久'] or (not re.fullmatch('\\d+', d['值'])):
            raise 不懂('每一個裡面有幾個，看不懂')
        那 = [x for x in s.詞 if x != 底號 and s.根(x) == s.根(底號) and s.說幾個(x)]
        if any((s.幾個(x)[1] for x in 那)):
            raise 不懂('同一句又說了其中幾個怎樣，看不懂')
        if not s.說幾個(底號) and len(那) == 1:
            底號 = 那[0]
        elif not s.說幾個(底號) or s.幾個(底號)[1] or 底號 in [y for 動 in 類 for y in s.誰(動, '主')]:
            if set(類.values()) - {'有', '是'} or any((x != '發生' for x in 情.values())) or len(類) != 1:
                raise 不懂('每一個裡面有幾個，看不懂')
            _每一個(盤, s, 底號, 物號, int(d['值']))
            載 = [x for x in 載 if x != (底號, 物號)]
            continue
        if set(類.values()) <= {'有', '是'} and (前 := [x for x in 盤.找(s.根(底號), s.修(底號)) if x.怎麼走 not in ('拿走', '沒了')]) and (sum((x.幾 for x in 前)) != s.幾個(底號)[0]):
            raise 不懂(f'前面說的 {s.根(底號)} 不是 {s.幾個(底號)[0]} 個')
        裝.append((底號, 物號))
    裝 = [*載, *裝]
    if not 裝 and 語.取欄(每一個裡面.讀全([一句]), '每份'):
        return s.都用到()
    if not 裝 and any(('每一個' in d.values() for d in 語.取欄(一句, '用處'))):
        raise 不懂('每一個怎樣，看不懂')
    if 裝 and any((種 in _走 for 種 in 類.values())) and (len(類) > 1 or len(裝) > 1):
        raise 不懂('帶著東西的那一批，跟別的動作混在一起')
    if any((s.誰(動, '變成') and 種 in _走 for 動, 種 in 類.items())):
        raise 不懂('樣子變了，還算不算在裡面，沒說')
    說的 = [動 for 動, 種 in 類.items() if (種 in ('是', '有') or (種 == '做' and 語.取欄(放在一起.讀全([一句]), '集'))) and 情[動] in ('發生', '沒說')]
    做的 = [動 for 動 in 類 if 動 not in 說的]
    if 說的 and 做的 and (list(類).index(說的[-1]) > list(類).index(做的[0])):
        raise 不懂('先做了什麼才說在哪裡')
    if 說的:
        _說在哪(盤, s, 說的, 一句, 裝)
    for 動 in 做的:
        種 = 類[動]
        if 情[動] == '沒做' and 種 in _走:
            continue
        if 情[動] not in ('發生', '沒說'):
            if 情[動] != '能' or (種 in _走 and (not 語.取欄(一句, '數'))):
                raise 不懂('還沒發生，或說不準')
            continue
        if 種 not in _走:
            raise 不懂('這個動作不知道有沒有搬動')
        _動(盤, s, 動, 種, k, 裝, next((d['依據'] for d in 語.取欄(一句, '類') if d['號'] == 動)))
    if '能' not in 情.values():
        s.都用到()
    for 動 in 類:
        for x in s.誰(動, '主'):
            if x in s.詞 and s.提到.get(x) == '名字' and s.是人(x):
                s.人(x)

def _平均放(盤, s, 類, 情) -> bool:
    if len(類) != 1:
        return False
    (動, 種), = 類.items()
    受, 到, 主 = (s.誰(動, '受'), [x for x in s.誰(動, '到', '處') if x in s.詞], s.誰(動, '主'))
    if 種 not in ('放', '做') or 情[動] != '發生' or (not s.修(動)) or (not s.修(動) <= 字表['平均']) or (len(受) != 1) or (len(到) != 1) or s.是人(到[0]) or (s.詞[到[0]]['型別'] != '容器') or (not (盒數 := s.幾個(到[0])[0])) or (len(主) != 1):
        return False
    物 = 受[0]
    if 物 in s.代:
        們 = [x for x in 盤.堆們 if not x.是人 and (not 盤.裡面(x)) and (not x.怎麼走) and (x.在 is None or (x.在 != 外 and x.在.是人))]
        if s.代[物]['線索'] not in ('多', '東西 多') or len(們) != 1:
            raise 不懂('平均放的是哪一批，分不出來')
        x = 們[0]
    else:
        幾, 其中 = s.幾個(物)
        們 = [x for x in 盤.找(s.根(物), s.修(物)) if x.在 != 外 and (not x.怎麼走)]
        if 其中 or len(們) > 1 or (們 and 幾 not in (None, 們[0].幾)) or (not 們 and 幾 is None):
            raise 不懂('平均放的是哪一批，分不出來')
        x = 們[0] if 們 else 盤.新(s.根(物), s.修(物), 幾)
    if not x.幾 or x.幾 % 盒數 or 盤.找(s.根(到[0])):
        raise 不懂(f'{x.幾} 個平均放 {盒數} 個，除不盡，或那種容器前面講過')
    主人 = x.在 or (s.人(主[0]) if 主[0] in s.代 or s.是人(主[0]) else None)
    x.在, x.幾 = (盤.新(s.根(到[0]), s.修(到[0]), 盒數, 主人), x.幾 // 盒數)
    return True

def _每一個(盤, s, 底號, 物號, n) -> None:
    底, 物 = (s.根(底號), s.根(物號))
    們, 幾 = (盤.找(底, s.修(底號)), s.幾個(底號)[0])
    if any((d['角色'] == '屬' and d['誰'] in s.詞 and (not (們 and s.是人(d['誰']) and all((s.人(d['誰']) in x.往外() for x in 們)))) for d in s.角 if d['號'] == 底號)):
        raise 不懂(f'誰的 {底}，要對得上人')
    if 幾 is None and s.詞[底號]['單複'] == '多' and ([x.幾 for x in 們] == [1]):
        raise 不懂(f'{底} 有幾個，沒說全')
    if 幾 and (not 們):
        們 = [盤.新(底, s.修(底號), 幾)]
    elif 幾 and sum((x.幾 for x in 們)) != 幾:
        raise 不懂(f'{底} 前面說的不是 {幾} 個')
    if (這 := (frozenset(s.修(底號)) - _不分, 物, s.修(物號), n)) in 盤.每.get(底, []):
        return
    if any((甲[1] == 物 and 甲[3] != n and (甲[0] == 這[0]) and (甲[2] <= s.修(物號) or s.修(物號) <= 甲[2]) for 甲 in 盤.每.get(底, []))):
        raise 不懂(f'每個 {底} 裡幾個 {物} 說了兩種')
    盤.每.setdefault(底, []).append(這)
    for x in 們:
        盤.新(物, s.修(物號), n, x)

def _在旁邊(s, m) -> set:
    return {s.根(d['誰']) for d in s.角 if d['號'] == m and d['誰'] in s.詞 and (d['角色'] == '不在' or (d['角色'] == '處' and d['依據'] in 登記表()['在的介詞'] and (d['依據'] not in 登記表()['裝得下的介詞'])))}

def _說在哪(盤, s, 動們, 一句, 裝) -> None:
    放們 = 語.取欄(放在一起.讀全([一句]), '集')
    處 = {d['代號']: d['在哪'].split('@')[0] for d in 放們}
    配 = [(處[d['代號']], 處.get(m, m.split('@')[0])) for d in 放們 for m in d['成員'].split()]
    配 += [(x, m) for d in 語.取欄(一句, '當') if d['號'] in 動們 and d['依據'] == '那裡有' for x in s.誰(d['號'], '主') if x in s.詞 for m in s.誰(d['號'], '受') if m in s.詞]
    配 += [(x, m) for 動 in 動們 if s.誰(動, '處') and (not s.誰(動, '受', '樣')) for x in s.誰(動, '處') if x in s.詞 for m in s.誰(動, '主') if m in s.詞 and (not s.是人(m))]
    配 = [(c, m) for c, m in 配 if c not in s.詞 or s.根(c) not in _在旁邊(s, m)]
    配 += 裝 + [(x, m) for 動 in 動們 for x in s.誰(動, '主') if s.是人(x) for m in s.誰(動, '受') if m in s.詞]
    for x in {x for 動 in 動們 if not s.誰(動, '處', '樣') for x in s.誰(動, '主') if x in s.詞 and s.詞[x]['型別'] == '地方' and ('那裡有' not in [d['依據'] for d in 語.取欄(一句, '當') if d['號'] == 動])}:
        店 = s.地方(x)
        店.誰的 = 店.誰的 or 店.根
    物們 = [m for 動 in 動們 for m in s.誰(動, '受') if m in s.詞 and (not s.是人(m))] + [m for _, m in 配]
    if any((s.誰(動, '時') for 動 in 動們)) and any((盤.找(s.根(m)) and s.提到.get(m) == '前面的' for m in 物們)):
        raise 不懂('說的是那個時候在哪，現在在哪沒說')
    if not 物們 and all((s.誰(動, '樣') for 動 in 動們)):
        if any((n['原字'][:1].isdigit() for 們 in s.數.values() for n in 們)):
            raise 不懂('說它是什麼樣，又帶了數')
        return
    if not 物們:
        raise 不懂('什麼東西在哪裡，沒讀到')
    堆 = {}
    if any((s.誰(動, '剩') for 動 in 動們)) and any((盤.找(s.根(m)) for m in 物們)):
        raise 不懂('說還剩幾個，前面也講過')
    for x in {x for 動 in 動們 for x in s.誰(動, '主') if x in s.詞 and x not in 處.values() and (s.詞[x]['型別'] == '不明') and (not s.是人(x))}:
        raise 不懂(f"{s.詞[x]['原字']} 是不是一個地方，不知道")

    def 要(m):
        if m in 堆:
            return 堆[m]
        n, 其中 = s.幾個(m)
        們 = 盤.找(s.根(m), s.修(m))
        if n is None or 其中:
            if len(們) != 1 or 其中:
                raise 不懂(f"{s.詞[m]['原字']} 是哪一個、有幾個，沒說")
            堆[m] = 們[0]
        else:
            if n > 1 and any((x.在 is None and x in s.舊 for x in 們)):
                raise 不懂(f"{s.詞[m]['原字']} 前面講過，不知道是不是同一批")
            堆[m] = 盤.新(s.根(m), s.修(m), n)
        return 堆[m]
    放了 = {m for _, m in 配}
    if any((m not in 放了 for 動 in 動們 for m in s.誰(動, '受') if m in s.詞 and [x for x in s.誰(動, '主') if x in s.詞])):
        raise 不懂('那個東西有的，不知道算不算在它裡面')
    裡外 = {}
    for c, m in dict.fromkeys(配):
        裡外.setdefault(m, []).append(c)
    全部 = {}
    for m in dict.fromkeys(物們):
        if (批 := s.全部(m)):
            全部[m] = 批
        else:
            要(m)
    for m, cs in 裡外.items():
        c = cs[0]
        if len({s.根(x) if x in s.詞 else x for x in cs}) > 1:
            內 = [x for x in cs if x in 裡外]
            人們 = [x for x in cs if s.是人(x)]
            if not 內 and len(cs) == 2 and (len(人們) == 1):
                內 = [x for x in cs if x not in 人們]
                盒 = s.地方(內[0])
                if 盒 in s.舊:
                    raise 不懂('盒子是誰的，沒說')
                盒.在 = s.人(人們[0])
            if len(內) != 1:
                raise 不懂('在哪裡說了兩個')
            c = 內[0]
        處堆 = 堆.get(c) or s.地方(c)
        if m in 全部:
            for x in 全部[m]:
                if x is 處堆 or x in 處堆.往外():
                    raise 不懂('自己裝自己')
                x.在 = 處堆
            continue
        x = 要(m)
        if x is 處堆 or x in 處堆.往外():
            raise 不懂('自己裝自己')
        if x.在 is not None and x.在 is not 處堆:
            raise 不懂(f'{x.根} 說了兩個地方')
        if x not in s.舊 and any((y in s.舊 and y.在 is 處堆 and (y.修 == x.修) for y in 盤.找(x.根))) and (not s.修(m) & 字表['又']):
            raise 不懂(f'那裡的 {x.根} 說了兩次')
        x.在 = 處堆
        if 處堆 not in s.舊:
            盤.堆們 = [y for y in 盤.堆們 if y is x or y.在 is not 處堆 or y.根 != x.根 or (y.修 != x.修) or (y in 堆.values())]

def _動(盤, s, 動, 種, k, 裝, 憑) -> None:
    受 = [m for m in s.誰(動, '受') if m in s.詞]
    if not s.誰(動, '受') and 種 == '移動' and s.誰(動, '從', '到'):
        受 = [m for m in s.誰(動, '主') if m in s.詞 and s.提到.get(m) != '名字']
    if len(受) != 1 or any((m not in s.詞 for m in s.誰(動, '受'))):
        raise 不懂('動的是什麼，沒讀到，或不只一樣')
    m = 受[0]
    n, 其中 = s.幾個(m)
    從 = [x for x in s.誰(動, '從') if x in s.詞 or x in s.代] + [x for x in s.誰(m, '處', '從') if x in s.詞]
    到 = [x for x in s.誰(動, '到') if x in s.詞 or x in s.代]
    處 = [x for x in s.誰(動, '處') if x in s.詞]
    同處 = [x for x in 處 if s.修(x) & 字表['同一個']]
    if 種 in ('放', '移動') and (not 到):
        到 = [x for x in 處 if x not in 同處]
    外處 = [x for x in 處 if x not in 到 and x not in 同處]
    if len(從) > 1 or len(到) > 1 or (外處 and (len(外處) > 1 or not 到)):
        raise 不懂('從哪裡到哪裡，看不懂')
    if any((a['角色'] in ('內', '屬') and a['號'] in 到 and (a['誰'] in s.詞) for a in s.角)):
        raise 不懂('搬到的是某個東西的一部分')
    if any(({s.字.get(x, ''), s.詞.get(x, {}).get('原字', '').lower()} & 字表['還沒到'] or (x in s.詞 and s.修(x) & 字表['還沒到']) for x in s.誰(動, '時'))):
        raise 不懂('還沒發生')
    源 = _哪一個源(盤, s, 從[0]) if 從 else None
    if s.修(動) & 字表['回來']:
        raise 不懂('拿回來的是哪一批，沒說')
    if (別 := (s.修(動) - 字表['離開'] - 字表['沒差'])):
        raise 不懂(f"{'、'.join(sorted(別))} 影響什麼，不知道")
    主 = [x for x in s.誰(動, '主') if x in s.詞 and s.是人(x) or x in s.代]
    們 = [x for x in 盤.找(s.根(m), s.修(m), 源) if x.在 != 外 and x.怎麼走 not in ('拿走', '沒了')]
    又 = bool(s.修(m) & 字表['又'])
    主名 = {s.詞[z]['原字'].lower() for z in 主 if z in s.詞}
    人的 = [x for x in 盤.找(s.根(m), s.修(m)) if x.在 != 外 and len(主) == 1 and (主[0] in s.詞) and any((y != 外 and y.是人 and (y.根 == s.詞[主[0]]['原字'].lower()) for y in x.往外()[1:]))] if 種 in ('交出去', '用掉', '用錢換出去') and (not 從) else []
    if 人的:
        們 = 人的
    elif not 從 and 種 in _走 and (種 not in ('用錢換進來', '放')) and 們 and (any((a['角色'] == '屬' and a['號'] == m and (a['誰'] in s.代 and s.代[a['誰']]['線索'].startswith('人') or (a['誰'] in s.詞 and s.是人(a['誰']))) and (not any((y != 外 and ({y.根, y.誰的} & 主名 or ((y.是人 or y.誰的) and 主[:1] and (主[0] in s.代))) for x in 們 for y in x.往外()[1:]))) for a in s.角)) or (種 == '用掉' and '也可能 移動' in 憑 and 主 and (not s.修(動) & 字表['離開']))):
        raise 不懂(f"{s.詞[m]['原字']} 是不是那裡的，沒說")
    if 種 in ('放', '移動') and (not 到) and (not (種 == '移動' and (s.修(動) & 字表['離開'] or 動 in s.離開的))):
        raise 不懂('放去哪裡，沒說')
    if 種 in ('放', '用錢換進來', '拿到') and 又 and (not 從):
        們 = []
    if not 從 and 們 and 到:
        那裡 = 盤.找(s.根(到[0]), s.修(到[0])) if 到[0] in s.詞 and (not s.修(到[0]) & 字表['別的']) else []
        在那 = [x for x in 們 if x.在 in 那裡]
        們 = [x for x in 們 if x not in 在那]
        if 在那 and 們 and (n is not None) and (not 其中):
            raise 不懂(f"{s.詞[m]['原字']} 從哪裡來，沒說")
    if len(們) > 1 and n is not None and (len((沒動 := [x for x in 們 if not x.怎麼走])) == 1) and all((x.待過 for x in 們 if x.怎麼走)):
        們 = 沒動
    if (有的 := [x for x in s.修(m) if any((y.根 == 放在一起._根(x) for y in 盤.堆們))]):
        raise 不懂(f"{有的[0]} 讀成形容 {s.詞[m]['原字']} 的")
    if m in s.動了:
        return
    整個 = 種 == '用錢換進來' and (not 又) and (len(們) == 1) and (n is not None) and bool(盤.裡面(們[0])) and (len(主) == 1) and (s.提到.get(主[0]) == '新的') and any((y != 外 and y.是人 for y in 們[0].往外()[1:]))
    if not 整個 and 種 in ('拿到', '用錢換進來') and (not 從) and 盤.找(s.根(m)) and (種 == '用錢換進來' or not all((x in s.代 or s.提到.get(x) == '名字' for x in 主))):
        raise 不懂(f"{s.詞[m]['原字']} 進到誰那裡，沒說")
    if not 整個 and 種 in ('拿到', '用錢換進來') and (not 從) and (not 到) and 們 and (種 != '拿到' or '失' not in 憑 or (not all((x in s.代 or s.提到.get(x) == '名字' for x in 主)))):
        raise 不懂(f"{s.詞[m]['原字']} 是不是那裡的，沒說")
    if not 們:
        if 源 is not None or (種 in ('拿到',) and (not 又) and 盤.找(s.根(m))) or (種 not in ('放', '用錢換進來', '拿到') and (not 到)) or (n is None) or 其中:
            raise 不懂(f"{s.詞[m]['原字']} 是哪一批，前面沒說")
        if not 又 and s.根(m) in 盤.每 and 盤.找(s.根(m)):
            raise 不懂(f"新來的 {s.詞[m]['原字']} 裡面有幾個，沒說")
        x = 盤.新(s.根(m), s.修(m), n)
        for 底號, 物號 in 裝:
            if 底號 != m:
                raise 不懂('裝在哪裡的，看不懂')
            盤.新(s.根(物號), s.修(物號), s.幾個(物號)[0], x)
    else:
        if 裝:
            raise 不懂('動的是前面那些，還是新的，沒說')
        if 種 == '放' and (not 從) and (n is not None) and (們[0].怎麼走 == '搬') and (s.提到.get(m) != '前面的'):
            raise 不懂(f"{s.詞[m]['原字']} 是剛放好的那些，還是別的，沒說")
        if len(們) > 1:
            raise 不懂(f"{s.詞[m]['原字']} 有好幾批，不知道是哪一批")
        x = 們[0]
        if 種 in ('交出去', '用錢換出去') and (not 從) and (not 到) and (x.在 is not None) and (not _主人(盤, s, 動, x, 種)):
            raise 不懂(f"{s.詞[m]['原字']} 是不是從那裡出去的，沒說")
        if 種 in ('交出去', '用錢換出去') and (not 從) and 到 and (別人的 := [y.誰的 for y in x.往外()[1:] if y != 外 and y.誰的]) and (not 主名 & {*別人的}) and (not (主 and 主[0] in s.代 and (not [y for y in 盤.堆們 if y.是人 and y.根 not in 別人的]))):
            raise 不懂(f"{s.詞[m]['原字']} 是不是從 {別人的[0]} 那裡出去的，沒說")
        單 = s.詞[m]['單複'] != '多'
        if n is None and s.提到.get(m) not in ('前面的', '誰的') and (not 單):
            raise 不懂(f"動了幾個 {s.詞[m]['原字']}，沒說")
        if n is None and 單 and (x.幾 != 1):
            raise 不懂(f"{s.詞[m]['原字']} 有 {x.幾} 個，不知道是哪一個")
        if n is not None and any((isinstance(y, 堆) and y.幾 != 1 for y in x.往外()[1:] if not y.是人)):
            x = 盤.少(x, n)
        else:
            if any((z.少自 is not None and (z.少自 in x.往外() or (x in z.少自.往外() and n not in (None, x.幾))) for z in 盤.堆們)):
                raise 不懂(f"前面少的是哪一個裡面的，沒說，現在又要動 {s.詞[m]['原字']}")
            x = 盤.分(x, n) if n is not None else x
    if 同處:
        那, 頂 = (s.地方(同處[0]), x.往外()[-1])
        if 頂 != 外 and 頂 is not 那:
            頂.在 = 那
    if 到:
        去 = s.地方(到[0])
        if (同處 or 外處) and 去.在 is None and (s.地方((同處 or 外處)[0]) is not 去):
            去.在 = s.地方((同處 or 外處)[0])
        怎 = '搬'
        if x in 去.往外():
            raise 不懂('自己放進自己裡面')
    elif 種 in ('拿到', '用錢換進來'):
        if len(主) != 1:
            raise 不懂('誰拿的，沒讀到')
        去, 怎 = (s.人(主[0]), '拿走')
    else:
        去, 怎 = (外, '沒了')
    s.動了.add(m)
    x.待過 += x.往外()[1:]
    x.在, x.怎麼走 = (去, 怎)
    if 去 != 外 and 去.是人 and (種 != '拿到') and (種 != '用錢換進來'):
        x.怎麼走 = '拿走'
    盤.走過.setdefault(k, []).append((x, x.幾))

def _主人(盤, s, 動, x, 種) -> bool:
    鏈 = [y for y in x.往外()[1:] if y != 外]
    if all((y.幾 != 1 for y in 鏈)) or (種 == '用錢換出去' and s.誰(動, '主') == ['空']) or s.修(動) & 字表['離開']:
        return True
    主 = s.誰(動, '主')
    if len(主) != 1:
        return False
    if 主[0] in s.代:
        return s.人(主[0]) in 鏈 if s.代[主[0]]['線索'].startswith('人') else not any((y.是人 for y in 鏈))
    return 主[0] in s.詞 and (s.人(主[0]) in 鏈 if s.是人(主[0]) else any((y.根 == s.根(主[0]) for y in 鏈)))

def _哪一個源(盤, s, 號):
    if s.是人(號):
        return s.人(號)
    if s.修(號) & 字表['別的']:
        raise 不懂(f"別的 {s.詞[號]['原字']} 是哪一個，沒說")
    們 = [x for x in 盤.找(s.根(號), s.修(號)) if x.在 != 外 and x.怎麼走 not in ('拿走', '沒了')]
    if len(們) != 1:
        raise 不懂(f"{s.詞[號]['原字']} 是哪一個，分不出來")
    n, _ = s.幾個(號)
    if 們[0].幾 == 1:
        return 們[0]
    if n is None or (s.詞[號]['單複'] == '多' and n is None):
        raise 不懂(f"{s.詞[號]['原字']} 有 {們[0].幾} 個，不知道是哪一個")
    if n != 1:
        raise 不懂('從好幾個裡面拿，每個拿幾個沒說')
    return 盤.分(們[0], 1)
