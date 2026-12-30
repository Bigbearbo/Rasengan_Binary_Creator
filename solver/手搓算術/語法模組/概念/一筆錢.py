# -*- coding: utf-8 -*-
import re
from functools import lru_cache
_錢的老大 = {'payment.n.01', 'cost.n.01', 'regular_payment.n.01', 'charge.n.03', 'bill.n.02', 'statement.n.04'}

@lru_cache(None)
def 是一筆錢(字: str) -> bool:
    from 詞網帳 import wn
    return 字 not in ('price', 'cost', 'value') and any((_錢的老大 & {h.name() for 路 in s.hypernym_paths() for h in 路} for s in wn.synsets(字, 'n')[:3]))

def _換一句(句: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    行 = list(接基本行.基本行(句))
    動們, 詞們 = ([d for d in 語.取欄(行, '動') if d['位'].isdigit()], {d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()})
    角, 數們 = (語.取欄(行, '角'), [d for d in 語.取欄(行, '數') if d['位'].isdigit()])
    if len(動們) != 1 or 動們[0]['原形'] != 'be':
        return ''
    動 = 動們[0]
    主 = [詞們[r['誰']] for r in 角 if r['號'] == 動['號'] and r['角色'] == '主' and (r['誰'] in 詞們)]
    if len(主) != 1 or not 是一筆錢(主[0]['原形']):
        return ''
    起, 迄 = (int(動['位']), int(動['位']) + len(動['原字']))
    主尾 = int(主[0]['位']) + len(主[0]['原字'])
    if 句.endswith('?'):
        多 = 句[:起].strip().removeprefix('What').removeprefix('How much').strip()
        if 主尾 < 迄 or 多 not in ('', 'more', 'less'):
            return ''
        合 = any((r['角色'] == '共' for r in 角)) or 主[0]['單複'] == '多'
        助 = 'do' if 主[0]['單複'] == '多' else 'does'
        後 = ' in all?' if 合 else 句[主尾:]
        return f"How much {多 + ' ' * bool(多)}{助} {句[迄:主尾].strip()} cost{後}"
    if 主尾 + 1 != 起:
        return ''
    乙們 = {號 for 號, d in 詞們.items() if d['原形'] == 主[0]['原形'] and int(d['位']) > 迄}
    倍們 = [d for d in 數們 if d['怎麼跟'] == '倍' or d['跟'] in 乙們]
    同 = [d for d in 語.取欄(行, '字') if d['位'].isdigit() and int(d['位']) > 迄 and ('指前面那個' in 字的用處(d['原字']))]
    if len(倍們) == 1 and 乙們:
        d = 倍們[0]
        幾 = 句[迄:int(d['位']) + len(d['原字'])].strip()
        後 = 句[int(d['位']) + len(d['原字']):].split()
        while 後 and 後[0] in ('times', 'of', 'as', 'much'):
            幾 += ' times' * (後.pop(0) == 'times')
        return f"{句[:起]}costs {幾} as much as {' '.join(後)}"
    if 同 and 乙們 and (not 數們):
        return f"{句[:起]}costs 1 times as much as{句[int(同[0]['位']) + len(同[0]['原字']):].removeprefix(' as')}"
    return '' if 倍們 or 同 else f'{句[:起]}costs{句[迄:]}'

def _付多少(問: str, 名們: list) -> str:
    import 接基本行
    import 螺旋語 as 語
    from 基本.查 import 動作類
    if not 問.startswith('How much ') or len(名們) < 2:
        return ''
    行 = list(接基本行.基本行(問))
    動們 = [d for d in 語.取欄(行, '動')]
    角們 = 語.取欄(行, '角')
    if len(動們) != 1 or 動們[0]['原形'] != 'pay' or any((r['角色'] not in ('主', '受', '共', '內', '處', '量') for r in 角們 if r['號'] == 動們[0]['號'])):
        return ''
    字 = {d['號']: d['原字'] for 種 in ('詞', '代') for d in 語.取欄(行, 種)}
    誰 = {字.get(r['誰'], '') for r in 角們 if r['號'] == 動們[0]['號'] and r['角色'] == '主'}
    主們 = {m[1] if (m := re.match("([A-Z][a-z]+)'s ", x)) else '' for x in 名們} - {''}
    問的 = next(iter(誰), '')
    if 問的 in 主們 and len(主們) > 1 and all(("'s " in x for x in 名們)):
        他的 = [x for x in 名們 if x.startswith(f"{問的}'s ")]
        return f'How much does {他的[0]} cost?' if len(他的) == 1 else ''
    if len(誰) != 1 or (問的 == 'they' and len(主們) == 1) or (問的 != 'they' and (len(主們) > 1 or (問的[:1].isupper() and 主們 and (主們 != {問的})))):
        return ''
    if len(主們) == len(名們) and len((東西 := {x.partition("'s ")[2] for x in 名們})) == 1:
        return f'How much do the {len(名們)} {東西.pop()}s cost in all?'
    們 = [x if re.match("[A-Z][a-z]+'s ", x) else x[:1].lower() + x[1:] for x in 名們]
    return f"How much do {', '.join(們[:-1])} and {們[-1]} cost in all?"

def 照題(題: str) -> str:
    import 題文正規
    if not re.search('\\$|\\bdollars\\b', 題) or not re.search('\\b(?:is|was) (?:\\S+ )*?(?:than|times|twice|double|half|same|much)\\b|\\b(?:pay|more is [^?]*)\\?$|\\bpay [^.]*\\?$', 題):
        return 題
    句們 = 題文正規.切句(題)
    出 = [_換一句(x) for x in 句們[:-1]]
    if not all(出):
        return 題
    名們 = [x.partition(' costs ')[0] for x in 出]
    問 = _換一句(句們[-1]) or _付多少(句們[-1], 名們)
    if not 問:
        return 題
    if len(名們) == 2 and (m := re.fullmatch('How much (?:more|less) does (.+) cost\\?', 問)) and (' than ' not in 問):
        尾 = lambda x: x.split()[1:]
        別 = [x for x in 名們 if 尾(x) != 尾(m[1])]
        if len(別) != 1:
            return 題
        問 = f'{問[:-1]} than {別[0][:1].lower() + 別[0][1:]}?' if "'s " not in 別[0] else f'{問[:-1]} than {別[0]}?'
    新題 = ' '.join([*出, 問])
    主們 = {w for w in re.findall("\\b([A-Z][a-z]+)'s ", 新題)}
    if re.search('(?i)\\b(?:her|his) ', 新題) or len(主們) == 1:
        if len(主們) > 1 or len({w.lower() for w in re.findall('(?i)\\b(?:her|his)\\b', 新題)}) > 1:
            return 題
        新題 = re.sub("\\b(?:[Hh]er|[Hh]is|[A-Z][a-z]+'s) ", 'the ', 新題)
        新題 = re.sub('(^|[.?] )the ', '\\1The ', 新題)
    return 新題
_元 = '(?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)'
_花錢做 = f'(?P<誰>(?:The |A |An )?[A-Za-z]+) (?:spends?|spent) (?P<錢>{_元}) (?P<進>[a-z]+ing) (?:each|every) (?P<物>[a-z]+)(?:,? and (?P<後>[a-z]+ [^,]+))?\\.'
_要花錢做 = f'It (?:costs?|cost) (?:(?P<誰>(?:the |a |an )?[A-Za-z]+) )?(?P<錢>{_元}) to (?P<原>[a-z]+) (?:each|every|a|an|one) (?P<物>[a-z]+)(?:,? and (?P<後>(?:he|she|they) [^,]+))?\\.'

def 做一個花多少(題: str) -> str:
    import 詞形
    import 題文正規
    from 基本.查 import 動作類
    句們 = 題文正規.切句(題)
    出 = []
    for 句 in 句們:
        m = re.fullmatch(_花錢做, 句) or re.fullmatch(_要花錢做, 句)
        g = m.groupdict() if m else {}
        原 = g.get('原') or 詞形.動詞原形(g['進']) if m else ''
        if not 原 or 動作類(原) != '做出':
            出.append(句)
            continue
        出.append(f"Each {m['物']} costs {m['錢']} to {原}.")
        if g.get('後'):
            出.append((m['後'][:1].upper() + m['後'][1:] if not g.get('進') else f"{m['誰']} {m['後']}") + '.')
    return ' '.join(出) if 出 != 句們 else 題
