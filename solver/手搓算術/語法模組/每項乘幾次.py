# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_數 = '\\d+(?:\\.\\d+)?'
_時段 = '(?:second|minute|hour|day|week|month|year)'

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _式(類: str) -> str:
    return f"\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b"

def _有(類: str, 文: str):
    return re.search('(?i)' + _式(類), 文)

class _聽不懂(Exception):
    pass

def _單(w: str) -> str:
    import 詞形
    w = w.lower()
    return 'hour' if w == 'hours' else 詞形.幹(w) or (w[:-1] if w.endswith('s') else w)

def _每() -> str:
    return f"(?:{字式('每一個')}|an?)"

@lru_cache(256)
def _清(題: str) -> str:
    import 換成問的單位
    import 數詞
    import 裝多少的說法
    import 長方水箱
    文 = re.sub('\\s+', ' ', 題.strip())
    文 = re.sub('\\$ ?(\\d[\\d,]*(?:\\.\\d+)?)', lambda m: m[1].replace(',', '') + ' dollars', 文)
    文 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 文)
    文 = re.sub('(?<=[a-zA-Z])/(min|minute|hr|hour|sec|second|day|week|month)\\b', lambda m: ' per ' + {'min': 'minute', 'hr': 'hour', 'sec': 'second'}.get(m[1], m[1]), 文)
    文 = 換成問的單位.寫全(裝多少的說法.寫完整(文))
    文 = re.sub('(?i)\\bhalf an hour\\b', '30 minutes', 長方水箱.寫成數(文))
    文 = re.sub(f'(?i)\\b({數詞.串(數詞.次數詞)}) (?={_每()} )', lambda m: f'{數詞.次數詞[m[1].lower()]} times ', 文)
    文 = re.sub(f'(?i)\\b(for|after|in) (?:one|an?) ({_時段})\\b', '\\1 1 \\2', 文)
    文 = re.sub('(?i)\\b(?:a |one |1 )?1/(\\d+) of an hour\\b', lambda m: f'{60 // int(m[1])} minutes' if 60 % int(m[1]) == 0 else m[0], 文)
    文 = re.sub(f'(?i)(\\d+ times {_每()} {_時段}\\b.*?\\. )Each [a-z]+ (?:takes|is|lasts) ({_數} [a-z]+)(?: long)?\\.', '\\1It is \\2 each time.', 文)
    文 = re.sub(f'({_數}) and ({_數}) ([a-z]+(?: of [a-z]+)?)( {_每()} {_時段}\\b)', '\\1 \\3\\4 and \\2 \\3\\4', 文)
    件 = f'{_數}(?: (?:{_數}-)?(?!per\\b|each\\b|every\\b|for\\b|and\\b|in\\b)[a-z]+(?:-[a-z]+)?){{1,3}}'
    return re.sub(f'(?<!for )(?<!first )(?<!next )(?<![\\d.])({件}) and ({件})( {_每()} {_時段}\\b)', '\\1\\3 and \\2\\3', 文)

def _往哪(片: str) -> int:
    import 到那麼多
    import 裝多少的說法
    if _有('本來有的', 片):
        return 2
    if _有('花掉的', 片):
        return -1
    if _有('多出來的', 片):
        return 1
    return 裝多少的說法.往哪(片) or 到那麼多.往哪(片)

def _原(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w) or 詞形.幹(w) or w

@lru_cache(512)
def _實字(句: str) -> frozenset:
    return frozenset((_原(w) for w in re.findall("(?<![A-Za-z'])[a-z]{3,}\\b", 句) if not _有('小字', w)))

def _主詞(句: str) -> str:
    import 詞形
    字們 = re.sub('^(?:[A-Z][a-z]+ (?:day|week|month|hour|year|morning), |[A-Z][a-z]+ [^,]*\\d[^,]*, |(?:Then|Also|And|In addition),? )', '', 句).split()
    出 = []
    for i, w in enumerate(字們[:6]):
        低 = w.lower().strip(',.')
        if i and (低 in ('has', 'have', 'had', 'is', 'are', 'was', 'were', 'also', 'can', 'will', 'must', 'needs', 'need', 'plans', 'wants', 'should', 'at', 'on', 'of', 'to') or (低 != 詞形.幹(低) and 詞形.動詞原形(低)) or (len(低) > 4 and 低.endswith('ed'))) or re.match('\\d', 低):
            break
        出.append(低)
    名 = ' '.join((w for i, w in enumerate(出) if i or w not in ('the', 'a', 'an', 'each', 'every')))
    return '' if 名 in ('he', 'she', 'it', 'they', 'there', '') else 名

def _換算(文: str) -> dict:
    出 = {}
    for m in re.finditer(f'(?i)\\b(month|year|week)s?\\b[^.;]*?\\b(?:has|have|is|with)(?: exactly)? ({_數}) ({_時段})s?\\b', 文):
        出[m[1].lower(), m[3].lower()] = F(m[2])
    for m in re.finditer(f'(?i)\\bthere are ({_數}) ({_時段})s in (?:a|1|each|every) ({_時段})\\b', 文):
        出[m[3].lower(), m[2].lower()] = F(m[1])
    if (m := re.search('(?i)\\bmonths?,? \\((\\d+) days\\)', 文)):
        出['month', 'day'] = F(m[1])
    return 出

def _幾次(幾: F, 從: str, 到: str, 說過: dict, 用了: set) -> F:
    import 換成問的單位
    if 從 == 到:
        return 幾
    for (a, b), n in 說過.items():
        if a == 從 and (a, b) not in 用了:
            try:
                記 = {*用了, (a, b)}
                出 = _幾次(幾 * n, b, 到, 說過, 記)
                用了 |= 記
                return 出
            except _聽不懂:
                continue
    if {'month', 'year'} & {從, 到} and {從, 到} != {'month', 'year'}:
        raise _聽不懂
    短 = ('second', 'minute', 'hour')
    if (從 in 短) != (到 in 短) and (not any(((a in 短) != (b in 短) for a, b in 說過))):
        raise _聽不懂
    if (n := 換成問的單位.倍(從, 到)) is not None:
        return 幾 * n
    for a, b in 說過:
        if (a, b) not in 用了 and a != 從 and (not {'month', 'year'} & {從, a}) and ((n := 換成問的單位.倍(從, a)) is not None) and (n > 1):
            return _幾次(幾 * n, a, 到, 說過, 用了)
    raise _聽不懂

def _切段(句: str) -> list:
    return [x.strip(' ,.;') for x in re.split('(?i)[;,] (?:and |but |while |then )*(?=[^,;]*\\d)|;| while | but (?=[^,;]*\\d)|,? and (?:then )?(?=[^,;]*\\d)', 句) if re.search('\\d', x)]

def _讀(句們: list, 說過: dict, 整: str) -> tuple:
    項們, 共 = ([], [])
    每式 = f'{_每()} (?P<每>[a-z]+)\\b'
    for 句 in 句們:
        頭 = re.match(f"(?i){字式('每一個')} (?P<每>{_時段}|weekday), ", 句)
        頭每 = 頭['每'].lower() if 頭 else ''
        上向 = 0
        if (m := re.match(f"(?i)after ({_數}) ({_時段})s?, (?P<誰>(?:the |an? )?[a-z ]+?) {_式('停了')}(?P<再>.*)$", 句)):
            再 = re.search(f'(?i)\\bfor ({_數}) (?:more |another )?({_時段})s?(?: more)?\\b', m['再'])
            停的 = [x for x in 項們 if re.search(f"(?i)\\b{m['誰'].split()[-1]}", x['片'])]
            if not 再 or len(停的) != 1 or any((x['次'] for x in 項們 if x['每'])) or (_單(再[2]) != _單(m[2])):
                raise _聽不懂
            for x in 項們:
                if x['每']:
                    x['次'] = (F(m[1]) + (0 if x is 停的[0] else F(再[1])), _單(m[2]))
            continue
        for 片 in _切段(句[頭.end():] if 頭 else 句):
            這段, 用過, 幾人 = ([], [], F(1))
            if (m := re.match(f'(?:The )?({_數}) (?:[a-z]+ )??[a-z]+ each (?=[a-z]+ {_數})', 片)):
                幾人, 片 = (F(m[1]), 片[m.end():])
            for m in re.finditer(f'(?:(?P<乘>{_數}) )?(?P<數>{_數})-(?P<單>{_時段}) (?P<物>[a-z]+)', 片):
                這段.append({'數': F(m['數']), '物': _單(m['單']), '乘': F(m['乘'] or 1), '處': m.span()})
                用過.append(m.span())
            for m in re.finditer(f'(?P<數>{_數}) (?P<更>more |extra )?(?P<物>[a-z]+)(?: of (?P<質>[a-z]+))?', 片):
                if any((a <= m.start() < b for a, b in 用過)):
                    continue
                這段.append({'數': F(m['數']), '物': _單(m['物']), '質': _單(m['質']) if m['質'] else '', '乘': F(1), '處': m.span(), '更': bool(m['更'])})
                用過.append(m.span())
            if len(re.findall(f'(?<![\\w.]){_數}', 片)) != sum((len(re.findall(f'(?<![\\w.]){_數}', 片[a:b])) for a, b in 用過)):
                raise _聽不懂
            這段.sort(key=lambda x: x['處'])
            新 = []
            for i, x in enumerate(這段):
                尾 = 片[x['處'][1]:這段[i + 1]['處'][0] if i + 1 < len(這段) else len(片)]
                前 = 片[這段[i - 1]['處'][1] if i else 0:x['處'][0]]
                x['每'] = ''
                x['更'] = x.get('更') or bool(re.match(' more\\b', 尾))
                if (每 := re.match(f'(?i)(?: (?!for\\b|in\\b|after\\b)[a-z]+){{0,3}}? {每式}', 尾)) and (not (x['物'] in ('time',) and False)):
                    x['每'] = 每['每'].lower()
                    if re.match(f'(?i) {_時段}s?\\b', 尾[每.end():]):
                        raise _聽不懂
                    x['每'] = 'day' if _有('一天裡的', x['每']) else x['每']
                elif re.search(f"(?i)\\bon ({_式('星期')[2:-2]})", 尾):
                    x['每'], x['乘'] = ('week', x['乘'])
                elif re.search('(?i)\\b(?:for|after|in|over|during|of|lasts?|works?|worked)(?: the| a period of)?(?: first| next| last| another| about)? $', 前) and re.fullmatch(_時段, x['物']):
                    首 = bool(re.search('(?i)\\bfirst $', 前))
                    主 = next((y for y in reversed(新) if not y['次']), None)
                    if 主 and (not 主['每']) and 項們 + 新[:-1] and re.search('(?i)\\bfor the (?:next|last|remaining|other) $', 前):
                        主['每'] = x['物']
                    if 主 and 主['每']:
                        主['次'], 主['首'] = ((x['數'], x['物']), 首)
                    elif 主:
                        raise _聽不懂
                    else:
                        共.append((x['數'], x['物'], 句))
                    continue
                elif 頭每:
                    x['每'] = 頭每
                if x['每'] == 'weekday':
                    x['每'], x['乘'] = ('week', x['乘'] * 5)
                if x['物'] == 'time' and x['每']:
                    說過[x['每'], 'time'] = x['數']
                    if 新 and (not 新[-1]['每']):
                        新[-1]['每'] = 'time'
                    continue
                if _有('不是東西', x['物']):
                    raise _聽不懂
                if not x['每'] and x['數'] == 1 and (x['物'] not in ('dollar', 'hour')):
                    continue
                if 幾人 != 1 and (not x['每']):
                    raise _聽不懂
                x['乘'] = x['乘'] * 幾人
                x.update(次=None, 首=False, 餘=bool(x['每'] and (_有('以後的', 尾) or _有('以後的', 前))), 片=片, 句=句)
                新.append(x)
            for x in 新:
                x['向'] = _往哪(片) or 上向
            if 新:
                上向 = 新[-1]['向']
            項們 += 新
        同句 = [x for x in 項們 if x['句'] == 句]
        if len(同句) > 1 and 同句[-1]['每'] and re.search(f'(?i)\\b{_每()} (?:[a-z]+)\\.?$', 句):
            for x in 同句[:-1]:
                if not x['每'] and x['物'] == 同句[-1]['物'] != 'dollar':
                    x['每'], x['次'] = (同句[-1]['每'], 同句[-1]['次'])
    for x in [x for x in 項們 if x['每'] and x['物'] != x['每'] and any((y['每'] == x['物'] for y in 項們))]:
        if x['次'] or (x['每'], x['物']) in 說過:
            raise _聽不懂
        說過[x['每'], x['物']] = x['數'] * x['乘']
        項們.remove(x)
    if any((x['每'] == 'day' for x in 項們)) and _有('星期', 整) and (not ((那幾天 := [x for x in 項們 if _有('星期', x['句'])]) and all((x['更'] and (not x['每']) for x in 那幾天)) and (len(re.findall('(?i)' + _式('星期'), 整)) == len(那幾天)))):
        raise _聽不懂
    每的 = {x['物'] for x in 項們 if x['每']}
    return ([x for x in 項們 if x['每'] or x['物'] in 每的 or x['數'] not in (sum((1 for y in 項們 if y['每'] and y['句'] == x['句'] and (y['向'] == 向))) for 向 in (1, -1))], 共)

def _寫不成(值: F) -> bool:
    import 幾段路
    try:
        return not 幾段路.寫數(值)
    except 幾段路.聽不懂:
        return True

def _寫(值: F) -> str:
    import 幾段路
    return 幾段路.寫數(值)

def 好幾種日租(文: str) -> bool:
    return len(re.findall(f'(?i)\\bcosts? (?:\\$ ?{_數}|{_數} dollars?) {_每()} {_時段}\\b', 文)) > 1

def 先算(題: str, 問一題) -> str:
    import 題文正規
    if __import__('概念.行成事實_流進流出', fromlist=['x']).還有一條沒說多快(題文正規.切句(題) or []):
        return ''
    if re.search('[\\u4e00-\\u9fff%:]', 題) or not re.search(f"(?i)\\b{_每()} (?:[a-z]+)|\\d+ {_時段}s\\b|/(?:min|h)|\\b{字式('每一個')}\\b|weekday", 題):
        return ''
    from 概念 import 哪天幾個, 哪樣的價錢
    from 概念.每一個都這樣 import 問其中一個
    題 = 問其中一個(題)
    try:
        import 幾段路
        from 概念 import 收費
        if 收費.費沒說多少(題) or 收費.運費沒說多少(題):
            return ''
        出 = _先算(題, 問一題)
        if 出 and (哪天幾個.有除外(題) or 哪天幾個.會(題)):
            return ''
        return '' if 出 and 哪樣的價錢.題裡只要其中一樣(題) else 出
    except (_聽不懂, 幾段路.聽不懂):
        return ''

def _剩的賣掉(文: str, 問一題) -> str:
    import 題文正規
    *句, 問 = 題文正規.切句(文)
    賣 = [(i, m) for i, x in enumerate(句) if (m := re.fullmatch(f'(?i)[A-Z][A-Za-z ]*? sells? (?:the (?:remaining|rest of the|other)|all the remaining) ([a-z]+) (?:for|at) ({_數}) dollars (?:each|apiece|per [a-z]+)\\.', x))]
    if len(賣) != 1 or not _有('問錢', 問) or re.search('\\d', 問):
        return ''
    i, m = 賣[0]
    if not (小 := _先算(' '.join([*句[:i], *句[i + 1:], f'How many {m[1]} are left?']), 問一題)) or (果 := 問一題(小))['判'] != '答':
        return ''
    return f"Tom sells {_寫(F(str(果['答'])))} {m[1]} for {m[2]} dollars each. How much money does Tom get?"

def _不做的日子(句: str) -> str:
    m = re.match(f"(?i)(?P<誰>[A-Za-z ]+?) (?:(?:does|do|did) not\\b|doesn't|skips?|takes?|has)\\b[^.]*? (?P<幾>[1-6]) days?(?P<休> off)? {_每()} week(?P<休二> off)?\\.?$", 句)
    if not m or not (m['休'] or m['休二'] or re.search("(?i) not\\b|n't|skip", 句)):
        return 句
    return f"{m['誰']} works {7 - int(m['幾'])} days each week."

def _有幾個人(句們: list) -> tuple:
    每人 = {_單(m[1]) for x in 句們 for m in re.finditer('\\b[Ee]ach ([a-z]+) (?!of\\b)(?=[a-z]+ )', x) if not re.fullmatch(_時段 + '|time|weekday', m[1])}
    留, 人 = ([], {})
    for x in 句們:
        m = re.fullmatch(f"[A-Z][A-Za-z' ]*? ({_數}) (?:more |new |additional |extra )?([a-z]+)\\.?", x)
        if m and _單(m[2]) in 每人 and (not re.search('(?i)\\beach\\b', x)):
            if _往哪(x) == -1:
                raise _聽不懂
            人[_單(m[2])] = 人.get(_單(m[2]), 0) + F(m[1])
        else:
            留.append(x)
    if 人 and set(人) != 每人:
        raise _聽不懂
    return (留, 人) if 人 else (句們, {})

def _先算(題: str, 問一題) -> str:
    import 題文正規
    import 問句讀法
    文 = _清(題)
    if (賣 := _剩的賣掉(文, 問一題)):
        return 賣
    if re.search('(?i)\\d[^.?!]*,? or (?:for |only )?\\$? ?\\d[\\d.]* ?(?:dollars |cents )?(?:per|an?|each|for)\\b[^?]*?\\.', 文):
        return ''
    *句, 問 = 題文正規.切句(文)
    問 = re.sub(f"(?i)^(?:{'|'.join((re.escape(w) for w in 問句讀法.載()['命令詞']))}) ((?:the|his|her|its|their) [^?]+?)[.?]$", 'What is \\1?', 問)
    if (m := re.match('(?i)(?P<件>if [^?]*?\\d[^?]*?), (?P<問>(?:how|what) [^?]*\\?)$', 問)):
        句, 問 = ([*句, re.sub('(?i)^if ', '', m['件']) + '.'], m['問'])
    比 = re.search('(?i)\\bhow (?:much|many) more\\b.*?\\b(?:does|do|did|will|has) ([A-Z][a-z]+)\\b.*? than ([A-Z][a-z]+)\\b', 問)
    if 比:
        問 = re.sub(f' than {比[2]}\\b(?: (?:does|do|did|will|has))?', '', 問)
    if not 比 and re.search('(?i)\\bhow (?:many|much) more\\b', 問) or any((w not in ' '.join(句) for w in re.findall('\\b[A-Z]?[a-z]+ [A-Z]\\b', 問))) or _有('旁人', ' '.join(句)) or re.search(f"(?i)\\b(?:does|did|will|do) (?:{字式('每一個')}) ", 問):
        return ''
    句 = [_不做的日子(x) for x in 句]
    省 = re.search(f'(?i)\\bsave\\b.*\\bby the ({_時段})\\b', 問)
    句, 人 = _有幾個人(句)
    if any((re.search(f'(?i)\\b(?:one|1|an?|each) (?:of the )?{w}\\b', 問) for w in 人)):
        人 = dict.fromkeys(人, F(1))
    if not 句 or not 問.endswith('?') or _有('看不懂', ' '.join((x for x in 句 if re.search('\\d', x) or not _有('星期', x)))) or _有('看不懂', re.sub('(?i)\\bmust\\b', '', 問)):
        return ''
    句 = [re.sub('^[A-Z][a-z]+ and [A-Z][a-z]+ each (?=[a-z]+ \\d)', '2 people each ', x) for x in 句]
    if any((not re.search('\\d', x) and _往哪(x) and (not _有('星期', x)) for x in 句)):
        return ''
    from 基本.查 import 用處的字
    if any((_往哪(x) and {*re.findall('[a-z]+', x)} & 用處的字('沒說幾個') - {'much', 'most', 'any'} for x in 句)):
        return ''
    說過 = _換算(' '.join(句))
    句 = [x for x in 句 if re.search('\\d', x) and (not re.fullmatch(f'(?i)(?:all |each |every |a |1 )?(?:month|year|week)s? (?:has|have|is) (?:exactly )?\\d+ {_時段}s?\\.|(?i:there are) \\d+ {_時段}s in (?:a|1|each|every) {_時段}\\.?', x))]
    項們, 共 = _讀(句, 說過, 文)
    問共 = [(F(m[1]), _單(m[2]), '') for m in re.finditer(f'({_數}) ([a-z]+)', 問) if m[1] != '1' or re.fullmatch(_時段, m[2])]
    if not 問共 and (m := re.search(f'(?i)\\b{_每()} ({_時段})\\b|\\bdaily\\b', 問)):
        問共 = [(F(1), _單(m[1] or 'day'), '')]
    if not 問共 and (not 共) and (m := re.search(f'(?i)\\b(?:this|the whole|the entire) ({_時段})\\b', 問)):
        問共 = [(F(1), _單(m[1]), '')]
    import 兩個在動
    if any((兩個在動.是長度(x['物']) and x['每'] in ('second', 'minute', 'hour') for x in 項們)):
        return ''
    if len(共) == 1 and (not 問共):
        事 = 共[0][2]
        if _有('旁人', 事) or (not _有('一直在做', 事) and (not (len(項們) > 1 and re.search('(?i)\\bboth\\b', 事))) and (not _實字(事) & (frozenset().union(*(_實字(x['句']) for x in 項們 if x['每'] and x['句'] != 事)) | _實字(問))) and (not any((x['句'] == 事 for x in 項們)))):
            return ''
    if 好幾種日租(文):
        項們 = _說到的那幾項(項們, f"{(共[0][2] if 共 else '')} {問}")
    共 = [*共, *問共]
    都是時間 = len(項們) > 1 and (not 共) and all((not x['每'] and re.fullmatch(_時段, x['物']) and (x['句'].split()[0] == 項們[0]['句'].split()[0]) for x in 項們)) and _有('問總共', 問)
    if len(共) > 1 or (not 都是時間 and (not any((x['每'] for x in 項們)))):
        return ''
    for x in 項們 if 人 else ():
        們 = {_單(m[1]) for m in re.finditer('\\b[Ee]ach ([a-z]+)\\b', x['句'])} & set(人) or (set(人) if len(人) == 1 else set())
        if len(們) != 1:
            raise _聽不懂
        x['乘'] *= 人[們.pop()]
    if 省:
        if len(項們) != 2 or not all((x['每'] for x in 項們)) or [x['每'] for x in 項們].count(省[1].lower()) != 1:
            return ''
        for x in 項們:
            x['片'] = '照月付' if x['每'] == 省[1].lower() else '照週付'
        比 = ('', '照週付', '照月付')
    return _寫題(項們, 共[0] if 共 else None, 說過, 問, 比, 問一題)

def _說到的那幾項(項們: list, 後來說的: str) -> list:
    字們 = [_實字(x['片']) for x in 項們]
    獨有 = [w.difference(*(v for j, v in enumerate(字們) if j != i)) for i, w in enumerate(字們)]
    中 = [x for x, w in zip(項們, 獨有) if w & _實字(後來說的)]
    return 中 if 中 and len(中) < len(項們) and all(獨有) and all((x['每'] for x in 項們)) else 項們

def _問對東西(項們: list, 問: str) -> bool:
    import 換成問的單位
    from 大類小類 import 是一種
    m = re.search('(?i)\\bhow (?:(?P<多>much)(?: more)?(?: (?P<什>[a-z]+))?|many (?:more |total )?(?P<物>[a-z]+)(?: of (?P<質>[a-z]+))?)\\b', 問)
    物們 = {x['物'] for x in 項們}
    錢 = 物們 <= {'dollar', 'cent'}
    if not m:
        return bool(_有('問總共', 問)) and len(物們) == 1
    if m['多']:
        if m['什'] in ('time',):
            return False
        return len(物們) == 1 and (錢 or (bool(m['什']) and (all((x.get('質') in ('', None, _單(m['什'])) for x in 項們)) and 換成問的單位.倍(next(iter(物們)), next(iter(物們))) is not None)))
    問物 = _單(m['物'])
    if not all((x['物'] == 問物 or (x['物'] not in ('dollar', 'hour', 'minute') and 問物 not in ('unit', 'thing', 'object', 'kind') and 是一種(x['物'], 問物)) for x in 項們)):
        if 問物 in ('piece', 'item') and re.search('(?i)\\bpieces of ([a-z]+)', 問):
            種 = _單(re.search('(?i)\\bpieces of ([a-z]+)', 問)[1])
            return all((是一種(x['物'], 種) for x in 項們))
        return False
    質們 = {x['質'] for x in 項們 if x.get('質')}
    return not 質們 or not m['質'] or all((q == _單(m['質']) or 是一種(q, _單(m['質'])) for q in 質們))

def _寫題(項們: list, 共: tuple | None, 說過: dict, 問: str, 比=None, 問一題=None) -> str:
    import 換成問的單位
    import 句子成分
    import 文法部件
    原來 = ''
    if (m := re.search('(?i)\\bhow many (?:more |total )?([a-z]+)', 問)):
        for x in 項們:
            if (n := 換成問的單位.倍(x['物'], m[1])) is not None and n < 1 and (len({y['物'] for y in 項們}) == 1) and any((_寫不成(y['數'] * n) for y in 項們)):
                原來 = x['物']
                break
            if n is not None and n != 1:
                x['數'], x['物'] = (x['數'] * n, _單(m[1]))
    if (質 := re.search('(?i)\\bhow (?:many|much) [a-z]+ of ([a-z]+)', 問)) and len({x.get('質') for x in 項們}) > 1 and all((x.get('質') for x in 項們)) and (那種 := [x for x in 項們 if x['質'] == _單(質[1])]):
        項們 = 那種
    if (物 := re.search('(?i)\\bhow many (?:more |total )?([a-z]+)', 問)) and (那樣 := [x for x in 項們 if x['物'] == _單(物[1])]) and all((x['每'] for x in 項們)) and (len(那樣) < len(項們)):
        項們 = 那樣
    if 原來:
        for x in 項們:
            x['物'] = _單(m[1])
    if not _問對東西(項們, 問) or (_有('問別的', 問) and any((x['每'] for x in 項們))):
        return ''
    人們 = {w for x in 項們 for w in re.findall('\\b[A-Z][a-z]+\\b', x['句']) if 句子成分.是人名(w)}
    問人 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 問) if w in 人們}
    if 比:
        for x in 項們:
            誰 = {w for w in (比[1], 比[2]) if re.search(f'\\b{w}\\b', x['片'])}
            if len(誰) != 1 or len(項們) != 2:
                return ''
            x['向'] = 1 if 誰 == {比[1]} else -1
        if 項們[0]['向'] == 項們[1]['向']:
            return ''
    elif len(人們) > 1 and len(問人) == 1:
        return ''
    if (旁人 := {m[1].lower() for x in 項們 for m in re.finditer("\\b(?:[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[A-Z][a-z]+'s) ([a-z]+)\\b", x['句']) if '人' in 文法部件.型別(m[1])}) and (not _有('大家', 問)):
        return ''
    首 = [x for x in 項們 if x['首']]
    餘 = [x for x in 項們 if x['餘']]
    if 餘:
        if len(首) != 1 or len(餘) != 1 or (not 共) or (首[0]['次'][1] != 共[1]):
            return ''
        界, 全 = (首[0]['次'][0], 共[0])
        首[0]['次'] = (min(界, 全), 共[1])
        if 全 > 界:
            餘[0]['次'] = (全 - 界, 共[1])
        else:
            項們 = [x for x in 項們 if x is not 餘[0]]
        共 = None
    沒說 = [x for x in 項們 if x['每'] and (not x['次'])]
    if bool(沒說) != bool(共):
        return ''
    for x in 沒說:
        x['次'] = 共[:2]
    if (做 := re.search("(?i)\\b(?:does|did|do|will) [A-Za-z' ]*?\\b([a-z]+)(?: (?:in|for|after|from|each|by|at|per|on|over|during|you|with|all|every)\\b[^?]*)?\\?$", 問)) and _往哪(做[1]) < 0 and (not _有('付錢', 做[1])) and (_原(做[1]) not in frozenset().union(*(_實字(x['句']) for x in 項們))):
        return ''
    for x in 項們:
        if {y['物'] for y in 項們} <= {'hour', 'minute'}:
            x['向'] = 1
        elif x['每'] and x['向'] == 2:
            x['向'] = 0
    有 = [x for x in 項們 if x['向'] == 2]
    淨 = 比 or _有('問淨的', 問)
    if 有 and (not 比):
        if len(有) != 1 or 有[0]['每'] or 有[0] is not 項們[0] or _有('後來才有', 有[0]['句']) or (not 淨):
            return ''
        if _有('動掉的', 問):
            return ''
        質 = 有[0].get('質')
        if 質 and any(({'食物', '飲料'} & {*文法部件.型別(w)} and w != 質 for x in 項們[1:] for w in _主詞(x['句']).split())):
            return ''
        有[0]['向'] = 1
    向們 = {x['向'] for x in 項們}
    if {1, -1} <= 向們 or (有 and (not 比)):
        if 0 in 向們 or not 淨 or (_有('問剩的', 問) and -1 not in 向們):
            return ''
    else:
        if _有('問剩的', 問) or (len(向們 - {0}) == 1 and 0 in 向們 and (-1 in 向們)):
            return ''
        付 = {x['物'] for x in 項們} == {'dollar'} and 向們 == {-1}
        主們 = set() if 付 else {_主詞(x['句'] if x['片'] in x['句'][:len(x['片']) + 12] else x['片']) for x in 項們} - {''}
        if all((re.search(f'(?i)\\b{re.escape(w)}\\b', 問) for w in 主們)):
            主們 = set()
        if len(主們) > 1 and any((re.search(f'(?i)\\b{re.escape(w)}\\b', 問) for w in 主們)):
            return ''
        if len(主們) > 1 and (not _有('大家', 問) or re.search('\\b(?:does|did|will|do) (?:he|she|it|[A-Z][a-z]+)\\b', 問)):
            return ''
        for x in 項們:
            x['向'] = 1
    if len(項們) == 1 and 項們[0]['向'] < 0:
        return ''
    話, 用了 = ([], set())
    for x in sorted(項們, key=lambda x: -x['向']):
        這次 = set()
        次 = _幾次(*x['次'], x['每'], 說過, 這次) * x['乘'] if x['每'] else x['乘']
        用了 |= 這次
        動 = 'gets' if x['向'] > 0 else 'loses'
        if x['數'] <= 0 or 次 <= 0:
            return ''
        話.append(f"Tom {動} {_寫(x['數'])} points" + (f' every day for {_寫(次)} days.' if 次 != 1 else '.'))
    if 用了 != set(說過):
        return ''
    if len(話) == 1 and 'every day' not in 話[0]:
        return ''
    if 原來:
        果 = 問一題(' '.join(話) + ' How many points does Tom get in all?') if -1 not in 向們 else {'判': '拒'}
        return f"Tom works for {_寫(F(str(果['答'])))} {原來}s. How many {_單(m[1])}s does Tom work?" if 果['判'] == '答' else ''
    return ' '.join(話) + (' How many points does Tom have now?' if {1, -1} <= 向們 else ' How many points does Tom get in all?')
主詞 = _主詞
