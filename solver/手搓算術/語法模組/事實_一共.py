# -*- coding: utf-8 -*-
import re
from 事實種類 import 一種, 分不清, 性質, 登記, 題目沒說
from 基本.查 import 用處的字

def 新未知(號: str) -> str:
    return f"k{97000 + int(re.search('[0-9]+', 號)[0])}"

def 說的那些(看):
    if not hasattr(看, '一共記'):
        看.一共記 = _找(看)
    return 看.一共記

def 從誰到誰(主: str, 動: str) -> tuple:
    import 移轉字
    return (主, '外') if 移轉字.得失(動) == '失' else ('外', 主)

def _找(看):
    全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if not {'x', '-x'} & {str(x) for x in g}]
    數 = lambda v: re.fullmatch('\\d+(?:\\.\\d+)?', str(v))
    全 = [當比物(g, 看) or g for g in 全]
    比 = [g for g in 全 if g[0] == '比物' and g[3] in 看.帳.提過]
    進 = [g for g in 全 if g[0] == '移轉' and '外' in g[3:5] and (not any((isinstance(x, list) and x[0] == '性質' for x in g)))]
    if len(比) == 1 and __import__('事實_比物').再差(比[0]) and (not 性質(比[0]).get('事')):
        return None
    if len(比) == 1:
        比 = 比[0]
        主, 動, 種們 = (比[3], 看.原形(性質(比).get('事', '')), 比[4:6])
        份 = [(f'{比[1]}.甲', 比[4]), (f'{比[1]}.乙', 比[5])]
        if any((數(g[-1] if g[0] == '量' else g[6]) for g in 全 if g[0] in (('移轉', '量') if 動 else ('量',)) and any((x in 種們 for x in g[3:6])))):
            return None
    elif not 比 and (not 進) and (手上 := _手上幾種(全, 看)):
        return 手上
    elif not 比 and any((re.fullmatch('k\\d+', str(g[6])) for g in 進)):
        空 = next((g for g in 進 if re.fullmatch('k\\d+', str(g[6]))))
        比, 主, 動 = (None, 空[4] if 空[3] == '外' else 空[3], 看.動詞(空))
    else:
        return None

    def 算得到(物, 種們) -> bool:
        return 物 not in 種們 and all((any((g[0] == '率' and g[4] == 種 and 看.算是(物, g[5]) for g in 全)) or 看.算是(物, 種) or _硬幣(看, 種, 物) for 種 in 種們))
    同 = [g for g in 進 if 主 in g[3:5] and 看.動詞(g) == 動]
    候 = [(g, g[3], g[4]) for g in 全 if g[0] == '一共'] + [(g, g[4], g[5]) for g in 全 if g[0] == '量' and (g[3] == '那裡' or (not 動 and g[3] == 主 and (g[2] == 比[2])))] + [(g, g[6], g[7]) for g in 全 if g[0] == '量值' and (g[4] == 主 or (g[3] in 看.帳.提過 and 看.帳.提過[g[3]].字 in 用處的字('全部')))] + [(g, g[5], g[6]) for g in 同]
    if 比 and 動:
        種字 = {看.叫(x).lower() for x in 種們}
        候 += [(g, _總稱(g[5], 種們, 看), g[6]) for g in 全 if g[0] == '做量' and g[3] == 主 and (看.原形(g[4]) == 動) and (g[5].lower() not in 種字)]
        候 = [x for x in 候 if x[1]]
    出 = []
    for g, 物, 值 in 候:
        另 = 性質(g).get('另一種') if g[0] == '一共' else None
        if 另 and (not (比 and 看.原形(性質(g).get('事', '')) == 動 and any((同字(另, x, 看) for x in 種們)) and any((x == 物 or 同字(看.叫(物), x, 看) for x in 種們)))):
            continue
        這 = 份 if 比 else [(x[1], x[5]) for x in 同 if x is not g]
        if 數(值) and len(這) > 1 and (g[0] == '一共' and 比 or 算得到(物, [種 for _, 種 in 這])):
            出.append((g, 物, 值, 這, 比, 全))
    return 出[0] if len(出) == 1 else None

def _手上幾種(全: list, 看):
    全 = [g for g in 全 if not (g[0] == '做' and g[-1] == '無')]
    有 = [g for g in 全 if g[0] == '量' and g[4] in 看.提過]
    知道 = {g[4] for g in 有 if re.fullmatch('\\d+', str(g[5]))}
    有 = [g for g in 有 if not (re.fullmatch('k\\d+', str(g[5])) and g[4] in 知道)]
    全 = [g for g in 全 if g[0] != '量' or g in 有]
    沒說 = [g for g in 有 if re.fullmatch('k\\d+', str(g[5]))]
    if len(沒說) != 1 or len(有) != len(全):
        return None
    主 = 沒說[0][3]
    候 = [t for t in 有 if t[3] in (主, '那裡') and re.fullmatch('\\d+', str(t[5])) and (t[4] != 沒說[0][4]) and 看.算是(t[4], 沒說[0][4])]
    if len(候) != 1:
        return None
    種 = [g for g in 有 if g[3] == 主 and g is not 候[0] and 看.算是(候[0][4], g[4])]
    if len(種) < 2 or len({g[4] for g in 種}) != len(種) or any((g[3] != 主 and g is not 候[0] for g in 有)) or any((a is not b and 看.算是(a[4], b[4]) for a in 種 for b in 種)):
        return None
    import 事實_份
    for i, a in enumerate(種):
        for b in 種[:i]:
            if not 事實_份.不會重疊(看.叫(a[4]), 看.叫(b[4])):
                raise 分不清(題目沒說(f'{看.叫(b[4])} 和 {看.叫(a[4])} 會不會是同一個，沒說'))
    return (候[0], 候[0][4], 候[0][5], [(g[1], g[4]) for g in 種], None, 全)

def 同字(字: str, 號: str, 看) -> bool:
    import 詞形
    單 = lambda w: ' '.join([*w.split()[:-1], 詞形.幹(w.split()[-1]) or w.split()[-1]])
    return 單(str(字).strip('"').replace('·', ' ').lower()) == 單(看.叫(號).lower())

def _總稱(字: str, 種們, 看):
    return next((h for h in 看.提過 if 同字(字, h, 看) and all((看.算是(h, x) for x in 種們))), None)

def 做那件事的(看, 動: str):
    們 = {h for g in 看.帳.事實 if g[0] == '一共' and 看.原形(性質(g).get('事', '')) == 看.原形(動) and 性質(g).get('動手') for h in 看.帳.提過 if 同字(性質(g)['動手'], h, 看)}
    return (們.pop(), '剛說它做了這件事') if len(們) == 1 else None

def 當比物(f, 看):
    if f[0] != '比做量' or not (底 := 性質(f).get('底物')) or f[3] != f[5]:
        return None
    甲, 乙 = (next((h for h in 看.帳.提過 if 同字(x, h, 看)), None) for x in (f[6], 底))
    return ['比物', *f[1:4], 甲, 乙, *f[7:9], ['性質', '事', f'"{f[4]}"']] if 甲 and 乙 else None

def 是做的(看, 比) -> bool:
    import 移轉字
    動 = 性質(比).get('事')
    做過 = any((g[0] == '做量' and g[3] == 比[3] and (看.原形(g[4]) == 看.原形(動 or '')) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實)))
    return bool(動) and (做過 or 移轉字.得失(看.原形(動)) not in ('得', '失'))

def 各做幾個(看, 比, 們) -> list:
    from fractions import Fraction as F
    from 事實_比較 import 化
    主, 甲, 乙, 型, 值 = 比[3:8]
    型, 值 = 化(型, 值)
    if 型 not in ('倍', '差') or not re.fullmatch('-?[\\d./]+', str(值)):
        return []
    值, 動 = (F(str(值)), 性質(比)['事'])
    做 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '做量' and g[3] == 主 and (看.原形(g[4]) == 看.原形(動)) and re.fullmatch('[\\d./]+', str(g[6]))]
    有甲, 有乙 = ([F(str(g[6])) for g in 做 if 同字(g[5], x, 看)] for x in (甲, 乙))
    from 事實_比物 import 再差
    再 = F(再差(比) or 0)
    if 再 and len(有甲) + len(有乙) != 1:
        return []
    有甲 = [n - 再 for n in 有甲]
    if len(有甲) + len(有乙) == 1:
        b = 有乙[0] if 有乙 else 有甲[0] / 值 if 型 == '倍' else 有甲[0] - 值
    elif 們 and (not 有甲) and (not 有乙):
        fa, fb = (1, 1) if 們[0][0] == '一共' and 性質(們[0]).get('另一種') else (F(一個裡面(看, 們[5], x, 們[1])) for x in (甲, 乙))
        全 = F(str(們[2]))
        b = 全 / (值 * fa + fb) if 型 == '倍' else (全 - 值 * fa) / (fa + fb)
    else:
        return []
    a = (b * 值 if 型 == '倍' else b + 值) + 再
    if b < 0 or a < 0 or b.denominator != 1 or (a.denominator != 1):
        return []
    出 = []
    for 尾, 物, n, 有 in (('甲', 甲, a, 有甲), ('乙', 乙, b, 有乙)):
        if not 有:
            出.append(['做量', f'{比[1]}.{尾}', 比[2], 主, 動, 看.叫(物).replace(' ', '·'), str(n)])
            看.抄來源(比, 出[-1], '做')
    return 出

def 改成一共(f, 看) -> list | None:
    if 看.問 or not (們 := 說的那些(看)) or 們[0][1] != f[1]:
        return None
    g, 物, 值, 份, 比, 全 = 們
    if 比 and 是做的(看, 比):
        return []
    兩種 = g[0] == '一共' and 性質(g).get('另一種')
    新 = ['一共', *f[1:3], 物, 值, ['份們', *(f"⟨{號}⟩*{('1' if 兩種 else 一個裡面(看, 全, 種, 物))}" for 號, 種 in 份)]]
    看.抄來源(f, 新, '一共')
    return [新]

def _硬幣(看, 種: str, 物: str):
    import 換成問的單位
    return 換成問的單位.倍(看.叫(種), 看.叫(物)) if 看.提過[物].類 == '錢' else None

def 一個裡面(看, 全: list, 種: str, 物: str):
    率 = [g for g in 全 if g[0] == '率' and g[4] == 種 and 看.算是(物, g[5])]
    if len(率) == 1 and re.fullmatch('\\d+(?:\\.\\d+)?', str(率[0][6])):
        return str(率[0][6])
    if not 率 and (幣 := _硬幣(看, 種, 物)):
        return str(幣)
    if not 率 and 看.算是(物, 種):
        return '1'
    raise 分不清(題目沒說(f'一個 {看.叫(種)} 有幾個 {看.叫(物)}，沒說'))

def 動手的(動: str, 看) -> str:
    們 = {h for g in 看.帳.事實 if g[0] == '一共' and 看.原形(性質(g).get('事', '')) == 看.原形(動) and 性質(g).get('動手') for h in 看.帳.提過 if 同字(性質(g)['動手'], h, 看)}
    return 們.pop() if len(們) == 1 else ''

def 兩種各做幾個(比, 看) -> list:
    from fractions import Fraction as F
    from 事實_比較 import 化
    底 = 性質(比).get('底物', '').strip('"')
    if not 底 or 比[3] != 比[5]:
        return []
    import 詞形
    單 = lambda w: 詞形.幹((w := str(w).strip('"').replace('·', ' ').lower())) or w
    們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '一共' and 看.原形(性質(g).get('事', '')) == 看.原形(比[4]) and (g[3] in 看.提過) and 性質(g).get('另一種') and ({單(看.叫(g[3])), 單(性質(g)['另一種'])} == {單(比[6]), 單(底)})]
    型, 值 = 化(*比[7:9])
    if len(們) != 1 or not re.fullmatch('-?[\\d./]+', str(值)):
        return []
    全, 值 = (F(str(們[0][4])), F(str(值)))
    b = 全 / (值 + 1) if 型 == '倍' else (全 - 值) / 2
    a = 全 - b
    if min(a, b) < 0 or a.denominator != 1 or b.denominator != 1:
        return []
    return [['做量', f'{比[1]}.{尾}', 比[2], 比[3], 比[4], str(物).replace(' ', '·'), str(n)] for 尾, 物, n in (('甲', 比[6], a), ('乙', 底, b))]

def 另一種幾個(f, 看) -> list | None:
    from fractions import Fraction as F
    另, 動 = (性質(f).get('另一種'), 看.原形(性質(f).get('事', '')))
    if not 另 or f[3] not in 看.提過 or (not re.fullmatch('[\\d.]+', str(f[4]))):
        return None
    名 = {w: str(w).strip('"') for w in (看.叫(f[3]), 另)}
    們 = [(g, w) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('做量', '移轉') and re.fullmatch('[\\d.]+', str(g[6])) and ((看.原形(g[4]) if g[0] == '做量' else 看.動詞(g)) == 動) for w in 名 if 同字(w, next((h for h in 看.提過 if h == g[5] or 同字(g[5], h, 看)), f[3]), 看)]
    if len(們) != 1 or F(們[0][0][6]) > F(f[4]):
        return None
    g, 說的 = 們[0]
    別 = next((名[w] for w in 名 if w != 說的))
    號 = next((h for h in 看.提過 if 同字(別, h, 看)), None)
    if 號 is None:
        return None
    新 = [g[0], f'{f[1]}.另', *g[2:5], 看.叫(號).replace(' ', '·') if g[0] == '做量' else 號, str(F(f[4]) - F(g[6])), *g[7:]]
    看.抄來源(g, 新, 看.角色(g))
    return [新]

@登記
class 一共(一種):
    名 = '一共'

    def 帳格(self, 參):
        return []

    def 沒算到(self, f, 要, 看):
        return None if 說的那些(看) or any((兩種各做幾個(看.換(g, 看.帳.填), 看) for g in 看.帳.事實 if g[0] == '比做量')) or 另一種幾個(看.換(f, 看.帳.填), 看) else f'「一共 {f[4]}」說的是前面哪些，沒接上'

    def 變成(self, f, 看):
        return [f] if any((isinstance(x, list) and x[0] == '份們' for x in f)) else 改成一共(f, 看) or 另一種幾個(f, 看) or [f]

    def 入簿(self, 號, t, 參, 簿):
        份們 = next((x[1:] for x in 參 if isinstance(x, list) and x[0] == '份們'), None)
        if 份們 is None:
            return
        名們 = []
        for 份 in 份們:
            那筆, 幾 = 份.split('*')
            名們.append(簿.未知('份'))
            簿.寫('比較', None, t, 名們[-1], 簿.值(那筆), '個', '倍', 簿.值(幾))
        簿.寫('加總', 號, t, 簿.值(參[1]), 名們)
