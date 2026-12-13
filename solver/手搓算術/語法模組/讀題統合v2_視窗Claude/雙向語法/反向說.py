# -*- coding: utf-8 -*-
import sys, os, re, json, itertools
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
樹夾 = os.path.abspath(os.path.join(GM, '..', '規則樹'))
sys.path[:0] = [樹夾, os.path.join(GM, '資訊句')]
未知 = ('？', '?')
空 = ('—', '-', '', None)

def 剖(pat):
    i = 0

    def 串():
        nonlocal i
        項, 字 = ([], '')

        def 收():
            nonlocal 字
            if 字:
                項.append(('字', 字))
                字 = ''
        while i < len(pat) and pat[i] not in '|)':
            ch = pat[i]
            if pat.startswith('(?!', i) or pat.startswith('(?=', i):
                深 = 0
                while True:
                    深 += pat[i] == '('
                    深 -= pat[i] == ')'
                    i += 1
                    if 深 == 0:
                        break
            elif pat.startswith('(?:', i) or ch == '(':
                收()
                i += 3 if pat.startswith('(?:', i) else 1
                選 = [串()]
                while pat[i] == '|':
                    i += 1
                    選.append(串())
                i += 1
                可省 = i < len(pat) and pat[i] == '?'
                i += 可省
                項.append(('組', 選, 可省))
            elif ch == '{' and (m := re.match('\\{([^\\d{}][^{}]*)\\}', pat[i:])):
                收()
                項.append(('片', m.group(1)))
                i += m.end()
            elif ch == '<' and (m := re.match('<(?:([^:<>|]+):)?([^<>]+)>', pat[i:])):
                收()
                項.append(('格', m.group(1), m.group(2)))
                i += m.end()
            elif ch == '\\':
                if pat[i + 1] not in 'bB':
                    字 += pat[i + 1]
                i += 2
            elif ch in '^$':
                i += 1
            elif ch == '?' and 字:
                i += 1
            else:
                字 += ch
                i += 1
        收()
        return ('串', 項)
    return 串()

def 格名(節):
    if 節[0] == '串':
        return set().union(*[格名(x) for x in 節[1]]) if 節[1] else set()
    if 節[0] == '格':
        return {節[1]} if 節[1] else {'動'}
    if 節[0] == '組':
        return set().union(*[格名(x) for x in 節[1]])
    return set()

def 造(節, 欄, 動詞):
    種 = 節[0]
    if 種 == '字':
        return 節[1]
    if 種 == '片':
        return ''
    if 種 == '格':
        if 節[1] is None or 節[1] == '動':
            return 動詞(節[2])
        return 欄.get(節[1])
    if 種 == '串':
        out = ''
        for x in 節[1]:
            s = 造(x, 欄, 動詞)
            if s is None:
                return None
            out += s
        return out
    選, 可省 = (節[1], 節[2])
    有 = lambda x: {k for k in 格名(x) if k != '動'}
    if 可省:
        cand = [x for x in 選 if 有(x) and 有(x) <= set(欄)]
        return 造(cand[0], 欄, 動詞) or '' if cand else ''
    for x in sorted(選, key=lambda x: -len(有(x) & set(欄))):
        s = 造(x, 欄, 動詞)
        if s is not None:
            return s
    return None
_載 = None

def 載():
    global _載
    if _載 is None:
        import glob
        葉 = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(樹夾, '葉子', '*', '*.json')))]
        類 = json.load(open(os.path.join(樹夾, '詞庫.json'), encoding='utf-8'))['類']
        _載 = ([(x['id'], x.get('種類'), 剖(x['樣式'])) for x in 葉], 類)
    return _載

def 詞類的詞(類, 名):
    out = []
    for n in 名.split('|'):
        c = 類.get(n, {})
        for w in c.get('詞', {}).values():
            out.append(w['形'][0])
        for 子 in c.get('包含', []):
            out += 詞類的詞(類, 子)
    return out

def _概(x):
    return x.get('概念') if isinstance(x, dict) else None

def 複數(物, 量):
    物 = str(物)
    if str(量) in ('1', 'one') or 物.endswith('s') or ' ' in 物:
        return 物
    return 物 + ('es' if 物.endswith(('x', 'ch', 'sh')) else 's')

def 格子(s):
    c, p = (_概(s), s.get('參數', []))
    純 = lambda v: isinstance(v, str) and re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?', v.strip()) is not None
    if c == '擁有' and len(p) >= 3 and 純(p[2]):
        return [{'主體': p[0], '量': p[2], '物': 複數(p[1], p[2])}] + ([{'主體': p[0], '量': '$' + p[2]}] if p[1] in ('usd', 'dollar') else [])
    if c == '擁有' and len(p) >= 3 and (_概(p[2]) == '乘') and (len(p[2]['參數']) == 2) and all(map(純, p[2]['參數'])) and s.get('_容器'):
        a, b = p[2]['參數']
        return [{'主體': p[0], '組數': a, '容器': 複數(s['_容器'], a), '量': b, '物': 複數(p[1], b)}]
    if c == '變化' and len(p) >= 3 and isinstance(p[2], str) and 純(p[2].lstrip('+-')):
        v = p[2].lstrip('+-')
        return [{'主體': p[0], '量': v, '物': 複數(p[1], v), '_減': p[2].strip().startswith('-')}]
    if c == '移轉' and len(p) >= 4 and 純(p[3]):
        return [{'給方': p[0], '收方': p[1], '量': p[3], '物': 複數(p[2], p[3])}]
    if c == '每組' and len(p) >= 3 and 純(p[2]):
        return [{'容器': p[0], '量': p[2], '物': 複數(p[1], p[2])}]
    if c == '問題' and p:
        x = p[0]
        if _概(x) == '擁有' and len(x['參數']) >= 3 and (x['參數'][2] in 未知):
            return [{'主體': x['參數'][0], '物': 複數(x['參數'][1], 2)}, {'主體': x['參數'][0]}, {'物': 複數(x['參數'][1], 2)}]
        if _概(x) == '部分整體' and len(x['參數']) == 3 and isinstance(x['參數'][1], list) and (len(x['參數'][1]) == 2):
            return [{'甲': x['參數'][1][0], '乙': x['參數'][1][1], '物': 複數(x['參數'][2], 2)}]
    return []

def 候選句(s):
    葉, 類 = 載()
    是問 = _概(s) == '問題'
    out, 見 = ([], set())
    葉 = sorted(葉, key=lambda x: not any((g[1] in ('主體', '給方', '甲') and g[2] == '人' for g in _格們(x[2]))))
    for 欄 in 格子(s):
        可 = {k for k in 欄 if not k.startswith('_')}
        for id_, 種, 樹 in 葉:
            if (種 == '問句') != 是問 or (not 格名(樹) - {'動'} >= 可 and (not 是問)):
                continue
            if 是問 and (not 可 <= 格名(樹) - {'動'}):
                continue
            動類 = [x for x in _格們(樹) if x[1] in (None, '動')]
            詞組 = [詞類的詞(類, x[2])[:4] or [''] for x in 動類] or [['']]
            for 選 in itertools.islice(itertools.product(*詞組), 6):
                it = iter(選)
                句 = 造(樹, {k: str(v)[:1].upper() + str(v)[1:] if k in ('主體', '給方', '收方', '甲', '乙') else v for k, v in 欄.items()}, lambda _類: next(it, ''))
                if 句:
                    句 = re.sub('\\s+', ' ', 句).strip()
                    if 句 not in 見:
                        見.add(句)
                        out.append((id_, 句))
    return out

def _格們(節):
    if 節[0] == '格':
        return [節]
    if 節[0] in ('串',):
        return [g for x in 節[1] for g in _格們(x)]
    if 節[0] == '組':
        return [g for x in 節[1][:1] for g in _格們(x)]
    return []

def 同(a, b):
    import engine as E

    def 正(x):
        if isinstance(x, dict):
            p = [正(q) for q in x.get('參數', [])]
            if x.get('概念') == '擁有':
                p = p[:3]
            return (x.get('概念'), tuple(p))
        if isinstance(x, list):
            return tuple(map(正, x))
        x = str(x).strip().lower().lstrip('+')
        return E.singular(x) if re.fullmatch('[a-z-]+', x) else x.replace(',', '')
    return 正({'概念': a.get('概念'), '參數': a.get('參數')}) == 正({'概念': b.get('概念'), '參數': b.get('參數')})

def 說卡(parsed, 最多試=40):
    import 資訊句輸出 as O
    行 = [s for s in parsed if _概(s) != '未讀']
    候 = [候選句(s) for s in 行]
    選 = [0] * len(行)
    if not 行 or _概(行[-1]) != '問題' or any((not c for c in 候)):
        return {'句': [(s.get('句號'), c[0][1] if c else None, c[0][0] if c else None) for s, c in zip(行, 候)], '全說得出': False, '題目': None, '讀回': 0}
    對 = []
    for _ in range(最多試):
        句 = [候[k][選[k]][1] for k in range(len(行))]
        文 = '. '.join((x[0].upper() + x[1:] for x in 句[:-1])) + ('. ' if len(句) > 1 else '') + 句[-1][0].upper() + 句[-1][1:] + '?'
        回 = [x for x in O.read(文)['資訊句']]
        對 = [k < len(回) and len(回) == len(行) and 同(行[k], 回[k]) for k in range(len(行))]
        if all(對):
            return {'句': [(行[k].get('句號'), 句[k], 候[k][選[k]][0]) for k in range(len(行))], '全說得出': True, '題目': 文, '讀回': len(行)}
        錯 = [k for k in range(len(行)) if not 對[k] and 選[k] + 1 < len(候[k])]
        if not 錯:
            break
        選[錯[0]] += 1
    return {'句': [(行[k].get('句號'), 候[k][選[k]][1] if 對 and 對[k] else None, 候[k][選[k]][0]) for k in range(len(行))], '全說得出': False, '題目': None, '讀回': sum(對)}
if __name__ == '__main__':
    import 資訊句輸出 as O
    題 = ['Mia has 9 marbles. Leo gives Mia 5 marbles. How many marbles does Mia have now?', 'Tom has 12 apples. Tom eats 5 apples. How many apples does Tom have?', 'Each box has 6 pencils. Sam has 24 pencils. Sam loses 3 pencils. How many pencils does Sam have?', 'Nora has 7 stickers. Leo has 5 stickers. How many stickers do Nora and Leo have together?']
    for q in 題:
        卡 = [x for x in O.read(q)['資訊句']]
        r = 說卡([{k: v for k, v in s.items() if k in ('概念', '參數', '句號')} for s in 卡])
        print('原題：', q)
        print('卡\u3000：', [(s['概念'], s['參數']) for s in 卡])
        print('說\u3000：', r['題目'], '｜全說得出', r['全說得出'])
        print()
