# -*- coding: utf-8 -*-
import re
import sys
from 拆解共用 import _取

def _人外():
    from 拆解第八步 import _八人外
    return _八人外

def 大修開():
    v = _取('四七零')
    return (v is None or v == '' or str(v) in ('1', 'True', 'true')) and '--不要讀解_大修拆' not in sys.argv
import 字組 as _字
_大動 = '(?:[a-z]+ed|[a-z]+s|' + _字.選('助動詞') + '|' + _字.選('過去式不規則') + '|' + _字.選('否定助動詞') + ')'
_大主 = "(?:[A-Z][a-z]+(?:'s [a-z]+)?|" + _字.選('主詞代名詞', 首大寫=True) + '|' + _字.選('限定詞') + ' [a-z]+(?: [a-z]+)?)'
_大子句RE = re.compile('^' + _大主 + ' (?:' + _字.選('句中副詞') + ' )?' + _大動 + '\\b')
_大時RE = re.compile('^(' + _字.選('句首時間介詞') + ' the [a-z]+(?: [a-z]+)?, |' + _字.選('句首時間介詞') + ' ' + _字.選('句首時間名') + ', |' + _字.選('句首時間固定') + ', |' + _字.選('句首時間指示') + ' [a-z]+, )')

def _大有子句(s):
    return bool(_大子句RE.match(s.strip()))

def _大句(s):
    s = s.strip().rstrip(',').strip()
    if not s:
        return s
    s = s[0].upper() + s[1:]
    return s if s[-1] in '.?!' else s + '.'

def _大子句切(s):
    body = s.rstrip().rstrip('.')
    m時 = _大時RE.match(body)
    時 = m時.group(1) if m時 else ''
    主體 = body[len(時):]
    m = re.match('^(?P<SV>' + _大主 + ' ' + _大動 + ') (?P<o1>(?:the|his|her|their|a) [a-z]+(?: [a-z]+)?) (?P<p>for|in|at|on) (?P<r1>.+?),? and (?P<o2>(?:the|his|her|their|a) [a-z]+(?: [a-z]+)?) (?P=p) (?P<r2>.+)$', 主體)
    if m and re.search('\\d', m.group('r1')) and re.search('\\d|\\b(?:twice|half|times)\\b', m.group('r2')):
        return [_大句(時 + f"{m.group('SV')} {m.group('o1')} {m.group('p')} {m.group('r1')}"), _大句(時 + f"{m.group('SV')} {m.group('o2')} {m.group('p')} {m.group('r2')}")]
    m = re.match('^(' + _字.選('從句連接詞') + ') (.+?), (.+)$', 主體)
    if m and _大有子句(m.group(2)) and _大有子句(m.group(3)):
        return [_大句(時 + m.group(2)), _大句('Then ' + m.group(3))]
    切RE = re.compile('(?:,? ' + _字.選('對等切點') + ' |, and (?=after )|, and (?=' + _字.選('句中時間副詞') + ',? ' + _大主 + ' ' + _大動 + '\\b)|, and (?=' + _大主 + ' ' + _大動 + '\\b)| and (?=(?:it|he|she|they) ' + _大動 + '\\b))')
    片, a = ([], 0)
    for m in 切RE.finditer(主體):
        左 = 主體[a:m.start()]
        右 = 主體[m.end():]
        右子 = re.sub('^(?:after \\d[\\d.]* (?:more )?[a-z]+,? |' + _字.選('句中時間副詞') + ',? )', '', 右)
        if not _大有子句(左) or not _大有子句(右子):
            continue
        片.append((左, m.group(0).strip(' ,')))
        a = m.end()
    if not 片:
        return None
    片.append((主體[a:], None))
    out, 前詞 = ([], None)
    for k, (x, 詞) in enumerate(片):
        x = x.strip()
        if 前詞 == 'and now':
            x = 'now ' + x
        elif 前詞 == 'and then':
            x = 'then ' + x
        if k == 0 or (時 and (not _大時RE.match(_大句(x))) and (not re.match('(?i)' + _字.選('時序開頭') + '\\b', x))):
            x = 時 + x
        out.append(_大句(x))
        前詞 = 詞
    return out

def _大列舉(s):
    body = s.rstrip().rstrip('.')
    m = re.match('^(?P<頭>.+?\\b' + _字.選('共用頭動詞') + '(?: [A-Z][a-z]+)?) (?P<列>(?:another )?\\d.*)$', body)
    if not m:
        return None
    項 = re.split(',? and (?=(?:another )?\\d)|, (?=(?:another )?\\d)', m.group('列'))
    if len(項) < 2 or not all((re.match('(?:another )?\\d[\\d.,]* [a-z]+', x) for x in 項)):
        return None
    return [_大句(m.group('頭') + ' ' + re.sub('^another ', '', x.strip())) for x in 項]

def _大修飾(s):
    t = re.sub('(\\d)"', '\\1 inches', s)
    m = re.search('\\b(?P<own>' + _字.選('所有格代名詞') + "|[A-Z][a-z]+'s) (?P<n>\\d[\\d.]*) (?P<u>" + _字.選('屬性單位') + ') (?P<a>' + _字.選('屬性形容') + ') (?P<x>[a-z]+)\\b', t)
    if m:
        主 = re.match('([A-Z][a-z]+)\\b', t)
        own = m.group('own')
        if own in _字.字('所有格代名詞') and 主 and (主.group(1) not in _人外()):
            own = 主.group(1) + "'s"
        新 = t[:m.start()] + f"{own} {m.group('x')}" + t[m.end():]
        return [_大句(f"{own} {m.group('x')} is {m.group('n')} {m.group('u')} {m.group('a')}"), _大句(新)]
    m = re.search(',? in (?P<n>\\d[\\d.]*)[- ](?P<u>[a-z]+) (?P<x>[a-z]+?)s,? ', t)
    重單 = _字.對('包裝單位動詞')
    if m and m.group('u') in 重單:
        新 = re.sub('\\s+', ' ', t[:m.start()] + ' ' + t[m.end():])
        return [_大句(新), _大句(f"Each {m.group('x')} {重單[m.group('u')]} {m.group('n')} {m.group('u')}s")]
    m = re.search(' at (?P<n>\\d[\\d.]*) (?P<u>' + _字.選('距離單位') + ') (?:per|an|a) (?P<t>' + _字.選('率時間單位') + ')\\b', t)
    if m:
        名 = [x for x in re.findall("\\b([A-Z][a-z]+)\\b(?!'s)", t[:m.start()]) if x not in _人外()]
        if 名:
            return [_大句(t[:m.start()] + t[m.end():]), _大句(f"{名[0]}'s speed is {m.group('n')} {m.group('u')} per {m.group('t')}")]
    return None

def _給原形():
    if '給原' not in _快:
        原 = set()
        for w in _字.字('給動詞'):
            c = _字.卡(w) or {}
            原.add(c.get('原形') or w)
            原.update(c.get('同義') or [])
        _快['給原'] = 原
    return _快['給原']
_快 = {}

def 還回改寫(s):
    import 移轉帳
    段們 = re.split('(,? and then |, then |; then |, and |; )', s)
    改 = False
    for i in range(0, len(段們), 2):
        p = 段們[i]
        尾 = re.search('[.!]?\\s*$', p).group(0)
        身 = p[:len(p) - len(尾)] if 尾 else p
        r = 移轉帳.讀句(身, 寬=True)
        if not r or r['型'] != '給' or (not r['還']):
            continue
        v = r['動']
        c = _字.卡(v) or {}
        if 移轉帳._方向(v) != '給' and (c.get('原形') or v) not in _給原形():
            continue
        新v = 'gave' if v.endswith('ed') or v in ('gave', 'sent', 'lent', 'brought') else 'gives' if v.endswith('s') else 'give'
        段們[i] = f"{r['pre']}{r['主']} {新v} {r['量']}{(' ' + r['物'] if r['物'] else '')} to {r['對']}{尾}"
        改 = True
    t = ''.join(段們)
    return [t] if 改 and t != s else None

def _大補回(短):
    out = []
    for s in 短:
        t = s
        if out and (not t.rstrip().endswith('?')) and re.match('^\\$?\\d[\\d,.]* [a-z]+', t) and (not re.search('\\b' + _字.選('補回助動詞') + '\\b', t)):
            m = re.match('^(' + _大主 + ' (?:' + _字.選('補回副詞') + ' )?' + _大動 + ') \\$?\\d', out[-1])
            if m:
                t = _大句(m.group(1) + ' ' + t.rstrip('.'))
        m = re.match('^(Only |Just )?(\\d[\\d,]*) ((?:actually |only )?' + _字.選('被動助動詞') + ')\\b(.*)$', t)
        if m and out:
            物 = re.findall('\\b\\d[\\d,]* ([a-z]+s)\\b', ' '.join(out[-2:]))
            if 物:
                t = _大句(f"{m.group(1) or ''}{m.group(2)} {物[-1]} {m.group(3)}{m.group(4).rstrip('.')}")
        out.append(t)
    return out

def _大問若(q):
    m = re.match('^If (?P<c>[^,?]+), (?P<q>(?:how|what|which|who)\\b.+\\?)$', q.strip())
    if not m or not re.search('\\d', m.group('c')) or re.search('\\b' + _字.選('假設詞') + '\\b', m.group('c')):
        return None
    c = re.sub('^(' + _字.選('第三人稱單數') + ') (' + _字.選('原形補s動詞') + ')\\b', lambda x: f'{x.group(1)} {x.group(2)}s', m.group('c'))
    return [_大句(c), m.group('q')[0].upper() + m.group('q')[1:]]

def 大修拆(短, 報):
    out = []
    for s in 短:
        s = re.sub('(\\d)"(?=\\s|[.,?])', '\\1 inches', s)
        if s.rstrip().endswith('?'):
            r = _大問若(s)
            if r:
                報.append('問句若抽出')
            out += r or [s]
            continue
        片 = [s]
        import 概念觸發 as _觸
        for 概 in _觸.概念們('拆句'):
            名, f = (概['概念'], _觸.函式(概['函式']))
            新 = []
            for x in 片:
                r = f(x) if _觸.觸發(概, x) else None
                if r and (len(r) >= 2 or r[0] != x):
                    報.append(名)
                    新 += r
                else:
                    新.append(x)
            片 = 新
        out += 片
    補 = _大補回(out)
    if 補 != out:
        報.append('省略補回')
    return 補
