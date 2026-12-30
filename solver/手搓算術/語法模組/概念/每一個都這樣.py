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
            出[k] = f"{句[:int(一['位'])]}{一['原字']} {_單(群['原字'])}{句[int(群['位']) + len(群['原字']):]}"
    return ' '.join(出) if 出 != 句們 else 題

def 一隻就是每一隻(題: str) -> str:
    import 題文正規
    from 基本.查 import 字式
    *前們, 問 = 題文正規.切句(題) or ['']
    if len(前們) != 1 or not (m := re.match(f"(?i)one ([a-z]+) [a-z]+ [^.]*\\b(?:per|an?|{字式('每一個')}) [a-z]+\\.$", 前們[0])) or re.search('(?i)\\b(?:another|other|only)\\b', 題) or (not re.search(f'\\b\\d+ {m[1]}', 問)):
        return 題
    return f"{('An' if m[1][0].lower() in 'aeiou' else 'A')}{前們[0][3:]} {問}"

def 問其中一個(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    *前們, 問 = 題文正規.切句(題)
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
        for d in 詞們:
            if _單(d['原形']) != 名:
                continue
            if any((p < int(d['位']) and (not any((p < int(x['位']) < int(d['位']) for x in 詞們))) for p in 每們)):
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
