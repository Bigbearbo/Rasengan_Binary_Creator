# -*- coding: utf-8 -*-
import re
import 數詞
import 詞形
import 題文正規
from 事實種類 import 分不清, 題目沒說
_名 = '[a-z]+(?: of [a-z]+| [a-z]+){0,2}'
_介 = '(?:among|amongst|between|into|onto|to|by|across|in|on)'
_剩的 = re.compile('\\b(?:the|his|her|their|its) (?:rest|others|other [a-z]+|remainder|remaining(?: [a-z]+){1,2})\\b(?! of\\b)|\\bwhat (?:(?:was|is) left|remained|remains)\\b')
_不算名 = {'were', 'was', 'are', 'is', 'of', 'for', 'to', 'in', 'on', 'at', 'from', 'and', 'with'}
_都 = re.compile('\\b(?:all|both|together|combined?|pool(?:ed)?|total)\\b', re.I)
_不是少 = re.compile('\\b(?:more|another|each|every|times|twice|half|per|than)\\b|[%/$]|\\d:\\d')

def _單(名: str) -> str:
    頭 = 名.split(' of ')[0].split()[-1]
    return 詞形.幹(頭) or 頭

def _同(甲: str, 乙: str) -> bool:
    甲, 乙 = (_單(甲), _單(乙))
    return 甲 == 乙 or (len(乙) > 4 and 甲.endswith(乙)) or (len(甲) > 4 and 乙.endswith(甲))

def _數的(後: str, 問物: str) -> str:
    字們 = re.match('\\s*((?:[a-z]+ ?)*)', 後)[1].split()
    if 字們[1:2] == ['of'] and _同(字們[0], 問物):
        return ' '.join(字們[:3])
    return next((' '.join(字們[:n]) for n in range(1, min(4, len(字們) + 1)) if not {*字們[:n]} & _不算名 and _同(字們[n - 1], 問物)), '')

def _分(段: str):
    if not re.search('\\b(?:equally|evenly)\\b', 段):
        return None
    淨 = re.sub('\\s*\\b(?:equally|evenly)\\b', '', 段.rstrip('. '))
    if (m := re.match(f'(?:The )?(?P<數>\\d+) (?P<份>{_名}?) [a-z]+ (?P<前>\\d+ {_名}|.*?) among(?:st)? themselves$', 淨)):
        return (m['前'], m['數'], m['份'])
    if (m := re.match(f'(?P<前>.*?)\\s*\\b{_介} (?:(?:(?:the|his|her|their) )?(?P<數>\\d+)|(?:all (?:of )?)?(?:the|his|her|their)) (?P<份>[a-z]+(?: [a-z]+| of \\d+ [a-z]+)?)$', 淨)):
        return (m['前'], m['數'] or '', m['份'])
    return None

def _問每(問: str):
    if not (m := re.search('(?:[Hh]ow many|number of) (?P<物>[a-z]+(?: of [a-z]+| (?!do|does|did|are|is|were|go|goes|will|per|each|in|on)[a-z]+)*)', 問)):
        return None
    if not (份 := re.search('\\b(?:each|per|every) (?P<份>[a-z]+(?: (?!get|receive|have|carry|take|gets|receives|has|carries|takes|will|did|does|do|now|in|at|hold|contain)[a-z]+)?)', 問)):
        return None
    if re.fullmatch('do|does|did|are|is|were|will|would|should|can|could', m['物'].split()[0]):
        return ('', 份['份'])
    return (m['物'], 份['份'])
_接 = re.compile(', and then |, then |, and |, |; | and (?=[a-z]+ (?:\\w+ )*?(?:the rest|the remain|the other|what (?:was|is|remain)|them\\b|all\\b))|(?<!\\d) and (?=another \\d|[A-Z][a-z]+ [a-z]+ \\d|\\d)')

def _切段(句們: list, 數=re.compile('\\d')) -> list:
    出 = []
    for 句 in 句們:
        起 = 0
        for m in _接.finditer(句):
            if 數.search(句[起:m.start()]):
                出.append(句[起:m.start()])
                起 = m.end()
        出.append(句[起:])
    return [x.strip(' .') for x in 出 if x.strip(' .')]

def _下一層(晚: list, 份: str, 問份: str):
    if len(晚) != 1 or not re.search(f'\\b[Ee]ach (?:of the )?{_單(份)}\\b', 晚[0]):
        return ''
    淨 = re.sub('\\s*\\b(?:equally|evenly)\\b', '', 晚[0])
    m = re.search('\\b(?P<數>\\d+|some|several) (?P<份>[a-z]+(?: [a-z]+)?)$', 淨) or re.match(f'(?P<數>\\d+) (?P<份>[a-z]+) [a-z]+ each {_單(份)}\\b', 淨)
    if not m or not _同(m['份'], 問份) or len(re.findall('\\d+', 淨)) > 1:
        return ''
    if not m['數'].isdigit() or m['數'] == '0':
        raise 分不清(題目沒說(f"沒說有幾個 {m['份']}" if m['數'] != '0' else f"分給 0 個 {m['份']}，沒有人可以分"))
    return m['數']

def _兩層(幾: str, 內: str) -> list:
    return [f'There are {幾} tables', f'Each table has {內} students']

def _認(句們: list, 問物: str, 問份: str):
    段們 = _切段(句們)
    哪 = [i for i, 段 in enumerate(段們) if _分(段)]
    if not 哪:
        return None
    前, 幾, 份 = _分(段們[哪[0]])
    早, 晚 = (段們[:哪[0]], 段們[哪[0] + 1:])
    有們 = [(i, m) for i, 段 in enumerate(早) for m in re.finditer('\\$?\\d+', 段)]
    if len(有們) == 3 and (有們[2][0] == 有們[0][0] or (有們[2][0] == 有們[0][0] + 1 and 有們[2][1].start() == 0)) and 早[有們[0][0]].startswith(有們[0][1][0] + ' ') and (有們[1][0] == 有們[0][0]) and (not _數的(早[有們[0][0]][有們[0][1].end():], 問物)):
        有們 = 有們[1:]
    沒數 = [x for x in 早[有們[0][0] if 有們 else len(早):] if not re.search('\\d', x) and (not _都.search(x))]
    if (層 := re.match('(?P<份>[a-z]+) of (?P<數>\\d+) (?P<裡>[a-z]+)$', 份)):
        if not (直 := re.search('(?P<數>\\d+) (?P<物>.*)$', 前)) or not (物 := _數的(直['物'], 問物)) or 有們 or 晚 or (not 幾) or (not _同(層['裡'], 問份)):
            return None
        return ([*沒數, f"There are {幾} {層['份']}", f"Each {_單(層['份'])} has {層['數']} {層['裡']}", f"The {層['裡']} share {直['數']} {物} equally"], 物, 層['裡'])
    if (直 := re.search(f'(?P<數>\\d+) (?P<物>{_名}?)(?: (?:is|are|was|were) .*)?$', 前)):
        if not 幾 and (not re.search('\\d', ' '.join(晚))) and _同(份, 問份):
            if not re.search(f'\\d (?:[a-z]+ )*?{份.split()[-1]}\\b', ' '.join(早)):
                _要有幾個(幾, 份)
            return ([*早, f"The {份} share {直['數']} {直['物']} equally"], 直['物'], 份)
        直 = {**直.groupdict(), '物': _數的(直['物'], 問物) or 直['物']}
        if 有們 and (not re.search('\\bother \\d+ [a-z ]+$', 前)) or not 幾:
            return None
        if _同(份, 問份) and (not re.search('\\d', ' '.join(晚)) or (len(晚) == 1 and re.search(f'\\b[Ee]ach (?:of the )?{_單(份)}\\b.*\\b(?:equally|evenly)\\b', 晚[0]))):
            return ([*沒數, f"{幾} {份} share {直['數']} {直['物']} equally" if 段們[哪[0]].endswith('themselves') else f"{直['數']} {直['物']} are shared equally among {幾} {份}"], 直['物'], 份)
        if (內 := _下一層(晚, 份, 問份)):
            物 = 'cookies' if ' of ' in 直['物'] else 直['物']
            return ([*沒數, *_兩層(幾, 內), f"The students share {直['數']} {物} equally"], 物, 'students')
        return None
    內 = 幾 and 有們 and _下一層(晚, 份, 問份)
    if not 有們 or (not 內 and (re.search('\\d', ' '.join(晚)) or not _同(份, 問份))):
        return None
    if 有們 and re.search('\\b(?:each|every|per|apiece)\\b', 早[有們[0][0]]):
        return None
    if len(有們) == 2 and (並 := re.search('\\b(\\d+) and \\d+( [a-z ]+)$', 早[有們[0][0]])):
        早[有們[0][0]] = f'{早[有們[0][0]][:並.end(1)]}{並[2]}{早[有們[0][0]][並.end(1):]}'
        有們 = [(有們[0][0], m) for m in re.finditer('\\d+', 早[有們[0][0]])]
    if not (物 := _數的(早[有們[0][0]][有們[0][1].end():], 問物)):
        return None
    總 = 有們[0][1][0]
    if _剩的.search(前[:1].lower() + 前[1:]):
        if any((re.search('(?i)\\b(?:some|several|a few)\\b', x) for x in [*早, 前])):
            raise 分不清(題目沒說(f'沒說先拿走幾個 {物}'))
        少 = []
        for i, m in 有們[1:]:
            後 = 早[i][m.end():].strip()
            if i == 有們[0][0] or _不是少.search(早[i]) or (後 and (not _數的(後, 問物)) and (not re.match('(?:of (?:them|the)|for|on|in|at|to|away|aside|favorites?|(?:[a-z]+ )?ones|(?:him|her|it|them)self|themselves|were|was|are|is|from|by|himself|herself|with|before|during)\\b', 後))):
                return None
            少.append(int(m[0]))
        if not 少:
            return None
        if sum(少) > int(總):
            raise 分不清(題目沒說(f'只有 {總} 個 {物}，拿不出 {sum(少)} 個'))
        if ' of ' in 物:
            return None
        _要有幾個(幾, 份)
        if 內:
            return ([*沒數, f'There were {總} {物}', *(f'{k} {物} were lost' for k in 少), *_兩層(幾, 內), f'The students share the remaining {物} equally'], 物, 'students')
        if 物 == 'dollars':
            return ([*沒數, f'Tom had {總} dollars', *(f'He gave away {k} dollars' for k in 少), f'He split the rest equally among {幾} {份}'], 物, 份)
        return ([*沒數, f'There were {總} {物}', *(f'{k} {物} were lost' for k in 少), f'The remaining {物} were shared equally among {幾} {份}'], 物, 份)
    if len(有們) == 2 and (_都.search(' '.join([*早, 前])) or re.match(f'[Tt]hey\\b|[Tt]he {物}\\b', 前)) and (同 := _兩邊(早, 有們, 物, 段們[哪[0]])):
        if 內:
            return None
        _要有幾個(幾, 份)
        物 = 物 if 早[有們[0][0]].count(f' {物}') + sum((早[j].count(f' {物}') for j in {有們[1][0]} - {有們[0][0]})) > 1 or not re.match('[a-z]', 早[有們[1][0]][有們[1][1].end():].strip()) else 問物
        return ([*沒數, f'There are {同[0]} {物} and {同[1]} {物}', f'The {物} are shared equally among {幾} {份}'], 物, 份)
    return None

def _兩邊(早: list, 有們: list, 物: str, 分: str):
    (i, a), (j, b) = 有們
    if i != j and re.search('\\b(?:his|her|its|he|she|it)\\b', 分, re.I):
        return None
    後 = 早[j][b.end():].strip()
    if 後 and (not _數的(後, 物)):
        return None
    左, 右 = (早[i][:a.start()].split(), 早[j][:b.start()].split())
    if i != j and 右 and (左[-1:] != 右[-1:] or 左 == 右 or 右[0] in ('He', 'She', 'They', 'he', 'she', 'they', 'It', 'it')):
        return None
    return (a[0], b[0])

def _要有幾個(幾: str, 份: str) -> None:
    if not 幾:
        raise 分不清(題目沒說(f'沒說有幾個 {_單(份)}'))
_問給出 = re.compile(f'^How many (?P<物>{_名}?) did (?:[A-Z][a-z]+|he|she|they) (?:give|hand|share|split|pass)(?: away| out)?(?: in total| in all| altogether| to [a-z ]+)?\\?$|^How many (?P<留>{_名}?) (?:does|did) (?:[A-Z][a-z]+|he|she|they) (?:have(?: left| now)?|keep)\\?$')

def _留的以外(句們: list, 問物: str, 問留: bool) -> str:
    段們 = _切段(句們)
    if len(段們) != 3 or not (分 := _分(段們[2])) or (not _剩的.search(分[0])) or (len((數們 := [*re.finditer('\\d+', 段們[0])])) != 1) or (not (物 := _數的(段們[0][數們[0].end():], 問物))):
        return ''
    if not (m := re.match('(?:(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey) )?(?:kept|keeps) (?P<數>\\d+)(?: for (?:himself|herself|themselves))?$', 段們[1])) or not (誰 := re.match('[A-Z][a-z]+\\b', 段們[0])):
        return ''
    分句 = f' There are {分[1]} {分[2]}.' if 分[1] else ''
    return f"{段們[0]}. {誰[0]} kept {m['數']} {物} and gave away the rest.{分句} " + (f'How many {物} does {誰[0]} have now?' if 問留 else f'How many {物} did {誰[0]} give away?')

def _數字(題: str) -> str:
    from 英文拆接 import 大數字
    題 = re.sub('\\$(\\d+)\\b(?![.,]\\d)', '\\1 dollars', 大數字(題))
    return re.sub('(?<!-)\\b[A-Za-z]+\\b(?!-| (?:hundred|thousand|of\\b))', lambda m: str(n) if 2 <= (n := 數詞.個.get(m[0].lower(), 0)) <= 9 else m[0], 題)
_一份 = re.compile('\\b(?P<份>(?:an?|one|\\d) (?:third|quarter|fourth|fifth|sixth|seventh|eighth|ninth|tenth)s?|(?:one )?half|\\d+/\\d+|\\d+(?:\\.\\d+)?%)(?: of (?:them|(?:the|his|her|their) (?P<物>[a-z]+(?: [a-z]+)?)))?(?P<後>(?: (?:for|to|on|in|at|away|aside|with) [a-z ]+)?)$', re.I)

def _先拿一份(題: str) -> str:
    import 接基本行
    import 文法部件
    import 螺旋語 as 語
    *句們, 問 = 題文正規.切句(_數字(題))
    段們, 要 = (_切段(句們, re.compile(f'\\d|{_一份.pattern}', re.I)), _問每(問))
    段們[2:] = [re.sub(' with (?=\\d+ )', ' among ', x) for x in 段們[2:]]
    if len(段們) != 3 or not 要 or re.search('\\d', 問) or (not (分 := _分(段們[2]))) or (not 分[1]) or (not _剩的.search(分[0])) or (not (_同(分[2], 要[1]) or (分[2] == 'people' and '人' in 文法部件.型別(_單(要[1]))))):
        return ''
    數們, 一 = ([*re.finditer('\\$?\\d+', 段們[0])], _一份.search(段們[1]))
    if len(數們) != 1 or not 一 or _不是少.search(段們[0]) or _不是少.search((旁 := (段們[1][:一.start()] + 一['後']))) or re.search('\\brest\\b|\\d', 旁):
        return ''
    物 = _數的(段們[0][數們[0].end():], 要[0])
    if not 物 or ' of ' in 物 or 物 == 'dollars' or (一['物'] and (not _同(一['物'], 物))) or any((d['類'] in ('拿到', '用錢換進來', '做出') for d in 語.取欄(接基本行.基本行(段們[1] + '.'), '類'))):
        return ''
    return f"There were {數們[0][0]} {物}. {一['份'][0].upper()}{一['份'][1:]} of the {物} were lost. The remaining {物} were shared equally among {分[1]} {分[2]}. How many {物} does each {_單(要[1] if 分[2] == 'people' else 分[2])} get?"

def 照題(題: str) -> str:
    if re.search('\\b(?:equally|evenly)\\b', 題) and (好 := _先拿一份(題)):
        return 好
    if not re.search('\\b(?:equally|evenly)\\b', 題) or re.search('\\d[/.]\\d|%|\\b(?:half|third|quarter|twice|if)\\b|\\b(?:an?|one|two|three|four|five|six|seven|eight|nine) (?:fourth|fifth|sixth|seventh|eighth|ninth|tenth)s?\\b', 題, re.I):
        return 題
    *句們, 問 = 題文正規.切句(_數字(題))
    if (m := _問給出.search(問)):
        return _留的以外(句們, m['物'] or m['留'], bool(m['留'])) or 題
    if not 句們 or re.search('\\d', 問) or (not (要 := _問每(問))):
        return 題
    if (好 := (_認(句們, 要[0], 要[1]) or (' ' in 要[1] and _認(句們, 要[0], 要[1].split()[0])))):
        行, 物, 份 = 好
        import 大類小類
        import 數詞
        if 要[0] and (組 := 數詞.單位的字(物)) and (組[0] == 0) and (not 數詞.單位的字(要[0])):
            內容 = 物[len(組[1]):].strip().removeprefix('of ')
            if 內容 and _同(內容, 要[0]):
                物 = 內容
        if 要[0] and (not _同(物, 要[0])) and (not 大類小類.屬於(_單(物), _單(要[0]))) and (not 大類小類.屬於(_單(要[0]), _單(物))):
            import 文法部件
            問的 = _單(要[0])
            if 文法部件.型別(問的) and 問的 not in ('piece', 'object', 'thing', 'item', 'unit') and (not re.search(f'(?i)\\b{re.escape(問的)}', ' '.join(句們))):
                raise 分不清(題目沒說(f'分的是 {物}，沒提到 {要[0]}'))
            return 題
        return ' '.join((f'{x[0].upper()}{x[1:]}.' for x in 行)) + f' How many {物} does each {_單(份)} get?'
    return 題
