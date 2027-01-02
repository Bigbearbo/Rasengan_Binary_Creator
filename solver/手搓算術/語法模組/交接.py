# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import Counter
import 螺旋語 as 語
from 看表 import 拆, 事實們, 源們, 指揮帳

def 版():
    return 語.版本表()['交接']

def 直取(種, 欄) -> dict:
    return 版()['直取欄'].get(種, {}).get(欄, {})

def 看到的時(問的基本行) -> set:
    return {w.removeprefix('看到') for q in 語.取欄(問的基本行, '問法') for w in q['字'].split() if re.fullmatch('看到t\\d+', w)}

def 線索(種, 欄):
    b = 版()
    if 種 not in b['索取'] or not isinstance(欄, str) or (not 欄) or (':' in 欄):
        raise ValueError('未登記的交接索取')
    return f"{b['包']}v{b['起']}:{b['索取'][種]}:{欄}"

def 投影(行們, *, 新版=False):
    出, 段 = ([], {})
    for x in 行們:
        種 = 語.種類(x)
        if 新版 and 種 == '拆':
            d = 語.拆(x)[1]
            出.append(語.改(x, 原句=f"第{段.setdefault(d['原句'], len(段) + 1)}段", 補的='、'.join(re.findall('(?:^|、)([^=、]+)=', d['補的']))))
        elif 種 == '事實' and x.startswith('(') and x.endswith(')'):
            f = 拆(x)
            if f and (f[0] == '源' or 語.詞版(f[0])):
                出.append(x)
        elif 種 == '句':
            出.append(x)
        elif 種 == '填':
            出.append(語.改(x, 依據=''))
        elif 種 == '未定':
            出.append(語.改(x, 原句=''))
        elif 種 == '空':
            出.append(語.改(x, 原字=''))
        elif 新版 and 種 in 版()['出版本的行']:
            出.append(x)
    return 出

def _拒(狀態, 原因=''):
    if 狀態 not in 版()['狀態']:
        raise ValueError('未登記的索取狀態')
    return (None, 狀態 + ('：' + 原因 if 原因 else ''))

def 回字條(條, 表, 另表=None, 誰=None):
    b = 版()
    if 誰 is not None and 條['誰'] != 誰:
        return _拒('未授權', '字條作者與登記不符')
    if 另表 is not None:
        return _拒('未授權', '只能查上層的描述表')
    說 = 條['線索'].split(':')
    if len(說) != 3 or 說[0] != f"{b['包']}v{b['起']}" or 說[1] not in b['索取'].values():
        return _拒('未授權', '只接受登記的事實欄或關係欄')
    種, 欄 = 說[1:]
    號 = 條['問什麼']
    if 種 == b['索取']['事實欄']:
        候 = [f for f in 事實們(投影(表)) if len(f) > 2 and f[1] == 號]
        if len(候) != 1:
            return _拒('衝突' if 候 else '未登記')
        f = 候[0]
        名 = 語.版本表()['詞'].get(f[0], {}).get('參', [])
        參 = [x for x in f[3:] if not (isinstance(x, list) and x and (x[0] == '性質'))]
        if 欄 not in 名 or len(名) != len(參):
            return _拒('不適用')
        v = 參[名.index(欄)]
        if not isinstance(v, str):
            return _拒('不適用', '此欄不是單一值')
    else:
        if b['可供的關係'].get(欄) != '實體號':
            return _拒('未授權', '關係未登記為結構欄')
        帳 = 指揮帳(投影(表))
        if 號 not in 帳.提過 and (not any((f[1] == 號 for f in 帳.事實))):
            return _拒('未登記')
        候 = {d['值'] for d in 語.取欄(表, '歸') if d['代號'] == 號 and d['哪種'] == 欄}
        if len(候) != 1:
            return _拒('衝突' if 候 else '未定')
        v = 候.pop()
        if v not in 帳.提過:
            return _拒('未定', '關係尚未綁定到實體')
    if not v or v in {'x', '-x', '無', '沒寫', '沒說', '?', '未定'} or re.fullmatch('空\\d+|k\\d+', v):
        return _拒('未定')
    return (v, '')

def 合入(表, 新, 誰):
    if not isinstance(新, (list, tuple)) or any((not isinstance(x, str) for x in 新)):
        raise ValueError('回的不是行列表')
    原 = 投影(表, 新版=True)
    次 = Counter((f[1] for f in 事實們(原) if len(f) > 2))
    源次 = Counter((拆(x)[1] for x in 原 if x.startswith('(源 ')))
    已有 = {k for k, n in 次.items() if n == 1 and 源次[k] == 1}
    占 = set(次) | set(源們(原))
    新事, 新源, 依據, 展 = ({}, set(), {}, {})
    已展 = {d['原號'] for d in 語.取欄(表, '展開')}
    for x in 新:
        if 語.種類(x) == '衍生':
            d = 語.拆(x)[1]
            號, 從 = (d['號'], d['從'].split())
            if 號 in 依據 or not 從 or len(set(從)) != len(從) or (not re.fullmatch('[\\w.·-]+', d['規則'])) or (d['誰寫的'] != 誰):
                raise ValueError('衍生的號、依據、規則或作者不對')
            依據[號] = set(從)
            continue
        if 語.種類(x) == '展開':
            d = 語.拆(x)[1]
            原號, 新號們 = (d['原號'], d['新號們'].split())
            if 原號 not in 已有 or 原號 in 已展 or 原號 in 展 or (not 新號們) or (len(set(新號們)) != len(新號們)) or (not re.fullmatch('[\\w.·-]+', d['規則'])) or (d['誰寫的'] != 誰):
                raise ValueError('展開只能一次取代已存在的事實，並寫出新號與規則')
            展[原號] = set(新號們)
            continue
        if 語.種類(x) != '事實':
            raise ValueError('整理只能附加事實、來源和衍生')
        f = 拆(x)
        if len(f) < 4 or not isinstance(f[1], str) or (not re.fullmatch('S\\d+\\.[^\\s()]+', f[1])) or (f[1] in 占):
            raise ValueError('新事實號與原表衝突或不合法')
        號 = f[1]
        if f[0] == '源':
            if len(f) < 6 or 號 in 新源 or f[2] != 誰:
                raise ValueError('來源不完整、重複或不是本零件')
            新源.add(號)
        else:
            if not isinstance(f[0], str) or not 語.詞版(f[0]) or (not isinstance(f[2], str)) or (not re.fullmatch('t\\d+', f[2])) or (號 in 新事):
                raise ValueError('未登記、重複事實或時點錯')
            規 = 語.版本表()['詞'][f[0]].get('參')
            if 規 is not None and len(規) != len([x for x in f[3:] if not (isinstance(x, list) and x and (x[0] == '性質'))]):
                raise ValueError('新事實欄數與登記不合')
            from 事實種類 import 攤
            if {'x', '-x'} & set(攤(f[3:])):
                raise ValueError('描述整理不能寫問的格')
            新事[號] = f
    if set(新事) != 新源 or set(新事) != set(依據):
        raise ValueError('每個新事實都必須有且只有一筆來源和衍生')
    待 = dict(依據)
    可用 = set(已有)
    while 待:
        進 = {k for k, refs in 待.items() if refs <= 可用}
        if not 進:
            raise ValueError('衍生的依據不存在或成圈')
        可用 |= 進
        待 = {k: v for k, v in 待.items() if k not in 進}
    for 原號, 新號們 in 展.items():
        if not 新號們 <= set(新事) or any((原號 not in 依據[號] for 號 in 新號們)):
            raise ValueError('展開的每筆新事實都須直接引用被展開的原號')
    return [*表, *新]

def 問那件事就看原話(表, 問行們):
    問的 = {f[0] for f in 事實們(問行們) if f[0] != '源'}
    做流們 = {f[1] for f in 事實們(表) if f[0] == '做流'}
    新 = {k for d in 語.取欄(表, '展開') if d['原號'] in 做流們 and d['規則'] == '每次乘幾次' for k in d['新號們'].split()}
    if not 新 or not 問的 or (not 問的 <= {'做率', '做量', '做流', '移轉'}) or any((新 & set(d['從'].split()) for d in 語.取欄(表, '衍生'))):
        return 表
    return [x for x in 表 if not (語.種類(x) == '事實' and 拆(x)[1] in 新 or (語.種類(x) == '衍生' and 語.拆(x)[1]['號'] in 新) or (語.種類(x) == '展開' and set(語.拆(x)[1]['新號們'].split()) <= 新))]

def 運算投影(表):
    展 = 語.取欄(表, '展開')
    if not 展:
        return 表
    舊 = {d['原號'] for d in 展}
    次 = Counter((f[1] for f in 事實們(投影(表, 新版=True)) if len(f) > 2))
    事 = {k for k, n in 次.items() if n == 1}
    依 = {d['號']: set(d['從'].split()) for d in 語.取欄(表, '衍生')}
    if len(舊) != len(展):
        raise ValueError('原事實有兩筆展開')
    for d in 展:
        新 = set(d['新號們'].split())
        if not 新 or d['原號'] not in 事 or 新 & {d['原號']} or (not 新 <= 事) or any((d['原號'] not in 依.get(k, ()) for k in 新)):
            raise ValueError('展開引用已失效，不能送模擬')
    待 = {d['原號']: set(d['新號們'].split()) & 舊 for d in 展}
    while 待:
        末 = {k for k, refs in 待.items() if not refs}
        if not 末:
            raise ValueError('展開互相成圈')
        待 = {k: v - 末 for k, v in 待.items() if k not in 末}
    return [x for x in 表 if 語.種類(x) != '展開' and (not (語.種類(x) == '事實' and (f := 拆(x))[0] != '源' and (len(f) > 2) and (f[1] in 舊)))]

def 問格成行(條, 表, 問的基本行, 誰):
    d = 語.拆(條)[1]
    if d['誰寫的'] != 誰:
        raise ValueError('問格作者與登記不符')
    主表 = 投影(運算投影(表))
    帳 = 指揮帳(主表)
    候 = [f for f in 帳.事實 if f[1] == d['事實號']]
    if len(候) != 1:
        raise ValueError('問格沒有唯一有效事實')
    f = 候[0]
    if sum((拆(x)[1] == f[1] for x in 主表 if x.startswith('(源 '))) != 1:
        raise ValueError('問格的來源不唯一或沒有來源')
    欄 = 語.版本表()['詞'].get(f[0], {}).get('參', [])
    規 = 直取(f[0], d['欄'])
    if not 規 or len(f[3:]) != len(欄):
        raise ValueError('這種欄還沒有直取接線')
    時 = 看到的時(問的基本行)
    if 規['看時候'] and 時 != {f[2]}:
        raise ValueError('問格與指揮選定的時點不合')
    if any((帳.填.get(f[3 + 欄.index(k)], f[3 + 欄.index(k)]) not in 帳.提過 for k in 規['實體'])):
        raise ValueError('問格的實體還沒對上')
    from 看表 import 換空格
    格 = lambda g: [x for k, x in enumerate(換空格(g[2:], 帳.填)) if (k or 規['看時候']) and k != 1 + 欄.index(d['欄'])]
    if sum((g[0] == f[0] and 格(g) == 格(f) for g in 帳.事實)) != 1:
        raise ValueError('舊查表尚不能分開這幾個同格事實')
    原源 = 源們(主表)[f[1]]
    if 原源[4] not in 規['角色']:
        raise ValueError('這個量的來源角色還沒有直取接線')
    原行 = next((x for x in 主表 if x.startswith('(') and (not x.startswith('(源 ')) and (拆(x)[1] == f[1])))
    引 = 拆(原行, 留引=True)
    if any((not isinstance(x, str) for x in 引)):
        raise ValueError('問格含尚未接線的子欄')
    已有 = {g[1] for g in 事實們(投影(表))} | set(源們(投影(表)))
    句號 = 帳.句號 + 1
    號 = next((f'S{句號}.{i}' for i in range(1, len(已有) + 2) if f'S{句號}.{i}' not in 已有))
    引 = [帳.填.get(x, x) if k > 2 else x for k, x in enumerate(引)]
    引[1], 引[3 + 欄.index(d['欄'])] = (號, 'x')
    引[2] = next(iter(時)) if len(時) == 1 else 引[2]
    return ['(' + ' '.join(引) + ')']
