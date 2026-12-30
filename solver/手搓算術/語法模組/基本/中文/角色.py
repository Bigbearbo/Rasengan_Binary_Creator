# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 常識 import 中文數
from 基本.中文 import 詞庫
from 基本.中文.名詞 import _量種 as 量種, 上句的數
from 基本.中文.本子 import 動作, 組, _當介詞, 表, _含, 還沒發生的條件

def _角(本, d, 角, g, 依='語序', 誰='主動'):
    們 = getattr(g, '們', None)
    for x in 們 or [g]:
        本.寫('角', d.號, 角, x.號 if x is not None else '空', 依, 誰)
    if 們:
        g.同 = True
    d.有.add(角)
    if g is not None:
        g.掛 = True
        if 角 == '受' and getattr(g, '價', None) is not None and (not getattr(g, '寫過價', False)):
            g.寫過價 = True
            _價錢(本, d, g)

def _價錢(本, d, g):
    買賣 = d.類 in ('用錢換進來', '用錢換出去')
    幾樣 = sum((getattr(x, '價', None) is not None and 本.小句(x.起) == 本.小句(g.起) for x in 本.組))
    if 買賣 and (幾樣 > 1 or '價' in d.有):
        本.寫('角', g.號, '價', g.價.號, '語序', '誰的')
        if g.數 is not None and 中文數.值(g.數.字) != '1':
            本.寫('角', g.價.號, '每', g.號, '語序', '每一份')
    elif 買賣:
        _角(本, d, '價', g.價)
        if g.數 is not None and 中文數.值(g.數.字) != '1':
            本.寫('角', g.價.號, '每', g.號, '語序', '每一份')
    else:
        本.寫('角', g.價.號, '每', g.號, '語序', '每一份')

def _下一句動(本, g):
    這 = 本.小句(g.起)
    if any((本.小句(int(x.k + 0.5)) == 這 for x in 本.動)):
        return None
    return next((x for x in sorted(本.動, key=lambda x: x.k) if 本.小句(int(x.k + 0.5)) == 這 + 1), None)

def _最近動(本, g, 向後=True):
    同 = [d for d in 本.動 if 本.小句(int(d.k) if d.塊 is not None else d.量組.起) == 本.小句(g.起)]
    if (子 := getattr(g, '屬句', None)) is not None:
        return 子
    同 = [d for d in 同 if d.形容 is None or (同.index(d) and 同[同.index(d) - 1].k < g.起 < d.k)] or 同
    後 = [d for d in 同 if d.k > g.起]
    前 = [d for d in 同 if d.k < g.起]
    return 後[0] if 後 and 向後 else 前[-1] if 前 else 後[0] if 後 else None

def 關係子句(本):
    for d in 本.動:
        if d.塊 is None:
            continue
        那 = next((g for g in 本.組 if hasattr(g, '後說的') and g.迄 < d.k < g.後說的.k and (not any((x.塊 is not None and d.k < x.k < g.後說的.k for x in 本.動)))), None)
        if 那 is not None:
            d.形容, 那.被形容, d.裡 = (那, d, [])
            本.寫('連', d.號, '形容', 那.號, '', '關係子句')
            本.用(那.後說的)
            continue
        前 = 本.看(d.塊.k - 1)
        剩的 = next((g for g in 本.組 if g.起 == d.塊.k + 1 and g.號 and (g.數 is None) and (g.每 is None) and (g.頭 is not None) and g.頭.是('名')), None) if d.塊.是('剩') and 前 is not None and (本.小句(前.k) == 本.小句(d.塊.k)) and 前.是('動', '方向', '做完', '介') and (not 前.是('只數動作', '連詞')) else None
        if 剩的 is not None:
            d.形容, 剩的.被形容, d.裡 = (剩的, d, [])
            if 前.是('介') and 剩的.介 is None:
                剩的.介 = 前
            本.寫('連', d.號, '形容', 剩的.號, '', '關係子句')
            continue
        for g in 本.組:
            的 = 本.看(g.起 if getattr(g, '省', False) else g.起 - 1)
            if g.號 and 的 is not None and 的.是('的') and (本.小句(g.起) == 本.小句(的.k)) and (的.k not in 本.用過) and (的.k > d.k) and (本.小句(的.k) == 本.小句(d.塊.k)) and (not any((x.塊 is not None and d.k < x.k < 的.k for x in 本.動))) and (not getattr(g, '被形容', None)) and (not any(((x.迄 == 的.k - 1 or (x.迄 == 的.k - 2 and x.方位 is not None)) and getattr(x, '附', False) for x in 本.組))):
                d.形容 = g
                g.被形容 = d
                去 = next((x for x in 本.動 if x.塊 is not None and x.塊.k == d.塊.k - 1 and (x.形容 is None) and _含(表['去做一件事的去'], x.塊.字)), None)
                首 = 去 or d
                前組 = [x for x in 本.組 if x.迄 < 首.k and 本.小句(x.起) == 本.小句(d.塊.k) and (not any((y.k > x.起 and y.k < 首.k for y in 本.動)))]
                緊 = 本.看(首.塊.k - 1)
                if g.介 is None and 緊 is not None and 緊.是('介') and (not 緊.是('動', '並列') or _含(表['介詞']['被'], 緊.字) or (_含(表['介詞']['給'], 緊.字) and any((y.塊 is not None and y.k < 緊.k and (y.塊 is not 緊) and (本.小句(y.塊.k) == 本.小句(緊.k)) for y in 本.動)))) and (緊.k not in 本.用過) and (本.小句(緊.k) == 本.小句(d.塊.k)):
                    g.介 = 緊
                    前組 = [x for x in 前組 if x.起 > 緊.k]
                比的 = next((x for x in 前組 if x.介 is not None and _含(表['介詞']['比'], x.介.字)), None) if g.介 is None else None
                if 比的 is not None:
                    g.介, 比的.介 = (比的.介, None)
                    前組 = [x for x in 前組 if x.起 >= 比的.起 and (not x.號.startswith('時間'))]
                d.裡 = [x for x in 前組 if not x.號.startswith('時間') and (not getattr(x, '同', False)) and (x.介 is None or (x.介.是('動', '並列') and (not (x.介.是('動') and _當介詞(本, x.介)))))][-1:] if 前組 else []
                if not d.裡 and 前組 and (前組[-1].介 is not None) and _含(表['介詞']['受'], 前組[-1].介.字):
                    d.裡, g.介, 前組[-1].介 = ([前組[-1]], 前組[-1].介, None)
                while d.裡 and (i := 本.組.index(d.裡[0])) and (本.看(d.裡[0].起 - 1) is not None) and 本.看(d.裡[0].起 - 1).是('並列') and (本.組[i - 1].迄 == d.裡[0].起 - 2):
                    d.裡.insert(0, 本.組[i - 1])
                    本.用(本.看(d.裡[1].起 - 1))
                    d.裡[1].介 = None
                d.裡 += [x for x in 本.組 if d.k < x.起 < 的.k]
                for x in d.裡 + [x for x in 前組 if x.號.startswith('時間') and (not d.裡 or x.起 > d.裡[0].起)]:
                    x.屬句 = d
                本.寫('連', d.號, '形容', g.號, '', '關係子句')
                if 去 is not None:
                    去.形容, 去.裡 = (g, d.裡)
                    本.寫('連', 去.號, '形容', g.號, '', '關係子句')
                本.用(的)
                break

def 每個多少錢(本):
    for a, b in zip(本.組, 本.組[1:]):
        if a.介 is not None and _含(表['介詞']['價'], a.介.字) and (a.每 is not None) and b.號.startswith('錢') and (b.起 == a.迄 + 1) and a.號:
            同 = [x for x in 本.組 if x.號 and x is not a and (x.每 is None) and (x.數 is not None) and (x.量 is not None) and (a.量 is not None) and (x.量.字 == a.量.字)]
            本.寫('角', b.號, '每', 同[0].號 if a.頭 is a.量 and len(同) == 1 else a.號, '語序', '每一份')
            b.介, a.介, a.掛, a.附 = (a.介, None, True, True)
            a.同 = a.頭 is a.量 and len(同) == 1
            尾 = next((g for g in 本.組 if g.起 == b.迄 + 2 and 本.看(b.迄 + 1).是('的') and _含(表['價錢這個詞'], g.塊[-1].字)), None)
            if 尾 is not None:
                本.用(本.看(b.迄 + 1))
                尾.附 = 尾.掛 = True

def 介詞角(本):
    for g in 本.組:
        t = g.介
        if t is None or not g.號 or (t.是('動') and (not _當介詞(本, t))):
            continue
        種 = '離' if t.是('離') else next((k for k, v in 表['介詞'].items() if _含(v, t.字)), None)
        貼 = 本.看(t.k - 1)
        d = _最近動(本, g, 向後=not (貼 is not None and 貼.是('動', '方向', '做完') and (本.小句(貼.k) == 本.小句(t.k))))
        if 種 == '給' and (not (貼 is not None and 貼.是('動', '方向', '做完'))) and ((早 := next((x for x in reversed(本.動) if x.塊 is not None and x.k < t.k and (本.小句(x.塊.k) == 本.小句(t.k)) and _含(表['先給的'], x.類) and (x.形容 is None)), None)) is not None) and (d is not 早):
            if d is not None and d.k > g.起 and (d.k == g.迄 + 1) and ('主' not in d.有) and (not _含(表['收錢的人'], g.頭.字 if g.頭 is not None else '')):
                _角(本, d, '主', g, '給誰做', '介詞角')
            d = 早
        if 種 is None or d is None:
            continue
        if 種 == '跟' and t.是('並列') and (g.數 is not None) and ((前組 := next((x for x in 本.組 if x.迄 == t.k - 1), None)) is not None) and (前組.數 is not None):
            g.並, g.介 = (前組, None)
            本.用(t)
            continue
        if 種 == '跟':
            前 = next((x for x in 本.組 if x.迄 == t.k - 1), None)
            if 前 is not None and t.是('並列') and (d.類 not in ('拿到', '用錢換進來') or getattr(g, '每個都', None) is not None):
                g.並 = 前
                本.用(t)
                continue
        if 種 == '在' and g.號.startswith('時間'):
            本.用(t)
            _角(本, d, '時', g, _前還是後(本, g) or '介詞', '什麼時候')
            continue
        角 = {'受': '受', '被': '主', '從': '從', '在': '處', '給': '到', '跟': '從', '比': '比', '到': '到', '價': '價', '為': '為'}.get(種)
        本.用(t)
        if 角 is None:
            _角(本, d, '從', g, '離', '介詞角')
            if (量 := getattr(d, '量組', None)) is not None:
                _角(本, d, '量', 量, f'字{t.k + 1}', '量多少')
                本.寫('角', d.號, '樣', f'字{t.k + 1}', t.字, '量多少')
            continue
        if 種 == '到' and g.號.startswith('時間') and (not any((x.起 == g.迄 + 1 and x.號.startswith('時間') for x in 本.組))):
            本.寫('疑', g.號, '到什麼時候', '介詞角')
        if 種 == '跟' and d.類 in ('拿到', '用錢換進來') and t.是('並列') and (not (d.塊 is not None and _含(表['跟人一定是從那裡'], d.塊.字))):
            本.寫('疑', g.號, '也可能是一起', '介詞角')
        if 種 == '給' and _含(表['平分'], d.塊.字 if d.塊 is not None else ''):
            if (每 := getattr(g, '每個都', None)) is not None and (not any((x.k > 每.k and 本.小句(int(x.k + 0.5)) == 本.小句(每.k) for x in 本.動))):
                d.類 = '交出去'
            elif g.數 is not None or any((_含(表['平均的字'], x.字) for x in 本.塊[:d.塊.k])):
                d.平分給 = True
            else:
                d.類 = '交出去'
        _角(本, d, 角, g, '介詞', '介詞角')
        d.被 = getattr(d, '被', False) or 種 == '被'
        if 種 == '給' and 貼 is not None and 貼.是('動', '方向', '做完') and ((下 := next((x for x in 本.動 if x.k == g.迄 + 1 and 本.小句(int(x.k + 0.5)) == 本.小句(g.起)), None)) is not None) and (下 is not d) and (下.形容 is None) and (not _含(表['收錢的人'], g.頭.字 if g.頭 is not None else '')):
            _角(本, 下, '主', g, '給誰做', '介詞角')

def 比多少(本):
    for t in 本.塊:
        if not t.是('多少', '性質') or t.k in 本.用過:
            continue
        g = next((x for x in 本.組 if x.起 in (t.k + 1, t.k + 2) and x.數 is not None and x.號 and all((y.是('做完') for y in 本.塊[t.k + 1:x.起])) and (本.小句(x.起) == 本.小句(t.k))), None)
        if g is None:
            continue
        本.用(t, *本.塊[t.k + 1:g.起])
        if t.是('多少'):
            本.寫('修', g.號, t.字, t.位, '跟誰比')
            continue
        d = _最近動(本, g, 向後=False)
        if d is None:
            continue
        if any((y.是('做完') for y in 本.塊[t.k + 1:g.起])):
            本.寫('疑', d.號, '變了多少，不是現在多少', '量多少')
            g.不收 = True
            continue
        _角(本, d, '量', g, f'字{t.k + 1}', '量多少')
        本.寫('角', d.號, '樣', f'字{t.k + 1}', t.字, '量多少')

def 幾次(本):
    for g in 本.組:
        if getattr(g, '每次', False):
            d = _最近動(本, g)
            if d is not None:
                _角(本, d, '每', g, '語序', '每一份')
        if getattr(g, '次', False):
            前 = [d for d in 本.動 if d.塊 is not None and d.k < g.起 and (本.小句(d.塊.k) == 本.小句(g.起))]
            if 前:
                _角(本, 前[-1], '次', g, '語序', '幾次')
            else:
                本.寫('疑', g.號, '幾次說的是哪個動作', '幾次')
                g.不收 = True

def _前還是後(本, g) -> str:
    if g.數 is None or g.每 is not None or (not g.號.startswith('時間')) or (g.頭 is None) or _含(表['幾歲的字'], g.頭.字):
        return ''
    後 = 本.看(g.迄 + 1)
    if 後 is not None and 本.小句(後.k) == 本.小句(g.起) and (後.是('連詞') and any((_含(表['連詞'][k], 後.字) for k in ('早於', '晚於'))) or _含(表['過後'], 後.字)):
        本.用(後)
        過 = 本.看(g.起 - 1)
        if 過 is not None and 本.小句(過.k) == 本.小句(g.起) and _含(表['過了多久'], 過.字) and (not (本.看(過.k - 1) is not None and 本.小句(過.k - 1) == 本.小句(過.k) and 本.看(過.k - 1).是('動'))):
            本.用(過)
        return 後.字
    k = g.起 - 1
    了 = 本.看(k)
    if 了 is not None and 了.是('做完') and (not _含(表['過了多久'], 了.字)):
        k -= 1
    過 = 本.看(k)
    if 過 is None or 本.小句(k) != 本.小句(g.起) or (not _含(表['過了多久'], 過.字)) or (本.看(k - 1) is not None and 本.小句(k - 1) == 本.小句(k) and 本.看(k - 1).是('動')):
        return ''
    本.用(過, 了)
    再 = 本.看(k - 1)
    if 再 is not None and 再.是('只數動作') and (本.小句(k - 1) == 本.小句(k)):
        本.用(再)
    return 過.字

def _說的是時間(本, d, g) -> bool:
    if d.塊 is None or not g.號.startswith('時間') or g.迄 != d.塊.k - 1:
        return False
    邊 = [x for x in 本.組 if 本.小句(x.起) == 本.小句(d.塊.k) and x is not g]
    後 = [x for x in 邊 if x.起 > d.塊.k]
    if not 後 or 後[0].起 != d.塊.k + 1 or any((not x.號.startswith('時間') for x in 後)):
        return False
    if _含(表['就是有'], d.塊.字):
        return not [x for x in 邊 if x.起 < g.起] and g.量 is not None or (g.每 is not None and len(邊) == 1)
    前 = 本.看(g.起 - 1)
    return d.類 == '是' and 前 is not None and 前.是('的')

def 什麼時候(本):
    for 起, 止 in 本.一段:
        d = next((x for x in sorted(本.動, key=lambda x: x.k) if x.k > 止[-1].迄 and x.形容 is None and (本.小句(int(x.k + 0.5)) <= 本.小句(止[-1].迄) + 1)), None) or next((x for x in reversed(本.動) if x.k < 起[0].起 and x.形容 is None and (本.小句(int(x.k + 0.5)) == 本.小句(起[0].起))), None)
        if d is None:
            本.寫('疑', 起[0].號, '這段時間說的是哪件事', '什麼時候')
            continue
        for 角, 們 in (('從', 起), ('到', 止)):
            for g in 們:
                _角(本, d, 角, g, '一段時間', '什麼時候')
    for g in 本.組:
        if not g.號.startswith('時間') or getattr(g, '掛', False) or (g.介 is not None and (not g.介.是('動'))):
            continue
        if getattr(g, '附', False) and any((x.起 == g.迄 + 2 and x.介 is not None and _含(表['介詞']['比'], x.介.字) for x in 本.組)):
            continue
        if any((hasattr(x, '倍') and x.起 == g.迄 + 2 and 本.看(g.迄 + 1).是('的') for x in 本.組)):
            continue
        d = next((x for x in 本.動 if getattr(x, '量組', None) is g), None) or _最近動(本, g) or _下一句動(本, g)
        if d is None:
            continue
        if _說的是時間(本, d, g):
            _角(本, d, '主', g, '語序', '什麼時候')
            d.有.add('主')
            continue
        if d.塊 is not None and _含(表['就是有'], d.塊.字) and (g.起 == d.塊.k + 1) and any((_說的是時間(本, d, x) for x in 本.組)):
            _角(本, d, '受', g, '語序', '什麼時候')
            continue
        if (向 := _前還是後(本, g)):
            _角(本, d, '時', g, 向, '什麼時候')
            continue
        if g.每 is None and (g.第 is not None or (g.數 is not None and g.頭 is not None and _含(表['說第幾的'], g.頭.字))):
            頭 = g.起
            while (上 := next((x for x in 本.組 if x.迄 == 頭 - 1 and x.號.startswith('時間') and (x.每 is None)), None)) is not None:
                頭 = 上.起
            前 = 本.看(頭 - 1)
            if 頭 != g.起 and 前 is not None and _含(表['介詞']['從'], 前.字):
                _角(本, d, '從', g, '語序', '什麼時候')
                continue
            截 = next((x for x in 本.動 if x.塊 is not None and x.k < g.起 and (本.小句(x.塊.k) == 本.小句(g.起))), None) if 前 is not None and _含(表['介詞']['到'], 前.字) and (not 前.是('名')) else None
            if 截 is not None:
                _角(本, 截, '到', g, '語序', '什麼時候')
                本.用(前)
                continue
            讀到 = next((x for x in 本.動 if x.塊 is not None and x.塊.k == 頭 - 1 and (len(x.塊.字) > 1) and _含(表['介詞']['到'], x.塊.字[-1])), None)
            if 讀到 is not None:
                _角(本, 讀到, '到', g, '語序', '什麼時候')
                continue
            if d.塊 is not None and d.類 == '是' and _含(表['是…的'], d.塊.字) and (g.起 > d.k):
                _角(本, d, '受', g, '語序', '什麼時候')
                continue
            if not (d.塊 is None and d.量組 is g):
                _角(本, d, '時', g, '語序', '什麼時候')
                continue
        if g.每 is None and g.數 is not None and ((貼 := next((x for x in sorted(本.動, key=lambda x: -x.k) if x.塊 is not None and x.k < g.起 and all((y.是('做完', '方向') for y in 本.塊[x.塊.k + 1:g.起]))), None)) is not None):
            _角(本, 貼, '久', g, '語序', '多久')
            continue
        if g.每 is not None:
            _角(本, d, '每', g, '語序', '每一份')
        elif d.塊 is not None and d.類 == '是' and _含(表['是…的'], d.塊.字) and (g.起 > d.k) and _含(表['幾歲的字'], g.頭.字):
            _角(本, d, '量', g, f'字{g.量.k + 1}', '量多少')
            本.寫('角', d.號, '樣', f'字{g.量.k + 1}', g.量.字, '量多少')
        elif d.塊 is None and d.量組 is g and (g.量 is not None):
            _角(本, d, '量', g, f'字{g.量.k + 1}', '量多少')
            本.寫('角', d.號, '樣', f'字{g.量.k + 1}', g.量.字, '量多少')
        elif g.數 is None:
            _角(本, d, '時', g, '語序', '什麼時候')
        elif d.塊 is not None and (g.起 > d.k or (g.第 is None and g.量 is not None and any((x.每 is not None and x is not g and (x.頭 is not None) and (x.頭.字 == g.頭.字) and (本.小句(x.起) == 本.小句(g.起)) for x in 本.組)))):
            _角(本, d, '久', g, '語序', '多久')
        else:
            _角(本, d, '時', g, '語序', '什麼時候')
    for t in 本.塊:
        if t.是('連著') and t.k not in 本.用過:
            d = next((d for d in 本.動 if d.k > t.k), None)
            if d is not None:
                本.寫('角', d.號, '時', f'字{t.k + 1}', '語序', '什麼時候')
                本.用(t)

def _進去(本, d):
    t = 本.看(d.塊.k + 1)
    黏 = len(d.塊.字) > 1 and _含(表['進到哪裡'], d.塊.字[-1])
    return 黏 or (t is not None and _含(表['進到哪裡'], t.字)) or any((x['號'] == d.號 and _含(表['進貨'], x['修']) for x in 語.取欄(本.行, '修')))

def _空組(本, d):
    心 = d.塊.k if d.塊 is not None else d.量組.起
    可 = [g for g in 本.組 if g.號 and (not getattr(g, '不收', False)) and (本.小句(g.起) == 本.小句(int(心))) and (not getattr(g, '掛', False)) and (not getattr(g, '附', False))]
    if d.形容 is not None:
        裡 = [g for g in getattr(d, '裡', []) if g in 可]
        return ([g for g in 裡 if g.起 < d.k], [g for g in 裡 if g.起 > d.k])
    可 = [g for g in 可 if getattr(g, '屬句', None) is None and (not (getattr(g, '被形容', None) is not None and g.被形容.k == d.k + 1 and (d.類 == '移動')))]
    前界 = max((x.k for x in 本.動 if x.形容 is None and x.k < d.k and (本.小句(int(x.k + 0.5)) == 本.小句(int(心)))), default=-1)
    後界 = min((x.k for x in 本.動 if x.形容 is None and x.k > d.k and (本.小句(int(x.k + 0.5)) == 本.小句(int(心)))), default=1000000000.0)
    界 = [t.k for t in 本.塊 if t.是('連詞') and t.k in 本.用過 and (not any((g.方位 is t for g in 本.組)))]
    同邊 = lambda g: not any((min(g.起, d.k) < k < max(g.起, d.k) for k in 界))
    return ([g for g in 可 if 前界 < g.起 < d.k and (同邊(g) or 前界 < 0)], [g for g in 可 if d.k < g.起 < 後界 and 同邊(g)])

def _那裡有(本, d):
    本.寫('當', d.號, 'have', '那裡有', '那裡有')
    d.寫類 = '是'

def 一樣多(本):
    for t in 本.塊:
        if not t.是('一樣') or t.k in 本.用過:
            continue
        後, 句 = ([x for x in 本.塊[t.k + 1:] if 本.小句(x.k) == 本.小句(t.k)], 本.小句(t.k))
        前 = [g for g in 本.組 if g.號 and 本.小句(g.起) == 句 and (g.迄 < t.k)]
        邊 = [g for g in 前 if not getattr(g, '附', False) and (not g.號.startswith('時間'))]
        連 = next((x for x in 本.塊[邊[0].迄 + 1:邊[1].起] if x.是('並列')), None) if len(邊) == 2 else None
        空的 = [x for x in 本.塊[:t.k] if 本.小句(x.k) == 句 and (not any((x in g.塊 for g in 本.組))) and (not x.是('的', '語助', '並列', '時間詞'))]
        講 = [x for x in 空的 if _含(表['說的是有幾個'], x.字)]
        空的 = [x for x in 空的 if x not in 講]
        if len(後) > 1 or (後 and (not 後[0].是('多少', '性質', '顏色樣子'))) or 空的 or (not 邊) or (邊[-1].迄 != t.k - 1) or any((g.每 is not None for g in 前)) or (len(邊) > 2) or (not (連 is not None or (len(邊) == 1 and _不只一個(本, 邊[0])))):
            continue
        d = 動作(None, t.位, '是', 本.新號('動'))
        d.k, d.量組, d.講完, d.整句 = (t.k - 0.5, 邊[-1], True, True)
        本.寫('動', d.號, '', '', '發生', '沒說', t.位, '一樣多')
        for g, 角 in zip(邊, ('主', '比')):
            _角(本, d, 角, g, '語序', '一樣多')
        本.寫('角', d.號, '樣', f'字{t.k + 1}', t.字, '一樣多')
        for x in 講 + 後:
            本.寫('修', d.號, x.字, x.位, '修飾')
        本.用(t, 連, *講, *後)
        邊[-1].介 = None
        本.動.append(d)

def 每份一樣多(本):
    for t in 本.塊:
        多 = 本.看(t.k + 1)
        if not t.是('一樣') or t.k in 本.用過:
            continue
        光 = 多 is None or 本.小句(多.k) != 本.小句(t.k)
        if not 光 and (not 多.是('多少')):
            continue
        都 = 本.看(t.k - 1) if t.k and 本.看(t.k - 1).字 == '都' and (本.小句(t.k - 1) == 本.小句(t.k)) else None
        頭 = t.k - (都 is not None)
        後 = None if 光 else 本.看(t.k + 2)
        多 = None if 光 else 多
        前 = [g for g in 本.組 if g.號 and 本.小句(g.起) == 本.小句(t.k) and (g.迄 < t.k)]
        每 = next((g for g in 前 if g.每 is not None and g.數 is None), None)
        if 每 is None or (後 is not None and 本.小句(後.k) == 本.小句(t.k) and (not 後.是('語助'))):
            continue
        d = next((x for x in 本.動 if x.塊 is not None and 本.小句(x.塊.k) == 本.小句(t.k) and (x.塊.k < 頭) and all((y.是('方向', '做完', '的') for y in 本.塊[x.塊.k + 1:頭]))), None)
        if d is not None and 光:
            continue
        if d is not None:
            本.寫('修', d.號, t.字 + 多.字, t.位, '修飾')
            本.用(t, 多, 都, *(y for y in 本.塊[d.塊.k + 1:頭] if y.是('的')))
            continue
        if 前[-1].迄 != 頭 - 1 or (光 and (not (前[-1].頭 is not None and _含(表['自己就是有多少'], 前[-1].頭.字)))):
            continue
        d = 動作(None, t.位, '是', 本.新號('動'))
        d.k, d.量組, d.講完, d.整句 = (t.k - 0.5, 前[-1], True, True)
        本.寫('動', d.號, '', '', '發生', '沒說', t.位, '每份一樣多')
        _角(本, d, '主', 前[-1], '語序', '每份一樣多')
        本.寫('角', d.號, '樣', f'字{t.k + 1}', t.字, '每份一樣多')
        if 多 is not None:
            本.寫('修', d.號, 多.字, 多.位, '修飾')
        本.用(t, 多)
        本.用(都)
        本.動.append(d)

def 很怎麼樣(本):
    for t in 本.塊:
        if not t.是('怎麼樣') or t.k in 本.用過:
            continue
        k = t.k - 1
        while 本.看(k) is not None and 本.看(k).是('只數動作') and (本.小句(k) == 本.小句(t.k)):
            k -= 1
        g = next((x for x in 本.組 if x.號 and k in (x.迄, x.方位.k if x.方位 is not None else x.迄) and (本.小句(x.起) == 本.小句(t.k)) and (not x.號.startswith('時間'))), None)
        if g is None and 本.看(k) is not None and (本.小句(k) == 本.小句(t.k)) and (not 本.看(k).是('動', '連詞', '語助', '連著', '時間詞')):
            continue
        d = 動作(None, t.位, '是', 本.新號('動'))
        d.k, d.量組, d.講完, d.整句 = (t.k - 0.5, 組([t]), True, True)
        d.量組.左 = t.k
        本.寫('動', d.號, '', '', '發生', '沒說', t.位, '很怎麼樣')
        _角(本, d, '主', g, '語序', '很怎麼樣')
        本.寫('角', d.號, '樣', f'字{t.k + 1}', t.字, '很怎麼樣')
        if g is not None:
            本.用(g.方位)
        本.用(t)
        本.動.append(d)

def _不只一個(本, g) -> bool:
    角 = 語.取欄(本.行, '角')
    主人 = [x['誰'] for x in 角 if x['號'] == g.號 and x['角色'] == '屬']
    人們 = [g] + [x for x in 本.組 if x.號 in 主人 or any((y['號'] == g.號 and y['角色'] == '處' and (y['誰'] == x.號) for y in 角))]
    for d in 本.動:
        if d.形容 is g:
            主 = [x['誰'] for x in 角 if x['號'] == d.號 and x['角色'] == '主']
            主人 += [x for x in 主 if len(主) > 1]
            人們 += [x for x in 本.組 if x.號 in 主]
    return len(主人) > 1 or any((x.數 is not None and (not x.數.是('問')) and (中文數.值(x.數.字) == '2') or (x.頭 is not None and x.頭.字[-1:] in 表['不只一個人的字尾'].split()) for x in 人們))

def 相差(本):
    for t in 本.塊:
        if not t.是('相差') or t.k in 本.用過:
            continue
        d = next((d for d in 本.動 if d.塊 is None and d.k > t.k and (本.小句(int(d.k + 0.5)) == 本.小句(t.k))), None)
        if d is None:
            continue
        主們 = [x['誰'] for x in 語.取欄(本.行, '角') if x['號'] == d.號 and x['角色'] == '主']
        if len(主們) == 2 or (len(主們) == 1 and any((g.號 == 主們[0] and _不只一個(本, g) for g in 本.組))):
            本.寫('角', d.號, '樣', f'字{t.k + 1}', t.字, '相差')
        else:
            本.寫('疑', d.號, '跟誰差這麼多', '相差')
        本.用(t)
        if 本.看(t.k + 1) is not None and 本.看(t.k + 1).是('做完'):
            本.用(本.看(t.k + 1))

def 除外(本):
    for t, 排 in 本.除外:
        後 = [x for x in 本.塊[排[-1].迄 + 1:] if 本.小句(x.k) - 本.小句(排[-1].迄) <= 1]
        都 = next((x for x in 後 if x.字 in 表['整群都'].split()), None)
        種 = lambda g: '人' if g.號.startswith(('人', '一群人')) else g.號.rstrip('0123456789')
        可 = [g for g in 本.組 if g.號 and (not hasattr(g, '除')) and (not getattr(g, '附', False)) and (種(g) == 種(排[0]) or ('代' in (種(g), 種(排[0])) and '人' not in (種(g), 種(排[0]))))]
        群 = [g for g in 可 if g.每 is not None and 後 and (後[0].k <= g.起 <= 後[-1].k)] or (都 is not None and ([g for g in 可 if 後[0].k <= g.起 < 都.k][-1:] or [g for g in 可 if g.迄 == t.k - 1]))
        if 群:
            for g in 排:
                本.寫('角', 群[0].號, '除外', g.號, t.字, '除外')
        else:
            本.寫('疑', 排[0].號, '除了是扣掉還是加上', '除外')
        本.用(t)

def 是什麼樣(本):
    for d in 本.動:
        t = 本.看(d.塊.k + 1) if d.塊 is not None else None
        if d.類 == '是' and t is not None and t.是('顏色樣子') and (t.k not in 本.用過):
            本.寫('角', d.號, '樣', f'字{t.k + 1}', '語序', '是什麼樣')
            本.用(t, 本.看(t.k + 1) if 本.看(t.k + 1) is not None and 本.看(t.k + 1).是('的') else None)

def 是誰做的(本):
    for 是 in 本.動:
        if 是.塊 is None or not _含(表['是…的'], 是.塊.字):
            continue
        尾 = [t for t in 本.塊 if 本.小句(t.k) == 本.小句(是.塊.k)][-1]
        東西 = next((x for x in reversed(本.組) if x.號 and x.迄 < 是.塊.k and (本.小句(x.起) == 本.小句(是.塊.k))), None)
        if not 尾.是('的') or 尾.k in 本.用過 or 東西 is None:
            continue
        中 = [x for x in 本.組 if x.號 and 是.塊.k < x.起 < 尾.k and (not x.號.startswith('時間'))]
        做 = [x for x in 本.動 if 是.k < x.k < 尾.k]
        if not 做 and 中 and all((x.號.startswith(('人', '代')) and x.數 is None for x in 中)) and (中[-1].迄 == 尾.k - 1) and all((本.看(x.起 - 1).是('並列') for x in 中[1:])):
            for x in 中:
                本.寫('角', 東西.號, '屬', x.號, '是…的', '是誰做的')
                x.附 = x.掛 = True
                if x is not 中[0]:
                    本.用(本.看(x.起 - 1))
            本.用(尾)
        介的 = [x for x in 中 if x.介 is not None and x.介.k in 本.用過 and (not any((x.介 is d.塊 for d in 做)))]
        給的 = [x for x in 中 if x not in 介的 and 做 and (x.起 == 做[0].k + 1) and (做[0].類 == '交出去') and x.號.startswith(('人', '代')) and (x.數 is None)][:1]
        中 = [x for x in 中 if x not in 介的 and x not in 給的]
        if len(做) == 1 and 做[0].塊 is not None and (len(中) <= 1) and all((x.迄 < 做[0].k and x.介 is None for x in 中)) and all((t.是('方向') or any((x.介 is t or x.起 <= t.k <= x.迄 for x in 介的 + 給的)) for t in 本.塊[做[0].塊.k + 1:尾.k])):
            自己 = 做[0].類 == '移動' and (not 中)
            if not 自己 and 東西.號.startswith('人'):
                continue
            _角(本, 做[0], '主', 東西 if 自己 else 中[0] if 中 else None, '是…的', '是誰做的')
            for x in 給的:
                _角(本, 做[0], '到', x, '是…的', '是誰做的')
            if not 自己:
                _角(本, 做[0], '受', 東西, '是…的', '是誰做的')
            _角(本, 是, '主', 東西, '是…的', '是誰做的')
            東西.掛 = False
            做[0].講完 = 是.講完 = True
            本.用(尾)

def 打算的(本):
    for t in 本.塊:
        if _含(表['也是動作'], t.字) and (not (t.字 == '開始' and (t.k in 本.用過 or not 本.看(t.k + 1).是('動')))) and ((d := next((d for d in 本.動 if d.k > t.k and 本.小句(int(d.k + 0.5)) == 本.小句(t.k)), None)) is not None):
            號 = 本.新號('動')
            本.寫('動', 號, t.字, t.字, '沒說', '沒說', t.位, '打算的')
            本.寫('類', 號, '做', '對照表', '打算的')
            for x in 語.取欄(本.行, '角'):
                if x['號'] == d.號 and x['角色'] == '主':
                    本.寫('角', 號, '主', x['誰'], '跟後面的動作同一個', '打算的')

def 變成幾份(本):
    for t in 本.塊:
        d = next((d for d in 本.動 if d.塊 is not None and d.k == t.k - 1), None)
        g = next((g for g in 本.組 if g.起 == t.k + 1 and g.號), None)
        if t.字 != 表['成'] or d is None or g is None or (本.小句(t.k) != 本.小句(g.起)):
            continue
        種 = 量種(g.量.字) if g.量 is not None else ''
        光數 = g.頭 is g.量 is not None and g.裝 is None
        源 = next((x for x in reversed(本.組) if x.號 and x.迄 < d.k and (本.小句(x.起) == 本.小句(t.k)) and (x.方位 is None) and (x.介 is None or _含(表['介詞']['受'], x.介.字)) and (not x.號.startswith(('人', '時間', '一群人', '地方', '錢')))), None)
        成段 = g.量 is not None and _含(表['一部分的量詞']['東西'], g.量.字) and _含(表['平分'], d.塊.字)
        if g.數 is not None and (成段 or _含(表['切小'], d.塊.字)) and (光數 and 種 in ('數東西', '組') or (源 is not None and (not 光數) and (源.頭.字 == g.頭.字))):
            if 源 is None:
                d.類 = '做'
                _角(本, d, '處', g, '語序', '變成幾份')
                本.用(t)
                continue
            if 源.號.startswith('度量') and 源.數 is not None and (中文數.值(g.數.字) == '1'):
                d.類 = '做'
                _角(本, d, '處', g, '語序', '變成幾份')
                本.用(t)
                continue
            本.寫('角', 源.號, '帶', g.號, f'字{t.k + 1}', '變成幾份')
            if 源.數 is not None and 中文數.值(源.數.字) != '1' and (not any((x.是('各') and 本.小句(x.k) == 本.小句(t.k) for x in 本.塊))):
                本.寫('疑', 源.號, '切成的是一共幾個，還是每一個都切成幾個', '變成幾份')
            d.類, g.附, g.掛, 源.被變成 = ('做', True, True, True)
            本.用(t)
        elif g.數 is not None and _含(表['變成幾份'], d.塊.字) and (光數 or not _含(表['做成別的'], d.塊.字)):
            d.類 = '做' if d.類 == '不明' else d.類
            份 = next((h for h in 本.組 if h.號 and h.起 == g.迄 + 1 and (h.每 is None) and (本.小句(h.起) == 本.小句(g.起)) and (h.數 is not None) and (中文數.值(h.數.字) == '1') and (h.頭 is h.量 is not None)), None) if 光數 or g.頭 is g.量 or g.號.startswith('人') else None
            if 份 is not None:
                _角(本, d, '每', g, '語序', '每一份')
                g = 份
            自己 = next((h for h in 本.組 if h.迄 == d.k - 1 and h.號.startswith(('人', '一群人', '代')) and (h.每 is None) and (h.介 is None) and (h.方位 is None)), None) if _含(表['人自己會排'], d.塊.字) else None
            if 自己 is not None and '受' not in d.有:
                _角(本, d, '受', 自己, '語序', '變成幾份')
                _角(本, d, '主', None)
            _角(本, d, '處', g, '語序', '變成幾份')
            本.用(t)
        elif not 光數 and _含(表['做成別的'] + ' ' + 表['切小'], d.塊.字):
            if any((x.k < d.k and x.塊 is not None and _含(表['介詞']['價'], x.塊.字) and (本.小句(x.塊.k) == 本.小句(t.k)) for x in 本.動)):
                d.類 = '做出'
            elif 源 is None or 源 is g:
                continue
            else:
                d.類, d.變成, g.附, g.掛, 源.被變成 = ('用掉', (t, g), True, True, not _含(表['自己會發生的'], d.塊.字))
            本.用(t)
    for d in 本.動:
        if d.塊 is not None and '處' not in d.有 and _含(表['變成幾份'] + ' ' + 表['每幾個放一份'], d.塊.字):
            前 = next((x for x in 本.組 if x.迄 == d.塊.k - 1 and x.號), None)
            滿 = 本.看(d.塊.k + 1)
            滿 = 滿 if 滿 is not None and _含(表['裝滿幾份的滿'], 滿.字) else None
            後 = next((x for x in 本.組 if x.起 == d.塊.k + (2 if 滿 else 1) and x.號), None)
            一份 = 滿 and 前 is not None and (前.每 is not None) and (前.數 is not None) and (後 is not None) and (後.數 is not None) and (中文數.值(後.數.字) == '1')
            if 一份:
                本.用(滿)
            if 滿 and (not 一份) and (not (d.情 == '能' and 後 is not None and (後.數 is not None) and 後.數.是('問'))):
                continue
            if 滿 and (not 一份):
                本.用(滿)
                if 後.頭 is 後.量:
                    _角(本, d, '處', 後, '語序', '變成幾份')
                continue
            if d.情 == '能' and 後 is not None and (後.數 is not None) and 後.數.是('問') and (後.頭 is 後.量) and (量種(後.量.字) in ('裝', '數東西')) and (前 is None or 前.號.startswith('人')):
                _角(本, d, '處', 後, '語序', '變成幾份')
                continue
            if not _含(表['變成幾份'], d.塊.字) and (not (前 is not None and 前.每 is not None and (前.數 is not None) and (後 is not None) and (後.數 is not None) and (中文數.值(後.數.字) == '1'))):
                continue
            if 前 is not None and 後 is not None and (前.數 is not None) and (前.介 is None) and (前.方位 is None) and (前.號.startswith(('東西', '食物', '飲料', '讀物', '穿戴', '植物', '代')) or (前.每 is not None and 前.號.startswith('人') and 後.號.startswith(('車', '容器', '家具')))) and (not (前.量 is not None and 量種(前.量.字) == '裝')) and (後.數 is not None) and (後.頭 is 後.量 and (量種(後.量.字) == '裝' or (前.每 is not None and 量種(後.量.字) in ('數東西', ''))) or (前.每 is not None and 後.號.startswith(('車', '容器')))) and (後.裝 is None):
                _角(本, d, '處', 後, '語序', '變成幾份')

def 變成的東西(本):
    for d in [d for d in 本.動 if hasattr(d, '變成') and '變成' not in d.有]:
        t, g = d.變成
        新 = 動作(t, t.位, '做出', 本.新號('動'))
        新.情, 新.講完 = (d.情, True)
        本.寫('動', 新.號, t.字, t.字, d.情, '沒說', t.位, '變成的東西')
        for x in 語.取欄(本.行, '角'):
            if x['號'] == d.號 and x['角色'] == '主':
                本.寫('角', 新.號, '主', '空' if _含(表['自己會發生的'], d.塊.字) else x['誰'], '跟前面的動作同一個', '變成的東西')
        _角(本, 新, '受', g, '語序', '變成的東西')
        本.寫('連', d.號, '早於', 新.號, t.字, '變成的東西')
        本.動.append(新)

def 被沒說誰(本):
    for t in 本.塊:
        後 = 本.看(t.k + 1)
        if _含(表['介詞']['被'], t.字) and t.k not in 本.用過 and (後 is not None) and ((d := next((d for d in 本.動 if d.塊 is 後), None)) is not None):
            d.被 = True
            本.用(t)

def 每份的量(本):
    for 列 in 語.取欄(本.行, '角'):
        if 列['角色'] == '受' and any((x['號'] == 列['號'] and x['角色'] == '每' for x in 語.取欄(本.行, '角'))):
            時 = next((x['誰'] for x in 語.取欄(本.行, '角') if x['號'] == 列['號'] and x['角色'] == '每'))
            if 列['誰'].startswith(('錢', '度量')) and 時.startswith('時間'):
                本.寫('角', 列['誰'], '每', 時, '語序', '每一份')

def 每份的價錢(本):
    角 = 語.取欄(本.行, '角')
    組 = {g.號: g for g in 本.組 if g.號}
    for d in 本.動:
        if (getattr(d, '寫類', None) or d.類) != '是':
            continue
        錢 = [x['誰'] for x in 角 if x['號'] == d.號 and x['角色'] == '受' and x['誰'].startswith('錢')]
        主 = [x['誰'] for x in 角 if x['號'] == d.號 and x['角色'] == '主' and (x['誰'] in 組)]
        if len(錢) != 1 or len(主) != 1 or any((x['號'] == 錢[0] and x['角色'] == '每' for x in 角)):
            continue
        g = 組[主[0]]
        if g.頭 is not None and _含(表['價錢這個詞'], g.頭.字):
            g = 組.get(next((x['誰'] for x in 角 if x['號'] == g.號 and x['角色'] == '屬'), ''), g)
        只量 = g.頭 is g.量 is not None and g.裝 is None and (getattr(g, '群', None) is None)
        if g.量 is None or not (g.每 is not None or (g.數 is not None and 中文數.值(g.數.字) == '1')) or g.號.startswith(('人', '時間')):
            continue
        前 = [x for x in 本.組 if x.號 and x.迄 < g.起 and (x.每 is None) and (x.數 is not None) and (x.量 is not None) and (x.量.字 == g.量.字)] if g.每 is not None or 只量 else []
        if 只量 and g.每 is None and any((x.號 and x.迄 < g.起 and (x.每 is not None) and (x.量 is not None) and (x.量.字 == g.量.字) for x in 本.組)):
            本.寫('疑', 錢[0], '是哪一樣東西一份的價錢', '每份的價錢')
        本.寫('角', 錢[0], '每', 前[0].號 if len(前) == 1 else g.號, '語序', '每一份')

def 沒有就是零(本):
    角 = 語.取欄(本.行, '角')
    for d in 本.動:
        if d.塊 is None or not _含(表['沒有就是沒有'], d.塊.字) or d.形容 is not None:
            continue
        for g in 本.組:
            if g.號 and g.數 is None and (g.每 is None) and (not g.號.startswith(('時間', '不明'))) and any((x['號'] == d.號 and x['角色'] == '受' and (x['誰'] == g.號) for x in 角)):
                本.寫('數', '0', d.塊.字, d.塊.位, g.號, '幾個', '沒有就是零')

def _變成一半(本, g) -> None:
    規 = 表['變成幾倍']
    d = next((d for d in reversed(本.動) if d.塊 is not None and d.塊.k < g.起), None)
    中 = 本.塊[d.塊.k + 1:g.起] if d is not None else []
    if d is None or g.數 is None or (not g.號) or (g.起 != g.迄) or (not 中文數.是分(g.數.字)) or (not any((_含(規['變成'], d.塊.字 + x) for x in ('', *(t.字 for t in 中))))) or (not all((_含(規['中間'], x.字) or _含(表['只說哪個時候'], x.字) for x in 中))):
        return
    for i, x in enumerate(本.行):
        if 語.種類(x) == '數' and 語.取欄([x], '數')[0]['跟'] == g.號:
            本.行[i] = 語.行('數', *{**語.取欄([x], '數')[0], '怎麼跟': '倍'}.values())
    本.行[:] = [x for x in 本.行 if 語.種類(x) != '群' or 語.取欄([x], '群')[0]['誰'] != g.號]
    _角(本, d, '變成', g, '主', '幾倍')
    d.寫類 = '做'
    for x in [x for x in 本.組 if x.號 and d.塊.k < x.起 < g.起]:
        _角(本, d, '比', x, '語序', '幾倍')
    本.用(*中)

def _自己的幾倍(本, g) -> bool:
    規, t = (表['變成幾倍'], g.倍[0])
    d = next((d for d in reversed(本.動) if d.塊 is not None and d.塊.k < g.起 and _含(規['變成'] + ' ' + 規['多了'], d.塊.字)), None)
    中 = 本.塊[d.塊.k + 1:g.起] if d is not None else []
    if d is None or '比' in d.有 or (not all((_含(規['中間'], x.字) or _含(表['只說哪個時候'], x.字) for x in 中))):
        return False
    變 = _含(規['變成'], d.塊.字) or any((_含(規['變成'], d.塊.字 + x.字) for x in 中))
    新 = 本.新號('代')
    本.寫('代', 新, g.量.字, '量詞 ' + g.量.字, g.量.位, '認量詞')
    本.寫('數', g.倍[1], t.字, t.位, 新, '倍', '幾倍')
    本.寫('角', d.號, '變成' if 變 else '量', 新, '主', '幾倍')
    d.有.add('變成' if 變 else '量')
    d.寫類 = '做'
    for x in [x for x in 本.組 if x.號 and d.塊.k < x.起 < g.起]:
        _角(本, d, '比', x, '語序', '幾倍')
    本.用(t, g.量, *中)
    return True

def 作業寫幾頁(本):
    角 = 語.取欄(本.行, '角')
    for d in 本.動:
        if d.塊 is None or d.類 not in ('做', '做出') or getattr(d, '被', False):
            continue
        主, 受 = ([x for x in 角 if x['號'] == d.號 and x['角色'] == k and (x['誰'] != '空')] for k in ('主', '受'))
        量 = next((g for g in 本.組 if len(受) == 1 and g.號 == 受[0]['誰'] and (g.量 is not None) and (g.頭 is g.量) and _含(表['一部分的量詞']['讀物'], g.量.字)), None)
        if not 主 or 量 is None or (not all((x['誰'].startswith('讀物') for x in 主))) or any((x['號'] == 量.號 and x['角色'] == '屬' for x in 角)):
            continue
        for x in 主:
            本.行.remove(語.行('角', *x.values()))
            本.寫('角', 量.號, '屬', x['誰'], '語序', '誰的')
        的 = {x['誰'] for x in 語.取欄(本.行, '角') if x['角色'] == '屬' and x['號'] in {y['誰'] for y in 主} and x['誰'].startswith(('人', '代'))}
        本.寫('角', d.號, '主', next(iter(的)) if len(的) == 1 else '空', '語序', '主動')

def 有多高(本):
    for d in 本.動:
        多 = 本.看(d.塊.k + 1) if d.塊 is not None and d.類 == '有' else None
        樣 = 本.看(多.k + 1) if 多 is not None and _含(表['多少']['多'], 多.字) else None
        if 樣 is None or not 樣.是('性質') or (本.看(樣.k + 1) is not None and 本.小句(樣.k + 1) == 本.小句(樣.k)) or ('受' in d.有):
            continue
        本.寫('數', 'x', 多.字 + 樣.字, 多.位, f'字{樣.k + 1}', '程度', '問數')
        本.寫('角', d.號, '樣', f'字{樣.k + 1}', 樣.字, '是什麼樣')
        d.有.add('樣')
        d.寫類 = '是'
        本.用(多, 樣)

def 幾倍(本):
    for g in 本.組:
        _變成一半(本, g)
        if not hasattr(g, '倍') or _自己的幾倍(本, g):
            continue
        t, 值 = g.倍
        d = next((d for d in reversed(本.動) if d.k < g.起 and d.塊 is not None and (本.小句(d.塊.k) == 本.小句(g.起))), None)
        前 = [x for x in 本.組 if x.號 and d is not None and (x.迄 < d.k) and (本.小句(x.起) == 本.小句(g.起))]
        後 = [x for x in 本.組 if x.號 and d is not None and (d.k < x.起 < g.起)]
        if not 前 and 後 and ((那些 := 上句的數(本, g)) is not None):
            前 = [那些]
            本.寫('角', d.號, '主', 那些.號, '上一句數的', '幾倍')
            d.有.add('主')
        if not 前 and len(後) == 1 and (後[0].數 is None) and (d is not None) and (d.類 == '是') and _含(表['動作']['是'], d.塊.字):
            _角(本, d, '主', None)
            _角(本, d, '比', 後[0], '倍', '跟誰比')
            本.寫('疑', d.號, '幾倍說的是哪一樣，沒寫', '幾倍')
            本.用(t, g.量, g.數, *[x for x in 本.塊[後[0].迄 + 1:g.起] if x.是('的')])
            continue
        if not (前 and 後 and (d.類 in ('是', '有'))):
            continue
        尾 = 本.看(g.迄 + 1)
        if len(前) == len(後) == 1 and 尾 is not None and 尾.是('性質') and (本.小句(尾.k) == 本.小句(g.起)):
            本.寫('數', f'{值}*', t.字, t.位, f'字{尾.k + 1}', '倍', '幾倍')
            _角(本, d, '主', 前[0], '語序', '是什麼樣')
            本.寫('角', d.號, '樣', f'字{尾.k + 1}', 尾.字, '是什麼樣')
            d.有.add('樣')
            _角(本, d, '比', 後[0], '倍', '跟誰比')
            本.用(t, g.量, 尾, *[x for x in 本.塊[後[0].迄 + 1:g.起] if x.是('的')])
            continue
        做 = next((x for x in 本.動 if x.形容 is 前[-1]), None) if len(前) == 2 and len(後) == 1 and (前[-1].數 is None) and (後[0].頭 is not None) else None
        if 做 is not None and d.類 == '是' and (前[0].迄 < 做.k < 前[-1].起):
            本.寫('數', f'{值}*', t.字, t.位, 前[-1].號, '倍', '幾倍')
            for 角, g的 in (('主', 前[0]), ('受', 前[-1])):
                if 角 not in 做.有:
                    _角(本, 做, 角, g的, '語序', '幾倍')
            _角(本, 做, '比', 後[0], '倍', '跟誰比')
            本.用(t, g.量, d.塊, *[x for x in (*本.塊[int(做.k) + 1:前[-1].起], *本.塊[後[0].迄 + 1:g.起]) if x.是('的')])
            本.行 = [r for r in 本.行 if not r.startswith((f'動｜{d.號}｜', f'類｜{d.號}｜', f'連｜{做.號}｜形容｜'))]
            本.動.remove(d)
            做.形容 = None
            continue
        本.寫('數', 值, t.字, t.位, 前[-1].號, '倍', '幾倍')
        比的 = next((x for x in 後[1:] if x.頭 is not None and _含(表['一樣東西的量'], x.頭.字)), 後[0])
        _角(本, d, '比', 比的, '語序', '幾倍')
        if 比的 is not 後[0]:
            後[0].附 = 後[0].掛 = True
        多 = g.迄 + 1 + (本.看(g.迄 + 1) is not None and 本.看(g.迄 + 1).是('語助'))
        差 = next((x for x in 本.組 if x.起 == 多 + 1 and x.數 is not None and x.號 and (本.小句(x.起) == 本.小句(g.起))), None) if 本.看(多) is not None and 本.看(多).是('多少') else None
        if 差 is not None:
            d.寫類 = '有'
            if '主' not in d.有:
                _角(本, d, '主', 前[-1], '語序', '幾倍')
            if '量' not in d.有:
                _角(本, d, '受', 差, '語序', '幾倍')
        elif len(前) > 1 and getattr(前[-2], '附', False):
            d.寫類 = '有'
            _角(本, d, '主', 前[-2], '語序', '幾倍')
            _角(本, d, '受', 前[-1], '語序', '幾倍')
        for x in 後[1:]:
            x.掛 = True
        本.用(t, g.量, *[x for x in 本.塊[後[0].迄 + 1:g.起] if x.是('的')])

def 倍多幾個(本):
    for g in 本.組:
        多 = g.迄 + 1
        if 本.看(多) is not None and 本.看(多).是('語助'):
            多 += 1
        if not hasattr(g, '倍') or 本.看(多) is None or (not 本.看(多).是('多少', '性質')):
            continue
        乙 = next((x for x in 本.組 if x.迄 == g.起 - 2 and x.號), None)
        差 = next((x for x in 本.組 if x.起 == 多 + 1 and x.數 is not None and x.號), None)
        d = next((x for x in 本.動 if 差 is not None and getattr(x, '量組', None) is 差 and ('比' in x.有)), None)
        主 = next((x['誰'] for x in 語.取欄(本.行, '角') if d is not None and x['號'] == d.號 and (x['角色'] == '主') and (x['誰'] != '空')), None)
        if 主 is None and d is not None and ((那些 := 上句的數(本, g)) is not None):
            主 = 那些.號
        if 乙 is None or 主 is None or (not 本.看(g.起 - 1).是('的')):
            continue
        本.寫('數', g.倍[1], g.倍[0].字, g.倍[0].位, 主, '倍', '幾倍')
        本.用(g.倍[0], g.量, 本.看(g.起 - 1))

def _都是各自(本, t) -> bool:
    d = next((d for d in 本.動 if d.塊 is not None and d.k > t.k), None)
    if not _含(表['每個都這麼多']['字'], t.字) or d is None or 本.小句(d.塊.k) != 本.小句(t.k) or (d.類 not in 表['每個都這麼多']['動作'].split()) or (not all((x.是('只數動作', '動', '情形') for x in 本.塊[t.k + 1:d.塊.k]))):
        return False
    角 = [x for x in 語.取欄(本.行, '角') if x['號'] == d.號]
    主, 受 = ({x['誰'] for x in 角 if x['角色'] == 色} for 色 in ('主', '受'))
    幾個 = {x['跟']: x['值'] for x in 語.取欄(本.行, '數')}
    多 = len(主) > 1 or any((幾個.get(h, '1') not in ('0', '1', 'each', 'every') for h in 主)) or any((x['號'] in 主 and x['單複'] == '多' for x in 語.取欄(本.行, '代') if '單複' in x))
    return 多 and (not any((x['角色'] in ('每', '共') for x in 角))) and any((h in 幾個 and (not h.startswith(('人', '一群人')) or not any((x.startswith(('人', '一群人', '代')) for x in 主))) for h in 受))

def 各一份(本):
    每 = [g.每 for g in 本.組 if getattr(g, '說過每', False)]
    寫過 = set()
    每的 = {x['跟'] for x in 語.取欄(本.行, '數') if x['值'] in ('each', 'every')}
    for t in 本.塊:
        if t.k not in 本.用過 and _含(表['每個都這麼多']['字'], t.字) and any((g.號 in 每的 and g.迄 < t.k and (本.小句(g.起) == 本.小句(t.k)) for g in 本.組)):
            本.用(t)
    for t in 本.塊:
        if t.k in 本.用過 or not (t.是('各') or t in 每 or (都 := _都是各自(本, t))):
            continue
        if not t.是('各') and t not in 每 and 都:
            本.行[:] = [語.改(x, 級='各') if 語.種類(x) == '字' and 語.拆(x)[1]['號'] == f'字{t.k + 1}' else x for x in 本.行]
        同 = sorted((d for d in 本.動 if 本.小句(int(d.k + 0.5)) == 本.小句(t.k)), key=lambda d: d.k)
        d = next((d for d in 同 if d.k > t.k - 0.6), None) or (同[-1] if 同 and any((getattr(g, '每個都', None) is t for g in 本.組)) else None)
        if d is not None:
            if d.號 not in 寫過:
                本.寫('角', d.號, '每', f'字{t.k + 1}', '語序', '每一份')
            寫過.add(d.號)
            本.用(t)

def 先後(本):
    全 = sorted(本.動, key=lambda d: d.k)
    for c in 還沒發生的條件(本):
        半 = [d for d in 全 if d.形容 is None and int(d.k + 0.5) in c.前半]
        頭們 = {本.小句(int(d.k + 0.5)): d for d in reversed(半)}
        乙 = next((d for d in 全 if d.形容 is None and d.k > max(c.前半)), None)
        if 頭們 and 乙 is not None:
            for 句 in sorted(頭們):
                本.寫('連', 頭們[句].號, '若', 乙.號, c.連.字, '怎麼連')
            本.用(*c.用)
    for t in 本.塊:
        if not t.是('連詞') or t.k in 本.用過 or any((g.方位 is t for g in 本.組)):
            continue
        怎 = next((k for k, v in 表['連詞'].items() if _含(v, t.字)))
        前 = [d for d in 全 if d.k < t.k and d.形容 is None and (本.小句(int(d.k + 0.5)) == 本.小句(t.k))]
        後 = [d for d in 全 if d.k > t.k and d.形容 is None]
        時 = next((g for g in 本.組 if g.迄 == t.k - 1 and g.號.startswith('時間') and (g.數 is not None)), None)
        if 怎 in ('早於', '晚於') and 時 is not None and (not any((d.塊 is not None and d.k < 時.起 and (本.小句(d.塊.k) == 本.小句(t.k)) for d in 全))):
            continue
        if 怎 == '若':
            continue
        if 怎 == '因為':
            自 = [d for d in 後 if 本.小句(int(d.k + 0.5)) == 本.小句(t.k)]
            下 = [d for d in 後 if 本.小句(int(d.k + 0.5)) > 本.小句(t.k)]
            上 = [d for d in 全 if d.k < t.k and d.形容 is None and (本.小句(int(d.k + 0.5)) < 本.小句(t.k))]
            if 自 and 上:
                本.寫('連', 自[0].號, 怎, 上[-1].號, t.字, '怎麼連')
                本.用(t)
            elif 自 and 下:
                本.寫('連', 自[0].號, 怎, 下[0].號, t.字, '怎麼連')
                本.用(t)
            continue
        if not 前 or not 後 or any((g.起 > 前[-1].k and g.迄 == t.k - 1 and g.號.startswith('時間') and (getattr(前[-1], '量組', None) is not g) for g in 本.組)):
            continue
        甲, 乙 = (後[0], 前[-1]) if 怎 == '晚於' else (前[-1], 後[0])
        本.寫('連', 甲.號, '早於' if 怎 == '晚於' else 怎, 乙.號, t.字, '怎麼連')
        本.用(t)

def 動作的字(本):
    for t in 本.塊:
        if t.k in 本.用過:
            continue
        d = next((d for d in 本.動 if d.k > t.k - 1 and 本.小句(int(d.k + 0.5)) == 本.小句(t.k)), None) or next((d for d in reversed(本.動) if 本.小句(int(d.k)) == 本.小句(t.k)), None)
        if d is None:
            continue
        if t.是('只數動作', '其中') or (_含(表['進行中'], t.字) and 本.看(t.k + 1) is d.塊):
            那 = next((g for g in 本.組 if g.起 == t.k + 1 and g.號 and (g.數 is not None) and (g.起 < d.k)), None) if _含(表['另外的'], t.字) else None
            本.寫('修', 那.號 if 那 is not None else d.號, t.字, t.位, '修飾')
            本.用(t)
        elif t.是('多少') and 本.看(t.k + 1) is d.塊 is not None:
            多的 = next((g for g in 本.組 if g.號 and g.起 > d.k and (g.數 is not None) and (not getattr(g, '次', False)) and (本.小句(g.起) == 本.小句(t.k))), None)
            本.寫('修', 多的.號 if 多的 is not None else d.號, t.字, t.位, '跟誰比' if 多的 is not None else '修飾')
            if _含(表['多少']['少'], t.字) and '比' not in d.有 and (多的 is not None):
                本.寫('疑', d.號, '少做了這些，不是做了這些', '修飾')
            本.用(t)
        elif t.是('合'):
            本.寫('角', d.號, '共', f'字{t.k + 1}', '語序', '合起來')
            本.用(t)
    for d in 本.動:
        if d.塊 is not None and d.塊.是('剩'):
            本.寫('角', d.號, '剩', f'字{d.塊.k + 1}', '語序', '剩下')

def 在那裡面(本):
    for g in 本.組:
        if g.方位 is not None and getattr(g, '掛', False) and _含(表['方位只說在那裡'], g.方位.字):
            本.用(g.方位)
