# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_冠 = '(?:the |a |an |his |her |their |its )?'
_時頭 = re.compile('^(?P<塊>(?:(?P<介>On|In|This|Last|That|One)(?: the| a)?(?: [A-Za-z]+)?? )?(?P<名>[A-Za-z]+))(?P<逗>,?) (?P<餘>.+)$')
_時尾 = re.compile('^(?P<餘>.+?[a-z\\d]) (?P<塊>(?:(?P<介>on|in the|in|this|last)(?: [A-Za-z]+)?? )?(?P<名>[A-Za-z]+))\\.$')
_地頭 = re.compile(f'^(?P<塊>At {_冠}(?:[a-z]+ )??(?P<名>[a-z]+)), (?P<餘>.+)$')
_地尾 = re.compile(f'^(?P<餘>.+?[a-z\\d]) (?P<塊>at {_冠}(?:[a-z]+ )??(?P<名>[a-z]+))\\.$')

def _字(文: str) -> list:
    return re.findall('[A-Za-z]+', 文.replace("'s", ''))

def _幹(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def 是哪一天(w: str) -> bool:
    import 單位換算
    from 文法部件 import 型別
    from 基本 import 查
    if w.lower() in 查.用處的字('一天裡的時段') or w.lower() in 查.用處的字('以前的日子') - {'last'}:
        return True
    u = 單位換算.單位(w.lower())
    return (not u or w.lower() in ('day', 'week', 'month', 'year')) and '時間' in 型別(w.lower()) and (w.lower() not in ('time', 'times', 'past', 'future', 'tomorrow'))

def _別天(文: str, 名: str) -> bool:
    from 基本.共用 import 表
    字 = _字(文)
    for i, w in enumerate(字):
        前 = 字[i - 1].lower() if i else ''
        if w.lower() in ('after', 'before') and i + 1 < len(字) and 字[i + 1].endswith('ing'):
            continue
        if _幹(w) == _幹(名) or w.lower() in {*表()['時間字']} - {'first', 'then', 'next', 'again', 'finally', 'now'}:
            return True
        if 是哪一天(_幹(w)) and (not (前 in ('a', 'per', 'each', 'every', 'of') or re.search(f'\\d (?:[a-z]+ )?{w}\\b', 文))):
            return True
    return False

def _是地方(名: str) -> bool:
    from 文法部件 import 型別
    return bool({'地方', '一群人'} & {*型別(名)}) and '人' not in 型別(名)
_接著的 = ('except', 'until', 'since', 'by', 'from', 'to', 'before', 'after', 'of', 'for', 'than', 'as')
_一塊的 = ('end', 'start', 'beginning', 'corner', 'side', 'edge', 'top', 'bottom', 'front', 'back', 'middle')

def _先後(句: str, 述: str) -> bool:
    from . import 語序放正
    以前 = any((語序放正.動形(w) == '過' for w in 句.rstrip('.').split() if w.islower())) and (not re.search('\\b(?:is|are|has|have)\\b', 句))
    return bool(re.search('\\b(?:now|currently|already|so far)\\b', 述, re.I) or (以前 and re.search('\\b(?:is|are|has|have)\\b', 述)))

def _拿(句: str, 別: str, 述: str) -> str:
    from 基本 import 查
    from 基本.共用 import 表
    from 文法部件 import 型別
    import 休息日
    import 詞形
    if re.search('(?i)\\b(?:only|just|except|than|weekdays|weekends)\\b', 句):
        return 句
    for 式, 看 in ((_時頭, '時'), (_時尾, '時'), (_地頭, '地'), (_地尾, '地')):
        if not (m := 式.match(句)):
            continue
        餘, 名, 末 = (m['餘'], m['名'], m['餘'].split()[-1].lower())
        if 式 in (_時尾, _地尾) and (末 in _接著的 or 末.endswith('ing') or '時間' in 型別(末) or re.search('\\b(?:than|as)\\b', 餘)):
            continue
        if 看 == '時':
            if not 是哪一天(名) or (not m['介'] and 名.lower() not in {*表()['時間字'], *查.用處的字('以前的日子')}) or _別天(f'{餘} {別}', 名):
                continue
            if _先後(句, 述) or 休息日.說休息(餘) or (詞形.單(名) != 名 and 名.endswith('s')):
                continue
            if 式 is _時頭 and (not m['逗']) and (not re.match('(?:[A-Z]|the |a |an |his |her |there |\\d)', 餘)) or (m['介'] in ('One', 'That') and (not m['逗'])):
                continue
        elif 名 in _一塊的 or re.search('\\b(?:each|every|both|all)\\b', m['塊']) or (餘.startswith('There ') and re.search('\\bat (?:the|an?|his|her) ', m['塊'])):
            continue
        elif 式 is _地尾 and re.search('\\b(?:is|are|was|were)(?: [a-z]+)?$|\\bthe [a-z]+$|, [a-z]+ing [^,]+$', 餘):
            continue
        elif not _是地方(名) or re.search('\\b(?:at|in|inside|from|to|into)\\b(?! (?:all|total|first|least|most|once)\\b)', f'{餘} {別}') or any((_幹(w) == _幹(名) for w in _字(別))) or any(('地方' in 型別(_幹(w)) for w in re.findall('(?i)\\b(?:an?|the|his|her|their) ([a-z]+)', 別))):
            continue
        if len(餘.split()) < 3:
            continue
        return 餘[0].upper() + 餘[1:].rstrip('.') + '.'
    return 句

def 拿開(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not 問 or re.search('\\b(?:when|what (?:day|time)|where)\\b', 問, re.I):
        return 題
    新 = [_拿(s, ' '.join([*身[:i], *身[i + 1:], 問]), ' '.join([*身[:i], *身[i + 1:]])) if s.endswith('.') else s for i, s in enumerate(身)]
    return ' '.join([*新, 問]) if 新 != 身 else 題
