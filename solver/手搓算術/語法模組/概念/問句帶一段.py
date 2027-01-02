# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 單位換算
import 數詞
import 文法還原
import 詞形
import 詞形通用
import 題文正規
from 詞形 import 單 as _單
_數字 = [w for w, n in 數詞.整數詞().items() if 2 <= n <= 12 and w.isalpha() and w.isascii()]
_時 = f"(?:{'|'.join(單位換算.時間單位())})"
_名 = '[A-Z][a-z]+(?: [A-Z][a-z]*)?'
_一句話 = '(?:(?:the |an? |each |every )?(?:\\d[\\d,.]* |one |half )?(?:[a-z]+ ){1,3}?|[A-Z][a-z]+ |\\d+ |he |she |they |it )(?:of (?:the |his |her |them ?)?(?:[a-z]+ )?)?(?:is|are|was|were|has|have|equals?|pass|passed|leaves?|left|belongs?|weighs?|holds?|contains?|costs?|[a-z]+ed)\\b|(?:[A-Z][a-z]+|he|she|it) [a-z]+s (?=\\d|the |an? |his |her )'
_段尾 = '(?=[.,;?]| and | while | but |$)'

def _多(w: str) -> str:
    return 詞形通用.生(_單(w), 'n', '多')

def _一個(w: str) -> str:
    return f"{('an' if w[0] in 'aeiou' else 'a')} {w}"

def _身句(句: str, 題: str) -> list:
    if (們 := re.findall('\\b\\d+ ([a-z]+) daily\\b', 句)) and len(set(們)) == 1:
        句 = re.sub('\\b(\\d+) daily\\b', f'\\1 {們[0]} daily', 句)
    句 = re.sub(f'(\\d[a-z ]*?) (daily|hourly|weekly){_段尾}', lambda m: f"{m[1]} each {('day' if m[2] == 'daily' else m[2][:-2])}", 句)
    句 = 文法還原.大寫開頭(re.sub('^While [a-z]+ing it(?: (?:at|in|on) (?:the )?[a-z]+)?, (?=[A-Z]|he |she |the )', '', 句))
    if (m := re.fullmatch('(?:Altogether,? |In all,? |In total,? )?[Tt]he ([a-z]+) count is (\\d+),? and the ([a-z]+) count is (\\d+)\\.', 句)) and all((len(re.findall(f'\\b{w}s?\\b', 題)) == 1 for w in (m[1], m[3]))):
        return [f'There are {m[2]} {_多(m[1])} and {m[4]} {_多(m[3])}.']
    if (m := re.fullmatch('(?P<前>.+?),? and (?P<答>\\d+) is obtained as the (?:answer|result)\\.|(?P<前二>When .+), (?P<答二>\\d+) is obtained as the (?:answer|result)\\.', 句)):
        前 = re.sub('\\bhas (then )?been ', lambda x: f"is {x[1] or ''}", m['前'] or m['前二'])
        前 = re.sub('\\band (\\d+) is (then )?', 'and \\1 is \\2', 前)
        return [f"{前}, and the answer is {m['答']}." if m['前'] else f"{前}, the answer is {m['答二']}."]
    if (m := re.fullmatch('The (\\d+) ([a-z]+) (?:all )?have the same [a-z]+: (.+)\\.', 句)):
        return [f'There are {m[1]} {m[2]}.', f"Each {_單(m[2])} has {m[3].replace(' plus ', ' and ')}."]
    if (m := re.fullmatch('(?:Every one|Each(?: one)?|All) of the (\\d+) ([a-z]+) belongs? to (?:exactly )?one of (?:the )?two [a-z]+: (?:the )?([a-z]+) (?:and|or) (?:the )?([a-z]+)\\.', 句)):
        return [f'There are {m[1]} {m[2]}.', f'Each {_單(m[2])} is either {_一個(_單(m[3]))} or {_一個(_單(m[4]))}.']
    if (m := re.fullmatch('An? ([a-z]+) includes (\\d+ [a-z]+(?:, \\d+ [a-z]+)*,? and \\d+ [a-z]+)\\.', 句)):
        return [f'Each {m[1]} has {m[2]}.']
    if (m := re.fullmatch(f'(?P<誰>{_名}) (?:now )?has (?P<全>\\d+) (?P<物>[a-z]+)(?: now)?, including (?:the )?(?P<幾>\\d+)(?: (?P<物二>[a-z]+))?(?: that)? (?P<他>he|she) (?P<拿>received|got|bought|found|won)(?P<尾> [a-z ]+)?\\.', 句)):
        if m['物二'] in (None, m['物']):
            return [f"{m['誰']} has {m['全']} {m['物']} now.", f"{文法還原.大寫開頭(m['他'])} {m['拿']} {m['幾']} {m['物']}{m['尾'] or ''}."]
    if (m := re.fullmatch(f'(?P<誰>{_名}) (?:now )?has (?P<全>\\d+) (?P<物>[a-z]+)(?: now)?, (?P<幾>\\d+) of which (?P<他>he|she) (?P<拿>got|received|bought|found|won)(?P<尾> [a-z ]+)?\\.', 句)):
        return [f"{m['誰']} has {m['全']} {m['物']} now.", f"{文法還原.大寫開頭(m['他'])} {m['拿']} {m['幾']} {m['物']}{m['尾'] or ''}."]
    return [句]

def _誰(身: list) -> str:
    人 = {m[1] for s in 身 if (m := re.match(f'({_名}) [a-z]+', s)) and m[1] not in ('The', 'There', 'Each', 'He', 'She', 'It', 'They', 'In', 'Every', 'All', 'Of', 'An', 'A')}
    if len(人) == 1:
        return 人.pop()
    東 = re.match('(?:An?|The) ([a-z]+) [a-z]+s\\b', 身[-1]) if 身 and (not 人) else None
    return f'The {東[1]}' if 東 else ''

def _排好(身: list, 問: str) -> tuple:
    文 = ' '.join(身)
    尾數 = re.match(f'(?i)^after how many ({_時}s) will (?:just |only |exactly )?(\\d[\\d.,]* [a-z]+(?: of [a-z]+)?) (?:remain|be left)(?P<處> in the [a-z ]+)?\\?$', 問)
    if 尾數:
        問 = f"After how many {尾數[1]} will there be {尾數[2]}{尾數['處'] or ''}?"
    if (m := re.match(f'(?i)^starting with (?P<有>\\d+ [a-z]+(?: (?:in|on|at) [a-z ]+)?), (?P<問>how many {_時}s until .+)$', 問)):
        身, 問 = ([*身, f"There are {m['有']}."], 文法還原.大寫開頭(m['問']))
    if (m := re.match(f'(?i)^how many ({_時}s) until (\\d[\\d.,]* [a-z]+(?: of [a-z]+)?) are (in .+|on .+|left)\\?$', 問)):
        問 = f"After how many {m[1]} will there be {m[2]}{('' if m[3] == 'left' else ' ' + m[3])}?"
    if (m := re.match('^After (?P<做>[a-z]+ing) as many (?:complete |whole |full )?(?P<物>[a-z ]+?) as possible, (?P<問>how many .+)$', 問)) and (誰 := _誰(身)):
        身, 問 = ([*身, f"{誰} makes as many {m['物']} as possible."], 文法還原.大寫開頭(m['問']))
    if (m := re.match('^(?:Once|After) (?:he|she|they) (?:has|have) filled (?:the greatest possible number of|as many) (?:full |complete )?[a-z]+(?: as possible)?, (?P<問>(?:how many|what) .+)$', 問)) and re.search('\\d+ [a-z]+ each\\b|\\beach [a-z]+ holds\\b|\\bin each\\b', 文):
        問 = 文法還原.大寫開頭(m['問'])
    問 = re.sub('(?i)^what is the (?:count|total count|number) of ([a-z]+) that (remain|are left)\\b', lambda m: f'How many {m[1]} {m[2]}', 問)
    if (m := re.match(f'^By how many (?P<單>{_時}s) did (?P<贏>{_名}) beat (?P<輸>{_名})\\?$', 問)):
        身 = [re.sub(f"\\b({m['贏']}|{m['輸']}) finished(?: the [a-z]+)? in (?=\\d)", '\\1 took ', s) for s in 身]
        問 = f"How many more {m['單']} did {m['輸']} take than {m['贏']}?"
    if (m := re.match(f"^By how much does (?P<甲>{_名})['’]s (?P<物>money|[a-z]+) exceed (?P<乙>{_名})['’]s(?: (?P=物))?\\?$", 問)):
        問 = f"How much more {m['物']} does {m['甲']} have than {m['乙']}?"
    if re.match('(?i)^how much money (?:from these [a-z]+ )?(?:remains|is left)\\?$', 問) and re.fullmatch(_名, (誰 := _誰(身))):
        問 = f'How much money does {誰} have left?'
    if (m := re.match(f'^By how many (?P<單>{_時}s) did (?P<贏>{_名}) win\\?$', 問)) and len((跑 := re.findall(f'({_名}) finished(?: the [a-z]+)? in (?=\\d)', 文))) == 2 and (m['贏'] in 跑):
        身 = [re.sub(' finished(?: the [a-z]+)? in (?=\\d)', ' took ', s) for s in 身]
        問 = f"How many more {m['單']} did {next((x for x in 跑 if x != m['贏']))} take than {m['贏']}?"
    if re.search('\\b(?:identical|equal-weight|[Ee]qual [a-z]+ weigh)\\b', 文):
        問 = re.sub('^How much does (?:a single|one|each) ([a-z]+) weigh,? in ([a-z]+)\\?$', 'How many \\2 does each \\1 weigh?', 問)
        問 = re.sub('(?<=\\bdoes )one (?=[a-z]+ (?:weigh|cost|hold)\\?)', 'each ', 問)
    if (m := re.match('^(How many [a-z]+) in the ([a-z]+) (do not .+)$', 問)) and re.match(f'An? {m[2]} has ', 文) and (len(re.findall(f'\\b{m[2]}\\b', 文)) == 1):
        問 = f'{m[1]} {m[3]}'
    問 = re.sub('^How many of these ((?:[a-z]+ )?items) ', 'How many \\1 ', 問)
    if (m := re.match("^How many did (he|she) have (?:before (?:today's|the|this|that) [a-z]+|before that|yesterday)\\?$", 問)):
        物 = {x for x in re.findall('\\d+ ([a-z]+)', 文)}
        問 = f'How many {物.pop()} did {m[1]} have before?' if len(物) == 1 else 問
    if (m := re.match('(?i)^(?:issue|give|hand|hand out|pass out|distribute|send) (?P<幾>\\d+)(?: (?P<物>[a-z]+))? (?:(?:apiece|each) to|to each of) (?P<群>(?:the )?\\d+ [a-z]+),? (?:and |then |and then )?(?P<問>(?:count|find) .+|how many .+)$', 問)) and (物 := ((m['物'] if m['物'] not in ('each', 'apiece') else '') or (x[1] if (x := re.search('\\b(?:un[a-z]+|remaining|leftover) ([a-z]+)[.?]$', m['問'])) else ''))):
        身, 問 = ([*身, f"{m['幾']} {物} are given to each of {m['群']}."], 文法還原.大寫開頭(m['問']))
        問 = f'How many {物} are left?' if re.search('\\bun(?:issued|given|used|distributed|sent)\\b|\\bleft\\b|\\bremain', 問) else 問
    if (m := re.match('(?i)^count every ([a-z]+) member\\.$', 問)) and re.search(f'\\d+ {m[1]}s\\b', 文):
        問 = f'How many members are in the {m[1]}s?'
    if (m := re.match(f'^How long, in ({_時}s), (will it take|does it take)(?: (?:until|for))? (.+?)\\?$', 問)):
        問 = f'In how many {m[1]} will they meet?' if re.fullmatch('(?:until )?(?:the two |both |the )[a-z]+ (?:to )?meet', m[3]) else f'How many {m[1]} {m[2]} {m[3]}?' if m[3].startswith('to ') else 問
    if (m := re.match(f'(?i)^at (?:a|the) rate of (?P<幾>\\d[\\d.]*) (?P<單>[a-z]+) (?:an?|per|each|every) (?P<時>{_時}), how much (?P<物>[a-z]+) (?P<做>[a-z]+s)(?P<往>(?: out of| into| through| from| out| in)?) (?P<處>an?|the) (?P<桶>[a-z]+) in (?P<久>\\w+) (?P=時)s\\?$', 問)):
        身 = [*身, 文法還原.大寫開頭(f"{m['物']} {m['做']}{m['往']} {m['處']} {m['桶']} at {m['幾']} {m['單']} per {m['時']}.")]
        問 = f"How many {_多(m['單'])} of {m['物']} {詞形.動詞原形(m['做']) or m['做']}{m['往']} the {m['桶']} in {m['久']} {m['時']}s?"
    if (m := re.match(f'^How many ({_時}s) do both ([a-z]+) (?:last|cover|take)\\?$', 問)):
        問 = f'How many {m[1]} do the two {m[2]} last in all?'
    if (m := re.match(f'^How many ({_時}s) pass from when (?P<他>he|she) starts [a-z]+ing(?: it)? until the (?P<物>[a-z]+) (?:finishes|ends|is over)\\?$', 問)):
        問 = f"How many {m[1]} does it take {('him' if m['他'] == 'he' else 'her')} to finish the {m['物']}?"
    if (m := re.match('^(How many (?:different )?(?P<套>[a-z]+) can be (?:made|chosen|formed)) by (?:choosing|picking|selecting) one of each\\?$', 問)) and len((種 := re.findall('\\b\\d+ (?:types|kinds|flavors|sorts|varieties) of ([a-z]+)', 文))) >= 2:
        身, 問 = ([*身, f"{文法還原.大寫開頭(_一個(_單(m['套'])))} has {', '.join(('one ' + _單(w) for w in 種[:-1]))} and one {_單(種[-1])}."], m[1] + '?')
    if (m := re.match('^How many (square [a-z]+) (?:of [a-z]+ )?(?:cover|are needed to cover) all (?:six|6) (?:exterior |outer |outside )?faces\\?$', 問)) and (盒 := re.search('\\b(?:[Aa]|[Tt]he) (?:closed )?(?:rectangular )?([a-z]+) is \\d', 文)):
        問 = f'What is the surface area of the {盒[1]} in {m[1]}?'
    if (m := re.match('^What will their age difference be in (\\w+ years)\\?$', 問)) and (兩 := re.search(f'\\b({_名}) is (?:currently |now )?\\w+ years (older|younger) than ((?:his|her) [a-z]+|{_名})', 文)):
        問 = f'In {m[1]}, how many years {兩[2]} will {兩[1]} be than {兩[3]}?'
    if (m := re.match('(?i)^(\\w+ years) from now, how old(?: in years)? will (someone|a [a-z]+) who is (?:currently |now )?(\\d+)(?: years old)?(?: now)? be\\?$', 問)):
        身, 問 = ([*身, f'{文法還原.大寫開頭(m[2])} is {m[3]} years old now.'], f'How old will he be in {m[1].lower()}?')
    if (m := re.match('(?i)^if the ([a-z]+) (?:were|are) (?:laid|placed|put|joined) end to end, how many ([a-z]+) (?:long )?would (?:they|the \\1)(?: measure| be)(?: long)?(?: altogether| in all| in total)?\\?$', 問)):
        問 = f'What is the total length of the {m[1]} in {m[2]}?'
    if (m := re.match('(?i)^unfortunately, (\\w+) of them (?:had been|were|are) sold out, (?:so )?(how many .+?) do they (?:actually |still )?(?:provide|offer|sell|have)(?: now| left)?\\?$', 問)):
        身, 問 = ([*身, f'{文法還原.大寫開頭(m[1])} of them were sold out.'], f'{文法還原.大寫開頭(m[2])} are left?')
    return (身, 問)
_帶頭 = '(?:Since|Because|Given that|Knowing that|Seeing that|Noting that|Now that|Unfortunately,|However,|But,?(?: if)?|Once|After|When|If)'

def _數一數(問: str) -> str:
    m = re.match('(?i)^(?:and |then )?count (?P<餘>.+?)[.?]$', 問)
    if not m:
        return 問
    餘 = m['餘']
    if re.search('(?i)\\b(?:how|number|both)\\b|, ', 餘):
        return 問
    if (k := re.fullmatch('(?:what (?:is|was|remains?)|those(?: that are)?|the ones(?: that are)?)(?: (?P<樣>.+))?', 餘)):
        return f"How many are {k['樣'] or 'left'}?"
    if (k := re.fullmatch('(?:every|each) (?P<物>[a-z]+(?: [a-z]+)??)(?P<處> (?:in|on|at) .+)?', 餘)):
        *前, 頭 = k['物'].split()
        物 = ' '.join([*前, 詞形通用.生(頭, 'n', '多')])
        return f"How many {物} are {(k['處'] or ' there').strip()}{('' if k['處'] else ' in all')}?"
    if (k := re.fullmatch('(?:all )?the (?P<物>[a-z]+s) of (?P<群>(?:all )?(?:the |his |her )?(?:\\d+ |[a-z]+ )?[a-z]+s)', 餘)):
        return f"How many {k['物']} do {k['群']} have?"
    if (k := re.fullmatch('(?:all )?(?:of )?(?:the|his|her|their) (?P<物>[a-z]+(?: [a-z]+)??)(?P<處> (?:in|on|at|left|remaining) ?.*)?', 餘)):
        if k['物'].startswith('possible '):
            return 問
        return f"How many {k['物']} are {k['處'].strip()}?" if k['處'] else f"How many {k['物']} are there?" if ' ' not in k['物'] else f"Find the number of {k['物']}."
    return 問

def _幾個單位(問: str) -> str:
    m = re.match('(?i)^how many (?P<小>[a-z]+)(?: of (?P<物>[a-z]+))? are (?:there )?in (?P<幾>\\d[\\d.,]*|[a-z]+) (?P<大>[a-z]+)(?: of (?P<物二>[a-z]+))?\\?$', 問)
    if not m or bool(m['物']) == bool(m['物二']):
        return 問
    小, 大, 物 = (單位換算.單位(m['小']), 單位換算.單位(m['大']), m['物'] or m['物二'])
    if not 小 or not 大 or 小.dim != 大.dim or (m['幾'] in ('a', 'an', 'one', 'each', 'every', 'the')):
        return 問
    return f"There are {m['幾']} {m['大']} of {物}. How many {m['小']} of {物} are there?"

def 帶的那段拆開(題: str) -> str:
    原身, 原 = ((x := (題文正規.切句(題.strip()) or ['']))[:-1], x[-1])
    身, 問 = ([y for s in 原身 for y in _身句(s, 題)], 原)
    if re.match('^The (number|value) (?:is to|must) be found\\.$', 問):
        問 = 'What is the number?'
    if (m := re.match(f'^(?P<頭>{_帶頭}) (?P<段>[^?]+?), (?P<問>(?:how (?:many|much)|what|count|find) [^?]+[.?])$', 問)):
        段, 後 = (m['段'], m['問'])
        動 = re.match(_一句話, 段)
        說 = re.sub('\\b(?:has|have) been ([a-z]+(?:ed|en|t|n))\\b', lambda x: f"{('is' if x[0].startswith('has') else 'are')} {x[1]}", 段)
        說 = re.sub('^(\\d+) belongs? to the ([a-z]+)$', 'there are \\1 \\2', 說)
        if 動 and __import__('換成問的單位').說的是換算(段):
            問 = 文法還原.大寫開頭(後)
        elif 動 and (not re.match('[a-z]+ing\\b', 段)) and (not re.search('\\b(?:would|could|should|might|were to|had|not|only|as many|possible)\\b', f'{段} {後}')) and re.search('\\d|\\b(?:one|half|a third|a quarter)\\b', 段) and (m['頭'] not in ('If', 'When') or 後.lower().startswith(('count', 'find'))) and (m['頭'] not in ('After', 'Once') or 說 != 段 or re.search('\\bpass(?:es|ed)?$', 段) or 後.lower().startswith(('count', 'find'))):
            身, 問 = ([*身, 文法還原.大寫開頭(說) + '.'], 文法還原.大寫開頭(後))
    身, 問 = _排好(身, 問)
    問 = _數一數(問)
    問 = _幾個單位(問)
    問 = re.sub(f"(?<=\\b(?:in|by) )({'|'.join(_數字)}) (?={_時}s\\b)", lambda m: f'{數詞.整數詞()[m[1]]} ', 問)
    if re.fullmatch('How many are left\\?', 問) and len((物 := set(re.findall('(?<![\\d.$])\\d+ ([a-z]+)\\b', ' '.join(身))))) == 1 and ((那 := 物.pop()) == _多(那)) and (not re.search('(?<![\\d.$])\\d+ (?!%s\\b)' % 那, ' '.join(身))):
        問 = f'How many {那} are left?'
    return ' '.join([*身, 問]) if (身, 問) != (原身, 原) else 題
