# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 單位換算
import 文法部件
import 詞形
from 基本.查 import 動作類, 字式, 字的用處
_每 = 字式('每一個')
_介 = '(?:in|on|at|inside|for|to|during|before|after|around|near|by|from|onto|into|along|toward|towards|outside|under|over|as|while|with|beyond)'
_講多少 = ('一半', '其餘', '又一份', '全部', '比多少', '每一個', '沒說幾個', '沒有', '合起來', '倍數')

def _幹(w: str) -> str:
    w = w.lower()
    return 詞形.動詞原形(w) or 詞形.單(w)

def _數(w: str) -> bool:
    import 數
    return bool(re.search('\\d', w)) or 數.取值(w, 相對=True) is not None

def 是一隊(w: str) -> bool:
    return w == 'group' or '一群人' in 文法部件.型別(w)

def _不改數(動: str) -> bool:
    return 動作類(詞形.動詞原形(動.lower()) or 動.lower()) in ('放', '做', '有')

@lru_cache(1)
def _保管的字() -> set:
    import 載入
    return {w for x in 載入.表('常識/地方的服務.json')['地方'].values() if not x['在身上'] for w in x['叫'] if ' ' not in w}

def 可拿(段: str, 別處: str, 只看末=False) -> bool:
    from . import 能丟嗎
    段 = re.sub('\\b[A-Z][a-z]+ \\d+\\b', 'Group', 段)
    段 = re.sub('\\banother (?P<物>[a-z]+)', lambda m: m[0] if _幹(m['物']) in {_幹(w) for w in re.findall('[A-Za-z]+', 別處)} else m['物'], 段)
    字 = re.findall("[A-Za-z']+", 段)
    if not 字 or any((_數(w) for w in re.findall("[\\w']+", 段))) or any(({*字的用處(w.lower())} & {*_講多少} for w in 字)) or any((類 == '講多少' for _, 類 in 能丟嗎.哪幾個(段, []))):
        return False
    from 事實_率 import 哪天的字
    if 哪天的字() & {w.lower() for w in 字} and 哪天的字() & {w.lower() for w in re.findall('[A-Za-z]+', 別處)}:
        return False
    if {w.lower() for w in 字} & {'own'} and all((_保管的字() & {w.lower() for w in re.findall('[A-Za-z]+', 文)} for 文 in (段, 別處))):
        return False
    別 = {_幹(w) for w in re.findall('[A-Za-z]+', 別處)}
    字 = 字[-1:] if 只看末 else 字
    return not any((len(w) > 2 and w.lower() not in ('the', 'for', 'and', 'his', 'her', 'its', 'their', 'that', 'with', 'from', 'into', 'during', 'before', 'after', 'inside') and (_幹(w) in 別) for w in 字))
_一起多久 = re.compile(f"(?i)they (?:all )?[a-z]+(?: together)? for [\\w-]+ (?:{'|'.join(單位換算.時間單位())})s?\\.$")

def _一開始和放(句: str) -> list:
    m = re.match(f'(?P<誰>[A-Z][a-z]*) (?P<前>started with .+?) and (?P<動>[a-z]+) (?P<後>(?P<幾>[\\w-]+) .+\\b(?:{_每}) .+)$', 句)
    return [f"{m['誰']} {m['前']}.", f"{m['誰']} {m['動']} {m['後']}"] if m and _數(m['幾']) and 詞形.動詞原形(m['動']) and any((_數(w) for w in m['前'].split())) else []

def 分句(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    m = re.match('(?P<前>.*?)(?:, (?:and|yet|but|until)|;)(?: then| later)? (?P<後>[^;]+)\\.$', 句)
    if (兩 := _一開始和放(句)):
        return 兩
    if m and _一起多久.match(m['後'] + '.') and re.search(f'(?i)\\b(?:{_每})\\b', m['前']):
        return [m['前'] + '.', m['後'][0].upper() + m['後'][1:] + '.']
    if not m or not re.search(f'(?i)\\b(?:{_每})\\b', m['前']) or (not re.search(f'(?i)\\b(?:{_每})\\b', m['後'])) or (not all((any((_數(w) for w in m[k].split())) for k in ('前', '後')))):
        return [句]
    後 = m['後'][0].upper() + m['後'][1:] + '.'
    底 = 接基本行.基本行(後)
    if not any((r['角色'] == '主' and r['誰'] != '空' or r['依據'] == '被動的主詞' for r in 語.取欄(底, '角'))):
        return [句]
    return [m['前'] + '.', 後]

def 瘦(句: str, 別處: str) -> tuple:
    掉, 新 = ([], 句)

    def 拿(起, 迄):
        nonlocal 新
        掉.append(新[起:迄].strip(' ,—–-'))
        新 = (新[:起].rstrip(' ,—–') + ' ' + 新[迄:].lstrip(' ,—–')).strip()
        新 = re.sub(' ([.,])', '\\1', 新[:1].upper() + 新[1:])
    if (m := re.search(' ?[—–] ?(?P<名>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) ?[—–] ?', 新)):
        名們 = re.findall('[A-Z][a-z]+', m['名'])
        數 = next((w for w in re.findall('[\\w-]+', 新[:m.start()]) if _數(w)), '')
        if _值(數) == len(名們) and (not any((re.search(f'\\b{w}\\b', 別處) for w in 名們))):
            拿(m.start(), m.end())
    if (m := re.match('(?P<名>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) ?[—–] ?(?:all |the )?(?P<群>\\w+ [a-z]+)[^—–]*[—–] ?', 新)) and _值(m['群'].split()[0]) == len((名 := re.findall('[A-Z][a-z]+', m['名']))) and (not any((re.search(f'\\b{w}\\b', 別處) for w in 名))):
        掉.append(m['名'])
        新 = f"{m['群']} {新[m.end():]}"
    if (m := re.match('In [A-Z][a-z]+ \\d+, (?=\\S)', 新)) and (not re.search('\\b[A-Z][a-z]+ \\d+\\b', 別處)):
        拿(0, m.end())
    if (m := re.match('(?i)[\\w-]+ (?P<時>[a-z]+) later, (?=\\S)', 新)) and '時間' in 文法部件.型別(m['時']) and (not any(('時間' in 文法部件.型別(w) for w in re.findall('[a-z]{3,}', 別處)))):
        拿(0, m.end())
    if (m := re.match(f'(?i)(?P<頭>{_介} [^,]+), (?=\\S)', 新)):
        if 可拿(m['頭'], 別處, True):
            拿(0, m.end())
    if (m := re.match(f'(?i)(?P<頭>{_介} (?:the|an?|his|her|their) [a-z ]+?) (?=(?:{_每}) [a-z])', 新)):
        if 可拿(m['頭'], 別處, True):
            拿(0, m.end())
    if (m := re.match(f'(?:In|On|Inside|At) (?P<每>(?:{_每}) (?:of (?:the )?[\\w-]+ )?[a-z]+(?: [a-z]+)?) (?P<是>is|are|was|were) (?P<物>(?P<幾>[\\w-]+) [^,]+)\\.$', 新)):
        if _數(m['幾']):
            新 = f"{m['每'][0].upper()}{m['每'][1:]} {('has' if m['是'] in ('is', 'are') else 'had')} {m['物']}."
    新 = re.sub('(?<=[a-z]) inside(?=\\.$)', '', 新) if re.search('\\b(?:has|have|had)\\b', 新) else 新
    if (m := re.match('(?P<幾>[\\w-]+) (?P<名>[a-z]+(?: [a-z]+)?) (?P<是>are|were) each (?=[a-z]+)', 新)):
        if _數(m['幾']):
            新 = f"Each of {m['幾'].lower()} {m['名']} {('is' if m['是'] == 'are' else 'was')} {新[m.end():]}"
    if (m := re.search(' and (?P<動>[a-z]+) (?:them|it) (?P<後>[^,.;]*)\\.$', 新)) and _不改數(m['動']) and (not any((_數(w) for w in m['後'].split()))):
        拿(m.start(), len(新) - 1)
    新 = re.sub('^(?:A|The) ([a-z]+) of (?=([\\w-]+) [a-z]+ each\\b)', lambda m: '' if 是一隊(m[1]) and _數(m[2]) else m[0], 新)
    新 = re.sub('^Every one of (?=\\w+ )', 'Each of ', 新)
    if (m := re.search(' (?P<頭>an?(?: [a-z]+)? (?P<箱>[a-z]+) (?:of|holding|containing)) (?P<幾>[\\w-]+) (?=[a-z])', 新)) and _數(m['幾']) and re.search(f'(?i)\\b(?:{_每})\\b', 新[:m.start()]) and ('容器' in 文法部件.型別(m['箱'])) and 可拿(m['箱'], 別處):
        拿(m.start('頭'), m.end('頭'))
    if (m := re.match('[A-Z][^,.]*? (?P<動>[a-z]+) that (?=[\\w-]+ [a-z]+)', 新)) and _只是知道(m['動']) and (not any((_數(w) for w in m[0].split()))) and _數(新[m.end():].split()[0]):
        拿(0, m.end())
    if (m := re.search(f' (?P<買>[a-z]+) (?P<物>[\\w-]+ [a-z ]+?) to (?P<放>[a-z]+) (?P<介>in|into|inside|on|onto) (?=(?:{_每}) [a-z]+\\.$)', 新)) and _數(m['物'].split()[0]) and (動作類(詞形.動詞原形(m['買']) or '') in ('用錢換進來', '拿到')) and (m['介'] in ('into', 'onto') or 動作類(m['放']) in ('放', '移動')):
        新 = f"{新[:m.start()]} put {m['物']} {m['介']} {新[m.end():]}"
    新 = re.sub(f'(?<=[a-z]) (?:he|she|they|we|I) [a-z]+(?=\\.$)', '', 新) if re.search(f'\\b(?:{_每}) of (?:the |his |her |their )?[\\w-]+ [a-z ]+? (?:he|she|they|we|I) [a-z]+\\.$', 新) else 新
    if (m := re.match('(?P<群>(?P<幾>[\\w-]+) [a-z]+(?: [a-z]+)?) (?P<是>are|were) (?P<裝>[a-z]+) with (?P<物>(?P<數>[\\w-]+) [a-z ]+?) apiece\\.$', 新)):
        if _數(m['幾']) and _數(m['數']):
            新 = f"{m['群']} each {('have' if m['是'] == 'are' else 'had')} {m['物']}."
    if (m := re.match('[\\w-]+ (?P<箱>[a-z]+)(?P<裡> of (?:[a-z]+ ){1,3}?)(?=each\\b)', 新)) and '容器' in 文法部件.型別(詞形.單(m['箱'])) and 可拿(m['裡'], 別處):
        拿(m.start('裡'), m.end('裡'))
    新 = 壞了(新)
    if (m := re.search(f'^(?:Each of (?:the )?)?[\\w-]+ (?:[a-z]+ ){{1,3}}?(?P<在>{_介} (?:an?|the|their) [a-z ]+?) (?=(?:are |were )?each\\b|(?:has|have|had|holds?|held|contains?|contained) )', 新)):
        if 可拿(m['在'], 別處):
            拿(m.start('在'), m.end('在'))
    數位 = [m.end() for m in re.finditer('[\\w-]+', 新) if _數(m[0])]
    if 數位 and (m := re.search(f"^(?: [a-z'-]+){{1,4}}?(?: (?:out of|off|from|into|to|in|on|of) (?:{_每}) [a-z]+)?(?P<尾> {_介} [^.]+)\\.$", 新[數位[-1]:])):
        if 可拿(m['尾'], 別處):
            掉.append(m['尾'].strip())
            新 = 新[:數位[-1] + m.start('尾')] + '.'
            if (做 := re.search('(?<=[a-z]) (?P<做>[a-z]+ing)\\.$', 新[數位[-1]:])) and re.fullmatch('(?: [a-z]+){2,4}\\.', 新[數位[-1]:]) and 可拿(做['做'], 別處):
                掉.append(做['做'])
                新 = 新[:數位[-1] + 做.start()] + '.'
    return (新, 掉)

def _值(字: str):
    import 數
    return 數.取值(字)

def 照題(題: str) -> tuple:
    import 題文正規
    from . import 一句講幾件
    原題, 題 = (題, 一季(題))
    題 = re.sub('(?<=\\w); how (?=many |much )', '. How ', 題)
    題 = re.sub(f'^If (?P<每>(?:{_每}) [^,?]+), how (?=many |much )', lambda m: m['每'][0].upper() + m['每'][1:] + '. How ', 題)
    題 = re.sub(f'(?<=\\. )Then (?=(?:[\\w-]+ [a-z]+ )?(?:{_每})\\b)', '', 題)
    題 = re.sub(f'^From an? (?:supply|stock|pile|collection) of (?P<物>[\\w-]+ [a-z]+), (?P<誰>an?|the) (?P<人>[a-z]+) (?=[^.]*\\b(?:{_每})\\b)', 'The \\g<人> has \\g<物>. The \\g<人> ', 題)
    題 = re.sub(', leaving how (?P<多>many|much) (?P<物>[^?.,]+?)(?P<共> in total| altogether| in all)?\\?$', '. How \\g<多> \\g<物> are left\\g<共>?', 題)
    題 = 每人那句先說(題)
    *身, 問 = 題文正規.切句(題) or ['']
    if not re.search(f'(?i)\\b(?:{_每}|equally|evenly)\\b', ' '.join(身)):
        return (原題, [])
    if __import__('概念.行成事實_流進流出', fromlist=['x']).還有一條沒說多快([*身, 問]):
        return (原題, [])
    問 = _問裡的箱(re.sub('\\bacross (?:all )?(?:the )?(?=(?:[\\w-]+ )?[a-z]+s\\?$)', 'in the ', 問), 身)
    身 = [y for s in 身 for x in [str(a) for a, *_ in 一句講幾件.照句(s)] or [s] for y in 每樣各說(x)]
    身 = [y for i, s in enumerate(身) for y in 每排幾個(s, 身[:i] + 身[i + 1:])]
    身 = 只留場面後面(身)
    身 = [幾個名字(s, ' '.join(身[:i] + 身[i + 1:] + [問])) for i, s in enumerate(身)]
    身 = [大家在做(s, ' '.join(身[:i] + 身[i + 1:] + [問])) for i, s in enumerate(身)]
    身 = [s for s in 身 if not _問裡又說一次(s, 問)] or 身
    分 = [y for s in 身 for y in 分句(s)]
    出, 掉 = ([], [])
    for i, 句 in enumerate(分):
        別處 = ' '.join(分[:i] + 分[i + 1:] + [問])
        短, 段們 = 瘦(句, 別處) if any((_數(w) for w in re.findall('[\\w-]+', 句))) else (句, [])
        出.append(短)
        掉 += 段們
    新 = _裝的那種(' '.join([*出, 問]))
    return (新, 掉) if 新 != 原題 else (原題, [])

def _只是知道(動: str) -> bool:
    from 詞網帳 import wn
    return any((x.lexname() in ('verb.perception', 'verb.cognition') for x in wn.synsets(詞形.動詞原形(動) or 動, 'v')[:3]))

@lru_cache(None)
def _好壞字() -> tuple:
    夾 = Path(__file__).parent
    return ({*json.loads((夾 / '一進一出.json').read_text(encoding='utf-8'))['壞了還在']}, json.loads((夾 / '每份先加減.json').read_text(encoding='utf-8'))['剩'])

def 是壞態(字: str) -> bool:
    壞, _ = _好壞字()
    return 字.lower() in 壞 or 字.lower() == 'dead'

def 說好壞(字: str) -> bool:
    壞, 好 = _好壞字()
    return 字.lower() in 壞 or (bool(字) and bool(re.fullmatch(好, 字.lower())))

def 會壞(物: str, 原: str) -> bool:
    if not 原 or 原 in ('have', 'be') or '人' in 文法部件.型別(詞形.單(物)):
        return False
    from 詞網帳 import wn
    return any(map(說好壞, (詞形.動詞變化(原).get('分') or '', 詞形.動詞變化(原).get('過') or ''))) or any((h.name() == 'break.v.02' for x in wn.synsets(原, 'v')[:4] for 路 in x.hypernym_paths() for h in 路))

def 壞了(句: str) -> str:
    m = re.match(f'(?P<頭>(?P<幾>[\\w-]+) (?P<物>[a-z]+)(?P<在> {_介} (?:(?:{_每})|the) [a-z]+)?) (?P<助>have |had )?(?P<動>[a-z]+)(?P<尾> [^,\\d]+)?\\.$', 句)
    if not m or not _數(m['幾']) or (not (原 := 詞形.動詞原形(m['動']))) or (m['尾'] and (not re.match(f' {_介} ', m['尾']))):
        return 句
    if not 會壞(m['物'], 原):
        return 句
    return f"{m['頭']} are broken."

def 大家在做(句: str, 別處: str) -> str:
    m = re.match(f'(?P<幾>[\\w-]+) (?P<群>[a-z]+(?: [a-z]+)?) (?:are|were) (?P<在>[a-z]+(?:ing|ed)\\b[^,]*), and (?:{_每}) (?P<個>[a-z]+) (?P<動>[a-z]+) (?P<後>.+)$', 句)
    if not m or not _數(m['幾']) or any((_數(w) for w in m['在'].split())):
        return 句
    群, 個 = (詞形.單(m['群'].split()[-1]), m['個'])
    人們 = {詞形.單(w) for w in re.findall('[a-z]+', 別處) if '人' in 文法部件.型別(詞形.單(w))}
    if 群 != 個 and (not ('人' in 文法部件.型別(群) and '人' in 文法部件.型別(個) and (人們 <= {群, 個}))):
        return 句
    原, 後 = (詞形.動詞原形(m['動']), m['後'])
    if (物 := re.match('(?P<幾>[\\w-]+) (?P<物>[a-z]+)\\b', 後)) and _數(物['幾']) and (全 := re.search(f"\\b(?P<樣>[a-z]+) {物['物']}\\b", m['在'])) and (not 字的用處(全['樣'])) and (全['樣'] != m['在'].split()[0]):
        後 = f"{物['幾']} {全['樣']} {後[物.start('物'):]}"
    return f"{m['幾']} {m['群']} each {(原 if 詞形.動詞變化(原 or '').get('三') == m['動'] else m['動'])} {後}" if 原 else 句

def _問裡又說一次(句: str, 問: str) -> bool:
    數們 = [m for m in re.finditer('(?P<幾>\\d+) (?P<物>[a-z]+)', 句)]
    return len(數們) == 1 == sum((_數(w) for w in re.findall('[\\w-]+', 句))) and bool(re.search(f"\\ball {數們[0]['幾']} {數們[0]['物']}\\b", 問)) and any((詞形.動詞原形(w) in ('need', 'require', 'have') or 動作類(詞形.動詞原形(w) or w) == '有' for w in 句[:數們[0].start()].split()[-1:]))

def 每人那句先說(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.match(f'(?:(?:Over|In|During) (?P<久>[\\w-]+ [a-z]+), )?[Hh]ow many (?P<物>[a-z]+(?: [a-z]+)?) (?P<助>will|can|do|would) (?P<幾>[\\w-]+) (?P<群>[a-z]+) (?P<動>[a-z]+)(?P<共> altogether| in total| in all)? if (?:{_每}) (?P<個>[a-z]+) (?P<動二>[a-z]+) (?P<後>[^,?]+)\\?$', 問)
    if not m or 身 or (not _數(m['幾'])) or (詞形.單(m['群']) != m['個']) or (not (原 := 詞形.動詞原形(m['動二']))):
        return 題
    全, 短 = (m['物'], m['物'].split()[-1])
    後 = re.sub(f'^([\\w-]+) {短}\\b', f'\\1 {全}', m['後']) if ' ' in 全 else m['後']
    return f"{m['幾'][0].upper()}{m['幾'][1:]} {m['群']} each {原} {後}. How many {m['物']} {m['助']} the {m['群']} {m['動']}{m['共'] or ''}{(' in ' + m['久'] if m['久'] else '')}?"

def 每樣各說(句: str) -> list:
    m = re.match('(?:[A-Z][a-z]* [a-z ]+, )?[Tt]here (?P<是>are|were) (?P<們>.+)\\.$', 句)
    段 = re.split(', and |, ', m['們']) if m else []
    if len(段) < 2 or not all((re.match('[\\w-]+ [a-z]', x) and _數(x.split()[0]) for x in 段)) or (not any((re.search(f' in (?:{_每}) ', x) for x in 段))):
        return [句]
    去 = re.compile('^([\\w-]+) total ')
    return [f"There {m['是']} {去.sub(lambda k: k[1] + ' ', x)}." for x in 段]

def 每排幾個(句: str, 別句: list) -> list:
    m = re.match(f'(?P<前>.*?\\b(?P<幾>[\\w-]+) (?:identical |equal )?(?P<群>[a-z]+)) (?:of|with) (?P<裝>(?P<數>[\\w-]+) [a-z]+(?: [a-z]+)?)(?P<尾> (?:in|on) (?:{_每})(?: [a-z]+)?)?\\.$', 句)
    if not m or not (_數(m['幾']) and _數(m['數'])) or (not any((re.search(f"(?i)\\b(?:{_每}) (?:of the )?{re.escape(詞形.單(m['群']))}\\b", s) for s in 別句))):
        return [句]
    物 = 詞形.單(m['裝'].split()[-1])
    if any(((其中 := re.match(f'(?P<幾>[\\w-]+) (?P<物>[a-z]+) {_介} (?:{_每}) [a-z]+ ', s)) and _數(其中['幾']) and (詞形.單(其中['物']) == 物) for s in 別句)):
        return [句]
    return [m['前'] + '.', f"Each {詞形.單(m['群'])} has {m['裝']}."]

def 只留場面後面(身: list) -> list:
    沒數 = lambda s: not any((_數(w) for w in re.findall('[\\w-]+', s))) and (not any(({*字的用處(w)} & {*_講多少} for w in re.findall('[a-z]+', s))))
    起 = next((i for i, s in enumerate(身) if re.match('[A-Z][a-z]* (?:[a-z]+ )?started (?:out )?with (?=\\d|[a-z]+ )', s) and (not 沒數(s))), 0)
    return [s for i, s in enumerate(身) if not (沒數(s) and (i < 起 or ((m := re.search('\\b(?:am|is|are|was|were) (?P<動>[a-z]+ing) (?:how|why|about)\\b', s)) and _只是知道(m['動']))))] or 身

def 幾個名字(句: str, 別處: str) -> str:
    m = re.match('(?P<名>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?=each )', 句)
    名們 = re.findall('[A-Z][a-z]+', m['名']) if m else []
    群 = re.search('\\b(?:the|all) (?P<幾>[\\w-]+) (?P<群>[a-z]+)\\b', 別處)
    if not 名們 or not 群 or _值(群['幾']) != len(名們) or ('人' not in 文法部件.型別(詞形.單(群['群']))) or any((re.search(f'\\b{w}\\b', 別處) for w in 名們)):
        return 句
    return f"{群['幾'][0].upper()}{群['幾'][1:]} {群['群']} {句[m.end():]}"

def _裝的那種(題: str) -> str:
    for m in re.finditer('\\b(?:of|each|every) (?P<樣>[a-z]+) (?P<物>[a-z]+)\\b', 題):
        物 = 詞形.單(m['物'])
        們 = re.findall(f'(?:\\b([\\w-]+) )?\\b({re.escape(物)}(?:e?s)?)\\b', 題)
        樣們 = {前 for 前, _ in 們 if 前 and 前 not in ('of', 'the', 'a', 'an', 'each', 'every', 'many', 'more', 'all', 'these', 'those') and (not _數(前)) and (not {*字的用處(前)} & {*_講多少})}
        if len(們) > 1 and 樣們 == {m['樣']} and (們[0][0] == m['樣']) and any((前 != m['樣'] for 前, _ in 們)) and (not 說好壞(m['樣'])) and (名 := 文法部件.型別(物)) and ('時間' not in 名):
            題 = re.sub(f"\\b{m['樣']} (?={re.escape(物)}(?:e?s)?\\b)", '', 題)
    return 題

def _問裡的箱(問: str, 身: list) -> str:
    if not (m := re.search(' (?:in|inside|on) (?:the|all the|those) (?:[a-z]+ )?(?P<箱>(?!altogether|all\\b|total\\b)[a-z]+?)s?(?P<共> altogether| in all| in total)?\\?$', 問)):
        return 問
    們 = [s for s in 身 if re.search(f"\\ban?(?: [a-z]+)? {m['箱']} (?:of|holding|containing) ", s)]
    return 問[:m.start()] + (m['共'] or '') + '?' if len(們) == 1 and len(re.findall(f"\\b{m['箱']}s?\\b", ' '.join(身))) == 1 else 問

def 一季(題: str) -> str:
    季 = re.compile(f'(?i)\\b(?P<每>(?:{_每})) quarter\\b(?! of\\b)')
    return 季.sub('\\g<每> 3 months', 題).replace('each 3 months', 'every 3 months') if 季.search(題) and len(季.findall(題)) == len(re.findall('(?i)\\bquarters?\\b', 題)) else 題
