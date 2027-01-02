# -*- coding: utf-8 -*-
import json
import os
import re
from functools import lru_cache
import 問句點名
import 詞形
import 詞形通用
import 每句出事實 as 主線
import 題文正規
from 基本.查 import 字式, 用處的字
from 概念.重 import 字 as 重的字
占 = '104729'
_表快 = None

def _表() -> dict:
    global _表快
    if _表快 is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '問句還原.json'), encoding='utf-8') as f:
            d = json.load(f)
        _表快 = {k: set(v) if isinstance(v, list) else v for k, v in d.items()}
    return _表快
表 = _表

def _主詞長(詞們: list) -> int:
    d = _表()
    if not 詞們:
        return 0
    if 詞們[0].lower() in d['代名主詞']:
        return 1
    if len(詞們) > 2 and 詞們[0].isdigit() and 詞們[1].islower() and 詞們[1].endswith('s') and (__import__('詞形').動詞原形(詞們[2].lower()) == 詞們[2].lower()):
        return 2
    if 詞們[0].lower() == 'both' and len(詞們) > 1 and (詞們[1].lower() != 'of') and (not 詞們[1].lower().endswith('s')) and (__import__('詞形').動詞原形(詞們[1].lower()) == 詞們[1].lower()):
        return 1
    的 = next((i for i, w in enumerate(詞們[:4]) if w.endswith(("'s", "s'"))), None)
    if 的 is not None and 的 + 1 < len(詞們) and (的 == 0 or 詞們[0].lower() in d['限定詞']):
        return 的 + (_主詞長(['the', *詞們[的 + 1:]]) or 2)
    if 詞們[0].lower() in d['限定詞'] or (詞們[0].lower() == 'one' and {'in', 'per'} & {*詞們}):
        import 文法部件
        走 = lambda w: 文法部件.走動(w.lower())
        import 詞形
        if len(詞們) > 3 and 詞形.動詞原形(詞們[2].lower()) != 詞們[2].lower() and (詞形.動詞原形(詞們[3].lower()) == 詞們[3].lower()):
            return 3
        return 3 if len(詞們) > 3 and (not _動(詞們[2])) and (_動(詞們[3]) or (走(詞們[3]) and (not 走(詞們[2])))) else 2
    n = 0
    while n < len(詞們) and 詞們[n][:1].isupper():
        n += 1
        if n + 1 < len(詞們) and 詞們[n].isdigit() and (__import__('文法部件').主型(詞們[n + 1].lower()) not in ('時間', '度量')):
            n += 1
        if n + 1 < len(詞們) and 詞們[n] == 'and' and 詞們[n + 1][:1].isupper():
            n += 1
    return n

def _動(w: str) -> bool:
    return w.lower() in 主線._方向()

def 動詞形(助: str, 動: str) -> str:
    return _形(助, 動)

def _形(助: str, 動: str) -> str:
    d = _表()
    if 助 == 'did':
        return d['過去例外'].get(動) or 題文正規.過去式(動)
    if 助 == 'does':
        return d['現在例外'].get(動) or next((w for w in __import__('概念詞').詞形(動)[1:] if w.endswith('s')), 動 + 's')
    return 動 if 助 in d['不留的助動詞'] else f'{助} {動}'

def 過去(動: str) -> str:
    return _形('did', 動)

def _單位(字: str, 物: str, 前文: str) -> str:
    d = _表()
    訊 = d['單位資訊'][字]
    if 字 == 'much' and 物 in ('', 'money'):
        有 = [d['錢']]
    else:
        有 = [u for u in 訊.get('單位', []) if re.search(f"(?i)\\b(?:{u}s?|{d['複數例外'].get(u, u)})\\b", 前文)] or [訊.get('預設')]
    return d['複數例外'].get(有[0]) or 有[0] + 's' if len(有) == 1 and 有[0] else ''

def _裝多少的單位(助: str, 後: list, 前文: str, 物: str='東西') -> str:
    import 詞形
    if not (助 in _表()['be'] and 後[:1] == ['in'] or (助 in ('do', 'does', 'did', 'will', 'can', 'could') and 後 and ((詞形.動詞原形(後[-1].lower()) or 後[-1].lower()) in ('get', 'receive', 'hold', 'contain', 'have', 'weigh', 'carry')))):
        return ''
    if re.search('(?i)[$¢€£]|\\b(?:dollars?|cents?|money|costs?|pays?|paid|price|bill|earn(?:s|ed)?)\\b', 前文):
        return ''
    return _單位('much', 物, (前文 := re.sub('\\b[a-z]+-size\\b', '', 前文))) or _單位('much', 物, re.sub(f"(?i)\\b\\d+ {re.escape(後[-1].removesuffix('s'))}s?\\b", '', 前文))

def _寫過的單位(樣: str, 前文: str) -> str:
    有 = {w.lower() for w in re.findall('(?i)' + 樣.format('[a-z]+'), 前文)}
    return max(有, key=len) if len({w.removesuffix('s') for w in 有}) == 1 else ''

def 後半(尾: str) -> str:
    詞們 = 尾.split()
    k = next((i for i, w in enumerate(詞們) if w.lower() in _表()['接子句']), None)
    return '' if k is None else ' '.join(詞們[k:])
_問頭 = '(?:how|what|calculate|find|determine)\\b'
_條件頭 = '(?:if|when|while|suppose|supposing|assuming|given|knowing|considering|because|since|once|until|unless|as)\\b'
_助 = {'do', 'does', 'did', 'will', 'would', 'can', 'could', 'should', 'must', 'is', 'are', 'was', 'were', 'have', 'has', 'had'}

def _多高() -> list:
    return ['long', *(k for k, v in _表()['單位資訊'].items() if v.get('留字') and v['量'] == '長度')]

def 問得到(問: str, 單位: str) -> bool:
    import 單位換算
    字們 = 問.lower().rstrip('?').split()
    if 'cost' in 字們 or 'costs' in 字們 or 單位 not in _表()['單位資訊'].get(字們[1] if len(字們) > 1 and 字們[0] == 'how' else '', {}).get('單位', ()):
        return False
    表上 = 單位換算.單位(單位)
    量 = 表上.dim[:2] if 表上 else ''
    return 量 == '時間' if {'take', 'last', 'takes', 'lasts'} & {*字們} else 量 == '重量' if {'weigh', 'weighs'} & {*字們} else True

def _早就做了(句: str) -> bool:
    import 骨架
    return any((t.dep_ == 'ROOT' and t.tag_ == 'VBN' and any((c.dep_ == 'aux' and c.text.lower() == 'had' for c in t.children)) for t in 骨架._剖(句)))

def _是假如(問句: str, 前文: str) -> bool:
    末句 = re.split('(?<=[.!?]) +', 前文.strip())[-1]
    return bool(re.search('(?i)\\b(?:if|had|were)\\b', 問句) or (re.match("(?:[A-Z][\\w']*|(?:The|His|Her|Their|A|An) [\\w' ]+?) (?:had|were|was)\\b", 末句) and (not _早就做了(末句))))

def _做過的(s: str) -> str:
    import 字義
    import 骨架
    import 詞形
    s = re.sub(f"(?i),? (?:{'|'.join(字義._詞['到現在為止'])})$", '', s)
    from 基本.剖 import _做過了, _過去分詞
    文 = [t for t in 骨架._剖(s + '?')]
    if not 文 or 文[0].text.lower() != 'how':
        return s
    文 = 文[0].doc
    字 = [t.text for t in 文][:-1]
    if (m := re.fullmatch('(?i)(how many .+?) (has|have) ((?:the |his |her |their )?[A-Za-z]+(?: and [A-Za-z]+)?) left', s)):
        return f"{m[1]} {('does' if m[2].lower() == 'has' else 'do')} {m[3]} have left"
    if (i := _做過了(文, 0)) is None:
        return s
    j = next((t.i for t in 文[i + 2:] if t.text[0].islower() and _過去分詞(t.text.lower())), None)
    if j is None or 字[j - 1].lower() == 'been' or 文[j - 1].pos_ == 'DET':
        return s
    return s[:文[i].idx] + 'did' + s[文[i].idx + len(文[i].text):文[j].idx] + (詞形.查動詞(字[j].lower()).get('原形') or 字[j]) + s[文[j].idx + len(字[j]):]

def _自己有幾個(原: str, 前文: str) -> bool:
    import 文法部件
    import 詞形
    return 原 != 'have' and 原 not in 文法部件.字表()['不定詞動詞'] and any((詞形.動詞原形(m[1].lower()) == 原 for m in re.finditer('\\b([A-Za-z]+) \\d+ (?=[a-z])', 前文)))

def 只有一種為了(題: str) -> str:
    if not (m := re.search('(?P<前>[Hh]ow many [^.?!]+? (?:did|do|does) [^.?!]*?\\b(?P<做>[a-z]+))(?P<為> to [a-z]+\\b[^,.?\\d]*)\\?\\s*$', 題)) or not _自己有幾個(m['做'], 題[:m.start()]) or re.search('\\bto (?:the|his|her|their|an?) [a-z]+', 題[:m.start()]):
        return 題
    import 基本
    import 螺旋語 as 語
    問 = 題[m.start():].strip()
    if not any((d['位'] == str(m.start('為') - m.start() + 4) for d in 語.取欄(基本.讀(問), '動'))):
        return 題
    為們 = {x.rstrip(' ') for x in re.findall('\\bto (?!the\\b|his\\b|her\\b|their\\b|a\\b|an\\b|[A-Z])([a-z]+[^,.;?]*)', 題[:m.start()])}
    return 題.replace(m['為'], '') if 為們 == {m['為'].strip()[3:]} else 題

def _換成描述(問句: str, 前文: str) -> str:
    import 問什麼
    if (前 := 前文.strip()) and (新 := 問什麼.照題(f'{前} {問句.strip()}')) != f'{前} {問句.strip()}' and 新.startswith(前):
        問句 = 新[len(前):].strip()
    s = re.sub('\\s*[?.]+\\s*$', '', 問句.strip())
    s = re.sub("(?i)\\bwhat's\\b", 'What is', s)
    s = re.sub("(?<=[a-z])'ll\\b", ' will', re.sub("(?<=[a-z])'ve\\b", ' have', s))
    s = re.sub('(?i),? assuming [^,]+$', '', s)
    尾巴 = ''
    if (m := re.match(f'(?i)(?!{_問頭})(?P<頭>[^,?]+), (?:then )?(?={_問頭})', s)):
        if re.match(f'(?i){_條件頭}', m['頭']):
            return ''
        尾巴, s = (' ' + m['頭'][0].lower() + m['頭'][1:], s[m.end():])
    import 拔問
    if re.search('(?i)\\bwould\\b', s) and _是假如(問句, 前文):
        return None
    if (m := re.fullmatch('(?i:how many times) (?:(?:as|more) (?P<原>[a-z]+)|(?P<更>[a-z]+er)) (?P<是>is|are|was|were) (?P<甲>.+?) (?:as|than) (?P<乙>.+)', s)):
        from 概念.比較 import 原級, 字表
        if (樣 := (m['原'] or 原級(m['更']))) in {**字表()['屬性多'], **字表()['屬性少']}:
            return f"{m['甲'][0].upper()}{m['甲'][1:]} {m['是']} {占} times as {樣} as {m['乙']}{尾巴}."
    if (m := re.fullmatch('(?i:how much) (?P<多少>more|less) (?P<原>expensive|costly) (?P<是>is|are|was|were) (?P<甲>.+?) than (?P<乙>.+)', s)):
        return f"{m['甲'][0].upper()}{m['甲'][1:]} {m['是']} {占} dollars {m['多少']} {m['原']} than {m['乙']}{尾巴}."
    if 拔問.是問(s):
        句 = 拔問.放x(s + '?')
        return re.sub('\\bx\\b', 占, 句[0][:-1], count=1) + 尾巴 + '.' if len(句) == 1 else ''
    單 = ''
    if (m := re.search('(?i),? \\(?in ([a-z]+)\\)?(?:, | (?=(?:do|does|did|will|would|is|are|was|were)\\b)|$)', s)) and re.match('(?i)how (?!many\\b)', s) and (m[1].lower() in _單位們()):
        單, s = (m[1].lower(), (s[:m.start()] + ' ' + s[m.end():]).strip())
    s = re.sub('(?i)\\b(?:will|would) (.{1,40}?) be able to ', 'can \\1 ', s)
    if (m := re.fullmatch('(?i)how much (?:more )?time (?:is|was) (?:there )?(?P<剩>left|remaining)(?P<後>(?: (?:in|on|of|for|until|before) .+)?)', s)):
        們 = {x.lower().rstrip('s') + 's' for x in re.findall('(?i)(?:\\d|\\b[a-z]+)[ -](seconds?|minutes?|hours?|days?|weeks?)\\b', 前文)}
        單 = 單 or (們.pop() if len(們) == 1 else '')
        return f"{占} {單} are left{m['後']}{尾巴}." if 單 else ''
    if (m := re.fullmatch('(?i)how (?:much|many ([a-z]+)) ([a-z]+er) (is|are|was|were) (.+?)(?: than ([^,]+))?', s)):
        from 概念 import 比較
        原, 反 = (比較.原級(m[2].lower()), {'short': '(?:tall|long)', 'narrow': 'wide', 'shallow': 'deep'})
        單 = m[1] or ('years' if 原 in ('old', 'young') else 'dollars' if 原 in ('cheap', 'pricey', 'pricy') else _寫過的單位(f'\\d ({{}}) (?:{反.get(原, 原)}|{反.get(原, 原)}er|{原}er|{原[:-1]}er)\\b' if 原 not in ('heavy', 'light') else 'weigh(?:s|ed)? [\\d.,]+ ({})\\b', 前文))
        return f"{m[4][0].upper() + m[4][1:]} {m[3].lower()} {占} {單} {m[2].lower()}{(f' than {m[5]}' if m[5] else '')}{尾巴}." if 單 else ''
    if (m := re.fullmatch(f"(?i)how (?:many (?P<單>[a-z]+) )?(?P<多>{'|'.join(_多高())}) (?P<是>is|are|was|were) (?P<誰>(?:the|his|her|its|their|this|that) (?:(?!now|at first)[a-z]+ ){{0,2}}(?!now|first|before|originally|initially)[a-z]+|[A-Z][a-z]+|it|he|she)(?P<今> now)?(?P<那時> then| at first| originally| initially| before)?", s)):
        明 = 單 in ('seconds', 'minutes', 'hours', 'days', 'weeks')
        單 = 單 or (m['單'] or _寫過的單位(f"\\d ({{}}) {m['多']}\\b", 前文)).lower()
        if 單 in _單位們() and (明 or m['單'] or m['多'].lower() != 'long') and (明 or m['單'] or m['今'] or m['那時'] or (' ' in m['誰'].partition(' ')[2])):
            return f"{m['誰'][0].upper() + m['誰'][1:]} {m['是'].lower()} {占} {單} {m['多'].lower()}{(m['那時'] or '').replace('originally', 'at first').replace('initially', 'at first').replace('before', 'at first')}{尾巴}."
    if (m := re.fullmatch('(?i)how many (?P<單>[a-z]+) (?P<樣>[a-z]+) (?P<是>is|are|was|were) (?P<誰>(?!there\\b|it that\\b)[^,]+?)(?P<補> (?:(?:for|to|from|at) [^,]+|of [A-Z][a-z]+)|(?<=\\bthey) in [^,]+|(?<=\\bit) in [^,]+)?', s)) and m['單'].lower() in _單位們() and _說差多遠(m['樣'].lower()) and (not re.search('\\b(?:than|if|when)\\b', m['誰'])):
        return f"{m['誰'][0].upper() + m['誰'][1:]} {m['是'].lower()} {占} {m['單']} {m['樣'].lower()}{m['補'] or ''}{尾巴}."
    if (m := re.fullmatch('(?i)how many ([a-z]+) (?:(?:is|are|was|were) (?:it|there)|pass|passed|elapse|elapsed|go by|went by) (?:from (.+?) (?:to|until|till) (.+)|between (.+) and (.+))', s)) and m[1].lower() in _單位們():
        return f'{占} {m[1]} pass from {m[2] or m[4]} to {m[3] or m[5]}.'
    if (m := re.fullmatch('(?i)how many ([a-z]+) (after|before) ((?:the |(?-i:[A-Z]))[a-z]+(?: [a-z]+)?) [a-z]+ (?:did|does|will) ((?:the |(?-i:[A-Z]))[a-z]+(?: [a-z]+)?) [a-z]+', s)) and m[1].lower() in _單位們():
        甲, 乙 = (m[3], m[4]) if m[2].lower() == 'after' else (m[4], m[3])
        return f'{占} {m[1]} pass from {甲} to {乙}.'
    if (m := re.fullmatch('(?i)how many ([a-z]+) (is|are|was|were) (?:it|this|these|those)', s)):
        return f'{占} {m[1]} {m[2].lower()} that{尾巴}.'
    if (m := re.fullmatch('(?i)how much longer (does|did|do|will) (.+?) (take|last)(?: than (.+))?', s)) and (單 := (單 or _寫過的單位(f'\\b{m[3]}(?:s|ed)? (?:about )?[\\d.,]+ ({{}})\\b' if m[3] == 'last' else '\\b(?:takes?|took) [\\d.,]+ ({})\\b', 前文))):
        return f"{m[2][0].upper() + m[2][1:]} {_形(m[1].lower(), m[3].lower())} {占} {單} longer{(f' than {m[4]}' if m[4] else '')}{尾巴}."
    if (m := re.fullmatch("(?i:how much) (?:money )?(is|was) ((?:[A-Z][a-z]+'s|his|her|their|the) (?:[a-z]+ )?([a-z]+))", s)) and '錢' in __import__('文法部件').型別(m[3]) and (單 := (單 or _單位('much', '', 前文))):
        return f'{m[2][0].upper()}{m[2][1:]} {m[1].lower()} {占} {單}{尾巴}.'
    import 骨架
    m = re.match('(?i)^how (\\w+)\\b', s)
    字 = m[1].lower() if m else ''
    if 字 not in _表()['單位資訊']:
        return ''
    if 字 == 'much' and (m := re.match('(?i)how much (?:money )?(do|does|did|will|would) (.+) cost$', s)) and (not re.search('\\b(?:it|to|if|when|that)\\b', m[2])):
        單 = 單 or _單位('much', '', 前文)
        return f"{m[2][0].upper() + m[2][1:]} {('costs' if m[1].lower() == 'does' else 'cost')} {占} {單}{尾巴}." if 單 else ''
    文 = [t for t in 骨架._剖(s + '?') if t.text != '?']
    if 字 in ('many', 'much', 'old') and len((句 := 拔問.放x(s + '?'))) == 1 and (not 句[0].startswith(('x ', 'There '))):
        return re.sub('\\bx\\b', 占, 句[0][:-1], count=1) + 尾巴 + '.'
    助 = next((t for t in 文[2:] if t.text.lower() in _助), None)
    if 助 is None and 字 == 'many' and (not 尾巴) and ((動 := next((t for t in 文 if t.dep_ == 'ROOT'), None)) is not None) and (動.i > 1) and (骨架._原形(動) == 'remain'):
        return f'{占} {_接(文[2:])}.'
    if 助 is None:
        return ''
    動 = 助 if 助.dep_ in ('ROOT', 'ccomp') and 助.pos_ in ('AUX', 'VERB') else 助.head
    if 動 is 助 and 助.text.lower() in ('do', 'does', 'did') and (len((後 := [t for t in 助.children if t.dep_ == 'ccomp' and t.i > 助.i and any((c.dep_ == 'nsubj' and c.i > 助.i for c in t.children))])) == 1):
        動 = 後[0]
    if (有 := next((t for t in 文[助.i + 1:動.i] if t.text.lower() == 'have' and t.i < 動.i), None)):
        if 動.text.lower() in ('left', 'remaining', 'remain'):
            主 = next((c for c in 動.children if c.dep_ in ('nsubj', 'nsubjpass') and 助.i < c.i < 有.i), None)
            if 主 is None and 有.i == 助.i + 2 and 文[助.i + 1].text[0].isupper():
                主 = 文[助.i + 1]
            if 主 is None or min((t.i for t in 主.subtree)) != 助.i + 1:
                return ''
            眾 = 主.tag_ in ('NNS', 'NNPS') or 主.text.lower() in ('they', 'we', 'i', 'you') or any((c.dep_ == 'conj' for c in 主.children))
            return _有剩(文, 助, 主, 有, 眾, 字, 單, 前文) + 尾巴 + '.'
    主 = next((c for c in 動.children if c.dep_ in ('nsubj', 'nsubjpass') and c.i > 助.i), None)
    if 主 is None and 動.i == 助.i + 2 and 文[助.i + 1].text[0].isupper():
        主 = 文[助.i + 1]
    if 主 is None or 動.i == 助.i or (動.tag_ == 'VBG' and 助.text.lower() not in _表()['be']) or (動.i < 主.i) or (主.text.lower() == 'there') or (動.pos_ not in ('VERB', 'AUX')):
        return ''
    物 = _接(文[2:助.i])
    if (m := re.search('(?i) (?:in total|in all|altogether)$', 物)):
        物, 尾巴 = (物[:m.start()], m[0] + 尾巴)
    if 字 != 'many':
        if not 單 and 字 == 'long' and (動.text.lower() == 'take') and (主.text.lower() == 'it'):
            import 單位換算
            時們 = [u for u in _表()['單位資訊']['long'].get('單位', []) if 單位換算.倍(u, 'minute') and re.search(f'(?i)\\b{u}s?\\b', 前文)]
            單 = 時們[0] + 's' if len(時們) == 1 else ''
        單 = 單 or (字 == 'much' and (not 物) and _裝多少的單位(助.text.lower(), [t.text for t in 文[助.i + 1:]], 前文))
        單 = 單 or (_寫過的單位('weigh(?:s|ed)? [\\d.,]+ ({})\\b', 前文) or _寫過的單位('\\b[\\d.]+-({})\\b', 前文) if not 物 and 骨架._原形(動) == 'weigh' else '') or _單位(字, 物.lower(), 前文)
        if not 單 and (not 物):
            return ''
        物 = 單 if 物.lower() in ('', 'money') else f'{單} of {物}' if 單 and ' ' not in 物 else 物
        if _表()['單位資訊'][字].get('留字'):
            物 = f'{物} {字}'
    主起, 主迄 = (助.i + 1, max((t.i for t in 主.subtree if t.i < 動.i)) + 1)
    if 主.i < 主起 or any((t.i < 主起 and t.i > 助.i for t in 主.subtree)):
        return ''
    主字 = _接(文[主起:主迄])
    if any((t.text.lower() in ('after', 'before', 'when', 'while') for t in 文[主起:動.i])):
        return ''
    中 = [t for t in 文[主迄:動.i] if t.text.lower() not in ('be', 'been', 'have')]
    if any((t.dep_ == 'neg' for t in 文[助.i + 1:動.i])):
        return f'{主字[:1].upper() + 主字[1:]} {助.text.lower()} {_接(文[主迄:動.i + 1])} {占} {物} {_接(文[動.i + 1:])}'.rstrip() + 尾巴 + '.' if 主迄 < 動.i else ''
    眾 = 主.tag_ in ('NNS', 'NNPS') or 主.text.lower() in ('they', 'we', 'i', 'you') or any((c.dep_ == 'conj' for c in 主.children))
    被 = any((c.dep_ == 'auxpass' for c in 動.children))
    if 被:
        return ''
    助字, 原 = (助.text.lower(), 骨架._原形(動) if '_' not in 動.lemma_ and (not (助.text.lower() in ('do', 'does', 'did') and 動.text.lower() == 'lay')) else 動.text.lower())
    if 原 == 'be':
        return ''
    if 助字 == 'would' and _是假如(問句, 前文):
        return None
    還差 = re.search('\\bmore\\b', 物) or any((t.text.lower() == 'still' for t in 中))
    if 原 == 'have' and (not 還差) and (動.i + 2 < len(文) + 1) and (_接(文[動.i + 1:動.i + 2]).lower() == 'to') and (動.i + 2 < len(文)) and (文[動.i + 2].pos_ == 'VERB'):
        if 文[動.i + 2].text.lower() == 'spend' and 動.i + 3 == len(文):
            return ''
        動 = 文[動.i + 2]
        if 物.split()[-1:] and 物.split()[-1].lower() in _表()['趟的字']:
            助字 = 'must'
        原, 助字 = (骨架._原形(動), 助字 if 助字 == 'must' else 'does' if 助字 in ('will', 'would') and (not 眾) else 'do' if 助字 in ('will', 'would') else 助字)
    if 助字 in ('do', 'does', 'did'):
        述 = 'cost' if (助字, 原) == ('did', 'cost') else _形(助字, 原)
    elif 助字 in ('will', 'would') and any((t.text.lower() == 'have' for t in 文[助.i:動.i])):
        述 = _形('did', 原)
    elif 助字 in ('will', 'would'):
        述 = 原 if 眾 else _形('does', 原)
    elif 助字 in ('have', 'has', 'had'):
        述 = _形('did', 原)
    elif 助字 in _表()['be'] and 動.tag_ == 'VBG':
        if 原 == 'go' and _接(文[動.i + 1:動.i + 2]).lower() == 'to' and (動.i + 2 < len(文)) and (文[動.i + 2].pos_ == 'VERB'):
            動 = 文[動.i + 2]
            原 = 骨架._原形(動)
        述 = _形('did' if 助字 in ('was', 'were') else 'do' if 眾 else 'does', 原)
    elif 助字 in _表()['be']:
        述 = f'{助字} {動.text}'
    else:
        述 = f'{助字} {原}'
    from 常識 import 結果
    k = 動.i + 1
    if k + 1 < len(文) and 文[k].text.lower() == 'to' and (文[k + 1].pos_ == 'VERB') and (原 not in ('get', 'take', 'cost')) and (not _自己有幾個(原, 前文)) and (k + 2 == len(文) or 結果.原字(文[k + 2].text) in 結果.對錯字() or 文[k + 2].pos_ in ('ADP', 'ADV', 'PART', 'SCONJ', 'CCONJ', 'PUNCT') or (文[k + 2].dep_ in ('prt', 'advmod', 'npadvmod', 'mark'))):
        述, k = (f'{述} to {文[k + 1].text}', k + 2)
    if k < len(文) and (not (文[k].text.lower() == 'up' and k + 1 < len(文) and (文[k + 1].text.lower() == 'to'))) and (文[k].dep_ == 'prt' and 文[k].text.lower() not in ('in', 'on', 'at') or 文[k].text.lower() == 'home' or (文[k].text.lower() in _表()['附在動詞後'] and (not (k + 1 < len(文) and 文[k + 1].dep_ in ('det', 'poss'))))):
        述, k = (f'{述} {文[k].text}', k + 1)
    if 原 in ('take', 'cost') and 主.text.lower() == 'it' and (到 := next((t.i for t in 文[k:] if t.text.lower() == 'to'), None)) and (到 > k) and (文[k].pos_ in ('DET', 'NOUN', 'PROPN', 'PRON', 'ADJ', 'NUM')):
        述, k = (f'{述} {_接(文[k:到])}', 到)
    elif k < len(文) and (文[k].text.lower() in _表()['受詞代名詞'] or (文[k].text.lower() == 'her' and (k + 1 == len(文) or 文[k + 1].pos_ not in ('NOUN', 'ADJ', 'PROPN', 'NUM'))) or (文[k].dep_ in ('dative', 'dobj') and 文[k].pos_ == 'PROPN' and __import__('句子成分').是人名(文[k].text))):
        述, k = (f'{述} {文[k].text}', k + 1)
    餘 = 文[k:]
    if len(餘) and 餘[-1].text.lower() in _表()['懸空介詞']:
        述, 餘 = (f'{述} {_接(餘)}', [])
    if 原 not in ('spend', 'take') and any((t.dep_ == 'dobj' and t.head.i == 動.i for t in 餘)) and re.match('(?:more )?(?:second|minute|hour|day|week|month|year)s?$', 物):
        餘述 = _接(餘)
        return ' '.join((x for x in (主字[:1].upper() + 主字[1:], _接(中), 述, 餘述, 'for', 占, 物) if x)) + 尾巴 + '.'
    if 物.lower() in ('times', 'more times') and (受 := [t for t in 餘 if t.dep_ == 'dobj' and t.head.i == 動.i]):
        迄 = max((t.i for t in 受[-1].subtree if t.i <= 受[-1].i or not any((a.dep_ == 'prep' and a.i > 受[-1].i for a in (t, *t.ancestors))))) + 1
        述, 餘 = (f'{述} {_接(文[k:迄])}', 文[迄:])
    if 助字 not in ('do', 'does', 'did', 'will', 'would', 'have', 'has', 'had'):
        述, 中 = (' '.join((x for x in (述.split()[0], _接(中), *述.split()[1:]) if x)), [])
    句 = ' '.join((x for x in (主字[:1].upper() + 主字[1:], _接(中), 述, 占, 物, _接(餘)) if x))
    return 句 + 尾巴 + '.'

def _有剩(文, 助, 主, 有, 眾: bool, 字: str, 單: str, 前文: str) -> str:
    物 = _接(文[2:助.i])
    if 字 != 'many':
        單 = 單 or _單位(字, 物.lower(), 前文)
        物 = 單 or 物 if 物.lower() in ('', 'money') else f'{單} of {物}' if 單 and ' ' not in 物 else 物
    主字 = _接(文[助.i + 1:有.i])
    述 = 'had' if 助.text.lower() == 'did' else 'have' if 眾 else 'has'
    return ' '.join((x for x in (主字[:1].upper() + 主字[1:], 述, 占, 物, _接(文[有.i + 1:])) if x))

def 量杯() -> list:
    return _表()['單位資訊']['much']['單位']

@lru_cache(None)
def _說差多遠(字: str) -> bool:
    from 詞網帳 import wn
    return not 字.endswith('s') and 字 not in _多高() and bool(wn.synsets(字, 'r')) and (not 字.endswith('ly') or bool(wn.synsets(字, 'a')))

def _單位們() -> set:
    d = _表()
    return {y for v in d['單位資訊'].values() for u in v.get('單位', []) for y in (u, u + 's', d['複數例外'].get(u, u))} | {'dollars', 'cents'}

def _接(詞們) -> str:
    return ''.join((t.text + t.whitespace_ for t in 詞們)).strip()

def _問的就是做事的(問句: str) -> tuple | None:
    import 骨架
    s = re.sub('\\s*[?.]+\\s*$', '', 問句.strip())
    if not re.match('(?i)how many ', s):
        return None
    文 = [t for t in 骨架._剖(s + '?') if t.text != '?']
    動 = next((t for t in 文 if t.dep_ == 'ROOT' and t.i > 2 and (t.pos_ == 'VERB') and (t.tag_ in ('VBP', 'VB', 'VBD'))), None)
    助 = next((t for t in 文[2:] if t.text.lower() in _助), None)
    if 動 is None or (助 is not None and (not (助.text.lower() in ('do', 'did') and 動.i == 助.i + 2 and (文[助.i + 1].dep_ == 'neg')))) or (not all((t.pos_ in ('NOUN', 'PROPN', 'ADJ') for t in 文[2:(助 or 動).i]))):
        return None
    return (f'{占} {_接(文[2:])}.', None, 動.text.lower(), _接(文[動.i + 1:]))

def _整個的幾成(問句: str) -> str:
    import 詞形
    m = re.match('(?i)^what (?:fraction|percent|percentage|part|portion) of ((?:the|his|her|its|their|my) (?:whole |entire |total )?(?:(?!remaining|other|rest|same|original)[a-z]+ (?!is\\b|are\\b|was\\b|were\\b|did\\b|does\\b|do\\b|can\\b|could\\b|will\\b|would\\b|has\\b|have\\b))?([a-z]+)) (.+)\\?$', 問句.strip())
    if not m or (詞形.幹(m[2]) or m[2]) != m[2] or m[2] in ('mixture', 'solution', 'people', 'children'):
        return ''
    if (k := re.match('(?:is|was) (left|remaining|unused|[a-z]+)\\b(.*)$', m[3])):
        原 = 詞形.動詞原形(k[1])
        if k[1] in ('left', 'remaining') or (原 and 原 != k[1]):
            return f"How many parts of {m[1]} are {('left' if k[1] == 'remaining' else k[1])}{k[2]}?"
        return ''
    return f'How many parts of {m[1]} {m[3]}?' if re.match('(?:does|did|do|can|could|will|would|has|have|remains?)\\b', m[3]) else ''
_沒搬走 = re.compile(f'{占} [a-z ]+ (?:can|could|will|would|do|did) \\d')
_誰多重 = re.compile('(?i)how many (?P<單>[a-z]+) (?P<助>do|does|did|would|will) (?P<主>(?!they\\b|he\\b|she\\b|it\\b)[a-z0-9][^,?]*?) weigh(?P<尾> in (?:total|all)| altogether| together)?\\?')
_幾個做多少 = re.compile('(?i)how many (?P<物>[a-z]+(?: of [a-z]+)?) (?P<助>can|could|will|would|do|did|does) (?P<主>\\d+ [a-z]+s|(?:1|one) [a-z]+) (?P<動>[a-z]+)(?P<尾> [^,?]+)?\\?')

def _幾個在做(問句: str) -> tuple | None:
    import 詞形
    m = _幾個做多少.fullmatch(問句.strip())
    if not m or 詞形.動詞原形(m['動'].lower()) != m['動'].lower():
        return None
    助 = m['助'].lower()
    動 = f"{助} {m['動']}" if 助 not in ('do', 'did', 'does') else 動詞形(助, m['動'])
    return (f"{m['主'][0].upper()}{m['主'][1:]} {動} {占} {m['物']}{m['尾'] or ''}.", m['主'], 動, '')

def 還原(問句: str, 前文: str='', 省物: bool=False) -> tuple | None:
    if re.match('(?i)how many years ago (?:was|were) .+? (?:\\d+(?: years? old)?|(?:\\S+ times|twice|half) as old as .+)\\??$', 問句.strip()):
        return None
    問句 = re.sub('(?i)^(how many (?:minute|hour|second|day|week)s .+) in all\\?$', '\\1 in total?', 問句.strip())
    if (重 := _誰多重.fullmatch(問句.strip())):
        主, 動 = (重['主'][0].upper() + 重['主'][1:], {'does': 'weighs', 'did': 'weighed'}.get(重['助'].lower(), 'weigh'))
        return (f"{主} {動} {占} {重['單']}{重['尾'] or ''}.", 重['主'], 動, '')
    出 = _還原(問句, 前文, 省物)
    出 = _幾個在做(問句) or 出 if 出 is None or _沒搬走.match(出[0]) else 出
    return 出 if 出 is not None or not 省物 else _問的就是做事的(問句)
_多大問 = re.compile('(?i)how many (?P<量>[a-z]+) (?P<樣>[a-z]+) (?P<是>is|are|was|were) (?P<誰>[^,?]+?)(?P<尾> (?:(?:right|just|shortly) )?(?:before|after|when)\\b[^,?]*)?\\??')

def _多大的(問句: str, 前文: str='') -> tuple | None:
    from 尺寸句 import 說尺寸的字
    m = _多大問.fullmatch(問句.strip())
    if not m or m['樣'].lower() not in {*說尺寸的字('形'), *說尺寸的字('比大小')} or re.search('\\b(?:than|as|in|on|at|of|by|from|to|with|for|if|and|that|now|there|it|they|he|she)\\b', m['誰']) or (not re.match("(?i)(?:the|an?|his|her|its|their|my|our|[A-Z][a-z]+'s)\\b", m['誰'])):
        return None
    誰, 大 = (f"{m['誰'][0].upper()}{m['誰'][1:]}", f"{占} {m['量']} {m['樣']}")
    尾 = (m['尾'] or '').split()
    if not 尾:
        return (f"{誰} {m['是']} {大}.", m['誰'], m['是'], '')
    是事 = len(尾) > 2 and any((_動(w) or __import__('詞形').動詞原形(w.lower()) for w in 尾[2:]))
    if 'when' in 尾 or 尾 == ['before'] or (len(尾) > 1 and (not 是事) and (尾[-1].lower() not in 前文.lower())):
        return None
    return (f"{誰} {m['是']} {大} at first." if 'before' in 尾 else f"{誰} {('are' if m['是'] in ('are', 'were') else 'is')} {大} now.", m['誰'], m['是'], ' '.join(尾))

def _還原(問句: str, 前文: str='', 省物: bool=False) -> tuple | None:
    if (整 := _整個的幾成(問句)):
        問句 = 整
    問句 = re.sub('^What (does|do|did|will) (.+? cost\\b)', 'How much \\1 \\2', 問句.strip())
    問句 = re.sub('^What (is|was) the (?:amount|volume) (?:(of [a-z]+(?: [a-z]+)?) )?in (?=(?:each|every|one) )', lambda m: f"How much {(m[2][3:] + ' ' if m[2] else '')}{m[1]} in ", 問句)
    問句 = re.sub('^(How (?:much|many) [a-z]+(?: of [a-z]+)?) (?:go(?:es)?|went) into (?=(?:each|every) )', lambda m: f"{m[1]} {('are' if m[1][:8].lower() == 'how many' else 'is')} in ", 問句)
    if (m := re.match('(?i)^(how .+?)\\s*\\?\\s*$', 問句.strip())):
        問句 = _做過的(m[1]) + '?'
    if (大 := _多大的(問句, 前文)):
        return 大
    if 省物:
        if (換 := _換成描述(問句, 前文)) is None:
            return None
        if 換:
            return (換, None, '', '')
    d = _表()
    s = re.sub('\\s*[?.]+\\s*$', '', 問句.strip())
    s = re.sub('(?i)^assuming [^,]+, (?=how |what )', '', s)
    s = re.sub('(?i),? assuming [^,]+$', '', s)
    s = re.sub('(?i)\\b(in|inside) ((?:the|her|his|its) [a-z]+) to (begin|start)$', '\\1 \\2 to \\3 with', s)
    if (m := re.match(f"(?i)^how ({'|'.join(d['單位資訊'])}) ((?:is|are|was|were) .+) in ([a-z]+)$", s)) and m[3].lower() in _單位們():
        s = f'How many {m[3]} {m[1]} {m[2]}'
    if (m := re.match('(?i)^what (?:percent|percentage) (.*?)(?:is|are) ((?!there\\b).+)$', s)):
        return (f'{占} percent {m[1]}is {m[2]}.', None, 'is', '')
    if (m := re.match('(?i)^what fraction of the mixture is ([a-z]+)$', s)):
        return (f'{占} of the mixture is {m[1]}.', None, 'is', '')
    if (m := re.match('(?i)^how much (?!money\\b)([a-z ]+?) (remains?|is left)\\b(.*)$', s)):
        return (f'{占} {m[1]} {m[2]}{m[3]}.', None, m[2].split()[0].lower(), m[3].strip())
    s = re.sub('(?i)^at least (?=how many )', '', s)
    m = re.match('(?i)^(?:what (?:is|was|are|were)|find) (the .+)$', s)
    if m and re.match('(?i)the (?:percent|percentage) (?:of )?(?:increase|decrease|rise|drop|fall|growth)\\b', m[1]):
        return None
    if m:
        return (f'{m[1][0].upper()}{m[1][1:]} is {占}.', None, 'is', '')
    m = re.match('(?i)^how (\\w+) (.+)$', s)
    字 = m[1].lower() if m else ''
    if 字 not in d['單位資訊']:
        return None
    詞們 = m[2].split()
    k = next((i for i, w in enumerate(詞們) if w.lower() in d['助動詞']), None)
    if k is None:
        k = next((i for i, w in enumerate(詞們) if i and (_動(w) or (__import__('詞形').動詞原形(w) != w and (not w.endswith('s'))))), None)
        return None if 字 != 'many' or k is None else (f"{占} {' '.join(詞們)}.", None, 詞們[k].lower(), ' '.join(詞們[k + 1:]))
    物, 助, 後, 留字 = (' '.join(詞們[:k]), 詞們[k].lower(), 詞們[k + 1:], False)
    if 字 == 'many':
        if not 物 and (not 省物):
            return None
    else:
        單 = 字 == 'much' and 物.lower() != 'money' and _裝多少的單位(助, 後, 前文, 物.lower() or '東西') or _單位(字, 物.lower(), 前文)
        if not 單 and (not 物):
            return None
        物 = 單 if 物.lower() in ('', 'money') else f'{單} of {物}' if 單 and ' ' not in 物 else 物
        留字 = d['單位資訊'][字].get('留字') or (d['單位資訊'][字].get('是長度才留字') and 助 in d['be'] and (__import__('基本.查', fromlist=['查行']).查行.量什麼(__import__('單位換算').數後單位(單) or 'x') == '長度'))
        if 留字:
            物 = f'{物} {字}'
    if 助 in ('do', 'does', 'did') and 物 and 後 and re.match('(?i)(?:\\d|(?:an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)$)', 後[0]) and (價 := next((i for i, w in enumerate(後) if w in d['標價動詞']), 0)):
        主 = ' '.join(後[:價])
        return (' '.join([主[0].upper() + 主[1:], 'cost' if 助 != 'does' else 'costs', 占, 物, *後[價 + 1:]]) + '.', 主, 'cost', ' '.join(後[價 + 1:]))
    if not 後 or 後[0] == 'not':
        return (f"{占} {物} {助} {' '.join(後)}.", None, 助, ' '.join(後)) if 省物 and len(後) > 1 and 物 and (助 in d['be']) else None
    if 後[0].lower() == 'there':
        return (f"There {助} {占} {物}{''.join((' ' + w for w in 後[1:]))}.", None, 助, ' '.join(後[1:]))
    n = _主詞長(後)
    if n and (後[0].lower() in d['限定詞'] or 後[0].endswith("'s")) and (n + 1 < len(後) or (n + 1 == len(後) and 助 in d['be'] and (not re.search('(?:ing|ed|en)$', 後[n])))) and __import__('常識.集合', fromlist=['說樣子']).說樣子(後[n - 1]):
        n += 1
    數詞 = __import__('數詞')
    if n == 2 and 後[0].lower() in d['限定詞'] and (len(後) > 3 or (len(後) == 3 and 助 in d['be'] and (__import__('詞形').動詞原形(後[2].lower()) in ('', None, 後[2].lower())))) and (後[1].lower() in {*數詞.個, *數詞.第幾, *__import__('基本.查', fromlist=['用處的字']).用處的字('其餘'), *__import__('基本.查', fromlist=['用處的字']).用處的字('全部')} | ({後[1]} if 後[1].isdigit() else set())):
        n = 3
    if 助 in d['be'] and len(後) == 4 and (n == 3) and (後[1].lower() in __import__('基本.查', fromlist=['用處的字']).用處的字('全部')) and (後[3].lower() in ('time', 'distance', 'length', 'cost', 'price', 'weight')):
        n = 4
    if 字 == 'much' and 助 in d['be'] and (len(後) <= 4) and (後[0].lower() in d['限定詞']) and (後[-1].lower() in __import__('概念.價錢', fromlist=['字表']).字表()['價名']):
        n = len(後)
    if 留字 and 助 in d['be'] and n:
        m = re.fullmatch('(.+?)(?: (?:now|then|at first|at the end|in the end|in (?:the year )?\\d{4}|\\d+ .+ ago|after .+|before .+))?', ' '.join(後))
        n = max(len(m[1].split()), n)
        if 字 == 'long' and 後[n:] == ['now']:
            return (f"{' '.join(後[:n])[:1].upper()}{' '.join(後[:n])[1:]} {助} now {占} {物}.", ' '.join(後[:n]), 助, 'now')
    if not n and 後[0].lower() in ('each', 'every') and (len(後) > 2):
        n = 3 if len(後) > 3 and __import__('常識.集合', fromlist=['說樣子']).說樣子(後[1]) else 2
    if not n:
        if 助 in d['不留的助動詞']:
            return None
        i = 1 if 助 not in d['be'] and 後[0] == 'be' else 0
        return (f"{占} {物} {助} {' '.join(後)}.", None, 後[min(i, len(後) - 1)].lower(), ' '.join(後[i + 1:]))
    主 = ' '.join(後[:n])
    主句 = 主[:1].upper() + 主[1:]
    if 助 in d['be'] and (n == len(後) or 留字):
        return (f"{主句} {助} {占} {物}{''.join((' ' + w for w in 後[n:]))}.", 主, 助, ' '.join(後[n:]))
    if n == len(後):
        return None
    from 詞網帳 import wn
    副 = ''
    while n + 1 < len(後) and (w := 後[n].lower()).endswith('ly') and wn.synsets(w, 'r') and (not wn.synsets(w, 'v')):
        副 += 後[n] + ' '
        n += 1
    動, 尾 = (後[n].lower(), 後[n + 1:])
    附 = ' ' + 尾.pop(0) if 尾 and 尾[0] in d['附在動詞後'] and (not (尾[0].lower() == 'up' and len(尾) >= 2 and (尾[1].lower() == 'to'))) and (len(尾) < 2 or 尾[1].lower() not in d['限定詞']) else ''
    if 尾 and 尾[-1] in d['懸空介詞']:
        附 += ' ' + ' '.join(尾)
        尾 = []
    述 = f'{助} {動}' if 助 in d['be'] else _形(助, 動)
    if 尾 and (尾[0] in d['受詞代名詞'] or (尾[0][:1].isupper() and __import__('句子成分').是人名(尾[0]))):
        述, 尾 = (f'{述} {尾[0]}', 尾[1:])
    from 常識 import 結果
    if 動 in ('need', 'have', 'want') and len(尾) == 3 and (尾[0] == 'to') and (結果.原字(尾[2]) in 結果.對錯字()):
        述, 尾 = (f'{述} to {尾[1]}', 尾[2:])
    尾文 = ' ' + ' '.join(尾) if 尾 else ''
    return (f'{主句} {副}{述}{附} {占} {物}{尾文}.', 主, 動, ' '.join(尾))

def _抄(v, 抄過: dict):
    if type(v) not in (dict, list, set):
        return v
    if id(v) not in 抄過:
        新 = 抄過[id(v)] = type(v)()
        if type(v) is dict:
            新.update(((k, _抄(x, 抄過)) for k, x in v.items()))
        elif type(v) is list:
            新.extend((_抄(x, 抄過) for x in v))
        else:
            新.update(v)
    return 抄過[id(v)]

def _讀空句(讀, 句: str):
    簿, n = (讀.簿, len(讀.簿.事實))
    快, 身, 抄過 = (主線._簿快照(讀), {k: v for k, v in vars(讀).items() if k != '簿'}, {})
    vars(讀).update({k: _抄(v, 抄過) for k, v in 身.items()})
    裝們 = [v for v in vars(簿).values() if type(v) in (dict, list, set)] + [主線._代名歧義旗, 主線._剩全旗, 主線._讀跡]
    存們, 簿有 = ([type(v)(v) for v in 裝們], set(vars(簿)))
    try:
        句們 = [x for x in 主線._句們(' '.join([*(讀.句們 or [])[:-1], 句, *(讀.句們 or [])[-1:]])) if 占 in x]
        率前 = len(getattr(讀, '率量', None) or [])
        if len(句們) == 1 and (後 := 後半(句.rstrip('.'))) and (後 not in 句們[0]):
            return f'【漏讀】問句後半「{後}」沒讀懂'
        if len(句們) != 1 or 主線._讀一句(讀, max(len(讀.句們) - 1, 0), 句們[0]):
            return None
        新 = [f for f in 簿.事實[n:] if any((str(x) == 占 for x in f))]
        散 = [x for x in (getattr(讀, '率量', None) or [])[率前:] if x.get('散') and x.get('向') and x.get('頭')]
        主們 = {散[0]['主']} if 散 and 散[0]['主'] else {p for p, o in 讀.見 if 散 and p and (o == 散[0]['頭'])}
        if not 新 and len(散) == 1 == len(主們):
            我, 物號 = (簿.人號(主們.pop()), 簿.物號(散[0]['頭']))
            新 = [('移轉', '', 讀.t, *((我, '外') if 散[0]['向'] == '失' else ('外', 我)), 物號, 占)]
        if len(新) != 1 or 新[0][0] != '移轉':
            return None
        return (新[0], {v: k for k, v in list(簿.人.items()) + list(簿.物.items())})
    finally:
        主線._簿還原(讀, 快)
        for 裝, 存 in zip(裝們, 存們):
            裝.clear()
            (裝.extend if type(裝) is list else 裝.update)(存)
        for k in set(vars(簿)) - 簿有:
            delattr(簿, k)
        for k in set(vars(讀)) - set(身) - {'簿'}:
            delattr(讀, k)
        vars(讀).update(身)

def _詞根(動: str) -> set:
    return 主線._同動形(動) | set(__import__('概念詞').詞形(動))

def _那段話(讀, f) -> str:
    m = re.match('[A-Z](\\d+)\\.', str(f[1]))
    句們 = 讀.句們 or []
    if not m or int(m[1]) >= len(句們) - 1:
        return ''
    句 = 句們[int(m[1])]
    字 = re.search('"([^"]*)"', str(讀.簿.行角色.get(f[1]) or ''))
    段們 = re.split(',? and (?:then )?|, then |; ', 句)
    中 = [x for x in 段們 if 字 and 字[1] and re.search('(?<![\\w.])' + re.escape(字[1]) + '(?![\\w])', x)]
    return 中[0] if len(中) == 1 else 句

def _要講到(尾: str) -> set:
    尾 = re.sub('\\b(?:to|from) (?:the |his |her |their )?[A-Za-z]+', ' ', 尾)
    return {主線._幹(w.lower()) for w in re.findall('[A-Za-z]+', 尾)} - _表()['不算指定']

def _前面那個(讀, 號: str, 名: dict) -> str:
    if 號 == '外' or 號 in 讀.簿.人.values():
        return 號
    中 = [v for k, v in 讀.簿.人.items() if k.endswith(f' {名.get(號)}')]
    return 中[0] if len(中) == 1 else 號

def 讀問(讀, 問句: str) -> str | None:
    還 = 還原(問句, ' '.join((讀.句們 or [])[:-1]))
    if not 還:
        return '不歸'
    空句, 主, 動, 尾 = 還
    if 動 in _表()['標價動詞'] and 主:
        return _價錢(讀, 主, 尾)
    if set(尾.lower().split()) & set(_表()['不是拿到'].get(動, ())):
        return '不歸'
    讀出 = _讀空句(讀, 空句)
    if not 讀出:
        return '不歸'
    if isinstance(讀出, str):
        return 讀出
    行, 名 = 讀出
    if f'{動} {名.get(行[5])}' in 讀.簿.物:
        return '不歸'
    行 = tuple((_前面那個(讀, x, 名) if i in (3, 4) else x for i, x in enumerate(行)))
    因 = _對帳(讀, 行, 名, 動, 尾)
    有起始 = any((f[0] == '量' and f[2] == 0 and (f[3] in 行[3:5]) and (f[4] == 行[5]) and (讀.簿.量名.get(f[5]) if isinstance(f[5], str) else f[5]) for f in 讀.簿.事實))
    return f'{因}（有起始量）' if 因 and 因 != '不歸' and 有起始 else 因

def _對帳(讀, 行, 名: dict, 動: str, 尾: str) -> str | None:
    簿 = 讀.簿
    來, 去, 物 = (行[3], 行[4], 行[5])
    說 = f'{名.get(來, 來)}→{名.get(去, 去)} 的 {名.get(物, 物)}'
    中 = _說的是(讀, 來, 去, 物, 動)
    if 中:
        要 = _要講到(尾)
        合 = [f for f, 話 in 中 if 要 <= {主線._幹(w) for w in 話}]
        if not 合:
            return f"【關係讀錯】問的動作（{說}，{動} {尾}）帳上沒有：題目那筆沒說是 {'、'.join(sorted(要))}"
        if len(合) > 1 and 動 not in 問句點名._表()['也算']:
            return f'【關係讀錯】問的動作（{說}，{動}）帳上有 {len(合)} 筆，不知道問哪一次'
        簿.問 = ' + '.join((f'({_量(f)})' for f in 合)) if len(合) > 1 else _量(合[0])
        接上 = {f[6] for f in 合 if not f[1]} | {x for f in 合 if f[0] == '率' for x in f[3:5]}
        反向 = {x['名'] for x in getattr(讀, '率量', None) or [] if x.get('散') and x.get('向') == ('失' if 來 == '外' else '得') and (簿.物.get(x.get('頭')) == 物)}
        讀.未接 = set(getattr(讀, '未接', None) or ()) - 接上 - 反向
        return None
    if any((x.get('散') and x.get('向') for x in getattr(讀, '率量', None) or [])):
        return '不歸'
    動過 = [f for f in 簿.事實 if f[0] in ('移轉', '取分') and f[5] == 物 and {來, 去} - {'外'} & set(f[3:5])]
    return _補一筆(讀, 行, 說, 動) if not 動過 else f'【關係讀錯】問的動作（{說}，{動}）帳上沒有：故事裡沒有這件事'

def _價錢(讀, 主: str, 尾: str) -> str | None:
    簿, 詞們 = (讀.簿, [w for w in 主.lower().split() if w not in _表()['限定詞']])
    if not 詞們 or 尾.lower() not in _表()['一共']:
        return '不歸'
    物, 錢 = (讀.物名(詞們[-1]), 簿.物.get(_表()['錢']))
    底們 = {x['名'] for x in getattr(讀, '率量', None) or [] if x.get('頭') == 物 and set(詞們[:-1]) <= {w.lower() for w in x.get('詞') or ()}}
    筆 = [f for f in 簿.事實 if f[0] == '率' and f[4] in 底們 and (f[5] == 錢) and isinstance(f[3], str) and (物 != 詞們[-1] or 簿.量名.get(f[4]) == 1)]
    if len(筆) != 1:
        return '不歸' if not 筆 else f'【關係讀錯】問 {主} 多少錢，帳上買了 {len(筆)} 次，不知道問哪一次'
    簿.問 = 筆[0][3]
    讀.未接 = set(getattr(讀, '未接', None) or ()) - set(筆[0][3:5])
    return None

def _說的是(讀, 來, 去, 物, 動: str) -> list:
    簿 = 讀.簿
    形 = _詞根(動) | set(問句點名._表()['也算'].get(動, ()))
    換 = set(問句點名._表()['換過的字'].get(動, ()))
    倒 = {w for v in _表()['另一頭'].get(動, ()) for w in _詞根(v)}
    出 = []
    for f in 簿.事實:
        if f[0] in ('移轉', '取分') and f[5] == 物 and (來 == '外' or f[3] == 來) and (去 == '外' or f[4] == 去):
            話 = {w.lower() for w in re.findall('[A-Za-z]+', _那段話(讀, f))}
            if 動 in 主線._泛收動詞() and f[4] == 去 or 話 & 形 or (話 & 換 and 'some' in 話 and isinstance(f[6], str)) or ('外' not in f[3:5] and 話 & 倒):
                出.append((f, 話))
        elif f[0] == '率' and f[5] == 物 and (來 == '外') and (主線._方向().get(題文正規.過去式(動)) == '得'):
            話 = {w.lower() for w in re.findall('[A-Za-z]+', _那段話(讀, f))}
            if 話 & 形 and (f[3] == f'{去}.{物}' or list(簿.人.values()) == [去]) and (not any((g[0] in ('移轉', '取分', '加總') and any((f[3] == x or (isinstance(x, list) and f[3] in x) for x in g[3:])) for g in 簿.事實))):
                出.append((f, 話))
    我, 向 = (來, '失') if 來 != '外' else (去, '得')
    for x in getattr(讀, '率量', None) or []:
        if '外' in (來, 去) and x.get('散') and (x.get('向') == 向) and x.get('主') and (簿.人.get(x['主']) == 我) and (簿.物.get(x.get('頭')) == 物):
            話 = {w.lower() for w in x['詞']}
            if 話 & 形:
                出.append((('移轉', '', x['t'], 來, 去, 物, x['名']), 話))
    return 出

def _量(f) -> str:
    if f[0] == '率':
        return f'{f[3]}@t{f[2]}' if '.' in f[3] else f[3]
    if f[0] == '移轉' and isinstance(f[6], str):
        return f[6]
    格, 失 = (f'{f[3]}.{f[5]}', True) if f[3] != '外' else (f'{f[4]}.{f[5]}', False)
    前, 後 = (f'{格}@t{f[2] - 1}', f'{格}@t{f[2]}')
    return f'{前} - {後}' if 失 else f'{後} - {前}'

def _補一筆(讀, 行, 說: str, 動: str) -> str | None:
    簿 = 讀.簿
    我們 = {f[3] for f in 簿.事實 if f[0] == '量' and f[4] == 行[5]} & set(行[3:5])
    if len(我們) != 1:
        return f'【關係讀錯】問的動作（{說}，{動}）帳上沒有，前後兩個數也不齊'
    我 = 我們.pop()
    數們 = sorted((f for f in 簿.事實 if f[0] == '量' and f[3:5] == (我, 行[5])), key=lambda f: f[2])
    if len(數們) != 2 or 數們[0][2] == 數們[1][2] or any((isinstance(f[5], str) for f in 數們)):
        return f'【關係讀錯】問的動作（{說}，{動}）帳上沒有，前後兩個數也不齊'
    if any((isinstance(f, tuple) and f[0] not in ('量',) and any((str(x).startswith(f'{我}.{行[5]}') for x in f[3:])) for f in 簿.事實)) or 讀.未接:
        return f'【關係讀錯】問的動作（{說}，{動}）帳上沒有，而且這本帳還有別的關係，不能用前後相減'
    失 = 行[3] == 我
    if (數們[0][5] > 數們[1][5]) != 失:
        return f'【關係讀錯】問的動作（{說}，{動}）跟前後兩個數的多少相反'
    y = 簿.新量名('y')
    簿.量名[y] = None
    簿.量角色[y] = {'句': -1, '文': 說, '角色': '所求·動作', '由': []}
    簿.事實.append(('移轉', f'Q.{len(簿.事實) + 1}', 數們[1][2], '外' if not 失 else 我, 我 if not 失 else '外', 行[5], y))
    簿.問 = y
    return None
_每 = 字式('每一個')
_重名 = '|'.join((w for w in 重的字('名') if w.isascii()))
_合 = '|'.join((w for w in 重的字('合') if w.isascii()))
_滿 = '|'.join(重的字('裝滿的'))
_他們 = {*用處的字('做事的代名詞'), 'them', 'their'}
_一共尾 = 'altogether|together|in total|in all'
_加總尾 = ' in total'
_寫滿 = 'filled'
_問重 = re.compile(f'^(?:What (?:is|was|would be)|[A-Z][a-z]+(?: out)?) the (?P<合>(?:{_合}) )?(?:{_重名})(?P<單>, in [a-z]+,| in [a-z]+)? of (?P<誰>[^,]+?)(?: (?P<每>(?:that weigh|weighing) \\d.*?))?(?P<單二> in (?:total|[a-z]+s))?[.?]$')
_問共重 = re.compile(f'^(?:What (?:is|was)|[A-Z][a-z]+(?: out)?) (?:the|their) (?P<合>{_合}) (?:{_重名})(?: in (?P<單>[a-z]+))?[.?]$')
_問載共重 = re.compile(f"^(?:What (?:is|was)|[A-Z][a-z]+(?: out)?) the (?:{_合}) (?P<載>{'|'.join(重的字('載的'))})(?: in (?P<單>[a-z]+))?[.?]$")
_多重 = re.compile(f'^How heavy (?P<是>is|are|was|were) (?P<誰>.+?)(?: (?P<合>{_一共尾}))?\\?$')

def _好幾個(誰: str) -> bool:
    頭 = re.split(' (?:of|in|on|that|which) ', 誰)[0]
    return ' and ' in 誰 or 詞形.單(頭.split()[-1]) != 頭.split()[-1]
_還沒 = re.compile(f"\\b(?:now|before|after|than|{字式('一開始')}|average|first|{字式('其餘')}|each|contents)\\b")
_直接問 = re.compile(f'^(?:How |What (?=do))(?:many )?(?:(?P<單>much|[a-z]+) )??(?:do|does|would) (?P<誰>.+?) weigh(?P<合> (?:{_一共尾}))?(?: in (?P<單後>[a-z]+))?\\?$')
_問幾公斤的 = re.compile('^How many [a-z]+ of (?P<誰>[a-z]+) (?:are|is) there\\b.*\\?$')

def _沒說過(名: str, 身: str) -> bool:
    return 名.isalpha() and 詞形.單(名.lower()) not in {形 for w in re.findall('[a-z]+', 身.lower()) for 形 in (詞形.單(w), 詞形.動詞原形(w))}

def 問沒說過的重(問: str, 身: str) -> bool:
    m = _問重.match(問) or _問幾公斤的.match(問)
    return bool(m) and _沒說過(m['誰'].removeprefix('the '), 身)

def _問誰(誰: str, 單: str, 合, 身: str) -> str:
    import 每塊加起來
    單 = '' if 單 in ('', 'much') else 單
    單 = 單 or _那個單位(身)
    低 = 誰.lower()
    if not 單 or _還沒.search(低):
        return ''
    if 低 in _他們:
        誰 = _他們是誰(身)
        if not 誰:
            return ''
    if (一 := re.fullmatch('(?:one|an?) ([a-z]+)', 誰)) and (堆 := re.search(f"(?i)\\b{詞形通用.生(一[1], 'n', '複')}\\b[^.]*\\bweigh\\b[^.]*\\.", 身)) and (not re.search(f"(?i)\\b(?:{_每}|{字式('一樣的一批')}|same|equal(?:ly)?|apiece)\\b", 身)):
        return ''
    誰 = re.sub('\\b(?:such|of these|of the same|identical) (?=[a-z]+s\\b)', '', 誰)
    誰 = re.sub('(?i)^all (?:of )?(?=the |\\d)', '', 誰)
    誰 = re.sub(f'\\b(?:{_滿}) (?=[a-z]+$)', f'{_寫滿} ', 誰)
    誰 = re.sub('^(the )?(\\d+ |the )?([a-z]+s)$', lambda m: m[0] if (裝 := _裝什麼的(m[3], 身)) is None else f'{m[0]} of {裝}', 誰)
    if (幾個 := re.fullmatch('(\\d+|[a-z]+) of them', 誰)) and (種 := _說的那種(身)):
        誰 = f'{幾個[1]} {種}'
    名 = 誰.removeprefix('the ')
    if 名 in 重的字('載的'):
        們 = {m[1] for m in re.finditer('\\b\\d+ ([a-z]+s)\\b', 身) if not 每塊加起來.是重量(m[1])}
        if len(們) != 1:
            return ''
        名, 合 = (min(們), True)
        誰 = f'the {名}'
    if (裝著 := {m[1] for m in re.finditer(f'\\b([a-z]+s) of {re.escape(名)}\\b', 身) if 名.isalpha() and (not 每塊加起來.是重量(m[1]))}):
        if len(裝著) == 1 and len({*re.findall(f'\\b{min(裝著)[:-1]}s? of ([a-z]+)', 身)}) > 1:
            return ''
        名 = f'{min(裝著)} of {名}' if len(裝著) == 1 else 名
        誰, 合 = (f'the {min(裝著)}', True) if len(裝著) == 1 else (誰, 合)
    if _沒說過(名, 身):
        return ''
    if 誰.startswith('the ') and ' ' not in 名 and re.search(f'\\b{單[:-1]}s? of {re.escape(名)}\\b', 身):
        return f'How many {單} of {名} are there{_加總尾}?'
    多 = _好幾個(誰)
    return f"How many {單} {('do' if 多 else 'does')} {誰} weigh{(_加總尾 if 合 and 多 else '')}?"

def _裝什麼的(箱們: str, 身: str):
    箱 = 詞形.單(箱們)
    們 = {m[1] for m in re.finditer(f'\\b{箱}s? of ([a-z]+)\\b', 身)}
    return 們.pop() if len(們) == 1 and re.search(f'(?i)\\b(?:an?|one|{_每}) {箱} of [a-z]+ weigh', 身) else None
_前如果 = re.compile('^(?P<前>(?:If|Given that|Assume that|When) .+?), (?P<問>(?:what|how|find) .+)$')
_後如果 = re.compile('^(?P<問>[A-Z][a-z]+ .+?) (?P<接>if|when|given that) (?P<後>.+\\d.*)[?.]$')

def _換多重(問: str, 身: str) -> str:
    import 每塊加起來
    if (m := _前如果.match(問)):
        新 = _換多重(m['問'][0].upper() + m['問'][1:], f"{身} {m['前']}.")
        return f"{m['前']}, {新[0].lower()}{新[1:]}" if 新 else ''
    if (m := _後如果.match(問)):
        新 = _換多重(m['問'] + '?', f"{身} {m['後'][0].upper()}{m['後'][1:]}.")
        return f"{新[:-1]} {m['接']} {m['後']}?" if 新 else ''
    if (m := _問重.match(問)):
        單 = (m['單'] or m['單二'] or '').strip(' ,').removeprefix('in ')
        誰 = m['誰']
        if (單 == 'total' or m['合']) and re.search(f"(?i)\\b{re.escape(誰.removeprefix('the '))} weighs \\d", 身) and 誰.startswith('the ') and (not _好幾個(誰)):
            誰 = f'the {_寫滿} {誰[4:]}'
        return _問誰(誰, '' if 單 == 'total' else 單, m['合'] or 單 == 'total', 身)
    if (m := _問載共重.match(問)):
        return _問誰(f"the {m['載']}", m['單'] or '', True, 身)
    if (m := _問共重.match(問)):
        return _問誰('their', m['單'] or '', True, 身)
    if (m := _直接問.match(問)):
        新 = _問誰(m['誰'], m['單後'] or m['單'] or '', m['合'], 身)
        return 新 if 新 != 問 else ''
    if (m := _載多重.match(問)) and (m['重'] or 每塊加起來.是重量(m['單'])) and (物 := _上面的(m['誰'], 身)):
        return _問誰(f'the {物}', '' if m['單'] == 'much' else m['單'], True, 身)
    if (m := _多重.match(問)) and _好幾個(m['誰']) == (m['是'] in ('are', 'were')):
        return _問誰(m['誰'], '', m['合'], 身)
    return ''
_載的 = 字式('裝得下') + '|' + '|'.join(重的字('扛'))
_載多重 = re.compile(f'^How (?:many )?(?P<單>much|[a-z]+)(?P<重> (?:of )?weight)? (?:is|was|does|did) (?P<誰>(?:the |his |her )?[A-Za-z]+) (?:{_載的})(?:ing)?(?: {_一共尾})?\\?$')

def _上面的(誰: str, 身: str) -> str:
    import 數
    import 每塊加起來
    import 題文正規
    身 = re.sub('(?<=\\d )of them\\b', 種, 身) if (種 := _說的那種(身)) else 身
    名, 主們 = (誰.split()[-1].lower(), [])
    for 句 in 題文正規.切句(身):
        主 = re.match('(?:(?:The|An?|His|Her) )?([A-Za-z]+)\\b', 句)[1].lower()
        主們.append(((主們[-1][0] if 主們 else '') if 主 in _他們 | {'it'} else 主, [m[2] for m in re.finditer('([\\w-]+) ([a-z]+s)\\b', 句) if 數.取值(m[1]) is not None and (not 每塊加起來.是重量(m[2]))]))
    名 = next((主 for 主, 物們 in 主們[::-1] if 物們), '') if 名 in _他們 else 名
    們 = [(主, 物) for 主, 物們 in 主們 for 物 in 物們]
    物 = 們[0][1] if len(們) == 1 and 們[0][0] == 名 else ''
    return 物 if 物 and re.search(f"(?i)\\b{詞形.單(物)}s? (?:that |which |each )?(?:{'|'.join(重的字('動'))})", 身) else ''

def _那個單位(身: str) -> str:
    import 每塊加起來
    們 = {w for w in re.findall('(?<=\\d )[a-z]+', 身) if 每塊加起來.是重量(w)}
    return max(們, key=len) if len({詞形.單(w) for w in 們}) == 1 else ''

def _他們是誰(身: str) -> str:
    import 題文正規
    import 每塊加起來
    import 拆兩句
    from 概念 import 行成事實
    格 = lambda x: re.findall('"([^"]+)"', x)
    行們 = []
    for 文 in (str(段) for 句 in 題文正規.切句(身) for 段 in 拆兩句.拆(句)):
        有 = [格(x)[-1] for x in 行們 if x.startswith(('(量 ', '(移轉 ')) and (not 每塊加起來.是重量(格(x)[-1]))]
        行們 += 行成事實.讀(re.sub('^(Each)(?= weighs? )', f"\\1 {詞形.單(有[-1].split(' of ')[0])}", 文) if 有 else 文)
    重的 = [詞形.單(格(x)[0]) for x in 行們 if x.startswith(('(率 ', '(量 ')) and len(格(x)) > 1 and 每塊加起來.是重量(格(x)[1])]
    換手 = [x for x in 行們 if x.startswith(('(移轉 ', '(取分 '))]
    if any((' 外 ' not in x.split('"', 1)[0] for x in 換手)):
        return ''
    幾個的 = [格(x)[-1] for x in 行們 if x.startswith(('(量 ', '(移轉 ')) and (not 每塊加起來.是重量(格(x)[-1]))]
    幾個的 = [頭 if (頭 := 詞形.單(w.split(' of ')[0])) in 重的 else 詞形.單(w) for w in 幾個的]
    if not 重的 or len({*重的}) != len(重的) or {*重的} != {*幾個的} or (len(幾個的) != len(重的)):
        return ''
    return ' and '.join((f"the {(詞形.名詞複數(w) if hasattr(詞形, '名詞複數') else w + 's')}" for w in 重的))

def _說的那種(前: str) -> str:
    們 = {m[1] for m in re.finditer('(?:^|[.] )(?:The |All the |These )?([A-Za-z][a-z]+s) weigh \\d', 前)}
    return 們.pop().lower() if len(們) == 1 else ''

def 問多重(問: str, 前文: str) -> str:
    if (m := re.fullmatch('What area is outside the [a-z]+ but (?:inside|within) the ([a-z]+)\\?', 問.strip())):
        問 = f'What is the remaining area of the {m[1]}?'
    問 = _問有多少水(_問比出來的(問, 前文), 前文) if 問.isascii() else 問
    return _換多重(問, 前文) or 問 if 問.isascii() else 問
_多少的哪個 = re.compile('^(?P<頭>What is) the (?:(?P<甲>[a-z]+er) (?P<屬>[a-z]+)|(?P<屬二>[a-z]+) of the (?P<乙>[a-z]+er))(?P<尾>(?: in [a-z]+)?\\?)$')
_多長的哪個 = re.compile('^(?P<頭>How (?:much does|many [a-z]+ (?:does|[a-z]+ is)|[a-z]+ is)) the (?P<乙>[a-z]+er)(?P<尾>(?: weigh)?(?: in [a-z]+)?\\?)$')
_裡面多少 = re.compile('^How much (?P<物>[a-z]+) (?P<是>is|are|was)(?: there)?(?: (?:inside|present))?(?: (?P<在>in (?:it|the [a-z]+(?: [a-z]+)?)))?(?P<現> now)?\\?$')

def _問有多少水(問: str, 前文: str) -> str:
    import 事實_尺寸
    m = _裡面多少.match(問)
    if not m:
        return 問
    單們 = {w for w in re.findall('(?<=[\\da-z] )[a-z]+', 前文.lower()) if 事實_尺寸.單位倍(w, 'liters')}
    別的 = {裡 for w in 單們 for 裡 in re.findall(f'\\b{w} of ([a-z]+)', 前文.lower())} - {m['物']}
    if 別的 or len(單們) != 1:
        return 問
    return f"How many {min(單們)} of {m['物']} are {(m['在'] if m['在'] and m['在'] != 'in it' else 'in the ' + 箱 if (箱 := _先說的那個(前文)) else 'in it')}{m['現'] or ''}?"

def _問比出來的(問: str, 前文: str) -> str:
    import 尺寸句
    from 概念.重 import 字 as 重的字
    問 = re.sub('^(How old (?:is|was) .+) in years\\?$', '\\1?', 問.strip())
    m = _多少的哪個.match(問) or _多長的哪個.match(問)
    if not m:
        return 問
    g = m.groupdict()
    屬, 哪個 = (g.get('屬') or g.get('屬二'), g.get('甲') or g['乙'])
    屬們 = {*尺寸句.說尺寸的字('屬'), *重的字('名'), 'age'}
    import 螺旋語 as 語
    import 接基本行
    if 屬 and 屬 not in 屬們 or not any((d['原字'] == 哪個 and d['級'] == '比較' for d in 語.取欄(接基本行.基本行(f'The {哪個} box is red.'), '字'))):
        return 問
    東西 = {w for w in re.findall(f'\\bthe {哪個} ([a-z]+)\\b', 前文.lower()) if w not in 屬們 | {'of', 'one', 'is', 'was', 'and', 'than'}}
    if len(東西) != 1:
        return 問
    物 = min(東西)
    return f"{g['頭']} the {屬} of the {哪個} {物}{g['尾']}" if 屬 else f"{g['頭']} the {哪個} {物}{g['尾']}"
_問裡多大 = re.compile('(?P<前>How (?:many|much) [^?]* to (?:cover|tile|pave|fill)) (?P<冠>an?) (?P<大>[\\d./]+[- ][a-z]+ (?:by|x) [\\d./]+[- ][a-z]+) (?P<物>[a-z]+(?: [a-z]+)?)\\?')
_跟另一塊比 = re.compile('(?:How much|By how much) (?P<大>[a-z]+er) is (?:its|the) (?P<屬>[a-z]+)(?: of the (?:first )?[a-z]+)? than (?:the (?P=屬)|that) of an? (?P<物>[a-z]+) with (?P<邊>edges|sides) (?:of length |of |measuring |that are )?(?P<長>(?:[\\d./]+|[a-z]+) [a-z]+)(?: long)?\\?')

def _先說的那個(前文: str) -> str:
    m = re.match('(?:An?|The) ((?:[a-z]+ )*?[a-z]+) (?:originally |now )?(?:is|was|has|had|holds?|held|contains|contained|measures)\\b', 前文)
    return m[1] if m else ''

def 問裡說多大(問: str, 前文: str='') -> list:
    if (均 := re.fullmatch('(What is the (?:average|mean) [^?\\d]*?),? (?:if|when|given that) ([a-z0-9][^?]*\\d[^?]*|[^?]*\\d[^?]*)\\?', 問.strip())):
        return [均[2][0].upper() + 均[2][1:] + '.', 均[1] + '?']
    if (比 := _跟另一塊比.fullmatch(問.strip())):
        大, 屬, 物 = (比['大'], 比['屬'], 比['物'])
        if (甲 := _先說的那個(前文).split()[-1:]) and 甲 != [物]:
            return [f"A {物} has {比['邊']} of {比['長']}.", f'How much {大} is the {屬} of the {甲[0]} than the {屬} of the {物}?']
        return [f"A second {物} has {比['邊']} of {比['長']}.", f'How much {大} is the {屬} of the first {物} than the {屬} of the second {物}?']
    m = _問裡多大.fullmatch(問.strip())
    return [f"{m['冠'].capitalize()} {m['物']} is {m['大'].replace('-', ' ')}.", f"{m['前']} the {m['物']}?"] if m else [問]

def 問裡說一個多重(問: str) -> list:
    m = _問重.match(問)
    if not m or not m['每']:
        return [問]
    頭 = re.sub('^(?:the )?\\d+ ', '', m['誰'])
    每 = re.sub(f' (?:{_每})$', '', m['每'].split(' ', 2 if m['每'].startswith('that') else 1)[-1])
    return [問] if ' ' in 頭 else [f'Each {詞形.單(頭)} weighs {每}.', 問[:m.start('每')].rstrip() + 問[m.end('每'):]]
_段 = 字式('一段時間')
_同款 = f"(?:{字式('一樣的一批')}|equal)"
_照樣 = f"(?:all )?(?:work(?:ing|s)? )?at (?:the|a|this|that) (?:same )?(?:{字式('一直一樣的')} )?(?:rate|pace|speed)(?: (?:{_每}|for (?:{_每})|as before)(?: [a-z]+)?)?"
_頭照樣 = re.compile(f'^(?:{_照樣}|(?:{_每}) [a-z]+), (?P<問>how .+)$', re.I)
_那種 = re.compile(f'\\b(?P<幾>\\d+|[a-z]+) (?:of (?:these|those|the same|the)|such|{_同款}|(?:such|of these) {_同款}) (?P<群>[a-z]+s)\\b')
_多少水 = re.compile('^How (?:much|many [a-z]+ of) (?P<物>[a-z]+) (?P<後>(?:can|could|will|would|do|did) .+)$')
_尾照樣 = re.compile(f'^(?P<問>How .+?),? (?:{_照樣}|(?<=s )(?:{_每}) [a-z]+(?<!hour)(?<!minute)(?<!day))\\?$')
_幾小時內 = re.compile(f'^In how many (?P<時>(?:{_段})s) (?P<助>do|can|could|will|would) (?P<誰>\\d+ [a-z]+s) (?P<做>[a-z]+ .+)\\?$')
_每一台 = re.compile(f'\\bdoes (?:{_每}) (?P<誰>[a-z]+) (?=[a-z]+ (?:(?:in|an?|{_每}) ))')

def 問一起做(問: str, 行們: list) -> str:
    號們 = [x.split(' ')[1] for x in 行們 if x.startswith('(源 ') and ' 一起做 ' in x]
    if not 號們 or not 問.isascii():
        return 問
    新 = m['問'][0].upper() + m['問'][1:] if (m := _頭照樣.match(問)) else 問
    新 = f"{m['問']}?" if (m := _尾照樣.match(新)) else 新
    新 = _那種.sub(lambda m: f"{m['幾']} {m['群']}", 新)
    if (m := _幾小時內.match(新)):
        新 = f"How many {m['時']} {m['助']} {m['誰']} take to {m['做']}?"
    import 單位換算
    import 看表
    帳 = 看表.指揮帳(行們)
    句們 = {號.split('.')[0] for 號 in 號們}
    事們 = [f for f in 帳.事實 if f[1].split('.')[0] in 句們]
    做 = {str(f[5]) for f in 事們 if f[0] == '做量' and 詞形.單(str(f[5])) not in _段.split('|')}
    if (多少 := _多少水.match(新)) and len(做) == 1 and (單 := [*做][0].split('·of·')[0]) and (單位換算.單位(單) is not None):
        return f"How many {單} {多少['後']}"
    群 = {詞形.單(帳.提過[f[4]].字.lower()) for f in 事們 if f[0] == '量' and f[4] in 帳.提過}
    if (每 := _每一台.search(新)) and 群 == {每['誰']}:
        return 新[:每.start()] + f"does one {每['誰']} " + 新[每.end():]
    return 新
