# -*- coding: utf-8 -*-
from __future__ import annotations
import 題文正規
from 常識 import 結果
from 移轉讀者 import 切詞
from 讀者寫行 import 一句
_卷字 = frozenset({'quiz', 'test', 'exam', 'worksheet'})
_其餘 = (['all', 'the', 'others'], ['the', 'others'], ['the', 'rest'])

def _題字() -> frozenset:
    return frozenset((w for x in 結果.表()['事']['考題']['東西'] for w in (x, x + 's')))

def _對錯(字: str) -> bool:
    return 結果.原字(字) in 結果.對錯字()

def _是幾成(文: str) -> bool:
    import 數
    們 = 數.吃數(文)
    return len(們) == 1 and (們[0].值 < 1 or '%' in 文 or 'percent' in 文)

class _句:

    def __init__(self, 句: str):
        self.字 = [str(w) for w in 切詞(一句(句, '一張考卷'))]

    @property
    def 低(self) -> list:
        return [w.lower() for w in self.字]

    def 文(self, a: int=0, b: int | None=None) -> str:
        return ' '.join(self.字[a:b]).replace(' - ', '-')

    def 找(self, 詞: list, 從: int=0) -> int:
        低 = self.低
        return next((i for i in range(從, len(低)) if 低[i:i + len(詞)] == 詞), -1)

def _卷起(低: list, 迄: int) -> int:
    return next((i for i in range(迄 - 1, max(迄 - 4, 0), -1) if 低[i] in ('a', 'an')), -1) if 低[迄] in _卷字 else -1

def _說有幾題(句: _句, 題字: frozenset) -> tuple:
    低, n = (句.低, len(句.字))
    if n > 5 and 低[-1] in 題字 and 低[-2].isdigit() and (低[-3] in ('with', 'of', 'containing')) and ((起 := _卷起(低, n - 4)) > 1):
        return (f'{句.文(0, 起 - 1)} had {句.文(n - 2)} on {句.文(起, n - 3)}.', 低[-2], 低[-1])
    橫 = next((i for i in range(1, n - 2) if 低[i] == '-' and 低[i - 1].isdigit() and (低[i + 1] in 題字)), -1)
    if 橫 > 3 - (低[1:2] == ['took']) and 低[-1] in _卷字 and (低[橫 - 2] in ('a', 'an')) and (低[橫 - 3] in ('on', 'in', 'of', 'took')) and 句.字[0][0].isupper():
        叫 = 低[橫 + 1] if 低[橫 + 1].endswith('s') else 低[橫 + 1] + 's'
        if 低[橫 - 3] == 'took':
            return (f'{句.文(0, 橫 - 3)} had {低[橫 - 1]} {叫} on a {句.文(橫 + 2)}.', 低[橫 - 1], 叫)
        return (f'{句.字[0]} had {低[橫 - 1]} {叫} on a {句.文(橫 + 2)}. {句.文(0, 橫 - 3)}.', 低[橫 - 1], 叫)
    return ()

def _其餘在哪(低: list, 題字: frozenset) -> tuple:
    for i, w in enumerate(低):
        if (長 := next((len(x) for x in _其餘 if 低[i:i + len(x)] == x), 0)):
            return (i, i + 長)
        if w == 'the' and 低[i + 1:i + 2] in (['other'], ['remaining']) and 低[i + 2:i + 3] and (低[i + 2] in 題字):
            return (i - (i > 0 and 低[i - 1] == 'all'), i + 3)
    return ()

def _換一句(原: str, 幾題: str, 題叫: str) -> tuple:
    if any((c in 原 for c in ',;:\'’$"')):
        return (原, 幾題, 題叫)
    句, 題字 = (_句(原), _題字())
    if (有 := _說有幾題(句, 題字)):
        return 有
    低 = 句.低
    if not 幾題 and (k := next((i for i in range(1, len(低)) if 低[i] in 題字 and 低[i - 1].isdigit()), 0)):
        幾題, 題叫 = (低[k - 1], 低[k])
    動了 = False
    if 幾題 and 'all' in 低:
        a = 低.index('all')
        b = next((i for i in range(a + 1, len(低)) if _對錯(低[i])), 0)
        if b and {*低[a + 1:b]} <= {'of', 'the', 'them', 幾題} | 題字:
            句.字[a:b], 動了 = ([幾題, 題叫], True)
    if (k := 句.找(['the', 'other'])) >= 0 and 句.低[k + 2:k + 3] and 句.低[k + 2].isdigit():
        尾 = [] if 句.低[k + 3:k + 4] and 句.低[k + 3] in 題字 else [題叫 or 'questions']
        句.字[k:k + 3], 動了 = ([句.字[k + 2], *尾], True)
    低 = 句.低
    if (餘 := _其餘在哪(低, 題字)) and 餘[0] > 0 and (低[餘[0] - 1] == 'missed' and 餘[1] == len(低) or (低[餘[0] - 1] in ('got', 'answered') and 餘[1] == len(低) - 1 and _對錯(低[-1]))):
        接 = 餘[0] - 2
        if 接 > 1 and 低[接] == 'and':
            return (句.文(0, 接) + '.', 幾題, 題叫)
        return ('', 幾題, 題叫) if 接 == 0 else (原, 幾題, 題叫)
    的 = 句.找(['of'], 2)
    if 低[1:2] == ['got'] and 的 > 2 and _對錯(低[-1]) and 低[的 + 1:-1] and (低[的 + 1:-1] == ['them'] or (低[的 + 2:-1] and len(低) == 的 + 4 and (低[的 + 2] in 題字))) and _是幾成(句.文(2, 的)):
        哪些 = 句.文(的 + 1, len(低) - 1) if 低[的 + 1] != 'them' else f"the {題叫 or 'questions'}"
        return (f"{句.字[0]} answered {句.文(2, 的)} of {哪些} {('correctly' if 結果.原字(低[-1]) in 結果.表()['事']['考題']['結果']['對'] else 'incorrectly')}.", 幾題, 題叫)
    中 = 句.找(['and'], 5)
    if 中 == 5 and len(低) >= 9 and 低[2].isdigit() and 低[6].isdigit() and (低[3] in 題字) and (低[7] in 題字) and _對錯(低[4]) and _對錯(低[8]):
        return (f'{句.文(0, 5)}. {句.文(0, 2)} {句.文(6)}.', 幾題, 題叫)
    return (句.文() + '.' if 動了 else 原, 幾題, 題叫)

def _考完得到(原: str) -> list:
    句 = _句(原)
    低 = 句.低
    中 = 句.找(['and', 'got'], 3)
    if any((c in 原 for c in ',;:\'’$"')) or 低[1:2] != ['took'] or 中 < 0 or (低[中 - 1] not in _卷字) or (not _對錯(低[-1])):
        return [原]
    return [句.文(0, 中) + '.', f'{句.字[0]} {句.文(中 + 1)}.']

def _全都答了(句: str) -> bool:
    低 = _句(句).低
    return len(低) > 3 and 低[1] == 'answered' and (低[2] in ('every', 'all')) and (not any((w.isdigit() for w in 低))) and (not any((_對錯(w) for w in 低)))

def 照題(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 題.isascii() or not 身 or (not all((x.endswith('.') for x in 身))):
        return 題
    字們 = {w for x in [*身, 問] for w in x.lower().rstrip('.?').replace('-', ' ').split()}
    if not 字們 & _題字() or not (字們 & _卷字 or any((_對錯(w) for w in 字們))):
        return 題
    出, 幾題, 題叫 = ([], '', '')
    for 句 in [y for x in 身 for y in _考完得到(x)]:
        新, 幾題, 題叫 = _換一句(句, 幾題, 題叫)
        出.append(新)
    說了 = {樣 for x in 出 for 低 in [_句(x).低 if x else []] for 樣, 們 in 結果.表()['事']['考題']['結果'].items() if any((w.isdigit() for w in 低)) and {結果.原字(w) for w in 低} & {*們, *(w + 'ed' for w in 們)}}
    出 = [x for x in 出 if x and (not ({'對', '錯'} <= 說了 and _全都答了(x)))]
    return ' '.join([*出, 問]) if 出 != 身 else 題
