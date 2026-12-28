# -*- coding: utf-8 -*-
import re
import os
import 所求
_字數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}
_數 = '\\d+(?:\\.\\d+)?'
_擋 = re.compile('\\b(?:except|without|drops?|dropped|lowest|highest|more than|less than|fewer|each|every|twice|half|double|percent|%|if|instead|another|again|rest|remaining|left|per (?:hour|minute)|speed|km|miles?)\\b', re.I)

def _正(s):
    return re.sub('\\b(' + '|'.join(_字數) + ')\\b', lambda m: str(_字數[m.group(1).lower()]), s, flags=re.I)

def _單(w):
    w = w.lower()
    return w[:-3] + 'y' if w.endswith('ies') else w[:-2] if w.endswith(('ches', 'shes', 'xes', 'sses')) else w.rstrip('s')

def 寫(句們):
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return None
    身, 問 = (_正(' '.join(句們[:-1])), _正(句們[-1].strip()))
    全 = 身 + ' ' + 問
    if not re.search('\\b(?:average|mean)\\b', 全, re.I) or _擋.search(全) or 所求.平均是比較基準(問):
        return None
    if re.search('[$:/]\\s?\\d|\\d\\s?[:/]\\d', 全):
        return None
    if os.environ.get('平均幹_加權讓位', '1') != '0' and re.search('\\bweighted[\\s-]+(?:arithmetic[\\s-]+)?(?:average|mean)\\b', 全, re.I):
        return None
    問平均 = bool(re.search('\\b(?:average|mean)\\b', 問, re.I))
    身平均 = re.search('\\b(?:an? )?(?:average|mean)(?: [a-z]+)? of (' + _數 + ')\\b', 身, re.I)
    if 問平均 == bool(身平均):
        return None
    m份 = re.search('\\bper ([a-z]+)', 全, re.I)
    份 = _單(m份.group(1)) if m份 else 'day' if re.search('\\bdaily\\b', 全, re.I) else None
    餘身 = 身 if not 身平均 else 身[:身平均.start(1)] + ' ' + 身[身平均.end(1):]
    K, K位 = (None, None)
    for m in re.finditer('\\b(' + _數 + ')((?: [a-z\\-]+){1,3})', 餘身, re.I):
        後 = m.group(2).split()
        if 份 and float(m.group(1)) == int(float(m.group(1))) and any((_單(w) == 份 and w.lower().endswith('s') for w in 後)):
            if K is not None:
                return None
            K, K位 = (int(float(m.group(1))), m.span(1))
    if K is None:
        全數 = list(re.finditer('\\b(' + _數 + ')(?: ([a-z]+))?', 餘身, re.I))
        if len(全數) >= 3 and float(全數[0].group(1)) == len(全數) - 1 and 全數[0].group(2) and all((_單(全數[0].group(2)) != _單(x.group(2) or '') for x in 全數[1:])) and all((float(x.group(1)) != len(全數) - 1 for x in 全數[1:])):
            K, K位 = (len(全數) - 1, 全數[0].span(1))
    if K is None:
        m首 = re.match('^(' + _數 + ') [a-z]+(?: [a-z]+)? (?:have|has|had|hold|holds|contain|contains|weigh|weighs|are|were)\\b', 餘身, re.I)
        if m首 and float(m首.group(1)) == int(float(m首.group(1))):
            K, K位 = (int(float(m首.group(1))), m首.span(1))
    if re.search('\\b(?:negative|minus)\\b', 全, re.I):
        return None
    if re.search('[-−–—]\\s*\\.?\\d', 全):
        if not 問平均 or re.search('[-−–—]\\s*\\.?\\d', 問):
            return None
        if re.search('[-−–—]\\s*(?:[a-z]+|\\.)\\b', ' '.join(句們[:-1]), re.I):
            return None
        if K位 is not None and re.search('[-−–—]\\s*$', 餘身[:K位[0]]):
            return None
        token = '[-−]?' + _數
        串 = re.search('(?<![\\w.+−–—-])' + token + '(?:(?:\\s*,\\s*(?:and\\s+)?|\\s+and\\s+)' + token + ')+\\s*\\.?\\s*$', 餘身, re.I)
        if not 串 or re.search('[-−–—]|\\d', 餘身[:串.start()] if K位 is None else 餘身[:K位[0]] + 餘身[K位[1]:串.start()]):
            return None
        if K位 is not None and K位[1] > 串.start():
            return None
        餘身 = 餘身.replace('−', '-')
    值 = re.findall('-?' + _數, 餘身 if K位 is None else 餘身[:K位[0]] + ' ' + 餘身[K位[1]:])
    問數 = [x for x in re.findall(_數, 問)]
    if any((float(x) != (K if K is not None else len(值)) for x in 問數)):
        return None
    if 問數 and K is None:
        K = int(float(問數[0]))
        if len(值) != K:
            return None
    if 問平均:
        if K is not None and len(值) == 1 and (K位 is not None):
            if K < 2:
                return None
            return ('\n'.join([f'量 q1 = {值[0]} ; 總量', f'量 q2 = {K} ; 次數', '問 q1 / q2']), '平均：總量 ÷ 次數')

        def _句值數(x):
            ns = re.findall(_數, _正(x))
            if K位 is not None and str(K) in ns:
                ns.remove(str(K))
            return len(ns)
        if len(值) >= 2 and (not any((_句值數(x) >= len(值) for x in 句們[:-1]))):
            return None
        if len(值) >= 2 and (K is None or K == len(值)):
            單位 = [_單(u) for u in re.findall(_數 + ' ([a-z]+)', 餘身 if K位 is None else 餘身[:K位[0]] + ' ' + 餘身[K位[1]:], re.I)]
            if K is None and (not (份 or re.search('\\btheir average\\b', 問, re.I))) and (len(set(單位)) != 1):
                return None
            留 = 餘身 if K位 is None else 餘身[:K位[0]] + ' ' * (K位[1] - K位[0]) + 餘身[K位[1]:]
            if len((號 := re.findall('(?<![\\w.)-])(?<!\\d )([-−+]?)' + _數 + '\\b', 留))) == len(值):
                值 = ['-' + v if h in ('-', '−') else v for h, v in zip(號, 值)]
            else:
                return None
            if any((v[0] == '-' for v in 值)) and (not re.search('\\b(?:degrees?|temperatures?|balances?)\\b', 全, re.I)) or re.search('\\bbelow (?:zero|0|freezing)\\b', 全, re.I):
                return None
            行 = [f"量 q{i} = {v} ; {('可負 ' if v[0] == '-' else '')}第 {i} 個數" for i, v in enumerate(值, 1)]
            行.append(f"量 k1 = {len(值)} ; 一共幾個數（{('題目說的' if K is not None else '數出來的')}）")
            行.append('問 ( ' + ' + '.join((f'q{i}' for i in range(1, len(值) + 1))) + ' ) / k1')
            return ('\n'.join(行), '平均：幾個數的總和 ÷ 個數')
        return None
    均 = 身平均.group(1)
    if K is None or K < 2:
        return None
    if not 值:
        if not re.search('\\b(?:in all|altogether|in total|total|across all|over all|over the|during the|during those|in the|in those|across the|over those)\\b', 問, re.I):
            return None
        return ('\n'.join([f'量 q1 = {均} ; 平均', f'量 q2 = {K} ; 次數', '問 q1 * q2']), '平均：平均 × 次數＝總量')
    if len(值) == K - 1 and re.search('\\b(?:third|fourth|fifth|second|last|final|other|remaining|thursday|friday|saturday|sunday|wednesday|tuesday)\\b', 問, re.I):
        行 = [f'量 q1 = {均} ; 平均', f'量 q2 = {K} ; 次數'] + [f'量 q{i} = {v} ; 已知的第 {i - 2} 個' for i, v in enumerate(值, 3)]
        行.append('問 q1 * q2' + ''.join((f' - q{i}' for i in range(3, 3 + len(值)))))
        return ('\n'.join(行), '平均：平均 × 次數 − 已知的幾個＝剩下那個')
    return None
