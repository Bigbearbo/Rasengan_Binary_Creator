# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
from math import isqrt
import 尺寸句 as 法
import 螺旋語 as 語
from 事實種類 import 題目沒說
from 基本.查 import 用處的字
from .試算_連乘 import 不乘, 切成
_小 = {'small', 'smaller', 'little'}
_大 = {'large', 'larger', 'big', 'bigger', 'original'}
_拼成 = {'form', 'make', 'build', 'create', 'cover'}
_合 = {'total', 'sum', 'combined'}

class _句:

    def __init__(self, 行):
        self.詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        self.角, self.數, self.動 = (語.取欄(行, '角'), 語.取欄(行, '數'), 語.取欄(行, '動'))
        self.修 = {}
        for m in 語.取欄(行, '修'):
            self.修.setdefault(m['號'], set()).add(m['修'].lower())

    def 誰(self, 號, *色) -> list:
        return [r['誰'] for r in self.角 if r['號'] == 號 and r['角色'] in 色]

    def 方(self, 號) -> bool:
        return 號 in self.詞 and self.詞[號]['型別'] != '度量' and (self.詞[號]['原形'] == 'square' or 'square' in self.修.get(號, ()))

    def 長方(self, 號) -> bool:
        return 號 in self.詞 and (self.詞[號]['原形'] == 'rectangle' or 'rectangular' in self.修.get(號, ()))

    def 名(self, 號) -> str:
        return self.詞.get(號, {}).get('原形', '')

    def 幾個(self, 號) -> int:
        return next((int(d['值']) for d in self.數 if d['跟'] == 號 and d['值'].isdigit()), 0)

    def 每(self, 號) -> bool:
        return any((d['跟'] == 號 and d['原字'].lower() in 用處的字('每一個') for d in self.數))

    def 哪種(self, 號) -> str:
        d = self.詞.get(號)
        種 = 法.說尺寸的字('屬').get(d['原形'], '') if d else ''
        return '邊' if 種 == '長' and 'side' in self.修.get(號, ()) else 種 if 種 in ('邊', '周長', '面積') else ''

def _切開(s: _句, 前面的方: set) -> tuple | None:
    一樣 = {*法.說尺寸的字('一樣大'), 'evenly', 'matching'}
    均 = any((s.修.get(v['號'], set()) & 一樣 for v in s.動)) or any((d['原形'] == 'matching' for d in s.詞.values()))
    小們 = [x for x in s.詞 if s.幾個(x) > 1 and (s.方(x) or s.長方(x)) and (均 or s.修.get(x, set()) & 一樣)]
    if len(小們) != 1:
        return None
    小 = 小們[0]
    成 = [x for w in s.動 if w['原形'] in _拼成 for x in s.誰(w['號'], '受') if s.方(x) and 小 in s.誰(w['號'], '主')]
    if len(成) == 1:
        return (成[0], 小, s.幾個(小), s.長方(小))
    for v in s.動:
        受 = s.誰(v['號'], '受')
        if v['情形'] not in ('發生', '沒說') or len(受) != 1:
            continue
        if 受[0] == 小:
            大們 = s.誰(v['號'], '從') if v['原形'] in 法.說尺寸的字('分開') and (not s.誰(v['號'], '共')) else [x for w in s.動 if w['原形'] in _拼成 for x in s.誰(w['號'], '受')]
            大們 = [x for x in 大們 if s.方(x)]
        else:
            大們 = 受 if 小 in s.誰(v['號'], '到') + s.誰(受[0], '帶') and (s.方(受[0]) or (受[0] not in s.詞 and 前面的方) or s.名(受[0]) in 前面的方) else []
        if len(大們) == 1:
            return (大們[0], 小, s.幾個(小), s.長方(小))
    return None

def _動到(s: _句, 誰們: set) -> bool:
    return any((v['原形'] not in ('be', 'have', 'measure') and (not s.誰(v['號'], '共')) and {s.名(x) for x in s.誰(v['號'], '受', '主')} & 誰們 for v in s.動))

def _是小的(s: _句, 號, 切, 名: tuple) -> bool | None:
    if 切 and 號 in 切[:2]:
        return 號 == 切[1]
    字, 我 = (s.修.get(號, set()), s.名(號))
    大字 = _大 | {*用處的字('全部')}
    if bool(字 & _小) == bool(字 & 大字):
        if not 字 & _小 and (我 in 名[0]) != (我 in 名[1]):
            return 我 in 名[0]
        return None if 字 & _小 or 我 in ('square', 'rectangle') or 名[0] else False
    return bool(字 & _小)

def _每邊多長(s: _句, 量) -> str:
    for v in s.動:
        if v['原形'] == 'be' and 量 in s.誰(v['號'], '樣', '量') and s.名(量) and any((s.名(x) == 'side' and s.每(x) for x in s.誰(v['號'], '處'))):
            主 = s.誰(v['號'], '主')
            return 主[0] if len(主) == 1 else ''
    return ''

def _量幾個(s: _句, 切, 名: tuple, 排: list) -> list:
    出 = []
    for d in s.數:
        if not d['值'][:1].isdigit() or (切 and d['跟'] in 切[:2]) or d['原字'].lower() in ('a', 'an', 'one'):
            continue
        if 切 and F(d['值']) ** 2 == 切[2] and (sum((e['值'] == d['值'] for e in s.數)) == 2):
            排.append(語.行('幾次', '', '', d['值'], '排成', '', '每邊幾塊'))
            continue
        if (邊的主 := _每邊多長(s, d['跟'])):
            出.append(('邊', _是小的(s, 邊的主, 切, 名), F(d['值'].replace(',', '')), s.名(d['跟'])))
            continue
        量 = next((r['號'] for r in s.角 if r['角色'] == '內' and r['誰'] == d['跟'] and s.哪種(r['號'])), '')
        if not 量 and any((r['角色'] == '主' and s.哪種(r['誰']) for r in s.角)):
            量 = next((r['誰'] for r in s.角 if r['角色'] == '主' and s.哪種(r['誰'])))
        主 = [r['號'] for r in s.角 if r['角色'] == '帶' and r['誰'] == 量] + [x for r in s.角 if r['角色'] == '受' and r['誰'] == 量 for x in s.誰(r['號'], '主')] + s.誰(量, '內', '屬')
        主 = [x for x in 主 if x != d['跟']]
        if not 量 or len(主) != 1:
            raise 不乘('有一個數不知道說的是什麼')
        單 = s.詞.get(d['跟'], {})
        出.append((s.哪種(量), _是小的(s, 主[0], 切, 名), F(d['值'].replace(',', '')), 單.get('原形', '') if 單.get('型別') == '度量' else ''))
    return 出

def _換(種: str, 值: F, 要: str) -> F:
    if 種 == 要:
        return 值
    if 種 == '面積':
        根 = F(isqrt(值.numerator), isqrt(值.denominator))
        if 根 * 根 != 值:
            raise 不乘('面積開根號開不出來')
        邊 = 根
    else:
        邊 = 值 / 4 if 種 == '周長' else 值
    return {'邊': 邊, '周長': 邊 * 4, '面積': 邊 * 邊}[要]

def _問(s: _句, 塊: int, 名: tuple, 說過的: dict) -> tuple:
    x = [d['跟'] for d in s.數 if d['值'] == 'x']
    種們 = [(號, s.哪種(號)) for 號 in s.詞 if s.哪種(號)]
    if len(x) != 1 or len(種們) != 1 or _動到(s, 名[0] | 名[1] | {'square'}):
        raise 不乘('問的不是邊、周長或面積')
    號, 種 = 種們[0]
    誰們 = [y for y in s.誰(號, '內', '屬') if s.詞.get(y, {}).get('型別') != '度量'] or [y for y in s.詞 if s.方(y) or s.長方(y)]
    if len(誰們) != 1:
        raise 不乘('問的是哪一個，看不出來')
    誰, 幾 = (誰們[0], s.幾個(誰們[0]))
    if (生 := (s.修.get(誰, set()) - _小 - _大 - {*用處的字('全部'), *法.說尺寸的字('一樣大'), 'square', 'rectangular'} - 說過的.get(s.名(誰), set()))):
        raise 不乘(f'問的是 {min(生)} 的那些')
    每 = s.每(誰) or any((d['跟'] == 誰 and d['原字'].lower() in ('one', 'a') for d in s.數))
    小 = _是小的(s, 誰, None, 名)
    if 幾 > 1 and 幾 != 塊:
        raise 不乘('問的塊數跟切的不一樣')
    合 = bool(_合 & (s.修.get(號, set()) | {d['原形'] for d in s.詞.values()}))
    if 合 and 小 is False:
        合 = False
    if 小 is None:
        小 = True if 每 or 幾 == 塊 else None
    if 小 is None or (合 != (幾 == 塊) and (not (合 and 小 and (s.詞.get(誰, {}).get('單複') == '多')))):
        raise 不乘('問的是大的、小的還是全部，看不出來')
    return (種, 小, 合, next((d['原形'] for d in s.詞.values() if d['型別'] == '度量'), ''))

def _切成條(量們: list, 問: tuple, 塊: int) -> tuple:
    要, 要小, 合, 問單 = 問
    if len(量們) != 1 or 量們[0][1] is not False or (not 要小) or (要 == '邊') or (問單 and 量們[0][3] and (問單 != 量們[0][3])):
        raise 不乘('切成長方形，問的不是一塊的周長或面積')
    種, _, 值, _ = 量們[0]
    邊 = _換(種, 值, '邊')
    v = ((邊 + 邊 / 塊) * 2 if 要 == '周長' else 邊 * 邊 / 塊) * (塊 if 合 else 1)
    return (str(v), '', [語.行('幾次', '', '', str(值), 種, '', '大的'), 語.行('幾次', '', '', 塊, '切成幾塊', '', '長方形'), 語.行('幾次', '', '', '', '問的是', '', '小的' + 要 + ('合計' if 合 else ''))])

def 自己交代完(行們: list) -> bool:
    return bool(行們)

def 答(題: str) -> tuple:
    if 'square' not in 題:
        return (None, '沒有正方形', [])
    句, 底 = 切成(題)
    們 = [_句(x) for x in 底]
    try:
        切們, 量們, 排, 方名, 名, 說過的 = ([], [], [], set(), (set(), set()), {})
        for s in 們[:-1]:
            切 = _切開(s, 方名)
            if 切:
                切們.append((*切[2:], s.名(切[1])))
                大名 = {s.名(切[0])} - {''} or 方名
                名 = ({s.名(切[1])} - 大名 - {'square', 'rectangle'}, 大名 - {s.名(切[1])} - {'square'})
                if len(方名 | 大名) > 1 and (方名 | 大名) - {'square'} != 大名 - {'square'}:
                    raise 不乘('不只一個正方形')
            elif 切們 and _動到(s, {切們[0][2], 'square'} | 名[1]):
                raise 不乘('切完又做了別的事')
            說的 = _量幾個(s, 切, 名, 排) if 切 or 切們 or 方名 or any(map(s.方, s.詞)) else [(None,) * 4 for d in s.數 if d['值'][:1].isdigit() and d['原字'].lower() not in ('a', 'an')]
            量們 += [(種, False if 小 is None and (not 切們) and 種 else 小, *餘) for 種, 小, *餘 in 說的]
            方名 |= {s.名(x) for x in s.詞 if s.方(x)} if not 切們 else set()
            for x, 字 in s.修.items():
                說過的.setdefault(s.名(x), set()).update(字)
        if not 切們 and any((d['原字'].lower() in ('several', 'some', 'many') and s.方(d['跟']) and s.修.get(d['跟'], set()) & {*法.說尺寸的字('一樣大')} for s in 們[:-1] for d in s.數)):
            raise 不乘(題目沒說('切成幾塊沒說'))
        if len(切們) != 1:
            return (None, '不是正方形切成正方形', [])
        塊, 長方, 小叫 = 切們[0]
        n = isqrt(塊)
        問 = _問(們[-1], 塊, 名, 說過的)
        if 長方 and 塊 != 2 and (小叫 != 'strip'):
            raise 不乘(題目沒說('切成長方形，從哪邊切沒說') if 問[0] == '周長' else '切成長方形，不歸這裡')
        if 長方:
            return _切成條(量們, 問, 塊)
        if n * n != 塊:
            raise 不乘(題目沒說(f'{塊} 個一樣的正方形拼不成一個大正方形'))
        if len(量們) != 1 or 量們[0][1] is None:
            raise 不乘('多大說了不只一次，或看不出是大的還是小的')
        種, 小, 值, 單 = 量們[0]
        要, 要小, 合, 問單 = 問
        if 問單 and 單 and (問單 != 單):
            raise 不乘('單位不一樣，還不會換')
        v = _換(種, 值, 要)
        比 = n * n if 要 == '面積' else n
        v = v if 小 == 要小 else v / 比 if 要小 else v * 比
        v *= 塊 if 合 else 1
    except 不乘 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), [])
    return (str(v), '', [*排, 語.行('幾次', '', '', str(值), 種, '', '小的' if 小 else '大的'), 語.行('幾次', '', '', 塊, '切成幾塊', '', ''), 語.行('幾次', '', '', '', '問的是', '', ('小的' if 要小 else '大的') + 要 + ('合計' if 合 else ''))])
