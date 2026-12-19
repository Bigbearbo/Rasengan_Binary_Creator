# -*- coding: utf-8 -*-
import re
import 英文拆接
import 規則語言
from 分層.詞形 import 詞組單數
import 題文正規
_名詞 = '(?!(?:and|or|not|never|only|every|no|all|each|per|after|before|than|more|less|fewer|as|with|without)\\b)[a-z][a-z-]*'
_名詞組 = f'{_名詞}(?: {_名詞}){{0,3}}?'
_片 = '(?:(?! in (?:total|all)\\b) (?:for|at|in|on|during|from|to|by|over|into|this|last|next|online|today|yesterday)\\b(?: [a-z0-9][a-z-]*){0,3}?)?'

def 關係子集(題):
    句 = 題文正規.切句(題.strip(), '句號')
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    中 = 句[1:-1]
    陳 = 英文拆接.數字詞(句[0].lower()).rstrip('.')
    關 = 規則語言.編譯('組成·子集·關係指稱')
    m = re.fullmatch(f'(?P<整>(?:(?:a|an|the) )?(?P<主>{_名詞組}) (?P<動>[a-z]+?)(?P<態>s|ed) (?P<總>\\d+) (?P<物>{_名詞組})(?P<場>{_片})), (?:{關} (?P<後>\\d+)|(?P<前>\\d+) {關}) (?P<屬>[a-z][a-z -]*)', 陳)
    if not m:
        return 子集說法(句)
    部分 = int(m['前'] or m['後'])
    if not 0 < 部分 < int(m['總']):
        return None
    if re.match('(?:has|is|was) ', m['屬']) and 部分 != 1 or (re.match('(?:have|are|were) ', m['屬']) and 部分 == 1):
        return None
    整句 = m['整'][0].upper() + m['整'][1:]
    助 = 'did' if m['態'] == 'ed' else 'does'
    合計 = 規則語言.編譯('均分·合計狀語')
    問 = re.fullmatch(f"how many (?P<物>{_名詞組}) {助} (?:(?:the )?{re.escape(m['主'])}|it|they|he|she) {re.escape(m['動'])}(?P<場>{_片})(?: {合計})?\\?", 句[-1].lower())
    名 = 詞組單數(m['物'])
    if not 問 or 詞組單數(問['物']) not in (名, 名.split()[-1]):
        return None
    場名 = lambda 場: re.sub('^[a-z]+ (?:the|a|an|one|that|this|its|their|another) ', '', 場.strip())
    陳場, 問場 = (m['場'].strip(), 問['場'].strip())
    頭 = 陳場.split()[-1] if 陳場 else ''
    範RE = f'\\b(?:for|at|during|in|on) (?:the|a|an|one|its|their|another) ([a-z-]+(?: [a-z-]+)?)'
    他場 = {x for s in 中 if re.search(f"\\b{m['動']}", s.lower()) for x in re.findall(範RE, s.lower())} - {場名(陳場)}
    零 = 規則語言.編譯('量·明示零')
    中 = [re.sub(f"\\b(?:{零}) (?=(?:[a-z-]+ ){{0,2}}{re.escape(m['物'].split()[-1])}\\b)", '0 ', s) for s in 中]
    if any((re.search('\\d', 英文拆接.數字詞(s.lower())) for s in 中)):
        實, 他, 讀不出 = ([(int(m['總']), 場名(陳場), True)], [], False)
        for s in 中:
            if (f := _事實(s, m, 範RE)) is None:
                讀不出 = 讀不出 or bool(re.search('\\d', 英文拆接.數字詞(s.lower())))
            elif f[0] and f[1]:
                實.append((f[2], f[3], False))
            else:
                他.append(f)
        if 問場 and (not re.search('\\b(?:both|all|two|each)\\b', 問場)):
            量 = [x for x in 實 if x[1] == 場名(問場)]
            if len(量) != 1 or 量[0][0] is None:
                return (None, f'所求範圍：問「{問場}」，題身同一施事、同一實際動作那一範圍的明寫量有 {len([x for x in 量 if x[0] is not None])} 個' + ('（另有計畫／別的動作／別的施事，不算）' if 他 else ''))
            return (f"{(整句.replace(m['總'], str(量[0][0]), 1).replace(陳場, 問場) if 陳場 else 整句)}. " + re.sub(f'\\s+{re.escape(問場)}', '', 句[-1], flags=re.I), f'所求範圍＝{問場}：只取那一範圍的 {量[0][0]}' + ('（題身第一句）' if 量[0][2] else f"（{m['總']} 裡的 {部分} 是別範圍）"))
        if not 問場 and (他 or 讀不出):
            return (' '.join([整句 + '.'] + 中 + [句[-1]]), f"關係子句是全體內的屬性，不是加數 → 拿掉（{m['總']} 裡的 {部分}）")
        if 他 or any((x[0] is None for x in 實)) or len({x[1] for x in 實}) != len(實):
            return (None, f"所求範圍：問「{問場 or '全部'}」合計，同一施事各範圍的實際量不齊全" + ('（另有計畫／別的動作／別的施事，不算）' if 他 else ''))
        合 = '' if 讀不出 else f"所求範圍＝{問場 or '全部'}：只取那一範圍的 {sum((x[0] for x in 實))}（同一施事各範圍實際量 {'＋'.join((str(x[0]) for x in 實))}）；"
        return (' '.join([整句 + '.'] + 中 + [句[-1]]), 合 + f"關係子句是全體內的屬性，不是加數 → 拿掉（{m['總']} 裡的 {部分}）")
    指 = re.fullmatch('[a-z]+ (?:that|this|the same) ([a-z-]+)', 問場)
    同 = not 問場 and (not 他場) or 問場 == 陳場 or (指 and 頭 and (指[1] == 頭) and (not any((x.split()[-1] == 頭 for x in 他場))))
    if not 同:
        return (None, f"所求範圍：問「{問場 or '全部'}」，題身只給「{陳場 or '未限定範圍'}」的 {m['總']} {m['物']}" + (f"，另有 {'、'.join(sorted(他場))} 沒給量" if 他場 else '') + f'（{部分} 是其中的子集，不是另一份）')
    屬 = m['屬'] if re.match(f"(?:{規則語言.編譯('量·持有動詞')}|is|are|was|were) ", m['屬']) else ('is' if 部分 == 1 else 'are') + ' among them'
    部分句 = f'{部分} {屬}, and the rest are outside that subset.'
    總問 = f"How many {m['物']} are there in total?"
    return (f'{整句}. {部分句} {總問}', f'同一全體的關係子句 → 保留既有子集及屬性，問全體（{句[-1]}）')

def _事實(s, m, 範RE):
    頭 = re.escape(m['物'].split()[-1])
    f = re.match(f'(?P<施>.+?) (?:also )?(?P<述>[a-z]+(?: to [a-z]+)?) (?:(?P<n>\\d+) |(?:some |more )?)(?:[a-z-]+ ){{0,2}}?{頭}\\b(?P<餘>.*)$', 英文拆接.數字詞(s.lower()).rstrip('.'))
    if not f:
        return None
    場 = re.search(範RE, f['餘'])
    return (re.fullmatch(f"it|they|he|she|(?:the )?{re.escape(m['主'])}", f['施']) is not None, f['述'] == m['動'] + m['態'], int(f['n']) if f['n'] else None, 場[1] if 場 else '')
_停 = {'the', 'a', 'an', 'are', 'is', 'was', 'were', 'be', 'been', 'being', 'of', 'them', 'these', 'those', 'which', 'in', 'on', 'at', 'for', 'to', 'this', 'that', 'there'}

def 子集說法(句):
    if len(句) < 2 or not 句[-1].endswith('?') or __import__('引擎請求開關').取('讀英文三十八子集說法') in (False, '0', 'false'):
        return None
    問 = 英文拆接.數字詞(句[-1].lower())
    if re.search(f"\\b(?:{規則語言.編譯('組成·子集·補集')}|rest|remaining|others?|left|not|except|besides)\\b|n't", 問):
        return None
    其, 含, 損 = (規則語言.編譯(f'組成·子集·{x}') for x in ('其中', '含', '減損述語'))
    數名 = '(?P<總>\\d+) (?P<物>[a-z-]+(?: (?!(?:for|in|at|on|that|which|with|from|to|of|and|by|this|last)\\b)[a-z-]+){0,2})'
    新 = list(句)
    for i, s in enumerate(句[:-1]):
        t = 英文拆接.數字詞(s).rstrip('.')
        if (m := re.fullmatch(f'out of (?:the )?{數名}(?P<餘>[^,]*), (?P<部>\\d+) (?P<屬>[^.]+)', t, re.I)):
            改 = f"There are {t[m.start('總'):m.end('餘')].strip()}."
        elif (m := re.fullmatch(f'out of (?:these|them|those)(?: \\w+)?, (?P<部>\\d+) (?P<屬>[^.]+)', t, re.I)) and i:
            前 = re.findall(數名, 英文拆接.數字詞(句[i - 1]).lower())
            if len(前) != 1:
                continue
            m = dict(總=前[0][0], 物=前[0][1], 部=m['部'], 屬=m['屬'])
            改 = ''
        elif (m := re.fullmatch(f'(?P<前>.*?\\b{數名}\\b[^,\\d]*),? (?:(?:with|and|while) (?P<部>\\d+) (?:{其})|(?:{含}) (?P<部2>\\d+)) (?P<屬>[^.]+)', t, re.I)):
            if re.search('\\d', m['前'][:m.start('總')]):
                continue
            m = dict(總=m['總'], 物=m['物'], 部=m['部'] or m['部2'], 屬=m['屬'], 前=m['前'])
            改 = m['前'] + '.'
        else:
            continue
        m = m if isinstance(m, dict) else m.groupdict()
        屬 = re.split(',? (?:while|and|but|whereas) ', m['屬'].lower())[0]
        名 = 詞組單數(m['物'].lower().split()[-1])
        if not 0 < int(m['部']) < int(m['總']):
            return None
        if not re.search(f'\\b{re.escape(名[:-1] if len(名) > 3 else 名)}', 問):
            return None
        if re.search(f'\\b(?:{損})\\b', 屬):
            return (None, f"子集述語是減損事件（{m['部']} of them {屬}）：{m['部']} 包含於 {m['總']}，不是加數；問全體還是問剩下不明 → 拒")
        if {w for w in re.findall('[a-z]{3,}', 屬) if w not in _停 and (not w.startswith(名[:-1]))} & set(re.findall('[a-z]+', 問)):
            return None
        新[i] = 改
        if not any((re.search('\\d', 英文拆接.數字詞(x)) for j, x in enumerate(句[:-1]) if j != i)):
            新[-1] = re.sub('(?i)^what is the total (?:number|count) of ([a-z-]+)\\b.*\\?$', 'How many \\1 are there in total?', 新[-1])
        return (' '.join((x for x in 新 if x)), f"關係子句是全體內的屬性，不是加數 → 拿掉（{m['總']} 裡的 {m['部']}）")
    return None
