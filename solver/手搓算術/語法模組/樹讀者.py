# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction
_行內 = re.compile('(?<![\\w.])([a-z]\\d+)=(\\?|-?\\d+(?:\\.\\d+)?(?:/\\d+)?)')

def _字母(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(ord('A') + r) + s
    return s

def _照題文(字, 題):
    w = 字.strip()
    if not w or not 題:
        return w
    大 = re.search('\\b' + re.escape(w[:1].upper() + w[1:]) + '\\b', 題)
    小 = re.search('(?<![.!?]\\s)(?<!^)\\b' + re.escape(w[:1].lower() + w[1:]) + '\\b', 題)
    return 大.group(0) if 大 and (not 小) else w

def 轉表(樹表: str, 題: str='') -> str:
    行們 = [L.rstrip() for L in str(樹表 or '').splitlines() if L.strip()]
    對 = {}
    數 = {'人': 0, '物': 0, '處': 0}
    for L in 行們:
        m = re.match('名\\s+(人|物|處)(\\d+)\\s*=', L)
        if m and m.group(1) + m.group(2) not in 對:
            數[m.group(1)] += 1
            n = 數[m.group(1)]
            對[m.group(1) + m.group(2)] = {'人': f'人集合{_字母(n)}', '物': f'物{n}', '處': f'處{n}'}[m.group(1)]

    def 換號(s):
        return re.sub('(?<![\\w])(人|物|處)(\\d+)(?!\\d)', lambda m: 對.get(m.group(0), m.group(0)), s)
    量行, 已宣告, 出 = ([], set(), [])
    for L in 行們:
        本, 註 = (L.split('#', 1) + [''])[:2] if '#' in L else (L, '')
        本 = 本.rstrip()
        if re.match('量\\s+[a-z]\\d+\\s*=', 本):
            已宣告.add(本.split()[1])
            出.append(換號(本))
            continue
        for m in _行內.finditer(本):
            if m.group(1) not in 已宣告:
                已宣告.add(m.group(1))
                量行.append(f'量 {m.group(1)} = {m.group(2)}')
        本 = _行內.sub(lambda m: m.group(1), 本)
        本 = 換號(本)
        m = re.match('(名\\s+\\S+\\s*=\\s*)([^;]+?)(\\s*;.*)?$', 本)
        if m:
            本 = m.group(1) + _照題文(m.group(2), 題) + (m.group(3) or '')
        if 註:
            註 = 註.strip()
            if '【預設】' in 註:
                註 = '角色=起始·預設0【預設】（樹）'
            本 = f'{本}        # {註}'
        出.append(本)
    k = next((i for i, L in enumerate(出) if not L.startswith('名 ')), len(出))
    return '\n'.join(出[:k] + 量行 + 出[k:])

def _樹缺數(q, z):
    if os.environ.get('造表線_接主答_缺數', '1') == '0' or not isinstance(z, dict):
        return ''
    通 = [str(x) for x in z.get('通報') or []]
    缺 = [x for x in 通 if '有數字沒用到' in x]
    if 缺 and os.environ.get('造表線_接主答_缺數通報', '0') == '1':
        return '樹自己通報有數字沒用到（' + 缺[0][:60] + '）'
    序 = {int(m) for m in re.findall('\\b(\\d+)(?:st|nd|rd|th)\\b', q)}
    明 = {int(m) for m in re.findall('(?<![\\d.])(\\d+)(?![\\d.]|st\\b|nd\\b|rd\\b|th\\b)', q)}
    表值 = {int(m) for m in re.findall('\\bx\\d+=(\\d+)\\b', str(z.get('表') or ''))}
    當量 = 序 - 明 & 表值
    if 當量:
        return f'樹把序數 {sorted(當量)[0]} 當成量（序數是位置不是量）'
    return ''
_倍詞 = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3}
_數詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}

def 主線沒用數(r) -> set:
    主沒用 = set()
    for s in (r or {}).get('步驟') or []:
        s = str(s)
        if re.search('沒用到|讀不進格|沒進等式|沒進帳', s):
            主沒用 |= {int(v) for v in re.findall('(?<![\\d.])(\\d+)(?![\\d.])', s.split('：', 1)[-1])}
    return 主沒用

def 事實表沒讀數(q) -> set:
    import 每句出事實 as M
    out = set()
    try:
        壞 = M.讀不出的句(q)
    except Exception:
        return out
    句們 = M._句們(q)
    for s, _ in 壞:
        if 句們 and s == 句們[-1]:
            continue
        for x in M._數們(s):
            if x[2] is not None and Fraction(x[2]).denominator == 1:
                out.add(int(x[2]))
    return out

def _兩邊都沒用(q, 主沒用, z):
    表 = str(z.get('表') or '')
    倍們 = {int(v) for v in re.findall('倍 (?:[a-z]\\d+=)?(\\d+)', 表)}
    低 = q.lower()
    要倍 = {n for w, n in _倍詞.items() if re.search('\\b' + w + '\\b(?! the\\b)', 低) and re.search('\\b' + w + ' (?:as|the)\\b', 低)}
    for m in re.finditer('\\b(\\d+|' + '|'.join(_數詞) + ') times (?:as|more)\\b', 低):
        要倍.add(int(m.group(1)) if m.group(1).isdigit() else _數詞[m.group(1)])
    if 要倍 - 倍們:
        return f'題中倍數 {sorted(要倍 - 倍們)[0]} 倍沒進樹表'
    樹沒用 = {int(v) for n in z.get('通報') or [] if '有數字沒用到' in str(n) for v in re.findall('[a-z]\\d+=(\\d+)', str(n))}
    兩邊 = 樹沒用 & set(主沒用 or ())
    if 兩邊:
        return f'數 {sorted(兩邊)[0]} 樹自報沒用到、另一邊也沒讀進'
    return ''

def _小二(q):
    if os.environ.get('造表線_接主答_缺數範圍', '小二') == '全部':
        return True
    if re.search('(?i)\\$|%|\\bpercent|\\d/\\d|\\.\\d|\\b(?:half|twice|times|third|quarter|fraction|than|ratio|average)\\b', q):
        return False
    return len(re.findall('(?<![\\d.])\\d+(?:st|nd|rd|th)?\\b', q)) <= 3

def 獨答驗(q, z, 主沒用=(), 簽名='') -> str:
    缺 = _樹缺數(q, z) if _小二(q) else ''
    if 缺 or os.environ.get('造表線_獨答再驗', '1') == '0':
        return 缺
    分沒用 = next((n for n in z.get('通報') or [] if '有數字沒用到' in str(n) and re.search('\\d+/\\d+|%', str(n))), None)
    問句 = re.split('(?<=[.!])\\s+', q.strip())[-1]
    本文 = q[:len(q) - len(問句)]
    m問 = re.search('(?i)\\bhow (?:many|much)\\b[^?]*?\\b(?:did|does|do)\\s+(?:the |a |an |his |her |their )?([a-z]+)\\s+([a-z]+)', 問句)
    問事件 = bool(m問) and m問.group(2).lower() not in ('have', 'own', 'hold', 'keep', 'need', 'get', 'still', 'now', 'left') and re.search(f'(?i)\\b{re.escape(m問.group(2)[:4])}', 本文) and re.search('(?i)\\b(?:contains?|has|have|had|holds?)\\s+\\d', 本文)
    if 分沒用:
        return f'樹自報分數沒用到（{str(分沒用)[:60]}）'
    if 問事件 and '問句/' not in str(簽名 or ''):
        return '問句問事件量、樹答的是存量格'
    if __import__('英文樣板_使用者規則一')._替人買己物(q.lower()):
        return '有替別人買的（for his sister）或 of her own 另一筆，樹不分持有／所屬'
    if os.environ.get('造表線_獨答數用完', '1') != '0':
        return _兩邊都沒用(q, 主沒用, z)
    return ''

def _事件數沒用(z) -> str:
    for n in z.get('通報') or []:
        if '有數字沒用到' in str(n) and re.search('\\b(?:移轉|移動)\\(', str(n)):
            m = re.search('[a-z]\\d+=(\\d+(?:\\.\\d+)?)', str(n))
            return f"樹自報事件的數 {(m.group(1) if m else '')} 沒用到（事件不當干擾）"
    return ''

def _幹(w):
    w = w.lower()
    for 尾 in ('ies', 'es', 's'):
        if w.endswith(尾) and len(w) > len(尾) + 2:
            return w[:-len(尾)] + ('y' if 尾 == 'ies' else '')
    return w

def 問詞沒對上(q, 表) -> str:
    import 每句出事實 as M
    import 問句讀法 as Q
    句們 = M._句們(q)
    if len(句們) < 2:
        return ''
    問 = 句們[-1]
    表詞 = Q.載()
    略 = {w for k in ('合計詞', '末詞', '起詞', '泛詞') for w in 表詞.get(k, [])}
    身 = {_幹(w) for s in 句們[:-1] for w in re.findall('[A-Za-z]+', s)}
    身 |= {_幹(w) for w in re.findall('(?m)^名 \\S+ = ([^;]+)', str(表)) for w in re.findall('[A-Za-z]+', w)}
    for m in re.finditer('(?i)\\b(in|on|at|into|onto) (?:(?:the|a|an|his|her|their|its|both|all|each|every|\\d+) )?([a-z]+)\\b', 問):
        片 = f'{m.group(1)} {m.group(2)}'.lower()
        if 片 in 略 or m.group(2).lower() in 略 or any((片 in w or w.startswith(片) for w in 略)):
            continue
        m2 = re.match(' ([a-z]+)\\b', 問[m.end():])
        詞們 = [m.group(2)] + ([m2.group(1)] if m2 else [])
        if not any((_幹(w) in 身 for w in 詞們)):
            return f'問句「{m.group(0)}」題身和樹表都沒有（問的格表上沒有）'
        if m2 and _幹(m2.group(1)) in 身 and (_幹(m.group(2)) not in 身):
            本文 = ' '.join(句們[:-1])
            分 = {w.lower() for w in re.findall('(?i)\\b([a-z]+) ' + re.escape(m2.group(1)[:max(3, len(_幹(m2.group(1))))]), 本文)}
            if len(分 - 略 - Q._虛 - {'each', 'every'}) >= 2:
                return f'問句「{m.group(0)} {m2.group(1)}」的 {m.group(2)} 題身沒有（題身只有別的子類）'
    return ''

def 問事件沒出現(q) -> str:
    import 每句出事實 as M
    import 吸附 as A
    import 概念詞 as K
    from 英文讀解_實現性 import _語形
    句們 = M._句們(q)
    if len(句們) < 2:
        return ''
    問, 身 = (句們[-1], ' '.join(句們[:-1]))
    m = re.search("(?i)\\bhow (?:many|much)\\b[^?]*?\\b(?:did|does|do)\\s+(?:(?:the|a|an|his|her|their|its|each|every)\\s+)?((?:[A-Za-z'.]+\\s+){1,3})", 問)
    if not m:
        return ''
    後 = re.findall('[A-Za-z]+', 問[m.start(1):])
    動原 = _語形()[0]
    動 = next((w for w in 後[1:4] if w.islower() and w in 動原), None)
    if not 動:
        return ''
    典 = A._詞典()
    問概 = {n for n in 典.get((動,), []) if n.startswith('吸附·')}
    if not 問概 or '吸附·持有' in 問概:
        return ''
    形們 = {w.lower() for w in K.詞形(動)} | {動}
    身詞 = [w.lower() for w in re.findall('[A-Za-z]+', 身)]
    if any((w in 形們 for w in 身詞)):
        return ''
    身概 = {n for i in range(len(身詞)) for k in (1, 2) for n in 典.get(tuple(身詞[i:i + k]), []) if len(身詞[i:i + k]) == k}
    if 問概 & 身概:
        return ''
    return f'問句問事件「{動}」，題身沒有同一事件（同詞根或 吸附 同類）'
_出類 = ('吸附·失', '吸附·賣', '吸附·被動移出')

def 被動方向沒對上(q, 表) -> str:
    import 每句出事實 as M
    import 吸附 as A
    句們 = M._句們(q)
    if len(句們) < 2 or not re.search('(?i)\\b(?:left|remaining|remains?|remained|still)\\b', 句們[-1]):
        return ''
    from 英文讀解_實現性 import _語形
    典, 動原 = (A._詞典(), _語形()[0])
    for s in 句們[:-1]:
        for m in re.finditer('(?i)\\b(\\d[\\d,]*(?:\\.\\d+)?)\\s+(?:[a-z-]+\\s+){0,2}?(?:is|are|was|were|have been|has been|had been|got|get)\\s+(?:then\\s+|also\\s+|later\\s+)?([a-z]+)(?:\\s+(away|out|off|up))?\\b', s):
            分, 副 = (m.group(2).lower(), (m.group(3) or '').lower())
            if 分 in ('left', 'remaining') or re.match('\\s*by\\b', s[m.end():]) or re.search('(?i)\\bby\\b', s[m.end():].split(',')[0]):
                continue
            類 = set(典.get((分, 副), ()) if 副 else ()) | set(典.get((分,), ()))
            類 = {n for n in 類 if n.startswith('吸附·')} - {'吸附·持有'}
            if not 類 and (not (分.endswith('ed') and {分[:-2], 分[:-1], 分[:-3], 分[:-3] + 'y'} & 動原)):
                continue
            if not (類 & set(_出類) or 副 in ('away', 'out', 'off')):
                return f"無施事被動「{m.group(0)}」吸附 查不到移出方向（{'、'.join(sorted(類))}），問剩下不收"
            數 = m.group(1).replace(',', '')
            for v in re.findall(f'(?m)^量 (\\w+) = {re.escape(數)}\\s*$', str(表)):
                if re.search(f'(?m)^t\\d+ (?:移動|移轉)\\(外 -> [^,]+, [^,]+, {v}\\)', str(表)):
                    return f'無施事被動「{m.group(0)}」是移出，樹表寫成從外進來'
    return ''

def 移轉句沒進表(q, 表) -> str:
    import 每句出事實 as M
    import 問句讀法 as Q
    import 世界事實 as _W
    詞 = Q.載().get('移轉句') or {}
    給 = 詞.get('給動詞') or []
    句們 = M._句們(q)
    if len(句們) < 2 or not 給:
        return ''
    問 = 句們[-1].lower()
    if any((re.search(f'\\b{re.escape(w)}\\b', 問) for w in 詞.get('起問詞') or [])):
        return ''
    收 = '(?:[A-Z][a-z]+|him|her|them|me|us|(?:his|her|their|my|our|a|an|the)\\s+[a-z]+)'
    動 = re.compile('\\b(?:' + '|'.join(map(re.escape, 給)) + ')\\b')
    倍詞 = set(詞.get('倍改量詞') or [])
    數詞 = set(詞.get('數詞') or [])
    指回 = set(詞.get('指回改量') or [])
    K = 沒數 = 有數 = 0
    for s in 句們[:-1]:
        if any((re.search(f'(?i)\\b{re.escape(w)}\\b', s) for w in 詞.get('不實現詞') or [])):
            continue
        K前 = K
        for m in 動.finditer(s):
            前 = s[:m.start()].split()
            if 前 and 前[-1].lower() in ('to', 'was', 'were', 'is', 'are', 'be', 'been', 'being'):
                continue
            後 = s[m.end():]
            尾 = re.split('[.,;]|\\band\\b|\\bthen\\b', 後, maxsplit=1)[0]
            if re.match(f'\\s+{收}\\s+(?!to\\b)\\S', 後) or re.search(f'\\b(?:back\\s+)?to\\s+{收}', 尾):
                數們 = re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?', s.replace(',', ''))
                if 數們 and all((re.search(f'(?<![\\w.]){re.escape(n)}(?![\\d])', str(表)) for n in 數們)):
                    continue
                K += 1
        得 = 詞.get('得整帳動詞') or []
        if 得 and re.search('\\b(?:' + '|'.join(map(re.escape, 得)) + ')\\s+all\\s+(?:of\\s+)?(?:his|her|their)\\s+[a-z]+', s):
            K += 1
            continue
        字 = [w.lower() for w in re.findall('[A-Za-z]+', s)]
        改 = any((w in 倍詞 for w in 字)) or any(((M._方向().get(w) or 動.fullmatch(w)) and (not (i and 字[i - 1] == 'to')) for i, w in enumerate(字)))
        有數字 = re.search('\\d', s) or any((w in 數詞 for w in 字))
        if K == K前 and (not 有數字) and (not re.match('(?i)\\s*(?:how|what)\\b', s)) and (not _W.全買句文(s, 句們)):
            if any((w in 倍詞 for w in 字)) or (any((w in 指回 for w in 字)) and any((M._方向().get(w) for w in 字 if not 動.search(w) and (not w.endswith('ing'))))):
                K += 1
                沒數 += 1
        elif K == K前 and 改 and 有數字:
            有數 += 1
    if 沒數:
        K += 有數
    if not K:
        return ''
    E = len({x for x in re.findall('(?m)^t([1-9]\\d*)\\b', str(表))})
    return f'題身有 {K} 筆移轉／改量事件，表上 t1 以後的事件時點只有 {E} 個（有事件句沒讀進表）' if E < K else ''

def 問處帳沒事件(q, 表) -> str:
    字 = str(表)
    m = re.search('(?m)^問 ([^.\\s]+)\\.(物\\d+)', 字)
    if not m:
        return ''
    實, 物 = (m.group(1), m.group(2))
    名 = re.search(f'(?m)^名 {re.escape(實)} = (.*?)\\s*;\\s*(.*)$', 字)
    import 每句出事實 as M
    句們 = M._句們(q)
    處 = re.search('\\b(?:in|on|at|inside) (?:the|a|an|that|this) ([a-z]+)', 句們[-1]) if 句們 else None
    if 名 and 處 and 名.group(1).split()[0][:1].isupper() and (名.group(1).split()[0].lower() not in 句們[-1].lower()):
        return f'問句問 {處.group(1)} 裡的量，表卻問 {名.group(1)} 的帳（問的地方沒對上）'
    if not 名 or not {'物', '位置'} & set(名.group(2).split()):
        return ''
    if not 句們 or not re.search('(?i)\\b(?:left|now|remain|remains|remaining)\\b', 句們[-1]):
        return ''
    事件們 = re.findall('(?m)^t[1-9]\\d* (?:移轉|移動|取分)\\((.*)\\)', 字)
    if any((re.search(f'(?<![\\w]){re.escape(實)}(?![\\w])', e) for e in 事件們)):
        return ''
    if any((re.search(f'(?<![\\w]){物}(?!\\d)', e) for e in 事件們)):
        return f'問 {實}（物／位置圈）剩下的量，那帳沒有任何事件，同一物的事件卻記在別處（來源沒接到所問的地方）'
    return ''

def 範圍() -> str:
    v = os.environ.get('指揮前置_樹讀者', '全部')
    return v if v in ('族', '全部') else '0'

def 讀(原題: str, 主沒用=(), 範=None):
    末擋.clear()
    範 = 範 or 範圍()
    if 範 == '0':
        return None
    try:
        import 三線_造表線 as Z
        if not Z.開():
            return None
        z = Z.造表(原題, [])
    except Exception:
        return None
    if not isinstance(z, dict) or z.get('值') is None or (not z.get('表')):
        return None
    族 = z.get('族') or {}
    if 範 == '族' and (not 族.get('存量移轉現在')):
        末擋.append('不是存量＋移轉＋現在態這一族')
        return None
    import 指揮前置 as 指
    表 = 轉表(z['表'], 原題)
    r = 指._模擬(表)
    樹值 = 指._值(z['值'])
    值 = 指._值(r.get('值')) if r.get('判') == '答' and (not r.get('多值')) else None
    if 值 is None or 值 != 樹值:
        末擋.append(f"轉表後算得 {(r.get('值') if r.get('判') == '答' else r.get('判'))}、樹算得 {z['值']}（轉表核對沒過）")
        return None
    from 三線_造表線 import 簽名 as _簽
    正 = 指.題面正規化(原題)
    擋 = 獨答驗(原題, z, 主沒用, _簽(z.get('走過'))) or _事件數沒用(z) or 問詞沒對上(正, 表) or 問事件沒出現(正) or 被動方向沒對上(正, 表) or 移轉句沒進表(正, 表) or 問處帳沒事件(正, 表)
    if 擋:
        末擋.append(擋)
        return None
    return {'判': '答', '答': 值, '因': '', '表': 表, '類': '答', '來源': f'樹讀者（{範}）'}
末擋: list = []
