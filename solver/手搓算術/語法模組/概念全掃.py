# -*- coding: utf-8 -*-
import os
import re
_必定 = ('字積木', '時點', '所求')
_文脈 = {}

def 開():
    return os.environ.get('概念全掃', '1') != '0'
_接 = re.compile('\\s*(,\\s*and\\s+then|,\\s*then|;\\s*then|\\s+and\\s+then|;|,\\s*and|\\s+and(?=\\s+(?:he|she|they)\\s+[a-z]+))\\s+')

def 切子句(s):
    s = s.strip()
    片們, 接們 = ([], [None])
    i = 0
    for m in _接.finditer(s):
        if re.fullmatch('(?:[A-Z][a-z]+,\\s*)*[A-Z][a-z]+', s[i:m.start()].strip()):
            continue
        片們.append(s[i:m.start()])
        接們.append(m.group(1).strip(' ,;') or ';')
        i = m.end()
    片們.append(s[i:])
    return [(p.strip().rstrip('.!?'), 接們[k]) for k, p in enumerate(片們) if p.strip()]

def _句們(q):
    return [x for x in re.split('(?<=[.?!])\\s+(?=[A-Z$\\d])', q.strip()) if x.strip()]

def _字積木(c):
    try:
        from 拆解第八步 import 切積木
        塊 = 切積木(c)
    except Exception:
        return []
    out = []
    for 類, v in 塊:
        if 類 == '字':
            continue
        out.append({'概念': '字積木·' + 類, '讀法': v, '優先': 10})
    return out

def _時點(c, 是問):
    import 簡單帳 as 簡
    import 字組 as 字
    低 = c.lower()
    if 是問:
        鎖 = 'now' if re.search('\\b(?:now|left|at the end|in the end|still)\\b', 低) else 'before' if re.search('\\b(?:at first|in the beginning|originally|before)\\b', 低) else '末'
        求 = '差' if re.search('\\bdifference\\b|\\bhow many more\\b|\\bhow much more\\b|\\bhow many fewer\\b', 低) else '分數' if re.search('\\bwhat fraction\\b', 低) else '百分比' if re.search('\\bwhat percent', 低) else '合計' if re.search('\\b(?:in total|altogether|in all|combined|together|total)\\b', 低) else '每份' if re.search('\\beach\\b|\\bper\\b|\\bone\\b', 低) else '剩' if re.search('\\bleft\\b|\\bremain', 低) else '持有' if re.search('\\b(?:have|has|own|hold)\\b', 低) else '事件量'
        m = re.search('\\b(?:did|does|do|will)\\s+(?:[A-Z][a-z]+|he|she|they)\\s+([a-z]+)', c)
        return [{'概念': '時點·問句', '讀法': {'鎖': 鎖}, '優先': 10}, {'概念': '所求·' + 求, '讀法': {'動詞': m.group(1) if m else None}, '優先': 10}]
    if re.search('\\bwill\\b', 低) and re.search(簡._未來時, 低) or re.search(簡._意圖, 低):
        return [{'概念': '時點·未來', '讀法': {'發生': False}, '優先': 30}]
    詞 = set(re.findall('[a-z]+', 低))
    動 = set(字.字('簡單帳·得')) | set(字.字('簡單帳·失')) | set(字.字('給動詞')) | set(字.字('取自動詞')) | set(字.字('簡單帳·倍'))
    if 詞 & 動:
        return [{'概念': '時點·事件', '讀法': {'推時點': True, '動詞': sorted(詞 & 動)}, '優先': 20}]
    return [{'概念': '時點·狀態', '讀法': {'推時點': False}, '優先': 10}]

def _然後(c, 接, 前):
    if 接 and re.search('and|then', 接):
        return [{'概念': '結構·然後', '讀法': {'接': 接, '前子句': 前}, '優先': 15, '相容': ['時點·事件', '簡單帳·加', '簡單帳·減', '移轉'], '衝突': ['每份·單價']}]
    return []

def _簡單帳(c):
    import 簡單帳 as 簡
    try:
        e = 簡._事件(c, _文脈.get('簡讀') or 簡._讀())
    except Exception:
        return []
    if not e:
        return []
    t, S, x, v, o = e
    return [{'概念': '簡單帳·' + t, '讀法': {'主': S, '物': x, '值': str(v), '另': o if not isinstance(o, tuple) else [str(a) for a in o]}, '優先': 40}]

def _移轉(c):
    import 移轉帳 as 移
    try:
        r = 移.讀句(c)
    except Exception:
        return []
    if not r:
        return []
    讀 = {k: r[k] for k in ('型', '主', '動', '量', '物', '對', '還')}
    if r.get('集合'):
        讀['集合'] = {k: str(v) if v is not None else None for k, v in r['集合'].items() if k in ('名', '數', '在')}
    return [{'概念': '移轉' + ('·集合' if r.get('集合') else ''), '讀法': 讀, '優先': 50}]

def _每份(c):
    m = re.search('\\beach\\s+(?P<x>[a-z]+)(?:\\s+in\\s+(?:that|the|this)\\s+[a-z]+)?\\s+(?:costs?|cost|was|is|sold\\s+for)\\s+\\$?(?P<p>\\d+(?:\\.\\d+)?)', c, re.I) or re.search('\\bat\\s+\\$?(?P<p>\\d+(?:\\.\\d+)?)\\s+(?:each|apiece|per\\s+(?P<x>[a-z]+))', c, re.I)
    if not m:
        return []
    return [{'概念': '每份·單價', '讀法': {'物': m.groupdict().get('x'), '單價': m.group('p'), '屬': '前一筆量'}, '優先': 60, '衝突': ['結構·然後']}]

def _尺寸(c):
    import 尺寸
    try:
        出, _ = 尺寸._尺寸們(c)
    except Exception:
        return []
    return [{'概念': '尺寸·' + 軸, '讀法': {'值': str(v), '單位': u}, '優先': 40} for 軸, v, u, _sp in 出]

def _空間(c):
    import 空間模擬 as 空
    out = []
    d = 空._盒說(c + '.')
    if d:
        out.append({'概念': '空間·盒子', '讀法': {'三邊': [str(x) for x in d]}, '優先': 40})
    試 = 空._盒題(['A box is 1 cm long, 2 cm wide and 3 cm high.', c + '.', 'How tall is it now?']) if not d else None
    if 試 is not None and '值' in 試:
        out.append({'概念': '空間·擺放操作', '讀法': {'讀成': 試['過程'][-1]}, '優先': 40})
    if re.search('\\b(?:faces|is facing|turns (?:right|left|around))\\b', c):
        out.append({'概念': '空間·觀察者', '讀法': {'片段': c}, '優先': 40})
    return out

def _分數字(c):
    import 分數字
    try:
        新 = 分數字.換(c)
    except Exception:
        return []
    return [{'概念': '分數字', '讀法': {'改寫': 新}, '優先': 90}] if 新 != c else []

def _拆解8序列(c):
    try:
        from 拆解第八步 import 切積木, 積木類序
        序 = 積木類序(切積木(c))
    except Exception:
        return []
    out = []
    if '人物集合' in 序 and '擁有' in 序 and ('數量' in 序):
        out.append({'概念': '拆解8·成員合計', '讀法': {'序': 序}, '優先': 45})
    if '比例詞' in 序 and 序.count('所有格量') >= 2 and ('比' in 序):
        out.append({'概念': '拆解8·比例', '讀法': {'序': 序}, '優先': 45})
    if '差詞' in 序 and (序.count('所有格量') >= 2 or '人物集合' in 序):
        out.append({'概念': '拆解8·問差', '讀法': {'序': 序}, '優先': 45})
    return out
_字觸發 = (('簡單帳', _簡單帳), ('移轉', _移轉), ('每份', _每份), ('尺寸', _尺寸), ('空間', _空間), ('分數字', _分數字), ('拆解8', _拆解8序列))

def 掃(q):
    句們 = _句們(q)
    標註, 子數, 有數 = ([], 0, 0)
    try:
        import 簡單帳 as 簡
        _文脈['簡讀'] = 簡._讀()
    except Exception:
        _文脈['簡讀'] = None
    try:
        import 拆解並列回寫 as 並
        併 = 並.並列綁定(句們) if 並.並列開() else None
    except Exception:
        併 = None
    for i, s in enumerate(句們):
        是問 = s.rstrip().endswith('?')
        前 = None
        for j, (c, 接) in enumerate(切子句(s)):
            子數 += 1
            c = re.sub('(?i)^(?:then|later|after\\s+that|afterwards?|next|now|first|finally),?\\s+', '', c)
            貼 = []
            貼 += _字積木(c)
            try:
                貼 += _時點(c, 是問)
            except Exception:
                pass
            貼 += _然後(c, 接, 前)
            for _名, f in _字觸發:
                try:
                    貼 += f(c)
                except Exception:
                    continue
            if 併 and i < len(併[0]) and (併[0][i] != s) and (j == 0):
                貼.append({'概念': '並列綁定', '讀法': {'說': 併[1], '改寫': 併[0][i]}, '優先': 80})
            if any((x['概念'].split('·')[0] not in _必定 for x in 貼)):
                有數 += 1
            for x in 貼:
                x.update(句=i, 子=j, 片段=c)
                x.setdefault('相容', [])
                x.setdefault('衝突', [])
            標註 += 貼
            前 = c
    return {'標註': 標註, '子句數': 子數, '有概念子句數': 有數}

def 精簡(r):
    列 = {}
    for x in r['標註']:
        k = (x['句'], x['子'])
        列.setdefault(k, {'句': x['句'], '子': x['子'], '片段': x['片段'][:80], '概念們': []})['概念們'].append(x['概念'])
    return {'子句數': r['子句數'], '有概念子句數': r['有概念子句數'], '子句們': list(列.values())}

def 有概念(句):
    r = 掃(句.strip() if 句.strip().endswith(('.', '!', '?')) else 句.strip() + '.')
    return any((x['概念'].split('·')[0] not in _必定 or x['概念'] == '時點·未來' for x in r['標註']))

def 摘要(r):
    import collections
    計 = collections.Counter((x['概念'] for x in r['標註']))
    return f"子句 {r['子句數']}、有概念 {r['有概念子句數']}｜" + '、'.join((f'{k} {v}' for k, v in 計.most_common()))
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        r = 掃(q)
        print(q)
        print(' ', 摘要(r))
        for x in r['標註']:
            if not x['概念'].startswith('字積木'):
                print(f"   句{x['句']}.子{x['子']}〔{x['概念']}〕{x['讀法']}｜{x['片段'][:60]}")
