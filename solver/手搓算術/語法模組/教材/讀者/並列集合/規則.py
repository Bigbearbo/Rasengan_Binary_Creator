# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']

def _拆人名(s: str) -> list[str]:
    part = re.sub(',?\\s+and\\s+', ',', s.strip())
    return [p.strip() for p in part.split(',') if p.strip()]

def _判動詞向(verb: str) -> str | None:
    v = verb.lower()
    vt = _表['動詞表']
    for 向 in ('持', '得', '失'):
        if v in vt[向]:
            return 向
    return None

def _寫並列合計(讀者, 句號: int, 句: str, 人名們: list[str], item_raw: str):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：並列合計要恰好一個題給數'
    if len(人名們) < 2:
        return '不歸：並列合計至少兩人'
    物幹 = M._幹(item_raw)
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    x = 數們[0]
    for p in 人名們:
        if (p, 物幹) not in 讀者.見:
            讀者.見.add((p, 物幹))
            xm = 簿.新量名('x')
            簿.量名[xm] = None
            id0 = f'S{句號}.{len(簿.事實) + 1}'
            簿.事實.append(('量', id0, 0, 簿.人號(p), 物號, xm))
            簿.量角色[xm] = {'句': 句號, '文': '', '角色': '起始', '由': []}
            教材.註(簿, id0, _名)
    g = 簿.新量名('g')
    簿.量名[g] = x[2]
    ID = f'S{句號}.{len(簿.事實) + 1}'
    部 = [f'{簿.人號(p)}.{物號}' for p in 人名們]
    簿.事實.append(('加總', ID, 讀者.t, g, 部))
    讀者.登記(句號, x, g, 人名們[0], 物幹, '合計', ID)
    教材.註(簿, ID, _名)
    讀者.物最近 = 物幹
    return None
import 數詞 as _數詞
_人數詞 = {w: v for w, v in _數詞.個.items() if v >= 2}
_人數式 = '\\b(' + '|'.join(sorted(_人數詞, key=len, reverse=True)) + '|\\d+)\\b'

def _寫並列平均(讀者, 句號: int, 句: str, 人名們: list[str], item_raw: str):
    import 教材
    import 每句出事實 as M
    from fractions import Fraction
    數們 = M._數們(句)
    if len(數們) != 1 or len(人名們) < 2:
        return '不歸：並列平均要恰好一個題給數、至少兩人'
    物幹 = M._幹(item_raw)
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    x = 數們[0]
    for p in 人名們:
        if (p, 物幹) not in 讀者.見:
            讀者.見.add((p, 物幹))
            xm = 簿.新量名('x')
            簿.量名[xm] = None
            id0 = f'S{句號}.{len(簿.事實) + 1}'
            簿.事實.append(('量', id0, 0, 簿.人號(p), 物號, xm))
            簿.量角色[xm] = {'句': 句號, '文': '', '角色': '起始', '由': []}
            教材.註(簿, id0, _名)
    均, g = (簿.新量名('均'), 簿.新量名('g'))
    簿.量名[均], 簿.量名[g] = (x[2], None)
    ID = f'S{句號}.{len(簿.事實) + 1}'
    部 = [f'{簿.人號(p)}.{物號}' for p in 人名們]
    簿.事實.append(('加總', ID, 讀者.t, g, 部))
    簿.事實.append(('比較', ID + 'a', 讀者.t, g, 均, 物號, '倍', Fraction(len(人名們))))
    讀者.登記(句號, x, 均, 人名們[0], 物幹, '平均', ID)
    簿.行角色[ID + 'a'] = f'角色=平均×人數 句{句號} n={len(人名們)}'
    教材.註(簿, ID, _名)
    教材.註(簿, ID + 'a', _名)
    讀者.物最近 = 物幹
    讀者.並列平均 = list(getattr(讀者, '並列平均', None) or []) + [{'人': list(人名們), '物': 物幹}]
    return None

def 讀問優先(讀者, q: str):
    群 = _不點名群(讀者)
    r = _不點名群問(讀者, q, 群) if 群 else _平均問(讀者, q)
    if isinstance(r, tuple):
        讀者.簿.問 = r[1]
        return None
    return r or '不歸'

def _帳人們(簿) -> dict:
    帳 = {}
    for f in 簿.事實:
        if f[0] == '量':
            對 = [(f[3], f[4])]
        elif f[0] == '移轉':
            對 = [(f[3], f[5]), (f[4], f[5])]
        elif f[0] == '比較':
            對 = [(str(x).split('@')[0], f[5]) for x in (f[3], f[4]) if str(x).split('@')[0] in 簿.人.values()]
        else:
            continue
        for 人, 物號 in 對:
            if isinstance(人, str) and 人 != '外' and (人 not in 帳.setdefault(物號, [])):
                帳[物號].append(人)
    return 帳

def _平均問(讀者, q: str):
    from fractions import Fraction
    import 每句出事實 as M
    m = re.match(_表['正則']['平均問'], q.strip())
    if not m:
        return None
    簿 = 讀者.簿
    群們 = getattr(讀者, '並列平均', None) or []
    帳 = {k: v for k, v in _帳人們(簿).items() if len(v) >= 2}
    if 群們:
        物們 = {x['物'] for x in 群們}
        if len(物們) != 1:
            return None
        物號 = 簿.物號(next(iter(物們)))
    else:
        if len(帳) != 1:
            問幹 = {'dollar' if w.lower() == 'money' else M._幹(w) for w in re.findall('[A-Za-z]+', q)}
            帳 = {k: v for k, v in 帳.items() if {v2: k2 for k2, v2 in 簿.物.items()}.get(k) in 問幹}
        if len(帳) != 1:
            return None
        物號 = next(iter(帳))
    物 = {v: k for k, v in 簿.物.items()}.get(物號)
    if m['u'] and M._幹(m['u']) != 物:
        return None
    有帳 = 帳.get(物號, [])
    of = (m['of'] or '').strip()
    if not of:
        if 群們:
            if len(群們) != 1:
                return '【規則守門】問 their average，題身有不只一個平均群組（指誰不明）'
            人號們 = [簿.人號(p) for p in 群們[0]['人']]
        else:
            人號們 = list(有帳)
            全員 = {p for v in _帳人們(簿).values() for p in v}
            if 全員 - set(人號們):
                return '【規則守門】問 their average，題身有人沒有這個物的帳（指誰不明）'
    elif re.search(_人數式, of.lower()):
        w = re.search(_人數式, of.lower())[1]
        n = int(w) if w.isdigit() else _人數詞[w]
        if len(有帳) != n:
            return None
        人號們 = list(有帳)
    else:
        人號們 = [簿.人.get(p) for p in _拆人名(of)]
        if len(人號們) < 2 or any((p not in 有帳 for p in 人號們)):
            return None
    if len(人號們) < 2:
        return None
    t = getattr(讀者, 't', 0)
    g, 均 = (簿.新量名('g'), 簿.新量名('均'))
    簿.量名[g] = 簿.量名[均] = None
    ID = f'SQ{len(簿.事實) + 1}'
    簿.事實.append(('加總', ID, t, g, [f'{p}.{物號}' for p in 人號們]))
    簿.事實.append(('比較', ID + 'a', t, g, 均, 物號, '倍', Fraction(len(人號們))))
    簿.行角色[ID] = '角色=問時點成員合計'
    簿.行角色[ID + 'a'] = '角色=問平均'
    import 教材
    教材.註(簿, ID, _名)
    教材.註(簿, ID + 'a', _名)
    return ('量', 均)

def _寫並列合動(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    向 = _判動詞向(m.group('verb'))
    if len(數們) != 1 or 向 not in ('得', '失'):
        return '不歸：不是一起得／一起失一個數'
    人名們 = sorted(讀者.具名人們()) if m.group('names').lower() == 'they' else _拆人名(m.group('names'))
    if len(人名們) < 2 or (m.group('names').lower() == 'they' and len(人名們) != 2):
        return '不歸：一起做的人點不出來'
    簿, 物幹, 部 = (讀者.簿, M._幹(m.group('item')), [])
    for p in 人名們:
        x = 簿.新量名('x')
        簿.量名[x] = None
        讀者.移轉(句號, (None, None, x, '一起，各人多少沒說'), *(('外', p) if 向 == '得' else (p, '外')), 物幹, '收到' if 向 == '得' else '給出')
        教材.註(簿, 簿.事實[-1][1], _名)
        部.append(x)
    g = 簿.新量名('g')
    簿.量名[g] = 數們[0][2]
    ID = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', ID, 0, g, 部))
    讀者.登記(句號, 數們[0], g, '＋'.join(人名們), 物幹, '一起的合計', ID)
    簿.讀懂沒給量 = '一起做的事，各人多少沒說'
    教材.註(簿, ID, _名)
    return None

def _讀並列各自(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：並列各自要恰好一個題給數'
    人名們 = _拆人名(m.group('names'))
    dist = m.group('dist').lower()
    if dist == 'both' and len(人名們) != 2:
        return '【規則守門】both 只能搭配兩個人，不能用於超過兩人的並列主詞'
    verb = m.group('verb').lower()
    向 = _判動詞向(verb)
    if not 向:
        return f'不歸：未收錄的並列動詞（{verb}）'
    物幹 = M._幹(m.group('item'))
    x = 數們[0]
    簿 = 讀者.簿
    過去持 = set(_表.get('過去持動詞') or [])
    for p in 人名們:
        if 向 == '持':
            讀者.量(句號, x, p, 物幹, '持有', t=0 if verb in 過去持 else None)
            教材.註(簿, 簿.事實[-1][1], _名)
        elif 向 == '得':
            讀者.移轉(句號, x, '外', p, 物幹, '收到')
            教材.註(簿, 簿.事實[-1][1], _名)
        else:
            讀者.移轉(句號, x, p, '外', 物幹, '給出')
            教材.註(簿, 簿.事實[-1][1], _名)
    return None

def 讀句(讀者, 句號: int, 句: str):
    s = 句.strip()
    群 = _不點名群(讀者)
    if 群:
        return _讀不點名群(讀者, 句號, s, 群)
    正則 = _表['正則']
    m1 = re.match(正則['並列合計'], s)
    if m1:
        return _寫並列合計(讀者, 句號, s, _拆人名(m1.group('names')), m1.group('item'))
    m_avg = re.match(正則['並列平均'], s)
    if m_avg:
        return _寫並列平均(讀者, 句號, s, _拆人名(m_avg.group('names')), m_avg.group('item'))
    m_rem = re.match(正則['殘段合計'], s)
    if m_rem and 句號 > 0:
        句們 = getattr(讀者, '句們', None) or []
        if 句號 - 1 < len(句們):
            prev = 句們[句號 - 1].strip()
            mp = re.match(正則['純人名句'], prev)
            if mp:
                人名們 = [p.strip() for p in mp.group('names').split(',') if p.strip()] + [m_rem.group('last')]
                return _寫並列合計(讀者, 句號, s, 人名們, m_rem.group('item'))
    m合 = re.match(正則['並列合動'], s)
    if m合:
        return _寫並列合動(讀者, 句號, s, m合)
    m兩 = re.match(正則['並列both給'], s)
    if m兩 and re.search(f"\\b{m兩.group('to')}\\b", (getattr(讀者, '句們', None) or [''])[-1]):
        return '【規則守門】both … give N to 某人：各給 N 還是一共 N 兩種讀法都通，問收方就不猜'
    m2 = re.match(正則['並列各自'], s)
    if m2:
        return _讀並列各自(讀者, 句號, s, m2)
    m3 = re.match(正則['並列缺數守門'], s)
    if m3 and _判動詞向(m3.group('verb')):
        return '【規則守門】並列主詞動作缺少數量，不猜數值'
    m4 = re.match(正則['代詞並列守門'], s)
    if m4 and _判動詞向(m4.group('verb')):
        已有 = sorted({p for p, _ in getattr(讀者, '見', set())})
        if len(已有) < 2:
            return '【規則守門】並列代詞找不到先前提到的成員，不猜主詞'
    return '不歸：不是並列集合句型'
_立群鍵 = ('群', '群均句', '群人均', '群和', '群屬和', '群列')
_問鍵 = ('問均', '問缺', '問和')

def _單(w: str) -> str:
    from 分層 import 詞形
    return 詞形.詞組單數(w.lower()) if w else ''

def _個數(w: str) -> int:
    return int(w) if w.isdigit() else _人數詞[w.lower()]

def _群式(鍵: str, 群: dict | None=None) -> str:
    表 = _表['不點名群']
    式 = 表['句型'][鍵].replace('<列>', 表['列']).replace('<均>', f"(?:{_式(表['平均詞'])})").replace('<序數>', _式(表['序數']))
    for 記, 詞們 in (('<得>', _表['動詞表']['得']), ('<失>', _表['動詞表']['失']), ('<給>', 表['給']), ('<外人>', 表['外人']), ('<群名>', 表['群名'])):
        式 = 式.replace(記, f'(?:{_式(詞們)})')
    if 群:
        式 = 式.replace('<角>', f"(?:{_式(群['角們'])})").replace('<物>', f"(?:{_式(群['物們'])})(?:s|es)?")
    return 式

def _不點名群(讀者):
    if hasattr(讀者, '_不點名群'):
        return 讀者._不點名群
    讀者._不點名群 = None
    句們 = [x.strip() for x in getattr(讀者, '句們', None) or []]
    表 = _表['不點名群']
    中 = [(i, 鍵, m) for i, x in enumerate(句們[:-1]) for 鍵 in _立群鍵 if (m := re.match(_群式(鍵), x))]
    if len(中) != 1 or 中[0][0] != 0:
        return None
    i, 鍵, m = 中[0]
    d = m.groupdict()
    均詞 = f"(?i)\\b(?:{_式(表['平均詞'])}|ratio)\\b"
    if any((re.search(均詞, x) for j, x in enumerate(句們[:-1]) if j != i)):
        return None
    問 = next(((k, mq) for k in _問鍵 if (mq := re.match(_群式(k), 句們[-1]))), None)
    if 問 is None:
        if 鍵 in ('群和', '群屬和') and re.search(均詞, 句們[-1]):
            讀者._不點名群 = {'句': i, '鍵': 鍵, '守門': '【規則守門】不點名群的平均：問平均的問句沒認得，個數不能當資料值'}
        return 讀者._不點名群
    屬, 位, 角 = ((d.get('attr') or '').lower(), (d.get('item') or '').lower(), d['role'].lower())
    if 屬 in 表['率屬性'] or 角 in 表['非份'] or _個數(d['k']) < 1:
        return None
    if 鍵 in ('群均句', '群和') and (not 屬) and (not 位):
        位 = 角
    物們 = {_單(w) for w in (屬, 位, 表['動詞屬性'].get((d.get('v') or '').lower(), '')) if w}
    if not 物們:
        return None
    物們 |= {y for w in 物們 for y in 表['同量'].get(w, [])}
    角單 = _單(角)
    讀者._不點名群 = {'句': i, '鍵': 鍵, '角': 角單, '角們': sorted({角, 角單}), '人數': _個數(d['k']), '物們': sorted(物們), '物': _單(位 or 屬) or sorted(物們)[0], '問': 問[0]}
    return 讀者._不點名群

def _登餘數(讀者, 句號: int, 數們, 用過: set, 主: str, 群: dict):
    for y in 數們:
        if y[0] not in 用過:
            讀者.登記(句號, y, '人數', 主, 群['角'], '人數', '')

def _登列(讀者, 句號: int, 數們, 段, 主: str, 物: str, ID: str) -> list:
    簿, 名們 = (讀者.簿, [])
    for y in 數們:
        if 段[0] <= y[0] < 段[1]:
            名 = 簿.新量名('項')
            簿.量名[名] = y[2]
            讀者.登記(句號, y, 名, 主, 物, '清單項', ID)
            名們.append(名)
    return 名們

def _讀不點名群(讀者, 句號: int, 句: str, 群: dict):
    import 教材
    import 每句出事實 as M
    from fractions import Fraction
    if 句號 < 群['句']:
        return '不歸'
    if 群.get('守門'):
        return 群['守門']
    簿, 物, 主 = (讀者.簿, 群['物'], 群['角'] + '群')
    數們 = M._數們(句)
    if 句號 == 群['句']:
        鍵 = 群['鍵']
        m = re.match(_群式(鍵), 句)
        物號 = 簿.物號(物)
        總 = 簿.新量名('g')
        簿.量名[總] = None
        讀者.見.add((主, 物))
        ID = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('量', ID, 0, 簿.人號(主), 物號, 總))
        簿.量角色[總] = {'句': 句號, '文': '', '角色': '起始', '由': []}
        教材.註(簿, ID, _名)
        if 鍵 == '群列':
            項們 = _登列(讀者, 句號, 數們, m.span('list'), 主, 物, ID + 'a')
            if len(項們) != 群['人數']:
                return '【規則守門】不點名群：列出來的數和個數對不上'
            簿.事實.append(('加總', ID + 'a', 0, 總, 項們))
            用過 = {y[0] for y in 數們 if m.start('list') <= y[0] < m.end('list')}
        else:
            x = next((y for y in 數們 if y[0] == m.start('num')), None)
            if x is None:
                return '【規則守門】不點名群：立群句的數沒讀到'
            用過 = {x[0]}
            if 鍵 in ('群和', '群屬和'):
                簿.量名[總] = x[2]
                讀者.登記(句號, x, 總, 主, 物, '合計', ID)
            else:
                均 = 簿.新量名('均')
                簿.量名[均] = x[2]
                簿.事實.append(('比較', ID + 'a', 0, 總, 均, 物號, '倍', Fraction(群['人數'])))
                讀者.登記(句號, x, 均, 主, 物, '平均', ID + 'a')
        if 簿.事實[-1][1] == ID + 'a':
            簿.行角色[ID + 'a'] = f"角色=平均×個數 句{句號} n={群['人數']}"
            教材.註(簿, ID + 'a', _名)
        _登餘數(讀者, 句號, 數們, 用過, 主, 群)
        讀者.物最近 = 物
        群['帳'], 群['讀過'] = (總, {句號})
        return None
    for 鍵 in _表['不點名群']['順序']:
        m = re.match(_群式(鍵, 群), 句)
        if not m:
            continue
        d = m.groupdict()
        if 鍵 in ('部分', '部分單'):
            if 群['讀過'] != {群['句']} or 群.get('缺') or 群['鍵'] == '群列':
                break
            ID = f'S{句號}.{len(簿.事實) + 1}'
            項們 = _登列(讀者, 句號, 數們, m.span('list'), 主, 物, ID)
            if d.get('k2') and len(項們) != int(d['k2']) or len(項們) + 1 != 群['人數']:
                return '【規則守門】不點名群：部分的個數不對，或缺的不只一個'
            缺 = 簿.新量名('缺')
            簿.量名[缺] = None
            簿.事實.append(('加總', ID, 0, 群['帳'], 項們 + [缺]))
            教材.註(簿, ID, _名)
            群['缺'] = 缺
            _登餘數(讀者, 句號, 數們, {y[0] for y in 數們 if m.start('list') <= y[0] < m.end('list')}, 主, 群)
            群['讀過'].add(句號)
            return None
        起 = next((m.start(k) for k in ('num', 'num2') if d.get(k)))
        x = next((y for y in 數們 if y[0] == 起), None)
        if x is None:
            break
        if d.get('序') and _表['不點名群']['序數'][d['序'].lower()] != 群['人數'] + 1:
            return '【規則守門】不點名群：第幾個和原本個數接不上'
        if 鍵 == '內轉':
            讀者.登記(句號, x, '群內互給', 主, 物, '群內互給', '')
        elif 鍵 in ('得', '加入'):
            讀者.移轉(句號, x, '外', 主, 物, '收到' if 鍵 == '得' else '帶著加入')
        elif 鍵 in ('失', '給外', '離開'):
            讀者.移轉(句號, x, 主, '外', 物, '給出' if 鍵 != '離開' else '帶著離開')
        else:
            d名, 每 = (簿.新量名('d'), 簿.新量名('每'))
            簿.量名[d名], 簿.量名[每] = (None, x[2])
            讀者.t += 1
            ID = f'S{句號}.{len(簿.事實) + 1}'
            簿.事實.append(('比較', ID, 讀者.t, d名, 每, 簿.物號(物), '倍', Fraction(群['人數'])))
            讀者.登記(句號, x, 每, 主, 物, '每人', ID)
            教材.註(簿, ID, _名)
            甲, 乙 = ('外', 簿.人號(主)) if 鍵 == '各得' else (簿.人號(主), '外')
            簿.事實.append(('移轉', ID + 'b', 讀者.t, 甲, 乙, 簿.物號(物), d名))
        if 鍵 != '內轉':
            教材.註(簿, 簿.事實[-1][1], _名)
        _登餘數(讀者, 句號, 數們, {x[0]}, 主, 群)
        群['人數'] += {'加入': 1, '離開': -1}.get(鍵, 0)
        群['讀過'].add(句號)
        return None
    return f'【規則守門】不點名群的平均：這句沒讀懂，合計或個數可能變了：{句[:60]}'

def _不點名群問(讀者, q: str, 群: dict):
    import 教材
    from fractions import Fraction
    if 群.get('守門'):
        return 群['守門']
    m = re.match(_群式(群['問']), q.strip())
    if not m or '帳' not in 群:
        return None
    漏 = [i for i in range(群['句'], len([x for x in 讀者.句們 if x.strip()]) - 1) if i not in 群['讀過']]
    if 漏:
        return f'【規則守門】不點名群的平均：這句沒算進去，合計或個數可能變了：{讀者.句們[漏[0]][:60]}'
    d = m.groupdict()
    泛 = set(_表['不點名群']['泛稱'])
    if any((d.get(k) and _單(d[k]) not in set(群['物們']) | 泛 for k in ('attr', 'u', 'of1'))):
        return '【規則守門】不點名群的平均：問的不是這個量'
    立 = re.findall('[a-z]+', 讀者.句們[群['句']].lower())
    if any((d.get(k) and d[k].lower() not in 立 and (_單(d[k]) not in map(_單, 立)) for k in ('adj', 'adj2'))):
        return '【規則守門】不點名群的平均：問句多了題身沒說的形容詞'
    if d.get('role') and _單(d['role']) not in {群['角']} | set(群['物們']) | 泛:
        return '【規則守門】不點名群的平均：問的不是這一群'
    n = (d.get('n') or '').lower()
    if n and _個數(n) != 群['人數']:
        return '【規則守門】不點名群的平均：問的個數和現在的個數對不上'
    if 群['人數'] < 1:
        return '【規則守門】不點名群的平均：沒有人了'
    簿 = 讀者.簿
    if 群['問'] == '問缺':
        if not 群.get('缺') or (d.get('序') and _表['不點名群']['序數'][d['序'].lower()] != 群['人數']):
            return '【規則守門】不點名群的平均：沒有剛好缺一個，或問的不是缺的那個'
        簿.物註[簿.物號(群['物'])] = '可分'
        if 群['角'] == 'number':
            簿.量註 = dict(getattr(簿, '量註', None) or {}, **{群['缺']: '可負'})
        return ('量', 群['缺'])
    物號 = 簿.物號(群['物'])
    g = 簿.新量名('g')
    簿.量名[g] = None
    ID = f'SQ{len(簿.事實) + 1}'
    簿.事實.append(('加總', ID, 讀者.t, g, [f"{簿.人號(群['角'] + '群')}.{物號}"]))
    簿.行角色[ID] = '角色=問時點群合計'
    教材.註(簿, ID, _名)
    if 群['問'] == '問和':
        return ('量', g)
    簿.物註[物號] = '可分'
    均 = 簿.新量名('均')
    簿.量名[均] = None
    簿.事實.append(('比較', ID + 'a', 讀者.t, g, 均, 物號, '倍', Fraction(群['人數'])))
    簿.行角色[ID + 'a'] = '角色=問平均'
    教材.註(簿, ID + 'a', _名)
    return ('量', 均)
_段快: dict = {}
_數式 = '\\d+(?:\\.\\d+)?'
_名式 = '(?!and\\b)[a-z][a-z-]*'

def _式(詞們) -> str:
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) or '(?!)'

def 段們(句: str) -> list:
    if 句 in _段快:
        return _段快[句]
    out = []
    表 = _表['並列段']
    停 = set(表.get('非名詞') or [])
    for m in re.finditer(f'\\b{_數式} (?:{_名式} )?{_名式}(?:, {_數式} (?:{_名式} )?{_名式})*,? and {_數式} (?:{_名式} )?{_名式}\\b', 句):
        項 = re.findall(f'({_數式}) ((?:{_名式} )?{_名式})', m.group(0))
        if any((w.split()[-1] in 停 for _, w in 項)):
            continue
        out.append({'種': '數物', '成員': [w for _, w in 項], '數': [n for n, _ in 項], '起': m.start(), '訖': m.end()})
    m = re.match(f'^How many ((?:{_名式} )?{_名式}(?:, (?:{_名式} )?{_名式})*,? and (?:{_名式} )?{_名式}) (?=do|does|did|are|were|will|can)', 句)
    if m and (not re.match('(?:more|fewer|less)\\b', m.group(1))):
        項 = [x.strip() for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m.group(1)) if x.strip()]
        if len(項[-1].split()) == 2 and all((len(x.split()) == 1 for x in 項[:-1])):
            頭 = 項[-1].split()[1]
            項 = [f'{x} {頭}' for x in 項[:-1]] + 項[-1:]
        if len(項) >= 2 and (not any((x.split()[-1] in 停 for x in 項))):
            out.append({'種': '物', '成員': 項, '起': m.start(1), '訖': m.end(1)})
    for m in re.finditer('\\b[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+\\b', 句):
        項 = re.findall('[A-Z][a-z]+', m.group(0))
        if 項[0] in set(表.get('非人首字') or []):
            continue
        out.append({'種': '人', '成員': 項, '起': m.start(), '訖': m.end()})
    _段快[句] = out
    return out

def 合計(句: str) -> bool:
    return bool(re.search('(?i)\\b(?:' + _式(_表['並列段'].get('合計詞') or []) + ')\\b', 句))

def 共頭(問句: str) -> bool:
    集 = 物集合(問句) or []
    return len(集) >= 2 and all((len(x.split()) == 2 for x in 集)) and (len({x.split()[1] for x in 集}) == 1)

def 標記(q: str) -> None:
    import 題文正規
    for s in 題文正規.切句(q):
        段們(s.strip())

def 物集合(問句: str) -> list | None:
    for d in 段們(問句.strip()):
        if d['種'] == '物':
            return d['成員']
    return None

def 各自代稱(q: str) -> str:
    import 題文正規
    表 = _表.get('各自代稱') or {}
    if not 表:
        return q
    from 句子成分 import 是人名
    句們 = 題文正規.切句(q)
    if len(句們) < 2:
        return q
    身 = ' '.join(句們[:-1])
    名們 = []
    for w in re.findall('\\b[A-Z][a-z]+\\b', 身):
        if w not in 名們 and 是人名(w, q):
            名們.append(w)
    非首大寫 = {w for s in 句們[:-1] for w in re.findall('(?<!^)(?<![.!?] )\\b[A-Z][a-z]+\\b', s)}
    if len(名們) < 2 or 非首大寫 - set(名們):
        return q
    受 = _式(表.get('受者介詞') or [])
    if 受:
        親 = _式((題文正規.載().get('親屬同位') or {}).get('親屬詞') or ['friend'])
        受片 = f'(?:{受}) (?:(?:his|her|their) (?:{親}) )?'
        名們 = [n for n in 名們 if not all((re.search(f'(?i)\\b{受片}{n}\\b', 身[max(0, m.start() - 30):m.end()]) for m in re.finditer(f'\\b{n}\\b', 身)))]
        if len(名們) < 2:
            return q
    合做 = re.compile(f"(?i)\\b(?:{_式(表.get('合做詞') or [])})\\b")
    不換 = {w.lower() for w in 表.get('不換動詞') or []}
    全名 = ', '.join(名們[:-1]) + f' and {名們[-1]}'
    兩人 = _式(表.get('兩人詞') or [])
    各自 = _式(表.get('各自詞') or [])
    名式 = '|'.join((re.escape(n) for n in 名們))
    後詞 = _式(表.get('人名後各自詞') or [])
    時長 = _式(表.get('時長詞') or [])
    已各 = _式(表.get('已各自詞') or [])
    改 = False
    分數 = _式((題文正規.載().get('各自分數') or {}).get('分數詞') or [])
    for i, s in enumerate(句們[:-1]):
        有數 = re.search('\\d', s) or (分數 != '(?!)' and re.search(f'(?i)\\b(?:{分數}) of their\\b', s))
        if 受 and re.search(f'(?i)\\b{受片}(?:{名式})\\b', s):
            continue
        if not 有數 or (時長 and re.search(f'(?i)\\b(?:for|in) \\S+ (?:{時長})\\b', s)) or (已各 and re.search(f'(?i)\\b(?:{已各})\\b', s)):
            continue
        m前 = re.match('(?i)^((?:then|later|after that|next|finally),?\\s+)?', s)
        前, 身句 = (s[:m前.end()], s[m前.end():])
        新 = None
        m = re.match(f'(?i)^(?:(?P<兩>{兩人})|(?P<各>{各自}))\\s+(?P<v>[a-z]+)\\b', 身句)
        if 合做.search(s):
            if m and (m['各'] or len(名們) == 2) and (not re.match('(?i)each\\b', 身句)):
                句們[i] = 前 + 全名 + ' ' + 身句[m.start('v'):]
                改 = True
            continue
        if m and (m['各'] or len(名們) == 2):
            新 = f"{全名} each {身句[m.start('v'):]}"
        if 新 is None:
            m = re.match(f'^(?:[Bb]oth\\s+)?(?P<a>{名式}) and (?P<b>{名式})\\s+(?:(?P<w>{後詞})\\s+)?(?P<v>[a-z]+)\\b', 身句)
            if m and m['a'] != m['b'] and (m['w'] or 身句[:4].lower() == 'both') and ((m['w'] or '').lower() != 'each'):
                新 = f"{m['a']} and {m['b']} each {身句[m.start('v'):]}"
        if 新 is None and len(re.findall('\\d+', 身句)) == 1:
            m = re.match('^[Tt]hey\\s+(?P<v>[a-z]+)\\b(?P<r>.*?\\d+.*?)\\s+each\\s*\\.$', 身句)
            if m:
                新 = f"{全名} each {m['v']}{m['r']}."
        if 新 is None:
            continue
        if (兩讀 := re.search('\\bto ([A-Z][a-z]+)\\s*\\.?$', 新)) and re.search(f'\\b{兩讀[1]}\\b', 句們[-1]) and re.search('(?i)\\bboth\\b', 身句) and (not re.search('(?i)\\beach\\b', 身句)):
            句們[i] = 前 + 新.replace(' each ', ' both ', 1)
            改 = True
            continue
        v = re.match('(?i)^.*?\\beach\\s+([a-z]+)', 新).group(1).lower()
        if v in 不換:
            continue
        句們[i] = 前 + (新 if 前 else 新[0].upper() + 新[1:])
        改 = True
    return ' '.join(句們) if 改 else q
