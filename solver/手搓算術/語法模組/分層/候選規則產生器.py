# -*- coding: utf-8 -*-
import collections
import contextlib
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (HERE, MOD, MOD / '工具', MOD / '英文階梯'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
出夾 = HERE / '候選規則'
工作夾 = 出夾 / '_工作'
團隊 = Path('__internal__/團隊系統')
引擎開關 = ['--不要引擎程式讀題', '--不要引擎混合入口', '--不要引擎倉鼠雙算']
代表動詞 = {'給': 'give', '得': 'get', '失': 'lose', '買': 'buy', '做／產出': 'make'}
反例物 = ('pebbles', 'pebble')
反例人 = 'Zane'
每題試上限 = 6
_快 = {}

def _T():
    if 'T' not in _快:
        import 訂正吸收 as T
        _快['T'] = T
    return _快['T']

def _G():
    if 'G' not in _快:
        import 語法查詢庫 as G
        _快['G'] = G
    return _快['G']

def _引擎():
    if 'E' not in _快:
        for x in 引擎開關:
            if x not in sys.argv:
                sys.argv.append(x)
        os.environ['子句解壓'] = 基線解壓[0]
        import 引擎
        _快['E'] = 引擎
    return _快['E']

def _數字動詞表():
    if '表' not in _快:
        _快['表'] = json.load(open(MOD / '知識庫' / '數字動詞表.json', encoding='utf-8'))
    return _快['表']
題集名 = ['隨機開發']
自測題 = [('自測-1', 'Tom has 20 marbles. He zorbed 6 marbles to Ann. How many marbles does Tom have now?', '14', '自測'), ('自測-2', 'Mia has 45 stickers. She zorbed 12 stickers to Leo. How many stickers does Mia have now?', '33', '自測'), ('自測-3', 'Ben has 30 cards. He gave 7 cards to Sue. How many cards does Ben have now?', '23', '自測'), ('自測-4', 'Kim has 50 apples. She zorbed 9 apples to Joe. Then she frobbed 4 apples. How many apples does Kim have now?', '37', '自測'), ('自測-5', 'Sam has 40 coins. He zorbed 15 coins. How many coins does Sam have now?', '25', '自測')]
基線解壓 = ['0']

def 口徑():
    d = {'題集': 題集名[0], '開關': 引擎開關, '子句解壓': 基線解壓[0], '掛法': '拒答後重讀'}
    return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def 版():
    try:
        return subprocess.run(['git', '-C', str(MOD), 'rev-parse', '--short=9', 'HEAD'], capture_output=True, text=True).stdout.strip() or '?'
    except Exception:
        return '?'

def 切句(q):
    return [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]

def 剖(句們):
    快 = _快.setdefault('剖', {})
    缺 = [s for s in dict.fromkeys(句們) if s not in 快]
    if 缺:
        for s, t in zip(缺, _G().剖(缺)):
            快[s] = t
    return [快[s] for s in 句們]

def 骨鍵(tok, h):
    部 = []
    for c, t in enumerate(tok):
        if t[5] == h and c != h:
            d = t[4]
            if d in ('punct',):
                continue
            if d in ('prep', 'agent', 'prt') or (d == 'dative' and t[2] == 'ADP'):
                d += ':' + t[0].lower()
            部.append(d)
    return f"{tok[h][2]}|{'/'.join(部)}"
_群略 = {'cc', 'advmod', 'aux', 'auxpass', 'neg', 'mark', 'punct', 'det', 'conj', 'npadvmod', 'prt'}

def 群鍵(tok):
    h = 根(tok)
    部 = sorted({t[4] for c, t in enumerate(tok) if t[5] == h and c != h and (t[4] not in _群略)})
    並 = any((t[4] == 'conj' for t in tok))
    return f"{tok[h][2]}|{'/'.join(部)}" + ('+並列' if 並 else '')

def 根(tok):
    return next((i for i, t in enumerate(tok) if t[4] == 'ROOT'), 0)

def 細鍵(tok):
    G = _G()
    return ' '.join((G._骨(t) for t in tok))

def _說(tok, i, j):
    return _G()._說(tok, i, j)

def _原(tok, i, j):
    return ' '.join((t[1] for t in tok[i:j]))

def _字形(右原, tag):
    ws = 右原.split()
    return ' '.join([_T()._變形(ws[0], tag)] + ws[1:])

def _換句(q, 句們, k, 新句):
    句們 = list(句們)
    句們[k] = 新句
    return ' '.join(句們)

def _重組(tok, 換):
    return ''.join((換.get(n, t[0]) + (' ' if t[6] else '') for n, t in enumerate(tok))).strip()

@contextlib.contextmanager
def _環(**kv):
    原 = {k: os.environ.get(k) for k in kv}
    os.environ.update(kv)
    try:
        yield
    finally:
        for k, v in 原.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

def 解(q, 解壓=False):
    E = _引擎()
    with _環(子句解壓='1' if 解壓 else 基線解壓[0]):
        try:
            return E.解(q)
        except Exception as e:
            return {'答': None, '欄': '拒', '路': None, '步驟': [], '標記': [], '拒因': f'例外 {type(e).__name__}'}

def 答對(r, g):
    try:
        return r.get('欄') == '主' and r.get('答') is not None and (Fraction(str(r['答'])) == Fraction(str(g).replace(',', '')))
    except Exception:
        return False

def 觸發(c, q):
    if c.get('除外詞') and any((re.search(f'\\b{re.escape(w)}\\b', q, re.I) for w in c['除外詞'])):
        return None
    if c.get('組件'):
        q2, 壓 = (q, False)
        for x in c['組件']:
            y = 觸發(x, q2)
            if y is None:
                return None
            q2, 壓 = (y[0], 壓 or y[1])
        return (q2, 壓)
    if c['拼法'] in ('d', 'e'):
        try:
            q2 = _JJ().套(c['條目'], q) if c['拼法'] == 'd' else _e改(c['條目'], q)
        except Exception:
            return None
        return (q2, False) if q2 != q else None
    if c['拼法'] in ('f', 'g', 'g量'):
        q2, 簽 = {'f': _f改, 'g': _g改, 'g量': _g量改}[c['拼法']](q)
        return (q2, False) if q2 != q and 簽 == c['句型'] else None
    句們 = 切句(q)
    for k, (s, tok) in enumerate(zip(句們, 剖(句們))):
        if c['拼法'] == 'c':
            鍵 = 細鍵(tok) if c.get('窄') else 骨鍵(tok, 根(tok))
            if 鍵 == c['句型']:
                return (q, True)
            continue
        for i, j in _G().說法跨(tok):
            if _原(tok, i, j) != c['觸發詞']:
                continue
            鍵 = _G().骨架(tok, i, j)[0] if c.get('窄') else 寬鍵(tok, i) if c['拼法'] == 'b寬' else 骨鍵(tok, i)
            if (' '.join(鍵) if c.get('窄') else 鍵) != c['句型']:
                continue
            新 = _重組(tok, {i: _字形(c['右'], tok[i][3]), **{n: '' for n in range(i + 1, j)}})
            新 = re.sub('\\s{2,}', ' ', 新)
            return (_換句(q, 句們, k, 新), False)
    return None

def 套解(q, 候選們, 基=None):
    r = 基 if 基 is not None else 解(q)
    if r.get('欄') != '拒':
        return r
    for c in 候選們:
        x = 觸發(c, q)
        if x is None:
            continue
        r2 = 解(x[0], 解壓=x[1])
        if r2.get('欄') == '主':
            r2 = dict(r2, 步驟=list(r2.get('步驟') or []) + [f"（候選規則 {c['id']}：{c['說明']}）"])
            return r2
    return r

def 刷(重刷=False):
    E = _引擎()
    if 題集名[0] == '自測':
        題們 = 自測題
        重刷 = True
        _數字動詞表()['zorbe'] = {'類': '給', '方向': '轉移', '依據': '自測假字（只在記憶體，不寫檔）'}
    elif 題集名[0].startswith('orca批'):
        import orca池
        m = re.fullmatch('orca批(\\d+)(?:前(\\d+))?', 題集名[0])
        題們 = orca池.題集(int(m.group(1)))
        if m.group(2):
            題們 = 題們[:int(m.group(2))]
    else:
        見 = set()
        題們 = [x for x in E.題集(題集名[0]) if not (x[0] in 見 or 見.add(x[0]))]
    檔 = 工作夾 / f'基線_{版()}_{口徑()[:8]}.json'
    if 檔.exists() and (not 重刷):
        d = json.load(open(檔, encoding='utf-8'))
        print(f'① 基線沿用 {檔.name}', flush=True)
        return (題們, d)
    import 等價檢查 as 對拍
    t0 = time.time()
    原 = {}

    def solve(q):
        r = 解(q)
        原[q] = r
        return {**r, '答': None if r.get('答') is None else str(r['答'])}
    快照 = 對拍.capture([(號, q) for 號, q, _g, _s in 題們], solve, version=版(), contract=口徑())
    工作夾.mkdir(parents=True, exist_ok=True)
    檔.write_text(json.dumps(快照, ensure_ascii=False), encoding='utf-8')
    號們 = {q: 號 for 號, q, _g, _s in 題們}
    附 = {號們[q]: 附記(r) for q, r in 原.items() if q in 號們}
    (工作夾 / f"附_{檔.stem[len('基線_'):]}.json").write_text(json.dumps({k: v for k, v in 附.items() if v}, ensure_ascii=False), encoding='utf-8')
    print(f'① 基線 {len(題們)} 題 {time.time() - t0:.0f} 秒 → {檔.name}', flush=True)
    return (題們, 快照)
_矛盾RE = re.compile('矛盾|答案為負|非整數解|會剩 -|超過當前')

def 附記(r):
    out = {}
    if r.get('條件答案'):
        out['雙解'] = [str(x.get('答')) for x in r['條件答案']][:4]
        out['雙解型'] = r.get('條件歧義')
    因 = ' '.join([str(r.get('拒因') or '')] + [str(x) for x in (r.get('步驟') or [])[-6:]])
    m = _矛盾RE.search(因)
    if m:
        out['矛盾'] = 因[max(0, m.start() - 20):m.end() + 40]
    else:
        try:
            if r.get('欄') == '主' and Fraction(str(r.get('答'))) < 0:
                out['矛盾'] = f"主答為負 {r.get('答')}"
        except Exception:
            pass
    return out

def 卡住句(q, 拒因):
    T = _T()
    句們 = 切句(q)
    try:
        e = T._ER().解(q)
    except Exception:
        e = {'過程': []}
    e = dict(e, 過程=list(e.get('過程') or []) + [str(e.get('拒因') or ''), str(拒因 or '')])
    out = [(k - 1, s, 格, v) for k, s, 格, v in T.找卡點(q, e) if not 格.startswith('拒因')]
    m = re.search('第 (\\d+) 句讀不出', str(拒因))
    if m and 0 < int(m.group(1)) <= len(句們) and all((x[0] != int(m.group(1)) - 1 for x in out)):
        out.append((int(m.group(1)) - 1, 句們[int(m.group(1)) - 1], '句讀不出', None))
    return out

def 拒因類(拒因):
    s = re.sub('\\d+', 'N', str(拒因 or ''))
    s = re.split('[：:（(]', s, maxsplit=1)[0]
    return s[:24] or '（空）'
_時字 = '(?:seconds?|minutes?|hours?|days?|nights?|weeks?|months?|years?|weekends?)'
_單字 = '(?:hour|day|week|month|year|minute|second|night|pound|ounce|gallon|liter|litre|mile|kilogram|kg|dozen|piece|cup|serving|person|time|box|bag|pack|bottle|can|meal|lesson|class|visit|item|game|page|foot|yard|inch|session|ticket|kid|child|student)'
_數字詞 = '(?:\\d|\\$|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|half|dozen)\\b)'
語義規則 = [('條件', '^(?:if|when|assuming|suppose)\\b|[,;]\\s*(?:if|when)\\b|\\b(?:if|unless)\\b'), ('百分比', '%|\\bpercent|\\bpercentage\\b'), ('分數', '\\b(?:half|halves|third|thirds|quarter|quarters|fourth|fifth|sixth|eighth|tenth|fraction)\\b|\\b\\d+/\\d+\\b'), ('倍數', '\\b(?:times|twice|double[sd]?|triple[sd]?|thrice|quadruple[sd]?)\\b|\\bas (?:many|much|long|old|tall|fast) as\\b'), ('比較', '\\b(?:more|less|fewer|older|younger|taller|shorter|longer|cheaper|bigger|smaller|heavier|lighter|faster|slower|higher|lower|greater|larger)\\s+(?:\\w+\\s+){0,3}?than\\b|\\b\\w+er than\\b'), ('比率', '\\b(?:per|each|every|apiece)\\b|' + _數字詞 + '[^.?!]{0,30}?\\ban? ' + _單字 + '\\b'), ('剩餘', '\\b(?:left|remaining|remain|remains|remainder|rest|leftover)\\b'), ('總計', '\\b(?:total|altogether|in all|combined|sum|together)\\b'), ('錢', '\\$|\\b(?:dollars?|cents?|bucks)\\b'), ('時間', '\\b' + _時字 + "\\b|\\b(?:o'clock|a\\.m\\.|p\\.m\\.|daily|weekly|monthly|yearly|annually|hourly)\\b|\\b\\d{1,2}:\\d\\d\\b")]
_語義編 = [(k, re.compile(p)) for k, p in 語義規則]

def 語義標記(s):
    s = (s or '').lower()
    return [k for k, p in _語義編 if p.search(s)]

def 問句(q):
    句們 = 切句(q)
    for s in reversed(句們):
        if '?' in s or re.match('(?i)(how|what|find|calculate|determine|compute)\\b', s):
            return s
    return 句們[-1] if 句們 else ''

def 問型(s):
    s = (s or '').lower()
    for 名, p in (('問比例', 'what (?:fraction|percent|percentage|portion|proportion)|what part\\b|how many percent'), ('問差', 'how (?:many|much) (?:more|less|fewer)\\b|how much (?:\\w+ )?(?:more|less|longer|older|younger|taller)\\b|\\bdifference\\b'), ('問時間', 'how long\\b|how many ' + _時字 + '\\b|what time\\b|how old\\b|which (?:day|year)\\b'), ('問錢', 'how much (?:money|did|does|will|would|do|is|was|are|were|has|had|have|can|should|must|each|in total|altogether)\\b.*(?:\\$|dollar|cost|pay|spend|spent|earn|make|charge|sell|save|price|money|worth|profit|budget|owe|tip|bill)|how much (?:money|profit|change)\\b|\\bhow many dollars\\b|\\b(?:cost|price|profit)\\b.*\\?'), ('問量', 'how much\\b'), ('問個數', 'how many\\b'), ('問值', 'what (?:is|was|will|are|were)\\b|\\bfind\\b|\\bcalculate\\b')):
        if re.search(p, s):
            return 名
    return '問其他'
_主序 = ('條件', '百分比', '分數', '倍數', '比較', '比率', '剩餘', '總計')

def 語義群(卡句, 問, tok=None):
    標 = 語義標記(卡句)
    主 = next((k for k in _主序 if k in 標), None)
    輔 = '錢' if '錢' in 標 else '時間' if '時間' in 標 else ''
    if 主 is None:
        if 輔:
            主, 輔 = (輔 + '量', '')
        else:
            數 = len(re.findall('\\$?\\d[\\d,]*(?:\\.\\d+)?', 卡句)) + len(re.findall('(?i)\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|dozen)\\b', 卡句))
            if '?' in 卡句:
                主 = '問句本身'
            elif 數 == 0:
                主 = '無數字敘述'
            elif tok is not None and any((t[4] == 'conj' and t[2] in ('VERB', 'AUX') for t in tok)):
                主 = '多動作並列'
            elif 數 >= 2:
                主 = '多數量列舉'
            else:
                主 = '單數量敘述'
    return f"{主}{('＋' + 輔 if 輔 else '')}｜{問型(問)}"
_主述 = {'條件': '條件句（if／when：假設情境才成立的數量）', '百分比': '百分比（x% 的量、漲跌、折扣）', '分數': '分數（half／third／quarter of 某量）', '倍數': '倍數（times／twice／as many as：某量是另一量的幾倍）', '比較': '比較（more／less／fewer than：差量關係）', '比率': '比率（per／each／every／a：每單位的量×單位數）', '剩餘': '剩餘（left／remaining／rest：扣掉後剩下）', '總計': '總計（total／altogether：合計已知、拆部分）', '錢量': '金額敘述（沒有比率／倍數字，單純標價或花費）', '時間量': '時間長度敘述（沒有比率字，單純幾小時／幾天）', '問句本身': '問句本身讀不出所求', '無數字敘述': '無數字敘述句（指代、情境、狀態轉換）', '多動作並列': '多動作並列（一句裡 and 連好幾個動作）', '多數量列舉': '多數量列舉（一句好幾個數量、沒有比率／比較字）', '單數量敘述': '單一數量敘述（一個數字的一般動作句）'}
_輔述 = {'錢': '，帶金額', '時間': '，帶時間單位'}
_問述 = {'問比例': '問佔幾分之幾／百分比', '問差': '問差多少（how many more）', '問時間': '問時間／年紀', '問錢': '問金額', '問量': '問多少量（how much）', '問個數': '問多少個（how many）', '問值': '問某個值（what is）', '問其他': '問法不定'}

def 群描述(鍵):
    主輔, 問 = 鍵.split('｜', 1)
    主, _, 輔 = 主輔.partition('＋')
    if 主.startswith('未定位'):
        return '沒定位到卡住句：' + 主輔
    return f"{_主述.get(主, 主)}{_輔述.get(輔, '')}；{_問述.get(問, 問)}"

def _不認得(tok, i, j):
    try:
        return _T()._不認得(tok, i, j)
    except Exception:
        return False

def _結(r, g, q, k, 解壓=False):
    if 答對(r, g):
        return '對'
    if r.get('欄') == '主':
        return '錯'
    if k < 0:
        return '拒'
    with _環(子句解壓='1' if 解壓 else 基線解壓[0]):
        新卡 = {x[0] for x in 卡住句(q, r.get('拒因'))}
    return '推進' if k not in 新卡 else '拒'

def 窄(c):
    if c.get('組件'):
        return dict(c, 窄=True, 組件=[窄(x) for x in c['組件']])
    return dict(c, 窄=True, 句型=c['細'])
拼法c停用 = True
每層試上限 = 8
鏈深 = 3
拼de開 = [False]
寬試 = [False]

def 寬鍵(tok, i):
    return f"{骨鍵(tok, i)}｜{'/'.join(語義標記(_原(tok, 0, len(tok))))}"

def 寬索引():
    if '寬' not in _快:
        G = _G()
        st = G.讀狀態()
        try:
            擋 = set(json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))['驗收'])
        except Exception:
            擋 = set()
        idx = {}
        for r in G.讀庫():
            if st.get(r['題號']) != '對' or r['題號'] in 擋:
                continue
            tk = r['tok']
            標 = '/'.join(語義標記(r['原句']))
            for i, j in G.說法跨(tk):
                idx.setdefault(f'{骨鍵(tk, i)}｜{標}', []).append((r['題號'], r['原句'], G._說(tk, i, j), ' '.join((t[1] for t in tk[i:j]))))
        _快['寬'] = idx
    return _快['寬']

def _試(c, q, g, k):
    x = 觸發(c, q)
    if x is None:
        return ('拒', None, None)
    r = 解(x[0], 解壓=x[1])
    if 答對(r, g):
        return ('對', x[0], None)
    if r.get('欄') == '主':
        return ('錯', x[0], None)
    新卡 = 卡住句(x[0], r.get('拒因'))
    return ('推進' if k not in {y[0] for y in 新卡} else '拒', x[0], 新卡)

def 拼(號, q, g, 卡們, 試記):
    鏈, q當, 卡當 = ([], q, 卡們)
    for 層 in range(鏈深):
        c, 結, q新, 新卡 = _拼一層(號, q當, g, 卡當, 試記, 鏈)
        if c is None:
            return []
        if 結 == '對':
            if not 鏈:
                return [c]
            全 = 鏈 + [c]
            組 = {'拼法': '+'.join((x['拼法'] for x in 全)), '組件': 全, '觸發詞': '＋'.join((x['觸發詞'] for x in 全)), '左說': '＋'.join((x['左說'] for x in 全)), '句型': '＋'.join((x['句型'] for x in 全)), '右': '＋'.join((x['右'] for x in 全)), '依據': '；'.join((x['依據'] for x in 全)), '上位族': '＋'.join((x['上位族'] for x in 全)), '共用動作': '＋'.join((x['共用動作'] for x in 全)), '卡住句': 全[0]['卡住句'], '句序': 全[0]['句序'], '細': '', '說明': '組合：' + '；'.join((x['說明'] for x in 全))}
            if _試(組, q, g, -1)[0] == '對':
                return [組]
            return []
        鏈.append(c)
        q當, 卡當 = (q新, 新卡 or [])
        if not 卡當:
            return []
    return []

def _拼一層(號, q, g, 卡們, 試記, 鏈):
    T, G = (_T(), _G())
    表 = _數字動詞表()
    試 = 0
    層名 = f'層{len(鏈) + 1}'
    for k, s, 格, 動 in 卡們:
        if s not in 切句(q):
            continue
        tok = 剖([s])[0]
        for i, j in G.說法跨(tok):
            if 試 >= 每層試上限:
                break
            if 動 and tok[i][0].lower() != 動:
                continue
            生 = _不認得(tok, i, j)
            帶數 = any((t[5] == i and (t[2] == 'NUM' or any((u[5] == n and u[2] == 'NUM' for u in tok))) for n, t in enumerate(tok)))
            if not 生 and tok[i][4] != 'ROOT' and (not (寬試[0] and 帶數)):
                continue
            左原, 左說 = (_原(tok, i, j), _說(tok, i, j))
            鍵 = 骨鍵(tok, i)
            右們 = []
            v = 表.get(tok[i][1]) if 生 and j == i + 1 and (tok[i][2] == 'VERB') else None
            if v and v.get('類') in 代表動詞 and (v.get('方向') in ('+', '-', '轉移')):
                右們.append(('a', 鍵, 代表動詞[v['類']], f"數字動詞表 {tok[i][1]}＝{v['類']}（{v['方向']}）→ 已會代表 {代表動詞[v['類']]}", v['類']))
            見 = {左原}
            for 名, 來 in (('b', G.類比查(tok, i, j, 排除題=號)), ('b寬', [x for x in 寬索引().get(寬鍵(tok, i), []) if x[0] != 號 and x[2] != 左說])):
                類 = collections.defaultdict(list)
                for pid, 原句, 說, 原 in 來:
                    if T._會(說, 原) and re.fullmatch("[a-z][a-z' \\-]*", 說):
                        類[原].append((pid, 原句))
                for 原, 例 in sorted(類.items(), key=lambda x: -len(x[1]))[:3 if 生 or 寬試[0] else 2]:
                    if 原 in 見:
                        continue
                    見.add(原)
                    向 = T._動向(原.split()[0], 原.split()[1] if len(原.split()) > 1 else '')
                    右們.append((名, 鍵 if 名 == 'b' else 寬鍵(tok, i), 原, f"語法查詢庫 {('同骨架' if 名 == 'b' else '同根詞性＋子依存＋語義標記')}已讀句 {len(例)} 句，例 {例[0][0]}「{例[0][1][:70]}」", f'{原} 族（方向 {向}）'))
            for 拼法, 句型, 右原, 據, 上位 in 右們:
                if 試 >= 每層試上限 or 右原 == 左原:
                    continue
                試 += 1
                c = {'拼法': 拼法, '觸發詞': 左原, '左說': 左說, '句型': 句型, '右': 右原, '依據': 據, '上位族': 上位, '共用動作': 右原, '卡住句': s, '句序': k, '細': ' '.join(G.骨架(tok, i, j)[0]), '說明': f'「{左說}」在 {句型} 句型當成「{右原}」重讀'}
                結, q新, 新卡 = _試(c, q, g, k)
                試記.append({'題號': 號, '拼法': 拼法, '層': 層名, '左': 左說, '右': 右原, '句型': 句型, '結': 結})
                if 結 in ('對', '推進'):
                    return (c, 結, q新, 新卡)
    return (None, '拒', None, None)

def 拼v1(號, q, g, 卡們, 試記):
    T, G = (_T(), _G())
    表 = _數字動詞表()
    句們 = 切句(q)
    out, 試, 進 = ([], 0, [])
    for k, s, 格, 動 in 卡們:
        tok = 剖([s])[0]
        for i, j in G.說法跨(tok):
            if 試 >= 每題試上限:
                break
            if 動 and tok[i][0].lower() != 動:
                continue
            生 = _不認得(tok, i, j)
            if not 生 and tok[i][4] != 'ROOT':
                continue
            左原, 左說 = (_原(tok, i, j), _說(tok, i, j))
            鍵 = 骨鍵(tok, i)
            右們 = []
            v = 表.get(tok[i][1]) if 生 and j == i + 1 and (tok[i][2] == 'VERB') else None
            if v and v.get('類') in 代表動詞 and (v.get('方向') in ('+', '-', '轉移')):
                右們.append(('a', 代表動詞[v['類']], f"數字動詞表 {tok[i][1]}＝{v['類']}（{v['方向']}）→ 已會代表 {代表動詞[v['類']]}", v['類']))
            類 = collections.defaultdict(list)
            for pid, 原句, 說, 原 in G.類比查(tok, i, j, 排除題=號):
                if T._會(說, 原) and re.fullmatch("[a-z][a-z' \\-]*", 說):
                    類[原].append((pid, 原句))
            for 原, 例 in sorted(類.items(), key=lambda x: -len(x[1]))[:3 if 生 else 2]:
                向 = T._動向(原.split()[0], 原.split()[1] if len(原.split()) > 1 else '')
                右們.append(('b', 原, f'語法查詢庫 同骨架已讀句 {len(例)} 句，例 {例[0][0]}「{例[0][1][:70]}」', f'{原} 族（方向 {向}）'))
            for 拼法, 右原, 據, 上位 in 右們:
                if 試 >= 每題試上限 or 右原 == 左原:
                    continue
                試 += 1
                c = {'拼法': 拼法, '觸發詞': 左原, '左說': 左說, '句型': 鍵, '右': 右原, '依據': 據, '上位族': 上位, '共用動作': 右原, '卡住句': s, '句序': k, '細': ' '.join(G.骨架(tok, i, j)[0]), '說明': f'「{左說}」在 {鍵} 句型當成「{右原}」重讀'}
                x = 觸發(c, q)
                r = 解(x[0]) if x else {'欄': '拒', '拒因': '觸發失敗'}
                結 = _結(r, g, x[0] if x else q, k)
                試記.append({'題號': 號, '拼法': 拼法, '左': 左說, '右': 右原, '句型': 鍵, '結': 結})
                if 結 == '對':
                    out.append(c)
                    break
                if 結 == '推進':
                    進.append(c)
                    break
    if 卡們:
        k, s = (卡們[0][0], 卡們[0][1])
        tok = 剖([s])[0]
        鍵 = 骨鍵(tok, 根(tok))
        c = {'拼法': 'c', '觸發詞': '', '左說': '', '句型': 鍵, '右': '子句解壓', '依據': '子句解壓=1 才讀得出', '上位族': '子句解壓', '共用動作': '子句解壓', '卡住句': s, '句序': k, '細': 細鍵(tok), '說明': f'{鍵} 句型拒答時預設開子句解壓'}
        r = 解(q, 解壓=True)
        結 = _結(r, g, q, k, 解壓=True)
        試記.append({'題號': 號, '拼法': 'c', '左': '', '右': '子句解壓', '句型': 鍵, '結': 結})
        if 結 == '對':
            out.append(c)
        elif 結 == '推進':
            進.append(c)
    if not out and len(進) >= 2:
        組 = {'拼法': '+'.join((x['拼法'] for x in 進)), '組件': 進, '觸發詞': '＋'.join((x['觸發詞'] or '解壓' for x in 進)), '左說': '＋'.join((x['左說'] for x in 進 if x['左說'])), '句型': '＋'.join((x['句型'] for x in 進)), '右': '＋'.join((x['右'] for x in 進)), '依據': '；'.join((x['依據'] for x in 進)), '上位族': '＋'.join((x['上位族'] for x in 進)), '共用動作': '＋'.join((x['共用動作'] for x in 進)), '卡住句': 進[0]['卡住句'], '句序': 進[0]['句序'], '細': '', '說明': '組合：' + '；'.join((x['說明'] for x in 進))}
        x = 觸發(組, q)
        r = 解(x[0], 解壓=x[1]) if x else {'欄': '拒', '拒因': '觸發失敗'}
        結 = _結(r, g, q, -1)
        試記.append({'題號': 號, '拼法': 組['拼法'], '左': 組['左說'], '右': 組['右'], '句型': 組['句型'], '結': 結})
        if 結 == '對':
            out.append(組)
    return out
每題試上限de = 4

def _JJ():
    if 'JJ' not in _快:
        import 英文讀解_降解 as JJ
        _快['JJ'] = JJ
    return _快['JJ']

def _JX():
    if 'JX' not in _快:
        import 句型改寫 as JX
        _快['JX'] = JX
    return _快['JX']

def d池():
    if 'd池' not in _快:
        池 = []
        for 名 in ('降解字典.json', '降解字典_草稿.json'):
            p = MOD / '知識庫' / 名
            try:
                d = json.load(open(p, encoding='utf-8'))
                池 += [r for r in (d.get('規則') if isinstance(d, dict) else d) or [] if isinstance(r, dict) and r.get('型') and r.get('id')]
            except Exception:
                pass
        見 = set()
        _快['d池'] = [r for r in 池 if not (r['id'] in 見 or 見.add(r['id']))]
    return _快['d池']

def d起草(tok, i):
    v = _數字動詞表().get(tok[i][1])
    降 = 代表動詞.get((v or {}).get('類'))
    if not 降 or 降 not in _JJ().目標形 or tok[i][2] != 'VERB':
        return None
    return {'id': f'草-{tok[i][1]}→{降}', '型': '動詞', '原': tok[i][1], '降': 降, '後接': '物', '領域': '數學應用題', '出處': '候選規則產生器 d 起草（數字動詞表 ' + v['類'] + '）', '狀態': '草稿'}

def e池():
    if 'e池' not in _快:
        池 = []
        try:
            池 += json.load(open(出夾 / 'e句型條目.json', encoding='utf-8'))['條目']
        except Exception:
            pass
        try:
            池 += _JJ().句型條目(0)
        except Exception:
            pass
        try:
            池 += [d for d in _T().讀候選() if d.get('層') == '句型' and d.get('左句型') and d.get('右句型')]
        except Exception:
            pass
        for 介 in ('To', 'For', 'In', 'On', 'At', 'From', 'With', 'After', 'Before', 'During'):
            池.append({'id': f'草-前置{介.lower()}搬尾', '左句型': f'{介} C, A X B', '右句型': f'A X B {介.lower()} C', '槽位': ['A', 'B', 'C'], '領域': '數學應用題', '出處': '候選規則產生器 e 起草', '條件': None, '狀態': '草稿'})
        見 = set()
        _快['e池'] = [r for r in 池 if r.get('id') and (not (r['id'] in 見 or 見.add(r['id'])))]
    return _快['e池']

def 拼de(號, q, g, 卡們, 試記):
    if not 卡們:
        return []
    k = 卡們[0][0]
    out = []
    d們 = []
    for _k, s, _格, _動 in 卡們:
        tok = 剖([s])[0]
        for i, j in _G().說法跨(tok):
            if _不認得(tok, i, j):
                r = d起草(tok, i)
                if r:
                    d們.append(r)
    d們 += d池()
    for 拼法, 們, 改 in (('d', d們, lambda r, x: _JJ().套(r, x)), ('e', e池(), _e改)):
        試, 見 = (0, set())
        for r in 們:
            if 試 >= 每題試上限de:
                break
            try:
                q2 = 改(r, q)
            except Exception:
                continue
            if q2 == q or q2 in 見:
                continue
            見.add(q2)
            試 += 1
            左 = r.get('原') or r.get('左句型') or r['id']
            右 = r.get('降') or r.get('右句型') or ''
            c = {'拼法': 拼法, '條目': r, '觸發詞': 左, '左說': 左, '句型': r['id'], '右': 右, '依據': ('降解字典 ' if 拼法 == 'd' else '句型改寫 ') + f"{r['id']}（{r.get('狀態', '')}｜出處 {str(r.get('出處', ''))[:60]}）", '上位族': '降解' if 拼法 == 'd' else '句型改寫', '共用動作': 右, '卡住句': 卡們[0][1], '句序': k, '細': r['id'], '說明': f"「{左}」{('降解成' if 拼法 == 'd' else '改寫成')}「{右}」重讀"}
            結, _q新, _新卡 = _試(c, q, g, k)
            試記.append({'題號': 號, '拼法': 拼法, '層': '層1', '左': 左, '右': 右, '句型': r['id'], '結': 結})
            if 結 == '對':
                out.append(c)
                break
    return out

def _e改(r, q):
    q2 = _JX().改寫迴圈(q, [r], 輪=3, 解壓=False)[0]
    return re.sub('\\s+([.,?!])', '\\1', q2) if q2 != q else q

def _f簽(報):
    型 = []
    for 段 in str(報 or '').split('；'):
        段 = re.sub('^降解：', '', 段.strip())
        段 = re.sub('（\\d+ 輪）$', '', 段)
        段 = re.sub('^依賴重排（.*）$', '依賴重排', 段)
        型 += [x for x in 段.split('＋') if x and x != '原句']
    return '＋'.join(sorted(set(型)))

def _f改(q):
    快 = _快.setdefault('f改', {})
    if q not in 快:
        try:
            import 英文讀解_子句解壓 as Z
            with _環(子句解壓='1'):
                q2, 報 = Z.改寫(q)
        except Exception:
            q2, 報 = (q, '')
        快[q] = (q2, _f簽(報) if q2 != q else '')
    return 快[q]
_g餘RE = re.compile("\\b(?:the remaining|the rest|what is left|what's left|what was left)\\b", re.I)
_g單位 = re.compile('(?:dollars?|cents?|bucks|percent|times|hours?|minutes?|seconds?|days?|weeks?|months?|years?|km|kmph|mph|miles?|meters?|cm|kg|grams?|liters?|litres?|gallons?|ounces?|pounds?|feet|foot|inches?|people|of|more|less|each|per|and|or|to|in|on|at|for|is|are|was|were|the|a|an)$', re.I)

def _g數守(q, q2):
    數 = lambda s: set(re.findall('\\d[\\d,]*(?:\\.\\d+)?', s))
    return 數(q) <= 數(q2)

def _g名(q, 錢可=True):
    if 錢可 and re.search('\\$\\s?\\d|\\bRs\\.?\\s?\\d|\\bmoney\\b', q):
        return 'money'
    名 = {re.sub('(?<=[a-z])s$', '', m.group(1).lower()) for m in re.finditer('\\b\\d[\\d,]*\\s+([A-Za-z][a-z]+)\\b', q) if not _g單位.match(m.group(1))}
    if len(名) != 1:
        return None
    n = next(iter(名))
    return re.search(f'\\b\\d[\\d,]*\\s+({n}s?)\\b', q, re.I).group(1)

def _g改(q):
    快 = _快.setdefault('g改', {})
    if q not in 快:
        q2, 型 = (q, [])
        if _g餘RE.search(q):
            try:
                import 英文讀解_代指段 as D
                q3, 綁 = D.前處理(q)
                if q3 == q:
                    q3, 綁 = D.解(q)
                    改 = [b for b in 綁 if b.get('改寫成')]
                    餘 = [b for b in 綁 if b.get('型') == '時點餘額']
                    if not (改 and 餘 and all((b.get('改寫成') for b in 餘)) and all((b.get('型') == '時點餘額' for b in 改)) and _g數守(q, q3)):
                        q3, 綁 = (q, [])
            except Exception:
                q3, 綁 = (q, [])
            if q3 != q:
                q2 = q3
                型 += sorted({f"餘額:{str(b.get('原字') or '').lower()}" for b in 綁 if b.get('改寫成')})
            名 = _g名(q2)
            if 名:
                類 = 'money' if 名 == 'money' else '件'
                q4 = re.sub('\\bof the remaining(?=\\s*(?:[,.;?!]|(?:on|for|to|in|at|and|was|were|is|are)\\b))', f'of the remaining {名}', q2)
                if q4 != q2:
                    型.append(f'裸餘:{類}')
                    q2 = q4
            大 = lambda m, s: ('T' if m.group(0)[0] == 'T' else 't') + s[1:]
            q4 = re.sub('\\bthe rest of (?:the|his|her|their) ([a-z]+s)\\b', lambda m: 大(m, f'the remaining {m.group(1)}'), q2, flags=re.I)
            if q4 != q2:
                型.append('其餘:of')
                q2 = q4
            名 = _g名(q2, 錢可=False)
            if 名:
                q4 = re.sub('\\bthe rest\\b(?!\\s+of\\b)', lambda m: 大(m, f'the remaining {名}'), q2, flags=re.I)
                if q4 != q2:
                    型.append('其餘:裸:件')
                    q2 = q4
        快[q] = (q2, '＋'.join(型) if q2 != q else '')
    return 快[q]
_g量RE = re.compile('\\bthat (amount|many|number)\\b', re.I)
_g字數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100}

def _g量改(q):
    快 = _快.setdefault('g量改', {})
    if q not in 快:
        句們 = 切句(q)
        新, 型 = (list(句們), [])
        未知 = re.compile('\\b(?:some|a certain|an unknown)\\s+(?:number|amount)\\b', re.I)
        for i, s in enumerate(句們):
            m0 = _g量RE.search(s) if i else None
            if not m0 or 未知.search(' '.join(句們[:i]) + ' ' + s[:m0.start()]):
                continue
            前 = 句們[i - 1]
            數們 = list(re.finditer('(\\$\\s?)?\\b(\\d[\\d,]*(?:\\.\\d+)?)\\b(?:\\s+([A-Za-z][a-z]+))?', 前))
            字們 = [m for m in re.finditer('\\b(' + '|'.join(_g字數) + ')\\b(?:\\s+([A-Za-z][a-z]+))?', 前, re.I)]
            if len(數們) + len(字們) != 1:
                continue
            if 數們:
                m = 數們[0]
                錢, 數, 名 = (bool(m.group(1)), m.group(2), m.group(3))
            else:
                m = 字們[0]
                錢, 數, 名 = (False, str(_g字數[m.group(1).lower()]), m.group(2))
            if 名 and _g單位.match(名) and (名.lower() not in ('dollars', 'dollar', 'hours', 'minutes', 'days', 'miles', 'km', 'kg', 'liters', 'pounds')):
                名 = None
            類 = '錢' if 錢 or (名 or '').lower() in ('dollars', 'dollar') else '件' if 名 else '數'
            量 = f'${數}' if 錢 else f'{數} {名}' if 名 else 數

            def 換(mm):
                k = mm.group(1).lower()
                型.append(f'that量:{k}:{類}')
                return 數 if k == 'many' else 量
            新[i] = re.sub('\\bthat (amount|many|number)\\b(?: of (?:money|dollars))?', 換, s, flags=re.I)
        q2 = ' '.join(新) if 新 != 句們 else q
        快[q] = (q2, '＋'.join(sorted(set(型))) if q2 != q else '')
    return 快[q]

def 拼fg(號, q, g, 卡們, 試記):
    out = []
    k = 卡們[0][0] if 卡們 else -1
    依 = {'f': '英文讀解_子句解壓.改寫（讀英文五十二 1a445e490）', 'g': '代指段（第三任收窄：the remaining／the rest／what is left）', 'g量': 'that amount／many／number＋前一句恰好一個數量（大題庫逆推線第三任）'}
    for 拼法, 改, 右 in (('f', _f改, '拆句＋重排後重讀'), ('g', _g改, '代指綁定後重讀'), ('g量', _g量改, 'that 指代量換成前句的量後重讀')):
        q2, 簽 = 改(q)
        if q2 == q or not 簽:
            continue
        c = {'拼法': 拼法, '條目': None, '觸發詞': 簽, '左說': 簽, '句型': 簽, '右': 右, '依據': 依[拼法] + f'：{簽}', '上位族': '子句解壓拆句' if 拼法 == 'f' else '代指段', '共用動作': 右, '卡住句': 卡們[0][1] if 卡們 else 切句(q)[0], '句序': max(k, 0), '細': 簽, '說明': f"{('拆句型態' if 拼法 == 'f' else '代指綁定')}「{簽}」→ {右}"}
        結, _q新, _新卡 = _試(c, q, g, k)
        試記.append({'題號': 號, '拼法': 拼法, '層': '層1', '左': 簽, '右': 右, '句型': 簽, '結': 結})
        if 結 == '對':
            out.append(c)
    return out
_老常 = {Fraction(x) for x in (15, 16, 20, 24, 25, 30, 31, 36, 40, 45, 50, 52, 60, 100, 365, 1000, 3600)}
_老數 = re.compile('\\$?(\\d{1,3}(?:,\\d{3})+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?)')

def _老詞(s):
    out = []
    for m in re.finditer('\\$?\\d[\\d,]*(?:\\.\\d+)?|[+\\-*/×÷()=≈]|(?<=\\s)x(?=\\s)|[A-Za-z]+', s):
        t = m.group(0)
        if t[0].isdigit() or t[0] == '$':
            try:
                out.append(('n', Fraction(t.lstrip('$').replace(',', '')), t))
            except Exception:
                out.append(('w', None, t))
        elif t in '+-*/×÷x':
            out.append(('op', {'×': '*', '÷': '/', 'x': '*'}.get(t, t), t))
        elif t in '()':
            out.append((t, None, t))
        elif t in '=≈':
            out.append(('=', None, t))
        else:
            out.append(('w', None, t))
    return out

def _老式們(解答):
    詞 = _老詞(解答)
    式們 = []
    for i, t in enumerate(詞):
        if t[0] != '=':
            continue
        結 = next((x for x in 詞[i + 1:i + 4] if x[0] == 'n'), None)
        if 結 is None:
            continue
        段 = []
        j = i - 1
        while j >= 0 and 詞[j][0] != '=':
            if 詞[j][0] != 'w':
                段.insert(0, 詞[j])
            j -= 1
        尾 = []
        要數 = True
        for x in reversed(段):
            if x[0] == ')' and 要數:
                尾.insert(0, x)
                continue
            if x[0] == '(' and (not 要數):
                尾.insert(0, x)
                continue
            if 要數 and x[0] == 'n':
                尾.insert(0, x)
                要數 = False
            elif not 要數 and x[0] == 'op':
                尾.insert(0, x)
                要數 = True
            else:
                break
        while 尾 and 尾[0][0] == 'op':
            尾.pop(0)
        if sum((1 for x in 尾 if x[0] == 'op')) < 1:
            continue
        式們.append((尾, 結[1]))
    return 式們

def _老算(式, 值):
    s, n = ([], 0)
    for x in 式:
        if x[0] == 'n':
            s.append(f"F('{值[n]}')")
            n += 1
        elif x[0] == 'op':
            s.append(x[1])
        else:
            s.append(x[0])
    try:
        return eval(' '.join(s), {'__builtins__': {}}, {'F': Fraction})
    except Exception:
        return None

def 老師式(q, 解答, g):
    try:
        目標 = Fraction(str(g).replace(',', ''))
    except Exception:
        return (None, None, '標答不是數')
    題數 = [(m.start(), m.end(), Fraction(m.group(1).replace(',', ''))) for m in _老數.finditer(q)]
    計 = collections.Counter((v for _s, _e, v in 題數))
    式們 = []
    for 式, 結 in _老式們(解答 or ''):
        值 = [x[1] for x in 式 if x[0] == 'n']
        v = _老算(式, 值)
        if v is None or abs(v - 結) > max(Fraction(1, 100), abs(結) / 1000):
            continue
        式們.append((式, 值, 結))
    if not 式們:
        return (None, None, '解答裡找不到可重算的算式')
    末 = max((i for i, (_式, _值, 結) in enumerate(式們) if abs(結 - 目標) <= max(Fraction(1, 100), abs(目標) / 1000)), default=None)
    if 末 is None:
        return (None, None, '解答算式的結果沒有等於標答的')
    步 = []
    for i, (式, 值, 結) in enumerate(式們[:末 + 1]):
        元 = []
        for v in 值:
            前 = next((k for k in range(i - 1, -1, -1) if 式們[k][2] == v), None)
            葉 = [n for n, (_s, _e, w) in enumerate(題數) if w == v]
            if 葉 and 計[v] == 1:
                元.append(('葉', 葉[0]))
            elif 前 is not None:
                元.append(('步', 前))
            elif v.denominator == 1 and (0 < v <= 12 or v in _老常):
                元.append(('常', v))
            else:
                return (None, None, f'老師算式有來源不明的中間值 {v}')
        步.append((式, 元))
    用 = set()

    def 算(k, 新):
        式, 元 = 步[k]
        值 = []
        for 種, x in 元:
            if 種 == '葉':
                用.add(x)
                值.append(新[x])
            elif 種 == '步':
                y = 算(x, 新)
                if y is None:
                    return None
                值.append(y)
            else:
                值.append(x)
        return _老算(式, 值)
    原 = [v for _s, _e, v in 題數]
    if 算(末, 原) is None:
        return (None, None, '重算失敗')
    if not 用:
        return (None, None, '老師算式沒用到題中數字')
    說 = '；'.join((' '.join((x[2] for x in 式)) + f' = {結}' for 式, _v, 結 in 式們[:末 + 1]))
    return (lambda 新: 算(末, 新), (題數, sorted(用)), 說)

def 老師卡(號, q, g, 解答, 張=2):
    f, 位, 說 = 老師式(q, 解答, g)
    if f is None:
        return ([], 說)
    題數, 葉們 = 位
    rnd = __import__('random').Random(int(hashlib.md5(('老師卡' + q).encode()).hexdigest()[:8], 16))
    卡, 見 = ([], set())
    原值 = [v for _s, _e, v in 題數]
    for _ in range(800):
        if len(卡) >= 張:
            break
        新 = list(原值)
        for n in 葉們:
            v = 原值[n]
            hi = max(12, int(v) * 2 + 7)
            新[n] = Fraction(rnd.randint(2, hi))
        換 = [新[n] for n in 葉們]
        if len(set(換)) != len(換) or any((新[n] == 原值[n] for n in 葉們)) or tuple(換) in 見:
            continue
        a = f(新)
        if a is None or a <= 0 or (a * 100).denominator != 1 or (a == Fraction(str(g).replace(',', ''))):
            continue
        if a.denominator != 1 and ('how many' in q.lower() or _ < 400):
            continue
        見.add(tuple(換))
        t = q
        for n in sorted(葉們, key=lambda n: -題數[n][0]):
            s, e, _v = 題數[n]
            原字 = q[s:e]
            t = t[:s] + ('$' if 原字.startswith('$') else '') + str(新[n]) + t[e:]
        卡.append({'類': '換數字', '題': t, '期望': str(a.numerator) if a.denominator == 1 else str(float(a)), '依據': '老師算式：' + 說[:160]})
    return (卡, '' if 卡 else '老師算式換不出整數答')

def _換名(q):
    名們 = [w for w in re.findall('\\b([A-Z][a-z]{2,})\\b', q) if w not in {'How', 'What', 'The', 'Each', 'If', 'There', 'Then', 'After', 'When', 'Every'}]
    if not 名們:
        return None
    return re.sub(f'\\b{名們[0]}\\b', 'Rosa' if 名們[0] != 'Rosa' else 'Lena', q)

def 老師卡對照(c, 號, q, g, 解答, 範圍外們):
    import contrast_訂正對照 as K
    卡們, 因 = 老師卡(號, q, g, 解答, 張=2)
    if len(卡們) < 2 or not 範圍外們:
        return (None, {'狀態': '造不出對照', '因': 因 or ('缺範圍外題' if 卡們 else '')})
    說 = _換名(卡們[1]['題']) or 卡們[1]['題']
    cases = [K.Case(號, q, '原題', str(g), 'Orca 標答（GPT4 生成；只記吻合）'), K.Case(號 + '#換數字', 卡們[0]['題'], '換數字', 卡們[0]['期望'], 卡們[0]['依據']), K.Case(號 + '#換說法', 說, '換說法', 卡們[1]['期望'], '換人名＋' + 卡們[1]['依據'])]
    for n, x in enumerate(範圍外們[:2]):
        if x not in {k.question for k in cases}:
            cases.append(K.Case(號 + f'#範圍外{n}', x, '範圍外', None, '反例卡／本批未觸發題：期望不動'))
    if not any((k.kind == '範圍外' for k in cases)):
        return (None, {'狀態': '造不出對照', '因': '範圍外題和正例重複'})
    src = next((s for s in (c.get('卡住句'), c.get('左說'), c.get('觸發詞')) if s and q.count(s) == 1), None) or 切句(q)[0]
    if q.count(src) != 1:
        return (None, {'狀態': '造不出對照', '因': '訂正無法唯一指回原句'})
    名 = c.get('id') or '候選'
    概 = f"{c['拼法']}｜{c['觸發詞']}｜{c['右']}"
    corr = K.Correction(概, src, c['說明'], c['依據'][:120])

    def 字(r):
        return {**r, '答': None if r.get('答') is None else str(r['答'])}

    def solve(x):
        r0 = 解(x)
        r = 套解(x, [c], 基=r0)
        return 字(dict(r, 路=名) if r is not r0 else r0)
    try:
        結 = K.assess(cases, corr, [K.Candidate(名, 概, '外層拒答後重讀', solve)], lambda x: 字(解(x)), str(g))
    except ValueError as e:
        return (None, {'狀態': '造不出對照', '因': str(e)})
    摘 = {'狀態': 結['狀態'], '驗收': (結['候選對拍'][0]['驗收'] or {}).get('狀態'), '原題吻合生成標答': 結['候選對拍'][0]['原題吻合生成標答'], '對照': {k.kind: k.question[:160] for k in cases}, '期望': {k.kind: k.expected for k in cases}}
    if 結['狀態'] != '待審':
        return (None, 摘)
    return (dict(卡們[0], 過=True, 得=卡們[0]['期望'], 欄='主', 對照=摘), 摘)

def 代指統計(拒們, 卡表):
    pat = re.compile('\\b(that|what is left|the rest|the remaining)\\b', re.I)
    有 = [號 for 號 in 拒們 if any((pat.search(x[1] or '') for x in 卡表.get(號) or []))]
    分 = collections.Counter((m.group(1).lower() for 號 in 有 for x in 卡表[號] for m in pat.finditer(x[1] or '')))
    return {'拒答題': len(拒們), '有卡住句': sum((1 for 號 in 拒們 if 卡表.get(號))), '含代指': len(有), '比例': round(len(有) / max(1, len(拒們)), 3), '分詞': dict(分)}

def 造卡(c, q, g):
    T = _T()
    卡 = []
    x, 因 = T.拆巧合換數字(q, g)
    if x:
        卡.append({'類': '換數字', '題': x[0], '期望': x[1]})
    else:
        卡.append({'類': '換數字', '題': None, '期望': None, '缺因': 因})
    句們 = 切句(q)
    k = c['句序']
    c = (c.get('組件') or [c])[0]
    if k < len(句們):
        tok = 剖([句們[k]])[0]
        h = next((i for i, t in enumerate(tok) if t[2] == 'VERB' and _原(tok, i, i + 1) == c['觸發詞'].split()[0]), None) if c['拼法'] != 'c' else 根(tok)
        if h is not None:
            for d, 新字, 名 in (('dobj', None, '換物'), ('nsubj', 反例人, '換人')):
                詞性 = ('NOUN',) if d == 'dobj' else ('NOUN', 'PROPN', 'PRON')
                m = next((n for n, t in enumerate(tok) if t[5] == h and t[4] == d and (t[2] in 詞性)), None)
                if m is None:
                    continue
                字 = 新字 or (反例物[0] if tok[m][3] in ('NNS', 'NNPS') else 反例物[1])
                if 字.lower() in q.lower():
                    continue
                卡.append({'類': '反例', '說明': f'{名} {tok[m][0]}→{字}', '題': _換句(q, 句們, k, _重組(tok, {m: 字})), '期望': '拒'})
    return 卡

def 驗卡(c, 卡們):
    結, 因 = ([], [])
    for d in 卡們:
        if not d.get('題'):
            結.append({**d, '過': None})
            continue
        r = 套解(d['題'], [c])
        if d['類'] == '換數字':
            過 = 答對(r, d['期望'])
            if not 過:
                因.append(f"換數字卡 期望 {d['期望']} 得 {r.get('答')}（{r.get('欄')}）")
        else:
            過 = r.get('欄') == '拒'
            if not 過:
                x = 觸發(c, d['題'])
                if x and (not x[1]):
                    r0 = 解(x[0])
                    if r0.get('欄') == '主' and str(r0.get('答')) == str(r.get('答')):
                        過 = None
                        d = {**d, '註': f"不鑑別：已會動詞版主線本來就答 {r0.get('答')}"}
            if 過 is False:
                因.append(f"反例卡（{d['說明']}）期望拒答 得 {r.get('答')}")
        結.append({**d, '過': 過, '得': None if r.get('答') is None else str(r['答']), '欄': r.get('欄')})
    return (結, 因)

def _行(r, q):
    import 等價檢查 as 對拍
    return {'題面SHA256': 對拍.sha256(q), **對拍.trace({**r, '答': None if r.get('答') is None else str(r['答'])})}

def 一臂(候選們, 題們, 快照, 全跑=False):
    新 = {'格式': 快照['格式'], '版': 快照['版'], '口徑': 快照['口徑'], '題': dict(快照['題'])}
    觸 = []
    for 號, q, g, _s in 題們:
        if 全跑:
            r = 套解(q, 候選們)
            新['題'][號] = _行(r, q)
            if any((觸發(c, q) is not None for c in 候選們)):
                觸.append(號)
            continue
        if not any((觸發(c, q) is not None for c in 候選們)):
            continue
        觸.append(號)
        if 快照['題'][號]['欄'] != '拒':
            continue
        基 = {**快照['題'][號], '答': None}
        r = 套解(q, 候選們, 基=基)
        if r is not 基:
            新['題'][號] = _行(r, q)
    return (新, 觸)

def 補答驗(候選們, 救題, 題們, 快照, 全跑=False):
    import 規則驗收
    標 = {號: g for 號, _q, g, _s in 題們}
    新, 觸 = 一臂(候選們, 題們, 快照, 全跑=全跑)
    期望 = {'格式': '補答期望-v1', '口徑': 快照['口徑'], '題': {號: {'題面SHA256': 快照['題'][號]['題面SHA256'], '答': str(Fraction(str(標[號]).replace(',', ''))), '路': '英文讀解'} for 號 in 救題}}
    try:
        結 = 規則驗收.補答(快照, 新, 期望)
    except ValueError as e:
        結 = {'狀態': '不可比', '原因': str(e)}
    return (結, 觸, 新)

def 卡表取(拒們, 文, 快照):
    檔 = 工作夾 / f"卡表_{快照['版']}_{口徑()[:8]}_{題集名[0]}.json"
    舊 = json.load(open(檔, encoding='utf-8')) if 檔.exists() else {}
    t0 = time.time()
    for n, 號 in enumerate(拒們, 1):
        if 號 not in 舊:
            舊[號] = [list(x) for x in 卡住句(文[號], 快照['題'][號]['拒因'])]
        if n % 100 == 0:
            print(f'   ② 卡住句 {n}/{len(拒們)}（{time.time() - t0:.0f} 秒）', flush=True)
    工作夾.mkdir(parents=True, exist_ok=True)
    檔.write_text(json.dumps(舊, ensure_ascii=False), encoding='utf-8')
    return {號: [tuple(x) for x in 舊[號]] for 號 in 拒們}
最小群 = 8

def 分群(拒們, 文, 卡表, 快照):
    列們 = []
    for 號 in 拒們:
        q, 卡們 = (文[號], 卡表[號])
        問 = 問句(q)
        拒因 = 快照['題'][號]['拒因']
        if 卡們:
            卡句 = 卡們[0][1]
            tok = 剖([卡句])[0]
            骨 = 群鍵(tok)
        else:
            卡句, tok, 骨 = (問, 剖([問])[0], '未定位:' + 拒因類(拒因))
        鍵 = 語義群(卡句, 問, tok) if 卡句 else '未定位〔' + 拒因類(拒因) + '〕｜' + 問型(問)
        列們.append({'題號': 號, '句': 卡句, '格': 卡們[0][2] if 卡們 else '未定位→問句', '問': 問, '標記': 語義標記(卡句), '問型': 問型(問), '骨架群': 骨, '鍵': 鍵})
    for 層 in range(3):
        計 = collections.Counter((x['鍵'] for x in 列們))
        for x in 列們:
            if 計[x['鍵']] >= 最小群:
                continue
            主輔, _, 問 = x['鍵'].partition('｜')
            if 層 == 0:
                x['鍵'] = 主輔 + '｜混合問法'
            elif 層 == 1:
                x['鍵'] = 主輔.split('＋')[0] + '｜混合問法'
            else:
                x['鍵'] = '零星｜混合問法'
    群, 骨群 = (collections.defaultdict(list), collections.defaultdict(list))
    for x in 列們:
        群[x['鍵']].append(x)
        骨群[x['骨架群']].append(x)
    return (dict(sorted(群.items(), key=lambda kv: -len(kv[1]))), 骨群)

def 群描述2(鍵):
    if 鍵.startswith('零星'):
        return '零星小群合併（各標記組合都不到 %d 題）' % 最小群
    if 鍵.startswith('未定位'):
        return '沒定位到卡住句（' + 鍵.split('〔')[1].split('〕')[0] + '）；' + _問述.get(鍵.split('｜')[1], '混合問法')
    s = 群描述(鍵)
    return s.replace('；混合問法', '；問法混合')

def 群例檔(群, 文, 日):
    assert 題集名[0] in ('隨機開發', '開發'), '群例只准用 隨機開發／開發半'
    行 = [f'# 候選規則產生器 v2 語義群例（{日}，題集＝{題集名[0]}，拒答 {sum((len(v) for v in 群.values()))} 題，{len(群)} 群）', '', '用途：給和使用者決定「先補哪塊骨架」。群鍵＝卡住句主標記（＋錢／時間）｜問句問型。只含隨機開發／開發半題文。', '', '## 群表（全部）', '', '| # | 群鍵 | 題數 | 白話描述 |', '|---|---|---|---|']
    for n, (k, v) in enumerate(群.items(), 1):
        行.append(f'| {n} | `{k}` | {len(v)} | {群描述2(k)} |')
    行 += ['', '## 前 10 大群：各 5 例', '']
    for n, (k, v) in enumerate(list(群.items())[:10], 1):
        行 += [f'### {n}. `{k}`（{len(v)} 題）', '', f'**白話**：{群描述2(k)}', '', f"標記分布：{dict(collections.Counter((m for x in v for m in x['標記'])).most_common(6))}；舊骨架群：{dict(collections.Counter((x['骨架群'] for x in v)).most_common(3))}", '', '| 題號 | 卡住那句 | 問句 |', '|---|---|---|']
        for x in v[:5]:
            句 = '（沒定位到卡住句，以問句分群）' if x['格'] == '未定位→問句' else x['句'].replace('|', '/')
            行.append(f"| {x['題號']} | {句} | {x['問'].replace('|', '/')} |")
        行.append('')
    p = 出夾 / f'{日}_群例.md'
    p.write_text('\n'.join(行) + '\n', encoding='utf-8')
    return p

def 只分群():
    題們, 快照 = 刷()
    文 = {號: q for 號, q, _g, _s in 題們}
    拒們 = [號 for 號, _q, _g, _s in 題們 if 快照['題'][號]['欄'] == '拒']
    卡表 = 卡表取(拒們, 文, 快照)
    群, 骨群 = 分群(拒們, 文, 卡表, 快照)
    for k, v in 群.items():
        print(f'{len(v):4d}  {k}  —  {群描述2(k)}')
    print(f'語義群 {len(群)}（骨架群 {len(骨群)}）')
    出夾.mkdir(parents=True, exist_ok=True)
    日 = time.strftime('%Y-%m-%d') + ('' if 題集名[0] == '隨機開發' else f'_{題集名[0]}')
    print('群例 →', 群例檔(群, 文, 日))
    p = 出夾 / f'{日}_摘要.json'
    if p.exists():
        摘 = json.load(open(p, encoding='utf-8'))
        候群 = collections.Counter((json.loads(l).get('群') for l in open(出夾 / f'{日}.jsonl', encoding='utf-8') if l.strip())) if (出夾 / f'{日}.jsonl').exists() else collections.Counter()
        摘.update(群數=len(群), 骨架群數=len(骨群), 群表=[[k, len(v), 候群[k], 群描述2(k)] for k, v in 群.items()])
        p.write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    return 群
外尺們 = ('隨機開發', '外池')

def 外尺關(候們):
    import 等價檢查 as 對拍
    import 規則驗收
    E = _引擎()
    待 = [c for c in 候們 if c['狀態'] == '可上線']
    if not 待:
        return
    原名 = 題集名[0]
    try:
        for 尺 in 外尺們:
            題集名[0] = 尺
            見 = set()
            題們 = [x for x in E.題集(尺) if not (x[0] in 見 or 見.add(x[0]))]
            基 = {}
            for c in 待:
                觸 = [(號, q, g) for 號, q, g, _s in 題們 if 觸發(c, q) is not None]
                for 號, q, _g in 觸:
                    if q not in 基:
                        基[q] = 解(q)
                結 = {'觸發': len(觸), '救': 0, '錯': 0, '例': []}
                if 觸:

                    def 字(r):
                        return {**r, '答': None if r.get('答') is None else str(r['答'])}
                    cases = [(號, q) for 號, q, _g in 觸]
                    舊 = 對拍.capture(cases, lambda q: 字(基[q]), version=版(), contract=口徑())
                    新 = 對拍.capture(cases, lambda q: 字(套解(q, [c], 基=基[q])), version=版(), contract=口徑())
                    標 = {號: g for 號, _q, g in 觸}
                    救 = [號 for 號 in 標 if 舊['題'][號]['欄'] == '拒' and 答對(新['題'][號], 標[號])]
                    if 救:
                        期望 = {'格式': '補答期望-v1', '口徑': 舊['口徑'], '題': {號: {'題面SHA256': 舊['題'][號]['題面SHA256'], '答': str(Fraction(str(標[號]).replace(',', ''))), '路': 新['題'][號]['路']} for 號 in 救}}
                        r = 規則驗收.補答(舊, 新, 期望)
                        差 = r.get('範圍外差異') or []
                        結['救'] = len(r.get('已驗補答') or [])
                    else:
                        差 = 對拍.compare_traces(舊, 新).get('差異') or []
                    結['錯'] = len(差)
                    結['例'] = [x['題號'] for x in 差[:3]]
                c.setdefault('外尺', {})[尺] = 結
    finally:
        題集名[0] = 原名
    for c in 待:
        外錯 = sum((v['錯'] for v in c['外尺'].values()))
        錯 = 外錯 + c.get('範圍外差', 0)
        救 = len(c['救題']) + sum((v['救'] for v in c['外尺'].values()))
        c['淨效益'] = {'救': 救, '錯': 錯, '過': 錯 * 10 <= 救}
        因 = []
        if 外錯:
            因.append('外尺範圍外差：' + '；'.join((f"{k} {v['錯']} 題 {v['例']}" for k, v in c['外尺'].items() if v['錯'])))
        if not c['淨效益']['過']:
            因.append(f'淨效益不過：錯 {錯} ＞ 救 {救}/10')
        if 因:
            c['狀態'] = '待人修'
            c['待人修因'] = list(c.get('待人修因') or []) + 因
        print(f"   ⑤+ {c['id']} 外尺 {c['外尺']}｜淨效益 {c['淨效益']}｜{c['狀態']}", flush=True)

def 跑(前=None, 重刷=False, 全驗=True):
    t0 = time.time()
    題們, 快照 = 刷(重刷)
    標 = {號: g for 號, _q, g, _s in 題們}
    文 = {號: q for 號, q, _g, _s in 題們}
    拒們 = [號 for 號, _q, _g, _s in 題們 if 快照['題'][號]['欄'] == '拒']
    計 = collections.Counter((快照['題'][號]['欄'] for 號 in 標))
    print(f"   基線 主 {計['主']}／通報 {計['通報']}／拒 {計['拒']}", flush=True)
    if 前:
        拒們 = 拒們[:前]
    卡表 = 卡表取(拒們, 文, 快照)
    群, 骨群 = 分群(拒們, 文, 卡表, 快照)
    print(f'② 拒答 {len(拒們)} 題 語義細分 {len(群)} 群（骨架群 {len(骨群)}）', flush=True)
    for k, v in list(群.items())[:40]:
        print(f'   {len(v):4d}  {k}  —  {群描述2(k)}', flush=True)
    日 = time.strftime('%Y-%m-%d') + ('' if 題集名[0] == '隨機開發' else f'_{題集名[0]}')
    出夾.mkdir(parents=True, exist_ok=True)
    群例 = 群例檔(群, 文, 日).name if 題集名[0] in ('隨機開發', '開發') and (not 前) else None
    群名 = {}
    for k, v in 群.items():
        for x in v:
            群名[x['題號']] = k
    草, 試記 = ([], [])
    for n, 號 in enumerate(拒們, 1):
        if not 卡表[號]:
            continue
        拼們 = 拼(號, 文[號], 標[號], 卡表[號], 試記)
        if not 拼們 and 拼de開[0]:
            拼們 = 拼de(號, 文[號], 標[號], 卡表[號], 試記)
        for c in 拼們:
            c['救題'] = [號]
            c['群'] = 群名[號]
            草.append(c)
        if n % 25 == 0:
            print(f'   ③ 拼 {n}/{len(拒們)}：草稿 {len(草)}（{time.time() - t0:.0f} 秒）', flush=True)
    合 = {}
    for c in 草:
        鑰 = (c['拼法'], c['觸發詞'], c['句型'], c['右'])
        if 鑰 in 合:
            合[鑰]['救題'] = sorted(set(合[鑰]['救題']) | set(c['救題']))
        else:
            合[鑰] = c
    候們 = list(合.values())
    for n, c in enumerate(候們, 1):
        c['id'] = f"候{time.strftime('%m%d')}-{n:03d}"
        c['開關'] = f"候選規則_{c['id']}"
    拼法們 = sorted({'a', 'b', 'b寬'} | ({'d', 'e'} if 拼de開[0] else set()) | {c['拼法'] for c in 候們}, key=len)
    print(f'③ 候選 {len(候們)} 條：' + '、'.join((f"{p} {sum((1 for c in 候們 if c['拼法'] == p))}" for p in 拼法們)), flush=True)
    試計 = {p: dict(collections.Counter((x['結'] for x in 試記 if x['拼法'] == p))) for p in sorted({x['拼法'] for x in 試記}, key=len)}
    print(f'   試讀 {len(試記)} 次：{試計}', flush=True)
    for c in 候們:
        q0 = 文[c['救題'][0]]
        卡們 = 造卡(c, q0, 標[c['救題'][0]])
        c['卡'], 卡因 = 驗卡(c, 卡們)
        新0, _觸0 = 一臂([c], 題們, 快照)
        for 號 in _觸0:
            if 號 not in c['救題'] and 快照['題'][號]['欄'] == '拒' and 答對(新0['題'][號], 標[號]):
                c['救題'] = sorted(set(c['救題']) | {號})
        結, 觸, _新 = 補答驗([c], c['救題'], 題們, 快照)
        if 結['狀態'] != '指定補答一致' and 結.get('範圍外差異'):
            w = 窄(c)
            結2, 觸2, _ = 補答驗([w], c['救題'], 題們, 快照)
            if 結2['狀態'] == '指定補答一致':
                c.update(w)
                結, 觸 = (結2, 觸2)
        c['觸發題數'] = len(觸)
        c['範圍外差'] = len(結.get('範圍外差異') or [])
        c['範圍外例'] = [{'題號': x['題號'], '位置': list(x.get('位置') or []), '新': str(x.get('新'))[:80]} for x in (結.get('範圍外差異') or [])[:3]]
        c['補答'] = {'狀態': 結['狀態'], '已驗': 結.get('已驗補答', []), '待修': [x['題號'] for x in 結.get('待修', [])], '原因': 結.get('原因')}
        原因 = []
        if 結['狀態'] != '指定補答一致':
            原因.append(f"補答 {結['狀態']}：範圍外差 {c['範圍外差']} 題、指定題沒過 {len(結.get('待修') or [])}" + (f"｜{結.get('原因')}" if 結.get('原因') else ''))
        原因 += 卡因
        if not any((d['類'] == '換數字' and d.get('過') for d in c['卡'])):
            原因.append('換數字卡沒過或造不出：' + '；'.join((d.get('缺因', '') for d in c['卡'] if d['類'] == '換數字' and d.get('缺因'))))
        c['狀態'] = '可上線' if not 原因 else '待人修'
        c['待人修因'] = 原因
        print(f"   ⑤ {c['id']} [{c['拼法']}] {c['說明']}｜救 {len(c['救題'])}｜觸發 {c['觸發題數']}｜範圍外差 {c['範圍外差']}｜{c['狀態']}", flush=True)
    if 題集名[0].startswith('orca批'):
        外尺關(候們)
    同動 = collections.defaultdict(list)
    for c in 候們:
        同動[c['共用動作']].append(c['id'])
    for c in 候們:
        c['關聯'] = {'上位族': c['上位族'], '共用動作': c['共用動作'], '同動作候選': [x for x in 同動[c['共用動作']] if x != c['id']], '同群候選': [x['id'] for x in 候們 if x['群'] == c['群'] and x['id'] != c['id']]}
    可 = [c for c in 候們 if c['狀態'] == '可上線']
    全 = None
    if 全驗 and 可:
        救 = sorted({x for c in 可 for x in c['救題']})
        結, 觸, _ = 補答驗(可, 救, 題們, 快照, 全跑=True)
        全 = {'狀態': 結['狀態'], '救題': len(結.get('已驗補答') or []), '範圍外差': len(結.get('範圍外差異') or []), '範圍外例': [x['題號'] for x in (結.get('範圍外差異') or [])[:10]], '待修': [x['題號'] for x in 結.get('待修', [])]}
        print(f'⑤ 整份真跑（可上線 {len(可)} 條全掛）：{全}', flush=True)
    出夾.mkdir(parents=True, exist_ok=True)
    日 = time.strftime('%Y-%m-%d') + ('' if 題集名[0] == '隨機開發' else f'_{題集名[0]}')
    欄 = ('id', '群', '拼法', '句型', '觸發詞', '左說', '右', '說明', '依據', '救題', '觸發題數', '範圍外差', '範圍外例', '卡', '狀態', '待人修因', '關聯', '補答', '開關', '窄', '卡住句', '組件', '外尺', '淨效益', '條目')
    with open(出夾 / f'{日}.jsonl', 'w', encoding='utf-8') as f:
        for c in 候們:
            f.write(json.dumps({k: c.get(k) for k in 欄}, ensure_ascii=False) + '\n')
    摘 = {'時間': time.strftime('%Y-%m-%d %H:%M'), '版': 快照['版'], '口徑': 快照['口徑'][:12], '基線': dict(計), '拒答題': len(拒們), '群數': len(群), '骨架群數': len(骨群), '群表': sorted(([k, len(v), sum((1 for c in 候們 if c['群'] == k)), 群描述2(k)] for k, v in 群.items()), key=lambda x: -x[1]), '群例檔': 群例, '拼法': {p: {'提': sum((1 for c in 候們 if c['拼法'] == p)), '可上線': sum((1 for c in 可 if c['拼法'] == p)), '救題': len({x for c in 可 if c['拼法'] == p for x in c['救題']})} for p in 拼法們}, '試讀': 試計, '推進例': [x for x in 試記 if x['結'] == '推進'][:40], '題集': 題集名[0], '自學': {'本輪提出': len(候們), '自驗可上線': len(可), '救題': len({x for c in 可 for x in c['救題']}), '自學率': f'{len(可)}/{len(候們)}' if 候們 else '0/0'}, '整份真跑': 全, '秒': round(time.time() - t0), '代指段統計': 代指統計(拒們, 卡表), '各拼法試讀題數': {p: {'試題': len({x['題號'] for x in 試記 if x['拼法'] == p}), '推進題': len({x['題號'] for x in 試記 if x['拼法'] == p and x['結'] == '推進'}), '試讀對題': len({x['題號'] for x in 試記 if x['拼法'] == p and x['結'] == '對'})} for p in sorted({x['拼法'] for x in 試記}, key=len)}}
    (出夾 / f'{日}_摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    if (題集名[0] == '隨機開發' or 題集名[0].startswith('orca批')) and (not 前):
        自學率記(摘, 可)
    print(f"⑥ 報表 → {出夾 / f'{日}.jsonl'}\n摘要 " + json.dumps({k: 摘[k] for k in ('拒答題', '群數', '拼法', '自學', '整份真跑', '秒')}, ensure_ascii=False))
    return 摘

def 自學率記(摘, 可, 裁定開=0):
    p = 出夾 / '自學率.jsonl'
    日 = time.strftime('%Y-%m-%d')
    舊 = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if p.exists() else []
    鑰 = (日, 摘['題集'])
    前列 = next((x for x in 舊 if (x.get('日期'), x.get('題集', '隨機開發')) == 鑰), {})
    列 = {'日期': 日, '版': 摘['版'], '題集': 摘['題集'], '拒答題': 摘['拒答題'], '提出': 摘['自學']['本輪提出'], '自提自驗可上線': len(可), '救題': 摘['自學']['救題'], '可上線救≥3題': sum((1 for c in 可 if len(c['救題']) >= 3)), '整份真跑範圍外差': (摘.get('整份真跑') or {}).get('範圍外差'), '裁定開': 前列.get('裁定開', 裁定開), '程式版': 'v2'}
    舊 = [x for x in 舊 if (x.get('日期'), x.get('題集', '隨機開發')) != 鑰] + [列]
    p.write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 舊)), encoding='utf-8')

def _排程():
    try:
        sys.path.insert(0, str(團隊))
        import 排程守門
        return 排程守門.守門('候選規則產生器', '隨機開發 600 刷題＋候選自驗', mb=900, 分=30)
    except SystemExit:
        raise
    except Exception as e:
        print('（排程守門 沒接上：', type(e).__name__, str(e)[:80], '）', flush=True)

def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('跑', '解', '分群'):
        print(__doc__)
        return
    if a[0] == '分群':
        if '--題集' in a:
            題集名[0] = a[a.index('--題集') + 1]
            if 題集名[0] not in ('隨機開發', '開發'):
                sys.exit('--題集 只接 隨機開發／開發')
        _排程()
        只分群()
        return
    if a[0] == '跑':
        if '--題集' in a:
            題集名[0] = a[a.index('--題集') + 1]
            if 題集名[0] not in ('隨機開發', '開發', '自測') and (not re.fullmatch('orca批[1-9]\\d*', 題集名[0])):
                sys.exit('--題集 只接 隨機開發（主尺）／開發（補充）／orca批N（大題庫）；驗收題不准用')
        _排程()
        寬試[0] = '--寬試' in a
        拼de開[0] = '--de' in a or 題集名[0].startswith('orca批')
        前 = int(a[a.index('--前') + 1]) if '--前' in a else None
        跑(前=前, 重刷='--重刷' in a, 全驗='--不全驗' not in a)
    else:
        檔 = Path(a[a.index('--候選檔') + 1]) if '--候選檔' in a else 出夾 / f"{time.strftime('%Y-%m-%d')}.jsonl"
        候 = [json.loads(l) for l in open(檔, encoding='utf-8') if l.strip()]
        候 = [c for c in 候 if c.get('狀態') == '可上線']
        r = 套解(next((x for x in a[1:] if not x.startswith('--') and x != str(檔))), 候)
        print(r.get('欄'), r.get('答'), '\n'.join(r.get('步驟') or []), r.get('拒因'))
if __name__ == '__main__':
    main()
