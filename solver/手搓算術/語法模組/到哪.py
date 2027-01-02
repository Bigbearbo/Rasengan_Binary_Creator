# -*- coding: utf-8 -*-
import re
from collections import namedtuple
from functools import lru_cache
import 螺旋語 as 語
指的 = namedtuple('指的', '向 原文 剩 動 名 數 物 人 誰 問誰 修 幾件 去 剛好', defaults=('', False))
看到 = namedtuple('看到', '點 段 因', defaults=('',))

@lru_cache(None)
def 是這個動作(名: str, 動: str) -> bool:
    import 詞形
    from 詞網帳 import wn
    if 名.endswith('ing') and 詞形.動詞原形(名) == 動:
        return True
    if any((詞形.動詞原形(w) == 動 for s in wn.synsets(名, 'n')[:4] for w in re.findall('\\bact of ([a-z]+ing)\\b', s.definition()))):
        return True
    常 = wn.synsets(動, 'v')[:1]
    for k, s in enumerate(wn.synsets(名, 'n')[:4]):
        for l in (l for x in (s, *s.hypernyms()) for l in x.lemmas()):
            if l.name().endswith('ing') and 詞形.動詞原形(l.name()) == 動 or any((k == 0 and r.synset() in 常 and (r.synset().lexname() == 'verb.possession') or r.name().lower() == 動 for r in l.derivationally_related_forms() if r.synset().pos() == 'v')):
                return True
    上 = {h for x in wn.synsets(動, 'v')[:3] for h in (x, *x.hypernyms()) if h.lexname() == 'verb.motion'}
    return any((l.name().lower() == 名 for h in 上 for l in h.lemmas())) and bool(wn.synsets(名, 'n'))

def _幾點以前(問句: str, 問動: str, 角: list, 數們: list, 向們):
    from 看表 import 鐘點
    中 = [(向, r['依據'], d) for r in 角 if r['號'] == 問動 and r['角色'] == '時' and (向 := 向們(r['依據'])) for d in 數們 if d['跟'] == r['誰'] and d['值'] != 'x']
    if len(中) != 1:
        return None
    向, 依, d = 中[0]
    起, 止 = (問句.lower().rfind(依.lower(), 0, int(d['位'])), len(問句.rstrip('?？ ')))
    名 = 鐘點(問句[int(d['位']):止])
    if 起 <= 0 or not 名:
        return None
    return 指的(向, 問句[起:止], 問句[:起].rstrip() + '?', '', 名, [], [], [], '', '', [], '')

def 指(問句: str):
    import 接基本行
    from 基本.查 import 字的用處
    from 讀者寫行 import 字表
    行 = 接基本行.基本行(問句)
    取 = lambda 種: 語.取欄(行, 種)
    角, 動, 字們 = (取('角'), {d['號']: d for d in 取('動')}, 取('字'))
    詞 = {d['號']: d for d in 取('詞')}
    問的 = {d['跟'] for d in 取('數') if d['值'] == 'x'}
    問動 = {r['號'] for r in 角 if r['誰'] in 問的 and r['角色'] == '受'}
    問動 = 問動 or {r['號'] for r in 角 if r['誰'] in 問的 and r['角色'] == '主' and any((d['號'] == r['號'] and d['類'] == '是' for d in 取('類')))}
    if len(問動) != 1 or not 問動 <= {*動}:
        return None
    問動 = 問動.pop()
    向們 = lambda 依: next((u for u in ('往前', '往後') if u in 字的用處(依)), '')
    if (鐘 := _幾點以前(問句, 問動, 角, 取('數'), 向們)):
        return 鐘
    中 = [(向們(d['原字']), d['原字'], d['對誰'] if d['號'] == 問動 else d['號']) for d in 取('連') if d['怎麼連'] == '早於' and 問動 in (d['號'], d['對誰'])]
    中 += [(向們(r['依據']), r['依據'], r['誰']) for r in 角 if r['號'] == 問動 and r['角色'] == '時' and (r['誰'] in 詞)]
    中 = [x for x in 中 if x[0]]
    if not 中:
        中 = [('往前', r['依據'], r['誰']) for r in 角 if r['號'] == 問動 and r['誰'] in 詞 and (r['依據'].lower() in 字表()['剛好那個時候']) and (r['角色'] in ('時', '處')) and (詞[r['誰']]['原形'].lower() not in {*字表()['不用說過的時候'], *字表()['哪天的字']})][:1]
        剛好 = 中[0][1] if 中 else ''
    else:
        剛好 = ''
    接 = [int(d['位']) for d in 字們 if 中 and d['原字'].lower() == 中[0][1].lower()]
    if len(中) == 1 and (not 接) and (中[0][2] in 詞) and 詞[中[0][2]]['位']:
        接 = [x for x in [問句.lower().rfind(中[0][1].lower(), 0, int(詞[中[0][2]]['位']))] if x >= 0]
    if len(中) != 1 or len(接) != 1:
        return None
    向, _, 那 = 中[0]
    那是動 = 那 in 動
    幾件 = '' if 那是動 else next((d['值'] for d in 取('數') if d['跟'] == 那 and d['怎麼跟'] == '幾個'), '全部' if 詞[那]['單複'] == '多' else '')
    if 幾件 and 詞 and _是時間(詞[那]['原形'].lower() if not 那是動 else ''):
        return None
    起, 止 = (接[0], len(問句.rstrip('?？ ')))
    if not 動[問動]['位']:
        return None
    if 起 < int(動[問動]['位']):
        止 = 問句.rfind(',', 起, min((int(d['位']) for d in 取('數') if d['值'] == 'x' and d['位']), default=0))
        if 止 < 0:
            return None
        剩 = 問句[止 + 1:].strip()
        剩 = 剩[:1].upper() + 剩[1:]
    else:
        頭 = 問句[:起].rstrip().split()
        while 頭 and any((d['原字'] == 頭[-1] and int(d['位']) > int(動[問動]['位']) for d in 字們)) and _是副詞(頭[-1]):
            頭.pop()
        剩 = ' '.join(頭) + '?'
    剩 = re.sub('\\b(were|are) present\\?$', '\\1 there?', 剩)
    裡 = lambda 號: 起 <= int((詞.get(號) or {'位': -1})['位'] or -1) < 止
    數 = [d['值'] for d in 取('數') if d['值'] != 'x' and d['位'] and (起 <= int(d['位']) < 止) and (d['怎麼跟'] == '幾個' or (那是動 and d['怎麼跟'] == '省略')) and (那是動 or d['跟'] != 那)]
    物 = [d['原形'] for r in 角 if 那是動 and r['號'] == 那 and (r['角色'] == '受') and (d := 詞.get(r['誰']))]
    人 = [d['原字'] for k, d in 詞.items() if d['型別'] == '人' and 裡(k)]
    代 = {d['號']: d['原字'] for d in 取('代')}
    其他 = {d['號']: d['原字'] for d in 字們}
    字 = lambda 號: (詞.get(號) or {}).get('原字') or 代.get(號) or 其他.get(號, '')
    主 = lambda 號: next((字(r['誰']) for r in 角 if r['號'] == 號 and r['角色'] == '主'), '')
    誰 = 主(那) if 那是動 else next((字(r['誰']) for r in 角 if r['號'] == 那 and r['角色'] == '屬'), '')
    次們 = {k for k, d in 詞.items() if d['原形'].lower() == 'time' and 裡(k)}
    修 = [d['修'].lower() for d in 取('修') if d['號'] in (次們 if 那是動 else {那})]
    任 = 那是動 and any((d['值'] == 'any' for d in 取('數') if d['位'] and 起 <= int(d['位']) < 止)) or any((字(r['誰']).lower() == 'any' for r in 角 if 那是動 and r['號'] == 那 and (r['角色'] == '受')))
    數 = [x for x in 數 if x != 'any']
    物 = [x for x in 物 if not 任 or x not in {詞[k]['原形'] for k in 問的 if k in 詞}]
    去 = next((詞[r['誰']]['原形'].lower() for r in 角 if 那是動 and r['號'] == 那 and (r['角色'] == '到') and (r['誰'] in 詞) and (詞[r['誰']]['型別'] != '人')), '')
    return 指的(向, 問句[起:止].strip(), 剩, 動[那]['原形'] if 那是動 else '', '' if 那是動 else _哪個時候(詞[那]['原形'].lower(), 剛好), 數, 物, 人, 誰, 主(問動), 修, '全部' if 幾件 == 'all' or 任 else 幾件, 去, bool(剛好))

def 那時候做的(問句: str) -> tuple:
    import 接基本行
    from 讀者寫行 import 字表
    行 = 接基本行.基本行(問句)
    詞, 類 = ({d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d['類'] for d in 語.取欄(行, '類')})
    問的 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == 'x'}
    角, 事的 = (語.取欄(行, '角'), {*字表()['是一件事的類']})
    問動 = {r['號'] for r in 角 if r['誰'] in 問的 and r['角色'] == '受'}
    時的 = [r for r in 角 if r['號'] in 問動 and r['誰'] in 詞 and (r['誰'] not in 問的) and (r['角色'] in ('時', '處')) and (r['依據'].lower() in ('in', *字表()['剛好那個時候'])) and (詞[r['誰']]['原形'].lower() in 字表()['哪天的字'] or 詞[r['誰']]['型別'] == '時間' or {*詞[r['誰']]['屬於'].split()} & 事的 or {n.split('.')[0] for n in _往上(詞[r['誰']]['原形'].lower())} & 事的)]
    if len(問動) != 1 or len(時的) != 1 or 類.get(next(iter(問動))) in ('有', '是'):
        return ('', '')
    那 = 詞[時的[0]['誰']]
    止 = int(那['位']) + len(那['原字'])
    起 = 問句.lower().rfind(f" {時的[0]['依據'].lower()} ", 0, int(那['位']))
    if 起 < 0 or 問句[止:].strip(' ?？'):
        return ('', '')
    return (問句[起:止].strip(), 問句[:起].rstrip() + '?')

def _哪個時候(名: str, 剛好) -> str:
    from 讀者寫行 import 字表
    return 字表()['就是哪個時候之前'].get(名, 名) if 剛好 else 名

@lru_cache(None)
def _往上(名: str) -> frozenset:
    from 詞網帳 import wn
    return frozenset((h.name() for s in wn.synsets(名, 'n')[:1] for 路 in s.hypernym_paths() for h in 路))

def _是一件事(詞: dict) -> bool:
    from 讀者寫行 import 字表
    類 = {*字表()['是一件事的類']}
    from 詞網帳 import wn
    名 = 詞['原形'].lower()
    return bool({*詞['屬於'].split()} & 類 or {h.name().split('.')[0] for s in wn.synsets(名, 'n')[:3] if s.name().split('.')[0] == 名 for 路 in s.hypernym_paths() for h in 路} & 類)

def _前後(依據: str) -> str:
    from 基本.查 import 字的用處
    return next((u for u in ('往前', '往後') if u in 字的用處(依據)), '')

def _是副詞(字: str) -> bool:
    from 詞網帳 import wn
    import 詞形
    return 詞形.動詞原形(字.lower()) in (字.lower(), '', None) and bool(wn.synsets(字.lower(), 'r'))

@lru_cache(None)
def _是時間(名: str) -> bool:
    from 詞網帳 import wn
    return any((s.lexname() == 'noun.time' for s in wn.synsets(名, 'n')[:1]))

def 去之前(點: 指的, 描述: list, 料, 表上: list):
    import 接基本行
    from 事實種類 import 拿
    from 事實種類 import 攤
    事 = [f for f in 表上 if 拿(f[0]).發生(f[3:]) and int(f[2][1:]) > 0]
    那裡 = [int(f[2][1:]) for f in 事 if 點.去 in _旁邊說到(料, f[1].split('.')[0])]
    去句, 在第幾句 = ([], {})
    for k, 句 in enumerate(描述):
        行 = 接基本行.基本行(句)
        詞, 角 = ({d['號']: d['原形'].lower() for d in 語.取欄(行, '詞')}, 語.取欄(行, '角'))
        去句 += [k for r in 角 if r['角色'] == '到' and 詞.get(r['誰']) == 點.去]
        for d in 語.取欄(行, '數'):
            在第幾句.setdefault(d['值'], set()).add(k)
    if len(去句) > 1 or (not 去句 and (not 那裡)):
        return None
    if not 去句:
        return min(那裡) - 1 if 點.向 == '往前' and all((t in 那裡 or t < min(那裡) or t > max(那裡) for t in (int(f[2][1:]) for f in 事))) else None
    幾句 = {int(f[2][1:]): {k for v in 攤(f[3:]) for k in 在第幾句.get(str(v), ())} for f in 事}
    if any((len(k) != 1 or 去句[0] in k for k in 幾句.values())):
        return None
    return max((t for t, k in 幾句.items() if [*k][0] < 去句[0]), default=0)

def 有沒提過的(點: 指的, 描述: list) -> bool:
    import 接基本行
    詞們 = lambda 句: {d['原形'].lower() for d in 語.取欄(接基本行.基本行(句), '詞')}
    又給 = any((d['哪種'] == '又一份' for d in 語.取欄(接基本行.基本行(點.原文), '用處')))
    return 又給 or bool(詞們(點.原文) - set().union(*map(詞們, 描述)))

def 找(點: 指的, 料, 表上: list) -> tuple:
    from 事實種類 import 拿
    from 事實種類 import 攤
    from 讀者寫行 import 字表
    件們 = {}
    for f in 表上:
        if 拿(f[0]).發生(f[3:]):
            件們.setdefault((f[1].split('.')[0], 料.動詞(f)), []).append(f)
    天 = {*字表()['哪天的字']}
    中 = []
    for (句, 動), 們 in 件們.items():
        字們 = {料.叫(h).lower() for f in 們 for x in 攤(f[3:]) for h in str(x).split('+') if h in 料.提過}
        if 點.動 and 動 != 點.動 or (點.名 and (not (點.名 == 'time' and 點.修)) and (not 是這個動作(點.名, 動)) and (點.名 not in _旁邊說到(料, 句))):
            continue
        if not {*點.數} <= {str(x) for f in 們 for x in 攤(f[3:])} or any((not any((w.split()[-1] == o.lower() for w in 字們)) for o in 點.物)) or (not {p.lower() for p in 點.人} <= 字們):
            continue
        if 點.誰 and (not _是他做的(點, 料, 們)):
            continue
        if not {*點.修} & 天 <= {w for f in 們 for w in 料.哪天(f)}:
            continue
        中.append((句, 動, [int(f[2][1:]) for f in 們], 們))
    餘 = [w for w in 點.修 if w not in 天 and (not (點.幾件 and w in ('these', 'those')))]
    if (餘 or 點.幾件) and len({_誰做的(料, x[3]) for x in 中}) > 1:
        中 = [x for x in 中 if (誰 := _誰做的(料, x[3])) and 料.叫(誰).lower() == 點.問誰.lower()]
    if 餘:
        if 點.名 == 'time' and len({x[1] for x in 中}) != 1:
            return (None, f'{點.原文}，說的是哪一件事的第幾次，看不出來' if 中 else '')
        n = -1 if 餘 in (['last'], ['final']) else _第幾(餘[0]) if len(餘) == 1 else None
        if n is None or not 中:
            return (None, f'{點.原文}，前面沒有剛好說到' if 中 else '')
        中 = 中[n - 1:n] if n > 0 else 中[-1:]
    if 點.幾件 and 中 and (not 餘):
        if 點.幾件 != '全部' and 點.幾件 != str(len(中)) and ((點.幾件, len(中)) != ('both', 2)):
            return (None, f'{點.原文}，前面有 {len(中)} 件')
        中 = [('、'.join((x[0] for x in 中)), 中[0][1], [t for x in 中 for t in x[2]], [])]
    原句 = {d['號']: d['原句'] for d in 語.取欄(料.帳.行們, '拆')}
    if 中 and 點.名 and (not 點.動) and (那句 := 原句.get(中[0][0][1:])) and (len({原句.get(x[0][1:]) for x in 中}) == 1):
        if ',' in 那句 and 點.名 in 那句.split(',')[0].lower().split():
            別的 = [(句, 動, [int(f[2][1:]) for f in 們], 們) for (句, 動), 們 in 件們.items() if 原句.get(句[1:]) == 那句 and all((x[0] != 句 for x in 中))]
            if any((_旁邊說到(料, x[0]) - {點.名} for x in 別的)):
                別的 = []
            中 = [*中, *別的]
        中 = [('、'.join((x[0] for x in 中)), 中[0][1], [t for x in 中 for t in x[2]], 中[0][3])]
    if len(中) != 1:
        return ([_哪個時點(點, x[2]) for x in 中] or None, f'{點.原文}，前面有 {len(中)} 件都像' if 中 else '')
    句, 動, 時們, _ = 中[0]
    return (_哪個時點(點, 時們), f'{句} 的 {動}')

def _哪個時點(點: 指的, 時們: list) -> int:
    return min(時們) - 1 if 點.向 == '往前' else max(時們)

def 同一個他(點: 指的, 料, 們: list) -> 指的:
    import re
    做的 = _誰做的(料, 們)
    if not 做的 or 點.問誰.lower() not in ('he', 'she') or 點.誰.lower() != 點.問誰.lower():
        return 點
    return 點._replace(剩=re.sub(f'(?i)\\b{點.問誰}\\b', lambda _: 料.叫(做的), 點.剩, count=1), 問誰=料.叫(做的))

def 拿掉時候(句: str) -> str:
    import 接基本行
    from 讀者寫行 import 字表
    if not _有寫前後(句):
        return 句
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    有 = {d['號'] for d in 語.取欄(行, '類') if d['類'] == '有'}
    數的 = {d['跟']: d['值'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個'}
    for k, d in 詞.items():
        次 = [m for m in 語.取欄(行, '修') if m['號'] == k and m['位']]
        if d['原形'].lower() == 'time' and d['位'] and (len(次) == 1) and _第幾(次[0]['修']) and 語.取欄(行, '數') and (int(d['位']) + len(d['原字']) >= len(句.rstrip(' .'))):
            頭 = 句[:int(次[0]['位'])].rstrip()
            return 頭[:頭.rfind(' ')].rstrip() + '.'
    if (段 := _那件以前(句, 行)):
        頭, 尾 = (句[:段[0]].rstrip(' ,'), 句[段[1]:].lstrip(' ,'))
        return 頭 + ('' if 尾[:1] in '.;' or not 尾 else ' ') + 尾 if 頭 else 尾[:1].upper() + 尾[1:]
    尾 = re.search(' (afterwards?)(?=\\.$)', 句)
    if 尾 and any((int(詞[k]['位']) + len(詞[k]['原字']) == 尾.start() and 詞[k]['型別'] != '時間' for k in 數的 if k in 詞 and 詞[k]['位'])):
        return 句[:尾.start()] + 句[尾.end():]
    from 基本.查 import 數是 as 一個
    角, 字位 = (語.取欄(行, '角'), {d['原字'].lower(): int(d['位']) for d in 語.取欄(行, '字') if d['位']})
    for r in 角:
        那 = 詞.get(r['誰']) if r['角色'] == '時' else None
        if not 那 or not 那['位'] or 數的.get(r['誰'], '1') != '1' or (r['依據'].lower() not in 字位) or (not _前後(r['依據'])) or (r['號'] not in 有 and 那['原形'].lower() in 字表()['哪天的字'] and (那['型別'] == '時間')):
            continue
        if not any((x['號'] == r['號'] and x['角色'] in ('受', '久') and (數的.get(x['誰'], 'x') not in ('x', '91')) for x in 角)):
            continue
        起, 迄 = (字位[r['依據'].lower()], int(那['位']) + len(那['原字']))
        if any((k != r['誰'] and k not in 數的 and (d['原形'].lower() not in 字表()['哪天的字']) and d['位'] and (d['型別'] != '人') and _是時間(d['原形'].lower()) for k, d in 詞.items())):
            continue
        if any((d['位'] and 起 < int(d['位']) < 迄 and (not (d['跟'] == r['誰'] and 一個(d, '一個'))) for d in 語.取欄(行, '數'))):
            continue
        頭, 尾 = (句[:起].rstrip(), 句[迄:].lstrip())
        if not 頭:
            尾 = 尾.lstrip(', ')
            return 尾[:1].upper() + 尾[1:]
        return 頭 + ('' if 尾[:1] in '.,;' or not 尾 else ' ') + 尾
    return 句
那件 = '那件事'

def _那件以前(句: str, 行: list):
    字們 = sorted((d for d in 語.取欄(行, '字') if d['位']), key=lambda d: int(d['位']))
    詞, 動, 角 = ({d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d for d in 語.取欄(行, '動')}, 語.取欄(行, '角'))
    類 = {d['號']: d['類'] for d in 語.取欄(行, '類')}
    數的 = {d['跟'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個' and d['值'] != 'x'}
    有們 = [k for k in 動 if (類.get(k) == '有' or any((r['號'] == k and r['寫的'] == '那裡有' for r in 角))) and any((r['號'] == k and r['角色'] == '受' and (r['誰'] in 數的) for r in 角))]
    if len(有們) != 1:
        return None
    for 甲, 乙 in zip(字們, 字們[1:]):
        起, 迄 = (int(甲['位']), int(乙['位']) + len(乙['原字']))
        if _前後(甲['原字'].lower()) == '往前' and 乙['原字'].lower() in ('that', 'this') and (起 + len(甲['原字']) + 1 == int(乙['位'])) and (句[迄:迄 + 1] in (',', '.')) and (len(動) == 1):
            return (起, 迄)
    for m in 語.取欄(行, '修'):
        if m['號'] == 有們[0] and m['修'].lower() == 'already' and m['位'] and (len(動) == 1):
            return (int(m['位']), int(m['位']) + len(m['修']))
    for d in 語.取欄(行, '連'):
        那 = 動.get(d['對誰'])
        前字 = next((x for x in 字們[::-1] if 那 and int(x['位']) < int(那['位'] or 0)), None)
        if d['號'] != 有們[0] or d['怎麼連'] != '早於' or len(動) != 2 or (前字 is None) or (_前後(前字['原字'].lower()) != '往前') or (類.get(d['對誰']) in ('有', '是')):
            continue
        起 = int(前字['位'])
        裡 = {r['誰'] for r in 角 if r['號'] == d['對誰'] and r['角色'] != '主'}
        物 = [詞[x] for x in 裡 if x in 詞 and 詞[x]['位'] and (int(詞[x]['位']) > int(那['位']))]
        if len(物) != 1 or 物[0]['型別'] in ('人', '地方', '時間') or 裡 & 數的 or (句[int(物[0]['位']) - 4:int(物[0]['位'])].lower() != 'the ') or (句[起 + len(前字['原字']) + 1:int(物[0]['位'])].count(' ') != 2):
            continue
        迄 = int(物[0]['位']) + len(物[0]['原字'])
        if 句[迄:迄 + 1] in (',', '.'):
            return (起, 迄)
    return None

def _第幾(字: str):
    from 數字前處理 import _序數
    return _序數.get(字.lower())

def _有寫前後(句: str) -> bool:
    們 = [w.strip('.,;?!').lower() for w in 句.split()]
    return 'time' in 們 or re.search('(?i)\\bthe (?:end|close|start|beginning) of ', 句) is not None or any(map(_前後, 們))
_到尾 = 'end of '

def _是頭尾(行: list, 號: str) -> tuple:
    from 基本.共用 import 表
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    裡 = [r['誰'] for r in 語.取欄(行, '角') if r['號'] == 號 and r['角色'] == '內' and (r['誰'] in 詞)]
    頭 = 詞[號]['原形']
    if 頭 not in 表()['一段的頭尾'] or len(裡) != 1:
        return ()
    return ('往前' if 頭 in ('start', 'beginning') else '往後', (_到尾 if 頭 in ('end', 'close') else 'start of ') + 詞[裡[0]]['原形'].lower())

def _狀態的時候(描述: list, 料, 表上: list) -> dict:
    from 事實種類 import 拿
    from 事實種類 import 攤
    寫 = {}
    for (動, 值), 們 in _寫了什麼時候(描述).items():
        寫.setdefault(值, []).append((動, 們))
    出 = {}
    for f in 表上:
        if 拿(f[0]).說有多少 and (not 拿(f[0]).是事件):
            們 = {x for v in 攤(f[3:]) for 動, 標 in 寫.get(str(v), ()) if 動 in _有的動作() for x in 標}
            if len(們) == 1:
                出[f[1]] = 們.pop()
    return 出

@lru_cache(None)
def _有的動作() -> frozenset:
    return frozenset(('have', 'be', 'own', 'hold', 'contain'))

def 排時候(描述: list, 料, 表上: list, 問一開始=True, 搬來: int=0, 問剩=False) -> tuple:
    import 切先後
    import 接基本行
    from 事實種類 import 拿
    from 看表 import _比較早
    from 讀者寫行 import 字表
    幾 = lambda f: int(f[2][1:])
    幾句 = lambda f: int(f[1][1:].split('.')[0].split('裡')[0])
    from 基本.查 import 字的用處
    import 是誰的
    價們 = [r for r in 表上 if r[0] == '率']

    def 動到(g) -> set:
        格 = {*料.帳格(g)}
        if g[0] == '移轉' and (新 := 是誰的.新來的(g, 料.提過, [x for f in 表上 if f[0] == '量' for x in 料.帳格(f)])):
            格.add((g[4], 新))
        return 格 | {(p, r[5]) for r in 價們 if r[1].split('.')[0] == g[1].split('.')[0] for p, o in 格 if o == r[4]}
    明說, 更早, 放上 = ({}, {}, set())
    態, 又, 現有, 過有 = ({}, set(), set(), set())
    標們 = _狀態的時候(描述, 料, 表上)
    狀 = [f for f in 表上 if 拿(f[0]).說有多少 and (not 拿(f[0]).是事件) and (標們.get(f[1], ('',))[0] == '往後' or 料.說的時候(f) == '現在')]
    事 = [g for g in 表上 if 拿(g[0]).發生(g[3:]) and 幾(g) > 0]
    if not 事:
        return ({}, '')
    for 第幾, 句 in enumerate(描述):
        行 = 接基本行.基本行(句)
        日子 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] == '時間'}
        從前 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] == '時間' and '往前' in 字的用處(d['原形'])}
        中 = 接基本行.是中文(句)
        先做 = {d['號'] for d in 語.取欄(行, '連') if d['怎麼連'] == '早於'} | {r['號'] for r in 語.取欄(行, '角') if r['角色'] == '時' and r['誰'] in 從前}
        物 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] not in ('人', '動物', '地方', '時間')}
        類有 = {x['號'] for x in 語.取欄(行, '類') if x['類'] == '有'}
        for d in 語.取欄(行, '動'):
            if any((r['號'] == d['號'] and r['角色'] == '到' and (r['誰'] in 物) for r in 語.取欄(行, '角'))):
                放上.add(d['原形'])
            態.setdefault(d['原形'], set()).add('過去' if d['號'] in 先做 else '' if 中 else '現在' if d['時態'] == '過去' and d['原字'] == d['原形'] and (not 切先後.過去跟原來一樣(d['原形'])) else d['時態'])
            明說.setdefault(d['原形'], []).append(d['號'] in 先做 or any((r['號'] == d['號'] and r['角色'] == '時' and (r['誰'] in 日子) for r in 語.取欄(行, '角'))) or any((m['號'] == d['號'] and '往前' in 字的用處(m['修']) for m in 語.取欄(行, '修'))))
            更早.setdefault(d['原形'], []).append(d['時態'] == '更早' and (not 問剩) and (not re.match('(?i)(?:\\d+|[a-z]+) of (?:them|these|those)\\b', 描述[第幾])) and (第幾 < len(描述) - 搬來) and (not any((r['號'] == d['號'] and r['角色'] == '時' and (r['依據'] == 'by') for r in 語.取欄(行, '角')))) or any((m['號'] == d['號'] and '往前' in 字的用處(m['修']) for m in 語.取欄(行, '修'))) or (d['號'] not in 類有 and _在那以前(句, 行)))
            if (d['號'] in 類有 or d['原形'] in _有的動作()) and (中 or d['時態'] == '現在'):
                現有 |= {x['值'] for x in 語.取欄(行, '數')}
            if d['號'] in 類有 and (not 中) and (d['時態'] == '過去') and (not any((r['號'] == d['號'] and r['角色'] in ('時', '剩') for r in 語.取欄(行, '角')))):
                過有 |= {(描述.index(句), x['值']) for x in 語.取欄(行, '數')}
            又 |= {d['原形']} if d['號'] not in 先做 and (d['情形'] == '又' or any((x['原字'].lower() in ('more', 'another') for x in 語.取欄(行, '字')))) else set()
    天, 寫 = (字表()['哪天的字'], _寫了什麼時候(描述))

    def 動名(g) -> str:
        名, 做的 = (料.動詞(g), {k for k in 態 if k not in _有的動作() and k != 'be'})
        return 名 if 名 in 態 or len(做的) != 1 else [*做的][0]
    出 = {}
    for f in (f for f in 表上 if 拿(f[0]).說有多少 and (not 拿(f[0]).是事件) and (f[1] not in 標們) and (料.說的時候(f) not in ('現在', '起初') and f not in 狀 or (料.說的時候(f) == '現在' and (not 現有 & {str(x) for x in f[3:]})))):
        同樣 = {o for _, o in 料.帳格(f)}
        就一堆 = len([g for g in 表上 if 拿(g[0]).說有多少 and (not 拿(g[0]).是事件) and {o for _, o in 料.帳格(g)} & 同樣]) == 1
        後 = [g for g in 事 if 幾(g) > 幾(f) and (動到(g) & {*料.帳格(f)} or (就一堆 and 同樣 & {o for _, o in 動到(g)} and _說了更早(g, 事, 更早, 料)))]
        早的 = [g for g in 後 if _說了更早(g, 事, 更早, 料)]
        if not 早的:
            continue
        if 出 or any((_說了更早(g, 事, 更早, 料) is None for g in 早的)):
            return ({}, '有的事在那以前、有的在以後，先後排不出來')
        次 = sorted(map(幾, 後))
        出.update(zip([g[1] for g in sorted(後, key=lambda g: (g not in 早的, 幾(g)))], 次))
        出[f[1]] = 次[len(早的) - 1]
    for f in (f for f in 表上 if 標們.get(f[1]) == ('往前', 那件)):
        先 = [g for g in 事 if 幾(g) <= 幾(f) and 動到(g) & {*料.帳格(f)}]
        if len({g[1].split('.')[0] for g in 先}) > 1:
            return ({}, '前面做了好幾件，說的是哪一件以前，看不出來')
        if 先:
            出[f[1]] = min(map(幾, 先)) - 1
    for f in (f for f in 表上 if f[1] not in 標們 and f[1] not in 出 and 拿(f[0]).說有多少 and (not 拿(f[0]).是事件) and (料.說的時候(f) == '') and any(((幾句(f), str(x)) in 過有 for x in f[3:]))):
        先 = [g for g in 事 if 幾(g) <= 幾(f) and 幾句(g) < 幾句(f) and 動到(g) & {*料.帳格(f)}]
        if 先 and all((態.get(動名(g)) == {'現在'} for g in 先)):
            出[f[1]] = min(map(幾, 先)) - 1
    for f in (f for f in 狀 if 標們.get(f[1]) != ('往前', 那件)):
        物 = {o for p, o in 料.帳格(f) if p in 料.提過 and 料.提過[p].類 != '人'}
        後 = [g for g in 事 if 幾(g) > 幾(f) and (動到(g) & {*料.帳格(f)} or 物 & {o for _, o in 動到(g)})]
        if f[1] not in 標們 and any((幾(g) > 幾(f) and 動名(g) in 放上 and {o for _, o in 料.帳格(f)} & {o for _, o in 動到(g)} for g in 事)):
            return ({}, '現在有幾個寫在前面，後面放上去的是本來就有的還是新的，看不出來')
        if not 後:
            continue
        if f[1] not in 標們:
            if not 現有 & {str(x) for x in f[3:]}:
                continue
            動們 = {動名(g) for g in 後}
            if all((態.get(d) == {'過去'} and d not in 又 for d in 動們)):
                if 問一開始 or all((all(明說.get(d, [False])) for d in 動們)):
                    出[f[1]] = max((幾(x) for g in 後 for x in (g, *(r for r in 價們 if r[1].split('.')[0] == g[1].split('.')[0]))))
            elif 問一開始 and (not 動們 & 又) and any(({'過去', ''} & 態.get(d, {'過去'}) for d in 動們)):
                return ({}, '現在有幾個寫在前面，後面的事是在那以前還是以後，看不出來')
            continue
        名 = 標們[f[1]][1]
        尾 = 名.startswith(_到尾)
        名 = 名.removeprefix(_到尾)
        都用現在式 = {'現在'} in 態.values() and all((時 <= {'現在', ''} or 切先後.過去跟原來一樣(w) for w, 時 in 態.items()))

        def 邊(g):
            標 = {向 for v in map(str, g[3:]) for 向, n in 寫.get((動名(g), v), ()) if n == 名}
            日 = 料.哪天(g) if 名 in 天 else set()
            if 標 == {'往後'} or any((_比較早(名, d) for d in 日)):
                return '後'
            return '前' if 標 == {'往前'} or 名 in 日 or any((_比較早(d, 名) for d in 日)) or (名 in _旁邊說到(料, g[1].split('.')[0])) or 是這個動作(名, 動名(g)) else '後' if 都用現在式 or (尾 and (not 問一開始) and (not _說了更早(g, 事, 更早, 料))) else '前' if 尾 else '?'
        們 = [(邊(g), 幾(g)) for g in 後]
        前 = [t for b, t in 們 if b == '前']
        if any((b == '?' for b, _ in 們)) or (前 and any((b == '後' and t < max(前) for b, t in 們))):
            return ({}, f'after {名} 有幾個，後面說的事是在那以前還是以後，看不出來')
        if 前:
            出[f[1]] = max(前)
    if not 出 and (not any((拿(f[0]).說有多少 and (not 拿(f[0]).是事件) for f in 表上))):
        for 物 in {o for g in 事 for _, o in 動到(g)}:
            同 = [g for g in 事 if 物 in {o for _, o in 動到(g)}]
            早 = [g for g in 同 if _說了更早(g, 事, 更早, 料) is True]
            if 早 and len(早) < len(同):
                出.update(zip([g[1] for g in sorted(同, key=lambda g: (g not in 早, 幾(g)))], sorted(map(幾, 同))))
    return (出, '')

def _在那以前(句: str, 行: list) -> bool:
    字們 = sorted((d for d in 語.取欄(行, '字') if d['位']), key=lambda d: int(d['位']))[:2]
    return len(字們) == 2 and int(字們[0]['位']) == 0 and (_前後(字們[0]['原字'].lower()) == '往前') and (字們[1]['原字'].lower() in ('that', 'this')) and (句[int(字們[1]['位']) + 4:][:1] == ',') and (len(語.取欄(行, '動')) == 1)

def _說了更早(g, 事: list, 更早: dict, 料):
    動 = 料.動詞(g)
    說 = 更早.get(動, [])
    同 = [x for x in 事 if 料.動詞(x) == 動]
    if len(說) == len(同):
        return 說[同.index(g)]
    return None if any(說) and (not all(說)) else any(說)

def 換時點(行們: list, 排: dict) -> list:
    import re
    return [re.sub('^(\\(\\S+ (\\S+) )t\\d+', lambda m: f'{m[1]}t{排[m[2]]}' if m[2] in 排 else m[0], x) if x.startswith('(') and (not x.startswith('(源')) else x for x in 行們]

def 寫上以後(行們: list, 描述: list, 料, 表上: list) -> list:
    import re
    標們 = _狀態的時候(描述, 料, 表上)
    return [re.sub('^(\\(源 (\\S+) \\S+ \\S+ \\S+ )_ ', lambda m: f'{m[1]}現在 ' if 標們.get(m[2], ('',))[0] == '往後' else m[0], x) for x in 行們]

def 付錢歸位(事們: list, 在內, 要: list, 料) -> list:
    from 事實_率 import _買, _賣
    from 事實種類 import 分不清
    幾 = lambda f: int(str(f[2])[1:])
    是錢 = lambda o: isinstance(o, str) and o in 料.提過 and (料.提過[o].類 == '錢')
    件們 = {f[1] + '錢': f[8] for f in 事們 if f[0] == '率' and len(f) > 8 and f[8]}
    在 = {f[1]: f for f in 事們}
    出 = []
    for f in 事們:
        if (件 := 在.get(件們.get(f[1]))) and 幾(件) < 幾(f):
            if any((g[0] == '量' and g[4] == f[5] and (g[3] in f[3:5]) and (幾(件) <= 幾(g) < 幾(f)) for g in 事們)):
                raise 分不清('買了以後說的錢，是付完還是付以前沒說')
            f = [*f[:2], 件[2], *f[3:]]
        出.append(f)
    for f in 出 if 是錢(要[4]) else ():
        if f[0] in ('移轉', '取分') and (not 是錢(f[5])) and (料.動詞(f) in _買 | _賣) and 在內(幾(f)) and (f[1] not in 件們.values()) and (not any((g[0] == '移轉' and 是錢(g[5]) and (幾(f) <= 幾(g)) and 在內(幾(g)) for g in 出))):
            raise 分不清(f'{料.動詞(f)} 那次付了多少，沒說')
    return 出

def 照點分(點: 指的, 到: int, 表上: list) -> 看到:
    return 看到(到, frozenset((t for t in (int(f[2][1:]) for f in 表上) if t > 0 and (t <= 到 if 點.向 == '往前' else t > 到))))

def _寫了什麼時候(描述: list) -> dict:
    import 接基本行
    出 = {}
    for 句 in filter(_有寫前後, 描述):
        行 = 接基本行.基本行(句)
        詞 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '詞')}
        動, 角 = ({d['號']: d['原形'] for d in 語.取欄(行, '動')}, 語.取欄(行, '角'))
        數 = {d['跟']: d['值'] for d in 語.取欄(行, '數') if d['怎麼跟'] in ('幾個', '省略')}
        if _那件以前(句, 行):
            有 = {d['號'] for d in 語.取欄(行, '類') if d['類'] == '有'}
            for r in 角:
                if r['號'] in 有 and r['角色'] == '受' and (r['誰'] in 數):
                    出.setdefault((動[r['號']], 數[r['誰']]), set()).add(('往前', 那件))
            continue
        for r in 角:
            if r['角色'] == '時' and r['誰'] in 詞 and (r['號'] in 動) and (向 := _前後(r['依據'])):
                for 受 in 角:
                    if 受['號'] == r['號'] and 受['角色'] == '受' and (受['誰'] in 數):
                        出.setdefault((動[r['號']], 數[受['誰']]), set()).add((向, 詞[r['誰']]))
            elif r['角色'] == '時' and r['誰'] in 詞 and (r['號'] in 動) and (尾 := _是頭尾(行, r['誰'])):
                for 受 in 角:
                    if 受['號'] == r['號'] and 受['角色'] == '受' and (受['誰'] in 數):
                        出.setdefault((動[r['號']], 數[受['誰']]), set()).add(尾)
    return 出

def 分邊(點: 指的, 描述: list, 料, 表上: list):
    from 事實種類 import 拿
    from 事實種類 import 攤
    from 看表 import _比較早, 鐘點
    from 讀者寫行 import 字表
    if 點.名 and (not 點.修) and (not 點.幾件) and (len((同 := {int(f[2][1:]) for f in 表上 if _狀態的時候(描述, 料, 表上).get(f[1]) == (點.向, 點.名)})) == 1):
        return 照點分(點, 同.pop(), 表上)
    是天 = 點.名 in 字表()['哪天的字'] or isinstance(點.名, 鐘點)
    寫 = _寫了什麼時候(描述) if 點.名 else {}
    不清 = lambda 因: 看到(None, None, f'{點.原文}：{因}')

    def 邊(f) -> str:
        標 = {向 for x in 攤(f[3:]) for 向, 名 in 寫.get((料.動詞(f), str(x)), ()) if 名 == 點.名 or (點.剛好 and _哪個時候(名, True) == 點.名)}
        if 標:
            return {'往前': '前', '往後': '後'}[標.pop()] if len(標) == 1 else '?'
        if not 是天 or not (日 := 料.哪天(f)):
            return ''
        if 點.名 in 日:
            return '後' if 點.向 == '往前' else '前'
        return '前' if any((_比較早(x, 點.名) for x in 日)) else '後' if any((_比較早(點.名, x) for x in 日)) else '' if all((isinstance(x, 鐘點) for x in 日)) else '?'
    原句 = {d['號']: d['原句'] for d in 語.取欄(料.帳.行們, '拆')}
    發生的 = [f for f in 表上 if int(f[2][1:]) > 0 and 拿(f[0]).發生(f[3:])]

    def 跟著(f):
        n = int(f[1][1:].split('.')[0])
        前 = [g for g in 發生的 if f[0] == '率' and g[1].startswith(f'S{n - 1}.') and 原句.get(str(n)) and (原句.get(str(n)) == 原句.get(str(n - 1)))]
        return 前[0] if len(前) == 1 else f
    事 = sorted(((int(f[2][1:]), 邊(跟著(f)), 料.哪天(跟著(f)) if 是天 else set()) for f in 發生的))
    if not any((b for _, b, _ in 事)):
        return 不清('前面沒說過是哪一天') if 是天 and 點.名 and (not 點.修) and 事 else None
    if 點.修 or 點.幾件:
        return 不清('說的是哪一個，還不會')
    if any((b == '?' for _, b, _ in 事)):
        return 不清('跟前面寫的日子比不出先後')
    if any((_比較早(y, x) for i, (_, _, 甲) in enumerate(事) for _, _, 乙 in 事[i + 1:] for x in 甲 for y in 乙)):
        return 不清('前面寫的日子跟說的順序不一樣')
    前, 後 = ([t for t, b, _ in 事 if b == '前'], [t for t, b, _ in 事 if b == '後'])
    照順序 = not 前 or not 後 or max(前) < min(後)
    for t, b, _ in 事:
        if not b:
            if not 照順序 or not (前 and t < max(前) or (後 and t > min(後)) or (後 and t < min(後) and (not 前) and (點.向 == '往前'))):
                return 不清('有的事沒說是什麼時候')
            (後 if 後 and t > min(後) else 前).append(t)
    if 是天 and (not (點.剛好 and 前)) and (not (前 and 後)) and (not any((點.名 in d for _, _, d in 事))) and (not 寫):
        return 不清('前面沒說過那一天')
    段 = frozenset(前 if 點.向 == '往前' else 後)
    if not 照順序:
        return 看到(None, 段, f'{點.原文}：前面不是照先後說的')
    if not 是天 and 後 and (點.向 == '往後'):
        return 看到(max(後), 段)
    if not 是天 and 段 and (not 點.剛好):
        return 看到(None, 段, f'{點.原文}：做那些事以前還是以後，沒說')
    if not 前 and 點.向 == '往後':
        return 看到(None, 段, f'{點.原文}：那時候有幾個，沒說')
    return 看到(max(前) if 前 else min(後) - 1, 段)

def 沒提過(點: 指的, 描述: list, 題: str) -> bool:
    import 接基本行
    if not 點.名 or 點.修 or 點.幾件 or 點.數 or (len(點.原文.split()) > 3) or _是時間(點.名):
        return False
    前 = 題[:題.rfind(點.原文)] if 點.原文 in 題 else ''
    if 點.名 in 前.lower() or not 描述:
        return False
    for 句 in 描述:
        行 = 接基本行.基本行(句)
        if any((點.名 in (d.get('原形', '').lower(), d.get('原字', '').lower()) for 種 in ('詞', '動', '字') for d in 語.取欄(行, 種))) or any((是這個動作(點.名, d['原形']) for d in 語.取欄(行, '動'))):
            return False
    import 詞形
    from 概念.價錢 import 向
    if (v := 向(點.名.lower())) and any((向(w) == v or ((原 := (詞形.動詞原形(w) or w)) != w and 向(原, True) == v) for w in re.findall('[a-z]+', ' '.join(描述).lower()))):
        return False
    return True

def 沒說過的時候(問句: str, 描述: list) -> str:
    import 接基本行
    from 看表 import 鐘點
    from 讀者寫行 import 字表
    行 = 接基本行.基本行(問句)
    動, 類 = (語.取欄(行, '動'), {d['號']: d['類'] for d in 語.取欄(行, '類')})
    問的 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == 'x'}
    角 = 語.取欄(行, '角')
    if len(動) != 1 or not 問的 or (not any((r['角色'] == '受' and r['誰'] in 問的 for r in 角))) or (類.get(動[0]['號']) not in ('有', '是')) or 語.取欄(行, '連'):
        return ''
    from 概念 import 交棒
    if 交棒.那幾次(問句, 描述) != 問句:
        return ''
    詞, 天 = ({d['號']: d for d in 語.取欄(行, '詞')}, {*字表()['哪天的字']})
    前文 = {w for 句 in 描述 for d in 語.取欄(接基本行.基本行(句), '詞') + 語.取欄(接基本行.基本行(句), '字') + 語.取欄(接基本行.基本行(句), '修') + 語.取欄(接基本行.基本行(句), '動') for w in (d.get('原形', '').lower(), d.get('原字', '').lower(), d.get('修', '').lower()) if w}
    時的 = [r for r in 角 if r['號'] == 動[0]['號'] and r['誰'] in 詞 and (r['誰'] not in 問的) and (not _前後(r['依據'])) and (r['角色'] == '時' or (r['角色'] == '處' and (詞[r['誰']]['型別'] == '時間' or _是一件事(詞[r['誰']]))))]
    if len(時的) != 1:
        return ''
    for r in 時的:
        那 = 詞[r['誰']]
        名 = 那['原形'].lower()
        修 = {m['修'].lower() for m in 語.取欄(行, '修') if m['號'] == r['誰']}
        if (字表().get('時候同義', {}).get(名, 名) == 'noon' or 鐘點(f'1 {名}')) and any((re.search('\\d ?[ap]\\.?m\\b', 句, re.I) for 句 in 描述)):
            continue
        if 名 in 字表()['不用說過的時候'] or 修 & {*字表()['不用說過的時候']} or {名, 那['原字'].lower()} & 前文 or (名 in 天 and 前文 & (天 | {*字表()['不用說過的時候']})):
            continue
        import 事實_做量
        from 基本.查 import 用處的字 as _用處的字
        if 事實_做量.是一趟(名) and 修 & (_用處的字('整段連著') | _用處的字('全部')):
            continue
        if _是時間(名) and 名 not in 天 and (not 修) and (r['依據'].lower() not in 字表()['剛好那個時候']):
            continue
        return ' '.join(filter(None, (r['依據'], *修, 那['原字'])))
    return ''

def _旁邊說到(料, 句: str) -> set:
    return {x.字.lower() for n, 們 in 料.帳.提到們 if f'S{n}' == 句 for x in 們 if x.類 != '人'}

def _誰做的(料, 們: list) -> str:
    人們 = {h for h, x in 料.提過.items() if x.類 == '人'}
    做的 = set()
    for f in 們:
        位 = {格: p for 格, p, _ in 料.文們(f) if 格 in ('來', '去', '主')}
        if 位 and any((str(x) in 人們 for x in f[3:])):
            做的.add(str(f[4 if min(位, key=位.get) == '去' else 3]))
    return next(iter(做的)) if len(做的) == 1 and 做的 <= 人們 else ''

def _是他做的(點: 指的, 料, 們: list) -> bool:
    做的, 誰 = (_誰做的(料, 們), 點.誰 if 點.誰.lower() not in ('he', 'she', 'they', 'it') else 點.問誰)
    return bool(做的) and (料.叫(做的).lower() == 誰.lower() or (誰.lower() in ('he', 'she') and sum((x.類 == '人' for x in 料.提過.values())) == 1))
