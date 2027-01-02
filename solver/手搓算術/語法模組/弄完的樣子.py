# -*- coding: utf-8 -*-
import re
from functools import lru_cache
from 事實種類 import 分不清, 拿, 題目沒說
from 基本.查 import 動作類, 字的用處

@lru_cache(None)
def 變不是(樣: str, 動: str) -> bool:
    import 文法部件
    import 詞形
    from 常識 import 兩半
    from 詞網帳 import wn
    樣, 原 = (樣.lower(), 詞形.動詞原形(動.lower()) or 動.lower())
    樣動 = (詞形.查動詞(樣) or {}).get('原形')
    if 樣動 == 原:
        return False
    if 樣.startswith('un') and (詞形.查動詞(樣[2:]) or {}).get('原形') == 原:
        return True
    義 = next((s.definition().lower() for s in wn.synsets(原, 'v')[:1]), '')
    if re.search(f'\\brestore\\b.*\\b{re.escape(樣)}\\b', 義):
        return True
    樣們 = [*wn.synsets(樣, 'a'), *wn.synsets(樣, 's')]
    if any((re.search(f"\\bnot (?:[a-z]+ or )?(?:{'|'.join(_過去的(原))})\\b", s.definition().lower()) for s in 樣們)):
        return True
    成 = {原, *_過去的(原), *(w for m in re.finditer('\\b(?:make|become) (?:([a-z]+) or )?([a-z]+)', 義) for w in m.groups() if w)}
    if (頭 := re.match('[a-z]+', 義)):
        成 |= {頭[0], *_過去的(頭[0])}
    if 文法部件.是煮(原) or any((re.search('\\bcooking\\b', d.definition()) for d in wn.synsets(原, 'v')[:2])):
        成.add('cooked')
    近 = {樣, *(w for s in 樣們 for t in s.similar_tos() for w in [t.name().split('.')[0]] if re.search(f'\\b{re.escape(w)}\\b', s.definition().lower()))}
    return any((兩半.換得過去(x, w) for x in 近 for w in 成 - 近))

def 會變的(樣: str) -> bool:
    import 詞形
    from 常識 import 兩半
    對們 = {w for 對 in 兩半.換得過去的對() for w in 對}
    return 樣 in 對們 or bool(兩半.另一半(樣)) or (樣.startswith('un') and bool(詞形.查動詞(樣[2:])))

@lru_cache(None)
def 弄過就沒了(動: str, 物: str) -> bool:
    import 文法部件
    import 詞形
    from 每句出事實 import _材料耗用
    from 移轉字 import 字
    from 詞網帳 import wn
    原 = 詞形.動詞原形(動.lower()) or 動.lower()
    if 文法部件.只是煮熟(原, 物) or _材料耗用(原, 物):
        return True
    if 原 in 字['拿原來的去做'] and 原 != 'cook':
        return False
    義們 = ' '.join((s.definition().lower() for s in wn.synsets(原, 'v')[:2]))
    if 文法部件.是煮(原) or re.search('\\b(?:cooking|fractured)\\b', 義們):
        return True
    上 = [{h.name() for 路 in s.hypernym_paths() for h in 路} for s in wn.synsets(原, 'v')[:2]]
    return any(({'cook.v.03', 'fry.v.01', 'separate.v.02', 'separate.v.07', 'separate.v.12', 'strip.v.03', 'change_integrity.v.01'} & x for x in 上)) or (bool(上) and 'attach.v.01' in 上[0] and (not re.search('\\b(?:tag|label)\\b', 義們)))

def 是弄過的(f, 誰, 物, 看) -> bool:
    from 事實_做量 import _單位
    if f[0] not in ('做量', '做率') or 物 not in 看.提過 or (看.帳.填.get(f[3], f[3]) != 誰 and f[3] != 誰):
        return False
    名 = _單位(看.提過[物].字.lower().split()[-1])[0]
    return _單位(str(f[5]).lower().split('·')[-1])[0] == 名 and 弄過就沒了(f[4], 名)

def 弄過的不算剩(事們: list, 要: list, 看) -> tuple:
    if 要[0] != '量' or 要[4] not in 看.提過 or '剩下' not in 看.問法 or ('·別的' in str(要)):
        return (事們, 要)
    有 = [f for f in 事們 if f[0] == '量' and f[4] == 要[4] and (f is not 要) and re.fullmatch('[\\d.]+', str(f[5]))]
    if len(有) != 1:
        return (事們, 要)
    誰, 出, 弄了 = (有[0][3], [], set())
    if any((f[0] == '移轉' and [f[3], f[5]] == [誰, 要[4]] and (動作類(看.原形(看.動詞(f))) in ('交出去', '用錢換出去')) for f in 事們)) and any((是弄過的(f, 誰, 要[4], 看) for f in 事們)):
        return (事們, 要)
    for f in 事們:
        出.append(f)
        if not 是弄過的(f, 誰, 要[4], 看) or any((g[0] == '做流' and g[3:5] == f[3:5] for g in 事們)):
            continue
        後 = max(1, int(f[2][1:]))
        看.後來 = max(getattr(看, '後來', 0), 後)
        if f[0] == '做量':
            弄了.add(f[1])
            出[-1] = ['移轉', f'{f[1]}弄', f't{後}', 誰, '外', 要[4], f[6]]
            看.抄來源(f, 出[-1], f[4], '')
        else:
            流 = ['做流', f'{f[1]}弄', f't{後}', 誰, f[4], 要[4], 誰, '外']
            看.抄來源(f, 流, '流出', '')
            出 += 拿('做流').變成(流, 看)
    看.弄完了 = {*getattr(看, '弄完了', ()), *弄了}
    return (出, 要)

def 沒做的就是剩的(事們: list, 要: list, 看) -> tuple:
    from 事實_做量 import 是哪種單位
    if 要[0] != '份' or ['性質', '非'] not in 要 or str(要[6]) != 'x' or (要[4] not in 看.提過) or 看.同問 or any((f[0] == '份' for f in 事們)):
        return (事們, 要)
    原, 名 = (看.原形(str(要[5]).strip('"').lower()), 是哪種單位(看.叫(要[4]).lower().split()[-1]))
    同物 = lambda w: 是哪種單位(str(w).lower().split('·')[-1]) == 名
    整 = [f for f in 事們 if f[0] == '量' and f[4] == 要[4] and re.fullmatch('\\d+', str(f[5]))] + [f for f in 事們 if f[0] in ('裝載', '率') and f[4 if f[0] == '裝載' else 5] == 要[4]]
    整 += [f for f in 事們 if f[0] == '移轉' and f[3] == '外' and (f[5] == 要[4]) and (看.原形(看.動詞(f).split('·')[0]) != 原)]
    家 = {f[4] if f[0] == '移轉' else f[3] for f in 整 if f[0] in ('量', '裝載', '移轉')}
    if len(家) > 1 or not 整:
        return (事們, 要)
    做, 出, 弄了 = ([], [], set())
    for f in 事們:
        if f[0] in ('做量', '做率') and 看.原形(str(f[4]).lower()) == 原 and (同物(f[5]) or (f[0] == '做量' and 是哪種單位(f[5])[0] == '時')):
            做.append(f)
        elif f in 整:
            continue
        elif f[0] in ('移轉', '取分') and f[5] == 要[4]:
            if 看.原形(看.動詞(f).split('·')[0]) != 原 or f[4] != '外':
                return (事們, 要)
            做.append(f)
        elif f not in 整 and f[0] not in ('量', '率'):
            return (事們, 要)
    數的 = [f for f in 做 if f[0] in ('移轉', '取分', '做率') or 同物(f[5])]
    率們 = [f for f in 做 if f[0] == '做率']
    if not 數的 or len(率們) > 1 or (率們 and len(數的) > 1) or (sum((f[0] == '做量' and (not 同物(f[5])) for f in 做)) != len(率們)):
        return (事們, 要)
    有名字 = lambda w: w in 看.提過 and 看.提過[w].類 == '人' and str(看.叫(w))[:1].isupper()
    if 有名字(要[3]) and any((f[0] in ('做量', '做率') and f[3] != 要[3] and 有名字(f[3]) for f in 做)):
        return (事們, 要)
    主 = next(iter(家), 要[3])
    for f in 事們:
        if f in 整 and str(f[1]).endswith('滿'):
            出.append([*f[:2], 't0', *f[3:]])
        elif f[0] == '做量' and f in 數的:
            弄了.add(f[1])
            後 = max(1, int(f[2][1:]))
            看.後來 = max(getattr(看, '後來', 0), 後)
            新 = ['移轉', f'{f[1]}弄', f't{後}', 主, '外', 要[4], f[6]]
            看.抄來源(f, 新, f[4], '')
            出.append(新)
        elif f[0] == '做率':
            出.append(f)
            後 = max(1, int(f[2][1:]))
            看.後來 = max(getattr(看, '後來', 0), 後)
            流 = ['做流', f'{f[1]}弄', f't{後}', f[3], f[4], 要[4], 主, '外']
            看.抄來源(f, 流, '流出', '')
            出 += 拿('做流').變成(流, 看)
        elif f in 做 and f[0] in ('移轉', '取分') and (f[3] != 主):
            return (事們, 要)
        else:
            出.append(f)
    看.弄完了 = {*getattr(看, '弄完了', ()), *弄了}
    末 = max([int(f[2][1:]) for f in 出] + [int(要[2][1:])])
    新問 = ['量', 要[1], f't{末}', 主, 要[4], 'x']
    看.抄來源(要, 新問, '持有')
    看.記下(f'沒 {要[5]} 的', '做了的都拿開，剩下的就是')
    return (出, 新問)

def _過去的(原: str) -> list:
    import 詞形
    表 = 詞形.動詞變化(原) or {}
    return [w for w in {表.get('過'), 表.get('分')} if w]

def 變成是(樣: str, 動: str) -> bool:
    import 詞形
    from 常識 import 兩半
    return 兩半.變成().get(詞形.動詞原形(動.lower()) or 動.lower()) == 樣

def _說成有(事們: list, 要: list, 看) -> list:
    if 要[0] != '份' or len(要) != 7:
        return 事們
    同 = [f for f in 事們 if f[0] == '份' and len(f) == 7 and (f[4] == 要[4]) and (str(f[5]).lower() == str(要[5]).lower()) and re.fullmatch('\\d+', str(f[6]))]
    if len(同) != 1 or any((f[0] in ('量', '移轉') and 要[4] in f[3:6] for f in 事們)) or sum((f[0] == '份' and f[4] == 要[4] for f in 事們)) != 1:
        return 事們
    return [['量', *f[1:5], f[6]] if f is 同[0] else f for f in 事們]

def _那種(要, 事們, 看):
    if 要[0] == '量' and 要[4] in 看.提過:
        有 = [f for f in 事們 if f[0] == '量' and f[4] == 要[4]]
    elif 要[0] == '份' and 要[4] in 看.提過 and (len(要) == 7):
        from 事實_做量 import _單位
        名 = _單位(看.提過[要[4]].字.lower().split()[-1])[0]
        有 = [f for f in 事們 if f[0] == '量' and f[4] in 看.提過 and ([*看.提過[f[4]].字.lower().split()[:-1]][-1:] == [要[5].lower()]) and (_單位(看.提過[f[4]].字.lower().split()[-1])[0] == 名)]
        有 = 有 or [f for f in 事們 if f[0] == '量' and f[4] == 要[4] and re.search(f'\\b{re.escape(要[5].lower())} (?:[a-z]+ )*{re.escape(名)}|\\b{re.escape(名)}[a-z]* {re.escape(要[5].lower())}\\b', str(看.源們.get(f[1], '')).lower())]
        if len(有) == 1 and 有[0][4] == 要[4]:
            return (要[5].lower(), 名, 有[0])
        if not 有 and 要[5].lower().startswith('un') and any((f[0] == '做量' and 變不是(要[5], f[4]) for f in 事們)):
            有 = [f for f in 事們 if f[0] == '量' and f[4] == 要[4]]
            return (要[5].lower(), 名, 有[0]) if len(有) == 1 else None
    else:
        return None
    字們 = 看.提過[有[0][4]].字.lower().split() if len(有) == 1 else []
    return (字們[-2], 字們[-1], 有[0]) if len(字們) > 1 else None

def 走掉的樣子(事們: list, 要: list, 看) -> tuple:
    import 詞形
    from 常識 import 兩半
    if 要[0] != '份' or len(要) != 7 or 要[4] not in 看.提過 or any((f[0] == '份' for f in 事們)):
        return (事們, 要)
    樣 = str(要[5]).strip('"').lower()
    走 = [(f, 樣 if 詞形.動詞原形(樣) == 看.原形(看.動詞(f)) else 兩半.變成().get(看.原形(看.動詞(f)))) for f in 事們 if f[0] == '移轉' and f[4] == '外' and (f[5] == 要[4])]
    走 = [(f, 成) for f, 成 in 走 if 成]
    有 = [f for f in 事們 if f[0] == '量' and f[4] == 要[4] and (f is not 要)]
    if not 走 or len({成 for _, 成 in 走}) > 1:
        return (事們, 要)
    成 = 走[0][1]
    if 樣 == 成 and all((re.fullmatch('\\d+', str(f[6])) for f, _ in 走)):
        看.記下(f'{樣} {看.提過[要[4]].字}', '、'.join((f'{看.原形(看.動詞(f))} {f[6]}' for f, _ in 走)))
        出 = [['量', f[1], 要[2], *(有 or [走[0][0]])[0][3:5], str(sum((int(g[6]) for g, _ in 走)))] if f is 走[0][0] else f for f in 事們 if f not in 有 and (not any((f is g for g, _ in 走[1:])))]
        出 = [[*f[:4], 要[4], *f[5:]] if f[0] == '量' and f[1] == 走[0][0][1] else f for f in 出]
        return (出, ['量', *要[1:3], next((f[3] for f in 出 if f[1] == 走[0][0][1])), 要[4], 'x'])
    來 = [f for f in 事們 if f[0] == '移轉' and f[3] == '外' and (f[5] == 要[4])]
    誰們 = {f[3] for f in 有} | {f[4] for f in 來}
    if 樣 in 兩半.另一半(成) and len(誰們) == 1:
        return (事們, ['量', *要[1:3], 誰們.pop(), 要[4], 'x'])
    return (事們, 要)

def 整理(事們: list, 要: list, 看) -> tuple:
    if 要[0] == '份' and len(要) == 7 and (len((字們 := str(要[5]).split())) == 2) and ('還留在那裡' in 字的用處(看.原形(字們[0]))):
        要 = [*要[:5], 字們[1], 要[6]]
    if (改 := _說成有(事們, 要, 看)) is not 事們 and any((f[0] == '做量' and (變不是(str(要[5]).lower(), f[4]) or 變成是(str(要[5]).lower(), f[4])) for f in 事們)):
        那 = (str(要[5]).lower(), 看.提過[要[4]].字.lower().split()[-1], next((g for f, g in zip(事們, 改) if f is not g)))
        事們 = 改
    elif not (那 := _那種(要, 事們, 看)):
        return (事們, 要)
    樣, 名, 有 = 那
    from 事實_做量 import _單位
    同名 = lambda w: _單位(str(w).lower().split('·')[-1])[0] == _單位(名)[0]
    數 = lambda x: re.fullmatch('\\d+', str(x))
    弄了 = [f for f in 事們 if f is not 有 and 數(f[-1] if f[0] == '份' else f[6] if len(f) > 6 else '') and (f[0] == '做量' and 同名(f[5]) and (f[5].lower().split('·')[:-1] in ([], [樣])) and 變不是(樣, f[4]) or (f[0] == '份' and len(f) == 7 and (f[4] in 看.提過) and 同名(看.提過[f[4]].字.replace(' ', '·')) and (' ' not in f[5]) and 變不是(樣, f[5])))]
    if any((f[0] == '移轉' and f[3] == '外' and (f[5] in 看.提過) and (_單位(看.提過[f[5]].字.lower())[0] == _單位(名)[0]) and (f[1] in 看.源們) and 變不是(樣, 看.源們[f[1]][4]) for f in 事們)):
        raise 分不清(題目沒說(f'多出來的 {名} 是不是那些 {樣} 的，沒說'))
    多了 = [f for f in 事們 if f is not 有 and f[0] == '做量' and (len(f) > 6) and 數(f[6]) and 同名(f[5]) and 變成是(樣, f[4])]
    if 多了 and 數(有[5]) and (not 看.哪天(要)):
        看.弄完了 = {*getattr(看, '弄完了', ()), *(f[1] for f in [*弄了, *多了])}
        看.記下(f'{樣} {名}', '、'.join((f'{f[4]} {f[6]}' for f in 多了)) + f'：弄完就是 {樣} 的，加上去')
        新有 = [*有[:5], str(int(有[5]) + sum((int(f[6]) for f in 多了))), *有[6:]]
        事們, 有 = ([新有 if f is 有 else f for f in 事們 if not any((f is g for g in 多了))], 新有)
        if not 弄了:
            return (事們, ['量', *要[1:3], *有[3:5], 'x'] if 要[0] == '份' else 要)
    if not 弄了:
        return (事們, 要)
    if '第一次' in 看.問法 and len(事們) == len(弄了) + 1:
        看.弄完了 = {*getattr(看, '弄完了', ()), *(f[1] for f in 弄了)}
        return ([有], ['量', *要[1:3], *有[3:5], 'x'])
    if 看.哪天(要) or not 數(有[5]) or (len(弄了) > 1 and any((f[0] == '份' for f in 弄了))):
        raise 分不清(f'{樣} 的後來少了幾個，還不會看是哪一天的')
    減 = [f for f in 弄了 if f[2] == 有[2]]
    剩 = int(有[5]) - sum((int(f[6]) for f in 減))
    if 剩 < 0:
        raise 分不清(f'{樣} 的沒那麼多')
    出 = []
    for f in 事們:
        if f is 有 and 減:
            做了 = '、'.join((f"{(g[4] if g[0] == '做量' else g[5])} {g[6]}" for g in 減))
            看.記下(f'{樣} {名}', f'{做了}：弄完就不是 {樣} 的了，{有[5]} − {int(有[5]) - 剩}')
            出.append([*f[:5], str(剩), *f[6:]])
        elif any((f is g for g in 弄了)):
            if not any((f is g for g in 減)):
                出.append(['移轉', f'{f[1]}弄', f[2], 有[3], '外', 有[4], f[6]])
                看.抄來源(f, 出[-1], f[4] if f[0] == '做量' else f[5], '')
        else:
            出.append(f)
    看.弄完了 = {*getattr(看, '弄完了', ()), *(f[1] for f in 弄了)}
    return (出, ['量', *要[1:3], *有[3:5], 'x'] if 要[0] == '份' else 要)

def 樣子放前面(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) > 3 and (全 := re.fullmatch('(?:All (?:of )?(?:the|its|his|her|their) (?P<物>[a-z]+)|They) (?:were|are) (?:all )?(?P<樣>[a-z]+)\\.', 句們[1])):
        們 = [*re.finditer(f"\\b\\d+ (?={全['物'] or '[a-z]+s'}\\b)", 句們[0])]
        if len(們) == 1 and len(re.findall('\\d+', 句們[0])) == 1 and 會變的(全['樣']) and (全['樣'] not in ('on', 'off')) and ('They' not in 全[0] or ' all ' in 全[0] + 句們[0]):
            return ' '.join([句們[0][:們[0].end()] + 全['樣'] + ' ' + 句們[0][們[0].end():], *句們[2:]])
    m = re.fullmatch('There (?P<是>were|are) (?P<幾>\\d+) (?P<物>[a-z]+) (?P<樣>[a-z]+)\\.|(?P<幾二>\\d+) (?P<物二>[a-z]+) (?P<是二>were|are) (?P<樣二>[a-z]+)\\.', 句們[0]) if len(句們) > 2 else None
    if not m:
        return 題
    是, 幾, 物, 樣 = (m[k] or m[k + '二'] for k in ('是', '幾', '物', '樣'))
    return ' '.join([f'There {是} {幾} {樣} {物}.', *句們[1:]]) if 會變的(樣) and 樣 not in ('on', 'off') else 題
