# -*- coding: utf-8 -*-
import 還原 as _H
_代 = {'i', 'you', 'we', 'they', 'he', 'she', 'it', 'who'}
_限 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'some', 'all', 'each', 'every', 'this', 'that', 'these', 'those', 'another', 'both', 'no', 'any', 'more', 'half', 'twice', 'enough', 'several', 'many'}
_介後 = {'with', 'at', 'for', 'to', 'from', 'in', 'on', 'into', 'out', 'up', 'away', 'off', 'back', 'over', 'down', 'around', 'through', 'by'}
_斷 = {'.', '?', '!', ';', ','}
_連 = {'and', 'but', 'then', 'so', 'while', 'when', 'if', 'because', 'after', 'before', 'which', 'that', 'who'}
_動多快 = {}
from 查詢帳 import 記帳 as _記帳

@_記帳('詞性補判._動多')
def _動多(lem):
    if lem not in _動多快:
        try:
            from nltk.corpus import wordnet as wn
            v = sum((l.count() for s in wn.synsets(lem, 'v') for l in s.lemmas() if l.name().lower() == lem))
            n = sum((l.count() for s in wn.synsets(lem, 'n') for l in s.lemmas() if l.name().lower() == lem))
            _動多快[lem] = v > n
        except Exception:
            _動多快[lem] = False
    return _動多快[lem]

def _動讀(w):
    for p, l, f, _why in _H._候選(w.lower()):
        if p == 'v' and f in ('現在三單', '原形', '過去', '過去或原形', '過去或過去分詞'):
            return (l, '過去' if f == '過去或過去分詞' else f)
    return None
_形快 = {}

@_記帳('詞性補判._形多')
def _形多(w):
    if w not in _形快:
        try:
            from nltk.corpus import wordnet as wn
            a = sum((l.count() for p in ('a', 's') for s in wn.synsets(w, p) for l in s.lemmas() if l.name().lower() == w))
            n = sum((l.count() for s in wn.synsets(w, 'n') for l in s.lemmas() if l.name().lower() == w))
            _形快[w] = bool(wn.synsets(w, 'a') or wn.synsets(w, 's')) and a >= n and (a > 0)
        except Exception:
            _形快[w] = False
    return _形快[w]

def 補形(recs):
    n = len(recs)
    for k, r in enumerate(recs):
        if r['詞性'] != 'n' or r['原字'][:1].isupper():
            continue
        低 = r['原字'].lower()
        後 = recs[k + 1] if k + 1 < n else None
        前 = recs[k - 1] if k else None
        if not _形多(低):
            continue
        if 後 is not None and 後['詞性'] == 'n' and (not 後['原字'][:1].isupper()):
            r.update(詞性='形', 形=None, 補判='名詞前的修飾語')
        elif 前 is not None and 前['詞性'] == '助' and (前['原形'] == 'be') and (後 is None or 後['詞性'] in ('符號', '其他')):
            r.update(詞性='形', 形=None, 補判='be 後面的謂語')
    return recs

def 補判(recs):
    recs = _補動(recs)
    return 補形(recs)

def _補動(recs):
    n = len(recs)
    起 = 0
    for k, r in enumerate(recs):
        w = r['原字']
        低 = w.lower()
        if w in _斷 or 低 in _連:
            起 = k + 1
            continue
        前 = recs[k - 1] if k else None
        後 = recs[k + 1] if k + 1 < n else None
        句首 = k == 0 or recs[k - 1]['原字'] in ('.', '?', '!')
        if r['詞性'] == 'v' and w[:1].isupper() and (not 句首) and (not w.isupper()):
            r.update(詞性='n', 原形=低, 形=None, 補判='句中大寫當名字')
            continue
        if r['詞性'] != 'n' or 前 is None or 後 is None:
            continue
        動 = _動讀(低)
        進 = None
        if not 動 and 低.endswith('ing'):
            進 = next(((l, '進行') for p, l, f, _y in _H._候選(低) if p == 'v' and f == '進行'), None)
        if not 動 and (not 進):
            continue
        後低 = 後['原字'].lower()
        後是量 = 後['詞性'] == '數' or 後['原字'][:1] == '$' or (後低 in _限 and 後低 not in ('each', 'all', 'both', 'more', 'half', 'twice', 'enough')) or (後低 in ('him', 'her', 'them', 'it', 'another'))
        後是介 = 後低 in _介後 or 後低 in ('now', 'altogether', 'together', 'aside')
        if 進:
            if 後是量 and (前['詞性'] in ('n', '其他') or 前['原字'] == ','):
                r.update(詞性='v', 原形=進[0], 形='進行', 補判='-ing＋數量')
            continue
        段 = recs[起:k]
        if any((x['詞性'] == 'v' for x in 段)):
            continue
        助們 = [x for x in 段 if x['詞性'] == '助']
        只情態 = bool(助們) and all((x['原形'] in ('do', 'will', 'can', 'could', 'would', 'should', 'must', 'may', 'might') for x in 助們))
        if 助們 and (not 只情態):
            continue
        j = k - 1
        while j > 起 and (recs[j]['原字'].lower() in ('later', 'then', 'also', 'now', 'still', 'just', 'only', 'each', 'all', 'both') or recs[j]['原字'].lower().endswith('ly')):
            j -= 1
        主 = recs[j] if j >= 0 else None
        逗後 = 前['原字'] == ','
        if 主 is None:
            continue
        主低 = 主['原字'].lower()
        主可 = 主['詞性'] == 'n' or 主低 in _代 or 主['原字'][:1].isupper() or 逗後
        if not 主可 or (主低 in _限 and (not 逗後)) or 主['詞性'] == '數':
            continue
        if not (後是量 or 後是介):
            continue
        頭 = 主
        for i in range(j - 1, max(起, j - 4) - 1, -1):
            if recs[i]['原字'].lower() == 'of' and i - 1 >= 0:
                頭 = recs[i - 1]
                break
        頭低 = 頭['原字'].lower()
        複主 = 頭['詞性'] == 'n' and 頭低 != 頭['原形'] or 頭低 in ('i', 'you', 'we', 'they') or any((p == 'n' and f == '複' for p, _l, f, _y in _H._候選(頭低)))
        if not 逗後 and (not 只情態):
            if 動[1] == '現在三單' and 複主:
                continue
            if 動[1] in ('原形', '過去或原形') and (not 複主) and (低 == 動[0]) and (低 not in _H.表()['_同過']):
                continue
        if 只情態 and 低 != 動[0]:
            continue
        if 後是介 and (not 後是量) and (not 只情態) and (not _動多(動[0])):
            continue
        r.update(詞性='v', 原形=動[0], 形='原形' if 只情態 else 動[1], 補判='主詞＋動詞＋受詞（子句裡還沒有動詞）')
    return recs
