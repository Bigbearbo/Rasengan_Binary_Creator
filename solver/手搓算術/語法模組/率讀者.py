# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from collections import namedtuple
from pathlib import Path
import 容量讀者
import 數詞
import 詞形
from 基本.查 import 字式, 用處的字
from 讀者寫行 import 一句
物 = namedtuple('物', '起 迄 頭 數 限 人 複')
_記 = {'each', 'every', 'per', 'apiece'}
_單個 = {'a', 'an', 'one', 'each', 'every'}
_錢 = {'dollar', 'cent', '$', 'buck', 'euro', 'pound sterling'}
_不歸 = re.compile('\\b(?:than|twice|thrice|double[sd]?|triple[sd]?|times|half|percent|discount(?:s|ed)?|off|refunds?|average[sd]?|averaging|mean|if|unless|instead|as (?:many|much)|except|remaining|rest|more|fewer|less|another|extra|additional|overtime)\\b|%|\\d/\\d', re.I)
_容量 = re.compile('\\b(?:can|could|able to)\\b[^,;]*\\b(?:hold|fit|carry|seat|contain|store|take|accommodate|pack)\\b|\\bcan fit\\b|\\bseats\\b (?=\\d|[a-z]+ (?:people|passengers|students))|\\b(?:up to|at most|maximum)\\b|\\b(?:must|has to|should) (?:hold|contain|carry|fit) exactly\\b', re.I)
_第幾 = re.compile('\\b(?:every|each) (?:other|\\d+(?:st|nd|rd|th)|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\\b', re.I)
_價動 = {'cost', 'sell', 'price', 'charge', 'be'}
_指物 = {'them', 'it', 'these', 'those', 'all', 'one', 'ones', 'this', 'that', 'they'}
_錢號 = re.compile('\\$|\\b(?:dollars?|cents?)\\b')
_旁邊 = "\\b(?:to|from|in|at|near|by|with)(?: (?:the|an?|her|his|their|its|my|our|some|\\d+|[a-z]+'s|[A-Z][a-z]+'s))? $"
_一起 = '^(?:,| and|, and| or|, or)(?: (?:an?|the|one|\\S+))?(?: [\\w-]+)?? $'
_只說後面 = ',? ?(?:that|which) (?:costs|is|was|sells)\\b'
_合價 = ' costs? '
_標價 = ',? ?(?:(?:that|which) )?(?:(?:is|are|was|were) )?(?:on sale )?(?:for|at|is|are|was|were|costs?|costing|worth|sells? (?:for|at)|sold (?:for|at)|selling (?:for|at)|priced at|with a price(?: tag)? of) ?'
_定 = {'the', 'these', 'those', 'his', 'her', 'their', 'its', 'my', 'our'}
_裝動 = {'contains', 'contain', 'contained', 'holds', 'costs', 'weighs', 'has'}
_人代 = {'he', 'she', 'they', 'we', 'i', 'you', 'him', 'her'}

def _是時間(字: str) -> bool:
    import 文法部件
    return bool(字) and '時間' in 文法部件.型別(字)

def _罐(句: str) -> str:

    def 換(m):
        後 = 詞形.查動詞(m['後']) if m['後'] else None
        return m['前'] + ('tin' if m['前'] or m['後'] == 'of' or (後 and 後['形'] == '三') else m['罐']) + m[0][len(m['前']) + 3:]
    return re.sub(f"(?i)(?P<前>\\b(?:{'|'.join(sorted(_記 | _單個))}|1|the|this|that) |)\\b(?P<罐>can)\\b(?: (?P<後>[a-z]+))?", 換, 句)

def _物們(句: str, 筆) -> tuple:
    import 骨架
    文 = 骨架._剖(re.sub('\\bx\\b', '7', _罐(句)))
    數們 = {i: d for d in 筆.數 for i in range(d.位, d.位 + len(d.字)) if d.值 is not None}
    出, 用過 = ([], set())
    for t in 文:
        if t.text == '$':
            後 = next((d for d in 筆.數 if t.idx <= d.位 <= t.idx + 2 and d.值 is not None), None)
            出.append(物(t.idx, t.idx + 1, '$', 後, '', False, False))
            continue
        if t.text.lower() in _裝動:
            continue
        if t.pos_ not in ('NOUN', 'PROPN', 'PRON') and t.tag_ not in ('NN', 'NNS') or (t.dep_ == 'compound' and t.head.i == t.i + 1 and (t.head.text.lower() not in _裝動)) or t.idx in 數們 or (t.text.lower() in _記) or (t.i in 用過):
            continue
        a = t.i
        while a > 0 and 文[a - 1].pos_ in ('NOUN', 'PROPN', 'ADJ') and (文[a - 1].idx not in 數們) and (文[a - 1].text.lower() not in _記) and (文[a - 1].text not in '$,') and (t.pos_ != 'PRON'):
            a -= 1
        b, 頭 = (t.i, t)
        鋪材 = b + 4 < len(文) and 文[b + 1].text == 'of' and (文[b + 2].tag_ == 'VBG') and (文[b + 3].text.lower() in 用處的字('值多少') | _裝動) and (文[b + 4].text == '$' or 文[b + 4].idx in 數們)
        if 鋪材:
            b += 2
            用過 |= {t.i, b}
        elif b + 2 < len(文) and 文[b + 1].text == 'of' and (文[b + 2].pos_ in ('NOUN', 'ADJ', 'PROPN') or (文[b + 2].tag_ == 'VBG' and b + 3 < len(文) and (文[b + 3].pos_ == 'NOUN'))) and (文[b + 2].idx not in 數們):
            c = b + 2
            while c + 1 < len(文) and (文[c].pos_ in ('ADJ', 'NOUN') or 文[c].tag_ == 'VBG') and (文[c + 1].pos_ == 'NOUN') and (文[c + 1].idx not in 數們) and (文[c + 1].text.lower() not in _裝動):
                c += 1
            if 文[c].pos_ in ('NOUN', 'PROPN'):
                b = c
                用過 |= set(range(t.i, c + 1))
        while a > 1 and 文[a - 1].text == '-' and (文[a - 2].idx not in 數們) and (文[a - 2].pos_ in ('NOUN', 'PROPN', 'ADJ')):
            a -= 2
        數 = 限 = None
        k = a - 1
        連 = k >= 0 and 文[k].text == '-'
        if 連 and (骨架._原形(文[a]) not in _錢 or a < t.i):
            a += k >= 1 and 文[k - 1].idx in 數們 and (a < t.i)
            k = -1
        elif 連:
            k -= 1
        if k >= 1 and 文[k].text == 'of' and (文[k - 1].idx in 數們) and 數詞.單位的字(數們[文[k - 1].idx].字):
            k -= 1
        if k >= 0 and 文[k].idx in 數們:
            數 = 數們[文[k].idx] if not 數們[文[k].idx].字.startswith('$') and (文[k].idx == 0 or 句[文[k].idx - 1] != '$') else None
            while k >= 0 and 文[k].idx in 數們:
                k -= 1
        while k >= 0 and 文[k].pos_ == 'ADV':
            k -= 1
        if k >= 0 and (文[k].pos_ in ('DET', 'PRON', 'ADP') or 文[k].text.lower() in _記):
            限 = 文[k].text.lower()
        if t.pos_ == 'PRON' and t.dep_ in ('nsubj', 'nsubjpass') and (t.head.dep_ == 'relcl') and (t.text.lower() in ('that', 'which', 'who')):
            continue
        if t.text.lower() == 'sale' and t.i and (t.nbor(-1).text.lower() == 'on'):
            continue
        if t.tag_ == 'PRP$':
            continue
        if t.pos_ == 'PRON' and t.text.lower() not in _指物 | _人代 or (t.text.lower() == 'all' and 出 and (出[-1].頭 in _指物)):
            continue
        出.append(物(文[a].idx, 文[b].idx + len(文[b].text), 骨架._原形(頭) if 頭.pos_ != 'PROPN' or 頭.text.islower() else 頭.text, 數, 限 or '', 頭.pos_ == 'PRON' and 頭.text.lower() in _人代 or (頭.pos_ == 'PRON' and 頭.text.lower() == 'they') or (頭.pos_ == 'PROPN' and (not 頭.text.islower())), 頭.tag_ in ('NNS', 'NNPS') or 頭.text.lower() in ('them', 'these', 'those', 'they', 'all')))
    有主 = {x.數.位 for x in 出 if x.數 is not None}
    for d in 筆.數:
        if d.值 is not None and d.位 not in 有主 and (not d.字.startswith('$')) and (not re.match('[-A-Za-z:/]|,\\d', 句[d.位 + len(d.字):] or '.')) and (d.位 == 0 or 句[d.位 - 1] not in '$-'):
            末 = d.位 + len(d.字)
            接 = next((k for k, x in enumerate(出) if x.起 > 末 and x.數 is None and re.fullmatch('(?: (?!(?:of|to|for|in|on|at|each|and|or|from|with|per|every|the|a|an|by|into|that|more)\\b)[a-z-]+){1,2} ', 句[末:x.起])), None)
            if 接 is not None:
                出[接] = 出[接]._replace(數=d, 起=末 + 1)
            elif re.match('\\s*(?:[.,;]|$|each\\b|of (?:them|these|those|it|each)\\b|to\\b|in\\b|at\\b|for\\b|and\\b)', 句[末:]):
                出.append(物(d.位, 末, '', d, '', False, True))
    return (sorted(出, key=lambda x: x.起), 文)

def _尾(x) -> int:
    return max(x.迄, x.數.位 + len(x.數.字)) if x.數 else x.迄

def _錢的(x) -> bool:
    return x.頭.lower() in _錢

def _配(句: str, 物們: list, 文, 筆) -> list | str:
    出 = []
    for t in 文:
        字 = t.text.lower()
        位, 末 = (t.idx, t.idx + len(t.text))
        前 = [x for x in 物們 if x.迄 <= 位]
        後 = [x for x in 物們 if x.起 >= 末]

        def 有數(xs):
            return [x for x in xs if x.數 is not None]
        if 字 in ('a', 'an') and 前 and (前[-1].數 is not None) and (_尾(前[-1]) + 1 == 位) and 後 and (後[0].限 == 字) and (後[0].起 <= 末 + 12) and (_錢的(前[-1]) or _是時間(後[0].頭)) and (not re.match(' (?:ago|old|later|earlier|before)\\b', 句[後[0].迄:])):
            出.append((後[0], 前[-1]))
            continue
        if 字 not in _記:
            continue
        底 = None
        if 字 != 'apiece' and 後 and re.fullmatch('\\s+(?:of (?:(?:the|his|her|their|its|these|those) )?(?:\\S+ )?)?', 句[末:後[0].起] if 後[0].數 is None else 句[末:後[0].數.位]):
            底 = 後[0]
            if 字 == 'each' and 句[末:].lstrip().startswith('of ') and (底.數 is None) and (底.頭 in _人代):
                return t.text
        if 底 is not None:
            if 底.人:
                return []
            if 句[底.迄:底.迄 + 1] in ("'", '’'):
                return t.text
            if 底.頭.lower() in _指物 and (not (字 in 用處的字('每一個') and 句[末:底.迄] == ' one')):
                return t.text
            if 底.數 is not None and 字 != 'each' or re.match('\\s+(?:ten|\\d+)\\b', 句[末:]):
                return t.text
            數後 = [x for x in 有數(後) if x is not 底]
            數前 = 有數(前)
            下個 = next((u.idx for u in 文 if u.idx > 末 and u.text.lower() in _記), len(句))
            主們 = [u.idx for u in 文 if u.idx >= 底.迄 and u.dep_ in ('nsubj', 'nsubjpass')]
            接動 = next((u.pos_ in ('VERB', 'AUX') or u.text.lower() in _裝動 for u in 文 if u.idx >= 底.迄), False)
            if len(主們) > (not 接動):
                下個 = min(下個, 主們[int(not 接動)])
            數後 = [x for x in 數後 if x.起 < 下個]
            if 接動 and (not 數後):
                return t.text
            if not 數前 and (not 接動) and 主們 and any((u.dep_ in ('nsubj', 'nsubjpass') for u in 文 if u.idx < 位)):
                return t.text
            頭 = not 數前 or (接動 and bool(數後)) or re.search(', (?:and |but )?$|^$|^(?:on|in|for|during) $', 句[:位], re.I)
            if 頭 and 數後:
                import 看表
                裝 = 底
                for k, x in enumerate(數後):
                    接 = 句[_尾(數後[k - 1]):min(x.起, x.數.位)] if k else ''
                    if k and 接 in (' of ', ' with ', ' containing ', ' holding ') and (not _錢的(x)) and (not _錢的(數後[k - 1])):
                        if 接 == ' with ' and (not 看表._是容器(數後[k - 1].頭)):
                            return 'with'
                        裝 = 數後[k - 1]._replace(數=None)
                    elif k:
                        裝 = 底
                    出.append((裝, x))
            elif 數前:
                if any((u.dep_ in ('nsubj', 'nsubjpass') for u in 文 if _尾(數前[-1]) <= u.idx < 位)):
                    return t.text
                出.append((底, 數前[-1]))
            else:
                return t.text
            continue
        下 = next((u for u in 文 if u.idx > 位), None)
        if 下 is not None and 下.pos_ in ('VERB', 'AUX') and 前 and 有數(後):
            底 = next((x for x in reversed(前) if x.頭.lower() not in ('that', 'which')), 前[-1])
            if 底.人:
                return []
            if re.search('\\band (?:an? |the )?$', 句[:底.起]):
                return t.text
            換 = [u.idx for u in 文 if u.idx > 下.idx and u.text.lower() in _記] + [x.起 for x in 後 if x.數 is not None and re.match(' (?:that |which )?each\\b', 句[x.迄:])]
            換 += [u.idx for u in 文 if u.idx > 下.idx and u.dep_ in ('nsubj', 'nsubjpass') and (u.head.i != 下.i) and (u.text.lower() not in ('that', 'which'))]
            出 += [(底, x) for x in 有數(後) if x.起 < min(換, default=len(句)) and x.迄 < min(換, default=len(句) + 1)]
            continue
        數前 = 有數(前)
        if not 前 and 下 is not None and (下.pos_ == 'VERB') and 有數(後):
            出 += [(物(0, 0, '', None, '', False, True), x) for x in 有數(後)]
            continue
        if not 數前 or (下 is not None and 下.pos_ == 'VERB'):
            return t.text
        值 = 數前[-1]
        if 句[_尾(值):位].strip() and (not re.search('\\d of $', 句[:位])):
            return t.text
        底們 = [x for x in 前 if x.迄 <= (值.數.位 if 值.數 else 值.起) and x.頭 and (not _錢的(x)) and (not (_錢的(值) and _在旁邊(句, x)))]
        if not 底們:
            出.append((物(0, 0, '', None, '', False, True), 值))
            continue
        if re.search('\\d of $', 句[:位]):
            出.append((物(0, 0, '', None, '', False, True), 值))
            continue
        if re.search('\\b(?:on|to|for|of|in|with)$', 句[:位].rstrip()):
            return t.text
        值起 = min(值.起, 值.數.位)
        空底 = 物(0, 0, '', None, '', False, True)
        if any((d.值 is not None and 底們[-1].迄 <= d.位 < 值起 for d in 筆.數)):
            底 = 空底
        elif (多 := [x for x in 底們 if x.複 and (not x.人 or (x.頭.lower() in _指物 and _錢的(值) and re.fullmatch(_標價, 句[x.迄:值起])))]):
            底 = 多[-1]
        elif re.search('[A-Za-z] and [A-Za-z]', 句[:底們[-1].迄]) and 底們[-1].人:
            return []
        else:
            底 = 空底
        出.append((底, 值))
    return 出

def _在旁邊(句: str, x) -> bool:
    return bool(re.search(_旁邊, 句[:min(x.起, x.數.位 if x.數 else x.起)]))
_狀態動 = {'have', 'contain', 'hold', 'cost', 'weigh', 'be', 'need', 'come', 'carry', 'seat', 'own', 'include', 'require', 'cover', 'measure', 'price', 'charge', 'sell', 'buy', 'do', 'can', 'will', 'must', 'should', 'yield', 'provide', 'consist', 'average', 'fit'}

def _在做什麼(文, 筆) -> str:
    從每個 = any((t.text.lower() == 'from' and any((k.dep_ == 'pobj' and any((c.text.lower() in 用處的字('每一個') for c in k.children)) for k in t.children)) for t in 文))
    return next((t.lemma_.lower() for t in 文 if t.pos_ == 'VERB' and (從每個 or t.lemma_.lower() not in _狀態動) and (t.dep_ not in ('amod', 'compound'))), '')

def _裝著(句: str, 底, x) -> bool:
    起 = min(x.起, x.數.位)
    return bool(底.頭) and (not _是時間(底.頭)) and (not _是人(底.頭)) and (底.迄 <= 起 and bool(re.fullmatch('(?: each)? (?:has|have|had|contains?|contained|holds?|held|with) ', 句[底.迄:起])) or (_尾(x) <= 底.起 and bool(re.fullmatch(' (?:in|inside) (?:each|every) ', 句[_尾(x):底.起]))))

def _是人(字: str) -> bool:
    import 看表
    return 看表._大類(字, 字, True, False) in ('人', '動物')

def _誰的(句: str, 物們: list, 底, x) -> list:
    if not 底.迄 or (底.限 not in ('each', 'every', 'per', 'a', 'an') and (not _是時間(底.頭))):
        return []
    前 = [y for y in 物們 if y.迄 <= min(x.起, x.數.位) and y is not 底 and (y.數 is None) and y.頭 and (not _是時間(y.頭)) and (not _錢的(y))]
    return 前[-1:] if _錢的(x) else 前[:1]
_幾分之幾 = re.compile('\\b(?:half|(?:an?|one|two|three) (?:half|third|fourth|fifth|sixth|quarter|tenth)s?|\\d/\\d+|[\\d.]+(?:%| percent)) of (?=(?:his|her|their|its|the|them)\\b)', re.I)
_折價 = re.compile('(?:(?:off|discount|coupon|voucher|rebate)\\b.*(?:\\$ ?[\\d.]+|[\\d.]+ (?:dollars?|cents?)))|(?:(?:\\$ ?[\\d.]+|[\\d.]+[- ](?:dollars?|cents?)) (?:off|discount|coupon|voucher|rebate)\\b)', re.I)
_折的字 = {'get', 'receive', 'have', 'use', 'gets', 'got', 'receives', 'received', 'has', 'had', 'uses', 'used', 'a', 'an', 'the', 'of', 'for', 'off', 'discount', 'coupon', 'voucher', 'rebate', 'on', 'his', 'her', 'their', 'total', 'bill', 'order', 'purchase', 'whole', 'entire', 'price', 'cost', 'also', 'then', 'dollar', 'dollars', 'cents', 'cent', 'worth', 'final', 'amount'}
_看懂的字 = {'動': '(?:cost|costs|costing|sell|sells|sold|selling|price|prices|priced|charge|charges|charged|is|are|was|were|pay|pays|paid|worth|contain|contains|contained|containing|hold|holds|has|have|had|having|come|comes|came|carry|carries|weigh|weighs|weighed|weighing|need|needs|needed|earn|earns|earned|save|saves|saved|spend|spends|spent|buy|buys|bought|purchase|purchases|purchased|get|gets|got|receive|receives|received|use|uses|used|provide|provides|yield|yields|cover|covers|put|puts|make|makes|made|filled|fill|fills|packed|divided)', '每': '(?:each|every|per|apiece)', '那個': '(?:that|which)(?= (?:costs?|is|are|was|were|sells?|holds?|contains?|has|have|weighs?|each)\\b)', '特價': 'on sale(?= (?:for|at)\\b)', '整筆': '(?:total|altogether|combined|whole|entire|in total|in all)'}

def _交代(句: str, 行們: list, 筆) -> list:
    if any((x.startswith('(') for x in 行們)):
        for 說, 式 in _看懂的字.items():
            for m in re.finditer(f'(?<![A-Za-z$-]){式}(?![A-Za-z-])', 句, re.I):
                筆.用到(說, m.start(), m.end())
    return 筆.行們

def _折(句: str, 筆) -> list:
    錢 = [d for d in 筆.數 if d.值 not in (None, 'x')]
    m = re.match('(?:(?:Then|Also),? )?([A-Z][a-z]+)\\b', 句)
    剩 = [w for w in re.findall('[A-Za-z]+', 句[m.end():]) if w.lower() not in _折的字] if m else ['?']
    if len(錢) != 1 or 剩 or re.search('%|percent', 句):
        return 筆.不懂(剩[0] if 剩 else 句[錢[0].位:] if 錢 else 句)
    誰 = 筆.空('人', m.start(1), m[1]) if m[1].lower() in _人代 else 筆.名(m.start(1), m.end(1))
    元 = re.search('\\$|\\b(?:dollars?|cents?)\\b', 句)
    筆.寫('移轉', '外', 誰, 筆.名(元.start(), 元.end()), 錢[0], 角色='折')
    for w in re.finditer('[A-Za-z]+', 句[m.end():]):
        筆.用到('折', m.end() + w.start(), m.end() + w.end())
    return 筆.行們

def _合起來(句: str, 物們: list, 文, x, 筆) -> list:
    動們 = [t for t in 文 if t.pos_ == 'VERB']
    if len(動們) != 1 or 動們[0].lemma_ not in ('buy', 'purchase', 'sell') or (not re.fullmatch(' (?:for|at) (?:a total of )?', 句[max((y.迄 for y in 物們 if y.迄 <= x.起 and y is not x)):min(x.起, x.數.位)])) or (句[_尾(x):].strip(' .') not in ('', 'altogether', 'in total', 'in all', 'total', 'together')) or (sum((_錢的(y) for y in 物們)) != 1):
        return []
    主 = next((t for t in 文 if t.dep_ == 'nsubj' and t.head.i == 動們[0].i), None)
    誰 = next((y for y in 物們 if 主 is not None and y.起 <= 主.idx < y.迄), None)
    if 誰 is None or 誰.數 is not None:
        return []
    人 = 筆.空('人', 誰.起, 句[誰.起:誰.迄]) if 誰.頭.lower() in _人代 else 筆.名(誰.起, 誰.迄)
    買 = 動們[0].lemma_ != 'sell'
    筆.寫('移轉', *((人, '外') if 買 else ('外', 人)), 筆.名(x.起, x.迄), x.數, 角色='付·合' if 買 else '收·合')
    return 筆.行們
_整筆的字 = json.loads((Path(__file__).resolve().parent / '名目.json').read_text(encoding='utf-8'))['整筆']

def _整筆問(句: str, 筆) -> list:
    m = re.match('(?:The|His|Her|Their|Its) (?P<前>(?:[a-z]+ ){0,3})(?P<字>[a-z]+)(?: in dollars)? (?:is|was) (?:\\$ ?)?x(?: dollars?)?(?: (?:altogether|in total|in all|in dollars))?\\.$', 句)
    if not m or m['字'] not in _整筆的字:
        return []
    前, 義 = (set(m['前'].split()), _整筆的字[m['字']])
    if 前 & {'selling', 'sale', 'sales'}:
        義 = '收' if 義 == '花' else 義
    if 前 - {'total', 'combined', 'whole', 'entire', 'overall', 'selling', 'sales', 'sale', 'final'} or (m['字'] in ('cost', 'price', 'expense') and (not 前 & {'total', 'combined', 'whole', 'entire', 'overall'})):
        return []
    x = next((d for d in 筆.數 if d.值 == 'x'))
    筆.寫('移轉', '外', '外', 筆.名(m.start('字'), m.end('字')), x, 角色='整筆·' + 義)
    筆.用到('整筆', m.start('前'), m.end('前'))
    return 筆.行們

def 讀(句: str) -> list:
    筆 = 一句(句, '率讀者')
    行們 = _讀(句, 筆)
    return _交代(句, 行們, 筆) if 行們 is 筆.行們 else 行們

def _讀(句: str, 筆) -> list:
    if (整 := _整筆問(句, 筆)):
        return 整
    if (m := re.match('(?:Then |Now )?\\S+ [a-z]+ (?P<動>[a-z]+) (?:in|on|at|inside) each [a-z]+\\.$', 句)) and (動 := 詞形.查動詞(m['動'])) and (動['形'] == '原'):
        return 筆.不懂(m['動'])
    if (m := re.search('\\b(?:split|share|divide)s?\\b[^,;]*\\b(?:cost|bill|price|expenses?|payment|check|fee)\\b', 句)):
        return 筆.不懂(m[0])
    if 筆.數 and _折價.search(句) and (not re.search('%|\\d/\\d|percent|half|more|less', 句)) and re.match('(?:(?:Then|Also),? )?[A-Z][a-z]+ (?:also )?(?:gets?|got|receives?|received|has|had|uses?|used)\\b', 句):
        return _折(句, 筆)
    if re.search('\\bwhose\\b', 句):
        return []
    if not 筆.數 or _不歸.search(句 if _幾分之幾.match(句) else _幾分之幾.sub('', 句)) or _容量.search(_罐(句)):
        return []
    if (' into ' in 句 or re.search('\\bholds?\\b', 句)) and (裝 := 容量讀者.讀(句)) and (not 裝[0].startswith('不懂')):
        return []
    if not _錢號.search(句) and any((re.search('(?i)\\bevery $', 句[:d.位]) and (後 := re.match(' ([a-z]+)', 句[d.位 + len(d.字):])) and _是時間(後[1]) for d in 筆.數 if d.值 is not None)):
        return []
    import 文法部件
    兩段 = [m.groups() for 式 in ('\\b([a-z]+) (?:per|an?|each|every) ([a-z]+)\\b', '(?i)\\bit (?:takes|took|will take|would take) [^,]*?\\b([a-z]+) (?:for [^,]+ )?to ([a-z]+) each [a-z]+[.]') for m in re.finditer(式, 句)]
    if not _錢號.search(句) and any(('時間' in 文法部件.型別(a) and ('時間' in 文法部件.型別(b) or f' to {b} each ' in 句) for a, b in 兩段)):
        return []
    if (m := re.search('\\brespectively\\b|\\$[\\d.]+, (?:and )?\\$[\\d.]+', 句)):
        return 筆.不懂(m[0])
    if (m := re.search('\\b(?:costs?|is|are) (?:\\$[\\d.]+|[\\d.]+ (?:dollars?|cents?)) for (?!each\\b|every\\b|an? |the |one\\b|\\d)[a-z]+', 句)):
        return 筆.不懂(m[0])
    if not _錢號.search(句) and (m := re.search('\\b(?:\\d+|x|two|three|four|five|six) of each\\b', 句)):
        return 筆.不懂(m[0])
    if (m := _第幾.search(句)):
        return 筆.不懂(m[0])
    物們, 文 = _物們(句, 筆)
    配 = _配(句, 物們, 文, 筆)
    if isinstance(配, str):
        return 筆.不懂(配)
    用 = {x.數.位 for _, x in 配}
    for x in 物們:
        前 = [y for y in 物們 if y.迄 < x.數.位 and 句[y.迄:x.數.位] == ' of '] if x.數 is not None and x.數.位 not in 用 and (not _錢的(x)) else []
        if 前 and 前[-1].複 and (not 前[-1].人) and 前[-1].頭:
            配.append((前[-1], x))
            用.add(x.數.位)
    for x in 物們:
        if _錢的(x) and x.數 is not None and (x.數.位 not in 用) and (m := re.match(' ?(?:/ ?|per )([A-Za-z]+)', 句[_尾(x):])):
            配.append((物(_尾(x) + m.start(1), _尾(x) + m.end(1), m[1], None, 'per', False, False), x))
            用.add(x.數.位)
    一個 = set()
    for x in 物們:
        if _錢的(x) and x.數 is not None and (x.數.位 not in 用):
            前 = [y for y in 物們 if y.迄 <= x.起 and (not _錢的(y)) and (not y.人)]
            間 = 句[前[-1].迄:min(x.數.位, x.起)] if 前 else ''
            if 前[1:] and _在旁邊(句, 前[-1]):
                前.pop()
            if 前 and re.fullmatch(_標價, 間):
                if re.search(_一起, 句[前[-2].迄 if 前[1:] else 0:前[-1].起]) and 前[1:] and (not re.match(_只說後面, 間)) and (not any((前[-2] is b for b, _ in 配))):
                    return [] if re.fullmatch(_合價, 間) or re.match('The total [a-z]+ of ', 句) else _合起來(句, 物們, 文, x, 筆) or 筆.不懂(句[前[-2].起:x.迄])
                配.append((前[-1], x))
                一個.add(x.起)
            elif (緊 := [y for y in 物們 if not _錢的(y) and (not y.人) and (y.數 is None) and (句[_尾(x):y.起] == ' ')]) and re.search('\\b(?:an?|the|one) $', 句[:x.起]):
                配.append((緊[0], x))
    if not 配:
        return []
    if any(((_是時間(底.頭) or ((m := re.match(f" (?:{字式('每一個')}) ([a-z]+)\\b", 句[x.迄:], re.I)) and _是時間(m[1]))) and (not _錢的(x)) for 底, x in 配)):
        return []
    if (重 := next((x for i, (_, x) in enumerate(配) if any((x is y for _, y in 配[:i]))), None)):
        return 筆.不懂(句[重.起:重.迄])
    for 底, x in list(配):
        k = next((i for i, y in enumerate(物們) if y is 底), 0)
        if _錢的(x) and k and (底.數 is None) and (物們[k - 1].數 is None) and (not 物們[k - 1].人) and re.fullmatch('(?:,| and|, and) ', 句[物們[k - 1].迄:底.起]) and re.search('\\b(?:each|apiece)\\b', 句[底.迄:]):
            配.append((物們[k - 1], x))
    件 = {}
    for 底, x in 配:
        底名 = 筆.空('東西') if not 底.迄 else 筆.空('東西', 底.起, 句[底.起:底.迄]) if 底.頭.lower() in _指物 else 筆.名(底.起, 底.迄)
        物名 = 筆.空('東西') if not x.頭 else 筆.空('東西', x.起, 句[x.起:x.迄]) if x.頭.lower() in _指物 else 筆.名(x.起, x.迄)
        間 = 句[底.迄:min(x.數.位, x.起)] if x.起 in 一個 else ''
        賣過 = 底.數 is None and 底.複 and re.search('\\b(?:sold|bought|paid|made)\\b', 句[:底.起])
        if 底.數 is not None and 底.數.字.lower() not in ('1', 'one') and re.search('\\b(?:that|which) cost\\b', 間):
            return 筆.不懂(句[底.起:_尾(x)])
        if 賣過 and 'worth' not in 間 and 間 and (底.限 not in _定) and (底.頭.lower() not in _指物):
            return 筆.不懂(句[底.起:_尾(x)])
        單價 = x.起 in 一個 and bool(re.search('\\bat $', 間[:len(間) - (x.起 > x.數.位)] if x.數.字.startswith('$') else 間)) and (底.數 is not None)
        整筆 = x.起 in 一個 and (not 單價) and (底.數 is not None and 底.數.字.lower() not in ('1', 'one') or (底.數 is None and 底.複 and (底.限 in _定 or 底.頭.lower() in _指物 or 'worth' in 間)))
        單一 = not 整筆 and (not 單價) and (x.數.值 != 'x') and (x.起 in 一個) and (底 is 物們[0]) and (底.數 is not None)
        if not 整筆 and 底.數 is not None and 數詞.單位的字(底.數.字, 數詞.一組當一件):
            return 筆.不懂(句[底.起:_尾(x)])
        if 整筆:
            筆.寫('率', x.數, 底名, 物名, 筆.空('數'), 角色='整筆')
        else:
            誰 = _誰的(句, 物們, 底, x)
            動 = next((t for t in 文 if t.pos_ == 'VERB' and 誰 and (t.idx >= 誰[0].迄)), None) if _是時間(底.頭) else None
            if _錢的(x) and 動 is None and 文[-1].is_punct and (len(文) > 3) and (文[-3].text == 'to') and (文[-2].pos_ == 'VERB'):
                動 = 文[-2]
            做 = '' if _錢的(x) and (not _裝著(句, 底, x)) else '裝' if _錢的(x) else _在做什麼(文, 筆)
            if 做 and 底.頭 and _是人(底.頭):
                return []
            記號 = tuple((d for d in 筆.數 if d.值 is None and d.字.lower() in _記 and (d.位 not in 件)))
            if 底.迄 and (標 := re.search('(?i)\\bper\\s+$', 句[:底.起])):
                記號 = (筆.名(標.start(), 標.start() + 3),)
            筆.寫('率', 筆.空('數'), 底名, 物名, x.數, 角色='每一個' + (f'·{做}' if 做 else ''), 依=tuple((筆.名(y.起, y.迄) for y in 誰)) + ((筆.名(動.idx, 動.idx + len(動.text)),) if 動 is not None else ()) + 記號 + ((底.數,) if 單一 else ()))
            件.update({d.位: 1 for d in 筆.數 if d.值 is None and d.字.lower() in _記})
        if 底.數 is not None and _錢的(x) and (詞形.幹(底.頭.lower()) in __import__('概念.事件說成名詞', fromlist=['_做'])._做):
            return 筆.不懂(句[底.起:_尾(x)])
        if 底.數 is not None and (not 單一) and (底.起 not in 件) and (底 is 物們[0]):
            件[底.起] = 1
            筆.寫('量', 筆.空('人'), 底名, 底.數, 角色='有這麼多')
    時底 = {底.頭: 底 for 底, _ in 配 if _是時間(底.頭)}
    for x in 物們:
        if x.頭 in 時底 and x is not 時底[x.頭] and (x.數 is not None) and (not any((x is y for _, y in 配))) and re.search('\\b(?:for|in|over|after)(?: the)?(?: (?:first|next|last|past))? $', 句[:x.數.位]):
            筆.寫('量', 筆.空('人'), 筆.名(x.起, x.迄), x.數, 角色='有這麼多')
    return 筆.行們
讀.__name__ = '率讀者'
