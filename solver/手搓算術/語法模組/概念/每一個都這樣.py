# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 基本 import 查
from 事實種類 import 分不清, 題目沒說
from 詞形 import 單 as _單

def _叫(行們, 號) -> tuple:
    詞 = next((d for d in 語.取欄(行們, '詞') if d['號'] == 號), None)
    return (*sorted((m['修'].lower() for m in 語.取欄(行們, '修') if m['號'] == 號 and m['位'])), _單(詞['原形'])) if 詞 else ()

def _講每個(句: str, 行們) -> list:
    import 接基本行
    import 詞形
    from . import 每個帶幾
    出 = []
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 數, 提 = (語.取欄(行們, '角'), 語.取欄(行們, '數'), {d['號']: d['怎麼'] for d in 語.取欄(行們, '提到')})
    for v in 語.取欄(行們, '動'):
        主, 受 = ([r['誰'] for r in 角 if r['號'] == v['號'] and r['角色'] == 色] for 色 in ('主', '受'))
        if v['原形'] not in ('have', 'hold', 'contain') or v['情形'] != '發生' or len(主) != 1 or (len(受) != 1) or (主[0] not in 詞) or (受[0] not in 詞):
            continue
        d, 物 = (詞[主[0]], 詞[受[0]])
        幾 = [n for n in 數 if n['跟'] == 受[0]]
        一 = [n for n in 數 if n['跟'] == 主[0]]
        位們 = [int(d['位']), *(int(m['位']) for m in 語.取欄(行們, '修') if m['號'] == 主[0] and m['位'])]
        起, 迄 = (min(位們), int(d['位']) + len(d['原字']))
        前 = 句[:起].rstrip()
        if len(幾) != 1 or not 幾[0]['值'].isdigit() or d['型別'] in ('人', '一群人') or (提.get(主[0]) == '前面的'):
            continue
        if 一:
            if d['單複'] != '單' or len(一) != 1 or 一[0]['原字'].lower() not in ('a', 'an'):
                continue
            起 = int(一[0]['位'])
            前 = 句[:起].rstrip()
        elif d['單複'] != '多':
            continue
        if 前 and (not re.search('(?:\\b(?:and|while|but)|[,;])$', 前)):
            continue
        if d['型別'] != '容器' and 每個帶幾._每件(_單(d['原形']), _單(物['原形'])) != int(幾[0]['值']) and (not 每個帶幾._身上的(_單(物['原形']))):
            continue
        名 = 句[起:迄] if not 一 else 句[起:迄].split(' ', 1)[1]
        單名 = ' '.join([*名.split()[:-1], d['原形'].lower()]).lower()
        三 = (詞形.動詞變化(v['原形']) or {}).get('三') or v['原字']
        出.append((起, 迄, ('Each ' if not 前 else 'each ') + 單名, int(v['位']), int(v['位']) + len(v['原字']), v['原字'] if v['時態'] == '過去' else 三, _叫(行們, 主[0]), _單(物['原形'])))
    return 出
_幾組 = re.compile('^(?P<頭>There (?:are|were) [\\w-]+ (?:[a-z]+ ){0,2}?(?P<組>[a-z]+s))(?:,? each (?P<帶>with|having|containing|holding|carrying) (?P<裝>.+))?\\.$')
_組裝 = re.compile('^(?P<組>Each(?: of [\\w-]+)?(?: [a-z]+)??)(?P<動> (?:has|had|have|holds?|contains?|contained|carries|includes?|consists? of) )(?P<裝>.+)\\.$')

def 每個寫清楚(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search('(?i)\\beach\\b[^.?!]*\\b(?:and|plus)\\b', 題):
        return 題
    兩樣 = lambda x: re.search('\\b(?:and|plus) (?:\\d+|[a-z]+) (?:[a-z]+ )?[a-z]+$', x)
    出, 前組 = ([], '')
    for 句 in 題文正規.切句(題):
        if (m := _幾組.match(句)) and m['裝'] and 兩樣(m['裝']):
            出.append(m['頭'] + '.')
            句 = f"Each {_單(m['組'])} has {m['裝']}."
        elif m:
            前組 = _單(m['組'])
        if (k := _組裝.match(句)) and 兩樣(k['裝']):
            組 = f'Each {前組}' if k['組'] == 'Each' and 前組 else k['組']
            裝 = re.sub(' plus (?=(?:\\d+|[a-z]+) (?:[a-z]+ )?[a-z]+$)', ' and ', k['裝'])
            動 = ' has ' if k['動'].startswith(' consist') else k['動']
            if (組, 動, 裝) != (k['組'], k['動'], k['裝']):
                句 = f"{組}{動}{re.sub(' and (?:one|an?) (?=[a-z]+$)', ' and 1 ', 裝)}."
        if not _幾組.match(句):
            前組 = ''
        出.append(句)
    return ' '.join(出)

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search('\\b(?:have|has|had|holds?|held|contains?|contained)\\b', 題):
        return 題
    句們 = 題文正規.切句(題)
    if len(句們) < 3:
        return 題
    行 = [list(接基本行.基本行(s)) for s in 句們]
    換們 = {i: x for i, s in enumerate(句們[:-1]) if (x := _講每個(s, 行[i]))}
    if not 換們:
        return 題
    新 = list(句們)
    for i, 們 in 換們.items():
        for 起, 迄, 主, 動起, 動迄, 動, 叫, 部 in reversed(們):
            別 = [行[k] for k in range(len(句們) - 1) if k != i]
            有幾 = [n['值'] for r in 別 for n in 語.取欄(r, '數') if n['怎麼跟'] == '幾個' and _叫(r, n['跟']) == 叫]
            又動 = 新[i][起:起 + 2].lower() == 'a ' and any((_單(d['原形']) == 部 for r in 別 for d in 語.取欄(r, '詞')))
            if len(有幾) != 1 or not 有幾[0].isdigit() or int(有幾[0]) < 2 or (又動 and 部 not in {x[7] for k, xs in 換們.items() if k != i for x in xs}):
                continue
            s = 新[i]
            新[i] = s[:起] + 主 + s[迄:動起] + 動 + s[動迄:]
    return ' '.join(新) if 新 != 句們 else 題

def 插的那段說他是誰(題: str) -> str:
    import 接基本行
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if 接基本行.中文題(題) or not any(('one of' in x or re.match('One [a-z]+, [A-Z]', x) for x in 身)):
        return 題
    出 = []
    for 句 in 身:
        行 = 接基本行.基本行(句)
        詞, 角 = ({d['號']: d for d in 語.取欄(行, '詞')}, 語.取欄(行, '角'))
        名 = next((d for d in 詞.values() if d['位'] == '0' and any((x['怎麼'] == '名字' for x in 語.取欄(行, '提到') if x['號'] == d['號']))), None)
        群 = next((詞[n['跟']] for n in 語.取欄(行, '數') if n['值'] == '1' and n['怎麼跟'] == '其中' and (n['跟'] in 詞)), None)
        動 = min((int(v['位']) for v in 語.取欄(行, '動') if v['位']), default=-1)
        if 名 and 群 and (名['型別'] == '人') and (0 < int(群['位']) < 動) and (句[len(名['原字']):len(名['原字']) + 2] == ', ') and (句[int(群['位']) + len(群['原字']):動] == ', '):
            出 += [f"{名['原字']} is {句[len(名['原字']) + 2:動 - 2]}.", f"{名['原字']} {句[動:]}"]
            continue
        一 = next((詞[n['跟']] for n in 語.取欄(行, '數') if n['值'] == '1' and n['位'] == '0' and (n['原字'] == 'One') and (n['跟'] in 詞)), None)
        人 = next((d for d in 詞.values() if 一 and d['型別'] == '人' and d['位'] and (int(d['位']) == int(一['位']) + len(一['原字']) + 2) and any((x['怎麼'] == '名字' for x in 語.取欄(行, '提到') if x['號'] == d['號']))), None)
        if 人 and 0 < int(人['位']) < 動 and (句[int(人['位']) - 2:int(人['位'])] == ', ') and (句[int(人['位']) + len(人['原字']):動] == ', '):
            群們 = [d['原字'] for x in 出 for d in 語.取欄(接基本行.基本行(x), '詞') if d['原形'] == 一['原形'] and d['單複'] == '多']
            出 += [*([f"{人['原字']} is one of the {群們[0]}."] if 群們 else []), f"{人['原字']} {句[動:]}"]
            continue
        代 = next((d for d in 語.取欄(行, '代') if d['位'] == '0' and any((r['誰'] == d['號'] and r['角色'] == '主' for r in 角))), None)
        if 代 and {'人', '單'} <= set(代['線索'].split()) and 出 and (誰 := _說他是誰(出[-1])):
            句 = 誰 + 句[len(代['原字']):]
        出.append(句)
    人們 = {d['原字'] for x in 出 for 行 in [接基本行.基本行(x)] for d in 語.取欄(行, '詞') if d['型別'] == '人' and any((t['號'] == d['號'] and t['怎麼'] == '名字' for t in 語.取欄(行, '提到')))}
    代們 = [d for d in 語.取欄(接基本行.基本行(問), '代') if {'人', '單'} <= set(d['線索'].split())]
    if len(人們) == 1 and len(代們) == 1 and any(map(_說他是誰, 出)):
        問 = f"{問[:int(代們[0]['位'])]}{next(iter(人們))}{問[int(代們[0]['位']) + len(代們[0]['原字']):]}" if any((r['誰'] == 代們[0]['號'] and r['角色'] == '主' for r in 語.取欄(接基本行.基本行(問), '角'))) else 問
    新 = ' '.join([*出, 問])
    return 新 if 新 != ' '.join(題文正規.切句(題)) else 題

def 只是說他是誰(題: str) -> str:
    import 接基本行
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) < 2 or not any(('one of' in x for x in 身)):
        return 題
    名們 = [{d['原形'] for d in 語.取欄(接基本行.基本行(x), '詞')} for x in (*身, 問)]
    群 = lambda x: {d['原形'] for 行 in [接基本行.基本行(x)] for n in 語.取欄(行, '數') if n['怎麼跟'] == '其中' for d in 語.取欄(行, '詞') if d['號'] == n['跟']}
    留 = [x for k, x in enumerate(身) if not (_說他是誰(x) and (not any((群(x) & 們 for j, 們 in enumerate(名們) if j != k))))]
    return ' '.join([*留, 問]) if len(留) < len(身) else 題
只是說他是誰.說得出 = lambda 題, 句: '只說他是哪一群裡的，那一群後面沒再提' if _說他是誰(句) and 句 not in 只是說他是誰(題) else ''

def _說他是誰(句: str) -> str:
    import 接基本行
    行 = 接基本行.基本行(句)
    角, 動 = (語.取欄(行, '角'), 語.取欄(行, '動'))
    主 = [d['原字'] for d in 語.取欄(行, '詞') if d['位'] == '0' and any((r['誰'] == d['號'] and r['角色'] == '主' for r in 角))]
    return 主[0] if len(主) == 1 and [v['原形'] for v in 動] == ['be'] and any((n['值'] == '1' and n['怎麼跟'] == '其中' for n in 語.取欄(行, '數'))) else ''

def 其中一個人(題: str) -> str:
    import 接基本行
    import 題文正規
    句們 = 題文正規.切句(題)
    出 = list(句們)
    for k, 句 in enumerate(句們[1:-1], 1):
        行 = 接基本行.基本行(句)
        詞, 數 = ({d['號']: d for d in 語.取欄(行, '詞')}, [n for n in 語.取欄(行, '數') if n['值'] == '1' and n['怎麼跟'] == '其中'])
        if len(數) != 1 or 數[0]['跟'] not in 詞 or {d['原形'] for d in 語.取欄(行, '動')} & {'be'}:
            continue
        一, 群 = (數[0], 詞[數[0]['跟']])
        每們 = [語.取欄(接基本行.基本行(x), 種) for x in 句們[:k] for 種 in ('詞',) if any((u['哪種'] == '每一個' for u in 語.取欄(接基本行.基本行(x), '用處')))]
        if any((d['原形'] == 群['原形'] for 們 in 每們 for d in 們)):
            修 = ''.join((f"{m['修']} " for m in sorted(語.取欄(行, '修'), key=lambda m: int(m['位'] or 0)) if m['號'] == 群['號'] and m['位'] and (int(一['位']) < int(m['位']) < int(群['位']))))
            出[k] = f"{句[:int(一['位'])]}{一['原字']} {修}{_單(群['原字'])}{句[int(群['位']) + len(群['原字']):]}"
    return ' '.join(出) if 出 != 句們 else 題
_不是裡面的 = {'new', 'empty', 'extra', 'same', 'different', 'another', 'whole', 'entire', 'full', 'next'}

def _省了什麼(句: str, 底: str) -> str:
    import 數詞
    import 接基本行
    import 螺旋語 as 語
    第 = '|'.join((w for w in 數詞.第幾字 if w))
    句 = re.sub(f"\\b{底} (?P<幾>\\d+|{'|'.join(數詞.整數詞(百=False, 打=False))})\\b", lambda m: f'the {數詞.第幾字[n]} {底}' if (n := (int(m['幾']) if m['幾'].isdigit() else 數詞.整數詞()[m['幾']])) and n < len(數詞.第幾字) else m[0], 句)
    行 = 接基本行.基本行(句)
    if not re.search(f'\\b{底}\\b', 句):
        return 句
    for d in sorted((d for d in 語.取欄(行, '字') if d['原字'].lower() in {*第.split('|'), 'last', 'top', 'bottom', 'middle'} and any((r['誰'] == d['號'] and r['角色'] in ('到', '從', '處', '內') for r in 語.取欄(行, '角')))), key=lambda d: -int(d['位'])):
        尾 = int(d['位']) + len(d['原字'])
        句 = f'{句[:尾]} {底}{句[尾:]}'
    return 句

def _最後那個不一定滿(底們: list, 底: str) -> bool:
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    名 = lambda 行: {d['號'] for d in 語.取欄(行, '詞') if d['原形'] == 底}
    問最後 = any(('最後那幾段' in 字的用處(m['修'].lower()) for m in 語.取欄(底們[-1], '修') if m['號'] in 名(底們[-1])))
    return 問最後 and (not any((n['跟'] in 名(行) and n['值'].isdigit() and (n['值'] != '1') for 行 in 底們 for n in 語.取欄(行, '數'))))

def 第幾個也是(題: str) -> str:
    import 接基本行
    import 題文正規
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    from . import 傳行
    句們 = 題文正規.切句(題)
    if 接基本行.中文題(題) or len(句們) < 3:
        return 題
    底們 = [接基本行.基本行(x) for x in 句們]
    每 = [(k, d) for k, _ in enumerate(句們[:-1]) for _, _, r in 傳行.傳([句們[k]], 基本們=[底們[k]]).行 if 語.種類(r) == '每份' for d in 語.取欄([r], '每份')]
    if len(每) != 1 or 每[0][1]['怎麼'] != '裝' or 每[0][1]['底幾個'] != '1' or 每[0][1]['每多久'] or (not 每[0][1]['值'].isdigit()):
        return 題
    k, d = 每[0]
    詞 = {x['號']: x for x in 語.取欄(底們[k], '詞')}
    底詞, 物詞 = (詞.get(d['底號'].split('@')[0]), 詞.get(d['物號'].split('@')[0]))
    if not 底詞 or not 物詞 or 底詞['型別'] in ('人', '動物', '時間') or ({x['修'].lower() for x in 語.取欄(底們[k], '修') if x['號'] == 底詞['號']} - {'each', 'every', 'one'} and (not 每[0][1].get('底樣') == '')):
        return 題
    底 = d['底']
    後 = [_省了什麼(x, 底) for x in 句們[k + 1:]]
    點 = []
    if _最後那個不一定滿(底們, 底):
        return 題
    if any((re.search(f'(?i)\\b(?:one|other|another|each|every) {底}\\b|\\bthe others?\\b', x) for x in 後)):
        return 題
    for x in 後:
        行 = 接基本行.基本行(x)
        for w in 語.取欄(行, '詞'):
            修 = [m['修'].lower() for m in 語.取欄(行, '修') if m['號'] == w['號']]
            if w['原形'] == 底 and w['單複'] == '單' and (len(修) == 1) and (修[0] not in _不是裡面的) and (not 字的用處(修[0]) & {'其餘', '另外的', '每一個', '全部'}) and re.search(f'\\bthe {修[0]} $', x[:int(w['位'])]):
                點.append(f'the {修[0]} {底}')
        點 += [m[0].lower() for m in re.finditer(f"\\b{底.capitalize()} [A-Z]\\b(?!')", x)]
    點 = list(dict.fromkeys(點))
    if any((p in 句們[k].lower() for p in 點)) or re.search('(?i)\\b(?:except|but not)\\b', 句們[k]):
        return 題
    if 點 and (not any((p in 後[-1].lower() for p in 點))) and any((r['角色'] == '共' for r in 語.取欄(接基本行.基本行(後[-1]), '角'))):
        裡搬 = [x for x in 後[:-1] if sum((p in x.lower() for p in 點)) == 2 and {r['角色'] for r in 語.取欄(接基本行.基本行(x), '角') if r['角色'] in ('從', '到')} == {'從', '到'} and (len(語.取欄(接基本行.基本行(x), '動')) == 1)]
        return ' '.join([*句們[:k + 1], *(x for x in 後 if x not in 裡搬)]) if 裡搬 else 題
    if not 點 or not any((p in 後[-1].lower() for p in 點)) or any((re.match(f'(?i){p} (?:has|had|holds|contains)\\b', x) for p in 點 for x in [*句們[:k], *後[:-1]])):
        return 題
    前 = [x for j, x in enumerate(句們[:k]) if any((w['原形'] != 底 for w in 語.取欄(底們[j], '詞')))]
    return ' '.join([*前, *(f"{p[0].upper()}{(p[1:] if p.startswith('the ') else p[1:-1] + p[-1].upper())} has {d['值']} {(物詞['原字'] if 物詞['單複'] == '多' else 物詞['原字'])}." for p in 點), *後])
第幾個也是.說得出 = lambda 題, 句: '只問點了名的那幾個，一共幾個用不到；或是自己人搬來搬去，一共沒變' if 第幾個也是(題) != 題 and (not 句.endswith('?')) else ''

def 一隻就是每一隻(題: str) -> str:
    import 題文正規
    from 基本.查 import 字式
    *前們, 問 = 題文正規.切句(題) or ['']
    if len(前們) != 1 or not (m := re.match(f"(?i)one ([a-z]+) [a-z]+ [^.]*\\b(?:per|an?|{字式('每一個')}) [a-z]+\\.$", 前們[0])) or re.search('(?i)\\b(?:another|other|only)\\b', 題) or (not re.search(f'\\b\\d+ {m[1]}', 問)):
        return 題
    return f"{('An' if m[1][0].lower() in 'aeiou' else 'A')}{前們[0][3:]} {問}"

def _只有這一群(句們: list) -> str:
    import 接基本行
    行們 = [list(接基本行.基本行(句)) for 句 in 句們]
    群們 = {_單(d['原形']) for 行 in 行們 for d in 語.取欄(行, '詞') if d['型別'] in ('人', '一群人') and any((n['跟'] == d['號'] and n['值'].isdigit() and (int(n['值']) > 1) for n in 語.取欄(行, '數')))}
    return 群們.pop() if len(群們) == 1 else ''

def 問其中一個(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    *前們, 問 = 題文正規.切句(題)
    if not _最後那個不一定滿([接基本行.基本行(x) for x in (*前們, 問)], (re.search('(?i)\\bthe (?:first|second|third|fourth|last) ([a-z]+)', 問) or [0, ''])[1]) and (not __import__('概念.照規律', fromlist=['說一步']).說一步(' '.join(前們))) and (點 := re.search('(?i)\\bthe (?:first|second|third|fourth|last) ([a-z]+)(?=\\?| (?:now|left))', 問)) and (not re.search(f'(?i)\\b{點[0][4:]}\\b', ' '.join(前們))) and re.search(f'(?i)\\beach {點[1]}\\b', 前們[-1] if 前們 else ''):
        問 = f'{問[:點.start()]}one {點[1]}{問[點.end():]}'
    問行 = list(接基本行.基本行(問))
    群 = _只有這一群(前們)
    if 群 and (他 := next(((n, d) for n in 語.取欄(問行, '數') for d in 語.取欄(問行, '代') if n['跟'] == d['號'] and n['怎麼跟'] == '其中' and (n['值'] == '1') and ('多' in d['線索'])), None)):
        問 = f"{問[:int(他[0]['位'])]}{他[0]['原字']} {群}{問[int(他[1]['位']) + len(他[1]['原字']):]}"
        問行 = list(接基本行.基本行(問))
    詞 = {d['號']: d for d in 語.取欄(問行, '詞')}
    一們 = [n for n in 語.取欄(問行, '數') if n['跟'] in 詞 and (n['怎麼跟'] == '其中' and n['值'].isdigit() or (n['值'] == '1' and n['原字'].lower() in ('one', '1') and (n['怎麼跟'] == '幾個') and (詞[n['跟']]['單複'] == '單')))]
    if len(一們) != 1:
        return 題
    其中 = 一們[0]['怎麼跟'] == '其中'
    if 詞[一們[0]['跟']]['型別'] == '時間':
        return 題
    if 問[int(一們[0]['位']) + len(一們[0]['原字']):int(詞[一們[0]['跟']]['位'])].strip() not in (('of the', 'of them') if 其中 else ('',)):
        return 題
    if 詞[一們[0]['跟']]['型別'] == '時間' and any((查.字的用處(w) & {'合起來', '一起做'} for w in re.findall('[a-z]+', 問.lower()))):
        return 題
    名, 有每 = (_單(詞[一們[0]['跟']]['原形']), False)
    for 句 in 前們:
        行 = list(接基本行.基本行(句))
        詞們 = 語.取欄(行, '詞')
        每們 = [int(u['位']) for u in 語.取欄(行, '用處') if u['哪種'] == '每一個']
        if 群 and _單(群) == 名 and 每們 and (not any((_單(d['原形']) == 名 for d in 詞們))) and (not any((句[p:int(d['位'])].count(' ') == 1 for p in 每們 for d in 詞們 if int(d['位']) > p))):
            有每 = True
        for d in 詞們:
            if _單(d['原形']) != 名:
                continue
            if any((p < int(d['位']) and (not any((p < int(x['位']) < int(d['位']) for x in 詞們))) for p in 每們)):
                有每 = True
            elif any((n['跟'] == d['號'] and n['值'] == 'both' for n in 語.取欄(行, '數'))) and (not any((r['角色'] == '共' for r in 語.取欄(行, '角')))):
                有每 = True
            elif not any((n['跟'] == d['號'] and n['值'].isdigit() and (int(n['值']) > 1) for n in 語.取欄(行, '數'))):
                if 其中 and 有每 and any((n['跟'] == d['號'] and n['值'] == '1' and (n['原字'].lower() in ('one', '1')) for n in 語.取欄(行, '數'))):
                    raise 分不清(題目沒說(f'有一個 {名} 後來不一樣了，問的是哪一個沒說'))
                return 題
            elif 每們:
                有每 = True
    位, 物 = (int(一們[0]['位']), 詞[一們[0]['跟']])
    if 其中 and 有每 and 物['位']:
        多 = 一們[0]['值'] != '1'
        問 = f"{問[:位]}{一們[0]['原字']} {(物['原字'] if 多 else _單(物['原字']))}{問[int(物['位']) + len(物['原字']):]}"
        if 多:
            return ' '.join([*前們, 問])
    return ' '.join([*前們, 問[:位] + 'each' + 問[位 + len(一們[0]['原字']):]]) if 有每 else 題
