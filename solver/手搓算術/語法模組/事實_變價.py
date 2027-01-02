# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本.查 import 動作是
from fractions import Fraction as F
import 螺旋語 as 語
import 問哪個價
from 事實種類 import 一種, 分不清, 性質, 拿, 攤, 登記

def _先後(f):
    return tuple((int(x) for x in re.findall('\\d+', f[1])))

def _先於(g, f) -> bool:
    if _先後(g)[0] == _先後(f)[0] and '過後' in 性質(g) and ('過後' not in 性質(f)):
        return True
    if _先後(g)[0] == _先後(f)[0] and g[2] != f[2] and re.fullmatch('t\\d+', g[2]) and re.fullmatch('t\\d+', f[2]):
        return int(g[2][1:]) < int(f[2][1:])
    return _先後(g) < _先後(f)

def _字面(x) -> bool:
    return bool(re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(x)))

def _都(看):
    們 = [看.換(f, 看.帳.填) for f in 看.帳.事實]
    價的 = {f[3] for f in 們 if f[0] in ('價', '變價')} | {f[4] for f in 們 if f[0] == '率' and _是錢(f[5], 看)}
    量的 = {f[3] for f in 們 if f[0] in ('量值', '尺寸')}
    們 = _論斤(_併名(們, 看), 看)
    向 = {'升': '多成', '降': '少成'}
    return [['變價', *f[1:4], 向[f[5]], f[8]] if f[0] == '升降' and f[3] in 價的 - 量的 and (f[6] == '成') and (f[5] in 向) else f for f in 們]

def 算得進(f, 看) -> bool:
    return any((g[1] == f[1] and g[0] == '變價' for g in _都(看)))

def _併名(們: list, 看) -> list:
    價的 = [(f[4] if f[0] == '率' else f[3], f) for f in 們 if f[0] in ('價', '變價') or (f[0] == '率' and _是錢(f[5], 看))]
    名們 = list(dict.fromkeys((o for o, _ in 價的 if not str(o).startswith('空'))))
    換 = {}
    for i, o in enumerate(名們):
        長 = [p for p in 名們 if 看.叫(p).lower().endswith(' ' + 看.叫(o).lower())]
        if len(長) == 1 and 長[0] in 名們[:i] and all((f[0] == '變價' or (f[0] == '價' and {'那時', '何時'} & {*性質(f)}) for p, f in 價的 if p == o)):
            換[o] = 長[0]
    return [[*f[:3], 換[f[3]], *f[4:]] if f[0] in ('價', '變價') and f[3] in 換 else f for f in 們]

def _論斤(們: list, 看) -> list:
    import 事實_率
    買的 = {f[5] for f in 們 if f[0] == '移轉' and f[3] == '外' and (' of ' in 看.叫(f[5]))}
    價們 = [f for f in 們 if f[0] == '率' and _是錢(f[5], 看) and (f[4] in 看.提過) and (看.提過[f[4]].類 == '單位') and (' of ' not in 看.叫(f[4]))]
    if len(買的) != 1 or len({f[4] for f in 價們}) != 1 or (not any((f[0] == '變價' for f in 們))):
        return 們
    斤, 貨 = (價們[0][4], next(iter(買的)))
    種們 = [w for f in 價們 if f[1] in 看.源們 for w in 拿('率').說的是哪種(f, 看, ())]
    if 看.叫(貨).lower().split(' of ')[0] not in (看.叫(斤).lower(), 看.叫(斤).lower() + 's') or any((事實_率._說的是它(看.叫(貨), w) is not True for w in 種們)):
        return 們
    return [[*f[:4], 貨, *f[5:]] if f[0] == '率' and f[4] == 斤 else [*f[:3], 貨, *f[4:]] if f[0] in ('價', '變價') and f[3] == 斤 else f for f in 們]

def 有價的(看) -> list:
    們 = _都(看)
    return list(dict.fromkeys((x for f in 們 for x in ([f[3]] if f[0] in ('價', '變價') else [f[4]] if f[0] == '率' and _是錢(f[5], 看) else []) if not str(x).startswith('空'))))

def _問的(看):
    return next((f for f in _都(看) if {'x', '-x'} & {*攤(f)}), None)

def _是錢(o, 看) -> bool:
    return 看.叫(o).lower().rstrip('·多') in ('dollar', 'dollars', '$', 'cent', 'cents', '元', '塊錢', '圓')

def _標價(f, 看):
    if f[0] == '價':
        return (f[3], f[4], 性質(f).get('那時', ''))
    if f[0] == '率' and _是錢(f[5], 看):
        return (f[4], f[6], '')
    return None
_低 = {'lower', 'less', 'cheaper', 'below', 'fewer', 'decrease', 'drop', 'fall', 'decreased', 'dropped', 'fallen'}
_高 = {'higher', 'more', 'above', 'expensive', 'greater', 'increase', 'rise', 'increased', 'risen', 'over'}
_頭尾的字 = {'original', 'originally', 'initial', 'initially', 'first', 'starting', 'beginning', 'start', 'before', 'final', 'finally', 'new', 'now', 'current', 'currently', 'old', 'previous', 'regular', 'sale', 'overall', 'end'}
_不相干 = {'how', 'much', 'many', 'dollars', 'dollar', 'money', 'is', 'was', 'did', 'does', 'do', 'the', 'its', 'it', 'than', 'at', 'of', 'by', 'what', 'between', 'and', 'in', 'to', 'with', 'compared', 'from', 'price', 'prices', 'cost', 'costs', 'value', 'a', 'an', 'total', 'be', 'amount', 'difference', 'change', 'changed', 'after', 'both', 'changes', 'used'}

def _跟原來差(問句: str) -> list:
    字們 = re.findall("[a-z%']+", re.sub('(?i)\\b(?:before|after|following) (?:the|this|that|its|any|an?) (?:[a-z]+ )*?(?:increase|decrease|rise|drop|fall|raise|cut|change|reduction)\\b', '', 問句).lower())
    向 = {'低' if w in _低 else '高' for w in 字們 if w in _低 | _高}
    差 = bool({'difference', 'change', 'changed'} & {*字們}) and (not 向)
    別的 = {w for w in 字們 if w not in _低 | _高 | _頭尾的字 | _不相干}
    if not 問句.strip().endswith('?') or 字們[:1] not in (['how'], ['what'], ['by'], ['compared']) or (not ({'much', 'many'} & {*字們} or 差)) or (len(向) > 1) or (not (向 or 差)) or (not {*_頭尾的字, 'change', 'changed'} & {*字們}) or (len(別的) > 1) or ({'percent', 'percentage', '%', 'times', 'fraction'} & {*字們}) or ('how many' in 問句.lower() and 'dollar' not in 問句.lower()):
        return []
    return [f"The price {('increases' if 向 == {'高'} else 'decreases')} by x dollars."]

def _不是同一份(看) -> str:
    from 概念.價錢 import 字表
    按期, 價名 = ({*字表()['按期付的']}, {*字表()['價名']})
    字 = lambda 句們: {w.lower().removesuffix('s') if w.lower().removesuffix('s') in 按期 else w.lower() for s in 句們 for w in re.findall('[A-Za-z]+', str(s))}
    if not 看.前:
        return ''
    這, 前 = (字([看.句]), 字(看.前))
    if (甲 := (這 & 按期)) and (not 甲 & 前):
        return f"說的是 {'、'.join(sorted(甲))}，前面沒講過" if any((str(x).startswith(('(率 ', '(價 ')) for x in 看.前)) else ''
    if not 這 & 按期 and 這 & 價名 and (not 這 & {'it', 'its'}) and 前 & 按期 and (not 前 & 價名):
        return '說的是東西的價錢，前面講的是薪水、房租'
    return ''

class _價類(一種):

    def 變成(self, f, 看):
        return [f] if 看.問 else []

    def 補(self, 空, f, 看):
        if 空['缺'] != '東西' or 空['代號'] != f[3]:
            return None
        if (因 := _不是同一份(看)):
            return (None, 因)
        們 = []
        for g in _都(看):
            o = g[3] if g[0] == '變價' else (_標價(g, 看) or [None])[0]
            if o and (not str(o).startswith('空')) and (o not in 們):
                們.append(o)
        if len(們) == 1:
            if 'x' in 攤(f) and any((g[0] == '移轉' and g[5] == 們[0] and (g[4] != '外') and (g[6] != '1') and (看.動詞(g) in 動作是('買')) for g in _都(看))):
                return (None, '問的是一個的價錢，還是買的全部，沒說')
            問 = next((d['原問句'].lower() for d in 語.取欄(看.帳.行們, '問法')), '')
            if 'x' in 攤(f) and 們[0] in 看.提過 and (看.提過[們[0]].類 in ('單位', '時間')) and (看.提過[們[0]].字.lower() not in 問):
                return (None, '問的是一個的價錢，還是買的全部，沒說')
            return (們[0], '講過價錢的只有這一樣')
        if not 們:
            return ('那樣東西', '只說 the price，還沒說過別的東西')
        return (None, '誰的價錢沒說清楚')

    def 沒算到(self, f, 要, 看):
        if 要[0] == '量' and (not _是錢(要[4], 看)) and (not any((g[0] in ('移轉', '取分') and any((isinstance(x, str) and x in 看.提過 and _是錢(x, 看) for x in g[3:6])) for g in _都(看)))):
            return None
        if f[0] == '價' and 要[0] in ('率', '價', '價比') and _哪一筆(f[3], [*(g for g in _都(看) if g[0] == '價比' and 'x' not in g), *([要] if 要[0] == '價比' else [])], 看):
            return None
        return None if self.接手(要, [], 看) else '價錢漲跌、打折讀懂了，這樣問還不會算'
    說過的 = ()

    def 有得問(self, 行們):
        import 看表
        self.說過的 = 看表.事實們(行們)
        return any((f[0] in ('變價', '價') for f in self.說過的))

    def 換問句(self, 問句):
        import 事實_升降
        from 概念.價錢 import 字表
        問句 = re.sub(' before (?:the |any |its )?(?:sale|discount|reduction|increase|markdown|markup|price (?:drop|cut|increase|change))s?\\?$', '?', 問句.strip()) if re.search('(?i)\\b(?:original|regular|initial|old|usual)\\b', 問句) else 問句
        if (m := re.fullmatch('What (is|was) (?:its|the) ((?:[a-z]+ )?price)( now)?\\?', 問句.strip())):
            return [f"The {m[2]} {m[1]} x{m[3] or ''}."]
        if (m := re.fullmatch(f"What (is|was) ((?:the|his|her|its|their|[A-Z][a-z]+'s) (?:[a-z]+ )?(?:{'|'.join(字表()['按期付的'])}))( now)?\\?", 問句.strip())):
            return [f"{m[2][0].upper()}{m[2][1:]} {m[1]} x{m[3] or ''}."]
        if (m := re.fullmatch(f"How much (is|was) ((?:the|his|her|its|their|[A-Z][a-z]+'s) (?:[a-z]+ )*?(?:{'|'.join((w for w in (*字表()['價名'], *字表()['按期付的']) if w.isascii()))}))( now| today)?(?: in dollars)?\\?", 問句.strip())):
            return [f"{m[2][0].upper()}{m[2][1:]} {m[1]} x dollars{m[3] or ''}."]
        變 = [re.sub('^(?:It|They) (?=[a-z]+ (?:up |down )?by x percent\\.$)', 'The price ', x) for x in 事實_升降.說出方向(事實_升降.換變多少(問句, 'dollars'), self.說過的)]
        return _跟原來差(問句) or 變 or 問哪個價.換句(問句)

    def 接手(self, 要, 事們, 看):
        if 要[0] == '價' and 拿('升降')._問它(要, 看) is not None:
            return False
        if 要[0] == '價' and 拿('價比').接手(要, 事們, 看):
            return False
        問 = _問的(看)
        if not 問 or not (問[0] == '價' or any((f[0] in ('變價', '價') for f in _都(看)))):
            return False
        if 問[0] == '總價' and 問[5] == 'x' and any((f[0] == '變價' for f in _都(看))):
            return True
        return bool(問[0] == '變價' or ((標 := _標價(問, 看)) and 標[1] == 'x') or self._問付(問, 看) or self._問剩錢(問, 看) or self._問省(問, 看) or self._問幾個的價(問, 看))

    @staticmethod
    def _問幾個的價(問, 看):
        return _問幾個(問, 看) if any((f[0] in ('變價', '價') for f in _都(看))) else None

    @staticmethod
    def _問付(問, 看) -> bool:
        return 問[0] == '移轉' and 問[4] == '外' and (問[6] == 'x') and _是錢(問[5], 看) and (看.動詞(問) in 動作是('付錢'))

    @staticmethod
    def _問省(問, 看) -> bool:
        return 問[0] == '移轉' and 問[3] == '外' and (問[6] == 'x') and _是錢(問[5], 看) and (看.動詞(問) == 'save') and any((f[0] == '變價' for f in _都(看))) and (not any((看.動詞(f) == 'save' or any((格 == '依' and 看.原形(w) == 'save' for 格, _, w in 看.文們(f))) for f in 看.帳.事實 if f[1] in 看.源們 and (not {'x', '-x'} & {*攤(f)}))))

    @staticmethod
    def _省多少(問, 們, 看) -> str:
        買們 = [f for f in 們 if f[0] == '移轉' and f[3] == '外' and (not _是錢(f[5], 看)) and (看.動詞(f) in 動作是('買'))]
        別的 = [f for f in 們 if f[0] in ('移轉', '取分', '找錢') and f not in 買們]
        便宜的 = {f[3] for f in 們 if f[0] == '變價'}
        if 別的 or any((f[4] != 問[4] for f in 買們)) or len(買們) > 1 or (買們 and 便宜的 != {買們[0][5]}) or (not 買們 and len(便宜的) != 1):
            raise 分不清('省的是哪幾樣，沒說清楚')
        物, 幾 = (買們[0][5], 買們[0][6]) if 買們 else (next(iter(便宜的)), '1')
        變們, 知 = _價表(物, 們, 看)
        if not _字面(幾):
            raise 分不清('買幾個沒說')
        差 = F(幾) * (_算到(物, 0, 變們, 知, 看) - _算到(物, len(變們), 變們, 知, 看))
        if 差 < 0:
            raise 分不清('價錢是漲的，沒有省')
        return str(差)

    @staticmethod
    def _問變多少(問, 們, 看) -> str:
        物 = _本來叫(問[3], 們, 看)
        if str(物).startswith('空'):
            有 = {x[0] for f in 們 if (x := _標價(f, 看))}
            if len(有) != 1:
                raise 分不清('問的是哪一樣的價錢，沒說')
            物 = 有.pop()
        變們, 知 = _價表(物, 們, 看)
        原句 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
        頭尾 = bool(_跟原來差(原句))
        if len(變們) > 1 and (not 頭尾) or (not 變們 and len(知) < 2):
            raise 分不清('價錢變了不只一次，問哪一次沒說' if 變們 else '沒說價錢變過')
        前, 後 = (_算到(物, k, 變們, 知, 看) for k in (0, len(變們) if 頭尾 else 1)) if 變們 else (知[k] for k in sorted(知))
        差 = 後 - 前
        跌 = 問[4] == '少成' or 問[5] == '-x'
        if 問[4] != '差':
            if 前 <= 0:
                raise 分不清('原來的價錢不是正的')
            差 /= 前
        差 = abs(差) if 頭尾 and re.search('(?i)\\b(?:difference|change[sd]?)\\b', 原句) else -差 if 跌 else 差
        if 差 < 0:
            raise 分不清('問的方向跟題目說的相反')
        return str(差)

    def 找(self, 要, 事們, 看):
        問 = _問的(看)
        們 = _同一人的(問, [f for f in _都(看) if not {'x', '-x'} & {*攤(f)}], 看)
        if 問[0] == '變價':
            return (self._問變多少(問, 們, 看), '')
        if 問[0] == '總價':
            from 概念 import 漲跌
            if 漲跌.問哪次(next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')):
                raise 分不清('問的是哪一次以後的價錢，好幾樣加起來還不會')
            return (str(sum((_一共(物, F(幾), *_價表(物, 們, 看), 們, 看) for 幾, 物 in 問[3][1:]))), '')
        if self._問省(問, 看):
            return (self._省多少(問, 們, 看), '')
        if (幾個 := self._問幾個的價(問, 看)):
            變們, 知 = _價表(問[4], 們, 看)
            原句 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
            if 變們 and 問哪個價.問原價幾個(原句) == F(幾個[5]):
                return (str(F(幾個[5]) * _算到(問[4], 0, 變們, 知, 看)), '')
            if 變們 and re.search('(?i)\\b(?:was|were|did)\\b', 原句):
                raise 分不清('問的是漲跌之前還是之後的價錢，沒說')
            return (str(_一共(問[4], F(幾個[5]), 變們, 知, 們, 看)), '')
        if (標 := _標價(問, 看)):
            if str(標[0]).startswith('空'):
                有 = {x[0] for f in 們 if (x := _標價(f, 看))}
                if len(有) != 1:
                    raise 分不清('問的是哪一樣的價錢，沒說')
                標 = (*有, *標[1:])
            標 = (_本來叫(標[0], 們, 看), *標[1:])
            原句 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
            變們, 知 = _價表(標[0], 們, 看)
            if (天 := 性質(問).get('何時')):
                合 = [i + 1 for i, f in enumerate(變們) if _同天(f, 天)] + [sum((_先後(g) < _先後(f) for g in 變們)) for f in 們 if f[0] == '價' and f[3] == 標[0] and _同天(f, 天)]
                if not 合:
                    raise 分不清('那個時候的價錢，題目沒說')
                return (str(_算到(標[0], max(合), 變們, 知, 看)), '')
            if (標[2] == '過' or (not 標[2] and re.search('(?i)\\b(?:was|did)\\b', 原句))) and (變們 or len(知) > 1):
                raise 分不清('問的是漲跌之前還是之後的價錢，沒說')
            if not 變們 and 標[2] and (標[2] != '過') and (標[2] in ('原', '現')) and (not any((f[0] == '價' and f[3] == 標[0] and (性質(f).get('那時') == 標[2]) for f in 們))):
                raise 分不清('只說過一個價錢，沒說有沒有變')
            if 標[2] == '原' and any(('打折' in 性質(f) for f in 變們)) and (not any((性質(f).get('那時') if f[0] == '價' else _付掉的(f, 看) and any(('打折' in 性質(g) and _先於(g, f) for g in 變們)) or any(('過後' in 性質(g) and _先後(g)[0] == _先後(f)[0] for g in 變們)) for f in 們 if f[0] == '價' and f[3] == 標[0] or (f[0] == '率' and f[4] == 標[0])))):
                raise 分不清('題目給的是打折前還是打折後的價錢，沒說')
            值 = _算到(標[0], _第幾(標[2], 變們, len(變們)), 變們, 知, 看)
            if 問[0] in ('率', '價') and ' of ' in 看.叫(標[0]) and 拿('率').問那一批(問, 看.叫(標[0]), 看):
                買 = [f for f in 們 if f[0] == '移轉' and f[3] == '外' and (f[5] == 標[0])]
                if len(買) != 1 or not _字面(買[0][6]):
                    raise 分不清('買了幾次、幾磅，沒有剛好說一次')
                值 *= F(買[0][6])
            return (str(值), '')
        if self._問剩錢(問, 看):
            if 問[0] == '找錢':
                付們 = [f for f in 們 if f[0] == '找錢']
                if len(付們) != 1 or 付們[0][3] != 問[3] or (not _字面(付們[0][5])):
                    raise 分不清('付出去多少錢，沒有剛好說一次')
                起 = [['量', *付們[0][1:6]]]
            else:
                起 = [f for f in 們 if f[0] == '量' and f[3] == 問[3] and _是錢(f[4], 看)]
            買時 = [f for f in 們 if f[0] == '移轉' and f[4] == 問[3] and (f[3] == '外')]
            if len(起) != 1 or 起[0][3] != 問[3] or (not _字面(起[0][5])) or (問[0] == '量' and any((_先後(f) < _先後(起[0]) for f in 買時))):
                raise 分不清('本來有多少錢，沒有剛好說一次')
            進出 = [f for f in 們 if 問[0] == '量' and f[0] == '移轉' and (問[3] in f[3:5]) and (f[3] != f[4]) and _是錢(f[5], 看) and _字面(f[6]) and (看.動詞(f) not in 動作是('付錢')) and (_先後(f) > _先後(起[0]))]
            剩 = F(起[0][5]) + sum((F(f[6]) * (1 if f[4] == 問[3] else -1) for f in 進出))
            別的 = [f for f in 們 if f is not 起[0] and f[0] != '找錢' and (f not in 進出)]
            if 問[0] == '找錢' or any((f[0] in ('移轉', '取分') and 問[3] in f[3:5] for f in 別的)):
                剩 -= self._付了(問[3], 別的, 看)
            if 剩 < 0:
                raise 分不清('錢不夠付')
            return (str(剩), '')
        return (str(self._付了(問[3], 們, 看)), '')

    @staticmethod
    def _問剩錢(問, 看) -> bool:
        if not any((f[0] == '變價' for f in _都(看))):
            return False
        return 問[0] == '找錢' and 問[6] == 'x' or (問[0] == '量' and 問[5] == 'x' and _是錢(問[4], 看) and ('剩下' in 看.問法 or '剩下' in 看.角色(問)))

    @staticmethod
    def _付了(人, 們, 看) -> F:
        共 = F(0)
        動錢 = [f for f in 們 if f[0] in ('移轉', '取分') and 人 in f[3:5]]
        買們 = [f for f in 動錢 if f[0] == '移轉' and f[4] == 人 and (f[3] == '外') and (看.動詞(f) in 動作是('買'))]
        if not 動錢 and 們 and all((f[0] in ('率', '價', '變價') for f in 們)) and (len((樣 := {f[3] if f[0] == '變價' else f[4] if f[0] == '率' else f[3] for f in 們})) == 1):
            樣 = next(iter(樣))
            return _一共(樣, F(1), *_價表(樣, 們, 看), 們, 看)
        if not 買們 or len(買們) != len(動錢):
            raise 分不清('還買了什麼、付了什麼，沒有全部算得到')
        if (只有價 := next((f for f in 們 if f[0] == '價' and f[3] not in {g[5] for g in 買們} and (_先後(f)[0] in {_先後(g)[0] for g in 買們})), None)):
            raise 分不清(f'{看.叫(只有價[3])} 也寫在買的那一句，沒有算進去')
        if (漏 := next((g for g in 們 if g[0] == '變價' and g[3] not in {f[5] for f in 買們} and (not (len(買們) == 1 and _第二件(g, 買們[0][5], 看)))), None)):
            raise 分不清(f'{看.叫(漏[3])} 打折、漲跌了，還不會算進付的錢')
        for f in 買們:
            變們, 知 = _價表(f[5], 們, 看)
            k = _早於哪次(f, 變們, 看)
            if k is None and any(('打折' not in 性質(g) and _先後(g) > _先後(f) for g in 變們)):
                raise 分不清('買了以後才漲跌，還是買的時候就變了，沒說')
            if not _字面(f[6]):
                raise 分不清('買幾個沒說')
            共 += _一共(f[5], F(f[6]), 變們, 知, 們, 看) if k is None else F(f[6]) * _算到(f[5], k, 變們, 知, 看)
        return 共

def 早於漲跌(句: str, 動: str='') -> set:
    import 基本
    from 概念 import 價錢
    行 = 基本.讀(句) if re.search('(?i)\\bbefore\\b', 句) else []
    們 = {d['號'] for d in 語.取欄(行, '動') if not 動 or d['原形'] == 動}
    晚的 = {d['對誰'] for d in 語.取欄(行, '連') if d['怎麼連'] == '早於' and d['號'] in 們}
    晚的 |= {d['誰'] for d in 語.取欄(行, '角') if d['角色'] == '時' and d['依據'] == 'before' and (d['號'] in 們)}
    字 = [d['原形'].lower() for 種 in ('動', '詞') for d in 語.取欄(行, 種) if d['號'] in 晚的] + [d['修'].lower() for d in 語.取欄(行, '修') if d['號'] in 晚的]
    return {價錢.向(w, True) for w in 字} - {''}

def _早於哪次(買, 變們: list, 看):
    號 = str(_先後(買)[0])
    向 = 早於漲跌(next((d['原句'] for d in 語.取欄(看.帳.行們, '拆') if d['號'] == 號), ''), 看.動詞(買))
    if not 向:
        return None
    往 = lambda g: '漲' if g[4] == '多成' or (g[4] == '差' and (not str(g[5]).startswith('-'))) else '跌'
    合 = [i for i, g in enumerate(變們) if 往(g) in 向]
    if len(合) != 1:
        raise 分不清('說了是在漲跌以前買的，可是漲跌了好幾次，是哪一次沒說')
    return 合[0]

def _問幾個(問, 看):
    if 問[0] != '率' or 問[3] != 'x' or (not _是錢(問[5], 看)):
        return None
    幾們 = [f for f in _都(看) if f[0] == '量' and f[4] == 問[4] and (_先後(f)[0] == _先後(問)[0]) and _字面(f[5])]
    return 幾們[0] if len(幾們) == 1 else None

def _問幾個多少(問, 看):
    return F(件[5]) if (件 := _問幾個(問, 看)) else None

def _同一人的(問, 們: list, 看) -> list:

    def 誰(f):
        return next((m[1] for 格, _, w in 看.文們(f) if 格 == '物' and (m := re.match("([A-Z][a-z]+)'s ", w))), '')
    價的 = [f for f in 們 if f[0] in ('價', '變價')]
    if len({誰(f) for f in 價的} - {''}) + bool(誰(問) and 誰(問) not in {誰(f) for f in 價的}) < 2:
        return 們
    if not 誰(問) or any((not 誰(f) for f in 價的)):
        raise 分不清('好幾個人都有，說的是誰的，沒寫清楚')
    return [f for f in 們 if f not in 價的 or 誰(f) == 誰(問)]

def _同天(f, 天: str) -> bool:
    return 性質(f).get('何時', '').strip('"').lower() == 天.strip('"').lower()

def _本來叫(物, 們, 看):
    有 = {(x := _標價(f, 看))[0] if f[0] != '變價' else f[3] for f in 們 if f[0] == '變價' or _標價(f, 看)}
    if 物 in 有 or str(物).startswith('空'):
        return 物
    合 = [o for o in 有 if 看.叫(o).lower().endswith(' ' + 看.叫(物).lower())]
    return 合[0] if len(合) == 1 else 物

def _第二件(g, 物, 看) -> bool:
    頭, _, 名 = 看.叫(g[3]).lower().partition(' ')
    return 頭 == 'second' and (名 in ('item', 'one') or 看.叫(物).lower().split()[-1] == 名)

def _一共(物, 幾, 變們, 知, 們, 看) -> F:
    一個 = _算到(物, len(變們), 變們, 知, 看)
    二 = [g for g in 們 if g[0] == '變價' and _第二件(g, 物, 看)]
    if not 二:
        return 幾 * 一個
    if len(二) > 1 or 幾 not in (1, 2):
        raise 分不清('第二件便宜，買的不是 2 件，怎麼算沒說')
    return 一個 if 幾 == 1 else 一個 + _算到(物, len(變們) + 1, [*變們, [*二[0][:3], 物, *二[0][4:]]], 知, 看)

def _第幾(那時: str, 變們: list, 預設):
    if 那時 in ('原', '現'):
        return 0 if 那時 == '原' else len(變們)
    if 那時[1:] not in ('前', '後'):
        return 預設

    def 向(f):
        return '跌' if f[4] == '少成' or (f[4] == '差' and str(f[5]).startswith('-')) else '漲'
    合 = [i for i, f in enumerate(變們) if 那時[0] in ('變', 向(f))]
    if len(合) != 1:
        raise 分不清('問的是哪一次漲跌的前後，沒說清楚' if 合 else '沒說過有這樣漲跌')
    return 合[0] + (那時[1] == '後')

def _付掉的(f, 看) -> bool:
    句 = lambda g: g[1].split('.')[0]
    return f[0] == '率' and any((g[0] == '移轉' and 句(g) == 句(f) and (g[5] == f[5]) and (g[4] == '外') and 看.帳.填.get(g[3], g[3]).startswith('人') for g in 看.帳.事實))

def _價表(物, 們, 看) -> tuple:
    變們 = sorted((f for f in 們 if f[0] == '變價' and f[3] == 物), key=_先後)
    if not 變們:
        說們 = sorted(((_先後(f), 標, f) for f in 們 if (標 := _標價(f, 看)) and 標[0] == 物 and _字面(標[1])), key=lambda x: x[0])
        變們 = [['變價', f'S{後[0]}.0', f[2], 物, '差', '空補'] for (_, 甲, _), (後, 乙, f) in zip(說們, 說們[1:]) if 乙[2] == '現' and 甲[2] != '現' and (F(甲[1]) != F(乙[1]))][:1]
    知 = {}
    for f in 們:
        if (標 := _標價(f, 看)) and 標[0] == 物:
            if not _字面(標[1]):
                raise 分不清(f'{看.叫(物)} 的價錢不是一個數')
            if not 標[2] and 變們 and all(('打折' in 性質(g) and _先於(g, f) for g in 變們)) and _付掉的(f, 看):
                標 = (*標[:2], '現')
            if not 標[2] and any(('打折' in 性質(g) and _先於(g, f) and (not ('過後' in 性質(g) and _先後(g)[0] == _先後(f)[0])) for g in 變們)):
                raise 分不清('打折寫在前、價錢寫在後，那是打折前還是打折後的價錢，沒說')
            過了 = [g for g in 變們 if _先後(g)[0] <= _先後(f)[0]]
            if 標[2] == '現' and 變們 and (not 過了):
                raise 分不清('現在的價錢寫在漲跌前面，是漲跌之前還是之後，沒說')
            k = len(過了) if 標[2] == '現' and 過了 else _第幾(標[2], 變們, None) if 標[2] else sum((_先於(g, f) for g in 變們))
            if 知.setdefault(k, F(標[1])) != F(標[1]):
                raise 分不清(f'{看.叫(物)} 同一個時候說了兩個價錢')
    if not 知:
        raise 分不清(f'沒說 {看.叫(物)} 多少錢')
    return (變們, 知)

def _算到(物, 終, 變們, 知, 看) -> F:
    時們, 段 = ([(F(1), F(0))], [0])
    for f in 變們:
        型, 值 = f[4:6]
        if not _字面(值):
            時們.append((F(1), F(0)))
            段.append(段[-1] + 1)
            continue
        段.append(段[-1])
        倍, 加 = 時們[-1]
        if 型 == '差':
            加 += F(值)
        else:
            成 = F(值) * (1 if 型 == '多成' else -1)
            倍, 加 = (倍 + 成, 加) if 性質(f).get('底') == '原' else (倍 * (1 + 成), 加 * (1 + 成))
        if 倍 < 0:
            raise 分不清('折扣超過了原價')
        時們.append((倍, 加))
    原們 = set()
    for k, v in 知.items():
        if 段[k] != 段[終]:
            continue
        倍, 加 = 時們[k]
        if 倍:
            原們.add((v - 加) / 倍)
        elif v != 加:
            raise 分不清('折完以後的價錢對不起來')
    if not 原們:
        if not 時們[終][0] and all((倍 or 加 >= 0 for (倍, 加), k in zip(時們, 段) if k == 段[終])):
            return 時們[終][1]
        raise 分不清('已知的價錢推不回原價')
    if len(原們) > 1:
        raise 分不清(f'{看.叫(物)} 的幾個價錢對不起來')
    原 = 原們.pop()
    if min((原 * 倍 + 加 for (倍, 加), k in zip(時們, 段) if k == 段[終])) < 0:
        raise 分不清('價錢變成負的')
    return 原 * 時們[終][0] + 時們[終][1]

@登記
class 變價(_價類):
    說每一個 = True
    名, 是事件, 整句歸我 = ('變價', True, True)
    也問 = ('率',)

    def 可寫(self, 文們):
        return {'多成', '少成', '差'}

@登記
class 價(_價類):
    說每一個 = True
    名, 整句歸我 = ('價', True)

def _哪一筆(o: str, 比們: list, 看) -> str:
    from 概念.價錢 import 字表
    幾筆 = dict.fromkeys((x for g in 比們 for x in g[3:5]))
    if o in 幾筆:
        return o
    叫 = 看.叫(o).lower() if o in 看.提過 and 看.提過[o].類 != '人' else ''
    主 = 叫.split()[0].removesuffix("'s") if "'s " in 叫 else ''
    別人的 = {d['代號'] for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '誰的' and (not d['值'].startswith('代詞 ')) and 主 and (d['值'].lower() != 主)}
    中 = [x for x in 幾筆 if x not in 別人的 and (叫.endswith(' ' + 看.叫(x).lower()) if 叫 else 看.叫(x).lower().split()[-1] in 字表()['按期付的'])]
    return 中[0] if len(中) == 1 else ''

def _合計的(全: list, 比們: list, 看) -> list:
    幾筆 = sorted({o for g in 比們 for o in g[3:5]})
    別筆 = {g[4] for g in 全 if g[0] == '率' and 看.角色(g) != '名目合計' and _是錢(g[5], 看)} - {*幾筆}
    return [['總價', *g[1:3], ['部', *(['1', o] for o in 幾筆)], g[5], g[3]] for g in 全 if g[0] == '率' and 看.角色(g) == '名目合計' and (not 別筆)]

def _總價推(全: list, 比們: list, 底) -> dict:
    from 事實_比較 import 化
    式, 動過 = ({底: (F(1), F(0))}, True)
    while 動過:
        動過 = False
        for g in 比們:
            甲, 乙, (型, 值) = (g[3], g[4], 化(*g[5:7]))
            v = F(值)
            if 型 == '倍' and (not v):
                raise 分不清('價錢的倍數為零')
            if 乙 in 式 and 甲 not in 式:
                倍, 加 = 式[乙]
                式[甲], 動過 = ((倍, 加 + v) if 型 == '差' else (倍 * v, 加 * v), True)
            elif 甲 in 式 and 乙 not in 式:
                倍, 加 = 式[甲]
                式[乙], 動過 = ((倍, 加 - v) if 型 == '差' else (倍 / v, 加 / v), True)
    解 = {}
    for g in 全:
        if g[0] != '總價' or not _字面(g[5]) or (not all((o in 式 and _字面(n) for n, o in g[3][1:]))):
            continue
        倍, 加 = (sum((F(n) * 式[o][k] for n, o in g[3][1:])) for k in (0, 1))
        if not 倍:
            if 加 != F(g[5]):
                raise 分不清('總價對不起來')
            continue
        if 解 and 解[底][1] != g[4]:
            raise 分不清('總價的錢不同')
        x = (F(g[5]) - 加) / 倍
        if 解 and 解[底][0] != x:
            raise 分不清('幾筆總價對不起來')
        解 = {o: (甲 * x + 乙, g[4]) for o, (甲, 乙) in 式.items()}
    for g in 比們:
        if g[3] in 解 and g[4] in 解:
            型, 值 = 化(*g[5:7])
            甲, 乙 = (解[g[3]][0], 解[g[4]][0])
            if 甲 != (乙 + F(值) if 型 == '差' else 乙 * F(值)):
                raise 分不清('比出的價錢對不起來')
    return 解

@登記
class 價比(一種):
    名, 是事件, 整句歸我 = ('價比', True, True)

    def 可寫(self, 文們):
        return {'差', '倍', '多成', '少成', '1'}
    也問 = ('率', '價')

    def 有得問(self, 行們):
        return any((x.startswith(('(價比', '(率')) for x in 行們))

    def 換問句(self, 問句):
        from 概念.比較 import 是名目
        if (m := re.fullmatch("(?:What|How much) (is|are|was|were) ((?:[a-z]+ |[A-Z][a-z]*(?:'s)? )*[a-z]+)\\?", 問句)) and 是名目(m[2]):
            return [f'{m[2][0].upper()}{m[2][1:]} {m[1]} x.']
        if (m := re.fullmatch('How much (more|less|higher|lower|greater) (is|are|was|were) (.+?) than (.+)\\?', 問句)) and 是名目(m[3]) and 是名目(m[4]):
            return [f"{m[3][0].upper()}{m[3][1:]} {m[2]} x dollars {('more' if m[1] in ('more', 'higher', 'greater') else 'less')} than {m[4]}."]
        return []

    @staticmethod
    def _價們(看, 要的) -> dict:
        from 事實_比較 import 化
        全 = _都(看)
        說的 = {}
        for g in 全:
            if g[0] == '率' and _是錢(g[5], 看) and _字面(g[6]):
                說的.setdefault(g[4], set()).add((F(g[6]), g[5]))
        比們 = [g for g in 全 if g[0] == '價比' and (not {'x', '-x'} & {*g})]
        錢們 = {g[5] for g in 全 if g[0] == '率' and _是錢(g[5], 看)} | {h for h, x in 看.提過.items() if x.類 == '錢'}
        for g in 全:
            if g[0] == '價' and len(g) == 5 and _字面(g[4]) and (len(錢們) == 1) and (o := _哪一筆(g[3], [*比們, ['', '', '', *要的]], 看)):
                說的.setdefault(o, set()).add((F(g[4]), *錢們))
        知 = {o: next(iter(v)) for o, v in 說的.items() if len(v) == 1}
        動過 = True
        while 動過:
            動過 = False
            for g in 比們:
                甲, 乙, (型, 值) = (g[3], g[4], 化(*g[5:7]))
                if 甲 == 乙 or not _字面(值) or (F(值) == 0 and 型 == '倍'):
                    raise 分不清('價錢怎麼比，沒說清楚')
                得 = 知[乙][0] + F(值) if 乙 in 知 and 型 == '差' else 知[乙][0] * F(值) if 乙 in 知 else None
                if 得 is not None and 甲 in 知 and (知[甲][0] != 得):
                    raise 分不清(f'{看.叫(甲)} 的價錢說了兩種')
                if 得 is not None and 甲 not in 知 and (甲 not in 說的):
                    知[甲], 動過 = ((得, 知[乙][1]), True)
                elif 甲 in 知 and 乙 not in 知 and (乙 not in 說的):
                    知[乙], 動過 = ((知[甲][0] - F(值) if 型 == '差' else 知[甲][0] / F(值), 知[甲][1]), True)
        if any((o not in 知 for o in 要的)):
            for o, v in _總價推([*全, *_合計的(全, 比們, 看)], 比們, 要的[0]).items():
                if 知.setdefault(o, v)[0] != v[0]:
                    raise 分不清(f'{看.叫(o)} 的價錢對不起來')
        for o in 要的:
            if o not in 知 or any(((g[0] == '變價' or (g[0] == '價' and len(g) > 5)) and (g[3] in {o, *(x for g in 比們 for x in g[3:5])} or _哪一筆(g[3], 比們, 看)) for g in 全)):
                raise 分不清(f'{看.叫(o)} 一個多少錢，' + ('不只一種' if len(說的.get(o, ())) > 1 or o in 知 else '還不知道'))
            if 知[o][0] <= 0:
                raise 分不清('價錢變成負的')
        return 知

    def 變成(self, f, 看):
        if 看.問:
            return [f]
        知 = self._價們(看, f[3:5])
        有 = {g[4] for g in _都(看) if g[0] == '率' and g[6] != 'x'} | {g[7] for g in 看.出 if g[0] == '率' and len(g) > 7}
        出 = []
        for i, o in enumerate((o for o in f[3:5] if o not in 有)):
            新們 = [(['率', f"{f[1]}{'價' * i}", f[2], f"未{f[1][1:].replace('.', '0')}價{i}", o, 知[o][1], str(知[o][0])], '每一個')]
            if any((g[0] == '總價' and g[4] == 知[o][1] and any((x == o for _, x in g[3][1:])) for g in _都(看))):
                新們.append((['總價', f"{f[1]}{'價' * i}單", f[2], ['部', ['1', o]], 知[o][1], str(知[o][0])], '單價'))
            for 新, 角色 in 新們:
                出.append(新)
                看.抄來源(f, 新, 角色)
        return 出

    def 接手(self, 要, 事們, 看):
        return 要[0] == '價' and len(要) == 5 and (要[4] == 'x') and bool(_哪一筆(要[3], self._比們(看), 看))

    @staticmethod
    def _比們(看) -> list:
        return [g for g in _都(看) if g[0] == '價比' and 'x' not in g]

    def 找(self, 要, 事們, 看):
        if 要[0] == '價':
            o = _哪一筆(要[3], self._比們(看), 看)
            return (str(self._價們(看, [o])[o][0]), '')
        知 = self._價們(看, 要[3:5])
        (a, 錢), (b, 錢二) = (知[要[3]], 知[要[4]])
        if 錢 != 錢二 or 要[5] not in ('差', '倍') or 要[6] not in ('x', '-x'):
            raise 分不清('兩樣東西的價錢，這樣比還不會')
        return (str(a / b if 要[5] == '倍' else a - b if 要[6] == 'x' else b - a), '')
