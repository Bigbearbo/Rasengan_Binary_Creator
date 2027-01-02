# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 同名
import 螺旋語 as 語
from 事實種類 import 一種, 登記, 題目沒說
_問的 = ('碰面', '領先', '落後')

def _兩趟(事們, 看) -> tuple:
    from 事實_做量 import 配趟
    全 = 配趟([f for f in 事們 if not str(f[1]).endswith('.過了')], 看.角色)
    走 = [t for t in 全 if t.速 and t.速[0] == '長']
    if len(走) != 2 or 走[0].主 == 走[1].主:
        return (None, None, '每一個走多快，沒有剛好說兩個')
    if len(全) > 2 or any((t.量 or t.比 or t.週幾 or t.每個 for t in 走)):
        return (None, None, '有一個多走了一段、停過，或不是同時走，還不會算中間離多遠')
    return (*走, '')

def _一個走一個等(事們, 看) -> tuple:
    from 事實_做量 import 配趟
    import 文法部件
    走 = [t for t in 配趟(事們, 看.角色) if t.速 and t.速[0] == '長']
    走向 = [f for f in 事們 if f[0] == '相隔' and f[6] == '走向']
    if len(走) != 1 or len(走向) != 1 or 走向[0][3] != 走[0].主 or 走[0].量 or (not any((f[0] == '相隔' and {*f[3:5]} == {*走向[0][3:5]} and (f[6] == '無') for f in 事們))):
        return ()
    if any((f[0] == '做' and f[3] == 走向[0][4] and 文法部件.走動(看.原形(str(f[4]).strip('"'))) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
        return ()
    起, 因 = _起點(事們, 看)
    return () if 因 or not 起 else (起, f'段{走[0].號}速')

def _要隔(看) -> list:
    們 = [f for f in 看.同問 if f[0] == '相隔' and f[6] == '無' and re.fullmatch('\\d+(?:[./]\\d+)?', str(f[8]))]
    return 們 if len(們) == 1 and len(看.同問) == 1 else []

def _起點(事們, 看) -> tuple:
    from 事實_做量 import _單位
    們 = {F(0) if f[8] == '同處' else F(str(f[8])) * _單位(f[7])[1] for f in 事們 if f[0] == '相隔' and f[8] not in ('無', 'x')}
    if len(們) > 1:
        return (None, '一開始離多遠，說了兩種')
    在走 = {f[3] for f in 事們 if f[0] == '做率'}
    們 = 們 or {F(str(f[6])) * _單位(f[5])[1] for f in 事們 if f[0] == '離' and {*f[3:5]} == 在走 and re.fullmatch('[\\d./]+', str(f[6]))}
    if not 們:
        們 = {F(str(f[6])) * _單位(f[5])[1] for f in 事們 if f[0] == '尺寸' and f[4] == '實長' and (f[6] != 'x')}
    return (們.pop(), '') if len(們) == 1 else (None, '')

def _走向彼此(事們: list, 甲, 乙) -> list:
    走向 = {f[3]: f[4] for f in 事們 if f[0] == '相隔' and f[6] == '走向'}
    if {*走向} != {甲, 乙} or not all((往 in ('另一個', 對) for 往, 對 in ((走向[甲], 乙), (走向[乙], 甲)))):
        return 事們
    return [[*f[:6], '靠近', *f[7:]] if f[0] == '相隔' and f[6] == '走向' else f for f in 事們]

def _各朝一邊(事們: list, 甲, 乙) -> list:
    from 概念.相隔 import 字
    朝 = {f[3]: str(f[4]).lower().removesuffix('ward') for f in 事們 if f[0] == '相隔' and f[6] == '朝'}
    別的 = [f for f in 事們 if f[0] != '相隔' or f[6] != '朝']
    if {*朝} != {甲, 乙}:
        return 別的
    向 = '同向' if 朝[甲] == 朝[乙] else '離開' if 字('對面')[朝[甲]] == 朝[乙] else ''
    樣 = next((f for f in 事們 if f[0] == '相隔' and f[6] == '朝'))
    return [*別的, [*樣[:4], '互相', 樣[5], 向, '無', '無']] if 向 else 別的

def _落在後面(事們: list, 兩趟, 看) -> list:
    出 = []
    for f in 事們:
        別 = [t.主 for t in 兩趟 if t.主 != f[3]]
        出.append([*f[:3], 別[0], '無', f[5], '領先', *f[7:]] if f[0] == '相隔' and f[6] == '落後' and (f[8] not in ('無', 'x', '同處')) and (len(別) == 1) else f)
    return 出

def _第幾次(看) -> int:
    import 數詞
    問 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '').lower().rstrip('?').split()
    if 'again' in 問:
        return 0
    return next((數詞.第幾[a] for a, b in zip(問, 問[1:]) if b == 'time' and a in 數詞.第幾), 1)

def _繞圈(要, 向: set, 事們: list, 甲, 乙, 看) -> tuple:
    from 事實_做量 import 叫名, 單位
    from 概念.相隔 import 字
    圈 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '長' and (f[6] != 'x') and (f[3] in 看.提過) and {*看.提過[f[3]].字.lower().split()} & {*字('繞圈')}]
    同處 = any((f[0] == '相隔' and f[8] == '同處' for f in 事們))
    if len(圈) != 1 or 向 not in ({'離開'}, {'同向'}) or 看.同問 or (not 同處) or (not (次 := _第幾次(看))):
        return ()
    if 向 == {'同向'} and 甲.速[1] == 乙.速[1]:
        return (None, 題目沒說('一樣快，不會再碰面'))
    快, 慢 = (叫名(t, '速') for t in sorted((甲, 乙), key=lambda t: -t.速[1]))
    一時 = f"({快} {('+' if 向 == {'離開'} else '-')} {慢})"
    return (f'{次} * {F(str(圈[0][6])) * 單位(圈[0][5])[1]} / {一時} / ({單位(要[-2])[1]})', '')

def _早走的(f, 兩趟):
    from 事實_做量 import 換成
    if f[0] != '相隔' or f[6] != '領先' or f[8] in ('無', 'x', '同處') or (not (時 := 換成(str(f[7]).rstrip('s')))) or (時[0] != '時'):
        return f
    前 = next((t for t in 兩趟 if t.主 == f[3]), None)
    return f if 前 is None else [*f[:7], 'meter', str(F(str(f[8])) * 時[1] * 前.速[1] / 換成('meter')[1]), *f[9:]]

@登記
class 相隔(一種):
    跟著時間變 = True
    也問 = ('做量',)
    名, 看同問, 分單複, 整句歸我, 重播欄 = ('相隔', True, False, True, ('甲', '乙', '動', '方向', '單位', '值'))

    def 可寫(self, 文們):
        return {'無', '互相', '另一個', '走向', '從', '朝', '同處', '靠近', '離開', '同向', *_問的, *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [p for p in 參[:2] if p != 代] if 代 in 參 else None

    def 哪個動作(self, 參, 角色):
        return str(參[2]).strip('"')

    def 補(self, 空, f, 看):
        if 空['缺'] == '數' and 空['原字'].split('@')[0].lower() in ('a', 'an'):
            return ('1', '一個')
        if 空['代號'] != f[3]:
            return super().補(空, f, 看)
        前 = [g for g in 看.帳.事實 if g[0] == '相隔' and g[1] != f[1]]
        們 = [*dict.fromkeys((看.換(x, 看.帳.填) for g in 前 for x in g[3:5] if x not in ('互相', '無', '另一個')))]
        們 = 們 or [*dict.fromkeys((看.換(g[3], 看.帳.填) for g in 看.帳.事實 if g[0] == '做率'))]
        if any((g[4] == '互相' for g in 前)) and len(們) == 1 or len(們) == 2:
            return ('+'.join(們), '前面在動的那兩個')
        return None if 們 else ('無', '前面還沒說是哪兩個，後面每個多快那幾句才說')

    def 變成(self, f, 看):
        return [f]

    def 用得到同問(self, 要, 同問, 看):
        return 要[0] == '相隔'

    def 接手(self, 要, 事們, 看):
        from 事實_做量 import _單位
        from 概念.相隔 import 字
        if 要[0] == '做量' and _單位(要[5])[0] == '時' and _要隔(看):
            return True
        return 要[0] == '做量' and 看.原形(str(要[4]).split('·')[0]) in (*字('碰面'), *字('追上')) and (_單位(要[5])[0] == '時') and any((f[0] == '相隔' for f in 事們))

    def 找(self, 要, 事們, 看):
        隔 = _要隔(看) if 要[0] == '做量' else []
        要 = [*要[:3], *要[3:5], '碰面', *要[5:]] if 要[0] == '做量' else 要
        from 事實_做量 import _名, _單位
        if '碰面' in 要 and (not 隔) and (單 := _一個走一個等(事們, 看)):
            return (f'{單[0]} / {單[1]} / ({_單位(要[-2])[1]})', '')
        甲, 乙, 因 = _兩趟(事們, 看)
        if 因:
            return (None, 因)
        從 = {f[3]: (f[4], f[8]) for f in 事們 if f[0] == '相隔' and f[6] == '從'}
        事們 = _走向彼此([f for f in _各朝一邊(事們, 甲.主, 乙.主) if f[0] != '相隔' or f[6] != '從'], 甲.主, 乙.主)
        if (晚們 := [f for f in 事們 if f[0] == '相隔' and f[6] == '落後' and (_單位(f[7])[0] == '時') and (f[8] not in ('無', 'x'))]):
            return self._晚出發的(要, 晚們, 甲, 乙, 事們, 從, 看)
        事們 = _落在後面(事們, (甲, 乙), 看)
        向 = {f[6] for f in 事們 if f[0] == '相隔'} - {'無'}
        if '碰面' in 要 and (繞 := _繞圈(要, 向, 事們, 甲, 乙, 看)):
            return 繞
        if '碰面' in 要 and _第幾次(看) != 1:
            return (None, '碰面以後又怎麼走，沒說清楚')
        事們 = [_早走的(f, (甲, 乙)) for f in 事們]
        起, 因 = _起點(事們, 看)
        前們 = {f[3] for f in 事們 if f[0] == '相隔' and f[6] == '領先'}
        if 前們 and 向 <= {'領先', '同向'}:
            return self._追(要, 起, 前們, 甲, 乙, 看)
        if len(向) != 1 or 因 or 向 & {*_問的}:
            return (None, 因 or '往同一邊、反方向，還是往對方走，沒說清楚')
        向 = 向.pop()
        if 向 == '同向' and 起:
            return (None, '一開始誰在前面，沒說')
        if 起 is None and 向 == '靠近':
            return (None, 題目沒說('一開始離多遠，沒說'))
        if 起 is None:
            看.記下('一開始在同一個地方', '往哪裡走、多快都說了，只差從哪裡出發沒寫')
            起 = F(0)
        過 = [f for f in 看.同問 if f[0] == '做量' and _單位(f[5])[0] == '時']
        快 = [_名(t, '速') for t in sorted((甲, 乙), key=lambda t: -t.速[1])]
        一時 = f"({快[0]} {('-' if 向 == '同向' else '+')} {快[1]})"
        if '碰面' in 要:
            if 隔 and 向 in ('靠近', '離開'):
                要到 = F(str(隔[0][8])) * _單位(隔[0][7])[1]
                差 = 起 - 要到 if 向 == '靠近' else 要到 - 起
                return (f'{差} / {一時} / ({_單位(要[-2])[1]})', '') if 差 >= 0 else (None, 題目沒說(f'照這樣走，中間不會是 {隔[0][8]}'))
            if 過 or 看.同問:
                return (None, '問什麼時候碰面，又說了別的時間')
            if 向 == '走向':
                return (None, '是不是兩個都走向對方，說得不夠清楚')
            if 向 != '靠近':
                return (None, 題目沒說('照這樣走，兩個不會碰面'))
            return (f'{起} / {一時} / ({_單位(要[-2])[1]})', '')
        if len(過) != 1 or len(看.同問) != 1:
            return (None, '走了多久以後，沒說')
        快的 = max((甲, 乙), key=lambda t: t.速[1]).主
        if '領先' in 要 and (向 != '同向' or (要[3] != 快的 and (not (要[3] not in (甲.主, 乙.主) and re.match('(?:fast|quick)er\\b', 看.叫(要[3])))))):
            return (None, '問的那一個不是走在前面的')
        if '落後' in 要 and (向 != '同向' or 要[3] not in (甲.主, 乙.主) or 要[3] == 快的):
            return (None, '問的那一個不是落在後面的')
        久 = F(str(過[0][6])) * _單位(過[0][5])[1]
        if 向 == '靠近' and 久 * (甲.速[1] + 乙.速[1]) > 起:
            return (None, '那時候已經碰過面了，碰面以後怎麼走沒說')
        遠 = f'{起} - {一時} * {久}' if 向 == '靠近' else f'{起} + {一時} * {久}' if 起 else f'{一時} * {久}'
        return (f'({遠}) / ({_單位(要[-2])[1]})', '')

    def 沒算到(self, f, 要, 看):
        return f'{看.叫(f[3])} 走掉的那兩個，這裡沒有從原來的地方減掉' if 要[0] not in (self.名, '做量', '做率') and f[4] == '互相' and (f[3] in 要 or any((isinstance(x, str) and x in 看.提過 and (同名.底名(看.叫(x)) == 同名.底名(看.叫(f[3]))) for x in 要[3:]))) else None

    @staticmethod
    def _晚出發的(要, 晚們, 甲, 乙, 事們, 從, 看):
        from 事實_做量 import 叫名, 單位
        from 概念.相隔 import 從先走的算, 從出發的地方
        後 = next((t for t in (甲, 乙) if t.主 == 晚們[0][3]), None)
        if len(晚們) != 1 or not 後:
            return (None, '誰晚出發，說得不夠清楚')
        前 = 乙 if 後 is 甲 else 甲
        if not re.fullmatch('[\\d./]+', str(晚們[0][8])):
            return (None, '晚多久出發，沒讀到是多少')
        等 = F(str(晚們[0][8])) * 單位(晚們[0][7])[1]
        向 = {'靠近' if f[6] == '走向' and f[3] == 後.主 and (f[4] in ('另一個', 前.主, 從.get(前.主, ('無',))[0])) else f[6] for f in 事們 if f[0] == '相隔'} - {'無', '落後'}
        起, 因 = _起點([f for f in 事們 if f[6:7] != ['落後']], 看)
        原問 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
        從前 = 從先走的算(原問, 看.叫(前.主), 看.叫(後.主))
        過 = [f for f in 看.同問 if f[0] == '做量' and 單位(f[5])[0] == '時']
        if 因 or 從前 is None:
            return (None, 因 or '從誰出發開始算，沒說清楚')
        if 後.主 in 從 and 向 != {'靠近'} and ((從.get(前.主) or 從[後.主])[0] != 從[後.主][0]) or (前.主 not in 從 and 從.get(後.主, ('', '同處'))[1] != '同處'):
            return (None, '兩個是不是從同一個地方出發，沒說')
        先遠, 往對方 = (f"{叫名(前, '速')} * {等}", 向 == {'靠近'})
        if '碰面' in 要:
            if 看.同問 or 向 - {'同向', '靠近'} or (往對方 and (not 起)) or (not 往對方 and 起):
                return (None, '一開始離多遠、往哪邊走，說得不夠清楚')
            縮 = 甲.速[1] + 乙.速[1] if 往對方 else 後.速[1] - 前.速[1]
            if 縮 <= 0:
                return (None, 題目沒說('後面那個沒有比較快，追不上'))
            if 往對方 and 起 < 前.速[1] * 等:
                return (None, 題目沒說('晚的那個還沒出發，就已經走過了'))
            久 = f"({起} - {先遠}) / ({叫名(前, '速')} + {叫名(後, '速')})" if 往對方 else f"{先遠} / ({叫名(後, '速')} - {叫名(前, '速')})"
            if 要[-2] == '無' or 單位(要[-2])[0] == '長':
                if not 從出發的地方(原問, {w for 地, _ in 從.values() for w in 看.叫(地).lower().split()}):
                    return (None, '離哪裡多遠，問的不是出發的地方')
                倍 = {單位(f[5])[1] for f in 事們 if f[0] == '做率' and 單位(f[5])[0] == '長'} if 要[-2] == '無' else {單位(要[-2])[1]}
                return (f"{叫名(後, '速')} * ({久}) / ({倍.pop()})", '') if len(倍) == 1 and (not 往對方) else (None, '離哪裡多遠，說得不夠清楚')
            return (f"({久}{(f' + {等}' if 從前 else '')}) / ({單位(要[-2])[1]})", '')
        if len(過) != 1 or len(看.同問) != 1 or (not 向 <= {'同向', '靠近', '離開'}) or (len(向) != 1) or (往對方 and (not 起)) or (not 往對方 and 起):
            return (None, '走了多久以後、往哪邊走，沒說清楚')
        久 = F(str(過[0][6])) * 單位(過[0][5])[1]
        先, 晚 = (久, 久 - 等) if 從前 else (久 + 等, 久)
        if 晚 < 0:
            return (None, 題目沒說('那時候晚的那個還沒出發'))
        先走, 晚走 = (f"{叫名(前, '速')} * {先}", f"{叫名(後, '速')} * {晚}")
        差 = 前.速[1] * 先 - 後.速[1] * 晚
        if 往對方 and 起 < 前.速[1] * 先 + 後.速[1] * 晚:
            return (None, '那時候已經碰過面了，碰面以後怎麼走沒說')
        if {'領先', '落後'} & {*map(str, 要)}:
            return (None, '晚出發又問誰在前面，還不會')
        遠 = f'{起} - {先走} - {晚走}' if 往對方 else f'{先走} + {晚走}' if 向 == {'離開'} else f'{先走} - {晚走}' if 差 >= 0 else f'{晚走} - {先走}'
        return (f'({遠}) / ({單位(要[-2])[1]})', '')

    @staticmethod
    def _追(要, 起, 前們, 甲, 乙, 看):
        from 事實_做量 import _名, _單位
        過 = [f for f in 看.同問 if f[0] == '做量' and _單位(f[5])[0] == '時']
        if len(前們) != 1 or not 起 or (not (前 := next((t for t in (甲, 乙) if t.主 in 前們), None))) or {'領先', '落後'} & {*map(str, 要)}:
            return (None, '一開始誰在前面、前面多遠，沒說清楚')
        後 = 乙 if 前 is 甲 else 甲
        一時, 縮 = (f"({_名(後, '速')} - {_名(前, '速')})", 後.速[1] - 前.速[1])
        if '碰面' in 要 and _單位(要[-2])[0] == '長':
            原問 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
            走的 = re.search('\\b(?:does|did|will|must|do) (?P<誰>.+?) (?:travel|go|run|walk|drive|ride|cover|swim|fly|cycle|have to)\\b', 原問)
            誰們 = [t for t in (前, 後) if 走的 and 看.叫(t.主).lower() == re.sub('^(?:the|a) ', '', 走的['誰'].lower())]
            if len(誰們) != 1 or 縮 <= 0 or 看.同問:
                return (None, '誰走了多遠，沒認出來' if 縮 > 0 else 題目沒說('後面那個沒有比較快，追不上'))
            return (f"{_名(誰們[0], '速')} * ({起} / {一時}) / ({_單位(要[-2])[1]})", '')
        if '碰面' in 要:
            return (f'{起} / {一時} / ({_單位(要[-2])[1]})', '') if 縮 > 0 and (not 看.同問) else (None, '問什麼時候追上，又說了別的時間' if 看.同問 else 題目沒說('後面那個沒有比較快，追不上'))
        if len(過) != 1 or len(看.同問) != 1:
            return (None, '走了多久以後，沒說')
        久 = F(str(過[0][6])) * _單位(過[0][5])[1]
        遠 = f'{起} - {一時} * {久}' if 縮 >= 0 else f"{起} + ({_名(前, '速')} - {_名(後, '速')}) * {久}"
        return (f'({遠}) / ({_單位(要[-2])[1]})' if 起 >= 縮 * 久 else f'({一時} * {久} - {起}) / ({_單位(要[-2])[1]})', '')

    def 算用到(self, 字, 問句, 要):
        return 要[0] == '相隔' and 字.lower() in ('two', '2')

    def 有得問(self, 行們):
        import 看表
        from 兩個在動 import 幾個的, 是時間
        事 = 看表.事實們(行們)
        快們 = [f for f in 事 if f[0] == '做率']
        self.長單, self.時單 = ({幾個的(f[格]) for f in 快們} for 格 in (5, 6))
        self.一先一後 = any((f[0] == '相隔' and f[6] == '落後' and 是時間(幾個的(f[7])) for f in 事))
        return any((f[0] == '相隔' and f[6] not in ('從', '朝') for f in 事))

    def 換問句(self, 問句):
        import 兩個在動 as 概
        問 = 問句.strip().rstrip('?')
        問 = re.sub('\\b(after|in) an? (?=[a-z]+$)', '\\1 1 ', 問)
        數們 = [x for x in 概._數們(問) if not (x[3] == '個' and x[2] == 2)]
        有 = lambda 類: re.search(f"(?i)\\b(?:{'|'.join(概.字(類))})\\b", 問)
        單 = re.search('(?i)\\bhow many ([a-z]+)', 問) or re.search('(?i)\\b(?:in|number of) ([a-z]+)(?: after (?:departure|starting|leaving))?$', 問)
        單 = 單[1] if 單 else ''
        if 有('問碰面') and (not 數們) and re.search('(?i)\\bhow (?:far|many)\\b.*\\b(?:from|(?:when|before|until|by the time|to)\\b.*\\b(?:catch|overtake|reach|meet)[a-z]*)\\b', 問) and (not 概.是時間(單)):
            單 = 單 if 概.是長度(單) else next(iter(self.長單)) if len(self.長單) == 1 else ''
            return [f'They meet x {單} from the start.'] if 單 else []
        if 有('問碰面') and (not 數們) and re.search('(?i)\\bhow (?:long|many|soon|much time)\\b|\\bwhat time\\b|\\bwhen\\b|\\btime\\b', 問):
            單 = 單 if 概.是時間(單) else '' if 單 else next(iter(self.時單)) if len(self.時單) == 1 else ''
            return [f'They meet after x {單}.'] if 單 and (not re.search('(?i)\\bwhat time\\b|^when\\b(?!.*(?:\\bhow\\b|\\bin (?:hours?|minutes?|seconds?)\\b))|\\bhow far\\b', 問)) else []
        遠 = [x for x in 數們 if x[3] == '長']
        if 有('問中間') and len(數們) == len(遠) == 1 and re.search('(?i)\\bhow (?:long|many|soon|much time)\\b', 問) and (not re.search('(?i)\\b(?:every|each|per|before|first|ahead|behind)\\b', 問)):
            單 = 單 if 概.是時間(單) else '' if 單 else next(iter(self.時單)) if len(self.時單) == 1 else ''
            return [f"They are {問[遠[0][0]:遠[0][1]].replace('-', ' ')} apart after x {單}."] if 單 else []
        久 = [x for x in 數們 if x[3] == '時']
        if not 有('問中間') or len(數們) != 1 or len(久) != 1 or re.search('(?i)\\b(?:every|each|per|before)\\b' if self.一先一後 else '(?i)\\b(?:every|each|per|before|first)\\b', 問):
            return []
        單 = 單 if 概.是長度(單) else '' if 單 and (not 概.是時間(單)) else next(iter(self.長單)) if len(self.長單) == 1 else ''
        if not 單:
            return []
        時 = f"after {問[久[0][0]:久[0][1]].replace('-', ' ')}"
        前後 = 'behind' if 有('在後面') else 'ahead' if 有('在前面') or 有('走得比較遠') else ''
        if not 前後:
            return [f'They are x {單} apart {時}.']
        m = re.search('(?i)\\b(?:is|will|was|would|does|did|has) (?P<誰>(?:the )?[a-z]+(?: [A-Z]\\b)?(?: (?!be\\b|ahead\\b|behind\\b|after\\b|in\\b|of\\b|get\\b|gone\\b|run\\b|than\\b|travel|walk|drive)[a-z]+)?)\\b', 問)
        return [f"{m['誰'][0].upper()}{m['誰'][1:]} is x {單} {前後} {時}."] if m else []

    def 入簿(self, 號, t, 參, 簿):
        return
