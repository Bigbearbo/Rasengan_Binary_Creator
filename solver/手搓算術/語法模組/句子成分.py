# -*- coding: utf-8 -*-
import os
import re
import sys
切句模式 = {'舊': '(?<=[.?!])\\s+', '舊無問號': '(?<=[.!])\\s+', '舊無驚嘆': '(?<=[.?])\\s+', '舊單空白': '(?<=[.?!])\\s', '舊留空白': '(?<=[.!?])(\\s+)', '舊含分號': '(?<=[.?!;])\\s+', '舊前瞻大寫': '(?<=[.?!])\\s+(?=[A-Z])', '舊前瞻大寫數': '(?<=[.?!])\\s+(?=[A-Z\\d])', '舊前瞻大寫零九': '(?<=[.?!])\\s+(?=[A-Z0-9])', '舊前瞻錢數': '(?<=[.?!])\\s+(?=[A-Z$\\d])', '舊前瞻錢數引號': '(?<=[.!?])\\s+(?=[A-Z$\\d\\"\'])', '舊稱謂': '(?<!\\bMr\\.)(?<!\\bMs\\.)(?<!\\bMrs\\.)(?<!\\bDr\\.)(?<=[.!?])\\s+', '舊稱謂前瞻錢數': '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<=[.?!])\\s+(?=[A-Z$\\d])', '舊稱謂前瞻錢數括號': '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<=[.?!])\\s+(?=[A-Z$\\d(])', '舊稱謂St前瞻錢數引號': '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<!\\bSt\\.)(?<=[.!?])\\s+(?=[A-Z$\\d\\"\'])'}
_編 = {k: re.compile(v) for k, v in 切句模式.items()}

def 切句(q, 模式='舊', maxsplit=0):
    if 模式 == '句號':
        import 句號判定
        return 句號判定.切句(q)
    if 模式 in 句號可換 and 切句句號開():
        import 句號判定
        句們 = 句號判定.切句(q)
        if maxsplit and len(句們) > maxsplit:
            句們 = 句們[:maxsplit] + [' '.join(句們[maxsplit:])]
        return 句們 or [q]
    return _編[模式].split(q, maxsplit=maxsplit)
句號可換 = frozenset(('舊', '舊單空白', '舊前瞻大寫', '舊前瞻大寫數', '舊前瞻大寫零九', '舊前瞻錢數', '舊前瞻錢數引號', '舊稱謂', '舊稱謂前瞻錢數', '舊稱謂前瞻錢數括號', '舊稱謂St前瞻錢數引號'))

def 切句句號開():
    if '--不要切句句號' in sys.argv:
        return False
    if '--要切句句號' in sys.argv:
        return True
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('切句句號')
    except Exception:
        v = os.environ.get('切句句號')
    return str(v) in ('1', 'True', 'true')
代名性 = {'he': 'm', 'him': 'm', 'his': 'm', 'himself': 'm', 'she': 'f', 'her': 'f', 'hers': 'f', 'herself': 'f'}

def 代名統一開():
    if '--不要代名統一' in sys.argv:
        return False
    if '--要代名統一' in sys.argv:
        return True
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('代名統一')
    except Exception:
        v = os.environ.get('代名統一')
    return str(v) not in ('0', 'False', 'false')

def 代名鎖定(代, 前文人們, 性別, 鎖=None, 排除=(), 全文=None):
    g = 代名性.get((代 or '').lower())
    鎖 = {} if 鎖 is None else 鎖
    if g is None:
        return {'指': None, '候選': [], '依據': '不是人稱代名詞', '鎖定': False, '爭議': False}
    if 鎖.get(g) and 鎖[g] not in 排除:
        return {'指': 鎖[g], '候選': [鎖[g]], '依據': '沿用第一次出現的鎖定', '鎖定': True, '爭議': False}
    併 = {}
    if 全文 and 人名統一開():
        前文人們, 併 = 併同人([p for p in 前文人們 if p], 全文, 性別)
    候 = []
    for p in 前文人們:
        if p and p not in 候 and (p not in 排除) and (性別(p) in (g, None) or (人名統一開() and str(p).lower() in _中性名)):
            if 人名統一開() and _複數普通(p, 全文) and (not (全文 is None and str(p)[:1].isupper())):
                continue
            候.append(p)
    嚴 = [p for p in 候 if 性別(p) == g]
    if len(候) > 1 and 嚴 and (os.environ.get('讀英文二十三代名同性先', '1') not in ('0', 'false', 'False')):
        候 = 嚴
    註 = '（併：' + '、'.join((f'{p}→{q}[{why}]' for p, (q, why) in 併.items())) + '）' if 併 else ''
    if len(候) == 1:
        鎖[g] = 候[0]
        return {'指': 候[0], '候選': 候, '依據': '前文唯一' + ('同性別' if 性別(候[0]) == g else '性別相容') + '人選，第一次出現就鎖定' + 註, '鎖定': True, '爭議': False, '併': 併}
    if len(候) > 1:
        return {'指': None, '候選': 候, '依據': f'前文 {len(候)} 個相容人選，不綁', '鎖定': False, '爭議': True}
    return {'指': None, '候選': [], '依據': '前文沒有相容人選', '鎖定': False, '爭議': False}
_非人名表 = []

def _表():
    if not _非人名表:
        import json
        here = os.path.dirname(os.path.abspath(__file__))
        try:
            d = json.load(open(os.path.join(here, '知識庫', '非人名.json'), encoding='utf-8'))
        except Exception:
            d = {}
        try:
            g = json.load(open(os.path.join(here, '知識庫', '人名性別.json'), encoding='utf-8'))
        except Exception:
            g = {}
        停 = set()
        for k, v in d.items():
            if k not in ('_meta', '月份歧義') and isinstance(v, list):
                停.update(v)
        名 = set(g.get('女名', [])) | set(g.get('男名', []))
        歧 = set(d.get('月份歧義', [])) | 停 & 名
        _非人名表.append((停 - 歧, 歧, 名))
        _稱謂.update(d.get('稱謂親屬（不是名字本身）', []))
        _稱謂.update(g.get('女詞', []))
        _稱謂.update(g.get('男詞', []))
    return _非人名表[0]
_稱謂 = set()

def 人名統一開():
    if '--不要人名統一' in sys.argv:
        return False
    if '--要人名統一' in sys.argv:
        return True
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('人名統一')
    except Exception:
        v = os.environ.get('人名統一')
    return str(v) not in ('0', 'False', 'false')
_wn = []
from 查詢帳_入口 import 記帳 as _記帳

def _載詞網():
    if not _wn:
        try:
            from nltk.corpus import wordnet as wn
            wn.synsets('dog')
            _wn.append(wn)
        except Exception:
            _wn.append(None)
    return _wn[0]

@_記帳('句子成分._詞類表')
def _詞類表(k):
    wn = _載詞網()
    if wn is None:
        return []
    try:
        return sorted({s.lexname() for s in wn.synsets(k)})
    except Exception:
        return []

def _詞類(k):
    return frozenset(_詞類表(k))

@_記帳('句子成分._動詞根')
def _動詞根(w):
    wn = _載詞網()
    return wn.morphy(w, 'v') if wn is not None else None
_限定前 = re.compile('(?:\\b(?:the|a|an|his|her|their|its|my|our|your|of|in|at)\\s+)$', re.I)
_日期前 = re.compile('(?:\\b(?:in|on|of|during|last|next|this|every|until|since|by|early|late|mid|from|through|each)\\s+)$', re.I)
_句首前 = re.compile('(?:^|[.?!:;\\n]\\s*)[\\"\'(]?\\s*$')
_數前 = re.compile('\\d[\\d,.]*\\s*$')
_快 = {}

def 是人名(詞, 句=None, 位置=None):
    w0 = re.sub("(?:'s|')$", '', (詞 or '').strip())
    k = w0.lower()
    if not k or not re.fullmatch('[a-z][a-z\\-]*', k):
        return False
    鍵 = (k, 句, 位置)
    if 鍵 in _快:
        return _快[鍵]
    停, 歧, 名 = _表()
    r = _是人名(k, 句, 位置, 停, 歧, 名)
    if len(_快) > 50000:
        _快.clear()
    _快[鍵] = r
    return r

def _是人名(k, 句, 位置, 停, 歧, 名):
    if k in 停:
        return False
    出 = []
    if 句:
        出 = [m for m in re.finditer('(?<![A-Za-z])' + re.escape(k) + "(?:'s|')?(?![A-Za-z])", 句, re.I)]
        if 位置 is not None:
            近 = [m for m in 出 if m.start() <= 位置 < m.end()]
            出 = 近 + [m for m in 出 if m not in 近]
        if not 出:
            return False
    if k in 歧:
        if not 出:
            return False

        def 像名(m):
            前 = 句[:m.start()]
            return 句[m.start()].isupper() and (not (_日期前.search(前) or _數前.search(前) or re.match('\\s*\\d', 句[m.end():]) or re.search('\\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\\s*(?:,\\s*(?:and\\s+)?|and\\s+|or\\s+|to\\s+|through\\s+)$', 前, re.I)))
        if 位置 is not None and 出 and (出[0].start() <= 位置 < 出[0].end()):
            return 像名(出[0])
        if any((_日期前.search(句[:m.start()]) or re.match('\\s*\\d', 句[m.end():]) for m in 出)):
            return False
        return any((像名(m) for m in 出))
    大 = [m for m in 出 if 句[m.start()].isupper()]
    if 出:
        全小寫題 = not re.search('[A-Z]', 句)
        if not 大 and (not 全小寫題):
            return False
        if 大 and len(大) < len(出) and (not 全小寫題):
            return False
    if k in 名:
        return True
    if 句 and _複數普通(k, 句) and (not any((_單數主詞(句, m) for m in 大))) and (re.search('(?<![A-Za-z])' + re.escape(k[:-1]) + '(?![A-Za-z])', 句, re.I) or (大 and all((_句首前.search(句[:m.start()]) for m in 大)))):
        return False
    類 = _詞類(k)
    if 類 and (not any((x.startswith('noun.') for x in 類))) and (not _形容詞名(k, 句, 大, 類)):
        return False
    if 大:

        def 前限定(m):
            if "'" in m.group(0) or 句[m.end():m.end() + 1] in ("'", '’'):
                return False
            i = m.start()
            while True:
                pm = re.search('([A-Z][a-z]+)\\s+$', 句[:i])
                if not pm:
                    break
                i = pm.start()
            return bool(_限定前.search(句[:i]))
        if all((前限定(m) for m in 大)):
            return False
        句首們 = [m for m in 大 if _句首前.search(句[:m.start()])]
        if 句首們 and len(句首們) == len(大) and all((句[m.end():m.end() + 1] == ',' for m in 句首們)) and (not any((_同位.match(句, m.end()) for m in 句首們))):
            return False
        if 類 and 'noun.person' not in 類 and 類 & {'noun.location', 'noun.group'} and all((_前介(句, m)[0] and (not re.match("['’]", 句[m.end():])) for m in 大)):
            return False
        if not any((re.match("['’]s?\\b", 句[m.end():]) for m in 大)):

            def 後大(m):
                return bool(re.match('[ \\t]+[A-Z][a-z]+', 句[m.end():]))

            def 地名樣(m):
                介, 多字, i = _前介(句, m)
                return bool(介) and (多字 or 後大(m) or _旅.search(句[max(0, i - 80):i]) or _地尾.search(k))
            if (not 類 or 'noun.location' in 類 or all((後大(m) for m in 大))) and all((地名樣(m) for m in 大)):
                return False
    return True
_同位 = re.compile(',\\s+(?:(?:a|an|the)\\s+[A-Za-z][A-Za-z\\- ]{0,40}?(?:,|\\s+who\\b)|who\\b|whose\\b)')
_助動 = frozenset(('is', 'was', 'are', 'were', 'has', 'had', 'have', 'will', 'would', 'can', 'could', 'does', 'did', 'should', 'must', 'may'))

def _形容詞名(k, 句, 大, 類):
    if not 句 or not 大 or k.endswith(('ing', 'ed')) or (not (類 & {'adj.all', 'adj.pert', 'adj.ppl'} or any((x.startswith('verb.') for x in 類)))):
        return False
    for m in 大:
        後 = 句[m.end():]
        if re.match("['’]s?\\b", 後) or "'" in m.group(0) or '’' in m.group(0) or re.match(',\\s+(?:who|whose)\\b', 後):
            return True
        mw = re.match('[ \\t]+([a-z]+)\\b', 後)
        if not mw:
            continue
        w = mw.group(1)
        if w in _助動:
            return True
        try:
            原 = _動詞根(w)
        except Exception:
            原 = None
        if 原 and 原 != w:
            return True
    for m in 大:
        if re.search('\\b(?:did|does|do|will|would|can|could|should|is|was|has|had)\\s+$', 句[:m.start()]):
            return True
    return False
_旅 = re.compile('\\b(?:trips?|travel\\w*|drives?|drove|driving|driven|fl(?:y|ies|ew|ying|ights?)|mov(?:e|es|ed|ing)|go(?:es|ing)?|went|gone|journey\\w*|miles?|kilometers?|km|visit\\w*|roads?|walk\\w*|rides?|rode|bus|train|plane|vacation\\w*|lives?|lived|born|arriv\\w*|leav\\w*|left|head\\w*|return\\w*|sail\\w*|ship\\w*|stay\\w*|tour\\w*|cit(?:y|ies)|town)\\b', re.I)
_地尾 = re.compile('(?:ville|burg|burgh|town|land|polis|shire|ford|field|port|stan)$')
_介詞 = re.compile('(?:to|from|near|toward|towards|in|at|through|around|of|across|into|on)', re.I)

def _前介(句, m):
    i = m.start()
    多字 = False
    while True:
        pm = re.search('([A-Z][a-z]+)\\s+$', 句[:i])
        if not pm or _介詞.fullmatch(pm.group(1)):
            break
        i = pm.start()
        多字 = True
    介 = re.search('\\b(?:to|from|near|toward|towards|visit|visits|visited|visiting|reach|reached|reaching|across|in|at|leave|leaves|left|leaving|through|around|of)\\s+$', 句[:i], re.I)
    return (介, 多字, i)
_稱前 = ('mrs', 'mr', 'ms', 'dr', 'miss', 'prof')

def _差一(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum((x != y for x, y in zip(a, b))) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any((l[:i] + l[i + 1:] == s for i in range(len(l))))

def 名姓留前(前, 後):
    _, _, 名 = _表()
    a, b = (前.lower(), 後.lower())
    if a in 名:
        return True
    if b in 名 or a in _稱謂 or _詞類(a):
        return False
    return True

def 併同人(人們, 全文=None, 性別=None):
    人們 = list(人們)
    併 = {}
    if not 全文 or len(人們) < 2:
        return (人們, 併)
    低 = {p: p.lower() for p in 人們}

    def 出現(p):
        return list(re.finditer('(?<![A-Za-z])' + re.escape(低[p]) + "(?:'s|’s|')?(?![A-Za-z])", 全文, re.I))
    for p in 人們:
        k = 低[p]
        for t in _稱前:
            if k.startswith(t) and len(k) > len(t) + 1:
                q = next((x for x in 人們 if x != p and 低[x] == k[len(t):]), None)
                if q:
                    併[p] = (q, '稱謂＋姓')
                    break
        if p in 併:
            continue
        大 = [m for m in 出現(p) if 全文[m.start()].isupper()]
        if not 大:
            continue
        前們 = [re.search('([A-Z][a-z]+)[ \\t]+$', 全文[:m.start()]) for m in 大]
        if all(前們):
            qs = {x.group(1).lower() for x in 前們}
            q = next((x for x in 人們 if x != p and 低[x] in qs), None) if len(qs) == 1 else None
            if q and q not in 併:
                if 名姓留前(q, p):
                    併[p] = (q, '名＋姓')
                else:
                    併[q] = (p, '稱謂＋名')
    句們 = re.split('(?<=[.?!])\\s+', 全文)
    for p in 人們:
        if p in 併:
            continue
        mp = 出現(p)
        if len(mp) != 1:
            continue
        for q in 人們:
            if q == p or q in 併:
                continue
            a, b = (低[p], 低[q])
            mq = 出現(q)
            if not (min(len(a), len(b)) >= 4 and a[0] == b[0] and _差一(a, b) and mq and (mq[0].start() < mp[0].start())):
                continue
            if 性別 and {性別(p), 性別(q)} >= {'m', 'f'}:
                continue
            if any((re.search('(?<![A-Za-z])' + a + '(?![A-Za-z])', s, re.I) and re.search('(?<![A-Za-z])' + b + '(?![A-Za-z])', s, re.I) for s in 句們)):
                continue
            併[p] = (q, '錯字')
            break
    for p in list(併):
        q, why = 併[p]
        seen = {p}
        while q in 併 and q not in seen:
            seen.add(q)
            q = 併[q][0]
        併[p] = (q, why)
    return ([p for p in 人們 if p not in 併], 併)

def 不是人名(詞, 舊表, 句=None, 位置=None):
    if not 人名統一開():
        return 詞 in 舊表
    return not 是人名(詞, 句, 位置)
_中性名 = frozenset(('sam', 'robin', 'alex', 'chris', 'terry', 'kelly', 'riley', 'frankie', 'drew', 'dana', 'kim', 'sasha', 'sydney', 'ashley', 'jordan', 'taylor', 'casey', 'jamie', 'pat', 'jesse', 'morgan', 'charlie', 'lee', 'ali', 'avery', 'quinn', 'toni', 'andy', 'jean', 'billie', 'bobbie'))

def _單數主詞(句, m):
    mw = re.match('[ \\t]+([a-z]+)\\b', 句[m.end():])
    if not mw:
        return False
    w = mw.group(1)
    if w in ('is', 'was', 'has', 'does'):
        return True
    if not w.endswith('s') or w.endswith('ss'):
        return False
    try:
        原 = _動詞根(w)
    except Exception:
        原 = None
    return bool(原 and 原 != w)

def _複數普通(詞, 全文=None):
    k = re.sub("(?:'s|')$", '', str(詞).strip()).lower()
    _, _, 名 = _表()
    if not k.endswith('s') or k.endswith('ss') or k in 名 or (len(k) < 4):
        return False
    if 全文 and re.search('\\b(?:Mr|Mrs|Ms|Dr|Miss|Prof)\\.?\\s+' + re.escape(k) + '\\b', 全文, re.I):
        return False
    if 全文 and any((_單數主詞(全文, m) for m in re.finditer('(?<![A-Za-z])' + re.escape(k) + "(?![A-Za-z'’])", 全文, re.I) if 全文[m.start()].isupper())):
        return False
    單 = k[:-2] if k.endswith(('ches', 'shes', 'xes')) else k[:-1]
    return any((x.startswith('noun.') for x in _詞類(單)))

def 大寫稱謂(詞):
    _表()
    k = (詞 or '').lower()
    return bool(詞) and 詞[0].isupper() and (k in _稱謂) and (k not in ('mr', 'mrs', 'ms', 'dr', 'miss', 'sir', 'madam', 'prof', 'st'))

def 是人(詞, 句=None, 位置=None):
    if 是人名(詞, 句, 位置):
        return True
    k = re.sub("(?:'s|')$", '', (詞 or '').strip()).lower()
    停, 歧, 名 = _表()
    if not k or not re.fullmatch('[a-z]+', k):
        return False
    if 句 and (not re.search('(?<![A-Za-z])' + re.escape(k) + '(?![A-Za-z])', 句, re.I)):
        return False
    if k in ('mr', 'mrs', 'ms', 'dr', 'miss', 'sir', 'madam', 'prof', 'st'):
        return False
    if k in _稱謂:
        return True
    if k in 停:
        return False
    if 句 and 人名統一開() and all((re.match('s?\\s+of\\b', 句[m.end():]) for m in re.finditer('(?<![A-Za-z])' + re.escape(k) + '(?![A-Za-z])', 句, re.I))):
        return False
    類 = _詞類(k) or _詞類(k[:-1] if k.endswith('s') else k)
    return 'noun.person' in 類

def 人鍵們(鍵們, 全文=None, 收普通人=False):
    out = []
    if 全文 and 人名統一開():
        所 = {(a + b).lower(): a.lower() for a, b in re.findall("\\b([A-Z][a-z]+)['’]s?\\s+([a-z]+)\\b", 全文)}
        鍵們 = list(dict.fromkeys((所.get(p, p) if p else p for p in 鍵們)))
    for p in 鍵們:
        if not p or ' ' in p or "'" in p:
            continue
        if any((q != p and len(q) >= 2 and p.startswith(q) for q in 鍵們)):
            continue
        if 全文 and any((q != p and 是人名(q, 全文) and re.search('\\b' + re.escape(q) + '\\s+' + re.escape(p) + '\\b', 全文, re.I) for q in 鍵們)):
            continue
        if 全文 and (not 是人名(p, 全文)) and any((q != p and re.search('\\b' + re.escape(p) + '\\s+' + ('(?:[a-z]+\\s+)?' if 人名統一開() else '') + re.escape(q) + '\\b', 全文, re.I) for q in 鍵們)):
            continue
        if (是人 if 收普通人 else 是人名)(p, 全文):
            out.append(p)
    return out
_連數詞 = re.compile('(?:\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|half|quarter|third|thirds|fourth|fourths|fifth|fifths|first|second|double|single|triple|year|years|old|day|days|week|weeks|month|months|hour|hours|minute|minutes|mile|miles|pound|pounds|foot|feet|inch|inches|gallon|gallons|ounce|ounces|dollar|dollars|cent|cents|self|well|non|ex|re|co|pre|post|anti|semi|multi|over|under)\\b)', re.I)
_連詞RE = re.compile('(?<![A-Za-z\\-])([A-Za-z]+)-([A-Za-z]+)(?![A-Za-z\\-])')

def 連字號名詞開():
    if '--不要讀解_連字號名詞' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('連字號名詞')
    except Exception:
        v = os.environ.get('連字號名詞')
    return str(v) not in ('0', 'False', 'false')

def _連鍵(a, b):
    b = b.lower()
    b = b[:-2] if b.endswith(('ches', 'shes', 'sses', 'xes', 'uses')) else b[:-3] + 'y' if b.endswith('ies') else b[:-1] if b.endswith('s') and (not b.endswith(('ss', 'us'))) else b
    return a.lower() + '-' + b

def 連字號正規(q):
    if not q or '-' not in q or (not 連字號名詞開()):
        return (q, [])
    修們 = []

    def _併(m):
        原 = m.group(0)
        後 = f'{m.group(1)}-{m.group(2)}'
        修們.append((原, 後, '連字號後多空格'))
        return 後
    q = re.sub('(?<![A-Za-z\\-])([A-Za-z]{2,})- (?!(?:and|or|to|through)\\b)([a-z]{2,})\\b', _併, q)
    計 = {}
    for m in _連詞RE.finditer(q):
        if _連數詞.search(m.group(1)) or _連數詞.search(m.group(2)):
            continue
        計[_連鍵(m.group(1), m.group(2))] = 計.get(_連鍵(m.group(1), m.group(2)), 0) + 1
    要 = {k for k, n in 計.items() if n >= 2 or any((k == _連鍵(*後.split('-', 1)) for _, 後, _ in 修們))}
    if not 要:
        return (q, 修們)

    def _拆(m):
        if _連鍵(m.group(1), m.group(2)) not in 要:
            return m.group(0)
        後 = f'{m.group(1)} {m.group(2)}'
        修們.append((m.group(0), 後, '連字號名詞'))
        return 後
    return (_連詞RE.sub(_拆, q), 修們)
_個詞 = '(?:one|two|three|four|five|six|seven|eight|nine)'
_十幾 = '(?:ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen)'
_整十 = '(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)'
_百內 = f'(?:{_整十}(?:[- ]{_個詞})?|{_十幾}|{_個詞})'
_複合數RE = re.compile(f'\\b(?:a|an|{_百內})[- ](?:hundred|thousand)(?:(?: and)? (?:{_百內}[- ](?:hundred|thousand)|{_百內}))*\\b', re.I)

def 複合數詞開():
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('複合數詞', '1')
    except Exception:
        v = os.environ.get('複合數詞', '1')
    return str(v) not in ('0', 'False', 'false') and '--不要讀解_複合數詞' not in sys.argv

def 複合數詞正規(q):
    if not q or not 複合數詞開() or (not re.search('\\b(?:hundred|thousand)\\b', q, re.I)):
        return (q, [])
    import 英文拆接 as _拆接
    修們 = []

    def 換(m):
        原 = m.group(0)
        新 = _拆接.數字詞(原)
        if not re.fullmatch('\\d+', 新):
            return 原
        修們.append((原, 新))
        return 新
    return (_複合數RE.sub(換, q), 修們)
_子集前RE = re.compile('(?i)(?:^|[.;!?]\\s+|,\\s*(?:and|but|while)?\\s*)(?:(?:exactly|only|just|precisely)\\s+)?(\\d+(?:,\\d{3})*)\\s+([a-z]+)(?:\\s+(?:currently|now|already|still|also))?\\s+(?:contain(?:s|ed)?|hold(?:s)?|held|(?:are|is|were|was)\\s+(?!\\w+ed\\s+by\\b|by\\b)[a-z]+)\\b')
_子集總RE = re.compile('(?i)\\b(?:has|have|had|there (?:are|were)|contains?|holds?)\\s+(?:\\w+\\s+)?(\\d+(?:,\\d{3})*)\\s+([a-z]+)')

def _子單(w):
    w = w.lower()
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'xes', 'sses')):
        return w[:-2]
    return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w

def 子集描述句(陳):
    if os.environ.get('讀英文十五子集不加', '1') == '0' or not 陳:
        return False
    for m in _子集前RE.finditer(陳):
        n, x = (float(m.group(1).replace(',', '')), _子單(m.group(2)))
        for t in _子集總RE.finditer(陳[:m.start(1)]):
            if _子單(t.group(2)) == x and float(t.group(1).replace(',', '')) >= n:
                return True
    return False
