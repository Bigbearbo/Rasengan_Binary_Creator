# -*- coding: utf-8 -*-
import re
import 詞形通用 as G
import 拆量 as _量
_代 = {'he', 'she', 'they', 'it', 'we', 'i', 'you'}
_副 = {'then', 'also', 'later', 'finally', 'still', 'just', 'now', 'only'}
_不切前 = {'both', 'between', 'either'}

def _數(r):
    return r['詞性'] == '數' or re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?%?', r['原字']) is not None

def _動位(R, a, b):
    return next((i for i in range(a, b) if R[i]['詞性'] in ('v', '助')), None)

def 拆(s):
    t = s.strip()
    t0 = t.rstrip('.')
    R = G.讀句(t0)
    n = len(R)
    pos, 位 = (0, [])
    for r in R:
        i = t0.find(r['原字'], pos)
        if i < 0:
            return ([s], [])
        位.append((i, i + len(r['原字'])))
        pos = i + len(r['原字'])
    首動 = _動位(R, 0, n)
    if 首動 is None or any((r['原字'].lower() in _不切前 for r in R)):
        return ([s], [])
    主詞 = t0[:位[首動][0]].strip()
    主詞 = re.sub('^(?:Then|Also|Later|Finally|So|And|But),? ', '', 主詞)
    切 = []
    k = 首動 + 1
    while k < n:
        w = R[k]['原字'].lower()
        if w in (',', ';', 'and', 'but', 'while'):
            j = k + 1
            while j < n and R[j]['原字'].lower() in {',', 'and', 'but', 'then', 'also'} | _副:
                j += 1
            if j >= n:
                break
            if R[j]['詞性'] in ('v', '助') and R[j]['形'] not in ('進行', '過去分詞') and (not R[j]['原字'].lower().endswith('ing')):
                切.append((k, j, '省主'))
                k = j + 1
                continue
            v = _動位(R, j, min(n, j + 8))
            if v is not None and v > j and (R[v]['形'] not in ('進行',)) and (not R[v]['原字'].lower().endswith('ing')) and (R[v]['原字'].lower() not in ('combined', 'total', 'left', 'each', 'together', 'altogether', 'remaining', 'included')):
                段 = R[j:v]
                有主 = any((x['詞性'] == 'n' or x['原字'].lower() in _代 or x['原字'][:1].isupper() or _數(x) for x in 段))
                無斷 = not any((x['原字'] in (',', ';') or (x['原字'].lower() in ('and', 'of') and False) for x in 段))
                介首 = 段[0]['原字'].lower() in ('in', 'on', 'at', 'for', 'to', 'from', 'with', 'by', 'after', 'before', 'during', 'which', 'that', 'who', 'when', 'because', 'so', 'if')
                含比 = any((x['原字'].lower() in ('than', 'as') for x in 段))
                if 有主 and 無斷 and (not 介首) and (not 含比):
                    切.append((k, j, '新子句'))
                    k = v + 1
                    continue
        k += 1
    if not 切:
        短, 記 = _量.拆(s)
        return (短, ['清單']) if 記 else ([s], [])
    段們, a = ([], 0)
    for c, j, 類 in 切:
        段們.append((t0[a:位[c][0]].strip().rstrip(','), None))
        a = 位[j][0]
        段們[-1] = (段們[-1][0], None)
        段們.append(('\x00' + 類, None))
    段們.append((t0[a:].strip(), None))
    句, 說, 類 = ([], [], None)
    前名 = None
    for x, _ in 段們:
        if x.startswith('\x00'):
            類 = x[1:]
            continue
        c = x
        if 類 == '省主':
            if not 主詞:
                return ([s], [])
            c = f'{主詞} {c}'
            說.append('補主詞')
        elif 類 == '新子句':
            c = c[:1].upper() + c[1:]
            說.append('新子句')
        m = re.search('(\\$?\\d[\\d,.]*)$', c)
        if m and (not m.group(1).startswith('$')) and 前名:
            c = c + ' ' + 前名
            說.append('補名詞')
        mm = re.findall('\\d[\\d,.]* ((?:[a-z\\-]+ )?[a-z\\-]+?)(?= (?:in|on|at|for|from|to|of|per|each|every)\\b|$)', c)
        if mm:
            前名 = mm[-1].split()[-1]
        句.append(c.rstrip(',') + '.')
    出 = []
    for c in 句:
        短, 記 = _量.拆(c)
        if 記:
            說.append('清單')
        出 += 短
    return (出, 說)
if __name__ == '__main__':
    import sys
    for x in sys.argv[1:]:
        print(拆(x))
