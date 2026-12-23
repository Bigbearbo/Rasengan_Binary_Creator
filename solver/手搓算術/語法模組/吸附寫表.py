# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
M = os.path.dirname(os.path.abspath(__file__))
if M not in sys.path:
    sys.path.insert(0, M)
import 吸附 as 吸
_前置題型 = ('_排隊順位題', '_基準鏈', '_全賣收入', '_分裝取整', '_倒推起始', '_買賣利潤', '_比例分配', '_淨速率', '_兩物差', '_子群補數')
_度量 = {'gram', 'kilogram', 'milligram', 'pound', 'ounce', 'ton', 'liter', 'litre', 'milliliter', 'millilitre', 'gallon', 'quart', 'pint', 'cup', 'meter', 'metre', 'centimeter', 'centimetre', 'millimeter', 'kilometer', 'inch', 'foot', 'feet', 'yard', 'mile', 'dollar', 'cent'}

def _數(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f'({v.numerator}/{v.denominator})'

def 前置路(q):
    try:
        if 吸._集合事實題(q) is not None:
            return '集合事實題'
    except Exception:
        pass
    for 名 in _前置題型:
        try:
            if getattr(吸, 名)(q) is not None:
                return '借帳' + 名
        except Exception:
            pass
    if 吸._開關('吸附_事實問句'):
        try:
            if 吸._事實問句(q) is not None:
                return '事實問句'
        except Exception:
            pass
    return None

class _寫:

    def __init__(s, 句們):
        s.句們 = 句們
        s.物們 = {}
        s.行們 = []
        s.缺 = []
        s.t = 0
        s.帳 = {}
        s.量號 = 0

    def 物(s, x, 新=True):
        if x is None:
            return None
        x = 吸._單(x)
        if x in s.物們:
            return s.物們[x]
        中 = [代 for 字, 代 in s.物們.items() if 吸._同物(字, x)]
        if len(中) == 1:
            return 中[0]
        if 中:
            return None
        if not 新:
            return None
        代 = f'物{len(s.物們) + 1}'
        s.物們[x] = 代
        return 代

    def 種們(s, x):
        x = 吸._單(x)
        return [(字, 代) for 字, 代 in s.物們.items() if 吸._同物(字, x)]

    def 量(s, 值, 註):
        s.量號 += 1
        名 = f'q{s.量號}'
        s.行們.insert(0, f'量 {名} = {值} ; {註}')
        return 名

    def 源(s, 關):
        m = re.fullmatch('句(\\d+)', str(關.get('來源') or ''))
        if m and int(m.group(1)) < len(s.句們):
            return ' # ' + s.句們[int(m.group(1))][:70]
        return ''

    def 事件(s, 文, 關):
        s.t += 1
        s.行們.append(f't{s.t} {文}{s.源(關)}')

    def 關係(s, 文, 關=None, t=None):
        s.行們.append(f"t{(s.t if t is None else t)} {文}{(s.源(關) if 關 else '')}")

    def 記帳(s, h, x):
        if h != '外':
            s.帳[h, x] = s.t

    def 持有者(s, x, 除=()):
        return sorted({h for h, y in s.帳 if y == x and h not in 除})

def 寫表(q):
    try:
        import 指稱連回
        q = 指稱連回.縮寫連回(q)
    except ImportError:
        pass
    路 = 前置路(q)
    if 路:
        return {'表': None, '缺': [路], '路': 路, '草表': ''}
    try:
        r = 吸.讀(q)
    except Exception as e:
        return {'表': None, '缺': [f'讀例外:{type(e).__name__}'], '路': '帳', '草表': ''}
    if r['缺主幹'] or not r['關係'] or (not r['關係'][-1].get('問')):
        return {'表': None, '缺': ['讀不出主幹'], '路': '帳', '草表': ''}
    原關們 = r['關係']
    代化 = 吸._代號化(原關們, r['集合'], r.get('人們'))
    if 代化 is None:
        return {'表': None, '缺': ['代號化失敗'], '路': '帳', '草表': ''}
    關們, 集, 代號表 = 代化
    句們 = r.get('句們') or []
    W = _寫(句們)
    問, 事 = (關們[-1], 關們[:-1])
    問句 = 吸._問句時點正規((句們 or [''])[-1])
    問起始 = any((m[0] == '起始時' for m in 問.get('修飾', [])))
    問未來 = any((m[0] == '未來時' for m in 問.get('修飾', [])))
    問own = str(問.get('動') or '').startswith('own')
    問段 = {m[1] for m in 問.get('修飾', []) if m[0] == '時段'}
    事件點 = None
    if re.search('(?i)\\b(?:after|before|at the end of|by the end of|once|when)\\b', 問句) and (not 問起始):
        事件點 = 吸._問句指的事件時點(問句, 原關們[:-1], 原關們[-1]['槽'].get('主'))
        if not isinstance(事件點, (int, tuple)):
            if re.search('(?i)\\b(?:after|before|at the end of|by the end of)\\b', 問句):
                W.缺.append('問事件時點·對不到')
            事件點 = None
    容器們 = {k['槽'].get(s2) for k in 關們 for s2 in ('終點', '起點') if k['槽'].get(s2)} | {k['槽'].get('主') for k in 關們 if k['概念'] == '裝'}
    t前 = {}
    段末 = {}
    現段 = [None]
    人位 = {}
    處們 = set()
    取過 = set()
    價表, 每份們, 部分們, 均分們, 錢不明, 挑過 = ({}, [], [], [], set(), {})
    原到代 = {str(d['原字']): 代 for 代, d in 代號表.items()}
    面 = {原到代.get(S, S): 原到代.get(p, p) for S, p in (r.get('面們') or {}).items()}
    併 = set()
    for i in range(len(事) - 1):
        a0, b0 = (事[i], 事[i + 1])
        if a0['概念'] == '取出' and b0['概念'] == '放入' and a0['槽'].get('起點') and b0['槽'].get('終點') and 吸._同物(a0['槽'].get('物') or '', b0['槽'].get('物') or a0['槽'].get('物') or '') and (b0['槽'].get('量') == a0['槽'].get('量') or b0['槽'].get('量') == '全部') and (not b0['槽'].get('起點')):
            併.add(i + 1)
    for i, 關 in enumerate(事):
        t前[i] = W.t
        c, g = (關['概念'], dict(關['槽']))
        if 現段[0]:
            段末[現段[0]] = W.t
        段 = next((m[1] for m in 關.get('修飾', []) if m[0] == '時段'), None)
        if 段:
            現段[0] = 段
        if i in 併:
            continue
        if 關.get('未實現') and (not (關['未實現'] == '未來' and 問未來)):
            continue
        if 關.get('被動無主') and g.get('主') is None:
            x0 = W.物(g.get('物'), 新=False)
            持 = W.持有者(x0) if x0 else []
            if len(持) != 1:
                W.缺.append('被動無主·持有者不唯一')
                continue
            g['主'] = 持[0]
        x = W.物(g.get('物'))
        if g.get('物') is not None and x is None and (c not in ('移動',)):
            W.缺.append('事件物是統稱（好幾種對得上）')
            continue
        量 = g.get('量')
        值 = None
        if isinstance(量, Fraction):
            值 = _數(量)
        elif isinstance(量, str) and 量.startswith('份:'):
            源 = g.get('給者') if c == '移轉' else g.get('起點') if c == '取出' else g.get('主')
            if 源 and x is None:
                種 = sorted({y for h, y in W.帳 if h == 源})
                x = 種[0] if len(種) == 1 else None
            if not 源 or x is None:
                W.缺.append('分數量·源或物不明')
                continue
            值 = f'{源}.{x} * {_數(Fraction(量[2:]))}'
        elif 量 == '全部':
            源 = g.get('給者') if c == '移轉' else g.get('起點') if c == '取出' else g.get('主')
            if 源 and x is None:
                種 = sorted({y for h, y in W.帳 if h == 源})
                x = 種[0] if len(種) == 1 else None
            if c == '放入' and i > 0 and (事[i - 1]['概念'] == '取出') and (事[i - 1]['槽'].get('量') == '全部'):
                值 = '已扣'
            elif not 源 or x is None:
                W.缺.append('全部·源或物不明')
                continue
            else:
                值 = f'{源}.{x}'
        每群 = next((v for k, v in g.items() if k in ('主', '給者', '收者') and v in 集), None) if 關.get('每') else None
        if c in ('擁有', '裝'):
            h = g.get('主')
            if h is None and g.get('無處'):
                W.缺.append('無處·種類集合')
                continue
            if h is None or x is None or 值 is None:
                W.缺.append('擁有·槽不全')
                continue
            if 每群:
                d = 集[每群]
                if d['成員']:
                    for e in d['成員']:
                        W.關係(f'量({e}, {x}, {值})', 關, t=W.帳.get((e, x), 0))
                        W.記帳(e, x)
                elif d['基數']:
                    W.關係(f"量({h}, {x}, {值} * {_數(d['基數'])})", 關, t=0)
                    W.記帳(h, x)
                else:
                    W.缺.append('每·集合人數不明')
                continue
            if h in 集 and 集[h]['成員']:
                成 = 集[h]['成員']
                W.關係(f'量({h}, {x}, {值})', 關, t=W.帳.get((h, x), 0))
                W.關係(f"加總({h}.{x}, {', '.join((f'{e}.{x}' for e in 成))})")
                W.記帳(h, x)
                for e in 成:
                    W.記帳(e, x)
                continue
            if 關.get('合計'):
                W.缺.append('合計·集合沒讀出')
                continue
            if 關.get('代') and (h, x) in W.帳:
                目 = 關['代'] if 問own else h
                W.事件(f'移轉(外 -> {目}, {x}, {值})', 關)
                W.記帳(目, x)
                continue
            W.關係(f'量({h}, {x}, {值})', 關, t=W.帳[h, x] if (h, x) in W.帳 else 0)
            W.記帳(h, x)
        elif c in ('得', '失'):
            h = g.get('主')
            if 關.get('代') and 問own and (c == '得'):
                h = 關['代']
            if h is None:
                持 = W.持有者(x) if x else []
                h = 持[0] if len(持) == 1 else None
            if h is None or x is None or 值 is None:
                W.缺.append(f'{c}·槽不全')
                continue
            if c == '得' and 吸._原形(str(關.get('動') or '').split()[0] if 關.get('動') else '') in ('add', 'pour') and ((h, x) not in W.帳):
                C們 = [C for C in W.持有者(x) if C in 容器們]
                if len(C們) == 1:
                    h = C們[0]
                elif C們:
                    W.缺.append('加進哪個容器不明')
                    continue
            if c == '失' and (h, x) not in W.帳:
                C們 = [C for C in W.持有者(x) if C in 容器們 and C != h]
                if len(C們) == 1:
                    h = C們[0]
            if 每群:
                d = 集[每群]
                if d['成員']:
                    for e in d['成員']:
                        W.事件(f"移轉({('外 -> ' + e if c == '得' else e + ' -> 外')}, {x}, {值})", 關)
                        W.記帳(e, x)
                elif d['基數']:
                    目 = d.get('頭') if d.get('頭') in 集 and (d.get('頭'), x) in W.帳 else h
                    W.事件(f"重複({_數(d['基數'])}, 移轉({('外 -> ' + 目 if c == '得' else 目 + ' -> 外')}, {x}, {值}))", 關)
                    W.記帳(目, x)
                else:
                    W.缺.append('每·集合人數不明')
                continue
            W.事件(f"移轉({('外 -> ' + h if c == '得' else h + ' -> 外')}, {x}, {值})", 關)
            W.記帳(h, x)
            錢 = W.物('dollar', 新=False)
            if c == '得' and '吸附·買' in (關.get('動概') or []) and 錢 and ((h, 錢) in W.帳):
                p名 = 價表.get(x)
                if p名:
                    W.關係(f'移轉({h} -> 外, {錢}, {值} * {p名})')
                else:
                    錢不明.add(h)
        elif c == '移轉':
            a, b = (g.get('給者'), g.get('收者'))
            if not a or not b or x is None or (值 is None):
                W.缺.append('移轉·槽不全')
                continue
            if 每群:
                d = 集[每群]
                成 = d['成員']
                if not 成:
                    W.缺.append('移轉·每·集合沒成員')
                    continue
                for e in 成:
                    W.事件(f"移轉({(a + ' -> ' + e if 每群 == b else e + ' -> ' + b)}, {x}, {值})", 關)
                    W.記帳(e, x)
                W.記帳(a if 每群 == b else b, x)
                continue
            if 關.get('借出') and 問own:
                continue
            if (a, x) not in W.帳 and (a, x) in 取過:
                a = '外'
            W.事件(f'移轉({a} -> {b}, {x}, {值})', 關)
            W.記帳(a, x)
            W.記帳(b, x)
        elif c in ('放入', '取出') and 問own:
            continue
        elif c in ('放入', '取出'):
            C = g.get('終點') if c == '放入' else g.get('起點')
            主 = g.get('主')
            if C is None and c == '取出' and (x is not None):
                候 = [h for h in W.持有者(x, 除=(主,)) if h in 容器們 or h not in 代號表 or 代號表[h].get('類別') != '人']
                if len(候) == 1:
                    C = 候[0]
                elif not 候 and 主 and ((主, x) in W.帳):
                    continue
            if C is None or x is None or 值 is None:
                W.缺.append(f'{c}·容器不明')
                continue
            if 每群 and 主 in 集:
                d = 集[主]
                k = len(d['成員']) or d['基數']
                if not k:
                    W.缺.append('每·集合人數不明')
                    continue
                W.事件(f"重複({_數(k)}, 移轉({('外 -> ' + C if c == '放入' else C + ' -> 外')}, {x}, {值}))", 關)
                W.記帳(C, x)
                continue
            if 值 == '已扣':
                W.缺.append('全部·放入沒配到取出')
                continue
            if c == '取出' and i + 1 in 併:
                目 = 事[i + 1]['槽']['終點']
                W.事件(f'移轉({C} -> {目}, {x}, {值})', 關)
                W.記帳(C, x)
                W.記帳(目, x)
                continue
            他 = 主 if 主 and (主, x) in W.帳 else '外'
            if c == '取出' and 主 and (他 == '外') and (面.get(C) == 主 or any((e == 主 for e, _ in W.帳))):
                他 = 主
            if c == '放入' and 他 == '外' and ('吸附·搬移' in (關.get('動概') or [])) and ((主, x) not in 取過):
                候 = [h for h in W.持有者(x, 除=(C,)) if h in 容器們]
                if len(候) == 1:
                    他 = 候[0]
                elif 候:
                    W.缺.append('搬移來源不唯一')
                    continue
            if c == '取出' and 主:
                取過.add((主, x))
            W.事件(f"移轉({(他 + ' -> ' + C if c == '放入' else C + ' -> ' + 他)}, {x}, {值})", 關)
            W.記帳(C, x)
            if 他 != '外':
                W.記帳(他, x)
        elif c == '比':
            if g.get('主') == g.get('基'):
                if '差' in g:
                    W.事件(f"移轉(外 -> {g['主']}, {x}, {_數(g['差'])})", 關)
                else:
                    W.事件(f"移轉(外 -> {g['主']}, {x}, {g['主']}.{x} * {_數(g['倍'])})", 關)
                W.記帳(g['主'], x)
                continue
            結 = f"差 {_數(g['差'])}" if '差' in g else f"倍 {_數(g['倍'])}" if '倍' in g else None
            if 結 is None or x is None:
                W.缺.append('比·槽不全')
                continue
            W.關係(f"比較({g['主']}, {g['基']}, {x}, {結})", 關)
            W.記帳(g['主'], x)
        elif c == '倍變':
            h, k = (g.get('主'), Fraction(g['倍']))
            if h is None or x is None:
                W.缺.append('倍變·槽不全')
                continue
            W.事件(f"移轉({('外 -> ' + h if k >= 1 else h + ' -> 外')}, {x}, {h}.{x} * {_數(abs(k - 1))})", 關)
        elif c in ('買', '賣'):
            h, n, p = (g.get('主'), g.get('量'), g.get('單價'))
            if h is None or x is None or (not isinstance(n, Fraction)) or (p is None):
                W.缺.append(f'{c}·槽不全')
                continue
            錢 = W.物('dollar')
            p名 = 價表.get(x) or W.量(_數(Fraction(p)), '單價')
            W.事件(f"移轉({('外 -> ' + h if c == '買' else h + ' -> 外')}, {x}, {_數(n)})", 關)
            W.關係(f"移轉({(h + ' -> 外' if c == '買' else '外 -> ' + h)}, {錢}, {_數(n)} * {p名})")
            W.記帳(h, x)
            W.記帳(h, 錢)
        elif c == '單價':
            價表[x] = W.量(_數(Fraction(g['價'])), f"單價 {g.get('物')}")
        elif c == '每份':
            每份們.append({'類': g.get('類'), '物': x, '量名': W.量(_數(Fraction(g['量'])), f"每個 {g.get('類')}"), '部件': g.get('部件')})
        elif c == '部分':
            if x is None or not isinstance(g.get('量'), Fraction):
                W.缺.append('部分·槽不全')
                continue
            部分們.append({'物': x, '屬': g.get('屬'), '總': g.get('總'), '量名': W.量(_數(g['量']), f"部分 {g.get('屬')}")})
        elif c == '均分':
            a, b = (g.get('給者'), g.get('收者'))
            k = len(集[b]['成員']) or 集[b]['基數'] if b in 集 else None
            if not a or not k:
                W.缺.append('均分·人數不明')
                continue
            if x is None:
                種 = sorted({y for h, y in W.帳 if h == a})
                x = 種[0] if len(種) == 1 else None
            if x is None:
                W.缺.append('均分·物不明')
                continue
            總 = W.量(值, '均分總量') if 值 not in (None, '已扣') and '.' not in str(值) else f'{a}.{x}@t{W.t}'
            每名 = W.量('?', '均分每份')
            k名 = W.量(_數(k), '均分人數')
            W.關係(f'比較({總}, {每名}, {x}, 倍 {k名})', 關)
            W.事件(f'移轉({a} -> 外, {x}, {每名} * {k名})', 關)
            均分們.append({'群': b, '頭': 集[b].get('頭'), '物': x, '每名': 每名})
        elif c == '移動':
            誰, L = (g.get('主'), g.get('終點'))
            if g.get('不明') or 誰 is None or L is None:
                W.缺.append('移動·人數不明')
                continue
            成 = 集[誰]['成員'] or [f'{誰}#{k}' for k in range(int(集[誰]['基數'] or 0))] if 誰 in 集 else [誰]
            if 誰 in 集 and 集[誰].get('頭') in 集 and (not 集[誰]['成員']):
                母 = 集[誰]['頭']
                母成 = 集[母]['成員'] or [f'{母}#{k}' for k in range(int(集[母]['基數'] or 0))]
                過 = 挑過.setdefault(母, [])
                可 = [m for m in 母成 if m not in 過]
                n = int(集[誰]['基數'] or 0)
                if not n or n > len(可) or len({人位.get(m) for m in 可}) > 1:
                    W.缺.append('移動·子群挑不出')
                    continue
                成 = 可[:n]
                過 += 成
            if not 成:
                W.缺.append('移動·集合沒成員')
                continue
            處們.add(L)
            W.t += 1
            for e in 成:
                頭 = 吸._單(str(代號表.get(e, {}).get('原字', e)).split('的')[-1].split('#')[0])
                類 = 吸._所屬部件()[0].get(頭)
                種物 = W.物('people' if 類 in (None, '人') else 頭)
                舊 = 人位.get(e, '外')
                if 舊 == L:
                    continue
                W.關係(f'移動({舊} -> {L}, {種物}, 1)', 關)
                if 舊 != '外':
                    處們.add(舊)
                人位[e] = L
                W.記帳(L, 種物)
        else:
            W.缺.append(f'概念·{c}')
    if 現段[0]:
        段末[現段[0]] = W.t
    t問 = ''
    if 問起始:
        t問 = '@t0'
    elif isinstance(事件點, tuple):
        if 事件點[1] in 段末:
            t問 = f'@t{段末[事件點[1]]}'
        else:
            W.缺.append('問時段·對不到')
    elif isinstance(事件點, int):
        t問 = f'@t{t前.get(事件點, W.t)}'
    elif len(問段) == 1:
        段0 = next(iter(問段))
        if 段0 in 段末:
            t問 = f'@t{段末[段0]}'
        else:
            W.缺.append('問時段·對不到')
    g = 問['槽']
    h = g.get('主') or g.get('終點')
    原x = g.get('物')
    x = W.物(原x, 新=False) if 原x else None
    式 = None
    if 原x and h in 處們 and ((h, W.物('people', 新=False)) in W.帳) and (x is None):
        x = W.物('people', 新=False)

    def 頭(e):
        return 吸._單(str(代號表.get(e, {}).get('原字', e)).split()[-1]) if e else None
    份 = next((p for p in 每份們 if h and 頭(h) == p['類'] and (x == p['物'])), None)
    if h in 錢不明 and x == W.物('dollar', 新=False):
        W.缺.append('買·價錢沒說')
    elif 問.get('每'):
        均 = [p for p in 均分們 if p['物'] == x and (h == p['群'] or (h and p['頭'] and (頭(h) == 吸._單(p['頭']))))]
        if len(均) == 1:
            式 = 均[0]['每名']
        else:
            W.缺.append('問每人·對不到均分')
    elif 問['概念'] == '差問':
        a, b = (g.get('主'), g.get('基'))
        if x is None:
            W.缺.append('差問·物不明')
        else:
            式 = f'{a}.{x}{t問} - {b}.{x}{t問}' if g.get('向') == '多' else f'{b}.{x}{t問} - {a}.{x}{t問}'
    elif 問['概念'] == '部分問':
        p = next((p for p in 部分們 if p['物'] == x), None)
        if p is None or p['屬'] != g.get('屬') or (g.get('不') and p['總'] is None):
            W.缺.append('部分問·對不到')
        elif g.get('不'):
            總名, 餘名 = (W.量(_數(p['總']), '部分的全體'), W.量('?', '部分以外'))
            W.關係(f"加總({總名}, {p['量名']}, {餘名})")
            式 = 餘名
        else:
            式 = p['量名']
    elif 問['概念'] == '事件量問':
        W.缺.append(f"問·{問['概念']}")
    elif 份:
        數們 = [(e, y) for e, y in W.帳 if 吸._單(next((字 for 字, 代 in W.物們.items() if 代 == y)).split()[-1]) == 份['類']]
        if len(數們) == 1:
            式 = f"{數們[0][0]}.{數們[0][1]}{t問} * {份['量名']}"
        elif not 數們 and 份.get('部件'):
            式 = 份['量名']
        else:
            W.缺.append('每份·份數不明')
    elif 問['概念'] in ('擁有', '裝'):
        if 原x is None:
            W.缺.append('問·物沒讀出')
        else:
            種 = [代 for _, 代 in W.種們(原x)] if x is None else [x]
            if h is None:
                持 = sorted({e for e, y in W.帳 if y in 種 and (not (e in 集 and 集[e]['成員']))})
                if len(持) == 1 or (持 and 問.get('合計')):
                    式 = ' + '.join((f'{e}.{y}{t問}' for e in 持 for y in 種 if (e, y) in W.帳))
                else:
                    W.缺.append('問·持有者不明')
            elif h in 集 and 集[h]['成員'] and (not any(((h, y) in W.帳 for y in 種))):
                式 = ' + '.join((f'{e}.{y}{t問}' for e in 集[h]['成員'] for y in 種))
            elif any(((h, y) in W.帳 for y in 種)) or any((p == h and (S, y) in W.帳 for S, p in 面.items() for y in 種)):
                位們 = [h] + [S for S, p in 面.items() if p == h]
                式 = ' + '.join((f'{e}.{y}{t問}' for e in 位們 for y in 種 if (e, y) in W.帳))
            elif not any((e == h for e, _ in W.帳)):
                W.缺.append('問·帳主沒帳')
            else:
                from 常識 import 集合 as _集合
                全 = [y for e, y in W.帳 if e == h]
                上 = [y for y in 全 if 吸._單(原x) in {w for w, _源 in _集合.上位鏈(吸._單(next((字 for 字, 代 in W.物們.items() if 代 == y)).split()[-1]))}]
                if len(上) >= 2 and len(上) == len(全):
                    式 = ' + '.join((f'{h}.{y}{t問}' for y in 上))
                else:
                    W.缺.append('問·上位詞')
    else:
        W.缺.append(f"問·{問['概念']}")
    if 式 is None and (not any((k.startswith('問') for k in W.缺))):
        W.缺.append('問·寫不出')
    名們 = []
    for 代, d in 代號表.items():
        標 = '人' if d.get('類別') == '人' else '位置' if 代 in 處們 else '容器' if 代 in 容器們 else '物'
        名們.append(f"名 {代} = {d['原字']} ; {標}")
    for 代 in sorted({v for k in 關們 for kk, v in k['槽'].items() if kk in 吸._帳主槽 and isinstance(v, str) and (v not in 代號表)} | 處們 - set(代號表) - {'外'}):
        名們.append(f'名 {代} = {代}' + (' ; 位置' if 代 in 處們 else ''))
    for 字, 代 in W.物們.items():
        單位 = next((u for u in _度量 if re.search(f'(?i)\\b{u}s?\\b', q) and (字.split()[-1] in q.lower() or u == 字)), None)
        名們.append(f'名 {代} = {字} ; 起始0' + (f' 單位={單位}' if 單位 else '') + (' 可數 不可分' if 字 == 'people' else ''))
    表 = '\n'.join(名們 + W.行們 + ([f'問 {式}'] if 式 else []))
    return {'表': 表 if 式 and (not W.缺) else None, '缺': W.缺, '路': '帳', '草表': 表}

def 模擬(q):
    w = 寫表(q)
    out = dict(w, 判=None, 值=None, 拒因=None)
    if not w['表']:
        return out
    import 因果模擬 as CS
    try:
        結 = CS.模擬(w['表'])
    except Exception as e:
        out.update(判='例外', 拒因=f'{type(e).__name__}: {str(e)[:120]}')
        return out
    if not 結:
        out.update(判='無結果')
        return out
    r0 = 結[0]
    out.update(判=r0.get('判'), 值=r0.get('值'), 拒因=r0.get('拒因'), 推測=r0.get('推測'))
    return out
