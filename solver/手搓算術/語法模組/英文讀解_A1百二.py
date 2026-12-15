# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as z87
import 英文讀解_A1八九 as z89
import 數詞 as _數詞表
_拒 = z89._拒

def 開():
    return os.environ.get('A1百二', '1') not in ('0', '') and '--不要A1百二' not in sys.argv
_NUM = '\\d+(?:\\.\\d+)?'
_分子 = {**_數詞表.冠, **_數詞表.一到(9)}
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_FR = '(?:(?P<pc>' + _NUM + ')(?:%| percent)|(?P<fa>\\d+)/(?P<fb>\\d+)|(?P<h>half|one-half)|(?P<wa>a|an|one|two|three|four|five|six|seven|eight|nine)[- ](?P<wb>halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|(?P<n>\\d+))'
_配對 = [('boy', 'girl'), ('man', 'woman'), ('male', 'female'), ('adult', 'child'), ('adult', 'kid'), ('morning', 'afternoon'), ('day', 'night'), ('indoor', 'outdoor')]
_配 = {}
for _a, _b in _配對:
    _配.setdefault(_a, set()).add(_b)
    _配.setdefault(_b, set()).add(_a)
_繫 = '(?:are|were|is|was|have|has|had|will|would|can|could|do|did|does|own|owns|like|likes|liked|prefer|prefers|preferred|go|goes|went|play|plays|played|chose|choose|wore|wear|wears|got|get|eat|ate|said|say|voted|vote|speak|speaks|live|lives|took|take|takes|passed|failed|bought|ride|rode|walk|walked|drive|drove)'
_停 = z87._名停 | z87._虛 | {'how', 'many', 'much', 'what', 'there', 'rest', 'remaining', 'class', 'classroom', 'total', 'number', 'of', 'best', 'their', 'favorite', 'own', 'owned', 'like', 'likes', 'liked', 'have', 'has', 'had', 'are', 'were', 'is', 'was', 'do', 'does', 'did'}

def _幹詞(w):
    return z87._幹(z87._單(w))
_配幹 = {}
for _a, _b in _配對:
    _配幹.setdefault(_幹詞(_a), set()).add(_幹詞(_b))
    _配幹.setdefault(_幹詞(_b), set()).add(_幹詞(_a))

def _分值(m):
    if m.group('pc'):
        return (Fraction(m.group('pc')) / 100, False)
    if m.group('fa'):
        if int(m.group('fb')) == 0:
            raise _拒('分母 0')
        return (Fraction(int(m.group('fa')), int(m.group('fb'))), False)
    if m.group('h'):
        return (Fraction(1, 2), False)
    if m.group('wa'):
        b = m.group('wb').lower()
        b = b if b in _分母 else b[:-1]
        return (Fraction(_分子[m.group('wa').lower()], _分母[b]), False)
    return (Fraction(m.group('n')), True)

def _詞(t):
    out = set()
    for w in re.findall('[a-z]+', (t or '').lower()):
        if w in _停 or len(w) < 3:
            continue
        out.add(z87._幹(z87._單(w)))
    return out

def _名(w):
    return z87._單((w or '').lower())

class _節:

    def __init__(self, 種, 父=None, f=None, n=None, 謂='', 標=None, 位=0):
        self.種, self.父, self.f, self.n, self.謂, self.標, self.位 = (種, 父, f, n, 謂, 標, 位)
        self.詞 = _詞(謂)
        self.子 = []
        if 父 is not None:
            父.子.append(self)

    def 說(self):
        return f"{self.種}[{self.標 or ''}|{self.謂.strip()}]"

def _標(謂):
    m = re.match('(?i)^\\s*(?:are|were|is|was)\\s+(?:(?!about|in|on|at|from|for|with|of|by|to|not)[a-z]+\\s+)?([a-z]+)\\s*$', 謂)
    if m and m.group(1).lower() not in ('going', 'nice', 'fake', 'authentic', 'genuine', 'absent', 'present', 'late', 'sick', 'left'):
        w = m.group(1).lower()
        if w.endswith('s') or w in ('men', 'women', 'children', 'people'):
            return _名(w)
    return None

def _拆(s):
    句們 = z87._句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問 = 句們[-1].strip()
    子們 = []
    m = re.match('(?i)^(?:if|given that|assuming) (.+?),\\s*((?:how many)\\b.*)$', 問)
    if m:
        子們_問 = m.group(1)
        問 = m.group(2)
    else:
        子們_問 = None
    if not re.match('(?i)^how many\\b', 問):
        raise _拒('問句不是 how many 開頭')
    for i, 句 in enumerate(句們[:-1] + ([子們_問] if 子們_問 else [])):
        for 子 in re.split('\\s*[,;]\\s*(?:and |but |while )?|\\s+(?:and|but|while)\\s+(?=(?:the rest|the others|\\d|half\\b|one-half|(?:a|an|one|two|three|four|five|six|seven|eight|nine)[- ](?:half|thirds?|quarters?|fourths?|fifths?|sixths?|tenths?)\\b))', 句.rstrip('.!')):
            子 = re.sub('(?i)^(?:and|if|but|so|then|while)\\s+', '', 子.strip())
            if 子:
                子們.append((i, 子))
    return (子們, 問)

def 算(q, 詳=False):
    if not 開():
        raise _拒('A1百二 關')
    s = z87._正規(q)
    if not re.search('(?i)\\bof (?:them|these|those|the [a-z]+)\\b|\\bthe rest\\b|\\bthe others\\b', s):
        raise _拒('沒有 部分 of 群 的說法')
    if __import__('英文樣板_A1四十七').部分含子群(s):
        raise _拒('部分之間有子群（40 roses／15 red roses、24 birds／9 parrots），子群不能再從總數扣')
    子們, 問 = _拆(s)
    當父 = None
    上部父 = None
    計數們 = []
    部分們 = []
    for 位, (句號, 子) in enumerate(子們):
        if len(re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]*\\d)', 子)) > 1:
            raise _拒(f'一個子句兩個數：{子}')
        if re.search('(?i)\\b(?:certain|some|both|neither|nor|either|divided|equally|split|shared|each|per|every|twice|times|double|triple|than|as many|as much|more|fewer|less|average|ratio|another|additional|instead|then|after|before|later)\\b', 子):
            raise _拒(f'子句有分割帳不處理的詞：{子}')
        m = re.match('(?i)^(?:among|of) (them|the [a-z]+(?: [a-z]+){0,5})$', 子)
        if m:
            部分們.append(('among', m.group(1), None, None, '', 位))
            continue
        m = re.match('(?i)^the (?:rest|others|remaining ones|remainder)(?: of (them|the [a-z]+(?: [a-z]+){0,3}?))? ((?:' + _繫 + '|[a-z]+ed)\\b.*)$', 子)
        if m:
            部分們.append(('rest', m.group(1), None, None, m.group(2), 位))
            continue
        if re.match('(?i)^the (?:rest|others|remainder)\\b', 子):
            raise _拒(f'其餘句讀不出：{子}')
        m = re.match('(?i)^(?:only )?' + _FR + ' of (?P<ref>them|these|those|the [a-z]+(?: [a-z]+){0,5}?)\\s+(?P<謂>(?:' + _繫 + '|[a-z]+ed)\\b.*)$', 子)
        if m:
            f, 是數 = _分值(m)
            部分們.append(('part', m.group('ref'), f, 是數, m.group('謂'), 位))
            continue
        m = re.match('(?i)^' + _FR + '\\s+(?P<謂>' + _繫 + '\\b.*)$', 子)
        if m:
            f, 是數 = _分值(m)
            部分們.append(('part', None, f, 是數, m.group('謂'), 位))
            continue
        m = re.match("(?i)^(?P<前>[a-z' ]*?)\\b(?P<n>\\d+) (?P<x>[a-z]+)(?P<謂>(?: [a-z' ]+)?)$", 子)
        if m and (not re.search('(?i)\\b(?:half|third|quarter|fourth|fifth|percent|times|twice|more|less|fewer|each|every|per|additional|another|extra|new|left|remaining)\\b', 子)) and (m.group('x').lower() not in _停):
            計數們.append((Fraction(m.group('n')), _名(m.group('x')), m.group('謂') or '', 位, 子))
            continue
        if re.search('\\d|%|\\b(?:half|third|quarter|fourth|fifth)s?\\b', 子):
            raise _拒(f'子句讀不出：{子}')
    if not 部分們:
        raise _拒('沒有部分句')
    if re.search('\\d', 問):
        raise _拒('問句主幹有數字')
    根名 = None
    for 種, ref, *_ in 部分們:
        if ref and ref.lower().startswith('the '):
            根名 = _名(ref.split()[1])
            break
    根計 = None
    標計 = []
    附計 = []
    for c in 計數們:
        n, x, 謂, 位, 子 = c
        有動 = bool(re.match('(?i)^\\s*(?:' + _繫 + '|[a-z]+ed)\\b', 謂)) and (not re.match('(?i)^\\s*(?:are|were|is)\\s+(?:in|on|at)\\b', 謂))
        if 有動 and any((p[0] in ('part', 'rest') and _詞(謂) and (_詞(謂) <= _詞(p[4]) | {x}) for p in 部分們)):
            附計.append(c)
        elif 有動 and 根計 is not None and (x != 根計[1]):
            部分們.append(('part', 'the ' + x, n, True, 謂.strip(), 位))
        elif 根計 is None and (根名 is None or x == 根名 or (not any((c2[1] == 根名 for c2 in 計數們)))):
            根計 = c
        else:
            標計.append(c)
    部分們.sort(key=lambda p: p[5])
    根 = _節('根', n=根計[0] if 根計 else None, 標=根計[1] if 根計 else 根名, 謂=根計[4] if 根計 else '')
    if 根.標 is None:
        raise _拒('找不到整體')
    根字 = {根.標} | ({_名(w) for w in re.findall('[a-z]+', 根計[4].lower())} if 根計 else set())
    標群 = {}
    for n, x, 謂, 位, 子 in 標計:
        if x in 標群 or x == 根.標:
            raise _拒('標籤群重複')
        標群[x] = _節('容', 父=根, n=n, 標=x, 位=位)
    節們 = [根] + list(標群.values())

    def 找群(ref, 位):
        if ref is None:
            return None
        r = ref.lower().strip()
        if r in ('them', 'these', 'those'):
            return 當父 or 根
        字 = r.split()[1:]
        頭 = _名(字[0]) if 字 else None
        餘 = _詞(' '.join(字[1:]))
        if 頭 in 根字 and (not 餘):
            return 根
        for nd in 節們:
            if nd.標 == 頭 and nd is not 根 and (not 餘):
                return nd
        for nd in 節們:
            if nd.標 and 頭 in _配.get(nd.標, ()) and (nd.父 is not None) and (not 餘):
                for 兄 in nd.父.子:
                    if 兄.標 == 頭:
                        return 兄
                新 = _節('配', 父=nd.父, 標=頭, 位=位, 謂='')
                新.配到 = nd
                節們.append(新)
                return 新
        if 頭 in 根字 or any((nd.標 == 頭 for nd in 節們)):
            候 = [nd for nd in 節們 if nd.種 in ('部', '餘') and 餘 and (餘 <= nd.詞 | {nd.標})]
            if len(候) == 1:
                return 候[0]
        return None
    for 種, ref, f, 是數, 謂, 位 in 部分們:
        if 種 == 'among':
            g = 找群(ref, 位)
            if g is None:
                raise _拒(f'Among {ref} 對不到群')
            當父 = g
            上部父 = g
            continue
        if 種 == 'rest':
            父 = 找群(ref, 位) if ref else 上部父 or 當父 or 根
            if 父 is None:
                raise _拒(f'the rest of {ref} 對不到群')
            nd = _節('餘', 父=父, 謂=謂, 標=_標(謂), 位=位)
            節們.append(nd)
            continue
        父 = 找群(ref, 位) if ref else 上部父
        if 父 is None:
            raise _拒(f'部分的群 {ref} 對不到')
        標 = _標(謂)
        前部 = [x for x in 節們 if x.種 == '部']
        if ref and ref.lower() in ('them', 'these', 'those') and 前部 and 前部[-1].標 and (not 標):
            raise _拒('them 前一句是標籤部分、這句換維度（指涉不明）')
        nd = _節('部', 父=父, f=None if 是數 else f, n=f if 是數 else None, 謂=謂, 標=標, 位=位)
        節們.append(nd)
        上部父 = 父
    for n, x, 謂, 位, 子 in 附計:
        候 = [nd for nd in 節們 if nd.種 in ('部', '餘') and _詞(謂) <= nd.詞 | {x}]
        if len(候) != 1:
            raise _拒('個數句對不到唯一的部分')
        if 候[0].n is not None:
            raise _拒('部分個數重複')
        候[0].給 = n
    值表 = {}
    用 = set()

    def 值(nd, 深=0):
        if 深 > 20:
            raise _拒('分割樹太深')
        用.add(id(nd))
        if id(nd) in 值表:
            return 值表[id(nd)]
        if nd.n is not None:
            v = nd.n
        elif nd.種 == '根':
            v = None
            for x in 節們:
                if getattr(x, '給', None) is not None:
                    k, y = (Fraction(1), x)
                    while y is not nd and y is not None:
                        yf = y.f
                        if y.種 == '餘' and y.父 is not None:
                            兄 = [c for c in y.父.子 if c is not y]
                            yf = 1 - sum((c.f for c in 兄)) if 兄 and all((c.種 == '部' and c.f is not None for c in 兄)) else None
                        if yf is None or yf <= 0:
                            k = None
                            break
                        k *= yf
                        y = y.父
                    if k:
                        v = x.給 / k
                        用.add(id(x))
                        break
            if v is None:
                raise _拒('整體沒有個數')
        elif getattr(nd, '給', None) is not None:
            v = nd.給
        elif nd.種 == '部':
            v = nd.f * 值(nd.父, 深 + 1)
        elif nd.種 == '餘':
            v = 值(nd.父, 深 + 1) - _部和(nd.父, nd, 深, bool(nd.標))
        elif nd.種 == '配':
            v = 值(nd.父, 深 + 1) - 值(nd.配到, 深 + 1)
        else:
            raise _拒('容器沒有個數')
        if v < 0 or v.denominator != 1:
            raise _拒(f'群人數不是非負整數（{nd.說()}＝{v}）')
        值表[id(nd)] = v
        return v

    def _部和(父, 除, 深, 標維):
        t = Fraction(0)
        for c in 父.子:
            if c is 除:
                continue
            if c.種 in ('部', '餘'):
                if bool(c.標) == 標維:
                    t += 值(c, 深 + 1)
                elif not 標維 and c.子:
                    t += _部和(c, 除, 深, 標維)
                elif 標維:
                    raise _拒('其餘的兄弟部分維度混雜')
            elif c.種 in ('容', '配'):
                if 標維:
                    t += 值(c, 深 + 1)
                else:
                    t += _部和(c, 除, 深, 標維)
        return t
    pm = re.match('(?i)^how many ((?:[a-z]+ ){0,2}?)([a-z]+)\\b(.*)$', 問.rstrip('?. '))
    if not pm:
        raise _拒('問句讀不出名詞')
    頭 = _名(pm.group(2))
    前修 = _詞(pm.group(1))
    尾 = pm.group(3)
    否 = bool(re.search("(?i)\\b(?:not|n't|never)\\b|n't\\b", 問))
    if re.search('(?i)\\b(?:more|fewer|less|than|percent|percentage|fraction|left|each)\\b', 問):
        raise _拒('問句有比較／比率／剩下詞（本件不做）')
    問詞 = (_詞(尾) | 前修) - {頭} - 根字
    目 = None
    子節 = [nd for nd in 節們 if nd is not 根]
    標中 = [nd for nd in 子節 if nd.標 == 頭]
    配中 = [nd for nd in 子節 if nd.標 and 頭 in _配.get(nd.標, ())]
    if 標中:
        if len(標中) != 1:
            raise _拒('問句名詞對到多個群')
        目 = 標中[0]
    elif 配中 and len(配中) == 1:
        a = 配中[0]
        已 = [x for x in a.父.子 if x.標 == 頭]
        目 = 已[0] if 已 else _節('配', 父=a.父, 標=頭)
        if not 已:
            目.配到 = a
    elif 頭 in 根字 or 頭 == 根.標:
        目 = 根
    else:
        raise _拒(f'問句名詞 {頭} 對不到群')

    def 路詞(nd):
        out = set()
        while nd is not None and nd.種 != '根':
            out |= nd.詞
            nd = nd.父
        return out
    if 問詞 - 目.詞:

        def 配分(nd):
            return any((w2 in nd.詞 for w in 問詞 for w2 in _配幹.get(w, ())))

        def 分(nd):
            return len(問詞 & 路詞(nd)) + (1 if 配分(nd) else 0)
        候 = [c for c in 子節 if _在下(c, 目) and c.種 in ('部', '餘')]
        最 = max([分(c) for c in 候] or [0])
        if 最 <= 0:
            raise _拒(f'問句謂語詞 {sorted(問詞 - 目.詞)} 對不到群')
        頂 = [c for c in 候 if 分(c) == 最]
        if len(頂) > 1:
            raise _拒('問句謂語對到多個群（平手）')
        目 = 頂[0]
        多 = 問詞 - 路詞(目) - 目.詞
        配詞 = {w for w in 多 if any((w2 in 目.詞 for w2 in _配幹.get(w, ())))}
        if 配詞 or 否:
            if 多 - 配詞:
                raise _拒(f'補集還有沒對到的詞 {sorted(多 - 配詞)}')
            補 = _節('配', 父=目.父, 標=None, 謂=('not ' if 否 else '') + 目.謂)
            補.配到 = 目
            目 = 補
            否 = False
        elif 多:
            raise _拒(f'問句謂語詞 {sorted(多)} 群裡沒有')
    if 否:
        raise _拒('否定問句對不到群')
    if 目 is 根:
        raise _拒('問的是整體（不用分割）')
    v = 值(目)
    for nd in 節們:
        if (nd.n is not None or getattr(nd, '給', None) is not None) and id(nd) not in 用:
            raise _拒(f'題中的數沒用到（{nd.說()}）')
    if v <= 0:
        raise _拒('答不為正')
    樹 = '；'.join((f"{nd.說()}＝{值表.get(id(nd), '?')}" for nd in 節們 if id(nd) in 值表 or nd is 目))
    if 詳:
        for nd in 節們:
            print('  ', nd.說(), '父=', nd.父.說() if nd.父 else '-', 'f=', nd.f, 'n=', nd.n, '給=', getattr(nd, '給', None))
        print('  目：', 目.說(), v)
    return (v, f'分割帳：{樹}｜所求 {目.說()}＝{v}', '分割帳', q)

def _在下(c, 目):
    y = c.父
    while y is not None:
        if y is 目:
            return True
        y = y.父
    return False

def 解(q):
    try:
        v, 說, 名, _ = 算(q)
    except Exception:
        return None
    v = int(v) if v.denominator == 1 else float(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1百二 {說}）', f'答：{v}']}
拒因 = z87.拒因法(算, _拒)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            try:
                print(算(a, 詳=True)[:2])
            except _拒 as e:
                print('拒：', e)
