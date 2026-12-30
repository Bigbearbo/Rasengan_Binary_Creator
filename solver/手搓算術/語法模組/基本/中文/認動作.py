# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 常識 import 中文數
from 基本.中文 import 詞庫
from 基本.中文.本子 import 動作, _類們, _當介詞, _是方向, 表, _含, 還沒發生的條件

def _說的不是這個動作(本, 情, t, 的) -> bool:
    次 = 本.看(情.k + 1)
    if 次 is None or 次.k >= t.k:
        return False
    把 = 次.是('介') and _含(表['介詞']['受'], 次.字)
    if 的 is None and (not 把):
        return False
    k = 的.k if 的 is not None else _過小字(本, t.k + 1)
    說樣子 = 本.看(k) is not None and 本.看(k).是('的') and any((x.是('動') and (not x.是('情形', '介')) for x in 本.塊[次.k:k]))
    間 = [g for g in 本.組 if 次.k < g.起 and g.迄 < (t.k if 的 is None else 的.k)]
    屬前 = not 把 or (bool(間) and (not all((g.號.startswith(('人', '代')) or (g.頭 is not None and (g.頭.是('人名', '代') or 詞庫.查(g.頭.字)['型別'][:1] == ['人'])) for g in 間))))
    if 的 is not None:
        return 說樣子 and 屬前 and (把 or (次.是('動') and (not 次.是('介'))))
    return 說樣子 and (not 屬前)

def _過小字(本, k):
    while 本.看(k) is not None and (_是方向(本, 本.看(k)) or 本.看(k).是('做完')):
        k += 1
    return k

def _情形(本, t):
    前 = [x for x in 本.塊[:t.k] if 本.小句(x.k) == 本.小句(t.k)]
    過的 = None
    for x in reversed(前):
        if x.是('的'):
            過的 = 過的 or x
            continue
        if x.是('動') and (not x.是('情形', '介', '方向')):
            if 過的 is not None and _過小字(本, x.k + 1) == 過的.k:
                continue
            break
        if x.是('情形') and _說的不是這個動作(本, x, t, 過的):
            break
        if x.是('情形') and (not (x.是('介') and 本.看(x.k + 1) is not None and (not 本.看(x.k + 1).是('動')))):
            本.用(x)
            鄰 = 本.看(x.k - 1)
            if 鄰 is not None and 鄰.是('情形') and (本.小句(鄰.k) == 本.小句(x.k)):
                本.用(鄰)
            return next((k for k, v in 表['情形'].items() if _含(v, x.字)))
    k = t.k + 1
    while 本.看(k) is not None and (_是方向(本, 本.看(k)) or 本.看(k).是('介')):
        k += 1
    if 本.看(k) is not None and 本.看(k).是('做完'):
        本.用(本.看(k))
        return '發生'
    if any((x.是('做完') for x in 前[-2:])):
        本.用(*[x for x in 前[-2:] if x.是('做完')])
        return '發生'
    return ''

def _只是副詞(本, t):
    後 = 本.看(t.k + 1)
    return t.是('只數動作') and 後 is not None and 後.是('動', '情形', '只數動作', '多少') and (not 後.是('介', '方向'))

def _小字改類(本, t, 類) -> str:
    後, 再後 = (本.看(t.k + 1), 本.看(t.k + 2))
    if 後 is None or 本.小句(後.k) != 本.小句(t.k):
        return 類
    for r in 表['動作加小字'][1:]:
        if r.get('原來的類', 類) == 類 and _含(r.get('字', t.字), t.字) and _含(r['小字'], 後.字) and ('後面接' not in r or (再後 is not None and 再後.是(r['後面接']) and (not 再後.是('介', '方向')))) and ('後面不是' not in r or (再後 is not None and (not _含(r['後面不是'], 再後.字)))):
            return r['變成']
    return 類

def _補方向(本, t):
    if not t.是('方向') or (本.看(t.k + 1) is not None and 本.小句(t.k + 1) == 本.小句(t.k) and (not 本.看(t.k + 1).是('做完')) and (not (_含(表['進貨'], t.字) and any((g.起 == t.k + 1 and g.數 is None and (g.頭 is not None) and set(詞庫.查(g.頭.字)['型別']) & {'容器', '家具', '地方', '車'} for g in 本.組))))) or any((g.方位 is t or t in g.塊 for g in 本.組)):
        return None
    前 = next((d for d in reversed(本.動) if d.塊 is not None and 本.小句(d.塊.k) == 本.小句(t.k)), None)
    if 前 is not None and any((g.迄 == t.k - 1 and g.起 > 前.塊.k and (g.數 is not None) and (not (g.頭 is not None and (g.頭.是('人名', '代') or 詞庫.查(g.頭.字)['型別'][:1] == ['人']))) for g in 本.組)) and (前.類 == '放' or _含(表['能補方向的'], 前.塊.字)):
        return 前
    return None

def 從幾點到幾點(本):
    本.一段 = []
    時 = lambda g: g.號.startswith('時間') and g.每 is None
    for t in 本.塊:
        if not _含(表['介詞']['到'], t.字) or t.k in 本.用過:
            continue
        前 = [g for g in 本.組 if g.迄 < t.k and 本.小句(g.起) == 本.小句(t.k)]
        後 = [g for g in 本.組 if g.起 > t.k]
        頭 = len(前)
        while 頭 and 時(前[頭 - 1]) and (前[頭 - 1].迄 == (前[頭].起 if 頭 < len(前) else t.k) - 1):
            頭 -= 1
        尾 = 0
        while 尾 < len(後) and 時(後[尾]) and (後[尾].起 == (後[尾 - 1].迄 if 尾 else t.k) + 1):
            尾 += 1
        從 = 本.看(前[頭].起 - 1) if 頭 < len(前) else None
        if not 尾 or 從 is None or (not _含(表['介詞']['從'], 從.字)):
            continue
        本.一段.append((前[頭:], 後[:尾]))
        for g in 前[頭:] + 後[:尾]:
            g.掛, g.介 = (True, None)
        本.用(從, t)

def _分著做(本, t) -> bool:
    後 = 本.看(t.k + 1)
    return _含(表['平分'], t.字) and 後 is not None and (本.小句(後.k) == 本.小句(t.k)) and 後.是('動') and (not 後.是('情形', '介', '方向')) and (_含(表['變成幾份'], 後.字) or '放' in _類們(後.字))

def 認動作(本):
    條件 = 還沒發生的條件(本)
    for t in 本.塊:
        if _只是副詞(本, t) or t.k in 本.用過:
            continue
        if (補 := _補方向(本, t)) is not None:
            本.寫('修', 補.號, t.字, t.位, '修飾')
            本.用(t)
            continue
        if not t.是('動') or t.是('情形') or _當介詞(本, t) or _是方向(本, t) or any((t in g.塊 for g in 本.組)):
            continue
        if _分著做(本, t):
            continue
        類們 = _類們(t.字)
        前情 = next((x for x in reversed(本.動) if 本.小句(x.塊.k) == 本.小句(t.k)), None)
        if 前情 is not None and any((x.是('的') or _含(表['換了一件事'], x.字) for x in 本.塊[前情.塊.k:t.k])):
            前情 = None
        情 = _情形(本, t) or (前情.情 if 前情 is not None and 前情.情 in ('打算', '還沒', '沒做', '不能') else '') or ('發生' if 類們[0] in ('有', '是') and (not any((g.每 is not None and g.號.startswith('時間') for g in 本.組))) else '沒說')
        if 前情 is not None and 前情.塊 is not None and _含(表['忘了就沒做'], 前情.塊.字) and (前情.k < t.k) and (本.小句(前情.塊.k) == 本.小句(t.k)):
            情 = '沒做'
        if 情 in ('發生', '沒說') and (not (本.看(t.k + 1) is not None and 本.看(t.k + 1).是('做完'))) and any((_含(表['以後'], x.字) and 本.小句(x.k) == 本.小句(t.k) for x in 本.塊[:t.k])):
            情 = '不知道'
        if 情 == '不知道' and _含(表['剩'], t.字) and any((_含(表['結果會是'], x.字) and 本.小句(x.k) == 本.小句(t.k) for x in 本.塊[:t.k])):
            情 = '沒說'
        if _含(表['沒有就是沒有'], t.字):
            情 = '沒做'
        for c in 條件:
            if t.k in c.前半 and 情 == '發生':
                情 = '沒說'
            elif t.k in c.後半 and 情 in ('發生', '沒說'):
                情 = '不知道'
        號 = 本.新號('動')
        本.寫('動', 號, t.字, t.字 if t.是('動') and _含(表['打幾折']['折'], t.字) else 表['共用原形'].get(t.字, t.字), 情, '沒說', t.位, '認動作')
        本.用(t)
        本.動.append(動作(t, t.位, '是' if t.是('值多少') else '做' if t.是('需要') else _小字改類(本, t, 類們[0]), 號))
        本.動[-1].情 = 情
        if 本.看(t.k - 1) is not None and _分著做(本, 本.看(t.k - 1)):
            本.寫('修', 號, 本.看(t.k - 1).字, 本.看(t.k - 1).位, '修飾')
            本.用(本.看(t.k - 1))
        k = t.k + 1
        while (x := 本.看(k)) is not None and (_是方向(本, x) or x.是('做完')):
            if not x.是('做完'):
                本.寫('修', 號, x.字, x.位, '修飾')
            本.用(x)
            k += 1

def 省動詞(本):
    句們 = {本.小句(t.k) for t in 本.塊}
    for 句 in sorted(句們):
        斷 = max((t.k for t in 本.塊 if 本.小句(t.k) == 句 and t.是('連詞') and any((_含(表['連詞'][k], t.字) for k in ('早於', '晚於', '當時'))) and any((d.塊 is not None and d.k < t.k and (本.小句(d.k) == 句) for d in 本.動))), default=-1)
        if any(((d.塊 is not None and d.形容 is None or getattr(d, '整句', False)) and 本.小句(int(d.k + 0.5)) == 句 and (d.k > 斷) for d in 本.動)):
            continue
        組們 = [g for g in 本.組 if 本.小句(g.起) == 句 and g.號 and (g.起 > 斷) and (not any((getattr(c, '多長', (0,))[0] is g for c in 本.組)))]
        量 = next((g for g in reversed(組們) if g.數 is not None and (not getattr(g, '次', False)) and (not (本.看(g.迄 + 1) is not None and 本.看(g.迄 + 1).是('的') and any((d.塊 is not None and d.形容 is not None and (d.k < g.起) and (本.小句(d.塊.k) == 句) for d in 本.動))))), None)
        if 量 is None or (len(組們) < 2 and (not (量.號.startswith('錢') and any((t.是('合') for t in 本.塊 if 本.小句(t.k) == 句)) or (本.看(量.起 - 1) is not None and 本.看(量.起 - 1).是('合') and (本.小句(量.起 - 1) == 句)))) and (not any((t.是('多少', '性質') and t.k not in 本.用過 for t in 本.塊 if 本.小句(t.k) == 句)))):
            continue
        if getattr(量, '被形容', None) is not None and 量 is 組們[-1] and (not any((t.是('多少', '性質', '各') for t in 本.塊 if 本.小句(t.k) == 句))) and any((d.塊 is not None and 本.小句(d.k) == 句 + 1 for d in 本.動)):
            本.話頭 = (句 + 1, 量)
            continue
        類 = '是' if 量.號.startswith(('度量', '錢', '時間')) and (not any((t.是('多少') for t in 本.塊[:量.起] if 本.小句(t.k) == 句))) else '有'
        號 = 本.新號('動')
        d = 動作(None, 量.數.位, 類, 號)
        d.k, d.量組 = (量.起 - 0.5, 量)
        本.寫('動', 號, '', '', '發生', '沒說', d.位, '省動詞')
        這句 = [t for t in 本.塊 if 本.小句(t.k) == 句]
        前面 = [x for x in 本.動 if x.塊 is not None and 本.小句(x.塊.k) < 句]
        if 類 == '有' and 前面 and (前面[-1].類 != '有') and (not (組們[0] is not 量 and 組們[0].數 is not None and (組們[0].頭 is 組們[0].量 is not None) and (組們[0].量.字 in 表['量詞']['裝'].split()) and (中文數.值(組們[0].數.字) == '1') and any((getattr(g, '量', None) is not None and g.量.字 == 組們[0].量.字 for g in 本.組 if g.迄 < 組們[0].起)))) and (not any((t.是('每', '各', '比', '多少', '性質', '其中', '合', '相差') for t in 這句))) and (not any((_含(表['介詞']['比'], t.字) for t in 這句))):
            本.寫('疑', 號, '省了動作，可能跟前面同一個', '省動詞')
        本.動.append(d)
        if 類 == '有' and len(組們) in (2, 3) and (量 is 組們[-1]) and ((物 := 組們[-2]) is not None) and (len(組們) == 2 or (getattr(物, '群', None) is 組們[0] and 組們[0].起 + 1 == 物.起 and (組們[0].方位 is None))) and (物.數 is not None) and (物.量 is not None or 物.每 is not None) and (量.起 == 物.迄 + 1) and (量.頭 is 量.量) and (量.裝 is None) and (中文數.值(量.數.字) == '1') and any((_含(表['量詞'][x], 量.量.字) for x in ('裝', '組'))) and (not any((_含(表['量詞'][x], 物.量.字 if 物.量 is not None else '') for x in ('度量', '錢', '時間', '次')))):
            本.寫('角', 號, '主', 量.號, '語序', '省動詞')
            本.寫('角', 號, '受', 物.號, '語序', '省動詞')
            d.有.update(('主', '受'))
            for g in 組們:
                g.附 = g.掛 = True
        if len(組們) == 3 and 組們[0].數 is None and (組們[0].方位 is None) and (組們[1].每 is not None) and (組們[1].量 is not None) and (組們[1].量.字 in 表['量詞']['裝'].split()) and (組們[1].裝 is None) and (組們[1].起 == 組們[0].迄 + 1) and (量 is 組們[2]) and 組們[0].號.startswith(('東西', '食物', '飲料', '讀物', '穿戴', '植物')):
            本.寫('角', 組們[1].號, '內', 組們[0].號, '語序', '省動詞')
            組們[0].附 = 組們[0].掛 = True

def _補形容(本, 類, 位, k, g, 角們, 誰):
    d = 動作(None, 位, 類, 本.新號('動'))
    d.k, d.形容, d.量組, d.講完 = (k, g, g, True)
    本.寫('動', d.號, '', '', '發生', '沒說', 位, 誰)
    for x in 角們:
        本.寫('角', d.號, *x)
        d.有.add(x[0])
    本.寫('連', d.號, '形容', g.號, '', 誰)
    本.動.append(d)
    return d

def 東西多長(本):
    for c in 本.組:
        if c.餘 is not None and c.號:
            _補形容(本, '有', c.餘.位, c.起 - 0.5, c, [('受', c.號, '語序', '其餘'), ('剩', f'字{c.餘.k + 1}', '語序', '剩下')], '其餘')
            本.用(c.餘)
        if hasattr(c, '多長'):
            m, 樣 = c.多長
            if _含(表['一部分的量詞']['什麼都是'], m.量.字):
                _補形容(本, '有', m.數.位, m.起 - 0.5, c, [('主', c.號, '語序', '東西多長'), ('受', m.號, '語序', '東西多長')], '東西多長').量組 = m
                m.掛 = True
                continue
            字 = f'字{樣.k + 1}' if 樣 is not None else '沒寫'
            細長 = 樣 is None and _含(表['長度的單位'], m.量.字) and (_含(表['細長的量詞'], c.量.字) if c.量 is not None else 詞庫.查(c.頭.字)['型別'][:1] == ['東西'])
            _補形容(本, '是', m.數.位, m.起 - 0.5, c, [('主', c.號, '語序', '東西多長'), ('量', m.號, 字, '量多少'), ('樣', 字, 樣.字 if 樣 is not None else 表['細長的東西說的是'] if 細長 else '沒寫', '量多少')], '東西多長').量組 = m
            m.掛 = True

def 幾歲那時(本):
    for t in 本.塊:
        g = next((x for x in 本.組 if x.迄 == t.k - 1), None)
        if not t.是('連詞') or g is None or g.數 is None or (not g.號.startswith('時間')) or (not _含(表['幾歲的字'], g.頭.字)) or any((getattr(d, '量組', None) is g for d in 本.動)):
            continue
        號 = 本.新號('動')
        d = 動作(None, g.數.位, '是', 號)
        d.k, d.量組 = (g.起 - 0.5, g)
        本.寫('動', 號, '', '', '發生', '沒說', d.位, '幾歲那時')
        本.動.append(d)

def 不是一群裡的(本, 號) -> None:
    本.行[:] = [x for x in 本.行 if 語.種類(x) != '群' or 語.取欄([x], '群')[0]['誰'] != 號]

def _少了一半(本, d, g, 字) -> None:
    for i, x in enumerate(本.行):
        種 = 語.種類(x)
        if 種 not in ('動', '角', '數', '修'):
            continue
        格 = 語.取欄([x], 種)[0]
        if 種 == '動' and 格['號'] == d.號:
            本.行[i] = 語.行('動', *{**格, '原字': 字.字, '原形': 字.字, '位': str(字.位)}.values())
        elif 種 == '角' and 格['號'] == d.號 and (格['角色'] == '受') and (格['誰'] == g.號):
            本.行[i] = 語.行('角', *{**格, '角色': '量'}.values())
        elif 種 == '數' and 格['跟'] == g.號:
            本.行[i] = 語.行('數', *{**格, '怎麼跟': '省略'}.values())
        elif 種 == '修' and 格['號'] == g.號 and (格['修'] == 字.字):
            本.行[i] = ''
    本.行[:] = [x for x in 本.行 if x]
    不是一群裡的(本, g.號)
    d.寫類, d.自己變 = ('做', True)

def 變多了(本):
    for d in 本.動:
        g = getattr(d, '量組', None)
        if d.塊 is None and g is not None and ('比' not in d.有) and (g.左 >= 2) and 本.看(g.左 - 1).是('做完') and 本.看(g.左 - 2).是('多少'):
            if g.數 is not None and 中文數.是分(g.數.字) and (g.迄 == g.起) and (本.看(g.迄 + 1) is None or 本.小句(g.迄 + 1) != 本.小句(g.迄)):
                _少了一半(本, d, g, 本.看(g.左 - 2))
                continue
            本.寫('疑', d.號, '變了多少，不是現在多少', '變多了')
            d.寫類 = '不明'
        elif d.塊 is None and g is not None and ('比' not in d.有) and (g.左 >= 2) and 本.看(g.左 - 1).是('多少') and _含(表['還差']['前面'], 本.看(g.左 - 2).字) and (本.小句(g.左 - 2) == 本.小句(g.起)):
            本.寫('疑', d.號, '是不夠還是多出來，還不會', '變多了')

def 坐滿了(本):
    for d in 本.動:
        if d.塊 is None or not _含(表['裝得下的動作'], d.塊.字) or (not any((x['號'] == d.號 and x['修'] == 表['滿'] for x in 語.取欄(本.行, '修')))):
            continue
        角 = [x for x in 語.取欄(本.行, '角') if x['號'] == d.號]
        if any((x['角色'] == '主' and x['誰'].startswith(('東西', '容器', '家具', '車', '地方')) for x in 角)) and (not any((x['角色'] == '受' for x in 角))):
            d.寫類 = '是'

def _還回(本, d, 有, 角) -> str:
    規, 字 = (表['還回'], d.塊.字)
    下 = 本.看(d.塊.k + 1)
    回 = 字[1:] if _含(規['還'], 字[:1]) and _含(規['回'], 字[1:]) else 下.字 if _含(規['還'], 字) and 下 is not None and _含(規['回'], 下.字) else ''
    人 = lambda x: x.startswith(('人', '代', '一群人'))
    if not 回 or getattr(d, '被', False) or (any((人(x) for x in 有['主'])) and (not any((g.號 in 有['主'] and g.頭 is g.量 for g in 本.組)))) or 有['到'] or any((x['號'] == d.號 and x['角色'] == '從' for x in 角)):
        return ''
    借 = [x for x in 本.動 if x.塊 is not None and x.k < d.k and (x.形容 is None) and _含(規['借出'], x.塊.字[:1])]
    if any((x.類 == '拿到' and (not getattr(x, '被', False)) for x in 借)):
        return '分不出'
    借過 = bool(借)
    return '這裡' if _含(規['回到這裡'], 回) or 借過 else '分不出'

def 看錢看人(本):
    角 = [x for x in 語.取欄(本.行, '角') if x['依據'] != '一段時間']
    自己們 = {x['號'] for x in 語.取欄(本.行, '代') if _含(表['同一個人的自己'], x['原字'])}
    量詞的 = {x['號'] for x in 語.取欄(本.行, '代') if any((x['原字'] in v.split() for v in 表['量詞'].values())) and (not _含(表['只數人的量詞'], x['原字']))}
    數的 = {x['跟'] for x in 語.取欄(本.行, '數')}
    for d in 本.動:
        if d.塊 is None:
            continue
        有 = {k: [x['誰'] for x in 角 if x['號'] == d.號 and x['角色'] == k] for k in ('主', '受', '到')}
        if d.類 == '用錢換出去' and 有['受'] and all((x.startswith('錢') for x in 有['受'])) and 有['主'] and (not 有['主'][0].startswith(('人', '代', '一群人', '地方', '空')) or 有['主'][0] in 量詞的):
            d.寫類 = '是'
        elif d.類 == '用錢換出去' and len(有['受']) == 1 and 有['受'][0].startswith('錢') and ('價' not in d.有) and any((t.是('合') and t.k < d.塊.k and (本.小句(t.k) == 本.小句(d.塊.k)) for t in 本.塊)):
            d.寫類 = '拿到'
        elif d.類 == '用錢換出去' and len(有['受']) == 1 and 有['受'][0].startswith('錢') and ('價' not in d.有):
            for x in 語.取欄(本.行, '角'):
                if x['號'] == d.號 and x['角色'] == '受':
                    本.行[本.行.index(語.行('角', *x.values()))] = 語.行('角', *{**x, '角色': '價'}.values())
        if (回 := _還回(本, d, 有, 角)):
            d.還回 = 回
            if 回 == '這裡':
                d.寫類 = '拿到'
        if d.類 == '用錢換進來' and 有['主'] and all((x.startswith('錢') for x in 有['主'])) and 有['受']:
            for x in 語.取欄(本.行, '角'):
                if x['號'] == d.號 and x['角色'] == '主':
                    本.行[本.行.index(語.行('角', *x.values()))] = 語.行('角', *{**x, '角色': '帶'}.values())
            本.寫('角', d.號, '主', '空', '語序', '看錢看人')
        錢的 = bool(有['受']) and all((x.startswith('錢') for x in 有['受']))
        原 = {x['號']: x['原字'] for x in 語.取欄(本.行, '詞')}
        if 錢的 and _含(表['找錢'], d.塊.字) and any((原.get(x, '').endswith(tuple(表['收錢的人'].split())) for x in 有['主'])):
            d.寫類 = '交出去'
        if 錢的 and d.類 == '做出' and 有['到']:
            d.寫類 = '交出去'
        if 錢的 and d.類 == '拿到' and _含(表['拿出來付'], d.塊.字) and any((x['號'] == d.號 and x['修'] in 表['自己拿出來'].split() for x in 語.取欄(本.行, '修'))) and (not any((x['號'] == d.號 and x['角色'] == '從' for x in 角))):
            d.寫類 = '交出去'
        if not hasattr(d, '平分給') and (d.類 == '拿到' or (_含(表['帶給留給'], d.塊.字) and (not any((x['誰'].startswith('代') and x['誰'] in 自己們 for x in 角 if x['號'] == d.號 and x['角色'] == '到')))) or (_含(表['平分'], d.塊.字) and d.類 == '做')) and any((x.startswith(('人', '代', '一群人')) for x in 有['到'])):
            d.寫類 = '交出去'
        if d.類 == '有' and _含(表['在那裡的樣子'], d.塊.字) and any((x['號'] == d.號 and x['角色'] == '從' for x in 角)) and 有['受']:
            d.寫類 = '放' if 有['到'] else '拿到'
        if _含(表['進貨'], d.塊.字) and any((x in 數的 for x in 有['受'])):
            本.寫('疑', d.號, '進貨還是走進去', '看錢看人')

def 放進那裡面(本):
    角 = 語.取欄(本.行, '角')
    for d in 本.動:
        有 = {x['角色'] for x in 角 if x['號'] == d.號}
        if d.塊 is None or d.類 != '放' or d.形容 is not None or (not {'受'} & 有) or {'處', '到'} & 有:
            continue
        進 = next((x for x in 語.取欄(本.行, '修') if x['號'] == d.號 and _含(表['進到那裡面']['字'], x['修'])), None)
        if 進 is None and (not _含(表['進到那裡面']['字'], d.塊.字[-1:])):
            continue
        字, 位 = (進['修'], 進['位']) if 進 is not None else (d.塊.字[-1:], d.塊.位 + len(d.塊.字) - 1)
        if any((g.號 and g.數 is None and (g.塊[0].位 == int(位) + len(字)) and g.號.startswith(('容器', '家具', '地方', '車')) or (g.號.startswith('錢') and (not _含(表['進去的字'], 字[:1])) and any((x['號'] == d.號 and x['角色'] == '受' and (x['誰'] == g.號) for x in 角))) for g in 本.組 if g.號)):
            continue
        號 = 本.新號('代')
        本.寫('代', 號, 字, '地方', 位, '代名詞')
        本.寫('角', d.號, '處', 號, '語序', '放哪裡')

def 東西的價錢(本):
    角 = 語.取欄(本.行, '角')
    類 = {d.號: getattr(d, '寫類', d.類) for d in 本.動}
    for g in list(本.組):
        a = getattr(g, '價', None)
        if a is None or not g.號 or getattr(g, '寫過價', False) or (not any((x['誰'] == g.號 and x['角色'] == '主' and (類.get(x['號']) not in (None, '用錢換進來', '用錢換出去')) for x in 角))):
            continue
        g.寫過價 = True
        名 = getattr(a, '價名組', None)
        主 = g.號
        if 名 is not None:
            主 = 名.號
        elif getattr(a, '價名', None) is not None:
            主 = 本.新號('不明')
            本.寫('詞', 主, '不明', '沒說', a.價名.字, a.價名.字, '', a.價名.位, '認詞')
        if 主 != g.號:
            本.寫('角', 主, '屬', g.號, '語序', '誰的')
        _補形容(本, '是', a.數.位, a.起 - 0.5, g, [('主', 主, '語序', '東西的價錢'), ('受', a.號, '語序', '東西的價錢')], '東西的價錢')
        本.寫('角', a.號, '每', g.號, '語序', '每一份')
        a.附 = a.掛 = True

def 花在什麼事上(本):
    角 = 語.取欄(本.行, '角')
    有數 = {n['跟'] for n in 語.取欄(本.行, '數')}
    做們 = sorted((d for d in 本.動 if d.塊 is not None and d.形容 is None), key=lambda d: d.k)
    for 前, 後 in zip(做們, 做們[1:]):
        受 = lambda d: {r['誰'] for r in 角 if r['號'] == d.號 and r['角色'] == '受'}
        if not _含(表['花在什麼事上'], 後.塊.字) or not 受(後) & 有數 or (not 受(前)) or 受(前) & 有數 or (前.類 not in ('用錢換進來', '做出', '做')) or (本.小句(前.塊.k) != 本.小句(後.塊.k)):
            continue
        if any((x.是('做完', '只數動作', '連詞', '語助') for x in 本.塊[前.塊.k + 1:後.塊.k])):
            continue
        for i, x in enumerate(本.行):
            if 語.種類(x) == '動' and 語.取欄([x], '動')[0]['號'] == 前.號:
                本.行[i] = 語.行('動', *{**語.取欄([x], '動')[0], '情形': '不知道'}.values())

def 漲了多少(本):
    for d in 本.動:
        if d.塊 is None:
            continue
        幾折 = d.塊.是('值多少') and _含(表['打幾折']['打'], d.塊.字)
        if not 幾折 and (not _含(表['漲跌']['字'], d.塊.字)):
            continue
        for x in 語.取欄(本.行, '角'):
            g = next((g for g in 本.組 if g.號 == x['誰'] and g.數 is not None), None)
            if x['號'] != d.號 or x['角色'] != '受' or g is None:
                continue
            分 = 中文數.是分(g.數.字)
            if not 幾折 and (not 分) and (not g.號.startswith(('錢', '度量'))):
                continue
            前 = 本.看(g.左 - 1)
            漲到 = not 幾折 and 前 is not None and _含(表['介詞']['到'], 前.字[-1:])
            本.行[本.行.index(語.行('角', *x.values()))] = 語.行('角', *{**x, '角色': '到' if 漲到 else '量'}.values())
            if 漲到:
                continue
            for n in 語.取欄(本.行, '數'):
                if n['跟'] != g.號:
                    continue
                付 = 中文數.幾折(g.數.字) if 幾折 else None
                if 幾折 and (後 := 本.看(g.迄 + 1)) is not None and 後.是('的'):
                    本.寫('疑', d.號, '打折的是後面那樣，還不會', '漲了多少')
                if 幾折 and (付 is None or g.量 is None or (not _含(表['打幾折']['折'], g.量.字))):
                    本.寫('疑', d.號, '打幾折，認不得', '漲了多少')
                elif 幾折:
                    本.行[本.行.index(語.行('數', *n.values()))] = 語.行('數', *{**n, '值': str(1 - 付), '怎麼跟': '幾成'}.values())
                elif 分:
                    本.行[本.行.index(語.行('數', *n.values()))] = 語.行('數', *{**n, '怎麼跟': '省略'}.values())
                    不是一群裡的(本, g.號)

def 放在那裡的(本):
    角 = 語.取欄(本.行, '角')
    for d in 本.動:
        if d.塊 is None or d.類 != '放' or d.形容 is not None or (d.情 not in ('沒說', '')) or (not _含(表['在那裡的樣子'], d.塊.字)) or getattr(d, '被', False) or (本.看(d.塊.k + 1) is None) or (not _含(表['介詞']['在'], 本.看(d.塊.k + 1).字)):
            continue
        有 = {k: [x for x in 角 if x['號'] == d.號 and x['角色'] == k] for k in ('主', '受', '處')}
        if 有['處'] and 有['主'] and _含(表['自己會停的'], d.塊.字) and (not [x for x in 有['受'] if x['誰'] not in {y['誰'] for y in 有['主']}]):
            d.寫類 = '是'
            continue
        if 有['處'] and 有['受'] and all((x['誰'] == '空' for x in 有['主'])) and all((x['依據'] in ('語序', '接著做的', '有誰做') for x in 有['受'])):
            上 = [x for x in 本.動 if x.塊 is not None and x.k < d.k and (本.小句(x.塊.k) == 本.小句(d.塊.k)) and (not any((t.是('連詞') for t in 本.塊[x.塊.k:d.塊.k])))]
            if all((x.類 == '有' for x in 上)):
                d.寫類 = '是'
                if not 上:
                    本.行 = [r for r in 本.行 if r not in [語.行('角', *x.values()) for x in 有['主']]]
                    for x in 有['受']:
                        本.行[本.行.index(語.行('角', *x.values()))] = 語.行('角', *{**x, '角色': '主'}.values())

def 有幾個壞掉(本):
    角 = 語.取欄(本.行, '角')
    for 有, d in zip(本.動, 本.動[1:]):
        if 有.塊 is None or d.塊 is None or 有.塊.字 not in 表['就是有'].split() or (getattr(d, '寫類', d.類) != '用掉') or (有.形容 is not None) or (d.形容 is not None) or (本.小句(有.塊.k) != 本.小句(d.塊.k)) or _含(表['要有人做的用掉'], d.塊.字) or (d.情 in ('沒做', '不能')):
            continue
        前, 後 = ([x for x in 角 if x['號'] == y.號] for y in (有, d))
        物 = [x['誰'] for x in 前 if x['角色'] == '受']
        if len(物) != 1 or 物[0].startswith(('人', '一群人')) or [(x['角色'], x['誰']) for x in 後] != [('主', 物[0])] or (not any((n['跟'] == 物[0] for n in 語.取欄(本.行, '數')))):
            continue
        掉 = {語.行('角', *x.values()) for x in [*前, *後]} | {r for r in 本.行 if r.startswith((f'動｜{有.號}｜', f'類｜{有.號}｜'))}
        本.行 = [r for r in 本.行 if r not in 掉]
        本.寫('角', d.號, '主', next((x['誰'] for x in 前 if x['角色'] == '主'), '空'), '語序', '有幾個壞掉')
        本.寫('角', d.號, '受', 物[0], '語序', '有幾個壞掉')
        本.動.remove(有)
        本.用(有.塊)

def 該付多少(本):
    問錢 = {n['跟'] for n in 語.取欄(本.行, '數') if n['值'] == 'x' and n['跟'].startswith('錢')}
    for d in 本.動:
        if d.塊 is None or d.形容 is not None or d.情 != '不知道' or (getattr(d, '寫類', d.類) not in ('交出去', '用掉')) or (not any((t.是('情形') and _含(表['問錢就是該付的'], t.字) for t in 本.塊[:d.塊.k]))):
            continue
        if any((x['號'] == d.號 and x['角色'] == '受' and (x['誰'] in 問錢) for x in 語.取欄(本.行, '角'))):
            舊 = next((x for x in 語.取欄(本.行, '動') if x['號'] == d.號))
            本.行[本.行.index(語.行('動', *舊.values()))] = 語.行('動', *{**舊, '情形': '沒說'}.values())

def 停在那裡的(本):
    for d in 本.動:
        if d.塊 is None or d.形容 is None or d.類 != '放' or (not _含(表['在那裡的樣子'], d.塊.字)):
            continue
        for x in 語.取欄(本.行, '角'):
            g = next((g for g in 本.組 if g.號 == x['誰']), None)
            if x['號'] == d.號 and x['角色'] == '主' and (g is not None) and (g.方位 is not None):
                本.行[本.行.index(語.行('角', *x.values()))] = 語.行('角', *{**x, '依據': '在那裡', '寫的': '那裡有'}.values())
                d.寫類 = '是'

def 來加入(本):
    for d in 本.動:
        if d.塊 is None or d.塊.字 != '加入' or d.形容 is not None:
            continue
        前 = next((x for x in 本.動 if x is not d and x.塊 is not None and (x.k < d.k) and (x.類 == '移動') and (本.小句(x.塊.k) == 本.小句(d.塊.k))), None)
        受 = [x for x in 語.取欄(本.行, '角') if x['號'] == d.號 and x['角色'] == '受']
        if 前 is None or len(受) != 1 or (not 受[0]['誰'].startswith(('代', '一群人'))) or any((g.號 == 受[0]['誰'] and (g.量 is not None or g.數 is not None) for g in 本.組)):
            continue
        d.寫類 = '做'
        d.說來做什麼 = True
        for x in 語.取欄(本.行, '角'):
            if x['號'] == d.號 and x['角色'] == '處':
                本.行.remove(語.行('角', *x.values()))
        for x in 語.取欄(本.行, '動'):
            if x['號'] == d.號:
                本.行[本.行.index(語.行('動', *x.values()))] = 語.行('動', *{**x, '情形': '不知道'}.values())

def 剪下來拿著(本):
    for d in 本.動:
        if d.塊 is None or d.形容 is not None or (not _含(表['做出來還是弄掉'], d.塊.字)):
            continue
        受 = [x['誰'] for x in 語.取欄(本.行, '角') if x['號'] == d.號 and x['角色'] == '受']
        後 = next((x for x in sorted(本.動, key=lambda x: x.k) if x.塊 is not None and x.k > d.k and (x.形容 is None)), None)
        if 受 and all((h.startswith('植物') for h in 受)) and (後 is not None) and (後.類 == '放') and ('處' in 後.有):
            d.寫類 = '拿到'

def 動作歸類(本):
    for d in 本.動:
        if d.塊 is not None:
            其他 = _類們(d.塊.字)[1:] if not getattr(d, '說來做什麼', False) else []
            for x in 其他:
                本.寫('疑', d.號, f'也可能是 {x}', '動作歸類')
        本.寫('類', d.號, getattr(d, '寫類', d.類), '對照表' if d.塊 is not None else '省動詞', '動作歸類')
