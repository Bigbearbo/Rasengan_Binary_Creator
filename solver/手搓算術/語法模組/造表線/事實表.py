# -*- coding: utf-8 -*-
import re
角色們 = ('持有量', '事件變化量', '群體個數', '每份量', '次數', '比較·差', '比較·倍', '單價', '總量', '所求')
_錢物 = {'spend', 'paid', 'net', 'earn', 'cost', 'money', 'dollar', 'price'}

def _值(x):
    m = re.fullmatch('(x\\d+)=(.+)', x.strip())
    if m:
        return (m.group(1), m.group(2))
    m = re.fullmatch('(y\\d+)(?:=\\?)?', x.strip())
    if m:
        return (m.group(1), None)
    return (None, x.strip()) if re.fullmatch('-?\\d[\\d./]*', x.strip()) else (x.strip(), None)

def 自表(表文, 列源=None, 句態=None, 未實現=None, 句們=None, 來源=None):
    名 = {}
    for m in re.finditer('(?m)^名 (\\S+) = (.+?) ;', 表文 or ''):
        名[m.group(1)] = m.group(2).strip()
    行源 = {}
    for 子句, 行們 in 列源 or []:
        for L in 行們:
            行源.setdefault(str(L).split('#')[0].strip(), 子句)
    號 = {x['line']: x for x in 來源 or []}
    列們 = (表文 or '').splitlines()
    個數格 = set()
    for L in 列們:
        m = re.search('重複\\((\\S+?)\\.(\\S+?)(?:@t\\d+)?, ', L)
        if m:
            個數格.add((m.group(1), m.group(2)))
    out = []

    def 加(i, L, **k):
        身 = L.split('#')[0].strip()
        子 = 行源.get(身) or (號.get(i) or {}).get('子句')
        r = {'行': i, '列': L, '類': k.pop('類'), '主': None, '對': None, '物': None, '物名': None, '值': None, '變數': None, '角色': '', '單位': None, '時點': None, '實現': '實際', '句號': (號.get(i) or {}).get('origin', {}).get('event_id'), '子句': 子}
        r.update(k)
        if r['物'] and (not r['物名']):
            r['物名'] = 名.get(r['物'])
        if r['單位'] is None and r['物名']:
            r['單位'] = r['物名']
        if '【預設】' in L:
            r['實現'] = '預設'
        elif 子 and (句態 or {}).get(子) == '預期' and (r['類'] not in ('名', '問')):
            r['實現'] = '預期·已進帳'
        m = re.match('^t(\\d+) ', 身)
        if m:
            r['時點'] = 't' + m.group(1)
        out.append(r)
        return r
    for i, L in enumerate(列們, 1):
        身 = L.split('#')[0].strip()
        if not 身:
            continue
        if 身.startswith('名 '):
            加(i, L, 類='名')
            continue
        if 身.startswith('問'):
            m = re.match('問\\s+(\\S+?)\\.(\\S+?)(?:\\s*@\\s*(t\\d+))?$', 身)
            r = 加(i, L, 類='問', 角色='所求', **{'主': m.group(1), '物': m.group(2)} if m else {'變數': 身.split()[-1]})
            if m and m.group(3):
                r['時點'] = m.group(3)
            continue
        m = re.match('^量 (y\\d+) = \\?$', 身)
        if m:
            加(i, L, 類='未知', 變數=m.group(1))
            continue
        m = re.match('^t\\d+ 量\\((\\S+?), (\\S+?), (.+)\\)$', 身)
        if m:
            v, 值 = _值(m.group(3))
            加(i, L, 類='量', 主=m.group(1), 物=m.group(2), 變數=v, 值=值, 角色='群體個數' if (m.group(1), m.group(2)) in 個數格 else '持有量')
            continue
        m = re.match('^t\\d+ 重複\\((.+?), (移[轉動])\\((\\S+?) -> (\\S+?), (\\S+?), (.+?)\\)\\)$', 身)
        if m:
            v, 值 = _值(m.group(6))
            r = 加(i, L, 類='重複', 主=m.group(3), 對=m.group(4), 物=m.group(5), 變數=v, 值=值, 角色='每份量')
            n = m.group(1)
            nv, n值 = _值(n) if not re.search('[.@]', n) or re.fullmatch('x\\d+=.+', n) else (n, None)
            r['次數'] = n值 if n值 is not None else n
            r['單位'] = (r['物名'] or '?') + '/份'
            continue
        m = re.match('^t\\d+ (移[轉動])\\((\\S+?) -> (\\S+?), (\\S+?), (.+)\\)$', 身)
        if m:
            v, 值 = _值(m.group(5))
            加(i, L, 類='移轉' if m.group(1) == '移轉' else '移動', 主=m.group(2), 對=m.group(3), 物=m.group(4), 變數=v, 值=值, 角色='事件變化量')
            continue
        m = re.match('^t\\d+ 比較\\((\\S+?), (\\S+?), (\\S+?), (差|倍) (.+)\\)$', 身)
        if m:
            v, 值 = _值(m.group(5))
            兩邊是量 = bool(re.fullmatch('[xy]\\d+', m.group(1)) or re.fullmatch('[xy]\\d+', m.group(2)))
            物名 = 名.get(m.group(3), '')
            角 = '比較·' + m.group(4)
            if m.group(4) == '倍' and 兩邊是量:
                角 = '單價' if 物名.split()[-1:] and 物名.split()[-1] in _錢物 else '比較·倍'
            加(i, L, 類='比較', 主=m.group(1), 對=m.group(2), 物=m.group(3), 變數=v, 值=值, 角色=角)
            continue
        m = re.match('^t\\d+ 加總\\((.+?), (.+)\\)$', 身)
        if m:
            v, 值 = _值(m.group(1))
            加(i, L, 類='加總', 變數=v, 值=值, 角色='總量', 對=m.group(2))
            continue
        加(i, L, 類='?')
    for L in 未實現 or []:
        身 = str(L).split('#')[0].strip()
        m = re.match('^t\\d+ (?:重複\\(.+?, )?(移[轉動]|量)\\((.+?)\\)+$', 身)
        r = {'行': None, '列': L, '類': '移轉' if '移' in 身 else '量', '主': None, '對': None, '物': None, '物名': None, '值': None, '變數': None, '角色': '事件變化量' if '移' in 身 else '持有量', '單位': None, '時點': None, '實現': (句態 or {}).get(行源.get(身)) if (句態 or {}).get(行源.get(身)) in ('否定', '差點') else '預期', '句號': None, '子句': 行源.get(身)}
        mv = re.search('\\b(x\\d+)=([^,)]+)', 身)
        if mv:
            r['變數'], r['值'] = (mv.group(1), mv.group(2))
        mp = re.fullmatch('未實現 (\\S+)', 身)
        if mp:
            r['類'], r['角色'], r['值'] = ('未實現', '', mp.group(1))
        out.append(r)
    if 句們 and any((r['子句'] and r['句號'] is None for r in out)):
        pass
    return out

def 文(事):
    return '\n'.join((r['列'] for r in sorted((r for r in 事 if r['行'] is not None), key=lambda r: r['行'])))

def 查角色(事):
    問題 = []
    格角 = {}
    for r in 事:
        if r['類'] == '量' and r['實現'] != '預設':
            格角.setdefault((r['主'], r['物']), set()).add(r['角色'])
    for r in 事:
        if r['類'] == '比較' and r['角色'] in ('比較·差', '比較·倍'):

            def 角(x):
                m = re.fullmatch('(\\S+?)\\.(\\S+?)(?:@t\\d+)?', x or '')
                k = (m.group(1), m.group(2)) if m else (x, r['物']) if x else None
                return 格角.get(k)
            a, b = (角(r['主']), 角(r['對']))
            if a and b and (not a & b):
                問題.append(f"第 {r['行']} 行 比較兩邊角色不同：{sorted(a)} 對 {sorted(b)}")
    for k, v in 格角.items():
        if len(v) > 1:
            問題.append(f'{k[0]}.{k[1]} 同一格有兩種角色：{sorted(v)}')
    return 問題
_族列 = [re.compile('^名 '), re.compile('^t\\d+ 量\\((?:人|處)\\d+, 物\\d+, (?:[xy]\\d+=)?-?\\d+(?:\\.\\d+)?(?:/\\d+)?\\)$'), re.compile('^t\\d+ 移[轉動]\\((?:外|(?:人|處)\\d+) -> (?:外|(?:人|處)\\d+), 物\\d+, x\\d+=\\d+(?:\\.\\d+)?(?:/\\d+)?\\)$')]

def 族_存量移轉現在(表, 列源=None, 列源號=None, 原句們=None, 未實現列=None):
    行 = [L.split('#')[0].strip() for L in str(表).splitlines()]
    行 = [L for L in 行 if L]
    問 = [L for L in 行 if L.startswith('問')]
    if len(問) != 1:
        return (False, '問句不是一格')
    m = re.match('^問 (?:人|處)\\d+\\.物\\d+ @ t(\\d+)$', 問[0])
    if not m:
        return (False, '問的不是某人某處的一格：' + 問[0][:40])
    末 = max([int(x) for L in 行 for x in re.findall('^t(\\d+) ', L)] or [0])
    if int(m.group(1)) != 末:
        return (False, '問的不是現在（最後的時點）')
    for L in 行:
        if L.startswith('問'):
            continue
        if not any((p.match(L) for p in _族列)):
            return (False, '有這一族以外的列：' + L[:50])
    if 原句們:
        有 = {(列源號 or {}).get(k) for k, (_子, 列們) in enumerate(列源 or []) if 列們}
        缺 = [i for i in range(1, len(原句們)) if i not in 有]
        if 缺 and (not 未實現列):
            return (False, '有句子整句沒進表：' + '、'.join((f'第{i}句' for i in 缺)))
        if 缺 and 未實現列:
            return (False, '有句子沒進表（含沒實現的事，先不收）：' + '、'.join((f'第{i}句' for i in 缺)))
    return (True, '')
