# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 基本.中文 import 斷, 詞庫
from 基本.中文.名詞 import _一排
from 基本.中文.本子 import 表, _含, 並著
from 基本.中文.角色 import _角, _進去, _空組, _那裡有

def _開頭的地方(本, d, 句):
    if d.形容 is not None or d.塊 is None or any((x.塊 is not None and x.k < d.k and (x.形容 is None) and (本.小句(x.塊.k) in (句, 句 - 1)) for x in 本.動)):
        return None
    們 = [g for g in 本.組 if 本.小句(g.起) == 句 - 1 and g.號]
    地 = 們[-1] if 們 else None
    if 地 is not None and 地.方位 is not None and (地.數 is not None) and _含(表['一群裡面'], 地.方位.字):
        return None
    if 地 is None or 地.方位 is None or 地.方位 is 地.頭 or (本.看(地.方位.k + 1) is not None and 本.小句(地.方位.k + 1) == 句 - 1) or getattr(地, '掛', False) or getattr(地, '附', False) or (not 地.號.startswith(('容器', '家具', '地方', '車', '植物'))) or any((not getattr(g, '附', False) for g in 們[:-1])):
        return None
    return 地

def _每份(g) -> bool:
    return g.每 is not None or getattr(g, '每個都', None) is not None

class 現在:

    def __init__(我, 本, d, 前主, 前動):
        我.d, 我.句 = (d, 本.小句(int(d.k + 0.5)))
        我.前, 我.後 = _空組(本, d)
        我.前主, 我.前動 = (前主, 前動)
        我.開頭 = _開頭的地方(本, d, 我.句)
        if 我.開頭 is not None and (not 我.前) and (d.類 in ('有', '移動') or (d.塊 is not None and _含(表['在那裡的樣子'], d.塊.字))):
            我.前, 我.開頭 = ([我.開頭], None)

def _被形容的(本, 現):
    d, 前, 後 = (現.d, 現.前, 現.後)
    if d.形容 is not None and d.類 == '有' and (not 前) and d.形容.號.startswith(('人', '代')) and (not getattr(d.形容, '省', False)) and (not (d.形容.數 is not None and (d.形容.頭 is d.形容.數 or d.形容.頭 is d.形容.量))):
        本.寫('疑', d.號, '「的」後面省了東西', '關係子句')
    if d.形容 is not None and d.塊 is not None and _含(表['自己會發生的'], d.塊.字) and 前 and 前[-1].號.startswith(('地方', '容器', '家具', '車')) and (前[-1].介 is None):
        地 = 前.pop()
        本.寫('角', d.形容.號, '處' if 地.方位 is not None else '屬', 地.號, '語序', '關係子句')
        本.用(地.方位)
        地.附 = True
    if d.形容 is not None:
        if 前 and 後 and (d.類 == '交出去') and (len(後) == 1) and 後[0].號.startswith(('人', '代')) and (後[0].數 is None):
            _角(本, d, '到', 後[0])
            _角(本, d, '受', d.形容, '語序', '關係子句')
        elif 前 and 後:
            本.寫('疑', d.號, '「的」後面那樣東西在這個動作裡是什麼', '關係子句')
        else:
            人自己做 = d.形容.號.startswith(('人', '一群人')) and (not 前) and (not 後) and (d.類 == '做') and (not getattr(d, '被', False))
            if 人自己做 and (not _含(表['不用對誰做'], d.塊.字)) or (not 前 and (not 後) and (d.類 == '用掉') and (not getattr(d, '被', False)) and d.形容.號.startswith(('人', '動物'))):
                本.寫('疑', d.號, '「的」後面那個人是做的還是被做的', '關係子句')
            自己去 = d.類 == '移動' and (not _搬的(d)) and d.形容.號.startswith(('人', '代', '一群人', '車', '動物')) or (getattr(d.形容, '省', False) and (not 前) and (not 後) and _含(表['不用對誰做'], d.塊.字))
            多遠 = getattr(d.形容, '省', False) and d.塊 is not None and _含(表['說得出多遠的動作'], d.塊.字)
            _角(本, d, '受' if 多遠 else '主' if 人自己做 or 自己去 else '受' if 前 and '受' not in d.有 or (not 後 and d.類 not in ('移動', '是', '不明')) else '主', d.形容, '語序', '關係子句')
        d.形容.掛 = any((x['誰'] == d.形容.號 and x['號'].startswith('動') and (x['號'] not in {y.號 for y in 本.動 if y.形容 is d.形容}) for x in 語.取欄(本.行, '角')))

def _收下(本, d, g, 後, 依='語序', 誰='主動'):
    if 本.看(g.左 - 1) is not None and 本.看(g.左 - 1).是('並列'):
        本.用(本.看(g.左 - 1))
    _角(本, d, '受', g, 依, 誰)

def _並排的(本, 前) -> list:
    們 = [前[-1]]
    while (i := 前.index(們[0])) and (getattr(們[0], '並', None) is not None or (並著(本, 們[0]) and 們[0].介 is None)):
        if 本.看(們[0].左 - 1).是('並列'):
            本.用(本.看(們[0].左 - 1))
        們.insert(0, 前[i - 1])
    return 們

def _有的那幾個(本, d, 後, 句):
    if not 後:
        return None
    那 = 後[-1]
    下 = next((x for x in 本.動 if x.塊 is not None and x.k > 那.迄 and (x.形容 is None) and (本.小句(x.塊.k) == 句)), None)
    if 下 is None:
        return None
    緊 = not any((t.是('名', '人名', '代', '介') for t in 本.塊[那.迄 + 1:下.塊.k]))
    if 那.號.startswith(('人', '動物', '一群人', '車')) or _接著被做(本, 那, 句) or _含(表['裝得下的動作'], 下.塊.字):
        return 那
    有人 = any((x['號'] == d.號 and x['角色'] == '主' and x['誰'].startswith(('人', '代')) for x in 語.取欄(本.行, '角')))
    if 緊 and (下.類 == '是' or (_含(表['自己會動的'], 下.塊.字) and (not 有人)) or _含(表['自己會發生的'], 下.塊.字) or _含(表['心裡的動作'], 下.塊.字) or (下.類 == '用掉' and (not _含(表['要有人做的用掉'], 下.塊.字)))):
        return 那
    if 緊 and 下.k == 那.迄 + 1 and 那.號.startswith(('不明', '代')):
        本.寫('疑', 下.號, '可能是前面有的那個在做', '主動被動')
    return None

def _又放一次(本, d, 前, 後):
    if d.塊 is None or d.類 != '放' or d.形容 is not None or getattr(d, '被', False) or ('主' in d.有) or ('受' in d.有) or (len(前) != 1) or (前[0].方位 is None and (not 前[0].號.startswith(('容器', '家具')))) or (前[0].介 is not None) or (not 後) or (後[0].數 is None):
        return None
    又 = any((_含(表['又做一次'], x.字) for x in 本.塊[前[0].迄 + 1:d.塊.k]))
    return 前[0] if 又 or _含(表['加進去'], d.塊.字) else None

def _在那裡有(本, 現):
    d, 句, 前, 後 = (現.d, 現.句, 現.前, 現.後)
    裡 = next((g for g in 前 if g.方位 is not None), None)
    if 裡 is not None and d.類 == '有' and (len(前) > 1) and (前[-1] is not 裡) and (前[-1].方位 is None) and (前[-1].數 is None) and 前[-1].號.startswith(('東西', '食物', '飲料', '讀物', '穿戴', '植物', '動物')) and (len(後) == 1) and (後[0].頭 is 後[0].量 is not None):
        本.寫('角', 前[-1].號, '處', 裡.號, '語序', '東西在哪')
        本.用(裡.方位)
        裡.附 = 裡.掛 = True
        前.remove(裡)
        裡 = None
    主人 = next((g for r in 語.取欄(本.行, '角') if 裡 is not None and r['號'] == 裡.號 and (r['角色'] == '屬') for g in 本.組 if g.號 == r['誰']), None) if 裡 is not None and 裡.頭 is not None and _含(表['一個人的全部'], 裡.頭.字) else None
    if 主人 is not None and d.類 == '有' and ('主' not in d.有) and 後:
        本.用(裡.方位)
        前.remove(裡)
        _角(本, d, '主', 主人, '他的全部', '那裡有')
        for g in list(後):
            _收下(本, d, g, 後, '語序')
        現.前主[句], 現.前動[句] = ([主人], d)
        d.有了 = 後[-1]
        return True
    if 裡 is not None and d.類 == '有' and ('主' not in d.有) and (後 or len(前) > 1) and (not (not 後 and _含(表['沒有就是沒有'], d.塊.字 if d.塊 is not None else ''))):
        _那裡有(本, d)
        本.用(裡.方位)
        尾 = 前.index(裡)
        while 尾 + 1 < len(前) and 前[尾 + 1].方位 is not None and 並著(本, 前[尾 + 1]):
            尾 += 1
        for g in [x for x in _並排的(本, 前[:尾 + 1]) if x is 裡 or x.方位 is not None or x.號.startswith(('容器', '家具', '地方'))]:
            _角(本, d, '主', g, '在那裡', '那裡有')
            本.用(g.方位)
        for g in 後:
            _收下(本, d, g, 後, '那裡有', '那裡有')
        現.前主[句], 現.前動[句] = ([裡], d)
        d.有了 = 後[-1] if 後 else None
        d.有的 = _有的那幾個(本, d, 後, 句)
        return True
    if (又 := _又放一次(本, d, 前, 後)) is not None:
        _角(本, d, '處', 又, '語序', '放哪裡')
        本.用(又.方位)
        前.remove(又)
        _角(本, d, '主', None)
        return
    裡 = next((g for g in reversed(前) if g.方位 is not None or g.號.startswith(('地方', '容器', '家具')) or (g.量 is not None and g.頭 is g.量 and _含(表['量詞也是地方'], g.量.字) and (g.第 is not None or g.每 is not None)) or (g.號.startswith('車') and d.情 == '能')), None)
    if 裡 is not None and 裡.方位 is None and (d.塊 is not None) and (d.類 == '做出') and any((_含(表['又做一次'], x.字) for x in 本.塊[裡.迄 + 1:d.塊.k])):
        裡 = None
    if 裡 is not None and 裡 is 前[-1] and (d.塊 is not None) and (not getattr(d, '被', False)) and _含(表['在那裡的樣子'], d.塊.字) and 後 and (not any((g.號.startswith(('人', '代')) and g.方位 is None and (g is not 裡) for g in 前))) and (本.看(d.塊.k + 1).是('做完') or (後[0].數 is not None and 後[0].左 == d.塊.k + 1 and (not _含(表['動作']['做出'], d.塊.字) or _含(表['地方也能有的做出'], d.塊.字)) and (d.情 in ('沒說', '發生', ''))) or ((_每份(裡) or d.情 == '能') and _含(表['裝得下的動作'], d.塊.字))):
        _那裡有(本, d)
        本.用(裡.方位)
        for g in _並排的(本, 前) if 並著(本, 裡) and all((x.號.startswith(('地方', '容器', '家具')) for x in _並排的(本, 前))) else [裡]:
            _角(本, d, '主', g, '在那裡', '那裡有')
            本.用(g.方位)
        for g in 前:
            if g is not 裡 and g.起 < 裡.起 and all((x.是('時間詞', '只數動作') for x in 本.塊[g.迄 + 1:裡.起])) and (g.方位 is None) and g.號.startswith(('地方', '容器', '家具')) and (not getattr(g, '附', False)):
                本.寫('角', 裡.號, '屬', g.號, '語序', '誰的')
        for g in 後:
            _收下(本, d, g, 後, '那裡有', '那裡有')
        return True
    if d.塊 is not None and _含(表['介詞']['在'], d.塊.字) and 前 and 後:
        _那裡有(本, d)
        本.用(後[0].方位)
        _角(本, d, '主', 後[0], '在那裡', '那裡有')
        for g in _並排的(本, 前):
            _角(本, d, '受', g, '那裡有', '那裡有')
        return True

def _往哪邊(d, 本, 接地方=False) -> str:
    if d.塊 is None:
        return ''
    字 = d.塊.字 + ''.join((x['修'] for x in 語.取欄(本.行, '修') if x['號'] == d.號 and x['寫的'] == '修飾' and (int(x['位']) > d.塊.位)))
    if 接地方 and any((字.endswith(w) for w in 表['小字的方向']['接地方就是離開'].split())):
        return '從'
    if 接地方 and any((字.endswith(w) for w in 表['小字的方向']['接地方就是到'].split())):
        return '到'
    中 = [(len(w), 角) for 類, 角 in (('進來', '到'), ('出去', '從')) for w in 表['小字的方向'][類].split() if 字.endswith(w)]
    return max(中)[1] if 中 else ''

def _地方在動(本, 現):
    d, 前, 後 = (現.d, 現.前, 現.後)
    if d.塊 is not None and (not 前) and 後 and (後[0].數 is not None) and (not 後[0].號.startswith(('時間', '度量', '錢'))) and (d.形容 is None) and ('主' not in d.有) and (現.句 not in 現.前主) and (d.類 == '移動') and (not _含(表['要人搬的'], d.塊.字)) and (後[0].號.startswith(('人', '動物', '車')) or (後[0].頭 is 後[0].量 is not None and (_含(表['動作']['移動'], d.塊.字) and (not _含(表['坐什麼去'], d.塊.字)) or _含(表['數人或一群的量詞'] + ' ' + 表['數動物的量詞'], 後[0].量.字) or any((x.塊 is not None and x.k > 後[0].迄 and (本.小句(x.塊.k) == 現.句) for x in 本.動)) or (any((g.迄 < d.塊.k and g.量 is not None and (g.量.字 == 後[0].量.字) and g.號.startswith(('人', '動物', '車')) for g in 本.組)) and (not any((g.迄 < d.塊.k and g.量 is not None and (g.量.字 == 後[0].量.字) and (not g.號.startswith(('人', '動物', '車', '代'))) for g in 本.組))))))):
        _角(本, d, '主', 後.pop(0), '有誰做', '地方在動')
        return
    if d.塊 is None or d.形容 is not None or '主' in d.有 or getattr(d, '被', False) or (not 前) or (not 後):
        return
    地 = 前[-1]
    if getattr(地, '後面數', False):
        return
    if not (地.方位 is not None or 地.號.startswith(('地方', '容器', '家具', '車'))) or any((g.號.startswith(('人', '代', '動物')) and g.方位 is None for g in 前)):
        return
    if 地.方位 is None and any((x.塊 is not None and x.k == 地.起 - 1 for x in 本.動)):
        return
    向 = _往哪邊(d, 本)
    自己動 = d.類 == '移動' and (not _含(表['要人搬的'], d.塊.字))
    回來 = d.類 == '交出去' and 向 == '到'
    if 向 == '從' and (not 自己動) and (d.類 in ('移動', '拿到')):
        if 地.方位 is None and 地.號.startswith('地方'):
            本.寫('疑', d.號, '是從這個地方拿走，還是這個地方的人拿走', '主動被動')
            return
        if not 地.號.startswith('車'):
            _角(本, d, '從', 地, '語序', '地方在動')
            本.用(地.方位)
            前.remove(地)
            _角(本, d, '主', None)
        return
    if 後[0].數 is None or 後[0].號.startswith(('時間', '度量', '錢')):
        return
    if d.類 == '放' and _進去(本, d) and (地.方位 is not None or 地.號.startswith(('容器', '家具'))):
        _角(本, d, '處', 地, '語序', '地方在動')
        本.用(地.方位)
        前.remove(地)
        _角(本, d, '主', None)
        return
    if not 自己動 and (not 回來) or (地.號.startswith('車') and 地.方位 is None):
        return
    if 回來 and 地.方位 is None and (not _含(表['回到這裡'], 本.看(d.塊.k + 1).字)):
        本.寫('疑', d.號, '是送到這個地方，還是這個地方送的', '主動被動')
        return
    _角(本, d, 向 or '處', 地, '語序', '地方在動')
    本.用(地.方位)
    前.remove(地)
    if 自己動:
        _角(本, d, '主', 後.pop(0), '有誰做', '地方在動')
    else:
        _角(本, d, '主', None)

def _自己動的在後面(本, 現):
    d, 前, 後 = (現.d, 現.前, 現.後)
    if d.塊 is None or d.形容 is not None or d.類 != '移動' or ('主' in d.有) or (not 後) or (後[0].數 is None) or _含(表['要人搬的'] + ' ' + 表['坐什麼去'], d.塊.字) or (not (後[0].號.startswith(('人', '動物')) or (後[0].頭 is 後[0].量 is not None and _含(表['數人或一群的量詞'] + ' ' + 表['數動物的量詞'], 後[0].量.字)))):
        return
    活 = lambda g: g.號.startswith(('人', '代', '動物', '一群人')) and g.方位 is None and (not (g.頭 is not None and _含(表['同一個人的自己'], g.頭.字) and (g.數 is None)))
    if any((活(g) for g in 前 + (現.前主.get(現.句) or []))):
        return
    for g in list(前):
        if g.號.startswith('車') and g.方位 is None and (d.塊.字[0] in 表['上車下車的字']):
            _角(本, d, 表['上車下車往哪'][d.塊.字[0]], g, '語序', '自己動的在後面')
        elif g.頭 is not None and _含(表['同一個人的自己'], g.頭.字):
            本.寫('修', d.號, g.頭.字, g.頭.位, '修飾')
            g.附 = g.掛 = g.同 = True
        else:
            continue
        前.remove(g)
    if not 前:
        _角(本, d, '主', 後.pop(0), '有誰做', '自己動的在後面')

def _每人發(本, 現):
    d, 前, 後 = (現.d, 現.前, 現.後)
    if d.塊 is not None and d.形容 is None and _含(表['每人發就是每人拿到'], d.塊.字) and (not {'主', '到', '處'} & d.有) and 前 and _每份(前[-1]) and 前[-1].號.startswith(('人', '一群人')) and 後 and (後[0].數 is not None) and (not (本.看(d.塊.k + 1) is not None and 本.看(d.塊.k + 1).是('方向'))):
        _角(本, d, '到', 前.pop(), '語序', '每人發')
        if not 前:
            _角(本, d, '主', None)

def _誰的每件(本, 現):
    d, 前, 後 = (現.d, 現.前, 現.後)
    if d.塊 is None or d.形容 is not None or len(前) != 2 or (not _每份(前[1])) or (前[1].起 != 前[0].迄 + 1) or (not 前[0].號.startswith(('人', '代', '一群人'))) or (前[0].介 is not None) or (前[0].數 is not None):
        return
    if not (前[1].號.startswith(('東西', '食物', '飲料', '讀物', '穿戴', '植物')) and 後 and 後[0].號.startswith('錢') and (_含(表['動作']['用錢換出去'], d.塊.字) or _含(表['漲跌']['字'], d.塊.字))):
        return
    本.寫('角', 前[1].號, '屬', 前[0].號, '語序', '誰的')
    前[0].附 = 前[0].掛 = True
    前.pop(0)

def _前面的地方(本, 現):
    d, 句, 前, 後 = (現.d, 現.句, 現.前, 現.後)
    for g in list(前):
        if g.號.startswith('地方') and g.頭 is not None and g.頭.字.endswith(tuple(表['只是一個地方'].split())) and (d.塊 is not None) and (d.形容 is None) and (d.類 not in ('有', '是', '拿到')) and (g.介 is None) and ('主' not in d.有) and (g is 前[-1]):
            _角(本, d, '處', g, '語序', '在哪裡')
            本.用(g.方位)
            前.remove(g)
            if not 前:
                _角(本, d, '主', None)
    for g in list(前):
        if g.方位 is not None and len(前) > 1:
            _角(本, d, '處', g, '語序', '在哪裡')
            本.用(g.方位)
            前.remove(g)
    for g in [g for g in 前 if g.每 is not None and g.號.startswith(('容器', '東西', '食物', '家具')) and _含(表['每份才做的'], d.類) and 後]:
        _角(本, d, '每', g, '語序', '每一份')
        前.remove(g)
    if any((g.每 is None and g.號.startswith(('人', '代')) for g in 前)):
        for g in [g for g in 前 if g.每 is not None and g.數 is None and (g.方位 is None) and (not g.號.startswith(('人', '動物', '一群人', '時間', '錢'))) and (not (g.號.startswith('代') and (g.量 is None or _含(表['數人的量詞'], g.量.字))))]:
            _角(本, d, '每', g, '語序', '每一份')
            前.remove(g)
    for g in [g for g in 前 if g.每 is not None and g.數 is not None and (g.頭 is g.量) and ('受' in d.有)]:
        _角(本, d, '每', g, '語序', '每一份')
        前.remove(g)
    if d.塊 is not None and _含(表['後面接一件事'], d.塊.字) and any((x.k > d.k and x.形容 is None and (本.小句(int(x.k + 0.5)) == 句) for x in 本.動)):
        後 = []
    現.後 = 後

def _省了(g) -> bool:
    return getattr(g, '省', False) or (g.餘 is not None and g.頭 is g.餘)

def _是被做的(d, g) -> bool:
    給人留的 = d.類 == '有' and '到' in d.有
    if getattr(g, '被變成', False):
        return True
    if getattr(g, '後面數', False):
        return d.塊 is not None and (not getattr(g, '自己動', False)) and (d.類 != '用掉' or _含(表['要有人做的用掉'], d.塊.字))
    if d.塊 is None or (not _含(表['東西放前面是被做的'], d.類) and (not 給人留的)) or (d.類 == '用掉' and (not _含(表['要有人做的用掉'], d.塊.字))):
        return False
    if g.號.startswith('代'):
        return _省了(g) or (g.數 is not None and (g.數.是('自己就是一份') or 斷._自己是一份(g.數.字)) and (d.類 == '交出去')) or (g.頭 is g.量 is not None and g.數 is not None and (not _含(表['數人或一群的量詞'], g.量.字)))
    if g.頭 is not None and g.頭.字.endswith(tuple(表['機器的字尾'].split())) and (d.類 in ('拿到', '做', '用掉', '做出')):
        return False
    return g.號.startswith(('東西', '食物', '飲料', '讀物', '穿戴', '植物', '錢'))

def _接著被做(本, g, 句) -> bool:
    下 = next((x for x in 本.動 if x.k == g.迄 + 1), None)
    return g.號.startswith('代') and 下 is not None and _是被做的(下, g) and all(('到' in 下.有 and x.介 is not None for x in 本.組 if x.號 and x.起 > 下.k and (本.小句(x.起) == 句)))

def _東西放前面(本, 現):
    d, 前, 後 = (現.d, 現.前, 現.後)
    分的 = any((x['號'] == d.號 and x['寫的'] == '變成幾份' for x in 語.取欄(本.行, '角'))) or (d.塊 is not None and _含(表['平分'], d.塊.字))
    if '主' not in d.有 and '受' not in d.有 and (not getattr(d, '被', False)) and (d.形容 is None) and 前 and (not 後 or ((d.類 == '交出去' or (d.類 == '用錢換出去' and _含(表['介詞']['給'], d.塊.字[-1]))) and all((g.號.startswith(('人', '代', '一群人')) and g.數 is None for g in 後)) and (_省了(前[-1]) or not 前[-1].號.startswith('代') or (d.塊 is not None and 前[-1].數 is not None and (not _含(表['數人或一群的量詞'], 前[-1].頭.字 if 前[-1].頭 is not None else ''))))) or (d.類 == '放' and len(後) == 1 and (後[0].數 is None) and _進去(本, d) and 後[0].號.startswith(('容器', '家具', '地方', '車', '穿戴')))) and (_是被做的(d, 前[-1]) or (分的 and (前[-1].號.startswith(('東西', '食物', '飲料', '讀物', '穿戴', '植物', '錢', '家具', '容器')) or 前[-1].頭 is 前[-1].量))):
        for g in _並排的(本, 前):
            _角(本, d, '受', g)
            前.remove(g)

def _什麼都沒有(本, 現):
    d, 前 = (現.d, 現.前)
    if d.塊 is not None and _含(表['沒有就是沒有'], d.塊.字) and (not 現.後) and ('受' not in d.有) and 前 and (not 前[-1].號.startswith(('人', '地方'))) and (前[-1].方位 is None) and (len(前) > 1 or 前[-1].數 is not None or _含(表['什麼都沒有'], 前[-1].頭.字 if 前[-1].頭 is not None else '')):
        _角(本, d, '受', 前.pop())
        if 前 and 前[-1].方位 is not None:
            _角(本, d, '主', 前[-1], '在那裡', '那裡有')
            本.用(前.pop().方位)

def _誰做的(本, 現):
    d, 句, 前 = (現.d, 現.句, 現.前)
    if '主' not in d.有:
        if getattr(d, '被', False):
            pass
        elif d.形容 is not None and (not 前):
            pass
        elif 前 and (not (d.形容 is None and getattr(現.前動.get(句), '有的', None) is not None and (前[-1] is 現.前動[句].有的))):
            主們 = _並排的(本, 前)
            for g in 主們:
                _角(本, d, '主', g)
            前 = 前[:前.index(主們[0])]
            if d.形容 is None and 詞庫.查(主們[0].頭.字 if 主們[0].頭 is not None else '')['從'] != '不是東西':
                現.前主[句] = 主們
        elif d.形容 is None and (人 := getattr(現.前動.get(句), '有的', None)) is not None:
            if '受' not in d.有 and (not 現.後) and _是被做的(d, 人):
                for g in _一排(本, 本.組.index(人), 只算人=False):
                    _角(本, d, '受', g, '有誰做', '主動')
                _角(本, d, '主', None)
                return
            for g in _一排(本, 本.組.index(人), 只算人=False):
                _角(本, d, '主', g, '有誰做', '主動')
            if not 現.前動[句].類 == '交出去':
                現.前主[句] = _一排(本, 本.組.index(人), 只算人=False)
        elif d.塊 is not None and d.塊.是('剩') and (句 in 現.前主) and (現.前動.get(句) is not None) and (現.前動[句].類 == '移動' and (not _含(表['要人搬的'], 現.前動[句].塊.字 if 現.前動[句].塊 is not None else '')) or (現.前動[句].類 == '用掉' and 現.前動[句].塊 is not None and (現.前動[句].塊.k == d.塊.k - 1))):
            _角(本, d, '主', None)
        elif d.形容 is None and 句 in 現.前主 and (d.類 == '有') and ((前動 := 現.前動.get(句)) is not None) and (前動.塊 is not None) and _含(表['後面接一件事'], 前動.塊.字):
            _角(本, d, '主', None)
        elif d.形容 is None and 句 in 現.前主:
            在那裡 = d.類 not in ('有', '是') and all((g.方位 is not None and (not g.號.startswith(('人', '代'))) for g in 現.前主[句]))
            for g in 現.前主[句] if not 在那裡 else [None]:
                _角(本, d, '主', g, *(('接著做的', '主動') if g is not None else ()))
        elif d.形容 is None and d.塊 is not None and ((把 := next((t for t in reversed(本.塊[:d.塊.k]) if _含(表['介詞']['受'], t.字) and t.是('介') and (本.小句(t.k) == 句)), None)) is not None) and ((誰 := next((x for x in reversed(本.組) if x.迄 == 把.k - 1 and x.號.startswith(('人', '代', '一群人')) and (x.介 is None) and (本.小句(x.起) == 句)), None)) is not None):
            _角(本, d, '主', 誰)
        else:
            _角(本, d, '主', None)
    現.前 = 前

def _話頭被做(本, 現):
    d, 話 = (現.d, getattr(本, '話頭', None))
    if 話 is not None and 話[0] == 現.句 and (d.形容 is None) and ('受' not in d.有) and (not 現.後) and _是被做的(d, 話[1]):
        _角(本, d, '受', 話[1], '語序', '話頭')
        本.話頭 = None

def _有的被做(本, 現):
    d, 句, 前, 後 = (現.d, 現.句, 現.前, 現.後)
    上 = 現.前動.get(句)
    if getattr(d, '被', False) and d.形容 is None and ('受' not in d.有) and (not 前) and (not 後) and (上 is not None) and (上.類 == '有') and ((那 := getattr(上, '有了', None)) is not None):
        _角(本, d, '受', 那, '有誰做', '主動')
        if sum((x.類 == '有' and x.k < d.k and (x.形容 is None) and (本.小句(int(x.k + 0.5)) == 句) for x in 本.動)) > 1:
            本.寫('疑', d.號, '前面有好幾批，被做的是哪幾批', '主動被動')

def _前面剩下的(本, 現):
    d, 前, 後 = (現.d, 現.前, 現.後)
    if getattr(d, '被', False) and '受' not in d.有 and 前 and 前[-1].號.startswith(('人', '代')) and 後 and (後[0].數 is not None):
        _角(本, d, '到' if _進去(本, d) else '從', 前.pop())
    if 前 and '受' not in d.有 and (not getattr(d, '被', False)) and (d.形容 is None) and (_含(表['東西放前面是被做的'], d.類) and _是被做的(d, 前[-1]) or (d.類 == '移動' and d.塊 is not None and _含(表['動作']['拿到'], d.塊.字) and (前[-1].頭 is 前[-1].量 is not None) and (not _含(表['數人或一群的量詞'], 前[-1].量.字)))) and (前[-1].數 is not None) and (本.小句(前[-1].起) == 現.句) and all((g.號.startswith(('人', '代')) and g.數 is None and (g.方位 is None) for g in 後)) and any((x['號'] == d.號 and x['角色'] == '主' and x['誰'].startswith(('人', '代')) for x in 語.取欄(本.行, '角'))):
        _角(本, d, '受', 前.pop())
    for g in [g for g in 前 if g.號.startswith(('地方', '一群人', '容器', '家具')) and (not getattr(g, '後面數', False)) and (not getattr(d, '被', False) or g.方位 is not None)]:
        被拿的 = getattr(d, '被', False) and d.類 == '拿到' and (g.方位 is not None)
        _角(本, d, '從' if 被拿的 else '處', g, '語序', '在哪裡')
        前.remove(g)
    if 前 and (not getattr(d, '被', False)) and (前[-1].號.startswith(('人', '代')) or not any((x['號'] == d.號 and x['角色'] == '主' and x['誰'].startswith(('人', '代')) for x in 語.取欄(本.行, '角')))):
        本.寫('疑', d.號, '前面兩樣東西，分不出誰做、做什麼', '主動被動')
    elif 前 and '受' not in d.有:
        for g in _並排的(本, 前):
            _角(本, d, '受', g)
        後 = [g for g in 後 if g.號 != 前[-1].號 or setattr(g, '掛', True)]
    現.後 = 後

def _給誰從誰(本, 現):
    d, 後 = (現.d, 現.後)
    if d.類 in ('交出去', '用錢換出去') and '到' not in d.有 and ((人 := next((g for g in 後 if g.號.startswith(('人', '代', '一群人')) and (g.數 is None or (g.號.startswith('人') and (_每份(g) or (d.塊 is not None and d.塊.字[-1] in 表['介詞']['給'].split())))) and (g.方位 is None)), None)) is not None) and (d.類 == '交出去' or len(後) > 1 or '受' in d.有 or (d.塊 is not None and len(d.塊.字) > 1 and _含(表['介詞']['給'], d.塊.字[-1]))):
        收 = [人]
        while (i := (後.index(收[-1]) + 1)) < len(後) and 後[i].號.startswith(('人', '代')) and 並著(本, 後[i]):
            收.append(後[i])
        if 人.數 is not None and (not _每份(人)) and (d.塊 is not None) and (len(d.塊.字) == 1) and any((g.數 is not None and g is not 人 and (not _每份(g)) for g in 後)) and (not any((t.是('每', '各') for t in 本.塊))):
            本.寫('疑', d.號, '是一共這麼多，還是每個人這麼多', '主動被動')
        for g in 收 if _每份(收[-1]) else [人]:
            if g is not 人:
                本.用(本.看(g.左 - 1))
            _角(本, d, '到', g)
            後.remove(g)
        接 = 本.看(d.塊.k + 1) if d.塊 is not None else None
        if 接 is not None and _含(表['介詞']['給'], 接.字):
            本.用(接)
    if _搬的(d) and (not {'從', '受'} & d.有) and (len(後) == 1) and (後[0].數 is None) and (後[0].方位 is None) and (not 後[0].號.startswith('地方')) and _有方向(d, 本, 後[0]) and (_往哪邊(d, 本, True) == '從'):
        本.寫('疑', d.號, '是搬它，還是從它那裡搬', '從哪到哪')
    if d.塊 is not None and '從' not in d.有 and ('受' in d.有 or d.類 == '移動' or len(後) > 1) and 後 and (後[0].數 is None) and 後[0].號.startswith(('地方', '容器', '家具', '車')) and 本.看(後[0].起 - 1).是('方向', '做完') and (_往哪邊(d, 本, True) == '從') and (not (_搬的(d) and len(後) == 1 and ('受' not in d.有) and (後[0].方位 is None) and (not 後[0].號.startswith('地方')))):
        _角(本, d, '從', 後[0], '語序', '從哪到哪')
        本.用(後.pop(0).方位)
    if d.類 == '拿到' and '從' not in d.有 and (len(後) > 1) and 後[0].號.startswith(('人', '代', '一群人')) and (後[0].數 is None) and (後[1].起 == 後[0].迄 + 1):
        if d.塊 is not None and _含(表['借給還是跟人借'], d.塊.字):
            本.寫('疑', d.號, '借給他還是跟他借', '主動被動')
        收錢 = d.塊 is not None and _含(表['找錢'], d.塊.字) and any((x['號'] == d.號 and x['角色'] == '主' and any((y['號'] == x['誰'] and y['原字'].endswith(tuple(表['收錢的人'].split())) for y in 語.取欄(本.行, '詞'))) for x in 語.取欄(本.行, '角')))
        _角(本, d, '到' if 收錢 else '從', 後.pop(0))

def _搬的(d) -> bool:
    return d.塊 is not None and _含(表['搬得動東西的'], d.塊.字)

def _有方向(d, 本, g) -> bool:
    前 = 本.看(g.左 - 1)
    if 前 is None or 前.k <= d.塊.k or (not 前.是('方向', '介', '動')):
        return False
    if 前.字 in 表['小字的方向']['只說不在這裡'].split():
        return False
    if _往哪邊(d, 本, True) == '從' and ('從' in d.有 or not g.號.startswith(('地方', '容器', '家具', '車'))):
        return False
    return True

def _去哪裡(本, 現):
    d, 句, 後 = (現.d, 現.句, 現.後)
    if d.塊 is not None and _含(表['漲跌']['字'], d.塊.字) and 後 and (後[0].數 is not None):
        return
    if d.類 == '移動' and 後 and any((x.號.startswith('時間') and d.k < x.起 < 後[0].起 and (本.小句(x.起) == 句) for x in 本.組)):
        for g in 後:
            g.掛 = False
        後 = []
    if d.類 == '移動' and 後 and 後[0].號.startswith(('人', '代', '一群人')) and (後[0].方位 is None) and (後[0].介 is None) and (not (後[0].數 is not None and 後[0].數.是('自己就是一份'))) and any((x.塊 is not None and x.k > 後[0].迄 and (本.小句(x.塊.k) == 句) for x in 本.動)):
        if _搬的(d) and '受' not in d.有 and (not _有方向(d, 本, 後[0])):
            for g in 後[:1] + [b for a, b in zip(後, 後[1:]) if 並著(本, b) and b.號.startswith(('人', '代'))]:
                _角(本, d, '受', g)
        for g in 後:
            g.掛 = False
        後 = []
    if d.類 == '移動' and _搬的(d) and 後 and (後[0].數 is None) and ('受' not in d.有) and (not _有方向(d, 本, 後[0])):
        if 後[0].號.startswith('地方'):
            本.寫('疑', d.號, '這個搬不動，是換地方還是搬裡面的東西', '從哪到哪')
        現.後 = 後
        return
    if d.類 == '移動' and 後 and (後[0].數 is None) and (not (d.塊 is not None and _含(表['坐什麼去'], d.塊.字))):
        _角(本, d, _往哪邊(d, 本, True) or '到', 後.pop(0), '語序', '從哪到哪')
    if d.塊 is not None and d.類 != '放' and 後 and (後[0].數 is None) and _進去(本, d) and 後[0].號.startswith(('容器', '家具', '地方', '不明', '車')):
        _角(本, d, '到', 後[0], '語序', '放哪裡')
        本.用(後.pop(0).方位)
    if d.塊 is not None and d.類 != '拿到' and (not {'受', '從'} & d.有) and 後 and (後[0].數 is not None) and (not 後[0].數.是('問')) and _進去(本, d) and 後[0].號.startswith(('容器', '家具')) and (後[0].裝 is None) and any((x.塊 is not None and x.k < d.k and (本.小句(x.塊.k) == 句) and (not _搬的(d) or '受' in x.有) for x in 本.動)):
        _角(本, d, '到', 後[0], '語序', '放哪裡')
        本.用(後.pop(0).方位)
    if d.類 == '放' and '受' not in d.有 and (len(後) > 1) and (後[0].數 is None) and (後[1].數 is not None) and _進去(本, d) and 後[0].號.startswith(('容器', '家具', '地方', '車', '穿戴')):
        _角(本, d, '處', 後[0], '語序', '放哪裡')
        本.用(後.pop(0).方位)
    if d.類 == '放' and 後 and (後[-1].數 is None or 後[-1].方位 is not None) and _進去(本, d) and 後[-1].號.startswith(('容器', '家具', '地方', '車')):
        _角(本, d, '處', 後[-1], '語序', '放哪裡')
        本.用(後.pop().方位)
    if d.類 == '放' and '受' in d.有 and 後:
        _角(本, d, '處', 後[0], '語序', '放哪裡')
        本.用(後.pop(0).方位)
    現.後 = 後

def _受和價(本, 現):
    d, 後 = (現.d, 現.後)
    for n, g in enumerate(後):
        if g.數 is not None and g.號.startswith('人') and any((x.迄 == g.起 - 1 and x.介 is not None and x.號.startswith(('人', '代')) for x in 本.組)) or (g.數 is not None and g.號.startswith('人') and any((x.迄 == g.起 - 1 and getattr(x, '並', None) is not None for x in 本.組))):
            g.不收 = True
            continue
        if '受' in d.有 and (not 並著(本, g)):
            if g.號.startswith('錢'):
                _角(本, d, '價', g)
            g.不收 = True
            continue
        _收下(本, d, g, 後)

def _接著的東西(本, 現):
    d, 上 = (現.d, 現.前動.get(現.句))
    if d.塊 is not None and d.形容 is None and _含(表['搬得動東西的'], d.塊.字) and (not {'受', '量'} & d.有) and (本.看(d.塊.k + 1) is not None) and _含(表['完成的小字'], 本.看(d.塊.k + 1).字) and ((載 := next((g for g in 本.組 if g.號 and g.左 == d.塊.k + 2 and (本.小句(g.起) == 現.句)), None)) is not None):
        _收下(本, d, 載, 現.後)
        return
    並著做 = False
    if 上 is None and d.塊 is not None and any((_含(表['並且'], t.字) and 本.小句(t.k) == 現.句 for t in 本.塊[:d.塊.k])) and (not {'受', '主'} & d.有 - {'主'}) and (not 現.後):
        上 = next((x for x in reversed(sorted(本.動, key=lambda x: x.k)) if x.塊 is not None and x.k < d.k and (x.形容 is None) and ('受' in x.有)), None)
        並著做 = 上 is not None
    if 上 is not None and 上.類 == '移動' and ('受' not in 上.有) and (上.塊 is not None) and _含(表['後面接著做的'], 上.塊.字):
        上 = next((x for x in reversed(sorted(本.動, key=lambda x: x.k)) if x.塊 is not None and x.k < 上.k and (x.形容 is None) and (本.小句(x.塊.k) == 現.句)), 上)
    if d.塊 is None or d.形容 is not None or {'受', '量', '久'} & d.有 or getattr(d, '被', False) or (上 is None) or (上.形容 is not None) or (上.k >= d.k):
        return
    if not (_含(表['接著做的要東西'], d.類) or (並著做 and d.類 in ('用錢換進來', '拿到')) or (d.類 == '移動' and _含(表['要人搬的'], d.塊.字) and (not _含(表['坐什麼去'], d.塊.字)))) or not _含(表['東西從前面來的'], 上.類) or (any((t.是('連詞') for t in 本.塊[上.塊.k:d.塊.k])) and (not 並著做)) or _含(表['自己會發生的'], d.塊.字):
        return
    受 = [x['誰'] for x in 語.取欄(本.行, '角') if x['號'] == 上.號 and x['角色'] == '受']
    if 受 and (not any((x.startswith(('人', '錢', '時間', '地方', '一群人')) for x in 受))):
        for x in 受:
            本.寫('角', d.號, '受', x, '接著做的', '主動')
        d.有.add('受')

def _開頭那裡(本, 現):
    d, 地 = (現.d, 現.開頭)
    if 地 is None or {'處', '到'} & d.有:
        return
    _角(本, d, '處', 地, '語序', '放哪裡' if d.類 == '放' else '在哪裡')
    本.用(地.方位)
    if 地.介 is not None:
        本.用(地.介)

def _留給下一個動作(本, 現):
    d, 句, 後 = (現.d, 現.句, 現.後)
    if d.形容 is None:
        現.前動[句] = d
        d.有了 = 後[-1] if d.類 == '有' and 後 else None
        if (收的 := next((g for g in 本.組 if g.號 and g.數 is None and (d.類 == '交出去') and g.號.startswith(('人', '代')) and (not _含(表['收錢的人'], g.頭.字 if g.頭 is not None else '')) and (g.起 > d.k) and any((x.塊 is not None and x.k == g.迄 + 1 and (本.小句(x.塊.k) == 句) for x in 本.動))), None)) is not None:
            d.有的 = 收的
        elif d.塊 is not None and _含(表['叫人做'], d.塊.字) and 後 and 後[0].號.startswith(('人', '代', '一群人')):
            d.有的 = 後[0]
        elif d.類 in ('有', '是') and '樣' not in d.有:
            d.有的 = _有的那幾個(本, d, 後, 句)
主動的步 = (_被形容的, _什麼都沒有, _在那裡有, _地方在動, _自己動的在後面, _每人發, _誰的每件, _前面的地方, _東西放前面, _誰做的, _有的被做, _話頭被做, _前面剩下的, _給誰從誰, _去哪裡, _受和價, _接著的東西, _開頭那裡, _留給下一個動作)

def 主動被動(本):
    前主, 前動 = ({}, {})
    for d in sorted(本.動, key=lambda d: d.k):
        if getattr(d, '講完', False):
            continue
        現 = 現在(本, d, 前主, 前動)
        for f in 主動的步:
            if f(本, 現):
                break
