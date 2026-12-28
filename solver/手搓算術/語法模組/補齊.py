# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_價 = re.compile('(?i)(?:\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?) dollars?)')
_不碰 = re.compile('(?i)\\b(?:not|never|than|twice|half|double|percent|discount|off|tax|tip|shipping|free|per (?:day|week|month|hour)|every|sells?|sold|gives?|gave|lost|loses|broken|torn|if (?!each|one|every))\\b|%')
_有的 = re.compile('(?i)\\b(?:has|have|had|already|owns?|owned|collected|found|got)\\b')
_要的 = re.compile('(?i)\\b(?:needs?|needed|wants?|wanted|requires?|required|full set|complete|collection|set (?:is|has|of)|total|in all|goal|must have|each of (?:its|the|his|her)|for each|singers?|students?|players?|members?|guests?|people|children|kids)\\b')
_要補 = re.compile('(?i)\\b(?:finish|complete|rest|remaining|need|needs|spend|pay|cost|buy|more|missing|others)\\b')

def 先算(題: str, 問一題) -> str:
    import 長方水箱
    import 題文正規
    if re.search('[\\u4e00-\\u9fff:]', 題) or not re.search('(?i)\\bhow much\\b', 題) or (not re.search('(?i)\\b(?:each|one|apiece|per|an? [a-z]+ costs?)\\b', 題)) or _不碰.search(題):
        return ''
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    if not 句:
        return ''
    if (m := re.match('(?i)(?:if|since) (?P<件>[^,?]*\\d[^,?]*), (?P<問>how much [^?]+\\?)$', 問)):
        句, 問 = ([*句, m['件']], m['問'])
    if re.search('\\d', 問) or not _要補.search(問) or (not re.match('(?i)how much (?:money |more money |in total |in all )?(?:will|does|do|did|would|must|should|is|are|has|have)\\b', 問)) or re.search('(?i)\\b(?:left|change|have now)\\b', 問):
        return ''
    段們 = [y for x in 句 for y in re.split('(?i),? (?:and|but|so|while) (?=[^,]*\\d)|[,;] (?=[^,]*\\d)', 長方水箱._寫成數(re.sub('\\bone (?=costs?\\b)', 'it ', x.rstrip('. '))))]
    價 = 有 = 要 = 物 = ''
    需要 = bool(_要的.search(' '.join(句)))
    for x in 段們:
        數們 = re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', x)
        if not 數們:
            continue
        if len(數們) != 1:
            return ''
        if (m := _價.search(x)):
            if 價 or not re.search('(?i)\\b(?:each|it|per|apiece|an?|one)\\b', x):
                return ''
            價 = m['甲'] or m['乙']
        elif _有的.search(x) and (not re.search('(?i)\\b(?:needs?|needed|wants?|full set|total|members|singers|students|players|people|children|kids|guests)\\b', x)) and (not 有):
            有 = 數們[0]
        elif not 要 and 需要:
            要 = 數們[0]
        else:
            return ''
    if not (價 and 有 and 要) or '.' in 有 + 要:
        return ''
    r = 問一題(f"Tom needs {要.replace(',', '')} figures. Tom has {有.replace(',', '')} figures. How many more figures does Tom need?")
    差 = str(r.get('答') or '') if r.get('判') == '答' else ''
    return f'Tom buys {差} figures for {價} dollars each. How much does Tom pay?' if 差.isdigit() and int(差) > 1 else ''
