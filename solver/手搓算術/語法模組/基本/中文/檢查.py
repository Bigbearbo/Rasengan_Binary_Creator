# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 具名實體
import 螺旋語 as 語
from 常識 import 中文數, 動作該有誰
from 基本.中文 import 斷, 詞庫
from 基本.中文.本子 import 表, _含
_一班 = re.compile(f'[{中文數.字}0-9]+班')

def 名字吃掉多少(本):
    for g in 本.組:
        後 = 本.看(g.迄 + 1)
        if g.介 is not None and _含(表['介詞']['比'], g.介.字) and (g.頭 is not None) and g.頭.是('人名') and ('多少' in 斷.詞類().get(g.頭.字[-1], ())) and (後 is not None) and 後.是('數', '問'):
            本.寫('疑', g.號, '最後那個字是名字，還是多多少', '名字吃掉多少')

def _在打球(本, d) -> bool:
    後 = 本.看(d.塊.k + 1)
    return 後 is not None and 後.字.endswith(tuple(表['後面是這種東西才是動作'].get(d.塊.字, '').split() or ('\x00',)))

def 合理(本):
    規 = 表['合理']
    角 = [x for x in 語.取欄(本.行, '角') if x['依據'] != '一段時間']
    型 = lambda 號: 號.rstrip('0123456789') or 號
    for d in 本.動:
        類 = getattr(d, '寫類', d.類)
        有 = {k: [x['誰'] for x in 角 if x['號'] == d.號 and x['角色'] == k] for k in ('主', '受', '價')}
        if d.塊 is not None and d.塊.字[:1] in 表['情形']['沒做'].split() and (len(d.塊.字) == 2) and any((x.情 in ('沒做', '還沒') for x in 本.動 if x is not d)):
            本.寫('疑', d.號, '是一個動作，還是沒有做後面那個字', '合理')
        後動 = 本.看(d.塊.k + 1) if d.塊 is not None else None
        if 後動 is not None and 後動.字[:1] in 表['情形']['沒做'].split() and (後動.字[1:] == d.塊.字):
            本.寫('疑', d.號, '是在問有沒有', '合理')
        if any((型(x) != '錢' for x in 有['價'])):
            本.寫('疑', d.號, '價錢不是錢', '合理')
        if set(有['主']) & set(有['受']):
            本.寫('疑', d.號, '自己對自己做', '合理')
        if 類 == '移動' and d.塊 is not None and _含(表['動作']['移動'], d.塊.字) and (not _含(表['要人搬的'] + ' ' + 表['坐什麼去'], d.塊.字)) and any((型(x) not in ('度量', '時間', '錢', '不明') for x in 有['受'])):
            本.寫('疑', d.號, '這個動作是自己動，不會動到別的東西', '合理')
        if getattr(d, '被', False) and d.形容 is None and (not 有['受']):
            本.寫('疑', d.號, '被做的是什麼', '合理')
    搬人 = {d.號 for d in 本.動 if d.塊 is not None and _含(表['搬得動東西的'] + ' ' + 表['人自己會排'], d.塊.字)}
    機器做 = {x['號'] for x in 角 if x['角色'] == '主' and any((g.號 == x['誰'] and g.頭 is not None and g.頭.字.endswith(tuple(表['會做東西的'].split())) for g in 本.組))}
    for 號, 格, 因 in 動作該有誰.比(本.行, {d.號 for d in 本.動 if getattr(d, '自己變', False) or (d.塊 is not None and _含(表['自己會發生的'] + ' ' + 表['漲跌']['字'], d.塊.字))}):
        if 格 == '受' and '少了' in 因 and (not any((d.號 == 號 and d.類 == '拿到' for d in 本.動))) and any((x['號'] == 號 and x['寫的'] == '修飾' and (x['修'][:-1] in 表['一樣'].split()) for x in 語.取欄(本.行, '修'))):
            continue
        if 格 == '受' and '少了' in 因 and any((d.號 == 號 and d.塊 is not None and (d.塊.字[-1] in 表['介詞']['給'].split()) for d in 本.動)) and any((g.數 is not None and any((x['號'] == 號 and x['角色'] == '到' and (x['誰'] == g.號) for x in 角)) for g in 本.組)):
            continue
        if 格 in ('從', '到') and any((d.號 == 號 and d.塊 is not None and _含(表['漲跌']['字'], d.塊.字) for d in 本.動)):
            continue
        if 格 == '主' and any((d.號 == 號 and d.塊 is not None and (_含(表['需要多少'], d.塊.字) or d.塊.字 == '用') for d in 本.動)) and ('用掉' not in 因 or any((g.每 is not None and any((x['號'] == 號 and x['角色'] == '主' and (x['誰'] == g.號) for x in 角)) for g in 本.組))):
            continue
        if 格 == '主' and '讀物' in 因 and any((d.號 == 號 and d.塊 is not None and _含(表['讀物也會說'], d.塊.字) for d in 本.動)):
            continue
        if not (格 == '受' and 號 in 搬人 and ('人' in 因)) and (not (格 == '主' and 號 in 機器做)):
            本.寫('疑', 號, 因, '合理')
    for d in 本.動:
        有 = lambda x, 角們: any((a['號'] == x.號 and a['角色'] in 角們 and (a['誰'] != '空') for a in 角))
        if d.塊 is None:
            continue
        買 = next((x for x in 本.動 if x.塊 is not None and x.k < d.k and _含(表['買幾送幾']['買'], x.塊.字) and (本.小句(x.塊.k) == 本.小句(d.塊.k))), None)
        if 買 is not None and _含(表['買幾送幾']['送'], d.塊.字) and 有(買, ('受',)) and 有(d, ('受',)) and (not 有(d, ('到',))) and any((g.迄 == d.k - 1 and g.數 is not None for g in 本.組)):
            本.寫('疑', d.號, '是買的時候多給的，還不會', '合理')
        if 買 is not None and 有(買, ('受',)) and 有(d, ('量',)) and (_含(表['漲跌']['字'], d.塊.字) or _含(表['打幾折']['打'], d.塊.字)) and any((g.迄 < d.k and g.起 > 買.k and (g.數 is not None) for g in 本.組)):
            本.寫('疑', d.號, '買到那麼多才便宜，還不會', '合理')
        if getattr(d, '還回', '') == '分不出':
            本.寫('疑', d.號, '還給這裡，還是還出去', '合理')
    for d in 本.動:
        g = next((g for g in 本.組 if d.塊 is not None and g.起 == d.塊.k + 1 and g.號.startswith(('容器', '家具', '地方')) and (g.數 is None) and (g.量 is None) and (g.每 is None) and (g.介 is None)), None)
        前 = 本.看(d.塊.k - 1) if g is not None else None
        if g is not None and d.類 == '做' and (d.形容 is None) and (len(d.塊.字) == 2) and (not _含(表['看見什麼的動作'], d.塊.字)) and (前 is not None and _含(表['進去的字'], 前.字) and (本.小句(前.k) == 本.小句(d.塊.k)) or (g.方位 is not None and any((x['號'] == d.號 and x['角色'] == '主' and (x['誰'] == '空') for x in 角)))):
            本.寫('疑', d.號, '可能是後面那個地方名字的前半', '合理')
    for g in 本.組:
        if g.數 is not None and g.數.是('自己就是一份') and any((x.迄 == g.起 - 1 and x.號 and (x.介 is None) and (x.數 is None) and (not x.號.startswith(('人', '代', '時間', '地方', '一群人'))) and (本.小句(x.起) == 本.小句(g.起)) for x in 本.組)):
            本.寫('疑', g.號 or f'字{g.起 + 1}', '是前面那樣東西裡的幾個', '合理')
    for g in 本.組:
        if getattr(g, '帶邊', False):
            continue
        if g.號 and g.方位 is not None and (not _含(表['方位只說在那裡'], g.方位.字)):
            本.寫('修', g.號, g.方位.字, g.方位.位, '在它的哪一邊')
        if g.號.startswith(('容器', '家具', '地方', '車')) and (not getattr(g, '附', False)) and (g.方位 is not None) and (not _含(表['方位只說在那裡'], g.方位.字)):
            本.寫('疑', g.號, '在它的哪一邊', '合理')
    for g in 本.組:
        t = g.頭
        if t is not None and t.是('名') and (not isinstance(t, 斷.連名)) and (len(t.字) > 3) and (詞庫.查(t.字)['從'] == '單字') and g.號 and any(('動' in 斷.詞類().get(c, ()) for c in t.字[1:-1])):
            本.寫('疑', g.號, '名字中間有動作，可能切錯', '合理')
        前 = 本.看(g.左 - 1)
        if t is not None and t.是('名') and (len(t.字) > 3) and g.號 and (前 is not None) and 前.是('方位', '名') and (詞庫.查(t.字)['靠'] != t.字) and (詞庫.是動詞(t.字[:2]) or '動' in 斷.詞類().get(t.字[:2], ())) and (詞庫.查(t.字[2:])['靠'] == t.字[2:]):
            本.寫('疑', g.號, '名字前面兩個字是動作，可能切錯', '合理')
    for d in 本.動:
        g = next((g for g in 本.組 if g.號 and g.頭 is not None and g.頭.字.startswith(tuple((w for w in 表['節日'].split() if w[-1] == '節'))) and (g.頭.字 not in 表['節日'].split()) and (g.數 is None) and (d.塊 is not None) and (g.迄 < d.k) and (本.小句(g.起) == 本.小句(d.塊.k)) and (not g.起 or 本.小句(g.起 - 1) != 本.小句(g.起))), None)
        if g is not None and d.類 not in ('有', '是') and (d.形容 is None):
            本.寫('疑', g.號, '節日說的是哪天，還是這樣東西的名字', '合理')
    for t in 本.塊:
        if t.字 == '點' and t.k and 本.塊[t.k - 1].是('數') and (本.看(t.k + 1) is not None) and (本.看(t.k + 1).字 == '半'):
            本.寫('疑', f'字{t.k + 2}', '是幾點半，還是別的', '合理')
    for d in 本.動:
        if any((g.頭 is not None and g.頭.字 == '點' and (g.數 is not None) and any((x['號'] == d.號 and x['誰'] == g.號 and (x['角色'] == '量' or (x['角色'] in ('到', '時') and getattr(d, '寫類', d.類) == '拿到' and (g.起 > d.k))) for x in 角)) for g in 本.組)):
            本.寫('疑', d.號, '是時刻，還是點數', '合理')
    for d in 本.動:
        if d.塊 is None:
            continue
        有 = {k: [x['誰'] for x in 角 if x['號'] == d.號 and x['角色'] == k] for k in ('主', '受', '量', '次', '從')}
        有到 = [x['誰'] for x in 角 if x['號'] == d.號 and x['角色'] == '到']
        if 有['次'] and any((型(x) == '錢' for x in 有['受'])) and (getattr(d, '寫類', d.類) not in ('交出去', '拿到', '用掉', '用錢換進來', '用錢換出去')) and any((x['值'] == '1' and x['怎麼跟'] == '次數' and (x['跟'] in 有['次']) for x in 語.取欄(本.行, '數'))):
            本.寫('疑', d.號, '錢是一次要付多少，還不會', '合理')
        if 有['受'] and 有['量'] and (getattr(d, '寫類', d.類) not in ('有', '是')) and any((型(x) == '錢' for x in 有['量'])):
            本.寫('疑', d.號, '便宜或貴的是誰', '合理')
        elif _含(表['漲跌']['也能說樣子'], d.塊.字) and any((x.startswith(('人', '一群人')) or any((y['號'] == x and y['線索'].startswith('人') for y in 語.取欄(本.行, '代'))) for x in 有['主'])):
            本.寫('疑', d.號, '便宜或貴的是誰', '合理')
        for 字, (型們, 因) in {} if _在打球(本, d) else 表['一個字兩種動作'].items():
            if _含(字, d.塊.字) and any((型(x) in 型們.split() for x in 有['受'])):
                本.寫('疑', d.號, 因, '合理')
        if getattr(d, '寫類', d.類) == '用掉' and _含(表['做出來還是弄掉'], d.塊.字) and (not any((x['號'] == d.號 for x in 語.取欄(本.行, '修')))) and any((g.號 in 有['受'] and g.號.startswith('東西') and (g.頭 is not g.量) and (g.數 is not None) for g in 本.組)):
            本.寫('疑', d.號, '是做出來，還是弄掉', '合理')
        if 有['受'] and _含(表['不會動到東西的'], d.塊.字):
            本.寫('疑', d.號, '這個動作後面不會有東西', '合理')
        if getattr(d, '寫類', d.類) == '移動' and any((型(x) == '地方' and any((y['角色'] == '到' and 型(y['誰']) == '地方' and any((z['號'] == y['號'] and z['角色'] == '主' and (z['誰'] == x) for z in 角)) for y in 角)) for x in 有['主'])) and any((g.號.startswith(('時間', '度量')) and g.起 > d.塊.k for g in 本.組)):
            本.寫('疑', d.號, '是兩個地方多遠，不是地方在走', '合理')
        if getattr(d, '寫類', d.類) == '移動' and 有['主'] and all((型(x) == '地方' for x in 有['主'])) and any((型(x) == '度量' for x in 有['受'])):
            本.寫('疑', d.號, '是一圈多遠，不是地方在跑', '合理')
        if getattr(d, '寫類', d.類) == '做' and 有['受'] and all((型(x) == '錢' for x in 有['受'])) and (not _含(表['變成幾份'] + ' ' + 表['平分'] + ' ' + 表['需要多少'] + ' ' + 表['還差']['差'] + ' ' + 表['還差']['也是差'], d.塊.字)):
            本.寫('疑', d.號, '錢是要付多少，還不會', '合理')
        if getattr(d, '寫類', d.類) in ('做', '移動') and any((g.號 in 有['主'] and g.號.startswith('車') and any((x.號 in 有['受'] and x.頭 is x.量 is not None and (詞庫.數得了(x.量.字, g.頭.字) == '是') for x in 本.組)) for g in 本.組 if g.頭 is not None)):
            本.寫('疑', d.號, '數的是不是前面那種車', '合理')
        if any((型(x) == '地方' for x in 有到)) and any((型(x) == '人' for x in 有到)) and (getattr(d, '寫類', d.類) == '交出去'):
            本.寫('疑', d.號, '到那個地方，說的是這個動作還是前面那個', '合理')
        if getattr(d, '寫類', d.類) == '不明' and (not d.塊.是('不認得的動')):
            本.寫('疑', d.號, '不知道是哪一種動作', '合理')
        if getattr(d, '寫類', d.類) not in ('有', '是', '不明') and (not _含(表['自己會發生的'], d.塊.字)) and any((g.號 in 有['主'] and 型(g.號) == '不明' and (g.頭 is not None) and (not (_含(表['漲跌']['字'], d.塊.字) and _含(表['價錢這個詞'] + ' ' + 表['一樣東西的量'], g.頭.字))) and (not g.頭.字.endswith(tuple(表['活動的字尾'].split()))) for g in 本.組)):
            本.寫('疑', d.號, '做的那個，不知道是哪一種東西', '合理')
        if getattr(d, '寫類', d.類) not in ('有', '是') and any((g.號 in 有['主'] and g.頭 is not None and (g.頭 is not g.量) and (len(g.頭.字) == 2) and (詞庫.查(g.頭.字)['從'] == '單字') and 詞庫.是動詞(g.頭.字[0]) and (g.數 is None) for g in 本.組)):
            本.寫('疑', d.號, '前面那個可能是一件事，不是誰做的', '合理')
        if _含(表['裝得下的動作'], d.塊.字) and 有['受'] and any((g.號 in 有['主'] and g.方位 is None and (型(g.號) in ('食物', '飲料', '東西', '讀物', '穿戴', '植物')) for g in 本.組)):
            本.寫('疑', d.號, '是誰裝在誰裡面', '合理')
        if getattr(d, '寫類', d.類) not in ('有', '是', '移動', '放', '拿到') and any((g.號 in 有['主'] and g.號.startswith('地方') and (g.頭 is not None) and g.頭.字.endswith(tuple(表['只是一個地方'].split())) for g in 本.組)):
            本.寫('疑', d.號, '這個地方自己不會做事，是誰做的', '合理')
        if any((g.號 in 有到 and g.頭 is not None and _一班.fullmatch(g.頭.字) for g in 本.組)) and any((g.號 in 有['主'] and (not g.號.startswith(('人', '代', '一群人'))) for g in 本.組)):
            本.寫('疑', d.號, '一班是一趟車，還是一班人', '合理')
        從 = next((g for g in 本.組 if g.號 in 有['從'] and g.方位 is None and (g.介 is None) and g.號.startswith(('家具', '容器')) and (g.起 < d.塊.k)), None)
        if 從 is not None and any((g.號 in 有['受'] and g.頭 is g.量 is not None and (g.起 > d.塊.k) and (詞庫.數得了(g.量.字, 從.頭.字) != '否') for g in 本.組)):
            本.寫('疑', d.號, '是從它那裡拿走，還是它自己被拿走', '合理')
    for a, b in zip(本.組, 本.組[1:]):
        if b.起 == a.迄 + 1 and a.塊 == [a.頭] and (b.塊 == [b.頭]) and a.號.startswith(('東西', '食物', '飲料', '讀物', '穿戴', '植物')) and b.號.startswith('人') and b.頭.是('名') and (本.小句(a.起) == 本.小句(b.起)) and (not (a.起 and 本.看(a.起 - 1).是('的'))) and (not _含(表['價錢分人的東西'], a.頭.字)):
            本.寫('疑', b.號, '是一個稱呼，還是一樣東西和一個人', '合理')
    for d in 本.動:
        if d.塊 is None and any((x['號'] == d.號 and x['角色'] == '處' and any((g.號 == x['誰'] and g.號.startswith('容器') and (g.方位 is None) and (g.介 is None) for g in 本.組)) for x in 角)) or (d.塊 is not None and d.類 == '有' and any((x['號'] == d.號 and x['角色'] == '處' and (x['寫的'] != '變成幾份') and any((g.號 == x['誰'] and g.號.startswith('容器') and (g.方位 is None) and (g.介 is None) for g in 本.組)) for x in 角))):
            本.寫('疑', d.號, '是在那裡面，還是那樣東西的', '合理')
    for t in 本.塊:
        if _含(表['分別'], t.字) and (not any((all((any((n['跟'] == h for n in 語.取欄(本.行, '數'))) for h in x['號們'].split('、'))) for x in 語.取欄(本.行, '並列')))) and (sum((g.數 is not None and g.起 > t.k and (本.小句(g.起) == 本.小句(t.k)) for g in 本.組)) > 1):
            本.寫('疑', f'字{t.k + 1}', '一個對一個，還不會', '合理')
    if 本.動 and all((d.形容 is not None for d in 本.動)) and (not any((t.是('問') for t in 本.塊))):
        本.寫('疑', 本.動[0].號, '整句只在說是哪一樣，沒說發生什麼', '合理')
    for g in 本.組:
        群 = getattr(g, '群', None)
        if 群 is not None and g.頭 is g.量 is not None and (_含(表['一部分的量詞']['讀物'], g.量.字) and 群.號.startswith('讀物') or (_含(表['一部分的量詞']['活動'], g.量.字) and (not 詞庫.查(群.頭.字 if 群.頭 is not None else '')['型別']))):
            本.寫('疑', 群.號, '數的是它的一部分，不是幾個它', '合理')
    for g in 本.組:
        下 = 本.看(g.迄 + 1)
        if g.號 and g.塊 == [g.頭] and _含(表['也是人名的東西'], g.頭.字) and (下 is not None) and 下.是('動') and (本.小句(下.k) == 本.小句(g.起)):
            本.寫('疑', g.號, '是人名，還是一樣東西', '合理')
    for g in 本.組:
        if g.號 and getattr(g, '數不定', False):
            本.寫('疑', g.號, '數的是這個，還是後面那個', '合理')

def 量詞後面的名字(本):
    for a, b, c in zip(本.塊, 本.塊[1:], 本.塊[2:]):
        if a.是('量詞') and a.k and 本.塊[a.k - 1].是('數', '每', '問') and b.是('動') and (not b.是('介', '方向')) and c.是('名') and (len(b.字) == len(c.字) == 1) and (a.位 + len(a.字) == b.位) and (b.位 + 1 == c.位) and (詞庫.查(c.字)['型別'][:1] not in (['人'], ['地方'])) and (not any((t.是('的') and 本.小句(t.k) == 本.小句(c.k) for t in 本.塊[c.k + 1:]))):
            本.寫('疑', f'字{b.k + 1}', '後面兩個字可能是一個名字', '量詞後面的名字')

def 動作開頭的名字(本):
    for t in 本.塊:
        頭 = not t.k or 本.小句(t.k - 1) != 本.小句(t.k)
        後 = [x for x in 本.塊[t.k + 1:] if 本.小句(x.k) == 本.小句(t.k)]
        if 頭 and t.是('動') and (not t.是('介', '方向', '情形', '剩')) and 後 and 後[0].是('名') and (t.位 + len(t.字) == 後[0].位) and ({*詞庫.查(後[0].字)['型別'][:1]} & {'地方', '人', '一群人'}) and any((x.是('動') and (not x.是('介', '方向', '情形')) for x in 後[1:])) and (not any((x.是('方位', '的') for x in 後[1:2]))):
            本.寫('疑', f'字{t.k + 1}', '開頭的動作可能是名字的一部分', '動作開頭的名字')

def _前半不認得(字) -> bool:
    靠 = 詞庫.查(字)['靠']
    if not 靠 or 靠 == 字 or (not 字.endswith(靠)) or 斷._班.fullmatch(字) or 具名實體.中文拆(字):
        return False
    前 = 字[:-len(靠)]
    類 = 斷.詞類().get(前, set())
    if 詞庫.查(字)['型別'][:1] == ['人'] and _含(表['頭銜的字尾'], 字[-1]) and (詞庫.查(前)['型別'][:1] != ['人']) and (not 類 & {'動', '介', '情形'}):
        return False
    if len(字) == 2:
        return bool(類 & {'方向', '做完', '介', '情形'})
    if '動' not in 類 or 前 in 表['不用對誰做'].split():
        if 斷.是整個名詞(前):
            return False
    return 詞庫.查(前)['靠'] != 前 and (not 類 & {'顏色樣子', '性質'})

def 沒見過的詞(本):
    for g in 本.組:
        for t, 號 in ((g.頭, g.號), (g.裝, getattr(g, '裡', ''))):
            if t is not None and 號 and t.是('名') and (not t.是('量詞', '代號', '說的是多長')) and (not isinstance(t, 斷.量詞作保的)) and (not 詞庫.查(t.字)['型別']) and (not (詞庫.查(t.字)['從'] == '不是東西' and (g.數 is None and g.量 is None or (g.量 is not None and _含(表['數活動的量詞'], g.量.字))))):
                本.寫('疑', 號, '詞庫沒有這個詞', '沒見過的詞')
            elif t is not None and 號 and t.是('名') and (not t.是('量詞', '代號', '人名')) and (not isinstance(t, 斷.連名)) and _前半不認得(t.字):
                本.寫('疑', 號, '名字的前半不認得，可能黏在一起了', '沒見過的詞')
    for g in 本.組:
        靠 = 詞庫.查(g.頭.字)['靠'] if g.頭 is not None else ''
        if g.號.startswith('時間') and g.數 is None and 靠 and (靠 != g.頭.字) and {*詞庫.查(g.頭.字[:-len(靠)])['型別'][:1]} & {'動物', '人', '東西', '食物', '車', '植物'}:
            本.寫('疑', g.號, '時間前面黏著別的東西', '沒見過的詞')
    for d in 本.動:
        for g in 本.組:
            if d.有 & {'量', '樣'} and g.頭 is not None and g.頭.是('代號') and g.頭.是('人名') and any((x['號'] == d.號 and x['角色'] == '主' and (x['誰'] == g.號) for x in 語.取欄(本.行, '角'))):
                本.寫('疑', g.號, '是人還是東西，沒說', '沒見過的詞')
    for d in 本.動:
        if d.塊 is not None and d.塊.是('不認得的動'):
            本.寫('疑', d.號, '對照表沒有這個動作', '沒見過的詞')

def 沒讀到(本):
    if getattr(本, '話頭', None) is not None:
        本.寫('疑', 本.話頭[1].號, '前面講了這樣東西，後面沒接上', '沒讀到')
    for t in 本.塊:
        下, 上 = (本.看(t.k + 1), 本.看(t.k - 1))
        if t.k not in 本.用過 and (t.是('做完') and (下 is None or 本.小句(下.k) != 本.小句(t.k)) or (t.是('連詞') and _含(表['連詞']['當時'], t.字) and (上 is not None) and 上.是('時間詞'))):
            本.用(t)
    for t in 本.塊:
        if t.k not in 本.用過 and (not t.是('語助')):
            本.寫('沒讀', f'字{t.k + 1}', '沒讀到')
    掛 = {x['誰'] for x in 語.取欄(本.行, '角')} | {x['號'] for x in 語.取欄(本.行, '角')}
    for g in 本.組:
        if g.號 and g.號 not in 掛 and (not getattr(g, '同', False)):
            本.寫('沒讀', g.號, '沒讀到')
    for g in 本.組:
        if not g.號 and (not hasattr(g, '倍')):
            本.寫('沒讀', f'字{g.塊[0].k + 1}', '沒讀到')
