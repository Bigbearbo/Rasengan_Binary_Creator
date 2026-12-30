# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import re
_種 = {}

class 兩種都通(Exception):

    def __init__(self, 們: list):
        self.們 = 們
        super().__init__('兩種都說得通：' + '；'.join((f'{讀}，答 {答}' for 讀, 答 in 們)))

class 分不清(Exception):
    pass

def 缺指定日(問天, 各組, 看, 已分日=False):
    日期 = [[看.哪天(f) for f in 組] for 組 in 各組]
    if not 已分日 and (not any((d for days in 日期 for d in days))):
        return (False, [])
    return (True, [i for i, days in enumerate(日期) if not any((問天 <= d for d in days))])

class 題目沒說(str):
    pass

class 只算到一份(str):

    def __new__(cls, 因: str, 各份=()):
        自己 = super().__new__(cls, 因)
        自己.各份 = [*各份]
        return 自己

class 缺一格(str):

    def __new__(cls, 因: str, 問: str, 說: str, 說完: int=0, 已知: str=''):
        自己 = super().__new__(cls, 因)
        自己.問, 自己.說, 自己.說完, 自己.已知 = (問, 說, 說完, 已知)
        return 自己

    def __getnewargs__(self):
        return (str(self), self.問, self.說, self.說完, self.已知)

    @classmethod
    def 價錢(cls, 因: str, 物: str, 單: str='dollar'):
        return cls(因, f'How much does one {物} cost?', f'One {物} costs {{}} {單}s.') if 物.isascii() else 因

class 沒做過(str):
    pass

def 均分的(看, 句號=None, 物=None) -> list:
    return [x for x in 看.帳.事實 if ['性質', '均分'] in x and (句號 is None or x[1].split('.')[0] == 句號) and (物 is None or x[5] == 物 or '空' in x[5] + 物 or (x[5] not in 看.提過))]

def 幾個人(x, 看) -> int:
    p = x[3] if x[4] == '外' else x[4]
    if '+' in p:
        return len(set(p.split('+')))
    們 = [g[5] for g in 看.帳.事實 if g[0] == '量' and g[4] == p and (g[1].split('.')[0] == x[1].split('.')[0])]
    if len(們) == 1 and str(們[0]).isdigit():
        return int(們[0])
    import 文法部件
    代們 = {w.lower() for 格, _, w in 看.文們(x) if 格 == ('來' if x[4] == '外' else '去')}
    if p in 看.提過 and (看.提過[p].多 or any(((文法部件.字表()['人稱'].get(w) or [''])[0] == '複' for w in 代們))):
        raise 分不清(f'{看.叫(p)} 有幾個人一起分，沒說')
    return 1

def 一人一筆(f, 看) -> list:
    from fractions import Fraction as F
    邊 = 3 if '+' in str(f[3]) else 4
    們 = list(dict.fromkeys(f[邊].split('+')))
    if not re.fullmatch('\\d+(?:\\.\\d+)?', str(f[6])) or len(均分的(看, f[1].split('.')[0], f[5])) != 1:
        raise 分不清('好幾個人一起，每個人各多少')
    一份 = F(str(f[6])) / len(們)
    if 一份.denominator != 1 and (not (f[5] in 看.提過 and 看.提過[f[5]].類 in ('錢', '單位'))):
        raise 分不清(f'{f[6]} 個 {看.叫(f[5])} 分給 {len(們)} 個人，分不平')
    出 = []
    for i, 誰 in enumerate(們, 1):
        出.append([f[0], f'{f[1]}.{i}', f[2], *((誰, f[4]) if 邊 == 3 else (f[3], 誰)), f[5], str(一份)])
        看.抄來源(f, 出[-1], 看.源們[f[1]][4])
    return 出

def 一起平分(f, 看) -> list:
    from fractions import Fraction as F
    g = [x for x in f if x != ['性質', '均分']]
    if 看.問:
        return g
    同 = 均分的(看, f[1].split('.')[0], f[5])
    全, 我 = (sum((幾個人(x, 看) for x in 同)), 幾個人(f, 看))
    from 事實_量 import 其餘以外的
    if 其餘以外的(f, 看):
        if 全 != 我:
            raise 分不清('留下一些，其餘好幾邊一起分，還不會')
        return g
    if f[6] == '全部' or re.fullmatch('k\\d+', str(f[6])):
        return ['取分', *g[1:6], str(F(我, 全)), f't{min((int(x[2][1:]) for x in 同)) - 1}']
    if not re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(f[6])):
        raise 分不清('一起平分的有幾個，沒說')
    一份 = F(str(f[6])) / 全
    if 一份.denominator != 1 and (not (f[5] in 看.提過 and 看.提過[f[5]].類 in ('錢', '單位'))):
        raise 分不清(f'{f[6]} 個 {看.叫(f[5])} 分給 {全} 個人，分不平')
    return [*g[:6], str(一份 * 我), *g[7:]]

def 平分剩的(事們, 要, 看) -> list | None:
    們 = [g for g in 事們 if g[0] == '取分' and any((x[1] == g[1] for x in 均分的(看, None, 要[4])))] if 要[0] == '量' and 要[2] != 't0' else []
    if not 們 or len({g[1].split('.')[0] for g in 們}) != 1 or {g[3] for g in 們} != {要[3]}:
        return None
    自己也有 = any((x[3] == x[4] or x[4] == 要[3] for x in 均分的(看, 們[0][1].split('.')[0], 要[4])))
    if 自己也有 and ('剩下' not in 看.問法 or any((格 in ('主', '在') for 格, _, _ in 看.文們(要)))):
        return None
    if any((g[0] in ('量', '移轉', '取分') and int(re.match('S(\\d+)', g[1])[1]) > int(re.match('S(\\d+)', 們[0][1])[1]) and ('x' not in map(str, g)) for g in 看.帳.事實)):
        return None
    幾 = sum((幾個人(x, 看) for x in 均分的(看, 們[0][1].split('.')[0], 要[4])))
    return [*[g for g in 事們 if g not in 們], ['整除', f'{要[1]}分剩', f't{看.現}', f'{要[3]}.{要[4]}@{們[0][7]}', str(幾), 'k9811', 'k9812', 'k9813', None]]

def 登記(類):
    _種[類.名] = 類()
    return 類

def 拿(名: str):
    from 讀者寫行 import 字表
    for 檔 in 字表()['事實種類們'] if 名 not in _種 else ():
        importlib.import_module(檔)
    return _種.get(名) or 一種(名)

def 全部() -> list:
    from 讀者寫行 import 字表
    檔們 = 字表()['事實種類們']
    for 檔 in 檔們:
        importlib.import_module(檔)
    return sorted(_種.values(), key=lambda 種: 檔們.index(type(種).__module__) if type(種).__module__ in 檔們 else len(檔們))

def 攤(x) -> list:
    return [z for y in x for z in 攤(y)] if isinstance(x, (list, tuple)) else [x]

def 是性質(x) -> bool:
    return isinstance(x, (list, tuple)) and x[0] == '性質'

def 性質(格們) -> dict:
    return {x[1]: x[2].strip('"') if len(x) > 2 else '' for x in 格們 if 是性質(x)}

def 分著有(看, 動: str, 物: str, *人們) -> bool:
    from 基本.查 import 動作是
    return 動 in 動作是('收到', 還有=('get',)) and any((f[0] == '加總' and all((any((p == 人 and 看.同類(物, [o]) for p, o in 看.帳格(f))) for 人 in 人們)) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實)))

def 動手的(f, 看) -> str:
    誰 = 性質(f).get('動手', '')
    return 看.帳.填.get(誰, 誰) if 誰.startswith('空') or 誰 in 看.提過 else next((h for h, x in 看.提過.items() if 誰 and x.字 == 誰), '')

class 一種:
    跟著時間變 = False
    名, 是事件, 不進帳, 搬東西, 說有多少, 看同問, 整句歸我, 重播欄 = ('', False, False, False, False, False, False, ())
    可以只算一段 = False
    說每一個 = False
    從誰到誰 = False
    倒著補 = True
    一個配幾個 = False
    看幾個人 = False
    兩邊比 = False
    切開 = False
    有人在做 = False
    退回不能少 = False
    分單複 = True

    def 說多久(self, f) -> bool:
        return False

    def __init__(self, 名: str=''):
        self.名 = self.名 or 名

    def 發生(self, 參) -> bool:
        return self.是事件

    def 帳格(self, 參):
        return []

    def 其實是(self, 參, 源, 本句, 前面):
        return None

    def 少掉(self, 參):
        return []

    def 可寫(self, 文們):
        return set()

    @staticmethod
    def 比寫的(文們) -> set:
        from fractions import Fraction as F
        們 = [字.replace(' to ', ':').split(':') for 格, _, 字 in 文們 if 格 == '值']
        return {str(F(甲) / F(乙)) for x in 們 if all((y.isdigit() and int(y) for y in x)) for 甲, 乙 in zip(x, x[1:])}

    def 定時刻(self, 參, t):
        return 參

    def 哪個動作(self, 參, 角色: str) -> str:
        return 角色.split('·')[0]

    def 旁邊的人(self, 參, 代):
        return [p for p, _ in self.帳格(參) if p != 代] if 代 in 攤(參) else None

    def 補(self, 空, f, 看):
        return None

    def 後面才說(self, f, 代, 帳) -> set:
        return set()

    def 挑(self, 空, f, 候, 看):
        return 候

    def 比兩樣東西(self, f, 甲, 乙) -> bool:
        return False

    def 整理(self, 事們, 要, 看):
        return (事們, 要)

    def 用得到同問(self, 要, 同問, 看) -> bool:
        return False

    def 要等誰(self, f, 等):
        return None

    def 變成(self, f, 看):
        if any(('+' in str(x) for x in 攤(f[3:]))):
            raise 分不清('好幾個人一起，每個人各多少')
        return [f]

    def 跟這問有關(self, 參, 問物, 填):
        return None

    def 不指什麼(self, 參):
        return False

    def 前後都說了(self, 要, 帳) -> bool:
        return False

    def 交代了(self, f, 做們) -> bool:
        return False

    def 不受影響(self, 要, 做們):
        return False

    def 會動到錢(self, 參):
        return False

    def 自己數幾個(self, 要, 問法) -> bool:
        return False

    def 沒算到(self, f, 要, 看):
        return f'讀懂了，但還不會把「{self.名}」算進帳' if type(self) is 一種 else None

    def 找(self, 要, 事們, 看):
        return (None, f'還不會拿「{self.名}」去表上對')

    def 挑問的(self, 找們, 表上):
        return None

    def 換問句(self, 問句):
        return []

    def 有得問(self, 行們):
        return True

    def 算用到(self, 字, 問句, 要):
        return False

    def 接手(self, 要, 事們, 看):
        return False

    def 只變快慢(self, 參) -> bool:
        return False

    def 入簿(self, 號, t, 參, 簿):
        簿.寫(self.名, 號, t, *map(簿.值, 參))
