# -*- coding: utf-8 -*-
from __future__ import annotations
import re
開 = False
TABLE = [('倍同', '\\b(twice|thrice|double|triple|\\w+ times)\\s+as\\b', '\\bas\\b', 'as …'), ('半同', '\\bhalf as\\b', '\\bas\\b', 'as …'), ('多少比', '\\b(\\d[\\d.,/]*|one|two|three|four|five|six|seven|eight|nine|ten|\\w+)\\s+(more|fewer|less)\\b', '\\bthan\\b', 'than …'), ('每換', '\\bfor (every|each)\\b', '\\b(\\d[\\d.,/]*|one|two|three|four|five|six|seven|eight|nine|ten|a|an)\\s+[a-z]+', 'M Y'), ('從到', '\\bfrom\\b', '\\bto\\b', 'to …'), ('之間', '\\bbetween\\b', '\\band\\b', 'and …'), ('若問', '^\\s*if\\b', '\\bhow (many|much)\\b', 'how many／much'), ('同', '\\bthe same\\b', '\\bas\\b', 'as …'), ('每', '\\bper\\b', '\\bper\\s+(a\\s+|an\\s+)?[a-z]+', '名詞')]

def 標記(text):
    out = {'合': [], '開': []}
    for nm, o, c, desc in TABLE:
        m = re.search(o, text, re.I)
        if not m:
            continue
        if nm == '每':
            m2 = re.search(c, text, re.I)
            if m2:
                out['合'].append((nm, m2.group(0)))
            else:
                out['開'].append((nm, m.group(0), desc))
            continue
        m2 = re.search(c, text[m.end():], re.I)
        if m2:
            out['合'].append((nm, text[m.end():m.end() + m2.start()].strip()))
        else:
            out['開'].append((nm, m.group(0), desc))
    names = [n for n, _ in out['合']]
    if '半同' in names:
        out['合'] = [x for x in out['合'] if x[0] != '倍同' or not re.search('\\bhalf as\\b', text, re.I)]
    return out

def 掛上(K):
    orig = K.特徵

    def 特徵(text, ctx=None):
        f = orig(text, ctx)
        if 開:
            m = sorted({n for n, _ in 標記(text)['合']})
            if m:
                tag = '|型:' + '+'.join(m)
                f['鍵'] = {lv: v + tag for lv, v in f['鍵'].items()}
                f['句型'] = m
        return f
    K.特徵 = 特徵
    return orig
