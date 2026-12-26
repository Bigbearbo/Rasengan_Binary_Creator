# -*- coding: utf-8 -*-
import json
import pathlib
import re
import 單位換算
import 答案單位
import 題文正規
_表 = json.loads(pathlib.Path(__file__).with_name('問什麼.json').read_text(encoding='utf-8'))
_令 = re.compile("(?i)^(?:please )?(?:find|calculate|determine|compute|give|what(?:'s| is| are| was| were| will be)) ")
_維 = {'長度': '長', '容量': '容', '重量': '重量', '時間': '時間', '貨幣': '錢'}
_縮 = {'m': 'meter', 'L': 'liter', 'l': 'liter', 'g': 'gram', 'h': 'hour', 's': 'second'}
_帳戶 = '(?i)\\b(?:accounts?|balance|bank|deposits?|deposited|withdraws?|withdrew)\\b'
_撞名 = {'second', 'in', 'yard', 'yards', 'foot'}
_不是物 = {'time', 'row', 'day', 'percent', "o'clock"}

def _數字式():
    import 數詞
    return '\\d[\\d,.]*|' + '|'.join(sorted(數詞.整數詞(), key=len, reverse=True))

def _拆(題):
    題 = re.sub('[’‘]', "'", 題).strip()
    句 = 題文正規.切句(題, '縮寫合併')
    if not 句:
        return ('', '')
    問 = 句[-1].strip()
    return (題[:題.rfind(問)].strip(), 問) if '?' in 問 or _令.match(問) else (題, '')

def _數的物(身):
    數 = f'(?:{_數字式()})'
    出 = set()
    for m in re.finditer(f"(?i)(?<![\\w.$/]){數} ((?:[a-z][a-z'-]*[ ,.;?]?\\s*){{1,4}})", 身):
        for w in re.findall("[a-z][a-z'-]*[,.;?]?", m[1].lower()):
            字 = w.rstrip(',.;?')
            if 字 in 答案單位._停 or 字 in ('more', 'fewer', 'less'):
                break
            單 = 答案單位._單(字)
            if 單 in _不是物 or (單 != 'cup' and (u := 單位換算.單位(字)) and any((k in u.dim for k in _維))):
                break
            if 單 != 字 or 字 in ('people', 'children', 'sheep', 'fish'):
                出.add(單)
                break
            if w != 字:
                break
    return 出

def 照題(題):
    身, 問 = _拆(題)
    if not 問 or '?' in 身 or (not _令.match(問)):
        return 題
    字 = re.findall("[A-Za-z][A-Za-z'-]*|\\S", _令.sub('', 問).rstrip(' ?.'))
    if len(字) >= 3 and [w.lower() for w in 字[-2:]] == ['in', 'dollars']:
        字 = 字[:-2]
    時 = set()
    if 字 and 字[-1].lower() == 'now':
        時.add('現在')
        字 = 字[:-1]
    頭 = 字[-1].lower() if 字 else ''
    if 頭 not in _表['個數'] and 頭 not in _表['錢帳']:
        return 題
    誰, 種, 合 = (None, [], False)
    if len(字) > 3 and 字[1] == 'and' and re.fullmatch('[A-Z][a-z]+', 字[0]) and re.fullmatch("[A-Z][a-z]+'s", 字[2]):
        字 = [f'{字[0]} and {字[2]}'] + 字[3:]
    for i, w in enumerate(字[:-1]):
        l = w.lower()
        if i == 0 and l in ('the', 'her', 'his', 'its', 'their'):
            誰 = l
        elif i == 0 and re.fullmatch("(?:[A-Z][a-z]+ and )?[A-Z][a-z]+'s", w) and (w not in ("Today's", "Yesterday's", "Tomorrow's")):
            誰 = w[:-2]
        elif i == 1 and 誰 == 'the' and re.fullmatch("[a-z]+'s", w) and re.search(f'(?i)\\b(?:an?|the) {w[:-2]}\\b', 身):
            誰 = 'the ' + w[:-2]
        elif l in _表['現在']:
            時.add('現在')
        elif l in _表['起初']:
            時.add('起初')
        elif l in _表['合起來']:
            合 = True
        elif re.search(f'(?i)\\d [a-z]*\\s?{re.escape(l)} [a-z]+s\\b|\\d {re.escape(l)}\\b', 身):
            種.append(l)
        else:
            return 題
    if not 誰 or len(時) > 1 or len(種) > 1 or (合 and '起初' in 時) or (合 != (誰 == 'their' or ' and ' in 誰)):
        return 題
    if 頭 in _表['錢帳']:
        if 頭 == 'amount' and _數的物(身):
            return 題
        if 誰 == 'the' or 種 or _用過(身)['錢'] != {'dollar'} or re.search(_帳戶, 身):
            return 題
        物 = 'How much money'
    else:
        物們 = _數的物(身) - set(種)
        if len(物們) != 1:
            return 題
        物 = ' '.join(['How many'] + 種 + [答案單位._複(next(iter(物們)))])
    if 誰 == 'the':
        if '起初' in 時 or not (時 or 種):
            return 題
        新 = f"{物} are there{(' now' if 時 else '')}?"
    else:
        主 = {'her': 'she', 'his': 'he', 'its': 'it', 'their': 'they'}.get(誰, 誰)
        助 = 'did' if '起初' in 時 else 'do' if 主 == 'they' or ' and ' in 主 else 'does'
        新 = f"{物} {助} {主} have{(' at first' if '起初' in 時 else '')}{(' in total now' if 合 and '現在' in 時 else ' altogether' if 合 else ' now' if '現在' in 時 else '')}?"
    return f'{身} {新}'

def _用過(文):
    出 = {k: set() for k in ('長', '容', '重量', '時間', '錢', '面積', '體積')}
    if '$' in 文:
        出['錢'].add('dollar')
    for m in re.finditer("(?i)(?<![A-Za-z'])(square |cubic )?([A-Za-z]+)([²³])?(?![A-Za-z'])", 文):
        w = m[2]
        前 = 文[:m.start()]
        if w in _縮:
            if not re.search('\\d\\s*$|/$', 前):
                continue
            w = _縮[w]
        u = 單位換算.單位(w)
        維 = next((v for k, v in _維.items() if u and k in u.dim), None)
        if not 維 or (w.lower() in _撞名 and (not re.search(f'(?i)(?:{_數字式()})[ -]*$|/$|\\bper $', 前))):
            continue
        名 = u.english[0]
        出[維].add(名)
        次 = (m[1] or '').strip().lower() or {'²': 'square', '³': 'cubic'}.get(m[3])
        if 次 and 維 == '長':
            出['面積' if 次 == 'square' else '體積'].add(名)
    return 出

def _一(集, 前=''):
    return 前 + 答案單位._複(next(iter(集))) if len(集) == 1 else None

def 單位(題):
    身, 問 = _拆(題)
    if not 問:
        return None
    if (平常 := 照題(題)) != 題:
        return 答案單位.問句單位(平常)['單位']
    q = 問.lower()
    字 = re.findall('[a-z]+', q)
    用 = _用過(身 + ' ' + 問)
    鐘 = bool(re.search('(?i)\\d:\\d\\d|\\d ?[ap]\\.?m\\b', 題))
    if re.search('\\b(?:times|percent|percentage|ratio|fraction)\\b|%', q):
        return None
    m = re.search('\\bnumber of ([a-z]+s)\\b', q)
    if m:
        return m[1]
    if re.search('\\bhow many (?:are|were|did|do|does|get|got|will|can|have|has|play|remain|stay|belong|left)\\b', q):
        return _一(_數的物(身))
    if re.search('\\bhow long\\b', q):
        if set(字) & set(_表['花時間']):
            return None if 鐘 else _一(用['時間'])
        return None if 用['時間'] else _一(用['長'])
    m = re.search('\\bhow much ([a-z]+)\\b', q)
    if m and m[1] not in 答案單位._停 and (m[1] not in ('money', 'time', 'longer', 'taller', 'farther', 'further', 'older', 'bigger', 'larger')):
        return _一(用['容'] | 用['重量']) if re.search(f'(?i)\\b{m[1]}\\b', 身) else None
    if re.search('\\bhow far\\b', q):
        return _一(用['長'])
    種 = {k for k, v in _表['量'].items() if set(字) & set(v)}
    if '面積' in 種 or '體積' in 種:
        種 -= {'長'}
    if len(種) != 1 or re.search('\\b(?:times|percent|percentage|ratio|fraction|how many)\\b', q):
        return None
    種 = 種.pop()
    if 種 == '面積':
        return _一(用['長'], 'square ')
    if 種 == '體積':
        return None if 用['容'] and 用['長'] else _一(用['容']) or _一(用['長'], 'cubic ')
    if 種 == '速度':
        return None if 鐘 or len(用['長']) != 1 or len(用['時間']) != 1 else f"{_一(用['長'])} per {next(iter(用['時間']))}"
    if 種 == '得分':
        return 'points' if _數的物(身) == {'point'} else None
    return _一(用[種])

def _自測():
    壞 = 0
    for 題, 期 in (('Ben had 27 tokens. Ada gave him 6. Find Ben’s final count.', 'How many tokens does Ben have now?'), ('Ada has 24 books. Ben has 3 more. Find their combined count.', 'How many books do they have altogether?'), ('A shop has 98 items. It sells 5 items. What is its remaining inventory?', 'How many items does it have now?'), ('Ada gives away 5 coins. She has 20 coins now. Find her original count.', 'How many coins did she have at first?'), ('A box has 13 gold coins and 8 silver coins. 3 gold coins are removed. Find the gold count now.', 'How many gold coins are there now?'), ('Ada has 24 dollars. She spends 5 dollars. Find her current balance in dollars.', 'How much money does she have now?'), ("A library has 340 books. It lends 45 books. Find the library's current inventory.", 'How many books does the library have now?'), ("Ada has 8 coins. Ben has 5 coins. Ben gives away 3 coins. What is Ada and Ben's current combined count?", 'How many coins do Ada and Ben have in total now?'), ('Ada has 8 coins. Ben has 5 coins. Ben gives away 3 coins. Find their original combined count.', None), ('7 boxes contain 26 pens each. Find the total count.', None), ('Ada has 5 pens and 3 books. Find her final count.', None), ("Yesterday she had 7 more coins than today. She has 14 coins today. Find yesterday's count.", None), ('A machine fills 14 bottles per minute. It rejects 4 bottles. Find the accepted count.', None), ('Ada has 24 coins. She counts 5 coins. What is the count?', None)):
        得 = 照題(題)
        if 得 != (題 if 期 is None else re.sub('’', "'", 題)[:re.sub('’', "'", 題).rfind('. ') + 1] + ' ' + 期):
            壞 += 1
            print('壞', 題, '→', 得)
    for 題, 期 in (('A square pond has sides of 3 m. What is its area?', 'square meters'), ('A circle has an area of 78.5 square centimeters. What is its radius?', 'centimeters'), ('A box is 20 cm long, 10 cm wide and 15 cm high. Find its volume.', 'cubic centimeters'), ('A cyclist travels 30 km at 10 km/h. How long does the journey take?', 'hours'), ('A cyclist rides 48 km in 3 hours. What is the speed?', 'kilometers per hour'), ('Of 72 cards, five eighths are red. How many are red?', 'cards'), ('A tank holds 100 liters of water. It loses 25 liters. How much water remains?', 'liters'), ('A pupil scores 12 points and 18 points. What is the average score?', 'points'), ('A rope is 3 m long. A piece of 40 cm is cut off. What is the remaining length?', None), ('A yard is 12 m long and 8 m wide. What is its perimeter?', 'meters'), ('A train leaves at 9:35 AM and arrives at 11:05 AM. How long does the trip take?', None), ('There are 5 boxes and 20 pens. How many are left?', None), ('Tom drives 60 km in 2 hours. How long was the trip?', None), ('There are 5 red apples and 15 green apples. What percentage of the total number of apples are red?', None), ('A box is 10 cm wide and holds 2 liters. What is its volume?', None), ('Tom has 5 pens in the second box. How long does it take?', None)):
        if 單位(題) != 期:
            壞 += 1
            print('壞', 題, '→', 單位(題), '期', 期)
    print('問什麼 自測 30 題，壞', 壞)
    return 壞
if __name__ == '__main__':
    raise SystemExit(bool(_自測()))
