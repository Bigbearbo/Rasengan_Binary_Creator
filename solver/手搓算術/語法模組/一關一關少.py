# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
import 載入
import 詞形
_留 = {'stay', 'pass', 'remain', 'keep', 'continue', 'survive', 'advance', 'proceed', 'retain'}
_剩的 = re.compile('\\b(?:rest|remaining|remainder|left|survivors?|surviving|leftover|had stayed|what (?:is|was) left|new (?:size|total|number|count)|resulting|reduced (?:pool|group)|still (?:in|on|at|there)|who (?:pass|stay|remain|are left)(?:ed)?|balance)\\b', re.I)
_不碰 = re.compile('\\b(?:join(?:s|ed)?|add(?:s|ed)?|enter(?:s|ed)?|arrives?|more|increase[sd]?|grows?|twice|each|every (?!2)|per|original(?:ly)?|except|unless|if|or|women|men|boys|girls|adults?|children)\\b|\\$', re.I)

@lru_cache(1)
def _少的() -> frozenset:
    行們 = 載入.檔('英文階梯/概念表_分/移轉_得失.jsonl').read_text(encoding='utf-8').splitlines()
    return frozenset((d['詞'] for x in 行們 if x.strip() and (d := json.loads(x)).get('細類') in ('移轉·失', '地方·自己走', '地方·拿出去', '地方·搬', '地方·別人弄少的', '地方·壞了少了', '刷掉·少幾成')))

def _向(段: str) -> str:
    出 = set()
    if re.search('\\b(?:[a-z]+ed|[a-z]{3,}s|went|flew|swam|ran|rode|drove|goes?|going) (?:off|away|home|out|up|down|into|towards?)\\b', 段.lower()):
        出.add('少')
    for w in re.findall('[a-z]+', re.sub('\\b(?:the |those |applicants )?(?:remaining|left|surviving)\\b|\\bwho (?:had |have )?(?:pass|passed|stay|stayed|remain|remained|are left)\\b|\\bstill (?:in|on|at|there)\\b|\\bof (?:the )?rest\\b', ' ', 段.lower())):
        原 = 詞形.動詞原形(w) or w
        if 原 in _留:
            出.add('留')
        elif 原 in _少的() and w not in ('take', 'round', 'people'):
            出.add('少')
    if not 出 and re.search('\\b(?:remaining|rest|others|them|survivors)(?: [a-z]+)? left(?: early| the [a-z]+)?[., ]*(?:and |then )*$|\\bleft (?:before|after|at|by|during|early|for|the|with)\\b', 段.lower()):
        return '少'
    return 出.pop() if len(出) == 1 else ''

def _幾(問一題, 題: str) -> str:
    果 = 問一題(題)
    return str(果['答']) if 果['判'] == '答' and re.fullmatch('\\d+', str(果['答'])) else ''

def 先算(題: str, 問一題) -> str:
    import 題文正規
    from 一次拿幾成 import _成, _寫, 不是幾成, 只是說樣子
    from 比例的說法 import _寫成數字
    from 整體的幾成 import 身和問
    if not _成.search(_寫成數字(題)):
        return ''
    前們, 問 = 身和問(題)
    句們 = [*前們, 問]
    if not 2 <= len(句們) <= 5 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    原問 = 題文正規.切句(題)[-1]
    問 = (('' if re.search('\\d|\\b(?:third|quarter|half|fifth)', 原問) else 原問 + ' ') + 問).lower()
    if re.search('\\d|%|\\bpercent|\\bfraction\\b', 問) or not re.search('\\b(?:remain(?:s|ed|ing)?|left|still|un[a-z]+(?:ed|old)|final (?:number|count|size|total)|neither|stay(?:s|ed)?|continue[sd]?)\\b', 問):
        return ''
    if re.search('\\b(?:not|more|fewer|reject\\w*|withdr\\w+|remov\\w+|eliminat\\w+|leave)\\b', re.sub('\\bneither\\b.*\\bnor\\b.*', '', 問)):
        return ''
    import 句子成分
    if len({w for w in re.findall('\\b[A-Z][a-z]+\\b', 題) if 句子成分.是人名(w)}) > 1:
        return ''
    身 = _寫成數字(' '.join(句們[:-1]))
    身 = re.sub('\\b1 (?:out of|in) (?:every )?2\\b', 'half of', re.sub(',? (?:1|one) (?:per|for each) [a-z]+(?=[,.])', '', 身))
    身 = re.sub('(?i)\\b(?:the )?(?:first|second|next|third|1st|2nd) (stage|round|step|phase)\\b', '\\1', 身)
    身 = re.sub('(\\d+ [a-z]+) (?:have |had )?(?:joined|entered|signed up for|enrolled in|arrived at) ', '\\1 were in ', 身)
    if _不碰.search(身) or 不是幾成(re.sub('\\bto (?=(?:only |just )?\\d+(?:%|/))', 'by ', 身)):
        return ''
    成們 = list(_成.finditer(身))
    剩文 = _成.sub(lambda m: '#' * len(m[0]), 身)
    數 = list(re.finditer('(?<![\\w.])\\d+(?![\\w%])', 剩文))
    if len(數) != 1 or not 2 <= len(成們) <= 3 or 數[0].start() > 成們[-1].start():
        return ''
    界 = [0]
    for a, b in zip(成們, 成們[1:]):
        中 = 身[a.end():b.start()]
        切 = [m.end() for m in re.finditer('[.;] |, (?:and |then |and then )?| (?:and|then) ', 中)]
        if not 切:
            return ''
        界.append(a.end() + (切[0] if len(切) == 1 else next((c for c in 切 if _剩的.search(中[c:])), 切[0])))
    界.append(len(身))
    n, 前向, 末 = (數[0][0], '', '')
    for i, m in enumerate(成們):
        段 = 身[界[i]:界[i + 1]]
        if i == 0 and re.match('(?:After|When|Once) ', 身):
            段 = 段.split(', ')[0]
        向 = _向(段[:m.start() - 界[i]] + ' # ' + 段[m.end() - 界[i]:])
        if not 向 and i and re.match('(?:then )?by $', 段[:m.start() - 界[i]]):
            向 = 前向
        縮 = re.search('\\b(?:by|to) (?:only |just )?$', 身[:m.start()]) is not None
        if re.search('\\bto (?:only |just )?$', 身[:m.start()]):
            向 = '留'
        if 向 == '少' and 只是說樣子(m[0] + 段[m.end() - 界[i]:]):
            return ''
        if not 向 or (i and (not (_剩的.search(段) or 縮))) or (not i and _剩的.search(re.sub('\\bleft?\\b', '', 段))) or re.search('\\b(?:whole|entire|all)\\b', 段):
            return ''
        if 向 == '少':
            末 = f'Tom has {n} marbles. He gives away {_寫(m)} of the marbles. How many marbles does he have left?'
        else:
            末 = f'There are {n} marbles in a bag. {_寫(m)} of the marbles are red. How many marbles are red?'
        前向 = 向
        if i < len(成們) - 1 and (not (n := _幾(問一題, 末))):
            return ''
    if 'neither' in 問 and 末.endswith('have left?'):
        return f'There are {n} marbles in a bag. {_寫(成們[-1])} of the marbles are red. How many marbles are not red?'
    return 末
