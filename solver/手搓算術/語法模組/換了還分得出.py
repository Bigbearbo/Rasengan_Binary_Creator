# -*- coding: utf-8 -*-
import re
_地 = '\\b(?:in|into|on|onto|to) the (?!(?:one|two|three|four|five|both|other)\\b)([a-z]+)\\b(?! \\d)'

def _別的(題: str, 問: str, 看地方: bool=True) -> list:
    import 句子成分
    身 = 題[:len(題) - len(問)]
    出 = []
    for 詞, 號 in set(re.findall('\\b([A-Z]?[a-z]+) ([A-Z]|\\d)\\b(?! [a-z]+s\\b)', 問)):
        出 += [(f'{詞} {號}', f'{詞} {別}') for 別 in sorted(set(re.findall(f'(?i:\\b{詞}) ([A-Z]|\\d)\\b', 身)) - {號})]
    人 = lambda s: {w for w in re.findall('\\b[A-Z][a-z]+\\b(?! [A-Z][a-z])', s) if 句子成分.是人名(w) and (not w.endswith('ing')) and (not re.search(f'\\b(?:are|were) {w}\\b(?! and [A-Z])', s))}
    import 文法部件
    import 詞形
    東西 = {w for w, 後 in re.findall('(?:^|[.?!] )([A-Z][a-z]+) ([a-z]+)\\b', 身) if {*文法部件.型別(w.lower())} - {'人'} and 後 not in ('has', 'is', 'was', 'had') and {*文法部件.型別(詞形.幹(後) or 後)} & {'東西', '食物', '家具', '穿戴', '容器', '讀物'}}
    出 += [(a, b) for a in 人(問) for b in sorted(人(身) - {a} - 東西)] if len(人(問)) == 1 else []
    裝的 = set(re.findall('\\d+(?:\\.\\d+)? [a-z]+ of ([a-z]+)', 身))
    出 += [(a, b) for a in re.findall('(?i)\\bhow (?:much|many [a-z]+ of) ([a-z]+)\\b', 問) if a not in ('money', 'time', 'of', 'more', 'less', 'longer', 'the') for b in sorted(裝的 - {a}) if not re.search(f'\\b{b} {a}\\b', 身)]
    誰的 = {甲 or 乙 for 甲, 乙 in re.findall("(?i)\\b(?:the|an?) ([a-z]+)'s\\b|\\b(?:price|value|cost|weight) of (?:the|an?) ([a-z]+)", 身)}
    出 += [(a, b) for a in sorted(誰的) if re.search(f'\\b{a}\\b', 問) for b in sorted(誰的 - {a})]
    地 = set(re.findall(_地, 身))
    出 += [(a, b) for a in sorted(set(re.findall(_地, 問)) if 看地方 else ()) for b in sorted(地 - {a})]
    return 出

def 問的沒提過(題: str) -> bool:
    import 題文正規
    import 詞形
    import 文法部件
    from 大類小類 import _是一種
    *身, 問 = 題文正規.切句(題)
    if (m := re.search('(?i)^(how (?:many|much) .+?),? (if .+)\\?$', 問)):
        身, 問 = ([*身, m[2]], m[1] + '?')
    問 = re.sub('(?i),? (?:in all|in total|altogether)\\b', '', 問)
    幹 = lambda w: 詞形.幹(w) or w
    import 單位換算
    身 = [單位換算.速率全名(x) for x in 身]
    有 = {幹(w) for w in re.findall('[a-z]+', ' '.join(身).lower())} | {幹(w) for w in re.findall('[a-z]+', (re.search('(?i)^(?:if|when) .*?, (?=how|what)', 問) or [''])[0].lower())}
    m = re.search('(?i)\\bhow many ((?:[a-z]+ )*?)([a-z]+) (?:is|are|was|were|do|does|did|will|can|could|has|have|had|would|should|must|remain|wear|play|like|get|go|come)\\b(?P<後>[^?]*)\\?', 問)
    if not m:
        return False
    物們 = [m[2].lower()]
    if (x := re.search('(?i)\\b(?:wear|wears|play|plays|like|likes|drink|drinks) ([a-z]+)\\?$', m[0])):
        物們.append(x[1].lower())
    放過 = {'more', 'piece', 'item', 'thing', 'people', 'person', 'time', 'dollar', 'cent', 'whole', 'full', 'other', 'total', 'way', 'apart', 'one', 'group', 'part', 'unit', 'object', 'kid', 'child', 'student', 'member'}
    for w in 物們:
        k = 幹(w)
        全文 = ' '.join(身).lower()
        處 = [m_ for m_ in re.finditer('[a-z]+', 全文) if 幹(m_[0]) == k]
        if 處 and (not any((len(x) > 2 and x != k and _是一種(x, k) for x in 有))) and all((re.search('\\b(?:in|into|on|onto|at|from|inside) (?:a|an|the|his|her|their) (?:[a-z]+ )?$', 全文[:m_.start()]) for m_ in 處)):
            return True
        if k in 有 or re.search(f'(?i)\\b\\d+ {w}\\b', 問) or k in 放過 or ('時間' in 文法部件.型別(w)) or any((len(x) > 2 and _是一種(x, k) for x in 有)):
            continue
        import 換成問的單位
        if any((換成問的單位.倍(x, w) is not None for x in 有)):
            continue
        return True
    return False
_寬高 = {'wide': 'wide|width|across', 'tall': 'tall|high|height|long|deep|feet|foot|grows?|grew', 'heavy': 'heavy|weigh[a-z]*|weight|pounds?|kilograms?|kg|grams?|ounces?|tons?'}

def _另外帶的(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 詞形
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if not 前 or 接基本行.中文題(題) or (not 問.lower().startswith('how much')):
        return ''
    from 基本.查 import 動作是
    行 = 接基本行.基本行(問)
    if not any((d['原形'] in 動作是('付錢') for d in 語.取欄(行, '動'))):
        return ''
    角, 詞 = (語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')})
    幾個 = {d['跟'] for d in 語.取欄(行, '數') if d['值'].isdigit() and d['原字'].lower() not in ('a', 'an')}
    說過 = {詞形.單(w) or w for w in re.findall('[a-z]+', ' '.join(前).lower())}
    for r in 角:
        if r['角色'] == '帶' and r['號'] in 詞 and (r['誰'] in 詞) and (r['誰'] in 幾個):
            裡 = next((詞[k['誰']] for k in 角 if k['號'] == r['誰'] and k['角色'] == '內' and (k['誰'] in 詞)), 詞[r['誰']])
            if 裡['原形'].split()[-1] not in 說過 and 詞[r['誰']]['原形'].split()[-1] not in 說過:
                return f"{裡['原形']} 一個多少錢"
    return ''

def 問別的東西(題: str) -> str:
    if (多 := _另外帶的(題)):
        return 多
    import 數詞
    import 題文正規
    import 詞形
    import 文法部件
    from 大類小類 import _是一種, 同一樣
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not 問.isascii():
        return ''
    文 = ' '.join(身).lower()
    if (m := re.match('(?i)how (wide|tall|heavy) (?:is|was|will|are) (?:the|it|her|his)\\b', 問)):
        return '' if re.search(f'\\b(?:{_寬高[m[1].lower()]})\\b', 文) or not re.search('\\b(?:tall|high|wide|weighs?|heavy)\\b', 文) else m[1]
    if (m := re.search('\\bfor all (\\d+) ([a-z]+)\\?$', 問)) and (x := re.search(f'\\b(?:has|have|had) (\\d+) {m[2]}\\b', 文)) and (x[1] != m[1]) and (not re.search(f'\\b{m[1]} (?:[a-z]+ )?{m[2]}\\b', 文)):
        return f'{m[1]} {m[2]}'
    幹 = lambda w: 詞形.幹(w) or w
    有 = {幹(w) for w in re.findall('[a-z]+', f"{文} {問[:max(問.lower().rfind(', how '), 問.lower().rfind(', what '), 0)].lower()}")}
    中 = [m[1] for m in (re.search('(?i)\\bhow many [a-z ]+? (?:does|do|will|did|are|is) [a-z ]+? (?:need|needed|use|used|buy) for (?:all )?(?:of )?(?:the|his|her|their) ([a-z]+)\\?$', 問), re.search('(?i)\\bhow many [a-z]+ (?:do|does|did) the ([a-z]+) have(?: in all| altogether| in total)?\\?$', 問), re.search('(?i)^how many ([a-z]+) (?:(?:are|were) (?:left|remaining)|remain|(?:does|do|did) [a-z]+ (?:still )?have (?:left|remaining|now))(?: over)?\\?$', 問), re.search('(?i)\\b(?:how many|(?:minimum|least|smallest|fewest) number of) .*?\\bto (?:hold|pack|store|carry|fit|contain|box|bag|ship|display) (?:up )?(?:all )?(?:of )?(?:the|his|her|their|these|those) ([a-z]+)\\?$', 問)) if m]
    if (m := re.search('(?i)\\bhow many ([a-z]+) ([a-z]+s) are (?:there|in|on)\\b', 問)) and re.search(f'\\b(?:rest|others|remaining(?: [a-z]+)?|remainder) (?:are|is) (?:all )?{m[1].lower()}\\b', 文):
        if (k := 幹(m[2].lower())) not in 有 and m[2].lower() not in ('ones', 'things', 'items', 'pieces', 'objects') and (not any((len(x) > 2 and (_是一種(x, k) or _是一種(k, x)) for x in 有))):
            return f'{m[1]} {m[2]}'
    for w in 中:
        k = 幹(w.lower())
        型 = set(文法部件.型別(k))
        if k in 數詞.一到(20):
            continue
        if k not in 有 and 型 & {'東西', '食物', '家具', '動物', '穿戴', '車', '容器', '讀物'} and (not any((len(x) > 2 and 同一樣(x, k) for x in 有))):
            return w
    return ''

def 問的人沒提過(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    from 基本.查 import 動作類
    *前, 問 = 題文正規.切句(題) or ['']
    if not 前 or 接基本行.中文題(題) or re.search('(?i)\\b(?:same|as|than|also|too)\\b', 題):
        return ''

    def 誰做(行: list) -> set:
        人, 動 = ({d['號']: d['原字'] for d in 語.取欄(行, '詞') if d['型別'] in ('人', '一群人')}, {d['號']: d['原形'] for d in 語.取欄(行, '動')})
        return {(人[d['誰']], 人[d['誰']][:1].isupper(), 動[d['號']]) for d in 語.取欄(行, '角') if d['角色'] == '主' and d['誰'] in 人 and (d['號'] in 動)}
    底 = 接基本行.基本行(問)
    問的 = 誰做(底)
    if len(問的) != 1 or sum((d['型別'] in ('人', '一群人') for d in 語.取欄(底, '詞'))) != 1 or 語.取欄(底, '代'):
        return ''
    (名, 有名, 動), = 問的
    if not 有名 or 動作類(動) in ('用錢換進來', '用錢換出去', '付') or 動 in ('be', 'pay', 'spend', 'cost') or re.search(f'\\b{re.escape(名.split()[-1])}\\b', ' '.join(前)):
        return ''
    們 = [誰做(接基本行.基本行(句)) for 句 in 前]
    return 名 if all((x and all((y[1] and y[2] == 動 for y in x)) for x in 們)) else ''

def 問的哪一種沒提過(題: str, 只看有和進出: bool=True) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 詞形
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if not 前 or 接基本行.中文題(題):
        return ''
    行 = 接基本行.基本行(問)
    問的 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == 'x'}
    名 = {d['號']: d for d in 語.取欄(行, '詞') if d['號'] in 問的 and d['型別'] not in ('度量', '錢', '時間', '單位')}
    if not 名 or not 問.lower().startswith('how many'):
        return ''
    用處 = {d['位'] for d in 語.取欄(行, '用處')}
    修們 = [(d['修'].lower(), 名[d['號']]) for d in 語.取欄(行, '修') if d['號'] in 名 and d['位'] not in 用處 and d['位'].isdigit()]
    角, 字表 = (語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '字')})
    修們 += [(字表[k['誰']]['原字'].lower(), 名[r['誰']]) for r in 角 if r['角色'] == '主' and r['誰'] in 名 for k in 角 if k['號'] == r['號'] and k['角色'] == '樣' and (k['誰'] in 字表) and (字表[k['誰']]['位'] not in 用處)]
    from 基本.查 import 用處的字
    滿不滿 = {*_滿不滿()}
    修們 = [x for x in 修們 if x[0] not in 滿不滿 and x[0] not in 用處的字('不是在分哪一種')]
    from 常識.兩半 import 另一半
    修們 = [x for x in 修們 if x[0] != 'present' or 另一半('present') & {*re.findall('[a-z]+', ' '.join(前).lower())}]
    修們 += [(k['誰'].lower(), 名[r['誰']]) for r in 角 if r['角色'] == '受' and r['誰'] in 名 for k in 角 if k['號'] == r['號'] and k['角色'] == '變成']
    if not 修們:
        return ''
    幹 = lambda w: 詞形.動詞原形(w) or 詞形.幹(w) or w
    前行 = [接基本行.基本行(句) for 句 in 前]
    字們 = {w for 行們 in 前行 for d in (*語.取欄(行們, '詞'), *語.取欄(行們, '動'), *語.取欄(行們, '字'), *語.取欄(行們, '修')) for x in (d.get('原字'), d.get('原形'), d.get('修')) if x for w in x.lower().replace('-', ' ').split()}
    根們 = 字們 | {幹(w) for w in 字們}
    from 概念 import 成了什麼樣
    if 只看有和進出 and any((not _只是有或進出(行們) for 行們 in 前行)):
        return ''
    for 修, 物 in 修們:
        核 = 修.removeprefix('un').removeprefix('non-').removeprefix('non')
        if {修, 幹(修), 核, 幹(核)} & 根們 or any((w in 根們 for w in 修.split('-'))) or re.search(f'\\d-?{re.escape(修)}\\b|\\d', 問 if f'-{修}' in 問.lower() else 修) or (修 in 用處的字('一個一個數')):
            continue
        if _看得出來(修, 根們) or (修 == 'blank' and 'empty' in 根們):
            continue
        說過 = [行們 for 行們 in 前行 if any((d['原形'] == 物['原形'] for d in 語.取欄(行們, '詞')))]
        if not 說過 or any((_說了哪一種(行們, 物['原形'], {x[0] for x in 修們}) for 行們 in 前行)) or any((成了什麼樣.說的樣子(句) for 句 in 前)):
            continue
        return 修
    return ''

def _看得出來(樣: str, 根們: set) -> bool:
    from 常識 import 兩半
    return any(({*動.split()} <= 根們 and (成 == 樣 or 樣 in 兩半.另一半(成) or (成 in 兩半.壞的字() and 樣 in 兩半.好的字())) for 動, 成 in {**兩半.變成(), **兩半.弄壞成()}.items()))

def _滿不滿() -> list:
    import json
    from pathlib import Path
    根 = Path(__file__).parent
    return [*json.loads((根 / '少算了一筆.json').read_text(encoding='utf-8'))['空的'], *json.loads((根 / '概念' / '放得下幾個.json').read_text(encoding='utf-8'))['空的'], *json.loads((根 / '裝多少的說法.json').read_text(encoding='utf-8'))['滿'], 'complete', 'spare', 'loose', 'partial']

def _只是有或進出(行們: list) -> bool:
    import 螺旋語 as 語
    if not any((d['值'][:1].isdigit() and d['原字'].lower() not in ('a', 'an', 'one') for d in 語.取欄(行們, '數'))):
        return True
    類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    數的 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'][:1].isdigit() and d['原字'].lower() not in ('a', 'an', 'one')}
    裝著 = {r['號']: r['誰'] for r in 語.取欄(行們, '角') if r['角色'] == '內'}
    做的 = {r['號'] for r in 語.取欄(行們, '角') if r['號'] in 類 and (r['誰'] in 數的 or 裝著.get(r['誰']) in 數的)}
    return bool(做的) and all((類[x] in ('有', '是', '交出去', '用掉', '用錢換出去', '用錢換進來', '拿到', '做出', '放') for x in 做的))

def _說了哪一種(行們: list, 物: str, 問的樣=frozenset()) -> bool:
    import 螺旋語 as 語
    角, 詞 = (語.取欄(行們, '角'), {d['號']: d['原形'] for d in 語.取欄(行們, '詞')})
    動 = {d['號']: d['原形'] for d in 語.取欄(行們, '動')}
    有樣 = {r['號'] for r in 角 if r['角色'] == '樣'}
    if any((r['號'] in 有樣 or r['依據'] == '被動的主詞' for r in 角 if r['角色'] in ('主', '受'))):
        return True
    if any((d['怎麼跟'] == '其中' for d in 語.取欄(行們, '數'))) or any((詞.get(d['號']) == 物 and d['修'].lower() not in 問的樣 for d in 語.取欄(行們, '修'))):
        return True
    return any((d['情形'] == '沒' for d in 語.取欄(行們, '動'))) or any((d['怎麼'] == '沒有' for d in 語.取欄(行們, '提到'))) or 'break' in 動.values()
_不能掉 = ("\\bnot\\b(?! (?:counting|including) (?:right now|now|today|the (?:start|first)))|n't\\b|\\bneither\\b", '\\b(?:initially|originally|at first|to begin with|at the (?:start|beginning))\\b')

def 問沒做的(問: str) -> bool:
    return bool(re.search(_不能掉[0], 問.lower()))

def 變成真的(題: str, 新: str) -> bool:
    題 = re.sub('(?i)\\bno [a-z]+ may (?=[a-z]+ more than\\b)', '', 題)
    return bool(re.search((字 := '\\b(?:might|may|perhaps|possibly)\\b'), 題)) and (not re.search(字, 新))
_量名 = ('area', 'perimeter', 'side length', 'sides')

def 掉了字(題: str, 新: str, 換=None) -> bool:
    import 題文正規
    問, 新問 = ((題文正規.切句(題) or [''])[-1].lower(), (題文正規.切句(新) or [''])[-1].lower())
    import 放在別處
    if 變成真的(題, 新) or (換 and 放在別處.換丟了(題, 新)):
        return True
    基 = '\\bof (?:the|this|that) (?:reduced|discounted|new|increased|sale|marked-down|lower|higher) price\\b'
    if re.search(基, 題) and (not re.search(基, 新)) and (not (換 and 換(re.sub(基, 'of the original price', 題)) != 新)):
        return True
    if 換 and len((有 := [x for x in _量名 if re.search(f'(?i)\\b{x}\\b', 題)])) > 1 and (換(re.sub(f"(?i)\\b(?:{'|'.join(有)})\\b", lambda m: 有[(有.index(m[0].lower()) + 1) % len(有)], 題)) == 新):
        return True
    其餘 = re.search('\\bThe rest are ([a-z]+)\\.', 新)
    都不 = re.search('\\bneither ([a-z]+) nor ([a-z]+)\\b', 問)
    還在 = bool(其餘 and 都不 and (其餘[1] not in 都不.groups()) and re.search(f'\\b{其餘[1]}\\b', 新問) and all((re.search(f'\\b{w}\\b', 新) for w in 都不.groups())))
    if re.search(_不能掉[0], 問) and (not re.search(_不能掉[0], 新問)) and (not 還在):
        return True
    return bool(re.search(_不能掉[1], 問)) and (not re.search('\\bthan\\b', 問)) and (not re.search(_不能掉[1] + '|\\b(?:start|started|begin|began|before|original|first|there)\\b', 新問))

def 只說有(句: str) -> bool:
    import 基本
    import 文法部件
    import 螺旋語 as 語
    行們 = 基本.讀(句)
    動們 = 語.取欄(行們, '動')
    return bool(動們) and 文法部件.動型(動們[0]['原形'])[0] in ('有', '是') and all((re.fullmatch('\\d+|[a-z]+', d['值']) for d in 語.取欄(行們, '數')))

def 要緊的動作(句: str) -> bool:
    import 接基本行
    from 概念 import 能丟嗎
    return not 句.endswith('?') and any((類 in ('還回去', '倍數') for _, 類 in 能丟嗎.哪幾個(句, 接基本行.基本行(句))))
_數字 = re.compile('(?<![\\w.,/])\\d+(?:,\\d{3})*(?:\\.\\d+)?(?![\\w/]|[.,]\\d)')
_回指前 = re.compile('(?i)(?:^|[\\s(])(?:the|this|that|these|those|all(?: of(?: the| these| those)?)?|the same)\\s+\\$?$')
_新事問 = re.compile('(?i)\\b(?:if|when|after|before)\\b[^?]*\\b(?:buys?|bought|gets?|got|adds?|added|gives?|gave|sells?|sold|spends?|spent|eats?|ate|loses?|lost|receives?|received|takes?|took|finds?|found|makes?|made|bakes?|baked|reads?|read|picks?|picked|earns?|earned|saves?|saved|more)\\b')

def _切句位(題: str) -> list:
    import 題文正規
    出, 位 = ([], 0)
    for 句 in 題文正規.切句(題):
        起 = 題.find(句, 位)
        if 起 < 0:
            起 = 題.find(句)
        迄 = 起 + len(句) if 起 >= 0 else 位
        出.append((句, 起, 迄))
        if 起 >= 0:
            位 = 迄
    return 出

def _數主體(句: str) -> set:
    import 句子成分
    標 = {f'{a.lower()} {b.lower()}' for a, b in re.findall('\\b([A-Z]?[a-z]+) ([A-Z]|\\d)\\b(?! [a-z]+s\\b)', 句)}
    人 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b(?! [A-Z][a-z])', 句) if 句子成分.是人名(w) and (not w.endswith('ing'))}
    return 標 | 人

def _同組數(題: str, 句位: list, 處們: list) -> list:
    末 = len(句位) - 1
    項們 = []
    for m in 處們:
        句序 = next((i for i, (_, 起, 迄) in enumerate(句位) if 起 <= m.start() < 迄), 末)
        句, 起, _ = 句位[句序] if 0 <= 句序 < len(句位) else (題, 0, len(題))
        前文 = 句[:max(0, m.start() - 起)]
        項們.append((m, 句序, 句, bool(_回指前.search(前文)), _數主體(句)))
    組們 = []
    for 項 in 項們:
        m, 句序, 句, 回指, 主體 = 項
        併到 = None
        if 回指:
            前組 = [g for g in 組們 if g[-1][1] < 句序]
            if 主體:
                併到 = next((g for g in reversed(前組) if g[-1][4] and 主體 & g[-1][4]), None)
            if 併到 is None and len(前組) == 1:
                併到 = 前組[0]
        elif 句序 == 末 and 末 > 0 and (not _新事問.search(句)) and (not re.match('(?i)\\s+more\\b', 句[max(0, m.end() - 句位[句序][1]):])):
            相容 = [g for g in 組們 if g[0][1] < 末 and (not 主體 or not g[0][4] or 主體 & g[0][4])]
            if len(相容) == 1:
                併到 = 相容[0]
        if 併到 is not None:
            併到.append(項)
        else:
            組們.append([項])
    return [[x[0] for x in g] for g in 組們]

def _字的值(題: str) -> list:
    import 數詞
    數們 = 數詞.整數詞(百=False, 打=False)
    字 = '|'.join((w for w, v in 數們.items() if v > 1))
    出 = re.finditer(f'(?i)(?<![\\w-])(?:{字})(?=(?:-|\\s+)([a-z]+))', 題)
    return [(m, str(數們[m[0].lower()])) for m in 出 if m[1].lower() not in 數們 and m[1].lower() not in 數詞.整數詞(千=True) and (not _回指前.search(題[:m.start()]))]

def _出現幾次(值: str, 文: str) -> int:
    return len(re.findall(f'(?<![\\w.]){re.escape(值)}(?![\\w]|\\.\\d)', 文)) + sum((v == 值 for _, v in _字的值(文)))

def _幾個兩半(文: str) -> int:
    from 基本.查 import 用處的字
    return sum((w in 用處的字('分成兩半') for w in re.findall('[a-z]+', 文.lower())))

def 漏了數(換, 題: str, 新: str) -> str:
    說得出 = getattr(換, '說得出', None)
    句位 = _切句位(題)
    全處 = sorted([(m, m[0]) for m in _數字.finditer(題)] + _字的值(題), key=lambda x: x[0].start())
    for 數 in dict.fromkeys((v for _, v in 全處)):
        if _出現幾次(數, 新) + (_幾個兩半(新) - _幾個兩半(題) if 數 == '2' else 0) >= _出現幾次(數, 題):
            continue
        值 = 數.replace(',', '')
        另 = str(int(值) * 2 if '.' not in 值 and int(值) else float(值) * 2 or 3)
        處們 = [m for m, v in 全處 if v == 數]
        組們 = [處們] if len(處們) == 1 else _同組數(題, 句位, 處們)
        for 組 in 組們:
            if 數 == '2' and all((x[0].isalpha() and (在 := next((句 for 句, 起, 迄 in 句位 if 起 <= x.start() < 迄), '')) and __import__('概念.相距', fromlist=['就是那兩個']).就是那兩個(在) for x in 組)):
                continue
            if 說得出 and all(((在 := next((句 for 句, 起, 迄 in 句位 if 起 <= x.start() < 迄), '')) and 說得出(題, 在) for x in 組)):
                continue
            改 = 題
            for x in reversed(組):
                改 = 改[:x.start()] + (另 if x[0][0].isdigit() else 'nine' if 數 != '9' else 'seven') + 改[x.end():]
            try:
                if 換(改) == 新:
                    return 數
            except Exception:
                continue
    return ''

def 漏了動作(換, 題: str, 新: str) -> str:
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    for i, 句 in enumerate(前):
        if 新.count(句) >= 題.count(句) or not 要緊的動作(句):
            continue
        try:
            說得出 = getattr(換, '說得出', None)
            if 換(' '.join([*前[:i], *前[i + 1:], 問])) == 新 and (not (說得出 and 說得出(題, 句))):
                return 句
        except Exception:
            continue
    return ''

def _無數但動帳(句: str, 其餘文: str) -> bool:
    import 接基本行
    import 詞形
    import 螺旋語 as 語
    from 基本.查 import 動作類
    from 概念 import 能丟嗎
    底 = 接基本行.基本行(句)
    詞表 = {d['號']: d for d in 語.取欄(底, '詞')}
    幹 = lambda w: 詞形.幹(w) or w
    他詞 = {幹(w) for w in re.findall('[a-z]+', 其餘文.lower())}
    非人 = {幹(d['原形'].lower()) for d in 詞表.values() if d.get('型別') != '人' and d.get('原形')}
    if not 非人 & 他詞:
        return False
    from 概念 import 動作
    動們 = [d['原形'] for d in 語.取欄(底, '動')]
    if 動們 and all((動作.看(w).哪種 == '放' for w in 動們)) and any((d['哪種'] == '全部' for d in 語.取欄(底, '用處'))):
        return False
    if any((類 in ('變多變少', '進出', '變大變小', '倍數', '還回去') for _, 類 in 能丟嗎.哪幾個(句, 底))):
        return True
    動表 = {d['號']: d['原形'] for d in 語.取欄(底, '動')}
    角 = 語.取欄(底, '角')
    for 號, 原 in 動表.items():
        if 動作類(原) == '移動':
            同動 = [r for r in 角 if r.get('號') == 號]
            有非人主 = any((r.get('角色') == '主' and r.get('誰') in 詞表 and (詞表[r['誰']].get('型別') != '人') and (幹(詞表[r['誰']]['原形'].lower()) in 他詞) for r in 同動))
            有去來 = any((r.get('角色') in ('到', '從') for r in 同動))
            if 有非人主 and 有去來:
                return True
    return False

def _漏了無數動帳句(換, 題: str, 新: str) -> str:
    import 讀者寫行
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if len(前) < 2:
        return ''
    import 抽的說法
    for i, 句 in enumerate(前):
        if re.search('(?i)\\bat random\\b', 句) and 抽的說法.問機會(問):
            continue
        if 只說有(句) or any((d.值 for d in 讀者寫行.數們(句))):
            continue
        其餘 = ' '.join([*前[:i], *前[i + 1:], 問])
        if (說得出 := getattr(換, '說得出', None)) and 說得出(題, 句) or not _無數但動帳(句, 其餘):
            continue
        try:
            if 換(其餘) == 新:
                return 句
        except Exception:
            continue
    return ''

def 漏了句(換, 題: str, 新: str) -> str:
    import 讀者寫行
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if len(前) < 2:
        return ''
    for i, 句 in enumerate(前):
        if not 要緊的動作(句) and (只說有(句) or not any((d.值 for d in 讀者寫行.數們(句)))):
            continue
        try:
            if 換(' '.join([*前[:i], *前[i + 1:], 問])) == 新:
                return 句
        except Exception:
            continue
    return ''
_小數 = re.compile('(?i)(?<![\\w-])(two|three|four|five|six|seven|eight|nine)(?= (?!of\\b|or\\b|to\\b|times\\b|dozen\\b|hundred\\b|thousand\\b|and a\\b|halves\\b|thirds?\\b|quarters?\\b|fourths?\\b|fifths?\\b|sixths?\\b|eighths?\\b|tenths?\\b)|[.,])')

def 做了幾個的數(題: str) -> list:
    import 省掉的那樣
    import 詞形
    前 = lambda m: (re.findall('[A-Za-z]+|[.,;]', 題[:m.start()]) or ['.'])[-1].lower()
    場們 = 省掉的那樣.第幾場們(題)
    return [m for m in _小數.finditer(題) if m.start() not in 場們 and ((w := 前(m)) in ('and', 'another', 'then', '.', ',') or (w not in ('week', 'day', 'month', 'year', 'hour') and 詞形.動詞原形(w)))]

def 換成數字(題: str) -> str:
    import 英文拆接
    for m in reversed(做了幾個的數(題)):
        題 = 題[:m.start()] + 英文拆接.數字詞(m[0]) + 題[m.end():]
    return 題

def 漏了英文數字(題: str, 新: str) -> str:
    import 英文拆接
    for m in 做了幾個的數(題):
        if not re.match(' (?:on|in|at|before|after|during|yesterday|today|later|more|and)\\b|[.,]', 題[m.end():]):
            continue
        if re.search('(?i)\\b(?:in|at|on|after|before|during|by|from|to) [a-z]+ $', 題[:m.start()]):
            continue
        幾次 = lambda 文: len(re.findall(f'(?i)(?<![\\w.-])(?:{m[0]}|{英文拆接.數字詞(m[0])})(?![\\w-]|\\.\\d)', 文))
        if 幾次(新) < 幾次(題):
            return m[0]
    return ''

def 漏了每一個(題: str, 新: str) -> str:
    import 分開說
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    from 基本.查 import 用處的字
    if 接基本行.中文題(題) or {*re.findall('[a-z]+', 新.lower())} & {*用處的字('每一個')}:
        return ''
    新數 = re.findall('\\d+(?:\\.\\d+)?', 新)
    數 = lambda 句: {d['值'] for d in 語.取欄(list(接基本行.基本行(str(句))), '數') if d['值'][:1].isdigit()}
    for 句 in 題文正規.切句(題)[:-1]:
        if len((兩句 := 分開說.每個都是(句))) == 2 and (同 := (數(兩句[1][0]) & {*新數})) and (not any((新數.count(n) == int(幾) > 1 for n in 同 for 幾 in 數(兩句[0][0]) if 幾.isdigit()))):
            return 句
    return ''

def 漏了哪一種(換, 題: str, 新: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if len(前) < 2 or 接基本行.中文題(題):
        return ''

    def 說哪種(句: str) -> tuple:
        行 = list(接基本行.基本行(句))
        名 = {d['號']: d['原形'] for d in 語.取欄(行, '詞')}
        角 = 語.取欄(行, '角')
        樣 = {r['誰'] for r in 角 if r['角色'] == '主' and r['誰'] in 名 and any((k['號'] == r['號'] and k['角色'] == '樣' for k in 角))}
        動 = {d['號']: d['原形'] for d in 語.取欄(行, '動')}
        弄 = {(名[r['誰']], 動.get(r['號'])) for r in 角 if r['誰'] in 名 and r['依據'] == '被動的主詞' and (not any((k['號'] == r['號'] and k['角色'] == '由' for k in 角)))}
        return (行, 名, {名[x] for x in 樣}, 弄)
    行, 名, 樣, 弄 = 說哪種(問)
    問的 = {名[d['跟']] for d in 語.取欄(行, '數') if d['值'] == 'x' and d['跟'] in 名}
    修了 = {名[d['號']] for d in 語.取欄(行, '修') if d['號'] in 名}
    弄 = {x for x in 弄 if x[0] in 問的}
    if not 問的 & (修了 | 樣) and (not 弄):
        return ''
    for i, 句 in enumerate(前):
        _, _, 這樣, 這弄 = 說哪種(句)
        if 問的 & (修了 | 樣) and (這樣 | {x[0] for x in 這弄}) & 問的 or 弄 & 這弄:
            try:
                if 換(' '.join([*前[:i], *前[i + 1:], 問])) == 新 and (not ((說得出 := getattr(換, '說得出', None)) and 說得出(題, 句))):
                    return 句
            except Exception:
                continue
    return ''

def 漏了幾成(題: str, 新: str) -> str:
    成 = '(?<![\\d.])(\\d+(?:\\.\\d+)?)(?: ?%| percent\\b)'
    光 = lambda 文: re.findall('(?<![\\d./])\\d+(?:\\.\\d+)?(?![\\d%/]|\\.\\d| ?%| percent\\b)', 文)
    舊成, 新成, 舊光, 新光 = (re.findall(成, 題), re.findall(成, 新), 光(題), 光(新))
    if '100' in 舊光 + 新光:
        return ''
    return next((f'{n} percent' for n in 舊成 if n not in 新成 and n in 新光 and (n not in 舊光)), '')

def 漏了問的單位(題: str, 新: str) -> str:
    import 單位換算
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    查 = lambda 文: {u.canon: w for w in re.findall('[a-z]+', 文.lower()) if (u := 單位換算.單位(w)) and u.dim != '個數'}
    題有, 新有 = (查(' '.join(身)), 查(新))
    for 名, 字 in 查(問).items():
        if 名 not in 新有 and 名 not in 題有 and any((單位換算.倍(別, 字) not in (None, 1) for 別 in 題有.values())):
            return 字
    return ''

def 丟了(換, 題: str, 新: str, 看地方: bool=True) -> str:
    if 新 == 題:
        return ''
    if (漏 := 漏了英文數字(題, 新)) and (not ((說得出 := getattr(換, '說得出', None)) and all((說得出(題, x) for x in __import__('題文正規').切句(題) if re.search(f'\\b{漏}\\b', x))))):
        return f'{漏} 換完不見了'
    if (漏 := 漏了幾成(題, 新)):
        return f'{漏} 換完變成幾個'
    if (漏 := 漏了動作(換, 題, 新)):
        return f'{漏} 換完不見了'
    if (漏 := 漏了問的單位(題, 新)):
        return f'問的是 {漏}，換完不見了'
    if 看地方 and (漏 := 漏了數(換, 題, 新)):
        return f'{漏} 沒看就換了'
    if (漏 := 漏了每一個(題, 新)):
        return f'沒看每一個：{漏}'
    if (漏 := 漏了哪一種(換, 題, 新)):
        return f'沒看哪一種：{漏}'
    if (種 := 問的哪一種沒提過(題, False)) and (not re.search(f'\\b{re.escape(種)}\\b', 新)):
        return f'問的是 {種} 的，換完不見了'
    if (漏句 := _漏了無數動帳句(換, 題, 新)):
        return f'略掉會動帳的句子：{漏句}'
    import 放在別處
    if 放在別處.換丟了(題, 新):
        return '放在哪裡換完不見了'
    import 題文正規
    問 = (題文正規.切句(題) or [''])[-1]
    if not 問 or not 題.endswith(問):
        return ''
    新問 = (題文正規.切句(新) or [''])[-1]
    for 甲, 乙 in _別的(題, 問, 看地方):
        if re.search(f'\\b{re.escape(甲)}\\b', 新問):
            continue
        另 = 題[:len(題) - len(問)] + re.sub(f'\\b{re.escape(甲)}\\b', 乙, 問)
        try:
            if 換(另) == 新:
                return f'{甲} 和 {乙} 換完就分不出來'
        except Exception:
            continue
    return ''
