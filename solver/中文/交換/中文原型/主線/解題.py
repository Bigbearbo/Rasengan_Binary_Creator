# -*- coding: utf-8 -*-
import itertools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 讀句 as D
from 讀句 import 拒, 庫, 錢字
from fractions import Fraction as F

def _找語法夾():
    夾 = os.path.dirname(os.path.abspath(__file__))
    while True:
        試 = os.path.join(夾, '專案', '手搓算術', '語法模組')
        if os.path.isdir(試):
            return 試
        上 = os.path.dirname(夾)
        if 上 == 夾:
            raise RuntimeError('找不到 語法模組，請設環境變數 語法模組夾')
        夾 = 上
語法夾 = os.environ.get('語法模組夾') or _找語法夾()
if 語法夾 not in sys.path:
    sys.path.insert(0, 語法夾)
import 因果模擬 as CS
性表 = {w: 性 for 性, 詞 in 庫['人'].items() for w in 詞.split()}
同量詞 = {'枝', '支', '個', '顆', '粒', '張', '隻', '位', '名', '人', '台', '臺', '輛', '本', '塊', '片', '件', '朵'}
次數位 = ('天', '次', '週', '月', '年', '小時', '分鐘', '局', '場', '回', '圈')
高處, 低處 = (tuple(庫['高處'].split()), tuple(庫['低處'].split()))
店家 = set('店員 老闆 老闆娘 店長'.split())
人稱 = set('人 學生 同學 旅客 乘客 客人 小朋友 遊客 觀眾 讀者 新學生'.split())

class 衝突(拒):
    pass

class 事實表:

    def __init__(我):
        我.行, 我.源, 我.主們, 我.物們, 我.事件 = ([], [], [], [], [])
        我.段, 我.局 = (0, {0: 0})
        我.格 = {}
        我.未定 = set()
        我.隱零 = set()
        我.今格 = set()
        我.懸 = []
        我.聲明 = set()
        我.單價 = {}
        我.每 = []
        我.花費 = []
        我.變 = 0
        我.宣 = []
        我.序 = 0

    @property
    def t(我):
        return 我.局[我.段]

    @t.setter
    def t(我, v):
        我.局[我.段] = v

    def 退一段(我):
        我.段 = min(我.局) - 1
        我.局[我.段] = 0

    def 排線(我):
        起, 位 = ({}, 0)
        for 段 in sorted(我.局):
            起[段] = 位
            位 += 我.局[段]

        def 換(m):
            return 't0' if m[2] == '初' else f't{起[int(m[1])] + int(m[2])}'
        行們 = [re.sub('t<(-?\\d+):(\\d+|初)>', 換, 行) for 行 in 我.行]
        return sorted(行們[:-1], key=lambda x: int(re.match('t(\\d+)', x)[1]) if re.match('t\\d', x) else -1) + 行們[-1:]

    def 名(我, 類, x):
        表 = 我.主們 if 類 == 'H' else 我.物們
        if x not in 表:
            表.append(x)
        return f'{類}{表.index(x)}'

    def 新變(我, 頭='v'):
        我.變 += 1
        我.宣.append(f'量 {頭}{我.變} = ?')
        return f'{頭}{我.變}'

    def 標(我, 行):
        return re.sub('(^|@)t(\\d+|初)', lambda m: f'{m[1]}t<{我.段}:{m[2]}>', 行)

    def 寫(我, 行, 句):
        我.行.append(我.標(行))
        我.源.append(句)

    def 量(我, 主, 物, 值, 句, t=None):
        t = 我.t if t is None else t
        我.寫(f"t{t} 量({我.名('H', 主)}, {我.名('K', 物)}, {值})", 句)
        t = 0 if t == '初' else t
        我.格[主, 物] = max(t, 我.格.get((主, 物), 0))
        我.聲明.add((主, 物))

    def 移轉(我, 出, 收, 物, 值, 句, 動, 明=False):
        if 我.段 == 0 and ((出, 物) in 我.今格 or (收, 物) in 我.今格):
            raise 拒('先說現在、後說以前的順序還不會')
        if 收 and (not 出) and (not any((k == 物 for _, k in 我.格))) and (not re.search('又|再|多', 句)):
            我.量(收, 物, 0, 句, 0)
            我.隱零.add(收)
        if not 明 and (not 我.有帳(出, 物)) and (not 我.有帳(收, 物)):
            我.懸.append((出, 收, 物, 句))
        我.t += 1
        a = 我.名('H', 出) if 出 else '外'
        b = 我.名('H', 收) if 收 else '外'
        if a == b:
            raise 拒('出和收是同一個')
        我.寫(f"t{我.t} 移轉({a} -> {b}, {我.名('K', 物)}, {值})", 句)
        for h in (出, 收):
            if h:
                我.格[h, 物] = 我.t
        我.事件.append(dict(t=我.t, 出=出, 收=收, 物=物, 值=值, 動=動, 句=句))

    def 有帳(我, 主, 物):
        return (主, 物) in 我.格

class 讀者:

    def __init__(我, 代選):
        我.表 = 事實表()
        我.代選 = 代選
        我.代序 = 0
        我.歧 = []
        我.前主 = []
        我.前處 = None
        我.前物 = None
        我.前動 = None
        我.前量 = None
        我.人簿 = []
        我.題群 = []
        我.句主 = []
        我.處們 = set()
        我.處主 = {}
        我.別名 = {}
        我.有來去 = False
        我.共帳 = set()
        我.付了 = 我.找了 = 我.份 = 我.每次 = None
        我.所在 = {}
        我.問買 = False
        我.問人 = False
        我.前到 = None

    def 有份(我, p):
        if any((h == p for h, _ in 我.表.聲明)) or p in 我.共帳:
            return True
        if p not in 我.表.主們:
            return False
        名 = 我.表.名('H', p)
        return any((re.search(f'(?:比較|加總)\\(.*\\b{名}\\b', 行.split('//')[0]) for 行 in 我.表.行))

    def 誰(我, 名, 本句=()):
        if 名 in 庫['代']:
            性 = 庫['代'][名]
            候 = [p for p in 我.人簿 if p not in 本句 and 性表.get(p, '?') in (性, '?')]
            if not 候:
                return 名
            有帳 = [p for p in 候 if 我.有份(p)]
            候 = 有帳 or 候
            if any((p in 我.表.隱零 for p in 候)):
                候 = 候 + [p for p in 我.人簿 if p not in 候 and p not in 本句 and (性表.get(p, '?') in (性, '?')) and any((e['收'] == p for e in 我.表.事件))]
            if len(候) == 1:
                return 候[0]
            我.歧.append(候)
            k = 我.代選[我.代序] if 我.代序 < len(我.代選) else 0
            我.代序 += 1
            return 候[k % len(候)]
        return 我.別名.get(名, 名)

    def 們(我, 名們, 本句=()):
        出 = []
        for x in 名們 or []:
            if x == '群':
                關 = ' '.join(我.表.行)
                只給 = {e['出'] for e in 我.表.事件} - {h for h, _ in 我.表.聲明} - {e['收'] for e in 我.表.事件}
                只給 = {p for p in 只給 if p and (not re.search(f"(?:比較|加總)\\([^)]*\\b{我.表.名('H', p)}\\b", 關))}
                出 += 我.題群 if len(我.題群) >= 2 else [p for p in 我.人簿 if p not in 只給]
            else:
                y = 我.誰(x, 本句)
                出.append(y)
        for y in 出:
            if y not in 我.人簿 and y != '初':
                我.人簿.append(y)
        return list(dict.fromkeys(出))

    def 物名(我, g, 題問=False):
        q = g.量
        if q and q.物 and any((q.物 == 換[0] for 換 in 我.換)) and (q.位 in ('個', None)):
            q['位'], q['物'] = (q.物, '')
        if q and (not q.位 in 錢字):
            我.接換算(q, None)
        if q and q.位 in 錢字:
            return '錢'
        名 = (q.物 if q else '') or g.物 or ''
        位 = q.位 if q else None
        if 我.問人 and (位 in ('人', '位', '名') or 名 in 人稱):
            return '人'
        if 名 in 庫['角色詞']:
            名 = ''
        修 = (q.修 if q else '') or ''
        if 名:
            for w in 我.表.物們:
                if w == 名:
                    我.對單位(w, 位)
                    return w
            if any((名.startswith(w) and 名 != w for w in 我.表.物們 if len(w) > 1)):
                raise 拒(f'物名多了讀不懂的字：{名}')
            像 = [w for w in 我.表.物們 if w != '錢' and (w.endswith(名) or 名.endswith(w))]
            if len(像) == 1:
                我.對單位(像[0], 位)
                return 像[0]
            if len(像) > 1:
                raise 衝突(f'{名} 有好幾種')
            我.單位.setdefault(名, 位)
            return 名
        候 = [w for w in 我.表.物們 if w != '錢' and 我.單位.get(w) == 位]
        if len(候) > 1 and (not (g.承 and 我.前物 in 候)):
            raise 衝突(f'{位} 是哪一種東西不清楚')
        if len(候) == 1:
            return 候[0]
        if 我.前物 and (not 候 or 我.前物 in 候) and (我.前物 != '錢') and (位 is None or 我.單位.get(我.前物) in (位, None)):
            return 我.前物
        if not 候 and 位 and 我.題物.get(位):
            我.單位.setdefault(我.題物[位], 位)
            return 我.題物[位]
        raise 拒(f"不知道是什麼東西：{(q.文 if q else '')}")

    def 大類(我, g):
        名, 位 = (g.量.物 or g.物 or '', g.量.位)
        物們 = [w for w in 我.表.物們 if w != '錢']
        if 名 in 物們 or 位 in 錢字:
            return None
        if 名:
            類 = [w for w in 物們 if w != 名 and (w.endswith(名) or (len(名) == 2 and w[-1] == 名[0]))]
        else:
            類 = [w for w in 物們 if 我.單位.get(w) == 位] if g.合 else []
        return 類 if len(類) >= 2 else None

    def 對單位(我, 物, 位):
        舊 = 我.單位.setdefault(物, 位)
        if 舊 is None:
            我.單位[物] = 位
        elif 位 and 舊 != 位 and (not {舊, 位} <= 同量詞):
            raise 衝突(f'{物} 的單位不同：{舊}、{位}')

    def 接換算(我, q, 物):
        if not q or q.數 in ('?', '某', '全', '得') or q.換過:
            return
        for 大, 小, n, *限 in 我.換:
            if 限 and q.物 and (q.物 != 限[0]):
                continue
            if q.位 == 大 and 我.標位 == 小:
                q['數'], q['位'], q['換過'] = (q.數 * n, 小, True)
                return

    def 數值(我, 數, 句):
        if 數 == '某':
            return 我.表.新變('s')
        return str(數)

    def 主語(我, g, 本):
        if g.主:
            return 我.們(g.主, 本)
        if g.承:
            return list(我.前主)
        候 = [p for p in 我.句主 if p not in 本]
        if not 候 and (not 我.前處):
            候 = [p for p in 我.人簿 if p not in 本 and 我.有份(p)]
        if len(候) > 1:
            我.歧.append(候)
            k = 我.代選[我.代序] if 我.代序 < len(我.代選) else 0
            我.代序 += 1
            return [候[k % len(候)]]
        return list(我.前主)

    def 記(我, g, 句):
        T = 我.表
        我.本句 = 句
        if g.量二:
            二, g['量二'] = (g.量二, None)
            我.記(D.塊(g, 量二=None), 句)
            我.記(D.塊(g, 量=二, 量二=None, 物=None), 句)
            return
        for 舊, 新 in g.別.items():
            我.別名[舊] = 新
        本 = [我.別名.get(x, x) for k in ('給', '從', '被', '比') for x in g.get(k) or []]
        if g.每價 and g.動 is None:
            我.表.單價[我.物名(D.塊(量=D.塊(位=g.價物.位, 物=g.價物.物 or g.物 or '', 文=g.價物.文)))] = g.價.數
            return
        if g.每 and g.動 in (None, '有', '放', '付'):
            if g.量 and g.量.位 not in 錢字:
                return
            return 我.記每(g, 句)
        if g.每 and g.動 and (g.每.位 in 次數位):
            我.每次 = (g.每.位, g)
            if g.主:
                我.設主(我.們(g.主, 本))
            return
        if g.每:
            raise 拒('每：動作裡的每份還沒接')
        if 我.每次 and g.量 and (g.量.位 == 我.每次[0]) and (g.量.數 not in ('?', '某', '全', '得')):
            次, 件 = (g.量.數, 我.每次[1])
            我.每次 = None
            件 = D.塊(件, 每=None, 量=D.塊(件.量, 數=件.量.數 * 次))
            return 我.記(件, 句)
        if g.量 and g.量.位 in 次數位:
            raise 拒('幾天幾次：不知道每次多少')
        if g.動 is None and (not g.倍):
            if g.量 is None:
                if g.主:
                    我.設主(我.們(g.主, 本))
                if g.題處 or g.在:
                    我.前處 = 我.處(g.題處 or g.在)
                return
            if g.價 and (not g.題處):
                我.表.單價[我.物名(D.塊(量=g.量, 物=g.物))] = g.價.數
                return
            if not (g.主 or g.題處 or g.在):
                if not 我.前動:
                    raise 拒('沒有動詞')
                g['動'], g['動文'], g['補'], g['全文'] = (我.前動.動, 我.前動.動文, 我.前動.補, 我.前動.全文)
            else:
                g['動'] = '有'
        if g.合 and g.量 and (g.量.數 not in ('?', '某', '全', '得')) and (not g.主) and (g.動 in ('有', None)) and 我.大類(g):
            return
        if g.合 and g.量 and (g.量.數 not in ('?', '某', '全', '得')) and (len(g.主) == 1) and (g.動 in ('有', None)) and (not g.量.物) and 我.大類(D.塊(量=g.量, 物=g.主[0])):
            return
        if g.差 or g.倍:
            return 我.記比(g, 我.主語(g, 本), 句)
        if g.前提:
            格 = 我.處(g.題處) if g.題處 else (我.們(g.主, 本) or 我.前主 or [None])[0]
            if 格 and T.有帳(格, 我.物名(g)):
                return
        if g.動 == '有':
            return 我.記有(g, 本, 句)
        if g.動 in ('付', '找'):
            return 我.記付(g, 我.主語(g, 本), 句)
        主 = 我.主語(g, 本)
        if g.量 is None:
            if 我.前量 and g.承 and (g.到 or g.給 or g.補) and (g.動文 != 我.前動.動文):
                g['量'] = 我.前量
                g['承量'] = True
            elif g.動 == '買入' and 我.前動 and (我.前動.動 == '消去') and (我.前物 == '錢'):
                return
            elif g.動 == '動身':
                if g.主:
                    我.設主(主)
                if g.到:
                    我.前到 = g.到
                if 我.問人:
                    我.記來去(g, 主, 句)
                return
            else:
                raise 拒(f'{g.動文} 沒說幾個')
        物 = 我.物名(g)
        if g.動 in ('放', '未知動') and g.題處 and (not g.被) and (not g.主) and (g.補 is None) and (not T.有帳(我.處(g.題處), 物)):
            g['動'] = '有'
            return 我.記有(g, 本, 句)
        if g.動 == '消去' and 物 == '錢' and T.花費 and T.有帳((我.前主 or [None])[0], '錢'):
            raise 拒('花錢和買東西對帳還沒接')
        出, 收, 主 = 我.方向(g, 主, 物)
        if g.其中 and 出 is None:
            raise 衝突('其中幾個變多：說不通')
        出們, 收們 = (出 if isinstance(出, list) else [出], 收 if isinstance(收, list) else [收])
        if len(出們) > 1 and len(收們) > 1:
            raise 拒('多對多')
        多 = max(len(出們), len(收們))
        if g.各 and 多 == 1 and (not g.給數):
            raise 拒('每人是哪些人')
        if g.動 == '均':
            if g.給數:
                我.份數 = g.給數
            elif not g.給 or 收們 == [None]:
                raise 拒('平分給誰')
        elif 多 > 1 and (not g.各):
            raise 拒('好幾個人一起，沒說各')
        if g.量.數 == '得':
            前 = [e for e in T.事件 if e['收'] in 出們 and e['物'] == 物]
            if not 前:
                raise 拒('拿到的：前面沒拿到過')
            值 = 前[-1]['值']
        elif g.量.數 == '全':
            if 出們[0] is None:
                raise 衝突('全部：不知道是誰的')
            我.要有(出們[0], 物)
            值 = T.新變('a')
            T.寫(f't{T.t} 加總({值}, {我.格名(出們[0], 物, T.t)})', 句)
        else:
            值 = 我.數值(g.量.數, 句)
        if g.動 == '均':
            份 = T.新變('p')
            T.寫(f"t{T.t} 比較({值}, {份}, {T.名('K', 物)}, 倍 {g.給數 or len(收們)})", 句)
            我.份 = (份, 物)
            if g.給數:
                T.移轉(出們[0], None, 物, 值, 句, g.動文)
            else:
                for b in 收們:
                    T.移轉(出們[0], b, 物, 份, 句, g.動文)
        else:
            if g.給數:
                我.份 = (值, 物)
                if not g.各:
                    raise 拒('給幾個人，沒說每人')
                值 = str(F(值) * g.給數)
            上 = T.事件[-1] if T.事件 else None
            if g.承量 and 上 and (上['物'] == 物) and 上['收'] and (上['收'] == 收們[0]):
                return
            if g.承量 and 上 and (上['物'] == 物) and 上['出'] and (收們[0] in 我.處們) and (收們[0] != 上['出']) and 我.前動 and (我.前動.動 == '取') and (我.前動.補 is None) and (not 我.前動.從):
                raise 拒('摘了放到別處：沒說從哪裡摘')
            if g.承量 and 上 and (上['物'] == 物) and (上['出'] == 出們[0]) and 出們[0]:
                T.行.pop()
                T.源.pop()
                T.事件.pop()
                T.t -= 1
            elif g.承量 and 上 and (上['物'] == 物) and 上['出'] and (上['出'] == 收們[0]) and (上['收'] is None) and (出們 == [None]) and 我.前動 and (not 我.前動.從):
                T.行.pop()
                T.源.pop()
                T.事件.pop()
                T.t -= 1
            if g.承量 and T.事件 and ((上 := T.事件[-1])['物'] == 物) and (上['出'] is None) and 上['收'] and (上['收'] == 出們[0]) and 我.前動 and (我.前動.動 == '取') and (not 我.前動.從):
                T.行.pop()
                T.源.pop()
                T.事件.pop()
                T.t -= 1
            for a in 出們:
                for b in 收們:
                    T.移轉(a, b, 物, 值, 句, g.動文, 明=bool(g.到))
        if g.動 == '買入' and g.承 and (not g.價) and 我.前動 and (我.前動.動 == '消去') and (我.前物 == '錢'):
            pass
        elif g.動 == '買入' or (g.動文 or '').startswith('賣'):
            T.花費.append(dict(人=(主 or [None])[0], 物=物, 數=g.量.數, 值=值, 價=g.價.數 if g.價 else None, 句=句, t=T.t, 段=T.段, 入=g.動 != '買入'))
        elif g.價:
            raise 拒('有價錢但不是買賣')
        我.前物, 我.前量, 我.前動 = (物, D.塊(g.量, 物=物 if 物 != '錢' else ''), g)
        if 主:
            我.設主(主)
        if len(收們) > 1 or len(出們) > 1:
            我.題群 = 收們 if len(收們) > 1 else 出們
        for h, p in 我.處主.items():
            動到 = set(出們) | set(收們)
            if h in 動到 and p not in 動到 and (g.動 not in ('放', '取', '動身', '未知動', '雙向')):
                T.未定.add((p, 物))
            if p in 動到 and h not in 動到:
                T.未定.add((h, 物))
        for h in (g.題處, g.在, g.到, 出們[0], 收們[0]):
            if h and h in 我.處們 and T.有帳(h, 物):
                我.前處 = h

    def 在句內(我, 處們):
        return True

    def 設主(我, 主):
        我.前主 = 主
        for p in 主:
            if p not in 我.句主:
                我.句主.append(p)

    def 處(我, h):
        if h == '此處':
            if not 我.前處:
                raise 拒('不知道是哪個地方')
            return 我.前處
        我.處們.add(h)
        return h

    def 方向(我, g, 主, 物):
        T, 念, 補 = (我.表, g.動, g.補)
        for h in g.處們 or []:
            我.處(h)
        題處, 在, 到 = [我.處(h) if h else None for h in (g.題處, g.在, g.到)]
        從 = [我.處(x) if x in 我.處們 or x == '此處' else 我.誰(x, 主) for x in g.從 or []]
        前 = T.事件[-1] if T.事件 else None
        if g.給 and g.給[0] in 庫['代'] and 前 and 前['出'] and 前['收'] and 主 and (前['出'] not in 主) and (前['收'] not in 主) and re.search('[也又再]', getattr(我, '本句', '')) and (性表.get(前['收'], '?') in (庫['代'][g.給[0]], '?')):
            g['給'] = [前['收']]
        給 = [我.處(x) if x in 我.處們 else x for x in 我.們(g.給, 主)]
        if any((x in 我.處們 for x in 給)) and 念 not in ('轉出', '均'):
            到, 給 = (給[0], [])
        被們 = 我.們(g.被, 主) if g.被 else []
        受 = None
        if g.被 is not None:
            受, 主 = (g.主 and 主 or ([題處 or 在] if 題處 or 在 else None) or ([p for p in 我.前主 if p not in 被們 and T.有帳(p, 物)] or None), 被們)
        有 = lambda h: h and T.有帳(h, 物)
        同類處 = [h for h in 我.處們 if 有(h)]
        if len(同類處) > 1 and (not (題處 or 在 or 從 or 到 or (g.主 and 念 in ('轉出', '消去') and any((有(h) for h in 主))) or g.承 or (not 我.在句內(同類處)))):
            raise 衝突('好幾個地方都有，沒說是哪個')
        近 = lambda 排=(): next((h for h in (受 or []) + [題處, 在, 我.前處] + 我.前主 + 我.句主 if 有(h) and h not in 排), None)
        主帳 = [h for h in 主 if 有(h)]
        if 念 == '雙向' and g.全文.endswith('走') and 主帳 and (g.被 is None) and (not (從 or 給 or 題處 or 在)) and (主帳[0] not in 我.處們) and any((k == 物 and h not in 主 for h, k in T.聲明)):
            raise 衝突(f'{g.全文}：沒說是從誰那裡')
        if 念 == '雙向':
            念 = '轉出' if 給 or 補 == '給' else '轉入' if 從 or not (補 == '離' and 主帳 and (g.被 is None)) else '轉出'
        if 念 == '轉出' and 補 == '來' and (not (給 or 到)) and (g.被 is None) and (g.動文 in ('還', '送', '退', '交')):
            格 = next((h for h in (題處, 在, 我.前處) if 有(h)), None)
            if 格:
                return (None, 格, 主)
        if 念 in ('轉出', '均') and 補 == '來' and (not (給 or 到)):
            raise 衝突(f'{g.全文} 方向相反')
        if 念 == '轉入' and g.動文 == '還':
            pass
        if 念 == '還':
            pass
        if 念 in ('放', '取', '未知動', '動身', '生出') and (not 給):
            if 念 == '動身' and 補 is None:
                補 = 我.動身向(g.動文)
            if 念 == '取' and 主 and 在 and (補 is None) and (not 有(在)) and (not (從 or 到 or 題處 or 受)) and (not 有(我.前處)) and (主[0] not in 我.處們):
                return (None, 主[0], 主)
            if 念 == '取' and 主帳 and (not (從 or 到 or 題處 or 在 or 受 or 有(我.前處))):
                return (None, 主[0], 主)
            if 念 == '動身' and 補 == '離' and 到 and (g.動文 in ('離開', '離去', '退出')):
                從, 到 = ([到], None)
            if 念 == '未知動' and (補 is None or g.全文.endswith(('到', '完', '光', '破', '起來', '出', '起', '得', '滿', '開'))):
                raise 拒(f'沒學過的動詞：{g.全文}')
            if 念 == '取' and g.全文.endswith('起'):
                補 = None
            if 補 is None or 補 == '給':
                補 = {'放': '來', '取': '離', '生出': '來'}.get(念)
            if 從 and 到:
                出, 收 = (從[0], 到)
            elif 到:
                出, 收 = (近((到,)) if 念 == '取' else None, 到)
            elif 從 and (not (補 == '來' and (not 有(從[0])))):
                出, 收 = (從[0], None)
            else:
                if 補 is None:
                    raise 拒(f'{g.動文} 不知道是多還是少')
                格 = (受 or [None])[0] or 題處 or 在 or (主[0] if 念 == '生出' and 主 else None) or (主帳[0] if 主帳 and 主帳[0] in 我.處們 else None) or (我.前處 if 有(我.前處) else None) or (主帳[0] if 主帳 else None) or 近()
                if 格 is None:
                    raise 拒(f'{g.動文} 不知道動到哪一格')
                if 念 == '放' and 格 not in 我.處們:
                    raise 拒(f'{g.全文}：沒說放到哪裡')
                if re.search('[上下][來去]?$', g.全文) and 念 in ('動身', '未知動', '放', '取') and (格 in 我.處們) and (not 在):
                    高 = 1 if 格.endswith(高處) else -1 if 格.endswith(低處) else 0
                    上 = 1 if '上' in g.全文 else -1
                    if 念 in ('動身', '未知動'):
                        if not 高:
                            raise 衝突(f'{g.全文}：不知道 {格} 是高是低')
                        補 = '來' if 高 == 上 or g.動文 == '停' else '離'
                出, 收 = (格, None) if 補 == '離' else (None, 格)
            if 念 != '動身':
                for p in 主:
                    if p not in (出, 收) and 有(p) and (p not in (我.處主.get(出), 我.處主.get(收))):
                        T.未定.add((p, 物))
            return (出, 收, 主)
        if 念 in ('放', '取', '未知動', '動身', '生出'):
            念 = '轉出'
        if g.被 is not None and 念 == '轉出' and 受 and 被們 and (not 給):
            return (被們[0], 受[0], 受)
        if g.被 is not None:
            格 = 從 or 受 or ([近()] if 近() else None)
            if not 格:
                raise 拒('被：不知道是誰的')
            收 = None if 念 == '消去' else 給 or [x for x in 被們 if x not in 格] or [None]
            if 收 and 格[0] in 我.處們 and (not 給):
                for p in 收:
                    T.未定.add((p, 物))
                收 = None
            return (格[0], 收 if 收 and len(收) > 1 else 收[0] if 收 else None, 主)
        if 念 in ('轉入', '買入'):
            收 = 給 or ([到] if 到 else None) or ([在] if 有(在) and (not 主帳) else None) or ([題處] if 題處 else None) or 主
            if re.search('進', g.全文) and (not 給) and (not 到) and (not 從) and (not 主帳) and 有(我.前處):
                收 = [我.前處]
            源 = 從[0] if 從 else 近(收) if 補 == '離' else None
            if not 收 and 補 != '離' and 近():
                收 = [近()]
            if not 收 and (not 源):
                raise 拒('不知道是誰收')
            if 源 and (not 從) and (源 not in 我.處們):
                raise 衝突(f'{g.全文}：沒說是從誰那裡')
            if 補 == '離' and (not 源) and (念 == '轉入'):
                raise 拒(f'{g.全文}：不知道從哪裡')
            if 源 in 我.處們 and 收 and (not 給) and (收[0] not in 我.處們):
                for p in 收:
                    if 我.處主.get(源) != p:
                        T.未定.add((p, 物))
                收 = [None]
            return (源, 收 if len(收) > 1 else 收[0] if 收 else None, 主)
        if 念 == '消去' and 在 and (g.動文 == '丟'):
            raise 衝突('在某處丟：丟進去還是丟掉')
        源 = 從 or 主帳 or ([題處] if 題處 else None) or ([在] if 有(在) else None) or ([近(給)] if 近(給) and (not (g.主 and 念 != '消去')) else None) or 主
        if not 源:
            raise 拒('不知道從哪一格出去')
        收 = [] if 念 == '消去' else 給 or ([到] if 到 else [])
        if 主帳 and 源 == 主帳:
            for h in 我.處們:
                if 有(h) and h not in 源:
                    T.未定.add((h, 物))
        return (源 if len(源) > 1 else 源[0], 收 if len(收) > 1 else 收[0] if 收 else None, 主)

    def 花費量(我, 筆, 句):
        T = 我.表
        項 = []
        for x in 筆:
            價 = x['價'] if x['價'] is not None else T.單價.get(x['物'])
            if 價 is None:
                raise 衝突(f"缺單價：{x['物']}")
            if x['值'] is None:
                raise 衝突('沒說買幾個')
            c = T.新變('c')
            T.寫(f"t{T.t} 比較({c}, {x['值']}, {T.名('K', '錢')}, 倍 {價})", x['句'])
            項.append(c)
        if not 項:
            raise 拒('沒有買東西的紀錄')
        v = T.新變('c')
        T.寫(f"t{T.t} 加總({v}, {', '.join(項)})", 句)
        return v

    def 記來去(我, g, 主, 句):
        T = 我.表
        離 = g.動文 in ('離開', '離去', '退出') or g.補 == '離'
        if g.從:
            離處 = 我.處(g.從[0])
        到 = 我.處(g.到) if g.到 and (not 離) else None
        if not 主 or not (到 or 離):
            raise 拒('來去：誰去哪裡不清楚')
        for p in 主:
            舊 = 我.所在.get(p) or (我.處(g.到) if 離 and g.到 else None)
            if 舊 == 到:
                continue
            if 舊 is None and 離:
                raise 拒('離開哪裡不清楚')
            for h in (舊, 到):
                if h and (not T.有帳(h, '人')):
                    T.量(h, '人', 0, 句, 0)
            T.移轉(舊, 到, '人', 1, 句, g.動文)
            我.所在[p] = 到
        我.設主(主)

    def 記付(我, g, 主, 句):
        if g.量 is None:
            return
        if g.動 == '找' and g.量 and (g.量.位 in 錢字) and (g.量.數 not in ('?', '某', '全')):
            我.找了 = g.量.數
            return
        if g.給 and g.給[0] not in 店家:
            g['動'], g['動文'] = ('轉出', '給')
            return 我.記(g, 句)
        if g.動 == '付' and g.量 and (g.量.位 in 錢字) and (g.量.數 not in ('?', '某', '全')):
            我.付了 = g.量.數
            我.設主(主)
            return
        raise 拒('付錢這種說法還沒接')

    @staticmethod
    def 動身向(w):
        return '來' if w in '來 進 進來 上車 來到 到 回來 進入 加入'.split() else '離'

    def 記有(我, g, 本, 句):
        T = 我.表
        for h in g.處們 or []:
            我.處(h)
        g['題處'], g['在'] = [我.處(h) if h else None for h in (g.題處, g.在)]
        if g.題處 and g.題處 in g.處主:
            g.處主[g.題處] = g.處主[g.題處]
        主 = [] if g.題處 or g.在 else 我.主語(g, 本)
        if g.存在 and (not (g.題處 or g.在 or g.主)) and 我.前處:
            主 = [我.前處]
        if g.量 is None:
            raise 拒('有：沒說幾個')
        物 = 我.物名(g)
        格們 = [g.題處 or g.在] if g.題處 or g.在 else 主 or 我.前主 or ([我.前處] if 我.前處 else [])
        if not 格們:
            raise 拒('不知道是誰有')
        值 = 我.數值(g.量.數, 句)
        if len(格們) > 1 and (not g.各):
            T.寫(f"t{T.t} 加總({值}, {', '.join((我.格名(h, 物) for h in 格們))})", 句)
            我.題群 = 格們
            for h in 格們:
                T.格.setdefault((h, 物), T.t)
                我.共帳.add(h)
        else:
            for h in 格們:
                t = '初' if g.時 == '初' else 0 if not T.有帳(h, 物) else T.t
                if not (T.段 < 0 and T.t == 0) and (h, 物) in T.格 and (g.時 is None) and (T.格[h, 物] > 0) and ('剩' not in (g.文 or '')):
                    raise 衝突('同一格又說一次有，不知道是什麼時候')
                T.量(h, 物, 值, 句, t)
                if T.段 == 0 and (g.時 == '今' or ('剩' in 句 and T.t == 0)):
                    T.今格.add((h, 物))
            if len(格們) > 1:
                我.題群 = 格們
        for h in 格們:
            主人 = (g.處主 or {}).get(h)
            if 主人 and (not T.有帳(我.誰(主人), 物)):
                T.量(我.誰(主人), 物, 值, 句, 0)
                我.們([主人])
        我.前物 = 物
        if g.題處 or g.在:
            我.前處 = 格們[0]
            主人 = g.處主.get(格們[0])
            if 主人:
                我.處主[格們[0]] = 我.誰(主人)
                我.設主([我.誰(主人)])
        else:
            我.設主(格們)

    def 格名(我, h, 物, t=None):
        return f"{我.表.名('H', h)}.{我.表.名('K', 物)}" + (f'@t{t}' if t is not None else '')

    def 比左右(我, g, 主):
        左 = ([g.題處] if g.題處 else None) or 主 or ([我.前處] if g.比 == ['初'] and 我.前處 else 我.前主)
        右 = 我.們(g.比, 左) if g.比 and g.比 != ['初'] else g.比
        if not 左 or not 右 or len(左) > 1 or (len(右) > 1):
            raise 拒('比：左右不清楚')
        return (左[0], 右[0])

    def 記比(我, g, 主, 句):
        T = 我.表
        左, 右 = 我.比左右(g, 主)
        物 = 我.物名(g) if g.量 or g.物 else 我.前物
        if not 物:
            raise 拒('比：不知道比什麼')
        if 右 == '初':
            raise 拒('和原來比的敘述還不會')
        if g.倍 and g.倍 not in ('?', '某'):
            果 = f'倍 {g.倍}'
        elif g.差 and g.量 and (g.量.數 not in ('?', '某')):
            果 = f"差 {(g.量.數 if g.差 == '多' else -g.量.數)}"
        else:
            raise 拒('比：沒說差多少')
        T.寫(f"t{T.t} 比較({T.名('H', 左)}, {T.名('H', 右)}, {T.名('K', 物)}, {果})", 句)
        for h in (左, 右):
            T.格.setdefault((h, 物), 0)
        我.設主([左])
        我.前物 = 物

    def 記每(我, g, 句):
        位, 量 = (g.每, g.量) if g.每 is not True else (None, g.量)
        if g.價 and 量 and (量.位 not in 錢字):
            位, 量 = (量, g.價)
        if g.動 not in (None, '有', '付'):
            raise 拒('每：動作裡的每份還沒接')
        if 量 is None:
            raise 拒('每：沒說多少')
        if 量.數 in ('?', '某'):
            raise 拒('每：問每份還沒接')
        if 量.位 in 錢字:
            物 = None
            名 = 位.物 or g.物 or 量.物
            if 名 or 位.位:
                物 = 我.物名(D.塊(量=D.塊(位=位.位, 物=名 or '', 文=位.文)))
            我.表.單價[物] = 量.數
            return
        raise 拒('每：份量換算還沒接')

    def 問(我, g, 句):
        T = 我.表
        if 我.每次:
            raise 衝突('每次的量，沒說幾次')
        if 我.付了 is not None and 我.找了 is not None and any((x['價'] is not None or x['物'] in T.單價 for x in T.花費)):
            c = 我.花費量([x for x in T.花費 if not x['入']], 句)
            T.寫(f't{T.t} 加總({我.付了}, {我.找了}, {c})', 句)
        for 舊, 新 in g.別.items():
            我.別名[舊] = 新
        for h in g.處們 or []:
            我.處(h)
        g['題處'], g['在'] = [我.處(h) if h else None for h in (g.題處, g.在)]
        本 = [x for k in ('給', '從', '被', '比') for x in g.get(k) or []]
        主 = 我.們(g.主, 本) if g.主 else []
        if g.量 and g.動 in ('有', None) and (not g.差) and (類 := 我.大類(g)):
            格們 = [g.題處 or g.在] if g.題處 or g.在 else 主 or 我.前主
            項 = [(h, w) for h in 格們 for w in 類 if T.有帳(h, w)]
            if len(格們) == 1 and len(項) == len(類):
                for h, w in 項:
                    我.要有(h, w)
                v = T.新變('z')
                T.寫(f"t{T.t} 加總({v}, {', '.join((我.格名(h, w, '初' if g.時 == '初' else T.t) for h, w in 項))})", 句)
                return v
        物 = 我.物名(g, True) if g.量 or g.物 else 我.前物
        if g.差:
            左, 右 = 我.比左右(g, 主)
            d = T.新變('d')
            小 = g.差 == '少'
            tr = 0 if 右 == '初' else None
            右 = 左 if 右 == '初' else 右
            for h in (左, 右):
                我.要有(h, 物)
            c = [我.格名(左, 物, T.t), 我.格名(右, 物, T.t if tr is None else '初')]
            if 小:
                c.reverse()
            T.寫(f't{T.t} 加總({c[0]}, {c[1]}, {d})', 句)
            return d
        if (g.每 and g.每 is not True and (g.每.位 in ('個', '位', '名')) or (g.各 and (not 主))) and 我.份 and (我.份[1] == 物):
            return 我.份[0] if re.match('[a-z]', str(我.份[0])) else 我.定值(我.份[0], 句)
        if g.每 or g.各:
            raise 拒('問每份還沒接')
        格們 = [g.題處 or g.在] if g.題處 or g.在 else 主
        if 我.問人 and 格們:
            for h in 格們:
                if not T.有帳(h, 物) and 物 == '人' and 我.有來去:
                    T.量(h, 物, 0, 句, 0)
        if g.動 in ('有', None) and (not (物 == '錢' and '花' in 句)):
            if not 格們:
                格們 = 我.前主 if any((T.有帳(h, 物) for h in 我.前主)) else [我.前處] if 我.前處 else []
            if not 格們 and g.合:
                格們 = [h for h in T.主們 if T.有帳(h, 物)]
            if g.合 and g.主 == [] and 我.題群:
                格們 = 我.題群
            if not 格們:
                raise 拒('不知道問誰')
            t = '初' if g.時 == '初' else T.t
            for h in 格們:
                我.要有(h, 物, t)
            for h in 格們:
                尾 = lambda x: x.rstrip('子')[-1:]
                像 = [x for x in T.主們 if x != h and 尾(x) == 尾(h) and x.endswith(D.處尾) and h.endswith(D.處尾) and (x.endswith('子') or x in h or h in x) and (not any((p == x for p, _ in T.聲明)))]
                if 像:
                    raise 拒(f'{像[0]} 是不是 {h}，沒說清楚')
            if len(格們) == 1:
                return 我.格名(格們[0], 物, t)
            v = T.新變('z')
            T.寫(f"t{t} 加總({v}, {', '.join((我.格名(h, 物, t) for h in 格們))})", 句)
            return v
        if 物 == '錢' and g.動 in ('消去', '付', '買入'):
            人 = (主 or 我.前主 or [None])[0]
            return 我.花費量([x for x in T.花費 if not x['入'] and (x['人'] in (人, None) or not g.主)], 句)
        if 物 == '錢' and g.動 == '找':
            if 我.付了 is None:
                raise 衝突('沒說付多少')
            c = 我.花費量([x for x in T.花費 if not x['入']], 句)
            v = T.新變('b')
            T.寫(f't{T.t} 加總({我.付了}, {v}, {c})', 句)
            return v
        if g.動 == '買入' and 我.付了 is not None and (我.找了 is not None) and (not T.花費):
            n = T.新變('n')
            c = 我.花費量([dict(物=物, 價=g.價.數 if g.價 else None, 值=n, 句=句)], 句)
            T.寫(f't{T.t} 加總({我.付了}, {我.找了}, {c})', 句)
            return n
        出, 收, _ = 我.方向(g, 主, 物)
        出, 收 = [x[0] if isinstance(x, list) and len(x) == 1 else x for x in (出, 收)]
        對 = [e for e in T.事件 if e['物'] == 物 and (出 is None or e['出'] == 出) and (收 is None or e['收'] == 收) and (g.補 or 1) and 同類(e['動'], g.動文)]
        if not 對:
            raise 拒('故事裡沒有這件事')
        if len(對) > 1 and (not g.合):
            raise 衝突('有好幾次，不知道問哪次')
        做過 = {x for e in 對 for x in (e['出'], e['收'])}
        關係 = '\n'.join((行.split('//')[0] for 行 in T.行 if '比較(' in 行))
        漏 = [h for h in (主 if len(主) > 1 else T.主們 if g.合 and len(主) != 1 else []) if h not in 做過 and re.search(f"\\b{T.名('H', h)}\\b", 關係)]
        if 漏:
            raise 衝突(f'{漏[0]} 的數量只說比誰多比誰少，沒加進來')
        v = T.新變('e')
        T.寫(f"t{T.t} 加總({v}, {', '.join((str(e['值']) for e in 對))})", 句)
        return v

    def 定值(我, 值, 句):
        v = 我.表.新變('v')
        我.表.寫(f't{我.表.t} 加總({v}, {值}, 0)', 句)
        return v

    def 要有(我, h, 物, t=None):
        if (h, 物) in 我.表.未定:
            raise 衝突(f'{h} 的 {物} 說不準')
        for 出, 收, 某, 句 in 我.表.懸:
            if 某 == 物 and h not in (出, 收) and (not any(((x, 物) in 我.表.聲明 for x in (出, 收) if x))):
                raise 衝突(f'這句接不上任何人的帳：{句}')
        if not 我.表.有帳(h, 物):
            raise (拒 if h[0] == '全' else 衝突)(f'題目沒說 {h} 有多少 {物}')

    def 結錢(我):
        T = 我.表
        for x in T.花費:
            T.段 = x['段']
            if x['人'] and T.有帳(x['人'], '錢'):
                價 = x['價'] if x['價'] is not None else T.單價.get(x['物'], T.單價.get(None))
                if 價 is None:
                    T.未定.add((x['人'], '錢'))
                    continue
                H, K = (T.名('H', x['人']), T.名('K', '錢'))
                c = T.新變('c')
                T.寫(f"t{x['t']} 比較({c}, {x['值']}, {K}, 倍 {價})", x['句'])
                T.寫(f"t{x['t']} 移轉({('外 -> ' + H if x['入'] else H + ' -> 外')}, {K}, {c})", x['句'])

def 同類(a, b):
    ca, cb = (D.詞表.get(x, {}).get('動') for x in (a, b))
    群 = [{'轉出', '雙向', '轉入', '買入', '均'}, {'放'}, {'取', '雙向'}, {'消去'}, {'生出'}, {'動身'}]
    return a == b or any((ca in s and cb in s for s in 群))

def 分句(題, 全題=''):
    題 = re.sub('\\s', '', 題)
    題 = re.sub('^【.*?】', '', 題)
    題 = re.sub('從([^，。！？0-9]{1,4}?)(?:手上|手中|手裡|身上)', '從\\1那裡', 題)
    return [D.主人的(re.sub('(?<=.)(以後|之後|的時候|後|時)$', '', s), 全題 or 題) for s in re.split('[，。！？?,；;：:]', 題) if s]

def 句尾(i, 句頭):
    return i + 1 not in 句頭

def _試(題, 代選):
    句們, 句頭 = ([], set())
    題 = D.說時間(D.稱呼(D.不是問(題)))
    for 大 in re.split('[。！？?]', 題):
        句頭.add(len(句們))
        句們 += 分句(大, 題)
    物詞, 人詞 = D.題內詞(句們)
    R = 讀者(代選)
    R.單位 = {}
    R.題物 = {}
    全塊 = [D.切(s, 物詞, 人詞) for s in 句們]
    R.問人 = any((b.種 == '量' and b.數 == '?' and (b.位 in ('人', '位', '名')) or (b.種 == '量' and b.數 == '?' and (b.位 == '個') and (b.物 in ('人', '')) and ('人' in s)) for s, bs in zip(句們, 全塊) for b in bs))
    R.換, R.標位 = ([], None)
    for bs in 全塊:
        for b in bs:
            if b.種 == '量' and b.數 == '?' and (b.位 not in 錢字):
                R.標位 = b.位
    for s in 句們:
        if (m := re.search(f"每一?(\\S)(?:裡|內)?(?:有|裝|放|裝了|放了|坐|用)?([0-9]+|[{D._中}]+)({'|'.join(D.量詞們)})", s)):
            if m[3] not in 錢字 and m[1] not in '人天次個位日週月年' and (not re.search('[幾]', s)):
                R.換.append((m[1], m[3], D.轉數(m[2])))
    一份句 = set()
    for i, s in enumerate(句們):
        if (m := re.match(f"一(\\S)[^0-9{D._中}]{{1,5}}有([0-9]+|[{D._中}]+)({'|'.join(D.量詞們)})$", s)):
            if m[3] not in 錢字:
                R.換.append((m[1], m[3], D.轉數(m[2]), re.match('一.(.*?)有', s)[1]))
                一份句.add(i)
    R.換 += [('打', q, 12) for q in 同量詞] + [('雙', '隻', 2)]
    for bs in 全塊:
        for b in bs:
            if b.種 == '量' and b.物 and b.位:
                R.題物.setdefault(b.位, b.物)
    問們 = [i for i, bs in enumerate(全塊) if any((b.種 == '量' and b.數 == '?' for b in bs))]
    if not 問們:
        raise 拒('找不到問句')
    if len(問們) > 1:
        raise 拒('不只一個問句')
    終 = 問們[0]
    if 終 != len(句們) - 1:
        raise 拒('問句不在最後')
    問, T = (None, R.表)
    段頭 = set()
    for i, s in enumerate(句們):
        if (m := re.match('(?:其實)?(?:在|再)?(?:更早|再更早|這|此|那)(?:的時候|之前|以前)(.*)$', s)):
            段頭.add(i)
            句們[i] = m[1]
        elif (m := re.match('在?(.+)(?:之前|以前)$', s)) and (not re.search('還沒|之前|以前', m[1])) and (i + 1 < len(句們)) and (i + 1 != 終):
            句們[i] = m[1]
            有數 = any((b.種 == '量' for b in 全塊[i]))
            if 有數 and 句尾(i, 句頭):
                句們[i], 句們[i + 1] = (句們[i + 1], 句們[i])
                全塊[i], 全塊[i + 1] = (全塊[i + 1], 全塊[i])
            elif not 有數:
                句們[i] = ''
                if any(('現在' in x or '目前' in x for x in 句們[:i])):
                    段頭.add(i)
        if 句們[i] and i in 段頭:
            全塊[i] = D.切(句們[i], 物詞, 人詞)
    for i, (s, bs) in enumerate(zip(句們, 全塊)):
        if i in 段頭:
            T.退一段()
        if i in 一份句 or not s:
            continue
        if re.search('(仍然?|都還|還是)(全部|都)?在', s) and '全部' in s:
            T.未定 = {(h, k) for h, k in T.未定 if h not in s}
            continue
        動詞類 = {b.類['動'] for b in bs if b.類 and '動' in b.類}
        無量 = not any((b.種 in ('量', '倍') or (b.類 and '全' in b.類) for b in bs))
        try:
            謂們 = D.讀一句(s, 物詞, 人詞)
        except 拒:
            if 無量 and (not re.search('之前|以前|如果|假如|要是|剩下|其餘', s)) and (not (R.問人 and '動身' in 動詞類)) and (not 動詞類 & {'轉出', '轉入', '買入', '雙向', '消去', '取', '均', '付', '找'}):
                continue
            raise
        if i in 句頭:
            R.句主 = []
        for g in 謂們:
            if g.量 and g.量.數 == '?' or (g.價 and g.價.數 == '?'):
                if 問:
                    raise 拒('不只一個問句')
                R.結錢()
                T.段 = 0
                問 = R.問(g, s)
            else:
                R.記(g, s)
    if not 問:
        raise 拒('找不到問句')
    T.行.append(T.標(str(問)))
    問線 = T.排線()[-1]
    T.行.pop()
    表 = [f'名 H{i} = {n} ; 人' for i, n in enumerate(T.主們)] + [f'名 K{i} = {n} ; 可分' for i, n in enumerate(T.物們)] + T.宣 + T.排線() + [f'問 {問線}']
    return (表, R)

def _沒說原本(T):
    關 = ' '.join((x for x in T.行 if re.search('比較\\(H|加總\\(\\d', x)))
    return [(h, k) for h, k in T.格 if (h, k) not in T.聲明 and (not re.search(f"\\b{T.名('H', h)}\\b", 關)) and any((e['收'] == h and e['物'] == k for e in T.事件))]

def _真的沒說(題, 表, 缺, T):
    題 = re.sub('\\s', '', 題)
    問句 = 分句(題)[-1]
    m = re.match('問 (H\\d+)\\.K\\d+@t(\\d+)', 表[-1])
    問的 = m and next((h for h, _ in 缺 if T.名('H', h) == m[1]), None)
    if not 問的:
        return
    if m[2] == '0':
        raise 衝突(f'問的就是 {問的} 原本有幾個，題目沒說')
    if 問的 not in 問句 and (not any((d in 問句 for d in 庫['代']))):
        raise 拒(f'{問的} 不像是問句問的人')
    if any((h != 問的 and f'{問的}的{h}' in 題 for h in T.主們)):
        raise 拒(f'{問的} 還有別的地方放東西')
    價 = [x for x in re.findall('([0-9]+)(?:元|塊錢)', 題) if not any((re.search(f'\\b{x}\\b', 行) for 行 in 表))]
    if '錢' in {k for h, k in 缺 if h == 問的} and any((x['人'] != 問的 for x in T.花費)):
        raise 拒('拿到錢之後有人買東西，沒說是誰買的')
    if 價:
        raise 拒(f"錢沒有算進去：{'、'.join(價)}")

def 沒提過就送出(表):
    問 = re.match('問 (H\\d+)\\.(K\\d+)', 表[-1])
    if not 問:
        return False
    h = 問[1]
    出 = {m[1] for x in 表 for m in re.finditer(f'移轉\\({h} -> \\S+, (K\\d+),', x)}
    有 = {m[1] for x in 表 for m in re.finditer(f'(?:量\\({h}|-> {h}|比較\\({h}), (?:H\\d+, )?(K\\d+),', x)}
    有 |= {m[1] for x in 表[:-1] for m in re.finditer(f'{h}\\.(K\\d+)\\b', x)}
    return bool(出 - 有)

def 解(題, 詳=False):
    答們, 選, 待 = ({}, [], [()])
    try:
        看過 = 0
        while 待 and 看過 < 12:
            選 = 待.pop()
            看過 += 1
            表, R = _試(題, 選)
            if len(R.歧) > len(選):
                待 += [選 + (k,) for k in range(len(R.歧[len(選)]))]
                continue
            r = CS.模擬('\n'.join(表))[-1]
            if (r['判'] != '答' or r.get('推測')) and (缺 := _沒說原本(R.表)):
                _真的沒說(題, 表, 缺, R.表)
                表 = 表[:-1] + [f"t0 量({R.表.名('H', h)}, {R.表.名('K', k)}, 0)" for h, k in 缺] + 表[-1:]
                r = CS.模擬('\n'.join(表))[-1]
            if r['判'] != '答':
                raise 衝突(f"算不出：{r['判']} {r.get('拒因')}")
            if r.get('推測'):
                raise 衝突(f"要猜起始值：{r['推測']}")
            v = F(str(r['值']))
            if v < 0:
                raise 衝突('負的')
            答們[v] = 表
        if len(答們) != 1:
            raise 衝突('代名詞不同人答案不同' if 答們 else '沒有答案')
        v, 表 = next(iter(答們.items()))
        if 沒提過就送出(表):
            raise 拒('送出去的東西前面沒提過')
        return (str(v), '\n'.join(表))
    except 衝突 as e:
        return (None, '衝突：' + str(e))
    except 拒 as e:
        return (None, '拒：' + str(e))
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(q, *解(q), sep='\n')
