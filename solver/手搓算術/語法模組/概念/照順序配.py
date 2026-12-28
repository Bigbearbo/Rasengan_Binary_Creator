# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
import 詞形
from 基本.查 import 字的用處 as 用處
from 事實種類 import 分不清, 題目沒說
_不是各配各的 = re.compile('\\b(?:together|altogether|in total|in all|combined|total|each|every|both|apiece|between|than|or|either)\\b', re.I)
_照順序 = re.compile(',? (?:respectively|in that order)\\b,?', re.I)
_前面的字 = re.compile('(?:\\b(?:the|an?|his|her|their|my|our|mr\\.|mrs\\.|ms\\.|dr\\.) )$', re.I)

def _兩串(句: str, 行們: list) -> tuple:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位'].isdigit()}
    詞 |= {d['號']: {**d, '型別': '', '單複': ''} for d in 語.取欄(行們, '代') if d['線索'].startswith('量詞 ') and d['位'].isdigit()}
    數, 編 = ({}, {})
    for d in 語.取欄(行們, '數'):
        if d['怎麼跟'] == '編號' and d['位'].isdigit():
            編[d['跟']] = d
        elif d['位'].isdigit() and re.search('\\d', d['原字']):
            數.setdefault(d['跟'], d)
    修 = {d['號']: d for d in 語.取欄(行們, '修') if d['號'] in 詞 and d['位'].isdigit()}
    一起 = {}
    for h, d in 詞.items():
        一起.setdefault(('字', d['位']), []).append(h)
        if h in 編:
            一起.setdefault(('編', d['原字']), []).append(h)
    for d in 語.取欄(行們, '角'):
        if d['誰'] in 詞 and d['角色'] in ('主', '到', '受'):
            一起.setdefault((d['號'], d['角色']), []).append(d['誰'])
    位 = lambda h: int((數.get(h) or 詞[h])['位'])
    串們 = {}
    排 = lambda 們: tuple(sorted(們, key=lambda h: (位(h), int((修.get(h) or 詞[h])['位']))))
    for d in 語.取欄(行們, '並列'):
        號們 = {h for h in d['號們'].split('、') if h in 詞}
        if d['字'] in ('or', '或') or len(號們) < 2:
            continue
        if len((日 := {h for h in 號們 if 詞[h]['型別'] == '時間'})) > 1:
            號們 = 日
        號們 = max((set(v) for v in 一起.values() if 號們 <= {*v}), key=len, default=號們)
        串們[排(號們)] = 1
    for 們 in map(set, 一起.values()):
        if len(們) > 1 and (not any((們 & {*k} for k in 串們))) and (們 <= {*數} or 們 <= {*修} or (not 們 & {*數})):
            串們[排(們)] = 0
    少讀 = 0 in 串們.values()
    名串, 數串 = ([], [])
    for 號們 in 串們:
        if 詞[號們[-1]]['單複'] == '多' and all((詞[h]['單複'] == '單' for h in 號們[:-1])) and (not any((h in 數 for h in 號們))):
            continue
        同 = len({詞[h]['位'] for h in 號們}) == 1
        if all((h in 數 for h in 號們)):
            串 = []
            for h in 號們:
                起, 字 = (int(數[h]['位']), 數[h]['原字'])
                迄 = 起 + len(字) if 同 or 字[0] == '$' else int(詞[h]['位']) + len(詞[h]['原字'])
                串.append((起, 迄, 句[起:迄]))
            夾 = [d for d in [*詞.values(), *語.取欄(行們, '修')] if d['位'].isdigit() and 串[0][0] < int(d['位']) < 串[-1][0] and (d.get('原字') != '$')]
            數串.append((串, not 夾))
        elif not any((h in 數 for h in 號們)) and (not 同):
            串 = []
            for h in 號們:
                起, 迄 = (int(詞[h]['位']), int(編[h]['位']) + len(編[h]['原字']) if h in 編 else int(詞[h]['位']) + len(詞[h]['原字']))
                while (m := _前面的字.search(句[:起])):
                    起 = m.start()
                串.append((起, 迄, 句[起:迄]))
            名串.append((串, '時間' if 串們[號們] and all((詞[h]['型別'] == '時間' for h in 號們)) else ''))
        elif 同 and all((h in 修 for h in 號們)):
            名串.append(([(int(修[h]['位']), int(修[h]['位']) + len(修[h]['修']), 修[h]['修']) for h in 號們], '修'))
    return (名串, 數串, 少讀)

def _後面變一個(句: str, 迄: int, 物位: int, 動: dict) -> list:
    from 補成整句 import _第三
    換們 = []
    if 物位 >= 0:
        字 = 句[物位:].split(' ')[0].rstrip('.,?')
        換們.append((物位, 物位 + len(字), 詞形.幹(字) or 字))
        迄 = 物位 + len(字)
    if 動:
        起 = int(動['位'])
        字, 起 = (動['原字'], 起) if 起 == 迄 + 1 else (句[迄 + 1:起].split(' ')[0], 迄 + 1)
        if (新 := _第三(字)):
            換們.append((起, 起 + len(字), 新))
    return 換們

def _換(句: str, 換們: list) -> str:
    for 起, 迄, 新 in sorted(換們, reverse=True):
        句 = 句[:起] + 新 + 句[迄:]
    return 句

def _點名(字: str, 文: str) -> bool:
    頭 = re.sub('^(?:the|an?|his|her|their|my|our|mr\\.|mrs\\.|ms\\.|dr\\.) ', '', 字, flags=re.I)
    if ' ' in 頭:
        return bool(re.search(f'\\b{re.escape(頭)}\\b', 文, re.I))
    單 = 詞形.幹(頭.lower()) or 頭.lower()
    return any(((詞形.幹(w.lower()) or w.lower()) == 單 for w in re.findall('[A-Za-z]+', 文)))

def 配(句: str, 別處: str) -> list:
    import 基本
    依序 = bool(_照順序.search(句))
    句 = _照順序.sub(lambda m: '' if 句[m.end():m.end() + 1] in '.?' else m[0][-1:] if m[0][-1:] == ',' else '', 句)
    if _不是各配各的.search(句):
        return []
    行們 = 基本.讀(句)
    名串, 數串, 少讀 = _兩串(句, 行們)
    if len(名串) != 1 or len(數串) != 1:
        return []
    (名們, 種), (數們, 同種) = (名串[0], 數串[0])
    if not any((_點名(x, 別處) for _, _, x in 名們)) and (not re.search('\\b(?:who|which|whose)\\b', 別處, re.I)):
        return []
    if not (同種 or 依序):
        if 種 == '時間':
            raise 分不清(題目沒說(f"{'、'.join((x for *_, x in 名們))} 各是哪一種，沒說"))
        return []
    串外 = 句[:數們[0][0]] + 句[數們[-1][1]:]
    if re.search('\\d', 串外):
        return []
    if len({x.lower() for *_, x in 名們}) < len(名們):
        return []
    if len(名們) != len(數們) and (少讀 or 句[:名們[0][0]].endswith(', ')):
        return []
    if len(名們) != len(數們):
        raise 分不清(題目沒說(f"{'、'.join((x for *_, x in 名們))} 有 {len(名們)} 個，數只有 {len(數們)} 個，不知道怎麼配"))
    頭, 尾 = ((名們[0][0], 名們[-1][1]), (數們[0][0], 數們[-1][1]))
    物位 = next((int(d['位']) for d in 語.取欄(行們, '詞') if d['位'].isdigit() and int(d['位']) == 頭[1] + 1), -1) if 種 == '修' else -1
    動們 = [d for d in 語.取欄(行們, '動') if d['位'].isdigit() and int(d['位']) > 頭[1]]
    動 = min(動們, key=lambda d: int(d['位'])) if 動們 and 種 != '時間' and (頭[1] < 尾[0]) else {}
    後們 = _後面變一個(句, 頭[1], 物位, 動)
    賣 = bool(動) and 動['原形'] in ('cost', 'weigh')
    出 = []
    for i, ((_, _, 名), (_, _, 數)) in enumerate(zip(名們, 數們)):
        if 賣 and re.fullmatch('[A-Za-z][a-z]+s', 名):
            名 = 詞形.幹(名.lower()) or 名.lower()
            名 = f"{('an' if 名[0] in 'aeiou' else 'a')} {名}"
        換們 = [(*頭, 名[0].upper() + 名[1:] if 頭[0] == 0 else 名), (*尾, 數)] + 後們
        s = _換(句, 換們)
        if i:
            s = re.sub('(?<=, )an? (?=[a-z]+ [a-z]+)', 'the ', re.sub('^An? (?=[a-z]+ )', 'The ', s) if 頭[0] else s)
        出.append(re.sub('\\bhas ((?:[a-z]+ )*?)([a-z]+s) of (?=\\d)', lambda m: f'has a {m[1]}{詞形.幹(m[2]) or m[2]} of ', s))
    return 出

def 配中文(句: str, 行們: list) -> list:
    名串, 數串, _ = _兩串(句, 行們)
    if len(名串) != 1 or len(數串) > 1 or 語.取欄(行們, '疑') or 語.取欄(行們, '沒讀'):
        return []
    各 = next(({'起': int(d['位']), '迄': int(d['位']) + len(d['原字'])} for r in 語.取欄(行們, '角') if r['角色'] == '每' for d in 語.取欄(行們, '字') if d['號'] == r['誰']), None)
    分別 = [(int(m['位']), int(m['位']) + len(m['修']), '') for m in 語.取欄(行們, '修') if m['位'].isdigit() and '一個對一個' in 用處(m['修'])]
    尾巴 = {int(d['位']) + len(d['原字']): d['號'] for d in 語.取欄(行們, '詞') if d['位'].isdigit()}
    修頭 = lambda 起, 迄: min([起, *(int(m['位']) for m in 語.取欄(行們, '修') if m['號'] == 尾巴.get(迄) and m['位'].isdigit())])
    名們 = [((頭 := 修頭(起, 迄)), 迄, 句[頭:迄]) for 起, 迄, _ in 名串[0][0]]
    數們 = 數串[0][0] if 數串 else []
    if 數們 and (len(數們) != len(名們) or not 數串[0][1]) or (not 數們 and (not 各)):
        return []
    數外 = [n for n in 語.取欄(行們, '數') if n['位'].isdigit() and (not any((起 <= int(n['位']) < 迄 for 起, 迄, _ in 數們)))]
    if len(數外) != (0 if 數們 else 1) or any((not n['值'].replace('.', '', 1).isdigit() for n in 數外)):
        return []
    拿掉 = [*分別, *([(各['起'], 各['迄'], '')] if 各 else [])]
    return [_換(句, [(名們[0][0], 名們[-1][1], 名), *([(數們[0][0], 數們[-1][1], 數們[i][2])] if 數們 else []), *拿掉]) for i, (_, _, 名) in enumerate(名們)]

def 照題(題: str) -> str:
    if len(re.findall('\\d+(?:\\.\\d+)?', 題)) < 2 or not re.search('\\d(?: [a-z]+)?,? and \\$?\\d', 題):
        return 題
    import 題文正規
    句們 = 題文正規.切句(題)
    出, 換了 = ([], False)
    for i, 句 in enumerate(句們):
        新 = [] if 句.rstrip().endswith('?') or i == len(句們) - 1 else 配(句, ' '.join(句們[:i] + 句們[i + 1:]))
        出 += 新 or [句]
        換了 = 換了 or bool(新)
    return ' '.join(出) if 換了 else 題
