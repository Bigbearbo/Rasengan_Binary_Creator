# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 基本 import 查

def _找(句: str) -> list:
    import 基本
    行 = 基本.讀(句)
    字們, 位 = ([], 0)
    for 塊 in 句.split(' '):
        w = 塊.rstrip('.,?')
        字們.append((w.lower(), 位, 位 + len(w)))
        位 += len(塊) + 1
    名詞 = {int(d['位']) for d in 語.取欄(行, '詞') if d['位']}
    代詞 = {int(d['位']) for d in 語.取欄(行, '代') if d['位']}
    順, 逆, 流, 停 = (查.用處的字(k) for k in ('順著流', '逆著流', '會流的東西', '沒在流'))
    出 = []
    for i, (w, 起, 迄) in enumerate(字們):
        前 = [x[0] for x in 字們[:i]][::-1]
        if w in 流 and 起 in 名詞 and 前[:1] and (前[0] in {'the'} | 查.用處的字('一個')) and (len(前) > 1) and (向 := ('順流' if 前[1] in 查.用處的字('跟著流') else '逆流' if 前[1] in 查.用處的字('對著流') else '')):
            出.append((字們[i - 2][1], 迄, 向))
        elif w == 'it' and 起 in 代詞 and 前[:1] and (向 := ('順流' if 前[0] in 查.用處的字('跟著流') else '逆流' if 前[0] in 查.用處的字('對著流') else '')):
            出.append((字們[i - 1][1], 迄, 向))
        elif w in 順 | 逆 and 起 not in 名詞:
            出.append((起, 迄, '順流' if w in 順 else '逆流'))
        elif w == 'direction' and 前[:1] and (向 := {'same': '順流', 'opposite': '逆流'}.get(前[0])) and (在 := [k for k, (x, *_) in enumerate(字們) if x in 流 and k > 1 and (字們[k - 2][0] == 'on')]):
            出 += [(字們[在[0] - 2][1], 字們[在[0]][2], '靜水'), (字們[max(i - 3, 0)][1], 迄, 向)]
        elif 起 in 名詞 and 前[:1] and (前[0] in 停) and (前[1:2] == ['in']):
            出.append((字們[i - 2][1], 迄, '靜水'))
    return 出

def 拿開(句: str) -> tuple | None:
    if not 句.isascii() or not (有 := sorted(_找(句))) or any((甲[1] > 乙[0] for 甲, 乙 in zip(有, 有[1:]))) or ({'順流', '逆流'} <= {x[2] for x in 有}):
        return None
    短, 切 = ('', 0)
    for 起, 迄, _ in 有:
        頭 = 起 - 1 if 起 and 句[起 - 1] == ' ' else 起
        短 += 句[切:頭]
        切 = 迄
    return (短 + 句[切:], 有)

def _搬(行: str, 有: list) -> str:

    def 換(m):
        位 = int(m[1])
        for 起, 迄, _ in 有:
            頭 = max(起 - 1, 0)
            if 位 >= 頭:
                位 += 迄 - 頭
        return f'@{位}'
    return re.sub('@(\\d+)', 換, 行)

def 搬回原句(行: str, 頭: int, 尾: int, 句: str) -> str:
    搬 = lambda m: (lambda 位: f'@{位} "{句[位:位 + len(m[3])]}"' if m[3] is not None else f'@{位}')(int(m[1]) + (尾 - 頭 if int(m[1]) >= 頭 else 0))
    行 = re.sub('@(\\d+)( "([^"]*)")?', 搬, 行)
    if 語.種類(行) not in ('空', '用'):
        return 行
    字, _, 位 = 語.拆(行)[1]['原字'].rpartition('@')
    return 語.改(行, 原字=f'{句[int(位):int(位) + len(字)]}@{位}') if 位.isdigit() else 行

def 讀(句: str, 讀一次) -> list:
    if not (開 := 拿開(句)):
        return []
    短, 有 = 開
    行們 = 讀一次(短)
    if not any((x.startswith(('(做率 ', '(做量 ')) for x in 行們)) or 語.取欄(行們, '不懂'):
        return []
    出, 尾 = ([], ''.join((f'·{角}' for 角 in dict.fromkeys((x[2] for x in 有)))))
    for x in 行們:
        x = _搬(x, 有)
        出.append(re.sub('^(\\(源 \\S+ \\S+ \\S+ )(\\S+)', lambda m: m[1] + m[2] + 尾, x))
    return [*出, *(f'用｜怎麼走｜{句[起:迄]}@{起}｜行成事實' for 起, 迄, _ in 有)]

def 只說方向(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if not (開 := 拿開(料.句)) or len(料.動) != 1 or any((not 查.數是(n, '一個') for n in 料.數)) or (not {x[2] for x in 開[1]} & {'順流', '逆流'}):
        return False
    號, 動 = next(iter(料.動.items()))
    主 = [x for x in 料.誰(號, '主') if x in {**料.詞, **料.代}]
    if len(主) != 1 or 動['情形'] != '發生' or 料.類.get(號) != '移動' or 料.誰(號, '受'):
        return False
    寫.筆.寫('做', 誰或什麼(寫, 主[0]), 寫.筆.名(int(動['位']), int(動['位']) + len(動['原字'])), '無', '無', 角色='·'.join(('做了', *dict.fromkeys((x[2] for x in 開[1])))))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    for 起, 迄, _ in 開[1]:
        寫.筆.用到('怎麼走', 起, 迄)
    return True

def _一去一回(句: str, 行: list) -> list:
    from 補省略 import 段
    有, 動 = (sorted(_找(句)), [d for d in 語.取欄(行, '動') if d['位']])
    if [x[2] for x in 有] not in (['順流', '逆流'], ['逆流', '順流']) or not 動 or 句.count(' and ') != 1 or (',' in 句):
        return []
    接, 尾 = (句.index(' and '), int(動[0]['位']) + len(動[0]['原字']))
    if not 尾 < 接 or not 有[0][1] <= 接 < 有[1][0]:
        return []
    接起 = 接 + (10 if 句[接 + 5:].startswith('then ') else 5)
    數位 = {int(n['位']) for n in 語.取欄(行, '數') if n['位'] and n['原字'][:1].isdigit()}
    if 接起 not in 數位 and (not (接起 == 有[1][0] and any((尾 < i < 接 for i in 數位)) and any((i >= 有[1][1] for i in 數位)))):
        return []
    冠 = next((w for w in ('A ', 'An ') if 句.startswith(w)), '')
    return [(段([(句[:接], 0), ('.', None)]), []), (段([('The ' if 冠 else '', None), (句[len(冠):尾 + 1], len(冠)), (句[接起:], 接起)]), [])]

def 拆(句: str) -> list:
    import 基本
    from 補省略 import 段
    if not 句.isascii() or not 句.endswith('.'):
        return []
    行 = 基本.讀(句)
    if (兩段 := _一去一回(句, 行)):
        return 兩段
    流 = [d for d in 語.取欄(行, '詞') if d['位'] and d['原形'] in 查.用處的字('會流的東西')]
    if len(流) != 1:
        return []
    起, 迄 = (int(流[0]['位']), int(流[0]['位']) + len(流[0]['原字']))
    冠 = [n for n in 語.取欄(行, '數') if n['位'] and n['跟'] == 流[0]['號'] and 查.數是(n, '一個')]
    數 = [n for n in 語.取欄(行, '數') if re.fullmatch('[\\d.]+', n['原字'])]
    後 = [n for n in 數 if int(n['位']) == 迄 + 4]
    if len(冠) != 1 or len(後) != 1 or 句[迄:迄 + 4] != ' of ':
        return []
    多快 = 段([('The ', None), (句[起:迄], 起), (' is ', None), (句[迄 + 4:], 迄 + 4)])
    冠起 = int(冠[0]['位'])
    if any((int(n['位']) < 冠起 for n in 數)):
        return [(段([(句[:冠起], 0), ('the ', None), (句[起:迄], 起), ('.', None)]), []), (多快, [])]
    return [(多快, [])] if 流[0]['原形'] in 查.用處的字('順著流') | 查.用處的字('逆著流') else []
