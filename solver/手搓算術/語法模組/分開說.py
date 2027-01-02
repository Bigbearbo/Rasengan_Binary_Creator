# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 數詞
import 移轉字
import 螺旋語 as 語
import 詞形
from 基本 import 查
from 基本.查 import 字式
from 拆價 import 一筆錢, 元
from 補省略 import 段, 補
_每字 = '|'.join(sorted((w for w in 查.用處的字('每一個') if w.isascii() and w.isalpha())))
_比字 = '|'.join(sorted((w for w in 查.用處的字('比多少') if w.isascii())))
_人 = '(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+|(?:[Hh]is|[Hh]er|[Tt]he|[Tt]heir) [a-z]+'
_列 = f'(?P<列>(?:{_人})(?:, (?:{_人}))*,? and (?:{_人}))'
_各 = re.compile(f'(?:(?P<時>(?:Then|Later|Next|Finally|Now|Yesterday|Today|On [A-Z][a-z]+|At [a-z]+)),? )?(?:(?P<b>Both|(?:{_每字.title()}) of) )?{_列} (?:(?P<e>{_每字}|both|all) )?(?P<後>[a-z]+ .*\\d.*|[a-z]+ .+)$')
_不是各做各的 = re.compile('\\b(?:together|altogether|in total|in all|combined|other|than|as)\\b')

def _每一個(一: str, 位: int) -> list:
    return [('Each ', None), (一, 位), (' ', None)]

def _一個人(動: str) -> str:
    import 詞形
    if 動 == 'have':
        return 'has'
    表 = 詞形.動詞變化(動) or {}
    return 表['三'] if 表.get('三') and 表.get('過') != 動 and (詞形.動詞原形(動) == 動) else 動

def _切人(列: str, 起: int) -> list:
    return [(m[0], 起 + m.start()) for m in re.finditer(_人, 列)]
_一位 = '(?:[A-Z][a-z]+|(?:[Aa]n?|[Tt]he|[Oo]ne) [a-z]+)'
_依序 = re.compile(f'^(?P<a>{_一位}) and (?P<b>{_一位}) ' + '(?P<動>[a-z]+) (?P<甲>\\$?\\d[\\d.,]*(?= and )|[^\\s,]+ [a-z]+(?: [a-z]+)?) and (?P<乙>\\$\\d[\\d.]*|[^\\s,]+ [a-z]+(?: [a-z]+)?),? respectively\\.$')
from 詞形 import 單 as _單
_給兩個 = [re.compile(f'^(?P<前>(?:On [A-Z][a-z]+, )?(?:{_人}) (?P<動>[a-z]+)) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+) (?:{_每字}) to {_列}\\.$'), re.compile(f'^(?P<前>(?:On [A-Z][a-z]+, )?(?:{_人}) (?P<動>[a-z]+)) {_列} (?P<量>\\S+ (?:[a-z]+ )?[a-z]+) (?:{_每字})\\.$')]

def _給兩個人(句: str) -> list:
    import 詞形
    m = next((m for 式 in _給兩個 if (m := 式.match(句))), None)
    if not m or (詞形.動詞原形(m['動']) or m['動']) not in _給人的動作 or m['量'][:1] == '$':
        return []
    return [(段([(m['前'], m.start('前')), (' ', None), (m['量'], m.start('量')), (' to ', None), (名, 位), ('.', None)]), [('到', 名, 位)]) for 名, 位 in _切人(m['列'], m.start('列'))]

def 各人(句: str) -> list:
    if (m := _依序.match(句)):
        省 = [(' ', None), (m['乙'].split(' ', 1)[1], m.start('乙') + m['乙'].index(' ') + 1)] if ' ' not in m['甲'] and m['甲'][0] != '$' else []
        return [(段([(m[人][0].upper() + m[人][1:], m.start(人)), (' ', None), (_一個人(m['動']), m.start('動')), (' ', None), (m[樣], m.start(樣)), *(省 if 樣 == '甲' else []), ('.', None)]), [('主', m[人], m.start(人))]) for 人, 樣 in (('a', '甲'), ('b', '乙'))]
    if (給 := _給兩個人(句)):
        return 給
    m = _各.match(句)
    尾各 = m and _尾各.match(m['後'])
    if not m or not (m['b'] or (m['e'] and m['e'] != 'all') or 尾各) or 句.rstrip().endswith('?'):
        return []
    if _不是各做各的.search(m['後']):
        return []
    出 = []
    動, 尾 = (尾各[1] + '.' if 尾各 else m['後']).split(' ', 1)
    for 名, 位 in _切人(m['列'], m.start('列')):
        塊 = [(名[0].upper() + 名[1:], 位), (' ', None), (_一個人(動), m.start('後')), (' ' + 尾, m.start('後') + len(動))]
        出.append((段(塊), [('主', 名, 位)]))
    return 出
_冠 = "(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[A-Z][a-z]+'s)"
_哪個 = '(?:[a-z]+|\\d+(?:st|nd|rd|th))'
_幾個東西 = re.compile(f'^(?P<冠>{_冠}) (?P<列>{_哪個}(?:, {_哪個})*,? and {_哪個}) (?P<物>[a-z]+)(?P<e> (?:{_每字}))? (?P<後>[a-z]+ .+)$')
_兩樣東西 = re.compile(f'^(?P<列>{_冠} {_哪個}(?: (?!(?:{_每字})\\b)[a-z]+)?(?:, {_冠} {_哪個}(?: (?!(?:{_每字})\\b)[a-z]+)?)*,? and (?i:{_冠}) {_哪個}(?: (?!(?:{_每字})\\b)[a-z]+)?)(?P<e> (?:{_每字}))? (?P<後>[a-z]+ .+)$')

def _是哪個(字: str, 物: str) -> bool:
    import 基本
    import 數詞
    import 螺旋語 as 語
    if 字 in 數詞.第幾 or 字[0].isdigit():
        return True
    行 = 基本.讀(f'The {字} {物} is here.')
    return any((d['修'] == 字 for d in 語.取欄(行, '修'))) and (not any((d['原字'] == 字 for d in 語.取欄(行, '詞'))))

def 有各(文: str) -> bool:
    return bool(re.search(f'\\b(?:{_每字})\\b', 文))

def 各樣(句: str) -> list:
    if 句.rstrip().endswith('?'):
        return []
    m = _幾個東西.match(句)
    if m and (not (_尾各.match(m['後']) or m['e'])) or (m and (not all((_是哪個(w, m['物']) for w in re.findall(_哪個, re.sub('\\band\\b', ' ', m['列'])))))):
        m = None
    同物 = bool(m)
    m = m or _兩樣東西.match(句)
    尾各 = m and _尾各.match(m['後'])
    if not m or not (m['e'] or 尾各) or _不是各做各的.search(m['後']):
        return []
    動, 尾 = (尾各[1] + '.' if 尾各 else m['後']).split(' ', 1)
    出 = []
    for x in re.finditer(_哪個 if 同物 else f'(?P<冠>(?i:{_冠})) {_哪個}(?: (?!and\\b)[a-z]+)?', m['列']):
        if x[0] == 'and':
            continue
        位 = m.start('列') + x.start()
        物 = 詞形.幹(m['物']) or m['物'] if 同物 else ''
        名塊 = [(m['冠'], m.start('冠')), (' ', None), (x[0], 位), (' ', None), (物, m.start('物'))] if 同物 else [(x[0][0].upper() + x[0][1:], 位)]
        頭 = (x[0], 位) if 同物 else (x[0].split(' ', 1)[1], 位 + x[0].index(' ') + 1)
        出.append((段([*名塊, (' ', None), (_一個人(動), m.start('後')), (' ' + 尾, m.start('後') + len(動))]), [('主', *頭)]))
    return 出
_尾各 = re.compile('^([a-z]+ \\S+(?: (?!(?:for|at|costs?|weigh|worth|of|in|to|with|each)\\b)[a-z]+){1,3}) each\\.?$')
_幾人 = re.compile('^(?:(?P<每>Each) of (?:the )?(?P<數二>\\S+) (?P<群二>(?:[a-z]+ )??[a-z]+)|(?P<數>[A-Z0-9]\\S*) (?P<群>(?:(?!each )[a-z]+ )??(?!each )[a-z]+)(?P<e> each)?) (?P<動>[a-z]+) (?P<後>.+?)(?P<尾> each)?\\.$')
_不是動作 = {'have', 'be', 'cost', 'weigh', 'hold', 'contain', 'own', 'need', 'want', 'earn', 'work', 'run', 'walk', 'read', 'share', 'split', 'pay', 'owe', 'carry', 'score'}

def 幾人(句: str) -> list:
    if (出 := _給幾人(句)):
        return 出
    m = _幾人.match(句)
    if not m or bool(m['每']) + bool(m['e']) + bool(m['尾']) != 1:
        return []
    import 文法部件
    import 詞形
    from 讀者寫行 import 字表, 數們
    群, 動 = (m['群二'] or m['群'], m['動'])
    原 = (詞形.查動詞(動) or {}).get('原形') or 詞形.動詞原形(動)
    if not 原 or 原 in _不是動作 or 文法部件._是人(群.split()[-1]) is not True or re.search('\\b(?:each|every|per|than|as|times|together|altogether|total|other|half|for|at|if|then|and then|who|which|that)\\b|[/%]|\\bof (?:the|his|her|their|them)\\b', m['後']):
        return []
    數 = 數們(句)
    n, 後數 = ([d for d in 數 if d.位 == m.start('數二' if m['每'] else '數')], [d for d in 數 if d.位 >= m.start('後') and d.位 < m.end('後')])
    if len(n) != 1 or not str(n[0].值).isdigit() or int(n[0].值) < 2 or (not 後數) or any((not str(d.值).isdigit() or re.match(f"[ -](?:{'|'.join(字表()['時間的字'])})\\b", 句[d.位 + len(d.字):]) for d in 後數)):
        return []
    import 率讀者
    裝幾個 = {d.位 for d in 後數 for w in [(句[d.位 + len(d.字):].split() or [''])[0].lower()] if not d.字.startswith('$') and (re.search('\\b(?:of|with|containing|holding) $', 句[:d.位]) and d is not 後數[0] and (not {w.strip('.,'), 詞形.幹(w.strip('.,'))} & {*率讀者._錢}) or 句[d.位 + len(d.字):][:1] == '-')}
    後數 = [d for d in 後數 if d.位 not in 裝幾個]
    if not 後數:
        return []
    import 拆兩句
    起, 群位 = (n[0].位, m.start('群二' if m['每'] else '群'))
    一 = ' '.join([*群.split()[:-1], 詞形.幹(群.split()[-1]) or 群.split()[-1]])
    有幾個 = 拆兩句.寫(句, ['There are ', (起, 起 + len(n[0].字)), ' ', (群位, 群位 + len(群))])
    return [*有幾個, (段([*_每一個(一, 群位), (_一個人(動), m.start('動')), (' ', None), (句[m.start('後'):m.end('後')], m.start('後')), ('.', None)]), [])]
_兩個都 = re.compile(f"^(?:Both(?: of them| (?:the )?(?P<群>[a-z]+s))?|(?i:{字式('做事的代名詞')}) both) (?P<動>[a-z]+)(?P<尾> .+)$")

def 兩個都(句: str, 帳) -> list:
    m = _兩個都.match(句)
    if m and len((尾 := m['尾'].strip(' .').lower().split())) <= 3 and ('東南西北' in 查.字的用處(尾[-1])) and (not set(尾[:-1]) - {'to', 'due', 'the'}):
        return [(段([(f"The {m['群']}s " if m['群'] else 'They ', None), (m['動'], m.start('動')), (m['尾'], m.start('尾'))]), [])]
    做的 = {帳.填.get(f[3], f[3]) for f in 帳.事實 if f[0] == '做率'}
    if not m or len(做的) != 2 or any(('+' in x or x not in 帳.提過 for x in 做的)) or (any((x.類 == '人' and h not in 做的 for h, x in 帳.提過.items())) and any((帳.提過[h].類 == '人' for h in 做的))):
        return []
    return [(段([('They ', None), (m['動'], m.start('動')), (m['尾'], m.start('尾'))]), [])]

def 一開始是空的(句: str) -> list:
    import 接基本行
    import 文法部件
    行 = list(接基本行.基本行(句)) if not 句.rstrip().endswith('?') else []
    動, 詞 = ([d for d in 語.取欄(行, '動') if d['位'].isdigit()], {d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()})
    if not 動 or '起頭' not in 查.字的用處(動[0]['原形']):
        return []
    主 = [詞[r['誰']] for r in 語.取欄(行, '角') if r['號'] == 動[0]['號'] and r['角色'] == '主' and (r['誰'] in 詞)]
    後 = 句[int(動[0]['位']) + len(動[0]['原字']):].strip(' .')
    帶的 = [r['誰'] for r in 語.取欄(行, '角') if r['號'] == 動[0]['號'] and r['角色'] == '帶']
    沒有 = len(帶的) == 1 and any((n['跟'] == 帶的[0] and n['值'] == 'no' for n in 語.取欄(行, '數')))
    if len(主) != 1 or '容器' not in 文法部件.型別(主[0]['原形']) or (not (沒有 or '裡面沒東西' in 查.字的用處(後))):
        return []
    return [(段([(句[:int(主[0]['位']) + len(主[0]['原字'])], 0), (' is empty.', None)]), [])]
_幾長 = '(?:\\d+(?:\\.\\d+)?(?:/\\d+)?)[ -][a-z]+'
_哪邊 = {'length': 'long', 'width': 'wide', 'breadth': 'wide', 'height': 'high', 'depth': 'deep'}

def 三邊寫成一句(句: str) -> list:
    邊 = '|'.join(_哪邊)
    件 = [(m.start(), m.end(), m['數'] or m['數二'], m['邊'] or m['邊二']) for m in re.finditer(f'(?P<數>{_幾長}) in (?P<邊>{邊})\\b|\\b(?:an? |its )?(?P<邊二>{邊}) of (?P<數二>{_幾長})', 句)]
    if not 2 <= len(件) <= 3 or len({_哪邊[x[3]] for x in 件}) != len(件) or any((句[a[1]:b[0]] not in (', ', ' and ', ', and ') for a, b in zip(件, 件[1:]))):
        return []
    頭 = re.fullmatch('(?P<主>(?:An?|The|Its?) ?[a-z -]*?) (?:measures|is|has|measured|had|with)(?: (?:a|dimensions of))? ?', 句[:件[0][0]])
    尾 = re.fullmatch(',? and (?=it |its )(?P<尾>.+)|\\.', 句[件[-1][1]:])
    if not 頭 or not 尾:
        return []
    塊 = [(頭['主'], 0), (' is ', None)]
    for k, (起, _, 數, 邊) in enumerate(件):
        塊 += [((' and ' if len(件) == 2 else ', and ') if k == len(件) - 1 else ', ', None)] * (k > 0) + [(數, 句.index(數, 起)), (f' {_哪邊[邊]}', None)]
    位 = 件[-1][1] + 尾.start('尾') if 尾['尾'] else 0
    return [(段([*塊, ('.', None)]), []), *([(段([(句[位].upper(), None), (句[位 + 1:], 位 + 1)]), [])] if 位 else [])]

def 一份裝多少(句: str) -> list:
    import 接基本行
    行 = list(接基本行.基本行(句)) if ' in ' in 句 and ' of ' in 句 and (not 句.rstrip().endswith('?')) else []
    動 = [d for d in 語.取欄(行, '動') if d['位'].isdigit()]
    if len(動) != 1 or '一份一份來' not in 查.字的用處(動[0]['原形']) or 動[0]['情形'] not in ('發生', '能'):
        return []
    詞, 角, 數 = ({d['號']: d for d in [*語.取欄(行, '詞'), *語.取欄(行, '字')] if d['位'].isdigit()}, 語.取欄(行, '角'), [n for n in 語.取欄(行, '數') if n['位'].isdigit()])
    誰 = lambda *色: [詞[r['誰']] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] in 色 and (r['誰'] in 詞)]
    貨, 器, 價 = (誰('受') or 誰('主'), 誰('處'), 誰('價'))
    if len(貨) != 1 or len(器) != 1 or 價 or (len(數) != 1) or (器[0]['單複'] != '多') or (句[int(器[0]['位']) + len(器[0]['原字']):int(數[0]['位'])] != ' of '):
        return []
    一, 貨頭 = (詞形.幹(器[0]['原字'].lower()), int(貨[0]['位']))
    幾, 迄 = (int(數[0]['位']), len(句.rstrip(' .')))
    量 = 詞.get(數[0]['跟'])
    有單位 = bool(量) and 量['原字'].isalpha() and (int(量['位']) > 幾)
    if not 一 or 句[迄:] != '.' or (貨頭 and 句[:貨頭].strip().lower() in ('the', 'these', 'those')) or (len(句[幾:迄].split()) != 1 + 有單位):
        return []
    名 = 句[:貨頭 + len(貨[0]['原字'])]
    名 = 名[0].lower() + 名[1:]
    return [(段([(f'Each {一} holds ', None), (句[幾:迄], 幾), (' of ' if 有單位 else ' ', None), (名, 0), ('.', None)]), [])]

def 一瓶裝多少又多少錢(句: str) -> list:
    import 單位換算
    import 文法部件
    m = re.fullmatch(f"(?P<每>One|An?|{查.字式('每一個')}) (?P<器>[a-z]+) of (?P<貨>[a-z]+(?: [a-z]+)?) (?P<動>[a-z]+) (?P<量>\\d+(?:[./]\\d+)?) (?P<單>[a-z]+)(?:,? and (?P<價>(?:costs?|sells? for|is sold for) .+))?\\.", 句, re.I)
    if not m or not (m['每'] == 'One' or m['價']) or 查.動作類(詞形.動詞原形(m['動']) or m['動']) != '有' or ('容器' not in 文法部件.型別(m['器'])) or (not 單位換算.單位(m['單'])):
        return []
    前 = [(段([('Each ', None), (m['器'], m.start('器')), (' holds ', None), (m['量'], m.start('量')), (' ', None), (m['單'], m.start('單')), (' of ', None), (m['貨'], m.start('貨')), ('.', None)]), [('就是每一個', m['每'], m.start('每'))] if m['每'] == 'One' else [])]
    return 前 + ([(段([('Each ', None), (m['器'], m.start('器')), (' ', None), (m['價'], m.start('價')), ('.', None)]), [])] if m['價'] else [])

def 一定要就是這樣(句: str) -> list:
    import 接基本行
    if not re.match(f"(?i)(?:{查.字式('每一個')}) ", 句) or 句.endswith('?'):
        return []
    行 = list(接基本行.基本行(句))
    動 = [d for d in 語.取欄(行, '動') if d['位'].isdigit()]
    m = re.search(' (?:must|has to|needs to|should) ', 句)
    if len(動) != 1 or not m or int(動[0]['位']) != m.end() or (查.動作類(動[0]['原形']) not in ('拿到', '有', '用掉')) or re.search('\\b(?:more|at least|another|not)\\b', 句):
        return []
    尾 = re.sub('(?<=\\d) (?:complete|full|whole) ', ' ', 句[m.end() + len(動[0]['原字']):])
    return [(段([(句[:m.start()] + ' ', 0), ('needs' if 查.動作類(動[0]['原形']) == '拿到' else 詞形.動詞變化(動[0]['原形'])['三'], m.end()), (尾, m.end() + len(動[0]['原字']))]), [])]

def 帶著尺寸又有(句: str) -> list:
    m = re.fullmatch(f'(?P<主>(?:An?|The) (?:[a-z]+ )?(?P<名>[a-z]+)),? (?P<寸>{_幾長} (?:long|wide|high|tall|deep)(?:(?:, and|,| and) {_幾長} (?:long|wide|high|tall|deep))*),? (?P<後>(?:has|contains|needs|holds) .+)', 句)
    if not m:
        return []
    return [(段([(m['主'], 0), (' is ', None), (m['寸'], m.start('寸')), ('.', None)]), []), (段([('The ', None), (m['主'].split(' ', 1)[1], m['主'].index(' ') + 1), (' ', None), (m['後'], m.start('後'))]), [])]

def 牆上有門(句: str) -> list:
    m = re.fullmatch('There (?:is|was) (?P<洞>an? (?:[a-z]+ )?(?P<名>[a-z]+)) (?:on|in) (?P<牆>(?:the|this|that|his|her|one) (?:[a-z]+ )?[a-z]+)(?P<後> (?:that|which) .+|, .+|)\\.', 句)
    if not m or '牆上的洞' not in 查.字的用處(m['名']):
        return []
    return [(段([(m['牆'][0].upper() + m['牆'][1:], m.start('牆')), (' has ', None), (m['洞'], m.start('洞')), (m['後'] or '', m.start('後')), ('.', None)]), [])]

def 一批要幾杯(句: str) -> list:
    m = re.fullmatch(f"(?P<每>One|An?|{查.字式('每一個')}) (?P<批>[a-z]+) of [a-z]+(?: [a-z]+)? (?P<動>[a-z]+) (?P<量>\\d+(?:[./]\\d+| \\d+/\\d+)? [a-z]+ of [a-z ]+)\\.", 句, re.I)
    if not m or '照著做的' not in 查.字的用處(m['批']) or '一件要多少' not in 查.字的用處(詞形.動詞原形(m['動']) or ''):
        return []
    return [(段([('Each ', None), (m['批'], m.start('批')), (' needs ', None), (m['量'], m.start('量')), ('.', None)]), [('就是每一個', m['每'], m.start('每'))] if m['每'] == 'One' else [])]

def 做半份(句: str) -> list:
    import 接基本行
    import 數詞
    行 = list(接基本行.基本行(句)) if re.search(f"(?i)\\b(?:{查.字式('照著做的')})\\b", 句) and (not 句.rstrip().endswith('?')) else []
    動, 詞 = ([d for d in 語.取欄(行, '動') if d['位'].isdigit()], {d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()})
    受 = [詞[r['誰']] for r in 語.取欄(行, '角') if 動 and r['號'] == 動[0]['號'] and (r['角色'] == '受') and (r['誰'] in 詞)]
    數 = [n for n in 語.取欄(行, '數') if n['位'].isdigit() and (not 查.數是(n, '一個'))]
    if len(動) != 1 or 動[0]['情形'] != '發生' or len(受) != 1 or ('照著做的' not in 查.字的用處(受[0]['原形'])):
        return []
    頭, 物, 倍 = (句[:int(動[0]['位'])], 受[0]['原形'], 數詞.倍數詞.get(動[0]['原形']))
    幾 = str(倍) if 倍 and (not 數) else 數[0]['值'].rstrip('*') if len(數) == 1 and 數[0]['跟'] == 受[0]['號'] and (查.動作類(動[0]['原形']) == '做出') and (not 倍) else ''
    if not re.fullmatch('\\d+(?:/\\d+)?', 幾) or (數 and 數[0]['原字'].isdigit() and (int(數[0]['位']) + len(數[0]['原字']) + 1 == int(受[0]['位']))) or len(句[int(受[0]['位']) + len(受[0]['原字']):].strip(' .')) > 0:
        return []
    return [(段([(頭, 0), ('makes ', None), (f"{幾} {(物 if '/' in 幾 or 幾 == '1' else 物 + ('es' if 物.endswith('ch') else 's'))}.", None)]), [])]

def 手邊有幾個(句: str, 帳) -> list:
    m = re.fullmatch('(?:Only |Just )?(?P<幾>\\d+) (?P<物>[a-z]+(?: of [a-z]+| [a-z]+)?) (?P<是>are|were) (?P<樣>[a-z ]+)\\.', 句)
    if not m or '手邊有的' not in 查.字的用處(m['樣']) or m['樣'] in ('remaining', 'left'):
        return []
    頭 = 詞形.幹(m['物'].split(' of ')[0].split()[-1])
    if any((詞形.幹(帳.提過[f[4]].字.split(' of ')[0].split()[-1].lower()) == 頭 for f in 帳.事實 if f[0] == '量' and f[4] in 帳.提過)):
        return []
    return [(段([(f"There {m['是']} ", None), (m['幾'], m.start('幾')), (' ', None), (m['物'], m.start('物')), ('.', None)]), [])]

def 放進那一個(句: str, 帳) -> list:
    m = re.fullmatch('(?P<頭>[A-Z][a-z]* (?:[a-z]+ )?(?P<動>[a-z]+)) in (?P<量>(?:another )?\\d+ (?:more )?[a-z]+(?: [a-z]+)?)\\.', 句)
    桶們 = {x.字.lower() for x in 帳.提過.values() if x.類 == '容器' and (not x.多)}
    if not m or 查.動作類(詞形.動詞原形(m['動']) or m['動']) != '放' or len(桶們) != 1:
        return []
    return [(段([(m['頭'], 0), (' ', None), (m['量'], m.start('量')), (f' in the {桶們.pop()}.', None)]), [])]

def 開車的就是那輛車(句: str, 帳) -> list:
    m = re.match('The (?P<人>[a-z]+) (?P<動>[a-z]+)(?= )', 句)
    if not m or '開車的人' not in 查.字的用處(m['人']):
        return []
    import 文法部件
    車們 = [x.字.split('·')[0] for x in 帳.提過.values() if '車' in 文法部件.型別(x.字.split()[-1].lower())]
    原 = 詞形.動詞原形(m['動']) or m['動']
    if len(車們) != 1 or any((x.類 == '人' and x.字.lower() != m['人'] for x in 帳.提過.values())) or (not (查.動作類(原) == '移動' or re.search(' (?:speed|pace) of \\d', 句))):
        return []
    return [(段([('The ', 0), (車們[0], None), (句[m.end('人'):], m.end('人'))]), [])]
_每 = 字式('每一個')
_各做多快 = re.compile(f"^(?:(?i:{_每}) of (?:the )?(?P<數二>\\S+) (?P<群二>[a-z]+)|(?P<數>\\S+) (?P<群>(?:(?!{_每} )[a-z]+ )?(?!{_每} )[a-z]+) {_每}) (?P<動>[a-z]+) (?P<後>\\S+ .*?\\b(?:{字式('一個')}|{_每}) {字式('一段時間')}\\b.*)\\.$")

def 每個多快(句: str) -> list:
    m = _各做多快.match(句)
    if not m or re.search(f"\\b(?:{字式('在跟別的比', '一起做')}|other|if|then|who|which|that|and)\\b", m['後']):
        return []
    import 詞形
    from 讀者寫行 import 數們
    格 = '二' if m['群二'] else ''
    群, 數 = (m['群' + 格], next((d for d in 數們(句) if d.位 == m.start('數' + 格)), None))
    一 = ' '.join([*群.split()[:-1], 詞形.幹(群.split()[-1])])
    if not 數 or not str(數.值).isdigit() or int(數.值) < 2 or (一 == 群):
        return []
    甲 = [('There are ', None), (m['數' + 格], m.start('數' + 格)), (' ', None), (群, m.start('群' + 格)), ('.', None)]
    乙 = [*_每一個(一, m.start('群' + 格)), (_一個人(m['動']), m.start('動')), (' ' + m['後'] + '.', m.start('後') - 1)]
    return [(段(甲), []), (段(乙), [])]
_幾天 = re.compile(f"^(?P<頭>[A-Za-z][A-Za-z ]*? [a-z]+) (?P<列>\\d[\\d.]*(?:,? \\d[\\d.]*)*,? and \\d[\\d.]*) (?P<物>[a-z]+(?: of [a-z]+)?) (?:on|in|over|during) (?P<幾>\\S+) (?:(?:different|consecutive|straight) )?(?P<段>{字式('一段時間', '一天裡的時段')})s\\.$")

def 幾天各多少(句: str) -> list:
    from 分數字 import _序
    from 數詞 import 個
    from 讀者寫行 import 數們
    m = _幾天.match(句)
    數 = list(re.finditer('\\d[\\d.]*', m['列'])) if m else []
    幾 = next((w for w, n in 個.items() if n == len(數)), '')
    if not 數 or not any((d.位 == m.start('幾') and str(d.值) == str(len(數)) for d in 數們(句))) or (not 幾):
        return []
    return [(段([(m['頭'], m.start('頭')), (' ', None), (n[0], m.start('列') + n.start()), (' ', None), (m['物'], m.start('物')), (f' on the {_序(詞)} ', None), (m['段'], m.start('段')), ('.', None)]), [('值', f'{len(數)}＝{len(數)}', m.start('幾'))] if i == 0 else [('主', m['頭'], m.start('頭'))]) for i, n in enumerate(數) for 詞 in [next((w for w, v in 個.items() if v == i + 1))]]
_給人的動作 = ('give', 'send', 'mail', 'sell', 'lend', 'hand')
_給 = '(?P<主>[A-Z][a-z]+|[A-Z][a-z]+ [a-z]+) (?P<動>[a-z]+)'
_給們 = [re.compile(f'^{_給} (?P<量>\\S+ (?:[a-z]+ ){{0,2}}[a-z]+) to each of (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>(?:[a-z]+ )?[a-z]+)\\.$'), re.compile(f'^{_給} each of (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>[a-z]+) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+)\\.$'), re.compile(f'^{_給} (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>[a-z]+) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+) each\\.$')]

def _給幾人(句: str) -> list:
    import 文法部件
    import 詞形
    from 讀者寫行 import 數們
    m = next((m for 式 in _給們 if (m := 式.match(句))), None)
    if not m or (詞形.動詞原形(m['動']) or m['動']) not in _給人的動作 or 文法部件._是人(m['群'].split()[-1]) is not True:
        return []
    數 = {d.位: d for d in 數們(句)}
    人, 個 = (數.get(m.start('數')), 數.get(m.start('量')))
    if len([d for d in 數.values() if d.字.lower() != 'each']) != 2 or not all((d and str(d.值).isdigit() for d in (人, 個))) or int(人.值) < 2 or 個.字.startswith('$'):
        return []
    積, 物 = (str(int(人.值) * int(個.值)), m.start('量') + len(個.字))
    return [(段([(句[:m.end('動')], 0), (' ' + 積, None), (句[物:m.end('量')], 物), (' to ', None), (m['誰'] or 'the ', m.start('誰') if m['誰'] else None), (m['群'], m.start('群')), ('.', None)]), [('值', f'{積}＝{人.值}×{個.值}', 個.位)])]
_他們各 = re.compile('^(?P<誰>They each|Each of them|Each) (?P<動>[a-z]+)(?P<尾> .*\\d.*)$|^(?P<誰二>They) (?P<後>[a-z]+ .*\\beach\\.?)$')

def 那群每人(句: str, 帳) -> list:
    import 接基本行
    行 = list(接基本行.基本行(句)) if 有各(句) else []
    代 = next((d for d in 語.取欄(行, '代') if d['位'] == '0' and '多' in d['線索']), None)
    角們 = 語.取欄(行, '角')
    做 = {v['號']: v['原形'] for v in 語.取欄(行, '動')}
    動 = next((做[r['號']] for r in 角們 if 代 and r['誰'] == 代['號'] and (r['角色'] == '主') and (r['號'] in 做)), '')
    if not 動 or not any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處'))) or any((r['角色'] in ('共', '比') for r in 角們)) or (not any((n['值'].isdigit() for n in 語.取欄(行, '數')))):
        return []
    import 詞形通用
    from 基本.查 import 動作類
    類, 人們 = (動作類(動), [x for x in 帳.提過.values() if x.類 == '人'])
    if len(人們) != 1 or not 人們[0].多 or 類 in ('是', '不明', None) or (類 == '有' and any((x.多 and x.類 != '人' for x in 帳.提過.values()))):
        return []
    群 = 詞形通用.生(人們[0].字.lower(), 'n', '複') or 人們[0].字
    後 = len(代['原字'])
    return [(段([('The ' + 群, None), (句[後:], 後)]), [('主', 群, 0)])]

def 每人(句: str, 帳) -> list:
    m = _他們各.match(句)
    if not m or re.search('\\b(?:together|altogether|in total|in all|combined|than|as)\\b|\\beach other\\b|\\bthe other\\b', 句):
        return []
    if m['誰二']:
        if not (尾各 := _尾各.match(m['後'])):
            return []
        誰, 位, (動, 尾) = (m['誰二'], m.start('後'), (尾各[1] + '.').split(' ', 1))
        尾 = ' ' + 尾
    else:
        誰, 位, 動, 尾 = (m['誰'], m.start('動'), m['動'], m['尾'])
        import 詞形
        形 = (詞形.查動詞(動) or {}).get('形')
        if 形 != '過' and 動 not in ('has', 'have') and (形 != ('原' if 誰 == 'They each' else '三')):
            return []
        if re.search('\\beach\\b', 尾):
            return []
    人們 = [x for x in 帳.提過.values() if x.類 == '人']
    if len(人們) != 2 or any((x.多 or not x.字[:1].isupper() or re.search(f'\\b{re.escape(x.字)}\\b', 句) for x in 人們)):
        return []
    return [(段([(x.字, None), (' ', None), (_一個人(動), 位), (尾, 位 + len(動))]), [('主', x.字, 0)]) for x in 人們]
_每 = re.compile('^(?P<主>.+?) (?P<動>[a-z]+)(?P<中>(?: [A-Z][a-z]+| him| her| them)?) (?P<數>\\S+) of each(?P<類> (?:color|kind|type|one|size))?(?= |\\.|$)')

def 每樣(句: str, 帳) -> list:
    if (人 := (每人(句, 帳) or 那群每人(句, 帳))):
        return 人
    m = _每.match(句)
    if not m:
        return []
    人們 = [x.號 for x in 帳.提過.values() if x.字 == m['主']] if m['主'][:1].isupper() and m['主'].lower() not in ('he', 'she', 'it', 'they') else [h for h, x in 帳.提過.items() if _代得上(m['主'], x)]
    有 = {p: 樣 for p in 人們 if len((樣 := _手上(帳, p))) > 1}
    if len(有) != 1:
        return []
    出 = []
    for 字, 事 in next(iter(有.values())):
        出.append((段([(句[:m.end('數')], 0), (' ', None), (字, None), (句[m.end():], m.end())]), [('物', 字, m.end('數') + 1)]))
    return 出

def 一枚(句: str, 帳) -> list:
    import 數
    for m in re.finditer('\\b(?P<一>[Aa]|[Oo]ne) (?P<字>[a-z]+)(?=[.,]| (?:from|in|on|at|to|for|and|with|under|by)\\b(?! \\d))', 句):
        份 = next((str(n.值) for n in 數.吃數(句) if n.起 == m.start() and n.迄 == m.end() and ('/' in str(n.值))), '')
        if 份 and any((x.字 == m['字'] and x.類 != '單位' for x in 帳.提過.values())):
            return [(段([(句[:m.start()], 0), ('1', m.start()), (句[m.start('字') - 1:], m.start('字') - 1)]), [('值', f'1＝不是{份}', m.start())])]
    return []
_前後者 = re.compile("\\b(?P<冠>[Tt]he) (?P<哪>former|latter)\\b(?!'s)")
_那些 = re.compile(' of (?:(?P<誰>hers|theirs|yours|mine)|the (?P<樣>[a-z]+) ones)\\b')

def _東西們(帳) -> list:
    from 看表 import _帳格
    有 = {h for f in 帳.事實 for _, o in _帳格(f) for h in 帳.可能是(o)}
    return [x for x in 帳.提過.values() if x.號 in 有 and x.類 != '人']

def 前後者(句: str, 帳) -> list:
    if not (m := _前後者.search(句)):
        return []
    if re.match(' [a-z]', 句[m.end():]):
        import 骨架
        if (t := next((t for t in 骨架._剖(句) if t.idx == m.end() + 1), None)) is None or t.tag_ == 'NN' or t.pos_ == 'ADJ':
            return []
    人 = [x for x in 帳.提過.values() if x.類 == '人' and x.字[:1].isupper() and (x.字 not in ('Former', 'Latter'))]
    物 = _東西們(帳)
    兩 = 人 if len(人) == 2 and len(物) == 1 else 物 if len(人) == 1 and len(物) == 2 else None
    if not 兩:
        return []
    是 = 兩[m['哪'] == 'latter']
    字 = 是.字 if 兩 is 人 else ('the ' if m.start() else 'The ') + 是.字
    return [(段([(句[:m.start()], 0), (字, m.start()), (句[m.end():], m.end())]), [])]

def 那些(句: str, 帳) -> list:
    m = _那些.search(句)
    物 = {x.字.split()[-1] for x in _東西們(帳)}
    源 = [w for d in 帳.行們 for w in re.findall('\\(文 物@\\d+ "([^"]+)"\\)', d) if _單(w.split()[-1]) in 物]
    if not m or len(物) != 1 or (not 源) or (not re.search('\\d|' + '|'.join(('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten')), 句[:m.start()])):
        return []
    字 = {'hers': 'her', 'theirs': 'their', 'yours': 'your', 'mine': 'my'}.get(m['誰']) or f"the {m['樣']}"
    return [(段([(句[:m.start()] + ' of ', 0), (字, m.start() + 4), (' ', None), (源[-1].split()[-1], None), (句[m.end():], m.end())]), [])]

def 那幾雙(句: str, 帳) -> list:
    import 數詞
    from 讀者寫行 import 字表
    後 = '|'.join(字表()['一組後面不是東西'])
    m = re.search(f'\\b(?P<幾>\\d+|another|{數詞.串(數詞.一到(20))})(?P<又>(?: (?:more|extra|additional|other))?) (?P<組>pair|dozen)(?P<多>s?)(?! and (?:\\d|{數詞.串(數詞.一到(20))}\\b))(?=[.,;]| (?:{後})\\b)', 句)
    if not m:
        return []
    說過 = {w.split(' of ')[-1] for d in 帳.行們 if (值 := re.search('\\(文 值@\\d+ "([^"]+)"\\)', d)) and re.search(f"\\b{m['組']}s?\\b", 值[1]) for w in re.findall('\\(文 物@\\d+ "([^"]+)"\\)', d)}
    if len({_單(w) for w in 說過}) != 1:
        return []
    物 = sorted(說過)[0].lower()
    return [(段([(句[:m.end()], 0), (' of ' if m['組'] == 'pair' else ' ', None), (物, None), (句[m.end():], m.end())]), [])]
_因 = re.compile('^(?:Because|(?P<別>Since|As)) (?P<甲>[^,]+), (?P<乙>.+)\\.$')
_緊接著 = re.compile('(?:^|(?<=[.!?] ))(?:Right|Just|Shortly|Soon|Immediately|Long) (?P<字>before|after) ')
_裝幾個 = '(?P<幾%s>\\d+|an?) (?P<箱%s>(?:[a-z]+ ){0,2}?[a-z]+) (?:with|that (?P<先%s>[a-z]+ )?(?:holds?|has|have|contains?|seats?|carry|carries)) (?P<裝%s>\\d+ [a-z]+(?: (?!and\\b)[a-z]+)??)(?P<各%s> [a-z]+)?'
_兩種裝 = re.compile(f"^(?P<主>(?:(?:In|At|On|Inside) [^,\\d]+, )?(?:[Tt]here|[A-Za-z]+(?: [a-z]+){{0,2}}) (?:has|have|had|are|were|contains?|owns?)) {_裝幾個 % (('甲',) * 5)},? and {_裝幾個 % (('乙',) * 5)}\\.$")

def 兩種容器各裝幾個(句: str) -> list:
    import 詞形
    m = _兩種裝.match(句)
    每們 = lambda k: [w.strip() for w in (m['各' + k], m['先' + k]) if w]
    每字 = lambda k: 每們(k) and all((w in 查.用處的字('每一個') for w in 每們(k)))
    if not m or m['箱甲'] == m['箱乙'] or any((not 每字(k) and (每們(k) or m['幾' + k] not in ('1', 'a', 'an')) for k in '甲乙')):
        return []
    每 = next(iter([*每們('甲'), *每們('乙')]), '')
    if not 每:
        return []
    出 = [(段([(m['主'], 0), (' ', None), (句[m.start('幾甲'):m.end('箱甲')], m.start('幾甲')), (' and ', None), (句[m.start('幾乙'):m.end('箱乙')], m.start('幾乙')), ('.', None)]), [])]
    for k in '甲乙':
        *修, 名 = m['箱' + k].split(' ')
        出.append((段([(每.capitalize() + ' ', None), (' '.join([*修, 詞形.單(名) or 名]), m.start('箱' + k)), (' has ', None), (m['裝' + k], m.start('裝' + k)), ('.', None)]), []))
    return 出
_一個寫多 = re.compile('(?<=\\b1 )(?P<修>(?:[a-z]+ )?)(?P<名>[a-z]+s)(?= with (?:\\d|an? |one ))')
_一個當主 = re.compile('(?:(?<=[.!?] )|(?<=, )|(?<=, and )|^)1(?= (?:(?!that |which |who )[a-z]+ ){1,3}(?:holds|has|contains) (?:\\d|one\\b|two\\b))')

def 一個寫單數(題: str) -> str:
    import 詞形
    題 = _一個當主.sub(lambda m: 'one' if 題[:m.start()].endswith((', ', ', and ')) else 'One', 題)
    return _一個寫多.sub(lambda m: m['修'] + (詞形.單(m['名']) or m['名']), 題)

def 緊接著(題: str) -> str:
    return _緊接著.sub(lambda m: m['字'].capitalize() + ' ', 題)
_已 = re.compile('^Having (?P<動>[a-z]+) (?P<甲>[^,]+), (?P<主>(?:the )?[A-Za-z]+) (?P<乙>[^,]+)\\.$')

def _有人做事(話: str) -> bool:
    import 接基本行
    行 = 接基本行.基本行(話[0].upper() + 話[1:] + '.')
    return bool(語.取欄(行, '動')) and any((r['角色'] == '主' for r in 語.取欄(行, '角'))) and (not 語.取欄(行, '數'))
_一群裡幾個 = re.compile('^(?P<群>(?:An?|The|His|Her|My|Our) (?:[a-z]+ )?(?:class|team|group|club|choir|band|crew|troop|squad|office)) (?:of (?P<全>\\d+) (?P<物>[a-z]+) (?P<有>has|had)|(?P<有二>has|had) (?P<全二>\\d+) (?P<物二>[a-z]+),? with) (?P<幾>\\d+) (?:(?P<同>[a-z]+) )?(?P<樣>absent|present|missing|sick|away|injured)(?P<尾>(?: (?:today|now|yesterday|on [A-Z][a-z]+|this [a-z]+))?)\\.$')

def 一群裡幾個怎樣(句: str) -> list:
    if not (m := _一群裡幾個.match(句)) or (m['同'] and m['同'] != (m['物'] or m['物二'])):
        return []
    二 = '' if m['物'] else '二'
    有, 物 = (m['有' + 二], m['物' + 二])
    return [(段([(m['群'], 0), (' ', None), (有, m.start('有' + 二)), (' ', None), (m['全' + 二], m.start('全' + 二)), (' ', None), (物, m.start('物' + 二)), ('.', None)]), []), (段([(m['幾'], m.start('幾')), (' ', None), (物, m.start('物' + 二)), (' are ' if 有 == 'has' else ' were ', None), (m['樣'] + m['尾'], m.start('樣')), ('.', None)]), [('物', 物, m.start('物' + 二))])]
_插一句 = re.compile('(?:^|(?<=[.!?] ))(?P<前>[A-Z][^.!?—–]*?) ?[—–] ?(?P<裡>[^.!?—–]*\\d[^.!?—–]*?) ?[—–] ?(?P<後>[a-z][^.!?—–]*)\\.')

def 破折號裡的一句(題: str) -> str:

    def 換(m):
        頭 = m['裡'].split(', ')[0]
        import 接基本行
        行 = 接基本行.基本行(頭 + '.')
        成句 = 頭[:1].isupper() and 語.取欄(行, '數') and (len(語.取欄(行, '動')) == 1) and any((r['角色'] == '主' for r in 語.取欄(行, '角')))
        名們 = [w[0] for x in re.split(',? and |, ', m['裡']) if (w := x.split())]
        數 = 接基本行.基本行(m['前'] + '.') if 成句 else []
        前 = f"{', '.join(名們[:-1])}{',' * (len(名們) > 2)} and {名們[-1]}" if len(名們) > 1 and all((w[:1].isupper() for w in 名們)) and ([d['值'] for d in 語.取欄(數, '數')] == [str(len(名們))]) else m['前']
        return f"{前} {m['後']}. {m['裡']}." if 成句 else m[0]
    return _插一句.sub(換, 題) if '—' in 題 or '–' in 題 else 題

def 因為(句: str) -> list:
    if (m := _因.match(句)) and (not m['別'] and ',' not in m['乙'] or _有人做事(m['甲'])):
        return [(段([(m['甲'][0].upper() + m['甲'][1:], m.start('甲')), ('.', None)]), []), (段([(m['乙'][0].upper() + m['乙'][1:], m.start('乙')), ('.', None)]), [])]
    if (m := _已.match(句)) and (m['主'][0].isupper() or m['主'].startswith('the ') or m['主'] in ('he', 'she', 'they', 'it')):
        import 切先後
        import 詞形
        if (原 := (詞形.查動詞(m['動']) or {}).get('原形')):
            主 = m['主'][0].upper() + m['主'][1:]
            return [(段([(主, m.start('主')), (' ', None), (切先後._過去(原), m.start('動')), (' ', None), (m['甲'], m.start('甲')), ('.', None)]), [('主', m['主'], m.start('主'))]), (段([(主, m.start('主')), (' ', None), (m['乙'], m.start('乙')), ('.', None)]), [])]
    return []

def _裡面的是() -> dict:
    import json
    from pathlib import Path
    return json.loads((Path(__file__).resolve().parent / '量少幾成.json').read_text(encoding='utf-8'))['裡面的是']
_幾個人的 = re.compile("^(?:The (?P<量>[a-z]+) (?:of|at|in) (?P<誰>(?:the|a|an) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z][a-z]+)*) (?P<是>was|is)|(?P<誰二>(?:The|A|An) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z][a-z]+)*)'s (?P<量二>[a-z]+) (?P<是二>was|is)|(?P<誰三>(?:The|A|An) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z][a-z]+)*) (?P<是三>had|has) an? (?P<量三>[a-z]+) of) (?P<數>\\d[\\d,]*)\\.$")

def 有幾個人(句: str) -> list:
    if not (m := _幾個人的.match(句)):
        return []
    尾 = next((x for x in ('', '二', '三') if m['誰' + x]))
    if (人 := _裡面的是().get(m['量' + 尾])) is None:
        return []
    誰 = re.sub('^(?:a|an|A|An) ', 'the ', m['誰' + 尾]) if 尾 != '三' else m['誰' + 尾]
    return [*([(句, [])] if 尾 != '三' else []), (段([(誰[0].upper() + 誰[1:], m.start('誰' + 尾)), (' ', None), ('had' if m['是' + 尾] in ('was', 'had') else 'has', m.start('是' + 尾)), (' ', None), (m['數'], m.start('數')), (' ', None), (人, m.start('量' + 尾)), ('.', None)]), [])]
_然後現在 = re.compile('^(?P<前>(?P<主>[A-Z][a-z]+(?: and [A-Z][a-z]+)?) [a-z]+\\b[^.]*?),? and (?:[a-z]+ )?(?:now (?P<有>has|have) (?P<後>[^,]+?)|(?P<有二>has|have) (?P<後二>[^,]+?) now)\\.$')

def 然後現在(句: str) -> list:
    if not (m := _然後現在.match(句)):
        return []
    尾, 主 = ('' if m['有'] else '二', m['主'])
    from 讀者寫行 import 字表
    誰 = 主.lower() if 主.lower() in 字表()['代名詞'] else 主
    return [(段([(m['前'], 0), ('.', None)]), []), (段([('Now ', None), (誰, None), (' ', None), (m['有' + 尾], m.start('有' + 尾)), (' ', None), (m['後' + 尾], m.start('後' + 尾)), ('.', None)]), [('主', 主, 0)])]

def 兩個人的各一句(句: str) -> list:
    if 句.rstrip().endswith('?') or not 句.isascii():
        return []
    import 接基本行
    import 拆兩句
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    角, 詞, 數 = (語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')}, {d['跟']: d for d in 語.取欄(行, '數') if d['怎麼跟'] == '其中' and d['值'][:1].isdigit()})
    們 = [d['號們'].split('、') for d in 語.取欄(行, '並列')]
    if len(們) != 1 or len(們[0]) != 2 or (not all((x in 詞 and x in 數 for x in 們[0]))):
        return []
    甲, 乙 = 們[0]
    屬 = {r['號']: r['誰'] for r in 角 if r['角色'] == '屬'}
    動 = [d for d in 語.取欄(行, '動') if {甲, 乙} <= {r['誰'] for r in 角 if r['號'] == d['號'] and r['角色'] == '受'}]
    if len(動) != 1 or len(語.取欄(行, '動')) != 1 or 甲 not in 屬 or (乙 not in 屬) or (屬[甲] == 屬[乙]):
        return []
    動迄 = int(動[0]['位']) + len(動[0]['原字'])
    return 拆兩句.寫(句, [(0, int(詞[甲]['位']) + len(詞[甲]['原字']))], [(0, 動迄), ' ', (int(數[乙]['位']), len(句))])

def 變了再說現在(句: str) -> list:
    if 句.rstrip().endswith('?') or not 句.isascii():
        return []
    import 接基本行
    import 拆兩句
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    動們, 角 = ([d for d in 語.取欄(行, '動') if d['位'].isdigit()], 語.取欄(行, '角'))
    if len(動們) != 2:
        return []
    前, 後 = sorted(動們, key=lambda d: int(d['位']))
    誰 = lambda d: {r['誰'] for r in 角 if r['號'] == d['號'] and (r['角色'] == '主' or r['依據'] == '被動的主詞')}
    類 = {d['類'] for d in 語.取欄(行, '類') if d['號'] == 後['號']}
    if (前['時態'], 後['時態'], 前['情形'], 後['情形']) != ('過去', '現在', '發生', '發生') or '是' not in 類 or (not 誰(前) & 誰(後)):
        return []
    詞們 = [d for d in 語.取欄(行, '詞') if d['位'].isdigit()]
    量們 = {d['號'] for d in 詞們 if d['型別'] in ('度量', '錢') or 'unit_of_measurement' in (d['屬於'] or '').split()}
    數位 = [int(d['位']) for d in 語.取欄(行, '數') if d['跟'] in 量們 and d['值'][:1].isdigit() and d['位'].isdigit()]
    一, 二 = (int(前['位']), int(後['位']))
    if len(數位) != 2 or not 一 < min(數位) < 二 < max(數位):
        return []
    主 = [d for d in 詞們 if int(d['位']) < 一]
    字們 = sorted({(int(d['位']), int(d['位']) + len(d['原字'])) for 種 in ('詞', '字', '數', '動', '代') for d in 語.取欄(行, 種) if d['位'].isdigit() and int(d['位']) <= 二})
    縫 = [(a[1], b[0]) for a, b in zip(字們, 字們[1:]) if a[0] >= min(數位) and 句[a[1]:b[0]].strip(' ,')]
    if not 主 or not 縫:
        return []
    首, 尾 = (next((d for d in 語.取欄(行, '數') if d['位'] == '0' and d['值'] == '1' and d['原字'].isalpha()), None), max((int(d['位']) + len(d['原字']) for d in 主)))
    return 拆兩句.寫(句, [(0, 縫[-1][0])], ['The', (len(首['原字']), 尾), ' ', (縫[-1][1], len(句))] if 首 else [(0, 尾), ' ', (縫[-1][1], len(句))])
_做什麼賺 = re.compile('^(?P<前>.+ (?:made|earned|makes|earns) (?:another )?(?:\\$\\d[\\d,.]*|(?:(?:some|\\S*\\d|x) )?(?P<錢>[a-z]+)))(?P<先> (?:(?:on|this|last) )?[A-Za-z]+)?(?: by| from)? [a-z]+ing(?: [a-z]+){0,2}?(?P<時> (?:on )?[A-Za-z]+)?\\.$')

def 做什麼賺的(句: str) -> list:
    from 文法部件 import 型別
    m = _做什麼賺.match(句)
    if not m or (m['錢'] and '錢' not in 型別(m['錢'])):
        return []
    時們 = {k: bool(m[k]) and '時間' in 型別(m[k].split()[-1]) for k in ('先', '時')}
    return [(段([(m['前'], 0), *[(m[k], m.start(k)) for k, 是 in 時們.items() if 是], ('.', None)]), [])] if 時們['先'] or not m['先'] else []
_各做各賺 = re.compile(f'^(?P<誰>[^,\\d]+?) (?P<動>[a-z]+) (?={一筆錢} )')

def 各做各賺(句: str) -> list:
    m = _各做各賺.match(句)
    if not m or 句[-1:] != '.':
        return []
    段們, 起 = ([], m.end())
    for 斷 in re.finditer(f',? and (?=(?:[a-z]+ )?{一筆錢} )|, (?=(?:[a-z]+ )?{一筆錢} )', 句):
        段們.append((起, 斷.start()))
        起 = 斷.end()
    段們.append((起, len(句) - 1))
    樣 = re.compile(f'(?:(?P<動>[a-z]+) )?(?P<錢>{一筆錢}.*? [a-z]+ing\\b.*)')
    配 = [樣.fullmatch(句[a:b]) for a, b in 段們]
    if len(配) < 2 or not all(配) or any((x['動'] and (not 詞形.動詞原形(x['動'])) for x in 配)):
        return []
    return [(段([(m['誰'], 0), (' ', None), (x['動'] or m['動'], a if x['動'] else m.start('動')), (' ', None), (x['錢'], a + x.start('錢')), ('.', None)]), [] if k == 0 else [('主', m['誰'], 0)]) for k, (x, (a, _)) in enumerate(zip(配, 段們))]
_從哪的 = re.compile('^(?P<前>(?:.+ (?:has|have|had)|There (?:are|were)) \\d+) (?P<物>[a-z]+)(?P<從> from (?:(?:the|a|an|her|his|their|my|our) )?(?P<哪>[a-z]+))\\.$')

def 從哪來的(句: str) -> list:
    from 文法部件 import 型別
    m = _從哪的.match(句)
    if not m or '人' in 型別(m['哪']) or m['哪'].endswith('s') or (not {'時間', '地方', '一群人'} & {*型別(m['哪'])}):
        return []
    return [(段([(m['前'], 0), (' ', None), (m['哪'], m.start('哪')), (' ', None), (m['物'], m.start('物')), ('.', None)]), [])]
_日子在前 = re.compile('(?:(?<=^)|(?<=[.?!] ))(?P<日>On (?P<天>[A-Z][a-z]+)|In (?P<月>[A-Z][a-z]+)) (?=\\d+ (?:more )?[a-z]+ [a-z])')
_每一 = 'every'

def _幾種時() -> tuple:
    from 基本.查 import 用處的字
    return (*sorted((w for w in 用處的字('一段時間') if w.isascii())), 'night')

def 每天的副詞(題: str) -> str:
    if not 題.isascii():
        return 題
    時們 = _幾種時()

    def 換(m) -> str:
        幹 = 'day' if m[1].lower() == 'dai' else 'year' if m[1].lower() == 'annual' else m[1].lower()
        if 幹 not in 時們:
            return m[0]
        return f'{(_每一.capitalize() if m[1][0].isupper() else _每一)} {幹}'
    後 = '(?=[.,;?!]|$| (?:and|but|while|for|to|in|from|at|on|after|until|if|by|with|over|during|into|as)\\b)'
    return re.sub(f'\\b([A-Za-z]+)ly{後}', 換, 題)

def 日子加逗號(題: str) -> str:
    from 文法部件 import 型別
    return _日子在前.sub(lambda m: f"{m['日']}, " if '時間' in 型別(m['天'] or m['月']) else m[0], 題)
_她有過 = re.compile('^(?P<前>.*\\bof )the (?P<中>\\S+ [a-z]+(?: [a-z]+)??)(?: that| which)? (?P<誰>he|she|they|[A-Z][a-z]+) (?:had|has|have|owned|had (?:made|baked|bought|picked|collected|grown|found|caught|drawn))(?P<後>(?: to [A-Z][a-z]+)?)\\.$')

def 她有過(句: str) -> list:
    from 補空格 import _性別
    m = _她有過.match(句)
    主 = m and re.match('([A-Z][a-z]+) ', m['前'])
    if not 主:
        return []
    誰, 主 = (m['誰'], 主[1])
    人們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 句)}
    if 誰[0].isupper():
        if 誰 != 主:
            return []
        的 = 誰 + "'s"
    else:
        性 = {'he': 'm', 'she': 'f'}.get(誰)
        if 性 is None or (主.lower() != 誰 and (_性別(主) not in (性, None) or any((_性別(w) == 性 for w in 人們 - {主})))):
            return []
        的 = {'he': 'his', 'she': 'her'}[誰]
    return [(段([(m['前'], 0), (的, m.start('誰')), (' ', None), (m['中'], m.start('中')), (m['後'], m.start('後')), ('.', None)]), [])]
_一個 = re.compile('^(?P<甲>One) (?P<後>[a-z]+ .+?)(?:[,;]? (?:and |while )?(?P<乙>the other) (?P<後二>[a-z]+ .+))?\\.$|^(?P<乙三>The other) (?P<後三>[a-z]+ .+)\\.$')

def 一個另一個(句: str, 帳) -> list:
    if not (m := _一個.match(句)) or any((m[k] and (__import__('詞形').查動詞(m[k].split()[0]) or {}).get('形') not in ('三', '過') for k in ('後', '後二', '後三'))):
        return []
    群 = {o: 帳.提過[o].字 for f in 帳.事實 if f[0] == '量' and str(f[5]) == '2' or (f[0] == '相隔' and f[4] == '互相') for o in 帳.可能是(f[4 if f[0] == '量' else 3]) if o in 帳.提過}
    if len(群) != 1:
        return []
    名 = _單(next(iter(群.values())).split()[-1])
    寫 = lambda 第, 位, 後, 後位: (段([(f'The {第} {名}', 位), (' ', None), (後, 後位), ('.', None)]), [('值', '1', 位)] if 第 == 'first' else [])
    if m['甲']:
        return [寫('first', 0, m['後'], m.start('後')), *([寫('second', m.start('乙'), m['後二'], m.start('後二'))] if m['乙'] else [])]
    return [寫('second', 0, m['後三'], m.start('後三'))]
_那個人 = re.compile('\\b(?P<冠>[Tt]he) (?P<誰>boy|girl|man|woman)\\b(?! (?:in|with|who|on|from|at)\\b)')

def 那個人(句: str, 帳) -> list:
    from 補空格 import _性別
    中 = list(_那個人.finditer(句))
    人 = [x for x in 帳.提過.values() if x.類 == '人']
    if not 中 or not 人 or any((not x.字[:1].isupper() or x.多 for x in 人)) or re.search('\\b[Aa]n? (?:boy|girl|man|woman)\\b', 句):
        return []
    要 = {'boy': 'm', 'man': 'm', 'girl': 'f', 'woman': 'f'}
    性 = {x.字: _性別(x.字) for x in 人}
    是 = {}
    for 別 in {要[m['誰']] for m in 中}:
        準 = [n for n, s in 性.items() if s == 別]
        候 = 準 + [n for n, s in 性.items() if s is None]
        if len(候) != 1 and (not (len(人) == 2 and len(準) == 1 and (len({要[m['誰']] for m in 中}) == 2))):
            return []
        是[別] = 準[0] if 準 else 候[0]
    if len(set(是.values())) != len(是):
        return []
    塊, 到 = ([], 0)
    for m in 中:
        塊 += [(句[到:m.start()], 到), (是[要[m['誰']]], m.start())]
        到 = m.end()
    return [(段([x for x in [*塊, (句[到:], 到)] if x[0]]), [])]

def 那些人(句: str, 帳) -> list:
    import 數詞
    import 文法部件
    from 補空格 import _性別
    from 讀者寫行 import 字表
    人 = [x for x in 帳.提過.values() if x.類 == '人']
    if len(人) < 2 or any((not x.字[:1].isupper() or x.多 for x in 人)):
        return []
    for m in re.finditer(f"\\b(?P<冠>[Tt]he|[Bb]oth(?: the)?) (?:(?P<幾>\\d+|{數詞.串(數詞.一到(10))}) )?(?P<誰>[a-z]+)\\b(?!'| (?:in|with|who|on|from|at)\\b)", 句):
        幾 = m['幾'] and (int(m['幾']) if m['幾'].isdigit() else 數詞.個[m['幾']]) or (2 if 'oth' in m['冠'] else 0)
        要 = next((性 for 性, 們 in 字表()['稱呼性別'].items() if _單(m['誰']) in 們), None)
        if m['誰'] == _單(m['誰']) or 幾 not in (0, len(人)) or (not (要 or (幾 and 文法部件.型別(m['誰']) in ('人', '一群人')))) or (要 and any((_性別(x.字) not in (要, None) for x in 人))):
            continue
        主, 受 = 字表()['那一群人的代名詞']
        前 = 句[:m.start()].rstrip().rpartition(' ')[2].lower()
        新 = 主.capitalize() if not 前 else 受 if 前 in ('of', 'for', 'by', 'between', 'to', 'from', 'with') else 主
        return [(段([x for x in [(句[:m.start()], 0), (新, m.start()), (句[m.end():], m.end())] if x[0]]), [('值', str(幾), m.start('幾'))] if m['幾'] else [])]
    return []
_總 = re.compile("^(?P<前>.*?)(?P<數>(?:[Hh]alf|\\S+(?: (?:third|quarter|fourth|fifth|sixth|eighth|tenth|percent)s?)?)) of (?P<的>the|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts|[A-Z][a-z]+'s) (?P<總>\\d+|[a-z]+(?:-[a-z]+)?) (?P<物>[a-z]+(?: [a-z]+)??)(?P<後>(?: (?:are|were|is|was|to|on|in|at|for|yesterday|today|away|into|from)\\b.*)?)\\.$")
_總後做 = re.compile('^(?P<前>)(?P<數>(?:Half|\\S+(?: (?:third|quarter|fourth|fifth|sixth|eighth|tenth|percent)s?)?)) of (?P<的>the) (?P<總>\\d+|[a-z]+(?:-[a-z]+)?) (?P<物>[a-z][a-z ]*?)(?P<後>)\\.$')
_代主 = {'his': ('he', 'm'), 'her': ('she', 'f'), 'its': ('it', None), 'their': ('they', None)}

def _哪個東西(句: str, m):
    import 接基本行
    import 螺旋語 as 語
    行們 = 接基本行.基本行(句)
    東 = next((w for d in 語.取欄(行們, '數') if d['位'] == str(m.start('總')) for w in 語.取欄(行們, '詞') if w['號'] == d['跟']), None)
    起, 底 = (m.start('物'), int(東['位']) + len(東['原字']) if 東 else -1)
    if not 起 < 底 <= m.end('物'):
        return m['物'] if m.re is _總 else None
    if 底 == m.end('物'):
        return m['物']
    做 = not m['前'] and any((d['位'] == str(底 + 1) for d in 語.取欄(行們, '動')))
    return 句[起:底] if 做 else None

def _東西當主詞(句: str, 到: int) -> tuple:
    import 接基本行
    import 螺旋語 as 語
    行們 = 接基本行.基本行(句)
    冠 = re.match('(?:An?|The) ', 句)
    主們 = {r['誰'] for r in 語.取欄(行們, '角') if r['角色'] == '主'}
    中 = [d for d in 語.取欄(行們, '詞') if d['號'] in 主們 and int(d['位']) < 到]
    if not 冠 or len(中) != 1 or 中[0]['型別'] in ('人', '一群人') or (中[0]['單複'] == '多'):
        return ()
    迄 = int(中[0]['位']) + len(中[0]['原字'])
    return (句[冠.end():迄], 冠.end(), 迄) if re.fullmatch('[a-z]+(?: [a-z]+)?', 句[冠.end():迄]) else ()

def 總數(句: str, 帳) -> list:
    from 讀者寫行 import 數們
    from 補空格 import _性別
    m = _總.match(句) or _總後做.match(句)
    if not m or 句.startswith(('How ', 'What ')):
        return []
    數 = {d.位: d for d in 數們(句)}
    總, 部 = (數.get(m.start('總')), 數.get(m.start('數')))
    前 = m['前'].strip()
    if not 總 or not 部 or (not str(總.值).isdigit()) or (部.值 is None and 部.字.lower() not in 查.用處的字('沒說幾個')) or re.search("\\b(?:than|least|most|about|almost|nearly|each|every|any|some|none|not|never|will|would|might|hoped?|wants?|wanted|plans?|planned|failed|going)\\b|n't", 前.lower()) or (len(數) != 2 + (前.lower() in ('all but', 'all except'))):
        return []
    if (物 := _哪個東西(句, m)) is None:
        return []
    的 = m['的'].lower()
    誰 = re.match('((?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+)\\b', 前)
    名們 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 前) if w not in ('All', 'Only', 'Then', 'Later', 'Yesterday', 'Today', 'On', 'In')]
    if 的 == 'the':
        主 = None
    elif m['的'].endswith("'s"):
        主 = m['的'][:-2]
    elif 的 == 'its' and (東 := _東西當主詞(句, m.start('的'))):
        名, 起, 迄 = 東
        import 詞形
        if any((f[0] == '量' and h in 帳.提過 and (帳.提過[h].字.split()[-1] == 名.split()[-1]) and (帳.提過[h].字 == 名 or ' ' not in 帳.提過[h].字 or ' ' not in 名) and (o in 帳.提過) and ((詞形.幹(帳.提過[o].字.split()[-1]) or 帳.提過[o].字.split()[-1]) == (詞形.幹(物.split()[-1].lower()) or 物.split()[-1].lower())) for f in 帳.事實 for h in 帳.可能是(f[3]) for o in 帳.可能是(f[4]))):
            return []
        return [(段([('The ', None), (句[起:迄], 起), (' had ', None), (總.字, m.start('總')), (' ', None), (物, m.start('物')), ('.', None)]), []), (段([('The ', None), (句[起:m.start('總')], 起), (句[m.start('物'):], m.start('物'))]), [])]
    elif not 誰 or 誰[1] in ('All', 'Only', 'Then', 'Later', 'Yesterday', 'Today', 'On', 'In'):
        return []
    else:
        代, 要 = _代主[的]
        主 = 誰[1]
        if 主.lower() in ('he', 'she', 'it', 'they'):
            主 = 主.lower()
            if 主 != 代:
                return []
        elif 要 is None or _性別(主) not in (要, None) or any((_性別(w) in (要, None) for w in 名們[1:])):
            return []
    import 詞形
    尾 = lambda w: 詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()
    是他 = lambda h: 主 is None or (h in 帳.提過 and (帳.提過[h].字 == 主 or (主.islower() and _代得上(主, 帳.提過[h]))))
    講過 = {str(f[5]) for f in 帳.事實 if f[0] == '量' and any((是他(h) for h in 帳.可能是(f[3]))) for o in 帳.可能是(f[4]) if o in 帳.提過 and 尾(帳.提過[o].字) == 尾(物)}
    if 講過 - {str(總.值)}:
        return []
    無總 = 段([(句[:m.start('總')], 0), (句[m.start('物'):], m.start('物'))])
    if 講過:
        return [(無總, [('值', str(總.值), m.start('總'))])]
    總段 = [(主[0].upper() + 主[1:], m.start('的') if m['的'].endswith("'s") else 0), (' had ', None)] if 主 else [('There are ', None)]
    return [(段([*總段, (總.字, m.start('總')), (' ', None), (物, m.start('物')), ('.', None)]), []), (無總, [])]

def _代得上(代: str, x) -> bool:
    from 補空格 import _性別
    from 讀者寫行 import 字表
    要 = 字表()['代名詞'].get(代.lower(), {})
    return not 要.get('性別') or _性別(x.字) == 要['性別']

def _手上(帳, 人: str) -> list:
    from 看表 import _換, _文們, _源們
    源 = _源們(帳.行們)
    事 = [_換(f, 帳.填) for f in 帳.事實]
    原 = {(f[3], f[4]): next((w for 格, _, w in _文們(源[f[1]]) if 格 == '物'), 帳.提過[f[4]].字) for f in 事 if f[0] == '量' and f[4] in 帳.提過}
    出 = []
    for (p, 物), 字 in 原.items():
        if p != 人:
            continue
        份 = [f for f in 事 if f[0] == '份' and f[3:5] == [p, 物]]
        if not 份:
            出.append((字, None))
        for f in 份:
            if ['性質', '非'] in f or f[5] in ('都', '都不') or ' ' in f[5]:
                return []
            出.append((f'{f[5]} {字}', f[1]))
    if any((f[0] in ('移轉', '取分') and 人 in f[3:5] and (f[5] not in {o for _, o in 原}) and (not any((帳.提過[f[5]].字.endswith(帳.提過[o].字) for _, o in 原 if f[5] in 帳.提過))) for f in 事)):
        return []
    return 出
_其中 = re.compile('^(?P<前>.+? (?P<物>[a-z]+)), (?:and )?(?P<數>\\S+(?: percent)?) of (?:which|whom|them) (?P<後>[a-z]+ .+)$|^(?P<前二>.+? [a-z]+), of (?:which|whom) (?P<後二>.+)$')
_共 = re.compile('^(?:Of|Out of|Among) (?:the |these |those )?(?P<總>\\S+ (?P<物>[a-z]+)), (?P<後>.+ (?:are|were|have|had|can) .+|\\d+ (?:%|percent )?(?:(?P=物) )?(?P<動>[a-z]+)(?: .+)?)$')
_這些 = re.compile('^(?:Of|Out of|Among) (?P<群>(?:these|those|the) [a-z]+|them), (?P<數>\\S+(?: percent)?) (?P<後>[a-z]+ .+)$')

def _共幾個做(句: str):
    import 補省略
    m = re.match('^(?:Of|Out of|Among) (?:the |these |those )?(?P<總>\\d+ (?P<物>[a-z]+)), (?P<後>\\d+ (?:(?P=物) )?(?P<動>[a-z]+) .+)$', 句)
    動 = 補省略.動詞形(m['動']) if m else None
    return m if 動 and 動[1] in ('原', '過') and (not re.search('\\d', m['後'][m['後'].index(' '):])) else None

def _是過去(字: str, 後: str) -> bool:
    低 = 字.lower()
    return not 低.endswith(('s', 'ing')) and ((詞形.動詞原形(低) or 低) != 低 or bool(re.match('\\S+ \\S+ (?:the|a|an|it|their|his|her)\\b', 後)))

def 其中(句: str) -> list:
    if (m := _這些.match(句)):
        數 = m['數'][0].upper() + m['數'][1:]
        return [(段([(數, m.start('數')), (' of ', None), (m['群'], m.start('群')), (' ', None), (m['後'], m.start('後'))]), [])] if re.match('(?:are|were|can|do|have|like|play|speak|wear)\\b', m['後']) else []
    if (m := _共.match(句)):
        if not re.match('\\d', m['總']) or (m['動'] and (not (_是過去(m['動'], m['後'].replace(f" {m['物']} ", ' ', 1)) or _共幾個做(句)))):
            return []
        return [(段([('There are ', None), (m['總'], m.start('總')), ('.', None)]), []), (_大(m['後'], m.start('後')), [])]
    if not (m := _其中.match(句)):
        return []
    if m['前二']:
        return [(段([(m['前二'], 0), ('.', None)]), []), (_大(m['後二'], m.start('後二')), [])]
    return [(段([(m['前'], 0), ('.', None)]), []), (段([(m['數'], m.start('數')), (' of them ', None), (m['後'], m.start('後'))]), [])]

def _值(字: str) -> int:
    import 數詞
    return int(字) if 字.isdigit() else int(數詞.整數詞()[字.lower()])

@lru_cache(1)
def _各幾個式():
    import 數詞
    數 = f"(?:\\d+|{'|'.join(sorted(數詞.整數詞(), key=len, reverse=True))})"
    項 = f'{數} [a-z]+(?: (?!and\\b)[a-z]+)?'
    return (re.compile(f'^(?P<前>.*?\\b(?P<總>{數}) (?P<群>(?:[a-z-]+ ){{0,2}}[a-z]+)(?P<哪> in [a-z ]+?)?)(?:,|:| ?[(–—]| -) ?(?P<含>including |with )?(?P<列>{項}(?:, {項})*,?(?: and|,) {項})\\)?\\.$', re.I), re.compile(f'({數}) ([a-z]+(?: (?!and\\b)[a-z]+)?)', re.I), re.compile(f'^(?:Of (?:these|them|those)|Among (?:these|them|those)), (?={數} (?:are|were|is|was|have|had)\\b)', re.I), re.compile(f'^(?P<甲>(?P<a>{數}) (?:are|were) (?P<樣>[a-z]+)) and the other (?P<b>{數}) (?:are|were) not(?: (?P=樣))?\\.$', re.I))

def 一群裡各幾個(題: str) -> str:
    import 題文正規
    from 基本 import 換寫
    from 常識 import 集合
    from 概念.算機率 import _不會重疊
    from 詞網帳 import wn
    import 文法部件
    句們 = 題文正規.切句(題)
    if len(句們) < 2:
        return 題
    全句, 一項, 這些, 其他 = _各幾個式()
    出, 總 = ([], None)
    for s in 句們:
        if (m := 這些.match(s)):
            s = s[m.end():]
            s = s[0].upper() + s[1:]
        if 總 and (m := 其他.match(s)) and (_值(m['a']) + _值(m['b']) == 總):
            s = m['甲'] + '.'
        if (m := re.search('\\b(\\d+) (?:[a-z-]+ ){0,2}[a-z]+s\\b', s)):
            總 = int(m[1])
        m = 全句.match(s)
        if not m or re.search(f'\\b(?:{_每字}|{_比字}|of)\\b', s):
            出.append(s)
            continue
        *修, 頭 = m['群'].lower().split()
        項們, 又說 = ([], bool(修))
        for 幾, 樣 in 一項.findall(m['列']):
            字 = 樣.lower().split()
            又說 = 又說 and 字[-1] in ('ones', 頭)
            if len(字) > 1 and 字[-1] in ('ones', 頭):
                字 = 字[:-1]
            項們.append((幾, ' '.join(字)))
        樣們, 和 = ([w for _, w in 項們], sum((_值(n) for n, _ in 項們)))
        都形容 = all((' ' not in w and wn.synsets(w, 'a') and (not 換寫._是多數(w)) for w in 樣們))
        都是那種 = 和 == _值(m['總']) and (not m['含']) and all((換寫._是多數(w) and (集合.屬於(w, 頭)['值'] == 1 or ('人' in 文法部件.型別(頭) and 集合.屬於(w, 'person')['值'] == 1)) for w in 樣們))
        if 又說 or 和 > _值(m['總']) or (not (都形容 or 都是那種)) or (都形容 and any((_不會重疊([x, w]) for x in 修 for w in 樣們))):
            出.append(s)
            continue
        過 = re.search('\\b(?:had|were|was|held|contained)\\b', m['前']) is not None
        們 = [f"{n} {(('was' if 過 else 'is') if _值(n) == 1 else 'were' if 過 else 'are')} {w}" for n, w in 項們]
        們[0] = 們[0][0].upper() + 們[0][1:]
        出 += [m['前'] + '.', ', '.join(們[:-1]) + ' and ' + 們[-1] + '.']
    return ' '.join(出) if 出 != 句們 else 題

def _其餘的() -> str:
    from 詞網帳 import wn
    return min((w for w in 查.用處的字('其餘') if w.isascii() and wn.synsets(w, 'n')), key=len)

def 幾種一起數的(題: str) -> str:
    if ' and ' not in 題 or 'how many ' not in 題.lower():
        return 題
    import 基本
    import 題文正規
    import 螺旋語 as 語
    from 常識 import 集合
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not re.search('\\d+ [a-z]+(?:, [a-z]+)*,? and [a-z]+', ' '.join(句們[:-1])):
        return 題
    行們 = [list(基本.讀(s)) for s in 句們]
    名 = [{d['號']: d['原形'].lower() for d in 語.取欄(y, '詞')} for y in 行們]
    合 = [(i, [n for n in 語.取欄(y, '數') if n['怎麼跟'] == '合起來']) for i, y in enumerate(行們[:-1])]
    合 = [(i, ns) for i, ns in 合 if ns]
    if len(合) != 1 or len({n['位'] for n in 合[0][1]}) != 1 or (語.取欄(行們[合[0][0]], '修') and any((d['號'] in {n['跟'] for n in 合[0][1]} for d in 語.取欄(行們[合[0][0]], '修')))):
        return 題
    i, ns = 合[0]
    全, 種 = (ns[0]['值'], [名[i].get(n['跟'], '') for n in ns])
    問的 = {名[-1].get(d['什麼'], '') for d in 語.取欄(行們[-1], '問')}
    原 = {n['跟']: next((d for d in 語.取欄(行們[i], '詞') if d['號'] == n['跟'])) for n in ns}
    起, 迄 = (min((int(d['位']) for d in 原.values())), max((int(d['位']) + len(d['原字']) for d in 原.values())))
    if len(問的) != 1 or not all(種) or (not 全.isdigit()) or (int(ns[0]['位']) > 起) or i:
        return 題
    問 = 問的.pop()
    都是 = lambda 稱: all((集合.屬於(w, 稱)['值'] == 1 for w in 種))
    說了, 別的 = ({}, False)
    靜 = []
    本人 = {名[i].get(a['誰']) for a in 語.取欄(行們[i], '角') if a['角色'] == '主'}
    for k in range(1, len(句們) - 1):
        數們 = [n for n in 語.取欄(行們[k], '數') if n['原字'].lower() not in ('a', 'an', 'the')]
        類們 = {d['類'] for d in 語.取欄(行們[k], '類')}
        動們 = 語.取欄(行們[k], '動')
        if not 數們 or any((n['怎麼跟'] == '倍' for n in 數們)):
            return 題
        角們 = 語.取欄(行們[k], '角')
        主人 = {名[k].get(a['誰'], '') for a in 角們 if a['角色'] == '主' and a['誰'] != '空' and (not a['誰'].startswith(('代', '字')))}
        if any((a['角色'] in ('時', '處') for a in 角們)) or (類們 <= {'有', '是'} and 主人 - 本人) or 語.取欄(行們[k], '修'):
            return 題
        if 類們 <= {'有', '是'} and 動們 and all((d['情形'] == '發生' for d in 動們)):
            是樣 = {a['號']: 名[k].get(a['誰']) for a in 語.取欄(行們[k], '角') if a['角色'] == '樣'}
            主 = {a['誰']: a['號'] for a in 語.取欄(行們[k], '角') if a['角色'] == '主'}
            for n in 數們:
                w = 名[k].get(n['跟']) or 是樣.get(主.get(n['跟'], ''), '')
                if w not in 種 or w in 說了 or (not n['值'].isdigit()):
                    return 題
                說了[w] = n['值']
            靜.append(k)
        else:
            別的 = True
    if 問 in 種 and (not 別的) and (len(說了) == len(種) - 1) and (問 not in 說了) and (sum(map(int, 說了.values())) <= int(全)):
        稱 = next((x for x in ('animal', 'fruit', 'person') if 都是(x)), '')
        寫 = {名[i][h]: d['原字'].lower() for h, d in 原.items()}
        稱們 = {'animal': 'animals', 'fruit': 'fruits', 'person': 'people'}.get(稱, 'things')
        分 = [f'{v} are {寫[w]}' for w, v in 說了.items()]
        return f"{句們[i][:起]}{稱們}. {(', '.join(分[:-1]) + ' and ' + 分[-1] if 分[1:] else 分[0])}. The {_其餘的()} are {寫[問]}. How many are {寫[問]}?"
    if 問 not in 種 and (not 靜) and 別的 and 都是(問):
        問字 = next((d['原字'] for d in 語.取欄(行們[-1], '詞') if d['原形'].lower() == 問))
        return ' '.join([句們[i][:起] + 問字 + 句們[i][迄:], *句們[1:]])
    return 題

@lru_cache(1)
def _做到不能式():
    import 數詞
    數 = f"(?:\\d+|{'|'.join(sorted(數詞.整數詞(), key=len, reverse=True))})"
    return re.compile(f"^(?P<誰>[A-Z][A-Za-z.' ]*?) (?:(?P<一直>keeps?|kept) )?(?P<動>[a-z]+) (?P<物>[a-z]+(?: [a-z]+)?)(?: (?:with|using|from) (?P<幾>{數}) (?P<料>[a-z]+)(?:(?: in)? (?P<每>{_每字})(?: one)?)?)?(?: until (?P<他>{字式('做事的代名詞')}) [^.]+)?\\.$", re.I)

def _做到不能(句: str) -> bool:
    import 基本
    import 螺旋語 as 語
    行 = list(基本.讀(句))
    動 = {d['號']: d for d in 語.取欄(行, '動')}
    到 = [動[c['號']] for c in 語.取欄(行, '連') if c['怎麼連'] == '直到' and c['號'] in 動]
    return any((d['情形'] in ('不能', '沒做') or d['原形'].split()[0] == 'run' for d in 到)) or (bool(到) and any((n['值'] in ('0', 'no', 'none') for n in 語.取欄(行, '數'))))

def 做到不能再做(題: str) -> str:
    零頭 = re.search('\\bleft ?over\\?$', 題) is not None
    if ' until ' not in 題 and (not 零頭):
        return 題
    import 題文正規
    from 基本.查 import 動作類
    句們, 出 = (題文正規.切句(題), [])
    for s in 句們:
        m = _做到不能式().match(s)
        原 = m and next((v for w in (m['動'].lower(), re.sub('ing$', '', m['動'].lower()), re.sub('ing$', 'e', m['動'].lower())) if 動作類((v := (詞形.動詞原形(w) or w))) == '做出'), '')
        單 = 原 and 詞形.幹(m['物'].split()[-1])
        if not 單 or 單 == m['物'].split()[-1] or (not (_做到不能(s) if m['他'] else 零頭 and m['幾'])):
            出.append(s)
            continue
        名 = ' '.join([*m['物'].split()[:-1], 單])
        if m['幾']:
            出.append(f"{(m['每'] or 'one').capitalize()} {名} needs {m['幾']} {m['料']}.")
        if m['他']:
            動 = m['動'] if not m['動'].endswith('ing') else _一個人(原) if m['一直'][-1:] == 's' else 原
            出.append(f"{m['誰']} {動} as many {m['物']} as {m['他']} can.")
    return ' '.join(出) if 出 != 句們 else 題

@lru_cache(1)
def _幾盤式():
    import 數詞
    數 = f"(?:\\d+|{'|'.join(sorted((w for w in 數詞.整數詞() if w != 'one'), key=len, reverse=True))})"
    return (re.compile(f'\\b(?P<動>[a-z]+) (?P<幾>{數}) (?P<盤>[a-z]+) (?:of|with|containing) (?P<個>{數}) (?P<物>[a-z]+)(?:(?: in)? (?:{_每字}))?(?=\\.)', re.I), re.compile(f'\\b(?P<幾>{數}) of them\\b', re.I))

def 幾盤裡的(題: str) -> str:
    if ' them' not in 題 or '$' in 題:
        return 題
    import 文法部件
    import 詞形
    from 基本.查 import 動作是, 動作類
    if any((re.fullmatch(_每字, w) or '錢' in 文法部件.型別(w) or (詞形.動詞原形(w) or w) in 動作是('付錢') for w in re.findall('[a-z]+', 題.partition('.')[2]))):
        return 題
    盤式, 其中幾個 = _幾盤式()
    們 = [*盤式.finditer(題)]
    if len(們) != 1:
        return 題
    m = 們[0]
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    後 = 題[m.end():]
    提過 = [幹(w) for w in re.findall('[A-Za-z]+', 題[:m.start()] + 後)]
    幾, 個 = (_值(m['幾']), _值(m['個']))
    問 = [幹(w) for w in re.findall('[A-Za-z]+', 後[max(後.rfind('.'), 0):])]
    原 = 詞形.動詞原形(m['動'].lower()) or m['動'].lower()
    if 幹(m['盤']) in 提過 or 幹(m['物']) == m['物'].lower() or (幹(m['物']) not in 問 and 動作類(原) != '做出') or any((_值(x['幾']) <= 幾 for x in 其中幾個.finditer(後))):
        return 題
    return f"{題[:m.start()]}{m['動']} {幾 * 個} {m['物']}{後}"

def _大(字: str, 位: int):
    return 段([(字[0].upper() + 字[1:], 位)])

def 拆(句: str) -> list:
    段們 = 各人(句) or 其中(句)
    if not 段們:
        return 補(句)
    出 = []
    for s, 連 in 段們:
        小 = 補(str(s))
        出 += [(s, 連)] if len(小) == 1 else [(t, [*連, *c]) for t, c in 小]
    return 出
_那麼多 = re.compile('\\b(?:(?P<倍>[Tt]wice|[Hh]alf|(?:a|one) (?:third|quarter|fourth|fifth)|(?:two|three) (?:thirds|quarters|fourths|fifths)|(?P<幾>\\d+|[a-z]+) times) (?:that|this) (?:many|much|number|amount)(?: of (?:time|money)| of(?= (?!the\\b|them\\b|his\\b|her\\b|their\\b|these\\b|those\\b)[a-z]+s\\b))?|(?P<同>the same (?:number|amount) of(?= [a-z]+\\.$)))\\b')

def _有位的(行們, 種: str) -> list:
    import 螺旋語 as 語
    return [d for d in 語.取欄(行們, 種) if d['位'].isdigit()]

def _兩個每各一句(句: str, m) -> str:
    from 基本 import 讀
    if not re.search('\\band $', 句[:m.start()]):
        return ''
    行們 = 讀(句)
    每們, 時們, 動們 = ([int(d['位']) for d in _有位的(行們, '用處') if d['哪種'] == '每一個'], [int(d['位']) for d in _有位的(行們, '詞') if d['型別'] == '時間'], _有位的(行們, '動'))
    if len(每們) != 2 or len(時們) != 2 or (not 每們[0] < 時們[0] < m.start() < 每們[1] < 時們[1]) or (len(動們) != 1) or 句.rstrip('.')[時們[1]:].count(' ') or (每們[0] < int(動們[0]['位'])):
        return ''
    return 句[:int(動們[0]['位']) + len(動們[0]['原字'])]
_分數倍 = {'a third': '1/3', 'one third': '1/3', 'a quarter': '1/4', 'one quarter': '1/4', 'a fourth': '1/4', 'one fourth': '1/4', 'a fifth': '1/5', 'one fifth': '1/5', 'two thirds': '2/3', 'three quarters': '3/4', 'three fourths': '3/4'}

def _換成那麼多(句: str) -> str:
    import 數詞
    from 基本.查 import 字式
    倍式 = '|'.join([*數詞.倍數詞, *_分數倍])
    m = re.search(f"\\b(?P<前>\\d+ [a-z]+ .*\\band )(?P<倍>{倍式}|[a-z]+ times|\\d+ times) as (?P<多>many|much|far|long)(?=\\.$| (?:{字式('每一個')}|on|in|at|during|for) )", 句)
    if m and (not re.search('\\bas\\b', 句[m.end():])):
        多字 = 'much' if m['多'] in ('far', 'long') else m['多']
        return f"{句[:m.end('倍')]} that {多字}{句[m.end():]}"
    if not re.search('\\b(?:than)\\b', 句) and (m2 := re.search(f'\\b(?P<倍>{倍式}|[a-z]+ times|\\d+ times) as (?P<多>many|much)\\.$', 句)) and (not re.search('\\bas\\b', 句[:m2.start()])):
        return f"{句[:m2.end('倍')]} that {m2['多']}."
    return 句

@lru_cache(500)
def _放一起(動: str) -> bool:
    import 詞形
    from 詞網帳 import wn
    合 = {'add.v.01', 'put.v.01', 'mix.v.02', 'mix.v.03', 'blend.v.03', 'unite.v.01', 'unite.v.03', 'join.v.02', 'store.v.01'}
    return any((x.name() in 合 for s in wn.synsets(詞形.動詞原形(動), 'v')[:2] for p in s.hypernym_paths() for x in p))

def 併進去(句: str, 帳) -> list:
    import 詞形
    from 看表 import _帳格
    m = _併進去.match(句)
    if not m or not _放一起(m['動']):
        return []
    if (m['的'] == 'my') != (m['主'] == 'I') or (m['的'] == 'their') != (m['主'] == 'They'):
        return []
    人 = [h for h, x in 帳.提過.items() if x.類 in ('人', '一群人') and _代得上({'his': 'he', 'her': 'she', 'its': 'it', 'their': 'they', 'my': 'i'}[m['的']], x) and (x.字 == m['主'] or (m['主'] in ('He', 'She', 'They', 'I') and _代得上(m['主'].lower(), x)))]
    if len(人) != 1:
        return []
    幹 = lambda w: 詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()
    堆 = [(f, o) for f in 帳.事實 if f[0] in ('移轉', '量') and str(f[-1]).isdigit() and ((int(f[-1]) == 1) == (m['代'] == 'it')) for 主, 物 in _帳格(f)[-1:] if 帳.可能是(主) == 人 for o in 帳.可能是(物) if o in 帳.提過]
    堆 = [(f, o) for f, o in 堆 if not m['物'] or 幹(帳.提過[o].字) == 幹(m['物'])]
    if len(堆) != 1 or any((f[0] == '移轉' and 人[0] in 帳.可能是(f[3]) for f in 帳.事實)):
        return []
    f, o = 堆[0]
    物 = m['物'] or 帳.提過[o].字
    if f[0] == '量' and 物.split() == 帳.提過[o].字.split():
        return []
    return [(段([(m['主'], 0), (' had ', None), (m['數'], m.start('數')), (' ', None), (物, m.start('物') if m['物'] else None), (' at first.' if f[0] == '移轉' else '.', None)]), [('列出來的', f"{m['動']} {m['代']} {m['介']}", m.start('動')), *([('同一件', f"{f[1]} {m['動']}", m.start('動'))] if f[0] == '移轉' else [])])]

def 那麼多(句: str, 帳) -> list:
    import 數詞
    from fractions import Fraction
    from 基本.查 import 用處的字
    from 看表 import 動到的格 as _帳格
    from 讀者寫行 import 數們
    if re.match('(?:They|Both|Both of them|The two [a-z]+) (?:[a-z]+ )?ha(?:ve|d) the same (?:number|amount) of [a-z ]+\\.$', 句):
        return []
    if __import__('概念.行成事實_一樣久', fromlist=['找']).找(句):
        return []
    句 = _換成那麼多(句)
    m = _那麼多.search(句)
    if not m or (m['幾'] and (not m['幾'].isdigit()) and (m['幾'] not in 數詞.個)) or 句.rstrip().endswith('?') or _那麼多.search(句[m.end():]) or {*句[:m.start()].split()[-1:], *句[m.end():].split()[:1]} & {*用處的字('比多少'), *用處的字('在跟別的比'), 'plus', 'minus'} or re.match(' and \\d', 句[m.end():]):
        return []
    倍 = 1 if m['同'] else Fraction(_分數倍[m['倍'].lower()]) if not m['幾'] and m['倍'].lower() in _分數倍 else Fraction(數詞.倍數詞[m['倍'].lower()]) if not m['幾'] else int(m['幾']) if m['幾'].isdigit() else 數詞.個.get(m['幾'].lower(), 0)
    前, 物 = ([d for d in 數們(句[:m.start()]) if d.值 not in (None, 'x')], '')
    if m['同'] and 句.split()[0].lower() in 用處的字('每一個'):
        return []
    if not 前:
        事 = [f for f in 帳.事實 if f[0] not in ('源', '早於')]
        同句 = [f for f in 事 if f[1].split('.')[0] == 事[-1][1].split('.')[0]] if 事 else []
        if len(同句) != 1 or len((數 := [x for x in 同句[0][3:] if str(x).isdigit()])) != 1:
            return []
        東西 = [帳.提過[x].字 for x in 同句[0][3:] if isinstance(x, str) and x in 帳.提過 and (帳.提過[x].類 != '人') and any((o == x for _, o in _帳格(同句[0])))]
        if len(東西) != 1:
            return []
        值, 物 = (int(數[0]), ' ' + 東西[0])
    elif m['同'] and (not 句[:前[0].位].strip()):
        return []
    elif len(前) == 2 and str(前[0].值).isdigit() and (前[1].字.lower() == 'one') and re.search('\\b(?:on|in|during) one [a-z]+\\b', 句[max(0, 前[1].位 - 10):前[1].位 + 20]):
        值 = int(前[0].值)
        物 = ' ' + w[1] if (w := re.match(' ([a-z]+s)\\b', 句[前[0].位 + len(前[0].字):])) else ''
    elif len(前) == 1 and str(前[0].值).isdigit():
        值 = int(前[0].值)
        物 = ' ' + w[1] if (w := re.match(' ([a-z]+s)\\b', 句[前[0].位 + len(前[0].字):])) else ''
    else:
        return []
    if (積 := (值 * 倍)) != int(積):
        return []
    if re.match(' [a-z]*(?<!to)(?<!on)(?<!in)(?<!at)s\\b(?! )?', 句[m.end():]) and (not re.match(' (?:this|towards)\\b', 句[m.end():])):
        物 = ''
    if (頭 := _兩個每各一句(句, m)):
        return [(段([(句[:m.start()].rstrip()[:-3].rstrip(' ,'), 0), ('.', None)]), []), (段([(頭, 0), (' ', None), (f'{int(積)}', m.start()), (物, None), (句[m.end():], m.end())]), [('值', f'{int(積)}＝{值}×{倍}', m.start())])]
    新 = 段([(句[:m.start()], 0), (f'{int(積)}', m.start()), (物, None), (句[m.end():], m.end())])
    return [(新, [('值', f'{int(積)}＝{值}×{倍}', m.start())])]

def 一樣多就是平分(句: str) -> list:
    import 螺旋語 as 語
    from 基本 import 讀
    m = re.match(f"(?P<主>[A-Z][A-Za-z.]*(?: [A-Za-z]+)?) (?P<動>[a-z]+) (?P<一樣>(?:the same|an equal) number of) (?P<物>[a-z]+(?: [a-z]+)?) (?P<介>in|into|to|on|onto) (?P<每>(?:{字式('每一個')}) of (?:the |his |her |their )?)?(?P<群>(?P<幾>[\\w-]+) [a-z ]+?)(?P<尾>, as many as [a-z]+ can)?\\.$", 句)
    if not m or 查.動作類(詞形.動詞原形(m['動']) or m['動']) not in ('放', '交出去', '移動'):
        return []
    數們 = [d for d in 語.取欄(讀(句[:m.start('一樣')] + 句[m.start('物'):m.end('介')] + ' ' + m['群'] + '.'), '數') if d['值'] not in ('a', 'an', '1')]
    if len(數們) != 1 or not 數們[0]['值'].isdigit() or 數們[0]['原字'] != m['幾']:
        return []
    return [(段([(m['主'], 0), (' divided the ', None), (m['物'], m.start('物')), (' equally among ', None), (m['群'], m.start('群')), ('.', None)]), [('平分', m['一樣'], m.start('一樣'))])]

def 一共放後面(句: str) -> list:
    import 螺旋語 as 語
    from 基本 import 讀
    if (全 := re.match('([A-Z][a-z]*(?: [a-z]+)?) of (?=\\d)', 句)) and 句.endswith('.') and any((d['位'] == '0' and d['原字'] == 全[1] for d in 語.取欄(讀(句), '字') if d['號'] in {r['誰'] for r in 語.取欄(讀(句), '角') if r['角色'] == '共'})):
        return [(段([(句[全.end():], 全.end())]), [])]
    頭, 逗, 後 = 句.partition(', ')
    if not 逗 and (字 := next((d for r in 語.取欄(讀(句), '角') if r['角色'] == '共' for d in 語.取欄(讀(句), '字') if d['號'] == r['誰'] and d['位']), None)):
        尾 = int(字['位']) + len(字['原字'])
        頭, 逗, 後 = (句[:尾], ' ', 句[尾 + 1:])
    if not 逗 or 後.startswith('of ') or len(頭.split()) > 2 or (not 後.endswith('.')) or (',' in 後) or (' and ' in 後) or (not re.search('\\d', 後)):
        return []
    行 = 讀(句)
    字位 = {d['號']: int(d['位']) for d in 語.取欄(行, '字') if d['位']}
    共 = [r for r in 語.取欄(行, '角') if r['角色'] == '共']
    if len(共) != 1 or not 0 <= 字位.get(共[0]['誰'], -1) < len(頭):
        return []
    起 = len(頭) + len(逗)
    return [(段([(後[0].upper(), None) if 後[0].islower() else (後[0], 起), (後[1:-1], 起 + 1), (' ', None), (頭[0].lower() + 頭[1:], 0), ('.', None)]), [])]
_標價賣 = re.compile(f'^(?P<物>(?:(?:The|An?) )?[A-Za-z][a-z-]*(?: [a-z-]+){{0,3}}?) (?P<動>[a-z]+) (?:for|at) (?P<後>(?:only |just )?{一筆錢} an? [a-z]+)\\.$')

def 標價多少(句: str) -> list:
    m = _標價賣.match(句)
    if not m or (原 := 詞形.動詞原形(m['動'])) not in 查.動作是('賣') or m['動'] not in (原, 原 + 's') or {*m['物'].lower().split()} & 查.用處的字('做事的代名詞'):
        return []
    價 = ' cost ' if m['動'] == 原 else ' costs '
    return [(段([(m['物'], 0), (價, None), (m['後'], m.start('後')), ('.', None)]), [])]
_想買 = re.compile(f'^(?P<主>I|[A-Z][a-z]+(?: and [A-Z][a-z]+)?) (?P<想>[a-z]+(?: like)?) to (?P<買>[a-z]+) (?P<冠>an?|the) (?:(?P<價>{一筆錢}) (?P<物>[a-z]+(?: [a-z]+)?)|(?P<物二>[a-z]+(?: [a-z]+)?) (?:that|which) (?P<值>[a-z]+) (?P<價二>{一筆錢}))(?:,? (?:and|but) (?:[a-z]+ )??(?P<有>(?:already |only |now |currently )*(?:has|have|had) [^,]+))?\\.$')
_想買倒 = re.compile(f'^The (?P<物>[a-z]+(?: [a-z]+)?) (?:that |which )?(?P<主>[a-z]+|I|[A-Z][a-z]+) (?P<想>[a-z]+) to (?P<買>[a-z]+) (?P<值>[a-z]+) (?P<價>{一筆錢})\\.$')

def _是想買(m) -> bool:
    from 基本 import 查
    from 讀者寫行 import 字表
    from 拆價 import _說標價
    return m['買'] in 查.動作是('買') and (詞形.動詞原形(m['想'].split()[0]) in {*字表()['想做還沒做的動作'], 'plan'} or m['想'].endswith(' like')) and (not m['值'] or _說標價(f"that {m['值']} "))

def 想買的(句: str) -> list:
    倒 = _想買倒.match(句)
    m = 倒 or _想買.match(句)
    if not m or not _是想買(m):
        return []
    二 = '二' if not 倒 and (not m['物']) else ''
    物, 價, 位 = (m['物' + 二], 元(m['價' + 二]), m.start('物' + 二))
    標價 = 段([('The ', None), (物, 位), (' is ', None), (價, m.start('價' + 二)), ('.', None)])
    if 倒:
        主 = m['主'][0].upper() + m['主'][1:]
        return [(段([(主, m.start('主')), (' ', None), (句[m.start('想'):m.end('買')], m.start('想')), (' a ', None), (物, 位), ('.', None)]), []), (標價, [])]
    出 = [(段([(句[:m.end('冠')], 0), (' ', None), (物, 位), ('.', None)]), []), (標價, [])]
    if m['有']:
        出.append((段([(m['主'], 0), (' ', None), (m['有'], m.start('有')), ('.', None)]), [('主', m['主'], 0)]))
    return 出
_存了 = re.compile(f'^(?P<主>I|[A-Z][a-z]+) (?P<有>has|have) (?:already |so far )?(?P<存>[a-z]+) (?:up )?(?P<錢>{一筆錢})(?: so far| already)?\\.$')

def 存了的(句: str, 帳) -> list:
    m = _存了.match(句)
    if not m or 詞形.動詞原形(m['存']) != 'save' or any((帳.提過[o].類 == '錢' for f in 帳.事實 if f[0] in ('量', '移轉') for o in f[3:6] if o in 帳.提過)):
        return []
    return [(段([(m['主'], 0), (' ', None), (m['有'], m.start('有')), (' ', None), (m['錢'], m.start('錢')), ('.', None)]), [])]
_運進 = re.compile('\\b(?:shipped|trucked|hauled|delivered) in (?=(?:an? |another |some )?(?:new |more )?\\d)')

def 運進來(句: str) -> list:
    m = _運進.search(句)
    return [(段([(句[:m.start()], 0), ('brought in ', m.start()), (句[m.end():], m.end())]), [])] if m else []
_問有幾人 = re.compile("What (?:is|was) (?:the (?P<量>[a-z]+)(?: (?:of|at|in) (?P<哪>(?:the )?[a-z]+(?: [a-z]+)?))?|(?:the |its )?(?:[a-z]+'s )?(?P<量二>[a-z]+))(?P<尾> now| today| currently| at the end)?\\?")

def 問的是幾個人(題: str) -> str:
    頭, 段落 = (re.match('(?s)(.*?)([^.?!]*\\?)\\s*$', 題.strip()), None)
    if not 頭 or not (問 := _問有幾人.fullmatch(頭[2].strip())):
        return 題
    人 = _裡面的是().get(問['量'] or 問['量二'])
    for 句 in re.split('(?<=\\.) +', 頭[1].strip()):
        if (m := _幾個人的.match(句)) and _裡面的是().get(m['量'] or m['量二'] or m['量三']) == 人:
            段落 = re.sub('^(?:a|an|the|The|A|An) ', 'the ', m['誰'] or m['誰二'] or m['誰三'])
    if 段落 and 問['哪'] and (段落.split()[-1].lower() not in 問['哪'].split()):
        return 題
    if not 人 or not 段落 or (not re.search(f'\\b\\d+ (?:new |more |other |old )?{人}\\b', 頭[1].partition('.')[2])):
        return 題
    return f"{頭[1].strip()} How many {人} {('did' if ' was ' in 頭[2] else 'does')} {段落} have{問['尾'] or ' now'}?"
_弄來加上 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:more |new )?[a-z]+(?: [a-z]+)?) (?P<是>are|were) (?P<動>[a-z]+) and (?:then )?(?P<加>added(?: to [a-z ]+)?)\\.$')

def 弄來加上的(句: str) -> list:
    from 基本.查 import 動作是
    m = _弄來加上.match(句)
    if not m or not ((原 := 詞形.動詞原形(m['動'])) in 動作是('買') or 原 in 移轉字.字['從別人手上'] or 原 in 移轉字.字['送進來']['in']):
        return []
    if ' to ' in m['加']:
        return []
    return [(段([(m['前'], 0), (f" {m['是']} ", m.start('是') - 1), (m['加'], m.start('加')), ('.', None)]), [])]
_看到 = re.compile('^(?P<主>(?:An? |The )?[A-Za-z]+) (?P<動>[a-z]+) (?P<數物>\\d+ (?:[a-z]+ )?(?P<物>[a-z]+)) (?P<在>in|on|at) (?P<冠>an?|the) (?P<處>[a-z]+(?: [a-z]+)?)\\.$')

def 看到那裡有(句: str) -> list:
    from 文法部件 import 型別
    from 概念.集合帳 import _只是看
    m = _看到.match(句)
    if not m or not _只是看(詞形.動詞原形(m['動'])) or '時間' in 型別(m['處'].split()[-1]) or (not {*型別(m['物'])} & {'人', '動物', '一群人'} and 詞形.幹(m['物']) in ('', None, m['物'])):
        return []
    return [(句, []), (段([('There were ', None), (m['數物'], m.start('數物')), (' ', None), (m['在'], m.start('在')), (' the ', None), (m['處'], m.start('處')), ('.', None)]), [])]
_加到幾個 = re.compile(f"^(?P<前>(?P<主>[A-Z][a-z]+) [^,]*\\d[^,]*), (?:making|(?:giving|bringing) (?:(?P<誰>[A-Z][a-z]+)|(?P<代>[a-z]+)))(?:'s)? (?:[a-z]+ )*?(?P<剩>\\d+(?: [a-z]+(?: [a-z]+)??)?)(?: (?:in )?{字式('全部', '合起來')})?\\.$")
_剩下幾個 = re.compile('^(?P<前>(?P<主>[A-Z][a-z]+) [^,]*\\d[^,]*), leaving (?:(?:(?P<誰>[A-Z][a-z]+)|(?P<代>him|her|them|it)) with )?(?P<剩>\\d+ [a-z]+(?: [a-z]+)??)(?: behind)?\\.$')

def 做完剩幾個(句: str) -> list:
    import 子句分開
    import 文法部件
    m = _剩下幾個.match(句) or (子句分開.是加到多少(句) and _加到幾個.match(句))
    if not m:
        return []
    from 讀者寫行 import 字表
    誰 = m['主'].lower() if m['主'].lower() in 字表()['代名詞'] else m['主']
    別人 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', m['前'][len(m['主']):])]
    if m['前'][len(m['主']):].startswith((' and ', ',')):
        return []
    if m['誰']:
        誰 = m['誰']
    elif 別人 and m['代'] not in (None, 'the'):
        if m.re is not _加到幾個 or len((收 := _收到的人(m['前']))) != 1:
            return []
        return [(段([(m['前'], 0), ('.', None)]), []), (段([('Now ', None), 收[0], (' has ', None), (m['剩'], m.start('剩')), ('.', None)]), [])]
    if m.re is _剩下幾個 and (not m['誰']) and (not m['代']) and _是拿進來(m['前']):
        return [(段([(m['前'], 0), ('.', None)]), []), (段([('There are ', None), (m['剩'], m.start('剩')), (' left.', None)]), [])]
    return [(段([(m['前'], 0), ('.', None)]), []), (段([('Now ', None), (誰, None), (' has ', None), (m['剩'], m.start('剩')), ('.', None)]), [('主', m['主'], 0)] if not m['誰'] or m['誰'] == m['主'] else [])]

def _是拿進來(句: str) -> bool:
    import 接基本行
    import 移轉部件
    import 螺旋語 as 語
    行們 = 接基本行.基本行(句 + '.')
    主 = {d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '主'}
    件 = 語.取欄(移轉部件.讀(行們), '進出')
    return bool(件) and all((d['去'] in 主 for d in 件))

def _收到的人(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    行們 = 接基本行.基本行(句 + '.')
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    return [(d['原字'], int(d['位'])) for r in 語.取欄(行們, '角') if r['角色'] == '到' and (d := 詞.get(r['誰'], {})).get('型別') == '人' and d['原字'][:1].isupper()]
_一筆什麼 = re.compile('^(?P<前>.*\\b(?P<動>[a-z]+)) an?(?: (?:又一))? (?:(?P<錢>PLACE) (?P<名>[a-z]+)|(?P<名二>[a-z]+) of (?P<多少>PLACE|\\d+(?: [a-z]+)?))(?P<尾>(?: (?:at|in|on|from) [a-z ]+)?)\\.$'.replace('PLACE', 一筆錢).replace('又一', __import__('基本.查', fromlist=['字式']).字式('又一份')))

def 收到一筆(句: str) -> list:
    from 基本 import 查
    m = _一筆什麼.match(句)
    付 = bool(m) and 詞形.動詞原形(m['動']) in 查.動作是('付錢')
    if not m or (not 付 and 詞形.動詞原形(m['動']) not in ('get', 'receive', 'earn') and (詞形.動詞原形(m['動']) not in 查.動作是('收到'))):
        return []
    from 移轉字 import 字
    名 = m['名'] or m['名二']
    if 名 not in 字['付的一筆' if 付 else '一筆']:
        return []
    多, 位 = (元(m['錢']), m.start('錢')) if m['錢'] else (m['多少'], m.start('多少'))
    return [(段([(m['前'], 0), (' ', None), (多, 位), (m['尾'], m.start('尾')), ('.', None)]), [])]
_也一樣 = re.compile('^(?P<前>(?P<主>[A-Z][a-z]+) (?P<後>[a-z]+ [^,]*\\d[^,]*?)),? and (?:(?P<誰>[A-Z][a-z]+) did the same|so did (?P<誰二>[A-Z][a-z]+)|(?P<誰三>[A-Z][a-z]+) did(?: so)? too)\\.$')
_不為什麼 = re.compile('^(?P<前>[^,]*\\d[^,]*?),? (?:because|since) (?!of )(?:[A-Za-z]+) (?P<動>[a-z]+)[^\\d,]*\\.$')
_沒人 = re.compile('^(?P<前>.*\\d.*?),? (?:and|but) (?:nobody|no one|no one else|none) [^\\d,]*\\.$')
_剩下以後 = re.compile('^(?P<主>[A-Z][a-z]+) (?:was|were) (?P<留>[a-z]+) with (?P<剩>\\d+ [a-z]+) after (?P<動>[a-z]+ing) (?P<後>[^,]+)\\.$')

def 也一樣(句: str) -> list:
    m = _也一樣.match(句)
    if not m:
        return []
    誰 = next((x for x in ('誰', '誰二', '誰三') if m[x]))
    from 讀者寫行 import 數們
    做 = 段([(m[誰], m.start(誰)), (' ', None), (m['後'], m.start('後')), ('.', None)])
    return [(段([(m['前'], 0), ('.', None)]), []), (做, [('值', str(d.值), m.start('後') + d.位) for d in 數們(m['後'])[:1]])]

def 拿掉原因(句: str) -> list:
    m = _不為什麼.match(句)
    m = m if m and 詞形.查動詞(m['動']) else _沒人.match(句)
    return [(段([(m['前'], 0), ('.', None)]), [])] if m else []

def 做完還有(句: str) -> list:
    import 切先後
    from 讀者寫行 import 字表
    m = _剩下以後.match(句)
    if not m or 詞形.動詞原形(m['留']) != 'leave' or (not (原 := 詞形.動詞原形(m['動']))):
        return []
    誰 = m['主'].lower() if m['主'].lower() in 字表()['代名詞'] else m['主']
    return [(段([(m['主'], 0), (' ', None), (切先後._過去(原), m.start('動')), (' ', None), (m['後'], m.start('後')), ('.', None)]), []), (段([('Now ', None), (誰, None), (' has ', None), (m['剩'], m.start('剩')), ('.', None)]), [('主', m['主'], 0)])]
_股 = re.compile('^(?P<冠>An?|The) (?P<股>stock|share)(?= (?:starts|started|opens|opened|was|is|begins|began)(?: worth| at| trading at)? \\$?\\d)')
_漲跌 = re.compile('\\b(?:fell|rose|dropped|gained|lost|climbed)(?: by)? \\d+(?:\\.\\d+)?(?=,| and |\\.?$)')

def 股價(句: str) -> list:
    import 拆兩句
    if not (m := _股.match(句)):
        return []
    塊, 到 = (['The price of ', 'the ' if m['冠'] == 'The' else 'a '], m.start('股'))
    if (k := re.match(' was worth ', 句[m.end():])):
        塊, 到 = ([*塊, m.span('股'), ' was '], m.end() + k.end())
    for x in _漲跌.finditer(句, m.end()):
        塊 += [(到, x.end()), ' dollars']
        到 = x.end()
    return 拆兩句.寫(句, [*塊, (到, len(句))])
_又裝 = re.compile('^(?P<前>(?P<主>[A-Z][a-z]*(?: [a-z]+)?) (?:has|have|had|makes?|made|bakes?|baked) [^,]*?)(?P<接>,? and )(?P<後>(?:fills?|filled) [a-z]+(?: [a-z]+)?(?:(?: of| with|,) .+)?)\\.$')

def 又裝起來(句: str) -> list:
    import 拆兩句
    from 讀者寫行 import 數們
    m = _又裝.match(句)
    if not m or not 數們(m['前']) or 數們(' '.join(m['後'].split()[:2])):
        return []
    冠 = re.match('An? ', m['主'])
    return 拆兩句.寫(句, [m.span('前')], [*(['The ', (冠.end(), m.end('主'))] if 冠 else [m.span('主')]), ' ', m.span('後')])
_又被 = re.compile('^(?P<主>(?:It|They|The|An?|His|Her) ?[a-z ]*?) (?P<是>is|are|was|were) (?P<前>(?P<一>[a-z]+) [^,]*?),? and then (?P<後>(?P<二>[a-z]+) [^,]*)\\.$')
_每個做幾個 = re.compile(f"\\b(?:(?:on|for) )?(?:{字式('每一個')}) (?P<一>[a-z]+) (?P<介>on|for) (?=(?P<幾>\\d+|[a-z]+) (?P<多>[a-z]+)(?:[.,?!;]| and\\b))")

def 每個做幾個(句: str) -> list:
    import 數詞
    import 拆兩句
    中 = [m for m in _每個做幾個.finditer(句) if (m['幾'].isdigit() or m['幾'] in 數詞.個) and m['一'] != m['多'] and (詞形.單(m['多']) == m['一']) and (__import__('事實_做量').是哪種單位(m['一']) != '時')]
    if len(中) != 1 or 句[中[0].end('多'):].strip(' .') or (not re.search('\\d', 句[:中[0].start()])):
        return []
    m = 中[0]
    if re.search(f"(?:\\b(?:{字式('錢的單位')})|\\$\\S+) $", 句[:m.start()]):
        return 拆兩句.寫(句, [(0, m.start()), m.span('介'), ' each of ', (m.start('幾'), m.end('多'))])
    return 拆兩句.寫(句, ['There are ', m.span('幾'), ' ', m.span('多')], [(0, m.start()), m.span('介'), ' each ', m.span('一')])
_跟那天 = re.compile(f'^(?P<幾>\\d+) (?P<物>[a-z]+(?: [a-z]+)?) (?P<做>[a-z]+(?: (?:the|an?) [a-z]+(?: [a-z]+)?)?) (?P<甲>(?:on|in) [A-Z][a-z]+), (?P<差>\\d+) (?P<多>more|fewer) than (?P<乙>(?:on|in) [A-Z][a-z]+)\\.$')

def 跟那天比(句: str) -> list:
    import 拆兩句
    m = _跟那天.match(句)
    return 拆兩句.寫(句, [(0, m.end('甲'))], [m.span('差'), ' ', m.span('多'), ' ', 句[m.start('物'):m.end('甲')], ' than ', m.span('乙')]) if m else []

def 接著又被(句: str) -> list:
    import 拆兩句
    m = _又被.match(句)
    過分 = lambda w: (詞形.查動詞(w) or {}).get('形') in ('過', '分', '過分') or (w.endswith('ed') and bool(詞形.動詞原形(w)))
    from 讀者寫行 import 數們
    if not m or not 數們(m['前']) or (not 數們(m['後'])) or (not 過分(m['一'])) or (not (過分(m['二']) or 詞形.動詞變化(詞形.動詞原形(m['二']) or m['二']).get('過') == m['二'])):
        return []
    主 = [(0, m.end('主'))] if not re.match('An? ', m['主']) else ['The', (句.index(' '), m.end('主'))]
    return 拆兩句.寫(句, [(0, m.end('前'))], [*主, ' ', m.span('是'), ' ', m.span('後')])
_每人, _每天 = (' each', ' every day')
_數字 = f"(?:\\d[\\d.,]*|(?:{'|'.join(sorted(__import__('數詞').個, key=len, reverse=True))})(?![a-z]))"
_連同 = re.compile(f'(?P<甲>\\b{_數字} (?:[a-z]+ ){{0,2}}[a-z]+)(?P<接>,? (?:' + '|'.join(__import__('載入').表('標準說法.json')['連同的字']) + f')) (?P<乙>{_數字} (?:[a-z]+ ){{0,2}}[a-z]+)\\b')
_併進去 = re.compile(f'^(?P<主>[A-Z][a-z]+(?: [a-z]+)?) (?P<動>[a-z]+) (?P<代>them|these|those|it) (?:in |together )?(?P<介>to|with|and) (?P<的>his|her|their|its|my) (?P<原>original |own |existing |other |first |old )?(?P<數>{_數字})(?: (?P<物>(?:[a-z]+ )?[a-z]+))?\\.$')
_又一堆 = re.compile(f'^(?P<頭>There (?:are|were|is|was)) (?P<甲>{_數字}) (?P<物>(?:[a-z]+ )?[a-z]+) (?P<處>[a-z]+(?: (?:the|a|an) [a-z]+)?),? (?:and|with) (?:another )?(?P<乙>{_數字})(?: more)? (?P<處二>[a-z]+(?: (?:the|a|an) [a-z]+)?)\\.$')

def _合成一句(句: str) -> list:
    import 文法部件
    m = _連同.search(句)
    人 = lambda w: bool({'人', '一群人'} & {*文法部件.型別(w)})
    if not m or (人(m['乙'].split()[-1]) != 人(m['甲'].split()[-1]) and m['乙'].split()[-1] != 'ones'):
        return []
    return [(段([(句[:m.start('接')], 0), (' and ', None), (句[m.start('乙'):], m.start('乙'))]), [])]
_連著幾段 = re.compile(f'(?P<前>.*\\b[a-z]+ )(?P<幾>{_數字}) (?P<樣>(?:[a-z]+ )?)(?P<名>[a-z]+s) of (?P<列>\\d[\\d.]*(?: [a-z]+)?(?:, \\d[\\d.]*(?: [a-z]+)?)*,? and \\d[\\d.]* [a-z]+)(?P<後>.*)$')

def _列出來的(句: str) -> list:
    from 詞網帳 import wn
    from 讀者寫行 import 數們
    m = _連著幾段.match(句)
    列 = re.findall('\\d[\\d.]*', m['列']) if m else []
    if len({w for w in re.findall('\\d ([a-z]+)', m['列'])} if m else ()) != 1:
        return []
    義 = wn.synsets(詞形.幹(m['名']) or m['名'], 'n')[:1] if m else []
    if not m or str(len(列)) != next((str(d.值) for d in 數們(m['幾'] + ' parts.')), '') or (not 義) or any((p.name() == 'physical_entity.n.01' for x in 義 for q in x.hypernym_paths() for p in q)):
        return []
    return [(段([(m['前'], 0), (m['列'], m.start('列')), (m['後'], m.start('後'))]), [('列出來的', f"{m['幾']} {m['樣']}{m['名']}", m.start('幾'))])]
_另一個裡 = re.compile(f'^(?P<前>[^,.?!]*?)(?P<甲>{_數字}) (?P<物>(?:[a-z]+ )?[a-z]+) (?P<介>in|on|at|from|into|onto) one (?P<處>[a-z]+)(?P<接>,? (?:and|with) )(?:another )?(?P<乙>{_數字})(?: more)?(?: (?P<物二>(?!in\\b|on\\b|at\\b|from\\b|into\\b|onto\\b)[a-z]+))? (?P=介) (?P<另>another|the other)(?: (?P<處二>[a-z]+))?\\.$')

def 又一堆(句: str) -> list:
    from 詞網帳 import wn
    if (m := _另一個裡.match(句)) and m['處二'] in (None, m['處']):
        起 = m.start
        return [(段([(m['前'], 0), (m['甲'], 起('甲')), (' ', None), (m['物'], 起('物')), (f" {m['介']} ", 起('介') - 1), ('the first ', None), (m['處'], 起('處')), ('.', None)]), [('列出來的', 'one', m.end('介') + 1)]), (段([(re.sub('^An? ', 'The ', m['前']), None), (m['乙'], 起('乙')), (' ', None), (m['物二'] or m['物'], 起('物二') if m['物二'] else None), (f" {m['介']} ", None), ('the second', 起('另')), (' ', None), (m['處'], 起('處二') if m['處二'] else None), ('.', None)]), [('物', m['物'], 起('物'))])]
    m = _又一堆.match(句)
    if not m or m['處'] == m['處二'] or any((' ' not in m[k] and (not wn.synsets(m[k], 'r')) for k in ('處', '處二'))):
        return []
    return [(段([(m['頭'], 0), (' ', None), (m['甲'], m.start('甲')), (' ', None), (m['物'], m.start('物')), (' ', None), (m['處'], m.start('處')), ('.', None)]), []), (段([(m['頭'], 0), (' ', None), (m['乙'], m.start('乙')), (' ', None), (m['物'], None), (' ', None), (m['處二'], m.start('處二')), ('.', None)]), [('物', m['物'], m.start('物'))])]
_接著的字 = re.compile('(?i),? (?:followed by|plus|and(?: then)?|then|and also)(?: (?:another|an additional|a further|an extra))? ')

def _那裡有幾個在做(句: str, 迄: int) -> list:
    是 = re.match('\\d+ (?:[a-z]+ )*?[a-z]+(?P<是> (?:are|were)) (?=[a-z]+ing\\b|in\\b|at\\b|on\\b)', 句[:迄])
    return ['there', 是.span('是'), ' ', (0, 是.start('是')), (是.end('是'), 迄)] if 是 else [(0, 迄)]
_兩個人起頭 = re.compile('(?:^|, )(?:[Bb]oth )?(?=[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+ [a-z])')

def 各放自己的(句: str) -> list:
    from 基本 import 讀
    頭 = [m for m in _兩個人起頭.finditer(句)][:1]
    if 句.rstrip().endswith('?') or not 頭:
        return []
    起, 尾 = (頭[0].end(), re.search(',? and then (?=[A-Z]|(?:an?|the|he|she) )|, then (?=[A-Z]|(?:an?|the|he|she) )', 句[頭[0].end():]))
    身 = 句[起:起 + 尾.start()] + '.' if 尾 else 句[起:]
    行們 = 讀(身)
    詞, 角 = ({d['號']: d for d in _有位的(行們, '詞')}, 語.取欄(行們, '角'))
    動們, 代 = (_有位的(行們, '動'), {d['號']: d for d in _有位的(行們, '代')})
    if len(動們) != 1:
        return []
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色]
    動, 號 = (動們[0], 動們[0]['號'])
    人們 = [詞[x] for x in 誰(號, '主') if x in 詞]
    物們, 器們 = (誰(號, '受'), [詞[x] for x in 誰(號, '到', '處') if x in 詞 and 詞[x]['型別'] == '容器' and (詞[x]['單複'] == '單')])
    屬們 = [代[x] for 物 in 物們 for x in 誰(物, '屬') if x in 代 and 代[x]['線索'] == '多']
    全 = [n for n in 語.取欄(行們, '數') if n['跟'] in 物們 and 查.數是(n, '全部')]
    if len(人們) < 2 or any((d['型別'] != '人' or d['單複'] != '單' or (not d['原字'][:1].isupper()) for d in 人們)) or (not len(物們) == len(屬們) == len(器們) == 1) or (len([n for n in 語.取欄(行們, '數') if n['跟'] in 物們]) != len(全)):
        return []
    動起, 屬起, 器起 = (int(動['位']), int(屬們[0]['位']), int(器們[0]['位']))
    屬尾 = 屬起 + len(屬們[0]['原字'])
    介 = re.search(' (?:into|in) (?=[a-z ]*$)', 身[屬尾:器起])
    if not 動起 < 屬起 < 器起 or not 介:
        return []
    斷 = 屬尾 + 介.end()
    修 = [w for w in 身[斷:器起].split() if w.lower() not in ('a', 'an', 'one', 'the', 'same', 'single', 'empty')]
    做 = 'puts' if {d['類'] for d in 語.取欄(行們, '類') if d['號'] == 號} & {'做', '用掉'} else _一個人(動['原字'])
    一個 = 'one' in 身[斷:器起].split()
    前 = re.sub('(?i)(?:, )?(?:both )?$', '', 句[:起])
    出 = [(段([(前, 0), ('.', None)]), [])] if 前 else []
    for k, d in enumerate(人們):
        名, 位 = (d['原字'], int(d['位']))
        塊 = [(名, 起 + 位), (' ', None), (做, 起 + 動起), (身[動起 + len(動['原字']):屬起], 起 + 動起 + len(動['原字']))]
        塊 += [*([] if 身[:屬起].endswith(' of ') else [('of ' if 全 else 'all of ', None)]), (f"{名}'s", None), (身[屬尾:斷], 起 + 屬尾), (' '.join(['one' if 一個 and (not k) else 'the', *修, '']), None)]
        出.append((段([*塊, *([(身[器起:-1], 起 + 器起), ('.', None)] if 尾 else [(身[器起:], 起 + 器起)])]), [('主', 名, 起 + 位)]))
    return [*出, (段([('Then ', None), (句[起 + 尾.end():], 起 + 尾.end())]), [])] if 尾 else 出

def 兩個每一個(句: str) -> list:
    import 螺旋語 as 語
    from 基本 import 讀
    import 拆兩句
    if 句.rstrip().endswith('?'):
        return []
    行們 = 讀(句)
    每們, 動們 = ([d for d in _有位的(行們, '用處') if d['哪種'] == '每一個'], _有位的(行們, '動'))
    if len(每們) not in (1, 2) or not 動們:
        return []
    甲, 乙 = (int(每們[0]['位']) if len(每們) == 2 else 0, int(每們[-1]['位']))
    詞 = {d['號']: d for d in _有位的(行們, '詞')}
    角 = 語.取欄(行們, '角')
    有主 = {r['號'] for r in 角 if r['角色'] == '主'}
    前 = 句[:乙].rstrip()
    主 = [詞[r['誰']] for r in 角 if r['號'] == 動們[0]['號'] and r['角色'] == '主' and (r['誰'] in 詞)]
    if 前.endswith(' and') and len(動們) == 1 and (甲 == 0) and (乙 < (動起 := int(動們[0]['位']))) and 主:
        if 句[乙:動起].split()[1:2] == ['of'] or re.search('\\d', 句[:動起]):
            return []
        return [(段([(x, 起), (' ', None), (句[動起:], 動起)]), [('主', x.split(' ', 1)[1], 起 + x.index(' ') + 1)]) for x, 起 in ((句[:len(前) - 4].rstrip(' ,'), 0), (句[乙].upper() + 句[乙 + 1:動起].rstrip(), 乙))]
    if 前.endswith(' and') and len(動們) == 2:
        斷 = 前[:-4].rstrip(' ,')
        if 甲 < len(斷) and int(動們[0]['位']) < len(斷) < 乙 < int(動們[1]['位']) and ({d['號'] for d in 動們} <= 有主):
            return 拆兩句.寫(句, _那裡有幾個在做(句, len(斷)), [(乙, len(句))])
        return []
    if len(每們) != 2:
        return []
    受 = [詞[r['誰']] for r in 角 if r['號'] == 動們[0]['號'] and r['角色'] == '受' and (r['誰'] in 詞)]
    價 = [r for r in 角 if r['號'] == 動們[0]['號'] and r['角色'] == '價']
    if len(動們) != 1 or len(受) != 1 or len(價) != 1 or (受[0]['單複'] != '多') or (not 甲 < int(動們[0]['位'])) or (句[乙 + len(每們[1]['原字']):].strip() != '.'):
        return []
    錢們 = [d for d in _有位的(行們, '數') if int(受[0]['位']) < int(d['位']) < 乙]
    if len(錢們) != 1:
        return []
    錢起 = int(錢們[0]['位'])
    頭 = 句[:錢起].rstrip()
    if 頭.split()[-1].lower() != 價[0]['依據']:
        return []
    return 拆兩句.寫(句, [(0, len(頭) - len(價[0]['依據']))], [(乙, 乙 + len(每們[1]['原字'])), f" {受[0]['原形']} costs ", (錢起, 乙)])

def 每個都是(句: str) -> list:
    import 螺旋語 as 語
    from 基本 import 讀
    if 句.rstrip().endswith('?'):
        return []
    行們 = 讀(句)
    每們, 動們 = ([d for d in _有位的(行們, '用處') if d['哪種'] == '每一個'], _有位的(行們, '動'))
    if len(每們) != 1 or len(動們) != 1 or 動們[0]['原形'] != 'be':
        return []
    每, 動 = (每們[0], 動們[0])
    每起, 動迄 = (int(每['位']), int(動['位']) + len(動['原字']))
    詞 = {d['號']: d for d in _有位的(行們, '詞')}
    主 = [詞[r['誰']] for r in 語.取欄(行們, '角') if r['號'] == 動['號'] and r['角色'] == '主' and (r['誰'] in 詞)]
    數們 = [d for d in _有位的(行們, '數') if int(d['位']) < int(動['位'])]
    if len(主) != 1 or 主[0]['單複'] != '多' or 句[動迄:每起].strip() or (len(數們) != 1) or (數們[0]['跟'] != 主[0]['號']) or (not 數們[0]['值'].isdigit()) or (int(主[0]['位']) + len(主[0]['原字']) + 1 != int(動['位'])):
        return []
    數起, 前 = (int(數們[0]['位']), 句[:int(數們[0]['位'])].strip())
    if 前 and 前 != 'The':
        return []
    是 = 'was' if 動['原字'] == 'were' else 'is'
    單 = 主[0]['原形']
    import 拆兩句
    return 拆兩句.寫(句, ['There are ' if 是 == 'is' else 'There were ', (數起, int(動['位']))], [(每起, 每起 + len(每['原字'])), f' {單} {是}', (每起 + len(每['原字']), len(句))])

def 每份有幾個是(句: str) -> list:
    import 螺旋語 as 語
    from 基本 import 讀
    if 句.rstrip().endswith('?'):
        return []
    行們 = 讀(句)
    每們 = [int(d['位']) for d in _有位的(行們, '用處') if d['哪種'] == '每一個']
    數們 = [d for d in _有位的(行們, '數') if d['值'].isdigit() and int(d['值']) > 0]
    動們 = sorted(_有位的(行們, '動'), key=lambda d: int(d['位']))
    詞 = {d['號']: d for d in _有位的(行們, '詞')}
    角 = 語.取欄(行們, '角')
    if len(每們) != 1 or len(數們) != 1 or (not 動們) or ((物 := 詞.get(數們[0]['跟'])) is None):
        return []
    物位, 每位 = (int(物['位']), 每們[0])
    底 = next((詞[r['誰']] for r in 角 if r['號'] == 物['號'] and r['角色'] in ('每', '處') and (r['誰'] in 詞)), None)
    動 = 動們[0]
    是位 = next((m.start() for m in re.finditer('\\b(?:is|are|was|were) ', 句) if m.start() <= int(動['位'])), None)
    成 = next((r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] == '變成' and (__import__('概念.動作', fromlist=['看']).看(動['原形'].lower()).自己 != '離開')), '')
    if 成 and 底 and (是位 is None) and (物位 < 每位 < int(底['位']) < int(動['位'])) and (句[int(動['位']):] == 動['原字'] + '.') and (len(動們) == 1) and any((r['號'] == 動['號'] and r['角色'] == '主' and (r['誰'] == 物['號']) for r in 角)) and (int(數們[0]['位']) == 0):
        return [(段([(句[每位:].split(' ')[0].capitalize() + ' ', 每位), (底['原形'], int(底['位'])), (' has ', None), (數們[0]['值'], 0), (' ', None), (成, int(動['位'])), (' ', None), (物['原字'], 物位), ('.', None)]), [])]
    if not 底 or 是位 is None or (not 物位 < 每位 < int(底['位']) < 是位) or any((r['角色'] == '由' for r in 角)):
        return []
    樣 = {r['依據'] for r in 角 if r['號'] == 動['號'] and r['角色'] == '樣'}
    件 = {r['角色']: r['誰'] for r in 角 if r['號'] == 動['號']}
    被動 = 件.get('受') == 物['號'] or (件.get('主') == 物['號'] and '受' not in 件)
    m = re.match('(?:is|are|was|were) (?P<樣>[a-z]+)(?P<後>\\.$|,? and (?:the )?)', 句[是位:])
    if not m or (not 樣 and (not (被動 and m['樣'] == 動['原字']))):
        return []
    數位 = int(數們[0]['位'])
    if 句[:數位].strip().lower() not in ('', 'exactly', 'only', 'just'):
        return []
    樣位 = 是位 + m.start('樣')
    出 = [(段([('Each ', 每位), (底['原形'], int(底['位'])), (' has ', None), (數們[0]['值'], 數位), (' ', None), (m['樣'], 樣位), (' ', None), (句[數位 + len(數們[0]['原字']):物位].strip() + ' ' if 句[數位 + len(數們[0]['原字']):物位].strip() else '', None), (物['原字'], 物位), ('.', None)]), [])]
    if m['後'] != '.':
        起 = 是位 + m.start('後') + re.match(',? and ', m['後']).end()
        出.append((段([(句[起].upper(), 起), (句[起 + 1:], 起 + 1)]), []))
    return 出

def 總的多餘(句: str) -> list:
    import 螺旋語 as 語
    from 基本 import 讀
    from 基本.查 import 動作類
    if (頭 := re.match('A total of (?=\\d+ [a-z]+ (?:are|were|have|had) )', 句)):
        return [(段([(句[頭.end():], 頭.end())]), [])] if len(re.findall('\\d+', 句)) == 1 and (not 句.endswith('?')) else []
    m = re.search('(?P<前>\\b[a-z]+) (?P<總>a total of )(?=\\d)', 句)
    if not m or 句.rstrip().endswith('?'):
        return []
    行們 = 讀(句)
    if any((d['哪種'] == '每一個' for d in 語.取欄(行們, '用處'))):
        return []
    數們 = [d for d in _有位的(行們, '數') if d['原字'].lower() not in ('a', 'an', 'total')]
    前們 = [d for d in 數們 if int(d['位']) < m.start()]
    if m['前'] == 'with' and len(數們) == 2 and (len(前們) == 1) and (箱 := next((d for d in _有位的(行們, '詞') if d['號'] == 前們[0]['跟'] and d['單複'] == '多' and (int(d['位']) + len(d['原字']) == m.start() - 1)), None)):
        return [(段([(句[:m.start() - 1], 0), ('.', None)]), []), (段([('The ', None), (箱['原字'], int(箱['位'])), (' have ', None), (句[m.end('總'):].rstrip(' .'), m.end('總')), (' in all.', None)]), [])]
    動 = next((d for d in _有位的(行們, '動') if d['原字'] == m['前'] and int(d['位']) == m.start('前')), None)
    if len(數們) != 1 or 前們 or any((d['單複'] == '多' and int(d['位']) < m.start() for d in _有位的(行們, '詞'))):
        return []
    if not 動 and m['前'] not in ('with', 'for', 'to', 'at', 'on', 'by') or (動 and (動作類(動['原形']) in ('有', '是', '') or 動['原形'] == 'need')):
        return []
    return [(段([(句[:m.start('總')], 0), (句[m.end('總'):], m.end('總'))]), [])]

def 接著又一段(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    if not 句.endswith('.') or 接基本行.是中文(句) or (not _接著的字.search(句)):
        return []
    行們 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    數們 = 語.取欄(行們, '數')
    if any((not d['位'] or not d['原字'] for d in 數們)):
        return []
    數 = [d for d in sorted(數們, key=lambda d: int(d['位'])) if d['原字'].lower() not in ('a', 'an')]
    動 = 語.取欄(行們, '動')
    if not 動 or any((d['情形'] in ('沒做', '打算') or d['原形'] in ('be', 'cost') for d in 動)):
        return []
    if len(數) != 2 or any((d['哪種'] in ('每一個', '最多', '最少', '大約', '不到', '不只') for d in 語.取欄(行們, '用處'))) or any((d['怎麼跟'] != '幾個' or d['值'] == 'x' or d['跟'] not in 詞 or (not 詞[d['跟']]['位']) for d in 數)):
        return []
    甲, 乙 = ({'起': int(d['位']), '字': d['原字'], '值': d['值'], '物': 詞[d['跟']]} for d in 數)
    迄 = lambda x: int(x['物']['位']) + len(x['物']['原字'])
    中 = _接著的字.fullmatch(句[迄(甲):乙['起']])
    if not 中 or 甲['物']['原形'] != 乙['物']['原形'] or (not 迄(甲) <= 乙['起']) or (not re.fullmatch(' (?:an? )?|-', 句[甲['起'] + len(甲['字']):int(甲['物']['位'])])) or (not re.fullmatch(' (?:an? )?|-', 句[乙['起'] + len(乙['字']):int(乙['物']['位'])])):
        return []
    if ',' in 句[迄(甲):乙['起']] and any((v['位'] == str(迄(乙) + 1) and v['情形'] == '發生' for v in 動)):
        return []
    頭, 尾 = (句[:甲['起']], 句[迄(乙):])
    頭 = re.sub('(?i)(?<= )an? $', '', 頭)

    def 段落(x, 位):
        尾們, 上 = ([], 0)
        for m in re.finditer('(?<= )an?(?= [a-z])', 尾) if 位 is None else ():
            尾們 += [(尾[上:m.start()], 迄(乙) + 上), ('the', None)]
            上 = m.end()
        又 = [('another ', None)] if 位 is None else []
        return (段([(頭, 位), *又, (x['值'], x['起']), (' ', None), (x['物']['原字'] if x['值'] != '1' else x['物']['原形'], int(x['物']['位'])), *尾們, (尾[上:], 迄(乙) + 上)]), [] if 位 == 0 else [('主', 頭.strip(), 0)])
    return [段落(甲, 0), 段落(乙, None)]
_每一個one = re.compile('(?i)\\beach(?P<一> one)(?=[.,]| of (?:them|the|those|these|his|her|their)\\b| (?P<後>[a-z]+)\\b(?!-))')
_可以的 = ('can', 'could', 'will', 'must')
_同一種裝法 = re.compile(',? (?:[a-z]+ed|set up|made) (?:in )?(?:[a-z]+ly )?the (?:exact |very )?same way(?= and [a-z]|[,.])')

def 跟別的一樣(句: str) -> list:
    from 基本.查 import 用處的字
    m = _同一種裝法.search(句)
    if not m or not {*句[:m.start()].lower().split()} & 用處的字('又一份'):
        return []
    return [(段([(句[:m.start()], 0), (句[m.end():], m.end())]), [])]
_幾字 = '|'.join(sorted((w for w in 數詞.一到(99)), key=len, reverse=True))
_裝著什麼 = re.compile(f'(?<=[a-z]s) (?:(?:filled|packed|loaded|stuffed|stocked) with|full of)(?= (?!(?:an?|the|{_幾字})\\b)(?:[a-z]+ )?[a-z]+s(?:[,.]| and [a-z]+ed\\b| and (?:[a-z]+ )?[a-z]+s[,.]))')
_有個數 = re.compile(f'(?i)\\b(?:\\d+|one (?:whole|entire|full)|(?!one\\b)(?:{_幾字}))\\b')
_後面說幾個 = re.compile(f'(?: [a-z]+){{1,2}}, (?:[a-z]+ ){{0,3}}?(?:\\d+|{_幾字}) [a-z]')
_每排長著 = re.compile('(?<=[a-z]) [a-z]+ing(?= (?P<每>[a-z]+) [a-z]+[.,])')
_在一個 = re.compile('\\b(?P<介>off|in|from|of|into|inside) (?P<一>one)(?: of the(?: [a-z]+)?)? (?P<物>[a-z]+)(?=[,.]| and )')

def 裝著什麼(句: str) -> list:
    from 基本.查 import 字的用處
    if (長 := _每排長著.search(句)) and '每一個' in 字的用處(長['每']) and _有個數.search(句[:長.start()]) and (' ' in 句[:長.start()]):
        return [(段([(句[:長.start()], 0), (句[長.end():], 長.end())]), [])]
    m = _裝著什麼.search(句)
    if m and _後面說幾個.match(句[m.end():]):
        迄 = m.end() + 句[m.end():].index(',')
        return [(段([(句[:m.start()], 0), (句[迄:], 迄)]), [])]
    return [(段([(句[:m.start()], 0), (' of', m.start() + 1), (句[m.end():], m.end())]), [])] if m and _有個數.search(句[:m.start()]) else []
_為了什麼 = re.compile('(?<=[a-z]) for (?P<冠>an?|the|his|her|their|its) (?P<物>(?:[a-z]+ ){0,2}[a-z]+)(?=[.,])')

def 為了什麼(句: str) -> list:
    m = _為了什麼.search(句)
    if not m or 句.rstrip().endswith('?') or (not _有個數.search(句[:m.start()])):
        return []
    from 詞網帳 import wn
    頭 = 詞形.單(m['物'].split()[-1])
    義 = wn.synsets(頭, 'n')[:2]
    上 = {h.name() for x in 義 for 路 in x.hypernym_paths() for h in 路}
    if not 上 & {'social_event.n.01', 'travel.n.01', 'contest.n.01', 'gathering.n.01', 'show.n.03', 'activity.n.01', 'group_action.n.01'} or 上 & {'person.n.01', 'time_period.n.01', 'time_unit.n.01', 'possession.n.02'}:
        return []
    return [(段([(句[:m.start()], 0), (句[m.end():], m.end())]), [])]

def 那一個(句: str) -> list:
    import 文法部件
    from 基本.查 import 字的用處
    們 = [m for m in _在一個.finditer(句) if '容器' in 文法部件.型別(詞形.單(m['物'])) or (m['介'] == 'off' and (not {'人', '時間'} & {*文法部件.型別(詞形.單(m['物']))}))]
    if len(們) != 1 or 句.rstrip().endswith('?') or any((字的用處(w) & {'每一個', '其餘', '另外的', '又一份'} for w in re.findall('[a-z]+', 句[們[0].end():].lower()))) or (not _有個數.search(句[:們[0].start()])):
        return []
    m = 們[0]
    單 = 詞形.單(m['物'])
    return [(段([(句[:m.start('一')], 0), ('an ' if 單[0] in 'aeiou' else 'a ', m.start('一')), (單, m.start('物')), (句[m.end():], m.end())]), [('那一個', '1', m.start('一'))])]
_帶著來的 = re.compile('^(?P<甲>[A-Z][a-z]+) (?:is|was) joined by (?P<乙>[A-Z][a-z]+), who (?P<乙後>(?:has|had) [^,]+), and by (?P<丙>[A-Z][a-z]+), who (?P<丙後>(?:has|had) [^,]+)\\.$')
_等著他的 = re.compile('(\\bas (?:many|much) [a-z]+(?: [a-z]+)?) (?:waiting|ready) for (?:him|her|them) (?=as [a-z])')

def 帶著來的(句: str) -> list:
    import 拆兩句
    if (m := _帶著來的.match(句)):
        return 拆兩句.寫(句, *([(m.start(人), m.end(人)), ' ', (m.start(人 + '後'), m.end(人 + '後')), '.'] for 人 in ('乙', '丙')))
    return []

def 等著他的(句: str) -> list:
    import 拆兩句
    m = _等著他的.search(句)
    return 拆兩句.寫(句, [(0, m.end(1)), ' ', (m.end(), len(句))]) if m else []
_變成這樣 = re.compile('^[A-Z][^\\d]*? so that (?P<後>the new [a-z]+ (?:has|is) .+)$')

def 變成這樣(句: str) -> list:
    import 拆兩句
    m = _變成這樣.match(句)
    return 拆兩句.寫(句, ['The', (m.start('後') + 3, len(句))]) if m else []
_量名 = 'perimeter|area|height|width|length|base|volume|radius|diameter'
_一樣又多大 = re.compile(f'^(?P<冠>An?|The) (?P<甲>[a-z]+(?: [a-z]+)?) (?P<有>has|had) (?P<同>an equal|the same) (?P<量>{_量名}),? and (?P<又>(?:an?|the same) (?:{_量名})\\b.*)$')
_帶著一樣的 = re.compile(f'^(?P<冠>An?|The) (?P<甲>[a-z]+(?: [a-z]+)?) with (?P<同>an equal|the same) (?P<量>{_量名}) (?P<有>has|had) (?P<又>(?:an?|the same) (?:{_量名})\\b.*)$')

def 一樣又多大(句: str) -> list:
    import 拆兩句
    if not (m := (_一樣又多大.match(句) or _帶著一樣的.match(句))):
        return []
    塊 = lambda 名: (m.start(名), m.end(名))
    return 拆兩句.寫(句, [塊('冠'), ' ', 塊('甲'), ' ', 塊('有'), ' ', 塊('同'), ' ', 塊('量'), '.'], ['The ', 塊('甲'), ' ', 塊('有'), ' ', 塊('又')])
_一條 = '(?P<小>strip|path|band|section|patch|piece)'
_給了別的 = '(?:is|was) (?:reserved|set aside|covered|planted|paved|used|taken)\\b[^\\d]*\\.'
_沿邊一條 = [re.compile(x) for x in (f'^An? (?P<寬>[\\d./]+ [a-z]+) wide {_一條} along (?:the (?:entire |whole |full )?|one )(?P<長>[\\d./]+ [a-z]+) side {_給了別的}$', f'^An? {_一條} (?P<寬>[\\d./]+ [a-z]+) wide along (?:the (?:entire |whole |full )?|one )(?P<長>[\\d./]+ [a-z]+) side {_給了別的}$', f'^An? (?P<長>[\\d./]+ [a-z]+) (?:by|x) (?P<寬>[\\d./]+ [a-z]+) {_一條}(?: of (?:it|the [a-z]+))? {_給了別的}$')]

def 沿邊一條(句: str) -> list:
    import 拆兩句
    m = next((m for 式 in _沿邊一條 if (m := 式.match(句))), None)
    塊 = lambda 名: (m.start(名), m.end(名))
    if not m:
        return []
    (段, _), = 拆兩句.寫(句, ['A ', 塊('小'), ' that is ', 塊('長'), ' by ', 塊('寬'), ' is cut out.'])
    一 = re.search('(?<=along )one\\b', 句)
    return [(段, [('每一個', '1', 一.start())] if 一 else [])]
_想到 = re.compile(f"^(?:(?:While|When|As) [^,\\d]+, )?(?:[A-Z][a-z]+|(?i:{字式('做事的代名詞')})) (?:realis|realiz|notic|f|discover|s|learn)(?:ed|ound|aw|es|s)? that (?P<後>the .+)$")
_先前算過 = re.compile(f" (?:that |which )?(?:{字式('做事的代名詞')}) (?:had )?(?:just |already )?(?:solved|drawn|drew|studied|seen|found|measured)(?: (?:in|on|for|from) the (?:previous|last|next|first|other) [a-z]+)?(?= (?:was|is|were|are)\\b|\\.$)")

def 想到什麼(句: str) -> list:
    import 拆兩句
    m = _想到.match(句)
    if not m or re.search('\\d', 句[:m.start('後')]):
        return []
    塊們, 起 = (['T'], m.start('後') + 1)
    for 段 in _先前算過.finditer(句, 起):
        塊們 += [(起, 段.start())]
        起 = 段.end()
    return 拆兩句.寫(句, [*塊們, (起, len(句))])
_要做的比法 = re.compile('^(?P<前>.*?)\\b(?P<要>needs|wants|plans|has|need|want|plan|have) to (?P<動>[a-z]+)(?P<後> (?:(?:(?:\\d+|twice|half|[a-z]+) (?:times )?as many [a-z]+ as [a-z]+)|(?:\\d+ [a-z]+ and [a-z]+ (?:combined|altogether|in all|in total)))\\.)$')

def 要做的比法(句: str) -> list:
    import 拆兩句
    m = _要做的比法.match(句)
    return 拆兩句.寫(句, [(0, m.end('前')), 詞形.同形(m['動'], '三') if m['要'].endswith('s') else m['動'], (m.start('後'), len(句))]) if m else []
_那種幾個 = re.compile('^(?P<前>(?:There (?:are|were)|[A-Z][a-z]+ [a-z]+)) (?P<幾>\\d+) of them(?P<後>.*\\.)$')

def 那種東西幾個(句: str, 帳) -> list:
    import 詞形通用
    m = _那種幾個.match(句)
    種 = {f[4] for f in 帳.事實 if f[0] == '率' and f[4] in 帳.提過} if m else set()
    if len(種) != 1 or any((f[0] != '率' for f in 帳.事實)):
        return []
    名 = 詞形通用.生(帳.提過[min(種)].字, 'n', '複')
    import 拆兩句
    return 拆兩句.寫(句, [(0, m.end('幾')), f' {名}', (m.start('後'), len(句))])
_整箱的 = re.compile('^(?P<前>[A-Z][^,]*? )all (?:of )?the (?P<物>[a-z]+s) (?:from|in|out of|off) (?P<幾>one|two|three|four|\\d+)(?: of the)? (?P<箱>[a-z]+)\\.$')

def 整箱的(句: str) -> list:
    import 文法部件
    m = _整箱的.match(句)
    if not m or '時間' in 文法部件.型別(詞形.單(m['箱'])) or (not any((詞形.查動詞(w) for w in m['前'].split()[1:]))):
        return []
    import 拆兩句
    return 拆兩句.寫(句, [(0, m.end('前')), (m.start('幾'), m.end('幾')), ' ', (m.start('箱'), m.end('箱')), ' of ', (m.start('物'), m.end('物')), '.'])

def 掉了又破(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    from 概念.動作 import 看
    if ' and ' not in 句 or 句.rstrip().endswith('?') or (not 句.isascii()):
        return []
    行 = 接基本行.基本行(句)
    動們, 角 = (sorted((d for d in 語.取欄(行, '動') if d['位'].isdigit()), key=lambda d: int(d['位'])), 語.取欄(行, '角'))
    數的 = {n['跟'] for n in 語.取欄(行, '數') if n['值'].isdigit() and n['怎麼跟'] == '幾個'}
    受 = {r['號'] for r in 角 if r['角色'] in ('受', '到') and r['寫的'] != '被動'}
    for 甲, 乙 in zip(動們, 動們[1:]):
        甲迄, 乙位 = (int(甲['位']) + len(甲['原字']), int(乙['位']))
        中 = 句[甲迄:乙位].split()
        主 = {r['誰'] for r in 角 if r['號'] == 甲['號'] and r['角色'] == '主'}
        if 中[-1:] != ['and'] or len(中) > 2 or {甲['號'], 乙['號']} & 受 or (not 主 & 數的) or (甲['時態'] != 乙['時態']) or (句[乙位 + len(乙['原字']):][:1] not in ('.', ',')):
            continue
        沒了 = lambda d: 看(d['原形']).東西 == '沒了' or 看(d['原形']).自己 == '離開'
        if 沒了(乙):
            return [(段([(句[:int(甲['位'])], 0), (句[乙位:], 乙位)]), [])]
        if 沒了(甲):
            return [(段([(句[:乙位].rstrip()[:-4], 0), (句[乙位 + len(乙['原字']):], 乙位 + len(乙['原字']))]), [])]
    return []

def _先講哪裡(句: str) -> list:
    import 接基本行
    行 = list(接基本行.基本行(句)) if 有各(句) and ',' in 句 else []
    詞, 角, 動 = ({d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()}, 語.取欄(行, '角'), 語.取欄(行, '動'))
    處 = [r for r in 角 if len(動) == 1 and r['角色'] == '處' and (r['號'] == 動[0]['號']) and (r['誰'] in 詞)]
    主 = [r['誰'] for r in 角 if len(動) == 1 and r['角色'] == '主' and (r['誰'] in 詞)]
    if len(處) != 1 or len(主) != 1 or (not any((r['角色'] == '樣' for r in 角))) or (句.index(',') != int(詞[處[0]['誰']]['位']) + len(詞[處[0]['誰']]['原字'])):
        return []
    逗, 尾 = (句.index(','), int(詞[主[0]]['位']) + len(詞[主[0]]['原字']))
    return [(段([(句[逗 + 2].upper(), 逗 + 2), (句[逗 + 3:尾], 逗 + 3), (' ' + 句[0].lower(), 0), (句[1:逗], 1), (句[尾:], 尾)]), [])] if 尾 > 逗 else []

def _後半另有人(句: str) -> list:
    import 接基本行
    p = 句.find(', and ')
    行 = list(接基本行.基本行(句)) if p > 0 and 有各(句[p:]) else []
    動 = {d['號']: int(d['位']) for d in 語.取欄(行, '動') if d['位'].isdigit()}
    主 = [(動[r['號']], int(d['位'])) for r in 語.取欄(行, '角') if r['角色'] in ('主', '受') and r['號'] in 動 for d in 語.取欄(行, '詞') if d['號'] == r['誰'] and d['位'].isdigit()]
    if not any((v < p and n < v for v, n in 主)) or not any((v > p and p < n < v for v, n in 主)):
        return []
    起 = p + len(', and ')
    return [(段([(句[:p], 0), ('.', None)]), []), (段([(句[起].upper(), 起), (句[起 + 1:], 起 + 1)]), [])]

def _好幾段路(句: str) -> list:
    import 接基本行
    from 基本.查 import 字的用處
    字們 = [(m[0], m.start(), m.end()) for m in re.finditer('[A-Za-z]+|\\d+(?:\\.\\d+)?', 句)]
    向 = {i for i, (w, _, _) in enumerate(字們) if '東南西北' in 字的用處(w.lower())}
    行 = list(接基本行.基本行(句)) if len(向) > 1 else []
    數 = {int(n['位']) for n in 語.取欄(行, '數') if n['位'].isdigit() and re.fullmatch('[\\d./]+', n['值']) and (n['原字'].lower() not in ('a', 'an'))}
    段們, 量 = ([], None)
    for i, (_, 起, _) in enumerate(字們):
        if 起 not in 數:
            continue
        if i + 2 in 向 and i + 1 not in 向:
            量 = i + 1
        elif i + 3 in 向 and i + 2 not in 向 and (字們[i + 1][0].lower() == 'more'):
            量 = i + 2
        elif i + 1 not in 向 or 量 is None:
            break
        if 段們 and 句[段們[-1][3]:起].strip(' ,') not in ('', 'and', 'then', 'and then'):
            break
        段們.append((起, i + 1, 量, 字們[next((k for k in (i + 1, i + 2, i + 3) if k in 向))][2]))
    動 = {d['位'] for d in 語.取欄(行, '動') if d['位'].isdigit() and 段們 and (int(d['位']) < 段們[0][0])}
    if len(動) != 1 or len(段們) < 2 or (len(段們) == 2 and all((甲 == 乙 for _, 甲, 乙, _ in 段們))):
        return []
    頭, 出 = (段們[0][0], [])
    for k, (起, 甲, 乙, 迄) in enumerate(段們):
        補量 = [(' ', None), (字們[乙][0], 字們[乙][1]), (句[字們[甲][1] - 1:迄], 字們[甲][1] - 1)] if 乙 < 甲 else [(句[字們[乙][1] - 1:迄], 字們[乙][1] - 1)]
        尾 = [(句[迄:], 迄)] if k == len(段們) - 1 else [('.', None)]
        出.append((段([(句[:頭], 0), (句[起:字們[甲][1] - 1], 起), *補量, *尾]), []))
    return 出

def 還有多遠要走(句: str) -> list:
    import 接基本行
    from 事實_做量 import 是哪種單位
    from 基本.查 import 字的用處
    行 = list(接基本行.基本行(句)) if not 句.rstrip().endswith('?') and any(('剩下來' in 字的用處(w) for w in re.findall('[a-z]+', 句))) else []
    詞 = sorted((d for d in 語.取欄(行, '詞') if d['位'].isdigit()), key=lambda d: int(d['位']))
    import 文法部件
    後 = re.findall('[a-z]+', 句[int(詞[1]['位']) + len(詞[1]['原字']):].lower()) if len(詞) > 1 else []
    if len(後) == 3 and '剩下來' in 字的用處(後[0]) and (後[1] == 'to') and 詞形.查動詞(後[2]) and (句[:int(詞[1]['位'])].split()[-2:-1] in (['has'], ['have'], ['had'])) and (是哪種單位(詞[1]['原字']) != '長'):
        迄 = int(詞[1]['位']) + len(詞[1]['原字'])
        return [(段([(句[:迄], 0), (句[句.index(' to ', 迄):], 句.index(' to ', 迄))]), [])]
    if len(詞) < 2 or not {詞[0]['型別']} & {'人', '車', '動物', '一群人'} or 詞[1]['型別'] != '度量' or (是哪種單位(詞[1]['原字']) != '長'):
        return []
    數 = [n for n in 語.取欄(行, '數') if n['跟'] == 詞[1]['號'] and n['位'].isdigit()]
    尾, 主迄 = (int(詞[1]['位']) + len(詞[1]['原字']), int(詞[0]['位']) + len(詞[0]['原字']))
    if len(數) != 1 or [w for w in 句[主迄:int(數[0]['位'])].split() if '手邊有的' not in 字的用處(w)] not in (['has'], ['have'], ['had']) or (not 後) or ('剩下來' not in 字的用處(後[0])) or re.search('[\\d,]', 句[尾:]) or [n for n in 語.取欄(行, '數') if n['位'].isdigit() and int(n['位']) > 尾 and (n['值'] != '1')]:
        return []
    走 = 後[2] if len(後) > 2 and 後[1] == 'to' and 文法部件.走動(後[2]) and (後[2] not in ('reach', 'arrive', 'get')) else 'travel'
    return [(段([(句[:主迄], 0), (' must ', None), (走, None), (' ', None), (句[int(數[0]['位']):尾], int(數[0]['位'])), ('.', None)]), [])]

def 開頭搬到後面(句: str) -> list:
    import 接基本行
    from 基本.查 import 字的用處
    逗 = 句.find(', ')
    if 逗 < 0 or not 句.endswith('.') or 句.count(',') > 1 or ('放前放後都一樣' not in 字的用處(句.split(' ', 1)[0].lower())):
        return []
    from 讀者寫行 import 數們
    後 = 句[逗 + 2:]
    行 = list(接基本行.基本行(後[0].upper() + 後[1:]))
    if 數們(句[:逗]) or not any((d['情形'] == '發生' for d in 語.取欄(行, '動'))) or (not any((r['角色'] == '主' for r in 語.取欄(行, '角')))):
        return []
    return [(段([(後[0].upper(), 逗 + 2), (後[1:-1], 逗 + 3), (' ' + 句[0].lower(), 0), (句[1:逗], 1), ('.', None)]), [])]

def 有事要做又在做(句: str) -> list:
    import 接基本行
    行 = list(接基本行.基本行(句)) if ' and ' in 句 and ' to ' in 句 and (not 句.rstrip().endswith('?')) else []
    動, 角 = (sorted((d for d in 語.取欄(行, '動') if d['位'].isdigit()), key=lambda d: int(d['位'])), 語.取欄(行, '角'))
    if len(動) != 3 or 動[0]['原形'] != 'have' or 動[1]['情形'] != '不知道' or (not 句[:int(動[1]['位'])].endswith(' to ')) or (動[2]['情形'] != '發生') or (not any((r['號'] == 動[2]['號'] and r['寫的'] == '借主語' for r in 角))):
        return []
    頭, 二 = (int(動[0]['位']), int(動[2]['位']))
    return [(段([(句[:二 - len(' and ')], 0), ('.', None)]), []), (段([(句[:頭], 0), (句[二:], 二)]), [])] if 句[:二].endswith(' and ') else []

def 停下來另一句(句: str) -> list:
    import 概念.一趟
    import 接基本行
    行 = list(接基本行.基本行(句)) if ',' in 句 and (not 句.rstrip().endswith('?')) else []
    動, 角 = (sorted((d for d in 語.取欄(行, '動') if d['位'].isdigit()), key=lambda d: int(d['位'])), 語.取欄(行, '角'))
    if len(動) != 2 or not 概念.一趟.是停(動[1]['原形'], 'v') or 概念.一趟.是停(動[0]['原形'], 'v'):
        return []
    頭, 二 = (int(動[0]['位']), int(動[1]['位']))
    借 = any((r['號'] == 動[1]['號'] and r['角色'] == '主' and (r['寫的'] == '借主語') for r in 角)) and any((r['號'] == 動[1]['號'] and r['角色'] == '久' for r in 角))
    if not 借 or not 句[:二].rstrip().endswith((',', ', and', ', then', ', and then')) or 動[0]['時態'] != 動[1]['時態']:
        return []
    return [(段([(句[:句.rindex(',', 0, 二)], 0), ('.', None)]), []), (段([(句[:頭], 0), (句[二:], 二)]), [])]

def 停在哪(句: str) -> list:
    import 概念.一趟
    import 接基本行
    行 = list(接基本行.基本行(句)) if not 句.rstrip().endswith('?') else []
    詞, 角, 動 = ({d['號']: d for d in [*語.取欄(行, '詞'), *語.取欄(行, '字')] if d['位'].isdigit()}, 語.取欄(行, '角'), [d for d in 語.取欄(行, '動') if d['位'].isdigit()])
    動 = sorted(動, key=lambda d: int(d['位']))
    if len(動) > 1 and 概念.一趟.是停(動[-2]['原形'], 'v') and (句[int(動[-2]['位']) + len(動[-2]['原字']):int(動[-1]['位'])] == ' to ') and ({r['角色'] for r in 角 if r['號'] == 動[-1]['號']} == {'主', '久'}):
        return [(段([(句[:int(動[-2]['位']) + len(動[-2]['原字'])], 0), (句[int(動[-1]['位']) + len(動[-1]['原字']):], int(動[-1]['位']) + len(動[-1]['原字']))]), [])]
    停 = [d for d in 動 if 概念.一趟.是停(d['原形'], 'v')][-1:]
    後面還有 = bool(停) and 停 != 動[-1:]
    動 = 停
    if not 動:
        return []
    停迄 = int(動[0]['位']) + len(動[0]['原字'])
    if 句[停迄:].startswith(' once for '):
        return [(段([(句[:停迄], 0), (句[停迄 + len(' once'):], 停迄 + len(' once'))]), [])]
    久 = [詞[r['誰']] for r in 角 if r['號'] == 動[0]['號'] and (r['角色'] == '久' or (r['角色'] == '量' and 詞.get(r['誰'], {}).get('型別') == '時間')) and (r['誰'] in 詞)]
    迄 = int(久[0]['位']) + len(久[0]['原字']) if len(久) == 1 else len(句)
    尾 = re.findall('[a-z]+|\\d+', 句[迄:].lower()) if 句[迄:迄 + 1] == ' ' else []
    兩邊 = [r['誰'] for r in 角 if r['號'] == 動[0]['號'] and r['依據'] == 'between']
    在中間 = len(兩邊) == 1 and 尾[:1] == ['between'] and any((n['跟'] == 兩邊[0] and n['值'] == '2' or (n['原字'].lower().startswith('two ') and n['跟'] == 兩邊[0]) for n in 語.取欄(行, '數'))) and (len(尾) <= 4)
    from 詞網帳 import wn
    半路 = len(尾) == 1 and any(('halfway' in x.lemma_names() for x in wn.synsets(尾[0], 'r')))
    尾數 = [n for n in 語.取欄(行, '數') if n['位'].isdigit() and int(n['位']) > 迄 and re.fullmatch('\\d+', n['值'])]
    做到一半 = 尾[:1] == ['after'] and len(尾數) == 1 and 句[:int(尾數[0]['位'])].endswith(' the first ') and (len(句[int(尾數[0]['位']):].split()) <= 2)
    後面動 = [d for d in 語.取欄(行, '動') if d['位'].isdigit() and int(d['位']) > 迄]
    為了 = 尾[:1] == ['to'] and len(後面動) == 1 and (not 尾數) or (尾[:2] in (['for', 'a'], ['for', 'an']) and (not 後面動) and (not 尾數))
    依 = [('停在哪', '2', 迄 + 1)] if 在中間 else [('停在哪', 尾數[0]['值'], int(尾數[0]['位']))] if 做到一半 else []
    return [(段([(句[:迄], 0), ('.', None)]), 依)] if 做到一半 or 為了 or (not 後面還有 and (在中間 or 半路)) else []

def _照這個快慢(句: str) -> list:
    import 接基本行
    行 = list(接基本行.基本行(句)) if ' at ' in 句 else []
    詞 = sorted((d for d in 語.取欄(行, '詞') if d['位'].isdigit()), key=lambda d: int(d['位']))
    for 甲, 乙 in zip(詞, 詞[1:]):
        數 = next((n for n in 語.取欄(行, '數') if n['跟'] == 乙['號'] and n['怎麼跟'] == '幾個'), None)
        動 = [d for d in 語.取欄(行, '動') if d['位'].isdigit() and int(d['位']) < int(甲['位'])]
        尾 = int(甲['位']) + len(甲['原字'])
        if 數 and 動 and (not any((n['跟'] == 甲['號'] for n in 語.取欄(行, '數')))) and (甲['原形'] == 乙['原形']) and (句[尾:int(數['位'])] == ' at '):
            頭 = int(動[-1]['位']) + len(動[-1]['原字'])
            return [(段([(句[:頭], 0), (' ', None), (句[int(數['位']):], int(數['位']))]), [])]
    return []

def _後面講那一群(句: str) -> list:
    import 接基本行
    from 基本.查 import 字的用處
    行 = list(接基本行.基本行(句))
    詞, 動, 角, 數 = ({d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()}, {d['號']: d for d in 語.取欄(行, '動') if d['位'].isdigit()}, 語.取欄(行, '角'), {d['跟']: d for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個' and d['值'].isdigit() and (int(d['值']) > 1)})
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色 and (r['誰'] in 詞)]
    for 號, v in 動.items():
        位, 分 = (int(v['位']), '大家分' in 字的用處(v['原形']) and bool(誰(號, '到')))
        前 = [x for x in 誰(號, '主', '受') if x in 數 and int(詞[x]['位']) < 位]
        if 分 and (not 前) and (not 誰(號, '主', '受')):
            前 = [x for k in 動 if int(動[k]['位']) < 位 for x in 誰(k, '受') if x in 數]
        本 = [k for k in 動 if k != 號 and int(動[k]['位']) < 位 and (len(前) == 1) and ((誰(k, '受') or 前) == 前)]
        內 = [x for g in 誰(號, '受') for x in 誰(g, '內') if x in 數 and g in 詞 and (句[int(詞[g]['位']) + len(詞[g]['原字']):int(數[x]['位'])] == ' of ')]
        if 分 and 本:
            return [(段([(句[:位].rstrip(' ,'), 0), ('.', None)]), []), (段([(f"The {詞[前[0]]['原字']} are ", None), (句[位:], 位)]), [])]
        if 分 and len(內) == 1 and (len(動) == 1):
            群, 員 = (next((詞[g] for g in 誰(號, '受'))), 詞[內[0]])
            群尾, 員頭 = (int(群['位']) + len(群['原字']), int(數[內[0]]['位']))
            return [(段([(句[:群尾], 0), (' has ', None), (句[員頭:int(員['位']) + len(員['原字'])], 員頭), ('.', None)]), []), (段([(f"The {員['原字']} are ", None), (句[位:], 位)]), [])]
        每 = [r for r in 角 if r['號'] == 號 and r['角色'] == '每' and (' ' in 句) and 有各(句[句.rindex(' '):])]
        if 每 and 本 and v['原字'].endswith('ing') and (三 := (詞形.動詞變化(v['原形']) or {}).get('三')):
            尾 = 句.rindex(' ')
            return [(段([(句[:位].rstrip(' ,'), 0), ('.', None)]), []), (段([('Each ', None), (詞形.單(詞[前[0]]['原字']) or 詞[前[0]]['原字'], None), (' ', None), (三, 位), (句[位 + len(v['原字']):尾], 位 + len(v['原字'])), ('.', None)]), [])]
    return []

def _一個人幾個(句: str) -> list:
    import 接基本行
    行 = list(接基本行.基本行(句)) if 有各(句) else []
    詞, 代, 角 = ({d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d for d in 語.取欄(行, '代')}, 語.取欄(行, '角'))
    是人 = lambda h: 詞.get(h, {}).get('型別') in ('人', '一群人')
    for r in 角:
        if r['角色'] == '每' and 是人(r['誰']) and (詞[r['誰']]['單複'] == '單') and any((k['號'] == r['號'] and (k['角色'] == '主' or (k['角色'] == '到' and k['依據'] == '被動的主詞')) and (是人(k['誰']) and 詞[k['誰']]['單複'] == '多' or '多' in 代.get(k['誰'], {}).get('線索', '')) for k in 角)):
            起, 迄 = (句.rfind(f" {r['依據']} ", 0, int(詞[r['誰']]['位'])), int(詞[r['誰']]['位']) + len(詞[r['誰']]['原字']))
            if 起 > 0 and 句[起 + len(r['依據']) + 2:int(詞[r['誰']]['位'])] == '' and (句[迄:] == '.'):
                return [(段([(句[:起], 0), (_每人, 起), (句[迄:], 迄)]), [])]
    return []

def 換普通說法(句: str) -> list:
    if (m := _每一個one.search(句)) and (not m['後'] or m['後'] in _可以的 or ((動 := __import__('詞形').查動詞(m['後'])) and 動['形'] in ('三', '過'))):
        return [(段([(句[:m.start('一')], 0), (句[m.end('一'):], m.end('一'))]), [])]
    if (合 := (_合成一句(句) or _列出來的(句) or _一個人幾個(句) or _先講哪裡(句) or _後半另有人(句) or _照這個快慢(句) or _後面講那一群(句) or _好幾段路(句))):
        return 合
    for 式, 換 in (('(?<=[a-z]) apiece(?=\\.$)', _每人), ('(?<=[a-z\\d]) daily(?=\\.$| and [a-z]+ \\d|, | but [a-z]+ \\d)', _每天), ('^All of (?:them|the [a-z]+) (?P<是>were|are) (?P<動>[a-z]+) except (?P<剩>\\d+)(?: of them| [a-z]+)?\\.$', None)):
        if (m := re.search(式, 句)):
            if 換 is None:
                return [(段([('All but ', 0), (m['剩'], m.start('剩')), (' of them ', None), (m['是'], m.start('是')), (' ', None), (m['動'], m.start('動')), ('.', None)]), [])]
            們, 塊, 上 = (list(re.finditer(式, 句)), [], 0)
            for x in 們:
                塊 += [(句[上:x.start()], 上), (換, x.start())]
                上 = x.end()
            return [(段([*塊, (句[上:], 上)]), [])]
    if (m := re.match('^(?P<倍>Twice|Half|Double|Triple|(?:A|One|Two|Three) (?:third|quarter|fourth|fifth)s?|(?:\\d+|[A-Z][a-z]+) times) as (?P<多>much|many) (?P<物>[a-z]+(?: [a-z]+)?) as (?P<乙>[A-Z][a-z]+) (?P<是>was|were|is|are) (?:left with|held by|owned by|kept by) (?P<甲>[A-Z][a-z]+)\\.$', 句)):
        有 = 'had' if m['是'] in ('was', 'were') else 'has'
        倍 = m['倍'][0].lower() + m['倍'][1:]
        return [(段([(m['甲'], m.start('甲')), (f' {有} ', None), (倍, m.start('倍')), (f" as {m['多']} ", None), (m['物'], m.start('物')), (' as ', None), (m['乙'], m.start('乙')), ('.', None)]), [])]
    if (m := re.search('\\b(?P<數>\\d+(?:\\.\\d+)?) (?P<物>[a-z]+(?: [a-z]+)?) (?P<向>above|below) the number(?: of (?P=物))? (?:in|on|at) (?P<乙>(?:the )?[a-z]+(?: [a-z]+)?)\\.$', 句)):
        比字 = 'more' if m['向'] == 'above' else 'fewer'
        return [(段([(句[:m.start('數')], 0), (m['數'], m.start('數')), (f' {比字} ', m.start('向')), (m['物'], m.start('物')), (' than ', None), (m['乙'], m.start('乙')), ('.', None)]), [])]
    return []
_幾個什麼樣的 = re.compile('^(?P<前>.*\\b\\d+ (?P<樣>[a-z]+)) ones(?P<後>[^\\d]*)\\.$')
_在每個 = re.compile('^(?P<前>.*\\b(?:in|into|inside|on|onto) (?P<每>each))(?: of them)?(?P<後>\\.|, .*\\.)$')

def 在每個裡面(句: str, 帳) -> list:
    m = _在每個.match(句)
    候 = {f[4] for f in 帳.事實 if f[0] == '量' and f[4] in 帳.提過 and str(f[5]).isdigit() and (int(f[5]) > 1)} if m else set()
    候 = {h for h in 候 if 帳.提過[h].類 in ('容器', '地方', '地點') or (帳.提過[h].類 == '物品' and __import__('概念.每一個裡面', fromlist=['_能裝'])._能裝(帳.提過[h].字.split()[-1]))}
    候 = 候 or {f[4] for f in 帳.事實 if m and f[0] == '量' and (f[4] in 帳.提過) and str(f[5]).isdigit() and (int(f[5]) > 1) and (帳.提過[f[4]].類 not in ('人', '一群人', '動物', '時間', '錢'))}
    if len(候) != 1:
        return []
    名 = 帳.提過[候.pop()].字
    return [(段([(m['前'], 0), (' ' + 名, None), (m['後'], m.start('後'))]), [])]
_另一段 = re.compile('^(?P<主動>.*?\\b[a-z]+) (?P<甲>\\d+) (?P<物>[a-z][a-z ]*?) (?P<每>(?:in|on|during) (?:each|every one) of (?:the |his |her |their )?\\d+ [a-z]+),? (?:and|but only|but) (?P<乙>\\d+)(?: (?!in |on |during )(?P<物二>[a-z][a-z ]*?))? (?P<處>(?:in|on|during) the (?:next|last|final|following|other|remaining|first)(?: one| [a-z]+)?)\\.$')
_然後再 = re.compile('^(?P<主動>.*?\\b[a-z]+) (?P<甲>\\d+) (?P<物>[a-z][a-z ]*?) (?P<每>(?:every|each) [a-z]+(?: for \\d+ [a-z]+)?),? (?:and then|then|and)(?P<再> (?:another|an additional|an extra|a further))? (?P<乙>\\d+)(?: (?P<更>more|extra|additional))?(?: (?P<物二>[a-z]+))?(?P<處> (?:in|on|during|after|before) [^,;\\d]+)?\\.$')

def 每段後面另一段(句: str) -> list:
    if (m := _然後再.match(句)) and (m['再'] or m['更'] or ' then ' in 句[m.end('每'):m.start('乙')]):
        起 = m.start
        return [(段([(m['主動'], 0), (' ', None), (m['甲'], 起('甲')), (' ', None), (m['物'], 起('物')), (' ', None), (m['每'], 起('每')), ('.', None)]), []), (段([(m['主動'], None), (' another ', None), (m['乙'], 起('乙')), (' ', None), (m['物二'] or m['物'], 起('物二') if m['物二'] else None), (m['處'] or '', 起('處') if m['處'] else None), ('.', None)]), [('主', m['主動'], 0)])]
    m = _另一段.match(句)
    if not m:
        return []
    起 = m.start
    return [(段([(m['主動'], 0), (' ', None), (m['甲'], 起('甲')), (' ', None), (m['物'], 起('物')), (' ', None), (m['每'], 起('每')), ('.', None)]), []), (段([(m['主動'], None), (' ', None), (m['乙'], 起('乙')), (' ', None), (m['物二'] or m['物'], 起('物二') if m['物二'] else None), (' ', None), (m['處'], 起('處')), ('.', None)]), [('主', m['主動'], 0)])]

def 做的那幾個(句: str, 帳) -> list:
    import 詞形
    from 基本 import 讀
    幹 = lambda w: 詞形.幹(w.lower().split()[-1]) or w.lower().split()[-1]
    事們 = [f for f in 帳.事實 if f[0] == '做量' and 'x' not in map(str, f) and str(f[6]).isdigit()]
    if not 事們 or 句.rstrip().endswith('?'):
        return []
    行們 = 讀(句)
    每們 = [d for d in _有位的(行們, '數') if any((u['哪種'] == '每一個' and u['位'] == d['位'] for u in _有位的(行們, '用處')))]
    底 = next((d for d in _有位的(行們, '詞') if len(每們) == 1 and d['號'] == 每們[0]['跟'] and (d['型別'] not in ('人', '一群人', '時間', '錢', '單位'))), None)
    if not 底 or any((d['跟'] == 底['號'] and d['值'].isdigit() for d in _有位的(行們, '數'))):
        return []
    做 = [f for f in 事們 if 幹(str(f[5])) == 底['原形']]
    if len(做) != 1 or any((幹(帳.提過[o].字) == 底['原形'] for f in 帳.事實 for o in f[3:] if isinstance(o, str) and o in 帳.提過)):
        return []
    from 概念.重 import 字 as 重的字
    if 詞形.動詞原形(str(做[0][4]).lower()) in 重的字('扛') and any((d['原形'] in 重的字('動') for d in _有位的(行們, '動'))):
        return []
    return [(段([('There are ', None), (str(做[0][6]), None), (' ', None), (str(做[0][5]), None), ('.', None)]), [('值', str(做[0][6]), 0)]), (段([(句, 0)]), [])]

def 帶著又做別的(句: str) -> list:
    from 基本 import 讀
    from 基本.查 import 字式, 字的用處
    if 句.rstrip().endswith('?') or not re.search(' (?:with|of) \\S+ [^,]*? and ', 句):
        return []
    行們 = 讀(句)
    詞們, 數們, 動們 = (_有位的(行們, '詞'), {d['位']: d for d in _有位的(行們, '數')}, sorted(_有位的(行們, '動'), key=lambda d: int(d['位'])))
    for m in re.finditer(' (?:with|of) (?=\\S+ )', 句):
        箱 = next((d for d in 詞們 if int(d['位']) + len(d['原字']) == m.start()), None)
        箱數 = next((d for d in 數們.values() if 箱 and d['跟'] == 箱['號'] and d['值'].isdigit() and (int(d['位']) < m.start())), None)
        幾 = 數們.get(str(m.end()))
        物 = next((d for d in 詞們 if 幾 and d['號'] == 幾['跟'] and (int(d['位']) > m.end())), None)
        if not 箱數 or not 物 or (not 幾['值'].isdigit()) or (箱['型別'] in ('人', '一群人', '時間', '錢', '單位')) or (not 動們) or (int(動們[0]['位']) > int(箱數['位'])):
            continue
        起 = int(物['位']) + len(物['原字'])
        接 = re.match(f"(?: (?:(?:in|on|inside) )?{字式('每一個')}(?: [a-z]+)?)?(?P<和>,? and )(?P<後>[^,]+)\\.$", 句[起:])
        if not 接 or re.search(f"(?i)\\b{字式('每一個')}\\b", 接['後']):
            continue
        後位 = 起 + 接.start('後')
        if any((int(d['位']) == 後位 for d in 動們[1:])):
            頭 = 句[:int(動們[0]['位'])]
        elif 動們[0]['原形'] not in ('have', 'be') and str(後位) in 數們 and 數們[str(後位)]['值'].isdigit() and (len([d for d in 動們 if int(d['位']) > 起]) == 0):
            頭 = 句[:int(動們[0]['位'])] + 'also ' + 句[int(動們[0]['位']):int(箱數['位'])]
            另 = next((k for k in re.finditer(' ([a-z]+)(?= [a-z])', 接['後']) if {'又一份', '另外的'} & 字的用處(k[1])), None)
            if 另:
                return [(段([(句[:起 + 接.start('和')], 0), ('.', None)]), []), (段([(頭, None), (接['後'][:另.start()], 後位), (接['後'][另.end():], 後位 + 另.end()), ('.', None)]), [('主', 句[:int(動們[0]['位'])].strip(), 0)])]
            return [(段([(句[:起 + 接.start('和')], 0), ('.', None)]), []), (段([(頭, None), (接['後'], 後位), ('.', None)]), [('主', 句[:int(動們[0]['位'])].strip(), 0)])]
        else:
            continue
        冠 = re.match('An? ', 頭)
        頭們 = [('The ', None), (頭[冠.end():], 冠.end())] if 冠 else [(頭, 0)]
        return [(段([(句[:起 + 接.start('和')], 0), ('.', None)]), []), (段([*頭們, (接['後'], 後位), ('.', None)]), [])]
    return []

def _那裡有的幾段(句: str) -> tuple:
    import 螺旋語 as 語
    from 基本 import 讀
    from 基本.查 import 用處的字
    if not (m := re.match('There (?:are|were) (?=\\d)', 句)) or 句.rstrip().endswith('?'):
        return ()
    段們, 起 = ([], m.end())
    for 隔 in re.finditer('(?:, and|,| and) (?:there (?:are|were) )?(?=\\d+ [a-z])', 句):
        段們.append((起, 隔.start()))
        起 = 隔.end()
    段們.append((起, len(句.rstrip('. '))))
    有每 = [any((w in 用處的字('每一個') for w in 句[a:b].split())) for a, b in 段們]
    if len(段們) < 2 or not any(有每):
        return ()
    尾 = re.search(' (?:in|on) (?P<每>[a-z]+) (?P<箱>[a-z]+)$', 句[段們[-1][0]:段們[-1][1]]) if 有每[-1] else None
    自己有地方 = lambda a, b: any((r['角色'] == '主' and r['誰'] != '空' for r in 語.取欄(讀(f'{m[0]}{句[a:b]}.'), '角')))
    說了箱 = bool(尾) and any((詞形.幹(w) == 詞形.幹(尾['箱']) for a, b in 段們[:-1] for w in 句[a:b].split()))
    全管 = bool(尾) and (not any(有每[:-1])) and (not 說了箱) and (not any((自己有地方(*x) for x in 段們[:-1])))
    if not 全管 and (len(語.取欄(讀(句), '動')) > len(段們) or (尾 and (not all(有每[:-1])) and (not 說了箱))):
        return ()
    return (m[0], 段們, 尾, 全管)

def 每管好幾樣(句: str) -> bool:
    return bool((料 := _那裡有的幾段(句))) and 料[3]

def 那裡有幾樣(句: str) -> list:
    if not (料 := _那裡有的幾段(句)):
        return []
    頭, 段們, 尾, 全管 = 料
    if len([d for d in 語.取欄(__import__('接基本行').基本行(句), '動') if d['位']]) > 1:
        return []
    末 = 段們[-1][0]
    if 全管:
        return [(段([('Each', 末 + 尾.start('每')), (' ', None), (尾['箱'], 末 + 尾.start('箱')), (' has ', None), (句[a:min(b, 末 + 尾.start())], a), ('.', None)]), []) for a, b in 段們]
    出 = []
    for i, (a, b) in enumerate(段們):
        if i < len(段們) - 1 and 尾 and (箱 := re.fullmatch('(\\d+ (?:[a-z]+ )*?' + re.escape(尾['箱']) + '(?:e?s)?) of ((?:[a-z]+ )*[a-z]+)', 句[a:b])):
            排的, 每的 = (箱[2].split(), 句[末:末 + 尾.start()].split()[1:])
            if 詞形.幹(排的[-1]) != 詞形.幹(每的[-1]) or not {*每的[:-1]} <= {*排的[:-1]}:
                return []
            b = a + 箱.end(1)
        出.append((段([(頭, 0 if not i else None), (句[a:b], a), ('.', None)]), []))
    return 出

def 又多幾個(句: str, 帳) -> list:
    import 螺旋語 as 語
    import 詞形通用
    from 讀者寫行 import 字表
    from 基本 import 讀
    from 基本.查 import 字的用處, 用處的字
    if 句.rstrip().endswith('?') or {*句.lower().rstrip('.').split()} & {*用處的字('在跟別的比'), 'as'}:
        return []
    行們 = 讀(句)
    import 文法部件
    from 概念 import 在裡面
    代名 = 字表()['代名詞']
    動們, 詞 = (語.取欄(行們, '動'), {d['號']: d for d in 語.取欄(行們, '詞')})
    數們 = [d for d in _有位的(行們, '數') if d['值'].isdigit()]
    if len(動們) != 1 or len(數們) != 1 or 數們[0]['跟'] not in 詞 or (not 詞[數們[0]['跟']]['位']) or (not 動們[0]['位']) or (動們[0]['原形'] not in ('have', 'be')) or (動們[0]['情形'] != '發生'):
        return []
    物, 那裡 = (詞[數們[0]['跟']], any((r['寫的'] == '那裡有' for r in 語.取欄(行們, '角'))))
    又 = [d for d in _有位的(行們, '修') if d['號'] == 物['號'] and '又一份' in 字的用處(d['修'])]
    主字 = 句.split()[0]
    尾 = int(物['位']) + len(物['原字'])
    後 = 句[尾:].strip('. ')
    也 = 'also' in 句.split()
    在哪 = 在裡面.放在哪一角(後) if 那裡 and (又 or 也) else None
    又 = 又 or [後] if '又一份' in 字的用處(後) else 又 or [後] if 在哪 else 又 if not 後 else []
    if not 又 or (動們[0]['原形'] == 'be' and (not (那裡 and (也 or 在哪)))):
        return []
    那種 = {h for h, x in 帳.提過.items() if x.字.lower().split()[-1] == 物['原形']}
    盒 = {帳.填.get(f[4], f[4]) for f in 帳.事實 if f[0] == '率' and f[5] in 那種 and (['性質', '上限'] not in f)}
    上層 = {帳.填.get(f[4], f[4]) for f in 帳.事實 if 在哪 and f[0] == '率' and (f[5] in 盒) and (['性質', '上限'] not in f)} - 盒
    if 上層 and (not 在哪[1]):
        return []
    if 在哪 and any((x.字.lower().split()[-1] == 在哪[0] for h, x in 帳.提過.items() if h in 盒)):
        return []
    盒 |= 上層
    盒 |= {h for h, x in 帳.提過.items() for b in 盒 if b in 帳.提過 and x.字.split(' of ')[0].lower() == 帳.提過[b].字.lower()}
    誰的 = {帳.填.get(f[3], f[3]) for f in 帳.事實 if f[0] == '量' and 帳.填.get(f[4], f[4]) in 盒 | 那種} | {帳.填.get(p, p) for f in 帳.事實 if f[0] == '移轉' and f[5] in 盒 | 那種 for p in f[3:5]} - {'外'}
    人們 = {h for h, x in 帳.提過.items() if x.類 == '人'}
    if 在哪 and len(誰的) == 1 and (not 誰的 & 人們) and (next(iter(誰的)) in 帳.提過):
        人們 = 誰的 if not 在哪[1] or '一群人' in 文法部件.型別(帳.提過[next(iter(誰的))].字.split()[-1]) else set()
    if len(誰的) != 1 or not 誰的 <= 人們 or len(人們) != 1:
        return []
    人 = 帳.提過[誰的.pop()]
    主 = 句[:int(動們[0]['位'])].strip() if not 那裡 else 人.字 if 人.字[:1].isupper() else f"The {詞形通用.生(人.字, 'n', '複')}" if 人.多 else f'The {人.字}' if 在哪 else ''
    主 = 主.removesuffix(' also')
    if not 主 or (not 那裡 and 主字.lower() not in 代名 and (主 != 人.字)):
        return []
    新 = 'got' if 動們[0]['時態'] == '過去' else 'get' if 人.多 else 'gets'
    return [(段([(主, None if 那裡 else 0), (' ', None), (新, int(動們[0]['位'])), (' ', None), (數們[0]['原字'], int(數們[0]['位'])), (' ', None), (物['原字'], int(物['位'])), ('.', None)]), [])]

def 做了的那幾個(題: str) -> str:
    import 接基本行
    import 題文正規
    import 詞形
    from 基本 import 讀
    if 接基本行.中文題(題) or not re.search('(?i)\\b(?:each|every) [a-z-]+ (?:[a-z]+(?:ed|en|ld|ught|t|n)|who|that) ', 題):
        return 題
    句們 = 題文正規.切句(題)
    for i, 句 in enumerate(句們[:-1]):
        行們 = 讀(句)
        每們 = [d for d in _有位的(行們, '用處') if d['哪種'] == '每一個']
        動們 = sorted(_有位的(行們, '動'), key=lambda d: int(d['位']))
        if len(每們) != 1 or len(動們) != 2:
            continue
        每, (做, 主動) = (每們[0], 動們)
        底 = next((d for d in _有位的(行們, '詞') if int(d['位']) == int(每['位']) + len(每['原字']) + 1), None)
        中 = 底 and 句[int(底['位']) + len(底['原字']):int(做['位'])].strip()
        if not 底 or 中 not in ('', 'who', 'that', 'that was', 'that is') or 句[int(做['位']) + len(做['原字']):int(主動['位'])].strip():
            continue
        幾們 = []
        for k, 別 in enumerate(句們[:-1]):
            if k == i:
                continue
            別行 = 讀(別)
            if any((d['原形'] == 做['原形'] and d['情形'] == '發生' for d in _有位的(別行, '動'))):
                詞 = {d['號']: d for d in 語.取欄(別行, '詞')}
                幾們 += [n['值'] for n in _有位的(別行, '數') if n['跟'] in 詞 and 詞形.單(詞[n['跟']]['原字']) == 底['原形']]
        if len(幾們) == 1 and 幾們[0].isdigit() and (int(幾們[0]) > 1):
            複 = next((w for 別 in 句們 for w in re.findall('[a-z]+', 別) if w != 底['原形'] and 詞形.單(w) == 底['原形']), 底['原形'] + 's')
            句們[i] = f"{句[:int(每['位'])]}{('Each' if int(每['位']) == 0 else 'each')} of the {幾們[0]} {複}{句[int(做['位']) + len(做['原字']):]}"
            return ' '.join(句們)
    return 題

def _切成幾個(句: str, 行們: list, 詞們: list, 數們: dict, 每們: list) -> list:
    import 載入
    動 = next((d for d in _有位的(行們, '動') if d['原形'] in 載入.表('常識/切小還是變成.json')['切小']['英'].split() and d['情形'] == '發生'), None)
    成 = 動 and re.search(' into ', 句[int(動['位']):])
    if not 成:
        return []
    動位, 成起, 成迄 = (int(動['位']), int(動['位']) + 成.start(), int(動['位']) + 成.end())
    幾 = 數們.get(str(成迄))
    片 = next((d for d in 詞們 if 幾 and d['號'] == 幾['跟'] and (int(d['位']) > 成迄)), None)
    if not 片 or not 幾['值'].isdigit() or len(每們) > 1:
        return []
    底們 = [(d, n) for n in 數們.values() for d in 詞們 if d['號'] == n['跟'] and n['值'].isdigit() and (int(d['位']) < 成起) and (int(n['位']) < int(d['位']))]
    片迄 = int(片['位']) + len(片['原字'])
    每 = 每們[0] if 每們 else None
    尾 = 句[片迄:].rstrip(' .')
    if len(底們) != 1 or (尾 and (not (每 and 尾.strip() == 每['原字']))):
        return []
    底, 個 = 底們[0]
    if 個['值'] != '1' and (not 每) or (每 and (not (int(每['位']) >= 片迄 or (底['位'] < 每['位'] and 句[int(每['位']) + len(每['原字']):動位].strip() == '')))):
        return []
    後 = (段([('Each', int(每['位']) if 每 else None), (' ', None), (底['原形'], int(底['位'])), (' has ', None), (句[成迄:片迄], 成迄), ('.', None)]), [])
    被 = re.search(' (?:was|were|is|are|got|gets|get)\\b', 句[int(底['位']):動位])
    前 = (段([('There are ' if 個['值'] != '1' else 'There is ', None), (句[int(個['位']):int(底['位']) + len(底['原字'])], int(個['位'])), ('.', None)]), []) if 被 else (段([(句[:成起], 0), ('.', None)]), [])
    if 個['值'] == '1' and (not 被):
        return [前, (段([('There is ', None), ('1', int(個['位'])), (' ', None), (底['原字'], int(底['位'])), ('.', None)]), []), 後]
    return [前, 後]

def _每在句尾(句: str, 行們: list, 詞們: list, 數們: dict, 每們: list) -> list:
    每 = 每們[0] if len(每們) == 1 else None
    動 = next((d for d in _有位的(行們, '動') if d['原形'] == 'have'), None)
    if not 每 or not 動 or 句[int(每['位']) + len(每['原字']):].strip() != '.' or (len(_有位的(行們, '動')) != 1):
        return []
    import 螺旋語 as 語
    if any((r['角色'] == '每' and r['誰'] in {d['號'] for d in 詞們} for r in 語.取欄(行們, '角'))):
        return []
    主 = next((d for d in 詞們 if int(d['位']) + len(d['原字']) == int(動['位']) - 1), None)
    if not 主 or 主['型別'] in ('人', '一群人') or (not re.fullmatch('(?i)(?:an?|the|our|their|his|her|its|these|those)? ?', 句[:int(主['位'])])) or (int(主['位']) == 0 and 主['單複'] == '單'):
        return []
    動迄 = int(動['位']) + len(動['原字'])
    return [(段([('Each', int(每['位'])), (' ', None), (主['原形'], int(主['位'])), (' had ' if 動['原字'] == 'had' else ' has ', None), (句[動迄:int(每['位'])].strip(), 動迄 + 1), ('.', None)]), [])]
_每個的字 = f"(?:{字式('每一個')})"
_尾每個 = re.compile(f'^(?P<身>.*?\\S),? (?:with |and )?(?:there (?:are|were) )?(?P<幾>[a-z0-9]+)(?: (?P<物>[a-z]+))? (?P<每>(?:in|on|inside) {_每個的字}(?: one)?(?: of (?:them|the [a-z]+))?|to (?:an?|{_每個的字})|{_每個的字})(?: (?P<箱>[a-z]+))?\\.$')
_尾同數 = re.compile(f'^(?P<身>.*\\S), the same number (?P<每>(?:in|on|to) {_每個的字}.*)$')

def 後面說每個(句: str) -> list:
    from 基本 import 讀
    if (m := _尾同數.match(句)):
        return [(段([(m['身'], 0), (', with the same number ', m.end('身')), (句[m.start('每'):], m.start('每'))]), [])]
    if 句.rstrip().endswith('?') or not (m := _尾每個.match(句)) or (m['每'].startswith('to ') and (not m['箱'])):
        return []
    if 句[m.end('身'):].lstrip(' ,').startswith('and ') and ' ' not in m['每']:
        return []
    import 詞形
    身 = m['身'].rstrip(',')
    行們 = 讀(身 + '.')
    詞 = {d['號']: d for d in _有位的(行們, '詞')}
    箱們 = [詞[n['跟']] for n in _有位的(行們, '數') if n['值'].isdigit() and int(n['值']) > 1 and (n['跟'] in 詞) and (詞[n['跟']]['單複'] == '多')]
    箱 = next((d for d in 箱們 if int(d['位']) + len(d['原字']) == len(身)), None)
    if not 箱 or len([x for x in 箱們 if x['原形'] == 箱['原形']]) != 1 or 箱['型別'] in ('人', '一群人', '時間', '錢', '單位') or (m['箱'] and (詞形.單(m['箱']) or m['箱']) != 箱['原形']):
        return []
    數們 = {d['位']: d for d in _有位的(讀(句), '數')}
    if not (幾 := 數們.get(str(m.start('幾')))) or not 幾['值'].isdigit():
        return []
    物 = m['物'] if (詞形.單(m['物'] or '') or m['物']) != 箱['原形'] else None
    補的 = not 物
    if not 物:
        動 = {d['號'] for d in _有位的(行們, '動')}
        有數 = {n['跟'] for n in _有位的(行們, '數')}
        受 = [詞[r['誰']] for r in 語.取欄(行們, '角') if r['號'] in 動 and r['角色'] == '受' and (r['誰'] in 詞) and (r['誰'] not in 有數) and (詞[r['誰']]['單複'] == '多')]
        if len(受) != 1:
            return []
        物 = 受[0]['原字']
    return [(段([(身, 0), ('.', None)]), []), (段([('Each ', m.start('每')), (箱['原形'], int(箱['位'])), (' has ', None), (m['幾'], m.start('幾')), (' ', None), (物, None if 補的 else m.start('物')), ('.', None)]), [])]

def 每個帶著(句: str) -> list:
    import 詞形
    from 基本 import 讀
    from 基本.查 import 用處的字
    if not re.search(' (?:with|of|into) (?=\\S+ )| each\\.$', 句) or 句.rstrip().endswith('?'):
        return []
    if 收到一筆(句):
        return []
    行們 = 讀(句)
    詞們, 數們 = (sorted(_有位的(行們, '詞'), key=lambda d: int(d['位'])), {d['位']: d for d in _有位的(行們, '數')})
    每們 = [d for d in _有位的(行們, '用處') if d['哪種'] == '每一個']
    if (新 := (_切成幾個(句, 行們, 詞們, 數們, 每們) or _每在句尾(句, 行們, 詞們, 數們, 每們))):
        return 新
    for m in re.finditer(' (?:with|of) (?=\\S+ )', 句):
        箱 = next((d for d in 詞們 if int(d['位']) + len(d['原字']) == m.start()), None)
        幾 = 數們.get(str(m.end()))
        物 = next((d for d in 詞們 if 幾 and d['號'] == 幾['跟'] and (int(d['位']) > m.end())), None)
        if not 箱 or not 物 or (not 幾['值'].isdigit()) or (箱['型別'] in ('人', '一群人', '時間', '錢', '單位')) or (not any((d['跟'] == 箱['號'] and d['值'].isdigit() and (int(d['位']) < m.start()) for d in 數們.values()))):
            continue
        物迄 = int(物['位']) + len(物['原字'])
        尾 = 句[物迄:].rstrip('.')
        又 = any((d['號'] == 箱['號'] and d['修'].lower() in 用處的字('又一份') for d in _有位的(行們, '修')))
        if 尾:
            後 = re.fullmatch('(?: (?:in|on|inside))? (?P<每>[a-z]+)(?: (?P<箱>[a-z]+))?', 尾)
            if not 後 or len(每們) != 1 or int(每們[0]['位']) != 物迄 + 後.start('每') or (後['箱'] and (詞形.幹(後['箱']) or 後['箱']) != 箱['原形']):
                continue
        elif not 又 or 每們:
            continue
        每位 = int(每們[0]['位']) if 每們 else None
        return [(段([(句[:m.start()], 0), ('.', None)]), []), (段([('Each', 每位), (' ', None), (箱['原形'], int(箱['位'])), (' has ', None), (句[m.end():物迄], m.end()), ('.', None)]), [])]
    return []
_只有兩種 = re.compile('^(?P<前>(?P<幾>[A-Z][a-z]+|\\d+) (?P<甲>[a-z]+) .+? of (?:the|a|an) [a-z]+)(?: that (?:is|was))?,? (?:consisting|made up|composed|consists)(?: only| entirely| just)? of(?: only| just)? (?P<乙>[a-z]+) and (?P<丙>[a-z]+)\\.$')
_占一群 = re.compile('^(?P<前>(?:The )?(?:[A-Z][a-z]+|\\d+) [a-z]+ (?:are|were|is|was|makes?(?: up)?|made(?: up)?|represents?|represented|accounts? for|accounted for|forms?|formed) [^,.]+? of) (?P<冠>an?) (?P<群>[a-z]+(?: [a-z]+)?)\\.$')

def 占一群的幾成(句: str) -> list:
    from 讀者寫行 import 數們
    m = _占一群.match(句)
    if not m or not any(('/' in str(d.值) or '%' in 句 or 'percent' in 句 for d in 數們(m['前'])[1:])):
        return []
    return [(段([(m['前'], 0), (' the ', None), (m['群'], m.start('群')), ('.', None)]), [])]

def 說的就是自己(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    if not 句.endswith('.') or 接基本行.是中文(句):
        return []
    行們 = 接基本行.基本行(句)
    動們, 角們, 代們 = (語.取欄(行們, '動'), 語.取欄(行們, '角'), {d['號']: d for d in 語.取欄(行們, '代')})
    if len(動們) != 1 or 動們[0]['原形'] not in ('have', 'hold', 'carry', 'contain') or 動們[0]['情形'] != '發生' or (len(代們) != 1):
        return []
    (代, d), = 代們.items()
    處 = next((r for r in 角們 if r['號'] == 動們[0]['號'] and r['角色'] == '處' and (r['誰'] == 代) and (r['依據'].lower() in ('on', 'in', 'inside', 'aboard'))), None)
    主 = {r['誰'] for r in 角們 if r['號'] == 動們[0]['號'] and r['角色'] == '主'}
    型 = {x['號']: x['型別'] for x in 語.取欄(行們, '詞')}
    尾 = f" {處['依據']} {d['原字']}." if 處 else ''
    if not 處 or len(主) != 1 or (not 句.lower().endswith(尾.lower())) or ((型.get(*主, '') == '人') != d['線索'].startswith('人')):
        return []
    return [(段([(句[:-len(尾)], 0), ('.', None)]), [('說的就是主詞', 尾.strip(' .'), len(句) - len(尾) + 1)])]

def 只有這兩種(句: str) -> list:
    from 常識.兩半 import 另一種
    import 詞形
    m = _只有兩種.match(句)
    另 = {'乙': '丙', '丙': '乙'}.get(next((k for k in ('乙', '丙') if m and m[k] == m['甲']), ''))
    if 另 and (詞形.幹(m[另]) or m[另]) not in {另一種(詞形.幹(m['甲']) or m['甲'], 群) for 群 in ('student', 'person')}:
        return []
    return [(段([(m['前'], 0), ('.', None)]), []), (段([('The rest are ', None), (m[另], m.start(另)), ('.', None)]), [])] if 另 else []
_後面接每 = re.compile('^(?P<前>[^,]*), (?:and )?(?P<每>each)(?: one| of them)?(?P<空> )(?P<動>[a-z]+)(?P<後> [^,]*\\d[^,]*\\.)$')

def 一群做事每個又做(句: str) -> list:
    import 接基本行
    import 拆兩句
    import 螺旋語 as 語
    from 基本.查 import 字式
    m = re.search(f",? and (?P<後>(?:{字式('每一個')}) (?P<名>[a-z]+) [^,]*\\d[^,]*)\\.$", 句)
    if not m or ',' in 句[:m.start()]:
        return []
    行們 = 接基本行.基本行(句[:m.start()] + '.')
    詞 = {d['號']: d['原形'] for d in 語.取欄(行們, '詞')}
    那群 = any((d['值'].isdigit() and 詞.get(d['跟']) == 詞形.幹(m['名']) for d in 語.取欄(行們, '數'))) or any((d['值'].isdigit() and 詞.get(d['跟']) == m['名'] for d in 語.取欄(行們, '數')))
    動們 = [d['原形'] for d in 語.取欄(行們, '動')]
    if not 那群 or not 動們 or 'have' in 動們 or 句.startswith('There ') or (not 語.取欄(接基本行.基本行(m['後'][0].upper() + m['後'][1:] + '.'), '動')):
        return []
    return 拆兩句.寫(句, _那裡有幾個在做(句, m.start()), [m.span('後')])

def 那幾個在哪(句: str) -> list:
    import 接基本行
    import 拆兩句
    import 螺旋語 as 語
    from 基本.查 import 字式
    if 句.rstrip().endswith('?') or not (m := re.search(f"(?P<每>\\b(?:{字式('每一個')})) of (?:the |his |her |their |its )?(?P<群>(?P<幾>\\d+) (?P<名>(?:[a-z]+ )?[a-z]+) (?P<介>on|in|at|inside) [^,.]+)\\.$", 句)) or (not 句[:m.start()].strip()):
        return []
    行們 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    頭 = next((d for d in 詞.values() if d['位'] and m.start('名') <= int(d['位']) < m.end('名')), None)
    if not 頭 or not any((r['號'] == 頭['號'] and r['角色'] == '處' and (r['寫的'] == '東西在哪') for r in 語.取欄(行們, '角'))):
        return []
    前名 = 句[m.start('名'):int(頭['位'])]
    return 拆兩句.寫(句, ['there are ', m.span('群')], [(0, m.end('每')), ' ', 前名, 頭['原形']])

def 逗號後面每個(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    m = _後面接每.match(句)
    if not m or not any((d['怎麼跟'] == '幾個' and d['值'].isdigit() and (int(d['值']) > 1) for d in 語.取欄(接基本行.基本行(m['前'] + '.'), '數'))):
        return []
    原 = 詞形.動詞原形(m['動'])
    變 = 詞形.動詞變化(原) or {} if 原 else {}
    動 = 變.get('三') if m['動'] in (變.get('進'), 變.get('三')) else m['動'] if m['動'] == 變.get('過') else ''
    if not 動:
        return []
    return [(段([(m['前'], 0), ('.', None)]), []), (段([('Each', m.start('每')), (' ', None), (動, m.start('動')), (m['後'], m.start('後'))]), [])]

def 同一句比下一段(句: str) -> list:
    from fractions import Fraction
    if 句.rstrip().endswith('?'):
        return []
    m = re.match('^(?P<主>(?:A|An|The|[A-Z][a-z]+)(?: [a-z]+)*) (?P<動>[a-z]+) (?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+) (?P<介>on|in|during) the first (?P<段名>[a-z]+) and (?P<差>\\d+(?:\\.\\d+)?) (?P=單) (?P<向>farther|further|longer|more|shorter|fewer|less) (?P<介2>on|in|during) the (?P<序2>next|second|following|other)(?: (?P=段名))?\\.$', 句)
    if not m:
        return []
    前值, 差值 = (Fraction(m['數']), Fraction(m['差']))
    加 = m['向'] in ('farther', 'further', 'longer', 'more')
    新值 = 前值 + 差值 if 加 else 前值 - 差值
    if 新值 <= 0 or 新值 != int(新值):
        return []
    記 = f"{int(新值)}＝{前值}{('＋' if 加 else '－')}{差值}"
    起 = m.start('差')
    主2 = re.sub('^(?:A|An) ', 'The ', m['主'])
    句1 = 段([(m['主'], 0), (' ', None), (m['動'], m.start('動')), (' ', None), (m['數'], m.start('數')), (' ', None), (m['單'], m.start('單')), (' ', None), (m['介'], m.start('介')), (' the first ', None), (m['段名'], m.start('段名')), ('.', None)])
    import 螺旋語 as 語
    from 基本 import 讀
    行1 = 讀(f"{m['主']} {m['動']} {m['數']} {m['單']} {m['介']} the first {m['段名']}.")
    詞1 = {d['號']: d['原形'].lower() for d in 語.取欄(行1, '詞')}
    if not any((r['角色'] == '處' and 詞1.get(r['誰']) == m['段名'] for r in 語.取欄(行1, '角'))):
        return []
    句2 = 段([(主2, 0), (' ', None), (m['動'], m.start('動')), (' ', None), (f'{int(新值)}', 起), (' ', None), (m['單'], m.start('單')), (' ', None), (m['介2'], m.start('介2')), (' the ', None), (m['序2'], m.start('序2')), (' ', None), (m['段名'], m.start('段名')), ('.', None)])
    return [(句1, []), (句2, [('值', 記, 起)])]

def 逗號後面比多少(句: str) -> list:
    if 句.rstrip().endswith('?') or ',' not in 句:
        return []
    if (m := re.match('^(?P<數>\\d+|[A-Z]?[a-z]+) (?P<物>[a-z]+(?: [a-z]+)?) (?P<是>are|were|is|was) (?P<介>in|on|at) (?P<甲>(?:the )?[a-z]+(?: [a-z]+)?), (?P<差>\\d+|[a-z]+) (?P<向>more|fewer|less) than (?P=介) (?P<乙>(?:the )?[a-z]+(?: [a-z]+)?)\\.$', 句)):
        乙 = m['乙']
        甲詞 = m['甲'].split()
        乙詞 = 乙.split()
        if len(甲詞) >= 2 and len(乙詞) == len(甲詞) - 1 and (乙詞[-1] in ('first', 'second', 'third', 'fourth', 'other', 'last', 'next')):
            乙 = f'{乙} {甲詞[-1]}'
        句1 = 段([(句[:m.end('甲')], 0), ('.', None)])
        句2 = 段([('There ', None), (m['是'], m.start('是')), (' ', None), (m['差'], m.start('差')), (' ', None), (m['向'], m.start('向')), (' ', None), (m['物'], m.start('物')), (' ', None), (m['介'], m.start('介')), (' ', None), (m['甲'], m.start('甲')), (' than ', None), (m['介'], m.start('介')), (' ', None), (乙, m.start('乙')), ('.', None)])
        return [(句1, []), (句2, [])]
    if (m := re.match('^(?P<器>(?:A|An|The) [a-z]+(?: [a-z]+)?) (?:holds?|contains?|has|have|had) (?P<甲色>[a-z]+) and (?P<乙色>[a-z]+) (?P<物>[a-z]+s) (?:totaling|totalling) (?P<總>\\d+), with (?P<倍>twice|half|(?:\\d+|[a-z]+) times) as (?P<多>many|much) (?P=甲色) (?P=物) as (?P=乙色) (?P=物)\\.$', 句)):
        器 = m['器'][0].lower() + m['器'][1:]
        句1 = 段([('There are ', None), (m['總'], m.start('總')), (' ', None), (m['甲色'], m.start('甲色')), (' ', None), (m['物'], m.start('物')), (' and ', None), (m['乙色'], m.start('乙色')), (' ', None), (m['物'], m.start('物')), (' in ', None), (器, 0), ('.', None)])
        句2 = 段([('There are ', None), (m['倍'], m.start('倍')), (f" as {m['多']} ", None), (m['甲色'], m.start('甲色')), (' ', None), (m['物'], m.start('物')), (' as ', None), (m['乙色'], m.start('乙色')), (' ', None), (m['物'], m.start('物')), ('.', None)])
        return [(句1, []), (句2, [])]
    return []
_每個省了 = re.compile('^(?P<每>Each)(?: one)?(?: of them)?(?P<後> (?P<動>[a-z]+) .*\\d.*\\.)$')

def 每個省了誰(句: str, 帳) -> list:
    import 接基本行
    import 螺旋語 as 語
    m = _每個省了.match(句)
    if not m or not any((int(d['位']) == m.start('動') for d in 語.取欄(接基本行.基本行(句), '動'))):
        return []
    from 整理_每人做的 import 說了幾個
    幾個的 = [(int(號[1:].split('.')[0]), 名, int(幾)) for 號, 名, 幾 in 說了幾個(帳.事實, 帳.提過) if 幾.isdigit() and int(幾) > 0]
    末 = max((n for n, _, _ in 幾個的), default=None)
    候 = {h for n, h, _ in 幾個的 if n == 末}
    if len(候) != 1 or max((幾 for n, _, 幾 in 幾個的 if n == 末)) < 2:
        return []
    名 = 候.pop().split(' of ')[0].split()[-1]
    return [(段([(m['每'], 0), (' ' + (詞形.幹(名) or 名), None), (m['後'], m.start('後'))]), [])]

def 幾個什麼樣的(句: str, 帳) -> list:
    m = _幾個什麼樣的.match(句)
    源 = [w for d in 帳.行們 for w in re.findall('\\(文 物@\\d+ "([^"]+)"\\)', d)]
    if not m or len({_單(w.split()[-1]) for w in 源}) != 1:
        return []
    return [(段([(m['前'], 0), (' ', None), (源[-1].split()[-1], None), (m['後'], m.start('後')), ('.', None)]), [])]
_被運走 = re.compile('^(?P<前>(?:.*, )?\\d+ (?:[a-z]+ ){1,3}(?:are|were|is|was|have been) (?P<動>[a-z]+))\\.$')

def 被運走沒說去哪(句: str) -> list:
    import 拆兩句
    import 文法部件
    from 概念 import 動作
    m = _被運走.match(句)
    原 = m and (詞形.動詞原形(m['動']) or m['動'])
    return 拆兩句.寫(句, [m.span('前'), ' out']) if m and 動作.看(原).哪種 == '移動' and (文法部件.動向(原) == '看情況') else []
_幾箱每箱幾個 = re.compile(f"^(?P<前>(?:An?|The) [a-z]+(?: [a-z]+)? (?:has|had|contains|contained|holds|held|stores|stored) (?:\\d+|[a-z]+) (?P<箱>[a-z]+)) (?:of|with|containing|holding) (?P<幾>\\d+|[a-z]+) (?P<物>[a-z]+(?: [a-z]+)?) {字式('每一個')}\\.$")

def 幾箱每箱幾個(句: str) -> list:
    import 拆兩句
    import 讀者寫行
    m = _幾箱每箱幾個.match(句)
    if not m or not 讀者寫行.數們(m['幾']) or len(讀者寫行.數們(m['前'])) != 1 or (_單(m['箱']) == m['箱']):
        return []
    return 拆兩句.寫(句, [m.span('前')], ['Each ' + _單(m['箱']) + ' has ', m.span('幾'), ' ', m.span('物')])
_每幾個一組賣 = re.compile(f"^(?P<前>.*? (?P<錢>\\$\\d[\\d.,]*|(?:\\d[\\d.,]*|[a-z]+) [a-z]+)) (?:for )?{字式('每一個')} (?P<後>(?:\\d+|[a-z]+) [a-z]+s)\\.$|^(?i:{字式('每一個')}) (?P<群>(?:\\d+|[a-z]+) [a-z ]+? [a-z]+ (?P<錢二>\\$\\d[\\d.,]*|(?:\\d[\\d.,]*|[a-z]+) [a-z]+)\\b.*)\\.$")

def 每幾個一組賣(句: str) -> list:
    import 拆兩句
    import 讀者寫行
    import 文法部件
    m = _每幾個一組賣.match(句)
    if not m:
        return []
    if not (數 := 讀者寫行.數們(m['後'] or m['群'])) or 數[0].位 != 0 or (not str(數[0].值).isdigit()) or (int(數[0].值) < 2):
        return []
    if m['群']:

        def 是金額(項):
            後 = m['群'][項.位 + len(項.字):].split()
            return 項.值 is not None and (項.字.startswith(chr(36)) or (後 and 文法部件.主型(_單(後[0].rstrip(',.'))) == '錢'))
        金額 = next((項 for 項 in 數[1:] if 項.值 is not None), None)
        if not 金額 or not 是金額(金額):
            return []
    elif not m['錢'].startswith(chr(36)) and 文法部件.主型(_單(m['錢'].split()[-1])) != '錢':
        return []
    if m['群'] and (後面 := m['群'][len(數[0].字):].split()) and (文法部件.主型(_單(後面[0])) == '時間'):
        return []
    return 拆兩句.寫(句, [m.span('前'), ' per ', m.span('後')] if m['後'] else [m.span('群')])
_那幾個每個 = re.compile(f"^Of (?:the|these|those|his|her|their) (?P<幾>\\d+|[a-z]+) (?P<群>[a-z]+), (?P<後>{字式('每一個')} (?:one |of them )?(?P<一>[a-z]+) .*)\\.$")

def 那幾個每一個(句: str) -> list:
    import 拆兩句
    import 讀者寫行
    m = _那幾個每個.match(句)
    if not m or not 讀者寫行.數們(m['幾']) or _單(m['群']) != _單(m['一']):
        return []
    return 拆兩句.寫(句, ['There are ', m.span('幾'), ' ', m.span('群')], [m.span('後')])
_兩個快慢 = re.compile(f"^(?P<頭>(?:Two|2|The two) [a-z]+ .*?\\b(?:directions?|routes?|roads?|way|paths?|side by side)\\b[^\\d]*?)(?P<先> for (?:\\d+|[a-z]+) [a-z]+)? at (?P<甲>\\d+(?:\\.\\d+)?|[a-z]+)(?: (?P<位一>[a-z]+ (?:{字式('每一個')}|an?) [a-z]+))? and (?P<乙>\\d+(?:\\.\\d+)?|[a-z]+) (?P<位>[a-z]+ (?:{字式('每一個')}|an?) [a-z]+)(?P<久> for (?:\\d+|[a-z]+) [a-z]+)?\\.$")

def 兩個各自的快慢(句: str) -> list:
    import 拆兩句
    import 讀者寫行
    import 文法部件
    m = _兩個快慢.match(句)
    if not m or (m['先'] and m['久']) or ((m['先'] or m['久']) and 文法部件.主型(_單((m['先'] or m['久']).split()[-1])) != '時間') or (not all((讀者寫行.數們(m[k]) for k in ('甲', '乙')))) or (m['位一'] and m['位一'] != m['位']):
        return []
    from 概念.來回 import 是長度
    距離, _, 時間 = m['位'].split()
    if not 是長度(_單(距離)) or 文法部件.主型(_單(時間)) != '時間':
        return []
    return 拆兩句.寫(句, [m.span('頭')], ['One travels at ', m.span('甲'), ' ', m.span('位')], ['The other travels at ', m.span('乙'), ' ', m.span('位')], *([['They travel', m.span('久' if m['久'] else '先')]] if m['久'] or m['先'] else []))
_加入他們 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:more |new |other )?[a-z]+) (?P<動>joins?|joined) (?:them|in|the (?:others?|rest|fun|group|game|party|play))\\.$')
_走去做 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:of the |of them )?[a-z]*) (?P<動>[a-z]+(?: off| inside| outside)?) to (?P<做>[a-z]+)(?P<後>[^\\d]*)\\.$')
_來做 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:more |new |other )?[a-z]+) (?P<動>come|came|come over|came over) to (?P<做>[a-z]+)(?P<後>[^\\d]*)\\.$')
_走回 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:of the |of them )?[a-z]*) (?P<動>go|went|walk|walked|return|returned|head|headed|run|ran) (?:back )?to (?P<處>the|their|its|his|her) (?P<哪>[a-z]+(?: [a-z]+)?)\\.$')
_走了 = (' leave', ' left')

def 走掉加進來(句: str) -> list:
    from 文法部件 import 型別
    from 移轉字 import 字
    if (m := _加入他們.match(句)):
        return [(段([(m['前'], 0), (' came' if m['動'] == 'joined' else ' come', m.start('動') - 1), ('.', None)]), [])]
    for 式, 現, 過 in ((_走去做, *_走了), (_來做, ' come', ' came')):
        if (m := 式.match(句)) and (現 == ' come' or 詞形.動詞原形(m['動'].split()[0]) in {*字['走去'], 'leave'}) and (m['做'] not in ('the', 'a', 'an', 'their', 'his', 'her', 'its', 'my', 'another')) and (詞形.動詞原形(m['做']) == m['做'] or '動作' in 型別(m['做'])) and (not {*型別(m['做'])} & {'地方', '時間'}):
            return [(段([(m['前'], 0), (過 if 詞形.動詞原形(m['動'].split()[0]) != m['動'].split()[0] else 現, m.start('動') - 1), ('.', None)]), [])]
    if (m := _走回.match(句)) and ' back to ' in 句[m.start('動'):] + ' ':
        return [(段([(m['前'], 0), (' went to ' if 詞形.動詞原形(m['動']) != m['動'] else ' go to ', m.start('動') - 1), (m['處'], m.start('處')), (' ', None), (m['哪'], m.start('哪')), ('.', None)]), [])]
    return []
_問還在 = re.compile('How many (?P<物>[a-z]+(?: [a-z]+)?) are (?:(?P<還>still) )?(?:(?P<做>[a-z]+ing)(?P<處>(?: (?:in|on|at) the [a-z]+)?)|(?P<處二>(?:in|inside|on|at) the [a-z]+(?: [a-z]+)?))(?P<尾> now)?\\?')

def 問還在的有幾個(題: str) -> str:
    頭 = re.match('(?s)(.*?)([^.?!]*\\?)\\s*$', 題.strip())
    m = 頭 and _問還在.fullmatch(頭[2].strip())
    if not m or not (m['還'] or (m['尾'] and m['做'])):
        return 題
    前 = 頭[1].strip()
    if not m['做']:
        return f"{前} How many {m['物']} are {m['處二']} now?"
    說過 = re.compile(f"\\b(?P<有>There (?:are|were) \\d+ {re.escape(m['物'])}) {m['做']}(?P<處>[^.]*)\\.")
    if not (有 := 說過.search(前)) or re.search(f'\\d+ (?:of the |of them |more )?[a-z]* ?(?:are|were|start|started|begin|began) ', 前[有.end():]):
        return 題
    前 = f"{前[:有.start()]}{有['有']}{有['處']}.{前[有.end():]}"
    return f"{前} How many {m['物']} are there now?"
_果因 = re.compile('^(?P<果>(?P<主>[A-Z][a-z]+) (?P<動>[a-z]+) [^,]*\\d[^,]*?),? (?:because|since) (?P<因主>[A-Za-z]+) (?P<因>[a-z]+ [^,]*\\d[^,]*|[^,]*\\d[^,]*)\\.$')

def 先因後果(句: str) -> list:
    from 讀者寫行 import 字表
    m = _果因.match(句)
    if not m or not 詞形.查動詞(m['因'].split()[0]) or (not 詞形.查動詞(m['動'])):
        return []
    有 = 詞形.動詞原形(m['動']) == 'have'
    因主 = m['主'] if 字表()['代名詞'].get(m['因主'].lower(), {}).get('性別') else m['因主'][0].upper() + m['因主'][1:]
    果 = 段([('Now ', None), (m['果'], 0), ('.', None)]) if 有 and 詞形.動詞原形(m['動']) != m['動'] and (' now' not in m['果']) and (m['動'] != 'had') else 段([(m['果'], 0), ('.', None)])
    return [(段([(因主, m.start('因主')), (' ', None), (m['因'], m.start('因')), ('.', None)]), [('主', m['主'], 0)] if 因主 == m['主'] else []), (果, [])]

def 因果排好(題: str) -> str:
    import 題文正規
    if not re.search('\\b(?:because|since) ', 題):
        return 題
    return ' '.join((' '.join((str(x) for x, _ in 先因後果(句))) or 句 for 句 in 題文正規.切句(題)))
_裝滿幾個 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?(?:[Tt]he )?[A-Za-z]+) (?P<動>packs|packed|pack|loads|loaded|stuffs|stuffed) (?P<幾>\\d+ [a-z]+) with (?P<裝>\\d+ [a-z]+(?: [a-z]+)? (?P<每>[a-z]+))\\.$')

def 裝滿幾個(句: str) -> list:
    from 基本.查 import 用處的字
    m = _裝滿幾個.match(句)
    if not m or m['每'] not in 用處的字('每一個'):
        return []
    換 = 'filled' if m['動'].endswith('ed') else 'fills' if m['動'].endswith('s') else 'fill'
    return [(段([(m['前'], 0), (' ', None), (換, m.start('動')), (' ', None), (m['幾'], m.start('幾')), (' with ', None), (m['裝'], m.start('裝')), ('.', None)]), [])]
_一袋多重 = re.compile('\\b(?P<幾>an?|the|one|two|three|four|five|six|seven|eight|nine|ten|\\d+) (?P<多>\\d+(?:\\.\\d+)?)-(?P<單>[a-z]+) (?P<袋>[a-z]+) of (?P<物>[a-z]+)\\b')
_每袋 = re.compile(f"\\b(?P<幾>two|three|four|five|six|seven|eight|nine|ten|\\d+) (?P<們>(?P<袋>[a-z]+?)e?s) of (?P<物>[a-z]+)\\. (?i:{字式('每一個')}) (?P=袋) (?:weighs|weighed|holds|held|contains|contained|has|had) (?P<多>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+?)s?(?: of (?P=物))?\\. ")

def _每袋多重(題: str) -> str:
    m = _每袋.search(題)
    if not m or m['物'] in (m['單'], m['單'] + 's') or re.search(f"\\b(?:{字式('每一個')})\\b", 題[m.end():]) or (not re.search(f"\\b\\d+(?:\\.\\d+)? {m['單']}s?\\b", 題[m.end():])) or (not re.search(f"How many {m['單']}s\\b[^.?]*\\?\\s*$", 題)):
        return 題
    return f"{題[:m.start()]}{m['幾']} {m['多']}-{m['單']} {m['們']} of {m['物']}. {題[m.end():]}"

def 一袋多重換成多少(題: str) -> str:
    import 數詞
    import 題文正規
    題 = _每袋多重(題)
    們 = list(_一袋多重.finditer(題))
    if not 們:
        return 題
    問 = 題文正規.切句(題)[-1].lower()
    換 = 題
    for m in reversed(們):
        單複 = m['單'] + 's'
        if 單複 not in re.findall('[a-z]+', 問) or len(re.findall(f"\\b{re.escape(詞形.幹(m['袋']) or m['袋'])}(?:s|es)?\\b", 題)) > sum(((詞形.幹(x['袋']) or x['袋']) == (詞形.幹(m['袋']) or m['袋']) for x in 們)):
            return 題
        字 = m['幾'].lower()
        幾 = int(字) if 字.isdigit() else 1 if 字 in ('a', 'an', 'the') else 數詞.個[字]
        from fractions import Fraction
        共 = Fraction(m['多']) * 幾
        前 = re.sub('\\bopen(?:s|(ed))? $', lambda k: 'had ' if k[1] else 'has ', 換[:m.start()])
        換 = f"{前}{(共 if 共.denominator == 1 else float(共))} {單複} of {m['物']}{換[m.end():]}"
    if len({m['物'] for m in 們}) == 1:
        換 = re.sub(f"(How many {們[0]['單']}s)(?= (?:are|is|does|do|did|has|have)\\b)(?=[^.?]*\\?\\s*$)", f"\\1 of {們[0]['物']}", 換)
    return 換

def 上半場(題: str) -> str:
    return re.sub('\\b(in the (?:first|second)) half(?=[.,?!]| and\\b| [a-z]+ in the )', '\\1 game', 題)
_問每一個 = re.compile('(?i)^how (?:many|much) .*\\beach (?P<底>[a-z]+)\\b[^?]*\\?$')

def 時候放後面(句: str) -> list:
    import 補省略
    頭, 點, 尾 = 句.partition(', ')
    m = re.fullmatch('(\\d+ [a-z]+ (?:are|were) [a-z]+)\\.', 尾)
    if not 點 or not m or (not 補省略._說哪一次([w.lower() if w.lower() in ('last', 'this', 'on', 'in', 'yesterday', 'today') else w for w in 頭.split()])) or re.search('\\d', 頭):
        return []
    起 = len(頭) + 2
    return [(段([(m[1], 起), (' ', None), (頭[0].lower() + 頭[1:], 0), ('.', len(句) - 1)]), [])]
_同時做 = re.compile('(?P<甲>\\d+ (?P<物>[a-z]+(?: [a-z]+)?) [^,\\d]+?) and (?P<乙>\\d+ (?P=物) [^,\\d]+?)(?P<時> (?:in|on|at|during|last|this|yesterday|today)\\b[^,\\d]*)\\.')
_又一些 = re.compile('(?P<頭>[^\\d]+ )(?P<先>(?:\\d+ [a-z]+(?: [a-z]+)?? (?:in|on|at) [^,\\d]+?(?:, and |, | and ))*)(?P<數>\\d+) (?P<物>[a-z]+(?: [a-z]+)??)(?P<時> (?:in|on|at) [^,\\d]+?),? and (?P<少>some|a few|several|many) more(?: (?P=物))?(?P<時二> (?:in|on|at) [^,\\d]+)\\.')

def _是什麼時候(句: str, 起們: list) -> bool:
    import 接基本行
    行 = 接基本行.基本行(句)
    詞, 時 = ({d['號']: int(d['位']) for d in 語.取欄(行, '詞')}, {d['誰'] for d in 語.取欄(行, '角') if d['角色'] == '時'})
    位 = sorted((詞[h] for h in 時 if h in 詞))
    return len(位) == len(起們) and all((a < b for a, b in zip(起們, 位))) and all((b < a for a, b in zip(起們[1:], 位)))

def 同一個時候(句: str) -> list:
    m = _同時做.fullmatch(句)
    if not m or not _是什麼時候(句, [m.start('時')]):
        return []
    return [(段([(m[k], m.start(k)), (m['時'], m.start('時') if k == '乙' else None), ('.', None)]), []) for k in ('甲', '乙')]

def 後來又一些(句: str) -> list:
    m = _又一些.fullmatch(句)
    if not m:
        return []
    件們 = [*re.finditer('\\d+ (?P<物>[a-z]+(?: [a-z]+)??)(?P<時> (?:in|on|at) [^,\\d]+?)(?=, and \\d|, \\d| and \\d|$)', 句[:m.end('時')])]
    if {件['物'] for 件 in 件們} != {m['物']} or not _是什麼時候(句, [*(件.start('時') for 件 in 件們), m.start('時二')]):
        return []
    前 = [(段([(m['頭'], 0), (件[0], 件.start()), ('.', None)]), []) for 件 in 件們]
    return [*前, (段([(m['頭'], 0), ('some' if m['少'] == 'a few' else m['少'], m.start('少')), (' ', None), (m['物'], None), (m['時二'], m.start('時二')), ('.', None)]), [('物', m['物'], m.start('物'))])]

def 冒號後面各一份(句: str) -> list:
    from 基本 import 分筆
    return [(段, []) for 段 in 分筆.冒號清單(句)] if ': ' in 句 else []

def 每人一樣多(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not _問每一個.match(問) or any(('equal' in x or 'same' in x for x in 身)):
        return 題
    for i, 句 in enumerate(身):
        if not re.search('\\b(?:shared?|split|divided?)\\b', 句):
            continue
        行 = 接基本行.基本行(句)
        詞, 動們 = ({d['號']: d for d in 語.取欄(行, '詞')}, [d for d in 語.取欄(行, '動') if d['原形'] in ('share', 'split', 'divide')])
        角們 = 語.取欄(行, '角')
        人 = [r for r in 角們 if 動們 and r['號'] == 動們[0]['號'] and (r['角色'] == '主') and (詞.get(r['誰'], {}).get('型別') == '人') and (詞[r['誰']]['單複'] == '多')]
        if len(語.取欄(行, '動')) != 1 or len(人) != 1 or (not any((n['跟'] == 人[0]['誰'] and n['值'].isdigit() for n in 語.取欄(行, '數')))) or any((r['依據'] == 'with' for r in 角們)):
            continue
        一個 = 詞形.單(詞[人[0]['誰']]['原字'].lower()) or 詞[人[0]['誰']]['原字'].lower()
        每字 = {*查.用處的字('每一個'), 'a'}
        if any((w.lower() not in 每字 for x in 身 if x != 句 for w in re.findall(f'(?i)\\b([a-z]+) {一個}\\b.*\\d', x))):
            return 題
        末 = int(動們[0]['位']) + len(動們[0]['原字']) if 人[0]['依據'] == 'by' else len(句.rstrip('.'))
        身[i] = f'{句[:末]} equally{句[末:]}'
        return ' '.join([*身, 問])
    return 題

def 排成幾排(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not (m := _問每一個.match(問)) or not any(('equal ' in x for x in 身)):
        return 題

    def 看(句):
        行 = 接基本行.基本行(句)
        return ({d['號']: d for d in 語.取欄(行, '詞')}, {d['跟']: d['值'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個'}, 行)
    詞, 數, _ = 看(問)
    問的 = next((詞[k]['原形'] for k, v in 數.items() if v == 'x' and k in 詞), '')
    for i, 句 in enumerate(身):
        詞, 數, 行 = 看(句)
        份 = next((d for d in 語.取欄(行, '修') if d['修'] == 'equal' and 詞.get(d['號'], {}).get('原形') == (詞形.幹(m['底']) or m['底']) and 數.get(d['號'], '').isdigit()), None)
        群 = [k for k, d in 詞.items() if d['原形'] == 問的]
        if not 份 or len(語.取欄(行, '動')) != 1 or len(數) > 2 or (len(群) + len(語.取欄(行, '代')) != 1):
            continue
        整 = f"{數[群[0]]} {詞[群[0]]['原字']}" if 群 and 群[0] in 數 else ''
        if not 整 and i:
            前詞, 前數, _ = 看(身[i - 1])
            們 = [(v, 前詞[k]['原字']) for k, v in 前數.items() if k in 前詞 and v.isdigit() and (前詞[k]['單複'] == '多')]
            整 = f'The {們[0][0]} {們[0][1]}' if len(們) == 1 and 前詞 and any((d['原形'] == 問的 and d['原字'] == 們[0][1] for d in 前詞.values())) else ''
        if 整:
            身[i] = f"{整} are divided into {數[份['號']]} equal {詞[份['號']]['原字']}."
            return ' '.join([*身, 問])
    return 題

def _比誰() -> str:
    from 概念 import 比較
    return 比較.字表()['標準'][0]

@lru_cache(1)
def _一個數() -> str:
    import 數詞
    return f"(?:\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?|(?i:{'|'.join(sorted(數詞.整數詞(), key=len, reverse=True))})(?:-[a-z]+)?)"

@lru_cache(1)
def _那是式():
    import 數詞
    from 概念 import 價錢
    比誰 = _比誰()
    n = f"(?:\\$ ?\\d[\\d,.]*|\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?|{'|'.join(sorted(數詞.整數詞(), key=len, reverse=True))})"
    倍 = f"(?:{n} times|{'|'.join(sorted(數詞.倍數詞, key=len, reverse=True))}|(?:one|a)[- ](?:{'|'.join(數詞.分母值)}))"
    量名 = '|'.join(['number', 'amount', 'age', 'length', 'weight', 'height', *(w for w in 價錢.字表()['價名'] if w.isascii())])
    多少, 稱 = (字式('比多少'), '(?:(?:Mr|Mrs|Ms|Dr)\\. )?')
    接 = '(?:, (?:which|and that|and this|that) (?:is|was|are|were|makes|made)(?: exactly| just)?|,(?: or)?)'
    差的 = f'(?:exactly |just )?(?P<差>{n})(?P<差物>(?: (?!{多少}\\b)[a-z]+(?: of (?!{多少}\\b)[a-z]+)?)?) (?P<比>{多少}|greater|[a-z]+er)(?P<比物>(?: (?!{比誰}\\b)[a-z]+){{0,3}}) {比誰} (?P<乙>{稱}[^,.]+)'
    倍的 = f"(?P<倍>{倍}) (?P<倍字>as (?:many|much|old|long|tall|heavy|high|wide|far)(?P<倍物>(?: (?!as\\b)[a-z]+){{0,3}}) as |the (?:{量名}) (?:of |that |in )?|what |(?=(?:[A-Z][a-z]+'s|his|her|their) ))(?P<倍乙>{稱}[^,.]+)"
    停 = f"(?:in|on|at|from|for|of|to|with|and|or|this|last|yesterday|today|a|an|{比誰}|{字式('每一個')})"
    前 = f'(?P<前>{稱}[A-Z][^.?!;]*? )(?P<量>{n})(?P<物>(?: (?!{停}\\b)[a-z]+){{0,3}}(?:(?<=[a-z]) of [a-z]+)?)(?P<尾>(?: (?:in|on|at|this|last|yesterday|today|from)\\b[^,.;]*)?)'
    return (re.compile(f'^{前}{接} (?:{差的}|{倍的})\\.$'), re.compile(f'^{前}\\.$'), re.compile(f'^(?:That|This) (?:is|was) (?:{差的}|{倍的})\\.$'), re.compile(f"(?i)\\b(?:if|{多少}|{比誰}|{字式('每一個')}|{字式('合起來')})\\b"))

def _數在最前(句: str) -> list:
    多少, 比誰 = (字式('比多少'), _比誰())
    m = re.match(f'(?P<量>{_一個數()}) (?P<物>[a-z]+(?: [a-z]+)??) (?P<做>(?P<是>are|were|is|was)(?: [a-z]+)?) (?P<介>in|on|at|by|along) (?P<甲>[^,]+?),(?: (?:which|and that) (?:is|was|are|were))? (?P<差>{_一個數()}) (?P<比>{多少}) {比誰} (?:(?P=做) )?(?P=介) (?P<乙>[^,]+)\\.$', 句)
    if not m or (not m['量'][:1].isdigit() and (not m['量'][:1].isupper())):
        return []
    import 接基本行
    只在 = m['做'] == m['是'] or (m['是'] in ('are', 'is') and '放' in {d['類'] for d in 語.取欄(接基本行.基本行(f"{m['量']} {m['物']} {m['做']} {m['介']} {m['甲']}."), '類')})
    後 = f"{m['介']} {m['甲']} {比誰} {m['介']} {m['乙']}."
    return [f"{m['量']} {m['物']} {(m['是'] if 只在 else m['做'])} {m['介']} {m['甲']}.", f"There {m['是']} {m['差']} {m['比']} {m['物']} {後}" if 只在 else f"{m['差'][0].upper() + m['差'][1:]} {m['比']} {m['物']} {m['做']} {後}"]
_幾個之中 = re.compile('(?:Among|Of) (?P<群>(?:the )?(?P<幾>[a-z]+|\\d+) (?P<物>[a-z]+(?: [a-z]+){0,2})), (?P<後>[A-Z][a-z]+ .+)')

def 幾個之中(句: str) -> list:
    import 拆兩句
    import 數
    if 句.endswith('?') or not (m := _幾個之中.fullmatch(句)) or (not 數.吃數(m['幾'])) or 數.吃數(m['後'].split()[0].lower()):
        return []
    前, 後 = 拆兩句.寫(句, ['There are ', m.span('幾'), ' ', m.span('物'), '.'], [(m.start('後'), len(句))])
    return [(前[0], [*前[1], ('就是有幾個', m['幾'], m.start('幾'))]), 後]

def 那是幾多(題: str) -> str:
    import 題文正規
    整, 只前, 那, 別拆 = _那是式()
    句們, 出 = (題文正規.切句(題), [])
    for i, s in enumerate(句們):
        if (省 := _數在最前(s)):
            出 += 省
            continue
        m = d = 整.match(s) if not s.endswith('?') else None
        if m is None and 出 and (d := 那.match(s)):
            m = 只前.match(出[-1])
        if not m or not d or re.search('\\d', m['前']) or 別拆.search(m['前'] + m['物'] + m['尾']):
            出.append(s)
            continue
        if d is m and '這次說的｜跟成本比｜' in __import__('概念.漲跌', fromlist=['讀']).讀(s):
            出.append(s)
            continue
        物 = m['物'].strip()
        形 = 物.split()[-1] if 物.split()[-1:] and 物.split()[-1] in ('old', 'long', 'tall', 'high', 'wide', 'deep', 'heavy', 'away') else ''
        if d['差'] and d is m and 形 and __import__('概念.形狀的說法', fromlist=['拆']).拆(s):
            出.append(s)
            continue
        if d['差']:
            乙 = re.sub('^the number of ', '', d['乙'])
            if 乙 != d['乙'] and (loc := re.search(' (?:in|on|at) (?:the|this|that) (?P<器>[a-z]+(?: [a-z]+)?)$', 乙)) and re.search(f"\\b{re.escape(loc['器'])}\\b", m['前'], re.I):
                乙 = 乙[:loc.start()]
            if d['比'] == 'greater' or d['比'] in 查.用處的字('比多少'):
                比 = 'more' if d['比'] == 'greater' else d['比']
                說 = f"{d['差']}{d['差物']} {比}" if d['差物'] or (d['比物'] and (not 物)) or '$' in d['差'] else f"{d['差']} {比}{(d['比物'] or ' ' + 物 if 物 else d['比物'])}"
                說 += d['比物'] or (' ' + 物 if 物 and (not 形) and (d['差物'].strip() == 'percent') else '') if d['差物'] else ''
            else:
                說 = f"{d['差']}{d['差物'] or (' ' + 物.split()[0] if 形 and len(物.split()) > 1 else '')} {d['比']}"
            比誰 = f' {_比誰()} {乙}'
        else:
            字, 乙 = (d['倍字'], d['倍乙'])
            if 字.startswith('as ') and (not d['倍物']) and 物 and (not 形) and (字.split()[1] in ('many', 'much')):
                字 = f'as {字.split()[1]} {物} as '
            說, 比誰 = (d['倍'], f' {字}{乙}')
            if (分 := re.fullmatch('(as (?:many|much) .+) as ', 字)):
                說, 比誰 = (f"{d['倍']} {分[1]}", f' as {乙}')
        尾 = m['尾']
        新 = f"{m['前']}{說}{比誰}{尾}" if re.match(' (?:in|at|from) (?:the|a|his|her) ', 尾) and re.match('There ', m['前']) else f"{m['前']}{說}{尾}{比誰}"
        新 = re.sub('^(An? |(?:(?:This|Last) [a-z]+|Today|Yesterday|(?:On|In|During) (?:the )?[A-Za-z]+),? an? )', lambda k: re.sub('(?i)\\ban? $', 'the ', k[1]) if ' ' in k[1].strip() else 'The ', 新)
        if d['差'] and (re.search('\\b(?:' + 字式('錢的單位') + ')\\b', d['差物'] + ' ' + 物) or '$' in d['差']):
            新 = re.sub('\\bsells for\\b', 'costs', re.sub('\\bsold for\\b', 'cost', 新))
        甲 = f"{m['前']}{m['量']}{m['物']}{尾}."
        if d is m:
            出.append(甲)
        出.append(re.sub('\\s+', ' ', 新).strip() + '.')
    return ' '.join(出) if 出 != 句們 else 題
_幾公升的 = re.compile('(?P<前>\\d+(?:[./]\\d+)? (?P<單>[a-z]+) of )(?P<誰>[a-z]+) (?P<物>[a-z]+)\\b')

def 他的那幾公升(題: str) -> str:
    import 換成問的單位
    import 題文正規
    from 補空格 import 是人名, _性別
    from 基本.查 import 動作是
    from 讀者寫行 import 字表
    代 = 字表()['代名詞']
    if not any((m['誰'] in 代 for m in _幾公升的.finditer(題))):
        return 題
    出, 有, 前 = ([], set(), '')
    for 句 in 題文正規.切句(題):
        頭 = 句.split()[0]
        誰 = 前 if 頭.lower() in 代 else 頭

        def 換(m):
            性 = 代.get(m['誰'], {}).get('性別')
            if m['誰'] not in 代:
                return m[0]
            單 = 詞形.幹(m['單']) or m['單']
            if (誰, 單, m['物']) in 有 and _是主詞(句):
                return f"{m['前']}{m['物']}"
            主們 = [x for x, 甲, 物 in 有 if (甲, 物) == (單, m['物'])]
            if len(主們) == 1 and 性 and (_性別(主們[0]) == 性) and (not _是主詞(句) or _性別(誰) not in (None, 性)) and (句[m.end():m.end() + 1] in (' ', '.')):
                return f"{m['前']}{m['物']} from {主們[0]}"
            return m[0]
        句 = _幾公升的.sub(換, 句)
        if (m := re.match('([A-Z][a-z]+) (?P<動>[a-z]+) [\\d./ ]+ ?(?P<單>[a-z]+) of (?P<物>[a-z]+)\\b', 句)) and ((原 := 詞形.動詞原形(m['動'])) in ('have', 'make') or 原 in 動作是('買')) and 換成問的單位.單和質(f"{m['單']} of {m['物']}")[0]:
            有.add((誰, 詞形.幹(m['單']) or m['單'], m['物']))
        前 = 頭 if 是人名(頭) else 前
        出.append(句)
    return ' '.join(出)

def _是主詞(句: str) -> bool:
    字 = 句.split()
    return len(字) > 1 and bool(詞形.查動詞(字[1]))
_有一些 = re.compile('\\b(?P<誰>[A-Z][a-z]+) (?:has|had) (?:some|a number of|an unknown number of|\\d+) (?:(?P<種>[a-z]+) )?(?P<物>[a-z]+s)\\b(?= |\\.)')
_問原來 = re.compile('^[A-Z][a-z]+(?: is| was)? the (?:original|initial|starting) number of (?P<物>[a-z]+)[.?]$')

def 原來那些(題: str) -> str:
    import 題文正規
    from 基本.查 import 用處的字
    from 讀者寫行 import 字表
    if not (有 := _有一些.search(題)):
        return 題
    物, 種 = (有['物'], 有['種'])
    if 種 and ' original number' in 題 and (題.count(f'{種} {物}') == 1):
        題 = 題.replace(f'{種} {物}', 物)
    *前, 問 = 題文正規.切句(題)
    前 = [re.sub('\\bthe original number(?: of [a-z]+)?(?=[ .,])', f'the original {物}', 句) for 句 in 前]
    if (m := _問原來.match(問)) and m['物'] == 物:
        問 = f"How many {物} did {有['誰']} have at first?"
    做, 字們 = (字表()['做完就少一件'], re.findall('[a-z]+', 問.lower()))
    問剩 = {*字表()['問法的字']['剩下'], *用處的字('一開始'), 'first', 'beginning', 'start'} & {*字們}
    if 物 in 做['物'] and 物 in 字們 and 問剩 and (not any((詞形.動詞原形(w) in 做['動'] for w in 字們))):

        def 換(k):
            if 詞形.動詞原形(k['動']) not in 做['動']:
                return k[0]
            return 'uses' if k['動'].endswith('s') else 'used' if k['動'].endswith('ed') else 'use'
        前 = [re.sub(f'\\b(?P<動>[a-z]+)(?= (?:\\d+(?:/\\d+)?|half|[a-z]+-[a-z]+) (?:of [a-z]+ )?(?:[a-z]+ )?{物}\\b)', 換, 句) for 句 in 前]
    return ' '.join([*前, 問])
_讀了幾成 = re.compile('\\b(?:read|finished)(?: reading)? (?:\\d+/\\d+|half|\\d+%|\\d+ percent) of (?:it\\b|[a-z]+ (?P<本>[a-z]+)\\b)')
_問幾頁 = re.compile('^(?P<前>How many pages (?:has|have|did|does) [A-Za-z]+(?: [a-z]+)?) (?P<動>[a-z]+)\\?$')

def 讀到幾頁(題: str) -> str:
    import 題文正規
    from 讀者寫行 import 字表
    本們, 做, 剩 = ({*字表()['一頁一頁讀的']}, 字表()['做完就少一件']['動'], 字表()['問法的字']['剩下'])
    if ' pages' not in 題 or not (m := _讀了幾成.search(題)) or (not 本們 & {*re.findall('[a-z]+', 題.lower())}) or (m['本'] and m['本'] not in 本們):
        return 題
    *前, 問 = 題文正規.切句(題)
    前 = [_讀了幾成.sub(lambda k: re.sub('\\bfinished(?: reading)?\\b', 'read', k[0]), 句) for 句 in 前]
    if (m := _問幾頁.match(問)) and 詞形.動詞原形(m['動']) in 做:
        問 = f"{m['前']} read?"
    elif re.fullmatch('How many pages (?:are|were) [a-z]+\\?', 問) and 問[:-1].split()[-1] in 剩:
        問 = f'{問[:-1]} to read?'
    return ' '.join([*前, 問])

def 原來和幾成(題: str) -> str:
    import 幾成滿的說法
    return 讀到幾頁(原來那些(他的那幾公升(幾成滿的說法.換(題))))

def 剩下來的(題: str) -> str:
    import 題文正規
    *前, 問 = 題文正規.切句(題)
    from 讀者寫行 import 字表
    說 = 字表()['剩下來的說法']
    前 = [句[m.end():] if (m := re.match(說['最後'], 句)) and {m['動'], *句.rstrip('.').split()[-1:]} & {*字表()['問法的字']['剩下'], *說['也完了']} else 句 for 句 in 前]
    題 = ' '.join([*前, 問])
    if 說['零頭'] not in 問:
        return 題
    文 = ' '.join(前)
    每 = re.search(說['每個用'], 文)
    底 = 每 and (每[1] or 每[2])
    if not 底 or not any((詞形.幹(m[2]) == 底 or m[2] == 底 for m in re.finditer('\\b(?:makes|made|make) (\\d+) ([a-z]+)', 文))):
        return 題
    return ' '.join([*前, 問.replace(說['零頭'], 說['手上'])])
_又做 = re.compile('^How many more (?P<物>[a-z]+(?: [a-z]+)?) did (?P<誰>(?:the )?[A-Za-z]+) (?P<動>[a-z]+)(?P<時>(?: [A-Za-z]+)*)\\?$')

def 又做了幾個(題: str) -> str:
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if not (m := _又做.match(問)) or {'than'} & {*題.split()}:
        return 題
    物 = re.escape(m['物'].split()[-1])
    是 = [i for i, 句 in enumerate(前) if re.search(f'\\b(?:\\d+|[a-z]+) more (?:[a-z]+ )?{物}\\b', 句) and m['時'].strip().rstrip('?') in 句 and any((詞形.動詞原形(w) == m['動'] for w in re.findall('[a-z]+', 句)))]
    if len(是) != 1:
        return 題
    前[是[0]] = re.sub('\\bmore ', '', 前[是[0]], count=1)
    return ' '.join([*前, 問.replace('How many more ', 'How many ', 1)])
