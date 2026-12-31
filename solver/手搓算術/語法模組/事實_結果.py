# -*- coding: utf-8 -*-
import re
from fractions import Fraction
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 登記, 題目沒說

def _一項(f, 看):
    項 = _讀一項(f, 看)
    if 項 is None or 項[0] not in 看.提過:
        return 項
    import 詞形
    名 = lambda x: 詞形.單(看.叫(x).lower())
    同名的 = [x for x in 看.提過 if 名(x) == 名(項[0])]
    return (同名的[0] if any((看.叫(x)[:1].isupper() for x in 同名的)) else 項[0], *項[1:])

def _讀一項(f, 看):
    from 常識 import 結果
    換 = lambda x: 看.換(x, 看.帳.填)
    if f[0] == '移轉':
        誰 = 換(f[4]) if 換(f[4]) in 看.提過 else 換(f[3])
        動, 物 = (看.原形(看.動詞(f).split('·')[0]), 看.叫(換(f[5])).split(' of ')[0] if 換(f[5]) in 看.提過 else '')
    elif f[0] == '份' and (not 性質(f)):
        誰, 動, 物 = (換(f[3]), 看.原形(str(f[5]).strip('"').split()[0]), 看.叫(換(f[4])) if 換(f[4]) in 看.提過 else '')
        if 結果.原字(動) in 結果.對錯字():
            動, 物 = ('answer', f'{物}·{結果.原字(動)}')
    elif f[0] == '取分':
        誰, 動, 物 = (換(f[3]) if 換(f[3]) in 看.提過 else 換(f[4]), 看.原形(看.動詞(f).split('·')[0]), 看.叫(換(f[5])) if 換(f[5]) in 看.提過 else '')
    elif f[0] == '做量':
        誰, 動, 物 = (換(f[3]), 看.原形(f[4].split('·')[0]), str(換(f[5])).split('·of·')[0])
    elif f[0] == '量' and 換(f[4]) in 看.提過 and (們 := 結果.哪一種名詞(看.叫(換(f[4])))):
        return (換(f[3]), 們, str(f[5]))
    else:
        return None
    們 = 結果.哪一種(動, 物) or (f[0] == '做量' and [x for x in 結果.哪一種名詞(物) if x[1] != '平手'])
    數 = str(換(f[6]))
    if f[0] == '取分' and 數 == '1':
        from 基本.查 import 用處的字
        數 = '其餘' if any((字.lower().split()[-1] in 用處的字('其餘') for 格, _, 字 in 看.文們(f) if 格 == '值')) else '1/1'
    return (誰, 們, 數) if 們 else None

def 項們(要, 看):
    from 常識 import 結果
    問 = _一項(要, 看)
    if 問 is None and 要[0] == '量' and (str(要[5]) == 'x') and (看.換(要[4], 看.帳.填) in 看.提過) and (('考題', '全部') in 結果.哪一種('answer', 看.叫(看.換(要[4], 看.帳.填)))):
        人們 = {項[0] for f in 看.帳.事實 if f[1] != 要[1] and (項 := _一項(f, 看))}
        問 = (人們.pop(), [('考題', '全部')], 'x') if len(人們) == 1 else None
    if 問 is None and 要[0] == '量' and (str(要[5]) == 'x') and (看.換(要[4], 看.帳.填) in 看.提過):
        問的 = _問做幾次(要, 看)
        人們 = {項[0] for f in 看.帳.事實 if f[1] != 要[1] and (項 := _一項(f, 看)) and (項[0] not in ('那裡', '外'))} if 問的 else ()
        問 = (next(iter(人們)), 問的, 'x') if len(人們) == 1 else None
    if 問 and 問[0] in ('那裡', '外') and (len((人們 := {項[0] for f in 看.帳.事實 if f[1] != 要[1] and (項 := _一項(f, 看)) and (項[0] not in ('那裡', '外'))})) == 1):
        問 = (人們.pop(), *問[1:])
    if 問 is None or 問[2] != 'x':
        return None
    知 = [(f, 項) for f in 看.帳.事實 if f[1] != 要[1] and (項 := _一項(f, 看)) and (項[0] == 問[0]) and (項[2] != '其餘')]
    for 事, 樣 in 問[1]:
        卡, 有 = (結果.表()['事'][事], {})
        同 = [(f, 樣2, 項[2]) for f, 項 in 知 for 事2, 樣2 in 項[1] if 事2 == 事]
        原同 = [*同]
        for f, 樣2, 數 in 同:
            有[樣2] = (數, f[1])
        手上 = [f for f in 看.帳.事實 if f[0] == '量' and str(f[5]) != 'x' and (('全部',) == tuple((x for _, x in 結果.哪一種(卡['全部'][0], 看.叫(看.換(f[4], 看.帳.填)) if 看.換(f[4], 看.帳.填) in 看.提過 else '無') if _ == 事)))]
        if 手上 and 事 == '考題' and (len(手上) == 1) and ('全部' not in 有):
            有['全部'] = (str(手上[0][5]), 手上[0][1])
            同.append((手上.pop(), '全部', 有['全部'][0]))
        if any(('/' in 數 for 數, _ in 有.values())) and '全部' in 有 and 有['全部'][0].isdigit():
            有 = {樣2: (str(Fraction(數) * int(有['全部'][0])) if '/' in 數 and 樣2 != '全部' else 數, 號) for 樣2, (數, 號) in 有.items()}
        if len(有) != len(同) and (們 := [(f, 數) for f, 樣2, 數 in 同 if 樣2 == '全部']) and (len(同) - len(們) == len(有) - 1) and _不同天([f for f, _ in 們], 看) and all((數.isdigit() for _, 數 in 們)):
            有['全部'] = (str(sum((int(數) for _, 數 in 們))), '+'.join((f[1] for f, _ in 們)))
            同 = [*有]
        if 樣 in 有 and (樣 != '全部' or sum((樣2 == '全部' for _, 樣2, _ in 原同)) == 1) and ('全部' in 有) and (not 手上) and (len(有) == len(同)) and all((數.isdigit() and int(數) <= int(有['全部'][0]) for 數, _ in 有.values())):
            return (事, 樣, 有)
        全天 = {d for f, 樣2, _ in 原同 if 樣2 == '全部' for d in 看.哪天(f)}
        if any((樣2 != '全部' and (d := {*看.哪天(f)}) and (d != 全天) for f, 樣2, _ in 原同)) and 全天 and (樣 not in 有):
            return (事, '天對不上', 有)
        if 手上 or len(有) != len(同) or 樣 in 有 or any((not 數.isdigit() for 數, _ in 有.values())):
            continue
        if '全部' in 有 and len(有) > 1 or (樣 == '全部' and {*卡['一定有']} <= {*有}):
            return (事, 樣, 有)
    return None

def _少一種(要, 看) -> bool:
    if 要[0] != '量' or str(要[5]) != 'x' or (not (問的 := _問做幾次(要, 看))):
        return False
    知 = [項 for f in 看.帳.事實 if f[1] != 要[1] and (項 := _一項(f, 看)) and (項[0] not in ('那裡', '外'))]
    return len({項[0] for 項 in 知}) == 1 and all((樣 != '全部' for 項 in 知 for 事, 樣 in 項[1] if (事, '全部') in 問的))

def _問做幾次(要, 看) -> list:
    from 常識 import 結果
    if 看.換(要[4], 看.帳.填) not in 看.提過:
        return []
    return [x for 格, _, 字 in 看.文們(要) if 格 == '依' for x in 結果.哪一種(看.原形(字.lower()), 看.叫(看.換(要[4], 看.帳.填))) if x[1] == '全部']

def _不同天(們: list, 看) -> bool:
    已算 = set()
    for f in 們:
        本筆 = {日 for 段 in 看.哪天(f) for 日 in 段.split('＋') if 日}
        if not 本筆 or 已算 & 本筆:
            return False
        已算.update(本筆)
    return bool(已算)

def _說了沒別的(看) -> bool:
    字們 = {w.lower() for f in 看.帳.事實 for _, _, 字 in 看.文們(f) for w in 字.split()} | {w.lower().strip('.,') for d in 語.取欄(看.帳.行們, '拆') for w in d['原句'].split()}
    return bool(字們 & {'rest', 'remaining', 'others', 'ties', 'draws', 'tied', 'tie'})

def 算進去了(f, 要, 看) -> bool:
    if 要[0] == '目標' and 做成幾次(看.換(要[3], 看.帳.填), 要[6], 要[4], 看):
        return _一項(f, 看) is not None
    return bool((好 := 項們(要, 看)) and f[1] in {x for _, 號 in 好[2].values() for x in 號.split('+')})

def 換成幾次(f, 看):
    項 = _一項(f, 看)
    if not 項 or f[0] != '取分' or (not re.fullmatch('\\d+/\\d+', 項[2])) or all((樣 == '全部' for _, 樣 in 項[1])):
        return None
    全 = {項2[2] for g in 看.帳.事實 if g[1] != f[1] and 'x' not in map(str, g) and (項2 := _一項(g, 看)) and (項2[0] == 項[0]) and any((事 == 事2 and 樣2 == '全部' for 事, _ in 項[1] for 事2, 樣2 in 項2[1]))}
    if len(全) != 1 or not (n := 全.pop()).isdigit() or (幾 := (Fraction(項[2]) * int(n))).denominator != 1:
        return None
    新 = ['做量', *f[1:3], 項[0], 看.動詞(f).split('·')[0], 看.叫(看.換(f[5], 看.帳.填)), str(幾)]
    看.抄來源(f, 新, 看.動詞(f).split('·')[0])
    return 新

def 同一邊(甲: str, 乙: str) -> bool:
    from 常識 import 結果
    return any((結果.原字(str(甲)) in 們 and 結果.原字(str(乙)) in 們 for 樣, 們 in 結果.表()['事']['考題']['結果'].items() if 樣 in ('對', '錯')))

def 要的樣(做: str, 物, 看) -> set:
    from 常識 import 結果
    物 = 看.叫(物) if 物 in 看.提過 else ''
    if 做 == '有':
        return {*結果.哪一種名詞(物)}
    return {x for x in 結果.哪一種(*(('answer', f'{物} {做}') if 同一邊(做, 做) else (看.原形(str(做).strip('"')), 物))) if x[1] != '全部'}

def 做成幾次(誰, 做: str, 物, 看) -> str:
    要的 = 要的樣(做, 物, 看)
    們 = [項[2] for f in 看.帳.事實 if 'x' not in map(str, f) and (項 := _一項(f, 看)) and (項[0] == 誰) and 要的 & {*項[1]}]
    return ' + '.join(們) if 要的 and 們 and all((x.isdigit() for x in 們)) else ''

@登記
class 結果(一種):
    名 = '結果'

    def 接手(self, 要, 事們, 看):
        return 項們(要, 看) is not None or _少一種(要, 看)

    def 找(self, 要, 事們, 看):
        from 常識 import 結果 as 果
        if 項們(要, 看) is None:
            raise 分不清(題目沒說('還有一種結果是幾次沒說，不知道一共幾次'))
        事, 問, 有 = 項們(要, 看)
        if 問 == '天對不上':
            raise 分不清(題目沒說('說的不是同一天，那天一共幾次沒說'))
        數 = {k: Fraction(v) for k, (v, _) in 有.items()}
        if 問 in 有:
            return (str(數[問]), '')
        if 問 == '全部':
            return (str(sum(數.values())), '')
        卡 = 果.表()['事'][事]
        if (三 := 卡.get('要說')) and 三 not in 有 and (問 in 卡['一定有']) and (not _說了沒別的(看)):
            raise 分不清(題目沒說(f'有沒有{三}，沒說'))
        if (剩 := (數['全部'] - sum((v for k, v in 數.items() if k != '全部')))) < 0:
            raise 分不清(題目沒說('每一種加起來比全部還多，題目的數兜不攏'))
        if (缺 := [k for k in 果.表()['事'][事]['一定有'] if k not in 有 and k != 問]):
            raise 分不清(題目沒說(f"{'、'.join(缺)}的有幾個，沒說"))
        for 沒 in [k for k in 果.表()['事'][事]['結果'] if k not in 有 and k != 問]:
            看.記下(f'沒有{沒}的', '題目沒提到')
        return (str(剩), '')
