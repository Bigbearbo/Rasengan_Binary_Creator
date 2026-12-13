# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_數 = '\\$?\\d[\\d,]*(?:\\.\\d+)?'
_修 = '(?:new |more |old |other |extra )?'
_未知 = [(re.compile('\\b(?:a certain number of|a certain amount of|some)\\s+(?=' + _修 + '[a-z]+s\\b)', re.I), '{V} '), (re.compile('\\bat a certain price\\b', re.I), 'at ${V} each')]
_助 = {'is', 'are', 'was', 'were'}
_有 = {'has': 'does', 'have': 'do', 'had': 'did'}
_虛 = {'There', 'The', 'They', 'She', 'He', 'It', 'In', 'Now', 'A', 'An', 'Altogether', 'During', 'If', 'We', 'Each', 'Every', 'Last', 'This'}

def 開():
    return os.environ.get('英文讀解_七一反推', '1') != '0' and '--不要讀解_七一反推' not in sys.argv

def _原形(w):
    import 共用前處理 as 共
    return 共.原形(w)

def _句(q):
    return _句成.切句(q.strip(), '舊前瞻大寫')

def _值(s):
    return Fraction(s.replace('$', '').replace(',', ''))

def 成問(s):
    s = s.strip().rstrip('.')
    s = re.sub('^(?:Now|In total|Altogether|In all),?\\s+', '', s)
    s = re.sub('\\s+(?:now|in total|altogether|in all)\\b', '', s)
    if re.search('\\b(?:if|when|but|and)\\b', s, re.I):
        return None
    m = re.match('^(.*?)\\s+(\\w+)\\s+(?:up with\\s+)?(' + _數 + ')\\s+(.*)$', s)
    m2 = re.match('^(.*?)\\s+(\\w+)\\s+(?:up with\\s+)?(' + _數 + ')$', s)
    if m:
        主, 動, N, 後 = m.groups()
    elif m2 and m2.group(3).startswith('$'):
        主, 動, N = m2.groups()
        後 = ''
    else:
        return None
    if re.search('\\d', 主) or not 主:
        return None
    錢 = N.startswith('$')
    if 錢:
        物, 餘 = ('', 後)
    else:
        mm = re.match("([a-z][a-z' -]*?)(\\s+(?:in|at|on|during|from|for|of|to|with|by)\\b.*)?$", 後)
        if not mm:
            return None
        物, 餘 = (mm.group(1), mm.group(2) or '')
    up = ' up with' if 'up with' in s else ''
    主小 = 主 if re.match('^[A-Z][a-z]+$', 主) and 主 not in _虛 else 主[0].lower() + 主[1:]
    頭 = 'How much money' if 錢 else f'How many {物}'
    if 主.lower() == 'there' and 動 in _助:
        return (_值(N), f'{頭} {動} there{餘} now?')
    if 動 in _助:
        return (_值(N), f'{頭} {動} {主小}{餘}?')
    if 動 in _有:
        return (_值(N), f'{頭} {_有[動]} {主小} have{餘}?')
    原 = _原形(動)
    if up:
        助 = 'does' if 動.endswith('s') else 'do' if 動 == 原 else 'did'
    elif 原 == 動.lower():
        助 = 'do'
    elif 動.endswith('s') and 原 + 's' == 動 or 動.endswith('es'):
        助 = 'does'
    else:
        助 = 'did'
    return (_值(N), f'{頭} {助} {主小} {原}{up}{餘}?')

def 改寫(q):
    句 = _句(q)
    if len(句) < 3 or not 句[-1].endswith('?'):
        return None
    問, 身 = (句[-1], 句[:-1])
    if not re.match('(?i)^(how many|how much|what (?:is|was|were|are) the (?:price|cost|number))\\b', 問) or re.search('(?i)\\bmore\\b|\\bless\\b|\\bfewer\\b|\\bdifference\\b|\\bleft\\b|\\bremain', 問):
        return None
    全 = ' '.join(身)
    if sum((len(p.findall(全)) for p, r in _未知)) != 1:
        return None
    i, p, r = next(((i, p, r) for i, s in enumerate(身) for p, r in _未知 if p.search(s)))
    m = re.match('^(.*?)\\s+and\\s+(ends? up with .*)$', 身[i])
    if m:
        主 = re.match('^(\\S+)', m.group(1)).group(1)
        身 = 身[:i] + [m.group(1) + '.', 主 + ' ' + m.group(2)] + 身[i + 1:]
    果們 = []
    for j, s in enumerate(身):
        if j == i or len(re.findall(_數, s)) != 1:
            continue
        x = 成問(s)
        if x:
            果們.append((j, x))
    後們 = [x for x in 果們 if x[0] > i]
    果們 = 後們 or 果們
    if len(果們) != 1:
        return None
    j, (T, 新問) = 果們[0]
    新身 = [p.sub(r, s, count=1) if k == i else s for k, s in enumerate(身) if k != j]
    未句 = 新身[i if i < j else i - 1]
    if '${V}' in 未句:
        if not re.search('(?i)\\bprice\\b|\\bcost\\b|\\bhow much\\b', 問):
            return None
        物 = 'dollar'
    else:
        m物 = re.search('\\{V\\} ' + _修 + '([a-z]+)', 未句)
        if not m物:
            return None
        物 = m物.group(1)
        if 物 == 'ones':
            mq = re.match('(?i)^how many ' + _修 + '([a-z]+)\\b', 問)
            if not mq or not re.search('\\b' + re.escape(mq.group(1)) + '\\b', ' '.join(身[:i + 1])):
                return None
            物 = mq.group(1)
            新身 = [s.replace('{V} ' + m物.group(0)[4:], '{V} ' + m物.group(0)[4:-4] + 物) if '{V}' in s else s for s in 新身]
        問字 = {_原形(w.lower()) for w in re.findall('[A-Za-z]+', 問)}
        if _原形(物) not in 問字:
            return None
    人未 = re.match('^([A-Z][a-z]+)\\b', 身[i])
    人果 = re.match('^([A-Z][a-z]+)\\b', 身[j])
    if 人未 and 人果 and (人未.group(1) not in _虛) and (人果.group(1) not in _虛) and (人未.group(1) != 人果.group(1)):
        return None
    return (' '.join(新身) + ' ' + 新問, T, f'未知量 {物}；結果句「{身[j]}」→「{新問}」')

def 適用(q):
    return bool(re.search('(?i)\\bsome\\b|\\ba certain\\b|\\bthe same (?:number|amount) of\\b', q))
中 = []

def 解(q, 前推解):
    if 中 or not 開():
        return None
    中.append(1)
    try:
        return _解(q, 前推解)
    except Exception:
        return None
    finally:
        中.pop()
_未知重述 = re.compile('(?i)\\b(?:a certain|every certain|some)\\s+(?:amount|number|period|length|time|distance)\\b(?:\\s+of\\s+[a-z]+)?|\\b(?:a|every) certain\\b')

def 重述刪句(q):
    if os.environ.get('英文讀解_七三重述', '1') == '0':
        return None
    句 = _句(q)
    if len(句) < 3 or not 句[-1].endswith('?'):
        return None
    問, 身 = (句[-1], 句[:-1])
    中們 = [i for i, s in enumerate(身) if _未知重述.search(s)]
    if len(中們) != 1:
        return None
    i = 中們[0]
    數未 = re.findall('\\d[\\d,]*(?:\\.\\d+)?', 身[i])
    數問 = set(re.findall('\\d[\\d,]*(?:\\.\\d+)?', 問))
    if not 數未 or any((n not in 數問 for n in 數未)):
        return None
    餘 = [s for k, s in enumerate(身) if k != i]
    帶數 = '\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twice|half)\\b'
    if not any((re.search(帶數, s, re.I) for s in 餘)):
        return None
    主 = re.match('^((?:A|An|The) [a-z]+|[A-Z][a-z]+)\\b', 身[i])
    if i < len(餘):
        s = re.sub('^(?:At this rate|At that rate|At the same rate),\\s*', '', 餘[i])
        if 主 and 主.group(1) not in _虛:
            s = re.sub('^(?:it|he|she|they)\\b', 主.group(1), s[0].lower() + s[1:]) if re.match('(?i)^(?:it|he|she|they)\\b', s) else s
        餘[i] = s[0].upper() + s[1:]
    return (' '.join(餘 + [問]), ' '.join([s for s in 餘 if re.search(帶數, s, re.I)] + [問]), f'未知句「{身[i]}」只是問句的重述（數全在問句）→ 刪掉前推')
_等句 = re.compile('(?i)^(?P<a>[a-z]+) and (?P<b>[a-z]+) (?:have|has|had)\\s+(?:[a-z]+\\s+)?the same (?:number|amount) of (?P<x>[a-z]+)\\b[^.?!]*[.!]?$')

def _點們(樣, 前推解, 代):
    out = []
    for v in 代:
        r = 前推解(樣.replace('{V}', str(v)))
        if not r or r.get('status') != 'ok':
            return None
        out.append((v, Fraction(str(r.get('value')))))
    return out

def _一次(點):
    (x0, y0), (x1, y1), (x2, y2) = 點
    k = (y1 - y0) / (x1 - x0)
    if y2 != y0 + k * (x2 - x0):
        return None
    return (k, y0 - k * x0)

def 等量(q, 前推解):
    if os.environ.get('英文讀解_七四等量', '1') == '0':
        return None
    t = re.sub('\\s+([.,?!])', '\\1', q.strip())
    句 = _句成.切句(t)
    if len(句) < 3 or not 句[-1].endswith('?'):
        return None
    問, 身 = (句[-1], 句[:-1])
    mq = re.match('(?i)^how many (?P<x>[a-z]+) (?:has|have|does|do|did) (?P<c>[a-z]+)\\b', 問)
    if not mq:
        return None
    等們 = [(i, _等句.match(s)) for i, s in enumerate(身) if _等句.match(s)]
    if len(等們) != 1:
        return None
    i, me = 等們[0]
    A, B, C, X = (me.group('a').lower(), me.group('b').lower(), mq.group('c').lower(), mq.group('x').lower())
    if C in (A, B) or A == B or me.group('x').lower() != X:
        return None
    餘 = [s for k, s in enumerate(身) if k != i]
    拆 = []
    for s in 餘:
        m = re.match('(?i)^(.*\\S)\\s+and\\s+(' + A + '|' + B + ')\\b(.*)$', s)
        拆 += [m.group(1).rstrip(',') + '.', m.group(2) + m.group(3)] if m else [s]
    if any((re.search('(?i)^' + C + '\\b[^.?!]*\\d', s) for s in 拆)):
        return None
    if not all((re.search('(?i)\\b' + n + '\\b', ' '.join(拆)) for n in (A, B, C))):
        return None

    def 大(s):
        for n in (A, B, C):
            s = re.sub('(?i)\\b' + n + '\\b', n.capitalize(), s)
        return s[0].upper() + s[1:]
    身新 = ' '.join((大(s) for s in [f'{C} has {{V}} {X}.'] + 拆))
    已 = set(re.findall('\\d+', q))
    代 = [v for v in (7, 11, 13, 17, 19, 23, 29, 31) if str(v) not in 已][:3]
    式 = []
    for n in (A, B):
        點 = _點們(身新 + f' How many {X} does {n.capitalize()} have?', 前推解, 代)
        f = _一次(點) if 點 else None
        if not f:
            return None
        式.append(f)
    (ka, ba), (kb, bb) = 式
    if ka == kb:
        return None
    ans = (bb - ba) / (ka - kb)
    if ans <= 0:
        return None
    值 = int(ans) if ans.denominator == 1 else float(ans)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '拒因': '', '過程': [f'讀英文七四 等量反推：「{身[i]}」→ {A}＝{B}；{C} 的 {X} 當未知量 V', f'前推題：{身新}', f'{A}＝{ka}V+{ba}；{B}＝{kb}V+{bb} → V＝{值}']}

def _解(q, 前推解):
    x = 改寫(q)
    if not x:
        y = 重述刪句(q)
        if not y:
            return 等量(q, 前推解)
        全題, 精題, 說 = y
        for 新題 in dict.fromkeys((全題, 精題)):
            r = 前推解(新題)
            if r and r.get('status') == 'ok':
                break
        else:
            return None
        r = dict(r)
        r['過程'] = [f'讀英文七三 {說}', f'前推題：{新題}'] + list(r.get('過程') or [])
        return r
    樣, T, 說 = x
    已 = set(re.findall('\\d+', q))
    代 = [v for v in (7, 11, 13, 17, 19, 23, 29, 31) if str(v) not in 已][:3]
    點 = []
    for v in 代:
        try:
            r = 前推解(樣.replace('{V}', str(v)))
        except Exception:
            return None
        if not r or r.get('status') != 'ok':
            return None
        try:
            點.append((v, Fraction(str(r.get('value')))))
        except (ValueError, ZeroDivisionError):
            return None
    (x0, y0), (x1, y1), (x2, y2) = 點
    if y1 == y0:
        return None
    k = (y1 - y0) / (x1 - x0)
    if y2 != y0 + k * (x2 - x0):
        return None
    ans = x0 + (T - y0) / k
    if ans <= 0:
        return None
    值 = int(ans) if ans.denominator == 1 else float(ans)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '拒因': '', '過程': [f'讀英文七一 未知量雙代入反推：{說}', f'前推題：{樣}', f'代入 {[(a, str(b)) for a, b in 點]} → 一次式 斜率 {k} → {T} 時 未知量＝{值}']}
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 英文讀解 as Y
    print(解(sys.argv[1], Y.解))
