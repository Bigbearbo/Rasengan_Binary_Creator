# -*- coding: utf-8 -*-
import re
import 換成問的單位
import 文法部件
import 詞形
import 題文正規
_n = '\\d+(?:\\.\\d+)?(?: \\d+/\\d+|/\\d+)?'

def _是量(字: str) -> bool:
    return bool(換成問的單位.單和質(f'{字} of water')[0])

def _複(字: str) -> str:
    單 = 詞形.幹(字.lower()) or 字.lower()
    return 單 + ('es' if re.search('(?:s|sh|ch|x)$', 單) else 's')

def 半杯(題: str) -> str:
    題 = re.sub('\\b(?:an?|one|1) (?P<單>[a-z]+) and (?:a|one) half(?= of\\b)', lambda m: f"1.5 {_複(m['單'])}" if _是量(m['單']) else m[0], 題)
    題 = re.sub('\\b(?P<幾>\\d+) (?P<單>[a-z]+) and (?:a|one) half(?= of\\b)', lambda m: f"{m['幾']}.5 {_複(m['單'])}" if _是量(m['單']) else m[0], 題)
    題 = re.sub('\\b(?P<幾>\\d+/\\d+) of an? (?P<單>[a-z]+)(?= of\\b)', lambda m: f"{m['幾']} {m['單']}" if _是量(m['單']) else m[0], 題)
    return re.sub('\\b[Hh]alf (?:an?|of an?) (?P<單>[a-z]+)(?= of\\b)', lambda m: f"1/2 {m['單']}" if _是量(m['單']) else m[0], 題)

def 裝多少(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 1 < len(身) <= 4:
        return 題
    找 = [(i, m) for i, s in enumerate(身) if (m := (re.fullmatch(f'There (?:are|is) (?P<幾>{_n}) (?P<小>[a-z]+)(?: of (?P<裝>[a-z]+))? in (?:an?|one|1|each|every) (?P<器>[a-z]+)\\.', s) or re.fullmatch(f'(?:An?|One|1|Each|Every|The) (?P<器>[a-z]+) (?:holds?|has|contains?|is|equals?) (?P<幾>{_n}) (?P<小>[a-z]+)(?: of (?P<裝>[a-z]+))?\\.', s)))]
    if len(找) != 1:
        return 題
    i, m = 找[0]
    器, 小, 別 = (m['器'], m['小'], ' '.join([*身[:i], *身[i + 1:], 問]))
    if not _是量(小) or 詞形.幹(小) == 詞形.幹(器) or '容器' not in 文法部件.型別(器):
        return 題
    裝們 = {質 for 質 in re.findall(f'\\b{器}(?:e?s)? of ([a-z]+)', 別)} | ({m['裝']} if m['裝'] else set())
    if len(裝們) != 1 or not re.search(f'\\d {器}(?:e?s)?\\b', 別) or (not re.search(f'\\b{re.escape(詞形.幹(小) or 小)}(?:e?s)?\\b', 問)) or re.search(f'\\b(?:the|that|this) {器}\\b', 別):
        return 題
    叫 = 'glass' if 詞形.幹(器) == 'cup' and 'glass' not in 題 else 器
    別句 = [s if 叫 == 器 else re.sub('\\bcups\\b', 'glasses', re.sub('\\bcup\\b', 'glass', s)) for s in [*身[:i], *身[i + 1:], 問]]
    return ' '.join([f"Each {叫} holds {m['幾']} {小} of {[*裝們][0]}.", *別句])

def 量幾次(題: str) -> str:
    m = re.fullmatch(f"(?:An?|The|His|Her|[A-Z][a-z]+'s) (?P<器>(?:[a-z]+ )?[a-z]+) (?:only )?(?:holds?|measures|is) (?P<每>{_n}) (?P<單>[a-z]+)\\. (?P<誰>[A-Z][a-z]+) (?:needs|uses|wants|measures|has) (?P<總>{_n}) (?P<單二>[a-z]+) of (?P<質>[a-z]+)\\. How many times (?:must|does|should|will|can|did) (?:he|she|they|(?P=誰)) (?:need to |have to )?(?:fill|use) (?:the|his|her|that|it)(?: (?P=器))?\\?", 題)
    if not m or not _是量(m['單']) or 詞形.幹(m['單']) != 詞形.幹(m['單二']):
        return 題
    return f"{m['誰']} has {m['總']} {m['單二']} of {m['質']}. {m['誰']} puts {m['每']} {m['單']} of {m['質']} in each bag. How many bags does {m['誰']} fill?"

def 一天幾杯(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    文 = ' '.join(身)
    if not re.search(' (?:each|every|per|a|in a|in one|in 1) day\\?$', 問) or re.search('\\b(?:each|every|per|days?|week|hours?|times|twice)\\b', 文, re.I) or len({x.lower() for x in re.findall('\\b(?:morning|noon|afternoon|evening|night|breakfast|lunch|dinner)\\b', 文, re.I)}) < 2:
        return 題
    return f"{文} {re.sub(' (?:each|every|per|a|in a|in one|in 1) day[?]$', ' in all?', 問)}"

def 平分的量(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) != 1:
        return 題
    量 = f'(?P<總>{_n}) (?P<單>[a-z]+) of (?P<質>[a-z ]+?)'
    m = re.fullmatch(f'{量} (?:is|are|was|were) (?:shared|divided|split|poured) (?:equally|evenly) (?:by|among|between|into) (?P<份>\\d+) (?P<誰>[a-z]+)\\.', 身[0]) or re.fullmatch(f'[A-Z][a-z]+ (?:shares?|shared|divides?|divided|splits?|pours?|poured|puts?) {量} (?:equally|evenly) (?:among|between|into|in) (?P<份>\\d+) (?P<誰>[a-z]+)\\.', 身[0])
    if not m or not _是量(m['單']) or m['份'] in ('0', '1'):
        return 題
    誰 = 'person' if m['誰'] == 'people' else 詞形.幹(m['誰']) or m['誰']
    q = re.fullmatch(f'How many (?P<單>[a-z]+)(?: of (?P<質>[a-z ]+?))? (?:(?:does|did|will) each {誰} (?:get|have|hold|receive|contain)|(?:is|are|were) in each {誰})\\?', 問)
    if not q or 詞形.幹(q['單']) != 詞形.幹(m['單']) or (q['質'] and q['質'] != m['質']):
        return 題
    return f"Tom shares ${m['總']} equally between {m['份']} friends. How many dollars does each friend get?"

def 照食譜做幾次(題: str) -> str:
    m = re.fullmatch(f'(?:An?|The|Her|His) (?:[a-z]+ )?recipe (?:calls for|needs|uses|requires|takes) (?P<每>{_n}) (?P<單>[a-z]+) of (?P<質>[a-z ]+)\\. (?P<誰>[A-Z][a-z]+) (?:makes|made|is making|will make|wants to make) (?:the|this|that|her|his) recipe (?P<幾>\\d+) times\\. How (?:many (?P<單二>[a-z]+)|much) (?:of )?(?P<質二>[a-z ]+?) (?:does|did|will) (?:he|she|(?P=誰)) (?:need|use)(?: in all| altogether| in total)?\\?', 題)
    if not m or (m['單二'] and 詞形.幹(m['單二']) != 詞形.幹(m['單'])) or m['質二'] != m['質'] or (not _是量(m['單'])):
        return 題
    return f"Each cake needs {m['每']} {m['單']} of {m['質']}. How many {_複(m['單'])} of {m['質']} do {m['幾']} cakes need?"

def 混成幾杯(題: str) -> str:
    m = re.fullmatch('(?P<誰>[A-Z][a-z]+) (?:makes|made|mixes|mixed) (?:an? |some )?(?P<成>[a-z]+(?: [a-z]+)?) (?:with|from|using|by mixing|by combining) (?P<料>[^.?]+)\\. How many (?P<單>[a-z]+) of (?P<問>[a-z ]+?) (?:does|did) (?P<他>he|she|(?P=誰)) (?:make|have|get)(?: in all| altogether| in total)?\\?', 題)
    if not m or m['成'].split()[-1] != m['問'].split()[-1] or (not _是量(m['單'])):
        return 題
    from 混合的說法 import 是混好的
    份們 = re.split(',? and |, ', m['料'])
    讀 = [re.fullmatch(f'{_n} (?P<單>[a-z]+) of (?P<質>[a-z ]+)', x) for x in 份們]
    喝 = 是混好的(m['成'].split()[-1], 題) or '飲料' in 文法部件.型別(m['成'].split()[-1])
    if len(份們) < 2 or not all(讀) or {詞形.幹(x['單']) for x in 讀} != {詞形.幹(m['單'])} or (not 喝):
        return 題
    return f"{m['誰']} uses {m['料']}. How many {m['單']} does {m['誰']} use in all?"

def 各幾杯(題: str) -> str:
    m = re.search('\\b(?P<幾>\\d+|one|an?) (?P<單>[a-z]+) of each\\b(?=[.,?])', 題)
    if not m:
        return 題
    單 = 詞形.幹(m['單']) or m['單']
    樣們 = list(dict.fromkeys(re.findall(f'\\b(?:an?|one|1|each|per) {re.escape(單)} of ([a-z]+)', 題[:m.start()], re.I)))
    if len(樣們) < 2:
        return 題
    幾 = '1' if m['幾'] in ('one', 'a', 'an') else m['幾']
    列 = [f"{幾} {m['單']} of {x}" for x in 樣們]
    return f"{題[:m.start()]}{', '.join(列[:-1])} and {列[-1]}{題[m.end():]}"
