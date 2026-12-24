# -*- coding: utf-8 -*-
import re
_時地 = {'on', 'in', 'at', 'last', 'this', 'next', 'yesterday', 'today', 'during', 'before', 'after'}
_一類 = {**{w: '時地' for w in _時地}, 'to': '到', 'for': 'for', 'from': '從', 'than': '比', 'as': '比', 'by': 'by'}
_起頭 = re.compile('(?i)(?:all but |only |about |another |the other )?(?:\\$?\\d[\\d,./]*%?|(?:a|an|another|some|half|x|the rest|the others?)\\b)')

def _哪類(字們: list):
    for i, w in enumerate(字們[1:], 1):
        w = w.lower()
        if w in ('who', 'that', 'which', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'if'):
            return None
        if w in _一類 and (not (w == 'as' and i + 1 < len(字們) and (字們[i + 1].lower() in ('many', 'much')))) and (i + 1 < len(字們) + (w in ('yesterday', 'today'))):
            return _一類[w]
    return None

def _數開頭(s: str) -> bool:
    import 數
    return bool(_起頭.match(s)) or any((n.起 == 0 for n in 數.吃數(s)))

def _切片(段, 起: int, 迄: int) -> list:
    出, i = ([], 0)
    for t, p in 段.塊:
        a, b = (max(起 - i, 0), min(迄 - i, len(t)))
        if a < b:
            出.append((t[a:b], None if p is None else p + a))
        i += len(t)
    return 出

def _單(字: str) -> str:
    import 詞形
    前, _, 尾 = 字.rpartition(' ')
    return f'{前} {詞形.幹(尾) or 尾}'.strip()

def _三單(動: str) -> str:
    import 詞形
    表 = 詞形.動詞變化(動) or {}
    return 表['三'] if 表.get('三') and 表.get('過') != 動 and (詞形.動詞原形(動) == 動) else 動

def _各一個(段) -> list:
    import 詞形
    import 數
    import 補省略
    s = str(段)
    m = next((m for 幾字 in ('[a-z]+', '[a-z]+ [a-z]+') if (m := re.match('(?P<幾>[A-Za-z]+|\\d+) (?P<誰>' + 幾字 + ') (?P<動>[a-z]+) (?P<前>(?:[a-z ]+ )?)(?P<列>\\d[\\d.]* (?P<位>[a-z]+(?: per [a-z]+)?)(?:, \\d[\\d.]* (?P=位))*,? and \\d[\\d.]* (?P=位))\\.$', s)) and _單(m['誰']) != m['誰']), None)
    if not m or m['前'].endswith('of ') or m['位'].split()[0] in m['誰'].split():
        return []
    值們 = [(x[0], x.start() + m.start('列')) for x in re.finditer('\\d[\\d.]* ' + re.escape(m['位']), m['列'])]
    if 數.取值(m['幾']) != len(值們) or not 1 < len(值們) < 11:
        return []
    from 常識 import 問值
    出 = []
    for k, (值, 起) in enumerate(值們, 1):
        名 = _切片(段, m.start('誰'), m.end('誰'))
        出.append(補省略.段([(f'The {問值.第幾的字(k)} ', None), (_單(m['誰']), 名[0][1]), (' ', None), (_三單(m['動']), 段.原位(m.start('動'))), (' ', None), *_切片(段, m.start('前'), m.end('前')), *_切片(段, 起, 起 + len(值)), ('.', None)]))
    return 出

def _冒號清單(段) -> list:
    from 詞網帳 import wn
    段 = 段 if hasattr(段, '塊') else 補省略段([(段, 0)])
    s = str(段)
    m = re.search('\\d+ (?:[a-z]+ )?(?P<物>[a-z]+): (?P<列>(?:\\d+|the rest) [a-z]+(?:,? and |, )(?:(?:\\d+|the rest) [a-z]+(?:,? and |, ))*(?:\\d+|the rest) [a-z]+)[.!]$', s)
    if m is None:
        return []
    起, 件 = (m.start('列'), [補省略段(_切片(段, 0, m.end('物')) + [('.', None)])])
    for k in re.finditer('(?P<幾>\\d+|the rest) (?P<樣>[a-z]+)', m['列']):
        if not wn.synsets(k['樣'], 'a'):
            return []
        件.append(補省略段(_切片(段, 起 + k.start('幾'), 起 + k.end('幾')) + [(' of the ', None), *_切片(段, m.start('物'), m.end('物')), (' are ', None)] + _切片(段, 起 + k.start('樣'), 起 + k.end('樣')) + [('.', None)]))
    return 件

def _省動詞(段) -> list:
    import 句子成分
    import 骨架
    from 基本.共用 import 是時間
    s = str(段)
    m = re.search('(?P<接>, and |, but |; |, | and )(?P<名>[A-Z][a-z]+) (?P<介>(?:for|at|in|on) )?(?P<數>(?:only )?\\$?\\d(?:[\\d,./]*\\d)?%?)(?P<餘>[^,;]*)[.!]$', s)
    if m is None or not 句子成分.是人名(m['名'], s):
        return []
    頭段 = 補省略段(_切片(段, 0, m.start()) + [('.', None)])
    先 = _省動詞(頭段) or [頭段]
    前 = 骨架._剖(str(先[0]))
    動們 = [t for t in 前 if t.pos_ in ('VERB', 'AUX') and t.dep_ not in ('aux', 'auxpass')]
    if len(動們) != 1 or 動們[0].dep_ != 'ROOT' or 動們[0].lemma_ == 'be' or (not any((c.dep_ == 'nsubj' and c.pos_ == 'PROPN' for c in 動們[0].children))) or any((c.dep_ == 'dative' or c.text.lower() == 'to' for c in 動們[0].subtree)):
        return []
    餘 = 骨架._剖(m['名'] + ' got ' + s[m.start('數'):])
    if any((t.pos_ in ('VERB', 'AUX') and t.i > 1 for t in 餘)):
        return []
    動 = 動們[0]
    物 = next((c for c in 動.children if c.dep_ == 'dobj' and any((k.dep_ == 'nummod' for k in c.children))), None)
    if m['介'] is None and 物 is None:
        return []
    補 = [(' ', None), *_切片(段, 物.idx, 物.idx + len(物.text))] if m['介'] is None and '$' not in m['數'] and ('%' not in m['數']) and (not re.match(' (?!on\\b|in\\b|at\\b|for\\b|per\\b|more\\b)[a-z]', m['餘'])) else []
    源 = 先[-1]
    尾 = re.search(' (?:a|an|per|each|every) (?P<時>[a-z]+)(?=\\.$)', str(源))
    每 = _切片(源, 尾.start(), 尾.end()) if 尾 and any((t.text == 尾['時'] and 是時間(t) for t in 骨架._剖(str(源)))) and (not re.search('\\b(?:a|an|per|each|every)\\b', m['餘'])) else []
    return [*先, 補省略段(_切片(段, m.start('名'), m.end('名') + 1) + _切片(段, 動.idx, 動.idx + len(動.text)) + [(' ', None)] + (_切片(段, m.start('介'), m.end('介')) if m['介'] else []) + _切片(段, m.start('數'), m.end('數')) + 補 + _切片(段, m.start('餘'), m.end('餘')) + 每 + [('.', None)])]

def 補省略段(塊):
    import 補省略
    return 補省略.段([x for x in 塊 if x[0]])

def 分筆(段) -> list:
    import 骨架
    import 補省略
    s = str(段)
    if (們 := _各一個(段)):
        return 們
    if s.rstrip().endswith('?') and (接 := re.search(',? and (?=how (?:many|much) )', s)) and re.match('[Hh]ow (?:many|much) ', s):
        後 = _切片(段, 接.end(), len(s))
        return [補省略.段(_切片(段, 0, 接.start()) + [('?', None)]), 補省略.段([(後[0][0][0].upper() + 後[0][0][1:], 後[0][1]), *後[1:]])]
    if (們 := _省動詞(段)):
        return 們
    if s.rstrip().endswith('?') or not re.search(' and ', s):
        return [段]
    文 = 骨架._剖(s)
    動 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    尾 = len(s.rstrip(' .!'))
    if 動 is not None and 動.pos_ in ('VERB', 'AUX') and (每帶 := re.fullmatch('(?P<一>.*? with [^,]*? each)(?P<接>,? and |, )(?P<二>.*? with [^,]*? each)', s[文[動.i].idx + len(動.text) + 1:尾])):
        基 = 文[動.i].idx + len(動.text) + 1
        return [補省略.段(_切片(段, 0, 基) + _切片(段, 基 + 每帶.start(k), 基 + 每帶.end(k)) + [('.', None)]) for k in ('一', '二')]
    if 動 is None or 動.pos_ not in ('VERB', 'AUX') or any((t.pos_ in ('VERB', 'AUX') and t.i > 動.i and (t.dep_ in ('conj', 'advcl', 'relcl', 'xcomp', 'ccomp')) for t in 文)):
        return [段]
    尾 = len(s.rstrip(' .!'))
    起 = next((t.idx for t in 文[動.i + 1:] if _數開頭(s[t.idx:尾])), None)
    if 起 is None or any((t.pos_ == 'ADP' and t.idx < 起 and (t.i > 動.i) and (t.dep_ != 'prt') for t in 文)):
        return [段]
    切 = [m.span() for m in re.finditer(',? and |, ', s[起:尾])]
    界 = [(a + 起, b + 起) for a, b in 切 if not re.match('and |then ', s[b + 起:尾])]
    筆 = list(zip([起, *(b for _, b in 界)], [*(a for a, _ in 界), 尾]))
    併, 前頭 = ([], None)
    for a, b in 筆:
        前頭 = a if 前頭 is None else 前頭
        if _哪類(s[a:b].split()) is not None:
            併.append((前頭, b))
            前頭 = None
    if 前頭 is None and 2 <= len(併) < len(筆) and all((_數開頭(s[a:b]) for a, b in 筆)) and (len({_哪類(s[a:b].split()) for a, b in 併}) == 1):
        筆 = 併
    if len(筆) < 2 or not all((_數開頭(s[a:b]) for a, b in 筆)):
        return [段]
    類 = {_哪類(s[a:b].split()) for a, b in 筆}
    if len(類) != 1 or None in 類:
        return [段]
    return [補省略.段(_切片(段, 0, 起) + _切片(段, a, b) + [('.', None)]) for a, b in 筆]
