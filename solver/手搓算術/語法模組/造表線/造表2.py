# -*- coding: utf-8 -*-
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
import os
from fractions import Fraction as F
import 詞形通用 as G
import 子句拆 as _拆
import 名詞片語 as _名
import 主詞類 as _主類
from fractions import Fraction
import 問句提量 as _提
import 造表 as Z
import 字組 as _字
走過 = []

def _枝(幹, 枝):
    if (幹, 枝) not in 走過:
        走過.append((幹, 枝))
模式 = '正常'
問剩定方向 = False
列源 = []
原句們 = []
列源號 = {}
_當前句號 = [None]

def _跟(狀, 新):
    舊, 舊源 = 狀
    新 = list(新)
    if len(新) == len(舊):
        狀[0] = 新
        return
    import difflib
    源 = []

    def 字(x):
        return set(re.findall('[a-z]+|\\d+', x.lower()))
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, 舊, 新, autojunk=False).get_opcodes():
        if tag == 'equal':
            源 += 舊源[i1:i2]
        elif tag == 'delete':
            continue
        elif tag == 'insert':
            源 += [舊源[i1 - 1] if i1 > 0 else 舊源[i1] if i1 < len(舊源) else None] * (j2 - j1)
        elif i2 - i1 == j2 - j1:
            源 += 舊源[i1:i2]
        elif i2 - i1 == 1:
            源 += [舊源[i1]] * (j2 - j1)
        else:
            for j in range(j1, j2):
                best = max(range(i1, i2), key=lambda i: len(字(舊[i]) & 字(新[j])))
                源.append(舊源[best])
    狀[0], 狀[1] = (新, 源)
未實現列 = []
句態記 = {}
放過記 = []

def _寫搬(T, 甲, 乙, o, 量):
    位 = {v_[0] for v_ in T.名.values() if v_[1] == '位置'}
    名 = 量.split('=')[0]
    if 甲 == '外' or 乙 == '外':
        另 = 乙 if 甲 == '外' else 甲
        T.行.append(f"t{T.t} {('移動' if 另 in 位 else '移轉')}({甲} -> {乙}, {o}, {量})")
    elif (甲 in 位) == (乙 in 位):
        T.行.append(f"t{T.t} {('移動' if 甲 in 位 else '移轉')}({甲} -> {乙}, {o}, {量})")
    else:
        T.行.append(f"t{T.t} {('移動' if 甲 in 位 else '移轉')}({甲} -> 外, {o}, {量})")
        T.行.append(f"t{T.t} {('移動' if 乙 in 位 else '移轉')}(外 -> {乙}, {o}, {名})")

def _存帳(T):
    import copy
    return {k_: copy.deepcopy(v_) for k_, v_ in T.__dict__.items()}

def _還帳(T, 存):
    T.__dict__.clear()
    T.__dict__.update(存)

def _守(名, 訊=''):
    if 模式 == '正常':
        raise Z.放棄(名 + ('：' + 訊 if 訊 else ''))
    放過記.append('守:' + 名)
_活動動 = set(__import__('字表').活動)
_後詞 = {'without', 'during', 'until', 'since', 'about', 'around', 'through', 'across', 'within', 'between', 'among', 'against', 'toward', 'towards', 'under', 'above', 'below', 'near', 'behind', 'beside', 'along', 'per', 'not', 'just', 'even', 'ever', 'never', 'both', 'all', 'some', 'any', 'no', 'one', 'ones', 'more', 'less', 'fewer', 'times', 'each', 'per', 'every', 'a', 'an', 'the', 'of', 'to', 'for', 'in', 'on', 'at', 'from', 'with', 'by', 'and', 'or', 'but', 'than', 'as', 'left', 'total', 'is', 'are', 'was', 'were', 'that', 'which', 'who', 'when', 'while', 'after', 'before', 'so', 'because', 'if', 'then', 'now', 'today', 'yesterday', 'tomorrow', 'into', 'onto', 'off', 'out', 'away', 'back', 'up', 'down', 'over', 'there', 'here', 'also', 'too', 'only', 'percent', 'dozen', 'hundred', 'thousand', 'million', 'together', 'altogether', 'apiece', 'already', 'still', 'again', 'later', 'ago', 'last', 'next', 'this', 'these', 'those', 'his', 'her', 'their', 'its', 'he', 'she', 'they', 'it', 'him', 'them'}
_買動 = set(__import__('字表').買)
_做久動 = set(__import__('字表').做久)
_狀態動 = {'have', 'be', 'own', 'contain', 'hold', 'include', 'weigh', 'cost', 'measure', 'total', 'number', 'consist', 'comprise', 'possess', 'keep', 'start', 'begin'}
_意圖 = re.compile('\\b(?:if|unless|would|could|should|might|wants?|wanted|plans?|planned|needs?|needed|hopes?|decides?|decided|average|ratio|except|instead|either|neither|or|until|chance|probability|percent of the time)\\b', re.I)
_時詞 = {'noon', 'midnight', 'dawn', 'dusk', 'lunch', 'dinner', 'breakfast', 'recess', 'sunrise', 'sunset', 'day', 'week', 'hour', 'month', 'year', 'minute', 'second', 'night', 'morning', 'afternoon', 'evening', 'weekday', 'weekend', 'trip', 'time', 'game', 'class', 'visit', 'session', 'shift', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}
_分字 = {'half': F(1, 2), 'third': F(1, 3), 'quarter': F(1, 4), 'fourth': F(1, 4), 'fifth': F(1, 5)}

def 值_是錢(g):
    return str(g.get('值', '')).startswith('$')

def _是數(r):
    if r.get('名數'):
        return False
    return r['詞性'] == '數' or re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?', r['原字']) is not None

def _取整字典(表文, 值, 向):
    try:
        import sys as _sys
        import os as _os
        根 = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
        if 根 not in _sys.path:
            _sys.path.insert(0, 根)
        from 介面 import 介面 as _介面
        行 = next((i + 1 for i, L in enumerate(表文.split('\n')) if re.match('^問 ', L)), None)
        回 = _介面.叫('算.取整', {'表文': 表文, '來源行': 行, '值': str(值), '所求方向': 向}, 誰='樹')
        if 回.get('回') != '答':
            raise RuntimeError(回.get('因') or '字典沒回答')
        v = 回.get('值') or {}
        return (v.get('結果'), v.get('判', '未明'))
    except Exception:
        f = Fraction(str(值))
        if f.denominator == 1:
            return (int(f), '整數免取整')
        return (-(-f.numerator // f.denominator), '進位') if 向 == '最少容器' else (f.numerator // f.denominator, '捨去')

def 取格(s):
    t = s.strip().rstrip('.')
    t = re.sub('^(?:Then|Later|Next|Finally|Also|So|Now|However|Afterwards|After that|In total|Altogether),? ', '', t)
    t = re.sub('^' + _字.選('樹·句首時間介詞短') + " [A-Za-z' ]{2,24}, ", '', t)
    t = re.sub('^(?:On|This|Last|Every|Each|Next) (?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day (?=[A-Z]|the |a |an |he |she |they |his |her )', '', t)
    t = re.sub('^(?:Tomorrow|Yesterday|Today|Tonight|Meanwhile|Currently|Recently|Initially|Originally|Eventually|Usually|Normally|Typically|Right now|At first|In the end|At the end|One day|Last year|Last week|Next week|This week|This year),? (?=[A-Z])', '', t)
    t = re.sub('^(?:The|This|That|Last|Next|On the) (?:first|second|third|fourth|fifth|next|last|following|previous|same|other) (?:day|week|month|year|night|morning|evening|afternoon|time),? (?=(?:[A-Z][a-z]+|he|she|it|they|we|I|[Tt]he [a-z]+|[Hh]is [a-z]+|[Hh]er [a-z]+)\\b)', '', t)
    t = re.sub('^(?:On|In|At|During|By|Since|Until|After|Before) (?:(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|January|February|March|April|May|June|July|August|September|October|November|December|the (?:morning|afternoon|evening|weekend)|[a-z]+day)s?) (?=(?:[A-Z][a-z]+ |(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Aa]n?) ))', '', t)
    t = re.sub('\\b(\\d+) dozen\\b', lambda m: str(int(m.group(1)) * 12), t)
    t = re.sub('\\b(?:a|one) dozen\\b', '12', t)
    t = re.sub('\\bhalf a dozen\\b', '6', t)
    t = re.sub('\\b(\\d+) half dozen\\b', lambda m: str(int(m.group(1)) * 6), t)
    t = re.sub('\\b(\\d+) times (?:more|as many more) ([a-z][a-z ]*?) than\\b', '\\1 times as many \\2 as', t)
    t = re.sub('\\b(\\d+) times the (?:number|amount) of ([a-z][a-z ]*?) (?:as|that|than)\\b', '\\1 times as many \\2 as', t)
    t = re.sub('\\btwice the (?:number|amount) of ([a-z][a-z ]*?) (?:as|that|than)\\b', '2 times as many \\1 as', t)
    t = re.sub('\\bhalf the (?:number|amount) of ([a-z][a-z ]*?) (?:as|that|than)\\b', '0.5 times as many \\1 as', t)
    t = re.sub('\\btwice as (many|much)\\b', '2 times as \\1', t)
    t = re.sub('\\b(?:thrice|three times) as (many|much)\\b', '3 times as \\1', t)
    t = re.sub('\\bhalf as (many|much)\\b', '0.5 times as \\1', t)
    t = re.sub('(\\d (?:seconds?|minutes?|hours?)) long\\b', '\\1', t)
    t = t[:1].upper() + t[1:]
    R = G.讀句(t)
    for r_ in R:
        if r_['詞性'] == '其他' and r_['原字'].lower() in _大物詞:
            r_['詞性'] = 'n'
    n = len(R)
    W = [r['原字'].lower() for r in R]
    for k_ in range(n):
        if R[k_]['詞性'] != '數' and (not re.fullmatch('\\d+', R[k_]['原字'])):
            continue
        if k_ + 1 < n and R[k_ + 1]['原字'] in ('k', 'K') or (k_ >= 2 and R[k_ - 1]['原字'][:1].isupper() and R[k_ - 1]['原字'].isalpha() and (W[k_ - 2] in ('a', 'an', 'the', 'his', 'her', 'their', 'my', 'our', 'your', 'its', 'more', 'other', 'new', 'another', 'extra', 'additional') or re.fullmatch('\\d+', R[k_ - 2]['原字']))) or (k_ + 2 < n and R[k_ + 1]['原字'] == '-' and R[k_ + 2]['原字'][:1].isupper() and R[k_ + 2]['原字'].isalpha()):
            R[k_]['名數'] = True
            if R[k_]['詞性'] == '數':
                R[k_]['詞性'] = 'n'
    for i in range(1, n - 1):
        if i == 1 and i + 3 < n and R[0]['原字'][:1].isupper() and (R[1]['詞性'] == 'v') and (R[1]['形'] == '原形') and (R[2]['詞性'] == 'n') and W[2].endswith('s') and (_是數(R[3]) or R[3]['原字'] == '$') and any((p == 'v' and f == '現在三單' for p, _l, f in G.讀法們(W[2]))):
            R[1]['詞性'] = 'n'
            R[2]['詞性'], R[2]['原形'], R[2]['形'] = ('v', [l for p, l, f in G.讀法們(W[2]) if p == 'v' and f == '現在三單'][0], '現在三單')
            break
        if R[i]['詞性'] == 'v' and R[i + 1]['詞性'] in ('v', '助') and (R[i]['形'] in ('原形', '現在三單')) and (R[i - 1]['原字'].endswith(("'s", '’s')) or (i == 1 and R[0]['詞性'] in ('n', '其他') and R[0]['原字'][:1].isupper() and (R[i + 1]['形'] in ('現在三單', '過去')) and (R[i]['原字'].lower() == R[i]['原形']))):
            R[i]['詞性'] = 'n'
        if R[i]['詞性'] in ('v', '助'):
            break
    for i in range(2, n):
        if R[i]['詞性'] == 'v' and R[i]['形'] == '原形' and R[i - 1]['原字'].endswith(("'s", '’s')) and any((R[j]['詞性'] in ('v', '助') for j in range(i - 1))):
            R[i]['詞性'] = 'n'
    if True:
        for i in range(1, n - 1):
            if any((R[j]['詞性'] in ('v', '助') for j in range(i))):
                break
            if R[i]['詞性'] != 'n' or not R[i]['原字'].isalpha() or R[i]['原字'][:1].isupper():
                continue
            前 = R[i - 1]
            if 前['詞性'] not in ('n', '其他') or W[i - 1] in ('the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'this', 'that', 'these', 'those', 'some', 'any', 'each', 'every', 'of', 'to', 'and', 'or', 'for', 'with', 'in', 'on', 'at', 'by', 'from', 'all', 'no', 'more', 'many', 'much', 'few'):
                continue
            if not (_是數(R[i + 1]) or W[i + 1] in ('a', 'an', 'the', 'his', 'her', 'their', 'its', 'some', 'all', 'more', 'that', ',', 'to', 'up', 'out', 'another', 'each') or R[i + 1]['原字'] in (',', '$')):
                continue
            動讀 = [(p, l, f) for p, l, f in G.讀法們(W[i]) if p == 'v' and f in ('現在三單', '過去', '過去或過去分詞', '過去或原形')]
            if 動讀 and W[i].endswith(('s', 'ed')) or (動讀 and W[i] in ('ate', 'took', 'gave', 'got', 'made', 'found', 'bought', 'sold', 'spent', 'left', 'lost', 'won', 'paid', 'read', 'ran', 'saw', 'had', 'kept', 'brought', 'wrote', 'drew', 'grew', 'threw', 'caught')):
                R[i]['詞性'], R[i]['原形'], R[i]['形'] = ('v', 動讀[0][1], 動讀[0][2])
                break
    if not any((r['詞性'] in ('v', '助') for r in R)):
        m分主_ = re.match('^(?:(?:exactly|about|only|just|nearly|almost) )?(?:\\d+ ?/ ?\\d+|\\d+(?:\\.\\d+)? ?(?:%|percent)|half|a (?:third|quarter|fifth)|(?:one|two|three|four|five|six|seven) [a-z]+s?) of (?:them|those|these|(?:the|those|these|her|his|their|all the) (?:[a-z\\-]+ ){0,2}[a-z\\-]+s)\\b', ' '.join(W))
        if m分主_:
            i分_ = len(' '.join(W)[:m分主_.end()].split())
            if i分_ < n - 1 and any((p == 'v' and f == '原形' for p, _l, f in G.讀法們(W[i分_]))):
                R[i分_]['詞性'], R[i分_]['原形'], R[i分_]['形'] = ('v', W[i分_], '原形')
    動位 = next((i for i, r in enumerate(R) if r['詞性'] in ('v', '助')), None)
    if 動位 == 0 and W and W[0].endswith('ing') and R[0]['原字'][:1].isupper():
        後動_ = next((i for i, r in enumerate(R) if i > 0 and (r['詞性'] in ('v', '助') or W[i] in ('uses', 'used', 'takes', 'took', 'needs', 'needed', 'requires', 'required', 'costs', 'cost', 'leaves', 'gives', 'gave', 'adds', 'added')) and (not W[i].endswith('ing')) and (W[i] not in ('ready', 'done'))), None)
        if 後動_ is not None:
            動位 = 後動_
            R[後動_]['詞性'] = 'v'
            R[後動_]['原形'] = {'uses': 'use', 'used': 'use', 'takes': 'take', 'took': 'take', 'needs': 'need', 'needed': 'need', 'requires': 'require', 'required': 'require', 'costs': 'cost', 'leaves': 'leave', 'gives': 'give', 'gave': 'give', 'adds': 'add', 'added': 'add'}.get(W[後動_], R[後動_].get('原形', W[後動_]))
    主 = ' '.join((r['原字'] for r in R[:動位] if r['原字'].lower() not in ('then', 'also', 'later', 'now', 'still', 'only', 'just', 'already', 'finally'))) if 動位 else ''
    動位2 = 動位
    if 動位 is not None:
        while 動位2 + 1 < n and (R[動位2 + 1]['詞性'] in ('v', '助') or W[動位2 + 1] in ('not', 'also', 'only', 'then', 'just', 'already', 'still')):
            動位2 += 1
    動原 = next((R[i]['原形'] for i in range(動位2, 動位 - 1, -1) if R[i]['詞性'] == 'v'), R[動位]['原形'] if 動位 is not None else None) if 動位 is not None else None
    動字 = ' '.join(W[動位:動位2 + 1]) if 動位 is not None else ''
    用 = set()
    if W and W[0] in ('each', 'every', 'all'):
        用.add(0)
    格們 = []
    k = 0
    while k < n:
        r = R[k]
        g = None
        if _是數(r) and k + 2 < n and (W[k + 1] == '/') and _是數(R[k + 2]) and (k + 3 < n) and (W[k + 3] == 'of'):
            f = F(int(r['原字']), int(R[k + 2]['原字']))
            j = k + 3
            e = j + 1
            while e < n and (W[e] in ('the', 'his', 'her', 'their', 'those', 'these', 'all', 'what', 'is', 'was', 'left', 'them', 'it', 'that', 'remaining') or R[e]['詞性'] in ('n', '形')) and (not _是數(R[e])):
                e += 1
            g = {'類': '分', 'f': f, 'R': ' '.join(W[j + 1:e]), '位': k}
            用 |= set(range(k, e))
            k = e
        elif re.fullmatch('\\d+/\\d+', r['原字']) or (W[k] in _分字 and (k + 1 < n and W[k + 1] == 'of')) or (k + 1 < n and W[k] in ('a', 'one') and (W[k + 1] in _分字)) or re.fullmatch('\\d+%', r['原字']) or (_是數(r) and k + 1 < n and (W[k + 1] in ('%', 'percent'))):
            if re.fullmatch('\\d+/\\d+', r['原字']):
                f, j = (F(r['原字']), k + 1)
            elif W[k] in _分字:
                f, j = (_分字[W[k]], k + 1)
            elif W[k] in ('a', 'one'):
                f, j = (_分字[W[k + 1]], k + 2)
            elif r['原字'].endswith('%'):
                f, j = (F(r['原字'][:-1]) / 100, k + 1)
            else:
                f, j = (F(r['原字'].replace(',', '')) / 100, k + 2)
            if j < n and W[j] == 'of':
                e = j + 1
                while e < n and (W[e] in ('the', 'his', 'her', 'their', 'those', 'these', 'all', 'what', 'is', 'was', 'left', 'them', 'it', 'that', 'remaining') or R[e]['詞性'] in ('n', '形')) and (not _是數(R[e])):
                    e += 1
                g = {'類': '分', 'f': f, 'R': ' '.join(W[j + 1:e]), '位': k}
                用 |= set(range(k, e))
                k = e
            else:
                return (主, 動原, 動字, None, '分數後面沒有 of')
        elif _是數(r) and (not (k + 1 < n and re.fullmatch('(?:st|nd|rd|th)', W[k + 1]))) and (not re.search('[:\\-]', r['原字'])):
            值 = r['原字']
            if k > 0 and R[k - 1]['原字'] == '$':
                值 = '$' + 值
            j = k + 1
            修 = []
            while j < n and W[j] in ('more', 'additional', 'extra', 'new', 'other', 'another', 'of', 'the', 'his', 'her', 'their', 'those', 'these', 'such') and (not (W[j] == 'more' and j + 1 < n and (W[j + 1] == 'than'))):
                修.append(W[j])
                j += 1
            物 = []
            np_ = _名.取(R, j)
            物 = np_['字'].split() if np_['頭'] else []
            j = np_['終'] if np_['頭'] else j
            g = {'類': '量', '值': 值, '物': ' '.join(物), '修': 修, '位': k}
            if np_['頭']:
                g['名'] = {'頭': np_['頭'], '修': np_['修'], '型': np_['型'], '內': np_['內']}
                if np_['型'] in ('並列', '尺寸') and (not 值.startswith('$')):
                    g['不明'] = np_['型'] + '：' + np_['字']
            elif np_['修'] and (not 值.startswith('$')):
                j = np_['終']
                g['省名'] = ' '.join(np_['修'])
            elif np_['不明'] and (not 值.startswith('$')) and (np_['不明'].lower() not in _後詞):
                g['不明'] = np_['不明']
            if j < n and W[j] in ('more', 'less', 'fewer') and (not 物):
                d = W[j]
                j += 1
                while j < n and (R[j]['詞性'] in ('形', 'n') or (R[j]['詞性'] == '其他' and W[j].isalpha() and (W[j] not in ('than', 'as', 'and', 'but', 'or', 'of')) and (W[j] not in _後詞))) and (not R[j]['原字'][:1].isupper()):
                    物.append(W[j])
                    j += 1
                g['物'] = ' '.join(物)
                g['修'] = 修 + [d]
            if 'more' in g['修'] or 'fewer' in g['修'] or 'less' in g['修']:
                if j < n and W[j] == 'than':
                    e = j + 1
                    while e < n and R[e]['原字'] not in (',', '.') and (W[e] not in ('and', 'but')) and (not _是數(R[e])):
                        e += 1
                    g.update(類='比', 型='差', 向='more' if 'more' in g['修'] else 'less', T=' '.join((r2['原字'] for r2 in R[j + 1:e])))
                    用 |= set(range(j, e))
                    j = e
            if j < n and W[j] == 'times':
                if j + 2 < n and W[j + 1] == 'as' and (W[j + 2] in ('many', 'much')):
                    e = j + 3
                    物2 = []
                    while e < n and R[e]['詞性'] in ('形', 'n') and (not R[e]['原字'][:1].isupper()):
                        物2.append(W[e])
                        e += 1
                    f0 = next((x for x in range(j + 3, min(n, j + 8)) if W[x] == 'as'), None)
                    if f0 is not None and f0 > e and (not any((_是數(R[x]) or R[x]['原字'] in (',', '.') or W[x] in ('in', 'on', 'at', 'for', 'from', 'to', 'with', 'of') for x in range(j + 3, f0)))):
                        物2 = [W[x] for x in range(j + 3, f0)]
                        e = f0
                    if not (e < n and W[e] == 'as'):
                        f = next((x for x in range(e, min(n, e + 7)) if W[x] == 'as'), None)
                        if f is not None and (not any((_是數(R[x]) or R[x]['原字'] in (',', '.') for x in range(e, f)))):
                            if not 物2:
                                物2 = [W[e]]
                            e = f
                    if e < n and W[e] == 'as':
                        e2 = e + 1
                        while e2 < n and R[e2]['原字'] not in (',', '.') and (W[e2] not in ('and', 'but')) and (not _是數(R[e2])):
                            e2 += 1
                        g.update(類='比', 型='倍', 物=' '.join(物2), T=' '.join((r2['原字'] for r2 in R[e + 1:e2])))
                        用 |= set(range(j, e2))
                        j = e2
            if g['類'] == '量' and '每' not in g and (j + 2 < n) and (W[j] == 'in') and (W[j + 1] in ('a', 'an', 'one', 'each', 'every')) and (W[j + 2] in _時詞) and (動位 is not None) and (re.search('\\b(?:can|could|is able to|are able to)\\b', ' '.join(W)) or R[動位2]['形'] in ('現在三單', '原形')) and (not any((_是數(R[x]) for x in range(j + 3, n)))):
                g['每'] = G.讀法們(W[j + 2])[0][1] if G.讀法們(W[j + 2]) else W[j + 2]
                用 |= {j, j + 1, j + 2}
                j += 3
            if g['類'] == '量' and j < n and (W[j] in ('per', 'every', 'each') or (W[j] in ('a', 'an') and j + 1 < n and (W[j + 1] in _時詞))):
                if j + 1 < n and W[j + 1] in _時詞 | {'person', 'student', 'box', 'pack', 'bag'} or (j + 1 < n and R[j + 1]['詞性'] == 'n' and (W[j] == 'per')):
                    g['每'] = G.讀法們(W[j + 1])[0][1] if G.讀法們(W[j + 1]) else W[j + 1]
                    用 |= {j, j + 1}
                    j += 2
                elif W[j] == 'each':
                    g['每'] = '@主'
                    用.add(j)
                    j += 1
            while j < n and W[j] in ('to', 'from', 'for', 'in', 'on', 'at', 'into', 'off', 'out', 'with'):
                e = j + 1
                while e < n and R[e]['原字'] not in (',', '.') and (W[e] not in ('and', 'but', 'to', 'from', 'for', 'in', 'on', 'at', 'into', 'with', 'than', 'as')) and (not R[e]['詞性'] in ('v', '助')):
                    e += 1
                片 = R[j + 1:e]
                if any((x['原字'].lower() in ('each', 'every') for x in 片)):
                    break
                if any((_是數(x) for x in 片)):
                    if W[j] in ('for', 'in') and len(片) >= 2 and _是數(片[0]) and (片[1]['原字'].lower().rstrip('s') in _時詞):
                        g['時段'] = (片[0]['原字'], 片[1]['原字'].lower().rstrip('s'))
                        用 |= set(range(j, j + 3))
                        j = j + 3
                        continue
                    break
                字 = ' '.join((x['原字'] for x in 片))
                if W[j] == 'to' and 片 and (片[-1]['原字'][:1].isupper() or 片[-1]['原字'].lower() in ('friend', 'brother', 'sister', 'mother', 'father', 'mom', 'dad', 'neighbor', 'teacher', 'him', 'her', 'them')):
                    g['受'] = 片[-1]['原字']
                elif W[j] == 'from' and 片 and 片[-1]['原字'][:1].isupper():
                    g['源'] = 片[-1]['原字']
                elif (W[j] in ('in', 'on', 'at', 'into', 'from', 'off') or (W[j] in ('to', 'onto') and g.get('源處'))) and 片 and (片[-1]['原字'].lower() not in _時詞):
                    if W[j] == 'from':
                        g['源處'] = _主類.清處(字)
                    elif W[j] in ('into', 'in', 'to', 'onto') and g.get('源處'):
                        g['去處'] = _主類.清處(字)
                        g['去處介'] = W[j]
                    g['處'] = _主類.清處(字)
                j = e
            用 |= set(range(k - (1 if 值.startswith('$') else 0), j))
            k = j
        else:
            k += 1
            continue
        格們.append(g)
    for a_, b_ in zip(格們, 格們[1:]):
        if a_['類'] == '量' and b_['類'] == '量' and (b_.get('每') not in (None, '@主')) and ('每' not in a_) and (not any((x in a_ for x in ('時段', '處', '受', '源')))) and (b_['位'] > a_['位']) and (W[b_['位'] - 1 if not str(b_['值']).startswith('$') else b_['位'] - 2] in ('and', ',')) and (not a_['物'].endswith(('more', 'fewer'))):
            a_['每'] = b_['每']
            if b_.get('時段'):
                a_['時段'] = b_['時段']
    殘 = [W[i] for i in range(n) if i not in 用 and W[i] in ('than', 'times', 'twice', 'thrice', 'double', 'triple', 'half', 'third', 'quarter', 'each', 'every', 'per', 'percent', '%', 'same', 'rest', 'remaining', 'equal', 'equally', 'total', 'sum', 'difference', 'average', 'original', 'originally', 'initial', 'initially', 'combined', 'together', 'both')]
    if 動位 is not None:

        def _真動(i):
            if W[i - 1] in ('a', 'an', 'the', 'of', 'his', 'her', 'their', 'its', 'this', 'that', 'these', 'each', 'every', 'per') or (i + 1 < n and W[i - 1] not in ('to',) and (W[i + 1] in ('of', 'sale', 'team'))):
                return False
            if W[i - 1] == 'to' and (not any((_是數(R[x]) or W[x] in ('a', 'an', 'one', 'each', 'every', 'per') for x in range(i, n)))):
                return False
            return True
        殘 += ['動詞:' + W[i] for i in range(動位2 + 1, n) if i not in 用 and R[i]['詞性'] in ('v', '助') and (not W[i].endswith('ing')) and _真動(i)]
        殘 += [W[i] for i in range(n) if i not in 用 and W[i] in ('who', 'which', 'that', 'because', 'while', 'when', 'so', 'but', 'then')]
    return (主, 動原, 動字, 格們, ' '.join(殘) if 殘 else None)
_容器詞 = {'bushel', 'case', 'box', 'pack', 'package', 'carton', 'crate', 'bag', 'basket', 'bundle', 'dozen', 'load', 'pallet', 'barrel', 'sack', 'jar', 'bottle', 'tray', 'set', 'bunch', 'roll', 'ream', 'gallon', 'stack', 'pile'}
_人稱名詞 = {'dog', 'cat', 'boy', 'girl', 'man', 'woman', 'teacher', 'farmer', 'baker', 'chef', 'father', 'mother', 'sister', 'brother', 'son', 'daughter', 'uncle', 'aunt', 'friend', 'grandmother', 'grandfather', 'cousin', 'neighbor', 'neighbour', 'husband', 'wife', 'king', 'queen', 'prince', 'princess', 'knight', 'pirate', 'thief', 'robber', 'wizard', 'witch', 'giant', 'dragon', 'doctor', 'nurse', 'driver', 'worker', 'student', 'child', 'kid', 'baby', 'lady', 'gentleman', 'person', 'people', 'clerk', 'cashier', 'customer', 'manager', 'owner', 'boss', 'coach', 'player', 'captain', 'soldier', 'scientist', 'artist', 'shopkeeper', 'seller', 'vendor', 'librarian', 'janitor', 'mailman', 'gardener', 'fisherman', 'hunter', 'dad', 'mom', 'grandma', 'grandpa', 'rabbit', 'squirrel', 'bird', 'monkey', 'bear', 'fox', 'wolf', 'lion', 'tiger', 'mouse', 'chicken', 'cow', 'horse', 'pig', 'sheep', 'duck', 'builder', 'baker', 'waiter', 'waitress', 'salesman', 'saleswoman', 'chef', 'pilot', 'judge', 'mayor', 'principal', 'tutor', 'babysitter', 'artist', 'painter', 'author', 'writer', 'singer', 'dancer', 'athlete', 'runner', 'swimmer', 'collector', 'tourist', 'visitor', 'guest', 'passenger', 'stranger', 'villager', 'citizen', 'traveler', 'traveller', 'carpenter'}

def _是人稱(主):
    頭 = re.split('\\b(?:of|from|in|at|with|on)\\b', re.sub('^(?:The|A|An) ', '', 主))[0].split(',')[0].split()
    return bool(頭) and 頭[-1].lower() in _人稱名詞
_平分動 = '(?:shares?|shared|divides?|divided|splits?|split|deals?|dealt|distributes?|distributed|sorts?|sorted|puts?|places?|placed|pours?|poured|packs?|packed|arranges?|arranged|hands? out|handed out|gives? out|gave out)'
_平分動 = __import__('字表').平分動詞rx() or _平分動
_平分副 = __import__('字表').平分副詞rx() or '(?:equally|evenly)'
_平分尾 = '(?:,? (?:and )?(?:with )?(?:none|nothing|no [a-z ]+?) (?:(?:is|are|were|was) )?left(?: over| out| undistributed)?|,? using (?:all|every|each)(?: of)?(?: the)? [a-z ]+?|,? (?:and )?giving away all(?: of)?(?: the)? [a-z ]+?|,? putting every [a-z]+ in(?:to)? an? [a-z]+|,? with the same number in (?:each|every)(?: [a-z ]+?)?|,? so that (?:each|every) [a-z ]+? (?:gets|has|contains|receives|holds) the same number(?: of [a-z ]+?)?)'
_平分式 = re.compile(f"^(?P<S>[A-Z][A-Za-z' ]*?) (?P<V>{_平分動}) (?:all )?(?:of )?(?:the |her |his |their )?(?P<N>\\d[\\d,]*) (?P<X>[a-z][a-z \\-]*?) (?P<等>{_平分副} )?(?P<P>among|between|into|in|to|across|onto|on) (?P<K>\\d+) (?P<Y>[a-z][a-z \\-]*?)(?P<尾>(?:{_平分尾})*)\\.?$")
_分完式 = re.compile('^(?:(?:[A-Z][a-z]+|He|She|They|It)(?: also| then)? (?:gives?|gave|uses?|used|hands?|handed|puts?|deals?|dealt|shares?|shared|distributes?|distributed) (?:away |out )?(?:all|every|each)(?: of)?(?: the)? [a-z ]+?(?: (?:away|out|in an? [a-z]+))?|All(?: of)? the [a-z ]+? (?:are|were|go|goes|went|get|got) [a-z ]+|(?:No|None of the) [a-z ]+? (?:is|are|were|was) left(?: over| out)?)\\.?$')

def _全名(片):
    詞 = [w for w in 片.lower().split() if w not in ('the', 'a', 'an', 'each', 'every', 'all', 'of', 'more', 'new', 'additional', 'extra', 'other')]
    if not 詞:
        return 片.lower()
    try:
        頭 = Z._物(詞[-1])
    except Exception:
        頭 = 詞[-1]
    return ' '.join(詞[:-1] + [頭])

def _單頭名(片):
    頭 = 片.strip().split()[-1]
    try:
        return Z._物(頭).split()[-1]
    except Exception:
        return 頭[:-1] if 頭.endswith('s') and (not 頭.endswith('ss')) else 頭

def _性別(名):
    if '表' not in _性別.__dict__:
        try:
            import json
            d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '知識庫', '人名性別.json'), encoding='utf-8'))
            _性別.表 = ({x.lower() for x in d['女名'] + d['女詞']}, {x.lower() for x in d['男名'] + d['男詞']})
        except Exception:
            _性別.表 = (set(), set())
    k = str(名 or '').lower().split()[-1] if 名 else ''
    女, 男 = (k in _性別.表[0], k in _性別.表[1])
    return 'f' if 女 and (not 男) else 'm' if 男 and (not 女) else None

def _所有格屬(T, 處, e):
    p = 處.strip().lower()
    人名們 = [k for k, v in T.名.items() if v[0] == e and v[1] == '人' and (not k.startswith('物:'))]
    if not 人名們:
        return False
    m = re.match("^([a-z]+)(?:'s|’s|') [a-z]", p)
    if m and m.group(1) not in ('it', 'that', 'this'):
        return m.group(1) in 人名們
    m = re.match('^(his|her|their) [a-z]', p)
    if not m:
        return False
    性 = _性別(人名們[0])
    return not (m.group(1) == 'her' and 性 == 'm' or (m.group(1) == 'his' and 性 == 'f'))
_述停 = {'a', 'an', 'the', 'be', 'is', 'are', 'was', 'were', 'been', 'do', 'does', 'did', 'have', 'has', 'had', 'of', 'in', 'on', 'at', 'to', 'there', 'he', 'she', 'they', 'it', 'his', 'her', 'their', 'its', 'them', 'exactly', 'that', 'which', 'now', 'how', 'many', 'much', 'and', 'percent', '%', 'all', 'those', 'these', 'this', 'will', 'would', 'can', 'about', 'only', 'just', 'also', 'then', 'altogether', 'total'}
_分數字 = {'half', 'third', 'thirds', 'quarter', 'quarters', 'fourth', 'fourths', 'fifth', 'fifths', 'sixth', 'sixths', 'seventh', 'sevenths', 'eighth', 'eighths', 'ninth', 'ninths', 'tenth', 'tenths', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'}

def _述字(句, 物名, 問=False):
    try:
        R = G.讀句(句.rstrip('?.'))
    except Exception:
        return frozenset()
    物字 = set(物名.lower().split()) | {_單頭名(物名)}
    out = set()
    for i_, r in enumerate(R):
        w = r['原字']
        低 = w.lower()
        原 = (r.get('原形') or 低).lower()
        if not re.fullmatch("[A-Za-z][A-Za-z\\-']*", w) or any((x_ in _分數字 for x_ in 低.split('-'))) or 低 in _述停 or (原 in _述停) or (低 in _分數字) or (w[:1].isupper() and i_ > 0) or (i_ == 0 and r['詞性'] not in ('v', '形') and w[:1].isupper() and (低 not in ('how',))):
            continue
        if 低 in 物字 or 原 in 物字 or _單頭名(低) in 物字:
            continue
        out.add('not' if 低 in ('not', "n't") else 原)
    return frozenset(out)
_另一半 = {'boy': 'girl', 'girl': 'boy', 'man': 'woman', 'woman': 'man', 'male': 'female', 'female': 'male', 'men': 'woman', 'women': 'man', 'adult': 'child', 'child': 'adult', 'kid': 'adult', 'children': 'adult'}

def _問部分(T, s):
    部 = getattr(T, '部', None)
    if not 部 or not re.match('^How many\\b', s) or re.search('\\b(?:more|fewer|less|than|each|every|per|average|times|twice|fraction|percent|left|remain|remaining|both|either)\\b|%', s):
        return None
    候 = []
    for p in 部:
        Wq = _述字(s, p['on'], 問=True)
        頭在 = bool(re.search('\\b' + re.escape(_單頭名(p['on'])) + '(?:s|es)?\\b|\\bof them\\b', s.lower())) or re.search('\\b' + re.escape(p['on'].split()[-1][:-1] if p['on'].endswith('y') else p['on'].split()[-1]), s.lower())
        Wq_ = Wq - {'not'}
        if 頭在 and (p['述'] - {'not'} <= Wq_ or (Wq_ and Wq_ <= p['述'])):
            候.append((len(p['述'] & Wq_), p, 'not' in Wq))
    if not 候 and len(部) == 1:
        p = 部[0]
        mX_ = re.match('^How many ([a-z]+)\\b', s)
        Xh_ = _單頭名(mX_.group(1)) if mX_ else ''
        述單_ = {_單頭名(w_) for w_ in p['述']}
        if Xh_ and _另一半.get(Xh_) in 述單_ and (Xh_ not in 述單_):
            if T.t != p['t']:
                raise Z.放棄('部分佔整體之後整體又變了，這版不寫')
            z_ = T.新()
            _枝('問句', '部分·問另一半（boys／girls 這種一對）')
            return [f'量 {z_} = ?', f"t{T.t} 比較({p['主體']}.{p['o']}@t{T.t}, {z_}, {p['o']}, 差 {p['y']})", f'問 {z_}']
    if not 候:
        return None
    候.sort(key=lambda x: -x[0])
    if len(候) >= 2 and 候[0][0] == 候[1][0] and (候[0][1] is not 候[1][1]):
        raise Z.放棄('問的是哪一部分對不出來（兩個都像）')
    _n, p, 否 = 候[0]
    if T.t != p['t']:
        raise Z.放棄('部分佔整體之後整體又變了，這版不寫')
    if 否 != ('not' in p['述']):
        z_ = T.新()
        _枝('問句', '部分·問其餘（整體去掉這一部分）')
        return [f'量 {z_} = ?', f"t{T.t} 比較({p['主體']}.{p['o']}@t{T.t}, {z_}, {p['o']}, 差 {p['y']})", f'問 {z_}']
    _枝('問句', '部分·問這一部分有幾個')
    return [f"問 {p['y']}"]

def _寫平分(T, s):
    m = _平分式.match(s)
    if not m or not (m.group('等') or re.search('same number', m.group('尾') or '')):
        return False
    if getattr(T, '分', None):
        raise Z.放棄('一題裡平分了兩次，這版不寫')
    o, on = T.物(m.group('X'))
    x = T.新(Fraction(m.group('N').replace(',', '')))
    y = T.新()
    T.行.append(f"量 {x.split('=')[0]} = {x.split('=')[1]}")
    T.行.append(f'量 {y} = ?')
    T.行.append(f"t0 比較({x.split('=')[0]}, {y}, {o}, 倍 {T.新(int(m.group('K')))})")
    主鍵_ = re.sub('^(?:the|a|an) ', '', m.group('S').lower())
    if 主鍵_ in T.名 and T.名[主鍵_][0] in T.持.get(on, []):
        T.t += 1
        _寫搬(T, T.名[主鍵_][0], '外', o, x.split('=')[0])
        _枝('平分', '分的人自己有帳 → 分出去的從他那裡少')
    T.分 = {'y': y, 'on': on, '份': _單頭名(m.group('Y')), '主': m.group('S'), 'K': int(m.group('K')), 'N': Fraction(m.group('N').replace(',', ''))}
    _枝('平分', 'N 個平均分成 K 份（總量＝K × 每份）')
    return True
_平分指 = '(?:all |all of )?(?P<指>the rest(?: of (?:them|(?:the|those|her|his|their) (?P<X0>[a-z][a-z \\-]*?)))?|(?:the|her|his|their) (?:remaining|other|leftover) (?P<X1>[a-z][a-z \\-]*?)|the others|the remainder|(?:the|those|her|his|their) (?P<X2>[a-z][a-z \\-]*?)|them all|them|everything(?: in the [a-z]+)?)'
_平分餘式 = re.compile(f"^(?P<S>[A-Z][A-Za-z' ]*?) (?:then |also |next )?(?P<V>{_平分動}) {_平分指} (?:{_平分副} (?:among|between|into|in|onto|on|across|to)|(?:among|between|into|in|onto|on|across|to) equal(?:ly)?) (?P<K>\\d+) (?P<Y>[a-z][a-z \\-]*?)(?P<尾>(?:{_平分尾})*)\\.?$")
_平分餘被 = re.compile(f'^(?P<指>The rest(?: of (?:them|the (?P<X0>[a-z][a-z \\-]*?)))?|The (?:remaining|other|leftover) (?P<X1>[a-z][a-z \\-]*?)|The others|(?:All (?:of )?the|The) (?P<X2>[a-z][a-z \\-]*?)(?: from (?:both|the two|all (?:the|three|four)) [a-z]+)?) (?:are|were|is|was|get|got) (?:then )?(?:{_平分動}) (?:equally|evenly|in equal numbers) (?:among|between|into|in|onto|on|across|to) (?P<K>\\d+) (?P<Y>[a-z][a-z \\-]*?)(?P<尾>(?:{_平分尾})*)\\.?$')

def _寫平分餘(T, s):
    m = _平分餘式.match(s)
    被 = None
    if not m:
        被 = _平分餘被.match(s)
        m = 被
    if not m:
        return False
    if getattr(T, '分', None):
        raise Z.放棄('一題裡平分了兩次，這版不寫')
    X = m.group('X0') or m.group('X1') or m.group('X2')
    if X:
        格 = _找(T, X)
    else:
        種 = [k for k in T.持 if k not in getattr(T, '活', {})]
        if len(種) != 1:
            raise Z.放棄('平分「剩下的」：帳上不只一種東西，不知道分的是哪一種')
        格 = [(e, T.名['物:' + 種[0]][0]) for e in T.持[種[0]]]
    if not 格 or len({o for _a, o in 格}) != 1:
        raise Z.放棄('平分「現在有的」：帳上找不到這個東西（或不只一種）')
    if not 被:
        主鍵_ = re.sub('^(?:the|a|an) ', '', m.group('S').lower())
        主體_ = T.名[主鍵_][0] if 主鍵_ in T.名 else T.末主 if m.group('S') in ('He', 'She') else None
        if 主體_ and any((a == 主體_ for a, _o in 格)):
            格 = [(a, o) for a, o in 格 if a == 主體_]
    o = 格[0][1]
    on = next((k[2:] for k, v in T.名.items() if k.startswith('物:') and v[0] == o))
    y = T.新()
    T.行.append(f'量 {y} = ?')
    前 = T.t
    T.t += 1
    if len(格) == 1:
        T.行.append(f"t{T.t} 比較({格[0][0]}.{o}@t{前}, {y}, {o}, 倍 {T.新(int(m.group('K')))})")
    else:
        z = T.新()
        T.行.append(f't{前} 加總({z}=?, ' + ', '.join((f'{a}.{o}' for a, o in 格)) + ')')
        T.行.append(f"t{T.t} 比較({z}, {y}, {o}, 倍 {T.新(int(m.group('K')))})")
    T.分 = {'y': y, 'on': on, '份': _單頭名(m.group('Y')), '主': m.group('S') if not 被 else '', 'K': int(m.group('K')), 'N': None}
    _枝('平分', '現在有的平均分成 K 份（那一格＝K × 每份）')
    return True

def _問平分(T, s):
    分 = getattr(T, '分', None)
    if not 分:
        return None
    m = re.match('^How many (?P<X>[a-z][a-z \\-]*? )?(?:does|do|did|will|would|should|can) (?:each|every) (?P<Y>[a-z][a-z \\-]*?) (?:get|receive|have|hold|contain)\\?$', s) or re.match('^How many (?P<X>[a-z][a-z \\-]*? )?(?:go|goes|went|are|were|will go|will be|fit|should go)(?: (?:packed|put|placed|sorted|poured|dealt|set))? (?:in|into|on|onto|to|at) (?:each|every|one) (?P<Y>[a-z][a-z \\-]*?)\\?$', s) or re.match('^How many (?P<X>[a-z][a-z \\-]*? )?(?:does|did|will|should) (?:[A-Z][a-z]+|he|she|they|it|the [a-z]+) (?:put|place|pour|pack|give|deal|hand)(?: (?:in|into|on|onto|to))? (?:each|every) (?P<Y>[a-z][a-z \\-]*?)\\?$', s)
    if not m:
        return None
    if 分.get('後事'):
        raise Z.放棄('平分之後還有別的事，每份幾個這版不寫：' + 分['後事'][:40])
    if _單頭名(m.group('Y')) != 分['份']:
        raise Z.放棄('問每份幾個：問的份跟平分的份對不上：' + m.group('Y'))
    if m.group('X') and _單頭名(m.group('X')) not in (分['on'].split()[-1], 分['on'].split()[0]):
        raise Z.放棄('問每份幾個：問的東西跟平分的東西對不上：' + m.group('X').strip())
    if 分['N'] is not None and 分['N'] % 分['K'] != 0:
        raise Z.放棄('平分不整除（有餘數的這版不寫）')
    _枝('問句', '平分·每份幾個')
    return [f"問 {分['y']}"]

def _寫(T, s):
    if re.search('\\b(?:the same (?:number|amount)(?: of [a-z ]+?)? as|(?<!times )(?<!twice )(?<!half )(?:has|have|had|owns?|owned) as (?:many|much) [a-z ]+? as)\\b', s):
        raise Z.放棄('同量關係（the same number of … as 甲）樹還不會讀')
    if re.match('^(?:From|Of|Out of) (?:her|his|their|the|those|these) (?:remaining|leftover|rest of (?:the|her|his|their)) [a-z][a-z \\-]*\\.?$', s):
        T.剩標 = True
        return
    if _寫平分(T, s):
        return
    if _寫平分餘(T, s):
        return
    m其餘_ = re.match('^(?:And |and )?(?:The|All the|the|all the) (?:rest|others|other ones|remaining ones|remainder)(?: of (?:them|the [a-z ]+?))? (?:are|were|is|was|have|had|has) (?P<P>[a-z][a-z \\-]*?)\\.?$', s)
    if m其餘_ and len(getattr(T, '部', [])) == 1 and (T.部[0]['t'] == T.t):
        p_ = T.部[0]
        述_ = _述字('They are ' + m其餘_.group('P'), p_['on'])
        if 述_:
            z_ = T.新()
            T.行.append(f'量 {z_} = ?')
            T.行.append(f"t{T.t} 比較({p_['主體']}.{p_['o']}@t{T.t}, {z_}, {p_['o']}, 差 {p_['y']})")
            T.部.append({'y': z_, '述': 述_, '主體': p_['主體'], 'o': p_['o'], 'on': p_['on'], 't': T.t, 'f': 1 - p_['f'], '其餘': True})
            _枝('部分', '其餘的是這樣的（整體去掉前面那一部分）')
            return
    if getattr(T, '分', None) and _分完式.match(s):
        _枝('平分', '交代全部分完（同一件事再說一次）')
        return
    if getattr(T, '分', None):
        T.分['後事'] = s
    m費 = re.match('^(?:The |A |An )?[A-Za-z ]+? (?:adds?|added|charges?|charged|includes?|included) (?:a|an|one)(?: single| flat| one-time| fixed)? \\$(\\d[\\d.]*) ([a-z]+ )?(?:fee|charge|tip|surcharge)\\b[^$]*$', s) or re.match('^(?:There is|There was) (?:a|an)(?: single| flat| one-time| fixed)? \\$(\\d[\\d.]*) ([a-z]+ )?(?:fee|charge|surcharge)\\b[^$]*$', s)
    if m費 and getattr(T, '買', None) and (len({b_['e'] for b_ in T.買}) == 1):
        T.買.append({'e': T.買[-1]['e'], '總': Fraction(m費.group(1)), '向': '花'})
        _枝('交易', '一次性的費用')
        return
    import 省略還原 as _還屬
    m屬比_ = _還屬.屬性比式.match(s)
    if m屬比_:

        def _單頭_(w_):
            w_ = w_.split()[-1]
            return w_[:-1] if w_.endswith('s') and (not w_.endswith('ss')) else w_
        E_ = m屬比_.group('E') or m屬比_.group('E2')
        基們_ = [e_ for e_ in T.每 if _單頭_(e_['A']) == _單頭_(m屬比_.group('A')) and _單頭_(e_['B']) == _單頭_(E_)]
        if len(基們_) != 1:
            raise Z.放棄('個體的屬性比較：對照的那種個體每個有幾個還不知道：' + m屬比_.group('A'))
        基_ = 基們_[0]
        if not isinstance(基_['N'], str):
            if m屬比_.group('D') and m屬比_.group('向') != 'more' and (Fraction(m屬比_.group('D').replace(',', '')) >= 基_['N']):
                raise Z.放棄('個體的屬性比較：少掉的比原本的還多')
            x基_ = T.新(基_['N'])
            T.行.append(f"量 {x基_.split('=')[0]} = {x基_.split('=')[1]}")
            基_['N'] = x基_.split('=')[0]
        y屬_ = T.新()
        T.行.append(f'量 {y屬_} = ?')
        o屬_ = T.物(E_)[0]
        if m屬比_.group('K'):
            k_ = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3}.get(m屬比_.group('K')) or int(m屬比_.group('K').split()[0])
            T.行.append(f"t0 比較({y屬_}, {基_['N']}, {o屬_}, 倍 {T.新(k_)})")
        else:
            d_ = T.新(Fraction(m屬比_.group('D').replace(',', '')))
            T.行.append(f"t0 比較({y屬_}, {基_['N']}, {o屬_}, 差 {d_})" if m屬比_.group('向') == 'more' else f"t0 比較({基_['N']}, {y屬_}, {o屬_}, 差 {d_})")
        T.每.append({'A': Z._物(m屬比_.group('B')), 'B': Z._物(E_), 'N': y屬_, 'B全': T.物(E_)[1]})
        _枝('換算', '每 A 有的 B 跟另一種個體比（每份量是未知數）')
        T.末物 = Z._物(E_)
        return
    m總價_ = re.match('^(?P<N>\\d+) (?P<X>[a-z][a-z \\-]*?) costs? \\$(?P<T>\\d[\\d.]*) in total\\.?$', s)
    m價比_ = re.match('^(?:A|An|One|Each|The|Every) (?P<X>[a-z][a-z \\-]*?) costs? \\$(?P<D>\\d[\\d.]*) (?P<向>more|less) than (?:a|an|one|each|the|every) (?P<Y>[a-z][a-z \\-]*?)\\.?$', s)
    if m總價_ or m價比_:
        if not hasattr(T, '價'):
            T.價, T.買 = ({}, [])
        單_ = T.物('unit')[0]
        y價_ = T.新()
        if m總價_:
            x總_ = T.新(Fraction(m總價_.group('T')))
            T.行.append(f"量 {x總_.split('=')[0]} = {x總_.split('=')[1]}")
            T.行.append(f'量 {y價_} = ?')
            T.行.append(f"t0 比較({x總_.split('=')[0]}, {y價_}, {單_}, 倍 {int(m總價_.group('N'))})")
            T.價[_價名(T, m總價_.group('X'))] = y價_
            _枝('交易', '價格·總價和個數（單價是未知數）')
        else:
            乙名_ = _價名(T, m價比_.group('Y'))
            p乙_ = _價(T, 乙名_)
            T.價被比 = getattr(T, '價被比', set()) | {乙名_} | {k_ for k_ in T.價 if k_.split()[-1] == 乙名_.split()[-1]}
            if p乙_ is None:
                raise Z.放棄('價格跟價格比：對照的東西還沒有價錢：' + m價比_.group('Y'))
            if not isinstance(p乙_, str):
                x乙_ = T.新(p乙_)
                T.行.append(f"量 {x乙_.split('=')[0]} = {x乙_.split('=')[1]}")
                p乙_ = x乙_.split('=')[0]
            T.行.append(f'量 {y價_} = ?')
            k差_ = T.新(Fraction(m價比_.group('D')))
            T.行.append(f't0 比較({y價_}, {p乙_}, {單_}, 差 {k差_})' if m價比_.group('向') == 'more' else f't0 比較({p乙_}, {y價_}, {單_}, 差 {k差_})')
            T.價[_價名(T, m價比_.group('X'))] = y價_
            T.價比讀了 = getattr(T, '價比讀了', 0) + 1
            _枝('交易', '價格·跟另一個價格比（單價是未知數）')
        return
    s = re.sub('^((?!(?:She|He|They|It|We|You)\\b)[A-Z][a-z]+) (?:then|also|later|next|finally|soon|afterwards|subsequently) (?=[a-z]+(?:s|ed|t|ve|de|ld|ok|ought|ound|ave|ot)\\b)', '\\1 ', s)
    m合_ = re.match('^(?P<L>[A-Z][a-z]+(?: [A-Z][a-z]+)?(?:, [A-Z][a-z]+(?: [A-Z][a-z]+)?)*,? and [A-Z][a-z]+(?: [A-Z][a-z]+)?) (?:have|had|own|owned|hold|held) (?P<頭>a total of |a combined total of |a combined )?(?P<N>\\d[\\d,]*) (?P<X>[a-z][a-z \\-]*?)(?P<尾> in total| altogether| together| combined| in all| between them)?\\.?$', s)
    if m合_ and (m合_.group('頭') or m合_.group('尾')):
        名合_ = [x_.strip() for x_ in re.split(',? and |, ', m合_.group('L')) if x_.strip()]
        o合_, on合_ = T.物(m合_.group('X'))
        格合_ = []
        for 名_ in 名合_:
            e合_ = T.體(名_)
            T.記持(on合_, e合_)
            格合_.append(f'{e合_}.{o合_}')
        T.行.append(f"t0 加總({T.新(Z._數(m合_.group('N')))}, " + ', '.join(格合_) + ')')
        _枝('量', '合計的事實（幾個人加起來有 N）')
        return
    s = re.sub('^(.+?) (?:is|are|was|were) left with (\\d)', '\\1 has \\2', s)
    s = re.sub('^((?:[A-Z][a-z]+|He|She|They) (?:now |still )?(?:has|have|had) (?:only )?\\d[\\d,.]* [a-z][a-z \\-]*?) (?:left|remaining|left over)\\.?$', '\\1.', s)
    if '$' in s:
        s = re.sub('^(?:At|In|On) (?:the|a|an) [a-z]+(?: [a-z]+)?, (?=(?:a|an|the|each|every|one) )', '', s)
        s = s[:1].upper() + s[1:]
    低 = s.lower()
    if not re.search('\\d|\\b' + _字.選('樹·數量字') + '\\b', 低):
        if re.search('\\b(?:double|triple)\\b', 低):
            raise Z.放棄('倍數詞沒有數字：' + s[:50])
        m不定_ = re.match('^(?P<S>[A-Z][a-z]+) (?:has|had|have|owns?|owned|(?:starts?|started|begins?|began) (?:out )?with|got|collected) (?:some|several|a few|many|a lot of|lots of|a number of|a bunch of|a handful of|a couple of) (?P<O>[a-z][a-z ]*?[a-z])(?: (?:in|at|on|from) (?:the|his|her|a|an) [a-z ]+)?\\.?$', s)
        if m不定_:
            e_ = T.體(m不定_.group('S'))
            o_, on_ = T.物(m不定_.group('O'))
            y_ = T.新()
            T.行.append(f'量 {y_} = ?')
            T.行.append(f't0 量({e_}, {o_}, {y_})')
            T.記持(on_, e_)
            _枝('量', '有、但沒說多少（寫成未知數）')
            return
        m全_ = re.match('^(?:All(?: of)? (?:the |of the )?|The entire |The whole )(?P<O>[a-z][a-z ]*?) (?:from|in|inside) (?:the |a |an )?(?P<A>[a-z]+(?: [a-z]+)?) (?:is|are|was|were|gets?|got) (?:then )?(?:poured|moved|transferred|emptied|put|placed|dumped|tipped|added|combined) (?:into|to|in|onto|with) (?:the |a |an )?(?P<B>[a-z]+(?: [a-z]+)?)\\b', s) or re.match('^(?:[A-Z][a-z]+|He|She|They) (?:then )?(?:pours?|poured|moves?|moved|transfers?|transferred|empties|emptied|puts?|dumps?|dumped|tips?|tipped) (?:all(?: of)? (?:the )?|the entire |the whole )(?P<O>[a-z][a-z ]*?) (?:from|in|inside) (?:the |a |an )?(?P<A>[a-z]+(?: [a-z]+)?) (?:into|to|in|onto) (?:the |a |an )?(?P<B>[a-z]+(?: [a-z]+)?)\\b', s)
        if m全_:
            甲_ = T.名.get(m全_.group('A').lower()) or T.名.get(m全_.group('A').lower().split()[-1])
            乙_ = T.名.get(m全_.group('B').lower()) or T.名.get(m全_.group('B').lower().split()[0])
            頭全_ = m全_.group('O').split()[-1]
            候全_ = [k_ for k_, hs_ in T.持.items() if 甲_ and 甲_[0] in hs_ and (k_ == m全_.group('O') or 頭全_ in k_.split() or 頭全_.rstrip('s') in k_.split())]
            if not 甲_ or not 乙_ or len(候全_) != 1 or (甲_[0] == 乙_[0]):
                raise Z.放棄('全部移過去：來源或目的不在帳上：' + s[:50])
            on全_ = 候全_[0]
            o全_ = T.名['物:' + on全_][0]
            y全_ = T.新()
            前全_ = T.t
            T.t += 1
            T.行.append(f'量 {y全_} = ?')
            T.行.append(f't{T.t} 比較({甲_[0]}.{o全_}@t{前全_}, {y全_}, {o全_}, 倍 1)')
            _寫搬(T, 甲_[0], 乙_[0], o全_, y全_)
            T.記持(on全_, 乙_[0])
            _枝('事件', '全部移過去（整格搬到另一個容器）')
            return
        if re.search('\\b(?:some|several|a few|many|a lot of|lots of|a number of|an unknown number of|a bunch of|a handful of|numerous|plenty of|a bit of|a little)\\b(?! (?:time|times|day|days|years?|people say|of the time)\\b)', 低) and (not re.match('^(?:there (?:is|are|was|were) |it (?:is|was) )?(?:some|many) (?:people|friends|kids|children|students) (?:think|say|believe|like)\\b', 低)):
            片們_ = [p_.strip() for p_ in re.split(',\\s*(?:and )?| and (?=some\\b|many\\b|several\\b)', 低.rstrip('.')) if p_.strip()]
            if not all((re.match('^(?:some|many|several|a few)(?: of the [a-z ]+?)? (?:had|have|has) an? [a-z]', p_) for p_ in 片們_)):
                量詞們_ = re.findall('\\b(?:some|several|a few|many|a lot of|lots of|a number of|an unknown number of|a bunch of|a handful of|numerous|plenty of)\\b', s, flags=re.I)
                if len(量詞們_) != 1 or getattr(T, '_在未知', False):
                    raise Z.放棄('有量詞、沒說多少：' + s[:50])
                import copy as _copy
                記號_ = '987651'
                新u_ = re.sub('\\b(?:some|several|a few|many|a lot of|lots of|a number of|an unknown number of|a bunch of|a handful of|numerous|plenty of)\\b(?: of(?= the\\b))?', 記號_, s, count=1, flags=re.I)
                新u_ = 新u_[:1].upper() + 新u_[1:]
                存_ = {k_: _copy.deepcopy(v_) for k_, v_ in T.__dict__.items()}
                n0_ = len(T.行)
                T._在未知 = True
                try:
                    _寫(T, 新u_)
                    新列_ = T.行[n0_:]
                    沾_ = repr([getattr(T, k_, None) for k_ in ('價', '買', '每', '率', '調', '付')])
                    if sum((L_.count(記號_) for L_ in 新列_)) != 1 or 記號_ in 沾_ or 記號_ in ' '.join(T.行[:n0_]):
                        raise Z.放棄('有量詞、沒說多少（寫不成一個未知數）：' + s[:40])
                except Exception:
                    T.__dict__.clear()
                    T.__dict__.update(存_)
                    raise Z.放棄('有量詞、沒說多少：' + s[:50])
                T._在未知 = False
                for k_ in range(n0_, len(T.行)):
                    m記_ = re.search('\\bx(\\d+)=' + 記號_ + '\\b', T.行[k_])
                    if m記_:
                        T.行[k_] = T.行[k_].replace(m記_.group(0), 'x' + m記_.group(1)) + '        # 【未知量】題目有說、沒說多少'
                        T.行.insert(k_, f'量 x{m記_.group(1)} = ?')
                        break
                _枝('量', '事件的量沒說多少（寫成未知數）')
                return
        if re.search('\\b(?!(?:at|in|on|to|from|for|with|by|of|into|onto|near|during|after|before|around|through|over|under|and|or|but)\\b)[a-z]+ (?:the|those|these|them|it)\\b', 低):
            if not hasattr(T, '無數句'):
                T.無數句 = []
            T.無數句.append(s)
        return
    m每首 = re.match('^(?:Every|Each) (?P<U>day|week|month|year|hour|morning|night|weekday)(?: for (?P<M>\\d+) (?P<U2>days|weeks|months|years|hours))?,? (?P<R>(?:[A-Z][a-z]+|he|she|they|the [a-z]+) .+?)\\.?$', s)
    if m每首 and re.search('\\d', m每首.group('R')):
        R_ = m每首.group('R')
        s = R_[:1].upper() + R_[1:] + f" every {m每首.group('U')}" + (f" for {m每首.group('M')} {m每首.group('U2')}" if m每首.group('M') else '') + '.'
        _枝('率', '句首的 Every day (for N days) 搬到句尾')
    s = re.sub('^(?:Another|An additional|An extra|An other) (?=\\d)', '', s)
    s2_ = re.sub('^(?:Yesterday|Today|Tomorrow|Then|Later|Next|Finally|Also|Now|Afterwards|After that|One day|Last (?:year|week|month|night)|This (?:year|week|month|morning)),? (?=[A-Z])', '', s)
    if s2_ != s:
        s = s2_
    if not hasattr(T, '調'):
        T.調, T.付 = ([], None)
    數們 = re.findall('\\$?\\d[\\d,]*(?:\\.\\d+)?%?', s)
    if len(數們) == 1 and 數們[0].endswith('%') and (not re.search('\\b(?:of the|of his|of her|of their|more|less|fewer)\\b', 低)):
        n_ = Fraction(數們[0][:-1])
        if re.search('\\b(?:discount|off|sale|coupon|markdown)\\b', 低):
            _枝('交易', '折扣')
            T.調.append(('折扣', 1 - n_ / 100))
            return
        if re.search('\\b(?:tax|taxes|fee|fees)\\b', 低) and re.search('\\b(?:deducted|withheld|taken out|taken off|goes to|go to|removed|subtracted|pays? .* in tax)\\b', 低):
            T.調.append(('扣稅', 1 - n_ / 100))
            _枝('交易', '扣稅（從收入扣）')
            return
        if re.search('\\b(?:tax|tip|gratuity|fee|surcharge)\\b', 低):
            _枝('交易', '稅／小費')
            T.調.append(('加成', 1 + n_ / 100))
            return
    m指 = re.match("^(?:[A-Z][a-z' ]*?, )?(?P<S>[A-Z][a-z]+|He|She|They) (?P<V>[a-z]+) (?P<K>twice|thrice|half|double|triple|\\d+(?:\\.\\d+)? times) (?:that|this) (?:distance|amount|number|many|much|far|long)(?: of [a-z ]+)?(?: (?:on|in|at|the next|for) [A-Za-z ]+)?\\.?$", s)
    if m指 and getattr(T, '末事', None):
        參 = T.末事
        try:
            import 英文讀解 as _ER
            動_ = _ER._lem(m指.group('V'))
        except Exception:
            動_ = m指.group('V')
        if 動_ == 參['動']:
            k = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3, 'half': Fraction(1, 2)}.get(m指.group('K')) or Fraction(m指.group('K').split()[0])
            S_ = m指.group('S')
            e_ = T.末主 if S_ in ('He', 'She', 'They') and T.末主 else T.體(S_, '人')
            _枝('比較', '指前量（twice that amount）')
            _事比(T, e_, 動_, 參, {'型': '倍', '值': str(k)})
            return
    屬行 = _屬性(T, s)
    if 屬行:
        return
    if re.search('\\b(?:cause|causes|caused|make|makes|made|let|lets|force|forces|forced) \\d+(?:\\.\\d+)? [a-z\\- ]+? to [a-z]+\\b', s):
        _守('使役句（X 讓 N 個 Y 去…）：主詞不是持有者', s[:50])
    if re.search('\\b\\d+(?:\\.\\d+)? (?:inch|inches|feet|foot|ft|yards?|meters?|metres?|cm|centimeters?|miles?|km) by \\d+(?:\\.\\d+)? (?:inch|inches|feet|foot|ft|yards?|meters?|metres?|cm|centimeters?|miles?|km)\\b', s):
        _守('長 × 寬（N 單位 by M 單位）是尺寸，不是兩筆持有', s[:50])
    if re.search('\\bfor each of (?:her|his|their|my|our|the|these|those)\\b', s):
        _守('for each of … 的份數沒寫在這句，這版不寫', s[:50])
    if re.search('\\b\\d+(?:\\.\\d+)? [a-z]+s and (?!\\d)(?!(?:a|an|the|one|some|his|her|their|\\$)\\b)[a-z]+s\\b', s) and (not re.search('\\b(?:and|or) \\d', s)):
        _守('N 個 X and Y：一個數字管兩種東西（合計還是各自不明）', s[:50])
    s = re.sub('^One (?=[a-z]+ (?:holds|contains|has|carries|weighs|costs) \\d)', 'Each ', s)
    m換 = re.match('^' + _字.選('樹·每個主詞') + ' (?P<A>[a-z][a-z\\-]*(?: of [a-z\\-]+(?: [a-z\\-]+)?|(?: [a-z][a-z\\-]*)?)) ' + _字.選('樹·用量動詞') + ' (?P<N>\\d+(?:\\.\\d+)?) (?P<B>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)\\.?$', s) or re.match('^(?:It takes|It took|[A-Z][a-z]+ (?:needs?|uses?|needed|used)|He (?:needs?|uses?)|She (?:needs?|uses?)|They (?:need|use)) (?P<N>\\d+(?:\\.\\d+)?) (?P<B>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:to make|to bake|to build|to produce|to fill|for|per|in) (?:a|an|one|each|every) (?P<A>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)\\.?$', s)
    m換3 = re.match('^(?:There (?:are|were|is) )?(?P<N>\\d+(?:\\.\\d+)?) (?P<B>NP) (?:are |is |come |go |fit )?(?:(?:in|inside|on|for|per|to) (?:each|every)|(?:per|to) (?:a|one)) (?P<A>NP)\\.?$'.replace('NP', '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?'), s)
    耗料_ = bool(m換)
    if m換3 and (not m換):
        m換 = m換3
    m換限 = re.match("^(?P<O>[A-Z][a-z]+)'s (?P<A>NP0) each have (?P<N>\\d+(?:\\.\\d+)?) (?P<B>NP0)\\.?$".replace('NP0', '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?'), s)
    if m換限:
        T.帶形, _帶 = (False, T.帶形)
        T.每.append({'A': Z._物(m換限.group('A')), 'A全': _全名(m換限.group('A')), 'B': Z._物(m換限.group('B')), 'N': Fraction(m換限.group('N')), '限': T.體(m換限.group('O'), '人')})
        T.帶形 = _帶
        _枝('換算', '每 A 有 N B（只屬於某個人的）')
        return
    m換2 = re.match('^(?:[A-Z][a-z]+|He|She|They|One can|You can) (?:can )?(?:makes?|bakes?|builds?|produces?|gets?|fills?) (?P<N>\\d+(?:\\.\\d+)?) (?P<B>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:using|from|with|out of|per|for every|for each) (?:a|an|one|each|every) (?P<A>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)\\.?$', s)
    if m換 and re.match('^(?:A|An|One) ', s) and (not (' of ' in m換.group('A') and m換.group('A').split(' of ')[0].split()[-1] in _容器詞)) and re.search('^\\S+ ' + re.escape(m換.group('A')) + ' (?:contains?|holds?|gives?|makes?|takes?|produces?|yields?|weighs?) ', s):
        m換 = None
    for mm_ in (m換, m換2):
        if mm_ and 每當事件[0] and re.search('\\b(?:used|needed|gets?|got) \\d', s) and re.search('\\b(?:for|from) (?:a|an|one) ', s):
            continue
        if mm_ and mm_.group('A').split()[-1] not in _時詞 and (mm_.group('B').split()[-1].rstrip('s') not in _時詞 | {'dollar', 'cent'}):
            T.帶形, _帶 = (False, T.帶形)
            T.每.append({'A': Z._物(mm_.group('A').split(' of ')[0]), 'A全': _全名(mm_.group('A').split(' of ')[0]), 'B': Z._物(mm_.group('B')), 'N': Fraction(mm_.group('N')), '耗': bool(mm_ is m換 and 耗料_)})
            T.帶形 = _帶
            _枝('換算', '每 A 用／需要 N B（原料）' if mm_ is m換 else '一個 B 可以做 N 個 A')
            return
    m價 = re.match('^The (?:regular |normal |original |usual |retail )?(?:price|cost) of (?:a|an|each|one|the) (?P<X>[a-z][a-z\\- ]*?) (?:is|was) \\$(?P<N>\\d+(?:\\.\\d+)?)\\.?$', s) or re.match('^(?:A|An|Each|One) (?P<X>pounds?|ounces?|oz|lbs?|kg|kilograms?|grams?|liters?|litres?|gallons?|quarts?|pints?|cups?|ml|milliliters?|feet|foot|inch|inches|yards?|meters?|miles?|km|kilometers?|tons?|acres?) of [a-z ]+? (?:costs?|is|sells for) \\$(?P<N>\\d+(?:\\.\\d+)?)\\.?$', s)
    if m價:
        if not hasattr(T, '價'):
            T.價, T.買 = ({}, [])
        T.價[_價名(T, m價.group('X'))] = Fraction(m價.group('N'))
        _枝('交易', '價格是物的屬性')
        return
    m價2 = re.match('^(?:The|A|An|Each|One|Every) (?P<X>NP) (?:costs?|cost|sells? for|is priced at|are priced at|is|are|was|were) \\$(?P<N>\\d*(?:\\.\\d+)?)(?: each| apiece)?\\.?$'.replace('NP', '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,3}'), s) or re.match('^(?:[A-Z][a-z]+|He|She|They|The [a-z]+) (?:pays?|paid|charges?|charged) \\$(?P<N>\\d*(?:\\.\\d+)?) (?:for each|per|for every|for one|for a|for an) (?P<X>NP)\\.?$'.replace('NP', '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,3}'), s)
    m價3 = re.match('^(?:[A-Z][a-z]+|He|She|They|The [a-z]+) (?:pays?|paid|charges?|charged) (?P<N>\\d+) cents (?:for each|per|for every|for one|for a|for an) (?P<X>NP)\\.?$'.replace('NP', '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,3}'), s)
    if m價2 and m價2.group('N') or m價3:
        if not hasattr(T, '價'):
            T.價, T.買 = ({}, [])
        mm_ = m價2 if m價2 and m價2.group('N') else m價3
        T.帶形, _帶 = (True, T.帶形)
        T.價[_價名(T, mm_.group('X'))] = Fraction(mm_.group('N')) / (100 if mm_ is m價3 else 1)
        T.帶形 = _帶
        _枝('交易', '價格是物的屬性')
        return
    m它 = re.match('^(?:They|It|Each|Each one|Each of them|[A-Z][a-z]+(?= (?:sell|cost) )) (?:sells?|costs?|cost|sold|is|are|was|were)(?: for| priced at)? \\$(?P<N>\\d+(?:\\.\\d+)?)(?: each| apiece)?\\.?$', s)
    if m它 and getattr(T, '買', None) and [b for b in T.買 if b.get('p') is None and '總' not in b and b.get('on')]:
        缺價_ = [b for b in T.買 if b.get('p') is None and '總' not in b and b.get('on') and (b['on'] not in T.價)]
        if len({b['on'] for b in 缺價_}) > 1:
            raise Z.放棄('They cost $N：前面有好幾種還沒價錢的東西，不知道指哪一種')
        for b in 缺價_:
            T.價[b['on']] = Fraction(m它.group('N'))
        _枝('交易', '價格·代名詞指前面買的')
        return
    mp = re.match('^(?P<S>[A-Z][a-z]+|He|She|They) (?:paid|pays|pay) (?:the [a-z]+ )?with (?:a |an |(?P<K>two|three|four|five|six|[2-6]) )?\\$(?P<N>\\d+(?:\\.\\d+)?)(?: bills?)?\\.?$', s) or re.match('^(?P<S>[A-Z][a-z]+|He|She|They) (?:gave|gives|hands|handed) the ' + (__import__('字表').節rx('識字·收錢的人') or '(?:cashier|clerk|seller|waiter|shopkeeper|store)') + ' (?:a |an |(?P<K>two|three|four|five|six|[2-6]) )?\\$(?P<N>\\d+(?:\\.\\d+)?)(?: bills?)?\\.?$', s)
    if mp:
        _枝('交易', '付款')
        T.付 = Fraction(mp.group('N'))
        T.付張 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6}.get(mp.group('K'))
        return
    s_ = s
    s = re.sub('\\b(?:wants?|needs?|plans?|decides?|decided|wanted|needed|would like|is going|are going|has|have|had|goes|went) to (buy|purchase|order)\\b', lambda m: m.group(1) + 's', s)
    if s != s_:
        _枝('交易', '打算買＝買')
    低 = s.lower()
    if _意圖.search(s):
        _守('意圖／條件／平均這版不寫', s[:50])
    s = re.sub('(\\d) (pounds?|ounces?|oz|lbs?|kg|kilograms?|grams?|liters?|litres?|gallons?|quarts?|pints?|cups?|ml|milliliters?|feet|foot|inch|inches|yards?|meters?|miles?|km|kilometers?|tons?|acres?) of (?:the |his |her |their )?([a-z]+(?: (?!into\\b|in\\b|on\\b|at\\b|from\\b|to\\b|for\\b|with\\b|and\\b|each\\b|per\\b|every\\b|than\\b|as\\b|that\\b|which\\b|left\\b|a\\b|an\\b|the\\b|is\\b|are\\b|was\\b|were\\b|over\\b|while\\b|when\\b|before\\b|after\\b|today\\b|yesterday\\b)[a-z]+)?)\\b(?! of)', lambda m_: f'{m_.group(1)} {m_.group(3)} {m_.group(2)}' if m_.group(3).split()[0] not in ('it', 'them', 'that', 'this', 'which', 'each', 'every', 'a', 'an') else m_.group(0), s)
    s = re.sub('(\\d) (packs?|packets?|packages?|boxes|box|bags?|crates?|cases?|cartons?|baskets?|bushels?|loads?|truckloads?|jars?|bottles?|cans?|trays?|sets?|pairs?|bundles?|bunches|bunch|rows?|stacks?|piles?|batches|batch|groups?|teams?|shelves|shelf|cages?|tanks?|buckets?|barrels?|sacks?|containers?|tubs?|racks?|decks?|rolls?|reams?|bags) of (?:the |his |her |their )?[a-z]+(?: (?!into\\b|in\\b|on\\b|at\\b|from\\b|to\\b|for\\b|with\\b|and\\b|each\\b|per\\b|every\\b|than\\b|as\\b|that\\b|which\\b|left\\b)[a-z]+)?\\b(?! each| per| in each)', '\\1 \\2', s)
    if re.search('\\b(?:leaves?|left|ends? up|walks? away|went home|goes home) with (?:only |just |about )?\\$', s):
        _守('「leaves with $N」是剩下的錢（結果／約束），不是買賣的價格，這版不寫', s[:50])
    s = re.sub("^(?P<own>[A-Z][a-z]+)['’]s (?P<n>[a-z]+(?: [a-z]+)?) (?P<v>has|have|had|is|was|are|were|gave|gives|paid|pays|bought|buys|sold|sells|ate|eats|took|takes|found|finds|made|makes|brought|brings|saved|saves|earned|earns|spent|spends|read|reads)\\b", lambda m: f"The {m.group('n')} of {m.group('own')} {m.group('v')}", s)
    主, 動原, 動字, 格們, 殘 = 取格(s)
    動位_ = len(主.split()) if 主 else None
    if 主 and (re.search("\\b(?:where|who|which|after|before|when|and their|to)\\b|'ve|'ll|\\$", 主, re.I) or re.match('^(?:he|she|they|it|we|you)$', 主)):
        _守('主詞不像一個主體', 主[:30])
    if re.search('\\b\\d+/\\d+\\b(?! of\\b)', s) and (not any((g['類'] == '分' for g in 格們 or []))):
        raise Z.放棄('分數後面沒有 of（不知道是誰的幾分之幾）：' + s[:40])
    if re.search('\\b(?:into|among|amongst|between) (?:the |his |her |their )?\\d+\\b|\\b(?:to|for|with) (?:the|his|her|their) \\d+\\b', s):
        _守('數字在介系詞片語裡（分給幾個／分成幾份）', s[:50])
    if re.search('\\b\\d+(?:\\.\\d+)? ?- ?(?:pound|foot|feet|inch|page|hour|minute|day|week|month|year|mile|gallon|liter|ounce|piece|pack|story|person|seat|kilogram|gram|meter|kilometer|dollar|cent|word|point|level|question|member|slice|quart|acre|yard|ton|kg|lb|oz|ml|cm|mm|km)s?\\b', s):
        _守('數字當形容詞（60-pound backpack、500-page book）', s[:50])
    if 格們 and any((g.get('不明') for g in 格們)):
        _守('數字後面的詞認不得（物名不明）', next((g['不明'] for g in 格們 if g.get('不明'))))
    if 格們 and any((re.search('\\b(?:left|kinds?|types?|choices?|sorts?|varieties|variety|times|uphill|downhill|extra)\\b', g.get('物') or '') for g in 格們)):
        _守('物名其實是種類／剩餘／次數，不是東西')
    if 格們 and re.search('\\d [a-z]+(?: [a-z]+)?(?:,| and|, and) (?:a|an|one|some|several) [a-z]|\\b(?:a|an|one|some|several) [a-z]+(?:,| and|, and) \\$?\\d', s):
        _守('清單裡有沒寫數字的項')
    if 格們 is None:
        raise Z.放棄(f'有記號沒被格子取走（{殘}）：' + s[:50])
    if 殘:
        _守(f"有記號沒被格子取走（{殘.split()[0].split(':')[0]}", f'{殘}）：' + s[:50])
    if not 格們:
        raise Z.放棄('數量取不出格子：' + s[:50])
    if 動原 is None:
        raise Z.放棄('沒有動詞：' + s[:50])
    存在 = bool(re.match('^(?:There|Here)\\b', 主)) or 主 == ''
    量主 = bool(re.match('^\\$?\\d', 主)) and (not any((g['類'] == '分' for g in 格們)))
    被動 = False
    if 量主 and re.fullmatch(_字.選('樹·末量句動詞'), 動字 or ''):
        raise Z.放棄('數量當主詞的末量句（N X were left／remained）：樹不收：' + s[:50])
    分主 = bool(re.match('^(?:\\$?\\d|half|a |one )', 主, re.I)) and any((g['類'] == '分' for g in 格們))
    if not hasattr(T, '價'):
        T.價, T.買 = ({}, [])
    錢格 = [g for g in 格們 if str(g.get('值', '')).startswith('$') and (not g['物']) and (g['類'] == '量')]
    if 動原 in ('cost', 'sell') and len(格們) == 1 and 錢格 and (not re.match('^(?:He|She|They|[A-Z][a-z]+)$', 主)) and (動原 == 'cost' or re.search('\\bfor \\$', s)):
        名_ = re.sub('^(?:The|A|An|Each|Every|One|All the) ', '', 主)
        T.價[_價名(T, 名_)] = Z._數(格們[0]['值'])
        _枝('交易', '價格是物的屬性')
        return
    賣句 = 動原 in ('sell',) and (not 存在) and (not 量主) and bool(re.match('^(?:[A-Z][a-z]+|He|She|They|The [a-z]+(?: [a-z]+)?)$', 主))
    if (動原 in _買動 and 錢格 or 賣句) and (not 存在) and (not 量主):
        名_ = re.sub('^(?:The|A|An|His|Her|Their) ', '', 主)
        e_ = T.體(名_.split(',')[0], '人')
        if True:
            新格 = []
            i = 0
            while i < len(格們):
                g = 格們[i]
                nx = 格們[i + 1] if i + 1 < len(格們) else None
                if g in 錢格:
                    _枝('交易', '賣·總價' if 賣句 else '買·總價')
                    T.買.append({'e': e_, '總': Z._數(g['值']), '向': '賺' if 賣句 else '花'})
                    i += 1
                    continue
                if nx is not None and nx in 錢格 and (g['類'] == '量') and g['物']:
                    每個 = nx.get('每') == '@主' or bool(re.search(re.escape(str(nx['值'])) + '(?:\\.00)? (?:each|apiece|per [a-z]+|a piece)', s))
                    g['_買'] = {'e': e_, 'p' if 每個 else '總': Z._數(nx['值']), '向': '賺' if 賣句 else '花'}
                    _枝('交易', ('賣' if 賣句 else '買') + ('·單價' if 每個 else '·總價'))
                    新格.append(g)
                    i += 2
                    continue
                if 賣句 and g['類'] == '量' and g['物']:
                    g['_買'] = {'e': e_, '向': '賺'}
                新格.append(g)
                i += 1
            if 賣句:
                for g in 新格:
                    if g.get('_買') is not None and g['類'] == '量' and g['物'] and T.每 and (e_ not in T.持.get(Z._物(g['物']), [])):
                        _每乘2(T, Z._物(g['物']))
                留 = []
                for g in 新格:
                    唯一_ = T.持.get(Z._物(g['物']), []) if g.get('_買') is not None and g['類'] == '量' and g['物'] else []
                    if len(唯一_) == 1 and 唯一_[0] != e_ and any((val == (唯一_[0], '位置') for val in T.名.values())):
                        o1_, _on1 = T.物(g['物'])
                        T.t += 1
                        x1_ = T.新(Z._數(g['值']))
                        _寫搬(T, 唯一_[0], '外', o1_, x1_)
                        T.買.append(dict(g['_買'], on=Z._物(g['物']), n=x1_.split('=')[0]))
                        _枝('交易', '賣·賣的是唯一放著這個東西的地方的')
                        continue
                    頭賣_ = Z._物(g['物']) if g.get('_買') is not None and g['類'] == '量' and g['物'] else None
                    if 頭賣_ and ' ' not in g['物'].strip() and (e_ not in T.持.get(頭賣_, [])) and (len({k_ for k_ in T.持 if ' ' in k_ and k_.split()[-1] == 頭賣_ and (e_ in T.持[k_])}) >= 2):
                        if not hasattr(T, '可負'):
                            T.可負 = set()
                        T.可負.add(頭賣_)
                        T.物(頭賣_)
                        T.記持(頭賣_, e_)
                        _枝('交易', '賣·光說頭名詞、賣的人有好幾種 → 沒分種類的帳（可負）')
                    if g.get('_買') is not None and g['類'] == '量' and g['物'] and (e_ not in T.持.get(Z._物(g['物']), [])) and (e_ not in T.持.get(_全名(g['物']), [])):
                        _枝('交易', '賣·沒有存貨帳→賣出帳')
                        o_, on_ = T.物('sold ' + g['物'])
                        if not hasattr(T, '活'):
                            T.活 = {}
                        T.活[on_] = 'sell'
                        T.t += 1
                        x_ = T.新(Z._數(g['值']))
                        T.行.append(f't{T.t} 移轉(外 -> {e_}, {o_}, {x_})')
                        T.記持(on_, e_)
                        T.買.append(dict(g['_買'], on=Z._物(g['物']), n=x_.split('=')[0]))
                    else:
                        留.append(g)
                新格 = 留
            格們 = 新格
            T.末主 = e_
            if not 格們:
                return
    for g in 格們:
        被動 = bool(re.match('^(?:are|were|is|was|get|got) (?:then |also )?[a-z]+(?:ed|en|wn|ne|ld|st|ht|nt)$', 動字)) and 動原 not in _狀態動
        if 量主 and g['類'] == '量' and (動原 not in _狀態動) and (被動 or not re.match('^(?:are|were|is|was)\\b', 動字)):
            o, on = T.物(g['物'] or T.末物 or '')
            持 = T.持.get(on, [])
            方 = '-' if re.search('\\b(?:away|off|out|home)\\b', s.lower()) or (被動 and 動原 in ('eat', 'sell', 'lose', 'take', 'remove', 'break', 'steal', 'use', 'throw', 'destroy', 'pop', 'burn', 'spill', 'drink', 'donate', 'discard', 'waste', 'kill')) else '+' if 'more' in g['修'] else Z._方向(動原)
            if os.environ.get('造表2_被動送回', '1') not in ('0', 'false', 'False') and re.search('\\b' + re.escape(動字.split()[-1]) + ' back\\b', s.lower()) and (動原 not in ('pay',)):
                方 = '+'
            if len(持) != 1 or 方 not in ('+', '-'):
                raise Z.放棄('數量當主詞的事件：持有者或方向不明')
            移 = '移動' if any((val == (持[0], '位置') for val in T.名.values())) else '移轉'
            T.t += 1
            x = T.新(Z._數(g['值']))
            T.行.append(f't{T.t} {移}({持[0]} -> 外, {o}, {x})' if 方 == '-' else f't{T.t} {移}(外 -> {持[0]}, {o}, {x})')
            continue
        if 分主:
            e = None
        elif 存在 or 量主:
            處 = g.get('處')
            e = T.體(處, '位置') if 處 else T.體('那裡', '位置')
            if not 處:
                for m那_ in re.finditer('\\b(?:in|at|on) (?:the |a |an )([a-z]+(?: [a-z]+)?)(?=[.,]|$)', s):
                    T.__dict__.setdefault('那裡名', set()).add(m那_.group(1))
        else:
            名 = re.sub('^' + _字.選('樹·主詞限定詞') + ' ', lambda m: m.group(0) if m.group(0) in ('Each ', 'Every ') else '', 主)
            if re.match('^(?:Each|Every) ', 主) and g['類'] == '量':
                A = Z._物(re.split(' of ', 主.split(' ', 1)[1])[0])
                if 動原 not in _狀態動 and Z._方向(動原) == '-' and g['物'] and any((e_['A'] == A and e_['B'] == Z._物(g['物']) for e_ in T.每)):
                    raise Z.放棄('每個 A 失去 N B：不是每 A 有 N B')
                if not g['物'] and (not g['值'].startswith('$')):
                    raise Z.放棄('每單位量沒有物名')
                if g.get('每') and g['每'] != '@主' and (g['每'] in _時詞) and g['物']:
                    鍵_ = [k for k in T.持 if k == A or k.split()[-1] == A.split()[-1]]
                    寫 = False
                    if len(鍵_) == 1 and len(T.持[鍵_[0]]) == 1:
                        h_ = T.持[鍵_[0]][0]
                        ak_ = T.名['物:' + 鍵_[0]][0]
                        m量 = next((re.search('(x\\d+)=(\\S+)\\)', L) for L in T.行 if re.match(f'^t\\d+ 量\\({h_}, {ak_}, x\\d+=', L)), None)
                        if m量:
                            免點名.add(m量.group(1))
                            m量 = re.match('(.+)', m量.group(2))
                            ob_, onb_ = T.物(g['物'])
                            T.率.append({'主': h_, '物': ob_, '物名': onb_, '值': Fraction(m量.group(1)) * Z._數(g['值']), 'U': g['每'], '方': '+', '用': False})
                            T.記持(onb_, h_)
                            _枝('率', '換算 × 率（每個 A 每單位時間 N 個 B）')
                            寫 = True
                    if not 寫:
                        raise Z.放棄('每個 A 每單位時間 N 個 B：不知道有幾個 A')
                    continue
                if A.split()[-1] == Z._物(g['物'] or 'dollar').split()[-1]:
                    raise Z.放棄('每個 A 有 N 個 A（同一種東西）講不通：' + s[:40])
                詞A_ = re.split(' of ', 主.split(' ', 1)[1])[0].lower().split() if ' ' in 主 else [A]
                句鍵_ = re.sub('\\W+', ' ', s).strip().lower()
                同條_ = [e_ for e_ in T.每 if e_.get('句') == 句鍵_ and e_['N'] == Z._數(g['值'])]
                if 同條_:
                    _枝('換算', '每 A 有 N B·同一句話又說一次（不重複乘）')
                    continue
                T.每.append({'A': A, 'A全': ' '.join(詞A_[:-1] + [A]), 'B': Z._物(g['物'] or 'dollar'), 'N': Z._數(g['值']), 'B全': T.物(g['物'])[1] if g['物'] else None, '句': re.sub('\\W+', ' ', s).strip().lower()})
                _枝('換算', '每 A 有 N B')
                T.末物 = Z._物(g['物'] or 'dollar')
                continue
            判_ = _主類.判(主.split(',')[0])
            if 判_['類'] == '事件':
                if g['類'] != '量' or 值_是錢(g):
                    raise Z.放棄('事件當主詞：這版只寫「事件讓某個東西少了 N 個」')
                o_, on_ = T.物(g['物'] or T.末物 or '')
                if not T.持.get(on_) and T.每:
                    _每乘2(T, on_)
                持_ = list(T.持.get(on_, []))
                if g.get('處'):
                    kk_ = re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['處'].lower())
                    持_ = [T.名[kk_][0]] if kk_ in T.名 and T.名[kk_][0] in 持_ else []
                壞 = 動原 in ('use', 'take', 'require', 'need', 'consume', 'cost', 'destroy', 'damage', 'kill', 'burn', 'ruin', 'wipe', 'knock', 'break', 'flood', 'wash', 'blow', 'sweep', 'take', 'claim', 'spoil', 'rot', 'wreck', 'collapse', 'topple', 'uproot', 'sink', 'crush', 'kill')
                if len(持_) != 1 or not 壞:
                    raise Z.放棄('事件當主詞：不知道是誰的東西少了，或動詞不是「弄壞／弄掉」：' + str(動原))
                _枝('事件', '事件當主詞·持有者失去')
                T.t += 1
                x_ = T.新(Z._數(g['值']))
                移_ = '移動' if any((val == (持_[0], '位置') for val in T.名.values())) else '移轉'
                T.行.append(f't{T.t} {移_}({持_[0]} -> 外, {o_}, {x_})')
                continue
            類 = 判_['類'] if 判_['類'] in ('人', '位置') else '人'
            if 類 == '人' and re.match('^(?:The|A|An) [a-z]+ [a-z]+$', 主) and 判_.get('頭'):
                名 = 判_['頭']
            e = T.體(名.split(',')[0], 類)
            if 類 == '人':
                T.末主 = e
        if g['類'] == '分' and 動位_ is not None and (g['位'] < 動位_):
            鍵分_ = re.sub('^(?:the|a|an|his|her|their) ', '', (主 or '').lower())
            if e is not None and 鍵分_ in T.名 and (T.名[鍵分_][0] == e) and re.search('\\d|percent|half|third|quarter|fourth|fifth|sixth|eighth|tenth', 鍵分_) and (not any((re.search(f'\\b{e}\\b', L_) for L_ in T.行))):
                del T.名[鍵分_]
                if getattr(T, '末主', None) == e:
                    T.末主 = None
            e = None
        if g['類'] == '分':
            方 = Z._方向(動原)
            if 方 not in ('+', '-') and 問剩定方向 and getattr(T, '問剩', False) and (動原 not in Z._不定向):
                方 = '-'
            if 方 not in ('+', '-') and 動原 not in Z._不定向 and re.search("\\b(?:to|into|onto) (?:the |a |an |his |her |their |its |one |another |[a-z]+'s )?[a-z]+", s):
                方 = '-'
                _枝('分數事件', '有去處的動作')
            if 方 not in ('+', '-'):
                m小_ = re.search('\\b(?:get|gets|got|step|steps|stepped|climb|climbs|climbed|walk|walks|walked|go|goes|went|come|comes|came|move|moves|moved|hop|hops|hopped|run|runs|ran|fly|flies|flew|drive|drives|drove) (off|out|away|on|in|aboard)\\b', s.lower())
                if m小_:
                    方 = '-' if m小_.group(1) in ('off', 'out', 'away') else '+'
                    _枝('分數事件', '方向看小品（get off／get on）')
            if 方 not in ('+', '-') and (not (動位_ is not None and g['位'] < 動位_)):
                raise Z.放棄('分數事件的動詞方向不知：' + 動原)
            部分_ = 方 not in ('+', '-')
            Rn = g['R']
            for w in ('the ', 'his ', 'her ', 'their ', 'those ', 'these ', 'all '):
                Rn = Rn.replace(w, '')
            if 部分_ and re.match('^(?:them|it) [a-z]', Rn):
                Rn = Rn.split()[0]
            if Rn in ('', 'them', 'it', 'what is left', 'what was left', 'that', 'remaining') or Rn.startswith('remaining'):
                if not T.末物:
                    raise Z.放棄('分數指代沒有前文的物')
                o, on = T.物(T.末物)
            elif Rn in ('money', 'savings', 'cash', 'allowance', 'earnings', 'paycheck', 'salary') and any((k_.split()[-1] == 'dollar' for k_ in T.持)):
                o, on = T.物('dollar')
            else:
                o, on = T.物(Rn)
            持 = T.持.get(on, [])
            if not 持:
                同頭分_ = sorted({k_ for k_ in T.持 if k_ != on and k_.split()[-len(on.split()):] == on.split() and T.持[k_]})
                if len(同頭分_) == 1 and '物:' + 同頭分_[0] in T.名:
                    on = 同頭分_[0]
                    o = T.名['物:' + on][0]
                    持 = T.持.get(on, [])
            主體 = e if e in 持 else 持[0] if len(持) == 1 else None
            if 主體 is None:
                raise Z.放棄('分數的整體不知道是誰的')
            if 部分_:
                述_ = _述字(s, on)
                if not 述_ or 動原 in Z._不定向:
                    raise Z.放棄('分數事件的動詞方向不知：' + 動原)
                y = T.新()
                T.行.append(f'量 {y} = ?')
                T.行.append(f"t{T.t} 比較({y}, {主體}.{o}@t{T.t}, {o}, 倍 {T.新(g['f'])})")
                if not hasattr(T, '部'):
                    T.部 = []
                T.部.append({'y': y, '述': 述_, '主體': 主體, 'o': o, 'on': on, 't': T.t, 'f': g['f']})
                _枝('部分', '整體的幾分之幾是這樣的（不是事件）')
                continue
            if 方 == '+' and e is not None and (e == 主體) and (動原 in ('put', 'place', 'set', 'lay', 'store', 'keep', 'leave', 'stack', 'pack', 'load', 'hang', 'pour', 'sort', 'arrange', 'file', 'tuck', 'slip')):
                raise Z.放棄('分數事件：把自己手上的東西放到某處（不是得到），這版不寫：' + s[:40])
            y = T.新()
            T.行.append(f'量 {y} = ?')
            前 = T.t
            if not hasattr(T, '分底'):
                T.分底 = {}
            底_ = T.分底.get((主體, o))
            剩_ = bool(re.search('\\b(?:remaining|rest|left|leftover|what (?:is|was) left)\\b', g['R'])) or bool(re.search('\\b(?:remaining|the rest|leftover|what (?:is|was) left|still (?:has|had|have))\\b', s))
            if getattr(T, '剩標', False):
                剩_, T.剩標 = (True, False)
            if 底_ is not None and (not 剩_):
                if re.fullmatch('(?:them|it|those|these)', Rn.strip() or 'them'):
                    raise Z.放棄('第二個分數的整體沒說是原本的還是剩下的：' + s[:50])
                前 = 底_
            elif 底_ is None:
                T.分底[主體, o] = 前
            T.t += 1
            _枝('分數事件', '失去幾分之幾' if 方 == '-' else '得到幾分之幾')
            T.行.append(f"t{T.t} 比較({主體}.{o}@t{前}, {y}, {o}, 倍 {1 / g['f']})")
            if e is not None:
                if not hasattr(T, '事列'):
                    T.事列 = {}
                if not hasattr(T, '事數'):
                    T.事數 = {}
                if not hasattr(T, '事'):
                    T.事 = {}
                T.事列.setdefault((e, 動原, on), []).append((y, 方))
                T.事數[e, 動原, on] = T.事數.get((e, 動原, on), 0) + 1
                T.事[e, 動原] = {'變': y, '方': 方, 'o': o, 'on': on, '主體': 主體, '移': '移轉', '動': 動原, '誰': e}
            _寫搬(T, 主體 if 方 == '-' else '外', '外' if 方 == '-' else 主體, o, y)
            continue
        if not g['物'] and (not g['值'].startswith('$')):
            if not T.末物 or 舊頂替 is False:
                raise Z.放棄('數量沒有物名')
            g['物'] = T.末物
            _枝('舊寫法', '沒有物名就拿上一個物來頂（還原層沒補到）')
        物字 = g['物'] or 'dollar'
        if g['類'] == '比':
            tt = re.sub('\\b(?:does|did|has|had|do|have)$', '', g['T']).strip()
            tt = re.sub(' (?:in|on|at|inside) (?:the|a|an|his|her|their) [a-z]+(?: [a-z]+)?$', '', tt)
            tt = re.sub('^(?:the |his |her |their )', '', tt, flags=re.I)
            if not tt or len(tt.split()) > 3:
                raise Z.放棄('比較的對象看不懂：' + g['T'][:30])
            o, on = T.物(物字)
            if not tt[:1].isupper() and (tt.split()[-1].rstrip('s') == 物字.split()[-1].rstrip('s') or (len(tt.split()) <= 2 and tt.endswith('s') and (tt.split()[-1] not in ('does', 'has')))):
                _枝('比較', '同一人兩種物')
                o2, on2 = T.物(tt)
                活_ = getattr(T, '活', {})
                第三_ = None
                if 動原 not in _狀態動 and 動原 in set(活_.values()):
                    _帶 = T.帶形
                    T.帶形 = True
                    鍵A_, 鍵B_ = (動原 + ' ' + on, 動原 + ' ' + on2)
                    if '物:' + 鍵A_ in T.名 or '物:' + 鍵B_ in T.名:
                        (o, on), (o2, on2) = (T.物(鍵A_), T.物(鍵B_))
                        for o_, on_ in ((o, on), (o2, on2)):
                            if on_ not in 活_ and T.t > 0:
                                y_ = T.新()
                                T.行.append(f'量 {y_} = ?')
                                T.行.append(f't0 量({e}, {o_}, {y_})')
                                第三_ = o_
                            T.活[on_] = 動原
                    T.帶形 = _帶
                if g['型'] == '差':
                    甲, 乙 = (f'{e}.{o}', f'{e}.{o2}') if g['向'] == 'more' else (f'{e}.{o2}', f'{e}.{o}')
                    T.行.append(f"t{T.t} 比較({甲}, {乙}, {第三_ or o}, 差 {T.新(Z._數(g['值']))})")
                else:
                    T.行.append(f"t{T.t} 比較({e}.{o}, {e}.{o2}, {第三_ or o}, 倍 {T.新(Z._數(g['值']))})")
                T.記持(on, e)
                T.記持(on2, e)
                continue
            b = T.體(tt.split(' and ')[0], '人')
            _枝('比較', '人對人·' + g['型'])
            if 動原 not in _狀態動:
                參 = getattr(T, '事', {}).get((b, 動原))
                if not 參 or 參['on'].split()[-1] != on.split()[-1]:
                    自 = getattr(T, '事', {}).get((e, 動原))
                    if 自 and 自['on'].split()[-1] == on.split()[-1] and (g['型'] == '差') and (not any((re.search('移[轉動]\\((?:外 -> ' + re.escape(b) + '|' + re.escape(b) + ' -> )', L_) for L_ in T.行))):
                        _枝('比較', '事件量比較·對照的人還沒有事件（反過來建）')
                        y反_ = T.新()
                        T.行.append(f'量 {y反_} = ?')
                        T.t += 1
                        k反_ = T.新(Z._數(g['值']))
                        if g['向'] == 'more':
                            T.行.append(f"t{T.t} 比較({自['變']}, {y反_}, {自['o']}, 差 {k反_})")
                        else:
                            T.行.append(f"t{T.t} 比較({y反_}, {自['變']}, {自['o']}, 差 {k反_})")
                        T.行.append(f"t{T.t} {自['移']}({b} -> 外, {自['o']}, {y反_})" if 自['方'] == '-' else f"t{T.t} {自['移']}(外 -> {b}, {自['o']}, {y反_})")
                        T.記持(自['on'], b)
                        T.事[b, 動原] = dict(自, 變=y反_, 誰=b, 主體=b, 反=True)
                        if not hasattr(T, '事列'):
                            T.事列 = {}
                        T.事列.setdefault((b, 動原, 自['on']), []).append((y反_, 自['方']))
                        if not hasattr(T, '事數'):
                            T.事數 = {}
                        T.事數[b, 動原, 自['on']] = T.事數.get((b, 動原, 自['on']), 0) + 1
                        continue
                    raise Z.放棄('事件比較找不到對照的事件：' + 動原)
                _事比(T, e, 動原, 參, g)
                continue
            if g['型'] == '差':
                甲, 乙 = (e, b) if g['向'] == 'more' else (b, e)
                T.行.append(f"t{T.t} 比較({甲}, {乙}, {o}, 差 {T.新(Z._數(g['值']))})")
            else:
                T.行.append(f"t{T.t} 比較({e}, {b}, {o}, 倍 {T.新(Z._數(g['值']))})")
            T.記持(on, e)
            T.記持(on, b)
            continue
        if g['類'] == '量' and any((x in g['修'] for x in ('more', 'fewer', 'less'))):
            參 = getattr(T, '末事', None)
            T.帶形, _帶 = (False, T.帶形)
            同物 = bool(參) and 參['on'].split()[-1] == Z._物(物字).split()[-1]
            T.帶形 = _帶
            有對象_ = bool(g.get('受') or g.get('源') or g.get('去處') or re.search('\\b' + re.escape(動字) + ' (?:him|her|them|us|me|[A-Z][a-z]+) (?:another |an additional )?\\d', s) or re.search(' (?:into|onto|in|on|to) (?:the|that|this|those|these|a|an|his|her|their) [a-z ]+\\.?$', s))
            if 'more' in g['修'] and 動原 not in _狀態動 and (not 參 or 參['動'] != 動原 or 參['誰'] == e or 有對象_):
                參 = None
            elif 動原 in _狀態動 or not 參 or 參['動'] != 動原 or (參['誰'] == e) or (not 同物):
                raise Z.放棄('N more／fewer 沒說跟誰比：' + s[:50])
            if 參:
                _枝('比較', '省略比較（沒有 than）')
                g2 = dict(g, 型='差', 向='more' if 'more' in g['修'] else 'less')
                _事比(T, e, 動原, 參, g2)
                continue
        時活 = False
        if 物字.split()[-1].rstrip('s') in _時詞 and '每' not in g and (動原 not in _狀態動):
            未 = [r for r in T.率 if not r['用']]
            if len(未) > 1:
                raise Z.放棄('一個時段對上好幾條率（不知道套哪一條）')
            if 未 and all((Z._套率(T, r, Z._數(g['值']), 物字.split()[-1].rstrip('s')) for r in 未)):
                continue
            單_ = 物字.split()[-1].rstrip('s')
            數們_ = re.findall('(?<![A-Za-z])\\$?\\d[\\d.,]*', s)
            時數_ = re.findall('\\d[\\d.,]* (?:more |extra |additional )?(?:seconds?|minutes?|hours?)\\b', s)
            if 動原 in _做久動 and 單_ in ('second', 'minute', 'hour') and (len(數們_) == len(時數_)) and (not g.get('受')) and (not g.get('源')) and (not 未) and (not re.search('\\b(?:each|every|per|a day|a week|a night|daily|weekly|than|times|twice|half|can|could|able|would|will|more|less|fewer|longer|shorter|in \\d[\\d.,]* (?:seconds?|minutes?|hours?))\\b', s.lower())):
                T.時位 = getattr(T, '時位', set()) | {單_}
                if len(T.時位) > 1:
                    raise Z.放棄('時間單位混用（小時和分鐘要先換算，這版不換）')
                時活 = True
                _枝('時間', '做多久（時間當活動量）')
            else:
                raise Z.放棄('時間量這版不寫：' + s[:50])
        o, on = T.物(物字)
        v = Z._數(g['值'])
        if g.get('時段') and (not g.get('每')) and (動原 not in _狀態動) and getattr(T, '問時', False) and (not g.get('受')) and (not g.get('源')):
            v = v / Z._數(g['時段'][0])
            g['每'] = g['時段'][1]
            g.pop('時段')
            _枝('率', '句內的量 ÷ 時段（N X in M U）')
        if g.get('每') and g['每'] != '@主':
            方 = Z._方向(動原)
            if 方 not in ('+', '-'):
                方 = '+' if 動原 in ('travel', 'fly', 'sail', 'row', 'ride', 'cycle', 'hike', 'pump', 'deliver', 'chop', 'cut', 'peel', 'wash', 'sew', 'knit', 'pack', 'assemble', 'build', 'fold', 'clean', 'earn', 'make', 'read', 'run', 'walk', 'write', 'type', 'drive', 'paint', 'bake', 'produce', 'catch', 'save', 'practice', 'work', 'jog', 'swim', 'lay', 'grow', 'sell', 'pick', 'collect', 'eat', 'drink', 'use', 'spend') and 動原 not in ('eat', 'drink', 'use', 'spend', 'sell') else '-' if 動原 in ('eat', 'drink', 'use', 'spend', 'sell') else None
            if 方 is None and 動原 in _活動動:
                方 = '+'
            if 方 is None:
                m流_ = re.search('\\b(?:flows?|flowed|drains?|drained|leaks?|leaked|runs?|ran|pours?|poured|pumps?|pumped|drips?|dripped|escapes?|escaped) (out|away|off|in|into)\\b', s.lower())
                持流_ = T.持.get(on, [])
                if m流_ and (e in 持流_ or len(持流_) == 1):
                    方 = '-' if m流_.group(1) in ('out', 'away', 'off') else '+'
                    if e not in 持流_:
                        e = 持流_[0]
                    _枝('率', '流進／流出（方向看小品，帳主是裝著它的容器）')
            if 方 is None:
                raise Z.放棄('率的動詞方向不知：' + 動原)
            _枝('率', '每單位時間／每個')
            r = {'主': e, '物': o, '物名': on, '值': v, 'U': g['每'], '方': 方, '用': False, '單': bool(re.search('\\bin (?:a|an|one) (?:day|week|month|year|hour|minute)\\b', s))}
            T.率.append(r)
            T.記持(on, e)
            if g.get('時段'):
                if not Z._套率(T, r, Z._數(g['時段'][0]), g['時段'][1]):
                    raise Z.放棄('率的時段單位對不上')
            continue
        if g.get('每') == '@主':
            raise Z.放棄('N X each（主詞是一群）這版不寫')
        if 動原 in _狀態動 or 存在 or (量主 and re.match('^(?:are|were|is|was)\\b', 動字) and (not 被動)):
            _枝('量', '存在句' if 存在 else '持有')
            if g.get('處') and (not 存在):
                if not hasattr(T, '處屬'):
                    T.處屬 = {}
                kk處_ = re.sub("^(?:of )?(?:the|a|an|his|her|their|[a-z]+'s) ", '', g['處'].lower())
                T.處屬[kk處_] = None if kk處_ in T.處屬 and T.處屬[kk處_] != e else e
                T.處屬[kk處_.split()[-1]] = T.處屬[kk處_]
            if T.t >= 1 and any((re.search('移[轉動]\\((?:' + re.escape(e) + ' -> \\S+|\\S+ -> ' + re.escape(e) + '), ' + re.escape(o) + ',', L_) for L_ in T.行)):
                T.t += 1
                _枝('態', '現在（事件之後的狀態）')
                T.行.append(f't{T.t} 量({e}, {o}, {T.新(v)})        # 【現在】事件之後的狀態')
                T.記持(on, e)
                continue
            T.行.append(f't{T.t} 量({e}, {o}, {T.新(v)})')
            T.記持(on, e)
            continue
        方 = '-' if re.search('\\b(?:away|out|off)\\b', 動字 + ' ' + ' '.join(g['修'])) or re.search('\\b(?:take|takes|took|taken|pull|pulls|pulled|carry|carries|carried|give|gives|gave|throw|throws|threw|hand|hands|handed|clear|clears|cleared|move|moves|moved) (?:out|away|off)\\b', s.lower()) else Z._方向(動原)
        if 方 not in ('+', '-'):
            m片_ = re.search('\\b' + re.escape(動字) + ' (with|away|out|off|up|over|down|in|back)\\b', s)
            if m片_:
                方片_, _說 = Z._向.查(動原, m片_.group(1))
                if 方片_ in ('+', '-'):
                    方 = 方片_
                    _枝('事件', '片語動詞（動詞＋小品一起查方向）')
        if re.search('\\b(?:bring|brings|brought|carry|carries|carried|haul|hauls|hauled|get|gets|got|take|takes|took|pull|pulls|pulled) in\\b(?! (?:the|a|an|his|her|their) )', s.lower()) or (動原 in ('bring', 'get', 'fetch', 'receive', 'collect', 'borrow') and g.get('源處') and (not g.get('去處'))):
            方 = '+'
        elif 動原 in ('bring', 'carry', 'take') and e in T.持.get(on, []) and re.search('\\b(?:to|into) (?:the |a |an |his |her |their )?[a-z]+', s.lower()) and (not re.search('\\b(?:more|another|extra|additional|home)\\b', s.lower())) and (not g.get('受')):
            raise Z.放棄('帶去某處：他本來就有這個東西，帶過去不知道是多了還是只是拿著')
        m自處_ = re.search('\\bfrom (?:the |his |her |their |my )?([a-z]+(?: [a-z]+)?)\\b', s.lower())
        if m自處_ and 方 == '+' and (not g.get('受')):
            處鍵_ = next((k_ for k_ in (m自處_.group(1), m自處_.group(1).split()[-1], m自處_.group(1).split()[0]) if getattr(T, '處屬', {}).get(k_) == e), None)
            if 處鍵_ and e in T.持.get(on, []):
                方 = '-'
                _枝('事件', '從自己的地方拿走（那裡少了）')
        if 動原 in ('take', 'grab', 'steal', 'borrow', 'snatch', 'swipe') and 方 == '+' and (not m自處_) and (not g.get('受')) and (not g.get('源')) and (not re.search('\\b(?:more|another|additional|extra|new)\\b', s.lower())) and any((h_ != e for k_, hs_ in T.持.items() if k_.split()[-1:] == on.split()[-1:] and k_ not in getattr(T, '活', {}) for h_ in hs_)) and any((re.match('^t\\d+ 量\\(' + re.escape(e) + ', ', L_) for L_ in T.行)):
            raise Z.放棄('拿走：沒說從哪裡拿，別人也有這樣東西：' + s[:50])
        if not T.持.get(on) and T.每 and (動原 in _活動動 or 動原 in ('take', 'remove', 'pick', 'pull', 'sell', 'give', 'use', 'eat', 'lose', 'move', 'donate', 'send')):
            _每乘2(T, on)
        源頭們_ = {_單頭名(w_) for w_ in m自處_.group(1).split()} if m自處_ else set()
        if m自處_ and 方 == '+' and (not g.get('受')) and (e in T.持.get(on, [])) and ('物:' + on in T.名) and any((_在上游(T, h_, T.名['物:' + on][0]) and any((e in hs_ for k_, hs_ in T.持.items() if k_.split()[-1] == h_)) for h_ in 源頭們_)):
            方 = '-'
            _枝('事件', '從自己的容器拿走（那裡少了）')
        if ' ' not in on and (not T.持.get(on)) and (len({k_ for k_ in T.持 if ' ' in k_ and k_.split()[-1] == on and (e in T.持[k_])}) >= 2):
            if not hasattr(T, '可負'):
                T.可負 = set()
            T.可負.add(on)
            T.記持(on, e)
            _枝('事件', '光說頭名詞、當事人有好幾種 → 記在沒分種類的帳（可負）')
        if 動原 in ('eat', 'drink', 'use', 'chew', 'consume', 'burn') and T.持.get(on):
            方 = '-'
        if (動原 in _活動動 or 時活 or (方 not in ('+', '-') and 動原 in getattr(T, '問詞', ()) and (動原 not in _狀態動))) and (not T.持.get(on) or 動原 + ' ' + on.split()[-1] in getattr(T, '活', {})) and (not g.get('受')) and (not g.get('源')):
            if not hasattr(T, '活'):
                T.活 = {}
            _帶 = T.帶形
            T.帶形 = True
            頭_ = on if on and (not on.startswith(動原 + ' ')) else Z._物(物字)
            o, on = T.物(動原 + ' ' + 頭_)
            T.帶形 = _帶
            T.活[on] = 動原
            T.末物 = 頭_
            方 = '+'
            _枝('事件', '活動量（做了多少）')
        if str(g['值']).startswith('$') and (not g['物']):
            if 動原 in ('buy', 'purchase', 'order', 'rent', 'pay', 'spend', 'donate', 'lose', 'owe', 'give', 'lend'):
                方 = '-'
            elif 動原 in ('sell', 'earn', 'receive', 'win', 'find', 'get', 'save', 'collect', 'make'):
                方 = '+'
            else:
                raise Z.放棄('錢的方向不知：' + 動原)
        if 方 not in ('+', '-') and 問剩定方向 and getattr(T, '問剩', False) and (動原 not in Z._不定向):
            方 = '-'
        if 方 not in ('+', '-') and (動原 in getattr(T, '問詞', ()) or 動字.split()[-1] in getattr(T, '問詞', ())) and (not g.get('受')) and (not g.get('源')):
            方 = '+'
            T.累計 = getattr(T, '累計', 0) + 1
            _枝('事件', '累計（問句用同一個動詞）')
        if 方 not in ('+', '-') and 動原 not in Z._不定向 and (動原 not in _活動動):
            後_ = s[s.find(動字) + len(動字):] if 動字 in s else ''
            if g.get('受') or re.search("\\b(?:to|into|onto) (?:the |a |an |his |her |their |its |one |another |[a-z]+'s )?[a-z]+", 後_):
                方 = '-'
                _枝('事件', '有去處的動作（V N to 某人某處）')
            elif re.search('\\bout\\b', 後_):
                方 = '-'
        if 方 not in ('+', '-') and g['類'] == '量' and (not g.get('受')) and (not g.get('源')) and (not g.get('源處')) and (not g.get('修')) and (e not in T.持.get(on, [])) and re.search('\\b' + re.escape(動字) + ' (?:up |out )?(?:\\d[\\d,]*) [a-z][a-z \\-]*\\.?$', s):
            T.行.append(f't0 量({e}, {o}, {T.新(v)})')
            T.記持(on, e)
            if not hasattr(T, '待容器'):
                T.待容器 = []
            T.待容器.append((on, 動原))
            _枝('量', '擺出 K 個容器（動詞方向不知，之後要被『每個 A 有 N 個』用到才算）')
            continue
        if 方 not in ('+', '-'):
            raise Z.放棄('動詞方向不知：' + 動原)
        if g['類'] == '量' and (not g.get('修')) and re.search('\\b(?:in total|altogether|in all)\\b', s) and (方 == '+') and (any((r_['主'] == e and r_['物名'].split()[-1] == on.split()[-1] and r_.get('用') for r_ in getattr(T, '率', []))) or ((getattr(T, '事', {}).get((e, 動原)) or {}).get('on') == on and T.事數.get((e, 動原, on), 0) >= 2)):
            T.行.append(f't{T.t} 量({e}, {o}, {T.新(v)})        # 【現在】前面那幾筆的合計再說一次')
            _枝('態', '合計再說一次（in total）')
            continue
        對 = None
        if g.get('受'):
            w = g['受']
            對 = T.體(w if w[:1].isupper() else w, '人') if w not in ('him', 'her', 'them') else None
            方 = '-'
        elif g.get('源'):
            對 = T.體(g['源'], '人')
            方 = '+'
        if ' ' not in on and (not T.持.get(on)):
            同頭_ = sorted({k_ for k_ in T.持 if ' ' in k_ and k_.split()[-1] == on and (e in T.持[k_] or (對 and 對 in T.持[k_]))})
            if len(同頭_) == 1 and '物:' + 同頭_[0] in T.名:
                on = 同頭_[0]
                o = T.名['物:' + on][0]
                _枝('事件', '光說頭名詞＝當事人手上那一種（wooden beads … 17 beads）')
        if not T.持.get(on) and T.每:
            _每乘2(T, on)
        m群 = re.match('^([A-Z][a-z]+) and ([A-Z][a-z]+)$', 主 or '')
        if m群 and e not in T.持.get(on, []):
            成員 = [T.名[w.lower()][0] for w in m群.groups() if w.lower() in T.名 and T.名[w.lower()][0] in T.持.get(on, [])]
            if 成員:
                if not (getattr(T, '問剩', False) or getattr(T, '問合', False)):
                    raise Z.放棄('並列主詞的事件、帳卻是各人各一本，而且問的不是合計')
                e = 成員[0]
                _枝('事件', '並列主詞的事件記在其中一人（只在問合計時）')
        持0 = T.持.get(on, [])
        堆 = None
        if not 對 and (not 被動):
            if not hasattr(T, '拿'):
                T.拿 = {}
            拿過 = T.拿.setdefault(on, set())
            別人 = [h for h in 持0 if h != e and h not in 拿過]
            m從 = re.search('\\b(?:from|off|out of) (?:the |his |her |their |a |an )?([A-Za-z]+(?: [a-z]+)?)', s)
            從別處 = bool(m從) and (not any((k_ in (m從.group(1).lower(), m從.group(1).lower().split()[-1]) or k_.split()[-1] == m從.group(1).lower().split()[-1] for k_, v_ in T.名.items() if v_[0] in 持0))) and (not any((k_.startswith('物:') and k_[2:].split()[-1] == _單頭名(m從.group(1)) for k_ in T.名)))
            if 動原 in ('take', 'grab', 'steal', 'borrow', 'snatch') and 方 == '+' and (e not in 持0 or e in 拿過) and (len(別人) == 1) and (not 從別處):
                對 = 別人[0]
                拿過.add(e)
                _枝('事件', '東西在哪一堆·拿走＝從唯一的那堆拿')
            elif 動原 in ('add', 'put', 'place', 'pour', 'drop', 'return', 'stack', 'load') and (方 == '+' or g.get('處')) and (not (g.get('源處') and g.get('源處') == g.get('處'))) and (on not in getattr(T, '活', {})):
                處們 = [h for h in 持0 if any((val == (h, '位置') for val in T.名.values()))]
                m去 = re.search('\\b(?:in|into|on|onto|to|inside) (?:the|a|an|his|her|their) ([a-z]+(?: (?!at\\b|in\\b|on\\b|before\\b|after\\b|during\\b|for\\b)[a-z]+)?)(?: (?:at|in|on|before|after|during) (?:the )?[a-z]+)?\\.?$', s)
                if not g.get('處') and m去 and (m去.group(1).split()[-1] not in _時詞):
                    g['處'] = m去.group(1)
                if g.get('處') and getattr(T, '處屬', {}).get(re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['處'].lower())) == e and (e in 持0):
                    方 = '+'
                    _枝('事件', '放到自己的地方＝自己的帳多')
                elif g.get('處') and e not in 持0 and _所有格屬(T, g['處'], e):
                    if not hasattr(T, '處屬'):
                        T.處屬 = {}
                    kk_ = re.sub("^(?:of )?(?:the|a|an|his|her|their|its|my|our|[a-z]+'s) ", '', g['處'].lower())
                    T.處屬[kk_] = T.處屬[kk_.split()[-1]] = e
                    方 = '+'
                    _枝('事件', '放進自己的所有格容器＝自己的帳多')
                elif g.get('處'):
                    kk_ = re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['處'].lower())
                    堆 = T.體(kk_, '位置')
                    方 = '+'
                    if e in 持0 and e != 堆:
                        對, 堆換 = (堆, 堆)
                        堆, 方 = (None, '-')
                        拿過.add(堆換)
                    if 動原 == 'pour' and 堆 and (e not in 持0) and (len(處們) == 1) and (處們[0] != 堆) and (堆 not in 持0) and (len(持0) == 1):
                        T.t += 1
                        T.行.append(f't{T.t} 移動({處們[0]} -> {堆}, {o}, {T.新(v)})')
                        T.記持(on, 堆)
                        拿過.add(堆)
                        _枝('事件', '從唯一的容器倒到另一個容器')
                        continue
                    _枝('事件', '東西在哪一堆·放進明說的地方')
                elif len(處們) == 1 and e not in 持0:
                    堆 = 處們[0]
                    _枝('事件', '東西在哪一堆·放回唯一的地方')
            elif 方 == '+' and 'more' in (g.get('修') or []) and (e not in 持0) and (len(持0) == 1) and any((val == (持0[0], '位置') for val in T.名.values())) and (動原 in ('bring', 'carry', 'set', 'lay', 'deliver', 'restock', 'stock', 'supply', 'unload', 'wheel', 'roll')):
                堆 = 持0[0]
                _枝('事件', '東西在哪一堆·N more 加到唯一的那一堆')
        T.t += 1
        持 = T.持.get(on, [])
        堆持 = [h for h in 持 if h not in getattr(T, '拿', {}).get(on, set())]
        同頭有帳_ = any((e in hs_ for k_, hs_ in T.持.items() if k_.split()[-1] == on.split()[-1]))
        位們0_ = {val[0] for val in T.名.values() if val[1] == '位置'}
        源對_ = {(k_, h_) for k_, hs_ in T.持.items() if k_.split()[-1] == on.split()[-1] and k_ not in getattr(T, '活', {}) for h_ in hs_}
        if 對 and g.get('受') and (方 == '-') and (e not in 持) and (not 堆) and (對 != e) and (not 同頭有帳_) and (len(源對_) == 1) and (next(iter(源對_))[1] in 位們0_) and (對 not in 位們0_):
            k源_, 源_ = next(iter(源對_))
            o源_ = T.物(k源_)[0]
            _寫搬(T, 源_, 對, o源_, T.新(v))
            T.記持(k源_, 對)
            _枝('事件', '沒有帳的人發出去·東西只在一個地方＝從那個地方出')
            T.末主 = e
            continue
        if 對 and g.get('受') and (方 == '-') and (e not in 持) and (not 堆) and (對 != e) and (not 同頭有帳_ and (not getattr(T, '有不定量', False)) or (not re.match('^[A-Z][a-z]+$', 主 or '') and 持)):
            主體_收 = 對
            x收_ = T.新(v)
            _寫搬(T, '外', 主體_收, o, x收_)
            T.記持(on, 主體_收)
            if not hasattr(T, '事數'):
                T.事數 = {}
            if not hasattr(T, '事列'):
                T.事列 = {}
            T.事數[e, 動原, on] = T.事數.get((e, 動原, on), 0) + 1
            T.事列.setdefault((e, 動原, on), []).append((x收_.split('=')[0], '-'))
            if not hasattr(T, '事'):
                T.事 = {}
            T.事[e, 動原] = {'變': x收_.split('=')[0], '方': '-', 'o': o, 'on': on, '主體': e, '移': '移轉', '動': 動原, '誰': e}
            _枝('事件', '從沒有帳的人得到＝從外面得到')
            T.末主 = e
            continue
        if not 堆 and (not 對) and (e not in 持) and (方 == '-') and (動原 in ('donate', 'contribute', 'give', 'hand', 'send', 'mail', 'deliver')) and (g['類'] == '量') and g.get('物') and any((w_.startswith(動原[:max(4, len(動原) - 1)]) or (動原 == 'give' and w_ in ('gave', 'given')) for w_ in getattr(T, '問詞', set()))) and (not any((re.match(f'^t0 量\\(\\S+, {o}, x\\d+=', L_) for L_ in T.行))) and (not re.search('\\b(?:each|every|per|apiece|them|him|her)\\b', ' '.join(getattr(T, '身句', [])))):
            o活_, on活_ = T.物(動原 + ' ' + g['物'])
            if not hasattr(T, '活'):
                T.活 = {}
            T.活[on活_] = 動原
            T.t += 1
            T.行.append(f"t{T.t} 移轉(外 -> {e}, {o活_}, {T.新(Z._數(g['值']))})")
            T.記持(on活_, e)
            _枝('事件', '送出去·沒有存量、問的是送了多少 → 活動帳')
            T.末主 = e
            continue
        if not 堆 and (not 對) and (e not in 持) and 持 and (方 == '-') and (動原 in ('give', 'send', 'lend', 'hand', 'pass', 'donate', 'share', 'offer', 'pay', 'owe')):
            raise Z.放棄('給東西的人自己沒有這個東西的帳（不能拿別人的帳來扣）：' + 動原)
        if g.get('源處') and g.get('去處') and (g.get('去處介') in ('to', 'onto')) and (not 對):
            kb0_ = re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['去處'].lower())
            ka0_ = re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['源處'].lower())
            if not (kb0_ in T.名 and T.名[kb0_][0] in 持) and ka0_ in T.名 and (T.名[ka0_][0] in 持) and (e not in 持) and re.fullmatch('[a-z]+(?: [a-z]+)?', kb0_) and (kb0_ != ka0_):
                T.記持(on, T.體(kb0_, '位置'))
                持 = T.持.get(on, [])
            elif not (kb0_ in T.名 and T.名[kb0_][0] in 持):
                g.pop('去處')
        if g.get('源處') and g.get('去處') and (not 對):
            ka_, kb_ = (re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g[x].lower()) for x in ('源處', '去處'))
            if ka_ in T.名 and kb_ in T.名 and (T.名[ka_][0] in 持) and (T.名[kb_][0] in 持) and (T.名[ka_][0] != T.名[kb_][0]):
                a_, b_ = (T.名[ka_][0], T.名[kb_][0])
                位們_ = {val[0] for val in T.名.values() if val[1] == '位置'}
                T.t += 1
                x_ = T.新(v)
                _寫搬(T, a_, b_, o, x_)
                _枝('事件', '從 A 搬到 B（兩端都有帳）')
                continue
            raise Z.放棄('從哪裡搬到哪裡：兩端要都有這個東西的帳')
        if g.get('源處') and (not g.get('去處')) and (not g.get('受')) and (e in 持) and (動原 in ('take', 'remove', 'pick', 'pull', 'grab', 'collect', 'get', 'borrow', 'fetch', 'bring')):
            ka2_ = re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['源處'].lower())
            if ka2_ in T.名 and T.名[ka2_][1] == '位置' and (T.名[ka2_][0] in 持) and (T.名[ka2_][0] != e) and (getattr(T, '處屬', {}).get(ka2_) != e):
                T.t += 1
                x2_ = T.新(v)
                _寫搬(T, T.名[ka2_][0], e, o, x2_)
                _枝('事件', '從別的地方拿到自己這裡（那裡少、這裡多）')
                continue
        源是人_ = bool(g.get('源處')) and _主類.判('The ' + re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['源處'].lower()))['類'] == '人'
        if g.get('源處') and (not 源是人_) and (not g.get('去處')) and (not 對 or 對 in 持) and (not g.get('受')) and (not g.get('源')) and (not 堆) and (e not in 持) and 持 and (動原 in ('take', 'remove', 'pick', 'pull', 'grab', 'collect', 'draw', 'borrow', 'lift', 'scoop', 'unload', 'empty', 'get')):
            ka_ = re.sub('^(?:of )?(?:the|a|an|his|her|their) ', '', g['源處'].lower())
            位們_ = {val[0] for val in T.名.values() if val[1] == '位置'}
            那裡_ = T.名.get('那裡', (None,))[0]
            源是物_ = any((k_.startswith('物:') and k_[2:].split()[-1] == _單頭名(ka_) for k_ in T.名))
            源_ = T.名[ka_][0] if ka_ in T.名 and T.名[ka_][0] in 持 else 持[0] if len(持) == 1 and 持[0] in 位們_ and (持[0] == 那裡_ or 源是物_) else None
            if 源_ is None:
                raise Z.放棄('從某處拿走：不知道是哪個帳少了')
            T.t += 1
            _寫搬(T, 源_, 對 if 對 and 對 in 持 and (對 != 源_) else '外', o, T.新(v))
            _枝('事件', '從某處拿走（那個地方少）' + ('·去處有帳（那裡多）' if 對 and 對 in 持 and (對 != 源_) else ''))
            continue
        if 動原 in ('buy', 'purchase', 'take', 'order') and (not 對) and (not 堆) and (e not in 持) and (len(持) == 1) and re.match('^(?:The |A |An |Some |Several |Many |\\d+ )?(?:customers?|buyers?|shoppers?|clients?|visitors?|guests?|people|students?|children|kids)$', (主 or '').strip(), flags=re.I):
            位們_ = {val[0] for val in T.名.values() if val[1] == '位置'}
            _寫搬(T, 持[0], '外', o, T.新(v))
            _枝('事件', '顧客從唯一的持有者買走')
            continue
        if 動原 == 'order' and 方 == '+' and (os.environ.get('樹_訂購非實收', '1') != '0') and re.search('\\b(?:delivered|delivers|arrived|arrive|arrives|shipped|ships|came in|was canceled|were canceled|was cancelled|were cancelled|never arrived)\\b', ' '.join(getattr(T, '身句', []) or []), flags=re.I):
            raise Z.放棄('訂購是計畫、後面另有送達／取消：計畫不入實收')
        主體 = 堆 if 堆 else e if e in 持 or not 持 or 對 else 堆持[0] if len(堆持) == 1 else e
        if not 堆 and (not 對) and (主體 != e) and (not 被動) and any((val == (e, '人') for val in T.名.values())):
            持是地方 = any((val == (主體, '位置') for val in T.名.values()))
            可代 = 動原 in ('eat', 'drink', 'use', 'chew', 'consume', 'burn', 'remove', 'take', 'pick', 'break', 'spill', 'pop') or (動原 in _活動動 and getattr(T, '問剩', False))
            if not (可代 and (持是地方 or (方 == '-' and 動原 in ('take', 'remove', 'pick', 'borrow', 'steal', 'grab')))):
                if 方 == '-':
                    raise Z.放棄('做動作的人沒有這個東西的帳，也不能算到別人的帳上：' + 動原)
                主體 = e
        if 方 == '+' and 主體 != e and (not 堆) and (not g.get('處')) and any((val == (e, '人') for val in T.名.values())) and (not 被動):
            主體 = e
        if g.get('處') and e not in 持:
            kk = re.sub('^(?:of )?' + _字.選('樹·限定詞小寫') + ' ', '', g['處'].lower())
            if kk in T.名 and T.名[kk][1] == '位置' and (T.名[kk][0] in 持):
                主體 = T.名[kk][0]
        if 主體 not in 持 and len(堆持) >= 2 and (not 對) and (not (方 == '+' and 主體 == e and any((val == (e, '人') for val in T.名.values())))):
            raise Z.放棄('事件的主體不是持有者，而且有好幾個持有者')
        if 方 == '+' and 對 and g.get('源') and (not re.search("'s?$|s'$", str(g.get('源')).strip())) and any((val == (對, '人') for val in T.名.values())) and (not any((對 in hs_ for k_, hs_ in T.持.items() if k_.split()[-1:] == on.split()[-1:]))):
            對 = None
        if 動原 in ('take', 'grab') and 方 == '+' and (not 對) and (not g.get('源')) and (主體 == e) and (e in 持) and (os.environ.get('樹_拿自己的讓位', '1') != '0'):
            raise Z.放棄('拿走沒寫從哪、拿的人自己就有：是自己帳內移動，不是外來得到')
        移 = '移動' if any((val == (主體, '位置') or (對 and val == (對, '位置')) for val in T.名.values())) else '移轉'
        _細 = '·買' if 動原 in _買動 else '·收到／撿到' if 動原 in ('receive', 'win', 'find', 'collect', 'pick', 'catch', 'earn', 'gather', 'take', 'borrow', 'inherit') else '·做出來' if 動原 in ('make', 'bake', 'build', 'produce', 'grow', 'plant', 'write', 'draw', 'cook', 'create', 'sew', 'knit', 'paint', 'print', 'lay') else '·加進去' if 動原 in ('add', 'put', 'place', 'pour', 'bring', 'join', 'arrive', 'enter', 'come', 'board') else '·其他動詞'
        if 動原 in _買動 and 方 == '+' and (not g.get('受')) and (not g.get('源')):
            _枝('交易', '買·東西進帳')
        else:
            _枝('事件', ('給人' if g.get('受') else '從人得到' if g.get('源') else '失去' if 方 == '-' else '活動量（做了多少）' if on in getattr(T, '活', {}) else '得到' + _細) + ('·地點' if 移 == '移動' else ''))
        反前_ = getattr(T, '事', {}).get((e, 動原))
        if 反前_ and 反前_.get('反') and (反前_['on'].split()[-1:] == on.split()[-1:]) and (方 == 反前_['方']) and (not 對) and (not g.get('受')):
            T.t += 1
            T.行.append(f"t{T.t} 比較({反前_['變']}, {T.新(v)}, {o}, 倍 1)")
            反前_['反'] = False
            _枝('事件', '同一件事的數字（前面是由比較定的未知數）')
            continue
        x = T.新(v)
        位們 = {val[0] for val in T.名.values() if val[1] == '位置'}
        _寫搬(T, 主體 if 方 == '-' else 對 or '外', 對 or '外' if 方 == '-' else 主體, o, x)
        if not hasattr(T, '事'):
            T.事 = {}
        if g.get('_買'):
            T.買.append(dict(g['_買'], on=on, n=x.split('=')[0]))
        elif 動原 in _買動 and 方 == '+' and (on != 'dollar'):
            T.買.append({'e': e, 'on': on, 'n': x.split('=')[0], '向': '花'})
            _枝('交易', '買·價格在別句')
        T.事[e, 動原] = T.末事 = {'變': x.split('=')[0], '方': 方, 'o': o, 'on': on, '主體': 主體, '移': 移, '動': 動原, '誰': e}
        if not hasattr(T, '事數'):
            T.事數 = {}
        T.事數[e, 動原, on] = T.事數.get((e, 動原, on), 0) + 1
        if not hasattr(T, '事列'):
            T.事列 = {}
        T.事列.setdefault((e, 動原, on), []).append((x.split('=')[0], 方))
        T.記持(on, 主體)
        if 對:
            T.記持(on, 對)

def _每乘2(T, on, 只=None, _深=0):
    for e in T.每:
        if e['B'].split()[-1] == on.split()[-1] and (not e.get('用')):
            鍵 = [k for k in T.持 if k == e['A'] or k.split()[-1] == e['A'].split()[-1]]
            if not [k for k in 鍵 if T.持[k]] and _深 < 4 and any((e2 is not e and (not e2.get('用')) and (e2['B'].split()[-1] == e['A'].split()[-1]) for e2 in T.每)):
                _每乘2(T, e['A'], 只, _深 + 1)
                _枝('換算', '連乘（A 自己也是乘出來的）')
                鍵 = [k for k in T.持 if k == e['A'] or k.split()[-1] == e['A'].split()[-1]]
            if len(鍵) >= 2 and ' ' in e.get('A全', '') and (e['A全'] in 鍵):
                鍵 = [e['A全']]
            if len(鍵) >= 2 and ' ' not in e.get('A全', e['A']) and all((T.持[k_] and '物:' + k_ in T.名 and (' ' in k_) for k_ in 鍵)):
                同頭B多_ = [k_ for k_ in T.持 if k_.split()[-1] == e['B'].split()[-1]]
                名B_ = 同頭B多_[0] if len(同頭B多_) == 1 else on if on.split()[-1] == e['B'].split()[-1] else e['B']
                T.帶形, _帶多 = (True, getattr(T, '帶形', True))
                ok多_ = T.名['物:' + 名B_][0] if '物:' + 名B_ in T.名 else T.物(名B_)[0]
                T.帶形 = _帶多
                寫多_ = False
                for k_ in 鍵:
                    T.t += 1
                    for h in list(T.持[k_]):
                        if e.get('限') and h != e['限'] or (只 and h not in 只 and (not e.get('限'))):
                            continue
                        T.行.append(f"t{T.t} 重複({h}.{T.名['物:' + k_][0]}@t{T.t - 1}, 移轉(外 -> {h}, {ok多_}, {(e['N'] if isinstance(e['N'], str) else T.新(e['N']))}))")
                        T.記持(名B_, h)
                        寫多_ = True
                if 寫多_:
                    e['用'] = True
                    _枝('換算', '每 A 有 N B·同頭的 A 有好幾種，每種都乘')
                continue
            if len(鍵) != 1 or not T.持[鍵[0]]:
                continue
            ak = T.名['物:' + 鍵[0]][0]
            同頭B_ = [k_ for k_ in T.持 if k_.split()[-1] == e['B'].split()[-1] and k_ not in getattr(T, '活', {})]
            ok, on2 = (T.名['物:' + 同頭B_[0]][0], 同頭B_[0]) if len(同頭B_) == 1 and '物:' + 同頭B_[0] in T.名 else (T.名['物:' + on][0], on) if '物:' + on in T.名 and on.split()[-1] == e['B'].split()[-1] else (T.名['物:' + e['B全']][0], e['B全']) if e.get('B全') and '物:' + e['B全'] in T.名 else T.物(e['B'])
            T.t += 1
            寫了 = False
            for h in list(T.持[鍵[0]]):
                if e.get('限') and h != e['限'] or (只 and h not in 只 and (not e.get('限'))):
                    continue
                耗_ = bool(e.get('耗')) and any((re.match(f'^t0 量\\({h}, {ok}, x\\d+=', L_) or re.match(f'^t\\d+ 移[轉動]\\(\\S+ -> {h}, {ok}, x\\d+=', L_) for L_ in T.行))
                if 耗_:
                    _枝('換算', '原料是手上有的 → 做幾個就用掉幾份（從他那裡少）')
                T.行.append(f"t{T.t} 重複({h}.{ak}@t{T.t - 1}, 移轉({(h + ' -> 外' if 耗_ else '外 -> ' + h)}, {ok}, {(e['N'] if isinstance(e['N'], str) else T.新(e['N']))}))")
                T.記持(on2, h)
                寫了 = True
            if not 寫了:
                T.t -= 1
                continue
            e['用'] = True
            _枝('換算', '問句·正方向（有 A 問 B 有多少）')
_ENT = "(?:(?:(?:The|My|His|Her|Their|A|An|the|my|his|her|their|a|an) )?[A-Za-z][a-z]+~[+-]\\d+|(?:His|Her|Their|My|his|her|their|my) [a-z]+ [A-Z][a-z]+|[A-Z][a-z]+(?:'s [a-z]+(?: [a-z]+)?)?|(?:His|Her|Their|The|My|A|An|his|her|their|the|my|a|an) [a-z]+(?: [a-z]+)?)"
_屬表 = [('age', '(?:years? old|years? of age)', ('older', 'younger'), None), ('height', '(?:inches|inch|feet|foot|cm|centimeters?|meters?|m) tall', ('taller', 'shorter'), None), ('weight', '(?:pounds?|lbs?|kg|kilograms?|grams?|ounces?|tons?)', ('heavier', 'lighter'), 'weigh'), ('length', '(?:inches|inch|feet|foot|cm|centimeters?|meters?|miles?|km|kilometers?|yards?) long', ('longer', 'shorter'), None)]

def _屬體(T, w):
    w = re.sub("'s (?:age|weight|height|length)$", '', w.strip())
    m所 = re.match("^(?P<主>[A-Z][a-z]+)'s (?P<物>[a-z]+)$", w) or re.match('^(?P<主>His|Her|Their|his|her|their) (?P<物>[a-z]+)$', w)
    if m所:
        if not hasattr(T, '所有'):
            T.所有 = {}
        主_ = m所.group('主')
        主_ = T.所有.get(m所.group('物'), 主_) if 主_.lower() in ('his', 'her', 'their') else 主_
        if T.所有.setdefault(m所.group('物'), 主_) == 主_:
            w = 'the ' + m所.group('物')
    m同 = re.match('^(?:His|Her|Their|My|his|her|their|my) [a-z]+ ([A-Z][a-z]+)$', w)
    if m同:
        w = m同.group(1)
    if w in ('him', 'her') and getattr(T, '末屬', None):
        return T.末屬
    if w in ('He', 'She', 'he', 'she') and (getattr(T, '末屬', None) or T.末主):
        return getattr(T, '末屬', None) or T.末主
    return T.體(w, '人')

def _移體(T, 名, n):
    虛 = f"{名}~{('+' if n > 0 else '-')}{abs(n)}"
    本 = T.體(名, '人')
    前數 = len(T.名)
    新體 = T.體(虛, '人')
    if len(T.名) > 前數:
        o, on = T.物('age')
        if n > 0:
            T.行.append(f't0 比較({新體}, {本}, {o}, 差 {T.新(n)})')
        else:
            T.行.append(f't0 比較({本}, {新體}, {o}, 差 {T.新(-n)})')
        T.記持(on, 本)
        T.記持(on, 新體)
    return 虛

def _位移句(T, t):
    名式 = '(?:[A-Z][a-z]+|(?:The|My|His|Her|Their|the|my|his|her|their) [a-z]+)'
    m = re.match(f'^(?:In (?P<P>\\d+) (?:more )?years?(?: from now)?|(?P<P2>\\d+) years? from now|(?P<M>\\d+) years? ago),? (?P<R>{名式} .+)$', t) or re.match(f'^(?P<R>{名式} (?:will be|was|is going to be|turned|will turn) .+?),? (?:in (?P<P>\\d+) (?:more )?years?(?: from now)?|(?P<M>\\d+) years? ago)$', t)
    if not m:
        return None
    d = m.groupdict()
    n = int(d.get('P') or d.get('P2') or 0) or -int(d.get('M') or 0)
    R = d['R']
    mr = re.match(f'^(?P<A>{名式}) (?:will be|was|is going to be|turned|will turn|turns) (?P<尾>.+)$', R)
    if not mr or n == 0:
        return None
    尾 = mr.group('尾')
    現 = bool(re.search('(?: is| was)? (?:now|today|currently|right now)$', 尾))
    尾 = re.sub('(?: is| was)? (?:now|today|currently|right now)$', '', 尾)
    A = _移體(T, mr.group('A'), n)
    mb = re.search(f"(?:as old as|older than|younger than|the age of) (?P<B>{名式})(?:'s age|'s)?$", 尾) or re.search(f"(?P<B>{名式})'s age$", 尾)
    if mb and (not 現):
        B = _移體(T, mb.group('B'), n)
        尾 = 尾[:mb.start('B')] + B + 尾[mb.end('B'):]
    if re.fullmatch('\\d+', 尾):
        尾 += ' years old'
    _枝('屬性', '時間位移（N 年後／N 年前的主體）')
    return f'{A} is {尾}'

def _屬性(T, s):
    行前 = len(T.行)
    r = _屬性0(T, s)
    if r:
        m = re.search('\\((人\\d+|處\\d+)[,.]', T.行[-1]) if len(T.行) > 行前 else None
        if m:
            T.末屬 = m.group(1)
    return r

def _屬性0(T, s):
    t = s.rstrip('.')
    t2 = re.sub(f'^{_句首副}+', '', t)
    t2 = t2[:1].upper() + t2[1:]
    if t2 != t and re.match(f'^(?:{_ENT}|He|She) ', t2):
        t = t2
    m物_ = re.match('^(?:A|An|The) (?P<H>[a-z]+) of (?P<M>(?:[a-z]+ ){0,2}[a-z]+) (?=(?:is|was|weighs|weighed|measures|measured|has a (?:mass|weight|length) of) \\d)', t)
    if m物_:
        別_ = T.__dict__.setdefault('屬別名', {})
        全_ = m物_.group('H') + ' of ' + m物_.group('M')
        if any((h_ == m物_.group('H') and k_ != 全_ for k_, h_ in 別_.items())):
            raise Z.放棄('兩個同名的東西各有屬性，這版分不開：' + t[:40])
        別_[全_] = m物_.group('H')
        t = 'The ' + m物_.group('H') + ' ' + t[m物_.end():]
        _枝('屬性', '東西當主體（N of M 只留頭名）')
    t = re.sub('^((?:The|A|An) [a-z]+(?: [a-z]+)?) (?:measures|measured|has a length of) (\\d[\\d.]*) (inches|inch|feet|foot|cm|centimeters?|meters?|miles?|km|kilometers?|yards?)$', '\\1 is \\2 \\3 long', t)
    t = re.sub('^((?:The|A|An) [a-z]+(?: [a-z]+)?) has a (?:mass|weight) of (\\d[\\d.]*) (grams?|kilograms?|kg|pounds?|lbs?|ounces?|tons?)$', '\\1 weighs \\2 \\3', t)
    for m單_ in re.finditer('\\b\\d[\\d.]* (inches|inch|feet|foot|cm|centimeters?|meters?|miles?|km|kilometers?|yards?|grams?|kilograms?|kg|pounds?|lbs?|ounces?|tons?)\\b', t):
        T.__dict__.setdefault('屬單位', set()).add(_單位單(m單_.group(1)))
    mv = re.match(f'^(?P<A>{_ENT}|He|She) (?:has |had )?(?P<V>grew|grows|grown|shrank|shrinks|gained|gains|lost|loses|put on|puts on) (?:by |another |an additional |an extra )?(?P<N>\\d+(?:\\.\\d+)?) (?P<U>inches|inch|feet|foot|cm|centimeters?|meters?|pounds?|lbs?|kg|kilograms?)(?: taller| more| of weight| in height| in weight)?(?: (?:over|in|during|since|last|this|after) .*)?$', t)
    if mv:
        重 = bool(re.match('pounds?|lbs?|kg|kilograms?', mv.group('U')))
        動_ = mv.group('V')
        if 重 and 動_ in ('gained', 'gains', 'lost', 'loses', 'put on', 'puts on') or (not 重 and 動_ in ('grew', 'grows', 'grown', 'shrank', 'shrinks')):
            e = _屬體(T, mv.group('A'))
            名_ = 'weight' if 重 else 'length' if e in T.持.get('length', []) and e not in T.持.get('height', []) else 'height'
            o, on = T.物(名_)
            if not any((re.match(f'^t0 量\\({e}, {o},', L) for L in T.行)):
                y = T.新()
                T.行[:0] = [f'量 {y} = ?', f't0 量({e}, {o}, {y})']
            T.t += 1
            x = T.新(Z._數(mv.group('N')))
            T.行.append(f't{T.t} 移轉({e} -> 外, {o}, {x})' if 動_ in ('shrank', 'shrinks', 'lost', 'loses') else f't{T.t} 移轉(外 -> {e}, {o}, {x})')
            T.記持(on, e)
            _枝('屬性', 名_ + '·變化事件')
            return True
    mh = re.match('^(?P<A>.+?) (?P<V>is|was) (?P<K>twice|thrice|half|\\d+(?:\\.\\d+)? times) (?:his|her) (?P<名>age|height|weight)$', t)
    if mh and getattr(T, '末屬', None):
        形 = {'age': 'old', 'height': 'tall', 'weight': 'heavy'}[mh.group('名')]
        t = f"{mh.group('A')} {mh.group('V')} {mh.group('K')} as {形} as her"
    位 = _位移句(T, t)
    if 位:
        t = 位
    N = '(?P<N>\\d+(?:\\.\\d+)?)'
    for 名, 尾, (大, 小), 動 in _屬表:
        頭 = f'(?P<A>{_ENT}|He|She) ' + (f'(?:{動}s?|{動}ed|is|was) ' if 動 else '(?:is|was|will be|are) ')
        m = re.match(f'^{頭}(?:exactly |only |now |currently |about )?{N} {尾}(?: now| today)?$', t)
        if m:
            e = _屬體(T, m.group('A'))
            o, on = T.物(名)
            T.行.append(f"t{T.t} 量({e}, {o}, {T.新(Z._數(m.group('N')))})")
            T.記持(on, e)
            _枝('屬性', 名 + '·狀態')
            return True
        單位 = 尾.replace(' tall', '').replace(' long', '')
        m = re.match(f'^{頭}{N} (?:{單位}|years?) (?P<D>{大}|{小}|more|less) than (?P<B>{_ENT}|him|her)$', t)
        if m and (名 != 'weight' or m.group('D') in (大, 小, 'more', 'less')) and (名 == 'weight' or m.group('D') in (大, 小)):
            if 名 == 'height' and m.group('D') == 'shorter':
                kb = re.sub('^(?:the|a|an|his|her|their) ', '', m.group('B'), flags=re.I).lower()
                if kb in T.名 and T.名[kb][0] in T.持.get('length', []) and (T.名[kb][0] not in T.持.get('height', [])):
                    continue
            a, b = (_屬體(T, m.group('A')), _屬體(T, m.group('B')))
            o, on = T.物(名)
            甲, 乙 = (a, b) if m.group('D') in (大, 'more') else (b, a)
            T.行.append(f"t{T.t} 比較({甲}, {乙}, {o}, 差 {T.新(Z._數(m.group('N')))})")
            T.記持(on, a)
            T.記持(on, b)
            _枝('屬性', 名 + '·差')
            return True
        形 = {'age': 'old', 'height': 'tall', 'weight': 'heavy', 'length': 'long'}[名]
        m = re.match(f"^{頭}(?P<K>twice|thrice|half|\\d+(?:\\.\\d+)? times) (?:as {形} as (?P<B>{_ENT}|him|her)(?: is| does)?(?: now| today)?|(?P<B2>{_ENT})'s {名}|the {名} of (?P<B3>{_ENT})(?:'s)?|{大} than (?P<B4>{_ENT}|him|her))$", t) or re.match(f"^(?P<A>{_ENT})'s {名} is (?P<K>twice|thrice|half|\\d+(?:\\.\\d+)? times) (?:the {名} of (?P<B>{_ENT})(?:'s)?|(?P<B2>{_ENT})'s(?: {名})?)$", t) or (動 and re.match(f'^(?P<A>{_ENT}|He|She) {動}s? (?P<K>twice|thrice|half|\\d+(?:\\.\\d+)? times) as much as (?P<B>{_ENT}|him|her)$', t))
        if m:
            k = {'twice': 2, 'thrice': 3, 'half': Fraction(1, 2)}.get(m.group('K')) or Fraction(m.group('K').split()[0])
            d = m.groupdict()
            a, b = (_屬體(T, d['A']), _屬體(T, d.get('B') or d.get('B2') or d.get('B3') or d.get('B4')))
            o, on = T.物(名)
            T.行.append(f't{T.t} 比較({a}, {b}, {o}, 倍 {T.新(k)})')
            T.記持(on, a)
            T.記持(on, b)
            _枝('屬性', 名 + '·倍')
            return True
    for 名 in ('age', 'weight', 'height'):
        m = re.match(f'^(?:The )?(?:current )?(?:sum|total|combined {名}) (?:of (?:their|the|all their|all the) {名}s?(?: right now| now)? )?(?:of [A-Za-z ,]+? )?(?:is|was|equals) {N}(?: years?| pounds?)?$', t) or re.match(f'^Their (?:combined|total) {名}s? (?:is|was) {N}(?: years?| pounds?)?$', t) or re.match(f'^The (?:sum|total) of (?:their|the) {名}s (?:right now |now )?(?:is|was) {N}$', t)
        if m:
            o_, on_ = T.物(名)
            指名 = re.search('\\bof (?:the )?(?:current )?(?:ages? of )?((?:[A-Z][a-z]+(?:, | and |, and ))+[A-Z][a-z]+)\\b', t)
            名單 = re.findall('[A-Z][a-z]+', 指名.group(1)) if 指名 else None
            for w in 名單 or []:
                T.記持(on_, T.體(w, '人'))
            T.屬和 = (名, Z._數(m.group('N')), 名單)
            T.屬和前 = None if 名單 else list(T.持.get(on_, []))
            _枝('屬性', 名 + '·合計條件')
            return True
    m = re.match(f'^(?P<A>{_ENT}) (?:is|was) {N}$', t)
    if m and ('age' in T.持 or getattr(T, '題有齡', False)):
        e = _屬體(T, m.group('A'))
        o, on = T.物('age')
        T.行.append(f"t{T.t} 量({e}, {o}, {T.新(Z._數(m.group('N')))})")
        T.記持(on, e)
        _枝('屬性', 'age·狀態（只寫數字）')
        return True
    return False
還原主動 = True
第二讀 = False
舊指代 = False
舊頂替 = False
點名通報 = '全部'
通報記 = []
追蹤 = None
追蹤帳 = None
還原記 = []
免點名 = set()
後加 = [0]

def _單位單(u):
    u = u.lower()
    return {'inches': 'inch', 'feet': 'foot', 'cm': 'centimeter', 'km': 'kilometer', 'kg': 'kilogram', 'lbs': 'pound', 'lb': 'pound'}.get(u, u[:-1] if u.endswith('s') else u)

def _問屬(T, s):
    後加[0] = 0
    if any((n_ in T.持 for n_ in ('height', 'weight', 'length'))):
        m單_ = re.search(',? in ([a-z]+)\\?$', s)
        if m單_ and _單位單(m單_.group(1)) in ('inch', 'foot', 'centimeter', 'meter', 'mile', 'kilometer', 'yard', 'gram', 'kilogram', 'pound', 'ounce', 'ton', 'millimeter'):
            if getattr(T, '屬單位', set()) - {_單位單(m單_.group(1))}:
                raise Z.放棄('問的單位跟題目寫的不一樣（要先換算）：' + m單_.group(1))
            s = s[:m單_.start()] + '?'
            _枝('屬性', '問句·指定單位（跟題目同一個單位）')
        for 全_, 頭_ in getattr(T, '屬別名', {}).items():
            s = re.sub('\\b(?:the|this|that) ' + re.escape(全_) + '\\b', 'the ' + 頭_, s)
        s = s.replace(' mass', ' weight')
        s = re.sub('^What (?:is|was) the (?:total |full |entire |whole )?(length|weight|height) of (the [a-z]+(?: [a-z]+)?)\\?$', lambda m_: {'length': 'How long is ', 'weight': 'How much does ', 'height': 'How tall is '}[m_.group(1)] + m_.group(2) + (' weigh?' if m_.group(1) == 'weight' else '?'), s)
        m它_ = re.match('^(?:What (?:is|was) its (?:total |full |entire |whole )?(length|weight|height)|How (long|tall|heavy) (?:is|was) it|How much does it (weigh))\\?$', s)
        if m它_:
            名_ = {'long': 'length', 'tall': 'height', 'heavy': 'weight', 'weigh': 'weight'}.get(m它_.group(2) or m它_.group(3), m它_.group(1))
            虛_ = {v_[0] for k_, v_ in T.名.items() if '~' in k_}
            有_ = [a_ for a_ in T.持.get(名_, []) if a_ not in 虛_]
            if len(有_) == 1 and T.t == 0:
                _枝('屬性', '問句·its（只有一個主體有這個屬性）')
                return [f"問 {有_[0]}.{T.名['物:' + 名_][0]} @ t0"]
    s = re.sub(' (?:now|today|currently|right now|in the end|at the end)\\?$', '?', s)
    問起點 = False
    m起 = re.match('^(How (?:tall|old|long|heavy|much) (?:was|is|did|does) .+?)(?: (?:at first|originally|initially|in the beginning|at the start|at the beginning|before(?: [a-z ]+)?|to begin with))\\?$', s)
    if m起 and T.t > 0:
        s = m起.group(1).replace(' was ', ' is ').replace(' did ', ' does ') + '?'
        問起點 = True
        _枝('屬性', '問句·反推（一開始的屬性）')
    if T.t > 0:
        for 名_ in ('age', 'height', 'weight', 'length'):
            if 名_ in T.持:
                o_ = T.名['物:' + 名_][0]
                for e_ in T.持[名_]:
                    if not any((re.match(f'^t0 量\\({e_}, {o_},', L) for L in T.行)):
                        y_ = T.新()
                        T.行[:0] = [f'量 {y_} = ?', f't0 量({e_}, {o_}, {y_})']
    m後 = re.match('^(How old will .+? be) in (\\d+) (?:more )?years\\?$', s)
    if m後 and 'age' in T.持:
        mA = re.match('^How old will ([A-Z][a-z]+) be$', m後.group(1))
        if mA and mA.group(1).lower() in T.名:
            s = f'How old is {_移體(T, mA.group(1), int(m後.group(2)))}?'
            _枝('屬性', '問句·N 年後（位移主體）')
        else:
            s = m後.group(1).replace('How old will', 'How old is').replace(' be', '') + '?'
            後加[0] = int(m後.group(2))
            _枝('屬性', '問句·N 年後（答案 ＋ N）')
    if getattr(T, '屬和', None):
        名_, 值_, 名單_ = T.屬和
        虛們 = {v[0] for k, v in T.名.items() if '~' in k}
        人們 = [T.名[w.lower()][0] for w in 名單_] if 名單_ else [a for a in T.持.get(名_, []) if a not in 虛們]
        前_ = [a for a in getattr(T, '屬和前', None) or [] if a not in 虛們]
        if not 名單_ and len(前_) >= 2:
            人們 = 前_
        if len(人們) >= 2:
            o_ = T.名['物:' + 名_][0]
            T.行.append(f't{T.t} 加總({T.新(值_)}, ' + ', '.join((f'{a}.{o_}' for a in 人們)) + ')')
            T.屬和 = None
    for 名, 問頭 in (('age', 'How old (?:is|was)'), ('height', 'How tall (?:is|was)'), ('weight', 'How (?:much|heavy) (?:does|did|is)'), ('length', 'How long (?:is|was)')):
        if 名 not in T.持:
            continue
        o = T.名['物:' + 名][0]
        if re.match(f'^(?:What is|What was|How (?:old|much|tall|heavy|long) (?:are|is|do|does)) (?:the |their )?(?:combined|total|sum of (?:the|their)|sum of all (?:the|their)?) ?{名}s?(?: of (?:the|all) [a-z ]+)?\\??$', s) or re.match(f'^What is the (?:sum|total) of (?:their|the) {名}s\\?$', s) or re.match(f'^How (?:much|old|tall|long) (?:do|are) they (?:weigh |measure )?(?:in total|altogether|combined|together)\\?$', s):
            y = T.新()
            虛們 = {v[0] for k, v in T.名.items() if '~' in k}
            if len([a for a in T.持[名] if a not in 虛們]) < 2:
                raise Z.放棄('問合計的屬性，但只有一個主體有這個屬性（另一個沒讀到）')
            _枝('屬性', '問句·合計')
            return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a}.{o}' for a in T.持[名] if a not in 虛們)) + ')', f'問 {y}']
        m = (re.match(f'^{問頭} (?P<A>{_ENT}|he|she) weigh(?: now| today| currently| right now)?\\?$', s) if 名 == 'weight' else None) or re.match(f'^{問頭} (?P<A>{_ENT}|he|she)(?: now| today| currently| right now)?\\?$', s) or re.match(f"^What (?:is|was) (?P<A>{_ENT})(?:'s)? (?:{名}|current {名})(?: now)?\\?$", s)
        if m:
            w = m.group('A')
            w = re.sub('^(?:His|Her|Their|My|his|her|their|my) [a-z]+ ([A-Z][a-z]+)$', '\\1', w)
            m所 = re.match("^(?P<主>[A-Z][a-z]+)'s (?P<物>[a-z]+)$", w) or re.match('^(?P<主>His|Her|Their|his|her|their) (?P<物>[a-z]+)$', w)
            if m所 and (m所.group('主').lower() in ('his', 'her', 'their') or getattr(T, '所有', {}).get(m所.group('物')) == m所.group('主')):
                w = m所.group('物')
            k = re.sub('^(?:the|a|an|his|her|their) ', '', w, flags=re.I).lower()
            e = T.末主 if w in ('he', 'she') else T.名[k][0] if k in T.名 else None
            if e is None and w not in ('he', 'she'):
                有屬_ = [(n_, v_[0]) for n_, v_ in T.名.items() if not n_.startswith('物:') and '~' not in n_ and (v_[0] in T.持[名])]
                if len(有屬_) == 1 and k.split() and (set(k.split()) <= set(有屬_[0][0].lower().split())):
                    e = 有屬_[0][1]
                    _枝('屬性', '問句·主體只說了名字的一部分')
            if e is None or e not in T.持[名]:
                raise Z.放棄('問屬性的主體沒有帳')
            _枝('屬性', '問句·一個主體')
            return [f'問 {e}.{o} @ t{(0 if 問起點 else T.t)}']
        if re.match(f'^(?:What is|What was|How (?:old|much|tall|heavy) (?:are|is|do|does)) (?:the |their )?(?:combined|total|sum of (?:the|their)|sum of all (?:the|their)?) ?{名}s?(?: of (?:the|all) [a-z ]+)?\\??$', s) or re.match(f'^What is the (?:sum|total) of (?:their|the) {名}s\\?$', s):
            y = T.新()
            虛們 = {v[0] for k, v in T.名.items() if '~' in k}
            if len([a for a in T.持[名] if a not in 虛們]) < 2:
                raise Z.放棄('問合計的屬性，但只有一個主體有這個屬性（另一個沒讀到）')
            _枝('屬性', '問句·合計')
            return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a}.{o}' for a in T.持[名] if a not in 虛們)) + ')', f'問 {y}']
    return None

def _問初(T, s):
    m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:did|does|was|were) (?P<S>[A-Z][a-z]+|he|she|there|the [a-z]+) (?:have |start with |own |begin with |bring )?(?:at first|originally|initially|in the beginning|at the start|at the beginning|to begin with|to start with|before [a-z ]+)\\?$', s)
    if not m:
        return None
    X = 'dollar' if m.group('X') in ('money', 'much money') else m.group('X')
    格 = _找(T, X)
    S = m.group('S')
    if S in ('he', 'she') and T.末主:
        格 = [(a, o) for a, o in 格 if a == T.末主]
    elif S[:1].isupper():
        格 = [(a, o) for a, o in 格 if S.lower() in T.名 and a == T.名[S.lower()][0]]
    if len(格) != 1:
        raise Z.放棄('問一開始有多少：要剛好一本帳')
    e, o = 格[0]
    m始_ = next((re.match(f'^t0 量\\({e}, {o}, (y\\d+)\\)$', L) for L in T.行 if re.match(f'^t0 量\\({e}, {o}, (y\\d+)\\)$', L)), None)
    if m始_:
        _枝('問句', '反推·一開始有多少（題目說過有、沒說多少）')
        return [f'問 {m始_.group(1)}']
    if any((re.match(f'^t0 量\\({e}, {o},', L) for L in T.行)):
        raise Z.放棄('問一開始有多少，但起始量已經寫了')
    y = T.新()
    T.行[:0] = [f'量 {y} = ?', f't0 量({e}, {o}, {y})']
    _枝('問句', '反推·一開始有多少')
    return [f'問 {y}']

def _事比(T, e, 動原, 參, g):
    _枝('比較', '事件量比較')
    y = T.新()
    T.行.append(f'量 {y} = ?')
    T.t += 1
    k = T.新(Z._數(g['值']))
    if g['型'] == '倍':
        T.行.append(f"t{T.t} 比較({y}, {參['變']}, {參['o']}, 倍 {k})")
    elif g['向'] == 'more':
        T.行.append(f"t{T.t} 比較({y}, {參['變']}, {參['o']}, 差 {k})")
    else:
        T.行.append(f"t{T.t} 比較({參['變']}, {y}, {參['o']}, 差 {k})")
    持 = T.持.get(參['on'], [])
    主體 = e if 參['主體'] == 參['誰'] or e in 持 else 參['主體']
    T.行.append(f"t{T.t} {參['移']}({主體} -> 外, {參['o']}, {y})" if 參['方'] == '-' else f"t{T.t} {參['移']}(外 -> {主體}, {參['o']}, {y})")
    T.記持(參['on'], 主體)
    T.事[e, 動原] = T.末事 = dict(參, 變=y, 誰=e, 主體=主體)
_整體名 = {'person', 'people', 'child', 'student', 'camper', 'member', 'kid', 'guest', 'employee', 'worker', 'passenger', 'player', 'participant', 'visitor', 'pupil', 'attendee', 'resident', 'customer'}

def _整體補和(T):
    for L in list(T.行):
        m = re.match('^t(\\d+) 比較\\(((?:人|處)\\d+)\\.(物\\d+), ((?:人|處)\\d+)\\.(物\\d+), (物\\d+), 差 ', L)
        if not m or m.group(2) != m.group(4):
            continue
        e2, oa, ob = (m.group(2), m.group(3), m.group(5))
        名物 = {v[0]: k[2:] for k, v in T.名.items() if k.startswith('物:')}
        na, nb = (名物.get(oa, ''), 名物.get(ob, ''))
        if _另一半.get(_單頭名(na)) != _單頭名(nb):
            continue
        if any((re.search(f'量\\({e2}, (?:{oa}|{ob}),|-> {e2}, (?:{oa}|{ob}),|加總\\([^)]*{e2}\\.(?:{oa}|{ob})\\b', L2) for L2 in T.行 if '【預設】' not in L2)):
            continue
        整 = [(mm.group(1), mm.group(2), mm.group(3)) for L2 in T.行 for mm in [re.match('^t0 量\\(((?:人|處)\\d+), (物\\d+), x\\d+=(\\d+(?:\\.\\d+)?)\\)', L2)] if mm and 名物.get(mm.group(2), '') in _整體名]
        if len(整) != 1:
            continue
        e1, _ow, 值 = 整[0]
        if [k_ for k_, hs_ in T.持.items() if (e1 in hs_ or e2 in hs_) and k_ not in (na, nb, 名物.get(_ow, ''))]:
            continue
        名體 = {v[0]: k for k, v in T.名.items() if not k.startswith('物:')}
        if e1 != e2:
            if 名體.get(e2) != '那裡':
                continue
            T.行[:] = [re.sub(f'\\b{e2}\\b', e1, L2) for L2 in T.行]
            for k_ in (na, nb):
                T.持[k_] = [e1 if x_ == e2 else x_ for x_ in T.持.get(k_, [])]
        T.行.append(f't0 加總({T.新(Fraction(值))}, {e1}.{oa}, {e1}.{ob})')
        _枝('比較', '整體＝一對部分相加（補一列加總）')
        return

def _比較補時(T):
    for i_, L in enumerate(list(T.行)):
        m = re.match('^t(\\d+) 比較\\(((?:人|處)\\d+)\\.(物\\d+), ((?:人|處)\\d+)\\.(物\\d+), (.+)$', L.split('#')[0].rstrip())
        if not m or int(m.group(1)) >= T.t:
            continue
        tc, a, oa, b, ob = (int(m.group(1)), m.group(2), m.group(3), m.group(4), m.group(5))

        def 動過(e, o, 前=None, 後=None):
            for j_, L2 in enumerate(T.行):
                if j_ == i_ or '【預設】' in L2:
                    continue
                m2 = re.match('^t(\\d+) ', L2)
                t2 = int(m2.group(1)) if m2 else 0
                if 前 is not None and t2 > 前:
                    continue
                if 後 is not None and t2 <= 後:
                    continue
                if re.search(f'量\\({e}, {o},|-> {e}, {o},|\\({e} -> \\S+, {o},|{e}\\.{o}\\b', L2):
                    return True
            return False
        if 動過(a, oa) or 動過(b, ob, 前=tc) or (not 動過(b, ob, 後=tc)):
            continue
        T.行[i_] = re.sub('^t\\d+ ', f't{T.t} ', L, count=1)
        _枝('比較', '關係先說、對照的數量後來才出現 → 那一列移到現在')

def _核問總稱(T, q, 問行):
    m = re.match('^How many ([a-z][a-z\\- ]*?) ' + _字.選('樹·問句助動詞乙') + '\\b', q)
    m格 = re.match('^問 ((?:人|處)\\d+)\\.(物\\d+) @', 問行[-1]) if 問行 else None
    if not m or not m格:
        return
    X = re.sub('^(?:[a-z]+) of ', '', m.group(1)) if re.match('^(?:baskets?|boxes|box|bags?|crates?|cartons?|trays?|jars?|bottles?|cups?|pieces?|packs?|bunches|bundles?|buckets?|sacks?|cans?) of ', m.group(1)) else m.group(1)
    if ' of ' in X:
        return
    T.帶形 = False
    頭 = Z._物(X).split()[-1]
    T.帶形 = True
    名物 = {v[0]: k[2:] for k, v in T.名.items() if k.startswith('物:')}
    on = 名物.get(m格.group(2), '')
    if not on or 頭 in on.split() or on in getattr(T, '活', {}):
        return
    try:
        import 英文讀解_上位 as _上
        屬 = lambda k: bool(_上._屬(k.split()[-1], 頭) or _上._屬(k, 頭))
    except Exception:
        return
    try:
        if 屬(on) and any((k != on and m格.group(1) in hs and 屬(k) for k, hs in T.持.items() if k not in getattr(T, '活', {}))):
            raise Z.放棄('問的是總稱（' + 頭 + '），答的只是其中一種（' + on + '），同一個帳主還有別種')
    except Z.放棄:
        raise
    except Exception:
        return

def _of唯一(T, X):
    頭_ = X.split(' of ')[0].split()[-1]
    頭_ = 頭_[:-1] if 頭_.endswith('s') else 頭_
    後_ = {m_.group(1) for s_ in getattr(T, '身句', []) for m_ in re.finditer('\\b' + re.escape(頭_) + '(?:s|es)? of (?:[a-z\\-]+ )?([a-z\\-]+)', s_.lower())}
    問後_ = X.split(' of ')[1].split()[-1]
    return 後_ <= {問後_}

def _找上位(T, X, 只=None):
    T.帶形 = False
    頭 = Z._物(X)
    T.帶形 = True
    if ' of ' in X:
        return []
    頭 = 頭.split()[-1]
    if 頭 in ('dollar', 'cent', 'money', 'coin', 'bill', 'hour', 'minute', 'day', 'week', 'year', 'mile', 'pound', 'people', 'person', 'thing', 'item'):
        return []
    種 = [k for k in T.持 if k not in getattr(T, '活', {}) and k not in ('age', 'height', 'weight', 'length') and T.持[k] and (只 is None or 只 in T.持[k])]
    if len(種) < 2:
        return []
    if any((re.match(f'^t(\\d+) 比較\\(', L_) and int(re.match('^t(\\d+)', L_).group(1)) < T.t for L_ in T.行)):
        return []
    try:
        import 英文讀解_上位 as _上
    except Exception:
        _上 = None

    def 屬(k):
        if 頭 in k.split()[:-1]:
            return True
        try:
            return bool(_上 and (_上._屬(k.split()[-1], 頭) or _上._屬(k, 頭)))
        except Exception:
            return False
    if not all((屬(k) for k in 種)):
        return []
    _枝('問句', '上位詞·問的是幾種東西的總稱')
    return [(e, T.名['物:' + k][0]) for k in 種 for e in T.持[k] if 只 is None or e == 只]

def _找(T, X):
    X = re.sub('^(%s) of .*$' % 'packs?|packets?|packages?|boxes|box|bags?|crates?|cases?|cartons?|baskets?|bushels?|loads?|truckloads?|jars?|bottles?|cans?|trays?|sets?|pairs?|bundles?|bunches|bunch|rows?|stacks?|piles?|batches|batch|groups?|teams?|shelves|shelf|cages?|tanks?|buckets?|barrels?|sacks?|containers?|tubs?|racks?|decks?|rolls?|reams?|bags', '\\1', X)
    X = re.sub('^(pounds?|ounces?|oz|lbs?|kg|kilograms?|grams?|liters?|litres?|gallons?|quarts?|pints?|cups?|ml|milliliters?|feet|foot|inch|inches|yards?|meters?|miles?|km|kilometers?|tons?|acres?) of (?:the |his |her |their )?([a-z]+(?: [a-z]+)?)$', '\\2 \\1', X)
    T.帶形 = False
    頭 = Z._物(X)
    T.帶形 = True
    頭 = getattr(T, '別', {}).get(頭, 頭)
    T.帶形 = True
    全鍵 = Z._物(X) if len(X.split()) >= 2 else None
    全鍵 = (' '.join((w for w in X.lower().split()[:-1] if w not in ('the', 'of', 'total', 'more'))) + ' ' + 頭).strip() if len(X.split()) >= 2 else None
    out, 活出 = ([], [])
    活 = getattr(T, '活', {})
    問詞 = getattr(T, '問詞', set())
    for 鍵, 持 in T.持.items():
        if 鍵 == 頭 or 鍵.split()[-1] == 頭:
            代 = T.名['物:' + 鍵][0]
            if 鍵 in 活:
                if 活[鍵] in 問詞 or any((len(w_) > 3 and w_.startswith(活[鍵][:max(3, len(活[鍵]) - 1)]) for w_ in 問詞)):
                    活出 += [(e, 代) for e in 持]
                continue
            out += [(e, 代) for e in 持]
    if 全鍵 and 全鍵 != 頭 and 活出 and (len({o_ for _e, o_ in 活出}) > 1):
        修們_ = [w_ for w_ in 全鍵.split()[:-1]]
        準活_ = [(e_, o_) for e_, o_ in 活出 if all((w_ in next((k_[2:] for k_, v_ in T.名.items() if k_.startswith('物:') and v_[0] == o_), '').split() for w_ in 修們_))]
        if 準活_ and len(準活_) < len(活出):
            return 準活_
    if 全鍵 and 全鍵 != 頭 and (not 活出):
        準 = [(e, T.名['物:' + 全鍵][0]) for e in T.持.get(全鍵, [])] if '物:' + 全鍵 in T.名 else []
        有修 = [k for k in T.持 if k.split()[-1] == 頭 and len(k.split()) >= 2]
        if 準:
            return 準
        if 有修 and all((全鍵.split()[0] not in k.split() for k in 有修)) and (not any((k == 頭 for k in T.持))):
            return []
        同頭 = [k for k in T.持 if k == 頭 or k.split()[-1] == 頭]
        if len(同頭) >= 2 and 有修 and (not any((w in k.split() for w in 全鍵.split()[:-1] for k in 有修))) and (全鍵.split()[0] not in ('many', 'much', 'all', 'different', 'total', 'whole', 'such', 'these', 'those', 'new', 'more')):
            return []
    if not 活出 and (not out) and (not getattr(T, '_找量詞中', False)) and (len(X.split()) == 1):
        for s_ in getattr(T, '身句', []):
            m量_ = re.search('\\b\\d[\\d,]* ' + re.escape(頭) + '(?:s|es)? of ((?:[a-z\\-]+ ){0,2}[a-z\\-]+)', s_.lower())
            if m量_:
                T._找量詞中 = True
                try:
                    r量_ = _找(T, m量_.group(1))
                finally:
                    T._找量詞中 = False
                if r量_:
                    _枝('問句', '問的是量詞（N strips of colored paper 的 strips）')
                    return r量_
    return 活出 or out
_問擋 = re.compile('\\b(?:if|than|compared|each|every|per|average|more|fewer|less|need|needs|needed|at first|in the beginning|originally|initially|before|twice|half|times|percent|must|should|likely|fast|long|old|other|another|rest|not|only|least|most|enough|profit|change|cost|costs|price|worth|after|\\d+)\\b|%')

def _缺每的種(T, 容器頭):
    種 = [k_ for k_ in T.持 if k_.split()[-1] == 容器頭 and T.持[k_]]
    if len(種) < 2:
        return None
    for k_ in 種:
        if not any((e_.get('用') and e_['A'].split()[-1] == 容器頭 and (' ' not in e_.get('A全', e_['A']) or e_.get('A全') == k_) for e_ in T.每)):
            return k_
    return None

def _在上游(T, 容器頭, 物碼):
    物名 = next((k_[2:] for k_, v_ in T.名.items() if k_.startswith('物:') and v_[0] == 物碼), None)
    if not 物名:
        return False
    看, 待 = (set(), [物名.split()[-1]])
    while 待:
        b = 待.pop()
        for e_ in T.每:
            if e_['B'].split()[-1] == b and e_['A'].split()[-1] not in 看:
                看.add(e_['A'].split()[-1])
                待.append(e_['A'].split()[-1])
    return 容器頭 in 看

def _問格(T, s):
    s = re.sub('^(?:In total|Altogether|In all|Together|Including [A-Z][a-z]+), (?=how)', '', s, flags=re.I)
    s = s[0].upper() + s[1:]
    s = re.sub('^How much money, in dollars,', 'How much money', s)
    m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\-/ ]*?) ' + _字.選('樹·問句助動詞全') + ' (?P<R>.*?)\\??$', s)
    if not m:
        raise Z.放棄('問句這版不認：' + s[:60])
    if _問擋.search(s):
        _守('問句這版不認（有擋字）', s[:60])
    X, R = (m.group('X'), m.group('R'))
    if re.search('\\d', R) and (not re.search('\\bthe \\d+ [a-z]+\\b', R)):
        raise Z.放棄('問句裡有數字沒讀到：' + s[:60])
    X = 'dollar' if X in ('money', 'much money') else X
    格 = _找(T, X) or _找上位(T, X)
    if not 格:
        raise Z.放棄('問的物沒有帳')
    合 = bool(re.search('\\b(?:in total|altogether|in all|combined|together|total)\\b', R))
    名們 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', R)]
    名鍵 = [w.lower() for w in 名們 if w.lower() in T.名]
    處 = re.search('\\b' + _字.選('樹·處所介詞') + ' ' + _字.選('樹·處所限定詞') + '?([a-z]+(?: [a-z]+)?)$', re.sub('\\b' + _字.選('樹·處所合計尾') + '\\b', '', R).strip())
    if 名們 and len(名鍵) != len(名們):
        raise Z.放棄('問的人沒有帳')
    if 名鍵:
        體們 = {T.名[k][0] for k in 名鍵}
        格 = [(a, o) for a, o in 格 if a in 體們]
    elif re.match('^(?:he|she|it)\\b', R) and T.末主:
        格 = [(a, o) for a, o in 格 if a == T.末主]
    elif 處 and (not re.match('^(?:they|the \\d|there)\\b', R)):
        k = 處.group(1)
        k2 = [x for x in (k, k.split()[-1]) if x in T.名 and (not x.startswith('物:'))]
        if k2:
            格 = [(a, o) for a, o in 格 if a == T.名[k2[0]][0]]
        elif getattr(T, '處屬', {}).get(k) or getattr(T, '處屬', {}).get(k.split()[-1]):
            主_ = getattr(T, '處屬', {}).get(k) or T.處屬.get(k.split()[-1])
            格 = [(a, o) for a, o in 格 if a == 主_]
            _枝('問句', '問地點·地點是某人的延伸')
        elif k not in ('total', 'all'):
            同尾_ = sorted({x for x in T.名 if not x.startswith('物:') and (x.split()[-1] == k.split()[-1] or (x.split()[0] == k.split()[-1] and ' of ' in x))})
            if len(同尾_) == 1 and any((a == T.名[同尾_[0]][0] for a, _o in 格)):
                格 = [(a, o) for a, o in 格 if a == T.名[同尾_[0]][0]]
                _枝('問句', '問地點·只有一個同名的地方')
            elif k.split()[0] in ('one', 'a', 'an', 'each', 'every', 'single', 'another') or (_在上游(T, _單頭名(k), 格[0][1] if 格 else '') and k.split()[-1] == _單頭名(k)):
                raise Z.放棄('問一個容器裡有幾個（不是全部），這版不寫：' + k)
            elif len(格) == 1 and ' ' not in k.strip() and _在上游(T, _單頭名(k), 格[0][1]) and _缺每的種(T, _單頭名(k)):
                raise Z.放棄('問全部的 ' + k + '，但其中一種（' + _缺每的種(T, _單頭名(k)) + '）每個有幾個沒說')
            elif len(格) == 1 and _在上游(T, _單頭名(k), 格[0][1]):
                _枝('問句', '問地點·地點是裝這個東西的那一層（每 A 有 N B 的 A）')
            elif k in getattr(T, '那裡名', set()) and '那裡' in T.名 and 格 and all((a == T.名['那裡'][0] for a, _o in 格)):
                _枝('問句', '問地點·就是前面交代的那個場合（東西記在「那裡」）')
            else:
                raise Z.放棄('問的地方沒有帳：' + k)
    elif re.match('^(?:he|she|it)\\b', R) and len(格) == 1 and ('那裡' in T.名) and (格[0][0] == T.名['那裡'][0]) and len(T.名) and (not any((val[1] == '人' for val in T.名.values()))):
        _枝('問句', '一格·全題只有一堆（he／she 沒有自己的帳）')
    elif re.match('^the [a-z]+(?: [a-z]+)? (?:have|has|had|own|owns|now have|now has)\\b', R):
        k = re.match('^the ([a-z]+(?: [a-z]+)?) ', R).group(1)
        if k in T.名 and (not k.startswith('物:')):
            格 = [(a, o) for a, o in 格 if a == T.名[k][0]]
        elif k.split()[0] in ('whole', 'entire', 'total', 'combined', 'all', 'two', 'three', 'four', 'both', 'other', 'rest'):
            pass
        else:
            raise Z.放棄('問的主體沒有帳（修飾語對不上）：' + k)
    elif re.match('^it [a-z]+(?: (?:altogether|in total|in all))?$', R) and len(格) == 1 and (not any((val[1] == '人' for val in T.名.values()))):
        _枝('問句', '一格·it（題裡只有一個東西有這個量）')
    elif not re.match('^(?:they|there|the )', R):
        raise Z.放棄('問句這版不認：' + s[:60])
    if not 格:
        raise Z.放棄('問的人沒有這個物的帳')
    if len({o for _a, o in 格}) > 1 and (not 合) and (len({a for a, _o in 格}) > 1):
        _守('問句沒說合計、帳上卻有多人多物')
    return 格

def _問差(T, s):
    m = re.match('^How (?:many|much) (?P<D>more|fewer|less) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|will|has|have|had|is|are|was|were) (?P<A>[A-Z][a-z]+) (?:[a-z]+ )?(?:more )?(?:than|compared to) (?P<B>[A-Z][a-z]+)\\?$', s)
    if not m:
        m2 = re.match('^How (?:many|much) (?P<D>more|fewer|less) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|has|have|had) (?P<A>[A-Z][a-z]+) (?:have|has|had|own|get|make|buy|collect)\\?$', s)
        if not m2 or m2.group('A').lower() not in T.名:
            return None
        if T.每:
            T.帶形 = False
            try:
                _每乘2(T, Z._物(m2.group('X')))
            finally:
                T.帶形 = True
        格 = _找(T, m2.group('X'))
        ea = T.名[m2.group('A').lower()][0]
        fa = [(a, o) for a, o in 格 if a == ea]
        fb = [(a, o) for a, o in 格 if a != ea]
        if len(fa) != 1 or len(fb) != 1 or fa[0][1] != fb[0][1]:
            raise Z.放棄('問差（沒寫跟誰比）：帳上要剛好兩個人各一筆')
        y = T.新()
        大, 小 = (fa[0], fb[0]) if m2.group('D') == 'more' else (fb[0], fa[0])
        _枝('問句', '差（沒寫 than，帳上剛好兩個人）')
        return [f't{T.t} 比較({大[0]}.{大[1]}, {小[0]}.{小[1]}, {大[1]}, 差 {y}=?)', f'問 {y}']
    ka, kb = (m.group('A').lower(), m.group('B').lower())
    if ka not in T.名 or kb not in T.名:
        raise Z.放棄('問差的人沒有帳')
    格 = _找(T, m.group('X'))
    fa = [(a, o) for a, o in 格 if a == T.名[ka][0]]
    fb = [(a, o) for a, o in 格 if a == T.名[kb][0]]
    if len(fa) != 1 or len(fb) != 1 or fa[0][1] != fb[0][1]:
        raise Z.放棄('問差的兩邊各要剛好一筆同物的帳')
    y = T.新()
    大, 小 = (fa[0], fb[0]) if m.group('D') == 'more' else (fb[0], fa[0])
    return [f't{T.t} 比較({大[0]}.{大[1]}, {小[0]}.{小[1]}, {大[1]}, 差 {y}=?)', f'問 {y}']

def _價名(T, X):
    _帶 = getattr(T, '帶形', False)
    T.帶形 = True
    try:
        return T.物(X)[1]
    except Exception:
        return Z._物(X)
    finally:
        T.帶形 = _帶

def _價(T, on):
    if on in T.價:
        return T.價[on]
    c = [v for k, v in T.價.items() if k.split()[-1] == on.split()[-1]]
    return c[0] if len(c) == 1 else None

def _出買(T, 花費, 向='花'):
    o花, on花 = T.物(('spend' if 向 == '花' else 'earn') if 花費 else 'dollar')
    人 = []
    其他 = [b for b in T.買 if b.get('向', '花') != 向]
    for b in [b for b in T.買 if b.get('向', '花') == 向]:
        T.t += 1
        if '總' in b:
            y = T.新(b['總'])
        else:
            p = b.get('p') if b.get('p') is not None else _價(T, b['on'])
            if p is None:
                raise Z.放棄('買的東西不知道價錢：' + b['on'])
            y = T.新()
            T.行.append(f'量 {y} = ?')
            T.行.append(f"t{T.t} 比較({y}, {b['n']}, {o花}, 倍 {(p if isinstance(p, str) else T.新(p))})")
            T.價用 = True
        T.行.append(f"t{T.t} 移轉(外 -> {b['e']}, {o花}, {y})" if 花費 or 向 == '賺' else f"t{T.t} 移轉({b['e']} -> 外, {o花}, {y})")
        T.記持(on花, b['e'])
        if b['e'] not in 人:
            人.append(b['e'])
    T.買 = 其他
    return (人, o花)

def _調後(T, 人, o花):
    if len(人) == 1:
        格 = f'{人[0]}.{o花}@t{T.t}'
        前 = []
    else:
        y = T.新()
        前 = [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a}.{o花}' for a in 人)) + ')']
        格 = y
    if not T.調:
        return (前 + ([f"問 {格.split('@')[0]} @ t{T.t}"] if len(人) == 1 else [f'問 {格}']), 格)
    for _名, f in T.調:
        z = T.新()
        T.行 += 前
        前 = []
        T.行.append(f'量 {z} = ?')
        T.t += 1
        T.行.append(f"t{T.t} 比較({格}, {z}, {T.物('net')[0]}, 倍 {T.新(1 / f)})")
        格 = z
    T.調 = []
    return ([f'問 {格}'], 格)
_預期動 = '(?:wants?|wanted|plans?|planned|hopes?|hoped|intends?|intended|needs?|needed|would like|is going|are going|was going|is planning|are planning|was planning|is hoping|would love)'

def 句態(s):
    if re.search('\\b' + _預期動 + ' to [a-z]+\\b|\\b(?:will|shall|is about to|are about to)\\b', s):
        return '未來'
    try:
        R = G.讀句(s)
        動 = next((r for r in R if r['詞性'] in ('v', '助')), None)
    except Exception:
        動 = None
    if 動 is None:
        return '現在'
    w = 動['原字'].lower()
    if w in ('had', 'was', 'were', 'did', 'got', 'bought', 'ate', 'gave', 'took', 'made', 'sold', 'found', 'lost', 'ran', 'saw', 'sent', 'spent', 'won', 'wrote', 'drank', 'caught', 'paid', 'brought', 'kept', 'left', 'built', 'grew', 'drew', 'threw', 'went', 'came', 'put', 'read') or (w.endswith('ed') and w != 動.get('原形', '')):
        return '過去'
    return '現在'
_搬動詞 = '(?:moves?|moved|transfers?|transferred|pours?|poured|puts?|places?|placed|stores?|stored|loads?|loaded|unloads?|unloaded|removes?|removed|takes?|took|carries|carried|shifts?|shifted|adds?|added|drops?|dropped|returns?|returned)'

def _寫場所搬(T, s):
    m = re.match(f'^(?:(?:Then|Later|Next|After that|Finally|Meanwhile|At the (?:first|second|third|next|last) stop),? )?(?P<S>[A-Z][a-z]+|He|She|They|The [a-z]+|His [a-z]+|Her [a-z]+|[A-Z][a-z]+ and [A-Z][a-z]+|Workers|Helpers|Staff|Volunteers) (?:then |also |later )?(?P<V>{_搬動詞})(?P<出> out| off)? (?P<N>\\d+(?:\\.\\d+)?)(?P<多> more| additional| extra| new| other)? ?(?P<R>.*?)\\.?$', s)
    if not m:
        return False
    R = ' ' + re.sub('\\bback (?=(?:into|onto|to|in|on) )', '', m.group('R').strip())
    if re.search('\\b(?:one of the|either|each|every|per|half|twice|times|percent|of the remaining|of them)\\b|%|\\d', R):
        if re.search('\\b(?:one of the|either)\\b', R) and re.search('\\b(?:from|out of|off|into|onto|to|in|on)\\b', R):
            raise Z.放棄('搬到／搬出哪一個地方不知道（one of the／either）：' + s[:50])
        return False
    介出, 介入 = ('(?:from|out of|off)', '(?:back into|back onto|back to|into|onto|inside|to|in|on)')
    片 = re.split(f" (?=(?:{介出}|{介入}) {_字.選('樹·名詞片語頭')})", R.strip())
    X = 片[0].strip() if 片 and (not re.match(f'^(?:{介出}|{介入}) ', 片[0].strip())) else ''
    段們 = 片[1:] if X else 片
    X = re.sub(' (?:for|to) (?:[a-z]+ ?){1,3}$', '', X) if re.search(' (?:for (?:repairs?|dinner|lunch|a [a-z]+|the [a-z]+)|to (?:read|eat|use|wash|fix|clean|share))$', X) else X
    出處 = 入處 = None
    for p in 段們:
        p = re.sub(' (?:for (?:repairs?|dinner|lunch|breakfast|a [a-z]+|the [a-z]+|[a-z]+ing)|to (?:read|eat|use|wash|fix|clean|share|dry))$', '', p.strip())
        mo = re.match(f'^(?P<介>{介出}|{介入}) (?:the |a |an |his |her |their |its )?(?P<P>[A-Za-z][A-Za-z0-9 ]*?)$', p)
        if not mo:
            return False
        if re.match(介出 + '$', mo.group('介')):
            if 出處 is not None:
                return False
            出處 = mo.group('P').strip().lower()
        else:
            if 入處 is not None:
                return False
            入處 = mo.group('P').strip().lower()
    if m.group('出') and 出處 is None and (入處 is None):
        return False
    if 出處 is None and 入處 is None:
        return False

    def 體(k):
        if k in T.名 and (not k.startswith('物:')):
            return T.名[k][0]
        屬_ = getattr(T, '處屬', {})
        return 屬_.get(k) or 屬_.get(k.split()[-1])
    e出, e入 = (體(出處) if 出處 else None, 體(入處) if 入處 else None)
    候地 = [e for e in (e出, e入) if e]
    if not 候地:
        return False
    種們 = [k for k in T.持 if k not in getattr(T, '活', {}) and any((e in T.持[k] for e in 候地))]
    if X:
        T.帶形 = False
        頭 = Z._物(X).split()
        T.帶形 = True
        Xw = set(頭)
        中 = [k for k in 種們 if k.split()[-1] == 頭[-1] or set(k.split()) <= Xw or Xw <= set(k.split()) or (set(k.split()) & Xw and len(種們) == 1 and re.search('\\bof\\b', X))]
    else:
        中 = list(種們)
    if len(中) != 1:
        return False
    on = 中[0]
    o = T.名['物:' + on][0]
    主鍵 = re.sub('^(?:the|his|her) ', '', m.group('S').lower())
    主體 = 體(主鍵) or (T.末主 if m.group('S') in ('He', 'She') else None)
    if 主體 and 主體 in T.持.get(on, []):
        return False
    if 出處 and (not e出) and 入處 and (not e入):
        return False
    if 入處 and (not e入):
        return False
    if e出 and on not in [k for k in T.持 if e出 in T.持[k]]:
        return False
    if e入 and on not in [k for k in T.持 if e入 in T.持[k]]:
        return False
    if e出 and e入 and (e出 == e入):
        return False
    T.t += 1
    _寫搬(T, e出 or '外', e入 or '外', o, T.新(Z._數(m.group('N'))))
    _枝('存量', '場所搬運（做的人不是帳主：從哪裡到哪裡照句子寫的）')
    T.__dict__.setdefault('搬者', {}).setdefault(o, set()).add(主鍵 if m.group('S') not in ('He', 'She', 'They') else '?')
    return True

def _寫態(T, s):
    n0 = len(T.行)
    m放 = re.match('^(?:[A-Z][a-z]+|He|She|They|The [a-z]+) (?:then |also )?(?:puts?|places?|placed|drops?|dropped|moves?|moved|pours?|poured|stores?|stored|sets?|adds?|added|loads?|loaded|dumps?|dumped|empties|emptied) (?:them|it|those|these)(?: all)? (?:into|in|onto|on|to|inside) (?:the |a |an |his |her |their )?(?P<Q>[a-z][a-z ]*?)\\.?$', s)
    if m放 and T.行:
        m上 = re.match('^(t\\d+ 移[轉動]\\()((?:人|處)\\d+) -> 外(, (物\\d+), .+)$', T.行[-1])
        if m上:
            q鍵 = m放.group('Q').strip().lower()
            名物0 = {v[0]: k[2:] for k, v in T.名.items() if k.startswith('物:')}
            on0 = 名物0.get(m上.group(4), '')
            if q鍵 in T.名 and (not q鍵.startswith('物:')) and (T.名[q鍵][0] in T.持.get(on0, [])) and (T.名[q鍵][0] != m上.group(2)):
                T.行[-1] = f'{m上.group(1)}{m上.group(2)} -> {T.名[q鍵][0]}{m上.group(3)}'
                _枝('存量', '拿出來再放到某處：上一列的去處接上')
                return None
            raise Z.放棄('拿出來的東西放到哪裡：那個地方沒有這種東西的帳：' + q鍵)
    m未_ = re.match('^' + _字.選('樹·句首連詞') + '?([A-Z][a-z]+) ' + _字.選('樹·起量持有動詞') + ' ' + _字.選('樹·不定量') + '\\b', s) if not re.search('\\d', s) else None
    if m未_:
        T.__dict__.setdefault('未知起始', set()).add(m未_.group(1).lower())
    if re.match('^[A-Z][a-z]+ing\\b(?: away| out| up)? \\$?\\d', s):
        raise Z.放棄('沒有主詞的動名詞片段（Selling 38 pencils.）：誰做的、哪個帳在動不知道：' + s[:40])
    if _寫場所搬(T, s):
        return None
    r = _寫態0(T, s)
    for on活_, 動活_ in getattr(T, '活', {}).items():
        if on活_.startswith(動活_ + ' ') and any((k事_[1] == 動活_ and v事_.get('on') == on活_[len(動活_) + 1:] for k事_, v事_ in getattr(T, '事', {}).items())):
            raise Z.放棄('同一個動作有的記成送出、有的記成做了多少，加不起來：' + 動活_)
    try:
        低5_ = ' ' + s.lower() + ' '
        給動_ = re.search('\\b' + _字.選('樹·給動詞全') + '\\b', 低5_)
        人們5_ = {k_: v_[0] for k_, v_ in T.名.items() if not k_.startswith('物:') and v_[1] == '人' and (' ' not in k_)}
        for L in T.行[n0:]:
            m5 = re.match('^t\\d+ 移轉\\((外|人\\d+) -> (外|人\\d+), (物\\d+),', L)
            if not m5 or '外' not in (m5.group(1), m5.group(2)) or (not 給動_):
                continue
            碰5_ = {x_ for L2 in T.行[n0:] for x_ in re.findall('人\\d+', L2.split('#')[0])}
            名物5_ = {v_[0]: k_[2:] for k_, v_ in T.名.items() if k_.startswith('物:')}
            有帳5_ = set(T.持.get(名物5_.get(m5.group(3), ''), []))
            for k_, e_ in 人們5_.items():
                if e_ in 有帳5_ and e_ not in 碰5_ and re.search('\\b(?:to|from|by|back to) ' + re.escape(k_) + '\\b', 低5_):
                    raise Z.放棄('給東西的句子點到的人沒有接到帳上：' + k_)
            if m5.group(1) == '外' and re.search('\\b(?:gave|gives|handed|hands|sent|sends|returned|returns|passed|passes|lent|lends)\\b', 低5_) and re.search('\\bto [a-z]+\\b', 低5_) and any((k_ for k_, e_ in 人們5_.items() if e_ == m5.group(2) and re.search('\\bto ' + re.escape(k_) + '\\b', 低5_))) and (re.match('^(?:[A-Za-z ,]*? )?(?:he|she|they)\\b', s.lower()) or any((e_ in 有帳5_ and e_ != m5.group(2) and re.match('^' + re.escape(k_) + '\\b', s.lower()) for k_, e_ in 人們5_.items()))):
                raise Z.放棄('給東西的句子：收的人有了，給的人不見了：' + s[:50])
    except Z.放棄:
        raise
    except Exception:
        pass
    活們_ = getattr(T, '活', {})
    for on活_, 動活_ in 活們_.items():
        if on活_.split()[-1] in ('pair', 'dozen', 'set') and any((k_ != on活_ and v_ == 動活_ for k_, v_ in 活們_.items())):
            raise Z.放棄('同一個動作有的用成組的單位、有的換成了個數，加不起來：' + on活_)
    for L in T.行[n0:]:
        m守 = re.match('^t\\d+ 移轉\\((?:外 -> (人\\d+)|(人\\d+) -> 外), (物\\d+),', L)
        搬名_ = getattr(T, '搬者', {}).get(m守.group(3), set()) if m守 else set()
        if m守 and 搬名_ and ('?' in 搬名_ or any((k_ in 搬名_ for k_, v_ in T.名.items() if v_[0] == (m守.group(1) or m守.group(2))))):
            raise Z.放棄('搬東西的人後來的事件沒接到地方的帳上：' + s[:50])
    try:
        低 = ' ' + s.lower() + ' '
        名物 = {v[0]: k[2:] for k, v in T.名.items() if k.startswith('物:')}
        for L in T.行[n0:]:
            m = re.match('^t\\d+ (?:重複\\(\\S+, )?移[轉動]\\((外|人\\d+|處\\d+) -> (外|人\\d+|處\\d+), (物\\d+),', L)
            if not m or '外' not in (m.group(1), m.group(2)):
                continue
            on = 名物.get(m.group(3), '')
            同頭 = [k for k in T.持 if k.split()[-1] == on.split()[-1]] if on else []
            有的 = {e for k in 同頭 for e in T.持[k]}
            碰到 = {x for L2 in T.行[n0:] for x in re.findall('(?:人|處)\\d+', L2.split('#')[0])}
            處們 = [(k, v[0]) for k, v in T.名.items() if not k.startswith('物:') and v[0].startswith('處') and (v[0] in 有的) and (k != '那裡')]
            介 = "(?:from|into|in|onto|on|out of|off|to|inside) (?:(?:the|a|an|one of the|either the|his|her|their|[a-z]+'s) )?(?:[a-z]+ ){0,2}"
            for k, e in 處們:
                if e in 碰到:
                    continue
                if re.search('\\b' + 介 + re.escape(k) + '\\b', 低):
                    raise Z.放棄('事件提到的地方沒有接到帳上：' + k)
                頭 = k.split()[-1]
                if re.search('\\b' + 介 + re.escape(頭) + '(?:s|es)?\\b', 低) and (not any((e2 in 碰到 for k2, e2 in 處們 if k2.split()[-1] == 頭))):
                    raise Z.放棄('事件提到的地方沒有接到帳上：' + 頭)
    except Z.放棄:
        raise
    except Exception:
        pass
    return r

def _寫態0(T, s):
    if re.search('\\binstead\\.?$', s) and (not re.search('\\binstead of\\b', s)):
        s = re.sub(',? instead\\.?$', '.', s)
        _枝('態', '句尾的 instead（改做這件，照實際事件讀）')
    m否 = re.match("^(?P<S>.+?) (?:(?P<否>did not|didn't|does not|doesn't|do not|don't|never|decided not to|decides not to|chose not to|chooses not to|refused to|refuses to|forgot to|forgets to|failed to|fails to)|(?P<差>almost|nearly)) (?P<V>[a-z]+)\\b(?P<R>.*)$", s)
    if m否 and re.search('\\d', m否.group('R')) and (m否.group('V') not in ('have', 'has', 'had', 'be', 'is', 'are', 'was', 'were', 'know', 'all', 'every', 'half', 'as', 'the', 'a', 'an', 'twice', 'double')) and (not re.match('^\\s*(?:any|all|every|half)\\b', m否.group('R'))):
        if m否.group('V') in ('keep', 'kept', 'save', 'saved', 'hold', 'held', 'retain', 'retained', 'stay', 'stayed', 'remain', 'remained', 'survive', 'survived', 'pass', 'passed', 'attend', 'attended', 'finish', 'finished', 'use', 'used', 'need', 'needed'):
            raise Z.放棄('否定的是保有／完成（did not keep 3＝少了 3）：這版不讀：' + s[:50])
        import 省略還原 as _還n
        動n_ = m否.group('V') if m否.group('差') else _還n._單動(m否.group('V'))
        新n_ = f"{m否.group('S')} {動n_}{m否.group('R')}"
        import copy as _copy
        n0 = len(T.行)
        存_ = {k_: _copy.deepcopy(v_) for k_, v_ in T.__dict__.items() if k_ != '名'}
        _寫(T, 新n_)
        寫的_ = [L_ for L_ in T.行[n0:] if re.search('\\bx\\d+=', L_)]
        T.__dict__.update(存_)
        有的數_ = {m_.group(1) for L_ in 寫的_ for m_ in re.finditer('\\bx\\d+=([\\d./]+)', L_)}
        for 數_ in re.findall('\\d[\\d,]*(?:\\.\\d+)?', 新n_):
            if 數_.replace(',', '') not in 有的數_:
                寫的_.append(f"未實現 {數_.replace(',', '')}")
        未實現列.extend(寫的_)
        列源.append((s, list(寫的_)))
        列源號[len(列源) - 1] = _當前句號[0]
        T.否定態 = getattr(T, '否定態', {})
        T.否定態[s] = '差點' if m否.group('差') else '否定'
        _枝('態', '沒實現的事（' + ('差點' if m否.group('差') else '否定／決定不做') + '）：讀到、不進帳')
        return
    m = re.match('^(?P<S>.+?) ' + _預期動 + ' to (?P<V>[a-z]+)\\b(?P<R>.*)$', s)
    if not m and getattr(T, '上預期主', None):
        m連 = re.match('^(?P<S>' + re.escape(T.上預期主) + ') (?P<V>[a-z]+)\\b(?P<R>.*)$', s)
        if m連 and (not re.search('(?:s|ed)$', m連.group('V'))) and (m連.group('V') not in ('had', 'got', 'bought', 'ate', 'gave', 'took', 'made', 'sold', 'found', 'lost', 'ran', 'saw', 'sent', 'spent', 'won', 'wrote', 'paid', 'kept', 'left', 'put', 'read', 'will', 'can')) and re.match('^[A-Z][a-z]+$', T.上預期主):
            m = m連
    if not m:
        T.上預期主 = None
    if not m or m.group('V') in ('be', 'have', 'know', 'see', 'find', 'figure', 'determine', 'calculate', 'make sure', 'keep', 'save', 'reach', 'get to'):
        if not hasattr(T, '列態'):
            T.列態 = {}
        n0 = len(T.行)
        _寫(T, s)
        態_ = 句態(s)
        for k_ in range(n0, len(T.行)):
            T.列態[k_] = 態_
        return
    import 省略還原 as _還t
    新 = f"{m.group('S')} {_還t._單動(m.group('V'))}{m.group('R')}"
    T.上預期主 = m.group('S')
    n0, 買0 = (len(T.行), len(getattr(T, '買', []) or []))
    _寫(T, 新)
    if not hasattr(T, '列態'):
        T.列態 = {}
    if not hasattr(T, '預期列'):
        T.預期列 = []
    for k_ in range(n0, len(T.行)):
        T.列態[k_] = '未來'
        T.預期列.append(T.行[k_])
    for b_ in (getattr(T, '買', []) or [])[買0:]:
        b_['預期'] = True
    _枝('態', '預期事件（情態拿掉、標成未來）')
    還原記.append((s, 新, ('態·預期事件', m.group(0)[:40], '未來')))

def _買限(T, s):
    買家 = {b['e'] for b in T.買 if b.get('向', '花') == '花'}
    if len(買家) <= 1:
        return
    m = re.search('\\b(?:does|did|do|will|would|should|must|has|have) ([A-Z][a-z]+|he|she|they)\\b', s)
    if not m or m.group(1) == 'they':
        return
    if m.group(1) in ('he', 'she') or m.group(1).lower() not in T.名:
        raise Z.放棄('好幾個人買東西，問的是誰不清楚')
    e = T.名[m.group(1).lower()][0]
    if e not in 買家:
        raise Z.放棄('問的人沒有買東西的帳')
    T.買 = [b for b in T.買 if b['e'] == e or b.get('向', '花') != '花']
    _枝('交易', '問句·只算問到的人買的')

def _問花(T, s):
    m = re.match('^(?:In total, |Altogether, )?(?:How much|How many dollars)(?: money)?(?:, in dollars,)? (?:does|did|do|will|would|must|should|has|have) (?P<S>[A-Z][a-z]+|he|she|they|the [a-z]+)(?: have to| need to| has to)? (?:spend|pay|spent|paid|owe)(?: (?:in total|in all|altogether|total|at the store|for (?:everything|all|his|her|their|the) ?[a-z ]*))?\\?$', s) or re.match('^(?:What is|What was|How much is|How much was) the total (?:cost|price|amount)(?: of [a-z ]+)?\\?$', s) or re.match('^How much (?:does|did|will|would) (?:it|everything|this|that|the [a-z]+|all of (?:it|this|that)) cost(?: (?:in total|in all|altogether|him|her|them))?\\?$', s)
    if not m:
        return None
    if not [b for b in getattr(T, '買', []) if b.get('向', '花') == '花']:
        raise Z.放棄('問花費但帳上沒有購買')
    _買限(T, s)
    _枝('交易', '問句·花費')
    人, o花 = _出買(T, True)
    問行, _格 = _調後(T, 人, o花)
    return 問行

def _問賺(T, s):
    m = re.match('^(?:In total, )?How much(?: money)?(?:, in dollars,)? (?:does|did|do|will|would|has|have) (?P<S>[A-Z][a-z]+|he|she|they|the [a-z]+(?: [a-z]+)?) (?:make|earn|collect|receive|get|made|earned)(?: (?:in total|in all|altogether|from (?:selling|the sale of|his|her|their|the|all) ?[a-z ]*|for [a-z ]+))?\\?$', s) or re.match('^(?:What is|What was|What are|What were|How much is|How much was|How much were) (?:his|her|their|the) total (?:earnings|revenue|income|sales)\\?$', s)
    if not m:
        return None
    if not [b for b in getattr(T, '買', []) if b.get('向') == '賺']:
        return None
    _枝('交易', '問句·收入')
    人, o賺 = _出買(T, True, '賺')
    if len(人) == 1:
        return [f'問 {人[0]}.{o賺} @ t{T.t}']
    y = T.新()
    return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a}.{o賺}' for a in 人)) + ')', f'問 {y}']

def _問零(T, s):
    if not re.match('^How much (?:change|money) (?:does|did|do|will|would|should) (?:[A-Z][a-z]+|he|she|they) (?:get|receive|have|get back|receive back)(?: back| in change| as change)?(?: from the [a-z]+)?\\?$', s) or ('change' not in s and 'back' not in s):
        return None
    if getattr(T, '付', None) is None or not [b for b in getattr(T, '買', []) if b.get('向', '花') == '花']:
        raise Z.放棄('問找零但沒有付款或購買')
    _買限(T, s)
    _枝('交易', '問句·找零')
    人, o花 = _出買(T, True)
    _問行, 格 = _調後(T, 人, o花)
    if len(人) != 1 and '@' in 格:
        raise Z.放棄('找零：付錢的人不只一個')
    T.行 += [x for x in _問行 if not x.startswith('問')]
    o付, _ = T.物('paid')
    if getattr(T, '付張', None):
        y付_ = T.新()
        _枝('交易', '付款·幾張一樣的鈔票（付的錢＝面額 × 張數）')
        T.行 += [f'量 {y付_} = ?', f't{T.t} 比較({y付_}, {T.新(T.付)}, {o付}, 倍 {T.新(T.付張)})', f't{T.t} 量({人[0]}, {o付}, {y付_})']
        T.付張 = None
    else:
        T.行.append(f't{T.t} 量({人[0]}, {o付}, {T.新(T.付)})')
    z = T.新()
    T.付 = None
    return [f"t{T.t} 比較({人[0]}.{o付}, {格}, {T.物('net')[0]}, 差 {z}=?)", f'問 {z}']

def _問均(T, s):
    m = re.match('^What (?:was|is) (?:the|her|his|its|their) average number of (?P<X>[a-z][a-z\\- ]*?)(?: (?:that )?(?:she|he|it|they|[A-Z][a-z]+) [a-z]+| [a-z]+ed(?: out| away| up)?| (?:sold|read|seen|made|lent|sent|given|taken|eaten|caught|built|written|drawn|kept|found|spent)(?: out| away| up)?)?(?: (?:per|each|a) (?P<U>[a-z]+))?(?: (?:over|in|during|for|across|on) (?:those|the|these|all) (?P<N>\\d+) [a-z]+)?\\?$', s) or re.match('^On average, how many (?P<X>[a-z][a-z\\- ]*?) (?:did|does|do|were|was) (?:she|he|it|they|[A-Z][a-z]+|the [a-z]+)(?: [a-z]+)?(?: (?:per|each|a) (?P<U>[a-z]+))?(?: (?:over|in|during|for|across|on) (?:those|the|these|all) (?P<N>\\d+) [a-z]+)?\\?$', s)
    if not m:
        return None
    格 = _找(T, m.group('X'))
    if len(格) != 1:
        全格_ = [(e_, T.名['物:' + k_][0]) for k_, hs_ in T.持.items() for e_ in hs_]
        if len(全格_) == 1 and _單頭名(m.group('X')) in next((k_ for k_ in T.持 if T.持[k_])).split():
            格 = 全格_
    if len(格) != 1:
        raise Z.放棄('問平均：這個東西不是剛好一格')
    a, o = 格[0]
    出筆_ = [i_ for i_, L in enumerate(T.行) if re.search(f'移[轉動]\\({a} -> 外, {o}, x\\d+=', L)]
    if len(出筆_) >= 2 and len(出筆_) == len([L for L in T.行 if re.search(f'[ (]{a}(?:\\.{o})?[ ,)@]', L) and o in L and ('【預設】' not in L)]):
        on原_ = next((k_[2:] for k_, v_ in T.名.items() if k_.startswith('物:') and v_[0] == o))
        o活_, on活_ = T.物('out ' + on原_)
        if not hasattr(T, '活'):
            T.活 = {}
        T.活[on活_] = 'out'
        位_ = a.startswith('處')
        for i_ in 出筆_:
            T.行[i_] = re.sub(f'移[轉動]\\({a} -> 外, {o}, ', f"{('移動' if 位_ else '移轉')}(外 -> {a}, {o活_}, ", T.行[i_])
        T.持[on原_] = [e_ for e_ in T.持.get(on原_, []) if e_ != a]
        T.記持(on活_, a)
        o = o活_
        _枝('問句', '平均·幾筆送出去的改記成做了多少')
    筆 = [L for L in T.行 if re.search(f'移[轉動]\\(外 -> {a}, {o}, x\\d+=', L)]
    別 = [L for L in T.行 if re.search(f'[ (]{a}(?:\\.{o})?[ ,)@]', L) and o in L and (L not in 筆) and ('【預設】' not in L)]
    if len(筆) < 2 or 別:
        raise Z.放棄('問平均：不是單純的幾筆同類事件')
    if m.group('N') and int(m.group('N')) != len(筆):
        raise Z.放棄('問平均：說的次數和讀到的筆數不一樣')
    y = T.新()
    T.行.append(f'量 {y} = ?')
    前 = T.t
    T.t += 1
    T.行.append(f"t{T.t} 比較({a}.{o}@t{前}, {y}, {T.物('unit')[0]}, 倍 {len(筆)})")
    _枝('問句', '平均（合計 ÷ 筆數）')
    return [f'問 {y}']

def _問事(T, s):
    m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:did|does|has|have) (?P<S>[A-Z][a-z]+|he|she) (?P<V>[a-z]+)(?: (?:to|from|into|in|onto|on) (?:[A-Z][a-z]+|(?:his|her|the|a|an) [a-z]+(?: [a-z]+)?))?(?: (?:in total|altogether|in all|away|up|over (?:the|those|these) \\d+ [a-z]+|on (?:the|those|these) \\d+ [a-z]+|during (?:the|those) \\d+ [a-z]+))*\\?$', s)
    if not m or m.group('V') in ('have', 'own', 'had', 'need', 'want', 'get', 'keep', 'hold', 'possess'):
        return None
    try:
        import 英文讀解 as _ER
        動_ = _ER._lem(m.group('V'))
    except Exception:
        動_ = m.group('V')
    S = m.group('S')
    e = T.末主 if S in ('he', 'she') else T.名[S.lower()][0] if S.lower() in T.名 else None
    if e is None:
        return None
    if any((r_.get('主') == e for r_ in T.率)) or any(('重複(' in L_ and f'-> {e},' in L_ for L_ in T.行)):
        return None
    T.帶形 = False
    頭 = Z._物('dollar' if m.group('X') in ('money', 'much money') else m.group('X')).split()[-1]
    T.帶形 = True
    命中 = [(k, n_) for k, n_ in getattr(T, '事數', {}).items() if k[0] == e and k[1] == 動_ and (k[2].split()[-1] == 頭) and (k[2] not in getattr(T, '活', {}))]
    if not 命中:
        return None
    if len(命中) == 1 and 命中[0][1] >= 2:
        列_ = getattr(T, '事列', {}).get(命中[0][0], [])
        頭物_ = {v_[0] for k_, v_ in T.名.items() if k_.startswith('物:') and k_[2:].split()[-1] == 頭}
        進_ = [L_ for L_ in T.行 if re.search(f'移[轉動]\\((?:外|(?:人|處)\\d+) -> {e}, (物\\d+),', L_) and re.search(f'-> {e}, (物\\d+),', L_).group(1) in 頭物_]
        有存_ = any((re.search(f'^t0 量\\({e}, {o_}, (?!0\\b)', L_) for L_ in T.行 for o_ in 頭物_))
        if 列_ and 列_[0][1] == '+' and (len(進_) != len(列_)) and (not 有存_):
            return None
        if len(列_) == 命中[0][1] and len({方_ for _v, 方_ in 列_}) == 1:
            T.帶形, _帶 = (True, T.帶形)
            o_, on_ = T.物('做過 ' + 動_ + ' ' + 命中[0][0][2])
            T.帶形 = _帶
            for 變_, _方 in 列_:
                T.t += 1
                T.行.append(f't{T.t} 移轉(外 -> {e}, {o_}, {變_})')
            _枝('問句', '過去事件的量·幾筆加總')
            return [f'問 {e}.{o_} @ t{T.t}']
    if len(命中) == 1 and 命中[0][1] == 1 and (len({k_ for k_, hs_ in T.持.items() if k_.split()[-1] == 頭 and e in hs_ and (k_ not in getattr(T, '活', {}))}) > 1) and (命中[0][0][2] != 頭):
        return None
    if len(命中) > 1:
        頭物2_ = {v_[0] for k_, v_ in T.名.items() if k_.startswith('物:') and k_[2:].split()[-1] == 頭}
        if not any((re.search(f'^t0 量\\({e}, {o_}, (?!0\\b)', L_) for L_ in T.行 for o_ in 頭物2_)) and (not any((re.search(f'移[轉動]\\({e} -> ', L_) for L_ in T.行))):
            return None
    if len(命中) != 1 or 命中[0][1] != 1:
        raise Z.放棄('問做了多少：同一個動詞有好幾筆事件，這版不加總')
    列1_ = getattr(T, '事列', {}).get(命中[0][0], [])
    事 = T.事.get((e, 動_))
    if 列1_:
        _枝('問句', '問事件的量（做了多少，不是現在有多少）')
        return [f'問 {列1_[0][0]}']
    if not 事 or 事.get('on', '').split()[-1:] != [頭]:
        return None
    _枝('問句', '問事件的量（做了多少，不是現在有多少）')
    return [f"問 {事['變']}"]

def _問2(T, q):
    s = q.strip()
    m大 = re.match('^(How (?:many|much)' + _字.選('樹·比較詞') + '? )(.+?)( ' + _字.選('樹·問句助動詞全') + '\\b.*)$', s)
    if m大 and re.search('[A-Z]', m大.group(2)) and (not re.search('\\b[A-Z][a-z]+ (?:and|or) [A-Z]', m大.group(2))):
        s = m大.group(1) + m大.group(2).lower() + m大.group(3)
    m問事動_ = re.search('\\b' + _字.選('樹·問句助動詞事') + ' (?:[A-Z][a-z]+|he|she|they|it|the [a-z ]+?) ([a-z]+)\\b', s)
    if m問事動_ and getattr(T, '無數句', None):

        def _原(w_):
            try:
                import 英文讀解 as _ER問
                return _ER問._lem(w_).lower()
            except Exception:
                return w_.lower()
        問原_ = _原(m問事動_.group(1))
        for 句_ in T.無數句:
            if any((_原(w_) == 問原_ for w_ in re.findall('[a-z]+', 句_.lower()) if len(w_) > 2)):
                raise Z.放棄('有一句沒數字的句子用了問句的動詞（可能是另一筆沒算進去）：' + 句_[:50])
    分行 = _問平分(T, s) or _問部分(T, s)
    if 分行:
        return 分行
    事行 = _問事(T, s)
    if 事行:
        return 事行
    均行 = _問均(T, s)
    if 均行:
        return 均行
    花行 = _問屬(T, s) or _問初(T, s) or _問零(T, s) or _問花(T, s) or _問賺(T, s)
    if 花行:
        return 花行
    出 = _問2身(T, s)
    if re.search('\\b' + _字.選('樹·問剩現在') + '\\b', s):
        問物名_ = {k_[2:].split()[-1] for k_, v_ in T.名.items() if k_.startswith('物:') and v_[0] in set(re.findall('\\.(物\\d+)', ' '.join(出)))}
        for 活名_, 活動_ in getattr(T, '活', {}).items():
            if 活動_ in ('eat', 'drink', 'use', 'sell', 'give', 'lose', 'spend', 'donate', 'throw', 'break', 'discard', 'remove', 'delete', 'mail', 'send', 'burn', 'waste', 'drop', 'pack', 'share') and any((h_ and (h_ in 活名_.split() or (h_[:-1] if h_.endswith('y') else h_) in 活名_) for h_ in 問物名_)) and (not any((活名_ in L_ for L_ in 出))):
                raise Z.放棄('問剩下的，但有一筆「' + 活動_ + '」沒扣到存量：' + 活名_)
    for a_, o_ in set(re.findall('((?:處)\\d+)\\.(物\\d+)', ' '.join(出))):
        有起_ = any((re.match(f'^t0 量\\({a_}, {o_}, ', L_) for L_ in T.行))
        只外進_ = any((re.search(f'移[轉動]\\(外 -> {a_}, {o_},', L_) for L_ in T.行)) and (not any((re.search(f'移[轉動]\\((?!外)\\S+ -> {a_}, {o_},', L_) for L_ in T.行)))
        別處明_ = any((re.match(f'^t0 量\\((?!{a_},)\\S+ {o_}, (?:x\\d+=)?\\d', L_) for L_ in T.行))
        if not 有起_ and 只外進_ and 別處明_ and (len(set(re.findall('((?:人|處)\\d+)\\.' + o_, ' '.join(出)))) == 1):
            raise Z.放棄('問的地方原本有多少沒說，而同一種東西別處有明說的量（可能是同一本帳）')
    for 泛名_ in getattr(T, '可負', ()):
        泛碼_ = T.名.get('物:' + 泛名_, (None,))[0]
        問物_ = set(re.findall('\\.(物\\d+)', ' '.join(出)))
        同頭碼_ = {T.名['物:' + k_][0] for k_ in T.持 if k_.split()[-1] == 泛名_ and '物:' + k_ in T.名}
        if 泛碼_ and 問物_ & 同頭碼_ and (泛碼_ not in 問物_) and any((re.search('移[轉動]\\([^)]*, ' + 泛碼_ + ',', L_) for L_ in T.行)):
            raise Z.放棄('問的是其中一種，但有一筆事件沒說是哪一種：' + 泛名_)
    for e_ in T.每:
        if e_.get('用') and ' ' in e_.get('A全', ''):
            頭_ = e_['A'].split()[-1]
            缺_ = _缺每的種(T, 頭_)
            if 缺_ and re.search('\\b' + re.escape(頭_) + '(?:s|es)?\\b', s.lower()) and (not any((re.search('\\b' + re.escape(k_.split()[0]) + '\\b', s.lower()) for k_ in T.持 if ' ' in k_ and k_.split()[-1] == 頭_))):
                raise Z.放棄('問全部的 ' + 頭_ + '，但其中一種（' + 缺_ + '）每個有幾個沒說')
    if 走過 and 走過[-1] in (('問句', '一格'), ('問句', '合計')) and re.search('\\b(?:after|if|when|once)\\b.*\\d', s) and (not re.search('\\b(?:after|if|when|once)\\b.*\\bthe \\d+ [a-z]+', s)):
        raise Z.放棄('問句自己帶著事件（after／if … 數字），這版只會問一格：' + s[:60])
    m問動 = re.search('\\b' + _字.選('樹·問句助動詞動') + ' (?:[A-Z][a-z]+|he|she|they|it|the [a-z]+(?: [a-z]+)?) ([a-z]+)\\b', s)
    if m問動 and (not re.search('\\b(?:left|remaining|remain|still)\\b', s)):
        try:
            動_ = G.讀句('They ' + m問動.group(1))[1]['原形']
        except Exception:
            動_ = m問動.group(1)
        if 動_ in ('give', 'use', 'donate', 'lose', 'sell', 'spend', 'eat', 'drink', 'send', 'lend', 'remove', 'throw', 'discard', 'break', 'drop', 'share', 'pay', 'waste', 'burn', 'consume', 'return', 'deliver', 'mail', 'hand', 'pass') and (not any((動_ in k for k in getattr(T, '活', {})))):
            問格_ = re.findall('((?:人|處)\\d+)\\.(物\\d+)', ' '.join(出))
            扣過_ = any((re.search(f'移[轉動]\\({a_} -> [^,]+, {o_},', L) for a_, o_ in 問格_ for L in T.行))
            if 扣過_ or (any(('加總(' in L for L in 出)) and (not re.search('\\b(?:altogether|in total|in all|combined|together|total)\\b', s))):
                _守('問失去了多少卻拿存量來答', 動_)
    return 出

def _問2身(T, s):
    m共頭_ = re.match('^How many ([a-z\\-]+) and ([a-z\\-]+) ([a-z\\-]+)( .*)$', s)
    if m共頭_:
        頭_ = _單頭名(m共頭_.group(3))
        if all(('物:' + a_ + ' ' + 頭_ in T.名 for a_ in m共頭_.group(1, 2))):
            s = f'How many {m共頭_.group(1)} {m共頭_.group(3)} and {m共頭_.group(2)} {m共頭_.group(3)}{m共頭_.group(4)}'
            _枝('問句', '兩種東西共用頭名詞 → 拆成兩種')
    m兩 = re.match("^How many ([a-z][a-z\\- ]*?) and ([a-z][a-z\\- ]*?) (?:did|does|do|are|were|will) (?:(?:[A-Z][a-z]+|he|she|they|there|it)\\b|(?:in|on|at) (?:the |[A-Z][a-z]+'s )?[a-z]+(?: [a-z]+)?\\b).*?(?:altogether|in total|in all|combined|together)\\?$", s)
    if m兩:
        格兩 = []
        for X_ in (m兩.group(1), m兩.group(2)):
            if T.每:
                try:
                    T.帶形 = False
                    _每乘2(T, Z._物(X_))
                except Z.放棄:
                    pass
                finally:
                    T.帶形 = True
            格X = _找(T, X_)
            if not 格X:
                raise Z.放棄('問兩種東西的合計：其中一種沒有帳')
            格兩 += 格X
        if any((not e_.get('用') for e_ in T.每)):
            raise Z.放棄('有「每…」的量沒用到')
        y = T.新()
        _枝('問句', '兩種東西的合計')
        return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a_}.{o_}' for a_, o_ in dict.fromkeys(格兩))) + ')', f'問 {y}']
    if getattr(T, '調', None):
        _守('折扣／稅沒用到')
    if getattr(T, '付', None) is not None:
        _守('付款沒用到')
    if getattr(T, '買', None):
        有價 = [b for b in T.買 if '總' in b or b.get('p') is not None or _價(T, b['on']) is not None]
        if 有價 and all((b['e'] in T.持.get('dollar', []) for b in 有價)):
            T.買 = 有價
            _枝('交易', '問句·從錢裡扣')
            _出買(T, False)
        elif 有價:
            _守('購買的價錢沒用到')
    if getattr(T, '價', None) and (not getattr(T, '價用', False)):
        _守('價格沒用到')
    差行 = _問差(T, s)
    if 差行:
        _枝('問句', '差')
        return 差行
    if re.match('^How (?:many|much) (?:more|fewer|less)\\b', s) and re.search('\\bthan\\b', s):
        raise Z.放棄('問差看不懂（more／fewer … than 不能當合計答）')
    if any((not r['用'] for r in T.率)):
        s = re.sub('^At (?:the same|that|this) (?:speed|rate|pace), (h)', lambda m_: 'H', s)
        s = re.sub(' at (?:the same|that|this) (?:speed|rate|pace)\\?$', '?', s)
        m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|will|would|can|could) (?P<S>[A-Z][a-z]+|the [a-z]+|he|she|they|it) (?P<V>[a-z]+)(?: [a-z]+)? (?:in|after|over|for|during) (?P<M>\\d+|one|two|three|four|five|six|seven|eight|nine|ten|a|an) (?P<U2>[a-z]+?)s?\\?$', s)
        if not m:
            m0 = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|will|would|can|could) (?P<S>[A-Z][a-z]+|the [a-z]+|he|she|they) (?P<V>[a-z]+)(?: in total| altogether| in all)?\\?$', s)
            if not (m0 and all((r.get('單') for r in T.率 if not r['用']))):
                raise Z.放棄('有率沒套上時段')
            for r in [r for r in T.率 if not r['用']]:
                Z._套率(T, r, 1, r['U'])
            _枝('率', 'N X in a U、問句不問時間 → 一個單位')
            s = f"How many {m0.group('X')} does {m0.group('S')} have?"
        else:
            for r in [r for r in T.率 if not r['用']]:
                if not Z._套率(T, r, Z._數(m.group('M')), m.group('U2')):
                    raise Z.放棄('問句時段的單位對不上')
            s = f"How many {m.group('X')} does {m.group('S')} have?"
    m除 = re.match('^How many (?P<A>[a-z][a-z\\- ]*?) (?:can|could|will|did|does) (?P<S>[A-Z][a-z]+|he|she|they|the [a-z]+) (?:make|bake|build|produce|fill|sew|knit|cook|finish|complete)(?: (?:in total|altogether|with [a-z ]+|from [a-z ]+|out of [a-z ]+|using [a-z ]+))?\\?$', s)
    m少_ = re.match('^What is the (?:fewest|least|smallest|minimum)(?: possible)?(?: number of)? (?P<A>[a-z]+)(?: (?:that )?(?:(?:[A-Z][a-z]+|he|she|they|the [a-z]+(?: [a-z]+)?) (?:needs?|must use|will need|has to use)|(?:are |is )?needed|required))?(?: to [a-z ]+?)?(?: in (?:one|a single) trip)?\\?$', s)
    m多_ = re.match('^What is the (?:greatest|largest|most|maximum)(?: possible)? number of (?:full |complete |completely full )?(?P<A>[a-z]+) (?:[A-Z][a-z]+|he|she|they|the [a-z]+) can (?:fill|make|pack)(?: completely| fully)?\\?$', s)
    進位_ = bool(m少_)
    m除 = m除 or m少_ or m多_
    if m除 and T.每:
        T.帶形 = False
        A_ = Z._物(m除.group('A'))
        T.帶形 = True
        for e in T.每:
            if e['A'].split()[-1] == A_.split()[-1] and (not e.get('用')):
                持 = [k for k in T.持 if k == e['B'] or k.split()[-1] == e['B'].split()[-1]]
                if len(持) == 1 and len(T.持[持[0]]) == 1:
                    主_ = T.持[持[0]][0]
                    ob = T.名['物:' + 持[0]][0]
                    if (m少_ or m多_) and (len(T.每) != 1 or len([L_ for L_ in T.行 if re.search('x\\d+=', L_)]) != 1 or len(re.findall('(?<![\\w.])\\d[\\d,.]*', ' '.join(getattr(T, '身句', [])))) != 2):
                        raise Z.放棄('最少／最多幾個容器：題目裡還有別的數量或別種容器，這版不寫')
                    y = T.新()
                    T.行.append(f'量 {y} = ?')
                    前 = T.t
                    T.t += 1
                    T.行.append(f"t{T.t} 比較({主_}.{ob}@t{前}, {y}, {T.物('unit')[0]}, 倍 {(e['N'] if isinstance(e['N'], str) else T.新(e['N']))})")
                    e['用'] = True
                    _枝('換算', '問句·最少要幾個容器（進位）' if 進位_ else '問句·反方向（有 B 問做得出幾個 A）')
                    return [f'問 {y}']
    mx = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) ' + _字.選('樹·問句助動詞無有') + '\\b', s)
    if mx and T.每:
        try:
            T.帶形 = False
            問人 = {T.名[w.lower()][0] for w in re.findall('\\b[A-Z][a-z]+\\b', s[1:]) if w.lower() in T.名}
            if not 問人 and re.search('\\b(?:he|she)\\b', s) and T.末主:
                問人 = {T.末主}
            _每乘2(T, Z._物(mx.group('X')), 問人 or None)
            if ' of ' in mx.group('X') and (not all((e_.get('用') for e_ in T.每))) and _of唯一(T, mx.group('X')):
                _每乘2(T, Z._物(mx.group('X').split(' of ')[0]), 問人 or None)
        except Z.放棄:
            pass
        finally:
            T.帶形 = True
    m動_ = re.match('^How many (?P<X>[a-z][a-z\\- ]*?) ' + _字.選('樹·問句助動詞短') + ' (?P<S>[A-Z][a-z]+|the [a-z]+|he|she|they) (?P<V>[a-z]+)(?: out| up| away| on)?(?: (?:altogether|in all|in total))?\\?$', s)
    if m動_ and T.每 and all((e_.get('用') for e_ in T.每)) and (m動_.group('V') not in ('have', 'has', 'had', 'own', 'read', 'earn', 'make', 'get', 'need', 'want', 'give', 'lose', 'sell', 'buy', 'spend', 'eat', 'use', 'keep')):
        格動_ = _找(T, m動_.group('X')) or (_找(T, m動_.group('X').split(' of ')[0]) if ' of ' in m動_.group('X') and _of唯一(T, m動_.group('X')) else [])
        動幹_ = m動_.group('V')[:max(3, len(m動_.group('V')) - 1)]
        if len(格動_) == 1 and re.search('\\b' + re.escape(動幹_), ' '.join(getattr(T, '身句', [])).lower()) and any(('重複(' in L_ and f'-> {格動_[0][0]}, {格動_[0][1]},' in L_ for L_ in T.行)):
            _枝('問句', '每 A 有 N B 乘出來·用題身的動詞問')
            return [f'問 {格動_[0][0]}.{格動_[0][1]} @ t{T.t}']
    m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|will|would) (?P<S>[A-Z][a-z]+|the [a-z]+|he|she) (?:have|has|had|own|still have|read|earn|make|get)(?: (?:left|now|remaining|in the end|at the end|altogether|in total|in all))*\\?$', s)
    if m:
        S = m.group('S')
        e = T.末主 if S in ('he', 'she') else T.體(S)
        格 = [(a, o) for a, o in _找(T, 'dollar' if m.group('X') in ('money', 'much money') else m.group('X')) if a == e]
        if not 格 and (not _找(T, m.group('X'))):
            格 = _找上位(T, m.group('X'), 只=e)
        if not 格:
            raise Z.放棄('問的人沒有這個物的帳')
    else:
        m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:are|were|is|was|will be|does|did|do) (?:there |they have |they |[A-Z][a-z]+ have |[a-z]+ )?(?:still |now )?(?:left|remaining|in total|altogether|in all|there|remain|have left|have altogether|have in total)(?: (?:in|on|at|for|before|to) .*)?\\?$', s)
        if not m:
            m列_ = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:are|were|is|was) (?:there )?(?:in|on|at|inside) (?P<L>[^?]+? and [^?]+?)(?: altogether| in total| in all| combined| together)?\\?$', s)
            if m列_:

                def _處鍵(p_):
                    p_ = p_.strip()
                    mp_ = re.match("^([A-Z][a-z]+)'s (.+)$", p_)
                    試_ = [mp_.group(2) + ' of ' + mp_.group(1).lower(), mp_.group(1).lower() + "'s " + mp_.group(2), mp_.group(2)] if mp_ else [re.sub('^(?:the|his|her|their|a|an) ', '', p_).lower()]
                    return next((T.名[k_][0] for k_ in 試_ if k_ in T.名 and (not k_.startswith('物:'))), None)
                處們_ = [_處鍵(p_) for p_ in re.split(', (?:and )?| and ', m列_.group('L')) if p_.strip()]
                格全_ = _找(T, m列_.group('X')) if all(處們_) and len(set(處們_)) == len(處們_) >= 2 else []
                取_ = [(a, o) for a, o in 格全_ if a in 處們_]
                if 取_ and {a for a, _o in 取_} == set(處們_) and (len({o for _a, o in 取_}) == 1):
                    _枝('問句', '合計·點名的幾個地方')
                    y = T.新()
                    return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a}.{o}' for a, o in 取_)) + ')', f'問 {y}']
            格 = _問格(T, s)
            if len(格) == 1:
                return [f'問 {格[0][0]}.{格[0][1]} @ t{T.t}']
            y = T.新()
            return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a}.{o}' for a, o in 格)) + ')', f'問 {y}']
        格 = _找(T, m.group('X')) or _找上位(T, m.group('X'))
        if not 格:
            raise Z.放棄('問的物沒有帳')
        問低_ = ' ' + s.lower().rstrip('?') + ' '
        點名體_ = {v_[0] for k_, v_ in T.名.items() if not k_.startswith('物:') and len(k_.split()) >= 2 and (' ' + k_ + ' ' in 問低_) and re.search('\\b' + re.escape(k_) + '\\b', s, flags=re.I) and re.search('[A-Z]', s[s.lower().find(k_):s.lower().find(k_) + len(k_)])}
        if 點名體_ and any((a in 點名體_ for a, _o in 格)):
            格 = [(a, o) for a, o in 格 if a in 點名體_]
            _枝('問句', '合計·只算點名的')
        m處_ = re.search("\\b(?:in|at|on|inside) (?:the |his |her |their |[A-Z][a-z]+'s )?([a-z]+(?: [a-z]+)?)\\?$", re.sub('\\b(?:in total|altogether|in all|combined|together|now|left|the end)\\b', '', s).replace(' ?', '?'))
        if m處_ and m處_.group(1) not in ('total', 'all', 'end') and (m處_.group(1).split()[0] not in ('both', 'all', 'each', 'two', 'three')):
            k_ = m處_.group(1)
            k2_ = [x for x in (k_, k_.split()[-1]) if x in T.名 and (not x.startswith('物:'))]
            if k2_ and any((a == T.名[k2_[0]][0] for a, _o in 格)):
                格 = [(a, o) for a, o in 格 if a == T.名[k2_[0]][0]]
                _枝('問句', '問剩下·指名的地方')
            elif getattr(T, '處屬', {}).get(k_) or getattr(T, '處屬', {}).get(k_.split()[-1]):
                主_ = getattr(T, '處屬', {}).get(k_) or T.處屬.get(k_.split()[-1])
                格 = [(a, o) for a, o in 格 if a == 主_]
                _枝('問句', '問地點·地點是某人的延伸')
            elif len({a for a, _o in 格}) > 1:
                位們_ = {v_[0] for v_ in T.名.values() if v_[1] == '位置'}
                地格_ = [(a, o) for a, o in 格 if a in 位們_]
                if len({a for a, _o in 地格_}) == 1 and re.search('\\b(?:left|remaining|remain|remained|remains)\\b', s) and re.search('\\b(?:remaining|rest|left)\\b[^.]*\\b(?:in|inside) (?:the |a )?' + re.escape(k_.split()[-1]) + '\\b', ' '.join(getattr(T, '身句', []))):
                    格 = 地格_
                    _枝('問句', '問剩下·題身說剩下的放在那裡＝唯一的那一堆')
                else:
                    raise Z.放棄('問的地方沒有帳，而帳上有好幾個持有者：' + k_)
        if re.search('\\b(?:left|remaining|remain)\\b', s) and len({a for a, _o in 格}) > 1 and (not re.search('\\b(?:in total|altogether|in all|they)\\b', s)):
            收 = set(re.findall('移[轉動]\\((?!外)\\S+ -> ((?:人|處)\\d+),', '\n'.join(T.行))) | set().union(*getattr(T, '拿', {}).values()) if getattr(T, '拿', None) else set(re.findall('移[轉動]\\((?!外)\\S+ -> ((?:人|處)\\d+),', '\n'.join(T.行)))
            堆們 = [(a, o) for a, o in 格 if a not in 收]
            if 堆們 and len(堆們) < len(格):
                格 = 堆們
                _枝('問句', '問剩下·只算那一堆（收到的人不算）')
            elif T.末主 and any((a == T.末主 for a, _o in 格)) and (not re.search('\\b(?:are|were|is|was) (?:left|there)\\b', s)):
                格 = [(a, o) for a, o in 格 if a == T.末主]
    _枝('問句', '一格' if len(格) == 1 else '合計')
    if len(格) == 1:
        return [f'問 {格[0][0]}.{格[0][1]} @ t{T.t}']
    y = T.新()
    return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{a}.{o}' for a, o in 格)) + ')', f'問 {y}']
_句首副 = '(?:(?:Then|Later|Next|Now|After that|Afterwards|Finally|Also|But|And|So|Yesterday|Today|Tomorrow|Last (?:year|week|month|night|summer|winter)|This (?:year|week|month|morning|summer|winter)|Next (?:year|week|month)|The next (?:day|week|year|month)|On [A-Z][a-z]+|In the (?:morning|afternoon|evening)|In [A-Z][a-z]+|One day|Over the (?:summer|winter|year)),? )'
_非主詞 = {'There', 'The', 'Each', 'Every', 'On', 'In', 'Then', 'Later', 'If', 'It', 'This', 'That', 'After', 'A', 'An', 'He', 'She', 'They', 'His', 'Her', 'Their', 'How', 'What', 'When', 'Now', 'Next', 'Last', 'Yesterday', 'Today', 'Finally', 'Also', 'But', 'And', 'So', 'One', 'Over', 'Some', 'All', 'Both', 'Half'}
_述詞 = '(?:is|was|are|were|has|had|have|will|can|could|weighs?|weighed|costs?|grew|grows|gained|gains|lost|loses|[a-z]+ed|[a-z]{3,}s|bought|ate|gave|took|found|sold|made|got|read|ran|went|saw|won|sent|spent|paid|put|kept|drank|wrote|drew|built|caught|threw|rode|drove|swam|flew|began|brought|chose|did|fell|felt|held|knew|left|met|said|told|thought|wore)'

def _指代(句們):
    out, 末人, 末物 = ([], None, None)
    for t in 句們:
        m前 = re.match(f'^(?P<pre>{_句首副}*)', t)
        pre, 身 = (m前.group('pre'), t[m前.end():])
        m = re.match('^(He|She|he|she)\\b', 身)
        if m and (末人 or 末物):
            身 = (末人 or 末物) + 身[m.end():]
            _枝('指代', 'He／She → 最近的人')
        m = re.match('^(They|they)\\b(?! (?:cost|sell|are|were|come|weigh|each)\\b)', 身)
        if m and 末人:
            身 = 末人 + 身[m.end():]
            _枝('指代', 'They → 最近的人')
        m = re.match('^(It|it)\\b(?= (?:is|was|has|had|weighs?|weighed|grew|grows|gained|gains|lost|loses|costs?|will)\\b)', 身)
        if m and 末物:
            身 = 末物 + 身[m.end():]
            _枝('指代', 'It → 最近的非人主詞')
        if pre and 身[:1].islower():
            身 = 身
        t = pre + 身
        mm = re.match(f'^([A-Z][a-z]+)\\b(?= {_述詞}\\b)', 身)
        if mm and mm.group(1) not in _非主詞:
            末人 = mm.group(1)
        else:
            mo = re.match(f'^((?:The|A|An|My|the|a|an|my) [a-z]+(?: [a-z]+)?)\\b(?= {_述詞}\\b)', 身)
            if mo:
                末物 = 'The ' + mo.group(1).split(' ', 1)[1] if mo.group(1).split()[0].lower() in ('a', 'an', 'the') else mo.group(1)
        out.append(t)
    return out
_原體 = Z.表.體

def _體歸一(self, 字, 類='人'):
    w = 字.strip()
    m = re.match("^(?P<主>[A-Z][a-z]+)'s (?P<物>[a-z]+(?: [a-z]+)?)$", w)
    if m and 類 == '人':
        if not hasattr(self, '所有'):
            self.所有 = {}
        if self.所有.setdefault(m.group('物'), m.group('主')) == m.group('主'):
            _枝('還原', "所有格歸一（X's N＝his N＝the N）")
            w = m.group('物')
    return _原體(self, w, 類)
Z.表.體 = _體歸一

def _再拆(s):
    t = s.rstrip('.')
    m = re.match('^(?P<pre>.*?)(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) (?:a|per|each|every) (?P<u1>day|week|month),? (?:for |and |working |on )?(?P<m>\\d+(?:\\.\\d+)?) (?P=u1)s (?:a|per|each|every) (?P<u2>week|month|year)$', t)
    if m:
        _枝('率', '複合時間（每天 N、每週 M 天）→ 每週 N×M')
        t = f"{m.group('pre')}{float(Fraction(m.group('n')) * Fraction(m.group('m'))):g} {m.group('x')} per {m.group('u2')}"
    m = re.match('^(?P<p>Her|His|Their) (?P<u>hourly|daily|weekly|monthly) (?:pay|wage|wages|salary|pay rate|rate|earnings?)(?: rate)? (?:is|was) (?P<n>\\$\\d[\\d,.]*)$', t)
    if m:
        _枝('率', 'Her hourly pay rate is $N → earns $N per hour')
        t = f"{ {'Her': 'She', 'His': 'He', 'Their': 'They'}[m.group('p')]} earns {m.group('n')} per {dict(hourly='hour', daily='day', weekly='week', monthly='month')[m.group('u')]}"
    t2 = re.sub('(\\b(?:\\d+|a|an|one|two|three|four|five|six) [a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,4}),? (?:that|which) (?:costs?|cost|are|were|is|was|sells? for|sold for|go for|goes for|(?:is|are|was|were) priced at) (\\$\\d[\\d,]*(?:\\.\\d+)?)(?: (each|apiece|per [a-z]+|each [a-z]+|for each [a-z]+|a piece))?', lambda m: f'{m.group(1)} for {m.group(2)}' + (' each' if m.group(3) else ''), t)
    if t2 != t:
        if re.search('\\b(?:buy|buys|bought|buying|order|orders|ordered|purchase|purchases|purchased|get|gets|got|pay|pays|paid|sell|sells|sold)\\b', t) or re.match('^\\d', t):
            _枝('子句', '關係子句·價格 → for $N (each)')
            t = t2
        else:
            m = re.match('^(?P<前>.*\\b(?:a|an|the) (?P<X>[a-z][a-z\\- ]*?)),? (?:that|which) (?:costs?|cost|is|was|sells? for) \\$(?P<N>\\d[\\d,]*(?:\\.\\d+)?)$', t)
            if m:
                _枝('子句', '關係子句·價格 → 另一句屬性')
                return [m.group('前') + '.', f"The price of a {m.group('X').split()[-1]} is ${m.group('N').replace(',', '')}."]
    t2 = re.sub('(\\b\\d+ [a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2}),? each (?:costing|priced at|worth|selling for) (\\$\\d[\\d,]*(?:\\.\\d+)?)', '\\1 for \\2 each', t)
    if t2 != t:
        _枝('子句', '分詞片語·價格 → for $N each')
        t = t2
    m = re.match('^(?P<主>.+?),? using (?P<N>\\d+(?:\\.\\d+)?) (?P<B>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2}) (?:per|for each|for every|in each|for one) (?P<A>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2})$', t)
    if m:
        _枝('子句', '分詞片語·原料 → Each A uses N B')
        return [m.group('主') + '.', f"Each {m.group('A')} uses {m.group('N')} {m.group('B')}."]
    m = re.match('^(?P<前>.*?\\b\\d+ (?P<X>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2})),? (?:which|that) each (?P<V>contain|have|hold|use|need|weigh|include)s? (?P<尾>\\d.*)$', t) or re.match('^(?P<前>.*?\\b\\d+ (?P<X>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2})),? each (?:of which |of them )?(?P<V>contain|ha|hold|includ|carry)(?:s|ve|ing)? (?P<尾>\\d.*)$', t)
    if m:
        T_ = Z.表()
        單 = Z._物(re.split(' of ', m.group('X'))[0])
        _枝('子句', '關係子句·每個有幾個 → Each X has M Y')
        return [m.group('前') + '.', f"Each {單} has {m.group('尾')}."]
    m = re.match('^(?P<前>.*?\\b\\d+ (?P<A>NPX))(?: of [a-z]+(?: [a-z]+)?)?,? (?:with|containing|holding|that (?:have|has|hold|holds|contain|contains)|and each (?:has|holds|contains)|each (?:with|containing|holding|has|holds|contains)) (?P<M>\\d+(?:\\.\\d+)?) (?P<B>NPX?) ?(?:in each(?: [a-z]+)?|in every [a-z]+|each|apiece|per [a-z]+|inside each(?: [a-z]+)?)?$'.replace('NPX?', '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?').replace('NPX', '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?'), t)
    if m and (re.search('\\b(?:each|every|apiece|per)\\b', t[m.start('M'):]) or re.search('\\beach (?:with|containing|holding|has|holds|contains)\\b', t)):
        T_ = None
        單 = Z._物(m.group('A'))
        _枝('子句', '句內換算 N A with M B in each → Each A has M B')
        m主 = re.match('^([A-Z][a-z]+) (?:has|had|have|bought|buys|owns|got|gets|made|makes|baked|bakes|filled|fills|packed|packs)\\b', m.group('前'))
        if m主 and m主.group(1) not in _非主詞:
            return [m.group('前') + '.', f"{m主.group(1)}'s {單.split()[-1]} each have {m.group('M')} {m.group('B')}."]
        return [m.group('前') + '.', f"Each {單.split()[-1]} has {m.group('M')} {m.group('B')}."]
    m = re.match('^(?P<前>.*\\b(?P<名>[A-Z][a-z]+)),? who (?P<尾>(?:has|have|had|is|was|owns?|bought|collected|gets?|got|made|ate|read|ran|walked|sold|scored)\\b.*)$', t)
    if m and re.search('\\d|twice|half', m.group('尾')) and (m.group('前') != m.group('名')) and (len(m.group('前').split()) >= 3):
        _枝('子句', '關係子句·人 who … → 另一句')
        return [m.group('前') + '.', m.group('名') + ' ' + m.group('尾') + '.']
    return [t + ('.' if not t.endswith('?') else '')]
_月 = {'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december', 'sept', 'jan', 'feb', 'mar', 'apr', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'}
_週 = {'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}
_大字 = "[A-Za-z0-9'’\\-]*[A-Z][A-Za-z0-9'’\\-]*"
_大物樣 = re.compile('(?P<pre>(?<![$\\d.,])\\b(?i:another|a|an|the|each|every|some|several|many|much|few|more|less|fewer|other|one|\\d+(?:,\\d{3})*(?:\\.\\d+)?)(?: (?i:new|brand-new|used|old|big|small|large|little|special|limited|rare|shiny|popular|latest|extra|additional|other)){0,2}) (?P<run>' + _大字 + '(?: ' + _大字 + ')*)')
_句首價樣 = re.compile('(?:^|(?<=[.?!] ))(?P<run>' + _大字 + '(?: ' + _大字 + ')*)(?P<小>(?: [a-z][a-z\\-]*)?)(?= (?:costs?|is priced|are priced)\\b)')
_功能詞 = {'each', 'every', 'the', 'a', 'an', 'one', 'this', 'that', 'these', 'those', 'he', 'she', 'they', 'it', 'his', 'her', 'their', 'its', 'there', 'here', 'all', 'both', 'some', 'any', 'no', 'if', 'when', 'then', 'so', 'but', 'and', 'also', 'now', 'how', 'what', 'which', 'who', 'i', 'we', 'you'}
_動後詞 = {'a', 'an', 'the', 'his', 'her', 'their', 'some', 'more', 'all', 'each', 'every', 'another'}
_大物詞 = set()
_不動詞 = {'am', 'pm', 'a.m', 'p.m', 'usd', 'mph', 'i'}

def _像動詞(w):
    w = w.lower()
    if w in ('is', 'are', 'was', 'were', 'has', 'have', 'had', 'does', 'did', 'do', 'will', 'would', 'can', 'could', 'should', 'must', 'and', 'then', 'also', 'now', 'still', 'just', 'only', 'already', 'never', 'always'):
        return True
    try:
        讀 = G.讀法們(w)
    except Exception:
        return False
    return any((p == 'v' for p, _l, _f in 讀)) and (not any((p == 'n' for p, _l, _f in 讀)))

def _降大寫物(q):

    def _換(m):
        字們 = m.group('run').split(' ')
        後 = re.match(" ([A-Za-z'’\\-]+)", m.string[m.end():])
        後字 = 後.group(1) if 後 else ''
        留 = []
        for i, w in enumerate(字們):
            if re.search("['’]s$", w):
                留 = 字們[i:]
                字們 = 字們[:i]
                break
        後二 = re.match(" [A-Za-z'’\\-]+ ([A-Za-z0-9$'’\\-]+)", m.string[m.end():])
        後二字 = 後二.group(1).lower() if 後二 else ''
        if 字們 and (not 留) and 後字 and (_像動詞(後字) or (後二字 in _動後詞 and any((p == 'v' for p, _l, _f in G.讀法們(後字.lower()))))):
            留 = [字們[-1]]
            字們 = 字們[:-1]
        if len(字們) == 1 and m.group('pre').lower() == 'the' and (後字.lower() in ('family', 'families', 'household', 'twins', 'brothers', 'sisters', 'kids', 'children', 'parents')):
            return m.group(0)
        if not 字們 or 字們[0].lower() in _功能詞 | {'if', 'how', 'to', 'do', 'yes', 'no', 'as', 'for', 'and', 'what', 'when', 'mr.', 'mrs.', 'ms.', 'dr.'}:
            return m.group(0)
        if all((w.lower() in _月 | _週 | {x + 's' for x in _週} for w in 字們)):
            if not 留 and 後字 and re.fullmatch('[a-z][a-z\\-]*', 後字) and (後字 not in ('and', 'to', 'for', 'in', 'on', 'at', 'of', 'from', 'with', 'when', 'while', 'but', 'or', 'as', 'than', 'after', 'before')) and all((w.lower() in _月 for w in 字們)):
                return m.group('pre')
            return m.group(0)
        if len(字們) == 1 and (len(字們[0]) == 1 or 字們[0].lower() in _不動詞):
            return m.group(0)
        字們 = [w for w in 字們 if w.lower() not in _月]
        if not 字們:
            return m.group('pre') + (' ' + ' '.join(留) if 留 else '')
        _大物詞.update((w.lower() for w in 字們))
        return m.group('pre') + ' ' + ' '.join((w.lower() for w in 字們)) + (' ' + ' '.join(留) if 留 else '')
    _大物詞.clear()
    q = _大物樣.sub(_換, q)

    def _首(m):
        if m.group('run').lower() in _月 | _週 or m.group('run').split()[0].lower() in _功能詞 or re.search("['’]s\\b", m.group('run')):
            return m.group(0)
        _大物詞.update(m.group('run').lower().split())
        return (m.group('run') + m.group('小')).lower()
    q = _句首價樣.sub(_首, q)
    return q

def 造(q):
    try:
        import unicodedata as _ud
        q = re.sub('\\b[A-Za-z][A-Za-z\\u00c0-\\u024f]*[\\u00c0-\\u024f][A-Za-z\\u00c0-\\u024f]*\\b', lambda m_: ''.join((c_ for c_ in _ud.normalize('NFD', m_.group(0)) if not _ud.combining(c_))), q)
        q = re.sub('\\b([A-Z][a-z]+)-([A-Z])([a-z]+)\\b', lambda m_: m_.group(1) + m_.group(2).lower() + m_.group(3), q)
    except Exception:
        pass
    _序 = {'A': 'first', 'B': 'second', 'C': 'third', 'D': 'fourth', 'E': 'fifth', '1': 'first', '2': 'second', '3': 'third', '4': 'fourth', '5': 'fifth'}
    _標地 = '(?:Jar|Room|Box|Bin|Tank|Shelf|Bag|Basket|Table|Bus|Truck|Cup|Bottle|Bucket|Tray|Crate|Drawer|Pile|Stack|Row|Section|Hall|Lot|Container|Barrel|Tub|Pot|Cage|Pen|Rack|Cabinet|Closet|Locker|Bowl|Pitcher|Cart|Carton|Case|Vase)'
    if len(set(re.findall(f'\\b{_標地} ([A-E]|[1-5])\\b(?![\\d.,]*\\d)', q))) >= 2:
        q = re.sub(f'(^|[.?!] )({_標地}) ([A-E]|[1-5])\\b(?![\\d.,]*\\d)', lambda m_: f'{m_.group(1)}The {_序[m_.group(3)]} {m_.group(2).lower()}', q)
        q = re.sub(f'\\b({_標地}) ([A-E]|[1-5])\\b(?![\\d.,]*\\d)', lambda m_: f'the {_序[m_.group(2)]} {m_.group(1).lower()}', q)
    try:
        import 英文讀解 as _ER
        q = _ER.EJ.數字詞(q)
    except Exception:
        pass
    try:
        import 數詞 as _數詞複
        _整 = _數詞複.整數詞()
        q = re.sub('\\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[- ](one|two|three|four|five|six|seven|eight|nine)\\b', lambda m_: str(int(_整[m_.group(1).lower()]) + int(_整[m_.group(2).lower()])), q, flags=re.I)
    except Exception:
        pass
    try:
        import 數詞 as _數詞表
        _組 = _數詞表.成組詞
        q = re.sub('\\b(?:[Aa]|[Oo]ne) (' + '|'.join(_組) + ') of (?=[a-z])', lambda m_: f'{_組[m_.group(1)]} ', q)
        q = re.sub('\\b(\\d+) (' + '|'.join(_組) + ')s of (?=[a-z])', lambda m_: f'{int(m_.group(1)) * _組[m_.group(2)]} ', q)
    except Exception:
        pass
    q = re.sub('\\$\\.(\\d)', '$0.\\1', q)

    def _指回(m_):
        頭_ = m_.group(3)
        前_ = q[:m_.start()]
        return f'{m_.group(1)} the {頭_}' if re.search('\\b' + re.escape(頭_[:-1] if 頭_.endswith('s') else 頭_) + '(?:s|es)?\\b', 前_) else m_.group(0)
    q = re.sub('\\b(into|in|on|onto|to|from|inside|out of|off) (that|this|those|these) ([a-z]+)\\b', _指回, q)
    m兩_ = re.search('\\b(?:A|An|One) ([a-z]+)\\b(?P<中>.*?)\\b(?:Another|A second|The other|The second|another|a second|the other) \\1\\b', q)
    if m兩_ and re.search('\\b(?:first|second|other) ' + m兩_.group(1) + '\\b', q[m兩_.end():]) and (len(re.findall('\\b(?:Another|A second|another|a second) ' + m兩_.group(1) + '\\b', q)) == 1) and (not re.search('\\b(?:third|Third) ' + m兩_.group(1) + '\\b', q)):
        X_ = m兩_.group(1)
        q = re.sub('\\b(?:A|An|One) ' + X_ + '\\b', 'The first ' + X_, q, count=1)
        q = re.sub('\\b(Another|A second|The other|The second) ' + X_ + '\\b', 'The second ' + X_, q)
        q = re.sub('\\b(another|a second|the other) ' + X_ + '\\b', 'the second ' + X_, q)

    def _它(m_):
        前們_ = re.findall('(?:^|[.!?] )(?:The|A|An) ([a-z]+(?: [a-z]+)?) (?:had|held|has|holds|contains|contained|is|was)\\b', q[:m_.start()])
        return f'{m_.group(1)} the {前們_[-1]}' if 前們_ else m_.group(0)
    q = re.sub('\\b(into|in|onto|on|from|inside|out of) it\\b(?! (?:is|was|will|has|had)\\b)', _它, q)
    q = re.sub('(\\$\\d[\\d,.]*\\d|\\$\\d)( and |, )(\\d[\\d,.]*)( more\\b)(?! [a-z]+s\\b)', '\\1\\2$\\3\\4', q)
    q = re.sub('(?<![\\d.])\\.(\\d)', '0.\\1', q)
    q = re.sub('(\\$\\d[\\d,.]*\\d|\\$\\d)/([a-z]+)', '\\1 per \\2', q)
    q = re.sub('(?<![\\d.,$])(\\d[\\d,]*(?:\\.\\d+)?) dollars?\\b(?! (?:bills?|coins?|stores?|notes?))', '$\\1', q)
    q = re.sub('(\\d) (centimeters?|cm|millimeters?|mm) of [a-z]+', '\\1 \\2', q)
    q1, _r = _提.整題(q)
    q1 = _降大寫物(q1)
    句 = 題文正規.切句(re.sub('\\s+', ' ', q1).strip(), '舊一格前瞻錢數')
    try:
        import os as _os形
        if _os形.environ.get('造表線_形幹', '1') != '0':
            import 形幹 as _形
            形_ = _形.寫(list(句))
            if 形_:
                _枝('形', 形_[1])
                return (形_[0], '')
        if _os形.environ.get('造表線_時刻幹', '1') != '0':
            import 時刻幹 as _刻
            刻_ = _刻.寫(list(句))
            if 刻_:
                _枝('時間', 刻_[1])
                return (刻_[0], '')
        if _os形.environ.get('造表線_平均幹', '1') != '0':
            import 平均幹 as _均
            均_ = _均.寫(list(句))
            if 均_:
                _枝('平均', 均_[1])
                return (均_[0], '')
        if _os形.environ.get('造表線_率幹', '0') == '1':
            import 率幹 as _率
            率_ = _率.寫(list(句))
            if 率_:
                _枝('率', 率_[1])
                return (率_[0], '')
    except Exception:
        pass
    del 走過[:]
    del 列源[:]
    列源號.clear()
    原句們[:] = list(句)
    源狀_ = [list(句), list(range(1, len(句) + 1))]
    del 未實現列[:]
    句態記.clear()
    del 還原記[:]
    del 通報記[:]
    try:
        import 省略還原 as _還u
        句, 記u_ = _還u.單位歸一(句)
        _跟(源狀_, 句)
        if 記u_:
            還原記.extend(((r_[1], r_[2], r_) for r_ in 記u_))
            _枝('還原', '單位歸一（大單位換成小單位）')
        try:
            import os as _os簡
            if _os簡.environ.get('造表線_簡述', '1') != '0':
                句, 記簡_ = _還u.簡述(句)
                _跟(源狀_, 句)
                if 記簡_:
                    還原記.extend(((r_[1], r_[2], r_) for r_ in 記簡_))
                    _枝('還原', '簡述（複雜的句子拆成簡單的敘述句）')
        except Exception:
            pass
        句, 記x_ = _還u.補說法(句)
        _跟(源狀_, 句)
        if 記x_:
            還原記.extend(((r_[1], r_[2], r_) for r_ in 記x_))
            _枝('還原', '換個說法的事實句')
        句, 記b_ = _還u.補倍數(句)
        _跟(源狀_, 句)
        if 記b_:
            還原記.extend(((r_[1], r_[2], r_) for r_ in 記b_))
            _枝('還原', '倍數比較的說法（收成 甲 V K as many X as 乙）')
        句, 記a_ = _還u.補屬性(句)
        _跟(源狀_, 句)
        if 記a_:
            還原記.extend(((r_[1], r_[2], r_) for r_ in 記a_))
            _枝('還原', '個體的屬性（叫做 X 的某類／屬性比較代入／問屬性合計）')
        句, 記w_ = _還u.補修飾(句)
        _跟(源狀_, 句)
        if 記w_:
            還原記.extend(((r_[1], r_[2], r_) for r_ in 記w_))
            _枝('還原', '後面省掉的修飾（ticket sleeves … sleeves）')
        句r_ = []
        for s_ in 句[:-1]:
            新r_, 記r_ = _還u.補respectively(s_)
            if 記r_:
                還原記.extend(((s_, ' '.join(新r_), r_) for r_ in 記r_))
                _枝('還原', 'respectively（名單和數字一對一）')
            句r_ += 新r_
        句 = 句r_ + [句[-1]]
        _跟(源狀_, 句)
        句, 記v_ = _還u.補物質(句)
        _跟(源狀_, 句)
        if 記v_:
            還原記.extend(((r_[1], r_[2], r_) for r_ in 記v_))
            _枝('還原', '單位後面省略的物質')
    except Exception:
        pass
    try:
        import 省略還原 as _還q
        句, 記q_ = _還q.問句還原(句)
        _跟(源狀_, 句)
        if 記q_:
            還原記.extend(((r_[1], r_[2], r_) for r_ in 記q_))
            _枝('還原', '問句的說法')
    except Exception:
        pass
    if not 句 or not 句[-1].endswith('?'):
        return (None, '最後一句不是問句')
    try:
        import 省略還原 as _還
        末物_ = None
        句e_ = []
        試e_ = []
        for s_ in 句[:-1]:
            新們_, 記e_ = _還.補each(s_, [x for 組 in 試e_ for x in 組[1]])
            試e_.append((s_, 新們_, 記e_))
        頭e_ = [h_ for 組 in 試e_ for h_ in {m_.group(1).lower() for x in 組[1] for m_ in [re.match('^(?:Each|Every) ([a-z]+(?: [a-z]+)?) ', x)] if m_}]
        for s_, 新們_, 記e_ in 試e_:
            撞_ = any((頭e_.count(m_.group(1).lower()) > 1 for x in 新們_ for m_ in [re.match('^(?:Each|Every) ([a-z]+(?: [a-z]+)?) ', x)] if m_))
            if 記e_ and 撞_ and (記e_[0][0] in ('each·一群裡每個有', 'each·拆成自己一句', 'each·每個裡有（存在句）', 'each·一群各有')):
                句e_.append(s_)
                continue
            if 記e_:
                還原記.extend(((s_, ' '.join(新們_), r_) for r_ in 記e_))
                _枝('還原', 'each（' + 記e_[0][0].split('·')[-1] + '）')
            句e_ += 新們_
        句 = 句e_ + [句[-1]]
        _跟(源狀_, 句)
        for i_, s_ in enumerate(句[:-1]):
            s_, 記o_ = _還.補代名詞ones(s_)
            if 記o_:
                還原記.extend(((句[i_], s_, r_) for r_ in 記o_))
                句[i_] = s_
                _枝('還原', 'ones 指回名詞')
            前數_ = len(re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', 句[i_ - 1])) if i_ else 0
            末them_ = 末物_
            if 前數_ != 1 and i_ and re.search('\\d of (?:them|those|these)\\b', s_):
                try:
                    候t_ = _還._數名們(句[i_ - 1])
                    頭t_ = list(dict.fromkeys((_還._單頭(h_) for _m, h_ in 候t_)))
                    裝t_ = [a_ for a_ in 頭t_ if any((re.search('\\b' + re.escape(a_) + '(?:es|s)? of (?:[a-z\\-]+ ){0,2}' + re.escape(b_), 句[i_ - 1]) or re.search('\\b(?:in|per|to) (?:each|every|a|an|one) ' + re.escape(a_) + '\\b', 句[i_ - 1]) for b_ in 頭t_ if b_ != a_))]
                    剩t_ = [h_ for h_ in 頭t_ if h_ not in 裝t_]
                    if len(剩t_) == 1 and len(頭t_) >= 2:
                        修t_, 原頭t_ = next(((m_, h_) for m_, h_ in reversed(候t_) if _還._單頭(h_) == 剩t_[0]), ([], 剩t_[0]))
                        末them_ = {'頭': 原頭t_ if 原頭t_.endswith('s') else 原頭t_ + 's', '修': list(修t_), '尾': []}
                        前數_ = 1
                except Exception:
                    pass
            新t_, 記t_ = _還.補them(s_, 末them_) if 前數_ == 1 else (s_, [])
            if 記t_:
                還原記.extend(((s_, 新t_, r_) for r_ in 記t_))
                句[i_] = s_ = 新t_
                _枝('還原', 'N of them 指回上文的名詞')
            前末物_ = 末物_
            新_, 末物_, 記_ = _還.補物(s_, 末物_)
            try:
                新核_, 記核_, 核_ = _還.核補物(s_, 新_, 記_, 句[i_ - 1] if i_ else None)
            except Exception:
                新核_, 記核_, 核_ = (新_, 記_, [])
            if 核_:
                新_, 記_ = (新核_, 記核_)
                還原記.extend(((s_, 新_, ('核補物',) + tuple(k_)) for k_ in 核_))
                _枝('還原', '補名詞前先核（先行詞有兩個以上要有理由）')
                try:
                    _新2, 末物_, _記2 = _還.補物(新_, 前末物_)
                except Exception:
                    pass
                if 新_ == s_ and (not 記_):
                    記_ = [('核補物', '', '')]
            記_ = [r_ for r_ in 記_ if r_[0] != '未補']
            if 記_:
                句[i_] = 新_
                還原記.extend(((s_, 新_, r_) for r_ in 記_))
                _枝('還原', '數字後面省略的名詞')
            新6_, 記6_ = _還.補雙賓(句[i_])
            if 記6_:
                還原記.extend(((句[i_], 新6_, r_) for r_ in 記6_))
                句[i_] = 新6_
                _枝('還原', '雙賓語（gives Mary 4 apples → gives 4 apples to Mary）')
            新5_, 記5_ = _還.合時(句[i_])
            if 記5_:
                還原記.extend(((句[i_], 新5_, r_) for r_ in 記5_))
                句[i_] = 新5_
                _枝('還原', '複合時間合成一個量（1 hour 30 minutes → 90 minutes）')
            新4_, 記4_ = _還.補比對象(句[i_], 句[:i_])
            if 記4_:
                還原記.extend(((句[i_], 新4_, r_) for r_ in 記4_))
                句[i_] = 新4_
                _枝('還原', '比較省略了對象（4 years older → than 前一句的人）')
            新3_, 記3_ = _還.補量指(句[i_])
            if 記3_:
                還原記.extend(((句[i_], 新3_, r_) for r_ in 記3_))
                句[i_] = 新3_
                _枝('還原', '指回數量（as many X 沒說跟什麼比）')
            if 還原主動:
                新2_, 記2_ = _還.補主動(句[i_])
                if 記2_:
                    還原記.extend(((句[i_], 新2_, r_) for r_ in 記2_))
                    句[i_] = 新2_
                    for r_ in 記2_:
                        _枝('還原', '並列片段省略的' + r_[0])
        m問省 = re.match('^(How many) ((?:does|did|do|are|were|will|can|is|was|has|have|had|more does|more did) .*)$', 句[-1])
        if m問省 and 末物_:
            新問 = f"{m問省.group(1)} {末物_['頭']} {m問省.group(2)}"
            還原記.append((句[-1], 新問, ('問句的物', 'How many', 末物_['頭'])))
            句[-1] = 新問
            _枝('還原', '問句省略的名詞')
    except Exception:
        _還 = None
    _跟(源狀_, 句)
    短 = []
    短源_ = []
    for i_s, s in enumerate(句[:-1]):
        p, _說 = _拆.拆(s)
        短 += p
        短源_ += [源狀_[1][i_s] if i_s < len(源狀_[1]) else None] * len(p)
    短2 = []
    短2源_ = []
    for i_s, s in enumerate(短):
        n短2_ = len(短2)
        try:
            片 = _再拆(s)
            for _ in range(3):
                新片 = []
                for p in 片:
                    新片 += _再拆(p)
                if 新片 == 片:
                    break
                片 = 新片
            短2 += 片
        except Exception:
            短2.append(s)
        短2源_ += [短源_[i_s]] * (len(短2) - n短2_)
    if 舊指代 or _還 is None:
        短 = _指代(短2)
    else:
        短, 記_ = _還.補主代(短2)
        if 記_:
            還原記.extend(((r_[1], r_[1], r_) for r_ in 記_))
            _枝('還原', '主詞位置的代名詞（指回前一個子句的主詞）')
    try:
        非人首_ = {'The', 'A', 'An', 'There', 'Each', 'Every', 'On', 'In', 'At', 'After', 'Before', 'Then', 'Later', 'If', 'When', 'It', 'They', 'He', 'She', 'We', 'All', 'Some', 'Both', 'During', 'For', 'From', 'With', 'By', 'This', 'That', 'These', 'Those', 'Now', 'Half', 'Twice', 'Together', 'How', 'What'}
        名首們_ = []
        for 原_ in 原句們[:-1]:
            m首_ = re.match('^(?:' + _字.選('樹·句首時間介詞長') + ' [^,]{1,30}, )?([A-Z][a-z]+) (?!and\\b)[a-z]+', 原_)
            if m首_ and m首_.group(1) not in 非人首_:
                名首們_.append(m首_.group(1))
        if len(set(名首們_)) == 1 and (not any((re.match('^' + re.escape(名首們_[0]) + '\\b', c_) for c_ in 短))):
            for k_, c_ in enumerate(短):
                if re.match('^(?:She|He) (?:then |also |later )?[a-z]', c_):
                    短[k_] = 名首們_[0] + c_[c_.index(' '):]
                    還原記.append((c_, 短[k_], ('主詞代名詞', c_, '指回原題唯一的人名（還原後主詞不見了）')))
                    _枝('還原', '主詞代名詞指回原題唯一的人名')
    except Exception:
        pass
    if _還 is not None:
        try:
            短所_, 問所_, 記所_ = _還.補所有格人(短, 句[-1])
            if 記所_ and len(短所_) == len(短):
                短 = 短所_
                句[-1] = 問所_
                還原記.extend(((r_[1], r_[2], r_) for r_ in 記所_))
                _枝('還原', '所有格的人（他的朋友、她的媽媽）')
        except Exception:
            pass
    比疑_ = []
    if _還 is not None:
        try:
            短前比_ = list(短)
            短, 記_ = _還.補比較(短)
            if 記_:
                for a_, b_ in zip(短前比_, 短):
                    if a_ != b_ and ' than ' not in a_:
                        m主比_ = re.match('^(?:In [a-z ]+, |Then |Later,? )?([A-Z][a-z]+) ', a_)
                        if m主比_ and any((re.match('^(?:In [a-z ]+, |Then |Later,? )?' + m主比_.group(1) + ' ', x_) for x_ in 短前比_[:短前比_.index(a_)])):
                            比疑_.append('N more：是比別人多、還是同一個人又多做了，分不清')
                還原記.extend(((r_[1], r_[1] + ' ' + r_[2], r_) for r_ in 記_))
                _枝('還原', '比較省略的對象')
            短, 記_ = _還.補受代(短)
            if 記_:
                還原記.extend(((r_[1], r_[1], r_) for r_ in 記_))
                _枝('還原', '受詞位置的代名詞（指回同位置的人）')
        except Exception:
            pass
        if _還 is not None and 比疑_:
            raise Z.放棄(比疑_[0])
        try:
            短所_, 問所_, 記所_ = _還.補所有格人(短, 句[-1])
            if 記所_ and len(短所_) == len(短):
                短 = 短所_
                句[-1] = 問所_
                還原記.extend(((r_[1], r_[2], r_) for r_ in 記所_))
                _枝('還原', '所有格的人（他的朋友、她的媽媽）')
        except Exception:
            pass
    try:
        末二_ = None
        for i二_, s二_ in enumerate(list(短)):
            新二_, 末二_, 記二_ = _還.補物(s二_, 末二_)
            if 新二_ != s二_ and any((r_[0] == '物' for r_ in 記二_)) and re.search('(?<![\\w$.])\\d[\\d,]*(?: more)?(?= (?:for|to|in|from|at|on|out|away|back|into|onto)\\b|[.,]?$)', s二_):
                短[i二_] = 新二_
                還原記.append((s二_, 新二_, ('物·子句拆後', '', '')))
                _枝('還原', '數字後面省略的名詞（子句拆開之後）')
    except Exception:
        pass
    T = Z.表()
    造.末T = T
    T.帶形 = True
    T.問詞 = set(re.findall('[a-z]+', 句[-1].lower())) - {'have', 'has', 'had', 'be', 'is', 'are', 'was', 'were', 'do', 'does', 'did', 'can', 'will'}
    T.問剩 = bool(re.search('\\b' + _字.選('樹·問剩') + '\\b', 句[-1]))
    T.身句 = list(句[:-1])
    T.問合 = bool(re.search('\\b' + _字.選('樹·問合計') + '\\b', 句[-1]))
    T.問時 = bool(re.search('\\b(?:in|for|after|over|during|every|each|per|a) (?:\\d+ |a |an |one |each )?(?:more )?(?:second|minute|hour|day|week|month|year)s?\\b', 句[-1]))
    T.題有齡 = bool(re.search('\\b(?:years? old|older|younger|as old|ages?|How old)\\b', q))
    T.有不定量 = bool(re.search('\\b(?:some|several|a few|a number of|many|a lot of|lots of|a bunch of)\\b', ' '.join(句[:-1]))) or bool(re.search('\\b(?:at first|originally|to begin with|in the beginning|start with|started with|begin with|began with)\\b', 句[-1]))
    del 放過記[:]
    免點名.clear()
    後加[0] = 0
    try:
        子狀_ = [list(短2), list(短2源_)]
        _跟(子狀_, 短)
        for 短位_, s in enumerate(短):
            _當前句號[0] = 子狀_[1][短位_] if 短位_ < len(子狀_[1]) else None
            if 追蹤 is not None:
                n0 = len(T.行)
                b0 = 追蹤帳(T) if 追蹤帳 else None
                存句_ = _存帳(T)
                try:
                    _寫態(T, s)
                    追蹤.append((s, list(T.行[n0:]), b0, 追蹤帳(T) if 追蹤帳 else None, '', dict(T.名)))
                except Exception as e_:
                    _還帳(T, 存句_)
                    追蹤.append((s, [], None, None, str(e_)[:60] or repr(e_)[:60], dict(T.名)))
                continue
            if 模式 == '全放':
                n0, t0_ = (len(T.行), T.t)
                存句_ = _存帳(T)
                try:
                    _寫態(T, s)
                except Z.放棄 as e:
                    _還帳(T, 存句_)
                    放過記.append('跳句:' + re.sub('[：（].*', '', str(e)))
                except Exception:
                    _還帳(T, 存句_)
                    放過記.append('跳句:例外')
            else:
                n0_ = len(T.行)
                try:
                    _寫態(T, s)
                finally:
                    列源.append((s, list(T.行[n0_:])))
                    列源號[len(列源) - 1] = _當前句號[0]
                    try:
                        句態記[s] = getattr(T, '否定態', {}).get(s) or ('預期' if any((L_ in (getattr(T, '預期列', None) or []) for L_ in T.行[n0_:])) else 句態(s))
                    except Exception:
                        pass
        if getattr(T, '否定列', None):
            for L_ in T.否定列:
                if L_ in T.行:
                    T.行.remove(L_)
                    未實現列.append(L_)
            if getattr(T, '買', None):
                T.買 = [b_ for b_ in T.買 if not b_.get('否定')]
        問未來_ = bool(re.search('\\b(?:will|would|shall|needs?|going to|should|must|have to|has to|can|could|plans?|wants?)\\b', 句[-1]) or re.search('\\b(?:cost|costs|spend|spent|pay|paid|change|price)\\b', 句[-1]))
        有預期買_ = [b_ for b_ in getattr(T, '買', None) or [] if b_.get('預期') and (not b_.get('否定'))]
        if 有預期買_ and (not getattr(T, '預期列', None)) and (not 問未來_):
            for b_ in 有預期買_:
                for 鍵_ in ('總', '價', 'n'):
                    if b_.get(鍵_) is not None:
                        未實現列.append(f'未實現 {b_[鍵_]}')
            T.買 = [b_ for b_ in T.買 if not b_.get('預期')]
            _枝('態', '問現在／過去：預期的購買不算')
        if getattr(T, '預期列', None) and (not 問未來_):
            for L_ in T.預期列:
                if L_ in T.行:
                    T.行.remove(L_)
                    未實現列.append(L_)
            if getattr(T, '買', None):
                T.買 = [b_ for b_ in T.買 if not b_.get('預期')]
            _枝('態', '問現在／過去：預期事件不算')
        全文_ = ' '.join(句)
        for c_ in 短:
            if re.search('\\b(?:to|from|with|for) (?:him|her)(?:[.,;]|$| (?:and|or|in|on|at|as|than|now|today|back|every|each|per|after|before|so|too|again)\\b)', c_):
                _守('受詞代名詞指不回去（不知道是誰）', c_[:50])
            if re.search('\\b(?:[Hh]is|[Hh]er|[Tt]heir) ' + _還._關係修 + _還._關係人 + "\\b(?!'s)", c_) if _還 is not None else False:
                _守('所有格的人不知道是誰的（前面有兩個以上的人）', c_[:50])
            if re.search('(?<![\\w$./])\\d[\\d,]* of (?:them|those|these)(?:[.,;]|$| (?!(?:[a-z]+s)\\b))', c_):
                _守('N of them 指不回去（前面有兩種以上的東西）', c_[:50])
        try:
            名物_ = {v_[0]: k_[2:] for k_, v_ in T.名.items() if k_.startswith('物:')}
            量_ = {}
            for L_ in T.行:
                m量_ = re.match('^t0 量\\((\\S+?), (物\\d+), x\\d+=(\\d+(?:\\.\\d+)?)\\)', L_)
                if m量_:
                    量_[m量_.group(1), 名物_.get(m量_.group(2), '')] = Fraction(m量_.group(3))
            for (e_, n_), H_ in list(量_.items()):
                if ' ' in n_ or not n_:
                    continue
                那_ = T.名.get('那裡', (None,))[0]
                部_ = [v_ for (e2_, n2_), v_ in 量_.items() if (e2_ == e_ or 那_ in (e2_, e_)) and n2_ != n_ and (n2_.split()[-1] == n_)]
                if len(部_) >= 2 and sum(部_) > H_:
                    _守('部分加起來比整體多（條件對不上）', f'{n_}：{H_} 對 {sum(部_)}')
        except Z.放棄:
            raise
        except Exception:
            pass
        if re.search('\\b\\d[\\d.,]* times (?:more|as many more)\\b', 全文_):
            _守('N times more：有兩種讀法（×N 或 ×(N+1)）')
        if re.search('\\b(?:weekdays?|weekends?)\\b', 全文_) and (T.率 or any(('重複(' in L for L in T.行))):
            _守('率只在 weekdays／weekends 成立：這版不分')
        for i_, s_ in enumerate(句[:-1]):
            if not re.search('\\d', s_) and re.search('\\b(?:back|again|return(?:s|ed)?|refund(?:s|ed)?|split(?:s)?|share(?:s|d)?|another|except|both ways|round trip|each way)\\b', s_):
                _守('沒有數字但會改變數量的句子沒讀到', s_[:50])
        if re.search('\\bcosts? \\$\\d[\\d.,]* (?:more|less) than\\b|\\bis \\$\\d[\\d.,]* (?:more expensive|cheaper|more|less) than\\b', 全文_) and len(re.findall('\\bcosts? \\$\\d[\\d.,]* (?:more|less) than\\b|\\bis \\$\\d[\\d.,]* (?:more expensive|cheaper|more|less) than\\b', 全文_)) != getattr(T, '價比讀了', 0):
            _守('價格跟價格比（costs $N more than …）：這版還不會讀')
        if re.search('\\bleaving \\d[\\d,.]* ', 全文_):
            _守('leaving N：是做完之後剩下的狀態，這版沒讀')
        if re.search('\\bsplits? (?:the|that|this|their) (?:cost|bill|price|total|check)\\b|\\bshares? the (?:cost|bill)\\b|\\bgo(?:es)? halves\\b', 全文_):
            _守('分攤費用沒讀到')
        if len(getattr(T, '買', []) or []) > 1 and re.search('\\b(?:paid|pays|pay|spent|spends|spend)\\b[^.?]*\\$\\d[^.?]*\\b(?:in total|altogether|in all|total)\\b', 全文_):
            _守('總共付了 $N：是全部的合計，不是另一筆購買')
        帳文_ = ' '.join(T.行) + ' ' + repr([getattr(T, k_, None) for k_ in ('價', '買', '每', '率', '調', '付')]) + ' ' + ' '.join(未實現列)

        def _在帳(n_):
            f_ = F(n_.replace(',', ''))
            樣_ = {str(f_), f'{f_.numerator}, {f_.denominator}', f'{f_.numerator}/{f_.denominator}'}
            return any((re.search('(?<![\\d/.])' + re.escape(w_) + '(?![\\d/.])', 帳文_) for w_ in 樣_))
        for s_ in 句[:-1]:
            for n_ in re.findall('\\$(\\d[\\d,]*(?:\\.\\d+)?)', s_):
                if not _在帳(n_):
                    _守('題目裡的金額沒被讀進表裡', '$' + n_)
        for k_ in getattr(T, '價', {}) or {}:
            if k_ in getattr(T, '價被比', ()):
                continue
            買名_ = [str(b_.get('on', '')) for b_ in getattr(T, '買', []) or []]
            if 買名_ and k_ in ('that', 'which', 'it', 'this', 'one', 'each') or (買名_ and (not any((k_ == o_ or k_.split()[-1] == o_.split()[-1] for o_ in 買名_ if o_))) and (not re.search('\\b' + re.escape(k_.split()[-1]) + 's?\\b', 句[-1].lower()))):
                _守('有價格沒有對應的購買（也沒被問到）', k_)
        if any((re.search('移[轉動]\\(((?:人|處)\\d+) -> \\1,', L_) for L_ in T.行)):
            _守('自己搬給自己（來源和去處是同一個）')
        if re.search('\\$\\d[\\d.,]* (?:per|a|an|each|every) (?:day|week|month|year|hour|night)\\b', 全文_) and (not T.率) and (not any(('重複(' in L_ for L_ in T.行))):
            _守('每單位時間的錢沒讀成率')
        for s_ in 句[:-1]:
            if len(re.findall('\\bfor \\$\\d', s_)) >= 2 and len(re.findall('\\b(?:each|apiece)\\b', s_)) == 1:
                _守('兩個 for $N 只有一個 each：哪個是單價不明')
            m分給_ = re.search('(?:\\b\\d+/\\d+|\\bhalf|\\ba third|\\ba quarter|\\b\\d+%|\\b\\d+ percent) of (?:his|her|their|the|its) [a-z ]+? to ([A-Z][a-z]+|his|her|their)\\b', s_)
            if m分給_ and (re.search('\\b(?:altogether|in total|in all|combined|together|they|both)\\b', 句[-1]) or re.search('\\b' + re.escape(m分給_.group(1)) + '\\b', 句[-1])):
                _守('分數給了別人：收的人沒進帳，而問句問到他（或問合計）')
            if re.search('\\b(?:per|a|each|every) (?:day|week|hour|month) to [A-Z][a-z]+|\\bto [A-Z][a-z]+ (?:per|each|every|a) (?:day|week|hour|month)', s_):
                _守('每單位時間給別人：收的人沒進帳')
            if re.match('^(?:They|The [a-z]+s|These|Those) costs? \\$\\d[\\d.,]*\\.?$', s_):
                _守('複數主詞的價格沒說 each：單價還是總價不明')
        for 屬_, 單們_ in (('height', ('\\b(?:feet|foot|ft)\\b', '\\b(?:inch|inches)\\b', '\\b(?:cm|centimeters?)\\b', '\\b(?:meters?)\\b')), ('weight', ('\\b(?:pounds?|lbs?)\\b', '\\b(?:ounces?|oz)\\b', '\\b(?:kg|kilograms?)\\b', '\\b(?:grams?)\\b')), ('length', ('\\b(?:feet|foot|ft)\\b', '\\b(?:inch|inches)\\b', '\\b(?:cm|centimeters?)\\b', '\\b(?:meters?)\\b', '\\b(?:miles?)\\b', '\\b(?:yards?)\\b'))):
            if any((a_ == '屬性' and b_.startswith(屬_) for a_, b_ in 走過)) and sum((bool(re.search(p_, 全文_)) for p_ in 單們_)) >= 2:
                _守('同一種屬性用了兩種單位（要先換算，這版不換）', 屬_)
        if any((b_ == '打算買＝買' for _a, b_ in 走過)) and (not any((b_ == '預期事件（情態拿掉、標成未來）' for _a, b_ in 走過))) and (not re.search('\\b(?:spend|cost|pay|money|change|dollars?|price)\\b', 句[-1])):
            _守('打算買（還沒買）卻被問現在有多少')
        if re.search('\\b(?:plans?|wants?|hopes?|intends?|needs?|would like|is going|are going) to\\b[^.?]*\\band (?:give|sell|eat|use|donate|send|lend)\\b', 全文_):
            _守('打算做的事（還沒做）被當成做了')
        if re.search('\\bbefore (?:he|she|they|[A-Z][a-z]+) [a-z]+ (?:half|\\d|a |an |the |some )', 句[-1]):
            _守('問某個事件之前有多少：這版只會反推到最開始')
        人們_ = [v_[0] for k_, v_ in T.名.items() if v_[1] == '人']
        if re.search('\\b(?:does|did|do|will|is|was|has) (?:he|she)\\b', 句[-1]) and len(set(人們_)) >= 2 and T.末主 and 人們_ and (T.末主 != 人們_[0]):
            _守('問句的 he／she：題裡有好幾個人，最後講到的人不是主角')
        m所_ = re.search("\\b([A-Z][a-z]+)'s ([a-z]+)\\b", 句[-1])
        if m所_ and _主類.判('The ' + m所_.group(2))['類'] == '人' and (m所_.group(1).lower() + "'s " + m所_.group(2) not in T.名) and (m所_.group(2) not in T.名) and (any((k_.endswith(' ' + m所_.group(2)) or k_ == m所_.group(2) for k_ in T.名 if not k_.startswith('物:'))) is False) and (m所_.group(1).lower() in T.名):
            _守("問句問的是 X's Y，帳上只有 X", m所_.group(0))
        for r_ in 還原記:
            m主_ = re.search("(?:in|on|into|onto|inside) (?:each|every)(?: one)? of ([A-Z][a-z]+)'s \\d+ ([a-z]+)", r_[0]) if isinstance(r_[0], str) else None
            if m主_ and str(r_[2][0]).startswith('each'):
                A_ = Z._物(m主_.group(2))
                if any((k_ == A_ or k_.split()[-1] == A_ for k_ in T.持)) and len({h_ for k_, hs_ in T.持.items() if k_ == A_ or k_.split()[-1] == A_ for h_ in hs_}) > 1:
                    _守('每個 A 有 M 個 B 只說了某一個人的 A：別人也有 A，不能套到別人身上', m主_.group(0)[:40])
        變過_ = set()
        for L_ in T.行:
            m比_ = re.match('^t(\\d+) 比較\\(((?:人|處)\\d+), ((?:人|處)\\d+), (物\\d+),', L_)
            屬物_ = {v_[0] for k_, v_ in T.名.items() if k_ in ('物:age', '物:height', '物:weight', '物:length')}
            if m比_ and m比_.group(4) not in 屬物_ and ((m比_.group(2), m比_.group(4)) in 變過_ or (m比_.group(3), m比_.group(4)) in 變過_):
                _守('跟一個已經變過的量比較（不知道比的是之前還是之後）')
            for m移_ in re.finditer('移[轉動]\\((\\S+) -> ([^,]+), (物\\d+),', L_):
                變過_.add((m移_.group(1), m移_.group(3)))
                變過_.add((m移_.group(2), m移_.group(3)))
        for k未_ in getattr(T, '未知起始', set()):
            if k未_ in T.名 and any((re.search(f'\\b{T.名[k未_][0]}\\b', L_) for L_ in T.行)) and (not any((re.match(f'^t0 量\\({T.名[k未_][0]}, 物\\d+, x\\d+=', L_) for L_ in T.行))):
                raise Z.放棄('這個人原本有幾個沒說（只說比誰少／有一些），不能從 0 算起：' + k未_)
        _比較補時(T)
        _整體補和(T)
        問行 = _問2(T, 句[-1])
        _核問總稱(T, 句[-1], 問行)
    except Z.放棄 as e:
        return (None, str(e))
    except Exception as e:
        return (None, '例外 ' + repr(e)[:70])
    for on待_, 動待_ in getattr(T, '待容器', []):
        if not any((e_.get('用') and e_['A'].split()[-1] == on待_.split()[-1] for e_ in T.每)):
            return (None, '動詞方向不知：' + 動待_)
    if any((not e.get('用') for e in T.每)):
        if 模式 == '正常':
            return (None, '有「每…」的量沒用到')
        放過記.append('守:有「每…」的量沒用到')
    if not T.行:
        return (None, '沒有可寫的句子')
    return (T.文(問行), 'ok')

def _接回(表文, 鏈行):
    import 點名圖
    判 = 點名圖.判(表文, 鏈行)
    if not 判 or any((k != '塊外' for _i, _L, k in 判)):
        return None
    列 = 表文.splitlines()
    名 = dict(re.findall('^名 (物\\d+) = (.+?) ;', 表文, re.M))
    問格 = set()
    for L in 列:
        if L.startswith('問') or '=?' in L:
            問格 |= 點名圖.格們(L)[0]
    if not 問格:
        return None
    資 = [點名圖.格們(L) for L in 列]
    塊 = set(問格)
    變 = True
    while 變:
        變 = False
        for c, v in 資:
            if c & 塊 and (not c <= 塊):
                塊 |= c
                變 = True
    for i, L, _k in 判:
        m = re.match('^(t\\d+) (移[轉動])\\((外|\\S+?) -> (外|\\S+?), (物\\d+), (.+)\\)$', L)
        if not m:
            return None
        甲, 乙, o = (m.group(3), m.group(4), m.group(5))
        做 = 乙 if 甲 == '外' else 甲
        if 甲 != '外' and 乙 != '外':
            return None
        頭 = 名.get(o, '').split()[-1] if 名.get(o) else ''
        活動 = len(名.get(o, '').split()) >= 2 and 名.get(o, '').split()[0] in _活動動 | {'sold'}
        候 = sorted({c for c in 塊 if c.split('.')[0] != 做 and 名.get(c.split('.')[1], '').split()[-1:] == [頭]})
        if len({c.split('.')[0] for c in 候}) != 1 or len({c.split('.')[1] for c in 候}) != 1:
            return None
        e2, o2 = 候[0].split('.')
        if not any((re.match(f'^t\\d+ 量\\({e2}, {o2}, x\\d+=', X) for X in 列)):
            return None
        出 = 甲 != '外' or 活動
        列[i - 1] = f'{m.group(1)} {m.group(2)}({e2} -> 外, {o2}, {m.group(6)})' if 出 else f'{m.group(1)} {m.group(2)}(外 -> {e2}, {o2}, {m.group(6)})'
    return '\n'.join((L for L in 列 if not re.match('^t0 量\\(\\S+, \\S+, 0\\)\\s+# 【預設】', L) or any((L.split('(')[1].split(',')[0] + '.' + L.split(', ')[1] in 點名圖.格們(X)[0] for X in 列 if X is not L and (not X.startswith('名'))))))
掛救 = []
每當事件 = [False]

def 解(q):
    import os as _os掛
    if getattr(解, '_在掛', False):
        return _解一次(q)
    del 掛救[:]
    句守_ = 題文正規.切句(re.sub('\\s+', ' ', q).strip(), '舊一格前瞻錢數')
    for i_, s_ in enumerate(句守_):
        if i_ and re.search('\\beach one\\b', s_) and (len(re.findall('\\b\\d+ (?:[a-z\\-]+ ){0,2}?[a-z]+s\\b(?! of\\b)', 句守_[i_ - 1])) >= 2):
            return (None, 'each one 指誰不明：前一句有兩種以上帶數量的東西')
    身守_ = ' '.join(句守_[:-1]).lower()
    if re.search('\\bthat day\\b', 句守_[-1].lower()) and len(set(re.findall('\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|yesterday|today)\\b', 身守_))) >= 2 or (re.search('\\bthat (?:morning|afternoon|evening|night)\\b', 句守_[-1].lower()) and len(set(re.findall('\\b(morning|afternoon|evening|night)\\b', 身守_))) >= 2):
        return (None, '問句挑一段時間（that day），題身有兩段以上時間：這版不答')
    未來rx_ = '(?:' + '|'.join(sorted((re.escape(w_) for w_ in __import__('字表').未來助動), key=len, reverse=True)) + ')'
    if any((re.search('\\b' + 未來rx_ + ' (?:not |also |then |soon |later )?(?!be\\b|have\\b|turn\\b|become\\b)[a-z]+\\b[^.?!]*\\d', s_) for s_ in 句守_[:-1])) and (not re.search('\\b(?:will|would|shall|after|if|once|when)\\b', 句守_[-1])):
        return (None, '未來的事（will＋數量）而問的是現在：這版不答')
    v, 表 = _解一次(q)
    if v is None and str(表).startswith('有「每…」的量沒用到'):
        存_ = (list(走過), list(通報記), list(還原記))
        每當事件[0] = True
        try:
            v二, 表二 = _解一次(q)
        except Exception:
            v二, 表二 = (None, '')
        finally:
            每當事件[0] = False
        if v二 is not None:
            走過.append(('第二讀', '每 A 用 N B 沒人用 → 當成一次的事件'))
            return (v二, 表二)
        走過[:], 通報記[:], 還原記[:] = 存_
    if v is not None or _os掛.environ.get('造表線_掛主線還原', '1') == '0':
        return (v, 表)
    try:
        import 掛接 as _掛
        枝們 = list(_掛.改寫們(q))
    except Exception:
        枝們 = []
    原走過, 原通報, 原還原 = (list(走過), list(通報記), list(還原記))
    解._在掛 = True
    try:
        for 名, q2 in 枝們:
            try:
                v2, 表2 = _解一次(q2)
            except Exception:
                v2 = None
            if v2 is not None and 名 == '上位' and any(('有數字沒用到' in x_ for x_ in 通報記)):
                v2 = None
            if v2 is not None:
                掛救.append((名, q2))
                走過.append(('主線還原', 名))
                return (v2, 表2)
    finally:
        解._在掛 = False
    走過[:], 通報記[:], 還原記[:] = (原走過, 原通報, 原還原)
    if _os掛.environ.get('造表線_換字', '1') != '0' and (not getattr(解, '_在換', False)):
        try:
            import json as _json換
            if not hasattr(解, '_換表'):
                路_ = _os掛.path.join(_os掛.path.dirname(_os掛.path.abspath(__file__)), '換字表.jsonl')
                解._換表 = [_json換.loads(l_) for l_ in open(路_, encoding='utf8') if l_.strip()] if _os掛.path.exists(路_) else []
            只_ = _os掛.environ.get('造表線_換字只')
            條們_ = [c_ for c_ in 解._換表 if not 只_ or c_['名'] == 只_]
            原q_ = re.sub('\\s+', ' ', q).strip()
            試_ = []
            全_ = 原q_
            for c_ in 條們_:
                if c_.get('同單位'):
                    m同_ = re.search(c_['原'], 原q_)
                    if not m同_:
                        continue
                    u同_ = m同_.group(int(c_['同單位'])).lower().rstrip('s')
                    身同_ = 原q_[:m同_.start()]
                    後同_ = [w_.lower().rstrip('s') for w_ in re.findall('\\d[\\d.,/]* ([A-Za-z]+)', 身同_)]
                    if not 後同_ or any((w_ != u同_ for w_ in 後同_)):
                        continue
                一_ = re.sub(c_['原'], c_['換'], 原q_)
                全_ = re.sub(c_['原'], c_['換'], 全_)
                if 一_ != 原q_:
                    試_.append((c_['名'], 一_))
            if len(試_) > 1:
                試_.append(('全部', 全_))
            解._在換 = True
            try:
                for 名_, q換_ in 試_:
                    v換_, 表換_ = 解(q換_)
                    if v換_ is not None:
                        走過.append(('換字', 名_))
                        return (v換_, 表換_)
            finally:
                解._在換 = False
        except Exception:
            解._在換 = False
    if _os掛.environ.get('造表線_各次', '1') != '0':
        try:
            q時_ = re.sub('\\b(?:that|this) (day|morning|afternoon|evening|night|week|weekend|month|year)\\b', '', re.sub('\\s+', ' ', q).strip())
            q時_ = re.sub(' +([.?,])', '\\1', re.sub('  +', ' ', q時_))
            時詞_ = set(re.findall('\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|yesterday|today|tomorrow)\\b', q.lower()))
            if q時_ != re.sub('\\s+', ' ', q).strip() and len(時詞_) <= 1 and (not re.search('\\bthat (?:morning|afternoon|evening|night)\\b', q.lower().split('. ')[-1])):
                v時_, 表時_ = 解(q時_)
                if v時_ is not None:
                    走過.append(('時間指示詞', 'that day'))
                    return (v時_, 表時_)
            句各_ = 題文正規.切句(re.sub('\\s+', ' ', q).strip(), '舊一格前瞻錢數')
            rx各_ = re.compile('\\b(\\d+) ([a-z][a-z \\-]*?) (to|in|on|for|onto|into|at) (?:each|every one) of (?:the |her |his |their |its )?(\\d+) ([a-z][a-z \\-]*?)(?=[.,;]| and | then |$)')
            問各_ = 句各_[-1].lower()
            換過_ = False
            新各_ = []
            for 句_ in 句各_[:-1]:
                m_ = rx各_.search(句_)
                if m_ and (not re.search('\\b(?:each|every|per|and|or)\\b', m_.group(2) + ' ' + m_.group(5))):
                    頭_ = m_.group(5).split()[-1]
                    根_ = 頭_[:-3] if 頭_.endswith('ies') else 頭_[:-2] if 頭_.endswith(('ches', 'shes', 'xes', 'sses')) else 頭_.rstrip('s')
                    if 根_ not in 問各_ and 根_ not in ' '.join((x for x in 句各_[:-1] if x is not 句_)).lower():
                        句_ = 句_[:m_.start()] + f'{int(m_.group(1)) * int(m_.group(4))} {m_.group(2)} {m_.group(3)} the {m_.group(5)}' + 句_[m_.end():]
                        換過_ = True
                新各_.append(句_)
            if 換過_:
                v各_, 表各_ = 解(' '.join(新各_ + [句各_[-1]]))
                if v各_ is not None:
                    走過.append(('各次', 'M×K'))
                    return (v各_, 表各_)
        except Exception:
            pass
    if _os掛.environ.get('造表線_識字幹', '1') != '0':
        try:
            import 識字幹 as _識
            識_ = _識.寫(題文正規.切句(re.sub('\\s+', ' ', q).strip(), '舊一格前瞻錢數'))
            if 識_:
                import 因果模擬 as _CS識
                import 點名圖 as _點識
                R識_ = _CS識.模擬(識_[0])
                if R識_ and R識_[0].get('判') == '答':
                    鏈識_ = set((int(x) for x in re.findall('行(\\d+)', ' '.join((str(c) for c in R識_[0].get('鏈') or [])))))
                    if not _點識.判(識_[0], 鏈識_):
                        走過.append(('識字', 識_[1][:40]))
                        return (R識_[0].get('值'), 識_[0])
        except Exception:
            pass
    return (v, 表)

def _解一次(q):
    表文, 說 = 造(q)
    if 表文 is None:
        return (None, 說)
    if any((b_ == '活動量（做了多少）' for _a, b_ in 走過)) and re.search('\\b(?:left to|still (?:have|has|need|needs)|remain(?:s|ing)? to|more (?:[a-z]+ ){0,3}(?:to|until|before)|have to (?:[a-z]+ )?to reach|to reach|to finish)\\b', 題文正規.切句(re.sub('\\s+', ' ', q).strip(), '舊一格')[-1].lower()):
        return (None, '問的是還剩多少要做，表裡只有做了多少\n' + 表文)
    if re.search("(?m)^名 人\\d+ = [a-z' ]+ (?:he|she|they) ;", 表文):
        return (None, '持有者的名字是「一串字＋代名詞」：主詞讀錯了\n' + 表文)
    import 因果模擬 as CS
    try:
        R = CS.模擬(表文)
    except Exception as e:
        return (None, '模擬例外 ' + repr(e)[:80] + '\n' + 表文)
    if R and R[0].get('判') == '答':
        鏈行 = set((int(x) for x in re.findall('行(\\d+)', ' '.join((str(c) for c in R[0].get('鏈') or [])))))
        m問那_ = re.search('(?m)^問 (處\\d+)\\.(物\\d+)', 表文)
        m那_ = re.search('(?m)^名 (處\\d+) = 那裡 ;', 表文)
        if m問那_ and m那_ and (m問那_.group(1) != m那_.group(1)):
            for i, L in enumerate(表文.splitlines(), 1):
                if i not in 鏈行 and re.search(f'移[轉動]\\(\\S+ -> {m那_.group(1)}, {m問那_.group(2)}, x\\d+=', L):
                    return (None, f'點名·被問的東西有一筆放在沒說名字的地方（那裡），沒用到：第 {i} 行（{L[:40]}）\n' + 表文)
        if 第二讀 and (not getattr(解, '_在接回', False)):
            新表 = _接回(表文, 鏈行)
            if 新表:
                解._在接回 = True
                try:
                    R2 = CS.模擬(新表)
                    if R2 and R2[0].get('判') == '答':
                        鏈2 = set((int(x) for x in re.findall('行(\\d+)', ' '.join((str(c) for c in R2[0].get('鏈') or [])))))
                        import 點名圖
                        if not 點名圖.判(新表, 鏈2):
                            _枝('點名', '第二讀·事件接回有東西的主體')
                            return (R2[0].get('值'), 新表)
                except Exception:
                    pass
                finally:
                    解._在接回 = False
        現格_ = set()
        for i, L in enumerate(表文.splitlines(), 1):
            m現_ = re.match('^t\\d+ 量\\((\\S+?), (\\S+?), x\\d+=', L)
            if m現_ and '【現在】' in L and (i in 鏈行):
                現格_.add((m現_.group(1), m現_.group(2)))
        核過_ = set()
        if 現格_:
            for i, L in enumerate(表文.splitlines(), 1):
                for a_, o_ in 現格_:
                    if i not in 鏈行 and '【現在】' not in L and (re.match(f'^t0 量\\({a_}, {o_}, x\\d+=', L) or re.match(f'^t\\d+ 移[轉動]\\((?:{a_} -> \\S+|\\S+ -> {a_}), {o_}, x\\d+', L)):
                        核過_.add(i)
            if 核過_:
                _枝('點名', '現在的狀態核對過前面的起始量和事件')
        for i, L in enumerate(表文.splitlines(), 1):
            if '【未知量】' in L and i not in 鏈行 and (i not in 核過_) and (模式 == '正常'):
                問過去u_ = any((b_ in ('過去事件的量·幾筆加總', '問事件的量（做了多少，不是現在有多少）') for _a, b_ in 走過))
                if 問過去u_ and 點名通報 in ('全部', '過去事件'):
                    通報記.append(f'有一件沒說多少的事沒用到：第 {i} 行 {L[:50]}')
                    continue
                return (None, '點名·未知量沒進推導鏈：第 ' + str(i) + ' 行 ' + L.split('#')[0].strip() + '\n' + 表文)
        for i, L in enumerate(表文.splitlines(), 1):
            變 = re.search('\\b(x\\d+)=', L)
            if 變 and 變.group(1) in 免點名:
                continue
            if i in 核過_:
                continue
            if 變 and (not L.startswith('問')) and (i not in 鏈行) and any((j + 1 in 鏈行 and re.search('\\b' + 變.group(1) + '\\b(?!=)', 表文.splitlines()[j]) for j in range(len(表文.splitlines())))):
                continue
            m數 = re.match('^t0 量\\((處\\d+), (物\\d+), x\\d+=(\\d+)\\)$', L)
            if m數 and i not in 鏈行:
                名表 = dict(re.findall('^名 (\\S+) = (.+?) ;', 表文, re.M))
                if 名表.get(m數.group(1)) == '那裡' and sum((1 for k_, v_ in 名表.items() if not k_.startswith('物') and v_.split()[-1] == 名表.get(m數.group(2), '?').split()[-1] and (len(v_.split()) >= 2))) == int(m數.group(3)):
                    continue
            m賣 = re.search('量\\((\\S+?), (\\S+?), x\\d+=', L)
            if m賣 and i not in 鏈行 and any((re.search('移轉\\(' + re.escape(m賣.group(1)) + ' -> 外, ' + re.escape(m賣.group(2)) + ', (x\\d+)=', 列_) and re.search('\\b' + re.search('(x\\d+)=', 列_).group(1) + '\\b(?!=)', 表文.replace(列_, '')) for 列_ in 表文.splitlines())):
                continue
            if re.search('\\bx\\d+=', L) and (not L.startswith('問')) and (i not in 鏈行):
                mm = re.search('量\\((\\S+?), (\\S+?),', L) or re.search('移轉\\(外 -> (\\S+?), (\\S+?),', L)
                列 = 表文.splitlines()
                if mm and any((j + 1 in 鏈行 and re.search('移轉\\(' + re.escape(mm.group(1)) + ' -> (?!外)\\S+, ' + re.escape(mm.group(2)) + ',', 列[j]) for j in range(len(列)))):
                    continue
                if 模式 != '正常':
                    if '守:點名' not in 放過記:
                        放過記.append('守:點名')
                    continue
                m問變_ = re.search('(?m)^問 (x\\d+)\\s*$', 表文)
                if m問變_ and re.search('\\b' + m問變_.group(1) + '=', L):
                    continue
                try:
                    名表8_ = dict(re.findall('(?m)^名 (\\S+) = (.+?) ;', 表文))
                    問行8_ = [x_ for x_ in 表文.splitlines() if x_.startswith('問 ')]
                    問格8_ = set(re.findall('((?:人|處)\\d+)\\.(物\\d+)', 問行8_[-1])) if 問行8_ else set()
                    m問y8_ = re.match('^問 (y\\d+)\\s*$', 問行8_[-1]) if 問行8_ else None
                    if m問y8_:
                        for x_ in 表文.splitlines():
                            if re.search('加總\\(' + m問y8_.group(1) + '=\\?', x_) or re.search('比較\\([^)]*\\b' + m問y8_.group(1) + '\\b', x_):
                                問格8_ |= set(re.findall('((?:人|處)\\d+)\\.(物\\d+)', x_))
                            m量y8_ = re.search('量\\(((?:人|處)\\d+), (物\\d+), ' + m問y8_.group(1) + '\\)', x_)
                            if m量y8_:
                                問格8_.add((m量y8_.group(1), m量y8_.group(2)))
                    列體8_ = re.findall('(?:人|處)\\d+', L.split('#')[0])
                    列物8_ = re.search('物\\d+', L)
                    if re.match('^t\\d+ 比較\\(', L) and re.search('(?m)^問 x\\d+\\s*$', 表文):
                        return (None, f'點名·有一列比較沒用到（關係不是干擾）：第 {i} 行（{L[:40]}）\n' + 表文)
                    m比格8_ = re.match('^t\\d+ 比較\\(((?:人|處)\\d+)\\.(物\\d+)@', L)
                    if m比格8_ and re.search('(?m)^問 ' + m比格8_.group(1) + '\\.' + m比格8_.group(2) + '\\b', 表文):
                        return (None, f'點名·被問的那一格後來被平分／比較過，這一列沒用到：第 {i} 行（{L[:40]}）\n' + 表文)
                    問主9_ = {a_ for a_, _o in 問格8_}
                    if 問格8_ and re.match('^t\\d+ 移[轉動]\\(', L):
                        源句9_ = next((c_ for c_, rs_ in 列源 if any((r_.split('#')[0].strip() == L.split('#')[0].strip() for r_ in rs_))), '')
                        if re.search('\\b(?:' + '|'.join((re.escape(w_) for w_ in __import__('字表').歸還詞)) + ')\\b', 源句9_.lower()):
                            return (None, f'點名·還回來（back／returned）的事件沒接上：第 {i} 行（{L[:40]}）\n' + 表文)
                        問名9_ = {名表8_.get(a_, '') for a_ in 問主9_ if a_.startswith('人')}
                        主詞是問的人9_ = bool(問名9_) and bool(re.match('^(?:(?:and|then|later|also) )*(?:he|she|they|' + '|'.join((re.escape(n_) for n_ in 問名9_ if n_)) + ')\\b', 源句9_.lower()) or re.match('^(?:(?:and|then|later|also) )*[a-z]+(?:ed|s)? \\d', 源句9_.lower()))
                        m數9_ = re.search('x\\d+=(\\d+)\\)', L)
                        代回9_ = bool(m數9_) and any((re.search('\\b' + m數9_.group(1) + ' of them\\b', str(r_[0]).lower()) for r_ in 還原記))
                        主詞是問的人9_ = 主詞是問的人9_ or (bool(問名9_) and bool(re.search('\\b(?:he|she|they|' + '|'.join((re.escape(n_) for n_ in 問名9_ if n_)) + ') [a-z]+ \\d', 源句9_.lower())))
                        if not set(列體8_) & 問主9_ and 主詞是問的人9_ and 代回9_:
                            return (None, f'點名·被問的人做的事被記到別的帳上：第 {i} 行（{L[:40]}）\n' + 表文)
                        if set(列體8_) & 問主9_ and 列物8_ and m數9_ and (int(m數9_.group(1)) >= 2):
                            物名9_ = 名表8_.get(列物8_.group(0), '')
                            if 物名9_ and re.search('(?<![\\w.])' + m數9_.group(1) + ' ' + re.escape(物名9_) + ' (?:away|off|out|back|up|down|free|loose)\\b', 源句9_.lower()) and (not 物名9_.endswith(('fish', 'sheep', 'deer'))):
                                return (None, f'點名·數字後面的字不是複數名詞，這一列的東西多半讀錯了：第 {i} 行（{L[:40]}）\n' + 表文)
                    if 問格8_ and 列體8_ and set(列體8_) & 問主9_:
                        if any((b_ == '上位詞·問的是幾種東西的總稱' for _a, b_ in 走過)) or any((a_ == '主線還原' and b_ == '上位' for a_, b_ in 走過)):
                            return (None, f'點名·問總稱而被問的人身上有一列沒用到：第 {i} 行（{L[:40]}）\n' + 表文)
                    if 問格8_ and 列物8_ and 列體8_:
                        同種8_ = any((名表8_.get(o_, '?').split()[-1] == 名表8_.get(列物8_.group(0), '!').split()[-1] for _a, o_ in 問格8_))
                        問主8_ = {a_ for a_, _o in 問格8_}
                        if 同種8_ and (not set(列體8_) & 問主8_):
                            源句8_ = next((c_ for c_, rs_ in 列源 if any((r_.split('#')[0].strip() == L.split('#')[0].strip() for r_ in rs_))), '')
                            提到8_ = any((re.search('\\b' + re.escape(名表8_.get(a_, '?')) + '\\b', 源句8_.lower()) for a_ in 問主8_ if 名表8_.get(a_, '那裡') != '那裡'))
                            無名8_ = any((名表8_.get(e_, '那裡') == '那裡' for e_ in 列體8_))
                            受代8_ = bool(re.search('\\b(?:bought|buys|gave|gives|handed|hands|sent|sends|brought|brings|got|gets|made|makes|baked|lent|lends|mailed|passed|passes|offered|offers) (?:' + '|'.join((w_ + '(?= (?:\\d|a |an |some |another |the ))' if w_ == 'her' else re.escape(w_) for w_ in __import__('字表').受詞代名詞)) + ')\\b', 源句8_))

                            def _有名8_(e_):
                                n_ = 名表8_.get(e_, '')
                                w_ = n_.split()[-1] if n_ else ''
                                return bool(w_) and bool(re.search('\\b' + re.escape(w_.capitalize()) + '\\b', q)) and (not re.search('\\b' + re.escape(w_) + '\\b', q))
                            路人8_ = bool(re.search('移轉\\(外 -> 人\\d+,', L)) and (not any((_有名8_(e_) for e_ in 列體8_ if e_.startswith('人')))) and all((a_.startswith('處') for a_ in 問主8_)) and bool(re.search('\\b(?:bought|buys|buy|took|takes|take|picked|picks|grabbed|grabs|ordered|orders|purchased|purchases|borrowed|borrows|checked out)\\b', 源句8_.lower()))
                            if 受代8_ or 路人8_:
                                return (None, f'點名·同一種東西記在別人身上，但那一句不像干擾（給被問的人／路人從這裡拿）：第 {i} 行（{L[:40]}）\n' + 表文)
                            if 提到8_ or 無名8_:
                                return (None, f'點名·同一種東西的列沒接上（不是干擾）：第 {i} 行（{L[:40]}）\n' + 表文)
                except Exception:
                    pass
                m問物_ = re.search('(?m)^問 \\S+?\\.(物\\d+) @', 表文)
                m列物_ = re.search('移[轉動]\\(\\S+ -> 處\\d+, (物\\d+),', L)
                m問主_ = re.search('(?m)^問 (\\S+?)\\.物\\d+ @', 表文)
                if not m列物_ and m問主_ and (not any((b_ in ('過去事件的量·幾筆加總', '問事件的量（做了多少，不是現在有多少）') for _a, b_ in 走過))):
                    m列物_ = re.search('量\\(' + re.escape(m問主_.group(1)) + ', (物\\d+),', L) or re.search('移[轉動]\\((?:\\S+ -> ' + re.escape(m問主_.group(1)) + '|' + re.escape(m問主_.group(1)) + ' -> \\S+), (物\\d+),', L)
                if m問物_ and m列物_ and (m問物_.group(1) != m列物_.group(1)):
                    名表_ = dict(re.findall('(?m)^名 (\\S+) = (.+?) ;', 表文))
                    甲字_, 乙字_ = (set(名表_.get(m問物_.group(1), '?').split()), set(名表_.get(m列物_.group(1), '!').split()))
                    放地方_ = bool(re.search('移[轉動]\\(\\S+ -> 處\\d+, 物\\d+,', L))
                    if 甲字_ <= 乙字_ or 乙字_ <= 甲字_ or (放地方_ and 名表_.get(m問物_.group(1), '?').split()[-1] == 名表_.get(m列物_.group(1), '!').split()[-1]):
                        return (None, f'點名·同一種東西的事件沒算進去：第 {i} 行（{L[:40]}）\n' + 表文)
                問過去_ = any((b_ in ('過去事件的量·幾筆加總', '問事件的量（做了多少，不是現在有多少）') for _a, b_ in 走過))
                if 點名通報 == '全部' or (點名通報 == '過去事件' and 問過去_ and re.match('^t0 量\\(', L)):
                    通報記.append(f'有數字沒用到（可能是干擾）：第 {i} 行 {L[:60]}')
                    continue
                try:
                    import 點名圖
                    型_ = {i_: k_ for i_, _L, k_ in 點名圖.判(表文, 鏈行)}.get(i, '')
                except Exception:
                    型_ = ''
                return (None, f"點名{('·' + 型_ if 型_ else '')}：第 {i} 行的量沒進推導鏈（{L[:40]}）\n" + 表文)
        值 = R[0].get('值')
        if 後加[0]:
            try:
                值 = Fraction(str(值)) + 後加[0]
                值 = 值.numerator if 值.denominator == 1 else 值
            except Exception:
                pass
        if ('平分', '現在有的平均分成 K 份（那一格＝K × 每份）') in 走過:
            try:
                if Fraction(str(值)).denominator != 1 and ('問句', '平分·每份幾個') in 走過:
                    return (None, '平分不整除（有餘數的這版不寫）\n' + 表文)
            except Exception:
                pass
        if ('換算', '問句·最少要幾個容器（進位）') in 走過:
            try:
                f = Fraction(str(值))
                if f.denominator != 1:
                    _枝('換算', '最少要幾個 → 取整數（進位）')
                    if os.environ.get('造表線_取整字典', '1') != '0':
                        值_, 判_ = _取整字典(表文, f, '最少容器')
                        if 值_ is None:
                            return (None, f'取整未明（{判_}）\n' + 表文)
                        值 = 值_
                    else:
                        值 = -(-f.numerator // f.denominator)
            except Exception:
                pass
        if ('換算', '問句·反方向（有 B 問做得出幾個 A）') in 走過:
            try:
                f = Fraction(str(值))
                if f.denominator != 1:
                    _枝('換算', '做得出幾個 → 取整數（捨去）')
                    if os.environ.get('造表線_取整字典', '1') != '0':
                        值_, 判_ = _取整字典(表文, f, '最多滿容器')
                        if 值_ is None:
                            return (None, f'取整未明（{判_}）\n' + 表文)
                        值 = 值_
                    else:
                        值 = f.numerator // f.denominator
            except Exception:
                pass
        return (值, 表文)
    return (None, '模擬不答：' + str(R[0].get('拒因') if R else '')[:60] + '\n' + 表文)
if __name__ == '__main__':
    import sys
    for x in sys.argv[1:]:
        print(取格(x))
