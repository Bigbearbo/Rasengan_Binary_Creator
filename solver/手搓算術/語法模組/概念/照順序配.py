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
_一個數 = '(?:\\$\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+)(?! and \\d+/)'
_數們 = re.compile(f'(?<![\\w$.]){_一個數}(?:, {_一個數})*,? and {_一個數}(?![\\w/])')
_有名字 = '[A-Z][a-z]+(?: [A-Z]\\b)?'
_名字們 = re.compile(f'\\b(?P<房>[A-Z][a-z]+) \\d+(?:, (?P=房) \\d+)*,? and (?P=房) \\d+\\b|\\b{_有名字}(?:, {_有名字})*,? and {_有名字}')
_那個 = '(?:the|an?|his|her|their) [a-z]+(?: [a-z]+)?'
_句尾那幾個 = re.compile(f'(?<= ){_那個}(?:, {_那個})*,? and {_那個}(?=\\.$)')
_編號們 = re.compile('\\b(?P<群>[A-Za-z][a-z]+s) (?P<列>[A-Z]\\b(?:, [A-Z]\\b)*,? and [A-Z])\\b')

def _切串(字: str, 起: int) -> list:
    出, 位 = ([], 0)
    for m in [*re.finditer(',? and |, (?=\\D|\\d+(?:,|$| ))', 字), None]:
        迄 = m.start() if m else len(字)
        出.append((起 + 位, 起 + 迄, 字[位:迄]))
        位 = m.end() if m else 迄
    return 出

def _寫明分別(句: str) -> list:
    import 基本
    import 數詞
    數串 = [_切串(m[0], m.start()) for m in _數們.finditer(句)]
    if not 數串 or len({len(x) for x in 數串}) != 1:
        return []
    幾, 行們, 名串 = (len(數串[0]), 基本.讀(句), [])
    if (m := _編號們.search(句)):
        單 = 詞形.幹(m['群'].lower()) or m['群'].lower()
        單 = 單[0].upper() + 單[1:] if m['群'][0].isupper() else 單
        項 = _切串(m['列'], m.start('列'))
        名串.append([(m.start(), 項[0][1], f'{單} {項[0][2]}'), *((a, b, f'{單} {c}') for a, b, c in 項[1:])])
    for m in _名字們.finditer(句):
        if not any((a < m.end() and m.start() < b for x in 名串 for a, b, _ in x)):
            名串.append(_切串(m[0], m.start()))
    if not 名串:
        詞, 修 = ({d['號']: d for d in 語.取欄(行們, '詞') if d['位'].isdigit()}, 語.取欄(行們, '修'))
        有數 = {d['跟'] for d in 語.取欄(行們, '數')}
        for d in 語.取欄(行們, '並列'):
            號們 = sorted((h for h in d['號們'].split('、') if h in 詞), key=lambda h: int(詞[h]['位']))
            if len(號們) < 2 or {*號們} & 有數 or len({詞[h]['位'] for h in 號們}) < len(號們):
                continue
            串 = []
            for h in 號們:
                起 = min([int(詞[h]['位']), *(int(m['位']) for m in 修 if m['號'] == h and m['位'].isdigit())])
                while (m := _前面的字.search(句[:起])):
                    起 = m.start()
                串.append((起, int(詞[h]['位']) + len(詞[h]['原字']), 句[起:int(詞[h]['位']) + len(詞[h]['原字'])]))
            名串.append(串)
    if not 名串 and (m := _句尾那幾個.search(句)):
        名串 = [_切串(m[0], m.start())]
    頭位 = min((int(d['位']) for d in 語.取欄(行們, '詞') if d['位'].isdigit()), default=0)
    頭們 = [d for d in 語.取欄(行們, '詞') if d['位'] == str(頭位)]
    寫幾 = 句[:頭位].lower().removeprefix('the ').strip()
    if not 名串 and 寫幾 and (len(頭們) in (1, 幾)) and (str(數詞.整數詞().get(寫幾, 寫幾)) == str(幾)):
        單, 迄 = (詞形.幹(頭們[0]['原字']) or 頭們[0]['原字'], 頭位 + len(re.match('\\w*', 句[頭位:])[0]))
        序 = [w for w, n in sorted(數詞.第幾.items(), key=lambda x: x[1]) if w.isalpha()][:幾]
        名串 = [[(0, 迄, f'The {w} {單}') for w in 序]]
    if len(名串) != 1 or len(名串[0]) != 幾:
        return []
    全串 = sorted([*數串, *名串], key=lambda x: x[0][0])
    if any((甲[-1][1] > 乙[0][0] for 甲, 乙 in zip(全串, 全串[1:]))):
        return []
    串外 = ''.join((句[a:b] for a, b in zip([0, *(x[-1][1] for x in 全串)], [*(x[0][0] for x in 全串), len(句)])))
    if re.search('\\d|\\b(?:total|altogether|combined|together)\\b', 串外) or (名串[0][0][0] > 0 and re.search(',? and ', 串外)):
        return []
    頭 = (名串[0][0][0], 名串[0][-1][1])
    動們 = [d for d in 語.取欄(行們, '動') if d['位'].isdigit() and int(d['位']) >= 頭[1]]
    後們 = _後面變一個(句, 頭[1], -1, min(動們, key=lambda d: int(d['位']))) if 頭[0] == 0 and 動們 else []
    出 = []
    for i in range(幾):
        換們 = [(x[0][0], x[-1][1], x[i][2][0].upper() + x[i][2][1:] if x[0][0] == 0 else x[i][2]) for x in 全串]
        出.append(_換(句, 換們 + 後們))
    return 出

def 配(句: str, 別處: str) -> list:
    import 基本
    依序 = bool(_照順序.search(句))
    句 = _照順序.sub(lambda m: '' if 句[m.end():m.end() + 1] in '.?' else m[0][-1:] if m[0][-1:] == ',' else '', 句)
    if 依序 and (明 := _寫明分別(句)):
        return 明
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

def 都一樣(句: str) -> list:
    if ' and ' not in 句 or 句.rstrip().endswith('?') or re.search('\\b(?:together|altogether|in total|in all|combined|total|between|than|as|other|apart)\\b', 句):
        return []
    import 基本
    行們 = 基本.讀(句)
    動們, 角 = ([d for d in 語.取欄(行們, '動') if d['位'].isdigit()], 語.取欄(行們, '角'))
    if len(動們) != 1 or len({d['位'] for d in 語.取欄(行們, '數') if d['值'][:1].isdigit() and d['怎麼跟'] != '編號' and (d['原字'].lower() not in ('a', 'an'))}) != 1:
        return []
    動 = 動們[0]
    主 = {r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] == '主'}
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位'].isdigit()}
    量樣 = any((r['號'] == 動['號'] and r['角色'] == '量' for r in 角))
    各 = [d for d in 語.取欄(行們, '字') if d['位'].isdigit() and ('each' == d['原字'].lower() or 用處(d['原字']) & {'全部'})]
    各 += [{'原字': d['原字'], '位': d['位']} for d in 語.取欄(行們, '用處') if d['哪種'] == '全部' and d['位'].isdigit() and (not any((x['位'] == d['位'] for x in 各)))]
    說各 = [d for d in 各 if d['原字'].lower() in ('both', 'each')]
    if len(各) > 1 or not (說各 or 量樣):
        return []
    前 = 5 if 句.startswith('Both ') else 0
    if (名 := _名字們.match(句, 前)) and (位們 := [int(d['位']) for d in (*說各, 動) if int(d['位']) >= 名.end()]) and (min(位們) == 名.end() + 1):
        串 = _切串(名[0], 名.start())
    else:
        if len(主) < 2 or not 主 <= {*詞} or 1 < len({詞[h]['位'] for h in 主}) < len(主) or (max((int(詞[h]['位']) for h in 主)) > int(動['位'])) or (詞[max(主, key=lambda h: int(詞[h]['位']))]['單複'] == '多' and (not (len(主) == 2 and len({詞[h]['位'] for h in 主}) == 1 and any((d['原字'].lower() == 'both' for d in 說各))))):
            return []
        編 = {d['跟']: d for d in 語.取欄(行們, '數') if d['怎麼跟'] == '編號' and d['位'].isdigit()}
        修, 串 = (語.取欄(行們, '修'), [])
        for h in sorted(主, key=lambda h: int(詞[h]['位'])):
            起 = min([int(詞[h]['位']), *(int(m['位']) for m in 修 if m['號'] == h and m['位'].isdigit())])
            while (m := _前面的字.search(句[:起])):
                起 = m.start()
            迄 = int(編[h]['位']) + len(編[h]['原字']) if h in 編 else int(詞[h]['位']) + len(詞[h]['原字'])
            串.append((起, 迄, 句[起:迄]))
        if len({詞[h]['位'] for h in 主}) == 1:
            名們 = {h: [m['修'] for m in 修 if m['號'] == h] for h in 主}
            if any((len(x) != 1 for x in 名們.values())):
                return []
            頭, 尾 = (min((a for a, _, _ in 串)), 串[0][1] + len(re.match('\\w*', 句[串[0][1]:])[0]))
            串 = [(頭, 尾, f"The {名們[h][0]} {詞形.幹(詞[h]['原字']) or 詞[h]['原字']}") for h in sorted(主, key=lambda h: 句.find(名們[h][0]))]
    頭 = 串[0][0]
    if 句[:頭].strip().lower() not in ('', 'both') or re.sub('(?:,| and)+', '', ''.join((句[a[1]:b[0]] for a, b in zip(串, 串[1:])))).strip():
        return []
    from 補成整句 import 單數主詞的動詞
    拿 = [(int(d['位']) - 1, int(d['位']) + len(d['原字']), '') for d in 各 if int(d['位']) > 串[-1][1]]
    起 = int(動['位'])
    新動 = 單數主詞的動詞(動['原字']) or 動['原字']
    return [_換(句, [(0, 串[-1][1], 名[0].upper() + 名[1:]), (起, 起 + len(動['原字']), 新動), *拿]) for _, _, 名 in 串]

def _合買一個(句: str, 問: str) -> bool:
    from 基本.查 import 動作是
    m = re.search('\\b([a-z]+) (?:\\$ ?\\d[\\d.]*|\\d[\\d.]* dollars)(?: each)? (?:for|toward) an? (?:[a-z]+ )?([a-z]+)\\.?$', 句)
    return bool(m) and 詞形.動詞原形(m[1]) in 動作是('付錢') and bool(re.search(f'\\bthe (?:[a-z]+ )?{m[2]}\\b', 問))

def _一個的價(句: str, 別句: str) -> bool:
    m = re.search('\\b([a-z]+s)(?: from (?:the|a) [a-z ]+?)? (?:for|at) (?:\\$ ?\\d[\\d.]*|\\d[\\d.]* (?:dollars|cents)) (?:each|apiece)\\b', 句)
    return bool(m) and re.search(f'\\b\\d+ (?:[a-z]+ )?{m[1]}\\b', 別句) is not None

def 各寫一句(題: str) -> str:
    if not re.search(' and [^.?!]*\\b(?:both|each|are|were)\\b|\\bBoth ', 題):
        return 題
    import 題文正規
    句們 = 題文正規.切句(題)
    if any((_合買一個(x, 句們[-1]) for x in 句們[:-1])):
        句們 = [re.sub('\\beach ([a-z]+ (?:\\$ ?\\d[\\d.]*|\\d[\\d.]* dollars))(?= (?:for|toward) )', '\\1 each', x) if _合買一個(x, 句們[-1]) else x for x in 句們[:-1]] + 句們[-1:]
        題 = ' '.join(句們)
    出 = [y for x in 句們[:-1] for y in not _合買一個(x, 句們[-1]) and (not _一個的價(x, ' '.join((y for y in 句們 if y != x)))) and 都一樣(x) or [x]] + 句們[-1:]
    return ' '.join(出) if len(出) > len(句們) else 題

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
    return 第幾個補名字(' '.join(出)) if 換了 else 題

def 第幾個補名字(題: str) -> str:
    import 數詞
    序 = '|'.join(數詞.第幾)
    名 = {m[1] for m in re.finditer(f'\\bThe (?:{序}) ([a-z]+) [a-z]+ \\$?\\d', 題)}
    return re.sub(f'\\b(the (?:{序}))(?=[.,?]|,? and\\b)', f'\\1 {next(iter(名))}', 題) if len(名) == 1 else 題

def _能當名字(字: str) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(字, 'n'))

def 編號同一個(題: str) -> str:
    編 = re.findall("\\b([A-Za-z][a-z]+) ([A-Z])\\b(?!['.]\\w)", 題)
    有大 = {w for w, _ in 編 if w[0].isupper()}
    幾個 = {w.lower(): {字 for v, 字 in 編 if v.lower() == w.lower()} for w, _ in 編}

    def 改(m):
        名 = m[1][0].upper() + m[1][1:]
        if not _能當名字(m[1]):
            return m[0]
        return f'{名} {m[2]}' if 名 in 有大 or len(幾個.get(m[1], ())) > 1 else m[0]
    return re.sub("\\b([a-z]+) ([A-Z])\\b(?!['.]\\w)", 改, 題)
