# -*- coding: utf-8 -*-
import re
import 文法部件
import 題文正規
_助 = '(?:do|does|did|is|are|was|were|has|have|had|will|would|can|could)'
_問頭 = re.compile('(?i)^(?P<前>.*?\\b)?(?P<何>how (?:many|much)) (?P<向>more|fewer|less) (?P<身>.+)\\?$')

def _剖(句: str):
    return 文法部件.剖(句)

def _換主詞(問: str, 新: str) -> str:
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

def 拆問(題: str) -> tuple:
    import 圍鋪的說法
    if (兩題 := 圍鋪的說法.拆減(題)):
        return 兩題
    import 還要的
    if (兩題 := 還要的.拆減(題)):
        return 兩題
    *身, 問 = 題文正規.切句(題.strip()) or ['']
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
    if 物尾 and re.fullmatch('(?:[a-z-]+ ){0,3}[a-z-]+', 前) and (not re.search(f'\\b{_助}\\b', 前)):
        兩 = (f"{何} {前}{物尾['尾']}?", f"{何} {物尾['物']}{物尾['尾']}?")
    else:
        甲 = f'{何} {前}?'
        首 = 後.split()[0].lower()
        位 = [x.start() for x in re.finditer(f'(?i)(?<!\\S){re.escape(首)}(?!\\S)', 前)]
        介 = re.search(' (?:in|on|at|from|to|for|during|after|before|this|last) .+$', 後)
        誰 = re.sub(' (?:did|does|do|has|had|have|is|was|were|are)$', '', 後[:介.start()] if 介 else 後)
        if 位 and 首 not in ('the', 'a', 'an', 'his', 'her', 'their'):
            兩 = (甲, f'{何} {前[:位[-1]]}{後}?')
        elif _是誰(誰, 甲):
            尾 = 介[0] if 介 and 介[0] not in 甲 else ''
            乙 = _換主詞(甲, 誰)
            兩 = (甲[:-1] + 尾 + '?', 乙[:-1] + 尾 + '?') if 乙 else ()
        elif re.fullmatch('(?:[a-z-]+ )*[a-z-]+', 後) and (物 := re.match(f'((?:[a-z-]+ )*?[a-z-]+) (?={_助}\\b)', 前)):
            兩 = (甲, f'{何} {後}{前[len(物[1]):]}?')
        else:
            兩 = ()
    if len(兩) != 2 or 兩[0] == 兩[1]:
        return ()
    兩 = [f'{頭}{q}' if 頭 else q[0].upper() + q[1:] for q in 兩]
    if m['向'].lower() != 'more':
        兩.reverse()
    return tuple((' '.join([*身, q]) for q in 兩))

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
