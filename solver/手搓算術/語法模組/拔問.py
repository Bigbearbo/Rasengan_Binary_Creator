# -*- coding: utf-8 -*-
import functools, json, os, re
誰的 = {'his': 'he', 'her': 'she', 'their': 'they'}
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

def 問頭() -> str:
    return _問頭()

def 命令式() -> str:
    return _或('命令')

def 命令詞() -> list:
    return list(_字()['命令'])

def 是問(句: str) -> bool:
    return bool(re.match(f'(?i){_問頭()} ', 句.strip()))

def _是吩咐(句: str) -> bool:
    import 文法部件
    根 = next((t for t in 文法部件.剖(句 + '.') if t.dep_ == 'ROOT'), None)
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

def _數的物(身: str, 人=False) -> list:
    from 基本 import 讀
    import 螺旋語 as 語
    import 題文正規
    出 = []
    for 句 in 題文正規.切句(身):
        行 = 讀(句)
        數的 = {d['跟'] for d in 語.取欄(行, '數') if re.fullmatch('\\d+', d['值']) and d['原字'].lower() not in ('a', 'an')}
        出 += [d['原字'].lower() for d in 語.取欄(行, '詞') if d['號'] in 數的 and (d['型別'] == '人') == 人 and (d['型別'] not in ('時間', '錢'))]
    return list(dict.fromkeys(出))

def _做出什麼(身: str) -> list:
    from 基本 import 讀
    import 螺旋語 as 語
    import 題文正規
    出 = []
    for 句 in 題文正規.切句(身):
        行 = 讀(句)
        動 = {d['號']: d['原形'] for d in 語.取欄(行, '動')}
        數的 = {d['跟'] for d in 語.取欄(行, '數') if re.fullmatch('\\d+', d['值']) and d['原字'].lower() not in ('a', 'an')}
        名 = {d['號']: d['原字'].lower() for d in 語.取欄(行, '詞') if d['型別'] not in ('時間', '錢')}
        出 += [(名[r['誰']], 動[r['號']]) for r in 語.取欄(行, '角') if r['角色'] == '受' and r['號'] in 動 and (r['誰'] in 名) and (r['誰'] in 數的)]
    return list(dict.fromkeys(出))

def _問名詞(身文: str, 問: str) -> str:
    式 = f"^What (?:is|was|will be) (?:(?P<誰>its|his|her|their|the|the [a-z]+'s|[A-Z][a-z]+'s) )?(?P<總>(?:total|combined|full|entire|overall) )?(?P<名>{'|'.join((w for 們 in _字()['名詞'].values() for w in 們))})(?P<尾>(?: (?:in|for|on|now|after|over|per) ?[^?]*)?)\\?$"
    if (合 := re.fullmatch('What (?:is|was) their (?:combined|total|combined total) (?:output|production|yield|total)(?: in (?P<物>[a-z]+))?\\?', 問)):
        做的 = [x for x in _做出什麼(身文) if not 合['物'] or x[0] == 合['物']]
        if len(做的) == 1:
            return f'How many {做的[0][0]} do they {做的[0][1]} altogether?'
    if not (m := re.match(式, 問)):
        return ''
    種 = next((k for k, 們 in _字()['名詞'].items() if m['名'] in 們))
    if 種 == '幾個人':
        們 = _數的物(身文, 人=True)
        if m['尾'].strip() not in ('', 'now'):
            return ''
        return f"How many {(們[0] if len(們) == 1 else 'people')} are there {('now' if m['尾'] else 'in total')}?" if 們 else ''
    物們, 誰 = (_數的物(身文), (m['誰'] or '').strip())
    主 = {'its': 'it', 'his': 'he', 'her': 'she', 'their': 'they'}.get(誰, 誰.removesuffix("'s"))
    if len(物們) != 1 or 主 in ('', 'the'):
        return ''
    助 = 'do' if 主 == 'they' else 'does'
    return f"How many {物們[0]} {助} {主} {('make' if 種 == '做出幾個' else 'have')}{(' altogether' if m['總'] and 種 == '手上幾個' else '')}{m['尾']}?"

def _問錢名詞(身文: str, 問: str) -> str:
    表 = _字()['錢的名詞']
    m = re.fullmatch(f"What (?:is|was|will be) (?P<誰>his|her|their|[A-Z][a-z]+'s) (?P<修>(?:total|full|final|overall|remaining|new|current|entire) )?(?P<名>{'|'.join((w for 們 in 表.values() for w in 們))})(?P<尾> now| in total)?(?:,? in dollars)?\\?", 問)
    if not m or not re.search('(?i)\\$|\\bdollars?\\b', 身文):
        return ''
    主 = {'his': 'he', 'her': 'she', 'their': 'they'}.get(m['誰'], m['誰'].removesuffix("'s"))
    助 = 'do' if 主 == 'they' else 'does'
    if m['名'] in 表['剩多少']:
        return f"How much money {助} {主} have {('left' if m['修'] and m['修'].strip() == 'remaining' else 'now')}?"
    return f"How much {助} {主} spend{(' in total' if m['修'] else '')}?"

def _付了錢(身: list) -> bool:
    import 接基本行
    import 螺旋語 as 語
    動們 = {d['原形'] for 句 in 身 for d in 語.取欄(list(接基本行.基本行(句)), '動')}
    return not 動們 & {'return', 'refund', 'lend', 'borrow', 'owe', 'repay'} and (not any(('back' in 句.lower().split() for 句 in 身)))

def 平常問(題: str) -> str:
    import 題文正規
    if re.search('[\\u4e00-\\u9fff]', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    *身, 問 = 題文正規.切句(找問(' '.join([*身, (換過 := re.sub(_字()['也是問'], 'Find ', 問))]))) or ['']
    問 = re.sub('\\ba single (?=[a-z]+)', 'one ', re.sub(f"(?i){_字()['幾個的說法']}", 'number of ', 問))
    問 = re.sub(' ?, ?at the same (?:rate|price) ?, ?', ' ', 問)
    問 = re.sub(f"(?i){_字()['裝完以後']}", '', ' '.join(re.sub(f"(?i){_字()['照舊的話']}", ' ', 問).split()).replace(' ?', '?'))
    拿掉了 = ' individual ' in 問 and (not re.search('(?i)\\bindividual', ' '.join(身)))
    if 拿掉了:
        問 = re.sub('\\bindividual (?=[a-z]+s\\b)', '', 問)
    問 = re.sub('^((?:What|How much) (?:is|was) [^?]*?\\b(?:price|allowance|cost|total)\\b[^?]*?),? in dollars\\?$', '\\1?', 問[:1].upper() + 問[1:])
    問 = re.sub("^(How much (?:is|was) [^?]*?'s) (?:full|whole|entire|total) ", '\\1 ', 問)
    身文 = ' '.join(身)
    原問 = 題文正規.切句(題)[-1:]
    if (換問 := _問錢名詞(身文, 問)):
        return f'{身文} {換問}'
    if (換問 := _問名詞(身文, 問)):
        return f'{身文} {換問}'
    for 式, 樣 in _字()['平常問']:
        if not (m := re.match(式, 問)):
            continue
        if ' back' in 問 and 'change' in 樣 and (not _付了錢(身)):
            continue
        格 = {k: v or '' for k, v in m.groupdict().items()}
        if 格.get('動式'):
            import 詞形
            原 = 詞形.動詞原形(格['動式'])
            if not 原 or (格['動式'] in ('is', 'was', 'are', 'were', 'can', 'will', 'would', 'has', 'have', 'had') and 格['動式'] not in ('has', 'have', 'had')):
                return 題
            眾 = 格['誰'].lower() == 'they' or (格['誰'].split()[0] in ('both', 'their') and 格['誰'].endswith('s'))
            格['原動'], 格['助式'] = (原, 'do' if 格['動式'] == 原 and 眾 else 'did' if 格['動式'] not in (原, 原 + 's', 原 + 'es', 'has', 原[:-1] + 'ies') else 'does')
            格['小誰'] = 格['誰'] if 格['誰'].split()[0] not in ('Each', 'Every', 'The', 'His', 'Her', 'He', 'She', 'They') else 格['誰'][:1].lower() + 格['誰'][1:]
        格['空物'] = f" {格['物']}" if 格.get('物') else ''
        格['錢物'] = 格['空物'] or (' money' if re.search('(?i)\\$|\\b(?:dollars?|cents?)\\b', 身文) else '')
        if 格.get('物單'):
            import 詞形通用
            格['多物'] = 詞形通用.生(格['物單'], 'n', '複')
            if not re.search(f"\\b{格['多物']}\\b", 身文):
                return 題
        格['主'] = {'its': 'it', 'his': 'he', 'her': 'she'}.get(格.get('主的', ''), 格.get('主的', '').removesuffix("'s"))
        格['形'] = _字()['屬性'].get(格.get('屬性', ''), '')
        格['總尾'] = ' in total' if 格.get('總') else ''
        格['助誰'] = {'his': 'does he', 'her': 'does she', 'its': 'does it', 'their': 'do they'}.get(格.get('誰的', ''), '')
        格['去誰'] = 格['助誰'].replace('does', 'did').replace('do ', 'did ')
        格['助動'] = 'do' if 格.get('誰') == 'they' else 'does'
        格['助有'] = 'did' if 格.get('有') == 'had' else 'do' if 格.get('誰') == 'they' else 'does'
        if '{物}' in 樣 and '物' not in 格:
            物們 = _數的物(身文)
            if len(物們) != 1 or re.search('(?i)[$¢]|\\b(?:dollars?|cents?|costs?|price[sd]?|pays?|paid)\\b', 身文):
                return 題
            格['物'] = 物們[0]
        if '{大}' in 樣:
            if 格.get('樣'):
                格['樣動'] = {'weight': 'weigh'}.get(格['樣'], 'cost')
                頭 = {k: 格[k].split()[-1] for k in ('甲', '乙')}
                數 = [re.findall(f"(?i)\\b{頭[k]} {格['樣動']}(?:s|ed)? \\$?(\\d+)\\b", 身文) for k in ('甲', '乙')]
            else:
                數 = [re.findall(f'(?i)\\b(\\d+) (?:[a-z]+ )?{格[k]}\\b', 身文) for k in ('甲', '乙')]
            if any((len(x) != 1 for x in 數)):
                return 題
            格['大'], 格['小'] = (格['甲'], 格['乙']) if int(數[0][0]) >= int(數[1][0]) else (格['乙'], 格['甲'])
        換好 = 樣.format(**格)
        return f'{身文} {換好[:1].upper()}{換好[1:]}'.strip()
    return f'{身文} {問}'.strip() if 原問 and (換過 != 原問[0] or (問 != 題文正規.切句(找問(原問[0]))[-1] and re.search(f"(?i){_字()['照舊的話']}|{_字()['裝完以後']}", 原問[0])) or 拿掉了 or ('number of' in 問 and 'number of' not in 原問[0])) else 題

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
    if (m := re.fullmatch('(?i)how many ((?:[a-z-]+ ){0,2}[a-z]+s) (is|are|was|were) ((?:still )?(?:in|on|at|inside|beside|under|near|behind)\\b.*)', 量)):
        return [_大(f'x {m[1]} {m[2]} {m[3]}')]
    if (m := re.fullmatch('(?i)how many ([a-z]+) ([a-z]+) (is|are|was|were) (.+?)( in total| altogether)?', 量)):
        import 單位換算
        import 尺寸句
        if (單 := 單位換算.單位(m[1].lower())) and 單.dim.startswith('長度') and (m[2].lower() in 尺寸句.說尺寸的字('形')):
            return [_大(f"{m[4]} {m[3]} x {m[1]} {m[2]}{m[5] or ''}")]
    if (m := re.fullmatch("(?i)(?:(.+?)(?:'s|(?<=s)')|(his|her|their)) (?:current |present )?age( .+)?", 量)):
        主 = m[1] or 誰的[m[2].lower()]
        return [_大(f"{主} {('are' if 主 == 'they' else 'is')} x years old{m[3] or ''}")]
    if (m := re.fullmatch(f"(?i)the (?:{_或('加起來')} )?(?:cost|price) of (.+)", 量)):
        塊 = next(文法部件.剖(m[1]).noun_chunks, None)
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
    文 = 文法部件.剖('the ' + 體)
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
        子文 = 文法部件.剖(餘)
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
    子文 = 文法部件.剖(尾巴)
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
