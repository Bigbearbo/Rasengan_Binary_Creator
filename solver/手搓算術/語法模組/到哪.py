# -*- coding: utf-8 -*-
from collections import namedtuple
from functools import lru_cache
import 螺旋語 as 語
指的 = namedtuple('指的', '向 原文 剩 動 名 數 物 人 誰 問誰 修 幾件 剛好', defaults=(False,))
看到 = namedtuple('看到', '點 段 因 現在的', defaults=('', frozenset()))

@lru_cache(None)
def _是這個動作(名: str, 動: str) -> bool:
    import 詞形
    from 詞網帳 import wn
    常 = wn.synsets(動, 'v')[:1]
    for k, s in enumerate(wn.synsets(名, 'n')[:4]):
        for l in (l for x in (s, *s.hypernyms()) for l in x.lemmas()):
            if l.name().endswith('ing') and 詞形.動詞原形(l.name()) == 動 or any((k == 0 and r.synset() in 常 and (r.synset().lexname() == 'verb.possession') or r.name().lower() == 動 for r in l.derivationally_related_forms() if r.synset().pos() == 'v')):
                return True
    return False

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
    if len(問動) != 1 or not 問動 <= {*動}:
        return None
    問動 = 問動.pop()
    向們 = lambda 依: next((u for u in ('往前', '往後') if u in 字的用處(依)), '')
    中 = [(向們(d['原字']), d['原字'], d['對誰'] if d['號'] == 問動 else d['號']) for d in 取('連') if d['怎麼連'] == '早於' and 問動 in (d['號'], d['對誰'])]
    中 += [(向們(r['依據']), r['依據'], r['誰']) for r in 角 if r['號'] == 問動 and r['角色'] == '時' and (r['誰'] in 詞)]
    中 = [x for x in 中 if x[0]]
    剛好 = '' if 中 else next((r['依據'] for r in 角 if r['號'] == 問動 and r['誰'] in 詞 and (r['依據'].lower() in 字表()['剛好那個時候']) and (r['角色'] in ('時', '處')) and (詞[r['誰']]['原形'].lower() not in {*字表()['不用說過的時候'], *字表()['哪天的字']})), '')
    if 剛好:
        中 = [('往前', 剛好, r['誰']) for r in 角 if r['號'] == 問動 and r['依據'] == 剛好 and (r['誰'] in 詞)][:1]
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
    if 起 < int(動[問動]['位']):
        止 = 問句.rfind(',', 起, min((int(d['位']) for d in 取('數') if d['值'] == 'x')))
        if 止 < 0:
            return None
        剩 = 問句[止 + 1:].strip()
        剩 = 剩[:1].upper() + 剩[1:]
    else:
        頭 = 問句[:起].rstrip().split()
        while 頭 and any((d['原字'] == 頭[-1] and int(d['位']) > int(動[問動]['位']) for d in 字們)) and _是副詞(頭[-1]):
            頭.pop()
        剩 = ' '.join(頭) + '?'
    裡 = lambda 號: 起 <= int((詞.get(號) or {'位': -1})['位'] or -1) < 止
    數 = [d['值'] for d in 取('數') if d['值'] != 'x' and d['位'] and (起 <= int(d['位']) < 止) and (d['怎麼跟'] == '幾個') and (那是動 or d['跟'] != 那)]
    物 = [d['原形'] for r in 角 if 那是動 and r['號'] == 那 and (r['角色'] == '受') and (d := 詞.get(r['誰']))]
    人 = [d['原字'] for k, d in 詞.items() if d['型別'] == '人' and 裡(k)]
    代 = {d['號']: d['原字'] for d in 取('代')}
    字 = lambda 號: (詞.get(號) or {}).get('原字') or 代.get(號, '')
    主 = lambda 號: next((字(r['誰']) for r in 角 if r['號'] == 號 and r['角色'] == '主'), '')
    誰 = 主(那) if 那是動 else next((字(r['誰']) for r in 角 if r['號'] == 那 and r['角色'] == '屬'), '')
    修 = [d['修'].lower() for d in 取('修') if d['號'] == 那] if not 那是動 else []
    return 指的(向, 問句[起:止].strip(), 剩, 動[那]['原形'] if 那是動 else '', '' if 那是動 else _哪個時候(詞[那]['原形'].lower(), 剛好), 數, 物, 人, 誰, 主(問動), 修, '全部' if 幾件 == 'all' else 幾件, bool(剛好))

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

def 找(點: 指的, 料, 表上: list) -> tuple:
    from 事實種類 import 拿
    from 描述入口 import 字表, 攤
    件們 = {}
    for f in 表上:
        if 拿(f[0]).發生(f[3:]):
            件們.setdefault((f[1].split('.')[0], 料.動詞(f)), []).append(f)
    天 = {*字表()['哪天的字']}
    中 = []
    for (句, 動), 們 in 件們.items():
        字們 = {料.叫(h).lower() for f in 們 for x in 攤(f[3:]) for h in str(x).split('+') if h in 料.提過}
        if 點.動 and 動 != 點.動 or (點.名 and (not _是這個動作(點.名, 動)) and (點.名 not in _旁邊說到(料, 句))):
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
        from 數字前處理 import _序數 as 第幾
        n = -1 if 餘 in (['last'], ['final']) else 第幾.get(餘[0]) if len(餘) == 1 else None
        if n is None or not 中:
            return (None, f'{點.原文}，前面沒有剛好說到' if 中 else '')
        中 = 中[n - 1:n] if n > 0 else 中[-1:]
    if 點.幾件 and 中 and (not 餘):
        if 點.幾件 != '全部' and 點.幾件 != str(len(中)) and ((點.幾件, len(中)) != ('both', 2)):
            return (None, f'{點.原文}，前面有 {len(中)} 件')
        中 = [('、'.join((x[0] for x in 中)), 中[0][1], [t for x in 中 for t in x[2]], [])]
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

def 現在的那幾筆(描述: list, 料, 表上: list, 要明說=False):
    import 接基本行
    from 事實種類 import 拿
    from 描述入口 import 攤
    現 = [f for f in 表上 if 拿(f[0]).說有多少 and (not 拿(f[0]).是事件) and (料.說的時候(f) == '現在')]
    後 = [g for g in 表上 if 拿(g[0]).發生(g[3:]) and any((int(g[2][1:]) > int(f[2][1:]) for f in 現))]
    if not 現 or not 後:
        return frozenset()
    from 基本.查 import 字的用處
    時態, 明說, 放上 = ({}, {}, set())
    for 句 in 描述:
        行 = 接基本行.基本行(句)
        日子 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] == '時間'}
        先做 = {d['號'] for d in 語.取欄(行, '連') if d['怎麼連'] == '早於'}
        物 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] not in ('人', '動物', '地方', '時間')}
        for d in 語.取欄(行, '動'):
            if any((r['號'] == d['號'] and r['角色'] == '到' and (r['誰'] in 物) for r in 語.取欄(行, '角'))):
                放上.add(d['原形'])
            時態.setdefault(d['原形'], set()).add('過去' if d['號'] in 先做 else d['時態'])
            明說.setdefault(d['原形'], []).append(d['號'] in 先做 or any((r['號'] == d['號'] and r['角色'] == '時' and (r['誰'] in 日子) for r in 語.取欄(行, '角'))) or any((m['號'] == d['號'] and '往前' in 字的用處(m['修']) for m in 語.取欄(行, '修'))))
    if 現 and (not any(('現在' in 態們 for 原, 態們 in 時態.items() if 原 in ('have', 'be', *map(料.動詞, 現))))):
        return frozenset()
    if 後 and any((料.動詞(g) in 放上 for g in 後)):
        return None
    if 要明說 and (not all((all(明說.get(料.動詞(g), [False])) for g in 後))):
        return frozenset()
    態 = {t for g in 後 for t in 時態.get(料.動詞(g), {''})}
    return frozenset((f[1] for f in 現)) if 態 == {'過去'} else None if '過去' in 態 or '' in 態 else frozenset()

def 付錢歸位(事們: list, 在內, 要: list, 料) -> list:
    from 事實_率 import _買, _賣
    from 描述入口 import 分不清
    幾 = lambda f: int(str(f[2])[1:])
    是錢 = lambda o: o in 料.提過 and 料.提過[o].類 == '錢'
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
    from 基本.查 import 字的用處
    出 = {}
    for 句 in 描述:
        行 = 接基本行.基本行(句)
        詞 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '詞')}
        動, 角 = ({d['號']: d['原形'] for d in 語.取欄(行, '動')}, 語.取欄(行, '角'))
        數 = {d['跟']: d['值'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個'}
        for r in 角:
            if r['角色'] == '時' and r['誰'] in 詞 and (r['號'] in 動) and (向 := next((u for u in ('往前', '往後') if u in 字的用處(r['依據'])), '')):
                for 受 in 角:
                    if 受['號'] == r['號'] and 受['角色'] == '受' and (受['誰'] in 數):
                        出.setdefault((動[r['號']], 數[受['誰']]), set()).add((向, 詞[r['誰']]))
    return 出

def 分邊(點: 指的, 描述: list, 料, 表上: list):
    from 事實種類 import 拿
    from 描述入口 import _比較早, 字表, 攤
    是天 = 點.名 in 字表()['哪天的字']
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
        return '前' if any((_比較早(x, 點.名) for x in 日)) else '後' if any((_比較早(點.名, x) for x in 日)) else '?'
    事 = sorted(((int(f[2][1:]), 邊(f), 料.哪天(f) if 是天 else set()) for f in 表上 if int(f[2][1:]) > 0 and 拿(f[0]).發生(f[3:])))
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
    if 是天 and (not (前 and 後)) and (not any((點.名 in d for _, _, d in 事))) and (not 寫) and (not (點.剛好 and len(前) == len(事))):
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
        if any((點.名 in (d.get('原形', '').lower(), d.get('原字', '').lower()) for 種 in ('詞', '動', '字') for d in 語.取欄(行, 種))) or any((_是這個動作(點.名, d['原形']) for d in 語.取欄(行, '動'))):
            return False
    return True

def 沒說過的時候(問句: str, 描述: list) -> str:
    import 接基本行
    from 描述入口 import 字表
    行 = 接基本行.基本行(問句)
    動, 類 = (語.取欄(行, '動'), {d['號']: d['類'] for d in 語.取欄(行, '類')})
    問的 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == 'x'}
    角 = 語.取欄(行, '角')
    if len(動) != 1 or not 問的 or (not any((r['角色'] == '受' and r['誰'] in 問的 for r in 角))) or (類.get(動[0]['號']) not in ('有', '是')) or 語.取欄(行, '連'):
        return ''
    詞, 天 = ({d['號']: d for d in 語.取欄(行, '詞')}, {*字表()['哪天的字']})
    前文 = {w for 句 in 描述 for d in 語.取欄(接基本行.基本行(句), '詞') + 語.取欄(接基本行.基本行(句), '字') + 語.取欄(接基本行.基本行(句), '修') for w in (d.get('原形', '').lower(), d.get('原字', '').lower(), d.get('修', '').lower()) if w}
    時的 = [r for r in 角 if r['號'] == 動[0]['號'] and r['誰'] in 詞 and (r['誰'] not in 問的) and (not _前後(r['依據'])) and (r['角色'] == '時' or (r['角色'] == '處' and _是一件事(詞[r['誰']])))]
    if len(時的) != 1:
        return ''
    for r in 時的:
        那 = 詞[r['誰']]
        名 = 那['原形'].lower()
        修 = {m['修'].lower() for m in 語.取欄(行, '修') if m['號'] == r['誰']}
        if 名 in 字表()['不用說過的時候'] or 修 & {*字表()['不用說過的時候']} or {名, 那['原字'].lower()} & 前文 or (名 in 天 and 前文 & (天 | {*字表()['不用說過的時候']})):
            continue
        if _是時間(名) and 名 not in 天 and (not 修) and (r['依據'].lower() != 'at'):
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
