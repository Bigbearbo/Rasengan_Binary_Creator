# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
from pathlib import Path
import 單位換算
import 尺寸句
import 詞形
import 螺旋語 as 語
from 概念 import 形狀的說法, 拼起來
from 移轉讀者 import 切詞
from 讀者寫行 import 一句, 數們
字表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_說樣子 = 尺寸句.說尺寸的字('形')

class _哪格(dict):

    def _原(self, w: str) -> str:
        return w if dict.__contains__(self, w) else 詞形.單(w)

    def __contains__(self, w) -> bool:
        return dict.__contains__(self, self._原(w))

    def __getitem__(self, w):
        return dict.__getitem__(self, self._原(w))

    def get(self, w, 沒有=None):
        return dict.get(self, self._原(w), 沒有)
_格 = _哪格({w: 格 for 表 in ('屬', '形') for w, 格 in 尺寸句.說尺寸的字(表).items() if 格 in 字表['跟尺寸圖拿的格']} | {w: 格 for 格, 們 in 字表['哪一格'].items() for w in 們})
_條 = {w: 條 for 條, 們 in 字表['哪一條'].items() for w in 們}
集 = {k: frozenset(v) for k, v in 字表.items() if isinstance(v, list)}
_變倍 = 字表['變幾倍']
格的字 = _格
次方 = {'面積': 2, '體積': 3}

class _不收(Exception):
    pass

class _圖:

    def __init__(self, 起, 名, 兩, 多, 似, 頭):
        self.起, self.名, self.兩, self.多, self.似, self.頭 = (起, 名, 兩, 多, 似, 頭)
        self.節 = len(名) == 2 and 名.isalpha() and 名.isupper()

def _是代號(w: str) -> bool:
    return w.isalpha() and w.isupper() and (len(w) <= 6)

class _走:

    def __init__(self, 句: str):
        import 基本
        self.筆 = 一句(句, '行成事實')
        self.字 = 切詞(self.筆)
        self.名詞 = {int(d['位']): d for d in 語.取欄(基本.讀(句), '詞') if d['位']}
        self.圖們, self.量們, self.倍們, self.看過, self.用數, self.待 = ([], [], [], [], [], [])
        self.似 = self.對應 = self.比 = self.倍數名 = self.放大後 = self.懸 = self.兩個的 = self.光說乘 = False
        self.放大, self.首格, self.等名, self.現圖, self.格 = (0, '', None, None, '')
        self.有影 = any((w.低 in _格 and _格[w.低] == '影長' for w in self.字))
        i = self._誰畫的()
        while i < len(self.字):
            i = self._一步(i)
        if self.待:
            raise _不收('不知道是哪一格')
        if self.懸 and self.量們 and (not (self.倍們 or self.放大 or self.對應)):
            raise _不收('後面那一格沒有數')

    def 低(self, i: int) -> str:
        return self.字[i].低 if 0 <= i < len(self.字) else ''

    def 是名詞(self, i: int) -> bool:
        return 0 <= i < len(self.字) and self.字[i].起 in self.名詞

    def 說(self, i: int, 迄: int=0, 什麼='相似形的說法') -> None:
        self.看過 += [(什麼, w.起, w.止) for w in self.字[i:max(迄, i + 1)]]

    def 冠前(self, i: int, *哪些) -> bool:
        return self.低(i - 1) in (哪些 or 集['冠詞'])

    def 單位(self, i: int):
        i += self.低(i) == '-'
        次 = {'square': 2, 'cubic': 3}.get(self.低(i), 1)
        j = i + (次 > 1)
        單 = 單位換算.單位(單位換算.數後單位(self.低(j)))
        if not 單 or not 單.dim.startswith('長度'):
            return None
        return (self.筆.名(self.字[i].起, self.字[j].止), 次, j + 1)

    def 收(self, 圖, 格, d, 量) -> None:
        self.量們.append([圖, 格, d, 量, self.放大後])
        self.懸 = False

    def 倍(self, 格, 前, 後, 種, 數們) -> None:
        self.倍們.append([格, 前, 後, 種, 數們, self.現圖, None])

    def _誰畫的(self) -> int:
        if len(self.字) > 3 and self.低(1) in 集['畫了'] and (self.低(2) in ('a', 'an', 'another')) and (self.低(0) not in 集['冠詞']) and (not self.低(0).startswith('it')):
            self.說(0, 2)
            return 2
        return 0

    def _一步(self, i: int) -> int:
        w = self.字[i]
        if w.數 and w.數.值 is not None and (w.低 not in ('one', 'a', 'an', 'two', 'both', 'another')):
            return self._遇到數(i, w.數)
        if not w.isascii() or not any((c.isalpha() for c in w)):
            if w in '~∼':
                self.似 = True
            elif w not in ',=()-':
                raise _不收(w)
            return i + 1
        return self._遇到圖(i) or self._遇到格(i) or self._遇到字(i)

    def _遇到數(self, i: int, d) -> int:
        後, 後後 = (self.低(i + 1), self.低(i + 2))
        if ':' in d.字 or (self.比 and 後 == 'to' and (i + 2 < len(self.字)) and self.字[i + 2].數):
            if ':' in d.字:
                前後, 用, 迄 = ([x.strip() for x in d.字.split(':')], [d], i + 1)
            else:
                另 = self.字[i + 2].數
                前後, 用, 迄 = ([d.值, 另.值], [d, 另], i + 3)
            if len(前後) != 2 or None in 前後:
                raise _不收('三個以上的比')
            self.倍(self.格, *前後, '比', 用)
            return 迄
        倍字 = i + 1 + (後 == '-')
        if self.低(倍字) == 'times' or 後 == 'as':
            接 = 倍字 + 1 if self.低(倍字) == 'times' else i + 1
            if self.低(接) == 'as' and self.低(接 + 2) != 'as' and (not (self.現圖 and (self.現圖.似 or self.似))):
                raise _不收('跟誰比')
            樣 = self.低(接 + 1) if self.低(接) == 'as' else ''
            self.倍(self.格 or (_格[樣] if 樣 in _說樣子 else ''), '1', d.值, '倍', [d])
            if 接 == 倍字 + 1:
                self.說(倍字)
            return 接
        if self.倍數名 or (self.比 and d.值 == 'x'):
            self.倍(self.格, *(('1', d.值, '倍數') if self.倍數名 else ('x', '1', '比')), [d])
            return i + 1
        量 = self.單位(i + 1)
        if self.放大 and (not 量) and (self.低(i - 1) in ('by', 'to')) and (後 in ('', ',', 'of', 'its', 'the', 'as', 'in')):
            減 = self.低(i - 1) == 'by'
            if d.值 == 'x' or (減 and (not (self.放大 < 0 and F(d.值) < 1))):
                raise _不收('變成幾倍')
            self.倍(self.首格 if self.首格 in 次方 else '', '1', str(1 - F(d.值) if 減 else d.值), '變', [d])
            return i + 1
        if (迄 := self._幾乘幾(i, d, 量)):
            return 迄
        if 量 and 量[1] > 1:
            self.格 = {2: '面積', 3: '體積'}[量[1]]
        k = 量[2] if 量 else i + 1
        接 = k + (self.低(k) == '-')
        if self.低(接) in _格 and self.低(接) not in ('length', 'lengths'):
            self.待.append((d, 量, k > i + 1 and self.字[i + 1] == '-'))
        elif self.有影 and self.冠前(i) and (self.是名詞(接) or self.是名詞(接 + 1)):
            self.收(None, '高', d, 量)
            self.等名 = len(self.量們) - 1
        elif self.格 or (self.現圖 and self.現圖.節):
            self.收(self.現圖, self.格 or '長', d, 量)
        else:
            self.待.append((d, 量, False))
        return k

    def _幾乘幾(self, i: int, d, 量) -> int:
        k = 量[2] if 量 else i + 1
        k += self.低(k) == '-' and self.低(k + 1) == 'by'
        if self.低(k) != 'by':
            return 0
        k += 1 + (self.低(k + 1) == '-')
        二 = self.字[k].數 if k < len(self.字) else None
        if not 二 or None in (d.值, 二.值) or 'x' in (d.值, 二.值):
            return 0
        量二 = self.單位(k + 1)
        if not 量二 or (量 and 單位換算.單位(量[0].字.lower()) != 單位換算.單位(量二[0].字.lower())):
            raise _不收('幾乘幾')
        self.說(k - 1)
        名在後 = self.是名詞(量二[2]) or (self.是名詞(量二[2] + 1) and self.低(量二[2]) not in 集['看過'])
        for 哪, 數, 量字 in zip(('最短邊', '最長邊') if F(d.值) <= F(二.值) else ('最長邊', '最短邊'), (d, 二), (量 or 量二, 量二)):
            self.收(None if 名在後 else self.現圖, 哪, 數, 量字)
        self.等名 = len(self.量們) - 2 if 名在後 else None
        return 量二[2]

    def _遇到圖(self, i: int) -> int:
        if not (有 := self._圖名(i)):
            return 0
        圖, 迄, 看 = 有
        self.看過 += 看
        if 圖.節:
            self.現圖 = 圖
            return 迄
        舊 = next((x for x in self.圖們 if x.名.lower() == 圖.名.lower()), None)
        if 舊 and (not 舊.多) and self.似 and (self.低(i) in ('a', 'an', 'another')):
            舊, 圖.似 = (None, True)
        if 舊:
            self.看過.append(('相似形的說法', 圖.起, 圖.起 + len(圖.名)))
        else:
            self.圖們.append(圖)
        圖 = 舊 or 圖
        self.似 |= 圖.似
        if self.倍們 and self.倍們[-1][-1] is None:
            self.倍們[-1][-1] = 圖
        if self.等名 is not None:
            for x in self.量們[self.等名:]:
                x[0] = x[0] or 圖
            self.等名 = None
        if self.量們 and self.量們[-1][0] is None and (self.低(i - 1) in ('of', 'in', 'on')):
            self.量們[-1][0] = 圖
        self.現圖 = 圖
        return 迄

    def _遇到格(self, i: int) -> int:
        低, 後 = (self.低(i), self.低(i + 1))
        if 低 in _條:
            self.格, self.懸 = (_條[低], True)
        elif 低 not in _格:
            return 0
        else:
            新格, 在後, 是條 = (_格[低], 低 in _說樣子, self.格 in ('最長邊', '最短邊', '對應邊'))
            同一條 = 新格 == '長' and self.格 in 集['說的還是那條邊']
            if self.待:
                d, 量, 連著 = self.待.pop(0)
                if 連著 and 在後 and 後 and (後 not in 集['看過']):
                    self.收(None, 新格, d, 量)
                    self.等名 = len(self.量們) - 1
                else:
                    self.收(self.現圖 if 在後 or 新格 == '影長' else None, self.格 if 是條 and 新格 == '邊' or (低 == 'long' and self.格 in 集['說的還是那條邊']) else 新格, d, 量)
                    self.格 = '' if 在後 else 新格
                    if not 在後 and 新格 != '影長' and (後 != 'of'):
                        self.現圖 = None
            elif 同一條 and (後 == 'of' or (i + 1 < len(self.字) and self.字[i + 1].數)):
                pass
            elif not (新格 == '邊' and (是條 or self.格 == '底')) and (not (self.倍們 and self.低(i - 1) == 'as')):
                self.格, self.懸 = (新格, True)
                self.首格 = self.首格 or 新格
        self.說(i)
        return i + 1

    def _遇到字(self, i: int) -> int:
        低, 後, 迄 = (self.低(i), self.低(i + 1), i + 1)
        大小 = 集['放大'] | 集['縮小']
        if 低 in 集['形狀一樣']:
            self.似 = True
        elif 低 in 集['一樣的'] and 後 in 集['形狀'] or (低 in 集['照比例的'] and 後 in 集['照著畫']):
            self.似, 迄 = (True, i + 2)
        elif 低 in 大小 and self.冠前(i, *集['冠詞'], 'its'):
            pass
        elif 低 in 大小:
            self.倍數名 |= 低 == 'multiplied'
            self.光說乘 |= 低 == 'multiplied'
            self.放大 = 1 if 低 in 集['放大'] else -1
            if 低.endswith('s') and len(self.圖們) == 1:
                誰 = self.圖們.pop()
                self.看過.append(('相似形的說法', 誰.起, 誰.起 + len(誰.名)))
            self.現圖, self.格 = (None, '')
        elif 低 in _變倍:
            self.倍(self.首格 or self.格, '1', _變倍[低], '變', [])
        elif 低 in 集['倍數名'] or (低 == 'scale' and 後 in 集['倍數名']):
            self.倍數名 = True
        elif 低 in 集['比']:
            self.比 = True
        elif 低 in 集['對應']:
            self.對應, self.現圖 = (True, None)
        elif 低 in ('to', 'so', 'until') and self.放大:
            self.放大後 = True
        elif 低 in 集['形狀'] | 集['看過'] or (低 in 集['變了以後'] and 後 in _格):
            if self.字[i].數 and 低 not in 集['冠詞']:
                self.用數.append(self.字[i].數)
        else:
            raise _不收(低)
        self.說(i, 迄)
        return 迄

    def _圖名(self, i: int):
        兩, 似, 看, 名, k = (None, False, [], [], i)
        大小 = 集['放大'] | 集['縮小']
        while k < len(self.字):
            w, 低, 後 = (self.字[k], self.低(k), self.低(k + 1))
            if not w[0].isalpha() or (w.數 and 低 not in 集['圖形前面的字'] | 集['只說哪個']):
                break
            if not 名 and 低 in 集['圖形前面的字']:
                if 低 in ('two', 'both'):
                    兩 = w.數
                elif 低 in ('each', 'every') or (低 in 集['不起頭的字'] and k == i) or (低 == 'another' and (not (self.似 and self.低(k - 1) == 'to'))):
                    return None
                似 |= 低 == 'another'
                if 低 not in ('two', 'both'):
                    看.append(('哪一個' if 低 in ('another', 'one') else '相似形的說法', w.起, w.止))
                k += 1
                continue
            if _是代號(w) and 低 not in ('a', 'i'):
                名.append(k)
                k += 1
                break
            if 低 in 集['形狀一樣'] and 後 not in ('to', '', ',', 'in', 'and'):
                似 = True
                名 += [] if 名 else [k]
                k += 1
                continue
            if 低 in 集['圖形'] and _是代號((後面 := (self.字[k + 1] if k + 1 < len(self.字) else ''))):
                名 += [k, k + 1]
                k += 2
                break
            if 低 in 集['只說哪個'] and 後 == 'of' and ('two' in (self.低(k + 2), self.低(k + 3))):
                迄 = next((j for j in range(k + 3, min(k + 8, len(self.字))) if self.是名詞(j) and self.低(j) not in 集['形狀一樣']), None)
                if 迄 is None:
                    return None
                二 = k + 2 + (self.低(k + 2) != 'two')
                self.兩個的 = any((self.低(j) in 集['形狀一樣'] for j in range(k + 2, 迄)))
                起 = self.字[i].起
                return (_圖(起, self.筆.句[起:w.止], self.字[二].數, False, False, 低), 迄 + 1, [*看, ('相似形的說法', self.字[二].起, self.字[迄].止)])
            if 低 in _格 or 低 in _條 or 低 in _變倍 or (低 in 集['倍數名'] | 集['比'] | 集['對應']) or (低 in 集['形狀']):
                break
            if 低 in 集['照比例的'] and 後 in 集['照著畫'] and (self.低(k - 2) in ('is', 'are')):
                break
            if 低 == 'scale' or (低 in 集['看過'] and 低 not in 集['只說哪個'] | {'figures'}):
                break
            if 低 in 大小 and (k == i or not 低.endswith(('ed', 'shrunk')) or (not 後.isalpha()) or (後 in ('by', 'to', 'so', 'until', 'from', 'in'))):
                break
            if not self.是名詞(k) and 低 not in 集['只說哪個'] | 大小 and (not self.是名詞(k + 1)):
                break
            if 低 == 'other':
                看.append(('哪一個', w.起, w.止))
            名.append(k)
            k += 1
        if not 名 or self.低(名[-1]) in 集['形狀一樣']:
            return None
        尾, 只說 = (self.字[名[-1]], self.低(名[-1]) in 集['只說哪個'])
        標 = _是代號(尾)
        頭 = self.低(名[-2] if 標 and len(名) > 1 else 名[-1])
        if not 標 and (not self.是名詞(名[-1]) and (not 只說) or 頭 in 集['不是圖形']):
            return None
        起 = self.字[名[0]].起
        if 只說:
            if len(名) == 1 and (not self.冠前(名[0], 'the', 'similar')):
                return None
            起 = self.字[名[0] - 1].起 if self.冠前(名[0], 'the') else 起
        d = self.名詞.get(尾.起)
        return (_圖(起, self.筆.句[起:尾.止], 兩, bool(兩 or (d and d['單複'] == '多' and (not 標))), 似, 頭), k, 看)

def _寫(走: _走) -> list:
    筆, 圖們, 量們, 倍們 = (走.筆, 走.圖們, 走.量們, 走.倍們)
    群, 單 = ([x for x in 圖們 if x.多], [x for x in 圖們 if not x.多])
    if len(群) == 2 and 走.似 and (群[1].頭 in 集['看過']):
        群 = 群[:1]
    if len(群) > 1 or len(單) > 2 or len(倍們) > 1 or (not (量們 or 倍們 or 走.似)):
        return []
    空, 寫過名 = ([], set())

    def 它():
        if not 空:
            代 = next((w for w in 走.字 if w.低 in 集['代的字']), None)
            空.append(筆.空('人' if 代 is not None and 代.低 in ('his', 'her') else '東西', *((代.起, str(代)) if 代 is not None else ())))
        return 空[0]

    def 名(圖):
        寫過名.add(id(圖))
        return '兩個' if 圖.多 else 筆.名(圖.起, 圖.起 + len(圖.名))
    用 = tuple(dict.fromkeys([*走.用數, *(x.兩 for x in 圖們 if x.兩)]))
    變, 倍 = (bool(走.放大 or (倍們 and 倍們[0][3] == '變')), 倍們[0] if 倍們 else None)
    甲 = 乙 = None
    if 變:
        if 走.光說乘 and (not (走.首格 or (單 and 單[0].頭 in 集['圖形']))):
            return []
        if len(圖們) > 1 or 群 or (not (走.首格 or 量們 or (單 and 單[0].頭 in 集['圖形']) or 走.倍數名 or (走.放大 > 0 and (not 單)))):
            return []
        甲, 乙 = (名(單[0]) if 單 else 它(), '另一個')
    elif 倍 and 倍[3] == '倍':
        說的, 比的 = 倍[5:]
        if 說的 and 走.似 and (not 比的) and (len(圖們) == 1):
            甲, 乙 = (它(), '另一個')
        elif not 說的 or not 比的 or 說的 is 比的 or 說的.多 or 比的.多:
            return []
        elif 倍[0] in ('寬', '長', '高') and (not 走.似) and (not {說的.頭, 比的.頭} <= 集['只說哪個']):
            return []
        else:
            甲, 乙 = (名(比的), 名(說的))
    elif 群 or 走.兩個的:
        甲 = 乙 = '兩個'
    elif len(單) == 2:
        甲, 乙 = (名(單[0]), '另一個' if 單[1].似 and (not 單[0].似) else 名(單[1]))
    elif len(單) == 1 and 走.似:
        甲, 乙 = (它(), '另一個' if 單[0].似 else 名(單[0]))
    elif 走.似 or 倍:
        甲 = 乙 = '兩個'
    if 倍:
        格, 前, 後, 種, 數 = 倍[:5]
        if 量們 and (not 變) and (種 != '倍'):
            return []
        if 變 and 走.放大 < 0 and (後 != 'x') and (F(後) > 1):
            後 = str(1 / F(後))
        if 種 != '比' and 後 != 'x' and (F(後).denominator != 1):
            前, 後 = (str(F(後).denominator), str(F(後).numerator))
        前, 後 = (next((d for d in 數 if d.值 == y and (y == 'x' or 種 == '倍數')), y) for y in (前, 後))
        筆.寫('相似', 甲, 乙, 格 if 格 in ('面積', '體積', '周長') or (種 == '倍' and (not 走.似) and (格 in ('寬', '長', '高'))) else '邊', 前, 後, 角色='沒方向' if 種 == '倍數' and (not 變) and (len(單) != 2) else '有方向', 依=(*數, *用))
    elif 走.似 or 變 or 走.兩個的:
        筆.寫('相似', 甲, 乙, '形', '1', '1', 角色='形狀一樣', 依=用)
    if not _寫量(走, 量們, 單, 變, 乙, 它, 名, 用):
        return []
    for x in 圖們:
        if x.多 or (乙 == '另一個' and id(x) not in 寫過名):
            筆.用到('相似形的說法', x.起, x.起 + len(x.名))
    for x in 走.看過:
        筆.用到(*x)
    return 筆.行們

def _寫量(走, 量們, 單, 變, 乙, 它, 名, 用) -> bool:
    if 走.對應:
        if len(量們) != 2:
            return False
        量們 = [[x[0] or (單[i] if len(單) == 2 else None), *x[1:]] for i, x in enumerate(量們)]
    出現 = {}
    for i, (圖, 格, d, 量, 後說) in enumerate(量們):
        單位 = 量[0] if 量 else next((x[3][0] for x in 量們[i + 1:] if x[3]), None)
        接 = next((走.低(k + 1) for k, w in enumerate(走.字) if w.起 == d.位), '')
        if 量 and 量[1] != 次方.get(格, 1) or (not 單位 and (d.值 != 'x' or (接.endswith('s') and 接 not in ('is', 'was', 'has'))) and 接.isalpha() and (接 not in 集['沒單位後面'])):
            return False
        if 圖 is None and len(單) == 1 and (not 變):
            圖 = 單[0]
        if 格 == '邊' and (not (圖 and {圖.頭, *str(圖.名).lower().split()} & {*集['每邊一樣長']})):
            格 = '對應邊'
        k = 出現[id(圖), 格] = 出現.get((id(圖), 格), 0) + 1
        同格 = sum((1 for x in 量們 if x[0] is 圖 and x[1] == 量們[i][1]))
        if 圖 is not None and 圖.多 or (圖 is None and 走.對應):
            if k > 2 or (圖 is not None and 同格 != 2):
                return False
            主 = f'第{k}個'
        elif 變 and 後說 or (圖 is not None and 圖.似 and (乙 == '另一個')):
            主 = '另一個'
        elif 圖 is None:
            主 = 它()
        else:
            主 = 名(圖)
            if 格 == '對應邊' and 同格 >= 3:
                格 = '邊'
                if 單位 is None and (not 走.似):
                    return False
            elif k > 1:
                return False
            格 = '長' if 圖.節 and 格 == '對應邊' else 格
        走.筆.寫('尺寸', 主, 格, 單位.字.replace(' ', '_') if 單位 else '沒寫', d, 角色='對應' if 走.對應 else '尺寸', 依=(*((單位,) if 單位 else ()), *(用 if i == 0 else ())))
    return True

def 讀(句: str) -> list:
    if not 句.isascii() or not 要看(句):
        return []
    try:
        return _寫(_走(句))
    except _不收:
        return []

def 是大小的字(w: str) -> bool:
    return w.lower() in _格

def 要看(句: str) -> bool:
    if 拼起來.拆(句) or 形狀的說法.拆(句):
        return False
    字們 = 切詞(一句(句, '行成事實'))
    低 = [w.低 for w in 字們]
    字 = {*低}
    條, 有格, 幾數 = ({w for w in _條 if w not in 集['也是平常的字']}, {w for w in 字 if w in _格}, sum((1 for w in 字們 if w.數 and w.數.值 not in (None, '1'))))
    邊 = {w for w in 字 if _格.get(w) == '邊'}
    if 字 & (集['形狀一樣'] | 集['對應'] | 集['倍數名'] | 集['放大'] | 集['縮小']) or (字 & 集['一樣的'] and 字 & 集['形狀']) or ('scale' in 字 and 字 & 集['照著畫']):
        return True
    if (走影 := any((_格.get(w) == '影長' for w in 低))):
        return 走影
    節 = [k for k, w in enumerate(字們) if len(w) == 2 and _是代號(w)]
    if any((低[k - 1] in ('side', 'segment') or (低 + [''])[k + 1] in ('is', 'are', '=') for k in 節)):
        return True
    if not 有格:
        return False
    if 字 & 條 and 邊 or 字 & {*_變倍} or (字 & 集['比'] and 字 & 集['比的是圖形']) or (邊 and 字 & 集['多邊'] and (幾數 >= 3)):
        return True
    if any((w in 集['圖形'] and _是代號(後) for w, 後 in zip(低, 字們[1:]))):
        return True
    if 'x' in 字 and 字 & (集['只說哪個'] - 集['另外的'] | 條 | 集['變了以後']) or ('times' in 字 and (邊 or 字 & {'new', 'original'})):
        return True
    if any((w in ('one', 'a') and 格 in 邊 and (的 == 'of') for w, 格, 的 in zip(低, 低[1:], 低[2:]))):
        return True
    for k, w in enumerate(低):
        if w in 集['只說哪個'] and k and (低[k - 1] == 'the'):
            後 = [*低[k + 1:k + 3], '', '']
            後 = 後[1:] if 後[0] == 'one' else 後
            if 後[0] in 集['是和有'] or (後[1] in 集['是和有'] and 字 & 集['圖形'] and (幾數 > 1)):
                return True
    return False
