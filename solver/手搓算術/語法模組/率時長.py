# -*- coding: utf-8 -*-
import re
from fractions import Fraction
_字 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'a': 1, 'an': 1}

def _表():
    import 問句讀法
    return 問句讀法.載().get('率時長') or {}

def _數串(v: Fraction) -> str | None:
    if v.denominator == 1:
        return str(v.numerator)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return None
    return format(float(v), 'f').rstrip('0').rstrip('.')

def _切(q: str):
    句們 = re.split('(?<=[.!?])\\s+', q.strip())
    身 = [s for s in 句們 if not s.endswith('?')]
    問 = [s for s in 句們 if s.endswith('?')]
    return (身, 問)

def 率乘時長(q: str) -> str:
    d = _表()
    時 = d.get('時單位') or []
    連 = d.get('率連') or []
    問不改 = d.get('問句不改') or []
    if not 時 or not 連:
        return q
    身, 問 = _切(q)
    問文 = ' '.join(問)
    if not 問:
        return q
    時式 = '|'.join(map(re.escape, 時))
    if any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問文) for w in 問不改)) or re.search('(?i)\\bhow many (?:' + 時式 + ')s?\\b', 問文) or re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 連)) + ') (?:' + 時式 + ')\\b', 問文):
        return q
    式 = re.compile('(?P<r>\\$?\\d[\\d,]*(?:\\.\\d+)?)(?P<x>(?: (?!(?:for|and|per|an?|each|every)\\b)[A-Za-z\\-]+){0,3}?) (?:' + '|'.join(map(re.escape, 連)) + ') (?P<t>' + 時式 + ') for (?P<n>\\d+|' + '|'.join(_字) + ') (?P<t2>' + 時式 + ')s?\\b(?! (?:a|an|each|every|per)\\b)', re.I)

    def 換(m):
        if m.group('t').lower() != m.group('t2').lower():
            return m.group(0)
        n = m.group('n').lower()
        n = Fraction(_字[n]) if n in _字 else Fraction(n)
        錢 = m.group('r').startswith('$')
        r = Fraction(m.group('r').lstrip('$').replace(',', ''))
        s = _數串(r * n)
        if s is None:
            return m.group(0)
        return ('$' if 錢 else '') + s + m.group('x')
    段們 = [m for s in 身 for m in 式.finditer(s)]
    if len(段們) < 2 or len({m.group('n').lower() for m in 段們}) < 2:
        return q
    新身 = [式.sub(換, s) for s in 身]
    if 新身 == 身:
        return q
    return ' '.join(新身 + 問)

def 反比工時(q: str) -> str | None:
    d = _表()
    人 = d.get('反比做事者') or []
    時 = d.get('時單位') or []
    if not 人 or not 時:
        return None
    身, 問 = _切(q)
    if not 問:
        return None
    數 = '(?:\\d+|' + '|'.join((k for k in _字 if k not in ('a', 'an'))) + ')'
    人式 = '|'.join(map(re.escape, sorted(人, key=len, reverse=True)))
    時式 = '(?:' + '|'.join(map(re.escape, 時)) + ')s?'
    身文, 問文 = (' '.join(身), ' '.join(問))
    身中 = re.search('(?i)\\b' + 數 + ' (?:[a-z]+ )?(?:' + 人式 + ')\\b[^.?!]*?\\b(?:in|takes?|took|need|needs|needed) ' + '(?:\\d+(?:\\.\\d+)?|' + 數 + ') ' + 時式 + '\\b', 身文)
    if not 身中:
        return None
    問時 = re.search('(?i)\\bhow (?:many ' + 時式 + '|long)\\b', 問文) and re.search('(?i)\\b' + 數 + ' (?:[a-z]+ )?(?:' + 人式 + ')\\b', 問文)
    問人 = re.search('(?i)\\bhow many (?:[a-z]+ )?(?:' + 人式 + ')\\b', 問文) and re.search('(?i)\\bin (?:\\d+(?:\\.\\d+)?|' + 數 + ') ' + 時式 + '\\b', 問文)
    if not (問時 or 問人):
        return None
    return f'【規則守門】人數×時間＝固定工作量（換人數問時間／換時間問人數是反比），這一版主路不讀：{身中.group(0)[:60]}'

def 時率跨日缺工時(q: str) -> str | None:
    d = _表()
    短 = d.get('日內單位') or []
    長 = d.get('日以上單位') or []
    連 = d.get('率連') or []
    續 = set(d.get('連續過程') or [])
    if not 短 or not 長 or (not 連):
        return None
    身, 問 = _切(q)
    if not 問:
        return None
    身文, 問文 = (' '.join(身), ' '.join(問))
    長式 = '|'.join(map(re.escape, 長))
    if not re.search('(?i)\\b(?:in|per|each|every|for|a|an|one|\\d+) (?:' + 長式 + ')s?\\b|\\b(?:daily|weekly|monthly|yearly)\\b', 問文):
        return None
    短式 = '|'.join(map(re.escape, 短))
    if re.search('(?i)\\b(?:' + 短式 + ')s?\\b', 問文):
        return None
    if re.search('(?i)\\b(?:\\d[\\d,]*(?:\\.\\d+)?|' + '|'.join((k for k in _字 if k not in ('a', 'an'))) + '|half an?) (?:' + 短式 + ')s?\\b|\\bopen\\b|\\bfrom \\d', 身文):
        return None
    for s in 身:
        m = re.search('(?i)\\d[\\d,]*(?:\\.\\d+)?(?: [A-Za-z\\-]+){0,3}? (?:' + '|'.join(map(re.escape, 連)) + ') (?:' + 短式 + ')\\b', s)
        if not m:
            continue
        前 = re.findall('[a-z]+', s[:m.start()].lower())
        if any((w in 續 for w in 前)):
            continue
        return f"【規則守門】時率（{m.group(0)}）換成{'／'.join(長[:2])}沒給一天工作幾小時：{s[:80]}"
    return None
