# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本.查 import 字式, 用處的字
_每 = f"(?:{字式('每一個')})"
_介紹 = (re.compile(f'^(?i:{_每}) (?P<盒>[a-z]+) (?:has|had|contains|contained|holds|held|includes|included) (?P<幾>[\\w-]+) (?P<態>[a-z]+(?: [a-z]+)?) (?P<物>[a-z]+)\\.$'), re.compile(f'^(?:(?i:in|inside) {_每} (?P<盒前>[a-z]+),? )?(?P<幾>[\\w-]+) (?P<物>[a-z]+)(?: (?:in|on|at|from|inside|of) {_每} (?P<盒>[a-z]+))? (?:is|are|was|were) (?P<態>[a-z]+)\\.$'), re.compile('^(?P<幾>[\\w-]+) of (?:them|the (?P<物>[a-z]+)) (?:is|are|was|were) (?P<態>[a-z]+)\\.$'), re.compile(f"^(?:There (?:are|were)|[A-Z][a-z]+ (?:has|had)|(?:The|A|An) [a-z]+ (?:has|had|contains|contained)) (?P<幾>[\\w-]+) (?P<態>[a-z]+(?: [a-z]+)?) (?P<物>[a-z]+)(?: (?:{字式('合起來')}|in all|in total))?\\.$"))

def _拿走的(句: str) -> tuple:
    import 概念.動作 as 動作
    from 詞形 import 動詞原形
    那幾個 = '(?P<群>(?:[Aa]ll (?:of )?)?[Tt]he (?P<態>[a-z]+(?: [a-z]+)??) (?P<物>[a-z]+))'
    for 式, 被 in ((f'{那幾個}(?: (?:are|were|have been|had been) (?P<動>[a-z]+)| (?P<動二>[a-z]+)(?! (?:are|were|have|had)\\b))(?P<尾>(?: [A-Za-z]+)*)\\.?', True), (f'(?:[A-Z][a-z]+|(?:The|A|An) [a-z]+) (?P<動>[a-z]+)(?: (?:away|out|off))? {那幾個}(?P<尾>(?: [A-Za-z]+)*)\\.?', False)):
        if (m := re.fullmatch(式, 句)) and (原 := 動詞原形(m['動'] or m.groupdict().get('動二') or '')) and (看 := 動作.看(原)) and (看.哪種 in ('用掉', '用錢換出去', '交出去', '移動', '拿到')):
            return (m, 被)
    return ()

def 換(描述們: list, 問: str) -> tuple:
    from 概念.每一個裡面壞幾個 import 字_另外
    import 載入
    from 常識.集合 import 換掉了嗎
    from 詞形 import 單
    from 讀者寫行 import 數們
    原來 = (描述們, 問)
    假 = re.match('^If (?P<話>[^,\\d]+), (?P<問>how many .+)$', 問)
    句們 = [*描述們, 假['話'][0].upper() + 假['話'][1:] + '.'] if 假 else list(描述們)
    中 = [(i, *果) for i, s in enumerate(句們) if not 數們(s) and (果 := _拿走的(s))]
    if len(中) != 1:
        return 原來
    i, 走, 被 = 中[0]
    態, 代 = (走['態'], 走['物'] in 載入.表('移轉讀者.json')['物代'])
    介 = [(k, m) for k, s in enumerate(句們[:i]) for 式 in _介紹 if (m := 式.match(s)) and m['態'] == 態]
    來 = [] if 介 else [(k, m) for k, s in enumerate(句們[:i]) if len(數們(s)) == 1 and (m := re.search(f'\\b(?P<幾>[\\w-]+) {re.escape(態)} (?P<物>[a-z]+)\\b', s))]
    if set(re.findall('[a-z]+', 問.lower())) & 用處的字('一開始') or len(介 or 來) != 1 or set(態.split()) & (字_另外() | 用處的字('收場時還在的')):
        return 原來
    k, m = (介 or 來)[0]
    欄 = m.groupdict()
    物 = 欄['物'] or (走['物'] if not 代 else '')
    幾 = next((d.字 for d in 數們(句們[k]) if d.字.lower() == m['幾'].lower()), None)
    一共 = [s for j, s in enumerate(句們[:i]) if j != k and any(((w := re.search(f'\\b{re.escape(d.字)} ([a-z]+)\\b', s)) and 單(w[1]) == 單(物) for d in 數們(s)))]
    別處 = [s for j, s in enumerate([*描述們, 假['問'] if 假 else 問]) if j not in (i, k) and re.search(f'\\b{re.escape(態)}\\b', s)]
    if not 物 or 幾 is None or 換掉了嗎(態.split()[-1], 單(物)) is not False or (not (代 or 單(走['物']) == 單(物))) or (not 一共) or 別處 or (not (問的 := re.match('(?i)how many (?:(?P<物>[a-z]+) )?(?:is|are|was|were|do|does|did|will|[a-z]+)\\b(?P<後>.*)\\?$', 假['問'] if 假 else 問))) or (問的['物'] and 單(問的['物']) not in (單(物), 'are')):
        return 原來
    盒 = 欄.get('盒') or 欄.get('盒前')
    if 盒 and 被 and 介 and (not 假) and (問 == f"How many {走['物']}{走.string[走.end('群'):].rstrip('.')}?"):
        return ([s for j, s in enumerate(句們) if j != i], f"How many {態} {走['物']} are there in all?")
    新群 = f'{幾} {物}' + (f' from each {盒}' if 盒 else '')
    尾 = re.sub(f'^ from (?:the|all|{_每}) .+$', '', 走['尾']) if 盒 else 走['尾']
    動 = 走.string[走.end('群'):走.start('尾')]
    if 被 and 物 == 單(物):
        動 = re.sub('^ (are|were)\\b', lambda x: {'are': ' is', 'were': ' was'}[x[1]], 動)
    新句 = 走.string[:走.start('群')] + 新群 + 動 + 尾 + '.'
    句們[i] = 新句[0].upper() + 新句[1:]
    if 假:
        問 = f"If {句們.pop()[:-1]}, {假['問']}"
    return ([s for j, s in enumerate(句們) if not (介 and j == k)], 問)
_不見了 = 'missing|absent|gone|lost|taken (?:out|away)|removed'
_少了 = re.compile(f'(?i)^(?P<幾>[\\w-]+) (?P<物>[a-z]+) (?:per|(?:in|on|from|of) {_每}) (?P<盒>[a-z]+) (?:is|are|was|were) (?:{_不見了})$')
_每盒有 = re.compile(f'(?i)^{_每} of (?:the )?(?P<n>[\\w-]+) (?P<盒們>[a-z]+) (?:originally |usually )?(?:has|had|holds|held|contains|contained) (?P<裝>[\\w-]+) (?P<物>[a-z]+)$')
_還在 = re.compile('(?i)^how many(?: (?P<物>[a-z]+))? (?:are (?:left|present|there|still (?:in|on|at) the [a-z]+|in the [a-z]+)(?: in all| in total)?|remain|attend|attended|showed up|come|came)\\?$')

def 每個少幾個(描述們: list, 問: str) -> tuple:
    from 詞形 import 單
    原來 = (描述們, 問)
    後 = re.match('^After (?P<話>[^,]+), (?P<問>how many .+)$', 問)
    句們 = [s.rstrip('.') for s in 描述們] + ([後['話']] if 後 else [])
    句們 = [y for s in 句們 for y in re.split(',? (?:but|and) (?=[\\w-]+ [a-z]+ (?:per|in each|on each|from each) [a-z]+ )', s)]
    少 = [(i, m) for i, s in enumerate(句們) if (m := _少了.match(s))]
    有 = [(i, m) for i, s in enumerate(句們) if (m := _每盒有.match(s))]
    問的 = _還在.match(後['問'] if 後 else 問)
    if len(少) != 1 or len(有) != 1 or len(句們) != 2 or (not 問的):
        return 原來
    (_, 甲), (_, 乙) = (少[0], 有[0])
    if 單(甲['物'].lower()) != 單(乙['物'].lower()) or 單(甲['盒'].lower()) != 單(乙['盒們'].lower()) or (問的['物'] and 單(問的['物'].lower()) != 單(乙['物'].lower())):
        return 原來
    一 = 'is' if 甲['物'] == 單(甲['物']) else 'are'
    return ([f"There are {乙['n']} {乙['盒們']} with {乙['裝']} {乙['物']} in each.", f"{甲['幾'][0].upper()}{甲['幾'][1:]} {甲['物']} from each {甲['盒']} {一} removed."], f"How many {乙['物']} are left?")

def 沒說那幾個(描述們: list, 問: str) -> str:
    from 常識.集合 import 換掉了嗎
    from 詞形 import 單
    from 讀者寫行 import 數們
    if set(re.findall('[a-z]+', 問.lower())) & 用處的字('一開始'):
        return ''
    for i, s in enumerate(描述們):
        果 = () if 數們(s) else _拿走的(s)
        if not 果 or not 果[1]:
            continue
        走 = 果[0]
        其他 = ' '.join([*描述們[:i], *描述們[i + 1:], 問]).lower()
        問的 = re.match('(?i)how many ([a-z]+) (?:are|were) (?:there|left)\\b', 問)
        if not 問的 or 單(問的[1]) != 單(走['物']) or 走['物'] == 單(走['物']) or (走['態'].split()[0] in 用處的字('其餘', '全部', '收場時還在的', '原來那些', '指前面那個', '另外的', '又一份', '新來的')):
            continue
        if 換掉了嗎(走['態'].split()[-1], 單(走['物'])) is False and (not any((re.search(f'\\b{re.escape(w)}\\b', 其他) for w in 走['態'].split()))) and any(((w := re.search(f'\\b{re.escape(d.字)} ([a-z]+)\\b', x)) and 單(w[1]) == 單(走['物']) for x in 描述們[:i] for d in 數們(x))):
            return f"拿走的那些 {走['態']} {走['物']} 有幾個，題目沒說"
    return ''
