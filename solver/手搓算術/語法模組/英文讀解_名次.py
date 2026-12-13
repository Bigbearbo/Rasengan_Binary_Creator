# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
_序 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12}
_序式 = '(?:\\d+(?:st|nd|rd|th)|' + '|'.join(_序) + ')'
_數詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'twenty': 20, 'thirty': 30}
_N式 = '(?:\\d+|' + '|'.join(_數詞) + ')'

def 開():
    return os.environ.get('英文讀解_名次', '1') != '0'

def 適用(q):
    return bool(re.search('(?i)\\b' + _序式 + '\\b', q)) and bool(re.search('(?i)\\b(?:after|behind|before|ahead of|in front of)\\b', q))

def _值(s):
    s = s.lower()
    return int(s) if s.isdigit() else _數詞[s]

def _序值(s):
    s = s.lower()
    m = re.fullmatch('(\\d+)(?:st|nd|rd|th)', s)
    return int(m.group(1)) if m else _序[s]

def 解(q):
    if not 開() or not isinstance(q, str):
        return None
    t = ' '.join(q.split())
    if re.search('(?i)\\bfrom the (?:back|end|last|bottom)\\b|\\blast\\b', t):
        return None
    總 = re.search('(?i)\\b(?:race|line|queue|contest|competition|marathon|row)\\b(?: [a-z]+){0,2}? (?:of|with) (?P<N>' + _N式 + ') (?P<Y>[a-z]+)', t) or re.search('(?i)\\b(?P<N>' + _N式 + ') (?P<Y>[a-z]+) (?:are |were )?(?:in|ran in|running in|took part in|entered|joined) (?:a|an|the) (?:race|line|queue|contest|competition|marathon|row)\\b', t)
    名 = re.search('(?i)\\b(?P<X>[A-Z][a-z]+|[Hh]e|[Ss]he) (?:came in|came|finished|placed|ended up|was|is|stood|stands)(?: in)? (?:the )?(?P<K>' + _序式 + ')(?: place| position)?(?: in (?:the )?(?:line|race|queue|row))?(?: from the (?:front|start|beginning|top))?\\b', t)
    問 = re.search('(?i)how many(?: [a-z]+){0,2}? (?:finished|came|crossed the finish line|were|are|ran|stood|stand|placed) (?P<d>after|behind|before|ahead of|in front of) (?P<X>[A-Z][a-z]+|him|her)\\b', t)
    if not (總 and 名 and 問):
        return None
    if re.search('\\$|%|\\d/\\d|\\bhalf\\b|\\btwice\\b|\\btimes\\b', t):
        return None
    N, K = (_值(總.group('N')), _序值(名.group('K')))
    數們 = re.findall('\\b\\d+(?:st|nd|rd|th)?\\b', t)
    if len(數們) > 2 or not 1 <= K <= N:
        return None
    if 問.group('X')[0].isupper() and 名.group('X')[0].isupper() and (問.group('X') != 名.group('X')):
        return None
    後 = 問.group('d').lower() in ('after', 'behind')
    值 = N - K if 後 else K - 1
    說 = f"總共 {N}、{名.group('X')} 第 {K} 名 → {('後面' if 後 else '前面')} {('N−K' if 後 else 'K−1')}＝{值}"
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(值), '推測': False, '過程': [f'（名次：{說}；序數是位置不是量）', f'答：{值}']}
if __name__ == '__main__':
    import sys
    print(解(' '.join(sys.argv[1:])))
