# -*- coding: utf-8 -*-
from __future__ import annotations
import 數詞 as _數詞表
from fractions import Fraction as F
import json
import math
import os
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
for _p in (HERE, HERE / '常識', HERE / '工具', HERE / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.append(str(_p))
帳檔 = HERE / '分層' / '三線回饋帳.jsonl'
LOGIC目錄 = Path(os.environ.get('三線_LOGIC目錄', '__internal__/logic139'))
G1目錄 = Path(os.environ.get('三線_G1目錄', '__internal__/g1a88'))
G1工人 = HERE / '三線_G1工人.py'

def 開():
    return os.environ.get('三線合併', '1') != '0'

def _句們(題文):
    try:
        import 混合入口 as H
        j = H.規則接頭('三線', 題文)
        return [{'句號': r['句號'], '原文': r['原文'], '狀態': r['狀態']} for r in j['句']]
    except Exception:
        ss = [s for s in re.split('(?<=[.!?])\\s+', str(題文).strip()) if s]
        return [{'句號': i + 1, '原文': s, '狀態': '?'} for i, s in enumerate(ss)]
_數字詞 = {**_數詞表.一到(12), 'half': _數詞表.倍數詞['half'], 'twice': _數詞表.倍數詞['twice'], 'dozen': _數詞表.倍['dozen']}

def _數們(s):
    out = [F(x.replace(',', '')) for x in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', s)]
    for w, v in _數字詞.items():
        if re.search(f'\\b{w}\\b', s.lower()):
            out.append(F(v))
    return out

def _句號(句們, 值, 用過=()):
    hit = [r['句號'] for r in 句們 if 值 in _數們(r['原文'])]
    for h in hit:
        if (h, 值) not in 用過:
            return h
    return hit[0] if hit else None

def _片段(句, 值):
    if not 句:
        return ''
    for p in re.split(',\\s*|\\s+and\\s+|;\\s*', 句):
        if 值 is not None and 值 in _數們(p):
            return p.strip().rstrip('.?!')
    return 句.strip().rstrip('.?!')

def _單(w):
    w = str(w or '').strip()
    if not w:
        return w
    try:
        import 關係列
        ws = w.split()
        return ' '.join(ws[:-1] + [關係列._單(ws[-1])])
    except Exception:
        return w.rstrip('s')

def _修飾(問句):
    s = 問句.lower()
    if re.search('\\bat least\\b|\\bminimum\\b|\\bfewest\\b|\\bneeded\\b|\\bneed\\b', s):
        return '至少'
    if re.search('\\bat most\\b|\\bmaximum\\b|\\bfull\\b|\\bcomplete\\b', s):
        return '至多'
    return ''
_碼 = re.compile('(人\\d+|物\\d+)')

def _讀名(表文):
    名 = {}
    for l in 表文.splitlines():
        m = re.match('名\\s+(\\S+)\\s*=\\s*([^;]+?)\\s*;\\s*(.*)$', l.strip())
        if m:
            名[m.group(1)] = (m.group(2).strip(), m.group(3).strip())
    return 名

def _行角色(l):
    k = re.match('t\\d+(?:\\.\\d+)?\\s+(\\S+?)\\(', l)
    k = k.group(1) if k else ''
    if k == '量':
        return '量·持有'
    if k == '移轉':
        return '移轉·失' if re.search('人\\d+\\s*->\\s*外', l) else '移轉·得' if '外 ->' in l else '移轉·量'
    if k == '比較':
        if '關=每份' in l:
            return '比率·每份'
        return '比較·倍數' if ' 倍 ' in l else '比較·差'
    if k == '加總':
        return '組成·全體'
    return k or '?'

def _格自表(表文, 句們=None, 來源=None):
    名 = _讀名(表文)
    格們, 用過 = ([], set())
    src = {s.get('line'): s for s in 來源 or []}
    for n, l in enumerate(表文.splitlines(), 1):
        t = l.split('#')[0].strip()
        if not t or t.startswith(('名 ', '量 ')):
            continue
        if t.startswith('問'):
            m = re.match('問\\s+(人\\d+)\\.(物\\d+)\\s*@?\\s*(t\\d+)?', t)
            子問 = re.fullmatch('問\\s+([^\\s.@]+)\\.([^\\s.@]+)\\s*@\\s*(t\\d+\\.\\d+)', t)
            子序未明 = bool(re.search('@\\s*t\\d+\\.\\d+', t))
            if 子問 and 子問.group(1) in 名 and (子問.group(2) in 名):
                m = 子問
                子序未明 = False
            elif 子序未明:
                m = None
            主, 物 = (m.group(1), m.group(2)) if m else (None, None)
            問句 = 句們[-1]['原文'] if 句們 else ''
            格們.append({'格': f'g{len(格們) + 1}', '句號': 句們[-1]['句號'] if 句們 else None, '片段': 問句.rstrip('?'), '角色': '問', '主': 名.get(主, (主,))[0], '量': None, '單位': 名.get(物, (物,))[0], '標': 名.get(物, ('', ''))[1], '時點': None if 子序未明 else m.group(3) if m and m.group(3) else '末', '狀態': '(疑 子序所求未支援)' if 子序未明 else '定', '行': t, '修飾': _修飾(問句)})
            continue
        剝 = re.sub('(人|物|x|r|q|n)\\d+(=)?|t\\d+(?:\\.\\d+)?|@', ' ', t)
        值們 = [v for v in _數們(剝)]
        角 = _行角色(l)
        碼們 = _碼.findall(t)
        主 = next((名[c][0] for c in 碼們 if c.startswith('人') and c in 名), '外' if '外' in t else None)
        物們 = [名[c][0] for c in 碼們 if c.startswith('物') and c in 名]
        單位 = '/'.join(dict.fromkeys(物們)) if 角 == '比率·每份' else 物們[0] if 物們 else None
        值 = 值們[-1] if 值們 else None
        if 句們:
            h = _句號(句們, 值, 用過) if 值 is not None else None
            用過.add((h, 值))
            句 = next((r['原文'] for r in 句們 if r['句號'] == h), '')
        else:
            h, 句 = (src.get(n, {}).get('origin', {}).get('event_id') if 來源 else None, '')
        格們.append({'格': f'g{len(格們) + 1}', '句號': h, '片段': _片段(句, 值), '角色': 角, '主': 主, '量': str(值) if 值 is not None else None, '單位': 單位, '時點': t.split()[0], '狀態': '定', '行': t})
    return (名, 格們)

def _得失():
    try:
        p = HERE / '英文階梯' / '概念表_分' / '移轉_得失.jsonl'
        out = {}
        for l in open(p, encoding='utf-8'):
            x = json.loads(l)
            for w in x.get('字們') or x.get('例字') or []:
                out[w] = x['詞']
            if x.get('字'):
                out[x['字']] = x.get('方向') or x['詞']
        return out
    except Exception:
        return {}

def _錢(物):
    return str(物 or '').lower().rstrip('s') in ('dollar', '$', 'money', 'cent', 'buck', 'usd')
_持有動 = {'has', 'have', 'had', 'owns', 'own', 'are', 'is', 'were', 'was', 'collected', 'contains'}

def _退一步格(題文, 句們, 理由):
    import 事實旁路 as FB
    try:
        列們 = FB.拆量列們(題文)
    except Exception:
        列們 = []
    格們, 用過 = ([], set())
    for r in 列們:
        try:
            v = F(str(r['值']).replace(',', ''))
        except (ValueError, ZeroDivisionError):
            continue
        h = _句號(句們, v, 用過)
        用過.add((h, v))
        句 = next((x['原文'] for x in 句們 if x['句號'] == h), '')
        動 = str(r.get('動') or '').lower()
        主 = re.sub('^(?:A|An|The|Each|Every)\\s+', '', str(r.get('主') or '')).strip() or '帳主'
        主 = '帳主' if 主.lower() in ('there', 'he', 'she', 'they', 'it') else 主
        if re.search(f"\\b(?:ordered|requested|reserved|planned|expected|intended|meant|hoped|wanted)\\b(?:\\s+to\\s+[a-z]+)?\\s+(?:\\$\\s*)?{re.escape(str(r.get('值')))}\\b", 句, re.I):
            角, 狀 = ('計畫·訂購', '定')
        elif 動 in _持有動 and (not re.search('\\b(?:each|every|per)\\b', 句, re.I)):
            角, 狀 = ('量·持有', '定')
        elif _方向(動) and (not re.search('\\b(?:each|every|per)\\b', 句, re.I)):
            角, 狀 = (_方向(動), '定')
            if _錢(r.get('物')) and re.search(f"\\bfor\\s+(?:\\$\\s*)?{re.escape(str(r.get('值')))}\\b", 句) and (角 == '移轉·得'):
                角 = '移轉·失'
        else:
            角, 狀 = ('?', f"(疑 歧義 S{h} 候選 {動 or '動詞'})")
        時 = '末' if 角 == '量·持有' and re.search('\\b(?:left|now|remaining|still)\\b', 句, re.I) else 't0'
        單 = _單(str(r.get('物') or '')) or None
        收 = {}
        m2 = re.search(f"\\b(?:gives|gave|hands|handed|sends|sent|brings|brought)\\s+(?:the\\s+|a\\s+|an\\s+)?([A-Za-z]+)\\s+{re.escape(str(r.get('值')))}\\s+(?:more\\s+|extra\\s+)?([A-Za-z]+)", 句, re.I)
        if 角 == '移轉·失' and 狀 == '定' and m2 and (m2.group(1).lower() not in ('away', 'back', 'out', 'each', 'every', 'all')):
            收方 = m2.group(1)
            收方 = '帳主' if 收方.lower() in ('her', 'him', 'them', 'me', 'us') else 收方
            收 = {'收方': 收方}
            單 = _單(m2.group(2))
        格們.append({'格': f'g{len(格們) + 1}', '句號': h, '片段': _片段(句, v), '角色': 角, '主': 主, '量': str(v), '單位': 單, '時點': 時, '狀態': 狀, '行': None, **收})
    for x in 句們:
        if _每份乘份數意見(x, 題文):
            for g in 格們:
                if g['句號'] == x['句號'] and _定(g):
                    g['狀態'] = f"(疑 每份 S{x['句號']} 候選 每份×份數)"
    for x in 句們:
        s = x['原文']
        if s.rstrip().endswith('?') or _數們(s) or any((g['句號'] == x['句號'] for g in 格們)):
            continue
        動們 = [w for w in re.findall('[A-Za-z]+', s) if _方向(w)] + re.findall('\\b(?:refund\\w*|return\\w*|back)\\b', s, re.I)
        if 動們:
            格們.append({'格': '', '句號': x['句號'], '片段': s.rstrip('.!'), '角色': '?', '主': None, '量': None, '單位': None, '時點': None, '狀態': f"(缺 事實 (事件無數 {動們[0]}) S{x['句號']})", '行': None})
    容器名 = None
    for x in 句們:
        m = re.search('\\b(?:placed|put|stored|moved|packed|loaded|kept)\\s+all\\s+(?:of\\s+)?(?:the\\s+|its\\s+|their\\s+)?(?:delivered|received|new|purchased|arrived)\\s+([a-z]+)\\s+(?:in|into|inside)\\s+(?:its|the|a|their)\\s+(?:previously\\s+|formerly\\s+|once\\s+)?empty\\s+([a-z]+(?:\\s+[a-z]+)?)\\b', x['原文'], re.I)
        if not m:
            continue
        物 = _單(m.group(1))
        得們 = [g for g in 格們 if g['角色'] == '移轉·得' and g['單位'] == 物 and _定(g)]
        if len(得們) != 1:
            continue
        容器名 = m.group(2).lower()
        得們[0]['名量'] = '實收'
        格們.append({'格': '', '句號': x['句號'], '片段': 'previously empty ' + 容器名, '角色': '量·持有', '主': 容器名, '量': '0', '單位': 物, '時點': 't0', '狀態': '定', '行': None, '容器': True})
        格們.append({'格': '', '句號': x['句號'], '片段': m.group(0), '角色': '移轉·失', '主': 得們[0]['主'], '收方': 容器名, '量': '@實收', '單位': 物, '時點': 't0', '狀態': '定', '行': None})
    for x in 句們:
        for v in _數們(x['原文']):
            if (x['句號'], v) not in 用過 and (not x['原文'].rstrip().endswith('?')):
                格們.append({'格': f'g{len(格們) + 1}', '句號': x['句號'], '片段': _片段(x['原文'], v), '角色': '?', '主': None, '量': str(v), '單位': None, '時點': None, '狀態': f"(缺 事實 (數 {v}) S{x['句號']})", '行': None})
                用過.add((x['句號'], v))
    問 = 句們[-1] if 句們 and 句們[-1]['原文'].rstrip().endswith('?') else None
    if 問:
        m = re.search('how (?:many|much)\\s+(?:(?:more|full|empty|whole|complete)\\s+)?(\\w+)', 問['原文'], re.I)
        單 = _單(m.group(1)) if m else None
        問主 = '帳主'
        if 容器名 and re.search(f'\\b(?:in|inside)\\s+(?:the|its|their)\\s+(?:[a-z]+\\s+)?{re.escape(容器名.split()[-1])}\\b', 問['原文'], re.I):
            問主 = 容器名
        格們.append({'格': f'g{len(格們) + 1}', '句號': 問['句號'], '片段': 問['原文'].rstrip('?'), '角色': '問', '主': 問主, '量': None, '單位': 單, '時點': 't0' if re.search('\\b(?:at first|at the (?:beginning|start)|originally|initially|to (?:begin|start) with|in the beginning)\\b', 問['原文'], re.I) else '末', '狀態': '定' if 單 else f"(疑 問法 S{問['句號']} 候選 所求式)", '行': None, '修飾': _修飾(問['原文'])})
        for v in _數們(問['原文']):
            格們.insert(-1, {'格': f'g{len(格們) + 1}', '句號': 問['句號'], '片段': _片段(問['原文'], v), '角色': '?', '主': None, '量': str(v), '單位': None, '時點': None, '狀態': f"(缺 事實 (數 {v}) S{問['句號']})", '行': None})
    for i, g in enumerate(格們, 1):
        g['格'] = f'g{i}'
    return 格們

def _each句衝突(句們, 格們, 題文):
    for x in 句們:
        改 = _每份乘份數意見(x, 題文)
        if not 改:
            continue
        有 = sorted(((g['角色'], F(str(g['量'])), _單(g.get('單位') or '')) for g in 格們 if g.get('句號') == x['句號'] and g['角色'] != '問' and (g.get('量') is not None)))
        要 = sorted(((o['角色'], F(o['量']), _單(o['單位'] or '')) for o in 改))
        if 有 != 要:
            return x['句號']
    return None

def 事實表(題文):
    句們 = _句們(題文)
    import 關係列
    try:
        表, 列 = 關係列.表(題文)
    except Exception as e:
        表, 列 = (None, f'例外 {type(e).__name__}')
    if 表:
        名, 格們 = _格自表(表, 句們)
        衝 = _each句衝突(句們, 格們, 題文)
        if not 衝:
            return {'句們': 句們, '格們': 格們, '表': 表, '名': 名, '主讀': '關係列', '主讀拒因': ''}
        列 = f'each 句跟關係列讀法不同（S{衝}）→ 退一步'
    格們 = _退一步格(題文, 句們, 列)
    return {'句們': 句們, '格們': 格們, '表': None, '名': {}, '主讀': '拆量列（退一步）', '主讀拒因': 列}

def _定(g):
    return g.get('狀態') == '定'

def _含子序(表文):
    return isinstance(表文, str) and any((re.search('(?:^|\\s)t\\d+\\.\\d+\\s|@\\s*t\\d+\\.\\d+', line.split('#', 1)[0].strip()) for line in 表文.splitlines()))

def _格含子序(格們):
    return any((_含子序(g.get('行')) or re.fullmatch('t\\d+\\.\\d+', str(g.get('時點') or '')) for g in 格們))

def 表自格(格們, 名=None):
    if _格含子序(格們):
        return None
    人, 物 = ({}, {})
    標 = {v[0]: v[1] for v in (名 or {}).values()}
    具名 = {g.get('主') for g in 格們 if _定(g) and (not g.get('併入')) and (g.get('主') not in (None, '帳主', '外')) and (not g.get('容器'))}
    唯一 = next(iter(具名)) if len(具名) == 1 else None
    if 唯一 is None:
        存主 = {g.get('主') for g in 格們 if _定(g) and (not g.get('併入')) and (g['角色'] == '量·持有') and (g.get('時點') != '末') and (not g.get('容器'))}
        if len(存主) == 1 and next(iter(存主)) not in (None, '帳主', '外') and all((g.get('收方') == next(iter(存主)) for g in 格們 if _定(g) and (not g.get('併入')) and g['角色'].startswith('移轉') and (g.get('主') not in (next(iter(存主)), '帳主')))):
            唯一 = next(iter(存主))

    def 人碼(x):
        x = x or '帳主'
        if x == '帳主' and 唯一:
            x = 唯一
        return 人.setdefault(x, f'人{len(人) + 1}')

    def 物碼(x):
        return 物.setdefault(x, f'物{len(物) + 1}')
    行, 時, 問行, 末行, 問餘 = ([], 0, None, [], None)
    for g in 格們:
        if not _定(g) or g.get('併入'):
            continue
        r, v = (g['角色'], g.get('量'))
        if g.get('餘數用'):
            continue
        if r == '問':
            問 = (人碼(g.get('主')), 物碼(g.get('單位')))
            問行 = (問, '末' if g.get('餘數') else g.get('時點'))
            問餘 = g.get('餘數')
            continue
        if g.get('行') and (not g.get('改')):
            行.append(('原', g))
            continue
        if r == '量·持有' and g.get('時點') == '末':
            末行.append((人碼(g['主']), 物碼(g['單位']), v))
        elif r == '量·持有':
            行.append(('新', f"t0 量({人碼(g['主'])}, {物碼(g['單位'])}, {v})"))
        elif r in ('比較·差', '比較·倍數') and g.get('乙'):
            op = f'差 {v}' if r == '比較·差' else f'倍 {v}'
            行.append(('新', f"t0 比較({人碼(g['主'])}, {人碼(g['乙'])}, {物碼(g['單位'])}, {op})   # 關=比較"))
        elif r in ('移轉·得', '移轉·失'):
            時 += 1
            a, b = ('外', 人碼(g['主'])) if r == '移轉·得' else (人碼(g['主']), 人碼(g['收方']) if g.get('收方') else '外')
            if g.get('名量'):
                行.append(('新', f"量 {g['名量']} = {v}"))
                v = g['名量']
            elif str(v).startswith('@'):
                v = v[1:]
            行.append(('新', f"t{時} 移轉({a} -> {b}, {物碼(g['單位'])}, {v})"))
        elif r == '比率·每份':
            分子, 分母 = (g['單位'].split('/') + [''])[:2]
            p = 人碼(g.get('主'))
            行.append(('新', f't0 比較({p}.{物碼(分子)}@t0, {p}.{物碼(分母)}@t0, 量, 倍 {v})   # 關=每份'))
    if any((k == '原' for k, _ in 行)):
        舊名 = 名 or {}

        def 換(l):

            def f(m):
                c = m.group(1)
                if c not in 舊名:
                    return c
                return 人碼(舊名[c][0]) if c.startswith('人') else 物碼(舊名[c][0])
            return re.sub('(人\\d+|物\\d+)', f, l)
        行 = [('新', 換(g['行'])) if k == '原' else (k, g) for k, g in 行]
        if 問行 is None:
            pass
    行 += [('新', f't{時} 量({p}, {o}, {v})') for p, o, v in 末行]
    名行 = [f'名 {c} = {n} ; 人' for n, c in 人.items()]
    名行 += [f"名 {c} = {n} ; {標.get(n) or '可分'}" for n, c in 物.items()]
    文 = 名行 + [l for _k, l in 行]
    if 問行:
        (p, o), tq = 問行
        末時 = max([0] + [int(m.group(1)) for l in 文 for m in [re.match('t(\\d+)\\s', l)] if m])
        tq = tq if tq and re.fullmatch('t\\d+', tq) and (int(tq[1:]) <= 末時) else f't{末時}'
        部 = _所求部們(o, 物, 文) if os.environ.get('三線_所求上位', '1') != '0' else []
        if 部:
            文.append(f'{tq} 加總({p}.{o}@{tq}, ' + ', '.join((f'{p}.{c}@{tq}' for c in 部)) + ')   # 關=所求上位詞')
        if 問餘:
            文.append(f"# 問·餘數 = 餘數({p}.{o}@{tq}, 每 {問餘['容']} {問餘['每份']})   # 所求＝存量@最後 裝滿每份後剩下（{問餘['每份格']}）")
        文.append(f'問 {p}.{o}@{tq}')
    return '\n'.join(文) + '\n'

def _問單一成員(表文, 題文):
    if not 表文 or os.environ.get('三線_問單一成員', '1') == '0':
        return 表文
    句 = [s for s in re.split('(?<=[.?!])\\s+', (題文 or '').strip()) if s]
    問片 = 句[-1] if 句 else ''
    if re.search('(?i)\\b(?:all|altogether|in total|total|combined|every)\\b', 問片):
        return 表文
    行們 = 表文.splitlines()
    mq = next((re.match('^問 (\\S+)$', l) for l in 行們 if re.match('^問 \\S+$', l)), None)
    if not mq:
        return 表文
    標 = mq.group(1)
    物名 = {m.group(1): m.group(2).strip() for l in 行們 for m in [re.match('^名 (物\\d+) = ([^;]+);', l)] if m}
    for l in 行們:
        m = re.match(f'^t0 比較\\({re.escape(標)}, (\\S+?), 量, 倍 [^)]+\\)\\s*#\\s*關=每份', l)
        if not m:
            continue
        B = m.group(1)
        mb = re.match('^\\S+?\\.(物\\d+)@t0$', B)
        分母 = 物名.get(mb.group(1), '') if mb else next((c.group(1) for x in 行們 for c in [re.search('#\\s*關係\\([^,]+, 每單位量 [^,]+, \\S+?\\.([a-z ]+)\\)', x)] if c), '')
        頭 = 分母.split()[-1] if 分母 else ''
        if 頭 and re.search(f'(?i)\\b(?:the|that|this|one|a single)\\s+(?:[a-z-]+\\s+)?{re.escape(頭)}\\b(?!s)', 問片):
            新 = [x for x in 行們 if not x.startswith('問 ')]
            新 += ['量 單份 = ?', f't0 比較({標}, {B}, 量, 倍 單份)   # 關=每份（所求＝其中一個）', '問 單份']
            return '\n'.join(新) + '\n'
    return 表文

def _所求部們(問碼, 物, 文):
    名 = {c: n for n, c in 物.items()}
    問名 = 名.get(問碼)
    if not 問名 or ' ' in 問名:
        return []
    用 = {c for l in 文 if not l.startswith(('名 ', '問')) for c in re.findall('物\\d+', l)}
    if 問碼 in 用:
        return []
    頭 = [c for c in sorted(用, key=lambda c: int(c[1:])) if 名.get(c) and ' ' in 名[c] and (名[c].split()[-1] == 問名)]
    合 = [c for c in sorted(用, key=lambda c: int(c[1:])) if 名.get(c) and ' ' not in 名[c] and 名[c].endswith(問名) and (len(名[c]) > len(問名) + 2)]
    return sorted(頭 + (合 if len(頭 + 合) >= 2 else []), key=lambda c: int(c[1:]))

def _模擬(表文):
    import 因果模擬 as CS
    try:
        r = CS.模擬(表文)[0]
        return {'判': r.get('判'), '值': None if r.get('值') is None else str(r['值']), '拒因': r.get('拒因'), '鏈': r.get('鏈') or []}
    except Exception as e:
        return {'判': '拒', '值': None, '拒因': f'表讀不進（{type(e).__name__}: {str(e)[:80]}）', '鏈': [], '轉接錯': True}

def _餘數(題文, 格們, 問):
    try:
        import 事件所求守恆 as SV
        if not 問 or not SV.餘數題(題文):
            return None
    except Exception:
        return None
    活 = [g for g in 格們 if _定(g) and (not g.get('併入')) and (g['角色'] != '問')]
    率 = [g for g in 活 if g['角色'] == '比率·每份' and _單((g.get('單位') or '').split('/')[0]) == _單(問.get('單位') or '')]
    持 = [g for g in 活 if g['角色'] == '量·持有' and _單(g.get('單位') or '') == _單(問.get('單位') or '')]
    if len(率) != 1 or len(持) != 1 or len(活) != 2:
        return None
    n, k = (F(持[0]['量']), F(率[0]['量']))
    if n.denominator != 1 or k.denominator != 1 or k <= 0:
        return None
    return (str(n % k), f"取餘數：{n} mod {k} = {n % k}（{持[0]['格']} 存量、{率[0]['格']} 每份）")

def _餘數每份格(題文, 格們, 問):
    try:
        import 事件所求守恆 as SV
        if not SV.餘數題(題文):
            return None
    except Exception:
        return None
    活 = [g for g in 格們 if _定(g) and (not g.get('併入')) and (g['角色'] != '問')]
    率 = [g for g in 活 if g['角色'] == '比率·每份' and _單((g.get('單位') or '').split('/')[0]) == _單(問.get('單位') or '')]
    持 = [g for g in 活 if g['角色'] in ('量·持有', '移轉·得', '移轉·失') and _單(g.get('單位') or '') == _單(問.get('單位') or '')]
    return 率[0] if len(率) == 1 and 持 else None

def _每份量意見(x, 格of):
    try:
        import 事件所求守恆 as SV
        份 = SV.每份量([x['原文']])
    except Exception:
        return []
    if not 份:
        return []
    N = F(份[0])
    m = re.search(f'\\b{份[0]}\\s+(\\w+)\\s+(?:into|in|per|for)\\s+(?:each|every)\\s+(\\w+)', x['原文'], re.I) or re.search(f'\\b(\\w+)s?\\s+of\\s+{份[0]}\\s+(\\w+)', x['原文'], re.I)
    if not m:
        return []
    物, 容 = (m.group(1), m.group(2)) if 'each' in m.group(0).lower() or 'every' in m.group(0).lower() else (m.group(2), m.group(1))
    return [_意見('英文線', 格of(N), f'每個 {容} 裝 {N} 個 {物}（守恆·每份量）', 0.85, 角色='比率·每份', 量=str(N), 單位=f'{_單(物)}/{_單(容)}', 時點='t0', 句號=x['句號'], 主='帳主', 標=['守恆·每份量'])]
_N = '(\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_冠 = '(?:the\\s+|his\\s+|her\\s+|their\\s+|its\\s+|my\\s+|our\\s+)?'
_物 = '([a-z]+(?:\\s+(?!each\\b)[a-z]+)?)'
_非容 = {'out', 'percent', 'times', 'more', 'fewer', 'less', 'of', 'dollars', 'cents'}

def _值(x):
    x = x.lower()
    return F(_數字詞[x]) if x in _數字詞 else F(x)

def _主名(s, 題文):
    s = re.sub('^(?:then|and|so|but|now|later|after that)[,\\s]+', '', s.strip(), flags=re.I)
    s = re.sub('^(?:a|an|the)\\s+', '', s, flags=re.I).strip()
    if s.lower() in ('he', 'she', 'they', 'it', 'there', 'we', 'i', 'you'):
        return '帳主'
    return s if re.fullmatch("[A-Za-z][\\w' ]{0,30}", s) else None

def _每份乘份數意見(x, 題文):
    if os.environ.get('三線_每份乘份數', '1') == '0' or x['原文'].rstrip().endswith('?'):
        return []
    s = re.sub('\\s+', ' ', x['原文'].strip().rstrip('.!'))
    if re.search('\\b(?:if|than|more than|fewer than|times|percent|%|left|remaining|rest)\\b|\\$|/', s, re.I):
        return []
    out = []

    def 意(角色, 量, 單位, 主, 用數, 說):
        return {'誰說': '英文線', '原文片段': s, '主張': f'{說}（each 句＝每份×份數）', '角色': 角色, '量': str(量), '單位': 單位, '時點': 't0', '信心': 0.85, '格': None, '句號': x['句號'], '主': 主, '標': ['每份×份數', '句改寫'], '句改寫': True, '用數': [str(v) for v in 用數]}
    m = re.fullmatch(f'(?P<主>.+?) (?P<動>[a-z]+) {_N} {_物} to each of {_冠}{_N} (?P<受>[a-z]+)', s, re.I) or re.fullmatch(f'(?P<主>.+?) (?P<動>[a-z]+) each of {_冠}(?P<M>{_N[1:-1]}) (?P<受>[a-z]+) (?P<N>{_N[1:-1]}) (?P<物>[a-z]+(?: [a-z]+)?)', s, re.I)
    if m:
        g = m.groupdict()
        n, 物, k = (g['N'], g['物'], g['M']) if g.get('N') else (m.group(3), m.group(4), m.group(5))
        向, 主 = (_方向(g['動']), _主名(g['主'], 題文))
        if 向 and 主:
            v, M = (_值(n), _值(k))
            return [意(向, v * M, _單(物), 主, [v, M], f"{g['主']} {g['動']} {v} {物} × {M} {g['受']} = {v * M}")]
        return []
    m = re.fullmatch(f'{_N} (?P<受>[a-z]+) each (?P<動>[a-z]+) {_N} {_物}', s, re.I) or re.fullmatch(f'{_N} (?P<受>[a-z]+) (?P<動>[a-z]+) {_N} {_物} each', s, re.I)
    if m:
        M, 受, 動, n, 物 = (_值(m.group(1)), m.group('受'), m.group('動'), _值(m.group(4)), m.group(5))
        角 = '量·持有' if 動.lower() in _持有動 else _方向(動)
        if 角:
            return [意(角, n * M, _單(物), 受, [n, M], f'{M} {受} 各 {動} {n} {物} = {n * M}')]
        return []
    m = re.fullmatch(f'(?P<主>.+?) (?P<動>[a-z]+) {_N} (?P<容>[a-z]+) (?:of|containing|with|holding) {_N} {_物}(?: each)?', s, re.I)
    m2 = re.fullmatch(f'(?P<主>.+?) (?P<動>[a-z]+) {_N} (?P<容>[a-z]+) of {_N} (?P<容2>[a-z]+) (?:containing|with|of|holding) {_N} {_物}(?: each)?', s, re.I)
    if m2 and m2['容'].lower() not in _非容 and (m2['容2'].lower() not in _非容):
        數 = [_值(m2.group(3)), _值(m2.group(5)), _值(m2.group(7))]
        角 = '量·持有' if m2['動'].lower() in _持有動 else _方向(m2['動'])
        主 = _主名(m2['主'], 題文)
        if 角 and 主:
            return [意(角, 數[0] * 數[1] * 數[2], _單(m2.group(8)), 主, 數, f"{數[0]} {m2['容']} × {數[1]} {m2['容2']} × {數[2]} {m2.group(8)} = {數[0] * 數[1] * 數[2]}")]
        return []
    if m and m['容'].lower() not in _非容:
        M, n, 物 = (_值(m.group(3)), _值(m.group(5)), m.group(6))
        角 = '量·持有' if m['動'].lower() in _持有動 else _方向(m['動'])
        主 = _主名(m['主'], 題文)
        if 角 and 主 and (not re.search('\\b(?:each|every|per)\\b', m['主'], re.I)):
            return [意(角, M * n, _單(物), 主, [M, n], f"{M} {m['容']} × {n} {物} = {M * n}")]
        return []
    m = re.fullmatch('(?:each|every) (?P<容>[a-z]+) (?:(?:must|will|should|can) )?(?P<動>gets?|receives?|is given|are given|has|have|needs?|requires?|uses?|contains?) (?P<列>.+)', s, re.I)
    if m:
        項 = [p.strip() for p in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m['列']) if p.strip()]
        讀 = [re.fullmatch(f'{_N} {_物}', p, re.I) for p in 項]
        if 讀 and all(讀):
            容 = _單(m['容'])
            for r in 讀:
                v = _值(r.group(1))
                out.append(意('比率·每份', v, f'{_單(r.group(2))}/{容}', '帳主', [v], f"每個 {容} {m['動']} {v} {r.group(2)}"))
    return out
_數字RE = re.compile('(?<![\\w.@/])(\\d+(?:\\.\\d+)?(?:/\\d+)?)(?![\\w.]*@)')

def _數沒用(表文, 值):
    行們 = 表文.splitlines()
    out = []
    for i, l in enumerate(行們):
        if not re.match('t\\d+\\s', l):
            continue
        頭, 身 = re.match('(t\\d+\\s+\\S+?\\()(.*)$', l).groups() if re.match('(t\\d+\\s+\\S+?\\()(.*)$', l) else ('', l)
        身 = 身.split('#')[0]
        for m in _數字RE.finditer(身):
            新身 = 身[:m.start()] + str(F(m.group(1)) * 2 + 1) + 身[m.end():]
            新 = 行們[:i] + [頭 + 新身] + 行們[i + 1:]
            r = _模擬('\n'.join(新) + '\n')
            if r['判'] == '答' and r['值'] is not None and (F(str(r['值'])) == F(str(值))):
                out.append(m.group(1))
    return out

def _意見(誰, g, 主張, 信心, **kw):
    return {'誰說': 誰, '原文片段': (g or {}).get('片段', ''), '主張': 主張, '角色': kw.pop('角色', (g or {}).get('角色')), '量': kw.pop('量', (g or {}).get('量')), '單位': kw.pop('單位', (g or {}).get('單位')), '時點': kw.pop('時點', (g or {}).get('時點')), '信心': 信心, '格': (g or {}).get('格'), '句號': kw.pop('句號', (g or {}).get('句號')), **kw}
_容量動 = '(?:can\\s+)?(?:holds?|seats?|fits?|carr(?:y|ies)|takes?|has room for|can take)'
_得失表 = None

def _方向(動):
    global _得失表
    if _得失表 is None:
        _得失表 = {}
        try:
            for l in open(HERE / '英文階梯' / '概念表_分' / '移轉_得失.jsonl', encoding='utf-8'):
                x = json.loads(l)
                if x.get('詞') in ('移轉·得', '移轉·失') and x.get('細類') != '節點':
                    _得失表[str(x.get('字') or x.get('說法') or '').lower()] = x['詞']
                for w in x.get('說法們') or []:
                    _得失表[w.lower()] = x['詞']
        except Exception:
            pass
        _得失表.update({k: '移轉·得' for k in ('buys', 'bought', 'gets', 'got', 'finds', 'found', 'receives', 'received', 'buying', 'getting')})
        _得失表.update({k: '移轉·失' for k in ('gives', 'gave', 'sells', 'sold', 'loses', 'lost', 'eats', 'ate', 'giving', 'selling')})
    return _得失表.get(動.lower())
_步持 = re.compile('短句：(?P<現>（現在）)?(?P<主>\\S+) 有 (?P<物>[^：（]+?)：(?:s\\d+|帳) = n\\d+\\((?P<v>[^)]+)\\)')
_步率 = re.compile('短句：每 1 (?P<容>[^ ]+(?: [^ ]+)?) 有 (?P<k>[\\d/.]+) (?P<物>[^（]+?)（率')
_步價 = re.compile('短句：（單價）每 (?P<容>\\S+) (?P<k>[\\d/.]+) (?P<物>\\S+)；')
_步移 = re.compile('短句：(?P<主>\\S+) (?P<動>\\S+) n\\d+\\((?P<v>[^)]+)\\) (?P<物>[^：（]+?)（(?P<向>得|失)）')
_步收 = re.compile('短句：(?P<主>\\S+) 得 n\\d+\\((?P<v>[^)]+)\\) (?P<物>[^：（]+?)：')
_步從 = re.compile('短句：(?P<主>\\S+) 從 (?P<方>\\S+) (?P<動>\\S+) n\\d+\\((?P<v>[^)]+)\\) (?P<物>[^：（]+?)：')
_步比 = re.compile('短句：(?P<主>\\S+) 的 (?P<物>[^=]+?) = 【(?P<乙>[^】]+)】 (?P<op>[+−\\-×]) (?P<d>[\\d/.]+)')
_步缺 = re.compile('【缺常識】動詞 (?P<動>\\S+) 不在得／失詞表')

def _大名(x, 題文):
    if x in ('@場', 'he', 'she', 'they', 'it', 'him', 'her', 'them'):
        return '帳主'
    for w in re.findall('\\b[A-Z][a-z]+\\b', 題文 or ''):
        if w.lower() == x:
            return w
    return '帳主' if x in ('@場', 'he', 'she', 'they', 'it') else x

def _讀一句意見(步們, x, 題文, 格of, 標=()):
    out = []
    for st in 步們:
        if (m := _步率.search(st)) or (m := _步價.search(st)):
            g = 格of(F(m['k']))
            容 = re.sub('\\s+(?:must|can|will|should|may|would)$', '', m['容'])
            out.append(_意見('英文線', g, f"每個 {容} {m['k']} 個 {m['物']}（讀一句）", 0.9, 角色='比率·每份', 量=str(F(m['k'])), 單位=f"{_單(m['物'])}/{_單(容)}", 時點='t0', 句號=x['句號'], 主='帳主', 標=[*標, '讀一句']))
        elif (m := _步移.search(st)) and re.search('\\b(?:each|every|per)\\b', x['原文'], re.I):
            out.append(_意見('英文線', 格of(F(m['v'])), f"{m['主']} {m['動']} {m['v']} {m['物']}：句裡有 each／per，得失不可信", 0.4, 角色='疑·方向', 量=None, 句號=x['句號'], 標=[*標, '讀一句', '歧義']))
        elif (m := _步移.search(st)):
            g = 格of(F(m['v']))
            out.append(_意見('英文線', g, f"{m['主']} {m['動']} {m['v']} {m['物']}（{m['向']}；讀一句）", 0.85, 角色=f"移轉·{m['向']}", 量=str(F(m['v'])), 單位=_單(m['物']), 句號=x['句號'], 主=_大名(m['主'], 題文), 標=[*標, '讀一句']))
        elif (m := _步收.search(st)):
            for o in reversed(out):
                if o['角色'] == '移轉·失' and o['量'] == str(F(m['v'])):
                    o['標'].append(f"對方 {_大名(m['主'], 題文)}")
                    break
        elif (m := _步從.search(st)):
            g = 格of(F(m['v']))
            out.append(_意見('英文線', g, f"{m['主']} 從 {m['方']} {m['動']} {m['v']} {m['物']}（得；讀一句）", 0.85, 角色='移轉·得', 量=str(F(m['v'])), 單位=_單(m['物']), 句號=x['句號'], 主=_大名(m['主'], 題文), 標=[*標, '讀一句', f"對方 {_大名(m['方'], 題文)}"]))
        elif (m := _步持.search(st)):
            g = 格of(F(m['v']))
            out.append(_意見('英文線', g, f"{m['主']} 有 {m['v']} {m['物']}（讀一句{('；現在' if m['現'] else '')}）", 0.8, 角色='量·持有', 量=str(F(m['v'])), 單位=_單(m['物']), 時點='末' if m['現'] else 't0', 句號=x['句號'], 主=_大名(m['主'], 題文), 標=[*標, '讀一句']))
        elif (m := _步比.search(st)):
            倍 = m['op'] == '×'
            g = 格of(F(m['d']))
            out.append(_意見('英文線', g, f"{m['主']} 的 {m['物']} = {m['乙']} {m['op']} {m['d']}（讀一句）", 0.8, 角色='比較·倍數' if 倍 else '比較·差', 量=str(F(m['d']) * (1 if m['op'] in '+×' else -1)), 單位=_單(m['物']), 時點='t0', 句號=x['句號'], 主=_大名(m['主'], 題文), 乙=_大名(m['乙'], 題文), 標=[*標, '讀一句']))
        elif (m := _步缺.search(st)):
            out.append(_意見('英文線', 格of(None), f"動詞 {m['動']} 方向不明（得／失都可能）", 0.5, 角色='疑·方向', 量=None, 句號=x['句號'], 標=[*標, '讀一句', '歧義']))
    return out

def _讀一句們(題文, 句們):
    import 英文讀解 as E
    try:
        w = E.開讀(題文)
    except Exception:
        w = None
    out = {}
    for s, h, 標 in 句們:
        try:
            ok, 步, _變 = E.讀一句(s, w) if w is not None else E.讀一句(s)
        except Exception:
            ok, 步 = (False, [])
        out.setdefault(h, []).append((ok, 步, 標))
    return out

def _問句前提(事, x):
    try:
        import 事件框架_句構 as SK
        前 = [y['原文'] for y in 事['句們'] if y['句號'] != x['句號']]
        前1, 問1 = SK.問句條件(list(前), x['原文'])
        前2, 問2 = SK.問句前事件(list(前1), 問1)
        return [s for s in 前2 if s not in 前]
    except Exception:
        return []

def 英文線(題文, 事, 只句=None):
    要 = set(只句 or []) or {g['句號'] for g in 事['格們'] if not _定(g) and g.get('句號')}
    out = []
    待 = []
    for x in 事['句們']:
        if x['句號'] not in 要:
            continue
        if x['原文'].rstrip().endswith('?'):
            for s in _問句前提(事, x):
                待.append((s, x['句號'], ('前提',)))
        else:
            待.append((x['原文'], x['句號'], ()))
    讀 = _讀一句們(題文, 待) if 待 and os.environ.get('三線_英文讀一句', '1') != '0' else {}
    for x in 事['句們']:
        if x['句號'] not in 要:
            continue
        格們 = [g for g in 事['格們'] if g.get('句號') == x['句號'] and g['角色'] != '問']

        def 格of(v, 格們=格們, x=x):
            return next((g for g in 格們 if v is not None and g.get('量') == str(v)), {'片段': x['原文'].rstrip('.?!'), '句號': x['句號'], '格': None})
        改 = _每份乘份數意見(x, 題文)
        if 改:
            out += 改
            continue
        份 = _每份量意見(x, 格of) if not x['原文'].rstrip().endswith('?') else []
        if 份:
            out += 份
            continue
        讀到 = []
        for ok, 步, 標 in 讀.get(x['句號'], []):
            if ok:
                讀到 += _讀一句意見(步, x, 題文, 格of, 標)
        if 讀到 and any((o['角色'] != '疑·方向' for o in 讀到)):
            out += 讀到
            continue
        後備 = [dict(o, 標=[*(o.get('標') or []), '句型後備']) for o in _英文線句型(題文, 事, x, 格of)]
        out += 後備 or 讀到
    return out

def _英文線句型(題文, 事, x, 格of):
    out = []
    if True:
        s = x['原文'].rstrip('.?!')
        格們 = [g for g in 事['格們'] if g.get('句號') == x['句號'] and g['角色'] != '問']

        def 格of(v):
            return next((g for g in 格們 if g.get('量') == str(v)), {'片段': s, '句號': x['句號'], '格': None})
        m = re.search(f'\\b(?:each|every|a|an|one)\\s+(\\w+)\\s+{_容量動}\\s+(\\d+)\\s+(\\w+)\\b', s, re.I)
        m2 = re.search('\\b(\\d+)\\s+(\\w+)\\s+(?:per|in each|on each|for each|in every|each)\\s+(\\w+)\\b', s, re.I)
        if m or m2:
            容, k, 物 = (m.group(1), m.group(2), m.group(3)) if m else (m2.group(3), m2.group(1), m2.group(2))
            g = 格of(F(k))
            out.append(_意見('英文線', g, f'每個 {容} 裝 {k} 個 {物}', 0.9, 角色='比率·每份', 量=str(F(k)), 單位=f'{_單(物)}/{_單(容)}', 時點='t0', 句號=x['句號'], 主='帳主'))
            return out
        for mm in re.finditer('\\b(?:there\\s+(?:are|is|were)|(\\w+)\\s+(?:has|have|had))\\s+(\\d+)\\s+(\\w+)\\b', s, re.I):
            if mm.group(3).lower() in ('more', 'fewer', 'less', 'times'):
                continue
            g = 格of(F(mm.group(2)))
            out.append(_意見('英文線', g, f'持有 {mm.group(2)} {mm.group(3)}', 0.8, 角色='量·持有', 量=str(F(mm.group(2))), 單位=_單(mm.group(3)), 時點='t0', 句號=x['句號'], 主=mm.group(1) or '帳主'))
        for mm in re.finditer('\\b(after|having|when)?\\s*(\\w+)\\s+(?:the\\s+)?(\\d+)\\s+(\\w+)\\b(?:\\s+(to|from)\\s+(\\w+))?', s, re.I):
            向 = _方向(mm.group(2))
            if not 向:
                continue
            g = 格of(F(mm.group(3)))
            標 = ['前提'] if mm.group(1) or re.search(f'\\bthe\\s+{mm.group(3)}\\b', s, re.I) else []
            if mm.group(5):
                標.append(f'對方 {mm.group(6)}')
            out.append(_意見('英文線', g, f'{mm.group(2)} {mm.group(3)} {mm.group(4)}（{向}）', 0.8, 角色=向, 量=str(F(mm.group(3))), 單位=_單(mm.group(4)), 句號=x['句號'], 標=標, 主=None))
    return out
_橋模 = []

def _fact_bridge():
    if _橋模:
        return _橋模[0]
    p = LOGIC目錄 / 'fact_bridge_v2.py'
    if not p.is_file():
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location('logic_fact_bridge_v2', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    _橋模.append(m)
    return m

def _整數件(單位, 名):
    標 = next((v[1] for v in (名 or {}).values() if v[0] == 單位), '')
    if '不可分' in 標:
        return True
    try:
        import 常識預設 as C
        return C.可切判定(單位 or '').get('值') is False
    except Exception:
        return False

def 邏輯線(事, 表文=None):
    out = []
    問 = next((g for g in 事['格們'] if g['角色'] == '問'), None)
    if 問 and _定(問):
        if 問.get('修飾') or _整數件(問.get('單位'), 事.get('名')):
            向 = {'至少': '上取整', '至多': '下取整'}.get(問.get('修飾'), '要整數')
            out.append(_意見('邏輯線', 問, f"所求 {問.get('單位')} 是整件 → {向}", 0.9 if 問.get('修飾') else 0.7, 角色='約束·取整', 量=向, 標=['約束']))
    表文 = 表文 or 事.get('表')
    if not 表文:
        缺 = [g for g in 事['格們'] if not _定(g)]
        if 缺:
            out.append(_意見('邏輯線', 缺[0], f'表有 {len(缺)} 格沒定，方程不封閉', 0.6, 角色='缺格', 標=['缺']))
        return out
    句 = sorted({g['句號'] for g in 事['格們'] if g.get('句號') and g['角色'] not in ('問',)})
    B = _fact_bridge()
    if B is not None and os.environ.get('三線_fact_bridge', '1') != '0':
        try:
            結構 = _表結構(表文)
            e = B.emit_fixed(*結構['四件'], unit_labels=結構['標'], source='三線合併 主線事實表')
            橋表 = _回外(e['table'], 結構['外'], e['people'])
            import 因果模擬 as CS
            try:
                raw = CS.模擬(橋表)
            except Exception as ex:
                raw = {'例外': f'{type(ex).__name__}: {str(ex)[:80]}'}
            n = B.normalize_native(raw)
            s = B.summarize_candidates([n], complete=True)
            類 = n.get('類')
            if 類 == '方程矛盾':
                out.append(_意見('邏輯線', 問, f"fact_bridge：方程矛盾（{n.get('拒因')}）", 0.9, 角色='矛盾', 標=['矛盾', 'fact_bridge'], 句號們=句))
            elif 類 == '未定':
                out.append(_意見('邏輯線', 問, f"fact_bridge：缺格（{n.get('拒因')}）", 0.8, 角色='缺格', 標=['缺', 'fact_bridge']))
            elif 類 == '數值候選':
                out.append(_意見('邏輯線', 問, f"fact_bridge：{s['狀態']} {'、'.join(s['候選值'])}", 0.7, 角色='一致', 量=n['值'], 標=['fact_bridge'], 橋表=橋表))
            else:
                out.append(_意見('邏輯線', 問, f"fact_bridge：{類}（{n.get('拒因')}）", 0.6, 角色='橋拒', 標=['fact_bridge'], 類=類))
            return out
        except ValueError as ex:
            橋因 = f'fact_bridge 拒造表：{ex}'
        except Exception as ex:
            橋因 = f'fact_bridge 例外 {type(ex).__name__}: {str(ex)[:60]}'
    else:
        橋因 = 'fact_bridge 沒載到'
    結 = _模擬(表文)
    代 = ['代跑', 橋因]
    if 結['判'] == '拒' and '矛盾' in str(結['拒因']):
        out.append(_意見('邏輯線', 問, f"方程矛盾（{結['拒因']}）", 0.9, 角色='矛盾', 標=['矛盾', *代], 句號們=句))
    elif 結['判'] == '未定':
        out.append(_意見('邏輯線', 問, f"缺格：{結['拒因']}", 0.8, 角色='缺格', 標=['缺', *代]))
    elif 結['判'] == '答':
        out.append(_意見('邏輯線', 問, f"方程封閉，所求唯一＝{結['值']}", 0.7, 角色='一致', 量=結['值'], 標=代))
    return out
_行RE = re.compile('t(\\d+)\\s+(量|移轉|比較|加總)\\((.*)\\)\\s*$')

def _拆值(v, 常們):
    v = v.strip()
    m = re.fullmatch('(?:[a-z]\\d+\\s*=\\s*)?([\\d./]+)', v)
    if m:
        return F(m.group(1))
    if v in 常們 and 常們[v] is not None:
        return 常們[v]
    raise ValueError(f'量不是單一數（{v}）')

def _表結構(表文):
    名, 常們, 事, 觀, 比, 問 = ({}, {}, [], [], [], None)
    for l in 表文.splitlines():
        t = l.split('#')[0].strip()
        if not t:
            continue
        if (m := re.match('名\\s+(\\S+)\\s*=\\s*([^;]+?)\\s*;\\s*(.*)$', t)):
            名[m.group(1)] = (m.group(2).strip(), m.group(3).split())
            continue
        if (m := re.match('量\\s+(\\S+)\\s*=\\s*(\\S+)', t)):
            常們[m.group(1)] = None if m.group(2) == '?' else F(m.group(2))
            if 常們[m.group(1)] is None:
                raise ValueError('表裡有未知量')
            continue
        if (m := re.match('問\\s+(人\\d+)\\.(物\\d+)\\s*@?\\s*t?(\\d+)?', t)):
            問 = (m.group(1), m.group(2), int(m.group(3)) if m.group(3) else None)
            continue
        m = _行RE.match(t)
        if not m:
            raise ValueError(f'行讀不進（{t[:30]}）')
        at, k, a = (int(m.group(1)), m.group(2), [x.strip() for x in m.group(3).split(',')])
        if k == '加總':
            raise ValueError('加總（組成）不在 emit_fixed 契約')
        if k == '量':
            觀.append({'owner': a[0], 'item': a[1], 'value': _拆值(a[2], 常們), 'at': at})
        elif k == '移轉':
            src, dst = [x.strip() for x in a[0].split('->')]
            事.append((at, {'source': src, 'recipient': dst, 'item': a[1], 'amount': _拆值(','.join(a[2:]), 常們)}))
        else:
            左, 右, 物 = (a[0], a[1], a[2])
            op = a[3].split()
            if '.' in 左 or '.' in 右:
                ml, mr = (re.match('(人\\d+)\\.(物\\d+)@t\\d+', 左), re.match('(人\\d+)\\.(物\\d+)@t\\d+', 右))
                if not (ml and mr) or ml.group(2) != mr.group(2):
                    raise ValueError('比較兩邊不同物（每份／率）不在 emit_fixed 契約')
                左, 右, 物 = (ml.group(1), mr.group(1), ml.group(2))
            if op[0] == '差':
                kk, c = (F(1), F(op[1]))
            elif op[0] == '倍':
                kk, c = (F(op[1]), F(0))
            else:
                raise ValueError(f'比較型 {op[0]} 不在契約')
            比.append({'left': (左, 物), 'right': (右, 物), 'k': kk, 'c': c, 'at': at})
    if 問 is None:
        raise ValueError('沒有問行')
    時們 = [at for at, _ in 事]
    if 時們 != list(range(1, len(時們) + 1)):
        raise ValueError('事件時點不是 t1..tn 各一件')
    if any((o['at'] > len(事) for o in 觀)) or any((r['at'] > len(事) for r in 比)):
        raise ValueError('觀測時點超過事件數')
    外 = any(('外' in (e['source'], e['recipient']) for _, e in 事))
    事們 = [dict(e, source='EXT' if e['source'] == '外' else e['source'], recipient='EXT' if e['recipient'] == '外' else e['recipient'], amount=str(e['amount'])) for _, e in 事]
    for o in 觀:
        o['value'] = str(o['value'])
    for r in 比:
        r['k'], r['c'] = (str(r['k']), str(r['c']))

    def pid(x):
        return 'EXT' if x == 'EXT' else x.replace('人', 'P').replace('物', 'I')
    事們 = [dict(e, source=pid(e['source']), recipient=pid(e['recipient']), item=pid(e['item'])) for e in 事們]
    觀 = [dict(o, owner=pid(o['owner']), item=pid(o['item'])) for o in 觀]
    比 = [dict(r, left=(pid(r['left'][0]), pid(r['left'][1])), right=(pid(r['right'][0]), pid(r['right'][1]))) for r in 比]
    q = {'owner': pid(問[0]), 'item': pid(問[1]), 'at': 'final' if 問[2] is None or 問[2] >= len(事們) else 問[2]}
    物們 = {pid(c) for c in 名 if c.startswith('物')} | {e['item'] for e in 事們} | {o['item'] for o in 觀} | {q['item']}
    標 = {}
    for i in 物們:
        碼 = i.replace('I', '物')
        原名, tags = 名.get(碼, (碼, []))
        t = [x for x in tags if x in ('可數', '不可數', '可分', '不可分', '可負')]
        if not ('可分' in t or {'可數', '不可分'} <= set(t)):
            if 原名 in ('dollar', 'money', '錢', 'usd', 'cent'):
                t = [x for x in t if x != '不可分'] + ['可分']
            else:
                可切 = None
                try:
                    import 常識預設 as C
                    可切 = C.可切判定(原名).get('值')
                except Exception:
                    pass
                if 可切 is True:
                    t = [x for x in t if x != '不可分'] + ['可分']
                elif 可切 is False:
                    t = [x for x in t if x not in ('可分', '不可數')] + [y for y in ('可數', '不可分') if y not in t]
                else:
                    raise ValueError(f'物 {原名} 可不可分沒定（主線沒標、常識預設也沒有）')
        標[i] = t
    名對 = {pid(c): v[0] for c, v in 名.items()}
    return {'四件': (事們, 觀, 比, q), '標': 標, '外': 外, '名對': 名對}

def _回外(表, 外, people):
    if not 外 or 'EXT' not in people:
        return 表
    k = people['EXT']
    行 = [l for l in 表.splitlines() if not re.match(f'名 {k} = EXT ;', l)]
    return '\n'.join((re.sub(f'\\b{k}\\b', '外', l) for l in 行)) + '\n'

def _資訊句(表文):
    事們, 觀, 比, q = _表結構(表文)['四件']
    名 = _表結構(表文)['名對']
    if 比:
        raise ValueError('比較（G1 帳本橋未涵蓋）')
    if any((o['at'] != 0 for o in 觀)):
        raise ValueError('中間時點的持有量（G1 帳本橋只收期初）')

    def nm(x):
        return re.sub('[^a-z0-9]+', '_', str(名.get(x, x)).lower()).strip('_') or x.lower()
    objs = [{'概念': '擁有', '參數': [nm(o['owner']), nm(o['item']), o['value'], '起']} for o in 觀]
    for e in 事們:
        if e['source'] == 'EXT':
            objs.append({'概念': '變化', '參數': [nm(e['recipient']), nm(e['item']), e['amount'], '—']})
        elif e['recipient'] == 'EXT':
            objs.append({'概念': '變化', '參數': [nm(e['source']), nm(e['item']), '-' + e['amount'], '—']})
        else:
            objs.append({'概念': '移轉', '參數': [nm(e['source']), nm(e['recipient']), nm(e['item']), e['amount'], '—']})
    if q['at'] not in ('final', 0):
        raise ValueError('問中間時點（G1 帳本橋只問 起／現在）')
    objs.append({'概念': '問題', '參數': [{'概念': '擁有', '參數': [nm(q['owner']), nm(q['item']), '？', '現在' if q['at'] == 'final' else '起']}]})
    return objs
_G1工 = {'p': None, 'q': None, 'n': 0}
G1逾時 = float(os.environ.get('三線_G1逾時', '60'))

def _G1收工():
    p = _G1工['p']
    _G1工['p'] = None
    if p is None:
        return
    try:
        if p.poll() is None:
            try:
                p.stdin.write(json.dumps({'收工': True}) + '\n')
                p.stdin.flush()
                p.stdin.close()
                p.wait(timeout=5)
            except Exception:
                pass
        if p.poll() is None:
            p.kill()
            p.wait(timeout=5)
    except Exception:
        pass

def _G1起():
    import atexit
    import queue
    import subprocess
    import threading
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    p = subprocess.Popen([sys.executable, '-I', '-B', '-X', 'utf8', str(G1工人), str(G1目錄), '--常駐'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8', bufsize=1, creationflags=flags)
    q = queue.Queue()

    def 讀(f=p.stdout, qq=q):
        for line in f:
            qq.put(line)
        qq.put(None)
    threading.Thread(target=讀, daemon=True).start()
    if not _G1工.get('已註冊'):
        atexit.register(_G1收工)
        _G1工['已註冊'] = True
    _G1工.update(p=p, q=q)

def _G1跑(objs):
    import queue
    try:
        if _G1工['p'] is None or _G1工['p'].poll() is not None:
            _G1起()
        p, q = (_G1工['p'], _G1工['q'])
        _G1工['n'] += 1
        rid = _G1工['n']
        p.stdin.write(json.dumps({'id': rid, 'objs': objs}, ensure_ascii=False) + '\n')
        p.stdin.flush()
        while True:
            try:
                line = q.get(timeout=G1逾時)
            except queue.Empty:
                _G1收工()
                return {'status': '拒', 'value': None, 'reason': f'G1 工人逾時 {G1逾時:g}s'}
            if line is None:
                _G1收工()
                return {'status': '拒', 'value': None, 'reason': 'G1 工人結束沒回覆'}
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get('id') == rid:
                r.pop('id', None)
                return r
    except Exception as e:
        _G1收工()
        return {'status': '拒', 'value': None, 'reason': f'G1 工人失敗 {type(e).__name__}'}

def RPG線(事, 表文=None):
    表文 = 表文 or 事.get('表')
    if not 表文:
        return [_意見('RPG線', None, '沒有可執行的表', 0.0, 角色='執行', 量=None, 判='拒')]
    問 = next((g for g in 事['格們'] if g['角色'] == '問'), None)
    if 問 and _含子序(問.get('行')):
        return [_意見('RPG線', 問, 'G1 帳本橋未支援子拍所求', 0.0, 角色='執行', 量=None, 判='拒', 拒因='G1 帳本橋未支援子拍所求')]
    if (G1目錄 / 'bootstrap88.py').is_file() and G1工人.is_file() and (os.environ.get('三線_G1', '1') != '0'):
        try:
            objs = _資訊句(表文)
            g = _G1跑(objs)
            if g.get('status') == 'ok':
                return [_意見('RPG線', 問, f"G1 執行得 {g['value']}", 0.85, 角色='執行', 量=g['value'], 判='答', 執行器='G1 A88（資訊句橋）', 回話=g.get('回話'), 標=['G1'])]
            return [_意見('RPG線', 問, f"G1 拒：{g.get('reason')}", 0.8, 角色='執行', 量=None, 判='拒', 拒因=g.get('reason'), 執行器='G1 A88（資訊句橋）', 回話=g.get('回話'), 標=['G1'])]
        except ValueError as ex:
            執行器 = f'因果模擬代跑（G1 範圍外：{ex}）'
        except Exception as ex:
            執行器 = f'因果模擬代跑（G1 轉接例外 {type(ex).__name__}）'
    else:
        執行器 = '因果模擬代跑（G1 A88 封包沒設定）'
    結 = _模擬(表文)
    if 結['判'] == '答':
        return [_意見('RPG線', 問, f"執行得 {結['值']}", 0.8, 角色='執行', 量=結['值'], 判='答', 執行器=執行器, 鏈=結['鏈'][-3:], 標=['代跑'])]
    return [_意見('RPG線', 問, f"執行{結['判']}：{結['拒因']}", 0.8, 角色='執行', 量=None, 判=結['判'], 拒因=結['拒因'], 執行器=執行器, 標=['代跑'])]

def _同事件(a, b):
    if str(a.get('量')) != str(b.get('量')) or not b.get('單位') or _單(a.get('單位') or '') != _單(b.get('單位') or ''):
        return False
    標 = a.get('標') or []
    if a.get('角色') == b.get('角色') and ('前提' in 標 or a.get('句號') == b.get('句號')):
        return True
    if {a.get('角色'), b.get('角色')} == {'移轉·得', '移轉·失'} and any((t.startswith('對方') for t in 標)):
        return True
    return False

def _取整(v, 向):
    x = F(v)
    if x.denominator == 1:
        return x
    return F(math.ceil(x)) if 向 == '上取整' else F(math.floor(x)) if 向 == '下取整' else None

def 合併(題文, 事, 意見們, 標答=None):
    格們 = [dict(g) for g in 事['格們']]
    帳 = []

    def 記(o, 採, 因):
        帳.append({'誰說': o['誰說'], '主張': o['主張'], '角色': o.get('角色'), '格': o.get('格'), '句號': o.get('句號'), '採用': 採, '理由': 因, '標': o.get('標') or []})
    分歧 = []
    for a in [g for g in 格們 if _定(g) and g['角色'] == '移轉·失']:
        for b in [g for g in 格們 if _定(g) and g['角色'] == '移轉·得' and (not g.get('併入'))]:
            if (a.get('量'), _單(a.get('單位'))) != (b.get('量'), _單(b.get('單位'))) or a.get('主') == b.get('主'):
                continue
            核 = 英文線(題文, 事, 只句=[a.get('句號'), b.get('句號')]) if 題文 else []
            對a = any((f"對方 {b.get('主')}" in (o.get('標') or []) for o in 核 if o.get('句號') == a.get('句號')))
            對b = any((f"對方 {a.get('主')}" in (o.get('標') or []) for o in 核 if o.get('句號') == b.get('句號')))
            for o in 核:
                意見們 = [*意見們, dict(o, 覆核=True)] if o.get('句號') in (a.get('句號'), b.get('句號')) else 意見們
            if 對a and 對b:
                a.update(收方=b['主'], 改=True, 來源們=['主線', '英文線 覆核'])
                b.update(併入=a['格'])
                for o in 核:
                    記(o, True, f"{a['格']}（S{a.get('句號')}）跟 {b['格']}（S{b.get('句號')}）是同一件 {a['主']} -> {b['主']}，只記一次帳")
    意見們 = [o for o in 意見們 if not o.get('覆核')]
    改們 = [o for o in 意見們 if o.get('句改寫')]
    意見們 = [o for o in 意見們 if not o.get('句改寫')]
    for h in dict.fromkeys((o.get('句號') for o in 改們)):
        os_ = [o for o in 改們 if o.get('句號') == h]
        句格 = [g for g in 格們 if g.get('句號') == h and g['角色'] != '問' and (not g.get('併入'))]
        用 = sorted((F(v) for o in os_ for v in o['用數']))
        有 = sorted((F(str(g['量'])) for g in 句格 if g.get('量') is not None))
        if not 句格 or 用 != 有 or any((g.get('行') for g in 句格)):
            for o in os_:
                記(o, False, f'each 句改寫用到的數 {[str(v) for v in 用]} 跟 S{h} 的格 {[str(v) for v in 有]} 對不齊（或格來自關係列表行）→ 不改寫')
            continue
        位 = 格們.index(句格[0])
        舊 = [g['格'] for g in 句格]
        for g in 句格:
            if _定(g):
                分歧.append({'格': g['格'], '句號': h, '片段': g.get('片段'), '主線': f"{g['角色']} {g.get('量')} {g.get('單位')}", '英文線': '；'.join((o['主張'] for o in os_)), '裁': '英文線（each 句＝每份×份數，整句一筆帳）'})
            g.update(併入='句改寫', 狀態='定')
        新 = []
        for i, o in enumerate(os_):
            新.append({'格': f"{舊[0]}{'abcdefgh'[i]}", '句號': h, '片段': o['原文片段'], '角色': o['角色'], '量': o['量'], '單位': o['單位'], '主': o.get('主') or '帳主', '時點': 't0', '狀態': '定', '行': None, '改': True, '來源們': ['英文線 每份×份數']})
            記(dict(o, 格=新[-1]['格']), True, f"S{h} each 句 → {o['角色']} {o['量']} {o['單位']}，取代 {','.join(舊)}")
        格們[位:位] = 新
    for o in [o for o in 意見們 if o['誰說'] == '英文線']:
        同 = next((g for g in 格們 if _定(g) and g['角色'] != '問' and (g.get('格') != o.get('格')) and _同事件(o, g)), None)
        if 同:
            同.setdefault('來源們', ['主線']).append(f"英文線 S{o.get('句號')}")
            記(o, True, f"同一事件已在 {同['格']}（S{同.get('句號')}）記過帳 → 併入，只記一次")
            for g in 格們:
                if g.get('格') == o.get('格') and (not _定(g)):
                    g['併入'] = 同['格']
                    g['狀態'] = '定'
            continue
        g = next((g for g in 格們 if g.get('格') == o.get('格')), None)
        if g is None:
            記(o, False, '對不到任何格')
            continue
        if _定(g):
            if (g.get('角色'), str(g.get('量'))) != (o.get('角色'), str(o.get('量'))):
                分歧.append({'格': g['格'], '句號': g.get('句號'), '片段': g.get('片段'), '主線': f"{g['角色']} {g.get('量')}", '英文線': f"{o['角色']} {o.get('量')}"})
                記(o, False, f"跟主線不同、卡在 {g['格']}（主線已定）")
            else:
                g.setdefault('來源們', ['主線']).append('英文線')
                記(o, True, '跟主線同')
            continue
        if o['角色'] in ('疑·方向',):
            記(o, False, '英文線也讀不出方向（得／失都可能）→ 不補')
            continue
        g.update(角色=o['角色'], 量=o.get('量'), 單位=o.get('單位'), 時點=o.get('時點') or 't0', 狀態='定', 改=True, 主=o.get('主') or g.get('主') or '帳主', 來源們=['英文線'], **{'乙': o['乙']} if o.get('乙') else {})
        記(o, True, f"補 {g['格']}（主線 {事['主讀']} 沒讀定）")
    問 = next((g for g in 格們 if g['角色'] == '問'), None)
    未定 = [g for g in 格們 if not _定(g)]
    if 題文 and 問 and (not 未定) and (os.environ.get('三線_餘數問格', '1') != '0'):
        份格 = _餘數每份格(題文, 格們, 問)
        if 份格:
            問['餘數'] = {'每份格': 份格['格'], '每份': 份格['量'], '容': (份格['單位'].split('/') + [''])[1]}
            問['角色·所求'] = '問·餘數'
            份格['餘數用'] = True
            問['改'] = 份格['改'] = True
    原樣 = bool(事['表'] and (not any((g.get('改') for g in 格們))))
    子序改寫未明 = not 原樣 and (_含子序(事['表']) or _格含子序(格們))
    表文 = 事['表'] if 原樣 else None if 未定 or 子序改寫未明 else 表自格(格們, 事.get('名'))
    if 表文:
        單 = _問單一成員(表文, 題文)
        if 單 is not 表文:
            表文 = 單
            原樣 = False
    結 = _模擬(表文) if 表文 else {'判': '拒', '值': None, '拒因': '子序表改寫未支援，須保留原生表與所求' if 子序改寫未明 else f'還有 {len(未定)} 格沒定：' + '；'.join((g['狀態'] for g in 未定[:3])), '鏈': []}
    if 子序改寫未明:
        分歧.append({'合併表': '子序表改寫未支援'})
    約束 = next((o for o in 意見們 if o['誰說'] == '邏輯線' and o['角色'] == '約束·取整'), None)
    if 表文 and 結['判'] == '拒' and ('不是整數' in str(結['拒因'])) and 約束 and (約束['量'] != '要整數'):
        表文 = re.sub('可數 不可分', '可分', 表文)
        結 = dict(_模擬(表文), 放寬='所求整件標籤先放寬，取整交邏輯線約束')
    值 = 結['值'] if 結['判'] == '答' else None
    餘 = (問 or {}).get('餘數')
    if 餘 and 值 is not None:
        n, k = (F(值), F(餘['每份']))
        if n.denominator != 1 or k.denominator != 1 or k <= 0 or (n < 0):
            值 = None
            結 = dict(結, 判='拒', 值=None, 拒因=f'問·餘數：存量 {n}／每份 {k} 不是非負整數')
        else:
            沒用 = _數沒用(表文, str(n))
            因 = f"問·餘數：存量@最後 {n}（模擬）mod 每 {餘['容']} {k} = {n % k}（{問['格']}；每份 {餘['每份格']}）"
            if 沒用:
                分歧.append({'合併表': '題給數沒用到', '數們': 沒用})
                帳.append({'誰說': '合併', '主張': f"題給數 {'、'.join(沒用)} 沒用到", '角色': '數用盡', '格': None, '句號': None, '採用': True, '理由': '存量沒用到每個題給數 → 拒', '標': ['數用盡']})
                值 = None
                結 = dict(結, 判='拒', 值=None, 拒因='題給數沒用到')
            else:
                值 = str(n % k)
                結 = dict(結, 值=值, 存量=str(n), 鏈=[*(結.get('鏈') or []), 因], 取餘=True)
                帳.append({'誰說': '邏輯線', '主張': 因, '角色': '約束·取餘', '格': 問.get('格'), '句號': 問.get('句號'), '採用': True, '理由': '所求格＝問·餘數（守恆·所求·餘數）：存量照全部事件模擬、再對每份取餘', '標': ['約束', '取餘']})
    elif 值 is not None and 表文 is not 事['表']:
        沒用 = _數沒用(表文, 結['值'])
        if '所求＝其中一個' in 表文:
            沒用 = [n for n in 沒用 if not re.search(f'^量 \\S+ = {re.escape(n)}$|^t0 量\\([^)]*, {re.escape(n)}\\)$', 表文, re.M)]
        if 沒用:
            分歧.append({'合併表': '題給數沒用到', '數們': 沒用})
            帳.append({'誰說': '合併', '主張': f"題給數 {'、'.join(沒用)} 沒用到", '角色': '數用盡', '格': None, '句號': None, '採用': True, '理由': '答案沒用到每個題給數 → 拒', '標': ['數用盡']})
            值 = None
    矛盾 = next((o for o in 意見們 if o['角色'] == '矛盾' or str(o.get('拒因') or '').find('矛盾') >= 0), None)
    覆核 = []
    for o in 意見們:
        if o['誰說'] == '英文線':
            continue
        if o is 約束:
            if 值 is not None and F(值).denominator != 1:
                新 = _取整(值, o['量'])
                if 新 is None:
                    記(o, False, f'答 {值} 不是整數、方向沒說（要整數）→ 拒')
                    分歧.append({'格': o['格'], '句號': o.get('句號'), '片段': o.get('原文片段'), '執行': f"{值}（{o.get('單位')} 當可分）", '邏輯線': '要整數'})
                    值 = None
                else:
                    分歧.append({'格': o['格'], '句號': o.get('句號'), '片段': o.get('原文片段'), '執行': f"{值}（{o.get('單位')} 當可分）", '邏輯線': f"{o['量']} → {新}", '裁': '邏輯線（所求是整件）'})
                    記(o, True, f"{值} 不是整數、所求是整件 → {o['量']} {新}")
                    值 = str(新)
            else:
                記(o, False if 值 is None else True, '答已是整數，約束滿足' if 值 is not None else '沒有值可套約束')
            continue
        if o is 矛盾:
            記(o, True, '矛盾 → 回頭請英文線覆核 ' + ','.join((f'S{h}' for h in o.get('句號們') or [])))
            覆核 = 英文線(題文, 事, 只句=o.get('句號們') or [])
            for c in 覆核:
                記(c, False, '覆核：' + ('同主線讀法' if any((_同事件(c, g) or (str(g.get('量')) == str(c.get('量')) and g['角色'] == c['角色']) for g in 格們)) else '讀法不同'))
            分歧.append({'格': o.get('格'), '句號們': o.get('句號們'), '主張': o['主張'], '卡在': [f"{g['格']} S{g.get('句號')}「{g.get('片段')}」" for g in 格們 if g.get('句號') in (o.get('句號們') or []) and g['角色'] != '問']})
            值 = None
            continue
        if o['誰說'] == 'RPG線':
            if o.get('判') == '答' and 值 is not None and (F(o['量']) != F(值)):
                記(o, False, f"主線原表執行得 {o['量']}，合併後是 {值}")
            else:
                記(o, o.get('判') == '答' and 值 is not None, '跟合併答同' if o.get('判') == '答' and 值 is not None else f"不採：{o['主張']}")
            continue
        記(o, o['角色'] in ('一致',) and 值 is not None and (o.get('量') is not None) and (F(o['量']) == F(值)) or (o['角色'] == '缺格' and 值 is None), o['主張'])
    return {'答': 值, '表': 表文, '模擬': 結, '格們': 格們, '分歧': 分歧, '帳': 帳, '覆核': 覆核}

def _候選源(合):

    def 三線源(題文, 卡點=None):
        out = []
        for i, o in enumerate(合['帳']):
            out.append({'候選': f"{o['誰說']}:{i}", '名': o.get('角色') or '?', '層': '事實', '改寫或事實列': [], '原句片段': o.get('主張'), '答': 合['答'] if o['採用'] else None, '來源': o['誰說']})
        out.append({'候選': '三線合併', '名': '合併', '層': '事實', '改寫或事實列': 合['表'] or '', '答': 合['答'], '原句片段': '', '來源': '三線'})
        return out
    三線源.__name__ = '三線源'
    return 三線源

def _保留所有權(題文, 合):
    if os.environ.get('三線_保留所有權', '1') == '0' or 合.get('答') is None:
        return False
    句 = re.split('[.?!]\\s+', 題文.lower().strip().rstrip('?'))
    if len(句) != 4:
        return False
    起 = re.fullmatch('(?:the )?([a-z-]+) (?:owns|owned) (\\d+) ([a-z-]+(?: [a-z-]+){0,3})(?:, all stored [a-z-]+ at first)?', 句[0])
    if not 起:
        return False
    主, 量, 物 = 起.groups()
    主語 = f'(?:the )?{re.escape(主)}'
    if not re.fullmatch(f'how many {物} (?:does|did) {主語} (?:still )?own', 句[3]):
        return False
    借 = re.fullmatch(f'(?:{主語}|it|he|she) (?:lends|lent|loans|loaned) (\\d+) of them to (?:a |an |the )?([a-z-]+(?: [a-z-]+)?)(?: for the (?:day|week|month))?', 句[1])
    if not 借 or not 0 < int(借[1]) <= int(量):
        return False
    代 = 借[2].split()[-1]
    if not re.fullmatch(f'(?:the {代} (?:takes|took) those {物.split()[-1]} with it, and )?{主語} (?:keeps|kept|retains|retained) ownership of them', 句[2]):
        return False
    return any((g.get('角色') == '量·持有' and str(g.get('主')).lower() == 主 and (str(g.get('量')) == 量) for g in 合.get('格們', []))) and F(str(合['答'])) == int(量) - int(借[1])

def _驗(題文, 合, 標答):
    try:
        import 訂正吸收 as K
        列 = K.候選們(題文, None, [_候選源(合)])
        v = K.驗證(題文, 列, 標答)
        if _保留所有權(題文, 合) and (not any((n == '三線合併' for n, _ in v['篩掉']))):
            return {'篩掉': [*v['篩掉'], ('三線合併', '明示保留所有權，借出只改保管')], '對上': [], '最多': None}
        return {'篩掉': v['篩掉'], '對上': [c['候選'] for c in v['對上']], '最多': v['最多']}
    except Exception as e:
        return {'例外': f'{type(e).__name__}: {str(e)[:80]}'}
_歸還 = re.compile('\\b(?:is|are|was|were|gets?|got)?\\s*return(?:s|ed)?\\b', re.I)
_沒發生 = "(?:does not|doesn't|did not|didn't|do not|don't|plans? to|planned to|wants? to|wanted to|will|is going to|are going to|decides? not to|decided not to|has not|hasn't|have not|haven't)"

def _原形(w):
    w = w.lower()
    if w.endswith('ing'):
        b = w[:-3]
        if len(b) > 2 and b[-1] == b[-2] and (b[-1] not in 'ls'):
            b = b[:-1]
        return b if b not in ('mak', 'tak', 'giv', 'sav', 'us', 'trad', 'receiv') else b + 'e'
    if w.endswith('ed'):
        return w[:-2]
    return w[:-1] if w.endswith('s') else w

def _分支答(題文, 事, 合, 改們):
    全名 = {}
    if os.environ.get('三線雙解多字名詞', '1') != '0':
        單們 = {g.get('單位') for g in 合['格們'] if g['角色'] != '問' and g.get('單位') and (' ' in str(g.get('單位')))}
        for g in 合['格們']:
            u = g.get('單位')
            if g['角色'] == '問' and u and (g['格'] not in 改們):
                配 = [x for x in 單們 if str(x).split()[0] == u]
                if len(配) == 1 and (not any((g2.get('單位') == u for g2 in 合['格們'] if g2['角色'] != '問'))):
                    全名[g['格']] = 配[0]
    格們 = []
    for g in 合['格們']:
        g = dict(g)
        if g['格'] in 全名:
            g['單位'] = 全名[g['格']]
        c = 改們.get(g['格'])
        if c == '略':
            g.update(併入='雙解略', 狀態='定')
        elif c:
            g.update(c, 狀態='定', 改=True)
        格們.append(g)
    if any((not _定(g) for g in 格們)):
        return None
    if _含子序(事.get('表')) or _格含子序(格們):
        return None
    分支表 = 表自格(格們, 事.get('名'))
    if 分支表 is None:
        return None
    結 = _模擬(分支表)
    return 結['值'] if 結['判'] == '答' else None

def 條件答案(題文, 事, 意見們, 合):
    if not 題文:
        return []
    out = []
    句們 = 事['句們']
    問 = 句們[-1] if 句們 and 句們[-1]['原文'].rstrip().endswith('?') else None
    for x in 句們[:-1] if 問 else 句們:
        s = x['原文']
        m = _歸還.search(s)
        if not m or re.search('\\breturn(?:s|ed)?\\b[^,.]*\\b(?:to|from|back to)\\b', s, re.I) or re.search('\\b(?:receive|receives|received|get|gets|got)\\b[^,.]*\\breturned\\b', s, re.I):
            continue
        v = next((y for y in _數們(s[:m.end() + 40]) if y), None)
        g = next((g for g in 合['格們'] if g.get('句號') == x['句號'] and g.get('量') == str(v)), None)
        if g is None:
            continue
        單 = g.get('單位') or (問 and next((g2.get('單位') for g2 in 合['格們'] if g2['角色'] == '問'), None))
        主 = g.get('主') if g.get('主') not in (None, '?') else '帳主'
        答們 = []
        for 讀, 角 in (('還回來（得）', '移轉·得'), ('還出去（失）', '移轉·失')):
            a = _分支答(題文, 事, 合, {g['格']: {'角色': 角, '量': str(v), '單位': 單, '主': 主, '時點': 't0'}})
            答們.append({'型': '歸還方向', '讀法': 讀, '答': a, '格': g['格'], '句號': x['句號']})
        if all((c['答'] is not None for c in 答們)):
            out += 答們
    if 問:
        m = re.match('\\s*(?:After|If|Having|Once)\\s+(?:(?![a-z]+ing\\b)\\w+\\s+)?(?P<v>[a-z]+(?:ing|ed|s)?)(?:\\s+(?P<prt>away|out|up|back|off|down))?\\s+(?:the\\s+)?(?P<n>\\d[\\d,]*)\\s+(?P<o>\\w+)', 問['原文'])
        if m:
            L = _原形(m['v'])
            身 = next((x for x in 句們[:-1] if re.search(f'\\b{_沒發生}\\s+(?:\\w+\\s+)?{L}\\w*\\b', x['原文'], re.I)), None)
            if 身:
                v = F(m['n'].replace(',', ''))
                片 = ' ' + m['prt'] if m['prt'] else ''
                向 = _方向(m['v'] + 片) or _方向(L + 's' + 片) or _方向(L + 'ed' + 片) or _方向(m['v']) or _方向(L + 's') or _方向(L + 'ed')
                qg = next((g for g in 合['格們'] if g.get('句號') == 問['句號'] and g.get('量') == str(v) and (g['角色'] != '問')), None)
                bg = [g for g in 合['格們'] if g.get('句號') == 身['句號'] and g.get('量') == str(v)]
                if 向 and (qg or bg):
                    主 = next((g.get('主') for g in 合['格們'] if g['角色'] == '問'), '帳主')
                    主格, 其餘 = (qg, bg) if qg else (bg[0], bg[1:])
                    改A = {主格['格']: {'角色': 向, '量': str(v), '單位': _單(m['o']), '主': 主, '時點': 't0'}, **{g['格']: '略' for g in 其餘}}
                    改B = {g['格']: '略' for g in [主格, *其餘]}
                    答們 = [{'型': '前提問句矛盾', '讀法': f"照問句前提 {m['v']} 發生", '答': _分支答(題文, 事, 合, 改A), '格': 主格['格'], '句號': 問['句號']}, {'型': '前提問句矛盾', '讀法': f'照題身沒 {L}', '答': _分支答(題文, 事, 合, 改B), '格': 主格['格'], '句號': 身['句號']}]
                    if all((c['答'] is not None for c in 答們)):
                        out += 答們
    return out
_歧義型快 = {}

def _歧義鍵(c):
    if '型' not in _歧義型快:
        try:
            _歧義型快['型'] = {d['名']: d for d in json.load(open(HERE / '知識庫' / '歧義型.json', encoding='utf-8'))['型']}
        except Exception:
            _歧義型快['型'] = {}
    d = _歧義型快['型'].get(c.get('型')) or {}
    return next((x['鍵'] for x in d.get('讀法') or [] if str(c.get('讀法') or '').startswith(x['鍵'])), None)

def 解(題文, 標答=None, 記帳=True, 題號=None, 跑法='表'):
    if not 開():
        return None
    事 = 事實表(題文)
    意見們 = 英文線(題文, 事) + 邏輯線(事) + RPG線(事)
    合 = 合併(題文, 事, 意見們, 標答)
    if 合['表'] and 合['表'] != 事.get('表'):
        事2 = dict(事, 格們=合['格們'], 表=合['表'])
        for o in 邏輯線(事2, 合['表']) + RPG線(事2, 合['表']):
            if o['角色'] == '約束·取整':
                continue
            o = dict(o, 主張='複核合併表：' + o['主張'], 複核=True)
            意見們.append(o)
            值 = 合['答']
            if o['角色'] == '矛盾':
                合['帳'].append({'誰說': o['誰說'], '主張': o['主張'], '角色': o['角色'], '格': o.get('格'), '句號': o.get('句號'), '標': o.get('標') or [], '採用': True, '理由': '合併表方程矛盾 → 拒'})
                合['分歧'].append({'誰說': o['誰說'], '合併答': 值, '複核': o['主張']})
                合['答'] = None
            elif o.get('量') is not None and 值 is not None and (o['角色'] in ('一致', '執行')):
                同 = F(str(o['量'])) == F(str(合['模擬']['存量'])) if 合['模擬'].get('取餘') else F(str(o['量'])) == F(str(值)) or (合['模擬'].get('值') is not None and F(str(o['量'])) == F(str(合['模擬']['值'])))
                合['帳'].append({'誰說': o['誰說'], '主張': o['主張'], '角色': o['角色'], '格': o.get('格'), '句號': o.get('句號'), '標': o.get('標') or [], '採用': 同, '理由': '複核同值' if 同 else f"複核得 {o['量']} ≠ 合併 {值} → 拒"})
                if not 同:
                    合['分歧'].append({'誰說': o['誰說'], '合併答': 值, '複核': o['主張']})
                    合['答'] = None
            else:
                合['帳'].append({'誰說': o['誰說'], '主張': o['主張'], '角色': o['角色'], '格': o.get('格'), '句號': o.get('句號'), '標': o.get('標') or [], '採用': False, '理由': '複核沒有值（不改合併答）'})
    條 = 條件答案(題文, 事, 意見們, 合) if os.environ.get('三線雙解', '1') != '0' else []
    條 = [dict(c, 鍵=_歧義鍵(c)) for c in 條 if os.environ.get(f"雙解_{c.get('型')}", '1') != '0']
    if len({c['答'] for c in 條}) >= 2:
        合['帳'].append({'誰說': '合併', '主張': '已知歧義：' + '；'.join((f"若{c['讀法']} → {c['答']}" for c in 條)), '角色': '雙解', '格': 條[0].get('格'), '句號': 條[0].get('句號'), '標': ['雙解'], '採用': True, '理由': '兩讀法答案不同 → 單一答改拒'})
        合['答'] = None
    造 = _造表線(題文, 事, 合, 意見們, 條, 標答, 題號)
    驗 = _驗(題文, 合, 標答)
    if 驗.get('篩掉') and any((n == '三線合併' for n, _ in 驗['篩掉'])):
        合['答'] = None
        if 造.get('採用'):
            造.update(採用=False, 理由='驗證篩掉')
            for a in 合['帳']:
                if a.get('誰說') == '造表線':
                    a.update(採用=False, 理由='造表救的答被驗證篩掉')
    對 = None if 標答 is None or 合['答'] is None else F(合['答']) == F(str(標答).replace(',', ''))
    r = {'題號': 題號, '題': 題文, '跑法': 跑法, '主讀': 事['主讀'], '主讀拒因': 事['主讀拒因'], '格們': 事['格們'], '意見們': 意見們, '合併表': 合['表'], '答': 合['答'], '分歧': 合['分歧'], '帳': 合['帳'], '驗證': 驗, '條件答案': 條, '模擬': 合['模擬'], '格們_合併': 合['格們'], '標答': None if 標答 is None else str(標答), '對錯': None if 標答 is None else '拒' if 合['答'] is None else '對' if 對 else '錯', '通報': f"【三線】{('答 ' + str(合['答']) if 合['答'] is not None else '拒')}" + ('；條件答案：' + '；'.join((f"若{c['讀法']} → {c['答']}" for c in 條)) if len({c['答'] for c in 條}) >= 2 else '') + '（只通報，主答照舊）'}
    r['造表線'] = 造
    if 造.get('採用') and 記帳 and (r['對錯'] == '錯'):
        import 三線_造表線 as Z
        Z.登記關閉(造.get('走過'), 題號, 題文, 合['答'], 標答, 造.get('表'))
    r['來源核對'] = _來源核對現役(事, 合)
    r['四欄'] = {'工具可算': 合['模擬'].get('值') is not None or 合['答'] is not None, '來源核實': r['來源核對']['狀態'], '主答採用': False, '標答相同': r['對錯'] == '對' if r['對錯'] in ('對', '錯') else None}
    if 記帳:
        寫帳(r)
    return r

def _造表線(題文, 事, 合, 意見們, 條, 標答, 題號):
    if os.environ.get('三線_造表線', '1') == '0':
        return {'說': '關'}
    try:
        import 三線_造表線 as Z
    except Exception as e:
        return {'說': f'載不到 {type(e).__name__}'}
    if not Z.開():
        return {'說': '沒有造表目錄'}
    z = Z.造表(題文, 事.get('句們'))
    out = {'值': z.get('值'), '說': z.get('說'), '走過': z.get('走過'), '簽名': Z.簽名(z.get('走過')), '表': z.get('表'), '採用': False}
    if z.get('值') is None:
        return out
    try:
        v = F(str(z['值']))
    except (ValueError, ZeroDivisionError):
        return dict(out, 理由='值不是數')
    名, 格們 = Z.轉格(z, 事.get('句們'))
    問 = next((g for g in 格們 if g['角色'] == '問'), None)
    帳 = {'誰說': '造表線', '主張': f"造表2 表算得 {z['值']}（{out['簽名']}）", '角色': '答', '格': (問 or {}).get('格'), '句號': (問 or {}).get('句號'), '標': ['造表']}
    意見們.append(_意見('造表線', 問, 帳['主張'], 0.7, 角色='答', 量=str(z['值']), 標=['造表'], 執行器='造表2（隔離工人）'))

    def 記(採用, 理由):
        合['帳'].append(dict(帳, 採用=採用, 理由=理由))
        out.update(採用=採用, 理由=理由)
        return out
    if 合['答'] is not None:
        return 記(False, '三線有答，造表同值（佐證，不改答）' if F(str(合['答'])) == v else f"三線答 {合['答']} ≠ 造表 {z['值']}（只記分歧，不改答）")
    if 合['分歧'] or len({c['答'] for c in 條}) >= 2:
        return 記(False, '三線是故意拒（分歧／雙解），造表不救')
    關 = Z.已關(z.get('走過'))
    if 關:
        return 記(False, f"寫法組合已關（{關.get('題號')} 採用且錯）")
    事Z = {'句們': 事.get('句們') or [], '格們': 格們, '表': z['表'], '名': 名, '主讀': '造表線', '主讀拒因': ''}
    核 = _來源核對現役(事Z, {'格們': 格們})
    out['來源核對'] = 核
    if 核['狀態'] == '來源不符':
        return 記(False, '來源核對不符：' + '；'.join(核['問題'][:3]))
    有格 = {g.get('句號') for g in 格們 if g['角色'] != '問'}
    缺句 = [r['句號'] for r in (事.get('句們') or [])[:-1] if r['句號'] not in 有格]
    if 缺句:
        out['遺漏句'] = 缺句
        return 記(False, '遺漏句：' + '、'.join((f'S{h}' for h in 缺句)) + ' 沒有任何格（照表算會漏事件）')
    複 = []
    for o in 邏輯線(事Z) + RPG線(事Z):
        if o['角色'] == '約束·取整':
            continue
        if o['角色'] == '矛盾':
            return 記(False, f"{o['誰說']} 複核矛盾：{o['主張'][:60]}")
        if o.get('量') is not None and o['角色'] in ('一致', '執行'):
            if F(str(o['量'])) != v:
                return 記(False, f"{o['誰說']} 複核得 {o['量']} ≠ 造表 {z['值']}")
            複.append(o['誰說'])
    合['答'] = z['值']
    return 記(True, '三線拒、造表救' + (f"（{'、'.join(複)} 複核同值）" if 複 else '（複核沒有值）'))

def _來源核對現役(事, 合):
    問題, 未明 = ([], [])
    句 = {x['句號']: x['原文'] for x in 事.get('句們') or []}
    活 = [g for g in 合['格們'] if _定(g) and (not g.get('併入')) and (g['角色'] not in ('問', '?')) and (g.get('量') is not None)]
    for g in 活:
        h = g.get('句號')
        if h is None or h not in 句:
            未明.append(f"缺來源:{g['格']}")
            continue
        if '英文線 每份×份數' in (g.get('來源們') or []):
            continue
        if g.get('句改寫') and g.get('用數') and all((F(str(u)) in _數們(句[h]) for u in g['用數'])):
            continue
        try:
            v = F(str(g['量']))
        except (ValueError, ZeroDivisionError):
            continue
        if v not in _數們(句[h]) and -v not in _數們(句[h]):
            問題.append(f"句號不含此數:{g['格']}（S{h} 沒有 {g['量']}）")
    事件 = [g for g in 活 if str(g['角色']).startswith('移轉')]
    for i, a in enumerate(事件):
        for b in 事件[i + 1:]:
            if (a.get('句號'), a['角色'], a.get('主'), a.get('收方'), str(a['量']), _單(a.get('單位') or '')) == (b.get('句號'), b['角色'], b.get('主'), b.get('收方'), str(b['量']), _單(b.get('單位') or '')):
                問題.append(f"疑同事件重算:{a['格']},{b['格']}（S{a.get('句號')}）")
    return {'狀態': '來源不符' if 問題 else '未明' if 未明 else '句號相符（未逐句核實）', '問題': 問題 + 未明}

def 解表(表文, 標答=None, 來源=None, 題號=None, 記帳=False):
    名, 格們 = _格自表(表文, None, 來源)
    事 = {'句們': [], '格們': 格們, '表': 表文, '名': 名, '主讀': '外來表', '主讀拒因': ''}
    意見們 = 邏輯線(事) + RPG線(事)
    合 = 合併('', 事, 意見們, 標答)
    r = {'題號': 題號, '跑法': '只表', '意見們': 意見們, '答': 合['答'], '分歧': 合['分歧'], '帳': 合['帳'], '模擬': 合['模擬']}
    if 記帳:
        寫帳(r)
    return r

def 寫帳(r):
    帳檔.parent.mkdir(parents=True, exist_ok=True)
    x = {k: r.get(k) for k in ('題號', '題', '跑法', '主讀', '答', '標答', '對錯')}
    x['線們'] = [{k: o.get(k) for k in ('誰說', '主張', '採用', '理由', '格', '句號', '標')} for o in r.get('帳', [])]
    x['主讀拒因'] = r.get('主讀拒因')
    x['合併表'] = r.get('合併表') or (r.get('模擬') or {}).get('表')
    x['合併取值'] = {k: (r.get('模擬') or {}).get(k) for k in ('判', '值', '拒因', '取餘', '放寬')}
    x['格們'] = [{k: g.get(k) for k in ('格', '句號', '角色', '主', '量', '單位', '時點', '狀態', '併入', '來源們')} for g in r.get('格們_合併') or r.get('格們') or []]
    x['意見們'] = [{k: o.get(k) for k in ('誰說', '主張', '角色', '量', '單位', '格', '句號', '標', '執行器')} for o in r.get('意見們') or []]
    x['條件答案'] = r.get('條件答案')
    x['分歧'] = r.get('分歧')
    x['來源核對'] = r.get('來源核對')
    x['四欄'] = r.get('四欄')
    __import__('鎖追加_入口').追加(帳檔, json.dumps(x, ensure_ascii=False, default=str))

def 採用率(路徑=None):
    表 = {}
    for l in open(路徑 or 帳檔, encoding='utf-8'):
        x = json.loads(l)
        for o in x.get('線們') or []:
            標 = o.get('標') or []
            接頭 = '代跑' if '代跑' in 標 or '句型後備' in 標 else '真' if {'讀一句', 'fact_bridge', 'G1', '守恆·每份量', '取餘', '造表'} & set(標) else '其他'
            t = 表.setdefault(f"{o['誰說']}·{接頭}", {'說': 0, '採用': 0, '採用且對': 0, '採用且錯': 0})
            t['說'] += 1
            if o['採用']:
                t['採用'] += 1
                if x.get('對錯') == '對':
                    t['採用且對'] += 1
                elif x.get('對錯') == '錯':
                    t['採用且錯'] += 1
    return 表
_內建 = {'邏輯線': 邏輯線, 'RPG線': RPG線}
三線鏡像目錄 = HERE / '三線鏡像'
_載入快取: dict = {}
呼叫帳: dict = {}

def 三線檔(名):
    版 = os.environ.get(f'三線版本_{名}') or os.environ.get('三線版本', '鏡像')
    if 版 == '內建':
        return (版, None)
    目錄 = Path(os.environ.get(f'三線_GPT目錄_{名}') or os.environ.get('三線_GPT目錄', '__internal__/視窗AI(APP)用\\三線GPT版')) if 版 == 'GPT' else 三線鏡像目錄
    return (版, 目錄 / f'{名}.py')

def _三線來源(名):
    版, p = 三線檔(名)
    if p is None:
        return (None, '內建')
    if not p.exists():
        return (None, '內建') if 版 != 'GPT' else (None, f'GPT 版沒有 {p}')
    鍵 = (str(p), p.stat().st_mtime)
    if 鍵 not in _載入快取:
        import importlib.util
        spec = importlib.util.spec_from_file_location(f'三線_{版}_{名}', p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _載入快取[鍵] = getattr(m, 名)
    return (_載入快取[鍵], 版)
_意見欄 = ('原文片段', '角色', '量', '單位', '時點', '信心', '格', '句號')

def _補欄(out):
    if not isinstance(out, (list, tuple)) or not all((isinstance(o, dict) and '誰說' in o and ('主張' in o) for o in out)):
        raise TypeError('意見們要是 list[dict]，每筆至少有 誰說、主張')
    for o in out:
        for k in _意見欄:
            o.setdefault(k, None)
    return list(out)

def _通報(名, 話):
    return _意見('三線版本', None, f'{名}：{話}'[:160], 0.0, 角色='通報')

def _派(名):

    def 線(*a, **kw):
        try:
            f, 來源 = _三線來源(名)
        except Exception as e:
            f, 來源 = (None, f'載入失敗：{e!r}'[:120])

        def 記(用, 退=None):
            k = (名, 用, f.__code__.co_filename if 退 is None and hasattr(f, '__code__') else None, 退)
            呼叫帳[k] = 呼叫帳.get(k, 0) + 1
        if f is None:
            out = _內建[名](*a, **kw)
            if 來源 != '內建':
                out = list(out) + [_通報(名, f'退回內建版（{來源}）')]
            記('內建', None if 來源 == '內建' else 來源)
            return out
        try:
            out = _補欄(f(*a, **kw))
            記(來源)
            return out
        except Exception as e:
            記('內建', f'{來源} 版出錯：{e!r}'[:160])
            return list(_內建[名](*a, **kw)) + [_通報(名, f'{來源} 版出錯，退回內建版：{e!r}')]
    線.__name__ = 名
    return 線
_內建['英文線'] = 英文線
英文線 = _派('英文線')
邏輯線 = _派('邏輯線')
RPG線 = _派('RPG線')
if __name__ == '__main__':
    if sys.argv[1:2] == ['一題']:
        r = 解(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, 記帳=False)
        print(json.dumps({k: r[k] for k in ('主讀', '主讀拒因', '格們', '意見們', '合併表', '答', '分歧', '帳', '驗證')}, ensure_ascii=False, indent=1, default=str))
    elif sys.argv[1:2] == ['採用率']:
        print(json.dumps(採用率(), ensure_ascii=False, indent=1))
