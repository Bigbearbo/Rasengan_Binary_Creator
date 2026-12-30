# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 擋下
import 數詞
_表快: dict = {}

def _表() -> dict:
    if not _表快:
        _表快.update(json.loads((Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '約略詞.json').read_text(encoding='utf-8')))
    return _表快
_數字詞 = None

def _數片() -> str:
    global _數字詞
    if _數字詞 is None:
        字 = [w for w in 數詞.一到(19) if w != 'zero'] + ['twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
        _數字詞 = '(?:\\$\\s?)?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?|(?:an?\\s+)?(?:half|dozen|third|quarter|hundred|thousand)\\b|twice\\b|an\\s+hour\\b|(?:' + '|'.join(sorted(字, key=len, reverse=True)) + ')\\b'
    return _數字詞

def 拆(q: str) -> tuple[str, list[dict]]:
    表 = _表()
    if not 表:
        return (q, [])
    類 = {w: k for k in ('約', '略少') for w in 表.get(k) or []}
    if not re.search('(?i)\\b(?:' + '|'.join((re.escape(w) for w in [*類, *(表.get('數後') or [])])) + ')(?!\\w)', q):
        return (q, [])
    前 = '|'.join((re.escape(w) for w in sorted(類, key=len, reverse=True)))
    後 = '|'.join((re.escape(w) for w in 表.get('數後') or [])) or '(?!)'
    不 = 表.get('不是約略前') or {}
    記: list[dict] = []

    def 換(m):
        詞 = m['w'].lower()
        上 = re.findall('[A-Za-z]+', m.string[:m.start()].rsplit('.', 1)[-1].lower())
        if 上 and 上[-1] in (不.get(詞) or []):
            return m.group(0)
        記.append({'詞': 詞, '類': 類[詞], '數': m['n'].strip()})
        return m['n'][0].upper() + m['n'][1:] if m['w'][0].isupper() else m['n']

    def 換後(m):
        記.append({'詞': m['w'].lower(), '類': '約', '數': m['n'].strip()})
        return m['n']
    import 題文正規
    片 = 題文正規.切句(q, '舊留空白')
    for i in range(0, len(片), 2):
        s = 片[i]
        if not s or s.rstrip().endswith('?'):
            continue
        s = re.sub('\\b(?P<w>' + 前 + ')\\s+(?P<n>' + _數片() + ')', 換, s, flags=re.I)
        片[i] = re.sub('(?P<n>\\b\\d[\\d,]*(?:\\.\\d+)?)\\s+(?P<w>' + 後 + ')\\b', 換後, s, flags=re.I)
    return (''.join(片), 記) if 記 else (q, [])

def _用到(淨: str, 記: list[dict], 答, 解) -> bool:
    數們 = {x['數'].lstrip('$ ').replace(',', '') for x in 記}
    if not all((re.fullmatch('\\d+(?:\\.\\d+)?', n) for n in 數們)):
        return True
    for 變 in (lambda v: v + 1, lambda v: v * 2):

        def 換(m):
            n = m.group(0).replace(',', '')
            if n not in 數們:
                return m.group(0)
            v = 變(float(n))
            return str(int(v)) if v == int(v) else str(v)
        r = 解(re.sub('(?<![\\d.])\\d[\\d,]*(?:\\.\\d+)?(?![\\d])', 換, 淨))
        if r.get('判') != '答' or str(r.get('答')) != str(答):
            return True
    return False

def _加約(文: str, 答, 詞='about') -> str:
    if not 文:
        return 文
    形 = {str(答)}
    if re.fullmatch('\\d{4,}', str(答)):
        形.add(f'{int(str(答)):,}')
    式 = '(?<![\\w.,/$])(?<!' + 詞 + ' )(\\$\\s?)?(' + '|'.join((re.escape(x) for x in sorted(形, key=len, reverse=True))) + ')(?![\\w/]|[.,]\\d)'
    return re.sub(式, lambda m: 詞 + ' ' + (m.group(1) or '') + m.group(2), 文)
_向 = {'最少': 1, '不只': 1, '最多': -1, '不到': -1}
_說 = {(1, True): 'more than', (1, False): 'at least', (-1, True): 'less than', (-1, False): 'at most'}

def _值(原: str, 值: str, v) -> str:
    文 = str(int(v)) if v == int(v) else str(v) if v < 1 else f'{float(v):g}'
    return ('$' if 原.startswith('$') else '') + 文 + (' times' if 原.lower() in ('twice', 'thrice') else '')

def _分數變(v, 向) -> list:
    from fractions import Fraction as F
    return [x for x in (F(3, 4), F(2, 3), F(5, 6), F(1, 4), F(1, 3), F(1, 6)) if (x > v) == (向 > 0) and x != v]

def 拆界線(q: str) -> tuple[list, list[dict]]:
    import 題文正規
    片 = 題文正規.切句(q, '舊留空白')
    from 基本 import 小字的
    前說 = [x for k in _向 for x in 小字的.表()['範圍的說法'][k]]
    後說 = _表().get('界後') or {}
    找 = re.compile('(?i)\\b(?:' + '|'.join(map(re.escape, sorted([*前說, *後說], key=len, reverse=True))) + ')\\b|\\d\\+ |\\d plus\\b')
    if not any((找.search(s) and (not s.rstrip().endswith('?')) for s in 片[::2])):
        return (片, [])
    import 基本
    import 開題守門
    import 螺旋語 as 語
    出 = []
    for i in range(0, len(片), 2):
        s = 片[i]
        if not s or s.rstrip().endswith('?') or (not 找.search(s)):
            continue
        行 = 基本.讀(s)
        數們 = {int(d['位']): d for d in 語.取欄(行, '數') if d['位'] and re.fullmatch('\\d+(?:[./]\\d+)?', d['值']) and (d['原字'].lower() not in ('a', 'an', 'no'))}
        動 = 語.取欄(行, '動')
        for d in 語.取欄(行, '用處'):
            起 = int(d['位'] or 0)
            n起 = next((k for k in sorted(數們) if k > 起), None)
            if d['哪種'] not in _向 or n起 is None or (詞 := s[起:n起].strip().lower()) not in 前說:
                continue
            if any((re.fullmatch('\\s+(?:[a-z]+\\s+)?', s[k + len(x['原字']):起]) for k, x in 數們.items() if k < 起)):
                return (片, [])
            n = 數們[n起]
            if 詞 == 'at least' and n['值'] == '1' and (any((u['哪種'] in ('每一個', '全部') for u in 語.取欄(行, '用處'))) or {d['原形'].lower() for d in 語.取欄(行, '字')} & __import__('概念.群和份', fromlist=['_代全'])._代全):
                continue
            if 詞 in ('over', 'under', 'above', 'below') and n['跟'].rstrip('0123456789') in ('植物', '地方', '家具', '容器') and ([x['原形'] for x in 動] == ['be']) and (not s.lower().startswith('there')):
                continue
            if 詞 == 'over' and any((x['原形'] in ('hand', 'turn') and int(x['位']) + len(x['原字']) == len(s[:起].rstrip()) for x in 動)):
                continue
            if 詞 == 'over' and len(數們) > 1 and __import__('概念.試算_缺哪次', fromlist=['_是次'])._是次(next((x['原字'] for x in 語.取欄(行, '詞') if x['號'] == n['跟']), '')):
                continue
            出.append({'片': i, '刪': (起, n起), '起': n起, '迄': n起 + len(n['原字']), '種': d['哪種'], '詞': 詞, '值': n['值'], '原': n['原字']})
        for m in re.finditer('(?i)\\s+(' + '|'.join(map(re.escape, 後說)) + ')\\b(?=\\s*(?:[.,!]|[a-z]))', s):
            前 = [k for k in 數們 if k < m.start() and re.fullmatch('(?:\\s+[a-z]+){0,2}', s[k + len(數們[k]['原字']):m.start()])]
            if 前 and (not any((m.start() < x['起'] and x['片'] == i and (x['刪'][0] <= m.end()) for x in 出))):
                n = 數們[max(前)]
                出.append({'片': i, '刪': m.span(), '起': max(前), '迄': max(前) + len(n['原字']), '種': 後說[m[1].lower()], '詞': m[1].lower(), '值': n['值'], '原': n['原字']})
        for k, n in 數們.items():
            if (m := re.match('\\+(?= [a-z])| plus(?= [a-z]+s\\b)', s[k + len(n['原字']):])):
                尾 = k + len(n['原字'])
                出.append({'片': i, '刪': (尾, 尾 + m.end()), '起': k, '迄': 尾, '種': '最少', '詞': 'or more', '值': n['值'], '原': n['原字']})
        這句 = [x for x in 出 if x['片'] == i]
        if any((開題守門.界線有用處(x['詞'], s, x['刪'][0], x['迄'], q) for x in 這句)) or (這句 and (any((x['情形'] in ('沒做',) for x in 動)) or 開題守門.是容量(s))):
            return (片, [])
    return (片, 出)

def _換(片: list, 記: list[dict], 值們: dict) -> str:
    片 = list(片)
    改 = [(x['片'], *x['刪'], '') for x in 記] + [(記[k]['片'], 記[k]['起'], 記[k]['迄'], _值(記[k]['原'], 記[k]['值'], v)) for k, v in 值們.items()]
    for i, a, b, 新 in sorted(改, key=lambda x: (x[0], x[1]), reverse=True):
        片[i] = 片[i][:a] + 新 + 片[i][b:]
    return ''.join((x[:1].upper() + x[1:] if k % 2 == 0 else x for k, x in enumerate(片)))

def _答界線(q: str, 解):
    from fractions import Fraction as F
    片, 記 = 拆界線(q)
    if not 記 or re.search('(?i)\\b(?:at least|at most|least|most|fewest|minimum|maximum|exactly)\\b', 片[-1] or 片[-2 if len(片) > 1 else -1]) or 拆(q)[1]:
        return None
    r = 解(_換(片, 記, {}))
    if not isinstance(r, dict) or r.get('判') != '答':
        return r

    def 拒(因):
        return 擋下.擋(r, f"題給量不精確（{'、'.join((x['詞'] + ' ' + x['原'] for x in 記))}）：{因}")
    底 = _數(r.get('答'))
    向們, 嚴 = ([], [])
    for k, x in enumerate(記):
        v, 向 = (F(x['值']), _向[x['種']])
        變 = []
        for 新 in _分數變(v, 向) if v < 1 else (v + 1, v * 2, v * 3) if 向 > 0 else (v - 1, v / 2 if (v / 2).denominator == 1 else (v - 1) / 2 + F(1, 2), v - 2):
            if 新 <= 0:
                continue
            y = 解(_換(片, 記, {k: 新}))
            if y.get('判') == '答':
                變.append(_數(y.get('答')) if 底 is not None else y.get('答'))
        if not 變:
            return 拒('換別的數就算不出來，看不出答案往哪邊')
        if 底 is None or None in 變:
            if any((str(y) != str(r['答']) for y in 變)):
                return 拒('答案會變')
            continue
        差 = [(y > 底) - (y < 底) for y in 變]
        if len({*差} - {0}) > 1:
            return 拒('答案有時變多有時變少')
        if any(差):
            向們.append(next((d for d in 差 if d)))
            嚴.append(x['種'] in ('不只', '不到') and 差[0] != 0)
    if len({*向們}) > 1:
        return 拒('一個往上、一個往下')
    r = dict(r, 界線=[{k: x[k] for k in ('詞', '種', '原')} for x in 記])
    if 向們:
        用 = [x for x in 記]
        詞 = 用[0]['詞'] if len(用) == 1 and 向們[0] == _向[用[0]['種']] and (嚴[0] == (用[0]['種'] in ('不只', '不到'))) and (用[0]['詞'] in ('over', 'under', 'more than', 'at least', 'at most')) else _說[向們[0], any(嚴)]
        r['界線答'] = 詞
        for k in ('答顯示', '答句'):
            if isinstance(r.get(k), str):
                r[k] = _加約(r[k], r['答'], 詞)
    return r

def _數(x):
    from fractions import Fraction as F
    try:
        return F(str(x).replace(',', '').strip('$% '))
    except (ValueError, ZeroDivisionError):
        return None

def 答(q: str, 解) -> dict:
    r = _照約略答(q, 解)
    if not isinstance(r, dict) or r.get('判') == '答' or (not (拆(q)[1] or 拆界線(q)[1])):
        return r
    原 = 解(q)
    return 原 if isinstance(原, dict) and 原.get('判') == '答' and ('求符合｜' in str(原.get('表'))) else r

def _照約略答(q: str, 解) -> dict:
    import 分段價
    from 概念 import 退和減
    if 退和減.說了滿多少(q):
        return 解(q)
    if 分段價.看幾個定價(q):
        return 解(q)
    if (界 := _答界線(q, 解)):
        return 界
    淨, 記 = 拆(q)
    if not 記:
        return 解(q)
    r = 解(淨)
    if not isinstance(r, dict):
        return r
    r = dict(r, 約略=記)
    if r.get('判') == '答' and r.get('答') is not None:
        r['約略答'] = _用到(淨, 記, r['答'], 解)
        import 題文正規
        if r['約略答'] and re.search('(?i)\\b(?:' + '|'.join(_表()['剛好']) + ')\\b', 題文正規.切句(q)[-1]):
            return dict(擋下.擋(r, f"【規則守門】題目只說 {記[0]['詞']} {記[0]['數']}，問的是剛好", 來源='約略量·問剛好'), 約略答=False)
        if r['約略答']:
            for k in ('答顯示', '答句'):
                if isinstance(r.get(k), str):
                    r[k] = _加約(r[k], r['答'])
    return r
