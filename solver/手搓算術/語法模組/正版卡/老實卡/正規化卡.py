# -*- coding: utf-8 -*-
import sys, json, re, collections, hashlib
from pathlib import Path
sys.dont_write_bytecode = True
夾 = Path(__file__).resolve().parent
G = 夾.parent.parent
for _p in (G, G / '資訊句', G / '分層'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
from 分層 import 正版卡翻譯 as T
import 解析 as J
表檔 = 夾 / '記法等價.json'
v1檔 = 夾 / '老實卡_v1.jsonl'
v2檔 = 夾 / '老實卡_v2.jsonl'
報檔 = 夾 / 'result_正規化卡.json'
保留批次 = re.compile('批次(0*2|2[5-9]|3[0-2])_')
_錢字 = {'$', 'buck', 'bucks', 'dollar', 'dollars', 'money', 'usd', '錢', 'cent', 'cents'}
_每字 = {'each', '-', '—', 'apiece', 'a piece', 'per', '1', 'per item', 'per one', 'one', 'every'}
_變數 = re.compile('^(\\*?[A-Z][0-9]?)$')

def _樣(s):
    return T._切(s)

class 規則:

    def __init__(self, d):
        self.名, self.群, self.用途 = (d['名'], d.get('群', d['名']), d.get('用途', '改卡'))
        self.從, self.到 = (_樣(d['從']), _樣(d['到']))
        self.條件 = d.get('條件', {})
        self.謂 = set(d.get('謂', []))
        self.從字 = d['從']

def 載表():
    d = json.loads(表檔.read_text(encoding='utf-8'))
    return ([規則(x) for x in d['規則']], d.get('原子', []), d.get('名值值欄', {}))

def _是值(a):
    return T._是值(a)

def _字(a):
    return T._印(a).strip()

def _合(var, a, 綁, 條, 左):
    for c in 條.get(var.lstrip('*'), []):
        s = '' if isinstance(a, list) and (not isinstance(a, T.呼)) else _字(a).lower()
        if c == '值' and (not _是值(a)):
            return False
        if c == '非值' and _是值(a):
            return False
        if c == '數或式' and (not _是值(a) or s in ('?', '？')):
            return False
        if c == '錢字' and s not in _錢字:
            return False
        if c == '每字' and s not in _每字:
            return False
        if c == '非每字' and s in _每字:
            return False
        if c == '非price式' and isinstance(a, T.呼) and (a.名 == 'price'):
            return False
        if c == '不含左式' and 左 is not None and (_字(左).lower().replace(' ', '') in s.replace(' ', '')):
            return False
        if c == '全非值' and any((_是值(y) for y in a)):
            return False
        if c == '至少2' and len(a) < 2:
            return False
        if c == '負數':
            if isinstance(a, T.呼) or not re.fullmatch('-\\d[\\d,]*(\\.\\d+)?(/\\d+)?%?', s):
                return False
            綁['__負__' + var] = s[1:]
    return True

def _配(樣, 節, 綁, 規, 左=None, 頂=True):
    if isinstance(樣, T.呼):
        if not isinstance(節, T.呼):
            return False
        if 頂 and 樣.名 == '_謂':
            if 節.名 not in 規.謂:
                return False
            綁['_謂'] = 節.名
        elif 樣.名 != 節.名:
            return False
        星 = [i for i, a in enumerate(樣) if isinstance(a, str) and a.strip().startswith('*')]
        if 星:
            i = 星[0]
            後 = len(樣) - i - 1
            if len(節) < len(樣) - 1:
                return False
            前段 = list(zip(樣[:i], 節[:i]))
            尾段 = list(zip(樣[i + 1:], 節[len(節) - 後:])) if 後 else []
            中 = list(節[i:len(節) - 後])
            if not _合(樣[i].strip(), 中, 綁, 規.條件, 左):
                return False
            綁[樣[i].strip()] = 中
            對 = 前段 + 尾段
        else:
            if len(樣) != len(節):
                return False
            對 = list(zip(樣, 節))
        if 頂 and 節.名 == 'equation' and len(節) and isinstance(節[0], T.呼):
            左 = 節[0]
        for p, a in 對:
            if not _配(p, a, 綁, 規, 左, False):
                return False
        return True
    p = str(樣).strip()
    if _變數.match(p):
        if p in 綁:
            return _字(綁[p]).lower() == _字(節).lower()
        if not _合(p, 節, 綁, 規.條件, 左):
            return False
        綁[p] = 節
        return True
    return not isinstance(節, T.呼) and p.lower() == _字(節).lower()

def _造(樣, 綁):
    if isinstance(樣, T.呼):
        名 = 綁.get('_謂', 樣.名) if 樣.名 == '_謂' else 樣.名
        參 = []
        for a in 樣:
            s = str(a).strip() if not isinstance(a, T.呼) else None
            if s and s.startswith('[*') and s.endswith(']'):
                參.append('[' + ', '.join((_字(y) for y in 綁[s[1:-1]])) + ']')
            else:
                參.append(_造(a, 綁))
        return T.呼(名, 參)
    p = str(樣).strip()
    if _變數.match(p):
        if '__負__' + p in 綁:
            return 綁['__負__' + p]
        return 綁[p]
    return p

def _套(節, 規們, 原子們, 用途, 記, 保護):
    if not isinstance(節, T.呼):
        s = str(節).strip()
        for r in 原子們:
            if r.get('用途', '改卡') in 用途 and s == r['從']:
                記.append(r['名'])
                return r['到']
        return 節
    新 = T.呼(節.名, [_套(a, 規們, 原子們, 用途, 記, 保護) for a in 節])
    for r in 規們:
        if r.用途 not in 用途:
            continue
        if 新.名 in 保護:
            continue
        綁 = {}
        if _配(r.從, 新, 綁, r):
            新 = _造(r.到, 綁)
            記.append(r.名)
    return 新

def _拆行(raw):
    s = raw.strip()
    k = J._body_end(s)
    return (s[:k], s[k:])

def 改一行(raw, 規們, 原子們, 用途=('改卡',), 保護=()):
    s = raw.strip()
    m = re.match('^(參考算法\\()(.*)(\\)\\s*(#\\s*\\d+)?\\s*)$', s)
    if m:
        樹 = T._切(m.group(2))
        if not isinstance(樹, T.呼):
            return (raw, [])
        記 = []
        新 = _套(樹, 規們, 原子們, 用途, 記, 保護)
        return (m.group(1) + T._印(新) + m.group(3), 記) if 記 else (raw, [])
    body, tail = _拆行(s)
    樹 = T._切(body)
    if not isinstance(樹, T.呼):
        return (raw, [])
    記 = []
    新 = _套(樹, 規們, 原子們, 用途, 記, 保護)
    if not 記:
        return (raw, [])
    return (T._印(新) + tail, 記)
_補欄鍵 = {'買補欄': 'buy', '賣補欄': 'sell', '變化補時點': 'change'}
_護謂 = {'price': ('單價錢欄序四', '單價錢欄序四單位', '單價錢欄序三', '單價每字'), 'give': ('給成移轉', '給成移轉時點'), 'transfer': ('給成移轉', '給成移轉時點')}

def 改卡(卡, 規們, 原子們):
    問 = ' '.join((l for l in 卡 if l.lstrip().startswith('ask(')))
    保護 = set()
    for 謂 in _護謂:
        if re.search('\\b' + 謂 + '·', 問):
            保護.add('give' if 謂 in ('give', 'transfer') else 謂)
    if re.search('\\bcount·', 問):
        保護.add('count')
    新卡, 改 = ([], [])
    鍵換 = {}
    for i, l in enumerate(卡):
        n, 記 = 改一行(l, 規們, 原子們, ('改卡',), 保護)
        if 記:
            改.append({'行': i, '原': l, '新': n, '規則': 記})
            body = _拆行(l)[0] if not l.lstrip().startswith('參考算法(') else ''
            樹 = T._切(body) if body else None
            for r名 in 記:
                謂 = _補欄鍵.get(r名)
                if 謂 and isinstance(樹, T.呼) and (樹.名 == 謂) and (len(樹) == 3):
                    鍵換['·'.join([謂, _字(樹[0]), _字(樹[1])])] = '·'.join([謂, _字(樹[0]), _字(樹[1]), '-'])
        新卡.append(n)
    if 鍵換:
        for i, l in enumerate(新卡):
            if not l.lstrip().startswith('ask('):
                continue
            n = l
            for a, b in 鍵換.items():
                n = re.sub(re.escape(a) + '(?=\\s*,)', b, n)
            if n != l:
                改.append({'行': i, '原': l, '新': n, '規則': ['名值鍵補欄']})
                新卡[i] = n
    return (新卡, 改)

def _去名值(l, 值欄):
    body, tail = _拆行(l)
    樹 = T._切(body)
    if not (isinstance(樹, T.呼) and 樹.名 == 'have' and (len(樹) >= 3) and (_字(樹[0]) == '名值') and ('·' in _字(樹[1]))):
        return l
    段 = _字(樹[1]).split('·')
    謂, 參 = (段[0], 段[1:])
    if 謂 not in 值欄 or 值欄[謂] > len(參):
        return l
    參 = 參[:值欄[謂]] + [T._印(樹[2])] + 參[值欄[謂]:]
    return f"{謂}({', '.join(參)})" + tail
_快表 = None

def 判句正規(行們):
    global _快表
    if _快表 is None:
        _快表 = 載表()
    規們, 原子們, 值欄 = _快表
    out = []
    for l in 行們:
        l = _去名值(str(l), 值欄)
        for _ in range(3):
            n, 記 = 改一行(l, 規們, 原子們, ('改卡', '只判句'))
            if not 記 or n == l:
                break
            l = n
        out.append(l)
    return out
_時點明 = {'起', '現在', 'end'}

def 時點不符(讀出, 卡行):
    import 逐句量尺 as Q
    讀 = [o for o in Q._物(判句正規(讀出)) if o.get('概念') == '擁有' and len(o.get('參數', [])) >= 4]
    for g in Q._物(判句正規(卡行)):
        if g.get('概念') != '擁有' or len(g.get('參數', [])) < 4 or g['參數'][3] not in _時點明:
            continue
        同 = [p for p in 讀 if p['參數'][2] == g['參數'][2] and p['參數'][1].split()[-1:] == g['參數'][1].split()[-1:]]
        if 同 and all((p['參數'][3] != g['參數'][3] for p in 同)):
            return True
    return False

def 判句(讀出, 卡行, 比時點=True):
    import 逐句量尺 as Q
    r = Q.判句(判句正規(讀出), 判句正規(卡行))
    if 比時點 and r in ('一致', '部分') and 時點不符(讀出, 卡行):
        return '讀錯'
    return r

def 雜湊(卡):
    return hashlib.sha256(json.dumps(卡, ensure_ascii=False).encode('utf-8')).hexdigest()[:12]

def _來源群(r):
    來 = str(r.get('來源', ''))
    return '保留' if 保留批次.match(來 + '_') or 保留批次.match(來) or 保留批次.match(str(r.get('題號', ''))) else '開發'

def 主():
    盤點 = '--盤點' in sys.argv
    誰 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--who=')), None)
    if not 誰:
        raise SystemExit('要帶 --who=身分（記憶體排程）')
    sys.path.insert(0, '__internal__/團隊系統')
    from 排程守門 import 守門
    守門(誰, '正規化卡（老實卡 v1 → v2 記法正規化）', mb=300, 分=2)
    不要 = set(next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--不要規則=')), '').split(',')) - {''}
    規們, 原子們, 值欄 = 載表()
    改規 = [r for r in 規們 if r.用途 == '改卡' and r.名 not in 不要]
    改原 = [r for r in 原子們 if r.get('用途', '改卡') == '改卡' and r['名'] not in 不要]
    v1 = [json.loads(l) for l in v1檔.read_text(encoding='utf-8').splitlines() if l.strip()]
    import 取題
    計行 = collections.Counter()
    計張 = collections.defaultdict(set)
    例 = collections.defaultdict(list)
    保留計 = collections.Counter()
    for r in v1:
        k = r['題號']
        保 = 取題.是保留(k) or _來源群(r) == '保留'
        for l in r.get('卡') or []:
            for 用 in (('改卡',), ('只判句',)):
                rs = 改規 if 用 == ('改卡',) else [x for x in 規們 if x.用途 == '只判句']
                n, 記 = 改一行(l, rs, 改原 if 用 == ('改卡',) else [], 用)
                for 名 in 記:
                    計行[名] += 1
                    計張[名].add(k)
                    if 保:
                        保留計[名] += 1
                    elif len(例[名]) < 2 and (not any((e['題'] == k for e in 例[名]))):
                        例[名].append({'題': k, '原': _拆行(l)[0][:140], '新': _拆行(n)[0][:140]})
    群 = collections.OrderedDict()
    for r in 規們 + [type('A', (), {'名': x['名'], '群': x['群'], '用途': x.get('用途', '改卡')}) for x in 原子們]:
        g = 群.setdefault(r.群, {'群': r.群, '用途': r.用途, '規則': [], '行': 0, '張': set()})
        g['規則'].append(r.名)
        g['行'] += 計行[r.名]
        g['張'] |= 計張[r.名]
    盤 = sorted(({'群': g['群'], '用途': g['用途'], '規則': g['規則'], '行': g['行'], '張': len(g['張']), '例': [e for n in g['規則'] for e in 例[n]][:2]} for g in 群.values()), key=lambda g: -g['張'])
    報 = {'盤點（v1 上要改寫的非正規記法；張＝含保留）': 盤, '保留行數（只報總數）': sum(保留計.values())}
    if not 盤點:
        改計 = collections.Counter()
        張改 = 0
        with open(v2檔, 'w', encoding='utf-8') as f:
            for r in v1:
                x = dict(r)
                if r.get('卡'):
                    新, 改 = 改卡(r['卡'], 改規, 改原)
                    x['卡'] = 新
                    if 改:
                        張改 += 1
                        x['正規化'] = 改
                        for c in 改:
                            for n in c['規則']:
                                改計[n] += 1
                x['代號'] = '正版卡·老實v2'
                x['v1卡雜湊'] = 雜湊(r.get('卡'))
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
        報['v2'] = {'張數': len(v1), '有改寫張數': 張改, '規則次數': dict(改計.most_common()), '不要規則': sorted(不要)}
    報檔.write_text(json.dumps(報, ensure_ascii=False, indent=1), encoding='utf-8')
    for g in 盤:
        print(f"{g['群'][:40]:40s} {g['用途']:4s} 行 {g['行']:4d} 張 {g['張']:4d}  例 {[e['題'] for e in g['例']]}")
    if not 盤點:
        print('v2：', 報['v2'])
if __name__ == '__main__':
    主()
