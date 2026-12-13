# -*- coding: utf-8 -*-
import re
_數 = '\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|dozens?|half|halves|third|thirds|quarter|quarters|twice|thrice|double|triple|pair|couple)\\b'
_份 = '\\b(?:rest|remaining|remainder|left|each|every|per|more|less|fewer|times|all|both|same|as many|as much|percent|total|some|none|another|extra|whole|entire|average|most|least|several|few|many|much)\\b|[%$]'
_名 = "(?:(?:the|a|an|his|her|their|its|my|our|some|this|that)\\s+)?(?:[A-Za-z'-]+\\s+){0,3}[A-Za-z'-]+"

def _乾淨(x):
    return not re.search(_數, x, re.I) and (not re.search(_份, x, re.I))
_規則 = [('目的', re.compile('(,?\\s+(?:so that|so|in order to|because|since)\\s+[^,.;]+)(?=[.,;]?$|,)', re.I)), ('目的', re.compile('(\\s+to (?:buy|get|make|pay for|go to|visit|see|help|celebrate|prepare|use|give to|share with|feed)\\s+[^,.;]+)(?=[.;]?$)', re.I)), ('用途', re.compile('(\\s+(?:on|for)\\s+' + _名 + ')(?=[.;]?$|,)', re.I)), ('去處', re.compile("(\\s+(?:to|into|toward|towards)\\s+(?:the|a|an|his|her|their)\\s+(?:[A-Za-z'-]+\\s+){0,2}[A-Za-z'-]+)(?=[.;]?$|,)", re.I)), ('地點', re.compile("(\\s+(?:at|in|inside|from|near|behind|outside)\\s+(?:the|a|an|his|her|their)\\s+(?:[A-Za-z'-]+\\s+){0,2}[A-Za-z'-]+)(?=[.;]?$|,)", re.I)), ('時間', re.compile('^((?:Yesterday|Today|Tomorrow|Later|Then|Afterwards|Later that day|That (?:morning|afternoon|evening|night)|On (?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|In the (?:morning|afternoon|evening)|Last (?:week|month|year|night)|This (?:morning|week|month|year)),?\\s+)', re.I))]

def 摺(s):
    t, tags = (s, [])
    for _ in range(4):
        hit = False
        for 類, rx in _規則:
            m = rx.search(t)
            if m and _乾淨(m.group(1)):
                rest = t[:m.start(1)] + t[m.end(1):]
                if len(rest.split()) < 3:
                    continue
                tags.append((類, m.group(1).strip(' ,')))
                t = rest
                hit = True
                break
        if not hit:
            break
    if tags and t[:1].islower():
        t = t[:1].upper() + t[1:]
    return (re.sub('\\s+([.,;])', '\\1', t), tags)
