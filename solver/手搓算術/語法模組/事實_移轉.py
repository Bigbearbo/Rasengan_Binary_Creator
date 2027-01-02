# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 事實_容量
import 事實_比較
import 換成問的單位
import 大類小類
import 是誰的
import 移轉字
import 詞形
import 螺旋語 as 語
from 事實種類 import 一人一筆, 一起平分, 一種, 分不清, 分著有, 動手的, 性質, 是性質, 沒做過, 登記, 題目沒說, 拿
from 基本.查 import 動作是, 動作類, 字的用處, 用處的字
from 常識.兩半 import 另一半
from 讀者寫行 import 字表
_收到 = 動作是('收到', 還有=('get',))

def _賺的裡面存起來(f, 要, 看):
    if f[3] != '外' or 看.動詞(f) != 'save' or (not ('剩下' in 看.問法 or 動作類(看.動詞(要)) == 動作類('spend'))):
        return f
    前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '移轉' and g[3] == '外' and (g[4:6] == f[4:6]) and (看.動詞(g) != 'save') and (int(g[2][1:]) < int(f[2][1:]))]
    return [*f[:3], f[4], '外', *f[5:]] if 前 else f

def _一起過手(f, 看) -> list:
    出去 = '+' in f[3]
    出 = []
    for i, 誰 in enumerate(f[3 if 出去 else 4].split('+'), 1):
        子號 = f'{f[1]}.{i}'
        未知 = 'k' + str(int.from_bytes(子號.encode('utf-8'), 'big'))
        出.append([f[0], 子號, f[2], *((誰, f[4]) if 出去 else (f[3], 誰)), f[5], 未知])
    出.append(['加總', f'{f[1]}.0', f[2], f[6], ['部', *(g[6] for g in 出)]])
    for g in 出:
        看.抄來源(f, g, 看.角色(f))
    return 出

def 合問缺日(要, 事們, 看):
    from 事實種類 import 缺指定日
    if not (問天 := 看.哪天(要)):
        return None
    來, 去, 物 = 要[3:6]
    if 要[0] == '做量':
        if '+' not in 來:
            return None
        格 = 3
        同類 = [f for f in 事們 if f[0] == '做量' and f[4:6] == 要[4:6]]
    else:
        if ('+' in 來) == ('+' in 去) or '外' not in (來, 去):
            return None
        格 = 3 if '+' in 來 else 4
        同類 = [f for f in 事們 if f[0] == '移轉' and _同一種動作(f, 要, 看) and 看.算是(物, f[5])]
    群 = 要[格]
    人們 = 群.split('+')
    同事 = [f for f in 同類 if f[格] in [群, *人們]]
    if any((f[格] == 群 for f in 同事)):
        return None
    _, 缺 = 缺指定日(問天, [[f for f in 同事 if f[格] == 人] for 人 in 人們], 看)
    if 缺:
        return 題目沒說(f'{看.叫(人們[缺[0]])} 的 {看.叫(物)} 缺少指定時段的量')
    return None

def _同一種動作(f, 要, 看) -> bool:
    甲, 乙 = (看.動詞(f), 看.動詞(要))
    if any((格 == '也叫' and 看.原形(字) == 乙 for 格, _, 字 in 看.文們(f))):
        return True
    送 = 動作是('送人')
    if 甲 != 乙 and f[3] == '外':
        import 七格
        from 概念.動作 import 會做出東西
        物 = 看.叫(f[5]).lower().split('·')[0] if f[5] in 看.提過 else ''
        if 七格.也算做出(乙, 甲, 物):
            return True
        if 會做出東西(甲) and 會做出東西(乙) and 七格.也算(乙, 甲):
            return True
    付 = 動作是('付錢')
    if f[4] == '外' and 甲 in 付 and (乙 in 付) and (getattr(看.提過.get(f[5]), '類', '') == '錢'):
        return True
    if f[3] != '外' and '抽走' in 字的用處(乙) and (動作類(甲) == '拿到' and getattr(看.提過.get(f[3]), '類', '') == '容器' or (要[3] == f[3] and 要[4] == '外' and (動作類(甲) in ('拿到', '移動', '交出去', '用掉')) and (f[3] in 看.提過) and (看.提過[f[3]].類 not in ('人', '一群人', '動物', '組織')))):
        return True
    if 甲 != 乙 and f[3] == '外' != f[4] and (要[3] == '外') and (乙 != 'borrow') and (__import__('文法部件').動型(甲, True)[0] == '交出去') and (__import__('文法部件').動型(乙)[0] == '拿到'):
        return True
    return 甲 == 乙 or (甲 in 送 and (乙 in 送 or (乙 in _收到 and f[3] != '外'))) or (乙 == 'get' and f[4] != '外') or (甲 == 'sell' and 乙 == 'buy' and ('外' not in f[3:5]))

def _問的(看):
    return next((看.換(f, 看.帳.填) for f in 看.帳.事實 if {'x', '-x'} & {str(x) for x in f}), None)

def 問的(看):
    return _問的(看)

def _每個人還是一共(f, 看):
    帳 = 看.帳
    if f[4] != '外' or f[3] not in 帳.提過 or (not 帳.提過[f[3]].多) or (帳.提過[f[3]].類 != '人') or (f[5] not in 帳.提過) or (帳.提過[f[5]].類 != '錢') or (not str(f[6]).isdigit()):
        return None
    群 = [int(g[5]) for g in (看.換(g, 帳.填) for g in 帳.事實) if g[0] == '量' and g[4] in 帳.提過 and (帳.提過[g[4]].類 == '人') and str(g[5]).isdigit()]
    if len(群) != 1 or 群[0] <= int(f[6]) or any((格 in ('共', '每個') or (格 == '依' and {*字.lower().split()} & {*用處的字('合起來'), *用處的字('全部')}) for 格, _, 字 in 看.文們(f))):
        return None
    return 題目沒說(f'{看.叫(f[3])} 付的 {f[6]} 是每個人 {f[6]}，還是一共 {f[6]}，沒說')

def _用過還在(物, 看) -> bool:
    return 物 in 看.提過 and 移轉字.用過還在(看.叫(物), [x.字 for x in 看.提過.values()])

def _加進裝著的那裡(f, 看):
    帳 = 看.帳
    if f[4] not in 帳.提過 or 帳.提過[f[4]].類 != '容器' or f[3] not in 帳.提過 or (看.動詞(f) not in 移轉字.字['放進去']):
        return f
    有 = [g for g in (看.換(g, 帳.填) for g in 帳.事實) if g[0] == '量' and g[3] == f[3] and (g[1] != f[1]) and _同物(帳, f[5], g[4]) and ('x' not in g)]
    那句 = {號: {x.號 for x in 們} for 號, 們 in 帳.提到們}
    return [*f[:3], '外', f[3], *f[5:]] if len(有) == 1 and f[4] in 那句.get(int(有[0][1][1:].split('.')[0]), ()) else f

def _到那時(f, 看) -> bool:
    return any((格 == '依' and 字.lower() == 'had' for 格, _, 字 in 看.文們(f)))

def _扣掉前面算過的(f, 看):
    同 = lambda g: [*看.換(g, 看.帳.填)[3:6], 看.動詞(g)]
    前 = [g for g in 看.帳.事實 if g[0] == f[0] and g[1] != f[1] and 是誰的.講在前面(g, f, 看) and _到那時(g, 看) and (同(g) == 同(f))]
    if not 前:
        return f
    if not (str(f[6]).isdigit() and str(前[-1][6]).isdigit() and (int(f[6]) >= int(前[-1][6]))):
        raise 分不清(f'{f[6]} 有沒有把前面的 {前[-1][6]} 算進去，沒說')
    return [*f[:6], str(int(f[6]) - int(前[-1][6])), *f[7:]]

def _退多少(f, 看) -> list:
    價們 = [g for g in (看.換(x, 看.帳.填) for x in 看.帳.事實) if g[0] == '率' and g[4] == f[5] and (g[5] in 看.提過) and (看.提過[g[5]].類 == '錢')]
    數 = lambda x: re.fullmatch('[\\d.]+(?:/\\d+)?', str(x))
    單, 句 = ({(g[5], F(str(g[6]))) for g in 價們 if 數(g[6])}, lambda g: g[1].split('.')[0])
    單 |= {(g[5], F(str(g[3])) / F(str(m[6]))) for g in 價們 if 數(g[3]) and (not 數(g[6])) for m in 看.帳.事實 if m[0] == '移轉' and 句(m) == 句(g) and (看.動詞(m) == 'buy') and (m[5] == f[5]) and 數(m[6])}
    if '退錢' not in 看.角色(f):
        if not any((看.提過[d.號].字.lower().split()[-1] == 'refund' for n, 們 in 看.帳.提到們 if f'S{n}' == 句(f) for d in 們 if d.號 in 看.提過)):
            return []
        單 = set()
    if len(單) != 1 or not 數(f[6]):
        if (問 := _問的(看)) and any((o in 看.提過 and 看.提過[o].類 == '錢' for _, o in 看.帳格(問))):
            raise 分不清('退回來多少錢，還不會算')
        return []
    (錢, 一個), = 單
    出 = ['移轉', f'{f[1]}退', f[2], '外', f[3], 錢, str(F(str(f[6])) * 一個)]
    看.抄來源(f, 出, '折')
    看.抄來源(f, f, f'{看.動詞(f)}·退過')
    return 出

def _折沒用到(f, 看) -> bool:
    return 看.動詞(f) == '折' and (f[5] not in 看.提過 or 看.提過[f[5]].類 == '錢') and (not any((g[1] != f[1] and (g[0] in ('率', '找錢') or (g[0] == '移轉' and g[4] == '外' and (看.動詞(g) in 動作是('付錢')))) for g in 看.帳.事實)))

def _說的那一份(f, 看):
    if f[5] not in 看.提過 or ' ' not in (名 := 看.叫(f[5]).lower()):
        return None
    樣, _, 東西 = 名.rpartition(' ')
    return next((g for g in 看.帳.事實 if g[0] == '份' and (str(g[5]).lower() == 樣 or 樣 in 另一半(str(g[5]).strip('"'))) and {*看.帳.可能是(g[3])} & {*看.帳.可能是(f[3])} and (東西 == 'ones' or ((群 := 看.帳.填.get(g[4], g[4])) in 看.提過 and 看.叫(群).lower().split()[-1] == 東西))), None)

def _裡面的一種(f, 看) -> bool:
    if f[5] not in 看.提過 or ' ' not in (名 := 看.叫(f[5]).lower()) or (not 看.提過[f[5]].多):
        return False
    東西 = 名.rpartition(' ')[2]
    有的 = {看.叫(o).lower() for g in 看.帳.事實 if g[1] != f[1] for p, o in 看.帳格(看.換(g, 看.帳.填)) if o in 看.提過 and {p} & {*看.帳.可能是(f[3])}}
    return 東西 in 有的 and 名 not in 有的

def _ones是哪種(f, 看) -> str:
    if (份 := _說的那一份(f, 看)):
        return 看.帳.填.get(份[4], 份[4])
    樣 = 看.叫(f[5]).lower().rpartition(' ')[0]
    們 = [x.號 for x in 看.提過.values() if x.字.lower().startswith(樣 + ' ') and (not x.字.lower().endswith(' ones'))]
    if len(們) != 1:
        raise 分不清(f'{看.叫(f[5])} 是哪一種東西，沒說')
    return 們[0]

def _兩頭叫法不同(f, 人, 物, 有的, 看) -> list:
    if (另 := (f[3] if 人 == f[4] else f[4])) == '外' or (另, f[5]) not in 有的:
        return [[*f[:5], 物, *f[6:]]]
    出, 進 = (f[5], 物) if 人 == f[4] else (物, f[5])
    另筆 = [f[0], f'{f[1]}.1', f[2], '外', f[4], 進, *f[6:]]
    看.抄來源(f, 另筆, 看.角色(f))
    return [[*f[:4], '外', 出, *f[6:]], 另筆]

def _也是問的那種(f, 看) -> str:
    帳, 填 = (看.帳, 看.帳.填)
    f = 看.換(f, 填)
    前 = [看.換(g, 填) for g in 帳.事實 if g[1] != f[1] and g[0] != '做' and 是誰的.講在前面(g, f, 看)]
    if f[5] not in 帳.提過 or not (要 := _問的(看)):
        return ''
    if not any((人 in f[3:5] and 物 in 帳.提過 and (物 != f[5]) and (是誰的.小類(看.叫(f[5]), 看.叫(物)) or 是誰的.算在裡面(f[5], 物, 帳.提過)) and any((g[0] == '量' and g[3:5] == [人, 物] for g in 前)) for 人, 物 in 看.帳格(看.換(要, 填)))):
        return ''
    動 = [g for g in 前 if (f[3], f[5]) in 看.帳格(g)]
    if len(動) == 1 and str(動[0][6 if 動[0][0] == '移轉' else 5]).isdigit() and (動[0][0] in ('移轉', '量')) and (動[0][0] == '量' or 動[0][4] == f[3]):
        return str(動[0][6 if 動[0][0] == '移轉' else 5])
    raise 分不清(f'{看.叫(f[5])} 也是問的那一種，搬了幾個，沒說清楚')

def _是其餘(字: str) -> bool:
    return bool({*字.lower().split()} & 用處的字('其餘'))

def 挑剩的(f: list, 看):
    if not any((格 in ('物', '依') and _是其餘(字) for 格, _, 字 in 看.文們(f))):
        return None
    前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('份', '移轉', '取分') and _同物(看.帳, f[4], g[4] if g[0] == '份' else g[5]) and 是誰的.講在前面(g, f, 看)]
    份們 = [g for i, g in enumerate(前) if g[0] == '份' and g[6] != '其餘' and all((h[0] == '份' for h in 前[i:]))]
    if not 份們:
        return None
    if len(份們) > 1 or not re.fullmatch('\\d+(/\\d+)?', str(份們[0][6])):
        raise 分不清('其餘是哪幾個以外的，不只一種')
    值 = F(份們[0][6])
    return f'倍 {1 - 值}' if 值 < 1 else str(值)

def _同物(帳, 甲, 乙) -> bool:
    return 甲 not in 帳.提過 or any((h == 甲 or (h in 帳.提過 and 是誰的.小類(帳.提過[h].字, 帳.提過[甲].字)) for h in 帳.可能是(乙)))

def 是裝著的那種(物, 量的, 帳) -> bool:
    return 物 in 帳.提過 and 量的 in 帳.提過 and (帳.提過[量的].字.partition(' of ')[2] == 帳.提過[物].字)

def _說不準是那種(物, 大, 看) -> bool:
    if not {物, 大} <= {*看.提過} or 看.提過[物].類 in ('錢', '時間', '單位'):
        return False
    if any((g[0] == '率' and g[4] == 物 and str(g[6]).isdigit() for g in 看.帳.事實)):
        return False
    from 常識 import 集合
    return 是誰的.說不準在不在裡面(物, 大, 看.提過) or (集合.總稱(看.叫(大)) == 'thing' and 集合.總稱怎麼說(看.叫(物), 看.叫(大)) is not True)

def _做的那天(f, 看) -> set:
    流 = next((g for g in 看.帳.事實 if g[0] == '做流' and f[1] == f'{g[1]}.流'), None)
    誰 = lambda g: 看.帳.填.get(g[3], g[3])
    天們 = [frozenset(看.哪天(g)) for g in 看.帳.事實 if 流 and g[0] == '做量' and (誰(g) == 誰(流)) and ('x' not in map(str, g))]
    return set(天們[0]) if len(set(天們)) == 1 else set()

def _付給那家店(f, 看) -> str:
    if f[4] != '外' or f[5] not in 看.提過 or 看.提過[f[5]].類 != '錢' or (看.動詞(f) not in __import__('事實_變價').動作是('付錢')):
        return ''
    在 = 看.在哪(f)
    店們 = {g[3] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[1] != f[1] and ('x' not in g) and (g[4] in 看.提過) and (看.提過[g[4]].類 == '錢') and (g[3] in 看.提過) and (g[3] != f[3]) and (看.提過[g[3]].類 != '人') and (看.叫(g[3]).lower() in 在)}
    return 店們.pop() if len(店們) == 1 else ''

def _沒說樣子(f, 要, 看) -> bool:
    from 事實_加總 import 只差樣子
    換 = lambda x: 看.帳.填.get(x, x) if isinstance(x, str) else x
    人們, 物 = (str(換(要[4])).split('+') if 要[0] == '移轉' else [], 換(要[5]) if 要[0] == '移轉' else '')
    if not 人們 or 要[3] != '外' or f[0] != '移轉' or (f[3] != '外') or (換(f[4]) not in 人們) or (not {物, 換(f[5])} <= {*看.提過}):
        return False
    if not 只差樣子(看.叫(物), 看.叫(換(f[5]))) or 看.動詞(f) != 看.動詞(要):
        return False
    return any((g[0] == '移轉' and g[1] != 要[1] and (g[3] == '外') and (換(g[4]) in 人們) and (換(g[5]) == 物) and (看.動詞(g) == 看.動詞(要)) for g in 看.帳.事實))

def _分的就是這種(g, 物, 看) -> bool:
    if g[0] != '份' or 物 not in 看.提過:
        return False
    樣 = str(g[5]).strip('"').lower().split()
    return not 樣 or not 樣[0].isalpha() or 樣[0] in 看.叫(物).lower().split()

@登記
class 移轉(一種):
    名, 是事件, 搬東西, 重播欄 = ('移轉', True, True, ('給方', '收方', '物品', '值'))
    從誰到誰 = True
    可以只算一段 = True

    def 帳格(self, 參):
        return [(x, 參[2]) for x in 參[:2] if x != '外']

    def 少掉(self, 參):
        return [(參[0], 參[2])] if 參[0] != '外' else []

    @staticmethod
    def _別人動過同一堆(f, 看) -> list:
        return 移轉._說過的那一堆(f, 看)[1]

    @staticmethod
    def _說過的那一堆(f, 看) -> tuple:
        換 = lambda x: 看.帳.填.get(x, x)
        前 = [g for g in 看.帳.事實 if g[1] != f[1] and g[0] not in ('做', '早於') and (int(g[2][1:]) < int(f[2][1:]))]
        堆 = {(換(g[3]), 換(g[4])) for g in 前 if g[0] == '量'}
        付過 = lambda g: any((h[0] == '移轉' and (換(h[3]), 換(h[5])) == (換(g[4]), 換(g[5])) for h in 前))
        做 = [g for g in 前 if not 堆 and g[0] == '移轉' and (g[3] == '外') and (動作類(看.動詞(g)) in ('做出', '用錢換進來') or 付過(g))]
        堆 = 堆 or {(換(g[4]), 換(g[5])) for g in 做}
        動 = [g for g in 前 if g[0] in ('移轉', '取分') and g not in 做]
        人 = 換(f[4]) if str(f[3]).startswith('空') and 換(f[3]) not in 看.帳.提過 or 換(f[3]) in (x[0] for x in 堆) else 換(f[3])
        同 = lambda o, 物: o in 看.帳.提過 and 物 in 看.帳.提過 and (o == 物 or 看.叫(物).lower().endswith(' of ' + 看.叫(o).lower()))
        if 動 and len(堆) > 1:
            堆 = {(p, o) for p, o in 堆 if any((同(換(g[5]), o) for g in 動)) or o not in 看.帳.提過 or 看.帳.提過[o].類 != '人'}
        if len(堆) != 1 or not 動 or len([g for g in 前 if g[0] == '量' and (換(g[3]), 換(g[4])) in 堆] or 做) != 1 or (len(前) != len(動) + sum((g[0] == '量' or (g[0] == '比做量' and 動作類(看.原形(g[4])) == '拿到') for g in 前)) + len(做)) or (人 not in 看.帳.提過):
            return ('', [])
        主, 物 = next(iter(堆))
        收 = 人 != 換(f[3])
        自己沒有 = lambda g: 主 == '那裡' and 換(g[3]) in 看.帳.提過 and (g[4] == '外') and (not any((h[0] in ('移轉', '取分') and 換(h[4]) == 換(g[3]) for h in 前)))
        從堆裡 = lambda g: 換(g[3]) == 主 or 自己沒有(g) or (g[3] == '外' != g[4] and 換(g[4]) != 主)
        自己用 = 收 and any((g[4] == '外' and 換(g[3]) == 主 and 看.帳.提過.get(主) and (看.帳.提過[主].類 == '人') for g in 動)) and any((g[0] == '取分' for g in 動))
        return (主, 動) if 主 != 人 and (not 自己用) and all((人 not in (換(g[3]), 換(g[4])) and 同(換(g[5]), 物) and (not 收 or 從堆裡(g)) for g in 動)) else ('', [])

    def _其餘從哪堆(self, f, 看) -> str:
        if not any((d['代號'] == f[3] and (not d['原字']) for d in 看.空們)) or not any((d['代號'] == f[6] and _是其餘(d['原字'].rpartition('@')[0].lower()) for d in 看.空們)):
            return ''
        return self._說過的那一堆(f, 看)[0]

    def 後面說其餘(self, f, 看) -> str:
        if f[3] != '外' or 看.問:
            return ''
        填 = 看.帳.填
        後 = [g for g in 看.帳.事實 if g[0] == self.名 and int(g[2][1:]) > int(f[2][1:]) and str(g[3]).startswith('空') and (填.get(g[6]) == '全部') and (g[4] != '外')]
        return 填.get(後[0][3], '') if len(後) == 1 and any((g[1] == f[1] for g in self._別人動過同一堆(後[0], 看))) else ''

    def 補(self, 空, f, 看):
        字 = 空['原字'].rpartition('@')[0].lower()
        if 空['缺'] == '人' and 空['代號'] == f[3] and (堆 := self._其餘從哪堆(f, 看)):
            return (堆, '其餘就是從說過的那一堆拿的')
        if 空['缺'] in ('數', '東西') and _是其餘(字):
            if (留 := next((g for g in reversed(看.帳.事實) if g[0] == '量' and g[1] in 看.源們 and (看.角色(g) == '留著') and 是誰的.講在前面(g, f, 看) and {*看.帳.可能是(g[3])} & {*看.帳.可能是(f[3])}), None)):
                尾 = lambda o: 看.叫(看.帳.填.get(o, o)).lower().split()[-1]
                if any((o != 看.帳.填.get(留[4], 留[4]) and o in 看.帳.提過 and (尾(o) == 尾(留[4])) for g in 看.帳.事實 for p, o in 看.帳格(看.換(g, 看.帳.填)) if p in 看.帳.可能是(f[3]))):
                    return (None, 'the rest 是哪些以外的，沒說')
                return None if 空['缺'] == '數' else {空['代號']: [(看.帳.填.get(留[4], 留[4]), f'{留[1]} 留的那種東西')]}
            壞 = [g for g in 看.帳.事實 if g[0] == '份' and g[1] != f[1] and {*看.帳.可能是(g[3])} & {*看.帳.可能是(f[3])}]
            if len(壞) == 1 and 另一半((樣 := str(壞[0][5]).strip('"'))) and (not any((g[0] in ('移轉', '取分') and g[1] != f[1] for g in 看.帳.事實))):
                import 事實_份
                if 空['缺'] == '東西':
                    return {空['代號']: [(看.帳.填.get(壞[0][4], 壞[0][4]), f'{壞[0][1]} 說的那一群')]}
                if (幾 := 事實_份.一份幾個(壞[0], False, f, 看)):
                    return (幾, f'不是 {樣} 的那幾個')
            動過 = [g for g in 看.帳.事實 if g[0] in ('移轉', '取分') and g[1] != f[1] and {*看.帳.可能是(g[3])} & {*看.帳.可能是(f[3])}]
            if not 動過:
                import 事實_率
                率 = 拿(事實_率.率.名)
                動過 = [['率', *g[1:5], g[5]] for g in 看.帳.事實 if g[0] == '率' and g[1] in 看.源們 and (int(g[2][1:]) < int(f[2][1:])) and 看.角色(g).startswith('每一個') and 看.叫(看.帳.填.get(g[4], g[4])) and (人 := 率.做的人(g, 看)) and ({人} & {*看.帳.可能是(f[3])})]
            動過 = 動過 or [['裝載', *g[1:4], '裝', g[4]] for g in 看.帳.事實 if g[0] == '裝載' and g[1] in 看.源們 and (看.角色(g) == '全裝') and (int(g[2][1:]) <= int(f[2][1:])) and {*看.帳.可能是(g[3])} & {*看.帳.可能是(f[3])}]
            if f[4] == '外' and len(動過) == 1 and (動過[0][4] == '外') and (動過[0][0] == self.名) and (看.動詞(動過[0]) == 看.動詞(f)) and (not any((g[0] in ('量', self.名) and 看.帳.填.get(p, p) == 看.帳.填.get(f[3], f[3]) for g in 看.帳.事實 for p in [g[3] if g[0] == '量' else g[4]]))) and any((g[0] == '取分' and g[1] != f[1] and (int(動過[0][2][1:]) < int(g[2][1:]) < int(f[2][1:])) for g in 看.帳.事實)):
                return (None, 'the rest 是哪一堆剩的，還看不出來')
            if f[4] != '外' and any((d['代號'] == f[3] and (not d['原字']) for d in 看.空們)) and any((格 == '依' and _是其餘(w.lower()) for 格, _, w in 看.文們(f))):
                動過 = self._別人動過同一堆(f, 看)
                if not 動過:
                    return (None, 'the rest 是哪一堆剩的，還看不出來')
            動過 = 動過 or self._別人動過同一堆(f, 看)
            if not 動過 or any((g[0] == '份' for g in 看.帳.事實)):
                return (None, 'the rest 是哪些以外的，沒說')
            return ('全部', 'the rest：他剩下的全部') if 空['缺'] == '數' else {空['代號']: [(看.帳.填.get(動過[-1][5], 動過[-1][5]), f'{動過[-1][1]} 動的那種東西')]}
        if 空['缺'] == '數':
            if not 字 and any((d['代號'] == f[5] and d['原字'].split('@')[0].lower() in 字表()['指整批的字'] for d in 看.空們)):
                份 = next((g for g in reversed(看.帳.事實) if g[1] != f[1] and g[0] == '份'), None)
                if 份 and len({g[5].lower() for g in 看.帳.事實 if g[0] == '份' and g[1] != f[1] and (看.帳.填.get(g[4], g[4]) == 看.帳.填.get(份[4], 份[4]))}) > 1 and _同物(看.帳, f[5], 份[4]):
                    return (None, 'them 是哪一份，沒說')
                後 = [g for g in 看.帳.事實 if 份 and g[1] != f[1] and (g[0] == '移轉') and 是誰的.講在前面(份, g, 看) and 是誰的.講在前面(g, f, 看) and ({*看.帳.可能是(g[4])} & {*看.帳.可能是(f[3])}) and _同物(看.帳, f[5], g[5])]
                if len(後) == 1 and str(後[0][6]).isdigit():
                    return (後[0][6], f'{後[0][1]} 剛拿到的那幾個')
                if 後:
                    return (None, 'them 是哪幾個，沒說')
                if 份 and _同物(看.帳, f[5], 份[4]):
                    return (份[6], f'{份[1]} 說的那幾個') if str(份[6]).isdigit() else (None, 'them 是哪幾個，沒說')
                上 = next((g for g in reversed(看.帳.事實) if g[0] != '做' and 是誰的.講在前面(g, f, 看)), None)
                if 上 and 上[0] == '做量' and 是誰的.只是弄一弄(看.原形(上[4].split('·')[0]), 上[5]):
                    return (str(上[6]), f'{上[1]} 說的那幾個')
                if (剛 := 是誰的.剛拿到的(f, 看)) and len(剛[0]) == 1:
                    return (剛[0][0][1], 剛[1])
                前 = [g for g in 看.帳.事實 if g[1] != f[1] and g[0] in ('移轉', '取分')]
                if 前 and 前[-1][4] == '外' and _同物(看.帳, f[5], 前[-1][5]) and any((d['代號'] == f[3] and (not d['原字']) for d in 看.空們)):
                    掉 = 是誰的.從地上撿(f, 看)
                    return (掉, f'{前[-1][1]} 掉的那幾個') if 掉 and 掉.isdigit() else (None, 'them 是剛掉出去的那幾個，還是手上全部，沒說')
                return ('全部', '吃了 them：指整批，沒另外說幾個')
            if 字 == 'the' and (份 := _說的那一份(f, 看)):
                if re.fullmatch('\\d+/\\d+', str(份[6])) and len((全 := [g[5] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[3:5] == 看.換(份, 看.帳.填)[3:5] and str(g[5]).isdigit()])) == 1 and ((幾 := (F(份[6]) * int(全[0]))).denominator == 1):
                    份 = [*份[:6], str(幾), *份[7:]]
                if not str(份[6]).isdigit():
                    return (None, f'{看.叫(f[5])} 有幾個，還不會從其餘算回來')
                if any((g[0] in ('移轉', '取分') and g[1] != f[1] and (g[5] in 看.提過) and (看.叫(g[5]).lower().split()[0] == 份[5].lower()) for g in 看.帳.事實)):
                    return (None, f'{看.叫(f[5])} 前面動過了，剩幾個還不會算')
                import 事實_份
                幾 = 事實_份.一份幾個(份, str(份[5]).strip('"').lower() == 看.叫(f[5]).lower().rpartition(' ')[0], f, 看)
                同 = 幾 == str(份[6]) and str(份[5]).strip('"').lower() == 看.叫(f[5]).lower().rpartition(' ')[0]
                return (幾, f"{份[1]} {('說的那幾個' if 同 else '以外的那幾個')}") if 幾 else (None, 題目沒說(f'{看.叫(f[5])} 有幾個，沒說'))
            if 字 == 'the' and ' ' in 看.叫(f[5]):
                try:
                    物 = _ones是哪種(f, 看) if 看.叫(f[5]).endswith(' ones') else f[5]
                except 分不清 as e:
                    return (None, str(e))
                動過 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and g[0] not in ('源', '早於', '做') and (物 in g[3:])]
                if len(動過) == 1 and 動過[0][0] == self.名 and (動過[0][4] in 看.帳.可能是(f[3])) and str(動過[0][6]).isdigit():
                    return (動過[0][6], f'{動過[0][1]} 拿到的那幾個')
                if len(動過) > 1 and all((g[0] == self.名 for g in 動過)):
                    return (None, f'{看.叫(f[5])} 前面動過了，剩幾個還不會算')
            if 字 == 'the' and _裡面的一種(f, 看):
                return (None, f'{看.叫(f[5])} 有幾個，沒說')
            if 字 == 'the' and 看.動詞(f) in 動作是('買', '賣') and (not 看.叫(f[5]).endswith(' ones')) and any((格 == '物' and (詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()) == w.split()[-1].lower() for 格, _, w in 看.文們(f))):
                return ('1', 'the 就是講過的那一件')
            if (各 := __import__('概念.行成事實_各拿自己的', fromlist=['每人幾個']).每人幾個(f, 看)):
                return 各
            if 字 in 字表()['指整堆的字']:
                return ('全部', f'{字} 那一堆，沒說幾個：全部')
            名字 = any((格 == '物' and w.lower() == 字 and w[:1].isupper() for 格, _, w in 看.文們(f)))
            return ('1', f'{字} 就是一個') if 名字 or 字 in 字表()['當一個的字'] else None
        if 空['缺'] == '東西' and (not 字) and (看.角色(f) in 字表()['上下車的動作']):
            車 = {p for 格 in f[3:5] for p in 看.帳.可能是(格)}
            有 = {o: f'{g[1]} 說車上有' for g in 看.帳.事實 if g[1] != f[1] for 主, o in [*看.帳格(g), *事實_容量.當作有(g, 看)] if o in 看.帳.提過 and set(看.帳.可能是(主)) & 車 and (看.叫(o).lower().split()[-1] not in ('seat', 'chair', 'bench'))}
            return {空['代號']: list(有.items())} if 有 else None
        if 空['缺'] == '人' and 字 == 'it' and (它 := __import__('事實_一共').動手的(看.動詞(f), 看)):
            return (它, '剛說它做了這件事')
        if 空['缺'] == '人' and 空['代號'] == f[4] and 字 and (not 字.isascii()) and (len((那裡 := 是誰的.好幾個箱子放在(看.帳, f[1]))) == 1):
            return {f[4]: [(那裡[0], '前面那幾個裡面')], **({f[3]: [('外', '誰放的沒說')]} if any((d['代號'] == f[3] and (not d['原字']) for d in 看.空們)) else {})}
        if 空['缺'] != '人' or 字 or self._另一頭不明(空['代號'], f, 看):
            return None
        候 = self._另一頭(空['代號'], f, 看)
        if not 候 and (not (f[3] == '外' and re.search('\\b(?:in|into|inside) to\\b', 看.句))) and (處 := 事實_容量.坐著人的地方(f[5], 看)):
            return (處, '整題只有這裡坐著人，進出的就是這裡的')
        if not 候 and 空['代號'] == f[3] and (主 := __import__('概念.一堆裡的', fromlist=['x']).裝在誰那裡(看.換(f[5], 看.帳.填), 看)):
            return (主, '這樣東西裝在他的那幾個裡面')
        return {空['代號']: 候} if 候 else (None, '沒寫是誰的，表上也找不到')

    def _另一頭不明(self, 代, f, 看) -> bool:
        return '不明' in 看.帳.未定.get(f[4] if f[3] == 代 else f[3], ())

    def 挑(self, 空, f, 候, 看):
        if 空['缺'] == '人' and 空['代號'] == f[3] and any((d['代號'] in f[5:7] and _是其餘(d['原字'].rpartition('@')[0]) for d in 看.空們)):
            給過 = {p for g in 看.帳.事實 if g[0] in ('移轉', '取分') and g[1] != f[1] for p in 看.帳.可能是(g[3])}
            候 = [c for c in 候 if c[0] in 給過] or 候
        if 空['缺'] == '東西' and 空['原字']:
            from 基本.中文.斷 import 表
            if 空['原字'].rpartition('@')[0] in 表['一部分的量詞']['東西'].split():
                候 = [c for c in 候 if not c[0].startswith('度量')]
        if 空['缺'] == '東西' and (not 空['原字']) and (有價 := self._標了價的(f, 看)):
            return 有價
        if 空['缺'] == '東西' and 空['代號'] == f[5] and (not 空['原字']) and (len(候) > 1):
            數過 = {看.帳.填.get(o, o) for g in 看.帳.事實 if g[0] in ('量', '移轉') for o in [g[4] if g[0] == '量' else g[5]]}
            候 = [c for c in 候 if c[0] not in f[3:5] and (c[0] in 數過 or not any((g[0] == '量' and g[3] == c[0] for g in 看.帳.事實)))] or 候
        if 空['缺'] == '東西' and 空['代號'] == f[5] and (not 空['原字']) and (len(候) == 1):
            import 事實_量
            盒們 = 事實_量.裝什麼([看.換(g, 看.帳.填) for g in 看.帳.事實], 看)
            候 = [*候, *dict.fromkeys(((物, f'{看.叫(盒)} 裡面裝的') for 盒, 物 in 盒們 if 盒 == 候[0][0] and 物 in 看.提過))]
        return [] if 空['缺'] == '人' and (not 空['原字']) and self._另一頭不明(空['代號'], f, 看) else 候

    def _標了價的(self, f, 看) -> list:
        import 文法部件
        if 文法部件.動型(看.源們[f[1]][4])[0] not in ('用錢換進來', '用錢換出去'):
            return []
        是錢 = lambda o: o in 看.提過 and 看.提過[o].類 == '錢'
        import 數詞
        一組 = next((單[1].lower() for x in 看.源們[f[1]][5:] if isinstance(x, list) and x[:1] == ['文'] and x[1].startswith('值') and (單 := 數詞.單位的字(x[-1]))), '')
        return list(dict.fromkeys(((看.帳.填.get(g[4], g[4]), '前面標了價錢的那樣東西') for g in 看.帳.事實 if g[0] == '率' and g[1] != f[1] and 是錢(看.帳.填.get(g[5], g[5])) and (看.帳.填.get(g[4], g[4]) in 看.提過) and (not (一組 and 數詞.單位的字(看.叫(看.帳.填.get(g[4], g[4]))))))))

    def _說過有的(self, 物, 前, 帳) -> dict:
        import 換成問的單位
        字 = lambda o: 帳.提過[o].字 if o in 帳.提過 else ''
        通 = lambda o: _同物(帳, 物, o) or 是誰的.說過在裡面(物, o, 帳) or _同物(帳, o, 物) or (' of ' not in 字(物) and 換成問的單位.倍(字(物), 字(o).partition(' of ')[0]) is not None)
        return {p: f'{g[1]} 說有的那一堆' for g in 前 if g[0] in ('量', '裝載') and 通(g[4]) for p in 帳.可能是(g[3]) if p in 帳.提過}

    def _裝得下的桶(self, f, 看) -> set:
        單 = lambda o: 看.叫(o).lower().split(' of ')[0].rstrip('s')
        滿 = any((g[0] == '裝載' for g in 看.帳.事實))
        return {看.換(g[3], 看.帳.填) for g in 看.帳.事實 if 滿 and g[0] == '率' and (性質(g).get('上限') is not None) and (g[3] in 看.提過) and (g[5] in 看.提過) and (f[5] in 看.提過) and (看.提過[g[5]].類 == '單位') and (單(g[5]) == 單(f[5]))}

    def _被還回來(self, f, 前, 看) -> tuple:
        帳 = 看.帳
        if any((d['代號'] in f[3:5] and d['原字'] for d in 看.空們)) or not all((any((d['代號'] == p for d in 看.空們)) for p in f[3:5])):
            return ()
        過 = [看.換(g, 帳.填) for g in 前 if g[0] in (self.名, '取分') and _同物(帳, f[5], g[5])]
        if len({p for g in 過 for p in g[3:5] if p in 帳.提過 and 帳.提過[p].類 == '人'}) > 1:
            return ()
        if 過:
            給, 收 = 過[-1][3:5]
            給 = self._買自哪裡(f, 前, 看) or 給
            return (收, 給, f'{過[-1][1]} 過手的，還回去') if 給 != 收 and all((p == '外' or p in 帳.提過 for p in (給, 收))) else ()
        處 = self._有的地方(f, 前, 帳)
        return ('外', *處, '還到有這樣東西的地方') if len(處) == 1 else ()

    def _買自哪裡(self, f, 前, 看) -> str:
        過 = [看.換(g, 看.帳.填) for g in 前 if g[0] in (self.名, '取分') and _同物(看.帳, f[5], g[5])]
        處 = self._有的地方(f, 前, 看.帳)
        return 處[0] if len(處) == 1 and 過 and all((g[3] in ('外', *處) and g[4] in 看.帳.提過 and (看.帳.提過[g[4]].類 == '人') for g in 過)) else ''

    def _有的地方(self, f, 前, 帳) -> list:
        有 = list(dict.fromkeys((帳.填.get(g[3], g[3]) for g in 前 if g[0] == '量' and _同物(帳, f[5], g[4]))))
        return 有 if all((p in 帳.提過 and 帳.提過[p].類 != '人' for p in 有)) else []

    def _另一頭(self, 代, f, 看) -> list:
        帳, 來空 = (看.帳, f[3] == 代)
        自己, 前 = (set(帳.可能是(f[4] if 來空 else f[3])), [g for g in 帳.事實 if g[1] != f[1]])
        if 看.角色(f).split('·退')[0] in 字表()['還的動作']:
            if (兩頭 := self._被還回來(f, 前, 看)):
                return [(兩頭[0 if 來空 else 1], 兩頭[2])]
            if not 來空 and (店 := self._買自哪裡(f, 前, 看)):
                return [(店, '店裡賣出去的，還回店裡')]
            過手 = list({p: f'{g[1]} 過手的' for g in 前 if g[0] in (self.名, '取分') and _同物(帳, f[5], g[5]) for 對, q in [(g[4], g[3]) if 來空 else (g[3], g[4])] if set(帳.可能是(q)) & 自己 for p in 帳.可能是(對) if p in 帳.提過}.items())
            if not 過手 and 來空 and (自己 <= {d['代號'] for d in 看.空們 if not d['原字']}):
                return list({p: f'{g[1]} 拿走的' for g in 前 if g[0] in (self.名, '取分') and _同物(帳, f[5], g[5]) for p in 帳.可能是(g[4])}.items())
            到有名 = 來空 and f[4] in 帳.提過 and (帳.提過[f[4]].類 != '人') and (not any((f[4] in 看.帳格(g) for g in 前)))
            沒人有過 = not any((any((_同物(帳, f[5], o) for o in g[3:] if o in 帳.提過)) and {p for p in (g[3:4] if g[0] == '量' else g[3:5]) if p != '外'} - 自己 for g in (看.換(g, 帳.填) for g in 前) if g[0] in ('量', self.名, '取分')))
            if 過手 or (來空 and (not 到有名)):
                return 過手 or ([('外', '沒寫是誰還的，前面也沒有人有過')] if 沒人有過 and (not any((g[0] == '找錢' for g in 前))) and (not 自己 <= {d['代號'] for d in 看.空們 if not d['原字']}) else [])
            有 = not 到有名 and any((g[0] == '量' and set(帳.可能是(g[3])) & 自己 and (_同物(帳, f[5], g[4]) or _同物(帳, g[4], f[5])) or (g[0] == self.名 and set(帳.可能是(g[4])) & 自己 and (_同物(帳, f[5], g[5]) or _同物(帳, g[5], f[5]))) for g in 前))
            if not 到有名:
                if not 有 and len((處 := self._有的地方(f, 前, 帳))) == 1:
                    return [(*處, '還到有這樣東西的地方')]
                return [('外', '沒寫還給誰，算還出去')] if 有 or 沒人有過 else []
        if 來空 and 是誰的.從地上撿(f, 看):
            return [('外', '撿的是掉在地上的')]
        if any((g[0] == '量' and (帳.填.get(g[3], g[3]) in ('外', '那裡') or (來空 and g[3] in 帳.提過 and (帳.提過[g[3]].類 in ('容器', '物品', '地方')))) and _同物(帳, f[5], g[4]) for g in 前)):
            前 = [g for g in 前 if not 拿(g[0]).是事件]
        if not 來空 and (看.動詞(f) == 'add' or (f[3] == '外' and any((看.動詞(f) in 們 for 們 in 移轉字.字['送進來'].values())))) and (本來 := self._說過有的(f[5], 前, 帳)):
            return [(p, 因) for p, 因 in 本來.items() if p not in 自己]
        有 = {p: f'{g[1]} 有這樣東西' for g in 前 for 主, o in [*看.帳格(g), *事實_容量.當作有(g, 看)] if _同物(帳, f[5], o) or _同物(帳, o, f[5]) or 是誰的.算在裡面(f[5], o, 帳.提過) or 是誰的.說過在裡面(f[5], o, 帳) or ('/' in str(f[6]) and 是裝著的那種(f[5], o, 帳)) for p in 帳.可能是(主) if p in 帳.提過}
        在們 = [d for d in 語.取欄(帳.行們, '歸') if d['代號'] == f[1] and d['哪種'] == '在哪'] if 來空 else []
        這句 = next((x for x in 帳.行們 if x.startswith(f"句｜{f[1][1:].split('.')[0]}｜")), '')
        是那裡 = lambda p: any((看.叫(p).lower() == d['值'].lower() or re.search(f"(?:｜|、){p}=[^、]*@{re.escape(d['依據'].rpartition('@')[2])}(?:、|$)", 這句) for d in 在們))
        if len((處 := [p for p in 有 if p not in 自己 and 是那裡(p)])) == 1:
            return [(處[0], '寫明是那裡的那些')]
        if 來空 and 自己 & {*有}:
            return [('外', '收的人自己也有，沒說是誰給的')]
        有 = {p: 因 for p, 因 in 有.items() if p not in 自己}
        if not 有 and 來空:
            有 = {p: f'{g[1]} 有其中一種' for g in 前 for 主, o in 看.帳格(g) if 是誰的.算在裡面(o, f[5], 帳.提過) for p in 帳.可能是(主) if p in 帳.提過 and p not in 自己}
        if not 有 and (not 來空) and (自己 == {'外'}):
            處們 = {p: f'{g[1]} 有其中一種' for g in 前 if g[0] == '量' for 主, o in 看.帳格(g) if 是誰的.算在裡面(o, f[5], 帳.提過) for p in 帳.可能是(主) if p in 帳.提過 and 帳.提過[p].類 != '人'}
            有 = 處們 if len(處們) == 1 else {}
        if not 有 and 自己 == {'外'}:
            from 常識 import 在那裡的身分
            有 = 處們 if len((處們 := 在那裡的身分.誰的地方(f[5], 前, 帳))) == 1 else {}
        if not 有 and (來空 or (自己 == {'外'} and f[5] in 帳.提過 and (帳.提過[f[5]].類 != '人'))):
            第幾句 = lambda g: int(re.match('\\D*(\\d+)', g[1])[1])
            箱們 = {帳.填.get(g[4], g[4]) for g in 前 if g[0] == '率' and _同物(帳, f[5], g[5])}
            while (外層 := ({帳.填.get(g[4], g[4]) for g in 前 if g[0] == '率' and any((_同物(帳, x, g[5]) for x in 箱們))} - 箱們)):
                箱們 |= 外層
            名們 = {看.叫(h).lower() for h in 箱們 if h in 帳.提過}
            是箱 = lambda o: 帳.填.get(o, o) in 箱們 or (o in 帳.提過 and 看.叫(o).lower().split(' of ')[0] in 名們)
            主們 = {p: f'{g[1]} 有裝這個的' for g in 前 if 第幾句(g) < 第幾句(f) for 主, o in 看.帳格(g) if 是箱(o) for p in 帳.可能是(主) if p in 帳.提過 and p not in 自己}
            有 = 主們 if 帳.填.get(f[4], f[4]) not in 箱們 else {}
        if not 有 and 來空:
            裡面 = {帳.填.get(g[5], g[5]) for g in 前 if g[0] == '率' and _同物(帳, f[5], g[4])}
            主們 = {p: f'{g[1]} 有裡面的東西' for g in 前 if g[0] == '量' and 帳.填.get(g[4], g[4]) in 裡面 for p in 帳.可能是(g[3]) if p in 帳.提過 and p not in 自己}
            有 = 主們 if len(主們) == 1 else {}
        if not 有 and 看.角色(f) in 字表()['上下車的動作']:
            有 = {x.號: '前面提過的車' for x in 帳.提過.values() if x.類 != '人' and (not x.多) and (x.號 != f[5])}
            import 文法部件
            if len(有) > 1:
                有 = {p: 因 for p, 因 in 有.items() if '車' in 文法部件.型別(看.叫(p).split()[-1].lower())} or 有
        if not 有 and 來空 and (len((桶 := (self._裝得下的桶(f, 看) - 自己))) == 1):
            return [(*桶, '裝著水的那個')]
        if not 有 and 自己 == {'外'}:
            有主 = any((p in 帳.提過 and p != '那裡' for g in 前 for 主, _ in 看.帳格(g) for p in 帳.可能是(主)))
            return [] if 有主 else [('那裡', '整題沒說是誰的，記在那裡')]
        return list(有.items()) or [('外', '前面沒有人有這樣東西')]

    def _從那處弄出來(self, f, 看) -> list | None:
        帳, 要 = (看.帳, _問的(看))
        人的 = lambda p: p in 帳.提過 and 帳.提過[p].類 == '人'
        問的處 = {p for p, _ in 看.帳格(要)} if 要 else set()
        倒去別處 = f[4] in 帳.提過 and (not 人的(f[4])) and (f[4] not in 問的處) and __import__('事實_一瓶平分')._單和質(f[5], 看)[0]
        if not 要 or (f[4] != '外' and (not 倒去別處)) or (not 人的(f[3]) and (not (f[3] == '外' and 倒去別處))) or (動作類(看.動詞(f)) not in ('用掉', '放', '移動', '做', '拿到')) or (看.動詞(f) in ('lose', 'break', 'make')):
            return None
        問處 = {p for p, _ in 看.帳格(要) if p in 帳.提過 and (not 人的(p))}
        幾時 = lambda g: int(g[2][1:]) if re.fullmatch('t\\d+', str(g[2])) else 0
        前 = [看.換(g, 帳.填) for g in 帳.事實 if g[1] != f[1] and (not {'x', '-x'} & {str(v) for v in g}) and (幾時(g) <= 幾時(f))]
        if not 問處 or (f[3] != '外' and any((p == f[3] and (_同物(帳, f[5], o) or _同物(帳, o, f[5])) and (not (g[0] == self.名 and g[3] == p)) for g in 前 for p, o in 看.帳格(g)))):
            return None
        處們 = {p for p in self._說過有的(f[5], 前, 帳) if not 人的(p)}
        if len(處們) > 1 and 問處 & 處們:
            raise 分不清(題目沒說(f'{看.叫(f[3])} 弄出來的 {看.叫(f[5])} 是從哪一個裡面，沒說'))
        return [*f[:3], *處們, *f[4:]] if len(處們) == 1 and 處們 <= 問處 else None

    def 變成(self, f, 看):
        if (共 := __import__('事實_一共').改成一共(f, 看)):
            return 共
        if not 看.問 and f[0] == '移轉' and (兩次 := __import__('事實_取分').說了兩次(看)) and 兩次[2] and (兩次[1][1] == f[1]) and (not f[1].endswith('全')):
            return __import__('事實_取分').兩次成一次(f, 兩次, 看)
        if not 看.問 and (店 := _付給那家店(f, 看)):
            return [[*f[:4], 店, *f[5:]]]
        if (堆 := self.後面說其餘(f, 看)):
            return [[*f[:3], 堆, *f[4:]]]
        if ['性質', '均分'] in f:
            if f[3] == f[4]:
                return []
            if '+' in f'{f[3]}{f[4]}' and (not 看.問):
                return 一人一筆(f, 看)
            g, 格 = (一起平分(f, 看), (f[4], f[5]))
            if 看.問 or f[3] != '外' or any((格 in 看.帳格(看.換(x, 看.帳.填)) for x in 看.帳.事實 if x[1] != f[1] and int(x[2][1:]) < int(f[2][1:]))):
                return [g]
            起 = ['量', f'{f[1]}起0', 't0', *格, '0']
            看.抄來源(f, 起, '起始0', '起初')
            return [起, g]
        if not 看.問 and _折沒用到(f, 看):
            return []
        if not 看.問 and 看.角色(f).split('·')[0] in 字表()['還的動作'] and (not 看.角色(f).endswith('·退過')) and (錢 := _退多少(f, 看)):
            return [f, 錢]
        if not 看.問:
            from 概念 import 交棒
            if (開 := 交棒.展開(f, 看)) is not None:
                return 開
            if (那處 := self._從那處弄出來(f, 看)):
                return [那處]
            if f[5] in 看.提過 and 看.叫(f[5]).endswith(' ones'):
                f = [*f[:5], _ones是哪種(f, 看), *f[6:]]
        if 是誰的.是買進來(f, 看):
            f = [*f[:3], '外', f[3], *f[5:]]
        if (換 := 是誰的.換地方(f, 看)) is not None:
            return 換
        if (他的 := __import__('概念.帶到哪裡', fromlist=['']).還是他的(f, 看)) is not None:
            return 他的
        if not 看.問 and 是誰的.拿自己的(f, 看):
            return []
        if f[6] == '全部' and (not 看.問) and 是誰的.剛弄掉的(f, 看):
            return []
        if f[6] == '全部' and (not 看.問) and (剛 := 是誰的.剛拿到的(f, 看)):
            if not 剛[0]:
                raise 分不清(題目沒說(剛[1]))
            if len(剛[0]) > 1 or 剛[0][0][0] != f[5]:
                出 = [[f[0], f'{f[1]}.{i}' if i else f[1], *f[2:5], 物, 幾, *f[7:]] for i, (物, 幾) in enumerate(剛[0])]
                for g in 出[1:]:
                    看.抄來源(f, g, 看.角色(f))
                return 出
        if not 看.問 and (要 := _問的(看)):
            前 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != f[1]]
            if f[5] not in {o for _, o in 看.帳格(要)} and 是誰的.原本就在裡面(f, 前, 看):
                if 是誰的.說了別的地方(f, 看):
                    raise 分不清(f'找到的 {看.叫(f[5])} 是不是本來就有的，沒說')
                return []
            if f[6] == '全部' and (壞 := [g for g in 前 if g[0] == self.名 and g[4] == f[3] and 是誰的.原本就在裡面(g, 前, 看)]):
                底, = {g[4] for g in 前 if g[0] == '量' and g[3] == f[3] and 是誰的.小類(看.叫(壞[-1][5]), 看.叫(g[4]))} or {壞[-1][5]}
                return [[*f[:5], 底, 壞[-1][6]]]
        if f[6] == '全部' and (not 看.問) and (幾 := _也是問的那種(f, 看)):
            f = [*f[:6], 幾, *f[7:]]
        if not 看.問 and _到那時(f, 看) and any((g[1] == f[1] and str(g[6:7]) == str(f[6:7]) for g in 看.帳.事實)):
            f = _扣掉前面算過的(f, 看)
        if f[6] == '全部':
            return [['取分', *f[1:6], '1', '現在']]
        if 看.問 and '+' in f[3] and any((g[0] == f[0] and g[1] != f[1] and ('+' in 看.帳.填.get(g[3], g[3])) for g in 看.帳.事實)):
            return [f]
        if 看.問 and '+' in f'{f[3]}{f[4]}' and ('合計' in 看.問法 or any((g[0] == '做流' and g[3] in f'{f[3]}+{f[4]}'.split('+') for g in 看.帳.事實))):
            return [f]
        if not 看.問 and ('+' in f[3]) != ('+' in f[4]) and re.fullmatch('k?\\d+', str(f[6])):
            return _一起過手(f, 看)
        if 看.問 or not (要 := _問的(看)):
            return super().變成(f, 看)
        f = _加進裝著的那裡(f, 看)
        f = _賺的裡面存起來(f, 要, 看)
        放著 = 看.角色(f).endswith('·放著') and (not getattr(看.帳, '放好了', False))
        if '擁有' in 看.問法 and (放著 or {看.角色(f), 看.動詞(f)} & {*字表()['借的動作']}):
            return []
        if 要[0] == '量' and 看.動詞(f) == 'use' and (f[4] == '外') and ('剩下' not in 看.問法) and _用過還在(f[5], 看):
            return []
        if 放著 and 是誰的.問的沒說在不在身上(看):
            raise 分不清(f'{看.動詞(f)} 在別處的 {看.叫(f[5])} 還算不算有，沒說')
        事們 = [['量', *g[1:]] if g[0] == '裝載' and 看.角色(g) == '載著' else g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != 要[1]]
        事們 = [_賺的裡面存起來(g, 要, 看) if g[0] == '移轉' else g for g in 事們]
        *事們, f = 換成問的單位.先換好([*事們, f], 要, 看)
        事們 += [g for g in 看.出 if g[0] == '量' and '裡' in g[1] and ('起' not in g[1]) and (g[2] == 't0') and (g[4:5] == [f[5]]) and (int(g[2][1:]) < int(f[2][1:]))]
        f = 是誰的.從哪拿(f, 事們, 看, {p for p, _ in 看.帳格(要)})
        有量 = {格 for g in 事們 if not 拿(g[0]).是事件 and (not (g[0] == '量' and 看.角色(g) == '剩下')) and ('事' not in 性質(g)) for 格 in 看.帳格(g)}
        早 = {(g[4], g[5]) for g in 事們 if g[0] == self.名 and g[1] != f[1] and (int(g[2][1:]) < int(f[2][1:]))}
        物位 = max((p for 格, p, _ in 看.文們(f) if 格 == '物'), default=10 ** 6)
        指 = {字.lower() for 格, p, 字 in 看.文們(f) if 格 == '依' and p <= 物位}
        自己的 = 指 & {'his', 'her', 'their'}
        if 自己的 and f[3] == '外' and ((f[4], f[5]) in 有量) and (動作類(看.動詞(f)) != '用錢換進來'):
            return []
        if 自己的 and '擁有' in 看.問法 and ((f[3], f[5]) in 有量) and (f[4] in 看.提過) and (看.提過[f[4]].類 not in ('人', '一群人')) and (動作類(看.動詞(f)) in ('拿到', '移動')):
            return []
        if (f[4], f[5]) in 有量 | 早 and (f[3], f[5]) not in 有量 | 早 and 指 & {'them', 'these', 'those', 'the', 'his', 'her', 'their', 'its'}:
            raise 分不清(f'那 {f[6]} 個 {看.叫(f[5])} 是 {看.叫(f[4])} 本來就有的裡面的，不是又多了')
        動 = 看.動詞(f)
        種在那裡 = f[4] in 看.提過 and 看.提過[f[4]].類 != '人' and any((大類小類._是一種(是誰的.詞頭(看.提過[f[4]].字), x) for x in ('geographical area', 'farm', 'land')))
        if 動 in 字表()['可能拿手上的來做'] and (not 種在那裡) and ((f[4], f[5]) in 有量 | {(g[4], g[5]) for g in 事們 if g[0] == self.名 and int(g[2][1:]) < int(f[2][1:]) and (看.動詞(g) != 動)}):
            起 = {格: 位 for 格, 位, _ in 看.文們(f)}
            種好的 = 大類小類._是一種(看.叫(f[5]), 'woody plant') and (not 看.叫(f[5]).endswith('ling')) and ('剩下' not in 看.問法)
            if '物' not in 起 and f[3] == '外' and ((f[4], f[5]) in 有量) and (not 種好的) and (not {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & 用處的字('又一份')):
                return [[*f[:3], f[4], '外', *f[5:]]]
            if 起.get('去', 起.get('物', 0)) < 起.get('物', 0) and (not {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {*字表()['又一次的字']}):
                raise 分不清(f'{動} 的 {f[6]} 個 {看.叫(f[5])} 是 {看.叫(f[4])} 手上那些，還是另外的，沒說')
        if (小 := ('裡' not in f[1] and (是誰的.歸到(f, 看.提過, 有量) or 是誰的.歸到(f, 看.提過, 有量 | 早) or 是誰的.新來的(f, 看.提過, 有量)))):
            return [[*f[:5], 小, *f[6:]]]
        if f[5] in 看.提過 and 換成問的單位.單和質(看.叫(f[5]))[0] and (not any(((p, f[5]) in 有量 for p in f[3:5]))):
            裝的 = sorted({o for p, o in 有量 if p in f[3:5] and o in 看.提過 and 看.提過[o].字.lower().startswith(看.提過[f[5]].字.lower() + ' of ')})
            if len(裝的) > 1:
                raise 分不清(f'{看.叫(f[5])} 是哪一種，沒說')
            if 裝的:
                return [[*f[:5], 裝的[0], *f[6:]]]
        for 人, 物 in 看.帳格(要):
            if 人 in f[3:5] and 物 != f[5] and ({物, f[5]} <= {*看.提過}):
                (甲單, 甲質), (乙單, 乙質) = (換成問的單位.單和質(看.叫(物)), 換成問的單位.單和質(看.叫(f[5])))
                if 甲單 and 乙單 and (甲質 == 乙質 or not 甲質 or (not 乙質)):
                    if 甲單 != 乙單:
                        raise 分不清(f'{看.叫(物)} 和 {看.叫(f[5])} 單位不同，還不會換')
                    if (人, 物) in 有量 and (人, f[5]) not in 有量:
                        return [[*f[:5], 物, *f[6:]]]
        for 人, 物 in 看.帳格(要):
            if 人 in f[3:5] and 物 != f[5] and (not any((_分的就是這種(g, f[5], 看) for g in 看.帳.事實))) and ({物, f[5]} <= {*看.提過}) and ((人, 物) in 有量 | 早) and ((人, f[5]) not in 有量) and (' of ' not in 看.提過[f[5]].字) and 看.提過[f[5]].字.lower().endswith(' ' + 看.提過[物].字.lower()):
                return _兩頭叫法不同(f, 人, 物, 有量 | 早, 看)
        if len((大 := [物 for 人, 物 in 看.帳格(要) if 人 in f[3:5] and 物 != f[5] and ((人, 物) in 有量) and ((人, f[5]) not in 有量) and (是誰的.算在裡面(f[5], 物, 看.提過) or 是誰的.說過在裡面(f[5], 物, 看.帳))])) == 1 and (not 是誰的.分過別群(大[0], 看)):
            return _兩頭叫法不同(f, next((p for p, o in 看.帳格(要) if o == 大[0] and p in f[3:5])), 大[0], 有量 | 早, 看)
        if (說不準 := next((物 for 人, 物 in 看.帳格(要) if 人 in f[3:5] and 物 != f[5] and ((人, 物) in 有量) and ((人, f[5]) not in 有量) and 是誰的.說不準在不在裡面(f[5], 物, 看.提過)), None)):
            裝 = {f[5], *(o for o in 看.提過 if f[5] in 看.提過 and 看.提過[o].字.lower() == 看.提過[f[5]].字.lower().partition(' of ')[0])}
            if not any((g[0] == '率' and g[4] in 裝 and (g[5] == 說不準) for g in 看.帳.事實)):
                raise 分不清(題目沒說(f'{看.叫(f[5])} 是不是那些 {看.叫(說不準)} 裡的，沒說'))
        兩頭 = (f[3], f[5]) in 有量 and {'來', '去'} <= {格 for 格, _, _ in 看.文們(f)}
        合著有 = {tuple(x.partition('@')[0].split('.', 1)) for g in 事們 if g[0] == '加總' for x in g[4][1:] if '@' in str(x)}
        for 人, 物 in 看.帳格(要):
            因們 = [是誰的.說不清((p, 物), f, 事們, 看, 有量 | 合著有, 看.角色(f), 兩頭) for p in 看.帳.可能是(人)]
            if all(因們) and _沒說樣子(f, 要, 看):
                continue
            if all(因們) and '裡' not in f[1] and (not (要[0] == self.名 and ('外' in 要[3:5] and 看.動詞(f) != 看.動詞(要) or (要[4] == f[4] == '外' and 要[3] == f[3])))):
                raise 分不清(因們[0])

        def 同樣(甲, 乙):
            名 = [看.提過[o].字 if o in 看.提過 else '' for o in (甲, 乙)]
            return 甲 == 乙 or not all(名) or 是誰的.小類(*名) or 是誰的.小類(*名[::-1])
        付過 = f[5] in 看.提過 and 看.提過[f[5]].類 == '錢' and any((g[0] == '移轉' and g[4] == f[4] and (g[5] != f[5]) and (看.動詞(g) in 動作是('買')) for g in 事們))
        剪掉過 = any((g[0] == '升降' and g[3] == f[5] and (g[5] == '降') for g in 事們))
        from 常識 import 地方的服務
        if not 付過 and (not 剪掉過) and (not (f[4] in 看.提過 and f[5] in 看.提過 and 地方的服務.服務(看.提過[f[4]].字.lower(), 看.提過[f[5]].字.lower()).get('可以負'))) and (not getattr(看.帳, '放好了', False)) and ('剩下' in 看.問法) and any((p == f[4] and 同樣(o, f[5]) for p, o in 看.帳格(要))) and (not any((拿(g[0]).是事件 and f[4] in (g[3], 是誰的.從哪拿(g, 事們, 看, {p for p, _ in 看.帳格(要)})[3]) for g in 事們))):
            import 弄完的樣子
            if not any((弄完的樣子.是弄過的(g, f[4], f[5], 看) for g in 事們)) and (not __import__('事實_裝剩').湊得起(要, 看)):
                raise 分不清('問剩下，可是只有拿進來、沒有拿走')
        return super().變成(f, 看)

    def 整理(self, 事們, 要, 看):
        for g in [g for g in 看.帳.事實 if g[0] == self.名 and any((是性質(x) and x[1] == '每個' for x in g))]:
            尾 = lambda o: 看.叫(o).lower().split()[-1]
            if (率 := next((r for r in 看.帳.事實 if r[0] == '率' and r[4] in (g[3], g[4]) and (r[5] in 看.提過) and (g[5] in 看.提過) and (r[5] != g[5]) and (尾(r[5]) == 尾(g[5])) and any((o in 看.提過 and 尾(o) == 尾(r[5]) for _, o in 看.帳格(要)))), None)):
                raise 分不清(f'每個 {看.叫(率[4])} 本來有 {率[6]} 個 {看.叫(率[5])}，又動了 {g[6]} 個，是不是同一種，沒接上')
        import 換成元
        return (換成元.換(事們, 要, 看), 要)

    def 沒算到(self, f, 要, 看):
        if (店 := _付給那家店(看.換(f, 看.帳.填), 看)):
            f = [*f[:4], 店, *f[5:]]
        if (因 := self._整盒搬(f, 要, 看)):
            return 因
        是訂 = lambda g: 看.原形(看.動詞(g)) == 'order'
        if (訂 := (None if 是訂(f) or (要[0] == '移轉' and 是訂(要)) else next((g for g in 看.帳.事實 if g[0] == '移轉' and g[5] == f[5] and (g[1] != f[1]) and 是訂(g) and (not {*g[3:5]} - {'外'} & {*f[3:5]})), None))):
            return f'{看.叫(訂[4])} 訂的 {訂[6]} 個 {看.叫(f[5])} 到了幾個，還分不清'
        填 = 看.帳.填
        頭們 = {填.get(x, x) for x in f[3:5]}
        寫到 = {填.get(x.號, x.號) for n, 們 in 看.帳.提到們 if n == int(f[1][1:].split('.')[0]) for x in 們}
        寫到 -= {填.get(x, x) for g in 看.帳.事實 if g[0] == self.名 and g[1] != f[1] and (g[1].split('.')[0] == f[1].split('.')[0]) for x in g[3:5]}
        那裡 = {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {*字表()['指前面那裡的字']}
        for 處, 物 in 看.帳格(要):
            if 處 not in 頭們 and 處 in 看.提過 and (看.提過[處].類 != '人') and (處 in 寫到 or 那裡) and 看.同類(物, [填.get(f[5], f[5])]):
                return f"這件事寫到 {('那裡' if 處 not in 寫到 else 看.叫(處))}，{看.叫(處)} 的 {看.叫(物)} 有沒有跟著變，沒說"
        if (因 := _每個人還是一共(看.換(f, 填), 看)):
            return 因
        原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
        句 = 原.get(f[1][1:].split('.')[0], '')
        if f[3] == '外' or any((g[0] == self.名 and g[4] != f[4] and (原.get(g[1][1:].split('.')[0]) == 句) for g in 看.帳.事實)):
            return None
        字們 = {w.lower() for w in 句.rstrip('.').split()}
        if f[4] != '外' and 字們 & {*字表()['各還是一共沒說的字']} and ('each' not in 字們) and any((p == f[4] and 看.同類(o, [f[5]]) for p, o in 看.帳格(要))):
            return f'{句} 是各 {f[6]} 還是一共 {f[6]}，沒說'
        return None

    def _整盒搬(self, f, 要, 看):
        事們 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        有量 = {格 for g in 事們 if not 拿(g[0]).是事件 for 格 in 看.帳格(g)}
        問們 = 看.帳格(要)
        底們 = {g[4] for g in 事們 if g[0] == '率' and g[5] in {o for _, o in 問們} and (not (g[5] in 看.提過 and 看.提過[g[5]].類 == '錢' and ('裝' not in 看.角色(g))))} & {*看.提過}
        if f[5] not in 看.提過 or f[5] in {o for _, o in 問們}:
            return None
        f = 是誰的.從哪拿(f, 事們, 看, {p for p, _ in 看.帳格(要)})
        for 底 in 底們:
            if f[5] not in 底們 and 看.提過[f[5]].字.lower().partition(' of ')[0].endswith(' ' + 看.提過[底].字.lower()):
                return f'{看.叫(f[5])} 裡有幾個，沒說'
            if f[5] == 底 and (因 := next((因 for 人, _ in 問們 if 人 not in f[3:5] and (因 := 是誰的.說不清((人, 底), f, 事們, 看, 有量, 看.角色(f)))), None)):
                return 因
        return None

    def 前後都說了(self, 要, 帳) -> bool:
        return bool(self._差幾個(要, 帳))

    @staticmethod
    def _差幾個(要, 帳) -> tuple:
        from 看表 import _源們
        換 = lambda f: [帳.填.get(x, x) if isinstance(x, str) else x for x in f]
        源們 = _源們(帳.行們)
        現在的 = lambda f: 源們[f[1]][5].strip('_') == '現在'
        來, 去, 物 = 換(要)[3:6]
        人 = 去 if 來 == '外' else 來 if 去 == '外' else ''
        事們 = [換(g) for g in 帳.事實 if not {'x', '-x'} & {str(x) for x in g}]
        量們 = [g for g in 事們 if g[0] == '量' and g[3:5] == [人, 物] and re.fullmatch('\\d+(?:\\.\\d+)?', str(g[5]))]
        if 人 not in 帳.提過 or len(量們) != 2 or 現在的(量們[0]) or (not 現在的(量們[1])) or any((g[0] not in ('量', '做', '源', '早於', '過了') and {人, 物} & {str(x) for x in g[3:]} for g in 事們)):
            return ()
        少, 多 = (量們[0][5], 量們[1][5]) if 人 == 去 else (量們[1][5], 量們[0][5])
        return (多, 少) if float(多) > float(少) else ()

    @staticmethod
    def _沒說誰發的(要, 看) -> str:
        from 概念 import 動作
        原 = next((g for g in 看.帳.事實 if g[1] == 要[1]), 要)
        import 螺旋語 as 語
        寫了代名詞 = any((d['代號'] == 原[3] and d['原字'] for d in 語.取欄(看.帳.行們, '空')))
        if not str(原[3]).startswith('空') or 寫了代名詞 or 要[4] != '外' or 看.哪天(要) or (動作.看(看.動詞(要)).哪種 != '交出去'):
            return ''
        那 = [f for f in 看.搬的們() if 看.算是(要[5], f[5])]
        收 = [f for f in 那 if f[3] == '外' and f[4] != '外']
        那 = [f for f in 那 if not (f[3] in {g[4] for g in 收} and 動作.看(看.動詞(f)).哪種 != '交出去')]
        return ' + '.join((str(f[6]) for f in 收)) if len(收) == len(那) > 0 else ''

    @staticmethod
    def _就是那幾個(去, 物, 看) -> str:
        import 同名
        if 去 not in 看.提過 or not 看.提過[去].多 or any((f[4] == 去 for f in 看.搬的們())):
            return ''
        那 = list(dict.fromkeys((f[4] for f in 看.搬的們() if f[4] in 看.提過 and 同名.是裡面的一個(看.叫(f[4]), 看.叫(去)))))
        有 = [p for p in 那 if any((f[4] == p and 看.算是(物, f[5]) for f in 看.搬的們()))]
        return '+'.join(有) if len(那) > 1 else ''

    def 找(self, 要, 事們, 看):
        來, 去, 物 = 要[3:6]
        if (發 := self._沒說誰發的(要, 看)):
            return (發, '')
        if (幾個 := self._就是那幾個(去, 物, 看)):
            去, 要 = (幾個, [*要[:4], 幾個, *要[5:]])
        if '+' in f'{來}{去}':
            if '+' in 來 and '+' in 去:
                return (None, '好幾個人給好幾個人，誰給誰沒說')
            各 = [self.找([*要[:3], *((p, 去) if '+' in 來 else (來, p)), *要[5:]], 事們, 看) for p in (來 if '+' in 來 else 去).split('+')]
            不加 = {f[4] for f in 看.搬的們() if _沒說樣子(f, 要, 看)} if 來 == '外' else set()
            各 = [x for x, p in zip(各, 去.split('+')) if x[0] is not None or p not in 不加] if 不加 else 各
            缺 = next((因 for 式, 因 in 各 if 式 is None), None)
            return (None, 缺) if 缺 is not None else (' + '.join((式 for 式, _ in 各)), '')
        if 看.動詞(要) == 'save' and 來 == '外' and any((f[1].endswith('.流') and f[3] == 去 and (f[4] == '外') and 看.算是(物, f[5]) for f in 看.搬的們())):
            return (None, '每週存、每週也花，問存了幾元，花掉的扣不扣還不會看')
        表上的 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] in ('量', '移轉', '率')]
        主的 = lambda f: [*f[:3], 來, *f[4:]] if 來 not in ('外', f[3]) and 是誰的.箱子的主人(f, 表上的, 看, ()) == 來 else f
        對上 = [f for f in map(主的, 看.搬的們()) if all((q in ('外', v) for q, v in zip((來, 去), f[3:5]))) and ('外' not in (來, 去) or _同一種動作(f, 要, 看))]
        替 = lambda f: 去 not in ('外', 動手的(f, 看) or 去) and (去 not in 看.提過 or 看.提過[去].類 in ('人', '一群人', '動物')) and (看.動詞(f) == 看.動詞(要)) and (動手的(要, 看) in ('', None, 去))
        別人做的 = lambda f: 來 == '外' == f[3] and (問手 := 動手的(要, 看)) and (問手 != (動手的(f, 看) or f[4]))
        中 = [f for f in 對上 if 看.算是(物, f[5]) and (not 替(f)) and (not 別人做的(f))]
        if 中 and 物 not in {f[5] for f in 中} and (漏 := next((f for f in 對上 if f not in 中 and _說不準是那種(f[5], 物, 看)), None)):
            return (None, f'{看.叫(漏[5])} 算不算 {看.叫(物)}，說不準')
        if 來 == '外' and 看.動詞(要) in 動作是('收到') and (not 看.動詞(要).isascii()) and (同 := [f for f in 中 if 看.動詞(f) == 看.動詞(要) and f[3] == '外']):
            中 = 同
        if 來 == '外' and 看.動詞(要) in _收到:
            if (別 := next((f for f in 看.搬的們() if f[4] == 去 and f[3] != '外' and (f not in 中) and 看.同類(物, [f[5]]) and (not _同一種動作(f, 要, 看))), None)):
                return (None, f'{看.叫(別[3])} {看.動詞(別)} 給 {看.叫(去)} 的，算不算收到，沒說')
            自 = [f for f in 中 if 看.動詞(f) in _收到 and (not (看.動詞(f) in ('分', '拿') and f[3] != '外'))]
            if (重 := next((f for f in 自 for g in 中 if g not in 自 and g[6] == f[6] and (f[3] in ('外', g[3]))), None)):
                return (None, f'{看.叫(去)} 收到的 {重[6]} 個，是不是前面給的那 {重[6]} 個，沒說')
        if not 中 and 來 == '外' and (去 in 看.提過) and (看.提過[去].類 != '人'):
            叫 = 看.叫(去).lower()
            全名 = {f[4] for f in 看.搬的們() if f[4] in 看.提過 and f[4] != 去 and (看.叫(f[4]).lower().endswith(' ' + 叫) or 叫.startswith(看.叫(f[4]).lower() + ' ')) and 看.同類(物, [f[5]])}
            中 = [f for f in 看.搬的們() if f[4] in 全名 and f[3] != '外' and 看.同類(物, [f[5]])] if len(全名) == 1 and 看.動詞(要) in _收到 else 中
        中 = 中 or [f for f in 看.搬的們() if 去 == '外' == f[4] and 來 != f[3] and (來 == 動手的(f, 看)) and (看.動詞(f) == 看.動詞(要)) and (看.算是(物, f[5]) or 看.算是(f[5], 物))]
        中 = 中 or [f for f in 看.搬的們() if 來 == '外' and 去 == 動手的(f, 看) and (看.動詞(f) == 看.動詞(要)) and 看.算是(物, f[5]) and (not 別人做的(f))]
        中 = 中 or [f for f in 看.搬的們() if 去 == '外' == f[4] and f[3] == 來 and (看.角色(f) == '留著以外') and 看.算是(物, f[5])]
        日們 = 看.哪天(要)
        if ' of ' not in 看.叫(物) and (裝 := [看.叫(f[5]) for f in 對上 if re.search(f' of (?:[a-z]+ )*{re.escape(看.叫(物).lower())}$', 看.叫(f[5]).lower()) and (not 日們 or not 看.哪天(f) or 日們 <= 看.哪天(f)) and (not any((g[0] == '率' and f[1] in g[8:] for g in 看.事們)))]):
            return (None, 題目沒說(f"{'、'.join(裝)} 裡有幾個沒說"))
        天 = [看.哪天(f) or _做的那天(f, 看) for f in 中]
        if (日 := 看.哪天(要)):
            if 中 and (not all(天)):
                return (None, (題目沒說 if any(天) and (not any((日 <= d for d in 天))) else str)(f"有的沒說是哪一天，不知道算不算 {'、'.join(sorted(日))} 的"))
            if (合 := [f for f, d in zip(中, 天) if 看.只知道一共(日, d)]):
                return (None, 題目沒說(f"{合[0][6]} 是那幾天一共，{'、'.join(sorted(日))} 幾個沒說"))
            if 中 and (not any((日 <= d for d in 天))) and any((x.endswith(f' {y}') for d in 天 for x in d for y in 日)):
                return (None, 題目沒說(f"只說了 {'、'.join(sorted(日))} 前後的，那天幾個沒說"))
            if all(天) and (沒寫 := 看.沒提過的天(日, 要)):
                return (None, 題目沒說(f"{'、'.join(沒寫)} 幾個沒說"))
            if (幾天 := 看.一天一筆的(日, 天)):
                中, 天 = map(list, zip(*[(f, d) for f, d in zip(中, 天) if d & 幾天]))
            else:
                中, 天 = ([f for f, d in zip(中, 天) if 日 <= d], [])
        中, 因 = 看.為了哪個的(要, 中)
        if 因:
            return (None, 因)
        中, 因 = 看.那裡的(要, 中)
        if 因:
            return (None, 因)
        各天 = len(天) > 1 and all(天) and (len({*map(frozenset, 天)}) == len(天))
        一起 = len(中) > 1 and len({f[1].split('.')[0] for f in 中}) == 1 and any(('裡' in f[1] for f in 中))
        各人 = 來 == '外' and 看.動詞(要) in _收到 and ('外' not in {f[3] for f in 中})
        又 = {f[1] for f in 中 if {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & 用處的字('又一份')}
        又買 = len(中) > 1 and len(中) - len(又) == 1 and (中[0][1] not in 又) and (len({看.動詞(f) == 看.動詞(要) for f in 中}) == 1)
        各來 = 來 == '外' and '外' not in {f[3] for f in 中} and (len({f[3] for f in 中}) == len(中) > 1) and all((看.動詞(f) == 看.動詞(要) for f in 中))
        各人 = 各人 or 又買 or 各來 or (len(中) > 1 and len({f[4] for f in 中}) == len(中) and all((動手的(f, 看) == 去 for f in 中)))
        各種 = len({f[5] for f in 中}) == len(中) > 1 and 物 not in {f[5] for f in 中}
        if not 中 and (別人 := [f for f in 對上 if 看.算是(物, f[5]) and 替(f)]):
            return (None, 題目沒說(f'{看.動詞(要)} 的是 {看.叫(動手的(別人[0], 看))}，不是 {看.叫(去)}'))
        if not 中 and self._差幾個(要, 看.帳):
            return ('未差', '')
        if not 中 and 來 == '外' and 分著有(看, 看.動詞(要), 物, 去):
            return 看.加起來([(去, 物)])
        if not 中 and (補 := self._比出來的(要, 看)):
            return 補
        if not 中 and (放 := self._放進去的(要, 看)):
            中 = [放]
        哪次 = next((n for k, n in {'第一次': 0, '第二次': 1, '第三次': 2, '最後一次': -1}.items() if k in 看.問法), None)
        if 哪次 and 哪次 > 0 and (0 < len(中) <= 哪次):
            return (None, 題目沒說(f'只說了 {len(中)} 次'))
        if 哪次 is not None and len(中) > 1 and (len({f[2] for f in 中}) == len(中)):
            中 = [sorted(中, key=lambda f: int(f[2][1:]))[哪次]]
        if 哪次 is None and len(中) > 1 and (看.動詞(要) in ('get', 'receive')) and (len((分 := [f for f in 中 if any((g[1] == f[1] and ['性質', '均分'] in g for g in 看.帳.事實))])) == 1) and all((看.動詞(f) not in ('get', 'receive') for f in 中 if f is not 分[0])):
            中 = 分
        同一件 = 哪次 is None and len({(f[3], f[4], 看.動詞(f)) for f in 中}) == 1
        if not 中 or (len(中) > 1 and '合計' not in 看.問法 and (not 各天) and (not 一起) and (not 各種) and (not 各人) and (not 同一件)):
            頭 = f'{看.叫(來)}→{看.叫(去)} 的 {看.叫(物)}：'
            return (None, f'{頭}表上有 {len(中)} 筆，不知道問哪一次' if 中 else 沒做過(f'{頭}表上沒有這件事'))
        if (比 := self._多買幾個(要, 中, 看)):
            return 比
        if any((x.字.lower() in 字表()['到最後的字'] for x in 看.帳.提過.values())) and any((f[3:5] == g[3:5][::-1] and 看.角色(f).split('·退')[0] in 字表()['還的動作'] for g in 中 for f in 看.搬的們())):
            return (None, '後來有還回來的，問的是最後，要不要扣掉沒說')
        漏 = [] if 哪次 is not None or 看.同問 or 日們 or (來 != '外') else self._花了時間做的(要, 看)
        return (' + '.join([*map(看.那筆的數, 中), *漏]), '')

    @staticmethod
    def _花了時間做的(要, 看) -> list:
        from 事實_做量 import 單位長時
        們 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if f[0] == '做量']
        有時 = {f[1].split('.')[0] for f in 們 if 單位長時(str(f[5]))[0] == '時'}
        流過 = {f[1].split('.')[0] for f in 看.搬的們() if f[1].endswith('.流')}
        return [f'({f[6]})' for f in 們 if f[3] == 要[4] and re.fullmatch('\\d+', str(f[6])) and ((句 := f[1].split('.')[0]) in 有時) and (句 not in 流過) and (看.原形(str(f[4])) == 看.動詞(要)) and (單位長時(str(f[5]))[0] == 單位長時(看.叫(要[5]))[0])]

    @staticmethod
    def _比出來的(要, 看):
        原 = [看.換(f, 看.帳.填) for f in 看.帳.事實]
        比們 = [g for g in 原 if g[0] == '比物' and g[3] in 要[3:5] and (要[5] in g[4:6]) and any((x[:2] == ['性質', '事'] and 看.原形(x[2].strip('"')) == 看.動詞(要) for x in g[8:] if isinstance(x, list)))]
        if len(比們) != 1:
            return None
        主, 甲, 乙, 型, 值 = 比們[0][3:8]
        另 = 甲 if 要[5] == 乙 else 乙
        有 = [f for f in 看.搬的們() if 主 in f[3:5] and 看.同類(另, [f[5]]) and _同一種動作(f, 要, 看)]
        型, 值 = 事實_比較.化(型, 值)
        if len(有) != 1 or 型 not in ('差', '倍') or (not re.fullmatch('-?[\\d./]+', str(值))):
            return None
        倒 = {'差': '-', '倍': '/'} if 要[5] == 乙 else {'差': '+', '倍': '*'}
        return (f'{看.那筆的數(有[0])} {倒[型]} ({值})', '')

    @staticmethod
    def _放進去的(要, 看):
        來, 去, 物 = 要[3:6]
        if 來 != '外' or 去 == '外' or 看.提過.get(去) is None or (看.提過[去].類 in ('人', '動物')):
            return None
        from 事實_升降 import _原問句
        import 句子成分
        名們 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', _原問句(看)[4:]) if 句子成分.是人名(w)}
        們 = [f for f in 看.搬的們() if 去 in f[3:5] and 看.算是(物, f[5])]
        if 名們:
            們 = [f for f in 們 if f[4] == 去 and 看.提過.get(f[3]) and (名們 <= {*看.叫(f[3]).lower().split()})]
        return 們[0] if len(們) == 1 and 們[0][4] == 去 and 看.提過.get(們[0][3]) else None

    @staticmethod
    def _多買幾個(要, 中, 看):
        依 = lambda f: {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'}
        又, 少 = (用處的字('又一份'), 用處的字('比多少') - 用處的字('又一份') - {'多'})
        問少, 問又 = (bool(依(要) & 少), bool(依(要) & 又))
        if not (問少 or 問又) or 看.帳.提過.get(要[5]) is None:
            return None
        原 = [看.換(f, 看.帳.填) for f in 看.帳.事實]
        人們 = {p for p in 要[3:5] if p != '外'}
        再買 = any((依(f) & 又 for f in 中)) or any((not str(f[6])[:1].isdigit() and 看.角色(f).split('·')[0] and any((d['原字'].split('@')[0].lower() in 用處的字('沒說幾個') for d in 語.取欄(看.帳.行們, '空'))) for f in 中))
        有過 = any((g[0] == '量' and g[3] in 人們 and 看.同類(要[5], [g[4]]) for g in 原))
        別 = [f for f in 看.搬的們() if f not in 中 and _同一種動作(f, 要, 看) and (看.動詞(f) == 看.動詞(要)) and 看.同類(要[5], [f[5]])]
        if not 問少 and (再買 or (有過 and (not 別))):
            return None
        if len(別) != 1 or len(中) != 1 or (有過 and (not 問少)):
            return (None, 題目沒說('多幾個是跟哪一筆比，沒說清楚'))
        大, 小 = (別[0], 中[0]) if 問少 else (中[0], 別[0])
        if all((str(f[6]).isdigit() for f in (大, 小))) and int(大[6]) <= int(小[6]):
            return (None, 題目沒說('多還是少，跟題目說的反過來'))
        return (f'{看.那筆的數(大)} - {看.那筆的數(小)}', '')

    def 入簿(self, 號, t, 參, 簿):
        來, 去, 物, 值 = 參[:4]
        if 值 == '未差':
            簿.簿.量名[值] = None
        簿.開帳(self.帳格(參))
        值 = 事實_比較.算(簿, *值[1:], 物, t) if isinstance(值, list) else 簿.值(值)
        簿.記數(號, 值)
        簿.寫(self.名, 號, t, 來, 去, 物, 值)

def 問發了幾個(問: list, 表: list, 看) -> tuple:
    from 基本.查 import 動作類
    帳, 源們 = (看.帳, 看.源們)
    角色 = 看.角色(問).split('·') if 問[1] in 源們 else ['']
    if 問[0] == '裝載' and 角色 == ['要用']:
        物 = 問[4]
    elif 問[0] == '移轉' and 問[4] == '外' and (動作類(看.動詞(問)) == '交出去') and (not any((格 in ('來', '主') for 格, _, _ in 看.文們(問)))):
        物 = 問[5]
    else:
        return (問, 表)
    給 = [f for f in 表 if 物 in f[3:] and (not (問[0] == '移轉' and f[0] == '量'))]
    到 = {f[4] for f in 給}
    if any((f[0] == '移轉' and f not in 給 and (f[5] in 帳.提過) and (物 in 帳.提過) and 看.算是(物, f[5]) for f in 表)):
        return (問, 表)
    if len(到) != 1 or not all((f[0] == '移轉' and 帳.填.get(f[3], f[3]) == '外' and (any((isinstance(x, list) and x[1] == '每個' for x in f)) or (f[4] in 帳.提過 and 帳.提過[f[4]].多)) for f in 給)):
        return (問, 表)
    源們[問[1]] = [*源們[問[1]][:3], *源們[給[0][1]][3:5], *(x for x in 源們[問[1]][5:] if isinstance(x, list) and x[:1] == ['文'] and (x[1].split('@')[0] in ('物', '值')))]
    return (['移轉', *問[1:3], '外', *到, 物, 'x'], [f for f in 表 if f in 給 or 物 not in f[3:]])
