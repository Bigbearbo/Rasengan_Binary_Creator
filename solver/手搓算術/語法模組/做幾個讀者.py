# -*- coding: utf-8 -*-
import re
import 文法部件
import 骨架
from 持有讀者 import _不懂, _主
from 讀者寫行 import 一句
_別人的 = re.compile("(?i)\\b(?:each|every|per|than|times|twice|half|as (?:many|much)|if|when|while|before|after|until|not|never|no|will|would|can|could|should|must|might|to|hours?|minutes?|seconds?|days?|weeks?|months?|years?|more|fewer|less|another|other|others|rest|of the|of his|of her|of their|of them)\\b|n't|[$%]")
_給誰看 = '(?:[A-Z][a-z]+|him|her|them|(?:his|her|their|the|a) (?:[a-z]+ ){0,2}?[a-z]+)'
_哪一堆前 = ' of(?: (?:his|her|its|the|these|those)(?= [a-z])|(?= them\\b))'
_合計 = 'in total|in all|altogether'

def _給誰看的(句: str):
    return re.search(f'(?<=[a-z]) to (?P<誰>{_給誰看})(?=\\.?$)', 句) or re.match('(?:\\S+ ){1,3}?[a-z]+(?:ed|s)(?P<誰> (?:[A-Z][a-z]+|him|her|them))(?= \\d)', 句)

def 讀(句: str) -> list:
    看的人 = _給誰看的(句)
    旁 = 句[:看的人.start()] + 句[看的人.end():] if 看的人 and 看的人[0].startswith(' to ') else 句
    if _別人的.search(re.sub(f'(?<=\\d){_哪一堆前}', '', 旁)) or re.search('\\bmay\\b', 句) or (' and ' in 句 and (not re.search('\\d[^,]* and \\d', 句))):
        return []
    import 時間速度讀者
    if 時間速度讀者.讀(句):
        return []
    筆 = 一句(句, '做幾個讀者')
    數 = {d.位: d for d in 筆.數 if d.值 is not None}
    if not 數 or len(數) != len(筆.數):
        return []
    問 = any((d.值 == 'x' for d in 數.values()))
    文 = [t for t in 骨架._剖(re.sub('\\bx\\b', '7', 句)) if not t.is_punct]
    動 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    if 動 is None or 動.pos_ != 'VERB' or any((c.dep_ in ('aux', 'auxpass', 'neg', 'xcomp', 'ccomp', 'advcl', 'conj', 'prt', *(() if 看的人 else ('dative',))) for c in 動.children)):
        return []
    主 = next((c for c in 動.children if c.dep_ == 'nsubj'), None)
    受 = next((c for c in 動.children if c.dep_ == 'dobj'), None)
    原 = 骨架._原形(動)
    if 主 is None or 受 is None or 受.i < 動.i or (主.text.lower() in ('they', 'we', 'i', 'you', 'who', 'which', 'that')) or (文法部件.動向(原) != '不動'):
        return []
    主起, 主迄 = (min((t.idx for t in 主.subtree)), max((t.idx + len(t.text) for t in 主.subtree)))
    頭 = 句[:主起]
    if 主迄 >= 動.idx or not re.fullmatch('(?i)(?:(?:then|later|also|first|next|today|yesterday|on [A-Z][a-z]+|in the [a-z]+|at the [a-z]+),? )?', 頭):
        return []
    中 = 句[主迄:動.idx]
    if not re.fullmatch(' (?:(?:also|then|only|just|already) )?', 中):
        return []
    件, i = ([], 動.idx + len(動.text))
    if 看的人 and 看的人.start('誰') == i:
        i = 看的人.end('誰')
        筆.用到('對誰', 看的人.start('誰'), i)
    while (m := re.compile('(?:,? and |, | )(?:only |just |exactly )?').match(句, i)):
        d = 數.get(m.end())
        堆 = d and re.compile(_哪一堆前).match(句, d.位 + len(d.字))
        物 = d and re.compile('(?: (?!(?:in|on|at|by|to|from|with|for|during|and|yesterday|today|altogether|together|total|again|later|afterwards)\\b)[a-z]+(?:-[a-z]+)*){1,4}').match(句, 堆.end() if 堆 else d.位 + len(d.字))
        if not 物:
            break
        if 堆:
            筆.用到('哪一堆', 堆.start(), 堆.end())
        件.append((d, 筆.名(物.start() + 1, 物.end())))
        i = 物.end()
    from 事實_做量 import _單位
    if len(件) != len(數) or any((_單位(物.字.replace(' ', '·'))[0] in ('長', '時') or re.match('(?i)(?:square|cubic) ', 物.字) for _, 物 in 件)):
        return []
    尾 = 句[i:].rstrip(' .')
    if 看的人 and 看的人.start() == i:
        筆.用到('對誰', i, 看的人.end())
        i, 尾 = (看的人.end(), '')
    合 = re.fullmatch(f' (?:{_合計})', 尾)
    from 讀者寫行 import 字表
    那天 = 問 and (not 頭) and (m := re.fullmatch(' (?:on|in) ([A-Z][a-z]+)', 尾)) and (m[1].lower() in 字表()['哪天的字'])
    if 尾 and (not 合) and (not 那天) and (問 or 頭 or re.search('\\d', 尾) or (not re.match(',? (?:in|on|at|during|by|from|with|for|yesterday|today|this|last)\\b', 尾))):
        return []
    if 頭 and 問:
        return []
    try:
        誰 = _主(筆, 主起, 主迄)
    except _不懂:
        return []
    動名 = 筆.名(動.idx, 動.idx + len(動.text))
    筆.用到('時候', 0, 主起)
    筆.用到('時候', 主迄, 動.idx)
    筆.用到('合計' if 合 else '時間地點', i, i + len(尾))
    for d, 物 in 件:
        筆.寫('做量', 誰, 動名.字, 物.字.replace(' ', '·'), d, 角色='做·不動' + ('·合計' if 合 else '') + (f"·地{看的人['誰'].split()[-1]}" if 看的人 else ''), 依=(動名, 物))
    return 筆.行們
讀.__name__ = '做幾個讀者'
