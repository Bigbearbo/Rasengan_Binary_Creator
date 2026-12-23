# -*- coding: utf-8 -*-
import functools
import re
功能字 = {'a', 'an', 'the', 'to', 'from', 'by', 'for', 'with', 'into', 'onto', 'of', 'at', 'in', 'on', 'out', 'up', 'off', 'over', 'under', 'about', 'as', 'than', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'has', 'have', 'had', 'does', 'did', 'do'}
介系詞 = {'to', 'from', 'by', 'for', 'with', 'into', 'onto', 'at', 'in', 'on', 'out', 'up', 'off', 'over', 'under', 'about', 'as', 'than', 'between', 'among', 'toward', 'towards', 'through', 'during', 'after', 'before', 'until', 'since', 'without', 'across'}
連接詞 = {'and', 'but', 'or', 'that', 'which', 'who', 'whom', 'whose', 'because', 'when', 'while', 'if', 'then', 'so', 'although', 'though', 'where', 'whether'}
助動詞 = {'is', 'are', 'was', 'were', 'be', 'been', 'being', 'has', 'have', 'had', 'does', 'did', 'do', 'will', 'would', 'can', 'could', 'shall', 'should', 'may', 'might', 'must'}
時間尾 = {'yesterday', 'today', 'tomorrow', 'now', 'then', 'later', 'again', 'ago', 'tonight', 'earlier', 'soon', 'once', 'twice', 'daily', 'weekly', 'together', 'altogether', 'also', 'too', 'already', 'still', 'just'}
限定詞 = {'the', 'a', 'an', 'his', 'her', 'their', 'our', 'my', 'its', 'your', 'this', 'that', 'these', 'those', 'some', 'each', 'every', 'all', 'one'}
主轉賓 = {'he': 'him', 'she': 'her', 'they': 'them', 'i': 'me', 'we': 'us'}
賓轉主 = {'him': 'he', 'her': 'she', 'them': 'they', 'me': 'I', 'us': 'we'}
不規則過去 = {'lend': 'lent', 'send': 'sent', 'sell': 'sold', 'buy': 'bought', 'give': 'gave', 'take': 'took', 'pay': 'paid', 'get': 'got', 'bring': 'brought', 'teach': 'taught', 'lose': 'lost', 'keep': 'kept', 'leave': 'left', 'make': 'made', 'find': 'found', 'win': 'won', 'spend': 'spent', 'hold': 'held', 'have': 'had', 'hand': 'handed', 'eat': 'ate', 'drink': 'drank', 'break': 'broke', 'write': 'wrote', 'draw': 'drew', 'run': 'ran', 'grow': 'grew', 'throw': 'threw', 'catch': 'caught', 'build': 'built', 'cut': 'cut', 'put': 'put', 'read': 'read', 'set': 'set', 'sew': 'sewed', 'pick': 'picked', 'see': 'saw', 'do': 'did', 'go': 'went', 'come': 'came', 'say': 'said', 'tell': 'told', 'pay': 'paid', 'sell': 'sold', 'ride': 'rode'}
_雙寫 = {'stop', 'drop', 'plan', 'grab', 'ship', 'shop', 'swap'}
_詞 = re.compile("[A-Za-z]+(?:'[a-z]+)?|\\d[\\d.,]*|\\$|,|[.?!]")
_槽字母 = re.compile('[A-Z]')
最大槽字數 = 6

def 第三稱(lem):
    if lem == 'have':
        return 'has'
    if re.search('[^aeiou]y$', lem):
        return lem[:-1] + 'ies'
    return lem + ('es' if re.search('(?:s|sh|ch|x|o)$', lem) else 's')

def 過去(lem):
    if lem in 不規則過去:
        return 不規則過去[lem]
    if lem.endswith('e'):
        return lem + 'd'
    if re.search('[^aeiou]y$', lem):
        return lem[:-1] + 'ied'
    return lem + (lem[-1] if lem in _雙寫 else '') + 'ed'

def 原形(w):
    w = w.lower()
    先s = w.endswith('ses') and re.search('[aeiou]s$', w[:-2]) and (w[:-2] == 'us' or not w[:-2].endswith('us'))
    去es = [w[:-2]] if w.endswith('es') else []
    去s = [w[:-1]] if w.endswith('s') else []
    for c in ([w[:-3] + 'y'] if w.endswith('ies') else []) + (去s + 去es if 先s else 去es + 去s):
        if c and 第三稱(c) == w:
            return c
    return None

def _切(s):
    return _詞.findall(s)

def _元素(s):
    return list(_元素們(s))

@functools.lru_cache(maxsize=8192)
def _元素們(s):
    out = []
    for t in _切(s):
        if t == ',':
            out.append(('逗', ','))
        elif t in ('.', '?', '!'):
            out.append(('點', t))
        elif _槽字母.fullmatch(t) and t not in ('X', 'Y', 'Z'):
            out.append(('槽', t))
        elif t in ('X', 'Y', 'Z'):
            out.append(('動變', t))
        else:
            out.append(('字', t))
    return out

@functools.lru_cache(maxsize=8192)
def 是問句式(s):
    els = _元素(s)
    return bool(els) and els[-1] == ('點', '?')

def 是多句式(s):
    els = _元素(s)
    return any((k == '點' for k, _w in els[:-1]))

def _去尾點(els):
    return els[:-1] if els and els[-1][0] == '點' else els

def 編譯(左, 右, 放寬=None):
    放 = 放寬 or {}
    L, R = (_元素(左), _元素(右))
    錯 = []
    if not L or not R:
        return ([], ['左右都要有內容'])
    問L, 問R = (是問句式(左), 是問句式(右))
    if 問L or 問R:
        if not 放.get('問句'):
            錯.append('問句不改寫（問句規則開關沒開）')
        elif not (問L and 問R):
            錯.append('問句規則左右都要以 ? 收尾（問句只能改寫成問句）')
    if any((k == '點' for k, _w in _去尾點(L))):
        錯.append('左邊只能一句')
    多 = any((k == '點' for k, _w in _去尾點(R)))
    if 多 and (not 放.get('多句')):
        錯.append('右邊只能一句（多句開關沒開）')
    if 多 and (問L or 問R):
        錯.append('問句規則右邊只能一句')
    槽L = [x[1] for x in L if x[0] == '槽']
    槽R = [x[1] for x in R if x[0] == '槽']
    if len(set(槽L)) != len(槽L):
        錯.append('左邊同一個槽位出現兩次')
    if len(set(槽R)) != len(槽R) and (not (放.get('多句') and (not (問L or 問R)))):
        錯.append('右邊同一個槽位出現兩次')
    if set(槽R) - set(槽L):
        錯.append(f"右邊的槽位 {'、'.join(sorted(set(槽R) - set(槽L)))} 左邊沒有")
    if set(槽L) - set(槽R):
        錯.append(f"左邊的槽位 {'、'.join(sorted(set(槽L) - set(槽R)))} 右邊沒用上（會丟資訊）")
    動L = [x[1] for x in L if x[0] == '動變']
    動R = [x[1] for x in R if x[0] == '動變']
    for v in set(動L) | set(動R):
        if v != 'X' or v not in 動L or v not in 動R:
            錯.append(f'{v} 未綁定：Y／Z 要寫成具體的已會動詞（例 borrows），X 要左右兩邊都出現')
            break
    if len(動L) > 1 or (len(動R) > 1 and (not 多)):
        錯.append('動詞變數 X 只能各出現一次')
    return (sorted(set(槽L)), 錯)

def 新字們(左, 右):
    L = {x[1].lower() for x in _元素(左) if x[0] == '字'}
    return [x[1].lower() for x in _元素(右) if x[0] == '字' and x[1].lower() not in L and (x[1].lower() not in 功能字) and (not re.fullmatch('[\\d.,$]+', x[1]))]

def _動詞字面(els):
    for i, (k, w) in enumerate(els):
        if k == '字' and w.lower() not in 功能字:
            return i
    return None

def 展開(左, 右):
    return list(_展開(左, 右))

@functools.lru_cache(maxsize=8192)
def _展開(左, 右):
    out = [(左, 右)]
    L, R = (_元素(左), _元素(右))
    i, j = (_動詞字面(L), _動詞字面(R))
    if i is None or j is None:
        return out
    lL, lR = (原形(L[i][1]), 原形(R[j][1]))
    if lL and lR:

        def 換(els, k, 新):
            e = list(els)
            e[k] = (e[k][0], 新)
            return _接(e)
        out.append((換(L, i, 過去(lL)), 換(R, j, 過去(lR))))
    新 = []
    for 左2, 右2 in out:
        L2, R2 = (_元素(左2), _元素(右2))
        b = next((k for k, (t, w) in enumerate(L2) if t == '字' and w.lower() in ('is', 'are', 'was', 'were')), None)
        if b is None or any((t == '字' and w.lower() in ('is', 'are', 'was', 'were') for t, w in R2)):
            continue
        j2 = _動詞字面(R2)
        lem = 原形(R2[j2][1]) if j2 is not None else None
        for be, 過 in (('is', False), ('are', False), ('was', True), ('were', True)):
            if L2[b][1].lower() == be and (not 過):
                continue
            if 過 and (not lem):
                continue
            l3 = list(L2)
            l3[b] = ('字', be)
            r3 = list(R2)
            if 過 and 過去(lem) != R2[j2][1].lower():
                r3[j2] = ('字', 過去(lem))
            新.append((_接(l3), _接(r3)))
    seen = set(out)
    for p in 新:
        if p not in seen:
            out.append(p)
            seen.add(p)
    return out

def _接(els):
    s = ''
    for k, w in els:
        s += w if k in ('逗', '點') else (' ' if s else '') + w
    return s
_名例外 = {'i', 'the', 'a', 'an', 'he', 'she', 'they', 'it', 'we', 'you', 'his', 'her', 'their', 'its', 'my', 'our', 'your', 'this', 'that', 'these', 'those', 'each', 'every', 'all', 'one', 'how', 'what', 'if', 'then', 'after', 'before', 'on', 'in', 'at', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december', 'first', 'second', 'third', 'next', 'later', 'finally', 'afterward', 'afterwards', 'meanwhile', 'now', 'today', 'yesterday', 'tomorrow', 'also', 'so', 'during', 'when', 'while', 'last', 'there', 'here', 'some', 'another', 'both', 'most', 'many', 'of', 'for', 'with', 'from', 'into', 'out'}
代名槽 = {'she': ('she', 'her'), 'he': ('he', 'him'), 'they': ('they', 'them'), 'it': ('it',)}
代名抽槽開 = True
數字退抽開 = True

def _代名式(w):
    return 代名槽.get(w.lower())

def _錨們(toks):
    out, i = ([], 0)
    停 = 功能字 | 介系詞 | 連接詞 | 時間尾 | 助動詞 | 限定詞 | {'more', 'less', 'fewer', 'times', 'than', 'per', 'and', 'or'}
    while i < len(toks):
        t = toks[i]
        if re.fullmatch('\\d[\\d.,]*', t) or (t == '$' and i + 1 < len(toks) and re.fullmatch('\\d[\\d.,]*', toks[i + 1])):
            j = i + (2 if t == '$' else 1)
            k = 0
            while j < len(toks) and k < 3 and re.fullmatch('[A-Za-z]+', toks[j]) and (toks[j].lower() not in 停):
                j += 1
                k += 1
            out.append((i, j))
            i = j
            continue
        if re.fullmatch("[A-Z][a-z]+(?:'s)?", t) and t.lower().split("'")[0] not in _名例外 and (t.lower() not in 停):
            j = i + 1
            if t.endswith("'s") and j < len(toks) and re.fullmatch('[a-z]+', toks[j]) and (toks[j] not in 停):
                j += 1
            out.append((i, j))
            i = j
            continue
        if 代名抽槽開 and _代名式(t):
            out.append((i, i + 1))
            i += 1
            continue
        i += 1
    return out

def 抽槽(左, 右):
    錯 = []
    L = _切(左)
    錨 = _錨們(L)
    if not 錨:
        return (左, 右, ['左邊沒有數字或人名可抽成槽位（子句解釋要保留原句的數字、人名）'])
    字母 = [c for c in 'ABCDEFGHIJKLMNOPQRSTUVW']
    左出, 右式, 前, n = ([], 右, 0, 0)
    for a, b in 錨:
        片 = ' '.join(L[a:b]).replace('$ ', '$')
        代 = _代名式(L[a]) if 代名抽槽開 and b == a + 1 else None
        if 代:
            pat = re.compile("(?<![\\w'$])(?:" + '|'.join(代) + ")(?![\\w'])", re.I)
            if not pat.search(右式):
                continue
        else:
            pat = re.compile("(?<![\\w'$])" + '\\s*'.join((re.escape(w) for w in L[a:b])) + "(?![\\w'])", re.I)
            if 數字退抽開 and (not pat.search(右式)) and (b > a + 1):
                k = a + 2 if L[a] == '$' else a + 1
                p2 = re.compile("(?<![\\w'$])" + '\\s*'.join((re.escape(w) for w in L[a:k])) + "(?![\\w'.,])", re.I)
                if p2.search(右式):
                    pat, b = (p2, k)
        槽 = 字母[n]
        n += 1
        左出 += L[前:a] + [槽]
        前 = b
        if not pat.search(右式):
            錯.append(f'「{片}」右邊沒出現（不准丟資訊；右邊要原樣保留這個數字／名字）')
            continue
        右式 = pat.sub(槽, 右式)
    左出 += L[前:]
    剩數 = re.findall('\\d+(?:[.,]\\d+)*', 右式)
    if 剩數:
        錯.append(f"右邊有左邊沒有的數字 {'、'.join(剩數)}（解釋不准算數、不准加數字）")
    左式 = _接([('字', t) if t not in (',', '.', '?', '!') else ('逗' if t == ',' else '點', t) for t in 左出])
    return (左式, 右式, 錯)

def 是名詞片語(txt):
    ws = txt.split()
    if not ws or len(ws) > 最大槽字數:
        return False
    低 = [w.lower() for w in ws]
    if any((w in 連接詞 or w in 介系詞 or w in 助動詞 for w in 低)):
        return False
    if 低[0] in 介系詞 or 低[-1] in 時間尾:
        return False
    if all((w in 功能字 or w in 限定詞 for w in 低)):
        return False
    return not any((re.search('[;:!?,]', w) for w in ws))

def _槽式(名, 懶):
    tok = '[^\\s,;:.!?]+'
    return f"(?P<{名}>{tok}(?:\\s+{tok}){{0,{最大槽字數 - 1}}}{('?' if 懶 else '')})"

@functools.lru_cache(maxsize=8192)
def _正規式(左, 懶):
    els = _元素(左)
    p = []
    for k, w in els:
        if k == '點':
            continue
        if k == '逗':
            p.append('\\s*,\\s*')
            continue
        if p and (not p[-1].endswith('\\s*')):
            p.append('\\s+')
        if k == '槽':
            p.append(_槽式(w, 懶))
        elif k == '動變':
            p.append('(?P<X>[A-Za-z]+)')
        else:
            p.append("(?<![\\w'])" + re.escape(w) + "(?![\\w'])")
    return re.compile('^\\s*' + ''.join(p) + '\\s*$', re.I)
_句尾 = re.compile('([.!?]*)\\s*$')

def _配(句, 左):
    m = _句尾.search(句)
    主, 尾 = (句[:m.start()], m.group(1))
    if (尾 == '?') != 是問句式(左):
        return None
    a = _正規式(左, True).match(主)
    b = _正規式(左, False).match(主)
    if not a or not b:
        return None
    ga, gb = (a.groupdict(), b.groupdict())
    if ga != gb:
        return None
    for k, v in ga.items():
        if k != 'X' and (not 是名詞片語(v)):
            return None
    return {**ga, '_尾': 尾 or '.'}

def _主詞槽(els):
    起 = 0
    for i, (k, _w) in enumerate(els):
        if k == '逗':
            起 = i + 1
            break
    for k, w in els[起:]:
        if k == '槽':
            return w
        if k in ('字', '動變'):
            break
    return None

def _填(右, 槽值, 左):
    els = _去尾點(_元素(右))
    主L, 主R = (_主詞槽(_元素(左)), _主詞槽(els))
    out = []
    for i, (k, w) in enumerate(els):
        if k == '點':
            out.append(('點', w))
            continue
        if i > 0 and els[i - 1][0] == '點' and (k in ('字', '動變')):
            t = 槽值['X'] if k == '動變' else w
            out.append(('字', t[:1].upper() + t[1:]))
            continue
        if k == '槽':
            t = 槽值[w]
            低 = t.lower()
            首 = i == 0 or els[i - 1][0] == '點'
            if 低 in 主轉賓 and w != 主R and (w == 主L):
                t = 主轉賓[低]
            elif 低 in 賓轉主 and w == 主R and (w != 主L):
                t = 賓轉主[低]
            if 首:
                t = t[:1].upper() + t[1:]
            elif t.split()[0].lower() in 限定詞 and t[:1].isupper():
                t = t[:1].lower() + t[1:]
            out.append(('字', t))
        elif k == '動變':
            out.append(('字', 槽值['X']))
        else:
            out.append((k, w))
    if out and out[0][0] == '字':
        out[0] = ('字', out[0][1][:1].upper() + out[0][1][1:])
    return _接(out)

def _條件過(條, 前, 後):
    if not isinstance(條, dict):
        return True
    後詞 = 後.strip().split()[:1]
    if 條.get('後接'):
        ok = False
        for c in 條['後接']:
            if c == '數字' and 後詞 and re.match('[\\d$]', 後詞[0]):
                ok = True
            elif 後詞 and 後詞[0].lower() == str(c).lower():
                ok = True
        if not ok:
            return False
    if 條.get('前字不是'):
        前詞 = 前.strip().split()[-1:]
        if 前詞 and 前詞[0].lower() in {str(x).lower() for x in 條['前字不是']}:
            return False
    return True
_人稱 = {'he', 'she', 'they', 'him', 'her', 'them', 'it', 'i', 'we', 'me', 'us', 'you'}
_句界 = re.compile('(?<=[.?!])\\s+')

def _套一條(q, 規則):
    左, 右 = (規則['左句型'], 規則['右句型'])
    槽 = [x for x in _元素(左) if x[0] == '槽']
    條 = 規則.get('條件')
    if not 槽 and (not any((x[0] == '動變' for x in _元素(左)))):
        pat = re.compile("(?<![\\w'])" + '\\s+'.join((re.escape(w) for w in 左.split())) + "(?![\\w'])", re.I)

        def 換(m):
            if not _條件過(條, q[:m.start()], q[m.end():]):
                return m.group(0)
            r = 右
            return r[:1].upper() + r[1:] if m.group(0)[:1].isupper() else r
        q2 = pat.sub(換, q)
        return (q2, q2 != q)
    句們 = _句界.split(q)
    seps = _句界.findall(q)
    動 = False
    新句 = []
    for s in 句們:
        c = _配(s, 左)
        if c and (not (isinstance(條, dict) and 條.get('代名詞'))) and any((v.lower() in _人稱 for k, v in c.items() if k not in ('X', '_尾'))):
            c = None
        if c and _條件過(條, '', ''):
            新句.append(_填(右, c, 左) + (c['_尾'] if 是問句式(左) else c['_尾'].replace('?', '.')))
            動 = True
        else:
            新句.append(s)
    out = ''
    for i, s in enumerate(新句):
        out += s + (seps[i] if i < len(seps) else '')
    return (out, 動)

def 規則展開(規則們):
    out = []
    for r in 規則們:
        for 左, 右 in 展開(r['左句型'], r['右句型']):
            out.append(dict(r, 左句型=左, 右句型=右))
    return out

def 套(q, 規則們):
    用 = []
    現 = q
    已改 = set()
    for r in 規則展開(規則們):
        q2, 動 = _套一條(現, r)
        if 動 and q2 != 現:
            句舊, 句新 = (_句界.split(現), _句界.split(q2))
            if len(句舊) == len(句新):
                換位 = {i for i, (a, b) in enumerate(zip(句舊, 句新)) if a != b}
                if 換位 & 已改:
                    continue
                已改 |= 換位
            elif len(句新) > len(句舊):
                i0 = next((i for i, (a, b) in enumerate(zip(句舊, 句新)) if a != b), len(句舊))
                if i0 in 已改:
                    continue
                多 = len(句新) - len(句舊)
                已改 = {j if j < i0 else j + 多 for j in 已改} | set(range(i0, i0 + 多 + 1))
            現 = q2
            if r.get('id') not in 用:
                用.append(r.get('id'))
    return (現, 用)

def 改寫迴圈(q, 規則們, 輪=3, 解壓=True):
    用 = []
    現 = q
    for _ in range(輪):
        q2, u = 套(現, 規則們)
        for x in u:
            if x not in 用:
                用.append(x)
        if q2 == 現:
            break
        現 = q2
        if 解壓:
            try:
                import 英文讀解_子句解壓 as SJ
                if SJ.開():
                    q3, _報 = SJ.改寫(現)
                    if q3 != 現:
                        現 = q3
            except Exception:
                pass
    return (現, 用)
if __name__ == '__main__':
    import sys
    if len(sys.argv) >= 4:
        s, e = 編譯(sys.argv[1], sys.argv[2])
        print('槽位', s, '錯誤', e)
        print(改寫迴圈(sys.argv[3], [{'id': 't', '左句型': sys.argv[1], '右句型': sys.argv[2]}], 解壓=False))
