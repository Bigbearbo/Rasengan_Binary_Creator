# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 詞形
import 詞形通用

def _在做的(帳) -> str:
    們 = {帳.提過[f[3]].字.lower() for f in 帳.事實 if f[0] == '做率' and f[3] in 帳.提過 and 帳.提過[f[3]].字[:1].islower()}
    return 詞形.單(們.pop()) if len(們) == 1 else ''

def _現在幾台(帳, 名: str) -> tuple:
    現在, 變過, 總 = (0, False, 0)
    同名 = lambda o: o in 帳.提過 and 詞形.單(帳.提過[o].字.lower().split()[-1]) == 名
    for f in 帳.事實:
        if f[0] == '量' and 同名(f[4]) and str(f[5]).isdigit():
            現在, 總 = (int(f[5]), max(總, int(f[5])))
        elif f[0] == '移轉' and 同名(f[5]):
            幾 = str(帳.填.get(f[6], f[6]))
            if not 幾.isdigit() or not 現在:
                return (0, True, 總)
            現在, 變過 = (現在 + (int(幾) if f[3] == '外' else -int(幾)), True)
    return (現在, 變過, 總)

def _做的事(帳, 名: str) -> str:
    們 = [f[4] for f in 帳.事實 if f[0] == '做量' and f[3] in 帳.提過 and (詞形.單(帳.提過[f[3]].字.lower()) == 名)]
    return 詞形.動詞原形(們[-1].lower()) or '' if 們 else ''

def _多少台(料, 主: str, 現在: int) -> tuple:
    from 基本.查 import 字的用處
    數 = next((n for n in 料.全部('數') if n['跟'] == 主), None)
    if 數 is None:
        return (int(any((m['號'] == 主 and '再一個' in 字的用處(m['修'].lower()) for m in 料.全部('修')))), ())
    if 數['怎麼跟'] == '第幾':
        return (int(數['值'] == str(現在 + 1)), (('值', f"1＝{數['值']}-{現在}（字面會讀成 1/{數['值']}）", int(數['位'])),))
    值 = F(數['值']) * (現在 if 數['乘'] else 1) if re.fullmatch('\\d+(?:/\\d+)?', 數['值']) else F(0)
    return (int(值) if 值.denominator == 1 else 0, (('值', f"{值}＝{數['值']}×{現在}", int(數['位'])),) if 數['乘'] else ())

def _走了或來了(句: str, 名: str, 現在: int) -> tuple:
    from 接基本行 import 基本行
    from 基本.查 import 字的用處, 查行
    料 = 查行(list(基本行(句)))
    當東西 = [d for d in 料.卡.values() if {'不做了', '來幫忙'} & 字的用處(d.get('原形', ''))]
    if any((料.誰(v['號'], '久') for v in 料.動們)) or any((x.get('型別') == '時間' and x not in 當東西 for x in 料.卡.values())):
        return ()
    for v in [*料.動們[:1], *([] if 料.動們 else 當東西[:1])]:
        種 = {'不做了', '來幫忙'} & {*字的用處(v['原形']), *(w for m in 料.全部('修') if m['號'] == v['號'] for w in 字的用處(f"{v['原形']} {m['修']}".lower())), *(w for x in 料.全部('字') for w in 字的用處(f"{v['原形']} {x['原字']}".lower()))}
        if len(種) != 1:
            return ()
        主們 = [n['跟'] for n in 料.全部('數') if n['跟'] == v['號'] or n['怎麼跟'] == '省略'][:1] if v in 當東西 else [x for x in 料.誰(v['號'], '主') if x != '空'] or 料.誰(v['號'], '受')
        省 = any((n['跟'] in 主們 and n['怎麼跟'] == '省略' for n in 料.全部('數')))
        if len(主們) != 1 or (v not in 當東西 and (not 省) and (not 料.是代(主們[0])) and (詞形.單((料.卡.get(主們[0]) or {}).get('原形', '')) != 名)):
            return ()
        (幾, 交代), 走 = (_多少台(料, 主們[0], 現在), 種 == {'不做了'})
        if 幾 < 1 or (走 and 幾 > 現在):
            return ()
        return (f"{('one' if 幾 == 1 else 幾)} {(名 if 幾 == 1 else 詞形通用.生(名, 'n', '多'))} {(('is removed' if 幾 == 1 else 'are removed') if 走 else 'arrives' if 幾 == 1 else 'arrive')}", 交代)
    return ()

def _剩下的(句: str, 名: str):
    from 接基本行 import 基本行
    from 基本.查 import 字的用處, 查行
    料 = 查行(list(基本行(句)))
    餘 = next((x for x in 料.全部('字') if '其餘' in 字的用處(x['原字'].lower())), None)
    if 料.動們 or 餘 is None:
        return None
    數 = next((n for n in 料.全部('數') if n['值'].isdigit() and int(n['位']) == int(餘['位']) + len(餘['原字']) + 1), None)
    尾 = int((數 or 餘)['位']) + len((數 or 餘)['原字'])
    東西 = next((c for c in 料.卡.values() if c.get('位') and int(c['位']) == 尾 + 1 and (詞形.單(c['原形']) == 名)), None)
    尾 = 尾 + 1 + len(東西['原字']) if 東西 else 尾
    return (查行(list(基本行(句[:int(餘['位'])] + 'rest' + 句[尾:]))), 尾 - int(餘['位']) - len('rest'), 數 and 數['值'])

def 拆(句: str, 帳) -> list:
    from 接基本行 import 基本行
    from 基本.查 import 字的用處, 查行
    import 拆兩句
    if 句.rstrip().endswith('?') or not (名 := _在做的(帳)):
        return []
    現在, 變過, 總 = _現在幾台(帳, 名)
    起頭 = 'Then ' if 句.startswith('Then ') else ''
    if 現在 and (變 := _走了或來了(句, 名, 現在)):
        return [] if 句.lower() == f'{起頭}{變[0]}.'.lower() else [(段, [*連, *變[1]]) for 段, 連 in 拆兩句.寫(句, [起頭 + 變[0]])]
    前, 逗, 後 = 句.partition(', ')
    if 現在 and 逗 and (變 := _走了或來了(後[:1].upper() + 後[1:], 名, 現在)):
        頭料 = 查行(list(基本行(前 + '.')))
        久 = [c for c in 頭料.卡.values() if c.get('型別') == '時間']
        數們 = [n for n in 頭料.全部('數') if 久 and n['跟'] == 久[0]['號']]
        又 = any(('又一份' in 字的用處(m['修'].lower()) for m in 頭料.全部('修')))
        if len(久) == 1 and len(數們) == 1 and ('過了多久' in 字的用處(前.split()[0].lower())) and (又 or not _做的事(帳, 名)):
            return 拆兩句.寫(句, [f"{現在} {(名 if 現在 == 1 else 詞形通用.生(名, 'n', '多'))} {('works' if 現在 == 1 else 'work')} for ", (int(數們[0]['位']), len(前))], ['Then ', (len(前) + 2, len(句))])
    for m in re.finditer(',? (?:and (?:then )?|but |after which )', 句) if 現在 else ():
        左, 右 = (句[:m.start()] + '.', 句[m.end():])
        if bool(_走了或來了(左, 名, 現在)) != bool(_走了或來了(右[:1].upper() + 右[1:], 名, 現在)):
            return 拆兩句.寫(句, [(0, m.start())], ['Then ', (m.end(), len(句))])
    料, 挪, 說幾 = _剩下的(句, 名) or (查行(list(基本行(句))), 0, None)
    有久 = [v for v in 料.動們 if 料.誰(v['號'], '久')]
    先 = [v for v in 料.動們 if v not in 有久]
    if len(有久) != 1 or len(先) > 1 or (先 and ('接著做' not in 字的用處(先[0]['原形']) or not 有久[0]['原字'].endswith('ing'))):
        return []
    動起, 動迄 = (int((先 or 有久)[0]['位']) + 挪, int(有久[0]['位']) + len(有久[0]['原字']) + 挪)
    主們 = [*dict.fromkeys((x for v in (*先, *有久) for x in 料.誰(v['號'], '主')))]
    if len(主們) != 1:
        return []
    主, 卡 = (主們[0], 料.卡.get(主們[0]) or {})
    數 = next((n for n in 料.全部('數') if n['跟'] == 主 and n['值'].isdigit()), None)
    全 = any(('全部' in 字的用處(n['原字'].lower()) or n['值'] == 'both' for n in 料.全部('數') if n['跟'] == 主 or n['怎麼跟'] == '省略'))
    全 = 全 or (料.是代(主) and '全部' in 字的用處(句[int(卡['位']) + len(卡['原字']):動起].strip().lower()))
    兩 = any((n['值'] == 'both' for n in 料.全部('數'))) or 卡.get('原字', '').lower() == 'both'
    全 = 全 or 兩
    餘 = 說幾 or 挪 or '其餘' in 字的用處(卡.get('原字', '').lower()) or any((m['號'] == 主 and '其餘' in 字的用處(m['修'].lower()) for m in 料.全部('修')))
    是它 = not 卡 or (兩 and 卡['原字'].lower() == 'both') or (數 and 數['怎麼跟'] == '省略') or 料.是代(主) or (詞形.單(卡['原形']) == 名) or (餘 and '其餘' in 字的用處(卡['原字'].lower()))
    if not 是它 or (數 and 數['怎麼跟'] not in ('省略', '其中') and (not 全) and (not 餘)) or (數 and (not 全) and 句[int(數['位']) + len(數['原字']):].lstrip().startswith(詞形通用.生(名, 'n', '多')) and (not 餘)):
        return []
    if 數 or 說幾:
        幾 = int(說幾 or 數['值'])
        if 餘 and 變過 and (幾 != 現在):
            return []
    elif 餘:
        幾 = 現在 if 變過 else 總 - 現在
    elif 全 or (變過 and (料.是代(主) and 卡.get('單複') != '單' or 卡.get('單複') == '多')):
        幾 = 現在
    else:
        return []
    if 幾 < 1 or (兩 and 幾 != 2):
        return []
    做 = (動起, 動迄)
    if (先 or '接著做' in 字的用處(有久[0]['原形'])) and (原 := _做的事(帳, 名)):
        做 = 原 if 幾 != 1 else (詞形.動詞變化(原) or {}).get('三') or 原
    return 拆兩句.寫(句, [起頭 + ('one' if 幾 == 1 else str(幾)), f" {(名 if 幾 == 1 else 詞形通用.生(名, 'n', '多'))} ", 做, (動迄, len(句))])

def 問做出來的(要: list, 事們: list, 看) -> list:
    from 事實種類 import 分不清, 性質, 題目沒說
    import 螺旋語 as 語
    if 要[0] not in ('移轉', '裝載', '份') or '剩下' in 看.問法 or any((f[0] == '目標' for f in 看.帳.事實)) or (not any((f[0] == '做率' for f in 事們))) or ('x' not in map(str, 要[3:])) or ('非' in 性質(要)):
        return 要
    原 = next((f for f in 看.帳.事實 if f[1] == 要[1]), 要)
    沒寫 = {d['代號'] for d in 語.取欄(看.帳.行們, '空') if not d['原字']}
    誰們 = {看.帳.填.get(x, x) for x in 原[3:5 if 要[0] == '移轉' else 4] if x not in 沒寫 and x != '外'}
    物 = 要[5] if 要[0] == '移轉' else 要[4]
    做們 = {看.原形(要[5].lower())} if 要[0] == '份' else {看.動詞(要), *(看.原形(w.lower()) for 格, _, w in 看.文們(要) if 格 == '依')}
    if 要[0] == '裝載':
        from 接基本行 import 基本行
        做們 |= {d['原形'] for q in 語.取欄(看.帳.行們, '問法') if q['原問句'] for d in 語.取欄(基本行(q['原問句']), '動')}
    率們 = [f for f in 事們 if f[0] == '做率' and str(f[7]) != 'x' and (物 in 看.提過) and (看.原形(f[4]) in 做們) and (詞形.單(f[5].lower()) == 詞形.單(看.叫(物).lower())) and (not 誰們 or 誰們 == {f[3]})]
    if not 率們 or len({f[5] for f in 率們}) > 1 or any((f[0] == '做流' and f[3] in {g[3] for g in 率們} for f in 事們)) or any((f[0] == 要[0] and f[1] != 要[1] and (物 in f[3:6]) for f in 事們)):
        return 要
    們 = sorted({f[3] for f in 率們})
    if (缺 := next((p for p in 們 if not any((f[0] == '做量' and {*p.split('+')} & {*f[3].split('+')} for f in [*事們, *看.同問]))), '')):
        raise 分不清(題目沒說(f'{看.叫(缺)} 做了多久，沒說'))
    if not 誰們:
        看.沒寫誰做 = True
    return ['做量', *要[1:3], '+'.join(們), *率們[0][4:6], 'x']

def 每段幾台(事們: list, 要, 看) -> list:
    from 事實_做量 import 單位
    from 事實種類 import 分不清
    率們 = [f for f in 事們 if f[0] == '做率' and str(f[7]) != 'x']
    if len(率們) != 1 or 率們[0][3] not in 看.提過 or (not 看.提過[率們[0][3]].字[:1].islower()):
        return 事們
    誰, 名 = (率們[0][3], lambda x: 詞形.單(看.提過[x].字.lower().split()[-1]) if x in 看.提過 else x)
    號 = lambda f: f[1][1:].split('.')[0]
    那台 = {f[4] for f in 事們 if f[0] == '量' and str(f[5]) == '1' and (f[4] != 誰) and (名(f[4]) == 名(誰)) and any((g[0] == '做量' and g[3] == f[4] and (號(g) == 號(f)) for g in 事們))}
    事們 = [[*f[:3], *(誰 if x in 那台 else x for x in f[3:])] if f[0] in ('量', '做量') else f for f in 事們]
    幾們 = [f for f in 事們 if f[0] == '量' and f[4] == 誰 and str(f[5]).isdigit()]
    段們 = [f for f in 事們 if f[0] == '做量' and f[3] == 誰 and (str(f[6]) != 'x') and (單位(f[5])[0] == '時')]
    if 要[0] == '量' and 要[4] == 誰 and 段們:
        們 = [f for f in 看.帳.事實 if f[0] == '量' and f[4] == 誰 and str(f[5]).isdigit() and (號(f) not in {號(g) for g in 段們})]
        if not 們 and len({str(f[5]) for f in 看.帳.事實 if f[0] == '量' and f[4] == 誰}) > 2:
            raise 分不清(f'{看.叫(誰)} 一共有幾個，沒說')
        return [[*f[:5], 們[0][5], *f[6:]] if 幾們 and f is 幾們[0] and 們 else f for f in 事們 if f not in 幾們[1:]]
    if 要[0] == '量' and 要[4] == 誰:
        return [f for f in 事們 if f not in 率們]
    走來 = [f for f in 事們 if f[0] in ('移轉', '做') and (物 := (f[5] if f[0] == '移轉' else f[3])) in 看.提過 and (名(物) == 名(誰))]
    if 要[0] == '做量' and 段們 and (別 := next((f[3] for f in 事們 if f[0] == '做量' and f[3] in 看.提過 and (f[3] != 誰) and (單位(f[5])[0] == '時') and (名(f[3]) == 名(誰) or 看.提過[f[3]].類 == '未定')), '')):
        raise 分不清(f'{看.叫(別)} 是哪幾個 {看.叫(誰)}，沒接上')
    if len(幾們) < 2 and (not 走來) or not 段們:
        return 事們
    if 誰 in 要[3:5] and next((x.多 for n, 們 in 看.帳.提到們 if str(n) == 號(要) for x in 們 if x.號 == 誰), None) is False:
        raise 分不清(f'問的是一個 {看.叫(誰)}，哪一個、做了哪幾段沒說')
    段號 = {號(f) for f in 段們}
    本來 = {str(f[5]) for f in 幾們 if 號(f) not in 段號}
    出 = []
    for f in 事們:
        if f in 段們:
            這 = {str(g[5]) for g in 幾們 if 號(g) == 號(f)} or (本來 if not any((int(號(g)) < int(號(f)) for g in 走來)) else set())
            if len(這) != 1 or (本來 and (not any((g[0] == '移轉' and g[3] == '外' for g in 走來))) and (int(next(iter(這))) > max(map(int, 本來)))):
                raise 分不清(f'{看.叫(誰)} 那一段有幾個在做，沒說清楚')
            台 = next(iter(這))
            看.記下(f'{看.叫(誰)} 做了 {f[6]} {f[5]}，{台} 個在做', f"算進去 {' '.join((g[1] for g in 幾們))}：一個一個算是 {F(str(f[6])) * int(台)}")
            看.__dict__.setdefault('乘過幾隻', {})[f[1]] = 誰
            f = [*f[:6], str(F(str(f[6])) * int(台)), *f[7:]]
        if f not in 幾們 and f not in 走來:
            出.append(f)
    成段 = [f for f in 出 if f[1] in {g[1] for g in 段們} and f[0] == '做量' and (f[3] == 誰)]
    if len(成段) > 1 and 要[0] == '做量' and (單位(要[5])[0] == 單位(率們[0][5])[0]) and (len({單位(f[5]) for f in 成段}) == 1) and (len({看.原形(f[4]) for f in 成段} - {看.原形(率們[0][4])}) <= 1) and (not 看.哪天(要)):
        合 = [*成段[0][:6], str(sum((F(str(f[6])) for f in 成段))), *成段[0][7:]]
        出 = [合 if f is 成段[0] else f for f in 出 if f is 成段[0] or not any((f is g for g in 成段))]
    return 出
