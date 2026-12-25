# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
from fractions import Fraction as F
import 因果模擬 as 舊
import 螺旋語 as 語
import 詞形
翻好 = namedtuple('翻好', '行們 問 翻不了 可分 可負', defaults=((), ()))
_名 = '[A-Za-z_一-鿿][\\w一-鿿]*'
_格 = f'{_名}\\.{_名}(?:\\s*@\\s*t\\d+)?'
_數 = '-?\\d+(?:\\.\\d+)?(?:/\\d+)?'

class 翻不了(Exception):
    pass

class _翻一張:

    def __init__(self, 表文: str, 題: str, 誰: str):
        self.題, self.誰, self.名們, self.量們, self.負 = (題, 誰, {}, {}, set())
        self.事, self.問們, self.k, self.件, self.註 = ([], [], {}, 0, '')
        self.有, self.整們, self.餘們 = ({}, {}, set())
        行們 = [re.split('\\s#', x, maxsplit=1) for x in 表文.splitlines()]
        行們 = [(a.strip(), ''.join(b).strip()) for a, *b in 行們 if a.strip() and (not a.strip().startswith('#'))]
        for 身, _ in 行們:
            if (m := re.fullmatch('名\\s+(\\S+)\\s*=\\s*([^;]*)(?:;(.*))?', 身)):
                self.名們[m[1]] = (m[2].strip(), {*(m[3] or '').split()})
            elif (m := re.fullmatch('量\\s+(\\S+)\\s*=\\s*([^;]*)(?:;.*)?', 身)):
                self.量們[m[1]] = 舊._值(m[2])
                self.負 |= {m[1]} if '可負' in 身 else set()
            else:
                for n, v in 舊._行內量.findall(身):
                    self.量們.setdefault(n, 舊._值(v))
        行們 = [(舊._行內量.sub(lambda m: m[1], a), b) for a, b in 行們 if not re.match('(?:名|量)\\s', a)]
        self.號 = self._編號([a for a, _ in 行們])
        for 身, _ in 行們:
            self._誰有(身)
        for 身, 註 in 行們:
            self._一行(身, 註)

    def _編號(self, 身們: list) -> dict:
        import 骨架
        當主 = {n for s in 身們 for m in re.finditer(f'({_名})\\s*(?:\\.|->)|(?:->|[（(])\\s*({_名})', s) for n in m.groups()}
        出, 幾個, 頭們 = ({}, {}, 語.版本表()['運算大類'])
        for 代, (字, 標) in self.名們.items():
            類 = '人' if '人' in 標 else '地方' if '位置' in 標 else 骨架.名類源(字 or 代, '主' if 代 in 當主 else '受')[0]
            類 = 類 if 類 in 頭們 else '物品' if 標 & {'可數', '不可數', '可分', '不可分', '物'} else '未定'
            頭 = '地方' if 類 == '地方' else 頭們[類]
            幾個[頭] = 幾個.get(頭, 0) + 1
            出[代] = (頭 + _字母(幾個[頭]), 類)
        return 出

    def _位(self, 字: str) -> int:
        尾 = 詞形.幹(字.split()[-1].lower()) if 字.split() else ''
        return next((m.start() for m in re.finditer("[A-Za-z][A-Za-z'-]*", self.題) if 尾 and (m[0] == 字 or 詞形.幹(m[0].lower()) == 尾)), 0)

    def _誰有(self, 身: str):
        格們 = re.findall(f'({_名})\\.({_名})', 身)
        if (m := re.match(f't\\S+\\s+(?:量|擁有)[（(]\\s*({_名})\\s*[,，]\\s*({_名})', 身)):
            格們.append((m[1], m[2]))
        if (m := re.match(f't\\S+\\s+(?:比較|移轉|移動|取分)[（(]\\s*({_名})\\s*(?:->|→|[,，])\\s*({_名})\\s*[,，]\\s*({_名})', 身)):
            格們 += [(m[1], m[3]), (m[2], m[3])]
        for 人, 物 in 格們:
            if 人 in self.號 and 物 in self.號:
                self.有.setdefault(self.號[物][0], {}).setdefault(self.號[人][0])

    def _代(self, t: str) -> str:
        if t == '外':
            return t
        if t in self.號:
            return self.號[t][0]
        if t in self.量們:
            return str(self.量們[t]) if self.量們[t] is not None else self.k.setdefault(t, f'k{len(self.k) + 1}')
        raise 翻不了(f'「{t}」沒有命名')

    def 式(self, s: str) -> str:
        s = re.sub('\\s*@\\s*', '@', s.strip())
        if re.search('@t\\d+\\.\\d', s):
            raise 翻不了('半拍的時點')

        def 換(m):
            字 = self._代(m[1]) + (f'.{self._代(m[2])}' if m[2] else '') + (m[3] or '')
            return f'({字})' if m[0] != s and re.fullmatch(_數, 字) and re.search('[-/]', 字) else 字
        出 = re.sub(f'({_名})(?:\\.({_名}))?(@t\\d+)?', 換, s)
        return re.sub('(\\d+(?:\\.\\d+)?)%', lambda m: str(F(m[1]) / 100), 出)

    def 值(self, s: str, t: int, 物: str) -> str:
        return self._一步(舊.讀式(s, {'量們': self.量們, '名們': self.名們}), t, 物)

    def _一步(self, 樹, t: int, 物: str) -> str:
        if 樹[0] == '數':
            return str(樹[1])
        if 樹[0] == '量':
            return self._代(樹[1])
        if 樹[0] == '實':
            return f'{self._代(樹[1])}.{物}@t{(t if 樹[2] is None else 樹[2])}'
        if 樹[0] == '格':
            return f'{self._代(樹[1])}.{self._代(樹[2])}@t{(t if 樹[3] is None else 樹[3])}'
        if 樹[0] == '負':
            樹 = ('-', ('數', F(0)), 樹[1])
        甲, 乙 = (self._一步(樹[1], t, 物), self._一步(樹[2], t, 物))
        if all((re.fullmatch(_數, x) for x in (甲, 乙))):
            a, b = (F(甲), F(乙))
            if 樹[0] == '/' and (not b):
                raise 翻不了('除以零')
            return str(a / b if 樹[0] == '/' else {'+': a + b, '-': a - b, '*': a * b}[樹[0]])
        k = self._新k()
        if 樹[0] in '+*':
            self.寫('比較', t, k, 甲, 物, '差' if 樹[0] == '+' else '倍', 乙)
        else:
            self.寫('比較', t, 甲, 乙, 物, '差' if 樹[0] == '-' else '倍', k)
        return k

    def _新k(self) -> str:
        return self.k.setdefault(f'·{len(self.k)}', f'k{len(self.k) + 1}')

    def _邊(self, s: str, t: int, 物: str) -> str:
        return self.式(s) if re.fullmatch(f'{_名}(?:\\s*@\\s*t\\d+)?|{_格}', s.strip()) else self.值(s, t, 物)

    def 寫(self, 種: str, t: int, *參):
        self.件 += 1
        self.事.append((種, f'S0.{self.件}', f't{t}', *參, self.註))

    def _一行(self, 身: str, 註: str):
        self.註 = 註
        if 身.startswith(('問法', '背 ')):
            return
        if (m := re.fullmatch('問\\s+(.+)', 身)):
            self.問們.append(m[1].strip())
            return
        m = re.fullmatch('t(\\d+)\\s+(\\S+?)\\s*[（(](.*)[)）]', 身)
        做 = m and {'量': self.量, '擁有': self.量, '移轉': self.移轉, '移動': self.移轉, '比較': self.比較, '加總': self.加總, '率': self.率, '積': self.積, '取分': self.取分, '重複': self.重複, '經過': self.經過, '整除': self.整除}.get(m[2])
        if not 做:
            raise 翻不了(f'沒有這種行：{身[:30]}')
        做(int(m[1]), *舊._切參(m[3]))

    def _兩端(self, s: str) -> list:
        return [self.式(x) for x in re.split('\\s*(?:->|→)\\s*', s)]

    def 量(self, t, 主, 物, 值, *_):
        物 = self.式(物)
        self.寫('量', t, self.式(主), 物, self.值(值, t, 物))

    def 移轉(self, t, 兩, 物, 值, *_):
        物 = self.式(物)
        self.寫('移轉', t, *self._兩端(兩), 物, self.值(值, t, 物))

    def 取分(self, t, 兩, 物, 值):
        物 = self.式(物)
        self.寫('取分', t, *self._兩端(兩), 物, self.值(值, t, 物), '現在')

    def 重複(self, t, n, 裡):
        m = re.fullmatch('移轉\\s*[（(](.*)[)）]', 裡)
        if not m:
            raise 翻不了('重複的不是移轉')
        兩, 物, 值 = 舊._切參(m[1])[:3]
        self.移轉(t, 兩, 物, f'({n}) * ({值})')

    def 經過(self, t, 值, 物):
        物 = self.式(物)
        值 = self.值(值, t, 物)
        for 人 in self.有.get(物, ()):
            self.寫('移轉', t, '外', 人, 物, 值)

    def 比較(self, t, 甲, 乙, 物, 果):
        型, _, 值 = 果.strip().partition(' ')
        物 = self.式(物)
        if 型 == '等':
            型, 值 = ('倍', '1')
        if 型 not in ('差', '倍'):
            raise 翻不了(f'比較只說{型}')
        self.寫('比較', t, self._邊(甲, t, 物), self._邊(乙, t, 物), 物, 型, self.值(值, t, 物))

    def 率(self, t, 總, 底, 物, 每):
        物 = self.式(物)
        self.寫('率', t, self._邊(總, t, 物), self._邊(底, t, 物), 物, self.值(每, t, 物))

    def 積(self, t, 總, 甲, 乙, 物):
        self.率(t, 總, 甲, 物, 乙)

    def 加總(self, t, 全, *部):
        if len(部) > 1 and all((re.fullmatch(_格, x) for x in 部)):
            self.寫('加總', t, self.式(全), ['部', *(x if '@' in x else f'{x}@t{t}' for x in map(self.式, 部))])
            return
        有主 = next((x for x in (全, *部) if re.fullmatch(_格, x)), None)
        物 = self.式(re.split('[.@]', 有主)[1]) if 有主 else self._只是數()
        全, (和, *餘) = (self._邊(全, t, 物), [self.值(x, t, 物) for x in 部])
        for x in 餘[:-1]:
            新 = self._新k()
            self.寫('比較', t, 新, 和, 物, '差', x)
            和 = 新
        self.寫('比較', t, 全, 和, 物, *(('差', 餘[-1]) if 餘 else ('倍', '1')))

    def _只是數(self) -> str:
        if '·數' not in self.名們:
            self.名們['·數'] = ('number', {'可分'})
            self.號['·數'] = ('物品' + _字母(1 + sum((號.startswith('物品') for 號, _ in self.號.values()))), '物品')
        return self.號['·數'][0]

    def 整除(self, t, 總, 每, 商, 餘, 進='', *其他):
        if 其他 or 進 == '餘非零':
            raise 翻不了('整除又說剩下的不是零')
        self.整們.update({商: ('下整', 總, 每), **({進: ('上整', 總, 每)} if 進 else {})})
        self.餘們.add(餘)

    def 問(self) -> str:
        if len(self.問們) != 1:
            raise 翻不了(f'有 {len(self.問們)} 個問')
        q = self.問們[0]
        if (m := re.fullmatch('(上整|下整)\\s+(.+?)\\s*[÷/]\\s*(.+)', q)):
            return f'{m[1]} {self.式(m[2])} ÷ {self.式(m[3])}'
        if q in self.整們:
            向, 總, 每 = self.整們[q]
            return f'{向} {self.式(總)} ÷ {self.式(每)}'
        if self.整們:
            raise 翻不了('整除的結果還要再算')
        if q.startswith(('若', '最小整數', '最大整數', '查')):
            raise 翻不了(f'沒有這種問法：{q[:12]}')
        return self.式(q)

    def 行們(self) -> list:
        乾淨 = lambda 字: re.sub('[=@、｜]', ' ', 字).strip()
        出 = [語.行('句', 0, '、'.join((f'{號}={類}={乾淨(self.名們[代][0]) or 代}@{self._位(self.名們[代][0])}' for 代, (號, 類) in self.號.items())))]
        for 種, 號, t, *參, 註 in self.事:
            出 += [組(種, 號, t, *參), self._源(號, 種, 註)]
        return 出

    def _源(self, 號, 種, 註) -> str:
        句 = (re.search('句(\\d+)', 註) or [0, '0'])[1]
        文 = [(self.題.find(w), w) for w in re.findall('"([^"]+)"', 註)]
        return f"(源 {號} {self.誰} 句{句} {種} _{''.join((f' (文 值@{p} {chr(34)}{w}{chr(34)})' for p, w in 文 if p >= 0))})"

def _字母(n: int) -> str:
    出 = ''
    while n:
        n, r = divmod(n - 1, 26)
        出 = chr(65 + r) + 出
    return 出

def 組(種, *格們) -> str:
    return f"({種} {' '.join(('(' + ' '.join(x) + ')' if isinstance(x, list) else str(x) for x in 格們))})"

def 翻表(表文: str, 題: str='', 誰: str='舊程式') -> 翻好:
    try:
        一 = _翻一張(表文, 題, '舊·' + re.sub('\\s', '', 誰))
        問 = 一.問()
        可分 = tuple((一.號[代][0] for 代, (_, 標) in 一.名們.items() if '可分' in 標))
        return 翻好(一.行們(), 問, '', 可分, tuple((一.k[n] for n in 一.k if n in 一.負))) if 一.事 or 一.整們 else 翻好([], '', '只有算式，沒有事實')
    except 翻不了 as e:
        return 翻好([], '', str(e))
    except (舊.拒, ValueError, TypeError) as e:
        return 翻好([], '', f'寫法不合：{e}')
_假問 = ' How many are there?'

def 舊的讀這句(句: str, 前文=()) -> tuple:
    import 每句出事實 as 舊讀者
    切 = lambda 們: 舊讀者._句們(' '.join((x.strip() for x in 們)) + _假問)[:-1]
    前, 全 = (切(前文) if 前文 else [], 切([*前文, 句]))
    if 全[:len(前)] != 前:
        raise 翻不了('前面幾句和這一句，舊的切法連在一起了')
    讀者 = 舊讀者._讀者()
    讀者.子類, 讀者.原文, 讀者.句們 = (舊讀者._子類表([*全, _假問]), ' '.join([*前文, 句]), [*全, _假問])
    if not 前文:
        代 = [d['原字'] for d in 語.取欄(_基本(句), '代') if d['原字'].lower() in 舊讀者._代名]
        讀者.末名, 讀者.次名 = ((代 or [None])[0], (代 or [None])[-1])
    for i, s in enumerate(前):
        舊讀者._讀一句(讀者, i, s)
    已有 = len(讀者.簿.事實)
    因 = [x for i, s in enumerate(全[len(前):], len(前)) if (x := 舊讀者._讀一句(讀者, i, s))]
    return (讀者.簿.事實[已有:], 讀者.簿, '、'.join(因))

def 問舊的(句: str, 前文=()) -> list:
    from 讀者寫行 import 一句
    try:
        事們, 簿, 因 = 舊的讀這句(str(句), 前文)
        return [] if 因 else _寫一句(一句(str(句), '舊話翻新話'), 事們, 簿).行們()
    except 翻不了:
        return []

def 補讀(句: str, 前文=()) -> list:
    import os
    import 接基本行
    寫 = os.environ.get('JIUHUA')
    return 問舊的(句, 前文) if (寫 == '開' if 寫 else 接基本行.登記()['舊話翻新話']['預設']) and (not 接基本行.是中文(句)) else []

class _寫一句:

    def __init__(self, 筆, 事們: list, 簿):
        self.筆, self.簿, self.用過, self.空們 = (筆, 簿, set(), {})
        self.事們 = self._合成取分([f for f in 事們 if not (f[0] == '量' and self._沒說(f[5]))])
        self.人名, self.物名 = ({v: k for k, v in 簿.人.items()}, {v: k for k, v in 簿.物.items()})
        self.動 = _動詞(筆.句)

    def _沒說(self, x) -> bool:
        return isinstance(x, str) and x in self.簿.量名 and (self.簿.量名[x] is None)

    def _合成取分(self, 事們: list) -> list:
        出 = []
        for f in 事們:
            前 = 出[-1] if 出 else None
            if f[0] == '移轉' and f[4] == '外' and 前 and (前[0] == '比較') and (前[6] == '倍') and (前[3] == f[6]) and (str(前[4]).split('@')[0] == f'{f[3]}.{f[5]}'):
                出[-1] = ('取分', *f[1:6], 前[7])
            else:
                出.append(f)
        return 出

    def 數(self, v):
        候 = [d for d in self.筆.數 if d not in self.用過 and d.值 not in (None, 'x') and (F(d.值) == v)] if isinstance(v, F) else []
        if len(候) != 1:
            raise 翻不了(f'{v} 對不回句子裡的數')
        self.用過.add(候[0])
        return 候[0]

    def 找字(self, 字: str, 從=0):
        import 每句出事實 as 舊讀者
        尾 = (字.split() or [''])[-1]
        字們 = sorted((self._字(d) for 種 in ('詞', '代', '字', '動') for d in 語.取欄(_基本(self.筆.句), 種) if d['位'] != ''), key=lambda m: m.start())
        for m in 字們:
            末 = m[0].split()[-1]
            if m.end() - len(末) >= 從 and 尾 and (末 == 尾 or (末.islower() and 尾 in (詞形.幹(末), 舊讀者._幹(末)))):
                return re.compile(re.escape(末)).match(self.筆.句, m.end() - len(末))
        return None

    def _字(self, d: dict):
        return re.compile(re.escape(d['原字'])).match(self.筆.句, int(d['位']))

    def 空(self, 缺: str, m=None) -> str:
        位 = m.start() if m else None
        if (缺, 位) not in self.空們:
            self.空們[缺, 位] = self.筆.空(缺, 位, m[0] if m else '')
        return self.空們[缺, 位]

    def 代名(self, 受: bool):
        import 每句出事實 as 舊讀者
        動位 = self.動[0] if self.動 else 0
        們 = [m for m in map(self._字, 語.取欄(_基本(self.筆.句), '代')) if m[0].lower() in 舊讀者._代名 and (m.start() > 動位) == 受]
        return 們[0] if len(們) == 1 else None

    def 人(self, 號: str, 受=False):
        if 號 == '外':
            return '外'
        字 = self.人名.get(號, '')
        import 每句出事實 as 舊讀者
        m = self.找字(字)
        if not m or m[0].lower() in 舊讀者._代名:
            return self.空('人', m or self.代名(受))
        return self.筆.名(m.end() - len(字) if self.筆.句[:m.end()].endswith(字) else m.start(), m.end())

    def 東西(self, 號: str, d):
        if d.字.startswith('$'):
            return self.筆.名(d.位, d.位 + 1)
        後 = d.位 + len(d.字)
        if not (m := self.找字(self.物名.get(號, ''), 後)):
            return self.空('東西')
        from 讀者寫行 import 字表
        中, 不是名 = (self.筆.句[後:m.start()], {w for k in ('虛字', '指整堆的字', '不能當作看過就好的字', '不當名字的字') for w in 字表()[k]})
        連著 = re.fullmatch(' (?:[a-z-]+ ){1,2}', 中) and (not 不是名 & {*中.split()})
        return self.筆.名(m.start() - len(中.lstrip()) if 連著 else m.start(), m.end())

    def 行們(self) -> list:
        動 = 詞形.動詞原形(self.動[1].lower()) or self.動[1] if self.動 else ''
        for f in self.事們:
            種, 參 = (f[0], f[3:])
            if 種 not in ('量', '移轉', '取分', '率') or (種 != '率' and any((isinstance(x, str) and x in self.簿.量名 for x in 參))):
                raise 翻不了(f'{種} 還不會寫成一句的行')
            d = self.數(參[-1])
            物 = self.東西(參[-2], d)
            if 種 == '量':
                self.筆.寫('量', self.人(參[0]), 物, d, 角色='持有')
            elif 種 == '移轉':
                self.筆.寫('移轉', self.人(參[0]), self.人(參[1], 受=參[0] != '外'), 物, d, 角色=動)
            elif 種 == '取分':
                self.筆.寫('取分', self.人(參[0]), self.人(參[1], 受=參[0] != '外'), 物, d, self.筆.空('底', d.位, d.字), 角色=動)
            else:
                self._率(參, 物, d)
        if not self.筆._件:
            raise 翻不了('舊的只記了數，沒寫誰和什麼')
        if self.動:
            self.筆.用到('動作', self.動[0], self.動[0] + len(self.動[1]))
        self._交代()
        return self.筆.行們

    def _率(self, 參, 物, d):
        格 = next((c for c in self.簿.數格.values() if c.get('格') == 參[1] and c.get('角色') == '率的底'), None)
        if not 格:
            raise 翻不了('每一個什麼，舊的沒寫下來')
        底數 = self.數(F(格['值']))
        m = self.找字(格['物'], 底數.位 + len(底數.字))
        if not m:
            raise 翻不了('每一個什麼，不在這句裡')
        底, 主 = (self.筆.名(m.start(), m.end()), self.找字(格['主'] or ''))
        self.筆.寫('量', self.筆.名(主.start(), 主.end()) if 主 else self.空('人'), 底, 底數, 角色='有這麼多')
        self.筆.寫('率', self.筆.空('數'), 底, 物, d, 角色='每一個', 依=tuple((self.筆.名(int(x['位']), int(x['位']) + len(x['原字'])) for x in 語.取欄(_基本(self.筆.句), '用處') if x['哪種'] == '每一個')))

    def _交代(self):
        from 讀者寫行 import 字表
        import 接基本行
        不行 = {*字表()['不能當作看過就好的字'], *字表()['不定數'], *接基本行.登記()['舊話翻新話']['說先後的字']}
        寫過 = {int(p) for x in self.筆.行們 for p in re.findall('@(\\d+)', x)}
        for m in (self._字(d) for 種 in ('詞', '代', '字', '動') for d in 語.取欄(_基本(self.筆.句), 種) if d['位'] != ''):
            if m[0].lower() not in 不行 and m.start() not in 寫過:
                self.筆.用到('舊的讀過', m.start(), m.end())

def _動詞(句: str) -> tuple:
    return next(((int(d['位']), d['原字']) for d in 語.取欄(_基本(句), '動') if d['位'] != ''), ())

def _基本(句: str) -> tuple:
    import 接基本行
    return 接基本行.基本行(str(句))
