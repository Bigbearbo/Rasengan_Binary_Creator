# -*- coding: utf-8 -*-
import json, re
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
概念表檔 = MOD / '英文階梯' / '概念表.jsonl'
持有詞 = {'have', 'hold', 'contain', 'own', 'store', 'possess'}
消耗詞 = {'eat', 'drink', 'use', 'spend', 'burn', 'consume', 'lose', 'waste', 'break', 'spill'}
交易詞 = {'buy', 'sell', 'pay', 'purchase', 'trade', 'exchange', 'swap', 'earn', 'charge', 'cost'}
_小品 = {'away', 'up', 'out', 'off', 'back', 'over', 'down'}
_非帳 = {'start', 'begin', 'end', 'finish', 'last', 'stop', 'be', 'do', 'go', 'take', 'need', 'want', 'plan'}

def 帳類(句, 原形們, 動向, 功能字, 帶主詞=False):
    out = {}
    for 子 in re.split('[.!?;]\\s*', 句):
        toks = re.findall('[A-Za-z]+', 子)
        主 = toks[0] if toks else ''
        for i, w in enumerate(toks):
            if re.fullmatch('[A-W]', w):
                continue
            lw = w.lower()
            if lw in 功能字 and lw not in ('has', 'have', 'had'):
                continue
            if i and (not re.fullmatch('[A-W]', toks[i - 1])) and (toks[i - 1].lower() in ('the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'your', 'of', 'this', 'that')):
                continue
            if i and toks[i - 1].lower() == 'to' and (lw not in ('has', 'have', 'had')):
                continue
            if any((c in ('start', 'begin', 'end', 'finish', 'last', 'stop') for c in 原形們(lw))):
                continue
            prt = toks[i + 1].lower() if i + 1 < len(toks) and toks[i + 1].lower() in _小品 else ''
            for c in ['have'] if lw in ('has', 'have', 'had') else 原形們(lw):
                if c in 持有詞:
                    out.setdefault('持有', []).append((lw, 主) if 帶主詞 else lw)
                    break
                v = 動向(c, prt)
                if v:
                    類 = '取得' if v in ('+', '到') else '消耗' if c in 消耗詞 else '送出'
                    x = lw + (' ' + prt if prt else '')
                    out.setdefault(類, []).append((x, 主) if 帶主詞 else x)
                    break
    return out

def 方向檢查(左, 右, 原形們, 動向, 功能字):
    L, R = (帳類(左, 原形們, 動向, 功能字), 帳類(右, 原形們, 動向, 功能字))
    if not L:
        return None
    號 = {'取得': '+', '送出': '-', '消耗': '-', '持有': '0'}
    sL = {號[k] for k in L}
    LS = 帳類(左, 原形們, 動向, 功能字, True)
    左主 = {s.lower() for v in LS.values() for _w, s in v}
    sR = set()
    for 類, xs in 帳類(右, 原形們, 動向, 功能字, True).items():
        for _w, s in xs:
            g = 號[類]
            if s.lower() not in 左主 and g in ('+', '-') and ({'+': '-', '-': '+'}[g] in sL):
                g = {'+': '-', '-': '+'}[g]
            sR.add(g)
    交 = any((c in 交易詞 for x in list(L.values()) + list(R.values()) for w in x for c in 原形們(w.split()[0])))
    if 交:
        return None
    說 = lambda D: '、'.join((f"{k}({'/'.join(v)})" for k, v in D.items())) or '（沒有）'
    if sL - sR:
        已 = {w.split()[0] for v in R.values() for w in v}
        動 = 動詞字(右)
        if 動 and any((v not in 已 and (not any((c in _非帳 for c in 原形們(v)))) for v in 動)):
            return None
        return f'動詞方向變了：左邊 {說(L)}、右邊 {說(R)}（左邊的帳動作右邊要保留，例 gives away → had 不准）'
    多 = sR - sL
    if '0' in 多 and '+' not in sL:
        return f'動詞方向變了：左邊 {說(L)} 改成右邊 {說(R)}（送出／消耗不能改寫成持有）'
    if ('+' in 多 and '-' in sL or ('-' in 多 and '+' in sL)) and (not 交):
        return f'動詞方向變了：左邊 {說(L)}、右邊 {說(R)}（多出相反方向，只有買賣付錢這類交易可以）'
    return None
關係詞 = {'more', 'fewer', 'less', 'than', 'each', 'per', 'times', 'twice', 'half', 'altogether', 'total', 'left', 'every', 'all', 'together', 'remaining', 'rest', 'both', 'another', 'other', 'others', 'same', 'many', 'much', 'only', 'still', 'now', 'then', 'again', 'first', 'last', 'start', 'end', 'beginning', 'in', 'all', 'some', 'none', 'no', 'not', 'and', 'of'}
_nlp快 = {}

def _nlp():
    if 'n' not in _nlp快:
        try:
            import sys
            if str(MOD) not in sys.path:
                sys.path.insert(0, str(MOD))
            from 句法讀題 import 解壓 as _解壓
            _nlp快['n'] = _解壓.nlp()
        except Exception:
            try:
                import spacy
                _nlp快['n'] = spacy.load('en_core_web_sm')
            except Exception:
                _nlp快['n'] = None
    return _nlp快['n']

def 填槽(s):
    out, toks = ([], re.findall("[A-Za-z']+|\\d+|[^\\sA-Za-z\\d]", s))
    for i, t in enumerate(toks):
        if re.fullmatch('[A-W]', t):
            前 = toks[i - 1].lower() if i else '.'
            out.append('Tom' if 前 in ('.', 'to', 'from', 'with', 'and', ',') or i == 0 else '5 apples')
        else:
            out.append(t)
    return re.sub('\\s+([.,?!])', '\\1', ' '.join(out))

def 動詞字(右):
    nlp = _nlp()
    if nlp is None:
        return None
    try:
        return {t.text.lower() for t in nlp(填槽(右)) if t.pos_ == 'VERB'}
    except Exception:
        return None

def 要查未學(新字們, 右):
    動 = 動詞字(右)
    if 動 is None:
        return list(新字們)
    return [w for w in 新字們 if w not in 關係詞 and w in 動]
_代 = {'she': ('she', 'her'), 'he': ('he', 'him'), 'they': ('they', 'them'), 'it': ('it',)}

def 代名入槽(左, 右):
    用 = set(re.findall('(?<![A-Za-z])[A-W](?![A-Za-z])', 左 + ' ' + 右))
    for p, 形 in _代.items():
        pl = re.compile(f"(?i)(?<![\\w']){p}(?![\\w'])")
        pr = re.compile("(?i)(?<![\\w'])(?:" + '|'.join(形) + ")(?![\\w'])")
        if not (pl.search(左) and pr.search(右)):
            continue
        字 = next((c for c in 'ABCDEFGHIJKLMNOPQRSTUVW' if c not in 用), None)
        if not 字:
            break
        用.add(字)
        左, 右 = (pl.sub(字, 左), pr.sub(字, 右))
    return (左, 右)

def 概念節點們():
    out = {}
    try:
        列 = [json.loads(l) for l in open(概念表檔, encoding='utf-8') if l.strip()]
    except OSError:
        return out
    for x in 列:
        if not x.get('詞') or not x.get('概念'):
            continue
        名 = f"{x['概念']}·{x['詞']}" if x.get('細類') == '節點' else f"{x['概念']}·{x.get('細類') or ''}"
        n = out.setdefault(名, {'詞': [], '例': [], '條件': x.get('條件') or ''})
        if x.get('細類') != '節點':
            n['詞'].append(x['詞'])
        e = str(x.get('例') or '').split('→')[0].strip()
        if e and len(n['例']) < 3 and ('(?' not in e):
            n['例'].append(e)
    return {k: v for k, v in out.items() if v['例']}

def _wn():
    try:
        from nltk.corpus import wordnet as wn
        wn.synsets('give', pos='v')
        return wn
    except Exception:
        return None

def _分(wn, a, b):
    try:
        A, B = (wn.synsets(a, pos='v')[:3], wn.synsets(b.split()[0], pos='v')[:3])
        return max([x.path_similarity(y) or 0 for x in A for y in B] or [0])
    except Exception:
        return 0
_線索 = [('\\bof (?:them|these|those|the)\\b|\\bpercent\\b|\\bfraction\\b|\\bhalf\\b', ('比例份',), 0.3), ('\\beach\\b|\\bper\\b|\\bevery\\b', ('單價', '速率', '均分'), 0.25), ('\\b(?:minutes?|hours?|days?|weeks?)\\b', ('時段', '速率', '週期'), 0.2), ('\\b(?:more|fewer|less|older|younger) than\\b', ('比較差',), 0.4), ('\\btimes as\\b|\\btwice\\b', ('比較倍',), 0.4), ('\\b(?:originally|at first|initially|to start|at the start|began|started)\\b', ('時點',), 0.4), ('\\$|\\bdollars?\\b|\\bcosts?\\b|\\bpaid\\b|\\bprice\\b', ('單價', '數量', '移轉·交易'), 0.25)]

def 附近概念族(句, k=5):
    節 = 概念節點們()
    if not 節:
        return []
    wn = _wn()
    動 = []
    nlp = _nlp()
    if nlp is not None:
        try:
            動 = [t.lemma_.lower() for t in nlp(句) if t.pos_ == 'VERB']
        except Exception:
            動 = []
    分 = {}
    for 名, n in 節.items():
        s = 0.0
        if wn is not None and 動:
            s = max([_分(wn, v, w) for v in 動 for w in n['詞'] if re.fullmatch('[a-z ]+', w)] or [0])
        for pat, 類們, 加 in _線索:
            if re.search(pat, 句, re.I) and any((名.startswith(c) or c in 名 for c in 類們)):
                s += 加
        if any((re.search(f'(?i)\\b{re.escape(w)}\\b', 句) for w in n['詞'] if re.fullmatch('[a-z ]+', w))):
            s += 0.5
        分[名] = s
    排 = sorted(分, key=lambda x: -分[x])[:k]
    return [{'節點': 名, '分': round(分[名], 2), '例': 節[名]['例'][0], '詞': 節[名]['詞'][:4]} for 名 in 排 if 分[名] > 0]

def 概念族文(句, k=5):
    族 = 附近概念族(句, k)
    if not 族:
        return ''
    return 'Nearby concept nodes the solver already reads (link with「概念: <stuck phrase> => <node>」):\n' + '\n'.join((f'''  - {x['節點']}: e.g. "{x['例']}" (words: {', '.join(x['詞']) or '-'})''' for x in 族))

def 解析概念(行):
    m = re.match('^\\s*概念\\s*[:：]\\s*(.+?)\\s*(?:=>|＝>|⇒)\\s*(.+?)\\s*$', str(行))
    if not m:
        return None
    return {'層': '概念', '左': m.group(1).strip(), '節點': m.group(2).strip()}

def 概念轉詞(訂, 原形, 第三稱, 過去式, 詞元, 方向=None):
    節 = 概念節點們()
    名 = 訂['節點']
    if '＋' in 名 or '+' in 名:
        return (None, f'一次只接一個概念節點（收到「{名}」）；要兩個動作就拆成兩句，或改寫子句解釋')
    n = 節.get(名) or next((v for k, v in 節.items() if k.endswith('·' + 名) or k.split('·')[-1] == 名), None)
    if not n or not n['詞']:
        return (None, f"概念表沒有節點「{名}」（可用：{'、'.join(list(節)[:12])}…）")
    左 = 訂['左']
    if re.search('(?<![A-Za-z])[A-W](?![A-Za-z])', 左):
        return (None, '接到概念只收詞或片語（不帶槽位字母）；要動結構請寫子句解釋')
    頭 = 左.split()[0].lower()
    候 = [w for w in n['詞'] if re.fullmatch('[a-z ]+', w)]
    if not 候:
        return (None, f'節點「{名}」沒有可直接換的英文說法')
    wn = _wn()
    if wn is not None and len(候) > 1:
        候.sort(key=lambda w: -_分(wn, wn.morphy(頭, 'v') or 頭, w))
    元 = 詞元(頭)
    因們 = []
    for 右 in 候[:6]:
        if 元 and 元[1] in ('過', '三'):
            ws = 右.split()
            lem = 原形(ws[0]) or ws[0]
            ws[0] = 過去式(lem) if 元[1] == '過' else 第三稱(lem)
            右 = ' '.join(ws)
        因 = 方向(f'A {左} B.', f'A {右} B.') if 方向 else None
        if 因:
            因們.append(f'{右}：{因}')
            continue
        return ({'層': '詞', '左': 左.lower(), '右': 右, '範圍': None, '概念': 名}, None)
    return (None, f"節點「{名}」的說法跟「{左}」方向都不合（{'；'.join(因們[:2])}）")

def 門檻(檢, 變形, 方向因=None):
    變形 = 變形 or {}
    n過, n跑 = 變形.get('換數字') or [0, 0]
    s過, s跑 = 變形.get('換說法') or [0, 0]
    因 = []
    if 檢.get('題數', 0) < 2 and n過 + s過 < 2:
        因.append(f"證據不夠：舊題觸發 {檢.get('題數', 0)} 題、變形過 {n過 + s過} 題（要舊題 ≥2 或變形過 ≥2）")
    if s跑 == 0 and n過 < 2:
        因.append('沒有跑到換說法（題中找不到可換的人名／物品），換數字也不到 2 題過')
    elif s過 < s跑:
        因.append(f'換說法沒過（{s過}/{s跑}）')
    救, 壞 = (檢.get('救', 0), 檢.get('壞', 0))
    try:
        比 = float(json.load(open(Path(__file__).resolve().parent.parent / '英文階梯' / '晉升門檻.json', encoding='utf-8')).get('錯救比上限', 0.1))
    except Exception:
        比 = 0.1
    if 救 == 0 and 壞 == 0:
        pass
    elif not 救 > 壞:
        因.append(f'救 {救} ≤ 壞 {壞}')
    elif 壞 > 救 * 比:
        因.append(f'壞 {壞} 超過救 {救}×{比}')
    if 方向因:
        因.append(方向因)
    說 = f"新門檻：舊題 {檢.get('題數', 0)} 題 救 {救} 壞 {壞}；換數字 {n過}/{n跑}、換說法 {s過}/{s跑}"
    樣本少 = ('證據不夠', '沒有跑到換說法')
    if 因 and 壞 == 0 and (not 方向因) and all((x.startswith(樣本少) for x in 因)):
        try:
            模式 = json.load(open(Path(__file__).resolve().parent.parent / '英文階梯' / '晉升門檻.json', encoding='utf-8')).get('模式', '通報')
        except Exception:
            模式 = '通報'
        if 模式 == '通報':
            return (True, 說 + '；【樣本少・通報上線】' + '；'.join(因))
    return (not 因, 說 + ('' if not 因 else '；沒過：' + '；'.join(因)))
