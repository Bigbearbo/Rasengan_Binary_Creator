# -*- coding: utf-8 -*-
import re
import 數詞
import 詞形
_幾分 = {'a third': '1/3', 'one third': '1/3', 'one-third': '1/3', 'a quarter': '1/4', 'one fourth': '1/4', 'one-fourth': '1/4'}
_倍 = {**{w: str(v) for w, v in 數詞.倍數詞.items()}, **_幾分}
_句 = re.compile('^(?P<甲>(?:[A-Z][a-z]+|(?:Her|His|The|My|Their) [a-z]+)) (?P<動>[a-z]+) (?P<前>\\$?)(?P<數>\\d+(?:\\.\\d+)?)(?: (?P<單>[a-z]+))?(?:, which (?:is|was)|\\. (?:This|That|It) (?:is|was)|\\. (?P=甲) (?P=動)) (?:(?P<倍>' + '|'.join(sorted(_倍, key=len, reverse=True)) + '|\\d+(?:\\.\\d+)? times) as (?:many|much|far|long)(?: (?P<單二>[a-z]+))? as|(?P<差前>\\$?)(?P<差>\\d+(?:\\.\\d+)?)(?: (?P<差單>[a-z]+))? (?P<向>more|fewer|less|farther|further|longer)(?: (?P<單三>[a-z]+))? than) (?P<乙>(?:[A-Z][a-z]+|(?:her|his|the|my|their) [a-z]+))(?: (?P<動二>[a-z]+))?\\.$')

def _原(w: str) -> str:
    return 詞形.動詞原形(w) or 詞形.幹(w) or w

def 照題(題: str) -> str:
    新 = _換(題)
    if 新 == 題:
        return 題
    import 句子成分
    import 題文正規
    m = _句.match(' '.join(題文正規.切句(題)[:-1]))
    名 = {'Ann': m['甲'], 'Ben': m['乙']} if m else {}
    if not 名 or not all((x.isalpha() and x[:1].isupper() and 句子成分.是人名(x) for x in 名.values())):
        return 新
    return re.sub('\\b(?:Ann|Ben)\\b', lambda x: 名[x[0]], 新)

def _換(題: str) -> str:
    if ' than ' not in 題 and ' as ' not in 題:
        return 題
    import 題文正規
    *前, 問 = 題文正規.切句(題)
    m = _句.match(' '.join(前))
    if not m or re.search('\\d', 問):
        return 題
    單 = m['單'] or ('dollars' if m['前'] else '')
    助 = {'do', 'does', 'did', 'will', 'have', 'has', 'had', 'be', 'is', 'was'}
    if not 單 or any((x and x != 單 for x in (m['單二'], m['差單'], m['單三']))) or (bool(m['差前']) and (not m['前'])) or (m['動二'] and m['動二'] not in 助 and (_原(m['動二']) != _原(m['動']))):
        return 題
    甲, 乙 = (m['甲'], m['乙'])
    時 = 單 in ('hours', 'minutes', 'days', 'weeks', 'months', 'years', 'seconds')
    if (多 := re.match('How (?:many|much) (?:more|farther|further|longer)(?: (?P<單>[a-z]+))? (?:did|do|does|have|has) (?P<誰>.+?) (?P<動>[a-z]+) than (?P<比>.+?)(?: (?:did|does|do|has|had))?\\?$', 問)) and m['倍'] and (not m['倍'].startswith(('half', 'a ', 'one'))):
        if 多['單'] in (None, 單) and _原(多['動']) == _原(m['動']) and ((多['誰'].lower(), 多['比'].lower()) == (甲.lower(), 乙.lower())):
            物 = 'marbles' if 時 else 單
            return f"Ann has {m['數']} {物}. Ann has {_倍.get(m['倍']) or m['倍'].split()[0]} times as many {物} as Ben. How many more {物} does Ann have than Ben?"
        return 題
    q = re.match('How (?P<問>many|much|far|long)(?: (?P<單>[a-z]+))? (?:did|do|does|have|has) (?P<誰>.+?) (?P<動>[a-z]+)(?P<尾>(?: (?:in all|in total|altogether|together|combined))?)\\?$', 問)
    if not q or q['單'] not in (None, 單, 'money', 'time') or _原(q['動']) != _原(m['動']):
        return 題
    if q['問'] == 'long' and (not 時) or (q['問'] == 'far' and 時) or (q['問'] == 'many' and (not q['單'])):
        return 題
    誰 = re.sub('^the two(?: of them| [a-z]+)?$|^both of them$|^the (?:boys|girls|children|friends)$', 'they', q['誰'])
    兩個 = 誰 == 'they' and (q['尾'] or 'both' in 問 or 'two' in 問) or {x.lower() for x in 誰.split(' and ')} == {甲.lower(), 乙.lower()}
    if 兩個:
        問誰 = 'do Ann and Ben have in all'
    elif 誰.lower() == 乙.lower() and (not q['尾']):
        問誰 = 'does Ben have'
    else:
        return 題
    物 = 'marbles' if 時 else 單
    if m['倍']:
        倍 = _倍.get(m['倍']) or m['倍'].split()[0]
        比 = f'Ben has {倍[2:]} times as many {物} as Ann.' if 倍.startswith('1/') else f'Ann has {倍} times as many {物} as Ben.'
    else:
        比 = f"Ben has {m['差']} {('more' if m['向'] in ('fewer', 'less') else 'fewer')} {物} than Ann."
    return f"Ann has {m['數']} {物}. {比} How many {物} {問誰}?"
