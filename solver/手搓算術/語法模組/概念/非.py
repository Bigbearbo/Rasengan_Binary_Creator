# -*- coding: utf-8 -*-
import re
from fractions import Fraction
import 移轉字
import 螺旋語 as 語
import 詞形
from 事實種類 import 分不清, 題目沒說
from 基本.查 import 動作類
from 常識.兩半 import 另一半
_不算動作 = {'have', 'be', 'need', 'want', 'know', 'like', 'do', 'will', 'can', 'go', 'leave', 'remain', 'stay', 'fail'}
_只是連著 = {'be', 'go', 'leave', 'remain', 'stay'}
_可有可無 = {'yet', 'still', 'away', 'all', 'already', 'ever', 'out', 'off', 'up', 'down'}
_不影響 = {'主', '受', '變成', '剩', '樣'}

class _句:

    def __init__(self, 文: str):
        import 基本
        self.文, 行 = (文, 基本.讀(文))
        取 = lambda 種: [d for d in 語.取欄(行, 種) if d.get('位', '0').isdigit()]
        self.詞 = {d['號']: d for d in 取('詞')}
        self.代 = {d['號']: d for d in 取('代')}
        self.數, self.修, self.用 = (取('數'), 取('修'), 取('用處'))
        動 = list({d['位']: d for d in reversed(取('動'))}.values())[::-1]
        同 = {d['號']: next((x['號'] for x in 動 if x['位'] == d['位'])) for d in 取('動')}
        self.角 = [{**d, '號': 同.get(d['號'], d['號'])} for d in 語.取欄(行, '角')]
        字 = {d['號']: d['原字'] for d in 取('字')}
        self.事 = []
        for d in 動:
            沒 = d['情形'] == '沒做'
            if (原 := _去un(d['原字'])):
                self.事.append((原, True, d))
            elif d['原形'] in _只是連著:
                後 = [字.get(x['誰'], '') for x in self.角 if x['號'] == d['號'] and x['角色'] == '樣'] + [x['修'] for x in self.修 if x['號'] == d['號']]
                事 = next(((原, True) for w in 後 if (原 := _去un(w))), None) or next(((還[0], 沒) for w in 後 if d['原形'] == 'be' and (還 := 詞形.動詞還原(w.lower())) and (還[1] in ('分', '過')) and (w.lower() != 還[0])), None)
                self.事 += [(*事, d)] if 事 else [] if len(動) > 1 and d is not 動[-1] else [(d['原形'], 沒, d)]
            elif d['原形'] != 'fail' or d is 動[-1]:
                self.事.append((d['原形'], 沒, d))

    def 名(self, 號: str) -> str:
        return self.詞[號]['原形'].lower() if 號 in self.詞 else ''

    def 誰(self, 動: str, 角: tuple) -> list:
        return [d['誰'] for d in self.角 if d['號'] == 動 and d['角色'] in 角]

    def 樣子(self, 號: str) -> frozenset:
        return frozenset((d['修'].lower() for d in self.修 if d['號'] == 號 and (not _去un(d['修']))))

def _去un(字: str) -> str:
    字 = 字.lower()
    還 = 詞形.動詞還原(字[2:]) if 字.startswith('un') and len(字) > 5 else None
    return 還[0] if 還 and 還[1] in ('過', '分', '原') and (還[0] not in _不算動作) else ''

def _問什麼(句: _句) -> tuple:
    問們 = [d for d in 句.數 if d['值'] == 'x']
    if len(問們) != 1 or len(句.事) != 1:
        return ()
    物, (原, 沒, 動) = (問們[0]['跟'], 句.事[0])
    if (去 := next((去 for d in 句.修 if d['號'] == 物 and (去 := _去un(d['修']))), '')):
        return (去, True, 物, '')
    if 原 in _不算動作 or 物 not in 句.誰(動['號'], ('受', '主')) or [d for d in 句.角 if d['號'] == 動['號'] and d['角色'] not in _不影響]:
        return ()
    if [d for d in 句.修 if d['號'] == 動['號'] and d['修'].lower() not in _可有可無 and (not _去un(d['修']))]:
        return ()
    主 = [h for h in 句.誰(動['號'], ('主',)) if h not in (物, '空')]
    return (原, 沒, 物, 主[0] if 主 else '')

def _換字(文: str, 換們: list) -> str:
    for 起, 舊, 新 in sorted(換們, reverse=True):
        文 = 文[:起] + 新 + 文[起 + len(舊):]
    return 文

def _其中的群(數: list) -> dict | None:
    中 = [d for d in 數 if d['怎麼跟'] == '其中']
    群 = [d for d in 數 if d['怎麼跟'] == '幾個']
    return 群[0] if len(中) == len(群) == 1 and len(數) == 2 and (中[0]['跟'] == 群[0]['跟']) and (int(中[0]['位']) < int(群[0]['位'])) else None

def _裝著的(句們: list, 物名: str) -> set:
    return {句.名(h) for 句 in 句們 for d in 句.數 if 句.名(d['跟']) == 物名 for x in 句.事 if x[0] in ('have', 'hold', 'contain') and d['跟'] in 句.誰(x[2]['號'], ('受',)) for h in 句.誰(x[2]['號'], ('主',)) if 句.詞.get(h, {}).get('型別') != '人'} - {''}

def _做了幾個(句: _句, 動: dict, 物名: str) -> tuple:
    for 角 in ('受', '主'):
        物們 = [h for h in 句.誰(動['號'], (角,)) if 句.名(h) == 物名 or (物名 == 'dollar' and 句.詞.get(h, {}).get('型別') == '錢') or (h in 句.代 and 角 == '受')]
        if (數 := [d for d in 句.數 if d['跟'] in 物們]):
            群們 = [群 for h in 物們 if (群 := _其中的群([d for d in 數 if d['跟'] == h]))]
            return ([d for d in 數 if not any((d is 群 for 群 in 群們))], 角 == '主')
    return ([], False)

def _用掉(句: _句, 動: dict, 數: list, 物複: str, 主人: str, 新物: str) -> str:
    自己的 = [d for d in 句.角 if d['號'] == 動['號']]
    頭 = f'{主人} used' if 主人 else ''
    界 = min([int(x[2]['位']) for x in 句.事 if int(x[2]['位']) > int(動['位'])], default=len(句.文))
    用 = [u for u in 句.用 if int(u['位']) < 界]
    if not any((d['角色'] in ('每', '比') for d in 自己的)) and (not any((d['怎麼跟'] == '倍' for d in 數))) and (not any((u['哪種'] in ('其餘', '比多少', '每一個') for u in 用))):
        們 = [f"{d['原字'].strip('$')} {('of the ' if d['怎麼跟'] == '其中' else '')}{新物}" for d in 數]
        return ' '.join((f'{頭} {x}.' if 頭 else f'{x[:1].upper()}{x[1:]} were used.' for x in 們))
    位 = int(動['位'])
    if not 頭 or 動['情形'] == '沒做' or (not 句.誰(動['號'], ('受',))) or any((int(d['位']) < 位 for d in [*數, *用])):
        return ''
    尾 = next((d for d in 句.修 if d['號'] == 動['號'] and int(d['位']) == 位 + len(動['原字']) + 1 and (d['修'] in _可有可無)), None)
    起 = int(尾['位']) + len(尾['修']) if 尾 else 位 + len(動['原字'])
    換們 = [(int(d['位']) - 起, d['原字'], 'each') for d in 用 if d['原字'] == 'every']
    換們 += [(int(d['位']) - 起, d['原字'], f'the {物複}') for d in 句.代.values() if 界 > int(d['位']) > 位 and d['原字'].lower() in ('them', 'it')]
    後 = _換字(句.文[起:界], 換們).strip().removesuffix(' and').rstrip(',. ')
    return f'{頭} {後.replace(物複, 新物)}.'
_別的地方 = {'outside', 'inside', 'upstairs', 'downstairs', 'elsewhere', 'nearby'}

def _不同地方(整句: _句, 句: _句, 動: dict) -> bool:
    這裡 = {整句.名(d['誰']) for d in 整句.角 if d['誰'] in 整句.詞 and (d['角色'] == '處' or (d['角色'] == '主' and d['依據'] == '在那裡'))}
    那裡 = {句.名(h) for h in 句.誰(動['號'], ('處',)) if h in 句.詞} | {d['修'] for d in 句.修 if d['號'] == 動['號'] and d['修'] in _別的地方}
    return bool(這裡 and 那裡 and (not 這裡 & 那裡))

def _主人(句: _句, 動: dict | None) -> str:
    號 = next((h for h in 句.誰(動['號'], ('主',)) if h in 句.詞), '') if 動 else ''
    if 號 and any((u['哪種'] == '每一個' and int(u['位']) < int(句.詞[號]['位']) for u in 句.用)):
        return ''
    return '' if not 號 else 句.詞[號]['原字'] if 句.詞[號]['原字'][:1].isupper() else f"The {句.詞[號]['原字']}"

def 是失(原: str) -> bool:
    return (移轉字.動詞表().get(原) or ('', ''))[1] == '失'

def _說過的物(句們: list, 原: str) -> dict | None:
    return next((句.詞[h] for 句 in 句們 for 事 in 句.事 if 事[0] == 原 for h in 句.誰(事[2]['號'], ('受',)) if h in 句.詞 and (句.詞[h]['單複'] == '多' or 句.詞[h]['型別'] == '錢')), None)

def 沒帶的(題: str) -> str:
    做 = {'are': 'do', 'were': 'did', 'is': 'does', 'was': 'did'}
    return re.sub('(?<=[a-z] )(?<!not )(are|were|is|was) without(?= (?:(?:a|an|any) )?[a-z]+[?.](?: |$))', lambda m: f'{做[m[1]]} not have', 題)

def 照題(題: str) -> str:
    新 = _照題(題)
    if 新 != 題 or ', how ' not in 題:
        return 新
    import 描述搬到前面
    搬 = 描述搬到前面.照題(題)
    新 = _照題(搬)
    return 題 if 新 == 搬 else 新

def _那一種的剩(句們: list, 問句: _句, 原: str, 物: str) -> str:
    樣 = 問句.樣子(物) if 物 in 問句.詞 and 是失(原) else frozenset()
    做的 = [(句, x) for 句 in 句們 for x in 句.事 if x[0] == 原]
    if not 樣 or len(做的) != 1 or 做的[0][1][1]:
        return ''
    那句 = 做的[0][0]
    數 = [d for d in 那句.數 if d['跟'] in 那句.誰(做的[0][1][2]['號'], ('受',))]
    本樣 = lambda x: any((樣 & 另一半(w) for w in 詞形.動詞變化(x[0]).values() if isinstance(w, str)))
    別的少 = any((是失(x[0]) and (not 本樣(x)) for 句 in 句們 if 句 is not 那句 for x in 句.事))
    直說 = any((句.樣子(d['跟']) == 樣 for 句 in 句們 if 句 is not 那句 for d in 句.數))
    if len(數) != 1 or 數[0]['怎麼跟'] != '其中' or 那句.樣子(數[0]['跟']) != 樣 or 別的少 or 直說:
        return ''
    頭, 詞 = (min((int(d['位']) for d in 問句.修 if d['號'] == 物)), 問句.詞[物])
    return ' '.join([*(句.文 for 句 in 句們), f"How many {問句.文[頭:int(詞['位']) + len(詞['原字'])]} are left?"])

def _幾磅的剩(句們: list, 問句: _句, 原: str, 物: str) -> str:
    裡 = lambda 句, h: next((句.名(d['誰']) for d in 句.角 if d['號'] == h and d['角色'] == '內'), '')
    米 = 裡(問句, 物) if 問句.詞.get(物, {}).get('型別') == '度量' else ''
    做的 = [(句, x) for 句 in 句們 for x in 句.事 if x[0] == 原]
    整的 = [(句, d) for 句 in 句們 for d in 句.數 if d['怎麼跟'] == '幾個' and 句.名(d['跟']) == 問句.名(物) and (裡(句, d['跟']) == 米)]
    if not 米 or len(句們) != 2 or len(做的) != 1 or (len(整的) != 1) or (整的[0][0] is not 句們[0]) or (做的[0][0] is not 句們[1]) or 做的[0][1][1] or (len(句們[1].事) != 1):
        return ''
    數 = [d for d in 句們[1].數 if d['跟'] in 句們[1].誰(做的[0][1][2]['號'], ('受',)) and 句們[1].名(d['跟']) == 米 and (d['怎麼跟'] == '其中')]
    if len(數) != 1:
        return ''
    return f"{句們[0].文} Tom used {數[0]['原字']} of the {米}. How many {問句.詞[物]['原字']} of {米} are left?"

def _照題(題: str) -> str:
    if not any((w in 題 for w in (' not ', "n't ", ' un', ' fail'))) or not any((c.isdigit() for c in 題)):
        return 題
    import 題文正規
    *句們, 問 = 題文正規.切句(題)
    if not 句們 or not 問.lower().startswith('how m') or ' neither ' in 問:
        return 題
    問句 = _句(問)
    if not (讀 := _問什麼(問句)):
        return 題
    原, 沒, 物, 問誰 = 讀
    句們 = [_句(x) for x in 句們]
    物詞 = 問句.詞.get(物) or _說過的物(句們, 原)
    if not 物詞:
        return 題
    是錢 = 物詞['型別'] == '錢'
    if 沒 and (剩 := (_那一種的剩(句們, 問句, 原, 物) or _幾磅的剩(句們, 問句, 原, 物))):
        return 剩
    物名, 物複 = ('dollar', 'dollars') if 是錢 else (物詞['原形'].lower(), 物詞['原字'])
    if any((d['怎麼跟'] == '除了' for 句 in 句們 for d in 句.數)):
        return 題
    整, 做, 別, 誰們, 樣們, 群們 = ([], [], [], set(), set(), [])
    裝 = _裝著的(句們, 物名)
    對什麼 = {frozenset((問句.名(h) for h in 問句.誰(問句.事[0][2]['號'], ('受',)) if h != 物)) - {'', 物名}} if 物 in 問句.誰(問句.事[0][2]['號'], ('主',)) else set()
    for 句 in 句們:
        物數 = [d for d in 句.數 if 句.名(d['跟']) == 物名 or (是錢 and 句.詞.get(d['跟'], {}).get('型別') == '錢')]
        樣們 |= {句.樣子(d['跟']) for d in 物數}
        事們 = [x for x in 句.事 if x[0] == 原 and x[2]['情形'] in ('發生', '沒做')]
        其餘 = {u['號'] for u in 句.用 if u['哪種'] == '其餘'}
        if not 事們:
            if 其餘 and (not 物數):
                continue
            if 物數 and 整 and any((是失(x[0]) for x in 句.事)):
                return 題
            if any((詞形.動詞原形(w) == 原 for d in 物數 for w in 句.樣子(d['跟']))):
                return 題
            (整 if 物數 else 別).append((句, 物數))
            continue
        餘事 = [x for x in 句.事 if x not in 事們]
        他數 = [(x, d) for x in 餘事 for d in _做了幾個(句, x[2], 物名)[0]]
        認到 = [d for _, d in 他數]
        for _, 沒做, 動 in 事們:
            數, 是主詞 = _做了幾個(句, 動, 物名)
            整份 = [d for d in 句.數 if d['怎麼跟'] == '其中' and 句.名(d['跟']) in 裝 and (d['跟'] in 句.誰(動['號'], ('主',) if 是主詞 else ('受',)))]
            if 整份 and any((每['哪種'] in ('其餘', '每一個') for 每 in 句.用)):
                return 題
            數 = 整份 + 數
            認到 += 數
            if (群 := _其中的群([d for d in 句.數 if 數 and d['跟'] == 數[0]['跟']])):
                認到.append(群)
                群們.append((句, 群))
            if not 數 and 沒做 and any((d['值'] == 'any' for d in 句.數)):
                做.append((句, 動, False, [], False))
                continue
            if not 數:
                return 題
            if any((d['怎麼跟'] == '其中' and d['跟'] in 句.代 for d in 數)) and 句們.index(句) and (len({前.名(d['跟']) for 前 in [句們[句們.index(句) - 1]] for d in 前.數 if d['跟'] in 前.詞 and d['怎麼跟'] == '幾個' and d['原字'][:1].isdigit()} | {物名}) > 1):
                return 題
            for x, d in 他數:
                if int(d['位']) < int(數[0]['位']) and (not 是失(x[0])) and (d['怎麼跟'] == '幾個') and (not x[1]):
                    整.append((句, [d]))
                elif 是失(x[0]) and {原, x[0]} != {'win', 'lose'}:
                    return 題
            誰們 |= {句.名(h) or 句.代.get(h, {}).get('原字', '').lower() for h in 句.誰(動['號'], ('主',))} - {'', 物名, 'he', 'she', 'it', 'they'}
            if 是主詞:
                對什麼.add(frozenset((句.名(h) for h in 句.誰(動['號'], ('受',)))) - {'', 物名})
            做.append((句, 動, 沒做, 數, 是主詞))
        if any((d not in 認到 for d in 物數)):
            return 題
    那種 = {w for 句, _, _, 數, _ in 做 for d in 數 if d['怎麼跟'] == '其中' and d['跟'] in 句.詞 for w in 句.樣子(d['跟']) if not any((句.樣子(d['跟']) == x.樣子(y['跟']) for x, 們 in 整 for y in 們))}
    分的 = [x for x in 句們 if x.數 and all((d['怎麼跟'] == '其中' for d in x.數)) and (not any((x is y[0] for y in 做)))] if 那種 else []
    整 = [x for x in 整 if not 那種 or not any((x[0] is y for y in 分的))]
    if len({frozenset((句.名(h) for x in 句.事 for h in 句.誰(x[2]['號'], ('主',)) if 句.名(h) in 裝)) for 句, _ in 整}) > 1:
        return 題
    if 群們:
        說過 = {d['值'] for _, 數 in 整 for d in 數}
        if len({g['值'] for _, g in 群們}) > 1 or 說過 - {群們[0][1]['值']}:
            return 題
        整 = 整 or [(群們[0][0], [群們[0][1]])]
    if len(做) > 1:
        做 = [x for x in 做 if x[3]] or 做[:1]
    if not 做 or len(對什麼) > 1 or len({x[2] for x in 做}) > 1 or (問誰 and (len(誰們) > 1 or (誰們 and 問句.名(問誰) and (問句.名(問誰) not in 誰們)))):
        return 題
    if 物 in 問句.詞 and 問句.樣子(物) and (樣們 != {問句.樣子(物)}):
        return 題
    if 做[0][2] == 沒:
        數 = 做[0][3]
        if len(做) > 1 or not 沒 or len(數) != 1 or (not 數[0]['值'].isdigit()):
            return 題
        return f"There were {數[0]['值']} {物複}. How many {物複} were there?"
    if not 整:
        if 沒 and (not any((d['怎麼跟'] == '其中' for x in 做 for d in x[3]))) and (not any((d['原字'][:1].isdigit() for x in 別 for d in x[0].數))) and all((len([d for d in x[0].數 if x[0].名(d['跟']) == 物名]) == len(x[3]) for x in 做)):
            raise 分不清(題目沒說(f'一共有幾個 {物複}'))
        return 題
    if len(整) > 1 and any((x[2]['情形'] == '發生' and x[0] not in ('have', 'be') and ((移轉字.動詞表().get(x[0]) or ('', ''))[1] != '得') and (動作類(x[0]) not in ('拿到', '做出', '用錢換進來')) for 句, _ in 整[1:] for x in 句.事)):
        return 題
    if 那種 and (len(那種) > 1 or not 整 or (not 分的) or (len(做) > 1)):
        return 題
    整句, 整數 = 整[0]
    每的 = lambda 句: any((u['哪種'] == '每一個' for u in 句.用))
    幾個數 = lambda 句: sum((d['原字'].strip('$')[:1].isdigit() for d in 句.數))
    if any((每的(x[0]) and 幾個數(x[0]) == 1 for x in 做)) and any((幾個數(x[0]) for x in 別)):
        return 題
    if all((每的(x[0]) and 幾個數(x[0]) == 1 for x in 整)) and (not any((幾個數(x[0]) for x in 別))):
        return 題
    if any((_不同地方(整句, 句, 動) for 句, 動, _, _, 是主詞 in 做 if 是主詞 or not 是失(原))):
        return 題
    直說 = len(整) == 1 and (整句 in [x[0] for x in 做] or 群們 or len([d for d in 整句.數 if d['原字'].strip('$')[:1].isdigit()]) == 1) and (整數[0]['怎麼跟'] == '幾個') and (not any((u['哪種'] == '每一個' for u in 整句.用)))
    幾堆 = not 直說 and len(整) == 1 and (len(整數) > 1) and (整句 not in [x[0] for x in 做]) and all((d['怎麼跟'] == '幾個' and d['值'].isdigit() for d in 整數)) and (幾個數(整句) == len(整數)) and (not 每的(整句))
    直說 = 直說 or 幾堆
    if not 直說 and any((x[0] is y[0] for x in 整 for y in 做)):
        return 題
    主人 = 'Tom' if 直說 else _主人(整句, 整句.事[0][2] if 整句.事 else None)
    新物 = 'cards' if 直說 else 物複
    整文 = [f"Tom had {整數[0]['值']} cards.", *(f"Tom got {d['值']} more cards." for d in 整數[1:])] if 直說 else [x[0].文 for x in 整]
    if any(((d['怎麼跟'] in ('倍', '省略') or (d['怎麼跟'] == '其中' and d['值'] != 'all')) and d['原字'].lower() not in ('a', 'an') and (d not in [y for x in 做 if x[0] is 句 for y in x[3]]) for 句 in [x[0] for x in 做] for d in 句.數)):
        return 題
    份們 = [(句, d) for 句, _, _, 數, _ in 做 for d in 數 if d['怎麼跟'] == '其中' and 句.名(d['跟']) in 裝]
    if 份們 and (not 直說 or len(份們) > 1):
        return 題
    整堆的 = [(句, d) for 句, _, _, 數, _ in 做 for d in 數 if d['怎麼跟'] == '其中' and '/' in d['值'] and (句.名(d['跟']) == 物名) and (not 句.樣子(d['跟']))]
    if len(整堆的) > 1:
        幾成 = sum((Fraction(d['值']) for _, d in 整堆的))
        if not 直說 or len(做) > 1 or len(做[0][3]) != len(整堆的) or (幾成 > 1) or any((u['哪種'] == '其餘' for u in 做[0][0].用)):
            return 題
        用了 = f"{整數[0]['值']} cards" if 幾成 == 1 else f'{幾成} of the cards'
        return f"{' '.join(整文)} Tom used {用了}. How many cards are left?"
    做 = sorted(((句, 動, 沒做, sorted(數, key=lambda d: d['怎麼跟'] != '其中'), 主) for 句, 動, 沒做, 數, 主 in 做), key=lambda x: not any((d is x[3][0] for _, d in 份們 if x[3])))
    做文 = [_用掉(句, 動, 數, 物複, 主人, 新物) for 句, 動, _, 數, _ in 做 if 數]
    if not all(做文):
        return 題
    if 那種:
        if not 直說 or f'of the {新物}' not in 做文[0]:
            return 題
        做文 = [*(x.文.replace(物複, 新物) for x in 分的), 做文[0].replace(f'of the {新物}', f'of the {min(那種)} {新物}')]
    return ' '.join([*([] if 直說 else [x[0].文 for x in 別]), *整文, *做文, f'How many {新物} are left?'])

def 沒來的(題: str) -> str:
    if not any((w in 題 for w in (' not ', "n't "))):
        return 題
    import 字義
    import 題文正規
    原句 = 題文正規.切句(題)
    if len(原句) < 3:
        return 題
    句們 = [_句(x) for x in 原句]
    for j in range(1, len(句們) - 1):
        句 = 句們[j]
        if len(句.事) != 1 or not 句.事[0][1] or 字義.進出方向(句.事[0][0]) != '得' or 句.誰(句.事[0][2]['號'], ('受',)):
            continue
        主 = [h for h in 句.誰(句.事[0][2]['號'], ('主',)) if h in 句.詞]
        數 = [d for d in 句.數 if d['跟'] in 主]
        群 = _其中的群(數)
        沒 = [d for d in 數 if d is not 群]
        前 = 句們[j - 1]
        請 = [(d, h) for x in 前.事 for h in 前.誰(x[2]['號'], ('受', '主')) for d in 前.數 if d['跟'] == h and 主 and (前.名(h) == 句.名(主[0])) and (d['怎麼跟'] == '幾個') and d['值'].isdigit()]
        說過 = {x[0] for x in 前.事 + 句.事} - {'be', 'have'}
        if len(前.事) != 1 or len(沒) != 1 or len(請) != 1 or (not 沒[0]['值'].isdigit()) or (群 and 群['值'] != 請[0][0]['值']) or (int(沒[0]['值']) >= int(請[0][0]['值'])) or (說過 & {x[0] for y in 句們[j + 1:] for x in y.事}):
            continue
        誰 = [前.詞[h] for h in 前.誰(前.事[0][2]['號'], ('主',)) if h in 前.詞 and h != 請[0][1]]
        頭 = 前.文[:int(誰[0]['位']) + len(誰[0]['原字'])] if len(誰) == 1 else ''
        來 = f"{int(請[0][0]['值']) - int(沒[0]['值'])} {前.詞[請[0][1]]['原字']}"
        後們 = [_換字(y.文, [(int(u['位']) - 4, 'The rest', f"The {前.詞[請[0][1]]['原字']}") for u in y.用 if u['哪種'] == '其餘' and y.文[int(u['位']) - 4:].startswith('The rest')]) for y in 句們[j + 1:]]
        return ' '.join([*原句[:j - 1], f'{頭} has {來}.' if 頭 else f'There are {來}.', *後們])
    return 題

def 照中文(前們: list, 問: str) -> tuple:
    from 接基本行 import 基本行
    from 基本.中文.斷 import 表
    字 = 表['沒做的有幾個']
    料 = [(s, {種: 語.取欄(基本行(s), 種) for 種 in ('動', '角', '類', '數', '詞', '代', '修', '連')}) for s in [*前們, 問]]
    問行 = 料[-1][1]
    類 = lambda 行, h: next((c['類'] for c in 行['類'] if c['號'] == h), '')
    名 = lambda 行, h: next((d['原字'] for d in (*行['詞'], *行['代']) if d['號'] == h), '')
    誰 = lambda 行, h, 色: [r['誰'] for r in 行['角'] if r['號'] == h and r['角色'] == 色]
    問數 = [n for n in 問行['數'] if n['值'] == 'x']
    做 = [d for d in 問行['動'] if 類(問行, d['號']) not in ('有', '是', '') and d['情形'] in ('沒做', '發生')]
    if len(問數) != 1 or len(問行['數']) != 1 or len(做) != 1 or any((r['角色'] in ('比', '時', '每', '處', '到', '從') for r in 問行['角'])):
        return (前們, 問, [])
    物 = 名(問行, 問數[0]['跟'])
    單 = next((m['修'] for m in 問行['修'] if m['號'] == 問數[0]['跟'] and m['寫的'] == '量詞'), 物)
    原, 沒 = (做[0]['原形'], 做[0]['情形'] == '沒做')
    是它 = lambda 行, h: 名(行, h).startswith(物) or 名(行, h) == 單 or any((m['號'] == h and m['寫的'] == '量詞' and (m['修'] == 單) for m in 行['修']))
    整, 做了, 人 = ([], {}, set())
    for i, (s, 行) in enumerate(料[:-1]):
        數們 = [n for n in 行['數'] if n['值'].isdigit() and n['怎麼跟'] in ('幾個', '其中') and 是它(行, n['跟'])]
        動 = next((d for d in 行['動'] if d['原形'] == 原 and d['情形'] in ('發生', '沒說', '沒做') and (any((n['跟'] in 誰(行, d['號'], '受') for n in 數們)) or (not 數們 and 誰(行, d['號'], '久')))), None)
        if 動:
            主 = 誰(行, 動['號'], '主')
            if len(主) != 1 or not 名(行, 主[0]) or len(數們) > 1 or (len(行['動']) != 1):
                return (前們, 問, [])
            人.add(名(行, 主[0]))
            做了[i] = (動, 數們)
        elif 數們:
            整.append((i, 數們[0]))
            if 數們[0]['怎麼跟'] == '其中':
                return (前們, 問, [])
    問主 = {名(問行, r['誰']) for r in 問行['角'] if r['角色'] == '主'} & 人
    if len(人) > 1 and len(問主) == 1 and (原 in 表['各做各的'].split()):
        做了 = {i: x for i, x in 做了.items() if 名(料[i][1], 誰(料[i][1], x[0]['號'], '主')[0]) in 問主}
        人, 前們 = (問主, [s for i, s in enumerate(前們) if i in 做了 or i in {i for i, _ in 整}])
        return 照中文(前們, 問)
    if len(整) != 1 or len(人) != 1 or (not any((數們 for _, 數們 in 做了.values()))) or any(((動['情形'] == '沒做') == 沒 for 動, _ in 做了.values())):
        return (前們, 問, [])
    主, 新 = (next(iter(人)), list(前們))
    尾 = 單 if 單 == 物 or 名(問行, 問數[0]['跟']) == 單 else 單 + 物
    新[整[0][0]] = f"{主}{字['有']} {整[0][1]['原字']} {尾}。"
    for i, (動, 數們) in 做了.items():
        s, 行 = 料[i]
        起, 迄 = (int(動['位']), int(動['位']) + len(動['原字']))
        for m in sorted((m for m in 行['修'] if m['號'] == 動['號'] and m['位'].isdigit()), key=lambda m: int(m['位'])):
            迄 = 迄 + len(m['修']) if int(m['位']) == 迄 else 迄
        新[i] = f"{主}{字['用掉']} {數們[0]['原字']} {單}。" if 動['情形'] == '沒做' else s[:起] + 字['用掉' if 數們 else '用'] + s[迄:]
    新.insert(0, 新.pop(整[0][0]))
    return (新, f"{主}{字['還剩']}{問數[0]['原字']}{尾}？", [(前們[整[0][0]].rstrip('。'), 新[0].rstrip('。'))])

def 做完幾天(前們: list, 問: str) -> tuple:
    from 接基本行 import 基本行
    取 = lambda s: {種: 語.取欄(基本行(s), 種) for 種 in ('動', '角', '數', '詞', '代', '修')}
    名 = lambda 行, h: next((d['原字'] for d in (*行['詞'], *行['代']) if d['號'] == h), '')
    問行 = 取(問)
    動 = [d for d in 問行['動'] if any((m['號'] == d['號'] and m['修'] == '完' for m in 問行['修']))]
    x = [n for n in 問行['數'] if n['值'] == 'x']
    if len(動) != 1 or len(問行['數']) != 1 or len(x) != 1 or (not x[0]['跟'].startswith('時間')):
        return (前們, 問)
    時, 每們, 整們 = (名(問行, x[0]['跟']), [], [])
    for i, s in enumerate(前們):
        行 = 取(s)
        數們 = [n for n in 行['數'] if n['值'].isdigit() and n['怎麼跟'] == '幾個' and (not n['跟'].startswith('時間'))]
        做 = next((d for d in 行['動'] if d['原形'] == 動[0]['原形']), None)
        if 做 and any((r['號'] == 做['號'] and r['角色'] == '每' for r in 行['角'])) and (len(數們) == 1):
            主 = [名(行, r['誰']) for r in 行['角'] if r['號'] == 做['號'] and r['角色'] == '主']
            每們.append((主[0] if len(主) == 1 else '', 名(行, 數們[0]['跟'])))
        elif 做:
            return (前們, 問)
        else:
            整們 += [(i, n['原字'], 名(行, n['跟'])) for n in 數們]
    整們 = [x for x in 整們 if 每們 and x[2] == 每們[0][1]]
    if len(每們) != 1 or not 每們[0][0] or len(整們) != 1:
        return (前們, 問)
    主, 做的, (i, 幾, 單) = (每們[0][0], 動[0]['原字'], 整們[0])
    return ([*前們[:i], *前們[i + 1:], f'{主}{做的}了 {幾} {單}。'], f'{主}{做的}了幾{時}？')

def 還差幾個(題: str) -> str:
    import re
    from 基本.中文.斷 import 表
    字 = 表['還差幾個']
    們 = lambda k: '|'.join(sorted(map(re.escape, 字[k]), key=len, reverse=True))
    段 = [x for x in re.split('[，。！？]', 題.strip()) if x.strip()]
    數 = [(i, m) for i, x in enumerate(段) for m in re.finditer('(\\d+) ?([^\\d\\s，。的])([^，。\\d]*)', x)]
    問 = [m for x in 段 if (m := re.search(f'(?:幾|多少) ?([^\\d\\s，。]).*', x))]
    if len(數) != 2 or len(問) != 1 or (not re.search(們('問'), 段[-1] + (段[-2] if len(段) > 2 else ''))) or re.search(們('不算'), 題.replace('比賽', '')) or (len(re.findall('\\d+', 題)) != 2):
        return 題
    (甲, a), (乙, b) = 數
    if 甲 != 乙 and re.search(們('已經') + '|了', 段[甲][:a.start()]) and re.search(f"(?:{們('要到')})[^\\d]{{0,4}}$", 段[乙][:b.start()]):
        (甲, a), (乙, b) = ((乙, b), (甲, a))
        return f'小明有 {a[1]} 顆糖。小明用掉 {b[1]} 顆糖。小明還剩幾顆糖？' if a[2] == b[2] == 問[0][1] and int(a[1]) > int(b[1]) else 題
    if 甲 == 乙 or not a[2] == b[2] == 問[0][1] or int(a[1]) <= int(b[1]) or (not re.search(f"(?:{們('目標')})[^\\d]{{0,4}}$", 段[甲][:a.start()])) or (not re.search(們('已經'), 段[乙][:b.start()])):
        return 題
    物 = '顆糖' if a[2] in '點分' else a[2] if a[2] == '元' else a[2] + re.match('(?!的)[^，。才就可能]{0,4}|', a[3])[0]
    return f'小明有 {a[1]} {物}。小明用掉 {b[1]} {物}。小明還剩幾{物}？'

def 只問另一邊(題: str) -> str:
    import re
    from 基本.中文.斷 import 表
    段 = [x for x in re.split('[，。；！？]', 題.strip()) if x.strip()]
    if len(段) < 3 or len(re.findall('\\d+', 題)) != 2 or re.search('[又再每倍比]|平分|一些', 題):
        return 題
    *身, 問 = 段
    數 = [(x, m) for x in 身 for m in re.finditer('(\\d+) ?([^\\d\\s，。])', x)]
    問的 = re.search('(?:幾|多少) ?([^\\d\\s，。])', 問)
    if len(數) != 2 or not 問的 or len({'個' if u in '位名人' else u for u in (數[0][1][2], 數[1][1][2], 問的[1])}) != 1 or (int(數[0][1][1]) <= int(數[1][1][1])):
        return 題
    全段, 邊段 = (數[0][0], 數[1][0])
    在 = lambda 字們, 文: any((w in 文 for w in 字們))
    for 甲, 乙 in 表['相反']:
        for 這邊, 那邊 in ((甲, 乙), (乙, 甲)):
            if 在(這邊, 邊段) and (not 在(這邊, 問)) and 在(那邊, 問) and (not 在([w for w in 那邊 if not any((w in v for v in 這邊))], 邊段)) and (not 在([*這邊, *那邊], 全段)):
                return f'小明有 {數[0][1][1]} 顆糖，用掉 {數[1][1][1]} 顆，小明現在有幾顆糖？'
    return 題
