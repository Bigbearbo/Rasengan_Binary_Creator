# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本 import 查
_算數的 = ('發生', '沒說')

@lru_cache(None)
def _登記(名: str) -> frozenset:
    return frozenset(json.loads(Path(查.__file__).with_name('登記.json').read_text(encoding='utf-8'))[名])

def _同樣(料, 號, 問物) -> bool:
    return 號 in 料.代 or 料.詞.get(號, {}).get('原形', 料.詞.get(號, {}).get('原字')) in 問物

def _時間數(料) -> list:
    時 = {r['誰'] for r in 料.角 if r['角色'] in ('時', '久')}
    return [d for d in 料.數 if d['跟'] in 時 or 料.詞.get(d['跟'], {}).get('型別') == '時間' or 料.詞.get(d['跟'], {}).get('原形') in _登記('時刻的字') or (':' in d['原字'])]

def _算快慢(料) -> bool:
    return any((d['哪種'] == '快' or d['每'] for d in 料.桌.取('趟')))

def _打算(料, 問物) -> bool:
    import 數詞
    動們 = [v for v in 料.動.values() if v['原形'] not in _登記('只是想的動作')]
    幾個數 = len(料.數) + sum((v['原形'] in 數詞.倍數詞 for v in 動們))
    return bool(動們) and all((v['情形'] == '打算' for v in 動們)) and (幾個數 == 1) and all((料.動[k]['情形'] == '打算' or v['原形'] in _登記('只是想的動作') for k, v in 料.動.items())) and (not 語.取(料.行, '連'))

def _時候(料, 問物) -> bool:
    from . import 升降 as 升降的
    時們 = {d['跟'] for d in _時間數(料)}
    if any((r['角色'] == '內' and r['號'] in 時們 for r in 料.角)):
        return False
    if any((升降的.幾倍(v['原字']) or 升降的._往哪(v['原形'], '') for v in 料.動.values())) or any((料.桌.取(種) for 種 in ('成', '升降', '變倍', '比較', '變價'))) or 料.只說變了():
        return False
    return bool(料.動) and len(料.數) == len(_時間數(料)) == 1 and (not 料.桌.取('進出')) and (not _算快慢(料)) and all((v['情形'] in _算數的 and 料.類.get(k) in ('做', '移動') for k, v in 料.動.items())) and (not any((_同樣(料, r['誰'], 問物) or '沒說幾個' in 查.字的用處(料.字.get(r['誰'], {}).get('原字', '')) for r in 料.角 if r['角色'] == '受')))

def _喜歡(料, 問物) -> bool:
    return bool(料.動) and all((查.數是(d, '一個') for d in 料.數)) and (not 料.桌.取('進出')) and (not any((r['角色'] == '比' for r in 料.角))) and all((v['原形'] in _登記('喜歡的動作') and v['情形'] in _算數的 for v in 料.動.values()))

def 沒動到東西(句: str, 問人=False, 問字=()) -> bool:
    from .行成事實 import _料
    料 = _料(句)
    if not 料.動 or any((not 查.數是(d, '一個') for d in 料.數)) or 語.取(料.行, '疑') or 語.取(料.行, '沒讀') or 語.取(料.行, '群') or any((not d['線索'].startswith('人') for d in 料.代.values())):
        return False
    if any((料.桌.取(種) for 種 in ('進出', '成', '升降', '變倍', '比較', '變價'))) or 料.只說變了() or any(({'全部', '其餘', '沒有'} & {*查.字的用處(m['修'])} for m in 料.修)):
        return False
    型 = lambda h: 料.詞.get(h, {}).get('型別', '')
    for k, v in 料.動.items():
        受, 主 = (料.誰(k, '受'), 料.誰(k, '主'))
        if v['情形'] not in _算數的 or v['原形'] in ('do',) or (料.類.get(k) == '做' and any(({料.詞[h]['原形'].lower(), 料.詞[h]['原字'].lower()} & {*問字} for h in 受 if h in 料.詞))):
            return False
        if 料.類.get(k) == '移動':
            if 受 or not 主 or (not all((型(h) == '人' or h in 料.代 for h in 主))) or 問人:
                return False
        elif 料.類.get(k) not in ('做', '有', '是') or (料.類.get(k) == '做' and (not (主 and all((型(h) == '人' or h in 料.代 for h in 主)) and all((型(h) in ('人', '一群人', '地方', '車') for h in 受))))):
            return False
    return True

def 只說給誰(句: str, 問句: str) -> bool:
    from .行成事實 import _料
    料 = _料(句)
    if not 料.動 or any((v['原形'] != 'be' or v['情形'] not in _算數的 for v in 料.動.values())) or any((not 查.數是(d, '一個') for d in 料.數)) or 語.取(料.行, '沒讀') or 語.取(料.行, '疑'):
        return False
    給 = {r['誰'] for r in 料.角 if r['角色'] == '為'}
    問 = {d['原形'].lower() for d in _料(問句).詞.values()}
    return bool(給) and all((r['角色'] in ('主', '為', '樣') for r in 料.角 if r['號'] in 料.動)) and (not any((料.詞.get(r['誰'], {}).get('原形', '').lower() in 問 for r in 料.角 if r['角色'] in ('為', '樣'))))

def 拿掉給誰(題: str) -> tuple:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    掉 = [s for s in 身 if 只說給誰(s, 問)]
    return (' '.join([*(s for s in 身 if s not in 掉), 問]), 掉) if 掉 and len(掉) < len(身) else (題, [])

def _是數字(字: str) -> bool:
    import 數詞
    return 字[:1].isdigit() or 字.lower().split('-')[0] in {*數詞.整數詞(), 'hundred', 'thousand'}

def _付掉的(字: list, 別處: set, 幹) -> str:
    from 詞形 import 動詞原形
    付 = 查.動作是('付錢')
    起 = next((i for i, w in enumerate(字) if i > 1 and w in ('for', 'on') and (字[i - 1].startswith('$') or 幹(字[i - 1]) == 'dollar')), 0)
    尾 = 字[起 + 1:] if 起 else []
    if not 尾 or not 別處 & {*map(幹, 查.用處的字('其餘'))} or (not any(((動詞原形(w) or w) in 付 for w in 字[:起]))):
        return ''
    if any((_是數字(w) or 查.字的用處(w) - {'指前面那個'} or (幹(w) in 別處 and 幹(w) != 'the') for w in 尾)):
        return ''
    return ' '.join(字[:起]) + '.'

def _切尾(句: str, 別處: str, 問句: str) -> str:
    import re
    import 詞形
    from 文法部件 import 型別
    幹 = lambda w: 詞形.幹(w.strip(",.?'").lower()) or w.strip(",.?'").lower()
    字 = 句.rstrip('.').split(' ')
    if 句.endswith('.') and (短 := _付掉的(字, {幹(w) for w in 別處.split()}, 幹)):
        return 短
    數位 = [i for i, w in enumerate(字) if _是數字(w)]
    if not 句.endswith('.') or not 數位 or ',' in ' '.join(字[數位[-1]:]):
        return ''
    if len(字) - 數位[-1] in (4, 5) and 字[-1] == 'it' and (字[-2] in ('on', 'in')) and {'had', 'has'} & {*字[:數位[0]]}:
        return ' '.join(字[:-2]) + '.'
    起 = next((i for i in range(數位[-1] + 2, min(len(字), 數位[-1] + 6)) if 字[i] in ('for', 'as') or (字[i].endswith('ing') and 字[0] == 'There')), 0)
    尾 = 字[起:]
    if not 起 or len(尾) < 2 or any((_是數字(w) or w != w.lower() for w in 尾)) or {*尾} & {'each', 'every', 'per', 'both', 'half', 'all', 'him', 'her', 'them', 'himself', 'herself', 'me', 'us', 'more', 'than'} - ({'her'} if len(尾) > 2 else set()):
        return ''
    if {'錢', '時間', '度量'} & {*型別(字[起 - 1])} or any((幹(w) in {幹(x) for x in f'{別處} {問句}'.split()} for w in 尾 if len(w) > 3 and w not in ('from', 'with', 'that', 'their', 'this'))):
        return ''
    if {*尾} & 查.用處的字('全部') or ('-' in 字[數位[-1]] and 字[數位[-1]][:1].isdigit()):
        return ''
    if 字[起] == 'for':
        if 'for' in 字[:起] or ' for ' in 問句:
            return ''
        末 = next((i for i, w in enumerate(尾) if i > 1 and w in ('at', 'in', 'on', 'of', 'who', 'that', 'to', 'as', 'he', 'she', 'they', 'living') or (i > 1 and w.endswith('ing'))), len(尾))
        主名 = 尾[末 - 1]
        if not 型別(主名) and 主名 != 'everyone' and any((幹(w) in ('dollar', 'cent', 'cost', 'price', 'pay') or '$' in w for w in f'{句} {別處} {問句}'.split())):
            return ''
        if {'錢', '時間'} & {*型別(主名)} or (尾[1] in 查.用處的字('一個') and 字[數位[0] - 1] in ('trades', 'traded', 'needs', 'uses', 'used', 'takes')):
            return ''
        問全部 = bool({*re.findall('[a-z]+', 問句.lower())} & 查.用處的字('全部', '合起來'))
        同動 = {幹(w) for w in re.findall('[a-z]+', 問句.lower())} & {幹(w) for w in 字[1:數位[0]]} - {'the', 'a', 'of', 'and'}
        if '人' in 型別(主名) and 主名 != 'everyone' and (not 同動) and (not 問全部):
            return ''
    return ' '.join(字[:起]) + '.'

def 拿掉尾巴(題: str) -> tuple:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    出, 掉 = ([], [])
    for i, 句 in enumerate(身):
        短 = _切尾(句, ' '.join(身[:i] + 身[i + 1:]), 問)
        出.append(短 or 句)
        掉 += [句[len(短) - 1:].strip(' .')] if 短 else []
    return (' '.join([*出, 問]), 掉) if 掉 else (題, [])
_句尾在做 = re.compile('(?<=[a-z]) (?P<枝>(?P<動>[a-z]+ing) (?:in|on|at|near|by|around|along|under|through|across) (?:the|a|an|his|her|their|its) [a-z]+(?: [a-z]+)?)\\.$')
_句頭沒數 = re.compile('(?P<枝>(?P<頭>While|After|During|Throughout|As) [^,\\d]{3,70}), (?=[A-Za-z])')
_到那時候 = re.compile('(?<=[a-z]) (?P<枝>by (?:closing(?: time)?|nightfall|bedtime|lunchtime|dinnertime|the end of the (?:day|week|month|year|season)))\\.$')
_旁枝的角 = ('advmod', 'prep', 'relcl', 'acl', 'advcl', 'amod', 'appos', 'npadvmod')

def _旁枝們(句: str, 別處: str) -> list:
    import 詞形
    from 基本 import 旁邊的
    from 文法部件 import 剖, 型別
    幹 = lambda w: 詞形.動詞原形(w.lower()) or 詞形.單(w)
    別 = {幹(w) for w in re.findall('[A-Za-z]+', 別處)}
    地方介 = {'in', 'on', 'at', 'inside'}
    不能拿 = {'of', 'including', 'excluding', 'except', 'besides', 'without', 'counting'}
    出 = []
    for t in 剖(句):
        段 = sorted(t.subtree, key=lambda x: x.i) if t.dep_ in _旁枝的角 else []
        段 = [x for x in 段 if not x.is_punct or 段[0].i < x.i < 段[-1].i]
        if not 段 or 段[-1].i - 段[0].i != len(段) - 1 or len(段) > 8 or (not 旁邊的.沒關係(段)) or any(({'時間', '錢', '度量'} & {*型別(x.text.lower())} for x in 段 if x.pos_ in ('NOUN', 'PROPN'))):
            continue
        if t.dep_ == 'advmod' and (t.head.pos_ in ('NUM', 'ADV', 'ADJ') and t.text.lower() != 'exactly' or not t.text.lower().endswith('ly') or 查.字的用處(t.text.lower())):
            continue
        if t.dep_ == 'prep' and 段[-1].pos_ in ('NOUN', 'PROPN') and (t.text.lower() in 地方介) and any((w in 地方介 for w in re.findall('[a-z]+', 別處.lower()))):
            continue
        頭 = t.head
        if 頭.pos_ == 'NOUN' and ({'時間', '錢', '度量'} & {*型別(頭.text.lower())} or (t.dep_ != 'appos' and any((c.dep_ == 'det' and c.text.lower() in ('the', 'these', 'those') for c in 頭.children)))):
            continue
        同句又說 = t.text.lower() == 'of' and 段[-1].pos_ == 'NOUN' and (sum((x.text == 段[-1].text and x.head.text.lower() == 'of' for x in t.doc)) > 1)
        if not 同句又說 and (t.text.lower() in 不能拿 or 段[0].text.lower() in 不能拿):
            continue
        if any((x.text.lower() == 'back' for x in 段)) and 別 & {'back', 'return'}:
            continue
        又提 = any((幹(x.text) in 別 for x in 段 if len(x.text) > 3 and x.pos_ in ('NOUN', 'PROPN', 'VERB', 'ADJ')))
        if 又提 != (t.dep_ == 'acl' and t.tag_ == 'VBN' and (len(段) == 1)):
            continue
        出.append((段[0].idx, 段[-1].idx + len(段[-1].text)))
    if (m := _句尾在做.search(句)) and any(map(_是數字, 句[:m.start()].split())) and (詞形.動詞原形(m['動']) not in ('', m['動'])) and (not any((幹(w) in 別 for w in re.findall('[a-z]{4,}', m['枝'])))):
        出.append(m.span('枝'))
    if (m := _句頭沒數.match(句)) and (not {*re.findall('[a-z]+', m['枝'].lower())} & {'each', 'every', 'all', 'half', 'more', 'fewer', 'less', 'other', 'another', 'no', 'not', 'never', 'both', 'twice', 'gave', 'giving', 'sold', 'selling', 'lost', 'losing', 'bought', 'buying', 'some', 'several'}) and (m['頭'] == 'While' or not any((幹(w) in 別 for w in re.findall('[a-z]{4,}', m['枝'])))):
        出.append((0, m.end('枝') + 1))
    if (m := _到那時候.search(句)) and m['枝'][3:] not in 別處.lower():
        出.append(m.span('枝'))
    出 = sorted(dict.fromkeys(出), key=lambda x: x[1] - x[0])
    外 = [x for x in 出 if any((x != y and x[0] <= y[0] and (y[1] <= x[1]) for y in 出))]
    return [*外, *(x for x in 出 if x not in 外)][:8]

def _剪(句: str, 段們) -> str:
    for 起, 迄 in sorted(段們, reverse=True):
        句 = 句[:起].rstrip(' ,') + (' ' if 起 else '') + 句[迄:].lstrip(' ,')
    句 = 句.replace(' ,', ',').replace(' .', '.').strip()
    return 句[:1].upper() + 句[1:]

def 拿掉旁枝(題: str, 懂) -> tuple:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.fullmatch('(?P<前>[^;]*\\d[^;]*?) ?[;,\\u2014\\u2013] ?(?:so |and |then )?(?P<問>(?:what|how|which)\\b[^,;]*\\?)', 問)):
        身, 問 = ([*身, m['前'] + '.'], m['問'][0].upper() + m['問'][1:])
    出, 掉 = ([], [])
    for i, 句 in enumerate(身):
        新 = 句
        if not 懂(句):
            枝 = _旁枝們(句, ' '.join(身[:i] + 身[i + 1:] + [問]))
            for 組 in [*((x,) for x in 枝), *((a, b) for k, a in enumerate(枝) for b in 枝[k + 1:] if a[1] <= b[0] or b[1] <= a[0])][:14]:
                if 懂((短 := _剪(句, 組))):
                    新 = 短
                    掉 += [句[a:b] for a, b in 組]
                    break
        出.append(新)
    return (' '.join([*出, 問]), 掉) if 掉 else (題, [])

@lru_cache(None)
def _早晚字() -> tuple:
    表 = json.loads((Path(__file__).parent.parent / '描述入口.json').read_text(encoding='utf-8'))
    return (tuple((w for w in 表['一天裡的一刻'] if w.isascii())), tuple(dict.fromkeys((w for 排 in 表['先後的日子'] for w in 排 if w.isascii()))))

def 拿掉早晚(題: str) -> str:
    import 題文正規
    刻, 日 = _早晚字()
    尾 = re.compile(f"(?i) (?:before|by|after|at|until) (?:{'|'.join(刻)})(?=\\.$)|^(?:before|by|after|at) (?:{'|'.join(刻)}), (?=\\w)")
    句們 = 題文正規.切句(題) or ['']
    有 = [i for i, s in enumerate(句們) if 尾.search(s)]
    if len(有) != 1 or 有[0] == len(句們) - 1:
        return 題
    新 = 尾.sub('', 句們[有[0]])
    剩 = ' '.join([*句們[:有[0]], 新[0].upper() + 新[1:], *句們[有[0] + 1:]])
    忙 = {*刻, *日, *(f'{d}s' for d in 日), 'before', 'after', 'then', 'when', 'hour', 'hours', 'minute', 'minutes', 'day', 'days', "o'clock", 'clock', 'later', 'until', 'since'}
    return 題 if 忙 & {*re.findall("[a-z']+", 剩.lower())} else 剩

def 做了沒說幾個(描述們: list, 問句: str) -> str:
    from .行成事實 import _料
    問 = _料(問句)
    if not any((r['角色'] == '剩' for r in 問.角)):
        return ''
    們 = [_料(s) for s in 描述們]
    該做的 = {料.動[r['號']]['原形']: 料.詞[r['誰']]['原字'] for 料 in 們 for r in 料.角 if r['角色'] == '受' and r['誰'] in 料.詞 and (r['號'] in 料.動) and (料.動[r['號']]['情形'] == '不知道') and (料.詞[r['誰']]['原形'] in {d['原形'] for d in 問.詞.values()})}
    for 料 in 們:
        時 = _時間數(料)
        if (做 := [v for v in 料.動.values() if v['情形'] in _算數的 and v['原形'] in 該做的]) and 時 and (len(時) == len(料.數)) and (not _算快慢(料)) and (not 料.桌.取('進出')):
            return f"{做[0]['原字']} 了多久有說，幾個 {該做的[做[0]['原形']]} 沒說"
    return ''

def _人名們(料) -> tuple:
    人 = [d for d in 料.詞.values() if d['型別'] == '人']
    return ({d['原字'] for d in 人 if d['原字'][:1].isupper()}, any((not d['原字'][:1].isupper() for d in 人)))

def _東西(料) -> set:
    return {(d['原形'] or d['原字']).lower() for d in 料.詞.values() if d['型別'] != '人'}

def _會指前面(料) -> bool:
    字們 = {(d['原形'] or d['原字']).lower() for d in [*語.取欄(料.行, '字'), *料.詞.values()]} | {m['修'].lower() for m in 料.修}
    return any((not d['線索'].startswith('人') for d in 料.代.values())) or bool(語.取(料.行, '群')) or _合起來(料) or bool(字們 & _登記('可能指前面的字')) or any((r['角色'] in ('比', '倍', '除外', '剩') for r in 料.角)) or any((d['乘'] or '/' in d['值'] or '%' in d['原字'] or (not d['跟']) for d in 料.數)) or any((d['型別'] == '人' and d['原字'][:1].islower() and (d['單複'] == '單') for d in 料.詞.values()))

def _只說有幾個(料) -> bool:
    數物 = [料.詞.get(d['跟'], {}) for d in 料.數]
    return len(料.動) == 1 and {v['原形'] for v in 料.動.values()} <= {'have', 'own', 'be'} and (len(料.數) == 1) and 料.數[0]['值'].isdigit() and (not 料.代) and all((x.get('型別') in ('東西', '食物', '動物', '植物', '容器', '家具', '讀物', '飲料', '穿戴') and x.get('原形', '').lower() not in _登記('講數字本身的字') for x in 數物))

def 別人的(描述們: list, 問句: str) -> dict:
    from .行成事實 import _料
    們, 問 = ([_料(s) for s in 描述們], _料(問句))
    問人, 名們, 出 = (_人名們(問)[0], [_人名們(x)[0] for x in 們], {})
    for i, 料 in enumerate(們):
        別 = [x for k, x in enumerate(們) if k != i]
        別名 = {n for k, 名 in enumerate(名們) if k != i for n in 名}
        if len(名們[i]) == 1 and 問人 and (問人 <= 別名) and (not 名們[i] & (別名 | 問人)) and (not _人名們(料)[1]) and _只說有幾個(料) and (not any((_會指前面(x) for x in [*別, 問]))) and (not any((x.代 for x in [*們[i + 1:], 問]))):
            出[i] = f'是 {next(iter(名們[i]))} 的，後面沒再說到'
    return 出

def 別的東西(描述們: list, 問句: str) -> dict:
    from 常識 import 集合
    from .行成事實 import _料
    們, 問 = ([_料(s) for s in 描述們], _料(問句))
    物們, 問物, 出 = ([_東西(x) for x in 們], _東西(問), {})
    for i, 料 in enumerate(們):
        別 = [x for k, x in enumerate(們) if k != i]
        別句 = {w for x in 別 for w in _東西(x)} | 問物
        if _只說有幾個(料) and (not any((d['型別'] == '人' for d in 料.詞.values()))) and (not 物們[i] & 別句) and 問物 & {w for x in 別 for w in _東西(x)} and (not any((_會指前面(x) for x in [*別, 問]))):
            if not any((集合.屬於(x, y)['值'] for a in 物們[i] for b in 別句 for x, y in ((a, b), (b, a)))):
                出[i] = f"說的是 {'、'.join(sorted(物們[i]))}，後面沒再說到"
    return 出

def 沒選的價(描述們: list, 問句: str) -> dict:
    from .行成事實 import _料
    們, 問, 出 = ([_料(s) for s in 描述們], _料(問句), {})
    for i, 料 in enumerate(們):
        別 = [x for k, x in enumerate(們) if k != i] + [問]
        錢們 = [d for d in 料.數 if 料.詞.get(d['跟'], {}).get('型別') == '錢']
        if len(錢們) < 2 or any((_可能說全部(x) for x in 別)):
            continue
        if __import__('概念.收費', fromlist=['幾筆']).幾筆(描述們[i]):
            continue
        賣 = {r['誰'] for r in 料.角 if r['角色'] == '主'}
        們的 = sorted((d for h, d in 料.詞.items() if h not in 賣 and d['型別'] != '時間'), key=lambda d: int(d['位']))
        對們 = [*zip(們的[::2], 們的[1::2])]
        if not 賣 or {料.詞.get(h, {}).get('型別') for h in 賣} & {None, '人'} or len(們的) != 2 * len(錢們) or (len({(甲['型別'] == '錢', 乙['型別'] == '錢') for 甲, 乙 in 對們}) != 1) or any(((甲['型別'] == '錢') == (乙['型別'] == '錢') for 甲, 乙 in 對們)):
            continue
        起 = lambda 們: min((int(x['位']) for d in 們 for x in [d, *(n for n in 料.數 if n['跟'] == d['號']), *(m for m in 料.修 if m['號'] == d['號'])]))
        段 = [(起(對), next((d['原形'].lower() for d in 對 if d['型別'] != '錢'))) for 對 in 對們]
        說到 = [k for k, (_, 物) in enumerate(段) if any((物 in _東西(x) for x in 別))]
        if len({物 for _, 物 in 段}) == len(段) and len(說到) == 1 and all((_數的是(x, 段[說到[0]][1]) for x in 別)):
            k, 句 = (說到[0], 描述們[i])
            尾 = 句[段[k][0]:段[k + 1][0]].rstrip().removesuffix('and').rstrip(' ,') + '.' if k + 1 < len(段) else 句[段[k][0]:]
            出[i] = 句[:段[0][0]] + 尾
    return 出

def 只留選的價(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or 題.count('?') != 1 or ' and ' not in 題:
        return 題
    *描述, 問 = 題文正規.切句(題)
    換 = 沒選的價(描述, 問) if len(描述) > 1 else {}
    return ' '.join([*(換.get(i, s) for i, s in enumerate(描述)), 問]) if 換 else 題

def _數的是(料, 物: str) -> bool:
    數物 = [料.詞.get(d['跟'], {'型別': '錢' if d['值'] == 'x' else ''}) for d in 料.數]
    return all((x.get('型別') in ('時間', '錢', '人') or x.get('原形', '').lower() == 物 for x in 數物))

def _可能說全部(料) -> bool:
    字們 = {(d['原形'] or d['原字']).lower() for d in [*語.取欄(料.行, '字'), *料.詞.values()]} | {m['修'].lower() for m in 料.修}
    return bool(語.取(料.行, '群')) or _合起來(料) or bool(字們 & _登記('可能指前面的字')) or any((r['角色'] in ('比', '倍', '除外', '剩') for r in 料.角)) or any((not d['線索'].startswith('人') for d in 料.代.values()))

def _合起來(料) -> bool:
    return bool(語.取(料.行, '群')) or any((d['原形'].lower() in 查.用處的字('合起來') | 查.用處的字('全部') for d in 語.取欄(料.行, '字'))) or any((m['修'].lower() in 查.用處的字('合起來') | 查.用處的字('全部') for m in 料.修))

def _會指回(料, 想做) -> bool:
    return not 料.數 and any((v['原形'] in 想做 for v in 料.動.values())) or any((not d['線索'].startswith('人') for d in 料.代.values())) or bool(語.取(料.行, '群')) or any((v['原形'] == 'do' for v in 料.動.values())) or any((d['乘'] or '/' in d['值'] for d in 料.數))

def 哪幾句(描述們: list, 問句: str) -> dict:
    from .行成事實 import _料
    問 = _料(問句)
    問物 = {d['原形'] or d['原字'] for d in 問.詞.values() if any((n['跟'] == d['號'] for n in 問.數))}
    問動 = {v['原形'] for v in 問.動.values()}
    if not 問物 or _時間數(問) or any((v['情形'] not in _算數的 for v in 問.動.values())) or 問動 & (_登記('只是想的動作') | _登記('喜歡的動作')):
        return {}
    問現在 = any((w in 問句.lower() for w in 查.用處的字('現在')))
    們 = [_料(s) for s in 描述們]
    出 = {}
    for i, 料 in enumerate(們):
        if _喜歡(料, 問物):
            出[i] = '只說喜歡'
        elif 問現在 and _打算(料, 問物) and (not any((_會指回(x, {v['原形'] for v in 料.動.values()}) for x in 們[i + 1:]))):
            出[i] = '還沒做，問的是現在'
        elif 只說給誰(描述們[i], 問句):
            出[i] = '只說是要給誰的'
        elif _時候(料, 問物):
            出[i] = '只說什麼時候、多久'
    只問有 = all((c in ('有', '是') for c in 問.類.values()))
    if any((x.桌.取('趟') or _時間數(x) if not 只問有 else _算快慢(x) or (_時間數(x) and '是' not in x.類.values()) for i, x in enumerate(們) if i not in 出)):
        出 = {i: 因 for i, 因 in 出.items() if 因 != '只說什麼時候、多久'}
    return 出
