# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_連 = '(?:,? (?:and|while|but)|;)'
_時 = '(?:(?:last|this|that) [a-z]+|(?:on|in|during) (?:the )?[a-z]+(?: (?:one|two|three|[1-9]))?|yesterday|today)'
_兩天 = re.compile(f'^(?P<甲時>{_時}),? (?P<甲>[^,;]+?){_連} (?P<乙時>{_時}),? (?P<乙>[^,;]+)\\.$', re.I)

def _是時候(段: str) -> bool:
    import 到哪
    from 文法部件 import 型別
    return any(('時間' in 型別(w) or 到哪._是時間(w) for w in 段.lower().split() if w not in ('on', 'in', 'the', 'during', 'last', 'this', 'that'))) or 段.lower() in ('yesterday', 'today')

def 拆(段: str) -> list:
    from 讀者寫行 import 數們
    m = _兩天.match(段)
    if not m or not _是時候(m['甲時']) or (not _是時候(m['乙時'])) or (m['甲時'].lower() == m['乙時'].lower()):
        return [段]
    兩 = [(m['甲'], m['甲時']), (m['乙'], m['乙時'])]
    if any((len(數們(x)) != 1 for x, _ in 兩)):
        return [段]
    return [f'{x[:1].upper()}{x[1:]} {t[:1].lower()}{t[1:]}.' for x, t in 兩]
_星 = '(?:mon|tues|wednes|thurs|fri|satur|sun)day'
_月 = '(?:January|February|March|April|May|June|July|August|September|October|November|December)'
_段 = '(?:morning|afternoon|evening|night|spring|summer|autumn|fall|winter)'
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_長 = '(?:' + '|'.join(_表['算一次的']) + ')'
_哪天 = re.compile(f"(?:\\b(?:on|in|during|for|at) )?(?:\\b(?:the|his|her|its|their) )?(?:\\b(?P<星>(?i:{_星})(?i: {_段})?)|\\b(?P<月>{_月})|\\b(?P<前>(?i:last|this|that|first|second|1st|2nd|next|following|previous|early|late))(?: (?:(?<=first )|(?<=second )|(?<=early )|(?<=late ))(?!of |and |to )[a-z]+)?? (?P<長>(?i:{_長}|{_段}|{_星}))|\\b(?P<長二>(?i:{_長})) (?P<幾>(?i:one|two|1|2))\\b|\\b(?P<段>(?i:(?<=in the )(?:{_段})|(?<=during the )(?:{_段})|(?<=the )(?:morning|afternoon|evening)|(?<=in )(?:{_段})|(?<=at )night))|\\b(?P<飯>(?i:(?:before|after) (?:lunch|dinner|school|noon)|(?:at )?(?:dawn|dusk|noon)))|\\b(?P<昨>(?i:yesterday|today|tonight))(?: {_段})?)(?:'s\\b|\\b)")
_同號 = {'1': 'first', 'one': 'first', '1st': 'first', '2': 'second', 'two': 'second', '2nd': 'second'}
_身不碰 = re.compile('\\b(?:each|every|per|average|averaged|total|altogether|in all|combined|both|if|unless|would|will|left|remain\\w*|still|half of|gave back|return(?:s|ed)? (?:it|them|\\d+)|by (?:then|now|the end)|until|till|after|before|since|about|around|almost|nearly|over|under|at least|at most|than \\S*\\d|percent|goals? (?:is|was|of)|plan(?:s|ned|ning)?|wants?|needs?|another|additional|other|others|either|neither|not|never|an? (?:' + 字式('一段時間') + ")|then|again|the rest|some|several|out of|of (?:them|these|those|which|the))\\b|[%/#:]|n't\\b", re.I)
_問不碰 = re.compile("\\b(?:each|every|per|average|left|remain\\w*|need\\w*|must|still|if|would|will|percent|fraction|times|ratio|cost|after|before|by the|through|thru|up to|until|till|now|rest|begin\\w*|start\\w*|have to|per|not|never|else|other)\\b|[%\\d]|n't\\b", re.I)
_隔開 = re.compile(f",? (?:{'|'.join(_表['連著兩件事'])})(?: then)? |; |, ")
_全 = re.compile('\\b(?:the whole [a-z]+|altogether|in all|in total|total|combined|together|both|(?:two|2) (?!times)[a-z]+s)\\b', re.I)
_虛 = {'be', 'have', 'do'}

def _日子們(段: str) -> list:
    出 = []
    for m in _哪天.finditer(段):
        d = {k: (v or '').lower() for k, v in m.groupdict().items()}
        名 = d['星'] or d['月'] or d['段'] or d['飯'].removeprefix('at ') or d['昨'] or f"{_同號.get(d['前'] or d['幾'], d['前'] or d['幾'])} {d['長'] or d['長二']}"
        出.append((名, m.start(), m.end()))
    return 出

def _切段(全段: str) -> list:
    全段 = re.sub(f'\\b((?:first|second) {_長}) of (?:the |his |her |its |their |an? )?[a-z]+(?: [a-z]+){{0,3}}(?=[,.?]|$)', '\\1', 全段, flags=re.I)
    說 = _日子們(全段)
    for (_, _, 迄), (_, 起, _) in reversed([*zip(說, 說[1:])]):
        if 全段[迄:起] == ' and ':
            全段 = 全段[:迄] + ' & ' + 全段[起:].lstrip()
    截 = [x for x in _隔開.split(全段.rstrip('.')) if x]
    有數 = lambda x: re.search('\\d|\\b(?:twice|half as|double|triple)\\b', re.sub('\\b(?:two|2) [a-z]+s\\b', '', x), re.I)
    出, 等 = ([], '')
    for x in 截:
        if 有數(x):
            出.append((等 + ' ' + x).strip())
            等 = ''
        elif 出 and (not 等) and (not _日子們(出[-1])):
            出[-1] += ' ' + x
        else:
            等 = (等 + ' ' + x).strip()
    return [*出, 等] if 等 else 出

def _動們(字: str) -> set:
    import 詞形
    出, 字 = (set(), re.sub('\\S+-\\S+', ' ', 字))
    if (m := re.search('\\b(?:did|does|do)\\b(.*)', 字)):
        出 = {w for w in re.findall('\\b[a-z]+\\b', m[1]) if 詞形.動詞原形(w) == w and w not in ('in', 'on', 'the', 'a', 'all', 'total', 'more', 'for', 'at', 'by', 'to')}
    for w in re.findall('\\b[a-z]+\\b', 字):
        if w not in ('the', 'a', 'an', 'on', 'in', 'to') and (原 := 詞形.動詞原形(w)) and (原 != w or w in ('read', 'cut', 'put', 'set', 'hit', 'run', 'come')):
            出.add(原)
    return 出

def _東西(字: str) -> str:
    import 詞形
    for w in 字.split()[:4]:
        w = w.strip('.,?')
        if not w.replace('-', '').isalpha() or w.lower() in ('on', 'in', 'at', 'to', 'from', 'for', 'than', 'as', 'was', 'were', 'the', 'of', 'did', 'and', 'with', 'during'):
            return ''
        if w.lower() in _表['單複同形']:
            return w.lower()
        if (幹 := 詞形.幹(w.lower())) and 幹 != w.lower() and (not w.endswith('ed')):
            return 幹
    return ''

def _修(字: str) -> set:
    物 = _東西(字)
    前 = re.match(f'\\s*((?:[a-z-]+ )*?){物}', 字) if 物 else None
    return {*前[1].split()} - {'more', 'fewer', 'less', 'extra', 'of'} if 前 else set()

def _裝的(字: str) -> set:
    m = re.match('\\s*(?:[a-z-]+ ){1,3}?of (?!the |them|these|those|his |her )((?:[a-z-]+ ?){1,3})', 字)
    if m:
        詞 = m[1].split()
        止 = next((i for i, w in enumerate(詞) if w in ('in', 'on', 'at', 'for', 'to', 'from', 'during', 'did', 'does', 'was', 'were', 'is', 'are', 'than', 'and', 'there', 'last', 'this')), len(詞))
        return {*詞[:止]}
    return set()

def _誰做(段: str) -> set:
    import 詞形
    段 = re.sub("^\\s*(?:[Aa]t|[Ii]n|[Oo]n|[Ff]rom|[Oo]ver|[Aa]cross|[Dd]uring) (?:[A-Z][\\w']*(?: (?:& )?[A-Z][\\w']*)* ?|(?:the|his|her|their|its|an?) [a-z]+ )", '', re.sub('\\s+', ' ', re.sub(_哪天, ' ', 段)).strip())
    問 = 段.startswith(('How', 'What', 'By how'))
    if 問:
        m = re.match('.*?\\b(?:did|does|do) (.*)', 段)
        if not m or re.search('\\b(?:exceed|beat|surpass|top|outsell)\\b', 段):
            return set()
        段 = m[1]
    出 = []
    for w in re.findall("[A-Za-z0-9$']+", 段):
        原 = 詞形.動詞原形(w.lower())
        if w[0].isdigit() or w[0] == '$' or w.lower() in _表['代名詞']:
            return set()
        if w.islower() and w not in _表['冠詞'] and (原 and (原 != w and (not w.endswith('s')) or w in ('read', 'cut', 'put', 'set', 'hit', 'did', 'had', 'was', 'were', 'only')) or (問 and 原 == w and 出)):
            break
        出 += [w.lower()] if w.lower() not in _表['冠詞'] else []
    return {x.removesuffix("'s") for x in 出}

def _哪個方向(字: str) -> set:
    向 = {w for w in re.findall('\\b[a-z]+\\b(?! (?:the|[A-Z]))', 字) if w in _表['方向']}
    return 向 | ({'被'} if re.search('\\b(?:was|were|is|are) (?:[a-z]+ )?[a-z]+ \\d|\\b(?:was|were) (?:he|she|they|it|[A-Z][a-z]+|(?:the|his|her) [a-z]+) [a-z]+', re.sub('\\b(?:[Tt]here|What) (?:is|was|were)\\b', ' ', 字)) else set())

def _同一種(甲: str, 乙: str) -> bool:
    from 文法部件 import 型別
    甲, 乙 = ('dollar' if x == 'money' else x for x in (甲, 乙))
    return not 甲 or not 乙 or 甲 == 乙 or ('人' in 型別(甲) and 乙 == 'person')

def _讀共(段: str):
    天們 = [x[0] for x in _日子們(段)]
    全 = _全.search(段)
    if len(天們) not in (0, 2) or (not 全 and ' & ' not in 段):
        return None
    if not 天們 and (not re.search('\\b(?:both|two|2)\\b', 段)):
        return None
    段 = re.sub('\\$(\\d[\\d,]*(?:\\.\\d+)?)', '\\1 dollars', re.sub('\\b(?:the )?(?:both|two|2) [a-z]+s\\b', ' ', re.sub(_哪天, ' ', 段)))
    段 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub(_全, ' ', re.sub('\\bin (?=total|all)', 'in ', 段)))
    數 = re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w.])', 段)
    if _身不碰.search(re.sub('\\b(?:over|both)\\b', ' ', 段, flags=re.I)) or len(數) != 1 or re.search('\\b(?:more|fewer|less|times|half|extra)\\b', 段):
        return None
    頭, 後 = 段.split(數[0], 1)
    物 = _東西(後)
    return ('', '全', 數[0], 物, _動們(re.sub('\\b' + (物 or '0') + '\\w*', ' ', 頭 + 後)), 天們)

def _讀段(段: str, 上天: str):
    from 和差的說法 import _向
    段 = re.sub('\\$(\\d[\\d,]*(?:\\.\\d+)?)', '\\1 dollars', 段)
    段 = re.sub('^[Cc]ompared (?:with|to) ', '', re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 段))
    段 = re.sub('\\b(?:twice|double)\\b(?= (?:as|the|that))', '2 times', re.sub('\\btriple\\b(?= (?:as|the|that))', '3 times', 段, flags=re.I), flags=re.I)
    if _身不碰.search(re.sub('\\bthe (?:number|amount) of\\b', '', re.sub(_哪天, ' ', 段))) or any((re.search('\\bby $', 段[:起]) for _, 起, _ in _日子們(段))):
        return None
    向 = '|'.join((k for k in _向() if k != 'outnumber'))
    倍 = re.search('\\b(?:(\\d+) times|(half)) (?:as (?:many|much|far|long|often)|the (?:number|amount) of)(?P<物>(?: [a-z]+)?)(?P<後>.*)$', 段, re.I)
    差 = None if 倍 else re.search(f'\\b(\\d+(?:\\.\\d+)?) (?P<前物>(?:[a-z]+ )?)(?P<向>{向})\\b(?P<物>(?: (?!than\\b)[a-z]+)?)(?P<後>.*)$', 段)
    if (比 := (倍 or 差)):
        頭, 後 = (段[:比.start()], 比['後'])
        跟 = re.search('\\b(?:than|as)\\b(.*)$', (比['物'] or '') + 後)
        物字 = '' if 跟 and 比['物'].strip() in ('than', 'as') else 比['物'].strip()
        那 = bool(跟 and re.match(' (?:that|this)\\b(?! of\\b)', 跟[1]))
        跟 = None if 那 else 跟
        尾 = 跟[1] if 跟 else ''
        自 = 頭 + ' ' + ((比['物'] or '') + 後)[:跟.start() if 跟 else None]
        自天, 跟天 = (_日子們(自), _日子們(尾))
        if 跟 and (not 跟天) or len(跟天) > 1 or len(自天) > 1 or re.search('\\d', 自 + 尾 if not (自天 or 跟天) else re.sub(_哪天, '', 自 + ' ' + 尾)):
            return None
        if 倍:
            型, n = ('倍', 比[1]) if 比[1] else ('半', '2')
            物 = _東西(物字)
        else:
            型, n, 物 = (_向()[比['向'].lower()], 比[1], _東西(比['前物'] or 物字))
            if not 跟 and (not 那) and (比['向'].lower() in ('more', 'further')):
                return None
        天 = 自天[0][0] if 自天 else 上天 if re.match('(?:which|that|this|it) (?:is|was|were|are) ', 段, re.I) or not 頭.strip() else ''
        動 = _動們(re.sub(_哪天, ' ', 頭)) if not re.match('(?:which|that|this|it) (?:is|was|were|are) ', 頭, re.I) else set()
        return (天, 型, n, 物, 動, 跟天[0][0] if 跟天 else '') if 天 else None
    天們 = _日子們(段)
    if len(天們) != 1:
        return None
    _, 起, 迄 = 天們[0]
    身 = 段[:起] + ' ' + 段[迄:]
    數 = re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w.]|-[a-z])', 身)
    if len(數) != 1 or len(re.findall('\\d+(?:\\.\\d+)?', 身)) != 1:
        return None
    頭, 後 = 身.split(數[0], 1)
    if re.search('\\b(?:more|fewer|less|times|half|extra)\\b', 身):
        return None
    物 = _東西(後)
    return (天們[0][0], '數', 數[0], 物, _動們(re.sub('\\b' + (物 or '0') + '\\w*', ' ', 頭 + 後)))

def _讀問(問: str, 天們: list):
    from 和差的說法 import _向
    if _問不碰.search(re.sub(_哪天, ' ', 問)) or not re.match('(?:How|What|By how|Compared|On|In)\\b', 問):
        return None
    說 = _日子們(問)
    名 = [x[0] for x in 說]
    if any((x not in 天們 for x in 名)) or len(set(名)) != len(名):
        return None
    另 = lambda x: next((y for y in 天們 if y != x))
    if re.search('\\bdifference\\b', 問):
        return ('差',)
    if re.search('\\b(?:exceed|beat|surpass|top|outnumber|outsell)\\b', 問) and len(名) == 2:
        return ('多', *名)
    比 = [w for w in re.findall('[a-z]+', 問.lower()) if w in _向()] or (['more'] if re.search('\\bextra\\b', 問) else [])
    if 比:
        if len(set(比)) != 1 or not 名 or _全.search(問):
            return None
        跟 = re.search('\\b(?:than|[Cc]ompared (?:with|to))\\b', 問)
        他 = next((x for x, 起, _ in 說 if 跟 and 起 >= 跟.end() - 1), None)
        if 跟 and (not 他) or (len(名) == 2 and (not 跟)):
            return None
        甲 = next((x for x in 名 if x != 他), None) or 另(他)
        return (_向()[比[0]], 甲, 另(甲))
    if _全.search(問):
        return ('全',) if len(名) != 1 else None
    if len(名) == 2 and re.fullmatch(' and (?:on |in )?', 問[說[0][2]:說[1][1]]):
        return ('全',)
    return ('那天', 名[0]) if len(名) == 1 else None

def _寫數(段: str) -> str:
    from 數詞 import 整數詞
    from 比例的說法 import _寫成數字
    詞 = 整數詞(打=False)
    段 = _寫成數字(段)
    return re.sub('(?<![\\w-])[A-Za-z]+(?:-[a-z]+)?(?![\\w-])', lambda m: str(詞[m[0].lower()]) if m[0].lower() in 詞 and m[0].lower() not in ('one', 'a', 'an', 'zero') else m[0], 段)

@lru_cache(1)
def _沒真的做() -> set:
    import 載入
    from 讀者寫行 import 字表
    return {*字表()['還沒做的動作'], *json.loads(載入.檔('基本/登記.json').read_text(encoding='utf-8'))['打算的動詞']}

def 換(題: str) -> str:
    import 句子成分
    from 單位換算 import 時間單位
    import 詞形
    import 移轉字
    import 題文正規
    _寫成數字 = _寫數
    題 = re.sub(f'\\b(first|1st) and (second|2nd) ({_長})s?\\b', '\\1 \\3 and \\2 \\3', 題)
    題 = re.sub(f'\\b(first|1st) ({_長})\\b(.*?)\\b(?:next|following) (\\2)\\b', '\\1 \\2\\3second \\4', 題, flags=re.I)
    題 = re.sub(f'\\b(?:the )?({_長}) (1|2|one|two)\\b(?! [a-z]+s\\b)', lambda m: f'the {_同號[m[2].lower()]} {m[1].lower()}', 題, flags=re.I)
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.match('If ([^,]*\\d[^,]*), (how .+)$', 問)):
        身, 問 = ([*身, m[1][0].upper() + m[1][1:] + '.'], 'H' + m[2][1:])
    if not 1 <= len(身) <= 3 or not 問.endswith('?'):
        return ''
    if len(身) > 1 and (not re.search('\\d|\\b(?:half|twice|some|few|several)\\b', _寫成數字(身[0]))) and (not _日子們(身[0])) and (not _身不碰.search(身[0])):
        身 = 身[1:]
    段們 = [y for x in 身 for y in _切段(_寫成數字(x))]
    if len(段們) != 2:
        return ''
    地 = "\\b(?:[Aa]t|[Ff]rom|[Ii]n|of|by|to) [A-Z][\\w']*(?: (?:& )?[A-Z][\\w']*)*"
    人 = {w for x in [*段們, 問] for w in re.findall("\\b[A-Z][a-z]+(?:'s)?(?: [A-Z][a-z]+)*", re.sub(地, ' ', re.sub(_哪天, ' ', x))) if any(map(句子成分.是人名, w.split()))}
    人 = {w for w in 人 if not any((w != y and w in y for y in 人))}
    if len(人) > 1 or (人 and re.search('\\b[A-Z][a-z]+ and [A-Z]', re.sub(_哪天, ' ', 題))):
        return ''
    事, 上 = ([], '')
    for x in 段們:
        if not (r := (_讀段(x, 上) or _讀共(x))):
            return ''
        事.append(r)
        上 = r[0]
    if any((詞形.動詞原形(w) in _沒真的做() for x in 段們 for w in re.findall('\\b[a-z]+\\b', re.sub(_哪天, ' ', x)))):
        return ''
    數們, 比們, 共們 = ([r for r in 事 if r[1] == '數'], [r for r in 事 if r[1] not in ('數', '全')], [r for r in 事 if r[1] == '全'])
    if not 數們 or len(比們) > 1:
        return ''
    頭天 = 數們[0][0]
    if 共們:
        次天 = next((x for x in [*共們[0][5], *(y[0] for y in _日子們(問))] if x != 頭天), '')
        if 比們 or 頭天 not in (共們[0][5] or [頭天]) or (not 次天):
            return ''
    elif 比們:
        天, 型, n, 物, _, 跟 = 比們[0]
        跟 = 跟 or 頭天
        if 天 == 跟 or 頭天 not in (天, 跟):
            return ''
        if 天 == 頭天:
            天, 型 = (跟, {'多': '少', '少': '多', '倍': '幾分之一', '半': '倍'}[型])
        次天 = 天
    else:
        次天 = 數們[1][0]
    if 頭天 == 次天 or not (求 := _讀問(問, [頭天, 次天])):
        return ''
    物們, 動們 = ([r[3] for r in 事], [r[4] for r in 事])
    問字 = re.sub(_哪天, ' ', 問)
    問後 = re.sub('^.*?\\b(?:many|much)\\b(?: (?:more|fewer|less|extra))?', '', 問字) if re.search('\\b(?:many|much)\\b', 問字) else ''
    問物 = _東西(問後)
    後們 = [re.split(f'(?<![\\d.]){re.escape(r[2])}(?![\\d.])', x.replace(',', ''), maxsplit=1)[-1] for r, x in zip(事, 段們)]
    數後, 裝們 = ([*map(_修, 後們)], [*map(_裝的, 後們), _裝的(問後) or {*問後.split()[:1]} - {'did', 'does', 'do', 'was', 'were', 'is', 'money', 'time', 'of', 'in', 'on'} if re.search('\\bmuch\\b', 問字) else _裝的(問後)])
    if any((a and b and (not a & b) for i, a in enumerate(裝們) for b in 裝們[i + 1:])):
        return ''
    if any((a and b and (not a & b) for a, b in ((數後[0], 數後[1]), (數後[0], _修(問後)), (數後[1], _修(問後))))):
        return ''
    問字 = re.sub(f'\\b{_長}(?:e?s)\\b', ' ', 問字)
    問動 = _動們(re.sub('\\b' + (問物 or '0') + '\\w*', ' ', 問字)) - {'exceed', 'beat', 'compare', 'combine', 'total'} - _虛
    if not _同一種(物們[0], 物們[1]) or not _同一種(next(filter(None, 物們), ''), 問物):
        return ''
    if 動們[0] and 動們[1]:
        實 = [x - _虛 for x in 動們]
        if bool(實[0]) != bool(實[1]) and (not any(('do' in x for x in 動們))) or (實[0] and (not 實[0] & 實[1])):
            _別名 = any((w[:1].isupper() and 句子成分.是人名(w) for w in 段們[1].split()[:2]))
            if not (not _別名 and 比們 and (物們[0] in 時間單位()) and _同一種(物們[0], 物們[1]) and {'train', 'practice', 'exercise'} & (實[0] | 實[1]) and (not 問動 - _虛 - 實[0] - 實[1])):
                return ''
    實動 = set().union(*動們) - _虛
    人們 = [x for x in map(_誰做, [*(y for y, v in zip(段們, 動們) if v - _虛 and (not re.match('(?:which|that|this|it) (?:is|was|were|are) ', y, re.I))), 問]) if x]
    if any((not (a <= b or b <= a) for i, a in enumerate(人們) for b in 人們[i + 1:])):
        return ''
    向們 = [_哪個方向(re.sub(_哪天, ' ', x)) for x, v in zip([*段們, 問], [*動們, 問動]) if v - _虛]
    if any((x != 向們[0] for x in 向們[1:])):
        return ''
    來 = 移轉字.地方字('自己來') | {'visit', 'attend', 'arrive'}
    走 = 移轉字.地方字('自己走') | 移轉字.地方字('拿出去')
    if 求[0] != '差' and 問動 and (not 問動 & 實動) and (not (問動 & 來 and (not 實動 & 走) or (not 實動 and 求[0] in ('多', '少')))):
        return ''
    if 問動 & {'spend', 'earn', 'cost', 'pay'} and re.search('\\bmuch\\b', 問) and (next(filter(None, 物們), 'dollar') != 'dollar'):
        return ''
    if not 實動 - {'weigh', 'measure', 'own', 'contain', 'cost'} and 求[0] == '全' and (not re.search('\\b(?:both|two|2|combined)\\b', 問)):
        return ''
    if re.search('\\bha(?:ve|s|d)\\b', 問字) and 實動 or not re.search('\\b(?:many|much|far|long|difference|number|amount)\\b', 問):
        return ''
    if 共們:
        if 求 != ('那天', 次天) or float(共們[0][2]) < float(數們[0][2]):
            return ''
        物 = 'pages' if all((re.fullmatch('\\d+', r[2]) for r in 事)) else 'dollars'
        return f'Ann and Ben have {共們[0][2]} {物} in all. Ann has {數們[0][2]} {物}. How many {物} does Ben have?'
    大 = _大的(數們, 比們 and 型, 頭天, 次天)
    if 求[0] == '差':
        求 = ('多', 大, 次天 if 大 == 頭天 else 頭天) if 大 else None
    if not 求 or (求[0] in ('多', '少') and 求[1 if 求[0] == '多' else 2] != 大):
        return ''
    叫 = {頭天: 'Monday', 次天: 'Tuesday'}
    整 = all((re.fullmatch('\\d+', r[2]) for r in 事))
    物, 做, 原 = ('pages', 'read', 'read') if 整 else ('miles', 'walked', 'walk')
    句 = [f'Ann {做} {數們[0][2]} {物} on Monday.']
    if 比們:
        多 = {'多': f'{n} more {物} on Tuesday than', '少': f'{n} fewer {物} on Tuesday than', '倍': f'{n} times as many {物} on Tuesday as', '半': f'half as many {物} on Tuesday as', '幾分之一': f"{('half' if n == '2' else '1/' + n)} as many {物} on Tuesday as"}[型]
        句.append(f'Ann {做} {多} on Monday.')
    else:
        句.append(f'Ann {做} {數們[1][2]} {物} on Tuesday.')
    句.append(f'How many {物} did Ann {原} in all?' if 求[0] == '全' else f'How many {物} did Ann {原} on {叫[求[1]]}?' if 求[0] == '那天' else f"How many {('more' if 求[0] == '多' else 'fewer')} {物} did Ann {原} on {叫[求[1]]} than on {叫[求[2]]}?")
    return ' '.join(句)

def _大的(數們: list, 型, 頭天: str, 次天: str) -> str:
    if 型:
        return 次天 if 型 in ('多', '倍') else 頭天
    a, b = (float(數們[0][2]), float(數們[1][2]))
    return '' if a == b else 頭天 if a > b else 次天

def _尾時(段: str) -> str:
    m = re.search(f'{_時}\\.$', 段, re.I)
    return m[0].rstrip('.').lower() if m else ''

def 照題(題: str) -> str:
    import 題文正規
    if not _哪天.search(題):
        return 題
    if (新題 := 換(題)):
        return 新題
    *身, 問 = 題文正規.切句(題) or ['']
    比 = re.search('\\b(?:more|fewer|less|difference|exceed|beat)\\b', 問)

    def 要拆(段們: list) -> bool:
        return len(段們) == 2 and bool(比 or any((問.lower().endswith(f' {_尾時(段)}?') for 段 in 段們)))
    新 = []
    for x in 身:
        兩 = 拆(x)
        新 += 兩 if 要拆(兩) else [x]
    return ' '.join([*新, 問]) if 新 != 身 else 題
