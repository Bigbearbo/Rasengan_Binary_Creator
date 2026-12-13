# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
import 數詞 as _數詞表
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
_數 = '\\d+(?:,\\d{3})*(?:\\.\\d+)?'
_數詞 = '(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|dozen|half|twice|double|triple)'
_同 = re.compile('(?i)\\bthe same (amount|number)(?: of ([a-z]+(?:-[a-z]+)?))?\\b')
_後擋 = re.compile('(?i)^[^.?!]*?\\b(?:as|each|every|per|equal|equally|both|apiece|that|than|between|among)\\b')
_動 = '(?:gave|give|gives|giving|lost|lose|loses|spent|spend|spends|ate|eat|eats|used|use|uses|donated|donates|sold|sells|bought|buys|has|had|have|received|receives|got|gets|saved|saves|earned|earns|collected|collects|made|makes|baked|bakes|picked|picks|found|finds|paid|pays|sent|sends|added|adds|took|takes|threw|throws|lent|lends|borrowed|borrows|drank|drinks|read|reads|wrote|writes|caught|catches|won|wins|scored|scores|planted|plants|brought|brings|keeps|kept|put|puts|deposited|deposits|withdrew|withdraws|traded|trades|returned|returns|shared|shares)'
_前擋 = re.compile('(?i)\\b(?:each|every|all|both|equal|equally|they|we|together|between|among)\\b')

def 開():
    return os.environ.get('A1九一_同量前寫', '1') != '0' and '--不要A1九一_同量前寫' not in sys.argv

def _單(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|xes|sses)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _句界(s, i):
    k = max(s.rfind('. ', 0, i), s.rfind('? ', 0, i), s.rfind('! ', 0, i))
    return 0 if k < 0 else k + 2

def _量們(t):
    out = []
    for m in re.finditer('(\\$\\s?)?(' + _數 + ')(?:\\s+([a-zA-Z]+))?(?:\\s+([a-zA-Z]+))?', t):
        錢 = bool(m.group(1))
        out.append((m.start(), m.end(), m.group(2), 錢, m.group(3), m.group(4)))
    return out
_多指 = [False]

def 多指開():
    return os.environ.get('A1九二_多指', '1') != '0' and '--不要A1九二_多指' not in sys.argv

def 多指(q):
    if not 多指開() or not _同.search(q or ''):
        return False
    _前寫(q)
    return _多指[0]

def 前寫(q):
    if not 開() or not _同.search(q or ''):
        return (q, [])
    return _前寫(q)

def _前寫(q):
    _多指[0] = False
    s = q
    說 = []
    while True:
        m = _同.search(s)
        if not m:
            break
        種, 名 = (m.group(1).lower(), m.group(2))
        句起 = _句界(s, m.start())
        前句 = s[句起:m.start()]
        後 = s[m.end():]
        子句 = re.split('[,;]', 前句)[-1]
        if _後擋.match(後) or _前擋.search(子句):
            return (q, [])
        if 名 and re.match('(?i)\\s+and\\s+[a-z]+', 後):
            return (q, [])
        if not re.search('(?i)\\b' + _動 + "(?:\\s+(?!the\\b)[A-Za-z']+){0,3}\\s*$", 子句):
            return (q, [])
        if re.search('(?i)\\b(?:want|wants|wanted|needs?|needed|should|must)\\b', 子句):
            return (q, [])
        if re.search('(?i)\\b' + _數詞 + '\\b', 前句) and (not 名):
            return (q, [])
        if 名 and 名.lower() in ('money', 'cash', 'dollars'):
            候 = [x for x in _量們(s[:m.start()]) if x[3]]
            if len(候) != 1:
                _多指[0] = sum((1 for x in 候 if x[0] >= 句起)) >= 2
                return (q, [])
            換 = '$' + 候[0][2]
            來源 = 候[0]
        elif 名:
            單 = _單(名)
            候 = [x for x in _量們(s[:m.start()]) if not x[3] and (x[4] and _單(x[4]) == 單 or (x[5] and _單(x[5]) == 單))]
            if len(候) != 1:
                _多指[0] = sum((1 for x in 候 if x[0] >= 句起)) >= 2
                return (q, [])
            if re.search('(?i)\\b' + _數詞 + '\\s+(?:[a-z]+\\s+)?' + re.escape(名[:-1] if 名.lower().endswith('s') else 名), s[:m.start()]):
                return (q, [])
            換 = 候[0][2] + ' ' + 名
            來源 = 候[0]
        else:
            候 = _量們(前句)
            if len(候) != 1:
                _多指[0] = len(候) >= 2
                return (q, [])
            x = 候[0]
            if x[3]:
                換 = '$' + x[2]
            elif x[4] and x[4].lower() not in ('to', 'from', 'on', 'in', 'for', 'and', 'of', 'at', 'with', 'each', 'per'):
                片 = x[4] if not x[5] or x[5].lower() in ('to', 'from', 'on', 'in', 'for', 'and', 'of', 'at', 'with', 'each', 'per', 'but') else x[4] + ' ' + x[5]
                換 = x[2] + ' ' + 片
            else:
                return (q, [])
            來源 = x
        源句 = s[_句界(s, 來源[0] if 名 else 句起 + 來源[0]):]
        源句 = _句成.切句(源句, '舊單空白')[0]
        if re.search('%|\\bpercent\\b|\\d+/\\d+|\\b(?:half|third|quarter|fourth|fifth)s?\\b', 源句, re.I):
            return (q, [])
        說.append(f'{m.group(0)} → {換}')
        s = s[:m.start()] + 換 + s[m.end():]
    return (s, 說)

class _拒(Exception):
    pass
_數字 = {**_數詞表.一到(12)}

def _開零(k):
    return os.environ.get('A1九一', '1') != '0' and '--不要A1九一' not in sys.argv and (os.environ.get(f'A1九一_{k}', '1') != '0')

def _末句(q):
    s = re.sub('\\s+', ' ', (q or '').strip())
    界 = [m.end() for m in re.finditer('(?<!\\bMr)(?<!\\bMrs)(?<!\\bMs)(?<!\\bDr)(?<!\\bSt)[.!?] (?=[A-Z])', s)]
    if not 界:
        return ('', s)
    i = 界[-1]
    return (s[:i - 1], s[i:])
_條句 = re.compile('^If (.+?), ((?:how|what)\\b[^?]*\\?)$', re.I)

def 算條(q, 詳=False):
    import 英文讀解_A1八九 as A89
    import 英文讀解_A1九十 as A90
    身, 末 = _末句(q)
    m = _條句.match(末)
    if not m or not 身:
        raise _拒('末句不是 If …, how/what …?')
    條, 問 = (m.group(1), m.group(2))
    if not re.search('\\d+(?:\\.\\d+)?%|\\bpercent\\b|\\d+/\\d+|\\b(?:half|third|quarter|fourth|fifth)s?\\b', 條, re.I):
        raise _拒('If 子句沒有分數／百分比（整數移出主讀法已會）')
    if not re.search('(?i)\\b(?:left|remain(?:s|ed|ing)?)\\b', 問):
        raise _拒('問句不是剩下')
    if re.search('(?i)\\b(?:than|times|twice|more|fewer|less|each of|instead|would|could|might)\\b', 條):
        raise _拒('If 子句有比較／假設詞')
    子們 = re.split(',? and (?=(?:he|she|they|Mr\\.|Mrs\\.|Ms\\.|[A-Z][a-z]+)\\s)', 條)
    新 = 身 + ' ' + ' '.join((x[0].upper() + x[1:] + '.' for x in 子們)) + ' ' + 問[0].upper() + 問[1:]
    if 詳:
        print('條 改寫：', 新)
    錯 = []
    for f in (A90.算百, A89.算):
        try:
            值, 說 = f(新)
            return (值, f'If 子句提成直述句 → {說}')
        except A90._拒們 as e:
            錯.append(str(e))
    raise _拒('改寫後仍拒：' + '；'.join(錯)[:200])
_同as = re.compile("(?i)^If (\\w+) of ([A-Z][a-z]+)'s (friends|sisters|brothers|classmates|cousins|siblings|teammates) ([a-z]+) the same (?:amount|number)(?: of [a-z]+)? as (her|him|\\2)(?: did| does)?, how many ([a-z]+) do \\2 and (?:her|his) \\3 ([a-z]+) (?:in all|altogether|in total|together)\\?$")

def 算同as(q, 詳=False):
    import 英文讀解_A1八七 as A87
    身, 末 = _末句(q)
    m = _同as.match(末)
    if not m or not 身:
        raise _拒("末句不是 If K of T's friends V the same amount as her, how many U do T and her friends V in all?")
    K, T, 物 = (m.group(1).lower(), m.group(2), m.group(6))
    k = int(K) if K.isdigit() else _數字.get(K)
    if not k:
        raise _拒('朋友數讀不出')
    if m.group(4).lower() != m.group(7).lower():
        raise _拒('If 子句動詞和問句動詞不同')
    名們 = {w for w in re.findall('\\b([A-Z][a-z]+)\\b', 身) if w not in ('Each', 'Every', 'The', 'A', 'An', 'If', 'He', 'She', 'They', 'It', 'In', 'On', 'At')}
    if 名們 - {T}:
        raise _拒(f"題身還有別人（{'、'.join(sorted(名們 - {T}))}）")
    身2 = re.sub('(?i),? where each\\b', '. Each', 身)
    身2 = re.sub('(?i)^%s and (?:her|his) \\w+ [^.]*\\.\\s*' % T, '', 身2)
    try:
        值, 說 = A87.算(身2 + f' How many {物} are there?')
    except A87._拒 as e:
        raise _拒(f'T 的量算不出：{e}')
    if 詳:
        print('同as T 量：', 值, 說)
    return (值 * (k + 1), f'{T} 的量 {值}（{說}）；{k} 個 {m.group(3)} 同量 → ×{k + 1}')
_拒們 = (_拒,)

def 算(q, 詳=False):
    錯 = []
    for k, f in (('條', 算條), ('同as', 算同as)):
        if not _開零(k):
            continue
        try:
            return f(q, 詳)
        except _拒 as e:
            錯.append(f'{k}：{e}')
        except Exception as e:
            錯.append(f'{k}：{type(e).__name__} {e}')
    raise _拒('；'.join(錯) or '零件全關')

def 長尾適用(題文):
    try:
        t = re.sub('\\s+', ' ', 題文 or '')
        _, 末 = _末句(t)
        if not 末.lower().startswith('if '):
            return False
        if re.search('(?i)\\bthe same (?:amount|number)\\b(?: of [a-z]+)? as\\b', 末):
            return True
        return bool(re.search('(?i)\\b(?:left|remain(?:s|ed|ing)?)\\b', 末) and re.search('\\d+(?:\\.\\d+)?%|\\bpercent\\b|\\d+/\\d+|\\b(?:half|third|quarter|fourth|fifth)s?\\b', 末, re.I))
    except Exception:
        return False

def 解(q, 只同as=False):
    if not 長尾適用(q):
        return None
    try:
        if 只同as:
            if not _開零('同as'):
                return None
            值, 說 = 算同as(q)
        else:
            值, 說 = 算(q)
    except Exception:
        return None
    v = int(值) if getattr(值, 'denominator', 1) == 1 else float(值)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1九一 {說}）', f'答：{v}']}

def 適用(題文):
    try:
        return bool(_同.search(題文 or '')) or 長尾適用(題文)
    except Exception:
        return False
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            print(前寫(a))
