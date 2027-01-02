# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
我 = '整理_群和份'
_數 = re.compile('\\d+(?:/\\d+)?')

def 基本(句: str) -> list:
    import 基本 as 讀基本
    from 概念 import 群和份, 英文補格
    return 群和份.兩種算一群(英文補格.就是那幾個(list(讀基本.讀(句))))

def _那群(行們: list, 幾個: str) -> tuple:
    們 = [x[1:-1].split() for x in 行們 if x.startswith('(量 ') and x[1:-1].split()[-1] == 幾個]
    填 = {d['代號']: d['填了'] for d in 語.取欄(行們, '填')}
    return tuple((填.get(w, w) for w in 們[0][3:5])) if len(們) == 1 and len(們[0]) == 6 else ()

def _一句一塊(行們: list) -> dict:
    塊, 現, 上 = ({}, -1, None)
    for i, x in enumerate(行們):
        if 語.種類(x) == '句':
            下 = 行們[i + 1] if i + 1 < len(行們) else ''
            原 = next((d.get('原句', '') for d in 語.取欄([下], '拆')), '') if 語.種類(下) == '拆' else ''
            if not 原 or 原 != 上:
                現 += 1
            上 = 原 or None
        塊.setdefault(現, []).append(x)
    return 塊

def _數的東西(基本行: list, 除了: str) -> set:
    from 概念 import 群和份
    料 = 群和份.看(基本行, 0)
    return {群和份.根(料.名(d['跟'])) for d in 語.取欄(基本行, '數') if d['怎麼跟'] == '幾個' and d['值'] != 除了 and (d['跟'] in 料.卡)}

def _寫(樣: str) -> str:
    import 數詞
    字 = {str(v): k for k, v in 數詞.個.items()}
    return re.sub('\\d+', lambda m: 字.get(m[0], '-'.join((字[c] for c in m[0]))), 樣)

def 收(基本們: list, 行們: list, 都懂: bool=False) -> list:
    from 概念 import 群和份
    if bool(語.取欄(行們, '不懂')) == 都懂:
        return 行們
    份行 = 群和份.讀全(基本們)
    if any((_後來加的(d, 基本們[int(d['句']) - 1]) or _走了又來 & {w['原字'].lower() for 種 in ('字', '修') for w in 語.取欄(基本們[int(d['句']) - 1], 種) if '原字' in w} | _走了又來 & {*d['樣'].split()} for d in 語.取欄(份行, '份'))):
        return 行們
    if any(({u['號'] for u in 語.取欄(基本們[int(d['句']) - 1], '用處') if u['哪種'] == '每一個'} & _那幾個(d, 基本們[int(d['句']) - 1]) for d in 語.取欄(份行, '份'))):
        return 行們
    if any(('又一份' == u['哪種'] and any((w['號'] == u['號'] and w['級'] == '比較' and (料前.lower() in ('some', 'a few')) for w, 料前 in _前一個字(基本們[int(d['句']) - 1]))) for d in 語.取欄(份行, '份') for u in 語.取欄(基本們[int(d['句']) - 1], '用處'))):
        return 行們
    if any((d['句'] == e['句'] and any((u['哪種'] == '每一個' for u in 語.取欄(基本們[int(d['句']) - 1], '用處'))) and any((n['值'] == 'each' and n['怎麼跟'] == '其中' and (n['跟'] in _那幾個({'值': e['值']}, 基本們[int(d['句']) - 1])) for n in 語.取欄(基本們[int(d['句']) - 1], '數'))) for d in 語.取欄(份行, '份') for e in 語.取欄(份行, '整'))):
        return 行們
    if any((w['原字'].lower() == 'still' and any((int(c['位']) < int(w['位']) and c['號'] in _那幾個(d, 基本們[int(d['句']) - 1]) for c in 語.取欄(基本們[int(d['句']) - 1], '詞') if c['位'])) for d in 語.取欄(份行, '份') if '/' in d['值'] for w in 語.取欄(基本們[int(d['句']) - 1], '字') if w['位'])):
        return 行們
    if any((d['哪種'] == '其餘' for 行 in 基本們[:-1] for d in 語.取欄(行, '用處'))) and (not any((d['值'] == '其餘' for d in 語.取欄(份行, '份')))) and 份行:
        return 行們
    整, 份 = (語.取欄(份行, '整'), _平分開(語.取欄(份行, '整'), _份裡再分(語.取欄(份行, '整'), 語.取欄(份行, '份')), 基本們))
    份 = [{**d, '值': d['值'].rstrip('*'), **({'原值': d['值'].rstrip('*')} if '原值' not in d else {})} for d in 份]
    頂層 = {'群1', *(d['號'] for d in 份 if d['從'] == '群1' and '不' not in d['樣'].split())}
    if len(整) != 1 or not 份 or len(份行) != 1 + len(語.取欄(份行, '份')) or (not 整[0]['值'].isdigit()) or any((d['從'] not in 頂層 or not d['樣'] or (not (_數.fullmatch(d['值']) or d['值'] == '其餘')) for d in 份)):
        return 行們
    份句 = {int(d['句']) - 1 for d in 份}
    正 = {d['樣'] for d in 份 if '不' not in d['樣'].split()}
    份 = [d for d in 份 if not (d['值'] == '其餘' and '不' in d['樣'].split() and (' '.join((w for w in d['樣'].split() if w != '不')) in 正))]
    if 都懂 and len(份) > 1 and all((d['從'] == '群1' and d['值'] != '其餘' and ('不' not in d['樣'].split()) for d in 份)) and 群和份.不重疊(份行):
        同動 = set.intersection(*({群和份.根(v['原形']) for v in 群和份.看(基本們[int(d['句']) - 1], 0).動們 if v['情形'] == '發生'} & {*d['樣'].split()} for d in 份))
        if len(同動) == 1:
            份 = [*份, {**份[-1], '號': '份餘', '樣': f'{_沒做}{next(iter(同動))}', '值': '其餘', '原值': '其餘'}]
    塊 = _一句一塊(行們)
    賣掉 = [(_走掉的(d, 基本們[int(d['句']) - 1]), _走掉的({**d, '原值': '1'}, 基本們[int(d['句']) - 1])) for d in 份]
    if any((走 for 走, _ in 賣掉)) and any((也走 and (not 走) for 走, 也走 in 賣掉)):
        return 行們
    整句, 幾個 = (int(整[0]['句']) - 1, 整[0]['值'])
    if 都懂 and any((x.startswith('(源 ') and x.split()[4] == '持有·一起分' for x in 塊.get(整句, []))) and any((料.類.get(v['號']) == '拿到' and any((料.是人(x) for x in 料.誰(v['號'], '主'))) for d in 份 for 料 in [群和份.看(基本們[int(d['句']) - 1], 0)] for v in 料.動們)):
        return 行們
    if any((_數的東西(基本們[整句], '') & _數的東西(基本們[int(d['句']) - 1], d['值']) - {群和份.根(整[0]['名'])} and any((w.isdigit() for w in d['樣'].split())) for d in 份)):
        return 行們
    那 = _那群([x for k, 們 in 塊.items() if k not in 份句 for x in 們], 幾個) or (_那群(行們, 幾個) if 都懂 else ())
    重寫 = 份句 if 那 and (not 都懂) else {*份句, 整句}
    留 = [x for k, 們 in sorted(塊.items()) if k not in 重寫 for x in 們]
    if 語.取欄(留, '不懂') or any((k not in 塊 and k not in 重寫 for k in range(len(基本們)))):
        return 行們
    號 = {k: min((int(d['號']) for d in 語.取欄(塊.get(k, []), '句')), default=100 + k) for k in 重寫}
    出 = list(留)
    提到 = next((d['提到'] for d in 語.取欄(塊.get(整句, []), '句')), '')
    if not 那:
        import 詞形
        名 = {x.split('=')[0]: x.split('=')[2].split('@')[0].removesuffix('·多') for x in 提到.split('、') if x}
        號們 = [h for h, w in 名.items() if 整[0]['名'] in (w, 詞形.單(w))] or [h for h, w in 名.items() if 詞形.單(w.split()[-1]) == 整[0]['名'].split()[-1]] or [h for h, w in 名.items() if 詞形.單(w.split()[0]) == 整[0]['名']]
        if len(號們) != 1:
            return 行們
        那 = ('那裡', 號們[0])
    if any((not _樣子(d, 基本們[int(d['句']) - 1], 1, 幾個) for d in 份)):
        return 行們
    if any((a is not b and a['從'] == b['從'] and ('其餘' not in (a['值'], b['值'])) and ({*a['樣'].split()} <= {*b['樣'].split()}) for a in 份 for b in 份)):
        return 行們
    裡們, 加提到 = _份裡的份(份, 整[0]['名'], 那[1], 提到, 幾個)
    同堆 = lambda d: [e for e in 份 if 裡們[e['號']] == 裡們[d['號']]]
    分好 = lambda d: ' (性質 分好的)' if len(同堆(d)) > 1 and len(份) == len(同堆(d)) and 群和份.不重疊(份行) else ''
    if 那[0] == '那裡' and (not any((x.startswith('填｜') and '｜那裡｜' in x for x in 出))):
        出 += [語.行('空', '空899', '人', '', 我), 語.行('填', '空899', '那裡', '沒說在哪，記在那裡', '', 我)]
        那 = ('空899', 那[1])
    for k in sorted(重寫):
        出.append(語.行('句', 號[k], '、'.join((x for x in (提到, *加提到) if x)) if k == 整句 else '、'.join(加提到) if 整句 not in 重寫 and k == min(重寫) else ''))
        事實 = [(f'(量 {{}} t0 {那[0]} {那[1]} {幾個})', '持有', 整[0]['名'], 幾個, '')] if k == 整句 else []
        事實 += [(f"(移轉 {{}} t1 {那[0]} 外 {那[1]} {d['值']})", 走, d['樣'], d['值'], '') if (走 := _走掉的(d, 基本們[k])) else (f'''(份 {{}} t0 {那[0]} {裡們[d['號']]} "{_寫(_樣子(d, 基本們[k], sum((e['句'] == d['句'] for e in 份)), 幾個))}" {d['值']}{(' (性質 非)' if '不' in d['樣'].split() else 分好(d))})''', '佔一份', d['樣'], d['值'], d['原值']) for d in 份 if int(d['句']) - 1 == k]
        for i, (行, 種, 字, 值, 原值) in enumerate(事實, 1):
            if 值 == '其餘':
                行 = 行.replace(' 其餘', f' 空{900 + 10 * 號[k] + i}')
                出 += [語.行('空', f'空{900 + 10 * 號[k] + i}', '數', 'the rest@0', 我), 語.行('填', f'空{900 + 10 * 號[k] + i}', '其餘', 'the rest：整群扣掉講過的', '', 我)]
                值 = 'the rest'
            出 += [行.format(f'S{號[k]}.{i}'), f'''(源 S{號[k]}.{i} {我} 句{號[k]} {種} _ (文 條@0 "{字}") (文 值@0 "{值}"){(_做過(基本們[k]) if 種 == '持有' else _順便說的(字, 原值, 基本們[k]))})''']
    說了 = {幾個, *(d['值'].rstrip('*') for d in (*份, *語.取欄(份行, '份')))}
    if any((d['原字'][:1].isdigit() and d['值'] not in 說了 and any((c['號'] == d['跟'] and c['型別'] in ('度量', '錢', '時間') for c in 語.取欄(基本們[k], '詞'))) for k in 重寫 for d in 語.取欄(基本們[k], '數'))):
        return 行們
    認領 = {d.get('數位') for d in (*份, *語.取欄(份行, '份'))} - {None, ''}
    沒位 = {d['值'].rstrip('*') for d in 份 if not d.get('數位')}
    在哪 = {(k, c['號']): c['位'] for k in 重寫 for c in 語.取欄(基本們[k], '詞')}
    時間的 = {c['號'] for k in 重寫 for c in 語.取欄(基本們[k], '詞') if c['型別'] == '時間'}
    if any((n['值'].isdigit() and int(n['值']) > 1 and (n['值'] not in {幾個, *沒位}) and (n['怎麼跟'] not in ('編號', '次數')) and (n['跟'] not in 時間的) and (not 認領 & {f"{n['位']}@{k + 1}", f"{在哪.get((k, n['跟']))}@{k + 1}"}) and (not any((d['句'] == str(k + 1) and n['值'] in d['樣'].split() for d in 份))) for k in 重寫 for n in 語.取欄(基本們[k], '數'))):
        return 行們
    出 += [語.行('丟', d['原字'], '群和份 看過：說的是怎麼分，不是有幾個', 我) for k in sorted(重寫) for d in 語.取欄(基本們[k], '數') if d['值'] != 'x' and d['值'] not in 說了]
    return _加上展開(行們, 出, {k: 塊.get(k, []) for k in 重寫}, 號, 加提到) if 都懂 else 出

def _加上展開(行們: list, 出: list, 舊塊: dict, 號: dict, 加提到: list) -> list:
    import 交接
    是事 = lambda x: x.startswith('(') and (not x.startswith('(源 '))
    新名 = lambda x: re.sub('^(\\((?:源 )?(?:[^ ()]+ )?S\\d+)\\.(\\d+) ', '\\1.群\\2 ', x)
    補格 = [x for x in 出 if 語.種類(x) in ('空', '填') and x not in 行們]
    舊們 = {k: [x[1:].split()[1] for x in 們 if 是事(x)] for k, 們 in 舊塊.items()}
    照舊 = {x[1:].split()[1] for 們 in 舊塊.values() for x in 們 if 是事(x) and x in 出}
    舊們 = {k: [h for h in 們 if h not in 照舊] for k, 們 in 舊們.items()}
    新, 展, 新號們 = ([], {}, {k: [] for k in 舊塊})
    for k in 舊塊:
        for x in 出:
            if x.startswith('(') and (m := re.match(f'\\((?:源 )?(?:[^ ()]+ )?(S{號[k]}\\.\\d+) ', x)) and (m[1] not in 照舊):
                新.append(新名(x))
                新號們[k] += [新[-1][1:].split()[1]] * 是事(x)
    有的 = [k for k in 新號們 if 新號們[k]]
    if not 有的 or not any(舊們.values()):
        return 行們
    for k in 舊塊:
        到 = k if 新號們[k] else 有的[-1]
        for 舊 in 舊們[k]:
            展[舊] = 新號們[到]
    從 = {h: [舊 for 舊, 們 in 展.items() if h in 們] or [next(iter(展))] for 們 in 新號們.values() for h in 們}
    新 += [語.行('衍生', h, ' '.join(們), '一群分幾份', 我) for h, 們 in 從.items()] + [語.行('展開', 舊, ' '.join(們), '一群分幾份', 我) for 舊, 們 in 展.items()]
    表 = [*行們, *補格, *([語.行('句', 1 + max((int(d['號']) for d in 語.取欄(行們, '句'))), '、'.join(加提到))] if 加提到 else [])]
    try:
        return [*交接.合入(表, 新, 我), *(x for x in 出 if 語.種類(x) == '丟' and x not in 行們)]
    except ValueError:
        return 行們
_沒做 = '沒做·'
_走了又來 = {'away', 'back', 'gone'}

def _順便說的(樣: str, 值: str, 基本行: list) -> str:
    from 概念 import 群和份
    料, 樣 = (群和份.看(基本行, 0), {*樣.split()})
    我的, 旁, 做, 給 = (_那幾個({'值': 值}, 基本行) | _那幾個({'值': 值 + '*'}, 基本行), set(), set(), set())
    for v in 料.動們:
        根 = 群和份.根(v['原形'])
        旁 |= {根} if 料.類.get(v['號']) == '放' or ((料.誰(v['號'], '處') or 料.誰(v['號'], '不在')) and (not 料.誰(v['號'], '受'))) else set()
        旁 |= set().union(*(料.意(x) for x in 料.誰(v['號'], '受') if x not in 我的 and x in 料.卡 and any((d['號'] == x and d['憑'].lower() in ('the', 'a', 'an') for d in 料.全部('提到')))), set())
        旁 |= {根} if any((料.型別(x) in ('一群人', '組織') for x in 料.誰(v['號'], '受') if x in 料.卡)) else set()
        for 角 in ('主', '處', '到', '時', '不在'):
            旁 |= set().union(*(料.意(x) for x in 料.誰(v['號'], 角) if x not in 我的 and x in 料.卡), set())
        if 根 in 樣 and 料.類.get(v['號']) == '交出去':
            給 |= {根} | set().union(*(料.意(x) for x in 料.誰(v['號'], '到') if 料.是人(x)), set()) & 樣
        if 根 in 樣 and 料.類.get(v['號']) in ('做', '用掉') and (v['情形'] == '發生') and any((料.是人(x) or 料.是代(x) for x in 料.誰(v['號'], '主') if x not in 我的)):
            做.add(根)
    原寫 = next((d['原字'] for d in 語.取欄(基本行, '數') if d['值'].rstrip('*') == 值), '')
    return f' (文 原數@0 "{原寫}")' * bool('/' in 值 and 原寫) + ''.join((f''' (文 {格}@0 "{' '.join(sorted(字 & 樣))}")''' for 格, 字 in (('旁', 旁), ('做了', 做), ('給了', 給 if len(給) > 1 else set())) if 字 & 樣))

def _那幾個(份: dict, 基本行: list) -> set:
    return {n['跟'] for n in 語.取欄(基本行, '數') if n['值'] == 份['值']}

def _前一個字(基本行: list) -> list:
    們 = sorted((d for 種 in ('字', '詞', '動') for d in 語.取欄(基本行, 種) if d['位']), key=lambda d: int(d['位']))
    return [(後, 前['原字']) for 前, 後 in zip(們, 們[1:]) if 後.get('級') is not None]

def _後來加的(份: dict, 基本行: list) -> bool:
    from 概念 import 群和份
    if any((n['值'].rstrip('*') == 份['值'] and n['怎麼跟'] in ('其中', '除了') for n in 語.取欄(基本行, '數'))):
        return False
    if 份['值'] == '其餘':
        return False
    料, 得 = (群和份.看(基本行, 0), __import__('載入').表('前後帳.json')['得'])
    我的 = [v for v in 料.動們 if 群和份.根(v['原形']) in 份['樣'].split()]
    if 我的 and all((料.說怎麼做的(v['號']) for v in 我的)):
        return False
    from 本來在那裡 import 送進來, 進字
    if any((_那幾個(份, 基本行) & {*料.誰(v['號'], '受')} and (not (料.類.get(v['號']) == '放' and 料.誰(v['號'], '處'))) and 送進來(v['原形']) or (not 料.誰(v['號'], '受') and {m['修'] for m in 料.修.get(v['號'], [])} & 進字) for v in 我的)):
        return True
    import 文法部件
    if any((文法部件.自己走(v['原形'], ())[1] == '進來' and v['情形'] == '發生' and ({r['角色'] for r in 料.角.get(v['號'], [])} == {'主'}) and (not 料.修.get(v['號'])) for v in 我的)):
        return True
    return any(((v['原形'] in 得 or 料.類.get(v['號']) in ('拿到', '用錢換進來') or (料.類.get(v['號']) == '做出' and any((x in 料.卡 for x in 料.誰(v['號'], '主'))))) and (_那幾個(份, 基本行) & {*料.誰(v['號'], '受')} or (not 料.誰(v['號'], '受') and v['原形'] in 得)) for v in 我的))

def _走掉的(份: dict, 基本行: list) -> str:
    from 概念 import 群和份
    料 = 群和份.看(基本行, 0)
    們 = [v['原形'] for v in 料.動們 if 料.類.get(v['號']) in ('交出去', '用錢換出去', '用掉') and _那幾個(份, 基本行) & {*料.誰(v['號'], '受')} and (群和份.根(v['原形']) in 份['樣'].split())]
    return 們[0] if len(們) == 1 and 份.get('原值', 份['值']).isdigit() and ('不' not in 份['樣'].split()) else ''

def _份裡再分(整: list, 份: list) -> list:
    沒名 = {d['號']: d for d in 份 if not d['樣']}
    if not 沒名 or not 整[0]['值'].isdigit():
        return 份
    號 = {d['號']: d for d in 份}

    def 幾(h, 深=0):
        if h == '群1':
            return F(整[0]['值'])
        d = 號.get(h)
        if d is None or 深 > 5:
            raise ValueError
        if d['值'] == '其餘':
            return 幾(d['從'], 深 + 1) - sum((幾(e['號'], 深 + 1) for e in 份 if e['從'] == d['從'] and e is not d))
        值 = F(d['值'].rstrip('*'))
        return 值 * 幾(d['從'], 深 + 1) if '/' in d['值'] else 值

    def 誰裡(h):
        return 誰裡(沒名[h]['從']) if h in 沒名 else h
    try:
        們 = {h: 幾(h) for h in 號}
    except ValueError:
        return 份
    if any((v.denominator != 1 or v < 0 for v in 們.values())):
        return 份
    return [{**d, '從': 誰裡(d['從']), **({'值': str(們[d['號']]), '原值': d['值'].rstrip('*')} if d['從'] in 沒名 else {})} for d in 份 if d['樣']]

def _平分開(整: list, 份: list, 基本們: list) -> list:
    from 常識.平分 import 是平分
    from 概念 import 群和份
    出 = []
    for d in 份:
        料 = 群和份.看(基本們[int(d['句']) - 1], 0)
        們 = next(([料.意(h) for h in 號們] for p in 料.全部('並列') if p['接什麼'] == '東西' and p['字'] == 'and' and (not 料.全部('沒讀')) and (號們 := p['號們'].split('、')) and any((是平分(m['修']) for x in 料.全部('角', 角色='內') if x['誰'] in 號們 for m in 料.修.get(x['號'], [])))), [])
        別 = [e['值'].rstrip('*') for e in 份 if e is not d]
        if len(們) < 2 or not all((x <= {*d['樣'].split()} for x in 們)) or len(整) != 1 or (not 整[0]['值'].isdigit()) or any((e['從'] != '群1' for e in 份)) or ('其餘' in 別):
            出.append(d)
            continue
        總, 值 = (F(整[0]['值']), d['值'].rstrip('*'))
        幾 = lambda v, 總=總: F(v) * 總 if '/' in v else F(v)
        每 = (總 - sum(map(幾, 別)) if 值 == '其餘' else 幾(值)) / len(們)
        出 += [{**d, '號': f"{d['號']}{'甲乙丙丁戊己庚辛'[i]}", '樣': ' '.join(sorted(x)), '值': str(每), '原值': 值} for i, x in enumerate(們)] if 每.denominator == 1 and 每 > 0 and (len(們) < 9) else [d]
    return 出

def _份裡的份(份: list, 群名: str, 群號: str, 提到: str, 幾個: str) -> tuple:
    字 = {x.split('=')[0]: x.split('=')[2].split('@')[0].removesuffix('·多') for x in 提到.split('、') if x}
    類 = next((x.split('=')[1] for x in 提到.split('、') if x.startswith(群號 + '=')), '物品')
    堆, 卡 = ({'群1': 群號}, [])
    for d in 份:
        if d['從'] not in 堆:
            母 = next((e for e in 份 if e['號'] == d['從']))
            堆[d['從']] = f'{群號}裡{len(卡) + 1}'
            卡.append(f"{堆[d['從']]}={類}={_寫(母['樣'])} {字.get(群號, 群名)}·多@0")
    return ({d['號']: 堆[d['從']] for d in 份}, 卡)

def _做過(基本行: list) -> str:
    return ''.join((f''' (文 依@{d['位'] or 0} "{d['原字']}")''' for 種 in ('動', '詞') for d in 語.取欄(基本行, 種) if d['原形'] not in ('be', 'have', 'do')))

def _樣子(份: dict, 基本行: list, 同句: int, 幾個: str) -> str:
    from 概念 import 群和份
    if 份['樣'].startswith(_沒做):
        return 份['樣']
    料 = 群和份.看(基本行, 0)
    是 = [料.類.get(a) == '是' for h in _那幾個(份, 基本行) for a in 料.事們(h)]
    做 = set() if 是 and all(是) or (份['值'] == '其餘' and any((料.類.get(a) == '是' for h in 料.剩們 for a in 料.事們(h)))) else {群和份.根(d['原形']) for d in 語.取欄(基本行, '動') if d['原形'] not in ('be', 'have', 'do')}
    樣 = [w for w in 份['樣'].split() if w != '不' and w != 幾個]
    return ' '.join(樣 if 同句 < 2 or len(做) != 1 or 做 & {*樣} else [*做, *樣])

def _字(問的: list) -> tuple:
    from 概念 import 群和份
    料 = 群和份.看(問的, 0)
    字 = 料.全字() | {群和份.根(d['原字']) for d in 語.取欄(問的, '字')} | {群和份.根(d['原形']) for d in 語.取欄(問的, '動')}
    from 概念 import 試算_群和份
    還沒 = any((試算_群和份.還要做(料, n['跟']) for n in 語.取欄(問的, '數') if n['值'] == 'x'))
    反 = 還沒 or bool(字 & {'not', "n't", 'except'}) or any((料.說(a, h)[1] for n in 語.取欄(問的, '數') if n['值'] == 'x' for h in [n['跟']] for a in 料.事們(h)))
    字 = {群和份.根(w) for w in 字}
    return (字 - 群和份.通稱 - 群和份.不算樣 - _沒意思, 反)
_兩種的事 = {'only', 'just', 'but', 'no', 'both', 'without', 'exactly', 'more', 'fewer', 'less'}
_沒意思 = {'be', 'have', 'do', 'there', 'many', 'how', 'of', 'or', 'either', 'them', 'those', 'not', "n't", 'except', 'who', 'that', 'which'}

def 讀(問的: list, 行們: list) -> list:
    from 常識 import 兩半
    from 概念 import 群和份
    import 詞形
    份們 = [x for x in 行們 if x.startswith('(份 ')]
    if any((x.count('"') != 2 for x in 份們)) or {d['原字'].lower() for 種 in ('字', '數') for d in 語.取欄(問的, 種)} & _兩種的事:
        return []
    if not 份們 or any((x.startswith(('(移轉 ', '(取分 ', '(變倍 ', '(升降 ')) for x in 行們)) or 語.取(問的, '要'):
        return []
    卡 = {x.split('=')[0]: _根們(x.split('=')[2].split('@')[0].removesuffix('·多')) for d in 語.取欄(行們, '句') for x in d['提到'].split('、') if x}
    堆們 = list(dict.fromkeys((x.split()[4] for x in 份們)))
    母們 = [h for h in 堆們 if not any((o != h and h.startswith(o + '裡') for o in 堆們))]
    if len(母們) != 1:
        return []
    群 = 卡.get(母們[0], set())
    原, 反 = _字(問的)
    料 = 群和份.看(問的, 0)
    for v in (v for v in 料.動們 if 料.類.get(v['號']) == '拿到'):
        誰拿 = set().union(*(料.意(x) for x in 料.誰(v['號'], '主')), set())
        給他 = [w for x in 份們 if (w := _註(行們, x.split()[1])['給了']) and 誰拿 and (誰拿 <= w)]
        if len(給他) == 1 and (not any((d['怎麼'] == '每一個' for d in 語.取欄(問的, '提到')))):
            原 = 原 - {群和份.根(v['原形'])} | 給他[0]
    說過 = {v for x in 行們 for 段 in re.findall('"([^"]*)"', x) for w in re.findall('[a-z]+', 段.lower()) for v in (群和份.根(w), 詞形.動詞原形(w))} | {'now', 'still'}
    樣字 = {群和份.根(w) for x in 份們 for w in x.split('"')[1].split()}
    原 = 原 | {w for d in 語.取欄(問的, '修') if d['號'].startswith('動') and ({(w := 群和份.根(d['修']))} | 兩半.另一半(d['修'].lower())) & 樣字}
    問字 = {w for x in 原 for w in _寫(x).replace('-', ' ').split()} - 群 - _就是那群(問的, 群)
    沒做 = {x.split('"')[1].removeprefix(_沒做): x for x in 份們 if x.split('"')[1].startswith(_沒做)}
    份們 = [x for x in 份們 if x not in 沒做.values()]
    if 反 and len((中 := [w for w in 沒做 if w in 問字])) == 1 and (not 問字 - {中[0]} & set().union(*({群和份.根(w) for w in x.split('"')[1].split()} for x in 份們))) and (not 問字 - {中[0]} - 說過 - __import__('基本.查', fromlist=['用處的字']).用處的字('剩下來')):
        return [_問行(沒做[中[0]], False, 行們)]
    if 'neither' in 問字 and len(份們) == 2 and all(('分好的' in x and (not x.endswith('其餘)')) and (' 其餘 ' not in x) for x in 份們)):
        各 = [{群和份.根(v) for v in x.split('"')[1].replace('-', ' ').split()} - _沒意思 for x in 份們]
        點 = 問字 - {'neither', 'nor'}
        if 點 <= set().union(*各) and (not 點 or all((點 & w for w in 各))):
            問行 = _問行(份們[0], False, 行們)
            return [問行.replace(f'"{份們[0].split(chr(34))[1]}"', '"都不"')]
    沒做的 = {群和份.根(v['原形']) for v in 料.動們 if v['情形'] == '沒做'}
    裡面的 = [x for x in 份們 if x.split()[4] != 母們[0]]
    說到的 = lambda x, 問: {群和份.根(v) for v in x.split('"')[1].replace('-', ' ').split()} & 問
    if 裡面的 and (not any((說到的(x, 問字) for x in 份們 if x not in 裡面的))) and (not 反) and (len((中 := [x for x in 裡面的 if 說到的(x, 問字)])) == 1) and (問字 <= 說過) and (選 := _挑哪一份([(中[0], _註(行們, 中[0].split()[1]))], 問字, 反, 群, 說過)):
        return [_問行(選[0], 選[1], 行們)]
    for x in 裡面的 if 反 else []:
        名 = 卡.get(x.split()[4], set()) - 群
        if 名 & 問字 and (not 名 & 沒做的) and 說到的(x, 沒做的) and (sum((y.split()[4] == x.split()[4] for y in 裡面的)) == 1) and (選 := _挑哪一份([(x, _註(行們, x.split()[1]))], 問字 - 名, 反, 群, 說過)):
            return [_問行(選[0], 選[1], 行們)]
    for 堆 in [*(h for h in 堆們 if h != 母們[0] and 卡.get(h, set()) - 群 <= 問字 and 問字 - 卡.get(h, set())), 母們[0]]:
        這堆 = [x for x in 份們 if x.split()[4] == 堆]
        if len(這堆) == 1 and any((x.startswith('填｜') and x.split('｜')[1] == 這堆[0].split()[-1].rstrip(')') and ('｜其餘｜' in x) for x in 行們)):
            continue
        if (選 := _挑哪一份([(x, _註(行們, x.split()[1])) for x in 份們 if x.split()[4] == 堆], 問字 - (卡[堆] if 堆 != 母們[0] else set()), 反, 群, 說過)):
            return [_問行(選[0], 選[1], 行們)]
        if 堆 != 母們[0] and 卡[堆] - 群:
            return []
    return []

def 問的就是這份(行: str, 問的: list) -> bool:
    from 基本.查 import 用處的字
    from 概念 import 群和份
    字, 反 = _字(問的)
    條 = {群和份.根(w) for w in 行.split('"')[1].lower().replace('-', ' ').split()} if 行.count('"') == 2 else set()
    return bool(條) and 條 <= 字 and (not 反) and (not 字 & (用處的字('其餘') | _兩種的事 | {'neither'}))

def _註(行們: list, 號: str) -> dict:
    源 = next((x for x in 行們 if x.startswith(f'(源 {號} ')), '')
    return {格: {*m[1].split()} if (m := re.search(f'\\(文 {格}@0 "([^"]*)"\\)', 源)) else set() for 格 in ('旁', '做了', '給了')}

def _就是那群(問的: list, 群: set) -> set:
    from 常識 import 兩半
    from 文法部件 import 型別
    from 概念 import 群和份
    料 = 群和份.看(問的, 0)
    return {料.名(n['跟']) for n in 語.取欄(問的, '數') if n['值'] == 'x' and n['跟'] in 料.卡 and (料.型別(n['跟']) == '人') and (not 料.飾(n['跟'])) and any(('一群人' in 型別(w) for w in 群)) and (not any((兩半.另一種(料.名(n['跟']), g) for g in {'person', *群})))}

def _挑哪一份(份們: list, 問字: set, 反: bool, 群: set, 說過: set) -> tuple:
    from 常識 import 兩半
    from 概念 import 群和份
    樣們 = [x.split('"')[1] for x, _ in 份們]
    字們 = [{群和份.根(v) for v in w.lower().replace('-', ' ').split()} - 群和份.不算樣 - _沒意思 for w in 樣們]
    if not 反 and len(份們) == 1 and (len((沒 := (問字 & {'left', 'other'} - 字們[0]))) == 1) and (沒 == {'other'} or 份們[0][1]['做了']):
        return () if 問字 - 沒 - 字們[0] - 說過 else (份們[0][0], True)
    import 詞形
    from 常識 import 集合
    還 = 問字 - {'still'}
    if 'still' in 問字 and (not 反) and (len(份們) == 1) and 還 and (還 <= 說過) and (not 還 & 字們[0]) and any((詞形.查動詞(w) for w in 字們[0])) and (not any((集合.說樣子(w) for w in 字們[0]))):
        return (份們[0][0], True)
    from 基本.查 import 用處的字
    if not 反 and len(份們) > 1 and 問字 and (問字 <= 用處的字('剩下來') | {'still'}) and (len((沒走 := [i for i, w in enumerate(字們) if 'leave' not in w])) == 1):
        return (份們[沒走[0]][0], False)
    共 = set.intersection(*字們) if len(字們) > 1 else set()
    中 = [i for i, w in enumerate(字們) if w - 共 and w - 共 <= 問字] or [i for i, w in enumerate(字們) if w - 共 - 份們[i][1]['旁'] <= 問字 and w - 共 & 問字]
    if 'neither' in 問字:
        問字 = 問字 - {'neither', 'nor'}
        點名 = [i for i in 中 if 字們[i] != {'neither'}]
        中 = [i for i in range(len(樣們)) if i not in 點名]
        if len(點名) != len(樣們) - 1:
            return ()
    生 = 問字 - set().union(*字們)
    if not 中 and len(份們) == 1:
        另 = lambda u: {群和份.根(x) for x in (*兩半.另一半(u), *兩半.成敗的另一個(u), *(兩半.另一種(u, g) for g in {'person', *群})) if x}
        if len((對 := [u for u in 生 if 另(u) & 字們[0]])) == 1:
            中, 反, 生 = ([0], not 反, 生 - {*對})
        elif (片 := next((片 for w in 樣們[0].lower().split() for h in 兩半.另一半(w) if ' ' in h for 片 in [{群和份.根(x) for x in h.split()}] if 群和份.根(h.split()[-1]) in 生), set())):
            中, 反, 生 = ([0], not 反, 生 - 片)
    if not 中 or 生 - 說過:
        return ()
    if len(中) > 1:
        留 = [i for i in range(len(樣們)) if i not in 中]
        if 反 or len(留) != 1 or (not all(('分好的' in x for x, _ in 份們))):
            return ()
        中, 反 = (留, True)
    return (份們[中[0]][0], 反)

def _問行(行: str, 反: bool, 行們: list) -> str:
    號 = 1 + max((int(d['號']) for d in 語.取欄(行們, '句')))
    填 = {d['代號']: d['填了'] for d in 語.取欄(行們, '填')}
    return f'''(份 S{號}.1 {' '.join((填.get(w, w) for w in 行.split()[2:5]))} "{行.split(chr(34))[1]}" x{(' (性質 非)' if 反 else '')})'''

def _根們(名: str) -> set:
    from 概念 import 群和份
    return {群和份.根(w) for w in 名.lower().split()}
