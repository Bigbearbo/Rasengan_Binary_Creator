# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 題文正規
_我 = 'A1線第七十五任'

def 開(名=''):
    if os.environ.get('A1七五') == '0':
        return False
    return not 名 or f'--不要A1七五{名}' not in sys.argv

def _ER():
    import 英文讀解 as ER
    return ER
_存入RX = None

def _存入樣():
    ER = _ER()
    global _存入RX
    if _存入RX is None:
        _存入RX = re.compile('(?:(?:Then|Later|Next|After that|Afterwards|Also),? )?(?P<s>' + ER._NAME + '|[Hh]e|[Ss]he|[Tt]hey) (?:also |then |later )?(?P<v>put|puts|placed|places|deposited|deposits|deposit|stashed|stashes|moved|moves|transferred|transfers)(?: away)? (?P<n>' + ER._NUM + ') (?P<x>dollars?)(?: of (?:his|her|their) (?:money|savings|salary|paycheck|earnings))? (?:in|into|to) (?:(?:his|her|their|a|the|a new) )?(?P<loc>savings(?: account)?|(?:piggy )?bank(?: account)?|savings bank|bank savings)')
    return _存入RX

def 存入(w, t0):
    import 英文讀解_A1百十 as _A110
    if _A110.合帳(w, t0):
        return True
    if not 開('存入') or not hasattr(w, '帳'):
        return False
    ER = _ER()
    m = _存入樣().fullmatch(t0.strip().rstrip('.'))
    if not m:
        return False
    主 = ER._主(w, m.group('s'))
    w.已見人.add(主)
    物 = ER._物(m.group('x'))
    場 = '@savings' if 'saving' in m.group('loc') else '@bank'
    ER._事件(w, 主, 物, m.group('v'), ER._字(w, m.group('n')), '-', 對方=場)
    return True
_倍字 = {'doubled': 2, 'doubles': 2, 'tripled': 3, 'triples': 3, 'quadrupled': 4, 'quadruples': 4, 'quintupled': 5, 'quintuples': 5, 'sextupled': 6, 'halved': Fraction(1, 2), 'halves': Fraction(1, 2)}
_倍RX = re.compile('\\b(?:' + '|'.join(_倍字) + ')\\b', re.I)

def 有倍增(t):
    return 開('倍增') and bool(_倍RX.search(t))

def 倍增(w, t):
    ER = _ER()
    s = t.strip().rstrip('.')
    s = re.sub('^(?:(?:The|the) (?:next|following|second|third) (?:year|month|week|day|season|spring|summer|fall|winter)|Then|Later|Next|After that|Afterwards|A (?:year|month|week) later|Over the (?:next|following) [a-z]+),? ', '', s)
    m = re.fullmatch('(?P<s>' + ER._NAME + '|[Hh]e|[Ss]he|[Tt]hey) (?:then |later |also )?(?P<v>' + '|'.join(_倍字) + ') (?:the (?:number|amount|count) of (?:(?:his|her|their|the) )?|(?:his|her|their) )(?P<x>[a-z]+(?: [a-z]+)?)(?: (?:on|in|at) (?:his|her|their|the) [a-z]+(?: [a-z]+)?)?', s)
    if not m:
        return False
    B = ER._帳(w)
    主 = ER._主(w, m.group('s'))
    物 = ER._物(m.group('x'))
    k = ER._找帳(w, 主, 物, 開新=False)
    if not k or k not in B.帳:
        return False
    f = Fraction(_倍字[m.group('v').lower()])
    v = w.新('s')
    w.eqs.append(ER.加(ER.變(v), ER.乘(B.帳[k], f), -1))
    B.帳[k] = ER.變(v)
    B.末物, B.末主 = (k[1], 主)
    w.寫(f"短句：（倍增動詞，A1七五）{主} {m.group('v')} {k[1]}：{v} = 前帳 × {f}")
    return True
_親 = '(?:sister|brother|mother|mom|father|dad|friend|best friend|cousin|son|daughter|aunt|uncle|grandma|grandmother|grandpa|grandfather|neighbor|wife|husband|niece|nephew|classmate|roommate|coworker|teammate|little sister|little brother|older sister|older brother|younger sister|younger brother)'
_同RX = re.compile('\\b(?:his|her|their|my) ' + _親 + ',? (?P<n>[A-Z][a-z]+)\\b,?')

def 同位(w, t, 試讀):
    if not 開('同位') or not _同RX.search(t):
        return False
    t1 = _同RX.sub(lambda m: m.group('n'), t)
    if t1 == t:
        return False
    if 試讀(w, t1):
        w.A75同位 = getattr(w, 'A75同位', []) + [t1]
        return True
    return False

def 補讀(w, t, 試讀):
    import 英文讀解_A1百九 as _A109
    if _A109.補讀(w, t, 試讀):
        return True
    if not 開():
        return False
    if 同位(w, t, 試讀):
        return True
    if 有倍增(t) and (not re.search('\\d', t)):
        if 倍增(w, t):
            return True
        raise _ER().拒(f'A1七五 倍增動詞讀不出（不能當背景）：{t}')
    return False

def 挑項(w, 篩, 尾):
    import 英文讀解_A1七八 as _A78
    篩78, 說78 = _A78.時段挑(w, 篩, 尾)
    if 說78:
        return (篩78, 說78)
    if not 開('挑項'):
        return (篩, None)
    m = re.fullmatch('on (?:the |his |her |their |all (?:the |of the )?|those |these )?(?P<x>[a-z]+(?: [a-z]+)?)', 尾.strip())
    if not m or not any((e.get('單價物') for e in 篩)):
        return (篩, None)
    ER = _ER()
    if not all((e.get('單價物') for e in 篩)):
        raise ER.拒(f'A1七五 挑項：問句尾巴「{尾.strip()}」挑一項，但有的花費沒記買了什麼')
    x = ER._物(m.group('x'))
    留 = [e for e in 篩 if e['單價物'] == x or ER._頭(e['單價物']) == ER._頭(x)]
    if not 留 or len(留) == len(篩):
        return (篩, None)
    return (留, f'（A1七五 挑項：尾巴「{尾.strip()}」挑出 {x}，只加這 {len(留)} 筆）')
_錨RX = re.compile('(?i)\\b(?:after|before) the (?:(?:first|second|third|fourth|fifth|1st|2nd|3rd|4th|5th|last|final|next|other) )?(?:transfer|exchange|trade|swap|gift|transaction|handoff|hand-off)s?\\b')

def _問(q):
    s = [x for x in 題文正規.切句(q.strip(), '舊') if x]
    qs = [x for x in s if x.endswith('?')]
    return qs[-1] if qs else s[-1] if s else ''

def _拒(r, 因):
    return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': 因, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f"沒答：{因}（原答 {r.get('value')}）"]}
_轉動RX = re.compile('(?i)\\b(?:gave|gives|give|sold|sells|lent|lends|handed|hands|passed|passes|paid|pays|traded|trades|transferred|transfers|swapped|swaps|exchanged|exchanges|returned|returns|donated|sent)\\b')

def _時點錨(q, r):
    m = _錨RX.search(_問(q)) if 開('時點錨') else None
    if not m:
        return r
    a = m.group(0).lower()
    無序 = not re.search('\\b(?:first|second|third|fourth|fifth|1st|2nd|3rd|4th|5th|last|final|next|other)\\b', a)
    if 無序 and a.startswith('before'):
        return r
    if 無序:
        問 = _問(q)
        身 = q[:q.rfind(問)] if 問 in q else q
        if 'trade' in a or 'swap' in a:
            動們 = re.findall('(?i)\\b(?:traded|trades|trade|swapped|swaps|swap|exchanged|exchanges)\\b', 身)
        elif 'gift' in a:
            動們 = re.findall('(?i)\\b(?:gave|gives|give|gifted|gifts|donated|handed)\\b', 身)
        else:
            動們 = _轉動RX.findall(身)
        if len(動們) < 2:
            return r
    if any((str(x).startswith('時點錨（') for x in r.get('過程', []))):
        return r
    try:
        import 英文樣板_A1時點錨 as T
        r2 = None if T.關() else T.時點錨(q)
    except Exception:
        r2 = None
    if r2 is not None:
        r2 = dict(r2)
        r2['過程'] = list(r2.get('過程') or []) + [f"（A1七五 時點錨守門：主讀法答 {r.get('value')} 沒看錨，改用時點錨快照的答）"]
        return r2
    return _拒(r, 'A1七五 時點錨守門：問句有時點錨（after/before the … transfer），主讀法沒看錨、答的是現在量；時點錨讀不出（指代不唯一或句型不收）')

def _收方(q, r):
    import 英文讀解_四八守 as _八
    只報 = _八.題型只通報()
    if not 開('收方') or os.environ.get('A1七五收方') == '0' or (not 只報 and os.environ.get('A1七五收方') != '1'):
        return r
    程 = [str(x) for x in r.get('過程', [])]
    所 = [re.match('所求：(\\S+) 的 (.+?)（現在）$', x) for x in 程 if x.startswith('所求：')]
    if len(所) != 1 or not 所[0]:
        return r
    S, X = (所[0].group(1), 所[0].group(2))
    if S.startswith('@'):
        return r
    if not any((re.match(f'【預設】{re.escape(S)} 的 {re.escape(X)} 起點沒說，預設 0', x) for x in 程)):
        return r
    if not any((x.startswith(f'短句：{S} 得 ') for x in 程)):
        return r
    if not any((re.match(f'短句：(?!{re.escape(S)} )\\S+ 有 {re.escape(X)}：', x) for x in 程)):
        return r
    因 = f'A1七五 收方守門：問 {S} 現在的 {X}，{S} 只在別人給他時出現、起點被預設 0（原本有多少沒說）'
    if 只報:
        return _八.題型通報(r, 'A1七五收方', 因)
    return _拒(r, 因)

def _存款問(q, r):
    if not 開('存款問') or not 開('存入'):
        return r
    問 = _問(q)
    if not re.search('(?i)\\b(?:is|are|was|were|have|has|had|left|remains?)\\b[^?]*\\b(?:in|into) (?:(?:his|her|their|the|a) )?(?:savings|bank)\\b', 問) or re.search('(?i)\\b(?:deposit|deposited|put|save|saved|place|placed)\\b', 問):
        return r
    ER = _ER()
    存 = [s for s in 題文正規.切句(ER._轉美元符號(q.strip()), '舊') if s and (not s.endswith('?'))]
    if not any((_存入樣().fullmatch(s.strip().rstrip('.')) for s in 存)):
        return r
    if any((re.match('所求：@(?:savings|bank)\\b', str(x)) for x in r.get('過程', []))):
        return r
    return _拒(r, 'A1七五 存款問守門：問 savings／bank 裡的量，但答案不是從存款帳算的（存入是轉帳，不是扣掉就算剩下）')
_期 = '(?:hour|day|week|month|year)'
_換因子 = {('day', 'week'): '7', ('week', 'year'): '52', ('month', 'year'): '12', ('day', 'year'): '365', ('hour', 'day'): '24', ('day', 'month'): '30', ('week', 'month'): '4'}

def _期錯配(q, r):
    if not 開('期錯配'):
        return r
    問 = _問(q)
    mq = re.search(f'(?i)\\b(?:per|a|each|every|in (?:a|one)) ({_期})\\s*\\?$', 問)
    if not mq or re.search('\\d', 問) or re.search('(?i)\\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekdays?|weekends?)\\b', q):
        return r
    Q = mq.group(1).lower()
    身 = q[:q.rfind(問)] if 問 in q else q
    Ps = {m.lower() for m in re.findall(f'(?i)\\b(?:per|a|an|each|every) ({_期})\\b', 身)}
    if not Ps or Q in Ps:
        return r
    if re.search(f'(?i)\\b{Q}s?\\b', 身):
        return r
    程 = ' '.join((str(x) for x in r.get('過程', [])))
    if re.search(f'\\b{Q}\\b|期長|換算', 程):
        return r
    因子 = {_換因子.get((P, Q)) for P in Ps} - {None}
    if 因子 and any((re.search(f'(?<![\\d.]){f}(?![\\d.])', 程) for f in 因子)):
        return r
    return _拒(r, f"A1七五 期錯配守門：題身是每 {'/'.join(sorted(Ps))} 的率，問句問 {Q}，過程沒有換算")
_狀句 = re.compile('(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t) (?:had|has|have|owned|owns) (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: (?!(?:in|on|at|and|by|for|from|to|with|left|now|then)\\b)[a-z]+)?)')

def _狀態加(q, r):
    if not 開('狀態不加'):
        return r
    問 = _問(q)
    if not re.search('(?i)\\b(?:in all|altogether|in total|total|combined|together)\\b', 問):
        return r
    身 = q[:q.rfind(問)] if 問 in q else q
    狀 = [m for m in _狀句.finditer(身)]
    if len(狀) < 2:
        return r
    名 = {m.group('s') for m in 狀 if m.group('s').lower() not in ('he', 'she', 'they', 'it')}
    物 = {m.group('x') for m in 狀}
    if len(名) > 1 or len(物) > 1:
        return r
    try:
        if Fraction(str(r.get('value'))) != sum((Fraction(m.group('n')) for m in 狀)):
            return r
    except Exception:
        return r
    return _拒(r, 'A1七五 狀態不加守門：同一人同一物的兩次「有」是不同時點的狀態，不能相加')

def 守(q, r):
    import 英文讀解_A1七八 as _A78
    r = _A78.守(q, r)
    if not isinstance(r, dict) or r.get('status') != 'ok' or (not 開()):
        return r
    for f in (_時點錨, _收方, _存款問, _期錯配, _狀態加):
        try:
            r2 = f(q, r)
        except Exception:
            r2 = r
        if r2 is not r:
            if isinstance(r2, dict) and r2.get('status') == 'ok' and (f is _收方):
                r = r2
                continue
            return r2
    return r
