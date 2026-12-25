# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 補省略 import 段, 補
_人 = '(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+|(?:[Hh]is|[Hh]er|[Tt]he|[Tt]heir) [a-z]+'
_列 = f'(?P<列>(?:{_人})(?:, (?:{_人}))*,? and (?:{_人}))'
_各 = re.compile(f'(?:(?P<時>(?:Then|Later|Next|Finally|Now|Yesterday|Today|On [A-Z][a-z]+)),? )?(?:(?P<b>Both) )?{_列} (?:(?P<e>each|both) )?(?P<後>[a-z]+ .*\\d.*|[a-z]+ .+)$')

def _一個人(動: str) -> str:
    import 詞形
    if 動 == 'have':
        return 'has'
    表 = 詞形.動詞變化(動) or {}
    return 表['三'] if 表.get('三') and 表.get('過') != 動 and (詞形.動詞原形(動) == 動) else 動

def _切人(列: str, 起: int) -> list:
    return [(m[0], 起 + m.start()) for m in re.finditer(_人, 列)]
_依序 = re.compile('^(?P<a>[A-Z][a-z]+) and (?P<b>[A-Z][a-z]+) (?P<動>[a-z]+) (?P<甲>[^\\s,]+ [a-z]+(?: [a-z]+)?) and (?P<乙>[^\\s,]+ [a-z]+(?: [a-z]+)?),? respectively\\.$')

def _單(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

def 各人(句: str) -> list:
    if (m := _依序.match(句)):
        return [(段([(m[人], m.start(人)), (' ', None), (_一個人(m['動']), m.start('動')), (' ', None), (m[樣], m.start(樣)), ('.', None)]), [('主', m[人], m.start(人))]) for 人, 樣 in (('a', '甲'), ('b', '乙'))]
    m = _各.match(句)
    尾各 = m and _尾各.match(m['後'])
    if not m or not (m['b'] or m['e'] or 尾各) or 句.rstrip().endswith('?'):
        return []
    if re.search('\\b(?:together|altogether|in total|in all|combined|other|than|as)\\b', m['後']):
        return []
    出 = []
    動, 尾 = (尾各[1] + '.' if 尾各 else m['後']).split(' ', 1)
    for 名, 位 in _切人(m['列'], m.start('列')):
        塊 = [(名[0].upper() + 名[1:], 位), (' ', None), (_一個人(動), m.start('後')), (' ' + 尾, m.start('後') + len(動))]
        出.append((段(塊), [('主', 名, 位)]))
    return 出
_尾各 = re.compile('^([a-z]+ \\S+(?: (?!(?:for|at|costs?|weigh|worth|of|in|to|with|each)\\b)[a-z]+){1,3}) each\\.?$')
_幾人 = re.compile('^(?:(?P<每>Each) of the (?P<數二>\\S+) (?P<群二>(?:[a-z]+ )??[a-z]+)|(?P<數>[A-Z0-9]\\S*) (?P<群>(?:(?!each )[a-z]+ )??(?!each )[a-z]+)(?P<e> each)?) (?P<動>[a-z]+) (?P<後>.+?)(?P<尾> each)?\\.$')
_不是動作 = {'have', 'be', 'cost', 'weigh', 'hold', 'contain', 'own', 'need', 'want', 'earn', 'work', 'run', 'walk', 'read', 'share', 'split', 'pay', 'owe', 'carry', 'score'}

def 幾人(句: str) -> list:
    if (出 := _給幾人(句)):
        return 出
    m = _幾人.match(句)
    if not m or bool(m['每']) + bool(m['e']) + bool(m['尾']) != 1:
        return []
    import 文法部件
    import 詞形
    from 讀者寫行 import 字表, 數們
    群, 動 = (m['群二'] or m['群'], m['動'])
    原 = (詞形.查動詞(動) or {}).get('原形') or 詞形.動詞原形(動)
    if not 原 or 原 in _不是動作 or 文法部件._是人(群.split()[-1]) is not True or re.search('\\b(?:each|every|per|than|as|times|together|altogether|total|other|half|for|at|if|then|and then|who|which|that)\\b|[/%]|\\bof (?:the|his|her|their|them)\\b', m['後']):
        return []
    數 = 數們(句)
    n, 後數 = ([d for d in 數 if d.位 == m.start('數二' if m['每'] else '數')], [d for d in 數 if d.位 >= m.start('後')])
    if len(n) != 1 or not str(n[0].值).isdigit() or int(n[0].值) < 2 or (not 後數) or any((not str(d.值).isdigit() or re.match(f"[ -](?:{'|'.join(字表()['時間的字'])})\\b", 句[d.位 + len(d.字):]) for d in 後數)):
        return []
    import 率讀者
    裝幾個 = {d.位 for d in 後數 for w in [(句[d.位 + len(d.字):].split() or [''])[0].lower()] if not d.字.startswith('$') and (re.search('\\b(?:of|with|containing|holding) $', 句[:d.位]) and d is not 後數[0] and (not {w.strip('.,'), 詞形.幹(w.strip('.,'))} & {*率讀者._錢}) or 句[d.位 + len(d.字):][:1] == '-')}
    後數 = [d for d in 後數 if d.位 not in 裝幾個]
    if not 後數:
        return []
    人 = int(n[0].值)
    塊, 連, i = ([('The ', None), (群 if not m['每'] else 群, m.start('群二' if m['每'] else '群')), (' ', None), (原 if 詞形.動詞變化(原)['三'] == 動 else 動, m.start('動')), (' ', None)], [], m.start('後'))
    for d in 後數:
        錢 = d.字.startswith('$')
        積 = str(人 * int(d.值))
        塊 += [(句[i:d.位], i), (('$' if 錢 else '') + 積, None)]
        連.append(('值', f'{積}＝{人}×{d.值}', d.位))
        i = d.位 + len(d.字)
    return [(段([*塊, (句[i:m.end('後')], i), ('.', None)]), 連)]
_給 = '(?P<主>[A-Z][a-z]+|[A-Z][a-z]+ [a-z]+) (?P<動>[a-z]+)'
_給們 = [re.compile(f'^{_給} (?P<量>\\S+ (?:[a-z]+ ){{0,2}}[a-z]+) to each of (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>(?:[a-z]+ )?[a-z]+)\\.$'), re.compile(f'^{_給} each of (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>[a-z]+) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+)\\.$'), re.compile(f'^{_給} (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>[a-z]+) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+) each\\.$')]

def _給幾人(句: str) -> list:
    import 文法部件
    import 詞形
    from 讀者寫行 import 數們
    m = next((m for 式 in _給們 if (m := 式.match(句))), None)
    if not m or (詞形.動詞原形(m['動']) or m['動']) not in ('give', 'send', 'mail', 'sell', 'lend', 'hand') or 文法部件._是人(m['群'].split()[-1]) is not True:
        return []
    數 = {d.位: d for d in 數們(句)}
    人, 個 = (數.get(m.start('數')), 數.get(m.start('量')))
    if len([d for d in 數.values() if d.字.lower() != 'each']) != 2 or not all((d and str(d.值).isdigit() for d in (人, 個))) or int(人.值) < 2 or 個.字.startswith('$'):
        return []
    積, 物 = (str(int(人.值) * int(個.值)), m.start('量') + len(個.字))
    return [(段([(句[:m.end('動')], 0), (' ' + 積, None), (句[物:m.end('量')], 物), (' to ', None), (m['誰'] or 'the ', m.start('誰') if m['誰'] else None), (m['群'], m.start('群')), ('.', None)]), [('值', f'{積}＝{人.值}×{個.值}', 個.位)])]
_他們各 = re.compile('^(?P<誰>They each|Each of them|Each) (?P<動>[a-z]+)(?P<尾> .*\\d.*)$|^(?P<誰二>They) (?P<後>[a-z]+ .*\\beach\\.?)$')

def 每人(句: str, 帳) -> list:
    m = _他們各.match(句)
    if not m or re.search('\\b(?:together|altogether|in total|in all|combined|than|as)\\b|\\beach other\\b|\\bthe other\\b', 句):
        return []
    if m['誰二']:
        if not (尾各 := _尾各.match(m['後'])):
            return []
        誰, 位, (動, 尾) = (m['誰二'], m.start('後'), (尾各[1] + '.').split(' ', 1))
        尾 = ' ' + 尾
    else:
        誰, 位, 動, 尾 = (m['誰'], m.start('動'), m['動'], m['尾'])
        import 詞形
        形 = (詞形.查動詞(動) or {}).get('形')
        if 形 != '過' and 動 not in ('has', 'have') and (形 != ('原' if 誰 == 'They each' else '三')):
            return []
        if re.search('\\beach\\b', 尾):
            return []
    人們 = [x for x in 帳.提過.values() if x.類 == '人']
    if len(人們) != 2 or any((x.多 or not x.字[:1].isupper() or re.search(f'\\b{re.escape(x.字)}\\b', 句) for x in 人們)):
        return []
    return [(段([(x.字, None), (' ', None), (_一個人(動), 位), (尾, 位 + len(動))]), [('主', x.字, 0)]) for x in 人們]
_每 = re.compile('^(?P<主>.+?) (?P<動>[a-z]+)(?P<中>(?: [A-Z][a-z]+| him| her| them)?) (?P<數>\\S+) of each(?P<類> (?:color|kind|type|one|size))?(?= |\\.|$)')

def 每樣(句: str, 帳) -> list:
    if (人 := 每人(句, 帳)):
        return 人
    m = _每.match(句)
    if not m:
        return []
    人們 = [x.號 for x in 帳.提過.values() if x.字 == m['主']] if m['主'][:1].isupper() and m['主'].lower() not in ('he', 'she', 'it', 'they') else [h for h, x in 帳.提過.items() if _代得上(m['主'], x)]
    有 = {p: 樣 for p in 人們 if len((樣 := _手上(帳, p))) > 1}
    if len(有) != 1:
        return []
    出 = []
    for 字, 事 in next(iter(有.values())):
        出.append((段([(句[:m.end('數')], 0), (' ', None), (字, None), (句[m.end():], m.end())]), [('物', 字, m.end('數') + 1)]))
    return 出
_前後者 = re.compile("\\b(?P<冠>[Tt]he) (?P<哪>former|latter)\\b(?!'s)")
_那些 = re.compile(' of (?:(?P<誰>hers|theirs|yours|mine)|the (?P<樣>[a-z]+) ones)\\b')

def _東西們(帳) -> list:
    from 描述入口 import _帳格
    有 = {h for f in 帳.事實 for _, o in _帳格(f) for h in 帳.可能是(o)}
    return [x for x in 帳.提過.values() if x.號 in 有 and x.類 != '人']

def 前後者(句: str, 帳) -> list:
    if not (m := _前後者.search(句)):
        return []
    if re.match(' [a-z]', 句[m.end():]):
        import 骨架
        if (t := next((t for t in 骨架._剖(句) if t.idx == m.end() + 1), None)) is None or t.tag_ == 'NN' or t.pos_ == 'ADJ':
            return []
    人 = [x for x in 帳.提過.values() if x.類 == '人' and x.字[:1].isupper() and (x.字 not in ('Former', 'Latter'))]
    物 = _東西們(帳)
    兩 = 人 if len(人) == 2 and len(物) == 1 else 物 if len(人) == 1 and len(物) == 2 else None
    if not 兩:
        return []
    是 = 兩[m['哪'] == 'latter']
    字 = 是.字 if 兩 is 人 else ('the ' if m.start() else 'The ') + 是.字
    return [(段([(句[:m.start()], 0), (字, m.start()), (句[m.end():], m.end())]), [])]

def 那些(句: str, 帳) -> list:
    m = _那些.search(句)
    物 = {x.字.split()[-1] for x in _東西們(帳)}
    源 = [w for d in 帳.行們 for w in re.findall('\\(文 物@\\d+ "([^"]+)"\\)', d) if _單(w.split()[-1]) in 物]
    if not m or len(物) != 1 or (not 源) or (not re.search('\\d|' + '|'.join(('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten')), 句[:m.start()])):
        return []
    字 = {'hers': 'her', 'theirs': 'their', 'yours': 'your', 'mine': 'my'}.get(m['誰']) or f"the {m['樣']}"
    return [(段([(句[:m.start()] + ' of ', 0), (字, m.start() + 4), (' ', None), (源[-1].split()[-1], None), (句[m.end():], m.end())]), [])]
_因 = re.compile('^Because (?P<甲>[^,]+), (?P<乙>[^,]+)\\.$')
_已 = re.compile('^Having (?P<動>[a-z]+) (?P<甲>[^,]+), (?P<主>(?:the )?[A-Za-z]+) (?P<乙>[^,]+)\\.$')

def 因為(句: str) -> list:
    if (m := _因.match(句)):
        return [(段([(m['甲'][0].upper() + m['甲'][1:], m.start('甲')), ('.', None)]), []), (段([(m['乙'][0].upper() + m['乙'][1:], m.start('乙')), ('.', None)]), [])]
    if (m := _已.match(句)) and (m['主'][0].isupper() or m['主'].startswith('the ') or m['主'] in ('he', 'she', 'they', 'it')):
        import 切先後
        import 詞形
        if (原 := (詞形.查動詞(m['動']) or {}).get('原形')):
            主 = m['主'][0].upper() + m['主'][1:]
            return [(段([(主, m.start('主')), (' ', None), (切先後._過去(原), m.start('動')), (' ', None), (m['甲'], m.start('甲')), ('.', None)]), [('主', m['主'], m.start('主'))]), (段([(主, m.start('主')), (' ', None), (m['乙'], m.start('乙')), ('.', None)]), [])]
    return []
_她有過 = re.compile('^(?P<前>.*\\bof )the (?P<中>\\S+ [a-z]+(?: [a-z]+)??)(?: that| which)? (?P<誰>he|she|they|[A-Z][a-z]+) (?:had|has|have|owned|had (?:made|baked|bought|picked|collected|grown|found|caught|drawn))(?P<後>(?: to [A-Z][a-z]+)?)\\.$')

def 她有過(句: str) -> list:
    from 補空格 import _性別
    m = _她有過.match(句)
    主 = m and re.match('([A-Z][a-z]+) ', m['前'])
    if not 主:
        return []
    誰, 主 = (m['誰'], 主[1])
    人們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 句)}
    if 誰[0].isupper():
        if 誰 != 主:
            return []
        的 = 誰 + "'s"
    else:
        性 = {'he': 'm', 'she': 'f'}.get(誰)
        if 性 is None or (主.lower() != 誰 and (_性別(主) not in (性, None) or any((_性別(w) == 性 for w in 人們 - {主})))):
            return []
        的 = {'he': 'his', 'she': 'her'}[誰]
    return [(段([(m['前'], 0), (的, m.start('誰')), (' ', None), (m['中'], m.start('中')), (m['後'], m.start('後')), ('.', None)]), [])]
_一個 = re.compile('^(?P<甲>One) (?P<後>(?:has|had|holds|held|contains|contained|carries|carried) .+?)(?:,? (?:and|while) (?P<乙>the other) (?P<後二>.+))?\\.$|^(?P<乙三>The other) (?P<後三>(?:has|had|holds|held|contains|contained|carries|carried) .+)\\.$')

def 一個另一個(句: str, 帳) -> list:
    if not (m := _一個.match(句)):
        return []
    群 = {o: 帳.提過[o].字 for f in 帳.事實 if f[0] == '量' and str(f[5]) == '2' for o in 帳.可能是(f[4]) if o in 帳.提過}
    if len(群) != 1:
        return []
    名 = _單(next(iter(群.values())).split()[-1])
    寫 = lambda 第, 位, 後, 後位: (段([(f'The {第} {名}', 位), (' ', None), (後, 後位), ('.', None)]), [('值', '1', 位)] if 第 == 'first' else [])
    if m['甲']:
        return [寫('first', 0, m['後'], m.start('後')), *([寫('second', m.start('乙'), m['後二'], m.start('後二'))] if m['乙'] else [])]
    return [寫('second', 0, m['後三'], m.start('後三'))]
_那個人 = re.compile('\\b(?P<冠>[Tt]he) (?P<誰>boy|girl|man|woman)\\b(?! (?:in|with|who|on|from|at)\\b)')

def 那個人(句: str, 帳) -> list:
    from 補空格 import _性別
    中 = list(_那個人.finditer(句))
    人 = [x for x in 帳.提過.values() if x.類 == '人']
    if not 中 or not 人 or any((not x.字[:1].isupper() or x.多 for x in 人)) or re.search('\\b[Aa]n? (?:boy|girl|man|woman)\\b', 句):
        return []
    要 = {'boy': 'm', 'man': 'm', 'girl': 'f', 'woman': 'f'}
    性 = {x.字: _性別(x.字) for x in 人}
    是 = {}
    for 別 in {要[m['誰']] for m in 中}:
        準 = [n for n, s in 性.items() if s == 別]
        候 = 準 + [n for n, s in 性.items() if s is None]
        if len(候) != 1 and (not (len(人) == 2 and len(準) == 1 and (len({要[m['誰']] for m in 中}) == 2))):
            return []
        是[別] = 準[0] if 準 else 候[0]
    if len(set(是.values())) != len(是):
        return []
    塊, 到 = ([], 0)
    for m in 中:
        塊 += [(句[到:m.start()], 到), (是[要[m['誰']]], m.start())]
        到 = m.end()
    return [(段([x for x in [*塊, (句[到:], 到)] if x[0]]), [])]
_總 = re.compile("^(?P<前>.*?)(?P<數>(?:[Hh]alf|\\S+(?: (?:third|quarter|fourth|fifth|sixth|eighth|tenth|percent)s?)?)) of (?P<的>the|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts|[A-Z][a-z]+'s) (?P<總>\\d+|[a-z]+(?:-[a-z]+)?) (?P<物>[a-z]+(?: [a-z]+)??)(?P<後>(?: (?:are|were|is|was|to|on|in|at|for|yesterday|today|away|into|from)\\b.*)?)\\.$")
_代主 = {'his': ('he', 'm'), 'her': ('she', 'f'), 'its': ('it', None), 'their': ('they', None)}

def 總數(句: str, 帳) -> list:
    from 讀者寫行 import 數們
    from 補空格 import _性別
    m = _總.match(句)
    if not m or 句.startswith(('How ', 'What ')):
        return []
    數 = {d.位: d for d in 數們(句)}
    總, 部 = (數.get(m.start('總')), 數.get(m.start('數')))
    前 = m['前'].strip()
    if not 總 or not 部 or (not str(總.值).isdigit()) or (部.值 is None) or re.search("\\b(?:than|least|most|about|almost|nearly|each|every|any|some|none|not|never|will|would|might|hoped?|wants?|wanted|plans?|planned|failed|going)\\b|n't", 前.lower()) or (len(數) != 2 + (前.lower() in ('all but', 'all except'))):
        return []
    物, 的 = (m['物'], m['的'].lower())
    誰 = re.match('((?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+)\\b', 前)
    名們 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 前) if w not in ('All', 'Only', 'Then', 'Later', 'Yesterday', 'Today', 'On', 'In')]
    if 的 == 'the':
        主 = None
    elif m['的'].endswith("'s"):
        主 = m['的'][:-2]
    elif not 誰 or 誰[1] in ('All', 'Only', 'Then', 'Later', 'Yesterday', 'Today', 'On', 'In'):
        return []
    else:
        代, 要 = _代主[的]
        主 = 誰[1]
        if 主.lower() in ('he', 'she', 'it', 'they'):
            主 = 主.lower()
            if 主 != 代:
                return []
        elif 要 is None or _性別(主) not in (要, None) or any((_性別(w) in (要, None) for w in 名們[1:])):
            return []
    import 詞形
    尾 = lambda w: 詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()
    是他 = lambda h: 主 is None or (h in 帳.提過 and (帳.提過[h].字 == 主 or (主.islower() and _代得上(主, 帳.提過[h]))))
    講過 = {str(f[5]) for f in 帳.事實 if f[0] == '量' and any((是他(h) for h in 帳.可能是(f[3]))) for o in 帳.可能是(f[4]) if o in 帳.提過 and 尾(帳.提過[o].字) == 尾(物)}
    if 講過 - {str(總.值)}:
        return []
    無總 = 段([(句[:m.start('總')], 0), (句[m.start('物'):], m.start('物'))])
    if 講過:
        return [(無總, [('值', str(總.值), m.start('總'))])]
    總段 = [(主[0].upper() + 主[1:], m.start('的') if m['的'].endswith("'s") else 0), (' had ', None)] if 主 else [('There are ', None)]
    return [(段([*總段, (總.字, m.start('總')), (' ', None), (物, m.start('物')), ('.', None)]), []), (無總, [])]

def _代得上(代: str, x) -> bool:
    from 補空格 import _性別
    from 讀者寫行 import 字表
    要 = 字表()['代名詞'].get(代.lower(), {})
    return not 要.get('性別') or _性別(x.字) == 要['性別']

def _手上(帳, 人: str) -> list:
    from 描述入口 import _換, _文們, _源們
    源 = _源們(帳.行們)
    事 = [_換(f, 帳.填) for f in 帳.事實]
    原 = {(f[3], f[4]): next((w for 格, _, w in _文們(源[f[1]]) if 格 == '物'), 帳.提過[f[4]].字) for f in 事 if f[0] == '量' and f[4] in 帳.提過}
    出 = []
    for (p, 物), 字 in 原.items():
        if p != 人:
            continue
        份 = [f for f in 事 if f[0] == '份' and f[3:5] == [p, 物]]
        if not 份:
            出.append((字, None))
        for f in 份:
            if ['性質', '非'] in f or f[5] in ('都', '都不') or ' ' in f[5]:
                return []
            出.append((f'{f[5]} {字}', f[1]))
    if any((f[0] in ('移轉', '取分') and 人 in f[3:5] and (f[5] not in {o for _, o in 原}) and (not any((帳.提過[f[5]].字.endswith(帳.提過[o].字) for _, o in 原 if f[5] in 帳.提過))) for f in 事)):
        return []
    return 出
_其中 = re.compile('^(?P<前>.+? (?P<物>[a-z]+)), (?:and )?(?P<數>\\S+(?: percent)?) of (?:which|whom|them) (?P<後>[a-z]+ .+)$|^(?P<前二>.+? [a-z]+), of (?:which|whom) (?P<後二>.+)$')
_共 = re.compile('^(?:Of|Out of|Among) (?:the |these |those )?(?P<總>\\S+ [a-z]+), (?P<後>.+ (?:are|were) .+)$')
_這些 = re.compile('^(?:Of|Out of|Among) (?P<群>(?:these|those|the) [a-z]+|them), (?P<數>\\S+(?: percent)?) (?P<後>[a-z]+ .+)$')

def 其中(句: str) -> list:
    if (m := _這些.match(句)):
        數 = m['數'][0].upper() + m['數'][1:]
        return [(段([(數, m.start('數')), (' of ', None), (m['群'], m.start('群')), (' ', None), (m['後'], m.start('後'))]), [])] if re.match('(?:are|were|can|do|have|like|play|speak|wear)\\b', m['後']) else []
    if (m := _共.match(句)):
        if not re.match('\\d', m['總']):
            return []
        return [(段([('There are ', None), (m['總'], m.start('總')), ('.', None)]), []), (_大(m['後'], m.start('後')), [])]
    if not (m := _其中.match(句)):
        return []
    if m['前二']:
        return [(段([(m['前二'], 0), ('.', None)]), []), (_大(m['後二'], m.start('後二')), [])]
    return [(段([(m['前'], 0), ('.', None)]), []), (段([(m['數'], m.start('數')), (' of them ', None), (m['後'], m.start('後'))]), [])]

def _大(字: str, 位: int):
    return 段([(字[0].upper() + 字[1:], 位)])

def 拆(句: str) -> list:
    段們 = 各人(句) or 其中(句)
    if not 段們:
        return 補(句)
    出 = []
    for s, 連 in 段們:
        小 = 補(str(s))
        出 += [(s, 連)] if len(小) == 1 else [(t, [*連, *c]) for t, c in 小]
    return 出
