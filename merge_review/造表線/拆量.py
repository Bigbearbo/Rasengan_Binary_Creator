# -*- coding: utf-8 -*-
import re
import 詞形通用 as G
_介 = {'in', 'on', 'at', 'from', 'to', 'for', 'during', 'with', 'by', 'into', 'over', 'after', 'before', 'of', 'per', 'every', 'each', 'a', 'an'}
_尾介 = {'in', 'on', 'at', 'from', 'to', 'for', 'during', 'with', 'by', 'into', 'over', 'after', 'before'}
_數字詞 = {'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'twice', 'half'}

def _是數(r):
    return r['詞性'] == '數' or re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?%?', r['原字']) is not None

def _組們(R, 起, 迄):
    out, k = ([], 起)
    while k < 迄:
        r = R[k]
        if not _是數(r):
            k += 1
            continue
        始 = k
        if k > 起 and R[k - 1]['原字'] == '$':
            始 = k - 1
        j = k + 1
        物 = []
        while j < 迄 and R[j]['詞性'] in ('形', 'n') and (not R[j]['原字'][:1].isupper()) and (R[j]['原字'].lower() not in _介):
            物.append(R[j]['原字'])
            j += 1
        if j + 1 < 迄 and R[j]['原字'].lower() == 'of' and (R[j + 1]['詞性'] in ('n', '形')) and 物:
            物 += ['of', R[j + 1]['原字']]
            j += 2
        尾 = []
        if j < 迄 and R[j]['原字'].lower() in _尾介:
            t = j
            tmp = []
            while t < 迄 and R[t]['原字'] not in (',', '.', ';') and (R[t]['原字'].lower() != 'and') and (not _是數(R[t])) and (R[t]['詞性'] not in ('v', '助')):
                tmp.append(R[t]['原字'])
                t += 1
            if len(tmp) >= 2 and (t >= 迄 or R[t]['原字'] in (',', '.', ';') or R[t]['原字'].lower() == 'and'):
                尾, j = (tmp, t)
        值 = ('$' if 始 < k else '') + r['原字']
        out.append((始, j, 值, ' '.join(物), ' '.join(尾)))
        k = max(j, k + 1)
    return out

def 拆(s):
    t = s.strip()
    尾點 = '.' if t.endswith('.') else ''
    t = t.rstrip('.')
    R = [r for r in G.讀句(t)]
    n = len(R)
    動位 = next((i for i, r in enumerate(R) if r['詞性'] in ('v', '助')), None)
    if 動位 is None:
        return ([s], [])
    動終 = 動位
    while 動終 + 1 < n and R[動終 + 1]['詞性'] in ('v', '助') or (動終 + 1 < n and R[動終 + 1]['原字'].lower() in ('not', 'also', 'only', 'then', 'just')):
        動終 += 1
    if any((r['詞性'] in ('v', '助') for r in R[動終 + 1:])) or any((r['原字'].lower() in ('than', 'as', 'times', 'if', 'that', 'which', 'who', 'because', 'while', 'when', 'so', 'but', 'each', 'every', 'per') for r in R)):
        return ([s], [])
    主 = ' '.join((r['原字'] for r in R[:動位]))
    動 = ' '.join((r['原字'] for r in R[動位:動終 + 1]))
    前組 = _組們(R, 0, 動位)
    後組 = _組們(R, 動終 + 1, n)
    記, 句 = ([], [])
    if len(後組) >= 2 and 主 and (not 前組):
        夾 = [x['原字'].lower() for g1, g2 in zip(後組, 後組[1:]) for x in R[g1[1]:g2[0]]]
        if any((w not in (',', 'and', 'then', 'also', 'another', 'the', 'other') for w in 夾)):
            return ([s], [])
        前綴 = ' '.join((r['原字'] for r in R[動終 + 1:後組[0][0]]))
        if 前綴 and (not re.fullmatch('(?:a total of|about|around|only|another)', 前綴.lower())):
            return ([s], [])
        殘 = ' '.join((r['原字'] for r in R[後組[-1][1]:]))
        if 殘 and (not re.fullmatch('(?:respectively|each|in total|altogether|as well|too)', 殘.lower())):
            return ([s], [])
        共尾 = 後組[-1][4] if all((not g[4] for g in 後組[:-1])) else ''
        物 = ''
        for _a, _b, 值, x, 尾 in 後組:
            錢 = 值.startswith('$') and (not x)
            物 = '' if 錢 else x or 物
            if not 物 and (not 錢):
                return ([s], [])
            尾2 = 尾 or 共尾
            記.append({'主': 主, '動': 動, '值': 值, '物': 物 or 'dollar', '尾': 尾2})
            句.append(f'{主} {動} {值}' + (f' {物}' if 物 else '') + (f' {尾2}' if 尾2 else '') + '.')
        return (句, 記)
    if len(前組) >= 2 and (not 後組):
        頭 = ' '.join((r['原字'] for r in R[:前組[0][0]]))
        夾 = [x['原字'].lower() for g1, g2 in zip(前組, 前組[1:]) for x in R[g1[1]:g2[0]]]
        if 頭 or any((w not in (',', 'and') for w in 夾)) or 前組[-1][1] != 動位:
            return ([s], [])
        謂 = ' '.join((r['原字'] for r in R[動位:]))
        物 = ''
        for _a, _b, 值, x, 尾 in 前組:
            物 = x or 物
            if not 物:
                return ([s], [])
            記.append({'主': f'{值} {物}', '動': 謂, '值': 值, '物': 物, '尾': 尾})
            句.append(f'{值[:1].upper() + 值[1:]} {物} {謂}.')
        return (句, 記)
    return ([s], [])
if __name__ == '__main__':
    import sys
    for x in sys.argv[1:]:
        print(拆(x))
