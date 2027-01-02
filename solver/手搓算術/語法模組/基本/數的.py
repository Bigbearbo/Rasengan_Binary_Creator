# -*- coding: utf-8 -*-
import re
from fractions import Fraction
import 數詞
import 螺旋語 as 語
from 基本.共用 import 那段多久, 叫幾號, 主型, 是詞, 是次數, 實, 開頭那群, 號, 先行, 是份, 每一組的, 表, 成組物, 說別的, 又的字
from 常識 import 問值
from 基本.查 import 字的用處
_幾倍 = '(?i) (?:times )?as (?:many|much)\\b| times\\b| the (?:number|amount) of\\b'

def _跟(文, 起, 迄, 有) -> tuple:
    中 = [t for t in 文 if 起 <= t.idx < 迄]
    if not 中:
        return ('', '省略')
    if any((t.text == '$' for t in 中)) and (物 := 說別的(next((t for t in 中 if t.text == '$')))) is not None and (號(物) in 有):
        return (號(物), '修')
    if any((t.text == '$' for t in 中)):
        return (號(next((t for t in 中 if t.text == '$'))), '幾個')
    for t in 中:
        if any((c.text.lower() == 'of' and c.i > t.i for c in t.children)) and (受 := 先行(t)) != t:
            return (號(受), '其中')
        if t.head.text == 'of' and t.head.i > t.i:
            continue
    for t in 中:
        if t.pos_ == 'NUM' and t.dep_ == 'nsubj' and (先行(t) != t):
            return (號(先行(t)), '其中')
        頭 = t
        while (頭.i in {x.i for x in 中} or 頭.text.lower() in ('more', 'fewer', 'less', 'additional', 'extra')) and 頭.head != 頭 and (頭.dep_ in ('nummod', 'quantmod', 'amod', 'advmod', 'npadvmod', 'det', 'compound', 'predet')):
            頭 = 頭.head
        if 號(頭) in 有:
            return (號(頭), '幾個')
    if (滿 := next((t.head.head if t.head.text == '%' else t.head for t in 中 if (t.head if t.head.text == '%' else t).dep_ in ('npadvmod', 'advmod', 'nummod') and (t.head.head if t.head.text == '%' else t.head).dep_ == 'acomp'), None)) is not None and 滿.pos_ == 'ADJ' and (滿.tag_ == 'JJ') and (not any((c.text.lower() in ('more', 'less', 'than', 'as') for c in 滿.children))):
        return (號(滿), '幾成')
    末 = 中[-1].i + 1
    if 末 < len(文) and 文[末].text.lower() == 'of':
        後 = next((t for t in 文[末 + 1:] if 號(t) in 有 or (t.pos_ == 'PRON' and t.dep_ != 'poss')), None)
        return (號(後), '其中') if 後 is not None else ('', '省略')
    if (分 := next((t for t in 中 if t.text == '%' and (t.dep_ == 'npadvmod' and t.head.text.lower() == 'off' or (t.dep_ in ('npadvmod', 'dobj') and t.i + 1 < len(文) and (文[t.i + 1].text.lower() == 'off')))), None)) is not None:
        return (號(分), '省略')
    return ('', '省略')

def _接錯的(句: str, 文, n, 跟: str, 怎: str) -> tuple:
    物 = next((t for t in 文 if 號(t) == 跟), None) if 跟 and 怎 == '幾個' and (n.種類 != '分數詞') else None
    if 物 is not None and n.種類 == '序數' and (物.idx == n.迄 + 1) and 物.text[:1].isupper() and (主型(物) == '地方'):
        return (跟, '編號')
    if 物 is None or n.值 < 2 or 物.tag_ not in ('NN', 'NNP'):
        return (跟, 怎)
    if 物.idx < n.起:
        return ('', '省略') if ',' in 句[物.idx:n.起] else (跟, 怎)
    中 = [t for t in 文 if n.迄 <= t.idx < 物.idx and (not t.is_punct)]
    if 中 and 主型(中[0]) in ('度量', '時間', '錢') and 中[0].text.isalpha() and (主型(物) not in ('度量', '時間', '錢')):
        return (跟, '修')
    if 物.tag_ == 'NNP' and 主型(物) == '地方' and 中 and all((t.text[:1].isupper() for t in [*中, 物])):
        return (跟, '編號')
    return (跟, 怎)

def _字母編號(文, 有) -> list:
    return [語.行('數', t.text, t.text, t.idx, 號(t.head), '編號', '認數') for t in 文 if len(t.text) == 1 and t.pos_ == 'SYM' and t.text.isupper() and (t.dep_ == 'appos') and (號(t.head) in 有)]
_比 = re.compile('\\d+(?:\\.\\d+)?(?::\\d+(?:\\.\\d+)?)+')

def _成比(句, 文, 有) -> tuple:
    if not re.search('(?i)\\bratio\\b', 句) or len((比們 := list(_比.finditer(句)))) != 1:
        return ([], [])
    比, 名 = (比們[0], lambda 起, 迄: [t for t in 文 if 起 <= t.idx < 迄 and 號(t) in 有 and (t.text.lower() not in ('ratio', 'number', 'amount'))])
    值 = [(m[0], 比.start() + m.start()) for m in re.finditer('\\d+(?:\\.\\d+)?', 比[0])]
    們 = []
    if (說 := re.search('(?i)\\bratio of (?=[a-z])(.+?)(?= (?:is|are|was|were|equals?)\\b|,|$)', 句)) and ' to ' in 說[1]:
        起 = 說.start(1)
        for 段 in re.split('( to )', 說[1]):
            if 段 != ' to ' and (有名 := 名(起, 起 + len(re.split(' (?:in|on|at) ', 段)[0]))):
                們.append(有名[-1])
            起 += len(段)
    if len(們) != len(值):
        串 = [[t, *t.conjuncts] for t in 名(0, len(句)) if t.dep_ != 'conj' and t.conjuncts]
        串 = [sorted((x for x in 組 if 號(x) in 有), key=lambda x: x.i) for 組 in 串]
        串 = [組 for 組 in 串 if len(組) == len(值) and (not any((c.dep_ == 'nummod' for x in 組 for c in x.children)))]
        們 = min(串, key=lambda 組: (組[0].idx > 比.start(), abs(組[-1].idx - 比.start())), default=[])
    if not 們:
        import 數
        群 = [t for t in 名(0, 比.start()) if any((c.dep_ == 'nummod' and 數.取值(c.text) == len(值) for c in t.children))]
        們 = 群 * len(值) if len(群) == 1 else []
    if len(們) != len(值):
        們 = [t for t in 文 if t.text.lower() == 'ratio' and 號(t) in 有][-1:] * len(值) if not 說 or ' to ' not in 說[1] else []
    if len(們) != len(值):
        return ([], [])
    return ([語.行('數', v, v, 位, 號(t), '比', '認數') for (v, 位), t in zip(值, 們)], [比.span()])

def _幾種一起數(文, 跟: str) -> list:
    種 = lambda t: t.tag_ == 'NNS' and 主型(t) not in ('錢', '時間', '度量')
    物 = next((t for t in 文 if 號(t) == 跟), None)
    if 物 is None or not 種(物):
        return []
    們, i = ([], 物.i + 1)
    while i + 1 < len(文):
        逗, 和 = (文[i].text == ',', False)
        if 逗 and 物.dep_ == 'conj':
            return []
        i += 逗
        if 文[i].text.lower() == 'and':
            和, i = (True, i + 1)
        if 和 and i + 1 < len(文) and (文[i].tag_ in ('JJ', 'NN')) and (文[i].head == 文[i + 1]) and (文[i + 1].lemma_ == 物.lemma_) and 物.i and (文[物.i - 1].head == 物) and (文[物.i - 1].tag_ in ('JJ', 'NN')):
            i += 1
        if not (逗 or 和) or i >= len(文) or (not 種(文[i])) or (not 是詞(文[i])) or (文[i].dep_ != 'conj') or (文[i].head not in (物, *們)):
            return []
        們.append(文[i])
        if 和:
            return [號(t) for t in 們]
        i += 1
    return []

def 認數(句, 文, 行們):
    import 數
    有 = {d['號'] for d in 語.取欄(行們, '詞')}
    import 句子成分
    import 編號
    有號的 = {*編號._詞['東西'], *編號._詞['有次序']}
    們 = 數.吃數(句)
    出, 蓋 = _成比(句, 文, 有)
    們 = [n for n in 們 if not any((a <= n.起 < b for a, b in 蓋))]
    for 甲, 乙 in zip(們, 們[1:]):
        if re.fullmatch('(?i) and (?:an? )?', 句[甲.迄:乙.起]) and re.match(' ?dozen\\b', 句[乙.迄:] if 乙.種類 != '打' else 'dozen') and (乙.值 in (Fraction(1, 2), Fraction(6))):
            打 = 問值.問('dozen', '一組幾個')
            已 = 甲.種類 == '打' or bool(re.search('(?i)\\bdozen$', 句[甲.起:甲.迄].rstrip()))
            們 = [甲._replace(值=(甲.值 if 已 else 甲.值 * 打) + 打 / 2, 迄=句.lower().index('dozen', 乙.起) + 5, 種類='打') if x is 甲 else x for x in 們 if x is not 乙]
    for n in 們:
        if any((n.起 <= t.idx < n.迄 and 每一組的(t) for t in 文)):
            continue
        迄 = n.迄 + (len(句[n.迄:]) - len(句[n.迄:].lstrip()) and 0)
        蓋.append((n.起, n.迄))
        跟, 怎 = _跟(文, n.起, 迄, 有)
        if not 跟 and n.種類 == '分數詞' and ((單 := next((t for t in 文 if t.idx == n.迄 + 1), None)) is not None) and (號(單) in 有) and (主型(單) in ('時間', '度量')):
            跟, 怎 = (號(單), '幾個')
        後 = next((t for t in 文 if t.idx >= n.迄), None)
        if 後 is not None and 後.text.lower() in 又的字() and (後.i + 1 < len(文)) and 成組物(文[後.i + 1]):
            後 = 文[後.i + 1]
        if 後 is not None and (組 := 成組物(後)):
            蓋[-1] = (n.起, 後.idx + len(後.text))
            出.append(語.行('數', n.值 * 組[0], 句[n.起:後.idx + len(後.text)], n.起, 號(組[1]), '幾個', '認數'))
            continue
        if n.種類 == '成組' and 後 is not None and (後.pos_ == 'NUM'):
            出.append(語.行('數', 1, 句[n.起], n.起, next((號(t) for t in 文 if n.起 < t.idx < n.迄 and 號(t) in 有), ''), '幾個', '認數'))
            continue
        if n.種類 == '成組' and 跟 and (字 := re.search('([a-z]+) of$', 句[n.起:n.迄].lower())):
            物 = next((t for t in 文 if 號(t) == 跟))
            組, 這種 = (問值.問(字[1], '一組幾個'), 問值.問(字[1], '一組幾個', 物.text))
            出.append(語.行('數', n.值 / 組 * 這種 if 組 and 這種 else n.值, 句[n.起:n.迄], n.起, 跟, '幾個', '認數'))
            continue
        if re.fullmatch('(?i)(?:a|one|1) quarter', 句[n.起:n.迄]) and (幣 := next((t for t in 文 if n.起 <= t.idx < n.迄 and t.text.lower() == 'quarter' and (號(t) in 有)), None)) is not None:
            出.append(語.行('數', 1, 句[n.起:n.迄].split()[0], n.起, 號(幣), '幾個', '認數'))
            continue
        if n.種類 == '分數詞' and 句[n.起:n.迄].lower().endswith(' quarters') and (not re.match(' of\\b', 句[n.迄:])) and ((幣 := next((t for t in 文 if t.text.lower() == 'quarters' and 號(t) in 有), None)) is not None):
            出.append(語.行('數', n.值 * 4, 句[n.起:n.迄 - 9], n.起, 號(幣), '幾個', '認數'))
            continue
        if re.match(_幾倍, 句[n.迄:]) and (not any((是次數(t) and t.idx >= n.迄 and (not 句[n.迄:t.idx].strip()) for t in 文))):
            跟, 怎 = (跟 or next((號(t) for t in 文 if t.idx >= n.迄 and 號(t) in 有), ''), '倍')
        if (後面 := re.match('(?i) (?:times )?as (many|much)(?= (?:on|in|at|during|from|to)\\b| ?[.,])', 句[n.迄:])) and (字 := next((t for t in 文 if t.idx == n.迄 + 後面.start(1)), None)) is not None:
            跟, 怎 = (號(字), '倍')
        if (那 := re.match('(?i) (?:times )?(that|this)(?= (?:on|in|at|to)\\b| ?[.,])', 句[n.迄:])) and (n.種類 == '倍數詞' or ' times ' in 那[0]) and ((字 := next((t for t in 文 if t.idx == n.迄 + 那.start(1)), None)) is not None):
            跟, 怎 = (號(字), '倍')
        if n.種類 == '倍數詞' and 句[n.起:n.迄].lower() != 'half' and (那 := re.match('(?i) (that|this) (?:many|much|amount|number)\\b', 句[n.迄:])) and ((字 := next((t for t in 文 if t.idx == n.迄 + 那.start(1)), None)) is not None):
            跟, 怎 = (跟 or 號(字), '倍')
        if n.種類 == '倍數詞' and 跟 and re.match(' the [a-z]+ of\\b', 句[n.迄:]) and (句[n.起:n.迄].lower() != 'half'):
            怎 = '倍'
        if not 跟 and n.迄 < len(句) and (句[n.迄] == '-') and ((後 := next((t for t in 文 if t.idx > n.迄 and 號(t) in 有), None)) is not None):
            跟, 怎 = (號(後), '修')
        if any((t.text.lower() in ('except', 'but') and t.i and (文[t.i - 1].text.lower() == 'all') and (t.idx + len(t.text) + 1 == n.起) for t in 文)):
            怎 = '除了'
        if n.種類 == '倍數詞' or re.match(' (?:times )?as [a-z]+ as\\b', 句[n.迄:]):
            if (形 := re.match(' (?:times )?as ([a-z]+) as\\b', 句[n.迄:])) and (字 := next((t for t in 文 if t.idx == n.迄 + 形.start(1)), None)) is not None:
                跟, 怎 = (號(字), '倍')
        if n.種類 == '倍數詞' and any((t.idx == n.起 and t.pos_ == 'VERB' and (t.dep_ not in ('amod', 'compound')) for t in 文)):
            continue
        if n.種類 == '倍數詞' and 句[n.起:n.迄].lower() in ('double', 'triple') and ((後 := next((t for t in 文 if t.idx > n.迄), None)) is not None) and (後.pos_ == 'NOUN') and (後.dep_ in ('compound', 'nmod') or 後.head.i > 後.i):
            continue
        if n.種類 == '整數' and n.值 > 1 and (怎 == '幾個') and ((物 := next((t for t in 文 if 號(t) == 跟), None)) is not None) and (物.tag_ == 'NN') and any((c.text.lower() in ('a', 'an') and c.idx < n.起 for c in 物.children)) and any((c.dep_ in ('compound', 'nmod', 'amod') and c.idx > n.起 for c in 物.children)):
            怎 = '修'
        if (次 := next((t for t in 文 if t.idx == n.起 and 是次數(t)), None)) is not None:
            跟, 怎 = (號(次), '次數')
        if any((是次數(t) and 號(t) == 跟 for t in 文)):
            怎 = '次數'
        if n.種類 == '百分比' and 怎 == '幾個':
            怎 = '幾成'
        if (m := re.fullmatch('(?i)an? ([a-z]+)', 句[n.起:n.迄])) and (第 := 問值.問(m[1], '第幾')) and (怎 == '幾個') and (not re.match(' of\\b', 句[n.迄:])) and ((頭 := next((t for t in 文 if 號(t) == 跟))).tag_ == 'NN') and (號(頭).rstrip('0123456789') not in ('度量', '容器', '時間', '錢')):
            出.append(語.行('數', 第, 句[n.起:n.迄], n.起, 跟, '第幾', '認數'))
            continue
        前 = next((t for t in reversed(文) if t.idx + len(t.text) <= n.起), None)
        if 怎 == '其中' and n.種類 == '整數' and 句[n.起].isdigit() and (前 is not None) and (號(前) in 有) and (前.tag_ in ('NN', 'NNP')) and (句[前.idx + len(前.text):n.起] == ' ') and (前.text.lower() in 有號的 or 前.text in 表()['後面接號碼的']):
            跟, 怎 = (號(前), '編號')
        if 跟 and 怎 == '幾個' and (前 is not None) and (前.text == 'number') and 前.i and (號(文[前.i - 1]) == 跟) and (n.種類 == '整數') and 句[n.起].isdigit():
            怎 = '編號'
        if 怎 == '省略' and n.種類 == '整數' and ((碼 := next((t for t in 文 if t.text.lower() == 'number' and t.dep_ == 'nsubj' and (t.head.lemma_ == 'be') and any((c.dep_ == 'compound' and c.pos_ == 'NOUN' for c in t.children)) and (not any((c.text.lower() == 'of' for c in t.children)))), None)) is not None) and any((t.idx == n.起 and t.head == 碼.head for t in 文)):
            跟, 怎 = (號(碼), '編號')
        if 跟 and 怎 == '幾個' and (前 is not None) and (號(前) == 跟) and (前.tag_ in ('NN', 'NNP')) and (句[前.idx + len(前.text):n.起] == ' ') and (n.種類 == '整數') and (前.text.lower() in 有號的 or 叫幾號(前) or 前.text in 表()['後面接號碼的'] or (not 句子成分.是人名(前.text))) and (not re.match(' ?:', 句[n.迄:])):
            怎 = '編號'
        if 怎 == '編號' and 前 is not None and (號(前) == 跟) and any(('接著那段' in 字的用處(c.text.lower()) for c in 前.children if c.i == 前.i - 1)) and any((t.idx == n.迄 + 1 and t.pos_ == 'VERB' for t in 文)):
            跟, 怎 = ('', '省略')
        跟, 怎 = _接錯的(句, 文, n, 跟, 怎)
        if n.種類 == '序數' and re.search('(?i)\\ban? $', 句[:n.起]) and re.match(' of\\b', 句[n.迄:]) and (n.值 > 2):
            出.append(語.行('數', Fraction(1, int(n.值)), 句[n.起:n.迄], n.起, 跟, '其中', '認數'))
            continue
        if n.種類 == '序數' and 跟 and (怎 != '編號'):
            怎 = '第幾'
        if not 跟 and (自 := next((t for t in 文 if n.起 <= t.idx < n.迄 and (t.dep_ in ('nsubj', 'nsubjpass', 'dobj', 'pobj', 'attr', 'conj', 'appos') or (t.dep_ in ('nummod', 'npadvmod') and t.head.text.lower() in ('more', 'fewer', 'less'))) and 號(t).startswith('字')), None)):
            跟 = 號(自)
        負 = re.search('(?:^|[\\s(])(?:[-−]\\$?|\\$[-−])$', 句[:n.起]) is not None and 句[n.起] in '$0123456789'
        if 負 and (not 跟) and ((後 := next((t for t in 文 if t.idx == n.迄 + 1), None)) is not None) and (號(後) in 有):
            跟, 怎 = (號(後), '幾個')
        if n.種類 == '整數' and n.值 > 1 and (怎 == '幾個') and (另 := _幾種一起數(文, 跟)):
            出 += [語.行('數', n.值, 句[n.起:n.迄], n.起, h, '合起來', '認數') for h in (跟, *另)]
            continue
        出.append(語.行('數', -n.值 if 負 else n.值, 句[n.起:n.迄], n.起, 跟, 怎, '認數'))
    出 += [語.行('數', 數詞.次數詞[t.text.lower()], t.text, t.idx, 號(t), '次數', '認數') for t in 文 if t.text.lower() in 數詞.次數詞 and 是次數(t) and (not any((a <= t.idx < b for a, b in 蓋)))]
    for t in 文:
        if t.text.lower() == 'one' and t.pos_ in ('NUM', 'DET') and (not any((a <= t.idx < b for a, b in 蓋))) and (not any((d['位'] == str(t.idx) for d in 語.取欄(出, '數')))):
            if t.dep_ == 'nummod' and 號(t.head) in 有 and (not any((d['跟'] == 號(t.head) for d in 語.取欄(出, '數')))):
                出.append(語.行('數', 1, t.text, t.idx, 號(t.head), '幾個', '認數'))
            elif any((c.text.lower() == 'of' for c in t.children)) and 先行(t) != t:
                但 = t.i > 1 and 文[t.i - 1].text.lower() in ('but', 'except') and (文[t.i - 2].text.lower() == 'all')
                出.append(語.行('數', 1, t.text, t.idx, 號(先行(t)), '除了' if 但 else '其中', '認數'))
    for t in 文:
        if t.text.lower() in ('a', 'an') and t.dep_ == 'det' and (號(t.head) in 有) and (not 那段多久(t.head)) and (not any((d['跟'] == 號(t.head) and d['怎麼跟'] != '修' for d in 語.取欄(出, '數')))) and (not any((a <= t.idx < b for a, b in 蓋))):
            出.append(語.行('數', 1, t.text, t.idx, 號(t.head), '幾個', '認數'))
    for t in 文:
        if 號(t) in 有 and 問值.問(t.text, '一組幾個') and (成組物(t) is None) and (t.head.text.lower() == 'per' or t.dep_ == 'npadvmod' or any((c.text.lower() in ('each', 'every') for c in t.children))):
            物 = next((x for x in 文 if x.dep_ in ('nsubj', 'dobj', 'nsubjpass') and 號(x) in 有), None)
            出 = [x for x in 出 if 語.取欄([x], '數')[0]['跟'] != 號(t)] + [語.行('數', 問值.問(t.text, '一組幾個', 物.text if 物 is not None else ''), t.text, t.idx, 號(t), '幾個', '認數')]
    for t in 文:
        if t.text.lower() == 'each' and t.i + 1 < len(文) and (文[t.i + 1].text.lower() == 'other'):
            continue
        if t.text.lower() == 'many' and t.i and (文[t.i - 1].text.lower() in ('how', 'as', 'so', 'too')):
            continue
        if t.text.lower() == 'all' and t.i + 1 < len(文) and (文[t.i + 1].text.lower() in ('but', 'except')):
            continue
        if (t.text.lower() in 表()['沒說死的數'] or (t.text.lower() in ('number', 'amount', 'total') and 是份(t))) and (not any((a <= t.idx < b for a, b in 蓋))) and (t.dep_ in ('det', 'amod', 'predet') or any((c.text.lower() == 'of' for c in t.children))):
            if t.text.lower() in ('number', 'amount') and any((c.dep_ == 'det' and c.text.lower() in ('a', 'an') for c in t.children)):
                跟 = _跟(文, t.idx, t.idx + len(t.text), 有)
                出.append(語.行('數', 'some', t.text, t.idx, 跟[0], '幾個', *跟[2:], '認數'))
                continue
            出.append(語.行('數', t.text.lower(), t.text, t.idx, *_跟(文, t.idx, t.idx + len(t.text), 有), '認數'))
    return 出 + _字母編號(文, 有)

def 加乘號(行們: list) -> list:

    def 要乘(d):
        return re.fullmatch('-?\\d[\\d./]*', d['值']) and (d['怎麼跟'] in ('倍', '幾成') or (d['怎麼跟'] in ('其中', '省略', '除了') and ('/' in d['值'] or re.search('%|percent|％|百分之|成$', d['原字']))))
    return [語.改(x, 乘='*') if 語.種類(x) == '數' and 要乘(語.拆(x)[1]) else x for x in 行們]

def _在哪句(t, 物):
    外 = {物, *(a for a in 物.ancestors if a.pos_ in ('NOUN', 'NUM', 'PROPN') and a.i < 物.i)}
    return next((a for a in (t, *t.ancestors) if a.dep_ in ('relcl', 'acl') and (a.head in 外 or 實(a.head) == 物) or (a.dep_ == 'pcomp' and 物 in a.children)), None)

def 不帶(句, 文, 行們):
    的 = {號(t): t for t in reversed(list(文))}
    出 = []
    for 數 in 語.取欄(行們, '數'):
        物 = 的.get(數['跟'])
        if 數['怎麼跟'] not in ('其中', '倍', '幾成') or not any((c.isdigit() for c in 數['值'])) or 物 is None:
            continue
        在 = _在哪句(next((t for t in 文 if t.idx + len(t.text) > int(數['位']))), 物)
        出 += [語.行('不帶', d['號'], d['角色'], d['誰'], 數['位'], '不帶') for d in 語.取欄(行們, '角') if d['誰'] == 數['跟'] and d['號'] in 的 and (_在哪句(的[d['號']], 物) != 在)]
    return list(dict.fromkeys(出))

def 從哪群(句, 文, 行們):
    出 = []
    for t in 文:
        if t.text.lower() not in ('of', 'among') or (t.pos_ != 'ADP' and t.dep_ != 'prep'):
            continue
        for k in (c for c in t.children if c.dep_ == 'pobj'):
            數們 = [d for d in 語.取欄(行們, '數') if d['怎麼跟'] == '其中' and int(d['位']) < t.idx and (d['跟'] in (號(k), 號(實(k))))]
            多 = [] if 數們 else [d for d in 語.取欄(行們, '數') if any((號(c) == d['跟'] for c in 文 if c.dep_ in ('nsubj', 'nsubjpass') and c.i > t.i and (開頭那群(c) is not None) and (號(實(開頭那群(c))) == 號(實(k)))))]
            字 = sorted(k.subtree, key=lambda x: x.i)
            出 += [語.行('群', d['位'], 號(實(k)), 字[0].idx, 字[-1].idx + len(字[-1].text), '從哪群') for d in [*數們[-1:], *多]]
    return 出

def 問數(句, 文, 行們):
    有, 出 = ({d['號'] for d in 語.取欄(行們, '詞')}, [])
    for t in 文 if 句.rstrip().endswith('?') else ():
        if t.text.lower() == 'how' and t.i + 1 < len(文) and (文[t.i + 1].pos_ in ('ADJ', 'ADV')) and (文[t.i + 1].text.lower() not in ('many', 'much', 'often')):
            出.append(語.行('數', 'x', 句[t.idx:文[t.i + 1].idx + len(文[t.i + 1].text)], t.idx, 號(文[t.i + 1]), '程度', '問數'))
        if t.text.lower() == 'what' and t.head.lemma_ == 'be' and ((主 := next((c for c in t.head.children if c.dep_ in ('nsubj', 'attr') and c != t and (c.i > t.i) and (號(實(c)) in 有) and (c.text != '%')), None)) is not None):
            出.append(語.行('數', 'x', t.text, t.idx, 號(主) if 號(主) in 有 else 號(實(主)), '是多少', '問數'))
    編號位 = {t.idx for t in 文 if len(t.text) == 1 and t.pos_ == 'SYM' and t.text.isupper() and (t.dep_ == 'appos') and (號(t.head) in 有)}
    for m in re.finditer('\\b(?:how (?:many|much)|x)\\b', 句, re.I):
        if m[0] == 'X' and m.start() in 編號位:
            continue
        跟, 怎 = _跟(文, m.start(), m.end(), 有)
        後 = next((t for t in 文 if t.idx >= m.end()), None)
        滿 = 後 is not None and 後.text.lower() in 表()['整組的字'] and (後.i + 1 < len(文))
        後 = 文[後.i + 1] if (滿 or (後 is not None and 後.text.lower() in 又的字() and (後.i + 1 < len(文)))) and 成組物(文[後.i + 1]) else 後
        if 後 is not None and (組 := 成組物(後)):
            字 = 句[m.start():後.idx + len(後.text)]
            出.append(語.行('數', 'x', 字, m.start(), 號(組[1]), '幾個', '問數'))
            if 組[0] != 1:
                出.append(語.行('要', '裝滿幾組' if 滿 else f'x/{組[0]}', 組[0], 字, m.start(), '問數'))
            continue
        if not 跟 and (自 := next((t for t in 文 if m.start() <= t.idx < m.end() and (t.dep_ in ('nsubj', 'nsubjpass', 'dobj', 'attr') or (t.dep_ == 'pobj' and t.head.text.lower() == 'by') or (t.dep_ in ('nummod', 'npadvmod', 'advmod', 'amod') and t.head.tag_ == 'JJR' and (t.text.lower() != 'how'))) and 號(t).startswith('字')), None)) is not None:
            跟 = 號(自)
        if (成 := re.match(' ?(?:percent\\b|%)', 句[m.end():])) and 後 is not None and (後.idx < m.end() + 成.end()) and (not re.match(' of\\b', 句[m.end() + 成.end():])):
            出.append(語.行('數', 'x', 句[m.start():m.end() + 成.end()], m.start(), 號(後), '幾成', '問數'))
            continue
        if (次 := next((t for t in 文 if 是次數(t) and t.idx >= m.end() and (not 句[m.end():t.idx].strip())), None)) is not None:
            跟, 怎 = (號(次), '次數')
        elif m[0].lower() == 'x' and re.match(_幾倍, 句[m.end():]):
            跟, 怎 = (跟 or next((號(t) for t in 文 if t.idx >= m.end() and 號(t) in 有), ''), '倍')
        出.append(語.行('數', 'x', m[0], m.start(), 跟, 怎, '問數'))
        名 = next((t for t in 文 if 跟 and 號(t) == 跟), None)
        動 = next((a for a in (名.ancestors if 名 is not None else ()) if a.pos_ in ('VERB', 'AUX')), None)
        if 名 is not None and (名.lemma_.lower() != 'number' and any((c.text.lower() in 表()['整組的字'] for c in 名.children)) or (動 is not None and 動.lemma_ == 'fill' and any((c.text.lower() in ('can', 'could') for c in 動.children)))):
            出.append(語.行('要', '裝滿幾組', '', 句[m.start():名.idx + len(名.text)], m.start(), '問數'))
        elif 名 is not None and (any((c.text.lower() in 表()['剩零頭的字'] for c in 名.children)) or (動 is not None and re.match('[\\w ]*\\b(?:left ?over|leftover)\\b', 句[名.idx:]))):
            出.append(語.行('要', '剩幾個', '', 句[m.start():名.idx + len(名.text)], m.start(), '問數'))
    return 出
