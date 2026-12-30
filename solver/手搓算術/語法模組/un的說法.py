# -*- coding: utf-8 -*-
import re
import 題文正規
import 詞形
from 常識 import un

def _是做(字: str, 原: str) -> bool:
    return (詞形.動詞原形(字.lower()) or 字.lower()) == 原

def 照題(題: str) -> str:
    if not re.search('\\bun[a-z]{3}', 題, re.I):
        return 又做了幾個(題)
    return 一對(反過來做(除了幾個(剩著沒做(題))))

def 沒用掉的(題: str) -> str:
    from 基本.查 import 動作類
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch('How many (?P<un>un[a-z]+) (?P<物>[a-z]+) (?:are|were) (?:there|left)(?: now)?\\?', 問) or re.fullmatch('How many (?P<物>[a-z]+) (?:are|were) (?:still )?(?P<un>un[a-z]+)\\?', 問)
    if not m or not (正 := un.正面(m['un'])) or 動作類((原 := (詞形.動詞原形(正) or 正))) not in ('用掉', '用錢換出去'):
        return 題
    文 = ' '.join(身)
    做過 = [k for k in re.finditer('\\b(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|[Tt]he [a-z]+|[Aa]n? [a-z]+) ([a-z]+) (?=\\d|half|a |an |one )', 文) if (詞形.動詞原形(k[1]) or k[1]) == 原]
    return ' '.join([*身, f"How many {m['物']} are left?"]) if 做過 and (not re.search(f'\\b(?:un)?{正}\\b', 文.replace(' sold ', ' ') if 原 == 'sell' else 文)) else 題

def 剩著沒做(題: str) -> str:

    def 換(m):
        if not un.正面(m['un']) or (not m['頭'] and (not m['又']) and (m['是'] in ('are', 'were', 'was', 'is'))):
            return m[0]
        return f"{(m['前'][:1].upper() if m['頭'] else m['前'][:1])}{m['前'][1:]} {(m['是'] if m['是'] in ('are', 'is') else 'were')} {m['un']}."
    return re.sub('(?:(?<=[.] )|^)(?P<頭>(?:At|By) the end of (?:the|that) [a-z]+, )?(?P<前>\\d+ (?:of the )?[a-z]+) (?P<是>were|was|are|is|went|remained|stayed|remain|stay) (?P<又>(?:still |left |all )*)(?P<un>un[a-z]+)\\.', 換, 題)

def 除了幾個(題: str) -> str:
    問的 = {x for w in re.findall('\\bun[a-z]+', 題.lower()) if (x := un.正面(w))}
    return re.sub('\\bAll (?:but|except) (?P<幾>\\d+)(?: of the)? (?P<物>[a-z]+) (?P<是>are|were|have been|had been) (?P<做>[a-z]+)\\.', lambda m: f"{m['幾']} {m['物']} {('were' if 'had' in m['是'] or m['是'] == 'were' else 'are')} un{m['做']}." if m['做'] in 問的 else m[0], 題)

def 一對(題: str) -> str:
    m = re.fullmatch('(?:There (?:are|were)|(?:[A-Z][a-z]+|The [a-z]+) (?:has|had)) (?P<全>\\d+) (?P<物>[a-z]+)\\. (?P<幾>\\d+)(?: (?P<物二>[a-z]+)| of (?:them|the (?P<物三>[a-z]+))) (?P<是>are|were|is|was) (?:still )?(?P<甲>[a-z]+)\\. How many (?:of the )?(?P<物四>[a-z]+) (?P<問是>are|were) (?:still )?(?P<乙>[a-z]+)\\?', 題)
    if not m or any((m[k] and (詞形.幹(m[k]) or m[k]) != (詞形.幹(m['物']) or m['物']) for k in ('物二', '物三', '物四'))) or int(m['幾']) > int(m['全']) or ((m['是'] in ('are', 'is')) != (m['問是'] == 'are')):
        return 題
    甲, 乙 = (m['甲'], m['乙'])
    if (un.正面(甲) or 甲) != (un.正面(乙) or 乙) or not un.正面(f'un{un.正面(甲) or 甲}') or (not (un.正面(甲) or un.正面(乙))):
        return 題
    說 = lambda w: 'unopened' if un.正面(w) else 'opened'
    return f"There are {m['全']} letters. {m['幾']} {('letter is' if m['幾'] == '1' else 'letters are')} {說(甲)}. How many letters are {說(乙)}?"

def 反過來做(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) != 2 or len(re.findall('\\d+', 題)) != 2:
        return 題
    後 = re.fullmatch('(?:Then |Later,? |After that,? )?(?:[A-Z][a-z]+|he|she|they|The [a-z]+) (?P<動>un[a-z]+) (?P<幾>\\d+)(?: of (?:them|the [a-z]+)| (?P<物>[a-z]+))\\.', 身[1])
    if not 後 or not (做 := un.還原(後['動'])):
        return 題
    原, 分 = 做
    前 = re.fullmatch('(?:[A-Z][a-z]+|The [a-z]+) (?P<做>[a-z]+) (?P<全>\\d+) (?P<物>[a-z]+)\\.', 身[0]) or re.fullmatch('(?P<全>\\d+) (?P<物>[a-z]+) (?:are|were) (?P<做>[a-z]+)\\.', 身[0]) or re.fullmatch('(?:There (?:are|were)|(?:[A-Z][a-z]+|The [a-z]+) (?:has|had)) (?P<全>\\d+) (?P<做>[a-z]+) (?P<物>[a-z]+)\\.', 身[0])
    if not 前 or not _是做(前['做'], 原) or (後['物'] and (詞形.幹(後['物']) or 後['物']) != (詞形.幹(前['物']) or 前['物'])) or (int(後['幾']) > int(前['全'])):
        return 題
    物 = 前['物']
    問的 = re.fullmatch(f'How many (?:of the )?{物} (?:are|were|stay|remain|does [a-z]+ have|do they have) (?:still |now |left )*(?P<樣>[a-z]+)(?: now)?\\?', 問) or re.fullmatch(f'How many (?:still )?(?P<樣>[a-z]+) {物} (?:are|were|does|do|did)\\b[^?]*\\?', 問)
    還要 = re.fullmatch(f'How many (?:more )?{物} (?:are|were) (?:still )?left to un{原}\\?', 問)
    if not 還要 and (not 問的 or 問的['樣'] not in (分, f'un{分}')):
        return 題
    樣 = 'unopened' if not 還要 and 問的['樣'].startswith('un') else 'opened'
    return f"There are {前['全']} letters. {後['幾']} {('letter is' if 後['幾'] == '1' else 'letters are')} unopened. How many letters are {樣}?"

def 又做了幾個(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) != 2 or len(re.findall('\\d+', 題)) != 2:
        return 題
    前 = re.fullmatch('(?P<誰>[A-Z][a-z]+) (?:has|had) (?P<全>\\d+) (?P<做>[a-z]+) (?P<物>[a-z]+)\\.', 身[0])
    後 = re.fullmatch('(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) (?P<幾>\\d+) more(?: (?P<物>[a-z]+))?\\.', 身[1])
    if not 前 or not 後 or (後['物'] and 後['物'] != 前['物']) or (後['誰'] not in (前['誰'], 'He', 'She')) or (not un.正面(f"un{前['做']}")) or (詞形.動詞原形(前['做']) != 詞形.動詞原形(後['動'])) or (not re.match(f"How many {前['做']} {前['物']} (?:does|did) ", 問)):
        return 題
    物 = 前['物']
    return f"{前['誰']} has {前['全']} {物}. {前['誰']} gets {後['幾']} more {物}. How many {物} does {前['誰']} have?"

def 沒賣掉的(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) < 2 or not re.search('\\b(?:dollars|money|earn|revenue)\\b', 問) or 'unsold' in 問:
        return 題
    題 = re.sub('\\bsold the unsold [a-z]+\\b', 'sold the rest', 題)
    *身, 問 = 題文正規.切句(題)
    誰 = '(?P<誰>[A-Z][a-z]+)'
    for i, s in enumerate(身):
        if (m := re.fullmatch(f'{誰} sold all (?:but|except) (?P<幾>\\d+)(?: of (?:them|the (?P<物>[a-z]+)))? (?P<後>(?:for|at) \\$\\d[^.]*)\\.', s)):
            物 = m['物'] or (k[-1] if (k := re.findall('\\d+ ([a-z]+)', ' '.join(身[:i]))) else '')
            if not 物:
                return 題
            新 = [f"{m['誰']} gave away {m['幾']} {物}.", f"{m['誰']} sold the rest {m['後']}."]
            return ' '.join([*身[:i], *新, *身[i + 1:], 問])
        if (m := re.fullmatch('(?P<幾>\\d+) (?P<物>[a-z]+) (?:were|was|are) unsold\\.', s)) and i + 1 < len(身) and (k := re.fullmatch(f"{誰} sold (?:the (?:rest|others|other {m['物']})|each (?:one|{詞形.幹(m['物'])})) (?P<後>(?:for|at) \\$\\d+(?:\\.\\d+)?)(?: (?:each|apiece))?\\.", 身[i + 1])):
            新 = [f"{k['誰']} gave away {m['幾']} {m['物']}.", f"{k['誰']} sold the rest {k['後']} each."]
            return ' '.join([*身[:i], *新, *身[i + 2:], 問])
    return 題
