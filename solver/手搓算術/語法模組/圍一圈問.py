# -*- coding: utf-8 -*-
import re
import 尺寸句 as 法

def 換(問句: str) -> list:
    問 = re.sub('\\s+', ' ', 問句.strip().rstrip('?').strip())
    問 = re.sub('(?i) (?:exactly |just )?once(?= around\\b)|(?<=\\bgo) (?:exactly|completely|entirely)(?= around\\b)', '', 問)
    if (m := re.fullmatch('(?i)how many ([a-z]+) is it (?:all the way )?around ((?:the|his|her|this) [a-z ]+)', 問)):
        return [f'it is ¿ {m[1]} around {m[2]}']
    字們 = re.findall('[a-z]+', 問.lower())
    物 = next((w for w in 字們 if w in 法._詞['圍物']), None)
    單 = re.match('(?i)how many ([a-z]+) of ', 問) or re.search('(?i) in ([a-z]+)$', 問)
    if {*字們} & {'cost', 'costs', 'pay', 'spend', 'charge', 'dollars', 'money'}:
        return []
    if 'more' in 字們:
        return []
    if not 物 or not re.match('(?i)how (?:much|many|long)\\b|what length\\b', 問):
        return []
    全邊 = re.search('(?i)\\ball (?:four |three |of its |the |its )*sides(?: of (?P<誰>(?:the|his|her) [a-z ]+?))?$', 問)
    if not 全邊 and re.search('(?i)\\bsides?\\b|\\bpart\\b|\\bhalf\\b', 問):
        return []
    圍 = re.search(f"(?i)\\b(?:{'|'.join([*法._詞['圍的說法'], *法.說尺寸的字('圍好')])}) (?P<誰>it|(?-i:[A-Z][a-z]+ [A-Z])|(?:the|his|her|this) [a-z ]+?)(?: completely| entirely)?(?: in [a-z]+)?$", 問)
    if not 全邊 and (not 圍):
        return []
    誰 = (全邊['誰'] if 全邊 else 圍['誰']) or 'it'
    return [f"¿{(' ' + 單[1] if 單 else '')} of {物} are needed to go around {誰}"]
