# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 句子成分
import 單位換算
import 詞形
import 詞形通用
import 螺旋語 as 語
from 基本.查 import 動作類, 字式, 字的用處, 用處的字
_合 = ',? (?:altogether|in total|in all(?! (?:the|of|those|these|\\d))|combined|together|all together)\\b'
_不問 = '(?i)\\b(?:average|mean|more|fewer|less|than|difference|fraction|percent|percentage|ratio|how long|take|takes|times|other|others|another|rest|both|half|if)\\b'

def _數字(w: str):
    import 數
    值 = 數.取值(w)
    return int(值) if 值 is not None and 值.denominator == 1 else None

def _接時間(文: str) -> bool:
    from 文法部件 import 型別
    m = re.match(' ([a-z]+)', 文)
    return bool(m) and '時間' in 型別(m[1])

def _同群(甲: str, 乙: str, 人們: set) -> bool:
    if 詞形.單(甲.split()[-1]) == 詞形.單(乙.split()[-1]):
        return True
    if not (甲 in 人們 and 乙 in 人們):
        return False
    from 詞網帳 import wn
    上 = lambda w: {p.name() for x in wn.synsets(w.split()[-1], 'n')[:1] for q in x.hypernym_paths() for p in q}
    自 = lambda w: {x.name() for x in wn.synsets(w.split()[-1], 'n')[:1]} - {'person.n.01'}
    return bool(自(甲) & 上(乙) or 自(乙) & 上(甲))
_時單 = f"(?:{'|'.join(單位換算.時間單位())})"
_多久 = re.compile(f'(?P<率> (?:every|each|per|an?)(?: \\d+)? {_時單}s?)?(?P<久> (?:for|in|during|over) [\\w-]+ {_時單}s?)?\\.$')

def _一句(句: str) -> dict:
    m = _多久.search(句)
    if not m or not (m['率'] or m['久']) or (not re.search(f"(?i)\\b(?:{字式('每一個')})\\b", 句[:m.start()])):
        return _一句短(句)
    件 = _一句短(句[:m.start()] + '.')
    return 件 and {**件, '一個': 件['一個'][:-1] + m[0]} if 件 and 件['一個'] else _一句短(句)

def _他們多久(句: str) -> str:
    if not (m := re.match(f'They (?:all )?(?P<動>[a-z]+)(?: together)?(?P<久> for [\\w-]+ {_時單}s?\\.)$', 句)):
        return ''
    變 = 詞形.動詞變化(m['動']) if 詞形.動詞原形(m['動']) == m['動'] else {}
    return '{} ' + 變.get('三', m['動']) + m['久']

def _問裡說同一群(問: str, 名: str, 幾: int) -> bool:
    群 = 詞形通用.生(名, 'n', '複')
    return bool((m := re.search(f'\\ball (?:the )?(?P<幾>[\\w-]+) {群}\\b', 問))) and _數字(m['幾']) == 幾

def _一句短(句: str) -> dict:
    import 數詞
    if 數詞.一組一個價(句):
        return None
    if re.search(_合, 句):
        return None
    '→ {名, 幾, 一個, 人}（只說有幾個的那句，一個 是空的）；看不懂、還說了別的數 → None'
    import 接基本行
    from . import 每
    行 = list(接基本行.基本行(句))
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    if not any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處'))):
        數們 = [d for d in 語.取欄(行, '數') if d['值'] not in ('1', 'a', 'an')]
        if len(數們) != 1 or not 數們[0]['值'].isdigit() or 數們[0]['跟'] not in 詞:
            return None
        if 句[:int(數們[0]['位'])] not in ('', 'There are ', 'There were '):
            物, 動們 = (詞[數們[0]['跟']], [d for d in 語.取欄(行, '動') if d['情形'] in ('發生', '沒說')])
            if len(動們) != 1 or 物['型別'] == '時間' or (not 物['位']) or (not re.fullmatch('(?: of [a-z]+)?(?: (?:on|along|in) (?:a|an|the) [a-z]+)?\\.', 句[int(物['位']) + len(物['原字']):])) or (len([m for m in re.findall('[\\w-]+', 句) if _數字(m) is not None]) != 1):
                return None
            return {'名': 物['原形'], '幾': int(數們[0]['值']), '一個': '', '人': False, '做': 動們[0]['原形']}
        return {'名': 詞[數們[0]['跟']]['原形'], '幾': int(數們[0]['值']), '一個': '', '人': False}
    try:
        吃 = 每.吃(行)
        一 = 吃 and 每.換句(句, 吃[1])
    except Exception:
        return None
    if not 一:
        return None
    底 = 吃[1]['底']
    幾 = [int(d['值']) for d in 語.取欄(行, '數') if d['跟'] == 底 and d['值'].isdigit()]
    別的 = [m for m in re.finditer('\\b[\\w-]+\\b', 一) if _數字(m[0]) is not None and (not _接時間(一[m.end():]))]
    if len(別的) > 1 and (not re.match(f"An? (?:[a-z]+ )?{re.escape(詞[底]['原形'].split()[-1])} (?:has|had|holds|held|contains|contained) [\\w-]+ [a-z ]+(?:, [\\w-]+ [a-z ]+)*,? and [\\w-]+ [a-z ]+\\.$", 一)):
        return None
    return {'名': 詞[底]['原形'], '幾': 幾[0] if len(幾) == 1 else None, '一個': 一, '人': 詞[底]['型別'] in ('人', '一群人')}

def _問的是哪一個(問: str, 名們: set, 前面: str) -> bool:
    import 數詞
    for 名 in 名們:
        for m in re.finditer(f"\\b(?:the|those|these) (?P<修>[a-z]+) (?P<名>{名}|{詞形通用.生(名, 'n', '複')})\\b", 問):
            if m['修'] not in 前面.lower().split() and m['修'] not in 數詞.整數詞():
                return True
        if re.search(f'\\b(?:the|this|that|a|one) (?:[a-z]+ )?{名}\\b', 問) and (not re.search(f"\\b(?:{詞形通用.生(名, 'n', '複')}|they)\\b", 問)):
            return True
    return False

def _問一個(問: str, 名們: set, 幾: int, 前面: str='') -> tuple:
    if re.search(_不問, 問) or not re.match('(?i)(?:.{0,40}, )?(?:how (?:many|much)\\b|what is the (?:total )?number of )', 問):
        return ('', 0)
    每 = 字式('每一個')
    for 名 in 名們:
        if (m := re.search(f'\\b(?:{每}) (?:of the )?(?:[a-z]+ )?{名}\\b', 問)):
            return (問[:m.start()] + 'the ' + 名 + 問[m.end():], 1)
    問 = re.sub(f'(?i)^(?:over|during|in|for) (?:a period of |the next )?(?P<久>[\\w-]+ {_時單}s), (?P<首>h)(?P<後>[^?]+)\\?$', 'H\\g<後> in \\g<久>?', 問)
    新 = re.sub(_合, '', 問)
    新 = re.sub('(?i)^(?:in total|altogether|together|in all|combined|overall), (.)', lambda m: m[1].upper(), 新)
    新 = re.sub('(?i)\\btotal (?=number|[a-z]+s\\b)', '', 新)
    from .每_旁枝 import 是一隊
    新 = re.sub('\\b(does|did|do|has) the ([a-z]+)\\b', lambda m: f'{m[1]} they' if 是一隊(m[2]) else m[0], 新) if not any(map(是一隊, re.findall('[a-z]+', 前面.lower()))) else 新
    群 = '|'.join(sorted({詞形通用.生(名, 'n', '複') for 名 in 名們} | {re.sub('y$', 'ie', 名) + 's' for 名 in 名們} | {re.sub('(x|sh|ch)$', '\\1e', 名) + 's' for 名 in 名們}, key=len, reverse=True))
    if re.search(f'(?i)\\b(?:how many|number of) (?:[a-z]+ )?(?:{群})\\b', 新):
        return ('', 0)
    單 = next(iter(sorted(名們)))
    import 數詞
    數字 = '|'.join(sorted((w for w in 數詞.整數詞() if w not in ('a', 'an')), key=len, reverse=True))
    小字 = '(?:do|does|did|are|is|were|was|will|have|has|had|in|on|at|of|from|to|into|by|for|out|the|all|across|inside|can|could)\\b'
    整 = re.compile(f'\\b(?:all )?(?:of )?(?:the |those |these |their )?(?:(?P<幾>\\d+|{數字}) )?(?:(?!{小字})[a-z]+ )?(?:{群})\\b')
    if (m := 整.search(新)):
        if m['幾'] and _數字(m['幾']) not in (None, 幾):
            if not re.fullmatch(f"{m['幾']} (?:of the )?(?:{群})", m[0]):
                return ('', 0)
            幾 = _數字(m['幾'])
        名 = next((n for n in 名們 if n in 詞形.單(m[0].split()[-1])), 單)
        新 = 新[:m.start()] + 'the ' + 名 + 新[m.end():]
    新 = re.sub(f"\\bacross (?=the (?:{'|'.join(map(re.escape, 名們))})\\b)", 'in ', 新)
    新 = re.sub('\\bdo (?=they\\b|the )', 'does ', 新)
    新 = re.sub('\\bhave (?=they\\b|the )', 'has ', 新)
    新 = re.sub('\\bthey\\b', f'the {單}', 新)
    數們 = [m for m in re.finditer('\\b[\\w-]+\\b', 新) if _數字(m[0]) is not None]
    if any((not _接時間(新[m.end():]) for m in 數們)):
        return ('', 0)
    return (新, 幾)

def _同樣幾個(身: list, 問: str) -> dict:
    m = re.match('(?P<前>[Hh]ow many [a-z ]+?(?: are| were)?(?: there)? (?:in|on|inside) )(?P<幾>[\\w-]+) (?:(?:identical|such|similar|of these|of those|full) )?(?P<群>[a-z]+)(?P<後> altogether| in total| in all)?\\?$', 問)
    幾 = _數字(m['幾']) if m else None
    名 = 詞形.單(m['群']) if m else ''
    if not 幾 or 幾 < 2 or sum((bool(re.match(f'(?:An?|One|Each|Every) (?:[a-z]+ )?{re.escape(名)} ', s)) for s in 身)) != 1 or any((re.search(f"\\b(?:\\d+|the|other) (?:[a-z]+ )?{re.escape(m['群'])}\\b", s) for s in 身)):
        return {}
    身 = [re.sub('^(?:Each|Every) ', 'A ', s) if re.match(f'(?:Each|Every) (?:[a-z]+ )?{re.escape(名)} ', s) else s for s in 身]
    return {'問什麼': _叫法一樣([*身, f"{m['前']}the {名}?"]), '乘': str(幾), '問做過的': False}

def _問做的那些(問: str, 件們: list) -> str:
    做 = {(d['做'], d['名']) for d in 件們 if d.get('做')}
    m = re.match('(?P<頭>[Hh]ow many [a-z]+(?: of [a-z]+)?(?: [a-z]+)?) (?:(?:are|were) (?P<被>[a-z]+)|(?:does|did|do) (?:the |an? )?[A-Za-z]+(?: [a-z]+)? (?P<主動>[a-z]+))(?P<後> altogether| in total| in all)?\\?$', 問)
    if len(做) != 1 or not m or 詞形.動詞原形(m['被'] or m['主動']) != next(iter(做))[0]:
        return 問
    return f"{m['頭']} are in the {詞形通用.生(next(iter(做))[1], 'n', '複')}?"

def _盒說兩次(句: str) -> str:
    m = re.match(f"(?P<頭>(?:There (?:are|were) )?[\\w-]+ (?P<群>[a-z]+) .*\\b(?:in|on|at) (?:{字式('每一個')})) (?P<名>[a-z]+)\\.$", 句)
    return f"{m['頭']}." if m and 詞形.單(m['群']) == m['名'] else 句

def 要先求(題: str) -> dict:
    import 題文正規
    from 概念 import 花時間的是哪件事
    題 = 花時間的是哪件事.每個花多久(題)

    def _拆並列(m):
        return f"{m['主']}{m['前']}{m['處']}. {re.sub('^An? ', 'The ', m['主'])} {m['動']}{m['後']}" if 詞形.動詞原形(m['動'].lower()) else m[0]
    題 = re.sub(f"(?:^|(?<=[.!?] ))(?P<主>(?:An?|The|[A-Z][a-z]+|He|She|They|It)(?: [a-z]+)?)(?P<前> [a-z]+ \\d+ [a-z]+(?: [a-z]+)?)(?P<處> (?:on|along|in) (?:a|an|the) [a-z]+) and (?P<動>[a-z]+)(?P<後> [^.?]+\\b(?:{字式('每一個')}) [a-z]+\\.)", _拆並列, 題)
    from .每一個都這樣 import 問其中一個
    *身, 問 = 題文正規.切句(問其中一個(題)) or ['']
    身 = [_盒說兩次(x) for x in 身]
    問 = re.sub('\\bindividual (?=[a-z]+s\\b)', '', 問) if not re.search('\\bindividual\\b', ' '.join(身)) else 問
    if (同樣 := _同樣幾個(身, 問)):
        return 同樣
    if not 身 or not 問.endswith('?') or any((句子成分.是人名(w) and w not in ' '.join(身) for w in re.findall('(?<=[a-z] )[A-Z][a-z]+', 問))):
        return {}
    件們, 幾們 = ([], set())
    for 句 in 身:
        if (他 := _他們多久(句)) and 件們 and 件們[-1]['一個']:
            件們.append({**件們[-1], '幾': None, '一個': 他.format('The ' + 件們[-1]['名'])})
            continue
        件 = _一句(句)
        if 件 is None:
            return {}
        件們.append(件)
        幾們 |= {件['幾']} if 件['幾'] else set()
    有 = [d for d in 件們 if d['一個']]
    if len(幾們) != 1 or not 有 or _兩種同名(身, 有[0]['名']):
        return {}
    人們 = {d['名'] for d in 有 if d['人']}
    頭 = 有[0]['名']
    幾 = 幾們.pop()
    if any((not _同群(頭, d['名'], 人們) and (not (d['人'] and 頭 in 人們 and _問裡說同一群(問, d['名'], 幾))) for d in 有)):
        return {}
    if any((not d['一個'] and (not any((_同群(d['名'], x['名'], 人們 | {d['名']} if x['人'] else set()) for x in 有))) for d in 件們)):
        return {}
    名們 = {d['名'].split()[-1] for d in 有}
    問 = _問做的那些(問, 件們)
    出 = []
    for i, d in enumerate(有):
        一 = d['一個']
        if i:
            一 = re.sub(f"\\b(?P<冠>[Aa]n?) (?=(?:[a-z]+ )?{re.escape(d['名'].split()[-1])}\\b)", lambda m: 'The ' if m['冠'][0] == 'A' else 'the ', 一, count=1)
            一 = re.sub(f"\\b{re.escape(d['名'].split()[-1])}\\b", 頭.split()[-1], 一) if d['名'] != 頭 else 一
            一 = re.sub(f'^(\\S+ [a-z]+) (?:in|inside|at|on) the {re.escape(頭.split()[-1])} (?=(?:are|were) [a-z]+\\.$)', '\\1 ', 一)
            一 = re.sub(f'^(\\S+ [a-z]+ (?:are|were) [a-z]+) (?:in|inside|at|on) the {re.escape(頭.split()[-1])}\\.$', '\\1.', 一)
        出.append(一)
    if _問的是哪一個(問, 名們, ' '.join(身)):
        return {}
    新問, 乘 = _問一個(問, 名們, 幾, ' '.join(身))
    if not 新問:
        return {}
    for 名 in 名們:
        新問 = re.sub(f'\\bthe {名}\\b', f'the {頭.split()[-1]}', 新問)
    if not 有[0]['人'] and re.match(f'An? (?:[a-z]+ )?{re.escape(頭.split()[-1])} (?:has|had|holds|held|contains|contained) ', 出[0]):
        新問 = re.sub(' are there\\?$', f' are in the {頭.split()[-1]}?', 新問)
    import 接基本行
    動 = lambda x: {d['原形'] for d in 語.取欄(接基本行.基本行(x), '動')} - {'have', 'be'}
    做的 = {v for x in 出 for v in 動(x)}
    做過 = bool(動(新問) & 做的) or (any(('抽走' in 字的用處(w) for w in 動(新問))) and any((動作類(v) == '拿到' for v in 做的)))
    件 = {'問什麼': _叫法一樣([*出, 新問]), '乘': str(乘), '問做過的': 做過}
    if len(出) > 1 and (not 動(新問) & 動(出[0])) and (架 := _一開始有(出[0], 頭)):
        件['退'] = _叫法一樣([架, *出[1:], 新問])
    return 件

def _一開始有(句: str, 頭: str) -> str:
    import 接基本行
    行 = list(接基本行.基本行(句))
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    數們 = [d for d in 語.取欄(行, '數') if d['值'].isdigit() and d['值'] != '1']
    動們 = 語.取欄(行, '動')
    if len(數們) != 1 or 數們[0]['跟'] not in 詞 or (not 詞[數們[0]['跟']]['位']) or (詞[數們[0]['跟']]['型別'] in ('錢', '時間', '度量')) or (not 動們) or any((r['角色'] == '每' for r in 語.取欄(行, '角'))) or any((d['情形'] not in ('發生', '沒說') or 動作類(d['原形']) in ('', '不明', '交出去', '用掉', '用錢換出去') for d in 動們)):
        return ''
    物 = 詞[數們[0]['跟']]
    尾 = int(物['位']) + len(物['原字'])
    if (m := re.match(' of [a-z]+(?: [a-z]+)?(?=\\.$)', 句[尾:])):
        尾 += m.end()
    return f"{('An' if 頭[0] in 'aeio' else 'A')} {頭} has {句[int(數們[0]['位']):尾]}."

def _兩種同名(身: list, 名: str) -> bool:
    import 接基本行
    種 = []
    for s in 身:
        行 = list(接基本行.基本行(s))
        號們 = {d['號'] for d in 語.取欄(行, '詞') if d['原形'].split()[-1] == 名.split()[-1]}
        種.append({m['修'].lower() for m in 語.取欄(行, '修') if m['號'] in 號們})
    return any((甲 and 乙 and (not 甲 <= 乙) and (not 乙 <= 甲) for 甲 in 種 for 乙 in 種))

def _叫法一樣(句們: list) -> str:
    import 接基本行
    from .每_旁枝 import 說好壞
    樣 = {}
    for k, s in enumerate(句們):
        行 = list(接基本行.基本行(s))
        修 = {}
        for d in 語.取欄(行, '修'):
            修.setdefault(d['號'], []).append(d)
        for d in 語.取欄(行, '詞'):
            if d['型別'] not in ('人', '時間', '錢', '度量') and d['位']:
                修們 = [m for m in 修.get(d['號'], []) if m['位'] and (not 說好壞(m['修'])) and (int(m['位']) < int(d['位'])) and s[int(m['位']):int(d['位'])].replace('-', ' ').split()]
                樣.setdefault(d['原形'], []).append((k, ' '.join((m['修'] for m in 修們)), min((int(m['位']) for m in 修們), default=None), int(d['位'])))
    for 名, 們 in 樣.items():
        種 = {修 for _, 修, _, _ in 們 if 修}
        if len(種) != 1 or any((w.lower() in 句們[-1].lower().split() for x in 種 for w in x.split())) or all((修 for _, 修, _, _ in 們)) or any((修 for k, 修, _, _ in 們 if k == len(句們) - 1)) or {w for x in 種 for w in x.lower().split()} & {*用處的字('又一份'), *用處的字('其餘'), *用處的字('每一個')}:
            continue
        for k, 修, 起, 位 in 們:
            if 修:
                句們[k] = 句們[k][:起] + 句們[k][位:]
    return re.sub('\\bAn (?=[b-df-hj-np-tv-z])', 'A ', re.sub('\\bA (?=[aeio])', 'An ', ' '.join(句們)))
