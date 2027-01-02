# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import math
import re
from fractions import Fraction as F
import 事實_移轉
import 同名
import 整理_單價
import 數詞
import 詞形
from 讀者寫行 import 字表
from 基本 import 查
from 基本.查 import 動作是, 動作類, 是現金
from 事實_取分 import _底時 as 取分底時
from 事實種類 import 一種, 均分的, 幾個人, 分不清, 動手的, 沒做過, 登記, 是性質, 性質, 題目沒說, 缺一格, 拿
_買, _賣 = (動作是('買'), 動作是('賣'))
_付錢 = 動作是('付錢')
_收錢 = 動作是('收錢')
_時綱 = '時間'
_費 = {'fee', 'tax', 'tip', 'shipping', 'postage', 'toll', 'fine', 'deposit', 'surcharge', 'delivery'}

def 一個一個的杯(物, 有們, 看) -> bool:
    import 文法部件
    return (len(有們) > 1 or any((g[0] == '比較' and g[5] == 物 for g in 看.帳.事實)) or any((g[0] == '取分' and g[5] in {物, *(x[4] if x[0] == '量' else x[5] for x in 有們)} for g in 看.帳.事實))) and 看.提過[物].類 == '單位' and ('容器' in 文法部件.型別(看.叫(物).split()[-1]))
_裡面 = {'物品', '未定', '人', '動物', '容器'}

def 哪天的字() -> set:
    from 讀者寫行 import 字表
    return {w.lower() for w in 字表()['哪天的字']}

def _晚的(甲: str, 乙: str) -> str:
    return max(甲, 乙, key=lambda t: int(t[1:]))

def _句號(號: str) -> int:
    return int(re.match('S(\\d+)', 號)[1])

def _原來哪句(f, 看) -> str:
    from 概念.交棒 import 原來哪句
    return 原來哪句(f, 看)

def _倒空字() -> set:
    import 占位讀者
    from 基本 import 查
    return {*占位讀者._表['空的']} & {*查.用處的字('抽走')}

def _動(源: list) -> str:
    return 源[4].split('·')[0]

def _末字(名: str) -> str:
    return 詞形.幹(w) or w if (w := (名.lower().split() or [''])[-1]) else w

def _頭一個另計(底, 元, 看) -> list:
    if 底 not in 看.提過 or 元 not in 看.提過 or 看.提過[元].類 != '錢':
        return []
    們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '率' and g[5] == 元 and (g[4] in 看.提過) and re.fullmatch('[\\d.]+', str(g[6])) and (_末字(看.叫(g[4])) == _末字(看.叫(底)))]
    頭 = [g for g in 們 if len((字 := 看.叫(g[4]).lower().split())) == 2 and 數詞.第幾.get(字[0]) == 1]
    if len(頭) != 1:
        return []
    又 = {*查.用處的字('又一份'), *查.用處的字('另外的')}
    他 = [g for g in 們 if g is not 頭[0] and any((格 == '底' and w.lower().split()[0] in 又 for 格, _, w in 看.文們(g)))]
    return [頭[0], *他] if len(他) <= 1 and len(們) == 1 + len(他) else []

def _第一張加其他(另: list, 幾) -> str:
    try:
        幾 = F(str(幾))
    except (ValueError, ZeroDivisionError):
        raise 分不清('張數不是有效的數')
    if 幾 < 0 or 幾.denominator != 1:
        raise 分不清('張數應該是非負整數')
    if 幾 == 0:
        return '0'
    if 幾 > 1 and len(另) < 2:
        raise 分不清(題目沒說('只說了第一個多少錢，其他的沒說'))
    return str(F(str(另[0][6])) + (幾 - 1) * (F(str(另[1][6])) if 幾 > 1 else 0))

def _同名(甲: str, 乙: str) -> bool:
    return 甲 == 乙 or 甲.endswith(' ' + 乙) or 甲.startswith(乙 + ' of ') or 乙.startswith(甲 + ' of ')

def _說的是它(貨: str, 說: str, 沒寫the=False):
    from 常識 import 集合
    貨們, 說們 = (x.lower().split(' of ')[-1].split() for x in (貨, 說))
    if not 貨們 or not 說們:
        return None
    if _末字(貨) == _末字(說):
        return not (貨們[:-1] and 說們[:-1]) or bool({*貨們[:-1]} & {*說們[:-1]})
    查到 = [集合.屬於(甲, 乙, 用候選=False) for 甲, 乙 in ((_末字(貨), _末字(說)), (_末字(說), _末字(貨)))]
    值 = [0 if x.get('值') is None and 沒寫the and (x['種'] == '缺') else x.get('值') for x in 查到]
    return True if 值[0] == 1 else False if 值 == [0, 0] else None

def _數得(有: str, 底: str) -> bool:
    return 有 == 底 or 有.startswith(底 + ' of ') or (有.endswith(' ' + 底) and (' of ' not in 有 or ' of ' in 底))

def _記(看) -> dict:
    if not hasattr(看, '率記'):
        看.率記 = {'拆開': set(), '有過': set(), '開': set(), '分掉的做': set(), '重新分': set()}
    return 看.率記

def _一個做了幾次(f, 看) -> list:
    if 看.問 or f[1] not in 看.源們 or '合計' not in 看.帳.問法 or (not re.fullmatch('[\\d./]+', str(f[6]))) or _問哪段時間(看):
        return []
    底位 = lambda g: {p for 格, p, _ in 看.文們(g) if 格 == '底'}
    每字 = {w.lower() for 格, _, w in 看.文們(f) if 格 == '依'} & {*查.用處的字('每一個')}
    return [g for g in 看.帳.事實 if 每字 and g[0] == '率' and (g[1] in 看.源們) and (g[1].split('.')[0] == f[1].split('.')[0]) and (看.換(g, 看.帳.填)[4:6] == list(f[4:6])) and (底位(g) == 底位(f)) and re.fullmatch('[\\d./]+', str(g[6]))]

def _問每個做了幾個(要, 看) -> tuple | None:
    import 事實_做量
    import 螺旋語 as 語
    來 = {d['代號']: d['值'] for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '怎麼來'}
    if 要[0] != '率' or 要[6] != 'x' or 要[1] not in 來 or (要[4] not in 看.提過):
        return None
    是每 = lambda g: g[0] == '率' or any((是性質(x) and x[1] == '每個' and _同名(_末字(str(x[2]).strip('"')), _末字(看.叫(要[4]))) for x in g[7:]))
    動 = lambda g: 來.get(g[1]) if g[0] == '率' else 看.動詞(g)
    們 = [g for f in 看.帳.事實 if f[0] in ('率', '移轉') and f[1] != 要[1] for g in [看.換(f, 看.帳.填)] if g[5] == 要[5] and 要[4] in g[3:5]]
    中 = [g for g in 們 if 動(g) == 來[要[1]]]
    if len(中) == 1 and 是每(中[0]) and re.fullmatch('[\\d./]+', str(中[0][6])):
        return (f'({中[0][6]})', '')
    from 基本.查 import 動作類
    if 們 and 動作類(來[要[1]]) == '做' and all((g[0] == '率' and 動(g) and (動作類(動(g)) == '做') and (not 事實_做量.同動作({動(g)}, {來[要[1]]})) for g in 們)):
        return (None, 題目沒說(f'每個 {看.叫(要[4])} {動(們[0])} 幾個說了，問的是另一件事'))
    return None

def 每人的乘開(g, 表, 看) -> list:
    每 = next((x for x in g if 是性質(x) and x[1] == '每個'), None)
    幾位 = {str(x[2]).strip('"') for x in g if 是性質(x) and x[1] == '共幾個'} | {*__import__('整理_每人做的').幾位([h for h in 表 if h is not g], 看.提過, str(每[2]).strip('"')).values()} if 每 else set()
    if len(幾位) != 1 or not next(iter(幾位)).isdigit() or (not re.fullmatch('[\\d./]+', str(g[6]))):
        return g
    return [*g[:6], str(int(next(iter(幾位))) * F(str(g[6]))), *(x for x in g[7:] if not (是性質(x) and x[1] in ('每個', '共幾個')))]

def _問哪段時間(看) -> bool:
    import 文法部件
    import 螺旋語 as 語
    問 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
    return any(('時間' in 文法部件.型別(w) for w in 問.lower().rstrip('?').split() if w.isalpha()))

def 算過了(看, 號: str) -> None:
    _記(看)['開'].add(號)

def _問一開始(看) -> bool:
    import 螺旋語 as 語
    問 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
    return bool({*問.lower().rstrip('?').split()} & {*查.用處的字('一開始')})

def _開(f) -> bool:
    return f[0] == '率' and len(f) > 8

def _方向(動詞: str):
    import 每句出事實
    r = 詞形.查動詞(動詞)
    表 = 每句出事實._方向()
    原 = r['原形'] if r else 動詞
    return 表.get(動詞) or 表.get(原) or {'save': '得', 'earn': '得'}.get(原)

def _拆的(看) -> list:
    import 螺旋語 as 語
    return 語.取欄(看.帳.行們, '拆')

def _說值多少(n: int, 看) -> bool:
    return any((int(d['號']) == n and ' worth ' in d['原句'] for d in _拆的(看)))

def _只是標價(n: int, 看) -> bool:
    import 拆價
    拆的 = {int(d['號']): d for d in _拆的(看)}
    if f'{拆價.標價}=' not in str(拆的.get(n, {}).get('補的', '')):
        return False
    同句 = {k for k, d in 拆的.items() if d['原句'] == 拆的[n]['原句']} | {n - 1}
    return not any((g[0] in ('移轉', '取分') and _句號(g[1]) in 同句 and (看.動詞(g) in _買 | _賣 | {'get'}) for g in 看.帳.事實))

def _同一種箱子(甲, 乙, 看) -> bool:
    尾 = lambda o: 看.叫(o).lower().split()[-1]
    return 甲 != 乙 and 乙 in 看.提過 and (尾(甲) == 尾(乙))

def _是放的人(p, r, 看) -> bool:
    import 文法部件
    字 = {w.lower() for 格, _, w in 看.文們(r) if 格 == '依'}
    if p in 看.提過 and 看.提過[p].類 in ('容器', '物品') and (看.叫(p).lower() not in 字):
        return False
    return p not in 看.提過 or 看.叫(p).lower() in 字 or bool(字 & {*文法部件.字表()['人稱']})

def _每一份都點了名(f, 看) -> list:
    from 事實_移轉 import 問的
    if 看.角色(f) not in ('合起來', '每一個') or f[4] not in 看.提過 or (not str(f[3]).isdigit()):
        return []
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    幾 = [g[5] for g in 表 if g[0] == '量' and g[4] == f[4] and str(g[5]).isdigit()]
    要, 頭 = (問的(看), 看.叫(f[4]).lower())
    有的 = {g[3] for g in [*表, *([要] if 要 else [])] if g[0] in ('量', '裝載') and g[4] == f[5] and (g[3] in 看.提過) and (g[3] != f[4])}
    們 = sorted((p for p in 有的 if _同名(看.叫(p), 頭) or 看.叫(p).lower().endswith(' ' + 頭) or _是那群裡的(p, f[4], 看)))
    return 們 if len(幾) == 1 and len(們) == int(幾[0]) and (們 == sorted(有的)) else []

def _其中幾個的(f, 看) -> list:
    from 事實_移轉 import 問的
    要 = 問的(看)
    if not 要 or 要[0] != '量' or 要[3] not in (f[4], '那裡') or (要[4] != f[5]) or (f[4] not in 看.提過) or (not str(f[6]).isdigit()):
        return []
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    數 = lambda g: next(((位, 位 + len(w)) for 格, 位, w in 看.文們(g) if 格 == '值'), (0, 0))
    兩 = sorted(((數(g), int(g[5])) for g in 表 if g[0] == '量' and g[4] == f[4] and (g[1].split('.')[0] == f[1].split('.')[0]) and str(g[5]).isdigit()))
    if len(兩) != 2 or 兩[0][1] >= 兩[1][1] or (not 0 < 兩[1][0][0] - 兩[0][0][1] <= len(' of the ')):
        return []
    幾, 全, 頭 = (兩[0][1], 兩[1][1], 看.叫(f[4]).lower())
    別 = {g[3]: g for g in 表 if g[0] == '量' and g[4] == f[5] and (g[3] in 看.提過) and (g[3] != f[4]) and 看.叫(g[3]).lower().endswith(' ' + 頭) and str(g[5]).isdigit()}
    if len(別) != 全 - 幾:
        因 = f'{全} 個 {頭} 只說了 {幾 + len(別)} 個的 {看.叫(f[5])}，別的沒說'
        還講 = any((x in 看.提過 and x != f[4] and 看.叫(x).lower().endswith(' ' + 頭) for g in 表 if g[1].split('.')[0] != f[1].split('.')[0] for x in map(str, g[3:])))
        raise 分不清('別的那幾個說了別的事，還不會加' if 還講 else 題目沒說(因))
    共 = f"k98{f[1][1:].replace('.', '')}"
    出 = [['加總', f[1], f[2], 共, ['部', *(f'{誰}.{f[5]}@{f[2]}' for 誰 in sorted(別)), f'{f[4]}·說的.{f[5]}@{f[2]}']], ['量', f[1] + '說的', f[2], f'{f[4]}·說的', f[5], str(幾 * int(f[6]))], ['量', f[1] + '全', f[2], 要[3], f[5], 共]]
    看.提過.setdefault(f'{f[4]}·說的', 看.提過[f[4]]._replace(號=f'{f[4]}·說的', 字=f'those {頭}'))
    for g in 出:
        看.抄來源(f, g, '持有')
    _記(看)['開'].add(f[1])
    return 出

@__import__('functools').lru_cache(None)
def 正好相反(甲: str, 乙: str) -> bool:
    from 基本.共用 import 表 as 本
    甲, 乙 = (甲.lower().replace(' ', ''), 乙.lower().replace(' ', ''))
    return any((x in (f'non-{y}', f'non{y}', f'un{y}', f'not{y}') or [x, y] in 本()['正好相反的樣子'] for x, y in ((甲, 乙), (乙, 甲))))

def 反過來那些(f, 看, 表) -> list:
    底 = 看.叫(f[4]).lower()
    字們 = {底.removesuffix(底.split()[-1]).strip(), *(w.lower().rpartition(' ')[0] for 格, _, w in 看.文們(f) if 格 == '底')} - {''}
    出 = []
    for g in 表:
        if g[0] != '份' or not str(g[6]).isdigit() or (not any((正好相反(w, str(g[5])) for w in 字們))) or (not _同名(看.叫(g[4]).lower(), 底.split()[-1])):
            continue
        有 = [h for h in 表 if h[0] == '量' and h[4] == g[4] and str(h[5]).isdigit()]
        if len(有) == 1 and int(有[0][5]) >= int(g[6]):
            看.弄完了 = {*getattr(看, '弄完了', ()), g[1]}
            出.append([*有[0][:4], f[4], str(int(有[0][5]) - int(g[6])), *有[0][6:]])
    return 出 if len(出) == 1 else []

def _是那群裡的(名: str, 群: str, 看) -> bool:
    import 補空格
    if 名 not in 看.提過 or 看.提過[群].類 not in ('人', '一群人') or 看.提過[名].類 != '人' or (not 看.叫(名)[:1].isupper()):
        return False
    甲, 乙 = (補空格.性別(看.叫(群).lower()), 補空格.性別(看.叫(名)))
    return None in (甲, 乙) or 甲 == 乙

def _每人都有的那個人(f, 看) -> list:
    from 事實_移轉 import 問的
    要 = 問的(看)
    群, 物, 值 = f[3:6] if f[0] == '量' else f[4:7]
    每 = any((是性質(x) and x[1] == '每個' for x in f)) if f[0] == '量' else 看.角色(f).split('·')[0] == '每一個'
    if not 要 or 要[0] != '量' or 要[4] != 物 or (群 not in 看.提過) or (要[3] == 群) or (not str(值).isdigit()) or (not 每) or (要[3] not in 看.提過) or (看.提過[要[3]].類 != '人') or (看.提過[群].類 not in ('人', '一群人')):
        return []
    表 = [h for h in (看.換(g, 看.帳.填) for g in 看.帳.事實) if h[1] != 要[1]]
    if any((g[0] in ('量', '加總', '比較', '比物') and 要[3] in map(str, g[3:]) for g in 表)) or any((g[0] == '移轉' and int(g[2][1:]) < int(f[2][1:]) for g in 表)):
        return []
    if not _是那群裡的(要[3], 群, 看):
        先 = min((g for g in 表 if g[0] == '移轉' and g[5] == 物 and (要[3] in g[3:5])), key=lambda g: int(g[2][1:]), default=None)
        if 看.叫(要[3])[:1].isupper() and (not (先 and 先[4] == 要[3])):
            raise 分不清(題目沒說(f'{看.叫(要[3])} 本來有幾個 {看.叫(物)}，沒說'))
        return []
    新 = ['量', f[1] + '人', f[2], 要[3], 物, str(值)]
    看.抄來源(f, 新, '持有')
    _記(看)['開'].add(f[1])
    return [新]

def _說了哪幾家(f, 看) -> tuple:
    if f[4] not in 看.提過:
        return (0, [])
    頭, 表 = (看.叫(f[4]).lower(), [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and g[1].split('.')[0] != f[1].split('.')[0]])
    if any((g[0] not in ('量', '源') and f[5] in map(str, g[3:]) for g in 表)):
        return (0, [])
    幾 = [int(g[5]) for g in 表 if g[0] == '量' and g[4] == f[4] and str(g[5]).isdigit()]
    們 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5] and (g[3] in 看.提過)}
    是份 = sorted((p for p in 們 if p != f[4] and 看.叫(p).lower().endswith(' ' + 頭)))
    return (幾[0], 是份) if len(幾) == 1 and 0 < len(是份) <= 幾[0] and (len(是份) == len(們)) else (0, [])

def _照說過的那一份(f, 看) -> list:
    from 事實_移轉 import 問的
    表, 頭 = ([看.換(g, 看.帳.填) for g in 看.帳.事實], 看.叫(f[4]).lower())
    是份 = lambda p: p in 看.提過 and p != f[4] and (_同名(看.叫(p), 頭) or 看.叫(p).lower().endswith(' ' + 頭))
    物的 = lambda g: next((w.lower() for 格, _, w in 看.文們(g) if 格 == '物'), '')
    數的 = [g for g in 表 if g[0] == '量' and str(g[5]).isdigit()]
    主的 = lambda g: next((w.lower() for 格, _, w in 看.文們(g) if 格 == '主'), '')
    一份 = lambda g: g[3] == f[4] and 主的(g).endswith(詞形.幹(頭.split()[-1]) or 頭)
    說的 = {g[3]: str(g[5]) for g in 數的 if g[4] == f[5] and (是份(g[3]) or 一份(g))}
    if any((g[3] in 說的 and 物的(g) not in ('', 物的(f)) for g in 數的)):
        return []
    if len({*說的.values()}) > 1:
        raise 分不清('說每一個一樣多，寫的卻不一樣')
    if 說的:
        每 = next(iter(說的.values()))
    else:
        幾, 共 = ([int(g[5]) for g in 數的 if g[4] == f[4]], [int(g[5]) for g in 數的 if g[3] == f[4] and g[4] == f[5]])
        if len(幾) != 1 or len(共) != 1 or 共[0] % 幾[0]:
            return []
        每 = str(共[0] // 幾[0])
    出, 要 = ([[*f[:6], 每]], 問的(看))
    if 說的 and 要 and (要[0] == '量') and (要[4] == f[5]) and 是份(要[3]) and (要[3] not in 說的):
        出 = [['量', *f[1:3], 要[3], f[5], 每]]
        看.抄來源(f, 出[0], '持有')
        _記(看)['開'].add(f[1])
    return 出

def _只說一樣多(f, 看) -> bool:
    return not _說了多少(f[6]) and any((格 == '依' and 'same' in w for 格, _, w in __import__('看表')._文們(看.源們[f[1]])))

def _說了多少(值) -> bool:
    try:
        F(str(值))
        return True
    except ValueError:
        return False

def _一人一份(要, 事們, 看) -> str:
    import 螺旋語 as 語
    if 要[0] != '率' or 要[6] != 'x' or 要[4] not in 看.提過 or (看.提過[要[4]].類 != '人'):
        return ''
    乘的 = {str(d['號']): m for d in 語.取欄(看.帳.行們, '拆') if (m := re.match('值=(\\d+)＝(\\d+)×(\\d+)', str(d['補的'])))}
    買的 = {g[1]: g for g in 事們 if g[0] == '移轉'}
    從 = {f[1] + '錢': f[8] for f in 事們 if f[0] == '率' and len(f) > 8}
    動過 = [g for g in 事們 if g[0] in ('移轉', '取分') and g[5] == 要[5] and (要[4] in g[3:5])]
    人數, 向 = (set(), {g[4] == 要[4] for g in 動過})
    for g in 動過:
        原 = 買的.get(從.get(g[1], g[1]))
        乘 = 原 and 乘的.get(str(_句號(原[1])))
        if g[0] != '移轉' or not 乘 or str(原[6]) != 乘[1]:
            return ''
        人數.add(乘[2])
    有幾人 = {str(f[5]) for f in 看.帳.事實 if f[0] == '量' and f[4] == 要[4]}
    return f"({' + '.join((f'({看.那筆的數(g)})' for g in 動過))}) / {人數.pop()}" if len(人數) == 1 and len(向) == 1 and (人數 == 有幾人) else ''

def _花了多少(付: list, 全: list) -> str:
    是數 = lambda x: re.fullmatch('\\d+(?:[./]\\d+)?', str(x)) is not None
    if 付[0] == '移轉' and 是數(付[6]):
        return str(付[6])
    句, 人, 錢 = (付[1].split('.')[0], 付[3], 付[5])
    有 = [g for g in 全 if g[0] == '量' and g[3] == 人 and (g[4] == 錢)]
    本, 剩 = ([g for g in 有 if g[1].split('.')[0] != 句], [g for g in 有 if g[1].split('.')[0] == 句])
    動 = [g for g in 全 if g is not 付 and g[1] != 付[1] and (g[0] in ('移轉', '取分', '倍', '比較')) and (錢 in map(str, g[3:]))]
    if len(本) != 1 or not 是數(本[0][5]) or 動:
        return ''
    if 付[0] == '取分':
        return f'({本[0][5]} * {付[6]})' if 是數(付[6]) and (not 剩) else ''
    return f'({本[0][5]} - {剩[0][5]})' if len(剩) == 1 and 是數(剩[0][5]) else ''

def _各放各的(處們: list, 事們: list, 看) -> bool:
    地 = {p for p, _ in 處們}
    物 = {o for _, o in 處們}
    格們 = {格 for g in 事們 for 格 in 看.帳格(g)}
    return not any((o in 地 for _, o in 格們)) and all((p in 地 or p == '外' for p, o in 格們 if o in 物))

def _一條多長乘幾條(要, 看) -> str:
    if 要[0] != '率' or 要[4] not in 看.提過 or 要[5] not in 看.提過 or ('x' not in (要[3], 要[6])):
        return ''
    import 換成問的單位 as 換
    長 = [(f[6], k) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '尺寸' and f[3] == 要[4] and (f[4] == '長') and re.fullmatch('[\\d./]+', str(f[6])) and (k := 換.倍(str(f[5]), 看.叫(要[5]).split(' of ')[0]))]
    幾 = ['1'] if 要[6] == 'x' else [f[5] for f in 看.帳.事實 if f[0] == '量' and _句號(f[1]) == _句號(要[1]) and (f[4] == 要[4]) and str(f[5]).isdigit()]
    return f'{幾[0]} * ({長[0][0]}) * ({長[0][1]})' if len(長) == len(幾) == 1 else ''

@登記
class 率(一種):
    說每一個 = True
    名, 是事件, 看同問 = ('率', True, True)
    一個配幾個 = True

    def 補(self, 空, f, 看):
        if 空['代號'] == f[6] and 空['缺'] == '數' and (空['原字'].split('@')[0].lower() in ('a', 'an')):
            return ('1', 'a 就是一個')
        if 空['代號'] == f[4] and 空['缺'] == '誰或什麼':
            人們 = {x.號: x.多 for _, 們 in 看.帳.提到們 for x in 們 if x.類 in ('人', '動物')}
            if len(人們) > 1 or any(人們.values()):
                return (None, f"{空['原字'].split('@')[0]} 是人還是東西，沒說")
            for 句號, 們 in 看.帳.提到們[1:]:
                if (批 := sorted({x.號 for x in 們 if x.多 and x.類 not in ('人', '動物', '錢', '時間', '單位') and (x.號 != f[5])})):
                    return ('+'.join(批), f'句{句號} 說到的那一批')
        return None

    def 挑(self, 空, f, 候, 看):
        if 空['代號'] == f[5] and 空['缺'] == '東西':
            return [x for x in 候 if x[0] != f[4]]
        if 空['代號'] == f[4] and 空['缺'] == '東西' and (not 空['原字']):
            候 = [x for x in 候 if x[0] != 看.帳.填.get(f[5], f[5])]
        if 空['代號'] == f[4] and 空['缺'] == '東西' and 候 and (getattr(看.帳.提過.get(f[5]), '類', '') == '錢') and (非錢 := [x for x in 候 if getattr(看.帳.提過.get(x[0]), '類', '') != '錢']):
            候 = 非錢
        if 空['代號'] != f[4] or not 候 or (not 字表()['代名詞'].get(空['原字'].split('@')[0].lower(), {}).get('好幾個')) or any(('+' in h for h, _ in 候)):
            return 候

        def 是東西(h):
            return h in 看.帳.提過 and h != f[5] and 看.帳.提過[h].多 and (看.帳.提過[h].類 not in ('錢', '時間', '人', '動物'))
        號們, 件們 = ({h for h, _ in 候}, collections.defaultdict(set))
        for g in (看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] in ('移轉', '量')):
            for p, o in 看.帳格(g):
                件們[_句號(g[1]), p, _動(看.源們[g[1]])].update({o} if 是東西(o) and p != '外' else ())
        批們 = {tuple(sorted(們)) for 們 in 件們.values() if len(們) > 1 and 們 & 號們}
        return [('+'.join(next(iter(批們))), '同一句一起說到的那一批')] if len(批們) == 1 and 號們 <= {*next(iter(批們))} | {h for h in 號們 if not 是東西(h)} else 候

    @staticmethod
    def 做的人(f, 看):
        import 補空格
        依 = [(p, w) for 格, p, w in 看.文們(f) if 格 == '依']
        提到 = next((們 for n, 們 in 看.帳.提到們 if n == _句號(f[1])))
        人 = next((x.號 for x in 提到 if any((p == x.位 for p, _ in 依)) and x.類 in ('人', '組織', '動物')), None)
        if 人 is None and (代 := next(((p, w) for p, w in 依 if w.lower() in ('he', 'she', 'they', 'it')), None)):
            空 = {'原字': f'{代[1]}@{代[0]}', '缺': '人', '角': '主'}
            候 = 補空格.分類別(空, 補空格.找人([(n, 們) for n, 們 in 看.帳.提到們 if n < _句號(f[1])]), 看.帳.提過)
            人 = 候[0][0] if len(候) == 1 else None
        return 人

    @staticmethod
    def 後來從他拿到的(人, 物, t, 表, 看) -> set:
        得, 別的 = (set(), set())
        for g in 表:
            if g[0] == '率':
                continue
            收 = {g[4]} if g[0] in ('移轉', '取分') and g[3] == 人 and (g[5] == 物) and (int(g[2][1:]) > int(t[1:])) else set()
            得 |= 收 - {'外'}
            別的 |= {p for p, o in 看.帳格(g) if o == 物} - 收
        return 得 - 別的

    @staticmethod
    def 剛做好的(物, 號, 看) -> str:
        們 = [(g[1], g[5], g[6]) if g[0] == '做量' else (g[1], g[7], g[8]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if (g[0] == '做量' or (g[0] == '配' and str(g[6]) == '1')) and _句號(g[1]) < _句號(號)]
        們 = [x for x in 們 if _末字(str(x[1]).replace('·', ' ')) == _末字(看.叫(物))]
        if len(們) != 1 or not re.fullmatch('\\d+', str(們[0][2])):
            return ''
        _記(看)['分掉的做'].add(們[0][0])
        return str(們[0][2])

    @staticmethod
    def 各箱合起來(物, 號, 有主, 表, 看) -> str:
        箱們 = [g for g in 表 if g[0] in ('量', '裝載') and g[4] == 物 and (g[3] in 有主) and (_句號(g[1]) < _句號(號))]
        if len(有主) < 2 or len(箱們) != len(有主) or any((看.提過.get(p) is None or 看.提過[p].類 in ('人', '動物', '組織') for p in 有主)) or any((g[0] in ('移轉', '取分') for g in 表)) or (not all((re.fullmatch('\\d+', str(g[5])) for g in 箱們))):
            return ''
        _記(看)['重新分'].add(號)
        return str(sum((int(g[5]) for g in 箱們)))

    @staticmethod
    def 本來裝著的(物, 號, 看) -> str:
        前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if _句號(g[1]) < _句號(號)]
        裝著 = [g for g in 前 if g[0] == '率' and g[5] == 物 and re.fullmatch('\\d+', str(g[6])) and (['性質', '上限'] not in g)]
        幾批 = [g for g in 前 if g[0] == '量' and 裝著 and (g[4] == 裝著[0][4]) and re.fullmatch('\\d+', str(g[5]))]
        if len(裝著) != 1 or len(幾批) != 1 or any((g[0] not in ('率', '量', '做') for g in 前)):
            return ''
        _記(看)['重新分'].add(號)
        return str(int(裝著[0][6]) * int(幾批[0][5]))

    def 要等誰(self, f, 等):
        return next((g for g in 等 if g[0] == '率' and (not _開(g)) and (not _開(f)) and (g[5] == f[4]) and (g[4] != f[5])), None)

    @staticmethod
    def 問還要幾個裝(f, 看) -> bool:
        return any((g[0] == '目標' and 'x' in g and (看.換(g, 看.帳.填)[4] == f[4]) for g in 看.帳.事實)) and (not any((g[0] == '目標' and 'x' not in g and (看.換(g, 看.帳.填)[4] == f[4]) for g in 看.帳.事實)))

    @staticmethod
    def 每人都有的那個人(f, 看) -> list:
        return _每人都有的那個人(f, 看)

    @staticmethod
    def 沒說裝幾個的(f, 有們, 說, 名, 看) -> list:
        from 事實_移轉 import 問的
        底, 物, 要 = (f[4], f[5], 問的(看))
        自己 = [g for g in 有們 if _原來哪句(g, 看) == _原來哪句(f, 看) and 說(g)[0] == 底]
        別 = [g for g in 有們 if 說(g)[0] != 底 and 名(說(g)[0]).lower() == f'{名(底)} of {名(物)}'.lower()]
        原句 = _原來哪句(f, 看) if not _原來哪句(f, 看).isdigit() else ''
        寫了每 = any(('每一個' in 查.字的用處(w) for w in ([w.lower() for 格, _, w in 看.文們(f) if 格 == '依'] if not 原句 else 原句.lower().rstrip('.').split())))
        if not 自己 or not 別 or 寫了每:
            return 有們
        誰的 = {p for g in 別 for p in g[3:4 if g[0] == '量' else 5]} - {'外'}
        if 要 and 物 in str(要) and (要[0] != '量' or 要[3] in 誰的 or 看.提過.get(要[3]) is None or (要[3] not in {p for g in 自己 for p in g[3:5]})):
            raise 分不清(題目沒說(f"{(看.叫(sorted(誰的)[0]) if 誰的 else '')} 的 {名(底)} 一個裝幾個 {名(物)} 沒說"))
        return [g for g in 有們 if g not in 別]

    def 變成(self, f, 看):
        if len((次們 := _一個做了幾次(f, 看))) > 1:
            if f[1] != 次們[0][1]:
                return []
            f = [*f[:6], str(sum((F(str(g[6])) for g in 次們))), *f[7:]]
        if '+' in str(f[4]) and (not 看.問):
            if str(f[3])[:1].isdigit():
                raise 分不清('好幾樣東西合起來的錢，各多少沒說')
            出 = [[f[0], f'{f[1]}.{i}' if i else f[1], f[2], f"裡{f[1][1:].replace('.', '0')}0{i}批" if i else f[3], 底, *f[5:]] for i, 底 in enumerate(f[4].split('+'))]
            for g in 出[1:]:
                看.抄來源(f, g, 看.角色(f))
            return 出
        if 看.問 and f[3] == 'x' and (說 := _說了哪幾家(f, 看))[0]:
            if len(說[1]) < 說[0]:
                raise 分不清(題目沒說(f'{看.叫(f[4])} 只說了 {len(說[1])} 個的 {看.叫(f[5])}，別的沒說'))
            新 = ['加總', *f[1:3], 'x', ['部', *(f'{誰}.{f[5]}@{f[2]}' for 誰 in 說[1])]]
            看.抄來源(f, 新, '持有')
            return [新]
        if 看.問 or _開(f) or ['性質', '上限'] in f or self.問還要幾個裝(f, 看):
            return [f]
        if (那人 := _每人都有的那個人(f, 看)):
            return 那人
        if (其中 := _其中幾個的(f, 看)):
            return 其中
        if (['性質', '一樣多'] in f or _只說一樣多(f, 看)) and (定 := _照說過的那一份(f, 看)):
            return 定
        if (每份 := _每一份都點了名(f, 看)):
            新 = ['加總', *f[1:4], ['部', *(f'{誰}.{f[5]}@{f[2]}' for 誰 in 每份)]]
            看.抄來源(f, 新, '持有')
            _記(看)['開'].add(f[1])
            return [新]
        import 事實_容量
        if 事實_容量.問用上幾個(f[4], 看):
            看.旁.append(['率', *f[1:3], f[4], '外', *f[5:7], ['性質', '上限']])
            return []
        import 看表
        import 螺旋語 as 語
        import 拆價
        import 補空格
        號, t, 總, 底, 物, 每 = f[1:7]
        if (另 := _頭一個另計(f[4], f[5], 看)) and f[1] in [g[1] for g in 另]:
            return self._第一張和其他(f, 另, 看)
        if ['性質', '找過'] not in f and (找 := self._找回來的(f, 看)):
            總 = str(F(str(總)) - 找)
            f = [*f[:3], 總, *f[4:], ['性質', '找過']]
        一筆錢 = self._這筆錢買的(f, 看)
        if 一筆錢 and 一筆錢[0][1] != f[1]:
            件 = 一筆錢[1]
            self._要整除(一筆錢[0][3], 每, 底, 看)
            return [['率', 號, t, 一筆錢[0][3], 件[5] if 件[0] == '量' else 件[6], 物, 每, 底, 件[1]]]
        if (花 := self._花在這上面(f, 看)):
            個 = f"未{號[1:].replace('.', '0')}"
            出 = [['率', 號, t, 花[6], 個, 物, 每, 底, 號 + '買'], ['移轉', 號 + '買', _晚的(t, 花[2]), '外', 花[3], 底, 個]]
            看.抄來源(f, 出[1], 'buy')
            self._要整除(花[6], 每, 底, 看)
            if not any(((花[3], 底) in 看.帳格(看.換(g, 看.帳.填)) and g[0] not in ('移轉', '取分') for g in 看.帳.事實)):
                出.append(['量', 號 + '起0', 't0', 花[3], 底, '0'])
                看.抄來源(f, 出[-1], '起始0', '起初')
            return 出

        def 名(o):
            return 看.提過[o].字.lower() if o in 看.提過 else ''

        def 說(g):
            return (g[4], g[5]) if g[0] == '量' else (g[5], g[6])

        def 原本沒有(格, 這時):
            說過 = any((g[0] != '移轉' and 格 in 看.帳格(g) for g in 表 if g[0] not in ('取分', '裝載') and 看.角色(g) != '留著'))
            拿到 = any((g[0] == '移轉' and (g[4], g[5]) == 格 and (int(g[2][1:]) < int(這時[1:])) for g in 表))
            if 說過 or not 拿到 or 格 in _記(看)['有過']:
                return []
            行 = ['量', 號 + '起0', 't0', *格, '0']
            看.抄來源(f, 行, '起始0', '起初')
            _記(看)['有過'].add(格)
            return [行]
        import 是誰的
        表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if not {'x', '-x'} & {str(x) for x in g}]
        表 = [每人的乘開(是誰的.從哪拿(g, 表, 看), 表, 看) if g[0] == '移轉' else g for g in 表]
        if str(總)[:1] not in '0123456789' and any((g[0] == '量' and g[4] == 底 and (str(g[5]) == '1') and (_句號(g[1]) <= _句號(f[1])) for g in 表)) and (not any((g[0] == '量' and g[4] == 底 and str(g[5]).isdigit() and (int(g[5]) > 1) and (_句號(g[1]) <= _句號(f[1])) for g in 表))) and any((x.號 == 底 and x.多 for n, 們 in 看.帳.提到們 if n == int(f[1][1:].split('.')[0]) for x in 們)):
            raise 分不清(f'前面只說一個 {看.叫(底)}，這裡說好幾個，一共幾個沒說')
        有們 = [g for g in 表 if g[0] in ('量', '移轉') and _數得(名(說(g)[0]), 名(底))]
        問的 = {g[1] for g in getattr(看, '同問', ())}
        有們 = [g for g in 有們 if g[1] not in 問的] or 有們
        其餘的 = 反過來那些(f, 看, 表)
        有們 = 其餘的 or 有們
        寫的 = lambda g, 哪格: {w for 格, _, 字 in 看.文們(g) if 格 == 哪格 for w in 字.lower().split()}
        if not 其餘的 and 看.提過[物].類 in _裡面 and (樣 := (寫的(f, '底') & {'full', 'empty'})) and any((not 樣 & 寫的(g, '物') for g in 有們)):
            raise 分不清(f"說的是 {'、'.join(樣)} 的 {名(底)} 才有 {每} 個，那樣的有幾個沒說")
        if not 有們 or (all((g[0] == '移轉' for g in 有們)) and 看.提過[物].類 != '錢'):
            有們 = [g for g in (*getattr(看, '出', ()), *getattr(看, '還沒', ())) if g[0] in ('量', '移轉') and '裡' in g[1] and ('起' not in g[1]) and _數得(名(說(g)[0]), 名(底))] + 有們
        if 看.提過[物].類 == '錢' and 有們 and any(('裡' in g[1] for g in 有們)) and (not (有們 := [g for g in 有們 if '裡' not in g[1] or not self.盒子自己有價(g, 物, f, 看)])):
            return []
        if (哪種 := self.說的是哪種(f, 看, {p for g in 有們 for p in g[3:4 if g[0] == '量' else 5]})):
            全名 = lambda g: 名(說(g)[0]) if ' of ' in 名(說(g)[0]) else next((w.lower() for 格, _, w in 看.文們(g) if 格 == '物' and ' of ' in w), '')
            有們 = [g for g in 有們 if not 全名(g) or any((_數得(全名(g).split(' of ')[-1], w) or _說的是它(全名(g), w) for w in 哪種))]
        if (正 := [g for g in 有們 if 說(g)[0] == 底]):
            種們 = {名(說(g)[0]).removeprefix(名(底) + ' of ') for g in 有們 if 名(說(g)[0]).startswith(名(底) + ' of ')}
            if 種們 - {名(物)}:
                raise 分不清(f'{名(底)} 有好幾種，不知道是不是都算')
            有們 = 有們 if 種們 else 正
        if len(有們) == 1 and str(說(有們[0])[1]) == '1' and (名(說(有們[0])[0]) != 名(底) or 看.提過[物].類 != '錢') and any((格 == '底' and w.lower() != (詞形.幹(w.lower()) or w.lower()) for 格, _, w in 看表._文們(看.源們[f[1]]))):
            raise 分不清(f'{名(底)} 有好幾個，題目只說了 1 個 {名(說(有們[0])[0])}')
        if ['性質', '各份'] in f:
            同伴 = [g for g in 看.帳.事實 if g[0] == '率' and ['性質', '各份'] in g and (_句號(g[1]) == _句號(號)) and (g[4:6] == [底, 物])]
            if (g0 := next((g for g in 同伴 if g[1] != 號), None)):
                if 同伴[0][1] != 號 and g0:
                    return []
            有們 = [g for g in 有們 if 說(g)[0] == 底]
            if len(有們) != 1 or str(說(有們[0])[1]) != str(len(同伴)):
                raise 分不清(f'{名(底)} 有幾個，跟說了幾個裡面的數，對不起來')
            _記(看)['開'].update((g[1] for g in 同伴))
            _記(看)['拆開'].add(底)
            g, 共 = (有們[0], str(sum((F(str(x[6])) for x in 同伴))))
            甲 = [g[0], f'{g[1]}裡{_句號(號)}', g[2], *((g[3], 物) if g[0] == '量' else (g[3], g[4], 物)), 共]
            看.抄來源(g, 甲, _動(看.源們[g[1]]))
            return [甲, *(原本沒有((g[4], 物), g[2]) if g[0] == '移轉' and g[4] != '外' else [])]
        本, 配對, 批 = ([], False, {})
        if (not _只是標價(_句號(號), 看) or 看.提過[物].類 != '錢') and any((int(d['號']) == _句號(號) and f'{拆價.價}=' in d['補的'] for d in _拆的(看))):
            價句們 = {int(d['號']) for d in _拆的(看) if f'{拆價.價}=' in d['補的']}
            n = _句號(號) - 1
            while n in 價句們:
                n -= 1
            原 = next((d['原句'] for d in _拆的(看) if int(d['號']) == _句號(號)))
            同 = {n, *(int(d['號']) for d in _拆的(看) if d['原句'] == 原 and int(d['號']) < _句號(號))}
            本, 分 = ([g for g in 有們 if _句號(g[1]) in 同][-1:], [g for g in 表 if g[0] == '取分' and _數得(名(g[5]), 名(底)) and (_句號(g[1]) in 同)][-1:])
            if 分 and (not 本 or _句號(本[0][1]) < _句號(分[0][1])):
                本 = 分
            拆的 = [d for d in _拆的(看) if d['原句'] == 原]
            段們, 價段 = ({n, *(int(d['號']) for d in 拆的)} - 價句們, {int(d['號']) for d in 拆的} & 價句們)
            件們 = [g for g in 有們 if _句號(g[1]) in 段們]
            是錢 = lambda o: o in 看.提過 and 看.提過[o].類 == '錢'
            價們 = [g[1] for g in 表 if g[0] == '率' and _句號(g[1]) in 價段 and _同名(名(g[4]), 名(底)) and (g[5] == 物 or (not 是錢(g[5]) and (not 是錢(物))))]
            if len(件們) > 1 and len(件們) == len(價們):
                本, 配對 = ([件們[價們.index(號)]], True)
            elif len(件們) > 1 and len(價們) > 1:
                raise 分不清(f'{名(底)} 說了 {len(件們)} 次、每個多少說了 {len(價們)} 次，配不起來')
        elif 看.提過[物].類 != '錢' and len((同盒 := [g for g in 有們 if _句號(g[1]) == _句號(號) and {位 for 格, 位, _ in 看.文們(g) if 格 == '物'} & {位 for 格, 位, _ in 看.文們(f) if 格 == '底'}])) == 1 and (len([g for g in 有們 if _句號(g[1]) == _句號(號)]) > 1 or (len(有們) > 1 and all((any((h[0] == '率' and h[4] == 底 and (_句號(h[1]) == _句號(g[1])) for h in 表)) for g in 有們 if g not in 同盒)))):
            本, 配對 = (同盒, True)
        elif 看.提過[物].類 != '錢' and 號 in (批 := __import__('事實_量').輪流說的(底, 有們, 表)):
            本, 配對 = ([批[號]], True)
        elif 看.提過[物].類 != '錢' and __import__('事實_量').說不出哪一批(底, 有們, 表) and (len((自己那句 := [g for g in 有們 if g[0] == '量' and _句號(g[1]) == _句號(號)])) == 1) and all((sum((1 for g in 有們 if g[0] == '量' and _句號(g[1]) == _句號(r[1]))) == 1 for r in 表 if r[0] == '率' and r[4] == 底)):
            本, 配對 = (自己那句, True)
        elif 看.提過[物].類 != '錢' and __import__('事實_量').說不出哪一批(底, 有們, 表) and (not any((底 in map(str, g) and 'x' in map(str, g) for g in 看.帳.事實))):
            raise 分不清(f'{名(底)} 有好幾批，裡面裝的不一樣，拿走或多出來的是哪一批沒說')
        elif 看.提過[物].類 == '錢' and (看.角色(f) == '每一個' or (看.角色(f) == '合起來' and sum((g[0] == '移轉' and _動(看.源們[g[1]]) in _買 | _賣 for g in 有們)) > 1)) and (len((同句 := [g for g in 表 if g[0] in ('移轉', '取分') and _句號(g[1]) == _句號(號) and (_動(看.源們[g[1]]) in _買 | _賣) and _數得(名(g[5]), 名(底))])) == 1):
            本 = 同句
        if 一筆錢:
            本 = [g for g in 有們 if g[1] == 一筆錢[1][1]]
        elif (值 := self._照賣的價算(f, 看)):
            本, 每 = ([g for g in 有們 if g[1] == 值[0]], 值[1])
        if not 本 and (合 := self.是這個價的(f, 有們, 表, 名, 看)) is not None:
            if not 合:
                return []
            本, 有們 = (合 if len(合) == 1 else [], 合)
        做 = 看.角色(f).split('·')[1:]
        if not 做 and len(有們) == 1 and (說(有們[0])[1] == '1') and any((格 == '總' for 格, _, _ in 看.文們(f))) and any((_同一種箱子(o, 底, 看) for o in 看.提過 if 看.提過[o].類 == '容器')):
            做 = ['put']
        if not 做 and self.是現金的面額(f, 有們, 看):
            做 = ['裝']
        if 做 and len(有們) == 1 and (有們[0][0] == '量') and (__import__('事實_做量').是哪種單位(名(物)) == '時') and re.fullmatch('\\d+(?:/\\d+)?', str(說(有們[0])[1])) and re.fullmatch('\\d+(?:[./]\\d+)?', str(每)) and (人 := self.做的人(f, 看)):
            _記(看)['開'].add(f[1])
            出 = ['做量', 號 + '裡做', t, 人, 做[0], 名(物), str(F(str(說(有們[0])[1])) * F(str(每)))]
            看.抄來源(f, 出, '做', '')
            看.弄完了 = {*getattr(看, '弄完了', ()), 有們[0][1], 號}
            看.記下(f'{有們[0][1]} × {號} 是 {出[6]} {名(物)}', f'算進去 {有們[0][1]} {號}：每一個都做了這麼久')
            return [出]
        if 做 and 看.提過[物].類 != '錢' and (動作類(做[0]) in ('用掉', '交出去', '用錢換出去')):
            raise 分不清(f'每個 {名(底)} {做[0]} 掉 {每} 個，還不會減')
        if (全裝 := next((g for g in 表 if g[0] == '裝載' and 看.源們[g[1]][4] == '全裝' and (_句號(g[1]) == _句號(號)) and (g[4] == 物)), None)):
            import 事實_量
            _記(看)['開'].add(f[1])
            這句 = [g for g in 有們 if _句號(g[1]) == _句號(號)]
            if len(這句) != 1:
                raise 分不清(f'{名(底)} 有幾個，說不準')
            有主 = {p for g in 表 if g[0] in ('量', '移轉') for p, o in 看.帳格(g) if o == 物 and p != 底}
            只放 = {g[3] for g in 表 if g[0] == '移轉' and g[5] == 物} - {g[3] for g in 表 if g[0] == '量' and g[4] == 物} - {g[4] for g in 表 if g[0] == '移轉' and g[5] == 物}
            if 全裝[3] in 只放 and len(有主 - 只放) == 1 and (看.提過.get(next(iter(有主 - 只放))) is not None) and (看.提過[next(iter(有主 - 只放))].類 not in ('人', '動物', '未定')):
                有主 = 有主 - 只放
            他裝的 = any((g[0] == '率' and g[5] == 物 and (_句號(g[1]) < _句號(號)) and any(((全裝[3], g[4]) in 看.帳格(h) for h in 表 if h[0] in ('量', '移轉'))) for g in 表))
            if 全裝[3] not in 有主 and len(有主) == 1 and (not 他裝的):
                全裝 = [*全裝[:3], *有主, *全裝[4:]]
            if 全裝[3] not in 有主 and (幾個 := self.各箱合起來(物, 號, 有主, 表, 看)):
                return [['率', 號, t, 幾個, 說(這句[0])[1], 物, 每, 底, 這句[0][1]]]
            if not 有主 and (幾個 := (self.剛做好的(物, 號, 看) or self.本來裝著的(物, 號, 看))) and (not 事實_移轉.挑剩的(全裝, 看)):
                return [['率', 號, t, 幾個, 說(這句[0])[1], 物, 每, 底, 這句[0][1]]]
            說了 = any((格 == '物' and w.lower() not in ('them', 'it', 'these', 'those', 'they') for 格, _, w in 看.文們(全裝)))
            if not 說了 and len({o for g in 表 if g[0] in ('量', '移轉') and 全裝[3] in g[3:5] for _, o in 看.帳格(g) if o != 底 and (not _同名(名(o), 名(底)))}) > 1:
                raise 分不清('them 是哪一種，不只一種東西')
            return [['率', 號, t, 總, 說(這句[0])[1], 物, 每, 底, 這句[0][1], ['總份', 全裝[3], 物, 全裝[2], *([留[5]] if (留 := 事實_量.其餘以外的(全裝, 看)) else [扣] if (扣 := 事實_移轉.挑剩的(全裝, 看)) else [])]], *(g for 人 in 全裝[3].split('+') for g in 原本沒有((人, 物), f't{int(全裝[2][1:]) + 1}')), *self.跟著盒子走(f, 全裝[3], [g for g in 有們 if _句號(g[1]) > _句號(號)], 表, 說, 看)]
        if 做 and 有們 and (動作類(做[0]) == '放' or '放進' in 看.角色(f)) and (看.提過[物].類 in _裡面 or (看.提過[物].類 == '單位' and any((g[0] == '量' and g[4] == 物 and (_句號(g[1]) < _句號(號) or g[3] == self.做的人(f, 看)) for g in 表)))) and (看.提過[底].類 not in ('錢', _時綱, '人', '動物')):
            人, 說過 = (self.做的人(f, 看), {格 for g in 表 if g[0] != '率' for 格 in 看.帳格(g) if _同名(名(格[1]), 名(物))})
            相近 = any((名(o).split()[-1:] == 名(物).split()[-1:] and o != 物 for g in 表 if g[0] != '率' for _, o in 看.帳格(g)))
            if not 說過 and (not 相近):
                做 = []
            elif 人 and len((裝著 := {p for p, _ in 說過})) == 1 and (人 not in 裝著) and (看.提過.get((桶 := next(iter(裝著)))) is not None) and (看.提過[桶].類 not in ('人', '動物', '組織', '未定')) and ((桶, 物) in 說過) and (len(有們) == 1) and (桶 != 底) and (not _同一種箱子(桶, 底, 看)):
                _記(看)['開'].add(f[1])
                出 = [['率', 號, t, 總, 說(有們[0])[1], 物, 每, 底, 有們[0][1]], ['移轉', 號 + '裡放', t, 桶, 底, 物, 總]]
                看.抄來源(f, 出[1], 做[0])
                return 出 + 原本沒有((桶, 物), t)
            elif 人 and {p for p, _ in 說過} - self.後來從他拿到的(人, 物, t, 表, 看) == {人} and ((人, 物) in 說過) and (len(有們) == 1):
                _記(看)['開'].add(f[1])
                出 = [['率', 號, t, 總, 說(有們[0])[1], 物, 每, 底, 有們[0][1]], ['移轉', 號 + '裡放', t, 人, 底, 物, 總]]
                看.抄來源(f, 出[1], 做[0])
                return 出 + 原本沒有((人, 物), t)
        裝錢 = 做 == ['裝']
        量的 = 看.提過[物].類 == '單位' and ' of ' in 看.提過[物].字
        if (看.提過[物].類 in _裡面 or 裝錢 or 量的 or 一個一個的杯(物, 有們, 看)) and 看.提過[底].類 not in ('錢', _時綱, '人', '動物') and 有們 and (物 != 底) and (裝錢 or not 做):
            有們 = self.沒說裝幾個的(f, 有們, 說, 名, 看)
            全 = 有們
            有們 = 本 if 配對 else self.這一次的(f, 有們, 表, 名, 看)
            種 = {str(g[6]) for g in 表 if g[0] == '率' and _同名(名(g[4]), 名(底)) and (g[5] == 物) and (看.源們[g[1]][4] == 看.角色(f)) and (['性質', '上限'] not in g)}
            人們 = {p for g in 有們 for p in g[3:4 if g[0] == '量' else 5]} - {'外', '那裡'}
            同句說了 = {_原來哪句(g, 看) for g in 表 if g[0] == '率' and _同名(名(g[4]), 名(底)) and (g[5] == 物)}
            if len(種) > 1 and any((g[0] == '移轉' and _原來哪句(g, 看) not in 同句說了 and (g[3] in 人們 or (配對 and g[4] in 人們 and (_句號(g[1]) > _句號(號)))) for g in 全 if g[1] not in {b[1] for b in 批.values()})):
                raise 分不清(f'{名(底)} 有好幾種，動的是哪一種沒說')
            _記(看)['開'].add(f[1])
            if not 有們:
                return []
            出 = []
            for i, g in enumerate(有們):
                份 = f"裡{號[1:].replace('.', '0')}0{i}"
                出.append(['率', f'{號}.{i}' if i else 號, t, 總 if not i else 份, 說(g)[1], 物, 每, 底, g[1]])
                甲 = [g[0], f'{g[1]}裡{_句號(號)}' + ('' if 號.endswith('.1') else '之' + 號.partition('.')[2]), g[2], *((g[3], 物) if g[0] == '量' else (g[3], g[4], 物)), 出[-1][3], *(x for x in g if 是性質(x) and x[1] in ('每個', '共幾個'))]
                看.抄來源(g, 甲, _動(看.源們[g[1]]))
                出.append(甲)
            出 += self.倒空的(f, 有們, 表, 說, 看)
            for g in [g for g in 表 if g[0] == '取分' and g[1] in 看.源們 and _同名(名(g[5]), 名(底)) and ('裡' not in g[1])]:
                if 配對 or len(種) > 1 or any((x[0] in ('量', '移轉', '取分') and x[5 if x[0] != '量' else 4] == 物 and ('裡' not in x[1]) for x in 表)):
                    raise 分不清(f'{名(底)} 拿走了一部分，裡面和外面的 {名(物)} 分不清各剩幾個')
                出.append(['取分', f'{g[1]}裡{_句號(號)}', *g[2:5], 物, *g[6:]])
                看.抄來源(g, 出[-1], _動(看.源們[g[1]]))
            _記(看)['拆開'].update({底, *(說(g)[0] for g in 有們)})
            import 事實_量
            講過 = {格 for g in 表 if g[0] not in ('移轉', '取分') and (not 事實_量.散的(g, 看)) for 格 in 看.帳格(g)}
            有盒 = {(g[3], 物) for g in 出 if g[0] == '量'}
            for k, g in enumerate(list(出)):
                if g[0] in ('移轉', '取分'):
                    for p, o in 看.帳格(g):
                        if (p, o) not in 講過 | 有盒 | _記(看)['有過'] and p not in ('外', g[3]) and ('+' not in p):
                            出.append(['量', f'{g[1]}起{len(出)}', 't0', p, o, '0'])
                            看.抄來源(f, 出[-1], '起始0', '起初')
                            講過.add((p, o))
                    講過.add((g[3], g[5]))
                elif g[0] == '量':
                    if (g[3], g[4]) in 講過 | _記(看)['有過']:
                        if g[3] == '外':
                            raise 分不清(f'{名(物)} 有散的，又有裝在 {名(底)} 裡的，是不是同一批沒說')
                        if 號.endswith('每') and g[2] == 't0':
                            散 = next((x for x in 表 if x[0] == '量' and tuple(x[3:5]) == (g[3], g[4]) and ('裡' not in x[1])), None)
                            if 散 and (not {字.lower() for x in 有們 for 格, _, 字 in 看.文們(x) if 格 == '依'} & {*字表()['又一次的字']}):
                                raise 分不清(f'{看.叫(g[3])} 有 {散[5]} 個 {名(物)}，包不包含 {名(底)} 裡的，沒說')
                            出[k] = [*g[:4], 事實_量.另記(物, 看, '另'), g[5]]
                            看.抄來源(g, 出[k], 看.角色(g))
                            continue
                        出[k] = ['移轉', g[1], g[2] if g[2] != 't0' else 't1', '外', g[3], g[4], g[5]]
                    _記(看)['有過'].add((g[3], g[4]))
            return 出
        if (次們 := self.幾個一組賣(f, 有們, 看)):
            組, 出 = (次們.pop(0), [])
            出.append(['率', 號, t, 總, 說(組)[1], 物, 每, 底, 組[1]])
            for i, g in enumerate(次們, 1):
                份錢 = f"未{號[1:].replace('.', '0')}次{i}"
                出.append(['率', f'{號}.{i}', t, 份錢, 說(g)[1], 物, 每, 底, g[1]])
                買 = _動(看.源們[g[1]]) in _買
                出.append(['移轉', f'{號}.{i}錢', _晚的(t, g[2]), *((動手的(g, 看) or g[4], '外') if 買 else ('外', g[3])), 物, 份錢])
                看.抄來源(g, 出[-1], '付' if 買 else '收')
            return 出
        自己說 = 看.角色(f) == '合起來' and any((_句號(g[1]) == _句號(號) for g in 有們))
        if not 本 and 有們 and (not 自己說) and (泛 := [g for g in 表 if g[0] in ('量', '移轉') and g not in 有們 and 名(底).startswith(名(說(g)[0]) + ' of ')]):
            有們 = 有們 + 泛
        if not 本 and len(有們) > 1 and _只是標價(_句號(號), 看) and (len((付的 := [g for g in 有們 if g[0] == '移轉' and 看.動詞(g) in _買 | _賣])) == 1):
            有們 = 付的
        if not 本 and len(有們) > 1 and (次們 := 整理_單價.每一次都是這個價(f, 有們, 表, 名, 看, _同名, _數得, self.跟錢沒關係)):
            出 = []
            for i, g in enumerate(次們):
                尾, 份錢 = (f'.{i}' if i else '', f"未{號[1:].replace('.', '0')}次{i}" if i else 總)
                出.append(['率', 號 + 尾, t, 份錢, 說(g)[1], 物, 每, 底, g[1]])
                買 = _動(看.源們[g[1]]) in _買
                出.append(['移轉', 號 + 尾 + '錢', _晚的(t, g[2]), *((動手的(g, 看) or g[4], '外') if 買 else ('外', g[3])), 物, 份錢])
                看.抄來源(g, 出[-1], '付' if 買 else '收')
            return 出
        if not 本 and len(有們) > 1 and (self.說了價錢沒人買(f, 有們, 看) or self.問的不是錢(f, 有們, 看)):
            return []
        if not 本 and len(有們) > 1 and all((g[0] == '量' and g[3:6] == 有們[0][3:6] for g in 有們)) and (_原來哪句(有們[-1], 看) == _原來哪句(f, 看)):
            有們 = 有們[:1]
        if not 本 and len(有們) > 1:
            from 概念.交棒 import 同一句說的
            有們 = 同一句說的(f, 有們, 看) or 有們
        if not 本 and len(有們) > 1:
            raise 分不清(f'{名(底)} 講了 {len(有們)} 次，不知道是哪幾個')
        件 = (本 or 有們 or [None])[0]
        if 件 and 件[0] == '移轉' and (件[6] == '全部'):
            件 = ['取分', *件[1:6], '1', '現在']
        份 = 件 if 件 and 件[0] == '取分' else None
        個 = 說(件)[1] if 件 and (not 份) else f"未{號[1:].replace('.', '0')}"
        出 = [['率', 號, t, 總, 個, 物, 每, 底, 件[1] if 件 else '', *([['份', 份[3], 份[5], 份[6], str(取分底時(int(份[2][1:]), 份[7]))]] if 份 else [])]]
        if 份 and 份[3] != '外':
            出 += 原本沒有((份[3], 份[5]), 份[2])
        if 件 and 件[0] in ('移轉', '取分') and (看.提過[物].類 == '錢'):
            動 = _動(看.源們[件[1]])
            if 動 in _買 | _賣 or (動 == 'get' and 本 and (not _說值多少(_句號(號), 看))):
                出.append(['移轉', 號 + '錢', _晚的(t, 件[2]), 動手的(件, 看) or 件[4], 件[3], 物, 總])
                看.抄來源(件, 出[-1], '收' if 動 in _賣 else '付')
        elif 件 and 看.提過.get(底) and (看.提過[底].類 == _時綱):
            依 = [(p, w) for 格, p, w in 看.文們(f) if 格 == '依']
            人 = self.做的人(f, 看)
            向 = next((v for _, w in 依 if (v := _方向(w.lower()))), None)
            if 人 and 向 in ('得', '失'):
                出.append(['移轉', 號 + '次', t, *(('外', 人) if 向 == '得' else (人, '外')), 物, 總])
                看.抄來源(f, 出[-1], next((r['原形'] for _, w in 依 if (r := 詞形.查動詞(w.lower()))), '每'))
        return 出

    @staticmethod
    def 盒子自己有價(件, 錢, f, 看) -> bool:
        全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        外 = next((g for g in 全 if g[1] == 件[1].partition('裡')[0] and g[0] in ('移轉', '取分')), None)
        if not 外:
            return False
        價們 = [g for g in 全 if g[0] == '率' and g[1] != f[1] and (g[4] == 外[5]) and (g[5] == 錢) and ('x' not in g)]
        誰的 = lambda 價: [g for g in 全 if g[0] in ('移轉', '取分') and g[5] == 外[5] and (_原來哪句(g, 看) == _原來哪句(價, 看))]
        return any((外 in (買 := 誰的(g)) or not 買 for g in 價們))

    @staticmethod
    def _第一張和其他(f, 另: list, 看) -> list:
        買們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '移轉' and _動(看.源們[g[1]]) in _買 | _賣 and (g[5] in 看.提過) and (_末字(看.叫(g[5])) == _末字(看.叫(f[4])))]
        if not 買們 or f[1] != 另[0][1]:
            return []
        if len(買們) > 1 or not re.fullmatch('[1-9]\\d*', str(買們[0][6])):
            raise 分不清('買了幾張、第一張是哪一張，沒說清楚')
        件 = 買們[0]
        總 = _第一張加其他(另, 件[6])
        出 = ['移轉', f[1] + '錢', _晚的(f[2], 件[2]), 動手的(件, 看) or 件[4], 件[3], f[5], 總]
        看.抄來源(件, 出, '收' if _動(看.源們[件[1]]) in _賣 else '付')
        return [['率', f[1], f[2], 總, 件[6], f[5], f"未{f[1][1:].replace('.', '0')}均", 件[5], 件[1]], 出]

    @staticmethod
    def _找回來的(f, 看):
        if 看.角色(f) != '合起來' or not re.fullmatch('\\d+(?:\\.\\d+)?', str(f[3])):
            return 0
        全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        買 = [g for g in 全 if g[0] == '移轉' and g[3] == '外' and (g[5] == f[4]) and (_句號(g[1]) == _句號(f[1])) and any((格 == '依' and 看.原形(字) == 'pay' for 格, _, 字 in 看.文們(g)))]
        找們 = [g for g in 全 if g[0] == '找錢' and 買 and (g[3] == 買[0][4]) and (g[4] == f[5]) and re.fullmatch('\\d+(?:\\.\\d+)?', str(g[6]))]
        if not 找們:
            return 0
        付過 = [g for g in 全 if g[0] == '移轉' and g[3] == '外' and (g[4] == 買[0][4]) and any((格 == '依' and 看.原形(字) == 'pay' for 格, _, 字 in 看.文們(g)))]
        if len(找們) > 1 or len(付過) > 1 or any((re.fullmatch('[\\d.]+', str(g[5])) for g in 找們)) or (F(str(找們[0][6])) >= F(str(f[3]))):
            raise 分不清('找回來的錢是哪一次付的，沒說清楚')
        return F(str(找們[0][6]))

    def _這筆錢買的(self, f, 看) -> tuple:
        是數 = lambda x: str(x)[:1].isdigit()
        if 看.問 or f[4] not in 看.提過 or f[5] not in 看.提過 or (看.提過[f[5]].類 != '錢'):
            return ()
        表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if not {'x', '-x'} & {str(x) for x in g}]
        價 = [g for g in 表 if g[0] == '率' and g[4:6] == 看.換(f, 看.帳.填)[4:6]]
        整, 單 = ([g for g in 價 if 是數(g[3]) and (not 是數(g[6]))], [g for g in 價 if 是數(g[6]) and (not 是數(g[3]))])
        沒寫 = [g for g in 表 if g[0] == '量' and g[4] == f[4] and str(g[5]).startswith('k') or (g[0] == '移轉' and g[5] == f[4] and str(g[6]).startswith('k'))]
        if not len(整) == len(單) == len(沒寫) == 1 or len(價) != 2:
            return ()
        同句 = [沒寫[0], *(g for g in 表 if g[0] in ('移轉', '取分') and _句號(g[1]) == _句號(單[0][1]))]
        動們 = [*(_動(看.源們[g[1]]) for g in 同句), *(r['原形'] for 格, _, w in 看.文們(單[0]) if 格 == '依' and (r := 詞形.查動詞(w.lower())))]
        向 = {'買' if 動 in _買 else '賣' for 動 in 動們 if 動 in _買 | _賣}
        return (整[0], 沒寫[0]) if len(向) < 2 else ()

    def _照賣的價算(self, f, 看) -> tuple:
        是數 = lambda x: str(x)[:1].isdigit()
        表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if not {'x', '-x'} & {str(x) for x in g}]
        f = 看.換(f, 看.帳.填)
        價 = [g for g in 表 if g[0] == '率' and g[4:6] == f[4:6]]
        值 = [g for g in 表 if g[0] == '量' and g[4] == f[4]]
        賣 = [g for g in 表 if g[0] == '移轉' and g[5] == f[4] and (_動(看.源們[g[1]]) in _賣) and 是數(g[6])]
        if len(價) != 2 or not all((是數(g[3]) and (not 是數(g[6])) for g in 價)) or len(值) != 1 or (len(賣) != 1) or (not str(值[0][5]).startswith('k')) or (看.提過.get(f[5]) is None) or (看.提過[f[5]].類 != '錢'):
            return ()
        賣價 = [g for g in 價 if _句號(賣[0][1]) <= _句號(g[1]) <= _句號(賣[0][1]) + 1]
        if len(賣價) != 1:
            return ()
        return ((賣 if 賣價[0][1] == f[1] else 值)[0][1], 賣價[0][6])

    @staticmethod
    def _要整除(總, 每, 底, 看):
        from fractions import Fraction
        if 看.提過[底].類 not in ('單位', _時綱) and (Fraction(str(每)) == 0 or (Fraction(str(總)) / Fraction(str(每))).denominator != 1):
            raise 分不清(f'{總} 元、一個 {每} 元，{看.叫(底)} 不會剛好是整數')

    def _花在這上面(self, f, 看) -> list:
        if 看.問 or f[4] not in 看.提過 or 看.提過.get(f[5]) is None or (看.提過[f[5]].類 != '錢') or (not str(f[6])[:1].isdigit()) or str(f[3])[:1].isdigit():
            return []
        表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if not {'x', '-x'} & {str(x) for x in g}]
        f = 看.換(f, 看.帳.填)
        花 = [g for g in 表 if g[0] == '移轉' and g[4] == '外' and (g[5] == f[5]) and str(g[6])[:1].isdigit() and any((格 == '依' and any((x.號 == f[4] and x.位 <= 位 < x.位 + len(x.字) + 2 for n, 們 in 看.帳.提到們 if n == _句號(g[1]) for x in 們)) for 格, 位, _ in 看.文們(g)))]
        別 = [g for g in 表 if g[0] == '率' and g[1] != f[1] and (g[4] == f[4]) or (g[0] == '移轉' and g[5] == f[4] and (_動(看.源們[g[1]]) in _買 | _賣))]
        return 花[0] if len(花) == 1 and (not 別) else []

    @staticmethod
    def 不是貨(字: str) -> bool:
        import 補空格
        import 共用線_分份
        from 常識 import 集合
        return 補空格.是地方(字.lower()) or _末字(字) in 共用線_分份._表['基']['貨幣'] or 集合.屬於(_末字(字), 'person', 用候選=False).get('值') == 1

    def 說的是哪種(self, f, 看, 做事的) -> list:
        from 基本 import 查
        袋 = 看.提過.get(f[4]) is not None and 看.提過[f[4]].類 != '單位'
        if 看.提過.get(f[4]) is None or (袋 and 看.提過[f[5]].類 != '錢') or 看.角色(f) != '每一個':
            return []
        if 袋 and ' of ' not in 看.提過[f[4]].字 and (底全 := next((w for 格, _, w in 看.文們(f) if 格 == '底' and ' of ' in w), '')):
            return [底全.lower().split(' of ')[-1]]
        依位 = {p for 格, p, _ in 看.文們(f) if 格 == '依'}
        們 = next((們 for n, 們 in 看.帳.提到們 if n == _句號(f[1])), [])
        if (頭 := next((w for 格, p, w in 看.文們(f) if 格 == '依' and p == 0 and (w.lower() not in {*查.用處的字('每一個'), *查.用處的字('一個'), *數詞.個})), '')) and (not any((x.位 == 0 for x in 們))):
            return [頭.lower()]
        全 = {p: w for 格, p, w in 看.文們(f) if 格 == '依' and ' of ' in w}
        return [全.get(x.位, x.字).lower() for x in 們 if x.位 in 依位 and x.號 not in {f[4], f[5], *做事的} and (x.類 not in ('錢', '單位', _時綱)) and (not (袋 and x.類 in ('人', '組織'))) and (not self.不是貨(全.get(x.位, x.字)))]

    @staticmethod
    def 跟錢沒關係(g, 看) -> bool:
        return g[0] == '量' or (g[0] == '移轉' and ('外' not in g[3:5] and '全部' not in g or (g[4] == '外' and 動作類(_動(看.源們[g[1]])) in ('用掉', '交出去'))))

    def 說了價錢沒人買(self, f, 有們, 看) -> bool:
        return 看.提過[f[5]].類 == '錢' and 看.角色(f) == '每一個' and all((self.跟錢沒關係(g, 看) and _動(看.源們[g[1]]) not in _買 | _賣 for g in 有們))

    def 問的不是錢(self, f, 有們, 看) -> bool:
        問 = 事實_移轉.問的(看)
        if 問 and 問[0] == '率':
            return 問[6] == 'x' and 問[5] == f[5] and bool(re.fullmatch('[\\d.]+', str(f[6])))
        物們 = [o for _, o in 看.帳格(問)] if 問 and 問[0] in ('量', '移轉') else []
        return bool(物們) and 看.提過[f[5]].類 == '錢' and all((o in 看.提過 and 看.提過[o].類 != '錢' for o in 物們)) and all((re.fullmatch('[\\d./]+', str(g[5] if g[0] == '量' else g[6])) for g in 有們))

    def 幾個一組賣(self, f, 有們, 看) -> list:
        if 看.提過[f[5]].類 != '錢' or 看.角色(f) not in ('整筆', '合起來') or (not str(f[3])[:1].isdigit()) or str(f[6])[:1].isdigit():
            return []
        組 = [g for g in 有們 if g[0] == '量' and _句號(g[1]) == _句號(f[1]) and (看.角色(g) in ('有這麼多', '持有', '定價')) and (看.帳.填.get(g[3], g[3]) == '那裡')]
        問 = 事實_移轉.問的(看)
        問的 = [g for g in 有們 if 問 and g[0] == '量' and (_句號(g[1]) == _句號(問[1]))]
        次 = [g for g in 有們 if g not in 組 + 問的]
        return [*組, *次] if len(組) == 1 and (次 or 問的) and all((g[0] == '移轉' and (_動(看.源們[g[1]]) in _買 and g[3] == '外' or (_動(看.源們[g[1]]) in _賣 and g[4] == '外')) for g in 次)) else []

    def 沒人付錢(self, 人, 價們, 事們, 名, 看) -> bool:
        她的 = [g for g in 事們 if g[0] in ('量', '移轉') and 人 in g[3:5] and any((_同名(名(g[4] if g[0] == '量' else g[5]), 名(f[7])) for f in 價們))]
        if not 她的 or any((g[0] in ('移轉', '取分', '做') and ((動 := _動(看.源們[g[1]])) in _買 | _賣 | _付錢 | 動作是('拿去結帳') or (動 in _收錢 and any((x in 看.提過 and 看.提過[x].類 == '錢' for x in g[3:6] if isinstance(x, str))))) for g in 事們 if g[1] in 看.源們)):
            return False
        return all((看.角色(f) == '每一個' and int(f[1][1:].split('.')[0]) < min((_句號(g[1]) for g in 她的)) for f in 價們))

    def _定價們(self, f, 表, 名, 看) -> list:
        import 拆價
        import 螺旋語 as 語
        成交 = {_句號(g[1]) for g in 表 if g[0] in ('移轉', '取分') and _動(看.源們[g[1]]) in _買 | _賣} | {int(d['號']) for d in 語.取欄(看.帳.行們, '拆') if f'{拆價.價}=' in d['補的']}
        做事的 = {p for g in 表 if g[0] == '移轉' for p in g[3:5]}
        是哪種 = self.說的是哪種(f, 看, 做事的)
        return [g for g in 表 if g[0] == '率' and g[5] == f[5] and (看.角色(g) == '每一個') and _同名(名(g[4]), 名(f[4])) and (_句號(g[1]) not in 成交) and (self.說的是哪種(g, 看, 做事的) == 是哪種)]

    def 是這個價的(self, f, 有們, 表, 名, 看) -> list | None:
        import 螺旋語 as 語
        if 看.提過[f[5]].類 != '錢' or 看.角色(f) != '每一個':
            return None
        定價 = self._定價們(f, 表, 名, 看)
        原句 = {int(d['號']): d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
        自價 = {原句.get(_句號(g[1]), _句號(g[1])) for g in 表 if g[0] == '率' and g[5] == f[5] and _同名(名(g[4]), 名(f[4])) and (g not in 定價)}
        另談 = [g for g in 有們 if g[0] == '移轉' and 原句.get(_句號(g[1]), _句號(g[1])) in 自價]
        有們 = [g for g in 有們 if g not in 另談]
        if f[1] not in {g[1] for g in 定價} or (len(定價) < 2 and (not 另談)):
            return None
        if self.問的不是錢(f, 有們, 看):
            return []

        def 何時何地(g) -> tuple:
            return (看.哪天(g), 看.在哪(g))
        出 = []
        for g in 有們:
            if g[0] != '移轉' or _動(看.源們[g[1]]) not in _買 | _賣:
                continue
            次, 價們 = (何時何地(g), [(p, 何時何地(p)) for p in 定價])
            價們 = [(p, 條) for k, (p, 條) in enumerate(價們) if not any((str(q[6]) == str(p[6]) and 件 == 條 for q, 件 in 價們[:k]))]
            合 = [p for p, 條 in 價們 if any(條) and all((x <= y for x, y in zip(條, 次)))]
            if not 合 and all((y for _, 條 in 價們 for x, y in zip(條, 次) if x)):
                合 = [p for p, 條 in 價們 if not any(條)]
            if len(合) != 1:
                raise 分不清(題目沒說(f'{看.叫(f[4])} 說了 {len(價們)} 種價錢，{_動(看.源們[g[1]])} 的那次是哪一種'))
            出 += [g] if 合[0][1] == f[1] else []
        return 出

    @staticmethod
    def 倒空的(f, 有們, 表, 說, 看) -> list:
        號, t, 物, 每, 底 = (f[1], f[2], f[5], f[6], f[4])
        空字 = _倒空字()
        空們 = [(g[1], g[2], g[6]) for g in 表 if g[0] == '份' and g[4] == 底 and (看.原形(str(g[5]).lower()) in 空字)]
        空們 += [(g[1], g[2], g[6]) for g in 表 if g[0] == '做量' and 看.原形(str(g[4])) in 空字 and (看.原形(str(g[5]).lower()) == 看.原形(看.叫(底).lower()))]
        if not 空們:
            return []
        本 = [g for g in 有們 if g[0] == '量']
        同句 = [g for g in 本 if g[1].split('.')[0] == f[1].split('.')[0]]
        if len(同句) == 1 and len(本) == 2 == len(有們) and (len(空們) == 1) and all((str(x).isdigit() for x in (空們[0][2], *(說(g)[1] for g in 本)))) and (int(說(同句[0])[1]) + int(空們[0][2]) == sum((int(說(g)[1]) for g in 本 if g not in 同句))):
            return []
        if len(有們) != 1 or len(本) != 1 or len(空們) != 1 or (not all((str(x).isdigit() for x in (空們[0][2], 說(本[0])[1])))) or (int(空們[0][2]) > int(說(本[0])[1])):
            raise 分不清(f'倒空的那幾個 {看.叫(底)} 是哪幾個，說不準')
        源號, 時, 幾 = 空們[0]
        份 = f"裡{號[1:].replace('.', '0')}空"
        出 = [['率', f'{號}.空', t, 份, 幾, 物, 每, 底, 源號], ['移轉', f'{源號}裡空', 時, 本[0][3], '外', 物, 份]]
        看.抄來源(f, 出[0], '每一個')
        看.抄來源(f, 出[1], '倒空')
        return 出

    @staticmethod
    def 跟著盒子走(f, 誰, 後來, 表, 說, 看) -> list:
        號, t, 物, 每, 底 = (f[1], f[2], f[5], f[6], f[4])
        出, 講過 = ([], {格 for g in 表 if g[0] not in ('移轉', '取分', '裝載') for 格 in 看.帳格(g)} | {(誰, 物)})
        for i, g in enumerate(後來, 1):
            if g[0] != '移轉' or g[3] not in (誰, '那裡', '外') or g[4] == 誰 or (g[3] == g[4]):
                raise 分不清(f'後來那幾個 {看.叫(底)} 裡面有幾個 {看.叫(物)}，沒說')
            份, 動 = (f"裡{號[1:].replace('.', '0')}0{i}", _動(看.源們[g[1]]))
            出 += [['率', f'{號}.{i}', t, 份, 說(g)[1], 物, 每, 底, g[1]], ['移轉', f'{g[1]}裡{_句號(號)}', g[2], 誰, g[4], 物, 份]]
            看.抄來源(f, 出[-2], '每一個')
            看.抄來源(g, 出[-1], 動)
            if g[4] != '外' and (g[4], 物) not in 講過:
                出.append(['量', f'{g[1]}裡起{i}', 't0', g[4], 物, '0'])
                看.抄來源(f, 出[-1], '起始0', '起初')
                講過.add((g[4], 物))
        return 出

    def 是現金的面額(self, f, 有們, 看) -> bool:
        from 事實_移轉 import _問的
        要 = _問的(看)
        return bool(要) and 要[0] == '量' and any((o == f[5] for _, o in 看.帳格(要))) and (f[4] in 看.提過) and 是現金(詞形.幹(看.提過[f[4]].字.lower().split()[-1]) or 看.提過[f[4]].字.lower().split()[-1]) and (not any((g[0] == '移轉' and _動(看.源們[g[1]]) in _買 | _賣 for g in 有們)))

    def 這一次的(self, f, 有們, 表, 名, 看) -> list:
        if _只說一樣多(f, 看):
            return []
        同 = [g for g in 表 if g[0] == '率' and _同名(名(g[4]), 名(f[4])) and (g[5] == f[5]) and (['性質', '上限'] not in g) and (not _只說一樣多(g, 看)) and (看.源們[g[1]][4] == 看.角色(f))]
        自己的 = lambda r: [g for g in 有們 if _句號(g[1]) == _句號(r[1])]
        if 自己的(f) and any((g[0] == '率' and _同名(名(g[4]), 名(f[4])) and (g[5] != f[5]) and (_句號(g[1]) != _句號(f[1])) and 自己的(g) and (看.源們[g[1]][4] == 看.角色(f)) for g in 表)):
            return 自己的(f)
        if len({('' if re.fullmatch('空\\d+|k\\d+', str(g[3])) else g[3], str(g[6])) for g in 同}) <= 1:
            return 有們 if not 同 or 同[0][1] == f[1] else []
        i = next((k for k, g in enumerate(同) if g[1] == f[1]))
        上, 這 = (_句號(同[i - 1][1]) if i else -1, _句號(f[1]))
        末 = i == len(同) - 1
        中 = [g for g in 有們 if 上 < _句號(g[1]) and (_句號(g[1]) <= 這 or 末)]
        if not 中:
            raise 分不清(f'{名(f[4])} 裡有幾個講了兩種')
        return 中

    def 整理(self, 事們, 要, 看):
        if (重分 := [g for g in 事們 if g[1] in _記(看)['重新分'] and 要[0] == '率' and (g[7] == 要[4]) and (not _問一開始(看))]):
            事們 = [g for g in 事們 if _句號(g[1]) >= _句號(重分[-1][1]) or 要[4] not in g]
        if (湊 := __import__('事實_裝剩').湊得起(要, 看)) and 湊[2] is None:
            return ([f for f in 事們 if f[0] == '量' and str(f[5]) == str(湊[0]) or (f[0] == '移轉' and str(f[6]) == str(湊[0]))], 要)
        import 事實_各群
        import 幾種加起來
        import 換成元
        import 螺旋語 as 語
        if (全 := 事實_各群.合(要, 看)):
            return ([['量', 要[1] + '各群', 't0', 要[3], 要[4], 全]], 要)
        事們, 要 = 幾種加起來.每份裡的一種(事們, 要, 看)
        if 要[0] == '量' and '合計' in 看.問法 and ('剩下' not in 看.問法) and (not any((格 in ('主', '在') for 格, _, _ in 看.文們(要)))):
            from 事實_加總 import 只差樣子
            在哪 = lambda 算: dict.fromkeys(((p, o) for g in 事們 if g[0] in ('量', '移轉') and '裡' in g[1] and ('起' not in g[1]) for p, o in 看.帳格(g) if o in 看.提過 and 算(o) and (p != '外')))
            別處 = {p for p, _ in 在哪(lambda o: o == 要[4])} - {要[3]}
            全處 = [*在哪((算它 := (lambda o: o == 要[4] or 只差樣子(看.叫(o), 看.叫(要[4])))))]
            全處 += [格 for 格 in dict.fromkeys((格 for g in 事們 if 全處 and g[0] == '量' and str(g[5]).isdigit() for 格 in 看.帳格(g))) if 格 not in 全處 and 格[1] in 看.提過 and 算它(格[1]) and (格[0] in 看.提過) and (看.提過[格[0]].類 in ('容器', '物品'))]
            比出來 = [(g[3], g[5]) for g in 事們 if g[0] == '比較' and '事' not in 性質(g) and (g[3] in 看.提過) and (g[5] in 看.提過) and 算它(g[5]) and (g[4] in {p for p, _ in 全處}) and (g[3] not in {p for p, _ in 全處})]
            全處 += 比出來
            這裡有 = any(((要[3], 要[4]) in 看.帳格(g) for g in 事們))
            if len({p for p, _ in 全處}) > 1 and len({p for p, _ in 全處}) == len(全處) and (not 這裡有 or 要[3] in {p for p, _ in 全處}) and _各放各的(全處, 事們, 看):
                要 = ['加總', 要[1], 要[2], 'x', ['部', *(f'{p}.{o}@{要[2]}' for p, o in 全處)]]
            elif len(別處) == 1 and (not 這裡有):
                要 = [*要[:3], *別處, *要[4:]]
            elif 別處:
                raise 分不清(f'{看.叫(要[4])} 在好幾個地方，還不會一起加')
        尾 = lambda o: 看.叫(o).lower().split()[-1].rstrip('s') if len(看.叫(o).split()) > 1 and ' of ' not in 看.叫(o) else ''
        for r in [g for g in 事們 if _開(g) and g[7] in 看.提過 and any((o == g[5] for _, o in 看.帳格(要))) and (self.問的箱子(要, 看) != (g[7], g[5]))]:
            另 = next((o for g in 看.帳.事實 if g[0] in ('量', '移轉') for _, o in 看.帳格(g) if o in 看.提過 and o != r[7] and 尾(o) and (尾(o) == 尾(r[7])) and (not any((h[0] == '率' and h[4] == o for h in 看.帳.事實)))), None)
            if 另 and 看.提過[r[5]].類 in _裡面:
                raise 分不清(題目沒說(f'{看.叫(另)} 有沒有裝 {看.叫(r[5])}，沒說'))
        for r in [g for g in 事們 if _開(g) and g[7] in 看.提過 and (g[5] in 看.提過) and (看.提過[g[5]].類 != '錢')]:
            if (另 := next((g[5] for g in 看.帳.事實 if g[0] in ('移轉', '取分') and g[5] in 看.提過 and (g[5] != r[7]) and 看.叫(g[5]).lower().endswith(' ' + 看.叫(r[7]).lower()) and (' of ' not in 看.叫(g[5]))), None)):
                raise 分不清(f'{看.叫(另)} 是不是前面說的 {看.叫(r[7])}，沒接上')
        for r in 事們:
            全 = next((x for x in r if isinstance(x, list) and x[0] == '總份'), None) if _開(r) else None
            if 全 and self.問分剩的(要, r, 全, 看):
                return ([*[g for g in 事們 if g is not r], ['整除', f'{要[1]}分剩', f't{看.現}', f'{全[1]}.{全[2]}@{全[3]}', str(r[4]), 'k9811', 'k9812', 'k9813', None]], 要)
            if 全 and len(全) > 4 and ((全[1], r[5]) in 看.帳格(要)) and (要[2] != 't0'):
                raise 分不清(f'裝進 {看.叫(r[7])} 的 {看.叫(r[5])} 還算不算手上的，沒說')
            放的 = _開(r) and (not 全) and (not __import__('事實_裝剩').湊得起(要, 看)) and re.fullmatch('\\d+', str(r[3])) and any((格 == '總' for 格, _, _ in 看.文們(r))) and any((格 == '依' and w.lower() not in ('equally', 'evenly') for 格, _, w in 看.文們(r)))
            if 放的 and any((o == r[5] and p not in ('外', '那裡', r[7]) and _是放的人(p, r, 看) for p, o in 看.帳格(要))) and any((g[0] in ('量', '移轉') and '裡' not in g[1] and (_句號(g[1]) != _句號(r[1])) and any(((p, r[5]) in 看.帳格(要) for p, o in 看.帳格(g) if o == r[5])) for g in 看.帳.事實)):
                raise 分不清(f'放進 {看.叫(r[7])} 的 {看.叫(r[5])} 還算不算他的，沒說')
            if 全 and r[7] in 看.提過 and (看.提過[r[7]].類 in ('人', '動物')) and ((全[1], r[5]) in 看.帳格(要)):
                raise 分不清(f'{看.叫(r[5])} 分給 {看.叫(r[7])} 了，原來那個人還有沒有，沒說')
            if 全 and any((o == r[5] for _, o in 看.帳格(要))) and any((g[0] == '取分' and g[5] == r[7] and (_句號(g[1]) > _句號(r[1])) for g in 看.帳.事實)):
                raise 分不清(f'{看.叫(r[5])} 分進 {看.叫(r[7])} 以後，{看.叫(r[7])} 又動過，裡面的還不會跟著算')
        for r in [g for g in 事們 if _開(g) and '.' not in g[1].partition('.')[2] and (g[5] in 看.提過) and (看.提過[g[5]].類 != '錢')]:
            n = _句號(r[1])
            件們 = [g for g in 看.帳.事實 if g[0] in ('量', '移轉') and (g[4] if g[0] == '量' else g[5]) == r[7]]
            同句 = {_句號(g[1]) for g in 件們} & {n, *(int(d['號']) for d in 語.取欄(看.帳.行們, '拆') if d['原句'] in {e['原句'] for e in 語.取欄(看.帳.行們, '拆') if int(e['號']) == n})}
            有率 = {_句號(g[1]) for g in 看.帳.事實 if g[0] == '率' and g[4] == r[7] and (g[5] == r[5])}
            if 同句 and len(有率) == 1 and any((o == r[5] for _, o in 看.帳格(要))) and any((g[0] == '移轉' and g[3] == '外' and (_句號(g[1]) > max(同句 | 有率)) for g in 件們)):
                raise 分不清(f'後來那幾個 {看.叫(r[7])} 一個裝多少，沒說')
        事們 = 換成元.換(事們, 要, 看)
        開 = _記(看)['拆開']
        問們 = {o for _, o in 看.帳格(要) if o in 看.提過}
        if any((看.提過[o].類 == '錢' for o in 問們)):
            return (事們, 要)
        if not 開 or not 問們 or 問們 & 開 or any((看.叫(o).lower().startswith(看.叫(問).lower() + ' of ') for o in 開 for 問 in 問們)):
            return (事們, 要)
        return ([g for g in 事們 if not (g[0] in ('量', '移轉') and (g[4] if g[0] == '量' else g[5]) in 開)], 要)

    @staticmethod
    def 問分剩的(要, r, 全, 看) -> bool:
        if 要[0] != '量' or 要[2] == 't0' or (要[3], 要[4]) != (全[1], r[5]) or (not re.fullmatch('\\d+', str(r[4]))) or (r[7] not in 看.提過):
            return False
        if 看.提過[r[7]].類 not in ('人', '動物') and (not ('剩下' in 看.問法 and (not any((格 in ('主', '在') for 格, _, _ in 看.文們(要)))))):
            return False
        return any((格 == '依' and w.lower() in ('equally', 'evenly') for 格, _, w in 看.文們(r))) and (not any((g[0] in ('量', '移轉', '取分') and _句號(g[1]) > _句號(r[1]) and ('x' not in map(str, g)) for g in 看.帳.事實)))

    @staticmethod
    def 問的箱子(要, 看):
        箱, 物 = (要[3], 要[4]) if 要[0] == '量' else (要[4], 要[5]) if 要[0] == '移轉' else ('', '')
        if 要[0] == '量' and 箱 in 看.提過 and (看.提過[箱].類 in ('人', '動物', '組織')) and any((x.號 == 箱 and x.多 for x in 看.帳.提到們[0][1])):
            return (箱, 物)
        return (箱, 物) if 箱 in 看.提過 and 看.提過[箱].類 in ('容器', '物品') else None

    @staticmethod
    def 是他放的(要, 號, 看) -> bool:
        if 要[0] != '移轉' or 要[3] == '外':
            return True
        from 基本 import 查
        問 = 看.提過[要[3]].字.lower() if 要[3] in 看.提過 else ''
        放 = [w.lower() for 格, _, w in 看.文們(['率', 號]) if 格 == '依' and w.lower() not in 查.用處的字('每一個')]
        if all((w in ('he', 'she', 'they') for w in 放)):
            return len({x.號 for _, 們 in 看.帳.提到們 for x in 們 if x.類 == '人'}) == 1
        return bool(問) and any((w == 問 or w.endswith(' ' + 問) or 問.endswith(' ' + w) for w in 放))

    def 沒算到(self, f, 要, 看):
        if f[1] in __import__('整理_那堆').用來算(看):
            return None
        f = 看.換(f, 看.帳.填)
        if f[4] in 看.提過 and 看.提過[f[4]].類 == _時綱 and any((g[0] == '做率' and 'x' not in map(str, g) and (g[5].lower().rstrip('s') == 看.叫(f[4]).lower()) for g in 看.帳.事實)):
            return f'每 {看.叫(f[4])} 多少，又說了一天做幾 {看.叫(f[4])}，這樣寫的還不會接'
        問錢 = any((o in 看.提過 and 看.提過[o].類 == '錢' for _, o in 看.帳格(要)))
        if not any((g[1] == f[1] + '裡放' for g in 看.事們)) and '·' in 看.源們[f[1]][4] and (要[0] == '量') and (要[3] in 看.提過) and (看.提過[要[3]].類 in ('容器', '物品')) and (要[3] not in (f[4], *f[7:8])) and (f[5] in 看.提過) and (看.提過[f[5]].類 == '單位') and (要[4] in 看.提過) and (看.提過[要[4]].類 == '單位'):
            return f"{看.叫(f[5])} 是從哪裡 {看.源們[f[1]][4].split('·')[1]} 出來的，沒說"
        import 拆價
        import 螺旋語 as 語
        n = _句號(f[1])
        標著 = any((格 == '依' and 看.原形(字.lower()) == 'cost' for 格, _, 字 in 看.文們(f)))
        同 = set() if 標著 else {n, n - 1} if not _只是標價(n, 看) and any((int(d['號']) == n and f'{拆價.價}=' in d['補的'] for d in _拆的(看))) else {n}
        if 問錢 and '裝' not in 看.源們[f[1]][4] and (f[5] in 看.提過) and (看.提過[f[5]].類 == '錢') and (給 := next((g for g in 看.事們 if g[0] == '移轉' and _句號(g[1]) in 同 and (_動(看.源們[g[1]]) not in _買 | _賣 | {'get'}) and 看.提過.get(g[5]) and (看.提過[g[5]].類 != '錢') and ('裡' not in g[1])), None)):
            return f'{_動(看.源們[給[1]])} 的那句寫了多少錢，誰付的沒記到'
        if 問錢 and f[5] in 看.提過 and (看.提過[f[5]].類 == '錢') and any((_開(r) and r[1] == f[1] and (g[1] == r[8]) and (g[0] == '移轉') and (g[3] == '外') and (_動(看.源們[g[1]]) == 'get') and (not _說值多少(n, 看)) and (f[1] + '錢' not in [x[1] for x in 看.事們]) for r in 看.事們 for g in 看.事們)):
            return '拿到的東西有價錢，是不是買的沒說'
        if 問錢 and 要[0] == '量' and ('裝' not in 看.源們[f[1]][4]) and (f[4] in 看.提過) and (看.提過[f[4]].類 not in ('錢', '人', '時間')) and self._碰過沒買(f[4], 看):
            return f'{看.叫(f[4])} 有價錢，挑了有沒有買，沒說'
        if 要[0] not in ('量', '加總', '比較', '移轉') or f[5] not in 看.提過 or ['性質', '上限'] in f:
            return None
        if self.問的箱子(要, 看) == (f[4], f[5]):
            return None
        格們 = 看.帳格(要)
        if '裝' in 看.源們[f[1]][4] and 看.提過[f[5]].類 == '錢' and any((o == f[4] for _, o in 格們)) and any((g[0] in ('移轉', '找錢') and '裡' not in g[1] and {*g[3:5]} & {p for p, _ in 格們} and (g[5] == f[5] or g[0] == '找錢') for g in 看.事們)):
            return f'花了錢以後還有幾張 {看.叫(f[4])}，沒說'
        if 看.源們[f[1]][4] == '每一個·裝' and f[1] not in _記(看)['開'] and any((o in 看.提過 and 看.提過[o].類 == '錢' for _, o in 看.帳格(要))):
            return f'每個 {看.叫(f[4])} 裝的 {看.叫(f[5])} 沒算進去'
        if 看.提過[f[5]].類 not in _裡面 and (not (看.提過[f[5]].類 == '單位' and f[4] in 看.提過 and (看.提過[f[4]].類 in ('容器', '物品')))):
            return None
        import 詞形
        字們 = {詞形.幹(w) or w for w in 看.叫(f[5]).lower().split()}
        if not any(((w := 看.叫(o).lower().split()[-1]) and (詞形.幹(w) or w) in 字們 for _, o in 看.帳格(要) if o in 看.提過)):
            return None
        開的 = next((g for g in 看.事們 if _開(g) and g[1] == f[1]), None)
        import 事實_容量
        if '剩下' in 看.問法 and 事實_容量._裝滿了幾箱(f[4], 看) is not None:
            return None
        if __import__('事實_裝剩').湊得起(要, 看):
            return None
        if 開的 and (not 開的[8]):
            return f'每個 {看.叫(f[4])} 有幾個 {看.叫(f[5])} 說了，沒說有幾個 {看.叫(f[4])}'
        if f[1] not in _記(看)['開'] and f[4] in 看.提過 and (看.提過[f[5]].類 in _裡面) and (看.提過[f[4]].類 != _時綱) and (not any((_句號(g[1]) == _句號(f[1]) for g in 看.事們 if g[0] == '移轉'))):
            return f'每個 {看.叫(f[4])} 的 {看.叫(f[5])} 沒算進去'
        裝 = next((g for g in (*看.帳.事實, *看.事們) if 開的 and g[1] == 開的[8] and (g[0] == '量')), None)
        主們 = {p for p, _ in 看.帳格(要)}
        if any((g[1] == f[1] + '裡放' for g in 看.事們)):
            return None
        if any((g[3:5] == [f[4], f[5]] and 看.角色(g) == '算的' for g in 看.帳.事實)):
            return ''
        if 裝 and '那裡' in (裝[3], 看.帳.填.get(裝[3])) and (not 主們 & {'外', '那裡'}) and any((看.提過[p].類 in ('容器', '物品') for p in 主們 if p in 看.提過 and (not _同一種箱子(p, f[4], 看)))) and (not (not 看.叫(f[5]).isascii() and len({g[3] for g in 看.事們 if g[0] == '量' and g[4] == f[5] and (g[5] != 'x')}) == 1 and ('剩下' in 看.問法))):
            return f"{看.叫(f[4])} 裡的 {看.叫(f[5])} 是不是從 {'、'.join(map(看.叫, 主們))} 來的，沒說"
        return None

    @staticmethod
    def _碰過沒買(物, 看) -> bool:
        import 詞形
        頭 = lambda 字: (w := 字.lower().split()[-1]) and (詞形.幹(w) or w)
        是它 = lambda x: isinstance(x, str) and 頭(看.叫(x) if x in 看.提過 else x or ' ?') == 頭(看.叫(物))
        動們 = [_動(看.源們[g[1]]) for g in 看.帳.事實 if (g[0] == '做量' or (g[0] == '移轉' and g[3] == '外' and (看.動詞(g) not in 字表()['發現的動作'] + 字表()['白得的動作']))) and g[1] in 看.源們 and any(map(是它, g[4:]))]
        return bool(動們) and (not any((v in _買 | _賣 | {'get'} for v in 動們)))

    def _答(self, 要, 事們, 看):
        問提到 = [x.號 for x in 看.帳.提到們[0][1]]
        if 要[0] == '率' and 要[5] in 看.提過 and (not any((f[0] == '率' and f[1] != 要[1] and (f[5] == 要[5]) for f in 看.帳.事實))):
            們 = {f[5] for f in 看.帳.事實 if f[0] == '率' and f[1] != 要[1] and (f[4] == 要[4]) and (f[5] in 看.提過) and 看.叫(f[5]).lower().startswith(看.叫(要[5]).lower() + ' of ')}
            要 = [*要[:5], *們, *要[6:]] if len(們) == 1 else 要
        return self.代答([str(x) if not isinstance(x, list) else x for x in 要], 看.同問, 問提到, 事們, 看)

    def 接手(self, 要, 事們, 看):
        from 事實種類 import 拿
        if 拿('裝載').分裝(要, 事們, 看) in ('裝滿', '裝剩'):
            return False
        if any((f[0] in ('切', '尺寸') for f in 事們)) and 拿('尺寸').接手(要, 事們, 看):
            return False
        return 要[0] != '總價' and self._答(要, 事們, 看) is not None

    @staticmethod
    def _賣的本錢(要, 看):
        import 螺旋語 as 語
        from 常識 import 常識預設
        原 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
        if 要[0] != '率' or 'x' not in 要[3:7] or (not re.search('(?i)\\bcosts?\\b', 原)):
            return None
        賺的 = {d['代號'] for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '在哪' and d['值'] in 常識預設.關係('利潤')['利潤詞']}
        全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        賺 = [g for g in 全 if g[1] in 賺的 and g[0] == '移轉' and (g[3] == '外') and re.fullmatch('[\\d.]+', str(g[6]))]
        if not 賺:
            return None
        收 = [f for f in 全 if f[0] == '率' and f[4] == 要[4] and (f[5] == 要[5]) and (看.角色(f) in ('合起來', '整筆')) and re.fullmatch('[\\d.]+', str(f[3]))]
        if len(賺) != 1 or len(收) != 1 or 要[3] != 'x' or (賺[0][5] != 要[5]):
            return (None, '說了賺多少，成本是哪一筆減的，沒說清楚')
        return (f'{收[0][3]} - {賺[0][6]}', '')

    @staticmethod
    def _為它付的(東西們: list, 錢們: list, 人: str, 看, 有價的: dict) -> list:
        import 螺旋語 as 語
        幹 = lambda w: 詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()
        為 = {k: 幹(w) for k, w in 有價的.items()} | {d['代號']: 幹(d['值']) for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '為了'}
        我的 = [g for g in 錢們 if g[3] == 人 and g[4] == '外']
        要的 = {*map(幹, 東西們)}
        同時 = 語.取欄(看.帳.行們, '歸')
        if any((len({幹(d['值']) for d in 同時 if d['哪種'] == '為了' and d['代號'] == g[1]}) > 1 for g in 我的)):
            return []
        if any((_動(看.源們[g[1]]) == '折' for g in 錢們)) or any((g[1] not in 為 or (not g[1].endswith('錢') and _動(看.源們[g[1]]) not in _付錢) for g in 我的)) or (not 要的 <= {為.get(g[1]) for g in 我的}):
            return []
        return [g for g in 我的 if 為[g[1]] in 要的]

    @staticmethod
    def _付的就是價錢(要, 看):
        import 螺旋語 as 語
        全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != 要[1]]
        if 要[0] != '率' or 'x' not in (要[3], 要[6]) or 要[4] not in 看.提過 or any((g[0] in ('率', '價', '變價', '總價', '附加') or (g[0] == '移轉' and g[1] in 看.源們 and (_動(看.源們[g[1]]) == '折')) for g in 全)):
            return None
        幹 = lambda w: 詞形.幹(t) or t if (t := (w.split()[-1].lower() if w.split() else '')) else ''
        名 = lambda w: ' '.join([*(p.lower() for p in w.split()[:-1]), 幹(w)]) if w.split() else ''
        全為 = [d for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '為了']
        修 = lambda w: {*名(w).split()[:-1]}
        同樣 = lambda 甲, 乙: 幹(甲) == 幹(乙) and (修(甲) <= 修(乙) or 修(乙) <= 修(甲))
        為 = {d['代號']: d['依據'].rpartition('@')[0] for d in 全為 if 同樣(d['值'], 看.叫(要[4]))}
        所有付 = [[*g[:6], 花] for g in 全 if g[0] in ('移轉', '取分') and g[4] == '外' and (g[5] == 要[5]) and (g[1] in 看.源們) and (_動(看.源們[g[1]]) in _付錢) and (花 := _花了多少(g, 全))]
        付 = [g for g in 所有付 if g[1] in 為]
        if len(付) != 1:
            if not 付 and 所有付 and all((any((d['代號'] == g[1] for d in 全為)) for g in 所有付)):
                return (None, 題目沒說(f'{看.叫(要[4])} 多少錢，沒說'))
            return None
        if len({名(d['值']) for d in 全為 if d['代號'] == 付[0][1]}) > 1:
            return (None, 題目沒說(f'{看.叫(要[4])} 多少錢，沒分開說'))
        if len({g[5] for g in 全 if g[0] == '移轉' and g[4] == 付[0][3] and (g[5] in 看.提過) and (幹(看.叫(g[5])) == 幹(看.叫(要[4])))}) > 1 and any((d['代號'] == 付[0][1] and 修(d['值']) < 修(看.叫(要[4])) for d in 全為)):
            return (None, 題目沒說(f'{看.叫(要[4])} 多少錢，沒分開說'))
        一個 = 幹(為[付[0][1]]) == 為[付[0][1]].lower()
        if 要[3] == 'x' or 一個:
            return (f'({付[0][6]})', '')
        幾 = [g[6] for g in 全 if g[0] == '移轉' and g[3] == '外' and (g[4] == 付[0][3]) and (g[5] == 要[4]) and (g[1] in 看.源們) and (_動(看.源們[g[1]]) in _買) and re.fullmatch('\\d+', str(g[6]))]
        return (f'({付[0][6]} / {幾[0]})', '') if len(幾) == 1 else (None, 題目沒說(f'{看.叫(要[4])} 有幾個，沒說'))

    @staticmethod
    def _第幾份(人: str, 物: str, 率們: list, 看):
        字們 = 看.提過[人].字.lower().split() if 人 in 看.提過 else []
        if len(字們) < 2 or 字們[0] not in {*__import__('載入').表('概念/平均帳.json')['第幾'], 'last'}:
            return None
        盒 = lambda f: f[7] if len(f) > 7 and f[7] in 看.提過 else f[4]
        中 = [f for f in 率們 if f[5] == 物 and 盒(f) in 看.提過 and _同名(看.提過[盒(f)].字.lower(), ' '.join(字們[1:]))]
        動 = [g for g in 看.帳.事實 if 'x' not in map(str, g) and (人 in map(str, g[3:6]) or (g[0] in ('移轉', '取分') and 物 in map(str, g[3:6])))]
        一樣 = [f for f in 中 if _只說一樣多(f, 看)]
        if 一樣 and len(中) == len(一樣) + 1 and (not 動):
            中 = [f for f in 中 if f not in 一樣]
            return (f'({中[0][6]})', '')
        return (f'({中[0][6]})', '') if len(中) == 1 and (not 動) and _說了多少(中[0][6]) else None

    def 一人一人加(self, 要, 旁, 問提到, 事們, 看):
        格們 = 拿('加總').帳格(要[3:])
        直接有 = {(p, o) for f in 事們 for p, o in 看.帳格(f)}
        if len(格們) < 2 or len({*格們}) != len(格們) or any((p not in 看.提過 for p, _ in 格們)) or (not (缺 := [x for x in 格們 if x not in 直接有])):
            return None
        裝著 = {o for g in 看.帳.事實 for _, o in 看.帳格(看.換(g, 看.帳.填))}
        if any((p in 裝著 for p, _ in 格們)):
            return None
        出 = [看.加起來([x]) if x not in 缺 else self.代答(['量', 要[1], 要[2], *x, 'x'], 旁, 問提到, 事們, 看) for x in 格們]
        return (' + '.join((f'({x[0]})' for x in 出)), '') if all((x and x[0] for x in 出)) else None

    def 代答(self, 要, 旁, 問提到, 事們, 看):
        if (本 := self._賣的本錢(要, 看)) is not None:
            return 本
        if (付 := self._付的就是價錢(要, 看)) is not None:
            return 付
        if 要[0] == '率' and 要[3] == 'x' and (另 := _頭一個另計(要[4], 要[5], 看)):
            from 事實_變價 import _問幾個多少
            return (_第一張加其他(另, 幾), '') if (幾 := _問幾個多少(要, 看)) is not None else (None, 題目沒說('問的是第一個還是其他的'))
        if (剩 := next((f for f in 事們 if f[0] == '整除' and f[1] == f'{要[1]}分剩'), None)):
            return (剩[6], '')
        if 要[0] == '加總':
            return self.一人一人加(要, 旁, 問提到, 事們, 看)
        率們 = [f for f in 事們 if _開(f) and 看.源們[f[1].split('.')[0] + '.' + f[1].split('.')[1]][4] != '每一個·裝']
        if 要[0] == '移轉' and 看.源們[要[1]][4].startswith('整筆·'):
            return self.問整筆(看.源們[要[1]][4].split('·')[1], 事們, 率們, lambda o: 看.叫(o), 看)
        if 要[0] == '移轉' and 要[3] == '外' and (看.動詞(要) in ('make', 'form')) and (len((做的 := [g for f in 率們 if f[7] == 要[5] for g in 看.帳.事實 if g[1] == f[8] and g[0] == '量' and re.fullmatch('k\\d+', str(看.帳.填.get(g[5], g[5])))])) == 1):
            return (str(看.帳.填.get(做的[0][5], 做的[0][5])), '')
        問手上 = 要[0] == '量' and 要[2] != 't0' and (要[4] in 看.提過) and (看.提過[要[4]].類 == '錢')
        if not (率們 or 問手上 or any((看.源們[g[1]][4].endswith('·合') for g in 事們 if g[1] in 看.源們))) or 要[0] not in ('量', '移轉', '率'):
            return None

        def 名(o):
            return 看.提過[o].字.lower() if o in 看.提過 else ''
        if 要[0] == '率':
            if (因 := (self.那幾個裡動過(要, 旁, 率們, 看) or self.那幾個不同種(要, 旁, 看))):
                return (None, 因)
            return self.問率(要, 旁, 率們, 名, 看)
        物 = 要[4] if 要[0] == '量' else 要[5]
        if 物 not in 看.提過:
            return None
        if 看.提過[物].類 == '錢':
            return self.問錢(要, 物, 問提到, 事們, 率們, 名, 看)
        if (因 := self.只有那幾個裝(物, 率們, 看)):
            return (None, 因)
        人 = 要[3] if 要[0] == '量' else 要[4] if 要[3] == '外' else 要[3]
        if 要[0] == '量' and (那份 := self._第幾份(人, 物, 率們, 看)):
            return 那份
        if (盒裡 := 名(物).split(' of '))[1:] and (not any((o == 物 for f in 事們 for p, o in 看.帳格(f)))):
            原 = {g[1]: 看.換(g, 看.帳.填) for g in 看.帳.事實}
            件們 = [f for f in 率們 if _同名(名(f[7]), 盒裡[0]) and _同名(名(f[5]), 盒裡[1]) and (g := 原.get(f[8])) and (g[0] == 要[0]) and (人 in g[3:5]) and str(f[4]).isdigit()]
            if len(件們) == 1 and (not any((g[0] in ('移轉', '取分') and g[1] != 件們[0][8] and ('x' not in g) and (g[5] in (物, 件們[0][7])) and (要[0] == '量' or (g[3:5] == 原[件們[0][8]][3:5] and g[5] == 物)) for g in 原.values()))):
                return (f'({件們[0][4]})', '')
        袋 = [o for f in 事們 for p, o in 看.帳格(f) if p == 人 and ' of ' not in 名(物) and 名(o).startswith(名(物) + ' of ')]
        if 袋 and (not any((p == 人 and o == 物 for f in 事們 for p, o in 看.帳格(f)))):
            if 要[0] == '量':
                return 看.加起來([(人, o) for o in dict.fromkeys(袋)])
            中 = [f for f in 看.搬的們() if f[3:5] == 要[3:5] and f[5] in 袋 and (看.動詞(f) == 看.動詞(要))]
            return (' + '.join((看.那筆的數(f) for f in 中)), '') if 中 else None
        if 要[0] == '量' and 人 in 看.提過 and (路 := (self.一層一層(人, 物, 率們, 名) or [x for x in [self.每一層都算(人, 物, 率們, 名, 看)] if x])):
            櫃 = {str(f[4]) for f in 率們 if f[7] == 人 and f[8]}
            動過 = any((g[0] in ('移轉', '取分') and '裡' not in g[1] and (g[5] in {人, 物, *(f[x] for f in 率們 for x in (5, 7))}) for g in 看.帳.事實))
            多 = next((x.多 for x in 看.帳.提到們[0][1] if x.號 == 人), False)
            if len(櫃) == 1 and 多 and (not 動過):
                return (f"({' * '.join([*櫃, *路])})", '')
        if (進 := self.問的箱子(要, 看)) and 進[1] == 物:
            中 = [f for f in 率們 if (f[7], f[5]) == 進]
            if len({f[1].endswith('每') for f in 中}) == 2:
                return self.每一個都動過(要, 進, 中, 看)
            別的 = [g for g in 看.帳.事實 if 中 and g[1] not in (中[0][1], 中[0][8]) and {*map(str, g[3:6])} & {*進} and (not {'x', '-x'} & {*map(str, g)}) and (not (g[0] == '量' and 進[0] not in g[3:5])) and (not (g[0] == '率' and (g[4] == 進[0] and g[5] != 進[1] or _只說一樣多(g, 看))))]
            if len(中) == 1 and 中[0][8] and (not 別的) and (not self.是他放的(要, 中[0][1], 看)):
                return (None, '問的人跟放的人對不上')
            一個 = [x for x in 看.帳.提到們[0][1] if x.號 == 進[0] and (not x.多) and (not (not x.字.isascii() and '合計' in 看.問法))]
            if len(中) == 1 and 中[0][8] and 一個 and (str(中[0][4]) != '1'):
                import 螺旋語 as 語
                from 基本 import 查
                問 = next((q['原問句'] for q in 語.取欄(看.帳.行們, '問法')), '').lower().split()
                前 = {甲 for 甲, 乙 in zip(問, 問[1:]) if 乙.strip('?.,') == 名(進[0]).split()[-1]}
                第幾 = {*__import__('載入').表('概念/平均帳.json')['第幾'], 'last'}
                return (f'({中[0][6]})', '') if 前 and 前 <= {*查.用處的字('每一個', '一個'), 'a', 'an', *(第幾 if _說了多少(中[0][6]) or any((g[0] == '率' and g[5] == 中[0][5] and _只說一樣多(g, 看) for g in 看.帳.事實)) else ())} and (not 別的) else (None, f'{名(進[0])} 有好幾個，問的是哪一個沒說')
            if len(中) == 1 and 中[0][8] and (not 別的):
                return (f'({中[0][3]})', '')
            if not 中 and (合 := self._裡面好幾種(要, 進, 率們, 看)) is not None:
                return 合
        if (看.提過[物].類 in _裡面 or (看.提過[物].類 == '單位' and any((g[1] in _記(看)['開'] and g[5] == 物 for g in 看.帳.事實 if g[0] == '率')))) and ' of ' not in 名(物) or (看.提過[物].類 == '單位' and ' of ' in 看.提過[物].字):
            主們 = {p for f in 事們 for p, o in 看.帳格(f) if o == 物}
            if 要[0] == '量' and 人 in ('外', '那裡') and (len(主們) == 1) and (not {'外', '那裡'} & 主們):
                return 看.加起來([(*主們, 物)])
            return None
        人們 = {*人.split('+')}
        直接 = any((o in 看.同類(物, [o]) and (要[0] == '量' or f[0] == '移轉') for f in 事們 for p, o in 看.帳格(f) if p == 人 or p in 人們))
        中, 壞了 = ([], [])
        for f in 率們:
            甲, 乙, 裝 = (名(f[5]), 名(物), 名(f[7]).split(' of ')[1:])
            if 甲.endswith(' ' + 乙) and (整 := next((g for g in 率們 if 名(g[5]) == 乙 and g[7:9] == f[7:9]), None)):
                if _句號(整[1]) == _句號(f[1]):
                    raise 分不清(題目沒說(f'{乙} 和 {甲} 是分開的還是包在裡面'))
                from 事實_份 import 說了就不在
                from 份與整體 import 說不在
                from 常識 import 兩半
                樣 = 甲[:-len(乙)].strip()
                if '剩下' in 看.問法 and (說不在(樣) or 說了就不在(樣)):
                    壞了.append(str(f[3]))
                elif '剩下' in 看.問法 and 樣 in 兩半.壞的字():
                    raise 分不清(題目沒說(f'{樣} 的還算不算剩下的'))
                continue
            別批 = 要[0] == '量' and 甲.endswith(' ' + 乙) and (not any((_同名(名(g[5]), 乙) and g[8] == f[8] for g in 率們 if g is not f)))
            if not (別批 or (_同名(甲, 乙) and (' of ' not in 乙 or ' of ' in 甲)) or (裝 and 乙 == f'{甲} of {裝[0]}')) or f[7] == 物 or f[1].endswith('每'):
                continue
            件 = next((g for g in 事們 if g[1] == f[8]), None)
            if 件 is None or 看.提過[f[7]].類 == _時綱 or (人 not in ('外', '那裡') and (not 人們 & {*map(str, 件[3:5])})) or (要[0] == '移轉' and (件[0] != '移轉' or (件[3] == '外') != (要[3] == '外'))):
                continue
            中.append((f, 件))
        if not 中 or (len(人們) > 1 and any((not any((p in map(str, 件[3:5]) for _, 件 in 中)) for p in 人們))):
            return None
        if 直接 and (式 := self.散的加裝的(人, 物, 中, 名, 看)):
            return (式, '')
        動們 = [g for g in 事們 if 物 in g[3:7] and 人 in g[3:5]] if 直接 and 要[0] == '量' and (人 not in ('外', '那裡') or (人 == '那裡' and all((件[0] == '量' and 件[3] == '那裡' for _, 件 in 中)))) else []
        if 動們 and all((g[0] == '移轉' and g[5] == 物 and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(g[6])) for g in 動們)) and (not any((g[0] in ('移轉', '取分') and g[1] != 件[1] and _數得(名(g[5]), 名(f[7])) for f, 件 in 中 for g in 事們))):
            from fractions import Fraction
            if all((re.fullmatch('\\d+', str(x)) for f, _ in 中 for x in (f[4], f[6]))) and sum((int(f[4]) * int(f[6]) for f, _ in 中)) + sum((Fraction(str(g[6])) * ((g[4] == 人) - (g[3] == 人)) for g in 動們)) < 0:
                return (None, 題目沒說(f'{名(物)} 拿走的比有的還多'))
            return (' + '.join((str(f[3]) for f, _ in 中)) + ''.join((f" {('+' if g[4] == 人 else '-')} ({g[6]})" for g in 動們)), '')
        本來 = [g for g in 事們 if g[0] == '量' and g[3:5] == [人, 物] and str(g[5]).isdigit()]
        if 直接 and len(本來) == 1 and (要[0] == '量') and all((件[0] == '移轉' and 人 in 件[3:5] and re.fullmatch('\\d+', str(f[4])) and re.fullmatch('\\d+', str(f[6])) for f, 件 in 中)) and (not any((g[0] in ('移轉', '取分') and g[5] == 物 for g in 事們))):
            return (本來[0][5] + ''.join((f" {('+' if 件[4] == 人 else '-')} ({f[4]}) * ({f[6]})" for f, 件 in 中)), '')
        if 直接:
            return (None, f'{名(物)} 有散的，又有裝在 {名(中[0][0][7])} 裡的，還不會合起來')
        if 要[0] == '量' and any((g[0] == '移轉' and g[1] != 件[1] and _數得(名(g[5]), 名(f[7])) for f, 件 in 中 for g in 事們)):
            return (None, f'{名(中[0][0][7])} 動過，裡面的要重算')
        return (' + '.join((str(f[3]) for f, _ in 中)) + ''.join((f' - {x}' for x in 壞了)), '')

    @staticmethod
    def _裡面好幾種(要, 進, 率們, 看):
        箱, 物 = 進
        裡的 = [f for f in 率們 if f[7] == 箱 and f[8]]
        總稱 = bool(__import__('概念.換個叫法', fromlist=['每樣都算']).每樣都算(看, 箱, 物, [(箱, f[5]) for f in 裡的]))
        裡 = [f for f in 裡的 if 總稱 or 看.算是(物, f[5])]
        件 = next((g for g in 看.帳.事實 if 裡 and g[1] == 裡[0][8]), None)
        if 要[0] != '量' or 件 is None or 件[0] != '量' or (len({f[8] for f in 裡}) != 1) or (not any((x.號 == 箱 and x.多 for x in 看.帳.提到們[0][1]))):
            return None
        主 = 看.換(件, 看.帳.填)[3]
        有 = {o for f in 看.事們 for p, o in 看.帳格(f) if p == 主 and o != 物 and (看.算是(物, o) or (總稱 and o != 箱))}
        return 看.加起來([(主, 物)]) if 有 == {f[5] for f in 裡} else None

    @staticmethod
    def 每一個都動過(要, 進, 中, 看) -> tuple:
        本, 動 = ([f for f in 中 if not f[1].endswith('每')], [f for f in 中 if f[1].endswith('每')])
        原 = {g[1]: g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實)}
        動的 = [原.get(f[1][:-1]) for f in 動]
        叫 = 看.叫(進[0])
        if len(本) != 1 or not 本[0][8] or None in 動的 or any((g[0] != '移轉' or 進[0] not in g[3:5] for g in 動的)):
            return (None, f'每個 {叫} 本來有幾個 {看.叫(進[1])}，沒說清楚')
        有關 = {本[0][1], 本[0][8], *(g[1] for g in 動的)}
        散 = [g for g in 原.values() if g[1] not in 有關 and g[0] == '移轉' and (g[5] == 進[1]) and (進[0] in g[3:5]) and (len(g) == 7) and re.fullmatch('\\d+', str(g[6]))]
        if any((g[1] not in 有關 and g not in 散 and ('x' not in map(str, g)) and {*map(str, g[3:6])} & {*進} and (not (g[0] == '率' and g[5] != 進[1])) for g in 原.values())):
            return (None, f'{叫} 還動過別的，裡面的不會一起算')
        if any((x.號 == 進[0] and (not x.多) for x in 看.帳.提到們[0][1])):
            return (None, f'{叫} 有好幾個，問的是哪一個沒說')
        return ('(' + str(本[0][3]) + ''.join((f" {('-' if g[3] == 進[0] else '+')} {f[3]}" for f, g in zip(動, 動的))) + ''.join((f" {('-' if g[3] == 進[0] else '+')} {g[6]}" for g in 散)) + ')', '')

    @staticmethod
    def 只有那幾個裝(物, 率們, 看) -> str:
        位 = lambda f: min((int(p) for 格, p, _ in 看.文們(f) if 格 in ('值', '每')), default=0)
        原 = {g[1]: g for g in 看.帳.事實}
        for f in 率們:
            for g in 看.帳.事實 if f[5] == 物 and f[1] in 原 else ():
                if g[0] == '份' and 看.帳.填.get(g[4], g[4]) == f[7] and (g[1].split('.')[0] == f[1].split('.')[0]) and str(g[6]).isdigit() and (str(g[6]) != str(f[4])) and (位(g) < 位(原[f[1]])):
                    return 題目沒說(f'{看.叫(物)} 只說了那 {g[6]} 個 {看.叫(f[7])} 有，其他的沒說')
        return ''

    @staticmethod
    def 那幾個裡動過(要, 旁, 率們, 看) -> str:
        底, 物 = (要[4], 要[5])
        幾 = next((str(g[5]) for g in 旁 if g[0] == '量' and g[4] == 底), None)
        if 幾 is None or 物 not in 看.提過 or 看.提過[物].類 not in _裡面:
            return ''
        叫 = 看.叫(底)
        中 = [f for f in 率們 if f[7] == 底 and f[5] == 物]
        if not 中:
            近 = [f for f in 率們 if f[5] == 物 and _同名(看.叫(f[7]).split()[-1].lower(), 叫.split()[-1].lower())]
            return f'{叫} 一個有幾個 {看.叫(物)}，沒說' if 近 else ''
        說過 = [int(f[4]) for f in 中 if str(f[4]).isdigit()]
        if any((g[0] == '率' and g[4] == 底 and (g[5] == 物) and (看.角色(g) == '合起來') for g in 看.帳.事實 if 'x' not in map(str, g))):
            說過 = []
        if 說過 and 幾.isdigit() and (int(幾) > max(說過)):
            return f'只說了 {max(說過)} 個 {叫}，多的那幾個裡面有幾個，沒說'
        就是那句 = {(f[1].split('.')[0], str(f[6])) for f in 中}
        動 = next((g for g in 看.帳.事實 if g[0] not in ('率', '早於') and (not (g[0] in ('裝載', '量') and (g[1].split('.')[0], str(g[5])) in 就是那句)) and ('x' not in map(str, g)) and (物 in map(str, g[3:6])) and (g[0] != '量' or g[3] == 底)), None)
        return f'{看.叫(物)} 後來動過，{叫} 裡面還有幾個，說不準' if 動 else ''

    @staticmethod
    def 那幾個不同種(要, 旁, 看) -> str:
        from 基本.查 import 字的用處
        幾 = next((str(g[5]) for g in 旁 if g[0] == '量' and g[4] == 要[4]), None)
        們 = [(看.換(f, 看.帳.填), next((w for 格, _, w in 看.文們(f) if 格 == '總'), '')) for f in 看.帳.事實 if f[0] == '率' and ['性質', '上限'] in f and ('x' not in f)]
        是 = [f for f, _ in 們 if f[3] == 要[4]]
        別 = [f for f, 字 in 們 if f[3] != 要[4] and '又一份' in 字的用處((字.split() or [''])[0])]
        return 題目沒說(f'{看.叫(要[4])} 只說了一個，另一個是 {看.叫(別[0][3])}，問的是哪 {幾} 個，沒說') if len(是) == 1 and 別 and (幾 == str(len(們))) else ''

    def 問率(self, 要, 旁, 率們, 名, 看):
        總, 底, 物, 每 = 要[3:7]
        幾 = next((g[5] for g in 旁 if g[0] == '量' and g[4] == 底), None)

        def 不是同一個(f):
            論個 = 幾 or (f[1] in 看.源們 and next((w for 格, _, w in 看.文們(f) if 格 == '底'), '').lower() != 名(f[7]) and (not any((x.號 == 底 and x.多 for x in 看.帳.提到們[0][1]))))
            return 論個 and ' of ' in 名(f[7]) and (' of ' not in 名(底)) and (not _數得(名(f[7]), 名(底)))
        if 'x' in (總, 每) and (not 幾) and self.問那一批(要, 名(底), 看) and (整 := self.買的那幾磅(名(底), 物, 率們, 名, 看)):
            return 整

        def 是這種(o):
            return o == 物 or ({x: 看.提過[x].類 for x in (o, 物) if x in 看.提過} == {o: '單位', 物: '單位'} and _同名(名(o).split(' of ')[0], 名(物).split(' of ')[0]))
        if (式 := self.每一層都算(底, 物, 率們, 名, 看)):
            return (f'({幾} * {式})' if 幾 and 每 != 'x' else 式, '')
        中 = [f for f in 率們 if _同名(名(f[7]), 名(底)) and 是這種(f[5]) and (not 不是同一個(f))]
        if (重分 := [f for f in 率們 if f[1] in _記(看)['重新分'] and f[5] == 物 and (_末字(名(f[7])) == _末字(名(底))) and (not _問一開始(看))]):
            中 = 重分[-1:]
        if not 中 and (路 := self.一層一層(底, 物, 率們, 名)):
            幾 = next((g[5] for g in 旁 if g[0] == '量' and g[4] == 底), None)
            那幾個 = {str(f[4]) for f in 率們 if _同名(名(f[7]), 名(底)) and re.fullmatch('\\d+', str(f[4]))}
            幾 = 幾 or (那幾個.pop() if len(那幾個) == 1 else None)
            return (f"({' * '.join([*([幾] if 幾 and 每 != 'x' else []), *路])})", '')
        if not 中:
            return None
        if len({str(f[6]) for f in 中}) == 1 and 每 != 'x' and any((g[0] == '量' and g[4] == 底 for g in 旁)):
            中 = 中[:1]
        if len(中) > 1 and 每 != 'x' and (str(幾) == str(len(中))) and (物 in 看.提過) and (看.提過[物].類 == '錢') and (len((種們 := {名(f[7]) for f in 中})) == len(中)) and (名(底) not in 種們) and all((f[6] != 'x' for f in 中)):
            return ('(' + ' + '.join((str(f[6]) for f in 中)) + ')', '')
        if len(中) != 1:
            哪種 = {名(f[7]) for f in 中}
            沒說 = len(哪種) == len(中) == len({str(f[6]) for f in 中}) and 名(底) not in 哪種 and all((f[6] != 'x' for f in 中))
            return (None, (題目沒說 if 沒說 else str)(f'{名(底)} 的 {名(物)}：表上有 {len(中)} 個，不知道問哪一個'))
        f = 中[0]
        if 每 == 'x':
            return (f'({f[6]})', '')
        if 幾:
            return (f'({幾} * {f[6]})', '')
        return (f'({f[3]})', '')

    @staticmethod
    def 問那一批(要, 底名: str, 看) -> bool:
        import 螺旋語 as 語
        字 = next((w for 格, _, w in 看.文們(要) if 格 == ('物' if 要[0] == '價' else '底')), '').lower()
        問 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '').lower()
        前 = re.search(f'([a-z]+) {re.escape(字)}\\b', 問) if 字 and ' of ' not in 字 and (_末字(字) == _末字(底名)) else None
        return bool(前) and 前[1] in {*查.用處的字('指前面那個')}

    def 買的那幾磅(self, 東西: str, 元, 率們, 名, 看, 人=None):
        import 螺旋語 as 語
        數 = '[\\d.]+'
        論 = []
        for g in (看.換(g, 看.帳.填) for g in 看.帳.事實):
            物格 = 5 if g[0] == '移轉' and (g[3] == '外' or _動(看.源們[g[1]]) in _賣) and (人 in (None, g[4])) else 4 if g[0] in ('量', '目標') and 人 in (None, g[3]) else 0
            貨 = 看.叫(g[物格]).lower() if 物格 else ''
            if 物格 and ' of ' not in 貨:
                貨 = next((w.lower() for 格, _, w in 看.文們(g) if 格 == '物'), 貨)
            if ' of ' in 貨 and re.fullmatch(數, str(g[物格 + 1])):
                論.append((貨, g[物格 + 1], g[4] if g[0] == '移轉' and g[3] == '外' else g[3], g[0] == '移轉' and g[3] != '外'))
        論 = [x[:3] for x in 論 if not x[3] or all((y[3] for y in 論))]
        買 = [x for x in 論 if _末字(x[0]) == _末字(東西)]
        單 = {' '.join((詞形.幹(w) or w for w in 貨.split(' of ')[0].split())) for 貨, *_ in 買 or 論}
        根 = lambda f: f[1] if f[1] in 看.源們 else f[1].rsplit('.', 1)[0]
        價 = [f for k, f in enumerate(率們) if all((根(f) != 根(g) for g in 率們[:k])) and f[5] == 元 and re.fullmatch(數, str(f[6])) and (名(f[7]).split(' of ')[0] in 單) and (not any((格 == '底' and _末字(w) == _末字(東西) and (' of ' not in w) for 格, _, w in 看.文們([f[0], 根(f)]))))]
        if not 價:
            return None
        折 = [g[6] for g in 看.帳.事實 if g[0] == '移轉' and _動(看.源們[g[1]]) == '折']
        if any((g[0] in ('變價', '價') for g in 看.帳.事實)) or (折 and (len(論) > 1 or not all((re.fullmatch(數, str(x)) for x in 折)))):
            return (None, '價錢後來變過、或折扣不知道算在哪一樣，一磅一磅算的還沒接起來')
        原 = {f[1]: next((看.換(x, 看.帳.填) for x in 看.帳.事實 if x[1] == 根(f)), f) for f in 價}
        說的 = [(f, [w for w in ([名(f[7])] if ' of ' in 名(f[7]) else self.說的是哪種(原[f[1]], 看, ())) if w not in 查.用處的字('做事的代名詞')]) for f in 價]
        貨 = 買[0][0] if 買 else 東西
        指前面 = {d['代號'] for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '叫' and d['值'] == '前面的'}
        光說 = {f[1]: not any(((x.號 in 指前面 or (x.多 and x.位)) and any((p == x.位 for 格, p, _ in 看.文們(原[f[1]]) if 格 == '依')) for _, 們 in 看.帳.提到們 for x in 們)) for f in 價}
        對 = [f for f, 種 in 說的 if any((_說的是它(貨, w) for w in 種)) or (not 種 and len(論) == 1)]
        if not 買:
            有 = any((' of ' in w and _末字(w) == _末字(東西) for g in 看.帳.事實 if g[0] in ('量', '移轉', '取分') for _, _, w in 看.文們(g)))
            return (None, 題目沒說(f'{東西} 買了幾{單.pop()}，沒說')) if 對 and any((種 for _, 種 in 說的)) and (not 有) else None
        if len({誰 for *_, 誰 in 買}) > 1 and len(對) == 1:
            return (None, 題目沒說(f'{東西} 有好幾個人的，問的是誰的沒說'))
        if len(對) > 1 or (not 對 and (not all((種 and all((_說的是它(貨, w, 光說[f[1]]) is False for w in 種)) for f, 種 in 說的)))):
            return (None, f'{東西} 買了幾次、哪一次一{單.pop()}多少錢，還分不出來')
        if not 對:
            return (None, 題目沒說(f"{東西} 多少錢沒說，說的是 {'、'.join(sorted({w for _, 種 in 說的 for w in 種}))}"))
        return (f"(({' + '.join((str(x[1]) for x in 買))}) * {對[0][6]}{''.join((f' - {x}' for x in 折))})", '')

    @staticmethod
    def 幾條路(底, 物, 率們, 名) -> list:
        層 = {(名(f[7]), 名(f[5])): {str(g[6]) for g in 率們 if _同名(名(g[7]), 名(f[7])) and g[5] == f[5]} for f in 率們}
        路們, 走 = ([], [(名(底), [], ())])
        while 走:
            在, 乘, 過 = 走.pop()
            for (甲, 乙), 幾們 in 層.items():
                if _同名(甲, 在) and 乙 not in 過:
                    走.append((乙, [*乘, *幾們], (*過, 乙))) if 乙 != 名(物) else 路們.append([*乘, *幾們] if len(幾們) == 1 else [])
        return 路們

    @classmethod
    def 一層一層(cls, 底, 物, 率們, 名) -> list:
        路們 = cls.幾條路(底, 物, 率們, 名)
        return 路們[0] if len(路們) == 1 and len(路們[0]) > 1 else []

    @classmethod
    def 每一層都算(cls, 底, 物, 率們, 名, 看) -> str:
        路們 = cls.幾條路(底, 物, 率們, 名)
        if len(路們) < 2 or not all((路 and all((re.fullmatch('\\d+', x) for x in 路)) for 路 in 路們)) or max(map(len, 路們)) < 2:
            return ''
        繞, 直 = ([路 for 路 in 路們 if len(路) > 1], [路 for 路 in 路們 if len(路) == 1])
        if 直:
            這筆 = next((f for f in 率們 if _同名(名(f[7]), 名(底)) and 名(f[5]) == 名(物)))
            物字 = next((w for 格, _, w in 看.文們(這筆) if 格 == '物'), '').lower().split()
            另外 = any(({'又一份', '另外的'} & set(查.字的用處(w)) for w in 物字))
            共 = sum((math.prod(map(int, 路)) for 路 in 繞))
            if not 另外 and int(直[0][0]) >= 共:
                if int(直[0][0]) > 共 and all((int(這筆[2][1:]) > int(f[2][1:]) for f in 率們 if f is not 這筆)):
                    raise 分不清(題目沒說(f'{名(底)} 的 {直[0][0]} 個 {名(物)}，是全部還是另外的，沒說'))
                return ''
        return '(' + ' + '.join((' * '.join(路) for 路 in 路們)) + ')'

    @staticmethod
    def 散的加裝的(人, 物, 中: list, 名, 看) -> str:
        事 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' not in map(str, g)]
        散 = [g for g in 事 if g[0] == '量' and g[3] == 人 and (g[4] == 物)]
        箱 = {f[7] for f, _ in 中}
        if len(散) != 1 or any((g[0] not in ('量', '率', '早於') and {物, *箱} & {*map(str, g[3:6])} for g in 事)) or (not all((re.fullmatch('\\d+', str(x)) for f, _ in 中 for x in (f[4], f[6], 散[0][5])))):
            return ''
        共 = sum((int(f[4]) * int(f[6]) for f, _ in 中))
        return ' + '.join([str(散[0][5]), *(f'{f[4]} * {f[6]}' for f, _ in 中)]) if int(散[0][5]) < 共 else ''

    def 費們(self, 價們, 錢們, 名):
        用過 = {g[1] for g in 錢們}
        return [f for f in 價們 if f[1] + '錢' not in 用過 and 名(f[7]).lower().split()[-1] in _費 and re.match('未', str(f[4]))]

    def 買了錢(self, 事們, 看):
        if any((g[0] in ('移轉', '取分') and (not g[1].endswith('錢')) and ('裡' not in g[1]) and (g[5] in 看.提過) and (看.提過[g[5]].類 == '錢') and (_動(看.源們[g[1]]) in _買) for g in 事們)):
            return '買了什麼沒認出來'

    def 問整筆(self, 義, 事們, 率們, 名, 看):
        if (因 := self.買了錢(事們, 看)):
            return (None, 因)
        錢們 = [g for g in 事們 if g[0] == '移轉' and g[5] in 看.提過 and (看.提過[g[5]].類 == '錢')]
        價們 = [f for f in 率們 if f[5] in 看.提過 and 看.提過[f[5]].類 == '錢']
        付 = [g for g in 錢們 if g[4] == '外' and g[3] != '外' and (_動(看.源們[g[1]]) in _付錢)]
        收 = [g for g in 錢們 if g[3] == '外' and g[4] != '外' and (_動(看.源們[g[1]]) in _收錢)]
        折 = [g for g in 錢們 if _動(看.源們[g[1]]) == '折']
        人們 = {p for g in 付 + 收 + 折 for p in g[3:5] if p != '外'}
        if len(人們) > 1:
            return (None, '買賣的不只一個人，總共是誰的沒說')
        if len(付) + len(收) + len(折) < len(錢們) or any((g[0] == '取分' and g[5] in 看.提過 and (看.提過[g[5]].類 == '錢') for g in 事們)):
            return (None, '有一筆錢不知道是付的還是收的')
        用過 = {g[1] for g in 錢們}
        費 = self.費們(價們, 錢們, 名)
        if 費 and 義 != '花':
            return (None, f'{名(費[0][7])} 是誰付的沒說')
        if (掛 := next((f for f in 價們 if f not in 費 and f[1] + '錢' not in 用過 and (錢們 or re.match('未', str(f[4])))), None)):
            return (None, f'{名(掛[7])} 的價錢沒算進去')
        合 = {_句號(g[1]) for g in 錢們 if 看.源們[g[1]][4].split('·')[1:2] == ['合']}
        有價 = {x for f in 價們 for x in (f[8], f[8].partition('裡')[0])}
        for g in 事們:
            if g[0] in ('移轉', '取分') and '外' in g[3:5] and (g not in 錢們) and ('裡' not in g[1]) and (_動(看.源們[g[1]]) in (_買 if 義 == '花' else _賣 if 義 == '收' else _買 | _賣)) and (g[1] not in 有價) and (_句號(g[1]) not in 合):
                return (None, 缺一格.價錢(f'{名(g[5])} 多少錢沒說', 名(g[5])))

        def 加(們):
            return ' + '.join((f'({g[6]})' for g in 們))
        if 義 == '賺':
            return (加(收) + ''.join((f' - ({g[6]})' for g in 付)) + ''.join((f' + ({g[6]})' for g in 折)), '') if 付 and 收 else (None, '要有買的錢和賣的錢才知道賺多少')
        if 義 == '收':
            return (加(收), '') if 收 else (None, '表上沒有收錢')
        if 付:
            return (加(付) + ''.join((f' + ({f[6]})' for f in 費)) + ''.join((f' - ({g[6]})' for g in 折)), '')
        if 費:
            return (None, f'{名(費[0][7])} 是誰付的沒說')
        if 收 and (not 折):
            return (加(收), '')
        if 價們 and (not 錢們):
            return (' + '.join((f'({f[3]})' for f in 價們)), '')
        return (None, '表上沒有付錢')

    def 問錢(self, 要, 物, 問提到, 事們, 率們, 名, 看):
        if 要[0] == '移轉' and '+' in f'{要[3]}{要[4]}':
            式們 = []
            for p in (要[3] if '+' in 要[3] else 要[4]).split('+'):
                各 = self.問錢([p if '+' in str(x) else x for x in 要], 物, [o for o in 問提到 if o not in 要[3].split('+') + 要[4].split('+')], 事們, 率們, 名, 看)
                if 各 is None or not 各[0]:
                    return (None, 各[1] if 各 else f'表上沒有 {看.叫(p)} 的錢進出')
                式們.append(f'({各[0]})')
            return (' + '.join(式們), '')
        if (因 := self.買了錢(事們, 看)):
            return (None, 因)
        價們 = [f for f in 率們 if f[5] == 物]
        錢們 = [g for g in 事們 if g[0] == '移轉' and g[5] == 物]
        if (掛 := next((f for f in 價們 if 看.提過[f[7]].類 == _時綱 and (not any((g[1] == f[1] + '次' for g in 錢們)))), None)):
            return (None, f'每 {名(掛[7])} 多少錢，還沒記到誰的帳上')
        人 = 要[3] if 要[3] != '外' else 要[4]

        def 換手(動們, 來, 去):
            return [g for g in 事們 if g[0] in ('移轉', '取分') and (g[3], g[4]) == (來, 去) and 看.提過.get(g[5]) and (看.提過[g[5]].類 != '錢') and ('裡' not in g[1]) and (_動(看.源們[g[1]]) in 動們)]
        買 = [g for g in 事們 if g[0] in ('移轉', '取分') and 看.提過.get(g[5]) and (看.提過[g[5]].類 != '錢') and ('裡' not in g[1]) and (_動(看.源們[g[1]]) in _買 | _賣) and (要[0] == '量' and 人 in g[3:5] or (要[4] == '外' and (動手的(g, 看) or g[4]) == 人) or (要[3] == '外' and g[3] == 人))]
        點 = [o for o in 問提到 if o != 物 and o not in 要[3:5] and (看.提過[o].類 not in ('錢', _時綱)) and (not 看.提過[o].字[0].isupper()) and (看.提過[o].字.lower() not in ('total', 'all', 'end')) and (看.提過[o].字.lower().split()[-1] not in 哪天的字())] if 要[0] == '移轉' else []
        if 要[0] == '移轉' and 要[3] in 看.提過 and any((f[7] == 要[3] for f in 價們)):
            點.append(要[3])
        if 點:
            誰的 = {g[1]: g[3:5] for g in 事們 if g[0] in ('移轉', '取分')}
            我 = 人 if 人 not in 點 else 要[4]

            def 對頭(號):
                return 號 not in 誰的 or 誰的[號][1 if 要[4] == '外' else 0] == 我
            if len(點) == 1 and 要[4] == '外' and (看.哪天(要) == {名(點[0])}):
                詞 = 名(點[0]).lower().split()
                if len(詞) == 2 and 詞[1] == 'purchase' and (序 := 數詞.第幾.get(詞[0])):
                    筆們 = [g for g in 買 if g[4] == 我 and _動(看.源們[g[1]]) in _買]
                    if 0 < 序 <= len(筆們) and all((re.fullmatch('t[0-9]+', g[2]) for g in 筆們)) and (len({g[2] for g in 筆們}) == len(筆們)):
                        那筆 = sorted(筆們, key=lambda g: int(g[2][1:]))[序 - 1]
                        對應 = [f for f in 價們 if f[8] == 那筆[1]]
                        if len(對應) == 1:
                            return (str(對應[0][3]), '')
            中 = [f for o in 點 for f in 價們 if _同名(名(f[7]), 名(o)) and 對頭(f[8])]
            if not 中 and 要[4] == '外' and (not 看.哪天(要)) and (付 := self._為它付的([名(o) for o in 點], 錢們, 人, 看, {f[1] + '錢': 名(f[7]) for f in 價們})):
                return (' + '.join((f'({g[6]})' for g in 付)), '')
            if not 中 and 要[4] == '外' and (not 看.哪天(要)) and all((各 := [self.買的那幾磅(名(o), 物, 率們, 名, 看, 我) for o in 點])):
                return next((x for x in 各 if not x[0]), None) or (' + '.join((x[0] for x in 各)), '')
            if 中 and (缺 := next((o for o in 點 if not any((_同名(名(f[7]), 名(o)) for f in 價們))), None)):
                return (None, 缺一格.價錢(f'{名(缺)} 花了多少，還不會跟別樣加起來', 名(缺)))
            if 中 and (日 := 看.哪天(要)):
                天 = [看.哪天(next((x for x in 看.帳.事實 if x[1] == f[8]), f)) for f in 中]
                if not all(天):
                    return (None, (題目沒說 if any(天) and (not any((d & 日 for d in 天))) else str)('有一筆錢沒說是哪一天的'))
                中 = [f for f, d in zip(中, 天) if d & 日]
            折 = [g for g in 錢們 if 要[4] == '外' and _動(看.源們[g[1]]) == '折']
            if 中 and 折 and (len(中) < len(價們) or any((g[4] != 人 for g in 折))):
                return (None, 題目沒說('少付的那筆是哪一樣的、是誰的，沒說'))
            if not 中 and 要[4] == '外' and (別人 := next((誰的[f[8]][1] for o in 點 for f in 價們 if _同名(名(f[7]), 名(o)) and f[8] in 誰的), None)) and (別人 != 人) and (看.叫(別人).split()[-1] != 看.叫(人).split()[-1]):
                return (None, 題目沒說(f'{名(點[0])} 是 {看.叫(別人)} 買的，{看.叫(人)} 有沒有買沒說'))
            return (' + '.join((str(f[3]) for f in 中)) + ''.join((f' - ({g[6]})' for g in 折)), '') if 中 else (None, f'{名(點[0])} 多少錢，表上沒有')
        合 = {_句號(g[1]) for g in 錢們 if 看.源們[g[1]][4].split('·')[1:2] == ['合']}
        if (漏 := next((g for g in 買 if not any((f[8] == g[1] or f[8].startswith(g[1] + '裡') for f in 價們)) and _句號(g[1]) not in 合), None)):

            def 時(g):
                return int(g[2][1:])
            交代 = any((g[0] == '量' and g[4] == 物 and (g[3] == 人) and (時(g) > 0) and (時(g) >= 時(漏)) or (g[0] in ('移轉', '取分') and g[5] == 物 and (人 in g[3:5]) and (時(g) >= 時(漏)) and (_動(看.源們[g[1]]) in _付錢 | _收錢) and (not g[1].endswith('錢'))) for g in 事們))
            if 價們 or 合 or (要[0] == '量' and (not 交代)):
                別樣 = self.買的那幾磅(名(漏[5]), 物, 率們, 名, 看) or ('', '')
                漏全 = next((w for 格, _, w in 看.文們(漏) if 格 == '物' and ' of ' in w), '')
                說的 = {w for g in 率們 if str(g[6])[:1].isdigit() for w in self.說的是哪種([*g[:4], g[7], *g[5:7]], 看, ())} if 漏全 and (not 別樣[1]) else set()
                if 說的 and (not any((_說的是它(漏全, w) for w in 說的))):
                    return (None, 題目沒說(f"{漏全} 多少錢沒說，說的是 {'、'.join(sorted(說的))}"))
                return (None, 別樣[1] or 缺一格.價錢(f'{名(漏[5])} 多少錢沒說', 名(漏[5])))
        費 = self.費們(價們, 錢們, 名)
        付過 = {g[3] for g in 錢們 if g[4] == '外' and _動(看.源們[g[1]]) in _付錢}
        if 費 and (要[0] != '移轉' or 要[4] != '外' or 付過 != {人}):
            return (None, f'{名(費[0][7])} 是誰付的、付了沒，沒說')
        if 要[0] == '移轉' and 要[4] == '外' and 價們 and (not 錢們) and (not 合) and self.沒人付錢(人, 價們, 事們, 名, 看):
            raise 分不清(題目沒說(f'{看.叫(人)} 的 {名(價們[0][7])} 是不是買的'))
        if 要[0] != '移轉' or (not 合 and (not any((g[1].endswith('錢') for g in 錢們)))):
            return None
        出去 = 要[4] == '外'
        組 = _付錢 if 出去 else _收錢
        if _動(看.源們[要[1]]) not in 組:
            return None
        中 = [g for g in 錢們 if (g[3] if 出去 else g[4]) == 人 and (_動(看.源們[g[1]]) in 組 or g[1].endswith('錢'))]
        if (日 := 看.哪天(要)):
            件 = {f[1] + '錢': f[8] for f in 率們}
            天 = [看.哪天(next((x for x in 看.帳.事實 if x[1] == 件.get(g[1])), g)) for g in 中]
            if 費 or not all(天):
                return (None, (題目沒說 if any(天) and (not any((d & 日 for d in 天))) else str)('有一筆錢沒說是哪一天的'))
            中 = [g for g, d in zip(中, 天) if d & 日]
        if not 出去 and _動(看.源們[要[1]]) in ('make', 'earn') and any((_同名(名(甲[5]), 名(乙[5])) for 甲 in 換手(_買, '外', 人) for 乙 in 換手(_賣, 人, '外'))):
            return (None, f'{看.叫(人)} 又買又賣，make 是哪一種沒說')
        if 出去 and any((_動(看.源們[g[1]]) == '折' and g[4] != 人 for g in 錢們)):
            return (None, f'少付的那筆不是 {看.叫(人)} 的')
        減 = [g for g in 錢們 if 出去 and g[4] == 人 and (_動(看.源們[g[1]]) == '折')]
        return (' + '.join((f'({g[6]})' for g in 中)) + ''.join((f' + ({f[6]})' for f in 費)) + ''.join((f' - ({g[6]})' for g in 減)), '') if 中 else (None, 沒做過(f'表上沒有 {看.叫(人)} 的錢進出'))

    def 找(self, 要, 事們, 看):
        if 要[0] == '率' and (均 := self.問一人份(要, 事們, 看)) is not None:
            return 均
        if (瓶 := __import__('事實_一瓶平分').算(要, 看)) is not None:
            return 瓶
        if (重 := __import__('每塊加起來').重量合起來(要, 事們, 看)) is not None:
            return 重
        if (做的 := _問每個做了幾個(要, 看)) is not None:
            return 做的
        if 要[0] == '率' and (出 := self.每個都動一樣多(要, 看)):
            return 出
        if (份 := _一人一份(要, 事們, 看)):
            return (份, '')
        if 要[0] == '率' and any((g[0] == '移轉' and 要[4] in 看.提過 and (要[5] in 看.提過) and (看.提過[要[5]].類 != '錢') and (要[4] in g[3:5]) and (g[5] == 要[5]) for g in 事們)):
            raise 分不清(f'{看.叫(要[4])} 的 {看.叫(要[5])} 後來動過，每一個動多少沒說')
        if 要[0] == '率' and 要[6] == 'x' and (要[4] == '外') and (['性質', '上限'] in 要) and (len((裝得下 := [f for f in 看.帳.事實 if f[0] == '率' and f[1] != 要[1] and (f[3:6] == 要[3:6]) and (['性質', '上限'] in f)])) == 1) and re.fullmatch('[\\d./]+', str(裝得下[0][6])):
            return (f'({裝得下[0][6]})', '')
        if 要[0] == '率' and 要[6] == 'x' and (要[4] in 看.提過):
            同名的 = [f for f in 看.帳.事實 if f[0] == '率' and f[1] != 要[1] and (f[5] == 要[5]) and (f[4] in 看.提過) and _同名(看.叫(f[4]), 看.叫(要[4]))]
            這件 = [f for f in 同名的 if f[4] == 要[4]]
            if len(這件) == 1 < len(同名的) and re.fullmatch('[\\d./]+', str(這件[0][6])) and (看.角色(這件[0]) not in ('整筆', '合起來')) and re.fullmatch('k\\d+|空\\d+', str(看.帳.填.get(這件[0][3], 這件[0][3]))) and (not any((f[0] in ('變價', '價', '價比') for f in 看.帳.事實))):
                return (f'({這件[0][6]})', '')
        if 要[0] == '率' and 要[3] == 'x' and (要[4] in 看.提過) and (len((幾 := [f[5] for f in 看.帳.事實 if f[0] == '量' and _句號(f[1]) == _句號(要[1]) and (f[4] == 要[4]) and str(f[5]).isdigit()])) == 1):
            各 = {}
            for f in 看.帳.事實:
                if f[0] == '率' and f[1] != 要[1] and (f[5] == 要[5]) and (f[4] in 看.提過) and _同名(看.叫(f[4]), 看.叫(要[4])) and re.fullmatch('[\\d./]+', str(f[6])) and (看.角色(f) not in ('整筆', '合起來')):
                    各.setdefault(f[4], set()).add(str(f[6]))
                elif f[0] == '量' and f[4] == 要[5] and (f[3] in 看.提過) and (看.提過[f[3]].類 != '人') and 同名.都叫(看.叫(要[4]), 看.叫(f[3])) and re.fullmatch('[\\d./]+', str(f[5])):
                    各.setdefault(f[3], set()).add(str(f[5]))
            if len(各) > 1 and all((len(v) == 1 for v in 各.values())) and (len({*(x for v in 各.values() for x in v)}) > 1):
                if len(各) == int(幾[0]):
                    return (' + '.join((f'({x})' for v in 各.values() for x in v)), '')
                if all((x.split('｜')[2:3] == ['誰的'] for h in 各 for x in 看.帳.行們 if x.startswith(f'歸｜{h}｜'))):
                    raise 分不清(題目沒說(f"{看.叫(要[4])} 有 {len(各)} 種{('價錢' if 看.提過[要[5]].類 == '錢' else '說法')}，問的是哪幾個，沒說"))
        寫明 = {f[6] for f in 看.帳.事實 if f[0] == 要[0] == '率' and f[5] == 要[5] and (f[2] != 要[2]) and _同名(看.叫(f[4]), 看.叫(要[4])) and ((' of ' in 看.叫(f[4])) == (' of ' in 看.叫(要[4]))) and re.fullmatch('[\\d.]+', str(f[6]))}
        if 要[0] == '率' and 要[6] == 'x' and (len(寫明) == 1) and any((f[0] == '率' and f[5] == 要[5] and (看.角色(f) in ('整筆', '合起來')) and _同名(看.叫(f[4]), 看.叫(要[4])) for f in 看.帳.事實 if f[2] != 要[2])):
            return (f'({寫明.pop()})', '')
        if (代 := self._答(要, 事們, 看)) is not None:
            return 代
        if 要[6] == 'x' and len(寫明) == 1 and (not any((f[0] in ('變價', '價') for f in 看.帳.事實))):
            return (f'({寫明.pop()})', '')
        if 要[0] == '率' and 要[3] == 'x' and any((f[0] == '價比' for f in __import__('事實_變價')._都(看))):
            from 事實_變價 import _問幾個多少
            from 事實種類 import 拿
            if (幾 := _問幾個多少(要, 看)) and re.fullmatch('\\d+', str(幾)):
                return (f"{幾} * ({拿('價比')._價們(看, [要[4]])[要[4]][0]})", '')
        if (幾層 := self._裡面每層裝得下(要, 看)) is not None:
            return 幾層
        if (幾 := __import__('事實_容量').撐得住幾個(要, 看)):
            return (幾, '')
        if (合 := _一條多長乘幾條(要, 看)):
            return (合, '')
        因 = f'{看.叫(要[4])} 的 {看.叫(要[5])}：表上沒有這個率'
        return (None, 缺一格.價錢(因, 看.叫(要[4]), 看.叫(要[5])) if 要[5] in 看.提過 and 看.提過[要[5]].類 == '錢' else 因)

    @staticmethod
    def _裡面每層裝得下(要, 看):
        if 要[0] != '率' or 要[4] != '外' or 要[6] != 'x' or (['性質', '上限'] not in 要):
            return None
        事 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != 要[1]]
        出 = []
        for f in 事:
            if f[0] == '量' and f[3] == 要[3] and re.fullmatch('\\d+', str(f[5])):
                每 = {str(g[6]) for g in 事 if g[0] == '率' and g[5] == 要[5] and _同名(看.叫(g[4]), 看.叫(f[4])) and re.fullmatch('\\d+', str(g[6]))}
                動過 = any((g[0] in ('移轉', '取分') and g[5] == f[4] for g in 事))
                出 += [None] if 每 and (動過 or len(每) > 1) else [f'{f[5]} * {x}' for x in 每]
        return (出[0], '') if len(出) == 1 and 出[0] else None

    def 算用到(self, 字, 問句, 要):
        return 字.lower() == 'one' and 要[6] == 'x' and ('one' in 問句.lower().split())

    def 每個都動一樣多(self, 要, 看):
        動過 = [g for g in 看.帳.事實 if g[0] in ('移轉', '取分') and g[5] == 要[5]]
        本來 = [f for f in 看.帳.事實 if f[0] == '率' and f[4] == 要[4] and (看.帳.填.get(f[5], f[5]) == 要[5]) and (f[1] != 要[1])]
        本來 += [[*f[:3], '', f[3], f[4], f[5]] for f in 看.帳.事實 if f[0] == '量' and f[3] == 要[4] and (看.帳.填.get(f[4], f[4]) == 要[5]) and (f[1] != 要[1]) and any((是性質(x) and x[1] == '每個' and _同名(_末字(str(x[2]).strip('"')), _末字(看.叫(要[4]))) for x in f[6:]))]
        看那格 = lambda v: str(看.帳.填.get(v, v))
        每 = lambda g: 要[4] in g[3:5] and any((是性質(x) and x[1] == '每個' and _同名(_末字(str(x[2]).strip('"')), _末字(看.叫(要[4]))) for x in g[7:]))
        if 要[6] == 'x' and any((f[0] == '量' for f in 看.帳.事實 if f[1] in {x[1] for x in 本來})) and any((not 每(g) and any((p in 看.提過 and p != 要[4] and _同名(_末字(看.叫(p)), 看.叫(要[4])) for p in g[3:5])) for g in 動過)):
            raise 分不清(f'只有其中一個 {看.叫(要[4])} 動過，每個不再一樣多')
        if 要[6] == 'x' and 動過 and (not 本來) and all(map(每, 動過)) and (動過[0][4] == 要[4]) and ({字.lower() for 格, _, 字 in 看.文們(動過[0]) if 格 == '依'} & 查.用處的字('又一份')):
            return (None, 題目沒說(f'每個 {看.叫(要[4])} 本來有幾個 {看.叫(要[5])}，沒說'))
        if 要[6] != 'x' or not 動過 or (not all(map(每, 動過))) or (len(本來) > 1) or (not 本來 and 動過[0][3] == 要[4]) or (not all((re.fullmatch('[\\d./]+', str(x[6])) for x in 動過))) or (not all((re.fullmatch('[\\d./]+|k\\d+', 看那格(x[6])) for x in 本來))):
            return None
        return (' '.join([f'({看那格(本來[0][6])})' if 本來 else '0', *(f"{('+' if g[4] == 要[4] else '-')} ({g[6]})" for g in 動過)]), '')

    def 問一人份(self, 要, 事們, 看):
        同 = 均分的(看, None, 要[5])
        if not 同 or 要[6] != 'x' or 要[4] not in 看.提過 or (看.提過[要[4]].類 not in ('人', '組織')):
            return None
        if len({x[1].split('.')[0] for x in 同}) > 1:
            return (None, '平分了好幾次，問的是哪一次沒說')
        幾位 = {(g[1].split('.')[0] == 同[0][1].split('.')[0], str(g[5])) for g in 看.帳.事實 if g[0] == '量' and g[4] == 要[4]}
        if any((not 這句 for 這句, _ in 幾位)) and (not (同[0][4] == 要[4] and len({n for _, n in 幾位}) == 1 and any((這句 for 這句, _ in 幾位)))):
            return (None, f'{看.叫(要[4])} 是不是一起分的人，沒說')
        x = next((x for x in 同 if x[3] != x[4]), None)
        if x and (各 := next((g for g in 事們 if g[1] == f'{x[1]}.1'), None)):
            return (看.那筆的數(各), '')
        f = x and next((g for g in 事們 if g[1] == x[1] and g[0] in ('移轉', '取分')), None)
        return (f'({看.那筆的數(f)}) / {幾個人(x, 看)}', '') if f else (None, '平分的那一筆沒算出來')

    def 入簿(self, 號, t, 參, 簿):
        if ['性質', '上限'] in 參:
            return
        份 = next((x for x in 參 if isinstance(x, list) and x[0] == '份'), None)
        for v in 參[:4]:
            if re.fullmatch('[未裡]\\w+', str(v)):
                簿.簿.量名[v] = None
        if (全 := next((x for x in 參 if isinstance(x, list) and x[0] == '總份'), None)) and '+' in 全[1]:
            簿.寫('加總', None, t, 參[0], [f'{p}.{全[2]}@{全[3]}' for p in 全[1].split('+')])
        elif 全:
            留 = 全[4] if len(全) > 4 else '倍 1'
            簿.寫('比較', None, t, 參[0], f'{全[1]}.{全[2]}@{全[3]}', 全[2], *(('倍', 簿.值(留[2:])) if 留.startswith('倍 ') else ('差', 簿.值(f'-{留}'))))
        if 份:
            簿.寫('比較', None, t, 參[1], f'{份[1]}.{份[2]}@t{份[4]}', 份[2], '倍', 簿.值(份[3]))
        簿.寫(self.名, 號, t, *map(簿.值, 參[:4]))
