# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 看表 import 指揮帳, 換空格, 源們
我 = '整理_分完'

def _頭(名: str) -> str:
    import 詞形
    return 詞形.單(名.split()[-1].lower()) or 名.split()[-1].lower()

def _幾個人(帳, 表: list, 句: str, 源: dict) -> tuple:
    群 = [(f[4], int(f[5])) for f in 表 if f[0] == '量' and 源.get(f[1], ['', '', '', ''])[3] == 句 and (f[4] in 帳.提過) and (帳.提過[f[4]].類 == '人') and str(f[5]).isdigit()]
    if len(群) == 1:
        return ([_頭(帳.提過[群[0][0]].字)], 群[0][1])
    們 = next((x for n, x in 帳.提到們 if f'句{n}' == 句), [])
    名 = [x.字 for x in 們 if x.類 == '人']
    return (名, len(名)) if not 群 and len(名) > 1 and all((w[:1].isupper() for w in 名)) else ([], 0)

def _是其中一個(誰: str, 名們: list) -> bool:
    from 常識.兩半 import 另一種
    return 誰 in 名們 if 名們[0][:1].isupper() else ' ' in 誰 and _頭(誰) == 名們[0] or bool(另一種(_頭(誰), 名們[0])) if 誰 else False

def 另寫(行們: list) -> list:
    import 交接
    帳, 源 = (指揮帳(行們), 源們(行們))
    表 = [換空格(f, 帳.填) for f in 帳.事實]
    堆 = [f for f in 表 if f[0] == '量' and f[1] in 源 and (源[f[1]][4] == '持有·一起分') and str(f[5]).isdigit()]
    if len(堆) != 1:
        return 行們
    (號, 時, 主, 物), 句 = (堆[0][1:5], 源[堆[0][1]][3])
    名們, 幾人 = _幾個人(帳, 表, 句, 源)
    拿 = []
    for f in (f for f in 表 if f[1] != 號):
        去, 什麼, 值 = (f[4], f[5], f[6]) if f[0] in ('移轉', '取分') else (f[3], f[4], f[5]) if f[0] == '量' else ('', '', '')
        if 什麼 == 物 and 去 in 帳.提過:
            拿.append((帳.提過[去].字, str(值), f[1]))
    是數 = lambda i, 值: 值.isdigit() or (not i and re.fullmatch('\\d+/\\d+', 值))
    if not 名們 or not 拿 or len(拿) != 幾人 - 1 or (len({誰 for 誰, *_ in 拿}) != len(拿)) or any((not 是數(i, 值) or not _是其中一個(誰, 名們) for i, (誰, 值, _) in enumerate(拿))):
        return 行們
    另 = next((w for w in 名們 if w not in {誰 for 誰, *_ in 拿})) if 名們[0][:1].isupper() else f'other {名們[0]}'
    新, 展 = ([], {})
    for i, (名, 值, 從) in enumerate([*拿, (另, '其餘', 拿[-1][2])], 1):
        新號 = f'{從}分{i}'
        展.setdefault(從, []).append(新號)
        新 += [f'(份 {新號} {時} {主} {物} "{名}" {值} (性質 分好的))', f'(源 {新號} {我} {源[從][3]} 佔一份 _ (文 條@0 "{名}") (文 依@0 "{號}"))', 語.行('衍生', 新號, f'{從} {號}', '分完', 我)]
    新 += [語.行('展開', 從, ' '.join(們), '分完', 我) for 從, 們 in 展.items()]
    try:
        return 交接.合入(行們, 新, 我)
    except ValueError:
        return 行們

def _叫法(名: str, 名們: list, 字: set, 頭們: set) -> bool:
    from 常識.兩半 import 兩個裡另一個, 另一種
    from 數詞 import 第幾, 第幾字
    幾人 = len(名們)
    *樣, 頭 = 名.split()
    if not 樣:
        return 頭 in 字 | 頭們
    叫 = lambda k: {第幾字[k]} | ({'last'} if k == 幾人 else set())
    if 樣 != ['other']:
        return 頭 in 頭們 and bool({樣[0], *(叫(第幾[樣[0]]) if 樣[0] in 第幾 and 第幾[樣[0]] <= 幾人 else ())} & 字)
    別 = [n for n in 名們 if n != 名]
    說過的 = {第幾[n.split()[0]] for n in 別 if ' ' in n and n.split()[0] in 第幾}
    剩 = {*range(1, 幾人 + 1)} - 說過的
    可以叫 = {'other'} | (叫(next(iter(剩))) if len(剩) == 1 and len(說過的) == len(別) else set())
    if len(別) > 1:
        return 頭 in 頭們 and bool(可以叫 & 字)
    *別樣, 別頭 = 別[0].split()
    return 頭 in 頭們 and bool((可以叫 | (兩個裡另一個(別樣[0]) if 別樣 else set())) & 字) or (not 別樣 and 另一種(別頭, 頭) in 頭們)

def 讀(問的: list, 行們: list) -> list:
    from 概念 import 群和份
    我的 = {x.split()[1] for x in 行們 if x.startswith('(源 ') and x.split()[2] == 我}
    份們 = [x for x in 行們 if x.startswith('(份 ') and x.split()[1] in 我的]
    問數 = [d for d in 語.取欄(問的, '數') if d['值'] == 'x']
    if not 份們:
        return []
    問 = 語.取欄(問的, '問')
    說過的動作 = {x.split()[4] for x in 行們 if x.startswith('(源 ') and x.split()[1] in {y.split('｜')[1] for y in 行們 if y.startswith('展開｜')}}
    if len(問數) != 1 or len(問) != 1 or 問[0]['算什麼'] != '幾個' or 語.取(問的, '要') or any(({'合計', '剩下'} & {*d['字'].split()} for d in 語.取欄(問的, '問法'))) or any((d['怎麼'] == '每一個' for d in 語.取欄(問的, '提到'))):
        return []
    料 = 群和份.看(問的, 0)
    if len(料.動們) != 1 or (料.類.get(料.動們[0]['號']) not in ('拿到', '有') and 料.動們[0]['原形'] not in 說過的動作):
        return []
    卡 = {x.split('=')[0]: x.split('=')[2].split('@')[0].removesuffix('·多') for d in 語.取欄(行們, '句') for x in d['提到'].split('、') if x}
    if 問數[0]['跟'] in 料.卡 and 料.名(問數[0]['跟']) != _頭(卡.get(份們[0].split()[4], '')):
        return []
    字 = {d['原字'].lower() for 種 in ('詞', '字', '代', '數') for d in 語.取欄(問的, 種)} | {d['修'].lower() for d in 語.取欄(問的, '修')}
    名們 = [x.split('"')[1].lower() for x in 份們]
    中 = [x for x, 名 in zip(份們, 名們) if _叫法(名, 名們, 字, {_頭(w) for w in 字 if w})]
    if len(中) != 1:
        return []
    句號 = 1 + max((int(d['號']) for d in 語.取欄(行們, '句')))
    return [f'''(份 S{句號}.1 {' '.join(中[0].split()[2:5])} "{中[0].split(chr(34))[1]}" x)''']
