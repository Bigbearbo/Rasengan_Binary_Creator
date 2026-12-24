# -*- coding: utf-8 -*-
import functools, json, os, re
_夾 = os.path.dirname(os.path.abspath(__file__))

@functools.lru_cache(None)
def _字() -> dict:
    d = json.load(open(os.path.join(_夾, '拔問.json'), encoding='utf-8'))
    import 文法部件
    殼 = os.path.join(os.path.dirname(os.path.abspath(文法部件.__file__)), '英文階梯', '概念表_分', '問句殼.jsonl')
    d['命令'] = next((x['命令詞'] for x in map(json.loads, open(殼, encoding='utf-8')) if '命令詞' in x))
    return d

def _或(*名) -> str:
    return '(?:' + '|'.join((re.escape(w) for k in 名 for w in sorted(_字()[k], key=len, reverse=True))) + ')'

def _問頭() -> str:
    return f"(?:{_或('客氣話')} )*(?:{_或('命令')}|{_或('問是什麼')})"

def 是問(句: str) -> bool:
    return bool(re.match(f'(?i){_問頭()} ', 句.strip()))

def _是吩咐(句: str) -> bool:
    import 文法部件
    根 = next((t for t in 文法部件._剖(句 + '.') if t.dep_ == 'ROOT'), None)
    return 根 is not None and (根.i == 0 or 根.tag_ == 'VB') and (not any((c.dep_ in ('nsubj', 'nsubjpass', 'expl') for c in 根.children)))

def 拿掉吩咐(題: str) -> tuple:
    import 數詞
    m = re.fullmatch('(?i)(.*[?.]) ?\\(?round(?: (?:your|the) answer)?(?: off)? to (?:the )?(?:(?P<n>\\d|one|two|three) decimal places?|nearest (?P<近>whole number|integer|tenth|hundredth|cent))\\.?\\)?\\.?', ' '.join(題.split()))
    if not m:
        return (題, None)
    if m['近']:
        近 = m['近'].lower().replace('cent', 'hundredth')
        分 = 數詞.分母值.get(近) or 數詞.倍.get(近.removesuffix('th')) or 1
        return (m[1], len(str(分)) - 1)
    return (m[1], int(數詞.個.get(m['n'].lower(), m['n'])))

def 找問(題: str) -> str:
    import 題文正規
    題 = ' '.join(題.split())
    if (m := re.fullmatch('(.*\\?) ?\\(([A-Z][^()?]*?)\\.?\\)\\.?', 題)):
        前, 說 = (m[1], m[2])
        句 = 題文正規.切句(前, '縮寫合併')
        if not _是吩咐(說):
            題 = ' '.join([*句[:-1], 說 + '.', 句[-1]])
    句 = 題文正規.切句(題, '縮寫合併')
    尾 = 句[-1]
    if 尾.endswith('?') or not 尾.endswith('.'):
        return 題
    if (m := re.search(f'(?i)(?:^|, (?:and )?){_問頭()} (?=(?:the|how|his|her|their|its|[A-Z]))', 尾)):
        頭, 後 = (尾[:m.start()], 尾[m.end():-1])
        問 = 後 if re.match('(?i)how (?:many|much|old)\\b', 後) else 'what is ' + 後
        句[-1] = f'{頭}, {問}?' if 頭 else f'{問[0].upper()}{問[1:]}?'
    elif re.match('(?i)how (?:many|much|long|far|old)\\b', 尾) or re.search('(?i), how (?:many|much) \\w+', 尾):
        句[-1] = 尾[:-1] + '?'
    return ' '.join(句)

def _大(s: str) -> str:
    s = ' '.join(s.split()).strip(' ,')
    return (s if s.startswith('x ') else s[:1].upper() + s[1:]) + '.'

def 放x(問句: str) -> list:
    import 文法部件
    尾 = 問句.strip().rstrip('?.')
    if (m := re.match(f'(?i){_問頭()} ', 尾)):
        量 = 尾[m.end():]
    elif re.match('(?i)how (?:many|much|old) ', 尾):
        量 = 尾
    else:
        return []
    if (m := re.fullmatch("(?i)(?:(.+?)(?:'s|(?<=s)')|(his|her|their)) (?:current |present )?age( .+)?", 量)):
        主 = m[1] or {'his': 'he', 'her': 'she', 'their': 'they'}[m[2].lower()]
        return [_大(f"{主} {('are' if 主 == 'they' else 'is')} x years old{m[3] or ''}")]
    if (m := re.fullmatch(f"(?i)the (?:{_或('加起來')} )?(?:cost|price) of (.+)", 量)):
        塊 = next(文法部件._剖(m[1]).noun_chunks, None)
        多 = bool(re.search('(?i)\\band\\b', m[1])) or (塊 is not None and 塊.root.tag_ in ('NNS', 'NNPS'))
        if 多 and (not re.match(f"(?i)the {_或('加起來')} ", 量)):
            return []
        return [_大(f"{m[1]} {('cost' if 多 else 'costs')} x dollars{(' in total' if 多 else '')}")]
    if (m := re.fullmatch('(?i)(?:the age of (.+?)|how old (.+?) (?:is|are))( now)?', 量)):
        return [_大(f"{m[1] or m[2]} is x years old{m[3] or ''}")]
    if (m := re.fullmatch(f"(?i)the {_或('還在')} {_或('幾個')} of ([a-z]+)( .+)?", 量)):
        return [_大(f"x {m[1]} are left{m[2] or ''}")]
    加 = bool(re.search(f"(?i)^(?:the )?(?:\\w+ )?{_或('加起來')}\\b", 量))
    if (m := re.match(f"(?i)(?:the )?(?:{_或('加起來', '可以不管')} )*{_或('幾個', '多少')} of ", 量)):
        體 = 量[m.end():]
        if re.match('(?i)(?:the|his|her|its|their|\\d)\\b', 體):
            return []
    elif (m := re.match('(?i)how (?:many|much) (?=[a-z])', 量)):
        體 = 量[m.end():]
        if re.search('(?i)\\b(?:do|does|did|is there|are there|was there|were there|(?:will|would|can|could|should|must) (?:he|she|they|it|[A-Z]\\w+))\\b', 體):
            return []
    elif (m := re.match(f"(?i)the (?:{_或('加起來')} )?amount (?=[A-Za-z]+ (?:\\w+ )?(?!of\\b)\\w+)", 量)):
        體 = 'dollars ' + 量[m.end():]
    else:
        return []
    體 = re.sub(f"(?i)^{_或('錢')}\\b", 'dollars', 體)
    if re.match(f"(?i)(?:the )?(?:{_或('加起來', '可以不管')} )*amount of (?!money|dollars|cash)", 量):
        return []
    文 = 文法部件._剖('the ' + 體)
    頭 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    if 頭 is None:
        return []
    if 頭.pos_ not in ('NOUN', 'PROPN'):
        名 = next((c for c in 文.noun_chunks), None)
        if 名 is None or 名.start != 0:
            return []
        頭 = 名.root
        後 = 文[名.end:]
        子 = None
    else:
        子 = next((c for c in 頭.children if c.dep_ in ('relcl', 'acl')), None)
        名末 = min([c.left_edge.i for c in 頭.children if c.i > 頭.i and c.dep_ in ('relcl', 'acl', 'prep', 'advmod', 'npadvmod', 'amod', 'punct')], default=len(文))
        名, 後 = (文[0:名末], 文[名末:])
    物 = ' '.join((t.text for t in 文[1:後.start])) if len(後) else ' '.join((t.text for t in 文[1:]))
    物 = 物.replace(" '", "'").replace(' - ', '-')
    尾巴 = 後.text if len(後) else ''
    if not 尾巴:
        return []
    共 = ' in total' if 加 and (not re.search('(?i)\\b(?:in total|in all|altogether|together|combined)\\b', 尾巴)) else ''
    if 尾巴.lower().startswith('that ') and len(後) > 2 and (後[1].pos_ == 'NOUN'):
        pass
    elif (m := re.match('(?i)(?:that|who|which) (?=(?:\\w+ly )?(?:is|are|was|were|has|have|had|will|can|could|would|remain|\\w+ed\\b|\\w+s?\\b))', 尾巴)):
        餘 = 尾巴[m.end():]
        子文 = 文法部件._剖(餘)
        if len(子文) and 子文[0].pos_ in ('VERB', 'AUX', 'ADV'):
            return [_大(f'x {物} {餘}{共}')]
        尾巴 = 餘
    if re.match(f"(?i){_或('還在')}\\b", 尾巴):
        return [_大(f"x {物} {('are' if 頭.tag_ in ('NNS', 'NNPS') else 'is')} left" + re.sub(f"(?i)^{_或('還在')}", '', 尾巴))]
    if 後[0].pos_ in ('VERB', 'AUX') and 後[0].tag_ not in ('VBG', 'VBN'):
        return [_大(f"x {物} {('were ' if 後[0].tag_ == 'VBD' and 後[0].pos_ == 'VERB' and (' of ' in 量[:40]) else '')}{尾巴}{共}")]
    if 後[0].tag_ == 'VBN':
        return [_大(f'x {物} were {尾巴}{共}')]
    if 後[0].dep_ == 'prep' or 後[0].pos_ == 'ADP':
        if any((t.pos_ in ('VERB', 'AUX') for t in 後)):
            return []
        return [_大(f'there are x {物} {尾巴}{共}')]
    子文 = 文法部件._剖(尾巴)
    動 = next((t for t in 子文 if t.dep_ == 'ROOT'), None)
    if 動 is None or 動.pos_ not in ('VERB', 'AUX') or (not any((c.dep_ in ('nsubj',) for c in 動.children))):
        return []
    import 問句還原
    import 骨架
    主 = next((c for c in 動.children if c.dep_ == 'nsubj'))
    眾 = 主.tag_ in ('NNS', 'NNPS') or 主.text.lower() in ('they', 'we', 'i', 'you') or any((c.dep_ == 'conj' for c in 主.children))
    助 = [t for t in 子文[主.i + 1:動.i] if t.dep_ in ('aux', 'auxpass', 'neg')]
    if any((t.dep_ in ('neg', 'auxpass') for t in 助)):
        return []
    形 = lambda t: 骨架._原形(t) if 眾 else 問句還原._形('does', 骨架._原形(t))
    左 = 子文[:動.i].text
    字 = 動.text
    if 助 and 助[0].text.lower() in ('will', 'would'):
        左, 字 = (' '.join((t.text for t in 子文[:動.i] if t.i != 助[0].i)), 形(動))
    末 = 動.i + 1
    if 末 + 1 < len(子文) and 子文[末].text.lower() == 'to' and (子文[末 + 1].pos_ == 'VERB') and (子文[末 + 1].dep_ in ('xcomp', 'relcl', 'advcl', 'acl')) and (not any((c.dep_ == 'dobj' for c in 子文[末 + 1].children))):
        後動 = 子文[末 + 1]
        字 = 形(後動) if 骨架._原形(動) == 'have' else f'{字} to {後動.text}'
        末 += 2
    while 末 < len(子文) and 子文[末].dep_ == 'prt':
        字 += ' ' + 子文[末].text
        末 += 1
    右 = 子文[末:].text if 末 < len(子文) else ''
    if 動.text.lower() == 'left' and 助 and (助[-1].text.lower() in ('has', 'have', 'had')):
        左, 字, 右 = (子文[:動.i].text, '', f'left {右}')
    return [_大(f'{左} {字} x {物} {右}{共}')]
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(找問(q), '→', 放x(re.split('(?<=[.!?]) (?=[A-Z])', 找問(q))[-1]))
