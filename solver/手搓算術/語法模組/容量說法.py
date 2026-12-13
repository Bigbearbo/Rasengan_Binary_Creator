# -*- coding: utf-8 -*-
import re

def _單(w):
    for 尾, 換 in (('ches', 'ch'), ('shes', 'sh'), ('xes', 'x'), ('ies', 'y'), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 1:
            return w[:-len(尾)] + 換
    return w
_容 = '(?P<介>into|in)\\s+(?P<容>[a-z]+(?:es|s))'
_N = '(?P<n>\\d+)'
_物 = '(?P<物>[a-z]+)'
_式們 = [re.compile('(?i)\\b' + _容 + ',?\\s+(?:that|which)\\s+(?:(?:can|could|will|would)\\s+)?(?:each\\s+)?(?:hold|holds|fit|fits|contain|contains)\\s+' + _N + '\\s+' + _物 + '(?:\\s+each)?\\b'), re.compile('(?i)\\b' + _容 + ',?\\s+(?:each\\s+)?(?:holding|containing)\\s+' + _N + '\\s+' + _物 + '(?:\\s+each)?\\b'), re.compile('(?i)\\b' + _容 + '\\s+of\\s+' + _N + '\\s+' + _物 + '(?:\\s+each)?\\b')]

def 換(s):
    for 式 in _式們:
        m = 式.search(s)
        if m:
            新 = f"{m.group('介')} {m.group('容')}, with {m.group('n')} {m.group('物')} in each {_單(m.group('容').lower())}"
            return s[:m.start()] + 新 + s[m.end():]
    return s

def 正規(句):
    新 = 換(句)
    return [新] if 新 != 句 else None
