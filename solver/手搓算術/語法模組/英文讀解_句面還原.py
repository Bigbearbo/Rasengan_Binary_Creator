# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import sys
from pathlib import Path
_HERE = Path(__file__).resolve().parent

def 開():
    if '--不要讀解_讀句句面還原' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('讀句句面還原')
    except Exception:
        v = None
    if v is None:
        v = os.environ.get('讀句句面還原')
    return str(v) not in ('0', 'False', 'false')
_形快 = None

def _形():
    global _形快
    if _形快 is None:
        d = json.loads((_HERE / '語形' / '語形表.json').read_text(encoding='utf-8'))
        動 = set(d.get('動詞原形', ()))
        反, 過, 分 = ({}, {}, {})
        for 形, 列 in d.get('動詞例外', {}).items():
            for x in 列:
                原 = x.get('原形')
                if not 原:
                    continue
                反.setdefault(形, 原)
                if x.get('形') in ('過去', '過去或過去分詞'):
                    過.setdefault(原, 形)
                if x.get('形') in ('過去分詞', '過去或過去分詞'):
                    分.setdefault(原, 形)
        for x in d.get('原形同過去', ()):
            過.setdefault(x, x)
            分.setdefault(x, x)
        _形快 = (動, 反, 過, 分)
    return _形快
_非動ed = {'need', 'red', 'bed', 'shed', 'seed', 'feed', 'speed', 'weed', 'hundred', 'united', 'limited', 'wed', 'fed', 'led', 'sled', 'bled', 'bred', 'naked', 'sacred', 'wicked', 'beloved', 'aged'}
_不規則現 = {'be': 'is', 'have': 'has', 'do': 'does', 'go': 'goes'}

def 析(w):
    w = w.lower()
    動, 反, 過, 分 = _形()
    if w in ('is', 'are', 'am'):
        return ('be', '現be')
    if w in ('was', 'were'):
        return ('be', '過be')
    if w == 'has':
        return ('have', '三單')
    if w == 'had':
        return ('have', '過去')
    if w in 反 and 反[w] in 動 and (w != 反[w]):
        原 = 反[w]
        if 過.get(原) == w or 分.get(原) == w:
            return (原, '過去')
        if _不規則現.get(原) == w:
            return (原, '三單')
    if w.endswith('ed') and w not in _非動ed and (len(w) > 3):
        for c in (w[:-1], w[:-2], w[:-3] + 'y' if w.endswith('ied') else None, w[:-3] if len(w) > 4 and w[-3] == w[-4] else None):
            if c and c in 動:
                return (c, '過去')
    if w.endswith('s') and len(w) > 2:
        for c in (w[:-3] + 'y' if w.endswith('ies') else None, w[:-2] if w.endswith('es') else None, w[:-1]):
            if c and c in 動:
                return (c, '三單')
    if w.endswith('ing') and len(w) > 4:
        for c in (w[:-3], w[:-3] + 'e', w[:-4] if len(w) > 5 and w[-4] == w[-5] else None):
            if c and c in 動:
                return (c, 'ing')
    if w in 動:
        return (w, '原形')
    return (None, None)

def 變(原, 形):
    動, 反, 過, 分 = _形()
    if 形 == '過去':
        if 原 in 過:
            return 過[原]
        if 原.endswith('e'):
            return 原 + 'd'
        if re.search('[^aeiou]y$', 原):
            return 原[:-1] + 'ied'
        if re.fullmatch('[^aeiou]*[aeiou][^aeiouwxy]', 原):
            return 原 + 原[-1] + 'ed'
        return 原 + 'ed'
    if 形 == '分詞':
        return 分.get(原) or 變(原, '過去')
    if 形 == '三單':
        if 原 in _不規則現:
            return _不規則現[原]
        if re.search('[^aeiou]y$', 原):
            return 原[:-1] + 'ies'
        if re.search('(?:s|x|z|ch|sh|o)$', 原):
            return 原 + 'es'
        return 原 + 's'
    if 形 == 'ing':
        return (原[:-1] if 原.endswith('e') and (not 原.endswith('ee')) else 原) + 'ing'
    return 原
_組快 = None
_補組 = [['stay', 'remain'], ['have', 'own', 'possess'], ['want', 'desire', 'wish'], ['give', 'hand', 'impart'], ['divide', 'split', 'share', 'distribute', 'dispense'], ['collect', 'gather'], ['find', 'discover'], ['buy', 'purchase'], ['eat', 'consume', 'devour'], ['get', 'obtain', 'acquire', 'receive'], ['lose', 'misplace']]

def _組們():
    global _組快
    if _組快 is None:
        組們 = []
        try:
            d = json.loads((_HERE / '知識庫' / '概念說法.json').read_text(encoding='utf-8'))
            for c in d.get('概念', ()):
                if c.get('層') != '守恆層' and c.get('概念') != '持有':
                    continue
                原們 = []
                for w in c.get('說法', {}).get('en', ()):
                    if ' ' in w or '_' in w:
                        continue
                    l = 析(w)[0] or w
                    if l not in 原們:
                        原們.append(l)
                if len(原們) > 1:
                    組們.append(原們)
        except Exception:
            pass
        _組快 = 組們 + _補組
    return _組快

def _wn(原):
    try:
        from 詞網帳 import wn
        動 = _形()[0]
        out = []
        for s in wn.synsets(原, pos='v')[:2]:
            for l in s.lemma_names():
                if '_' not in l and l != 原 and (l in 動) and (l not in out):
                    out.append(l)
        return out
    except Exception:
        return []

def 同組(原, 題文=''):
    問 = re.findall('[^.!?]*\\?', 題文 or '')
    字們 = {析(t)[0] or t for t in re.findall('[a-z]+', ' '.join(問).lower())}
    頭, 題中 = ([], [])
    for g in _組們():
        if 原 in g:
            if g[0] != 原 and g[0] not in 頭:
                頭.append(g[0])
            題中 += [x for x in g if x != 原 and x in 字們 and (x not in 題中)]
    全字 = {析(t)[0] or t for t in re.findall('[a-z]+', (題文 or '').lower())}
    import 字組
    if 原 in 字組.表()['句面還原·需求不換']['字']:
        return 題中 + [x for x in 頭 if x not in 題中]
    for x in _wn(原):
        if x in 全字 and x not in 題中:
            題中.append(x)
    return 題中 + [x for x in 頭 if x not in 題中]
_代 = {'i', 'you', 'he', 'she', 'it', 'we', 'they'}
_副動前 = {'already', 'still', 'also', 'then', 'now', 'only', 'just', 'never', 'always', 'often', 'usually', 'later', 'together', 'again'}
_限定 = {'the', 'a', 'an', 'his', 'her', 'their', 'my', 'our', 'its', 'of', 'some', 'many', 'more', 'few', 'each', 'every', 'these', 'those', 'this', 'that', 'your', 'all', 'any', 'no', 'several', 'in', 'on', 'at', 'for', 'with', 'to', 'from', 'by', 'per', 'and'}
_情態 = re.compile('\\b(?:will|would|can|could|should|must|might|may|shall|going to|has to|have to|had to|wants? to|needs? to)\\b', re.I)
_週 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
_副留 = {'only', 'nearly', 'almost', 'early', 'approximately', 'roughly', 'exactly', 'initially', 'originally', 'finally', 'previously', 'currently', 'eventually', 'lastly', 'firstly', 'recently', 'equally', 'evenly', 'separately', 'individually', 'respectively', 'jointly', 'additionally', 'partly', 'fully', 'completely', 'entirely', 'totally', 'daily', 'weekly', 'monthly', 'yearly', 'hourly', 'nightly', 'annually', 'usually', 'normally', 'typically', 'generally', 'regularly', 'family', 'july', 'italy', 'apply', 'supply', 'reply', 'rely', 'fly', 'ally', 'only', 'likely', 'early', 'friendly', 'lovely', 'silly', 'holly', 'jelly', 'belly', 'bully', 'lily', 'sally', 'molly', 'kelly', 'emily', 'polly', 'billy', 'dolly', 'wally', 'ally', 'rally', 'tally'}

def _詞們(s):
    return re.findall("[A-Za-z']+|\\$?\\d[\\d,]*(?:\\.\\d+)?|\\S", s)

def _動位(s):
    out = []
    prev = pprev = None
    for m in re.finditer("[A-Za-z']+|\\$?\\d[\\d,.]*|\\S", s):
        w = m.group(0)
        lw = w.lower()
        原, 形 = 析(lw) if re.fullmatch('[A-Za-z]+', w) else (None, None)
        if 原 and prev is not None:
            p = prev.lower()
            pp = (pprev or '').lower()
            名主 = re.fullmatch('[a-z]+', p) and p not in _限定 and (not 析(p)[0]) and (pp in _限定 - {'and', 'of', 'in', 'on', 'at', 'for', 'with', 'to', 'from', 'by', 'per'} or pp.endswith("'s") or (pprev or '')[:1].isupper())
            並列 = p == 'and' and bool(out) and (形 in ('三單', '過去')) and bool(re.match('\\s+(?:\\$?\\d|the |a |an |his |her |their |some )', s[m.end():]))
            人名 = 並列 or (prev[:1].isupper() and (not p.endswith("'s")) and (p not in ('if', 'when', 'after', 'while', 'before', 'then', 'the', 'a', 'an', 'this', 'that', 'last', 'next', 'every', 'each', 'his', 'her', 'their', 'my', 'our', 'its', 'some', 'all', 'on', 'in', 'at', 'for', 'by', 'during')))
            主類 = p in _代 or p in _副動前 or 人名 or (p.endswith('ly') and p not in _副留) or 名主
            if 主類 and (not re.fullmatch('\\$?\\d[\\d,.]*', prev)):
                out.append((m.start(), m.end(), w, 原, 形))
        pprev, prev = (prev, w)
    return out

def _換字(s, 起, 迄, 新):
    舊 = s[起:迄]
    if 舊[:1].isupper():
        新 = 新[:1].upper() + 新[1:]
    return s[:起] + 新 + s[迄:]

def 同義候選(s, 題文=''):
    out = []
    for 起, 迄, w, 原, 形 in _動位(s):
        if 原 in ('be', 'do'):
            continue
        if 原 == 'have' and 形 == '原形':
            continue
        for 新原 in 同組(原, 題文)[:3]:
            if {原, 新原} == {'bring', 'take'} and os.environ.get('讀英文十四方向詞', '1') != '0':
                continue
            新 = 變(新原, 形 if 形 in ('過去', '三單', 'ing') else '原形')
            out.append((_換字(s, 起, 迄, 新), f'{w}→{新}'))
        if out:
            break
    return out[:3]

def 時態還原(s):
    if _情態.search(s):
        return None
    改, 註 = (s, [])
    界 = re.search('\\b(?:that|which|who)\\b', s)
    for 起, 迄, w, 原, 形 in reversed(_動位(s)):
        if 界 and 起 > 界.start():
            continue
        if 形 == '現be':
            新 = 'were' if w.lower() == 'are' else 'was'
        elif 形 == '三單':
            新 = 變(原, '過去')
        elif 形 == '原形' and 原 not in ('have', 'do', 'be'):
            前 = s[:起].rstrip().split()
            p = 前[-1].lower() if 前 else ''
            if not (p in ('they', 'we', 'i', 'you') or (p.endswith('s') and (not p.endswith('ss')) and (p not in _代))):
                continue
            新 = 變(原, '過去')
        elif 形 == '原形' and 原 == 'have':
            前 = s[:起].rstrip().split()
            if not 前 or 前[-1].lower() in ('to', 'not', 'would', 'could', 'will'):
                continue
            新 = 'had'
        else:
            continue
        改 = _換字(改, 起, 迄, 新)
        註.append(f'{w}→{新}')
    return (改, '、'.join(reversed(註))) if 註 else None
_被 = re.compile("^(?P<o>\\$?\\d[^,]*?) (?P<be>was|were|is|are) (?P<vn>[a-z]+) by (?P<a>[A-Z][a-z]+(?:'s [a-z]+)?(?: and [A-Z][a-z]+)?|[Ee]ach [a-z]+|[Tt]he [a-z]+|[Hh]is [a-z]+|[Hh]er [a-z]+|him|her|them|me|us)(?P<r>(?: [^.!]*)?)(?P<p>[.!]?)$")
_受主 = {'him': 'he', 'her': 'she', 'them': 'they', 'me': 'I', 'us': 'we'}

def 插入被動還原(s, 題文=''):
    t, 註 = (s, [])
    m = _被.match(t.strip())
    if m:
        原, _ = 析(m.group('vn'))
        if 原:
            a, r = (m.group('a'), m.group('r'))
            if ' and ' in a:
                a1, a2 = a.split(' and ', 1)
                w1 = (r.split() or [''])[0]
                if 析(w1)[1] in ('過去', '三單'):
                    a, r = (a1, ' and ' + a2 + r)
            a = _受主.get(a, a)
            if m.group('be') in ('was', 'were'):
                v = 變(原, '過去')
            else:
                末 = a.split()[-1]
                複 = a.lower() in ('they', 'we', 'i', 'you') or ' and ' in a or (末.endswith('s') and (not 末.endswith('ss')) and ("'" not in 末))
                v = 原 if 複 else 變(原, '三單')
            t = f"{a[:1].upper() + a[1:]} {v} {m.group('o')}{r}{m.group('p')}"
            註.append('被動改主動')
    if not 註:
        try:
            import 英文讀解_實現性 as _實
            t = _實.插入被動正規(s)
        except Exception:
            t = s
        if t != s:
            註.append('插入／被動（十任）')

    def _副(m):
        a = m.group(1)
        if a.lower() in _副留:
            return m.group(0)
        if not 析(m.group(2))[0]:
            return m.group(0)
        註.append(f'拿掉 {a}')
        return m.group(2)
    t2 = re.sub('\\b([a-z]{3,}ly) ([a-z]+)\\b', _副, t)
    m = re.search(',?\\s+on (' + '|'.join(_週) + ')(?=[.!]?$)', t2, re.I)
    if m and len(re.findall('\\b(?:' + '|'.join(_週) + ')\\b', 題文, re.I)) <= 1:
        t2 = t2[:m.start()] + t2[m.end():]
        註.append(f'拿掉句尾 on {m.group(1)}')
    return (t2, '、'.join(註)) if t2 != s else None

def 子句順序還原(s):
    t = s.strip()
    p = t[-1] if t[-1:] in '.!' else ''
    body = t[:-1] if p else t
    m = re.match('^(While|Whereas) ([^,]+), (.+)$', body)
    if m:
        y = m.group(3)
        return (y[:1].upper() + y[1:] + ' ' + m.group(1).lower() + ' ' + m.group(2) + p, 'While 子句移到句尾')
    m = re.match('^([A-Z][^,]*?\\d[^,]*?) (after|before|when|once) ([^,\\d]{3,60})$', body)
    if m and len(m.group(3).split()) <= 8:
        y = m.group(1)
        y = y[:1].lower() + y[1:] if not re.match("[A-Z][a-z]+\\b(?!')", y) or y.split()[0] in ('The', 'A', 'An', 'He', 'She', 'They', 'It', 'We', 'His', 'Her', 'Their') else y
        return (m.group(2).capitalize() + ' ' + m.group(3) + ', ' + y + p, f'句尾 {m.group(2)} 子句移到句首')
    return None
_切 = re.compile('(?<=[.!?])\\s+(?=[A-Z\\d$])')

def 前置(q):
    if q and os.environ.get('讀英文十四移轉守恆', '1') != '0':
        try:
            r守 = 移轉守恆(q)
        except Exception:
            r守 = None
        if r守:
            q = r守[0]
    if not 開() or not q or (not re.search('(?:^|[.!?]\\s+)(?:While|Whereas) ', q)):
        return q
    片 = _切.split(q.strip())
    for i, s in enumerate(片):
        m = re.match('(?:While|Whereas) (?:[A-Z][a-z]+|he|she|they|it|we|I|you|some(?: more)?|(?:the|his|her|their) [a-z]+|\\d+ [a-z]+) ([a-z]+)\\b[^,]*, ', s)
        if s.rstrip().endswith('?') or not m or 析(m.group(1))[1] not in ('過去', '三單', '現be', '過be'):
            continue
        r = 子句順序還原(s)
        if r:
            片[i] = r[0]
    return ' '.join(片)
_移動 = 'moved|moves|move|slid|slides|slide|tipped|tips|tip|carried|carries|carry|transferred|transfers|transfer|brought(?: over)?|brings(?: over)?|bring(?: over)?|shifted|shifts|shift|poured|pours|pour|dumped|dumps|dump|emptied|empties|empty|took|takes|take'
_定 = "(?:the|a|an|his|her|their|its|one|[A-Z][a-z]+'s)(?: own)?"
_場詞 = '(?:[a-z\\-]+ ){0,2}[a-z\\-]+'
_過去移 = re.compile('(?:ed|slid|brought(?: over)?|took)$')

def _頭(片語):
    w = 片語.lower().split()
    return w[-1] if w else ''

def _主(片語):
    m = re.match("([A-Z][a-z]+)'s\\b", 片語.strip())
    return m.group(1) if m else None

def _問場(問):
    懶 = '(?:[a-z\\-]+ ){0,2}?[a-z\\-]+'
    m = re.search('\\b(?:in|on|inside|into|onto|at) (?:the |' + "(?P<o>[A-Z][a-z]+)'s )(?P<l>" + 懶 + ')(?= now\\b| afterward\\b| after\\b| at the end\\b|\\?|,)', 問) or re.search("\\b(?:does|did|do) (?:the |(?P<o>[A-Z][a-z]+)'s )(?P<l>" + 懶 + ') (?:have|hold|contain)\\b', 問)
    if not m:
        return None
    return (m.group('l'), m.group('o'))

def 移轉投影(q):
    if os.environ.get('讀英文十三移轉投影', '1') == '0' or not q or '?' not in q:
        return None
    片 = _切.split(q.strip())
    if not 片 or not 片[-1].rstrip().endswith('?'):
        return None
    問 = 片[-1]
    場 = _問場(問)
    if not 場:
        return None
    問場, 問主 = 場
    問頭 = _頭(問場)
    註 = []

    def 同場(片語):
        if _頭(片語) != 問頭:
            return False
        o = _主(片語)
        if 問主 or o:
            return o == 問主
        修1 = _場名(片語).lower().split()[:-1]
        修2 = 問場.lower().split()[:-1]
        return not (修1 and 修2 and (修1 != 修2))
    新 = []
    for s in 片[:-1]:
        t = re.sub('\\balready ', '', s)
        if t != s:
            註.append('拿掉 already')
        if os.environ.get('讀英文十四被動移轉', '1') != '0':
            t被 = 被動移轉(t)
            if t被:
                t = t被
                註.append('被動移轉→主動')
        m = re.search('\\b(to|into|onto|on|in) (?:a|an|the) (' + _場詞 + ') (?:that|which) (holds|held|has|had|contains|contained) (\\d+ [a-z\\- ]+?)(?=[.,!]|$)', t)
        前補 = None
        if m and _頭(m.group(2)) == 問頭:
            前補 = f'The {m.group(2)} {m.group(3)} {m.group(4)}.'
            t = t[:m.start()] + f'{m.group(1)} the {m.group(2)}' + t[m.end():]
            註.append('關係子句 that held 拆成存量句')
        mt = re.match('^(?P<s>.+?) (?P<v>' + _移動 + ') (?P<n>\\d+(?: more)?(?: of (?:them|the [a-z\\-]+))?(?: [a-z\\-]+){0,3}?) (?:from|off|out of) (?P<src>' + _定 + ' ' + _場詞 + ') (?:(?:and (?:then )?(?:puts?|places?|placed|sets?|hangs?|hung|stacks?|stacked|lays?|laid|adds?|added) (?:them|it) )?(?:back )?(?:into|to|onto|in|on|inside) )(?P<dst>' + _定 + ' ' + _場詞 + ')(?P<r>[^.!]*)(?P<p>[.!]?)$', t)
        if not mt:
            me = re.match('^(?P<s>.+?) (?P<v>emptied|empties|empty|dumped|dumps|tipped|tips|poured|pours) ' + _定 + ' ' + _場詞 + ' (?:containing|holding|with|of) (?P<n>\\d+(?: [a-z\\-]+){1,3}?) (?:into|onto|on|in) (?P<dst>' + _定 + ' ' + _場詞 + ')(?P<r>[^.!]*)(?P<p>[.!]?)$', t)
            if me and 同場(me.group('dst')):
                過 = bool(_過去移.search(me.group('v')))
                t = f"{me.group('s')} {('put' if 過 else 'puts')} {me.group('n')} {('into' if ' in' in me.group(0) else 'onto')} the {_場名(me.group('dst'))}{me.group('r')}{me.group('p') or '.'}"
                註.append('倒入容器＝放進')
            elif me:
                return None
        if mt:
            過 = bool(_過去移.search(mt.group('v').split()[0]))
            src, dst = (mt.group('src'), mt.group('dst'))
            if 同場(dst) and (not 同場(src)):
                t = f"{mt.group('s')} {('put' if 過 else 'puts')} {mt.group('n')} into {_定場(dst)}{mt.group('r')}{mt.group('p') or '.'}"
                註.append('移轉投影：入方＝put into')
            elif 同場(src) and (not 同場(dst)):
                t = f"{mt.group('s')} {('took' if 過 else 'takes')} {mt.group('n')} out of {_定場(src)}{mt.group('r')}{mt.group('p') or '.'}"
                註.append('移轉投影：出方＝take out of')
            else:
                return None
        else:
            mm = re.match('^(?P<s>.+?) (?P<v>moved|moves|carried|carries|took|takes) (?P<n>\\d+ of (?:them|the [a-z\\-]+)) (?:to|into|onto) (?P<dst>' + _定 + ' ' + _場詞 + ')(?P<r>(?: and (?:then )?.*)?)(?P<p>[.!]?)$', t)
            if mm and (not 同場(mm.group('dst'))) and (sum((問頭 in x.lower() for x in 新)) >= 1):
                過 = bool(_過去移.search(mm.group('v')))
                後 = mm.group('r')
                t = f"{mm.group('s')} {('took' if 過 else 'takes')} {mm.group('n')} out of the {問場}."
                註.append('移轉投影：無來源＝問的場所')
                if 後:
                    後句 = re.sub('^ and (?:then )?', '', 後) + (mm.group('p') or '.')
                    r2 = 移轉投影(f"{mm.group('s').split()[0]} {後句} {問}")
                    if not r2:
                        return None
                    t += ' ' + _切.split(r2[0])[0]
                    註 += r2[1]
        if 前補:
            新.append(前補)
        新.append(t)
    if not any((n.startswith('移轉投影') or n == '倒入容器＝放進' for n in 註)):
        return None
    if os.environ.get('讀英文十五場存', '1') != '0':
        新 = [s for s in 新 if not ((m存 := re.match('^There (?:are|were|is|was) \\d+ [a-z\\- ]+? in (?:the|a|an) (' + _場詞 + ')\\.$', s.strip())) and _頭(m存.group(1)) != 問頭)]
    結果 = ' '.join(新)
    結果 = re.sub(', and (?:a|an|the) (' + _場詞 + ') (?:holds|held|has|had|contains|contained) \\d+ [a-z\\- ]+?(?=\\.)', lambda m: '' if _頭(m.group(1)) != 問頭 else m.group(0), 結果)
    全 = re.search('\\b(?:a|an|the) ((?:[a-z\\-]+ ){1,2}' + re.escape(問頭) + ')\\b', 結果)
    問2 = 問
    if 全 and (not 問主) and (問場 != 全.group(1)) and (len(問場.split()) < len(全.group(1).split())):
        問2 = re.sub('\\bthe ' + re.escape(問場) + '\\b', 'the ' + 全.group(1), 問)
        結果 = re.sub('\\bthe ' + re.escape(問場) + "\\b(?!')", 'the ' + 全.group(1), 結果)
    if 問主 and re.search(f'\\b{問主} (?:had|has|kept|keeps) \\d+ [a-z\\- ]+? in (?:a|an|her|his) {re.escape(問場)}\\b', 結果):
        結果 = re.sub(f"\\b{問主}'s {re.escape(問場)}\\b", f'the {問場}', 結果)
        問2 = re.sub(f"\\b{問主}'s {re.escape(問場)}\\b", f'the {問場}', 問2)
        註.append('所有格場所＝the 場所')
    問2 = re.sub('^What is the new number of ([a-z\\- ]+?) (in|on) (.+?)\\?$', 'How many \\1 are \\2 \\3 now?', 問2)
    問2 = re.sub(' after the (?:move|transfer)\\?$', ' now?', 問2)
    return (f'{結果} {問2}', 註)
_移守動 = 'moved|moves|move|transferred|transfers|transfer|shifted|shifts|shift|carried|carries|carry|poured|pours|pour|put|puts|placed|places|place|slid|slides|slide|tipped|tips|tip|dumped|dumps|dump|switched|switches|switch|relocated|relocates|relocate|took|takes|take|brought|brings|bring'
_移守被 = '(?:were|was|are|is|got|get|gets|have been|has been|had been)'

def _場(名):
    return "(?:the|a|an|his|her|their|its|[A-Z][a-z]+'s) (?P<" + 名 + '>(?:[a-z\\-]+ ){0,2}[a-z\\-]+)'
_總問RE = re.compile('\\b(?:in all|in total|total|altogether|combined|all together)\\b', re.I)

def _移守句(s):
    s = s.strip().rstrip('.!')
    s = re.sub('\\b(?:then|also|carefully|quickly|later) ', '', s)
    主 = '(?:[A-Z][a-z]+|He|She|They|We|I|The [a-z]+|Someone)'
    量 = '(?P<n>\\d+) (?P<x>(?:[a-z\\-]+ ){0,2}[a-z\\-]+)'
    from_ = '(?:from|out of|off)'
    to_ = '(?:to|into|onto|in|inside)'
    式們 = [f"^{主} (?:{_移守動}) {量} {from_} {_場('a')} {to_} {_場('b')}$", f"^{主} (?:{_移守動}) {量} {to_} {_場('b')} {from_} {_場('a')}$", f"^{主} (?:took|takes|take|removed|removes|remove) {量} (?:out of|from|off) {_場('a')} and (?:then )?(?:{_移守動}|adds?|added) (?:them|it) {to_} {_場('b')}$", f"^{量} {_移守被} (?:{_移守動}|taken) {from_} {_場('a')} {to_} {_場('b')}(?: by [A-Z][a-z]+| by (?:him|her|them))?$", f"^{量} {_移守被} (?:{_移守動}|taken) {to_} {_場('b')} {from_} {_場('a')}(?: by [A-Z][a-z]+| by (?:him|her|them))?$"]
    for 式 in 式們:
        m = re.match(式, s)
        if m:
            return (int(m.group('n')), m.group('x').split()[-1].lower(), m.group('a').split()[-1].lower(), m.group('b').split()[-1].lower())
    return None

def 移轉守恆(q):
    if not q or '?' not in q:
        return None
    片 = _切.split(q.strip())
    if len(片) < 3 or not 片[-1].rstrip().endswith('?'):
        return None
    問 = 片[-1]
    if not _總問RE.search(問) or re.search('\\b(?:more|than|left|now|after|each|per|remain\\w*)\\b|\\d', 問, re.I):
        return None
    mq = re.match('(?i)how many ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+) ', 問)
    if not mq:
        return None
    問物 = _單(mq.group(1).split()[-1].lower())
    留, 註 = ([], [])
    for s in 片[:-1]:
        mv = _移守句(s)
        if not mv:
            留.append(s)
            continue
        n, x, a, b = mv
        if a == b or _單(x) != 問物:
            return None
        他 = ' '.join((t for t in 片[:-1] if t is not s))
        for 頭 in (a, b):
            if not re.search(f'\\b{頭}s?\\b[^.]*?\\b\\d+|\\b\\d+ [a-z\\- ]*?\\b(?:in|on|inside) (?:the|a|an|his|her|their) (?:[a-z\\-]+ )?{頭}\\b', 他, re.I):
                return None
        問場們 = re.findall('\\b(?:in|on|inside) (?:the|both|his|her|their) ([a-z\\- ]+?)(?= altogether| in all| in total| combined|\\?|,)', 問)
        if 問場們 and (not all((re.search(f'\\b{頭}s?\\b', ' '.join(問場們)) for 頭 in (a, b)))):
            return None
        註.append(f'移轉守恆：{n} {x} 從 {a} 搬到 {b}，總數不變（移轉句不進總數）')
    if not 註:
        return None
    return (' '.join(留 + [問]), 註)

def _單(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'xes', 'sses')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def 被動移轉(s):
    m = re.match('^(?P<n>\\d+(?: [a-z\\-]+){1,3}?) (?P<be>were|was|are|is|got|get|gets|have been|has been|had been) (?P<v>moved|transferred|shifted|carried|taken|brought|poured|dumped|tipped|slid|relocated|put|placed)(?: (?:over|away))? (?P<r>(?:from|out of|off|to|into|onto) .+?)(?: by (?P<by>[A-Z][a-z]+|him|her|them))?(?P<p>[.!]?)$', s.strip())
    if not m:
        return None
    主 = m.group('by')
    主 = {'him': 'He', 'her': 'She', 'them': 'They'}.get(主, 主) or 'They'
    現 = m.group('be') in ('are', 'is', 'get', 'gets')
    v = {'taken': 'took', 'slid': 'slid', 'brought': 'brought', 'put': 'put'}.get(m.group('v'), m.group('v'))
    if 現:
        v = {'moved': 'moves', 'transferred': 'transfers', 'shifted': 'shifts', 'carried': 'carries', 'took': 'takes', 'brought': 'brings', 'poured': 'pours', 'dumped': 'dumps', 'tipped': 'tips', 'slid': 'slides', 'relocated': 'relocates', 'put': 'puts', 'placed': 'places'}.get(v, v)
        if 主 == 'They':
            v = {'moves': 'move', 'transfers': 'transfer', 'shifts': 'shift', 'carries': 'carry', 'takes': 'take', 'brings': 'bring', 'pours': 'pour', 'dumps': 'dump', 'tips': 'tip', 'slides': 'slide', 'relocates': 'relocate', 'puts': 'put', 'places': 'place'}.get(v, v)
    r = m.group('r')
    if not re.match('(?:from|out of|off) ', r):
        mm = re.match('(?P<to>(?:to|into|onto) .+?) (?P<fr>(?:from|out of|off) .+)$', r)
        if mm:
            r = f"{mm.group('fr')} {mm.group('to')}"
    return f"{主} {v} {m.group('n')} {r}{m.group('p') or '.'}"

def _場名(片語):
    return re.sub('^' + _定 + ' ', '', 片語)

def _定場(片語):
    return 片語 if re.match("[A-Z][a-z]+'s ", 片語) else 'the ' + _場名(片語)
_數名停 = {'more', 'less', 'fewer', 'of', 'each', 'times', 'percent', 'minutes', 'hours', 'days', 'dollars', 'cents'}

def 並列省略補名(q):
    if os.environ.get('讀英文十三並列省略', '1') == '0' or not q or '?' not in q:
        return None
    片 = _切.split(q.strip())
    if len(片) < 2 or not 片[-1].rstrip().endswith('?'):
        return None
    註 = []
    新 = []
    for s in 片[:-1]:
        m0 = re.search('\\b(\\d+) ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+s)\\b', s)
        if not m0 or m0.group(2).split()[0] in _數名停:
            新.append(s)
            continue
        名 = m0.group(2)
        if {_頭(x) for x in re.findall('\\b\\d+ ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+s)\\b', s)} - {_頭(名)}:
            新.append(s)
            continue
        前 = s[:m0.end()]
        後 = re.sub('(?<=[ ,])(\\d+)(?=,| and\\b|\\.$|$| (?:near|under|beside|by|at|in|on|to|from|behind|inside|for)\\b)', lambda m: m.group(1) + ' ' + 名, s[m0.end():])
        t = 前 + 後
        if t != s:
            註.append(f'並列省略補 {名}')
            t2 = re.sub('^(?:At|On|In|During) (?:a|an|the) [^,\\d]{3,40}, ([A-Z])', '\\1', t)
            if t2 != t:
                註.append('拿掉句首場合框')
                t = t2
        新.append(t)
    if not 註:
        return None
    問 = re.sub('\\b[Dd]id the (?:two|three|four|five|six|\\d+) (?:children|people|kids|friends|students|girls|boys|siblings)\\b', 'did they', 片[-1])
    return (' '.join(新 + [問]), 註)
_完成RX = re.compile(',?\\s+(?:once|after|when|now that|by the time)\\s+(?P<子>[^,?\\d]{1,70}?\\b(?:has|have|had|is|are|was|were)\\s+(?:all\\s+)?(?:finished|done|completed|through|[a-z]+(?:ed|en|ut|ung|ought|aught|ft|lt|nt|id|ld|ne|wn)))\\b(?P<尾>[^?\\d]{0,60})(?=\\?\\s*$)')

def 問完成時點(q):
    if os.environ.get('讀英文十五完成時點', '1') == '0' or not q or '?' not in q:
        return None
    if (截 := 問時點已敘(q)) != q:
        return (截, ['問句時點＝已敘事件→截到該句的 now'])
    片 = _切.split(q.strip())
    問 = 片[-1]
    mh = re.match('(?:Once|After|When|Now that|By the time) ([^,?\\d]{1,70}), ((?:how|what) [^?]*)\\?\\s*$', 問, re.I)
    if mh:
        問 = mh.group(2)[0].upper() + mh.group(2)[1:] + ', once ' + mh.group(1) + '?'
    m = _完成RX.search(問)
    if not m or re.search('(?i)\\b(?:before|until|not|never|yet)\\b', m.group(0)):
        return None
    新問 = 問[:m.start()] + ('' if re.search('(?i)\\bnow\\b', 問[:m.start()]) else ' now') + 問[m.end():]
    return (' '.join(片[:-1] + [新問]), f"問句完成時點→now（{m.group(0).strip(' ,')[:50]}）")

def 問時點已敘(q):
    import 規則語言
    if os.environ.get('讀英文三十六已敘時點') in ('0', 'false') or not q or '?' not in q:
        return q
    片 = _切.split(q.strip())
    m = len(片) >= 2 and re.search(f",? (?:right |just |immediately )?(?:{規則語言.編譯('時點·已敘事件')}) (?:the (?P<主>[a-z]+)|[A-Z][a-z]+|he|she|they) (?:(?:has|have|had) )?(?P<v>[a-z]+) (?P<r>[a-z][a-z ]*)\\?$", 片[-1])
    if not m:
        return q
    from 英文讀解 import _lem
    新問 = 片[-1][:m.start()] + ('' if re.search('(?i)\\bnow\\b', 片[-1][:m.start()]) else ' now') + '?'
    敘 = re.search(f"\\b(?P<v>[a-z]+) {re.escape(m['r'])}\\.$", 片[-2])
    if 敘 and _lem(敘['v']) == _lem(m['v']):
        return ' '.join(片[:-1] + [新問])
    早 = [j for j, s in enumerate(片[:-2]) if m['主'] and re.search(f"(?i)\\b{m['主']}\\b", s) and any((_lem(w) == _lem(m['v']) for w in re.findall('[a-z]+', s)))]
    return ' '.join(片[:早[0] + 1] + [新問]) if len(早) == 1 else q
_存動RE = '(?:has|have|had|holds|hold|held|contains|contain|contained|stores|stored|keeps|kept)'
_存句RE = re.compile('(?:^|(?<=, and )|(?<= and )|(?<=; ))(?:[Aa]n?|[Tt]he|[Oo]ne) (?P<場>(?:[a-z\\-]+ ){0,2}?[a-z\\-]+) ' + _存動RE + ' (?:exactly |only |just )?(?P<n>\\d+(?:,\\d{3})*) (?P<x>[a-z\\-]+)(?=[.,;]| and\\b|$)')

def 場存正規(q):
    if os.environ.get('讀英文十五場存', '1') == '0' or not q or '?' not in q:
        return None
    片 = _切.split(q.strip())
    if len(片) < 2 or not 片[-1].rstrip().endswith('?'):
        return None
    if re.search('\\b(?:If|if|Suppose|suppose)\\b', q):
        return None
    全 = ' '.join(片[:-1])
    註, 物們, 新 = ([], set(), [])
    for s in 片[:-1]:
        句 = s.strip().rstrip('.!')
        mw = re.fullmatch('There (?:is|are|was|were) ((?:(?:a|an|one) (?:[a-z\\-]+ ){0,2}?[a-z\\-]+ (?:with|of|holding|containing) \\d+(?:,\\d{3})* [a-z\\-]+(?:,? and |, )?)+)', 句)
        if mw:
            項 = re.findall('(?:a|an|one) ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+) (?:with|of|holding|containing) (\\d+(?:,\\d{3})*) ([a-z\\-]+)', mw.group(1))
            if 項 and all((re.search('\\b(?:in|into|inside|out of|from|onto|on|off|to) the (?:[a-z\\-]+ ){0,2}?' + re.escape(_頭(場)) + '\\b', 全) for 場, _, _ in 項)):
                新.extend((f'There are {n} {x} in the {場}.' for 場, n, x in 項))
                物們.update((x for _, _, x in 項))
                註.append('There is a 場 with N X→存量句')
                continue
        mr = re.search('\\b((?i:out of|from|into|to|onto|in)) (?:a|an|the) ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+),? (?:that|which) (?:already )?' + _存動RE + ' (\\d+(?:,\\d{3})*) ([a-z\\-]+)(?=[.,;]|$)', 句)
        if mr:
            新.append(f'There are {mr.group(3)} {mr.group(4)} in the {mr.group(2)}.')
            餘 = (句[:mr.start()] + f'{mr.group(1)} the {mr.group(2)}' + 句[mr.end():]).rstrip(' ,')
            if os.environ.get('讀英文十六倒裝場', '1') != '0':
                import 英文讀解_倒裝 as _倒
                餘 = _倒.片語回句尾(餘) or 餘
            新.append(餘 + '.')
            物們.add(mr.group(4))
            註.append('場 that had N X→存量句')
            continue
        段 = re.split(',? and (?=(?:[Aa]n?|[Tt]he|[Oo]ne) [a-z\\-]+(?: [a-z\\-]+){0,2} ' + _存動RE + ' \\d)', 句)
        if len(段) >= 1 and all((_存句RE.fullmatch(x.strip()) for x in 段)):
            改 = []
            for x in 段:
                m = _存句RE.fullmatch(x.strip())
                頭 = _頭(m.group('場'))
                if 頭 in ('person', 'man', 'woman', 'boy', 'girl', 'teacher', 'student', 'farmer', 'baker', 'child', 'kid') or not re.search('\\b(?:in|into|inside|out of|from|onto|on|off|to)(?: the| that| this) (?:[a-z\\-]+ ){0,2}?' + re.escape(頭) + '\\b', 全):
                    改 = None
                    break
                改.append(f"There are {m.group('n')} {m.group('x')} in the {m.group('場')}.")
                物們.add(m.group('x'))
            if 改:
                新.extend(改)
                註.append('場所存量句→There are N X in the 場')
                continue
        新.append(s)
    if not 註:
        return None
    問 = 片[-1]
    if len(物們) == 1:
        X = next(iter(物們))
        新 = [re.sub('\\b((?:moved|moves|move|carried|carries|carry|transferred|transfers|transfer|shifted|shifts|puts|put|placed|places|takes|took|adds|added) \\d+) (?=(?:from|out of|into|to|onto) )', '\\1 ' + X + ' ', s) for s in 新]
        問 = re.sub('^How many (?:are )?(in|inside|on) ', f'How many {X} are \\1 ', 問)
        問 = re.sub('^How many (does|did|do) ', f'How many {X} \\1 ', 問)
    return (' '.join(新 + [問]), 註)
_部分RX = re.compile("(?P<副>(?:Exactly|Only|Just) )?(?P<n>\\d+(?:,\\d{3})*|[A-Z][a-z]+) of (?P<主>the [a-z\\-]+(?: [a-z\\-]+)?'s?|[A-Z][a-z]+'s|(?:his|her|their|the)) (?P<t>\\d+(?:,\\d{3})*) (?P<x>[a-z\\-]+) (?P<尾>.+)")

def 部分of總(q):
    if os.environ.get('讀英文十六部分of總', '1') == '0' or not q or '?' not in q:
        return None
    片 = _切.split(q.strip())
    改, 註 = ([], None)
    for s in 片[:-1]:
        m = _部分RX.fullmatch(s.strip()) if 註 is None else None
        if m:
            try:
                import 英文拆接 as _拆
                n = int(str(_拆.數字詞(m.group('n').lower())).replace(',', '')) if not m.group('n')[0].isdigit() else int(m.group('n').replace(',', ''))
            except Exception:
                n = None
            t = int(m.group('t').replace(',', ''))
            if n is not None and 0 < n < t:
                主 = m.group('主')
                if 主.endswith("'s") or 主.endswith("s'"):
                    整 = f"{主[0].upper()}{(主[1:-2] if 主.endswith(chr(39) + 's') else 主[1:-1])} has {t} {m.group('x')}."
                elif 主 == 'the':
                    整 = f"There are {t} {m.group('x')}."
                else:
                    整 = None
                if 整:
                    改 += [整, f"{m.group('副') or ''}{n} {m.group('x')} {m.group('尾')}"]
                    註 = f"N of 主人's T X→整體句＋部分句（{t}／{n}）"
                    continue
        改.append(s)
    if not 註:
        return None
    return (' '.join(改 + [片[-1]]), 註)
_獨立所有格RX = re.compile('\\b(\\d+) of (?:hers|theirs|his|mine|yours)(?=\\s+(?:to|with|for|and|away|back)\\b|[,.]|$)')

def 關係代指(q):
    if os.environ.get('讀英文二十代指', '1') == '0' or not q or '?' not in q:
        return None
    片 = _切.split(q.strip())
    註, 新 = ([], [])
    for i, s in enumerate(片[:-1]):
        import 規則語言 as _規
        接 = _規.編譯('時序·接續')
        m = re.search(f'\\b([A-Z][a-z]+), who (?:(?:{接}) )?([a-z]+)\\b', s)
        if m and 析(m.group(2))[1] in ('過去', '三單'):
            s = s[:m.end(1)] + '. ' + m.group(1) + ' ' + re.sub(f'^(?:{接}) ', '', s[m.end(1) + len(', who '):])
            註.append(f'關係子句 who＝{m.group(1)}（then 剝掉）')
        s2 = re.sub('\\b(\\d+) of (?:her|his|their|my|your) own (?=[a-z])', '\\1 ', s)
        mo = _獨立所有格RX.search(s2)
        名們 = re.findall('\\b\\d+ ([a-z\\-]+s)\\b', ' '.join(片[:i]) + ' ' + s2[:mo.start()]) if mo else []
        if 名們:
            s2 = _獨立所有格RX.sub(lambda mm: f'{mm.group(1)} {名們[-1]}', s2)
        if s2 != s:
            註.append('所有格代名詞 of hers／of her own → 物名')
        新.append(s2)
    if not 註:
        return None
    return (' '.join(新 + [片[-1]]), '、'.join(註))

def 時刻背景(q):
    if os.environ.get('讀英文二十代指', '1') == '0' or not q or '?' not in q:
        return None
    import 英文讀解_六三 as _六三
    片 = _切.split(q.strip())
    if len(_六三._時刻式.findall(q)) != 1 or _六三._時刻式.search(片[-1]) or re.search('(?i)\\b(?:what time|when|how long)\\b', 片[-1]):
        return None
    t = re.sub('(?:^|(?<=[.!?] ))(?:At|By) (?:' + _六三._時刻式.pattern + '),? (?=[A-Z])', '', q.strip())
    return (t, '句首時刻只當背景（全題單一時刻、問句不問時刻）') if t != q.strip() else None

def 各有展開(q):
    if os.environ.get('讀英文二十代指', '1') == '0' or not q or '?' not in q:
        return None
    rx = '\\b((?:[A-Z][a-z]+, )*[A-Z][a-z]+,? and [A-Z][a-z]+) each (have|had|own|owned|has) (\\d+(?:\\.\\d+)? [a-z][a-z\\- ]*?)(?=[.,]| and\\b)'
    m = re.search(rx, q)
    if not m:
        return None
    人們 = re.split(',? and |, ', m.group(1))
    動 = {'have': 'has', 'own': 'owns'}.get(m.group(2), m.group(2))
    新 = '. '.join((f'{p} {動} {m.group(3)}' for p in 人們))
    return (q[:m.start()] + 新 + q[m.end():], f'各有展開：{m.group(1)} each {m.group(2)} → 每人一句')

def 候選(q):
    前 = []
    for f0 in (時刻背景, 各有展開, 關係代指, 部分of總, 問完成時點, 場存正規):
        try:
            x0 = f0(q)
        except Exception:
            x0 = None
        if x0:
            前.append(x0)
            q = x0[0]
    if __import__('引擎請求開關').取('讀英文_事件屬性分組') not in (False, '0', 'false'):
        from 英文讀解_事件屬性 import 事件屬性
        if (x := 事件屬性(q)):
            前.append(x)
    for f in (移轉投影, 並列省略補名):
        try:
            x = f(q)
        except Exception:
            x = None
        if x:
            前.append(x)
    本 = _候選本(q)
    return 前 + 本[:6 - len(前)] if 前 else 本

def _候選本(q):
    if not q or '?' not in q:
        return []
    片 = _切.split(q.strip())
    問們 = [i for i, x in enumerate(片) if x.rstrip().endswith('?')]
    if not 問們:
        return []
    iq = 問們[-1]
    逐句 = {}

    def _態(x):
        形們 = {形 for *_, 形 in _動位(x)}
        return ('過' if 形們 & {'過去', '過be'} else '') + ('現' if 形們 & {'三單', '現be'} else '')
    態們 = {i: _態(s) for i, s in enumerate(片[:iq])}
    for i, s in enumerate(片):
        if i >= iq or '?' in s or (not re.search('\\d', s)):
            continue
        項 = {}
        他 = [v for j, v in 態們.items() if j != i and v]
        敘過 = 他 and sum((v == '過' for v in 他)) > len(他) / 2
        for 名, f in (('插被', lambda x: 插入被動還原(x, q)), ('序', 子句順序還原), ('時', 時態還原)):
            if 名 == '時' and (not (敘過 and '現' in 態們.get(i, ''))):
                continue
            r = f(s)
            if r:
                項[名] = r
        同 = 同義候選(s, q)
        if 同:
            項['同'] = 同
        if 項:
            逐句[i] = 項
    if not 逐句:
        return []
    out = []

    def _組(選):
        新, 註 = (list(片), [])
        for i, 項 in 逐句.items():
            s = 新[i]
            for 名 in 選:
                if 名 == '同':
                    c = 同義候選(s, q)
                    if c:
                        s, n = c[0]
                        註.append(n)
                elif 名 in 項:
                    f = {'插被': lambda x: 插入被動還原(x, q), '序': 子句順序還原, '時': 時態還原}[名]
                    r = f(s)
                    if r:
                        s, n = r
                        註.append(n)
            新[i] = s
        return (' '.join(新), 註)
    for 選 in (('插被', '序', '時'), ('插被', '序', '時', '同'), ('插被', '序'), ('時',), ('同',)):
        t, 註 = _組(選)
        if t != q.strip() and t not in [x[0] for x in out]:
            out.append((t, 註))
    for i, 項 in 逐句.items():
        for s2, n in 項.get('同', [])[1:]:
            新 = list(片)
            新[i] = s2
            t = ' '.join(新)
            if t not in [x[0] for x in out]:
                out.append((t, [n]))
    return out[:6]
if __name__ == '__main__':
    for s in ['Her family remains at the beach house for 21 days.', 'She already puts in 7 cups of flour.', 'Debby happily bought 88 water bottles and 13 soda bottles when they were on sale.', '88 water bottles and 13 soda bottles were bought by Debby when they were on sale.', 'He is told by 36 of the pickers that they fill 8 drums of grapes per day.', 'If he owned 136 books initially.', 'If he happily had 136 books initially.', 'While Ted planted twice as much as Mike, in the morning, Mike planted 50 tomato seeds.', 'They only had 25 comic books after the sale.', 'Barbara desires to divide 398 Biscuits among 11 friends.', "10 pounds were weighed by Marco's strawberries.", "Marco's strawberries weigh 10 pounds.", '6 balloons were brought by Allan and Jake brought 2 balloons to the park.', 'Elsa starts the day with 40 marbles.', 'At the zoo, I see 35 elephants and 48 tigers on Monday.', "1.5 inches are grown by John's hair every month.", 'Allan brings 6 balloons and Jake brings 2 balloons to the park.', 'She consumed 7 pieces the first night.']:
        print(s)
        print('   插被', 插入被動還原(s, s), '| 序', 子句順序還原(s), '| 時', 時態還原(s), '| 同', 同義候選(s))
