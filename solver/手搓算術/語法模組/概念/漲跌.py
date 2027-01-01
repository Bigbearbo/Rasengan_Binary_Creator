# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
我 = '漲跌'
加上去的 = ('稅', '小費', '手續費', '運費')
_成 = '⟨(?P<成>\\d+)⟩'
_錢 = '(?:\\$ ?(?P<元>\\d+(?:\\.\\d+)?)|(?P<元二>\\d+(?:\\.\\d+)?)[- ]dollars?\\b)'
_數 = re.compile(f'(?i){_錢}|{_成}|(?P<數>(?<![\\d.⟨])\\d+(?:\\.\\d+)?\\b)')
_那年 = re.compile('(?i),? (?:in |during |over )?(?:(?:the )?(?:1|one|first|second|next) (?P<時>[a-z]+)|the next)\\b(?=,| and| but|[.])')

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: '(?:' + '|'.join(v) + ')' for k, v in 載入.表('概念/漲跌.json').items() if k != '說明'}

def _是時間(w: str) -> bool:
    import 單位換算
    return bool((u := 單位換算.單位(w)) and u.dim.endswith('時間'))

def _有(格: str, 文: str, 前: str='\\b', 後: str='\\b'):
    return re.search(f'(?i){前}{字表()[格]}{後}', 文)

def 是賣家(字: str) -> bool:
    return bool(re.fullmatch(f"(?i){字表()['賣家']}s?", 字))

def 挑一張券(句: str) -> bool:
    return bool(_有('用一張券', 句, '^', ''))

def 是降的名字(w: str) -> bool:
    return _叫什麼(w) == '降'

def 是折扣(句: str) -> bool:
    return bool(re.search(f"(?i)(?:%|percent) {字表()['降在後']}\\b", str(句)))

def _段們(文: str) -> list:
    文 = re.sub('(?i)(^|(?<=[.] ))before ([a-z]+ing [^,]+), ([^.]+)\\.', lambda m: f'{m[3][:1].upper()}{m[3][1:]}, then {m[2]}.', 文)
    文 = re.sub('(?i)(^|(?<=[.] ))after ([a-z]+ing [^,]+), ', '\\2, then ', 文)
    出 = []
    for 塊 in re.split('(?i)(?<=[a-z%\\d⟩])\\. |, then |,? followed by |,? (?:and|but)(?: then| later| subsequently)? |,? before (?=an? (?:\\$ ?\\d+ |⟨\\d+⟩ )[a-z ]*(?:is|are) )|,? before (?=an? ⟨\\d+⟩ )|, (?!including\\b|which includes?\\b)| before (?=[a-z]+ing\\b)|(?<!pays)(?<!paid)(?<!pay)(?<!it) (?=(?:with|using|less|minus|plus) (?:an? )?(?:⟨|\\$ ?\\d|\\d[\\d.]*[- ]dollar))', 文.rstrip('. ')):
        if 出 and (not _數.search(出[-1])) and (not _有('翻倍', 出[-1])):
            出[-1] = f'{出[-1]} ; {塊}'
        else:
            出.append(塊)
    return 出

def _說的是稅(前: str) -> bool:
    return bool(re.search(f"(?i)\\b{字表()['只加在上面']}(?: rate)? (?:on|for) (?:the|its|that) [a-z -]+? (?:is|was|of|at) ?$", 前))

def _往(段: str, 位: int, 尾: int) -> str:
    import 價錢說法 as 價
    前, 後 = (段[:位], 段[尾:])
    for 格, 往 in (('降在後', '降'), ('升在後', '升')):
        if _有(格, 後, '^[ -]'):
            return 往
    for 格, 往 in (('降在前', '降'), ('升在前', '升')):
        if _有(格, 前, '\\b', '(?: of| is| at| equal to)? ?$'):
            return 往
    清 = re.sub('(?i)\\b(?:the|its|this|that) (?:marked[- ]?(?:up|down)|discounted|reduced|increased|raised|lowered|higher|lower) (?:price|cost|value|bill|amount)\\b', 'the price', re.sub('⟨\\d+⟩', ' ', 前 + ' ' + 後))
    return {'漲': '升', '跌': '降'}.get(價.往(清), '')

def _求幾成(文: str):
    if _有('問佔原來幾成', 文):
        return ('佔幾成', '')
    if _有('問變了幾成', 文):
        import 價錢說法
        名 = [x for w in re.findall('[a-z-]+', 文.lower()) if (x := _叫什麼(w)) in ('升', '降')] or [{'漲': '升', '跌': '降'}.get(價錢說法.往(文), '')]
        return ('變幾成', 名[0])
    return None

def _求(文: str):
    if _有('問找', 文):
        return ('找', '')
    if _有('問賠', 文) and (not _有('問賺', 文)):
        return ('賠', '')
    if _有('問賺', 文):
        return ('賺', '')
    if re.search('(?i)\\b(?:how much|how many dollars) (?:more|less|higher|lower|cheaper)\\b', 文) and _有('比的是別樣', 文):
        return None
    if (m := re.search('(?i)\\b(?:how (?:much|many dollars|large|big) (?:is|was) the (?:discount|markup|reduction|increase)|(?:discount|markup|reduction) amount|amount of the (?:discount|markup|reduction)|net (?P<升>increase|gain)|net (?P<降>decrease|loss)|how (?:much|many dollars) (?:(?P<升三>more|higher|greater)|(?P<降三>less|cheaper|lower))|by how (?:much|many [a-z]+) (?:is|was) [^?]*?(?:(?P<升四>higher|above|more|greater)|(?P<降四>lower|below|less|cheaper))|(?:is|was) [^?]*?(?:(?P<升五>higher|more|greater)|(?P<降六>lower|less|cheaper))[^?]*\\bby how much|(?:by )?how (?:much|many [a-z]+) did [^?]*?(?:(?P<升二>rise|increase|grow|go up)|(?P<降二>fall|drop|decrease|shrink|go down))|(?P<降五>saved?|saves|taken off))\\b', 文)):
        return ('差', next((k[0] for k, v in m.groupdict().items() if v), ''))
    哪 = 問哪次(文)
    if 哪 and 哪[0] == '本身' and re.search('(?i)\\bhow (?:much|many dollars)\\b', 文):
        return ('差', 哪[1] if 哪[1] in ('升', '降') else '')
    if _有('問原', 文) and (not (哪 and 哪[0] == '後')):
        return ('原', '')
    if 哪:
        return ('差', 哪[1] if 哪[1] in ('升', '降') else '') if 哪[0] == '本身' else ('後', '')
    return ('後', '') if _有('問後', 文) and (not re.search('(?i)\\b(?:than|below|above|difference|compared?)\\b', 文)) else None

def _叫什麼(w: str) -> str:
    for 格, 叫 in (('稅的字', '稅'), ('小費的字', '小費'), ('只加在上面', '手續費'), ('運費', '運費'), ('降的名字', '降'), ('升的名字', '升')):
        if re.fullmatch(f'(?i){字表()[格]}s?', w):
            return 叫
    return '變' if re.fullmatch(f"(?i){字表()['變的名字']}s?", w) else ''

def 沒說幾(文: str) -> list:
    return [樣 for 段 in re.split('(?i),? (?:and|but)(?: then| later)? |, then |, |(?<=[a-z])\\. ', 文.rstrip('. ')) if not _數.search(段) and '%' not in 段 for 樣, 格 in (('降', '打折沒說幾'), ('加', '加錢沒說幾')) if _有(格, 段)]

def 問哪次(文: str) -> tuple:
    第次 = {'first': '1', 'second': '2', 'third': '3', 'last': '-1', 'final': '-1'}
    文 = re.sub('(?i) (?:alone|by itself|itself|only)(?=\\?$)', '', 文)
    樣 = f"(?:(?P<第>{字表()['第幾次']}) )?(?P<字>(?:[a-z-]+ )?[a-z-]+?)"
    if (m := re.search(f'(?i)\\bafter (?:both|all|the two|all of|both of)(?: the)? (?P<字>[a-z]+?)s\\b|\\bafter (?:both )?(?:the |an? )?(?P<字二>[a-z]+) and (?:the |an? )?[a-z ]+(?=[,?])', 文)):
        叫 = _叫什麼(m['字'] or m['字二'])
        return ('後', 叫, '全') if 叫 in ('升', '降', '變') and (not re.search(f"(?i)\\band (?:the |an? )?{字表()['只加在上面']}(?=[,?])", m[0] + 文[m.end():m.end() + 1])) else ()
    if re.search(f"(?i)\\b(?:after|with|including|without) (?:(?:the|an?|both|all) )*[a-z -]+? and (?:the |an? )?{字表()['只加在上面']}", 文):
        return ()
    if (m := re.search(f'(?i)\\bhow (?:much|many dollars) (?:is|are|was|were) taken off by (?:the |his |her )?{樣}(?=\\?)', 文)):
        if (叫 := (_叫什麼(m['字']) or _叫什麼(m['字'].split()[-1]))):
            return ('本身', 叫, 第次.get((m['第'] or '').lower(), ''))
    if (m := re.search(f'(?i)\\bhow (?:much|many) (?:money |dollars )?(?:(?:does|did|do|will) (?:the |his |her |their )?(?:(?!the\\b)(?P<修>[a-z]+) )?(?P<字>[a-z]+) (?:save|take off|knock off|cut|reduce|add|come to|amount to|cost)|(?:is|was) (?:the |his |her |their )(?P<修二>[a-z]+) (?P<字二>[a-z]+)(?: in dollars| worth)?\\?)', 文)):
        字 = (m['字'] or m['字二']).lower()
        修, 叫 = ((m['修'] or m['修二'] or 字).lower(), _叫什麼(字))
        if 叫 and 修 not in ('total', 'whole', 'overall') and (not (_叫什麼(f'{修} {字}') and 叫 in ('稅', '手續費', '運費'))):
            第 = 第次.get(修)
            return ('本身', 叫, 第 or f'叫{_幹(修)}')
    if (m := re.search('(?i)\\bhow (?:much|many dollars) did (?:the |its )?(?:price|cost|value) (?P<字>[a-z]+) (?:in|on|during) (?:the )?(?P<時>[a-z]+)\\?', 文)) and _叫什麼(m['字']) in ('升', '降'):
        return ('本身', _叫什麼(m['字']), f"叫{_幹(m['時'])}")
    for 格, 式 in (('後', f'(?i)\\bafter (?:the |its |this |that )?{樣}(?=(?: (?:is|was|has been) (?:applied|added|taken off|used|taken|given))?(?:[?,.]| but\\b| and before\\b|$))'), ('前', f'(?i)\\b(?:before|without|excluding) (?:the |any |its )?(?:adding |applying )?(?:the )?{樣}(?=(?: (?:is|was) (?:applied|added|taken off|used|taken|given))?(?:[?,.]|$))'), ('本身', f"(?i)\\bhow (?:much|many dollars|large|big) (?:is|was|are) (?:the |his |her |their )?{樣}(?=(?: (?:in dollars|amount|worth))?\\?)|\\bwhat (?:is|was) the (?:dollar )?(?:amount of (?:the )?)?{樣.replace('<第>', '<第二>').replace('<字>', '<字二>')}(?=(?: (?:in dollars|amount))?\\?)"), ('本身', f'(?i)\\bhow much (?P<第>)(?P<字>[a-z]+(?: tax)?) (?:is|was|does|did|do|must|will|should) [a-z ]*\\b(?:paid|pays?|added|charged|owed?|leaves?|gives?|taken off)\\b')):
        if (m := re.search(式, 文)):
            d = m.groupdict()
            第, 字 = (d['第'] or d.get('第二') or '', d['字'] or d.get('字二') or '')
            if len(字.split()) == 2 and (not _叫什麼(字)) and (_叫什麼(字.split()[1]) in ('升', '降')):
                return (格, _叫什麼(字.split()[1]), 第次.get(第.lower()) or f'叫{_幹(字.split()[0])}')
            樣們 = [x for x in (_叫什麼(字), _叫什麼(字.split()[-1])) if x]
            if 樣們:
                return (格, 樣們[0], 第次.get(第.lower(), '全' if 字.lower().endswith('s') else ''))
    return ('後', '降', '-1') if re.search(f'(?i)\\b(?:discounted|reduced|marked-down) price\\b', 文) and re.search('(?i)\\btax\\b', 文) is None else ()

def _那次(值們: list, k: int, 哪: dict) -> tuple:
    值 = {'後': 值們[k + 1], '前': 值們[k], '本身': abs(值們[k + 1] - 值們[k])}[哪['格']]
    if min(值們) <= 0:
        raise _不會('變成零或負的')
    return (值, f"第 {k + 1} 次{哪['格']}：{' → '.join(map(str, 值們))}")

def _是哪次(變們: list, 哪: dict) -> int:
    合 = [k for k, d in enumerate(變們) if 哪['哪樣'] in (d['哪樣'], '變') or (哪['哪樣'] == d['往'] and (not d['哪樣']))]
    if 哪['第幾'].startswith('叫'):
        合 = [k for k in 合 if 哪['第幾'][1:] in 變們[k].get('說', '').split()] or (合 if len(合) == 1 else [])
    if 哪['第幾'].startswith('幾'):
        合 = [k for k in 合 if 變們[k]['種'] == '成' and 變們[k]['幾'] == 哪['第幾'][1:]]
    if 哪['第幾'] == '全' and 哪['格'] != '本身' and 合:
        return 合[0 if 哪['格'] == '前' else -1]
    if 哪['第幾'] not in ('', '全') and 哪['第幾'][0] not in '叫幾':
        n = int(哪['第幾'])
        合 = 合[n:] if n < 0 else 合[n - 1:n]
    if len(合) != 1:
        raise _不會('問的是哪一次，看不出來' if 合 else '問的那一次，題目沒說')
    return 合[0]
_存領往哪 = {'逐筆拿出': '降', '逐筆放入': '升', '合計拿出': '降', '合計放入': '升'}

def _幾筆(段: str, 們: list) -> str:
    from 接基本行 import 基本行
    from 詞形 import 動詞原形
    from 基本.查 import 用處的字, 動作是
    import 螺旋語 as 語
    import 載入
    行 = list(基本行(段))
    數 = list(語.取欄(行, '數'))
    if len(數) != 2 or [n['值'] for n in 數] != [們[0]['數'], 們[1]['元'] or 們[1]['元二']]:
        return ''
    名 = {x['號']: x['原形'] for x in 語.取欄(行, '詞')}
    事 = 名.get(數[0]['跟'], '')
    if 名.get(數[1]['跟']) != 'dollar' or set(名) - {d['跟'] for d in 數} - {a['誰'] for a in 語.取欄(行, '角') if a['角色'] == '主'}:
        return ''
    向 = 載入.表('前後帳.json')['名詞事件'].get(事)
    做 = 載入.表('概念/事件說成名詞.json')['名詞'].get(事, {}).get('做')
    if 做 and 做 in 動作是('付錢', '買'):
        向 = '失'
    elif 做 and 做 in 動作是('賣'):
        向 = '得'
    if 向 not in ('得', '失'):
        return ''
    頭 = 段[:們[0].start()].strip()
    中 = 段[們[0].end():們[1].start()].strip().split()
    尾 = 段[們[1].end():].strip().lower()
    動們 = list(語.取欄(行, '動'))
    if len(中) != 2 or 中[-1].lower() != 'of' or len(動們) > 1 or any((v['情形'] != '發生' for v in 動們)):
        return ''
    if 動們 and 動們[0]['原形'] in 動作是('收到') and 做 and (做 in 動作是('付錢')):
        向 = '得'
    elif 動們 and 動們[0]['原形'] != 'make':
        return ''
    if 頭:
        if not 動們 or not 頭.endswith(動們[0]['原字']) or 頭.count(' ') > 1:
            return ''
        if ' ' in 頭 and (not any((a['角色'] == '主' for a in 語.取欄(行, '角')))):
            return ''
    elif 動們:
        前, _, 末 = 尾.rpartition(' ')
        口徑, _, 助 = 前.rpartition(' ')
        if 末 != 動們[0]['原字'].lower() or 動詞原形(助) != 'be':
            return ''
        尾 = 口徑
    類 = {v['哪種'] for v in 語.取欄(行, '用處')}
    每 = '每一個' in 類 and 尾 in 用處的字('每一個')
    from 基本.換寫 import 夾在中間的合計
    合 = '合起來' in 類 and (尾 in 用處的字('合起來') or any((段[i:k].lower() == 尾 for i, k, _ in 夾在中間的合計(段.lower()))))
    共 = any((a['角色'] == '共' for a in 語.取欄(行, '角')))
    合 = 合 or (共 and '全部' in 類 and 尾.startswith('in ') and (尾[3:] in 用處的字('全部'))) or 尾 == 'combined'
    if not 每 and (not 合):
        return ''
    return ('逐筆' if 每 else '合計') + ('放入' if 向 == '得' else '拿出')

def 逐筆存領(句: str) -> bool:
    import 螺旋語 as 語
    return any((v['哪樣'] in _存領往哪 for v in 語.取欄(讀(句), '漲跌')))

def 讀(句: str, 底=None) -> list:
    import 拔問
    import 先算再問
    import 螺旋語 as 語
    from . import 價錢是誰的, 塗掉幾成, 退和減
    塗, 成們 = 塗掉幾成.塗(句, 底)
    if (選 := _有('用一張券', 句, '^', '')):
        return [語.行('這次說的', '折券擇優', str(選.start()))]
    號 = iter(range(len(成們)))
    文 = re.sub(塗掉幾成.記號, lambda m: f'⟨{next(號)}⟩', ' '.join(先算再問.句們(塗)))
    文 = re.sub('(?i),? (?:since|because|as) [^.]*\\.$', '.', 文) if len(成們) > 1 and re.search('(?i)\\b(?:since|because) [^.]*\\bfrom ⟨\\d+⟩ to ⟨\\d+⟩\\.$', 文) else 文
    文, 找 = (_那年.sub(lambda m: '' if not m['時'] or _是時間(m['時']) else m[0], re.sub('[’‘]', "'", 文)), _找位(句, 底))
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        文 = re.sub('(?i) off the (?:\\$ ?\\d+(?:\\.\\d+)? |original )(?=price\\b)', ' off the original ', 文)
        文 = re.sub('(?i)\\bcompared (?:to|with) (?:the|its) original (?:\\$ ?\\d+(?:\\.\\d+)? )?(?:price|cost|bill),? ', '', 文)
        這成 = ''
        if len(成們) == 1 and (m := re.search(f"(?i)\\b(after|before|by) the ⟨0⟩ (?=(?:[a-z-]+ )?(?:{字表()['降的名字']}|{字表()['升的名字']}|{字表()['只加在上面']})\\b)", 文)):
            文, 這成, 成們 = (文[:m.start()] + m[1] + ' the ' + 文[m.end():], f'幾{成們[0][0]}', [])
        文 = re.sub('(?i)\\b(increase|decrease|change|drop) from \\d+(?:\\.\\d+)?(?: to \\d+(?:\\.\\d+)?)?(?=\\?)', '\\1', 文)
        求 = 幾成 if (幾成 := _求幾成(文)) and (not 成們) else None if 成們 or re.search('(?i)\\bpercent\\w*\\b|%', 文) or _有('問別種', 文) else _求(文) or ('', '')
        if 求 == ('', '') and re.search('(?i)\\b(?:left|remain\\w*|rest|not|other|less|more|now)\\b', 文):
            求 = ('剩', '') if re.search('(?i)\\bhow many (?:[a-z]+ )?[a-z]+\\b[^?]*\\b(?:left|remain\\w*|now)\\b', 文) and (not re.search('(?i)\\b(?:not|other|less|more)\\b', 文)) else None
        if not 求:
            return []
        們 = list(_數.finditer(文))
        付 = [語.行('說價', m['元'] or m['元二'], '付', '', *找(m['元'] or m['元二'])) for m in 們 if m['數'] is None]
        if 付 and 求[0] != '找':
            return []
        if 求 and _有('折券擇優', 文):
            if 求 == ('後', ''):
                求 = ('擇低付', '')
            elif 求 == ('差', '降'):
                求 = ('擇多省', '降')
        哪 = 問哪次(文)
        if not 哪 and re.search('(?i)\\bwithout\\b', 文):
            return [語.行('不懂', 我, '問的是沒有加那一樣的，還不會', '')]
        哪 = (*哪[:2], 這成) if 哪 and 這成 else 哪
        return [語.行('求價', *求, 句 if len(付) < len(們) else '', 文, '', ''), *([語.行('問哪次', *哪)] if 哪 else []), *付]
    if (行 := _從幾到幾(文, 成們, 找)):
        return 行
    文 = re.sub('(?i)(?P<頭>^|[,;] |\\band )(?P<接>then )?(?:the )?(?P<稅>(?:sales )?tax|tip|service charge) is (?P<成>⟨\\d+⟩) of the (?:(?:discounted|remaining|reduced|new|resulting) )(?:[a-z]+|\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars)(?=[.,;]|$)', lambda m: f"{m['頭']}then a {m['成']} {m['稅']} is added", 文)
    if (幾倍 := 成本的幾倍(文)):
        前, 倍, 差, 倍字, 差字 = 幾倍
        行 = [語.改(x, 怎樣='後') if 語.種類(x) == '說價' else x for x in 讀(前 + '.', None)]
        if len(語.取欄(行, '說價')) != 1:
            return [語.行('不懂', 我, '比成本的幾倍，賣多少沒讀到', '')]
        位 = lambda 字: str(句.rfind(字)) if 字 and 字 in 句 else ''
        return [語.行('這次說的', '跟成本比', ''), *行, 語.行('漲跌', '升', '成', str(倍 - 1), '原', '', '', '', 倍字, 位(倍字)), *([語.行('漲跌', '升' if 差 > 0 else '降', '元', str(abs(差)), '接', '', '', '', 差字, 位(差字))] if 差 else [])]
    比成本 = _有('比成本', 文, '', '')
    if 比成本:
        文 = 文[:比成本.start()] + (', which is' if 比成本['賺'] or 比成本['賺二'] else '') + f" {比成本['成'] or 比成本['成二'] or 比成本['成三']} {('less' if 比成本['少'] else 'more')} than its original price" + 文[比成本.end():]
    比賣價 = None if 比成本 else _有('賺賣價幾成', 文, '', '')
    if 比賣價:
        文 = f"{文[:比賣價.start()]}, with a {比賣價['成']} discount{文[比賣價.end():]}"
    if (m := re.match(f"(?i)^(?:an? )?(?P<幾>two|2|three|3) (?:(?:successive|consecutive|separate) )?(?P<名>{字表()['降的名字']}|{字表()['升的名字']})s of ⟨0⟩ (?:each )?(?:are|were|is) (?:taken|applied|given|made)(?P<接> (?:one|1) after (?:another|the other)| in a row| in turn)?(?: (?:on|to|off) (?P<東>an? \\$ ?\\d+(?:\\.\\d+)? [a-z ]+))?\\.$", 文)):
        文 = f"{m['東'] or 'It'} has a ⟨0⟩ {m['名']}" + f", then a ⟨0⟩ {m['名']}" * (1 if m['幾'].lower() in ('two', '2') else 2) + '.'
    if (m := re.match(f"(?i)^(?P<東>.+? (?:gets?|has|receives?|is given)) (?P<幾>two|2|three|3) (?:successive|consecutive|separate|back-to-back) (?P<名>{字表()['降的名字']}|{字表()['升的名字']})s of ⟨0⟩(?: each)?\\.$", 文)):
        文 = f"{m['東']} a ⟨0⟩ {m['名']}" + f", then a ⟨0⟩ {m['名']}" * (1 if m['幾'].lower() in ('two', '2') else 2) + '.'
    from 讀者寫行 import 字表 as 共用字表
    時式 = f"(?i) in ({'|'.join(sorted((w for w in 共用字表()['哪天的字'] if w.isascii())))})(?=[ ,.])"
    時們 = re.findall(時式, 文) if '⟨' in 文 else []
    文 = re.sub(時式, '', 文) if 文.count('⟨') > 1 else 文
    文 = re.sub('(?i) on each of (?:two|2) (?:[a-z]+ )?(?:occasions|times)(?=[ ,.]|$)', ' twice', 文)
    文 = re.sub('(?i) in (?:the (?:first|second|third|fourth)(?: (?:year|month|week))?|(?:year|month|week) \\d+)(?=[ ,.])', '', 文)
    出, 段們 = ([*([語.行('這次說的', '跟成本比' if 比成本 else '跟賣價比', '')] if 比成本 or 比賣價 else []), *([語.行('這次說的', '照時候 ' + ' '.join(時們).lower(), '時候')] if 時們 else [])], [])
    if any((_有('又變未定', 段) and (not _數.search(段)) and (not _有('不碰', 段)) for 段 in _段們(文))):
        return [語.行('不懂', 我, '又變一次，沒說變多少', '')]
    沒說的 = [語.行('沒說多少', 樣) for 樣 in 沒說幾(文)]
    誰 = _主詞(底)
    主們 = {r['誰'] for r in 語.取欄(底 or [], '角') if r['角色'] == '主'}
    人名 = {x['原字'] for x in 語.取欄(底 or [], '詞') if x['號'] in 主們 and x['型別'] == '人'}
    戶主 = '戶@' + next(iter(人名)) if len(人名) == 1 else ''
    if __import__('概念.收費', fromlist=['每件好幾筆']).每件好幾筆(' '.join(先算再問.句們(句))):
        return [語.行('不懂', 我, '每一件好幾筆，不是最後加一次', '')]
    if __import__('概念.買單', fromlist=['各付幾成']).各付幾成(句):
        return [語.行('不懂', 我, '好幾個人各付幾成，歸 買單', '')]
    if _有('運費', 文) and re.search('(?i)\\bfree\\b|\\bunless\\b|\\borders? (?:over|above|under|below|of)\\b', 文):
        return [語.行('不懂', 我, '滿多少才免運，不歸這裡', '')]
    if _有('平分', 文):
        return [語.行('不懂', 我, '平分以後再加的，不歸這裡', '')]
    量們 = _量(文, 成們, _找位(句, 底))
    for 段 in [文.rstrip('. ')] if _佔(文.rstrip('. '), list(_數.finditer(文)), 成們, _找位(句, 底)) else _段們(文):
        行, 錯 = _一段(段, 成們, 找)
        if 錯:
            return 量們 or [語.行('不懂', 我, 錯, '')]
        if (打 := re.search('⟨\\d+⟩ off(?P<後> .*)', 段)) and (哪樣 := 退和減._哪樣少收('', 打['後'])):
            誰 = 哪樣
        if (券 := _有('折券編號', 段)):
            誰 = '券@' + 券['券名']
        行 = [語.改(x, 誰=戶主 if 戶主 and 語.拆(x)[1]['哪樣'] in _存領往哪 else 誰) if 語.種類(x) == '漲跌' else 語.改(x, 什麼=價錢是誰的.誰的價(底, int(位)) or 戶主) if 語.種類(x) == '說價' and (位 := 語.拆(x)[1]['位'].split('@')[0]).isdigit() else x for x in 行]
        if re.search('(?i)\\b(?:then|afterwards?|after that|next|followed by)\\b', 文) and (出 or 文[:4].lower() in ('then', 'next', 'afte')):
            行 = [語.改(x, 照='接') if 語.種類(x) == '漲跌' and 語.拆(x)[1]['照'] == '現' else x for x in 行]
        if any((語.種類(x) == '漲跌' for x in 行)):
            行 = [*行, 語.行('這次說的', ' '.join(dict.fromkeys((_幹(w) for w in re.findall('[a-z]+', 段.lower()) if len(w) > 2))), next((語.拆(x)[1]['位'] for x in 行 if 語.種類(x) == '漲跌')))]
        出 += 行
        段們.append((段, {語.種類(x) for x in 行}))
    if _有('跟原價比', 文) and (not (比成本 and re.search('(?i)\\b(?:costs?|costing|bought|buys|paid|pays)\\b[^,;\\d⟨]*\\d', 文[:比成本.start()]))):
        出 = [語.改(x, 怎樣='後') if 語.種類(x) == '說價' else x for x in 出]
    出 += 沒說的
    未分段 = 文
    for 段, 種 in 段們:
        if {'說量', '漲跌'} <= 種:
            未分段 = 未分段.replace(段, '', 1)
    未分段 = re.sub('(?i)\\bby a factor of \\d+(?:\\.\\d+)? twice\\b|^(?:an?|the) (?:[a-z-]+ )?order of (?=\\$ ?\\d|\\d+(?:\\.\\d+)? dollars)', '', 未分段)
    別 = _有('不碰', 未分段) or any(('別的數' in 種 for _, 種 in 段們))
    if not 別:
        return [*出, *量們]
    if not any((種 & {'漲跌', '佔價'} for _, 種 in 段們)):
        if 出 and _有('賺工錢', 文):
            return [語.行('不懂', 我, '是工錢，不是總價', '')]
        return [語.行('背景句', '', '', ''), *量們] if 出 else []
    剩 = [段 for 段, 種 in 段們 if not 種 & {'漲跌', '佔價'}]
    if 量們 and any(('別的數' in 種 for _, 種 in 段們)):
        return 量們
    if any(('別的數' in 種 and '漲跌' in 種 for _, 種 in 段們)) or _有('不碰', ' '.join((段 for 段, 種 in 段們 if '漲跌' in 種))) or (not 剩):
        return [語.行('不懂', 我, '一半是買幾個、一半是變多少，拆不開', '')]
    話 = ', '.join(剩)
    return [語.行('背景句', 話[:1].upper() + 話[1:] + '.', '', ''), *(x for x in 出 if 語.種類(x) in ('漲跌', '這次說的'))]

def 成本的幾倍(文: str) -> tuple | None:
    import 數詞
    from 基本.查 import 字式
    詞 = {**{k: F(v) for k, v in 數詞.倍數詞.items()}, **{f'{k} times': F(v) for k, v in 數詞.整數詞().items()}}
    元 = '\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?'
    m = re.fullmatch(f"(?P<前>[^,]+?)(?:, (?:which|and that) (?:is|was)|, or|,) (?:(?P<差>{元}) (?P<向>{字式('比多少')}) than )?(?P<倍>\\d+(?:\\.\\d+)? times|{'|'.join(sorted(詞, key=len, reverse=True))}) (?:the |its |his |her |their )(?:original )?cost(?: price)?(?! of\\b)\\.?", 文, re.I)
    if not m:
        return None
    倍, 差字 = (詞.get(m['倍'].lower()) or F(m['倍'].split()[0]), re.search('[\\d.]+', m['差'] or ''))
    if 倍 <= 1:
        return None
    return (m['前'], 倍, F(差字[0]) * (1 if m['向'].lower() == 'more' else -1) if 差字 else F(0), m['倍'].split()[0], 差字[0] if 差字 else '')

def _主詞(底) -> str:
    import 螺旋語 as 語
    from . import 價錢是誰的
    for d in 語.取欄(底 or [], '詞'):
        if 是賣家(d['原字']) and d['位'].isdigit() and (號 := next((x['原字'] for x in 語.取欄(底, '字') if x['位'] == str(int(d['位']) + len(d['原字']) + 1) and re.fullmatch('[A-Z\\d]', x['原字'])), '')):
            return f"{d['原字'].lower()} {號.lower()}"
    主 = next((d['誰'] for d in 語.取欄(底 or [], '角') if d['角色'] == '主' and d['誰'] != '空'), '') or next((d['誰'] for d in 語.取欄(底 or [], '角') if d['角色'] == '受' and d['誰'] != '空'), '')
    叫 = 價錢是誰的.叫什麼(底 or [], 主)
    return '' if _有('整筆', 叫) or _有('只加在上面', 叫) or _有('降在後', 叫) or _有('升在後', 叫) or _有('賣家', 叫) else 叫

def _進出(段: str) -> str:
    import 文法部件
    import 詞形
    向們 = {文法部件.動向(原) for w in re.findall('[a-z]+', re.split('(?i)\\b(?:of|in|is) (?:what|it)\\b', 段.lower())[0]) if (原 := 詞形.動詞原形(w)) and 原 not in ('have', 'be')} & {'得', '失', '看情況'}
    return {frozenset({'得'}): '升', frozenset({'失'}): '降'}.get(frozenset(向們), '升' if 向們 == {'看情況'} and re.search('(?i)\\badds?\\b|\\badded\\b', 段) else '')

def _量(文: str, 成們: list, 找) -> list:
    import 螺旋語 as 語
    from 基本.查 import 用處的字
    if re.search(_錢, 文):
        return []
    頭 = re.match('(?i)^(?:an? |the )?[a-z]+(?: [a-z]+)? (?:has|had|contains?|holds?|(?:starts?|started|begins?|began)(?: out)? with) (?P<幾>\\d+) (?P<物>[a-z]+)\\.$|^(?:an?|the) (?P<群>[a-z]+) of (?P<幾二>\\d+)(?: (?P<物二>[a-z]+))? (?=[a-z]+s\\b)|^the (?P<群二>[a-z]+) of (?:the |an? )?[a-z]+ (?:is|was) (?P<幾三>\\d+)\\.$', 文)
    出, 餘 = ([], 文)
    if 頭:
        幾 = 頭['幾'] or 頭['幾二'] or 頭['幾三']
        餘 = 文[頭.end():] if 頭['幾二'] else ''
        裝的 = re.match('([a-z]+s) ([a-z]+)\\b', 餘) if 頭['群'] and (not 頭['物二']) else None
        裝的 = 裝的 if 裝的 and __import__('詞形').動詞原形(裝的[2]) else None
        出 = [語.行('說量', 幾, _幹(頭['物'] or 頭['物二'] or (裝的 and 裝的[1]) or 頭['群'] or 頭['群二']), *找(幾))]
    for 段 in [x for x in re.split('(?i), and then |, then |,? and then |,? and later |,? and |, ', 餘.rstrip('. ')) if x.strip()]:
        們, 往 = (list(_數.finditer(段)), _進出(段) or _往(re.sub(' of (?:its|the) .*', '', 段), 0, 0))
        if len(們) != 1 or not 往:
            return []
        m, 後 = (們[0], 段[們[0].end():].strip().lower())
        if m['成']:
            if 後 and (not re.match('of (?:it|them|what|the rest|the remaining|its (?:current |new )?[a-z]+|the (?:new |current |remaining )?[a-z]+$)', 後)) and (not re.match('(?:its|the|his|her) (?:current |remaining )?[a-z]+$', 後)) or re.search('\\boriginal', 後):
                return []
            整 = 後.split()[-1] if 後.startswith('of the ') else ''
            if 整 and _幹(整) == 整 and _是一整個(整):
                return []
            值, 字, 位 = 成們[int(m['成'])]
            出.append(語.行('變量', 往, '成', str(值), '', 字.replace(' ', ''), str(位)))
        else:
            字 = [w for w in re.findall('[a-z]+', 後) if w != 'new' and w not in 用處的字('又一份')]
            出.append(語.行('變量', 往, '個', m['數'], _幹(字[0]) if 字 else '', *找(m['數'])))
    return 出

def _是一整個(w: str) -> bool:
    import 文法部件
    return bool({'食物', '讀物', '地方', '家具'} & {*文法部件.型別(w)}) and w not in 文法部件.字表()['不可數名詞']

def _幹(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def _找位(句: str, 底):
    import 買進賣出
    return 買進賣出.數在哪(句, 底)
_哪個數 = '(?:\\$ ?)?(?P<數{0}>-?\\d+(?:\\.\\d+)?)|⟨(?P<成{0}>\\d+)⟩'

def _從幾到幾(文: str, 成們: list, 找) -> list:
    import 螺旋語 as 語
    隔 = '(?: ?[°a-zA-Z]+\\b)*?'
    m = re.fullmatch(f'(?P<前>[^\\d⟨]*?) from (?:{_哪個數.format(0)}){隔},? to (?:{_哪個數.format(1)})(?P<又>{隔},? (?:and )?then to (?:{_哪個數.format(2)}))?(?P<尾>[^\\d⟨]*)', 文.strip())
    向 = m and _往(m['前'], len(m['前']), len(m['前']))
    用 = [k for k in '012' if m and (m['數' + k] or m['成' + k])]
    if 向 not in ('升', '降') or len({bool(m['成' + k]) for k in 用}) > 1 or re.search('(?i)\\b(?:each|every|per|below zero|not)\\b', 文):
        return []
    值 = [(F(m['數' + k]), m['數' + k], 找(m['數' + k].lstrip('-'))[1]) if m['數' + k] else (F(成們[int(m['成' + k])][0]) * 100, 成們[int(m['成' + k])][1].replace(' ', ''), str(成們[int(m['成' + k])][2])) for k in 用]
    if any(((b[0] > a[0]) != (向 == '升') or a[0] == b[0] for a, b in zip(值, 值[1:]))):
        return []
    return [語.行('這次說的', '題目說了變成多少', ''), 語.行('說價', str(值[0][0]), '', '', *值[0][1:]), *(語.行('漲跌', 向, '元', str(abs(b[0] - a[0])), '接' if k else '現', '', '', '', *b[1:]) for k, (a, b) in enumerate(zip(值, 值[1:])))]

def _一段(段: str, 成們: list, 找) -> tuple:
    import 螺旋語 as 語
    們, 出 = (list(_數.finditer(段)), [])
    if len(們) == 2 and 們[0]['數'] and 們[0]['數'].isdigit() and (元 := (們[1]['元'] or 們[1]['元二'])):
        if (格 := _幾筆(段, 們)):
            return ([語.行('說量', 們[0]['數'], 格, *找(們[0]['數'])), 語.行('漲跌', _存領往哪[格], '元', 元, '現', 格, '', '', *找(元))], '')
    if not 們 and (倍 := _有('翻倍', 段)):
        字 = 倍[0].lower()
        return ([語.行('漲跌', '降' if 字.startswith('h') else '升', '成', '1/2' if 字.startswith('h') else '2' if 字.startswith('t') else '1', '現', '', '', '', '', '')], '')
    if not 們:
        return ([], '還有一次沒說變多少') if _往(段, 0, 0) and re.search('(?i)\\bprices?|costs?\\b', 段) else ([], '')
    if any((not _數.search(x) and re.search('(?i)\\bprice\\b', x) and _往(x, 0, 0) for x in 段.split(' ; '))):
        return ([], '還有一次沒說變多少')
    變數, 佔 = (0, _佔(段, 們, 成們, 找))
    if 佔:
        return (佔, '')
    價們 = [m for m in 們 if m['元'] or m['元二']]
    for m in 們:
        前, 後, 元 = (段[:m.start()], 段[m.end():], m['元'] or m['元二'])
        開頭價 = bool(元 and (re.match('(?i)^(?:an?|the) (?:[a-z-]+ )?(?:fee|charge|bill|price|cost|loan|balance|investment|deposit|order|purchase|meal) of ?$', 前) and any((x['成'] for x in 們)) or (re.match('(?i)^(?:an?|the) ?$', 前) and re.match('(?i)^ (?:fee|charge|bill|price|cost|loan|balance|investment|deposit)\\b', 後))))
        if m['數'] and (re.search('(?i)(?:\\bmultiplied by|\\bby a factor of) ?$', 前) or (re.match('(?i)^(?:then |subsequently )?by ?$', 前.strip()) and '.' in m['數'])):
            倍 = F(m['數'])
            if 倍 <= 0 or 倍 == 1:
                return ([], '倍數不合理')
            次 = 2 if re.match('(?i)^ twice\\b', 後) else 1
            for _ in range(次):
                出.append(語.行('漲跌', '升' if 倍 > 1 else '降', '成', str(abs(倍 - 1)), '接' if 次 > 1 else '現', '', '', '', *找(m['數'])))
            變數 += 1
        elif m['數']:
            出.append(語.行('別的數', m['數'], *找(m['數'])))
        elif 元 and _有('運費', 段) and (not _有('包在裡面', 段)) and (not re.search('(?i)\\b(?:each|per|every (?!order))\\b', 段)) and (len(們) == 1):
            出.append(語.行('漲跌', '升', '元', 元, '現', '運費', '', '', *找(元)))
            變數 += 1
        elif 元 and (開頭價 or not (_有('變這麼多', 前, '\\b', ' ?$') or _有('變這麼多在後', 後, '^ '))):
            有變 = next((x for x in 們 if x['成']), None)
            前已變 = any((語.種類(x) == '漲跌' for x in 出))
            之後 = _有('變完以後', 段) if 有變 else None
            怎 = '付' if _有('付', 前, '\\b', ' ?$') else '標' if _有('標價', 前) else '買' if _有('買進', 前) else ''
            if 之後 and m.end() <= 之後.start() < 有變.start() or (之後 and 之後.end() <= 有變.start() < m.start() and (';' not in 段)):
                怎 = '後'
            怎 = '後' if 有變 and m.start() < 有變.start() and _有('包在裡面', 段[m.end():有變.start()]) else 怎
            怎 = '後' if 有變 and 有變.start() < m.start() and (re.search('(?i)\\bto ?$', 前) or _有('已經含在', 前, '\\b', '(?: (?:the|an?|its|his|her))?(?: [a-z]+)? ?$')) else 怎
            怎 = '後' if re.search('(?i)\\bnow (?:charges?|costs?|pays?|sells? for|is|is priced at|is worth) ?$', 前) and (not 有變) else 怎
            怎 = '後' if 有變 and 有變.start() < m.start() and re.search('(?i)\\b(?:leaves?|left|leaving|results? in|brings?|brought|makes?|made|gives?|yields?)\\b[^,;]*$', 前[有變.start():]) else 怎
            怎 = '後' if not 有變 and _有('都變完', 前) else 怎
            怎 = '後' if _有('變完的價', 前, '\\b', '(?: of (?:the|an?) [a-z ]+)? (?:is|was|to|comes to|came to) ?$') else 怎
            怎 = '同段' if 怎 in ('', '標') and (有變 and 有變.start() < m.start() or 前已變) or (怎 == '買' and 有變 and (有變.start() < m.start()) and re.search('(?i)⟨\\d+⟩ of (?:an? |the )?$', 前)) else 怎
            怎 = '拿到' if not 怎 and _是拿到(前) else 怎
            出.append(語.行('說價', 元, 怎, '', *找(元)))
        else:
            行, 錯 = _一次(段, m, 成們, 找)
            if 錯:
                return ([], 錯)
            變數 += 1
            出.append(行)
    if 變數 == 0 and 價們 and re.search('(?i)\\b(?:(?:is|was|are|were|gets?|got) (?:[a-z]+ )?(?:marked[- ]?(?:up|down)|discounted|reduced|increased|decreased|raised|lowered|cut|slashed|dropped)|(?:marks?|marked|marking) (?:up|down)|(?:marks?|marked|marking) (?:it|them|(?:an?|the) [a-z $0-9.-]+?) (?:up|down))\\b(?! (?:to|from|by|at|for)\\b)', 段):
        return ([*出, 語.行('沒說多少', '標高' if re.search('(?i)\\bmark(?:s|ed|ing)?[- ]?up\\b', 段) else '變')], '')
    return (出, '') if 變數 < 2 else ([], '一段裡變了兩次，先後看不出來')

def _是拿到(話: str) -> bool:
    import 詞形
    from . import 動作
    字 = re.findall('[a-z]+', 話.lower())
    原 = 詞形.動詞原形(字[-1]) if 字 and (not re.search('[^a-z ]', 話.lower())) else ''
    return bool(原) and 動作.看(原).哪種 == '拿到'

def _佔(段: str, 們: list, 成們: list, 找) -> list:
    import 螺旋語 as 語
    if len(們) != 2 or sum((bool(m['成']) for m in 們)) != 1:
        return []
    成, 價 = sorted(們, key=lambda m: not m['成'])
    全 = re.match("(?i) of ((?:(?:the|its|his|her|their|an?|all) )*(?!\\$)[a-z][a-z' -]*?)(?=$|,| (?:is|are|was|were|equals?|amounts?|represents?|makes?|made|accounts?|who|that)\\b)", 段[成.end():])
    if not 全 or not _有('一部分是', 段[們[0].end():們[1].start()], '\\b', '(?: (?:only|exactly|just|equal to))*(?: an?)? ?$') or (價['數'] and (not re.match('(?i) [a-z]', 段[價.end():]))):
        return []
    值, 字, 位 = 成們[int(成['成'])]
    幾 = 價['元'] or 價['元二'] or 價['數']
    單 = re.match('(?i) (?:of (?:the|his|her|their) )?([a-z]+)', 段[價.end():]) if 價['數'] else None
    return [語.行('佔價', 幾, str(值), 全[1].lower(), 單[1].lower() if 單 else '', *(' '.join(x) for x in zip(找(幾), (字.replace(' ', ''), str(位)))))]

def _一次(段: str, m, 成們: list, 找) -> tuple:
    import 螺旋語 as 語
    前, 後 = (段[:m.start()], 段[m.end():])
    if _有('包在裡面', 前[-24:]) and (not (m['成'] and re.search(_錢, 前))):
        return ('', '說了包在裡面，不是另外加')
    if m['成'] and re.match('(?i) (?:of an? )?dollars?\\b', 後):
        return ('', '幾分之幾元，這裡還不會')
    留 = lambda s: re.sub('(?:\\b[Mm]arked (?:(?:at|for|as) )?)?\\$ ?\\d+(?:\\.\\d+)?', '', s)
    元 = m['元'] or m['元二']
    值, 位們 = (F(元), 找(元)) if 元 else (成們[int(m['成'])][0], (成們[int(m['成'])][1].replace(' ', ''), str(成們[int(m['成'])][2])))
    的 = re.match("(?i) of (?P<什麼>(?:(?:the|its|that|this|his|her|their|an?) )?(?:\\$|\\d+(?:\\.\\d+)?[- ]dollars?|[a-z][a-z' -]*?(?=$|[^a-z' -]| (?:is|are|was|were|comes?|came|gets?|got)\\b)))", 後) if not 元 else None
    什麼 = 的['什麼'] if 的 else ''
    照 = '現' if 什麼 and _有('現在的', 什麼.split(' of ')[0]) and (not _有('起點的', 什麼)) else '原' if 什麼 and _有('起點的', 什麼) else '現'
    if 的 and _有('運費', 什麼):
        return ('', f'幾成說的是 {什麼}')
    到 = bool(m['成'] and re.search('(?i)(?<!equal )\\b(?:to|at)(?: only| just)? ?$', 前) and _往(前, len(前), len(前)))
    定 = bool(m['成'] and 的 and _有('定成', 前, '\\b', '(?: only| just)? ?$') and (re.search('(?i)\\b(?:pays?|paid)(?: only| just)? ?$', 前) or (not _有('降在前', 前[-20:]) and (not _有('升在前', 前[-20:])))))
    if 到 or 定:
        差 = 值 - 1
        return (語.行('漲跌', '升' if 差 > 0 else '降', '成', str(abs(差)), 照, '', '', '', *位們), '') if 差 else ('', '變成百分之百，等於沒變')
    if m['成'] and 的 and ('$' not in 什麼) and (not re.search('(?i)\\d[- ]dollar', 什麼)) and (_有('運費', 什麼) or (not _有('起點的', 什麼) and (not _有('現在的', 什麼)))):
        return ('', f'幾成說的是 {什麼}')
    前二, 後二 = (re.sub('(?i)\\b(?:the|its|this|that) (?:reduced|discounted|increased|new|higher|lower|marked-up|marked-down|sale|resulting) (?:price|cost|value|bill|amount)\\b', 'the price', 留(前)), 留(後[的.end():] if 的 else 後))
    後二 = re.sub('(?i) (?:from|on) the [a-z-]+ (?:price|cost|value|bill|amount)\\b', '', 後二)
    if _有('比的是別樣', 後, '^[^;]*?') or (元 and _有('比的是別樣', 前)):
        return ('', '比的是另一樣東西的價錢')
    接著 = not _數.search(前) and re.match('(?i) on (?:the|its|that) (?:new|resulting|increased|higher|larger|updated) (?:balance|amount|total|value)\\b', 後)
    往 = '同' if 接著 else '降' if _有('扣掉', 段) else '升' if _說的是稅(前) else _往(前二 + 段[m.start():m.end()] + 後二, len(前二), len(前二) + m.end() - m.start())
    if not 往 and re.match('(?i)^(?:then |again )?by\\b', 段.strip()) or re.match('(?i)^(?:then )?(?:another|a further|an additional) ⟨\\d+⟩$', 段.strip()) or re.match('(?i)^(?:then |again )?by (?:another |a further |an additional )?(?:⟨\\d+⟩|\\$ ?\\d+(?:\\.\\d+)?) (?:more|further|again)\\b', 段.strip()):
        往 = '同'
    if not 往:
        return ('', '看不出往上還是往下')
    對 = re.search('(?i)\\b(?:off|on|for|of) (?:the|his|her|their|its|an?) (?:[a-z]+ )*?([a-z]+)(?=[ ,;.]|$)', 後)
    對 = '' if not 對 or 的 or _有('整筆', 對[0]) else 對[1].lower()
    if 元 and (not (_有('整張單子', 段) or _有('整筆才有的', 段))):
        對 = '一個'
    if _有('會員', 段):
        對 = '會員'
    if _有('後來才變', 段):
        對 = '後來'
    照 = '原' if _有('變之前的', 後) else 照
    照 = '稅前' if 往 == '升' and (_有('加稅以前', 後) or re.search(f"(?i)^[^,;]*? (?:on|of) the {字表()['打完折的']} (?:[a-z]+ )?(?:price|bill|amount|total|cost|check)", 後)) else '接' if re.search('(?i)\\b(?:on|to|of) (?:that|this|the new|the) (?:new )?subtotal\\b', 後) else 照
    加 = _有('只加在上面', 前 if _說的是稅(前) else 前[-24:] + ' ; ' + 後[:24])
    稅 = '運費' if 元 and _有('運費', 段) else _叫什麼(加[0]) or '手續費' if 加 and 往 == '升' else ''
    return (語.行('漲跌', 往, '元' if 元 else '成', str(值), 照, 稅, 對, '', *位們), '')

class _不會(ValueError):
    pass

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    try:
        值, 怎 = _算([(語.種類(x), 語.拆(x)[1]) for x in _先求總價(_跟成本比(_變的是量(行們)), 回條們)])
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求價', str(值), 怎, 我)]

def _變的是量(行們: list) -> list:
    import 數詞
    import 螺旋語 as 語
    寫過 = {d['位'] for d in 語.取欄(行們, '變量') if d['位']}
    原行們 = 行們
    行們 = [x for x in 行們 if 語.種類(x) != '漲跌' or 語.拆(x)[1]['位'] not in 寫過] if 語.取(行們, '說量') else 行們
    from 價錢說法 import 往
    from 補空格 import 性別
    import 詞形
    有變 = lambda w: 往(w) or 往((詞形.動詞變化(w) or {}).get('三') or w)
    數的 = {d['什麼'] for d in 語.取欄(行們, '說量')}
    說的們 = [[w for w in d['字們'].split() if w not in 數的] for d in 語.取欄(行們, '這次說的') if not d['字們'].startswith('照時候 ')]
    if not 語.取(行們, '漲跌') or any((性別(w.capitalize()) for 字們 in 說的們 for w in 字們 if w.isalpha())) or any((w in ('is', 'are', 'was', 'were') and (not any(map(有變, 字們))) for 字們 in 說的們 for w in 字們)):
        return 原行們
    說們, 求們, 變們 = (語.取欄(行們, '說量'), 語.取欄(行們, '求價'), [d for k in ('漲跌', '變量') for d in 語.取欄(行們, k)])
    if len(說們) != 1 or len(求們) != 1 or (not 變們) or 語.取(行們, '說價') or 語.取(行們, '佔價') or (求們[0]['問'] not in ('', '後', '剩')) or any((d['種'] != '成' or d.get('哪樣') or d.get('對') not in (None, '', '會員') for d in 語.取欄(行們, '漲跌'))):
        return 原行們
    問 = re.search('(?i)^how many ([a-z]+)\\b', 求們[0]['問什麼'])
    if not 問 or _幹(問[1]) != 說們[0]['什麼']:
        return 原行們
    時們 = [w for d in 語.取欄(行們, '這次說的') if d['字們'].startswith('照時候 ') for w in d['字們'].split()[1:]]
    if 時們 and any((w in 時們[:-1] and w != 時們[-1] for w in re.findall('[a-z]+', 求們[0]['問什麼'].lower()))) or ((幾 := re.search('(?i)\\bafter (?:the )?(\\d+|[a-z]+) (?:years?|months?|weeks?|days?)\\b', 求們[0]['問什麼'])) and {**數詞.整數詞(), **數詞.第幾}.get(幾[1].lower(), 幾[1]) not in (len(變們), str(len(變們)))):
        raise _不會('問的不是最後那一次')
    出, 前 = ([], '')
    for x in 行們:
        種, d = 語.拆(x)
        if 種 == '漲跌':
            前 = 前 if d['往'] == '同' else d['往']
            出.append(語.行('變量', 前, '成', d['幾'], '', d['數'], d['位']))
        elif 種 not in ('這次說的', '背景句'):
            出.append(語.改(x, 問='剩', 問話='') if 種 == '求價' else x)
    return 出

def _跟成本比(行們: list) -> list:
    import 螺旋語 as 語
    比的 = {d['字們'] for d in 語.取欄(行們, '這次說的')} & {'跟成本比', '跟賣價比'}
    if not 比的:
        return 行們
    行們 = [x for x in 行們 if not (語.種類(x) == '這次說的' and 語.拆(x)[1]['字們'] in 比的)]
    價們 = 語.取欄(行們, '說價')
    if '跟賣價比' in 比的:
        if len(比的) > 1 or (not _有('問成本', 語.取欄(行們, '求價')[0]['問什麼']) and 語.取欄(行們, '求價')[0]['問'] not in ('差', '賺')):
            raise _不會('賺的是賣價的幾成，問的不是成本也不是賺多少')
        return [語.改(x, 問='後' if _有('問成本', 語.拆(x)[1]['問什麼']) else '差') if 語.種類(x) == '求價' else x for x in 行們]
    if len(價們) == 1 and 價們[0]['怎樣'] == '後' and (語.取欄(行們, '求價')[0]['問'] == '賺'):
        return [語.改(x, 問='差', 往='升') if 語.種類(x) == '求價' else x for x in 行們]
    if len(價們) != 1 or not _有('問成本', 語.取欄(行們, '求價')[0]['問什麼']):
        return 行們
    return [語.改(x, 怎樣='後') if 語.種類(x) == '說價' else 語.改(x, 問='原') if 語.種類(x) == '求價' else x for x in 行們]

def 問總價(夾, 問話: str='') -> tuple:
    因 = ''
    for 話 in [問話] if 問話 else 字表()['問總價'][3:-1].split('|'):
        總, 因 = 夾.問(話, '讀者答')
        if 總 is not None:
            return (總, '')
    return (None, 因)

def _先求總價(行們: list, 回條們) -> list:
    import 螺旋語 as 語
    from 基本.查 import 字式
    from . import 字條
    求 = 語.取欄(行們, '求價')[0]
    if (總 := _標價加起來(行們, 求)):
        return 總
    if not 語.取(行們, '背景句') and (not 求['問話']) or _是量([(語.種類(x), 語.拆(x)[1]) for x in 行們], 求):
        return 行們
    價們 = 語.取欄(行們, '說價')
    if not 求['問'] and 求['問話'] and re.search(f"(?i)^how (?:much|many (?:{字式('錢的單位')}))\\b", 求['問什麼']):
        行們 = [語.改(x, 問='後') if 語.種類(x) == '求價' else x for x in 行們]
        求 = {**求, '問': '後'}
    if 求['問'] not in ('後', '差', '找') or any((d['怎樣'] in ('買', '標', '後') for d in 價們)) or (not 語.取(行們, '漲跌')):
        raise _不會('有買幾個、有一個多少，又問賺多少或原價，這裡還不會')
    if re.search('(?i)\\b(?:an?|one) (?:[a-z]+ )?[a-z]+ (?:cost|sell)', 求['問什麼']):
        raise _不會('問的是一個多少，不是整筆')
    if 求['問話'] and len({d['什麼'] for d in 價們 if d['怎樣'] != '付'}) > 1:
        raise _不會('有兩樣東西的價錢，變的是哪一樣沒說')
    from . import 退和減
    買的 = [d['什麼'] for d in 語.取欄(行們, '變量') if d['種'] == '個' and d['什麼']]
    if (別 := next((d['誰'] for d in 語.取欄(行們, '漲跌') if d['誰'] and len(買的) == 1 and 退和減.不是同一樣(d['誰'], 買的[0])), '')):
        raise _不會(f'打折的是 {別}，買的是 {買的[0]}')
    各樣 = {*買的, *(d['什麼'] for d in 價們 if d['什麼'] and '@' not in d['什麼'])}
    if (只 := next((d['誰'] for d in 語.取欄(行們, '漲跌') if d['誰'] and '@' not in d['誰'] and (len({退和減.不是同一樣(d['誰'], x) for x in 各樣}) == 2)), '')):
        raise _不會(f'只有 {只} 變價錢，買的還有別樣')
    if (對 := next((d['對'] for d in 語.取欄(行們, '漲跌') if d['對']), '')):
        raise _不會(f'只有 {對} 變價錢，不是整筆')
    句號 = lambda k: {d['位'].split()[0].rpartition('@')[2] for d in 語.取欄(行們, k) if d['位'] and d.get('怎樣') != '付'}
    if 句號('說價') & 句號('漲跌'):
        raise _不會('打折那一句裡還有一筆錢，不知道是什麼')
    總, 因 = 問總價(字條.夾(我, 回條們), 求['問話'])
    if 總 is None:
        raise _不會(f'缺總價：{因}')
    return [語.行('小計', 總, '', '', ''), *(x for x in 行們 if 語.種類(x) != '說價' or 語.拆(x)[1]['怎樣'] == '付')]

def _標價加起來(行們: list, 求: dict) -> list:
    import 螺旋語 as 語
    價們, 變們 = (語.取欄(行們, '說價'), 語.取欄(行們, '漲跌'))
    if len(價們) < 2 or not 變們 or 語.取(行們, '背景句') or 語.取(行們, '佔價') or 語.取(行們, '說量') or (求['問'] not in ('後', '')) or 求['問話']:
        return []
    if any((d['怎樣'] or not d['什麼'] or '@' in d['什麼'] for d in 價們)) or len({d['什麼'] for d in 價們}) != len(價們) or any((d['對'] or d['誰'] for d in 變們)):
        return []
    if not any((_有('整張單子', d['字們']) for d in 語.取欄(行們, '這次說的'))) or not (_有('整張單子', 求['問什麼']) or _有('付多少', 求['問什麼'])):
        return []
    return [語.行('小計', str(sum((F(d['多少']) for d in 價們))), '', '', ''), *(語.改(x, 問='後') if 語.種類(x) == '求價' else x for x in 行們 if 語.種類(x) != '說價')]

def _問的是全部(佔: dict, 求: dict) -> bool:
    import 詞形
    幹 = lambda s: {x for w in re.findall('[a-z]+', s.lower()) if w not in 字表()['不比的字'][3:-1].split('|') for x in (詞形.幹(w) or w, 詞形.動詞原形(w) or w)}
    全, 問 = (幹(佔['全']), 幹(求['問什麼']))
    if (數 := re.match('(?i)how many (?:[a-z]+ )??([a-z]+)\\b(?= (?:is|are|was|were|does|do|did|can|in|there|total))', 求['問什麼'])):
        if (組成 := re.search(' (?:consisting|made up|composed|full|made) (?:only |entirely |just )?of (.+)$', 佔['全'])) and 幹(數[1]) & 幹(組成[1]) and (not 幹(數[1]) & 幹(佔['全'][:組成.start()])):
            return False
        if 幹(數[1]) & 全:
            return True
    if 佔['單'] and (not 幹(佔['單']) & 問):
        return False
    return bool(全 & 問) and (求['問'] in ('原', '') or bool(佔['單'])) or (求['問'] == '原' and (not 佔['單'])) or ('capacity' in 全 and 'hold' in 問)

def _每步(起: F, 變們: list) -> list:
    值們, 稅前 = ([起], None)
    for d in 變們:
        現 = 值們[-1]
        稅前 = None if d['哪樣'] not in 加上去的 else 現 if 稅前 is None else 稅前
        幅 = F(d['幾']) if d['種'] == '元' else F(d['幾']) * (起 if d['照'] == '原' else 稅前 if d['照'] == '稅前' and 稅前 is not None else 現)
        值們.append(現 + 幅 if d['往'] == '升' else 現 - 幅)
    return 值們

def _稅最後加(們: list) -> list:
    價 = next((k for k, (種, d) in enumerate(們) if 種 in ('說價', '小計') and d['怎樣'] != '付'), None)
    if 價 is None or 們[價][1]['怎樣'] == '後':
        return 們
    頭 = 們[:next((k for k, (種, d) in enumerate(們) if 種 == '漲跌' and d['哪樣'] != '稅'), 價)]
    說過後 = {d['位'] for 種, d in 們 if 種 == '這次說的' and {'after', 'following'} & {*d['字們'].split()}}
    先說的 = [x for x in 頭[:價] if x[0] == '漲跌' and x[1]['哪樣'] == '稅' and (x[1]['種'] == '成') and (x[1]['位'] not in 說過後)]
    return [x for x in 們 if x not in 先說的] + 先說的

def _選折扣(價們, 變們, 求, 別的):
    if 別的 or len(價們) != 1 or 價們[0]['怎樣'] not in ('', '同段') or (求['問'] not in ('擇低付', '擇多省')):
        raise _不會('折扣要有同一筆原價')
    if len({d['誰'] for d in 變們}) != len(變們) or len(變們) < 2 or any((not d['誰'].startswith('券@') or d['往'] != '降' for d in 變們)):
        raise _不會('各張券的折扣沒有分清楚')
    原 = F(價們[0]['多少'])
    付 = min((_每步(原, [d])[-1] for d in 變們))
    if 付 < 0:
        raise _不會('折完比零還少')
    return (原 - 付 if 求['問'] == '擇多省' else 付, f'各從 {原} 折一次，最低付 {付}')

def _算(們: list) -> tuple:
    取 = lambda k: [d for 種, d in 們 if 種 == k]
    們 = _稅最後加(們)
    求, 變們, 佔們 = (取('求價')[0], 取('漲跌'), 取('佔價'))
    if _是量(們, 求):
        return _算量(取('說量'), 取('變量'), 求)
    if any((d['字們'] == '折券擇優' for d in 取('這次說的'))):
        if 求['問'] == '後':
            求 = {**求, '問': '擇低付'}
        elif 求['問'] == '差' and 求['往'] == '降':
            求 = {**求, '問': '擇多省'}
    if not 求['問'] and 變們 and (len(取('說價')) == 1) and re.search('(?i)^how (?:much|many dollars) (?:is|does|did|was) (?:it|the [a-z]+(?: [a-z]+)?) (?:worth|contain|hold|have)(?: now)?\\?$|^how many dollars is the (?:total|bill|order)\\?$', 求['問什麼']):
        求 = {**求, '問': '後'}
    if 求['問'] in ('擇低付', '擇多省') or (len(變們) > 1 and any((d['誰'].startswith('券@') for d in 變們))):
        return _選折扣(取('說價'), 變們, 求, 取('佔價') or 取('小計') or 取('問哪次'))
    for 種類 in _存領往哪:
        筆數 = [d for d in 取('說量') if d['什麼'] == 種類]
        異動 = [d for d in 變們 if d['哪樣'] == 種類]
        if 筆數 or 異動:
            if len(筆數) != 1 or len(異動) != 1 or (not 取('說價')) or 取('背景句'):
                raise _不會('存提款和原有餘額對不上')
            戶們 = {v for v in [異動[0]['誰'], *(p['什麼'] for p in 取('說價'))] if v.startswith('戶@')}
            if len(戶們) > 1:
                raise _不會('交易人與餘額的主人不同')
            if 種類 in ('逐筆拿出', '逐筆放入'):
                異動[0]['幾'] = str(F(異動[0]['幾']) * F(筆數[0]['幾']))
    for a, b in zip([None, *變們], 變們):
        if b['往'] == '同':
            if not a:
                raise _不會('看不出往上還是往下')
            b['往'] = a['往']
    if len({d['誰'] for d in 變們 if re.fullmatch(f"(?i){字表()['賣家']} [a-z\\d]", d['誰'])}) > 1:
        raise _不會('兩家店各打各的折，不是接著變')
    付們 = [d for d in 取('說價') if d['怎樣'] == '付']
    價們 = [(k, d) for k, (種, d) in enumerate(們) if 種 in ('說價', '小計') and d not in 付們]
    if len(價們) == 2 and 價們[1][1]['怎樣'] in ('同段', '') and (F(價們[0][1]['多少']) == F(價們[1][1]['多少'])):
        價們 = 價們[:1]
    if 佔們:
        if len(佔們) != 1 or 變們 or 價們 or 付們 or (not 0 < F(佔們[0]['幾成']) < 1) or (not _問的是全部(佔們[0], 求)):
            raise _不會('知道一部分是幾成，問的不是全部')
        return (F(佔們[0]['多少']) / F(佔們[0]['幾成']), f"{佔們[0]['多少']} ÷ {佔們[0]['幾成']}")
    拿 = _有('問拿到的動作', 求['問什麼'], '', '')
    if 求['問'] in ('', '賺') and any((d['怎樣'] == '拿到' for d in 取('說價'))) and 拿 and _是拿到(拿[1]):
        求 = {**求, '問': '後'}
    if not 變們 or not 求['問']:
        raise _不會('價錢沒有變，或問的不是價錢，不歸這裡')
    if 付們 and 求['問'] != '找':
        先 = min((k for k, (種, _) in enumerate(們) if 種 == '漲跌'), default=0)
        價們, 付們 = ([*價們, *((k, {**d, '怎樣': '買' if k < 先 else '後'}) for k, (種, d) in enumerate(們) if 種 == '說價' and d in 付們)], [])
    先 = min((k for k, (種, _) in enumerate(們) if 種 == '漲跌'))
    哪 = next(iter(取('問哪次')), None)
    for d in 變們:
        d['說'] = next((x['字們'] for x in 取('這次說的') if x['位'] == d['位']), '')
    for d in 取('沒說多少'):
        if d['哪樣'] in ('標高', '變'):
            if len(變們) != 1 or (d['哪樣'] == '標高' and 變們[0]['往'] != '升'):
                raise _不會('題目沒說：標高了多少' if d['哪樣'] == '標高' else '還有一次沒說變多少')
            continue
        if not any((x['往'] == '降' if d['哪樣'] == '降' else x['哪樣'] in 加上去的[1:] for x in 變們)):
            raise _不會('還有一次沒說變多少')
    if 哪 and 求['問'] == '差' and (哪['格'] == '前') and (哪['哪樣'] in 加上去的):
        變們, 哪 = ([d for d in 變們 if d['哪樣'] not in 加上去的], None)
    if 哪:
        _是哪次(變們, 哪)
    算到 = 變們 if not 哪 else 變們[:_是哪次(變們, 哪) + (哪['格'] != '前')]
    if len([d for d in 算到 if d['種'] == '成' and d['哪樣']]) > 1 and (not any((d['照'] in ('接', '原', '稅前') for d in 算到[1:] if d['哪樣']))):
        raise _不會('稅和小費，後面那個照加之前還是加之後的算，沒說')
    if 求['問'] == '差' and len(變們) == 1 and (len(價們) == 1) and (價們[0][1]['怎樣'] == '後'):
        return _倒推(價們, 變們, 先, 哪 or {'格': '本身', '哪樣': 求['往'] or '變', '第幾': ''})
    if 求['問'] == '差' and 求['往'] == '升' and (len(變們) > 1) and (not 哪) and (len(價們) == 1) and (價們[0][1]['怎樣'] == '後') and all((d['往'] == '升' for d in 變們)):
        原, 怎 = _倒推(價們, 變們, 先, None)
        return (F(價們[0][1]['多少']) - 原, f"{價們[0][1]['多少']} − ({怎})")
    加稅前 = bool(哪 and 哪['格'] == '前' and (哪['哪樣'] in 加上去的))
    原問, 哪 = (哪, 哪 if len(變們) > 1 or 加稅前 else None)
    if 原問 and 原問['格'] == '前' and (not 哪) and (求['問'] == '後'):
        求 = {**求, '問': '原'}
    if 求['問'] == '原' and (not (哪 and (加稅前 or len(變們) > 1) and (len(價們) == 1) and (價們[0][0] < 先) and (價們[0][1]['怎樣'] != '後'))):
        return _倒推(價們, 變們, 先, 哪)
    運們 = [k for k, d in enumerate(變們) if d['哪樣'] == '運費']
    if 運們 and any((d['種'] == '成' for d in 變們[運們[0]:])):
        raise _不會('折扣和稅算不算運費，沒說')
    if len(價們) == 1 and (價們[0][1]['怎樣'] == '後' or (價們[0][0] > 先 and 價們[0][1]['怎樣'] != '同段')):
        變們 = [d for k, (種, d) in enumerate(們) if 種 == '漲跌' and k > 價們[0][0] and (d['位'].rpartition('@')[2] != 價們[0][1]['位'].rpartition('@')[2])]
        if not 變們 and 原問 and (原問['格'] != '後'):
            return _倒推(價們, 取('漲跌'), 先, 原問)
        if not 變們 or (求['問'] != '後' and (not 哪)):
            raise _不會('說的是變完以後的價錢')
    if 求['問'] in ('佔幾成', '變幾成') and (not 價們) and all((d['種'] == '成' for d in 變們)):
        價們 = [(-1, {'多少': '1', '怎樣': '', '什麼': '', '位': ''})]
    if not 價們 or len(價們) > 2 or (len(價們) == 2 and (價們[0][1]['怎樣'] != '買' or 價們[1][1]['怎樣'] != '標')):
        raise _不會('起點是哪一個價錢，看不出來' if 價們 else '沒說原來多少')
    買, 起 = (F(價們[0][1]['多少']), F(價們[-1][1]['多少']))
    if len(價們) == 2 and 價們[-1][0] > 先:
        raise _不會('價錢說在變了以後')
    if any((d['對'] == '會員' for d in 變們)) and (not 哪) and (not re.search('(?i)(?<!non-)(?<!non)(?<!not a )\\bmembers?\\b', 求['問什麼'])):
        raise _不會('會員才有的折扣，問的人是不是會員，沒說')
    if len(價們) == 1 and (別樣 := _換了一樣(價們[0][1], 變們, 求['問什麼'])):
        raise _不會(f'題目沒說：{別樣} 原來多少錢')
    if 哪:
        值們 = _每步(起, 變們)
        return _那次(值們, _是哪次(變們, 哪), 哪)
    現, 式 = (起, [str(起)])
    for d, 現 in zip(變們, _每步(起, 變們)[1:]):
        式.append(f"{d['往']}{d['幾']}{('元' if d['種'] == '元' else '')}")
    if 現 <= 0 and (not (求['問'] == '差' and any((d['字們'] == '題目說了變成多少' for d in 取('這次說的'))))):
        raise _不會('變成零或負的')
    怎 = ' '.join(式)
    if 求['問'] == '後':
        return (現, 怎)
    if 求['問'] in ('佔幾成', '變幾成'):
        if len(價們) == 2 or (len(變們) < 2 and 變們[0]['種'] == '成') or any((d['哪樣'] == '運費' for d in 變們)):
            raise _不會('問幾成，跟哪一個價比，看不出來')
        成 = 現 / 起 * 100
        if 求['問'] == '變幾成' and (成 == 100 or (求['往'] and (成 > 100) != (求['往'] == '升'))):
            raise _不會('沒有變，或問的方向跟變的不一樣')
        return (成 if 求['問'] == '佔幾成' else abs(成 - 100), f'({怎}) 是原來的 {成}%')
    if 求['問'] == '找':
        if len(付們) != 1 or F(付們[0]['多少']) < 現:
            raise _不會('付多少沒說，或不夠付')
        return (F(付們[0]['多少']) - 現, f"{付們[0]['多少']} − ({怎})")
    稅們 = [d for d in 變們 if d['哪樣']]
    if 求['問'] == '差' and 稅們 and (len(變們) > 1) and (求['往'] != '升'):
        raise _不會('省多少，加上去的稅算不算，沒說')
    if 求['問'] == '賠':
        if 稅們 or 現 >= 買:
            raise _不會('沒有賠，或有稅')
        return (買 - 現, f'{買} − ({怎})')
    if 求['問'] == '賺':
        if 稅們 or 現 <= 買:
            raise _不會('沒有賺，或有稅')
        return (現 - 買, f'({怎}) − {買}')
    差 = 現 - (買 if len(價們) == 2 else 起)
    if not 差 and 變們 and all((F(d['幾']) == 0 for d in 變們)):
        return (F(0), f'({怎}) 沒有變')
    if not 差 or (求['往'] and (差 > 0) != (求['往'] == '升')) or (not 求['往'] and len(變們) != 1):
        raise _不會('問的方向跟變的不一樣，或變了不只一次')
    return (abs(差), f'({怎}) 跟原來差')

def _是量(們: list, 求: dict) -> bool:
    幾 = lambda k: sum((種 == k for 種, _ in 們))
    return bool(幾('變量') and 幾('說量') and (not 幾('說價')) and (求['問'] in ('剩', '差')) and (幾('背景句') <= 幾('說量') + sum((種 == '變量' and d['種'] == '個' for 種, d in 們))))

def _換了一樣(價: dict, 變們: list, 問: str) -> str:
    問們 = {_幹(w) for w in re.findall('[a-z]+', 問.lower())}
    頭 = lambda s: s.split()[-1] if s else ''
    from . import 退和減
    if (別 := next((d['誰'] for d in 變們 if d['誰'] and d.get('說', '').endswith(' off') and 退和減.不是同一樣(_幹(頭(d['誰'])), _幹(頭(價.get('什麼', ''))))), '')):
        return 別
    if not 頭(價.get('什麼', '')) or 頭(價['什麼']) in 問們:
        return ''
    return next((頭(d['誰']) for d in 變們 if d['誰'] and 頭(d['誰']) in 問們 and (頭(d['誰']) != 頭(價['什麼']))), '')

def _算量(說們: list, 變們: list, 求: dict) -> tuple:
    if len(說們) != 1 or not any((d['種'] == '成' for d in 變們)) or any((d['什麼'] not in ('', 說們[0]['什麼']) for d in 變們)):
        raise _不會('不是同一種東西在變，或全是幾個幾個的')
    起 = 現 = F(說們[0]['幾'])
    for d in 變們:
        幅 = F(d['幾']) * (現 if d['種'] == '成' else 1)
        現 = 現 + 幅 if d['往'] == '升' else 現 - 幅
        if 現 < 0 or 現.denominator != 1:
            raise _不會('變成負的，或不是整個的')
    怎 = f'{起} 變了 {len(變們)} 次'
    if 求['問'] == '剩' and 說們[0]['什麼'] in {_幹(w) for w in re.findall('[a-z]+', 求['問什麼'].lower())}:
        return (現, 怎)
    if 求['問'] != '差' or 現 == 起 or (求['往'] and (現 > 起) != (求['往'] == '升')):
        raise _不會('問的不是這堆東西變成幾個')
    return (abs(現 - 起), 怎)

def _倒推(價們: list, 變們: list, 先: int, 哪=None) -> tuple:
    if len(價們) != 1 or (價們[0][0] < 先 and 價們[0][1]['怎樣'] != '後'):
        raise _不會('變完多少，看不出來')
    末 = 價們[0][1]['多少']
    b, a = (_每步(F(x), 變們)[-1] for x in (0, 1))
    if a - b <= 0:
        raise _不會('打折打到零')
    現 = (F(末) - b) / (a - b)
    值們 = _每步(現, 變們)
    if 現 <= 0:
        raise _不會('倒回去是零或負的')
    if 哪:
        return _那次(值們, _是哪次(變們, 哪), 哪)
    return (現, f'{末} 倒回去 {len(變們)} 次')

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
