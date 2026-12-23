# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_表 = None

def _載():
    global _表
    if _表 is None:
        _表 = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '不動動詞.json').read_text(encoding='utf-8'))
        _表['不動'] = set(_表['不動'])
    return _表

def _是不動(原: str, 附, 句: str) -> bool:
    import 詞形
    if 原 in _載()['不動'] or f'{原} {附}' in _載()['不動']:
        return True
    return bool({詞形.幹(w) for w in re.findall('[a-z]+', 句)} & set(_載()['看東西'].get(原) or ()))
_連 = re.compile('\\b(?:and|but|from|to|than|as|that|who|which|into|away|off|before|after|while|until|if|not|never)\\b')
_冠 = {'a', 'an', 'the', 'his', 'her', 'their', 'its', 'my', 'our', 'this', 'that', 'of', 'for', 'in', 'on', 'at', 'with', 'by', 'some'}
_助 = {'was', 'were', 'is', 'are', 'be', 'been', 'being', 'got', 'get', 'gets', 'had', 'has', 'have', 'having'}

def _不動的動作(句: str) -> str | None:
    import 詞形
    from 每句出事實 import _句向
    身 = re.sub('^(?:In|On|At|During|This|That) [^,\\d]*, ', '', 句.strip().rstrip('.!'))
    if len(re.findall('\\$?\\d[\\d,.]*', 身)) != 1 or '$' in 身:
        return None
    身 = re.sub('\\b(\\d+) of (?:the|his|her|their|its|them|these|those)\\b', '\\1', 身)
    給 = re.search('\\b(?:gave|gives?|giving) (?=.*\\b(?:an?) (?:[a-z]+ )?([a-z]+)$)', 身)
    if 給 and _是不動(詞形.動詞原形(給[1]) or '', None, 句):
        return None if _連.search(身) else 詞形.動詞原形(給[1])
    去助 = re.sub('\\b(?:got|gets?) (?=([a-z]+)\\b)', lambda m: '' if _是不動(詞形.動詞原形(m[1]) or '', None, 句) else m[0], 身)
    去助 = ' '.join((w for w in 去助.split() if not (w.isalpha() and _是不動(詞形.動詞原形(w) or '', None, 句))))
    if _句向(去助) & {'得', '失'}:
        return None
    字 = re.findall("[A-Za-z][A-Za-z'-]*|\\d+", 身)
    數位 = next((i for i, w in enumerate(字) if w.isdigit()))
    for i, w in enumerate(字):
        前 = 字[i - 1].lower() if i else ''
        if not i or not w.islower() or 前 in _冠 or 前.isdigit():
            continue
        原, 附 = (詞形.動詞原形(w), 字[i + 1] if i + 1 < len(字) else None)
        if not 原 or not _是不動(原, 附, 句):
            continue
        後 = 身[身.index(w) + len(w):]
        if _連.search(re.sub('^ off\\b', '', 後)):
            return None
        間 = 後[:後.index(字[數位])] if i < 數位 and 字[數位] in 後 else ''
        if i < 數位 and (not re.fullmatch(' (?:(?:down|off|up|over|out|about|exactly|only|just|all|another|the|his|her|their|its|nearly|almost) )*', 間)):
            return None
        if i > 數位 and ',' in 身:
            return None
        形 = (詞形.動詞還原(w) or (None, ''))[1]
        if i < 數位 and 前 not in _助 or (i > 數位 and 前 in _助 and (形 in ('過', '分', '原'))):
            return 原
    return None
_問 = re.compile("(?i)^(?:so,? )?how many [a-z ]+? (?:do|does|did) [A-Za-z' ]+? (?:now )?(?:have|own|keep)(?: (?:now|in all|in total|altogether))?\\?$")
_份 = re.compile('(?i)\\b(?:each|every|both|half|rest|others?|remaining|same)\\b|%')
_指回 = re.compile('(?i)\\b(?:them|those|these|rest|others?|remaining|each|every|both|same)\\b|%')

def 照題(題: str):
    import 詞形
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not _問.match(句們[-1]):
        return (題, [])
    留, 去 = ([句們[0]], [])
    for i in range(1, len(句們) - 1):
        s = 句們[i]
        原 = _不動的動作(s)
        後 = ' '.join(句們[i + 1:])
        if 原 and (not _指回.search(後)) and (not _份.search(s)) and (not any((詞形.動詞原形(w) == 原 for w in re.findall('[a-z]+', 後)))):
            去.append(s)
        else:
            留.append(s)
    from 每句出事實 import _句向
    if 去 and all((_句向(s) & {'得', '失'} for s in 留[1:] if re.search('\\d', s))):
        return (' '.join(留 + [句們[-1]]), 去)
    return (題, [])
自測例 = [('Tom had 26 hats. He washed 8 hats. How many hats does Tom have now?', 1), ('Tom had 26 hats. He washed 8 hats. How many hats are left?', 0), ('Tom had 26 hats. He washed 8 hats. He sold them. How many hats does Tom have now?', 0), ('Tom had 26 hats. He washed 8 hats. How many hats did Tom wash?', 0), ('Tom had 26 hats. He sold 8 hats. How many hats does Tom have now?', 0), ('Tom had 26 eggs. He painted 8 eggs. He gave 3 painted eggs to Ann. How many eggs does Tom have now?', 0), ('The farm had 26 dogs. A vet examined 8 dogs in the yard. How many dogs does the farm have now?', 1), ('Tom had 26 hats. He washed 8 hats. He moved 5 hats to the hall. How many hats does Tom have now?', 0), ('Tom had 26 hats. He wiped down 8 hats. He gave away 5 hats. How many hats does Tom have now?', 1), ('Tom had 26 towels. He folded 8 towels. How many towels does Tom have now?', 1), ('Tom had 26 cranes. He folded 8 cranes. How many cranes does Tom have now?', 0), ('Tom had 26 hats. 8 of his hats got washed. How many hats does Tom have now?', 1), ('Tom had 26 hats. 8 hats were washed by his sister. How many hats does Tom have now?', 1), ('Tom had 26 hats. He gave 8 hats a wash. How many hats does Tom have now?', 1), ('Tom had 26 hats. He cleaned 8 of them with soap. How many hats does Tom own now?', 1), ('Tom had 26 hats. On Sunday morning, his older brother carefully washed 8 hats. How many hats does Tom have now?', 1), ('Tom had 26 hats. He gave 8 hats to a friend. How many hats does Tom have now?', 0), ('Tom had 26 hats. 8 of his hats got lost. How many hats does Tom have now?', 0), ('Tom had 26 hats. He washed 8 hats before selling them. How many hats does Tom have now?', 0), ('Tom had 26 hats. He bought 8 washed hats. How many hats does Tom have now?', 0), ('Tom had 26 hats. He found 8 hats at the car wash. How many hats does Tom have now?', 0), ('Tom had 26 hats. He got 8 washed hats from Ann. How many hats does Tom have now?', 0), ('Tom had 26 hats. He got 8 hats. How many hats does Tom have now?', 0), ('Tom had 26 hats. He got washed hats, 8 in all. How many hats does Tom have now?', 0), ('Everyone smiled. Leo, who visits the park often, starts with 23 apples. Later, 18 more apples are given to him. How many apples does Leo have now?', 0), ('Tom had 26 hats. He ruined 8 hats in the wash. How many hats does Tom have now?', 0), ('Tom had 26 books. He read 8 books and sold 3 books. How many books does Tom have now?', 0)]
if __name__ == '__main__':
    壞 = [q for q, n in 自測例 if len(照題(q)[1]) != n]
    print(f'不動句 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
