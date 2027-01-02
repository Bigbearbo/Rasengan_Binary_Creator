# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
from 基本 import 多義的
from 基本.查 import 動作是, 字式, 用處的字
from 補省略 import 段
from 讀者寫行 import 字表
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_同時, _還沒, _原因 = ({*_表[k]} for k in ('接一整件事', '比較晚發生', '說原因'))
_後來 = {*_表['說的是後來']} | 用處的字('現在', '往後', '收場時還在的')
_比 = 用處的字('在跟別的比')
_限定 = {'a', 'an', 'the', 'his', 'her', 'their', 'its', 'my', 'our', 'another'}
_有動 = {'VBZ', 'VBD', 'VBP'}
_代主 = 用處的字('做事的代名詞')
_所有 = {'his', 'her', 'its', 'their'}

def _數(t) -> bool:
    return t.like_num or t.text in ('$',)

def _文(文, a: int, b: int) -> list:
    while a < b and 文[a].text in (',', ';'):
        a += 1
    while b > a and 文[b - 1].text in (',', ';', '.'):
        b -= 1
    return [(文.text[文[a].idx:文[b - 1].idx + len(文[b - 1].text)], 文[a].idx)] if a < b else []

def _句(*塊們) -> 段:
    出 = []
    for 塊 in 塊們:
        for 字, 位 in 塊:
            出 += [(' ', None)] * bool(出 and (not 字.startswith("'"))) + [(字, 位)]
    字, 位 = 出[0]
    return 段([(字[0].upper() + 字[1:], 位), *出[1:], ('.', None)])

def _名起(h) -> int:
    return min([c.i for c in h.lefts if c.dep_ in ('det', 'poss', 'nummod', 'amod', 'compound', 'quantmod', 'nmod')] + [x.i for c in h.lefts if c.dep_ in ('poss', 'nummod', 'amod') for x in c.subtree] + [h.i])

def _那個(h) -> list:
    起, 文 = (_名起(h), h.doc)
    if h.tag_ in ('NNP', 'PRP') and 文[起].text.lower() not in _限定:
        return _文(文, 起, h.i + 1)
    while 起 < h.i and (_數(文[起]) or 文[起].text.lower() in ('a', 'an', 'the', 'another')):
        起 += 1
    return ([] if 文[起].text.lower() in _限定 else [('the', None)]) + _文(文, 起, h.i + 1)

def _尾(v) -> int:
    文, 尾 = (v.doc, max((x.i for x in v.subtree)) + 1)
    for t in v.subtree:
        if t.i > v.i and t.tag_ in _有動 and (t.dep_ in ('ccomp', 'parataxis', 'dep')) and (not any((c.dep_ == 'mark' for c in t.children))):
            return t.i
    return 尾 - (文[尾 - 1].text == '.')

def _關係(文) -> list:
    for v in 文:
        if v.dep_ != 'relcl' or sum((t.dep_ == 'relcl' for t in 文)) > 1 or any((c.dep_ == 'conj' and any((g.dep_ == 'relcl' for g in c.children)) for c in v.subtree)):
            continue
        起, 尾, h = (min((x.i for x in v.subtree)), _尾(v), v.head)
        if (v.lemma_ in _表['說它自己的'] or any((t.text == '$' or (t.like_num and '錢' in 多義的.候選(文[t.i + 1].lower_)) for t in 文[起:尾] if t.i + 1 < len(文)))) and 文[h.i + 1].text != ',':
            continue
        關 = 文[起]
        if not any((_數(t) for t in 文[起:尾])) or {t.lower_ for t in 文[起:尾]} & _比 or h.pos_ not in ('NOUN', 'PROPN') or (h.i >= 起) or any((文[k].text != ',' for k in range(h.i + 1, 起))):
            continue
        主動 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
        if v.lemma_ in _表['本來就有的'] and (主動 is not None and {主動.tag_, v.tag_} & {'VBD'} and {主動.tag_, v.tag_} & {'VBZ', 'VBP'} or {t.lower_ for t in 文[起:尾]} & _後來):
            continue
        if 關.lower_ in ('which', 'who', 'that') and 關.dep_ in ('nsubj', 'nsubjpass'):
            後 = _文(文, 起 + 1, 尾)
        elif 關.lower_ == 'whose':
            後 = [("'s", None), *_文(文, 起 + 1, 尾)]
        else:
            continue
        名起, 有數 = (_名起(h), any((_數(t) for t in 文[_名起(h):h.i])))
        餘 = [t for t in 文[尾:] if t.text not in (',', '.')]
        if 有數 or 名起 == 0 or v.lemma_ in _表['本來就有的']:
            先 = _句(_文(文, 名起, h.i + 1), 後)
            if not 餘 and 名起 == 0:
                return []
            return [先, _句(_文(文, 0, 名起), _那個(h), _文(文, 尾, len(文)))]
        主 = [_文(文, 0, h.i + 1), _文(文, 尾, len(文))]
        return [_句(*主), _句(_那個(h), 後)] if 餘 or any((t.tag_ in _有動 for t in 文[:名起])) else [_句(_文(文, 名起, h.i + 1), 後)]
    return []

def _主語(v):
    return next((c for c in v.children if c.dep_ in ('nsubj', 'nsubjpass', 'expl')), None)

def _連接(文) -> list:
    頭 = 文[0].lower_ in _同時 or 文[:3].text.lower() == 'by the time' or 文[:2].text.lower() == 'even though'
    if 頭:
        起 = 3 if 文[0].lower_ == 'by' else 2 if 文[0].lower_ == 'even' else 1
        for k in range(起 + 2, len(文) - 2):
            if 文[k].text == ',' and (主 := next((t for t in 文[k + 1:] if t.tag_ in _有動 or t.tag_ == 'MD'), None)) is not None and any((t.tag_ in _有動 for t in 文[起:k])) and any((t.pos_ in ('NOUN', 'PROPN', 'PRON') for t in 文[k + 1:主.i])):
                break
        else:
            return []
        甲, 乙, 晚 = ((起, k), (k + 1, len(文)), 文[0].lower_ in _還沒)
    else:
        for t in 文[2:-2]:
            長 = 2 if t.lower_ == 'even' and 文[t.i + 1].lower_ == 'though' or (t.lower_ == 'so' and 文[t.i + 1].lower_ == 'that') else 1
            if (t.lower_ in _同時 | {'so'} or 長 == 2) and t.head.tag_ in _有動 | {'VB', 'VBN', 'VBG'} and (t.head.i > t.i) and ((s := _主語(t.head)) is not None) and (s.i > t.i) and any((x.tag_ in _有動 for x in 文[:t.i])) and any((x.tag_ in _有動 | {'MD'} for x in 文[s.i:])):
                甲, 乙, 晚 = ((0, t.i), (t.i + 長, len(文)), False)
                break
        else:
            return []
    if not any((_數(t) for t in 文[甲[0]:甲[1]])) and (not any((_數(t) for t in 文[乙[0]:乙[1]]))):
        return []
    從 = 甲 if 頭 else 乙
    if not any((_數(t) for t in 文[從[0]:從[1]])) and (文[0].lower_ if 頭 else 文[乙[0] - 1].lower_) in _原因:
        return []
    if any((t.dep_ in ('acomp', 'attr') and _數(t) or (t.text.isdigit() and t.head.lemma_ == 'be') for 段 in (甲, 乙) for t in 文[段[0]:段[1]])):
        return []
    if any((re.search('\\b(?:\\d+|[a-z-]+) years? old\\b', 文[段[0]:段[1]].text) and (not any((_數(t) for t in 文[另[0]:另[1]]))) for 段, 另 in ((甲, 乙), (乙, 甲)))):
        return []
    塊 = [_文(文, *甲), _文(文, *乙)]
    if 晚:
        主 = next((t for t in 文[甲[0]:甲[1]] if t.dep_ in ('nsubj', 'nsubjpass')), None)
        代 = 文[乙[0]] if 文[乙[0]].text != ',' else 文[乙[0] + 1]
        if 主 is not None and 代.lower_ in _代主 | _所有:
            塊[1] = [*_文(文, _名起(主), 主.i + 1), *([("'s", None)] if 代.lower_ in _所有 and 代.dep_ == 'poss' else []), *_文(文, 代.i + 1, 乙[1])]
        塊.reverse()
    return [_句(塊[0]), _句(塊[1])]

def 是加到多少(句: str) -> bool:
    字 = re.findall('[a-z]+', 句.rpartition(',')[2].lower())
    return bool(字) and 字[0] in _表['加到多少'] and bool({*字} & 用處的字('全部', '合起來'))

def _邊做(文) -> list:
    import 詞形
    for v in 文:
        if v.tag_ == 'VBG' and v.i and (文[v.i - 1].text == ',') and any((_數(t) for t in 文[v.i:])) and (v.dep_ in ('advcl', 'acl', 'conj', 'relcl')):
            主 = next((t for t in 文[:v.i] if t.dep_ in ('nsubj', 'nsubjpass') and t.head.tag_ in _有動), None)
            if 主 is None or any((t.text == ',' for t in 文[v.i:])):
                return []
            if v.lower_ in _表['說的是結果'] or 是加到多少(文.text):
                return []
            原 = (詞形.查動詞(v.lower_) or {}).get('原形')
            if 原 in _表['留下幾個'] or 是加到多少(文.text):
                return []
            變 = 詞形.動詞變化(原) if 原 else {}
            形 = 變.get('過') if 主.head.tag_ == 'VBD' else 變.get('三') if 主.head.tag_ == 'VBZ' else 原
            if not 形:
                return []
            return [_句(_文(文, 0, v.i)), _句(_那個(主) if 主.pos_ != 'PRON' else _文(文, 主.i, 主.i + 1), [(形, v.idx)], _文(文, v.i + 1, len(文)))]
    return []

def 分(句: str) -> list:
    if 句.rstrip().endswith('?') or '"' in 句 or re.search('(?i)\\bas (?:long|soon|many|much|far|often)(?: [a-z-]+){0,3} as\\b|\\bif\\b|\\bunless\\b', 句) or (not re.search('(?i)\\b(?:which|who|that|whose|when|while|as|because|since|although|though|until|whereas|so|by the time|[a-z]+ing)\\b', 句)):
        return []
    from 基本.剖 import 剖
    文 = 剖(句)
    return next((們 for 式 in (_關係, _連接, _邊做) if (們 := 式(文))), [])

def 切(句: str) -> list:
    return [(x, []) for x in 分(句)]

def 編號的兩個(句: str) -> list:
    m = re.fullmatch('(?P<甲>(?:The )?(?P<種>[A-Z]?[a-z]+) (?:[A-Z]|\\d{1,2}) [a-z]+ [^,.]*\\d[^,.]*?),? (?:and|while|but) (?P<乙>(?:the )?(?P<種二>[A-Za-z][a-z]+) (?:[A-Z]|\\d{1,2}) (?P<動>[a-z]+) (?:only |for )?\\d[\\d,]* [a-z][^,]*)\\.', 句)
    if m and re.search('\\d [a-z]+ of [a-z]+', m['甲']) and (not re.search('\\d [a-z]+ of [a-z]+', m['乙'])):
        return []
    if not m or m['種'].lower() != m['種二'].lower() or m['種'].lower() in ('day', 'week'):
        return []
    import 詞形
    if not 詞形.動詞原形(m['動']):
        return []
    import 拆兩句
    return 拆兩句.寫(句, [m.span('甲')], [m.span('乙')])

def 在那裡(句: str) -> list:
    import 文法還原
    import 詞形
    if 句.rstrip().endswith('?') or ' and ' not in 句:
        return []
    from 基本.剖 import 剖
    文 = 剖(句)
    數們 = [t.i for t in 文 if t.like_num]
    if len(數們) < 2 or 數們[0] != 0:
        return []
    for t in 文[數們[-1] + 2:len(文) - 2]:
        原, 後 = (詞形.動詞原形(t.lower_), 文[t.i + 1])
        佔 = 文法還原.佔著哪裡(原) if 後.lower_ in _限定 else ''
        if not (佔 or (文法還原.待在那裡(原, 後.lower_) and 文[t.i + 2].lower_ in _限定)):
            continue
        頭 = 文[:t.i].text
        段們 = re.split(',? and |, ', 頭)
        if len(段們) != len(數們) or not all((re.fullmatch('[\\w,.]+(?: [a-z-]+){1,3}', x) for x in 段們)):
            return []
        過 = t.lower_ != 原 and (not t.lower_.endswith('s'))
        return [(段([('There ' + ('were ' if 過 else 'are '), None), (頭[0].lower() + 頭[1:], 0), (' ', None), *([(佔 + ' ', None)] if 佔 else []), *_文(文, t.i + 1, len(文)), ('.', None)]), [])]
    return []

def 騎了多遠(句: str) -> list:
    import 單位換算
    if ' for ' not in 句 or 句.rstrip().endswith('?'):
        return []
    from 基本.剖 import 剖
    文 = 剖(句)
    for t in 文[2:-2]:
        if t.lower_ != 'for' or not 文[t.i + 1].like_num:
            continue
        動 = next((v for v in reversed(文[:t.i]) if v.tag_ in _有動), None)
        單 = 文[t.i + 2]
        長 = (u := 單位換算.單位(單.lower_)) and u.dim[:1] in '長距' or 單.lower_ in _表['一段路']
        if 動 is not None and 長 and (動.lemma_ in _表['騎著走的']) and (文[動.i + 1].lower_ in _限定) and (not any((_數(x) for x in 文[動.i + 1:t.i]))) and (t.i - 動.i <= 4):
            return [(_句(_文(文, 0, 動.i + 1), _文(文, t.i + 1, len(文))), [])]
    return []

def 還剩著(句: str) -> list:
    字 = 句.strip().rstrip('.').split(' ')
    if 句.rstrip().endswith('?') or 'with' not in 字 or 字[-1] not in 用處的字('收場時還在的'):
        return []
    k, 動 = (字.index('with'), next((i for i, w in enumerate(字) if w in _表['收尾']), 0))
    物 = [w for w in 字[k + 2:-1] if w not in _後來]
    if not 0 < 動 < k or k + 1 >= len(字) or (not 字[k + 1].isdigit()) or (not 1 <= len(物) <= 2):
        return []
    位 = lambda i: len(' '.join(字[:i])) + (i > 0)
    return [(段([(' '.join(字[:動]), 0), (' ', None), ('had' if 字[動].endswith('ed') else 'has', 位(動)), (' ', None), (' '.join([字[k + 1], *物]), 位(k + 1)), (' ', None), ('left', 位(len(字) - 1)), ('.', None)]), [])]
_一單位 = f"in (?:an|one|1|a|the same) (?P<單>{字式('一段時間')})\\b"

def 照這樣快(題: str) -> str:
    import 數詞
    m = re.search(_一單位, 題)
    if not m:
        return 題
    單, 後 = (m['單'], 題[m.end():].split())
    久 = [i for i, w in enumerate(後) if w.strip(',.?') == 單 + 's' and i > 1 and (後[i - 2] == 'for') and (後[i - 1].isdigit() or 後[i - 1] in 數詞.一到(10))]
    if not 久 or {w.strip(',.?').lower() for w in 後} & (用處的字('又一份') | _後來):
        return 題
    題 = re.sub(f'in (?:an|one|1|a|the same) {單}\\b', f'per {單}', 題)
    句 = re.search(f"\\bIf ([^,.?]*?)(?: (?:at|keep up|keeps up) [a-z ]*(?:{'|'.join(_表['快慢'])}))? (for [a-z0-9]+ {單}s), h(ow [^.?]*\\?)$", 題)
    return f'{題[:句.start()]}{句[1][0].upper()}{句[1][1:]} {句[2]}. H{句[3]}' if 句 else 題

def 一共變成(句: str) -> list:
    字 = 句.strip().rstrip('.').split(' ')
    k = next((i for i, w in enumerate(字) if w in ('which', 'that', 'this') and i and 字[i - 1].endswith(',') and 字[i + 1:i + 2] and (字[i + 1] in _表['做完一共'])), 0)
    if not k or len(字) < k + 3 or (not 字[k + 2].isdigit()) or (len(字) > k + 4) or any((w.isdigit() for w in 字[:k])):
        return []
    位 = lambda i: len(' '.join(字[:i])) + (i > 0)
    return [(段([(' '.join(字[:k])[:-1], 0), ('.', None)]), []), (段([('Now there are ', None), (' '.join(字[k + 2:]), 位(k + 2)), ('.', None)]), [])]

def 有人(句: str) -> list:
    字 = 句.strip().rstrip('.').split(' ')
    if 字[0].lower() not in _表['不說是誰'] or len(字) < 4 or 句.rstrip().endswith('?'):
        return []
    數 = [i for i, w in enumerate(字) if w.isdigit() or w in 用處的字('沒說幾個')]
    if len(數) != 1 or 數[0] not in (2, 3) or (數[0] == 3 and 字[2] not in _表['往上加'] + _表['往下拿']):
        return []
    起, 小 = (數[0], {w for w in 字[2:] if w in _表['往上加'] + _表['往下拿']})
    後 = [w for w in 字[起 + 1:] if w not in 小]
    加 = 小 & {*_表['往上加']} or 'more' in 後
    if bool(加) == bool(小 & {*_表['往下拿']}) or len(後) > 3:
        return []
    位 = lambda i: len(' '.join(字[:i])) + (i > 0)
    return [(段([(' '.join([字[起], *後]), 位(起)), (' were added.' if 加 else ' left.', None)]), [])]

def 一群待在(句: str) -> list:
    import 文法還原
    import 詞形
    字 = 句.strip().rstrip('.').split(' ')
    if len(字) < 7 or 字[0] not in ('A', 'An', 'The') or 字[2] != 'of' or (not 字[3].isdigit()) or 句.rstrip().endswith('?'):
        return []
    v = next((i for i in range(5, min(len(字) - 2, 7)) if 文法還原.待在那裡(詞形.動詞原形(字[i]), 字[i + 1])), 0)
    if not v or 字[v + 2] not in _限定 or any((w.isdigit() for w in 字[4:])):
        return []
    位 = lambda i: len(' '.join(字[:i])) + (i > 0)
    過 = 字[v] != 詞形.動詞原形(字[v]) and (not 字[v].endswith('s'))
    return [(段([('There ' + ('were ' if 過 else 'are '), None), (' '.join(字[3:v]), 位(3)), (' ', None), (' '.join(字[v + 1:]), 位(v + 1)), ('.', None)]), [])]

def 兩種各寫(句: str, 題: str) -> list:
    import 詞形
    from 份與整體 import 互斥
    字, 位 = _切字(句)
    光 = [w.strip(',.') for w in 字]
    for k in (k for k, w in enumerate(光) if _是幾個(w) and 'and' in 光[k + 2:k + 8]):
        和 = 光.index('and', k + 2)
        樣, 名, 物 = ([*光[k + 1:和], *光[和 + 1:和 + 2]], 和 + 2, ''.join(光[和 + 2:和 + 3]))
        if 句.rstrip().endswith('?') or not 物.isalpha() or (詞形.幹(物) or 物) == 物 or any((not w.endswith(',') for w in 字[k + 1:和 - 1])) or (not all((互斥(a, b) for i, a in enumerate(樣) for b in 樣[i + 1:]))):
            continue
        if not {*樣} & {*re.findall('[a-z]+', 題.replace(句, ' ', 1).lower())}:
            return [(段([(句[:位(k + 1)], 0), (句[位(名):], 位(名))]), [])]
        if len(樣) == 2 and {*樣} != {'black', 'white'} and {*re.findall('[a-z]+', 題.lower())} & (用處的字('在跟別的比') | 用處的字('比多少') | ({'and'} if not re.match('(?:There (?:are|were)|(?:[^ ]+ ){1,2}(?:has|have|had)) ', 句) else set())) and (not 用處的字('每一個') & {*map(str.lower, 光)}):
            尾 = 位(和) - 1
            return [(段([(句[:尾], 0), (' ' + 物, None), (句[尾:], 尾)]), [])]
    return []

def 又來一些(句: str) -> list:
    import 字義
    字 = 句.strip().rstrip('.').split(' ')
    if not 3 <= len(字) <= 5 or 字[0].lower() not in 用處的字('沒說幾個') or 字[1] not in 用處的字('另外的') | {'more'} or 句.rstrip().endswith('?') or (字義.進出方向(字[-1], '') != '得'):
        return []
    物 = [w for w in 字[2:-1]]
    位 = lambda i: len(' '.join(字[:i])) + (i > 0)
    return [(段([('Some', 0), (' more', None), *([(' ', None), (' '.join(物), 位(2))] if 物 else []), (' were added.', None)]), [])]

def 裝滿的(句: str) -> list:
    m = re.search('\\b(\\d+) ([a-z]+)\\b.* (?:out of|from) (an?) (\\d+)-([a-z]+) ([a-z]+)\\.$', 句.strip())
    if not m or m[2].rstrip('s') != m[5].rstrip('s'):
        return []
    本 = 段([('There were ', None), (m[4], m.start(4)), (' ', None), (m[2], m.start(2)), (' in the ', None), (m[6], m.start(6)), ('.', None)])
    return [(本, []), (段([(句[:m.start(3)], 0), ('the ', None), (m[6], m.start(6)), ('.', None)]), [])]

def 但是(句: str) -> list:
    左, 接, 右 = 句.strip().partition(', yet ' if ', yet ' in 句 else ', but ')
    字 = 右.split(' ')
    if not 接 or 句.rstrip().endswith('?') or (not 字[0].isdigit()) or (len(字) < 3) or (not re.search('\\d|[a-z]+(?:teen|ty)\\b|-', 左)) or (not any((w in ('were', 'was', 'are', 'have', 'had') for w in 字[1:4]))):
        return []
    return [(段([(左, 0), ('.', None)]), []), (段([(右, 句.index(接) + len(接))]), [])]

def 沒學過的動詞(句: str) -> list:
    if 句.rstrip().endswith('?') or not re.search('\\d', 句) or (not re.search(f"\\b(?:{'|'.join(_表['往上加'] + _表['往下拿'] + _表['到那裡'])}|{字式('經過')})\\b", 句)):
        return []
    import 單位換算
    from 接基本行 import 誰是誰
    import 螺旋語 as 語
    行們 = 誰是誰(句)
    import 詞形
    不明 = {d['號'] for d in 語.取欄(行們, '類') if d['類'] == '不明'}
    不明 |= {d['號'] for d in 語.取欄(行們, '動') if (詞形.查動詞(d['原字']) or {}).get('來源') in _表['沒教過的來源']}
    動們 = [d for d in 語.取欄(行們, '動') if d['號'] in 不明]
    if len(動們) != 1 or len(語.取欄(行們, '動')) != 1 or (not 動們[0]['位']) or (not 動們[0]['原字'].endswith('ed')):
        return []
    起 = int(動們[0]['位'])
    迄 = 起 + len(動們[0]['原字'])
    前, 後 = (句[:起].split(), 句[迄:].strip().rstrip('.').split())
    後 = [w for w, 下 in zip(後, [*後[1:], '']) if not (w in 用處的字('經過') and 下[:1].isdigit() and (':' in 下))]
    小 = next((w for i, w in enumerate(後) if w in _表['往下拿'] + _表['到那裡'] or w in 用處的字('經過') or (w in _表['往上加'] and 後[i + 1:i + 2] == [])), '')
    if not 小:
        return []
    from 概念.時刻和編號 import 字們
    if 後[0] == 小 and 小 in 字們('只說做完的小字') and any((r['號'] == 動們[0]['號'] and r['角色'] == '主' and (d['號'] == r['誰']) and (d['型別'] not in ('人', '一群人', '動物')) for r in 語.取欄(行們, '角') for d in 語.取欄(行們, '詞'))):
        return []
    進 = 小 in _表['往上加'] + _表['到那裡'] or ('back' in 後 and 小 not in _表['往下拿'])
    if 前 and 前[-1] in ('were', 'was'):
        換 = _表['最普通的']['被放' if 進 else '被拿']
    elif any((w.isdigit() for w in 後[:2])):
        換 = _表['最普通的']['放' if 進 else '拿']
        if 小 == 'off' and any(((u := 單位換算.單位(w)) and u.dim[:1] in '長距' for w in 後[1:3])):
            換 = _表['最普通的']['剪']
    elif any((w.isdigit() for w in 前)):
        換 = _表['最普通的']['路過' if 小 in 用處的字('經過') else '來' if 進 else '去']
    else:
        return []
    return [(段([(句[:起], 0), (換, 起), (句[迄:], 迄)]), [])]

def _切字(句: str) -> tuple:
    字 = 句.strip().rstrip('.').split(' ')
    return (字, lambda i: len(' '.join(字[:i])) + (i > 0))

def _是幾個(字: str) -> bool:
    import 數詞
    w = 字.lstrip('$').replace(',', '').lower()
    return w.replace('.', '', 1).isdigit() or w in 數詞.整數詞() or ('-' in w and all((x in 數詞.整數詞() for x in w.split('-'))))

def _過去式(進: str) -> str:
    import 詞形
    原 = (詞形.查動詞(進) or {}).get('原形')
    原 = 原 or 詞形.動詞原形(進)
    return (詞形.動詞變化(原) or {}).get('過', '') if 原 else ''

def _一列幾個(字們: list) -> bool:
    段們 = ' '.join(字們).replace(', ', ' and ').split(' and ')
    return all(((x := 段.split(' ')) and _是幾個(x[0]) and (len(x) <= 3) and (not any(map(_是幾個, x[1:]))) and (len(x) > 1 or x[0].startswith('$')) for 段 in 段們))

def 做完還剩(句: str) -> list:
    字, 位 = _切字(句)
    if 句.rstrip().endswith('?') or not {*字} & 用處的字('收場時還在的'):
        return []
    剩 = next((i for i, w in enumerate(字) if w in 用處的字('收場時還在的')))
    有 = next((i for i in range(剩 - 1, 0, -1) if 字[i] in ('had', 'has', 'have', 'were', 'was', 'are', 'is')), 0)
    if not 有 or not _一列幾個(字[有 + 1:剩]):
        return []
    那裡 = 字[有 - 1].lower() == 'there'
    if 那裡 and (not 字[剩 - 1].startswith('$')) and (not _是錢(字[剩 - 1])):
        return []
    if 字[0] in ('After', 'Once') and 剩 == len(字) - 1:
        頭 = 有 - 1 - next((n for n in range(1, 3) if 字[有 - 1 - n].endswith(',')), 1) + 1 if not 那裡 and any((w.endswith(',') for w in 字[max(0, 有 - 3):有 - 1])) else 有 - 1
        事, 事起, 誰, 誰起 = (字[1:頭], 1, 字[頭:有], 頭)
        if 那裡:
            誰, 誰起 = (事[:2] if 事 and 事[0] in _限定 else 事[:1], 1)
    elif not 那裡 and 'after' in 字[剩 + 1:剩 + 4]:
        後 = 字.index('after', 剩)
        if 字[剩 + 1:後] and 字[剩 + 1] != 'with':
            return []
        事, 事起, 誰, 誰起 = (字[後 + 1:], 後 + 1, 字[:有], 0)
    else:
        return []
    if len(事) < 2 or not 誰 or len(誰) > 3 or any(map(_是幾個, 事)) or (not (誰[0][0].isupper() or 誰[0].lower() in _代主 | _限定)):
        return []
    事 = [*事[:-1], 事[-1].rstrip(',')]
    if 事[0].lower() in _代主 and 誰[0].lower() not in _代主 | _限定:
        事 = [*誰, *事[1:]]
    物 = [段.split(' ')[-1] for 段 in ' '.join(字[有 + 1:剩]).replace(', ', ' and ').split(' and ')]
    if 事[-1] == 'some':
        事 = [*事[:-1], ' and '.join((f'some {x}' for x in 物))]
    elif 'some' in 事 and 事[-2] == 'and':
        事 = [*事[:-1], f'some {事[-1]}']
    if 事[0].endswith('ing'):
        if 那裡 or not (過 := _過去式(事[0])):
            return []
        甲 = [(' '.join(誰), 位(誰起)), (' ', None), (過, 位(事起)), (' ', None), (' '.join(事[1:]), 位(事起 + 1))]
    else:
        甲 = [(' '.join(事), 位(事起))]
    甲[0] = (甲[0][0][0].upper() + 甲[0][0][1:], 甲[0][1])
    名 = ' '.join(誰)
    名 = 名 if 誰[0] == 'I' or (誰起 and 誰[0][0].isupper() and (誰[0].lower() not in _代主 | _限定)) or (not 誰起 and 誰[0].lower() not in _代主 | _限定) else 名[0].lower() + 名[1:]
    動 = 字[有] if 字[有] in ('has', 'have') else 'had'
    名 = 'the' + 名[名.index(' '):] if 名.startswith(('a ', 'an ')) else 名
    乙 = [('Now ', None), (名, 位(誰起)), (f' {動} ', None), (' '.join(字[有 + 1:剩]), 位(有 + 1)), ('.', None)]
    return [(段([*甲, ('.', None)]), []), (段(乙), [])]

def _主詞(字: list) -> list:
    k = 2 if 字[0].lower() in _限定 else 1
    if 字[k:k + 1] == ['and'] and 字[k + 1:k + 2] and (字[k + 1][0].isupper() or 字[k + 1] in _限定):
        k += 3 if 字[k + 1] in _限定 else 2
    return 字[:k]

def 留下幾個(句: str) -> list:
    if 是加到多少(句) and re.search('\\b[A-Z][a-z]+\\b', 句[1:].rpartition(',')[0]):
        return []
    字, 位 = _切字(句)
    到 = next((i for i in range(2, len(字) - 1) if 字[i] in _表['加到多少'] and 字[i - 1].endswith(',')), 0)
    if 到 and 是加到多少(句) and 字[0][0].isupper() and (not _是幾個(字[0])) and (len((數位 := [i for i in range(到, len(字)) if _是幾個(字[i])])) == 1) and (not 句.rstrip().endswith('?')):
        甲, 人 = (' '.join(字[:到]).rstrip(','), ' '.join(_主詞(字)))
        人 = 人 if 字[0].lower() not in _代主 | _限定 else 人[0].lower() + 人[1:]
        if (他 := (字表()['受格變主格'].get(字[到 + 1]) or _表['他的是'].get(字[到 + 1]))):
            人 = 他.lower()
        elif 字[到 + 1][0].isupper():
            人 = 字[到 + 1]
        物 = re.sub(' (?:in all|in total|altogether|total)$', '', ' '.join(字[數位[0]:]))
        return [(段([(甲, 0), ('.', None)]), []), (段([(f"Now {人} {('have' if 人 in ('they', 'we', 'I', 'you') or ' and ' in 人 else 'has')} ", None), (物, 位(數位[0])), ('.', None)]), [])]
    k = next((i for i in range(2, len(字)) if 字[i] in _表['留下幾個的字'] and 字[i - 1].endswith(',')), 0)
    if not k or 句.rstrip().endswith('?') or any((w.endswith(',') for w in 字[k:])):
        return []
    後, 起 = (字[k + 1:], k + 1)
    誰 = ''
    if 'with' in 後[1:3]:
        w = 後.index('with')
        誰 = 字表()['受格變主格'].get(後[0], ' '.join(後[:w]))
        後, 起 = (後[w + 1:], 起 + w + 1)
    地 = next((i for i in range(1, len(後)) if 後[i] in ('on', 'in', 'at') and 後[i + 1:i + 2] and (後[i + 1] in _限定)), len(後))
    if not 後 or not _一列幾個(後[:地]):
        return []
    頭 = _主詞(字)
    if not 誰 and 地 == len(後) and (not _是幾個(頭[0])) and (頭[0].lower() not in ('there', 'in', 'on', 'at', 'after', 'then')):
        誰 = ' '.join(頭) if 頭[0].lower() not in _代主 | _限定 else ' '.join(頭).lower()
    甲 = ' '.join(字[:k]).rstrip(',')
    後 = 後[:-1] if 後[-1].rstrip('.') == 'behind' and 地 == len(後) and (len(後) > 1) else 後
    if 誰 and 地 >= len(後) and ('with' not in 字[k + 1:k + 4]) and __import__('分開說')._是拿進來(甲):
        return [(段([(甲, 0), ('.', None)]), []), (段([('There are ', None), (' '.join(後).rstrip('.'), 位(起)), (' left.', None)]), [])]
    說 = f"Now {誰} {('have' if 誰 == 字表()['受格變主格']['them'] or ' and ' in 誰 else 'has')} " if 誰 else 'Now there are '
    從 = ''
    if 地 < len(後) and (not 誰) and (not {*字[:k]} & {'from', 'to', 'in', 'on', 'at', 'into'}):
        import 詞形
        從 = f" from {' '.join(後[地 + 1:]).rstrip('.')}" if any((詞形.動詞原形(w.lower()) in __import__('載入').表('移轉字.json')['一定有對方'] for w in 字[1:4])) else ''
    return [(段([(甲, 0), (從, None), ('.', None)] if 從 else [(甲, 0), ('.', None)]), []), (段([(說, None), (' '.join(後), 位(起)), ('.', None)]), [])]

def 找回的錢(句: str) -> list:
    字, 位 = _切字(句)
    if 句.rstrip().endswith('?') or not any((w.rstrip(',') in 用處的字('找回的錢') for w in 字)):
        return []
    if (逗 := next((i for i in range(len(字) - 1, -1, -1) if 字[i].endswith(',')), -1)) >= 0 and (not any(map(_是幾個, 字[:逗 + 1]))) and (字[0].lower() in _同時):
        後 = ' '.join(字[逗 + 1:])
        return 找回的錢(f'{後[0].upper()}{後[1:]}.')
    錢 = [i for i, w in enumerate(字) if _是幾個(w)]
    if len(錢) != 1:
        return []
    i = 錢[0]
    迄 = i + 1 + (i + 1 < len(字) and _是錢(字[i + 1]))
    錢字 = (' '.join(字[i:迄]), 位(i))
    動 = next((k for k, w in enumerate(字[:4]) if w in _表['拿錢給'] + _表['還零錢']), 0)
    if not 動:
        return []
    if 字[動] in _表['拿錢給'] and (動 + 1 == i or 字[動 + 1] in ('the', 'with')) and ('no' in 字) and ('and' in 字[迄:迄 + 1]):
        return [(段([(' '.join(字[:動]), 0), (' ', None), ('paid', 位(動)), (' ', None), 錢字, (' in all.', None)]), [])]
    if 字[動] in _表['還零錢'] and (字[迄:迄 + 2] == ['worth', 'of'] or 字[迄:迄 + 1] == ['in']):
        return [(段([(' '.join(字[:動]), 0), (' ', None), ('had', 位(動)), (' ', None), 錢字, (' left.', None)]), [])]
    return []

def 從頭剪掉(句: str) -> list:
    import 單位換算
    字, 位 = _切字(句)
    k = next((i for i in range(2, len(字) - 3) if _是幾個(字[i]) and 字[i + 2] == 'off' and (字[i + 3] in _限定 | {'one'}) and 字[i + 4:] and (字[i + 4] in _表['哪一頭'])), 0)
    if not k or (len(字) > k + 5 and 字[k + 5] != 'of') or (not (u := 單位換算.單位(字[k + 1]))) or (u.dim[:1] not in '長距') or 句.rstrip().endswith('?'):
        return []
    return [(段([(' '.join(字[:k - 1]), 0), (' ', None), ('cut off', 位(k - 1)), (' ', None), (' '.join(字[k:k + 2]), 位(k)), ('.', None)]), [])]

def 只是場面(句: str) -> list:
    字, 位 = _切字(句)
    k = next((i for i, w in enumerate(字) if w.endswith(',')), 0)
    if 句.rstrip().endswith('?') or 字[0].lower() not in _同時 or (not 3 <= k <= 12) or any(map(_是幾個, 字[:k + 1])) or (not any(map(_是幾個, 字[k + 1:]))):
        return []
    if not any((a in ('was', 'were') and b.rstrip(',').endswith('ing') for a, b in zip(字[1:k], 字[2:k + 1]))):
        return []
    文 = ' '.join(字[k + 1:])
    return [(段([(文[0].upper() + 文[1:], 位(k + 1)), ('.', None)]), [])]

def 帶著幾個(句: str, 題: str='') -> list:
    import 文法部件
    import 詞形
    from 大類小類 import 是一種
    字, 位 = _切字(句)
    if 句.rstrip().endswith('?'):
        return []
    幾 = next((i for i in range(2, len(字)) if _是幾個(字[i])), 0)
    if not 幾 or any(map(_是幾個, 字[:幾])):
        return []
    起 = 2 if 字[0].lower() in _限定 else 1
    動 = next((i for i in range(起, min(幾, 起 + 2)) if (詞形.查動詞(字[i]) or {}).get('形') in ('過', '三', '原')), 0)
    if not 動 or any((w.endswith(',') for w in 字[:幾])):
        return []
    原, 誰 = (詞形.動詞原形(字[動]) or '', ' '.join(字[:動]))
    物 = [w.rstrip(',') for w in 字[幾 + 1:幾 + 4]] if not 字[幾].startswith('$') else []
    物 = 物[:next((i for i, w in enumerate(物) if w in ('and', 'in', 'on', 'to', 'for', 'at', 'from', 'of', 'but')), len(物))]
    if not 字[幾].startswith('$') and (not 物 or (not _是錢(物[-1]) and any((t in 文法部件.型別(物[-1]) for t in ('人', '一群人', '時間', '度量'))))):
        return []
    現 = 字[動].endswith('s')
    if 字[幾 - 1] == 'with':
        中 = 字[動 + 1:幾 - 1]
        頭 = 中[-1] if 中 else ''
        if 原 in 字表()['一開始有的說法']['開始'] and 頭 and (頭.lower() in 字表()['哪天的字'] or 是一種(頭, 'time period')):
            回 = False
        elif 中 and (頭 in _表['回到家'] or 中[0] in ('to', 'from', 'into')) and (文法部件.走動(原) or 原 in _表['回來的']):
            回 = 原 in _表['回來的'] or (頭 in _表['回到家'] and 原 in ('come', 'get'))
        else:
            return []
        if any((w in _表['不是帶著'] for w in 字[幾 + 1:])):
            return []
        尾 = ' '.join(字[幾:]).replace(' in change', '')
        說 = f'Now {(誰 if 誰.split()[0][0].isupper() and 誰.lower() not in _代主 and (字[0].lower() not in _限定) else 誰[0].lower() + 誰[1:])} has ' if 回 else f"{誰} {('has' if 現 else 'had')} "
        if not 回 and any(map(_是幾個, 題.partition(句.strip())[0].split())):
            說 = f'{誰} started with '
        return [(段([(說, 0 if not 回 else None), (尾, 位(幾)), ('.', None)]), [])]
    if 原 in _表['帶在身上'] and 幾 == 動 + 1 and ('in' in 字[幾:]) and 字[-2:-1] and (字[-2] in ('his', 'her', 'their')) and (字[-1] not in 題.replace(句.strip(), '').replace('?', '').replace('.', '').split()):
        迄 = len(字) - 3
        別處 = 題.replace(句.strip(), '').split()
        import 題文正規
        if any((x.strip() != 句.strip() and (not x.endswith('?')) and any(map(_是幾個, x.split())) and (字[幾 + 1].rstrip(',') in x.split()) and {'in', 'at'} & {*x.split()} and any((詞形.動詞原形(w) in ('have', *_表['帶在身上']) for w in x.split()[1:3])) for x in 題文正規.切句(題))):
            return []
        if 字[迄] == 'in' and (not any(map(_是幾個, 字[幾 + 1:]))) and (not any((a == 'in' and b in ('his', 'her', 'their') for a, b in zip(別處, 別處[1:])))):
            return [(段([(f"{誰} {('has' if 現 else 'had')} ", 0), (' '.join(字[幾:迄]), 位(幾)), ('.', None)]), [])]
    return []

def 還在那裡(句: str, 題: str='') -> list:
    import 詞形
    字, 位 = _切字(句)
    逗 = next((i for i in range(len(字) - 1, -1, -1) if 字[i].endswith(',')), -1)
    if 逗 >= 0:
        if any(map(_是幾個, 字[:逗 + 1])) or 字[0].lower() not in 用處的字('往後') | {'by', 'at'}:
            return []
    k = next((i for i in range(逗 + 2, len(字)) if 詞形.動詞原形(字[i]) in 用處的字('還留在那裡') or (字[i] == 'still' and 字[i - 1] in ('were', 'are'))), 0)
    if not k or 句.rstrip().endswith('?') or any(map(_是幾個, 字[k:])):
        return []
    if not any(map(_是幾個, 題.partition(句.strip())[0].split())):
        return []
    列 = 字[逗 + 1:k - (字[k] == 'still')]
    後 = [w for w in 字[k + 1:]]
    後 = 後[:next((i for i, w in enumerate(後) if i and w == 'at'), len(後))]
    if not _一列幾個(列) or (後 and (not (後[0] in ('inside', 'there', 'behind') and len(後) == 1 or (後[0] in ('in', 'on', 'inside') and 後[1:2] and (後[1] in _限定) and (len(後) <= 5))))):
        return []
    地 = ' ' + ' '.join(後) if len(後) > 1 else ''
    return [(段([('Now there are ', None), (' '.join(列), 位(逗 + 1)), (地, 位(k + 1)) if 地 else ('', None), ('.', None)]), [])]

def 問還在的(句: str) -> str:
    import 詞形
    m = re.search('\\b([Hh]ow many (?:[a-z-]+ ){0,3})([a-z]+)(?: ((?:in|on|at|beside|inside|under|near) [^,?]+))?\\?$', 句)
    if not m or 詞形.動詞原形(m[2]) not in 用處的字('還留在那裡') or re.search('\\b(?:at first|originally|before)\\b', m[3] or ''):
        return 句
    if not m[3] and (m[2] == 'remain' or len(m[1].split()) > 3) or (m[3] and len(m[1].split()) < 3):
        return 句
    地 = '' if not m[3] or _是錢(m[1].split()[-1]) else f' {m[3]}'
    return f'{句[:m.start()]}{m[1]}are left{地}?'

def 然後帶回(句: str) -> list:
    m = re.match('((?:(?:The|A|An) [a-z]+|[A-Z][a-z]+)) (.+?),? and ((?:returned|came|went|walked|arrived) (?:home|back)(?: [a-z ]+?)? with .+)\\.$', 句.strip())
    if not m or not any(map(_是幾個, m[2].split())) or (not any(map(_是幾個, m[3].split()))):
        return []
    甲 = f'{m[1]} {m[2]}.'
    if (k := re.match(f'(.+?) (?:carried|took|brought) (\\$?[\\d.,]+ [a-z]+|\\$[\\d.,]+) (?:to|into) (?:the|a|an) [a-z ]+\\.$', 甲)):
        甲 = f'{k[1]} had {k[2]}.'
    乙 = f'{m[1]} {m[3]}.'
    return [(段([(甲, 0)]), []), *(帶著幾個(乙) or [(段([(乙, None)]), [])])]

def 裝了幾個(句: str) -> list:
    字, 位 = _切字(句)
    k = next((i for i in range(1, min(4, len(字))) if 字[i] in _表['裝滿']), 0)
    if not k or 句.rstrip().endswith('?') or 'with' not in 字 or (字[k + 1:k + 2] and 字[k + 1] not in _限定) or any(map(_是幾個, 字[:k])):
        return []
    w = 字.index('with')
    if not 2 <= w - k - 1 <= 3 or not _一列幾個(字[w + 1:]):
        return []
    return [(段([('There were ', None), (' '.join(字[w + 1:]), 位(w + 1)), (' in ', None), (' '.join(字[k + 1:w]), 位(k + 1)), ('.', None)]), [])]

def _會動到幾個(字們: list) -> bool:
    import 移轉字
    from 概念 import 數之間
    if any((w.rstrip(',').lower() in 數之間.算的動作 or w.rstrip(',').lower() in ('increase', 'decrease', 'reduce') for w in 字們[1:3])):
        return True
    return any((w.rstrip(',').lower() in 用處的字('沒說幾個', '全部', '其餘') | {'half'} or w.rstrip(',').lower() in 移轉字.動詞表() for w in 字們))

def 前面沒有數(句: str, 題: str='') -> list:
    字, 位 = _切字(句)
    k = next((i for i, w in enumerate(字) if w.endswith(',')), 0)
    if 句.rstrip().endswith('?') or not (1 if 字[0].lower().endswith('ing') else 2) <= k <= 10 or any((c.isdigit() for c in ''.join(字[:k + 1]))) or any(map(_是幾個, 字[:k + 1])) or (not any(map(_是幾個, 字[k + 1:]))):
        return []
    頭 = 字[0].lower()
    if 頭 in 用處的字('算在裡面') or 頭 == 'excluding':
        return []
    用剩的 = 頭 == _表['用那些'][0] and any((w in 用處的字('指前面那個', '其餘') for w in 字[1:4]))
    if not (用剩的 or 頭 in _同時 - _原因 | {'as', 'once'} or (頭.endswith('ing') and _過去式(頭))) or (not 用剩的 and _會動到幾個(字[1:k + 1])):
        return []
    問 = 題.rstrip().rsplit('. ', 1)[-1].lower().split()
    if {*問} & (用處的字('往前', '往後') | {'when', 'until'}):
        return []
    名 = [w.rstrip(',') for w in 字[1:k + 1] if w[0].isupper()]
    if 名 and 字[k + 1].lower() in _代主:
        們 = ' and '.join(名)
        if (字[k + 1].lower() == 'they') != (len(名) > 1) or (len(名) > 1 and 們 not in ' '.join(字)):
            return []
        文 = ' '.join([們, *字[k + 2:]])
    else:
        文 = ' '.join(字[k + 1:])
    return [(段([(文[0].upper() + 文[1:], 位(k + 1)), ('.', None)]), [])]

def 掛著的動作(句: str, 題: str='') -> list:
    import 文法還原
    import 詞形
    from 概念 import 價錢
    字, 位 = _切字(句)
    if 句.rstrip().endswith('?') or not any((w in ('has', 'have', 'had', 'are', 'were', 'is', 'was') for w in 字[:4])):
        return []
    for i in range(3, len(字) - 2):
        v = 詞形.查動詞(字[i]) or {}
        if v.get('形') not in ('進', '分', '過') or 字[i + 1] not in 文法還原.地點的小字() or 字[i + 2] not in _限定 or (not any(map(_是幾個, 字[max(0, i - 4):i]))) or any((w in ('and', 'to', 'been', 'were', 'was', 'are') for w in 字[i - 1:i])) or (字[i - 1] == 'is' and 價錢.向(v['原形'], True)):
            continue
        別處 = {詞形.動詞原形(w.strip(',.?')) for w in 題.replace(句.strip(), ' ', 1).lower().split()}
        if v['原形'] in 別處 or sum(map(_是幾個, 字)) > 1:
            return []
        return [(段([(' '.join(字[:i]), 0), (' ', None), (' '.join(字[i + 1:]), 位(i + 1)), ('.', None)]), [])]
    return []

def _那個人(名: str) -> str:
    return re.sub('^(?:An?|The) ', 'the ', 名)

def _問那裡幾個(題: str) -> str:
    import 題文正規
    *前, 問 = 題文正規.切句(題)
    頭, 問 = (k[1], k[2]) if (k := re.match('(After [^,?]+, )(how many .*)$', 問)) else ('', 問)
    m = 前 and re.match(f"((?:The|A|An) (?:[a-z]+ )?[a-z]+) (?:{'|'.join(_表['放在那裡'])}|started (?:the [a-z]+ )?with) \\S+ (?:[a-z]+ )*?([a-z]+)(?: (?:on|in) (?:[A-Z][a-z]+(?: [a-z]+)?|the morning))?\\.$", 前[0])
    q = m and re.match(f'(How many (?:[a-z]+ ){{0,2}}{m[2]}) (?:are|were) (?:there|(?:on|in) (?:the|its) (?P<地>[a-z]+))(?: on (?P<天>[A-Z][a-z]+)| now| then)?\\?$', 問[0].upper() + 問[1:])
    if not q or re.search('\\b(?:to|into|onto|in|on|from) (?:the|a|an|its|his|her|their|another) ', ' '.join([前[0][len(m[1]):], *前[1:], 頭]).replace(' on the morning', '').replace(' in the morning', '')) or re.search('\\b(?!It\\b|They\\b)[A-Z][a-z]+ (?:has|had|have)\\b', ' '.join(前[1:])) or (q['地'] and re.search(f"\\b{q['地'][:4]}", ' '.join(前))):
        return 題
    if any(((k := re.match('((?:The|A|An) (?:[a-z]+ )?[a-z]+) (?:has|had|holds|held|contains|contained) ', 句)) and k[1].split(' ', 1)[1] != m[1].split(' ', 1)[1] for 句 in 前[1:])):
        return 題
    天 = [w for w in re.findall('[A-Z][a-z]+', ' '.join([*前, 頭])) if w in _表['一星期']]
    if q['天'] and (q['天'] not in _表['一星期'] or any((_表['一星期'].index(w) >= _表['一星期'].index(q['天']) for w in 天))):
        return 題
    問 = q[1][0].lower() + q[1][1:] if 頭 else q[1]
    return ' '.join([*前, f'{頭}{問} does {_那個人(m[1])} have now?'])

def _收到自己那裡(動: str, 尾: str, 題: str) -> bool:
    import 文法部件
    import 詞形
    from 概念 import 動作
    m = re.fullmatch('(?:to|in|into|inside|on|onto) (?:his|her|their) (?:own )?(?P<處>[a-z]+(?: [a-z]+)?)', 尾)
    原 = (詞形.查動詞(動) or {}).get('原形', '')
    if not m or not 原 or (動作.看(原).哪種 not in ('放', '有') and (not re.match('into\\b', 尾))) or (動作.看(原).哪種 == '交出去') or ('人' in 文法部件.型別(m['處'].split()[-1])):
        return False
    問 = {詞形.動詞原形(w) or 詞形.單(w) for w in re.findall('[a-z]+', 題.rstrip().rsplit('. ', 1)[-1].lower())}
    return not {原, 詞形.單(m['處'].split()[-1])} & 問 and (not re.search(f"\\b(?:from|out of|off|in) (?:his|her|their|the) (?:[a-z]+ )?{m['處'].split()[-1]}\\b", 題.replace(尾, '', 1)))

def _只是收好(句: str, 題: str) -> bool:
    m = re.fullmatch('(?:Then |Later,? )?(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+) (?:then |later )?(?P<動>[a-z]+) (?:them|these|those)(?: all)? (?P<尾>[a-z ]+)\\.', 句)
    return bool(m) and _收到自己那裡(m['動'], m['尾'], 題)

def 再把它們(句: str, 題: str='') -> list:
    import 移轉字
    import 詞形
    字, 位 = _切字(句)
    數位 = [i for i, w in enumerate(字) if _是幾個(w)]
    它 = next((i for i, w in enumerate(字) if w == 'them'), 0)
    if (收 := re.fullmatch(f"(?P<先>.*\\d.*?),? and (?:then )?(?:(?:{字式('做事的代名詞')}) )?(?P<動>[a-z]+) (?:them|these|those)(?: all)? (?P<尾>[a-z ]+)\\.", 句.strip())):
        if len(數位) == 1 and _收到自己那裡(收['動'], 收['尾'], 題):
            return [(段([(收['先'], 0), ('.', None)]), [])]
    if 句.rstrip().endswith('?') or len(數位) != 1 or (not 數位[0] + 3 < 它) or (它 < 4) or any((w.endswith(',') for w in 字)):
        return []
    數, 接 = (數位[0], 字[它 - 2])
    乙, 甲 = (詞形.查動詞(字[它 - 1]) or {}, 詞形.查動詞(字[數 - 1]) or {})
    if not (接 in ('before', 'after') and 乙.get('形') == '進' or (接 in ('and', 'then') and 乙.get('形') in ('過', '三', '原'))) or 甲.get('形') not in ('過', '三', '原') or (not 1 <= 它 - 2 - 數 - 1 <= 3):
        return []
    誰, 物, 尾 = (' '.join(字[:數 - 1]), ' '.join(字[數:它 - 2]), ' '.join(字[它 + 1:]))
    表 = 移轉字.動詞表()
    兩 = [表[v][1] for v in (甲['原形'], 乙['原形']) if v in 表]
    if len(字[:數 - 1]) > 3 or 甲['原形'] in _表['本來就有的'] or (尾 and 字[它 + 1] not in ('to', 'away')) or (len(兩) == 2 and 兩 != ['得', '失']):
        return []
    問 = {詞形.動詞原形(w) for w in 題.rstrip().rsplit('. ', 1)[-1].lower().rstrip('?').split()}
    動 = (_過去式(字[它 - 1]) if 乙['形'] == '進' else 字[它 - 1]) or ''
    先, 後 = (f'{誰} {字[數 - 1]} {物}', f"{誰} {動} {物}{(' ' + 尾 if 尾 else '')}")
    出 = [先] if 乙['原形'] not in 表 and 乙['原形'] not in 問 else [後] if 甲['原形'] not in 表 and 甲['原形'] not in 問 else [後, 先] if 接 == 'after' else [先, 後]
    return [(段([(x, 0), ('.', None)]), []) for x in 出] if 動 else []

def 本來就在(句: str, 題: str='') -> list:
    import 文法還原
    字, 位 = _切字(句)
    前文 = 題.partition(句.strip())[0]
    if 句.rstrip().endswith('?') or sum(map(_是幾個, 字)) != 1 or (not any(map(_是幾個, 前文.split()))) or ('now' in 前文.lower().split()):
        return []
    本來, 之前 = 文法還原.早就有的字()
    if 字[-1] in 之前:
        剩 = 字[:-1]
    elif any((w in 本來 for w in 字)):
        剩 = [w for w in 字 if w not in 本來]
    else:
        return []
    k = next((i for i, w in enumerate(剩[:4]) if w in ('had', 'were', 'was')), 0)
    if not k or not (剩[0] == 'There' or 剩[0].lower() in _限定) or len(剩) < k + 3 or (not _是幾個(剩[k + 1])):
        return []
    return [(段([(' '.join(剩), 0), (' at first', None), ('.', None)]), [])]

def 沒送到(題: str) -> str:
    import 題文正規
    import 詞形
    句們 = 題文正規.切句(題)
    沒 = '|'.join(_表['沒送到'])
    沒們 = [i for i, x in enumerate(句們[:-1]) if re.match(f'(?:But |However, |Unfortunately, )?(?:[Tt]he|[Ii]ts|[Tt]hat|[Tt]his|[Hh]is|[Hh]er|[Tt]heir) (?:whole |entire )?([a-z]+) (?:{沒})\\.$', x)]
    訂們 = [i for i, x in enumerate(句們[:-1]) if any((詞形.動詞原形(w) == 'order' and w != 'order' for w in x.lower().split()))]
    if len(沒們) != 1 or len(訂們) != 1 or 訂們[0] >= 沒們[0] or (not any(map(_是幾個, 句們[訂們[0]].split()))):
        return 題
    名 = re.search(f' ([a-z]+) (?:{沒})\\.$', 句們[沒們[0]])[1]
    if 名 not in _表['訂的東西'] and 名 not in 句們[訂們[0]].rstrip('.').split():
        return 題
    問 = 句們[-1]
    if re.search('\\border(?:ed)?\\b', 問):
        return ' '.join((x for i, x in enumerate(句們) if i != 沒們[0]))
    if not (m := re.match('(?:How many|how many) ((?:[a-z-]+ )?[a-z]+) (?:did|does|do) (.+?) (receive|get|have)(?: now| in all| at last)?\\?$', 問)):
        return 題
    留 = [x for i, x in enumerate(句們[:-1]) if i not in (*沒們, *訂們)]
    if not any(map(_是幾個, ' '.join(留).split())):
        if m[3] == 'have':
            return ' '.join([*留, 問])
        留 = [f"{m[2][0].upper() + m[2][1:]} {('has' if m[3] == 'have' else _過去式(m[3]))} 0 {m[1]}."]
    return ' '.join([*留, 問])

def 兩家戶頭(文: str) -> bool:
    return len({*re.findall("\\b(his|her|their|[A-Z][a-z]+'s) (?:bank |savings |checking )?account\\b", 文)}) > 1

def 問餘額(題: str) -> str:
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    前 = [re.sub('^(A|The) bank balance (starts?|started|begins?|began) (?:at|with|out at) ', lambda m: f"{('An' if m[1] == 'A' else 'The')} account {m[2]} with ", s) for s in 前]
    if 問.startswith('How much cash '):
        換 = 問.replace('cash', 'money', 1)
        if any((re.search("\\d[^.]*\\b(?:in|into|from) (?:the|an?|his|her|their|[A-Z][a-z]+'s) (?:[a-z]+ )?(?:account|bank)\\b|\\b(?:account|bank) [a-z]+ \\$?\\d", s) for s in 前)) and (not re.search('\\b(?:with|in|from|across|between|both|accounts?|banks?|total|altogether|all|deposit(?:ed)?|withdraw)\\b', 問)):
            換 = re.sub('\\b(?P<誰>he|she|they) have\\b', lambda m: f"{m['誰']} have with {dict(he='him', she='her', they='them')[m['誰']]}", 換, count=1)
        return ' '.join([*前, 換])
    if not (m := re.match("(?:(?P<頭>(?:After|Once|When) [^,?]+, )w|W)hat(?: is|'s| was| will be) (?:his|her|the|their|its|[A-Z][a-z]+'s) (?:new |current |final |remaining |resulting |ending )?(?:(?:bank |savings |checking )?account |bank )?balance(?: in dollars)?(?: now| after (?:that|this|(?:all )?(?:of )?(?:these|those|the) (?:deposits|withdrawals|transactions))| afterwards?|(?P<過> after (?:\\d+|[a-z]+) (?:days?|weeks?|months?|years?)))?(?: in dollars)?\\?$", 問)):
        return 題
    叫 = re.search('\\b(?:savings account|checking account|bank account|account|bank)\\b', ' '.join(前)) or re.search('\\bbalance\\b', ' '.join(前))
    if 兩家戶頭(' '.join(前)):
        return 題
    return ' '.join([*前, f"{(m['頭'] + 'h' if m['頭'] else 'H')}ow much money is left in the {叫[0]}{m['過'] or ''}?"]) if 叫 else 題

def _船上的人(題: str) -> str:
    m = re.match('(?:The|An?) ((?:[a-z]+ )?[a-z]+) (?:has|had) (\\S+ [a-z]+) (?:aboard|on board)( (?:at|from) the first [a-z]+)?(?=[ .,])', 題)
    if not m:
        return 題
    後 = 題[m.end():]
    if m[3]:
        後 = re.sub(f'{re.escape(m[3])}(?=\\?)', ' at first', 後)
        if m[3].split()[-1] in 後.split():
            return 題
    return 題[:m.end(2)] + re.sub('\\b(\\d+ [a-z]+|were|are|was|is) (?:aboard|on board)\\b', f'\\1 on the {m[1]}', 後)

def 說了等於沒說(題: str) -> str:

    def 是(字: str, 哪類: str) -> bool:
        return (詞形.動詞原形(字.lower()) or 字.lower()) in 動作是(哪類)
    import 詞形
    from 基本.查 import 動作是
    又 = re.search('(?i)\\bafter (?:he |she |they )?(?P<做>[a-z]+) the (?P<物>[a-z]+(?: [a-z]+)?)(?= for \\$?\\d|[?.,])', 題)
    if 又 and 是(又['做'], '買'):
        題 = re.sub(f"(?P<付>\\b[a-z]+) (?P<錢>\\$?\\d+(?:\\.\\d+)?(?: dollars)?) for (?P<件>an? {又['物']})(?=\\.)", lambda m: f"bought {m['件']} for {m['錢']}" if 是(m['付'], '付錢') else m[0], 題, count=1)

    def 只提一次(字: str) -> bool:
        return len(re.findall(f'(?i)\\b{re.escape(字)}', 題)) == 1
    import 詞形
    原 = lambda w: 詞形.動詞原形(w.lower()) or w.lower()
    沒 = '|'.join(用處的字('一個都沒有'))
    import 數
    題 = 題 if len(數.吃數(題)) < 2 else re.sub(f'(?<=\\w),? (?:and|but) ([a-z]+)(?: [a-z]+)? (?:{沒})(?: of (?:them|it))?(?: [a-z]+)?(?=\\.)', lambda m: '' if sum((原(w) == 原(m[1]) for w in re.findall('[a-z]+', 題.lower()))) == 1 and (not re.search('\\b(?:how|what)\\b', 題[題.rfind('. ', 0, m.start()) + 1:m.start()], re.I)) else m[0], 題)
    題 = re.sub(f"(?:(?<=^)|(?<=[.!?] ))(?:Starting|Beginning) (?:on |from )?({'|'.join(_表['一星期'])}), ([a-z])", lambda m: m[2].upper() if 只提一次(m[1]) else m[0], 題)
    尾 = re.search(' (?:at the end of|by the end of|after) (?:the|those|these|all) (?P<幾>\\w+) (?P<單>[a-z]+)s\\?$', 題)
    if 尾 and re.search(f"(?i)\\b(?:for|over|next|in|during) (?:the |a total of )?(?:next )?{尾['幾']} {尾['單']}s\\b", 題[:尾.start()]):
        題 = 題[:尾.start()] + '?'
    return 題

def 不相干的拿掉(題: str) -> str:
    import 詞形
    import 時間速度讀者
    import 題文正規
    句們 = 題文正規.切句(題)
    for 式 in (前面沒有數, 掛著的動作):
        句們 = [str(們[0][0]) if (們 := 式(句, 題)) else 句 for 句 in 句們]
    if re.search('(?i)\\b(?:average|mean|highest|lowest|sum|range|median)\\b', 句們[-1]) and (not re.search('(?i)\\b(?:percent|percentage|out of|fraction|points? (?:short|away|lost|missed))\\b|%', ' '.join(句們[:1] + 句們[-1:]))):
        句們 = [x for x in 句們 if not re.fullmatch(f"(?i:{字式('每一個')}|the) (?:test|score|quiz|exam|game|paper)s? (?:is|are|was|were) (?:scored |graded )?out of \\d+(?: points)?\\.", x)]
    題 = _船上的人(' '.join(句們))

    def 只提一次(名: str) -> bool:
        return len(re.findall(f'(?i)\\b{re.escape(名)}(?:e?s)?\\b', 題)) == 1
    題 = re.sub(f"\\b(bought|buys?|purchased) (\\d+ [a-z ]+?), ([a-z]+ing) (?:a total of )?(\\$[\\d.,]*\\d|\\d[\\d.,]* {字式('錢的單位')})(?: in all| in total| altogether)?(?=[.,])", lambda m: m[0] if re.search('\\band\\b', m[2]) or 詞形.動詞原形(m[3]) not in 動作是('付錢') else f'{m[1]} {m[2]} for {m[4]}', 題)
    if not re.search('(?i)\\b(?:probability|chance|random|likely)\\b', 題):
        題 = re.sub('(?<!\\bis)(?<!\\bare)(?<!\\bwas)(?<!\\bwere),? without (?:any |an? |(?:his|her|their|the) )?([a-z]+)(?: or [a-z]+)?(?: any| it| them)?(?: out)?(?=[.,])', lambda m: '' if 只提一次(m[1]) else m[0], 題)
        題 = re.sub('\\b([a-z]+),? with no (?:[a-z]+ )?([a-z]+)(?: or (?:[a-z]+ )?[a-z]+)?(?: lost| left over)?(?=[.,])', lambda m: m[1] if 只提一次(m[2]) and 時間速度讀者.端(詞形.動詞原形(m[1]) or m[1]) != '起' else m[0], 題)
    題 = re.sub('\\b(?:a|another) ([a-z]+) of (\\d+ more)\\b', lambda m: m[2] if 只提一次(m[1]) else m[0], 題)
    入 = '|'.join((x for v in _表['加入離開'] for x in (v, *詞形.動詞變化(v).values())))
    題 = re.sub(f'\\b({入}) (?:the|his|her|their) ([a-z]+)( early)?(?=[.,])', lambda m: m[1] if 只提一次(m[2]) and len(re.findall(f'\\b(?:{入})\\b', 題)) == 1 else m[0], 題)
    if len(re.findall(f"(?:\\$[\\d.,]*\\d|\\d[\\d.,]* {字式('錢的單位')})(?: [a-z]+)? (?:in|at|on) (?:his|her|the|an?|home)\\b", 題)) > 1:
        return 題
    return re.sub(f"\\b(has|had|carries|carried|keeps|kept) (\\$[\\d.,]*\\d|\\d[\\d.,]* {字式('錢的單位')})( left)? in (?:his|her) (?:[a-z]+ )?({'|'.join(filter(str.isascii, 字表()['隨身的地方']))})\\b", lambda m: f"{('has' if m[1].endswith('s') else 'had')} {m[2]}{m[3] or ''}" if 只提一次(m[4]) else m[0], 題)

def 一樣重(題: str) -> str:
    倍 = '((?:one |a )?(?:half|third|quarter)|twice|double|triple|\\d+ times|[a-z]+ times)'
    return re.sub(f'(\\bweigh(?:s|ed)?\\b[^.?!]*?) {倍} the weight of (?=(?:the|an?|his|her) |[A-Z])', lambda m: f"{m[1]} { {'double': 'twice'}.get(m[2], m[2])} as much as ", 題)

def 剪接多長(題: str) -> str:
    import 題文正規
    from 基本.查 import 查行
    句們 = 題文正規.切句(題)
    數, 單, 物 = ('(\\d+(?:\\.\\d+)?)', '(?:more )?([a-z]+)', '(?:the|an?|his|her|its) ((?:[a-z]+ )?[a-z]+)')
    if (m := re.match('(?:After|If|When) ([^,]+), (how long .*\\?)$', 句們[-1])):
        句們[-1:] = [m[1][0].upper() + m[1][1:] + '.', 'H' + m[2][1:]]
    問 = re.match(f'How (?:many ([a-z]+) )?long (?:is|was|will) the ((?:[a-z]+ )??[a-z]+?)(?: be)?(?: now| then)?(?: in ([a-z]+))?(?: now)?\\?$', 句們[-1])
    if not 問 or len(句們) < 2:
        return 題
    動 = {**{w: 'lost' for w in _表['剪短']}, **{w: 'got' for w in _表['接長']}}
    做 = f"^(?:Then |Next )?(?:[A-Z][a-z]+|(?:The|A|An|His|Her) [a-z]+|He|She|They|We|I)(?: then)? ({'|'.join(動)})(?: off)? {數} {單}(?: (?:off|from|onto|to)(?: of)?(?: {物})?(?: end)?)?"
    原, 變 = (None, [])
    for 句 in 句們[:-1]:
        if (m := re.match(f'^(?:The|An?) ((?:[a-z]+ )?[a-z]+) (?:is|was|measures|measured) {數} ([a-z]+)(?: long)?\\.$', 句)):
            if 原:
                return 題
            原 = (m[1], m[2], m[3])
        elif (m := re.match(做 + f'(?: that (?:is|was|measured) {數} ([a-z]+)(?: long)?)?\\.$', 句)):
            if m[5]:
                if 原 or not m[4]:
                    return 題
                原 = (m[4], m[5], m[6])
            elif not 原 or (m[4] and m[4].split()[-1] not in (原[0].split()[-1], 'end')):
                return 題
            變.append((動[m[1]], m[2], m[3]))
        else:
            return 題
    if not 原 or not 變 or 問[2].split()[-1] != 原[0].split()[-1] or (查行.量什麼(原[2]) != '長度') or any((查行.正名(u) != 查行.正名(原[2]) for *_, u in 變)) or any((u and 查行.正名(u) != 查行.正名(原[2]) for u in (問[1], 問[3]))):
        return 題
    名 = f'The {原[0]}'
    return ' '.join([f'{名} had {原[1]} {原[2]}.', *(f"{名} {d} {n} {('more ' if d == 'got' else '')}{u}." for d, n, u in 變), f'How many {原[2]} does the {原[0]} have now?'])

def 先分好(題: str) -> str:
    import 題文正規
    出, 買的, 換過 = ([], None, False)
    題 = _身上的錢(題)
    題 = _問那裡幾個(題)
    for 句 in 題文正規.切句(題):
        if 出 and _只是收好(句, 題):
            continue
        for 式 in (本來就在, 再把它們, 然後帶回, 做完還剩, 留下幾個, 找回的錢, 從頭剪掉, 帶著幾個, 還在那裡, 裝了幾個, 沒學過的動詞, 兩種各寫):
            if (們 := [str(x) for x, *_ in (式(句, 題) if 式 in (帶著幾個, 還在那裡, 本來就在, 再把它們, 兩種各寫) else 式(句))]):
                換過 = 換過 or 式 is 做完還剩
                if 式 is 做完還剩 and sum(map(_是幾個, 題.replace('?', ' ').replace(',', ' ').split())) == 2 and (用 := _花了一些(們)):
                    買的, 們 = (用[1:], [用[0], 們[1]])
                出 += 們
                break
        else:
            出.append(句)
    出[-1:] = [問還在的(x) for x in 出[-1:]]
    if 買的 and 買的[0]:
        誰, 物, 單 = (買的[1], 買的[0], 買的[2])
        用 = 'spend' if _是錢(單) else _表['最普通的']['用']
        問 = re.sub(f'(?i)\\bhow (?:much|many) ?(?:money|{單})? ?(?:did|does|was|is) (?:the|a|an|this|that) (?:[a-z]+ )*?{re.escape(物)}(?: cost| worth)?(?: (?:him|her|them))?\\?$', f'How many {單} did {誰} {用}?', 出[-1])
        出[-1] = 問
    if 換過 and 出[-1].endswith('?'):
        出[-1] = re.sub('\\bleft\\b', 'now', 出[-1]) if re.search('\\b(?:have|has)\\b', 出[-1]) else 出[-1]
    return ' '.join(出)

def _身上的錢(題: str) -> str:
    import 題文正規
    錢, 裡 = (f"(?P<錢>\\$[\\d.,]*\\d|\\d[\\d.,]* {字式('錢的單位')})", f"in (?P<的>his|her) (?:{'|'.join(filter(str.isascii, 字表()['隨身的地方']))})\\b")
    *_, 問 = 題文正規.切句(題)
    if re.search(裡.replace('his|her', 'his|her|the'), 問):
        return 題

    def 換(m):
        主 = _表['他的是'][m['的']]
        return f"{(主.capitalize() if m[0][0].isupper() or (m[0][0].isdigit() and 題[:m.start()].rstrip()[-1:] in ('', '.')) else 主.lower())} had {m['錢']}{m['剩'] or ''}"
    for 式 in (f'\\b[Tt]here (?:were|was) {錢}(?P<剩> left)? {裡}', f'(?<![\\w$]){錢} (?:were|was)(?P<剩> left| still)? {裡}'):
        題 = re.sub(式, 換, 題)
    return 題

def _是錢(字: str) -> bool:
    return '錢' in 多義的.候選(字)

def _花了一些(們: list) -> tuple:
    import 詞形
    甲, 乙 = (x.rstrip('.').split(' ') for x in 們)
    動 = next((k for k in range(1, min(4, len(甲))) if (詞形.動詞原形(甲[k]) or '') in _表['逛和玩'] or 詞形.動詞原形(甲[k]) in 動作是('買') or 甲[k + 1:k + 2] == ['for']), 0)
    單 = 乙[-1] if not 乙[-1].startswith('$') else 'dollars'
    if not 動 or ' and ' in 們[1] or (not _是錢(單) and 單 not in _表['當錢用的']):
        return ()
    付 = 甲[動 + 1:動 + 2] == ['for']
    買, 動後 = (付 or 詞形.動詞原形(甲[動]) in 動作是('買'), 動 + 1 + 付)
    物 = 甲[-1] if 買 and 甲[動後:動後 + 1] and (甲[動後] in ('a', 'an', 'the', 'one', 'some', 'his', 'her')) and ('and' not in 甲) else ''
    if 買 and (not 物):
        return ()
    誰 = ' '.join(甲[:動])
    做 = _過去式('spend' if _是錢(單) else _表['最普通的']['用'])
    return (f'{誰} {做} some {單}.', 物, 誰 if 誰.lower() not in _代主 else 誰.lower(), 單)

def _沒送到說得出(題: str, 句: str) -> str:
    import 詞形
    return '訂的沒送到，沒有進來' if any((詞形.動詞原形(w) == 'order' for w in 句.lower().split())) or 句 not in 沒送到(題) else ''
沒送到.說得出 = _沒送到說得出
