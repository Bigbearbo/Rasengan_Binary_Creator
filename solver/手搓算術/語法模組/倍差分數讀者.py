# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 數量正規
import 每句出事實 as 每
import 螺旋語
import 詞形
import 占位讀者
import 讀者寫行
我 = '倍差讀者'
_數 = f'(?:\\d{{1,3}}(?:,\\d{{3}})+|\\d+)(?:\\.\\d+)?|x|(?:{數量正規._詞})'
_分 = 每._分詞
_倍字 = '|'.join(sorted(每._倍字們(), key=len, reverse=True))
_星 = '(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day'
_時 = f'(?:on (?:the (?:first|second|third|next|last) day|{_星})|in the (?:morning|afternoon|evening)|yesterday|today|last (?:week|month|year)|this (?:week|month|year)|in (?:January|February|March|April|May|June|July|August|September|October|November|December))'
_親 = "(?:his|her|their|its|[A-Z][a-z]+'s) [a-z]+(?: [a-z]+)??"
_專 = '(?!(?:On|In|At|By|From|To|For|With|After|Before|During|Since|Until|When|While|If|Given|Each|Every|Both|All|Then|Now|That|This|The|And|But) )[A-Z][a-z]+(?:[A-Z][a-z]+)*(?: (?!(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day)[A-Z][a-z]+)*'
_者 = f'(?:(?:[Hh]is|[Hh]er|[Tt]heir|[Tt]he) [a-z]+(?: [a-z]+)? (?!Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[A-Z][a-z]+|{_專}|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|{_親}|(?:[Hh]is|[Hh]er|[Tt]heir) [a-z]+|(?:[Tt]he|[Aa]n?) [a-z]+(?: [a-z]+)??)'
_性 = {'he': '男', 'him': '男', 'his': '男', 'she': '女', 'her': '女', 'they': '群', 'them': '群', 'their': '群', 'it': '東西', 'its': '東西'}
_形 = {'older': (['age'], 'year', 1), 'younger': (['age'], 'year', 0), 'old': (['age'], 'year', 1), 'taller': (['height'], None, 1), 'tall': (['height'], None, 1), 'shorter': (['height', 'length'], None, 0), 'longer': (['length', 'time'], None, 1), 'long': (['length', 'time'], None, 1), 'heavier': (['weight'], None, 1), 'heavy': (['weight'], None, 1), 'lighter': (['weight'], None, 0), 'wider': (['width'], None, 1), 'wide': (['width'], None, 1), 'deeper': (['depth'], None, 1), 'deep': (['depth'], None, 1), 'higher': (['height'], None, 1), 'faster': (['speed'], None, 1), 'fast': (['speed'], None, 1), 'slower': (['speed'], None, 0), 'farther': (['distance'], None, 1), 'far': (['distance'], None, 1)}
_給類 = {'give', 'sell', 'lend', 'send', 'hand', 'donate', 'pass', 'pour', 'transfer', 'mail', 'return', 'offer', 'share', 'bring', 'ship', 'deliver'}
_拿類 = {'take', 'steal', 'borrow', 'grab'}
_量動 = {'weigh': 'weight', 'cost': 'price', 'measure': 'length'}
_名格 = {'甲', '乙', '物', '主', '收', '收0', '底物', '剩物', '全物', '單', '甲物', '乙物', '甲物2', '乙物2', '乙1', '乙2', '乙3', '物1', '物2', '物3', '物4'}
_整段 = {'用處', '做著', '目的', '目的後'}
_未實現 = re.compile("\\b(?:if|will|would|might|may|could|should|wants?|plans?|hopes?|not|never)\\b|n't\\b", re.I)

class _不懂(Exception):
    pass

def _值(文):
    低 = 文.lower().replace(',', '')
    return 低 if 低 == 'x' or re.match('\\d', 低) else 數量正規._整值(低)

def _寫(v):
    return v if v == 'x' else str(F(v))

def _單(片):

    def 換(段):
        字 = 段.split()
        return ' '.join(字[:-1] + [詞形.幹(字[-1]) or 字[-1]])
    return ' of '.join((換(x) for x in 片.lower().split(' of ')))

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

def _倍值(文):
    低 = 文.lower().strip()
    低 = re.sub(' (?:times|of)$', '', 低)
    if 低 in 每._倍字們():
        return 每._倍字們()[低]
    if re.fullmatch(_分, 低):
        return 每._分值(低)
    return _值(低)
_尾 = f'(?P<乙尾>(?: (?:has|have|had|does|do|did|is|was|are|were))?)'
_時甲, _時乙 = (f'(?: ?(?P<時1>{_時}))?', f'(?: ?(?P<時2>{_時}))?')
_物 = '(?P<物>(?:(?!but\\b|and\\b|or\\b|no\\b|than\\b|as\\b|on\\b|in\\b|yesterday\\b|today\\b|last\\b|this\\b)[a-z-]+ ?){0,4}?)'
_前 = f'^(?:(?P<前時>{_時}),? )?(?P<甲>{_者}) (?:also |then |now |currently )?(?P<動>[a-z]+) '
_差式 = re.compile(_前 + f'(?:exactly )?(?P<錢>\\$)?(?P<n>{_數})(?P<百>%| percent)? (?P<向>more|fewer|less) ?{_物}{_時甲}(?: ?than ?(?:(?P<乙>{_者}){_尾})?{_時乙})?$')
_倍式 = re.compile(_前 + f'(?:exactly )?(?P<k>(?:{_數}) times|{_分}(?: of)?|{_倍字})?(?: ?as (?:many|much)) ?{_物}{_時甲}(?: ?as ?(?:(?P<乙>{_者}){_尾})?{_時乙})?$')
_形差式 = re.compile(f"^(?P<甲>{_者}) (?P<動>is|was|are|were) (?:now |currently |exactly )?(?P<n>{_數})(?P<百>%| percent)?(?: (?P<單>(?!times\\b)[a-z]+))? (?P<形>{'|'.join((w for w in _形 if w.endswith('er')))})(?: than (?P<乙>{_者}){_尾})?$")
_形倍式 = re.compile(f"^(?P<甲>{_者}) (?P<動>is|was|are|were) (?:now |currently |exactly )?(?P<k>(?:{_數}) times|{_分}|{_倍字})?(?: ?as) (?P<形>{'|'.join((w for w in _形 if not w.endswith('er')))})(?: as (?P<乙>{_者}){_尾})?$")

def _是有(動: str) -> bool:
    import 持有讀者
    return bool(re.fullmatch(持有讀者._動()[0], 動))

def _交比做(筆, 動, 甲, 乙, 物, 結, 動位, 物片=None, 日=None):
    原 = 詞形.動詞原形(動) or 動
    向 = _向(動, None)
    if 向 in ('得', '失'):
        筆.交('比較', 甲, 乙, 物, *結, 角色=結[0], 性質={'事': 筆.筆.名(動位, 動位 + len(動))}, 依=(日,) if 日 else ())
        return '比較'
    if 日 or not 詞形.查動詞(動):
        raise _缺寫法(f'還沒有寫法：比的是做了多少 {動}')
    動名 = 筆.筆.名(動位, 動位 + len(動))
    單 = 筆.筆.名(*物片) if 物片 else None
    筆.交('比做量', 甲, 動, 乙, 單.字.replace(' ', '·') if 單 else '同', *結, 角色='做', 依=(動名, 單) if 單 else (動名,))
    return '比做'
_群 = '(?!(?:he|she|they|it|him|her|them|his|its|their|the|a|an|there|this|that|yesterday|today)\\b)(?:[a-z-]+ ){0,2}?[a-z]+s|people|men|women|children|sheep|fish|geese|mice|deer'
_值段 = f'(?:(?:exactly )?(?P<k>(?:{_數}) times|{_分}(?: of)?|{_倍字})?(?P<同> ?as (?:many|much)) (?P<甲物>{_群}) as (?P<乙物>{_群})|(?P<n>{_數})(?P<百>%| percent)? (?P<向>more|fewer|less) (?P<甲物2>{_群}) than (?P<乙物2>{_群}))'
_物比式 = re.compile(f'^(?:(?P<主>{_者}) (?:also |now |currently )?(?:has|have|had|owns?|owned)|(?P<有>[Tt]here (?:are|were))) {_值段}(?: (?:in|on|at) (?:the |a |an |his |her |their )?[a-z]+(?: [a-z]+)?)?$')
_數比式 = re.compile(f'^[Tt]he number of (?P<甲物>{_群}) (?:is|was|equals) (?:(?:exactly )?(?P<k>(?:{_數}) times|{_倍字}|{_分}(?: of)?)|(?P<n>{_數})(?P<百>%| percent)? (?P<向>more|fewer|less|greater) than) the number of (?P<乙物>{_群})$')

def _讀比物(句, 筆, 起):
    m = _物比式.match(句) or _數比式.match(句)
    if not m:
        return None
    if _未實現.search(句):
        raise _不懂(_未實現.search(句)[0])
    g = {k: (v, 起 + m.start(k)) for k, v in m.groupdict().items() if v}
    主 = 筆.者(g['主'][0], g['主'][1], '主') if '主' in g else 筆.空('人')
    甲, 乙 = (筆.物(*(g.get(k) or g[k + '2'])) for k in ('甲物', '乙物'))
    片 = g.get('n') or g.get('k')
    if 片:
        筆.文('值', 片[1], 片[0])
        d = 筆.量(片[0])
    else:
        d = 讀者寫行.數字(g['同'][1] + g['同'][0].index('as'), g['同'][0].strip(), '1')
    大 = '向' in g and g['向'][0] in ('more', 'greater')
    結 = ('倍', d) if 'n' not in g else ('多成' if 大 else '少成', d) if '百' in g else ('差', d if 大 else 讀者寫行.少(d))
    筆.看過(m, 起)
    筆.交('比物', 主, 甲, 乙, *結, 角色='持有')
    return '比物'
_幾倍 = f'(?P<k>(?:{_數}) times|{_倍字}|{_分}(?: of)?)'
_名物 = '(?P<@>(?!than\\b|as\\b|more\\b|years?\\b)[a-z]+(?: (?!than\\b|as\\b)[a-z]+)?)'
_倍差式們 = [re.compile(x) for x in (f"^(?P<甲>{_者}) (?:also |now |currently )?(?:has|have|had|owns?|owned) (?P<n>{_數}) (?P<向>more|fewer|less)(?: {_名物.replace('@', '物1')})? than {_幾倍} (?:as (?:many|much)(?: {_名物.replace('@', '物2')})? as (?P<乙1>{_者})(?: (?:has|have|had|does|do|did))?|(?:the (?:number|amount)(?: of {_名物.replace('@', '物3')})? (?:that )?|what )(?P<乙2>{_者}) (?:has|have|had)|(?P<乙3>[A-Z][a-z]+)'s(?: (?:number|amount|total|count)(?: of {_名物.replace('@', '物4')})?)?)$", f"^(?P<甲>{_者}) (?:is|was) (?P<n>{_數}) (?P<物1>years?) (?P<向>older|younger|more|less) than {_幾倍} (?:(?P<乙1>[A-Z][a-z]+)'s age|as old as (?P<乙2>{_者}))$")]

def _讀倍差(句, 筆, 起):
    m = next((m for 式 in _倍差式們 if (m := 式.match(句))), None)
    if not m:
        return None
    if _未實現.search(句):
        raise _不懂(_未實現.search(句)[0])
    g = {k: (v, 起 + m.start(k)) for k, v in m.groupdict().items() if v}
    乙, 物 = (next((g[k] for k in g if k.startswith(頭)), None) for 頭 in ('乙', '物'))
    筆.文('值', g['k'][1], g['k'][0])
    倍 = 筆.量(g['k'][0])
    筆.文('值', g['n'][1], g['n'][0])
    差 = 筆.量(g['n'][0])
    筆.看過(m, 起)
    筆.交('比倍差', 筆.者(*g['甲'], '主'), 筆.者(*乙, '比'), 筆.物(*物) if 物 else 筆.空('物'), 倍, 差 if g['向'][0] in ('more', 'older') else 讀者寫行.少(差), 角色='持有')
    return '比倍差'

def _讀比較(句, 筆, 起):
    s = re.sub(',? (?:too|in total|altogether)$', '', 句)
    for 式 in (_差式, _倍式, _形差式, _形倍式):
        if (m := 式.match(s)):
            break
    else:
        return None
    g = m.groupdict()
    形 = g.get('形')
    if not 形:
        r = 詞形.查動詞(g['動'])
        if not r and (not _是有(g['動'])):
            return None
    if _未實現.search(s):
        raise _不懂(_未實現.search(s)[0])
    持 = 形 or _是有(g['動'])
    if not 持 and g.get('n') and (not re.search('\\bthan\\b', s)):
        return None
    位 = lambda k: 起 + m.start(k)
    甲字 = g['甲']
    自己比 = 筆.前時 and (not g.get('乙')) and (not 持) and (not g.get('時2'))
    if g.get('乙') and _是時間(g['乙']) or (筆.前時 and (not g.get('乙')) and (not 自己比)):
        raise _缺寫法(f"還沒有寫法：兩個時間比 {g.get('乙') or 筆.前時}")
    甲 = 筆.者(g['甲'], 位('甲'), '主')
    時1, 時2 = (g.get('時1') or g.get('前時'), g.get('時2'))
    if g.get('乙'):
        乙 = 筆.者(g['乙'], 位('乙'), '比')
    elif 時2:
        乙 = 甲
    elif 自己比:
        乙 = 筆.空('人', 筆.前時, 位=筆.句.rindex(筆.前時, 0, 位('甲')))
    else:
        乙 = 筆.空('人')
    if 時2 and (not 時1) and (not g.get('乙')):
        raise _不懂(時2)
    if 形:
        屬們, 預, 大 = _形[形]
        單 = g.get('單')
        if g.get('n') and (not g.get('百')) and (not 單) and (not 預):
            raise _不懂(g['n'])
        if 屬們 not in (['age'], ['weight']):
            raise _缺寫法(f'還沒有寫法：比屬性 {形}')
        物 = 筆.物(單, 位('單')) if 單 else 筆.空('物', 形, 位=位('形'))
    else:
        物文 = 'dollars' if g.get('錢') else g['物']
        量動 = _量動.get(詞形.動詞原形(g['動']) or g['動'])
        if 量動:
            if 量動 != 'weight' or not (物文 or '').strip():
                raise _缺寫法(f"還沒有寫法：比屬性 {g['動']}")
            物 = 筆.物(物文, 位('物'))
            持 = True
        else:
            物 = 筆.物(物文, 位('物')) if not g.get('錢') else 筆.筆.名(位('錢'), 位('錢') + 1)
        大 = g.get('向') == 'more'
    if g.get('n'):
        n = _值(g['n'])
        筆.文('值', 位('n'), g['n'])
        d = 筆.量(g['n'])
        結 = ('多成' if 大 else '少成', d) if g.get('百') else ('差', d if 大 else 讀者寫行.少(d))
    elif not g.get('k'):
        同 = re.compile('as (?:many|much|old|heavy)').search(筆.句, 起)
        結 = ('倍', 讀者寫行.數字(同.start(), 同[0], '1'))
    else:
        筆.文('值', 位('k'), g['k'])
        結 = ('倍', 筆.量(g['k']))
    筆.看過(m, 起)
    筆.筆.用到('尾巴', 起 + len(s), 起 + len(句))
    if not 持:
        日 = None
        if 時2 and re.search('[A-Z][a-z]+day$', 時2) and ((g.get('乙') or 甲字).lower() in {甲字.lower()} | ({'he', 'she', 'they', 'it'} if 甲字.lower() not in ('he', 'she', 'they', 'it') else set())):
            星 = 時2.split()[-1]
            日, 乙 = (筆.筆.名(位('時2') + 時2.rindex(星), 位('時2') + len(時2)), 甲)
            筆.筆.用到('跟自己比', 位('乙'), 位('乙') + len(g['乙'])) if g.get('乙') else None
        elif 時1 or 時2:
            raise _缺寫法(f'還沒有寫法：兩個時間比 {時1 or 時2}')
        片 = (g.get('物') or '').strip()
        return _交比做(筆, g['動'], 甲, 乙, 物, 結, 位('動'), (位('物'), 位('物') + len(片)) if 片 else None, 日)
    if 時1 or 時2:
        raise _缺寫法(f'還沒有寫法：兩個時間比 {時1 or 時2}')
    筆.交('比較', 甲, 乙, 物, *結, 角色=結[0])
    return '比較'
_底 = f"(?:(?P<代>them|it|these|those)(?! [a-z]+s\\b)|what (?P<誰0>he|she|they|it|[A-Z][a-z]+) (?P<那動0>(?!has|have|had)[a-z]+)|what (?:is|was) (?P<剩0>left|remaining)|what (?P<剩9>remains|remained)|(?P<冠>the|his|her|their|its|[A-Z][a-z]+'s) (?P<剩1>rest|remainder)(?: of (?:the|his|her|their|its) (?P<剩物>[a-z]+(?: [a-z]+)?))?|(?P<冠2>the|these|those|his|her|their|its|[A-Z][a-z]+'s) (?:(?P<修>remaining|leftover|original|initial|starting) |total )?(?P<底物>(?!rest\\b|remainder\\b)[a-z]+(?: (?!(?:to|for|on|in|at|and|he|she|they|that|which|is|are|was|were|has|have|away|over|back|out|off|yesterday|today|left|still|from|by|[a-z]+ing)\\b)[a-z]+)?)(?P<有剩> (?:that )?(?:he|she|they|it|[A-Z][a-z]+) (?:has|have|had) (?:left|remaining)(?! (?:on|in|at|by|under|behind)\\b))?(?:(?: that| which)? (?P<誰1>he|she|they|it|[A-Z][a-z]+) (?P<那動1>(?!has|have|had)[a-z]+))?)"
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
    別 = 冠[:-2] if 冠.endswith("'s") else None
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
    elif g.get('修') or g.get('有剩') or g.get('剩0') or g.get('剩9') or g.get('剩1'):
        底 = '現在'
    elif (線 := (g.get('代') or (冠 if 冠.lower() in ('his', 'her', 'their', 'its') else ''))):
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
_屬式 = re.compile(f"^(?P<甲>(?:[A-Z][a-z]+|(?:[Tt]he|[Hh]is|[Hh]er) [a-z]+)'s|[Hh]is|[Hh]er|[Ii]ts) (?P<屬>[a-z]+(?: [a-z]+)?) (?:is|was|equals|equaled) (?:(?P<k>(?:{_數}) times|{_倍字})|(?P<f>{_分})(?: of)?) (?P<乙>(?:[A-Z][a-z]+|the [a-z]+|his [a-z]+|her [a-z]+)'s|his|her|its)(?: (?P<屬2>[a-z]+(?: [a-z]+)?))?$")
_那倍式 = re.compile(f'^(?P<甲>{_者}) (?P<動>[a-z]+) (?:(?P<k>(?:{_數}) times|{_倍字})|(?P<f>{_分})(?: of)?) the (?:(?:number|amount) of )?(?P<物>[a-z]+(?: (?!that\\b)[a-z]+)?)(?: that| which)? (?P<乙>[A-Z][a-z]+|he|she|they) (?P<動2>[a-z]+)$')
_量差式 = re.compile(f'^(?P<甲>{_者}) (?P<動>weighs?|weighed|costs?|measures?|measured) (?P<錢>\\$)?(?P<n>{_數})(?: (?P<單>(?!more\\b|less\\b)[a-z]+))? (?P<向>more|less)(?: than (?P<乙>{_者}){_尾})?$')
_屬差式 = re.compile(f"^(?P<甲>[A-Z][a-z]+)'s (?P<屬>age|weight) is (?P<n>{_數}) (?P<單>[a-z]+) (?P<向>more|less|greater|older|younger|heavier|lighter) than (?P<乙>[A-Z][a-z]+)(?:'s(?: (?:age|weight))?)?$")
_後比式 = re.compile(f'^(?P<甲>{_者}) (?P<動>(?!is\\b|was\\b|are\\b|were\\b|(?:weigh|cost|measure)(?:s|ed)?\\b)[a-z]+) (?P<n>{_數}) (?P<物>(?!times\\b)[a-z]+(?: [a-z]+)?) (?P<向>more|fewer|less) than (?P<乙>{_者}){_尾}$')

def _讀別樣比較(句, 筆, 起):
    if (m := (_屬差式.match(句) or _後比式.match(句))):
        if _未實現.search(句):
            raise _不懂(_未實現.search(句)[0])
        筆.文('值', 起 + m.start('n'), m['n'])
        d, 物 = (筆.量(m['n']), '單' if m.re is _屬差式 else '物')
        筆.看過(m, 起)
        if m.re is _後比式 and _是時間(m['乙']) and (not _是時間(m['甲'])):
            raise _缺寫法(f"還沒有寫法：兩個時間比 {m['乙']}")
        if m.re is _後比式 and (not _是有(m['動'])):
            return _交比做(筆, m['動'], 筆.者(m['甲'], 起, '主'), 筆.者(m['乙'], 起 + m.start('乙'), '比'), 筆.物(m['物'], 起 + m.start('物')), ('差', d if m['向'] == 'more' else 讀者寫行.少(d)), 起 + m.start('動'), (起 + m.start('物'), 起 + m.end('物')))
        筆.交('比較', 筆.者(m['甲'], 起, '主'), 筆.者(m['乙'], 起 + m.start('乙'), '比'), 筆.物(m[物], 起 + m.start(物)), '差', d if m['向'] in ('more', 'greater', 'older', 'heavier') else 讀者寫行.少(d), 角色='差')
        return '比較'
    if (m := _屬式.match(句)):
        if m['屬2'] and m['屬2'] != m['屬']:
            return None
        if m['屬'] == 'age' and (m['甲'] + m['乙'])[:1].isupper():
            片 = 'k' if m['k'] else 'f'
            筆.文('值', 起 + m.start(片), m[片])

            def 誰(k, 角):
                字 = m[k]
                return 筆.者(字[:-2] if 字.endswith("'s") else 字, 起 + m.start(k), 角)
            筆.看過(m, 起)
            筆.交('比較', 誰('甲', '主'), 誰('乙', '比'), 筆.空('物', 'age', 位=起 + m.start('屬')), '倍', 筆.量(m[片]), 角色='倍')
            return '比較'
        raise _缺寫法(f"還沒有寫法：比屬性 {m['屬']}")
    if (m := _那倍式.match(句)) and 詞形.動詞原形(m['動']) and (詞形.動詞原形(m['動']) == 詞形.動詞原形(m['動2'])):
        片 = 'k' if m['k'] else 'f'
        筆.文('值', 起 + m.start(片), m[片])
        筆.看過(m, 起)
        甲, 乙, 物 = (筆.者(m['甲'], 起, '主'), 筆.者(m['乙'], 起 + m.start('乙'), '比'), 筆.物(m['物'], 起 + m.start('物')))
        if 詞形.動詞原形(m['動']) != 'have':
            return _交比做(筆, m['動'], 甲, 乙, 物, ('倍', 筆.量(m[片])), 起 + m.start('動'), (起 + m.start('物'), 起 + m.end('物')))
        筆.交('比較', 甲, 乙, 物, '倍', 筆.量(m[片]), 角色='倍')
        return '比較'
    if (m := _量差式.match(句)):
        if 詞形.動詞原形(m['動']) != 'weigh' or not m['單']:
            raise _缺寫法(f"還沒有寫法：比屬性 {m['動']}")
        筆.文('值', 起 + m.start('n'), m['n'])
        d = 筆.量(m['n'])
        筆.看過(m, 起)
        筆.交('比較', 筆.者(m['甲'], 起, '主'), 筆.者(m['乙'], 起 + m.start('乙'), '比') if m['乙'] else 筆.空('人'), 筆.物(m['單'], 起 + m.start('單')), '差', d if m['向'] == 'more' else 讀者寫行.少(d), 角色='差')
        return '比較'
    return None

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
    import 時間速度讀者
    if 時間速度讀者.比多遠多久(句):
        return []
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
                種 = _讀比物(補 + 段, 筆, 首 + 起 - len(補)) or _讀倍差(補 + 段, 筆, 首 + 起 - len(補)) or _讀分數(補 + 段, 筆, 首 + 起 - len(補), None) or _讀比較(補 + 段, 筆, 首 + 起 - len(補)) or _讀別樣比較(補 + 段, 筆, 首 + 起 - len(補))
            else:
                筆.借主 = {}
                種 = _讀比物(段, 筆, 首 + 起) or _讀倍差(段, 筆, 首 + 起) or _讀別樣比較(段, 筆, 首 + 起) or _讀分數(段, 筆, 首 + 起, None) or _讀比較(段, 筆, 首 + 起)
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
    for m in re.finditer(f'(?:{_分})(?= of\\b)|(?:{_倍字})(?= (?:as|the|that|of)\\b)|(?:{_數}) times(?= (?:as|the|that)\\b)', 句):
        if not any((m.start() <= p <= m.end() for p in 用)):
            return 筆.筆.不懂(m[0])
    用到 = {x for 行 in 筆.筆.行們 if 行.startswith('(') for x in re.findall('空\\d+', 行)}
    筆.筆.行們 = [行 for 行 in 筆.筆.行們 if not 行.startswith('空｜') or 行.split('｜')[1] in 用到]
    return 筆.筆.行們
