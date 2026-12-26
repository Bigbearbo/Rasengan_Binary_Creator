# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 移轉字
import 詞形
from 基本 import 查
from 基本.查 import 字式
from 拆價 import 一筆錢, 元
from 補省略 import 段, 補
_每字 = '|'.join(sorted((w for w in 查.用處的字('每一個') if w.isascii() and w.isalpha())))
_比字 = '|'.join(sorted((w for w in 查.用處的字('比多少') if w.isascii())))
_人 = '(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+|(?:[Hh]is|[Hh]er|[Tt]he|[Tt]heir) [a-z]+'
_列 = f'(?P<列>(?:{_人})(?:, (?:{_人}))*,? and (?:{_人}))'
_各 = re.compile(f'(?:(?P<時>(?:Then|Later|Next|Finally|Now|Yesterday|Today|On [A-Z][a-z]+|At [a-z]+)),? )?(?:(?P<b>Both|(?:{_每字.title()}) of) )?{_列} (?:(?P<e>{_每字}|both|all) )?(?P<後>[a-z]+ .*\\d.*|[a-z]+ .+)$')
_不是各做各的 = re.compile('\\b(?:together|altogether|in total|in all|combined|other|than|as)\\b')

def _一個人(動: str) -> str:
    import 詞形
    if 動 == 'have':
        return 'has'
    表 = 詞形.動詞變化(動) or {}
    return 表['三'] if 表.get('三') and 表.get('過') != 動 and (詞形.動詞原形(動) == 動) else 動

def _切人(列: str, 起: int) -> list:
    return [(m[0], 起 + m.start()) for m in re.finditer(_人, 列)]
_一位 = '(?:[A-Z][a-z]+|(?:[Aa]n?|[Tt]he|[Oo]ne) [a-z]+)'
_依序 = re.compile(f'^(?P<a>{_一位}) and (?P<b>{_一位}) ' + '(?P<動>[a-z]+) (?P<甲>\\$?\\d[\\d.,]*(?= and )|[^\\s,]+ [a-z]+(?: [a-z]+)?) and (?P<乙>\\$\\d[\\d.]*|[^\\s,]+ [a-z]+(?: [a-z]+)?),? respectively\\.$')

def _單(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()
_給兩個 = [re.compile(f'^(?P<前>(?:On [A-Z][a-z]+, )?(?:{_人}) (?P<動>[a-z]+)) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+) (?:{_每字}) to {_列}\\.$'), re.compile(f'^(?P<前>(?:On [A-Z][a-z]+, )?(?:{_人}) (?P<動>[a-z]+)) {_列} (?P<量>\\S+ (?:[a-z]+ )?[a-z]+) (?:{_每字})\\.$')]

def _給兩個人(句: str) -> list:
    import 詞形
    m = next((m for 式 in _給兩個 if (m := 式.match(句))), None)
    if not m or (詞形.動詞原形(m['動']) or m['動']) not in _給人的動作 or m['量'][:1] == '$':
        return []
    return [(段([(m['前'], m.start('前')), (' ', None), (m['量'], m.start('量')), (' to ', None), (名, 位), ('.', None)]), [('到', 名, 位)]) for 名, 位 in _切人(m['列'], m.start('列'))]

def 各人(句: str) -> list:
    if (m := _依序.match(句)):
        省 = [(' ', None), (m['乙'].split(' ', 1)[1], m.start('乙') + m['乙'].index(' ') + 1)] if ' ' not in m['甲'] and m['甲'][0] != '$' else []
        return [(段([(m[人][0].upper() + m[人][1:], m.start(人)), (' ', None), (_一個人(m['動']), m.start('動')), (' ', None), (m[樣], m.start(樣)), *(省 if 樣 == '甲' else []), ('.', None)]), [('主', m[人], m.start(人))]) for 人, 樣 in (('a', '甲'), ('b', '乙'))]
    if (給 := _給兩個人(句)):
        return 給
    m = _各.match(句)
    尾各 = m and _尾各.match(m['後'])
    if not m or not (m['b'] or (m['e'] and m['e'] != 'all') or 尾各) or 句.rstrip().endswith('?'):
        return []
    if _不是各做各的.search(m['後']):
        return []
    出 = []
    動, 尾 = (尾各[1] + '.' if 尾各 else m['後']).split(' ', 1)
    for 名, 位 in _切人(m['列'], m.start('列')):
        塊 = [(名[0].upper() + 名[1:], 位), (' ', None), (_一個人(動), m.start('後')), (' ' + 尾, m.start('後') + len(動))]
        出.append((段(塊), [('主', 名, 位)]))
    return 出
_冠 = "(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[A-Z][a-z]+'s)"
_哪個 = '(?:[a-z]+|\\d+(?:st|nd|rd|th))'
_幾個東西 = re.compile(f'^(?P<冠>{_冠}) (?P<列>{_哪個}(?:, {_哪個})*,? and {_哪個}) (?P<物>[a-z]+)(?P<e> (?:{_每字}))? (?P<後>[a-z]+ .+)$')
_兩樣東西 = re.compile(f'^(?P<列>{_冠} {_哪個}(?: (?!(?:{_每字})\\b)[a-z]+)?(?:, {_冠} {_哪個}(?: (?!(?:{_每字})\\b)[a-z]+)?)*,? and (?i:{_冠}) {_哪個}(?: (?!(?:{_每字})\\b)[a-z]+)?)(?P<e> (?:{_每字}))? (?P<後>[a-z]+ .+)$')

def _是哪個(字: str, 物: str) -> bool:
    import 基本
    import 數詞
    import 螺旋語 as 語
    if 字 in 數詞.第幾 or 字[0].isdigit():
        return True
    行 = 基本.讀(f'The {字} {物} is here.')
    return any((d['修'] == 字 for d in 語.取欄(行, '修'))) and (not any((d['原字'] == 字 for d in 語.取欄(行, '詞'))))

def 有各(文: str) -> bool:
    return bool(re.search(f'\\b(?:{_每字})\\b', 文))

def 各樣(句: str) -> list:
    if 句.rstrip().endswith('?'):
        return []
    m = _幾個東西.match(句)
    if m and (not (_尾各.match(m['後']) or m['e'])) or (m and (not all((_是哪個(w, m['物']) for w in re.findall(_哪個, re.sub('\\band\\b', ' ', m['列'])))))):
        m = None
    同物 = bool(m)
    m = m or _兩樣東西.match(句)
    尾各 = m and _尾各.match(m['後'])
    if not m or not (m['e'] or 尾各) or _不是各做各的.search(m['後']):
        return []
    動, 尾 = (尾各[1] + '.' if 尾各 else m['後']).split(' ', 1)
    出 = []
    for x in re.finditer(_哪個 if 同物 else f'(?P<冠>(?i:{_冠})) {_哪個}(?: (?!and\\b)[a-z]+)?', m['列']):
        if x[0] == 'and':
            continue
        位 = m.start('列') + x.start()
        物 = 詞形.幹(m['物']) or m['物'] if 同物 else ''
        名塊 = [(m['冠'], m.start('冠')), (' ', None), (x[0], 位), (' ', None), (物, m.start('物'))] if 同物 else [(x[0][0].upper() + x[0][1:], 位)]
        頭 = (x[0], 位) if 同物 else (x[0].split(' ', 1)[1], 位 + x[0].index(' ') + 1)
        出.append((段([*名塊, (' ', None), (_一個人(動), m.start('後')), (' ' + 尾, m.start('後') + len(動))]), [('主', *頭)]))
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
_兩個都 = re.compile(f"^(?:Both(?: of them| (?:the )?(?P<群>[a-z]+s))?|(?i:{字式('做事的代名詞')}) both) (?P<動>[a-z]+)(?P<尾> .+)$")

def 兩個都(句: str, 帳) -> list:
    m = _兩個都.match(句)
    做的 = {帳.填.get(f[3], f[3]) for f in 帳.事實 if f[0] == '做率'}
    if not m or len(做的) != 2 or any(('+' in x or x not in 帳.提過 for x in 做的)) or (any((x.類 == '人' and h not in 做的 for h, x in 帳.提過.items())) and any((帳.提過[h].類 == '人' for h in 做的))):
        return []
    return [(段([('They ', None), (m['動'], m.start('動')), (m['尾'], m.start('尾'))]), [])]
_每 = 字式('每一個')
_各做多快 = re.compile(f"^(?:(?i:{_每}) of (?:the )?(?P<數二>\\S+) (?P<群二>[a-z]+)|(?P<數>\\S+) (?P<群>(?:(?!{_每} )[a-z]+ )?(?!{_每} )[a-z]+) {_每}) (?P<動>[a-z]+) (?P<後>\\S+ .*?\\b(?:{字式('一個')}|{_每}) {字式('一段時間')}\\b.*)\\.$")

def 每個多快(句: str) -> list:
    m = _各做多快.match(句)
    if not m or re.search(f"\\b(?:{字式('在跟別的比', '一起做')}|other|if|then|who|which|that|and)\\b", m['後']):
        return []
    import 詞形
    from 讀者寫行 import 數們
    格 = '二' if m['群二'] else ''
    群, 數 = (m['群' + 格], next((d for d in 數們(句) if d.位 == m.start('數' + 格)), None))
    一 = ' '.join([*群.split()[:-1], 詞形.幹(群.split()[-1])])
    if not 數 or not str(數.值).isdigit() or int(數.值) < 2 or (一 == 群):
        return []
    甲 = [('There are ', None), (m['數' + 格], m.start('數' + 格)), (' ', None), (群, m.start('群' + 格)), ('.', None)]
    乙 = [('Each ', None), (一, m.start('群' + 格)), (' ', None), (_一個人(m['動']), m.start('動')), (' ' + m['後'] + '.', m.start('後') - 1)]
    return [(段(甲), []), (段(乙), [])]
_幾天 = re.compile(f"^(?P<頭>[A-Za-z][A-Za-z ]*? [a-z]+) (?P<列>\\d[\\d.]*(?:,? \\d[\\d.]*)*,? and \\d[\\d.]*) (?P<物>[a-z]+(?: of [a-z]+)?) (?:on|in|over|during) (?P<幾>\\S+) (?:(?:different|consecutive|straight) )?(?P<段>{字式('一段時間', '一天裡的時段')})s\\.$")

def 幾天各多少(句: str) -> list:
    from 分數字 import _序
    from 數詞 import 個
    from 讀者寫行 import 數們
    m = _幾天.match(句)
    數 = list(re.finditer('\\d[\\d.]*', m['列'])) if m else []
    幾 = next((w for w, n in 個.items() if n == len(數)), '')
    if not 數 or not any((d.位 == m.start('幾') and str(d.值) == str(len(數)) for d in 數們(句))) or (not 幾):
        return []
    return [(段([(m['頭'], m.start('頭')), (' ', None), (n[0], m.start('列') + n.start()), (' ', None), (m['物'], m.start('物')), (f' on the {_序(詞)} ', None), (m['段'], m.start('段')), ('.', None)]), [('值', f'{len(數)}＝{len(數)}', m.start('幾'))] if i == 0 else [('主', m['頭'], m.start('頭'))]) for i, n in enumerate(數) for 詞 in [next((w for w, v in 個.items() if v == i + 1))]]
_給人的動作 = ('give', 'send', 'mail', 'sell', 'lend', 'hand')
_給 = '(?P<主>[A-Z][a-z]+|[A-Z][a-z]+ [a-z]+) (?P<動>[a-z]+)'
_給們 = [re.compile(f'^{_給} (?P<量>\\S+ (?:[a-z]+ ){{0,2}}[a-z]+) to each of (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>(?:[a-z]+ )?[a-z]+)\\.$'), re.compile(f'^{_給} each of (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>[a-z]+) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+)\\.$'), re.compile(f'^{_給} (?P<誰>(?:(?:his|her|their|the) )?)(?P<數>\\S+) (?P<群>[a-z]+) (?P<量>\\S+ (?:[a-z]+ )?[a-z]+) each\\.$')]

def _給幾人(句: str) -> list:
    import 文法部件
    import 詞形
    from 讀者寫行 import 數們
    m = next((m for 式 in _給們 if (m := 式.match(句))), None)
    if not m or (詞形.動詞原形(m['動']) or m['動']) not in _給人的動作 or 文法部件._是人(m['群'].split()[-1]) is not True:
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

def 一枚(句: str, 帳) -> list:
    import 數
    for m in re.finditer('\\b(?P<一>[Aa]|[Oo]ne) (?P<字>[a-z]+)(?=[.,]| (?:from|in|on|at|to|for|and|with|under|by)\\b(?! \\d))', 句):
        份 = next((str(n.值) for n in 數.吃數(句) if n.起 == m.start() and n.迄 == m.end() and ('/' in str(n.值))), '')
        if 份 and any((x.字 == m['字'] and x.類 != '單位' for x in 帳.提過.values())):
            return [(段([(句[:m.start()], 0), ('1', m.start()), (句[m.start('字') - 1:], m.start('字') - 1)]), [('值', f'1＝不是{份}', m.start())])]
    return []
_前後者 = re.compile("\\b(?P<冠>[Tt]he) (?P<哪>former|latter)\\b(?!'s)")
_那些 = re.compile(' of (?:(?P<誰>hers|theirs|yours|mine)|the (?P<樣>[a-z]+) ones)\\b')

def _東西們(帳) -> list:
    from 看表 import _帳格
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

def 那幾雙(句: str, 帳) -> list:
    import 數詞
    from 讀者寫行 import 字表
    後 = '|'.join(字表()['一組後面不是東西'])
    m = re.search(f'\\b(?P<幾>\\d+|another|{數詞.串(數詞.一到(20))})(?P<又>(?: (?:more|extra|additional|other))?) (?P<組>pair|dozen)(?P<多>s?)(?! and (?:\\d|{數詞.串(數詞.一到(20))}\\b))(?=[.,;]| (?:{後})\\b)', 句)
    if not m:
        return []
    說過 = {w.split(' of ')[-1] for d in 帳.行們 if (值 := re.search('\\(文 值@\\d+ "([^"]+)"\\)', d)) and re.search(f"\\b{m['組']}s?\\b", 值[1]) for w in re.findall('\\(文 物@\\d+ "([^"]+)"\\)', d)}
    if len({_單(w) for w in 說過}) != 1:
        return []
    物 = sorted(說過)[0]
    return [(段([(句[:m.end()], 0), (' of ' if m['組'] == 'pair' else ' ', None), (物, None), (句[m.end():], m.end())]), [])]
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

def _裡面的是() -> dict:
    import json
    from pathlib import Path
    return json.loads((Path(__file__).resolve().parent / '量少幾成.json').read_text(encoding='utf-8'))['裡面的是']
_幾個人的 = re.compile("^(?:The (?P<量>[a-z]+) (?:of|at|in) (?P<誰>(?:the|a|an) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z][a-z]+)*) (?P<是>was|is)|(?P<誰二>(?:The|A|An) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z][a-z]+)*)'s (?P<量二>[a-z]+) (?P<是二>was|is)|(?P<誰三>(?:The|A|An) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z][a-z]+)*) (?P<是三>had|has) an? (?P<量三>[a-z]+) of) (?P<數>\\d[\\d,]*)\\.$")

def 有幾個人(句: str) -> list:
    if not (m := _幾個人的.match(句)):
        return []
    尾 = next((x for x in ('', '二', '三') if m['誰' + x]))
    if (人 := _裡面的是().get(m['量' + 尾])) is None:
        return []
    誰 = re.sub('^(?:a|an|A|An) ', 'the ', m['誰' + 尾]) if 尾 != '三' else m['誰' + 尾]
    return [*([(句, [])] if 尾 != '三' else []), (段([(誰[0].upper() + 誰[1:], m.start('誰' + 尾)), (' ', None), ('had' if m['是' + 尾] in ('was', 'had') else 'has', m.start('是' + 尾)), (' ', None), (m['數'], m.start('數')), (' ', None), (人, m.start('量' + 尾)), ('.', None)]), [])]
_然後現在 = re.compile('^(?P<前>(?P<主>[A-Z][a-z]+(?: and [A-Z][a-z]+)?) [a-z]+\\b[^.]*?),? and (?:[a-z]+ )?(?:now (?P<有>has|have) (?P<後>[^,]+?)|(?P<有二>has|have) (?P<後二>[^,]+?) now)\\.$')

def 然後現在(句: str) -> list:
    if not (m := _然後現在.match(句)):
        return []
    尾, 主 = ('' if m['有'] else '二', m['主'])
    from 讀者寫行 import 字表
    誰 = 主.lower() if 主.lower() in 字表()['代名詞'] else 主
    return [(段([(m['前'], 0), ('.', None)]), []), (段([('Now ', None), (誰, None), (' ', None), (m['有' + 尾], m.start('有' + 尾)), (' ', None), (m['後' + 尾], m.start('後' + 尾)), ('.', None)]), [('主', 主, 0)])]
_做什麼賺 = re.compile('^(?P<前>.+ (?:made|earned|makes|earns) (?:\\$\\d[\\d,.]*|(?:(?:some|\\S*\\d|x) )?(?P<錢>[a-z]+)))(?: by| from)? [a-z]+ing(?: [a-z]+){0,2}\\.$')

def 做什麼賺的(句: str) -> list:
    from 文法部件 import 型別
    m = _做什麼賺.match(句)
    return [(段([(m['前'], 0), ('.', None)]), [])] if m and (not m['錢'] or '錢' in 型別(m['錢'])) else []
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

def 那些人(句: str, 帳) -> list:
    import 數詞
    import 文法部件
    from 補空格 import _性別
    from 讀者寫行 import 字表
    人 = [x for x in 帳.提過.values() if x.類 == '人']
    if len(人) < 2 or any((not x.字[:1].isupper() or x.多 for x in 人)):
        return []
    for m in re.finditer(f"\\b(?P<冠>[Tt]he|[Bb]oth(?: the)?) (?:(?P<幾>\\d+|{數詞.串(數詞.一到(10))}) )?(?P<誰>[a-z]+)\\b(?!'| (?:in|with|who|on|from|at)\\b)", 句):
        幾 = m['幾'] and (int(m['幾']) if m['幾'].isdigit() else 數詞.個[m['幾']]) or (2 if 'oth' in m['冠'] else 0)
        要 = next((性 for 性, 們 in 字表()['稱呼性別'].items() if _單(m['誰']) in 們), None)
        if m['誰'] == _單(m['誰']) or 幾 not in (0, len(人)) or (not (要 or (幾 and 文法部件.型別(m['誰']) in ('人', '一群人')))) or (要 and any((_性別(x.字) not in (要, None) for x in 人))):
            continue
        主, 受 = 字表()['那一群人的代名詞']
        前 = 句[:m.start()].rstrip().rpartition(' ')[2].lower()
        新 = 主.capitalize() if not 前 else 受 if 前 in ('of', 'for', 'by', 'between', 'to', 'from', 'with') else 主
        return [(段([x for x in [(句[:m.start()], 0), (新, m.start()), (句[m.end():], m.end())] if x[0]]), [('值', str(幾), m.start('幾'))] if m['幾'] else [])]
    return []
_總 = re.compile("^(?P<前>.*?)(?P<數>(?:[Hh]alf|\\S+(?: (?:third|quarter|fourth|fifth|sixth|eighth|tenth|percent)s?)?)) of (?P<的>the|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts|[A-Z][a-z]+'s) (?P<總>\\d+|[a-z]+(?:-[a-z]+)?) (?P<物>[a-z]+(?: [a-z]+)??)(?P<後>(?: (?:are|were|is|was|to|on|in|at|for|yesterday|today|away|into|from)\\b.*)?)\\.$")
_總後做 = re.compile('^(?P<前>)(?P<數>(?:Half|\\S+(?: (?:third|quarter|fourth|fifth|sixth|eighth|tenth|percent)s?)?)) of (?P<的>the) (?P<總>\\d+|[a-z]+(?:-[a-z]+)?) (?P<物>[a-z][a-z ]*?)(?P<後>)\\.$')
_代主 = {'his': ('he', 'm'), 'her': ('she', 'f'), 'its': ('it', None), 'their': ('they', None)}

def _哪個東西(句: str, m):
    import 接基本行
    import 螺旋語 as 語
    行們 = 接基本行.基本行(句)
    東 = next((w for d in 語.取欄(行們, '數') if d['位'] == str(m.start('總')) for w in 語.取欄(行們, '詞') if w['號'] == d['跟']), None)
    起, 底 = (m.start('物'), int(東['位']) + len(東['原字']) if 東 else -1)
    if not 起 < 底 <= m.end('物'):
        return m['物'] if m.re is _總 else None
    if 底 == m.end('物'):
        return m['物']
    做 = not m['前'] and any((d['位'] == str(底 + 1) for d in 語.取欄(行們, '動')))
    return 句[起:底] if 做 else None

def 總數(句: str, 帳) -> list:
    from 讀者寫行 import 數們
    from 補空格 import _性別
    m = _總.match(句) or _總後做.match(句)
    if not m or 句.startswith(('How ', 'What ')):
        return []
    數 = {d.位: d for d in 數們(句)}
    總, 部 = (數.get(m.start('總')), 數.get(m.start('數')))
    前 = m['前'].strip()
    if not 總 or not 部 or (not str(總.值).isdigit()) or (部.值 is None) or re.search("\\b(?:than|least|most|about|almost|nearly|each|every|any|some|none|not|never|will|would|might|hoped?|wants?|wanted|plans?|planned|failed|going)\\b|n't", 前.lower()) or (len(數) != 2 + (前.lower() in ('all but', 'all except'))):
        return []
    if (物 := _哪個東西(句, m)) is None:
        return []
    的 = m['的'].lower()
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
    from 看表 import _換, _文們, _源們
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

def _值(字: str) -> int:
    import 數詞
    return int(字) if 字.isdigit() else int(數詞.整數詞()[字.lower()])

@lru_cache(1)
def _各幾個式():
    import 數詞
    數 = f"(?:\\d+|{'|'.join(sorted(數詞.整數詞(), key=len, reverse=True))})"
    項 = f'{數} [a-z]+(?: (?!and\\b)[a-z]+)?'
    return (re.compile(f'^(?P<前>.*?\\b(?P<總>{數}) (?P<群>(?:[a-z-]+ ){{0,2}}[a-z]+)(?P<哪> in [a-z ]+?)?)(?:,|:| ?[(–—]| -) ?(?P<含>including |with )?(?P<列>{項}(?:, {項})*,?(?: and|,) {項})\\)?\\.$', re.I), re.compile(f'({數}) ([a-z]+(?: (?!and\\b)[a-z]+)?)', re.I), re.compile(f'^(?:Of (?:these|them|those)|Among (?:these|them|those)), (?={數} (?:are|were|is|was|have|had)\\b)', re.I), re.compile(f'^(?P<甲>(?P<a>{數}) (?:are|were) (?P<樣>[a-z]+)) and the other (?P<b>{數}) (?:are|were) not(?: (?P=樣))?\\.$', re.I))

def 一群裡各幾個(題: str) -> str:
    import 題文正規
    from 基本 import 換寫
    from 常識 import 集合
    from 概念.算機率 import _不會重疊
    from 詞網帳 import wn
    import 文法部件
    句們 = 題文正規.切句(題)
    if len(句們) < 2:
        return 題
    全句, 一項, 這些, 其他 = _各幾個式()
    出, 總 = ([], None)
    for s in 句們:
        if (m := 這些.match(s)):
            s = s[m.end():]
            s = s[0].upper() + s[1:]
        if 總 and (m := 其他.match(s)) and (_值(m['a']) + _值(m['b']) == 總):
            s = m['甲'] + '.'
        if (m := re.search('\\b(\\d+) (?:[a-z-]+ ){0,2}[a-z]+s\\b', s)):
            總 = int(m[1])
        m = 全句.match(s)
        if not m or re.search(f'\\b(?:{_每字}|{_比字}|of)\\b', s):
            出.append(s)
            continue
        *修, 頭 = m['群'].lower().split()
        項們 = []
        for 幾, 樣 in 一項.findall(m['列']):
            字 = 樣.lower().split()
            if len(字) > 1 and 字[-1] in ('ones', 頭):
                字 = 字[:-1]
            項們.append((幾, ' '.join(字)))
        樣們, 和 = ([w for _, w in 項們], sum((_值(n) for n, _ in 項們)))
        都形容 = all((' ' not in w and wn.synsets(w, 'a') and (not 換寫._是多數(w)) for w in 樣們))
        都是那種 = 和 == _值(m['總']) and (not m['含']) and all((換寫._是多數(w) and (集合.屬於(w, 頭)['值'] == 1 or ('人' in 文法部件.型別(頭) and 集合.屬於(w, 'person')['值'] == 1)) for w in 樣們))
        if 和 > _值(m['總']) or not (都形容 or 都是那種) or (都形容 and any((_不會重疊([x, w]) for x in 修 for w in 樣們))):
            出.append(s)
            continue
        過 = re.search('\\b(?:had|were|was|held|contained)\\b', m['前']) is not None
        們 = [f"{n} {(('was' if 過 else 'is') if _值(n) == 1 else 'were' if 過 else 'are')} {w}" for n, w in 項們]
        們[0] = 們[0][0].upper() + 們[0][1:]
        出 += [m['前'] + '.', ', '.join(們[:-1]) + ' and ' + 們[-1] + '.']
    return ' '.join(出) if 出 != 句們 else 題

@lru_cache(1)
def _幾盤式():
    import 數詞
    數 = f"(?:\\d+|{'|'.join(sorted((w for w in 數詞.整數詞() if w != 'one'), key=len, reverse=True))})"
    return (re.compile(f'\\b(?P<動>[a-z]+) (?P<幾>{數}) (?P<盤>[a-z]+) (?:of|with|containing) (?P<個>{數}) (?P<物>[a-z]+)(?:(?: in)? (?:{_每字}))?(?=\\.)', re.I), re.compile(f'\\b(?P<幾>{數}) of them\\b', re.I))

def 幾盤裡的(題: str) -> str:
    if ' them' not in 題 or '$' in 題:
        return 題
    import 文法部件
    import 詞形
    from 基本.查 import 動作是, 動作類
    if any((re.fullmatch(_每字, w) or '錢' in 文法部件.型別(w) or (詞形.動詞原形(w) or w) in 動作是('付錢') for w in re.findall('[a-z]+', 題.partition('.')[2]))):
        return 題
    盤式, 其中幾個 = _幾盤式()
    們 = [*盤式.finditer(題)]
    if len(們) != 1:
        return 題
    m = 們[0]
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    後 = 題[m.end():]
    提過 = [幹(w) for w in re.findall('[A-Za-z]+', 題[:m.start()] + 後)]
    幾, 個 = (_值(m['幾']), _值(m['個']))
    問 = [幹(w) for w in re.findall('[A-Za-z]+', 後[max(後.rfind('.'), 0):])]
    原 = 詞形.動詞原形(m['動'].lower()) or m['動'].lower()
    if 幹(m['盤']) in 提過 or 幹(m['物']) == m['物'].lower() or (幹(m['物']) not in 問 and 動作類(原) != '做出') or any((_值(x['幾']) <= 幾 for x in 其中幾個.finditer(後))):
        return 題
    return f"{題[:m.start()]}{m['動']} {幾 * 個} {m['物']}{後}"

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
_那麼多 = re.compile('\\b(?:(?P<倍>[Tt]wice|[Hh]alf|(?P<幾>\\d+|[a-z]+) times) that (?:many|much|number|amount)|(?P<同>the same (?:number|amount) of(?= [a-z]+\\.$)))\\b')

def 那麼多(句: str, 帳) -> list:
    import 數詞
    from fractions import Fraction
    from 基本.查 import 用處的字
    from 看表 import _帳格
    from 讀者寫行 import 數們
    m = _那麼多.search(句)
    if not m or (m['幾'] and (not m['幾'].isdigit()) and (m['幾'] not in 數詞.個)) or 句.rstrip().endswith('?') or _那麼多.search(句[m.end():]) or {*句[:m.start()].split()[-1:], *句[m.end():].split()[:1]} & {*用處的字('比多少'), 'plus', 'minus', 'as'} or re.match(' and \\d', 句[m.end():]):
        return []
    倍 = 1 if m['同'] else Fraction(數詞.倍數詞[m['倍'].lower()]) if not m['幾'] else int(m['幾']) if m['幾'].isdigit() else 數詞.個.get(m['幾'].lower(), 0)
    前, 物 = ([d for d in 數們(句[:m.start()]) if d.值 not in (None, 'x')], '')
    if not 前:
        事 = [f for f in 帳.事實 if f[0] not in ('源', '早於')]
        同句 = [f for f in 事 if f[1].split('.')[0] == 事[-1][1].split('.')[0]] if 事 else []
        if len(同句) != 1 or len((數 := [x for x in 同句[0][3:] if str(x).isdigit()])) != 1:
            return []
        東西 = [帳.提過[x].字 for x in 同句[0][3:] if x in 帳.提過 and 帳.提過[x].類 != '人' and any((o == x for _, o in _帳格(同句[0])))]
        if len(東西) != 1:
            return []
        值, 物 = (int(數[0]), ' ' + 東西[0])
    elif len(前) == 1 and str(前[0].值).isdigit():
        值 = int(前[0].值)
        物 = ' ' + w[1] if (w := re.match(' ([a-z]+s)\\b', 句[前[0].位 + len(前[0].字):])) else ''
    else:
        return []
    if (積 := (值 * 倍)) != int(積):
        return []
    if re.match(' [a-z]*(?<!to)(?<!on)(?<!in)(?<!at)s\\b(?! )?', 句[m.end():]) and (not re.match(' (?:this|towards)\\b', 句[m.end():])):
        物 = ''
    新 = 段([(句[:m.start()], 0), (f'{int(積)}', m.start()), (物, None), (句[m.end():], m.end())])
    return [(新, [('值', f'{int(積)}＝{值}×{倍}', m.start())])]
_想買 = re.compile(f'^(?P<主>I|[A-Z][a-z]+(?: and [A-Z][a-z]+)?) (?P<想>[a-z]+(?: like)?) to (?P<買>[a-z]+) (?P<冠>an?|the) (?:(?P<價>{一筆錢}) (?P<物>[a-z]+(?: [a-z]+)?)|(?P<物二>[a-z]+(?: [a-z]+)?) (?:that|which) (?P<值>[a-z]+) (?P<價二>{一筆錢}))(?:,? (?:and|but) (?:[a-z]+ )??(?P<有>(?:already |only |now |currently )*(?:has|have|had) [^,]+))?\\.$')
_想買倒 = re.compile(f'^The (?P<物>[a-z]+(?: [a-z]+)?) (?:that |which )?(?P<主>[a-z]+|I|[A-Z][a-z]+) (?P<想>[a-z]+) to (?P<買>[a-z]+) (?P<值>[a-z]+) (?P<價>{一筆錢})\\.$')

def _是想買(m) -> bool:
    from 基本 import 查
    from 讀者寫行 import 字表
    from 拆價 import _說標價
    return m['買'] in 查.動作是('買') and (詞形.動詞原形(m['想'].split()[0]) in {*字表()['想做還沒做的動作'], 'plan'} or m['想'].endswith(' like')) and (not m['值'] or _說標價(f"that {m['值']} "))

def 想買的(句: str) -> list:
    倒 = _想買倒.match(句)
    m = 倒 or _想買.match(句)
    if not m or not _是想買(m):
        return []
    二 = '二' if not 倒 and (not m['物']) else ''
    物, 價, 位 = (m['物' + 二], 元(m['價' + 二]), m.start('物' + 二))
    標價 = 段([('The ', None), (物, 位), (' is ', None), (價, m.start('價' + 二)), ('.', None)])
    if 倒:
        主 = m['主'][0].upper() + m['主'][1:]
        return [(段([(主, m.start('主')), (' ', None), (句[m.start('想'):m.end('買')], m.start('想')), (' a ', None), (物, 位), ('.', None)]), []), (標價, [])]
    出 = [(段([(句[:m.end('冠')], 0), (' ', None), (物, 位), ('.', None)]), []), (標價, [])]
    if m['有']:
        出.append((段([(m['主'], 0), (' ', None), (m['有'], m.start('有')), ('.', None)]), [('主', m['主'], 0)]))
    return 出
_存了 = re.compile(f'^(?P<主>I|[A-Z][a-z]+) (?P<有>has|have) (?:already |so far )?(?P<存>[a-z]+) (?:up )?(?P<錢>{一筆錢})(?: so far| already)?\\.$')

def 存了的(句: str, 帳) -> list:
    m = _存了.match(句)
    if not m or 詞形.動詞原形(m['存']) != 'save' or any((帳.提過[o].類 == '錢' for f in 帳.事實 if f[0] in ('量', '移轉') for o in f[3:6] if o in 帳.提過)):
        return []
    return [(段([(m['主'], 0), (' ', None), (m['有'], m.start('有')), (' ', None), (m['錢'], m.start('錢')), ('.', None)]), [])]
_運進 = re.compile('\\b(?:shipped|trucked|hauled|delivered) in (?=(?:an? |another |some )?(?:new |more )?\\d)')

def 運進來(句: str) -> list:
    m = _運進.search(句)
    return [(段([(句[:m.start()], 0), ('brought in ', m.start()), (句[m.end():], m.end())]), [])] if m else []
_問有幾人 = re.compile("What (?:is|was) (?:the (?P<量>[a-z]+)(?: (?:of|at|in) (?P<哪>(?:the )?[a-z]+(?: [a-z]+)?))?|(?:the |its )?(?:[a-z]+'s )?(?P<量二>[a-z]+))(?P<尾> now| today| currently| at the end)?\\?")

def 問的是幾個人(題: str) -> str:
    頭, 段落 = (re.match('(?s)(.*?)([^.?!]*\\?)\\s*$', 題.strip()), None)
    if not 頭 or not (問 := _問有幾人.fullmatch(頭[2].strip())):
        return 題
    人 = _裡面的是().get(問['量'] or 問['量二'])
    for 句 in re.split('(?<=\\.) +', 頭[1].strip()):
        if (m := _幾個人的.match(句)) and _裡面的是().get(m['量'] or m['量二'] or m['量三']) == 人:
            段落 = re.sub('^(?:a|an|the|The|A|An) ', 'the ', m['誰'] or m['誰二'] or m['誰三'])
    if 段落 and 問['哪'] and (段落.split()[-1].lower() not in 問['哪'].split()):
        return 題
    if not 人 or not 段落 or (not re.search(f'\\b\\d+ (?:new |more |other |old )?{人}\\b', 頭[1].partition('.')[2])):
        return 題
    return f"{頭[1].strip()} How many {人} {('did' if ' was ' in 頭[2] else 'does')} {段落} have{問['尾'] or ' now'}?"
_弄來加上 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:more |new )?[a-z]+(?: [a-z]+)?) (?P<是>are|were) (?P<動>[a-z]+) and (?:then )?(?P<加>added(?: to [a-z ]+)?)\\.$')

def 弄來加上的(句: str) -> list:
    from 基本.查 import 動作是
    m = _弄來加上.match(句)
    if not m or not ((原 := 詞形.動詞原形(m['動'])) in 動作是('買') or 原 in 移轉字.字['從別人手上'] or 原 in 移轉字.字['送進來']['in']):
        return []
    if ' to ' in m['加']:
        return []
    return [(段([(m['前'], 0), (f" {m['是']} ", m.start('是') - 1), (m['加'], m.start('加')), ('.', None)]), [])]
_看到 = re.compile('^(?P<主>(?:An? |The )?[A-Za-z]+) (?P<動>[a-z]+) (?P<數物>\\d+ (?:[a-z]+ )?(?P<物>[a-z]+)) (?P<在>in|on|at) (?P<冠>an?|the) (?P<處>[a-z]+(?: [a-z]+)?)\\.$')

def 看到那裡有(句: str) -> list:
    from 文法部件 import 型別
    from 概念.集合帳 import _只是看
    m = _看到.match(句)
    if not m or not _只是看(詞形.動詞原形(m['動'])) or '時間' in 型別(m['處'].split()[-1]) or (not {*型別(m['物'])} & {'人', '動物', '一群人'} and 詞形.幹(m['物']) in ('', None, m['物'])):
        return []
    return [(句, []), (段([('There were ', None), (m['數物'], m.start('數物')), (' ', None), (m['在'], m.start('在')), (' the ', None), (m['處'], m.start('處')), ('.', None)]), [])]
_剩下幾個 = re.compile('^(?P<前>(?P<主>[A-Z][a-z]+) [^,]*\\d[^,]*), leaving (?:(?:him|her|them|it|[A-Z][a-z]+) with )?(?P<剩>\\d+ [a-z]+(?: [a-z]+)?)\\.$')

def 做完剩幾個(句: str) -> list:
    m = _剩下幾個.match(句)
    if not m:
        return []
    from 讀者寫行 import 字表
    誰 = m['主'].lower() if m['主'].lower() in 字表()['代名詞'] else m['主']
    return [(段([(m['前'], 0), ('.', None)]), []), (段([('Now ', None), (誰, None), (' has ', None), (m['剩'], m.start('剩')), ('.', None)]), [('主', m['主'], 0)])]
_一筆什麼 = re.compile('^(?P<前>.*\\b(?P<動>[a-z]+)) an? (?:(?P<錢>PLACE) (?P<名>[a-z]+)|(?P<名二>[a-z]+) of (?P<多少>PLACE|\\d+(?: [a-z]+)?))(?P<尾>(?: (?:at|in|on|from) [a-z ]+)?)\\.$'.replace('PLACE', 一筆錢))

def 收到一筆(句: str) -> list:
    from 基本 import 查
    m = _一筆什麼.match(句)
    if not m or (詞形.動詞原形(m['動']) not in ('get', 'receive', 'earn') and 詞形.動詞原形(m['動']) not in 查.動作是('收到')):
        return []
    from 移轉字 import 字
    名 = m['名'] or m['名二']
    if 名 not in 字['一筆']:
        return []
    多, 位 = (元(m['錢']), m.start('錢')) if m['錢'] else (m['多少'], m.start('多少'))
    return [(段([(m['前'], 0), (' ', None), (多, 位), (m['尾'], m.start('尾')), ('.', None)]), [])]
_也一樣 = re.compile('^(?P<前>(?P<主>[A-Z][a-z]+) (?P<後>[a-z]+ [^,]*\\d[^,]*?)),? and (?:(?P<誰>[A-Z][a-z]+) did the same|so did (?P<誰二>[A-Z][a-z]+)|(?P<誰三>[A-Z][a-z]+) did(?: so)? too)\\.$')
_不為什麼 = re.compile('^(?P<前>[^,]*\\d[^,]*?),? (?:because|since) (?!of )(?:[A-Za-z]+) (?P<動>[a-z]+)[^\\d,]*\\.$')
_沒人 = re.compile('^(?P<前>.*\\d.*?),? (?:and|but) (?:nobody|no one|no one else|none) [^\\d,]*\\.$')
_剩下以後 = re.compile('^(?P<主>[A-Z][a-z]+) (?:was|were) (?P<留>[a-z]+) with (?P<剩>\\d+ [a-z]+) after (?P<動>[a-z]+ing) (?P<後>[^,]+)\\.$')

def 也一樣(句: str) -> list:
    m = _也一樣.match(句)
    if not m:
        return []
    誰 = next((x for x in ('誰', '誰二', '誰三') if m[x]))
    from 讀者寫行 import 數們
    做 = 段([(m[誰], m.start(誰)), (' ', None), (m['後'], m.start('後')), ('.', None)])
    return [(段([(m['前'], 0), ('.', None)]), []), (做, [('值', str(d.值), m.start('後') + d.位) for d in 數們(m['後'])[:1]])]

def 拿掉原因(句: str) -> list:
    m = _不為什麼.match(句)
    m = m if m and 詞形.查動詞(m['動']) else _沒人.match(句)
    return [(段([(m['前'], 0), ('.', None)]), [])] if m else []

def 做完還有(句: str) -> list:
    import 切先後
    from 讀者寫行 import 字表
    m = _剩下以後.match(句)
    if not m or 詞形.動詞原形(m['留']) != 'leave' or (not (原 := 詞形.動詞原形(m['動']))):
        return []
    誰 = m['主'].lower() if m['主'].lower() in 字表()['代名詞'] else m['主']
    return [(段([(m['主'], 0), (' ', None), (切先後._過去(原), m.start('動')), (' ', None), (m['後'], m.start('後')), ('.', None)]), []), (段([('Now ', None), (誰, None), (' has ', None), (m['剩'], m.start('剩')), ('.', None)]), [('主', m['主'], 0)])]
_每人, _每天 = (' each', ' every day')

def 換普通說法(句: str) -> list:
    for 式, 換 in (('(?<=[a-z]) apiece(?=\\.$)', _每人), ('(?<=[a-z]) daily(?=\\.$)', _每天), ('^All of (?:them|the [a-z]+) (?P<是>were|are) (?P<動>[a-z]+) except (?P<剩>\\d+)(?: of them| [a-z]+)?\\.$', None)):
        if (m := re.search(式, 句)):
            if 換 is None:
                return [(段([('All but ', 0), (m['剩'], m.start('剩')), (' of them ', None), (m['是'], m.start('是')), (' ', None), (m['動'], m.start('動')), ('.', None)]), [])]
            return [(段([(句[:m.start()], 0), (換, m.start()), (句[m.end():], m.end())]), [])]
    return []
_幾個什麼樣的 = re.compile('^(?P<前>.*\\b\\d+ (?P<樣>[a-z]+)) ones(?P<後>[^\\d]*)\\.$')

def 幾個什麼樣的(句: str, 帳) -> list:
    m = _幾個什麼樣的.match(句)
    源 = [w for d in 帳.行們 for w in re.findall('\\(文 物@\\d+ "([^"]+)"\\)', d)]
    if not m or len({_單(w.split()[-1]) for w in 源}) != 1:
        return []
    return [(段([(m['前'], 0), (' ', None), (源[-1].split()[-1], None), (m['後'], m.start('後')), ('.', None)]), [])]
_加入他們 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:more |new |other )?[a-z]+) (?P<動>joins?|joined) (?:them|in|the [a-z]+)\\.$')
_走去做 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:of the |of them )?[a-z]*) (?P<動>[a-z]+(?: off| inside| outside)?) to (?P<做>[a-z]+)(?P<後>[^\\d]*)\\.$')
_來做 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:more |new |other )?[a-z]+) (?P<動>come|came|come over|came over) to (?P<做>[a-z]+)(?P<後>[^\\d]*)\\.$')
_走回 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?\\d+ (?:of the |of them )?[a-z]*) (?P<動>go|went|walk|walked|return|returned|head|headed|run|ran) (?:back )?to (?P<處>the|their|its|his|her) (?P<哪>[a-z]+(?: [a-z]+)?)\\.$')
_走了 = (' leave', ' left')

def 走掉加進來(句: str) -> list:
    from 文法部件 import 型別
    from 移轉字 import 字
    if (m := _加入他們.match(句)):
        return [(段([(m['前'], 0), (' came' if m['動'] == 'joined' else ' come', m.start('動') - 1), ('.', None)]), [])]
    for 式, 現, 過 in ((_走去做, *_走了), (_來做, ' come', ' came')):
        if (m := 式.match(句)) and (現 == ' come' or 詞形.動詞原形(m['動'].split()[0]) in {*字['走去'], 'leave'}) and (m['做'] not in ('the', 'a', 'an', 'their', 'his', 'her', 'its', 'my', 'another')) and (詞形.動詞原形(m['做']) == m['做'] or '動作' in 型別(m['做'])) and (not {*型別(m['做'])} & {'地方', '時間'}):
            return [(段([(m['前'], 0), (過 if 詞形.動詞原形(m['動'].split()[0]) != m['動'].split()[0] else 現, m.start('動') - 1), ('.', None)]), [])]
    if (m := _走回.match(句)) and ' back to ' in 句[m.start('動'):] + ' ':
        return [(段([(m['前'], 0), (' went to ' if 詞形.動詞原形(m['動']) != m['動'] else ' go to ', m.start('動') - 1), (m['處'], m.start('處')), (' ', None), (m['哪'], m.start('哪')), ('.', None)]), [])]
    return []
_問還在 = re.compile('How many (?P<物>[a-z]+(?: [a-z]+)?) are (?:(?P<還>still) )?(?:(?P<做>[a-z]+ing)(?P<處>(?: (?:in|on|at) the [a-z]+)?)|(?P<處二>(?:in|on|at) the [a-z]+(?: [a-z]+)?))(?P<尾> now)?\\?')

def 問還在的有幾個(題: str) -> str:
    頭 = re.match('(?s)(.*?)([^.?!]*\\?)\\s*$', 題.strip())
    m = 頭 and _問還在.fullmatch(頭[2].strip())
    if not m or not (m['還'] or (m['尾'] and m['做'])):
        return 題
    前 = 頭[1].strip()
    if not m['做']:
        return f"{前} How many {m['物']} are {m['處二']} now?"
    說過 = re.compile(f"\\b(?P<有>There (?:are|were) \\d+ {re.escape(m['物'])}) {m['做']}(?P<處>[^.]*)\\.")
    if not (有 := 說過.search(前)) or re.search(f'\\d+ (?:of the |of them |more )?[a-z]* ?(?:are|were|start|started|begin|began) ', 前[有.end():]):
        return 題
    前 = f"{前[:有.start()]}{有['有']}{有['處']}.{前[有.end():]}"
    return f"{前} How many {m['物']} are there now?"
_果因 = re.compile('^(?P<果>(?P<主>[A-Z][a-z]+) (?P<動>[a-z]+) [^,]*\\d[^,]*?),? (?:because|since) (?P<因主>[A-Za-z]+) (?P<因>[a-z]+ [^,]*\\d[^,]*|[^,]*\\d[^,]*)\\.$')

def 先因後果(句: str) -> list:
    from 讀者寫行 import 字表
    m = _果因.match(句)
    if not m or not 詞形.查動詞(m['因'].split()[0]) or (not 詞形.查動詞(m['動'])):
        return []
    有 = 詞形.動詞原形(m['動']) == 'have'
    因主 = m['主'] if 字表()['代名詞'].get(m['因主'].lower(), {}).get('性別') else m['因主'][0].upper() + m['因主'][1:]
    果 = 段([('Now ', None), (m['果'], 0), ('.', None)]) if 有 and 詞形.動詞原形(m['動']) != m['動'] and (' now' not in m['果']) and (m['動'] != 'had') else 段([(m['果'], 0), ('.', None)])
    return [(段([(因主, m.start('因主')), (' ', None), (m['因'], m.start('因')), ('.', None)]), [('主', m['主'], 0)] if 因主 == m['主'] else []), (果, [])]

def 因果排好(題: str) -> str:
    import 題文正規
    if not re.search('\\b(?:because|since) ', 題):
        return 題
    return ' '.join((' '.join((str(x) for x, _ in 先因後果(句))) or 句 for 句 in 題文正規.切句(題)))
_裝滿幾個 = re.compile('^(?P<前>(?:[A-Z][a-z]+,? )?(?:[Tt]he )?[A-Za-z]+) (?P<動>packs|packed|pack|loads|loaded|stuffs|stuffed) (?P<幾>\\d+ [a-z]+) with (?P<裝>\\d+ [a-z]+(?: [a-z]+)? (?P<每>[a-z]+))\\.$')

def 裝滿幾個(句: str) -> list:
    from 基本.查 import 用處的字
    m = _裝滿幾個.match(句)
    if not m or m['每'] not in 用處的字('每一個'):
        return []
    換 = 'filled' if m['動'].endswith('ed') else 'fills' if m['動'].endswith('s') else 'fill'
    return [(段([(m['前'], 0), (' ', None), (換, m.start('動')), (' ', None), (m['幾'], m.start('幾')), (' with ', None), (m['裝'], m.start('裝')), ('.', None)]), [])]
_一袋多重 = re.compile('\\b(?P<幾>an?|the|one|two|three|four|five|six|seven|eight|nine|ten|\\d+) (?P<多>\\d+(?:\\.\\d+)?)-(?P<單>[a-z]+) (?P<袋>[a-z]+) of (?P<物>[a-z]+)\\b')
_每袋 = re.compile(f"\\b(?P<幾>two|three|four|five|six|seven|eight|nine|ten|\\d+) (?P<們>(?P<袋>[a-z]+?)e?s) of (?P<物>[a-z]+)\\. (?i:{字式('每一個')}) (?P=袋) (?:weighs|weighed|holds|held|contains|contained|has|had) (?P<多>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+?)s?(?: of (?P=物))?\\. ")

def _每袋多重(題: str) -> str:
    m = _每袋.search(題)
    if not m or m['物'] in (m['單'], m['單'] + 's') or re.search(f"\\b(?:{字式('每一個')})\\b", 題[m.end():]) or (not re.search(f"\\b\\d+(?:\\.\\d+)? {m['單']}s?\\b", 題[m.end():])) or (not re.search(f"How many {m['單']}s\\b[^.?]*\\?\\s*$", 題)):
        return 題
    return f"{題[:m.start()]}{m['幾']} {m['多']}-{m['單']} {m['們']} of {m['物']}. {題[m.end():]}"

def 一袋多重換成多少(題: str) -> str:
    import 數詞
    import 題文正規
    題 = _每袋多重(題)
    們 = list(_一袋多重.finditer(題))
    if not 們:
        return 題
    問 = 題文正規.切句(題)[-1].lower()
    換 = 題
    for m in reversed(們):
        單複 = m['單'] + 's'
        if 單複 not in re.findall('[a-z]+', 問) or len(re.findall(f"\\b{re.escape(詞形.幹(m['袋']) or m['袋'])}(?:s|es)?\\b", 題)) > sum(((詞形.幹(x['袋']) or x['袋']) == (詞形.幹(m['袋']) or m['袋']) for x in 們)):
            return 題
        字 = m['幾'].lower()
        幾 = int(字) if 字.isdigit() else 1 if 字 in ('a', 'an', 'the') else 數詞.個[字]
        from fractions import Fraction
        共 = Fraction(m['多']) * 幾
        前 = re.sub('\\bopen(?:s|(ed))? $', lambda k: 'had ' if k[1] else 'has ', 換[:m.start()])
        換 = f"{前}{(共 if 共.denominator == 1 else float(共))} {單複} of {m['物']}{換[m.end():]}"
    if len({m['物'] for m in 們}) == 1:
        換 = re.sub(f"(How many {們[0]['單']}s)(?= (?:are|is|does|do|did|has|have)\\b)(?=[^.?]*\\?\\s*$)", f"\\1 of {們[0]['物']}", 換)
    return 換

def 上半場(題: str) -> str:
    return re.sub('\\b(in the (?:first|second)) half(?=[.,?!]| and\\b| [a-z]+ in the )', '\\1 game', 題)
