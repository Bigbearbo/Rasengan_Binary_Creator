# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
import 題文正規
from 讀者寫行 import 字表

def 照題(題: str) -> str:
    from 概念 import 也一樣, 能做幾個, 說話的人
    題 = 能做幾個.照題(也一樣.照題(題))
    if (新 := 說話的人.照題(題)) != 題:
        return 新
    表 = 字表()['代名詞']
    if re.search('\\bI\\b', 題) and '"' not in 題 and (not re.search('(?i)\\byou(?:r|rs)?\\b', 題)):
        換 = {'I': 'you', 'my': 'your', 'My': 'Your', 'me': 'you', 'mine': 'yours', 'myself': 'yourself'}
        題 = re.sub('\\bI am\\b', 'you are', re.sub('\\bI was\\b', 'you were', re.sub('\\bam I\\b', 'are you', 題)))
        題 = re.sub('\\b(?:I|my|My|me|mine|myself)\\b', lambda m: 換[m[0]], 題)
        return re.sub('(^|[.?!] )you\\b', '\\1You', 題)
    if re.search('\\bwe\\b', 題, re.I) and '"' not in 題 and (not re.search('\\b(?:they|them|their|he|she|his|her|him|you|your|my|me)\\b', 題, re.I)) and (not _有別的人(題)):
        換 = {'we': 'the kids', 'our': 'their', 'us': 'them', 'ours': 'theirs'}
        首 = re.search('\\b[Ww]e\\b', 題)
        代 = lambda t: re.sub('\\b(?:we|our|us|ours)\\b', lambda m: 換[m[0].lower()][:1].upper() + 換[m[0].lower()][1:] if m[0][0].isupper() else 換[m[0].lower()], t, flags=re.I)
        群 = 字表()['沒有名字的叫']['他們']
        return 代(題[:首.start()]) + (群 if 首[0][0] == 'W' else 群[0].lower() + 群[1:]) + 代(題[首.end():])
    頭 = re.match('[A-Za-z]+', 題)
    if 頭 and 頭[0] != 'They' and (not 表.get(頭[0].lower(), {}).get('性別')) and (先 := next((m for m in re.finditer('[A-Za-z]+', 題) if 表.get(m[0].lower(), {}).get('性別')), None)) and (先[0] in ('he', 'she') or (先[0] in ('He', 'She') and (not _前面有活的(題[:先.start()])))):
        頭 = 先
    性 = 表.get(頭[0].lower(), {}).get('性別') if 頭 else None
    們 = bool(頭) and 頭[0] == 'They'
    if not (性 or 們) or (們 and re.search('(?i)\\b(?:he|she|his|her|him|we|us|our)\\b', 題)) or (not 們 and any((d.get('性別', 性) != 性 for w in re.findall('[a-z]+', 題.lower()) if (d := 表.get(w)) and '人' in d.get('類', ())))):
        return 題
    叫 = 字表()['沒有名字的叫']['他們' if 們 else 性]
    import 句子成分
    if not 們 and 頭[0] in ('His', 'Her') and (頭.start() == 0) and (同句 := _後面才說名字(題)):
        return 同句 + "'s" + 題[頭.end():]
    主人們 = {m[1] for m in re.finditer("\\b([A-Z][a-z]+)'s\\b", 題[:頭.start()]) if 句子成分.是人名(m[1])}
    if len(主人們) == 1 and (not 們) and (not _前面有活的(題[:頭.start()])):
        叫 = min(主人們)
        return 題[:頭.start()] + 叫 + ("'s" if 頭[0] in ('His', 'Her') else '') + 題[頭.end():]
    if 們 and _有別的人(題) or (not 們 and (_前面有人(題, 頭.start()) or _問到名字(題) or re.search(f'\\b{叫}\\b', 題))):
        return 題
    的 = "'s" * (頭[0] in ('His', 'Her'))
    前 = re.sub('((?:^|[.?!] )[A-Z][a-z]+) $', '\\1, ', 題[:頭.start()])
    return 前 + 叫 + 的 + 題[頭.end():]

def _後面才說名字(題: str) -> str:
    import 基本
    import 句子成分
    名們 = {w for w in re.findall('\\b([A-Z][a-z]+)\\b', 題) if 句子成分.是人名(w)}
    句 = 題文正規.切句(題)[0]
    if len(名們) != 1 or (名 := min(名們)) not in re.findall('\\b[A-Z][a-z]+\\b', 句):
        return ''
    人 = [d for d in 語.取欄(基本.讀(句), '詞') if d['型別'] == '人' and d['位'] and (句[:int(d['位'])] in ('His ', 'Her '))]
    return 名 if 人 and f"{名}'s" not in 句 else ''

def _前面有活的(前文: str) -> bool:
    import 基本
    for 句 in 題文正規.切句(前文):
        行 = 基本.讀(句)
        做的 = {r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '主'}
        if any((d['位'] and (not 句[int(d['位']) + len(d['原字']):].startswith("'s")) and (d['型別'] in ('人', '一群人', '動物') or (d['型別'] == '不明' and d['號'] in 做的)) for d in 語.取欄(行, '詞'))):
            return True
    return False

def _前面有人(題: str, 到: int) -> bool:
    import 基本
    起 = 0
    for 句 in 題文正規.切句(題):
        起 = 題.find(句, 起)
        if 起 < 0 or 起 >= 到:
            return False
        if any((d['型別'] == '人' and d['單複'] != '多' and d['位'] and (起 + int(d['位']) < 到) for d in 語.取欄(基本.讀(句), '詞'))):
            return True
        起 += len(句)
    return False

def _問到名字(題: str) -> bool:
    import 句子成分
    問 = (題文正規.切句(題) or [''])[-1]
    return any((句子成分.是人名(w) for w in re.findall('\\b[A-Z][a-z]+\\b', 問[1:])))

def _有別的人(題: str, 只看一個的: bool=False) -> bool:
    import 基本
    for 句 in 題文正規.切句(題):
        for d in 語.取欄(基本.讀(句), '詞'):
            if d['型別'] in ('人', '一群人') and (not (只看一個的 and d['單複'] == '多')) and (not (d['位'] and re.search('\\bfor (?:the|their|our|a|an) (?:[a-z]+ )?$', 句[:int(d['位'])]))):
                return True
    return False
