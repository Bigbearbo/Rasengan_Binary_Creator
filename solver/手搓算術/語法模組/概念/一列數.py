# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 拔問
import 文法部件
import 補空格
import 數詞
import 螺旋語 as 語
import 題文正規
from 事實種類 import 題目沒說
from .試算_連乘 import 不乘, 切成
我 = '一列數'
_值 = '-?\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?'
_單 = '(?: (?!and\\b|on\\b|in\\b|for\\b|or\\b|to\\b|by\\b|at\\b|of\\b)[a-z]+)?'
_串 = re.compile(f'(?<![\\w.]){_值}{_單}(?:(?:, {_值}{_單})+,? and {_值}{_單}|(?:, {_值}(?![\\w-])){{3,}})')

@lru_cache(None)
def _表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}

@lru_cache(None)
def _數字詞() -> dict:
    return {k: v for k, v in 數詞.整數詞(百=False, 打=False).items() if v < 100}

def _命令() -> frozenset:
    return frozenset(拔問._字()['命令'])

@lru_cache(None)
def _是拿掉(動: str) -> bool:
    from 詞網帳 import wn
    幾次 = lambda 詞類: sum((l.count() for s in wn.synsets(動, 詞類) for l in s.lemmas() if l.name().lower() == (wn.morphy(動, 詞類) or 動)))
    if 幾次('n') > 幾次('v'):
        return False
    return any(({'remove.v.01', 'remove.v.02', 'get_rid_of.v.01', 'exclude.v.01'} & {x.name() for p in s.hypernym_paths() for x in p} for s in wn.synsets(動, 'v')[:12]))

def _拿掉的(動們) -> set:
    return {w for w in 動們 if _是拿掉(w)}

def _去序(文: str) -> str:
    return ' '.join((w for w in 文.split() if w.lower() not in 數詞.第幾))

def _問哪一個(字們: list) -> bool:
    return any((a == 'which' and b not in ('number', 'value', 'amount', 'count') for a, b in zip(字們, 字們[1:])))

def 自己交代完(行們: list) -> bool:
    return any(((d := 語.拆(r)[1])['怎麼說'] == '問的是' and d['寫的'] in ('中位', '全距', '眾數', '最大', '最小') or d['怎麼說'] == '先變了再問' for r in 行們 if 語.拆(r)[0] == '幾次'))

def 挑了格(行們: list) -> bool:
    return any(((d := 語.拆(r)[1])['怎麼說'] == '問的是' and d['寫的'] in _挑格 or (d['怎麼說'] == '問的是' and d['寫的'].startswith('第 ')) for r in 行們 if 語.拆(r)[0] == '幾次'))
_挑格 = ('兩格差多少', '那幾格合起來')

def _問的(哪種: str) -> str:
    return 語.行('幾次', '', '', '', '問的是', '', 哪種)

def _反過來(哪種: str, 字們: list, 單們: set) -> str:
    if 哪種 in ('最大', '最小') and {*字們} & _表()['快慢'] and (單們 & {'seconds', 'minutes', 'hours'} or 'time' in 字們):
        return '最小' if 哪種 == '最大' else '最大'
    return 哪種

def _問得到(哪種: str, 問: str, 前文: str, 單們: set) -> None:
    from 讀者寫行 import 字表
    表, 說過 = (_表(), {_原形(w) for w in _字們(前文)} | {*_字們(前文)} | 單們)
    import 詞形
    說過 |= {詞形.幹(w) or w for w in 說過}
    多 = [w for w in _字們(問) if w not in 說過 and (詞形.幹(w) or w) not in 說過 | 表['泛稱'] and (_原形(w) not in 說過) and (w not in 表['最大'] | 表['最小']) and (w not in {*字表()['虛字'], *字表()['代名詞']} | {'what', 'find', 'is', 'was', 'were', 'are', 'did', 'does', 'do', 'state', 'identify', 's'} | _命令())]
    多 = [w for w in 多 if not (len((根 := _原形(w))) >= 5 and any((x.startswith(根) for x in 說過)))]
    if 多:
        raise 不乘(f'問的 {多[0]} 前面沒說過')
    if {*_字們(問)} & 表['錢的'] and '$' not in 前文 and (not 單們 & {'dollars', 'cents'}):
        raise 不乘('問價錢，這一列不是價錢')

def _數(字: str) -> F:
    return F(字.replace('$', '').replace(',', ''))

def _字們(文: str) -> list:
    return re.findall('[a-z]+', 文.lower())

def _是單位(字: str, 哪類: str='') -> bool:
    import 單位換算
    u = 單位換算.單位(字) or 單位換算.單位(字.removesuffix('s'))
    return bool(u) and 哪類 in u.dim

def _原形(字: str) -> str:
    import 詞形
    return 詞形.動詞原形(字) or 字

def _哪種(字們: list) -> str:
    表, 有 = (_表(), {*字們})
    大小 = bool(有 & 表['最大']) + bool(有 & 表['最小'])
    if 有 & 表['中位']:
        return '中位'
    if 有 & 表['全距'] and (not 大小) or (大小 == 2 and 有 & 表['差'] and (not 有 & {'sum', 'total', 'combined'})):
        return '全距'
    if 有 & 表['全距']:
        return '全距'
    if 大小 == 2:
        return ''
    if 有 & 表['眾數']:
        return '眾數'
    if 有 & 表['平均']:
        return '平均'
    if 大小:
        return '最大' if 有 & 表['最大'] else '最小'
    return '合計' if 有 & 表['合計'] else ''

def _別的數(文: str) -> list:
    出 = []
    for m in re.finditer(f"(?<![\\w.]){_值}(?![\\w])|\\b(?:{'|'.join(sorted(_數字詞(), key=len, reverse=True))})\\b", 文, re.I):
        字 = m[0].lower()
        if 字 == 'one':
            continue
        後 = re.match('[ -]([a-z]+)', 文[m.end():])
        出.append((F(_數字詞()[字]) if 字 in _數字詞() else _數(m[0]), 後[1].lower() if 後 else '', m.start()))
    return 出

def _算(哪種: str, 列: list, 第幾: int=1) -> F:
    列 = sorted(列)
    if 第幾 > 1:
        if 哪種 not in ('最大', '最小') or len({*列}) != len(列) or 第幾 > len(列):
            raise 不乘('第幾大、第幾小，分不清')
        return 列[-第幾] if 哪種 == '最大' else 列[第幾 - 1]
    n = len(列)
    if 哪種 == '中位':
        return 列[n // 2] if n % 2 else (列[n // 2 - 1] + 列[n // 2]) / 2
    if 哪種 == '全距':
        return 列[-1] - 列[0]
    if 哪種 == '眾數':
        次 = Counter(列).most_common()
        if 次[0][1] == 1 or (len(次) > 1 and 次[1][1] == 次[0][1]):
            raise 不乘(題目沒說('沒有哪一個數出現得最多'))
        return 次[0][0]
    return {'最大': 列[-1], '最小': 列[0], '合計': sum(列), '平均': sum(列) / n}[哪種]

def _段(文: str) -> list:
    return [x for x in re.split(f"[.?!;]\\s+|, (?:and |but |if |then |what |{拔問._或('命令')} )?| and ", 文) if x.strip()]

def _地方的上下(句: str) -> str:
    詞們 = 句.split(' ')
    泛 = _表()['泛稱'] | {'and', 'score'}
    for i, (甲, 乙) in enumerate(zip(詞們, 詞們[1:])):
        w = 乙.strip('.,?!').lower()
        if 甲.lower() in ('top', 'bottom') and (not {w, w.removesuffix('s')} & 泛):
            詞們[i] = 'upper' if 甲.lower() == 'top' else 'under'
    return ' '.join(詞們)

def _倒推(句: list) -> tuple:
    比 = {'than'} & {*_字們(' '.join(句[:-1]))}
    if 比:
        raise 不乘('有一個數是比出來的，不是最大、最小或全距')
    知, 行 = ({}, [])
    for k, s in enumerate(句[:-1], 1):
        for 段 in _段(s):
            數們 = _別的數(段)
            if not 數們:
                if _哪種(_字們(段)):
                    raise 不乘('有一段沒說多少')
                continue
            種 = _哪種(_字們(段))
            if len(數們) == 1 and 種 in ('中位', '眾數', '平均'):
                行.append(語.行('幾次', k, '', 數們[0][0], '沒用到', '', ' '.join(_字們(s))))
                continue
            if len(數們) != 1 or 種 not in ('最大', '最小', '全距') or 種 in 知:
                raise 不乘('有數不是最大、最小或全距')
            知[種] = 數們[0][0]
            行.append(語.行('幾次', k, '', 數們[0][0], 種, '', ' '.join(_字們(s))))
    要 = _哪種(_字們(句[-1]))
    if len(知) != 2 or 要 not in ('最大', '最小', '全距') or 要 in 知 or _別的數(句[-1]):
        raise 不乘('沒有一列數')
    v = 知['最大'] - 知['最小'] if 要 == '全距' else 知['最小'] + 知['全距'] if 要 == '最大' else 知['最大'] - 知['全距']
    if 要 == '全距' and v < 0:
        raise 不乘('最大的比最小的還小')
    return (v, [*行, _問的(要)])

def _一列(題: str, 句: list, m, 變的=None) -> tuple:
    表 = _表()
    單們 = {w for w in re.findall(f'{_值} ([a-z]+)', m[0])} - {'and'}
    if len(單們) > 1:
        raise 不乘('這一串單位不一樣')
    列 = [_數(x) for x in re.findall(_值, m[0])]
    if len(列) < 3:
        raise 不乘('只有兩個數')
    原來幾個 = len(列)
    列 = list(列 if 變的 is None else 變的)
    問字 = _字們(句[-1])
    頭們 = [i + 1 for i, w in enumerate(問字) if w in {'what', 'how', *_命令()}]
    哪種 = next((種 for i in [*reversed(頭們), 0] if (種 := _哪種(問字[i:]))), '')
    if _問哪一個(問字):
        raise 不乘('問的是哪一個，不是多少')
    if not 哪種 or {*問字} & 表['不歸這裡'] - ({'more', 'than'} if 哪種 == '全距' else set()) - ({'remaining', 'left', 'remain'} if 變的 is not None or _拿掉的({_原形(w) for w in _字們(題)}) else set()):
        raise 不乘('問的不是這一列的什麼')
    if len({種 for w in 問字 if (種 := _哪種([w])) in ('中位', '全距', '眾數', '平均')}) > 1:
        raise 不乘('問的不只一種')
    哪種 = _反過來(哪種, 問字, 單們)
    第幾 = max([數詞.第幾[a] for a, b in zip(問字, 問字[1:]) if a in 數詞.第幾 and b in 表['最大'] | 表['最小']], default=1)
    if 哪種 in ('最大', '最小'):
        if 'sum' in 問字 or 'total' in 問字 or {'row', 'consecutive'} & {*問字} or _別的數(_去序(句[-1].replace(m[0], ''))):
            raise 不乘('問的不只是最大或最小的那個')
        _問得到(哪種, _去序(句[-1]), ' '.join(句[:-1]) or 題, 單們)
    餘 = 題[:m.start()] + ' # ' + 題[m.end():]
    餘句 = 題文正規.切句(餘)
    去 = []
    本句 = next((i for i, s in enumerate(餘句) if '#' in s))
    for i, s in enumerate(餘句[:-1]):
        壞 = {*_字們(s)} & (表['會變的'] if i == 本句 else 表['會變的'] | 表['最大'] | 表['最小'] | 表['中位'] | 表['平均'] | 表['全距'] | 表['眾數'])
        if 壞 & (表['最大'] | 表['最小']) and (not 壞 - 表['最大'] - 表['最小']) and _拿掉的({_原形(w) for w in _字們(s)}) and (not _別的數(s)):
            if len(壞) != 1 or not re.search(f'\\bthe {[*壞][0]} [a-z]+ (?:is|was) [a-z]+(?:ed|pped)\\b', s.lower()):
                raise 不乘('拿掉的是哪一個，看不出來')
            去.append('最大' if 壞 & 表['最大'] else '最小')
            continue
        名詞 = {w for w in _字們(餘句[本句]) + 問字 if len(w) > 3} - {'what', 'find', 'these', 'those', 'their', 'that', 'this', 'were', 'with', 'from', 'have', 'over', 'they', 'each'} - _命令()
        if i != 本句 and (not _別的數(s)) and {*_字們(s)} & 名詞:
            from .一列數的動作 import 變長短
            raise 不乘(題目沒說(f'「{s}」變了多少沒說') if any((變長短(_原形(w)) for w in _字們(s))) else f'「{s}」說到這一列，看不懂')
        if 壞 - {'respectively'}:
            raise 不乘(f'{sorted(壞)[0]} 會改掉這一列，還不會')
    if {*_字們(餘句[-1])} & 表['會變的']:
        raise 不乘('問句有字會改掉這一列，還不會')
    加, 拿, 幾個, 閒 = ([], [], [], [])
    for i, s in enumerate(餘句):
        for 段 in _段(s):
            動 = {_原形(w) for w in _字們(段)}
            if 去 and (not _別的數(段)):
                continue
            if len(_別的數(s)) == 1 and len(_別的數(段)) == 1 and (i != 本句):
                動 = {_原形(w) for w in _字們(s)}
            for 值, 後, _ in _別的數(段):
                進, 出 = (動 & 表['加進來'], _拿掉的(動))
                if 進 and (not 出):
                    加.append(值)
                elif 出 and (not 進):
                    拿.append(值)
                elif 值 == 原來幾個 and i in (本句, len(餘句) - 1) or (變的 is not None and 值 == len(列) and (i == len(餘句) - 1)) or (值 == 原來幾個 and 後 and (not 後 in 單們)):
                    幾個.append(值)
                elif i != 本句 and i != len(餘句) - 1 and 後 and (後 not in 單們) and (哪種 in ('中位', '全距', '眾數', '最大', '最小')) and (not {*_字們(s)} & (單們 | 表['還有'])) and _是單位(後):
                    閒.append((值, 後))
                else:
                    raise 不乘(f'{值} 不知道跟這一列什麼關係')
            if (動 & 表['加進來'] or (i != 本句 and _拿掉的(動))) and (not _別的數(s)):
                raise 不乘('加進來或拿掉的是哪一個沒說')
    新 = list(列)
    for v in 拿:
        if v not in 新:
            raise 不乘(題目沒說(f'{v} 不在這一列裡'))
        新.remove(v)
    新 += 加
    for x in 去:
        新.remove(min(新) if x == '最小' else max(新))
    if 變的 is not None and (加 or 拿 or 去):
        raise 不乘('動了不只一種手腳，先後分不清')
    if 'new' in 問字 and (not (加 or 拿)):
        raise 不乘('new 是怎麼變的，沒讀到')
    第 = next((k for k, s in enumerate(句, 1) if m[0] in s))
    行 = [語.行('幾次', 第, len(列), ' '.join(map(str, 列)), '各多少', '', ' '.join(_字們(餘)))]
    行 += [語.行('幾次', '', '', v, 說, '', '') for 說, 們 in (('加進來', 加), ('拿掉', 拿), ('沒用到', [x for x, _ in 閒])) for v in 們]
    return (_算(哪種, 新, 第幾), [*行, _問的(哪種)])

def _誰的列(句: list, m) -> None:

    def 名(s, 頭也算=True):
        詞們 = [w.strip('.,?!;:"') for w in s.split()]
        return {w.removesuffix("'s") for i, w in enumerate(詞們) if w[:1].isupper() and w.removesuffix("'s").isalpha() and (i or 頭也算 or w.endswith("'s"))}
    from 讀者寫行 import 字表
    from .一列數第幾個 import 日, 月
    不是名 = {w.capitalize() for w in (*字表()['虛字'], *字表()['代名詞'], 'what', 'how', 'who', 'which', 'if')} | {*日, *月}
    本 = next((s for s in 句 if m[0] in s), '') if m else ' '.join(句[:-1])
    誰 = 名(本) - 不是名
    問的 = 名(句[-1].replace(m[0], '') if m else 句[-1], False) - 不是名
    if not m:
        問的 -= {w.capitalize() for w in 字表()['哪天的字']}
    說過 = 誰 if {補 for 補 in 誰 if 補空格._性別(補)} else {x for x in 名(' '.join(句[:-1])) - 不是名 if 補空格._性別(x) or x in 問的} | 誰
    from 句子成分 import 是人名
    問的 = {x for x in 問的 if not (x.isupper() and len(x) in (2, 3))}
    if (多 := (問的 - 說過)) and any((補空格._性別(x) or 是人名(x) for x in 說過)):
        raise 不乘(題目沒說(f'{sorted(多)[0]} 的那一列沒說'))

def _動過(文: str, 句: list, m) -> tuple:
    from . import 一列數的動作 as 動作
    本 = next((k for k, s in enumerate(句) if m[0] in s))
    if 本 == len(句) - 1:
        return ()
    名詞 = {x for w in _字們(句[本]) if len(w) > 2 for x in (w, w.removesuffix('s'), w.removesuffix('zes'), _原形(w))} - _表()['會變的']
    列, 說們, 留 = ([_數(x) for x in re.findall(_值, m[0])], [], [])
    問 = 句[-1]
    夾 = re.match(f"(?P<前>.+?), (?P<問>(?:what|how|{拔問._或('命令')})\\b.+)$", 問, re.I)
    for s in [*句[本 + 1:-1], *([夾['前']] if 夾 else [])]:
        if (得 := 動作.動(s, 列, 名詞)):
            列 = 得[0]
            說們.append((s, 得[1]))
            if 夾 and s == 夾['前']:
                問 = 夾['問'][0].upper() + 夾['問'][1:]
        elif s != (夾 or {'前': ''})['前']:
            留.append(s)
    if 說們:
        說到 = {w.removesuffix('s') for x in (問, *(x for x, _ in 說們)) for w in _字們(x) if len(w) > 3 and (not _哪種([w])) and (w not in _表()['會變的']) and ('東西' in 文法部件.型別(w.removesuffix('s')))} | {w.removesuffix('s') for w in ('score', 'number', 'value')}
        if (又 := next((s for s in 留 if 說到 & {w.removesuffix('s') for w in _字們(s)}), '')):
            raise 不乘(f'「{又}」說到這一列，看不懂')
    if 說們:
        問 = re.sub('\\b(?:' + '|'.join(sorted(動作._共用()['現在'] | {'remaining', 'updated', 'adjusted', 'corrected', 'trimmed', 'now'})) + ') ', '', 問)
    from . import 一列數第幾個
    還 = 動作.還要(問, 名詞, len(列))
    第 = 一列數第幾個.問(問, 句[本], 列, 名詞) if not 說們 and 還 is None else None
    門, 雙 = (None, None) if 第 else (動作.門檻(問, 名詞), 動作.兩種(問, 名詞))
    if not 說們 and (not 第) and (not 門) and (not 雙) and (還 is None):
        if len(句) == 2 and _哪種(_字們(問)) in ('合計', '平均'):
            v, 行 = _一列(文, 句, m)
            _問得到('最大', _去序(問), 句[本], {'number', 'how', 'many', 'much', 'far', 'long', 'per'} | _表()['合計'] | _表()['平均'])
            return (v, [*行, 語.行('幾次', 本 + 1, '', '', '先變了再問', '整題就這一列', '')])
        return ()
    新句 = [*句[:本 + 1], *留, 'What is the median?' if 第 or 門 or 雙 or (還 is not None) else 問]
    新文 = ' '.join(新句)
    v, 別行 = _一列(新文, 新句, _串.search(新文), 列)
    if 第:
        v, 問的 = 第
    elif 門:
        種, 哪, 底 = 門
        們 = 動作.合(列, 哪, 底 if isinstance(底, F) else _算(底, 列))
        if 種 != '幾個' and (not 們):
            raise 不乘(題目沒說('沒有一個合條件'))
        v, 問的 = (F(len(們)), f'{哪} {底} 的有幾個') if 種 == '幾個' else (_算(種, 們), f'{哪} {底} 的{種}')
    elif 還 is not None:
        v, 問的 = (還 * (len(列) + 1) - sum(列), f'下一個要多少，平均才到 {還}')
    elif 雙:
        甲, 乙 = (_算(雙[1], 列), _算(雙[2], 列))
        v = 甲 + 乙 if 雙[0] == '加' else abs(甲 - 乙) if 雙[0] == '差' else 甲 - 乙 if 雙[0] == '多' else 乙 - 甲
        if v < 0:
            raise 不乘('問的方向跟大小相反')
        問的 = '、'.join(雙)
    else:
        問的 = _哪種(_字們(問))
    原列 = [_數(x) for x in re.findall(_值, m[0])]
    行 = [語.行('幾次', 本 + 1, len(原列), ' '.join(map(str, 列)), '先變了再問', '', ' '.join(_字們(句[本])))]
    行 += [語.行('幾次', 本 + 1, len(原列), ' '.join(map(str, 原列)), '變之前', '', '')] if 原列 != 列 else []
    行 += [x for x in 別行 if '｜沒用到｜' in x]
    行 += [語.行('幾次', '', '', '', '動作', 說.replace(' ', '·'), ' '.join(_字們(s))) for s, 說 in 說們]
    return (v, [*行, _問的(問的)])

def _散的(句: list) -> tuple | None:
    哪種 = _反過來(_哪種(_字們(句[-1])), _字們(句[-1]), {*_字們(' '.join(句[:-1]))})
    if {*數詞.第幾} & {*_字們(句[-1])}:
        return None
    段們 = [(k, 段) for k, s in enumerate(句[:-1], 1) for 段 in _段(s)]
    if len(段們) < 3 or 哪種 not in ('中位', '全距', '眾數', '最大', '最小') or _別的數(句[-1]) or {*_字們(句[-1])} & _表()['不歸這裡'] - {'more', 'than'} or _問哪一個(_字們(句[-1])):
        return None
    列, 話 = ([], None)
    for k, 段 in 段們:
        數們 = _別的數(段)
        字 = {w for w in re.findall('\\b[a-z]+\\b', 段)} - {'on', 'the', 'in', 'at', 'and'}
        if 數們 and 數們[0][1] in ('on', 'in', 'at', 'and', 'for', 'the'):
            數們[0] = (數們[0][0], '', 數們[0][2])
        if len(數們) != 1 or (數們[0][1] and 話 is not None and (數們[0][1] not in 話)) or 字 & _表()['會變的']:
            return None
        if 話 is None:
            話 = 字
        elif not 字 <= 話:
            return None
        列.append((k, 數們[0][0]))
    if 哪種 in ('最大', '最小'):
        try:
            _問得到(哪種, 句[-1], ' '.join(句[:-1]), set())
        except 不乘:
            return None
    return (_算(哪種, [v for _, v in 列]), [語.行('幾次', k, '', v, '各多少', '', ' '.join(_字們(句[k - 1]))) for k, v in 列] + [_問的(哪種)])

def 答(題: str) -> tuple:
    句, _ = 切成(題)
    try:
        句 = [re.sub('\\b(?:left|taken|thrown|crossed) out\\b', 'removed', s) for s in map(_地方的上下, 句)]
        句 = [re.sub('\\b(?:each|every) (day|night|morning|week|month|year|game|time)\\b', 'those \\1s', s) if _串.search(s) and k < len(句) - 1 else s for k, s in enumerate(句)]
        文 = ' '.join(句)
        們 = list(_串.finditer(文))
        單們 = {w for m in 們 for w in re.findall(f'{_值} ([a-z]+)', m[0]) if _是單位(w)}
        if {'price', 'prices', 'cost', 'costs'} & {*_字們(句[-1])} and 單們 and ('$' not in 文) and (not any((_是單位(w, '貨幣') for w in _字們(文)))):
            raise 不乘(題目沒說('多少錢沒說'))
        if len(們) == 2:
            from . import 一列數比兩列
            if (兩 := 一列數比兩列.答(文, 句, 們)):
                return (str(兩[0]), '', 兩[1])
        if len(們) > 1:
            raise 不乘('不只一串數')
        if 們 or (len(句) > 3 and (not {'need', 'needs'} & {*_字們(句[-1])})):
            _誰的列(句, 們[0] if 們 else None)
        if 們 and (變 := _動過(文, 句, 們[0])):
            v, 行 = 變
        elif 們 and _字們(句[-1])[:2] == ['how', 'many'] and {'mode', 'median'} & {*_字們(句[-1])} and (not {'is', 'was'} & {*_字們(句[-1])}):
            raise 不乘('問跟眾數、中位數怎樣的有幾個，沒讀懂')
        elif 們:
            v, 行 = _一列(文, 句, 們[0])
        elif (散 := _散的(句)):
            v, 行 = 散
        else:
            v, 行 = _倒推(句)
    except 不乘 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), [])
    return (str(v), '', 行)
