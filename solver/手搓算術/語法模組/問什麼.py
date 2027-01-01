# -*- coding: utf-8 -*-
import json
import pathlib
import re
import 單位換算
import 答案單位
import 詞形
import 題文正規
from 基本.查 import 一開始的話
from 拔問 import 命令式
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

def _說成多少(問):
    問 = re.sub("(?i)^what (?:was|is) the ((?:[a-z]+ )?)amount of (her|his|their|[A-Z][a-z]+'s) (savings|money)\\b", lambda m: f"What were {m[2]} {m[1].lower().replace('total ', '')}{m[3]}", 問.strip())
    return re.sub('^(?:What amount(?: of money)?|What sum(?: of money)?) (?=(?:did|does|do) )', 'How much money ', 問)

def _時候尾(問):
    if (m := re.fullmatch(f"(?i)(?:what|how much) (?:was|were) (.+?) ((?:{'|'.join([一開始的話(), *_表['起初的話']])})(?: [a-z' ]+)?)\\s*\\?", 問.strip())):
        return (f'Find {m[1]}.', ' ' + m[2])
    return (re.sub("(?i)^how much (is|are|was|were) (?=(?:her|his|their|[A-Z][a-z]+'s) )", 'What \\1 ', 問), '')
_有幾個那句 = '(?i)\\b(?:has|have|had|holds?|held|contain(?:s|ed)?|carr(?:y|ies|ied)|count(?:s|ed)|(?:start|began|begin|open)[a-z]*(?: [a-z]+){0,4} with|(?:is|are|was|were)) (?:about |only )?'

def _去掉容器(身, 名):
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    種 = '重量' if 名 in _表['量']['重量'] else '容'
    器 = {d['原形'] for 句 in 題文正規.切句(身.strip(' ,.') + '.') for d in 語.取欄(list(接基本行.基本行(句)), '詞') if d['型別'] == '容器'}
    return _一(_用過(身)[種] - 器)

def _量的名字問的(題, 身, 問):
    if (件 := re.match('(?i)(if [^?]+?, )((?:what|find) .+)$', 問.strip())):
        換 = _量的名字問的(題, f'{身} {件[1]}', 件[2])
        return 件[1] + 換[0].lower() + 換[1:] if 換 else ''
    q = 問.strip().rstrip('?. ')
    頭 = '|'.join((k for 種 in ('體積', '重量') for k in _表['量'][種]))
    if (後 := re.fullmatch(f"(?i)(.*\\bthe )([a-z]+) ({'|'.join(['left', *_表['剩下']])})( in [a-z]+)", q)):
        q = f'{後[1]}remaining {後[2]}{後[4]}'
    if (剩 := re.fullmatch(f"(?i)(?:{命令式()}|what (?:is|was|will be)) the (?:{'|'.join(_表['剩下'])}) (?P<名>[a-z]+) in (?P<單>[a-z]+)", q)) and 剩['名'].lower() not in {*頭.split('|'), 'amount', 'sum', *_表['錢帳']} and (u := 單位換算.單位(剩['單'])):
        長的 = 剩['名'].lower() in ('length', 'distance')
        if not 長的 or '長' in u.dim:
            物 = '' if 長的 or 剩['名'].lower() not in 身.lower().split() else f" of {剩['名'].lower()}"
            return f"How many {剩['單']}{物} are left?"
    m = re.fullmatch(f'(?i)(?:{命令式()}|what (?:is|was|will be)) the (?P<形>[a-z]+) (?P<名>{頭}|amount|sum)(?: of (?:the )?(?P<物>[a-z]+))?(?P<做> [a-z]+ed)?(?: in (?P<單>[a-z]+))?', q)
    if not m or (m['物'] and (詞形.單(m['物']) in _數的物(身) or re.search(f"(?i)\\b{詞形.單(m['物'])} weighs? \\d", 身) or (m['物'] in _表['錢帳'] and m['名'] != 'amount'))):
        return ''
    形 = m['形'].lower()
    尾 = 'left' if 形 in _表['剩下'] else 'at first' if 形 in _表['起初'] else 'in all' if 形 in _表['合起來'] else 'now' if 形 in _表['現在'] else ''
    if not 尾 or (尾 == 'in all' and (not m['物'] or m['名'].lower() == 'capacity')):
        return ''
    單 = m['單'] or (單位(f"{身} What is the {m['名']}?") or _去掉容器(身, m['名'].lower()) if m['名'].lower() not in ('amount', 'sum') else None)
    u = 單 and 單位換算.單位(單 if ' ' not in 單 else '')
    if not u and (not (單 and 單.lower() in ('dollars', 'cents'))):
        return ''
    if u and m['名'].lower() not in ('amount', 'sum'):
        維 = next((v for k, v in _維.items() if k in u.dim), None)
        if 維 != '重量' if m['名'].lower() in _表['量']['重量'] else 維 not in ('容', '體積', '長'):
            return ''
    物 = f" of {m['物']}" if m['物'] and m['物'] not in _表['錢帳'] else ''
    if (做 := (m['做'] or '').strip()):
        return f"How many {單}{物} are {做}{(' in all' if 尾 == 'in all' else '')}?" if 尾 == 'in all' else ''
    return f"How many {單}{物} are {('there ' if 尾 != 'left' else '')}{尾}?"

def _領得完(身) -> bool:
    們 = [float(x.replace(',', '')) for x in re.findall('\\d[\\d,]*(?:\\.\\d+)?', 身)]
    return len(們) > 1 and 們[0] >= sum(們[1:])

def _起初個數問的(身, 問):
    q = 問.strip().rstrip('?.').strip()
    if not _令.match(q):
        return ''
    起 = '|'.join(_表['起初'])
    名 = '|'.join(sorted((k for k in _表['就是幾個'] if k != '說明'), key=len, reverse=True))
    q = _令.sub('', q).strip()
    誰的 = "(?P<誰>the|his|her|its|their|(?:the [a-z]+|[A-Z][a-z]+)'s)"
    m = re.fullmatch(f'{誰的} (?:{起}) (?P<名>{名}) of (?:the )?(?P<物>[a-z]+(?: [a-z]+)?)', q, re.I) or re.fullmatch(f'{誰的} (?:{起}) (?P<物>[a-z]+) (?P<名>{名})', q, re.I)
    錢 = None if m else re.fullmatch(f"{誰的} (?:(?:{起}) (?:{'|'.join(_表['錢帳'])})|(?:{'|'.join(_表['錢帳'])}) (?:at first|at the start|initially|originally))", q, re.I)
    if not m and (not (錢 and '$' in 身)):
        return ''
    物 = 錢 and 'money' or m['物']
    if m and 詞形.單(物.split()[-1].lower()) not in _數的物(身):
        return ''
    物 = next((w for w in re.findall('[a-z]+', 身.lower()) if w != 物 and 詞形.單(w) == 物), 物)
    誰 = (錢 or m)['誰']
    if 誰.lower() == 'the':
        有 = re.findall('\\b([Hh]e|[Ss]he|[A-Z][a-z]+) (?:now )?(?:has|had) (?:only )?\\$?\\d', 身)
        誰 = 有[-1].lower() if 有 and 有[-1].lower() in ('he', 'she') else 有[-1] if 有 else ''
    主 = {'her': 'she', 'his': 'he', 'its': 'it', 'their': 'they'}.get(誰.lower(), re.sub("'s$", '', 誰))
    頭 = 'How much money' if 錢 else f'How many {物}'
    return f'{頭} did {主} have at first?' if 主 else f"{頭} {('was' if 錢 else 'were')} there at first?"

def _名字問的(身, 問):
    q = 問.strip().rstrip('?.').strip()
    if (尾 := re.search(' in ([a-z]+)$', q)) and (__import__('詞形').幹(尾[1]) or 尾[1]) in _數的物(身):
        q = f'{q[:尾.start()]} of {尾[1]}'
    有幾次 = sum((len(re.findall(f'{式}(?:{_數字式()})\\b', 身.replace('$', ''))) for 式 in (_有幾個那句, '(?i)\\b(?:his|her|its|their|my) original ')))
    if 有幾次 != 1:
        return ''
    if (m := re.fullmatch(f"(?i)(how many [a-z]+(?: [a-z]+)?) (?:are|remain) (?:(?:still|left|now|there) )*(?:{'|'.join(_表['在那裡的話'])})(?: now)?", q)):
        處 = re.search(' (?:in|on|at) (?:the|his|her|their|its) ([a-z]+)$', re.sub(' now$', '', q))
        if 處 and re.search(f'\\b(?:to|into|onto) (?:the|his|her|their) {處[1]}\\b', 身):
            return ''
        return f'{m[1]} are there now?'
    if (m := re.fullmatch('(?i)how much (?:of the )?([a-z]+) (?:is|are) (?:still )?(?:left|remaining)|how much ([a-z]+) remains?', q)) and _表['就是幾個'].get((m[1] or m[2]).lower()) == '' and (len((物們 := _數的物(身))) == 1):
        return f'How many {答案單位._複(next(iter(物們)))} are there now?'
    現, 名 = ('|'.join(_表['現在']), '|'.join(sorted((k for k in _表['就是幾個'] if k != '說明'), key=len, reverse=True)))
    錢 = '|'.join(_表['錢帳'])
    m = re.fullmatch(f"(?P<誰>the|his|her|its|their|(?:the [a-z]+|[A-Z][a-z]+)'s)(?P<時>(?: (?:{現}))*) (?:(?P<主>[a-z]+) )??(?P<名>{名}|{錢})(?: of (?:the )?(?P<物>[a-z]+(?: [a-z]+)?))?(?P<處> (?:in|on|at) (?:the|his|her|its|their) [a-z ]+?)?(?P<今> now| in the end| at the end)?", _令.sub('', q).strip()) if _令.match(q) else None
    if not m or not (m['時'] or m['今'] or m['主'] or (m['名'] == 'total') or (m['誰'] != 'the')):
        return ''
    if re.search(f"(?i)\\b{m['名']}\\b[^.?!]* (?:was|is) \\$?[\\d,]+(?: [a-z]+)?[.!]", 身) or (m['名'] == 'balance' and re.search('(?i)\\b(?:accounts?|bank)\\b', 身) and (not _領得完(身))):
        return ''
    誰, 主 = (m['誰'], m['主'])
    if 誰 == 'the' and (主 or m['物']) and re.search(f"(?i)\\b(?:an?|the) (?:[a-z]+ )?{主 or m['物']} {_有幾個那句[4:]}", 身):
        誰 = f"the {主 or m['物']}"
        主 = 物 = None
    elif 主:
        return ''
    else:
        物 = m['物']
    物們 = _數的物(身)
    if m['名'].lower() in _表['錢帳'] or (not 物們 and (not 物) and (_用過(身)['錢'] == {'dollar'})):
        if 物 or _用過(身)['錢'] != {'dollar'} or (m['名'] == 'amount' and 物們) or re.search('(?i)\\bbalance\\b', 身):
            return ''
        什麼 = 'How much money'
    else:
        定 = _表['就是幾個'].get(m['名'].lower(), '')
        物 = 物 or 定 or (答案單位._複(next(iter(物們))) if len(物們) == 1 else '')
        if not 物 or 答案單位._單(物.split()[-1]) not in 物們:
            return ''
        什麼 = f'How many {物}'
    if 誰 == 'the':
        return f"{什麼} are there{m['處'] or ''} now?" if 什麼 != 'How much money' else ''
    主 = {'her': 'she', 'his': 'he', 'its': 'it', 'their': 'they'}.get(誰, re.sub("'s$", '', 誰))
    return f"{什麼} {('do' if 主 == 'they' else 'does')} {主} have now?"

def 入會的人(題):
    身, 問 = _拆(題)
    if not re.search('(?i)\\bmember(?:s|ship)?\\b', 問) or not re.search('(?i)\\bmember(?:s|ship)?\\b', 身):
        return 題
    return re.sub(f'(?i)\\b({_數字式()}(?: new| more)*) (?:people|persons|person|students|swimmers|adults|kids|children)(?= (?:then |later |also )*(?:joined|left|quit|signed up|resigned)(?! (?:him|her|them|it|for)\\b))', '\\1 members', 題)

def _這些以後(問):
    if re.search('(?i)\\b(?:did|will|was|were)\\b', 問) or not re.search('(?i)\\b(?:are|is|have|has|own|owns|remain|remains)\\b', 問):
        return 問
    新 = re.sub('(?i),? after (?:all )?(?:of )?(?:these|those|this|that)(?: (?:changes?|events?|purchases?|payments?|trades?|time|day|sales?|moves?))?\\?$', ' now?', 問.strip())
    return re.sub('(?i)\\bnow (.*)now\\?$', 'now \\1?', 新).replace(' ?', '?') if 新 != 問.strip() else 問

def 照題(題):
    身0, 問0 = _拆(題)
    if 身0 and (新問 := _這些以後(問0)) != 問0:
        題 = f'{身0} {新問}'
    if re.search('(?i)\\bthe (?:[a-z]{3,}er|[a-z]{3,}est|middle) (?:number|integer)\\s*[?.]\\s*$', 題):
        return 題
    身, 問 = _拆(題)
    if (m := re.fullmatch('(?i)what (?:is|was|will be) (his|her|their) total( bill)?\\?', 問.strip())) and re.search('\\$|\\bdollars?\\b', 身) and re.search('(?i)(?:\\$ ?[\\d.]+|[\\d.]+ dollars?) (?:each|apiece|per)\\b', 身) and (not any((__import__('基本.查', fromlist=['動作類']).動作類(詞形.動詞原形(w) or w) == '用錢換出去' for w in re.findall('[a-z]+', 身)))):
        return f"{身} How much {('do they' if m[1].lower() == 'their' else 'does he' if m[1].lower() == 'his' else 'does she')} pay in total?"
    新 = _照題(題)
    if 新 != 題 and re.search('(?i)\\bnew\\b', 問) and (not re.search(f'{_有幾個那句}(?:{_數字式()})\\b', 身.replace('$', ''))):
        return 題
    if 新 == 題:
        if 身 and '?' not in 身 and (換 := (_量的名字問的(題, 身, 問) or _起初個數問的(身, 問) or _名字問的(身, 問))):
            return f'{身} {換}'
    return 新

def _照題(題):
    身, 問 = _拆(題)
    if (新問 := _說成多少(問)) != 問.strip():
        換過 = 照題(f'{身} {新問}')
        return 換過 if '$' in 身 or 'dollar' in 身 else 題
    問, 起初尾 = _時候尾(問)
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
    if 頭 not in _表['個數'] and 頭 not in _表['錢帳'] or (起初尾 and 時):
        return 題
    if 起初尾:
        時.add('起初')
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
        if 誰 == 'the' or 種 or _用過(身)['錢'] != {'dollar'} or re.search(_帳戶, re.sub('(?i)\\bof the balance\\b', '', 身)):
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
        新 = f"{物} {助} {主} have{(起初尾 or ' at first' if '起初' in 時 else '')}{(' in total now' if 合 and '現在' in 時 else ' altogether' if 合 else ' now' if '現在' in 時 else '')}?"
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
