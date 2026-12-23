# -*- coding: utf-8 -*-
import re
from fractions import Fraction

def _表() -> dict:
    import 問句讀法
    return 問句讀法.載().get('數謎') or {}

def _數(w: str):
    w = w.lower().strip()
    字 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'twenty': 20}
    if w in 字:
        return Fraction(字[w])
    try:
        return Fraction(w.replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return None
_數片 = '(\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty)'

def _步們(文: str, 表: dict):
    步 = []
    餘 = 文.strip(' ,.')
    樣們 = [(re.compile(p.replace('{k}', '(?P<k>' + _數片[1:-1] + ')'), re.I), 運, 固) for 運, 列 in (表.get('步') or {}).items() for p, 固 in ((x, None) if isinstance(x, str) else (x[0], x[1]) for x in 列)]
    接 = 表.get('接主詞') or '(?:he|she|they|you|I)'

    def 配(x):
        for 樣, 運, 固 in 樣們:
            m = 樣.match(x)
            if m:
                return (m, 運, 固)
        return None
    while 餘:
        餘 = re.sub('^(?:[,.]\\s*)?(?:[Aa]nd\\s+)?(?:[Tt]hen\\s+)?(?:,\\s*)?', '', 餘).strip()
        if not 餘:
            break
        中 = 配(餘)
        if not 中:
            m主 = re.match('(?:' + 接 + ')\\s+(?=[a-z])', 餘)
            中 = 配(餘[m主.end():]) if m主 else None
            if 中:
                餘 = 餘[m主.end():]
        if not 中:
            return None
        m, 運, 固 = 中
        k = Fraction(固) if 固 is not None else _數(m.group('k'))
        if k is None:
            return None
        步.append((運, k))
        餘 = 餘[m.end():].strip()
    return 步 or None
_項式 = re.compile('\\s*([+\\-−])?\\s*(\\d+(?:\\.\\d+)?(?:/\\d+)?)?\\s*(?:[*×·]\\s*)?([a-z])?\\s*')

def _邊(文: str):
    文 = 文.strip()
    if not 文:
        return None
    項們, i = ([], 0)
    while i < len(文):
        m = _項式.match(文, i)
        if not m or m.end() == i or (not (m.group(2) or m.group(3))):
            return None
        if 項們 and (not m.group(1)):
            return None
        號 = -1 if m.group(1) in ('-', '−') else 1
        係 = Fraction(m.group(2)) if m.group(2) else Fraction(1)
        項們.append((號 * 係, m.group(3)))
        i = m.end()
    return 項們

def _方程們(文: str):
    out = []
    for 片 in re.split('\\s*(?:,\\s*and|\\band\\b|,|;)\\s*', 文.strip()):
        if 片.count('=') != 1:
            return None
        左, 右 = (_邊(x) for x in 片.split('='))
        if 左 is None or 右 is None:
            return None
        out.append((左, 右))
    return out or None

def 讀方程(讀者, 句們: list) -> str | None:
    殼們 = (_表().get('方程') or {}).get('殼') or []
    全 = ' '.join((s.strip() for s in 句們)).strip().rstrip('?.').strip()
    if '=' not in 全:
        return '不歸'
    m = None
    for 殼 in 殼們:
        式 = 殼.replace('{v}', '(?P<v>[a-z])').replace('{eq}', '(?P<eq>[0-9a-z+\\-−*×·/=.,;\\s]+?)')
        m = re.fullmatch('(?i)' + 式, 全)
        if m:
            break
    if not m:
        return '不歸'
    問字 = m['v']
    式們 = _方程們(m['eq'])
    if not 式們:
        return '【漏讀】方程：讀不完：' + m['eq'][:80]
    已知, 主式 = ({}, [])
    for 左, 右 in 式們:
        if len(左) == 1 and 左[0][1] and (左[0][0] == 1) and (len(右) == 1) and (not 右[0][1]) and (左[0][1] != 問字):
            if 左[0][1] in 已知:
                return '【漏讀】方程：同一個字母代入兩次'
            已知[左[0][1]] = 右[0][0]
        else:
            主式.append((左, 右))
    if len(主式) != 1:
        return '【不支援】方程：主方程不是恰好一條（聯立／沒有方程）'
    左, 右 = 主式[0]
    字們 = {v for _, v in 左 + 右 if v}
    if 問字 not in 字們:
        return '【關係讀錯】方程：問的字母不在方程裡'
    if 字們 - {問字} - set(已知):
        return '【不支援】方程：還有沒代入的字母（不是一元）：' + ','.join(sorted(字們 - {問字} - set(已知)))
    簿 = 讀者.簿
    物 = 簿.物號('數')
    簿.物註[物] = '可分'

    def 開(值, 前='a'):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        簿.量註[名] = '可負'
        return 名
    簿.量名['答'] = None
    簿.量註['答'] = '可負'
    字名 = {問字: '答', **{v: 開(k, '代') for v, k in 已知.items() if v in 字們}}
    正, 負 = ([], [])
    n = 0
    for 邊, 向 in ((左, 1), (右, -1)):
        for 係, v in 邊:
            if 係 == 0:
                continue
            k = abs(係)
            if v:
                if k == 1:
                    名 = 字名[v]
                else:
                    n += 1
                    名 = 開(None, '項')
                    簿.事實.append(('比較', f'W方程項{n}', 0, 名, 字名[v], 物, '倍', k))
            else:
                名 = 開(k, '常')
            (正 if (係 > 0) == (向 > 0) else 負).append(名)
    if not 正 or not 負:
        return '【不支援】方程：有一邊是 0（這版不接）'
    和 = 開(None, '和')
    簿.事實.append(('加總', 'W方程左', 0, 和, 正))
    簿.事實.append(('加總', 'W方程右', 0, 和, 負))
    簿.問 = '答'
    return None
_整註 = '可負 可數不可分'

def _開整(簿, 值, 前='a', 註=_整註):
    名 = 簿.新量名(前)
    簿.量名[名] = 值
    簿.量註[名] = 註
    return 名

def 讀公因倍(讀者, 句們: list) -> str | None:
    表 = _表().get('公因倍') or {}
    if not 表 or len(句們) != 1:
        return '不歸'
    因, 倍 = ('|'.join(表.get(k) or ['(?!)']) for k in ('公因', '公倍'))
    m = re.fullmatch('(?i)(?:' + '|'.join(表.get('問頭') or []) + ')\\s+(?:the\\s+)?(?:(?P<因>' + 因 + ')|(?P<倍>' + 倍 + '))\\s+(?:of|for|between)\\s+(?:the numbers\\s+)?(?P<數>\\d+(?:(?:,\\s*(?:and\\s+)?|\\s+and\\s+)\\d+)+)\\s*[?.]?', 句們[0].strip())
    if not m:
        return '不歸'
    數 = [int(x) for x in re.findall('\\d+', m['數'])]
    if min(數) < 1:
        return '【規則守門】公因數、公倍數只收正整數'
    簿 = 讀者.簿
    物 = 簿.物號('數')
    簿.物註[物] = '可分'
    步 = 0

    def 公因(a名, a, b名, b):
        nonlocal 步
        while True:
            步 += 1
            商, 餘 = (_開整(簿, None, '商'), _開整(簿, None, '餘'))
            簿.事實.append(('整除', f'W輾轉{步}', 0, a名, b名, 商, 餘, None, False))
            if a % b == 0:
                return (b名, b)
            a名, a, b名, b = (b名, b, 餘, a % b)
    名, 值 = (_開整(簿, Fraction(數[0])), 數[0])
    for n in 數[1:]:
        n名 = _開整(簿, Fraction(n))
        g名, g = 公因(名, 值, n名, n)
        if m['因']:
            名, 值 = (g名, g)
            continue
        份, 零, 倍名 = (_開整(簿, None, '份'), _開整(簿, Fraction(0), '零'), _開整(簿, None, '倍'))
        步 += 1
        簿.事實.append(('整除', f'W輾轉{步}', 0, 名, g名, 份, 零, None, False))
        簿.事實.append(('比較', f'W公倍{步}', 0, 倍名, n名, 物, '倍', 份))
        名, 值 = (倍名, 值 // g * n)
    簿.問 = 名
    return None

def 讀相鄰數(讀者, 句們: list) -> str | None:
    if not re.search('(?i)\\b(?:consecutive|successive)\\b', ' '.join(句們)):
        return '不歸'
    import 數的關係 as 關
    if 關.sp is None:
        return '不歸'
    文 = ' '.join(句們)
    try:
        if not 關.適用(文):
            return '不歸'
        讀 = 關._讀者(關._詞們(文))
        讀.讀()
    except Exception:
        return '不歸'
    群, 問 = (讀.群, 讀.問)
    if 群.類 not in ('seq', 'mult') or isinstance(問, (list, tuple, 關.分數對)) or len(群.syms) != 1:
        return '不歸'
    x = 群.syms[0]
    限 = 群.限.get(x) or set()
    if 'neg' in 限:
        return '不歸'
    註 = '可數不可分' if 限 & {'pos', 'nonneg'} else _整註
    try:
        式們 = [關.sp.Poly(關.sp.expand(a - b), x) for a, b, _ in 讀.式]
        問式 = 關.sp.Poly(關.sp.expand(問), x)
    except Exception:
        return '不歸'
    if any((f.degree() != 1 for f in 式們)) or 問式.degree() > 1:
        return '不歸'
    簿 = 讀者.簿
    物 = 簿.物號('數')
    簿.物註[物] = '可分'
    F = lambda v: Fraction(int(v.p), int(v.q))
    n = [0]

    def 加(整, 部們):
        n[0] += 1
        簿.事實.append(('加總', f'W相鄰{n[0]}', 0, 整, 部們))

    def 乘(名, 底, k):
        n[0] += 1
        簿.事實.append(('比較', f'W相鄰{n[0]}', 0, 名, 底, 物, '倍', k))
    基 = _開整(簿, None, '數', 註)
    if 限 & {'even', 'odd'}:
        半, 雙 = (_開整(簿, None, '半'), _開整(簿, None, '雙'))
        乘(雙, 半, Fraction(2))
        加(基, [雙, _開整(簿, Fraction(1 if 'odd' in 限 else 0))])
    成名 = {}
    for e in 群.成員 if 群.類 == 'seq' else []:
        差 = F(關.sp.expand(e - x))
        成名[關.sp.expand(e)] = 基 if 差 == 0 else _開整(簿, None, '數', 註)
        if 差 != 0:
            加(成名[關.sp.expand(e)], [基, _開整(簿, 差)])

    def 線(係, 常, 前='式'):
        名 = 基
        if 係 != 1:
            名 = _開整(簿, None, '項', '可負')
            乘(名, 基, 係)
        if 常 == 0:
            return 名
        和 = _開整(簿, None, 前, '可負')
        加(和, [名, _開整(簿, 常, '常', '可負')])
        return 和
    for (a, b, _), f in zip(讀.式, 式們):
        a, b = (關.sp.expand(關.sp.sympify(v)) for v in (a, b))
        if b.is_number and 成名 and (關.sp.expand(a - sum(成名)) == 0):
            加(_開整(簿, F(關.sp.Rational(b)), '和', '可負'), list(成名.values()))
        else:
            c1, c0 = (F(v) for v in f.all_coeffs())
            零 = _開整(簿, Fraction(0), '零', '可負')
            加(零, [線(c1, c0)])
    q = 關.sp.expand(問)
    if q in 成名:
        簿.問 = 成名[q]
    else:
        係 = 問式.all_coeffs()
        簿.問 = 線(F(係[0]), F(係[1])) if len(係) == 2 else 線(Fraction(0), F(係[0]))
    return None

def 讀(讀者, 句們: list) -> str | None:
    for 讀法 in (讀方程, 讀公因倍, 讀相鄰數):
        因 = 讀法(讀者, 句們)
        if 因 != '不歸':
            return 因
    表 = _表()
    if not 表 or len(句們) < 2:
        return '不歸'
    全 = ' '.join(句們)
    if not re.search('(?i)\\b(?:' + '|'.join(表.get('主詞') or ['a number']) + ')\\b', 全):
        return '不歸'
    問 = 句們[-1]
    if not re.match('(?i)^(?:' + '|'.join(表.get('問句') or []) + ')\\s*[?.]?$', 問.strip()):
        return '不歸'
    前句們 = list(句們[:-1])
    while len(前句們) > 1 and (not re.search('\\d', 前句們[0])) and (not re.match('^(?i:' + '|'.join(表.get('開頭') or []) + ')\\b', 前句們[0].strip())):
        前句們.pop(0)
    身 = ' '.join(前句們)
    m結 = re.search('(?i)(?:^|[.,]\\s*|\\s)(?:' + '|'.join(表.get('結果') or []) + ')\\s+' + _數片 + '\\s*\\.?$', 身)
    if not m結:
        return '不歸'
    R = _數(m結.group(1))
    串 = 身[:m結.start()].strip(' ,.')
    串 = re.sub('^(?i:' + '|'.join(表.get('開頭') or []) + ')\\s*[,.]?\\s*', '', 串)
    步 = _步們(串, 表)
    if not 步:
        return '【漏讀】數謎：運算步驟讀不完：' + 串[:80]
    if any((運 == '除' and k == 0 for 運, k in 步)):
        return '【規則守門】數謎：除以 0'
    簿 = 讀者.簿
    物 = 簿.物號('數')
    簿.物註[物] = '可分'

    def 開(值, 前='a'):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        簿.量註[名] = '可負'
        return 名
    簿.量名['答'] = None
    簿.量註['答'] = '可負'
    前 = '答'
    for i, (運, k) in enumerate(步):
        後 = 開(R if i == len(步) - 1 else None, 'y')
        ID = f'W數謎{i + 1}'
        if 運 == '乘':
            簿.事實.append(('比較', ID, 0, 後, 前, 物, '倍', k))
        elif 運 == '除':
            簿.事實.append(('比較', ID, 0, 前, 後, 物, '倍', k))
        elif 運 == '加':
            簿.事實.append(('加總', ID, 0, 後, [前, 開(k)]))
        elif 運 == '減':
            簿.事實.append(('加總', ID, 0, 前, [後, 開(k)]))
        前 = 後
    簿.問 = '答'
    return None
