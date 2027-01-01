# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 尺寸句 as 法
import 拔問
import 螺旋語 as 語
from 事實種類 import 題目沒說
from 基本.查 import 用處的字
from 一塊地的幾格 import _長度
from .試算_連乘 import 不乘
我 = '圖形帳'
_單 = _長度

class _比表(dict):

    def __missing__(self, 字):
        import 單位換算
        u = 單位換算.單位(字)
        if u is None:
            raise 不乘(f'{字} 不是長度')
        self[字] = (u.dim, u.factor)
        return self[字]
_比 = _比表()

@lru_cache(None)
def _表() -> dict:
    d = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    return {k: v if isinstance(v, dict) else frozenset(v) for k, v in d.items() if k != '說明'}

def _誰做了幾成(題: str) -> str:
    import 題文正規
    from .一列數 import _原形
    句 = 題文正規.切句(題)
    誰 = '(?:[A-Z][a-z]+|(?:[Aa]|[Tt]he|[Hh]er|[Hh]is) [a-z]+|[Hh]e|[Ss]he|[Tt]hey)'
    式 = re.compile(f'(?P<誰>{誰}) (?:has |have |had )?(?P<動>[a-z]+) (?P<成>half|a half|a quarter|a third|(?:one|two|three|four|five)[ -][a-z]+|\\d+/\\d+|\\d[\\d.]*(?:%| percent)) of (?P<哪>it|the [a-z]+)\\.')
    們 = [(k, m) for k, s in enumerate(句[:-1]) if (m := 式.fullmatch(s))]
    if len(們) != 1 or _原形(們[0][1]['動']) in {_原形(w) for w in _表()['拿掉']}:
        return 題
    k, m = 們[0]
    動 = _原形(m['動'])
    問頭 = f'(?:How many square {_單}|What area|How much area)(?: of the [a-z]+)?'
    if (q := re.fullmatch(f'{問頭} (?:does|did|has|do|have) (?P<誰>{誰}) (?P<不>not )?(?P<動>[a-z]+)\\?', 句[-1])) and _原形(q['動']) == 動:
        問 = f"What area is {('not ' if q['不'] else '')}covered?"
    elif (q := re.fullmatch(f'{問頭} (?:are|is) (?:still )?left to (?P<動>[a-z]+)\\?', 句[-1])) and _原形(q['動']) == 動:
        問 = 'What area is not covered?'
    else:
        return 題
    if '誰' in q.groupdict() and q['誰'].lower() not in ('he', 'she', 'they') and (q['誰'].split()[-1] != m['誰'].split()[-1]):
        return 題
    成 = re.sub('^(\\d+)/(\\d+)$', lambda x: f'{F(int(x[1]), int(x[2])) * 100}%', m['成'].replace('-', ' '))
    句[k], 句[-1] = (f"{成[0].upper()}{成[1:]} of {m['哪']} is covered.", 問)
    return ' '.join(句)

def _邊變幾倍(題: str) -> tuple:
    import 題文正規
    *前, 問 = 題文正規.切句(題)
    倍們 = {'doubl': 2, 'tripl': 3}
    變 = [(k, m) for k, s in enumerate(前) if (m := re.search("(?i)\\b(doubl|tripl)(?:e|es|ed|ing) (?:(?:the|its|all|each|every|both|4|of|length|lengths) )*sides?\\b(?! of a)|\\b(doubl|tripl)(?:e|es|ed|ing) (?:the|its|both) length and (?:the |its )?width\\b|\\b(?:[Ee]ach side|[Ee]very side|(?:[Tt]he|[Ii]ts|[Aa]ll(?: 4| four)?|[Tt]he [a-z]+'s) (?:side lengths?|sides)|[Tt]he length and (?:the )?width) (?:of the [a-z]+ )?(?:is|are|was|were) (?:then |now )?(doubl|tripl)ed\\b", s))]
    if not 變:
        return (題, 1)
    if len(變) != 1 or re.search('\\d', 前[變[0][0]]) or (not re.search('\\b(?:new|now|larger|bigger|enlarged)\\b', 問)):
        raise 不乘('邊變了幾倍，問的是變以前還是以後不清楚')
    k, m = 變[0]
    問 = re.sub('What will the new (area|perimeter) be\\?', 'What is the \\1?', re.sub('\\bnew (?=area|perimeter)(?!.* be\\?)|\\b(?:larger|bigger|enlarged) | now(?=\\?)', '', 問))
    return (' '.join([*前[:k], *前[k + 1:], 問]), 倍們[(m[1] or m[2] or m[3]).lower()])

def 照中文(題: str) -> str:
    import 單位換算
    表 = _表()['中文']
    們 = lambda k: '|'.join(sorted(表[k], key=len, reverse=True))
    形 = {k for k in ('正方形', '長方形') if re.search(們(k), 題)}
    量 = '(\\d+) ?(公尺|公分|公里)(?!平方)'
    問 = re.search('(?:幾|多少) ?(平方)?(公尺|公分|公里)[^，。]*？$', 題.strip())
    數 = re.findall(量, 題)
    if len(形) != 1 or not 問 or len(re.findall('\\d+', re.sub(們('一圈'), '', 題))) != len(數) or ({u for _, u in 數} != {問[2]}) or re.search(們('不算'), 題):
        return 題
    單, 們單 = 單位換算.單位({'公尺': 'meter', '公分': 'centimeter', '公里': 'kilometer'}[問[2]]).english[:2]
    問的 = 題[題.rfind('，', 0, 問.start()) + 1:] if 問[1] else 題
    if bool(問[1]) != bool(re.search(們('面積'), 題)) or (not 問[1] and (not re.search(們('周長'), 問的))):
        return 題
    if 形 == {'正方形'} and len(數) == 1 and re.search(f'邊[^，。\\d]{{0,4}} ?{量}', 題):
        身, 名 = (f'A square has sides of {數[0][0]} {們單}.', 'square')
    elif 形 == {'長方形'} and len(數) == 2 and (長 := re.search(f'長[^，。\\d形寬]{{0,3}} ?{量}', 題)) and (寬 := re.search(f'寬[^，。\\d]{{0,3}} ?{量}', 題)):
        身, 名 = (f'A rectangle is {長[1]} {們單} long and {寬[1]} {們單} wide.', 'rectangle')
    else:
        return 題
    return f"{身} What is the {('area' if 問[1] else 'perimeter')} of the {名}?"

def _多少錢(題: str) -> tuple:
    import 題文正規
    不動 = (題, F(1), F(0), {})
    t = re.sub('(?i)(?<![\\w$])(\\d[\\d.]*) dollars?(?= (?:per|a|for each|for every) square)', '$\\1', 題)
    if not (價 := re.search(f'\\$(\\d[\\d.]*) (?:per|a|for each|for every) square ({_單})\\b', t)):
        return 不動
    t, 有折 = re.subn('(?i)(?:,? and |(?<=[.] ))(?:there is|he gets|she gets|they get) (?:a|an) \\d[\\d.]*% discount\\.?(?=[ .]|$)', '.', t)
    倍 = 折 = F(1)
    if 有折:
        if 有折 != 1 or len(re.findall('\\d%', 題)) != 1:
            return 不動
        倍 = 折 = 1 - F(re.search('(\\d[\\d.]*)% discount', 題)[1]) / 100
        t = re.sub('\\s*\\.(?:\\s*\\.)+', '.', t)
    *前, 問 = 題文正規.切句(t)
    前 = [re.sub('^[A-Z][a-z]+ing(?: (?:the )?[a-z]+)? costs (?=\\$)', 'It costs ', s) for s in 前]
    前, 面數, 洞 = _幾面和洞(前)
    說幾面 = 面數
    價單 = 法._單數(_全寫.get(價[2].lower(), 價[2].lower()))
    量單 = {法._單數(_全寫.get(u.lower(), u.lower())) for s in 前 if '$' not in s for u in re.findall(f'\\d (?:square )?({_單})\\b', s)}
    if len(量單) == 1 and (單 := next(iter(量單))) != 價單:
        if _比[單][0] != _比[價單][0]:
            raise 不乘('價錢和長度的單位一個公制一個英制')
        倍 *= (_比[單][1] / _比[價單][1]) ** 2
    m = re.fullmatch('(?:How much (?:does|did|do|will|would) (?:it|(?:the|all the) (?P<誰>(?:[a-z]+ )?[a-z]+)) cost(?: to (?P<做>[a-z]+) (?:it|them|(?:the|all the|all \\d+|the \\d+|one|each) (?P<哪>[a-z]+))(?P<外> (?:without|not counting|excluding|except) [a-z ]+)?)?|What is the (?:final |total )?(?:price|cost)(?: (?:of|to) (?P<做二>[a-z]+)?(?: ?the (?P<哪二>[a-z]+))?)?)\\?', 問)
    if not m:
        if 面數 > 1 or 洞 or 有折:
            raise 不乘('有好幾面、窗戶或打折，問的不是一共多少錢')
        return 不動
    提過 = {法._單數(w) for s in 前 for w in re.findall('[a-z]+', s.lower())} | {w.removesuffix('ing') for s in 題文正規.切句(題)[:-1] for w in re.findall('[a-z]+ing\\b', s.lower())}
    做 = (m['做'] or m['做二'] or '').removesuffix('ing')
    if 做 in _圍 | {'enclose', 'surround', 'frame', 'border'}:
        raise 不乘(題目沒說('問的是圍起來多少錢，題目只說一平方多少錢'))
    for w in (*(m['誰'] or '').split()[-1:], m['哪'], m['哪二']):
        if w and 法._單數(w) not in 提過 and (w.removesuffix('ing') not in 提過) and (w not in ('painting', 'job', 'work', 'project')):
            raise 不乘(題目沒說(f'{w} 多少錢沒說'))
    if 洞 and (not re.search('(?i)\\bwall|paint', 題)):
        raise 不乘('門窗要不要扣，說不準')
    if 洞 and (m['哪'] or '') in _洞字:
        raise 不乘('問的是窗戶本身')
    有成 = any((re.search('(?i)%|\\b(?:half|quarter|third|fifths?)\\b', s) for s in 前))
    if 有成 and (哪 := m['哪']) and any((re.match(f'(?:An?|The) (?:[a-z]+ )*{哪}\\b', s) for s in 前[:1])):
        raise 不乘('問的是整塊還是蓋住的，說不準')
    if 有成 and (洞 or 面數 > 1):
        raise 不乘('只漆一部分又有好幾面，還不會')
    if 面數 > 1:
        if re.search('\\b(?:one|each)\\b', 問):
            面數 = 1
        elif not re.search('\\b(?:all|total|them|[a-z]+s)\\b(?!\\w)', 問.replace('does', '').replace('is', '').replace('costs', '')):
            raise 不乘('問一面還是全部不清楚')
    return (' '.join([*前, 'What is the total cost?']), 倍 * 面數, 洞 * F(價[1]) * 倍 * 面數, {'打折剩': 折, '幾面': F(說幾面), '扣掉多大': 洞})
_洞字 = {'window', 'windows', 'door', 'doors', 'doorway', 'opening', 'openings'}

def _幾面和洞(前: list) -> tuple:
    出, 面數, 洞 = ([], 1, F(0))
    洞 = F(0)
    for k, s in enumerate(前):
        if (m := re.fullmatch('(?:There are|[A-Z][a-z]* (?:[a-z]+ )?has|(?:He|She|They|[A-Z][a-z]+) (?:wants to paint|paints|will paint|needs to paint)) (\\d+) (?:(?P<同>identical|equal|such|of these|of the same|same-sized) )?(?P<物>[a-z]+)s(?: like this| of (?:this|the same) size| of that size)?\\.', s)) and m['物'] + 's' not in _洞字:
            物 = m['物']
            別 = [x for i, x in enumerate(前) if i != k and re.search(f'\\b{物}\\b', x) and re.search(f'\\d (?:square )?{_單}', x) and ('$' not in x)]
            if len(別) == 1 and (m['同'] or re.match(f'(?:Each|Every) {物}\\b', 別[0])) and (面數 == 1):
                面數 = int(m[1])
                continue
        洞式 = '(?P<幾>an?|one|\\d+) (?P<洞>windows?|doors?|doorways?|openings?)'
        面式 = f'(?P<大>\\d[\\d.]*) square (?P<單>{_單})'
        if (m := (re.fullmatch(f'(?:It|The [a-z]+|Each [a-z]+) has {洞式} (?:with an area of|that (?:is|covers|measures|has an area of)|of|covering|measuring) {面式}(?: each)?\\.', s) or re.fullmatch(f'(?P<幾>An?|One) (?P<洞>window|door|doorway|opening)(?: (?:in|on) (?:the|this) [a-z]+)? (?:covers|is|has an area of|takes up|measures) {面式}(?: of the [a-z]+)?\\.', s))):
            幾 = int(m['幾']) if m['幾'].isdigit() else 1
            if 幾 > 1 and (not s.endswith('each.')):
                raise 不乘('幾個窗戶，一個多大沒說清楚')
            洞 += 幾 * F(m['大'])
            continue
        出.append(re.sub('^(?:Each|Every) (?=[a-z]+ is \\d)', 'The ', s) if 面數 > 1 else s)
    return (出 if 面數 > 1 or 洞 else 前, 面數, 洞)

def _整理(題: str) -> str:
    from 比例的說法 import _寫成數字
    t = _誰做了幾成(題.replace('’', "'").replace('²', '2'))
    t = re.sub('(?i)\\bat right angles to the base\\b|\\bat right angles\\b|\\bperpendicular(?: to the base)?\\b', '', t)
    t = re.sub('(?i)\\bfrom the base to the (?:opposite )?(?:vertex|top|corner)\\b', 'in height', t)
    t = re.sub('(?i)\\b(three|two|one|four|five) (fifth|fourth|quarter|third|eighth|tenth|half)s?\\b', lambda m: _幾分(m[1], m[2]), t)
    t = re.sub('(?i)\\b(a quarter|a half|half|a third) of (?=(?:it|the [a-z]+) (?:is|are|was|were)\\b)', lambda m: _幾分('one', m[1].split()[-1]) + ' of ', t)
    t = re.sub('(?i)\\b(covers?|covered|occupy|occupies|fills?) (a quarter|a half|half|a third) of (?=it\\b|the [a-z]+)', lambda m: f"{m[1]} {_幾分('one', m[2].split()[-1])} of ", t)
    t = re.sub('(?i)\\b(covers?|covered|occupy|occupies|fills?) (\\d+)/(\\d+) of (?=it\\b|the [a-z]+)', lambda m: f'{m[1]} {F(int(m[2]), int(m[3])) * 100}% of ', t)
    t = re.sub('(?i)\\bparallel sides\\b', 'bases', t)
    t = re.sub('(?i)\\b(?:the )?distance between (?:them|the bases)\\b', 'the height', t)
    t = re.sub('(?i)-shaped\\b', ' shaped', t)
    t = _底的說法(t.replace('³', '3'))
    t = _寫成數字(t)
    t = re.sub('(?i)(?<=\\d) percent\\b', '%', t)
    t = re.sub('(?i),? (?:assuming|ignoring|neglecting|disregarding) [^.?]+(?=[.?])', '', t)
    t = re.sub(f'(?i)\\bthe ([a-z]+) and +([a-z]+) of (an? [a-z ]+?) (?:measure|are) (\\d[\\d.]* {_單}) and (\\d[\\d.]* {_單}),? respectively', 'The \\1 of \\3 is \\4 and its \\2 is \\5', re.sub('(?<=\\d) cm\\b', ' centimeters', t))
    t = re.sub('(?<=\\d)[ -]by[ -](?=\\d)', ' by ', t)
    t = re.sub(f'(?<=\\d)-(?={_單}\\b|square|liter)', ' ', t)
    for 短, 長 in (('cm', 'centimeters'), ('m', 'meters'), ('ft', 'feet'), ('mm', 'millimeters')):
        t = re.sub(f'(?<=\\d) {短}\\b', f' {長}', t)
    數 = '\\d[\\d.]*'
    for _ in range(3):
        t = re.sub(f'\\b({數})(,? and |, | by )({數}) ({_單})\\b', '\\1 \\4\\2\\3 \\4', t)
    if not any(map(_形的, re.findall('[a-z]+', re.sub(f'\\bsquare (?={_單}\\b)', '', t.lower())))):
        t = re.sub(f'\\b(An?|The) ([a-z]+ (?:is|measures|was) {數} {_單}(?: long)?,? (?:by|and) {數} {_單}(?: wide)?\\.)', lambda m: f"{('A' if m[1] == 'An' else m[1])} rectangular {m[2]}", t, count=1)
        t = re.sub(f'\\b(An?|The) ([a-z]+ (?:has|had) an area of {數} square {_單}\\.)', lambda m: f"{('A' if m[1] == 'An' else m[1])} rectangular {m[2]}", t, count=1)
    return re.sub('\\s+', ' ', t).strip()

def _底的說法(t: str) -> str:
    t = re.sub(f'(?i)(?<=\\d) ?(cm|mm|m|ft|{_單})3(?!\\d)', ' cubic \\1', t)
    for 短, 長 in (('cm', 'centimeters'), ('m', 'meters'), ('ft', 'feet'), ('mm', 'millimeters')):
        t = re.sub(f'(?i)\\bcubic {短}\\b', f'cubic {長}', t)
    if not re.search(f'(?i)\\bcubic {_單}\\b', t):
        return t
    t = re.sub('(?i)\\bvolume equals\\b', 'volume is', t)
    t = re.sub('(?i) of the (?:rectangular )?(?:object|solid)(?=[^.?]*[.?]$)', '', t)
    t = re.sub('(?i)\\b(?:the )?(?:vertical dimension|missing height)\\b', 'the height', re.sub('(?i)\\bits vertical dimension\\b', 'its height', t))
    t = re.sub('(?i)\\b(rectangular) (?:solid|object|block|solid block)\\b(?=[^.?]*\\bvolume\\b| (?:measures|in|is|has)\\b|[.?])', '\\1 prism', t)
    t = re.sub('(?i)\\b(?:solid |rectangular )?cuboid\\b', 'rectangular prism', t)
    兩 = f'(\\d[\\d.]*(?: {_單})?) (?:and|by) (\\d[\\d.]* {_單})'
    t = re.sub(f'(?i)\\btwo sides of (?:its|the) (?:rectangular )?(?:base|bottom) (?:measure|are) {兩}', 'Its base is \\1 by \\2', t)
    t = re.sub(f'(?i)\\b(has|with) (?:base sides|a (?:base|bottom)(?: with sides)?|bottom sides) (?:of|measuring) {兩}', '\\1 a base of \\2 by \\3', t)
    return re.sub('(?i)\\b(?:the|its) bottom (?=(?:measures|is) \\d)', 'Its base ', t)

def _幾分(上: str, 下: str) -> str:
    import 數詞
    分 = 2 if 下.lower() == 'half' else 4 if 下.lower() == 'quarter' else 數詞.第幾.get(下.lower())
    return f'{F(數詞.一到(12)[上.lower()], 分) * 100}%' if 分 else f'{上} {下}'

def _形的(w: str) -> str:
    return _表()['形'].get(w) or _表()['形'].get(w.removesuffix('s')) or ('箱' if w.removesuffix('s') in _表()['箱'] else '')

class _塊:

    def __init__(self, 形, 名):
        self.形, self.名, self.格, self.排, self.幾, self.沒蓋 = (形, {名} if 名 else set(), {}, [], 1, False)

    def 記(self, 哪, v):
        哪 = '邊' if 哪 in ('長', '寬') and self.形 in ('正方', '方塊') else 哪
        哪 = '平行邊' if 哪 in ('長', '底') and self.形 == '梯' else 哪
        if 哪 == '底' and self.形 == '箱':
            self.排.append(v)
            return
        if 哪 == '平行邊':
            self.格.setdefault('平行邊', []).append(v)
            if len(self.格['平行邊']) > 2:
                raise 不乘('平行邊有三條')
        elif 哪 in self.格:
            raise 不乘(f'{哪} 說了兩次')
        else:
            self.格[哪] = v

    def 定(self):
        if '周長' in self.格 and self.形 in ('正方', '長方') and (not self.排):
            圈 = self.格.pop('周長')
            if self.形 == '正方' and (not self.格):
                self.格['邊'] = 圈 / 4
            elif self.形 == '長方' and len(self.格) == 1 and ((有 := next(iter(self.格))) in ('長', '寬')) and (圈 / 2 > self.格[有]):
                self.格['寬' if 有 == '長' else '長'] = 圈 / 2 - self.格[有]
            else:
                raise 不乘('一圈說了，邊對不上')
        elif '周長' in self.格:
            raise 不乘('這個形狀的一圈還不會')
        if self.形 == '長方' and {'長', '寬', '高'} <= {*self.格}:
            self.形 = '箱'
        if self.形 == '長方' and (not self.排) and ('高' in self.格) and (len({'長', '寬'} & {*self.格}) == 1):
            self.格['寬' if '長' in self.格 else '長'] = self.格.pop('高')
        if not self.排:
            return self._倒推()
        缺 = [k for k in (('邊',) if self.形 in ('正方', '方塊') else ('長', '寬', '高')) if k not in self.格]
        if self.形 == '長方' and len(self.排) == 3 and (not self.格):
            self.形, 缺 = ('箱', ['長', '寬', '高'])
        if self.形 == '長方' and len(self.排) == 2 and ({*self.格} == {'高'}):
            self.形 = '箱'
        if len(self.排) > len(缺) or self.形 in ('三角', '梯', '平行四邊', '輪'):
            raise 不乘('有數不知道是哪一格')
        for k, v in zip(缺, self.排):
            self.格[k] = v
        self.排 = []
        self._倒推()

    def _倒推(self):
        if '體積' not in self.格:
            return
        缺 = [k for k in ('長', '寬', '高') if k not in self.格]
        if self.形 != '箱' or (len(缺) > 1 and (not ('面積' in self.格 and 缺 == ['長', '寬', '高']))):
            raise 不乘('說了體積，邊還不夠')
        if len(缺) == 1:
            甲, 乙 = (self.格[k] for k in ('長', '寬', '高') if k != 缺[0])
            self.格[缺[0]] = self.格['體積'] / (甲 * 乙)
        elif 缺:
            self.格['高'] = self.格['體積'] / self.格['面積']
        elif self.格['長'] * self.格['寬'] * self.格['高'] != self.格['體積']:
            raise 不乘('體積跟三邊對不上')

    def 要(self, *格們):
        for k in 格們:
            if k not in self.格:
                raise 不乘(f'沒說{k}')
        return [self.格[k] for k in 格們]

    def 面積(self):
        if '面積' in self.格:
            return self.格['面積']
        if self.形 == '正方':
            return self.要('邊')[0] ** 2
        if self.形 == '三角':
            a, h = self.要('底', '高')
            return a * h / 2
        if self.形 == '平行四邊':
            a, h = self.要('底', '高')
            return a * h
        if self.形 == '梯':
            兩, h = self.要('平行邊', '高')
            if len(兩) != 2:
                raise 不乘('平行邊要兩條')
            return sum(兩) * h / 2
        if self.形 == '長方':
            a, b = self.要('長', '寬')
            return a * b
        raise 不乘('這個形狀的面積不會')

    def 三邊(self):
        return [self.要('邊')[0]] * 3 if self.形 == '方塊' else self.要('長', '寬', '高')

    def 周長(self):
        if self.形 == '正方':
            return 4 * self.要('邊')[0]
        a, b = self.要('長', '寬')
        return 2 * (a + b)

def 是什麼形(字: str) -> str:
    return _形的(字)

def 說到邊(字們) -> bool:
    return bool(_表()['邊'] & {*字們})

def 說拿掉或剩下(字們) -> bool:
    return bool((_表()['拿掉'] | _表()['剩下']) & {*字們})

def 多大一塊(形: str, **格) -> F:
    塊 = _塊(形, '')
    for 哪, v in 格.items():
        塊.記(哪, F(v))
    return 塊.面積()

def _讀(句們: list) -> tuple:
    表 = _表()
    塊們, 帳 = ([], {'幾成': None, '錢': None, '升': [], '拿掉': None, '東西': set(), '缺口': F(0), '圈': None, 'π': None})
    單們, 主單 = (set(), '')
    格字 = {w: k for k in ('長', '寬', '高', '底', '平行邊', '邊', '直徑', '半徑') for w in 表[k]} | {'perimeter': '周長'}
    現 = None
    import 接基本行
    for 句 in 句們:
        低句 = 句.lower()
        動們 = {x for d in 語.取欄(接基本行.基本行(句), '動') for x in d['原字'].lower().split()} | {d['原字'].lower() for d in 語.取欄(接基本行.基本行(句), '動')}
        片 = [m for m in re.finditer(f'(?P<錢>\\$\\d[\\d.]*)|(?P<成>\\d[\\d./]*%)|(?P<體>\\d[\\d.]*) cubic (?P<體單>{_單})\\b|(?P<面>\\d[\\d.]*) square (?P<面單>{_單})\\b|(?P<升>\\d[\\d.]*(?: liters?\\b))|(?P<量>\\d[\\d.]*) (?P<單>{_單})\\b|(?P<數>\\d+(?:[./]\\d+)?)|(?P<字>[A-Za-z]+)|(?P<點>[,.;])', 句)]
        句體積 = False
        句塊, 待 = ([], [])
        for i, m in enumerate(片):
            if m['量']:
                右 = []
                for x in 片[i + 1:]:
                    if x['量'] or x['點'] or (x['字'] and x['字'].lower() in ('and', 'by', 'with')) or x['數']:
                        break
                    右.append(x['字'].lower() if x['字'] else '')
                左 = []
                for x in reversed(片[:i]):
                    if x['量'] or (x['數'] and (not 左)):
                        break
                    if x['字']:
                        左.append(x['字'].lower())
                哪 = next((格字[w] for w in 右 if w in 格字), '') or next((格字[w] for w in 左 if w in 格字), '')
                單 = 法._單數(_全寫.get(m['單'].lower(), m['單'].lower()))
                主單 = 主單 or 單
                if _比[單][0] != _比[主單][0]:
                    raise 不乘('公制英制混用')
                值 = F(m['量']) * _比[單][1] / _比[主單][1]
                if {*右} & {'gate', 'opening', 'gap', 'gateway', 'doorway'}:
                    帳['缺口'] += 值
                    continue
                if {*左[:2]} & {'rolls', 'travels', 'rolled', 'traveled'}:
                    帳['走'] = 值
                    continue
                接名 = next((k for k, w in enumerate(右) if _形的(w)), None)
                if not next((1 for w in 右 if w in 格字), 0) and 接名 is not None and (接名 <= 1) and (not 哪) or (右[:1] and _形的(右[0])):
                    待.append((哪 if 哪 and 右 and (not _形的(右[0])) else '', 值))
                    continue
                if i + 1 < len(片) and 片[i + 1]['字'] and (片[i + 1]['字'].lower() == 'by') and (現 is None or _後面才有名(片, i)):
                    待.append(('', 值))
                    continue
                if 現 is None or 待:
                    待.append((哪, 值))
                elif 哪:
                    現.記(哪, 值)
                elif 現.格.get('平行邊') and len(現.格['平行邊']) == 1 and (現.形 == '梯'):
                    現.記('平行邊', 值)
                else:
                    現.排.append(值)
            elif m['成']:
                if 帳['幾成'] is not None:
                    raise 不乘('兩個幾成')
                帳['幾成'] = F(m['成'].rstrip('%')) / 100
            elif m['面']:
                單 = 法._單數(_全寫.get(m['面單'].lower(), m['面單'].lower()))
                主單 = 主單 or 單
                if _比[單][0] != _比[主單][0]:
                    raise 不乘('公制英制混用')
                值 = F(m['面']) * (_比[單][1] / _比[主單][1]) ** 2
                if {*re.findall('[a-z]+', 低句)} & (表['蓋住'] | 表['拿掉']):
                    if 帳.get('蓋面') is not None or 帳['幾成'] is not None:
                        raise 不乘('蓋住的說了兩次')
                    帳['蓋面'] = 值
                elif 現 is None or (not re.search('\\barea of $', 低句[:m.start()]) and 'area' not in 低句):
                    raise 不乘('這個面積是誰的')
                else:
                    現.記('面積', 值)
            elif m['體']:
                單 = 法.單位單數(_全寫.get(m['體單'].lower(), m['體單'].lower()))
                主單 = 主單 or 單
                if _比[單][0] != _比[主單][0]:
                    raise 不乘('公制英制混用')
                值, 後字 = (F(m['體']) * (_比[單][1] / _比[主單][1]) ** 3, [x['字'].lower() if x['字'] else '' for x in 片[i + 1:i + 3]])
                if 後字 == ['of', 'water'] and 主單 == 'centimeter':
                    帳['升'].append(值 / 1000)
                    句體積 = True
                elif 後字[:1] == ['of'] or not 現 or 現.形 not in ('箱', '方塊') or (not {*re.findall('[a-z]+', 低句)} & 表['體積']):
                    raise 不乘('這個體積是誰的')
                else:
                    現.記('體積', 值)
                    句體積 = True
            elif m['升']:
                帳['升'].append(F(m['升'].split()[0]))
            elif m['錢']:
                if 帳['錢']:
                    raise 不乘('兩個價錢')
                後 = 低句[m.end():]
                每 = re.match(f' (?:per|a|an|for each|for every|each) ?(square )?({_單}|tile)?\\b', 後)
                if not 每:
                    raise 不乘('多少錢一個沒說')
                帳['錢單'] = 每[2]
                帳['錢'] = (F(m['錢'][1:]), '面' if 每[1] else '長' if 每[2] and 每[2] != 'tile' else '個')
            elif m['數']:
                後字 = [x['字'].lower() for x in 片[i + 1:i + 8] if x['字']]
                if '/' in m['數'] or m['數'] == '3.14':
                    if re.search('\\b(?:for|as) (?:pi|π)\\b', 低句) or re.search('\\bpi\\b', 低句):
                        帳['π'] = F(m['數'])
                        continue
                if 後字[:1] == ['bases']:
                    continue
                if 後字[:1] and 後字[0] in 表['邊'] and (m['數'] != '1'):
                    raise 不乘('說的是幾條邊')
                if {*後字[:2]} & _圈:
                    帳['圈'] = F(m['數'])
                    continue
                if 後字 and 後字[0] not in ('square', 'rectangular') and ('/' not in m['數']) and ('are' in 低句[:m.start()].split()[-2:]) and (b := next((b for b in 塊們 if 後字[0].removesuffix('s') in b.名), None)):
                    b.幾 = int(F(m['數']))
                    continue
                if (k := next((k for k, w in enumerate(後字) if _形的(w) and _形的(w) != '箱'), None)) is not None and '/' not in m['數'] and (k <= 3):
                    待.append(('幾', int(F(m['數']))))
                elif 後字[:1] in (['corners'], ['corner'], ['identical'], ['equal']) and 現 is not None:
                    現.幾 = int(F(m['數']))
                elif m['數'] == '1':
                    continue
                else:
                    raise 不乘(f"{m['數']} 不知道是什麼")
            elif m['字']:
                w = m['字'].lower()
                形 = _形的(w)
                前字 = 片[i - 1]['字'].lower() if i and 片[i - 1]['字'] else ''
                if 形 and (not (w == 'square' and (not (前字 in ('a', 'the') and i + 2 < len(片) and 片[i + 2]['字'] and (片[i + 2]['字'].lower() in ('has', 'is', 'with', 'measures')))) and (i + 1 < len(片)) and 片[i + 1]['字'] and re.fullmatch(_單, 片[i + 1]['字'].lower()))):
                    後 = next((x['字'].lower() for x in 片[i + 1:i + 3] if x['字'] and x['字'].lower() != 'shaped'), '')
                    後們 = []
                    for x in 片[i + 1:i + 5]:
                        if not x['字'] or (y := x['字'].lower()) in 動們 or y in 表['不改意思'] - {'sheet', 'card', 'piece'} | 表['蓋住'] | 表['拿掉'] or (y in 格字 and y != 'base') or (re.fullmatch(_單, y) and (not (w == 'square' and y == 'yard'))):
                            if x['字'] and x['字'].lower() == 'shaped':
                                continue
                            break
                        後們.append(y)
                    if w == 'rectangular' and 後們[:1] == ['base'] and any((b.形 == '箱' for b in 塊們)):
                        現 = next((b for b in 塊們 if b.形 == '箱'))
                        continue
                    是形容 = w.endswith(('ar', 'al')) or (w == 'square' and 後 and (i + 1 < len(片)) and 片[i + 1]['字'] and (後 not in 表['不改意思']) and (後 not in 格字) and (後 not in 表['蓋住'])) or (i + 1 < len(片) and 片[i + 1]['字'] and (片[i + 1]['字'].lower() == 'shaped'))
                    名 = 後 if 是形容 and 後 and (後 not in 格字) else w.removesuffix('s') if w not in 表['形'] or w in ('cubes',) else w
                    if 是形容 and any((_形的(x) == '箱' for x in 後們)):
                        形 = '箱'
                    舊 = next((b for b in 塊們 if 名 in b.名 or 名.removesuffix('s') in b.名), None)
                    if 舊 is None and 前字 in ('the', 'its', 'this', 'that') and (len(塊們) == 1) and (not 是形容) and (塊們[0].形 == 形):
                        舊 = 塊們[0]
                    if 舊 is not None and 舊.形 == '箱' and (舊.格 or 舊.排) and (not 待) and {'a', 'an'} & {x['字'].lower() for x in 片[max(0, i - 2):i] if x['字']}:
                        raise 不乘('有兩個箱子')
                    if 舊 is None:
                        現 = _塊(形, 名.removesuffix('s'))
                        塊們.append(現)
                    else:
                        現 = 舊
                        現.形 = 形 if 現.形 == '長方' and 形 == '箱' else 現.形
                    for 哪, v in 待:
                        現.幾 = v if 哪 == '幾' else 現.幾
                        if 哪 and 哪 != '幾':
                            現.記(哪, v)
                        elif not 哪:
                            現.排.append(v)
                    待 = []
                    句塊.append(現)
                    if 是形容:
                        現.名 |= {x.removesuffix('s') for x in 後們 if x not in 格字}
                        帳['東西'] |= {*後們}
                    if 名 != w:
                        帳['東西'].add(名)
                elif next((b for b in 塊們 if w in b.名 or w.removesuffix('s') in b.名), None):
                    現 = next((b for b in 塊們 if w in b.名 or w.removesuffix('s') in b.名))
                    句塊.append(現)
                elif 待 and 前字 not in ('of',) and (w not in 表['不改意思'] | 表['蓋住'] | 表['拿掉']) and (w not in 格字) and all((not k or k == '幾' for k, _ in 待)):
                    現 = next((b for b in 塊們 if w in b.名), None) or _塊('長方', w)
                    塊們.append(現) if 現 not in 塊們 else None
                    if i + 1 < len(片) and 片[i + 1]['字'] and ((y := 片[i + 1]['字'].lower()) not in 表['不改意思'] | 表['蓋住'] | 表['拿掉']) and (y not in 格字):
                        現.名.add(y)
                    現.排 += [v for k, v in 待 if not k]
                    待 = []
                    句塊.append(現)
                    帳['東西'].add(w)
                elif w in ('card', 'board', 'sheet', 'wall', 'floor') and 前字 in ('a', 'the') and (not 待):
                    現 = next((b for b in 塊們 if b.形 == '長方'), None) or _塊('長方', w)
                    塊們.append(現) if 現 not in 塊們 else None
                    現.名.add(w)
                    句塊.append(現)
                elif w in ('card', 'paper') and 待:
                    現 = _塊('長方', w)
                    塊們.append(現)
                    現.排 += [v for k, v in 待 if not k]
                    待 = []
                    句塊.append(現)
        if 待:
            raise 不乘('有數不知道是誰的')
        字們 = re.findall('[a-z]+', 低句)
        if {*字們} & 表['拿掉']:
            小 = [b for b in 句塊 if b is not 塊們[0]] or [b for b in 塊們[1:]]
            if ('from' in 字們 or 'out of' in 低句) and len(句塊) == 2:
                小 = [句塊[0]]
            if len({id(b) for b in 小}) != 1 or 帳['拿掉'] is not None:
                raise 不乘('拿掉的是哪一塊')
            帳['拿掉'] = 小[0]
            if re.search('\\b(?:each|every|the)(?: of (?:its|the))?(?: 4)? corners?\\b', 低句) and re.search('\\beach|every|4 corners', 低句) and (小[0].幾 == 1):
                小[0].幾 = 4
        for b in 塊們:
            b.沒蓋 = b.沒蓋 or (b in 句塊 and bool(re.search('\\bopen(?:-top| top)?\\b|\\bno lid\\b|\\bwithout a lid\\b', 低句)))
        if (比 := ({*字們} & (表['在比'] | {'volume', 'surface', 'total', 'combined'}) - ({'volume'} if 句體積 else set()))):
            raise 不乘(f'「{sorted(比)[0]}」是在跟別的比')
        if re.search('\\bnot\\b|\\bno\\b(?! lid)', 低句) and (not 帳['缺口']):
            raise 不乘('描述裡有否定，還不會')
        認 = 表['不改意思'] | 表['拿掉'] | 表['蓋住'] | {*格字} | 帳['東西'] | {n for b in 塊們 for n in b.名} | {n + 's' for b in 塊們 for n in b.名}
        for m in re.finditer('\\b(?:sheet|piece|slab|plate|board|area|block|[a-z]+) of ([a-z]+)\\b', 低句):
            if m[0].split()[0] in {'sheet', 'piece', 'slab', 'plate', 'board', 'block'} | {n for b in 塊們 for n in b.名} and m[1] not in 認:
                帳['東西'].add(m[1])
                認 = 認 | {m[1]}
        生 = [w for w in 字們 if w not in 認 and (not _形的(w)) and (not re.fullmatch(_單, w)) and (w not in (表['體積'] | {'cubic'} if 句體積 else ())) and (w not in {'top', 'no', 'costs', 'cost', 'per', 'use', 'pi', 'without'} | _圈 | _滾) and (not (帳['缺口'] and w in _圍))]
        for a, b in zip(字們, 字們[1:]):
            if a in 生 and (_形的(b) or any((b in x.名 for x in 塊們))):
                生 = [w for w in 生 if w != a]
                帳['東西'].add(a)
        if (動 := [w for w in 生 if w in 動們]):
            raise 不乘(f'{動[0]} 這個動作不認得')
        帳['生'] = [*帳.get('生', []), *生]
        if 帳['幾成'] is not None and '蓋' not in 帳 and ('%' in 低句):
            if not {*字們} & 表['蓋住']:
                raise 不乘('這個幾成說的是什麼')
            帳['蓋'] = True
        帳['字'] = {*帳.get('字', ()), *字們}
        帳['又加'] = 帳.get('又加', False) or {'another', 'added'} <= {*字們}
    塊們 = [b for b in 塊們 if b.格 or b.排] or 塊們
    for b in 塊們:
        b.定()
    return (塊們, 帳, 主單)
_全寫 = {'cm': 'centimeter', 'm': 'meter', 'ft': 'foot', 'mm': 'millimeter', 'feet': 'foot'}
_圈 = {'revolutions', 'revolution', 'turns', 'rotations', 'complete', 'full'}
_滾 = {'rolls', 'travels', 'rolled', 'traveled', 'travel', 'roll', 'slipping'}
_圍 = {'fence', 'fencing', 'needs', 'need', 'gate', 'opening', 'gap', 'gateway'}

def _後面才有名(片: list, i: int) -> bool:
    字 = [x['字'].lower() for x in 片[i + 1:] if x['字']]
    單 = [w for w in 字 if not re.fullmatch(_單, w) and w != 'by']
    前 = 片[i - 1]['字'].lower() if i and 片[i - 1]['字'] else ''
    return 前 in ('a', 'an', 'the') and bool(單) and (單[0] not in ('and', 'is', 'has', 'inside', 'with'))

def _蓋的東西(帳: dict, 問字: set) -> set:
    return {*帳.get('生', [])} & 問字

def _算(塊們: list, 帳: dict, 單: str, 問: str) -> tuple:
    表 = _表()
    問原, 問 = (問, re.sub(f'(?i)\\b(face) (?:measuring |that measures )?\\d[\\d.]* {_單} by (?=(?:the|its) (?:height|width|length)\\?)', '\\1 by ', 問))
    低 = 問.lower()
    字們 = re.findall('[a-z]+', 低)
    字 = {*字們}
    主 = 塊們[0] if 帳['拿掉'] is not 塊們[0] else next((b for b in 塊們 if b is not 帳['拿掉']), 塊們[0])
    if 帳['拿掉'] is None and len(塊們) == 2 and ({b.形 for b in 塊們} <= {'長方', '正方'}) and (塊們[1].面積() > 塊們[0].面積()):
        主 = 塊們[1]
    別 = [b for b in 塊們 if b is not 主]
    剩 = bool(字 & 表['剩下']) or (帳['拿掉'] is not None and 'now' in 字)
    原 = bool(字 & 表['原來'])
    蓋 = _蓋的東西(帳, 字)
    提 = [b for b in 塊們 if (b.名 | {n + 's' for n in b.名}) & 字]
    if 帳['生'] and len({法._單數(w) for w in 帳['生']}) > (1 if 帳['幾成'] is not None or 帳['錢'] or 帳.get('蓋面') is not None else 0):
        raise 不乘(f"{帳['生'][0]} 不認得")
    if 主.形 == '正方' and (not 別) and (帳['拿掉'] is None) and (帳['幾成'] is None) and (幾邊 := re.fullmatch('what is the (?:total|combined) length of (2|3|4) (?:of (?:its|the) )?sides(?: of the [a-z]+)?\\?', 低)):
        return (int(幾邊[1]) * 主.要('邊')[0], '幾條邊')
    if 主.形 == '正方' and re.search('\\b(?:each|one|every) side\\b|\\bside length\\b', 低) and re.search('\\blong\\b|\\blength\\b', 低) and (not 字 & {'perimeter', 'area', 'volume', 'faces'}):
        if 別 or 帳['拿掉'] is not None:
            raise 不乘('一邊是哪一塊的')
        return (主.要('邊')[0], '一邊')
    if 主.形 == '箱' and 帳['幾成'] is not None and {'hold', 'holds'} & 字 and (not 字 & {'now', 'currently', 'full', 'more'}):
        raise 不乘('裝得下還是現在有，沒說清楚')
    百 = 'percent' in 字 or 'percentage' in 字
    料 = {m[1] for m in re.finditer('\\bsquare [a-z]+ of ([a-z]+) (?:are|is|will|would|does|do)\\b', 低)}
    生問 = [w for w in 字們 if w not in 表['不改意思'] | 表['拿掉'] | 表['蓋住'] | 表['剩下'] | 表['原來'] | 蓋 | 料 and (not _形的(w)) and (not any((w in 表[k] for k in ('長', '寬', '高', '底', '平行邊', '邊', '直徑')))) and (not any((w in b.名 or w.removesuffix('s') in b.名 or (len(w) > 3 and any((n.endswith(w) for n in b.名))) for b in 塊們))) and (w not in 帳['東西']) and (not re.fullmatch(_單, w)) and (w not in 拔問._字()['命令']) and (w not in {'cost', 'space', 'occupies', 'areas', 'make', 'makes', 'material', 'needed', 'complete', 'without'} | _圈 | _滾 | (_圍 if 帳['缺口'] or 帳['錢'] else set()))]
    if 生問 or re.search('\\d', re.sub('\\b(?:4|5|6) (?:side )?faces\\b|\\ball 6\\b|\\b4 side\\b|\\b2 bases\\b|\\b1 (?:of (?:its|the) )?faces?\\b|\\b\\d+ (?:complete |full )?(?:turns|revolutions|rotations)\\b', '', 低)):
        raise 不乘(f"問句的 {(生問 or ['數'])[0]} 不認得")
    for w in 字們:
        if (形 := _形的(w)) and (not (w == 'square' and re.search(f'\\bsquare {_單}\\b', 低))) and (not any((w in b.名 or w.removesuffix('s') in b.名 or (形 == b.形 and 形 != '箱') or (w == 'rectangular' and b.形 == '箱') for b in 塊們))):
            raise 不乘(f'{w} 沒說過')
    if (m := re.search('\\b(?:does|did|do|can|will) (?:the|this|that) ([a-z]+) (?:cover|occupy|take)\\b', 低)) and (not any((法._單數(m[1]) in b.名 or m[1] in b.名 for b in 塊們))) and (m[1] not in 蓋) and (not _形的(m[1])):
        raise 不乘(f'{m[1]} 沒說過')
    if {'total', 'combined'} & 字 and 'their' in 字 and (len(塊們) > 1):
        raise 不乘('幾塊合起來，還不會')

    def 挖後():
        if 帳.get('蓋面') is not None:
            if 帳['拿掉'] is not None or 帳['幾成'] is not None or 主.面積() <= 帳['蓋面']:
                raise 不乘('剩多少說不準')
            return 主.面積() - 帳['蓋面']
        if 帳['拿掉'] is not None:
            b = 帳['拿掉']
            if 主.形 in ('箱', '方塊', '輪') or b.形 in ('箱', '方塊', '輪'):
                raise 不乘('挖的不是平面的')
            v = 主.面積() - b.幾 * b.面積()
        elif 帳['幾成'] is not None:
            v = 主.面積() * (1 - 帳['幾成'])
        elif len(別) == 1:
            v = 主.面積() - 別[0].幾 * 別[0].面積()
        else:
            raise 不乘('剩的是哪裡')
        if v <= 0:
            raise 不乘('剩的不是正的')
        return v

    def 蓋住的():
        if 帳.get('蓋面') is not None:
            return 帳['蓋面']
        if 帳['幾成'] is not None:
            return 主.面積() * 帳['幾成']
        if 帳['拿掉'] is not None:
            return 帳['拿掉'].幾 * 帳['拿掉'].面積()
        if len(別) == 1:
            return 別[0].幾 * 別[0].面積()
        raise 不乘('蓋住的是哪裡')
    if 主.形 == '輪':
        if 別 or 帳['π'] is None or (not 字 & _圈 | 字 & _滾):
            raise 不乘('輪子問的是什麼')
        一圈 = 帳['π'] * (主.格['直徑'] if '直徑' in 主.格 else 2 * 主.要('半徑')[0])
        圈 = re.search('\\b(\\d+) (?:complete |full )?(?:revolutions|turns|rotations)\\b', 低)
        if '走' in 帳 and (not 圈) and 字 & {'revolutions', 'turns', 'rotations'}:
            return (帳['走'] / 一圈, '轉幾圈')
        幾圈 = F(圈[1]) if 圈 else 帳['圈']
        問單 = re.search(f'how many ({_單})\\b', 低)
        if 幾圈 is None or not 問單 or '走' in 帳:
            raise 不乘('轉幾圈沒說')
        u = _比[法._單數(問單[1])]
        if u[0] != _比[單][0]:
            raise 不乘('公制英制混用')
        return (一圈 * 幾圈 * _比[單][1] / u[1], '走多遠')
    if 帳['圈'] is not None or 帳['π'] is not None or '走' in 帳:
        raise 不乘('不是輪子')
    if 帳['錢'] and 'cost' in 字:
        多少, 每 = 帳['錢']
        if 每 == '面' and 字 & {'fence', 'fencing', 'enclose', 'surround', 'frame', 'border'}:
            raise 不乘(題目沒說('問的是圍起來多少錢，題目只說一平方多少錢'))
        import 詞形
        if 每 == '長' and (not 別) and (帳['幾成'] is None) and _圍 & ({*帳.get('字', ())} | 字):
            if 帳['錢單'] and 單 and (_比[詞形.幹(帳['錢單']) or 帳['錢單']] != _比[詞形.幹(單) or 單]) or 字 & {'half', 'quarter', 'third', 'part', 'side'}:
                raise 不乘('單價和長度的單位不一樣，或只圍一部分')
            return (多少 * (主.周長() - 帳['缺口']), '錢')
        if 每 == '面' and 帳['幾成'] is not None and (not 剩):
            return (多少 * 蓋住的(), '錢')
        if 每 == '面' and (not 別) and (帳['幾成'] is None):
            return (多少 * 主.面積(), '錢')
        if 每 == '個' and len(別) == 1:
            n = 主.面積() / 別[0].面積()
            if n.denominator == 1:
                return (多少 * n, '錢')
        raise 不乘('錢要乘什麼')
    if 帳['缺口']:
        raise 不乘('有缺口，問的不是圍籬的錢')
    if 帳['錢']:
        raise 不乘('說了價錢，問的不是錢')
    if 百:
        分 = 1 - 帳['幾成'] if 剩 and 帳['幾成'] is not None else 帳['幾成'] if 帳['幾成'] is not None else (挖後() if 剩 else 蓋住的()) / 主.面積()
        return (分 * 100, '百分之幾')
    if 字們[:2] == ['how', 'many'] and len(別) == 1 and 別[0].名 & {法._單數(w) for w in 字們[2:4]} and (帳['拿掉'] is None):
        n = 主.面積() / 別[0].面積()
        a, b = 主.要('長', '寬') if 主.形 == '長方' else [主.要('邊')[0]] * 2
        c = 別[0].要('邊')[0] if 別[0].形 == '正方' else None
        if c is None or (a / c).denominator != 1 or (b / c).denominator != 1:
            raise 不乘('鋪不剛好')
        return (n, '幾塊')
    if 主.形 in ('箱', '方塊'):
        if 別:
            raise 不乘('兩個箱子')
        if '體積' in 主.格:
            問邊 = [k for k in ('長', '寬', '高') if 字 & (表[k] - {'long'} if 'how long' not in 低 else 表[k])]
            if 主.幾 != 1 or len(問邊) != 1 or 帳['升'] or (帳['幾成'] is not None) or 剩 or 字 & {'volume', 'surface', 'perimeter', 'liters', 'total', 'faces'}:
                raise 不乘('說了體積，問的不是一邊')
            v = 主.要(問邊[0])[0]
            if 'area' not in 字:
                return (v, '一邊')
            面 = re.search(f'\\bface (?:measuring |that measures )?(\\d[\\d.]*) {_單} by (?:the|its) [a-z]+\\?', 問原.lower())
            if not 面 or F(面[1]) not in [主.格[k] for k in ('長', '寬', '高') if k != 問邊[0] and k in 主.格]:
                raise 不乘('問的是哪一面')
            return (v * F(面[1]), '一面')
        問水深 = 字們[:2] == ['how', 'deep'] or (bool({'depth', 'deep'} & 字) and 'water' in 字 and bool(帳['升']))
        a, b, h = 主.三邊() if not 問水深 else [*主.要('長', '寬'), F(0)]
        升 = bool({'liters', 'liter'} & 字)
        if 問水深:
            if not 帳['升'] or (len(帳['升']) > 1 and (not 帳['又加'])) or 單 != 'centimeter':
                raise 不乘('水有多少沒說')
            return (sum(帳['升']) * 1000 / (a * b), '水深')
        if {'bottom', 'base'} & 字 and 'area' in 字 and (not {'faces', 'side', 'sides'} & 字):
            return (a * b, '底面')
        要面積 = 'area' in 字 or bool(re.search(f'\\bsquare {_單}\\b', 低))
        if 要面積 and re.search('\\b(?:1|one|each) (?:of (?:its|the) )?faces?\\b', 低):
            if 主.形 != '方塊':
                raise 不乘('哪一面')
            return (a * a, '一面')
        if 要面積 and ({'faces', 'surface'} & 字 or 'material' in 字 or 字 & {'cover', 'make', 'needed', 'wrap'}):
            if 主.幾 != 1:
                raise 不乘('好幾個箱子')
            全面 = 2 * (a * b + a * h + b * h)
            面數 = re.search('\\b(5|6|4) (?:side )?faces\\b', 低)
            沒蓋 = 主.沒蓋 or '5 faces' in 低 or 'bottom' in 字
            if 面數 and 面數[1] == '6' and 主.沒蓋 or (面數 and 面數[1] == '4' and ('bottom' not in 字)):
                raise 不乘('幾面對不上')
            return (全面 - a * b if 沒蓋 else 全面, '表面')
        if 'area' in 字 or 'perimeter' in 字:
            raise 不乘('問的是哪一面')
        if 升 or {'volume', 'space', 'hold', 'capacity'} & 字:
            v = a * b * h * (帳['幾成'] if 帳['幾成'] is not None else 1) * (1 - 0)
            if (剩 or 'more' in 字) and 帳['幾成'] is not None:
                v = a * b * h * (1 - 帳['幾成'])
            if 'more' in 字 and 帳['升'] and (帳['幾成'] is None) and 升 and (單 == 'centimeter'):
                v = a * b * h / 1000 - sum(帳['升'])
                if v <= 0 or len(帳['升']) > 1:
                    raise 不乘('已經滿了')
                return (v, '還要幾公升')
            if 'more' in 字 and 帳['幾成'] is None:
                raise 不乘('比誰多')
            if re.search('\\b(?:is|are) in the\\b', 低) and 帳['幾成'] is None:
                raise 不乘('裝了多少沒說')
            if 帳['升']:
                raise 不乘('已經說了幾公升')
            if 升:
                if 單 not in ('centimeter', 'meter'):
                    raise 不乘('公升要公制')
                v = v / 1000 if 單 == 'centimeter' else v * 1000
            if 主.幾 != 1 and (not 字 & {'total', 'combined', 'all', 'altogether', 'together'}):
                raise 不乘('一個的還是全部的')
            return (v * 主.幾, '體積')
        raise 不乘('問箱子的什麼')
    if 帳['升']:
        raise 不乘('平面的沒有幾公升')
    if {'sum', 'average'} & 字 and 'bases' in 字 and (主.形 == '梯'):
        兩 = 主.要('平行邊')[0]
        return (sum(兩) / (2 if 'average' in 字 else 1), '平行邊')
    if {'larger', 'greater', 'bigger', 'smaller', 'less'} & 字 and 'than' in 字 and (len(塊們) == 2) and ('area' in 字) and (帳['拿掉'] is None) and (帳['幾成'] is None):
        位 = sorted(塊們, key=lambda b: next((i for i, w in enumerate(字們) if w in b.名 or w.removesuffix('s') in b.名), 99))
        差 = 位[0].面積() - 位[1].面積()
        差 = -差 if {'smaller', 'less'} & 字 else 差
        if len(提) != 2 or 差 < 0:
            raise 不乘('比的是哪兩塊')
        return (差, '差多少')
    if 'difference' in 字 and 'between' in 字 and (len(塊們) == 2) and ('area' in {法._單數(w) for w in 字們}):
        return (abs(塊們[0].面積() - 塊們[1].面積()), '差多少')
    if 'difference' in 字 or 'more' in 字 or 'than' in 字 or ('times' in 字):
        raise 不乘('差的是哪兩個')
    if 'perimeter' in 字 or 'around' in 字:
        if 帳['拿掉'] is not None or len(提) > 1:
            raise 不乘('一圈是誰的')
        b = (提 or [主])[0]
        if b.幾 != 1 and (not 字 & {*用處的字('全部'), 'combined'}):
            raise 不乘('一塊還是全部')
        return (b.周長() * b.幾, '一圈')
    if 'area' not in 字 and 'areas' not in 字 and (not {'square'} & 字):
        raise 不乘('問的不是面積')
    if 原:
        return (主.面積(), '原來的面積')
    if 'half' in 字 and len(提 or [主]) == 1 and (帳['幾成'] is None) and (帳['拿掉'] is None):
        return ((提 or [主])[0].面積() / 2, '一半的面積')
    if 'half' in 字:
        raise 不乘('一半是誰的')
    if 帳['幾成'] is None and 帳['拿掉'] is None and (not 別) and 字 & {'painted', 'covered'} and ('total' in 字) and (not 剩):
        return (主.面積() * 主.幾, '塗的面積')
    if 剩:
        return (挖後(), '剩下的面積')
    if 帳['拿掉'] is not None and 字 & (表['拿掉'] | {'away'}):
        return (蓋住的(), '拿掉的面積')
    if 帳['幾成'] is not None and (蓋 or 字 & 表['蓋住']):
        return (蓋住的(), '蓋住的面積')
    if 帳['幾成'] is not None and (not 提) or (帳['拿掉'] is not None and 主 in (提 or [主])):
        raise 不乘('問的是原來的還是剩下的')
    if len(提) == 1 or len(塊們) == 1:
        b = (提 or 塊們)[0]
        if b.幾 != 1 and (not 字 & {'total', 'combined', 'all'}):
            raise 不乘('一塊還是全部')
        return (b.面積() * (b.幾 if 字 & {'total', 'combined', 'all'} else 1), '面積')
    raise 不乘('問的是哪一塊')

def _搬出來(問: str) -> list:
    if re.search('(?i)\\bface (?:measuring|that measures) ', 問):
        return [問]
    if (m := re.fullmatch('(?i)(what is .+?) (an? (?:[a-z]+ ){0,2}[a-z]+) (that (?:is|measures|has)|with|whose|measuring) ([^?]*\\d[^?]*)\\?', 問)):
        動 = {'with': 'has', 'whose': 'has', 'measuring': 'measures'}.get(m[3].lower(), m[3].split()[-1])
        return [f'{m[2][0].upper()}{m[2][1:]} {動} {m[4]}.', f'{m[1]} the {m[2].split()[-1]}?']
    if (m := re.fullmatch('(?i)how many ((?:[a-z]+ ){0,2}[a-z]+) (?:with|that have|measuring) ([^?]*?\\d[\\d.]* [a-z]+(?: long| wide)?(?: by \\d[\\d.]* [a-z]+)?) ((?:are|will|would|does|do|can|cover|fit) [^?]*)\\?', 問)):
        return [f'{m[1][0].upper()}{m[1][1:]} have {m[2]}.', f'How many {m[1].split()[-1]} {m[3]}?']
    if (m := re.fullmatch('(?i)((?:what|how) .+?),? (?:when|if) (the [a-z ]+ (?:is|are) \\d[\\d./]*% (?:full|filled|covered)[a-z ]*)\\?', 問)):
        return [f'{m[2][0].upper()}{m[2][1:]}.', f'{m[1]}?']
    if (m := re.fullmatch('(?i)what (?:total )?area (?:do|would|will|can) (\\d+) (?:of (?:these|those|the)|such|identical) ([a-z]+s) cover\\?', 問)):
        return [f'There are {m[1]} {m[2]}.', f'What is the total area of the {m[2]}?']
    return [問]

def _換成問的單位(v, 什麼: str, 單: str, 問: str):
    m = re.search(f'(?i)\\b(?:in|many) (?:square |cubic )?({_單})', 問)
    if not m or not 單 or 什麼 in ('走多遠', '轉幾圈', '幾塊', '百分之幾', '錢', '還要幾公升'):
        return v
    問單 = 法._單數(_全寫.get(m[1].lower(), m[1].lower()))
    if 問單 == 單:
        return v
    if _比[問單][0] != _比[單][0]:
        raise 不乘('公制英制混用')
    維 = {'一圈': 1, '一邊': 1, '幾條邊': 1, '平行邊': 1, '水深': 1, '體積': 3}.get(什麼, 2)
    return v * (_比[單][1] / _比[問單][1]) ** 維

def _帳上的(帳: dict, 題: str) -> list:
    import 接基本行
    出 = [語.行('幾次', '', '', str(v), k, '', '') for k, 格 in 帳.items() for v in (格 if isinstance(格, (tuple, list)) else [格]) if isinstance(v, F) and v not in (0, 1)]
    行 = 接基本行.基本行(題)
    邊 = {d['號'] for d in 語.取欄(行, '詞') if d['原形'] == 'side'}
    return 出 + [語.行('幾次', '', '', 2, '說了哪兩邊', '', '') for d in 語.取欄(行, '數') if d['跟'] in 邊 and d['值'] == '2']

def 自己交代完(行們: list) -> bool:
    return bool(行們)

def 答(題: str) -> tuple:
    import 題文正規
    if not re.search(f'(?i)\\d[ -]?(?:square )?{_單}\\b|(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|teen|ty) {_單}\\b', 題):
        return (None, '沒有長度', [])
    from . import 好幾個一樣的
    if 好幾個一樣的.管得到(題):
        return (None, '好幾塊一樣的，先算一塊再乘', [])
    try:
        from 看前文補問句 import _圓周率放前面
        原題 = 題
        題, 折, 扣, 另算 = _多少錢(題)
        題, 放大 = _邊變幾倍(題)
        句 = 題文正規.切句(_整理(_圓周率放前面(題)))
        if (夾 := re.fullmatch('(?i)if (.+?), (what .+|how .+)', 句[-1])):
            句[-1:] = [夾[1][0].upper() + 夾[1][1:] + '.', 夾[2][0].upper() + 夾[2][1:]]
        詞們 = 題.split()
        if any((乙.strip(".,?'s") in 'ABCDEFGH' and 乙.strip(".,?'s") and 甲[:1].isupper() and 甲[-1:].isalpha() for 甲, 乙 in zip(詞們, 詞們[1:]))):
            raise 不乘('有兩塊用字母分的，還不會')
        句[-1:] = _搬出來(句[-1])
        塊們, 帳, 單 = _讀(句[:-1])
        if len(句) < 2 or not 塊們:
            return (None, '沒有形狀', [])
        v, 什麼 = _算(塊們, 帳, 單, 句[-1])
        v = _換成問的單位(v, 什麼, 單, 句[-1]) * 折 - 扣
        if v <= 0:
            raise 不乘('扣完不是正的')
        if 放大 != 1:
            if 什麼 not in ('面積', '一圈'):
                raise 不乘('邊變了，問的不是面積或一圈')
            v *= 放大 ** (2 if 什麼 == '面積' else 1)
    except 不乘 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), [])
    行 = [語.行('幾次', k, b.幾, '、'.join((f"{k2}＝{(v2 if not isinstance(v2, list) else ' '.join(map(str, v2)))}" for k2, v2 in b.格.items())), b.形, '', ' '.join(sorted(b.名))) for k, b in enumerate(塊們, 1)]
    return (str(v), '', [*行, *_帳上的({**帳, **另算}, 原題), 語.行('幾次', '', '', '', '問的是', '', 什麼)])
