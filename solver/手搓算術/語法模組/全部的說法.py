# -*- coding: utf-8 -*-
import re
_一種 = re.compile('\\b\\d+ (?P<修>[a-z]+ )?(?P<物>[a-z]+s|[a-z]*(?:people|children|fish|sheep|deer|geese|mice))\\b')
_改 = (('^Then (?:they all|all of (?:them|the X))\\b', 'All of the X'), ('\\b(?:each and )?every (?:single )?one of (?:them|the X)\\b', 'all of the X'), ('\\ball of them\\b', 'all of the X'), ('\\bAll of them\\b', 'All of the X'), ('\\bthem all\\b', 'all of the X'), ('\\bThey all\\b', 'All of the X'), ('\\bused up\\b', 'used'), ('\\buses up\\b', 'uses'), ('\\bsold out of (?:the )?X\\b', 'sold all of the X'), ('\\bevery (?:single |last )?Y (?:was|is)\\b', 'all of the X were'), ('\\bevery (?:single |last )?Y\\b', 'all of the X'), ('\\b(gave|gives|threw|throws) (all of the X) away\\b', '\\1 away \\2'), ('\\bfinish(?:ed|es) (?=all of the X\\b)', 'used '), ('^(?:[A-Z][a-z ]+, )?[Aa]ll of the X were (?:all )?gone\\b', 'All of the X disappeared'))
_整群 = re.compile('\\b(?P<冠>[Tt]he|her|his|their|its) (?:whole|entire) (?P<群>[a-z]+)(?: of (?P<物>[a-z]+))?\\b')

def _整群換(句: str, 物: str) -> str:
    import 文法部件
    from 大類小類 import _是一種

    def 換(m):
        群 = m['群']
        是人 = _是一種(群, 'social group') or _是一種(群, 'gathering')
        if m['物'] not in (None, 物) or not (_是一種(群, 'group') or 群 in ('lot', 'supply', 'amount')) or (是人 and (not _是一種(群, 'animal group')) and (群 not in ('set', 'lot', 'pack', 'bunch')) and ('人' not in 文法部件.型別(物))):
            return m[0]
        return f"{('All' if m['冠'][0] == 'T' else 'all')} of the {物}"
    return _整群.sub(換, 句)
_每個都 = re.compile('^(?:Then )?(?:They all|All (?:of )?(?:them|the (?P<物>[a-z]+))) (?P<動>have|contain|hold|cost|weigh) (?P<幾>\\$?\\d[^,]*?)(?: each)?\\.$')
_每一隻 = re.compile('(?<=[.!?] )(?P<接>Then |Next, |Later, )?(?P<每>[Ee]very|Not every)(?: single| last)? (?P<單>[a-z]+)(?P<除> (?:except|but)(?: for)? (?P<幾>\\d+)(?: (?P=單)[a-z]*)?)?(?= (?:(?:in|on|at) the [a-z]+ )?(?P<動>[a-z]+)\\b(?P<後>[^.\\d]*)\\.)')

def _每一隻都(題: str) -> str:
    import 文法部件
    import 詞形
    有 = {詞形.幹(m['物']) or m['物']: m['物'] for m in _一種.finditer(題)}

    def 換(m):
        物 = 有.get(m['單'])
        if not 物 or 文法部件.自己走(m['動'], m['後'].split())[1] != '離開':
            return m[0]
        if m['每'] == 'Not every':
            return f'Some {物}'
        return f"{m['接'] or ''}{('all' if m['接'] else 'All')} {('but ' + m['幾'] + ' ' if m['除'] else '')}of the {物}"
    題 = re.sub('(?<=[.!?] )All (?:of )?the (?P<物>[a-z]+) (?P<做>[a-z]+(?: [a-z]+)?) (?:except|but)(?: for)? (?P<幾>\\d+)\\.', 'All but \\g<幾> of the \\g<物> \\g<做>.', 題)
    return _每一隻.sub(換, 題)

def 走光的句(題: str, 問: str) -> str:
    import 文法部件
    import 詞形
    import 題文正規
    if not (物 := re.match('How many ([a-z]+)\\b', 問)) or not re.search('\\b(?:now|left|remain(?:s|ed|ing)?|stay(?:s|ed)?|still)\\b', 問):
        return ''
    for 句 in 題文正規.切句(題)[1:-1]:
        m = re.match('(?:Then )?(?:[Ee]very|[Aa]ll(?: of)?(?: the)?) (?P<物>[a-z]+)(?: (?:except|but)(?: for)? \\d+(?: (?P=物)[a-z]*)?)?(?: (?:in|on|at) the (?P<處>[a-z]+))? (?P<動>[a-z]+)\\b(?P<後>[^.\\d]*)\\.$', 句)
        if m and m['處'] and (not re.search(f"\\b{m['處']}\\b", 問)):
            continue
        if m and 詞形.同幹(m['物'], 物[1]) and (文法部件.自己走(m['動'], m['後'].split())[1] == '離開'):
            return 句
    return ''
_整套 = '(?P<誰的>the|his|her|their|its) (?:full|complete|whole|entire) set of (?P<物>(?:[a-z]+ )?[a-z]+s)\\b'

def _整套換(句: str) -> str:
    if re.search('\\d', 句):
        return 句
    句 = re.sub(f"^{_整套.replace('the|', 'The|', 1)}(?P<處> (?:in|on) (?:the|his|her|their) [a-z]+)? was\\b", lambda m: f"All of {m['誰的'].lower()} {m['物']}{m['處'] or ''} were", 句)
    return re.sub(f'(?<=[a-z] ){_整套}', 'all of \\g<誰的> \\g<物>', 句)

def _看過全部(句: str, 問: str) -> str:
    import 文法部件
    import 詞形
    m = re.search('\\b(?P<做>[a-z]+) (?P<全>all (?:of )?)(?=(?:the|his|her|their|its) [a-z]+)', 句)
    if not m or re.search("\\d|\\bnot\\b|n't\\b|\\bnever\\b|\\bnearly\\b|\\balmost\\b", 句) or any((w.endswith(m['做']) for w in re.findall('[a-z]+', 問.lower()))) or (文法部件.動向(詞形.動詞原形(m['做'])) != '不動') or (詞形.動詞原形(m['做']) in map(詞形.動詞原形, re.findall('[a-z]+', 問.lower()))):
        return 句
    return 句[:m.start('全')] + 句[m.end('全'):]

def 換(題: str) -> str:
    import 詞形
    import 題文正規
    if re.search('(?i)\\b(?:full|complete|whole|entire) set of\\b', 題):
        *身, 尾 = 題文正規.切句(題)
        題 = ' '.join([*map(_整套換, 身), 尾])
    if re.search('(?<=[a-z] )all (?:of )?(?:the|his|her|their|its) ', 題):
        *身, 尾 = 題文正規.切句(題)
        題 = ' '.join([*(_看過全部(x, 尾) for x in 身), 尾])
    if not re.search('(?i)\\b(?:all|every|whole|entire|sold out)\\b', 題):
        return 題
    題 = _每一隻都(題)
    *前, 問 = 題文正規.切句(題)
    物們 = {m['物'] for 句 in 前 if not _每個都.match(句) for m in _一種.finditer(句)}
    if len(物們) != 1:
        return 題
    物 = next(iter(物們))
    修 = {m['修'] or '' for 句 in 前 if not _每個都.match(句) for m in _一種.finditer(句)} - {'more ', 'new '}
    修 = next(iter(修)) if len(修) == 1 and next(iter(修)) and (not re.search(f'\\bhe [a-z]+ {物}', 題)) else ''
    if 修 and f'{修}{物}' not in 問:
        前, 修 = ([句.replace(f'{修}{物}', 物) for 句 in 前], '')
    單, 出, 有了 = (修 + (詞形.幹(物) or 物), [], False)
    全 = f'of the {修}{物}' if sum((bool(_一種.search(句)) for 句 in 前)) == 1 else 'of them'
    for i, 句 in enumerate(前):
        if 有了 and (m := _每個都.match(句)) and (m['物'] in (None, 物)) and (not re.search('\\b(?:in all|in total|altogether|combined|together)$', m['幾'])):
            句 = f"Each {單} {('has' if m['動'] == 'have' else m['動'] + 's')} {m['幾']}."
        if 有了 and (not re.search('\\d', 句)):
            句 = _整群換(句, 修 + 物)
            if 'hey all ' in 句 and (' and ' in 前[i - 1] or not _一種.search(前[i - 1])):
                出.append(句)
                continue
            for 式, 成 in _改:
                句 = re.sub(式.replace('X', 修 + 物).replace('Y', 單), 成.replace('of the X', 全), 句)
        有了 = 有了 or bool(_一種.search(句))
        出.append(句)
    return ' '.join([*出, 問]) if 出 != 前 else 題
