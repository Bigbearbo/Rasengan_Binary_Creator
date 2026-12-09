# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 事實旁路 as FB
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'fourth': 4, 'quarter': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_分子 = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}

def _給數(q):
    s = FB.數集(q)
    for m in re.finditer('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent\\b)', q):
        s.add(F(m.group(1)) / 100)
    for m in re.finditer('(?<![\\d./])(\\d+)/(\\d+)(?![\\d/])', q):
        if int(m.group(2)):
            s.add(F(int(m.group(1)), int(m.group(2))))
    for m in re.finditer('(?i)\\b(?:(a|an|one|two|three|four|five|six|seven|eight|nine)[ -])?(half|halves|third|fourth|quarter|fifth|sixth|seventh|eighth|ninth|tenth)s?\\b', q):
        s.add(F(_分子.get((m.group(1) or 'a').lower(), 1), _分母[m.group(2).lower()]))
    return s

def _頭(名):
    return ['# 來源：A1吐表:' + 名 + '（讀英文四十五任：樣板讀法行 → 事實表；計算交因果模擬）']

def _物(碼, 詞, 可分=False):
    return FB.名行(碼, (詞 or '件').strip(), '可分' if 可分 else '可數 不可分')

def _分裝帳(過):
    m = re.match('^分裝帳：總 (\\S+)（([^）]*)）｜每份 (\\S+)（[^：]*：([^／]*)／([^）]*)）$', 過[0])
    if m and len(過) > 1:
        型 = re.match('^(商|進) ＝', 過[1])
        if not 型:
            return (None, ())
        N, 物, K, 容 = (F(m.group(1)), m.group(2) or m.group(4), F(m.group(3)), m.group(5) or '容器')
        上 = 型.group(1) == '進'
        return ([_物('物1', 物), '名 人1 = 帳主 ; 人', f'量 k1 = {FB.字(K)} ; 每 {容} 裝', f'量 n = ? ; {容} 數', f't0 量(人1, 物1, {FB.字(N)})', f"問 {('最小整數' if 上 else '最大整數')} n : n * k1 {('>=' if 上 else '<=')} 人1.物1@t0"], (N, K))
    m = re.match('^分裝帳：(\\S+) 平分成 (\\S+) 份$', 過[0])
    if m and len(過) > 1 and 過[1].startswith('每份'):
        N, K = (F(m.group(1)), F(m.group(2)))
        return ([_物('物1', '件'), '名 人1 = 帳主 ; 人', f'量 k1 = {FB.字(K)} ; 份數', f't0 量(人1, 物1, {FB.字(N)})', '問 人1.物1@t0 / k1'], (N, K))
    return (None, ())

def _總量分配(過):
    m = re.match('^短句：(?:總量|原料)＝(.+)＝[\\d./]+ ', 過[0])
    k = next((re.search('(?:裝|要) ([\\d./]+)$', x) for x in 過[1:3] if re.search('(?:裝|要) ([\\d./]+)$', x)), None)
    所 = next((x for x in 過 if x.startswith('所求：')), '')
    if not m or not k or (not re.search('[⌈⌊]', 所)):
        return (None, ())
    行, 項, 數, i = ([], [], [], 0)
    for 片 in m.group(1).split('＋'):
        p = re.fullmatch('\\s*([\\d./]+) ([^×]+?)(?: × ([\\d./]+) (.+?))?\\s*', 片)
        if not p:
            return (None, ())
        i += 1
        行.append(_物(f'物{i}', p.group(2), 可分=bool(p.group(3))))
        行.append(f't0 量(人1, 物{i}, {FB.字(F(p.group(1)))})')
        數.append(F(p.group(1)))
        if p.group(3):
            i += 1
            行.append(_物(f'物{i}', p.group(4) + ' of ' + p.group(2), 可分=True))
            行.append(f't0 比較(人1.物{i}@t0, 人1.物{i - 1}@t0, 量, 倍 {FB.字(F(p.group(3)))})   # 關=每份')
            數.append(F(p.group(3)))
        項.append(f'人1.物{i}@t0')
    K = F(k.group(1))
    上 = '⌈' in 所
    return (['名 人1 = 帳主 ; 人', f'量 k1 = {FB.字(K)} ; 每份', '量 n = ? ; 份數'] + 行 + [f"問 {('最小整數' if 上 else '最大整數')} n : n * k1 {('>=' if 上 else '<=')} " + ' + '.join(項)], tuple(數) + (K,))

def _量帳(過):
    m = re.match('^量帳（([^／]*)／([^）]*)）$', 過[0])
    if not m or len(過) < 3 or (not 過[1].startswith('起點 ')):
        return (None, ())
    起 = 過[1][3:].strip()
    步們 = [f"起點＝{('S' if 起 == 'x' else 起)} {m.group(2) or '件'}"]
    數 = [] if 起 == 'x' else [F(起)]
    末, 問起 = (None, False)
    for x in 過[2:]:
        if (mm := re.match('^.+ ([+−])([\\d./]+)$', x)):
            步們.append(('＋ ' if mm.group(1) == '+' else '− ') + mm.group(2))
            數.append(F(mm.group(2)))
        elif (mm := re.match('^末量 ([\\d./]+) ＝', x)):
            末 = F(mm.group(1))
            數.append(末)
        elif x.startswith('問起'):
            問起 = True
        elif x.startswith(('問末', '答：')):
            pass
        else:
            return (None, ())
    return (('帳鏈', 步們, dict(主=m.group(1) or None, 末=末, 問起=問起)), tuple(數))

def _兩數比較句(過):
    m = re.match('^兩數比較句：已知 (\\S+)（(S1|S2)），比較句 (\\S+) (\\S+) than (.+?) → 問另一邊', 過[0])
    if not m:
        return (None, ())
    import 英文樣板_A1五十三 as G
    M, 邊, N, c = (F(m.group(1)), m.group(2), F(m.group(3)), m.group(4).lower())
    大, 小 = ('人1', '人2') if c in G._較正 else ('人2', '人1')
    知, 問 = ('人1', '人2') if 邊 == 'S1' else ('人2', '人1')
    return (['名 人1 = 比較句主詞 ; 人', f'名 人2 = {m.group(5).strip()} ; 人', _物('物1', '件'), f't0 量({知}, 物1, {FB.字(M)})', f't0 比較({大}.物1@t0, {小}.物1@t0, 量, 差 {FB.字(N)})', f'問 {問}.物1@t0'], (M, N))

def _分數套分數(過):
    if len(過) < 3 or not (m0 := re.match('^短句：總 ([\\d./]+)$', 過[0])):
        return (None, ())
    m1 = re.match('^([\\d./]+) 是 (.+?) → ', 過[1])
    m2 = re.match('^其中 ([\\d./]+) 是 (.+?) → ', 過[2])
    if not m1 or not m2:
        return (None, ())
    f1, f2 = (F(m1.group(1)), F(m2.group(1)))
    return (['名 人1 = 帳主 ; 人', _物('物1', '全體'), _物('物2', m1.group(2)), _物('物3', m2.group(2)), f't0 量(人1, 物1, {FB.字(F(m0.group(1)))})', f't0 比較(人1.物2@t0, 人1.物1@t0, 量, 倍 {FB.字(f1)})   # 關=部分', f't0 比較(人1.物3@t0, 人1.物2@t0, 量, 倍 {FB.字(f2)})   # 關=部分', '問 人1.物3@t0'], (F(m0.group(1)), f1, f2))

def _其餘分割(過):
    if not (m0 := re.match('^短句：總 ([\\d./]+)$', 過[0])):
        return (None, ())
    部 = [re.match('^部分：(.+?) ([\\d./]+)$', x) for x in 過[1:] if x.startswith('部分：')]
    if not 部 or not all(部) or (not any((x.startswith('其餘＝') for x in 過))):
        return (None, ())
    所 = next((re.match('^所求物：([^\\s（]+)', x) for x in 過 if x.startswith('所求物：')), None)
    行 = ['名 人1 = 帳主 ; 人', _物('物1', 所.group(1) if 所 else '全體')]
    數 = [F(m0.group(1))]
    for i, p in enumerate(部, 2):
        行 += [_物(f'物{i}', p.group(1)), f't0 量(人1, 物{i}, {FB.字(F(p.group(2)))})']
        數.append(F(p.group(2)))
    餘 = len(部) + 2
    行 += [_物(f'物{餘}', '其餘'), f't0 量(人1, 物1, {FB.字(數[0])})', 't0 加總(人1.物1@t0, ' + ', '.join((f'人1.物{i}@t0' for i in range(2, 餘 + 1))) + ')', f'問 人1.物{餘}@t0']
    return (行, tuple(數))

def _屬性個數(過):
    m = re.match('^短句：(.+?)；問 (\\S+) 總和$', 過[0])
    if not m:
        return (None, ())
    項 = [x.split('=') for x in m.group(1).split('；')]
    屬 = {}
    for x in 過[1:]:
        mm = re.match('^(\\S+)：([\\d./]+) 個 × \\S+ ([\\d./]+)（', x)
        if mm:
            屬[mm.group(1)] = F(mm.group(3))
    if not 項 or any((len(p) != 2 or p[0] not in 屬 for p in 項)):
        return (None, ())
    行, 問 = (['名 人1 = 帳主 ; 人'], [])
    for i, (x, n) in enumerate(項, 1):
        行 += [_物(f'物{i}', x), f'量 a{i} = {FB.字(屬[x])} ; {m.group(2)} {x}（常識）', f't0 量(人1, 物{i}, {FB.字(F(n))})']
        問.append(f'a{i} * 人1.物{i}@t0')
    return (行 + ['問 ' + ' + '.join(問)], tuple((F(n) for _, n in 項)))

def _兩數比差(過):
    m = re.match('^兩數比差：([\\d./]+)（.*?）與 ([\\d./]+)（.*?）問 .+ → ([\\d./]+)−([\\d./]+)＝', 過[0])
    if not m:
        return (None, ())
    a, b = (F(m.group(1)), F(m.group(2)))
    大 = '物1' if F(m.group(3)) == a else '物2'
    return (['名 人1 = 帳主 ; 人', _物('物1', '甲量'), _物('物2', '乙量'), f't0 量(人1, 物1, {FB.字(a)})', f't0 量(人1, 物2, {FB.字(b)})', f"問 人1.{大}@t0 - 人1.{('物2' if 大 == '物1' else '物1')}@t0"], (a, b))

def _連續剩餘(過):
    m0 = re.match('^起點 ([\\d./]+)$', 過[0])
    m1 = re.match('^依序 ×\\(1−(.+)\\)$', 過[1]) if len(過) > 1 else None
    if not m0 or not m1:
        return (None, ())
    fs = [F(x) for x in m1.group(1).split(')×(1−')]
    return (('帳鏈', [f'起點＝{m0.group(1)} 件'] + [f'− {FB.字(f)}×現帳' for f in fs], {}), (F(m0.group(1)),) + tuple(fs))

def _前推剩餘(過):
    m0 = re.match('^短句：起點＝([\\d./]+) (.+)$', 過[0])
    if not m0:
        return (None, ())
    import 英文樣板_A1四十七 as G
    步們, 數 = ([f'起點＝{m0.group(1)} {m0.group(2)}'], [F(m0.group(1))])
    for x in 過[1:]:
        if x.startswith(('所求：剩', '答：')):
            continue
        if (mm := re.match('^拿掉 ([\\d./]+) → ', x)):
            步們.append(f'− {mm.group(1)}')
            數.append(F(mm.group(1)))
            continue
        mm = re.match('^(\\S+(?: \\S+)?) ([\\d./]+) → ', x)
        if not mm or '/' not in mm.group(2) or (not re.fullmatch(G._減48, mm.group(1), flags=re.I)) or (mm.group(1).lower() in ('bought', 'buys')):
            return (None, ())
        步們.append(f'− {mm.group(2)}×現帳')
        數.append(F(mm.group(2)))
    return (('帳鏈', 步們, {}), tuple(數))

def _列舉合計(過):
    m = re.match('^列舉合計：(.+)＝[\\d./]+$', 過[0])
    if not m:
        return (None, ())
    項 = [re.fullmatch('([\\d./]+)（([^）]*)）', x.strip()) for x in m.group(1).split('＋')]
    if len(項) < 2 or not all(項):
        return (None, ())
    行 = ['名 人1 = 帳主 ; 人']
    for i, p in enumerate(項, 1):
        行 += [_物(f'物{i}', f'{p.group(2)} 第{i}筆'), f't0 量(人1, 物{i}, {FB.字(F(p.group(1)))})']
    return (行 + ['問 ' + ' + '.join((f'人1.物{i}@t0' for i in range(1, len(項) + 1)))], tuple((F(p.group(1)) for p in 項)))

def _分數鏈(過, r=None):
    樹 = (r or {}).get('分數鏈樹')
    if not 樹:
        return (None, ())
    節 = 樹['節']
    行 = ['名 人1 = 帳主 ; 人', _物('物1', 樹['根物']), f"t0 量(人1, 物1, {FB.字(F(樹['整體']))})"]
    數 = [F(樹['整體'])]
    for k, (名, f, 母, 餘) in enumerate(節, 1):
        行.insert(1 + k, _物(f'物{k + 1}', re.sub('(?i)^(?:are|were|is|was)\\s+', '', 名).strip() or f'第{k}層'))
    for k, (名, f, 母, 餘) in enumerate(節, 1):
        if 餘:
            兄 = [j for j, x in enumerate(節, 1) if x[2] == 母 and j != k]
            if not 兄:
                return (None, ())
            行.append(f't0 加總(人1.物{母 + 1}@t0, ' + ', '.join((f'人1.物{j + 1}@t0' for j in 兄)) + f', 人1.物{k + 1}@t0)')
        else:
            行.append(f't0 比較(人1.物{k + 1}@t0, 人1.物{母 + 1}@t0, 量, 倍 {FB.字(F(f))})   # 關=部分')
            數.append(F(f))
    i = 樹['問']
    母 = 節[i - 1][2]
    行.append(f'問 人1.物{母 + 1}@t0 - 人1.物{i + 1}@t0' if 樹['否'] else f'問 人1.物{i + 1}@t0')
    return (行, tuple(數))

def _率乘量(過):
    m = re.match('^短句：每 (\\S+) 合計 ([\\d./]+)＋([\\d./]+)＝[\\d./]+ (\\S+)；總量 ([\\d./]+) \\S+$', 過[0])
    m2 = re.match('^短句：每天共耗 ([\\d./]+)＋([\\d./]+)＝[\\d./]+ (\\S+)；有 ([\\d./]+)$', 過[0])
    m3 = re.match('^每(\\S+) ([\\d./]+)＋([\\d./]+)$', 過[0])
    if m or m2 or (m3 and len(過) > 1 and (m4 := re.match('^([\\d./]+)÷', 過[1]))):
        if m:
            P, a, b, X, T = (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5))
        elif m2:
            P, a, b, X, T = ('天', m2.group(1), m2.group(2), m2.group(3), m2.group(4))
        else:
            P, a, b, X, T = (m3.group(1), m3.group(2), m3.group(3), '件', m4.group(1))
        return (['名 人1 = 帳主 ; 人', _物('物1', X), f'量 r1 = {FB.字(F(a))} ; 每 {P} 用掉 {X}（甲）', f'量 r2 = {FB.字(F(b))} ; 每 {P} 用掉 {X}（乙）', f't0 量(人1, 物1, {FB.字(F(T))})', '問 人1.物1@t0 / (r1 + r2)'], (F(a), F(b), F(T)))
    m = re.match('^短句：每天 ([\\d./]+) (\\S+)；天數 ([\\d＋]+)$', 過[0])
    if m and len(過) > 1 and (mk := re.match('^所求：[\\d./]+×\\d+×([\\d./]+)＝', 過[1])):
        天 = [F(x) for x in m.group(3).split('＋')]
        k = F(mk.group(1))
        行 = ['名 人1 = 帳主 ; 人', f'量 r1 = {FB.字(F(m.group(1)))} ; 每天 {m.group(2)}']
        行 += [_物(f'物{i}', f'天數 第{i}段') for i in range(1, len(天) + 1)] + [f't0 量(人1, 物{i}, {FB.字(d)})' for i, d in enumerate(天, 1)]
        if k != 1:
            行.append(f'量 k1 = {FB.字(k)} ; 單位換算（常識單位表）')
        return (行 + ['問 r1 * (' + ' + '.join((f'人1.物{i}@t0' for i in range(1, len(天) + 1))) + ')' + (' * k1' if k != 1 else '')], (F(m.group(1)),) + tuple(天))
    m = re.match('^短句：每小時 ([\\d./]+)×([\\d./]+)＝', 過[0])
    if m and len(過) > 2 and (m1 := re.match('^一週：(.+)＝[\\d./]+ 小時$', 過[1])) and (mw := re.match('^所求：[\\d./]+×[\\d./]+×([\\d./]+)＝', 過[2])):
        段 = [re.fullmatch('(\\d+) 天×([\\d./]+) 小時', x) for x in m1.group(1).split('＋')]
        if not all(段):
            return (None, ())
        行 = ['名 人1 = 帳主 ; 人', _物('物1', '機台'), f'量 r1 = {FB.字(F(m.group(1)))} ; 每台每小時產量', f't0 量(人1, 物1, {FB.字(F(m.group(2)))})', f'量 w = {FB.字(F(mw.group(1)))} ; 週數']
        for j, p in enumerate(段, 1):
            行 += [f'量 d{j} = {p.group(1)} ; 一週裡的天數（常識：星期範圍）', f'量 h{j} = {FB.字(F(p.group(2)))} ; 每天小時']
        return (行 + ['問 r1 * 人1.物1@t0 * (' + ' + '.join((f'd{j} * h{j}' for j in range(1, len(段) + 1))) + ') * w'], (F(m.group(1)), F(m.group(2)), F(mw.group(1))) + tuple((F(p.group(2)) for p in 段)))
    m = re.match('^短句：時薪 ([\\d./]+)、門檻 ([\\d./]+)、加班時薪 ([\\d./]+)$', 過[0])
    if m and len(過) > 1 and 過[1].startswith('工時：'):
        R, T, R2 = (F(x) for x in m.groups())
        時們 = [F(x) for x in 過[1][3:].split('、')]
        行 = ['名 人1 = 帳主 ; 人', f'量 r1 = {FB.字(R)} ; 時薪', f'量 T = {FB.字(T)} ; 加班門檻（時）', f'量 r2 = {FB.字(R2)} ; 加班時薪']
        項 = []
        for j, h in enumerate(時們, 1):
            行 += [_物(f'物{j}', f'工時 第{j}段', 可分=True), f't0 量(人1, 物{j}, {FB.字(h)})']
            項.append(f'T * r1 + (人1.物{j}@t0 - T) * r2' if h > T else f'人1.物{j}@t0 * r1')
        return (行 + ['問 ' + ' + '.join(項)], (R, T, R2) + tuple(時們))
    return (None, ())
_造r = {'部分比例·分數鏈': _分數鏈}
_造 = {'差比較·兩數比差': _兩數比差, '部分比例·連續剩餘': _連續剩餘, '單帳鏈·前推剩餘': _前推剩餘, '部分比例·列舉合計': _列舉合計, '總量分配·分裝帳': _分裝帳, '總量分配·總量分配': _總量分配, '單帳鏈·量帳': _量帳, '差比較·兩數比較句': _兩數比較句, '部分比例·分數套分數': _分數套分數, '合計句·其餘分割': _其餘分割, '屬性個數': _屬性個數}

def 表(q, 族名, r):
    f = _造.get(族名) or (_率乘量 if str(族名).startswith('率乘量·') else None)
    if 族名 in _造r:
        f = lambda 過, _g=_造r[族名]: _g(過, r)
    if not f or r.get('status') != 'ok':
        return None
    過 = [str(x) for x in r.get('過程') or r.get('步驟') or []]
    if not 過:
        return None
    x, 數 = f(過)
    if not x:
        return None
    給 = _給數(q)
    if any((F(v) not in 給 for v in 數)):
        return None
    if isinstance(x, tuple):
        return FB.帳鏈表(x[1], 'A1吐表:' + 族名, **x[2])
    return '\n'.join(_頭(族名) + x) + '\n'

def 吐(q, 族名, r):
    try:
        if not FB.吐開():
            return
        t = 表(q, 族名, r)
        if t:
            FB.吐(q, 'A1吐表:' + 族名, t)
    except Exception:
        pass
