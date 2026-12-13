# -*- coding: utf-8 -*-
import re
錢字 = {'dollar', 'dollars', 'usd', 'euro', 'euros', 'cent', 'cents', '$', 'yuan', 'rupee', 'rupees', 'peso', 'pesos'}
人字 = {'he', 'she', 'they', 'i', 'we', 'you', 'friend', 'friends', 'mom', 'dad', 'mother', 'father', 'brother', 'sister', 'son', 'daughter', 'teacher', 'boy', 'girl', 'man', 'woman', 'kid', 'child', 'children', 'uncle', 'aunt', 'grandma', 'grandpa', 'family', 'student', 'students', 'people', 'person', 'wife', 'husband', 'cousin', 'neighbor', 'boss', 'team', 'class', 'farmer', 'baker', 'plumber'}
價格句 = re.compile('\\b(costs?|costing|cost of|priced?|prices|worth|sells?\\b[^.]*\\bfor|sold\\b[^.]*\\bfor|charges?|charged|for \\$)', re.I)
虛字 = {'the', 'a', 'an', 'each', 'every', 'if', 'in', 'on', 'at', 'it', 'there', 'this', 'that', 'these', 'those', 'his', 'her', 'their', 'its', 'how', 'what'}
規則們 = ['差', '倍', '倍物', '價', '組']

def _拆(line):
    m = re.match('\\s*([A-Za-z_][A-Za-z_0-9]*)\\s*\\(', line)
    if not m:
        return None
    i, 深, 參, 起 = (m.end(), 1, [], m.end())
    while i < len(line):
        c = line[i]
        if c == '(':
            深 += 1
        elif c == ')':
            深 -= 1
            if 深 == 0:
                參.append(line[起:i].strip())
                return (m.group(1), 參, line[i + 1:])
        elif c == ',' and 深 == 1:
            參.append(line[起:i].strip())
            起 = i + 1
        i += 1
    return None

def _數(s):
    return bool(re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', s.strip()))

def _單數(w):
    w = w.strip()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(ss|sh|ch|x)es$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _是人(名, 原文):
    詞 = 名.lower().split()
    if not 詞:
        return False
    if 詞[-1] in 人字 or any((w in 人字 for w in 詞)):
        return True
    if 原文:
        大寫 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+', 原文)} - 虛字
        if any((w in 大寫 for w in 詞 if w not in 虛字)):
            return True
    return False

def _圈說是人(名):
    try:
        import sys
        from pathlib import Path
        根 = str(Path(__file__).resolve().parents[3])
        if 根 not in sys.path:
            sys.path.append(根)
        from 分層 import 圈 as Z
        return bool(Z.是子集(名, 'person'))
    except Exception:
        return False

def _是價格句(物名, 原句):
    if 價格句.search(原句):
        return True
    頭 = re.escape(物名.lower().split()[-1]) if 物名.split() else ''
    if not 頭:
        return False
    s = 原句.lower()
    return bool(re.search(f'\\b(?:a|an)\\s+[^.$]{{0,20}}\\b{頭}(?:e?s)?\\b[^.$]{{0,10}}\\b(?:is|costs?)\\s+\\$?\\d', s) or re.search(f'\\b{頭}(?:e?s)?\\b[^.$]{{0,25}}\\b(?:is|are|was|were)\\s+\\$?[\\d,.]+\\s*(?:each|apiece|a piece|per)\\b', s))

def _差(n, a, 上):
    if n != 'differ' or len(a) != 4 or (not _數(a[3])):
        return None
    A, B, X, v = a
    基 = f'have({A}, {物}, ?, -)' if '倍物' in 上['開'] and (物 := _倍物比(A, B, 上)) else _基(A, B, X)
    if v.startswith('-'):
        return f'have({A}, {X}, sub({基}, {v[1:]}), -)'
    return f'have({A}, {X}, add({基}, {v}), -)'

def _倍物比(A, B, 上):
    b = _單數(B.lower())
    for l in 上.get('全行') or []:
        t = _拆(l)
        if t and t[0] == 'have' and (len(t[1]) >= 3) and (t[1][0].lower() == A.lower()) and (_單數(t[1][1].lower()) == b):
            return t[1][1]
    原文 = 上.get('原文') or 上.get('原句') or ''
    if b != B.lower().strip() and (_是人(A, 原文) or _圈說是人(A)) and (not _是人(B, 原文)) and (' ' not in B.strip()):
        return b
    return None
_時介 = re.compile('^(?:in|on|at|during|last|the previous|the next)\\s+(.+)$', re.I)

def _基(A, B, X):
    if (m := _時介.match(B.strip())):
        return f'have({A}, {X}, ?, {m.group(1)})'
    return f'have({B}, {X}, ?, -)'

def _倍(n, a, 上):
    if n != 'times' or len(a) != 4 or (not _數(a[3])):
        return None
    A, B, X, k = a
    if '倍物' in 上['開'] and (物 := _倍物比(A, B, 上)):
        return f'have({A}, {X}, mul({k}, have({A}, {物}, ?, -)), -)'
    return f'have({A}, {X}, mul({k}, {_基(A, B, X)}), -)'

def _減(n, a, 上):
    if n != 'change' or len(a) < 3 or (not _數(a[2])) or (not a[2].startswith('-')):
        return None
    t = a[3] if len(a) >= 4 else '-'
    return f'lose({a[0]}, {a[1]}, {a[2][1:]}' + (f', {t})' if t and t != '-' else ')')

def _價(n, a, 上):
    if n != 'have' or len(a) < 3 or (not _數(a[2])) or (a[1].strip().lower() not in 錢字):
        return None
    if len(a) >= 4 and a[3].strip() not in ('-', ''):
        return None
    原 = 上.get('原句') or ''
    if not _是價格句(a[0], 原) or _是人(a[0], 上.get('原文') or 原):
        return None
    物 = re.sub('^(each|a|an|the)\\s+', '', a[0].strip(), flags=re.I)
    return f'price({物}, {a[2]}, {a[1]})'

def _組(n, a, 上):
    if n != 'pergroup' or len(a) != 3 or (not _數(a[2])):
        return None
    return f'rate({a[0]}, {a[1]}, {a[2]}, {a[0]})'
修補們 = ['補單位', '單位頭', '時點句', '時點雙']
_量詞 = {'minute', 'hour', 'second', 'day', 'week', 'month', 'year', 'liter', 'litre', 'gallon', 'quart', 'pint', 'cup', 'ounce', 'pound', 'gram', 'kilogram', 'mile', 'foot', 'feet', 'inch', 'yard', 'meter', 'box', 'bag', 'pack', 'packet', 'jar', 'bottle', 'can', 'carton', 'crate', 'basket', 'bowl', 'plate', 'slice', 'piece', 'pair', 'set', 'dozen', 'kind', 'type', 'bunch', 'bouquet', 'roll', 'sheet', 'stack', 'pile', 'loaf', 'bar', 'tray', 'batch', 'row', 'serving', 'scoop', 'tank', 'load', 'glass', 'spoonful', 'tablespoon', 'teaspoon', 'pot', 'bucket', 'barrel', 'case', 'stick'}

def _在句(字, 原句):
    w = 字.strip().lower()
    if not w:
        return False
    s = 原句.lower()
    for v in {w, _單數(w), w + 's', w + 'es', 'feet' if w == 'foot' else w}:
        if re.search(f'(?<![a-z]){re.escape(v)}(?![a-z])', s):
            return True
    return False

def _句中名詞(數, 原句):
    s = 原句.lower().replace(',', '')
    m = re.search(f"(?<![\\d.]){re.escape(數.strip())}\\s+(?:more\\s+|extra\\s+)?([a-z][a-z'-]+)", s)
    if not m:
        return None
    w = m.group(1)
    return None if w in 虛字 or w in {'more', 'less', 'fewer', 'times', 'and', 'or', 'to', 'of', 'percent'} else _單數(w)

def _補單位(n, a, 上):
    if n != 'have':
        return None
    原 = 上.get('原句') or ''
    if len(a) == 2 and _數(a[1]):
        u = _句中名詞(a[1], 原)
        return f'have({a[0]}, {u}, {a[1]}, -)' if u else None
    if len(a) in (3, 4) and _數(a[1]) and (not _數(a[2])) and (a[2].strip() not in ('-', '', '?')):
        if not _在句(a[2].split()[-1], 原):
            return None
        t = a[3] if len(a) == 4 else '-'
        return f'have({a[0]}, {a[2]}, {a[1]}, {t})'
    return None

def _單位頭(n, a, 上):
    原 = 上.get('原句') or ''
    槽 = 1 if n in ('have', 'rate') and len(a) >= 3 else 0 if n == 'price' and len(a) >= 2 else None
    if 槽 is None:
        return None
    m = re.fullmatch('\\s*(.+?)\\s+of\\s+(.+?)\\s*', a[槽], flags=re.I)
    if not m:
        return None
    A, B = (m.group(1).strip(), m.group(2).strip())
    頭 = _單數(A.lower().split()[-1])
    if 頭 not in _量詞 or len(A.split()) > 2 or (not _在句(頭, 原)) or any((_在句(w, 原) for w in B.split() if w not in 虛字)):
        return None
    b = list(a)
    b[槽] = 頭
    return f"{n}({', '.join(b)})"
_時點片 = re.compile('\\b(last (?:night|holiday|week|weekend|month|year|summer|winter|time)|yesterday|today|tonight|tomorrow|this (?:morning|afternoon|evening|week|weekend|month|year)|next (?:week|month|year|day)|on (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|in the (?:morning|afternoon|evening))\\b', re.I)

def _時點句(n, a, 上):
    if n != 'have' or len(a) != 4 or a[3].strip() not in ('-', ''):
        return None
    原 = 上.get('原句') or ''
    if re.search('\\bfrom\\s+\\w+\\s+(?:to|through|until|till)\\s+\\w+', 原, re.I):
        return None
    m = next((x for x in _時點片.finditer(原) if not re.search('\\b(than|as)\\s+$', 原[:x.start()], re.I)), None)
    if not m:
        return None
    t = re.sub('^on\\s+', '', m.group(1).lower())
    return f'have({a[0]}, {a[1]}, {a[2]}, {t})'
_起字 = re.compile('\\b(initially|at first|originally|in the beginning|at the beginning|at the start|to start with|to begin with)\\b', re.I)
_末字 = re.compile('\\b(now|in the end|at the end|finally|anymore|still has|still have|(?:has|have|had|is|are|was|were) \\w*\\s*left)\\b', re.I)

def _時點雙(n, a, 上):
    if n != 'have' or len(a) != 4 or a[3].strip() not in ('-', '') or (not _數(a[2])):
        return None
    鍵 = (a[0].strip().lower(), _單數(a[1].strip().lower()))
    同 = 0
    for l in 上.get('全行') or []:
        t = _拆(l)
        if t and t[0] == 'have' and (len(t[1]) == 4) and (t[1][3].strip() in ('-', '')) and ((t[1][0].strip().lower(), _單數(t[1][1].strip().lower())) == 鍵):
            同 += 1
    if 同 < 2:
        return None
    原 = 上.get('原句') or ''
    主 = [w for w in a[0].lower().split() if w not in 虛字]
    if not 主 or not any((_在句(w, 原) for w in 主)) or (not _在句(a[1].split()[-1], 原)):
        return None
    起, 末 = (_起字.search(原), _末字.search(原))
    if 起 and (not 末):
        t = 'start'
    elif 末 and (not 起):
        t = 'end'
    else:
        return None
    return f'have({a[0]}, {a[1]}, {a[2]}, {t})'
_表 = {'差': _差, '倍': _倍, '減': _減, '價': _價, '組': _組, '補單位': _補單位, '單位頭': _單位頭, '時點句': _時點句, '時點雙': _時點雙}

def 對齊一行(line, 開=None, 原句='', 原文='', 全行=None):
    開 = set(規則們 if 開 is None else 開)
    t = _拆(line)
    if not t:
        return (line, None)
    n, a, 尾 = t
    上 = {'開': 開, '原句': 原句, '原文': 原文, '全行': 全行 or []}
    用 = []
    for 名, f in _表.items():
        if 名 not in 開 or 名 in 修補們:
            continue
        新 = f(n, a, 上)
        if 新:
            line, 用 = (新 + 尾, [名])
            break
    for 名 in 修補們:
        if 名 not in 開:
            continue
        t = _拆(line)
        if not t:
            break
        新 = _表[名](t[0], t[1], 上)
        if 新:
            line = 新 + t[2]
            用.append(名)
    return (line, '+'.join(用) or None)

def 對齊(lines, 開=None, 原句='', 原文='', 全行=None):
    return [對齊一行(l, 開, 原句, 原文, 全行 if 全行 is not None else lines)[0] for l in lines or []]
_自測 = [('差', ['differ(maya, owen, sticker, 7). source(none)'], 'Maya has 7 more stickers than Owen.', None, ['have(maya, sticker, add(have(owen, sticker, ?, -), 7), -). source(none)']), ('差', ['differ(lia, ben, shell, -13).'], 'Lia has 13 fewer shells than Ben.', None, ['have(lia, shell, sub(have(ben, shell, ?, -), 13), -).']), ('倍', ['times(kofi, ada, stamp, 3).'], 'Kofi has three times as many stamps as Ada.', None, ['have(kofi, stamp, mul(3, have(ada, stamp, ?, -)), -).']), ('倍物', ['have(rina, green bead, 17, -).', 'times(rina, green beads, yellow bead, 2).'], 'She has twice as many yellow beads.', None, ['have(rina, green bead, 17, -).', 'have(rina, yellow bead, mul(2, have(rina, green bead, ?, -)), -).']), ('減', ['change(omar, dollar, -29, -).'], 'Omar spent $29.', None, ['lose(omar, dollar, 29).']), ('價', ['have(lamp, dollar, 41, -).'], 'The lamp costs $41.', None, ['price(lamp, 41, dollar).']), ('價（人不換）', ['have(nadia, dollar, 41, -).'], 'Nadia is worth $41 to the team.', None, ['have(nadia, dollar, 41, -).']), ('價（不是價格句不換）', ['have(jar, dollar, 41, -).'], 'There is $41 in the jar.', None, ['have(jar, dollar, 41, -).']), ('組', ['pergroup(crate, pear, 13).'], 'Each crate holds 13 pears.', None, ['rate(crate, pear, 13, crate).']), ('價（a X is $n）', ["have(kid's taco, dollar, 4, -)."], "A kid's taco is $4.", None, ["price(kid's taco, 4, dollar)."]), ('價（一筆錢不換）', ['have(reward, dollar, 9000, -).'], 'The reward is $9,000.', None, ['have(reward, dollar, 9000, -).']), ('倍物（人＋普通名詞）', ['times(baker, muffins, scone, 3).'], 'A baker makes three times as many scones as muffins.', None, ['have(baker, scone, mul(3, have(baker, muffin, ?, -)), -).']), ('倍物（差）', ['differ(rancher, ducks, hen, 6).'], 'A rancher has 6 more hens than ducks.', None, ['have(rancher, hen, add(have(rancher, duck, ?, -), 6), -).']), ('倍（兩個人不當物品）', ['times(tariq, lena, coin, 4).'], 'Tariq has 4 times as many coins as Lena.', None, ['have(tariq, coin, mul(4, have(lena, coin, ?, -)), -).']), ('差（基準是時間）', ['differ(priya, in april, dollar, -350).'], 'In May, Priya earned $350 less than in April.', None, ['have(priya, dollar, sub(have(priya, dollar, ?, april), 350), -).']), ('減（預設不開）', ['change(omar, dollar, -29, -).'], 'Omar spent $29.', None, ['change(omar, dollar, -29, -).']), ('修:補單位', ['have(tavi, 7).'], 'Tavi has 7 kites.', None, ['have(tavi, kite, 7, -).']), ('修:補單位', ['have(tavi, 7, kite).'], 'Tavi has 7 kites.', None, ['have(tavi, kite, 7, -).']), ('修:補單位', ['have(tavi, 7, kite).'], 'Tavi has 7 of them.', None, ['have(tavi, 7, kite).']), ('修:單位頭', ['have(jun, liter of juice, 9, -).'], "Jun's jug can hold 9 liters.", None, ['have(jun, liter, 9, -).']), ('修:單位頭', ['have(jun, liter of juice, 9, -).'], "Jun's jug can hold 9 liters of juice.", None, ['have(jun, liter of juice, 9, -).']), ('修:單位頭', ['price(crate of plums, 31).'], 'They cost $31 per crate.', None, ['price(crate, 31).']), ('修:單位頭', ['have(jun, cup of juice, 9, -).'], 'Jun drank 9 glasses of juice.', None, ['have(jun, cup of juice, 9, -).']), ('修:單位頭', ['have(jun, bank of america, 9, -).'], 'Jun has 9 accounts at Bank of America.', None, ['have(jun, bank of america, 9, -).']), ('修:時點句', ['have(ines, pear, 6, -).'], 'Last night Ines ate 6 pears.', None, ['have(ines, pear, 6, last night).']), ('修:時點句', ['have(ines, pear, 6, -).'], 'On Friday, Ines picks 6 pears.', None, ['have(ines, pear, 6, friday).']), ('修:時點句', ['have(ines, pear, 6, -).'], 'Ines picks 6 pears.', None, ['have(ines, pear, 6, -).']), ('修:時點句', ['have(ines, pear, 6, -).'], 'From Monday to Friday, Ines picks 6 pears.', None, ['have(ines, pear, 6, -).']), ('修:時點句', ['have(ines, pear, 9, -).'], 'Today Ines wants 3 more pears than last night.', None, ['have(ines, pear, 9, today).']), ('修:時點雙', ['have(rui, piece, 1, -).', 'have(rui, piece, 4, -).'], 'Rui grabs one of the remaining pieces.', None, ['have(rui, piece, 1, -).', 'have(rui, piece, 4, -).']), ('修:時點雙', ['have(shop, cent, 4, -).', 'have(shop, cent, 9, -).'], 'Now Rui has 4 marbles.', None, ['have(shop, cent, 4, -).', 'have(shop, cent, 9, -).']), ('修:時點雙', ['have(rui, marble, 40, -).', 'have(rui, marble, 13, -).'], 'Rui initially had 40 marbles.', None, ['have(rui, marble, 40, start).', 'have(rui, marble, 13, -).']), ('修:時點雙', ['have(rui, marble, 13, -).', 'have(rui, marble, 40, -).'], 'Now Rui has 13 marbles left.', None, ['have(rui, marble, 13, end).', 'have(rui, marble, 40, -).']), ('修:時點雙', ['have(rui, marble, 40, -).'], 'Rui initially had 40 marbles.', None, ['have(rui, marble, 40, -).'])]
if __name__ == '__main__':
    壞 = 0
    for 名, 入, 句, _, 期 in _自測:
        if 名.startswith('修:'):
            出 = [對齊一行(入[0], [名[2:]], 句, 句, 入)[0]] + 入[1:]
        else:
            出 = 對齊(入, 開=規則們 + ['減'] if 名 == '減' else None, 原句=句, 原文=句)
        ok = 出 == 期
        壞 += not ok
        print('✓' if ok else '✗', 名, 入, '→', 出)
    print('OK' if not 壞 else f'FAIL {壞}')
