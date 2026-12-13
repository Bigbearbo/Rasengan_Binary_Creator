# -*- coding: utf-8 -*-
import os
import re
import sys
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as z
中 = []

def 開():
    return os.environ.get('A1九三', '1') != '0' and '--不要A1九三' not in sys.argv

def _子(名):
    return os.environ.get('A1九三_' + 名, '1') != '0' and '--不要A1九三_' + 名 not in sys.argv
_動 = '(?:costs?|cost|is|are|was|were|takes?|took|sells?|sold|weighs?|pays?|charges?|lasts?|earns?|holds?|needs?|requires?|uses?)'
_冠 = '(?:a|an|one|each|every|per|1)'
_非物 = z._名停 | z._時 | {'time', 'times', 'dollar', 'cent', 'minute', 'hour', 'day', 'week', 'month', 'year', 'lot', 'bit', 'total', 'while', 'way', 'row', 'kind', 'type', 'price', 'cost', 'amount', 'number', 'rate', 'speed'}

def _詞(s):
    return re.findall("\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?|[A-Za-z][A-Za-z'-]*|[^\\sA-Za-z\\d]", s)

def _數NP(s):
    出 = []
    for m in re.finditer("(?<![\\w.$/])\\d+(?:\\.\\d+)?\\s+([a-z][a-z'-]*(?:\\s+[a-z][a-z'-]*){0,2})", s):
        字 = m.group(1).split()
        頭, j = z._片語(字, 0)
        if not 頭 or 頭 in _非物:
            continue
        取 = [w.lower() for w in 字[:j]]
        出.append((取[-2] if len(取) >= 2 and 取[-2] not in z._名停 else '', 頭))
    return 出

def _分名(s):
    表 = {}
    for mod, 頭 in _數NP(s):
        表.setdefault(頭, set()).add(mod)
    多 = {h: ms - {''} for h, ms in 表.items() if len(ms - {''}) >= 2}
    if not 多 or not _子('分名'):
        return (s, {})
    for h, ms in 多.items():
        for mod in ms:
            s = re.sub('(?i)\\b(' + re.escape(mod) + ')\\s+(' + re.escape(h) + '(?:s|es)?)\\b', '\\1-\\2', s)
    return (s, 多)

def _X在(子, 頭集, 句首X):
    for m in re.finditer('(?i)\\b' + _冠 + '\\s+', 子):
        字 = 子[m.end():].split()[:4]
        字 = [re.sub("[^A-Za-z'-]+$", '', w) for w in 字]
        頭, j = z._片語(字, 0)
        if 頭 and 頭 in 頭集 and j and (not 字[j - 1].lower().endswith('s')):
            return 頭
    m = re.match('(?i)^(?:the\\s+)?([a-z][a-z-]*)\\s+' + _動 + '\\b', 子.strip())
    if m and z._單(m.group(1).lower()) in 頭集:
        return z._單(m.group(1).lower())
    return 句首X

def 改寫(q):
    s = z._正規(q)
    s = re.sub('(?i)\\b((?:each|every) [a-z ]{2,30}? (?:is|are) priced differently)\\s*:\\s*([a-z])', lambda m: m.group(1) + '. ' + m.group(2).upper(), s)
    s = re.sub('\\b([A-Z][a-z]+) \\d+[a-z]{1,2}\\b(?! of)', '\\1', s)
    前說 = []

    def _每(m):
        頭 = z._單(m.group(1).split()[-1])
        別 = s[:m.start()] + s[m.end():]
        if 頭 in _非物 or not re.search('(?i)\\b' + re.escape(頭[:-1] if len(頭) > 4 else 頭), 別):
            return m.group(0)
        前說.append(f'{m.group(0).strip()} → Each {m.group(1)}')
        return 'Each ' + m.group(1) + ' '
    s = re.sub("(?:(?<=^)|(?<=[.!?] )|(?<=, and )|(?<=; ))(?:1|One|one|A|An) ((?:[a-z][a-z'-]* )?[a-z][a-z'-]*) (?=" + _動 + ' \\$?\\d)', _每, s)
    s, 多 = _分名(s)
    句們 = z._句(s)
    if len(句們) < 2:
        return None
    頭集 = set()
    for mod, 頭 in _數NP(s):
        頭集.add(f'{mod}-{頭}' if 頭 in 多 and mod else 頭)
    for m in re.finditer("(?i)\\b(?:each|every) ([a-z][a-z'-]*(?: [a-z][a-z'-]*)?)", s):
        頭, _ = z._片語(m.group(1).split(), 0)
        if 頭 and 頭 not in _非物:
            頭集.add(頭)
    for w in re.findall('\\b[a-z][a-z-]*\\b', 句們[-1]):
        if w.lower() not in _非物 and len(w) > 2 and (not re.search('(?:ing|ed|ly)$', w)):
            頭集.add(z._單(w.lower()))
    說 = list(前說)
    新句 = []
    for 句 in 句們:
        if 句 is 句們[-1]:
            新句.append(句)
            continue
        m0 = re.match("(?i)^(?:one|a|an)\\s+((?:[a-z][a-z'-]*\\s+){0,1}?)([a-z][a-z-]*)\\s+" + _動 + '\\b', 句)
        句首X = z._單(m0.group(2).lower()) if m0 and z._單(m0.group(2).lower()) in 頭集 else None
        子們 = re.split('(\\s*[,;]\\s*|\\s+and\\s+)', 句)
        出 = []
        for 子 in 子們:
            if re.fullmatch('\\s*[,;]\\s*|\\s+and\\s+', 子 or ''):
                出.append(子)
                continue
            數們 = list(re.finditer('(?<![\\w.$/-])(\\$?\\d+(?:\\.\\d+)?)(?![\\w.]*\\d)', 子))
            if len(數們) != 1:
                出.append(子)
                continue
            m = 數們[0]
            後 = 子[m.end():]
            字 = 後.split()
            np = []
            if not m.group(1).startswith('$'):
                頭, j = z._片語(字, 0)
                if not 頭:
                    出.append(子)
                    continue
                np = 字[:j]
                單 = 頭
            else:
                單 = 'dollar'
            尾 = ' '.join(字[len(np):])
            if re.match('(?i)(?:per|each|every|a|an|/|for each|for every|in each|on each)\\b', 尾) or ('-' in 單 and 單 in 頭集) or re.search('(?i)\\b(?:every|each|a|an|per)\\s+(?:day|week|month|year|hour|minute|second|night|morning|evening|afternoon)\\b|\\b(?:daily|weekly|monthly|hourly|nightly|yearly|annually)\\b', 尾):
                出.append(子)
                continue
            if re.search('(?i)\\b(?:per|each|every)\\b', 子[:m.start()]) and (not re.search('(?i)\\bevery (?:time\\b|\\$?\\d)', 子)) and (not re.search('(?i)\\b(?:to|of)\\s+(?:[a-z]+\\s+)*?(?:each|every)\\b', 子[m.end():])):
                出.append(子)
                continue
            X = _X在(子[:m.start()] + ' ' + 尾, 頭集 - {單, z._單(單)}, 句首X)
            if not X or X == 單 or X == z._單(單):
                出.append(子)
                continue
            別處 = s.replace(子, ' ')
            if not re.search('(?i)\\b' + re.escape(X.split('-')[-1][:-1] if len(X) > 4 else X), 別處):
                出.append(子)
                continue
            插 = m.end() + (len(' '.join(np)) + (1 if np else 0) if np else 0)
            if np:
                mm = re.match('\\s*' + '\\s+'.join((re.escape(w) for w in np)), 子[m.end():])
                插 = m.end() + (mm.end() if mm else 0)
            子 = 子[:插] + f' per {X}' + 子[插:]
            說.append(f"{m.group(1)}{(' ' + ' '.join(np) if np else '')} → per {X}")
            出.append(子)
        新句.append(''.join(出))
    if not 說:
        return None
    return (' '.join(新句), 說)
_各買 = re.compile('(?i)\\b(?:both|they|we|and [A-Z]?[a-z]+) each\\b|\\beach\\s+(?:buy|bought|get|got|take|took|pay|paid|eat|ate|have|had|make|made|need|use|sell|sold)s?\\b')
_比 = re.compile('(?i)\\b(?:cheaper|pricier|(?:more|less) expensive|longer|shorter|heavier|lighter|bigger|smaller|larger|faster|slower|older|younger|higher|lower|costlier)\\b')
_每第 = re.compile('(?i)\\bevery (?:other|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\\d+(?:st|nd|rd|th))\\b')

def _守(q, s):
    if _各買.search(s):
        return 'X and Y each buy N（每人各買，要乘人數）'
    if _比.search(s):
        return '比較詞（$5 cheaper：關係量，不是單價）'
    if _每第.search(s):
        return 'every Nth（每第 N 個）'
    句們 = z._句(s)
    人 = {w for w in re.findall('\\b([A-Z][a-z]+)\\b', ' '.join((t for t in 句們[:-1] if re.search('\\d', t)))) if w not in z._非人大寫 and w.lower() not in z._名停 | z._虛}
    問 = 句們[-1]
    if len(人) >= 2 and (re.search('(?i)\\b(?:he|she|his|her|him)\\b', 問) or len(set(re.findall('\\b([A-Z][a-z]+)\\b', 問)) & 人) == 1):
        return '題中多人、問一人（別人的量會被加進去）'
    return None

def 算(q):
    r = 改寫(q)
    if r is None:
        raise z._拒('沒有定義句')
    新, 說 = r
    因 = _守(q, 新)
    if 因:
        raise z._拒(因)
    舊 = z._主語寬
    z._主語寬 = _子('主語')
    try:
        try:
            值, 式 = z.算(新)
        except z._拒 as e:
            if not re.search('多條路徑|湊不出', str(e)) or not _子('准加'):
                raise
            if re.search('(?i)\\balready\\b|\\bbut\\b', 新) or z._移除.search(新):
                raise z._拒('准加 但題中有已有／移除（可能要減）')
            值, 式 = z.算(新, 准加=True)
            式 += '（准加）'
    finally:
        z._主語寬 = 舊
    return (值, 式, 說, 新)

def 解(q):
    if 中 or not 開():
        return None
    中.append(1)
    try:
        值, 式, 說, 新 = 算(q)
    except Exception:
        return None
    finally:
        中.pop()
    v = int(值) if 值.denominator == 1 else float(值)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f"（A1九三 率定義句：{'；'.join(說)}）", f'（A1八七 通用問句：{式}）', f'答：{v}']}

def 適用(題文):
    try:
        t = 題文 or ''
        return bool(re.search('\\d', t)) and bool(re.search('(?i)\\b(?:a|an|one|each|every)\\s+[a-z]+|\\b[a-z]+ costs?\\b', t))
    except Exception:
        return False
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            print(改寫(a))
            try:
                print(算(a)[:3])
            except z._拒 as e:
                print('拒：', e)
