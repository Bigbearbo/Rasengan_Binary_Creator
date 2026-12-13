# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
import 規則語言 as _規語
import 單位換算 as _單換

def 概念開():
    return os.environ.get('量概念_錢幣', '1') != '0'
_舊面額 = {'penny': 1, 'pennies': 1, 'nickel': 5, 'nickels': 5, 'dime': 10, 'dimes': 10, 'quarter': 25, 'quarters': 25, 'half-dollar': 50, 'half-dollars': 50, 'half dollar': 50, 'half dollars': 50}
_舊單數 = ('penny', 'nickel', 'dime', 'quarter', 'half-dollar', 'half dollar')

def _分每元():
    v = _單換.倍('dollar', 'cent') if 概念開() else None
    return Fraction(v) if v else Fraction(100)

def _面額表():
    if not 概念開():
        return _舊面額
    try:
        值 = _規語.值('量·錢幣', '面值')
        return {w: int(Fraction(str(v)) * _分每元()) for w, v in 值.items()} or _舊面額
    except Exception:
        return _舊面額

def _單數們():
    if not 概念開():
        return _舊單數
    try:
        return tuple((w for w, v in _規語.值('量·錢幣', '數').items() if v == '單')) or _舊單數
    except Exception:
        return _舊單數

def _幣式():
    if not 概念開():
        return '(?:half[- ]dollars?|pennies|penny|nickels?|dimes?|quarters?)'
    try:
        return _規語.編譯('量·錢幣').replace('half\\-dollar', 'half[- ]dollar').replace('half dollar', 'half[- ]dollar')
    except Exception:
        return '(?:half[- ]dollars?|pennies|penny|nickels?|dimes?|quarters?)'
面額 = _面額表()
_詞數 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_詞數.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'a': 1, 'an': 1})
_數 = '(?:\\d[\\d,]*|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|five|six|seven|eight|nine))?|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|a|an)'
_幣 = _幣式()
_片 = '(?P<n>' + _數 + ') (?:(?:shiny|old|new|silver|gold|copper|state|more|extra) )?(?P<c>' + _幣 + ')\\b(?! of\\b|-| that\\b| as\\b| the\\b| (?:will|of|was|is|are|were)\\b)'
_串 = re.compile('(?i)\\b' + _片.replace('?P<n>', '?:').replace('?P<c>', '?:') + '(?:(?:,? and |, |,? plus )' + _片.replace('?P<n>', '?:').replace('?P<c>', '?:') + ')*')
_鈔片 = '(?P<bn>' + _數 + ') (?P<bv>' + _數 + ')[- ]dollar ' + _規語.編譯('量·錢幣·紙鈔') + '\\b' if 概念開() else None
if _鈔片:
    _無名片 = '(?:' + _片.replace('?P<n>', '?:').replace('?P<c>', '?:') + '|' + _鈔片.replace('?P<bn>', '?:').replace('?P<bv>', '?:') + ')'
    _串 = re.compile('(?i)\\b' + _無名片 + '(?:(?:,? and |, |,? plus )' + _無名片 + ')*')
_幣或鈔 = '(?:' + _片 + ')|(?:' + _鈔片 + ')' if _鈔片 else _片
_問錢 = re.compile('(?i)\\bhow much (?:money|change|did|does|do|will|would|is|was|are|were|in (?:cents|dollars)|,? in (?:cents|dollars))\\b|\\bhow many (?:cents|dollars)\\b|\\bin (?:cents|dollars)\\b|\\btotal (?:value|amount)\\b|\\bhow much\\b')
_上位 = _規語.編譯('量·錢幣·上位') if 概念開() else '(?:coins?)'
_問枚 = re.compile('(?i)\\bhow many (?:(?:more|fewer|of (?:the|her|his|their) )?)(?:' + _幣 + '|' + _上位 + ')\\b|\\bwhat ' + _上位 + '\\b')

def 開():
    return os.environ.get('英文讀解_七六錢幣', '1') == '1'

def 漏算開():
    return os.environ.get('英文讀解_七七錢幣漏算', '1') == '1'
_別錢 = re.compile('(?i)\\$\\d|\\b\\d[\\d,.]* (?:dollars?|cents?)\\b|\\bhalf a dollar\\b|\\b(?:a|one) dollar\\b')

def 漏算適用(q):
    m問 = re.search('[^.?!]*\\?\\s*$', q.strip())
    身 = q.strip()[:m問.start()] if m問 else q
    return bool(_別錢.search(身)) and 改寫(q) is not None

def _值(s):
    s = s.lower().replace(',', '')
    if s.isdigit():
        return int(s)
    if '-' in s:
        a, b = s.split('-', 1)
        return _詞數[a] + _詞數[b]
    return _詞數[s]

def _元(分):
    f = Fraction(分) / _分每元()
    return f'${int(f)}' if f.denominator == 1 else f'${float(f):.2f}'

def _分(t):
    return f'{t} cent' + ('' if t == 1 else 's')

def 適用(q):
    return bool(re.search('(?i)\\b' + _幣 + '\\b', q))

def _同枚數(q, 問):
    if not re.search('(?i)\\b' + _規語.編譯('量·錢幣·同枚數') + '\\b', q):
        return None
    m = re.search('(?i)\\$(?P<x>\\d+(?:\\.\\d+)?) (?:in|worth of) (?P<l>' + _幣 + '(?:(?:,? and |, )' + _幣 + ')+)\\b', q)
    if not m:
        return None
    種們 = re.findall('(?i)' + _幣, m.group('l'))
    m問 = re.search('(?i)\\bhow many (' + _幣 + ')\\b', 問)
    if len(set((w.lower() for w in 種們))) != len(種們) or not m問 or (not any((m問.group(1).lower().rstrip('s') == w.lower().rstrip('s') for w in 種們))):
        return None
    組 = sum((面額.get(w.lower(), 0) for w in 種們))
    if not 組 or any((w.lower() not in 面額 for w in 種們)):
        return None
    一枚 = ' and '.join(('one ' + next((k for k, v in 面額.items() if v == 面額[w.lower()] and k in _單數們()), w) for w in 種們))
    q2 = f"Each set of {一枚} costs {_元(組)}. You have ${m.group('x')}. How many sets can you buy?"
    return (q2, f"錢幣同枚數：一組＝{組}¢（{'＋'.join(種們)}）")

def 改寫(q):
    q = re.sub('(\\d+)\\s?¢', '\\1 cents', q)
    m問 = re.search('[^.?!]*\\?\\s*$', q.strip())
    問 = m問.group(0) if m問 else ''
    if 問 and _問枚.search(問) and 概念開():
        return _同枚數(q, 問)
    if not 問 or _問枚.search(問) or (not _問錢.search(問)):
        return None
    if re.search('(?i)\\b(?:some|a number of|a certain number of|several|many|a few|a bunch of|all of (?:her|his|their|the)) ' + _幣, q):
        return None
    要分 = bool(re.search('(?i)\\bcents?\\b', 問))
    if not 要分 and (not re.search('(?i)\\bdollars?\\b|\\$', 問)):
        身 = q.strip()[:m問.start()]
        if re.search('(?i)\\b\\d[\\d,]* cents?\\b', 身) and (not re.search('(?i)\\$|\\bdollars?\\b', 身)):
            要分 = True
        elif _鈔片 and re.search('(?i)' + _鈔片, 身) and (not re.search('(?i)\\b\\d[\\d,]* cents?\\b', 身)):
            pass
        elif not _別錢.search(身):
            return None
    換們 = []

    def 換串(m):
        s = m.group(0)
        if 概念開() and _規語.例外('量·錢幣', q[max(0, m.start() - 12):m.end() + 16]):
            return s
        全們 = list(re.finditer('(?i)' + _幣或鈔, s))
        鈔們 = [x for x in 全們 if _鈔片 and x.group('bn')]
        單們 = [x for x in 全們 if x not in 鈔們]
        if not 單們:
            return s
        for x in 單們:
            多 = _值(x.group('n')) != 1
            if 多 != (x.group('c').lower() not in _單數們()):
                return s
        if len(單們) == 1 and (not 鈔們) and (單們[0].group('n').lower() in ('a', 'an', 'one', '1')):
            前 = q[max(0, m.start() - 25):m.start()].lower()
            if not re.search('\\b(?:pays?|paid|pulls? out|finds?|found|costs?|for|with|gives?|gave|adds?|added|has|had|have|of)\\s*$', 前):
                return s
        總 = sum((_值(x.group('n')) * (面額.get(x.group('c').lower()) or 面額[x.group('c').lower().replace('-', ' ')]) for x in 單們))
        總 += sum((_值(x.group('bn')) * _值(x.group('bv')) * int(_分每元()) for x in 鈔們))
        換們.append(f'{s}＝{總}¢')
        return _分(總) if 要分 else _元(總)
    q2 = _串.sub(換串, q)
    if not 換們:
        return None
    剩幣 = '|'.join((re.escape(w).replace('\\ ', ' ') for w in sorted(面額, key=len, reverse=True) if w != 'quarter'))
    if re.search('(?i)\\b(?:' + 剩幣 + ')\\b', q2) or re.search('(?i)\\b(?:a|one|the|each|per|every) quarter\\b(?! of)', q2):
        return None
    if 要分:
        倍 = _分每元()
        q2 = re.sub('\\$(\\d+(?:\\.\\d+)?)', lambda m: _分(int(round(Fraction(m.group(1)) * 倍))), q2)
        q2 = re.sub('(?i)\\bhalf a dollar\\b', _分(int(倍 / 2)), q2)
        q2 = re.sub('(?i)\\bthree-fourths of a dollar\\b', _分(int(倍 * 3 / 4)), q2)
        q2 = re.sub('(?i)\\b(\\d+) dollars?\\b', lambda m: _分(int(int(m.group(1)) * 倍)), q2)
        q2 = re.sub('(?i)\\b(?:a|one) dollar\\b', _分(int(倍)), q2)
    else:
        q2 = re.sub('(?i)\\b(\\d+) cents?\\b', lambda m: _元(int(m.group(1))), q2)
        q2 = re.sub('(?i)\\bhalf a dollar\\b', _元(_分每元() / 2), q2)
        q2 = re.sub('(?i)\\bthree-fourths of a dollar\\b', _元(_分每元() * 3 / 4), q2)
    if q2 == q:
        return None
    return (q2, '錢幣換成錢：' + '；'.join(換們) + ('（問 cents）' if 要分 else '（問 dollars）'))

def 外層讀(讀, q2):
    if not 概念開():
        return 讀(q2)
    import threading
    out = {}

    def 跑():
        try:
            out['r'] = 讀(q2)
        except Exception:
            out['r'] = None
    import contextvars
    ctx = contextvars.copy_context()
    舊 = threading.stack_size()
    try:
        threading.stack_size(64 * 1024 * 1024)
        t = threading.Thread(target=ctx.run, args=(跑,), daemon=True)
        t.start()
    finally:
        threading.stack_size(舊)
    t.join()
    return out.get('r')

def _乾淨(r):
    return r is not None and r.get('status') == 'ok' and (not r.get('推測')) and (r.get('value') is not None) and (r['value'] > 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r.get('過程', ()))))

def 蓋開():
    return os.environ.get('英文讀解_七七錢幣蓋', '1') == '1'

def 蓋(q, r, 讀):
    g = 改寫(q)
    if g is None or r.get('value') is None:
        return None
    q2, 說 = g
    r2 = 讀(q2)
    if not _乾淨(r2) or r2['value'] == r['value'] or r2['value'] * 100 == r['value'] or (r['value'] * 100 == r2['value']):
        return None
    return dict(r2, 過程=list(r2['過程']) + [f"（讀英文七七 錢幣蓋：主讀法答 {r['value']}，{說} 重讀答 {r2['value']}｜{q2[-160:]}）"])

def 解(q, 讀):
    g = 改寫(q)
    if g is None:
        return None
    q2, 說 = g
    r = 外層讀(讀, q2)
    if not _乾淨(r):
        return None
    return dict(r, 過程=list(r['過程']) + [f'（讀英文七六 {說}｜{q2[-160:]}）'])
