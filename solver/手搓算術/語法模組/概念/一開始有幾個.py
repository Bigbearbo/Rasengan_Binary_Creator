# -*- coding: utf-8 -*-
import functools
import json
import re
from pathlib import Path
import 移轉字
import 詞形
from 基本.查 import 字式, 用處的字
from . import 一進一出 as 進出
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_或 = 進出._或
_問開始 = re.compile(f"(?i),? ?\\b(?:right |just )?{_或(_表['問一開始'])}(?! (?:of|on) (?-i:[A-Z]))(?: (?:of|in) (?:the|that|his|her|their) [a-z]+| that [a-z]+)?\\b,?|,? ?\\bwhen (?:the|his|her) (?:[a-z]+ )?[a-z]+ (?:started|opened|began)\\b,?")
_問之前 = re.compile('(?i),? \\b(?:right |just )?(?:before|prior to) (?P<什麼>[^?,]+)(?=\\?|,)')
_不知 = f"(?:{_或(_表['不知道幾個'])})"
_接著 = re.compile(f"(?i){_或(_表['後來接著的'])}\\b")
_更早 = re.compile(f"(?i)\\b{_或(_表['更早的'])}\\b")
_末 = re.compile(f"(?i)\\b{_或(_表['說到最後'])}\\b")

def _問(問: str):
    之前 = ''
    新 = _問開始.sub(' ', 問)
    if 新 == 問:
        if not (m := _問之前.search(問)):
            return None
        之前, 新 = (m['什麼'], 問[:m.start()] + 問[m.end():])
    if re.search('(?i)\\b(?:after|now|left|more|fewer|total|altogether|each|before)\\b', 新):
        return None
    新 = re.sub('[Hh]ow much money', 'How many dollars', 新)
    if (m := re.match('\\s*What (?:was|is) the (?P<物>[a-z]+)(?: (?:of|in|at) (?:the|a|an) (?:[a-z]+ )*?[a-z]+)?\\s*\\?$', re.sub('\\s+', ' ', 新))):
        return (m['物'], '', '', 之前)
    m = re.match('\\s*[Hh]ow many (?P<物>[a-z-]+(?: [a-z-]+){0,3}?)(?: of [a-z]+(?: [a-z]+)?)? (?P<動>were waiting|were|was|did|had|sat|stood|hung|swam|lived)\\b(?P<後>.*?)\\s*\\?$', 新.strip())
    if not m:
        return None
    物, 後 = (m['物'], m['後'].strip())
    if m['動'] == 'did':
        誰 = re.match('(?P<誰>(?:the |his |her )?[A-Za-z]+(?: [A-Z][a-z]+| [a-z]+)??) (?P<做>have|own|hold|contain|carry|make|pick|collect|keep|bake|start with|begin with|possess)\\b(?P<尾>.*)$', 後)
        if not 誰:
            return None
        名 = 誰['誰'].split()[-1]
        if re.search('\\b(?:to|for)\\b', 誰['尾']):
            return None
        if 進出._是人(名.lower()) or 名[0].isupper() or 名.lower() in _表['代名詞']:
            return (物, '', 誰['誰'], 之前)
        return (物, 名, '', 之前)
    處們 = re.findall(f"\\b(?:in|on|at|inside|aboard|around|outside)(?: {進出._冠})?((?: [A-Za-z']+)*?) ([A-Za-z]+)(?= (?:in|on|at|inside)\\b|$)", 後)
    if not 處們:
        return (物, '', '', 之前) if not re.sub('\\b(?:there|in all)\\b', '', 後).strip() else None
    return (物, 處們[0][1], '', 之前)

def _同物(字: str, 物: str) -> bool:
    return 進出._同樣(字, 物)

def _拆(全段: str) -> list:
    截 = [x for x in re.split(',? (?:and|but|so|while)(?: then| later| now)? |; |, ', 全段.rstrip('.')) if x]
    出 = []
    for x in 截:
        if re.search('\\d', x) or not 出:
            出.append(x)
        elif re.match('(?i)(?:at|in|on|during|by|before|after|later|then|that) ?', x) and (not re.search(_末, x)):
            continue
        else:
            出[-1] += ' and ' + x
    if len(出) > 1 and (not re.search('\\d', 出[0])) and (not re.search(f'(?i)\\b{_不知} ', 出[0])) and re.match('(?i)(?:at|in|on|during|before|by|then|later|soon|next) ', 出[0]):
        出 = 出[1:]
    return 出

def _人的(段: str, 物: str, 誰: str, 上: str):
    頭 = 物.split()[-1]
    段 = re.sub('(?i)^(?:(?:then|later|next|earlier|soon|also),? |(?:after|when|once) )+', '', 段.strip())
    數 = re.findall('\\d+(?:\\.\\d+)?', 段)
    if len(數) != 1:
        return None
    n = 數[0]
    名 = {誰.split()[-1].lower(), 'he', 'she', 'they', 'it'}
    東 = '(?: (?:more|new|fresh|extra|other|additional|of (?:them|his|her|the)|[a-z]+ed|[a-z]+))*?'
    if (m := re.match(f'^(?:(?P<誰>(?:[Hh]is |[Hh]er |[Tt]he |[Aa] )?[A-Za-z]+(?: [a-z]+)??) )??(?P<動>[a-z]+)(?P<小>(?: (?:up|out|away|off|back|down|in))?)(?: (?P<給>him|her|them|[A-Z][a-z]+))?(?: another)? {n}(?P<東>{東})(?: (?P<物>{re.escape(頭)}|{re.escape(進出._單(頭))}|ones))?(?P<尾>(?: (?:to|for|from|on|in|at|with|near|by|away|out|back|into|during|before|after|over|along|around|around|off|up|as)\\b.*)?)$', 段)):
        做 = (m['誰'] or 上 or '').split()[-1:]
        if m['東'].strip() and (not m['物']) and (not set(m['東'].split()) <= {'more', 'new', 'fresh', 'extra', 'other', 'additional', 'of', 'them'}):
            return None
        原 = 詞形.動詞原形(m['動'])
        if not 原 or (詞形.查動詞(m['動']) is None and (not m['動'].endswith('ing'))):
            return None
        for 片 in (f"{原}{m['小']}", 原):
            if (得失 := 移轉字.動詞表().get(片, ('', ''))[1]) in ('得', '失'):
                break
            if 得失 == '看介詞':
                得失 = '失' if re.match(' to\\b', m['尾']) or m['小'].strip() in ('out', 'away') else '得' if re.match(' from\\b', m['尾']) or 原 == 'pick' else ''
                break
        else:
            return None
        if not 得失:
            return None
        自己 = not 做 or 做[0].lower() in 名
        if not 自己:
            return ('多', n, '') if 得失 == '失' and m['給'] and (m['給'].lower() in ('him', 'her', 'them') or m['給'].lower() in 名) else None
        if m['給'] and 得失 == '得':
            return None
        return ('多' if 得失 == '得' else '少', n, 做[0] if 做 else '')
    if (m := re.match(f'^(?P<誰>[A-Za-z]+) (?:was|were) (?:given|handed|sent) {n}{東}(?: (?:{re.escape(頭)}|{re.escape(進出._單(頭))}))?(?: .*)?$', 段)):
        return ('多', n, m['誰']) if m['誰'].lower() in 名 else None
    if (m := re.match(f'^{n}{東}(?: (?:{re.escape(頭)}|{re.escape(進出._單(頭))}))? (?P<被>were|was) (?P<動>[a-z]+)(?P<尾>.*)$', 段)):
        原 = 詞形.動詞原形(m['動']) or ''
        if re.search('\\bto (?:him|her|them)\\b', m['尾']):
            return ('多', n, '') if 移轉字.動詞表().get(原, ('', ''))[1] == '失' else None
        if 原 in 移轉字.地方字('放進來'):
            return ('多', n, '')
        return ('少', n, '') if 原 in 移轉字.地方字('拿出去') or 移轉字.動詞表().get(原, ('', ''))[1] == '失' else None
    if (m := re.match(f'^{n}{東} (?:{re.escape(頭)}|{re.escape(進出._單(頭))}) (?P<動>[a-z]+)(?P<尾>.*)$', 段)):
        return ('少', n, '') if 移轉字.動詞表().get(詞形.動詞原形(m['動']) or '', ('', ''))[1] == '失' else None
    return None

def _地方的(段: str, 物: str, 處: str, 前誰: str, 有件: bool):
    段 = re.sub('(?i)^(?:(?:after|when|once|earlier|soon),? )', '', re.sub(' and (?:placed|put|set|stored) (?:inside|there|away)$', '', 段))
    去 = re.search(f'\\b(?:on|onto|in|into|inside) (?:{進出._冠} )?(?:[a-z]+ )?([a-z]+)$', 進出._去時候(段))
    if 去 and _是一部分(去[1], 處):
        段 = 段[:去.start()] + f'into the {處}'
    if (從 := re.search(f'\\b(?:from|out of|off) (?:{進出._冠} )?(?:[a-z]+ )?([a-z]+)$', 進出._去時候(段))) and 進出._單(從[1]) != 進出._單(處) and (從[1] not in 進出._別名.get(處, ())):
        return None
    件 = 進出._一件(段, 物, 處, 前誰, 有件)
    if 件 and 件[0] == '出' and 去 and (進出._單(去[1]) != 進出._單(處)) and (not 進出._是地方名(去[1])):
        return None
    if 件 and 件[0] in ('進', '出'):
        return ('多' if 件[0] == '進' else '少', 件[1], 件[2])
    if 件:
        return None
    頭 = 物.split()[-1]
    if (m := re.match(f'^(?P<n>\\d+)(?: [a-z]+)*? (?:{re.escape(頭)}|{re.escape(進出._單(頭))}|ones) (?:were|was) (?P<動>[a-z]+)(?P<尾>(?: [a-z]+)*)$', 段)):
        尾 = m['尾'].split()
        if m['動'] == 'put':
            return None
        if 尾[:1] and 尾[0] in 進出._表['往外'] or m['動'] == 'picked':
            return ('少', m['n'], '')
        if m['動'] in 進出._表['放著'] and 尾[:1] in ([], ['there']):
            return ('多', m['n'], '')
    return None

@functools.lru_cache(None)
def _是一部分(小: str, 大: str) -> bool:
    import 載入
    from 詞網帳 import wn
    小, 大 = (進出._單(小), 進出._單(大))
    return 大 in json.loads(載入.檔('知識庫/吸附_所屬部件.json').read_text(encoding='utf-8'))['部件'].get(小, []) or any((h in wn.synsets(大, 'n') for x in wn.synsets(小, 'n') for h in x.part_holonyms()))

def _主角(身: list) -> str:
    import 句子成分
    for x in 身:
        for w in re.findall('\\b[A-Z][a-z]+\\b', x):
            if 句子成分.是人名(w):
                return w
    return ''

def _最後(段: str, 物: str, 處: str, 誰: str) -> str:
    數 = re.findall('\\$?(\\d+(?:\\.\\d+)?)', 段)
    if len(數) != 1:
        return ''
    前, 後 = re.split('\\$?\\d+(?:\\.\\d+)?', 段, maxsplit=1)
    有 = re.search('(?i)\\bthere (?:are|were|is|was)$|\\b(?:has|had|have)$', 前.strip()) is not None
    現在 = re.match('\\d+ (?:[a-z]+ ){1,4}?(?:are|is) ', 段)
    if not _末.search(段) and (not 有) and (not 現在):
        return ''
    字 = 後.split()
    頭 = 物.split()[-1]
    同 = {頭, 進出._單(頭), 'ones'}
    數的 = next((w.strip(',') for w in 字 if w.strip(',').lower() in 同), '')
    if 字 and (not 數的) and (字[0] not in ('left', 'now', 'in', 'on', 'at', 'remain', 'remained', 'still', 'of', ',')) and (not (_同物(字[0], 物) or (len(字) > 1 and _同物(字[1], 物)))):
        return ''
    if (有的 := re.search('\\b([A-Za-z]+)(?: now| still| only| then)? (?:has|had|have|owns?|ended up with)$', 前.strip())) and 誰 and (有的[1].lower() not in {*_表['代名詞'], 誰.split()[-1].lower()}):
        return '別人'
    return 數[0]

def _開頭(段: str, 物: str, 處: str, 誰: str) -> bool:
    if re.search('\\d', 段):
        return False
    頭 = 進出._單(物.split()[-1])
    字們 = [進出._單(w) for w in re.findall('[A-Za-z]+', 段)]
    return 頭 in 字們 or (進出._是人(物.split()[-1]) and 'people' in 字們)

def 照題(題: str) -> str:
    import 題文正規
    from 比例的說法 import 幾成的寫法
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not (問的 := _問(問)):
        return 題
    物, 處, 誰, 之前 = 問的
    錢 = 物.split()[-1] in ('dollars', 'money')
    身 = [re.sub('\\$(\\d[\\d,]*(?:\\.\\d+)?)', lambda m: m[1].replace(',', '') + (' dollars' if 錢 else ' bucks'), x) for x in 身]
    if (裝 := re.search(f'\\b{re.escape(物.split()[-1])} of ([a-z]+(?: [a-z]+)??) (?:were|was|did)\\b', 問)):
        身 = [re.sub(f'\\b{re.escape(物.split()[-1])} of (?:[a-z]+ ){{0,2}}?{re.escape(裝[1])}\\b', 物.split()[-1], x) for x in 身]
    代 = {}
    身 = [re.sub('\\d+\\.\\d+', lambda m: 代.setdefault(m[0], str(90001 + len(代))), x) for x in 身]
    還 = {v: k for k, v in 代.items()}
    身 = [re.sub('(?i)^(?:about )?\\d+ (?:' + 字式('一段時間') + ')s? (?:ago|later|earlier),? ', '', 進出._數字(x)) for x in 身]
    身 = [re.sub("\\b(?:(?:does|do|did)(?:n't| not) have any|(has|have|had) (?:none|nothing))(?: left| remaining)?\\.$", lambda m: f"{m[1] or 'has'} 0 {物}.", x) for x in 身]
    if 處 and len({m for x in 身 for m in re.findall(f'\\b([A-Z][a-z]+) {處}\\b', x) if m not in ('The', 'A', 'An')}) > 1:
        return 題
    if re.search(f"(?i)\\b{_或(_表['說不清'])}\\b|[%/]", ' '.join(身)) or re.search(f'(?i)\\b{幾成的寫法()} of\\b', ' '.join(身)):
        return 題
    if 誰:
        主角 = _主角(身)
        if 誰.lower() in _表['代名詞']:
            誰 = 主角 or 誰
        elif 主角 and 主角.lower() != 誰.split()[-1].lower() and 主角[0].isupper():
            return 題
    段們 = [(i, y) for i, x in enumerate(身) for y in _拆(x)]
    起, 件, 末, 末後, 前誰, 有起, 件段 = ('', [], '', False, '', False, [])
    for k, (i, 段) in enumerate(段們):
        if not re.search('\\d', 段):
            if _開頭(段, 物, 處, 誰) and (not 件) and (not 末):
                有起 = True
                continue
            if re.search(f'(?i)\\b{_不知}\\b', 段) or _開頭(段, 物, 處, 誰):
                return 題
            continue
        if 件 and (not 末) and (re.search('(?i)\\bbefore (?:this|that)\\b', 身[i]) or (len(件) == 1 and re.search('\\bbefore [a-z]+ing\\b', 身[i]))) and (n := _說了開始(身[i], 段, 物, 處, 誰, 之前)):
            起, 件段, 起句 = (n, [], 身[i])
            break
        if not 件 and (not 有起) and (not 末) and (not _說的是後來(身, i, 段)) and (n := _說了開始(身[i], 段, 物, 處, 誰, 之前)):
            起, 起句 = (n, 身[i])
            件段 = [y for _, y in 段們[k + 1:] if re.search('\\d', y)]
            break
        if (n := (_最後(段, 物, 處, 誰) or (件 and (not 末) and (k == len(段們) - 1) and _說了開始(身[i], 段, 物, 處, 誰, '')))):
            if 末 or n == '別人':
                return 題
            末, 末後 = (n, bool(件) and (not re.search(f"(?i)\\b{_或(sorted(用處的字('現在')))}\\b", 身[i])))
            if 件 and re.search('(?i)\\bearlier|ago\\b', 身[i]):
                return 題
            continue
        if 末 and 件 and (not _更早.search(身[i])) and (末後 or _接著.match(身[i])):
            break
        向 = _人的(段, 物, 誰, 前誰) if 誰 else _地方的(段, 物, 處, 前誰, bool(件)) or (_人的(段, 物, _主角(身) or 'he', 前誰) if 錢 else None)
        if not 向:
            return 題
        件.append(向[:2])
        件段.append(段)
        前誰 = 向[2]
    if 之前 and (not _是第一件(之前, 件段, 物, 身)):
        return 題
    if 起 and 之前 and (之前.strip() not in ('that', 'this')) and (not re.search(f'(?i)\\bbefore {re.escape(之前.strip())}\\b', 起句)):
        return 題
    if 起:
        return f'There were {起} birds in the tree. How many birds were in the tree?' if 起 not in 還 else f'Tom has {還[起]} dollars. How many dollars does Tom have?'
    if not 件 or not 末:
        return 題
    起, 末, 件 = (還.get(起, 起), 還.get(末, 末), [(向, 還.get(n, n)) for 向, n in 件])
    if all((x.isdigit() for x in (末, *(n for _, n in 件)))):
        中 = [f'{n} more birds came in.' if 向 == '多' else f'{n} birds left.' for 向, n in 件]
        return ' '.join(['There were some birds in the tree.', *中, f'Now there are {末} birds in the tree. How many birds were in the tree at first?'])
    中 = [f'Tom got {n} more dollars.' if 向 == '多' else f'Tom lost {n} dollars.' for 向, n in 件]
    return ' '.join(['Tom had some dollars.', *中, f'Now Tom has {末} dollars. How many dollars did Tom have at first?'])

def _說的是後來(身: list, i: int, 段: str) -> bool:
    後 = ' '.join(身[i + 1:])
    if re.search(f"(?i)\\b(?:earlier|ago|previously|before (?:that|this)|{_或(['currently', 'now'])})\\b", ' '.join(身[i:])):
        return True
    if not re.search('\\b(?:has|have|there are|there is|are|is)\\b', 段, re.I):
        return False
    return any((詞形.動詞原形(w) not in (None, w) and w.endswith(('ed', 't', 've', 'ld', 'ew', 'ok', 'me')) for w in re.findall('\\b[a-z]+\\b', 後))) or re.search('(?i)\\b(?:yesterday|last)\\b', 後) is not None

def _說了開始(全段: str, 段: str, 物: str, 處: str, 誰: str, 之前: str) -> str:
    if len((數 := re.findall('(?<![\\w.$])\\d+(?![\\w.]*\\d)', 段))) != 1 or re.search('(?i)\\b(?:now|left|remain\\w*|more|another|earlier)\\b', 段):
        return ''
    後 = 段.split(數[0], 1)[1].split()
    if (m := re.match(f'^The {物}(?: (?:of|in|at) (?:the|a|an) (?:[a-z]+ )*?[a-z]+)? was \\d+$', 段)):
        return 數[0]
    if re.search(f'(?i)\\b{_不知} ', 全段):
        return ''
    到 = next((i for i, w in enumerate(後) if w in ('and', 'in', 'on', 'at', 'of', 'with', 'to', 'for')), len(後))
    if len(re.findall('\\d+', 全段)) != 1 or not any((_同物(w.strip(','), 物) for w in 後[:min(到, 4)])):
        return ''
    修, 問修 = ({*後[:next((i for i, w in enumerate(後) if _同物(w.strip(','), 物)), 0)]}, {*物.split()[:-1]})
    if 問修 - 修 and 修 - 問修:
        return ''
    有 = re.search(f'(?i)\\b(?:there (?:were|was|are)|had|has|have|held|contained|carried|owned|started with|began with) {數[0]}\\b', 段)
    在 = re.match(f"(?i)(?:.*, )?{數[0]} (?:[a-z]+ ){{1,3}}?{_或(進出._表['本來在'])}\\b", 段)
    在 = 在 and re.search(f'\\b(?:in|on|at|inside|outside|along|around|under|[a-z]+ing)\\b', 段[在.end():]) is not None and (not re.match(' [a-z]+(?:ed|en|wn)\\b', 段[在.end():] if 在[0].lower().endswith('were') else ''))
    寫明 = re.search(f"(?i)\\b{_或(_表['問一開始'])}\\b", 全段) or (之前 and re.search(f'(?i)\\bbefore {re.escape(之前.strip())}\\b', 全段))
    if 寫明 and (not (有 or 在)) and 誰 and ((_人的(段, 物, 誰, '') or ('',))[0] == '少'):
        return ''
    主 = {x.lower() for x in re.findall('[A-Za-z]+', 段)}
    if not (有 or 在 or 寫明):
        return ''
    if 誰 and 誰.lower() not in _表['代名詞'] and (誰.split()[-1].lower() not in 主) and (not 主 & {'he', 'she', 'they'}):
        return ''
    return 數[0] if not 處 or 處.lower() in 主 or 進出._單(處) in {進出._單(x) for x in 主} else ''

def _是第一件(之前: str, 件段: list, 物: str, 身: list) -> bool:
    if re.search('(?i)\\b(?:second|third|last|next|final|other|\\w+day)\\b', 之前):
        return False
    if (數 := re.findall('\\d+', 進出._數字(之前))):
        return bool(件段) and 數[0] in re.findall('\\d+', 件段[0])
    字 = {_根(w) for w in re.findall('[a-z]+', 之前.lower()) if len(w) > 2 and w not in ('the', 'his', 'her', 'any', 'that', 'were', 'was')} - {_根(w) for w in 物.split()}
    碰 = [i for i, x in enumerate(件段) if 字 & {_根(w) for w in re.findall('[a-z]+', x.lower())}]
    if not 碰:
        首 = next((i for i, x in enumerate(身) if 件段 and re.findall('\\d+', 件段[0])[:1] == re.findall('\\d+', x)[:1]), 0)
        在 = [i for i, x in enumerate(身) if 字 & {_根(w) for w in re.findall('[a-z]+', x.lower())}]
        return (not 在 or 在[0] <= 首) and (len(件段) == 1 or bool(在) or 之前.strip() in ('that', 'this'))
    return 碰[0] == 0

def _根(字: str) -> str:
    return re.sub('(?:y|ed|ing|s)$', '', 詞形.動詞原形(字) or 進出._單(字))
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))
