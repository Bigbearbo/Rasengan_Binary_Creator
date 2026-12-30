# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
import 螺旋語 as 語
_字 = namedtuple('_字', '原 類 位 迄')

def _表() -> dict:
    from 基本.中文.斷 import 表
    return 表['分份']

def _類(d) -> str:
    from 常識 import 中文數
    from 基本.中文.斷 import 表
    級 = d['級'].split('、')
    if '數' in 級:
        return '1' if 中文數.值(d['原字']) == '1' else 'N'
    if d['原字'] == 表['成']:
        return 'C'
    if d['原字'] in 表['介詞']['受'].split():
        return 'B'
    if d['原字'] in 表['分份']['幾份連在一起'].split():
        return 'F'
    for 名, 號 in (('量詞', 'M'), ('每', 'E'), ('的', 'D'), ('一樣', 'S'), ('並列', 'P'), ('動', 'V'), ('名', 'n'), ('人名', 'n'), ('性質', 'A'), ('顏色樣子', 'A')):
        if 名 in 級:
            return 號
    return 'o'

def _字們(行們) -> list:
    return [_字(d['原字'], _類(d), int(d['位']), int(d['位']) + len(d['原字'])) for d in sorted((d for d in 語.取欄(行們, '字') if d['位']), key=lambda d: int(d['位']))]

def 是一份(字: str) -> bool:
    from 基本.中文.斷 import 表
    return _量種(字) in ('裝', '組') or 字 in 表['一部分的量詞']['東西'].split()

def _量種(字: str) -> str:
    from 基本.中文.斷 import 表
    return next((k for k, 們 in 表['量詞'].items() if 字 in 們.split()), '')

def _有(取, 頭尾, 字, 形, 份) -> str:
    a, b = 頭尾
    if 'AD' in 形[a:b]:
        i = 形.index('AD', a)
        return f"{份['有']}{取(a, i)}{份['的']}{取(i + 2, b)}"
    return f"{份['有']} {取(a, b)}"
_多長的什麼 = re.compile('(?P<條>(?:1M)?)(?P<先>A?)(?P<量>NM)(?P<後>A?)D(?P<物>n)')

def 補全(段: str, 行們, 讀=None, 問的份='') -> list:
    from 基本.中文.斷 import 表
    份 = 表['分份']
    字 = _字們(行們)
    形 = ''.join((x.類 for x in 字))
    取 = lambda a, b: 段[字[a].位:字[b - 1].迄] if b > a else ''
    切 = lambda x: x in 表['切小'].split()
    if re.fullmatch('(?:1M|1n|on)VNM', 形) and 段[:1] in 份['一'].split() and (字[2].原 == 份['有']) and (_量種(字[-1].原) == '時間') and (_量種(字[1].原) == '時間' or any((d['原字'] == 字[1].原 and d['型別'] == '時間' for d in 語.取欄(行們, '詞')))):
        return [f"{份['每']}{段[1:].lstrip()}"]
    if (m := _多長的什麼.fullmatch(形)) and _量種(字[m.end('量') - 1].原) == '度量':
        import 單位換算
        是長 = getattr(單位換算.單位(字[m.end('量') - 1].原), 'dim', '').startswith('長度')
        if (樣 := (取(*m.span('先')) or 取(*m.span('後')) or (是長 and 份['多長']))):
            return [f"{取(*m.span('條'))}{取(*m.span('物'))}{樣} {取(*m.span('量'))}"]
    if re.fullmatch('NMn?PNMn?', 形):
        return [f"{份['有']} {段}"]
    if (m := re.fullmatch('(?P<前>n?)(?P<份>[1E]M)(?P<動>V?)(?P<幾>N(?:Mn?|n))', 形)):
        單位, 動, 裡 = (字[m.end('份') - 1].原, m['動'] and 字[m.start('動')].原, _量種(字[m.start('幾') + 1].原))
        if _量種(單位) in ('裝', '組') and 裡 not in ('錢', '時間', '度量', '裝', '組') and (not 動 and m['份'][0] == 'E' or (動 in 份['裡面有'].split() and _量種(單位) == '組')):
            return [f"{取(*m.span('前'))}{取(*m.span('份'))}{份['有']} {取(*m.span('幾'))}"]
    if (m := re.fullmatch('NM(?P<中>o*)(?P<動>V)(?P<後>o+Mn?|o+n)', 形)):
        if _量種(字[1].原) == '組' and 字[m.start('動')].原 in 份['裡面有'].split():
            return [f"{取(0, m.end('中'))}{份['有']}{取(*m.span('後'))}"]
    if (m := re.fullmatch('V(?P<份>NM)(?P<後>o+V?o*Mn?)', 形)):
        if _量種(字[2].原) in ('裝', '組') and any((n['值'] == 'x' for n in 語.取欄(行們, '數'))) and (not any((r['角色'] == '價' for r in 語.取欄(行們, '角')))):
            return [段[字[1].位:]]
    if 問的份 and (m := re.fullmatch('(?:B?1Mn|n?Bn|n)?o*V?C(?P<份>NM)', 形)) and (字[-1].原 == 問的份):
        return [_分成幾份(段, 行們)[1]] if _分成幾份(段, 行們) else [f"{份['有']} {取(*m.span('份'))}"]
    if (m := re.fullmatch('(?P<前>(?:n?B)?NMn|n?|1Mn)(?P<每>E?)(?P<幾>N(?:Mn?|n))(?P<動>[VM]C?)?1M', 形)):
        單位, 種 = (字[-1].原, _量種(字[-1].原))
        動 = 字[m.start('動')].原 if m['動'] else 份['沒寫動作'].get(種, '')
        動 = 份['沒寫動作']['組'] if 動 in 份['也是分'].split() and 單位 not in 份['坐的'] else 動
        if 種 in ('裝', '組') or (m['動'] and (切(動) or 單位 in 份['坐的'])):
            if 單位 in 份['坐的']:
                return [f"{取(*m.span('前'))}{份['每']} {取(*m.span('幾'))}{動}一{單位}{份['坐的'][單位]}"]
            整條 = [f"{份['有']}{取(*m.span('前'))}"] if m['前'] == '1Mn' else []
            if 單位 == 問的份 and (not m['前'].endswith('NMn')):
                return [*整條, f"{份['每']}{單位}{份['有']} {取(*m.span('幾'))}"]
            尾 = f"{動}{表['成']}一{單位}"
            前 = 取(*m.span('前'))
            一份 = f"{份['每']} {取(*m.span('幾'))}{尾}"
            return [f"{份['有']} {前}", 一份] if m['前'].endswith('NMn') else [*整條, 一份] if 整條 else [f'{前}{一份}']
    if (m := re.fullmatch('(?P<前>(?:n?B)NMn)(?P<動>V)C(?P<幾>N(?:Mn?|n))1M', 形)):
        頭 = 形.index('N')
        return [f"{份['有']} {取(頭, m.end('前'))}", f"{份['每']} {取(*m.span('幾'))}{字[m.start('動')].原}{表['成']}一{字[-1].原}"]
    if (m := re.fullmatch('(?:n?B)?(?P<前>NMn)(?P<分>o?VCNM)', 形)) and _量種(字[-1].原) == '組' or (m := re.fullmatch('n?B?(?P<前>1MNMA?Dn)(?P<分>.*VCS?.*)', 形)):
        return [_有(取, m.span('前'), 字, 形, 份), *補全((後 := 取(*m.span('分'))), 讀(後 + '。'))]
    if (m := re.search('(?P<動>V)?C?EM(?P<後動>V)?A?(?P<幾>NM)(?:DA?n)?$', 形)):
        單位 = 字[形.index('E') + 1].原
        動 = next((字[m.start(k)].原 for k in ('動', '後動') if m[k]), '')
        if 切(動) and _量種(字[m.end('幾') - 1].原) == '度量':
            一份 = f"{份['每']} {取(*m.span('幾'))}{動}{表['成']}一{單位}"
            前 = re.fullmatch('n?B(1MNMA?Dn)', 形[:m.start()])
            return [*([_有(取, 前.span(1), 字, 形, 份)] if 前 else []), 一份]
    if (m := re.search('(?P<動>[VJ])C(?:(?:n?S|SA)A?D(?P<幾>NM)|(?P<幾後>NM)SA?D?|(?P<等>N)F)$', 形)):
        幾 = 取(*m.span('幾')) or 取(*m.span('幾後')) or f"{取(*m.span('等'))}{份['一份']}"
        前 = 段[:字[m.start('動')].位]
        return [f"{前}{('' if 前.endswith(表['分得一樣多']) else 表['分得一樣多'])}{字[m.start('動')].原}{表['成']} {幾}"]
    return [段]
_分成 = re.compile('(?P<前>(?:n?B)?(?:1M)?n?)o*(?P<動>[VM])C?o*(?P<份>NM)$')
_誰把什麼每幾個 = re.compile('(?:n?B)?(?P<物>n)(?P<每>E?N(?P<量>Mn?|n))[VM]C?1M')

def _分成幾份(段: str, 行們) -> tuple:
    from 基本.中文.斷 import 表
    字 = _字們(行們)
    if not (m := _分成.fullmatch(''.join((x.類 for x in 字)))) or not 是一份(字[-1].原):
        return ()
    動 = 字[m.start('動')].原
    if 動 not in 表['變成幾份'].split() + 表['切小'].split():
        return ()
    return (字[-1].原, f"{(段[:字[m.end('前') - 1].迄] if m['前'] else '')}{動}{表['成']} {段[字[-2].位:字[-1].迄]}")

def _有幾份(段: str, 行們) -> tuple:
    from 基本.中文.斷 import 表
    份, 字 = (表['分份'], _字們(行們))
    m = re.fullmatch('V?NM(?P<物>A?n)?', ''.join((x.類 for x in 字)))
    if not m or (字[0].類 == 'V' and 字[0].原 != 份['有']):
        return ()
    i = [x.類 for x in 字].index('N')
    單位 = 字[i + 1].原
    if not 是一份(單位) or _量種(單位) not in 份['沒寫動作']:
        return ()
    物 = f"{表['介詞']['受'].split()[0]}{段[字[m.start('物')].位:字[m.end('物') - 1].迄]}" if m['物'] else ''
    return (單位, f"{物}{份['沒寫動作'][_量種(單位)]}{表['成']} {段[字[i].位:字[i + 1].迄]}")

def 分成幾份還剩(段們: list, 讀) -> str:
    行們 = [讀(x) for x in 段們[:-1]]
    沒分到 = any((沒分進去(x, 行) for x, 行 in zip(段們, 行們)))
    份們 = [分[0] for x, 行 in zip(段們, 行們) if (分 := (_分成幾份(x, 行) or (沒分到 and _有幾份(x, 行))))]
    剩們 = [行 for x, 行 in zip(段們, 行們) if 剩幾個(x, 行)]
    數們 = [n for 行 in 行們 if 行 not in 剩們 for n in 語.取欄(行, '數') if n['值'][:1].isdigit() and n['值'] != '1']
    if len(份們) != 1 or len(剩們) != 1 or len(數們) != 2:
        return ''
    一份 = {字[i + 1].原 for 行 in 行們 for 字 in [_字們(行)] for i in range(len(字) - 1) if 字[i].類 in '1E' and 字[i + 1].類 == 'M'}
    return 份們[0] if 份們[0] in 一份 else ''

def 分的是什麼(行們) -> set:
    角 = 語.取欄(行們, '角')
    份們 = {r['號'] for r in 角 if r['寫的'] == '變成幾份'}
    分的 = {r['誰'] for r in 角 if r['角色'] == '受' and (r['號'] in 份們 or r['誰'] in 份們)}
    return {d['原字'] for d in 語.取欄(行們, '詞') if d['號'] in 分的 and (not d.get('線索', '').startswith('量詞')) and (d['型別'] not in ('度量', '容器'))}

def 黏在一起的(段: str, 讀) -> list:
    from 基本.中文.斷 import 表
    字 = _字們(讀(段))
    形 = ''.join((x.類 for x in 字))
    if (m := re.match('(?P<有>V?)NMn?(?=EM.*N)', 形)):
        if 字[len(m['有']) + 1].原 == 字[m.end() + 1].原 and (not m['有'] or 字[0].原 == 表['分份']['有']):
            return [('' if m['有'] else 表['分份']['有'] + ' ') + 段[:字[m.end() - 1].迄], 段[字[m.end()].位:]]
    for m in re.finditer('NM', 形):
        頭, 尾 = (段[:字[m.end() - 1].迄], 段[字[m.end() - 1].迄:].strip())
        if 尾 and _分成幾份(頭, 讀(頭)) and 剩幾個(尾, 讀(尾)):
            return [頭, 尾]
    return [段]

def 沒分進去(段: str, 行們) -> str:
    from 基本.中文.斷 import 表
    字 = _字們(行們)
    m = re.match('o*V{1,2}(?P<幾>N(?:Mn?|n))(?=.+)', ''.join((x.類 for x in 字)))
    if not m:
        return ''
    後 = 字[m.end():]
    沒做 = [d['原字'] for d in 語.取欄(行們, '動') if d['情形'] == '沒做' and int(d['位']) >= 後[0].位]
    沒有份 = len(後) == 2 and 後[0].原 in 表['分份']['沒有'].split() and 是一份(後[1].原)
    if not 沒有份 and (not (len(沒做) == 1 and 沒做[0] in f"{表['變成幾份']} {表['每幾個放一份']}".split())):
        return ''
    return 段[字[m.start('幾')].位:字[m.end('幾') - 1].迄]

def 剩幾個(段: str, 行們) -> str:
    if (幾 := 沒分進去(段, 行們)):
        return f"{_表()['還剩']} {幾}"
    from 基本.中文.斷 import 表
    字 = _字們(行們)
    形 = ''.join((x.類 for x in 字))
    if not (m := re.fullmatch('[oV]{1,3}(?P<幾>[N1](?:Mn?|n))', 形)) or not {x.原 for x in 字[:m.start('幾')]} & {*表['分份']['分完多出來'].split()}:
        return ''
    return f"{表['分份']['還剩']} {段[字[m.start('幾')].位:]}"

def 補全們(段們: list, 讀, 問的份: str='', 分好的份: str='', 問幾份: str='') -> list:
    from 基本.中文.斷 import 表
    出 = []
    有一份 = any((re.match('[1E]M.*N', ''.join((x.類 for x in _字們(讀(x + '。'))))) for x in 段們))
    for i, 段 in enumerate(段們):
        行 = 讀(段 + '。')
        if 分好的份 and (一段 := (剩幾個(段, 行) or ((分 := (_分成幾份(段, 行) or _有幾份(段, 行))) and 分[0] == 分好的份 and 分[1]))):
            出.append(一段)
            continue
        if not 分好的份 and 有一份 and (幾 := 沒分進去(段, 行)) and (not re.search(表['分份']['沒有'].split()[0], 段們[-1])):
            出.append(f"{表['分份']['還有']} {幾}")
            continue
        if 問幾份 and (m := re.fullmatch('(?P<一>[1E])M(?P<物>n?)(?P<動>o*V?|A)N(?P<裡>Mn?|n)', ''.join((x.類 for x in _字們(行))))) and ((字 := _字們(行))[1].原 == 問幾份) and (_量種(字[m.start('裡')].原) != '錢'):
            if _量種(字[m.start('裡')].原) == '度量':
                出.append(f"{表['分份']['每']} {段[字[m.end('動')].位:]}{表['切小'].split()[0]}{表['成']}一{問幾份}" if not m['物'] and any((x.原 in f"{表['變成幾份']} {表['切小']}".split() for x in _字們(讀(段們[-1])))) else 段)
                continue
            出.append(f"{表['分份']['每']}{(段[字[1].位:字[m.end('物') - 1].迄] if m['物'] else 字[1].原)}{(段[字[m.start('動')].位:字[m.end('動') - 1].迄] if m['動'] else 表['分份']['有'])} {段[字[m.end('動')].位:]}")
            continue
        if (分好的份 or 問的份) and (m := _誰把什麼每幾個.fullmatch(''.join((x.類 for x in _字們(行))))):
            字 = _字們(行)
            段 = ('' if m['每'].startswith('E') else 表['分份']['每'] + ' ') + 段[字[m.start('每')].位:字[m.end('每') - 1].迄] + ('' if m['量'].endswith('n') or _量種(字[m.start('量')].原) == '度量' else 段[字[m.start('物')].位:字[m.start('物')].迄]) + 段[字[m.end('每')].位:]
            行 = 讀(段 + '。')
        if (分好的份 or 問的份 or 問幾份) and (m := re.fullmatch('EN(?:Mn?|n)(?P<動>[VM])C1M', ''.join((x.類 for x in _字們(行))))) and ((動 := _字們(行)[m.start('動')]).原 in 表['分份']['也是分'].split()):
            段 = 段[:動.位] + 表['分份']['沒寫動作']['組'] + 段[動.迄:]
            行 = 讀(段 + '。')
        if i + 1 < len(段們) and re.fullmatch('NMn|1MNMA?Dn', (形 := ''.join((x.類 for x in _字們(行))))) and re.search('^o?VC|^E?N(?:Mn?|n)(?:VC?)?1M$|^[1E]M', ''.join((x.類 for x in _字們(讀(段們[i + 1] + '。'))))):
            出.append(_有(lambda a, b: 段[_字們(行)[a].位:_字們(行)[b - 1].迄], (0, len(形)), _字們(行), 形, 表['分份']))
            continue
        if 出 and 一樣大(行):
            字 = _字們(讀(出[-1] + '。'))
            形 = ''.join((x.類 for x in 字))
            if (m := re.search('VCNM$', 形)):
                位 = 字[m.start()].位
                出[-1] = 出[-1] if 出[-1][:位].endswith(表['分得一樣多']) else 出[-1][:位] + 表['分得一樣多'] + 出[-1][位:]
                continue
        出 += 補全(段, 行, 讀, 問的份)
    return 出

def 一樣大(行們) -> bool:
    形 = ''.join((x.類 for x in _字們(行們)))
    return bool(re.fullmatch('EMo?SA?', 形))

def 這些可以(問: str, 行們, 前面們: list, 問幾份: str='', 讀=None) -> tuple:
    from 基本.中文.斷 import 表
    字 = _字們(行們)
    形 = ''.join((x.類 for x in 字))
    m = re.match('NMn?(?=o+V)', 形)
    能 = any((d['情形'] == '能' for d in 語.取欄(行們, '動')))
    if 問幾份 and (要 := re.match('(?:N(?:MA?D?)?n|NM)(?=o*VC?o+Mn?$)', 形)) and (_哪種份(字, re.search('Mn?$', 形).start()) == 問幾份):
        m = 要
    elif not 能:
        m = None
    if not m or sum((n['值'] == 'x' for n in 語.取欄(行們, '數'))) != 1:
        return ('', 問.rstrip('？'))
    有, 後 = (問[:字[m.end() - 1].迄], 問[字[m.end()].位:].rstrip('？'))
    if 問幾份 and (尾 := re.search('(?P<前>o*)(?P<動>V)(?P<後>C?o+)Mn?$', 形)):
        頭 = 字[尾.start('動')].位
        if 字[尾.start('動')].原 in 表['分份']['要用幾份'].split() and 尾['前'] and (問[字[尾.end('前') - 1].位:頭].strip() == 表['分份']['要']):
            後 = 問[字[m.end()].位:字[尾.end('前') - 1].位] + 表['分份']['需要'] + 問[字[尾.start('後')].位:].rstrip('？')
        elif 尾['後'] == 'o' and 字[尾.start('動')].原 in 表['變成幾份'].split():
            後 = 問[字[m.end()].位:字[尾.start('後')].位] + 表['成'] + 問[字[尾.start('後')].位:].rstrip('？')
    說過 = any((n['原字'] == 字[0].原 and any((d['號'] == n['跟'] and d['原字'] in 有 for 種 in ('詞', '代') for d in 語.取欄(行, 種))) for 行 in 前面們 for n in 語.取欄(行, '數')))
    長 = 補全(有, 讀(有 + '。'))[0] if 讀 and 'D' in 形[:m.end()] else 有
    if _量種(字[1].原) == '度量' and m.end() == 2:
        長 = f"{表['分份']['沒寫是什麼']}{表['分份']['多長']} {有}"
    return ('' if 說過 else 長 if 長 != 有 else f"{表['分份']['有']} {有}", 後)

def 問的是哪種份(段們: list, 讀) -> str:
    字們 = [_字們(讀(x)) for x in 段們]
    形們 = [''.join((x.類 for x in 字)) for 字 in 字們]
    問數 = [n for n in 語.取欄(讀(段們[-1]), '數') if n['值'] == 'x']
    數們 = [字[i] for 字, 形 in zip(字們, 形們) for i, c in enumerate(形) if c == 'N']
    if len(問數) != 1 or len(數們) != 2:
        return ''
    問量 = next((b.原 for a, b in zip(字們[-1], 字們[-1][1:]) if a.位 == int(問數[0]['位'])), '')
    份們 = {字[i + 1].原 for 字, 形 in zip(字們, 形們) for i in range(len(形) - 1) if 形[i:i + 2] == 'NM' and 是一份(字[i + 1].原) and (i == 0 or 形[i - 1] in 'CV')}
    一份 = {字[i + 1].原 for 字, 形 in zip(字們, 形們) for i in range(len(形) - 1) if 形[i:i + 2] in ('1M', 'EM') and 是一份(字[i + 1].原)}
    共 = 份們 & 一份
    問一份 = {字們[-1][i + 1].原 for i in range(len(形們[-1]) - 1) if 形們[-1][i:i + 2] in ('1M', 'EM')}
    return 共.pop() if len(共) == 1 and 問量 not in 份們 and (not 共 & 問一份) else ''

def _哪種份(字: list, i: int) -> str:
    物 = 字[i + 1].原 if 字[i + 1:i + 2] else ''
    return next((物[:k] for k in range(1, len(物)) if _量種(物[:k]) == '裝'), 字[i].原) if 物 and _量種(字[i].原) == '數東西' else 字[i].原

def 問的是幾份(段們: list, 讀) -> str:
    from 基本.中文.斷 import 表
    行 = 讀(段們[-1])
    字 = _字們(行)
    問的 = {_哪種份(字, i) for i in range(1, len(字)) if 字[i].類 == 'M' and any((n['值'] == 'x' and int(n['位']) == 字[i - 1].位 for n in 語.取欄(行, '數')))}
    一份 = {字[m['尾'] and -1 or 1].原 for x in 段們[:-1] for 字 in [_字們(讀(x))] if (m := re.fullmatch('[1E]Mn?(?:o*V?|A)N(?:Mn?|n)|E?N(?:Mn?|n)VC?(?P<尾>1M)', ''.join((x.類 for x in 字))))}
    共 = {x for x in 問的 & 一份 if 是一份(x) or x in 表['分份']['坐的']}
    return 共.pop() if len(共) == 1 else ''

def 沒寫是什麼(段: str, 段們: list, 讀) -> str:
    from 基本.中文.斷 import 表
    行們 = [讀(x) for x in 段們]
    if any((d['型別'] not in ('容器', '人', '一群人', '時間') and d['原字'] not in 表['一排也是一樣東西'].split() for 行 in 行們 for d in 語.取欄(行, '詞'))):
        return 段
    問的 = {d['原字'] for d in 語.取欄(行們[-1], '代') for n in 語.取欄(行們[-1], '數') if n['跟'] == d['號'] and n['值'] == 'x' and (_量種(d['原字']) == '數東西')}
    if not 問的 and 問的是幾份(段們, 讀):
        問的 = {d['原字'] for 行 in 行們 for d in 語.取欄(行, '代') for n in 語.取欄(行, '數') if n['跟'] == d['號'] and _量種(d['原字']) == '數東西'}
    if 問的 & {*表['一個人的量詞'].split()} and any((d['型別'] in ('人', '一群人') for 行 in 行們 for d in 語.取欄(行, '詞'))):
        return 段
    for d in sorted(語.取欄(讀(段), '代'), key=lambda d: -int(d['位'])) if len(問的) == 1 else ():
        if d['原字'] in 問的:
            迄 = int(d['位']) + len(d['原字'])
            段 = 段[:迄] + 表['分份']['沒寫是什麼'] + 段[迄:]
    return 段

def 兩批各寫名字(段們: list, 讀) -> list:
    from 基本.中文.斷 import 表
    字們 = [_字們(讀(x)) for x in 段們[:-1]]
    批 = {}
    for i, (段, 字) in enumerate(zip(段們, 字們)):
        形 = ''.join((x.類 for x in 字))
        取 = lambda a, b: 段[字[a].位:字[b - 1].迄]
        if (m := re.fullmatch('(?P<名>A?n)(?P<有>V?)N(?P<份>M)', 形)) and (not m['有'] or 字[m.start('有')].原 == 表['分份']['有']):
            批[i] = (字[m.start('份')].原, 取(*m.span('名')), f"{表['分份']['有']} {取(m.start('份') - 1, m.end('份'))}{取(*m.span('名'))}")
        elif (m := re.search('N(?P<份>M)(?P<名>A?n)$', 形)):
            批[i] = (字[m.start('份')].原, 取(*m.span('名')), 段)
    批 = {i: x for i, x in 批.items() if 是一份(x[0]) and len({b for a, b, _ in 批.values() if a == x[0]}) > 1}
    問 = _字們(讀(段們[-1])) if 批 else []
    沒主 = all((x[2].startswith(表['分份']['有']) for x in 批.values()))
    if not 批 or (not 沒主 and (not any((x.類 == 'n' for x in 問)))):
        return 段們
    出, 剛 = (list(段們), {})
    for i, (段, 字) in enumerate(zip(段們, 字們)):
        if i in 批:
            出[i], 剛 = (批[i][2], {批[i][0]: 批[i][1]})
        elif (m := re.fullmatch('EMo*V?N(?P<裡>M|n)', ''.join((x.類 for x in 字)))) and (名 := 剛.get(字[1].原)):
            裡 = 字[m.start('裡')]
            出[i] = 段 + 名 if m['裡'] == 'M' and _量種(裡.原) == '數東西' else f"{段[:裡.位]}{表['一個人的量詞'].split()[0]}{名}" if 裡.原 == '人' else 段
    名們 = list(dict.fromkeys((x[1] for x in 批.values())))
    if 問 and 沒主 and (問[0].位 == 0) and (問[0].原 in 表['分份']['一共'].split()) and re.fullmatch('o+V?o+M', ''.join((x.類 for x in 問))) and (_量種(問[-1].原) == '數東西') and all((x.類 != 'V' or x.原 == 表['分份']['有'] for x in 問)) and all((名 not in x for x in 段們[-1:] for 名 in 名們)):
        出[-1] = 表['並列'].split()[0].join(名們) + 段們[-1]
    return 出

def 一份寫成每份(前們: list, 後們: list, 份: str) -> list:
    from 基本.中文.斷 import 表
    每 = 表['分份']['每'] + 份
    if 份 and any((y.startswith(每) for y in 後們)) and (一 := [x[:1 + len(份)] for x in 前們 if x[1:1 + len(份)] == 份 and (not x.startswith(每))]):
        return [(一[0], 每)]
    return [(x[-1 - len(份):], 每) for x in 前們 if 份 and x.endswith(份) and any((y.startswith(每) for y in 後們)) and (not any((每 in y for y in 前們)))][:1]
