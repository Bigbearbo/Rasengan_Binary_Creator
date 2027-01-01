# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 數詞
import 詞形
import 載入
import 螺旋語 as 語
_分字 = '|'.join(sorted(數詞.分母字, key=len, reverse=True))
_成 = re.compile(f'(?P<b>\\d+)/(?P<c>\\d+)|(?P<p>\\d+(?:\\.\\d+)?)(?:%| percent\\b)|\\b(?:(?P<子>\\d+)[- ]|(?:an? ))?(?P<分>{_分字})\\b(?!-grade| an? | (?:day|time|grade|week|month|hour|test|person)\\b)', re.I)
_剩 = re.compile('\\b(?:remainder|rest|left|leaving|behind|remain(?:s|ed|ing)?|still|unread|unspent|leftover|unpainted|unused|unfinished|unsold|un[a-z]{3,}ed)\\b', re.I)
_不碰 = re.compile("\\b(?:more|fewer|less|than|twice|double|triple|times|ratio|discount|off|increase[sd]?|decrease[sd]?|profit|tax|each|every|per|adds?|added|joined later|average|chance|probability|same|equal|not|never|all but|except|others|rose|rise[sn]?|grows?|grew|gain(?:s|ed)?|put(?:s|ting)? on|drops? by|would|without|that many|that much|(?<!of )that number|(?<!of )that amount|as (?:many|much)|make up|tip|area|side)\\b|n't\\b", re.I)
_還沒 = '(?:that (?:is|are|was|were) |who (?:are|were) )?(?:still )?(?:left|remaining|unread|unused|unpainted|unsold|unfinished)\\b|(?:that )?(?:he|she|they) (?:has|have|had) not [a-z]+(?: yet)?'
_虛 = {'the', 'a', 'an', 'of', 'to', 'in', 'on', 'for', 'and', 'or', 'is', 'are', 'was', 'were', 'be', 'has', 'have', 'had', 'his', 'her', 'their', 'its', 'he', 'she', 'it', 'they', 'then', 'how', 'many', 'much', 'what', 'does', 'did', 'do', 'there', 'these', 'those', 'them', 'all', 'number', 'that', 'at', 'by', 'with', 'who', 'whole', 'total', 'percentage', 'percent'}

def _單(w: str) -> str:
    from 一群分幾種 import _單 as 單
    return 單(w)

def _字(s: str) -> set:
    return {_單(w) for w in re.findall('[a-z]+', s.lower()) if w not in _虛}

class _次:

    def __init__(self, 成: str, 誰: str, 字: set, 給: str=''):
        self.成, self.誰, self.字, self.給 = (成, 誰, 字, 給)

def _寫(m) -> str:
    if m['b']:
        return m[0]
    if m['p']:
        return m['p'] + '%'
    return f"{m['子'] or 1}/{數詞.分母字[m['分'].lower()]}"

def _切(句: str) -> list:
    位 = [m.start() for m in _成.finditer(句)]
    if len(位) < 2:
        return [句]
    出, 起 = ([], 0)
    for a, b in zip(位, 位[1:]):
        隔 = [m for m in re.finditer(',? (?:and|then|and then)\\b,? |, ', 句[a:b])]
        if not 隔:
            return []
        出.append(句[起:a + 隔[-1].start()])
        起 = a + 隔[-1].end()
    return [*出, 句[起:]]

def _誰做的(段: str) -> tuple:
    前 = re.split('[,;] ', 段[:_成.search(段).start()].strip())[-1]
    後 = re.search('\\b(?:then|after that|later|next|afterwards?)\\b', 段[:_成.search(段).start()], re.I) is not None
    詞 = re.findall("[A-Za-z']+", re.sub('\\b(?:then|after that|later|next|afterwards?|also|and)\\b', ' ', 前, flags=re.I))
    誰 = re.sub("'s$", '', 詞[0]) if len(詞) > 1 else ''
    return (誰, _單(詞[-1].lower()) if 詞 else '', 後)

def _接著的(前段: str, 段: str, 誰: str) -> bool:
    if not (m := re.match('(?:his|her|their) ([a-z]+)', 誰)) or (m[1] != 'money' and _單(m[1]) == m[1]):
        return False
    if re.search('(?i)\\b(?:[a-z]+days?|morning|afternoon|evening|night|weeks?|months?|yesterday|today|first|second)\\b', 前段 + ' ' + 段):
        return False
    先動, (_, 動, 後) = (_誰做的(前段)[1], _誰做的(段))
    return 先動 not in 做了還在() and (後 or (段[:1].isupper() and 動 != 先動 and bool(動)))

def _是誰的(段: str, m, 次們: list, 全字: set) -> str:
    後 = re.match('\\s*of (.+)$', 段[m.end():])
    前 = re.search('\\b(?:of|among|out of) ((?:the |these |those |them|all )?[a-z ]*?),? *$', 段[:m.start()], re.I)
    誰 = 後[1] if 後 else 前[1] if 前 else ''
    if not 誰:
        return '全' if not 次們 else ''
    if 後 and re.match('(?:the |those |these )?[a-z]+ (?:that |which )?(?:he|she|they|it) (?:had )?(?:received|got|gets|receives|was given|were given|bought|picked|took|found)\\b', 誰, re.I):
        return '前' if 次們 else '全'
    if 後 and re.match(f'(?:the |his |her |their )?(?:[a-z]+ )?(?:{_還沒})|what (?:is|was|remains?|remained)\\b', 誰, re.I):
        return '剩' if 次們 else ''
    if 後 and re.match('(?:the |that |this |its )?(?:reduced|discounted|new|lower|marked-down|sale) (?:price|cost)\\b', 誰):
        return '剩' if 次們 else ''
    if 後:
        詞, 取 = (誰.split(), [])
        for w in 詞[:5]:
            取.append(w)
            if w not in _虛 | {'these', 'those'} and (_單(w) != w or _單(w) in 全字):
                break
        接 = ' '.join(詞[len(取):])
        誰 = ' '.join(取)
        if 次們 and re.match('(?:who|that|on|in|with|from)\\b', 接) and _字(接) & 次們[-1].字 - 全字 and (not re.match('(?:on|in) (?:the )?(?:[a-z]+day|morning|afternoon|evening|first|second)\\b', 接)):
            return '前'
    if _剩.search(誰):
        return '剩' if 次們 else ''
    if re.search('\\b(?:whole|total|entire|all|full|original)\\b', 誰):
        return '全'
    if re.search('\\b(?:these|those|them)\\b', 誰):
        return '前' if 次們 else '全'
    if not 次們:
        return '全'
    if _字(誰) and _字(誰) <= 全字:
        return '全'
    return '前' if _字(誰) - 全字 & 次們[-1].字 else ''

def _幾(問一題, 題: str):
    果 = 問一題(題)
    return int(果['答']) if 果['判'] == '答' and re.fullmatch('\\d+', str(果['答'])) else None

def _拿(n, 成: str) -> str:
    return f'There are {n} marbles in a bag. {成} of the marbles are red. How many marbles are red?'

def _走掉(n, k) -> str:
    return f'Tom has {n} marbles. He gives away {k} marbles. How many marbles does he have left?'

def _讀(句們: list) -> tuple:
    段們 = []
    for s in 句們:
        if not (切 := _切(s.rstrip('.'))):
            return ()
        段們 += 切
    次們, 數們, 全字, 前段 = ([], [], set(), '')
    import 句子成分
    主人 = next((w for s in 句們 if re.search('\\d', _成.sub('', s)) for w in re.findall('\\b[A-Z][a-z]+\\b', s) if 句子成分.是人名(w)), '')
    for 段 in 段們:
        m = _成.search(段)
        餘 = 段 if not m else 段[:m.start()] + ' ' * (m.end() - m.start()) + 段[m.end():]
        for k in re.finditer('(?<![\\w.])(\\d+)(?!\\.\\d)(?:[- ]([a-z]+))?(?:[- ]([a-z]+))?', 餘):
            剩的 = _剩.search(餘) is not None and (not (m and re.search('\\bof\\b', 餘[:k.start()])))
            數們.append((int(k[1]), 剩的))
            if not 剩的:
                if m and k.end() < m.start() and (',' in 餘[k.end():m.start()]):
                    全字 |= _字(餘[k.end():m.start()].split(',')[0])
                全字 |= _字(' '.join((x for x in (k[2], k[3]) if x)))
                if (前 := re.search('\\b(?:an?|the) ([a-z]+(?: [a-z]+)?) (?:of|containing|with|that has|has) $', 餘[:k.start()], re.I)):
                    全字 |= _字(前[1])
        if not m:
            if not re.search('\\\\d', 段) and (not 數們) and (not 次們):
                全字 |= _字(段)
            continue
        if not 次們 and (物 := re.match('\\s*of (?:the |his |her |their |an? )?(?:whole |total |entire |original )?([a-z]+)', 段[m.end():])):
            全字 |= _字(物[1]) - {'what'}
        if not (誰 := _是誰的(段, m, 次們, 全字)):
            return ()
        主 = _誰做的(段)[0]
        if 誰 != '剩' and re.search('\\bof (?:his|her|their) ', 段[m.end():]) and (主 in ('His', 'Her', 'Their') or (主 and 主人 and (主 != 主人) and 主[:1].isupper() and (主 not in ('He', 'She', 'They', 'The')) and (not (次們 and 次們[-1].給 == 主)))):
            return ()
        if 誰 == '全' and 次們 and 次們[-1].給 and (主 == 次們[-1].給) and re.match('\\s*of (?:his|her) ', 段[m.end():]):
            誰 = '前'
        elif 誰 == '全' and 次們 and _接著的(前段, 段, re.sub('^\\s*of ', '', 段[m.end():])):
            誰 = '剩'
        前段 = 段
        if _剩.search(re.split(',|\\bof\\b', 段[m.end():])[-1]) and 誰 != '剩':
            return ()
        次們.append(_次(_寫(m), 誰, _字(段[:m.start()] + ' ' + 段[m.end():]), next(iter(re.findall('\\bto ([A-Z][a-z]+)\\b', 段[m.end():])), '')))
    全 = [n for n, 剩 in 數們 if not 剩]
    末 = [n for n, 剩 in 數們 if 剩]
    全 = list(dict.fromkeys(全))
    if not 次們 or len(全) + len(末) > 1:
        return ()
    return (次們, 全[0] if 全 else None, 末[0] if 末 else None, 全字)

def _問第幾(問: str, 次們: list, 全字: set):
    if (m := re.search('\\b(first|second|third)\\b(?: (?:day|time|night|week|hour|part))?', 問)):
        i = 數詞.第幾[m[1]] - 1
        return i if i < len(次們) else None
    字 = _字(問) - 全字
    分 = [len(字 & x.字 - 全字) for x in 次們]
    高 = max(分)
    return 分.index(高) if 高 and 分.count(高) == 1 else None

def _哪個時候(問: str, 次們: list):
    import 讀者寫行
    表 = 讀者寫行.字表()
    時 = {w for 組 in [表['先後的月份'], *表['先後的日子']] for w in 組}
    問時 = [w for w in re.findall('[a-z]+', 問.lower()) if w in 時]
    if (m := re.search('\\b(first|second|third) (?:day|night|week|hour|time)\\b', 問)):
        i = 數詞.第幾[m[1]] - 1
        return i if i < len(次們) - 1 else None
    中 = [i for i, x in enumerate(次們) if 問時 and all((_單(w) in x.字 for w in 問時))]
    return 中[0] if len(中) == 1 else None

def 有幾處幾成(句: str) -> int:
    return len(list(_成.finditer(句)))
_比的動詞 = 'is|are|was|were|weighs?|weighed|costs?|measures?|measured'

@lru_cache(maxsize=1)
def _屬性名() -> str:
    return '|'.join((w for w in json.loads((Path(__file__).resolve().parent / '概念' / '字表_比較.json').read_text(encoding='utf-8'))['屬性名'] if w.isascii()))

def 不是幾成(題: str) -> bool:
    if re.search(f'\\b\\d+ (?:and )?(?:(?:an? |1[ -])?(?:{_分字})\\b(?! of\\b)|\\d+/\\d+)(?! of\\b)', re.sub(f'\\b\\d+[ -](?:{_分字})\\b', '', 題), re.I) or re.search(f'(?:%|percent|\\d/\\d+|\\b(?:{_分字})) (?:full|empty|filled)\\b', 題, re.I):
        return True
    import 單位換算
    for m in _成.finditer(題):
        if not m['p'] and (單 := re.match('[ -]([a-z]+)', 題[m.end():])) and (單[1] not in ('are', 'in', 'a')) and 單位換算.單位(單[1]):
            return True
        if re.search('\\b(?:reduced|cut|lowered|drops?|dropped|shrinks?|shrank|falls?|fell|down|raised|rises?|rose|increased) (?:down |up )?to (?:only |just )?$', 題[:m.start()]):
            return True
        if re.search(f'\\b(?:{_比的動詞}) (?:only |just )?$', 題[:m.start()]) and re.match(f' (?:of )?the (?:{_屬性名()}) of\\b', 題[m.end():]):
            return True
        if m['p'] and float(m['p']) > 100 or (m['b'] and int(m['b']) > int(m['c'])):
            return True
        if m['分'] and (not m['子']) and (not re.match('(?i)an? |hal', m[0])) and (not re.match(' of\\b', 題[m.end():])) and (not re.search('\\b(?:an?|1|the other|another)[ -]$', 題[:m.start()])):
            return True
    return False

@lru_cache(maxsize=1)
def 做了還在() -> frozenset:
    行們 = 載入.檔('英文階梯/概念表_分/移轉_得失.jsonl').read_text(encoding='utf-8').splitlines()
    return frozenset((d['詞'] for x in 行們 if '不變' in x and '不變' in str((d := json.loads(x)).get('細類'))))
_閒 = {'many', 'much', 'how', 'what', 'will', 'would', 'did', 'does', 'do', 'now', 'left', 'get', 'receive', 'end', 'all', 'finally', 'each', 'still', 'more', 'other', 'money', 'dollar', 'cent', 'people', 'person', 'item', 'thing'}

def 塗了問剩(題: str) -> bool:
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2 or not re.search('^How many [a-z ]+ (?:are|is) left\\?$', 句們[-1]):
        return False
    做的 = [m[1] for x in 句們[:-1] if _成.search(x) and (m := re.search('\\b(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey) ([a-z]+) (?=\\d|half|a |an |one)', x))]
    return bool(做的) and {_單(w) for w in 做的} <= 做了還在() - {'read'}

def _做的動作(句: str) -> set:
    import 接基本行
    return {d['原形'].lower() for d in 語.取欄(接基本行.基本行(句), '動')}

def 弄掉那個樣子(句: str, 問底: list) -> bool:
    import 弄完的樣子
    return any((弄完的樣子.變不是(d['修'].lower(), 動) for d in 語.取欄(問底, '修') for 動 in _做的動作(句)))

def 都還在(句: str, 問底: list=()) -> bool:
    動們 = _做的動作(句)
    from 基本.查 import 用處的字
    站著 = 用處的字('待在那裡的動作') - {'remain'}
    return bool(動們) and 動們 <= 做了還在() - {'read'} | 站著 and (not 弄掉那個樣子(句, 問底))

def 中間弄一弄(題: str) -> str:
    import 弄完的樣子
    原 = lambda w: 詞形.動詞原形(w.lower()) or w.lower()
    字們 = re.findall('[A-Za-z]+', 題)

    def 換(m) -> str:
        動 = 原(m['弄'])
        if 動 not in 做了還在() or sum((原(w) == 動 for w in 字們)) != 1 or any((弄完的樣子.變不是(w.lower(), 動) for w in {*字們} if w.islower() and len(w) > 3 and (原(w) != 動))):
            return m[0]
        return ' and '
    return re.sub(', (?:and )?(?P<弄>[a-z]+) (?:them|it)(?:,? and(?: then)? |, then )(?=[a-z]+ (?:them|it|\\d+)\\b)', 換, 題)

def 弄好放過去(題: str) -> str:
    import 題文正規
    from 基本.查 import 動作類
    原 = lambda w: 詞形.動詞原形(w.lower()) or w.lower()
    規 = re.compile('(?P<主>\\b[A-Za-z]+) (?P<弄>[a-z]+) (?P<幾>\\d+(?: more| other)? [a-z]+(?: [a-z]+)?)(?:,? and(?: then)? |, then |\\. (?:He|She|They)(?: then)? )(?P<放>[a-z]+) (?:them|it)(?P<尾> (?:up )?(?:on|in|into|onto) (?:the|a|an|his|her|their) [a-z]+(?: [a-z]+)?\\.)')
    放回 = re.compile('(?P<前>\\b[A-Za-z]+ (?P<弄>[a-z]+) (?:\\d+ of them|one of them|them all|all of them))(?:,? and(?: then)? |, then )(?P<放>[a-z]+) (?:them|it) back(?: (?:on|in|into|onto) (?:the|his|her|their) [a-z]+)?\\.')
    題 = 放回.sub(lambda m: m['前'] + '.' if 原(m['弄']) in 做了還在() and 動作類(原(m['放'])) == '放' else m[0], 題)
    弄過 = []

    def 換(m) -> str:
        if 原(m['弄']) not in 做了還在() or 動作類(原(m['放'])) != '放':
            return m[0]
        地 = m['尾'].rstrip('.').split()[-1].lower()
        if len(re.findall(f'(?i)\\b{地}\\b', ' '.join(題文正規.切句(題)[:-1]))) < 2:
            return m[0]
        弄過.append(原(m['弄']))
        return f"{m['主']} {m['放']} {m['幾']}{m['尾']}"
    新 = 規.sub(換, 題)
    return 新 if 弄過 and (not {*弄過} & {原(w) for w in re.findall('[A-Za-z]+', 新)}) and (題文正規.切句(新)[-1] == 題文正規.切句(題)[-1]) else 題

def 整題沒少過(題: str) -> bool:
    import 接基本行
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    問底 = 接基本行.基本行(問)
    弄 = [句 for 句 in 身 if 都還在(句, 問底)]
    return bool(弄) and all((_做的動作(句) <= {'be', 'have'} for 句 in 身 if 句 not in 弄))

def 剩的說不準(身: list, 問: str) -> bool:
    import 句子成分
    人 = lambda x: [w for w in re.findall('\\b[A-Z][a-z]+\\b', x) if 句子成分.是人名(w)]
    字 = lambda x: {_單(w.lower()) for w in re.findall('[A-Za-z]+', re.sub("'s\\b", '', x))}
    全身 = ' '.join(身)
    餘句 = [x for x in 身 if re.search('\\b(?:the|all) (?:of the )?(?:rest|others|remaining)\\b', x) and (not _成.search(x))]
    if re.search("\\b(?:not|never|n't|some of|a few of|several of)\\b|n't\\b", 全身):
        return True
    if len({x for x in 人(問)}) > 1:
        return True
    if 字(問) - 字(全身) - _虛 - _閒:
        return True
    if re.search('\\bof the (?:work|job|task|chores)\\b', 全身):
        return True
    物們 = {_單(m[1]) for x in 身 for m in re.finditer("\\bof the (?:remaining |original |same |[a-z]+'s )?([a-z]+)", x) if _成.search(x[:m.start() + 1]) and m[1] not in ('rest', 'others')}
    if (m := re.match('How many (?:of the )?(?:[a-z]+ )?([a-z]+)(?= (?:did|do|does|will|is|are|has|have)\\b)', 問)) and 物們 and (_單(m[1]) not in 物們) and (_單(m[1]) not in _閒) and (not any((re.search(f'\\d {m[1]}\\b', x) and (not re.match('(?:Each|Every)\\b', x)) for x in 身))):
        return True
    做 = []
    for x in 身:
        for m in re.finditer('\\b([A-Z][a-z]+)(?: (?:will|then|also|is|was|has|had))? ([a-z]+)(?= )', x):
            if 句子成分.是人名(m[1]):
                做.append((x, m[1], _單(m[2]) if m[2] != 'has' else 'have'))
    分們 = [y for y in 做 if _成.search(y[0]) or y[0] in 餘句]
    全們 = [y for y in 做 if y not in 分們 and re.search('\\d', y[0])]
    if len({a for _, a, _ in 分們}) > 1 and len({v for *_, v in 分們}) > 1:
        return True
    if any((v == w for *_, v in 全們 for *_, w in 分們)):
        return True
    for x in 餘句:
        if re.search('\\band\\b|\\bshares?\\b', re.split('\\bthe (?:rest|others|remaining)\\b', x)[0]):
            return True
        if (m := re.search('\\bthe rest of (?:the |his |her )?([a-z]+)', x)) and _單(m[1]) not in 字(' '.join((y for y in 身 if re.search('\\d', y) and (not _成.search(y))))):
            return True
        if 人(問) and 人(x) and (人(問)[0] in 人(x)) and (v := [w for y, a, w in 做 if y == x]) and (q := re.search(f'\\b{人(問)[0]} ([a-z]+)', 問)) and (_單(q[1]) != v[0]) and (not {_單(q[1]), v[0]} <= {'get', 'receive', 'take', 'have', 'keep'} - ({'have'} if v[0] not in ('get', 'receive', 'take', 'keep') else set())):
            return True
    地 = [m[1] for x in 身 for m in re.finditer('\\bin the ([a-z]+)\\b', x)]
    if 餘句 and len(set(地)) > 1:
        return True
    if re.search('\\bof them\\b', 全身):
        i = next((i for i, x in enumerate(身) if re.search('\\bof them\\b', x)))
        if any((not re.search('\\d', x) and re.match('(?:The|There) ', x) for x in 身[1:i])):
            return True
    誰 = ['剩' if re.search('\\bof the (?:rest|remaining|others)\\b|\\bleft\\b', x[m.end():]) else '全' for x in 身 for m in _成.finditer(x)]
    if any((a == '剩' and b == '全' for a, b in zip(誰, 誰[1:]))):
        return True
    if any((re.match('(?:Then|Next|After that),? ', x) and _成.search(x) and (not re.search('\\b(?:rest|remaining|left|original|whole|total)\\b', x)) for x in 身)) and 餘句:
        return True
    return any((len(re.findall('\\bof the rest\\b', x)) > 1 for x in 身))

def 最後的人說不準(題: str) -> bool:
    import 題文正規
    import 句子成分
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    身 = 句們[:-1]
    有人 = lambda x: any((句子成分.是人名(w) for w in re.findall('\\b[A-Z][a-z]+\\b', x)))
    return any((_成.search(x) and 有人(x) for x in 身)) and any((re.search('\\bthe (?:rest|others)\\b', x) and (not re.search('\\d', x)) and 有人(x) for x in 身)) and 剩的說不準(身, 句們[-1])

def 都算(身: list, 問: str, 次們: list, 全字: set) -> bool:
    import 句子成分
    if len(次們) < 2 or re.search('%|\\bpercent', 問):
        return False
    句 = next((x for x in 身 if _成.search(x)), '')
    前 = _字(re.sub('^(?:On|In|During) [^,]+, ', '', 句[:_成.search(句).start()])) if 句 else set()
    人們 = {w for x in 身 for w in re.findall('\\b[A-Z][a-z]+\\b', x) if 句子成分.是人名(w)}
    動 = re.search('\\b(?:did|does|do|has|have|will) (?:[A-Z][a-z]+|he|she|they|it) ([a-z]+)', 問)
    if not 動 or len(人們) > 1 or _單(動[1]) not in {_單(w) for w in 前}:
        return False
    return not _字(問) - 前 - 全字 - {w.lower() for w in 人們} - _閒 and len([1 for x in 身 if _成.search(x)]) <= len(次們)
_具體 = {'東西', '食物', '家具', '動物', '穿戴', '車', '讀物'}

def 換了東西(題: str) -> bool:
    import 文法部件
    import 題文正規
    from 大類小類 import _是一種
    文 = ' '.join(題文正規.切句(題)[:-1]).lower()
    if (m := re.search('(?:%|\\d/\\d+|percent) of (?:its|the) (perimeter|area|volume|surface|circumference)\\b', 文)) and m[1] not in 文[:m.start()]:
        return True
    文 = _成.sub('1/2', 文)
    具 = lambda w: bool(_具體 & set(文法部件.型別(_單(w))))
    同 = lambda a, b: _單(a) == _單(b) or _是一種(_單(a), _單(b)) or _是一種(_單(b), _單(a))
    都有 = [w for w in re.findall('[a-z]+', 文) if 具(w)]
    數過 = [w for m in re.finditer('(?:(?<![\\d./])\\d+|(?:%|\\d/\\d+|\\bpercent) of (?:the|his|her|their|its)) ((?:[a-z]+ )?[a-z]+)', 文) for w in m[1].split() if 具(w)]
    後來 = re.findall("(?<![\\d./])(?<!of )(?<!of the )(?<!'s )(?<!’s )\\d+ (?:[a-z]+ )?([a-z]+) (?:left|remaining|(?:are|is|were|was) (?!in\\b|on\\b|at\\b|from\\b|[a-z]+ing\\b|(?!red\\b)[a-z]+ed\\b|sold\\b|bought\\b|given\\b))", 文) + re.findall('\\bremaining (?:[a-z]+ )?([a-z]+) (?:are|is|were|was)\\b', 文)
    return any((具(w) and [_單(x) for x in 都有].count(_單(w)) == 1 and any((_單(x) != _單(w) for x in 數過)) and (not any((同(w, x) for x in 都有 if _單(x) != _單(w)))) for w in 後來))

def 只是說樣子(句: str) -> bool:
    import 詞形
    for m in _成.finditer(句):
        k = re.match("(?: of [a-z' ]+?)? (?:are|is|were|was) (?:all )?([a-z]+)\\b", 句[m.end():])
        if k and k[1] not in ('gone', 'lost', 'left', 'still', 'then', 'given', 'not') and (not k[1].endswith('ing')) and ((詞形.動詞原形(k[1]) or k[1]) == k[1]):
            return True
        if (k := re.match('(?: of (?:the |his |her |their |them|those )?[a-z]*)? ([a-z]+)\\b', 句[m.end():])) and (詞形.動詞原形(k[1]) or k[1]) in 說樣子的():
            return True
    return False

@lru_cache(maxsize=1)
def 說樣子的() -> frozenset:
    行們 = 載入.檔('英文階梯/概念表_分/移轉_得失.jsonl').read_text(encoding='utf-8').splitlines()
    return frozenset((d['詞'] for x in 行們 if '說樣子' in x and (d := json.loads(x)).get('細類') == '說樣子'))

def 從剩下的再分(題: str) -> bool:
    return any((re.match(' of (?:the |his |her |their )?[a-z]+(?: that| which)? (?:(?:are|is|were|was) )?(?:left|remaining|still left)\\b(?! (?:side|hand))', 題[m.end():]) for m in _成.finditer(題)))

def _同一件說兩次(身: list) -> bool:
    import 事實_取分
    帶數 = [x for x in 身 if re.search('\\d', x)]
    if len(帶數) != 2 or not (m := re.search(f'\\b(?P<動>[a-z]+) (?:{_成.pattern}) of\\b', 帶數[0])):
        return False
    原 = lambda w: 詞形.動詞原形(w) or w
    if (他那份 := re.match("(?:His|Her|Their|[A-Z][a-z]+'s) (?P<份>[a-z]+) (?:is|was) ", 帶數[1])) and 他那份['份'] in __import__('概念.比例', fromlist=['字']).字['一份']:
        return not _成.search(帶數[1])
    後 = re.search('\\b(?P<動>[a-z]+) \\$?\\d+(?:\\.\\d+)?(?! more\\b| another\\b)\\b(?![/%.\\d])', 帶數[1])
    return bool(後) and (not _成.search(帶數[1])) and (原(後['動']) == 原(m['動'])) and (原(m['動']) not in ('be', 'have')) and (not 事實_取分.寫明另一次(*帶數))
_不是種 = {'more', 'other', 'total', 'remaining', 'of', 'are', 'were', 'fewer', 'such', 'different'}

def 問別種樣子(題: str) -> bool:
    import 題文正規
    from 常識.集合 import 說樣子
    *身, 問 = 題文正規.切句(題) or ['']
    樣 = lambda 們: {w for x in 們 for w in re.findall('[a-z]+', x.lower()) if 說樣子(w)}
    種 = re.search('(?i)\\bhow many ([a-z]+) ([a-z]+?)s?\\b(?! in (?:all|total))', 問)
    if 種 and _成.search(題) and (not re.search(f'(?i)\\b{種[1]}\\b', (全身 := ' '.join(身))) or re.search(f'(?i)\\b\\d+ {種[1]} {種[2]}s?\\b', 全身)) and any((_成.search(x) and (那 := re.search(f'(?i)\\b(?:is|are|was|were) ([a-z]+) {種[2]}s?\\.$|^([a-z]+) {種[2]}s? [a-z ]*(?:{_成.pattern})', x)) and (種[1].lower() not in _不是種) for x in 身)):
        return True
    from 常識 import 結果
    對錯 = lambda x: {結果.原字(w) for w in re.findall('[a-z]+', x.lower())} & 結果.對錯字()
    if 對錯(問) and (說 := [對錯(x) for x in 身 if _成.search(x) and 對錯(x)]) and (not any((對錯(問) & x for x in 說))):
        return True
    問樣 = 樣([re.sub('(?i)\\bhow [a-z]+', '', 問)]) - _不是種
    說的 = {w.lower() for x in 身 if _成.search(x) for m in [re.search('\\b(?:is|are|was|were) ([a-z]+)(?: [a-z]+)?\\.$|^([A-Z][a-z]+) [a-z]+ ', x), *re.finditer('\\b(?:is|are|was|were) ([a-z]+)(?=,| and \\d)', x)] if m for w in m.groups() if w and 說樣子(w.lower())}
    return bool(問樣 and 說的) and (not 問樣 & 說的) and (not any((re.search('\\b(?:rest|others?|remain\\w*)\\b', x) for x in 身)))

def 先換(題: str, 問一題) -> str:
    import 題文正規
    from 比例的說法 import _寫成數字
    from 和差的認字 import 問成平句
    import 句子成分
    題 = re.sub("(?<=[a-z])['’]ll\\b", ' will', 題)
    題 = re.sub('\\b(\\d+/\\d+)(?:ths?|rds?|nds?)\\b', '\\1', 題)
    題 = re.sub('(?i)\\bof (?:those|the ones) (?:remaining|left)\\b', 'of the rest', 題)
    題 = re.sub('(?i) (?:during|over|for|in) the (?:entire|whole) (?:day|week|weekend|month|trip)\\?$', ' in all?', 題)
    if not _成.search((數題 := _寫成數字(題))) or 不是幾成(數題):
        return ''
    題 = re.sub('\\$(\\d[\\d,]*)', '\\1 dollars', re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題))
    句們 = [re.sub('\\b(day|week|hour|part) ([1-3])\\b', lambda m: f'the {數詞.第幾字[int(m[2])]} {m[1]}', _寫成數字(x.strip())) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 5:
        return ''
    問 = 問成平句(句們[-1])
    身 = 句們[:-1]
    if 問別種樣子(題):
        return ''
    if len(身) == 1 and re.match(f'^{_成.pattern} of (?:the|an?|his|her|their) [a-z ]+? (?!of\\b)[a-z]+s? \\d+(?:\\.\\d+)? ?[a-z]+\\.$', 身[0], re.I) and (not re.search('\\b(?:left|remain\\w*|rest)\\b', 問)) and re.search('\\b(?:entire|whole|full|total|all)\\b', 問):
        return ''
    if any(((m := re.match('^(?:This|That|It|They|These|Those|(?:The |These |Those )?(?:remaining )?\\d+|[^,]+ \\d+ [a-z ]+, which)(?: [a-z]+){0,3}? (?:is|are|was|were|makes? up|made up|represents?|equals?) (?:only |exactly |about )?', x)) and _成.match(x, m.end()) and re.match(' of (?!them\\b|these\\b|those\\b)', x[_成.match(x, m.end()).end():]) for i, x in enumerate(身) if i or x[:1].isdigit() or re.match('(?:The )?(?:remaining )?\\d|[^,]+ \\d+ [a-z ]+, which ', x))):
        return ''
    if len(身) == 1 and re.match(f'^{_成.pattern} of (?:the|an?|his|her|their) [a-z ]+? (?:is|are|was|were) \\d+(?:\\.\\d+)? [a-z]+\\.$', 身[0], re.I) and re.search('\\b(?:left|remain\\w*)\\b', 問):
        return ''
    if (m := re.match('^(?:If|When|With) (.+?), (how .+\\?)$', 問)):
        身, 問 = ([*身, m[1][:1].upper() + m[1][1:] + '.'], m[2][:1].upper() + m[2][1:])
    身 = [re.sub('\\b1 in (\\d+) (is|are)\\b', '1/\\1 \\2', re.sub('\\b1 (?=(?:is|are)\\b)', '', x)) for x in 身]
    身, 問 = ([re.sub('\\bhas an area of\\b', 'is', x) for x in 身], re.sub('\\b(?:total )?area of the\\b', 'total', 問))
    尾 = [x for x in 身 if re.search('\\b(?:rest|others?|remaining)\\b', x) and (not re.search('\\d', x))]
    拿光 = ''
    if 尾:
        m = re.match('^(?:Then |Finally |Finally, |Then, )?([A-Z][a-z]+|(?:The|His|Her|Their) [a-z]+) [a-z]+ (?:all )?(?:of )?the (?:rest|others|remaining [a-z]+)(?: [a-z ]+)?\\.$', 尾[0])
        if len(尾) != 1 or 身[-1] != 尾[0] or (not m):
            return ''
        拿光, 身 = (m[1], 身[:-1])
    身 = [re.sub(_還沒, 'still unread', x) if re.search(' of ', x) else x for x in 身]
    身 = [y for x in 身 for y in re.sub('^After ([^,]+), ', '\\1§', x).split('§')]
    身 = [re.sub('\\b(?:another|a further) (?=\\d)', '', x).replace('that same ', 'the ') for x in 身]
    身 = [y for x in 身 for y in re.split('(?<=[a-z]), (?=leaving )', x)]
    問 = re.sub('\\b(the|those|these) 2 (?=[a-z])', '\\1 ', 問)
    if not re.match('(?:How|What)\\b', 問) or any((x.endswith('?') for x in 身)) or _不碰.search(' '.join([*身, re.sub('\\btotal\\b', '', 問)])) or _成.search(問) or re.search('\\d', 問) or (not (讀 := _讀(身))):
        return ''
    次們, 全, 末, 全字 = 讀
    if (m := re.match('How many ([a-z]+)\\b', 問)) and re.search(f'\\d [a-z ]*?\\b(?:in|on) (?:an?|the|his|her|their) {_單(m[1])}\\b', ' '.join(身)) and (not re.search(f'\\d (?:[a-z]+ )?{m[1]}\\b', ' '.join(身))):
        return ''
    if any((not _成.search(x) and (not re.search('\\d', x)) and re.search('\\b(?:all|none|every one|most|some|several|a few) (?:of )?(?:the|his|her|its|their|them)\\b', x) for x in 身)):
        return ''
    if any((re.search('\\bwants? \\d', x) for x in 身)):
        return ''
    if (m := re.match('How many (?:of (?:the|his|her|their|those) )?([a-z]+)(?= (?:will|would|does|do|did|has|have|is|are|were|was)\\b)', 問)) and (物 := _單(m[1])) not in 全字 and (物 not in _虛):
        from 常識 import 集合
        if 全字 and all((集合.屬於(w, 物)['值'] == 0 for w in 全字)):
            return ''
    先 = next((i for i, x in enumerate(身) if _成.search(x)), 0)
    if 全 is not None and any((i > 先 and (m := re.search(f'(?<![\\d./]){全} ([a-z]+) [a-z]+s\\b', x)) and re.search(f'\\b(?:is|are|was|were) {m[1]}\\b', 身[先]) for i, x in enumerate(身))):
        return ''
    import 換成問的單位
    量單 = [w for w in re.findall('(?<=\\d )[a-z]+', ' '.join(身)) if 換成問的單位.倍(w, w)]
    if any((換成問的單位.倍(w, u) not in (None, 1) for w in re.findall('[a-z]+', 問) for u in 量單)):
        return ''
    問剩 = _剩.search(re.sub('\\bhas (?:he|she|it|they) left\\b', 'left', re.sub('\\bleft (?=(?:the|his|her|their) )', 'went out of ', 問))) is not None
    問原 = re.search('\\b(?:entire|whole|full|start(?:ing|ed)?|produce|hold|have at first|at first|originally|original|at the start|to start with|before|in the (?:whole )?[a-z]+|total)\\b', 問) is not None
    if _同一件說兩次(身) and (問剩 or not 問原):
        return ''
    問剩 = 問剩 or (re.search('\\bkeep\\b', 問) is not None and (not re.search('\\bke(?:ep|eps|pt)\\b', ' '.join(身))))
    if 問剩 and (not 拿光) and any((只是說樣子(x) for x in 身)):
        return ''
    if 塗了問剩(題) or 換了東西(題):
        return ''
    if 拿光 and 剩的說不準([x.strip() for x in 題文正規.切句(題) if x.strip()][:-1], 句們[-1]):
        return ''
    if 拿光:
        if 全 is None or not re.search(f'\\b{拿光}\\b', 問, re.I) or 問剩 or any((x.誰 == '前' for x in 次們)) or (not re.match('How (?:many|much)\\b', 問)):
            return ''
        問, 問剩 = (問 + ' left', True)
    收 = [i for i, x in enumerate(次們) if x.給 and re.match(f'^How (?:many|much)\\b.*\\b{x.給} (?:get|receive)\\b', 問) or (re.match(f'^How (?:many|much)\\b.*\\b{x.給} (?:get|receive|have)(?: now)?\\?$', 問) and (not any((re.match(f'{x.給} ', y) for y in 身))))]
    if len(收) != 1 and (拿的 := re.search('\\b(?:did|does|will) ([A-Z][a-z]+) (?:get|receive)\\b', 問)) and 句子成分.是人名(拿的[1]) and any((x.給 for x in 次們)):
        return ''
    if len(收) != 1 and (問誰 := next((x for x in re.findall('\\b[A-Z][a-z]+\\b', 問[4:]) if 句子成分.是人名(x)), '')) and any((re.search(f'\\b[A-Z][a-z]+ [^.]*\\bto {問誰}\\b', x) for x in 身)):
        return ''
    if re.search('\\b(?:outside|absent|incorrect\\w*|elsewhere)\\b', 問) and (not re.search('\\b(?:outside|absent|incorrect\\w*|elsewhere)\\b', ' '.join(身))):
        return ''
    if not 問剩 and re.search('\\bnow\\b|\\bha(?:ve|s) after\\b', 問):
        return ''
    if 全 is not None and re.search('\\b(?:before|at first|originally|original|at the start)\\b', 問):
        return ''
    if 全 is None and 末 is None:
        if len(次們) < 2 or not re.search('\\bpercent(?:age)?\\b', 問):
            return ''
        全 = 1
        for x in 次們:
            全 *= 100 if '%' in x.成 else int(x.成.split('/')[1])
        全字 |= {'whole'}
    省了 = len(次們) > 1 and re.search('\\b(?:saved?|total (?:savings|reduction|discount))\\b', 問) is not None and (re.search('\\b(?:reduced|cut|marked down|lowered)\\b', ' '.join(身)) is not None)
    if len(次們) > 1 and (not 省了) and re.search('\\b(?:reduced|marked down|lowered)\\b', ' '.join(身)):
        return ''
    if 全 is None:
        if 問剩 or not 問原 or _問第幾(re.sub('\\bat first\\b', '', 問), 次們, 全字 | _字(問)) is not None:
            return ''
        if len(次們) == 2 and all((x.誰 == '全' for x in 次們)):
            return f'Tom spent {次們[0].成} of his money on a book and {次們[1].成} of his money on a pen. He has {末} dollars left. How much money did he have at first?'
        if any((x.誰 != '剩' for x in 次們[1:])):
            return ''
        n = 末
        for x in reversed(次們):
            新 = f'Tom gave away {x.成} of his marbles. He has {n} marbles left. How many marbles did he have at first?'
            if x is 次們[0]:
                return 新
            n = _幾(問一題, 新)
            if n is None:
                return ''
    if 問剩 and any((x.誰 == '前' for x in 次們)) or 次們[0].誰 != '全':
        return ''

    def 知(題文):
        if (n := _幾(問一題, 題文)) is None:
            raise ValueError(題文)
        return n

    def 剩到(i):
        n = 全
        for j in range(i):
            n = 知(_剩下(n, j))
        return n

    def _剩下(n, j):
        x = 次們[j]
        if x.誰 == '剩' or j == 0:
            return f'Tom has {n} marbles. He gives away {x.成} of the marbles. How many marbles does he have left?'
        return _走掉(n, 知(_拿到(j)))

    def _拿到(i):
        x = 次們[i]
        return _拿(全 if x.誰 == '全' else 剩到(i) if x.誰 == '剩' else 知(_拿到(i - 1)), x.成)
    成問 = re.search('\\bpercent(?:age)?\\b', 問) is not None
    if not 成問 and (not re.match('How (?:many|much)\\b', 問)):
        return ''
    占 = 'There are {} marbles in a bag. {} of the marbles are red. What percentage of the marbles are red?'
    問全 = re.search('|'.join(['\\b(?:all|whole|total|entire)\\b', *map(re.escape, sorted(全字))]), 問) is not None
    try:
        if 省了:
            return _走掉(全, 剩到(len(次們))) if not 成問 else ''
        if 問剩:
            if (點 := _哪個時候(問, 次們)) is not None and (not 成問):
                return _剩下(剩到(點), 點)
            return 占.format(全, 剩到(len(次們))) if 成問 else _剩下(剩到(len(次們) - 1), len(次們) - 1)
        if re.search('\\b(?:in total|in all|altogether|so far|by the end|total|combined|together)\\b', 問) and (not 成問) and (len(次們) > 1):
            return '' if any((x.誰 == '前' for x in 次們)) or not _字(問) - 全字 & set().union(*(x.字 for x in 次們)) else _走掉(全, 剩到(len(次們)))
        if 都算(身, 問, 次們, 全字):
            return '' if any((x.誰 == '前' for x in 次們)) else _走掉(全, 剩到(len(次們)))
        if len(次們) == 1 and re.search('\\b(?:in total|in all|altogether|total)\\b', 問):
            return ''
        i = 收[0] if len(收) == 1 else _問第幾(問, 次們, 全字)
        if i is None and 次們[-1].誰 != '前' and (not (len(次們) == 1 and _字(問) & 次們[0].字 and re.search('\\b(?:finished|read|spent|used|eaten|sold|done)\\b', 問))):
            return ''
        if i is None and 次們[-1].誰 == '前':
            i = len(次們) - 1
            自 = 次們[i].字 - 全字 - set().union(*(x.字 for x in 次們[:i]))
            if 自 and (not _字(問) & 自) and (剩字 := (_字(問) - 全字)) and (len((上 := [k for k, x in enumerate(次們[:i]) if 剩字 <= x.字])) == 1):
                i = 上[0]
        if len(收) != 1 and 次們[-1].誰 == '前' and ('both' in 問 or _字(問) & 次們[-1].字 - 全字 - set().union(*(x.字 for x in 次們[:-1]))):
            i = len(次們) - 1
        i = i or 0
        if 成問:
            return 占.format(全, 知(_拿到(i))) if 問全 and i else ''
        return _拿到(i)
    except ValueError:
        return ''
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
