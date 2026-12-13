# -*- coding: utf-8 -*-
import re
import 字組 as _字

def _rx():
    return re.compile("^(?P<主>[A-Za-z][\\w' ]*?) (?P<動>[a-z]+) (?P<n>\\d[\\d,.]*) (?P<u>[a-z]+(?: [a-z]+)?) (?:" + _字.選('速率時段開頭') + ') (?P<t>' + _字.選('率時間單位') + ')s?\\b(?P<尾>[^.?!]*)[.!]?$')

def 讀(句):
    s = re.sub('\\s+', ' ', str(句)).strip()
    m = _rx().match(s)
    if not m:
        return None
    if re.search('\\b' + _字.選('指回率') + '\\b', s, re.I):
        return None
    if re.search('\\b' + _字.選('時長介詞') + ' (?:\\d[\\d.]*|an?|one|two|three|four|five|six) (?:more )?' + _字.選('時段單位') + '\\b', m.group('尾') + ' ' + s[:m.start('n')]):
        return None
    n = m.group('n').replace(',', '')
    單 = m.group('u').split()[-1]
    單位 = f"{單}/{m.group('t')}"
    主 = m.group('主').strip()
    return {'主': 主, '動': m.group('動'), '量': n, '單位': 單位, '列': f'背 率({主}, {單位}, {n})'}
if __name__ == '__main__':
    for t in ['The cyclist rode 12 miles in 1 hour.', 'Ann reads 20 pages per hour.', 'He walked 3 miles per hour for 2 hours.', 'She rode at that speed for 3 hours.', 'Tom has 5 apples.']:
        print(t, '→', 讀(t))
