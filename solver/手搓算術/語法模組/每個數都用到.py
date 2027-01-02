# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
跟著變的 = ('比較', '取分', '變價', '升降', '尺寸')
_常 = tuple((F(x) for x in (1, 2, 7, 12, 24, 30, 52, 60, 100, 365, 1000, 1440, 3600)))

def 事們(表: str) -> list:
    出 = []
    for 行 in 表.split('\n'):
        if (m := re.match('\\((?!源)(\\S+) (S[\\d.]+) \\S+ (.*)\\)$', 行)):
            出.append((m[1], m[2], m[3], [abs(F(x)) for x in re.findall('(?<![^\\s(-])-?\\d+(?:/\\d+|\\.\\d+)?(?![^\\s)])', m[3])]))
    return 出

def _找得到(v, 用: set, 別的: list) -> bool:
    們 = {*別的, *_常} - {0}
    return any((u in (v, 1 - v, 1 + v) or any((u in (v * k, v / k, k / v, k * (1 + v), k * (1 - v), k + v, k - v, v - k) for k in 們)) for u in 用))

def _題數(題: str) -> list:
    import 數詞
    出 = [(m.start(), m.end(), m[0], F(m[1].replace(',', '')) / (100 if m[2] else 1)) for m in re.finditer('(?<![\\w./,])(\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?)(%| percent)?(?![\\w/]|[.,]\\d)', 題)]
    return 出 + [(m.start(), m.end(), m[0], 數詞.分數值[m[1].lower()]) for m in re.finditer(f'(?i)\\b(?:(?:a|one)[ -])?({數詞.串(數詞.分數值)})(?= of\\b)', 題) if m[1].lower() == 'half' or m[0] != m[1]]

def _換數再答(題: str, 起: int, 文: str, 再答, 頭='') -> list:
    n = F(文.replace(',', ''))
    return [再答(題[:起 - len(頭)] + 頭[頭.rfind('$'):].replace(' ', '') * ('$' in 頭) + str(x if x.denominator == 1 else float(x)) + 題[起 + len(文):]).get('答') for x in ([n + i for i in range(1, 7)] if 頭 else [n + 1, n + 2, n * 2])]

def _忽上忽下(原, 們: list) -> bool:
    try:
        值 = [F(str(x)) for x in [原, *們] if x is not None]
    except ValueError:
        return False
    差 = [b - a for a, b in zip(值, 值[1:])]
    return any((x > 0 for x in 差)) and any((x < 0 for x in 差))

def _改掉答案不動(題: str, 格: tuple, 答, 再答) -> bool:
    起, 迄, 文, _ = 格
    頭 = (re.match('[\\d,./]+', 文) or re.match('.*', 文))[0]
    if 頭[0].isdigit():
        n = F(頭.replace(',', ''))
        們 = [n * 2, n + 1] if '/' not in 頭 else [n / 2, n * F(2, 3)]
    else:
        們 = [F(1, 5), F(1, 10)]
    for 新 in 們:
        字 = str(新) if 新.denominator == 1 or '/' in 頭 or (not 頭[0].isdigit()) else str(float(新))
        新答 = 再答(題[:起] + 字 + 文[len(頭):] + 題[迄:]).get('答')
        if 新答 is not None:
            return str(新答) == str(答)
    return False

def _問的是別的(題: str, 位: int, 那筆的人: set) -> bool:
    import 題文正規
    from 做和休息 import _誰們
    句們 = 題文正規.切句(題)
    問 = 句們[-1]
    號 = lambda s: set(re.findall('\\b[A-Z][a-z]+ [A-Z]\\b', s))
    前號 = re.findall('\\b[A-Z][a-z]+ [A-Z]\\b', 題[:位])
    if 號(問) and 前號 and (前號[-1] not in 號(問)):
        return True
    東西 = {w for w in re.findall('\\bof the (?:[a-z]+ )??([a-z]+)(?= |\\?)', 問) if len(w) > 2}
    if len(東西) == 1:
        物 = next(iter(東西))
        段們 = [(m.start(), m.end(), m[0]) for m in re.finditer('[^.;]+?(?:[.;](?!\\d)| and then | and (?=(?:a|the) )|$)', 題[:題.rfind(問)] if 問 in 題 else 題)]
        這 = next((s for 起, 迄, s in 段們 if 起 <= 位 < 迄), '')
        if 這 and (not re.search(f"\\b{物}(?:'s|s)?\\b", 這)) and (not re.match('\\s*(?:It|Its|They|Their)\\b', 這)) and any((re.search(f"\\b{物}(?:'s|s)?\\b", s) for *_, s in 段們)):
            return True
    if re.search('(?i)\\b(?:bottom|base|floor|top|lid)\\b', 問) and (not re.search('(?i)\\b(?:volume|hold|surface)\\b', 問)):
        return True
    if re.search('(?i)\\b(?:original|originally|initial|initially|first|before|last|previous|yesterday|earlier|begin|beginning|start)\\b|\\b(?:in|on|during) (?!all\\b|total\\b|the (?:end|two|three)\\b)(?:the )?[A-Za-z]+(?=\\?)', 問):
        return True
    走 = 0
    for 句 in 句們:
        走 = 題.find(句, 走) + len(句)
        if 位 < 走:
            break
    if (m := re.search('(?i)\\b(?:in|on|at|inside) the (?P<樣>[a-z]+) (?P<器>[a-z]+)\\b', 問)):
        這句的 = {x.lower() for x in re.findall(f"(?i)\\b([a-z]+) {m['器']}\\b", 句)} - {'the', 'a', 'an', 'this', 'that', 'its', 'his', 'her', 'their', 'each', 'every'}
        if 這句的 and m['樣'].lower() not in 這句的 and re.search(f"(?i)\\b{m['樣']} {m['器']}\\b", 題[:題.rfind(問)] if 問 in 題 else 題):
            return True
    半 = re.search('(?i)\\b(?:how|what|by how)\\b[^?]*\\?', 問)
    誰, 那 = (set(_誰們(半[0] if 半 else 問)), set(_誰們(句)))
    return bool(誰 and (那 and (not 誰 & 那) or (那筆的人 and (not 誰 & 那筆的人))))

def _問其中一個地方(表: str) -> bool:
    寫 = {False: [], True: []}
    for 行 in 表.split('\n'):
        if 行.startswith('(源 ') and ' 持有 ' in 行:
            寫[bool(re.search('\\(文 值@\\d+ "x"\\)', 行))].append(frozenset(re.findall('\\(文 依@\\d+ "([^"]+)"\\)', 行)))
    講, 問 = (寫[False], 寫[True])
    return len(問) == 1 and len(講) > 1 and all(講) and (問[0] in 講) and (len(set(講)) == len(講))

def _同一種有幾個(事: list, 答) -> list:
    量 = [(內.split(), 數) for 種, _, 內, 數 in 事 if 種 == '量' and 數]
    同 = [(x, 數) for x, 數 in 量 if str(數[-1]) == str(答)]
    if len(同) != 1 or len({x[-2] for x, _ in 量}) != 1 or len({x[0] for x, _ in 量 if not x[0].startswith('未分類')}) > 1:
        return []
    return [數[-1] for x, 數 in 量 if x is not 同[0][0]]

def _當作零還剩數(題: str, 表: str, 用: set) -> dict:
    import 題文正規
    import 詞形
    *前, 問 = 題文正規.切句(題)
    m = re.match('(?i)how many (?:[a-z]+ )??([a-z]+) (?:is|are|does|do|will|has|have|can)\\b', 問)
    if not re.search('(?m)^量 起\\d+ = 0$', 表) or not m or (not re.search('(?i)\\b(?:now|have|has|there|remain|left)\\b', 問)):
        return {}
    物 = 詞形.幹(m[1].lower()) or m[1].lower()
    地 = [x.lower() for x in re.findall('\\b(?:in|on|at|inside) (?:the |his |her |their )?((?:[A-Z][a-z]+ )?[A-Za-z]+)(?=[ ?])', 問) if x.lower() not in ('all', 'total')]
    import 句子成分
    問誰 = re.search('(?m)^問 ([^\\s.]+)\\.', 表)
    是誰 = (re.search(f'(?m)^名 {re.escape(問誰[1])} = (\\S+)', 表) or [0, ''])[1] if 問誰 else ''
    是誰 = 是誰 if 是誰[:1].isupper() else ''
    出 = {}
    for 句 in 前:
        if any((x not in 句.lower() for x in 地)) or re.search('(?i)\\b(?:hop|wish|want|plan|expect|need|intend)(?:s|es|ed|ned)?\\b', 句):
            continue
        if 是誰 and (別人 := {w for w in re.findall('\\b[A-Z][a-z]+\\b', 句) if 句子成分.是人名(w)}) and (是誰 not in 別人):
            continue
        for n, w in re.findall('(?<![\\w.,/$])(\\d+) ([a-z]+)', 句):
            主 = {x for 種, _, 內, 數 in 事們(表) if F(n) in 數 for x in re.findall('人集合[A-Z]', 內)}
            if 問誰 and 問誰[1].startswith('人集合') and 主 and (問誰[1] not in 主):
                continue
            if (詞形.幹(w) or w) == 物 and F(n) not in 用:
                出[F(n)] = set()
    return 出

def _走掉沒扣(題: str, 事: list, 用: set) -> dict:
    import 題文正規
    if not re.search('(?i)\\b(?:remain|left)\\b', 題文正規.切句(題)[-1]):
        return {}
    import 移轉字
    import 詞形
    走 = 移轉字.地方字('自己走') | 移轉字.地方字('拿出去')
    是走 = lambda 內: any(((詞形.動詞原形(w) or w) in 走 or w in 走 for w in re.findall('"([^"]+)"', 內)))
    return {v: set() for 種, _, 內, 數 in 事 if 種 == '份' and 是走(內) for v in 數 if v > 1 and v.denominator == 1 and (v not in 用)}

def _人走了沒扣(題: str, r: dict, 再答) -> bool:
    import 題文正規
    import 句子成分
    *前, 問 = 題文正規.切句(題)
    if not re.search('(?i)^how many (?:people|friends|children|kids|students|players|guests) .*\\b(?:now|left|remain|still)\\b', 問):
        return False
    走 = [s for s in 前 if (m := re.match('(?!Nobody\\b|Everyone\\b)([A-Z][a-z]+) (?:goes|went|walks|walked|leaves|left|drives|drove)(?: (?:home|away|out|early))?(?: the ([a-z]+))?\\.$', s)) and 句子成分.是人名(m[1]) and (not m[2] or re.search(f'\\b{m[2]}\\b', 問))]
    return any((str(再答(題.replace(s + ' ', '', 1)).get('答')) == str(r.get('答')) for s in 走))
_範圍 = re.compile('(?i)\\bat (?:least|most) \\$?(\\d[\\d,]*(?:\\.\\d+)?)(?![\\d/%]| percent)')
_只有幾個 = re.compile('(?i)\\b(?:some|a few|several) (?:of the |of (?:his|her|their) )?(?!of\\b)([a-z]+s) (?:has|have|had|holds?|held|contains?|contained) (\\d[\\d,]*)\\b(?! of\\b)')
_想要 = re.compile('(?i)\\b(?:wants?|wanted|wish(?:es|ed)? for|hop(?:es|ed) for) (\\d[\\d,]*) ([a-z]+)')
_比較多 = re.compile('(?i)\\bmore ([a-z]+) ([a-z]+) than ([a-z]+)(?: \\2)?\\b')
_要多少 = '(?i)\\b(?:needs?|needed|must|require[sd]?|wants?|wanted|should|goal|has to|have to|had to|can|could|holds?|held|fits?|seats?|carr(?:y|ies)|allowed|if|when|order|orders|enough|or more|minimum|maximum)\\b'

def 拿範圍去算(題: str, r: dict, 再答) -> str:
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if re.search('(?i)\\b(?:least|most|minimum|maximum|fewest|smallest|largest|greatest|possible|could|can|might|may|if)\\b', 問):
        return ''
    全 = ' '.join(前)
    for 句 in 前:
        位 = 題.find(句)
        if (m := _範圍.search(句)) and (not re.search(_要多少, 句)):
            因 = f'只說 {m[0]}，每一份多一點，答案可能變多也可能變少'
            起, 文 = (m.span(1)[0], m[1])
        elif (m := _只有幾個.search(句)) and re.search(f'(?i)\\b\\d+ (?:[a-z]+ )?{m[1]}\\b', 全) and (not re.search('(?i)\\b(?:others?|rest|remaining|each one|every)\\b', 全)) and re.search('(?i)\\b(?:in all|altogether|total)\\b', 問):
            因 = f'只說有些 {m[1]} 是 {m[2]}，沒說是幾個 {m[1]}'
            起, 文 = (m.span(2)[0], m[2])
        elif (m := _想要.search(句)) and _把自己的拿出去(前[前.index(句) + 1:], m[2]):
            因 = f'只說想要 {m[1]} {m[2]}，沒說手上有幾個'
            起, 文 = (m.span(1)[0], m[1])
        elif not re.search('\\d', 句) and (m := _比較多.search(句)) and (len((數 := re.findall('(?<![\\w.,/])\\d+(?![\\w.,/]*\\d)', 全))) == 1) and re.search(f'(?i)\\b(?:{m[1]}|{m[3]}) {m[2]}\\b', 問) and (str(r.get('答')) == 數[0]) and (not re.search(f'\\b{數[0]} (?:{m[1]}|{m[3]})\\b', 全)):
            return f'只說 {m[1]} 比 {m[3]} 多，沒說多幾個'
        else:
            continue
        新 = _換數再答(題, 位 + 起, 文, 再答, m[0][:-len(文)] if m.re is _範圍 else '') if 位 >= 0 else []
        if _忽上忽下(r.get('答'), 新) if m.re is _範圍 else any((x is not None and str(x) != str(r.get('答')) for x in 新)):
            return 因
    return ''

def _把自己的拿出去(後: list, 物: str) -> bool:
    import 移轉字
    向 = lambda 句們: {移轉字.動詞表().get(w, ('', ''))[1] for 句 in 句們 for w in re.findall('[a-z]+', 句)}
    return '失' in 向(後[:1]) and '得' not in 向(後) and (not re.search('(?i)\\b(?:has|have|had|needs?|makes?|made)\\b', ' '.join(後))) and bool(re.search(f'\\b(?:his|her|their|the) {物}\\b|\\b\\d+ {物}\\b|\\bof them\\b', 後[0]))

def _多講的(題: str, 事: list, v, 答) -> bool:
    import 題文正規
    import 詞形
    問 = (題文正規.切句(題) or [''])[-1].lower()
    那幾筆 = [(種, 內) for 種, _, 內, 數 in 事 if v in 數]
    比們 = [數 for 種, _, _, 數 in 事 if 種 in ('比較', '尺寸比')]
    if {種 for 種, _ in 那幾筆} <= {'尺寸', '量'} and len(比們) == 1 and (str(比們[0][-1]) == str(答)) and re.search('\\b(?:more|fewer|less|(?!oth|ev|numb|togeth|wat|paper)[a-z]+er)\\b', 問):
        return True
    樣們 = [w for 種, 內 in 那幾筆 for w in re.findall('"([a-z]+)"', 內) if 種 == '份']
    return bool(樣們) and len(樣們) == len(那幾筆) and (not re.search('\\b(?:left|remain\\w*|rest|other|others|not)\\b', 問)) and all((w not in 問 and (詞形.動詞還原(w) or ('', ''))[1] not in ('過', '分', 'ing') for w in 樣們))

def _一樣大還問哪塊大(題: str, 事: list) -> bool:
    import math
    import 尺寸句
    import 題文正規
    問 = {*re.findall('[a-z]+', (題文正規.切句(題) or [''])[-1].lower())}
    if not 問 & (尺寸句.說多大的字(True) | 尺寸句.說多大的字(False)):
        return False
    塊們 = {}
    for 種, _, 內, 數 in 事:
        if 種 == '尺寸' and len(數) == 1:
            塊們.setdefault(內.split()[0], []).append(數[0])
    大小 = [math.prod(x) for x in 塊們.values() if len(x) > 1]
    return len(大小) == 2 and 大小[0] == 大小[1]

def _相似的另一格(題: str, 事: list, v) -> bool:
    from 概念.行成事實_相似 import 格的字
    那幾格 = {內.split()[1] for 種, _, 內, 數 in 事 if v in 數 and 種 == '尺寸' and (len(內.split()) > 1)}
    if not any((種 == '相似' for 種, *_ in 事)) or any((v in 數 and 種 != '尺寸' for 種, _, _, 數 in 事)) or (not 那幾格) or (not 那幾格 <= {'寬', '長', '高'}):
        return False
    問字 = {w.strip('?.,').lower() for w in 題.rstrip().rsplit('. ', 1)[-1].split()}
    問的 = {格的字[w] for w in 問字 if w in 格的字}
    return len(問的) == 1 and 問的 <= {'寬', '長', '高'} and (not 問的 & 那幾格)

def _剪的是另一條(事: list, v) -> bool:
    頭 = lambda 內: 內.split()[0]
    剪 = {(種, 頭(內)) for 種, _, 內, 數 in 事 if v in 數}
    問 = {頭(內) for 種, _, 內, _ in 事 if 種 == '尺寸' and 內.split()[-1] == 'x'}
    說過 = {頭(內) for 種, _, 內, _ in 事 if 種 == '尺寸' and 內.split()[-1] != 'x'}
    if len(剪) != 1 or len(問) != 1 or (那 := next(iter(剪)))[1] in 問 or (not {那[1], *問} <= 說過):
        return False
    變過 = {頭(內) for 種, _, 內, _ in 事 if 種 == '升降'}
    return 那[0] == '升降' or (那[0] == '尺寸' and 變過 and (變過 <= 說過) and ({種 for 種, *_ in 事} == {'尺寸', '升降'}))

def _問的那格直接說了(事: list, 答) -> bool:
    格們 = [(*內.split()[:2], 數) for 種, _, 內, 數 in 事 if len(內.split()) > 3]
    if {種 for 種, *_ in 事} != {'尺寸'} or len(格們) != len(事):
        return False
    問 = [(物, 格) for 物, 格, 數 in 格們 if not 數]
    return len(問) == 1 and [str(x[2][0]) for x in 格們 if x[:2] == 問[0] and x[2]] == [str(答)]

def _裡面再分的(事: list, v) -> bool:
    格們 = [(種, 內.replace(' (性質 非)', '').split(), 數) for 種, _, 內, 數 in 事]
    問 = [字 for 種, 字, 數 in 格們 if not 數 and 字[-1:] == ['x'] and (len(字) > 2)]
    if {種 for 種, *_ in 格們} != {'量', '份'} or len(問) != 1:
        return False
    物 = 問[0][1]
    說了 = {種 for 種, 字, 數 in 格們 if 數 and 字[1] == 物}
    return '量' in 說了 and (len(問[0]) == 3 or '份' in 說了) and all((種 == '份' and 字[1] != 物 for 種, 字, 數 in 格們 if v in 數))

def _另一邊的(事: list, v) -> bool:
    邊 = {'長', '寬', '高'}
    們 = [(種, 內.split(), 數) for 種, _, 內, 數 in 事 if 種 in ('尺寸', '升降')]
    問的 = {w for 種, 字, _ in 們 if 種 == '尺寸' and 'x' in 字 for w in 邊 & {*字}}
    說的 = {w for 種, 字, _ in 們 if 種 == '尺寸' and 'x' not in 字 for w in 邊 & {*字}}
    return len(問的) == 1 and len(說的) > 1 and any((種 == '升降' for 種, *_ in 們)) and any((v in 數 and (種 == '升降' or not 問的 & {*字}) for 種, 字, 數 in 們))

def _旁邊東西的大小(題: str, 表: str, 事: list, v) -> bool:
    import 換成問的單位
    import 尺寸句
    import 詞形
    import 題文正規
    from 事實_做量 import 單位長時
    from 基本.查 import 用處的字
    那幾筆 = [(種, 號, 內) for 種, 號, 內, 數 in 事 if v in 數]
    量大小 = {(種, 內.split()[0]) for 種, _, 內, _ in 事 if 種.startswith('尺寸') or 種 in ('圍', '佔', '切', '扣')}
    if {種 for 種, *_ in 那幾筆} != {'尺寸'} or len(量大小) != 1:
        return False
    名 = {m[1].lower().split()[-1] for _, 號, _ in 那幾筆 if (m := re.search(f'(?m)^\\(源 {re.escape(號)} .*?\\(文 主@\\d+ "([^"]+)"\\)', 表))}
    句們 = 題文正規.切句(題)
    那句 = [i for i, 句 in enumerate(句們[:-1]) if any((x[3] == v for x in _題數(句))) and 名 & set(re.findall('[a-z]+', 句.lower()))]
    if len(名) != 1 or len(那句) != 1:
        return False
    單位 = [w for *_, 內 in 那幾筆 for w in 內.split()[2:3] if 單位長時(w)[0] == '長']
    別字 = {w for i, 句 in enumerate(句們) if i != 那句[0] for w in re.findall('[a-z]+', 句.lower())}
    後字 = {w for 句 in 句們[那句[0] + 1:] for w in re.findall('[a-z]+', 句.lower())}
    幹 = lambda w: 詞形.單(w) or w
    說大小 = {*尺寸句.說尺寸的字('形'), *(w for w, 性 in 尺寸句.說尺寸的字('比大小').items() if 性), *尺寸句.說尺寸的字('屬')}
    return bool(單位) and 幹(next(iter(名))) not in {幹(w) for w in 別字} and (not 別字 & 說大小) and (not 後字 & {*用處的字('指前面那個'), 'it', 'they', 'them', 'their'} - {'the'}) and (not any((換成問的單位.倍(單位[0], w) is not None for w in 別字)))

def _漲以前買的(題: str, 事: list, v) -> bool:
    import 題文正規
    from 事實_變價 import 早於漲跌
    return {種 for 種, _, _, 數 in 事 if v in 數} == {'變價'} and any((早於漲跌(s) for s in 題文正規.切句(題)))

def 要一樣多卻相加(題: str, 表: str) -> bool:
    return bool(re.search('(?i)\\bto (?:have|own|get) (?:as many|the same (?:number|amount))\\b[^.?!]*\\?', 題) and re.search('(?m)^\\(加總 (S[\\d.]+) \\S+ (\\S+) .*\\)$[\\s\\S]*^問 \\2$', 表) and (not re.search('(?i)\\b(?:total|altogether|combined|in all|together)\\b', 題)))

def 幾倍沒用到(題: str, r: dict, 再答) -> str:
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    幹 = lambda s: {w.removesuffix('s') for w in re.findall('[a-z]{3,}', s.lower())} - {'the', 'his', 'her', 'how', 'many', 'much', 'doe', 'did', 'have', 'ha', 'had', 'and'}
    式 = re.compile('(?i)\\b(twice|half|(\\d+|three|four|five|six) times) as many ([a-z]+)')
    們 = [(k, m) for k, s in enumerate(前) if (m := 式.search(s))]
    if r.get('答') is None or len(們) != 1 or re.search('(?i)\\b(?:before|at first|start|begin\\w*|original\\w*|times)\\b', 問):
        return ''
    k, m = 們[0]
    if not 幹(前[k][:m.start()]) & 幹(問) or m[3].lower().removesuffix('s') not in 幹(問):
        return ''
    if str(r['答']) == '0':
        表 = r.get('表') or ''
        for 時, 甲, 乙, 物, 倍 in re.findall('(?m)^(t\\d+) 比較\\(([^,]+), ([^,]+), ([^,]+), 倍 ([^)]+)\\)', 表):
            if f'問 {甲}.{物}@{時}' in 表.splitlines() and f'{時} 量({乙}, {物}, 0)' in 表.splitlines() and (倍 == m[2]) and (甲 != 乙):
                return ''
    for 新 in ('7 times', 'twice', 'half'):
        if 新 != m[1].lower() and (not (新 == 'twice' and m[2] in ('2', 'two'))) and (not (新 == '7 times' and m[2] == '7')) and ((答 := 再答(' '.join([*前[:k], 前[k][:m.start(1)] + 新 + 前[k][m.end(1):], *前[k + 1:], 問])).get('答')) is not None):
            return f'「{m[0]}」讀到了，沒有算進去' if str(答) == str(r['答']) else ''
    return ''

def _其餘沒扣(題: str, 答, 再答) -> bool:
    m = re.search('\\b[Tt]he (?:rest|others|remaining [a-z]+) (?:are|is) (?:all )?([a-z]+)\\b[^?]*\\bhow many [^?]*?\\b\\1\\b', 題.replace('How many', 'how many'))
    數們 = [x for x in _題數(題) if m and x[0] < m.start()]
    return len(數們) > 2 and _改掉答案不動(題, min(數們), 答, 再答)
_問幾成 = re.compile('(?i)\\b((?:one[- ])?half|(?:a|one|two|three)[- ](?:third|quarter|fourth|fifth)s?|\\d/\\d+) (?:of )?(?=(?:the|his|her|its|their|these|those|all)\\b)')

def 問的幾成沒算(題: str, r: dict, 再答) -> str:
    import 題文正規
    問 = 題文正規.切句(題)[-1]
    if not (m := _問幾成.search(問)) or 題.count(問) != 1:
        return ''
    return f'問的是 {m[1]}，沒有算進去' if str(再答(題.replace(問, _問幾成.sub('', 問, count=1))).get('答')) == str(r.get('答')) else ''
_其中幾個 = re.compile('(?:^|(?<=[.!?] ))(?:There (?:are|were)|[A-Z][a-z]+ (?:has|had|have)) (\\d+) (?:[a-z]+ )?[a-z]+s\\. (?:Of these, )?(\\d+) of (?:them|these|those) ')

def _其中比全部多(題: str) -> str:
    m = next((m for m in _其中幾個.finditer(題) if int(m[2]) > int(m[1])), None)
    return f'一共只有 {m[1]} 個，其中卻有 {m[2]} 個，題目自己不通' if m else ''

def 沒用到(題: str, r: dict, 再答, 新答=None) -> str:
    if r.get('答') is not None and (話 := _其中比全部多(題)):
        return 話
    if r.get('答') is not None and '\n(全是 ' not in str(r.get('表')) and _其餘沒扣(題, r['答'], 再答):
        return '其餘的那一種，沒有從全部裡扣'
    from 比例的說法 import _寫成數字
    from 問的跟算的 import 連到
    表 = str(r.get('表') or '')
    if r.get('答') is not None and str(r.get('來源')).startswith('舊') and re.search('(?i)\\bdigits?\\b(?! numbers?\\b)[^.?]*\\?', 題):
        return '問的是某一位的數字，沒有算'
    if 新答 and str(r.get('來源')).startswith('舊'):
        import 代數版
        if (話 := 代數版.核(題, r, 新答)):
            return 話
    if (話 := 問的幾成沒算(題, r, 再答)):
        return 話
    if 要一樣多卻相加(題, 表):
        return '問的是差幾個才一樣多，卻把兩個人的加起來了'
    if _人走了沒扣(題, r, 再答):
        return '有人走了，那一個人沒有扣掉'
    事 = 事們(表)
    用 = 連到(表)[0] if 事 else set()
    if not 用:
        return ''
    全 = [n for *_, 數 in 事 for n in 數]
    有幾個 = [] if _問其中一個地方(r.get('表') or '') else _同一種有幾個(事, r.get('答'))
    人名 = dict(re.findall('(?m)^名 (人\\S*) = (\\S+)', 表))
    嫌 = {v: {人名[x] for x in re.findall('人[^\\s.@()]*', 內) if x in 人名} for 種, _, 內, 數 in 事 for v in 數 if v not in (0, 1) and (種 in 跟著變的 or (種 == '份' and v < 1) or (種 == '量' and v in 有幾個)) and (not _找得到(v, 用, [x for x in 全 if x != v]))}
    嫌 = {} if _問的那格直接說了(事, r.get('答')) else {v: x for v, x in 嫌.items() if not _相似的另一格(題, 事, v) and (not _裡面再分的(事, v)) and (not _多講的(題, 事, v, r.get('答'))) and (not _漲以前買的(題, 事, v)) and (not _旁邊東西的大小(題, 表, 事, v)) and (not _另一邊的(事, v)) and (not _剪的是另一條(事, v))}
    數字題 = 題 if re.search('(?i)\\b(?:dozens?|pairs?|half|twice|first|second|third)\\b', 題) else _寫成數字(題)
    嫌 = {**_當作零還剩數(數字題, 表, 用), **_走掉沒扣(題, 事, 用), **嫌}
    if 嫌 and 數字題 != 題 and (not all((any((x[3] == v for x in _題數(題))) for v in 嫌))):
        題 = 數字題
        if str(再答(題).get('答')) != str(r.get('答')):
            return '數字寫成字和寫成數，答得不一樣'
    for v, 那筆的人 in 嫌.items():
        格 = [x for x in _題數(題) if x[3] == v]
        if len(格) == 1 and re.search('\\bfrom \\$?$', 題[:格[0][0]]) and re.match(' ?(?:[a-z]+ )?to \\$?\\d', 題[格[0][1]:]):
            continue
        if len(格) == 1 and (not _問的是別的(題, 格[0][0], 那筆的人)) and _改掉答案不動(題, 格[0], r.get('答'), 再答):
            from 概念 import 圖形帳
            if _一樣大還問哪塊大(題, 事):
                return '兩塊一樣大，分不出比較大的是哪一塊'
            if re.match(f'[ -](?:{圖形帳._單})\\b', 題[格[0][1]:]) and re.search('(?i)\\b(?:area|perimeter|volume|square [a-z]+|cubic [a-z]+)\\b[^?]*\\?\\s*$', 題) or 圖形帳.答(題)[0] == str(r.get('答')):
                return ''
            if (種們 := [(種, 內.split()) for 種, _, 內, 數 in 事 if v in 數]):
                圍的 = {內.split()[-1] for 種, _, 內, _ in 事 if 種 == '圍'}
                if all((種 == '尺寸' and 內[0] in 圍的 for 種, 內 in 種們)) and any((種 == '量' and 內.split()[-1] == 'x' for 種, _, 內, _ in 事)):
                    return ''
            if (v == 6 and ' 幾面 ' in 表 or (1 <= v <= 6 and f' 幾面 沒寫 {int(v)})' in 表)) and re.match(' (?:[a-z]+ )?(?:faces|sides)\\b', 題[格[0][1]:]):
                return ''
            if v < 1 and __import__('一次拿幾成').整題沒少過(題):
                return ''
            return f'題目說的 {格[0][2]} 讀到了，沒有用到'
    return ''
