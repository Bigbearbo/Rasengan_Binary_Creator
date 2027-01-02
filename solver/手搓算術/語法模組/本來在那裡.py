# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 字義
import 接基本行
import 移轉字
import 載入
import 詞形
import 螺旋語 as 語
import 題文正規
from 基本 import 查
from 常識 import un
_數 = '(?<![\\w.$])(?P<{}>\\d+(?:\\.\\d+)?)(?![\\w:%]|\\.\\d|-[a-z])'
_出字 = {'off', 'out', 'away', 'down'}
_進字 = {'in', 'into', 'onto', 'ashore', 'aboard', 'there'}
_路過 = {'past', 'by', 'over', 'around', 'above', 'through', 'near'}
_放 = ('put.v.01', 'add.v.01', 'deliver.v.02', 'deliver.v.01', 'bring.v.01', 'attach.v.01', 'fasten.v.01', 'join.v.01', 'supply.v.01', 'store.v.01')
_沒了 = ('remove.v.01', 'discard.v.01', 'cancel.v.01', 'use.v.01', 'destroy.v.01', 'destroy.v.02', 'consume.v.02', 'eat.v.01', 'sell.v.01', 'separate.v.02', 'melt.v.01', 'break.v.02', 'give.v.03', 'exclude.v.04', 'remove.v.02', 'trim.v.02')

def _幹(w: str) -> str:
    return 詞形.幹(w.lower()) or w.lower()

@lru_cache(None)
def _動詞的向(原: str) -> str:
    if 原 in __import__('一次拿幾成').做了還在():
        return ''
    if un.還原(原):
        return ''
    if (向 := 字義.進出方向(原)):
        return {'得': '進', '失': '出'}.get(向, '')
    from 詞網帳 import wn
    for s in wn.synsets(原, 'v')[:1]:
        上 = {s.name()} | {h.name() for p in s.hypernym_paths() for h in p}
        進, 出 = (bool(上 & {*_放}), bool(上 & {*_沒了}))
        if 進 != 出:
            return '進' if 進 else '出'
    return ''
進字 = frozenset(_進字)

def 送進來(原: str) -> bool:
    return _動詞的向(原) == '進'

@lru_cache(None)
def _人拿的() -> frozenset:
    from 詞網帳 import wn
    出 = set()
    for w in {詞形.動詞原形(k) or k for k, v in 移轉字.動詞表().items() if v[1] == '得'}:
        for s in wn.synsets(w, 'v')[:1]:
            if {s.name(), *(h.name() for p in s.hypernym_paths() for h in p)} & {'take.v.04', 'gather.v.01', 'roll_up.v.02'}:
                出.add(w)
    return frozenset(出)

def _向(句: str, 在哪: str='') -> str:
    m = re.search('\\b(?:(?:are|were|was|is|had|have|has|been|being) )*(?P<動>[a-z]+)(?: (?P<小>[a-z]+))?(?P<後>.*)$', 句)
    if not m:
        return ''
    動, 小, 後 = (m['動'], m['小'] or '', m['後'])
    原 = 詞形.動詞原形(動) or 動
    if 動.endswith('ing') and 動 != 原:
        return ''
    if (小 or '') not in _出字 | _進字 and 字義.進出方向(原) == '得' and (_動詞的向(原) == '進') and (not re.search('\\b(?:in|into|onto|to|on|at|by) (?:the|a|an|his|her)\\b', 後)) and (原 in _人拿的()):
        return ''
    if 原 in ('let', 'be', 'have', 'leave') and 小 in _進字:
        return ''
    if 原 == 'come' and 小 in ('down', 'up', 'back', 'over') and (not re.search('\\bfrom\\b', 後)):
        return '進'
    被動 = bool(re.search('\\b(?:are|were|was|is|been) [a-z]+\\b', 句))
    if 小 in _路過 and (not 被動):
        return '沒變'
    if (移轉字.動詞表().get(動) or ('', ''))[1] == '看介詞' and 小 not in _出字 | _進字:
        return ''
    if 被動 and 原 in ('leave', 'remain'):
        return ''
    if 小 == 'down' and (not 被動) and (原 in ('come', 'touch')):
        return '進' if 原 == 'touch' or 在哪 != '牆' else '出'
    if 小 in _出字:
        if 原 == 'drop' and 小 == 'off' and 被動:
            return '進'
        return '出'
    if 小 in _進字 and (not (小 == 'in' and 被動 and (_動詞的向(原) == '出'))):
        return '進'
    if not 詞形.查動詞(動):
        return ''
    向 = _動詞的向(原)
    if not 被動 and (not 向):
        return ''
    if not 向 and (移轉字.動詞表().get(動) or ('', ''))[1] == '失':
        向 = '出'
    return 向
_先後字 = '(?:another |down |up |off |out |away |back |in )'

def _拆(句們: list) -> list:
    出 = []
    for s in 句們:
        片 = re.split(f',? and (?=(?:another |then )?(?:the other )?\\d|[a-z]+ {_先後字}*\\d)', s.rstrip('.'))
        出 += [x for x in 片 if x.strip()] if all((re.search(_數.format('a'), x) for x in 片)) else [s.rstrip('.')]
    return 出
_頭 = '(?:(?:By|At|On|In|Before|After|During|Later|Then|Soon|Next|Afterwards?|Over|Within|Until|That|This|From)\\b[^,\\d]*, |(?:Later|Then|Soon|Next|Now|Afterwards?|Suddenly) )?'

def 照題(題: str) -> str:
    import 英文拆接
    原題, 題 = (題, 英文拆接.大數字(題, 2))
    新 = _換(題)
    return 原題 if 新 == 題 else 新

def 後來才說的地方(身: list, 問: str) -> bool:
    哪 = re.search(' (?:in|on|at|inside) (?:the|a|an|his|her|their) (?:[a-z]+ )?([a-z]+)(?: now)?\\?$', 問)
    說過 = next((k for k, x in enumerate(身) if 哪 and re.search(f'\\b{哪[1]}\\b', x)), 0)
    return bool(re.search('\\d', ' '.join(身[:說過])))

def _換(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    from 常識 import 兩半
    if 後來才說的地方(身, 問):
        return 題
    if 兩半.問的是弄成的(' '.join(身), 問):
        return 題
    from 概念.兩天 import 日子們
    if (問的天 := {名 for 名, *_ in 日子們(問)}):
        if len({名 for x in 身 for 名, *_ in 日子們(x)} | 問的天) > 1 and len(問的天) == 1 and (not re.search('(?i)\\b(?:still|there|left|have|has|had|[a-z]+ing)\\b', 問)):
            return 題
    if re.search('\\bboth the [a-z]+ and the [a-z]+\\b', 問):
        return 題
    if re.search('\\bleft [a-z]+ing\\b', 問) and len(re.findall('\\d+ [a-z]+ [a-z]+ing\\b', ' '.join(身))) > 1:
        return 題
    if (m := re.match('After (?P<事>[^,?]*\\d[^?]*?), (?P<問>how (?:many|much) .+\\?)$', 問)):
        身, 問 = ([*身, m['事'][:1].upper() + m['事'][1:] + '.'], m['問'][:1].upper() + m['問'][1:])
    if not 1 <= len(身) <= 4 or re.search('\\d', 問) or (not re.match('How many\\b', 問)) or re.search(f"(?i)\\b{查.字式('每一個')}\\b", 題) or re.search('(?i)\\b(?:more than|fewer than|less than|as many|times|twice|half|dollars?)\\b|[%$/]', 題):
        return 題
    件們 = _拆(身)
    if len(件們) < 2:
        return 題
    首, 掛 = (件們[0], '')
    if (a := re.fullmatch(f"{_頭}(?P<主>(?!There\\b)[A-Z][a-z]+(?: [a-z]+)?) (?P<動>[a-z]+)(?: up)? {_數.format('幾')} (?P<物>[a-z]+(?: [a-z]+){{0,2}}?)(?P<後>(?: (?:on|in|at|along|over|around) .*)?)", 首)):
        掛 = 詞形.動詞原形(a['動']) or a['動']
        if 掛 not in {詞形.動詞原形(w) for w in re.findall('[a-z]+', 問)} or 掛 in ('have', 'be'):
            return 題
        首 = f"{a['幾']} {a['物']} were {詞形.動詞變化(掛).get('分') or a['動']}{a['後']}"
    m0 = re.fullmatch(f"{_頭}(?:There (?:are|were) )?(?:(?:An?|The) (?P<裝>[a-z]+(?: [a-z]+)?) (?:of |(?P<帶>carried|carries|held|holds|contained|contains|measured|measures|had|has|was|is) ))?{_數.format('幾')} (?P<物>[a-z]+(?: [a-z]+){{0,3}}?)(?P<後>(?: (?:of|in|on|at|near|inside|from|to|for|with|along|by|under|against|were|was|are|is|sat|hung|lay|before|after|this|that|long|arrived|[a-z]+ed|[a-z]+ing|[a-z]+)\\b.*)?)", 首)
    if not m0:
        return 題
    餘 = (m0['物'] + (m0['後'] or '')).split()
    在 = {x for w in 餘 if 詞形.查動詞(w) for x in (w, *詞形.動詞變化(詞形.動詞原形(w) or w).values()) if x}
    非 = '(?!(?:are|is|were|was|remain|remains|remained|stay|stayed|still|of)\\b)'
    q = re.match(f"How many (?P<物>[a-z]+(?: {非}[a-z]+){{0,2}})(?: of (?P<質>[a-z ]+?))? (?:still )?(?P<動>{'|'.join(sorted({'are', 'is', 'were', 'was', 'stay', 'stayed', 'remain', 'remained', 'remains', *map(re.escape, 在)}, key=len, reverse=True))})\\b(?P<後>[^?]*)\\?$", 問)
    不在 = '|'.join(載入.表('份與整體.json')['不在了'])
    if q and 詞形.動詞原形(q['動']) in ('come', 'arrive', 'go', 'enter', 'join', 'visit', 'attend', 'gather') and any((re.search('\\d', x) and q['動'] not in x for x in 身)):
        return 題
    if q and re.match(f' (?:{不在})\\b', q['後']):
        return 題
    if q and re.match(" (?:not|n't)\\b", q['後']):
        return 題
    if not q or re.match('(?i)(?:more|fewer|less)\\b', q['物']) or any((re.search(f'(?i)\\b{re.escape(w)}\\b', q['後']) for w in 載入.表('概念/一開始有幾個.json')['問一開始'])):
        return 題
    物 = _幹(q['物'].split()[-1])
    位 = next((i for i, w in enumerate(餘[:5]) if _幹(w) == 物), None)
    if 位 is None:
        return 題
    首動 = next((w for w in 餘[位 + 1:] if w not in ('are', 'were', 'was', 'is', 'been') and 詞形.查動詞(w)), '')
    首後 = ' '.join(餘[位 + 1:])
    if any((r['角色'] == '受' and r['寫的'] == '主動' for r in 語.取欄(接基本行.基本行(首.strip()[:1].upper() + 首.strip()[1:] + '.'), '角'))):
        return 題
    if re.search('\\b(?:off|out|away|past)\\b', 首後) or (首動 and 字義.進出方向(詞形.動詞原形(首動) or 首動) == '失'):
        return 題
    if q['動'] not in ('are', 'is', 'were', 'was', 'stay', 'stayed', 'remain', 'remained', 'remains') and (詞形.動詞原形(q['動']) or q['動']) != (詞形.動詞原形(首動) or 首動 or '?') or re.search('\\b(?:added|delivered|taken|removed|sold|brought|used|placed|put|moved)\\b', q['後']):
        return 題
    if (地 := re.search('\\b(?:in|on|at|inside|into) (?:the |a |his |her )(?P<地>[a-z]+(?: [a-z]+)??)(?= (?:now|then|at|by|after|on|in)\\b|$)', q['後'])) and re.search(f"\\b{re.escape(地['地'].split()[-1])} (?!(?:then|now|this|that|on|at|before|after|in|until|near|by|when|while|and|for|with)\\b|of \\d)[a-z]", 題[:題.rfind(問)]):
        return 題
    if (地 := re.search('\\b(?:in|on|at|inside|into) (?:the |a |his |her )(?:[a-z]+ )?(?P<地>[a-z]+)(?= (?:now|then)\\b|$)', q['後'])):
        在別句 = [s for s in 件們[1:] if re.search(f"\\b(?:in|on|to|into|onto|inside) (?:the|a|an|his|her) (?:[a-z]+ )?{地['地']}\\b", s)]
        if 在別句 and 地['地'] not in re.findall('[a-z]+', 首):
            return 題
    文 = [f"Tom has {m0['幾']} cards."]
    for s in 件們[1:]:
        if s[:1].islower() and 詞形.查動詞(s.split()[0]):
            s = f'They {s}'
        們 = re.findall(_數.format('a'), s)
        if len(們) != 1:
            return 題
        裡面的 = bool(re.search('(?i)\\d (?:of|from) (?:them|those|these|the)\\b', s))
        if (主 := re.fullmatch(f'{_頭}(?:[A-Z][a-z]+|(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er) [a-z]+|[Hh]e|[Ss]he|[Tt]hey) (?P<動>[a-z]+)(?P<小>(?: (?:out|off|away|down|up|in|back))?) (?:another )?(?P<幾>\\d+)(?P<又>(?: more)?)(?P<物>(?: [a-z]+)?)(?P<後>(?: (?:there|on|in|onto|into|from|off|out|down|away|to|of|at|for)\\b[^\\d]*)?)', s)):
            if 主['動'] == 'had' or 主['動'] in ('has', 'have'):
                return 題
            if (詞形.動詞原形(主['動']) or 主['動']) in _人拿的() and (not 主['小']) and (not re.search('\\b(?:from|out of|off|in|into|to|onto|on) ', 主['後'])):
                return 題
            先 = f"{主['小']}{主['後']}".strip()
            分 = 詞形.動詞變化(詞形.動詞原形(主['動']) or 主['動']).get('分') or 主['動']
            s = f"{主['幾']}{主['又']}{主['物'] or ' ' + q['物'].split()[-1]} were {分} {(先 if 先.split()[:1] != ['up'] else 先[3:])}".strip()
        k = re.fullmatch(f"{_頭}(?:another |the other |some )?{_數.format('幾')}(?: more| new| extra| other| additional)*(?P<物>(?: [a-z]+){{0,3}}?) (?P<事>(?:(?:are|were|was|is|had|have|has) )?[a-z]+(?: .*)?)", s, re.I)
        if not k:
            return 題
        字們 = f"{k['物']} {k['事']}".split()
        起 = next((i for i in range(1, min(4, len(字們))) if _幹(字們[i - 1]) == 物), None) or next((i for i, w in enumerate(字們) if w in ('are', 'were', 'was', 'is', 'had', 'have', 'has') or (i and 詞形.查動詞(w))), 0)
        if 起 == 0 and _幹(字們[0]) != 物 and (字們[0] not in ('are', 'were', 'was', 'is', 'had', 'have', 'has')) and (not 詞形.查動詞(字們[0])):
            return 題
        名, 事 = (字們[:起], 字們[起:])
        if 事 and 事[0] in 在 and (事[0] not in ('are', 'were', 'was', 'is', 'had', 'have', 'has')) and ' '.join(事[1:]) and q['後'].strip() and (not (m0['後'] or '').endswith(' '.join(事[1:]))) and (not re.search('(?i)\\b(?:more|another|additional|extra)\\b', s)):
            return 題
        if 起 == 0 and _幹(字們[0]) == 物:
            名, 事 = (字們[:1], 字們[1:])
        if not 事 or re.search('^(?:(?:are|were|was|is|had|have|has|been) )*(?:left|remain(?:s|ed|ing)?)\\.?$', ' '.join(事)):
            return 題
        if 名 and _幹(名[-1]) != 物 and (not (len(_幹(名[-1])) > 6 and 首動 and (_幹(名[-1])[:5] == (詞形.動詞原形(首動) or 首動)[:5]))):
            return 題
        if len(名) > 1 and (樣 := {*q['物'].split()[:-1]}) and (not {*名[:-1]} & 樣):
            return 題
        向 = _向(' '.join(事), '牆' if re.search('\\bon (?:the|a|an|his|her) ', f'{首} {問}') and (not __import__('概念.一進一出', fromlist=['_會自己動'])._會自己動(物)) else '')
        去 = re.search('\\b(?:(?:to|on|in|at|inside) (?:the|a|an|his|her)|(?P<入>onto|into)(?: (?:the|a|an|his|her))?) (?P<地>[a-z]+)', ' '.join(事))
        這裡 = bool(去 and re.search(f"\\b{去['地']}\\b", f'{首} {問}'))
        if 向 == '進' and 去 and (not 這裡):
            return 題
        if 這裡 and re.search(f"\\b(?:to|into|onto) (?:the |a |his |her )?{去['地']}\\b", ' '.join(事)):
            向 = '進'
        從這裡 = re.search('\\b(?:from|out of|off) (?:the|a|an|his|her) (?P<地>[a-z]+)', ' '.join(事))
        if 向 == '出' and re.search('^(?:are|is) [a-z]+$', ' '.join(事)) and (not re.search('(?i)\\b(?:left|remain\\w*|still)\\b', 問)):
            return 題
        if 從這裡 and re.search(f"\\b{從這裡['地']}\\b", f'{首} {問}'):
            向 = '出'
        if 去 and 這裡 and re.search(f"\\b(?:near|beside|outside|behind|under|next to|around) (?:the |a )?{去['地']}\\b", f'{首} {問}'):
            return 題
        if 向 == '進' and re.search('(?i)\\b(?:left|remain\\w*)\\b', 問) and (' more ' not in f' {s} '):
            return 題
        同動 = 首動 and 首動 != '' and ((詞形.動詞原形(next((w for w in 事 if w not in ('are', 'were', 'was', 'is', 'had', 'been', 'have', 'has')), '')) or '') == (詞形.動詞原形(首動) or 首動))
        if 同動 and (' more ' in f' {s} ' or ' another ' in f' {s} ') and (not re.search('\\b(?:off|out|away)\\b', ' '.join(事))) or (同動 and (not re.search('\\b(?:off|out|away|down|past|by)\\b', ' '.join(事)))):
            向 = '進'
        if 主 and 主['又'] and (向 == '出') and (not 主['小']) and (not 從這裡) and (__import__('概念.動作', fromlist=['看']).看(詞形.動詞原形(主['動']) or 主['動']).哪種 in ('放', '做出')):
            向 = '進'
        if 主 and 向 == '進' and (not 去) and (not 從這裡) and (not 主['又']) and (not 主['小']) and (__import__('概念.動作', fromlist=['看']).看(詞形.動詞原形(主['動']) or 主['動']).哪種 == '做'):
            向 = '沒變'
        if not 向 or (向 == '進' and 裡面的):
            return 題
        if 向 != '沒變':
            文.append(f"Tom {('gets' if 向 == '進' else 'loses')} {k['幾']} cards.")
    return ' '.join([*文, 'How many cards does Tom have now?'])
