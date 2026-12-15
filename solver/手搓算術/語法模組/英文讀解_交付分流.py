# -*- coding: utf-8 -*-
import os
import re
import sys
try:
    import 引擎請求開關 as _請求
except Exception:
    _請求 = None

def _開(名):
    if '--不要' + 名 in sys.argv:
        return False
    v = _請求.取(名, '1') if _請求 else os.environ.get(名, '1')
    return str(v) != '0'

def 干擾放行開():
    return _開('交付檢查干擾放行')

def 跨族放行開():
    return _開('交付檢查跨族放行')

def 種類(x):
    if x.startswith('【未用：干擾】'):
        return '干擾擾動驗' if '擾動驗：改它答案不變' in x else '干擾其他'
    if x.startswith('【未用'):
        m = re.match('【(未用[^】]*)】', x)
        return m.group(1) if m else '未用其他'
    if x.startswith('【丟失】'):
        if '擾動驗' in x:
            return '丟失擾動驗'
        t = re.sub('^【丟失】', '', x)
        t = re.sub('[：:（(].*$', '', t)
        t = re.sub('\\d+(?:\\.\\d+)?', 'N', t)
        return '丟失:' + t[:14]
    return '其他'

def 照抄(v, 題數):
    try:
        return any((v == x for x in 題數))
    except Exception:
        return False

def 可放行(丟, v=None, 題數=None, 通報有答=None):
    if v is None or 題數 is None or 通報有答 is None:
        f = sys._getframe(1).f_locals
        if v is None:
            v = f.get('v')
        if 題數 is None:
            w = f.get('w')
            題數 = list(getattr(w, '字', {}).values()) if w is not None else []
        if 通報有答 is None:
            out = f.get('out')
            通報有答 = isinstance(out, dict) and v is not None and (out.get('通報答') == v)
    准 = {'干擾擾動驗'} | ({'丟失:跨族混讀'} if 跨族放行開() else set())
    if not (丟 and 干擾放行開() and all((種類(x) in 准 for x in 丟))):
        return False
    if not 通報有答:
        return False
    if v is not None and 照抄(v, 題數) and (sum(('數字' in x for x in 丟)) >= len(題數) - 1):
        return False
    if _開('干擾連結驗'):
        f = sys._getframe(1).f_locals
        題 = f.get('q') or ''
        if isinstance(題, str) and 有連結(丟, 題):
            return False
    return True

def _干擾數(丟):
    return [m.group(1) for x in 丟 if '不流向所求' not in x and (m := re.search('數字 (\\d+(?:\\.\\d+)?)', x))]

def 有連結(丟, 題):
    數們 = _干擾數(丟)
    句們 = re.split('(?<=[.!?])\\s+', 題.strip()) if 題 else []
    問 = 句們[-1] if 句們 and 句們[-1].endswith('?') else ''
    if 問 and _開('干擾別帳無主問') and (not re.search('\\b(?:[A-Z][a-z]+|he|she|they|his|her|their)\\b', 問[1:])):
        數們 = 數們 + [m.group(1) for x in 丟 if '不流向所求' in x and (m := re.search('數字 (\\d+(?:\\.\\d+)?)', x))]
    if not 數們 or not 題:
        return False
    身 = 題[:len(題) - len(問)] if 問 else 題
    m = re.search('(?i)\\bhow many ([a-z]+)', 問)
    所 = _單(m.group(1)) if m else 'dollar' if re.search('(?i)\\bhow much (?:money|did|does|do|will|is|was)\\b|\\bhow many dollars\\b|\\bcost\\b|\\bspend\\b|\\bearn\\b', 問) else None
    for n in 數們:
        for k in re.finditer('(?<![\\d.])\\$?' + re.escape(n) + '(?![\\d.])(?: (?:of (?:these|those|the|his|her|their|its) )?([a-z]+))?', 身):
            if re.search('(?i)\\bthe (?:remaining|rest|remainder)\\b', 身[k.end():]):
                return True
            u = 'dollar' if k.group(0).startswith('$') else _單(k.group(1)) if k.group(1) else None
            if 所 and u and (u == 所):
                return True
    return False

def _單(w):
    w = w.lower()
    if w in ('dollars', 'dollar', 'money', 'bucks'):
        return 'dollar'
    for a, b in (('ies', 'y'), ('ves', 'f'), ('ches', 'ch'), ('shes', 'sh'), ('xes', 'x'), ('ses', 's'), ('s', '')):
        if w.endswith(a) and len(w) > len(a) + 1 and (not w.endswith('ss')):
            return w[:-len(a)] + b
    return w
