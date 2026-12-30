# -*- coding: utf-8 -*-
from __future__ import annotations
import 具名實體
import 螺旋語 as 語
from 常識 import 中文數
from 基本.中文 import 斷, 詞庫
from 基本.中文.本子 import _類們, 組, _當介詞, 表, _含, 並著

def _量種(字):
    return next((k for k, v in 表['量詞'].items() if _含(v, 字)), '')

def _收組(本):
    k, 全 = (0, 本.塊)
    while k < len(全):
        起, g, 收 = (k, {}, [])

        def 是(*類):
            return k < len(全) and 全[k].是(*類) and (k == 起 or (本.小句(k) == 本.小句(起) and '、' not in 本.句[全[k - 1].位:全[k].位]))
        for 名, 類 in (('中', '其中'), ('餘', '其餘'), ('指', '指'), ('每', '每'), ('第', '第幾'), ('數', '數'), ('數', '問')):
            if 名 not in g and 是(類):
                g[名] = 全[k]
                k += 1
                if 名 == '餘' and 是('每'):
                    break
                if 名 in ('中', '餘') and 是('的') and (k + 1 < len(全)) and 全[k + 1].是('數', '問', '名', '顏色樣子'):
                    收.append(全[k])
                    k += 1
        if '數' in g and 是('顏色樣子') and (k + 1 < len(全)) and 全[k + 1].是('量詞'):
            g['修'] = [全[k]]
            k += 1
        if ('數' in g or '每' in g or '指' in g or ('第' in g)) and 是('量詞', '倍'):
            g['量'] = 全[k]
            k += 1
        if '量' in g and 是('一樣') and any((t.是('的') for t in 全[k + 1:k + 3])):
            g['修'] = [全[k]]
            k += 1
            if 是('的'):
                收.append(全[k])
                k += 1
        if '數' in g and (中文數.是分(g['數'].字) or _沒說死(g['數'])) and 是('的'):
            收.append(全[k])
            k += 1
        量 = g.get('量')
        if not (量 and (量.是('倍') or (_量種(量.字) in ('錢', '時間') or _是次(量)))):
            while 是('顏色樣子') and (not (k and 全[k].是('性質') and (本.小句(k - 1) == 本.小句(k)) and (_量種(全[k - 1].字) == '度量'))) and (k + 1 < len(全)) and (全[k + 1].是('名', '顏色樣子') or (全[k + 1].是('的') and k + 2 < len(全) and 全[k + 2].是('名'))):
                g.setdefault('修', []).append(全[k])
                k += 1
                if 是('的'):
                    收.append(全[k])
                    k += 1
            if 量 and '數' in g and 是('顏色樣子') and (_量種(量.字) == '數東西') and (k + 1 < len(全)) and (全[k + 1].是('並列') or 本.句[全[k].位 + len(全[k].字):全[k + 1].位].strip() == '、') and any((x.字 == 量.字 for x in 全[k + 1:])):
                g.setdefault('修', []).append(全[k])
                k += 1
            if 量 and '數' in g and (是('顏色樣子') or (k < len(全) and 本.小句(k) == 本.小句(起) and (全[k].類 <= {'名', '不懂'}) and (not 詞庫.查(全[k].字)['型別']))) and (k + 1 < len(全)) and 全[k + 1].是('的') and (not (k + 2 < len(全) and 本.小句(k + 2) == 本.小句(k) and 全[k + 2].是('名', '顏色樣子', '數', '的') and (not 全[k + 2].是('動')))):
                g.setdefault('修', []).append(全[k])
                收.append(全[k + 1])
                k += 2
            if 是('名', '人名', '代', '時間詞') and (not ('每' in g and '量' in g and ('數' not in g) and _含(表['價錢這個詞'], 全[k].字))) and (not (g and 全[k].是('人名', '代', '時間詞'))) and (not (量 and _量種(量.字) == '數東西' and (not _含(表['數人的量詞'], 量.字)) and (詞庫.查(全[k].字)['型別'][:1] == ['人']))):
                g['頭'] = 全[k]
                k += 1
        if not g:
            k += 1
            continue
        x = 組(全[起:k])
        for 名, v in g.items():
            setattr(x, 名, v)
        本.用(*收)
        if x.頭 is None:
            x.頭 = x.量 or x.餘
        elif x.量 is not None and _量種(x.量.字) in ('裝', '組', '度量'):
            x.裝, x.頭 = (x.頭, x.量)
        elif x.量 is not None and (x.數 is not None or x.每 is not None) and any((_含(表['一部分的量詞'].get(型, ''), x.量.字) for 型 in [*詞庫.查(x.頭.字)['型別'][:1], '什麼都是'])):
            x.裝, x.頭, x.部分 = (x.頭, x.量, True)
        if x.頭 is not None or x.數 is not None:
            本.組.append(x)
        else:
            k = 起 + 1

def _隔著價錢(本):
    全 = 本.塊
    for a, b in zip(本.組, 本.組[1:]):
        if a.數 is not None and a.量 is not None and (a.頭 is not None) and (a.頭 is not a.量) and (a.塊[-1] is a.頭) and _含(表['價錢這個詞'], a.頭.字) and (b.起 == a.迄 + 1) and (b.數 is not None) and (b.量 is not None) and (_量種(b.量.字) == '錢') and (b.迄 + 1 < len(全)) and 全[b.迄 + 1].是('的') and any((x.起 == b.迄 + 2 for x in 本.組)):
            本.用(a.頭)
            b.價名 = a.頭
            a.塊, a.頭, a.迄, b.起 = (a.塊[:-1], a.量, a.迄 - 1, a.迄)
        elif a.裝 is not None and _含(表['價錢這個詞'], a.裝.字) and (b.起 == a.迄 + 1) and (b.數 is not None) and (b.量 is not None) and (_量種(b.量.字) == '錢') and (b.迄 + 1 < len(全)) and 全[b.迄 + 1].是('的'):
            本.用(a.裝)
            b.價名, a.裝 = (a.裝, None)
            a.塊, a.迄, b.起 = (a.塊[:-1], a.迄 - 1, a.迄)
    for a, b, c in list(zip(本.組, 本.組[1:], 本.組[2:])):
        if a.數 is None and a.每 is None and (a.量 is None) and (a.頭 is not None) and a.頭.是('名') and (not _含(表['價錢這個詞'], a.頭.字)) and (b.每 is not None) and (b.數 is None) and (b.頭 is b.量 is not None) and (_量種(b.量.字) in ('數東西', '組')) and (b.起 == a.迄 + 1) and (c.起 <= b.迄 + 2) and (c.數 is not None) and (c.量 is not None) and (_量種(c.量.字) == '錢'):
            a.每, a.量, b.併 = (b.每, b.量, True)
        elif a.數 is None and a.每 is None and (a.量 is None) and (a.頭 is not None) and a.頭.是('名') and (not a.頭.字.endswith(tuple(表['機器的字尾'].split()))) and (b.每 is not None or b.數 is not None) and (b.頭 is b.量 is not None) and (b.裝 is None) and (_量種(b.量.字) == '裝' or (b.每 is not None and _含(表['量多少東西的度量'], b.量.字))) and (b.起 == a.迄 + 1) and (c.起 <= b.迄 + 2) and (c.數 is not None) and (c.量 is not None) and (_量種(c.量.字) == '錢') and (set(詞庫.查(a.頭.字)['型別']) & {'食物', '飲料', '東西', '讀物', '穿戴', '植物'}):
            b.裝, b.左, a.併 = (a.頭, a.起, True)
    for a, p, b, c in list(zip(本.組, 本.組[1:], 本.組[2:], 本.組[3:])):
        p, b = (b, p) if p.每 is not None else (p, b)
        if a.數 is None and a.每 is None and (a.量 is None) and (a.頭 is not None) and a.頭.是('名') and (p.頭 is not None) and _含(表['價錢這個詞'], p.頭.字) and (p.數 is None) and (b.每 is not None) and (b.數 is None) and (b.頭 is b.量 is not None) and (_量種(b.量.字) in ('數東西', '組')) and (a.迄 + 1 == min(p.起, b.起)) and (max(p.迄, b.迄) + 1 == c.起) and (p.迄 - p.起 + b.迄 - b.起 + 2 == c.起 - a.迄 - 1) and (c.量 is not None) and (_量種(c.量.字) == '錢') and (本.小句(a.起) == 本.小句(c.起)):
            a.每, a.量, b.併, a.迄 = (b.每, b.量, True, max(a.迄, b.迄 if b.起 < p.起 else a.迄))
    for a, b in zip(本.組, 本.組[1:]):
        if not hasattr(a, '併') and a.數 is None and (a.每 is None) and (a.指 is None) and (a.量 is None) and (a.頭 is not None) and a.頭.是('名') and (b.數 is not None) and (b.每 is None) and (b.頭 is b.量 is not None) and (b.裝 is None) and (_量種(b.量.字) in ('裝', '組')) and (b.起 == a.迄 + 1) and (本.小句(a.起) == 本.小句(b.起)) and (not _含(表['價錢這個詞'], a.頭.字)) and (not a.頭.字.endswith(tuple(表['機器的字尾'].split()))) and ((詞庫.查(a.頭.字)['型別'] or [''])[0] in ('食物', '飲料', '東西', '讀物', '穿戴', '植物', '動物')):
            b.裝, b.左, a.併 = (a.頭, a.起, True)
    for a, b, c, d in list(zip(本.組, 本.組[1:], 本.組[2:], 本.組[3:])):
        if a.數 is not None and a.頭 is a.量 is not None and (b.每 is not None) and (b.數 is None) and (b.頭 is b.量 is not None) and (b.量.字 == a.量.字) and (b.起 == a.迄 + 1) and (c.起 == b.迄 + 1) and (c.數 is not None) and (c.量 is not None) and (_量種(c.量.字) == '錢') and (d.起 == c.迄 + 2) and 全[c.迄 + 1].是('的') and (d.頭 is not None) and (d.數 is None):
            本.用(*b.塊)
            if _量種(a.量.字) == '裝':
                a.裝, a.各價, b.併, d.併 = (d.頭, c, True, True)
                本.用(全[c.迄 + 1])
                continue
            d.數, d.量, a.併, b.併, d.左 = (a.數, a.量, True, True, a.起)
    本.組 = [g for g in 本.組 if not hasattr(g, '併')]
    for a, b, c in list(zip(本.組, 本.組[1:], 本.組[2:])):
        if 本.小句(a.起) != 本.小句(c.起):
            continue
        if a.數 is not None and (a.頭 is a.量 is not None and _量種(a.量.字) in ('數東西', '組') or (a.頭 is a.量 is None and _沒說死(a.數))) and (b.起 == a.迄 + 1 or (b.起 == a.迄 + 2 and 全[a.迄 + 1].是('各'))) and (b.數 is not None) and (b.頭 is b.量 is not None) and (_量種(b.量.字) in ('錢', '時間')) and (c.起 == b.迄 + 2 and 全[b.迄 + 1].是('的') or (c.起 == b.迄 + 1 and b.量.是('量詞') and (_量種(b.量.字) == '錢'))) and (c.頭 is not None) and c.頭.是('名') and (c.數 is None):
            c.數, c.量, a.併, c.左 = (a.數, a.量, True, a.起)
            if 全[a.迄 + 1].是('各'):
                本.用(全[a.迄 + 1])
        elif a.數 is not None and a.頭 is a.量 is not None and (_量種(a.量.字) == '裝') and (b.起 == a.迄 + 2 and 全[a.迄 + 1].是('各') or b.起 == a.迄 + 1) and (b.數 is not None) and (b.量 is not None) and (_量種(b.量.字) == '錢') and (c.起 == b.迄 + 2) and 全[b.迄 + 1].是('的') and (c.頭 is not None) and (c.數 is None):
            a.裝, a.各價, c.併 = (c.頭, b, True)
            本.用(全[b.迄 + 1], *([全[a.迄 + 1]] if 全[a.迄 + 1].是('各') else []))

def _幾個二年級學生(本):
    型 = lambda t: (詞庫.查(t.字)['型別'] or [''])[0]
    for a, b in zip(本.組, 本.組[1:]):
        if (a.數 is not None or a.每 is not None) and a.量 is not None and _含(表['數人的量詞'], a.量.字) and (a.頭 is not None) and (a.頭 is not a.量) and (型(a.頭) == '一群人') and (b.起 == a.迄 + 1) and (b.數 is None) and (b.每 is None) and (b.頭 is not None) and b.頭.是('名') and (型(b.頭) == '人') and (本.小句(a.起) == 本.小句(b.起)):
            b.數, b.每, b.量, b.左 = (a.數, a.每, a.量, a.起)
            a.數 = a.每 = a.量 = None
            a.塊, a.起 = ([a.頭], a.頭.k)

def _一張遊樂園的季票(本):
    for a, b in zip(本.組, 本.組[1:]):
        的 = 本.看(a.迄 + 1)
        if a.數 is None and a.每 is None or a.量 is None or a.裝 is not None or (a.頭 is None) or (a.頭 is a.量) or (not a.頭.是('名')) or (a.塊[-1] is not a.頭) or (的 is None) or (not 的.是('的')) or (b.起 != a.迄 + 2) or (b.數 is not None) or (b.每 is not None) or (b.頭 is None) or (not b.頭.是('名')) or (本.小句(a.起) != 本.小句(b.起)):
            continue
        甲, 乙 = (詞庫.數得了(a.量.字, a.頭.字), 詞庫.數得了(a.量.字, b.頭.字))
        if 乙 != '是' or 甲 == '是':
            continue
        if 甲 == '不知道':
            a.數誰 = 詞庫.查(b.頭.字)['型別'][:1] == ['人']
            continue
        b.數, b.每, b.量, b.左 = (a.數, a.每, a.量, a.起)
        a.數 = a.每 = a.量 = None
        a.塊, a.起 = ([a.頭], a.頭.k)

def _一張多少(本):
    for a, b in zip(本.組, 本.組[1:]):
        前, 後 = (本.看(a.起 - 1), 本.看(b.迄 + 1))
        if a.數 is None or a.每 is not None or a.量 is None or (a.頭 is not a.量) or (a.裝 is not None) or (b.起 != a.迄 + 1) or (b.數 is None) or (b.頭 is not b.量) or (b.量 is None) or (_量種(b.量.字) != '錢') or (前 is None) or (本.小句(前.k) != 本.小句(a.起)):
            continue
        值 = str(中文數.值(b.數.字))
        if 值 in 表['鈔票和硬幣'].get(a.量.字, '').split() and (前.是('並列') or (前.是('動', '方向', '做完') and (not any((斷._含類(t.字, 類) for t in 本.塊[max(0, 前.k - 2):a.起] if 本.小句(t.k) == 本.小句(a.起) for 類 in ('用錢換進來', '用錢換出去', '是')))))) and (not (後 is not None and 本.小句(後.k) == 本.小句(b.迄) and 後.是('的'))):
            a.面額 = b

def _裡面幾個(本):
    全 = 本.塊
    在 = lambda k: next((x for x in 本.組 if x.起 == k and (not hasattr(x, '併'))), None)
    for a in 本.組:
        if hasattr(a, '併') or a.數 is None or a.頭 is not a.量 or (a.量 is None) or (a.裝 is not None) or (_量種(a.量.字) not in ('裝', '組')):
            continue
        k, 各 = (a.迄 + 1, [])
        if (每 := 在(k)) is not None and 每.每 is not None and (每.數 is None) and (每.頭 is 每.量 is not None) and (每.量.字 == a.量.字):
            各, k = (list(每.塊), 每.迄 + 1)
        else:
            每 = None
        if k < len(全) and 全[k].是('各'):
            各.append(全[k])
            k += 1
        elif not 各 and k < len(全) and 全[k].是('合'):
            k += 1
        b = 在(k)
        if not 各 and b is not None and (b.數 is not None) and (not b.數.是('問')) and (b.頭 is b.量 is not None) and _含(表['量多少東西的度量'], b.量.字) and (_量種(a.量.字) == '裝') and (b.迄 + 1 < len(全)) and 全[b.迄 + 1].是('的'):
            各 = [全[b.迄 + 1]]
        if b is None or b.數 is None or b.每 is not None or (b.量 is None) or (本.小句(b.起) != 本.小句(a.起)) or (_量種(b.量.字) != '數東西' and (not _含(表['量多少東西的度量'], b.量.字))) or (not 各 and 中文數.值(a.數.字) != '1'):
            continue
        c = 在(b.迄 + 2) if b.頭 is b.量 and b.迄 + 1 < len(全) and 全[b.迄 + 1].是('的') else None
        if c is not None and _量種(b.量.字) == '數東西' and (c.數 is None) and (c.每 is None) and (c.指 is None) and (c.頭 is not None) and c.頭.是('名'):
            c.數, c.量, c.左, b.併 = (b.數, b.量, b.起, True)
            本.用(全[b.迄 + 1])
        elif c is not None and _量種(b.量.字) == '度量':
            c = b
        elif 各 and (not (b.迄 + 1 < len(全) and 全[b.迄 + 1].是('的'))):
            c = b
        else:
            continue
        a.內組, c.各的 = (c, 各 if 中文數.值(a.數.字) != '1' else [])
        本.用(*各)
        if 每 is not None:
            每.併 = True

def _東西多長(本):
    全 = 本.塊
    for m in 本.組:
        if hasattr(m, '併') or m.數 is None or m.數.是('問') or (m.每 is not None) or (m.量 is None) or (m.頭 is not m.量) or (_量種(m.量.字) != '度量' and (not _含(表['一部分的量詞']['什麼都是'], m.量.字))):
            continue
        前, 後 = (本.看(m.起 - 1), 本.看(m.迄 + 1))
        樣 = next((t for t in (前, 後) if t is not None and 本.小句(t.k) == 本.小句(m.起) and t.是('性質')), None)
        的 = 後 if 後 is not None and 後 is not 樣 else 本.看(m.迄 + 2)
        c = next((x for x in 本.組 if 的 is not None and 的.是('的') and (x.起 == 的.k + 1) and (x.數 is None) and (x.每 is None) and (x.頭 is not None) and x.頭.是('名')), None)
        if c is None:
            continue
        k, 用 = (m.起 - 1 - (樣 is not None and 樣.k < m.起), [的])
        while 本.看(k) is not None and 本.看(k).是('各'):
            用.append(本.看(k))
            k -= 1
        每 = next((x for x in 本.組 if x.迄 == k and x.每 is not None and (x.數 is None) and (x.頭 is x.量 is not None)), None)
        k = 每.起 - 1 if 每 is not None else k
        幾 = next((x for x in 本.組 if x.迄 == k and x.數 is not None and (x.頭 is x.量 is not None) and (_量種(x.量.字) in ('數東西', '組')) and (本.小句(x.起) == 本.小句(m.起))), None)
        動前 = 本.看(k) is not None and 本.看(k).是('動', '方向', '做完') and (本.小句(k) == 本.小句(m.起))
        if 樣 is None and 幾 is None and 動前 and _含(表['裝得下的動作'], 本.看(k).字):
            continue
        裝的 = set(詞庫.查(c.頭.字)['型別']) & {'容器', '家具'}
        if 樣 is None and 幾 is None and (not 裝的) and (動前 or _含(表['量多少東西的度量'], m.量.字)):
            continue
        if 幾 is not None:
            c.數, c.量, c.左, 幾.併 = (幾.數, 幾.量, 幾.起, True)
        if 每 is not None:
            每.併 = True
            用 += 每.塊
        c.多長, m.附, m.多長的 = ((m, 樣), True, True)
        c.左 = min(getattr(c, '左', c.起), m.起 - (樣 is not None and 樣.k < m.起))
        本.用(樣, *用)

def _隔著動作(本):
    全 = 本.塊
    for a in 本.組:
        if hasattr(a, '併') or (a.數 is None and a.每 is None) or a.頭 is not a.量 or (a.量 is None and (a.數 is None or not _沒說死(a.數))) or (a.量 is not None and _量種(a.量.字) not in ('數東西', '組')):
            continue
        句 = [t for t in 全[a.迄 + 1:] if 本.小句(t.k) == 本.小句(a.起)]
        for n, t in enumerate(句):
            if t.是('數', '問', '每', '指', '連詞', '並列') or (t.是('介') and _含(表['介詞']['被'] + ' ' + 表['介詞']['受'], t.字)) or (not t.是('動', '名', '人名', '代', '介', '方向', '做完', '方位', '只數動作', '情形', '時間詞', '的')):
                break
            c = next((x for x in 本.組 if x.起 == t.k + 1), None) if t.是('的') else None
            if c is None or not any((x.是('動') for x in 句[:n])) or c.數 is not None or (c.每 is not None) or (c.頭 is None) or (not c.頭.是('名')):
                continue
            把 = 本.看(a.起 - 1)
            if 把 is not None and 把.是('介') and _含(表['介詞']['受'], 把.字) and 句[0].是('動') and (not any((x.是('動') for x in 句[n + 1:]))):
                break
            人 = lambda x: x.是('人名', '代') or bool({'人', '一群人'} & set(詞庫.查(x.字)['型別']))
            是人, 緊 = (人(c.頭), 句[n - 1])
            if n > 1 and any((x.是('動') for x in 句[:n - 1])) and (人(緊) and (not _含(表['介詞']['給'], 句[n - 2].字)) or ('地方' in 詞庫.查(緊.字)['型別'] and {'容器', '家具'} & set(詞庫.查(c.頭.字)['型別']))):
                continue
            if a.量 is not None and (_含(表['只數人的量詞'], a.量.字) and (not 是人) or (是人 and (not _含(表['數人的量詞'], a.量.字)))):
                continue
            if a.每 is not None and (any((x.量 is not None and x.數 is not None and (x.量.字 == a.量.字) and (x.迄 < a.起) for x in 本.組)) or (not 是人 and (not (人(句[0]) or 緊.是('方向', '做完', '剩', '顏色樣子'))))):
                continue
            c.數, c.每, c.量, a.併, c.左 = (a.數, a.每, a.量, True, a.起)
            後 = 本.看(c.迄 + 1)
            c.數不定 = 是人 and 後 is not None and 後.是('的') and (本.小句(後.k) == 本.小句(c.起))
            break

def 頓號隔著(本, a, b) -> bool:
    return '、' in 本.句[a.塊[-1].位:b.塊[0].位]

def _幾張哥哥的貼紙(本):
    for a, b in zip(本.組, 本.組[1:]):
        誰 = a.頭 if a.頭 is not a.量 else None
        if a.數 is None or a.每 is not None or 誰 is None or (not (誰.是('人名', '代') or 詞庫.查(誰.字)['型別'][:1] == ['人'])) or (誰.字[-1] in 表['不只一個人的字尾'].split()) or (not (a.量 is None and _沒說死(a.數) and _含(表['親屬'], 誰.字) or (a.量 is not None and (not _含(表['數人的量詞'], a.量.字))))):
            continue
        if b.起 != a.迄 + 2 or not 本.塊[a.迄 + 1].是('的') or b.數 is not None or (b.每 is not None) or (b.頭 is None) or (not b.頭.是('名')):
            continue
        b.數, b.量, b.左, a.數, a.量 = (a.數, a.量, a.起, None, None)
    for a, b, c in zip(本.組, 本.組[1:], 本.組[2:]):
        if a.數 is None or a.每 is not None or a.頭 is not a.量 or (a.量 is None) or (a.裝 is not None) or (_量種(a.量.字) not in ('數東西', '組', '裝')) or (b.起 != a.迄 + 1) or (c.起 != b.迄 + 2) or (not 本.塊[b.迄 + 1].是('的')) or (本.小句(a.起) != 本.小句(c.起)):
            continue
        if b.塊 != [b.頭] or not (b.頭.是('人名', '代') or 詞庫.查(b.頭.字)['型別'][:1] == ['人']) or b.頭.是('方位') or (c.塊 != [c.頭]) or (not c.頭.是('名')) or (詞庫.查(c.頭.字)['型別'][:1] in (['人'], ['地方'])) or (_含(表['數人的量詞'], a.量.字) and a.量.字 != '個'):
            continue
        if _量種(a.量.字) == '裝':
            continue
        c.數, c.量, c.左, a.併 = (a.數, a.量, a.起, True)

def _好朋友啟銘(本):
    for a, b in zip(本.組, 本.組[1:]):
        if a.塊 == [a.頭] and (_含(表['稱呼後面接名字'], a.頭.字) or (a.頭.是('名') and (not a.頭.是('人名')) and (詞庫.查(a.頭.字)['型別'][:1] in (['人'], ['動物'])) and (a.頭.字[-1] not in 表['不只一個人的字尾'].split()))) and (b.塊 == [b.頭]) and b.頭.是('人名') and (b.起 == a.迄 + 1) and (本.小句(a.起) == 本.小句(b.起)) and (not 頓號隔著(本, a, b)):
            b.稱呼, a.併 = (a.頭, True)
            b.塊, b.起, b.左 = (a.塊 + b.塊, a.起, min(getattr(b, '左', a.起), a.起))

def _前後的字(本):
    for g in 本.組:
        if g.頭 is not None and g.頭.是('代') and (表['代名詞'].get(g.頭.字) == '地方'):
            g.方位 = g.頭
        if hasattr(g, '多長的'):
            continue
        前, 後 = (本.看(g.左 - 1), 本.看(g.迄 + 1))
        if 後 is not None and 後.是('方位') and (not (後.是('連詞') and g.頭 is not None and (not g.頭.是('人名', '代')) and g.起 and any((x.是('動') for x in 本.塊[:g.起] if 本.小句(x.k) == 本.小句(g.起))))) and (g.頭 is not None) and (not g.頭.是('時間詞')) and (後.位 == g.塊[-1].位 + len(g.塊[-1].字)):
            g.方位 = 後
        if 前 is not None and 前.是('做完') and (本.看(g.起 - 2) is not None) and 本.看(g.起 - 2).是('介') and (本.看(g.起 - 3) is not None) and 本.看(g.起 - 3).是('動'):
            前 = 本.看(g.起 - 2)
        if 前 is not None and 前.是('介', '離') and (本.小句(前.k) == 本.小句(g.起)) and (not (前.是('量詞') and any((前 is x.量 for x in 本.組)) or (前.是('量詞') and 本.看(前.k - 1) is not None and 本.看(前.k - 1).是('數', '問', '每')))):
            g.介 = 前
        if g.方位 is None and g.介 is None and (g.頭 is not None) and (not g.頭.是('時間詞')):
            k = g.迄 + 1
            while 本.看(k) is not None and 本.看(k).是('時間詞', '連著') and (本.小句(k) == 本.小句(g.起)):
                k += 1
            if k > g.迄 + 1 and 本.看(k) is not None and (本.看(k).字 in 表['身上這種方位'].split()) and (本.小句(k) == 本.小句(g.起)):
                g.方位 = 本.看(k)

def _是次(t) -> bool:
    return _量種(t.字) == '次' and (not isinstance(t, 斷.數下的))

def 分組(本):
    for f in (_收組, _東西多長, _隔著價錢, _裡面幾個, _隔著動作, _幾張哥哥的貼紙, _好朋友啟銘, _幾個二年級學生, _一張遊樂園的季票, _一張多少):
        f(本)
        本.組 = [g for g in 本.組 if not hasattr(g, '併')]
    for g in 本.組:
        g.左 = getattr(g, '左', g.起)
    _前後的字(本)

def 介詞管到哪(本):
    for a, b in zip(本.組, 本.組[1:]):
        和 = 本.看(b.起 - 1)
        主 = next((p for p in 本.組 if p.迄 == a.起 - 2 and p.介 is not None and _含(表['介詞']['受'], p.介.字)), None)
        if 主 is not None and a.介 is None and 本.看(a.起 - 1).是('的') and (和 is not None) and 和.是('並列') and (b.起 == a.迄 + 2) and (本.小句(主.起) == 本.小句(b.起)):
            本.用(和)
            b.介, b.同介 = (主.介, True)
            continue
        if 和 is not None and 和.是('並列') and (b.起 == a.迄 + 2) and (a.介 is not None) and (not a.介.是('並列')) and (not a.介.是('動') or _當介詞(本, a.介)) and (本.小句(a.起) == 本.小句(b.起)):
            本.用(和)
            b.介, b.同介 = (a.介, True)
    for g in 本.組:
        if g.介 is None or not _含(表['介詞']['受'], g.介.字) or (g.號 and g.號.startswith('動')):
            continue
        動 = 本.看(g.迄 + 1)
        的 = next((t for t in 本.塊[g.迄 + 1:] if t.是('的') and 本.小句(t.k) == 本.小句(g.起)), None)
        後 = next((x for x in 本.組 if 的 is not None and x.起 == 的.k + 1), None)
        if 動 is None or not 動.是('動') or (動.是('介', '方向') and (not 動.是('動'))) or (後 is None) or (後.介 is not None) or (not any((t.是('動') for t in 本.塊[後.迄 + 1:] if 本.小句(t.k) == 本.小句(g.起)))):
            continue
        g.介, 後.介 = (None, g.介)
    for t in 本.塊:
        後 = 本.看(t.k + 1)
        if _含(表['介詞']['在'], t.字) and 後 is not None and 後.是('動') and any((x.是('連詞') and x.k > t.k and (本.小句(x.k) == 本.小句(t.k)) for x in 本.塊)):
            本.用(t)
    for g in 本.組:
        if g.介 is not None and _含(表['介詞']['在'], g.介.字):
            尾 = next((t for t in 本.塊[g.迄 + 1:] if t.是('連詞') and 本.小句(t.k) == 本.小句(g.起)), None)
            if 尾 is not None and (not (g.頭 is not None and set(詞庫.查(g.頭.字)['型別']) & {'地方', '容器', '家具', '一群人'})) and any((t.是('動') for t in 本.塊[g.迄 + 1:尾.k])):
                本.用(g.介)
                g.介 = None

def 認字(本):
    for n, t in enumerate(本.塊, 1):
        本.寫('字', f'字{n}', t.字, 表['字的原形'].get(t.字, t.字), '、'.join(sorted(t.類)), t.位, '認字')

def _時間原形(t) -> str:
    if t.字 not in 表['量詞']['時間'].split():
        return ''
    字 = t.字[1:] if t.字[0] == '個' else t.字
    字 = 表['時間的同一個意思'].get(字, 字)
    return 表['共用原形'].get(字, 字)

def _哪一邊(本, t, 型) -> str:
    g = next((g for g in 本.組 if g.頭 is t and g.方位 is not None and (g.方位.k == t.k + 1)), None)
    if g is None or 型 not in ('容器', '家具', '地方', '車', '植物') or _含(表['方位只說在那裡'], g.方位.字):
        return ''
    g.帶邊 = True
    本.用(g.方位)
    return g.方位.字

def _寫詞(本, t, 型, 單='沒說', 原=''):
    號 = 本.新號(型)
    分 = 具名實體.中文拆(t.字) if t.是('名') and 詞庫.查(t.字)['靠'] != t.字 else None
    邊 = _哪一邊(本, t, 型)
    本.寫('詞', 號, 型, 單, t.字 + 邊, (分[0] if 分 else 原 or _時間原形(t) or 表['共用原形'].get(t.字, t.字)) + 邊, '' if 邊 else ' '.join(詞庫.查(t.字)['往上']) if t.是('名') else '', t.位, '認詞')
    本.用(t)
    return 號

def _型(本, t):
    if t.是('人名'):
        return ('人', '單')
    if isinstance(t, 斷.量詞作保的):
        return (t.型 or '不明', '沒說')
    if t.是('時間詞'):
        return ('時間', '沒說')
    種 = _量種(t.字) if t.是('量詞') and (not t.是('名')) else ''
    if 種 in ('錢', '時間', '度量'):
        return (種, '沒說')
    if 種 == '裝':
        return ('容器', '沒說')
    if t.是('代號'):
        return ('東西', '沒說')
    if t.是('說的是多長'):
        return ('不明', '沒說')
    型 = 詞庫.查(t.字)['型別']
    return (型[0] if 型 else '不明', '多' if t.字.endswith(表['們']) else '沒說')

def _在數它裡面幾個(本, g) -> bool:
    if g.數 is not None and len(本.組) == 1 and all((t in g.塊 or (t.是('動') and _含(表['動作']['有'], t.字)) or t.是('只數動作', '語助') for t in 本.塊)):
        return True
    if g.數 is None or g.每 is not None or any((x.起 < g.起 and 本.小句(x.起) == 本.小句(g.起) for x in 本.組)) or any((t.k < g.起 and t.是('動') and (本.小句(t.k) == 本.小句(g.起)) for t in 本.塊)):
        return False
    後 = next((x for x in 本.組 if x.起 > g.迄 and 本.小句(x.起) == 本.小句(g.起)), None)
    return 後 is not None and (後.數 is not None or 後.塊[0].是('問')) and (後.頭 is not None) and (not (後.量 is not None and _量種(後.量.字) in ('錢', '時間', '度量')))

def _裡面是人(本, g) -> bool:
    後 = next((x for x in 本.組 if x.起 > g.迄 and 本.小句(x.起) == 本.小句(g.起)), None)
    中間 = [t for t in 本.塊[g.迄 + 1:後.起] if t.是('動')] if 後 is not None else []
    return 後 is not None and 後.數 is not None and (後.頭 is not None) and (_型(本, 後.頭)[0] in ('人', '一群人')) and all((_含(表['動作']['有'], t.字) for t in 中間)) and (g.每 is not None and g.數 is None and (not any((x.起 < g.起 and x.數 is not None and (本.小句(x.起) == 本.小句(g.起)) for x in 本.組))) or _在數它裡面幾個(本, g))

def 認詞(本):
    for g in 本.組:
        t = g.頭
        if t is None and g.數 is not None and g.數.是('自己就是一份'):
            g.號 = 本.新號('代')
            本.寫('代', g.號, g.數.字, '量詞', g.數.位, '代名詞')
            continue
        if t is None or t.是('倍'):
            continue
        if _含(表['從頭到尾同一個人'], t.字):
            g.號 = _寫詞(本, t, '人', '單')
            continue
        if t.是('代', '其餘'):
            g.號 = 本.新號('代')
            本.寫('代', g.號, t.字, 表['代名詞'].get(t.字, '多' if _含(表['全部當代名詞'], t.字) else '其餘'), t.位, '代名詞')
            本.用(t)
            if t.是('其餘') and (的 := 本.看(t.k + 1)) is not None and 的.是('的') and (本.小句(的.k) == 本.小句(t.k)):
                本.用(的)
        elif t is g.量 and t.字 in 表['量詞自己就是東西'] and (g.數 is not None or g.每 is not None):
            原 = 表['量詞自己就是東西'][t.字]
            g.號 = _寫詞(本, t, '時間' if g.每 is not None and g.數 is None and (原 != 'point') else '東西', 原=原)
        elif t is g.量 and _含(表['一排也是一樣東西'], t.字) and (g.裝 is not None or (g.每 is not None and g.數 is None) or (g.起 and 本.看(g.起 - 1).字 == 表['成']) or _在數它裡面幾個(本, g)):
            g.號 = _寫詞(本, t, '東西', 原=t.字)
        elif t is g.量 and _含(表['一組人'], t.字) and (g.裝 is not None or _裡面是人(本, g)):
            g.號 = _寫詞(本, t, '東西', 原=t.字)
        elif t is g.量 and _量種(t.字) in ('數東西', '組'):
            continue
        elif t is g.量 and _是次(t):
            下 = 本.看(g.迄 + 1)
            if g.每 is not None and g.數 is None:
                g.號, g.每次 = (_寫詞(本, t, '不明'), True)
                continue
            if g.數 is None or g.每 is not None or (下 is not None and 下.是('動')):
                continue
            g.號, g.次 = (_寫詞(本, t, '不明'), not any((x.k < g.起 and x.是('相差') and (本.小句(x.k) == 本.小句(g.起)) or (x.k < g.起 and x.是('多少') and any((y.k < x.k and _含(表['介詞']['比'], y.字) and (本.小句(y.k) == 本.小句(x.k)) for y in 本.塊)) and (本.小句(x.k) == 本.小句(g.起))) for x in 本.塊)))
        elif t is g.量 and _量種(t.字) == '裝' and (g.裝 is None) and (g.數 is not None) and ((群 := _話題(本, g)) is not None):
            if 群.頭 is 群.量:
                g.群, g.號 = (群, 群.號)
                本.用(t)
            else:
                g.號 = _寫詞(本, t, *_型(本, t))
                _裝著那群(本, g, 群)
        else:
            型, 單 = _型(本, t)
            g.號 = _寫詞(本, t, 型, 單)
            型們 = 詞庫.查(t.字)['型別'] if t.是('名') else []
            if len(型們) > 1:
                本.寫('疑', g.號, f"也可能是 {'、'.join(型們[1:])}", '認詞')

def 裝的(本):
    for g in 本.組:
        if g.裝 is not None:
            裡 = _寫詞(本, g.裝, *_型(本, g.裝))
            g.裡 = 裡
            if g.第 is not None and g.數 is None:
                本.寫('角', 裡, '屬', g.號, '語序', '誰的')
            elif hasattr(g, '部分'):
                本.寫('角', g.號, '屬', 裡, '語序', '誰的')
            else:
                本.寫('角', g.號, '內', 裡, '語序', '裝的')
                _和後面那樣(本, g)

def _和後面那樣(本, g):
    b = next((x for x in 本.組 if x.起 == g.迄 + 2 and 本.看(g.迄 + 1).是('並列') and (本.小句(x.起) == 本.小句(g.起))), None)
    if g.裝 is None or hasattr(g, '部分') or g.每 is not None or (g.數 is None) or (b is None) or (b.數 is not None) or (b.每 is not None) or (b.指 is not None) or (b.號 == '') or (b.裝 is not None) or (b.方位 is not None) or (b.頭 is None) or (詞庫.查(b.頭.字)['型別'][:1] not in (['食物'], ['飲料'])) or (詞庫.查(g.裝.字)['型別'][:1] not in (['食物'], ['飲料'])):
        return
    if g.數.是('問'):
        本.寫('角', g.號, '內', b.號, '語序', '裝的')
        b.附 = b.掛 = True
        本.用(本.看(g.迄 + 1))
    else:
        本.寫('疑', b.號, '是不是也裝在裡面，還是另外的', '裝的')

def _話題(本, g):
    句 = 本.小句(g.起)
    if g.數 is None or g.每 is not None or (g.起 and (本.塊[g.起 - 1].字 == 表['成'] or 本.塊[g.起 - 1].是('介'))):
        return None
    前 = [x for x in 本.組 if 本.小句(x.起) == 句 and x.迄 < g.起]
    動 = [t for t in 本.塊[:g.起] if 本.小句(t.k) == 句 and t.是('動') and (not t.是('情形')) and (not (t.是('方向') and t.k and 本.看(t.k - 1).是('動', '方向', '做完'))) and (not _當介詞(本, t)) and (not any((t in x.塊 for x in 前)))]
    人 = lambda x: x.號.startswith(('人', '代', '一群人'))
    for 頭 in reversed(前):
        後動, 前動 = ([t for t in 動 if t.k > 頭.迄], [t for t in 動 if t.k < 頭.起])
        if not 後動 or 頭.號.startswith('時間') or (人(頭) and 頭.數 is None and (頭.介 is None) and (頭.方位 is None) and any((x.迄 == 頭.起 - 1 and (not 人(x)) and (not x.號.startswith('時間')) for x in 前))):
            continue
        break
    else:
        return None
    if 頭.量 is not None and 頭.數 is not None and (頭.頭 is not 頭.量) and (頭.量.字 != g.量.字) and (not _含(表['數種類的量詞'], 頭.量.字)):
        return None
    同量 = 頭.頭 is 頭.量 is not None and 頭.數 is not None and (頭.每 is None) and (頭.裝 is not None) and (g.裝 is None) and (g.量.字 == 頭.量.字)
    主動 = 後動[-1]
    類 = _類們(主動.字)[0]
    的前 = 頭.起 and 本.看(頭.起 - 1).是('的') and (本.小句(頭.起 - 1) == 句)
    中間 = [x for x in 前 if x.起 > 頭.迄]
    if len(後動) != 1 or (前動 and (not 的前)) or (not 頭.號) or (頭.每 is not None) or (頭.介 is not None and (not _含(表['介詞']['受'], 頭.介.字))) or (頭.方位 is not None) or (頭.頭 is 頭.量 and (not 同量)) or 頭.頭.是('代') or any((t.是('的', '並列', '連詞') or (t.是('介') and _含(表['介詞']['被'] + ' ' + 表['介詞']['比'], t.字)) for t in 本.塊[頭.迄 + 1:g.起])) or any((not 人(x) and (not x.號.startswith('時間')) and (not (x.號.startswith(('地方', '容器', '家具')) and x.數 is None and 本.看(x.起 - 1).是('方向', '介'))) for x in 中間)):
        return None
    規 = 表['話題後面數']
    自己動 = 類 == '移動' and (not _含(表['要人搬的'], 主動.字)) or _含(表['自己會發生的'], 主動.字)
    if 類 == 規['做出來的'] and 頭.頭.字.endswith(tuple(表['會做東西的'].split())):
        return None
    if 類 == '拿到' and 頭.數 is None and 頭.號.startswith('容器'):
        return None
    if 頭.號.startswith('人'):
        行 = 頭.數 is not None and 自己動 and _含(表['只數人的量詞'], g.量.字) and (not 中間)
    elif 頭.號.startswith('一群人'):
        行 = 自己動 and _含(表['數人的量詞'], g.量.字) and (not 中間)
    elif 頭.號.startswith(('動物', '車')):
        行 = (同量 or 詞庫.數得了(g.量.字, 頭.頭.字) == '是') and (自己動 or 類 in ('用錢換出去', '用錢換進來', '交出去', '放', 規['做出來的']) or (頭.號.startswith('車') and _含(表['動作']['移動'], 主動.字) and (not _含(表['搬得動東西的'], 主動.字))))
    else:
        行 = (同量 or 詞庫.數得了(g.量.字, 頭.頭.字) == '是') and (類 in ('移動', '用錢換進來') or (類 == '做' and (not _含(表['切小'], 主動.字))) or 類 == 規['做出來的'] or _含(規['其他'], 類))
    if not 行 or any((人(x) and x.介 is None and (本.看(x.起 - 1) is 主動) for x in 中間)):
        return None
    g.附 = g.掛 = 頭.後面數 = True
    if 類 not in (規['做出來的'], '用錢換進來') and (not _含(表['收成的動作'], 主動.字)) or 頭.數 is not None:
        g.從群 = True
    if 自己動:
        頭.自己動 = True
    return 頭

def _裝著那群(本, g, 群):
    本.寫('角', g.號, '內', 群.號, '語序', '裝的')
    g.附, g.掛, 群.附, 群.掛, g.介 = (False, False, True, True, 群.介 or g.介)
    群.後面數 = g.從群 = False

def 單獨量詞(本):
    for g in 本.組:
        if g.號 or g.量 is None or g.頭 is not g.量 or (not g.量.是('量詞')) or _是次(g.量) or (g.第 is not None and g.數 is None and (g.頭 is None)):
            continue
        g.群 = _話題(本, g)
        貼 = next((x for x in 本.組 if g.裝 is None and x.迄 == g.起 - 1 and x.號 and (x.數 is None) and (x.每 is None) and (x.量 is None) and (not x.號.startswith(('人', '代', '時間'))) and (not (x.頭 is not None and _含(表['價錢這個詞'], x.頭.字))) and (x.方位 is None) and (x.介 is None) and (not (x.起 and 本.看(x.起 - 1).是('方向', '介'))) and (本.小句(x.起) == 本.小句(g.起))), None)
        被 = next((t for t in 本.塊[:g.起] if _含(表['介詞']['被'], t.字) and 本.小句(t.k) == 本.小句(g.起)), None)
        頭組 = next((x for x in 本.組 if 被 is not None and x.迄 == 被.k - 1 and (本.小句(x.起) == 本.小句(被.k))), None)
        if g.群 is None and g.數 is not None and (頭組 is not None) and 頭組.號.startswith(('東西', '食物', '讀物', '動物', '植物', '飲料', '穿戴', '容器')) and (頭組.方位 is None) and any((t.是('動') for t in 本.塊[被.k:g.起])):
            g.群, g.附, g.掛, g.從群 = (頭組, True, True, True)
        if g.群 is None and 貼 is not None and (g.數 is not None):
            g.群, g.附, g.掛 = (貼, True, True)
        if g.數 is not None and _量種(g.量.字) == '組' and any((x.迄 == g.起 - 1 and x.數 is not None and (x.頭 is x.量 is not None) for x in 本.組)):
            g.群 = None
        if g.群 is not None and g.群.數 is None and (_量種(g.量.字) == '組'):
            群, g.群 = (g.群, None)
            g.號 = 本.新號('代')
            本.寫('代', g.號, g.量.字, f'量詞 {g.量.字}', g.量.位, '認量詞')
            _裝著那群(本, g, 群)
        elif g.群 is not None:
            g.號 = g.群.號
        elif g.第 is not None and g.數 is None and (型 := next((k for k, v in 表['第幾後面的'].items() if _含(v, g.量.字)), '')):
            g.號 = 本.新號(型)
            本.寫('詞', g.號, 型, '單', g.量.字, g.量.字, '', g.量.位, '認詞')
        elif _含(表['一部分的量詞']['讀物'], g.量.字) and g.數 is not None:
            g.號 = 本.新號('東西')
            本.寫('詞', g.號, '東西', '單' if 中文數.值(g.數.字) == '1' else '多', g.量.字, g.量.字, '', g.量.位, '認詞')
        else:
            g.號 = 本.新號('代')
            本.寫('代', g.號, g.量.字, f'量詞 {g.量.字}', g.量.位, '認量詞')
        本.用(g.量)

def _沒說死(t) -> bool:
    return any((_含(v, t.字) for v in 表['多少沒說死'].values()))

def 上句的數(本, g):
    句 = 本.小句(g.起)
    頭 = next((t for t in 本.塊 if 本.小句(t.k) == 句), None)
    if 頭 is None or not (_類們(頭.字)[:1] == ['是'] or _含(表['介詞']['比'], 頭.字)):
        return None
    上 = [x for x in 本.組 if x.號 and 本.小句(x.起) == 句 - 1]
    return 上[-1] if 上 and 上[-1].數 is not None and (上[-1].每 is None) and (not 上[-1].號.startswith('時間') or (上[-1].量 is not None and _含(表['幾歲的字'], 上[-1].量.字))) else None

def 後面的幾分之幾(本):
    for g in list(本.組):
        的 = 本.看(g.起 - 1)
        前 = next((x for x in 本.組 if x.迄 == g.起 - 2 and x.號), None)
        if g.數 is None or not 中文數.是分(g.數.字) or g.頭 is not None or (的 is None) or (not 的.是('的')) or (前 is None):
            continue
        t = g.數
        是 = 本.看(前.起 - 1)
        if 是 is not None and 是.是('動') and (_類們(是.字)[:1] == ['是']) and (本.小句(是.k) == 本.小句(前.起)) and (any((x.迄 < 是.k and x.號 and (本.小句(x.起) == 本.小句(前.起)) for x in 本.組)) or 上句的數(本, 前) is not None):
            g.倍 = (t, 中文數.值(t.字))
            continue
        if 前.號.startswith(('人', '代')) and 前.數 is None and (前.頭 is not None) and (前.頭.是('人名', '代') or 詞庫.查(前.頭.字)['型別'][:1] == ['人']) and (not getattr(前, '省', False)):
            新 = 組([的])
            新.左, 新.省, 新.號, 新.迄 = (的.k, True, 本.新號('代'), g.迄)
            本.寫('代', 新.號, 的.字, '的後面省了', 的.位, '認量詞')
            本.寫('角', 新.號, '屬', 前.號, '語序', '誰的')
            本.寫('數', 中文數.值(t.字), t.字, t.位, 新.號, '其中', '後面的幾分之幾')
            本.寫('群', t.位, 新.號, 的.位, 的.位 + len(的.字), '從哪群')
            前.附 = 前.掛 = True
            本.用(t, 的)
            本.組[本.組.index(g)] = 新
            continue
        if 前.每 is not None and 前.裝 is not None:
            本.寫('疑', 前.號, '是每一份裡面的幾分之幾，還不會', '後面的幾分之幾')
        本.寫('數', 中文數.值(t.字), t.字, t.位, 前.號, '其中', '後面的幾分之幾')
        本.寫('群', t.位, 前.號, 前.塊[0].位, 前.塊[-1].位 + len(前.塊[-1].字), '從哪群')
        本.用(t, 的)
        本.組.remove(g)
        前.迄 = g.迄

def 只說幾分之幾(本):
    for g in 本.組:
        if not g.號 and g.數 is not None and (g.頭 is None) and g.數.是('問') and _含(表['問數不用量詞'], g.數.字):
            g.號, g.頭 = (本.新號('代'), g.數)
            本.寫('代', g.號, g.數.字, '沒說單位', g.數.位, '認量詞')
        if not g.號 and g.數 is not None and (g.頭 is None) and 中文數.是分(g.數.字) and (not hasattr(g, '倍')):
            g.號, g.頭 = (本.新號('代'), g.數)
            本.寫('代', g.號, g.數.字, '幾分之幾', g.數.位, '認量詞')

def _做這件事的(本, 的) -> bool:
    頭 = 的.k
    while 頭 and 本.小句(頭 - 1) == 本.小句(的.k):
        頭 -= 1
    動們 = [x for x in 本.塊[頭:的.k] if x.是('動') and (not x.是('情形'))]
    if len(動們) != 1:
        return False
    前, 後 = (本.塊[頭:動們[0].k], 本.塊[動們[0].k + 1:的.k])
    return all((x.是('情形', '只數動作', '時間詞') for x in 前)) and all((x.是('名', '數', '量詞', '做完', '性質') for x in 後))

def 的後面省了(本):
    for t in 本.塊:
        下, 上 = (本.看(t.k + 1), 本.看(t.k - 1))
        if t.是('的') and 下 is not None and (上 is not None) and 上.是('剩') and (本.小句(下.k) == 本.小句(t.k)) and 下.是('數') and 中文數.是分(下.字) and (not any((g.數 is 下 and g.頭 is not None and g.頭.是('名') for g in 本.組))):
            分 = next((g for g in 本.組 if g.數 is 下), None)
            if 分 is not None:
                g = 組([t])
                g.左, g.省, g.號, g.迄 = (t.k, True, 本.新號('代'), 分.迄)
                本.寫('代', g.號, t.字, '的後面省了', t.位, '認量詞')
                本.寫('數', 中文數.值(下.字), 下.字, 下.位, g.號, '其中', '後面的幾分之幾')
                本.寫('群', 下.位, g.號, t.位, t.位 + len(t.字), '從哪群')
                本.用(下)
                本.組[本.組.index(分)] = g
                continue
        if not t.是('的') or 下 is None or 上 is None or (本.小句(下.k) != 本.小句(t.k)) or (not 下.是('只數動作', '動', '介', '情形', '每', '性質', '多少')) or (_沒說死(下) and (not 下.是('只數動作'))):
            continue
        再前 = 本.看(上.k - 1)
        if 上.是('顏色樣子') and (not 上.是('動', '名')) and 下.是('動') and (not _含(表['是…的'], 下.字)) and (not any((上 in g.塊 for g in 本.組))) and (再前 is None or 本.小句(再前.k) != 本.小句(t.k) or 再前.是('時間詞')):
            g = 組([t])
            g.左, g.省, g.號 = (上.k, True, 本.新號('代'))
            本.寫('代', g.號, t.字, '的後面省了', t.位, '認量詞')
            本.寫('修', g.號, 上.字, 上.位, '修飾')
            本.用(上, t)
            本.組.append(g)
            continue
        誰 = next((g for g in 本.組 if g.迄 == t.k - 1 and g.介 is not None and _含(表['介詞']['比'], g.介.字) and g.號.startswith(('人', '代'))), None)
        if 誰 is not None and (下.是('性質') or 下.是('多少')):
            g = 組([t])
            g.左, g.省, g.號, g.介, 誰.介 = (t.k, True, 本.新號('代'), 誰.介, None)
            誰.附 = 誰.掛 = True
            本.寫('代', g.號, t.字, '的後面省了', t.位, '認量詞')
            本.寫('角', g.號, '屬', 誰.號, '語序', '誰的')
            本.用(t)
            本.組.append(g)
            continue
        if 上.是('名') and 下.是('動') and _做這件事的(本, t):
            g = 組([t])
            g.左, g.省, g.號 = (t.k, True, 本.新號('代'))
            本.寫('代', g.號, t.字, '的後面省了', t.位, '認量詞')
            本.組.append(g)
            continue
        while 上 is not None and 上.是('方向', '做完') and (not 上.是('剩')) and (本.看(上.k - 1) is not None) and (本.小句(上.k - 1) == 本.小句(t.k)) and 本.看(上.k - 1).是('動', '方向'):
            上 = 本.看(上.k - 1)
        前 = 本.看(上.k - 1) if 上 is not None and 上.k and (本.小句(上.k - 1) == 本.小句(上.k)) else None
        k = 上.k - 1 if 上 is not None else -1
        while 本.看(k) is not None and 本.看(k).是('只數動作'):
            k -= 1
        那 = next((g for g in 本.組 if g.迄 == k and g.數 is not None and (g.頭 is g.量 is not None) and g.號.startswith('代')), None)
        if 那 is not None and 上.是('動') and (本.小句(k) == 本.小句(t.k)):
            那.後說的 = t
            continue
        if 上 is None or not 上.是('動') or 本.小句(上.k) != 本.小句(t.k) or (前 is not None and 前.是('量詞', '只數動作') and (not 前.是('介'))):
            continue
        g = 組([t])
        g.左, g.省, g.號 = (t.k, True, 本.新號('代'))
        本.寫('代', g.號, t.字, '的後面省了', t.位, '認量詞')
        本.組.append(g)
    本.組.sort(key=lambda g: g.起)

def 同一群人(本):
    for a, b in zip(本.組, 本.組[1:]):
        if not (a.號 and b.號 and (b.起 == a.迄 + 1) and (本.小句(a.起) == 本.小句(b.起)) and a.號.startswith(('人', '代')) and (a.方位 is None) and (b.介 is None) and (a.數 is None)):
            continue
        自己 = b.頭 is not None and _含(表['同一個人的自己'], b.頭.字) and (b.數 is None)
        幾人 = not (a.每 is not None and a.頭 is a.量) and b.號.startswith('人') and (b.頭 is not None) and _含(表['數後面不用量詞'], b.頭.字) and (b.數 is not None) and (not b.數.是('問')) and (b.每 is None)
        稱呼 = a.頭 is not None and a.頭.是('人名') and (set(a.頭.字) <= set(表['譯名用字'])) and (b.頭 is not None) and (b.塊 == [b.頭]) and _含(表['跟在外國名字後面還是同一個人']['字'], b.頭.字)
        if 自己 or 幾人 or 稱呼:
            本.寫('修', b.號, '同前面的人', b.塊[0].位, '同一群人')
            b.附 = b.掛 = b.同 = True

def 裡面幾個(本):
    for a in 本.組:
        c = getattr(a, '內組', None)
        if c is None or not (a.號 and c.號):
            continue
        本.寫('角', a.號, '內', c.號, '語序', '裝的')
        if c.各的:
            本.寫('角', c.號, '每', a.號, '語序', '每一份')
        c.附 = c.掛 = True

def _一排(本, n, 只算人=True) -> list:
    們 = [本.組[n]]
    while n and 並著(本, 們[0]) and (本.組[n - 1].迄 in (們[0].左 - 1, 們[0].左 - 2)) and (not 只算人 or 本.組[n - 1].號.startswith(('人', '代'))):
        n -= 1
        們.insert(0, 本.組[n])
    return 們

def _一人一份(本, b) -> bool:
    if sum((x.頭 is not None and x.頭.字 == b.頭.字 and (x.數 is not None) and (x.數.字 == b.數.字) for x in 本.組)) > 1:
        return False
    k = b.迄 + 1
    while 本.看(k) is not None and 本.看(k).是('動', '方向', '做完', '各', '只數動作', '情形') and (本.小句(k) == 本.小句(b.起)):
        k += 1
    return 本.看(k) is not None and 本.看(k).是('數', '問') and (本.小句(k) == 本.小句(b.起))

def 每一個都(本):
    for n, b in enumerate(本.組):
        後 = 本.看(b.迄 + 1)
        if b.號 and 後 is not None and 後.是('各') and (後.k not in 本.用過) and (本.小句(後.k) == 本.小句(b.起)):
            b.每個都 = 後
        if b.數 is not None and b.每 is None and n and (b.頭 is not None) and _含(表['一個人的說法'], b.頭.字) and (中文數.值(b.數.字) == '1') and _一人一份(本, b):
            b.每, b.數, b.原數 = (b.數, None, b.數)
        if b.每 is None or b.數 is not None or b.第 is not None or b.修 or (b.裝 is not None) or (b.頭 is None) or (b.方位 is not None):
            continue
        是人 = _含(表['一個人的說法'], b.頭.字)
        if not 是人 and (b.頭 is not b.量 or b.號.startswith('時間')):
            continue

        def 對(們):
            x = 們[-1]
            if x.每 is not None or not x.號 or x.方位 is not None:
                return False
            if 是人:
                return x.號.startswith(('人', '代')) and x.頭 is not x.量 and (len(們) > 1 or (x.數 is not None and (not x.數.是('問')) and (中文數.值(x.數.字) != '1')) or (x.數 is None and x.頭 is not None and (x.頭.字[-1:] in 表['不只一個人的字尾'].split())))
            return x.數 is not None and (x.量 is not None and x.量.字 == b.量.字 or (x.頭 is not None and x.頭 is not x.量 and (b.量.字 in x.頭.字)))
        貼 = n and 本.組[n - 1].迄 == b.起 - 1 and (本.小句(本.組[n - 1].起) == 本.小句(b.起))
        if 貼 and 對((們 := _一排(本, n - 1))):
            b.附 = b.掛 = b.同 = True
            們[-1].每個都 = b.每
        elif 是人 and (not 貼):
            候 = [們 for m in range(n) if not (m + 1 < n and len(_一排(本, m + 1)) > 1) and 對((們 := _一排(本, m))) and (not getattr(們[-1], '附', False))]
            if len(候) != 1:
                if len(候) > 1:
                    本.寫('疑', b.號, '每人說的是哪一群，前面有好幾群', '每一個都')
                continue
            b.們 = 候[0]
        else:
            if hasattr(b, '原數'):
                b.每, b.數 = (None, b.原數)
            continue
        b.說過每 = True
        本.寫('修', b.號, '同前面的人' if 是人 else '同前面的', b.塊[0].位, '每一個都')
        本.用(b.量)

def 除了誰(本):
    本.除外 = []
    for t in 本.塊:
        排 = []
        while t.是('除了') and (g := next((x for x in 本.組 if x.號 and x.起 == (排[-1].迄 + 2 if 排 else t.k + 1)), None)) is not None and (not 排 or 並著(本, g)):
            排.append(g)
        if not 排:
            continue
        外 = 本.看(排[-1].迄 + 1)
        for g in 排:
            g.附 = g.掛 = g.除 = True
        本.用(外 if 外 is not None and 外.是('以外') else None, *[本.看(g.起 - 1) for g in 排[1:]])
        本.除外.append((t, 排))

def 其中那一群(本):
    for t in 本.塊:
        g = next((x for x in 本.組 if x.起 == t.k + 2), None)
        if t.是('其中') and g is not None and (g.中 is None) and (g.數 is not None) and (本.看(t.k + 1).字 in 表['就是有'].split()):
            g.中 = t

    def 一群(x):
        return x.號 and (x.數 is not None and (not _沒說死(x.數)) or x.指 is not None) and (x.中 is None) and (not x.號.startswith(('時間', '錢', '度量', '地方', '容器', '家具')))

    def 同類(x, g):
        return x.量 is not None and g.量 is not None and (x.量.字 == g.量.字) or (x.頭 is not None and g.頭 is not g.量 and (g.頭 is not None) and (x.頭.字 == g.頭.字))
    for a, b in zip(本.組, 本.組[1:]):
        有 = 本.看(b.起 - 1)
        if not (一群(a) and b.號 and (b.數 is not None) and (b.頭 is b.量 is not None) and (b.中 is None) and (有 is not None) and (有.字 in 表['就是有'].split()) and (本.小句(a.起) == 本.小句(b.起))):
            continue
        裡 = a.方位 is not None and _含(表['一群裡面'], a.方位.字) and (a.方位.k == b.起 - 2)
        緊接動 = b.起 - 2 == a.迄 and 本.看(b.迄 + 1) is not None and 本.看(b.迄 + 1).是('動', '被') and (本.小句(b.迄 + 1) == 本.小句(b.起))
        if (裡 or 緊接動) and (同類(a, b) or (a.指 is not None and a.量 is None)):
            b.從哪群, b.是其中 = (a, True)
    for n, g in enumerate(本.組):
        if g.中 is None or g.數 is None or (not g.號):
            continue
        前 = 本.看(g.中.k - 1)
        if 前 is not None and 前.是('方位') and any((x.方位 is 前 for x in 本.組)):
            continue
        候 = [x for x in 本.組[:n] if (一群(x) or getattr(x, '是其中', False)) and 同類(x, g)]
        if len(候) == 1:
            g.從哪群 = 候[0]
            候[0].同 = True
        elif len(候) > 1:
            本.寫('疑', g.號, '其中說的是哪一群，前面有好幾群', '其中那一群')

def 認數(本):
    for g in 本.組:
        群 = getattr(g, '群', None)
        if g.每 is not None and (not getattr(g, '說過每', False)):
            時 = g.號.startswith('時間')
            本.寫('數', 'every' if 時 else 'each', 表['每字'], g.每.位, g.號, '幾個', '每一份')
            本.用(g.每)
        if g.第 is not None and g.號:
            if g.數 is None and (not g.號.startswith('時間')):
                本.寫('修', g.號, g.第.字, g.第.位, '修飾')
            else:
                本.寫('數', 中文數.值(g.第.字[1:]), g.第.字, g.第.位, g.號, '第幾', '認數')
            本.用(g.第)
        t = g.數
        if t is None:
            continue
        值 = 'x' if t.是('問') else next((k for k, v in 表['多少沒說死'].items() if _含(v, t.字)), None) or 中文數.值(t.字)
        if 值 is None or (g.量 is not None and _是次(g.量) and (not g.號)):
            continue
        後, 再後 = (本.看(g.迄 + 1), 本.看(g.迄 + 2))
        if 值 == '1' and 後 is not None and (再後 is not None) and _含(表['一個也沒有'], 後.字) and (再後.字[:1] in 表['情形']['沒做'].split()):
            值 = '0'
        前塊 = 本.看(g.起 - 1)
        if 值 == '1' and g.量 is not None and (前塊 is not None) and _含(表['沒有就是沒有'], 前塊.字) and 前塊.是('情形') and (本.小句(前塊.k) == 本.小句(g.起)) and g.號.startswith(('人', '代', '一群人')) and any((x.是('動') and 本.小句(x.k) == 本.小句(g.起) for x in 本.塊[g.迄 + 1:])):
            本.寫('疑', g.號, '一個都沒有，還不會', '認數')
        分 = 中文數.是分(t.字)
        if g.量 is not None and g.量.是('倍'):
            g.倍 = (t, 值)
            continue
        if not g.號:
            continue
        if (g.量 is None or g.量 is g.頭) and g.頭 is not None and _含(表['說第幾的'], g.頭.字):
            鐘 = g.量 if isinstance(g.量, 斷.鐘面) else None
            本.寫('數', 鐘.值 if 鐘 else 值, 鐘.原 if 鐘 else t.字, t.位, g.號, '第幾', '認數')
            本.用(t)
            continue
        if g.量 is None and (not _沒說死(t)) and (not 分) and (g.頭 is not None) and (not _含(表['數後面不用量詞'], g.頭.字)) and (not (t.是('問') and (g.號.startswith('錢') or _含(表['問數不用量詞'], t.字)))):
            本.寫('疑', g.號, '數後面沒有量詞，可能切錯', '認數')
        上 = 本.看(t.k - 1)
        if 分 and 上 is not None and 上.是('性質') and (本.小句(上.k) == 本.小句(t.k)) and (本.看(t.k + 1) is not None) and 本.看(t.k + 1).是('的'):
            本.寫('疑', g.號, '是比別的多出幾分之幾，還不會', '認數')
            continue
        怎 = '次數' if getattr(g, '次', False) else '其中' if g.中 is not None or getattr(g, '是其中', False) or (分 and g.量 is None) or (群 is not None and (群.指 is not None or hasattr(g, '從群'))) else '幾個'
        if getattr(g, '數誰', False):
            本.寫('疑', g.號, '數的是這個，還是「的」後面那樣', '認數')
        本.寫('數', 值, t.字, t.位, g.號, 怎, '問數' if 值 == 'x' else '認數')
        本.用(t, g.中)
        if 怎 == '其中':
            群 = getattr(g, '從哪群', None) or 群
            起 = 群.塊[0].位 if 群 is not None else g.塊[0].位
            尾 = (群 or g).塊[-1]
            本.寫('群', t.位, g.號, 起, 尾.位 + len(尾.字), '從哪群')

def _還沒做(本, d) -> bool:
    return any((x['號'] == d.號 and x['情形'] in ('沒說', '不知道', '能') for x in 語.取欄(本.行, '動')))

def 一個還是一份(本):
    角 = 語.取欄(本.行, '角')
    有的 = lambda 號, *們: any((a['號'] == 號 and a['角色'] in 們 for a in 角))
    數了 = {d['跟'] for d in 語.取欄(本.行, '數')}
    組 = {g.號: g for g in 本.組 if g.號}
    動類 = {d['號']: d['類'] for d in 語.取欄(本.行, '類')}
    for d in 語.取欄(本.行, '數'):
        if d['值'] != '1' or d['寫的'] != '認數' or d['怎麼跟'] not in ('幾個', '其中'):
            continue
        我 = [a for a in 角 if a['誰'] == d['跟']]
        當主 = [a['號'] for a in 我 if a['角色'] == '主']
        受有數 = lambda 動: any((a['號'] == 動 and a['角色'] == '受' and (a['誰'] in 數了) for a in 角))
        g = 組.get(d['跟'])
        if d['怎麼跟'] == '其中':
            份 = any((有的(動, '受') and (not 受有數(動)) and (動類.get(動) == '是') for 動 in 當主))
        elif d['跟'].startswith('時間'):
            後 = 本.看(g.迄 + 1) if g is not None else None
            情 = {d['號']: d['情形'] for d in 語.取欄(本.行, '動')}
            份 = any((a['角色'] == '時' and a['依據'] == '語序' and (受有數(a['號']) or any((b['號'] == a['號'] and b['角色'] in ('次', '久', '量') and (b['誰'] in 數了) for b in 角))) and (情.get(a['號']) != '發生') for a in 我)) and g.指 is None and (not (後 is not None and 後.是('方位', '連詞', '方向') and (not 後.是('動'))))
        else:
            裝著 = g is not None and g.方位 is None and (g.量 is not None) and (_量種(g.量.字) in ('裝', '組')) and (g.頭 is not None)
            指著 = g is not None and g.指 is not None
            被動到 = any((a['角色'] in ('受', '從', '處', '到') for a in 我))
            份 = not 被動到 and (not 指著 and any((a['角色'] == '每' and a['號'].startswith('錢') for a in 我)) or (not 指著 and (any((有的(動, '量') for 動 in 當主)) or (裝著 and any((動類.get(動) in ('有', '是') and 受有數(動) for 動 in 當主)) and (len(當主) == 1)))))
            if not 份 and (not 被動到) and (not 指著) and (g is not None) and (len(當主) == 1):
                份 = 受有數(當主[0]) and any((a['號'] == 當主[0] and a['角色'] in ('時', '每', '久') and (a['誰'] in 數了) for a in 角)) and any((d.號 == 當主[0] and _還沒做(本, d) for d in 本.動))
            if not 份 and (not 被動到) and (not 指著) and (g is not None) and (len(當主) == 1) and (not g.號.startswith('人')) and 受有數(當主[0]) and any((d.號 == 當主[0] and d.類 == '用掉' and _還沒做(本, d) for d in 本.動)):
                份 = True
            if not 份 and (not 指著) and (g is not None):
                做 = next((x for x in 本.動 if x.塊 is not None and any((a['號'] == x.號 and a['角色'] == '受' for a in 我))), None)
                用 = next((x for x in 本.動 if 做 is not None and x.塊 is not None and (x.k > g.迄) and (本.小句(x.塊.k) == 本.小句(g.起))), None)
                多久 = 用 is None and 做 is not None and any((a['號'] == 做.號 and a['角色'] == '久' and (a['誰'] in 數了) for a in 角)) and any((a['號'] == 做.號 and a['角色'] == '主' and (a['誰'] == '空') or any((t.是('語助') and _含(表['要多少錢'], t.字) and (t.k > g.迄) and (本.小句(t.k) == 本.小句(g.起)) for t in 本.塊)) for a in 角)) and _還沒做(本, 做)
                份 = 多久 or (用 is not None and ({做.類, 用.類} == {'做出', '用掉'} and 受有數(用.號) or (any((a['號'] == 用.號 and a['角色'] == '受' and a['誰'].startswith('錢') and (a['誰'] in 數了) for a in 角)) and (not any((a['號'] == 做.號 and a['角色'] == '主' and a['誰'].startswith(('人', '代')) for a in 角))))) and _還沒做(本, 做) and _還沒做(本, 用))
        if 份:
            本.行[本.行.index(語.行('數', *d.values()))] = 語.行('數', *{**d, '怎麼跟': '一份'}.values())

def 修飾(本):
    for t in 本.塊:
        後 = next((g for g in 本.組 if g.起 > t.k and g.號 and (本.小句(g.起) == 本.小句(t.k))), None)
        if t.是('方位') and (not t.是('代')) and (not _含(表['方位只說在那裡'], t.字)) and (not t.k or 本.小句(t.k - 1) != 本.小句(t.k)) and (後 is not None) and any((x.是('的') for x in 本.塊[t.k + 1:後.起])) and (not any((x.號 for x in 本.組 if t.k < x.起 < 後.起))):
            本.寫('修', 後.號, t.字, t.位, '在它的哪一邊')
            本.用(t)
    for g in 本.組:
        for t in ([g.指] if g.指 is not None else []) + ([g.稱呼] if hasattr(g, '稱呼') else []) + g.修:
            本.寫('修', getattr(g, '裡', g.號), t.字, t.位, '修飾')
            本.用(t)
        if g.量 is not None and g.頭 is not g.量:
            本.寫('修', g.號, g.量.字, g.量.位, '量詞')
            本.用(g.量)

def 整件事(本, a, b):
    頭 = a
    while (上 := next((x for x in 本.組 if x.迄 == 頭.起 - 2 and getattr(x, '附', False)), None)) is not None and 本.看(頭.起 - 1).是('的'):
        頭 = 上
    緊 = 本.看(頭.起 - 1)
    d = next((d for d in 本.動 if d.塊 is not None and d.塊.k == 頭.起 - 1), None)
    if d is None and 緊 is not None and 緊.是('做完'):
        d = next((d for d in 本.動 if d.塊 is not None and d.塊.k == 頭.起 - 2), None)
        緊 = d.塊 if d is not None else 緊
    if d is None and 緊 is not None and 緊.是('介', '方向'):
        d = next((d for d in 本.動 if d.塊 is not None and d.塊.k == 頭.起 - 2), None)
        if d is not None and _含(表['介詞']['給'], 緊.字):
            return d
    if d is None or 本.小句(d.塊.k) != 本.小句(b.起):
        return None
    型, 人 = (lambda g, *w: g.號.startswith(w), ('人', '代', '一群人'))
    往哪裡 = 緊 is not d.塊 and 緊.字 not in 表['小字的方向']['只說不在這裡'].split() or (d.類 == '移動' and (not _含(表['搬得動東西的'], d.塊.字)))
    if 往哪裡 and 型(a, '地方', '容器', '家具', '車') and b.號 and (not 型(b, '地方', '時間')):
        if 型(a, '地方') and 型(b, '容器', '家具') and any((x.迄 < d.k and (not 型(x, '人', '一群人', '時間', '地方')) and (本.小句(x.起) == 本.小句(d.塊.k)) for x in 本.組)):
            return None
        return d
    if a.方位 is not None:
        return None
    if 型(a, '地方') and 型(b, *人) and _含(表['看學做的事'], d.塊.字):
        return d
    if 型(a, '地方', '錢', '度量', *人):
        return d if 型(b, '容器', '家具', '車') and d.情 == '能' else None
    if 型(b, *人) or not 型(a, '容器', '家具') or (型(b, '容器', '家具', '車') and d.情 == '能'):
        return d
    return None

def 誰的(本):
    for a in 本.組:
        if getattr(a, '各價', None) is not None and a.號:
            a.價, a.各價.附 = (a.各價, True)
    for a in 本.組:
        if hasattr(a, '面額') and a.號 and a.面額.號:
            本.寫('角', a.面額.號, '每', a.號, '語序', '每一份')
            a.面額.附 = a.面額.掛 = True
    for a, b in zip(本.組, 本.組[1:]):
        前 = 本.看(a.起 - 1)
        if b.起 == a.迄 + 1 and b.數 is not None and b.號.startswith('錢') and a.號 and (a.頭 is a.量 is not None) and (a.每 is not None or a.數 is not None) and (前 is not None) and _含(表['是…的'], 前.字) and any((x.頭 is not None and _含(表['價錢這個詞'], x.頭.字) and (x.迄 < a.起) and (本.小句(x.起) == 本.小句(a.起)) for x in 本.組)):
            本.寫('角', b.號, '每', a.號, '語序', '每一份')
            a.附 = a.掛 = True
    for a, b in zip(本.組, 本.組[1:]):
        到 = a.迄
        if a.號.startswith('時間') and a.數 is None and (a.介 is None) and (b.頭 is not None) and _含(表['一樣東西的量'], b.頭.字) and (b.起 == a.迄 + 1):
            a = next((x for x in 本.組 if x.迄 == a.起 - 1 and 本.小句(x.起) == 本.小句(a.起)), a)
        if 到 + 1 == b.起 and b.頭 is not None and _含(表['價錢這個詞'] + ' ' + 表['一樣東西的量'], b.頭.字) and (b.數 is None) and a.號 and b.號 and (a.介 is None) and (not a.號.startswith(('時間', '錢', '度量'))) and (not (a.數 is not None and 中文數.是分(a.數.字))):
            本.寫('角', b.號, '屬', a.號, '語序', '誰的')
            a.附 = 本.小句(a.起) == 本.小句(b.起)
    for a, b, c in zip(本.組, 本.組[1:], 本.組[2:]):
        if a.頭 is not None and _含(表['價錢這個詞'], a.頭.字) and (a.數 is None) and (b.每 is not None) and (b.頭 is b.量) and c.號.startswith('錢') and (c.起 == b.迄 + 1 == a.迄 + 3) and (a.介 is None):
            a.附 = a.掛 = True
    for a, b in zip(本.組, 本.組[1:]):
        if b.起 == a.迄 + 1 and a.頭 is not None and a.頭.是('人名') and (a.數 is None) and (a.方位 is None) and (a.介 is None) and (b.塊[0] is b.頭) and (b.頭.字 in 表['人的地方'].split()):
            本.寫('角', b.號, '屬', a.號, '語序', '誰的')
            a.附 = True
    for a, b in zip(本.組, 本.組[1:]):
        if b.起 == a.迄 + 1 and b.指 is not None and a.號.startswith('人') and (a.數 is None) and (a.方位 is None) and (a.介 is None) and b.號 and (not b.號.startswith(('人', '代', '時間'))):
            本.寫('角', b.號, '屬', a.號, '語序', '誰的')
            a.附 = True
    for a, b in zip(本.組, 本.組[1:]):
        中 = 本.塊[a.迄 + 1:b.起]
        if hasattr(a, '多長的'):
            continue
        if a.號 and 中 and 中[-1].是('的') and (len(中) == 1 or (len(中) == 2 and 中[0] is a.方位)) and 整件事(本, a, b):
            continue
        if a.號 and b.號 and (len(中) == 2 and 中[0] is a.方位 and 中[1].是('的') or (a.方位 is not None and a.方位 is a.頭 and (len(中) == 1) and 中[0].是('的')) or (len(中) == 1 and 中[0] is a.方位 and (b.中 is not None))):
            本.寫('角', b.號, '處', a.號, '語序', '東西在哪')
            a.附 = a.掛 = True
            if a.介 is not None:
                b.介, a.介 = (a.介, None)
            本.用(*中)
            continue
        給 = next((d for d in 本.動 if d.塊 is not None and d.k == a.起 - 1 and (d.類 == '交出去')), None)
        if 給 is not None and a.號.startswith(('人', '代')) and (len(中) == 1) and 中[0].是('的') and b.號 and (b.數 is not None or not b.號.startswith('代')) and (not b.號.startswith('人')) and any((x.迄 < 給.k and x.號.startswith(('人', '代')) and (本.小句(x.起) == 本.小句(a.起)) for x in 本.組)) and (not any((x.起 > b.迄 and x.數 is not None and (本.小句(x.起) == 本.小句(a.起)) and (not any((b.迄 < y.k < x.起 for y in 本.動))) for x in 本.組))):
            continue
        if not 中 and a.號.startswith(('人', '代')) and (a.數 is None) and b.號 and (b.數 is not None) and (b.塊[0] is b.數) and _沒說死(b.數) and (a.介 is None) and (not (本.看(a.起 - 1) is not None and 本.看(a.起 - 1).是('動') and (not any((d.塊 is not None and d.k < a.起 and (d.類 not in ('交出去', '不明')) and (本.小句(d.塊.k) == 本.小句(a.起)) for d in 本.動[-1:]))))) and (本.小句(a.起) == 本.小句(b.起)):
            本.寫('角', b.號, '屬', a.號, '語序', '誰的')
            a.附 = True
            continue
        if not 中 and a.號.startswith(('人', '代')) and (a.頭 is not None) and (a.數 is None) and (a.方位 is None) and (a.號.startswith('人') and b.號.startswith(('容器', '家具', '穿戴')) and (b.方位 is not None) or (b.頭 is not None and _含(表['名字後面是住的地方'], b.頭.字))) and (b.數 is None) and b.塊[0].是('名', '顏色樣子') and (本.小句(a.起) == 本.小句(b.起)) and (not (本.看(a.起 - 1) is not None and 本.看(a.起 - 1).是('動') and (not (_含(表['名字後面是住的地方'], b.頭.字) and (_含(表['動作']['移動'], 本.看(a.起 - 1).字) or 本.看(a.起 - 1).是('介')))))):
            本.寫('角', b.號, '屬', a.號, '語序', '誰的')
            if a.介 is not None:
                b.介, a.介 = (a.介, None)
            a.附 = True
            continue
        if not 中 and (not getattr(b, '同', False)) and (a.頭 is not None) and (a.頭.是('人名') or (a.頭.是('代') and '單' in 表['代名詞'].get(a.頭.字, '').split() and ('東西' not in 表['代名詞'][a.頭.字]))) and (a.塊 == [a.頭]) and (b.塊 == [b.頭]) and _含(表['親屬'], b.頭.字) and a.號 and b.號 and (本.小句(a.起) == 本.小句(b.起)) and (not 頓號隔著(本, a, b)):
            本.寫('角', b.號, '屬', a.號, '語序', '誰的')
            if a.介 is not None:
                b.介, a.介 = (a.介, None)
            a.附 = True
            continue
        if not 中 and a.號.startswith('一群人') and (a.數 is None) and (b.介 is None) and b.號.startswith('人') and (b.塊[0] is b.頭) and b.頭.是('名') and (本.小句(a.起) == 本.小句(b.起)):
            本.寫('角', b.號, '屬', a.號, '語序', '誰的')
            b.介, a.介 = (a.介, None)
            a.附 = True
            continue
        if len(中) == 1 and 中[0].是('的') and a.號 and b.號 and (本.小句(a.起) == 本.小句(b.起)):
            誰 = next((x for x in 本.組 if a.號.startswith('時間') and a.數 is None and (x.迄 == a.起 - 1) and x.號.startswith(('人', '代')) and (x.數 is None) and (本.小句(x.起) == 本.小句(a.起))), None)
            if 誰 is not None and (not b.號.startswith('時間')):
                本.寫('角', b.號, '屬', 誰.號, '語序', '誰的')
                if 誰.介 is not None:
                    b.介, 誰.介 = (誰.介, None)
                誰.附 = True
            if a.號.startswith('錢') and _含(表['價錢這個詞'], b.塊[-1].字):
                b.附 = b.掛 = b.同 = True
                本.用(中[0])
                continue
            if a.頭 is a.量 is not None and a.數 is not None and (not a.號.startswith(('錢', '度量', '時間'))) and (not _含(表['價錢這個詞'], b.塊[-1].字)):
                本.寫('疑', a.號, '幾個的什麼，還分不出是總數還是一份', '誰的')
                a.附 = a.掛 = True
                本.用(中[0])
                continue
            if a.號.startswith('度量') and a.數 is not None:
                if any((x.迄 == a.起 - 1 and x.量 is not None and (x.頭 is x.量) and (getattr(x, '內組', None) is not a) for x in 本.組)):
                    本.寫('疑', a.號, '這樣東西多長多重，還分不出是總數還是一份', '誰的')
                    a.附 = a.掛 = True
                    本.用(中[0])
                    continue
                else:
                    本.寫('角', a.號, '內', b.號, '的', '裝的')
                b.附 = b.掛 = True
                本.用(中[0])
                continue
            if a.號.startswith('錢'):
                b.價 = a
                名 = next((p for p in 本.組 if p.迄 == a.起 - 1 and p.號 and (p.數 is None) and (p.介 is None) and (p.頭 is not None) and _含(表['價錢這個詞'], p.頭.字) and (本.小句(p.起) == 本.小句(a.起))), None)
                if 名 is not None:
                    a.價名組, 名.附, 名.掛 = (名, True, True)
                    本.用(名.頭)
            else:
                排 = _一排(本, 本.組.index(a)) if a.號.startswith('人') and (not b.號.startswith(('人', '代'))) else [a]
                if getattr(a, '同', False) and 本.組.index(a):
                    排 = _一排(本, 本.組.index(a) - 1)
                for x in reversed(排 if all((x.數 is None and x.介 is None for x in 排[:-1])) else [a]):
                    if x.介 is not None or not _含(表['只說哪個時候'], x.塊[-1].字):
                        本.寫('角', b.號, '屬', x.號, '語序', '誰的')
                    x.附 = True
                    if x is not 排[0] and 本.看(x.左 - 1).是('並列'):
                        本.用(本.看(x.左 - 1))
                if a.介 is not None:
                    b.介, a.介 = (a.介, None)
                b.左 = min(b.左, 排[0].左)
            a.附 = True
            本.用(中[0])
        elif not 中 and 本.小句(a.起) == 本.小句(b.起) and a.號.startswith('錢') and (a.數 is not None) and b.號.startswith('錢') and (b.數 is None) and (b.量 is None):
            b.附 = b.掛 = b.同 = True
            本.寫('修', a.號, b.頭.字, b.頭.位, '修飾')
        elif not 中 and 本.小句(a.起) == 本.小句(b.起) and a.號.startswith('錢') and b.號 and (b.數 is not None) and (b.起 == a.迄 + 1) and (not b.塊[0].是('數')):
            b.價, a.附 = (a, True)
        elif not 中 and 本.小句(a.起) == 本.小句(b.起) and a.號.startswith('錢') and (a.數 is not None) and (not a.數.是('問')) and b.號.startswith(('東西', '讀物')) and (b.起 == a.迄 + 1) and (b.數 is None) and (b.每 is None):
            b.價, a.附 = (a, True)

def _提到的(本, g, 角) -> tuple:
    用 = 表['怎麼提到']
    if g.數 is not None and g.數.是('問'):
        return ('問的', g.數)
    if g.指 is not None and _含(用['另外'], g.指.字) or g.餘 is not None:
        return ('另外', g.指 or g.餘)
    if g.每 is not None:
        return ('每一個', g.每)
    if g.第 is not None:
        return ('第幾個', g.第)
    if g.數 is not None and 中文數.值(g.數.字) == '0':
        return ('沒有', g.數)
    if g.指 is not None:
        return ('前面的', g.指)
    if g.數 is not None and _含(用['全部'], g.數.字):
        return ('前面的', g.數)
    if g.頭.是('人名'):
        return ('名字', g.頭)
    if any((x['號'] == g.號 and x['角色'] == '屬' for x in 角)):
        return ('誰的', g.頭)
    if g.數 is not None:
        前 = 本.看(g.左 - 1)
        說是 = 前 is not None and 前.是('動') and (_類們(前.字)[:1] == ['是']) and (中文數.值(g.數.字) == '1')
        return ('沒說' if 中文數.是分(g.數.字) else '說是什麼' if 說是 else '新的', g.數)
    return ('沒說', g.頭)

def 怎麼提到(本):
    角, 用 = (語.取欄(本.行, '角'), 表['怎麼提到'])
    詞們 = {d['號']: d for d in 語.取欄(本.行, '詞')}
    寫過 = set()
    for g in 本.組:
        for 號, 裡 in ((g.號, False), (getattr(g, '裡', None), True)):
            d = 詞們.get(號)
            if d is None or 號 in 寫過 or d['型別'] in ('時間', '度量', '錢'):
                continue
            寫過.add(號)
            怎, 憑 = ('沒說', g.裝) if 裡 or g.頭 is None else _提到的(本, g, 角)
            本.寫('提到', 號, 怎, 憑.字, 憑.位, '怎麼提到')
            值 = 中文數.值(g.數.字) if g.數 is not None and (not 裡) and (not g.數.是('問')) else None
            if 裡 or d['單複'] != '沒說':
                continue
            單 = '單' if g.每 is not None and g.數 is None or 值 == '1' or (g.數 is None and (g.第 is not None or (g.指 is not None and (g.量 is not None or _含(用['一個'], g.指.字)) and (not _含(用['好幾個'], g.指.字))))) else '多' if 值 is not None and str(值).isdigit() and (值 != '0') or (g.數 is not None and g.數.是('問')) or (g.指 is not None and _含(用['好幾個'], g.指.字)) else ''
            if 單:
                本.行[本.行.index(語.行('詞', *d.values()))] = 語.行('詞', *{**d, '單複': 單}.values())
