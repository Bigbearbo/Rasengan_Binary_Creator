# -*- coding: utf-8 -*-
import re
import 數量正規
import 每句出事實 as 每
import 螺旋語
import 詞形
import 占位讀者
import 讀者寫行
我 = '倍差讀者'
_數 = f'(?:\\d{{1,3}}(?:,\\d{{3}})+|\\d+)(?:\\.\\d+)?|x|(?:{數量正規._詞})'
_分 = 每._分詞
_星 = '(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day'
_時 = f'(?:on (?:the (?:first|second|third|next|last) day|{_星})|in the (?:morning|afternoon|evening)|yesterday|today|last (?:week|month|year)|this (?:week|month|year)|in (?:January|February|March|April|May|June|July|August|September|October|November|December))'
_親 = "(?:his|her|their|its|[A-Z][a-z]+'s) [a-z]+(?: [a-z]+)??"
_專 = '(?!(?:On|In|At|By|From|To|For|With|After|Before|During|Since|Until|When|While|If|Given|Each|Every|Both|All|Then|Now|That|This|The|And|But) )[A-Z][a-z]+(?:[A-Z][a-z]+)*(?: (?!(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day)[A-Z][a-z]+)*'
_者 = f'(?:(?:[Hh]is|[Hh]er|[Tt]heir|[Tt]he) [a-z]+(?: [a-z]+)? (?!Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[A-Z][a-z]+|{_專}|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|{_親}|(?:[Hh]is|[Hh]er|[Tt]heir) [a-z]+|(?:[Tt]he|[Aa]n?) [a-z]+(?: [a-z]+)??)'
_性 = {'he': '男', 'him': '男', 'his': '男', 'she': '女', 'her': '女', 'they': '群', 'them': '群', 'their': '群', 'it': '東西', 'its': '東西'}
_給類 = {'give', 'sell', 'lend', 'send', 'hand', 'donate', 'pass', 'pour', 'transfer', 'mail', 'return', 'offer', 'share', 'bring', 'ship', 'deliver'}
_拿類 = {'take', 'steal', 'borrow', 'grab'}
_名格 = {'甲', '乙', '物', '主', '收', '收0', '底物', '剩物', '全物', '單', '甲物', '乙物', '甲物2', '乙物2', '乙1', '乙2', '乙3', '物1', '物2', '物3', '物4'}
_整段 = {'用處', '做著', '目的', '目的後'}
_未實現 = re.compile("\\b(?:if|will|would|might|may|could|should|wants?|plans?|hopes?|not|never)\\b|n't\\b", re.I)

class _不懂(Exception):
    pass

class _缺寫法(_不懂):
    pass

class _筆:

    def __init__(self, 句):
        self.筆, self.句 = (讀者寫行.一句(句, 我), 句)
        self.時, self.前時 = ('沒說', '')
        self.值位, self.借主, self.實起 = (None, {}, 0)

    def 看過(self, m, 起, 除=()):
        組 = m.groupdict()
        名們 = [m.span(k) for k in _名格 | _整段 if 組.get(k)]
        for w in re.finditer('\\S+', m[0]):
            if 起 + w.start() >= self.實起 and (not any((a < w.end() and w.start() < b for a, b in 名們))):
                self.筆.用到('句型', 起 + w.start(), 起 + w.end())
        for k in _整段 - {*除}:
            if 組.get(k):
                self.筆.用到('用處', 起 + m.start(k), 起 + m.end(k))

    def 空(self, 種, 線索='', 限='', 位=None):
        if 種 == '屬性':
            raise _缺寫法(f'還沒有寫法：{種} {線索}')
        return self.筆.空('東西' if 種 == '物' else 種, 位, 線索 if 位 is not None else '')

    def 文(self, 角, 位, 字):
        if 角 == '值':
            self.值位 = 位

    def 者(self, 字, 位, 角):
        if not 字:
            return self.空('人')
        位, 全 = (self.借主.get(位, 位), 字)
        字 = re.sub("'s (?:number|total|amount|count|share|(?:current )?age|weight)$", '', 字)
        self.筆.用到('主語', 位 + len(字) + 2, 位 + len(全)) if 字 != 全 else None
        if (字.lower() if 字.islower() else 字.split()[0].lower()) in 讀者寫行.字表()['不當名字的字']:
            raise _不懂(字.split()[0])
        if 字.lower() in _性:
            return self.空('人', 字, 位=位)
        冠 = re.match('(?:[Hh]is|[Hh]er|[Tt]heir|[Tt]he) [a-z ]+ (?=[A-Z])|(?i:the|an?) ', 字)
        起 = 位 + (冠.end() if 冠 else 0)
        self.筆.用到('主語', 位, 起)
        return self.筆.名(起, 位 + len(字))

    def 物(self, 字, 位):
        片 = (字 or '').strip()
        if not 片 or 片 in ('one', 'ones'):
            return self.空('物', 片, 位=位 if 片 else None)
        return self.筆.名(位, 位 + len(片))

    def 量(self, 字=''):
        for d in self.筆.數:
            if d.位 == self.值位 and d.值 is not None or (self.值位 is not None and d.值 is not None and (d.位 <= self.值位 < d.位 + len(d.字))):
                return d
        raise _不懂(字 or '數')

    def 全部(self, 起):
        d = next((d for d in self.筆.數 if d.位 >= 起 and d.字.lower() in 讀者寫行.字表()['全部的字']), None)
        m = re.compile('(?i)rest|remainder|remaining|leftover').search(self.句, 起)
        return d._replace(值='1') if d else 讀者寫行.數字(m.start(), m[0], '1')

    def 交(self, 頭, *格, 角色, 性質='', 依=()):
        self.筆.寫(頭, *格, 角色=角色, 時=self.時, 性質=性質, 依=依)
_底 = f"(?:(?P<代>them|it|these|those)(?! [a-z]+s\\b| left\\b| remaining\\b)|what (?P<誰0>he|she|they|it|[A-Z][a-z]+) (?P<那動0>(?!has|have|had)[a-z]+)|what (?:is|was) (?P<剩0>left|remaining)|what (?P<剩9>remains|remained)|what (?P<剩8>(?:he|she|they|it|[A-Z][a-z]+) (?:still |now )?(?:has|have|had)(?: left| now| remaining)?)(?! to\\b(?! [A-Z]))|(?:those|the ones) (?P<剩7>left|remaining)|(?P<冠>the|his|her|their|its|[A-Z][a-z]+'s) (?P<剩1>rest|remainder)(?: of (?:the|his|her|their|its) (?P<剩物>[a-z]+(?: [a-z]+)?))?|(?P<冠2>the|these|those|his|her|their|its|[A-Z][a-z]+'s) (?:(?P<修>remaining|leftover|original|initial|starting) |total )?(?P<底物>(?!rest\\b|remainder\\b)[a-z]+(?: (?!(?:to|for|on|in|at|and|he|she|they|that|which|is|are|was|were|has|have|away|over|back|out|off|yesterday|today|left|still|from|by|[a-z]+ing)\\b)[a-z]+)?)(?P<有剩> (?:that )?(?:he|she|they|it|[A-Z][a-z]+) (?:(?:still|now) (?:has|have|had)|(?:has|have|had) (?:left|remaining))(?! (?:on|in|at|by|under|behind)\\b))?(?:(?: that| which)? (?P<誰1>he|she|they|it|[A-Z][a-z]+) (?P<那動1>(?!has|have|had)[a-z]+))?)"
_片 = f'(?P<f>{_分}|x%?) of {_底}'
_去 = f"(?: (?P<附1>away|out|up|back|over))?(?: to (?P<收>{_者}|[a-z]+(?: [a-z]+)?s))?(?: (?P<時>{_時}))?(?: (?P<用處>(?:for|on|at|in|into|during|as|from) (?:(?!and\\b|but\\b|then\\b)[A-Za-z0-9'$]+ ?)+))?(?: (?P<做著>[a-z]+ing (?:(?!and\\b|but\\b|then\\b)[a-z0-9'$]+ ?)*))?(?: to (?P<目的>[a-z]+)(?P<目的後> [^,]+)?)?"
_主式 = re.compile(f'^(?:(?P<前時>{_時}),? )?(?P<主>{_者}) (?:also |then |first )?(?P<動>[a-z]+)(?: (?P<附0>away|out|up|back|over))? (?:(?P<收0>[A-Z][a-z]+|him|her) )?{_片}{_去}$')
_續式 = re.compile(f'^(?:(?P<動>[a-z]+)(?: (?P<附0>away|out|up|back|over))? )?{_片}{_去}$')
_被式 = re.compile(f'^(?:(?P<前時>{_時}),? )?{_片} (?:is|are|was|were|has been|have been|got) (?:then |later |also )?(?P<動>[a-z]+)(?: (?P<附0>away|out|up|back|over))?(?: by (?P<主>{_者}))?{_去}$')
_全式 = re.compile(f"^(?P<主>{_者}) (?:also |then )?(?P<動>[a-z]+)(?: (?P<附0>away|out|up|back|over))? (?P<全>the (?:rest|remainder)(?: of (?:the|his|her|their|its) (?P<剩物>[a-z]+(?: (?!(?:to|for|on|at|in|into|away)\\b)[a-z]+)?))?|all (?:of )?(?:his|her|their|its) (?P<全物>[a-z]+(?: (?!(?:to|for|on|at|in|into|away)\\b)[a-z]+)?)|(?:all )?the (?:remaining|leftover) (?P<底物>[a-z]+(?: [a-z]+)?))(?: (?P<附1>away))?(?: to (?P<收>{_者}))?(?: (?P<用處>(?:for|on|at|in|into) (?:(?!and\\b|but\\b|then\\b)[a-z0-9'$]+ ?)+))?$")
_放回 = re.compile('\\b(?:back|return(?:s|ed)?)\\b')

def _向(動, 附):
    r = 詞形.查動詞(動) or {}
    if 附 == 'back' or r.get('原形') == 'return':
        return '回'
    if 動 == 'gives' and 附 == 'up':
        return None
    return 每._方向().get(動) or ('失' if re.fullmatch(每._被失, (動 + ' ' + (附 or '')).strip()) or re.fullmatch(每._被失, 動) else None)

def _讀一片(m, 筆, 起, 主格, 分次):
    g = m.groupdict()
    向 = _向(g['動'], g.get('附0') or g.get('附1'))
    冠 = g.get('冠') or g.get('冠2') or ''
    拿 = (詞形.動詞原形(g['動']) or g['動']) in _拿類
    import 補空格
    別 = 冠[:-2] if 冠.endswith("'s") else 冠 if g.get('主') and 補空格.不會是他(g['主'], 冠) else None
    if 拿 and 別:
        向 = '拿'
    elif 別 and 向 == '失':
        主格 = 筆.者(別, 起 + m.start('冠2' if g.get('冠2') else '冠'), '從')
        筆.筆.用到('做的人', 起 + m.start('主'), 起 + m.end('主')) if g.get('主') else None
    elif 向 is None:
        return False
    elif 向 == '得' or 拿:
        raise _不懂(g['動'])
    if (g['動'] or '').lower() == 'broken' and re.search('\\b(?:is|are|was|were)\\s+broken\\b', m.string):
        return False
    f = 'x' if g['f'].startswith('x') else 每._分值(g['f'])
    筆.文('值', 起 + m.start('f'), g['f'])
    物文 = g.get('底物') or g.get('剩物')
    if 物文 and 物文.split()[-1] in ('mixture', 'solution', 'drink', 'liquid', 'contents', 'blend'):
        return False
    if 物文 and re.fullmatch('(?:new |current |present |whole |entire )?(?:amount|total|sum|quantity)', 物文):
        物文 = None
    物 = 筆.物(物文, 起 + m.start('底物' if g.get('底物') else '剩物') if 物文 else 0)
    那 = g.get('那動0') or g.get('那動1')
    if 那:
        raise _缺寫法(f'還沒有寫法：底是那一份 {那}')
    if g.get('修') in ('original', 'initial', 'starting'):
        底 = '最初'
    elif g.get('修') or g.get('有剩') or g.get('剩0') or g.get('剩9') or g.get('剩8') or g.get('剩7') or g.get('剩1'):
        底 = '現在'
    elif (線 := (g.get('代') or (冠 if not 別 and 冠.lower() in ('his', 'her', 'their', 'its') else ''))):
        底 = 筆.空('底', 線, 位=起 + m.start('代' if g.get('代') else '冠2' if g.get('冠2') else '冠'))
    else:
        底 = 筆.空('底')
    收 = g.get('收') or g.get('收0')
    if (目 := g.get('目的')):
        if (詞形.動詞原形(g['動']) or g['動']) in _給類:
            if 收 or g.get('目的後'):
                return False
            收, g['收'] = (目, 目)
        elif not 詞形.查動詞(目):
            return False
    if 收 and (詞形.動詞原形(g['動']) or g['動']) not in _給類:
        if g.get('收0'):
            return False
        筆.筆.用到('用處', 起 + m.start('收'), 起 + m.end('收'))
        收 = None
    筆.看過(m, 起, 除=('目的',) if 收 and 收 == g.get('目的') else ())
    收格 = 筆.者(收, 起 + m.start('目的' if 收 == g.get('目的') else '收' if g.get('收') else '收0'), '收') if 收 else '外'
    if not 別 and (從 := re.search(' from (?P<處>(?:the |a |an |his |her |their |its )?[A-Za-z]+(?: (?!to\\b|on\\b|in\\b|at\\b|for\\b|because\\b|and\\b)[a-z]+)?)', m.string[m.end('f'):])):
        if _是時間(從['處']):
            raise _缺寫法(f"還沒有寫法：底是那時候的 {從['處']}")
        if 向 == '失':
            主格 = 筆.者(從['處'], 起 + m.end('f') + 從.start('處'), '從')
    原動 = 詞形.動詞原形(g['動']) or g['動']
    雙 = (筆.者(別, 起 + m.start('冠2' if g.get('冠2') else '冠'), '從'), 主格) if 向 == '拿' else ('外', 主格) if 向 == '回' and (not 收) and (原動 not in _給類) else (主格, 收格)
    筆.交('取分', *雙, 物, 筆.量(g['f']), 底, 角色=詞形.動詞原形(g['動']) or g['動'])
    return True

def _讀分數(句, 筆, 起0, 承):
    if not re.search(f'(?:{_分}|\\bx%?) of\\b|\\b(?:the rest|the remainder|the (?:remaining|leftover)|all (?:of )?(?:his|her|their|its))\\b', 句):
        return None
    if (m := _全式.match(句)):
        向 = _向(m['動'], m['附0'] or m['附1'])
        if 向 == '失' and re.search('\\b[A-Z][a-z]+ and $', 筆.句[:起0 + m.start('主')]):
            raise _不懂('and')
        if 向 == '失':
            if _未實現.search(句):
                raise _不懂(_未實現.search(句)[0])
            主 = 筆.者(m['主'], 起0 + m.start('主'), '主')
            格 = next((k for k in ('底物', '剩物', '全物') if m[k]), None)
            物 = 筆.物(m[格], 起0 + m.start(格)) if 格 else 筆.空('物')
            收 = m['收'] if (詞形.動詞原形(m['動']) or m['動']) in _給類 else None
            全 = 筆.全部(起0 + m.start('全'))
            筆.看過(m, 起0)
            筆.筆.用到('用處', 起0 + m.start('收'), 起0 + m.end('收')) if m['收'] and (not 收) else None
            筆.交('取分', 主, 筆.者(收, 起0 + m.start('收'), '收') if 收 else '外', 物, 全, '現在', 角色=詞形.動詞原形(m['動']) or m['動'])
            return '取分'
    段們, 位 = ([], 0)
    for k in re.finditer('(?:,? (?:and then|and later|and|then)|,) (?=(?:[a-z]+ (?:away |out |back )?)?(?:%s) of\\b)' % _分, 句):
        if not re.search(_分, 句[位:k.start()]):
            continue
        段們.append((位, 句[位:k.start()]))
        位 = k.end()
    段們.append((位, 句[位:]))
    首 = _主式.match(段們[0][1]) or _被式.match(段們[0][1])
    if not 首:
        return None
    if _未實現.search(句):
        raise _不懂(_未實現.search(句)[0])
    主字 = 首['主']
    if 主字 and re.search('\\b[A-Z][a-z]+ and $', 筆.句[:起0 + 首.start('主')]):
        raise _不懂('and')
    主 = 筆.者(主字, 起0 + 首.start('主'), '主') if 主字 else 筆.空('人')
    被 = 首.re is _被式
    if 被 and (冠 := (首['冠'] or 首['冠2'])) and (冠.endswith("'s") or 冠.lower() in ('his', 'her', 'their', 'its')):
        起 = 起0 + 首.start('冠' if 首['冠'] else '冠2')
        主 = 筆.者(冠[:-2] if 冠.endswith("'s") else 冠, 起, '從')
        主字 = None
    if 被 and 主字:
        主 = 筆.空('人')
    分次 = len(段們) > 1 and (not any((re.search('\\band then|\\bthen\\b|\\blater\\b', 句[a - 10:a]) for a, _ in 段們[1:])))
    動 = None
    for 起, 段 in 段們:
        m = 首 if 起 == 0 else _續式.match(段)
        if not m:
            raise _不懂(段.split()[0])
        if 起 and (not m['動']):

            class 借:

                def __init__(s, m):
                    s.m, s.string, s.end, s.span = (m, m.string, m.end, m.span)

                def __getitem__(s, k):
                    return s.m[k]

                def groupdict(s):
                    return {**s.m.groupdict(), '動': 動[0], '附0': 動[1]}

                def start(s, k):
                    return s.m.start(k)
            m = 借(m)
        else:
            動 = (m['動'], m.groupdict().get('附0'))
        if not _讀一片(m, 筆, 起0 + 起, 主, 分次):
            return None
    return '取分'

def _是時間(字: str) -> bool:
    return bool(re.search('(?i)\\b(?:day|week|month|year|hour|morning|afternoon|evening|night|time|season|quarter|(?:mon|tues|wednes|thurs|fri|satur|sun)day)$', 字.strip()))

def _子句們(句):
    點 = [0]
    for m in re.finditer(f'(?:,? (?:and then|and later|and|but|while|whereas|then)|;|,) (?:then |also )?(?={_者} [a-z]+(?:s|ed|t|d|ve|n)? |[a-z]+ (?:away |back |out |up )?(?:{_數}|{_分}|the rest|the remain|\\$))', 句):
        後 = 句[m.end():]
        w = 後.split()[0]
        if re.fullmatch(_者, 句[點[-1]:m.start()]) or re.match(f'{_分} of\\b', 後) or (re.match(f'{_者} [a-z]', 後) is None and (not 詞形.查動詞(w))) or (w in ('than', 'as', 'of')):
            continue
        點.append(m.end())
    出 = []
    for a, b in zip(點, 點[1:] + [len(句)]):
        段 = re.sub(', (?:who|which|whose) .*$', '', 句[a:b])
        段 = re.sub('(?:,? (?:and then|and later|and|but|while|whereas|then)(?: then| also)?|;|,)$', '', 段.rstrip())
        出.append((a, 段))
    return 出

def 讀(句: str) -> list:
    if 占位讀者.幾成位子(句):
        return []
    淨 = 句.replace('’', "'").rstrip(' .!')
    if (今 := re.search(',? (?:now|currently)$', 淨)):
        淨 = 淨[:今.start()]
    頭 = re.match('(?:Additionally|Furthermore|Moreover|Meanwhile|However|Besides|In addition|Similarly|Currently|Subsequently|Afterwards?|Then|Next|Later|After that|Finally|Also|Now|First|Later that day|That day),? (?=\\S)', 淨)
    首 = 頭.end() if 頭 else 0
    筆, 種們, 承 = (_筆(句), [], None)
    if 今 or re.match('(?:Now|Currently)\\b', 淨) or re.search('\\b(?:now|currently) (?:has|have|is|are|weighs?)\\b|\\b(?:is|are) (?:now|currently)\\b', 淨):
        筆.時 = '現在'
    筆.筆.用到('時候', 0, 首)
    筆.筆.用到('時候', len(淨), len(句.rstrip(' .!')))
    try:
        for 起, 段 in _子句們(淨[首:]):
            筆.實起 = 首 + 起
            尾時 = re.search('(?:^|, |\\band )((?:(?:[Oo]n|[Ii]n|[Dd]uring|[Aa]t) )?(?:(?:the|his|her|their) )?(?:[a-z]+ )?[A-Za-z]+)$', 段)
            有主 = re.match(f'({_者}) (?!and\\b)[a-z]', 段)
            if not 有主 and 承 and 詞形.查動詞(段.split()[0]):
                補 = 承[0] + ' '
                筆.借主 = {首 + 起 - len(補): 承[1]}
                種 = _讀分數(補 + 段, 筆, 首 + 起 - len(補), None)
            else:
                筆.借主 = {}
                種 = _讀分數(段, 筆, 首 + 起, None)
            if 有主:
                承 = (有主[1], 首 + 起) if not re.search('\\b[A-Z][a-z]+ and $', 句[:首 + 起]) else None
            if re.search(f'(?:^|\\b(?:while|but|and) ){_者}(?:,|$)|^{_者} and\\b', 段):
                承 = None
            if 種 and 筆.前時:
                筆.筆.用到('時候', (前位 := 筆.句.rindex(筆.前時, 0, 首 + 起)), 前位 + len(筆.前時))
            筆.前時 = 尾時[1] if 尾時 and _是時間(尾時[1]) else ''
            if 種:
                種們.append(種)
    except _不懂 as e:
        return [螺旋語.行('不懂', 我, str(e), 句)]
    if not 種們:
        return []
    用 = {int(x) for x in re.findall('@(\\d+) ', ' '.join((x for x in 筆.筆.行們 if x.startswith('(源'))))}
    for m in re.finditer(f'(?:{_分})(?= of\\b)', 句):
        if not any((m.start() <= p <= m.end() for p in 用)):
            return 筆.筆.不懂(m[0])
    用到 = {x for 行 in 筆.筆.行們 if 行.startswith('(') for x in re.findall('空\\d+', 行)}
    筆.筆.行們 = [行 for 行 in 筆.筆.行們 if not 行.startswith('空｜') or 行.split('｜')[1] in 用到]
    return 筆.筆.行們
