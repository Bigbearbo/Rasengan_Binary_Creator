# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from 概念 import 價錢
_粗 = re.compile('\\$ ?\\d|\\b\\d+(?:\\.\\d+)? (?:dollars?|cents?)\\b|\\bdollars?\\b')
_問錢 = re.compile('(?i)\\bhow much\\b|\\bhow many (?:dollar|cent)s\\b|\\bwhat\\b[^?]*\\b(?:total|cost|income|earnings|revenue|price|bill)\\b')
_共 = re.compile('(?i)\\b(?:earn|earned|earns|make|made|makes|pay|paid|pays|cost|costs|take in|took in|bring in|get|gets|got|receive|received|collect|collected|charge|charged|owe|owes|spend|spent|total|bill|income|earnings|revenue|come to)\\b')
_不是 = re.compile('(?i)\\b(?:how much change|change (?:does|did|do|will|should|is|back)|gets? back|left|remain\\w*|profit|save[ds]?|discount|tip|tax|off|free|half|twice|double|average|if (?:he|she|it|they) had|instead|budget|dollars? change|another|both(?! (?:of the )?(?:days|weeks))|share[sd]?|splits?|wants?|but|has \\$|have \\$|had \\$)\\b|%')
_幾天的 = re.compile('(?i)(?:\\b(?:of|in|during|over|for|at|on) )(?:the|an?|this|that) (?P<幾>\\d+)-day (?P<段>[a-z]+)\\b')
_一共說 = re.compile('(?i)\\b(?:in total|in all|altogether|a total of)\\b')
_付了 = re.compile('(?i)\\b(?:spent|paid|earned|made)\\b')
_每樣 = re.compile('(?i)\\b(?:each|every|per) (?!and\\b|or\\b)[a-z]+')
_加上 = re.compile('(?i)\\bplus\\b')
_價變了 = re.compile('(?i)\\b(?:more|less|cheaper|discounted|expensive|first|additional|extra|second)\\b')
_各有 = re.compile('(?i)^\\d+ (?:[a-z]+ ){1,3}each (?!of\\b)')
_一個的寫法 = ('a', 'an', 'each', 'every')
_一組一組 = re.compile('(?i)^each (?:of )?(?:the )?(?:\\d+ )?[a-z]+ (?:needs?|gets?|has|have|requires?|will)\\b')

def _是期(原: str) -> bool:
    import 單位換算
    return bool((u := 單位換算.單位(原))) and u.dim.endswith('時間')

def _讀(句: str) -> dict:
    import 先算再問 as 先
    import 基本
    import 螺旋語 as 語
    行們 = 基本.讀(句)
    詞們 = list({(x['號'], x['位']): x for x in 語.取欄(行們, '詞')}.values())
    數, 修, 每, 主, 內, 錢每 = ({}, {}, set(), set(), {}, {})
    for x in 語.取欄(行們, '數'):
        if x['跟'] not in 數 or x['原字'].lower() not in _一個的寫法:
            數[x['跟']] = (F(x['值']) if re.fullmatch('[\\d./]+', x['值']) else None, x['原字'].lower())
    for x in 語.取欄(行們, '修'):
        修.setdefault(x['號'], []).append((int(x['位'] or -1), x['修'].lower()))
    for x in 語.取欄(行們, '角'):
        if x['角色'] == '每':
            每.add(x['誰'])
            if x['號'].startswith('錢'):
                錢每[x['誰']] = x['號']
        elif x['角色'] == '內':
            內[x['號']] = x['誰']
        elif x['角色'] == '主':
            主.add(x['誰'])
    受, 日 = ({x['誰'] for x in 語.取欄(行們, '角') if x['角色'] in ('受', '價')}, {x['原形'].lower() for x in 詞們 if x['型別'] == '時間' and (not _是期(x['原形'].lower()))})
    出 = {'日': 日, '錢': [], '物': [], '時': [], '每': set(), '人': {x['原形'].lower() for x in 詞們 if x['型別'] == '人'}, '動': {x['原形'].lower() for x in 語.取欄(行們, '動')}, '數有幾個': len(先.數們(句)), '旁': 0}
    原們, 位們 = ({x['號']: x['原形'].lower() for x in 詞們}, {x['號']: int(x['位'] or -1) for x in 詞們})
    有錢, 裝 = (any((x['型別'] == '錢' for x in 詞們)), set(內.values()))
    for x in 詞們:
        號, 種, 原, 位 = (x['號'], x['型別'], x['原形'].lower(), int(x['位'] or -1))
        n, 寫 = 數.get(號, (None, ''))
        if 種 == '錢' and 原 in ('dollar', 'cent'):
            if n is not None:
                出['錢'].append((位, n / (100 if 原 == 'cent' else 1), 原 == 'cent'))
        elif 種 == '時間' and (_是期(原) or 寫 in ('each', 'every')):
            原 = 'day' if 原 in ('workday', 'weekday') else 原
            出['時'].append((位, 原, n, 寫))
            if 號 in 每 or n == 1 or 寫 in _一個的寫法:
                出['每'].add(原)
        elif 號 in 裝 or 號 in 錢每:
            continue
        elif 種 not in ('人', '地方') or (寫 in _一個的寫法 and 號 not in 主 and 有錢 or (n is not None and 寫 not in _一個的寫法)):
            裡 = 內.get(號)
            名 = ' '.join([w for _, w in sorted(修.get(裡 or 號, []))] + [原們.get(裡, 原)]) + (f'@{原}' if 裡 else '')
            if n in (None, 1) and 號 not in 受 and (號 not in 主) and (not 有錢) and (種 == '時間' or 寫 in _一個的寫法 or 寫 in ('1', 'one')) or (n is None and 種 == '時間' and (not 有錢)):
                出['旁'] += 寫 in ('1', 'one')
                continue
            出['物'].append((位, 名, F(1) if n is None and 寫 in _一個的寫法 else n, 寫 in _一個的寫法, 號 in 主))
    if len(出['錢']) > sum((not x[4] for x in 出['物'])):
        出['物'] += [(int(x['位']), x['原字'].lower(), None, False, False) for x in 語.取欄(行們, '動') if x['原字'].endswith('ing') and x['位'].isdigit() and 句[:int(x['位'])].endswith('for ')]
    for 單位, 錢號 in 錢每.items():
        前 = [i for i, x in enumerate(出['物']) if x[0] < 位們.get(錢號, -1)]
        if 前 and '@' not in 出['物'][前[-1]][1] and (單位 in 原們):
            a, b, _, _, e = 出['物'][前[-1]]
            出['物'][前[-1]] = (a, f'{b}@{原們[單位]}', F(1), True, e)
    出['主人'] = {x['原形'].lower() for x in 詞們 if x['型別'] == '人' and x['號'] in 主}
    return 出

def _價目(讀: dict, 句: str) -> dict:
    錢, 物 = (sorted(讀['錢']), sorted(讀['物'], key=lambda x: x[0]))
    if 讀['動'] & {'charge', 'sell', 'get', 'ask', 'offer', 'have'}:
        店 = max((x[0] for x in 物 if x[4]), default=-1)
        物 = [x for x in 物 if not x[4] and (x[0] > 店 or x[2] is not None)]
    if not 錢 or len(錢) != len(物) or 讀['時'] or any((x[2] is not None and x[2] != 1 for x in 物)):
        return {}
    甲 = all(((錢[i][0] < 物[i][0]) == (錢[0][0] < 物[0][0]) for i in range(len(錢))))
    if not 甲 or len({x[1] for x in 物}) != len(物):
        return {}
    交錯 = all((max(錢[i][0], 物[i][0]) < min(錢[i + 1][0], 物[i + 1][0]) for i in range(len(錢) - 1)))
    先後 = 物[-1][0] < 錢[0][0] or 錢[-1][0] < 物[0][0]
    return {x[1]: y[1] for x, y in zip(物, 錢)} if 交錯 or 先後 else {}

def _同名(甲: str, 乙: str) -> bool:
    return 甲.split() == 乙.split()

def _找(名: str, 價: dict) -> str:
    中 = [k for k in 價 if _同名(k, 名)]
    if 中:
        return 中[0]
    if '@' in 名 or any(('@' in k for k in 價)):
        return ''
    頭, 樣 = (名.split()[-1], set(名.split()[:-1]))
    中 = [k for k in 價 if set(k.split()) and 樣 and (樣 <= set(k.split()[:-1])) and (頭 in ('one', 'kind', 'type'))]
    中 = 中 or ([k for k in 價 if k.split()[-1] == 頭 and (not 樣 or not k.split()[:-1])] if sum((k.split()[-1] == 頭 for k in 價)) == 1 else [])
    return 中[0] if len(中) == 1 else ''
_數字詞 = re.compile('(?i)\\b(?:some|several|a few|many|a number of) (?:[a-z]+ )?([a-z]+s)\\b')

def _週期問(問: str, 讀: dict):
    if (m := re.search('(?i)\\b(\\d+)-(day|week|month) [a-z]+', 問)):
        return (m[2].lower(), F(m[1]))
    for 位, 原, n, _ in 讀['時']:
        前 = 問[max(0, 位 - 14):位].lower()
        if n not in (None, 1):
            return (原, n)
        if 原 in 讀['每'] or re.search('\\b(?:per|each|every|an?|one|1|whole|entire|that|the)\\s+$', 前) or 原 + 'ly' in 問.lower():
            return (原, F(1))
    if (m := re.search('(?i)\\b(daily|weekly|monthly|yearly)\\b', 問)):
        return ({'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year'}[m[1].lower()], F(1))
    return None

def _拆(題: str) -> tuple:
    import 題文正規
    from 比例的說法 import _寫成數字
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(re.sub('; ', '. ', re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題))) if x.strip()]
    if 句們 and (m := re.match('(?i)^(?:if|when) (.+), ((?:how|what)\\b.+\\?)$', 句們[-1])):
        句們[-1:] = [m[1][:1].upper() + m[1][1:] + '.', m[2][:1].upper() + m[2][1:]]
    return (句們[:-1], 句們[-1] if 句們 else '')
_開幾天 = re.compile('(?i)\\b(?:works?|opens?|is open|are open|operates?|runs?)(?: for| only)? (\\d+) days (?:a|per|each|every) (week|month|year)\\b')

def _一句次數(句: str, 讀: dict, 次: dict) -> tuple:
    用, 每, 開 = (0, None, None)
    if (m := _開幾天.search(句)):
        開, 用 = ((F(m[1]), m[2].lower()), 1)
    if _各有.match(句) and len(讀['物']) > 1 and (not 讀['時']):
        人, *各 = sorted(讀['物'])
        if any((x[2] is None or x[1] in 次 for x in [人, *各])):
            return None
        次.update({x[1]: x[2] * 人[2] for x in 各})
        return (讀['數有幾個'], None, None)
    用 += 讀['旁']
    for _, 名, n, 單, 主 in 讀['物']:
        if n is None or (單 and 主):
            continue
        if 名 in 次:
            return None
        次[名] = n
        用 += not 單
    for 位, 原, n, 寫 in 讀['時']:
        if 開 and _開幾天.search(句).start() <= 位 <= _開幾天.search(句).end():
            continue
        if n not in (None, 1):
            return None
        if 原 in 讀['每']:
            if 每 and 每 != 原:
                return None
            每 = 原
        用 += n == 1 and 寫 not in _一個的寫法
    return (用, 每, 開)

def 先算(題: str, 問一題) -> str:
    import 先算再問 as 先
    from 事實種類 import 分不清
    if len(_粗.findall(題)) < 2 or (not _問錢.search(題) and 'how many' not in 題.lower()) or _不是.search(題):
        return ''
    前們, 問 = _拆(題)
    筆們, 全程 = ([], None)
    賣的, 買的 = (set(), _讀(問)['人'] if 問 else set())
    if not 1 <= len(前們) <= 6 or not 問.endswith('?'):
        return ''
    價, 次, 每, 開, 缺, 總 = ({}, {}, None, None, [], None)
    for 句 in 前們:
        if (m := _幾天的.search(句)):
            句 = f"{句[:m.start()].rstrip()} {句[m.end():].lstrip(' ,')}".strip()
            if m['段'].lower() == 'week':
                開 = (F(m['幾']), 'week')
            else:
                全程 = (F(m['幾']), m['段'].lower())
        讀, 用, 這 = (_讀(句), 0, {})
        if 讀['錢'] and len(讀['錢']) == 1 and (_一共說.search(句) or (len(價) > 1 and _付了.search(句))):
            if 總 is not None:
                return ''
            總, 用 = (讀['錢'][0][1], 1)
        elif 讀['錢']:
            每樣 = len(_每樣.findall(句))
            if _加上.search(句) or 0 < 每樣 < len(讀['錢']):
                return ''
            們 = _價目(讀, 句)
            if not 們 or set(們) & set(價) or 讀['數有幾個'] != len(們):
                return ''
            價.update(們)
            賣的 |= 讀['人']
            if any((價錢.向(v) for v in 讀['動'])):
                return ''
            if _價變了.search(句):
                return ''
            continue
        if _一組一組.match(句):
            return ''
        買的 |= 讀['人']
        if (中 := _一句次數(句, 讀, 這)) is None:
            return ''
        if 中[0] + 用 != 讀['數有幾個'] or (中[1] and 每 and (中[1] != 每)) or (中[2] and 開):
            return ''
        每, 開 = (中[1] or 每, 中[2] or 開)
        if any((x[2] is None and (not x[4]) and _找(x[1], 價) and (not _數字詞.search(句)) for x in 讀['物'])):
            return ''
        缺 += [m[1] for m in _數字詞.finditer(句)]
        筆們.append((讀['日'], 這))
    if len(價) < 2 or len({x for x in 買的 - 賣的 if not _找(x, 價)}) > 1:
        return ''
    問讀 = _讀(問)
    if (問日 := {x for x in 問讀['日'] if any((x in 日 for 日, _ in 筆們))}):
        筆們 = [x for x in 筆們 if x[0] & 問日]
    for 日, 這 in 筆們:
        for k, v in 這.items():
            if k in 次 and (not 日):
                return ''
            次[k] = 次.get(k, 0) + v
    if (m := _開幾天.search(問)):
        開, 問, 問讀 = ((F(m[1]), m[2].lower()), 問[:m.start()], _讀(re.sub('(?i)[ ,]+(?:if|when) (?:he|she|it|they|the [a-z]+)$', '', 問[:m.start()].rstrip()) + '?'))
    問裡說幾個 = not 次
    if not 次 and re.search('(?i)\\bcosts?\\b', 問) and (not re.search('(?i)\\bwith \\d', 問)):
        if (中 := _一句次數(問, 問讀, 次)) is None or 中[0] != 問讀['數有幾個']:
            次.clear()
        else:
            問讀 = {**問讀, '數有幾個': 0, '物': []}
    import 詞形
    問字 = [詞形.幹(w) or w for w in re.findall('[a-z]+', 問.lower())]
    點 = [k for k in 價 if all((w in 問字 for w in k.replace('@', ' ').split()))]
    點.sort(key=lambda k: 問字.index(k.replace('@', ' ').split()[0]))
    點 = 點 or [k for x in sorted(問讀['物']) if (k := _找(x[1], 價))]
    差 = re.match('(?i)^how (?:much|many(?: dollars)?) (more|less)\\b', 問)
    要 = _週期問(問, 問讀) or (全程 and re.search(f'(?i)\\b(?:{全程[1]}|entire|whole|in all|total)\\b', 問) and ('day', 全程[0]) or None)
    if not 每 and 要 and (要[0] == 'day') and (要[1] > 1) and (要[1] == len(set().union(*(日 for 日, _ in 筆們)))):
        要, 問讀 = (None, {**問讀, '數有幾個': 0})
    if 全程 and 要 != ('day', 全程[0]):
        return ''
    if 問讀['數有幾個'] != (1 if 要 and 要[1] != 1 and (not 全程) else 0) + bool(re.search('\\b1 (?:day|week|month|year)\\b', 問)):
        return ''
    配 = {}
    for 名, n in 次.items():
        if not (k := _找(名, 價)):
            if 差 or 總 is not None or (not any((_找(x, 價) for x in 次))):
                return ''
            if '@' in 名 or any(('@' in x for x in 價)):
                return ''
            raise 分不清(f'題目沒說 {名} 多少錢')
        if k in 配:
            return ''
        if n:
            配[k] = n
    if any((v.denominator != 1 for v in 配.values())) or len(配) > 10:
        return ''
    錢 = lambda 們: 先.答(問一題, 先.買(tuple(((str(int(n)), 先.寫(價[k])) for k, n in 們.items()))))
    if 差 and len(點) == 1 and (len(配) == 2) and (點[0] in 配) and re.search('(?i)\\b(?:from|on|for)\\b', 問):
        點, 問 = (點 + [k for k in 配 if k != 點[0]], 問.rstrip('?') + ' than for the other?')
    if 差:
        點 = 點 or [k for k in 價 if re.search(f"(?i)\\b{re.escape(k.partition('@')[0])}s?\\b", 問)]
        if len(點) == 1 and len(價) == 2 and re.search('(?i)\\bcosts?\\b', 問) and (not re.search('(?i)\\bthan\\b', 問)):
            點 += [k for k in 價 if k not in 點]
        賺 = not re.search('(?i)\\bcosts?\\b', 問) or (問裡說幾個 and all((k in 配 for k in 點)))
        if len(點) != 2 or 點[0] == 點[1] or 要 or (賺 and (not all((k in 配 for k in 點)))):
            return ''
        甲, 乙 = (錢({k: 配[k]}) if 賺 else 價[k] for k in 點)
        if not 甲 or not 乙 or 甲 == 乙 or ((甲 > 乙) != (差[1].lower() == 'more')):
            return ''
        return f'Tom has {先.寫(max(甲, 乙))} dollars. Tom spends {先.寫(min(甲, 乙))} dollars. How many dollars does Tom have left?'
    少 = [k for w in 缺 if (k := _找(__import__('詞形').幹(w.lower()) or w.lower(), 價)) and k not in 配]
    if 總 is not None:
        if len(少) != 1 or 每 or (not re.match(f'(?i)^how many (?:[a-z]+ )*{re.escape(少[0].split()[-1])}s?\\b', 問)):
            return ''
        已 = 錢(配) if 配 else F(0)
        餘 = 先.答(問一題, f'Tom has {先.寫(總)} dollars. Tom spends {先.寫(已)} dollars. How many dollars does Tom have left?') if 已 else 總
        return f'Tom spends {先.寫(餘)} dollars on pens. Each pen costs {先.寫(價[少[0]])} dollars. How many pens does Tom buy?' if 餘 and (餘 / 價[少[0]]).denominator == 1 else ''
    if 問讀['物'] and re.search('(?i)\\bcosts?\\b', 問) and (not 差):
        return ''
    if not 配 or not _問錢.search(問) or (not _共.search(問)) or 問讀['錢']:
        return ''
    if 點:
        配 = {k: v for k, v in 配.items() if k in 點}
        少 = [k for k in 少 if k in 點]
    if 少:
        raise 分不清(f'題目沒說 {少[0]} 有幾個')
    if not 配 or (一 := 錢(配)) is None:
        return ''
    答 = _換期(一, 每, 開, 要, 先.寫)
    if 答 and re.search('(?i)\\bhow many cents\\b', 問):
        return re.sub('Tom (has|earns) ([\\d.]+) dollars', lambda m: f'Tom {m[1]} {先.寫(F(m[2]) * 100)} cents', 答).replace('dollars', 'cents')
    return 答

def _換期(一, 每: str, 開, 要, 寫) -> str:
    if not 每 or not 要 or 要 == (每, 1):
        if 要 and (not 每) and (要[1] != 1):
            return ''
        return f'Tom has {寫(一)} dollars. How many dollars does Tom have?'
    哪, 幾 = 要
    if 開 and 每 == 'day' and (哪 != 'day'):
        return f'Tom earns {寫(一)} dollars each day. How many dollars does Tom earn in {寫(開[0] * 幾)} days?' if 哪 == 開[1] else ''
    問尾 = f'per {哪}' if 幾 == 1 else f'in {寫(幾)} {哪}s'
    return f'Tom earns {寫(一)} dollars per {每}. How many dollars does Tom earn {問尾}?'
讀 = _讀
找 = _找
拆 = _拆
問錢 = _問錢
一個的寫法 = _一個的寫法
週期問 = _週期問
粗 = _粗
每樣 = _每樣
換期 = _換期
價目 = _價目
if __name__ == '__main__':
    import sys
    import 描述入口
    for x in sys.argv[1:]:
        print(先算(x, 描述入口.解) or '（不換）')
