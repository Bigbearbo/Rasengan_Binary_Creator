# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
import 拔問
import 數詞
import 載入
import 螺旋語 as 語
from 基本 import 共用
from 基本.查 import 用處的字
from 常識 import 問值
from .傳行 import 清憑
我 = '數之間'
_字 = json.loads(載入.檔('概念/字表_數之間.json').read_text(encoding='utf-8'))
算的動作 = frozenset((k for k in _字['做'] if k not in ('take', 'increase', 'decrease', 'reduce')))
_往前 = 用處的字('往前')
_數名, _是, _做, _幾之, _哪個, _接著算, _過去 = (_字[k] for k in ('數的名字', '是', '做', '幾之', '哪個', '接著算', '過去'))
_哪個 = {**_哪個, **{問值.第幾的字(k): str(k) for k in range(1, 6)}}

class 不懂(Exception):
    pass

class 片:
    __slots__ = ('字', '原', '值', '位', '種')

    def __init__(self, 字, 原, 值, 位, 種):
        self.字, self.原, self.值, self.位, self.種 = (字.lower(), 原.lower(), 值, 位, 種)

    def __repr__(self):
        return self.字

def _幾倍(字: str) -> str:
    import 數詞
    return str(F(數詞.倍數詞[字]))

def _原(字: str) -> str:
    from 詞網帳 import wn
    w = 字.lower()
    if wn.morphy(w, 'v') == 'be':
        return 'be'
    底 = w[:-2] if w.endswith('er') else w[:-3] if w.endswith('est') else ''
    for x in (底 + 'e', 底, 底[:-1]) if 底 else ():
        if x in _哪個 or x in ('high', 'low'):
            return x
    return wn.morphy(w, 'a') or w

def 片們(行們) -> list:
    出 = {}
    for d in [d for d in 語.取欄(行們, '串') if d['位'] != '']:
        出[int(d['位'])] = 片(d['原字'], _原(d['原字']), None, int(d['位']), '串')
    for 種 in ('字', '詞', '動', '代'):
        for d in 語.取欄(行們, 種):
            if d['位'] != '':
                出[int(d['位'])] = 片(d['原字'], _原(d['原字']) if 種 == '字' else d.get('原形') or d['原字'], None, int(d['位']), 種)
    for d in 語.取欄(行們, '數'):
        if d['位'] == '':
            continue
        位, 字 = (int(d['位']), d['原字'].lower())
        if 字 in 數詞.冠:
            出[位] = 片(字, 字, None, 位, '串')
            continue
        if d['值'] == 'x':
            出[位] = 片(字, 字, 'x', 位, '數')
            continue
        try:
            值 = F(d['值'].removesuffix('*') if d.get('乘') == '*' else d['值'])
        except ValueError:
            continue
        for k in [k for k in 出 if 位 < k < 位 + len(字)]:
            del 出[k]
        出[位] = 片(字, 字, 值, 位, '數')
    全 = [出[k] for k in sorted(出)]
    return [t for t, 後 in zip(全, 全[1:] + [None]) if t.字 != ',' or (後 is not None and 後.字 in _接著算)]

class _讀:

    def __init__(self, 片們: list, 前: str=''):
        self.片, self.i, self.出, self.幾, self.報 = (片們, 0, [], 0, 0)
        self.前 = 前

    def 看(self, k=0):
        return self.片[self.i + k] if self.i + k < len(self.片) else None

    def 是(self, *字, k=0) -> bool:
        t = self.看(k)
        return t is not None and (t.字 in 字 or t.原 in 字 or (t.種 != '數' and t.字[-1:] == 's' and (t.字[:-1] in 字) and (t.字[:-1] in _字['得'])))

    def 吃(self, *字):
        if not self.是(*字):
            raise 不懂(f"要 {'／'.join(字)}，看到 {self.看()}")
        self.i += 1
        return self.片[self.i - 1]

    def 可吃(self, *字) -> bool:
        if self.是(*字):
            self.i += 1
            return True
        return False

    def 前果(self) -> int:
        if self.是('it', 'that'):
            return 1
        n = int(self.是('the'))
        return n + 1 if self.是(*_字['結果'], k=n) and (not self.是('of', 'between', k=n + 1)) else 0

    def 完(self) -> bool:
        return self.i >= len(self.片)

    def 用數(self) -> tuple:
        們 = [t for t in self.片[self.報:self.i] if t.種 == '數' and t.值 not in (None, 'x')]
        self.報 = max(self.報, self.i)
        return (' '.join((str(t.值) for t in 們)), ' '.join((str(t.位) for t in 們)))

    def 式(self, 算, 左, 右='') -> str:
        self.幾 += 1
        self.出.append(語.行('式', f'式{self.幾}', 算, 左, 右, *self.用數()))
        return f'式{self.幾}'

    def 等(self, 左, 右):
        self.出.append(語.行('等', 左, 右, *self.用數()))

    def 和(self, 停=()) -> str:
        t = self.看()
        if t is not None and t.種 == '數' and self.是(*_字['比它多少'], k=1) and self.是('than', k=2):
            加 = '減' if self.是(*_字['比它少'], k=1) else '加'
            self.i += 3
            底 = self.和(停)
            return self.式(加, 底, t.值)
        a = self.積(停)
        while True:
            原 = self.i
            頓 = self.可吃(',')
            if 停 and 頓 or (not 頓 and (not 停) and self.是('and') and self.是('then', k=1) and (self.看(2) is not None) and (self.看(2).字 in _過去)):
                if 頓:
                    self.i = 原
                    return a
                self.i += 2
            if self.可吃('plus', '+'):
                a = self.式('加', a, self.積(停))
            elif self.是('added') and self.是('to', 'with', k=1):
                self.i += 2
                a = self.式('加', self.和(停), a)
            elif self.可吃('minus', '-'):
                a = self.式('減', a, self.積(停))
            elif self.看() is not None and self.看().字 in _過去 and self.是('by', k=1) and (頓 or self.i > 原 or self.看().字 in ('increased', 'decreased', 'reduced')):
                算 = _過去[self.看().字]
                self.i += 2
                a = self.式(算, a, self.積(停))
            elif 頓 and self.可吃('times'):
                a = self.式('乘', a, self.積(停))
            else:
                self.i = 原
                return a

    def 積(self, 停=()) -> str:
        a = self.一個(停)
        while True:
            if self.可吃('times', 'time'):
                a = self.式('乘', a, self.一個(停))
            elif self.是('multiplied', 'divided') and self.是('by', k=1):
                算 = '乘' if self.看().字 == 'multiplied' else '除'
                self.i += 2
                a = self.式(算, a, a if self.可吃('itself') else self.一個(停))
            elif self.看() is not None and self.看().字 in _字['自乘']:
                self.i += 1
                a = self._自乘(a, _字['自乘'][self.片[self.i - 1].字])
            else:
                return a

    def _自乘(self, a: str, 幾次: int) -> str:
        出 = a
        for _ in range(幾次 - 1):
            出 = self.式('乘', 出, a)
        return 出

    def 一個(self, 停=()) -> str:
        self.可吃('the', 'a', 'an', 'my', 'your', 'his', 'her')
        t = self.看()
        if t is None:
            raise 不懂('句子還沒說完')
        if t.種 == '數' and (not (t.值 != 'x' and self.看(1) is not None and (self.看(1).原 in _數名 or (t.值 == 1 and self.是('of', k=1) and self.是('the', k=2) and self.是(*_數名, k=3))))):
            self.i += 1
            if t.值 == 'x':
                return 'x'
            if t.字 in _字['倍']:
                return self.式('乘', t.值, self.一個(停))
            if t.值.denominator != 1 and (not any((c.isdigit() or c == '.' for c in t.字))) or self.是('of'):
                self.可吃('of')
                return self.式('乘', t.值, self.一個(停))
            return str(t.值)
        if t.字 in _字['幾次方'] and self.是('of', k=1):
            self.i += 2
            return self._自乘(self.一個(停), _字['幾次方'][t.字])
        if t.字 in _字['正負'] and self.是(*_數名, k=1):
            self.出.append(語.行('幾個數', '那數', '1', _字['正負'][t.字], '', '', *self.用數()))
            self.i += 1
            t = self.看()
        if t.原 == 'value' and self.是('of', k=1):
            self.i += 2
            return self.一個(停)
        if t.原 in _幾之 and self.是('of', 'between', k=1):
            self.i += 2
            if (組 := self.一組()):
                return self.式({'加': '全加', '差': '相差', '乘': '全乘', '平均': '平均'}.get(_幾之[t.原]) or self.不會('好幾個數相除'), 組)
            if _幾之[t.原] == '平均':
                self.不會('把每個數都寫出來的平均')
            a = self.和(('and',))
            self.吃('and')
            return self.式(_幾之[t.原], a, self.和(停 or (',',)))
        if t.字 == 'one' and self.是('of', k=1) and self.是('the', k=2) and self.是(*_數名, k=3):
            self.i += 4
            return '組.一'
        if (極 := self.公()):
            return 極
        if t.原 in _字['原來的'] and self.是(*_數名, k=1):
            self.i += 1
        if t.原 in (*_數名, *_字['原來的']):
            self.i += 1
            if self.可吃(*_往前):
                self.可吃(*_字['這些'])
                self.吃(*_字['操作'])
            return '那數'
        if t.原 in _哪個 or (t.值 is not None and t.值 == 1 and (self.是(*_數名, k=1) or (self.是('of', k=1) and self.是('the', k=2) and self.是(*_數名, k=3)))):
            哪 = '一' if t.值 is not None else _哪個[t.原]
            self.i += 1
            if 哪 == '一' and self.可吃('of'):
                self.吃('the')
            self.可吃(*_數名)
            if self.可吃('of'):
                有 = self.可吃(*_字['這些'])
                if not self.一組():
                    while self.可吃(*_字['數的樣子']):
                        pass
                    self.可吃(*_數名) or (有 and self.片[self.i - 1].字 == 'them') or self.不會('the larger of 後面')
            return f'組.{哪}'
        if t.字 in ('it', 'that'):
            self.i += 1
            return self.前 or '那數'
        if self.前 and (n := self.前果()):
            self.i += n
            return self.前
        raise 不懂(f'{t.字} 不知道是什麼')

    def 不會(self, 說):
        raise 不懂(f'{說}，還不會')

    def 一組(self) -> str:
        原 = self.i
        self.可吃('the')
        t, 哪種, 隔, 倍 = (self.看(), [], '', '')
        if t is None or t.種 != '數' or t.值 in ('x',) or (t.值.denominator != 1) or (t.值 < 2):
            self.i = 原
            return ''
        self.i += 1
        while self.是(*_字['數的樣子']):
            哪種.append(self.看().字)
            self.i += 1
        if self.是('multiple') and self.是('of', k=1) and (self.看(2) is not None) and (self.看(2).種 == '數') and ('consecutive' in 哪種):
            倍 = str(self.看(2).值)
            self.i += 3
        elif self.是(*_數名):
            哪種 += ['integer'] if self.看().原 == 'integer' else []
            self.i += 1
        else:
            self.i = 原
            return ''
        if 'consecutive' in 哪種:
            隔 = 倍 or ('2' if {'even', 'odd'} & set(哪種) else '1')
        self.出.append(語.行('幾個數', '組', t.值, '偶' if 'even' in 哪種 else '奇' if 'odd' in 哪種 else '整' if {'integer', 'whole', 'natural', 'consecutive'} & set(哪種) else '', 隔, 倍, *self.用數()))
        return '組'

    def 公(self) -> str:
        if not (self.是(*_字['最大'], *_字['最小']) and self.是(*_字['公'], k=1) and self.是(*_字['因數'], *_字['倍數'], k=2) and self.是('of', k=3)):
            return ''
        大 = self.是(*_字['最大'])
        if 大 == self.是(*_字['倍數'], k=2):
            raise 不懂('最大的公倍數、最小的公因數，沒有這樣問的')
        self.i += 4
        a = None
        while True:
            t = self.看()
            if t is None or t.種 != '數' or t.值 == 'x' or (t.值.denominator != 1) or (t.值 <= 0):
                raise 不懂('公因數公倍數後面要是正整數')
            self.i += 1
            a = str(t.值) if a is None else self.式('公因' if 大 else '公倍', a, str(t.值))
            if self.可吃('and'):
                continue
            if self.看() is None or self.看().種 != '數':
                break
        if not a.startswith('式'):
            raise 不懂('只說了一個數')
        return a

    def 做的(self, 底=None) -> tuple:
        底 = 底 or self.前 or None
        t = self.看()
        算 = _做.get(t.原) if t is not None else None
        if not 算:
            raise 不懂(f'{t} 不是加減乘除的動作')
        被 = self.i and self.片[self.i - 1].原 == 'be'
        self.i += 1
        if 算 == '倍':
            if 底 is None or (not self.完() and (not self.是('and', 'then')) and (not self.前果())):
                底 = self.一個()
            else:
                self.i += self.前果()
            return self.式('乘', _幾倍(t.原), 底)
        if 算 in ('加', '減') and t.原 in ('add', 'subtract', 'take'):
            if 被 or self.完():
                raise 不懂('被動的加減')
            k = self.和(('to', 'from', 'and'))
            if 底 is not None and self.前果():
                self.i += self.前果()
                return self.式(算, 底, k)
            if not self.是('get', 'give', 'make', k=1) and self.可吃('to' if 算 == '加' else 'from'):
                if 底 is not None and self.前果():
                    self.i += self.前果()
                    return self.式(算, 底, k)
                return self.式(算, self.和(('and',)), k)
            if 底 is None:
                raise 不懂('加到哪裡沒說')
            return self.式(算, 底, k)
        n = self.前果()
        if 底 is not None and (self.是('by') or (n and (self.看(n) is None or self.看(n).字 == 'by' or self.看(n).種 == '數'))):
            a = 底
            self.i += n
        elif 底 is not None and self.看() is not None and (self.看().種 == '數') and (self.i + 1 == len(self.片)):
            return self.式(算, 底, self.積())
        else:
            a = self.和(('by', 'and'))
        if not self.可吃('by') and (not (self.看() is not None and self.看().種 == '數')):
            raise 不懂('乘幾、除以幾，沒說')
        return self.式(算, a, self.積(('and',)))

    def 一串(self, 底=None) -> str:
        a = self.做的(底)
        while True:
            原 = self.i
            self.可吃('and')
            self.可吃('then')
            if self.看() is not None and self.看().原 in _做 and (self.看().種 == '動' or self.看().原 in ('double', 'triple') or self.是('by', k=1)):
                a = self.做的(a)
            else:
                self.i = 原
                return a

    def 被步(self, a) -> str:
        始 = a
        while True:
            原 = self.i
            for 字 in (',', 'and', 'then'):
                self.可吃(字)
            self.i += self.前果()
            t = self.看()
            if t is not None and t.種 == '數' and self.是('added', 'subtracted', k=1 + self.是('be', k=1)):
                self.i += 1 + self.是('be', k=1)
                算 = _做[self.看().原 if self.看().原 in _做 else self.看().字[:-2]]
                self.i += 1
                if self.可吃('to', 'from') or self.是('it'):
                    self.i += self.前果() or self.不會('加到哪裡')
                a = self.式(算, a, str(t.值))
                continue
            有 = self.可吃('be')
            t = self.看()
            if t is not None and (有 or self.i > 原 or a != 始) and (t.字 in _過去) and (_過去[t.字] == '倍' or self.是('by', k=1)):
                self.i += 1
                if _過去[t.字] == '倍':
                    a = self.式('乘', _幾倍(t.原 if t.原 in _做 else t.字[:-1]), a)
                else:
                    self.i += 1
                    a = self.式(_過去[t.字], a, self.積(('and',)))
                continue
            self.i = 原
            return a

    def 做完(self, a):
        return self.式('到此', a) if self.完() else self.結果(a)

    def 結果(self, a):
        self.可吃('then')
        if self.可吃('to'):
            self.吃('get', 'give', 'make')
        elif self.可吃(*_字['人']):
            self.吃('get', 'have')
        else:
            self.可吃('the')
            self.吃('result', 'answer', 'total', 'sum', 'difference', 'product')
            self.吃('be', 'equal')
        self.等(a, self.和())

    def 句(self):
        if self.片[0].字 == 'how many' and self.是('time', 'times', k=2):
            self.i = 3
            self.可吃('do', 'does')
            a = self.積()
            self.吃('go')
            self.可吃('into')
            return self.出.append(語.行('求式', self.式('除', self.積(), a), *self.用數()))
        if self.是('what') or 拔問.是問(self.看().字 + ' it.'):
            return self.問()
        if len(self.片) == 3 and self.是('i', 'you', 'we') and self.是('get', k=1):
            self.i += 2
            return self.等('結果', self.和())
        if self.是('start', 'begin') and self.片[-1].種 == '數' and (len(self.片) == 2 + self.是('with', k=1)):
            self.i = len(self.片)
            return self.式('到此', str(self.片[-1].值))
        self.可吃('if', 'when', 'then')
        if self.前 and self.是(*_字['人']) and self.是(*_做, k=1):
            self.i += 1
        if self.可吃(*_字['人']) and (not self.是(*_做)):
            self.吃(*_字['想到'])
            self.可吃('of')
            if self.一個() != '那數':
                raise 不懂('想的不是一個數')
            self.可吃('and')
            self.可吃('then')
            return self.做完(self.一串('那數')) if self.是(*_做) else self.式('到此', '那數')
        if self.是('result', 'answer', k=int(self.是('the'))) and self.是('be', 'equal', k=1 + self.是('the')):
            self.i += 2 + self.是('the')
            return self.等('結果', self.和())
        t = self.看()
        if t is None:
            raise 不懂('空的句子')
        if t.原 in _做 and (not self.是('by', k=1)) and (t.種 != '數'):
            a = self.一串()
            if self.是(*_是):
                self.i += 1
                self.等(a, self.和())
            else:
                self.做完(a)
            return None
        if (組 := self.一組()):
            if self.可吃('add'):
                self.可吃('up')
                self.吃('to')
                return self.等(self.式('全加', 組), self.和())
            self.吃('have')
            self.可吃('a')
            w = self.看()
            if w is None or w.原 not in _幾之 or (not self.是('of', k=1)):
                raise 不懂('這幾個數有什麼，讀不懂')
            self.i += 2
            return self.等(self.式({'加': '全加', '差': '相差', '乘': '全乘', '平均': '平均'}.get(_幾之[w.原]) or self.不會('好幾個數相除'), 組), self.和())
        if self.可吃('their'):
            w = self.看()
            if w is None or w.原 not in _幾之:
                raise 不懂('their 後面讀不懂')
            self.i += 1
            self.吃('be', 'equal')
            return self.等(self.式({'加': '全加', '差': '相差', '乘': '全乘', '平均': '平均'}.get(_幾之[w.原]) or self.不會('好幾個數相除'), '組'), self.和())
        if self.看().種 == '數' and self.看().值 != 'x' and self.是('be', k=1) and self.是('added', 'subtracted', k=2) and self.是('to', 'from', k=3):
            k, 算 = (str(self.看().值), '加' if self.看(2).字 == 'added' else '減')
            self.i += 4
            a = self.式(算, self.和(('and',)), k)
            return self.做完(self.被步(a))
        a = self.和()
        原 = self.i
        if (b := self.被步(a)) != a:
            return self.做完(b)
        self.i = 原
        self.可吃('be')
        self.可吃('equal', 'give', 'yield') and self.可吃('to')
        if self.i == 原 or (self.片[self.i - 1].原 not in _是 and self.片[self.i - 1].字 not in ('to', 'equals', 'gives', 'yields')):
            raise 不懂(f'{self.看()} 這裡應該是「等於」')
        return self.等(a, self.和())

    def 問(self):
        self.i += 1
        if self.片[0].字 == 'what' and self.是(*_數名) and self.是('do', 'did', k=1) and self.是(*_字['人'], k=2) and self.是(*_字['一開始'], k=3):
            self.i += 4
            for 字 in ('with', 'of', 'at', 'first', 'in', 'mind'):
                self.可吃(字)
            self.出.append(語.行('求式', '那數', *self.用數()))
            return
        if self.片[0].字 == 'what' and self.是(*_數名) and self.是('do', 'did', *_字['人'], k=1):
            self.i += 1
        if self.片[0].字 == 'what' and (not self.是('do', 'did', *_字['人'])):
            self.可吃(*_數名)
            self.吃('be', 'equal')
        if self.可吃('do', 'did') or self.是(*_字['人']):
            self.吃(*_字['人'])
            self.吃('get', 'have')
            a = '結果' if self.完() else self.做什麼得()
        elif self.是(*_字['結果'], k=int(self.是('the'))) and (n := (1 + self.是('the'))) and (self.i + n == len(self.片) or self.看(n).字 in ('when', 'if') or (self.看(n + 1) is not None and self.看(n + 1).原 in _做)):
            self.i += n
            a = '結果' if self.完() else self.做什麼得()
        else:
            a = self.和()
        self.出.append(語.行('求式', a, *self.用數()))

    def 做什麼得(self) -> str:
        self.可吃('when', 'if', 'of')
        if self.是(*_字['人']) and self.是(*_做, k=1):
            self.i += 1
        if self.看() is not None and self.看().原 in _做 and (self.看().種 != '數'):
            return self.一串()
        a = self.積(('and',))
        if (b := self.被步(a)) == a:
            raise 不懂('做了什麼，沒讀到')
        return b

    def 整句(self):
        self.句()
        while not self.完():
            if self.出 and 語.種類(self.出[-1]) == '求式':
                raise 不懂(f'{self.看()} 沒讀進去')
            self.可吃('and')
            self.可吃('then')
            self.句()

def 歸我(行們, 前: str='') -> bool:
    片 = 片們(行們)
    for a, b, c in zip(片, 片[1:], 片[2:] + [None]):
        if a.原 == 'number' and b.字 == 'of' and (not (c is not None and c.原 in _數名)):
            return False
    if len(片) == 3 and 片[0].字 in ('i', 'you', 'we') and (片[1].原 == 'get') and (片[2].種 == '數'):
        return True
    小 = set(共用.表()['純算式的字'])
    if len(片) in (2, 3) and 片[0].原 in ('start', 'begin') and (片[-1].種 == '數') and (片[-1].值 != 'x') and all((p.字 == 'with' for p in 片[1:-1])):
        return True
    if 前 and any((p.原 in _做 for p in 片)) and all((p.種 == '數' and p.值 != 'x' or {p.字, p.原} & {*小, *_字['人'], *_做, 'it'} for p in 片)):
        return True
    if 片 and all((p.種 == '數' or {p.字, p.原} & 小 for p in 片)) and (sum((p.種 == '數' and p.值 != 'x' for p in 片)) > 1 or (片[0].字 == 'what' and 片[-1].原 in ('result', 'answer', 'get'))):
        return True
    return bool(語.取(行們, '串')) or any((p.原 in (*_數名, *_幾之) for p in 片)) or (len(片) in (3, 4) and 片[-3].原 in ('result', 'answer') and (片[-2].原 in ('be', 'equal')) and (片[-1].種 == '數')) or (len(片) > 2 and (片[0].原 in _做 or (片[0].原 == 'then' and 片[1].原 in _做)) and any((p.字 == 'it' for p in 片)))

def 讀(行們, 前: str='') -> list:
    if not 歸我(行們, 前):
        return []
    r = _讀(片們(行們), 前)
    try:
        r.整句()
    except (不懂, IndexError) as e:
        return [語.行('不懂', 我, str(e) or '句子還沒說完', '')]
    return r.出 + [r for d in 語.取欄(行們, '疑') if d['為什麼'].endswith(('沒有跟到東西', '沒讀到', '沒進任何一件事', '誰對誰不一樣', '名字前面有數')) or d['為什麼'].startswith('同一樣東西兩個數') for r in 清憑(行們, d, 我)]

def 樣子(行們) -> str:
    表 = {d['代號']: d for d in 語.取欄(行們, '式')}

    def 寫(x):
        if x not in 表:
            return x
        d = 表[x]
        兩 = [寫(d['左']), 寫(d['右']) if d['右'] else '']
        return f"({d['算']} {' '.join(sorted(兩) if d['算'] in ('加', '乘', '公因', '公倍') else 兩)})"
    出 = [f"{寫(d['左'])}={寫(d['右'])}" for d in 語.取欄(行們, '等')] + ['求 ' + 寫(d['代號']) for d in 語.取欄(行們, '求式')]
    return '；'.join(出 + ['組 ' + ' '.join((d['幾個'], d['哪種'], d['隔'])) for d in 語.取欄(行們, '幾個數')] + 語.取(行們, '不懂'))
