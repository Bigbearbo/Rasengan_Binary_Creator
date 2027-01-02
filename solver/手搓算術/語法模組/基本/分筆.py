# -*- coding: utf-8 -*-
import re
import 數詞
_時地 = {'on', 'in', 'at', 'last', 'this', 'next', 'yesterday', 'today', 'during', 'before', 'after'}
_一類 = {**{w: '時地' for w in _時地}, 'to': '到', 'for': 'for', 'from': '從', 'than': '比', 'as': '比', 'by': 'by'}
_起頭 = re.compile('(?i)(?:all but |only |about |another |the other )?(?:\\$?\\d[\\d,./]*%?|(?:物品|容器|動物)[A-Z]\\b|(?:a|an|another|some|half|x|the rest|the others?)\\b)')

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

def _動型(字: str) -> str:
    import 文法部件
    return 文法部件.動型(文法部件._原(字))[0]

def _各一個(段) -> list:
    import 詞形
    import 數
    import 補省略
    s = str(段)
    m = next((m for 幾字 in ('[a-z]+', '[a-z]+ [a-z]+') if (m := re.match('(?P<幾>[A-Za-z]+|\\d+) (?P<誰>' + 幾字 + ') (?P<動>[a-z]+) (?P<前>(?:[a-z ]+ )?)(?P<列>\\d[\\d.]* (?P<位>[a-z]+(?: per [a-z]+)?)(?:, \\d[\\d.]* (?P=位))*,? and \\d[\\d.]* (?P=位))\\.$', s)) and _單(m['誰']) != m['誰']), None)
    if not m or m['前'].endswith('of ') or m['位'].split()[0] in m['誰'].split():
        return []
    if _動型(m['動']) == '有' and ' per ' not in m['位']:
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

def 冒號清單(段) -> list:
    from 詞網帳 import wn
    段 = 段 if hasattr(段, '塊') else 補省略段([(段, 0)])
    s = str(段)
    m = re.search('(?P<全>\\d+) (?:[a-z]+ )?(?P<物>[a-z]+): (?P<列>(?:\\d+|the rest) [a-z]+(?:,? and |, ))(?P<列二>(?:(?:\\d+|the rest) [a-z]+(?:,? and |, ))*(?:\\d+|the rest) [a-z]+)[.!]$', s)
    if m is None:
        return []
    起, 件 = (m.start('列'), [補省略段(_切片(段, 0, m.end('物')) + [('.', None)])])
    們 = list(re.finditer('(?P<幾>\\d+|the rest) (?P<樣>[a-z]+)', m['列'] + m['列二']))
    整 = any((k['幾'] == 'the rest' for k in 們)) or sum((int(k['幾']) for k in 們)) == int(m['全'])
    for k in 們:
        if not wn.synsets(k['樣'], 'a') and (not (整 and k['樣'] != m['物'] and (_單(k['樣']) != k['樣']))) and (not (整 and k['樣'] != m['物'] and wn.synsets(k['樣'], 'n') and (not wn.synsets(k['樣'], 'v')))):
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
    from 基本.剖 import 剖
    一件 = len(動們) == 1 and 動們[0].dep_ == 'ROOT' and any((c.dep_ == 'nsubj' for c in 動們[0].children))
    給 = [c for c in 剖(str(先[0])) if 一件 and c.dep_ == 'dative' and (c.pos_ != 'ADP')]
    if 給:
        頭 = 動們[0].idx + len(動們[0].text) + 1
        樣 = next((c for c in 給[0].head.children if c.dep_ == 'dobj' and c.i > 給[0].i), None)
        if m['介'] or 給[0].idx != 頭 or 樣 is None or (str(段)[:頭] != str(先[0])[:頭]):
            return []
        物 = [] if re.match(' [a-z]', m['餘']) or '$' in m['數'] else [(' ', None), *_切片(段, 樣.idx, 樣.idx + len(樣.text))]
        return [*先, 補省略段(_切片(段, 0, 頭) + _切片(段, m.start('名'), m.end('名') + 1) + _切片(段, m.start('數'), m.end('餘')) + 物 + [('.', None)])]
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
_價 = '(?:\\$\\d[\\d,.]*\\d|\\$\\d|\\d[\\d,.]* (?:dollars?|cents?))'
_一項 = f'[^,]*? (?:for|at) {_價}(?: each| apiece| per [a-z]+)?'
_幾項 = re.compile(f'(?P<列>{_一項}(?:, {_一項})*),? and (?P<末>{_一項})\\.$')

def _各有價錢(段) -> list:
    import 骨架
    s = str(段)
    if not re.search(f'(?:for|at) {_價}.* and .*(?:for|at) {_價}', s) or not (m := _幾項.search(s)):
        return []
    項們 = [(m.start('列') + x.start(), m.start('列') + x.end()) for x in re.finditer(f'(?:(?<=, )|^){_一項}(?=, |$)', m['列'])] + [m.span('末')]
    文 = 骨架._剖(s[:項們[0][1]] + '.')
    動 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    if 動 is None or 動.pos_ != 'VERB' or any((t.pos_ in ('VERB', 'AUX') and t != 動 and (t.dep_ != 'amod') for t in 文)) or (not any((c.dep_ == 'nsubj' for c in 動.children))):
        return []
    基 = 動.idx + len(動.text) + 1
    頭 = _切片(段, 0, 基)
    出 = [補省略段(頭 + _切片(段, max(a, 基), b) + [('.', None)]) for a, b in 項們]
    for x in 出[1:]:
        f = 骨架._剖(str(x))
        if [t.text for t in f if t.pos_ in ('VERB', 'AUX') and t.dep_ != 'amod'] != [動.text] or f[動.i].dep_ != 'ROOT':
            return []
    return 出

def _然後(段) -> list:
    import 數
    import 骨架
    s = str(段)
    m = re.search('(?P<接>,? and |, )(?P<然>then )(?P<後>(?:for )?[^,;]*)\\.$', s)
    if m is None or '?' in s or (not re.match('\\$?\\d', (尾 := re.sub('^for ', '', m['後']))) and (not any((n.起 == 0 and str(n) != 'x' for n in 數.吃數(尾))))):
        return []
    文 = 骨架._剖(s[:m.start()] + '.')
    動們 = [t for t in 文 if t.pos_ in ('VERB', 'AUX') and t.dep_ not in ('aux', 'auxpass')]
    if len(動們) != 1 or 動們[0].dep_ != 'ROOT' or 動們[0].lemma_ == 'be' or (not any((c.dep_ == 'nsubj' for c in 動們[0].children))):
        return []
    動 = 動們[0]
    起 = min([動.idx, *(c.idx for c in 動.children if c.dep_ in ('aux', 'neg'))])
    後 = 補省略段(_切片(段, 0, 起) + _切片(段, m.start('然'), m.end('然')) + _切片(段, 起, 動.idx + len(動.text) + 1) + _切片(段, m.start('後'), m.end('後')) + [('.', None)])
    f = 骨架._剖(str(後))
    if [t.text for t in f if t.pos_ == 'VERB'] != [動.text]:
        return []
    return [補省略段(_切片(段, 0, m.start()) + [('.', None)]), 後]
多長的字 = re.compile(f"(?P<量>(?:\\d[\\d,./]*|\\b(?:{'|'.join(數詞.一到(100))}))[ -](?P<位>[a-z]+)[ -](?P<形>[a-z]+))\\b")

def _有多長(s: str) -> list:
    import 尺寸句
    return [m for m in 多長的字.finditer(s) if m['形'] in 尺寸句._詞['形'] and 尺寸句._單位(m['位'])]

def _東西多長(段) -> list:
    import 骨架
    段 = 段 if hasattr(段, '塊') else 補省略段([(段, 0)])
    s = str(段)
    們 = _有多長(s)
    if len(們) != 1 or s.rstrip().endswith('?') or re.search('\\d[\\d,./]*[ -][a-z]+ by \\d', s):
        return []
    m = 們[0]
    起, 迄 = (m.start(), m.end())
    原來 = re.search(' (?P<字>originally|initially) $', s[:起])
    起 = 原來.start('字') if 原來 else 起
    前空, 後空 = (s[:起].endswith(' '), s[迄:].startswith(' '))
    外 = s[:起 - 1] + s[迄:] if 前空 else s[迄 + 1:]
    文 = 骨架._剖(外)
    是名 = lambda t: t.pos_ == 'NOUN' or (t.pos_ == 'PROPN' and t.text.islower())
    斷 = 起 - 1 if 前空 else 0
    後, 前 = (next((t for t in 文 if t.idx >= 斷), None), next((t for t in reversed(文) if t.idx < 斷), None))
    if 後空 and 後 is not None and (後.pos_ in ('NOUN', 'ADJ', 'PROPN')) and (前 is None or 前.pos_ in ('DET', 'NUM', 'PRON', 'ADJ')):
        物 = next((t for t in 文[後.i:] if 是名(t) and (not (t.i + 1 < len(文) and 是名(文[t.i + 1]) and (t.dep_ == 'compound')))), None)
    elif 前 is not None and 是名(前) and (前.dep_ != 'compound'):
        物 = 前
    else:
        物 = None
    if 物 is None:
        return []
    位 = 物.idx if 物.idx < 斷 else 物.idx + len(s) - len(外)
    return [補省略段(_切片(段, 0, 起 - 1 if 前空 else 0) + _切片(段, 迄 if 前空 else 迄 + 1, len(s))), 補省略段([('The ', None), *_切片(段, 位, 位 + len(物.text)), (' ', None), ('are' if 物.tag_ == 'NNS' else 'is', m.start('形')), (' ', None), *(_切片(段, 起, m.start()) if 原來 else []), *_切片(段, m.start(), m.start() + len(m['量']) - len(m['位']) - len(m['形']) - 2), (' ', None), *_切片(段, m.start('位'), m.end('位')), (' ', None), *_切片(段, m.start('形'), m.end('形')), ('.', None)])]
兩句同動詞 = re.compile('\\b(?P<動>[a-z]+) (?P<一>(?:[^,;.!?]|\\.(?=\\d))*?)(?P<接>,? and |,? but |,? while |; )(?P<主>[^,;.!?]+?) (?P=動) (?=\\$?\\d|(?:a|an|one|half) )')

def _同一個動詞(段) -> list:
    import 骨架
    段 = 段 if hasattr(段, '塊') else 補省略段([(段, 0)])
    s = str(段)
    m = 兩句同動詞.search(s)
    if m is None or s.rstrip().endswith('?') or re.search('\\b(?:that|which|who|whose|where|if|when)\\b', s):
        return []
    from 基本.剖 import 剖, 換字剖

    def 自己做(文, 位):
        return any((t.idx == 位 and t.pos_ == 'VERB' and any((c.dep_ in ('nsubj', 'nsubjpass') and c.i < t.i for c in t.children)) for t in 文))

    def 單獨(段, 位):
        文 = 剖(str(段))
        return 自己做(文, 位) or ((文二 := 換字剖(str(段), 文, 連不明=True)) is not None and 自己做(文二, 位))
    二 = s.index(' ' + m['動'] + ' ', m.end('接')) + 1
    全 = 骨架._剖(s)
    一動, 二動 = (next((t for t in 全 if t.idx == p), None) for p in (m.start('動'), 二))
    if 自己做(全, m.start('動')) and 自己做(全, 二) and (一動.dep_ == 'ROOT') and (二動.dep_ in ('conj', 'advcl', 'ccomp')) and (not any((c.dep_ == 'compound' for v in (一動, 二動) for c in v.children))):
        return []
    前, 後 = (_切片(段, 0, m.start('接')) + [('.', None)], _切片(段, m.start('主'), len(s)))
    後 = [(後[0][0][0].upper() + 後[0][0][1:], 後[0][1]), *後[1:]]
    段們 = [補省略段(前), 補省略段(後)]
    return 段們 if 單獨(段們[0], m.start('動')) and 單獨(段們[1], 二 - m.start('主')) else []
代替的字 = re.compile('(?i)\\b(?:instead of|rather than) (?=(?P<物>[^,.!?;]+))')

def _一種東西(字: str) -> bool:
    import 骨架
    from 基本.共用 import 是人, 是時間
    文 = 骨架._剖(字)
    return all((t.pos_ in ('ADJ', 'NOUN') for t in 文)) and 文[-1].tag_ == 'NNS' and (not 是時間(文[-1])) and (not 是人(文[-1]))

def _代替(段) -> list:
    import 文法部件
    import 骨架
    段 = 段 if hasattr(段, '塊') else 補省略段([(段, 0)])
    s = str(段)
    if not (m := 代替的字.search(s)) or not (_數開頭(m['物']) or _一種東西(m['物'])) or s.rstrip().endswith('?'):
        return []
    外 = re.sub('^, ', '', s[m.end('物'):]) if not m.start() else s[:m.start()].rstrip(' ,') + s[m.end('物'):]
    文 = 骨架._剖(外)
    動 = next((t for t in 文 if t.dep_ == 'ROOT' and t.pos_ == 'VERB'), None)
    if 動 is None or (動.tag_ not in ('VBD', 'VBZ', 'VBP') and (not (動.tag_ == 'VBN' and any((c.dep_ == 'aux' and c.text.lower() == 'had' for c in 動.children))))) or any((c.dep_ in ('neg', 'auxpass', 'conj') or (c.dep_ == 'aux' and c.text.lower() != 'had') for c in 動.children)) or any((t.pos_ == 'VERB' and t != 動 for t in 骨架._剖(m['物']))):
        return []
    主 = next((c for c in 動.children if c.dep_ == 'nsubj'), None)
    物 = next((c for c in 動.children if c.dep_ == 'dobj' and _數開頭(外[min((k.idx for k in c.subtree)):])), None)
    if 主 is None or 物 is None:
        return []
    起, 迄 = (min((k.idx for k in 主.subtree)), max((k.idx + len(k.text) for k in 主.subtree)))
    移 = s.index(外[起:迄], m.end('物')) - 起 if not m.start() else 0
    助 = 'does' if 動.tag_ == 'VBZ' else 'do' if 動.tag_ == 'VBP' else 'did'
    原句 = lambda a, b: _切片(段, a + 移, b + 移)
    頭 = _切片(段, m.end('物') + len(re.match(',? ?', s[m.end('物'):])[0]), len(s)) if not m.start() else _切片(段, 0, len(s[:m.start()].rstrip(' ,'))) + _切片(段, m.end('物'), len(s))
    return [補省略段([(頭[0][0][0].upper() + 頭[0][0][1:], 頭[0][1]), *頭[1:]]), 補省略段([*原句(起, 迄), (f' {助} not ', None), (文法部件._原(動.text), 動.idx + 移), (' ', None), *_切片(段, m.start('物'), m.end('物')), ('.', None)])]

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
    if (們 := (_各有價錢(段) or _然後(段))):
        return 們
    if (們 := _省動詞(段)):
        return 們
    if (們 := _同一個動詞(段)):
        return 們
    if (們 := _代替(段)):
        return 們
    if (們 := _東西多長(段)):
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
