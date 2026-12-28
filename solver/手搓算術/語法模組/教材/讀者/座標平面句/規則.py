# -*- coding: utf-8 -*-
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 子表
_名 = '座標平面句'
_設 = json.loads((Path(__file__).parent / '觸發.json').read_text(encoding='utf-8'))
_式快取 = {}

def _式(區: str, 鍵: str):
    k = (區, 鍵)
    if k not in _式快取:
        _式快取[k] = re.compile(_設[區][鍵])
    return _式快取[k]

def _表(簿):
    return 子表.取(簿)

def _單位物(簿):
    u = 簿.物號('unit')
    簿.物註[u] = '可分'
    return u

def _註量可負(簿, 量號: str):
    if hasattr(簿, '量註'):
        簿.量註[量號] = '可負'

def _加問標(讀者, 問型們: list, 量: str | None=None, 拒因: str | None=None, 前插: bool=False):
    標們 = getattr(讀者, '教材問標', None)
    if 標們 is None:
        讀者.教材問標 = []
        標們 = 讀者.教材問標
    項 = {'問型': 問型們}
    if 拒因:
        項['拒因'] = 拒因
    elif 量:
        項['量'] = 量
    if 前插:
        標們.insert(0, 項)
    else:
        標們.append(項)

def _登點(讀者, 句號, 名: str, x字: str, y字: str, 登單點問標: bool=True):
    import 教材
    簿 = 讀者.簿
    表 = _表(簿)
    鍵 = ('點', 名)
    舊x = 表.末('座標', 鍵, 'x')
    if 舊x is not None:
        return (None, f'【規則守門】點 {名} 重複定義座標')
    u = _單位物(簿)
    x量 = 簿.新量名('x')
    y量 = 簿.新量名('y')
    xv, yv = (F(x字), F(y字))
    簿.量名[x量] = xv
    簿.量名[y量] = yv
    _註量可負(簿, x量)
    _註量可負(簿, y量)
    已有 = sum((1 for j, _ in 簿.數格 if j == 句號))
    讀者.登記(句號, (已有 * 2 + 1, 已有 * 2 + 2, xv, x字), x量, 名, 'unit', '座標x', f'S{句號}.{x量}')
    讀者.登記(句號, (已有 * 2 + 2, 已有 * 2 + 3, yv, y字), y量, 名, 'unit', '座標y', f'S{句號}.{y量}')
    表.記('座標', 鍵, 'x', x量, 句號, 物號=u)
    表.記('座標', 鍵, 'y', y量, 句號, 物號=u)
    if 登單點問標:
        讀者.t += 1
        cx = 簿.新量名('cx')
        cy = 簿.新量名('cy')
        簿.量名[cx] = None
        簿.量名[cy] = None
        _註量可負(簿, cx)
        _註量可負(簿, cy)
        idx = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', idx, 讀者.t, cx, x量, u, '等', ''))
        簿.行角色[idx] = f'角色=點{名}的x座標 句{句號}'
        教材.註(簿, idx, _名)
        idy = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', idy, 讀者.t, cy, y量, u, '等', ''))
        簿.行角色[idy] = f'角色=點{名}的y座標 句{句號}'
        教材.註(簿, idy, _名)
        表.記('座標', 鍵, 'cx', cx, 句號, 物號=u)
        表.記('座標', 鍵, 'cy', cy, 句號, 物號=u)
        名式 = re.escape(名)
        _加問標(讀者, [f'\\bx-coordinate\\s+of\\s+point\\s+{名式}\\b'], 量=cx)
        _加問標(讀者, [f'\\by-coordinate\\s+of\\s+point\\s+{名式}\\b'], 量=cy)
        原們 = [k for k in 表.列實體('座標') if not k[1].endswith('_鏡射')]
        if len(原們) == 1:
            _加問標(讀者, ['\\b(?:its|the)\\s+x-coordinate\\b'], 量=cx)
            _加問標(讀者, ['\\b(?:its|the)\\s+y-coordinate\\b'], 量=cy)
            if xv == 0 or yv == 0:
                _加問標(讀者, ['\\bquadrant\\b'], 拒因='【規則守門】點位於座標軸上，不屬於任何象限')
            else:
                q值 = 1 if xv > 0 and yv > 0 else 2 if xv < 0 and yv > 0 else 3 if xv < 0 and yv < 0 else 4
                q量 = 簿.新量名('q')
                q答 = 簿.新量名('qa')
                簿.量名[q量] = F(q值)
                簿.量名[q答] = None
                idq = f'S{句號}.{len(簿.事實) + 1}'
                簿.事實.append(('比較', idq, 讀者.t, q答, q量, u, '等', ''))
                簿.行角色[idq] = f'角色=點{名}象限判定 句{句號}'
                教材.註(簿, idq, _名)
                _加問標(讀者, ['\\bquadrant\\b'], 量=q答)
    return (鍵, None)

def _取點座標(簿, 鍵):
    表 = _表(簿)
    rx = 表.末('座標', 鍵, 'x')
    ry = 表.末('座標', 鍵, 'y')
    if not rx or not ry:
        return None
    return (rx['量號'], ry['量號'])

def _建軸距(讀者, 句號標籤: str, x1量: str, y1量: str, x2量: str, y2量: str, 角色說明: str):
    import 教材
    簿 = 讀者.簿
    xv1, yv1 = (簿.量名.get(x1量), 簿.量名.get(y1量))
    xv2, yv2 = (簿.量名.get(x2量), 簿.量名.get(y2量))
    if None in (xv1, yv1, xv2, yv2):
        return (None, '【規則守門】點座標數值未定，無法判定軸對齊')
    u = _單位物(簿)
    d = 簿.新量名('d')
    簿.量名[d] = None
    讀者.t += 1
    fid = f'{句號標籤}.{len(簿.事實) + 1}'
    if yv1 == yv2:
        大, 小 = (x2量, x1量) if xv2 >= xv1 else (x1量, x2量)
        簿.事實.append(('加總', fid, 讀者.t, 大, [小, d]))
    elif xv1 == xv2:
        大, 小 = (y2量, y1量) if yv2 >= yv1 else (y1量, y2量)
        簿.事實.append(('加總', fid, 讀者.t, 大, [小, d]))
    else:
        return (None, '【規則守門】兩點不在同一水平線或鉛直線上，無法直接套用軸向距離公理')
    簿.行角色[fid] = 角色說明
    教材.註(簿, fid, _名)
    return (d, None)

def _更新雙點距離問標(讀者, 句號):
    簿 = 讀者.簿
    表 = _表(簿)
    if 表.列實體('座標形') or 表.列實體('待形'):
        return
    點們 = [k for k in 表.列實體('座標') if not k[1].endswith('_鏡射')]
    if len(點們) != 2:
        return
    k1, k2 = (點們[0], 點們[1])
    if 表.展開過('雙點距離', f'{k1[1]}|{k2[1]}'):
        return
    表.標展開('雙點距離', f'{k1[1]}|{k2[1]}')
    x1, y1 = _取點座標(簿, k1)
    x2, y2 = _取點座標(簿, k2)
    d, 錯 = _建軸距(讀者, f'S{句號}', x1, y1, x2, y2, f'角色=座標距離({k1[1]},{k2[1]}) 句{句號}')
    距離型 = ['\\bdistance\\s+between\\b', '\\bhow\\s+(?:many\\s+units\\s+apart|far\\s+apart)\\b']
    if 錯:
        _加問標(讀者, 距離型, 拒因=錯, 前插=True)
    else:
        _加問標(讀者, 距離型, 量=d, 前插=True)

def _建鏡射(讀者, 句號, 原鍵, 軸: str):
    import 教材
    簿 = 讀者.簿
    表 = _表(簿)
    原xy = _取點座標(簿, 原鍵)
    if not 原xy:
        return (None, '【規則守門】鏡射句找不到原始點座標')
    原x, 原y = 原xy
    u = _單位物(簿)
    新x = 簿.新量名('rx')
    新y = 簿.新量名('ry')
    簿.量名[新x] = None
    簿.量名[新y] = None
    _註量可負(簿, 新x)
    _註量可負(簿, 新y)
    零 = 簿.新量名('z')
    簿.量名[零] = F(0)
    _註量可負(簿, 零)
    軸小 = 軸.lower()
    讀者.t += 1
    if 軸小 == 'x-axis':
        id1 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', id1, 讀者.t, 新x, 原x, u, '等', ''))
        簿.行角色[id1] = f'角色=鏡射x不變 句{句號}'
        教材.註(簿, id1, _名)
        id2 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('加總', id2, 讀者.t, 零, [原y, 新y]))
        簿.行角色[id2] = f'角色=對x軸鏡射y反號 句{句號}'
        教材.註(簿, id2, _名)
    elif 軸小 == 'y-axis':
        id1 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('加總', id1, 讀者.t, 零, [原x, 新x]))
        簿.行角色[id1] = f'角色=對y軸鏡射x反號 句{句號}'
        教材.註(簿, id1, _名)
        id2 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', id2, 讀者.t, 新y, 原y, u, '等', ''))
        簿.行角色[id2] = f'角色=鏡射y不變 句{句號}'
        教材.註(簿, id2, _名)
    elif 軸小 == 'origin':
        id1 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('加總', id1, 讀者.t, 零, [原x, 新x]))
        簿.行角色[id1] = f'角色=對原點鏡射x反號 句{句號}'
        教材.註(簿, id1, _名)
        id2 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('加總', id2, 讀者.t, 零, [原y, 新y]))
        簿.行角色[id2] = f'角色=對原點鏡射y反號 句{句號}'
        教材.註(簿, id2, _名)
    else:
        return (None, f'【規則守門】不支援的鏡射軸：{軸}')
    新鍵 = ('點', f'{原鍵[1]}_鏡射')
    表.記('座標', 新鍵, 'x', 新x, 句號, 物號=u, 註=f'鏡射:{軸小}')
    表.記('座標', 新鍵, 'y', 新y, 句號, 物號=u, 註=f'鏡射:{軸小}')
    表.記('鏡射', 新鍵, '來源', None, 句號, 註=f'{原鍵[1]}|{軸小}')
    _加問標(讀者, ['\\b(?:new|reflected)\\s+x-coordinate\\b', '\\bx-coordinate\\s+of\\s+the\\s+(?:reflected|new)\\s+point\\b'], 量=新x, 前插=True)
    _加問標(讀者, ['\\b(?:new|reflected)\\s+y-coordinate\\b', '\\by-coordinate\\s+of\\s+the\\s+(?:reflected|new)\\s+point\\b'], 量=新y, 前插=True)
    return (新鍵, None)

def _登形狀面積周長(讀者, 句號, 形鍵, 寬: str, 高: str):
    import 教材
    簿 = 讀者.簿
    表 = _表(簿)
    u = _單位物(簿)
    面積 = 簿.新量名('a')
    周長 = 簿.新量名('p')
    簿.量名[面積] = None
    簿.量名[周長] = None
    讀者.t += 1
    ida = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('率', ida, 讀者.t, 面積, 寬, u, 高))
    簿.行角色[ida] = f'角色=矩形面積({形鍵[1]}) 句{句號}'
    教材.註(簿, ida, _名)
    idp = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', idp, 讀者.t, 周長, [寬, 寬, 高, 高]))
    簿.行角色[idp] = f'角色=矩形周長({形鍵[1]}) 句{句號}'
    教材.註(簿, idp, _名)
    表.記('座標形', 形鍵, '面積', 面積, 句號, 物號=u)
    表.記('座標形', 形鍵, '周長', 周長, 句號, 物號=u)
    _加問標(讀者, ['\\barea\\b'], 量=面積, 前插=True)
    _加問標(讀者, ['\\bperimeter\\b'], 量=周長, 前插=True)

def _成連序三頂點形(讀者, 句號, 形類: str, 形名: str, p1: str, p2: str, p3: str):
    import 教材
    簿 = 讀者.簿
    表 = _表(簿)
    if len(set(形名)) != 4 or list(形名[:3]) != [p1, p2, p3]:
        return '【規則守門】連續三頂點名稱與長方形頂點序不符'
    p4 = 形名[3]
    xy1 = _取點座標(簿, ('點', p1))
    xy2 = _取點座標(簿, ('點', p2))
    xy3 = _取點座標(簿, ('點', p3))
    if not (xy1 and xy2 and xy3):
        return '【規則守門】連續三頂點缺少座標'
    x1v, y1v = (簿.量名[xy1[0]], 簿.量名[xy1[1]])
    x2v, y2v = (簿.量名[xy2[0]], 簿.量名[xy2[1]])
    x3v, y3v = (簿.量名[xy3[0]], 簿.量名[xy3[1]])
    邊1水平 = y1v == y2v and x1v != x2v
    邊1鉛直 = x1v == x2v and y1v != y2v
    邊2水平 = y2v == y3v and x2v != x3v
    邊2鉛直 = x2v == x3v and y2v != y3v
    if not (邊1水平 and 邊2鉛直 or (邊1鉛直 and 邊2水平)):
        return '【規則守門】連續三頂點未構成軸對齊直角'
    s12, 錯 = _建軸距(讀者, f'S{句號}', xy1[0], xy1[1], xy2[0], xy2[1], f'角色=邊{p1}{p2} 句{句號}')
    if 錯:
        return 錯
    s23, 錯 = _建軸距(讀者, f'S{句號}', xy2[0], xy2[1], xy3[0], xy3[1], f'角色=邊{p2}{p3} 句{句號}')
    if 錯:
        return 錯
    u = _單位物(簿)
    s34 = 簿.新量名('s')
    s41 = 簿.新量名('s')
    簿.量名[s34] = None
    簿.量名[s41] = None
    讀者.t += 1
    id1 = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', id1, 讀者.t, s34, s12, u, '等', ''))
    簿.行角色[id1] = f'角色=長方形對邊相等({p3}{p4}={p1}{p2}) 句{句號}'
    教材.註(簿, id1, _名)
    id2 = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', id2, 讀者.t, s41, s23, u, '等', ''))
    簿.行角色[id2] = f'角色=長方形對邊相等({p4}{p1}={p2}{p3}) 句{句號}'
    教材.註(簿, id2, _名)
    if 形類 == 'square':
        id3 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', id3, 讀者.t, s12, s23, u, '等', ''))
        簿.行角色[id3] = f'角色=正方形鄰邊相等 句{句號}'
        教材.註(簿, id3, _名)
    形鍵 = ('形', 形名)
    表.記('座標形', 形鍵, '寬', s12, 句號, 物號=u, 註=形類)
    表.記('座標形', 形鍵, '高', s23, 句號, 物號=u, 註=形類)
    _登形狀面積周長(讀者, 句號, 形鍵, s12, s23)
    for (a, b), 邊量 in (((p1, p2), s12), ((p2, p3), s23), ((p3, p4), s34), ((p4, p1), s41)):
        邊名 = ''.join(sorted((a, b)))
        表.記('座標邊', ('邊', 邊名), '長', 邊量, 句號, 物號=u, 註=形名)
        _加問標(讀者, [f'\\b(?:side\\s+)?(?:{a}{b}|{b}{a})\\b'], 量=邊量, 前插=True)
    return None

def _成四頂點形(讀者, 句號, 形類: str, 形名: str, 頂點鍵們):
    import 教材
    簿 = 讀者.簿
    表 = _表(簿)
    值集 = set()
    xs = {}
    ys = {}
    for pk in 頂點鍵們:
        xq, yq = _取點座標(簿, pk)
        xv, yv = (簿.量名[xq], 簿.量名[yq])
        值集.add((xv, yv))
        xs.setdefault(xv, xq)
        ys.setdefault(yv, yq)
    if len(xs) != 2 or len(ys) != 2 or len(值集) != 4:
        return '【規則守門】四個頂點無法構成軸對齊長方形／正方形'
    x小值, x大值 = sorted(xs.keys())
    y小值, y大值 = sorted(ys.keys())
    u = _單位物(簿)
    寬 = 簿.新量名('w')
    高 = 簿.新量名('h')
    簿.量名[寬] = None
    簿.量名[高] = None
    讀者.t += 1
    idw = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', idw, 讀者.t, xs[x大值], [xs[x小值], 寬]))
    簿.行角色[idw] = f'角色=矩形寬 句{句號}'
    教材.註(簿, idw, _名)
    idh = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', idh, 讀者.t, ys[y大值], [ys[y小值], 高]))
    簿.行角色[idh] = f'角色=矩形高 句{句號}'
    教材.註(簿, idh, _名)
    if 形類 == 'square':
        ids = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', ids, 讀者.t, 寬, 高, u, '等', ''))
        簿.行角色[ids] = f'角色=正方形長寬相等 句{句號}'
        教材.註(簿, ids, _名)
    形鍵 = ('形', 形名)
    表.記('座標形', 形鍵, '寬', 寬, 句號, 物號=u, 註=形類)
    表.記('座標形', 形鍵, '高', 高, 句號, 物號=u, 註=形類)
    _登形狀面積周長(讀者, 句號, 形鍵, 寬, 高)
    return None

def 讀(讀者, 句號, 句: str):
    s = 句.strip()
    簿 = 讀者.簿
    表 = _表(簿)
    for 鍵名 in ('雙點座標', '雙點內嵌'):
        m = _式('句型', 鍵名).match(s)
        if m:
            _, 錯 = _登點(讀者, 句號, m['p1'], m['x1'], m['y1'])
            if 錯:
                return 錯
            _, 錯 = _登點(讀者, 句號, m['p2'], m['x2'], m['y2'])
            if 錯:
                return 錯
            _更新雙點距離問標(讀者, 句號)
            return None
    m = _式('句型', '連序三頂點').match(s)
    if m:
        p1, p2, p3 = (m['p1'], m['p2'], m['p3'])
        for pn, xn, yn in ((p1, m['x1'], m['y1']), (p2, m['x2'], m['y2']), (p3, m['x3'], m['y3'])):
            _, 錯 = _登點(讀者, 句號, pn, xn, yn, 登單點問標=False)
            if 錯:
                return 錯
        return _成連序三頂點形(讀者, 句號, m['形'].lower(), m['名'], p1, p2, p3)
    m = _式('句型', '續連序頂點').match(s)
    if m:
        p3 = m['p3']
        形名 = m['名']
        _, 錯 = _登點(讀者, 句號, p3, m['x3'], m['y3'], 登單點問標=False)
        if 錯:
            return 錯
        if len(形名) == 4 and 形名[2] == p3:
            return _成連序三頂點形(讀者, 句號, m['形'].lower(), 形名, 形名[0], 形名[1], p3)
        return '【規則守門】續接頂點與長方形頂點序不符'
    m = _式('句型', '多頂點形').match(s)
    if m:
        形類 = m['形'].lower()
        形名 = m['名'] or f"{形類}#{len(表.列實體('座標形')) + len(表.列實體('待形')) + 1}"
        點配 = list(re.finditer('(?P<n>[A-Z])?\\s*\\(\\s*(?P<x>-?\\d+(?:\\.\\d+)?)\\s*,\\s*(?P<y>-?\\d+(?:\\.\\d+)?)\\s*\\)', m['點串']))
        頂點鍵們 = []
        for idx, pm in enumerate(點配, 1):
            pn = pm['n'] or f'{形名}_V{idx}'
            pk, 錯 = _登點(讀者, 句號, pn, pm['x'], pm['y'], 登單點問標=False)
            if 錯:
                return 錯
            頂點鍵們.append(pk)
        if len(頂點鍵們) == 4:
            return _成四頂點形(讀者, 句號, 形類, 形名, 頂點鍵們)
        if len(頂點鍵們) == 3:
            表.記('待形', ('形', 形名), '待補', None, 句號, 註=f'{形類}|' + ','.join((k[1] for k in 頂點鍵們)))
            return None
        return '【規則守門】四頂點句需要四個頂點座標'
    m = _式('句型', '續頂點').match(s)
    if m:
        待形們 = 表.列實體('待形')
        if 待形們:
            待鍵 = 待形們[-1]
            紀錄 = 表.末('待形', 待鍵, '待補')
            if 紀錄 and 紀錄.get('註'):
                形類, 點名串 = 紀錄['註'].split('|', 1)
                前點們 = [('點', p) for p in 點名串.split(',') if p]
                if len(前點們) == 3:
                    pn = m['n'] or f'{待鍵[1]}_V4'
                    pk, 錯 = _登點(讀者, 句號, pn, m['x'], m['y'], 登單點問標=False)
                    if 錯:
                        return 錯
                    表.記('待形', 待鍵, '待補', None, 句號, 註='')
                    return _成四頂點形(讀者, 句號, 形類, 待鍵[1], 前點們 + [pk])
    m = _式('句型', '點鏡射同句').match(s)
    if m:
        名 = m['名'] or f"點#{len(表.列實體('座標')) + 1}"
        原鍵, 錯 = _登點(讀者, 句號, 名, m['x'], m['y'])
        if 錯:
            return 錯
        _, 錯 = _建鏡射(讀者, 句號, 原鍵, m['軸'])
        return 錯
    m = _式('句型', '單點座標').match(s)
    if m:
        if m['點前']:
            名 = m['名'] or f"點#{len(表.列實體('座標')) + 1}"
        else:
            名 = re.sub('(?i)^(?:a|an|the)\\s+', '', m['地'].strip())
        _, 錯 = _登點(讀者, 句號, 名, m['x'], m['y'])
        if 錯:
            return 錯
        _更新雙點距離問標(讀者, 句號)
        return None
    m = _式('句型', '鏡射句').match(s)
    if m:
        if m['名']:
            原鍵 = ('點', m['名'])
            if not _取點座標(簿, 原鍵):
                return f"【規則守門】鏡射句找不到點 {m['名']}"
        else:
            原點們 = [k for k in 表.列實體('座標') if not k[1].endswith('_鏡射')]
            if len(原點們) != 1:
                return '【規則守門】鏡射句未指明是哪一個點'
            原鍵 = 原點們[0]
        _, 錯 = _建鏡射(讀者, 句號, 原鍵, m['軸'])
        return 錯
    m = _式('句型', '象限前問').match(s)
    if m and 表.列實體('座標'):
        名 = m['名'] or ''
        表.記('座標問', ('問', '象限'), '待問', None, 句號, 註=名)
        return None
    return '不歸'

def 讀問(讀者, 問句: str):
    import 教材問句讀者
    return 教材問句讀者.讀問(讀者, 問句)
