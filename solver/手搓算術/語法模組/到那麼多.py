# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 詞形
from 基本.查 import 字式, 用處的字

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

def _時() -> str:
    return '(?P<時>second|minute|hour|day|week|month|year)'

@lru_cache(None)
def _動詞向(w: str) -> int:
    import 上下移動
    import 文法部件
    import 詞形
    原 = 詞形.動詞原形(w) or ''
    return {'得': 1, '失': -1}.get(文法部件.動向(原), 0) or 上下移動._動向(原) if 原 else 0

def _數日子(時: str) -> str:
    return 'day' if 時 in ('week', 'month', 'year') else 時

def _往哪(片: str) -> int:
    if re.search('(?i)\\b(?:off|out|away)\\b(?! of (?:the |her |his )?(?:bank|savings))', 片) and (not re.search('(?i)\\b(?:in|into|onto|sets? aside)\\b', 片)):
        return -1
    if re.search('(?i)\\b[a-z]+s? in (?=\\d)', 片):
        return 1
    多, 少 = (_有('多的', 片), _有('少的', 片))
    if bool(多) != bool(少):
        return 1 if 多 else -1
    向 = {_動詞向(w) for w in re.findall('[a-z]+', 片)} - {0} if not 多 else set()
    if 向 == {-1} and {詞形.單(w) or w for w in re.findall('[a-z]+', 片.lower())} & {*用處的字('水從這裡來')}:
        return 1
    return 向.pop() if len(向) == 1 else 0

def _送(片: str, 整: str) -> int:
    if not _有('送', 片):
        return 0
    if re.search(f"(?i)\\b(?:is|are) (?:{'|'.join(_字()['送'])})\\b", 片):
        return 1 if not re.search('(?i)\\b(?:ship|from|out)', 片) else -1 if not re.search('(?i)\\bto\\b', 片) else 0
    頭 = re.sub('(?i)^(?:(?:and|but|while|every|each) |(?:the|an?) )+', '', 片.strip()).split()
    主 = re.match('(?:The |An? )?((?:[a-z]+ )*?[A-Za-z]+) (?:has|have|had|holds?|contains?|starts?|begins?)\\b', 整)
    if not 頭 or _有('送', 頭[0]) or 頭[0].lower() in ('it', 'he', 'she') or (主 and 頭[0].lower() == 主[1].split()[-1].lower()):
        return -1
    return 1 if re.search('(?i)\\b(?:deliver|bring|brought)', 片) else 0

def _別人(片: str) -> str:
    import 文法部件
    m = re.match("(?:every [a-z]+, )?(?:[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[A-Z][a-z]+'s) ([a-z]+)", 片.strip())
    return m[1] if m and '人' in 文法部件.型別(m[1]) else ''

def _誰的份(片: str, 向: int) -> int:
    if _別人(片):
        return 1 if 向 == -1 and re.search('\\b(?:him|her|them)\\b(?! [a-z]+ (?:every|each|per)\\b)', 片) else 0
    if 向 == -1 and re.match('(?:every [a-z]+, )?(?:[Hh]e|[Ss]he|[Tt]hey|(?!It\\b|The\\b)[A-Z][a-z]+) (?:is|was|are|were|gets?|got) [a-z]+', 片.strip()):
        return 1
    return 向

def _本來就有的(片: str, 物: str, 問: str, 向: int) -> int:
    import 弄完的樣子
    import 詞形
    if 向 != 1 or not any((_動詞向(w) > 0 and 弄完的樣子.弄過就沒了(w, 詞形.幹(物) or 物) for w in re.findall('[a-z]+', 片))):
        return 向
    return -1 if re.search('\\b(?:left|remain|remains|remaining)\\b', 問) else 0

def _又在變沒說多少(身: str) -> bool:
    import 題文正規
    return any((not re.search('\\d', x) and any((w in ('also', 'too', 'another') or _動詞向(w) or _有('多的', w) or _有('少的', w) or (w in 用處的字('流動')) or (w in 用處的字('會漏的洞')) for w in re.findall('[a-z]+', x) if not _有('留著', w))) for x in 題文正規.切句(身)))

def _單位(w: str) -> str:
    import 單位換算
    u = 單位換算.單位(w)
    if re.fullmatch(_時() + 's?', w):
        return ''
    import 詞形
    import 詞形通用
    return u.english[1] if u else w if w.endswith('s') or (詞形.幹(w) or w) != w else 詞形通用.生(w, 'n', '多')

def _聽(身: str, 問: str) -> dict | None:
    出 = {'起': '', '變': [], '到': '', '單': set(), '質': set(), '時': set()}
    整 = f'{身} ❓ {問}'
    界 = [0, *[m.end() for m in re.finditer('(?i)[,;.] (?:(?:and|but|while) )?|,? (?:and|but|while|who|which) |❓ ', 整)], len(整)]
    數們 = [*re.finditer('(?<![\\w.])(?P<負>-)?(?P<數>\\d[\\d,]*(?:\\.\\d+)?)(?![\\d/%:])', 整)]
    for m in 數們:
        頭, 尾 = (max((x for x in 界 if x <= m.start())), min((x for x in 界 if x >= m.end())))
        if 整[頭 - 2:頭] == ', ' and re.fullmatch(f'(?i)(?:every|each) {_時()}, ', 整[(前頭 := max([x for x in 界 if x < 頭], default=0)):頭]):
            頭 = 前頭
        片, 前, 後 = (整[頭:尾], 整[頭:m.start()], 整[m.end():尾])
        u = re.match(' (?:more |extra |additional )?(?!of\\b|more\\b|and\\b)([a-z]+)( of [a-z]+)?', 後)
        單 = _單位(u[1]) if u else ''
        if not 單 or m['負']:
            return None
        寫 = m['數'].replace(',', '')
        出['單'].add(單)
        if u[2]:
            出['質'].add(u[2])
        if (每 := re.search(f"(?i)\\b(?:per|{字式('每一個')}|an?) {_時()}\\b", 片)):
            向 = _本來就有的(片, u[1], 問, _誰的份(片, _往哪(片) or _送(片, 整)))
            if not 向 or '❓' in 整[:m.start()]:
                return None
            出['變'].append((向, 寫))
            出['時'].add(每['時'].lower())
            continue
        if '❓' in 整[:m.start()] or (_有('要到', 前) and 出['起'] + ''.join((x for _, x in 出['變']))):
            if 出['到'] or re.match(' (?:more|extra|additional) ', 後) or ('❓' in 整[:m.start()] and (not _有('問到', 整[整.index('❓'):]))):
                return None
            出['到'] = 寫
        elif not 出['起'] and _有('起', 片) and (not _有('要到', 前)):
            出['起'] = 寫
        elif _有('要到', 前) and (not 出['到']):
            出['到'] = 寫
        else:
            return None
    return 出

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff%:]', 題) or not re.search(f'(?i)\\bhow (?:many (?:more )?{_時()}s|long|much time)\\b', 題) or (not re.search(f"(?i)\\b(?:per|{字式('每一個')}|an?) {_時()}\\b", 題)):
        return 題
    import 做和休息
    import 長方水箱
    import 換成問的單位
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    if not 句 and (m := re.match('(?P<身>.+), (?P<問>will .+)$', 問)):
        句, 問 = ([f"{m['身']}."], m['問'])
    身, 問 = (換成問的單位.寫全(長方水箱.寫成數(re.sub('\\$(\\d[\\d,.]*\\d|\\d)', '\\1 dollars', x))) for x in (' '.join(句), 問))
    if not 句 or not 問.endswith('?') or _有('看不懂', 身) or _有('看不懂', 問) or (len(做和休息.誰們(身)) > 1):
        return 題
    if _又在變沒說多少(身):
        return 題
    if _有('問動了', 問) or _別人(re.sub('(?i)^.*?\\b(?:until|till|will|did|does|before|for)\\b ?', '', 問)):
        return 題
    聽 = _聽(身, 問)
    if 聽 and (not 聽['起']) and (len(聽['變']) == 1) and (聽['變'][0][0] == 1) and (not re.search('(?i)\\b(?:some|already|savings|a few|the rest|left|had)\\b', 身)):
        聽['起'] = '0'
    if not 聽 or not 聽['起'] or (not 聽['到']) or (not 1 <= len(聽['變']) <= 2) or (len(聽['單']) != 1) or (len(聽['質']) > 1) or (len(聽['時']) != 1):
        return 題
    if float(聽['起']) > float(聽['到']) and all((向 > 0 for 向, _ in 聽['變'])) and re.search(f"(?i)\\bholds? {re.escape(聽['起'])}\\b", 身):
        聽['起'] = '0'
    時, 單 = (聽['時'].pop(), 聽['單'].pop())
    問時 = re.search(f'(?i)\\b{_時()}s\\b', 問)
    if 問時 and 問時['時'].lower() != 時:
        return 題
    import 文法部件
    import 裝多少的說法 as 裝
    if '人' in 文法部件.型別(單) or 單 == 'people':
        return 題
    水 = 聽['質'].pop() if 聽['質'] else ''
    初, 誰 = ('A tank', 'The tank') if 裝._單位(單) else ('Tom', 'Tom')
    時 = _數日子(時)
    變 = ' '.join((f"{誰} {('gains' if 向 > 0 else 'loses')} {多} {單}{水} every {時}." for 向, 多 in 聽['變']))
    return f"{初} has {聽['起']} {單}{水}. {變} How many {時}s does {(誰[0].lower() + 誰[1:] if ' ' in 誰 else 誰)} need to have {聽['到']} {單}{水}?"

def 本來有幾個(題: str) -> str:
    import 做和休息
    import 換成問的單位
    import 詞形
    import 長方水箱
    import 題文正規
    if re.search('[\\u4e00-\\u9fff%:]', 題):
        return 題
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    身, 問 = (換成問的單位.寫全(長方水箱.寫成數(re.sub('\\$(\\d[\\d,.]*\\d|\\d)', '\\1 dollars', x))) for x in (' '.join(句), 問))
    if not 句 or not re.search('(?i)\\b(?:how many|number of|how much)\\b', 問) or (not re.search('(?i)\\b(?:before|at first|originally|initially|(?:start|begin|started|began) with|at the (?:start|beginning)|already)\\b', 問)) or (len(做和休息.誰們(身)) > 1) or re.search('(?i)\\b(?:not|never|than|each of|double|half|then|also|more)\\b', 身):
        return 題
    數們 = [*re.finditer('(?<![\\w.])(?P<數>\\d[\\d,]*) (?P<物>[a-z]+)', 身)]
    時的 = [m for m in 數們 if re.fullmatch(_時() + 's?', m['物'])]
    物的 = [m for m in 數們 if m not in 時的]
    if len(時的) != 1 or len(物的) != 2 or len(re.findall('(?<![\\w.])\\d', re.sub('\\bnumber \\d+|\\b\\d+(?= [A-Z])', '', 身))) != 3 or (物的[0]['物'] != 物的[1]['物']):
        return 題
    片 = lambda m: re.split('[.;,] ', 身[:m.start()])[-1] + re.split('[.;,](?: |$)', 身[m.start():])[0]
    每 = [m for m in 物的 if re.search(f"(?i)\\b(?:per|{字式('每一個')}|an?) {_時()}\\b", 身[m.end():m.end() + 45].split('.')[0]) or re.search(f"(?i)(?:^|[.] )(?:{字式('每一個')}) {_時()}, [^.\\d]*$", 身[:m.start()])]
    時 = re.fullmatch(_時() + 's?', 時的[0]['物'])['時']
    if len(每) != 1:
        return 題
    率, 終 = (每[0], next((m for m in 物的 if m is not 每[0])))
    if 終.start() < 率.start() or not re.search(f'(?i)\\b{時}\\b', 身[:終.start()]) or [x for x in re.findall('\\d+', 問) if x != 時的[0]['數']] or (物的[0]['物'] not in 問 and (not (物的[0]['物'] == 'dollars' and re.search('(?i)\\bhow much(?: money)?\\b', 問)))):
        return 題
    終片 = 片(終)
    if re.search('(?i)\\b(?:left|remain\\w*|brother|sister|friend|mother|father|other)\\b', 終片 + ' ' + 問) or _別人(re.sub('(?i)^\\W*(?:now|then|so)\\W+', '', 終片)) or {m['時'].lower() for m in re.finditer(f'(?i)\\b{_時()}s?\\b', 問)} - {時}:
        return 題
    動們 = lambda 文: {詞形.動詞原形(w) for w in re.findall('[a-z]+', 文.lower())} - {None, '', 'be', 'have', 'do', 'total', 'page'}
    向 = _往哪(片(率)) or (1 if 動們(片(率)) & (動們(片(終)) | 動們(問)) else 0)
    if not 向:
        return 題
    物 = 率['物']
    return f"Tom had some {物}. Tom {('gets' if 向 > 0 else 'loses')} {率['數']} {物} every {時} for {時的[0]['數']} {時}s. Now Tom has {終['數']} {物}. How many {物} did Tom have at first?"

def _點數(w: str, 次: str | None) -> str:
    import 詞形
    if 次 and _單位(次) == 'points' or w in _字()['點數']:
        return 'points'
    return _單位(詞形.幹(w) or w) if w.endswith('s') else _單位(w)

def 每一下(題: str) -> str:
    import 文法部件
    import 換成問的單位
    import 長方水箱
    import 題文正規
    if re.search('[\\u4e00-\\u9fff%:$]', 題):
        return 題
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    身, 問 = (換成問的單位.寫全(長方水箱.寫成數(x)) for x in (' '.join(句), 問))
    m = re.search(f"(?i)\\b(?:{字式('每一個')}|per) (?P<事>[a-z]+)\\b", 身)
    if not 句 or not 問.endswith('?') or (not m) or re.fullmatch(_時() + '|one|of', m['事'].lower()) or _有('看不懂', 身) or _有('看不懂', 問):
        return 題
    事 = m['事'].lower()
    from 詞網帳 import wn
    if not wn.synsets(事, 'n') and (not wn.synsets(事, 'v')):
        return 題
    if re.search(f'(?i)\\bhow many (?:more )?{事}s?\\b.*\\bcan\\b|\\bcan\\b.*\\b(?:make|do|buy|cast|use)\\b', 問):
        return 題
    起 = 每 = 次 = 到 = ''
    單們, 向 = (set(), 0)
    整 = f'{身} ❓ {問}'
    界 = [0, *[m.end() for m in re.finditer('(?i)[,;.] (?:(?:and|but|then|so) )?|,? (?:and|but|while|who|which) |❓ ', 整)], len(整)]
    for m in re.finditer('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\d/%:])', 整):
        頭, 尾 = (max((x for x in 界 if x <= m.start())), min((x for x in 界 if x >= m.end())))
        if 事 == 'time' and 整[頭 - 2:頭] == ', ' and re.match(f"(?i)(?:{字式('每一個')}) time [^,.\\d]*$", 整[(前頭 := max([x for x in 界 if x < 頭], default=0)):頭 - 2]):
            頭 = 前頭
        片, 寫, u = (整[頭:尾], m[0].replace(',', ''), re.match(' (?:more |extra |of (?:his |her |its |the ))?([a-z]+|HP)(?: ([a-z]+))?', 整[m.end():尾]))
        if not u or (整[頭 - 2:頭] == ', ' and re.search(f"(?i)\\b(?:{字式('每一個')}|per) ", 整[:頭].split('. ')[-1]) and (not re.search(f'(?i)\\b{事}\\b', 片))):
            return 題
        if re.fullmatch(f'{事}s?|{事}es|times?', u[1]) and '.' not in 寫:
            if 次:
                return 題
            次 = 寫
            continue
        單們.add(_點數(u[1], u[2]))
        if re.search(f"(?i)\\b(?:{字式('每一個')}|per) {事}\\b", 片):
            if 每 or re.search(f"(?i)\\b(?:in|into|from|on|onto|to|out of) (?:{字式('每一個')}) {事}", 片) or (not (向 := (_往哪(片) or (-1 if u[1] in _字()['點數'] and re.search(f'(?i)\\b{事} (?:costs?|takes?|took) \\d', 片) else 0)))):
                return 題
            自 = re.search(f'(?i)\\b{事} (?:will |would |can |should )?(?:[a-z]+ly )?(?!is\\b|are\\b|was\\b|were\\b)[a-z]+(?P<給> (?:him|her|them|it)\\b| [A-Z][a-z]+\\b)?', 片)
            if 自 and {'人', '一群人', '動物'} & {*文法部件.型別(事)}:
                if 向 > 0 and (not 自['給']):
                    return 題
                向 = 1 if 自['給'] else 向
            每 = 寫
        elif _有('要到', 整[頭:m.start()]) or '❓' in 整[:m.start()]:
            if 到:
                return 題
            到 = 寫
        elif not 起 and _有('起', 片) and (not _往哪(片)):
            起 = 寫
        else:
            return 題
    if re.search('(?i)\\b(?:originally|initially|at first|(?:start|begin|started|began) with|before)\\b', 問):
        return 題
    if not 起 or not 每 or len(單們) != 1:
        return 題
    import 單位換算
    問單, 做 = (單們.pop(), 'gains' if 向 > 0 else 'loses')
    單 = 'points' if 單位換算.單位(問單) else 問單
    頭 = f'Tom has {起} {單}. Tom {做} {每} {單} every day.'
    問幾下 = re.search(f'(?i)\\bhow many (?:more )?(?:{事}s?|{事}es|times)\\b', 問)
    if 次 and (not 到) and (not 問幾下) and re.search('(?i)\\bhow (?:many|much)\\b', 問) and re.search('(?i)\\b(?:left|remain\\w*|now|still|have|has|after|end)\\b', 問) and (not _有('問動了', 問)):
        物 = re.search('(?i)\\bhow (?:many|much) ([a-z]+|HP)(?: ([a-z]+))?', 問)
        return f'{頭} How many {單} does Tom have after {次} days?' if _點數(物[1], 物[2]) == 問單 or (單位換算.單位(問單) and ' much ' in 物[0].lower() and re.search(f'(?i)\\b{物[1]}\\b', 身)) else 題
    if 問幾下 and (not 次) and (到 and (float(到) > float(起)) == (向 > 0) or (not 到 and 向 < 0 and _有('到零', 問))):
        return f'{頭} How many days does Tom need to have {到 or 0} {單}?'
    return 題
_問本來 = re.compile('(?i)\\b(?:at first|originally|initially|(?:start|begin|started|began) with|at the (?:start|beginning))\\b')

def 過那麼久(題: str) -> str:
    import 做和休息
    import 換成問的單位
    import 裝多少的說法 as 裝
    import 長方水箱
    import 題文正規
    if re.search('[\\u4e00-\\u9fff%:$]', 題) or not re.search(f"(?i)\\b(?:per|{字式('每一個')}|an?) {_時()}\\b", 題):
        return 題
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    身, 問 = (換成問的單位.寫全(長方水箱.寫成數(x)) for x in (' '.join(句), 問))
    身 = re.sub('^(An?|The) ([a-z]+) of (\\d+) ([a-z]+) (?=[a-z]+s by \\d)', '\\1 \\2 has \\3 \\4. It ', 身)
    if _問本來.search(問):
        return 題
    if not 句 or not 問.endswith('?') or _有('看不懂', 身) or _有('看不懂', 問) or _有('問動了', 問) or (len(做和休息.誰們(身)) > 1) or (not re.search('(?i)\\bhow (?:much|many)\\b.*\\b(?:in|has|have|left|contains?|holds?|there|present|remain)\\b|\\bhow (?:tall|long|high|deep|heavy|wide) (?:is|are|was|were|will)\\b', 問)) or re.search('(?i)\\b(?:flow|leak|drip|go|come|pour|run|get|gain|lose|enter|escape)(?:e?s|ed|ped)?\\b|\\b(?:went|came|ran|got|lost)\\b', 問) or re.search('(?i)\\b(?:closed|shut|plugged|blocked|broken|turned off|switched off)\\b', 身):
        return 題
    if __import__('概念.多久到幾公升', fromlist=['問']).問流了多少(問):
        return 題
    整 = f'{身} ❓ {問}'
    起, 久, 變, 單們, 時們 = ('0' if re.search('(?i)\\b(?:is|was|starts?|started|an|the|begins?) (?:\\w+ )?empty\\b', 身) else '', '', [], set(), set())
    界 = [0, *[m.end() for m in re.finditer('(?i)[,;.] (?:(?:and|but|while) )?|,? (?:and|but|while|who|which) |❓ ', 整)], len(整)]
    for m in re.finditer('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\d/%:])', 整):
        頭, 尾 = (max((x for x in 界 if x <= m.start())), min((x for x in 界 if x >= m.end())))
        片, 寫, u = (整[頭:尾], m[0].replace(',', ''), re.match(' (?:more )?([a-z]+)', 整[m.end():尾]))
        if u and u[1] in ('is', 'are', 'was', 'were', 'get', 'gets', 'leave', 'die') and (len(單們) == 1):
            單們, u = (單們, [u[0], next(iter(單們))])
        if not u:
            return 題
        if (時 := re.fullmatch(_時() + 's?', u[1])):
            if 久 or not re.search(f'(?i)\\b(?:after|in|for|within) (?:the (?:first|next) )?{m[0]} ', 整[頭:m.end() + 1]):
                return 題
            久 = 寫
            時們.add(時['時'])
            continue
        單們.add(_單位(u[1]))
        if (每 := (re.search(f"(?i)\\b(?:per|{字式('每一個')}|an?) {_時()}\\b", 片) or re.match(f"(?i)(?:{字式('每一個')}) {_時()}\\b", 整[:頭].split('. ')[-1]))):
            if not (向 := _本來就有的(片, u[1], 問, _往哪(片) or (1 if re.search('(?i)\\bin(?:to)?\\b', 片.replace(每[0], '')) else 0))):
                return 題
            if {詞形.動詞原形(w) for w in re.findall('[a-z]+', 片) if _動詞向(w)} & {詞形.動詞原形(w) for w in re.findall('[a-z]+', 問)} - {None, ''}:
                return 題
            變.append((向, 寫))
            時們.add(每['時'].lower())
        elif not 起 and _有('起', 片) and (not _往哪(片) or re.search(f'\\b(?:is|was) {re.escape(m[0])} [a-z]+(?: [a-z]+)?(?:[ .,;]*|,? (?:and|but) )$', 片)) and ('❓' not in 整[:m.start()]):
            起 = 寫
        else:
            return 題
    if not 起 or not 久 or len(變) > 2 or (len(變) == 2 and {x for x, _ in 變} != {1, -1}) or (len(單們) != 1) or (len(時們) != 1):
        return 題
    if _又在變沒說多少(身):
        return 題
    if len(變) == 1 and 變[0][0] > 0 and re.search('(?i)\\b(?:left|remain\\w*)\\b', 問):
        return 題
    單, 時 = (單們.pop(), 時們.pop())
    if len(變) == 1 and re.match('[A-Z][a-z]+ (?:has|had) ', 身):
        return 題
    if not 裝._單位(單):
        if re.search('\\b(?:in|on|inside) (?:the|his|her|its|their) [a-z]+', 問):
            return 題
        import 單位換算
        單 = 單 if (詞形.幹(單) or 單) != 單 and (not (單位換算.單位(單) and 單 != 'dollars')) else 'points'
        return f'Tom has {起} {單}. ' + ' '.join((f"Tom {('gains' if 向 > 0 else 'loses')} {n} {單} every {時}." for 向, n in 變)) + f' How many {單} does Tom have after {久} {時}s?'
    return f'A tank has {起} {單} of water. ' + ' '.join((f"The tank {('gains' if 向 > 0 else 'loses')} {n} {單} of water every {時}." for 向, n in 變)) + f' How many {單} of water does the tank have after {久} {時}s?'

def _幾倍(句: str):
    from fractions import Fraction
    import 數詞
    if (m := re.search('(?i)\\bmultipl(?:y|ies|ied) by (\\d+)\\b', 句)):
        return Fraction(m[1])
    if re.search('(?i)\\b(?:halves|halved|(?:is|was|gets) cut in half)\\b', 句):
        return Fraction(1, 2)
    for m in re.finditer('(?i)\\b(doubl|tripl|quadrupl)(?:es?|ed|ing)\\b', 句):
        return Fraction(數詞.倍數詞[m[1].lower() + 'e'])
    return _每次幾成(句)
_副詞 = {'annually': 'year', 'yearly': 'year', 'monthly': 'month', 'weekly': 'week', 'daily': 'day', 'hourly': 'hour'}

def 多久一次(字: str) -> str:
    return _副詞.get(字.lower(), '')

def _每次幾成(句: str):
    from fractions import Fraction
    import 文法部件
    import 詞形
    from 概念 import 價錢, 塗掉幾成
    _, 們 = 塗掉幾成.塗(句)
    if len(們) != 1 or re.search('(?i)\\b(?:original|originally|initial|starting|first|simple)\\b', 句):
        return None
    值, 字, 位 = 們[0]
    前 = 句[:位].lower()
    if re.match('(?i) (?:annual )?interest\\b', 句[位 + len(字):]):
        return 1 + 值 if re.search('(?i)\\bcompound', 句) else None
    if not (m := re.search('\\b([a-z]+)(?: by| in [a-z]+ by)?(?: (?:about|exactly))? $', 前)):
        return None
    原 = 詞形.動詞原形(m[1]) or m[1]
    向 = {'漲': 1, '跌': -1}.get(價錢.向(原, True)) or {'得': 1, '失': -1}.get(文法部件.動向(原), 0)
    得 = 1 + 向 * 值
    return 得 if 向 and 0 < 得 != 1 else None

def _每次是什麼(句: str):
    import 詞形
    if (m := re.search(f"(?i)\\b(?:{'|'.join(_副詞)})\\b", 句)):
        return (1, _副詞[m[0].lower()], None)
    m = re.search(f"(?i)\\b(?:{字式('每一個')}|per) (?:(?P<幾>\\d+) )?(?P<事>[a-z]+)\\b", 句)
    if not m or m['事'].lower() in ('time', 'of', 'one'):
        return None
    return (int(m['幾'] or 1), 詞形.幹(m['事'].lower()) or m['事'].lower(), m)

def 翻幾次(題: str) -> str:
    from fractions import Fraction
    import 換成問的單位
    import 長方水箱
    import 題文正規
    if not re.search('(?i)\\b(?:doubl|tripl|quadrupl|halve|multiplied by|half|quarter|third|percent)|%', 題) or re.search('[\\u4e00-\\u9fff]', 題):
        return 題
    *句, 問 = 題文正規.切句(長方水箱.寫成數(re.sub('\\$ ?(?=\\d)', '', re.sub('\\s+', ' ', 題.strip()))))
    import 拔問
    if not 問.endswith('?') and 拔問.是問(問):
        問 = 問.rstrip('.') + '?'
    翻 = [x for x in 句 if _幾倍(x) is not None]
    if len(翻) != 1 or not 問.endswith('?') or re.search('(?i)\\b(?:more|than|before|originally|first|how long|how many (?:hours|days|weeks|months|years|minutes))\\b', 問) or re.search('(?i)\\b(?:then|not|each of|twice|how much has)\\b', ' '.join(句)) or re.search('(?i)[%]|\\bpercent', 問) or _有('問動了', 問):
        return 題
    倍, 次, 用了 = (_幾倍(翻[0]), None, set())
    整 = ' '.join(句) + ' ❓ ' + 問
    if (乘 := re.search('(?i)\\bmultiplied by \\d+', 整)):
        用了.add(乘.end())
    if (m := re.search('(?i)\\b(\\d+) times\\b', 翻[0])):
        次 = Fraction(m[1])
        用了.add(整.find(m[0]) + len(m[1]))
    elif (每 := _每次是什麼(翻[0])):
        import 詞形
        幾, 事, m = 每
        久 = [(x[1], 詞形.幹(x[2].lower()) or x[2].lower(), x.end(1)) for x in re.finditer('(?i)\\b(?:after|in|for|over|at the end of) (\\d+) ([a-z]+)\\b', 整)]
        久 += [(x[1], 詞形.幹(x[2].lower()) or x[2].lower(), x.end(1)) for x in re.finditer('(?i)\\b(\\d+) ([a-z]+) later\\b', 整)]
        久 = [(n, w, 位, 換) for n, w, 位 in 久 if (換 := (1 if w == 事 else 換成問的單位.倍(w, 事))) is not None]
        if len(久) != 1:
            return 題
        次 = Fraction(久[0][0]) * 久[0][3] / 幾
        用了.add(久[0][2])
        if m and m['幾']:
            用了.add(整.find(m[0]) + m[0].find(m['幾']) + len(m['幾']))
    if (成 := _每次幾成(翻[0])):
        from 概念 import 塗掉幾成
        用了 |= {整.find(翻[0]) + x.end() for _, 字, 位 in 塗掉幾成.塗(翻[0])[1] for x in re.finditer('\\d+(?:\\.\\d+)?', 翻[0]) if 位 <= x.start() < 位 + len(字)}
    剩 = [m for m in re.finditer('(?<![\\w.])\\d+(?:\\.\\d+)?', 整) if m.end() not in 用了]
    if 次 is None or 次.denominator != 1 or (not 1 <= 次 <= 12) or (len(剩) != 1) or (剩[0].start() > 整.index('❓')):
        return 題
    變 = f"the price {('increased' if 倍 > 1 else 'decreased')} by {(f'{差 * 100}%' if (差 := abs(倍 - 1)) * 100 % 1 == 0 else 差)}."
    return f'The price was {剩[0][0]} dollars. T{變[1:]}' + f' Then {變}' * (int(次) - 1) + ' What is the price now?'
往哪 = _往哪
時段式 = _時
數日子 = _數日子
