# -*- coding: utf-8 -*-
import re
from 分層.底層 import 世界
from 分層.產出層 import 重複
from 分層.詞形 import 單數
from 英文讀解_七六順位 import _詞數
import 題文正規
_N = '(?:\\d+|' + '|'.join(_詞數) + ')'
_名 = '[a-z][a-z-]*'
_容 = f'{_名}(?: {_名}){{0,2}}?'
_量 = f'(?:how many) (?P<物>{_名})'
_均分 = re.compile(f'(?:an?|the) (?P<人>{_名}) (?:puts|places|divides|distributes) (?P<共>{_N}) (?P<物>{_名}) (?P<等>equally )?(?:into|among) (?P<組>{_N}) (?P<容>{_名})(?:,? (?P<同>with the same number in each(?: (?P<每容>{_名}))?|using the same number in all (?P<明數>{_N})))?')
_加選 = re.compile(f'(?:she|he|they) (?:then )?adds (?P<差>{_N}) (?P<物>{_名}) to each of (?P<組>{_N}) (?P<類>{_容}) (?P<容>{_名})')
_問選 = re.compile(f'{_量} are in the (?P<組>{_N}) (?P<類>{_容}) (?P<容>{_名}) altogether')
_問其中一 = re.compile(f'{_量} are in (?:any )?one of the (?P<類>{_容}) (?P<容>{_名})')
_問全盒 = re.compile(f'{_量} are in (?:all|the|all the) (?P<容>{_名}) altogether')
_逐總 = re.compile(f'(?P<組>{_N}) (?P<容>{_容}) each (?:have|hold|contain) (?P<每>{_N}) (?P<物>{_名})')
_逐持 = re.compile(f'(?P<組>{_N}) (?P<容>{_容}) (?:hold|contain) (?P<每>{_N}) (?P<物>{_名}) (?:each|apiece)')
_逐兩類 = re.compile(f'on each (?P<容>{_容}), (?P<每>{_N}) of the (?P<物>{_名}) are (?P<關>about|for) (?:the )?(?P<甲>{_名}) and the rest are (?P=關) (?:the )?(?P<乙>{_名})')
_問全類 = re.compile(f'how many (?P<類>{_名}) (?P<物>{_名}) are there across the (?P<組>{_N}) (?P<容>{_容})')
_問逐類 = re.compile(f'how many (?P<類>{_名}) (?P<物>{_名}) are there on each (?P<容>{_容})')
_整取 = re.compile(f'the (?P<組>{_N}) (?P<容>{_名})(?: marked for {_名})? are taken away unopened')
_問整取 = re.compile(f'{_量} are in the (?P<容>{_名}) that (?P<向>remain|are taken away)')
_取各 = re.compile(f'from each (?P<容>{_名}), (?P<差>{_N}) (?P<物>{_名}) (?:is|are) taken to the (?P<去>{_名})')
_取一 = re.compile(f'only one (?P<容>{_名}) is opened, and (?P<差>{_N}) (?P<物>{_名}) (?:is|are) taken from it to the (?P<去>{_名})')
_問尚餘 = re.compile(f'{_量} are still in the (?P<容>{_名}) altogether')
_人口 = re.compile(f'there are (?P<組>{_N}) (?P<容>{_容}), each with (?P<每>{_N}) (?P<物>{_名})')
_排除 = re.compile(f'every (?P<物>{_名}) except (?P<差>{_N})(?: (?P<例物>{_名}))? (?P<範>in each (?P<容>{_名})|in the entire {_名}) is issued (?P<配>an? {_名})')
_問成員 = re.compile(f'{_量} receive (?P<配>an? {_名})')
_實裝 = re.compile(f'(?:an?|the) {_名} prepares (?P<組>{_N}) (?P<容>{_名}) for {_容}, each of which is packed with exactly (?P<每>{_N}) (?P<物>{_名})')
_標記 = re.compile(f'(?P<甲數>{_N}) (?P<容>{_名}) are (?P<甲>{_名}) and (?P<乙數>{_N})(?: (?P=容))? are (?P<乙>{_名})')
_問實裝 = re.compile(f'{_量} are packed(?: in the (?P<類>{_名}) (?P<容>{_名}))? altogether')
_交組 = re.compile(f'then gives (?P<組>{_N}) (?P<容>{_名}) to (?P<人>the {_容})')
_問給組 = re.compile(f'{_量} are (?:in|on) the (?P<容>{_名}) given to (?P<人>the {_容})')
_問留組 = re.compile(f'{_量} are (?:in|on) the (?P<容>{_名}) that the (?P<人>{_名}) keeps')
_問開一 = re.compile(f'if one of those (?P<容>{_名}) is opened, {_量} will be inside it')
_問每組 = re.compile(f'{_量} (?:are (?:in|on)|does (?:she|he) (?:put|place) (?:in|on)) each (?P<容>{_名})')
_問隨一 = re.compile(f'{_量} would someone count in any one of the (?P<組>{_N}) (?P<容>{_名})')

def _數(s):
    return int(s) if s.isdecimal() else _詞數[s]

def _同容(a, b):
    左 = a.rsplit(' ', 1)
    右 = b.rsplit(' ', 1)
    return 單數(左[-1]) == 單數(右[-1]) and (len(左) == 1 or len(右) == 1 or 左[0] == 右[0])

def _同物(a, b):
    return 單數(a) == 單數(b)

def _合計(w, 物, *群們):
    if any((n < 0 or per < 0 or per.denominator != 1 for n, per in 群們)):
        return None
    量們 = [重複(w, per, n) for n, per in 群們]
    return (w.和(量們).值(), ' + '.join((f'{n} 組 × 每組 {per} {物}' for n, per in 群們)))

def _等分句(句):
    m = _均分.fullmatch(句)
    if not m or not (m['等'] or m['同']):
        return None
    總, n = map(_數, (m['共'], m['組']))
    if not n or 總 % n or (m['明數'] and _數(m['明數']) != n):
        return None
    if m['每容'] and (not _同物(m['容'], m['每容'])):
        return None
    return (m, 總, n)

def _加子群(事實, 問):
    if not (分 := _等分句(事實[0])) or not (變 := _加選.fullmatch(事實[1])):
        return None
    m, 總, n = 分
    if not _同物(m['物'], 變['物']) or not _同物(m['容'], 變['容']):
        return None
    k, 差 = map(_數, (變['組'], 變['差']))
    if not 1 <= k <= n:
        return None
    w = 世界()
    base = w.除(總, n).值()
    new = w.和((base, 差)).值()
    if (q := _問選.fullmatch(問)):
        if q['類'] != 變['類'] or _數(q['組']) != k:
            return None
        群們 = ((k, new),)
    elif (q := _問其中一.fullmatch(問)):
        if q['類'] != 變['類']:
            return None
        群們 = ((1, new),)
    elif (q := _問全盒.fullmatch(問)):
        群們 = ((k, new), (w.差(n, k).值(), base))
    else:
        return None
    if not _同物(q['物'], m['物']) or not _同物(q['容'], m['容']):
        return None
    答, 投影 = _合計(w, m['物'], *群們)
    return (答, [f"{總} {m['物']} 均分到 {n} 個 {m['容']}，每組 {base}", f"只有 {k} 個 {變['類']} {m['容']} 每組加 {差}，更新為 {new}", 投影])

def _問均分(句, 問):
    fact, _, 事件 = 句.partition(', then ')
    if not (分 := _等分句(fact)):
        return None
    m, 總, n = 分
    w = 世界()
    k = 1
    if 事件:
        if not (交 := _交組.fullmatch('then ' + 事件)) or not _同物(m['容'], 交['容']):
            return None
        已交 = _數(交['組'])
        if not 1 <= 已交 <= n:
            return None
        if (q := _問給組.fullmatch(問)):
            if q['人'] != 交['人'] or 已交 != 1:
                return None
            k = 已交
        elif (q := _問留組.fullmatch(問)):
            if q['人'] != m['人']:
                return None
            k = w.差(n, 已交).值()
        else:
            return None
    else:
        q = _問開一.fullmatch(問) or _問每組.fullmatch(問)
        if not q:
            q = _問隨一.fullmatch(問)
            if not q or _數(q['組']) != n:
                return None
    if not _同物(m['物'], q['物']) or not _同物(m['容'], q['容']):
        return None
    per = w.除(總, n).值()
    答, 投影 = _合計(w, m['物'], (k, per))
    return (答, [f"{總} {m['物']} 均分到 {n} 個 {m['容']}，每組 {per}", 投影])

def _各組互補(事實, 問):
    if not (m := _逐總.fullmatch(事實[0])) or not (分 := _逐兩類.fullmatch(事實[1])):
        return None
    q大, q每 = (_問全類.fullmatch(問), _問逐類.fullmatch(問))
    q = q大 or q每
    if not q or not _同容(m['容'], 分['容']) or (not _同容(分['容'], q['容'])) or (not _同容(m['容'], q['容'])):
        return None
    if not _同物(m['物'], 分['物']) or not _同物(m['物'], q['物']) or 分['甲'] == 分['乙']:
        return None
    if q['類'] not in (分['甲'], 分['乙']):
        return None
    n, base, a = map(_數, (m['組'], m['每'], 分['每']))
    if n < 1 or a > base or (q大 and _數(q['組']) != n):
        return None
    w = 世界()
    per = a if q['類'] == 分['甲'] else w.差(base, a).值()
    答, 投影 = _合計(w, m['物'], (n if q大 else 1, per))
    return (答, [f"各 {m['容']} 有 {base} {m['物']}，各組 {分['甲']} {a}，其餘屬 {分['乙']}", 投影])

def _拿出(事實, 問):
    if not (m := _逐持.fullmatch(事實[0])):
        return None
    n, per = map(_數, (m['組'], m['每']))
    if n < 1:
        return None
    w = 世界()
    if (整 := _整取.fullmatch(事實[1])) and (q := _問整取.fullmatch(問)):
        k = _數(整['組'])
        if k > n or not _同容(m['容'], 整['容']) or (not _同容(m['容'], q['容'])) or (not _同物(m['物'], q['物'])):
            return None
        選 = k if q['向'] == 'are taken away' else w.差(n, k).值()
        答, 投影 = _合計(w, m['物'], (選, per))
        return (答, [f"原有 {n} 組各 {per} {m['物']}，{k} 組整組搬走，組內數量照原值", 投影])
    每取, 一取 = (_取各.fullmatch(事實[1]), _取一.fullmatch(事實[1]))
    取 = 每取 or 一取
    if not 取 or not (q := _問尚餘.fullmatch(問)):
        return None
    if not _同容(m['容'], 取['容']) or not _同容(m['容'], q['容']) or _同容(m['容'], 取['去']):
        return None
    if not _同物(m['物'], 取['物']) or not _同物(m['物'], q['物']) or _數(取['差']) > per:
        return None
    k = n if 每取 else 1
    差 = _數(取['差'])
    答, 投影 = _合計(w, m['物'], (k, w.差(per, 差).值()), (w.差(n, k).值(), per))
    return (答, [f"{k} 組各取走 {差} {m['物']}，其他組的每組量照原值 {per}", 投影])

def _例外(事實, 問):
    if not (m := _人口.fullmatch(事實[0])) or not (除 := _排除.fullmatch(事實[1])) or (not (q := _問成員.fullmatch(問))):
        return None
    if not _同物(m['物'], 除['物']) or not _同物(m['物'], q['物']) or 除['配'] != q['配']:
        return None
    if 除['例物'] and (not _同物(m['物'], 除['例物'])):
        return None
    n, per, k = map(_數, (m['組'], m['每'], 除['差']))
    w = 世界()
    人數 = 重複(w, per, n).值()
    if 除['容']:
        if not _同容(m['容'], 除['容']) or k > per:
            return None
        去 = 重複(w, k, n).值()
        說 = f'每組排除 {k}，{n} 組共排除 {去}'
    else:
        去 = k
        說 = f'整個群組排除 {去}'
    if n < 1 or 去 > 人數:
        return None
    return (w.差(人數, 去).值(), [f"{n} 組 × 每組 {per} {m['物']}，共 {人數}", 說])

def _選盒(事實, 問):
    if not (m := _實裝.fullmatch(事實[0])) or not (群 := _標記.fullmatch(事實[1])) or (not (q := _問實裝.fullmatch(問))):
        return None
    n, per, a, b = map(_數, (m['組'], m['每'], 群['甲數'], 群['乙數']))
    if n < 1 or max(a, b) > n or 群['甲'] == 群['乙'] or (not _同物(m['容'], 群['容'])) or (not _同物(m['物'], q['物'])):
        return None
    if q['類']:
        指名 = {群['甲']: a, 群['乙']: b}
        if not _同物(m['容'], q['容']) or q['類'] not in 指名:
            return None
        n = 指名[q['類']]
    答, 投影 = _合計(世界(), m['物'], (n, per))
    return (答, [f"依題文實裝，每組正好 {per} {m['物']}，問句選定 {n} 組", 投影])

def 解(q):
    if not re.search('\\b(?:each|apiece|equally|same number)\\b', q, re.I):
        return None
    句們 = tuple((s.strip().rstrip('.?').lower() for s in 題文正規.切句(q, '舊')))
    if len(句們) == 2:
        return _問均分(*句們)
    if len(句們) != 3:
        return None
    *事實, 問 = 句們
    for 讀 in (_加子群, _各組互補, _拿出, _例外, _選盒):
        if (結 := 讀(事實, 問)):
            return 結
    return None
