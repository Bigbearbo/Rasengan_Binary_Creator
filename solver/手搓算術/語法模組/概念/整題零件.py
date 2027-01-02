# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import 數詞
import 螺旋語 as 語
from 事實種類 import 題目沒說
from . import 字條, 指揮填表, 跟前面
們 = {'換個單位問': '概念.換個單位問', '算利息': '概念.算利息', '固定加每次': '概念.固定加每次', '哪天幾個': '概念.哪天幾個', '何時一樣': '概念.何時一樣', '買單': '概念.買單', '漲跌': '概念.漲跌', '免運': '概念.免運', '要幾個才夠的錢': '概念.要幾個才夠的錢', '群和份': '概念.試算_群和份', '每個帶幾': '概念.試算_每個帶幾', '份裡每個': '概念.試算_份裡每個', '連乘': '概念.試算_連乘', '夠幾份': '概念.試算_夠幾份', '多重': '概念.試算_多重', '一列數': '概念.一列數', '照規律': '概念.照規律', '圖形帳': '概念.圖形帳', '方塊切方塊': '概念.方塊切方塊', '一格比一格': '概念.一格比一格', '差的幾倍': '概念.差的幾倍', '其餘': '概念.試算_其餘', '一份幾個': '概念.試算_一份幾個', '缺哪次': '概念.試算_缺哪次', '集合帳': '概念.試算_集合帳', '數和代數': '概念.數和代數', '高低': '概念.算高低', '機率': '概念.算機率', '每一種': '概念.每一種', '排著': '概念.排著', '塗方塊': '概念.塗方塊', '湊邊長': '概念.湊邊長', '按大小算': '概念.按大小算', '放得下幾個': '概念.放得下幾個', '比例': '概念.算比例', '在裡面': '概念.試算_在裡面', '每第幾個': '概念.每第幾個', '一起再來': '概念.一起再來', '缺了哪個': '概念.缺了哪個', '缺了哪筆': '概念.缺了哪筆', '買賣': '買進賣出', '分段價': '分段價', '符合條件的數': '概念.符合條件的數'}
會寫字條 = {'比例', '一起再來'}
沒人答 = lambda 條, 表: (None, '沒有總指揮可以問')

def 開著的(值=None) -> tuple:
    import os
    值 = os.environ.get('ZHENGTI_LINGJIAN') if 值 is None else 值
    if 值 is None:
        import 接基本行
        return ('交', 支) if (支 := 接基本行.登記().get('整題零件', {}).get('開')) else ('', None)
    開法, _, 只 = 值.partition(':')
    return (開法, 只.split('、') if 只 else None)

def _底(題: str) -> list:
    import re
    import 基本
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        前們, 問, _ = 接基本行.中文切題(題)
        return [接基本行.基本行(x) for x in (*前們, 問)]
    from . import 英文補格
    from .群和份 import 兩種算一群
    return 英文補格.補([兩種算一群(list(基本.讀(x))) for x in 題文正規.切句(re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', 題))])

def 沒人用的字(行: list) -> list:
    from 基本.查 import 字的用處
    提過 = {str(v) for x in 行 if 語.拆(x)[0] not in ('字', '沒讀', '疑') for v in 語.拆(x)[1].values()}
    位們 = {d['位'] for 種 in ('數', '修', '用處', '動', '詞', '代', '提到') for d in 語.取欄(行, 種)}
    倍 = [int(d['位']) + len(d['原字']) for d in 語.取欄(行, '數') if d['怎麼跟'] == '倍' and d['位']]
    位們 |= {d['位'] for d in 語.取欄(行, '字') if any((0 < int(d['位']) - x <= 4 for x in 倍))}
    return [d['原字'] for d in 語.取欄(行, '字') if d['號'] not in 提過 and d['位'] not in 位們 and ('沒說幾個' in 字的用處(d['原字'].lower()))]

def _根(字: str) -> str:
    import 詞形
    w = 字.lower()
    return 詞形.幹(w) or w

def 沒去處(底: list, 名: str, 行們: list) -> str:
    from .傳行 import 桌
    b = 桌(底[:-1])
    b.行 = [(名, 0, r) for r in 行們]
    if (漏 := b.漏的數()):
        return f'第 {漏[0][0]} 句的 {漏[0][1]} 沒有去處'
    用到 = lambda 數行: {x for r in 行們 if 數行 or 語.拆(r)[0] != '數' for 欄, v in 語.拆(r)[1].items() if 欄 not in ('句', '號', '數位') for x in (str(v), *(str(v).split() if 欄 == '數' else ()))}
    if (沒用 := [d['原字'] for d in 語.取欄(底[-1], '數') if d['怎麼跟'] in ('幾個', '其中') and d['值'][:1].isdigit() and (d['值'] not in 用到(d['怎麼跟'] == '幾個')) and (not _剛好那幾個(底, 行們, d)) and (d['原字'].lower() not in 數詞.冠)]):
        return f'問句的 {沒用[0]} 沒有去處'
    if 名 == '在裡面' and any((d['情形'] == '能' for d in 語.取欄(底[-1], '動'))):
        return '問的是能有幾個，不是現在有幾個'
    號 = lambda 行: {d['原字'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '編號'}
    if (別號 := (號(底[-1]) - set().union(*map(號, 底[:-1])))):
        return f"問的是 {'、'.join(sorted(別號))}，前面沒說過"
    認了 = {_根(w) for r in 行們 for x in 語.拆(r)[1].values() for w in str(x).replace('_', ' ').split()}
    扣 = {語.拆(r)[1]['數位'] for r in 行們 if 語.拆(r)[0] == '份'}
    from . import 每第幾個
    if 名 != 每第幾個.我 and (隔 := next((x for 行 in 底 for x in 每第幾個.找(行)), None)):
        return f'{隔[2]} 是隔幾個才一個，沒讀到'
    import 總數又說一次
    if 名 != '集合帳' and (k := 總數又說一次.哪一句又說(底[:-1])):
        return f'第 {k} 句說的是前面合起來的，不是又一次'
    from 讀者寫行 import 字表
    for k, 行 in enumerate(底[:-1], 1):
        代們 = {int(d['位']) + len(d['原字']) + 1 for d in 語.取欄(行, '代') if any((r['角色'] == '屬' and r['誰'] == d['號'] for r in 語.取欄(行, '角')))}
        if (自 := next((d['原字'] for d in 語.取欄(行, '字') if d['原字'].lower() in 字表()['強調是他自己的字'] and int(d['位']) in 代們), '')):
            return f'第 {k} 句的 {自} 說是他自己的，沒讀到'
    for k, 行 in enumerate(底[:-1], 1):
        字們 = {d['號']: d for 種 in ('詞', '字', '代') for d in 語.取欄(行, 種)}
        if (沒扣 := [字們[x]['原字'] for d in 語.取欄(行, '角') if d['角色'] == '除外' and (x := d['誰']) in 字們 and (not any((位 == f"{字們[y['誰']]['位']}@{k}" for y in 語.取欄(行, '角') if y['角色'] == '除外' and y['號'] == d['號'] and (y['誰'] in 字們) for 位 in 扣)))]):
            return f'第 {k} 句除了 {沒扣[0]}，沒有扣掉'
        if any((x.endswith(f'@{k}') or 語.拆(x)[1].get('句') == str(k) for x in 行們)) and (漏 := 沒人用的字(行)):
            return f"第 {k} 句有字沒讀到：{'、'.join(漏)}"
        if any((d['怎麼跟'] != '編號' and d['原字'].lower() not in 數詞.冠 for d in 語.取欄(行, '數'))):
            號字 = {d['號']: d['原字'] for 種 in ('詞', '字', '代', '動') for d in 語.取欄(行, 種)}
            if (沒 := [w for d in 語.取欄(行, '沒讀') if (w := 號字.get(d['號'], '')) and _根(w) not in 認了 and (not b.清了(k, 語.行('疑', d['號'], '沒讀到', '')))]):
                return f"第 {k} 句有字沒讀到：{'、'.join(沒)}"
        每的 = {d['號'] for d in 語.取欄(行, '角') if d['角色'] == '每'}
        時們 = {d['號']: d['原字'] for d in 語.取欄(行, '詞') if d['型別'] == '時間'}
        if (限 := [時們[d['誰']] for d in 語.取欄(行, '角') if d['號'] in 每的 and d['角色'] in ('處', '時') and (d['誰'] in 時們) and (_根(時們[d['誰']]) not in 認了)]):
            return f'第 {k} 句的 {限[0]} 說只有那些時候，沒有去處'
        數的 = {d['跟'] for d in 語.取欄(行, '數')} | {d['號'] for d in 語.取欄(行, '字') if d['原字'][:1].isdigit()}
        做的 = {d['號'] for d in 語.取欄(行, '角') if d['誰'] in 數的 and d['角色'] == '主'}
        for d in 語.取欄(行, '疑'):
            if (d['號'] in 數的 or (d['號'] in 做的 and '不是動詞' in d['為什麼'])) and (not b.清了(k, 語.行('疑', *d.values()))):
                return f"第 {k} 句的 {d['號']} 有疑：{d['為什麼']}"
    return ''

def _各樣分開(題: str) -> str:
    import 分開說
    import 題文正規
    if not 分開說.有各(題):
        return 題
    return ' '.join((' '.join((str(段) for 段, _ in 分開說.各樣(x))) or x for x in 題文正規.切句(題)))

def _剛好那幾個(底: list, 行們: list, d: dict) -> bool:
    名 = next((x['原形'] for x in 語.取欄(底[-1], '詞') if x['號'] == d['跟']), '')
    return bool(名) and d['值'] == str(sum((c['原名'] == 名 and c['幾個'] == '1' for c in 語.取欄(行們, '類別卡'))))

def 答(題: str, 只=None, 誰來答=None) -> dict:
    出, 因們, 各行, 底 = ({}, [], {}, None)
    題 = __import__('基本.換寫', fromlist=['如果問']).如果問(題)
    沒說們 = []
    if 只 and (錯名 := [x for x in 只 if x not in 們]):
        raise KeyError(f"整題零件沒有這幾支：{'、'.join(錯名)}")
    from . import 對數
    import 接基本行
    import 描述搬到前面
    題 = 描述搬到前面.從那天起(描述搬到前面.做幾天就變(_各樣分開(題 if 接基本行.中文題(題) else 描述搬到前面.問個數(題))))
    if 接基本行.那裡不知道是哪(題):
        return {'答': None, '誰': [], '因': 'there 是前面哪個地方，看不出來', '行們': []}
    for 起, 迄, 新 in reversed(__import__('基本.換寫', fromlist=['在旁邊的說法']).在旁邊的說法(題)):
        題 = 題[:起] + 新[0][0] + 題[迄:]
    for 名, 檔 in 們.items():
        if 只 and 名 not in 只:
            continue
        try:
            if __import__('一次拿幾成').塗了問剩(題) or __import__('一次拿幾成').最後的人說不準(題) or (名 == '群和份' and __import__('一次拿幾成').從剩下的再分(題)):
                因們.append(f'{名}：東西還在、或剩下的歸誰說不準')
                continue
            零件 = importlib.import_module(檔)
            if 名 in 指揮填表.宣告():
                v, 因, 行們 = 指揮填表.填(名, 題, 誰來答 or 沒人答)
            else:
                (v, 因, 行們), 來往 = 字條.收發(lambda 回, 做=零件.答: 做(題, 回), 誰來答 or 沒人答) if 名 in 會寫字條 else (零件.答(題), [])
                行們 = [*行們, *(x for x in 來往 if x not in 行們)]
        except Exception as e:
            v, 因, 行們 = (None, f'當掉了 {type(e).__name__}', [])
        各行[名] = 行們
        沒說們 += [因] if v is None and isinstance(因, 題目沒說) else []
        if v is not None:
            底 = 底 or _底(題)
            if (沒 := (('' if getattr(零件, '數還沒寫全', False) else 對數.沒連上(底, 行們)) if getattr(零件, '自己交代完', lambda _: False)(行們) else 沒去處(底, 名, 行們))):
                v, 因 = (None, 沒)
            elif (沒 := 跟前面.多算了(底[:-1], v)):
                v, 因 = (None, 沒)
        if v is None:
            因們.append(f'{名}：{因}') if 行們 or 因.startswith('當掉') else None
        else:
            出[名] = v
    if len(set(出.values())) > 1 and '一列數' in 出 and importlib.import_module(們['一列數']).挑了格(各行['一列數']):
        出 = {'一列數': 出['一列數']}
    if len(set(出.values())) > 1 and '哪天幾個' in 出:
        出 = {'哪天幾個': 出['哪天幾個']}
    if len(set(出.values())) == 1:
        return {'答': next(iter(出.values())), '誰': list(出), '因': '', '行們': [x for 名 in 出 for x in 各行[名] if 語.拆(x)[0] not in ('不懂', '空')]}
    沒說 = '' if 出 else next((str(x) for x in 沒說們), '')
    return {**({'題目沒說': 沒說} if 沒說 else {}), '答': None, '誰': list(出), '因': '兩支答得不一樣' if 出 else '；'.join(因們) or '都說不歸它', '行們': [x for 們行 in 各行.values() for x in 們行]}
_別支說沒說 = {'買單': ('：有幾個，題目沒說', '有一次動了幾個，沒說', '有幾個人一起分，沒說', '付出去多少，沒說'), '哪天幾個': ('做了幾個沒說', '有的沒說是哪一天', '跟前面說過的對不上')}

def 其實說了(旁: dict, 沒說: str) -> bool:
    if len(旁['誰']) != 1 or not any((x in 沒說 for x in _別支說沒說.get(旁['誰'][0], ()))):
        return False
    return 旁['誰'] != ['買單'] or __import__('概念.買單', fromlist=['補出沒說的']).補出沒說的(旁['行們'])

def 多讀到一件(旁: dict) -> bool:
    return '哪天幾個' in 旁['誰'] or any((d['怎麼算'].startswith('只算 ') for d in 語.取欄(旁['行們'], '補好'))) or any((語.取(旁['行們'], k) for k in ('單折', '單退', '滿減'))) or any((d['多少'] == '不算' for d in 語.取欄(旁['行們'], '單費'))) or any((d['論'] == '那些' for d in 語.取欄(旁['行們'], '單價'))) or any((d['問'].endswith('淨') for d in 語.取欄(旁['行們'], '求固每')))
