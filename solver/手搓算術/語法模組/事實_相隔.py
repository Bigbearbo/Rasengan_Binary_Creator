# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 同名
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
        return {'無', '互相', '另一個', '走向', '同處', '靠近', '離開', '同向', *_問的, *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [p for p in 參[:2] if p != 代] if 代 in 參 else None

    def 哪個動作(self, 參, 角色):
        return str(參[2]).strip('"')

    def 補(self, 空, f, 看):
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
        事們 = _走向彼此(事們, 甲.主, 乙.主)
        向 = {f[6] for f in 事們 if f[0] == '相隔'} - {'無'}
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
    def _追(要, 起, 前們, 甲, 乙, 看):
        from 事實_做量 import _名, _單位
        過 = [f for f in 看.同問 if f[0] == '做量' and _單位(f[5])[0] == '時']
        if len(前們) != 1 or not 起 or (not (前 := next((t for t in (甲, 乙) if t.主 in 前們), None))) or {'領先', '落後'} & {*map(str, 要)}:
            return (None, '一開始誰在前面、前面多遠，沒說清楚')
        後 = 乙 if 前 is 甲 else 甲
        一時, 縮 = (f"({_名(後, '速')} - {_名(前, '速')})", 後.速[1] - 前.速[1])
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
        from 兩個在動 import 幾個的
        事 = 看表.事實們(行們)
        快們 = [f for f in 事 if f[0] == '做率']
        self.長單, self.時單 = ({幾個的(f[格]) for f in 快們} for 格 in (5, 6))
        return any((f[0] == '相隔' for f in 事))

    def 換問句(self, 問句):
        import 兩個在動 as 概
        問 = 問句.strip().rstrip('?')
        問 = re.sub('\\b(after|in) an? (?=[a-z]+$)', '\\1 1 ', 問)
        數們 = [x for x in 概._數們(問) if not (x[3] == '個' and x[2] == 2)]
        有 = lambda 類: re.search(f"(?i)\\b(?:{'|'.join(概.字(類))})\\b", 問)
        單 = re.search('(?i)\\bhow many ([a-z]+)', 問) or re.search('(?i)\\b(?:in|number of) ([a-z]+)(?: after (?:departure|starting|leaving))?$', 問)
        單 = 單[1] if 單 else ''
        if 有('問碰面') and (not 數們) and re.search('(?i)\\bhow (?:long|many|soon|much time)\\b|\\bwhat time\\b|\\bwhen\\b|\\btime\\b', 問):
            單 = 單 if 概._是時間(單) else '' if 單 else next(iter(self.時單)) if len(self.時單) == 1 else ''
            return [f'They meet after x {單}.'] if 單 and (not re.search('(?i)\\bwhat time\\b|^when\\b(?!.*(?:\\bhow\\b|\\bin (?:hours?|minutes?|seconds?)\\b))|\\bhow far\\b', 問)) else []
        遠 = [x for x in 數們 if x[3] == '長']
        if 有('問中間') and len(數們) == len(遠) == 1 and re.search('(?i)\\bhow (?:long|many|soon|much time)\\b', 問) and (not re.search('(?i)\\b(?:every|each|per|before|first|ahead|behind)\\b', 問)):
            單 = 單 if 概.是時間(單) else '' if 單 else next(iter(self.時單)) if len(self.時單) == 1 else ''
            return [f"They are {問[遠[0][0]:遠[0][1]].replace('-', ' ')} apart after x {單}."] if 單 else []
        久 = [x for x in 數們 if x[3] == '時']
        if not 有('問中間') or len(數們) != 1 or len(久) != 1 or re.search('(?i)\\b(?:every|each|per|before|first)\\b', 問):
            return []
        單 = 單 if 概._是長度(單) else '' if 單 and (not 概._是時間(單)) else next(iter(self.長單)) if len(self.長單) == 1 else ''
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
