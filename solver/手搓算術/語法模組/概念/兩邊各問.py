# -*- coding: utf-8 -*-
import re
import 文法部件
import 題文正規
_助 = '(?:do|does|did|is|are|was|were|has|have|had|will|would|can|could)'
_問頭 = re.compile('(?i)^(?P<前>.*?\\b)?(?P<何>how (?:many|much)) (?P<向>more|fewer|less) (?P<身>.+)\\?$')

def _剖(句: str):
    return 文法部件.剖(句)

def _換主詞(問: str, 新: str) -> str:
    if (m := re.fullmatch('(How (?:many|much) .+? (?:does|do|did) )(?:[A-Z]\\w*(?: [A-Z0-9]\\w*)?|(?:the|his|her|their) [a-z]+(?: [a-z]+)?)( [a-z]+\\?)', 問)):
        return m[1] + 新 + m[2]
    文 = _剖(問)
    根 = next((t for t in 文 if t.dep_ == 'ROOT'))
    主 = next((t for t in 根.children if t.dep_ == 'nsubj' and (not any((c.lower_ in ('how', 'many', 'much') for c in t.subtree)))), None)
    if 主 is None or 主.lower_ == 'there':
        return ''
    頭, 尾 = (min((t.idx for t in 主.subtree)), max((t.idx + len(t.text) for t in 主.subtree)))
    return 問[:頭] + 新 + 問[尾:]

def _是誰(名: str, 問: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    文 = _剖(問)
    根 = next((t for t in 文 if t.dep_ == 'ROOT'))
    主 = next((t for t in 根.children if t.dep_ == 'nsubj' and (not any((c.lower_ in ('how', 'many', 'much') for c in t.subtree)))), None)
    if 主 is None or 主.lower_ == 'there':
        return False
    if re.fullmatch('(?i)he|she|they|we|I|it|you|him|her|them', 名):
        return True
    種 = lambda 句: {d.get('型別') for d in 語.取欄(接基本行.基本行(句), '詞')}
    我 = 種(f'{名[0].upper()}{名[1:]} has it.')
    return bool(我 & 種(f"{' '.join((t.text for t in 主.subtree))} has it.")) or (主.pos_ == 'PRON' and bool(我) and (我 <= {'人', '一群人', '動物', '組織'})) or (主.text[0].isupper() and 名[0].isupper())

def _換受詞(前: str, 後: str) -> str:
    import 詞形
    是動 = lambda w: bool(詞形.查動詞(w))
    m = re.fullmatch('(?P<物>(?:[a-z-]+ )*?[a-z-]+) (?P<動>[a-z]+)(?P<受>(?: .+)?)', 前)
    while m and (not (是動(m['動']) and 詞形.單(m['物'].split()[-1]) != m['物'].split()[-1])) and m['受']:
        m = re.fullmatch(f"(?P<物>{re.escape(m['物'])} {m['動']}) (?P<動>[a-z]+)(?P<受>(?: .+)?)", 前)
    if not m or not 是動(m['動']) or 詞形.單(m['物'].split()[-1]) == m['物'].split()[-1] or re.search('\\b(?:more|fewer|less|and|or)\\b', 前 + ' ' + 後):
        return ''
    if not m['受']:
        return f"{m['物']} {後}" if 是動(後.split()[0]) else ''
    if 是動(後.split()[0]) and ' ' in 後 and 詞形.動詞還原(後.split()[0]) and 詞形.動詞還原(m['動']) and (詞形.動詞還原(後.split()[0])[1] == 詞形.動詞還原(m['動'])[1]) and (not 後.endswith('s')):
        return f"{m['物']} {後}"
    if not re.fullmatch('(?:(?:the|a|an|his|her|their) )?(?:[a-z-]+ ){0,2}[A-Za-z-]+', 後):
        return ''
    介 = re.match('(?P<頭>(?: .*?)? (?:to|for|in|on|at|from|with|by)) ', m['受'])
    return f"{m['物']} {m['動']}{(介['頭'] if 介 else '')} {後}"

def 拆問(題: str) -> tuple:
    import 圍鋪的說法
    if (兩題 := 圍鋪的說法.拆減(題)):
        return 兩題
    import 還要的
    if (兩題 := 還要的.拆減(題)):
        return 兩題
    from 概念 import 一筆錢
    if ' than ' not in 題:
        題 = 一筆錢.照題(題)
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    if (倒 := re.match('(?P<誰>(?:The |A )?[A-Za-z]+(?: [A-Za-z0-9]+)*?) (?P<有>has|have) how many (?P<向>more|fewer) (?P<物>[a-z ]+?) than (?P<乙>.+)\\?$', 問)):
        問 = f"How many {倒['向']} {倒['物']} {('does' if 倒['有'] == 'has' else 'do')} {倒['誰']} have than {倒['乙']}?"
    if (件 := re.search(' (?P<件>if [^,?]+)\\?$', 問)):
        問 = f"I{件['件'][1:]}, {問[0].lower()}{問[1:件.start()]}?"
    m = _問頭.match(問)
    if not m or 問.count(' than ') != 1 or ' than ' not in m['身']:
        return ()
    前, 後 = (x.strip() for x in m['身'].split(' than '))
    前 = re.sub(' more$', '', 前)
    何, 頭 = (m['何'], m['前'] or '')
    if (的 := re.match('((?:[a-z-]+ )?[a-z-]+ of )[a-z]', 前)) and (not re.match('(?:[a-z-]+ ){1,3}of ', 後)) and (not re.match('(?:the |a |an )?[A-Z]|(?:in|on|at|from|to|for|he|she|they|his|her|my) ', 後 + ' ')):
        後 = 的[1] + 後
        問 = 問.replace(' than ', ' than ' + 的[1])
    if not 後 or re.match('\\d', 後):
        return ()
    文 = _剖(問)
    比 = next((t for t in 文 if t.lower_ == 'than'), None)
    if 比 is not None and 比.i + 1 < len(文) and (文[比.i + 1].tag_ in ('VBN', 'VBD')):
        return ()
    一段 = next((c for c in 文.noun_chunks if 比 is not None and c.start == 比.i + 1), None)
    物尾 = re.match(f'(?P<物>(?:[a-z-]+ )*?[a-z-]+)(?P<尾> {_助}\\b.*)', 後)
    if 物尾 is None and 一段 is not None and (' of ' not in 後) and (後 != 一段.text):
        物尾 = re.match(f'(?P<物>{re.escape(一段.text)})(?P<尾> .+)', 後)
    花 = re.fullmatch('(?P<頭>.+ spen[dt]) (?P<做>[a-z]+ing\\b.*)', 前)
    if 花 and re.match('[a-z]+ing\\b', 後):
        兩 = (f'{何} {前}?', f"{何} {花['頭']} {後}?")
    elif 物尾 and re.fullmatch('(?:[a-z-]+ ){0,3}[a-z-]+', 前) and (not re.search(f'\\b{_助}\\b', 前)):
        兩 = (f"{何} {前}{物尾['尾']}?", f"{何} {物尾['物']}{物尾['尾']}?")
    else:
        甲 = f'{何} {前}?'
        首 = 後.split()[0].lower()
        位 = [x.start() for x in re.finditer(f'(?i)(?<!\\S){re.escape(首)}(?!\\S)', 前)]
        介 = re.search(' (?:in|on|at|from|to|for|during|after|before|this|last) .+$', 後)
        誰 = re.sub(' (?:did|does|do|has|had|have|is|was|were|are)$', '', 後[:介.start()] if 介 else 後)
        if 位 and (not 後[0].isupper()) and (首 not in ('the', 'a', 'an', 'his', 'her', 'their')):
            兩 = (甲, f'{何} {前[:位[-1]]}{後}?')
        elif _是誰(誰, 甲):
            尾 = 介[0] if 介 and 介[0] not in 甲 else ''
            乙 = _換主詞(甲, 誰)
            兩 = (甲[:-1] + 尾 + '?', 乙[:-1] + 尾 + '?') if 乙 else ()
        elif re.fullmatch('(?:[a-z-]+ )*[a-z-]+', 後) and (物 := re.match(f'((?:[a-z-]+ )*?[a-z-]+) (?={_助}\\b)', 前)):
            兩 = (甲, f'{何} {後}{前[len(物[1]):]}?')
        elif (乙 := _換受詞(前, 後)):
            兩 = (甲, f'{何} {乙}?')
        else:
            兩 = ()
    if len(兩) != 2 or 兩[0] == 兩[1]:
        return ()
    兩 = [f'{頭}{q}' if 頭 else q[0].upper() + q[1:] for q in 兩]
    if m['向'].lower() != 'more':
        兩.reverse()
    return tuple((' '.join([*身, q]) for q in 兩))
_幾個 = '(?:\\d[\\d,]*|[a-z]+(?:-[a-z]+)?)'
_兩個誰 = re.compile(f"^(?P<誰>(?:The|A|An|One|Another|His|Her|Their|My) [a-z ]+?|[A-Z][\\w']*(?: [A-Z0-9]\\w*)?) (?P<動>[a-z]+) (?P<後>{_幾個} [a-z].*)\\.$")
_問差 = (re.compile("(?i)^(?:what(?: is|'s)|[a-z]+(?: out)?) the difference (?:between|in) the (?:numbers?|amounts?) of (?P<物>[a-z ]+?)(?: (?P<的>(?:that )?(?:they|the two [a-z]+) [a-z]+|[a-z]+ed|sold|made|won|built|bought|between them|of the two [a-z]+))?[?.]$"), re.compile("^What is the difference between [A-Z]\\w*'s (?P<物>[a-z ]+?) and [A-Z]\\w*'s(?: (?P=物))?\\?$"), re.compile('(?i)^by how many (?P<物>[a-z ]+?) do (?:they|the (?:two )?[a-z]+) differ\\?$'), re.compile('(?i)^(?:which|who) (?:[a-z]+ )??(?:has|have|had|holds|contains|sold|sells|made|makes|got|gets|bought|collected|earned|won) (?:more|fewer) (?P<物>[a-z ]+?),? and (?:by )?how many(?: more| fewer)?\\?$'), re.compile('(?i)^how many (?:more|fewer) (?P<物>[a-z ]+?) (?:does|do|did|is|are) (?:in |on )?one (?:[a-z]+ )?(?:have |hold |contain |of them have )?than (?:in |on )?the other(?: [a-z]+)?\\?$'))

def 兩個誰(題: str) -> list:
    *身, _ = 題文正規.切句(題.strip()) or ['']
    段們 = [x for s in 身 for x in re.split(',? (?:while|and|but) (?=(?:the |a |an |another |one |[A-Z]))', s.rstrip('.')) if x]
    return [k for x in 段們 if (k := _兩個誰.match(x[0].upper() + x[1:] + '.'))]
_子句 = '(?P<誰%d>he|she|they|it|[A-Z][a-z]+|the [a-z]+) (?:(?P<有%d>has|have|had)(?: (?P<樣%d>[a-z]+))?|(?P<動%d>[a-z]+))(?P<後%d>(?: (?:in|on|at|from|after|before|for|to) [^,?]+?)?)'
_兩個數目 = re.compile(f"What(?: is|'s| was) the difference (?:between|in) the number of (?P<物>[a-z]+(?: [a-z]+)?) (?:that )?{_子句 % (1, 1, 1, 1, 1)} and (?:the number (?:of (?P<物乙>[a-z]+(?: [a-z]+)?) )?|what )(?:that )?{_子句 % (2, 2, 2, 2, 2)}\\?")

def _問這個數目(m, 物: str, k: int) -> str:
    import 詞形
    誰, 有, 樣, 動, 後 = (m[f'{x}{k}'] or '' for x in ('誰', '有', '樣', '動', '後'))
    if 動:
        原 = 詞形.動詞原形(動)
        return f"How many {物} {('did' if 原 != 動 and (not 動.endswith('s')) else 'do' if 原 == 動 else 'does')} {誰} {原}{後}?" if 原 else ''
    if 樣 and 樣 != 'left':
        原 = 詞形.動詞原形(樣)
        return f'How many {物} did {誰} {原}{後}?' if 原 and 原 != 樣 else ''
    return f"How many {物} {('did' if 有 == 'had' and (not 樣) else 'do' if 有 == 'have' else 'does')} {誰} have{(' left' if 樣 else '')}{後}?"

def 兩個差(題: str) -> tuple:
    import 詞形
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    if 身 and (兩 := _兩個數目.fullmatch(問)):
        if {bool(兩['有1'] and (not 兩['樣1'])), bool(兩['有2'] and (not 兩['樣2']))} == {True, False}:
            return ()
        問們 = [_問這個數目(兩, 物, k) for k, 物 in ((1, 兩['物']), (2, 兩['物乙'] or 兩['物']))]
        return tuple((' '.join([*身, q]) for q in 問們)) if all(問們) and 問們[0] != 問們[1] else ()
    m = next((m for 式 in _問差 if (m := 式.match(問))), None)
    if not m:
        return ()
    誰們 = 兩個誰(題)
    根們 = {詞形.動詞原形(k['動']) for k in 誰們}
    if len(誰們) != 2 or len(根們) != 1 or None in 根們 or (誰們[0]['誰'] == 誰們[1]['誰']) or (not all((re.search(f"\\b{re.escape(詞形.單(m['物'].split()[-1]))}", k['後']) for k in 誰們))):
        return ()
    if (的 := (m.groupdict().get('的') or '').split()) and 的[0] not in ('between', 'of') and ((詞形.動詞原形(的[-1]) or 的[-1]) not in 根們):
        return ()
    叫 = lambda k: re.sub('^(?:A|An|One) ', 'The ', k['誰']) if not k['誰'].startswith('Another') else ''
    出 = []
    for k in 誰們:
        過去 = k['動'] != 根們 and 詞形.動詞原形(k['動']) != k['動'] and (not k['動'].endswith('s'))
        誰 = 叫(k)
        if not 誰:
            return ()
        誰 = 誰[0].lower() + 誰[1:] if 誰.split()[0] in ('The', 'His', 'Her', 'Their', 'My') else 誰
        出.append(' '.join([*身, f"How many {m['物']} {('did' if 過去 else 'does')} {誰} {next(iter(根們))}?"]))
    return tuple(出)

def 拆合(題: str) -> tuple:
    import 圍鋪的說法
    if (兩題 := 圍鋪的說法.拆合(題)):
        return 兩題
    import 幾個配幾個
    題 = 幾個配幾個.分帳單(題.strip())
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    筆 = [re.fullmatch('(?P<誰>.+?) \\d+(?:\\.\\d+)? (?P<尾>dollars [a-z]+)\\.', 句) for 句 in 身]
    if len(身) == 2 and all(筆) and (len({(x['誰'], x['尾']) for x in 筆}) == 1) and re.match('(?i)how (?:much|many dollars)\\b.* each ', 問):
        return tuple((f'{句} {問}' for 句 in 身))
    m = re.match(f'How many (?P<甲>[a-z -]+?) and (?P<乙>[a-z -]+?) (?P<尾>{_助}\\b[^?]*)\\?$', 問)
    if not m or not 身:
        return ()
    甲, 乙 = (m['甲'], m['乙'])
    if ' of ' in 甲 and ' of ' not in 乙:
        乙 = 甲[:甲.index(' of ') + 4] + 乙
    elif ' ' in 乙 and 文法部件.型別(甲.split()[-1]) == ():
        甲 = f'{甲} {乙.split()[-1]}'
    elif 甲.split()[-1] != 乙.split()[-1] and (not 甲.endswith('s')):
        甲 = f'{甲} {乙.split()[-1]}'
    前 = ' '.join(身).lower()
    if 甲 == 乙 or any((not re.search(f'\\d (?:[a-z]+ )?{re.escape(x)}\\b', 前) for x in (甲, 乙))) or 甲.endswith(' ' + 乙) or 乙.endswith(' ' + 甲):
        return ()
    尾 = re.sub(',? (?:altogether|in all|in total|together|combined)$', '', m['尾'])
    return tuple((' '.join([*身, f'How many {x} {尾}?']) for x in (甲, 乙)))
