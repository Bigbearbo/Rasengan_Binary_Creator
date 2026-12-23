# -*- coding: utf-8 -*-
import re
_問頭 = '(?:how|what|when|who|which|at what|after how|in how|for how|calculate|find|determine)'
_大問頭 = '(?:' + '|'.join((x[0].upper() + x[1:] + '|' + x for x in _問頭[3:-1].split('|'))) + ')'
_主 = "(?:(?:an?|the|two|three|\\d+|his|her|its|their) (?:[a-z]+ )?[a-z]+(?:'s [a-z]+)?|[A-Z][a-z]+|they|it|he|she)"
_代 = {'they', 'it', 'he', 'she'}
_數 = '\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|half|quarter|third|twice|an hour|every|each)\\b'
_尾動 = {'hold', 'contain', 'have', 'cover', 'need', 'take', 'weigh', 'cost'}
_長 = '(?:kilomet(?:er|re)s?|centimet(?:er|re)s?|millimet(?:er|re)s?|met(?:er|re)s?|km|cm|mm|m|inch(?:es)?|feet|foot|ft|yards?)'
_小字 = {'up', 'out', 'in', 'on', 'off', 'away', 'down', 'over', 'now', 'to', 'for', 'at', 'by', 'after', 'before'}
_虛 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'to', 'on', 'in', 'at', 'from', 'of', 'he', 'she', 'it', 'they', 'then', 'and', 'had', 'have', 'has', 'more'}
_分 = {'measuring': 'measures', 'containing': 'contains', 'holding': 'holds', 'weighing': 'weighs', 'costing': 'costs', 'covering': 'covers', 'having': 'has', 'carrying': 'carries', 'traveling': 'travels', 'moving': 'moves', 'with': 'has', 'of': None}

def _句(s):
    s = s.strip().rstrip(',. ')
    return s[0].upper() + s[1:]

def _有數(s):
    return bool(re.search(_數, s, re.I))

def _名詞帶描述(問):
    出 = []
    for m in re.finditer('\\b(?P<冠>an?) (?P<名>(?:[a-z][a-z-]* ){0,3}?(?P<頭>[a-z][a-z-]*)),? (?P<接>that|which|who|with|' + '|'.join((k for k in _分 if k.endswith('ing'))) + ') (?P<述>.+)$', 問):
        述, 尾 = (m['述'], '')
        if (字 := 述.split())[-1].lower() in _尾動 and len(字) > 1:
            述, 尾 = (' '.join(字[:-1]), ' ' + 字[-1])
        if not _有數(述) or re.search('\\b(?:if|when|given that|assuming)\\b|, (?:how|what|find)\\b', 述) or re.search('\\b(?:an?|the|of|in|on|by|with) *$', 述):
            continue
        主 = f"{m['冠']} {m['名']}"
        接 = m['接']
        if 接 in ('that', 'which', 'who'):
            if not re.match('[a-z]+', 述) or re.match('(?:he|she|it|they|the|a|an)\\b', 述):
                continue
            句 = f'{主} {述}'
        else:
            句 = f'{主} {_分[接]} {述}'
        出.append(([_句(句) + '.'], f"{問[:m.start()]}the {m['頭']}{尾}"))
    return 出

def _子句(問):
    出 = []
    if (m := re.match(f'^(?:If|When|Suppose(?: that)?|Given that|Given|Assuming(?: that)?) (?P<述>.+), (?P<問>{_問頭}\\b.+)$', 問, re.I)):
        出.append((m['述'], m['問']))
    for 接 in ('if|given that|assuming that|assuming', 'when|once|after'):
        if (m := re.match(f'^(?P<問>{_大問頭}\\b.*?),? (?:{接}) (?P<述>{_主} [a-z]+\\b.*)$', 問)) and (not re.match('(?:the|a) (?:first|second|other|start|end|discount|sale|trip|game)\\b', m['述'])):
            if len(m['述'].split()) >= 4:
                出.append((m['述'], m['問']))
                break
    return 出

def _說過(述, 身們):
    import 詞形

    def 字(x):
        return {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', re.sub('(?<=[ ])[A-Z][a-z]+|^[A-Z][a-z]+(?= )', '', x)) if w not in _虛}
    數 = set(re.findall('\\d[\\d.,/]*', 述))
    我 = 字(述)
    return any((數 <= set(re.findall('\\d[\\d.,/]*', b)) and 我 and (len(我 & 字(b)) >= max(1, len(我) * 0.7)) for b in 身們))

def _主到哪(問, 起, 迄):
    字 = 問[起:迄].split()
    if len(字) < 3 or 字[0].lower() not in ('a', 'an', 'the', 'his', 'her', 'its', 'their'):
        return 迄
    import 詞形通用

    def 動(w):
        return w.lower() not in _小字 and any((性 == 'v' for 性, _, _ in 詞形通用.讀法們(w.lower())))
    後 = 問[迄:].split()
    return 迄 if not 動(字[-1]) or (後 and 動(後[0])) else 迄 - len(字[-1]) - 1

def _切成(問):
    m = re.match(f'^How many (?P<塊>(?P<寸>\\d[\\d.]*[ -]{_長}(?: by \\d[\\d.]*[ -]{_長})*) (?P<物>[a-z]+)) can (?:be cut|(?:he|she|they|you|we|[A-Z][a-z]+) cut) (?:from|out of) (?P<源>it|the [a-z]+)(?P<尾> without (?:any )?(?:waste|overlap))?$', 問, re.I)
    return [([f"{_句(m['源'])} is cut into {m['塊']}{m['尾'] or ''}."], f"How many {m['物']} are there")] if m else []

def _名字放前面(述, 問):
    首 = 述.split()[0].lower()
    if 首 in _代:
        s = re.search(f'\\b(?:are|is|do|does|did|will|can|was|were) (?P<誰>{_主})(?= [a-z]|$)', 問)
        if s and s['誰'].lower() not in _代 and (not s['誰'].lower().startswith('the ')):
            起, 迄 = (s.start('誰'), _主到哪(問, *s.span('誰')))
            述 = 問[起:迄] + 述[len(首):]
            if not re.match('[A-Z]', s['誰']):
                問 = 問[:起] + 首 + 問[迄:]
    return (述, 問)

def 拆問(問: str, 身們=()):
    問 = re.sub('[?.!\\s]+$', '', 問.strip())
    出, 見 = ([([], 問)], set())
    if not _有數(問):
        return 出
    待 = [([], 問)]
    while 待:
        前, 問 = 待.pop(0)
        新們 = [([_句(述) + '.'], 餘) for 述, 餘 in (_名字放前面(a, b) for a, b in _子句(問) if _有數(a) and (not _說過(a, 身們)))] + _名詞帶描述(問) + _切成(問)
        for 述們, 餘 in 新們:
            if (鍵 := (*述們, *前, 餘)) not in 見 and len(見) < 12:
                見.add(鍵)
                出.append((述們 + 前, 餘))
                待.append((述們 + 前, 餘))
    return 出

def 照題(題):
    import 題文正規
    句們 = 題文正規.切句(題)
    if 句們 and (m := re.fullmatch('(?i)using (pi = [\\d.]+|[\\d.]+ for pi), ((?:find|calculate|what|how) .+?)[.?]', 句們[-1])):
        句們[-1:] = [f'Use {m[1]}.', f'{m[2][0].upper()}{m[2][1:]}?']
        題 = ' '.join(句們)
    if not 句們 or not 句們[-1].endswith('?'):
        return 題
    法 = 拆問(句們[-1], 句們[:-1])
    if len(法) < 2:
        return 題
    述們, 問 = max(法[1:], key=lambda x: len(x[0]))
    return ' '.join(句們[:-1] + 述們 + [_句(問) + '?'])

def 代回(題):
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) != 2 or not (m := re.match('(They|It|He|She) ', 句們[0])):
        return 題
    s = re.search(f'\\b(?:are|is|do|does|did|will|can|was|were) (?P<誰>{_主})(?= [a-z]|\\?)', 句們[1])
    if not s or s['誰'].lower() in _代:
        return 題
    return f"{_句(s['誰'] + 句們[0][len(m[1]):])}. {句們[1][:s.start('誰')]}{m[1].lower()}{句們[1][s.end('誰'):]}"

def _自測():
    壞 = 0
    for 題, 期 in (('How much does Ann spend in a week if she buys 1 milk every day?', 'Ann buys 1 milk every day. How much does Ann spend in a week?'), ('If two trains leave the same station at 80 km/h and 65 km/h, how far apart are they after 3 hours?', 'Two trains leave the same station at 80 km/h and 65 km/h. How far apart are they after 3 hours?'), ('What is the average speed of a cyclist who travels 48 km in 3 hours?', 'A cyclist travels 48 km in 3 hours. What is the average speed of the cyclist?'), ('How far apart are two cyclists after 2 hours if they leave the same point at 11 km/h and 8 km/h?', 'Two cyclists leave the same point at 11 km/h and 8 km/h. How far apart are they after 2 hours?'), ('A jug holds 15 liters. How many liters are left after 3 cups are filled with 2 liters each?', 'A jug holds 15 liters. 3 cups are filled with 2 liters each. How many liters are left?'), ('What is the area of a square with a perimeter of 24 cm?', 'A square has a perimeter of 24 cm. What is the area of the square?'), ('What is the height of a box with a volume of 120 cubic centimeters and a base area of 20 square centimeters?', 'A box has a volume of 120 cubic centimeters and a base area of 20 square centimeters. What is the height of the box?'), ('How much water can a tank measuring 5 cm by 4 cm by 3 cm hold?', 'A tank measures 5 cm by 4 cm by 3 cm. How much water can the tank hold?'), ('What is the actual length in kilometers of a road that is 5 cm long on the map?', 'A road is 5 cm long on the map. What is the actual length in kilometers of the road?'), ('A tank is 40 cm long. If it contains 8 liters of water, how deep is the water?', 'A tank is 40 cm long. It contains 8 liters of water. How deep is the water?'), ('How deep is the water in a tank with a base area of 1000 square centimeters if it contains 8 liters of water?', 'A tank has a base area of 1000 square centimeters. It contains 8 liters of water. How deep is the water in the tank?'), ('How much space does a box take up if it is 16 cm long, 8 cm wide and 6 cm high?', 'A box is 16 cm long, 8 cm wide and 6 cm high. How much space does it take up?'), ('How much water does a fish tank hold if it is 10 cm long, 4 cm wide and 5 cm high?', 'A fish tank is 10 cm long, 4 cm wide and 5 cm high. How much water does it hold?'), ('A sheet is 20 cm long and 10 cm wide. How many 2 cm by 2 cm squares can be cut from it?', 'A sheet is 20 cm long and 10 cm wide. It is cut into 2 cm by 2 cm squares. How many squares are there?'), ('A board is 12 cm long and 6 cm wide. How many 3 cm by 2 cm rectangles can Tom cut from the board?', 'A board is 12 cm long and 6 cm wide. The board is cut into 3 cm by 2 cm rectangles. How many rectangles are there?'), ('A sheet is 20 cm long. How many red squares can be cut from it?', None), ('A rope is 30 m long. How many 5 m ropes does Tom have?', None), ('Ben has 30 stickers. Ben gave 6 stickers to Amy. How many stickers did Ben have after he gave 6 stickers to Amy?', None), ('Tom has 10 apples. Tom gives 3 apples to Sam. If Tom gives 3 apples to Sam, how many apples does Tom have?', None), ('20 ducks fly away. 30 percent are stolen. How many ducks remain after the three nights?', None), ('How far apart are they two hours after the second starts?', None), ('How many apples are left after 3 days?', None), ('How old is Ben if Ben is older?', None), ('How long until they are 6 km apart if they start together?', None), ('Tom has 5 pens. How many pens does Tom have?', None), ('How many boxes with lids does Tom have?', None)):
        if 照題(題) != (期 or 題):
            壞 += 1
            print('壞', 題, '→', 照題(題))
    print('描述搬到前面 自測 26 題，壞', 壞)
    return 壞
if __name__ == '__main__':
    raise SystemExit(bool(_自測()))
