# -*- coding: utf-8 -*-
import re
from 句子成分 import 切句
_編號前 = '(?:floor|room|bus|gate|route|platform|lane|aisle|row|seat|level|apartment|apt\\.?|no\\.|number|jersey|locker|page|chapter|exit|track|grade)'
_距單 = '(?:miles?|feet|foot|blocks?|meters?|metres?|kilometers?|km|yards?|inches?)'
_時單 = '(?:minutes?|hours?|days?|weeks?|months?|years?|seconds?)'
_率 = re.compile('\\b(?:per|each|every|an hour|a day|a week|an? minute|a month|a year|hourly|daily|weekly|monthly|on days|days when|sometimes|often|usually|always|weekends?|weekdays?|times a|twice|once|during)\\b|/', re.I)
_數 = '\\d+(?:[.,]\\d+)?'

def 標記(句):
    out = []
    s = 句
    規則 = [('編號', re.compile(f'\\b{_編號前}\\s*#?\\s*({_數})\\b', re.I)), ('時刻', re.compile(f"\\b({_數})\\s*(?:o'clock|o’clock)", re.I)), ('時刻', re.compile('\\b(\\d{1,2}):\\d{2}\\b')), ('時刻', re.compile(f'\\b({_數})\\s*(?:a\\.?m\\.?|p\\.?m\\.?)(?![a-z])', re.I)), ('年齡', re.compile(f'\\b({_數})\\s*(?:years?|yrs?)[\\s-]*old\\b', re.I)), ('年齡', re.compile(f'\\b({_數})-year-old\\b', re.I)), ('年齡', re.compile(f'\\baged\\s+({_數})\\b', re.I)), ('年份', re.compile('\\b(?:in|since|of)\\s+((?:19|20)\\d{2})\\b', re.I)), ('距離', re.compile(f'\\b({_數})\\s*{_距單}\\b', re.I)), ('時長', re.compile(f'\\b({_數})\\s*{_時單}\\b(?!\\s*old)', re.I))]
    佔 = []
    for 種, pat in 規則:
        for m in pat.finditer(s):
            a, b = m.span(1)
            if any((a < y and b > x for x, y in 佔)):
                continue
            佔.append((a, b))
            out.append((m.group(1), 種, m.group(0)))
    for m in re.finditer(_數, s):
        a, b = m.span()
        if any((a < y and b > x for x, y in 佔)):
            continue
        out.append((m.group(0), '量', ''))
    return out
_問維 = [('時刻', re.compile('\\bwhat time\\b|\\bwhen\\b|\\bwhat hour\\b|\\bwhich hour\\b', re.I)), ('年齡', re.compile('\\bhow old\\b|\\bages?\\b', re.I)), ('年份', re.compile('\\bwhat year\\b|\\bwhich year\\b', re.I)), ('距離', re.compile(f'\\bhow (?:far|many {_距單}|long is)\\b|\\bdistance\\b', re.I)), ('時長', re.compile(f'\\bhow long\\b|\\bhow many {_時單}\\b', re.I)), ('編號', re.compile(f'\\bwhich {_編號前}\\b|\\bwhat {_編號前}\\b|\\bhow many (?:floors|rooms|levels|pages|chapters)\\b', re.I))]
_時間族 = {'時刻', '時長', '年齡', '年份'}

def 問句維度(問句):
    維 = {種 for 種, p in _問維 if p.search(問句)}
    if 維 & _時間族:
        維 |= _時間族
    return 維

def 旁白句(句, 問句, 全文=''):
    標 = 標記(句)
    if not 標:
        return False
    問 = 問句維度(問句)
    有率 = bool(_率.search(全文 or 句))
    for _, 種, _ in 標:
        if 種 == '量':
            return False
        if 種 in 問:
            return False
        if 種 in ('距離', '時長') and 有率:
            return False
    return True
_所求片段 = re.compile('\\b(?:how (?:many|much|old|long|far)|what|which|who|when|where)\\b', re.I)

def 去旁白(題):
    句們 = 切句(題, '句號')
    if len(句們) < 2 or any((_所求片段.search(句) or 句.endswith('?') for 句 in 句們[:-1])):
        return (題, [])
    問 = 句們[-1]
    留, 去 = ([], [])
    for s in 句們[:-1]:
        (去 if 旁白句(s, 問, 題) else 留).append(s)
    if 去:
        問維 = 問句維度(問)
        for s in 留:
            if any((種 != '量' and 種 not in 問維 for _, 種, _ in 標記(s))):
                return (題, [])
    return (' '.join(留 + [問]), 去)
if __name__ == '__main__':
    for t in ['She walked past 3 wooden benches on her way back to the house.', "The bakery opens at 7 o'clock every morning.", 'His family lives on Floor 6 of a brick apartment building.', 'His dog is 4 years old and loves chasing tennis balls.', 'Her art class lasts 45 minutes on Thursdays.', 'She bought 12 apples.']:
        print(標記(t), 旁白句(t, 'How many apples does she have now?', t))
