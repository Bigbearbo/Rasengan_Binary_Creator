# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import 數詞
import 載入
import 螺旋語 as 語
from .傳行 import 清憑
我 = '比例'
字 = json.loads(載入.檔('概念/字表_比例.json').read_text(encoding='utf-8'))
_分, _整, _合, _有 = (字['分'], 字['整個'], 字['合起來'], 字['有'])

class _不懂(Exception):
    pass

def _單(詞) -> str:
    import 詞形
    return 詞形.幹(詞['原形'].lower()) or 詞['原形'].lower()

def 名(詞, 行們) -> str:
    修 = [d['修'].lower() for d in sorted(語.取欄(行們, '修'), key=lambda d: int(d['位'] or 0)) if d['號'] == 詞['號'] and d['修'].lower() not in 字['不算名字的形容']]
    return ' '.join([*修, 詞['原字'] if 詞['型別'] == '人' and 詞['原字'][:1].isupper() and 詞['原形'][:1].isupper() else _單(詞)])

def _名帶前字(詞, 行們) -> str:
    沒讀 = {d['號'] for d in 語.取欄(行們, '沒讀')}
    前 = [d['原字'].lower() for d in 語.取欄(行們, '字') if d['號'] in 沒讀 and d['位'] and (int(d['位']) + len(d['原字']) + 1 == int(詞['位']))]
    return ' '.join([*前, 名(詞, 行們)])

def _比值(行們, 詞們) -> tuple:
    if len((比的 := [n for n in 語.取欄(行們, '數') if n['怎麼跟'] == '比' and n['跟'] in 詞們])) > 1:
        return ([n['值'] for n in 比的], 比的)
    for 種 in ('字', '數'):
        for d in 語.取欄(行們, 種):
            if re.fullmatch('\\d+(?::\\d+)+', d['原字']):
                頭 = int(d['位'])
                return (d['原字'].split(':'), [n for n in 語.取欄(行們, '數') if 頭 <= int(n['位'] or -1) < 頭 + len(d['原字'])])
    位 = next((int(d['位']) for d in 詞們.values() if d['原形'] in 字['比']))
    後 = [n for n in 語.取欄(行們, '數') if int(n['位'] or -1) > 位 and n['值'].isdigit() and (n['原字'].lower() not in 數詞.冠)]
    到 = [int(d['位']) for d in 語.取欄(行們, '串') if d['原字'].lower() == 'to']
    串 = 後[:1]
    for n in 後[1:]:
        if any((p == int(串[-1]['位']) + len(串[-1]['原字']) + 1 and int(n['位']) == p + 3 for p in 到)):
            串.append(n)
        else:
            break
    if len(串) > 1:
        return ([n['值'] for n in 串], 串)
    raise _不懂('幾比幾，沒讀到')

def 讀(行們) -> list:
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞')}
    有比 = any((d['原形'] in 字['比'] for d in 詞們.values()))
    每 = [n for n in 語.取欄(行們, '數') if n['值'] in ('every', 'each') and n['跟'] in 詞們 and (n['怎麼跟'] != '其中')]
    try:
        if 有比:
            return _照比(行們, 詞們)
        if 每:
            return _每幾個(行們, 詞們, 每)
        return _幾份幾份(行們, 詞們)
    except _不懂 as e:
        return [語.行('不懂', 我, str(e), '')]
    return []

def 是多少(行們, 說法) -> list:
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角 = 語.取欄(行們, '角')
    動們 = [a['號'] for a in 角 if a['角色'] == '主' and a['誰'] in 詞們 and (詞們[a['誰']]['原形'].lower() in 說法)]
    字 = {d['號']: d for d in 語.取欄(行們, '字')}
    位們 = [字[a['誰']]['位'] for a in 角 if a['號'] in 動們 and a['角色'] == '樣' and (a['誰'] in 字)]
    return [n for n in 語.取欄(行們, '數') if n['位'] in 位們 and re.fullmatch('\\d+(?:/\\d+)?', n['值'])]

def _寫(種們, 比, 樣, 數們, 總=None, 物='') -> list:
    比 = [str(b) for b in 比]
    if len(種們) not in (0, len(比)) or len(set(種們)) != len(種們) or '0' in 比:
        raise _不懂('幾種東西和幾個數，對不起來')
    用 = [n for n in 數們] + ([總] if 總 else [])
    return [語.行('比', '；'.join(種們), ' '.join(比), 樣, 總['值'] if 總 else '', 物, ' '.join((n['值'] for n in 用)), ' '.join((n['位'] for n in 用)))]

def _省的(行們, 詞) -> list:
    中 = next((int(d['位']) for d in 語.取欄(行們, '串') if d['原字'].lower() == 'and' and int(d['位']) < int(詞['位'])), None)
    字 = [d for d in 語.取欄(行們, '字') if d['位'] and d['原字'].isalpha() and (int(d['位']) < int(詞['位']))]
    if 中 is None or len(字) != 2 or (not int(字[0]['位']) < 中 < int(字[1]['位'])):
        return []
    return [f"{d['原字'].lower()} {詞['原形'].lower()}" for d in 字]

def _照比(行們, 詞們) -> list:
    if any((n['值'] == 'x' for n in 語.取欄(行們, '數'))):
        raise _不懂('問的是幾比幾')
    比, 比數 = _比值(行們, 詞們)
    用 = {n['位'] for n in 比數}
    他數 = [n for n in 語.取欄(行們, '數') if n['位'] not in 用 and n['值'] != 'total' and (n['原字'].lower() not in 數詞.冠)]
    動 = [d for d in 語.取欄(行們, '動')]
    if any((d['情形'] not in ('發生', '沒說') for d in 動)):
        raise _不懂('沒發生的事')
    比號 = next((k for k, d in 詞們.items() if d['原形'] in 字['比']))
    角 = 語.取欄(行們, '角')
    of = [d for d in 角 if d['號'] == 比號 and d['角色'] in ('內', '到') and (d['誰'] in 詞們)]
    清 = [r for d in 語.取欄(行們, '疑') for r in 清憑(行們, d, 我)]
    共 = [n for n in 是多少(行們, _合) if n in 他數]
    他數 = [n for n in 他數 if n not in 共]
    幾個 = [n for n in 他數 if n['跟'] in 詞們 and n['值'] == str(len(比)) and (詞們[n['跟']]['單複'] == '多')]
    接 = {a['誰'] for a in 角 if a['角色'] in ('內', '處', '到')} | {d['號'] for d in 語.取欄(行們, '沒讀')}
    到 = any((d['角色'] == '到' for d in of))
    外 = [] if 到 else [n for n in 他數 if n not in 幾個 and n['跟'] in 接 and (int(n['位']) > int(詞們[比號]['位'] or 0))]
    of = [d for d in of if d['誰'] not in [n['跟'] for n in 外]]
    他們 = any((d['線索'] == '多' and any((a['誰'] == d['號'] and (a['號'] == 比號 or a['角色'] == '主') for a in 角)) for d in 語.取欄(行們, '代') if not 共 or int(d['位']) < int(詞們[比號]['位'] or 0)))
    領 = [d for d in 動 if d['原形'] in 字['問的有'] and any((a['號'] == d['號'] and a['角色'] == '受' and (a['誰'] in 詞們) and (詞們[a['誰']]['原形'] in 字['一份']) for a in 角))]
    if any((d['原形'] in 字['混'] for d in 動)) and (not of):
        return _混(行們, 詞們, 比, 比數, 他數, 動) + 清
    if any((d['原形'] not in (*_有, *_分) and d not in 領 for d in 動)):
        raise _不懂('照比例做了什麼，讀不懂')
    if len(of) == 1 and (not 他數) and (not 共) and (len((配們 := [n['跟'] for n in 比數 if n['怎麼跟'] == '比' and n['跟'] in 詞們])) == len(比) == len({*配們}) > 1) and (of[0]['誰'] in 配們):
        return _寫([_名帶前字(詞們[h], 行們) for h in 配們], 比, '東西', 比數) + 清
    if len(of) == 1 and 詞們[of[0]['誰']]['單複'] == '多':
        if 他數 and 他數 != 幾個:
            raise _不懂('比的那句還說了別的數')
        return _寫([], 比, '沒名字', 比數 + 幾個, 共[0] if 共 else None, 名(詞們[of[0]['誰']], 行們)) + 清
    if of:
        if 他數 or 共:
            raise _不懂('比的那句還說了別的數')
        序 = [詞們[d['誰']] for d in sorted(of, key=lambda d: int(詞們[d['誰']]['位']))]
        種 = [名(d, 行們) for d in 序]
        if len(種) == 2 and 種[1].split()[0] in _整:
            return _寫([種[0], ' '.join(種[1].split()[1:])], 比, '占全部', 比數) + 清
        return _寫(種, 比, '人分' if all((x[:1].isupper() for x in 種)) else '東西', 比數) + 清
    if len(幾個) == 1 and 他數 == 幾個:
        return _寫([], 比, '沒名字', 比數 + 幾個, 共[0] if 共 else None, 名(詞們[幾個[0]['跟']], 行們)) + 清
    if 他們 and (not 他數) and (not any((d['原形'] in _分 for d in 動))):
        return _寫([], 比, '他們', 比數, 共[0] if 共 else None) + 清
    if 領 or any((d['原形'] in _分 for d in 動)):
        物 = [n for n in 他數 if n['跟'] in 詞們]
        沒說 = [詞們[a['誰']] for a in 角 if a['角色'] == '受' and a['誰'] in 詞們 and (詞們[a['誰']]['型別'] == '錢')] if not 他數 else []
        if (len(物) != 1 or len(他數) != 1) and len(沒說) != 1:
            raise _不懂('分的是多少，沒讀到')
        東 = 沒說[0] if 沒說 else 詞們[物[0]['跟']]
        人 = [d for d in 詞們.values() if d['型別'] == '人' and d['原字'][:1].isupper()]
        其他 = [d['原字'] for d in 詞們.values() if d is not 東 and d not in 人 and (d['原形'] not in (*字['不是東西'], *(字['一份'] if 領 else ())))]
        if 其他:
            raise _不懂(f'{其他[0]} 是分給誰還是分什麼，沒讀到')
        return _寫([d['原字'] for d in sorted(人, key=lambda d: int(d['位']))], 比, '人分' if 人 else '沒名字', 比數, 物[0] if 物 else None, 'dollar' if 沒說 else 名(東, 行們)) + 清
    if len(外) == 1 and 他數 == 外 and (not 共):
        總 = 外[0]
    elif 他數 or 共:
        raise _不懂('比的那句還說了別的數')
    else:
        總 = None
    if not 動 or any((d['原形'] not in _有 for d in 動)):
        raise _不懂('照比例做了什麼，讀不懂')
    受 = [d['誰'] for d in 角 if d['角色'] == '受' and d['誰'] in 詞們 and (d['誰'] != 比號)]
    if not 受:
        受 = [d['誰'] for d in 角 if d['角色'] == '主' and d['誰'] in 詞們 and (d['誰'] != 比號) and (d['號'] in [x['號'] for x in 動 if x['原形'] == 'be'])]
    配 = [n['跟'] for n in 比數 if n['怎麼跟'] == '比']
    種 = [名(詞們[h], 行們) for h in (配 if {*配} == {*受} else sorted(dict.fromkeys(受), key=lambda h: int(詞們[h]['位'])))]
    if len(種) == 1 and len(比) == 2 and (並 := _省的(行們, 詞們[受[0]])):
        種 = 並
    if not 種:
        raise _不懂('比的是哪幾種，沒讀到')
    return _寫(種, 比, '東西', 比數, 總, 名(詞們[總['跟']], 行們) if 總 else '') + 清

def _混(行們, 詞們, 比, 比數, 他數, 動) -> list:
    料們 = [n['跟'] for n in 比數 if n['怎麼跟'] == '比' and n['跟'] in 詞們]
    if 他數 or len(料們) != len(比) or any((d['原形'] not in (*字['混'], 'be') for d in 動)):
        raise _不懂('照比例混了什麼，讀不懂')
    做 = {d['號'] for d in 動 if d['原形'] != 'mix'}
    成 = {a['誰'] for a in 語.取欄(行們, '角') if a['角色'] == '受' and a['號'] in 做 and (a['誰'] in 詞們)} - {*料們}
    if len(成) > 1:
        raise _不懂('混成什麼，讀不懂')
    return _寫([名(詞們[h], 行們) for h in 料們], 比, '混', 比數, None, 名(詞們[成.pop()], 行們).lower() if 成 else '')

def _幾份幾份(行們, 詞們) -> list:
    角 = 語.取欄(行們, '角')
    們, 份字 = ([], {*字['一份一份']})
    for n in 語.取欄(行們, '數'):
        if n['跟'] not in 詞們 or n['怎麼跟'] != '幾個' or n['原字'].lower() in 數詞.冠:
            continue
        d = 詞們[n['跟']]
        內 = [詞們[a['誰']] for a in 角 if a['號'] == d['號'] and a['角色'] == '內' and (a['誰'] in 詞們)]
        if d['原形'].lower() in 份字 and len(內) == 1:
            們.append((n, 名(內[0], 行們)))
        elif (m := 名(d, 行們).split())[0] in 份字 and len(m) > 1:
            們.append((n, ' '.join(m[1:])))
        else:
            return []
    動 = 語.取欄(行們, '動')
    if len(們) < 2 or not all((n['值'].isdigit() for n, _ in 們)) or any((d['原形'] not in (*字['混'], *_有) for d in 動)):
        return []
    料名 = {m for _, m in 們}
    成 = {名(詞們[a['誰']], 行們) for a in 角 if a['誰'] in 詞們 and (a['角色'] == '受' and any((d['號'] == a['號'] and d['原形'] in 字['混'] and (d['原形'] != 'mix') for d in 動)) or (a['角色'] == '主' and 詞們[a['誰']]['型別'] != '人'))}
    成 = {x for x in 成 if x not in 料名 and x.split()[0] not in 份字}
    if len(成) > 1:
        raise _不懂('混成什麼，讀不懂')
    return _寫([m for _, m in 們], [n['值'] for n, _ in 們], '混', [n for n, _ in 們], None, 成.pop() if 成 else '') + [r for d in 語.取欄(行們, '疑') for r in 清憑(行們, d, 我)]

def _每幾個(行們, 詞們, 每) -> list:
    數 = [n for n in 語.取欄(行們, '數') if n['值'].isdigit() and n['跟'] in 詞們 and (n['原字'].lower() not in 數詞.冠)]
    if len(每) != 1 or any((詞們[n['跟']]['型別'] in ('錢', '時間', '度量') for n in 數)):
        return []
    角 = 語.取欄(行們, '角')
    if 每[0]['怎麼跟'] == '其中':
        return []
    底 = [n for n in 數 if n['跟'] == 每[0]['跟']]
    上 = [n for n in 數 if n['跟'] != 每[0]['跟']]
    空的 = any((a['角色'] == '主' and a['誰'] == '空' for a in 角))
    if not 底 and 每[0]['值'] == 'each' and 空的 and (not any((a['誰'] == 每[0]['跟'] and a['角色'] in ('主', '受') for a in 角))):
        底 = [dict(每[0], 值='1')]
    if len(底) != 1 or not 上 or any((d['原形'] not in _有 for d in 語.取欄(行們, '動'))):
        return []
    配 = [n for n in 上 if any((a['號'] == n['跟'] and a['誰'] == 每[0]['跟'] for a in 角))] if len(上) > 1 else 上
    別 = [n for n in 上 if n not in 配]
    if len(配) != 1 or len(別) > 1:
        return [語.行('不懂', 我, '一句還說了別的數', '')]
    總 = 別[0] if 別 else None
    對 = sorted((底[0], 配[0]), key=lambda n: int(n['位']))
    return _寫([名(詞們[n['跟']], 行們) for n in 對], [n['值'] for n in 對], '東西', [n for n in 對 if n['原字'].lower() != 'each'], 總, 名(詞們[總['跟']], 行們) if 總 else '') + [r for d in 語.取欄(行們, '疑') for r in 清憑(行們, d, 我)]
