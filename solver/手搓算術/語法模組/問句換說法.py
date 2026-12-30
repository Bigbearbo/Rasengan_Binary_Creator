# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 問句還原
import 數詞
import 詞形
import 螺旋語 as 語
from 基本.查 import 字式
_主 = "(?:(?:The|His|Her|Their|My|Each) )?[A-Za-z]+(?:'s [a-z]+)?(?: and [A-Z][a-z]+)?"
_物 = 'x(?: [a-z][a-z-]*){1,4}?'
_最後 = '(?:at|by|in) the (?:very )?end(?: of (?:the|this|that) (?:day|week|month|year|trip|game|party))?|in the end|afterwards?|now|(?:over )?in total'
_不能拿掉 = '\\b(?:still|another|additional|extra|enough|at least|only|more|fewer|less)\\b|\\d'

def _三單(主: str, 動: str) -> str:
    們 = ' and ' in 主 or 主.split()[0].lower() in ('they', 'we', 'you', 'i')
    return 動 if 們 else 問句還原._形('does', 動)

def _有(主: str) -> str:
    return 'have' if _三單(主, 'go') == 'go' else 'has'

def _剩(句, _):
    if (m := re.fullmatch(f'({_主}) (?:is|are|was|were|will be|has been) left with ({_物})(?: ({_最後}))?\\.', 句)):
        yield (f'{m[1]} {_有(m[1])} {m[2]} left.', 'left with＝剩下')
    if (m := re.fullmatch(f'({_主}) (?:is|are|was|were) left ({_物}) with(?: ({_最後}))?\\.', 句)):
        yield (f'{m[1]} {_有(m[1])} {m[2]} left.', 'left with＝剩下')
    if (m := re.fullmatch(f'({_主}) (?:end|ends|ended) up with ({_物})(?: ({_最後}))?\\.', 句)):
        yield (f'{m[1]} {_有(m[1])} {m[2]} now.', 'ended up with＝最後有')
    if (m := re.fullmatch(f"({_物}) (?:(?:will )?remain(?:s|ed)?|(?:is|are|was|were|will be) (?:remaining|left over|left))(?: ((?:in|on|at) [a-z' ]+))?(?: ({_最後}))?\\.", 句)):
        yield (f"There are {m[1]} left{(' ' + m[2] if m[2] else '')}.", 'remained＝剩下')
    if (m := re.fullmatch(f'({_主}) (has|have|had) ({_物}) remaining(.*)\\.', 句)):
        yield (f'{m[1]} {m[2]} {m[3]} left{m[4]}.', 'remaining＝剩下')

def _沒走的(句, 描述們):
    m = re.fullmatch(f"({_物}) (?:stayed|(?:are|were) still (?:there|here|on|lit|burning|glowing))(?: ((?:in|on|at) [a-z' ]+))?\\.", 句)
    if not m or any((re.search('\\b(?:stay(?:s|ed)?|lit|burning)\\b', s) for s in 描述們)):
        return
    from 概念 import 行成事實
    尾 = lambda x: 詞形.幹(x.split()[-1].lower()) or x.split()[-1].lower()
    少的 = [f.split('"') for s in 描述們 for f in 行成事實.讀(re.sub('\\bof the \\d+ ', 'of the ', s)) if re.match('\\((?:移轉|取分) \\S+ \\S+ (?:\\S+|\\"[^\\"]*\\") 外 ', f)]
    if any((尾(w) == 尾(m[1]) for x in 少的 for w in x[1::2] if w)):
        yield (f"There are {m[1]} left{(' ' + m[2] if m[2] else '')}.", '沒走的＝剩下的')

def _裡面(句, _):
    if (m := re.fullmatch(f'(?:There (?:is|are|was|were) )?({_物})(?: (?:is|are|was|were))? (?:in|inside) ((?:the|his|her|their) [a-z]+ (?:in|on|under|by) the [a-z]+)( now)?\\.', 句)):
        yield (f"{m[2][0].upper() + m[2][1:]} has {m[1]}{m[3] or ''}.", '在它裡面＝它有')

def _達標(句, _):
    if (m := re.fullmatch('(.+?\\bx) (more )?(.+?),? (?:in order )?to (?:reach|meet|hit|achieve) (?:the|his|her|their|its) (?:goal|target|quota)\\.', 句)):
        yield (f'{m[1]} more {m[3]}.', '為了達標＝還差')

def _差多少錢(句, 描述們):
    if (m := re.fullmatch(f"({_主}) (?:still )?(needs?|needed|(?:needs?|has|have) to (?:save|earn|raise|make|collect)) x(?: more)?( to [a-z' ]+)?\\.", 句)) and any((re.search('\\$\\d|\\d dollars', s) and re.search('\\b(?:needs?|needed|wants?|goal|must|has to)\\b', s) for s in 描述們)) and (not re.search('\\bper\\b|\\beach\\b', ' '.join(描述們))):
        yield (f"{m[1]} {m[2]} x more dollars{m[3] or ''}.", '還差的是錢')

def _要做(句, 描述們):
    if (m := re.fullmatch(f"({_主}) (?:needs? to|has to|have to|must|should|can|could|is able to|are able to|wants? to|plans? to) ([a-z]+) ({_物}|x)(| for [a-z' ]+| to [A-Z][a-z]+)\\.", 句)):
        能 = bool(re.search(' (?:can|could|is able to|are able to) ', 句[:m.start(2)]))
        做過 = any((w[1] != m[2] and 詞形.動詞原形(w[1]) == m[2] and (not (能 and (not w[2]))) for s in 描述們 for w in re.finditer('([a-z]+)( (?:\\d|an? |x ))?', s)))
        if not 做過 and ' to ' not in m[3] + m[4].removeprefix(' to ') and (not re.search(_不能拿掉, m[3] + m[4])) and (not re.fullmatch('hold|fit|carry|seat|contain|store|be|have', m[2])) and (詞形.動詞原形(m[2]) == m[2]):
            yield (f'{m[1]} {_三單(m[1], m[2])} {m[3]}{m[4]}.', f'問的是要 {m[2]} 多少')

def _到最後(句, 描述們):
    m = re.fullmatch(f'(.+?\\b(?:left|has|have)\\b.*?) (?:after|once) ((?:all (?:of )?)?(?:these|those|this|that|his|her|their|the|paying|[a-z]+ing)\\b[^,]*)\\.', 句)
    if not m or re.search('\\d|\\b(?:first|second|third|last|next|one|two|three|four|five|x|if|before|then)\\b|\\b(?:' + '|'.join(('days?', 'weeks?', 'months?', 'years?', 'hours?', 'minutes?', 'morning', 'Monday', 'Friday')) + ')\\b', m[2]):
        return
    if re.match('(?:all (?:of )?)?(?:these|those|this|that)\\b', m[2]):
        yield (m[1] + '.', f'after {m[2]}＝題目說的都算完')
        return
    動們 = {詞形.動詞原形(w) for w in re.findall('[a-z]+', m[2]) if w.endswith('ing')} - {None}
    末 = next((s for s in reversed(描述們) if re.search('\\d', s)), '')
    幹 = lambda w: 詞形.幹(w) or w
    東西 = {幹(w) for w in re.findall('[a-z]+', m[2]) if not w.endswith('ing')} - {'all', 'of', 'the', 'his', 'her', 'their', 'and', 'for', 'to'}
    if 動們 and 動們 <= {詞形.動詞原形(w) for w in re.findall('[a-z]+', 末)} and (東西 <= {幹(w) for w in re.findall('[a-z]+', 末)}):
        yield (m[1] + '.', f'題目最後講的就是 {m[2]}')

def _人們(描述們, 型別=('人',)) -> set:
    import 接基本行
    return {d['原字'] for s in 描述們 for d in 語.取欄(接基本行.基本行(s), '詞') if d['型別'] in 型別}

def _大家(句, 描述們):
    合 = '(?:altogether|together|in total|combined)'
    名 = _人們(描述們)
    if (m := re.fullmatch(f'(?:(?:The|These|All) )(two|three|four|five|six) (?:[a-z]+ )?[a-z]+ ([a-z]+) (x .+?) {合}(?: in total)?\\.', 句)):
        if len(名) == 數詞.個[m[1]]:
            yield (f'They {m[2]} {m[3]} in total.', f'題目剛好講了這 {數詞.個[m[1]]} 個人')
    if (m := re.fullmatch(f'([A-Z][a-z]+) and ([A-Z][a-z]+) ([a-z]+) (x .+?) {合}\\.', 句)):
        if _人們(描述們, ('人', '一群人')) == {m[1], m[2]}:
            yield (f'They {m[3]} {m[4]} in total.', '題目剛好講了這兩個人')

def _省掉的東西(句, 描述們):
    if not (m := re.fullmatch(f'({_主}) ([a-z]+) x\\.', 句)):
        return
    import 接基本行
    種 = set()
    for s in 描述們:
        行 = 接基本行.基本行(s)
        動 = {d['號'] for d in 語.取欄(行, '動') if d['原形'] == 詞形.動詞原形(m[2])}
        受 = {d['誰'] for d in 語.取欄(行, '角') if d['號'] in 動 and d['角色'] == '受'}
        種 |= {d['原字'].lower() for d in 語.取欄(行, '詞') if d['號'] in 受 and d['單複'] == '多'}
    if len(種) == 1:
        yield (f'{m[1]} {m[2]} x {種.pop()}.', f'題目裡 {m[2]} 的只有這一種東西')

def _同義(句, 描述們):
    if (m := re.fullmatch('The (?:total )?number of ([a-z]+(?: [a-z]+)?) (?:that are |which are |who are )?still ((?:in|on|at) (?:the|his|her|their) [a-z]+(?: [a-z]+)?) is x\\.', 句)):
        yield (f'There are x {m[1]} left {m[2]}.', '還在那裡的＝剩下的')
    if re.search('\\bin all\\.$', 句):
        yield (re.sub('\\bin all\\.$', 'in total.', 句), 'in all＝in total')
    if (m := re.fullmatch('(.+ had x .+?) originally\\.', 句)):
        yield (f'{m[1]} at first.', 'originally＝at first')
    if (m := re.fullmatch(f'({_物}|x) belong(?:s|ed)? to ([A-Z][a-z]+|him|her|them)\\.', 句)):
        yield (f"{ {'him': 'He', 'her': 'She', 'them': 'They'}.get(m[2], m[2])} {('own' if m[2] == 'them' else 'owns')} {m[1].replace('x of the ', 'x ')}.".strip(), 'belong to＝own：借出去的還是他的')
    if (m := re.fullmatch(f'({_主}|A [a-z]+ [a-z ]+?) (?:takes|took) x (hours|minutes|seconds|days) to ([a-z]+) (\\d[\\d./]* [a-z]+)( .+)?\\.', 句)) and {*re.findall('[a-z]+', m[5] or '')} <= {w for s in 描述們 for w in re.findall('[a-z]+', s)}:
        yield (f"{m[1]} {_三單(m[1], m[3])} {m[4]}{m[5] or ''} in x {m[2]}.", 'takes … to …＝花這麼久')
    if (m := re.fullmatch('It (?:takes|took) (him|her|them|[A-Z][a-z]+) x (hours|minutes|seconds|days|weeks) to ([a-z]+) (\\d[\\d./]*(?: [a-z]+){1,3}|(?:the|all|his|her)(?: [a-z]+){1,4})\\.', 句)):
        誰 = {'him': 'He', 'her': 'She', 'them': 'They'}.get(m[1], m[1])
        yield (f'{誰} {_三單(誰, m[3])} {m[4]} in x {m[2]}.', 'takes … to …＝花這麼久')
    if (m := re.fullmatch('(The [a-z ]+?s) cost x (dollars|cents) in total\\.', 句)):
        yield (f'{m[1]} cost x {m[2]}.', '那一堆合起來的價錢')
    if re.fullmatch('The total (?:cost|price|bill|amount(?: of money)?)(?: in (dollars|cents))? (?:is|was) x\\.', 句) and len((名 := _人們(描述們))) == 1:
        動 = {詞形.動詞原形(w) for s in 描述們 for w in re.findall('[a-z]+', s)}
        if 'buy' in 動 and (not 動 & {'sell', 'return', 'earn', 'receive'}):
            yield (f"{名.pop()} spends x {('cents' if 'cents' in 句 else 'dollars')} in total.", '只有一個人買東西，總花費＝他花的錢')
    if (m := re.fullmatch('The change (he|she|they|[A-Z][a-z]+) (?:received|receives|gets|got|should (?:get|receive)|will (?:get|receive)) is x\\.', 句)):
        yield (f"{m[1][0].upper()}{m[1][1:]} {_三單(m[1], 'get')} x dollars in change.", 'change＝找的錢')
    if (m := (re.fullmatch('(?:The cashier |He |She |They )?(?:(?:should|will|must) )?(?:gives?|gets?|receives?) (?:(him|her|them) )?back x (dollars|cents)\\.', 句) or re.fullmatch('The cashier (?:should|will|must) (?:give|return) (him|her|them) x (dollars|cents) in change\\.', 句))):
        誰 = {'him': 'He', 'her': 'She', 'them': 'They'}.get(m[1]) or next((w for w in ('He', 'She', 'They') if 句.startswith(w + ' ')), '')
        if 誰:
            yield (f"{誰} {('get' if 誰 == 'They' else 'gets')} x {m[2]} in change.", '拿回來的＝找的錢')

def _點名的幾個人(句, 描述們) -> list:
    人 = '[A-Z][a-z]+'
    if re.match(f'{人}(?:, {人})*,? and {人} (?!each\\b|both\\b)[a-z]+ (?:[a-z]+ )?x [a-z]+', 句) and (not re.search('\\b(?:each|both|every|per|more|fewer|less|than|times|altogether|total|all|together|combined|respectively)\\b', 句)):
        return [(re.sub('\\s*\\.$', '', 句) + ' altogether.', '點名的這幾個合起來')]
    return []
_出來的字 = '(?:falls?|fell|comes?|came|drips?|dripped|leaks?|leaked|flows?|flowed|pours?|poured|runs?|ran|escapes?|escaped|goes|go|spills?|spilled)'

def _還是他的(句, _):
    主 = {'him': 'He', 'her': 'She', 'them': 'They', 'it': 'It'}
    if (m := re.fullmatch(f'({_物}) (?:stays?|stayed|remains?|remained|(?:is|are|was|were) still) with (him|her|them|it|[A-Z][a-z]+|the [a-z]+)\\.', 句)):
        誰 = 主.get(m[2], m[2][0].upper() + m[2][1:])
        yield (f'{誰} {_有(誰)} {m[1]} left.', '還跟著他的＝剩下的')
    if (m := re.fullmatch(f'({_主}) (?:holds?|held|hangs?|hung) on ?to ({_物})\\.', 句)):
        yield (f'{m[1]} {_有(m[1])} {m[2]} left.', '留在手上的＝剩下的')

def _裝不進去的(句, 描述們):
    if (m := re.fullmatch(f'({_物}) (is|are|was|were) (?:left over|left|remaining) (?:once|when|after) (?:all )?the ([a-z]+s) (?:is|are|was|were|have been) (?:all )?(?:full|filled|packed|made|complete|completed|formed)\\.', 句)):
        物, 器 = (m[1], m[3])
    elif (m := re.fullmatch(f'({_物}) (?:(?:is|are|was|were|will be|(?:is|are|was|were) left) without|have no|had no|(?:do|did|will) not (?:fit|go|belong|get put|get|have)(?: (?:in|into|on|onto|inside|to))?|(?:cannot|can not) (?:fit|go|be put|be placed)(?: (?:in|into|on|onto))?|(?:is|are|was|were) not (?:in|on|part of)) (?:an? |any |any full |a full )?(?:(?:full|complete) )?([a-z]+)\\.', 句)):
        物, 器 = (m[1], m[2])
    elif (m := re.fullmatch(f'(?P<物>{_物}) (?:{_還在}|(?:is|are|was|were) not (?:packed|used|placed)) (?:outside|out of|after (?:[a-z]+ )?{_盡量裝} as many) (?:the )?(?:(?:full|complete|filled) )?(?P<器>[a-z]+)(?: as (?:possible|[a-z]+ can))?\\.', 句)):
        物, 器 = (m['物'], m['器'])
    elif (m := re.fullmatch(f'(?P<物>{_物}) (?:is|are|was|were) left over for (?:the )?(?P<人>[a-z]+)\\.|{_主} (?:has|have|had) x extra (?P<多>[a-z]+)\\.', 句)):
        if m['人'] and re.search(f"\\b{m['人']}\\b", ' '.join(描述們)):
            return
        物, 器 = (m['物'] or f"x {m['多']}", '')
    else:
        return
    if _一份幾個(描述們, 器, 物):
        yield (f'{物} are left over.', '沒裝進去的＝裝完剩下的')
_還在 = '(?:(?:is|are|was|were) (?:left over|left|remaining)|remain(?:s|ed)?)'
_盡量裝 = '(?:fill|make|pack|complete)(?:s|ed|ing)?|(?:mak|complet)ing|made'
_盡量裝 = f'(?:{_盡量裝})'

def _一份幾個(描述們, 器: str, 物: str) -> bool:
    幹 = lambda w: 詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()
    return any((len(名) >= 2 and (not 器 or 幹(名[0]) == 幹(器)) and (not 物 or 幹(名[1]) == 幹(物)) for 名 in _每份們(描述們)))

def _每份們(描述們) -> list:
    from 概念 import 行成事實
    return [f.split('"')[1::2] for s in 描述們 for f in 行成事實.讀(re.sub(' can (?:hold|fit|carry)(?= \\d)', ' holds', re.sub(' (?:at most|up to|no more than|a maximum of)(?= \\d)', '', s))) if f.startswith('(率 ') and '"' in f]

def 裝滿幾個(句, 描述們):
    m = re.fullmatch('x (?P<器>[a-z]+) (?:are|is|were|was|will be) (?:completely |totally )?(?:full|filled up)\\.|x (?:completely )?(?:full|complete) (?P<器二>[a-z]+) can (?:be [a-z]+|(?:he|she|they) [a-z]+)\\.|There (?:are|is|will be) x (?:completely )?(?:full|complete) (?P<器三>[a-z]+)\\.', 句)
    器 = m and (m['器'] or m['器二'] or m['器三'])
    if not 器:
        return
    if _一份幾個(描述們, 器, ''):
        yield (f'x {器} can be filled.', '裝滿的有幾個＝可以裝滿幾個')

def 裝滿放後面(問: str) -> str:
    m = re.fullmatch(f'After (?P<事>{_盡量裝} as many [a-z ]+ as (?:possible|[a-z]+ can)), how (?P<問>many .+)\\?', 問.strip())
    return f"How {m['問']} after {m['事']}?" if m else 問

def _照那個快慢(句, 描述們):
    if not (m := re.fullmatch(f'x (?P<單>[a-z]+)(?: of [a-z]+)? (?P<動>[a-z]+)(?: out| down| away| off)?(?P<後> (?:in|after|during|every|each) [^.]+)\\.', 句)):
        return
    from 概念 import 行成事實
    率 = [(f.split('"')[1], f.split('"')[2].split()) for s in 描述們 for f in 行成事實.讀(s) if re.match('\\(做率 \\S+ \\S+ "', f)]
    們 = [(誰, 格) for 誰, 格 in 率 if len(格) > 1 and 格[1] == m['單']]
    if len(們) == 1 and (詞形.動詞原形(們[0][1][0]) == 詞形.動詞原形(m['動']) or (re.fullmatch(_出來的字, m['動']) and re.fullmatch(_出來的字, 們[0][1][0]))):
        誰 = 們[0][0]
        yield (f"{('' if 誰[0].isupper() else 'The ')}{誰} {們[0][1][0]} x {m['單']}{m['後']}.", '出來的就是它流掉的')

def _比另一個(句, 描述們):
    if not (m := re.fullmatch('(?P<誰>(?:(?:The|His|Her) )?[A-Za-z]+(?: [a-z]+)?) (?P<述>(?:[a-z]+ x more [a-z]+(?: [a-z]+)?)|(?:is|was) x [a-z]+ [a-z]+er)\\.', 句)):
        return
    from 概念 import 行成事實
    名們 = {}
    for s in 描述們:
        for f in 行成事實.讀(s):
            if f.startswith('空'):
                return
            if (種 := re.match('\\((做量|歲數|歲數比|量|量值|尺寸|比較) ', f)):
                for 名 in re.findall('"([^"]+)"', f)[:2 if 種[1] == '歲數比' else 1]:
                    名們.setdefault(名.lower(), 名)
    自 = re.sub('^(?:The|His|Her) ', '', m['誰']).lower()
    別 = [v for k, v in 名們.items() if k != 自]
    if 自 in 名們 and len(別) == 1:
        yield (f"{m['誰']} {m['述']} than {('' if 別[0][0].isupper() else 'the ')}{別[0]}.", f'前面只有兩個，跟 {別[0]} 比')

def 載著的(句: str, 描述們) -> str:
    m = re.fullmatch('(?P<誰>(?:The|All|Each|One)(?: the)?(?: [a-z0-9]+)? (?P<車>[a-z]+)) (?P<動>carry|carries|hold|holds|contain|contains) (?P<後>x [a-z].*)', 句)
    if not m or (詞形.單(m['車']) == m['車'] and m['動'][-1] != 's'):
        return ''
    根 = 詞形.動詞原形(m['動']) or m['動']
    每 = [w for s in 描述們 for w in re.findall(f"\\b(?i:{字式('每一個')}) {re.escape(詞形.單(m['車']))} ([a-z]+)", s)]
    return f"{m['誰']} {('has' if m['動'][-1] == 's' else 'have')} {m['後']}" if any(((詞形.動詞原形(w) or w) == 根 for w in 每)) else ''

def _全部那幾個(句, 描述們):
    if (m := re.fullmatch('(There are x [a-z ]+? (?:in|on|at)|x [a-z ]+? are (?:in|on|at)) both (?:of the |the )?([a-z]+)( .+)?\\.', 句)) and any((re.search(f'(?i)\\b(?:2|two) {m[2]}\\b', s) for s in 描述們)):
        yield (f"{m[1]} the 2 {m[2]}{m[3] or ''}.", 'both＝那兩個')
    if (m := re.fullmatch('(.*\\bx [a-z]+ to [a-z]+) all (?:of )?(?:the )?(\\d[\\d,]* [a-z][a-z ]*)\\.', 句)):
        yield (f'{m[1]} {m[2]}.', 'all 180＝180')

def 換們(句: str, 描述們=()) -> list:
    出, 見 = ([], {句})
    待 = [(句, '')]
    while 待:
        這, 因 = 待.pop(0)
        for 換 in (_同義, _全部那幾個, _省掉的東西, _大家, _點名的幾個人, _到最後, _剩, _還是他的, _裝不進去的, 裝滿幾個, _照那個快慢, _比另一個, _沒走的, _裡面, _達標, _差多少錢, _要做):
            for 新, 為 in 換(這, 描述們):
                if 新 not in 見:
                    見.add(新)
                    出.append((新, f'{因}、{為}'.strip('、')))
                    待.append(出[-1])
    return 出
