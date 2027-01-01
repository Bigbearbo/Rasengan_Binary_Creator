# -*- coding: utf-8 -*-
import calendar
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式, 用處的字
import 數詞
import 文法部件
import 移轉字
import 詞形
from . import 一進一出 as 進出
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_或 = 進出._或
_母 = 數詞.分母字
_號 = 90000

class _不懂(Exception):
    pass

class _件:

    def __init__(self, 向, 量, 段, 價='', 誰=''):
        self.向, self.量, self.段, self.價, self.誰 = (向, 量, 段, 價, 誰)
        self.字, self.刻, self.後來 = (_字們(段), None, False)

def _根(w: str) -> str:
    w = w.lower()
    return 詞形.動詞原形(w) or 進出._單(w)

def _做的(原: str) -> str:
    return 文法部件.動型(原)[0] if 原 else ''
_弄少 = ('交出去', '用掉', '用錢換出去')

def _是車(名: str) -> bool:
    from 常識 import 集合
    return bool(名) and 集合.屬於(名, 'vehicle')['值'] == 1

def _是錢(名: str) -> bool:
    return '錢' in 文法部件.型別(名) and 名 not in ('pounds', 'pound')

def _字們(s: str) -> set:
    return {_根(w) for w in re.findall('[A-Za-z]+', s)}
_曜 = [x.lower() for x in calendar.day_name]
_月 = [x.lower() for x in calendar.month_name][1:]
_序 = 數詞.第幾
_一段 = '|'.join(sorted((w for w in 用處的字('一段時間') if w.isascii())))
_站 = _或(sorted({*用處的字('一段時間'), *_表['第幾個什麼']} - {'second', 'minute', 'weekday', 'weekend'}))

def _藏時刻(題: str) -> str:

    def 字(種, n) -> str:
        return f'{種}x{chr(97 + n // 26)}{chr(97 + n % 26)}'
    題 = re.sub(f'(?i)\\b(?:an|one|two|three|a few|several|\\d+) (?:{_一段})s? later,? (?:at |on |in )?(?=(\\S))', lambda m: m[0][:0] + ('At ' if m[0].rstrip().endswith('at') else 'On ' if m[0].rstrip().endswith('on') else 'Later, ' if m[0][:1].isupper() or (m[0][:1].isdigit() and re.search('(?:^|[.?] )$', m.string[:m.start()])) else 'later '), 題)
    題 = re.sub('\\b(\\d{1,2})(?::(\\d\\d))? ?([AaPp])(?:\\.[Mm]\\.|[Mm]\\b)(?P<後>(?= [A-Z]|$|\\?)?)', lambda m: 字('clock', (int(m[1]) % 12 + (12 if m[3] in 'Pp' else 0)) * 4 + int(m[2] or 0) // 15) + ('.' if m[0].endswith('.') and re.match(' [A-Z]|$', 題[m.end():]) and (not re.match(" (?:He|She|I)?'", 題[m.end():])) else ''), 題)
    題 = re.sub(f"\\b({'|'.join((w.capitalize() for w in _月))}) (\\d{{1,2}})(?:st|nd|rd|th)?\\b(?! [a-z]+s\\b)", lambda m: 字('date', _月.index(m[1].lower()) * 32 + int(m[2])), 題)
    return re.sub(f'(?i)(?<!first )(?<!second )(?<!third )(?<!fourth )(?<!last )\\b({_站}) (\\d{{1,2}})\\b(?! (?:more |extra |new |of )?[a-z]+s\\b)', lambda m: 字(m[1].lower(), int(m[2])), 題)

def _時刻(文: str):
    文 = 文.lower()
    if (m := re.search('\\b([a-z]+)x([a-z])([a-z])\\b', 文)):
        if m[1] in ('clock', 'date') or re.fullmatch(_站, m[1]):
            return (m[1], (ord(m[2]) - 97) * 26 + ord(m[3]) - 97)
    if re.search('\\bnoon\\b', 文):
        return ('clock', 48)
    if (m := re.search(f"\\b({'|'.join(_曜)})\\b", 文)):
        return ('曜', _曜.index(m[1]))
    if (m := re.search(f"\\b({'|'.join(_序)}) ({_站})\\b", 文)):
        return (m[2], _序[m[1]])
    return None

def _照時刻(問: str, 帳):
    問刻 = _時刻(re.sub('(?i)^how many\\b.*?(?=\\b(?:right|just|after|before|by|at|on|when|in|during)\\b)', '', 問))
    if not 問刻 or not any((x.刻 and x.刻[0] == 問刻[0] for x in 帳.件們)):
        return None
    刻們, 上 = ([], 帳.起刻[1] if 帳.起刻 and 帳.起刻[0] == 問刻[0] else -1)
    for x in 帳.件們:
        if x.刻 and x.刻[0] == 問刻[0]:
            if x.刻[1] < 上:
                raise _不懂('時刻倒著寫')
            上 = x.刻[1]
        elif x.後來 and 上 >= 0:
            上 += 0.5
        刻們.append(上)
    if re.search('(?i)\\bbetween\\b', 問) or (問刻[1] not in 刻們 and (帳.起刻 or ('', -1))[1] != 問刻[1] and (問刻[0] != 'clock' or any((re.search('(?i)\\b(?:by|between|before)\\b', x.段) for x in 帳.件們)) or (not any((k >= 0 for k in 刻們))))):
        raise _不懂('問的那個時候，前面沒說')
    前 = re.search('(?i)\\bbefore\\b|\\b(?:start|beginning|morning) of\\b|\\bat the (?:start|beginning)\\b', 問) is not None
    return sum((k < 問刻[1] if 前 else k <= 問刻[1] for k in 刻們))
_多幾個 = _或(sorted((w for w in {*用處的字('又一份', '比多少'), 'other'} if w.isascii())))
_子 = _或([w for w, n in 數詞.個.items() if 0 < n < 10])
_沒換到的成 = re.compile(f'(?i)\\b(?:half|halves|quarters?|(?:{_子}|a)[- ](?:{_或(_母)}))\\b|%|\\d/\\d|\\bpercent\\b')

class _讀數:

    def __init__(self, 物: str, 全文: str=''):
        self.全文 = 全文
        self.代, self.屬, self.部 = ({}, set(), set())
        頭 = re.escape(物.split()[-1])
        單 = re.escape(進出._單(物.split()[-1]))
        self.物 = 物
        那些 = f"(?:them|(?:the |his |her |its |their |my |those |these )?(?:rest|remainder|others)(?: of (?:them|(?:the |his |her |its |their )?(?:[a-z]+ )?{頭}))?|what (?:was|is|were|he had|she had|it had|they had)(?: still)? (?:left|there|remaining)(?: over)?|the (?:amount|number|money|part)(?: (?:left|remaining|that (?:was|is) left|(?:he|she|it|they) (?:had|has|have) left))?|(?:the |his |her |its |their |my |those |these |all the |all of the )(?:remaining |leftover |original )?(?:[a-z-]+ ){{0,2}}?(?:{頭}|money)(?: (?:left|remaining|still (?:left|there)|(?:that|which) (?:were|was|are|is) (?:still )?left|(?:that |which )?(?:he|she|it|they) still (?:had|has|have)(?: left)?|(?:that |which )(?:he|she|it|they) (?:had|has|have) left|(?:he|she|it|they) (?:had|has|have) left|(?:she|he|they) (?:had )?(?:made|baked|picked|had)))?|(?:the |his |her |its |their )(?:whole |entire )?{_或(_表['一整份'])}|the remaining(?: ones)?)"
        self.那些 = 那些
        self.成 = re.compile(f"\\b(?:(?P<子>{_子}|an?|\\d+)[- ]|(?P<分>\\d+/\\d+)|(?P<百>\\d+)(?:%| percent))?(?P<母>{'|'.join(_母)})?(?: of)? (?P<誰>{那些})", re.I)
        self.取 = re.compile(f'(?P<n>\\b\\d+)(?: more)? of (?P<誰>{那些})', re.I)
        self.全 = re.compile(f'\\b(?:all (?:of )?)?(?!(?:the |his |her |its |their )(?:rest|others|remainder) of (?!them\\b|(?:the |his |her |its |their )?(?:[a-z]+ )?{頭}\\b))(?P<誰>(?:the |his |her |its |their )(?:rest|others|remainder)(?: of (?:them|(?:the |his |her |its |their )?(?:[a-z]+ )?{頭}))?|(?:the|his|her|its|their) remaining (?:[a-z]+ )?{頭}|the remaining ones)\\b', re.I)
        self.頭, self.單 = (頭, 單)

    def 記(self, 量) -> str:
        號 = str(_號 + len(self.代) + 1)
        self.代[號] = 量
        return 號

    def 換(self, 句: str) -> str:

        def 成(m):
            if m['分'] and (not m['母']):
                寫 = m['分']
            elif m['百'] and (not m['母']):
                寫 = m['百'] + '%'
            elif m['母']:
                子 = {**數詞.個, **數詞.冠}.get((m['子'] or 'one').lower(), m['子'])
                寫 = f"{子}/{_母[m['母'].lower()]}"
            else:
                return m[0]
            誰 = '全' if re.search('\\b(?:original|total|all|made|baked|picked)\\b', m['誰']) else '剩' if re.search('\\b(?:rest|remain\\w*|left|leftover|others|there|still)\\b', m['誰']) else '他們' if m['誰'].lower() in ('them', 'it') else '剩' if re.match(f"(?i)(?:his|her|its|their) |.*\\b{_或(_表['一整份'])}$", m['誰']) or re.match(' (?:(?:still )?(?:in|on) (?:the|his|her|its|their) |(?:he|she|it|they) had\\b)', m.string[m.end():]) else '那些'
            形 = set(re.findall('[a-z]+', re.split(f'\\b(?:{self.頭}|{self.單})\\b', m['誰'])[0])) - {'the', 'his', 'her', 'its', 'their', 'my', 'those', 'these', 'all', 'of', 'remaining', 'leftover', 'original', 'rest', 'remainder', 'others', 'whole', 'entire'} if re.search(f'\\b(?:{self.頭}|{self.單})\\b', m['誰']) else set()
            if 形 - set(self.物.split()) and any((re.search(f'\\d+ {w} (?:{self.頭}|{self.單})\\b', self.全文) for w in 形)):
                raise _不懂('說的是其中一種的幾成')
            號 = self.記(('成', 寫, 誰))
            if re.match('(?i)(?:his|her|their) ', m['誰']):
                self.屬.add(號)
            return f'{號} {self.物}'
        句 = self.成.sub(成, 句)
        self.部 = {m['n'] for m in self.取.finditer(句)}
        句 = self.取.sub(lambda m: f"{m['n']} {self.物}", 句)
        return self.全.sub(lambda m: f"{self.記(('全',))} {self.物}", 句)

    def 量(self, 字: str):
        return self.代.get(字, ('數', 字))

def _拆(全段: str) -> list:
    全段 = re.sub('(?i)^((?:after|since|when) [^,]*?\\d+ [a-z ]*?[a-z]) (?=(?:he|she|it|they|there) (?:only )?(?:had|has|have|were|was|are) )', '\\1, ', 全段)
    截 = [x.strip() for x in re.split(',? (?:and|but|then|so|while|since|though|although|as)(?: then| later| now)? (?!\\d+ (?:of|cents)\\b)|; |, |\\bbecause ', 全段.rstrip('.')) if x.strip()]
    出, 等 = ([], '')
    for x in 截:
        if re.search('\\d', x):
            出.append(f'{等} {x}'.strip())
            等 = ''
        elif re.match('(?i)(?:at|in|on|during|by|before|after|when|then|later|that|if|next|first|second|third|the next|the following) ?', x) and (not re.search(f"\\b{_或(_表['沒說幾個'])}\\b", x)):
            等 = f'{等} {x}'.strip()
        else:
            出.append(f'{等} {x}'.strip())
            等 = ''
    return [*出, *([等] if 等 else [])]

def _有(字式子: list, 文: str) -> bool:
    return re.search(f'(?i)(?<![\\w-]){_或(字式子)}(?![\\w-])', 文) is not None

def _向(段: str, 物: str, 主: set, 處: str='', 部分: bool=False, 要做: frozenset=frozenset(), 起句: str='') -> str:
    頭 = f'(?:{re.escape(物.split()[-1])}|{re.escape(進出._單(物.split()[-1]))})'
    數 = re.search('\\d+', 段)
    if 處 and (件 := 進出._一件(段, 物, 處, '', False)) and (件[0] in ('進', '出')):
        return '多' if 件[0] == '進' else '少'
    前, 後 = (段[:數.start()], 段[數.end():])
    表 = 移轉字.動詞表()
    if _是錢(物.split()[-1]) and re.search('\\bfor $', 前):
        return '少' if any((_做的(詞形.動詞原形(w)) == '用錢換進來' for w in re.findall('[a-z]+', 前))) and re.search('\\b(?:he|she|they|[A-Z][a-z]+)\\b', 前) else ''
    if _是錢(物.split()[-1]) and re.match(f' (?:{re.escape(物.split()[-1])}|{re.escape(進出._單(物.split()[-1]))})(?: worth)? (?:of )?(?!to\\b|for\\b|from\\b|on\\b|in\\b|at\\b|more\\b|and\\b|back\\b|left\\b)[a-z]', 後):
        做 = {詞形.動詞原形(w.lower()) for w in re.findall('[A-Za-z]+', 前)}
        if 主 and (not {w.lower() for w in re.findall('[A-Za-z]+', 前)} & (主 | set(_表['代名詞']))) and re.match('\\W*(?:then )?(?:[A-Z]|his |her |their |the |a )', 前) and (not re.match('(?i)\\W*(?:at|in|on|then|after|later|next)\\b', 前)):
            return ''
        return '少' if 做 & {'buy', 'purchase', 'spend'} else '多' if 做 & {'sell', 'earn'} else ''
    if re.search(f'^(?: (?:more|other|new|old|[a-z]+))*? ?(?:{頭} )?(?:have |has |had )?(?:been )?\\b(?:were|was|been|are|is|got(?! (?:on|off|in|out|into|back|away)\\b)) (?:[a-z]+ly )?[a-z]+', 後) and (not re.search('\\b(?:who|that|which)\\b', 後)) and (not re.search('\\b(?:he|she|it|they|had|bought|sold)\\b *$', 前)):
        動 = re.search('\\b(?:were|was|been|are|is|got) (?:[a-z]+ly )?([a-z]+)((?: (?:out|away|off|up|down|in|back)(?! (?:the|a|an|his|her|their|[A-Z][a-z]+)\\b))?)', 後)
        原 = 詞形.動詞原形(動[1]) or ''
        片 = f'{原}{動[2]}'
        if 動[1].endswith('ing') and 動[1] != 'being' and (原 != 'leave') and (not {原, 片} & {*移轉字.地方字('自己走'), *移轉字.地方字('自己來')}):
            return ''
        if any((re.search(f'(?i)\\b(?:to|by) {re.escape(w)}\\b', 後) for w in 主 - {'owner', 'staff'})):
            給我 = any((re.search(f'(?i)\\bto {re.escape(w)}\\b', 後) for w in 主))
            return '多' if 給我 or (_做的(原) in ('用錢換進來', '拿到') and (not re.search('\\bto\\b', 後))) else '少'
        if 部分 and _做的(原) == '做出' or (原 == 'return' and (not 處) and (not re.search('\\bto\\b', 後))):
            return ''
        if not 處 and re.search('\\bby (?!(?:%s)\\b)' % '|'.join(map(re.escape, 主 or {'x'})), 後) and (not 部分):
            return ''
        if 動[2].strip() in ('out', 'away', 'off'):
            return '少'
        if _做的(原) == '拿到' and 原 not in ('take', 'borrow', 'steal') or 原 == 'order':
            return ''
        if re.search('\\bto (?:him|her|them)\\b', 後) or 動[2].strip() in ('in', 'back'):
            return '多'
        if (_做的(原) in ('交出去', '用錢換進來', '拿到') or 原 in ('deliver', 'ship')) and (not 動[2]) and (not re.search('\\b(?:to|by|from) ', 後)):
            return '多' if 原 == 'deliver' else '少' if 原 in ('take', 'ship', 'borrow') else ''
        for x in (片, 原):
            if x in 移轉字.地方字('放進來') or (表.get(x, ('', ''))[1] == '得' and 原 not in ('buy', 'take')):
                return '多'
            if x in 移轉字.地方字('拿出去') or 表.get(x, ('', ''))[1] == '失':
                return '少'
        return ''
    東後 = re.sub(f'^(?: (?!(?:were|was|had|have|has|who|that|in|on|at|to|from|of)\\b)[a-z-]+){{0,3}}? {頭}\\b', '', 後)
    if (m := re.match('^(?: (?:more|other|new|people|ones))*? ?(?P<動>[a-z]+)(?P<小>(?: (?:out|away|off|up|down|in|back|on))?)', 東後)):
        原 = 詞形.動詞原形(m['動']) or ''
        片 = f"{原}{m['小']}"
        if 處 and _前面沒動詞(前) and re.search('\\b(?:to|into|onto|from|out of) ', 後) and (not re.search(f'\\b{re.escape(處)}\\b', 後)):
            return ''
        if _前面沒動詞(前):
            if 原 == 'arrive':
                return '多'
            if 原 == 'join' and 進出._是人(物.split()[-1]) and (not re.search('\\b(?:the|a) [a-z]+$', 後)):
                return '多'
            if 原 in 移轉字.地方字('說不準') or (原 in 移轉字.地方字('不變') and 原 not in 移轉字.地方字('壞了少了')):
                return ''
            if 片 in 移轉字.地方字('自己走') or (原 in 移轉字.地方字('自己走') and (not m['小'].strip())) or 原 in ('break', 'die', 'pop', 'melt', 'spoil', 'rot', 'wilt', 'crack') or (表.get(片, ('', ''))[1] == '失' and (not 後.split()[-1:] == [m['動']])):
                return '少'
            if 片 in 移轉字.地方字('自己來') or 原 in 移轉字.地方字('自己來'):
                return '多'
    if (m := re.search('\\b(?:was|were|is|are) (?:then |also )?([a-z]+) (?:an?other |about )?$', 前)):
        return '多' if (_做的(詞形.動詞原形(m[1])) == '交出去' or m[1] in ('tossed', 'passed')) and {w.lower() for w in re.findall('[A-Za-z]+', 前)} & (主 | set(_表['代名詞'])) else ''
    這裡 = {處, *_在哪字(起句)} - {''}
    if 這裡 and (往 := re.search('\\b(into|onto|to|in|on|out of|from|off) (?:(?:the|his|her|their|its|that|this) )?(?:same |very same )?(?:[a-z]+ )?([a-z]+)\\b(?=$|[ ,])', 後)) and (_根(往[2]) in {_根(w) for w in 這裡}) and re.search('[a-z]', 前):
        return '少' if 往[1] in ('out of', 'from', 'off') else '多' if 往[1] in ('into', 'onto', 'to') or not 部分 else ''
    詞 = re.findall("[A-Za-z']+", 前)
    給他 = bool(詞) and 詞[-1].lower() in ('him', 'her', 'them', 'it', 'me') or (len(詞) > 1 and 詞[-1].lower() in 主)
    if 給他 and (m := re.search('(?i)\\b(?:his|her|their|the|a) ([a-z]+)(?: [A-Z][a-z]+)? (?:then |also |later )?(gave|gives|handed|hands|sent|sends|brought|brings|mailed|mails|bought|buys|lent|lends) (?:him|her|them)$', 前.rstrip())) and (m[1].lower() not in 主):
        return '多'
    if re.search('(?i)\\b(?:his|her|their) [a-z]+(?: [A-Z][a-z]+)? [a-z]+ed (?:him|her|them) with $', 前):
        return '多'
    for i in range(len(詞) - 1, -1, -1):
        w = 詞[i].lower()
        原 = 詞形.動詞原形(w)
        if not 原 or (原 == w and w not in 表 and (w not in _表['留著']) and (_做的(w) != '放') and (' '.join(詞[i + 1:i + 2]).lower() not in ('off', 'out', 'away'))) or (詞形.查動詞(w) is None and w != 'sawed') or (w in ('his', 'her', 'its', 'was', 'were', 'is', 'are')):
            continue
        小 = ' '.join(詞[i + 1:i + 2]) if 詞[i + 1:i + 2] and 詞[i + 1].lower() in ('out', 'away', 'off', 'up', 'down', 'back', 'in', 'aside') else ''
        尾小 = m2[1] if (m2 := re.search(f'{頭} (out|away|off|up|down|back|aside)\\b', 後)) else ''
        做 = next((x for x in reversed(詞[:i]) if x.lower() not in ('then', 'also', 'only', 'later', 'first', 'has', 'had', 'have', 'just', 'again', 'next', 'soon', 'already', 'even')), '').lower()
        自己 = not 做 or not 主 or 做 in 主 or (做 in _表['代名詞']) or (not 前[:1].strip())
        if 原 in 移轉字.地方字('不變') or 原 in _表['做完一件少一件']:
            if 原 in 要做 and 自己:
                return '少'
            if 原 in 要做:
                return ''
        if (原 in 移轉字.地方字('說不準') or (原 in 移轉字.地方字('不變') and 原 not in 移轉字.地方字('壞了少了'))) and (not 小) and (not 尾小):
            return ''
        if _做的(原) == '放' and 表.get(原, ('', ''))[1] != '得' and (not (處 and re.search(f'\\b{re.escape(處)}\\b', 後))) and (not 小) and (not 尾小) and (not re.search('\\b(?:for sale|aside)\\b', 後)):
            return ''
        import 句子成分
        不自己名 = not 自己 and 句子成分.是人名(做.capitalize()) and (not re.search(f'(?i)\\b(?:the|a|his|her|their) (?:[a-z]+ )?{re.escape(做)}\\b', 段))
        if not 自己 and 處 and 句子成分.是人名(做.capitalize()) and (not re.search(f'(?i)\\b(?:the|a|his|her|their) {re.escape(做)}\\b', 段)) and (not 部分) and (not re.search('\\b(?:from|there)\\b', 後)):
            return ''
        if 原 == 'add' and (處 or not re.search('\\bto (?:his|her|the|their) ', 後)):
            return '多'
        if 原 in ('buy', 'purchase', 'order') and 處 and (not 自己) and (做 not in 進出._表['自己人']) and (not 句子成分.是人名(做.capitalize())) and (not re.search('\\b(?:for|at|from) (?:the |a )', 後.replace(f'from the {處}', ''))):
            return '少'
        if (小 or 尾小) and f'{原} {小 or 尾小}' in 移轉字.地方字('放進來') and (處 or not 自己) and (not _是車(處)):
            return '多'
        if 原 == 'bring' and 自己 and (not 處) and re.search('\\bfrom ', 後):
            return ''
        if 不自己名 and (not 給他) and (not 部分) and (not 處):
            return ''
        if 部分 and _做的(原) == '做出' and (原 in _字們(起句)):
            return ''
        for x in (f'{原} {小}'.strip(), f'{原} {尾小}'.strip(), 原):
            if 尾小 in ('off', 'out', 'away') and 表.get(原, ('', ''))[1] != '得' or (小 in ('off', 'away') and 表.get(原, ('', ''))[1] != '得'):
                return '少'
            if x in _表['留著']:
                return '留' if 自己 else ''
            得失 = 表.get(x, ('', ''))[1] or ('失' if x in 移轉字.地方字('別人弄少的') else '')
            if not 得失 and x in 移轉字.地方字('拿出去'):
                得失 = '失'
            if not 得失 and x in 移轉字.地方字('放進來'):
                得失 = '得'
            if 得失 == '看介詞':
                if 原 in ('take', 'borrow', 'pick') and (not 自己) or (re.search('\\b(?:to|out of) ', 後) and 原 != 'pick') or 小 in ('out', 'away') or (尾小 in ('out', 'away', 'off')):
                    得失 = '失'
                elif re.search('\\bfrom (?:his|her|a|the|their) ', 後) or 原 == 'pick':
                    得失 = '得'
                else:
                    得失 = ''
            if not 自己 and (not 給他) and (not 部分) and (not 處) and (原 not in ('add', 'bring', 'deliver')) and (原 not in 移轉字.地方字('別人弄少的')) and (_做的(原) != '用掉'):
                return ''
            if not 自己 and re.search('\\b(?:another|different|other) [a-z]+$|\\b(?:his|her|their) own\\b', 後):
                return ''
            if x == 'add' and re.search('\\bto (?:his|her|the|their) ', 後) and (not 處):
                return ''
            if 得失 == '失':
                return '多' if 給他 and (not 自己) and (_做的(原) in ('交出去', '用錢換出去')) else '少'
            if 得失 == '得' and 部分 and (_做的(原) == '做出'):
                return '少' if re.search('\\b(?:onto|into|on|to|for) ', 後) else ''
            if 得失 == '得' and (要 := re.search('\\bto ([a-z]+)\\b', 後)) and (表.get(要[1], ('', ''))[1] == '失' or _做的(要[1]) in (*_弄少, '放') or 要[1] in ('return', 'share', 'bring')):
                return ''
            if 得失 == '得':
                return '多' if 自己 or 原 in ('add', 'bring', 'put', 'deliver') else '少' if _做的(原) in ('用錢換進來', '拿到') else ''
        return ''
    return ''

def _前面沒動詞(前: str) -> bool:
    return re.fullmatch('(?i)\\W*(?:(?:at|in|on|by|during|after|before|then|later|next|first|when|and)\\b.*)?', 前) is not None and (not any((詞形.動詞原形(w) not in (None, w) and (not 進出._是時候(w)) for w in re.findall('[a-z]+', 前.lower()))))

def _看去哪(段: str, n: str, 後: str, 部分: bool, 物: str) -> str:
    前 = 段[:段.find(n)]
    做們 = [詞形.動詞原形(w) for w in re.findall('[a-z]+', 前) if 詞形.動詞原形(w) not in (None, 'be', 'have', 'do')]
    if _前面沒動詞(前) and re.search('(?:^| )(?:went|slipped|rolled|landed|flew|fell|disappeared|slid|bounced) (?:missing|into|onto|behind|over|under|out|down|away|off)\\b', 後):
        return '少'
    if not 部分 and _有(['extra', 'additional', 'new'], 後[:30]) and 做們 and (_做的(做們[-1]) in ('做', '做出')):
        return '多'
    自己放 = re.match('(?i)\\W*(?:(?:at|in|on|during|by|after|before|later|then|first|next)\\b[^A-Z]*? )?(?:he|she|they|i) [a-z]+ $', 前) is not None
    if 做們 and 自己放 and (做們[-1] == 'feed') and re.search('\\binto ', 後):
        return '少'
    if 部分 and 做們 and (變 := re.search('\\bto ([a-z]+) (?:a|an|the|some|his|her)\\b', 後)) and (_做的(變[1]) == '做出'):
        return '少'
    if not 做們 or 做們[-1] in 移轉字.地方字('說不準') | 移轉字.地方字('不變'):
        return ''
    類 = _做的(做們[-1])
    尾 = re.search('\\b(?:into|onto|to|under|behind|beside|along|with|for|inside) ', 後)
    if 部分 and 類 == '放':
        return ''
    if 部分 and 尾 and (not re.search('\\bback\\b', 後)) or (部分 and (變 := re.search('\\bto ([a-z]+) (?:a|an|the|some|his|her)\\b', 後)) and (_做的(變[1]) == '做出')):
        return '少'
    多 = _有(['more', 'extra', 'additional', 'fresh', 'spare', 'new', 'brand-new'], 後[:30])
    if not 部分 and 多 and (類 not in ('用掉', '交出去', '用錢換出去', '用錢換進來', '拿到')):
        return '多'
    if not 部分 and (not 多) and 自己放 and (類 not in ('用錢換進來', '拿到', '做出', '有')) and re.search('\\b(?:into|onto|along|under|behind) ', 後):
        return '少'
    return ''

def _是有(段: str) -> bool:
    前 = re.split('\\d', 段, maxsplit=1)[0].strip()
    詞 = [w.lower() for w in re.findall("[A-Za-z']+", 前)]
    if re.search('(?i)\\b(?:start|begin|leave|open|arrive|set out|set off)[a-z]*\\b[^,\\d]* with$|\\b(?:left|began|set out|set off)\\b[^,\\d]* with$', 前):
        return True
    if re.search('(?i)\\bthere (?:were|was|are|is)(?: only| still)?$', 前):
        return True
    for i in range(len(詞) - 1, -1, -1):
        原 = 詞形.動詞原形(詞[i]) or (詞[i] if 詞[i] in ('have', 'are') else None)
        if 詞[i] in ('have', 'are'):
            return True
        if 詞[i] in ('been',):
            continue
        if 原 and (原 != 詞[i] or 詞[i] in ('have',)) and (詞形.查動詞(詞[i]) is not None):
            return 原 in _表['有的動詞'] or f"{原} {' '.join(詞[i + 1:i + 3])}".strip() in _表['有的動詞'] or f"{原} {' '.join(詞[i + 1:i + 2])}".strip() in _表['有的動詞']
    return False

class _帳:

    def __init__(self):
        self.態, self.旁 = (False, [])
        self.放, self.起刻 = (False, None)
        self.起, self.起句, self.件們, self.末, self.主, self.處 = (None, '', [], None, set(), '')

def _別人的(身: list, 物: str, 問: str) -> set:
    import 句子成分
    問人 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', 問[4:]) if 句子成分.是人名(w)}
    if len(問人) != 1:
        return set()
    出 = set()
    for 句 in 身:
        for 段 in _拆(句):
            if len(re.findall('\\d+', 段)) == 1 and _是有(段):
                名 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', re.split('\\d', 段)[0]) if 句子成分.是人名(w)}
                if 名 and (not 名 & 問人):
                    出 |= 名
    return 出

def _動到誰的(段: str) -> str:
    import 接基本行
    import 補空格
    import 螺旋語 as 語
    行 = 接基本行.基本行(段.strip().rstrip('.') + '.')
    角, 詞, 代 = (語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d for d in 語.取欄(行, '代')})
    主 = {r['號']: r['誰'] for r in 角 if r['角色'] == '主'}
    屬 = {r['號']: r['誰'] for r in 角 if r['角色'] == '屬' and r['誰'] in 代}
    其中 = {d['跟'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '其中'}
    for r in 角:
        if r['角色'] not in ('受', '從') or r['誰'] not in 屬 or 主.get(r['號']) not in {**詞, **代}:
            continue
        他, 的 = (主[r['號']], 代[屬[r['誰']]]['原字'])
        if r['角色'] == '受' and r['誰'] not in 其中:
            continue
        if 他 in 詞 and 補空格.不會是他(詞[他]['原字'], 的):
            return '動的是別人的，不是這本帳'
        if r['角色'] == '從' and 詞[r['誰']]['型別'] in ('容器', '東西') and (not any((q['號'] == r['號'] and q['角色'] == '到' for q in 角))) and ({d['類'] for d in 語.取欄(行, '類') if d['號'] == r['號']} <= {'拿到'}):
            return '從自己的包包拿出來，手上沒有變多'
    return ''

def _是別人的事(段: str, 別: set, 上別: bool, 問: str, 物: str):
    前 = re.sub('(?i)^\\W*(?:first|then|later|next|after that|finally|afterwards?|(?:at|in|on|during|before|after) (?!giving|losing|buying|selling)[^,]*?),? (?=he |she |[A-Z]|his |her )', '', re.split('\\d', 段)[0])
    問人 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', 問[4:])}
    頭 = re.match('\\W*(?:(?:[Hh]is|[Hh]er|[Tt]he|[Aa]) )?(?:[a-z]+ )*?([A-Z][a-z]+|he|she|He|She)\\b', 前)
    if 頭 and 頭[1].lower() in 別:
        是 = True
    elif 頭 and 頭[1].lower() in 問人:
        是 = False
    elif 頭 and 頭[1].lower() in ('he', 'she') or not re.search('[a-z]{2,}', 前) or (not 頭 and re.match('\\W*(?:[a-z]+(?:ed|t|ve|d|k|s|ing|w)|(?:[Aa]fter|[Bb]efore) [a-z]+ing)\\b', 前)):
        if re.match('\\W*\\d', 段) and (not _沒動詞(re.split('\\d+', 段, maxsplit=1)[1], 物)):
            raise _不懂('兩個人都有，這件是誰的，沒說')
        是 = 上別
    elif not re.search('\\d', 段):
        return 上別
    else:
        raise _不懂('兩個人都有，這件是誰的，沒說')
    我 = _或(sorted(問人) or ['x'])
    if 是 and re.search(f'(?i)\\b(?:gave|gives|sent|sends|handed|hands|passed|passes|tossed|tosses) (?:{我} \\d+ [a-z ]+$|\\d+ [a-z ]+? to {我}\\b(?! and))', 段):
        return '給我'
    if 是 and re.search(f'(?i)\\b{我}\\b', 段):
        raise _不懂('兩個人之間換手')
    if 是 and (not _是有(段)) and re.search('\\b(?:her|him|them)\\b', 段) and re.search('\\b(?:gave|gives|lent|sent|took|borrowed|handed)\\b', 段):
        raise _不懂('兩個人之間換手')
    return 是

def _不同樣(後: str, 物: str) -> bool:
    頭 = {物.split()[-1], 進出._單(物.split()[-1])}
    詞 = [w.lower() for w in re.findall('[A-Za-z-]+', 後)[:4]]
    詞 = 詞[:next((i for i, w in enumerate(詞) if w in 字式_介), len(詞))]
    到 = next((i for i, w in enumerate(詞) if w in 頭), None)
    if 到 is not None:
        問修, 修 = (set(物.split()[:-1]), set(詞[:到]) - {'more', 'new', 'extra', 'other', 'of', 'his', 'her', 'the', 'their'})
        from 字義 import _是人的說法
        return bool(問修 and 修 and (not 問修 & 修) and all((_是顏色類(w) for w in 修 | 問修)))
    名 = next((w for w in 詞 if w.endswith('s') and 進出._單(w) != w and (w not in 字式_介)), '')
    if not 名 or 進出._單(名) in _表['裝東西的'] or 進出._是人(名):
        return False
    from 大類小類 import _是一種
    甲, 乙 = (進出._單(名), 進出._單(物.split()[-1]))
    return not _是一種(甲, 乙) and (not _是一種(乙, 甲)) and (not 乙.endswith(甲)) and (not 甲.endswith(乙))

def _是顏色類(w: str) -> bool:
    return w in {'red', 'blue', 'green', 'yellow', 'black', 'white', 'pink', 'purple', 'orange', 'brown', 'gray', 'gold', 'silver'} or w.endswith('berry') or w in _表['對著說的']

def _讀帳(身: list, 物: str, 問: str) -> tuple:
    帳, 數 = (_帳(), _讀數(物, ' '.join(身)))
    上向 = 上動 = ''
    if (不是自己的 := next((w for 句 in 身 if (w := _動到誰的(句))), '')):
        raise _不懂(不是自己的)
    別, 上別, 想過, 另種, 別物 = (_別人的(身, 物, 問), False, False, False, set())
    頭單 = 進出._單(物.split()[-1])
    錢 = 頭單 == 'dollar'
    if _有(_表['不是真的'], ' '.join(身)) or re.search('\\w if\\b', ' '.join(身)):
        raise _不懂('說的不是真的做了')
    for 句 in 身:
        頭段 = _拆(數.換(句))
        if (有的 := next((x for x in 頭段 if len(re.findall('\\d+', x)) == 1 and _是有(x) and _說的是(re.split('\\d+', x, maxsplit=1)[1], 物)), None)):
            帳.主, 帳.處 = (_主們(有的), _處(有的))
            break
    數 = _讀數(物, ' '.join(身))
    修們 = []
    容處 = 起的句 = ''
    別的們 = False
    for i, 句 in enumerate(身):
        頭時 = 在做[0] if (在做 := re.match('(?i)(?:at|during) (?:an?|the|his|her|their) [a-z]+(?: [a-z]+)?(?=,)', 句)) else ''
        if (m := re.search(f'\\b(?:an?|the|his|her) (?:[a-z]+ )?([a-z]+) of (?=\\d+ (?:[a-z-]+ ){{0,3}}?{re.escape(物.split()[-1])}\\b)', 句)):
            if '容器' in 文法部件.型別(m[1]):
                句, 容處 = (句[:m.start()] + 句[m.end():], 容處 or m[1])
        句 = re.sub(f'\\b(?:an?|the) (\\d+)-{re.escape(頭單)} (?:pack|box|bag|set)\\b', f'\\1 {物.split()[-1]}', 句)
        換了 = 數.換(句)
        換了 = re.sub(f'(\\b9\\d{{4}} {re.escape(物)}) (?:still |now )?(?:in|on|at) (?:the|his|her|its|their) (?:[a-z]+ )?([a-z]+)(?= |$|[.,])', lambda m: m[0] if 進出._是時候(m[2]) or m[2] in 用處的字('一天裡的時段', '一段時間') else m[1] if not 帳.起句 or _根(m[2]) in _字們(帳.起句) or (not _在哪字(帳.起句)) else f'{m[1]} @', 換了)
        if '@' in 換了:
            raise _不懂('說的是另一個地方的幾成')
        if _沒換到的成.search(換了):
            raise _不懂('有一個幾成沒讀到')
        段們 = _拆(換了)
        句事 = 前有 = ''
        句刻 = None
        for k, 段 in enumerate(段們):
            if 容處 and 帳.起句 and (容處 not in 帳.起句):
                帳.起句 += f' in the {容處}'
            後來 = not _時刻(段) and re.match('(?i)\\W*(?:then|later|next|after that|afterwards?)\\b', 段) is not None
            句刻 = _時刻(段) or 句刻
            段 = re.sub('^(?:First|Next|Then|Later|Finally) (?=[A-Z])', '', 段)
            給我 = False
            if (剩給 := re.match('\\W*leaving ([A-Z][a-z]+) with\\b', 段)) and 剩給[1] not in 問:
                raise _不懂('後來有幾個的是別人')
            if 別 or 上別:
                誰的 = _是別人的事(段, 別, 上別, 問, 物)
                上別 = bool(誰的)
                if 上別 and 誰的 != '給我':
                    continue
                給我 = 誰的 == '給我'
            if _有(_表['只是想'], 段):
                想過 = True
                continue
            if re.search("n't\\b", 段) or _有(_表['沒做'], 段):
                if not re.search('\\d', 段) and (想過 or 句事 == '少' or 帳.起 is None):
                    continue
                raise _不懂('說的是沒做')
            if re.search('\\d', 段) and 物.split()[-1].endswith('shells'):
                段 = re.sub('\\bshells\\b', 物.split()[-1], 段)
            段 = re.sub('^(?:Finally|Next|Then|Later|Afterward|Afterwards|First|Unfortunately|Luckily|Suddenly) (?=[a-z])', '', 段)
            if (m := re.match('(?i)((?:at|in|on|during|by|after|later) [^\\d,]*?(?:first|second|third|last|next|monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|noon|night|day|week|street|stop)\\b(?: street| stop| day| week)?)', 段)):
                頭時 = m[1]
            段 = re.sub('^(?:if|when|once|after|suppose) ', '', 段, flags=re.I)
            價 = ''
            if (m := re.search('(?:them )?(?:each |all )?for (\\d+(?:\\.\\d+)?) dollars (?:each|apiece|per [a-z]+)|each for (\\d+(?:\\.\\d+)?) dollars|(?:at|for) (\\d+(?:\\.\\d+)?) dollars (?:each|apiece)', 段)):
                if 錢:
                    raise _不懂('賣多少錢')
                價, 段 = (m[1] or m[2] or m[3], (段[:m.start()] + 段[m.end():]).strip())
            if 帳.起 is None and (m := re.search('\\bthe \\d+ ([a-z]+)\\b', 段)) and 進出._是人(m[1]) and (not 進出._是人(物.split()[-1])) and (頭單 not in _字們(段)):
                continue
            數們 = re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w.])', 段)
            if not 數們 and (別名 := re.match('(?:The|His|Her|Their|Some) (?:[a-z]+ )?([a-z]+s) (?:are|were)\\b', 段)) and (別名[1] != 物.split()[-1]) and (not 進出._是人(別名[1])):
                別的們 = True
            if not 數們:
                if _有([x for x in _表['不碰'] if x not in ('than', 'both', 'same', 'less', 'a day', 'a week', 'a month', 'but')], 段):
                    raise _不懂(段)
                字 = _字們(段)
                if 帳.起 is not None:
                    帳.旁.append((len(帳.件們), 字))
                if (m := re.search('\\b(?:rest|remainder) of (?:the |his |her |their )?(?:[a-z]+ )?([a-z]+)\\b', 段)) and m[1] not in ('them', 物.split()[-1], 頭單):
                    continue
                if 帳.起 is not None and 句事 == '多' and re.search('\\b(?:added|adds|put|puts|placed|set|piled) (?:them|those) (?:in|on|to|into|onto)\\b', 段) or (句事 == '少' and re.match('(?:went|goes|rolled|fell) (?:into|in|down|away|out|off)\\b', 段)):
                    continue
                if 帳.起 is not None and 句事 and re.search('\\bthem\\b', 段):
                    丟 = re.search('\\b(?:away|out|home)\\b', 段) is not None
                    做們 = {詞形.動詞原形(w) for w in re.findall('[a-z]+', 段)} - {None}
                    if 句事 == '少' and (re.search('\\b(?:took|takes) them home\\b', 段) or any((_做的(w) in _弄少 or w in ('toss', 'recycle') for w in 做們))) and (not re.search('\\bback\\b|\\ball\\b', 段)) or (句事 == '起' and (not 丟) and any((_做的(w) == '放' or w in 移轉字.地方字('不變') or w in _表['留著'] for w in 做們))):
                        continue
                if 帳.起 is not None and (re.fullmatch('(?:some |a few |many )?[a-z]+s', 段) and 頭單 != 進出._單(段.split()[-1]) or re.match('(?i)together\\b|all of\\b|both\\b', 段)):
                    raise _不懂(段)
                if 帳.起 is not None and re.fullmatch('(?:to )?[A-Z][a-z]+', 段) and (not re.search('ly$|^(?:Next|Then|Later|Afterward|Afterwards|First)$', 段)):
                    raise _不懂(段)
                if 帳.起 is not None and 頭單 in 字 and (not _有(_表['沒說幾個'], 段)) and any((移轉字.動詞表().get(詞形.動詞原形(w) or w, ('', ''))[1] in ('得', '失') for w in re.findall('[a-z]+', 段))) and (not re.search('\\b(?:to|that|who|which) [a-z]+', 段)):
                    raise _不懂(段)
                if 帳.起 is not None and 進出._是人(物.split()[-1]) and (走 := re.search('(?:^|\\b(?:then|and) )(?:(?:[Aa]n?|[Oo]ne|[Aa]nother|[Tt]he) (?P<誰>[a-z]+)|[A-Z][a-z]+) (?:[a-z]+ )?(?P<動>[a-z]+)\\b', 段)) and (not 走['誰'] or 進出._是人(走['誰'])) and any((詞形.動詞原形(w) in 移轉字.地方字('自己走') | 移轉字.地方字('自己來') | {'get', 'go', 'come'} for w in re.findall('[a-z]+', 段))):
                    raise _不懂(段)
                if 帳.起 is not None and (想過 or re.search('\\bwithout [a-z]+ing\\b', 段)) and re.search('\\b(?:them|every|all|it)\\b', 段):
                    continue
                if 帳.起 is not None and (not _有(_表['沒說幾個'], 段)) and re.search('\\bthem\\b', 段) and (做們 := ({詞形.動詞原形(w) for w in re.findall('[a-z]+', 段)} - {None, 'be'})) and (做們 <= 移轉字.地方字('不變') | set(_表['留著'])):
                    continue
                if 帳.起 is not None and (not _有(_表['沒說幾個'], 段)) and re.search('\\b(?:them|all)\\b', 段) and (not re.search('\\btakes? them home$|\\btook them home$', 段)):
                    raise _不懂(段)
                if 帳.起 is not None and (not _有(_表['沒說幾個'], 段)) and (_有(_表['零數字的危險'], 段) and (not re.search('\\btakes? them home$|\\btook them home$', 段)) and any((詞形.動詞原形(w) in 移轉字.動詞表() or 詞形.動詞原形(w) in _表['留著'] for w in re.findall('[a-z]+', 段))) or (進出._是人(物.split()[-1]) and any((詞形.動詞原形(w) in 移轉字.地方字('自己走') | 移轉字.地方字('自己來') | {'go', 'come', 'leave'} for w in re.findall('[a-z]+', 段))) and re.search('(?:^|\\b(?:a|an|the) [a-z ]*|[A-Z][a-z]+ )[a-z]+', 段) and (not re.search('\\b(?:stop|bus|train|station)\\b', 段)))):
                    raise _不懂(段)
                if 帳.起 is not None and re.search('\\bsome\\b', 段) and (頭單 not in 字) and 上向 and (not re.search('\\bsome [a-z]+s\\b', 段)):
                    帳.件們.append(_件(上向, ('x',), 段))
                    continue
                if re.search('\\b(?:was|were|is|are) [a-z]+ing\\b', 段) and 帳.起 is None and (帳.末 is None) or re.search('\\b(?:decided|wants?|wanted|planned|plans?|going|hoped) to\\b', 段):
                    continue
                if 帳.起 is None and (not 帳.件們) and re.search(f"\\b(?:an?|the) (?:[a-z-]+ )?{_或(_表['一堆不知幾個'])} (?:of|with|full of) (?:[a-z]+ ){{0,3}}{re.escape(物.split()[-1])}\\b", 段):
                    帳.起, 帳.起句, 上向 = (('x',), 段, '多')
                    帳.起刻 = 句刻
                    起的句 = 句
                    句事 = '起'
                    帳.主 |= _主們(段)
                    帳.處 = 帳.處 or _處(段 + ' 1')
                    continue
                if _有(_表['沒說幾個'], 段) and (頭單 in 字 or re.search('\\bsome of (?:them|it)\\b', 段)):
                    向 = _向(re.sub(f"(?i)\\b{_或(_表['沒說幾個'])}(?: of (?:them|his|her|the|their|its))?", '1', 段, count=1), 物, 帳.主, 帳.處)
                    if 帳.起 is None and (not 帳.件們) and (_是有(re.sub(f"(?i)\\b{_或(_表['沒說幾個'])}", '1', 段, count=1)) or 向 == '多' or re.search(f'\\b{頭單}\\w* (?:were|was|are) (?:on|in|at) ', 段) or (向 != '少' and re.search(f'\\bsome (?:[a-z-]+ ){{0,2}}{re.escape(物.split()[-1])} (?:in|on|onto|into|inside)\\b', 段))):
                        帳.起, 帳.起句 = (('x',), 段)
                        帳.主 |= _主們(段)
                        帳.處 = 帳.處 or _處(段)
                    elif 向 in ('多', '少'):
                        帳.件們.append(_件(向, ('x',), 段))
                        句事, 帳.件們[-1].刻 = (向, 句刻)
                        上向, 上動 = (向, ' '.join((w for w in re.findall('[a-z]+', 段) if 詞形.動詞原形(w) in 移轉字.動詞表() and 詞形.動詞原形(w) != w)))
                    else:
                        raise _不懂(段)
                elif 帳.起 is not None and re.search('\\b(?:them|it all|everything|all|entire|whole)\\b', 段) and any((移轉字.動詞表().get(詞形.動詞原形(w) or '', ('', ''))[1] in ('得', '失') for w in re.findall('[a-z]+', 段))):
                    raise _不懂(段)
                continue
            if len(數們) > 1 or _有(_表['不碰'], 段):
                raise _不懂(段)
            n = 數們[0]
            if re.search(f'\\ball {n}\\b', 段):
                if 帳.起 == ('數', n) and (not 帳.件們):
                    continue
                raise _不懂(段)
            if re.search(f'\\b(?:those|these) {n}\\b', 段):
                if 句事 == '少' and 帳.件們 and (帳.件們[-1].量 == ('數', n)):
                    continue
                raise _不懂(段)
            後 = 段[re.search(f'(?<![\\w.]){re.escape(n)}(?![\\w.])', 段).end():]
            if (容 := next((w for w in re.findall('[a-z]+', 後)[:3] if w.endswith('s')), '')) and 進出._單(容) in _表['裝東西的'] and (進出._單(容) not in 頭單) and (not re.search(f'\\b(?:{re.escape(物.split()[-1])}|{re.escape(頭單)})\\b', 後)):
                raise _不懂(段)
            態 = 進出._或(進出._表['壞了還在'] + ['deflated', 'bruised'])
            if 帳.起 is not None and re.match(f'(?: [a-z-]+){{0,3}}? (?:(?:are|is|were|was|got) {態}$|(?:have|has|had) [a-z]+ [a-z]+s$)', 後):
                字 = {w for w in re.findall('[a-z]+', 後)}
                if re.search('\\bnot\\b|\\bun[a-z]+ed\\b|\\bunbroken\\b|\\bgood\\b', 問) or 字 & set(re.findall('[a-z]+', 問)) - {'the', 'a', 'in', 'are', 'have', 'of', 物.split()[-1], 'has', 'had', 'were'} - set(物.split()):
                    raise _不懂('問到樣子了')
                帳.態 = True
                continue
            if 帳.起 is None and 前有 and (not _不同樣(後, 物)) and _沒動詞(後, 物) and (not re.search('[A-Za-z]', 段[:段.find(n)])):
                段 = 前有 + 段
            if _不同樣(後, 物):
                前有 = 段[:段.find(n)] if _是有(段) else ''
                名 = 進出._單(next((w for w in re.findall('[a-z-]+', 後)[:4] if w.endswith('s') or w == 物.split()[-1]), ''))
                if 帳.起 is not None and (not _是有(段)) and (名 not in 別物) and (名 != 頭單) and (not (句事 == '起' and _沒動詞(後, 後.split()[0] if 後.split() else 物))):
                    raise _不懂(段)
                別物.add(名)
                另種 = True
                if 帳.起 is not None and {_根(w) for w in re.findall('[a-z]+', 後)[:1]} & _字們(帳.起句):
                    raise _不懂(段)
                continue
            if 另種 and 帳.起 is not None and (re.search('\\b(?:them|those|rest|others)\\b', 句) and 換了 != 句 or (len(物.split()) > 1 and (not _修(後, 物) & set(物.split()[:-1])) and (not _是有(段))) or ((裝 := re.match('(?:The|A|An) ([a-z]+)\\b', 帳.起句)) and (not 進出._是人(裝[1])) and (not _修(後, 物)) and (len(物.split()) > 1))):
                raise _不懂('是哪一種，說不準')
            if 另種 and (not re.search(f'\\b(?:{re.escape(物.split()[-1])}|{re.escape(頭單)})\\b', 後)):
                raise _不懂('是哪一種，說不準')
            if not _說的是(後, 物):
                if 錢 or not re.search('\\bdollars?\\b', 後):
                    raise _不懂(段)
                帳.件們.append(_件('付' if _向(段.replace('dollars', 物), 物, 帳.主, 帳.處) == '少' else '', ('數', n), 段))
                continue
            量 = 數.量(n)
            if 量[0] == '成' and 量[2] == '他們' and 別的們:
                raise _不懂('them 是哪一種，說不準')
            if 量[0] == '成' and 量[2] in ('他們', '那些'):
                量 = ('成', 量[1], '剩') if not 帳.件們 or (量[2] == '那些' and (錢 or any((x.向 == '多' for x in 帳.件們)))) else ('?',)
                if 量 == ('?',):
                    raise _不懂('幾成是誰的，說不準')
            if 量[0] != '數' and re.search('(?i)\\b(?:money|refund|dollars) back\\b|\\brefund', 段):
                raise _不懂('退回來的是那一筆的幾成')
            if 量 == ('全',) and re.search('\\b(?:put|puts|packed|packs|placed|places|set|sets|laid|displays|displayed)\\b', 段):
                帳.放 = True
                continue
            前人 = re.match('\\W*(?:(?:[Aa]t|[Ii]n|[Oo]n|[Bb]y|[Dd]uring|[Aa]fter|[Tt]hen|[Ll]ater|[Nn]ext)\\b[^A-Z]*? )?(?:(?:[Hh]is|[Hh]er|[Tt]heir|[Tt]he|[Aa]) )?(?:[a-z]+ )*?([A-Za-z]+) [a-z]+ $', 段[:段.find(n)])
            if n in 數.屬 and 前人 and (前人[1].lower() not in 帳.主 | set(_表['代名詞'])) and (not 帳.處):
                raise _不懂('說的是別人自己的那些')
            修們.append(_修(後, 物))
            if re.search('(?i)\\b(?:yesterday|earlier|ago|previously|already)\\b', 段) and re.search('(?i)\\b(?:has|have|are|is|holds?)\\b', 帳.起句):
                raise _不懂('先寫的是現在的樣子')
            if 帳.起 is None and 帳.件們 and (量[0] == '數') and re.match('(?i)\\W*leaving\\b', 段) and all((x.量[0] == '數' for x in 帳.件們)):
                帳.起 = ('x',)
            if 帳.起 is not None and 帳.末 is None and (量[0] == '數') and (_有(_表['數完還有'], 段[:段.find(n)]) or re.match('(?i)\\W*leaving\\b', 段)):
                帳.末 = (量, len(帳.件們))
                continue
            早 = _有([x for x in _表['說一開始'] if x != 'before'], 段) or re.search('\\bbefore(?: that| this|$)', 段) is not None
            if not re.search(f'\\d+(?: (?:people|{re.escape(物.split()[-1])}))? (?:had|have|has) (?:already )?left\\W*$', 段) and _是有(段) or re.search(f'^\\W*\\d+ (?:[a-z]+ )*?(?:{re.escape(物.split()[-1])} )?(?:are|were|is|was) (?:left|there|still)\\b|\\bleaving\\b|\\bremain', 段):
                if 錢 and re.search('(?i)\\b(?:tickets?|price|cost|costs|sign)\\b', 段[:段.find(n)]):
                    raise _不懂('說的是價錢')
                if 早 or ((帳.起 is None or (帳.起 == ('x',) and (not 帳.件們))) and (not _有([*_表['說剩下'], *_表['說現在'], 'after'], 段)) and (not 帳.件們 or re.match('(?i)(?:if )?(?:he|she|it|they|[A-Z][a-z]+) (?:had|has)\\b', 段))):
                    if 帳.起 is not None and 帳.起 != ('x',) or 量[0] != '數':
                        raise _不懂(段)
                    帳.起, 帳.起句, 上向 = (量, 段, '多')
                    帳.起刻 = 句刻
                    起的句 = 句
                    句事 = '起'
                    帳.主 |= _主們(段)
                    帳.處 = 帳.處 or _處(段)
                    continue
                if 帳.末 is not None or 量[0] != '數' or (修們[-1] and 修們[-1] != _修(re.split('\\d+', 帳.起句, maxsplit=1)[-1], 物)) or ((a := _在哪(段)) and (b := _在哪(帳.起句)) and (a != b)):
                    raise _不懂(段)
                import 句子成分
                甲主, 乙主 = (set(re.findall('[a-z]+', re.split('\\b(?:has|have|had|holds?|held|contains?|contained|is|are|was|were)\\b', re.split('\\d', x)[0].lower())[0])) - {'the', 'a', 'an', 'now', 'then', 'at', 'end', 'later', 'after', 'by', 'there', 'he', 'she', 'it', 'they', 'in', 'on', 'today', 'his', 'her', 'their', 'its', 'only', 'still'} for x in (帳.起句, 段))
                if 乙主 and 甲主 and 乙主 - _字們(帳.起句) - 甲主 and (not any((進出._是時候(w) for w in 乙主))):
                    raise _不懂('後來有幾個的是別的')
                if any((句子成分.是人名(w) and w.lower() not in 帳.主 for w in re.findall('\\b[A-Z][a-z]+\\b', 段[:段.find(n)]))):
                    raise _不懂('後來有幾個的是別人')
                帳.末 = (量, len(帳.件們))
                continue
            if 帳.起 is not None and re.fullmatch(f'\\W*(?:[A-Za-z]+ [a-z]+,? )?\\d+(?: (?:people|{re.escape(物.split()[-1])}))? (?:had|have|has) (?:already )?left\\W*', 段):
                帳.件們.append(_件('少', 量, 段))
                帳.件們[-1].刻, 帳.件們[-1].後來 = (句刻, 後來 and 句刻 is None)
                句事 = 上向 = '少'
                continue
            if 給我 and 量[0] != '數':
                raise _不懂('兩個人之間換手')
            部分 = n in 數.部 or 量[0] != '數' or re.match(' of (?:the|his|her|its|their|them|those)\\b', 後) is not None
            向 = '多' if 給我 else _向(段, 物, 帳.主, 帳.處, 部分, frozenset(_字們(問) | {_根(w) for w in re.findall('\\bto ([a-z]+)', 帳.起句)}), 帳.起句)
            if 帳.起 is None and (not 帳.件們) and (量[0] == '數') and re.search('(?:^|\\s)(?:took|takes|take|made|baked|picked|bought|got|ordered|collected|caught|grew|wrote|printed|prepared|gathered|found|received|earned|saved)\\b', 段[:段.find(n)]):
                向 = '多'
            if not 向 and 帳.起 is None and any((文法部件.只是看想(詞形.動詞原形(w)) for w in re.findall('[a-z]+', 段[:段.find(n)]) if 詞形.動詞原形(w))):
                raise _不懂('只是看，沒說是他的')
            後段 = ''.join(段們[k + 1:k + 2])
            if not 向 and 帳.起 is not None and (not re.search('\\d', 後段)):
                向 = '多' if re.search('\\b(?:added|adds|put|puts|placed|set) (?:them|those) (?:in|on|to|into|onto|back)\\b', 後段) else '少' if re.search('^(?:went|goes|rolled|fell) (?:into|in|down|away|out|off)\\b', 後段) and _前面沒動詞(段[:段.find(n)]) else ''
            if not 向 and 帳.起 is not None:
                向 = _看去哪(段, n, 後, 部分, 物)
            if not 向 and 帳.起 is not None and _有(['more', 'another'], 段) and {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 段[:段.find(n)])} and any((_做的(詞形.動詞原形(w)) == '做出' or 詞形.動詞原形(w) == 'earn' for w in re.findall('[a-z]+', 段[:段.find(n)]))) and (not re.search('\\bof\\b', 段[:段.find(n)])):
                向 = '多'
            if not 向 and any((re.search('\\b(?:threw|throws|tossed|tosses) (?:them|those) (?:away|out)\\b', x) for x in 段們[k + 1:k + 2])):
                向 = '少'
            if not 向 and (壞 := re.match('\\W*(?:(?:[a-z]+ ){0,4}?(?:%s) )?(?:got |were )?([a-z]+)( [a-z]+)?' % '|'.join((物.split()[-1], 進出._單(物.split()[-1]))), 後)) and (not re.search('\\b(?:he|she|they|[A-Z][a-z]+)(?: [a-z]+)*\\W*$', re.sub('(?i)^\\W*(?:[a-z]+ )?(?:at|in|on|during|after|before|by) [^,]*$', '', 段[:段.find(n)]))) and {詞形.動詞原形(壞[1]) or '', f"{詞形.動詞原形(壞[1])}{壞[2] or ''}"} & 移轉字.地方字('壞了少了'):
                向 = '少'
            if not 向 and 帳.起 is not None and (帳.件們 is not None) and _有(['more', 'another', 'new', 'extra'], 段) and {w for w in _字們(段[:段.find(n)]) if 詞形.查動詞(w) is not None} & _字們(帳.起句) - {'have', 'be', 'put'} and (not _有(['of'], 段[:段.find(n)])):
                向 = '多'
            if 帳.起 is None and (not 帳.件們) and (量[0] == '數') and (向 != '少' and (not any((移轉字.動詞表().get(詞形.動詞原形(w) or w, ('', ''))[1] == '失' for w in re.findall('[a-z]+', 段[:段.find(n)])))) or 容處 or (i == 0 and re.search('\\b(?:into|onto|inside) (?:a|an|the|his|her|its) ', 後))) and (not _有(['more', 'another'], 段)) and re.search(f'\\b(?:{re.escape(物.split()[-1])}|{re.escape(進出._單(物.split()[-1]))})\\b', 後) and re.search('[a-z]+ (?:[a-z-]+ )*$', 段[:段.find(n)]) and any((詞形.動詞原形(w) not in (None, w) or w in ('put',) for w in re.findall('[a-z]+', 段[:段.find(n)]))):
                向 = '多'
            if not 向 and 上向 and (not re.search('[A-Za-z]', re.sub('(?i)^(?:another|about) ', '', 段)[:段.find(n)].replace('another', ''))) and _沒動詞(後, 物):
                if _兩處(帳, 段):
                    raise _不懂('兩個地方各有幾個')
                if 句事 == '起' and _是有(帳.起句) and (_時刻(段) or (re.search('\\b(?:on|in|at) ', 後) and any((進出._是時候(w) for w in re.findall('[a-z]+', 後.lower()))))):
                    raise _不懂('每個時候各有幾個，不是變多變少')
                向 = 上向
                段 = f'{段} {上動}'
            if not 向:
                raise _不懂(段)
            if 向 == '多' and 帳.起 is None and (not 帳.件們) and (量[0] == '數') and (not _有(['more', 'another'], 段)):
                帳.起, 帳.起句, 上向 = (量, 段, '多')
                帳.起刻 = 句刻
                起的句 = 句
                句事 = '起'
                帳.主 |= _主們(段)
                帳.處 = 帳.處 or _處(段)
                continue
            if 向 == '少' and re.search('\\bdeliver(?:s|ed)? ', 段) and re.search('\\bto (?:a|an|another) ', 後):
                raise _不懂(段)
            句事 = 向
            上向, 上動 = (向, ' '.join((w for w in re.findall('[a-z]+', 段) if 詞形.動詞原形(w) in 移轉字.動詞表() and 詞形.動詞原形(w) != w)))
            帳.件們.append(_件(向, 量, 段 if not 頭時 or 頭時 in 段 else f'{段} {頭時}', 價, 段[:段.find(n)]))
            帳.件們[-1].刻, 帳.件們[-1].後來 = (句刻, 後來 and 句刻 is None)
        if 帳.末 and len(帳.件們) > 帳.末[1] and (not re.search('(?i)\\b(?:since|because|after)\\b', 句)):
            raise _不懂('說了最後剩幾個，後面又有事')
        if 帳.件們 and 句 is 起的句 and re.search('\\b(?:since|because|after)\\b', 句):
            raise _不懂('說的是現在有幾個的原因')
        if 帳.末 and re.search('(?i)\\b(?:since|because|after)\\b', 句):
            帳.末 = (帳.末[0], len(帳.件們))
    if 容處 and 帳.起句 and (容處 not in 帳.起句):
        帳.起句 += f' in the {容處}'
    問修 = _修(物, 物) | {w for w in 物.split()[:-1]}
    有的修 = [x for x in 修們 if x]
    if 問修 and 有的修 and any((問修 - x and x - 問修 for x in 有的修)) or any((x['裝'] and y['裝'] and (not x['裝'] & y['裝']) for x in map(_裝, 修們) for y in map(_裝, 修們))):
        raise _不懂('不是同一種')
    return 帳

def _處(段: str) -> str:
    段 = re.sub('(?i)^\\W*(?:at|on|in|by|during) (?:the )?[a-z]+(?: [a-z]+)?,? (?=(?:the|a|an) [a-z ]+ (?:had|has|held|holds|contained|carried)\\b)', '', 段)
    if (m := re.search('\\d+ .*?\\b(?:in|on|at) (?:the |a |an |his |her )?(?:[a-z]+ )*?([a-z]+)(?= at first| originally| initially|$)', 段)):
        if re.match('(?i)\\W*(?:[a-z ]*, )?there\\b', 段):
            return m[1]
    if (m := re.match('(?:[Tt]he|[Aa]n?|One) (?P<前>[^\\d]*?) \\d', 段)):
        詞 = [w for w in re.findall('[a-z]+', m['前'])]
        動 = next((k for k, w in enumerate(詞) if k and 詞形.動詞原形(w) not in (None, w) and (not w.endswith('ing'))), 0)
        介 = next((k for k, w in enumerate(詞) if w in 字式_介), len(詞))
        主 = 詞[min(動, 介) - 1] if 動 else ''
        if 主 and (not 進出._是人(主) or _是車(主) or {'容器', '地方'} & set(文法部件.型別(主))) and ('動物' not in 文法部件.型別(主)):
            return 主
    return ''

def _沒動詞(後: str, 物: str) -> bool:
    詞 = [w.lower() for w in re.findall('[A-Za-z]+', 後)]
    頭 = {物.split()[-1], 進出._單(物.split()[-1])}
    到 = next((i + 1 for i, w in enumerate(詞[:4]) if w in 頭), 0)
    if not 到:
        while 到 < len(詞) and 詞[到] in ('more', 'of', 'extra', 'another', 'other'):
            到 += 1
    return 到 >= len(詞) or 詞[到] in 字式_介 - {'were', 'was', 'are', 'is', 'left', 'had', 'have', 'that', 'out', 'off', 'away', 'up'} or 詞[到] in ('today', 'yesterday', 'later', 'more', 'into', 'because', 'afterwards', 'too', 'also', 'again', 'next', 'worth', 'when')

def _在哪字(段: str) -> list:
    return [m[1] for m in re.finditer('\\b(?:in|on|into|onto|inside) (?:the |a |an |his |her |their |its )(?:[a-z]+ )*?([a-z]+)(?=$| (?:at|in|on|by|for|of|beside|before|after|when|while)\\b)', 段) if not 進出._是時候(m[1])]

def _在哪(段: str) -> set:
    m = re.search('\\b(?:in|on|at|inside) (?:the |a |an |his |her |their |its )?((?:[a-z]+ )*?[a-z]+)(?=$| (?:at|in|on|originally|initially|first|now)\\b)', 段)
    return {_根(w) for w in m[1].split()} if m and (not 進出._是時候(m[1].split()[-1])) and (not _時刻(m[1])) and (m[1] not in ('end', 'all', 'total', 'stock', 'beginning', 'start', 'first', 'last')) else set()

def _兩處(帳, 段: str) -> bool:
    a, b = (_在哪(帳.起句), _在哪(段))
    return _是有(帳.起句) and bool(a or b) and (a != b)

def _裝(修) -> dict:
    return {'裝': {w[1:] for w in 修 if w.startswith('*')}}

def _修(後: str, 物: str) -> set:
    頭 = {物.split()[-1], 進出._單(物.split()[-1])}
    出, 詞 = (set(), re.findall('[A-Za-z-]+', 後))
    for i, w in enumerate(詞[:4]):
        if w in 頭:
            if 詞[i + 1:i + 2] == ['of'] and 詞[i + 2:i + 3] and (詞[i + 2] not in ('the', 'them', 'his', 'her', 'their', 'its', 'these', 'those')):
                出.add('*' + 詞[i + 2])
            return 出
        if w in 字式_介 or w in ('more', 'new', 'extra', 'other', 'old', 'fresh', 'another'):
            continue
        出.add(w)
    return set()

def _主們(段: str) -> set:
    前 = re.split('\\d|\\bsome\\b', 段, maxsplit=1)[0]
    return {w.lower().removesuffix("'s") for w in re.findall("[A-Za-z']+", 前) if not 詞形.動詞原形(w.lower()) or w[0].isupper()} | {'owner', 'staff'}

def _說的是(後: str, 物: str) -> bool:
    頭 = 物.split()[-1]
    同 = {頭, 進出._單(頭), 'more', 'ones', 'of', 'extra'}
    if re.match('\\W*$', 後):
        return True
    for w in re.findall('[A-Za-z-]+', 後)[:6]:
        if 進出._是人(w.lower()) and (not 進出._是人(頭)) and (w.lower() not in 同) and (not re.search(f'\\b(?:{頭}|{進出._單(頭)})\\b', 後)):
            return False
        if w.lower() in 同 or 進出._單(w) == 進出._單(頭) or (len(w) > 4 and 進出._單(頭).endswith(進出._單(w.lower()))):
            return True
        if w.lower() in 字式_介 or (詞形.動詞原形(w.lower()) not in (None, w.lower()) and (not w.endswith('s'))):
            return True
        if w.endswith('s') and 進出._單(w) != w:
            from 大類小類 import _是一種
            return _是一種(進出._單(w), 進出._單(頭))
    return False
字式_介 = {'in', 'on', 'at', 'to', 'from', 'for', 'with', 'during', 'were', 'was', 'are', 'is', 'left', 'by', 'this', 'last', 'out', 'off', 'away', 'back', 'before', 'after', 'then', 'and', 'up', 'as', 'long', 'the', 'that', 'had', 'have'}

def _問物(問: str, 身文: str) -> str:
    if re.search('\\bhow much money\\b', 問, re.I):
        return 'dollars'
    if (m := re.search(f'(?i)\\bhow many (?:{_多幾個} )?((?:[a-z-]+ ){{0,3}}?[a-z-]+?)(?= (?:did|does|do|were|was|are|is|has|have|had|would|will|could|can|left|remain|remained|stay|stayed|in|on|at|still|for|from|of|with|to|after|before)\\b)', 問)):
        物 = re.sub('^(?:(?:of|the|his|her|their|its|extra|parts) )+', '', m[1] + ' ').strip()
        if 物 and (not re.match('(?:did|does|do|were|was|are|is|extras?|more|would|will)\\b', 物)):
            return 物
    if 'dollars' in 身文 and (not re.search('\\bhow many\\b', 問, re.I)) and re.search('\\b(?:cost|spend|pay|money|have left|left|price)\\b', 問):
        return 'dollars'
    for m in re.finditer('\\d+ (?:of )?((?:[a-z-]+ ){0,3}[a-z]+)\\b', 身文):
        for k in range(len(m[1].split())):
            w = m[1].split()[k]
            if w in 字式_介:
                break
            if 詞形.幹(w) and 詞形.幹(w) != w and (w not in ('was', 'is', 'his')):
                return ' '.join(m[1].split()[:k + 1])
    return ''

def _去地方(問: str, 帳) -> str:
    地 = {_根(w) for x in [帳.起句, *(x.段 for x in 帳.件們)] for w in _在哪字(x)} | {_根(帳.處 or 'x')}
    m = re.search(f'(?i)\\bhow many\\b(?:(?!\\b(?:after|before|when|once)\\b)[^,?])*?\\b(?:in|on|at) (?:the|his|her|its|their) (?!first|second|third|last|way|morning|afternoon|evening)[a-z]+(?: [a-z]+)?(?=\\?| (?:right|just|after|before|on|in|at|when|once|during)\\b)', 問)
    return 問[:m.start()] + 問[m.end():] if m and (_字們(m[0]) & 地 or not re.search('(?i)\\b(?:his|her|their|the) (?:birthday|party|trip|picnic|game|vacation|holiday)\\b', m[0])) else 問

def _哪一點(問: str, 帳, 物: str):
    件們 = 帳.件們
    if re.search('(?i)\\b(?:first|second|third|last|next) time\\b|\\byesterday\\b|\\blast (?:week|month|year|night)\\b', 問):
        raise _不懂('問的那個時候，前面沒說清楚')
    if (m := re.search('(?i)\\b(before|after) (?:the |his |her |its |their )?(first|second|third) (?:transfer|sale|event|change|trade|gift|customer|purchase|delivery|step)\\b', 問)):
        if _序[m[2].lower()] > len(件們):
            raise _不懂('沒有第幾件')
        return _序[m[2].lower()] - (m[1].lower() == 'before')
    if (刻 := _照時刻(問, 帳)) is not None:
        return 刻
    if re.search(f"(?i)\\b{_或([x for x in _表['說一開始'] if x != 'before'])}\\b", 問):
        return 0
    全字 = _字們(物) | _字們(帳.起句)
    先後 = re.search('(?i)\\b(?:in|on|at|inside) (?:the|his|her|its|their) [a-z]+ (?P<介>after|before) (?P<什麼>(?!all\\b|total\\b)[^,?]+)', 問)
    m = 先後 or re.search('(?i)\\b(?P<介>right after|just after|after|right before|just before|before|by the end of|at the end of|on|in|during|once|when|at) (?P<什麼>(?!all\\b|total\\b)[^,?]+)', _去地方(問, 帳))
    if re.search('(?i)\\b(?:in the end|at the end\\b(?! of (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))|at last|finally|now)\\b', 問):
        return None
    if not m:
        return None
    什麼 = {w for w in _字們(m['什麼']) if w not in {'the', 'a', 'of', 'his', 'her', 'its', 'their', 'some', 'any', 'he', 'she', 'it', 'they', 'that', 'to', 'do', 'have', 'be', 'all', 'and'}}
    時 = {w for w in 什麼 if 進出._是時候(w) or w in ('first', 'second', 'third', 'way', 'school')}
    if 時 and 時 <= _字們(帳.起句) and (m['介'].lower() in ('on', 'in', 'at', 'during')) and (not any((時 <= x.字 for x in 件們))):
        return 0
    分 = [len(什麼 & x.字 - (全字 - {w for w in 全字 if w in 移轉字.動詞表()})) for x in 件們]
    子句 = m['什麼']
    if m['介'].lower().split()[-1] in ('before', 'after', 'when', 'once'):
        要 = 什麼 - 全字 - {'go'} | ({'go'} if 'went' in 子句 or 'go' in 子句 else set())
        if len(要) > 1 and (旁 := [k for k, 字 in 帳.旁 if 要 <= 字]) and (not any((要 <= x.字 for x in 件們))):
            return 旁[0]
    身字 = _字們(帳.起句).union(*(x.字 for x in 件們)) if 件們 else _字們(帳.起句)
    if len(re.findall('\\b[A-Z][a-z]+\\b', 子句)) > 1 or any((k not in {x.量[1] for x in 件們 if x.量[0] == '數'} for k in re.findall('\\d+', 子句))):
        raise _不懂('問的那件事，前面不是那樣說')
    if any((re.search(f'(?i)\\b(?:before|after) (?:[a-z]+ )?{re.escape(w)}\\b', x.段) for x in 件們 for w in re.findall('[a-z]+', 子句) if w not in ('the', 'his', 'her', 'their', 'its', 'he', 'she', 'they') and w not in 移轉字.動詞表())):
        raise _不懂('前面說的是那個時候之前之後，這裡分不出來')
    if m['介'].lower() in ('on', 'in', 'at', 'during') and (not (分 and max(分))):
        if 什麼 - 身字 - {'now', 'end', 'total', 'all', 'moment', 'point'}:
            raise _不懂('問的那個時候，前面沒說')
        return None
    if not 分 or not max(分):
        if m['介'].lower().endswith('before') and (not 什麼 - 全字):
            return 0
        raise _不懂('問的那個時候，前面沒說')
    中 = [i for i, x in enumerate(分) if x == max(分)]
    if len({件們[i].向 for i in 中}) > 1:
        往 = '少' if re.search('\\b(?:away|to)\\b', 子句) else ''
        中 = [i for i in 中 if 件們[i].向 == 往]
        if not 中:
            raise _不懂('問的是哪一件，說不準')
    曜 = {w for w in 什麼 if w.endswith('day') and w != 'day'}
    if 曜 and (not any((曜 <= 件們[i].字 for i in 中))):
        raise _不懂('問的那個時候，前面沒說')
    if m['介'].lower().endswith('before'):
        return 中[0]
    if len(中) > 1 and 中 != list(range(中[0], 中[-1] + 1)):
        raise _不懂('問的那個時候，有兩件事都像')
    return 中[-1] + 1

def 先換(題: str, 問一題) -> str:
    import 題文正規
    from 常識 import 結果
    if __import__('一次拿幾成').問別種樣子(題):
        return ''
    if __import__('本來在那裡').後來才說的地方(題文正規.切句(題)[:-1], (題文正規.切句(題) or [''])[-1]):
        return ''
    if (m := re.search('\\b(?:in|on|inside) (?:the|her|his|their) ([a-z]+) ([a-z]+)(?: [a-z ]+)?\\?$', 題)) and any((w != m[1] for w in re.findall(f'(?i)\\b(?:an?|the|another|her|his|their) ([a-z]+) {m[2]}\\b', 題))):
        return ''
    if 結果.在說(題) == '比賽':
        return ''
    if re.search('(?i)\\b(?:bring|brings|bringing|brought|raising|raised) (?:it|them|the [a-z]+|his [a-z]+|her [a-z]+|their [a-z]+)(?: [a-z]+)? (?:up |down )?to (?:a total of )?\\$?\\d', 題):
        return ''
    if re.search('(?<![\\w$)])[-−]\\$?\\d', 題):
        return ''
    try:
        return _留字(題, _先換(題, 問一題, 題文正規))
    except _不懂:
        return ''

def _留字(題: str, 新: str) -> str:
    import 換了還分得出
    if not 新 or not 換了還分得出.掉了字(題, 新):
        return 新
    if (m := re.fullmatch('There are (\\S+) (\\w+) in a bag\\. How many \\w+ are in the bag\\?', 新)):
        一 = f'Tom had {m[1]} {m[2]} at first. How many {m[2]} did Tom have at first?'
        return '' if 換了還分得出.掉了字(題, 一) else 一
    二 = re.sub('(gives away|spends)( [^.]*\\. How many \\w+) does he have left\\?$', lambda m: f"{m[1]}{m[2]} did he not {('spend' if m[1] == 'spends' else 'give away')}?", 新)
    return '' if 換了還分得出.掉了字(題, 二) else 二

def _先換(題: str, 問一題, 題文正規) -> str:
    題 = _藏時刻(re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題))
    題 = re.sub('\\$ ?(\\d+(?:\\.\\d+)?)', '\\1 dollars', 題)
    句們 = [進出._數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    句們 = [re.sub('(?i)\\btakes? ((?:the |his |her )(?:remaining |other |rest of the )?[a-z]+) and (sells?|gives?) them\\b', '\\2 \\1', re.sub('(?i)\\b(gave|gives|give|sold|sells|ate|spent|used|lost) half (?=away|on|to|in|for|at)', '\\1 half of them ', x)) for x in 句們]
    句們 = [re.sub('(?i)\\b(keep|keeps|kept|sold|sells|gave|gives|ate|eats|lost|loses|used|uses|took|takes|saves|saved) one\\b', '\\1 1', x) for x in 句們]
    if not 2 <= len(句們) <= 7 or not 句們[-1].endswith('?') or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    *身, 問 = 句們
    if (m := re.match('(?i)(?P<前>.*\\d.*), (?P<問>how .+)$', 問)) and (not (re.match('(?i)(?:right |just )?(?:after|before|when|once) |(?:right|just) ', 問) and set(re.findall('\\d+', m['前'])) <= set(re.findall('\\d+', ' '.join(身))))):
        身, 問 = ([*身, m['前'] + '.'], m['問'][0].upper() + m['問'][1:])
    elif (m := re.match('(?i)(?P<前>(?:Right |Just )?(?:After|Before|On|By|At|In|When|Once) [^,]*(?:, (?:before|after) [^,]*)?), (?P<問>how .+)\\?$', 問)):
        問 = f"{m['問'][0].upper()}{m['問'][1:]} {m['前'][0].lower()}{m['前'][1:]}?"
    if re.search('\\d|\\b(?:each|every|per|percent|fraction|times|average|than|together|both)\\b', re.sub('(?i)\\b(?:after|before|when|once)\\b.*$', '', 問.replace('each other', ''))) or not re.match('(?i)How\\b', 問):
        return ''
    import 換了還分得出
    if 換了還分得出.問沒做的(問):
        return ''
    身文 = ' '.join(身)
    from 常識 import 兩半
    if 兩半.問的是弄成的(身文, 問):
        return ''
    物 = _問物(問, 身文)
    if not 物:
        return ''
    if 物 == 'dollars' and 'dollars' not in 身文:
        return ''
    賣錢 = 物 == 'dollars' and re.search('\\d+ dollars (?:each|apiece)|each for \\d+ dollars', 身文) is not None and (re.search('\\b(?:make|get|earn|profit|receive)\\b', 問) is not None)
    if 賣錢:
        物 = _問物('How many', re.sub('\\d+ dollars', '', 身文))
    if not 物.split():
        return ''
    if re.search('(?i)\\b(?:can|could|is able to|are able to) (?:only |also )?(?:hold|fill|fit|pack|carry|put|seat|make|bake|store)s?\\b', 身文):
        raise _不懂('說的是能不能，還沒做')
    帳 = _讀帳(身, 物, 問)
    if 帳.起句 and any((詞形.動詞原形(w) in {'want', 'need', 'see', 'like', 'require', 'cost', 'weigh'} for w in re.findall('[a-z]+', re.split('\\d', 帳.起句)[0]))):
        raise _不懂('說的不是有幾個')
    if [x.量 for x in 帳.件們] == [('全',)] and re.search(f"\\b(?:{字式('其餘')})\\b", 身文):
        raise _不懂('其餘是哪些以外的，沒說')
    if re.search('\\d+ [a-z]+ (?:away )?from\\b', 帳.起句) and '度量' in 文法部件.型別(進出._單(物.split()[-1])) and (not re.search('\\b(?:took|takes|got|bought|received|earned)\\b', 帳.起句)):
        raise _不懂('說的是多遠')
    if 帳.件們 == [] and 帳.末 is None and _有(_表['說一開始'], 問) and (not _是有(帳.起句)):
        raise _不懂('本來有幾個，沒說')
    if 帳.起 is None:
        raise _不懂('擋1')
    import 句子成分
    問人 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 問[4:]) if 句子成分.是人名(w)]
    if any((w.lower() not in 帳.主 and (not any((re.search(f'\\b{w}\\b', x.誰) for x in 帳.件們))) and (not re.search(f'(?i)\\b(?:to|for|from|after|before|when)\\b[^?]*\\b{w}\\b', 問)) for w in 問人)) or (問人 and 帳.主 and (問人[0].lower() not in 帳.主) and re.search('\\b(?:have|has|had)\\b', 問)):
        raise _不懂('擋2')
    if (m := re.search('\\b(?:do|does|did) (?:his|her|their|the) ([a-z]+(?: [a-z]+)?) (?:have|own|get|receive|take|eat)\\b', 問)) and 進出._是人(m[1].split()[-1]) and (m[1].split()[-1] not in {w.lower() for w in re.findall('[A-Za-z]+', 帳.起句)}) and re.search('\\b(?:have|own)\\b', 問):
        raise _不懂('問的是別人')
    if 物 == 'dollars' and (m := re.match('(?i)how much ([a-z]+)', 問)) and (m[1] not in ('money', 'cash', 'change', 'did', 'does', 'do', 'is', 'was', 'were', 'has', 'have', 'more', 'will', 'would', 'of')):
        raise _不懂('擋3')
    if re.search('\\bleft (?:the|a|his|her|their)\\b|\\bout of\\b|\\bhow old\\b', 問, re.I):
        raise _不懂('擋4')
    if re.search('(?i)\\bhow many more\\b|\\bneeds?\\b', 問) and (帳.末 or not re.search('\\b(?:to|left)\\b', 問)):
        raise _不懂('問還差幾個')
    if (m := re.search('\\b(?:left|remaining|have|has) to ([a-z]+)\\b', 問)) and m[1] not in ('sell', 'do', 'go') and 帳.件們 and (not any((_根(m[1]) in x.字 for x in 帳.件們))) and (_根(m[1]) in _字們(帳.起句)):
        raise _不懂('要做的跟做了的不是同一件')
    if (m := re.search('\\bnot (?:been |yet |get |being )*([a-z]+)', 問)) and (詞形.查動詞(m[1]) is None or not {詞形.動詞原形(m[1]) or m[1], m[1]} & {w for x in 帳.件們 for w in x.字}):
        raise _不懂('擋5')
    時們 = {w.lower() for w in re.findall('(?i)\\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\\b|\\b(?:first|second|third|fourth|fifth|morning|afternoon|noon)\\b', 問)}
    if any((not re.search(f'(?i)\\b{w}\\b', 身文) for w in 時們 - {'first'})) and (not re.search('(?i)\\b(?:first|second|third) (?:transfer|sale|event|change|time|trade|gift|customer|purchase|delivery|step)\\b', 問)):
        raise _不懂('擋6')
    生 = {w for w in _字們(re.sub("\\b[A-Z][a-z]+(?:'s)?\\b", '', 問[4:]).replace("'s", '')) if w not in _字們(身文) and w not in _字們(物) and (not _時刻(w)) and (not 進出._是時候(w)) and (not w.endswith('time')) and (w not in ('inside', 'hold')) and (w not in _表['問句認得的字']) and (w not in 字式_介) and (移轉字.動詞表().get(w) is None) and (詞形.查動詞(w) is None)}
    if (m := re.search('\\bfor (?:the |a |an |his |her )?([a-z]+)\\?$', 問)) and m[1] != 'sale' and (not re.search(f'\\b{m[1]}', 身文)):
        生.add(m[1])
    if 生:
        raise _不懂(f'問句有前面沒說的字：{生}')
    if re.search('\\b(?:left|remain\\w*)\\b', 問) and 帳.件們 and (not 帳.末) and all((x.向 == '多' for x in 帳.件們)) and (帳.起[0] == '數'):
        raise _不懂('擋7')
    處問 = _在哪(re.split('(?i),? \\b(?:right|just|after|before|when|once|at the end|at first|now)\\b', 問.rstrip('?'))[0])
    去了 = {_根(w) for x in 帳.件們 if x.向 == '少' for w in _在哪字(x.段)}
    去了 |= {_根(m[1]) for x in 帳.件們 if x.向 == '少' for m in re.finditer('\\bto (?:the|his|her|a|an) (?:[a-z]+ )?([a-z]+)', x.段)}
    if 處問 and 帳.起 != ('x',) and (not 處問 & _字們(帳.起句)) and (處問 & 去了 or not 處問 & _字們(身文) - _字們(物)) and (not re.search('\\bfor sale\\b', 問)) or (處問 and (not 處問 & _字們(身文) - _字們(物))):
        raise _不懂('擋8')
    if re.search(f'\\b(?:second|first|other|another|different) (?!(?:{_站}|time|night|sale|event)\\b)[a-z]+', 問) or re.search('\\bfrom that\\b| and ', re.sub('(?i)\\b(?:after|before)\\b.*$', '', 問)) or (re.search('\\bown\\b', 問) and re.search('\\b(?:lent|lend|borrow\\w*)\\b', 身文)):
        raise _不懂('擋9')
    if not 賣錢 and (not _該我(題, 帳, 問)):
        raise _不懂('擋10')
    帳.全文 = 身文
    新 = _答(帳, 物, 問, 問一題, 賣錢)
    if 新 and (not re.search('(?i)\\b(?:after|before|on|during|when|once|by) ', 問)):
        舊 = 問一題(題)
        if 舊['判'] == '答':
            raise _不懂('擋11')
    return 新

def _該我(題: str, 帳, 問: str) -> bool:
    if any((x.量[0] != '數' or x.向 == '留' for x in 帳.件們)) or 帳.起 == ('x',) or 帳.末 or 帳.態:
        return True
    if any((x.向 == '' for x in 帳.件們)):
        return False
    if len(帳.件們) == 1 and re.match('(?:His|Her|Their|The|A) [a-z]+ ', 帳.件們[0].誰) and (not re.search('(?i)\\b(?:after|before)\\b', 問)):
        return False
    import 句子成分
    有人 = any((進出._是人(w) or (w[:1].isalpha() and 句子成分.是人名(w.capitalize())) for w in 帳.主 - {'owner', 'staff'})) and (not re.match('(?i)\\W*(?:[a-z ]*, )?there (?:were|was|are|is)\\b|\\W*[A-Z][a-z]+ [A-Z0-9]\\b', 帳.起句))
    if (帳.處 or not 有人) and (not (_時刻(問) and any((x.刻 for x in 帳.件們)))) and (not re.search('(?i)\\b(?:after|before|on|during|when|once|by|first|start|beginning)\\b', re.sub('\\bon (?:(?:the|a|his|her|their|its)\\b|(?=[A-Z])(?![A-Z][a-z]+day))', '', 問))):
        return False
    return True

def _答(帳, 物: str, 問: str, 問一題, 賣錢: bool) -> str:
    件們 = [x for x in 帳.件們 if x.向 != '付']
    付們 = [x for x in 帳.件們 if x.向 == '付']
    if any((x.向 == '' for x in 帳.件們)):
        raise _不懂('有一件不知道是多是少')

    def 知(題文) -> str:
        果 = 問一題(題文)
        if 果['判'] != '答' or not re.fullmatch('\\d+(?:/\\d+)?', str(果['答'])):
            raise _不懂(題文)
        n = str(果['答'])
        if '/' in n:
            a, b = map(int, n.split('/'))
            寫 = f'{a / b:.4f}'.rstrip('0')
            if 物 != 'dollars' and (not {'度量', '時間'} & set(文法部件.型別(進出._單(物.split()[-1])))) and (物.split()[-1] != 'cups'):
                raise _不懂('切出半個')
            return 寫
        return n

    def 名(n) -> str:
        return 'dollars' if '.' in str(n) or 物 == 'dollars' else 'marbles'

    def 動(n, 件, 留) -> str:
        種, *餘 = 件.量
        if 種 == '數':
            return f'There are {餘[0]} {名(餘[0])} in a bag. How many {名(餘[0])} are in the bag?'
        if 種 == '全':
            return f'Tom has {n} {名(n)}. He gives away {留} {名(n)}. How many {名(n)} does he have left?' if 留 != '0' else f'There are {n} {名(n)} in a bag. How many {名(n)} are in the bag?'
        if 餘[1] == '全' and 件們[0].向 == '多' and (not _是有(帳.起句)):
            raise _不懂('原來那些是分幾次拿到的')
        底 = 帳.起[1] if 餘[1] == '全' else n
        return f'There are {底} {名(底)} in a bag. {餘[0]} of the {名(底)} are red. How many {名(底)} are red?'

    def 走(n, 件, 留) -> str:
        種, *餘 = 件.量
        if 種 == '全':
            return f'There are {留} {名(留)} in a bag. How many {名(留)} are in the bag?' if 留 != '0' else f'Tom has {n} {名(n)}. He gives away {n} {名(n)}. How many {名(n)} does he have left?'
        k = 餘[0] if 種 == '數' or 餘[1] == '剩' else 知(動(n, 件, 留))
        if 種 == '成' and 餘[1] == '剩':
            return f"Tom has {n} {名(n)}. He {('spends' if 名(n) == 'dollars' else 'gives away')} {k} of the {名(n)}. How many {名(n)} does he have left?"
        if 件.向 == '多':
            return f'Tom has {n} {名(n)}. He gets {k} more {名(n)}. How many {名(n)} does he have now?'
        if 知大(k) > 知大(n):
            raise _不懂('拿的比有的多')
        return f"Tom has {n} {名(n)}. He {('spends' if 名(n) == 'dollars' else 'gives away')} {k} {名(n)}. How many {名(n)} does he have left?"

    def 知大(x) -> float:
        return float(x)
    不知 = [i for i, x in enumerate(件們) if x.量 == ('x',)]
    問剩 = _有(_表['說剩下'], 問) or re.search('\\b(?:have|has|had|there|are|were|not|remain|keep)\\b', re.sub('(?i)^how many [a-z ]*? (?=did|does|do|would)', '', 問)) is not None
    問字 = _字們(問) - _字們(物) - {'how', 'many', 'much', 'do', 'the', 'a', 'in', 'on', 'at', 'of', 'to', 'her', 'his', 'its', 'their'}

    def 倒(n, 件) -> str:
        種, *餘 = 件.量
        d = 名(n) if 種 == '成' or '.' in n else 名(餘[0])
        if 種 == '成':
            if 餘[1] != '剩' or 件.向 != '少':
                raise _不懂('全部的幾成，倒不回去')
            return f'Tom had some {d}. Tom gave away {餘[0]} of the {d}. Now Tom has {n} {d}. How many {d} did Tom have at first?'
        if 種 != '數' or 件.向 not in ('多', '少'):
            raise _不懂('倒不回去')
        return f"Tom had some {d}. Tom {('got ' + 餘[0] + ' more' if 件.向 == '多' else 'lost ' + 餘[0])} {d}. Now Tom has {n} {d}. How many {d} did Tom have at first?"
    if 帳.起 == ('x',) or 不知:
        if not 帳.末 or 帳.末[1] != len(件們) or (帳.起 == ('x',)) + len(不知) != 1 or any((x.向 == '留' for x in 件們)):
            raise _不懂('少說了一個數')
        n = 帳.末[0][1]
        界 = 不知[0] if 不知 else -1
        for x in reversed(件們[界 + 1:]):
            n = 知(倒(n, x))
        if 不知:
            前 = 帳.起[1]
            for x in 件們[:界]:
                前 = 知(走(前, x, '0'))
            件 = 件們[界]
            if (float(n) > float(前)) != (件.向 == '多'):
                raise _不懂('說的跟數對不起來')
            d = 名(n + 前 if '.' in n + 前 else n)
            問差 = f"Tom had {前} {d}. Tom {('got' if 件.向 == '多' else 'lost')} some {('more ' if 件.向 == '多' else '')}{d}. Now Tom has {n} {d}. How many {d} did Tom {('get' if 件.向 == '多' else 'lose')}?"
            件.量 = ('數', 知(問差))
            件.補 = True
            問向 = {移轉字.動詞表().get(詞形.動詞原形(w) or w, ('', ''))[1] for w in re.findall('[a-z]+', 問.split('did')[-1])} & {'得', '失'}
            if 問向 and 問向 != {'得' if 件.向 == '多' else '失'} and (len(件們) == 1):
                raise _不懂('問的不是那一件')
        else:
            帳.起 = ('數', n)
            帳.倒過 = True
            if len(件們) == 1 and 件們[0].量[0] == '數':
                pass
        if not _有(_表['說一開始'], 問) and re.search('\\b(?:have|has|had|there)\\b', 問) and (_哪一點(問, 帳, 物) is None) and 帳.起句 and (not 問字 & _字們(帳.起句) - {'have'}):
            raise _不懂('最後剩幾個已經說了')
        帳.末 = None
    if 帳.末:
        直說 = lambda n: f'There are {n} {名(n)} in a bag. How many {名(n)} are in the bag?'
        if not 件們 and re.search(f'\\b{re.escape(帳.末[0][1])}(?: [a-z]+)*? (?:left|remaining|remain)\\b', 帳.全文) and re.fullmatch('(?i)how many (?:[a-z]+ ){1,3}(?:(?:does|do|did) (?:the )?[a-z]+ have left|(?:are|were) left)(?: now)?\\?', 問.strip()):
            return 直說(帳.末[0][1])
        if not 件們 and (m := re.fullmatch('(?i)how many (?:[a-z]+ ){1,3}did (?:the )?[a-z]+ (?P<動>[a-z]+)(?: at first)?\\?', 問.strip())) and (移轉字.得失(m['動'].lower()) == '得') and (m['動'].lower() in {詞形.動詞原形(w) for w in re.findall('[a-z]+', 帳.起句)}):
            return 直說(帳.起[1])
        if not 件們 and 'now' in _字們(問) and ('now' in _字們(帳.全文.replace(問, ' '))) and (not _字們(問) & {'did', 'were', 'was', 'been'}):
            return 直說(帳.末[0][1])
        if not 件們 and (哪頭 := (_字們(問) & {'after', 'before'})) and {詞形.動詞原形(w) or w for w in _字們(問)} & {'have', 'be'} and (not any((w in _字們(問) for w in ('more', 'fewer', 'less', 'difference', 'change', 'total')))) and (not any((w.endswith('er') and w[:-2] in ('tall', 'long', 'short', 'wide', 'high', 'deep') for w in _字們(問)))) and (not (哪頭 & _字們(帳.起句) and 'after' in _字們(帳.起句))):
            return 直說(帳.末[0][1] if 哪頭 == {'after'} else 帳.起[1])
        if len(件們) or (問剩 and (not (_有(['cost', 'cut', 'buy'], 問) or any((_做的(詞形.動詞原形(w)) in _弄少 for w in re.findall('[a-z]+', 問)))))):
            raise _不懂('最後剩幾個已經說了')
        a, b = (帳.起[1], 帳.末[0][1])
        from . import 升降
        if any((升降.往哪(詞形.動詞原形(w) or w) == '升' for w in re.findall('[a-z]+', 問.split('did')[-1]))):
            raise _不懂('問的方向不對')
        if any((_做的(詞形.動詞原形(w)) in ('用錢換進來', '拿到') for w in re.findall('[a-z]+', 問.split('did')[-1]))) and 物 != 'dollars':
            raise _不懂('問的方向不對')
        if float(b) > float(a):
            raise _不懂('最後比一開始多')
        d = 'dollars' if '.' in a + b or 物 == 'dollars' else 'marbles'
        return f'Tom had {a} {d}. Tom lost some {d}. Now Tom has {b} {d}. How many {d} did Tom lose?'
    點 = [(帳.起[1], '0')]
    步 = []
    for x in 件們:
        n, 留 = 點[-1]
        if x.向 == '留':
            k = x.量[1] if x.量[0] == '數' else 知(動(n, x, 留))
            if float(k) > float(n) or 留 != '0':
                raise _不懂('留的比有的多')
            點.append((n, k))
            步.append(('', f'There are {k} marbles in a bag. How many marbles are in the bag?'))
            continue
        if 留 != '0' and x.量[0] == '成':
            raise _不懂('留了以後又拿幾成，說的是哪些')
        動問 = 動(n, x, 留)
        走問 = 走(n, x, 留)
        if 留 != '0' and x.量[0] == '數' and (x.向 == '少') and (float(x.量[1]) + float(留) > float(n)):
            raise _不懂('賣的比能賣的多')
        步.append((走問, 動問))
        點.append((知(走問), 留))
    if 賣錢:
        賣 = [(i, x) for i, x in enumerate(件們) if x.價]
        if len(賣) != 1 or any(('dollars' in x.段 for x in 件們)):
            raise _不懂('賣了不只一次')
        i, x = 賣[0]
        k = 知(步[i][1])
        句 = [f'Tom sold {k} marbles for {x.價} dollars each.'] + [f'He paid {y.量[1]} dollars.' for y in 付們]
        if 付們 and (not re.search('\\bprofit|left\\b', 問)):
            付們 = []
            句 = 句[:1]
        return ' '.join(句) + (' How much money does he have left?' if 付們 else ' How much money did Tom get?')
    if 付們:
        raise _不懂('有一筆錢')
    return _挑(帳, 件們, 點, 步, 物, 問, 問字, 名)

def _挑(帳, 件們, 點, 步, 物, 問, 問字, 名) -> str:

    def 就是(n) -> str:
        return f'There are {n} {名(n)} in a bag. How many {名(n)} are in the bag?'
    做 = re.search('\\b(?:did|does|do|were|was|has|have|had) (?:the |his |her |its |their )?(?P<誰>[A-Za-z]+(?: [a-z]+)??)? ?(?P<動>[a-z]+)?\\b', 問)
    賣的 = re.search('\\b(?:for sale|(?:can|could) (?:he|she|it|they|the [a-z]+) (?:still )?sell|to sell|be sold)\\b', 問) is not None
    問動 = {_根(w) for w in re.findall('[a-z]+', re.sub('(?i)\\b(?:right |just )?(?:after|before|when|once)\\b.*$', '', 問))} & {y for x in 件們 for y in x.字 if y in 移轉字.動詞表() or y in _表['留著'] or y in 移轉字.地方字('不變')} - {'have', 'be', 'do', 'leave'} - _字們(物)
    if re.search('\\b(?:have|has|need|needs) to\\b', 問) or (re.search('\\bnow\\b', 問) and (not re.search('\\bdid\\b', 問))):
        問 = 問 + ' left'
    if re.match('(?i)how (?:long|tall|heavy|deep|much does .* weigh)\\b', 問) and (not 問動):
        問 = 問 + ' left'
    剩 = _有([x for x in _表['說剩下'] if x not in ('over',)], 問) or re.search('\\bnot\\b', 問) is not None
    在 = re.search('\\b(?:were|was|are|is) (?:there |in |on |at )|\\b(?:did|does|do) .*\\bhave\\b|\\bhas\\b|\\bhad\\b', 問) is not None
    if 賣的 and (not (問動 and re.search('\\bdid\\b', 問))):
        i = _哪一點(問, 帳, 物)
        if i is None and 件們[-1:] and (件們[-1].量 == ('全',)):
            i = len(件們) - 1
        n, 留 = 點[len(件們) if i is None else i]
        if i is None and (not any((x.向 == '留' for x in 件們))):
            留 = '0'
        return f'Tom has {n} marbles. He gives away {留} marbles. How many marbles does he have left?' if 留 != '0' else 就是(n)
    if re.search('\\b(?:altogether|in all|in total|total)\\b', 問) and (not 問動):
        raise _不懂('問一共')
    if 帳.放 and (not 賣的) and (_哪一點(問, 帳, 物) is None):
        raise _不懂('其他的拿去放了，還算不算剩的沒說')
    if 剩 or (在 and (not 問動)):
        i = _哪一點(問, 帳, 物)
        if i == 0:
            return 就是(點[0][0])
        i = len(件們) if i is None else i
        if not 件們 and (not 帳.態):
            raise _不懂('沒有事')
        if not 件們:
            if _有(['left', 'remain', 'remaining'], 問):
                raise _不懂('樣子變了，算不算剩的沒說')
            return 就是(點[0][0])
        return 步[i - 1][0] or 就是(點[i][0])
    if not 問動 and getattr(帳, '倒過', False) and {_根(w) for w in re.findall('[a-z]+', 問)} & _字們(帳.起句) - _字們(物) - {'have', 'a', 'of'}:
        return 就是(點[0][0])
    if not 問動 and len(件們) == 1 and getattr(件們[0], '補', False) and re.search('\\bdid\\b', 問):
        return 步[0][1]
    if re.search('\\bdid\\b.*\\b(?:receive|get)\\b', 問) and (not _是有(帳.起句)):
        raise _不懂('一共拿到幾個')
    if not 問動 and _是有(帳.起句) and re.search('\\bdid\\b.*\\b(?:receive|get)\\b', 問) and (len((多們 := [i for i, x in enumerate(件們) if x.向 == '多'])) == 1):
        return 步[多們[0]][1]
    if 問動:
        比 = 問字 | 問動
        中 = [i for i, x in enumerate(件們) if 問動 & x.字]
        共 = re.search('\\b(?:in all|in total|altogether|total)\\b', 問) is not None
        if 共 or len(中) > 1:
            標 = {w for x in 件們 for w in x.字} & 問字 - 問動 - 帳.主 - {*_表['代名詞']} - {w for i in 中 for w in 件們[i].字 if all((w in 件們[j].字 for j in 中))}
            if 標:
                中 = [i for i in 中 if 標 <= 件們[i].字]
            elif not 共 and _哪一點(問, 帳, 物) is not None:
                raise _不懂('問的是哪一次，說不準')
        時 = {w for w in 問字 if 進出._是時候(w)} - {'day', 'time'}
        if (問刻 := _時刻(問)) and any((x.刻 and x.刻[0] == 問刻[0] for x in 件們)) and (not re.search('(?i)\\b(?:after|before|by)\\b', 問)):
            中 = [i for i in 中 if 件們[i].刻 == 問刻]
            時 = set()
        if 時 and any((not 時 & 件們[i].字 for i in 中)) and (not re.search('\\b(?:after|before|by)\\b', 問)):
            raise _不懂('那個時候沒有這件事')
        if not 中 or len({件們[i].向 for i in 中}) > 1 or (件們[中[0]].向 == '多' and 帳.起[0] == '數' and 問動 & _字們(帳.起句)):
            raise _不懂('問的是哪一件，說不準')
        if len(中) == 1:
            return 步[中[0]][1]
        if 中 != list(range(中[0], 中[-1] + 1)) or any((件們[i].向 != '少' for i in 中)):
            raise _不懂('好幾件，中間又變多')
        a, b = (點[中[0]][0], 點[中[-1] + 1][0])
        return f'Tom had {a} {名(a)}. Tom lost some {名(a)}. Now Tom has {b} {名(a)}. How many {名(a)} did Tom lose?' if b != '0' else 就是(a)
    raise _不懂('問的看不懂')
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
