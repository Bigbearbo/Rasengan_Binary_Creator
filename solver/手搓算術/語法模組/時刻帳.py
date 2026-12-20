# -*- coding: utf-8 -*-
import re
from fractions import Fraction

def 讀(讀者, q: str) -> str | None:
    import 事件框架_時間帳 as 帳模
    s = re.sub('\\s+', ' ', (q or '').strip())
    if not s.endswith('?') or '?' in s[:-1]:
        return '不歸'
    if not re.search('(?i)\\b(?:what time|when)\\b', s):
        return _讀時長(讀者, s)
    X = 帳模._式()
    m = X['分題'].fullmatch(s[:-1])
    if not m:
        return '不歸'
    問 = re.sub(f",? (?:{X['合']})$", '', m['問'], flags=re.I)
    所 = X['問鐘'].fullmatch(問)
    if not 所:
        return '不歸'
    資 = 帳模.讀帳(m['身'])
    if 資 is None:
        return '不歸'
    活動, 帳 = 資
    if 帳模.規則語言.例外('時刻·抵達', 所['尾'] or ''):
        return '不歸'
    if not 帳模._同名(帳模._活動(所['主'], 活動), 活動):
        return '不歸'
    要 = '起' if re.fullmatch(X['起'], 所['動'], re.I) else '止'
    已知 = '止' if 要 == '起' else '起'
    段們 = 帳['段']
    if 要 in 帳 or 已知 not in 帳 or (not 段們) or 帳.get('未知段'):
        return '不歸'
    t, 規格 = 帳[已知]
    if 規格 == '裸':
        return '不歸'
    if 帳.get('跨日'):
        if 要 != '起':
            return '不歸'
        t += 帳模._每日()
    簿 = 讀者.簿
    所求 = f'時刻{規格}'
    簿.物註[簿.物號('時刻分')] = '可分'

    def 開(值, 前):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        簿.量註[名] = '可負'
        return 名
    簿.量名[所求] = None
    簿.量註[所求] = '可負'
    錨 = 開(Fraction(t), '鐘')
    段名們 = [開(Fraction(v), '段') for _, v, _ in 段們]
    if 要 == '止':
        簿.事實.append(('加總', 'W時刻帳', 0, 所求, [錨] + 段名們))
    else:
        簿.事實.append(('加總', 'W時刻帳', 0, 錨, [所求] + 段名們))
    簿.問 = 所求
    簿.問時刻 = True
    return None

def _之間式():
    import 問句讀法
    表 = 問句讀法.載().get('時長之間') or {}
    選 = lambda k: '|'.join((re.escape(w) for w in sorted(表.get(k) or [], key=len, reverse=True))) or '(?!)'
    return re.compile(f"(?i)how many (?P<單>minutes?) (?:{選('存在')}) (?:{選('介')}) (?:{選('兩')}) (?P<主>[a-z]+(?: [a-z]+)?)")

def _讀時長(讀者, s: str) -> str | None:
    import 事件框架_時間帳 as 帳模
    X = 帳模._式()
    m = X['分題'].fullmatch(s[:-1])
    if not m:
        return '不歸'
    問 = re.sub(f",? (?:{X['合']})$", '', m['問'], flags=re.I)
    所 = X['問數'].fullmatch(問) or X['問長'].fullmatch(問) or X['問形'].fullmatch(問)
    間 = None if 所 else _之間式().fullmatch(問)
    if not (所 or 間):
        return '不歸'
    資 = 帳模.讀帳(m['身']) or 帳模.讀帳(m['身'] + '.')
    if 資 is None:
        return '不歸'
    活動, 帳 = 資
    if 帳['段'] or 帳.get('未知段') or '起' not in 帳 or ('止' not in 帳):
        return '不歸'
    單 = ((所 or 間)['單'] or 'minute').lower().rstrip('s')
    if 單 != 'minute':
        return '不歸'
    if 所:
        if not (所.re is X['問數'] and 所['無主']):
            問名 = 帳模._活動(所['主'], 活動)
            if 帳模._是全程(問名):
                問名 = 活動
            if not 帳模._同名(問名, 活動):
                return '不歸'
            if 所.groupdict().get('ing') or (所.groupdict().get('動') and 帳模._類(所['動']) != '整段'):
                return '不歸'
        差 = 帳模._時差(帳['起'], 帳['止'], 帳.get('跨日'))
        if 差 is None:
            return '不歸'
        早, 晚 = (差[0], 差[0] + 差[-1])
    else:
        頭, 名 = (活動.split()[-1].lower(), 間['主'].split()[-1].lower())
        if 名 not in (頭 + 's', 頭 + 'es'):
            return '不歸'
        (a, ag), (b, bg) = (帳['起'], 帳['止'])
        if '裸' in (ag, bg) or 帳.get('跨日') or a == b:
            return '不歸'
        早, 晚 = (min(a, b), max(a, b))
    簿 = 讀者.簿
    簿.物註[簿.物號('時刻分')] = '可分'
    所求 = 簿.新量名('長')
    簿.量名[所求] = None
    早名, 晚名 = (簿.新量名('鐘'), None)
    簿.量名[早名] = Fraction(早)
    晚名 = 簿.新量名('鐘')
    簿.量名[晚名] = Fraction(晚)
    簿.事實.append(('加總', 'W時刻帳', 0, 晚名, [早名, 所求]))
    簿.問 = 所求
    return None

def 出口答(表: str, 答):
    mq = re.search('(?m)^問 時刻(十二|二四)\\s*$', str(表 or ''))
    if not mq or 答 is None:
        return 答
    try:
        分 = Fraction(str(答))
    except (ValueError, ZeroDivisionError):
        return 答
    if 分.denominator != 1:
        return 答
    分 = int(分) % 1440
    if mq.group(1) == '十二':
        import 事實表句型
        return 事實表句型.時刻字(分)
    h, mi = divmod(分, 60)
    return f'{h:02d}:{mi:02d}'
