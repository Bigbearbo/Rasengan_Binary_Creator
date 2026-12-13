# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
螺旋宣告 = [{'名': '問差守門', '檔': '分層\\問差單位守門.py', '階': 1, '吃': ['比較'], '禁': [], '寫': ['拒（查錯：問差答成合計）'], '來源洞': ['變形-獵1202-069', '變形-獵1202-044', '變形-獵1202c-036', '變形-獵1202c-066', '變形-獵1202c-201'], '前綴': '守門·問差', '開關': '--不要A1問差守門', '守': ['問句問比較差 → 答案式頂層要是減，合計式／看不出減 → 拒（讀錯）'], '入口': '量_正版卡全部 跑()（所有欄）／問差單位守門.守結果', '註': 'A1 第十六任；外層守門，不動各塊本體'}, {'名': '問單位守門', '檔': '分層\\問差單位守門.py', '階': 1, '吃': ['換算'], '禁': [], '寫': ['拒（查錯：單位沒換回）'], '來源洞': ['變形-獵1202c-023', '變形-獵1202c-140', '變形-獵1202c-170'], '前綴': '守門·問單位', '開關': '--不要A1問單位守門', '守': ['問句問 U、卡上 have(X, U, k) 換算行、事實是 X → 答案式沒有 U 也沒有 k → 拒（讀錯）'], '入口': '量_正版卡全部 跑()（所有欄）／問差單位守門.守結果', '註': 'A1 第十六任；外層守門，不動各塊本體'}, {'名': '上限守門', '檔': '分層\\問差單位守門.py', '階': 1, '吃': ['速率', '擁有'], '禁': [], '寫': ['拒（查錯：上限當實際量）'], '來源洞': ['變形-a1十六上c'], '前綴': '守門·上限', '開關': '--不要A1上限守門', '守': ['事實行 up to／at most／no more than 修飾的量被式用到、問句不問上限／需要 → 拒（讀錯）'], '入口': '量_正版卡全部 跑()（所有欄）／問差單位守門.守結果', '註': 'A1 第十六任（追加，A2 二一 發現）'}]
開差 = '--不要A1問差守門' not in _sys.argv
開單位 = '--不要A1問單位守門' not in _sys.argv
單位複數開 = '--不要A1十八單位複數' not in _sys.argv
開上限 = '--不要A1上限守門' not in _sys.argv
換算已乘進事實 = '--不要守bug修問單位事實' not in _sys.argv
_比 = '(?:more|fewer|less|greater|longer|shorter|older|younger|bigger|larger|smaller|heavier|lighter|taller|farther|further|higher|lower|faster|slower|cheaper|expensive)'
_差句 = re.compile('\\bhow (?:many|much)\\b[^?]*?\\b' + _比 + '\\b[^?]*?\\b(?:than|compared (?:to|with))\\b|\\bdifference\\b|\\b(?:years?|days?|hours?|minutes?|months?|weeks?)\\s+between\\b', re.I)

def _問句(lines):
    for l in lines:
        s = str(l).strip()
        if s.startswith('ask(') and '"' in s:
            return s.split('"', 1)[1].rsplit('"', 1)[0]
    return ''

def _前綴頂(s):
    t = s.split()
    if not t or not any((w in ('加', '減', '乘', '除', '負號') for w in t)):
        return None
    if any((not (w in ('加', '減', '乘', '除', '負號') or re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', w)) for w in t)):
        return None
    i = 0
    while i < len(t) and t[i] == '負號':
        i += 1
    return t[i] if i < len(t) else None

def _頂是減(式):
    if isinstance(式, dict) and '扣' in 式:
        return bool(式.get('扣')) and len(式.get('整體') or []) <= 1
    s = str(式 or '')
    頂 = _前綴頂(s)
    if 頂 is not None:
        return 頂 == '減'
    if '合計' in s:
        return False
    最後 = s.split('：')[-1].split('＋')[-1].strip()
    if 最後.startswith('add('):
        return False
    return bool(re.search('\\bsub\\(|減|扣|−|差', s))

def 查差(lines, r):
    問 = re.split(',?\\s+\\b(?:if|given|when|assuming|knowing)\\b', _問句(lines), maxsplit=1, flags=re.I)[0]
    if not 問 or not _差句.search(問):
        return None
    式 = r.get('式')
    if _前綴頂(str(式 or '')) is not None:
        return None
    if isinstance(式, dict) and '扣' in 式 and (len(式.get('整體') or []) >= 2) and re.search('\\b(?:total|combined|altogether|and)\\b[^?]*\\bthan\\b', 問, re.I):
        return None
    if _頂是減(式):
        return None
    return f"問差守門：問句問比較差（{_差句.search(問).group(0)[:40]}），答案的式不是相減（{str(r.get('式'))[:60]}）［讀錯：問差答成合計］"

def 查單位(lines, r):
    問 = _問句(lines)
    if not 問:
        return None
    問字 = set(Z._詞(問)) if hasattr(Z, '_詞') else {Z.單數(w) for w in re.findall('[a-z]+', 問.lower())}
    式 = str(r.get('式') or '').lower()
    if not 式.strip() or 式.strip() == 'none' or '展開' in r:
        return None
    行們 = Z.讀行(list(lines))
    for i, t, raw in 行們:
        if t.名 != 'have' or len(t) < 3 or any((isinstance(a, EQ.呼) for a in t[:3])):
            continue
        if '#常識' not in raw.replace(' ', ''):
            continue
        X, U, k = (str(a).strip().lower() for a in t[:3])
        if not re.fullmatch('[a-z]+', X) or not re.fullmatch('[a-z]+', U) or (not re.fullmatch('\\d+(?:\\.\\d+)?', k)):
            continue
        X1, U1 = (Z.單數(X), Z.單數(U))
        if 單位複數開 and U1 not in 問字:
            問原 = set(re.findall('[a-z]+', 問.lower()))
            if {U1, U1 + 's', U1 + 'es', U, U + 's'} & 問原:
                問字 = 問字 | {U1}
        if U1 not in 問字 or X1 in 問字 or X1 == U1 or (float(k) <= 1):
            continue
        事 = False
        for j, t2, raw2 in 行們:
            if j == i or t2.名 in ('ask', '參考算法'):
                continue
            if X1 in {Z.單數(w) for w in re.findall('[a-z]+', raw2.lower())}:
                事 = True
                break
        if not 事:
            continue
        有k = re.compile('(?<![\\d.])' + re.escape(k) + '(?![\\d.])')

        def _去乘k(t):
            if not 換算已乘進事實:
                return t
            kk = re.escape(k)
            t = re.sub('mul\\(\\s*' + kk + '\\s*,\\s*', 'mul(', t)
            return re.sub(',\\s*' + kk + '\\s*\\)', ')', t) if re.search('mul\\([^()]*,\\s*' + kk + '\\s*\\)', t) else t
        k也是事實 = any((有k.search(_去乘k(raw2.split('"')[0])) for j, t2, raw2 in 行們 if j != i and t2.名 not in ('ask', '參考算法')))
        if re.search('\\b' + re.escape(U1), 式) or (有k.search(式) and (not k也是事實)):
            continue
        return f'問單位守門：問句問 {U}，卡上 1 {X}＝{k} {U}、事實是 {X}，答案的式沒換成 {U}（{式[:50]}）［讀錯：單位沒換回］'
    return None
_上限 = re.compile('\\b(?:up to|at most|no more than|a maximum of|maximum of)\\b', re.I)
_問上限 = re.compile('\\b(?:max|maximum|most|can|could|allow|allowed|need|needs|needed|limit|up to|top|capacity|able)\\b', re.I)

def 查上限(lines, r):
    問 = _問句(lines)
    if not 問 or _問上限.search(問):
        return None
    式 = str(r.get('式') or '')
    for i, t, raw in Z.讀行(list(lines)):
        if t.名 in ('ask', '參考算法') or '"' not in raw or (not _上限.search(raw.split('"', 1)[1])):
            continue
        數 = [str(a).strip() for a in t if not isinstance(a, EQ.呼) and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(a).strip())]
        名 = [str(a).strip() for a in list(t)[:2] if not isinstance(a, EQ.呼) and str(a).strip() not in ('-', '')]
        用到 = not 式.strip() or 式.strip() == 'None' or any((re.search('(?<![\\d.])' + re.escape(n) + '(?![\\d.])', 式) for n in 數)) or (名 and all((n in 式 for n in 名)))
        if 用到:
            return f'上限守門：事實「{raw.split(chr(34), 1)[1][:50]}」是上限（{_上限.search(raw).group(0)}），問句問實際量，答案用了這個上限［讀錯：上限當實際量］'
    return None

def _記(名, 值, 因):
    from 分層 import 守門只報告 as _只報
    return _只報.放(名, 值, 因)

def 守結果(lines, r):
    if not isinstance(r, dict) or r.get('status') != 'ok' or (not lines):
        return r
    from 分層 import 守門只報告 as _只報
    報 = []
    for 開, 名, f in ((開差, '問差', 查差), (開單位, '問單位', 查單位), (開上限, '上限', 查上限)):
        if not 開:
            continue
        try:
            因 = f(list(lines), r)
        except Exception:
            因 = None
        if 因 is not None:
            if not _記(名, r.get('value'), 因):
                return {'status': '拒', 'reason': 因, '被擋值': r.get('value')}
            報.append(_只報.一筆(名, r.get('value'), 因))
    return _只報.附(r, 報)
