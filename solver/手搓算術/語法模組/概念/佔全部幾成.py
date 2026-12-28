# -*- coding: utf-8 -*-
import re
import 英文拆接
import 詞形
import 題文正規
_問 = re.compile('(?i)^what (?P<種>fraction|part|percent|percentage) of (?P<冠>the |his |her |their |its |all the |all )?(?P<原>original |starting |initial )?(?P<物>[a-z-]+) (?P<後>[^?]+)\\?$')
_不拆 = re.compile('(?i)\\b(?:remaining|rest|other|each|every|total|than|more|not|next|same|and|or)\\b')

def _裡面的(物: str, 冠: str, 身: str) -> tuple:
    if (m := re.search(f'(?i)\\b(?P<前>(?:an?|the|one|his|her|their|its) (?:[a-z]+ )?{物}) (?:is|was|has been|had been) (?:cut|divided|sliced|split) into (?P<數>\\d+|[a-z]+) (?:equal |identical |even |same-size )?(?P<片>[a-z]+)(?=[.,])', 身)):
        return (m['片'], f"{身[:m.start()]}There were {m['數']} {m['片']}{身[m.end():]}")
    if (m := re.search(f'(?i)\\b(?:an?|the|one|his|her|their|its) (?:[a-z]+ )?{物} (?:has|had|contains|contained) (?:\\d+|[a-z]+) (?P<片>[a-z]+)(?=[.,])', 身)):
        return (m['片'], 身)
    if re.search(f'(?i)\\b(?:an?|the|one|his|her|their|its) (?:[a-z]+ )?{物} (?:has|had|contains|contained|of) (?:\\d+|[a-z]+) boys and (?:\\d+|[a-z]+) girls\\b', 身):
        return ('children', 身)
    if (m := re.search(f'(?i)\\b\\d[\\d.,]* (?P<單>[a-z]+) of {物}\\b', 身)):
        return (f"{m['單']} of {物}", 身)
    return ()

def _好幾個(物: str, 問: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    return any((d['原字'].lower() == 物.split()[-1].lower() and d['單複'] == '多' for d in 語.取欄(接基本行.基本行(問), '詞')))

def _一路(身: str, 物: str) -> list:
    句們 = 題文正規.切句(身)
    return [f"{' '.join(句們[:k])} How many {物} are there now?" for k in range(1, len(句們) + 1)]

def _有了又(身: str) -> str:

    def 換(m):
        return f"{m['誰']} {m['有']} {m['幾']}. {('The ' if m['冠'] else '')}{m['名']} {m['做']}" if 詞形.動詞原形(m['做'].split()[0]) else m[0]
    return re.sub('(?:^|(?<=[.] ))(?P<誰>(?P<冠>An? |The )?(?P<名>[A-Za-z]+)) (?P<有>has|had) (?P<幾>\\d+ [a-z]+(?: [a-z]+)?),? and (?P<做>(?!has\\b|had\\b)[a-z]+(?:s|ed|ld|ve|st)\\b[^.]*\\.)', 換, 身)

def 拆問(題: str) -> tuple:
    *身們, 問 = 題文正規.切句(英文拆接.大數字(題.strip())) or ['']
    身, m = (_有了又(' '.join(身們)), _問.match(問))
    if not 身 or not m or _不拆.search(問):
        return ()
    物, 後 = (m['物'], m['後'])
    if ' ' in 後 and re.search(f'(?i)\\b\\d+ {物} {後.split()[0]}\\b', 身):
        物, 後 = (f'{物} {後.split()[0]}', 後.split(' ', 1)[1])
    倍 = 100 if m['種'].lower().startswith('percent') else 1
    if 物 == 'money':
        句們 = 題文正規.切句(身)
        誰 = re.match('(?:did|does|do|has|have) ((?:the )?[A-Za-z]+) ', 後)
        主人 = {x for x in re.findall('\\b([A-Z][a-z]+) (?:has|had|gets|got|earns|earned)\\b', 身)} - {'He', 'She', 'They'}
        if not 誰 and re.match('(?:is|was) left$', 後) and (len(主人) == 1):
            名 = 主人.pop()
            return (f'{身} How much money {後}?', f'{身} How much money did {名} have at first?', [], 倍, True)
        return (f'{身} How much money {後}?', f'{身} How much money did {誰[1]} have at first?', [f"{' '.join(句們[:k])} How much money does {誰[1]} have now?" for k in range(1, len(句們) + 1)], 倍, False) if 誰 else ()
    清楚 = bool(m['原']) or bool(re.search('\\b(?:left|remain|remains|remaining)$', 後))
    if not _好幾個(物, 問):
        清楚 = True
        if not (換 := _裡面的(物, m['冠'] or '', 身)):
            return ()
        物, 身 = 換
        後 = re.sub('^(?:is|was)\\b', lambda k: 'are' if k[0] == 'is' else 'were', 後)
        頭 = 後.split()[0]
        if 頭.endswith('s') and 頭 not in ('was', 'does', 'has', 'is') and (原 := 詞形.動詞原形(頭)):
            後 = 原 + 後[len(頭):]
        elif 頭 == 'has':
            後 = 'have' + 後[3:]
    if 後.split()[0] in ('did', 'does', 'do') and re.search('\\b(?:have|own|be)\\b(?! left)', 後):
        return ()
    if (種 := re.fullmatch('(?:is|are|was|were) (?P<它>[a-z]+)', 後)) and re.search(f"\\b\\d+ {種['它']}\\b", 身) and 種['它'].endswith('s'):
        return (f"{身} How many {種['它']} were there at first?", f'{身} How many {物} were there at first?', [] if m['原'] else _一路(身, 物), 倍, 清楚)
    if (段 := re.search(' (?:in|on|during) (?:the )?(?:[a-z]+|[A-Z][a-z]+day|[A-Z][a-z]+)$', 後)) and 後.split()[0] in ('did', 'were', 'was') and (len(re.findall(f'\\b\\d+ {物}\\b', 身)) > 1) and re.search(f'{re.escape(段[0])}\\b', 身):
        全 = f'{身} How many {物} {後[:段.start()]} in total?'
        return (f'{身} How many {物} {後}?', 全, [], 倍, True)
    return (f'{身} How many {物} {後}?', f'{身} How many {物} were there at first?', [] if m['原'] else _一路(身, 物), 倍, 清楚)
