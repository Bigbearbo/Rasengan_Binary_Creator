# -*- coding: utf-8 -*-
import re
_動 = '(?:continues?|continued|keeps?|kept|goes|go|travels?|works?|drives?|rides?|walks?|runs?|moves?|flows?|fills?|reads?|types?|swims?|cycles?|paints?|bakes?|makes?|produces?)'
_率 = '(?:the same|this|that|a constant|the same constant|a steady|the same steady)\\s+(?:(?:hourly|daily|weekly)\\s+)?(?:speed|rate|pace|price|cost|load)(?:\\s+per\\s+[a-z]+)?'
_條 = re.compile('(?i)^(?:if|assuming)\\s+(?:it|he|she|they|the\\s+[a-z]+(?:\\s+[a-z]+)?|[A-Z][a-z]+)\\s+' + _動 + '(?:\\s+(?:going|traveling|travelling|driving|working|riding|walking|running|moving))?\\s+at\\s+' + _率 + '\\s*,\\s*')
_頭 = re.compile('(?i)^(?:[a-z]+ing\\s+)?(?:at|with)\\s+' + _率 + '\\s*,\\s*')

def 換(s):
    if not s.rstrip().endswith('?'):
        return s
    for 式 in (_條, _頭):
        m = 式.match(s)
        if m and (not re.search('\\d', m.group(0))):
            rest = s[m.end():]
            return rest[:1].upper() + rest[1:]
    return s

def 正規(句):
    新 = 換(句)
    return [新] if 新 != 句 else None
