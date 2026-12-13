# -*- coding: utf-8 -*-
import re
import sys
開 = '--不要A2品項配對' not in sys.argv
_錢 = {'dollar', 'dollars', 'usd', 'cent', 'cents', 'euro', 'euros', 'pound', 'pounds'}
_率 = re.compile('have\\(\\s*名值\\s*,\\s*rate·([^·(),]+)·([^·(),]+)·([^·(),]+)·([^·(),]+)\\s*,\\s*(\\d+(?:\\.\\d+)?|\\?)\\s*,\\s*-\\s*\\)')
_價 = re.compile('have\\(\\s*名值\\s*,\\s*price·([^·(),]+?) of ([^·(),]+)·([^·(),]+)·each\\s*,\\s*(\\d+(?:\\.\\d+)?|\\?)\\s*,\\s*-\\s*\\)')

def 改(行們):
    行們 = [str(l) for l in 行們]
    if not 開:
        return (行們, [])
    事實 = [l for l in 行們 if not l.lstrip().startswith('ask(')]
    率們 = [m for l in 事實 for m in _率.finditer(l)]
    價們 = [m for l in 事實 for m in _價.finditer(l)]
    if len(率們) < 2 or not 價們:
        return (行們, [])
    價表 = {}
    for m in 價們:
        價表.setdefault(m.group(2).strip().lower(), []).append(m)
    for m in 率們:
        品 = m.group(4).strip().lower()
        單 = m.group(2).strip().lower()
        if 單 not in _錢 or len(價表.get(品, [])) != 1 or 價表[品][0].group(3).strip().lower() != 單:
            return (行們, [])
    if len({m.group(4).strip().lower() for m in 率們}) != len(率們):
        return (行們, [])
    問 = ' '.join(re.findall('"([^"]*)"', ' '.join((l for l in 行們 if l.lstrip().startswith('ask('))))).lower()
    問 = re.split('\\bhow\\b|\\bwhat\\b', 問)[-1] if re.search('\\bhow\\b|\\bwhat\\b', 問) else 問
    if any((re.search(f'\\b{re.escape(m.group(4).strip().lower())}\\b', 問) for m in 率們)):
        return (行們, [])

    def 換(l):
        l = _率.sub(lambda m: f'rate({m.group(1)}, {m.group(2)} from {m.group(4)}, {m.group(5)}, {m.group(3)})' if m.group(4).strip().lower() in 價表 else m.group(0), l)
        l = _價.sub(lambda m: f'rate({m.group(1)}, {m.group(3)} from {m.group(2)}, {m.group(4)}, {m.group(1)})' if m.group(2).strip().lower() in {r.group(4).strip().lower() for r in 率們} else m.group(0), l)
        return l
    新 = [換(l) for l in 行們]
    return (新, ['品項配對']) if 新 != 行們 else (行們, [])
