# -*- coding: utf-8 -*-
from fractions import Fraction as F
from math import gcd
from 數詞 import 第幾字
from 事實種類 import 一種, 登記, 題目沒說
_無 = '沒寫'

def 幾分(鐘: str):
    頭 = 鐘.removesuffix('am').removesuffix('pm')
    if ':' not in 頭 or not 頭.replace(':', '').isdigit():
        return None
    時, 分 = map(int, 頭.split(':'))
    return (時 % 12 + (12 if 鐘.endswith('pm') else 0) if 鐘[-2:] in ('am', 'pm') else 時) * 60 + 分

def 公倍(甲: F, 乙: F) -> F:
    母 = 甲.denominator * 乙.denominator
    a, b = (int(甲 * 母), int(乙 * 母))
    return F(a * b // gcd(a, b), 母)

def 排著的也有幾個(事們: list, 要: list, 看) -> list:
    if 要[0] != '量' or 要[5] != 'x' or any((f[0] == '量' and f[4] == 要[4] for f in 事們)) or (要[3] != '那裡' and (not any((f[0] == '移轉' and f[5] == 要[4] and (要[3] in f[3:5]) for f in 事們)))):
        return 事們
    排 = [f for f in 事們 if f[0] == '隔' and f[3] == 要[4] and str(f[7]).isdigit()]
    if len(排) != 1:
        return 事們
    補 = ['量', f'{排[0][1]}排', 排[0][2], *要[3:5], 排[0][7]]
    看.抄來源(排[0], 補, '持有')
    return [*事們, 補]

@登記
class 隔(一種):
    名, 整句歸我, 分單複, 重播欄 = ('隔', True, False, ('誰', '動', '單位', '每隔', '幾個', '起', '迄'))

    def 可寫(self, 文們):
        鐘 = {字 if ':' in 字 else f'{字}:00' for _, _, 字 in 文們 if 字[:1].isdigit()}
        return {_無, '無', '一起', '0', '1', '2', '全', '頭有', '頭沒有', '尾有', '尾沒有', '路邊', '繞一圈', '12:00pm', '12:00am', *(k + 午 for k in 鐘 for 午 in ('', 'am', 'pm')), *(f'一起{k}{午}' for k in {*鐘, '12:00'} for 午 in ('', 'am', 'pm'))}

    def 入簿(self, 號, t, 參, 簿):
        return

    def 沒算到(self, f, 要, 看):
        return None

    def _第一個幾點(self, 看) -> set:
        出 = set()
        for g in (看.換(f, 看.帳.填) for f in 看.帳.事實 if f[0] == '事刻' and 'x' not in map(str, f)):
            字 = {*(看.叫(g[3]) if g[3] in 看.提過 else str(g[3])).lower().split()}
            if g[5] not in ('起', '刻') or g[3] == '外' or 字 & {w for w in 第幾字 if w and w != 'first'} or any((w[:1].isdigit() for w in 字)):
                continue
            數, 午 = (str(g[6]), str(看.叫(g[7]) if g[7] in 看.提過 else g[7]).strip('"').replace('.', '').lower())
            出.add(f"{(數 if ':' in 數 else 數 + ':00')}{(午 if 午 in ('am', 'pm') else '')}")
        return 出

    def _一路幾個(self, 那, 步, 看) -> tuple:
        長們 = {F(str(g[6])) * self._倍長(str(g[5]), 看) for g in (看.換(f, 看.帳.填) for f in 看.帳.事實 if f[0] == '尺寸' and 'x' not in map(str, f)) if g[4] == ('周長' if 那[9] == '繞一圈' else '長')}
        if not 長們 and 那[9] == '繞一圈':
            import 事實_尺寸
            塊們 = {g[3]: str(g[5]) for g in (看.換(f, 看.帳.填) for f in 看.帳.事實 if f[0] == '尺寸' and 'x' not in map(str, f)) if g[4] in ('長', '寬', '邊')}
            長們 = {事實_尺寸.一格多大(號, '周長', 單, 看) * self._倍長(單, 看) for 號, 單 in 塊們.items()} if len(塊們) == 1 else 長們
        if len(長們) != 1 or 0 in 長們:
            return (None, '一路（一圈）有多長，沒說')
        段 = 長們.pop() / 步
        if 那[9] == '路邊':
            return (None, 題目沒說('兩頭有沒有，沒說'))
        if 段.denominator != 1:
            return (None, 題目沒說('這樣隔，走不完剛好一路'))
        return (str(段 if 那[9] == '繞一圈' else 段 - 1 + (那[8] == '頭有') + (那[9] == '尾有')), '')

    def _倍長(self, 單, 看):
        from 概念.行成事實_隔 import 量什麼
        return 量什麼((看.叫(單) if 單 in 看.提過 else 單).strip('"').lower())[1]

    def _別句說幾個(self, 誰, 看) -> str:
        import 尺寸句 as 法
        from 基本.查 import 字的用處
        頭 = lambda x: 法.單位單數((看.叫(x) if x in 看.提過 else str(x)).lower().split()[-1])
        數們 = set()
        for g in (看.換(f, 看.帳.填) for f in 看.帳.事實 if f[0] in ('量', '移轉', '做量') and 'x' not in map(str, f)):
            格 = [x for x in g[3:] if isinstance(x, str) and x in 看.提過]
            if 頭(誰) not in {頭(x) for x in 格} and (not (g[0] == '做量' and 法.單位單數(str(g[4]).lower()) == 頭(誰))):
                continue
            旁 = [x for x in 格 if 頭(x) != 頭(誰) and 看.提過[x].類 != '人']
            if g[0] != '做量' and any(('排成一排' not in 字的用處(頭(x)) for x in 旁)):
                return _無
            數們 |= {str(x) for x in g[5:] if str(x).isdigit()}
        return 數們.pop() if len(數們) == 1 else _無

    def 找(self, 要, 事們, 看):
        from 概念.行成事實_隔 import 量什麼
        全 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '隔' and 'x' not in map(str, g)]
        叫 = lambda x: (看.叫(x) if x in 看.提過 else str(x)).lower()
        列 = [g for g in 全 if g[6] != _無]
        倍 = lambda g: 量什麼(叫(g[5]).split()[-1])[1]
        起們 = {str(g[8]) for g in 全 if ':' in str(g[8]) and (not str(g[8]).startswith('一起'))} | self._第一個幾點(看)
        一起的 = [str(g[8]).removeprefix('一起') for g in 全 if str(g[8]).startswith('一起')]
        誰, 每隔, 幾個, 起, 迄 = (要[3], 要[6], 要[7], 要[8], 要[9])
        說了, 起 = (str(起).startswith('現在'), str(起).removeprefix('現在'))
        if 起.startswith('一起'):
            if len(列) < 2:
                return (None, '只有一種隔多久，不知道跟誰一起')
            if not 一起的 and (not 說了):
                return (None, 題目沒說('現在是不是一起，沒說'))
            步 = F(1)
            for k, g in enumerate(列):
                步 = F(str(g[6])) * 倍(g) if not k else 公倍(步, F(str(g[6])) * 倍(g))
        else:
            中 = [g for g in 列 if g[3] == 誰] or 列
            第 = [第幾字.index(w) for w in 叫(誰).split() if w in 第幾字]
            if len(中) > 1 and len(第) == 1:
                中 = 中[第[0] - 1:第[0]]
            if len(中) != 1:
                return (None, '說的是哪一種隔多久，分不清' if len(中) > 1 else '隔多久沒說')
            步, 說幾個 = (F(str(中[0][6])) * 倍(中[0]), 中[0][7])
            幾個 = (說幾個 if 說幾個 != _無 else self._別句說幾個(中[0][3], 看)) if 幾個 == '全' else 幾個
        if 每隔 == 'x':
            return (str(步 / 倍(要)), '')
        if 迄 == 'x':
            if not str(幾個).isdigit() or int(幾個) < 1:
                return (None, '一共有幾個，沒說')
            遠 = (int(幾個) - 1) * 步
            if ':' in str(起) and {起} != 起們:
                return (None, '問的那一刻，不是第一個的時候')
            if 要[5] != '無':
                return (str(遠 / 倍(要)), '')
            if len(起們) != 1 or 幾分(next(iter(起們))) is None:
                return (None, '第一個在幾點，沒說')
            頭 = 起們.pop()
            from 事實_時間點 import 照鐘面答
            式 = f'{幾分(頭)} + {遠 / 60}'
            return 照鐘面答(式, 幾分(頭) + 遠 / 60, 頭[-2:] in ('am', 'pm'), 看)
        if 幾個 == 'x' and 迄 == _無 and (起 == _無) and (':' in str(中[0][8])) and (':' in str(中[0][9])):
            長 = (幾分(中[0][9]) - 幾分(中[0][8])) * 60
            return (str(長 // 步 + 1), '') if 長 > 0 else (None, 題目沒說('到幾點，是同一天還是隔天，沒說'))
        if 幾個 == 'x' and 迄 == _無 and (起 == _無) and (中[0][9] in ('尾有', '尾沒有', '路邊', '繞一圈')):
            return self._一路幾個(中[0], 步, 看)
        if 幾個 == 'x' and ':' in str(迄):
            if 起 != '一起不算' or len(一起的) != 1 or (not 一起的[0]):
                return (None, 題目沒說('從幾點開始數，沒說'))
            長 = (幾分(迄) - 幾分(一起的[0])) * 60
            return (str(長 // 步), '') if 長 > 0 else (None, 題目沒說('到幾點，是同一天還是隔天，沒說'))
        if 幾個 == 'x':
            長 = F(str(迄)) * 倍(要) if 要[5] != '無' else None
            if 長 is None or 長 <= 0:
                return (None, '從哪裡到哪裡，沒讀懂')
            幾, 餘 = divmod(長, 步)
            if 起 in ('不算', '一起不算'):
                return (str(幾), '')
            return (None, 題目沒說('兩頭那一個算不算，沒說'))
        return (None, '問的是哪一格，還不會')
