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
_一位 = '(?:[A-Z][a-z]+|(?:[Aa]n?|[Tt]he) [a-z]+)'
_問兩位 = re.compile(f'^How (?:many|much) .+? (?:do|did) (?P<甲>{_一位}) and (?P<乙>{_一位}) [a-z]+\\b')
_大家 = re.compile('(?i)\\b(?:they|them|their|others?|rest|remaining|each|every|all|both|total|altogether|together|combined|everyone|same|average|friends|he|she|it|his|her|its)\\b')

def _別人的事(句們: list) -> list:
    去冠 = lambda x: re.sub('(?i)^(?:an?|the) ', '', x)
    m = _問兩位.match(句們[-1])
    if not m or any((_大家.search(s) for s in 句們[:-1])):
        return []
    兩 = {去冠(m['甲']), 去冠(m['乙'])}
    出 = []
    for i, s in enumerate(句們[:-1]):
        t = re.match(f'^(?P<誰>{_一位}) (?P<動>[a-z]+) \\$?\\d[\\d,.]*(?: [a-z]+){{1,3}}(?: than (?P<比>{_一位}))?\\.$', s)
        if not t or 去冠(t['誰']) in 兩 or t['誰'] == 'There' or re.search('\\b(?:to|from|with|for|of|times|as|by|in|on|at)\\b', s):
            continue
        if not re.search(f"\\b{re.escape(去冠(t['誰']))}\\b", ' '.join(句們[:i] + 句們[i + 1:])):
            出.append(s)
    留 = ' '.join((s for s in 句們[:-1] if s not in 出))
    return 出 if all((re.search(f'\\b{re.escape(x)}\\b', 留) for x in 兩)) else []
_問有 = re.compile('^How many (?P<x>[a-z]+) (?:does|do) (?P<主>[A-Z][a-z]+) have(?: now| in total| in all| altogether)?\\?$')

def _放自己那裡(句們: list) -> list:
    import 詞形
    m, 表 = (_問有.match(句們[-1]), _載()['放自己那裡'])
    if not m:
        return []
    for i, s in enumerate(句們[:-1]):
        t = re.match(f"^(?P<誰>{m['主']}|He|She) (?P<v>[a-z]+) \\d+ (?:of (?:his|her|the|them) ?)?(?:{m['x']} )?(?:in|into|inside) (?:his|her) (?:[a-z]+ )?(?P<處>[a-z]+)\\.$", s)
        別 = ' '.join(句們[:i] + 句們[i + 1:])
        if t and 詞形.動詞原形(t['v']) in 表['動'] and (t['處'] in 表['處']) and (not re.search(f"\\b(?:from|out of|of|off) (?:his|her|the) (?:[a-z]+ )?{t['處']}\\b", 別)) and re.search(f"\\b{m['主']} (?:has|had) \\d+ {m['x']}\\b", 別):
            return [s]
    return []

def 照題(題: str):
    import 詞形
    import 題文正規
    句們 = 題文正規.切句(題)
    if (別 := (_別人的事(句們) or _放自己那裡(句們))):
        句們 = [s for s in 句們 if s not in 別]
        題, 去 = 照題(' '.join(句們))
        return (題, 別 + 去)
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
自測例 = [('Tom had 26 hats. He washed 8 hats. How many hats does Tom have now?', 1), ('Tom had 26 hats. He washed 8 hats. How many hats are left?', 0), ('Tom had 26 hats. He washed 8 hats. He sold them. How many hats does Tom have now?', 0), ('Tom had 26 hats. He washed 8 hats. How many hats did Tom wash?', 0), ('Tom had 26 hats. He sold 8 hats. How many hats does Tom have now?', 0), ('Tom had 26 eggs. He painted 8 eggs. He gave 3 painted eggs to Ann. How many eggs does Tom have now?', 0), ('The farm had 26 dogs. A vet examined 8 dogs in the yard. How many dogs does the farm have now?', 1), ('Tom had 26 hats. He washed 8 hats. He moved 5 hats to the hall. How many hats does Tom have now?', 0), ('Tom had 26 hats. He wiped down 8 hats. He gave away 5 hats. How many hats does Tom have now?', 1), ('Tom had 26 towels. He folded 8 towels. How many towels does Tom have now?', 1), ('Tom had 26 cranes. He folded 8 cranes. How many cranes does Tom have now?', 0), ('Tom had 26 hats. 8 of his hats got washed. How many hats does Tom have now?', 1), ('Tom had 26 hats. 8 hats were washed by his sister. How many hats does Tom have now?', 1), ('Tom had 26 hats. He gave 8 hats a wash. How many hats does Tom have now?', 1), ('Tom had 26 hats. He cleaned 8 of them with soap. How many hats does Tom own now?', 1), ('Tom had 26 hats. On Sunday morning, his older brother carefully washed 8 hats. How many hats does Tom have now?', 1), ('Tom had 26 hats. He gave 8 hats to a friend. How many hats does Tom have now?', 0), ('Tom had 26 hats. 8 of his hats got lost. How many hats does Tom have now?', 0), ('Tom had 26 hats. He washed 8 hats before selling them. How many hats does Tom have now?', 0), ('Tom had 26 hats. He bought 8 washed hats. How many hats does Tom have now?', 0), ('Tom had 26 hats. He found 8 hats at the car wash. How many hats does Tom have now?', 0), ('Tom had 26 hats. He got 8 washed hats from Ann. How many hats does Tom have now?', 0), ('Tom had 26 hats. He got 8 hats. How many hats does Tom have now?', 0), ('Tom had 26 hats. He got washed hats, 8 in all. How many hats does Tom have now?', 0), ('Everyone smiled. Leo, who visits the park often, starts with 23 apples. Later, 18 more apples are given to him. How many apples does Leo have now?', 0), ('Tom had 26 hats. He ruined 8 hats in the wash. How many hats does Tom have now?', 0), ('Tom had 26 books. He read 8 books and sold 3 books. How many books does Tom have now?', 0), ('Amy saved 12 dollars. Ben saved 30 dollars. Cal saved 18 dollars. How many dollars did Amy and Ben save altogether?', 1), ('A cat has 9 lives. A dog has 3 less lives than a cat. A mouse has 7 more lives than a dog. How many lives do the cat and the dog have altogether?', 1), ('Amy saved 12 dollars. Cal saved 18 dollars. Ben saved 5 more dollars than Cal. How many dollars did Amy and Ben save altogether?', 0), ('Amy saved 12 dollars. Ben saved 30 dollars. Cal gave 18 dollars to Ben. How many dollars do Amy and Ben have altogether?', 0), ('Amy saved 12 dollars. Cal saved 18 dollars. Together they saved 60 dollars with Ben. How many dollars did Amy and Ben save altogether?', 0)]
if __name__ == '__main__':
    壞 = [q for q, n in 自測例 if len(照題(q)[1]) != n]
    print(f'不動句 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
