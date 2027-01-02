# -*- coding: utf-8 -*-
from __future__ import annotations
import 載入
import contextvars
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 字的用處
from 移轉讀者 import 切詞
from 讀者寫行 import 一句, 數字
沒寫 = '沒寫'
整題幾種: contextvars.ContextVar = contextvars.ContextVar('整題幾種隔', default=0)

def 量什麼(名: str) -> tuple:
    import 單位換算
    u = 單位換算.單位(名)
    if not u:
        return ('', F(0))
    return ('時間' if u.dim == '時間' else '長度' if u.dim.startswith('長度') else '', F(u.factor))

def _照位(d) -> int:
    return int(d['位']) if d.get('位') else -1

def _鄰居們(行們: list, 詞: dict, 單們: list) -> dict | None:
    from . import 排著
    隔著, 修 = (排著.字表()['隔著'], 語.取欄(行們, '修'))
    們 = [詞[r['誰']] for r in 語.取欄(行們, '角') if r['角色'] == '內' and r['依據'] == 'between' and (r['號'] in {d['號'] for d in 單們}) and (r['誰'] in 詞)]
    return 們[0] if len(們) == 1 and 們[0]['單複'] == '多' and (們[0]['原形'] in 隔著 or any((m['號'] == 們[0]['號'] and m['修'].lower() in 隔著 for m in 修))) else None

def 看隔(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位']}
    數們 = sorted({d['位']: d for d in 語.取欄(行們, '數') if d['位'] and d['原字'].lower() not in ('a', 'an')}.values(), key=_照位)
    動們 = [v for v in 語.取欄(行們, '動') if v['位']]
    角, 字們 = (語.取欄(行們, '角'), sorted([d for 種 in ('字', '修') for d in 語.取欄(行們, 種) if d['位']], key=_照位))
    if any((載入.表('概念/字表_先後.json')['動作'].get(v['原形'], [''])[0] == '倍' for v in 動們)):
        return None
    if not 動們 and len(語.取欄(行們, '用處')) < 2 or any((v['情形'] in ('沒做', '不能', '還沒') for v in 動們)):
        return None
    單們 = sorted([d for d in 詞.values() if 量什麼(d['原形'])[0]], key=_照位)
    每 = [d for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個' and d['位']]
    間 = [d for d in 詞.values() if d['原形'] == 'interval']
    開 = [d for d in 字們 if (d.get('原字') or d.get('修')).lower() == 'apart']
    實 = [n for n in 數們 if n['值'].replace('.', '', 1).replace('/', '', 1).isdigit()]
    鄰 = _鄰居們(行們, 詞, 單們)
    if 鄰 and (not 開) and (len(單們) == 1) and (len((後 := [n for n in 實 if n['跟'] == 單們[0]['號']])) == 1):
        起, 說 = (0, '相隔')
    elif 開 and len(單們) == 1:
        後 = [n for n in 實 if n['跟'] == 單們[0]['號'] or (_照位(n) < _照位(單們[0]) and 0 < _照位(單們[0]) - _照位(n) - len(n['原字']) < 3)]
        起, 說 = (_照位(後[0]) - 1 if 後 else 0, '相隔')
        if 語.取欄(行們, '並列') or any((n['值'] in ('2', 'both') and n not in 後 for n in 數們)):
            return None
    elif 間 and 單們:
        起, 說 = (_照位(間[0]), '相隔')
        後 = [n for n in 實 if _照位(n) > 起 and _照位(n) < _照位(單們[-1])]
    elif 每 and len(單們) == 1 and (_照位(每[0]) < _照位(單們[0])) and any((d['怎麼'] == '前面的' for d in 語.取欄(行們, '提到'))) and any((r['角色'] == '量' and r['誰'] == 單們[0]['號'] for r in 角)):
        後 = [n for n in 實 if n['跟'] == 單們[0]['號']]
        起, 說, 實 = (0, '相隔', 後)
    elif 每 and any((n['位'] == 每[0]['位'] and n['值'] == 'every' for n in 語.取欄(行們, '數'))):
        起, 說 = (_照位(每[0]), '每')
        路上 = any((r['角色'] == '處' and r['號'] == 動們[0]['號'] and (r['依據'] in ('along', 'around')) for r in 角)) if 動們 else False
        迄 = (min if 路上 else max)([_照位(d) for d in 單們 if _照位(d) > 起], default=-1)
        後 = [n for n in 實 if 起 < _照位(n) < 迄]
        if not any((起 < _照位(d) for d in 單們)) or any((起 < _照位(d) < 迄 and d not in 單們 for d in 詞.values())):
            return None
    else:
        return None
    誰們 = [r['誰'] for v in 動們[:1] for 色 in ('主', '受') for r in 角 if r['號'] == v['號'] and r['角色'] == 色 and (r['誰'] in 詞) and (r['誰'] not in {d['號'] for d in 單們})]
    if not 動們 and len(每) > 1:
        誰們 = [d['號'] for d in sorted(詞.values(), key=_照位)[:1] if d not in 單們 and (not any((n['跟'] == d['號'] and n['值'] != '1' for n in 數們)))]
    if 鄰 and 說 == '相隔':
        誰們 = [x for x in 誰們 if x != 鄰['號']] or [鄰['號']]
    if not 誰們 and (not any((r['角色'] == '主' and r['誰'] in {d['號'] for d in 字們} for r in 角))):
        return None
    if 開 and (not 誰們 or 詞[誰們[0]]['單複'] != '多'):
        return None
    if (開 or 間 or 鄰) and any(('排成一排' not in 字的用處(詞[r['誰']]['原形']) for r in 角 if r['角色'] in ('處', '受') and r['號'].startswith('動') and (r['依據'] not in ('along', 'around')) and (r['誰'] in 詞) and (r['誰'] not in {誰們[0] if 誰們 else '', *(d['號'] for d in 單們 + 間 + ([鄰] if 鄰 else []))}))):
        return None
    受們 = [r['誰'] for r in 角 if 動們 and r['號'] == 動們[0]['號'] and (r['角色'] in ('受', '量')) and (r['誰'] in 詞) and (r['誰'] not in {*誰們[:1], *(d['號'] for d in 單們)})]
    if 說 == '每' and any((n['跟'] in 受們 for n in 語.取欄(行們, '數'))):
        return None
    組 = []
    for n in 後:
        單 = next((d for d in 單們 if _照位(d) > _照位(n)), None)
        if 單 is None:
            return None
        組.append((n, 單))
    if not 組 and 說 == '每':
        單 = next((d for d in 單們 if _照位(d) > 起))
        隔一 = any((m['號'] == 單['號'] and m['修'].lower() == 'other' for m in 語.取欄(行們, '修')))
        組 = [(2 if 隔一 else 1, 單)] if 隔一 or (誰們 and 詞[誰們[0]]['型別'] not in ('人', '動物', '一群人')) else []
    if not 組 or len({量什麼(單['原形'])[0] for _, 單 in 組}) != 1:
        return None
    if 說 == '每' and len(組) == 1 and any((n['跟'] in 誰們[:1] and n['值'] != '1' and (n['怎麼跟'] != '編號') for n in 數們 if n['原字'].lower() not in ('both', 'each', 'the'))):
        return None
    另 = [n for n in 實 if n not in 後 and n['跟'] not in 誰們[:1] and (n['怎麼跟'] != '省略') and (not 是鐘點(n, 行們)) and (not (說 == '每' and 路上 and (n['怎麼跟'] == '修' or n['值'] == '1' or any((d['號'] == n['跟'] and d['位'] and (_照位(d) > 迄) for d in 單們)))))]
    return None if 另 else (詞[誰們[0]] if 誰們 else None, 動們[0] if 動們 else None, 組, 說)

def 看路(行們: list, 誰: dict | None, 單們: list) -> tuple | None:
    from . import 排著
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位']}
    角, 數們 = (語.取欄(行們, '角'), 語.取欄(行們, '數'))
    路們 = [(r['誰'], r['依據']) for r in 角 if r['角色'] == '處' and r['號'].startswith('動') and (r['依據'] in ('along', 'around')) and (r['誰'] in 詞)]
    if not 路們:
        return ()
    if len(路們) != 1 or 誰 is None:
        return None
    (路, 怎麼), 頭尾字 = (路們[0], 排著.字表()['頭尾'])
    頭尾 = sorted([d for d in 詞.values() if d['原形'] in 頭尾字], key=_照位)
    別 = [d for d in 詞.values() if d['號'] not in {誰['號'], 路} and d not in 單們 and (d not in 頭尾) and (d['原形'] != 誰['原形'])]
    if 別:
        return None
    長們 = [(n, m) for n in 數們 for m in 語.取欄(行們, '修') if n['跟'] == 路 and n['怎麼跟'] == '修' and (m['號'] == 路) and (量什麼(m['修'])[0] == '長度')]
    量們 = [(n, d) for r in 角 if r['角色'] == '量' and r['誰'] in 詞 for d in [詞[r['誰']]] for n in 數們 if n['跟'] == d['號'] and any((q['號'] == r['號'] and q['角色'] == '主' and (q['誰'] == 路) for q in 角))]
    長 = (長們 + 量們)[0] if len(長們 + 量們) == 1 else (None, None)
    if 怎麼 == 'around':
        return None if 頭尾 or len(長們 + 量們) > 1 else ('繞一圈', '繞一圈', 詞[路], *長, '周長')
    沒 = sorted([int(d['位']) for 種 in ('字', '數', '動') for d in 語.取欄(行們, 種) if d['位'] and d['原字'].lower() in 排著.字表()['沒有']])
    格, 前 = ({}, -1)
    for d in 頭尾:
        有 = '沒有' if any((前 < p < _照位(d) for p in 沒)) else '有'
        兩 = d['單複'] == '多' or any((n['跟'] == d['號'] and n['值'] in ('both', 'each') for n in 數們))
        for 哪 in ('頭', '尾') if 兩 else ('尾',) if d['原形'] == 'end' else ('頭',):
            if 哪 in 格:
                return None
            格[哪] = f'{哪}{有}'
        前 = _照位(d)
    動們 = 語.取欄(行們, '動')
    if not 頭尾 and any((v['原形'] in 頭尾字 for v in 動們)) and (len((含 := [v['原形'] for v in 動們 if v['原形'] in ('include', 'exclude')])) == 1):
        格 = {哪: f"{哪}{('有' if 含[0] == 'include' else '沒有')}" for 哪 in ('頭', '尾')}
    if 頭尾 and len(格) != 2 or (沒 and (not 頭尾)) or len(長們 + 量們) > 1:
        return None
    return (格.get('頭', '路邊'), 格.get('尾', '路邊'), 詞[路], *長, '長')

def 一圈多長(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位']}
    角, 動們 = (語.取欄(行們, '角'), [v for v in 語.取欄(行們, '動') if v['位']])
    數們 = [n for n in 語.取欄(行們, '數') if n['原字'].lower() not in ('a', 'an')]
    繞 = [d for d in 語.取欄(行們, '字') if d['原字'].lower() == 'around' and any((r['角色'] == '樣' and r['誰'] == d['號'] for r in 角))]
    主 = [r['誰'] for r in 角 if r['角色'] == '主' and r['誰'] in 詞]
    量 = [r['誰'] for r in 角 if r['角色'] == '量' and r['誰'] in 詞]
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or (not 繞) or (len(主) != 1) or (len(量) != 1) or (len(詞) != 2) or (len(數們) != 1) or (數們[0]['跟'] != 量[0]) or (量什麼(詞[量[0]]['原形'])[0] != '長度'):
        return None
    return (詞[主[0]], 數們[0], 詞[量[0]])

def 是鐘點(n: dict, 行們: list) -> bool:
    跟 = next((d for d in 語.取欄(行們, '詞') if d['號'] == n['跟']), None)
    return ':' in n['原字'] or (bool(跟) and 跟['原字'].lower().replace('.', '') in ('am', 'pm'))

def 幾點(行們: list) -> list:
    出 = []
    for n in 語.取欄(行們, '數'):
        if not n['位'] or not 是鐘點(n, 行們):
            continue
        午 = next((d['原字'].lower().replace('.', '') for d in 語.取欄(行們, '詞') if d['號'] == n['跟']), '')
        出.append(f"{(n['原字'] if ':' in n['原字'] else n['原字'] + ':00')}{(午 if 午 in ('am', 'pm') else '')}")
    出 += [{'noon': '12:00pm', 'midnight': '12:00am'}[d['原字'].lower()] for d in 語.取欄(行們, '詞') if d['原字'].lower() in ('noon', 'midnight')]
    return list(dict.fromkeys(出))

def 一起的字(行們: list) -> list:
    return sorted({int(d['位']) for 種, 格 in (('字', '原字'), ('詞', '原字'), ('修', '修'), ('動', '原形')) for d in 語.取欄(行們, 種) if d['位'] and '一起做' in 字的用處(d[格].lower())})

def 一起(行們: list) -> bool:
    return bool(一起的字(行們)) or any((r['角色'] == '共' for r in 語.取欄(行們, '角'))) or any((n['值'] == 'both' for n in 語.取欄(行們, '數'))) or any((m['修'].lower() == 'same' and d['原形'] == 'time' for d in 語.取欄(行們, '詞') for m in 語.取欄(行們, '修') if m['號'] == d['號']))

def 記整題(句們: list) -> None:
    from 基本 import 讀 as 剖
    幾 = 0
    for s in 句們:
        行們 = 剖(s)
        單們 = {d['號'] for d in 語.取欄(行們, '詞') if d['位'] and 量什麼(d['原形'])[0] == '時間'}
        幾 += len(得[2]) if (得 := 看隔(行們)) else sum((n['值'] == 'every' and n['跟'] in 單們 for n in 語.取欄(行們, '數')))
    整題幾種.set(幾)

def 讀(句: str) -> list:
    if 'x' in 句.split():
        return []
    from 基本 import 讀 as 剖
    行們 = 剖(句)
    得 = 看隔(行們)
    圈 = None if 得 else 一圈多長(行們)
    路 = 看路(行們, 得[0], [d for d in 語.取欄(行們, '詞') if d['位'] and 量什麼(d['原形'])[0]]) if 得 else ()
    if 路 is None:
        return []
    同起 = 整題幾種.get() >= 2 and 一起(行們)
    if not 得 and (not 同起) and (not 圈):
        return []
    筆 = 一句(句, '行成事實')
    修 = 語.取欄(行們, '修')
    筆數 = {d.位: d for d in 筆.數}

    def 名(d):
        起 = min([int(d['位']), *(int(m['位']) for m in 修 if m['號'] == d['號'] and m['位'] and (int(m['位']) < int(d['位'])))])
        return 筆.名(起, int(d['位']) + len(d['原字']))

    def 數(n):
        return str(n) if isinstance(n, int) else 筆數.get(int(n['位'])) or 數字(int(n['位']), n['原字'], n['值'])
    點 = 幾點(行們)
    格裡的 = {int(n['位']) for n, _ in 得[2] if not isinstance(n, int)} if 得 else set()
    依 = tuple((d for d in 筆.數 if d.位 not in 格裡的))
    if 圈:
        筆.寫('尺寸', 名(圈[0]), '周長', 圈[2]['原字'], 數(圈[1]), 角色='尺寸', 依=(筆.名(int(圈[2]['位']), int(圈[2]['位']) + len(圈[2]['原字'])),))
    if 路 and 路[3]:
        單字 = 路[4].get('原字') or 路[4]['修']
        筆.寫('尺寸', 筆.名(int(路[2]['位']), int(路[2]['位']) + len(路[2]['原字'])), 路[5], 單字, 數(路[3]), 角色='尺寸', 依=(筆.名(int(路[4]['位']), int(路[4]['位']) + len(單字)),))
    if 得:
        誰, 動, 組, 說 = 得
        幾個 = next((n for n in 語.取欄(行們, '數') if 誰 and n['跟'] == 誰['號'] and n['值'].isdigit() and (n['原字'].lower() not in ('a', 'an'))), None) if 說 == '相隔' and len(組) == 1 else None
        依 = tuple((d for d in 依 if not 幾個 or d.位 != int(幾個['位'])))
        for n, 單 in 組:
            筆.寫('隔', 名(誰) if 誰 else 沒寫, 筆.名(int(動['位']), int(動['位']) + len(動['原字'])) if 動 else 沒寫, 名(單) if 單['位'] else '無', 數(n), 數(幾個) if 幾個 else 沒寫, *(路[:2] if 路 else (點[0] if len(點) in (1, 2) and (not 同起) else 沒寫, 點[1] if len(點) == 2 and (not 同起) else 沒寫)), 角色='隔', 依=依)
            依 = ()
    if 同起:
        動 = next((v for v in 語.取欄(行們, '動') if v['位']), None)
        主 = next((d for r in 語.取欄(行們, '角') if r['角色'] == '主' for d in 語.取欄(行們, '詞') if d['號'] == r['誰'] and d['位']), None)
        if 動 is None or (not 得 and [n for n in 語.取欄(行們, '數') if n['值'][:1].isdigit() and n['值'] not in ('1', '2') and (not 是鐘點(n, 行們))]):
            return []
        筆.寫('隔', 筆.名(int(主['位']), int(主['位']) + len(主['原字'])) if 主 else 沒寫, 筆.名(int(動['位']), int(動['位']) + len(動['原字'])), '無', 沒寫, 沒寫, f"一起{(點[0] if len(點) == 1 else '')}", 沒寫, 角色='一起', 依=依)
    看過 = set()
    for 種 in ('動', '字', '詞', '代', '串', '旁', '數', '修'):
        for d in 語.取欄(行們, 種):
            if d.get('位'):
                看過 |= {*range(int(d['位']), int(d['位']) + len(d.get('原字') or d.get('修')))}
    for w in 切詞(筆):
        if w.起 in 看過 or (得 and w.低 in {r['依據'] for r in 語.取欄(行們, '角') if r['依據'] in ('along', 'around', 'between')}):
            筆.用到('隔多久', w.起, w.止)
    return 筆.行們
