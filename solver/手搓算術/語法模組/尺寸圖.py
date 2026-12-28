# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from 尺寸句 import _詞, 不懂, 條件不夠, _單位, _記號, _體面, _圖形名, _單數, _句, 拆法
_屬維 = {'塊數': 0, '外面積': 2, '面積': 2, '表面積': 2, '體積': 3, '水量': 3, '空': 3, '剩': 2}
_公式 = {'長方': ['面積=長*寬', '周長=2*(長+寬)', '體積=面積*高', '水量=面積*水深', '外長=長+2*環寬', '外寬=寬+2*環寬', '外面積=外長*外寬'], '正方': ['面積=邊*邊', '周長=4*邊', '體積=面積*高'], '正方體': ['體積=邊*邊*邊', '表面積=6*邊*邊'], '圓': ['面積=π*半徑*半徑', '周長=2*π*半徑', '直徑=2*半徑'], '三角': ['面積=底*高/2'], '箱': ['表面積=2*(長*寬+長*高+寬*高)', '稜和=4*(長+寬+高)', '底周=2*(長+寬)'], '塊': [], '線': []}

class _表:

    def __init__(self):
        self.件, self.值, self.倍, self.和, self.佔 = ([], {}, [], [], {})
        self.比例, self.比單, self.π, self.主, self.單們, self.制 = (None, None, None, None, [], None)
        self.缺, self.圍, self.切 = ([], None, None)
        self.所求 = None
        self.給 = []

    def 找(self, 誰, 屬=None):
        if 誰 is None:
            有 = [i for i, d in enumerate(self.件) if 屬 is None or self.會(i, 屬)]
            if len(有) > 1 and 屬 in ('面積', '剩'):
                有 = [i for i in 有 if not self.是塊(i)]
            if len(有) != 1:
                raise 不懂('沒說是誰的')
            return 有[0]
        if 誰['冠'] == 'it':
            if self.主 is None:
                raise 不懂('it 是誰')
            return self.主
        if 誰.get('件', 1) != 1:
            raise 不懂('好幾件')
        同 = [i for i, d in enumerate(self.件) if d['名'] == 誰['名']]
        if not 同 and 誰['名'] == 'floor' and (誰['冠'] == 'the'):
            同 = [i for i, d in enumerate(self.件) if d['名'] in _詞['有地板']]
        if 誰['冠'] in ('a', 'an', 'another', '數', None):
            if self.所求 == '問' and len(同) == 1:
                return 同[0]
            if 同 and self.所求 != '問':
                raise 不懂('又一個同名的')
            return self.新(誰)
        if len(同) == 1:
            return 同[0]
        if 同:
            raise 不懂('哪一個')
        if self.所求 == '問':
            raise 不懂('問的東西沒說過')
        return self.新(誰)

    def 是塊(self, i):
        return any((j == i for 佔 in self.佔.values() for j, *_ in 佔))

    def 新(self, 誰):
        名, 形 = (誰['名'], 誰['形'])
        類 = _圖形名.get(名) or 形 or ('線' if 名 in _詞['線'] and 名 not in _體面 or 名 == '點' else '長方' if 名 in _體面 else '塊')
        if 名 in _詞['體'] and (類 == '三角' or (類 == '圓' and 名 not in _詞['平的體'])):
            raise 不懂('圓柱這種不會')
        self.件.append({'名': 名, '類': 類, '體': 名 in _詞['體'], '平': 名 in _詞['平的體']})
        return len(self.件) - 1

    def 會(self, i, x):
        類 = self.件[i]['類']
        if x in ('底面積', '底周', '表面積', '稜和', '空', '水深', '水量') and 類 == '長方':
            return self.件[i]['體'] or x == '水深' or x == '水量'
        if x == '稜和':
            return 類 == '正方體'
        if x == '周長' and self.件[i]['體'] and (not self.件[i].get('平')):
            return False
        if x in ('剩',):
            return 類 not in ('線', '正方體')
        if x in ('空', '水深', '水量'):
            return self.件[i]['體'] or 類 == '長方'
        if x in ('圖長', '實長'):
            return 類 == '線'
        return any((x in re.findall('[^\\s=+\\-*/()\\d.π]+', 式) for 式 in _公式[類])) or (類 == '塊' and x == '面積')

    def 記(self, i, x, v):
        x = '面積' if x == '底面積' else x
        名, d = (v[1], self.件[i])
        if x == '底' and d['類'] == '長方':
            raise 不懂('底是什麼')
        if x == '面積' and v[2] and (v[2][3] != 2) or (not self.會(i, x) and x != '剩'):
            if d['類'] == '塊' and x in ('長', '寬'):
                d['類'] = '長方'
            else:
                raise 不懂(f"{d['名']} 沒有 {x}")
        if v[2] and v[2][3] != _屬維.get(x, 1):
            raise 不懂('單位對不上')
        self.放((i, x), v)

    def 放(self, 格, v):
        單 = v[2]
        if v[1] is None:
            if not isinstance(self.所求, str):
                raise 不懂('描述句沒有空格')
            self.所求 = (格, 單)
            return
        if v[1] <= 0:
            raise 不懂('不是正數')
        self.看單位(單)
        w = v[1] * 單[1] ** 單[3]
        if self.值.get(格, w) != w:
            raise 不懂('同一格兩個數')
        self.值[格] = w
        self.給.append(格)

    def 看單位(self, 單):
        if self.制 not in (None, 單[2]):
            raise 不懂('公制英制混用')
        self.制 = 單[2]
        self.單們.append(單)

    def 剩格(self, i):
        份 = self.佔.get(i, [])
        if not 份:
            raise 不懂('還沒有東西佔掉')
        格 = (i, f'剩{len(份)}')
        if not any((z[1][0] == 格 for z in self.和)):
            self.和.append(((i, '面積'), [格, *[self.總塊(j, 件) for j, 件, _ in 份]]))
        return 格

    def 總塊(self, j, 件):
        if 件 == 1:
            return (j, '面積')
        格 = (j, '全部')
        if not any((z[0] == 格 for z in self.倍)):
            self.倍.append((格, (j, '面積'), F(件)))
        return 格

    def 整塊(self, 底):
        if isinstance(底, dict):
            return self.找(底)
        有 = [i for i, d in enumerate(self.件) if d['類'] in ('長方', '正方', '圓', '三角') and (not d['體'] or d.get('平')) and (not self.是塊(i))]
        if len(有) != 1:
            raise 不懂('佔的是哪一塊')
        return 有[0]

    def 收(self, 事):
        類 = 事[0]
        if 類 == '兩':
            self.收(事[1])
            self.收(事[2])
        elif 類 == '述':
            self.述(事[1], 事[2])
        elif 類 == '比例':
            if self.比例 is not None or 事[1] <= 0 or 事[1] == 1:
                raise 不懂('兩個比例')
            self.比例, self.比單 = (事[1], dict(zip(('實長', '圖長'), 事[2:])))
        elif 類 == 'π':
            self.π = 事[1]
        elif 類 == '換算':
            甲, 乙 = (事[1], 事[2])
            if 甲[1] is None or 乙[1] is None or 甲[1] * 甲[2][1] ** 甲[2][3] != 乙[1] * 乙[2][1] ** 乙[2][3]:
                raise 不懂('換算對不上')
        elif 類 == '線':
            _, 誰, x, v = 事
            if v[2] and v[2][3] != 1:
                raise 不懂('單位對不上')
            線們 = [i for i, d in enumerate(self.件) if d['類'] == '線']
            if 誰 is None or 誰['冠'] == 'it':
                if len(線們) != 1:
                    raise 不懂('哪一條')
                i = 線們[0]
            else:
                i = self.找(誰)
            if self.件[i]['類'] != '線':
                raise 不懂('不是一條線')
            self.主 = i
            self.放((i, x), v)
        elif 類 == '佔':
            self.佔地(*事[1:])
        elif 類 == '同佔':
            _, 種, 多, 底 = 事
            j = next((i for i, d in enumerate(self.件) if d['名'] == 種))
            整 = self.找(底) if isinstance(底, dict) else self.整塊(None)
            if self.佔.get(整):
                raise 不懂('佔兩次')
            self.佔[整] = [(j, 1, 種)]
            self.倍.append(((j, '面積'), (整, '面積'), 多[1]))
            self.給.append(('倍', len(self.倍) - 1))
        elif 類 == '自大':
            _, 誰, v = 事
            if any((d['類'] != '線' and d['名'] != 誰['名'] for d in self.件)):
                raise 不懂('佔別人的')
            self.述(誰, (('屬', '面積' if v[2][3] == 2 else '體積', v),))
        elif 類 == '剩':
            _, 種, 多, 底 = 事
            if 多[0] != '量':
                raise 不懂('剩下幾分之幾')
            self.放(self.剩問(None if 底 == '剩' else 底, 種), 多)
        elif 類 == '含':
            _, 整, 塊 = 事
            i = self.整塊(整)
            if self.件[i]['體']:
                raise 不懂('箱子裡的東西')
            k = self.主
            j = self.新(塊)
            if self.件[j]['類'] == '線':
                self.件[j]['類'] = '塊'
            for z in 塊['性']:
                self.記(j, z[1], z[2])
            self.佔.setdefault(i, []).append((j, 塊['件'], self.件[j]['名']))
            self.主 = i if k is None else k
        elif 類 == '滿':
            i = self.找(事[1]) if 事[1] else self.找(None, '空') if self.主 is None else self.主
            if not self.件[i]['體'] or not 0 < 事[2] <= 1:
                raise 不懂('幾分滿')
            self.倍.append(((i, '水量'), (i, '體積'), 事[2]))
            self.給.append(('倍', len(self.倍) - 1))
        elif 類 == '缺口':
            i = self.整塊(None)
            self.缺.append((格 := (i, f'缺{len(self.缺)}')))
            self.放(格, 事[1])
        elif 類 == '環':
            i = self.整塊(None)
            if (i, '環寬') in self.值 or self.件[i]['類'] != '長方':
                raise 不懂('兩圈')
            self.件.append({'名': 事[1], '類': '塊', '體': False})
            j = len(self.件) - 1
            self.放((i, '環寬'), 事[2])
            self.和.append(((i, '外面積'), [(i, '面積'), (j, '面積')]))
        elif 類 == '切':
            _, 名, 形, v = 事
            i = self.整塊(None) if 形 == 'squares' else self.找(None, '體積')
            if self.切 or any((d['名'] == _單數(名) for k, d in enumerate(self.件) if k != i)):
                raise 不懂('切兩次')
            self.件.append({'名': _單數(名), '類': '正方' if 形 == 'squares' else '正方體', '體': False})
            j = len(self.件) - 1
            self.放((j, '邊'), v)
            self.切 = (i, j, '面積' if 形 == 'squares' else '體積')
        elif 類 == '圍':
            _, 物, 不滿, 空, *_x = 事
            i = self.整塊(None)
            if 不滿:
                self.圍 = '不滿'
            elif self.圍 is None:
                self.圍 = 物
            if 空:
                if self.圍 == '不滿':
                    raise 條件不夠('圍的不是整塊')
                if 物 not in ('fence', 'fencing', self.圍):
                    raise 不懂('沒有拿它圍')
                self.放((i, '圍長'), 空)
        elif 類 == '塊數':
            if not self.切 or _單數(事[1]) not in (self.件[self.切[1]]['名'], 'piece'):
                raise 不懂('沒有切')
            self.所求 = ((self.切[1], '塊數'), None)
        elif 類 == '餘':
            i = self.整塊(None)
            if not self.佔.get(i):
                raise 不懂('還沒有東西佔掉')
            格 = self.剩格(i)
            self.件.append({'名': 事[1], '類': '塊', '體': False})
            j = len(self.件) - 1
            self.倍.append(((j, '面積'), 格, F(1)))
            self.佔[i].append((j, 1, 事[1]))
        else:
            raise 不懂(類)

    def 剩問(self, 誰, 種):
        i = self.整塊(誰 if isinstance(誰, dict) else None)
        份 = self.佔.get(i, [])
        if 種 and [z[2] for z in 份] != [種]:
            raise 不懂('扣掉哪一塊')
        return self.剩格(i)

    def 述(self, 誰, 性):
        if isinstance(誰, tuple):
            種 = _單數(誰[1])
            有 = [i for i, d in enumerate(self.件) if d['名'] == 種]
            if len(有) != 1:
                raise 不懂('沒有這一塊')
            i = 有[0]
        else:
            屬 = 性[0][1]
            i = self.找(誰, 屬 if not isinstance(屬, tuple) else '剩')
        if 誰 is not None and (not isinstance(誰, tuple)):
            for z in 誰['性']:
                self.記(i, z[1], z[2])
        for _, x, v in 性:
            if isinstance(x, tuple) or x == '剩':
                self.放(self.剩問({'冠': 'the', '名': self.件[i]['名'], '形': None}, x[1] if isinstance(x, tuple) else None), v)
            elif x == '空':
                if v[2] and v[2][3] != 3:
                    raise 不懂('單位對不上')
                self.和.append(((i, '體積'), [(i, '空'), (i, '水量')]))
                self.放((i, '空'), v)
            else:
                if x == '面積' and self.件[i]['體'] and (not self.件[i].get('平')):
                    raise 不懂('箱子的面積是哪一面')
                self.記(i, x, v)
        if not self.是塊(i) or self.主 is None:
            self.主 = i

    def 佔地(self, 種, 件, 多, 底):
        if 多[0] == '量' and 多[1] is None:
            有 = [i for i, d in enumerate(self.件) if d['名'] == 種 and (self.是塊(i) or d['類'] == '塊')]
            if len(有) != 1 or 件 != 1:
                raise 不懂('沒有這一塊')
            self.放((有[0], '面積'), 多)
            return
        同 = [i for i, d in enumerate(self.件) if d['名'] == 種]
        if 同:
            raise 不懂('又佔一次')
        整 = None
        if not isinstance(底, dict) and 多[0] == '量' and (not any((d['類'] in ('長方', '正方', '圓', '三角') for d in self.件))):
            pass
        else:
            整 = self.整塊(底 if isinstance(底, dict) else None)
        self.件.append({'名': 種, '類': '塊', '體': False})
        j = len(self.件) - 1
        if 多[0] == '量':
            if 多[2] and 多[2][3] != 2:
                raise 不懂('單位對不上')
            self.放((j, '面積'), 多)
        else:
            if not 0 < 多[1] <= 1 or 件 != 1:
                raise 不懂('佔的比例')
            右 = self.剩格(整) if 底 == '剩' else (整, '面積')
            self.倍.append(((j, '面積'), 右, 多[1]))
            self.給.append(('倍', len(self.倍) - 1))
        if 整 is not None:
            self.佔.setdefault(整, []).append((j, 件, 種))

    def 關係(self):
        出 = []
        for i, d in enumerate(self.件):
            有 = {x for e, x in [*self.值, *[z for r in self.倍 for z in r[:2]], *[z for r in self.和 for z in (r[0], *r[1])], self.所求[0]] if e == i}
            if d['名'] in _詞['直立'] and (not d['體']) and (d['類'] == '長方') and ('高' in 有) and ('長' not in 有) and (not {'體積', '水深', '水量'} & 有):
                出.append(('式', i, '面積=高*寬'))
                出.append(('式', i, '周長=2*(高+寬)'))
                continue
            for 式 in _公式[d['類']] + (_公式['箱'] if d['體'] and d['類'] == '長方' else ['稜和=12*邊'] if d['類'] == '正方體' else []):
                if d['體'] and (not d.get('平')) and 式.startswith('周長'):
                    continue
                if 'π' in 式:
                    if self.π is None:
                        continue
                    式 = 式.replace('π', str(self.π)) if self.π.denominator == 1 else f"{式.replace('π', str(self.π.numerator))}/{self.π.denominator}"
                出.append(('式', i, 式))
            if d['類'] == '線' and self.比例:
                出.append(('倍', (i, '實長'), (i, '圖長'), self.比例))
            if i == self.所求[0][0] and self.所求[0][1] == '圍長':
                出.append(('和', (i, '周長'), [(i, '圍長'), *[z for z in self.缺 if z[0] == i]]))
        if self.切:
            i, j, x = self.切
            出.append(('積', (i, x), (j, x), (j, '塊數')))
        出 += [('倍', *z) for z in self.倍]
        出 += [('和', *z) for z in self.和]
        return 出

def _格們(r):
    if r[0] == '式':
        return [(r[1], x) for x in dict.fromkeys(re.findall('[^\\s=+\\-*/()\\d.]+', r[2]))]
    if r[0] == '倍':
        return [r[1], r[2]]
    if r[0] == '積':
        return [r[1], r[2], r[3]]
    return [r[1], *r[2]]

def _驗(r, 值):
    if r[0] == '倍':
        return 值[r[1]] == 值[r[2]] * r[3]
    if r[0] == '和':
        return 值[r[1]] == sum((值[z] for z in r[2]))
    if r[0] == '積':
        return 值[r[1]] == 值[r[2]] * 值[r[3]]
    左, 右 = r[2].split('=')
    return 值[r[1], 左] == _算(右, r[1], 值)

def _算(式, i, 值):
    import ast

    def 走(n):
        if isinstance(n, ast.Constant):
            return F(str(n.value))
        if isinstance(n, ast.Name):
            return 值[i, n.id]
        a, b = (走(n.left), 走(n.right))
        return a + b if isinstance(n.op, ast.Add) else a - b if isinstance(n.op, ast.Sub) else a * b if isinstance(n.op, ast.Mult) else a / b
    return 走(ast.parse(式, mode='eval').body)

def _推(r, 缺, 值):
    if r[0] == '倍':
        return 值[r[2]] * r[3] if 缺 == r[1] else 值[r[1]] / r[3]
    if r[0] == '積':
        return 值[r[2]] * 值[r[3]] if 缺 == r[1] else 值[r[1]] / 值[r[3] if 缺 == r[2] else r[2]]
    if r[0] == '和':
        return sum((值[z] for z in r[2])) if 缺 == r[1] else 值[r[1]] - sum((值[z] for z in r[2] if z != 缺))
    左, 右 = r[2].split('=')
    if 缺[1] == 左:
        return _算(右, r[1], 值)
    目 = 值[r[1], 左]
    f = lambda v: _算(右, r[1], {**值, 缺: F(v)})
    次 = len(re.findall(f'(?<![^\\s=+\\-*/()\\d.]){缺[1]}(?![^\\s=+\\-*/()\\d.])', 右)) if '+' not in 右 else 1
    if 次 == 1:
        b = f(0)
        k = f(1) - b
        return (目 - b) / k if k else None
    k = 目 / f(1)
    for 根 in (round(float(k) ** (1 / 次) * 1000),):
        if F(根, 1000) ** 次 == k:
            return F(根, 1000)
    return None

def 挖空(問: str) -> list[str]:
    問 = re.sub('[?.!\\s]+$', '', 問.strip())
    問 = re.sub('(?i), (in [a-z ]+),', ' \\1', 問)
    U = '(?:(?:square|cubic) )?[a-zA-Z]+'
    問 = re.sub('(?i)^(how many .+? (?:is|are)) there (in )', '\\1 \\2', 問)
    單 = ''
    if (m := re.search(f'(?i),? in ({U})$', 問)):
        if _記號(f'¿ {m[1]}') == [('量', None, None)] or (len(_記號(f'¿ {m[1]}')) == 1 and _記號(f'¿ {m[1]}')[0][2]):
            單, 問 = (' ' + m[1], 問[:m.start()])
    出 = []
    if (m := re.match("(?i)^(?:find|calculate|compute|determine|work out|what is|what's|what are|what was) (.+)$", 問)):
        出.append(f'{m[1]} is ¿{單}')
        if (n := re.match(f'(?i)^(.+? (?:length|distance|area|volume|height|depth|width)) in ({U}) (of .+|between .+|on .+)$', m[1])):
            出.append(f'{n[1]} {n[3]} is ¿ {n[2]}')
        if (n := re.match('(?i)^(the (?:area|length|distance)) (?:that is |which is )?(on the map|left|remaining|.*)$', m[1])):
            出.append(f'¿ {n[2]}' if n[2].lower() in ('left', 'remaining') else f'¿{單} is {n[2]}')
        if (n := re.match('(?i)^(the .+?) (on the map)$', m[1])):
            出.append(f'{n[1]} is ¿{單} {n[2]}')
    if (m := re.match('(?i)^how (long|wide|high|tall|deep|far apart) (?:is|are|was|were) (it|they|(?:the|its|a) .+?)( on the map| in reality| in real life)?$', 問)):
        形 = m[1].lower().replace('far ', '')
        出.append(f"{m[2]} {('are' if 形 == 'apart' else 'is')} ¿{單} {形}{m[3] or ''}")
    if (m := re.match(f'(?i)^how (?:far|long) is (it around .+|one (?:edge|side)|(?:one|a|each) (?:full |complete )?(?:lap|trip|side|edge)\\b.*)$', 問)):
        出.append(m[1].replace('it around', f'it is ¿{單} around', 1) if m[1].startswith('it') else f'its side is ¿{單}' if re.search('(?:edge|side)$', m[1]) else re.sub('(?i)^one', 'a', m[1]) + f' is ¿{單}')
    if (m := re.match(f'(?i)^how many ({U})(?: of ([a-z]+))? (fills? .+|(?:can|could|will) (it|the [a-z]+) hold(?: when full)?)$', 問)):
        尾 = f' of {m[2]}' if m[2] else ''
        出.append(f'{m[4]} can hold ¿ {m[1]}{尾}' if m[4] else f'¿ {m[1]}{尾} {m[3]}')
    if (m := re.match(f'(?i)^how many ({U}) (long|wide|high|tall|deep|apart) (?:is|are) (it|they|(?:the|its) .+?)( on the map| in reality)?$', 問)):
        出.append(f"{m[3]} is ¿ {m[1]} {m[2]}{m[4] or ''}")
    if (m := re.match(f'(?i)^how many ({U})(?: of ([a-z ]+?))? (is|are|remains?|do|does|can) (.+)$', 問)):
        空, 種, 動, 後 = (f'¿ {m[1]}', m[2], m[3].lower(), m[4])
        if 動 in ('do', 'does', 'can') and (not (動 == 'can' and re.search('(?i)\\b(?:hold|contain)$', 後))):
            if (n := re.match('(?i)^((?:the|it|its|they)\\b.*?) (cover|take up|occupy|hold|contain|have)$', 後)):
                出.append(f'{n[1]} {n[2]} {空}' + (f' of {種}' if 種 else ''))
        else:
            頭 = f'{空} of {種}' if 種 and 種.split()[0].lower() in ('the', 'it', 'its') else 空
            出.append(f'{頭} {動} {後}')
            if 種 and 種.lower() in _詞['裝的']:
                出.append(f'{空} of {種} {動} {後}')
    if (m := re.match('(?i)^(?:how much|what)(?: of the)?(?: [a-z]+)? (?:area|space|land|floor|wall|ground|lawn)(?: of (?:the )?[a-z]+)? (is|are|was|remains?)(?: (.+))?$', 問)):
        出.append(f"¿{單} {('is' if m[1].startswith('remain') and m[2] else m[1])} {m[2] or ''}".strip())
    if (m := re.match('(?i)^how many ([a-z]+)(?: of [a-z]+)? ((?:are there|can be made|(?:does|did|will) (?:he|she|they) (?:have|get|make)|will cover the floor|are needed|are made)\\b.*)$', 問)):
        出.append(f'¿ {m[1]} {m[2]}')
    塊 = '|'.join(_詞['小塊'])
    if (m := re.match(f'(?i)^how many ({塊}) (.+)$', 問)):
        出.append(f'¿ {m[1]} {m[2]}')
    if (m := re.match(f'(?i)^how many (?:such |small |square )?({塊}) (.+)$', 問)):
        出.append(f'¿ {m[1]} {m[2]}')
    if (m := re.match(f"(?i)^how (?:many ({U}) of|much|many) ({'|'.join(_詞['圍物'])}) (.+)$", 問)):
        出.append(f"¿ {m[1] or ''} of {m[2]} {m[3]}" if m[1] else f'¿{單} of {m[2]} {m[3]}')
    if (m := re.match(f"(?i)^how long is the ({'|'.join(_詞['圍物'])})( around .+)?$", 問)):
        出.append(f"¿{單} of {m[1]} needed{m[2] or ''}")
    if (m := re.match(f"(?i)^(?:what is the )?(?:total )?length of (?:the )?({'|'.join(_詞['圍物'])})( .+)?$", 問)):
        出.append(f"¿{單} of {m[1]} needed{m[2] or ''}")
    if (m := re.match(f'(?i)^how many ({U}) is ((?:its|the) (?:volume|area|perimeter)(?: of the [a-z]+)?)$', 問)):
        出.append(f'{m[2]} is ¿ {m[1]}')
    if (m := re.match(f'(?i)^how many ({U}) of ([a-z]+) (?:did (?:he|she|they) (?:use|pour in|need)|were (?:poured in|used|needed)|is that)$', 問)):
        出.append(f'it contains ¿ {m[1]} of {m[2]}')
    if (m := re.match('(?i)^how much space does (it|(?:a|the) [a-z ]+?) take up$', 問)):
        出.append(f'its volume is ¿{單}' if m[1].lower() == 'it' else f'the volume of {m[1]} is ¿{單}')
    if (m := re.match('(?i)^how much of ((?:the|its) [a-z]+) (is|are|was|remains?)(?: (.+))?$', 問)):
        出.append(f"¿{單} of {m[1]} {('is' if m[2].startswith('remain') else m[2])} {m[3] or 'left'}")
    if (m := re.match('(?i)^(?:how much|what)(?: [a-z]+)? area (?:does|do|will) (.+?) (cover|take up|occupy)$', 問)):
        出.append(f'{m[1]} {m[2]} ¿{單}')
    if (m := re.match('(?i)^how much (water|space) (?:is|are) (?:in (?:it|the [a-z]+))$', 問)):
        出.append(f'it contains ¿{單} of {m[1]}')
    return 出

def _讀進(表, s):
    import copy
    好 = {}
    人名 = {w.lower() for w in re.findall('(?<=[a-z,] )[A-Z][a-z]+', s)}
    if (m := re.match(f"(?:Mrs? |Ms |Dr |Uncle |Aunt |Coach )?([A-Z][a-z]+) (?:{'|'.join(_詞['人的動作'])})\\b", s.replace('.', '', 1) if re.match('(?:Mrs?|Ms|Dr)\\.', s) else s)):
        人名 |= {m[1].lower(), 'mr', 'mrs', 'ms', 'dr', 'coach'}
    for 事 in _句(_記號(s), [d['名'] for d in 表.件], 人名).句():
        新 = copy.deepcopy(表)
        try:
            新.收(事)
        except 不懂:
            continue
        好.setdefault(repr((新.件, sorted(新.值.items(), key=repr), 新.倍, 新.和, 新.比例, 新.π, 新.所求)), 新)
    if len(好) != 1:
        raise 不懂(('讀不出：' if not 好 else '有兩種讀法：') + s[:60])
    return next(iter(好.values()))

def _讀描述(表, s):
    try:
        return _讀進(表, s)
    except 不懂 as e:
        因 = e
    for 先, 後 in 拆法(s):
        try:
            return _讀描述(_讀描述(表, 先), 後)
        except 不懂:
            continue
    raise 因

def 建表(句們) -> _表:
    表 = _表()
    for s in 句們:
        表 = _讀描述(表, s)
    return 表

def 問表(表, 問) -> _表:
    import copy
    底 = copy.deepcopy(表)
    底.所求 = '問'
    好 = {}
    for s in 挖空(問):
        try:
            新 = _讀進(底, s)
        except 不懂:
            continue
        if isinstance(新.所求, tuple) and len(新.件) == len(表.件) and (新.值 == 表.值):
            好.setdefault(repr(新.所求[0]), 新)
    if len(好) != 1:
        raise 不懂('問句讀不出' if not 好 else '問句兩種讀法')
    return next(iter(好.values()))

def 連(表):
    求 = 表.所求[0]
    值, 源 = (dict(表.值), {})
    剩 = 表.關係()
    動 = True
    while 動:
        動 = False
        for r in list(剩):
            缺 = [z for z in dict.fromkeys(_格們(r)) if z not in 值]
            if len(缺) > 1:
                continue
            剩.remove(r)
            動 = True
            if not 缺:
                if not _驗(r, 值):
                    raise 不懂('數字對不起來')
                continue
            v = _推(r, 缺[0], 值)
            if v is None:
                raise 不懂('開不盡')
            if v <= 0:
                raise 不懂('佔的比整塊大')
            值[缺[0]] = v
            源[缺[0]] = r
    if 求 not in 值:
        raise 不懂('推不到所求')
    if 表.切:
        i, j, x = 表.切
        邊們 = [值.get((i, y)) for y in (('長', '寬') if x == '面積' else ('長', '寬', '高'))]
        if 表.件[i]['類'] != '長方':
            邊們 = [值.get((i, '邊'))]
        if None in 邊們 or any(((b / 值[j, '邊']).denominator != 1 for b in 邊們)):
            raise 不懂('切不剛好')
    到, 堆, 關 = (set(), [求], [])
    while 堆:
        z = 堆.pop()
        if z in 到:
            continue
        到.add(z)
        if z in 源 and 源[z] not in 關:
            關.append(源[z])
            堆 += [y for y in _格們(源[z]) if y != z]
    群 = {求[0]}
    動 = True
    while 動:
        加 = {z[0] for r in 表.關係() if {z[0] for z in _格們(r)} & 群 for z in _格們(r)} - 群
        if 表.切 and {*表.切[:2]} & 群:
            加 |= {*表.切[:2]} - 群
        加 |= {k for i, 份 in 表.佔.items() for k in (i, *(z[0] for z in 份)) if ({i} | {z[0] for z in 份}) & 群} - 群
        動 = bool(加)
        群 |= 加
    for g in 表.給:
        件們 = {z[0] for z in 表.倍[g[1]][:2]} if g[0] == '倍' else {g[0]}
        if not 件們 & 群:
            raise 不懂('有數跟所求沒關係')
    if 表.比例 and 表.件[求[0]]['類'] != '線':
        raise 不懂('有數沒用到')
    return 關

def _出單位(表):
    格, 單 = 表.所求
    if 格[1] == '塊數':
        return ('', F(1), None, 0)
    維 = _屬維.get('剩' if 格[1].startswith('剩') else 格[1], 1)
    if 單 is not None:
        if 單[3] != 維 or (表.制 not in (None, 單[2]) and 單[2] != 表.制):
            raise 不懂('問的單位對不上')
        return 單
    if 格[1] in (表.比單 or ()):
        return 表.比單[格[1]]
    候 = {u[:3] for u in 表.單們 if u[3] == 維} or {u[:3] for u in 表.單們}
    if len(候) != 1:
        raise 不懂('沒說用什麼單位')
    u = next(iter(候))
    return (*u, 維)

def 讀(讀者, 句們) -> str | None:
    句們 = list(句們)
    尾 = []
    while len(句們) > 2 and re.match('(?i)^use\\b', 句們[-1]) and (not 句們[-1].endswith('?')):
        尾.append(句們.pop())
    問 = 句們.pop() if 句們 else ''
    if (m := re.match('(?i)^(using pi = [\\d.]+), (.+)$', 問)):
        尾.append(m[1])
        問 = m[2]
    文 = ' '.join(句們)
    if not re.search('\\d', 文 + 問) or not any((_單位(w.lower()) for w in re.findall('[A-Za-z]+', 文 + ' ' + 問))):
        return '不歸'
    讀者.尺寸因 = None
    try:
        表 = 問表(建表([*句們, *尾]), 問)
        關 = 連(表)
        單 = _出單位(表)
    except 條件不夠 as e:
        讀者.尺寸因 = str(e)
        return f'【規則守門】都讀懂了，條件不夠（{e}）'
    except 不懂 as e:
        讀者.尺寸因 = str(e)
        return '不歸'
    return _寫(讀者, 表, 關, 單)

def _寫(讀者, 表, 關, 單):
    import 圖形
    簿 = 讀者.簿
    物 = 簿.物號('長')
    格號 = {}

    def 號(z):
        if z not in 格號:
            格號[z] = n = 簿.新量名('屬')
            簿.量名[n] = 表.值.get(z)
        return 格號[z]
    for r in 關:
        for z in _格們(r):
            號(z)
        if r[0] == '倍':
            簿.事實.append(('比較', f'R{len(簿.事實)}', 0, 號(r[1]), 號(r[2]), 物, '倍', r[3]))
        elif r[0] == '積':
            簿.事實.append(('比較', f'R{len(簿.事實)}', 0, 號(r[1]), 號(r[2]), 物, '倍', 號(r[3])))
        elif r[0] == '和':
            簿.事實.append(('加總', f'R{len(簿.事實)}', 0, 號(r[1]), [號(z) for z in r[2]]))
        else:
            左, 右 = r[2].split('=')
            名 = {z[1]: 號(z) for z in _格們(r)}
            舊 = 簿.問
            if not 圖形._交_圖形(簿, {'式': 右, '值': {}, 'π': None, '後倍': F(1), '求': 左, '量表': 名, '未知': list(名)}, None):
                return '不歸'
            簿.事實.append(('比較', f'R{len(簿.事實)}', 0, 名[左], 簿.問, 物, '倍', F(1)))
            簿.問 = 舊
    簿.量名['圖形所求'] = None
    簿.事實.append(('比較', 'W幾何問', 0, '圖形所求', 號(表.所求[0]), 物, '倍', 1 / 單[1] ** 單[3]))
    簿.問 = '圖形所求'
    return None

def 接(題: str, 因們: list | None=None) -> dict | None:
    import 描述搬到前面
    import 題文正規
    import 每句出事實
    from 交模擬算 import 算一張表, 轉成分數
    if len(題) > 700 or len(set(re.findall("\\b([A-Z][a-z]+)'s (?=[a-z])", 題))) > 1:
        return None
    讀者 = 每句出事實._讀者()
    句們 = [x for x in 題文正規.切句(描述搬到前面.照題(re.sub('(?i)((?:^|(?<=[.!?]) )(?:find|calculate|determine) [^.?!]*(?:\\.\\d[^.?!]*)*)\\.$', '\\1?', re.sub('\\s+', ' ', 題.strip())))) if x]
    for k in range(len(句們) - 1, 0, -1):
        if re.search('\\b(?:Mrs?|Ms|Dr)\\.$', 句們[k - 1]):
            句們[k - 1:k + 1] = [句們[k - 1] + ' ' + 句們[k]]
    因 = 讀(讀者, 句們) if 句們 else '不歸'
    if 因 and 因 != '不歸':
        return {'判': '拒', '答': None, '因': 因, '表': '', '來源': '尺寸圖', '類': '規則守門', '單位': None}
    if 因:
        if 因們 is not None:
            因們.append(getattr(讀者, '尺寸因', None))
        return None
    表 = 讀者.簿.輸出(None)[1] + '\n# 題給的量都讀進來了：' + ' '.join(re.findall('\\d+(?:\\.\\d+)?(?:/\\d+)?', 題.replace(',', '')))
    果 = 算一張表(表)
    值 = 轉成分數(果.get('值')) if 果.get('判') == '答' else None
    if 值 is None or 值 <= 0:
        return None
    import 共用線
    return {'判': '答', '答': 共用線._寫(值), '因': '', '表': 表, '來源': '尺寸圖', '類': '答', '共用線': '尺寸圖', '單位': None}
if __name__ == '__main__':
    import sys
    for 題 in sys.argv[1:]:
        因 = []
        z = 接(題, 因)
        print(題, '\n→', (z or {}).get('答'), 因)
