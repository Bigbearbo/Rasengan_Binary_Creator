# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 詞形
_不碰 = re.compile('\\b(?:half|twice|thrice|times|double|triple|average|dozen|every|per|%|percent|third|quarter|fourth|fifth|ratio|some|several|few|if|unless|yesterday|today|tomorrow|week|month|day|hour|minute|[A-Z][a-z]+day|about|around|almost|nearly|over(?! the (?:weekend|summer|holidays?|break))|under|at least|at most|exactly|only|not|no|another|others?|friends?|years? ago)\\b', re.I)
_有的 = {'have', 'own', 'possess', 'hold'}

def _原(w: str) -> str:
    return 詞形.動詞原形(w.lower()) or w.lower()

def _單(w: str) -> str:
    return 詞形.幹(w.lower()) or w.lower()

def _切(句: str) -> list:
    句 = 句.rstrip('.')
    if (m := re.match('^(?:After|When|Once) (.+?), (.+)$', 句)):
        return [*_切(m[1]), *_切(m[2])]
    if (m := re.match('^(If .+?), (.+)$', 句)):
        return [m[1] + ' , ' + m[2]]
    if (m := re.match('^(.*\\d.*?)(?:; |,? while |,? (?:and|but) (?=(?:together|[A-Z][a-z]+|they|he|she)\\b))(.*\\d.*)$', 句)):
        return [*_切(m[1]), *_切(m[2])]
    return [句.strip()]

class _讀:

    def __init__(self, 甲: str, 乙: str):
        self.人, self.物, self.動 = ((甲, 乙), set(), set())

    def 誰(self, 字: str, 代='') -> list:
        出 = [x for x in self.人 if re.search(f'\\b{x}\\b', 字)]
        return 出 or ([代] if 代 and re.match('^(?:he|she)\\b', 字, re.I) else [])

    def 數物(self, 段: str):
        m = re.findall('(\\$)?(\\d+(?:\\.\\d+)?)((?: [a-z]+){0,4})', 段)
        if len(m) != 1:
            return None
        錢, n, 後 = m[0]
        if 錢:
            return (n, 'dollar')
        from 和差的說法 import _向
        for w in 後.split():
            if w.lower() in _向() or w in ('of', 'his', 'her', 'their', 'the', 'in', 'total', 'all'):
                continue
            if _單(w) != w:
                return (n, _單(w))
        return (n, '')

    def 動作(self, 段: str) -> list:
        出 = []
        for m in re.finditer(f'\\b(?:{self.人[0]}|{self.人[1]}|they|them|he|she|altogether|together|in total|(?:his|her) [a-z]+(?: [a-z]+)? (?:{self.人[0]}|{self.人[1]}))(?: have| has| had)?,? (?=([a-z]+))', 段, re.I):
            if (原 := _原(m[1])) != m[1] or 原 in _有的 or 原 in self.動:
                出.append('have' if 原 in _有的 else 原)
        return 出

def 問成句(s: str) -> str:
    import 拔問
    if not re.match('^[A-Z][a-z]+(?: out)? the .+\\.$', s) or not 拔問.是問(s):
        return s
    if (m := re.match('^[A-Z][a-z]+(?: out)? the (?:number|amount) of ([a-z]+(?: [a-z]+)?) ((?:that )?)([A-Z][a-z]+) ([a-z]+)\\.$', s)):
        return f'How many {m[1]} did {m[3]} {_原(m[4])}?'
    return re.sub('^[A-Z][a-z]+(?: out)? (the (?:length|number|amount)\\b.+)\\.$', 'What is \\1?', s)

def 問成平句(s: str) -> str:
    import 拔問
    s = 問成句(s)
    if (k := re.match('^What is the (?:number of (.+)|([a-z]+) count)\\?$', s)):
        return f'How many {k[1] or k[2]}?'
    if s.endswith('?') or not 拔問.是問(s) or (not (m := re.match('^[A-Z][a-z]+(?: out)? (.+)\\.$', s))):
        return s
    if (k := re.match('^(?:the number of|how many) (.+)$|^the ([a-z]+) count$', m[1])):
        return f'How many {k[1] or k[2]}?'
    return f'What is {m[1]}?' if re.match("(?:the|its|his|her|their|[A-Z][A-Za-z]*'s) ", m[1]) else s

def 換(題: str) -> str:
    import 句子成分
    import 文法部件
    import 題文正規
    from 比例的說法 import _寫成數字
    from 和差的說法 import _共, _向
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    句們 = [*句們[:-1], 問成句(句們[-1])] if 句們 else 句們
    if not 2 <= len(句們) <= 4 or not 句們[-1].endswith('?') or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    句們 = [re.sub('\\b(?:the (?:two|2)(?: of them)?|both of them|the pair)\\b', 'they', re.sub('\\bhow old\\b', 'How old', x)) for x in 句們]
    句們 = [re.sub('^(?:Two|2) [a-z]+, ([A-Z][a-z]+ and [A-Z][a-z]+),', '\\1', x) for x in 句們]
    文 = ' '.join(句們)
    人 = list(dict.fromkeys((x for x in re.findall('(?<![A-Za-z])[A-Z][a-z]+', 文) if 句子成分.是人名(x))))
    if len(人) != 2:
        return ''
    讀 = _讀(*人)
    問 = 句們[-1]
    事, 上 = ([], '')
    for s in 句們[:-1]:
        for 段 in _切(s):
            段 = _寫成數字(段)
            給 = re.match(f'^If (?P<誰>{人[0]}|{人[1]}|he|she) (?:gives|gave|hands|passes) (?P<n>\\d+)(?: of (?:his|her))?(?P<物> [a-z]+(?: [a-z]+)?)? to (?P<收>{人[0]}|{人[1]}) , (?:they|both|both of them) (?:will |would )?(?:both |each |then )*have (?:the same (?:number|amount)(?: of [a-z ]+)?|an equal (?:number|amount)(?: of [a-z ]+)?)$', 段)
            if 給:
                誰 = 上 if 給['誰'] in ('he', 'she') else 給['誰']
                if not 誰 or 誰 == 給['收']:
                    return ''
                事.append(('給', 誰, 給['n']))
                讀.物 |= {_單(給['物'].split()[-1])} if 給['物'] else set()
                continue
            if _不碰.search(段) or not (數 := 讀.數物(段)):
                return ''
            n, 物 = 數
            讀.物 |= {物} - {''}
            誰們 = 讀.誰(段, 上)
            m = re.search('\\bthan\\b', 段)
            動 = 讀.動作(段)
            if m:
                前, 後 = (讀.誰(段[:m.start()], 上), 讀.誰(段[m.end():]))
                比 = [w for w in re.findall('[a-z]+', 段[:m.start()].lower()) if w in _向()]
                if len(前) != 1 or len(後) != 1 or 前 == 後 or (len(比) != 1) or re.search(_共, 段, re.I):
                    return ''
                甲, 乙 = (前[0], 後[0]) if _向()[比[0]] == '多' else (後[0], 前[0])
                事.append(('差', 甲, n, 乙))
                讀.動 |= set(動)
                上 = 前[0]
            elif re.search(_共, re.sub('(?i)(?<!\\bof )(?<!\\bfor )(?<!\\bbetween )(?<!\\bby )\\bboth\\b', '', 段), re.I) and (len(誰們) == 2 or (not 讀.誰(段) and re.search('\\bthey\\b', 段, re.I))):
                事.append(('共', '', n))
                讀.動 |= set(動)
            elif len(誰們) == 1 and len(動) == 1:
                if 文法部件.動型(動[0], False, ('away',) if ' away' in 段 else ())[0] in 文法部件._失的 and [x[0] for x in 事] == ['差']:
                    事.append(('失', 誰們[0], n))
                elif re.search('\\b(?:more|left|now)\\b', 段):
                    return ''
                else:
                    事.append(('有', 誰們[0], n))
                    讀.動 |= set(動)
                上 = 誰們[0]
            else:
                return ''
    種 = [x[0] for x in 事]
    if len(讀.物) != 1 or len(讀.動) > 1:
        return ''
    物, 事表 = (next(iter(讀.物)), {x[0]: x for x in 事})
    if len(事表) != len(事) or '共' not in 事表 or (sorted(種) not in (['共', '差'], ['共', '有'], ['共', '給']) and 種 != ['差', '失', '共']):
        return ''
    if _不碰.search(re.sub('\\b(?:right )?now\\b', '', 問)) or re.search('\\d', 問) or re.search(_共, 問, re.I) or (not (q := re.match('How (?:many|much)\\b(?P<比> (?:more|fewer|less))?', 問))):
        return ''
    問動 = {'have' if _原(w) in _有的 else _原(w) for w in re.findall('[a-z]+', re.sub('^.*?\\b(?:does|do|did|is|was)\\b', '', 問)) if _原(w) in _有的 | 讀.動 or _原(w) != w}
    if 讀.動 and 問動 and (not 問動 <= 讀.動 | {'have'}) or re.search('\\b(?:left|first|begin|beginning|start|originally|cost|pay)\\b', 問):
        return ''
    問物 = [_單(w) for w in re.findall('[a-z]+', 問) if _單(w) != w]
    if 問物 and 物 not in 問物 and (not (物 == 'dollar' and 'money' in 問)):
        return ''
    import 詞形通用
    多 = 詞形通用.生(物, 'n', '複') if not {'度量', '時間', '單位'} & {*文法部件.型別(物)} else 'dollars'
    首 = 事表.get('差', 事表.get('給', 事表.get('有')))[1]
    import 句子成分
    次 = next((x for x in 人 if x != 首))
    甲, 乙 = (首, 次) if all((str(x).isalpha() and str(x)[:1].isupper() and 句子成分.是人名(x) for x in (首, 次))) else ('Ann', 'Ben')
    叫 = {首: 甲, 次: 乙}
    if q['比']:
        兩 = 讀.誰(問)
        if len(兩) != 2 or 'than' not in 問 or (not {'有', '差'} & 事表.keys()) or ('失' in 事表):
            return ''
        尾 = f"How many {q['比'].strip()} {多} does {叫[問人(問, 人)[0]]} have than {叫[問人(問, 人)[1]]}?"
    else:
        兩 = 讀.誰(問)
        if len(兩) != 1 or 'than' in 問 or (種[-1] == '共' and '失' in 事表 and (兩[0] == 首)):
            return ''
        尾 = f'How many {多} does {叫[兩[0]]} have?'
    共 = f"{甲} and {乙} have {事表['共'][2]} {多} in all."
    if '失' in 事表:
        if 事表['失'][1] != 首:
            return ''
        return f"{甲} has {事表['差'][2]} more {多} than {乙}. {甲} gives away {事表['失'][2]} {多}. Now {共} {尾}"
    if '差' in 事表:
        return f"{共} {甲} has {事表['差'][2]} more {多} than {乙}. {尾}"
    if '給' in 事表:
        return f"{共} {甲} has {2 * int(事表['給'][2])} more {多} than {乙}. {尾}"
    return f"{共} {甲} has {事表['有'][2]} {多}. {尾}"
_一樣多 = '\\b(?:the same|equal|even|equally|match(?:es)?|balance[sd]?|as many as each other)\\b'

def 搬到一樣多(題: str, 問一題) -> str:
    from 和差的說法 import _共, _向
    from 整體的幾成 import 身和問
    前們, 問 = 身和問(題)
    句們 = [*前們, 問]
    if not 2 <= len(句們) <= 4:
        return ''
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    if (m := re.match('^(?:To|For|If|So that) ([^?]+?), (how (?:many|much)\\b.+)\\?$', 問, re.I)):
        問 = f'{m[2][:1].upper()}{m[2][1:]} to {m[1]}?'
    import 文法部件
    問搬 = any((_原(w) not in ('have', 'be', 'do', 'make', 'hold') and 文法部件.動型(_原(w))[0] in ('交出去', '移動', '拿到', '用掉', '放') for w in re.findall('[a-z]+', 問)))
    if not re.match('How (?:many|much)\\b', 問) or re.search('\\d', re.sub('\\b[12]\\b|\\b[A-Z][a-z]+ \\d\\b', '', 問)) or (not re.search(_一樣多, 問)) or (not (問搬 or re.search('\\bfrom [^?]+ (?:in)?to ', 問))):
        return ''
    if re.search('\\b(?:added?|without|buy|bought|more)\\b', 問):
        return ''
    if re.search('\\b(?:each|every|per|times|twice|half|then|after|3|three)\\b|%', 身):
        return ''
    邊 = "((?:the |[A-Z])[A-Za-z]*(?:'s)?(?: (?!(?:to|so|must|should|in|and|for|that)\\b)[a-zA-Z0-9]+){0,2})"
    主前 = re.sub('\\b(?:his|her) (?:sister|brother|friend|cousin|mother|father) (?=[A-Z])', '', 問)
    來去 = re.search(f'\\bfrom {邊} (?:in)?to {邊}', 主前) or re.search(f'\\b(?:should|must|does|do|will|can|could|would|did|needs? to) {邊} (?:have to |need to )?(?:give|move|transfer|pass|hand|shift|pour|send)(?: over)?(?: to)? {邊}', 主前) or re.search(f'\\b(?:should|must|does|do|will|can|could|would|did) ([A-Z][a-z]+) (?:have to |need to )?(?:give|pass|hand|send)(?: over)?(?: to)? ([A-Z][a-z]+)', 主前)
    來去 = 來去 or re.search('\\b([A-Z][a-z]+) (?:must|should|has to|needs to|can|will|would) (?:have to )?(?:give|pass|hand|send|transfer|move|shift)(?: over)?(?: to)? ([A-Z][a-z]+)', 主前)
    只從 = re.search('\\bfrom the ([a-z]+)\\b', 問)
    字 = lambda x: {_單(w.lower()) for w in re.findall('[A-Za-z]+|\\b\\d\\b', re.sub('(?<=[a-z] )([A-Z])\\b', 'label\\1', re.sub("'s\\b", '', x)))} - {'the', 'a', 'an', 'of', 's', 'marble'}
    給, 收 = (字(來去[1]), 字(來去[2])) if 來去 else (set(), set())
    給, 收 = (給 - 收, 收 - 給)
    多的給 = 只從 and (_向().get(只從[1]) == '多' or 只從[1] == 'fuller')
    if 多的給:
        給 = 收 = set()
    if not 多的給 and (not (給 and 收)):
        return ''
    差們 = [m[1] for m in re.finditer(f"(\\d+) (?:{'|'.join(sorted(_向(), key=len, reverse=True))})\\b", 身)]
    數們 = re.findall('\\d+(?:\\.\\d+)?', re.sub('\\b(?:2|two) (?=[a-z]+)|(?<=[A-Z][a-z]) \\d\\b|\\b1 (?=has|have|contains|holds|of|(?:[a-z]+ ){1,2}(?:holds?|held|has|had|contains?|contained)\\b)', '', 身))
    if len(差們) == 1:
        餘 = [x for x in 數們 if x != 差們[0]]
        if len(餘) > 1 or (餘 and (not re.search(_共, 身, re.I))):
            return ''
        差 = 差們[0]
        if not 多的給:
            句 = next((x for x in re.split('(?<=\\.) ', 身) if re.search(f'\\b{差}\\b', x)))
            前, _, 後 = 句.partition(' than ')
            多 = re.search(f'\\b{差} (?:fewer|less|shorter|lighter)\\b', 句) is None
            if not 後 or not (給 <= 字(前 if 多 else 後) and 收 <= 字(後 if 多 else 前)):
                return ''
    elif len(數們) == 2 and (not re.search(_共, 身, re.I)):
        大, 小 = sorted(數們, key=float, reverse=True)
        段們 = [x for x in re.split('(?<=[a-z][.;]) |,? (?:and|while|whereas|but) |, ', 身) if re.search('\\d', x)]
        大段, 小段 = [next((字(x) for x in 段們 if re.search(f'(?<![\\d.]){re.escape(n)}(?![\\d]|\\.\\d)', x)), set()) for n in (大, 小)]
        if 大 == 小 or len(段們) != 2 or (not 多的給 and (not (給 <= 大段 and (not 給 <= 小段) and (收 <= 小段) and (not 收 <= 大段)))):
            return ''
        物 = 'marbles' if 大.isdigit() and 小.isdigit() else 'dollars'
        果 = 問一題(f'Tom has {大} {物}. Ann has {小} {物}. How many more {物} does Tom have than Ann?')
        if 果['判'] != '答':
            return ''
        差 = str(果['答'])
    else:
        return ''
    if not (差.isdigit() and int(差) % 2 == 0) and re.search('\\d (?:liters?|gallons?|cups?|grams?|kilograms?|pounds?|ounces?|milliliters?|meters?|feet|dollars?)\\b', 身):
        return f'Tom has {差} dollars. He spends 1/2 of his money. How much money does he have left?'
    return f'There are {差} marbles in a bag. 1/2 of the marbles are red. How many marbles are red?' if 差.isdigit() and int(差) % 2 == 0 and int(差) else ''
_不是和差 = re.compile("\\b(?:twice|half|times|double|triple|average|each|every|per|third|quarter|percent|ratio|then|after|before|left|if|not|never|3|three|another|gives?|gave|remaining|rest)\\b|%|n't\\b", re.I)
_說一共 = '(?i)\\b(?:together|altogether|combined|total|in all|between them|between the (?:2|two)|sum|add(?:s|ed)? up to)\\b|\\binto (?:2|two)\\b'

def _有人(甲: str, 乙: str, 幾個: int=2) -> bool:
    import 句子成分
    return len({w for w in re.findall('\\b[A-Z][a-z]+\\b', 甲 + ' ' + 乙) if 句子成分.是人名(w)}) >= 幾個

def 兩邊的和差(題: str, 問一題=None) -> str:
    if not re.search('\\b(?:than|exceeds?|beat)\\b', 題) or not re.search(_說一共, 題):
        return ''
    import 單位換算
    from 一次拿幾成 import _虛
    from 和差的說法 import _切主詞, _向
    from 整體的幾成 import 身和問
    身, 問 = 身和問(re.sub("\\b([A-Z][a-z]+) ([A-Z]|\\d+)(?= [a-z]|[.,?]|'s)", '\\1\\2', 題))
    if not 1 <= len(身) <= 3 or not re.match('(?:How|What)\\b', 問) or re.search('(?<![A-Za-z\\d])\\d', re.sub('\\b[12]\\b', '', 問)):
        return ''
    去 = lambda x: re.sub('\\b(?:2|1) (?=[a-z])|\\b(?:the other|the lighter|the smaller|the shorter) 1\\b', '', x)
    段們 = []
    for s in 身:
        m = re.match('^(.*?\\d.*?)(?:,? (?:and|but|while) |, |; )((?:with )?(?:[A-Za-z]+ ){1,4}.*\\d.*)$', s)
        段們 += [x.strip(' .') for x in (m.groups() if m and re.search('\\d', 去(m[1])) else (s,))]
    if 做的不同件事(身) or any((_不是和差.search(x) for x in [*段們, 問])):
        return ''
    有數 = [x for x in 段們 if re.search('(?<![A-Za-z\\d])\\d', 去(x))]
    if len(有數) != 2 or any((len(re.findall('(?<![A-Za-z\\d])\\d+(?:\\.\\d+)?', 去(x))) != 1 for x in 有數)):
        return ''
    向 = _向()
    差段 = [x for x in 有數 if re.search('\\bthan\\b|\\b(?:exceeds?|beat)\\b', x)]
    if len(差段) != 1:
        return ''
    差段, 共段 = (差段[0], next((x for x in 有數 if x is not 差段[0])))
    if not re.search(_說一共, 共段):
        return ''
    if (m := re.match('^(.+?) (?:exceeds?|beat) (.+?) by ', 差段)):
        甲, 乙, 比 = (m[1], m[2], '多')
    else:
        甲, 乙 = re.split('\\bthan\\b', 差段, maxsplit=1)
        尾 = re.split('(?<![A-Za-z\\d])\\d+(?:\\.\\d+)?', 甲)[-1]
        比們 = [向[w] for w in re.findall('[a-z]+', 尾) if w in 向]
        if len(比們) != 1:
            return ''
        甲, 比 = (re.split('(?<![A-Za-z\\d])\\d', 甲)[0], 比們[0])
    字 = lambda x: {_單(w) for w in re.findall('[a-z]+\\d*', re.sub("'s\\b", '', x.lower()))} - _虛 - {'other', 'one'} - {*向}
    a, b = (字(甲) - 字(乙), 字(乙) - 字(甲))
    多, 少 = (a, b) if 比 == '多' else (b, a)
    問字 = 字(問)
    問向 = {向[w] for w in re.findall('[a-z]+', 問.lower()) if w in 向 and w not in ('more', 'less', 'fewer')}
    if re.search('\\b(?:more|less|fewer|than|difference|together|altogether|both|total|combined|in all)\\b', 問):
        return ''
    點 = {k for k, 邊 in (('多', 多), ('少', 少)) if 邊 & 問字}
    求 = 問向 or 點
    自己說 = any((w in 向 for w in re.findall('[a-z]+', (甲 + ' ' + 乙).lower())))
    if len(求) != 1 or (問向 and 點 and (問向 != 點) and (not 自己說)):
        return ''
    if _有人(共段, '', 3):
        return ''
    誰a, 誰b = (字(_切主詞(甲.strip())[0]), 字(_切主詞(乙.strip(' .'))[0]))
    if not re.search('(?i)\\b(?:2|both|their|they)\\b', 共段) and (not (誰a - 誰b & 字(共段) and 誰b - 誰a & 字(共段))):
        return ''
    共數, 差數 = [re.findall('(?<![A-Za-z\\d])\\d+(?:\\.\\d+)?', 去(x))[0] for x in (共段, 差段)]
    比字 = '|'.join(向)
    名 = [m[1] if (m := re.search(f'(?<![\\d.]){re.escape(n)} (?:(?:{比字}) )?([a-z]+)', x)) else '' for n, x in ((共數, 共段), (差數, 差段))]
    if all(名) and 名[1] not in {*向, 'than'} and (_單(名[0]) != _單(名[1])) and (_單(名[1]) not in 字(共段)) and (not re.search('\\b2\\b', 共段)) and _有人(甲, 乙):
        return ''
    if float(共數) <= float(差數) or any((re.search(f'\\b{x}\\b', 共段) for x in ('each', 'apiece'))):
        return ''
    if '.' not in 共數 + 差數 and (int(共數) - int(差數)) % 2 and 名[0] and (名[0] != 'dollars') and (not 單位換算.單位(名[0])) and ('$' not in 身[0]):
        return ''
    return f"The sum of two numbers is {共數} and their difference is {差數}. What is the {('larger' if 求 == {'多'} else 'smaller')} number?"

def 做的不同件事(句們: list) -> bool:
    import 文法部件
    出 = set()
    for s in 句們:
        for w in re.findall('[a-z]+', s):
            原 = _原(w)
            if 原 in _有的 or (原 != w and 原 not in ('be', 'do', 'combine', 'total', 'leave') and re.search(f'(?:\\b[A-Z][a-z]+|\\bthey|\\bshe|\\bhe|^Together) (?:[A-Z][a-z]+ )?{w}\\b', s)):
                類 = '' if 原 in _有的 else 文法部件.動型(原)[0]
                if 類 == '用錢換進來' or 原 == 'buy' or (原 == 'spend' and re.search(f'{w} \\d+ (?:minutes|hours|days)\\b', s)):
                    continue
                出.add(類 in 文法部件._失的)
    return len(出) > 1

def 問人(問: str, 人: list) -> list:
    return sorted(人, key=lambda x: 問.index(x))
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(換(q) or '（不換）')
