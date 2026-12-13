# -*- coding: utf-8 -*-
import collections, hashlib, json, os, re, subprocess, sys, time
from fractions import Fraction
from pathlib import Path
本檔 = Path(__file__).resolve()
MOD = 本檔.parent.parent
夾 = MOD / '題庫分類'
索引檔 = 夾 / '索引.jsonl'
摘要檔 = 夾 / '摘要.json'
for _p in (MOD, MOD / '工具', MOD / '英文階梯', MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
無窗 = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

def _兩臂():
    import 兩臂
    return 兩臂

def 文雜(文):
    return _兩臂().文雜(文)

def _train():
    p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]

def _步數(ans):
    return ans.count('<<') or None

def 載池():
    T = _兩臂()
    import 取題
    import 範圍守門
    列, 擋 = ([], collections.Counter())
    train = _train()
    步 = {d.get('id') or f'train-{i}': _步數(d.get('answer', '')) for i, d in enumerate(train)}
    尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
    隨驗 = set(尺['驗收'])
    _, 指紋 = 範圍守門.排除()

    def 加(k, 池, 號, 文, 標, 可=None, 源='', 階=None, 題型=None):
        號 = str(號)
        if T._禁(源) or T._禁(號) or T._禁(k):
            擋['禁字', 池] += 1
            return
        if 號.startswith('train-'):
            if 號 in 隨驗:
                擋['隨機驗收', 池] += 1
                return
            if 取題.是保留(號):
                擋['保留', 池] += 1
                return
        if hashlib.sha256(文.encode()).hexdigest() in 指紋:
            擋['保留指紋', 池] += 1
            return
        if 階 is None and 號.startswith('train-'):
            階 = 步.get(號)
        列.append({'k': k, '池': 池, '號': 號, '文': re.sub('\\s+', ' ', str(文)).strip(), '標': str(標), '可': 可, '源': str(源), '階': 階, '題型': 題型})
    gpt型 = {}
    for l in open(MOD / '造表線' / '量測' / 'GPT開發題.jsonl', encoding='utf-8-sig'):
        if l.strip().startswith('{'):
            d = json.loads(l)
            gpt型[str(d.get('題號'))] = (d.get('題型'), d.get('步數'))
    for t in T.題池(('GPT', 'GSM', '反例', '外測')):
        型, 步數 = gpt型.get(t['號'], (None, None)) if t['池'] == 'GPT' else (None, None)
        加(t['k'], t['池'], t['號'], t['文'], t['標'], t['可'], 源=t['池'], 階=int(步數) if str(步數 or '').isdigit() else None, 題型=型)
    見 = set()
    for p in sorted((MOD / '分層' / '變形卡').glob('*.jsonl')):
        if p.name == T.外測檔:
            continue
        for t in T.題池(('變形卡',), 卡檔={p.stem}):
            if t['k'] in 見:
                continue
            見.add(t['k'])
            加(t['k'], '組合測' if '組合測' in p.stem else '變形卡', t['號'], t['文'], t['標'], t['可'], 源=p.name)
    for d in 取題.開發題(標答=True):
        加(f"正版卡:{d['題號']}", '正版卡', d['題號'], d.get('題目') or '', d.get('標答'), 源='正版卡')
    import 外池
    for 半, 階, 號, q, g in 外池.切半題():
        if 半 != '開發':
            continue
        加(f'開發半:{號}', '開發半', 號, q, str(g), 源='切半.json', 階=階)
    for 來源, 號, q, g in 外池.外池題():
        加(f'外池:{號}', '外池', 號, q, str(g), 源=來源, 階=來源)
    for 號 in 尺['開發']:
        i = int(號.split('-')[1])
        m = re.search('####\\s*(-?[\\d,\\.]+)', train[i].get('answer', ''))
        加(f'隨機開發:{號}', '隨機開發', 號, train[i]['question'], m.group(1).replace(',', '') if m else '拒', 源='隨機池')
    import Kaggle兩臂
    掃 = Kaggle兩臂.掃描器()
    留 = []
    for r in 列:
        壞 = 掃.查文(r['文'])
        if 壞:
            for 類 in 壞:
                擋['掃描:' + 類, r['池']] += 1
            continue
        留.append(r)
    return (留, 擋)
_句 = re.compile('(?<=[.?!])\\s+')
_數 = re.compile('(?<![\\w.])\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?')
_旗 = {'並列': '\\b[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+\\b|\\bboth\\b', 'while': '\\bwhile\\b', 'if': '\\bif\\b', '分數': '\\b\\d+/\\d+\\b|\\b(?:half|halves|third|thirds|quarter|quarters|fourth|fifths?|sixths?|eighths?|tenths?)\\b', '比例': '\\bratio\\b|\\b\\d+\\s*:\\s*\\d+\\b|\\bfor every\\b|\\bproportion', '百分': '%|\\bpercent', '平均': '\\baverag(?:e|es|ed|ing)\\b|\\bmean\\b', '倍': '\\btwice\\b|\\bthrice\\b|\\btimes (?:as|more|less|the)\\b|\\bdouble[sd]?\\b|\\btriple[sd]?\\b', '錢': '\\$|\\bdollars?\\b|\\bcents?\\b', '時間': '\\b(?:hours?|minutes?|seconds?|days?|weeks?|months?|years?)\\b'}
_旗c = {k: re.compile(v, re.I if k not in ('並列',) else 0) for k, v in _旗.items()}
_問型 = (('幾個', '\\bhow many\\b'), ('多少', '\\bhow much\\b'), ('多久', '\\bhow long\\b'), ('多遠', '\\bhow far\\b'), ('幾歲', '\\bhow old\\b'), ('什麼', '\\bwhat\\b'), ('哪個', '\\bwhich\\b|\\bwho\\b'))

def 特徵(文):
    句們 = [s for s in _句.split(文) if s.strip()]
    問 = next((s for s in reversed(句們) if '?' in s), 句們[-1] if 句們 else '')
    問型 = next((名 for 名, p in _問型 if re.search(p, 問, re.I)), '其他')
    f = {'句數': len(句們), '數字數': len(_數.findall(文)), '問型': 問型}
    f.update({k: bool(c.search(文)) for k, c in _旗c.items()})
    return f
_停 = set('a an the of on in at to and or is was were are be her his their its it they he she s n k v x to by for with as that this there from into'.split())

class 標器:

    def __init__(self, 列們):
        import 概念詞 as K
        框 = json.loads((MOD / '介面' / '角色框架.json').read_text(encoding='utf-8'))
        核名 = [c['名'] for c in 框['核心詞']]
        self.框 = []
        文們 = [r['文'].lower() for r in 列們]
        for f in 框['框架']:
            核 = sorted({c for 式 in f.get('展開', []) for c in 核名 if re.search(re.escape(c) + '\\(', 式)})
            if f.get('動詞'):
                形 = []
                for v in f['動詞']:
                    w = v.split()
                    if not w:
                        continue
                    尾 = ''.join(('(?:\\s+\\S+){0,6}?' if x == '…' else '\\s+[A-Z][a-z]+' if x in ('A', 'B') else '\\s+(?i:' + re.escape(x) + ')' for x in w[1:]))
                    形.append('(?i:' + '|'.join(map(re.escape, K.詞形(w[0]))) + ')' + 尾)
                rx = re.compile('\\b(?:' + '|'.join(形) + ')\\b')
                self.框.append((f['名'], rx.search, 核))
            elif f.get('說法'):
                錨 = sorted({w for s in f['說法'] for w in re.findall('[a-z]{3,}', s) if w not in _停})
                if not 錨:
                    pats = [re.sub('\\b[A-Z]\\b', '[A-Z][a-z]+', re.escape(s).replace('\\ ', ' ').replace('\\(', '(?:').replace(',\\)', ',)?').replace('\\)', ')?')) for s in f['說法']]
                    rx = re.compile('|'.join(pats))
                    self.框.append((f['名'], rx.search, 核))
                    continue
                錨 = [w for w in 錨 if not any((o != w and w.startswith(o) for o in 錨))]
                頻 = {w: sum((1 for t in 文們 if re.search('\\b' + w, t))) for w in 錨}
                錨 = [w for w in 錨 if 頻[w] < 0.3 * len(文們)] or 錨
                稀 = min(錨, key=lambda w: (頻[w] or 10 ** 9, w))
                錨rx = {w: re.compile('\\b' + w, re.I) for w in 錨}
                要 = min(3, len(錨rx))

                def 判(文, 稀=稀, 錨rx=錨rx, 要=要):
                    if not 錨rx[稀].search(文):
                        return False
                    return sum((1 for w, c in 錨rx.items() if c.search(文))) >= 要
                self.框.append((f['名'], 判, 核))
        self.節 = []
        for 名 in K.節點們():
            try:
                p = K.正規(名)
                if p in ('(?:)', ''):
                    continue
                self.節.append((名, re.compile('(?<!\\w)' + p + '(?!\\w)', re.I), K))
            except Exception:
                continue
        節名 = set(K.節點們())
        組 = collections.defaultdict(list)
        for d in K._表():
            if d.get('細類') in 節名 or d.get('細類') == '節點' or (not d.get('詞')):
                continue
            try:
                組[d['概念']].append(K._行正規(d))
            except Exception:
                pass
        self.概 = []
        for 概, ps in 組.items():
            try:
                self.概.append((概, re.compile('(?<!\\w)(?:' + '|'.join(sorted(set(ps), key=len, reverse=True)) + ')(?!\\w)', re.I)))
            except re.error:
                pass

    def 標(self, r, f):
        文 = r['文']
        out = []
        for 名, 判, 核 in self.框:
            if 判(文):
                out.append('框:' + 名)
                out += ['核:' + c for c in 核]
        for 名, rx, K in self.節:
            if rx.search(文) and (not K.例外(名, 文)):
                out.append('節:' + 名)
        for 概, rx in self.概:
            if rx.search(文):
                out.append('概:' + 概)
        out += ['特:' + k for k in _旗 if f.get(k)]
        if r.get('題型'):
            out.append('型:' + str(r['題型']))
        return list(dict.fromkeys(out))

def _commit時(sha, 記={}):
    if sha not in 記:
        p = subprocess.run(['git', '-C', str(MOD), 'log', '-1', '--format=%ct', sha], capture_output=True, text=True, creationflags=無窗)
        記[sha] = int(p.stdout.strip() or 0)
    return 記[sha]

def 讀現況():
    根 = _兩臂().快取 / '跑'
    最, 覆 = ({}, {})
    for 版夾 in sorted(根.glob('*')) if 根.exists() else ():
        if not (版夾 / '版.json').exists():
            continue
        v = json.loads((版夾 / '版.json').read_text(encoding='utf-8'))
        if v.get('開關'):
            continue
        for 子 in 版夾.iterdir():
            p = 子 / '題.jsonl'
            if not p.exists():
                continue
            時 = (_commit時(v['基']), 1 if v.get('疊') else 0, p.stat().st_mtime)
            名 = (子 / '函.txt').read_text(encoding='utf-8').splitlines() if (子 / '函.txt').exists() else []
            for l in open(p, encoding='utf-8'):
                try:
                    d = json.loads(l)
                except ValueError:
                    continue
                鍵 = (d['k'], d['文'])
                rec = {'判': d.get('判'), '答': d.get('答'), '路': d.get('路'), '版': v.get('vid'), '源': f'兩臂快取/{版夾.name}/{子.name}' + (f"（匯入 {d['匯入']}）" if d.get('匯入') else ''), '時': 時}
                if 鍵 not in 最 or 時 > 最[鍵]['時']:
                    最[鍵] = rec
                if d.get('函') and (鍵 not in 覆 or 時 > 覆[鍵][0]):
                    模 = sorted({名[i].split(':')[0].split('語法模組/')[-1] for i in d['函'] if i < len(名) and '語法模組/' in 名[i]})
                    覆[鍵] = (時, 模)
    for 鍵, (_, 模) in 覆.items():
        最.setdefault(鍵, {'判': None})['覆蓋模組'] = 模
    for r in 最.values():
        r.pop('時', None)
    return 最

def _細選簽章們():
    from 分層 import 細選 as S
    卡 = S.Q.開發題()
    out = {}
    for 群, ks in S.分群(卡).items():
        h = hashlib.sha1(repr(群).encode('utf-8')).hexdigest()[:10]
        for k in ks:
            out[k] = h
    return out

def 等價(r, 簽):
    if r['號'] in 簽:
        return ('細選:' + 簽[r['號']], '細選.簽章')
    框 = '+'.join(sorted((t[2:] for t in r['概念'] if t.startswith('框:')))) or '無框'
    路 = (r.get('現況') or {}).get('路') or '無紀錄'
    return (f"路:{路}|{r['特徵']['問型']}|{框}", '路＋問型＋框架')

def _head():
    p = subprocess.run(['git', '-C', str(MOD), 'rev-parse', '--short=9', 'HEAD'], capture_output=True, text=True, creationflags=無窗)
    return p.stdout.strip()

def _套現況(r, 現):
    x = 現.get((r['k'], r['文雜']))
    舊 = (r.get('現況'), r.get('覆蓋模組'))
    r['現況'] = {k: v for k, v in (x or {}).items() if k != '覆蓋模組'} or None
    if r['現況'] and r['現況'].get('判') is None:
        r['現況'] = None
    r['覆蓋模組'] = (x or {}).get('覆蓋模組')
    return 舊 != (r['現況'], r['覆蓋模組'])

def 建(a):
    t0 = time.time()
    列們, 擋 = 載池()
    print(f'  題池 {len(列們)} 題（{time.time() - t0:.0f} 秒）；擋 {sum(擋.values())}', flush=True)
    標 = 標器(列們)
    現 = 讀現況()
    簽 = _細選簽章們()
    for r in 列們:
        r['文雜'] = 文雜(r['文'])
        r['特徵'] = 特徵(r['文'])
        r['概念'] = 標.標(r, r['特徵'])
        _套現況(r, 現)
        r['等價'], r['等價源'] = 等價(r, 簽)
        r['權限'] = '開發'
    寫(列們)
    import 取題
    摘 = 摘要(列們)
    摘.update({'建': time.strftime('%m-%d %H:%M'), 'HEAD': _head(), '秒': round(time.time() - t0), '禁止擋掉': {f'{類}|{池}': n for (類, 池), n in sorted(擋.items())}, '保留總數': {'正版卡保留': 取題.保留總數()}, '說明': '禁止集（test／盲測／驗收半／隨機驗收／封存／107 指紋）不進索引；擋掉只記計數。保留只記總數。'})
    摘要檔.write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    印摘要(摘)
    return 0

def 摘要(列們):
    池 = collections.Counter((r['池'] for r in 列們))
    判 = collections.Counter(((r['池'], (r.get('現況') or {}).get('判') or '無紀錄') for r in 列們))
    框 = collections.Counter((t for r in 列們 for t in r['概念'] if t.startswith(('框:', '核:', '特:'))))
    return {'總': len(列們), '池': dict(sorted(池.items())), '現況': {p: {j: n for (q, j), n in sorted(判.items()) if q == p} for p in sorted(池)}, '等價類數': len({r['等價'] for r in 列們}), '有覆蓋': sum((1 for r in 列們 if r.get('覆蓋模組'))), '概念': dict(sorted(框.items(), key=lambda x: -x[1]))}

def 印摘要(摘):
    print(f"索引 {摘['總']} 題（{摘.get('建', '')} HEAD {摘.get('HEAD', '')}）；等價類 {摘['等價類數']}；有覆蓋 {摘['有覆蓋']}")
    for p, n in 摘['池'].items():
        print(f"  {p:6} {n:5}  現況 {摘['現況'].get(p)}")
    if 摘.get('禁止擋掉'):
        print('  禁止擋掉（只計數）：', 摘['禁止擋掉'])
    if 摘.get('保留總數'):
        print('  保留總數：', 摘['保留總數'])

def 寫(列們):
    夾.mkdir(exist_ok=True)
    tmp = 索引檔.with_suffix('.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        for r in 列們:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    os.replace(tmp, 索引檔)

def 讀索引():
    if not 索引檔.exists():
        raise SystemExit(f'沒有索引（{索引檔}）：先跑 python -B -X utf8 工具\\題庫分類.py 建')
    return [json.loads(l) for l in open(索引檔, encoding='utf-8') if l.strip()]

def 更新(a):
    列們 = 讀索引()
    現 = 讀現況()
    if '--結果' in a:
        p = Path(a[a.index('--結果') + 1])
        版 = a[a.index('--版') + 1] if '--版' in a else '?'
        依k = {r['k']: r for r in 列們}
        T = _兩臂()
        for l in open(p, encoding='utf-8'):
            if not l.strip():
                continue
            d = json.loads(l)
            r = 依k.get(d.get('k'))
            if not r:
                continue
            j = d.get('判') or T.判(r, d.get('欄'), d.get('答'), d.get('例外'))
            現[r['k'], r['文雜']] = {**現.get((r['k'], r['文雜']), {}), '判': j, '答': d.get('答'), '路': d.get('路'), '版': 版, '源': f'結果檔/{p.name}'}
    簽 = None
    改 = 0
    for r in 列們:
        if _套現況(r, 現):
            if 簽 is None:
                簽 = _細選簽章們()
            r['等價'], r['等價源'] = 等價(r, 簽)
            改 += 1
    if 改:
        寫(列們)
    摘 = json.loads(摘要檔.read_text(encoding='utf-8')) if 摘要檔.exists() else {}
    摘.update(摘要(列們))
    摘['更新'] = time.strftime('%m-%d %H:%M')
    摘要檔.write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'更新：{改} 列現況有變（共 {len(列們)}）')
    return 0

def main(a):
    if not a:
        print(__doc__)
        return 0
    c, a = (a[0], a[1:])
    if c == '建':
        return 建(a)
    if c == '更新':
        return 更新(a)
    if c == '看':
        印摘要(json.loads(摘要檔.read_text(encoding='utf-8')))
        return 0
    if c == '查':
        for r in 讀索引():
            if r['k'] == a[0]:
                print(json.dumps(r, ensure_ascii=False, indent=1))
                return 0
        print('索引沒有', a[0])
        return 1
    print(__doc__)
    return 2
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
