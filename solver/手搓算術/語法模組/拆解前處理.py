# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from pathlib import Path
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.append(str(_HERE))
import 句子成分 as _句成
步名 = ('正規', '句號', 'if', 'and', '補主', '省略', '代名')
from 拆解共用 import _取, 開, _強制, 步開

def 正(q):
    try:
        import 英文拆接 as EJ
        q = EJ.數字詞(q)
    except Exception:
        pass
    q = re.sub('\\b(\\d+(?:\\.\\d+)?)-(?!fold\\b)([a-z]+)\\b(?!-old)', '\\1 \\2', q)
    q = re.sub('\\b(Mr|Mrs|Ms|Dr|St)\\. (?=[A-Z])', '\\1 ', q)
    return re.sub('\\s+', ' ', q.strip())

def 題拆(q):
    s = [x.strip() for x in 題文正規.切句(正(q), '舊前瞻錢數') if x.strip()]
    if len(s) < 2 or not s[-1].endswith('?') or any(('?' in x for x in s[:-1])):
        return None
    return (s[:-1], s[-1])

def 斷詞空白(t):
    t = re.sub(' ([.,?!;:])(?=\\s|$)', '\\1', t)
    t = re.sub("(\\w) '(s|t|re|ve|ll|d)\\b", "\\1'\\2", t)
    return re.sub("(\\w) n't\\b", "\\1n't", t)

def num_X(t):
    return re.sub('\\b(\\d+(?:\\.\\d+)?)-(?!fold\\b)([a-z]+)\\b(?!-old)', '\\1 \\2', t)

def 正規化(q):
    t = re.sub('[ \\t]*(?:\\r?\\n[ \\t]*)+', ' ', q.strip())
    t = re.sub('\\s+', ' ', t)
    return num_X(斷詞空白(t))

def 數字詞(t):
    try:
        import 英文拆接 as EJ
        return EJ.數字詞(t)
    except Exception:
        return t

def 分句(t):
    if 步開('句號'):
        return 題文正規.切句(t, '句號')
    return [x for x in 題文正規.切句(re.sub('\\s+', ' ', t).strip(), '舊') if x]
新子句RE = re.compile(",? and (?=(?:(?:each|every|the|his|her|their|its|he|she|they|it|[A-Z][a-z]+(?:'s)?)\\b(?: [A-Za-z']+){0,3} (?:is|are|was|were|has|have|had|costs?|gets?|got|will|would|can|could|[a-z]+ed)\\b|(?:he|she|it|[A-Z][a-z]+) [a-z]+s\\b))")
子句動RE = re.compile('\\b(?:is|are|was|were|has|have|had|costs?|holds?|buys?|gets?|got|will|would|can|could|[a-z]+ed)\\b')

def 切and(c):
    out, a = ([], 0)
    for m in 新子句RE.finditer(c):
        if 子句動RE.search(c[a:m.start()]):
            out.append(c[a:m.start()])
            a = m.end()
    out.append(c[a:])
    return [x.strip().rstrip(',') for x in out if x.strip()]

def 問化(t):
    t = t.strip().rstrip('.?')
    m = re.match('(?i)(?:calculate|find|determine|compute|work out) (?:the )?(?:total )?(?:amount of |number of )?(?P<x>[a-z]+(?: [a-z]+)?) (?:that )?(?P<s>[A-Z][a-z]+|he|she|they) (?P<aux>will|would|can|could|should|must|did|does) (?P<v>[a-z]+)(?P<r>.*)$', t)
    if m:
        多 = 'much' if m.group('x') in ('money', 'cash', 'time', 'water') or ('total' in t.lower()[:40] and m.group('x') in ('money',)) else 'many'
        return f"How {多} {m.group('x')} {m.group('aux')} {m.group('s')} {m.group('v')}{m.group('r')}?"
    m = re.match('(?i)(?:calculate|find|determine|compute|work out) (?P<np>.+)$', t)
    if m:
        return f"What is {m.group('np')}?"
    return t[0].upper() + t[1:] + '?'

def 條件切句(q):
    m = re.search('(?:^|(?<=[.?!] ))If (?P<c>.+?),\\s*(?:then )?(?P<q>(?:calculate|find|determine|compute|work out|how|what)\\b.*)$', q, re.I | re.S)
    if not m:
        return q
    子 = 切and(m.group('c'))
    qq = m.group('q')
    if len(子) < 2 and (not re.match('(?i)(?:calculate|find|determine|compute|work out)\\b', qq)):
        return q
    句 = ' '.join((x[0].upper() + x[1:] + '.' for x in 子))
    if re.match('(?i)(?:calculate|find|determine|compute|work out)\\b', qq):
        qq = 問化(qq)
    else:
        qq = qq[0].upper() + qq[1:]
    return (q[:m.start()] + 句 + ' ' + qq).strip()

def 獨立若句(t):

    def 若(m):
        子 = m.group(2)
        if re.search('\\b(?:will|would|then|can|could|should)\\b', 子):
            return m.group(0)
        return m.group(1) + 子[0].upper() + 子[1:] + '.'
    return re.sub('(^|[.!] )If ([^,?]+?)\\s?\\.(?= [A-Z])', 若, t)

def 列舉展開(句):
    m = re.match('(?P<頭>.*?\\b(?P<v>got|had|answered|scored|made|earned|won|collected|sold|bought|read|ran|solved)) (?P<n1>\\d+) (?P<x>[a-z]+(?: [a-z]+){0,2}?) (?P<p>in|on|at|for|during) (?:the )?(?P<c1>[a-z]+(?: [a-z]+)?)(?P<rest>(?:[,;] (?:and )?\\d+(?: (?P=x))? (?P=p) (?:the )?[a-z]+(?: [a-z]+)?)+)\\.?$', 句.strip())
    if not m:
        return []
    out = [f"{m.group('頭')} {m.group('n1')} {m.group('x')} {m.group('p')} the {m.group('c1')}"]
    for n, c in re.findall('[,;] (?:and )?(\\d+)(?: ' + re.escape(m.group('x')) + ')? ' + m.group('p') + ' (?:the )?([a-z]+(?: [a-z]+)?)', m.group('rest')):
        out.append(f"{m.group('頭')} {n} {m.group('x')} {m.group('p')} the {c}")
    return out if len(out) >= 2 else []
像動 = '(?:[a-z]+ed|had|has|have|was|were|is|are|ate|eats|gave|gives|got|gets|took|takes|made|makes|sold|sells|bought|buys|put|puts|lost|loses|won|wins|ran|runs|read|reads|found|finds|spent|spends|kept|keeps|left|leaves|came|comes|went|goes|did|does|saw|sees|drove|drives|wrote|writes|paid|pays|threw|throws|broke|breaks|grew|grows|caught|catches|brought|brings|swam|swims|rode|rides|sang|sings|drank|drinks|built|builds|sent|sends|spent|gets|baked|bakes|scored|scores|picked|picks|played|plays|needs|needed|uses|used)'

def and句展開(t):
    p = 題拆(t)
    if not p:
        return t
    句, 問 = p
    問人 = {w for w in re.findall('\\b([A-Z][a-z]+)\\b', 問)} - {'How', 'What', 'If', 'The', 'A', 'An'}
    新句 = []
    for s in 句:
        ms = list(re.finditer(',? and ', s))
        if len(ms) != 1 or '%' in s or ' between ' in s or (' but ' in s):
            新句.append(s)
            continue
        m = ms[0]
        L, R = (s[:m.start()], s[m.end():].rstrip('.'))
        if not (re.search('\\d', L) and re.search('\\d', R)) or re.search(', (?:\\d|[a-z]+ \\d)', L):
            新句.append(s)
            continue
        if re.search('\\b(?:than|times|twice|half|each|per|apiece|every|left|remaining|now|into|out)\\b|\\$', s):
            新句.append(s)
            continue
        限 = re.findall('\\b(?:on|for|in|at|during|this|last|from)\\s+(?:the\\s+|her\\s+|his\\s+|their\\s+)?([a-z]+)', 問.lower())
        if any((re.search(f'\\b{re.escape(w)}\\b', s.lower()) for w in 限 if w not in {'all', 'total', 'a'})):
            新句.append(s)
            continue
        前置 = '(?:(?:In|On|During|At|By|After|Before|Last|This|Yesterday|Today)\\b[^,]*, |(?:In|On|During|At|By) (?:the|her|his|their|a) [a-z]+(?: [a-z]+)? )?'
        主 = re.match(前置 + "((?:[A-Z][a-z]+(?:'s [a-z]+)?|He|She|They|It|We|I|You|he|she|they|it|we|you)) (" + 像動 + '(?: (?:away|out|up|off|in|back|aside))?)\\b', L)
        if 主 and 主.group(1) in {'There', 'The', 'A', 'An', 'This', 'That', 'Each', 'Every', 'If', 'When'}:
            主 = None
        左有句 = 主 or re.match(前置 + '\\d[\\d,]* (?:[a-z]+ ){1,2}?' + 像動 + '\\b', L)
        if not 左有句:
            新句.append(s)
            continue
        c = re.match('(?:(?:in|on|during|at|by) (?:the|her|his|their|a) [a-z]+(?: [a-z]+)?,? )?((?:\\d[\\d,]* (?:[a-z]+ ){1,2}?)|[A-Z][a-z]+ |(?:he|she|they|it|we|i|you) )' + 像動 + '\\b', R)
        if c:
            右主 = c.group(1).strip()
            if re.match('[A-Z][a-z]+$', 右主) and 右主 != (主.group(1) if 主 else '') and 問人 and (右主 not in 問人):
                新句.append(s)
                continue
            新句 += [L + '.', R[0].upper() + R[1:] + '.']
            continue
        if not 主:
            新句.append(s)
            continue
        S, V = (主.group(1), 主.group(2))
        S = S[0].upper() + S[1:]
        if re.match(像動 + ' ', R) and (not re.match('[a-z]+s (?:and|of)\\b', R)):
            新句 += [L + '.', f'{S} {R}.']
            continue
        if re.match('\\d[\\d,]* (?:[a-z]+ )?(?:on|in|at|during|for|to|from|this|that|last|next|yesterday|today|[a-z]+s\\b)', R) and re.search(f'\\b{re.escape(V)} \\d', L):
            新句 += [L + '.', f'{S} {V} {R}.']
            continue
        新句.append(s)
    新 = ' '.join(新句) + ' ' + 問
    return 新 if 新 != ' '.join(句) + ' ' + 問 else t

def 排比省略(s):
    m = re.fullmatch("(?P<S>[A-Z][A-Za-z']*) (?P<V>[a-z]+) (?P<n1>\\$?\\d[\\d,.]*%?) (?P<mid>(?:[a-z]+ ){0,3}?of (?P<pos>his|her|their|its) )(?P<X>[a-z]+) and (?P<T>[A-Z][A-Za-z']*), (?P<n2>\\$?\\d[\\d,.]*%?) (?P<mid2>(?:[a-z]+ ){0,3}?of (?:his|her|their|its))\\.?", s)
    if m:
        return [f"{m.group('S')} {m.group('V')} {m.group('n1')} {m.group('mid')}{m.group('X')}.", f"{m.group('T')} {m.group('V')} {m.group('n2')} {m.group('mid2')} {m.group('X')}."]
    m = re.fullmatch("(?P<S>[A-Z][A-Za-z']*) (?P<V>[a-z]+) (?P<n1>\\$?\\d[\\d,.]*) (?P<X>[a-z]+(?: [a-z]+)?) and (?P<T>[A-Z][A-Za-z']*), (?P<n2>\\$?\\d[\\d,.]*)(?P<X2> [a-z]+(?: [a-z]+)?)?\\.?", s)
    if m and (not m.group('X2') or m.group('X2').strip() == m.group('X')):
        return [f"{m.group('S')} {m.group('V')} {m.group('n1')} {m.group('X')}.", f"{m.group('T')} {m.group('V')} {m.group('n2')} {m.group('X')}."]
    return None

def 剩分省略(s):
    import 規則語言 as _規
    m = re.match('([A-Z][a-z]+|He|She|They|he|she|they) ((?:also |then )?[a-z]+(?: (?:away|out|up|off))?) ', s)
    if not m:
        return s
    主 = m.group(1).lower() if m.group(1) in ('He', 'She', 'They') else m.group(1)
    return re.sub(f",? and (?=(?:{_規.編譯('量·含量')})\\S* of (?:{_規.編譯('比率·分數基準現帳')}))", f', and {主} {m.group(2)} ', s, flags=re.I)

def with各(s):
    m = re.fullmatch('(?P<h>(?:[A-Z][a-z]+|He|She|They|It|There) (?:also )?(?:has|have|had|bought|buys|owns|got|gets|are|is|were|was)) (?P<n>\\d[\\d,]*) (?P<X>[a-z]+) with (?P<m>\\d[\\d,]*) (?P<Y>[a-z]+(?: [a-z]+)?) each\\.?', s)
    if not m:
        return None
    X = m.group('X')
    單 = X[:-3] + 'y' if X.endswith('ies') else X[:-2] if re.search('(?:sh|ch|x|ss)es$', X) else X[:-1] if X.endswith('s') else X
    return [f"{m.group('h')} {m.group('n')} {X}.", f"Each {單} has {m.group('m')} {m.group('Y')}."]
_性別 = [None]
_非人 = {'In', 'On', 'At', 'By', 'During', 'After', 'Before', 'The', 'A', 'An', 'If', 'When', 'There', 'It', 'This', 'That', 'Each', 'Every', 'His', 'Her', 'Their', 'He', 'She', 'They', 'Last', 'Next', 'Today', 'Yesterday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'}

def _性(名):
    if _性別[0] is None:
        try:
            d = json.load(open(_HERE / '知識庫' / '人名性別.json', encoding='utf-8'))
            _性別[0] = ({x.lower() for x in d.get('男名', [])}, {x.lower() for x in d.get('女名', [])})
        except Exception:
            _性別[0] = (set(), set())
    男, 女 = _性別[0]
    n = 名.lower()
    return '男' if n in 男 and n not in 女 else '女' if n in 女 and n not in 男 else None

def 鎖代名(前段, 短句, 前文='', 鎖=None):
    m = re.match('(He|She) ', 短句)
    if not m:
        return 短句
    if _句成.代名統一開():
        文 = (前文 + ' ' + 前段).strip()
        人們 = [m.group(1) for m in re.finditer("\\b([A-Z][a-z]+)\\b(?!')", 文) if not _句成.不是人名(m.group(1), _非人, 文, m.start())]
        r = _句成.代名鎖定(m.group(1), 人們, lambda p: {'男': 'm', '女': 'f'}.get(_性(p)), {} if 鎖 is None else 鎖, 全文=文)
        return r['指'] + 短句[m.end() - 1:] if r['指'] else 短句
    名們 = {m.group(1) for m in re.finditer("\\b([A-Z][a-z]+)\\b(?!')", 前段) if not _句成.不是人名(m.group(1), _非人, 前段, m.start())}
    if len(名們) != 1:
        return 短句
    名 = 名們.pop()
    性 = _性(名)
    if 性 is None or (性 == '男') != (m.group(1) == 'He'):
        return 短句
    return 名 + 短句[m.end() - 1:]

def _大(s):
    return s[:1].upper() + s[1:] if s else s

def _句尾(s):
    s = s.strip()
    return s if s[-1:] in '.?!' else s + '.'
from 拆句積木 import 大修開, 大修拆

def 拆(q, 報=None):
    報 = [] if 報 is None else 報
    t = q
    if 步開('正規'):
        t2 = 正規化(t)
        if t2 != re.sub('\\s+', ' ', t.strip()):
            報.append('正規')
        t = 數字詞(t2)
    句們 = 分句(t)
    if 步開('句號') and 句們 != [x for x in 題文正規.切句(t, '舊') if x]:
        報.append('句號')
    if 步開('if'):
        t1 = ' '.join(句們)
        t2 = 獨立若句(條件切句(t1))
        if t2 != t1:
            報.append('if切')
            句們 = 分句(t2)
    if 大修開():
        import 概念觸發 as _觸
        for 名, f in _觸.依序('整題', ' '.join(句們)):
            r並 = f(句們)
            if r並:
                句們 = r並[0]
                報.append(名)
    out = []
    for k, s in enumerate(句們):
        if s.rstrip().endswith('?') or k == len(句們) - 1:
            out.append((s, None))
            continue
        片 = [(s, None)]
        if 步開('and'):
            e = 列舉展開(s)
            if e:
                片 = [(_句尾(x), None) for x in e]
                報.append('列舉展開')
            else:
                c = 切and(s.rstrip().rstrip('.'))
                if len(c) >= 2:
                    片 = [(_句尾(_大(x)), ' '.join(c[:i]) if i else None) for i, x in enumerate(c)]
                    報.append('切and')
        if 步開('省略'):
            新 = []
            for x, 前 in 片:
                r = 排比省略(x) or with各(x)
                if r:
                    報.append('排比省略' if ' and ' in x else 'with各')
                    新 += [(r[0], 前), (r[1], x)]
                else:
                    新.append((x, 前))
            片 = 新
        out += 片
    if 步開('代名'):
        新 = []
        鎖 = {}
        for x, 前 in out:
            y = 鎖代名(前, x, ' '.join(新), 鎖) if 前 else x
            if y != x:
                報.append('鎖代名')
            新.append(y)
        短 = 新
    else:
        短 = [x for x, _ in out]
    if 步開('補主'):
        t1 = ' '.join(短)
        try:
            import 英文樣板_使用者規則一 as _規一
            t2 = _規一._十四和分配(t1)
            if t2 != t1 and (not _規一._十三終態合(t2)):
                t2 = t1
        except Exception:
            t2 = and句展開(t1)
        if t2 != t1:
            報.append('and分配')
            短 = 分句(t2)
    if 大修開():
        短 = 大修拆(短, 報)
    return 短

def 改寫(q):
    報 = []
    短 = 拆(q, 報)
    if not 報:
        return (q, [])
    return (' '.join(短), 報)

def _有答(r):
    return r.get('status') == 'ok' and r.get('value') is not None

def _丟數(r):
    return sum((1 for x in r.get('過程', ()) if str(x).startswith('【丟失】')))

def _放寬外層(解):
    主 = sys.modules.get(getattr(解, '__module__', '') or '')
    原 = getattr(主, '_最外層解', None)
    碼 = getattr(解, '__code__', None)
    if 原 is None or 碼 is None:
        return (None, None)

    def 外():
        f, k = (sys._getframe(1), 0)
        while f is not None:
            if f.f_code is 碼:
                k += 1
            f = f.f_back
        return k <= 2
    主._最外層解 = 外
    return (主, 原)

def 兩讀(q, 解, 旗):
    q2, 報 = 改寫(q)
    if not 報:
        return None
    主, 原外 = _放寬外層(解)
    try:
        旗.append('拆')
        try:
            r2 = 解(q2)
        except Exception:
            r2 = {'status': 'refuse', '過程': []}
        finally:
            旗.pop()
        旗.append('原')
        try:
            r1 = 解(q)
        finally:
            旗.pop()
    finally:
        if 主 is not None:
            主._最外層解 = 原外
    註 = f"（拆解層：{'＋'.join(dict.fromkeys(報))}｜{q2[:200]}）"
    if _有答(r1):
        return r1
    if _有答(r2) or _丟數(r2) < _丟數(r1):
        return dict(r2, 過程=list(r2.get('過程', [])) + [註])
    return r1
from 拆解第八步 import _八快, _八人外, _八介面, 槽, _八比, _八別句比, 已用句, 八_分配, 積木表, 切積木, 積木類序, _八變名, _八積, _八比式, 八_積木陳述, 積木問, _八序, _八數詞, _八n, _八邊, 八_樣板吐式, 樣板吐式問, 讀短句
from 關係網 import 框架表, _網框, _網核, 網前, _網前, 網記句, 網候, 網依, _未實現, 未實現記, 網寫, 網回條
from 拆解並列回寫 import _五列RE, 並列開, 並列綁定, _回寫序, _回寫數字詞, _回寫比RE, 回寫開, _回寫切, _回寫字, _回寫換, _回寫子解, 回寫_比例總量, 回寫_二元, 回寫_平均, 回寫_並列, 回寫框們, 回寫候選們, 樣板回寫
import 題文正規
