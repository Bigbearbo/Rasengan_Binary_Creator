# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名, _域 = ('時段句', '時段')
_單 = _表['單位']
_選 = lambda 詞們: '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) + ')'
_單式, _片式 = (_選(_單), _選(_表['片語']))
_長 = re.compile(f'(?i)(?P<片>\\b{_片式}\\b)|(?P<n>\\d+(?:\\.\\d+)?)[ -](?:more |additional |extra )?(?P<u>{_單式})\\b')
_停語 = re.compile(f"(?i)\\b{_選(_表['停語'])}\\b")
_裡 = re.compile(_表['裡面'])
_每 = re.compile(_表['每'])
_整 = re.compile(f"(?i)\\b(?:during|in|over|on) (?:a|an|his|her|its|their|the|one) (?:period of )?(?P<長>\\d+(?:\\.\\d+)?[ -]{_單式})(?:[ -]long)?(?: {_選(_表['整'])})?\\b")

def _子(簿):
    import 子表
    return 子表.取(簿)

def _原(w: str) -> str:
    import 共用前處理, 詞形
    w = w.lower()
    if w in ('is', 'are', 'was', 'were'):
        return 'be'
    return 詞形.動詞原形(w) or 共用前處理.原形(w)

def _人名(w: str, 文: str) -> bool:
    from 句子成分 import 是人名
    return bool(是人名(w, 文))

def _段數(句: str) -> int:
    句 = re.sub('(?i)\\b(\\d+ [a-z]+) in (?:1|one) (?:hour|minute|second)\\b', '\\1', 句)
    return len(_長.findall(re.sub('(?i)(?<!half )(?<!of )\\b(?:per|an?|each|every) (?:hour|minute|second)\\b(?! and a half)', '', 句)))

def 讀(讀者, 句號: int, 句: str):
    import 每句出事實 as M
    簿 = 讀者.簿
    身 = list(getattr(讀者, '句們', []) or [])[:-1]
    if not _長.search(句) or _每.search(句):
        return None if _掛內事(讀者, 句號, 句) else '不歸'
    if sum((_段數(s) for s in 身)) < 2:
        return '不歸'
    if len(re.findall(f'(?i)\\b(?:per|an?|each|every) {_單式}\\b(?! and a half)|\\bmph\\b|\\bkm/h\\b', re.sub('(?i)\\b(?:half|quarters? of) an? hour\\b', '', ' '.join(身)))) >= 2:
        return '不歸'
    if re.search('(?i)\\d ?(?:a\\.?m|p\\.?m)\\b|\\d:\\d\\d', ' '.join(身)):
        return '不歸'
    數們 = M._數們(句)
    段們 = _拆(讀者, 句號, 句)
    if isinstance(段們, str):
        return 段們
    if not 段們:
        return '不歸'
    指 = re.match('(?i)(?:during|over|in) (?:those|these|the) (\\d+) (?:days?|sessions?|shifts?)\\b', 句)
    if 指:
        段們[0]['位'].append(指.start(1))
    用 = {p for 段 in 段們 for p in 段['位']}
    if {x[0] for x in 數們} - 用:
        return '不歸'
    表 = _子(簿)
    for 段 in 段們:
        v = 簿.新量名('段')
        簿.量名[v] = 段['值']
        表.記(_域, (段['人'], 段['活動']), 段['種'], v, 句號, 註=段['單'])
        表.記('時段名', ('段', v), '名', None, 句號, 註=段.get('名') or 段['活動'])
        for x in 數們:
            if x[0] in 段['位']:
                讀者.登記(句號, x, v, '', '', '時段' + 段['種'], f'S{句號}.段')
    return None

def _上段(讀者):
    錄 = _子(讀者.簿).查(_域)
    return 錄[-1]['實體鍵'] if 錄 else (None, None)

def _段名(表, r) -> str:
    return (表.末('時段名', ('段', r['量號']), '名') or {}).get('註') or r['實體鍵'][1] or ''

def _掛內事(讀者, 句號: int, 句: str) -> bool:
    import 每句出事實 as M, 詞形
    表 = _子(讀者.簿)
    錄 = [r for r in 表.查(_域) if r['屬性'] != '整']
    if not 錄:
        return False
    m = re.match('(?i)^(?:during|within|throughout) (?:the|his|her|its|their|this|that) (?P<ev>[a-z]+)\\b', 句.strip())
    if not m:
        m = re.match('(?i)^while (?P<ev>[a-z]+ing)\\b', 句.strip())
    if not m:
        return False
    ev = _原(m['ev'])
    中 = [r for r in 錄 if _段名(表, r) == ev]
    if len(中) != 1:
        return False
    seg = 中[0]
    數們 = M.數們(句)
    簿 = 讀者.簿
    for x in 數們:
        物詞 = 詞形.幹(x[5].lower()) or x[5].lower() if len(x) > 5 and x[5] else ''
        v = 簿.新量名('內事')
        簿.量名[v] = F(x[2])
        表.記('時段內事', ('段', seg['量號']), ev, v, 句號, 註=物詞)
        讀者.登記(句號, x, v, '', '', '時段內事', f'S{句號}.內事')
    if not 數們:
        表.記('時段內事', ('段', seg['量號']), ev, None, 句號, 註='')
    return True

def _拆(讀者, 句號, 句: str):
    全文 = ' '.join(讀者.句們)
    s = re.sub('(?i)^(?:then|next|after that|later|afterwards?|and then|and|first|finally)\\b,? *', lambda m: ' ' * len(m[0]), 句)
    出, 人, 動, 起 = ([], *_上段(讀者), 0)
    m0 = _整.search(s)
    匹們 = list(_長.finditer(s))
    for i, m in enumerate(匹們):
        前 = s[起:m.start()]
        後 = s[m.end():匹們[i + 1].start() if i + 1 < len(匹們) else len(s)]
        起 = m.end()
        值, 單 = (F(m['n']), _單[m['u'].lower()]) if m['n'] else (F(_表['片語'][m['片'].lower()][0]), _表['片語'][m['片'].lower()][1])
        位 = [m.start('n')] if m['n'] else [m.start() + k.start() for k in re.finditer('\\d+', m['片'])]
        項 = dict(值=值, 單=單, 位=位)
        if m0 and m0.start('長') <= m.start() < m0.end('長'):
            出.append(dict(項, 人=人, 活動='', 種='整'))
            起 = max(起, m0.end())
            continue
        連 = re.fullmatch('(?i)[,\\s]*(?:and(?: then)?|then|plus)?[,\\s]*(?:(?:for )?(?:another|an additional|an extra|a further)?)?\\s*(?:for )?', 前)
        if 連 and (i or 出 or _子(讀者.簿).查(_域)):
            if 動 is None or (出 and 出[-1]['種'] == '整'):
                return None
            出.append(dict(項, 人=人, 活動=動, 種=出[-1]['種'] if 出 else _子(讀者.簿).查(_域)[-1]['屬性']))
            continue
        日 = re.fullmatch('(?i)\\s*(?:on|in the) [a-z]+,? and (?:for )?', 前)
        if 日 and 出:
            出.append(dict(項, 人=人, 活動=動, 種='段'))
            continue
        c = re.sub('(?i)^[,\\s]*(?:on [A-Z][a-z]+day,? )?(?:(?:and|but|then|next|also|after that|finally|later|during those \\d* ?[a-z]+)[,\\s]+)*', '', 前).strip()
        c = re.sub('(?i)\\b(?:then|again|also|still|now|just) ', '', c)
        g = re.fullmatch('(?i)after (?P<v>[a-z]+ing)(?: [a-z]+)? for', c)
        if g:
            出.append(dict(項, 人='?', 活動=_原(g['v']), 種='停' if _原(g['v']) in _表['停'] else '段'))
            continue
        g = re.fullmatch('(?P<主>(?:(?:the|a|an|his|her|its|their|this|that) )?[A-Za-z]+(?: [A-Z])?)??\\s*(?P<謂>[a-z]+(?: [a-z]+){0,3}?)(?: for)?(?: (?:another|about|a total of|an additional))?', c)
        休 = re.match('(?i)\\s*(?:-?long )?(?:break|rest|nap|pause)s?\\b', 後)
        if not g and (not 休):
            return None
        主, 謂 = _分主謂(c, 全文)
        if 主 is None and 人 is None and (not 休):
            return None
        if 主 is not None:
            主 = _指誰(讀者, 主, 出, 人, 全文)
            if 主 == '不明':
                return '【規則守門】時段句：代名詞指誰不明'
            if 主 is None:
                return None
            if 出 and 出[-1]['人'] == '?':
                出[-1]['人'] = 主
            人 = 主
        頭 = _原(謂.split()[0]) if 謂 else ''
        if 頭 == 'be' and re.search('(?i)\\bfor(?: [a-z ]+)?$', c) and (not 休) and (not _停語.search(謂)):
            尾 = re.sub('(?i)^(?:is|are|was|were) | for\\b.*$', '', 謂).strip().lower()
            if 尾 not in _表['開著']:
                if _原(尾.split()[0]) in _表['停'] if 尾 else False:
                    頭 = _原(尾.split()[0])
                else:
                    return f'【規則守門】時段句：不知道 {尾 or 謂} 是在做還是停下來'
        停 = bool(休 or 頭 in _表['停'] or _停語.search(謂) or _停語.search(c))
        if not 停 and (頭 in _表['不是活動'] or not re.search('(?i)\\bfor(?: (?:another|about|a total of|an additional))?$', c)):
            return None
        if 停:
            停名 = 頭 if 頭 in _表['停'] else (m停 := re.search('(?i)\\b(break|rest|nap|pause)s?\\b', f'{謂} {後}')) and m停[1].lower() or ''
            出.append(dict(項, 人=人, 活動=動 or '', 名=停名 or 動 or '', 種='裡停' if _裡.search(句) or any((x['種'] == '整' for x in 出)) or any((r['屬性'] == '整' for r in _子(讀者.簿).查(_域))) else '停'))
            continue
        動 = 頭 if 頭 != 'be' else 'work'
        出.append(dict(項, 人=人, 活動=動, 種='段'))
    if any((x['人'] == '?' for x in 出)):
        return None
    return 出

def _分主謂(c: str, 全文: str):
    m = re.match('(?i)(?:(?:the|a|an|his|her|its|their) )(?P<主>[a-z]+(?: [a-z]+)??)(?: (?=(?:is|was|are|were)\\b| ?[a-z]+(?:s|ed|n)?\\b(?: for| a break| off)))(?P<謂>.*)$', c)
    if m:
        return (m['主'].split()[-1].lower(), m['謂'].strip())
    m = re.match('(?P<主>[A-Z][a-z]+|(?i:he|she|it|they)) (?P<謂>.+)$', c)
    if m and (m['主'].lower() in ('he', 'she', 'it', 'they') or _人名(m['主'], 全文)):
        return (m['主'], m['謂'].strip())
    if m and re.match('^[A-Z]', c) and (not _人名(m['主'], 全文)):
        return (None, c[0].lower() + c[1:])
    return (None, c)

def _指誰(讀者, 主: str, 出, 人, 全文):
    low = 主.lower()
    if low not in ('he', 'she', 'it', 'they'):
        return 主
    if low == 'it':
        return 人 or 'it'
    import 活動時長
    前文 = ' '.join(讀者.句們)
    提過 = [str(r['實體鍵'][0]) for r in _子(讀者.簿).查(_域)] + [str(x['人']) for x in 出]
    for 名們 in (提過, re.findall('\\b[A-Z][a-z]+\\b', 前文)):
        候 = [n for n in dict.fromkeys(名們) if n[:1].isupper() and _人名(n, 全文) and 活動時長._性合(n, low)]
        if len(候) > 1:
            return '不明'
        if 候:
            代 = _子(讀者.簿).末('時段代名', ('人', 候[0]), '代')
            if 代 and 代['註'] != low:
                return '不明'
            _子(讀者.簿).記('時段代名', ('人', 候[0]), '代', None, 0, 註=low)
            return 候[0]
    return 人 or 'worker'

def _問什麼(q: str):
    q = re.sub('(?i),? (?:in total|altogether|in all|total|overall)(?=\\?$)', '', q.strip())
    m = re.match(f'(?i)^(?:(?:find|calculate|determine) )?how many (?:total )?(?P<u>{_單式})(?: (?:does|did|do|is|was|has|will) (?P<主>(?:the )?[A-Za-z]+)(?P<謂>(?: [a-z]+)*))?[?.]$', q)
    if m:
        return (_單[m['u'].lower()], m['主'], (m['謂'] or '').strip())
    m = re.match(f'(?i)^(?:what (?:is|was)|find|calculate|determine) the total (?:number of (?P<u>{_單式})|(?P<u2>{_單式})|time,? in (?P<u3>{_單式}),?)(?: that)? (?P<主>(?:the )?[A-Za-z]+)(?P<謂>(?: [a-z]+)*)[?.]$', q)
    if m:
        return (_單[(m['u'] or m['u2'] or m['u3']).lower()], m['主'], m['謂'].strip())
    m = re.match(f'(?i)^how long (?:does|did|do|is|was) (?P<主>(?:the )?[A-Za-z]+)(?P<謂>(?: [a-z]+)*?),? in (?P<u>{_單式})[?.]$', q)
    return (_單[m['u'].lower()], m['主'], m['謂'].strip()) if m else None

class _接:

    def __init__(self, 讀者):
        self.讀者, self.簿 = (讀者, 讀者.簿)

    def 開(self, 前):
        v = self.簿.新量名(前)
        self.簿.量名[v] = None
        return v

    def 寫(self, *行):
        import 教材
        ID = f'段{len(self.簿.事實) + 1}'
        self.簿.事實.append((行[0], ID, self.讀者.t, *行[1:]))
        教材.註(self.簿, ID, _名)

    def 換(self, r, 單):
        import 單位換算
        if r['註'] == 單:
            return r['量號']
        w = self.開('換')
        倍 = 單位換算.倍(r['註'], 單)
        self.簿.物註[self.簿.物號(單)] = '可分'
        self.寫('比較', w, r['量號'], self.簿.物號(單), '倍', F(倍))
        return w

    def 加(self, rs, 單, 前='做'):
        總 = self.開(前)
        self.簿.物註[self.簿.物號(單)] = '可分'
        self.寫('加總', 總, [self.換(r, 單) for r in rs])
        return 總

def _做了(讀者, 單, 要=None):
    表 = _子(讀者.簿)
    錄 = [r for r in 表.查(_域)]
    段 = [r for r in 錄 if r['屬性'] == '段' and (要 is None or 要(*r['實體鍵']))]
    停, 裡停, 整 = ([r for r in 錄 if r['屬性'] == k] for k in ('停', '裡停', '整'))
    接 = _接(讀者)
    if len(整) > 1 or (整 and 段):
        return (None, '【規則守門】時段句：整段時間和一段一段的時間都說了，不知道怎麼配')
    if 整:
        做 = 接.開('做')
        接.寫('加總', 接.換(整[0], 單), [做] + [接.換(r, 單) for r in 停 + 裡停])
        return (做, None)
    if not 段:
        return (None, '不歸')
    if 停 and 停[-1]['出處句'] > max((r['出處句'] for r in 段)) and (len(段) == 1):
        return (None, '【規則守門】時段句：休息算不算在做的時間裡，題目沒說')
    if 裡停:
        大, 做 = (接.加(段, 單, '開著'), 接.開('做'))
        接.寫('加總', 大, [做] + [接.換(r, 單) for r in 裡停])
        return (做, None)
    return (接.加(段, 單), None)

def _問起迄(q: str):
    import 時間速度讀者
    q = re.sub('(?i),? (?:in total|altogether|in all|total|overall)(?=\\?$)', '', q.strip())
    import 拔問
    m = re.match(f'(?i)^(?:(?:{拔問.命令式()}) )?how many (?:total )?(?P<u>{_單式}) (?:pass|elapse|go by|are(?: there)?|were(?: there)?|is it|was it) (?:from|between) (?:the )?(?P<e1>[a-z]+) of (?:the )?(?P<a1>[a-z]+) (?:to|and) (?:the )?(?P<e2>[a-z]+) of (?:the )?(?P<a2>[a-z]+)[?.]$', q)
    if not m:
        return None
    甲端 = 時間速度讀者.端(_原(m['e1']))
    乙端 = 時間速度讀者.端(_原(m['e2']))
    if 甲端 not in ('起', '止') or 乙端 not in ('起', '止'):
        return None
    return (_單[m['u'].lower()], 甲端, _原(m['a1']), 乙端, _原(m['a2']))

def _解起迄(讀者, 問句: str):
    起迄 = _問起迄(問句)
    if not 起迄:
        return '不歸'
    簿, 表 = (讀者.簿, _子(讀者.簿))
    單, 甲端, 甲名, 乙端, 乙名 = 起迄
    錄 = [r for r in 表.查(_域) if r['屬性'] != '整']
    if not 錄:
        return '不歸'
    if any((r['屬性'] == '整' for r in 表.查(_域))):
        return '【規則守門】時段句：整段時間和一段一段的時間都說了，不知道怎麼配'
    名們 = [_段名(表, r) for r in 錄]
    甲中 = [i for i, a in enumerate(名們) if a == 甲名]
    乙中 = [i for i, a in enumerate(名們) if a == 乙名]
    if not 甲中 or not 乙中:
        return '【規則守門】時段句：前面沒說這個活動做多久'
    if len(甲中) != 1 or len(乙中) != 1:
        return '【規則守門】時段句：同一種活動做了好幾次，不知道是哪一次'
    s_idx = 甲中[0] if 甲端 == '起' else 甲中[0] + 1
    e_idx = 乙中[0] + 1 if 乙端 == '止' else 乙中[0]
    if s_idx > e_idx:
        return '【規則守門】時段句：結束比開始早，順序不對'
    接 = _接(讀者)
    if s_idx == e_idx:
        總 = 接.開('過了')
        簿.量名[總] = F(0)
        簿.問 = 總
    else:
        簿.問 = 接.加(錄[s_idx:e_idx], 單, '過了')
    if getattr(讀者, '未接', None):
        讀者.未接 -= {str(x) for f in 簿.事實 if f[0] == '率' for x in f[3:5]}
    return None
_問中 = [False]

def 讀問(讀者, 問句: str):
    因 = _讀問(讀者, 問句)
    if 因 == '不歸' and (not _問中[0]) and _子(讀者.簿).查(_域):
        return '【規則守門】時段句：記了做多久，但問句用不到，不交別人猜'
    return 因

def _讀問(讀者, 問句: str):
    if _問中[0]:
        return '不歸'
    簿, 表 = (讀者.簿, _子(讀者.簿))
    錄 = 表.查(_域)
    if not 錄:
        return '不歸'
    起迄因 = _解起迄(讀者, 問句)
    if 起迄因 != '不歸':
        return 起迄因
    m內 = re.match('(?i)^how many (?P<物>[a-z]+) .+\\bduring (?:the|his|her|its|their|this|that) (?P<ev>[a-z]+)\\??$', 問句.strip())
    if m內:
        import 詞形
        物 = 詞形.幹(m內['物'].lower()) or m內['物'].lower()
        ev = _原(m內['ev'])
        中內 = [r for r in 表.查('時段內事') if r['屬性'] == ev and r['註'] == 物 and r['量號']]
        if len(中內) == 1:
            簿.問 = 中內[0]['量號']
            return None
    問 = _問什麼(問句)
    人們 = {r['實體鍵'][0] for r in 錄}
    if 問:
        單, 主, 謂 = 問
        if re.search('(?i)\\b(?:entire|whole) (?:trip|journey|drive|ride|flight|hike|visit)\\b', 問句) and len(人們) == 1 and (not any((r['屬性'] == '整' for r in 錄))):
            簿.問 = _接(讀者).加(錄, 單)
            return None
        if 主 is None:
            if len({r['實體鍵'] for r in 錄}) != 1:
                return '【規則守門】時段句：沒說問誰做什麼'
            主 = next(iter(人們))
        主 = re.sub('(?i)^the ', '', 主)
        if 主.lower() in ('he', 'she', 'it', 'they'):
            if len(人們) != 1:
                活 = {r['實體鍵'][1] for r in 錄 if r['屬性'] == '段'}
                字 = 謂.split()
                if 主.lower() == 'they' and 字 and all((p and str(p)[0].isupper() for p in 人們)) and (活 == {_原(字[0])}) and all((r['屬性'] == '段' for r in 錄)):
                    簿.問 = _接(讀者).加(錄, 單)
                    return None
                return '【規則守門】時段句：不只一個人，不知道問誰'
            import 活動時長
            誰 = next(iter(人們))
            代 = 表.末('時段代名', ('人', 誰), '代')
            if 主.lower() in ('he', 'she') and 誰 and 誰[0].isupper() and (not 活動時長._性合(誰, 主.lower()) or (代 and 代['註'] != 主.lower())):
                return f'【規則守門】時段句：問句的 {主} 不是 {誰}'
            主 = 誰
        if 主 not in 人們 and 主.lower() not in {str(p).lower() for p in 人們}:
            if len(人們) == 1 and next(iter(人們)) in ('it', 'worker', None):
                主 = next(iter(人們))
            else:
                return '【規則守門】時段句：前面沒說這個人做了多久'
        字 = [w for w in 謂.split() if w not in ('actually', 'spend', 'really')]
        if 'spend' in 謂.split() and (not 字) and re.search('(?i)\\b(?:total|altogether|in all)\\b', 問句) and all((r['屬性'] == '段' for r in 錄)):
            簿.問 = _接(讀者).加([r for r in 錄 if r['實體鍵'][0] == 主], 單)
            return None
        動 = None if not 字 or 字[0] in _表['開著'] else _原(字[0])
        if 動 in _表['停'] or _停語.search('is ' + 謂) or 動 == 'take':
            停 = [r for r in 錄 if r['屬性'] in ('停', '裡停')]
            if not 停:
                return '不歸'
            簿.問 = _接(讀者).加(停, 單, '停了')
            if getattr(讀者, '未接', None):
                讀者.未接 -= {str(x) for f in 簿.事實 if f[0] == '率' for x in f[3:5]}
            return None
        同人 = lambda p: str(p).lower() == str(主).lower()
        活動們 = {a for p, a in (r['實體鍵'] for r in 錄 if r['屬性'] == '段') if 同人(p)}
        是人 = bool(主 and 主[0].isupper() and _人名(主, ' '.join(讀者.句們)))
        if 動 is None or 動 in (('work', 'be') if 是人 else _表['通用做']):
            if len(活動們) > 1:
                return '【規則守門】時段句：做了好幾種事，沒說問哪一種'
            要 = lambda p, a: 同人(p)
        elif 動 in 活動們:
            要 = lambda p, a: 同人(p) and a == 動
        else:
            return '【規則守門】時段句：前面沒說做這件事做了多久' if 活動們 else '不歸'
        做, 因 = _做了(讀者, 單, 要)
        if 因:
            return 因
        簿.問 = 做
        if getattr(讀者, '未接', None):
            讀者.未接 -= {str(x) for f in 簿.事實 if f[0] == '率' for x in f[3:5]}
        return None
    率們 = [f for f in 簿.事實 if f[0] == '率' and 簿.量名.get(f[4], 0) is None and re.match('W\\d+\\.', str(f[1]))]
    if len(率們) != 1:
        return '【規則守門】時段句：時間接不到哪一條率' if 率們 else '不歸'
    f = 率們[0]
    率句 = 讀者.句們[int(re.match('W(\\d+)\\.', f[1])[1])]
    m = re.search(f'(?i)(?:(?P<v>[a-z]+) )?\\$?\\d+(?:\\.\\d+)? [a-z ]*?(?:per|an?|each|every) (?P<u>{_單式})\\b', 率句)
    if not m:
        return '不歸'
    動 = _原(m['v']) if m['v'] else None
    段活 = {a for p, a in (r['實體鍵'] for r in 錄 if r['屬性'] == '段')}
    if len(人們 - {None}) > 1:
        return '【規則守門】時段句：不只一個人在做，率是誰的不知道'
    可 = {a for a in 段活 if a in _表['通用做'] or a == 動}
    if 段活 and (not 可):
        return '不歸'
    做, 因 = _做了(讀者, _單[m['u'].lower()], (lambda p, a: a in 可) if 段活 else None)
    if 因:
        return 因
    率值 = str(f[6]).split('/')
    if len(率值) == 2 and 率值[1] in 簿.量名:
        _接(讀者).寫('比較', f[4], 做, 簿.物號(_單[m['u'].lower()]), '倍', 率值[1])
    else:
        _接(讀者).寫('加總', f[4], [做])
    if getattr(讀者, '未接', None):
        讀者.未接.discard(f[4])
    import 每句出事實 as M
    簡 = re.sub('(?i),? (?:in total|altogether|in all)(?=\\?$)', '', 問句.strip())
    _問中[0] = True
    底們 = [d for d in getattr(讀者, '率量', None) or [] if d.get('名') == f[4]]
    for d in 底們:
        d['知'] = True
    藏 = {k: c for k, c in 簿.數格.items() if str(c.get('角色', '')).startswith('時段')}
    for k in 藏:
        del 簿.數格[k]
    try:
        因 = M._讀問(讀者, 簡)
        if 因:
            for d in 底們:
                d['知'] = False
        return 因
    finally:
        簿.數格.update(藏)
        _問中[0] = False
