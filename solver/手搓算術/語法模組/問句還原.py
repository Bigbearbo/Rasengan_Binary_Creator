# -*- coding: utf-8 -*-
import json
import os
import re
import 問句點名
import 每句出事實 as 主線
import 題文正規
占 = '104729'
_表快 = None

def _表() -> dict:
    global _表快
    if _表快 is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '問句還原.json'), encoding='utf-8') as f:
            d = json.load(f)
        _表快 = {k: set(v) if isinstance(v, list) else v for k, v in d.items()}
    return _表快

def _主詞長(詞們: list) -> int:
    d = _表()
    if not 詞們:
        return 0
    if 詞們[0].lower() in d['代名主詞']:
        return 1
    if 詞們[0].lower() in d['限定詞']:
        return 3 if len(詞們) > 3 and (not _動(詞們[2])) and _動(詞們[3]) else 2
    n = 0
    while n < len(詞們) and 詞們[n][:1].isupper():
        n += 1
        if n + 1 < len(詞們) and 詞們[n] == 'and' and 詞們[n + 1][:1].isupper():
            n += 1
    return n

def _動(w: str) -> bool:
    return w.lower() in 主線._方向()

def _形(助: str, 動: str) -> str:
    d = _表()
    if 助 == 'did':
        return d['過去例外'].get(動) or 題文正規.過去式(動)
    if 助 == 'does':
        return d['現在例外'].get(動) or next((w for w in __import__('概念詞').詞形(動)[1:] if w.endswith('s')), 動 + 's')
    return 動 if 助 in d['不留的助動詞'] else f'{助} {動}'

def _單位(字: str, 物: str, 前文: str) -> str:
    d = _表()
    訊 = d['單位資訊'][字]
    if 字 == 'much' and 物 in ('', 'money'):
        有 = [d['錢']]
    else:
        有 = [u for u in 訊.get('單位', []) if re.search(f"(?i)\\b(?:{u}s?|{d['複數例外'].get(u, u)})\\b", 前文)] or [訊.get('預設')]
    return d['複數例外'].get(有[0]) or 有[0] + 's' if len(有) == 1 and 有[0] else ''

def 後半(尾: str) -> str:
    詞們 = 尾.split()
    k = next((i for i, w in enumerate(詞們) if w.lower() in _表()['接子句']), None)
    return '' if k is None else ' '.join(詞們[k:])

def 還原(問句: str, 前文: str='', 省物: bool=False) -> tuple | None:
    d = _表()
    s = re.sub('\\s*[?.]+\\s*$', '', 問句.strip())
    m = re.match('(?i)^(?:what (?:is|was|are|were)|find) (the .+)$', s)
    if m:
        return (f'{m[1][0].upper()}{m[1][1:]} is {占}.', None, 'is', '')
    m = re.match('(?i)^how (\\w+) (.+)$', s)
    字 = m[1].lower() if m else ''
    if 字 not in d['單位資訊']:
        return None
    詞們 = m[2].split()
    k = next((i for i, w in enumerate(詞們) if w.lower() in d['助動詞']), None)
    if k is None:
        k = next((i for i, w in enumerate(詞們) if i and (_動(w) or (__import__('詞形').動詞原形(w) != w and (not w.endswith('s'))))), None)
        return None if 字 != 'many' or k is None else (f"{占} {' '.join(詞們)}.", None, 詞們[k].lower(), ' '.join(詞們[k + 1:]))
    物, 助, 後 = (' '.join(詞們[:k]), 詞們[k].lower(), 詞們[k + 1:])
    if 字 == 'many':
        if not 物 and (not 省物):
            return None
    else:
        單 = _單位(字, 物.lower(), 前文)
        if not 單 and (not 物):
            return None
        物 = 單 if 物.lower() in ('', 'money') else f'{單} of {物}' if 單 and ' ' not in 物 else 物
        if d['單位資訊'][字].get('留字'):
            物 = f'{物} {字}'
    if not 後 or 後[0] == 'not':
        return (f"{占} {物} {助} {' '.join(後)}.", None, 助, ' '.join(後)) if 省物 and len(後) > 1 and 物 and (助 in d['be']) else None
    if 後[0].lower() == 'there':
        return (f"There {助} {占} {物}{''.join((' ' + w for w in 後[1:]))}.", None, 助, ' '.join(後[1:]))
    n = _主詞長(後)
    if not n:
        if 助 in d['不留的助動詞']:
            return None
        i = 1 if 助 not in d['be'] and 後[0] == 'be' else 0
        return (f"{占} {物} {助} {' '.join(後)}.", None, 後[min(i, len(後) - 1)].lower(), ' '.join(後[i + 1:]))
    主 = ' '.join(後[:n])
    主句 = 主[:1].upper() + 主[1:]
    if 助 in d['be'] and (n == len(後) or d['單位資訊'][字].get('留字')):
        return (f"{主句} {助} {占} {物}{''.join((' ' + w for w in 後[n:]))}.", 主, 助, ' '.join(後[n:]))
    if n == len(後):
        return None
    動, 尾 = (後[n].lower(), 後[n + 1:])
    附 = ' ' + 尾.pop(0) if 尾 and 尾[0] in d['附在動詞後'] and (len(尾) < 2 or 尾[1].lower() not in d['限定詞']) else ''
    if 尾 and 尾[-1] in d['懸空介詞']:
        附 += ' ' + ' '.join(尾)
        尾 = []
    述 = f'{助} {動}' if 助 in d['be'] else _形(助, 動)
    if 尾 and (尾[0] in d['受詞代名詞'] or (尾[0][:1].isupper() and __import__('句子成分').是人名(尾[0]))):
        述, 尾 = (f'{述} {尾[0]}', 尾[1:])
    return (f"{主句} {述}{附} {占} {物}{(' ' + ' '.join(尾) if 尾 else '')}.", 主, 動, ' '.join(尾))

def _抄(v, 抄過: dict):
    if type(v) not in (dict, list, set):
        return v
    if id(v) not in 抄過:
        新 = 抄過[id(v)] = type(v)()
        if type(v) is dict:
            新.update(((k, _抄(x, 抄過)) for k, x in v.items()))
        elif type(v) is list:
            新.extend((_抄(x, 抄過) for x in v))
        else:
            新.update(v)
    return 抄過[id(v)]

def _讀空句(讀, 句: str):
    簿, n = (讀.簿, len(讀.簿.事實))
    快, 身, 抄過 = (主線._簿快照(讀), {k: v for k, v in vars(讀).items() if k != '簿'}, {})
    vars(讀).update({k: _抄(v, 抄過) for k, v in 身.items()})
    裝們 = [v for v in vars(簿).values() if type(v) in (dict, list, set)] + [主線._代名歧義旗, 主線._剩全旗, 主線._讀跡]
    存們, 簿有 = ([type(v)(v) for v in 裝們], set(vars(簿)))
    try:
        句們 = [x for x in 主線._句們(' '.join([*(讀.句們 or [])[:-1], 句, *(讀.句們 or [])[-1:]])) if 占 in x]
        率前 = len(getattr(讀, '率量', None) or [])
        if len(句們) == 1 and (後 := 後半(句.rstrip('.'))) and (後 not in 句們[0]):
            return f'【漏讀】問句後半「{後}」沒讀懂'
        if len(句們) != 1 or 主線._讀一句(讀, max(len(讀.句們) - 1, 0), 句們[0]):
            return None
        新 = [f for f in 簿.事實[n:] if any((str(x) == 占 for x in f))]
        散 = [x for x in (getattr(讀, '率量', None) or [])[率前:] if x.get('散') and x.get('向') and x.get('頭')]
        主們 = {散[0]['主']} if 散 and 散[0]['主'] else {p for p, o in 讀.見 if 散 and p and (o == 散[0]['頭'])}
        if not 新 and len(散) == 1 == len(主們):
            我, 物號 = (簿.人號(主們.pop()), 簿.物號(散[0]['頭']))
            新 = [('移轉', '', 讀.t, *((我, '外') if 散[0]['向'] == '失' else ('外', 我)), 物號, 占)]
        if len(新) != 1 or 新[0][0] != '移轉':
            return None
        return (新[0], {v: k for k, v in list(簿.人.items()) + list(簿.物.items())})
    finally:
        主線._簿還原(讀, 快)
        for 裝, 存 in zip(裝們, 存們):
            裝.clear()
            (裝.extend if type(裝) is list else 裝.update)(存)
        for k in set(vars(簿)) - 簿有:
            delattr(簿, k)
        for k in set(vars(讀)) - set(身) - {'簿'}:
            delattr(讀, k)
        vars(讀).update(身)

def _詞根(動: str) -> set:
    return 主線._同動形(動) | set(__import__('概念詞').詞形(動))

def _那段話(讀, f) -> str:
    m = re.match('[A-Z](\\d+)\\.', str(f[1]))
    句們 = 讀.句們 or []
    if not m or int(m[1]) >= len(句們) - 1:
        return ''
    句 = 句們[int(m[1])]
    字 = re.search('"([^"]*)"', str(讀.簿.行角色.get(f[1]) or ''))
    段們 = re.split(',? and (?:then )?|, then |; ', 句)
    中 = [x for x in 段們 if 字 and 字[1] and re.search('(?<![\\w.])' + re.escape(字[1]) + '(?![\\w])', x)]
    return 中[0] if len(中) == 1 else 句

def _要講到(尾: str) -> set:
    尾 = re.sub('\\b(?:to|from) (?:the |his |her |their )?[A-Za-z]+', ' ', 尾)
    return {主線._幹(w.lower()) for w in re.findall('[A-Za-z]+', 尾)} - _表()['不算指定']

def _前面那個(讀, 號: str, 名: dict) -> str:
    if 號 == '外' or 號 in 讀.簿.人.values():
        return 號
    中 = [v for k, v in 讀.簿.人.items() if k.endswith(f' {名.get(號)}')]
    return 中[0] if len(中) == 1 else 號

def 讀問(讀, 問句: str) -> str | None:
    還 = 還原(問句, ' '.join((讀.句們 or [])[:-1]))
    if not 還:
        return '不歸'
    空句, 主, 動, 尾 = 還
    if 動 in _表()['標價動詞'] and 主:
        return _價錢(讀, 主, 尾)
    if set(尾.lower().split()) & set(_表()['不是拿到'].get(動, ())):
        return '不歸'
    讀出 = _讀空句(讀, 空句)
    if not 讀出:
        return '不歸'
    if isinstance(讀出, str):
        return 讀出
    行, 名 = 讀出
    if f'{動} {名.get(行[5])}' in 讀.簿.物:
        return '不歸'
    行 = tuple((_前面那個(讀, x, 名) if i in (3, 4) else x for i, x in enumerate(行)))
    因 = _對帳(讀, 行, 名, 動, 尾)
    有起始 = any((f[0] == '量' and f[2] == 0 and (f[3] in 行[3:5]) and (f[4] == 行[5]) and (讀.簿.量名.get(f[5]) if isinstance(f[5], str) else f[5]) for f in 讀.簿.事實))
    return f'{因}（有起始量）' if 因 and 因 != '不歸' and 有起始 else 因

def _對帳(讀, 行, 名: dict, 動: str, 尾: str) -> str | None:
    簿 = 讀.簿
    來, 去, 物 = (行[3], 行[4], 行[5])
    說 = f'{名.get(來, 來)}→{名.get(去, 去)} 的 {名.get(物, 物)}'
    中 = _說的是(讀, 來, 去, 物, 動)
    if 中:
        要 = _要講到(尾)
        合 = [f for f, 話 in 中 if 要 <= {主線._幹(w) for w in 話}]
        if not 合:
            return f"【關係讀錯】問的動作（{說}，{動} {尾}）帳上沒有：題目那筆沒說是 {'、'.join(sorted(要))}"
        if len(合) > 1 and 動 not in 問句點名._表()['也算']:
            return f'【關係讀錯】問的動作（{說}，{動}）帳上有 {len(合)} 筆，不知道問哪一次'
        簿.問 = ' + '.join((f'({_量(f)})' for f in 合)) if len(合) > 1 else _量(合[0])
        接上 = {f[6] for f in 合 if not f[1]} | {x for f in 合 if f[0] == '率' for x in f[3:5]}
        反向 = {x['名'] for x in getattr(讀, '率量', None) or [] if x.get('散') and x.get('向') == ('失' if 來 == '外' else '得') and (簿.物.get(x.get('頭')) == 物)}
        讀.未接 = set(getattr(讀, '未接', None) or ()) - 接上 - 反向
        return None
    if any((x.get('散') and x.get('向') for x in getattr(讀, '率量', None) or [])):
        return '不歸'
    動過 = [f for f in 簿.事實 if f[0] in ('移轉', '取分') and f[5] == 物 and {來, 去} - {'外'} & set(f[3:5])]
    return _補一筆(讀, 行, 說, 動) if not 動過 else f'【關係讀錯】問的動作（{說}，{動}）帳上沒有：故事裡沒有這件事'

def _價錢(讀, 主: str, 尾: str) -> str | None:
    簿, 詞們 = (讀.簿, [w for w in 主.lower().split() if w not in _表()['限定詞']])
    if not 詞們 or 尾.lower() not in _表()['一共']:
        return '不歸'
    物, 錢 = (讀.物名(詞們[-1]), 簿.物.get(_表()['錢']))
    底們 = {x['名'] for x in getattr(讀, '率量', None) or [] if x.get('頭') == 物 and set(詞們[:-1]) <= {w.lower() for w in x.get('詞') or ()}}
    筆 = [f for f in 簿.事實 if f[0] == '率' and f[4] in 底們 and (f[5] == 錢) and isinstance(f[3], str) and (物 != 詞們[-1] or 簿.量名.get(f[4]) == 1)]
    if len(筆) != 1:
        return '不歸' if not 筆 else f'【關係讀錯】問 {主} 多少錢，帳上買了 {len(筆)} 次，不知道問哪一次'
    簿.問 = 筆[0][3]
    讀.未接 = set(getattr(讀, '未接', None) or ()) - set(筆[0][3:5])
    return None

def _說的是(讀, 來, 去, 物, 動: str) -> list:
    簿 = 讀.簿
    形 = _詞根(動) | set(問句點名._表()['也算'].get(動, ()))
    換 = set(問句點名._表()['換過的字'].get(動, ()))
    倒 = {w for v in _表()['另一頭'].get(動, ()) for w in _詞根(v)}
    出 = []
    for f in 簿.事實:
        if f[0] in ('移轉', '取分') and f[5] == 物 and (來 == '外' or f[3] == 來) and (去 == '外' or f[4] == 去):
            話 = {w.lower() for w in re.findall('[A-Za-z]+', _那段話(讀, f))}
            if 動 in 主線._泛收動詞() and f[4] == 去 or 話 & 形 or (話 & 換 and 'some' in 話 and isinstance(f[6], str)) or ('外' not in f[3:5] and 話 & 倒):
                出.append((f, 話))
        elif f[0] == '率' and f[5] == 物 and (來 == '外') and (主線._方向().get(題文正規.過去式(動)) == '得'):
            話 = {w.lower() for w in re.findall('[A-Za-z]+', _那段話(讀, f))}
            if 話 & 形 and (f[3] == f'{去}.{物}' or list(簿.人.values()) == [去]) and (not any((g[0] in ('移轉', '取分', '加總') and any((f[3] == x or (isinstance(x, list) and f[3] in x) for x in g[3:])) for g in 簿.事實))):
                出.append((f, 話))
    我, 向 = (來, '失') if 來 != '外' else (去, '得')
    for x in getattr(讀, '率量', None) or []:
        if '外' in (來, 去) and x.get('散') and (x.get('向') == 向) and x.get('主') and (簿.人.get(x['主']) == 我) and (簿.物.get(x.get('頭')) == 物):
            話 = {w.lower() for w in x['詞']}
            if 話 & 形:
                出.append((('移轉', '', x['t'], 來, 去, 物, x['名']), 話))
    return 出

def _量(f) -> str:
    if f[0] == '率':
        return f'{f[3]}@t{f[2]}' if '.' in f[3] else f[3]
    if f[0] == '移轉' and isinstance(f[6], str):
        return f[6]
    格, 失 = (f'{f[3]}.{f[5]}', True) if f[3] != '外' else (f'{f[4]}.{f[5]}', False)
    前, 後 = (f'{格}@t{f[2] - 1}', f'{格}@t{f[2]}')
    return f'{前} - {後}' if 失 else f'{後} - {前}'

def _補一筆(讀, 行, 說: str, 動: str) -> str | None:
    簿 = 讀.簿
    我們 = {f[3] for f in 簿.事實 if f[0] == '量' and f[4] == 行[5]} & set(行[3:5])
    if len(我們) != 1:
        return f'【關係讀錯】問的動作（{說}，{動}）帳上沒有，前後兩個數也不齊'
    我 = 我們.pop()
    數們 = sorted((f for f in 簿.事實 if f[0] == '量' and f[3:5] == (我, 行[5])), key=lambda f: f[2])
    if len(數們) != 2 or 數們[0][2] == 數們[1][2] or any((isinstance(f[5], str) for f in 數們)):
        return f'【關係讀錯】問的動作（{說}，{動}）帳上沒有，前後兩個數也不齊'
    if any((isinstance(f, tuple) and f[0] not in ('量',) and any((str(x).startswith(f'{我}.{行[5]}') for x in f[3:])) for f in 簿.事實)) or 讀.未接:
        return f'【關係讀錯】問的動作（{說}，{動}）帳上沒有，而且這本帳還有別的關係，不能用前後相減'
    失 = 行[3] == 我
    if (數們[0][5] > 數們[1][5]) != 失:
        return f'【關係讀錯】問的動作（{說}，{動}）跟前後兩個數的多少相反'
    y = 簿.新量名('y')
    簿.量名[y] = None
    簿.量角色[y] = {'句': -1, '文': 說, '角色': '所求·動作', '由': []}
    簿.事實.append(('移轉', f'Q.{len(簿.事實) + 1}', 數們[1][2], '外' if not 失 else 我, 我 if not 失 else '外', 行[5], y))
    簿.問 = y
    return None
