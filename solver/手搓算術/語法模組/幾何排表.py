# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 尺寸圖 as 圖
import 螺旋語
_格英 = {'長': 'length', '寬': 'width', '高': 'height', '面積': 'area', '周長': 'perimeter', '體積': 'volume', '水深': 'water depth', '水量': 'water', '空': 'empty', '邊': 'side', '半徑': 'radius', '直徑': 'diameter', '底': 'base', '腰': 'equal side', '表面積': 'surface area', '稜和': 'edges', '底周': 'base perimeter', '圖長': 'map length', '實長': 'real length', '外長': 'outer length', '外寬': 'outer width', '外面積': 'outer area', '環寬': 'ring width'}
_頭 = {'長方': '地', '箱': '箱', '正方': '方', '正方體': '方塊', '圓': '圓', '三角': '角', '線': '線', '塊': '塊', '直角三角': '直角', '梯形': '梯', '平行四邊形': '斜方', '菱形': '菱', '等腰三角': '腰角'}
_公 = {'地': ['率(E.面積, E.長, 面積, E.寬)', '加總(E.半周, E.長, E.寬)', '比較(E.周長, E.半周, 長, 倍 2)'], '箱': ['率(E.面積, E.長, 面積, E.寬)', '率(E.體積, E.面積, 體積, E.高)', '率(E.水量, E.面積, 體積, E.水深)', '加總(E.體積, E.水量, E.空)', '加總(E.半周, E.長, E.寬)', '比較(E.底周, E.半周, 長, 倍 2)', '率(E.側甲, E.長, 面積, E.高)', '率(E.側乙, E.寬, 面積, E.高)', '加總(E.半面, E.面積, E.側甲, E.側乙)', '比較(E.表面積, E.半面, 面積, 倍 2)', '加總(E.三邊, E.長, E.寬, E.高)', '比較(E.稜和, E.三邊, 長, 倍 4)'], '方': ['率(E.面積, E.邊, 面積, E.邊)', '比較(E.周長, E.邊, 長, 倍 4)'], '方塊': ['率(E.面積, E.邊, 面積, E.邊)', '率(E.體積, E.面積, 體積, E.邊)', '比較(E.表面積, E.面積, 面積, 倍 6)', '比較(E.稜和, E.邊, 長, 倍 12)'], '圓': ['比較(E.直徑, E.半徑, 長, 倍 2)'], '角': ['率(E.矩, E.底, 面積, E.高)', '比較(E.矩, E.面積, 面積, 倍 2)'], '直角': ['率(E.股矩, E.股甲, 面積, E.股乙)', '比較(E.股矩, E.面積, 面積, 倍 2)', '率(E.甲方, E.股甲, 面積, E.股甲)', '率(E.乙方, E.股乙, 面積, E.股乙)', '率(E.斜方, E.斜邊, 面積, E.斜邊)', '加總(E.斜方, E.甲方, E.乙方)', '加總(E.周長, E.股甲, E.股乙, E.斜邊)'], '梯': ['加總(E.兩底, E.上底, E.下底)', '率(E.矩, E.兩底, 面積, E.高)', '比較(E.矩, E.面積, 面積, 倍 2)'], '斜方': ['率(E.面積, E.底, 面積, E.高)'], '菱': ['率(E.矩, E.對角甲, 面積, E.對角乙)', '比較(E.矩, E.面積, 面積, 倍 2)'], '腰角': ['比較(E.兩腰, E.腰, 長, 倍 2)', '加總(E.周長, E.兩腰, E.底)', '率(E.矩, E.底, 面積, E.高)', '比較(E.矩, E.面積, 面積, 倍 2)'], '線': [], '塊': [], '圍': [], '小': []}
_圓公 = ['率(E.方, E.半徑, 面積, E.半徑)', '比較(E.面積, E.方, 面積, 倍 圓周率)', '比較(E.周長, E.直徑, 長, 倍 圓周率)']

class 接不上(Exception):
    pass

class 分不清(接不上):

    def __init__(self, 字, 們):
        super().__init__(f"{字}：{'、'.join(們)} 分不清")
        self.們 = 們

class _紙:

    def __init__(self, 前行):
        self.前, self.新 = (list(前行), [])

    @property
    def 全(self):
        return self.前 + self.新

    def 加(self, *行們):
        self.新 += [x for x in 行們 if x not in self.全]

    def 件們(self, 頭們=None):
        出 = [(m[1], m[3], m[2]) for r in self.全 if (m := re.match('名 ((地|箱|方塊|方|圓|角|線|塊|圍|小|直角|腰角|梯|斜方|菱)\\d+) = (.+) ; 量$', r))]
        return [x for x in 出 if 頭們 is None or x[2] in 頭們]

    def 格(self, x):
        self.加(f'名 {x} = {_格英.get(x, x)} ; 可分')

    def 時(self, e):
        return max([int(m[1]) for r in self.全 if (m := re.match(f't(\\d+) 移轉\\({e} -> ', r))], default=0)

    def 末(self):
        return max([int(m[1]) for r in self.全 if (m := re.match('t(\\d+) ', r))], default=0)

    def 號(self, 頭):
        return f"{頭}{sum((bool(re.match(f'(?:名|量) {頭}[0-9]+ = ', r)) for r in self.全)) + 1}"

    def 有制(self):
        return next((m[1] for r in self.全 if (m := re.match('名 制 = (.+) ; ', r))), None)

    def 開(self, 名, 類, 體=False):
        平 = 名.lower().split()[-1] in 圖._詞['平的體']
        if 體 and (類 == '三角' or (類 == '圓' and (not 平))):
            raise 接不上('圓柱')
        e = self.號(_頭['箱' if 體 and 類 == '長方' else 類])
        self.加(f'名 {e} = {名} ; 量')
        頭 = re.sub('\\d+$', '', e)
        for 式 in _公[頭]:
            for x in dict.fromkeys(re.findall('E\\.([^\\s,)]+)', 式)):
                self.格(x)
            self.加('t0 ' + 式.replace('E.', e + '.'))
        if 頭 == '圓' and any((r.startswith('量 圓周率 = ') for r in self.全)):
            self.圓式(e)
        if 頭 == '線':
            self.比例式(e)
        return e

    def 圓式(self, e):
        self.格('方')
        self.加(*('t0 ' + 式.replace('E.', e + '.') for 式 in _圓公))

    def 比例式(self, e):
        if any((r.startswith('量 比例 = ') for r in self.全)):
            self.格('圖長')
            self.格('實長')
            self.加(f't0 比較({e}.實長, {e}.圖長, 長, 倍 比例)')

    def 主(self):
        x = [e for e, _, 頭 in self.件們() if 頭 not in ('塊', '圍', '小') and (not self.是塊(e))]
        if not x:
            raise 接不上('it 沒有對象')
        return self.最近講的(x, 'it')

    def 最近講的(self, x, 字):
        if self.指定 in x:
            return self.指定
        if self.問中 and len(x) > 1:
            raise 分不清(字, x)
        講 = [m[1] for r in self.前 if (m := re.match('t\\d+ (?:量|移轉)\\(([^, ]+)(?:, | -> )', r)) and m[1] in x]
        return 講[-1] if 講 else x[-1]

    def 是塊(self, e):
        return any((re.search(f'移轉\\([^ ]+ -> {e}, 面積,|比較\\(份\\d+, {e}\\.面積, 面積, 倍 \\d+\\)', r) for r in self.全))

    def 整塊(self, 誰=None):
        if 誰 is not None and 誰.get('名'):
            return self.找(誰)
        x = [e for e, 名, 頭 in self.件們(('地', '方', '圓', '角', '箱')) if not self.是塊(e) and (頭 != '箱' or 名 in 圖._詞['平的體'])]
        if not x:
            raise 接不上('佔的是哪一塊')
        if len(x) > 1 and self.指定 not in x:
            raise 分不清('佔的是哪一塊', x)
        return self.指定 if self.指定 in x else x[-1]

    def 找(self, 誰, 可開=True):
        if 誰.get('件', 1) != 1:
            raise 接不上('好幾件')
        if 誰['冠'] == 'it':
            return self.主()
        名, 形 = (誰['名'], 誰['形'])
        同 = [e for e, n, _ in self.件們() if n == 名]
        if not 同 and 名 == 'floor' and (誰['冠'] == 'the'):
            同 = [e for e, n, _ in self.件們() if n in 圖._詞['有地板']]
        if 誰['冠'] in ('the', 'this', 'that', 'his', 'her', 'their', 'its', 'our', 'your') and 同:
            return 同[-1]
        if 同 and 誰['冠'] in ('a', 'an') and self.問中:
            return 同[-1]
        if not 可開 or self.問中:
            raise 接不上(f'沒說過 {名}')
        類 = (形 if 形 in ('直角三角', '梯形', '平行四邊形', '菱形', '等腰三角') else None) or 圖._圖形名.get(名) or 形 or ('線' if 名 in 圖._詞['線'] and 名 not in 圖._體面 or 名 == '點' else '長方' if 名 in 圖._體面 else '塊')
        return self.開(名, '長方' if 類 in ('箱', '片') else 類, 類 == '箱' or (類 != '片' and 名 in 圖._詞['體']))
    問中 = False
    指定 = None

    def 值(self, v, 格):
        if v[2]:
            制 = '公制' if '公' in str(v[2][2]) else '沒說' if '沒說' in str(v[2][2]) else '英制'
            if self.有制() not in (None, 制):
                raise 接不上('公制英制混用')
            self.加(f'名 制 = {制} ; 物')
            if v[2][3] != 圖._屬維.get(格, 1):
                raise 接不上('單位對不上')
        if v[1] is None:
            return 'x'
        if v[1] <= 0:
            raise 接不上('不是正數')
        return str(v[1] * v[2][1] ** v[2][3]) if v[2] else str(v[1])

    def 量(self, e, x, v, 時=0):
        x = '面積' if x == '底面積' else x
        頭 = re.sub('\\d+$', '', e)
        if x == '面積' and 頭 == '箱' and (時 == 0) and (not self.平(e)) and (v[0] != '底'):
            raise 接不上('箱子的面積是哪一面')
        if 頭 == '方' and x in ('長', '寬'):
            x = '邊'
        if 頭 == '地' and x == '高' and (self.名字(e) in 圖._詞['直立']):
            x = '長'
        會 = {m for 式 in _公[頭] + (_圓公 if 頭 == '圓' else []) for m in re.findall('E\\.([^\\s,)]+)', 式)} | ({'面積'} if 頭 == '塊' else {'長'} if 頭 == '圍' else {'圖長', '實長'} if 頭 == '線' else set())
        if x == '周長' and 頭 == '箱' and self.平(e):
            x = '底周'
        if x not in 會 and 頭 == '地' and (x in ('體積', '高', '水深', '水量')):
            self.升體(e)
            會.add(x)
        if x == '周長' and any((f'加總({e}.周長, ' in r for r in self.全)):
            會.add(x)
        if x not in 會:
            raise 接不上(f'{self.名字(e)} 沒有 {x}')
        self.格(x)
        if 頭 == '圍':
            時 = self.時(e)
        self.加(f't{時} 量({e}, {x}, {self.值(v, x)})')

    def 名字(self, e):
        return next((n for k, n, _ in self.件們() if k == e))

    def 升體(self, e):
        for 式 in _公['箱'][1:4]:
            for x in re.findall('E\\.([^\\s,)]+)', 式):
                self.格(x)
            self.加('t0 ' + 式.replace('E.', e + '.').replace(f'{e}.面積', f'{e}.面積@t0'))

    def 平(self, e):
        return self.名字(e) in 圖._詞['平的體']

    def 佔(self, 整, 塊, 多少行, 量名):
        n = self.末() + 1
        self.格('面積')
        self.加(f't0 量({塊}, 面積, 0)', f't{n} 移轉({整} -> {塊}, 面積, {量名})', *(r.replace('tN', f't{n}') for r in 多少行))

def _寫(紙: _紙, 事) -> None:
    類 = 事[0]
    if 類 == '兩':
        _寫(紙, 事[1])
        _寫(紙, 事[2])
    elif 類 == '述':
        _述(紙, 事[1], 事[2])
    elif 類 == '自大':
        _, 誰, v = 事
        if 紙.整們() and 誰['名'] in 圖._詞['塊'] and (誰['名'] not in [紙.名字(e) for e in 紙.整們()]):
            raise 接不上('佔別人的')
        _述(紙, 誰, (('屬', '面積' if v[2][3] == 2 else '體積', v),))
    elif 類 == '比例':
        if any((r.startswith('量 比例 = ') for r in 紙.全)) or 事[1] in (0, 1):
            raise 接不上('比例')
        紙.加(f'量 比例 = {事[1]}')
        for e, _, _ in 紙.件們(('線',)):
            紙.比例式(e)
    elif 類 == 'π':
        紙.加(f'量 圓周率 = {事[1]}')
        for e, _, _ in 紙.件們(('圓',)):
            紙.圓式(e)
    elif 類 == '換算':
        甲, 乙 = (事[1], 事[2])
        if None in (甲[1], 乙[1]) or 甲[1] * 甲[2][1] ** 甲[2][3] != 乙[1] * 乙[2][1] ** 乙[2][3]:
            raise 接不上('換算對不上')
        紙.加(f'名 換算{紙.末()} = known ; 物')
    elif 類 == '線':
        _, 誰, x, v = 事
        線們 = [e for e, _, _ in 紙.件們(('線',))]
        e = 線們[-1] if (誰 is None or 誰['冠'] == 'it') and 線們 else 紙.找(誰) if 誰 and 誰['冠'] != 'it' else None
        if e not in [k for k, _, _ in 紙.件們(('線',))]:
            raise 接不上('哪一條路')
        紙.量(e, x, v)
    elif 類 in ('佔', '同佔'):
        if 類 == '同佔':
            _, 種, 多, 底 = 事
            塊 = next((e for e, n, _ in 紙.件們(('塊',)) if n == 種))
            整 = 紙.找(底) if isinstance(底, dict) else 紙.整塊()
            紙.加(f't0 比較({塊}.面積, {整}.面積@t0, 面積, 倍 {多[1]})')
            return
        _, 種, 件, 多, 底 = 事
        舊 = [e for e, n, _ in 紙.件們() if n == 種 and (紙.是塊(e) or 紙.問中)]
        if 多[0] == '量' and 多[1] is None:
            if not 舊 or 件 != 1:
                raise 接不上(f'沒說過 {種}')
            紙.量(舊[-1], '面積', 多, max(紙.末(), 0))
            return
        if 舊:
            raise 接不上(f'又一塊 {種}')
        有整 = 紙.整們()
        if not 有整 and 多[0] == '量' and (not isinstance(底, dict)):
            紙.量(紙.開(種, '塊'), '面積', 多)
            return
        整 = 紙.整塊(底 if isinstance(底, dict) else None)
        塊 = 紙.開(種, '塊')
        if 多[0] == '量':
            v = 紙.值(多, '面積')
            if 件 > 1:
                紙.加(f'名 每{塊} = one {種} ; 量', f't0 量(每{塊}, 面積, {v})')
                v = str(F(v) * 件)
            紙.佔(整, 塊, [], v)
        else:
            if not 0 < 多[1] <= 1 or 件 != 1:
                raise 接不上('幾分之幾')
            t = 紙.時(整) if 底 == '剩' else 0
            if 底 == '剩' and (not t):
                raise 接不上('還沒有東西佔掉，剩下的是什麼')
            份 = 紙.號('份')
            紙.加(f'量 {份} = ?')
            紙.佔(整, 塊, [f'tN 比較({份}, {整}.面積@t{t}, 面積, 倍 {多[1]})'], 份)
    elif 類 == '含':
        _, 整, 誰 = 事
        整 = 紙.整塊(整)
        形 = 誰['形'] or 圖._圖形名.get(誰['名'])
        格們 = {z[1] for z in 誰['性']}
        類2 = 形 if 形 in ('正方', '圓', '長方') else '長方' if {'長', '寬'} <= 格們 else '塊'
        塊 = 紙.開(誰['名'], 類2)
        for z in 誰['性']:
            紙.量(塊, z[1], z[2])
        if 誰['件'] != 1 and 類2 == '塊':
            raise 接不上('好幾塊')
        份 = 紙.號('份')
        紙.加(f'量 {份} = ?')
        if 類2 == '塊':
            v = next((r for r in 紙.全 if r.startswith(f't0 量({塊}, 面積, ')))
            紙.新.remove(v)
            紙.新.remove(f'量 {份} = ?')
            紙.佔(整, 塊, [], v.split(', ')[-1][:-1])
        else:
            佔 = 紙.開(誰['名'] + ' area', '塊')
            紙.佔(整, 佔, [f"tN 比較({份}, {塊}.面積, 面積, 倍 {誰['件']})"], 份)
    elif 類 == '餘':
        整 = 紙.整塊()
        t = 紙.時(整)
        if not t:
            raise 接不上('還沒有東西佔掉')
        塊, 份 = (紙.開(事[1], '塊'), 紙.號('份'))
        紙.加(f'量 {份} = ?')
        紙.佔(整, 塊, [f'tN 比較({份}, {整}.面積@t{t}, 面積, 倍 1)'], 份)
    elif 類 == '剩':
        _, 種, 多, 底 = 事
        整 = 紙.整塊(底 if isinstance(底, dict) else None)
        _剩(紙, 整, 種, 多)
    elif 類 == '滿':
        e = 紙.找(事[1]) if 事[1] else 紙.主()
        if not e.startswith('箱') or not 0 < 事[2] <= 1:
            raise 接不上('幾分滿')
        紙.加(f't0 比較({e}.水量, {e}.體積, 體積, 倍 {事[2]})')
    elif 類 == '缺口':
        圍 = 紙.圍('fence')
        n = 紙.末() + 1
        紙.加(f"t{n} 移轉({圍} -> 外, 長, {紙.值(事[1], '長')})")
    elif 類 == '圍':
        _, 物, 不滿, 空 = 事
        if 空:
            有 = 紙.件們(('圍',))
            if 不滿:
                e = 紙.開圍('part of it')
            else:
                e = 有[-1][0] if 有 else 紙.圍(物) if 物 in ('fence', 'fencing') else None
            if e is None:
                raise 接不上(f'沒有拿 {物} 圍')
            紙.量(e, '長', 空, 紙.末() if not 不滿 else 0)
        elif 不滿:
            紙.開圍(f'{物} on part')
        else:
            紙.圍(物)
    elif 類 == '環':
        整 = 紙.整塊()
        if 整.startswith(('圓', '方')) and (not 整.startswith('方塊')) and (not any(('.外面積,' in r for r in 紙.全))):
            環 = 紙.開(事[1], '塊')
            w, 外 = (f'環寬{環}', '外徑' if 整.startswith('圓') else '外邊')
            for x in (外, '外方', '外面積'):
                紙.格(x)
            里 = [f'{整}.半徑', w] if 外 == '外徑' else [f'{整}.邊', w, w]
            紙.加(f"量 {w} = {紙.值(事[2], '長')}", f"t0 加總({整}.{外}, {', '.join(里)})", f't0 率({整}.外方, {整}.{外}, 面積, {整}.{外})', f"t0 比較({整}.外面積, {整}.外方, 面積, 倍 {('圓周率' if 外 == '外徑' else 1)})", f't0 加總({整}.外面積, {整}.面積@t0, {環}.面積)')
            return
        if not 整.startswith(('地', '箱')) or any(('.外長,' in r for r in 紙.全)):
            raise 接不上('圍一圈的路')
        環 = 紙.開(事[1], '塊')
        for x in ('外長', '外寬', '外面積'):
            紙.格(x)
        w = f'環寬{環}'
        紙.加(f"量 {w} = {紙.值(事[2], '長')}", f't0 加總({整}.外長, {整}.長, {w}, {w})', f't0 加總({整}.外寬, {整}.寬, {w}, {w})', f't0 率({整}.外面積, {整}.外長, 面積, {整}.外寬)', f't0 加總({整}.外面積, {整}.面積@t0, {環}.面積)')
    elif 類 == '切':
        _, 名, 形, v = 事
        平 = 形 == 'squares'
        整 = 紙.整塊() if 平 else 紙.主()
        小 = 紙.號('小')
        紙.加(f'名 {小} = {圖._單數(名)} ; 量')
        紙.格('邊')
        紙.加(f"t0 量({小}, 邊, {紙.值(v, '邊')})")
        邊們 = ['邊', '邊', '邊'][:2 if 平 else 3] if 整.startswith('方') else ['長', '寬'] if 平 else ['長', '寬', '高']
        商們 = []
        for i, x in enumerate(邊們, 1):
            商 = f'{小}段{i}'
            商們.append(商)
            紙.加(f'量 {商} = ?', '量 沒剩 = 0', f't0 整除({整}.{x}, {小}.邊, {商}, 沒剩)')
        紙.加('名 個數 = count ; 可分', f't0 率({小}.個數, {商們[0]}, 個數, {商們[1]})' if 平 else f't0 率({小}.層, {商們[0]}, 個數, {商們[1]})')
        if not 平:
            紙.加('名 層 = layer ; 可分', f't0 率({小}.個數, {小}.層, 個數, {商們[2]})')
    elif 類 == '塊數':
        有 = [e for e, n, _ in 紙.件們(('小',)) if n == 圖._單數(事[1])]
        if not 有:
            raise 接不上('沒有切')
        紙.加(f't0 量({有[-1]}, 個數, x)')
    else:
        raise 接不上(類)

def _剩(紙, 整, 種, v):
    佔們 = [紙.名字(m[1]).replace(' area', '') for r in 紙.全 if (m := re.match(f't\\d+ 移轉\\({整} -> ([^,]+), 面積', r))]
    if not 佔們 or (種 and 佔們 != [種]):
        raise 接不上('扣掉哪一塊')
    if v[2] and v[2][3] != 2:
        raise 接不上('單位對不上')
    紙.加(f"t{紙.時(整)} 量({整}, 面積, {紙.值(v, '面積')})")

def _述(紙, 誰, 性):
    if isinstance(誰, tuple):
        種 = 圖._單數(誰[1])
        有 = [e for e, n, _ in 紙.件們() if n in (種, 種 + ' area')]
        if not 有:
            raise 接不上(f'沒有 {種}')
        e = 有[0]
        for _, x, v in 性:
            紙.量(e, x, v, 紙.末() if 紙.是塊(e) and x == '面積' else 0)
        return
    x0 = 性[0][1]
    if 誰 is None:
        e = 紙.主() if x0 not in ('水深', '水量', '空', '體積') else next((k for k, _, _ in reversed(紙.件們(('箱', '方塊')))), None) or next((k for k, n, _ in reversed(紙.件們(('地',))) if n in ('pond', 'lake', 'pool', 'trough')), None)
        if e is None:
            raise 接不上('沒說是誰的')
        if x0 == '面積' or isinstance(x0, tuple) or x0 == '剩':
            e = 紙.整塊()
    else:
        e = 紙.找(誰)
        for z in 誰['性']:
            紙.量(e, z[1], z[2])
    for _, x, v in 性:
        if isinstance(x, tuple) or x == '剩':
            _剩(紙, e, x[1] if isinstance(x, tuple) else None, v)
        elif x == '底面積':
            紙.格('面積')
            紙.加(f"t0 量({e}, 面積, {紙.值(v, '面積')})")
        else:
            紙.量(e, x, v, 紙.末() if 紙.是塊(e) and x == '面積' and e.startswith('塊') else 0)

def _整們(self):
    return [e for e, n, 頭 in self.件們(('地', '方', '圓', '角', '箱')) if not self.是塊(e) and (頭 != '箱' or n in 圖._詞['平的體'])]

def _圍(self, 物):
    有 = self.件們(('圍',))
    if 有:
        return 有[-1][0]
    整 = self.整塊()
    e = self.開圍(物)
    周 = '底周' if 整.startswith('箱') else '周長'
    self.加(f't0 比較({e}, {整}.{周}, 長, 倍 1)')
    return e

def _開圍(self, 名):
    e = self.號('圍')
    self.格('長')
    self.加(f'名 {e} = {名} ; 量')
    return e
_紙.整們, _紙.圍, _紙.開圍 = (_整們, _圍, _開圍)
_單位們: dict = {}

def _讀數(w):
    if not _單位們:
        for u in ('mm', 'cm', 'm', 'km', 'inch', 'foot', 'yard', 'mile', 'liter', 'ml', 'unit'):
            if (z := 圖._單位(u)):
                _單位們[z[0]] = z
    m = re.fullmatch('(x|[\\d./]+)(?:([^\\d^]+)(?:\\^([23]))?)?', w)
    單 = None
    if m[2]:
        名, 倍, 制, 冪 = _單位們[m[2]]
        單 = (名, 倍, 制, int(m[3]) if m[3] else 冪)
    return ('量', None if m[1] == 'x' else F(m[1]), 單)
_字 = re.compile('(?:新|舊|扣)?"[^"]*"(?:：\\S+?)?(?:×\\d+)?(?= |$)|\\S+')

def 排(讀者行們, 前行, 指定=None):
    紙 = _紙(前行)
    紙.指定 = 指定
    空們 = {x.split('｜')[1]: x.split('｜')[2:] for x in 讀者行們 if x.startswith('空｜')}
    紙.問中 = any((re.search(' x(?![a-z0-9]*\\")', x) for x in 讀者行們 if x.startswith('(')))
    填 = {}

    def 物(w):
        if w in 空們:
            種, 原 = 空們[w]
            if w not in 填:
                try:
                    e = 紙.主() if 種 == '東西' else 紙.整塊() if 種 == '整塊' else _裝的(紙) if 種 == '裝東西的' else _末線(紙)
                except 分不清:
                    raise
                except 接不上:
                    e = None
                填[w] = (e, 原)
            return 填[w][0]
        m = re.fullmatch('(新|舊)?"([^"]*)"(?:：(\\S+?))?(?:×(\\d+))?', w)
        誰 = {'冠': 'a' if m[1] == '新' else 'the', '件': int(m[4] or 1), '形': m[3], '名': m[2], '性': ()}
        return 誰

    def 件(w, x=None):
        r = 物(w)
        if r is None:
            raise 接不上(f'{空們[w][0]} 補不出來')
        if isinstance(r, str):
            return r
        if x == '個數':
            有 = [e for e, n, _ in 紙.件們(('小',)) if n == r['名']]
            if not 有:
                raise 接不上('沒有切')
            return 有[-1]
        塊 = [e for e, n, 頭 in 紙.件們() if n in (r['名'], r['名'] + ' area') and 頭 in ('塊', '圍')]
        if r['冠'] == 'the' and 塊 and (r['名'] not in [n for _, n, 頭 in 紙.件們() if 頭 not in ('塊', '圍')]):
            return 塊[0]
        return 紙.找(r)
    開過 = {}

    def 同件(w, x=None):
        if not w.startswith('新'):
            return 件(w, x)
        if w not in 開過:
            開過[w] = 件(w, x)
        return 開過[w]
    含 = {re.findall(_字, x[1:-1])[3] for x in 讀者行們 if x.startswith('(移轉 ') and x.endswith('它的面積)')}
    佔性 = {}
    for x in 讀者行們:
        if not x.startswith('('):
            continue
        詞, _, *格 = re.findall(_字, x[1:-1])
        if 詞 == '同一' or (詞 == '比較' and '一條邊' in 格) or (詞 == '量' and (格[0] == '合起來的圖' or re.match('每一邊|(?:其他|最後一)?邊·', 格[1]) or (格[1] == '周長' and re.fullmatch('(?:新|舊)?"(?:' + '|'.join(圖._詞['多邊']) + ')"', 格[0])))):
            _排邊(紙, 詞, 格, 空們)
            continue
        if 詞 == '量' and 格[0] in 含 and (格[1] != '面積') or (詞 == '量' and 格[0] in 含):
            佔性.setdefault(格[0], []).append(('屬', 格[1], _讀數(格[2])))
        elif 詞 == '量' and 格[0] == '圓周率':
            _寫(紙, ('π', F(格[2])))
        elif 詞 == '量' and '剩下' in 格:
            扣 = next((g[2:-1] for g in 格 if g.startswith('扣')), None)
            整 = 物(格[0])
            整 = 整 if isinstance(整, str) else 紙.找(整) if 整 else 紙.整塊()
            _剩(紙, 整, 扣, _讀數(格[2]))
        elif 詞 == '量' and 格[1] == '個數':
            紙.加(f"t0 量({件(格[0], '個數')}, 個數, x)")
        elif 詞 == '量':
            v, 性 = (_讀數(格[2]), 格[1])
            if '自己' in 格 and 紙.整們() and (not isinstance(物(格[0]), str)) and (物(格[0])['名'] in 圖._詞['塊']) and (物(格[0])['名'] not in [紙.名字(e) for e in 紙.整們()]):
                raise 接不上('佔誰')
            e = 同件(格[0])
            if 性 == '長' and e.startswith('線'):
                性 = '實長'
            if 性 in ('圖長', '實長') and (not e.startswith('線')):
                raise 接不上('哪一條路')
            if 性 == '底面積':
                紙.格('面積')
                紙.加(f"t0 量({e}, 面積, {紙.值(v, '面積')})")
            else:
                紙.量(e, 性, v, 紙.末() if 紙.是塊(e) and 性 == '面積' and e.startswith('塊') else 0)
        elif 詞 == '率':
            _寫(紙, ('比例', F(格[2])))
        elif 詞 == '換算':
            _寫(紙, ('換算', _讀數(格[0]), _讀數(格[1])))
        elif 詞 in ('移轉', '取分') and 格[1] == '外':
            _寫(紙, ('缺口', _讀數(格[3])))
        elif 詞 == '移轉' and 格[-1] == '它的面積':
            m = re.fullmatch('(新|舊)?"([^"]*)"(?:：(\\S+?))?(?:×(\\d+))?', 格[1])
            整 = 物(格[0])
            _寫(紙, ('含', None if isinstance(整, str) or 整 is None else 整, {'冠': 'a', '件': int(m[4] or 1), '形': m[3], '名': m[2], '性': tuple(佔性[格[1]])}))
        elif 詞 in ('移轉', '取分'):
            種 = 格[1].strip('"')
            件數 = next((int(g[1:]) for g in 格 if g.startswith('×')), 1)
            底 = 物(格[0])
            if '剩下' in 格 and isinstance(底, dict) and (詞 == '取分'):
                紙.指定 = 紙.找(底)
                底 = None
            底 = 底 if isinstance(底, dict) else '剩' if '剩下' in 格 else None
            if '同一筆' in 格:
                _寫(紙, ('同佔', 種, ('分', F(格[3])), 底))
            elif 詞 == '取分' and 格[3] == '1' and ('剩下' in 格):
                _寫(紙, ('餘', 種))
            else:
                _寫(紙, ('佔', 種, 件數, _讀數(格[3]) if 詞 == '移轉' else ('分', F(格[3])), 底))
        elif 詞 == '比格':
            _, 甲性, 乙性, 倍, 差, *負 = 格
            e = 同件(格[0])
            甲性, 乙性 = ['長' if x == '高' and e.startswith('地') and (紙.名字(e) in 圖._詞['直立']) else x for x in (甲性, 乙性)]
            會 = {m for 式 in _公[re.sub('\\d+$', '', e)] for m in re.findall('E\\.([^\\s,)]+)', 式)}
            if not {甲性, 乙性} <= 會 or 甲性 == 乙性:
                raise 接不上(f'{紙.名字(e)} 沒有 {甲性}、{乙性}')
            物2 = {2: '面積', 3: '體積'}.get(圖._屬維.get(甲性, 1), '長')
            紙.格(甲性)
            紙.格(乙性)
            if 差 == '0':
                紙.加(f't0 比較({e}.{甲性}, {e}.{乙性}, {物2}, 倍 {倍})')
            else:
                多 = 紙.值(_讀數(差), 甲性)
                份 = 紙.號('份')
                紙.加(f'量 {份} = ?', f't0 比較({份}, {e}.{乙性}, {物2}, 倍 {倍})', f"t0 比較({e}.{甲性}, {份}, {物2}, 差 {('-' if 負 else '')}{多})")
        elif 詞 == '比較':
            e = 同件(格[0])
            紙.格('水量')
            if not e.startswith('箱'):
                raise 接不上('幾分滿')
            紙.加(f't0 比較({e}.水量, {e}.體積, 體積, 倍 {格[4]})')
        elif 詞 == '圍':
            對 = 格[1]
            if 對.startswith('舊') and (e := next((k for k in 紙.整們() if 紙.名字(k) == 對[2:-1]), None)):
                紙.指定 = e
            別 = 對.startswith('舊') and 對[2:-1] not in [n for _, n, _ in 紙.件們() if n] and (not 對[2:-1] == 'floor')
            _寫(紙, ('圍', 格[0].strip('"'), 對 == '一部分' or 別, _讀數(格[2]) if len(格) > 2 else None))
        elif 詞 == '環':
            _寫(紙, ('環', 格[0].strip('"'), _讀數(格[2])))
        elif 詞 == '整除':
            _寫(紙, ('切', 格[1].strip('"'), 'squares' if 格[2] == '平' else 'cubes', _讀數(格[3])))
        else:
            raise 接不上(詞)
    return (紙.新, [f'填｜{k}｜{e}｜依據 最近講到、有這種屬性的那件｜原字 {原}' for k, (e, 原) in 填.items() if e])

def _邊們(紙, e):
    n = 圖._詞['多邊'][紙.名字(e)]
    全 = [f'邊{k}' for k in range(1, n + 1)]
    用 = [x for x in 全 if any((re.search(f'量\\({e}, {x}, |比較\\((?:[^,]+, )?{e}\\.{x}, ', r) for r in 紙.全))]
    return (全, 用)

def _找多邊(紙, w, 空們):
    if w in 空們:
        有 = [e for e, n, _ in 紙.件們() if n in 圖._詞['多邊']]
        if len(有) != 1:
            raise 接不上('哪一個圖形')
        return 有[0]
    m = re.fullmatch('(新|舊)?"([^"]*)"', w)
    同 = [e for e, n, _ in 紙.件們() if n == m[2]]
    if 同:
        return 同[-1]
    if 紙.問中:
        raise 接不上(f'沒說過 {m[2]}')
    if m[2] not in 圖._詞['多邊']:
        return 紙.找({'冠': 'a', '件': 1, '形': None, '名': m[2], '性': ()})
    if m[2] == 'triangle':
        e = 紙.開(m[2], '三角')
    else:
        e = 紙.號('角')
        紙.加(f'名 {e} = {m[2]} ; 量')
    全, _ = _邊們(紙, e)
    for x in [*全, '周長']:
        紙.格(x)
    紙.加(f"t0 加總({e}.周長, {', '.join((f'{e}.{x}' for x in 全))})")
    return e

def _排邊(紙, 詞, 格, 空們):
    if 詞 == '同一' or 詞 == '比較':
        甲, 乙 = (_找多邊(紙, 格[0], 空們), _找多邊(紙, 格[2], 空們))
        格們 = []
        for e in (甲, 乙):
            if 紙.名字(e) in 圖._詞['多邊']:
                全, 用 = _邊們(紙, e)
                剩 = [x for x in 全 if x not in 用]
                if not 剩 or 用:
                    raise 接不上('共用的是哪一條邊')
                格們.append(f'{e}.{剩[0]}')
            elif e.startswith('方'):
                格們.append(f'{e}.邊')
            else:
                raise 接不上('共用的是哪一條邊')
        紙.加(f't0 比較({格們[0]}, {格們[1]}, 長, 倍 1)')
        if 詞 == '同一':
            g = 紙.號('塊')
            紙.格('周長')
            紙.格('兩個周長')
            紙.加(f'名 {g} = figure ; 量', f't0 加總({g}.兩個周長, {甲}.周長, {乙}.周長)', f't0 加總({g}.兩個周長, {g}.周長, {格們[0]}, {格們[1]})')
        return
    if 格[0] == '合起來的圖':
        有 = [e for e, n, _ in 紙.件們() if n == 'figure']
        if len(有) != 1:
            raise 接不上('兩個圖形沒說貼在一起')
        紙.加(f"t0 量({有[0]}, 周長, {紙.值(_讀數(格[2]), '周長')})")
        return
    e, v = (_找多邊(紙, 格[0], 空們), _讀數(格[2]))
    全, 用 = _邊們(紙, e)
    if 格[1] == '周長':
        紙.加(f"t0 量({e}, 周長, {紙.值(v, '周長')})")
        if '每邊一樣' in 格 and v[1] is not None:
            紙.加(*(f't0 比較({e}.{x}, {e}.{全[0]}, 長, 倍 1)' for x in 全[1:]))
        return
    if 格[1] == '每一邊':
        if v[1] is None:
            if not any((f'比較({e}.{全[1]}, {e}.{全[0]}, 長, 倍 1)' in r for r in 紙.全)) and len({r.split(', ')[-1] for r in 紙.全 if re.match(f't0 量\\({e}, 邊\\d', r)}) != 1:
                raise 接不上('沒說每邊一樣長')
            紙.加(f't0 量({e}, {全[0]}, x)')
            return
        if 用:
            raise 接不上('邊說過了')
        紙.加(*(f"t0 量({e}, {x}, {紙.值(v, '長')})" for x in 全))
        return
    哪, k = 格[1].split('·')
    if 哪 == '最後一邊' and v[1] is None and (len(用) == len(全)):
        紙.加(f't0 量({e}, {全[-1]}, x)')
        return
    n = int(格[3][1:])
    if k == '1':
        紙.邊備 = [x for x in 全 if x not in 用]
        if 哪 in ('其他邊', '最後一邊') and (len(紙.邊備) != n or not 用) or len(紙.邊備) < n:
            raise 接不上('幾條邊對不上')
        if 哪 == '邊' and v[1] is None:
            raise 接不上('哪一條邊')
    x = 紙.邊備[int(k) - 1]
    紙.加(f"t0 量({e}, {x}, {紙.值(v, '長')})")
    值們 = [F(m[1]) for y in 全 if (m := next((m for r in 紙.全 if (m := re.match(f't0 量\\({e}, {y}, ([\\d/.]+)\\)', r))), None))]
    if len(值們) == len(全) and 2 * max(值們) >= sum(值們):
        raise 接不上('這幾條邊圍不起來')

def _裝的(紙):
    x = [k for k, _, _ in 紙.件們(('箱', '方塊'))] or [k for k, n, _ in 紙.件們(('地',)) if n in ('pond', 'lake', 'pool', 'trough')]
    if not x:
        raise 接不上('沒有裝東西的')
    return x[-1]

def _末線(紙):
    x = [k for k, _, _ in 紙.件們(('線',))]
    if not x:
        raise 接不上('沒有路')
    return x[-1]
