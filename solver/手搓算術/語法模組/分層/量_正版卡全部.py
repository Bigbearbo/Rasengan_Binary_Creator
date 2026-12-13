# -*- coding: utf-8 -*-
import sys, json, re, glob, collections, traceback
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
if __name__ == '__main__' and '__快驗題' not in globals() and (not any((a.startswith('--只題') for a in sys.argv[1:]))) and (not any((a in ('--help', '-h', '/?', '--說明') for a in sys.argv[1:]))):
    sys.path.insert(0, '__internal__/團隊系統')
    import 鎖版跑 as _鎖版跑
    _鎖版跑.自動鎖(__file__)
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
from 分層 import 轉換層 as C
卡夾 = G / '正版卡'
檔 = [卡夾 / '正版卡_共用.jsonl'] + sorted(map(Path, glob.glob(str(卡夾 / '批次*_寫手A.jsonl'))))
R = {}
來源 = {}
for f in 檔:
    for l in f.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        x = json.loads(l)
        if x['題號'] in R:
            continue
        R[x['題號']] = x
        來源[x['題號']] = f.stem
if __name__ != '__main__' and globals().get('__spec__') is not None:
    raise ImportError('量_正版卡全部.py 是量測腳本，不能 import（會跑全量蓋結果檔）；單題請用命令列 --只題=…')
if __name__ == '__main__' and any((a in ('--help', '-h', '/?', '--說明') for a in sys.argv[1:])):
    raise SystemExit('用法：python -B -X utf8 分層/量_正版卡全部.py --只問未知 --方言 [--只題=train-X,…] [--執行器] [--標籤=…]\n線長單題檢查用 --只題；不要無參數跑（會重寫全量結果）。旗標說明看本檔開頭註解。')
if __name__ == '__main__' and '__快驗題' not in globals():
    sys.path.insert(0, '__internal__/團隊系統')
    from 排程守門 import 守門 as _守門
    _局部 = any((a.startswith('--只題') for a in sys.argv))
    _等 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--最多等分=')), None)
    sys.argv = [a for a in sys.argv if not a.startswith('--最多等分=')]
    try:
        _守門('量_正版卡全部', '量_正版卡全部 ' + ' '.join(sys.argv[1:])[:60], mb=350 if _局部 else 450, 分=1 if _局部 else 4, 重=not _局部, **{'最多等分': float(_等)} if _等 else {})
    except SystemExit as _e:
        print(f'量_正版卡全部：排程沒排到，沒跑、沒寫結果檔（exit 3）：{_e}', file=sys.stderr, flush=True)
        raise SystemExit(3)
import os as _os, time as _time
跑號 = _os.environ.get('量跑號') or f"{_time.strftime('%m%d_%H%M%S')}_{_os.getpid()}"

def _版資訊():
    try:
        if '__internal__/團隊系統' not in sys.path:
            sys.path.append('__internal__/團隊系統')
        import 鎖版跑
        return 鎖版跑.版資訊(__file__)
    except Exception as e:
        return {'錯': type(e).__name__}

def _出夾():
    d = Path(__file__).resolve().parent
    if any((a.startswith('--只題') for a in sys.argv)):
        d = d / '局部結果'
        d.mkdir(exist_ok=True)
    return d
覆寫 = '--不要所求覆寫' not in sys.argv and '--只問未知' in sys.argv
if 覆寫:
    sys.path.insert(0, str(卡夾))
    import 所求覆寫 as _覆
    for _k, _新 in _覆.載入().items():
        if _k in R and (not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源[_k])):
            R[_k] = dict(R[_k], 卡=list(_新), 所求覆寫=True)
補行 = '--不要事實補行' not in sys.argv and '--只問未知' in sys.argv
if 補行:
    sys.path.insert(0, str(卡夾))
    import 事實補行 as _補
    for _k, _新 in _補.載入(R, 來源).items():
        R[_k] = dict(R[_k], 卡=list(_新), 事實補行=True)
假設 = '--不要假設情境' not in sys.argv and '--只問未知' in sys.argv
if 假設:
    sys.path.insert(0, str(卡夾))
    import 假設情境 as _假
    for _k, _新 in _假.載入().items():
        if _k in R and (not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源[_k])):
            R[_k] = dict(R[_k], 卡=list(_新), 假設情境=True)
    from 分層 import 量綱鏈 as _鏈假
卡檔 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--卡檔=')), None)
卡檔期望, 卡檔來源 = ({}, {})
if 卡檔:
    _撞 = []
    for _l in Path(卡檔).read_text(encoding='utf-8').splitlines():
        if _l.strip():
            _x = json.loads(_l)
            _k = _x['題號']
            if '期望' in _x:
                if _k in R or re.match('(train|test)-\\d+$', _k) or (not _k.startswith('變形-')):
                    _撞.append(_k)
                    continue
                R[_k] = {'題號': _k, '卡': list(_x['卡']), '外部卡': True}
                來源[_k] = '卡檔_' + Path(卡檔).stem
                卡檔期望[_k] = str(_x['期望']).strip()
                卡檔來源[_k] = '卡檔：' + Path(卡檔).name
            elif _k in R and (not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源[_k])):
                R[_k] = dict(R[_k], 卡=list(_x['卡']), 外部卡=True)
                卡檔來源[_k] = '卡檔：' + Path(卡檔).name
    if _撞:
        raise SystemExit(f"--卡檔 {Path(卡檔).name}：有「期望」欄的變形卡用了真題號或沒用 變形- 開頭（{'、'.join(_撞[:10])}）。變形卡題號請用 變形-xxx 開頭（例 變形-2859a），別借真題號，不然結果會被拿去跟真題標答比。")
老實 = '--只問未知' in sys.argv and '--算式卡' not in sys.argv
if 老實:
    sys.path.insert(0, str(卡夾 / '老實卡'))
    import 產老實卡 as _老
    for _k, _r in _老.載入().items():
        if _k in R and _r.get('卡') and (_r.get('算式卡雜湊') == _老.雜湊(R[_k]['卡'])) and (not any((R[_k].get(_f) for _f in ('所求覆寫', '事實補行', '假設情境', '外部卡')))):
            R[_k] = dict(R[_k], 卡=list(_r['卡']), 算式卡=list(R[_k]['卡']), 老實狀=_r['老實狀'])
換手 = '--不要事實換手' not in sys.argv and '--只問未知' in sys.argv
if 換手:
    from 分層 import 事實換手 as _換
    for _k, (_新, _記) in _換.載入(R, lambda k: bool(re.match('批次(0*2|2[5-9]|3[0-2])_', 來源[k]))).items():
        R[_k] = dict(R[_k], 卡=list(_新), 事實換手=_記)
if '--不要A2量詞引用' not in sys.argv and '--只問未知' in sys.argv:
    from 分層 import 量詞引用 as _量詞
    for _k, (_新, _記) in _量詞.載入(R, lambda k: bool(re.match('批次(0*2|2[5-9]|3[0-2])_', 來源[k]))).items():
        R[_k] = dict(R[_k], 卡=list(_新), 量詞引用=_記)
if '--只問未知' in sys.argv:
    from 分層 import 兩單位合併 as _兩單
    for _k, (_新, _記) in _兩單.載入(R, lambda k: bool(re.match('批次(0*2|2[5-9]|3[0-2])_', 來源[k]))).items():
        R[_k] = dict(R[_k], 卡=list(_新), 兩單位合併=_記)
if '--只問未知' in sys.argv and '--不要猜測補位' not in sys.argv:
    from 分層 import 猜測補位 as _猜
    for _k, (_新, _記) in _猜.載入(R, lambda k: bool(re.match('批次(0*2|2[5-9]|3[0-2])_', 來源[k]))).items():
        R[_k + '#猜'] = dict(R[_k], 題號=_k + '#猜', 猜測補位=_記, 卡=list(_新))
        來源[_k + '#猜'] = 來源[_k]
只題 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--只題=')), None)
標籤 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--標籤=')), None)
if 只題:
    _留 = set(只題.split(','))
    _留 |= {_x + '#猜' for _x in _留}
    R = {k: v for k, v in R.items() if k in _留}
    來源 = {k: v for k, v in 來源.items() if k in _留}
import hashlib as _h
輸入清單 = {'檔': {f.name: _h.sha256(f.read_bytes()).hexdigest()[:16] for f in 檔}, '卡': {k: _h.sha256(json.dumps(v['卡'], ensure_ascii=False).encode('utf-8')).hexdigest()[:12] for k, v in R.items()}}

def 標答表():
    t = {}
    for i, l in enumerate((G / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl').read_text(encoding='utf-8').splitlines()):
        if not l.strip():
            continue
        d = json.loads(l)
        a = d.get('answer', '')
        m = re.search('####\\s*(-?[\\d,\\.]+)', a)
        t[d.get('id') or f'train-{i}'] = m.group(1).replace(',', '') if m else None
    return t

def 拒因大類(reason):
    s = str(reason or '')
    s = re.sub('\\d+(\\.\\d+)?', 'N', s)
    s = re.sub('[（(].*?[）)]', '', s)
    return s[:40]

def 正規尾(line):
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    if s2 != s and (not re.search('[\\"」]\\s*$', s2)):
        return s2.rstrip('. ') + '. 出處（無）'
    return line
正規 = '--原樣' not in sys.argv
翻 = '--不翻譯' not in sys.argv
if 翻:
    from 分層 import 正版卡翻譯 as T
方言路 = '--方言' in sys.argv
if 方言路:
    from 分層 import 方言 as 方
只問 = '--只問未知' in sys.argv
照參 = '--照參考算法' in sys.argv
if 只問:
    from 分層 import 拆所求 as S
    from 分層 import 量綱鏈 as L, 動詞量 as V, 帳本反解 as B, 差額 as D
    from 分層 import 所求主人守門 as _所主
    from 分層 import 量綱鏈品項守門 as _品項
    D.比較嚴分邊 = '--不要R6E比較分邊' not in sys.argv
翻名走翻譯 = 只問 and '--不要A1二十翻譯名走翻譯路' not in sys.argv
防漏 = 只問 and '--不要只問防漏' not in sys.argv
_算子字 = re.compile('\\b(?:add|sub|mul|div|neg|count|ceil|floor|round|max|min|subset)\\s*\\(')
_算子概念 = {'加', '減', '乘', '除', '負', '個數', '上取整', '下取整', '四捨五入', '最大', '最小', '子集比例'}
防漏帳 = {}
防漏換 = {}
_算子英 = {'add', 'sub', 'mul', 'div', 'neg', 'count', 'ceil', 'floor', 'round', 'max', 'min', 'subset'}

def 所求漏算式(ps):
    from 分層 import 正版卡翻譯 as _T

    def 含問(z):
        if isinstance(z, dict):
            return any((含問(y) for y in z.get('參數', [])))
        if isinstance(z, list):
            return any((含問(y) for y in z))
        if isinstance(z, _T.呼):
            return any((含問(y) for y in z))
        return str(z).strip() in ('?', '？')

    def 漏(z):
        if isinstance(z, dict):
            子 = z.get('參數', [])
            if z.get('概念') in _算子概念 and any((isinstance(y, (dict, list)) and 含問(y) for y in 子)):
                return True
            return any((漏(y) for y in 子))
        if isinstance(z, _T.呼):
            if z.名 in _算子英 and any((isinstance(y, _T.呼) and 含問(y) for y in z)):
                return True
            return any((漏(y) for y in z))
        if isinstance(z, list):
            return any((漏(y) for y in z))
        return False
    for p in ps or []:
        if isinstance(p, str):
            raw = p.strip()
            if not raw.startswith('ask('):
                continue
            try:
                body = raw[:J._body_end(raw)]
                t = _T._切(body)
            except Exception:
                t = None
            if t is None or not isinstance(t, _T.呼):
                if _算子字.search(raw.split('"')[0][4:]):
                    return 'ask 讀不進、裡面有算子：' + raw[:80]
                continue
            if 漏(t):
                return 'ask 裡還有算式：' + body[:80]
        elif isinstance(p, dict) and p.get('概念') == '問題' and 漏(p.get('參數', [])):
            return 'ask 裡還有算式算子（解析後）'
    return None

def 老實等價(原, 翻行, 拆後):
    m = re.match('\\s*ask\\(((?:have|rate)\\([^()]*\\))\\)', next((l for l in 拆後 if l.lstrip().startswith('ask(')), ''))
    if not m:
        return None
    補 = [l for l in 拆後 if l not in 翻行 and (not l.lstrip().startswith('ask('))]
    out, 換了 = ([], False)
    for l in 原:
        a = re.match('^(\\s*)ask\\((.*)\\)(\\s*\\.?\\s*(?:\\".*|#.*)?)$', l)
        if a and (not 換了):
            out.append(f'{a.group(1)}ask({m.group(1)}){a.group(3)}')
            換了 = True
        else:
            out.append(l)
    return out + 補 if 換了 else None
前處理版本 = 'v3-11-30'
import copy, hashlib

def 代回(ls):
    參 = [l for l in ls if l.lstrip().startswith('參考算法(')]
    ls = [l for l in ls if not l.lstrip().startswith('參考算法(')]
    if not 照參 or not 參:
        return (ls, None)
    m = re.match('\\s*參考算法\\((.*)\\)\\s*(#\\s*\\d+)?\\s*$', 參[-1])
    if not m:
        return (ls, '參考算法行讀不了')
    for k, l in enumerate(ls):
        a = re.match('(\\s*)ask\\((.*)\\)(\\s*\\.?\\s*(?:\\".*|#.*)?)$', l)
        if a:
            ls[k] = f'{a.group(1)}ask({m.group(1)}){a.group(3)}'
            return (ls, '代回')
    return (ls, '沒有 ask 行')

def _凍(x):
    if isinstance(x, dict):
        return ('__d', tuple(((k, _凍(v)) for k, v in x.items())))
    if isinstance(x, list):
        return ('__l', tuple((_凍(v) for v in x)))
    return x

def _化(x):
    if isinstance(x, tuple) and len(x) == 2 and (x[0] == '__d'):
        return {k: _化(v) for k, v in x[1]}
    if isinstance(x, tuple) and len(x) == 2 and (x[0] == '__l'):
        return [_化(v) for v in x[1]]
    return x
前 = {}
用方言 = {}

def 算式缺數(ls):

    def 數葉(z, 出):
        if isinstance(z, dict):
            for y in z.get('參數', []):
                數葉(y, 出)
        elif isinstance(z, list):
            for y in z:
                數葉(y, 出)
        elif isinstance(z, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', z.strip()):
            t = z.strip().lstrip('$-').replace(',', '')
            try:
                出.add(F(t[:-1]) / 100 if t.endswith('%') else F(t))
            except Exception:
                pass
    try:
        ps = J.parse(list(ls))
    except Exception:
        return set()
    問數, 事數 = (set(), set())
    for p in ps:
        數葉(p, 問數 if p.get('概念') == '問題' else 事數)
    return {v for v in 問數 - 事數 if v not in (1, 100)}

def 前處理(x):
    鍵 = (hashlib.sha256(json.dumps(x['卡'], ensure_ascii=False).encode('utf-8')).hexdigest()[:16], 前處理版本, 正規, 翻, 只問, 照參, 方言路)
    if 鍵 in 前:
        return 前[鍵]
    r = {}
    原, r['代回'] = 代回(list(x['卡']))
    尾 = [正規尾(l) for l in 原] if 正規 else 原
    r['方'] = 用方言[x['題號']] = False
    老等 = None
    try:
        ls = T.翻(list(尾)) if 翻 else list(尾)
        r['拆卡'] = None
        if 只問:
            缺 = 算式缺數(ls)
            翻行 = list(ls)
            ls, _, r['拆卡'] = S.拆卡(ls)
            if 防漏 and r['拆卡'] == '拆好' and (not 缺) and (not x.get('老實狀')):
                老等 = 老實等價(原, 翻行, ls)
            if r['拆卡'] == '拆好' and 缺:
                r['拆卡'] = '拆不了'
                r['缺數'] = sorted((str(v) for v in 缺))
            if x.get('老實狀') in ('拆好', '模型補'):
                r['拆卡'] = '拆好'
            elif 翻名走翻譯 and x.get('外部卡') and (r['拆卡'] == '已是求什麼') and any((str(l).lstrip().startswith('ask(') and '·' in str(l) for l in 原)):
                r['拆卡'] = '拆好'
        if 方言路 and (not 只問 or r['拆卡'] == '已是求什麼'):
            r['方'] = 用方言[x['題號']] = True
            r['主'] = 方.讀卡([str(l) for l in 原])
        else:
            r['主'] = J.parse(ls)
    except Exception as e:
        r['主'] = None
        r['例外'] = f'{type(e).__name__}: {str(e)[:80]}'
    if 只問:

        def _動(尾):
            v, _ = V.正規(list(尾))
            v = T.翻(v) if 翻 else v
            v, _, 狀 = S.拆卡(v)
            return (J.parse(v), 狀)
        try:
            r['動'], r['動狀'] = _動(尾)
        except Exception as e:
            r['動'] = None
        try:
            r['帳'], _, r['帳狀'] = S.拆卡(list(尾))
        except Exception:
            r['帳'] = None
        if 老等:
            老尾 = [正規尾(l) for l in 老等] if 正規 else list(老等)
            try:
                舊帳, 舊動 = (r.get('帳'), r.get('動'))
                r['帳'], _, r['帳狀'] = S.拆卡(list(老尾))
                r['動'], r['動狀'] = _動(老尾)
                if r['帳'] != 舊帳:
                    r['帳換'] = '老實等價'
                    防漏換.setdefault(x['題號'], []).append('帳')
                if r['動'] != 舊動:
                    r['動換'] = '老實等價'
                    防漏換.setdefault(x['題號'], []).append('動')
            except Exception:
                pass
    前[鍵] = _凍(r)
    return 前[鍵]

def 取(x, 欄):
    return _化(前處理(x)).get(欄)
_起字 = {'起', 'start', 'before', 'initially', 'initial', 'original', 'originally', 'beginning', 'begin', 'at first', 'at the start'}
_末字 = {'末', '現在', 'end', 'now', 'after', 'current', 'currently', 'left', 'remaining', 'final', 'finally', 'in the end', 'at the end'}

def 無事件現成(ps, 值):
    try:
        if ps and isinstance(ps[0], str):
            ps = J.parse(list(ps))
        問 = [p for p in ps if p.get('概念') == '問題']
        if len(問) != 1 or not 問[0].get('參數') or (not isinstance(問[0]['參數'][0], dict)):
            return False
        q = 問[0]['參數'][0]
        qa = q.get('參數', [])
        if q.get('概念') != '擁有' or len(qa) != 4 or (not all((isinstance(a, str) for a in qa))):
            return False
        主, 物, _, 時 = [a.strip().lower() for a in qa]
        if not re.fullmatch("[a-z][a-z' .-]*", 主) or 主 == '名值':
            return False

        def 字(z, 出):
            if isinstance(z, dict):
                for y in z.get('參數', []):
                    字(y, 出)
            elif isinstance(z, list):
                for y in z:
                    字(y, 出)
            elif isinstance(z, str):
                出.add(z.strip().lower())
            return 出
        提到 = re.compile('(?:^|[\\s·])' + re.escape(主) + '(?:$|[\\s·])')

        def 純帳(p):
            a = p.get('參數', [])
            return p.get('概念') == '擁有' and len(a) == 4 and all((isinstance(v, str) for v in a)) and (a[0].strip().lower() == 主) and (a[3].strip().lower() in _起字 | _末字) and re.fullmatch('\\$?-?\\d[\\d,]*(\\.\\d+)?', a[2].strip())
        for p in ps:
            if p.get('概念') == '未讀':
                return False
            if p.get('概念') != '問題' and any((提到.search(w) for w in 字(p, set()))) and (not 純帳(p)):
                return False
        同 = [p for p in ps if 純帳(p) and p['參數'][1].strip().lower() == 物]
        if len(同) != 1 or F(str(同[0]['參數'][2]).replace(',', '').replace('$', '')) != F(str(值)):
            return False
        t = 同[0]['參數'][3].strip().lower()
        return t == 時 or {t, 時} <= _起字 | _末字
    except Exception:
        return False

def 跑(f, x, 欄, 名):
    if '--不要S原卡守門' not in sys.argv:
        __import__('說式').原卡 = tuple(map(str, x['卡']))
    ps = 取(x, 欄)
    if ps is None:
        d = _化(前處理(x))
        return {'status': 'crash', 'reason': f"解析或程式例外：{d.get('例外', 名)}"}
    if 假設:
        _鏈假.式內數算寫了 = bool(x.get('假設情境'))
    if 防漏:
        _d = _化(前處理(x))
        _狀 = _d.get({'帳': '帳狀', '動': '動狀'}.get(欄, ''))
        漏 = '拆不了：' + 欄 + '欄 ask 裡的算式拿不掉（跟主欄一樣）' if _狀 == '拆不了' and _d.get('拆卡') == '拆好' else None
        _看 = [l for l in map(str, x['卡']) if not l.lstrip().startswith('參考算法(')] if 欄 == '主' and 用方言.get(x.get('題號')) else ps
        if not 漏 and (why := 所求漏算式(_看)):
            漏 = '只問防漏：' + why
        if 漏:
            防漏帳.setdefault(x.get('題號'), []).append([名, 欄, 漏[:100]])
            if (_帳 := globals().get('_守帳')) is not None:
                _帳.記('只問防漏', None, 漏, 積木=名)
            return {'status': '拒', 'reason': 漏}
    try:
        r = f(copy.deepcopy(ps))
        if 只問 and isinstance(r, dict) and (r.get('status') == 'ok'):
            from 分層 import 問差單位守門 as _差單
            r = _所主.守結果(取(x, '帳'), r, list(map(str, x['卡'])))
            r = _差單.守結果(list(map(str, x['卡'])), r)
            from 分層 import 答案核對守門 as _核
            r = _核.守結果(取(x, '帳'), list(map(str, x['卡'])), r)
            from 分層 import 末帳拿走守門 as _末拿
            r = _末拿.守結果(list(map(str, x['卡'])), r)
        if 只問 and isinstance(r, dict) and (r.get('status') == 'ok'):
            r = _品項.守結果(ps, r)
        if 只問 and r.get('status') == 'ok' and isinstance(r.get('式'), str) and (len(r['式'].split()) == 1) and (not 無事件現成(ps, r.get('value'))):
            return {'status': '拒', 'reason': '現成數：答案就是卡上直接寫的一個數，沒有經過任何運算'}
        return r
    except Exception as e:
        return {'status': 'crash' if 欄 == '主' else '拒', 'reason': f'{名}例外：{type(e).__name__}: {str(e)[:80]}'}
_每題耗時 = {}
_原跑 = 跑
通報池 = {}

def 跑(f, x, 欄, 名):
    _t = _time.perf_counter()
    C.通報錄.clear()
    try:
        return _原跑(f, x, 欄, 名)
    finally:
        _k = x.get('題號')
        for _b in list(C.通報錄):
            通報池.setdefault(_k, {}).setdefault(_b['通報答'], _b.get('通報族'))
        C.通報錄.clear()
        _每題耗時[_k] = _每題耗時.get(_k, 0.0) + (_time.perf_counter() - _t) * 1000
拆狀題 = {k: _化(前處理(x)).get('拆卡') for k, x in R.items()} if 只問 else {}
代狀題 = {k: _化(前處理(x)).get('代回') for k, x in R.items()} if 照參 else {}
拆狀定 = dict(collections.Counter((v for v in 拆狀題.values())))
代狀定 = dict(collections.Counter((v for v in 代狀題.values() if v)))
out = {}
推測題, 推測失敗 = ({}, {})
for 名, 開 in (('嚴', None), ('寬', C.寬), ('全功能', C.全功能)):
    out[名] = {k: 跑(lambda ps, 開=開, k=k: C.答(ps, 開=開, **{'行守門': C.層守門(ps)} if 用方言.get(k) else {}), x, '主', '程式腦') for k, x in R.items()}
層因 = collections.defaultdict(dict)

def _記(k, 名, r):
    if r.get('status') != 'ok':
        層因[k][名] = str(r.get('reason', ''))[:160]
倉鼠核心 = '--不要倉鼠核心' not in sys.argv
if 倉鼠核心:
    if 只問:
        if '--倉鼠核心' in sys.argv:
            print('倉鼠核心：只問未知模式不接（原卡 ask 裡的算式會漏給倉鼠），不出欄')
    else:
        sys.path.insert(0, str(G.parent.parent / '倉鼠' / '詞層'))
        import 雙核守門 as _鼠核
        out['全功能＋倉鼠核心'] = {k: _鼠核.雙核(list(x['卡']), out['全功能'][k], 照參) for k, x in R.items()}
if 只問:
    res = dict(out['全功能'])
    R6F = '--不要R6F守門' not in sys.argv
    if R6F:
        from 分層 import 問句守門 as _QG
        for k, x in R.items():
            if res[k].get('status') == 'ok' and (why := _QG.守門C(x.get('卡'), res[k])):
                res[k] = {'status': '拒', 'reason': why}
    for k in R:
        _記(k, '全功能', res[k])
    _試頭 = ('解不出',) if '--不要沒有率試量綱' in sys.argv else ('解不出', '沒有這個率', '沒有這個帳')
    for k, x in R.items():
        if res[k].get('status') != 'ok' and str(res[k].get('reason', '')).startswith(_試頭):
            r = 跑(L.答, x, '主', '量綱鏈')
            _記(k, '量綱鏈', r)
            res[k] = r if r.get('status') == 'ok' else res[k]
    out['全功能＋量綱鏈'] = res

    def _動(ps):
        r = C.答(copy.deepcopy(ps), 開=C.全功能)
        if r.get('status') != 'ok':
            r = L.答(copy.deepcopy(ps))
        if r.get('status') == 'ok' and (why := V.不可信(ps, r.get('value'))):
            r = {'status': '拒', 'reason': '動詞量：' + why}
        if r.get('status') == 'ok' and '--不要缺積木分攤' not in sys.argv:
            from 分層.分攤 import 有分攤句
            if 有分攤句((p.get('原文') for p in ps if isinstance(p, dict))):
                r = {'status': '拒', 'reason': '動詞量：有分攤句（split／share … with），交給分攤'}
        if R6F and r.get('status') == 'ok' and (why := _QG.守門C(None, r)):
            r = {'status': '拒', 'reason': '動詞量：' + why}
        return r
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(_動, x, '動', '動詞量')
            _記(k, '動詞量', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='動詞量')
    out['全功能＋量綱鏈＋動詞量'] = res
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(B.答, x, '帳', '帳本反解')
            _記(k, '帳本反解', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='帳本反解')
    out['全功能＋量綱鏈＋動詞量＋帳本反解'] = res
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(D.答, x, '動', '差額')
            _記(k, '差額', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='差額')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額'] = res
    from 分層 import 名稱對齊 as N
    L.逐項合計開 = '--不要A2逐項合計' not in sys.argv

    def _齊(ps):
        ps2, 記 = N.對齊(ps)
        if not 記:
            return {'status': '拒', 'reason': '名稱對齊：沒有可對的'}
        r = _動(ps2)
        if r.get('status') != 'ok':
            r = D.答(copy.deepcopy(ps2))
        if r.get('status') != 'ok' and L.逐項合計開:
            r2 = L.逐項合計(copy.deepcopy(ps2))
            r = r2 if r2.get('status') == 'ok' else r
        return dict(r, 對齊=記) if r.get('status') == 'ok' else r
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(_齊, x, '動', '名稱對齊')
            _記(k, '名稱對齊', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='名稱對齊')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊'] = res
    from 分層 import 守恆帳本 as H, 兩層組式 as Z
    from 分層 import 時點加總守門 as _TG
    Z = _TG.包模組(Z)
    H.負餘額守門 = '--不要帳本負餘額' not in sys.argv
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(H.答, x, '帳', '守恆帳本')
            _記(k, '守恆帳本', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='守恆帳本')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本'] = res
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(Z.答, x, '帳', '家族合計')
            _記(k, '家族合計', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='家族合計')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計'] = res
    from 分層 import 骨架組合 as K
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(K.答, x, '帳', '骨架組合')
            _記(k, '骨架組合', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='骨架組合')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計＋骨架組合'] = res
    from 分層 import 中間量展開 as M

    def _展(lines):
        try:
            l2, 記 = M.展開(list(lines))
        except M.拒 as e:
            return {'status': '拒', 'reason': str(e)}
        if not 記:
            return {'status': '拒', 'reason': '中間量展開：沒有可展開的（引用找不到定義）'}
        本 = M.所求是具名量(l2, 記)
        if 本 is not None and 本.get('未用'):
            return {'status': '拒', 'reason': '中間量展開：所求是具名量，但有事實沒用到（' + '、'.join(本['未用'][:3]) + '）'}
        if 本 is not None:
            return M.所求答(本, 記)
        try:
            ps2 = J.parse(T.翻(list(l2)) if 翻 else list(l2))
        except Exception as e:
            ps2 = None
        試 = []
        if ps2 is not None:
            試 += [('程式腦', lambda: _動(copy.deepcopy(ps2))), ('名稱對齊', lambda: _齊(copy.deepcopy(ps2))), ('差額', lambda: D.答(copy.deepcopy(ps2)))]
        試 += [('守恆帳本', lambda: H.答(list(l2))), ('家族合計', lambda: Z.答(list(l2)))]
        因 = []
        for 名, f in 試:
            try:
                r = f()
            except Exception as e:
                因.append(f'{名}例外')
                continue
            if r.get('status') == 'ok':
                return dict(r, 展開=記, 展開後積木=名)
            因.append(str(r.get('reason', ''))[:40])
        return {'status': '拒', 'reason': '中間量展開後仍拒：' + '｜'.join(因[:3])}
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok' and M.有中間量(取(x, '帳') or []):
            r = 跑(_展, x, '帳', '中間量展開')
            _記(k, '中間量展開', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='中間量展開')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計＋骨架組合＋中間量展開'] = res
    from 分層 import 問句合計 as QS
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(QS.答, x, '帳', '問句合計')
            _記(k, '問句合計', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='問句合計')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計＋骨架組合＋中間量展開＋問句合計'] = res
    from 分層 import 問句改所求 as QR
    res = dict(res)
    for k, x in R.items():
        if res[k].get('status') != 'ok':
            r = 跑(QR.答, x, '帳', '問句改所求')
            _記(k, '問句改所求', r)
            if r.get('status') == 'ok':
                res[k] = dict(r, 積木='問句改所求')
    out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計＋骨架組合＋中間量展開＋問句合計＋問句改所求'] = res
    if '--不要R5每份' not in sys.argv:
        from 分層 import 問句每份 as QP
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QP.答, x, '帳', '問句每份')
                _記(k, '問句每份', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='問句每份')
        out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計＋骨架組合＋中間量展開＋問句合計＋問句改所求＋問句每份'] = res
    if '--不要R6B比例鏈' not in sys.argv:
        from 分層 import 比例鏈 as QB
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QB.答, x, '帳', '比例鏈')
                _記(k, '比例鏈', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='比例鏈')
        out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計＋骨架組合＋中間量展開＋問句合計＋問句改所求＋問句每份＋比例鏈'] = res
    if '--不要R6A差多' not in sys.argv:
        from 分層 import 問句差多 as QD
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QD.答, x, '帳', '問句差多')
                _記(k, '問句差多', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='問句差多')
        out[list(out)[-1] + '＋問句差多'] = res
    R7H = '--不要R7H方程反推' not in sys.argv
    if R7H:
        from 分層 import 方程反推 as EQ, 問句每份 as _QP, 比例鏈 as _QB, 問句差多 as _QD

        def _解析後(f):

            def g(l2):
                return f(J.parse(T.翻(list(l2)) if 翻 else list(l2)))
            return g
        _試們 = [('守恆帳本', H.答, '全'), ('家族合計', Z.答, '全'), ('問句合計', QS.答, '全'), ('問句改所求', QR.答, '全'), ('問句每份', _QP.答, '全'), ('比例鏈', _QB.答, '全'), ('問句差多', _QD.答, '全'), ('問句差多', _QD.答, '左'), ('程式腦', _解析後(lambda ps: _動(copy.deepcopy(ps))), '全'), ('名稱對齊', _解析後(lambda ps: _齊(copy.deepcopy(ps))), '全'), ('差額', _解析後(lambda ps: D.答(copy.deepcopy(ps))), '全')]
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok' and any(('equation(' in str(l) for l in 取(x, '帳') or [])):
                r = 跑(lambda ls: EQ.答(ls, _試們), x, '帳', '方程反推')
                _記(k, '方程反推', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='方程反推')
        out[list(out)[-1] + '＋方程反推'] = res
    C反解 = '--不要C反解一次' not in sys.argv
    if C反解 and R7H:
        from 分層 import 反解一次 as QC1
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok' and (not any(('equation(' in str(l) for l in 取(x, '帳') or []))):
                r = 跑(lambda ls: QC1.答(ls, _試們), x, '帳', '反解一次')
                _記(k, '反解一次', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='反解一次')
        out[list(out)[-1] + '＋反解一次'] = res
    R7G = '--不要R7G多步' not in sys.argv
    if R7G:
        from 分層 import 多步換算 as QG7
        QG7.可選 = '--R7G排除' not in sys.argv
        QG7.同類守門 = '--R7G無同類守門' not in sys.argv
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QG7.答, x, '主', '多步換算')
                _記(k, '多步換算', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='多步換算')
        out[list(out)[-1] + '＋多步換算'] = res
    if '--R8I合後鏈' in sys.argv:
        from 分層 import 合後鏈 as QI8
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QI8.答, x, '主', '合後鏈')
                _記(k, '合後鏈', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='合後鏈')
        out[list(out)[-1] + '＋合後鏈'] = res
    if '--不要R8K' not in sys.argv:
        from 分層 import 剩餘子類 as QK1, 合計子類 as QK2
        res = dict(res)
        for k, x in R.items():
            for 名K, QK in (('剩餘子類', QK1), ('合計子類', QK2)):
                if res[k].get('status') == 'ok':
                    break
                r = 跑(QK.解, x, '帳', 名K)
                _記(k, 名K, r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木=名K)
        out[list(out)[-1] + '＋R8K'] = res
    if '--不要缺積木取餘' not in sys.argv and R7H:
        from 分層 import 取餘 as QM
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(lambda ls: QM.答(ls, _試們), x, '帳', '取餘')
                _記(k, '取餘', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='取餘')
        out[list(out)[-1] + '＋取餘'] = res
    if '--不要缺積木折扣' not in sys.argv:
        from 分層 import 折扣 as QZ
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QZ.答, x, '帳', '折扣')
                _記(k, '折扣', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='折扣')
        out[list(out)[-1] + '＋折扣'] = res
    if '--不要缺積木分攤' not in sys.argv:
        from 分層 import 分攤 as QF
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QF.答, x, '帳', '分攤')
                _記(k, '分攤', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='分攤')
        out[list(out)[-1] + '＋分攤'] = res
    if '--不要缺積木百分比補集' not in sys.argv:
        from 分層 import 百分比補集 as QPB
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QPB.答, x, '帳', '百分比補集')
                _記(k, '百分比補集', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='百分比補集')
        out[list(out)[-1] + '＋百分比補集'] = res
    if '--不要缺積木加班分段' not in sys.argv:
        from 分層 import 加班分段 as QOT
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QOT.答, x, '帳', '加班分段')
                _記(k, '加班分段', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='加班分段')
        out[list(out)[-1] + '＋加班分段'] = res
    if '--不要缺積木分段計價' not in sys.argv:
        from 分層 import 分段計價 as QSP
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QSP.答, x, '帳', '分段計價')
                _記(k, '分段計價', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='分段計價')
        out[list(out)[-1] + '＋分段計價'] = res
    if '--不要缺積木其餘' not in sys.argv:
        from 分層 import 其餘 as QRS
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(QRS.答, x, '帳', '其餘')
                _記(k, '其餘', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='其餘')
        out[list(out)[-1] + '＋其餘'] = res
    if True:
        from 分層 import 目標需時 as QNT
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(lambda ls: QNT.答(ls) or {'status': '拒', 'reason': '目標需時：不適用'}, x, '帳', '目標需時')
                _記(k, '目標需時', r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木='目標需時')
        out[list(out)[-1] + '＋目標需時'] = res
    from 分層 import 補集計數 as QBJ, 比例賣出收入 as QBS, 倍數合計 as QBM, 導出成員合計 as QDC
    from 分層 import 給出份額購買 as QGF, 倍前分項 as QBQ, 比例抽出合計 as QBC
    from 分層 import 容器取整 as QRQ, 目標差額 as QMC
    from 分層 import 子集兩價 as QZJ, 每人時薪合計 as QMR, 單份量鏈 as QDF
    from 分層 import 轉售利潤 as QZS, 兩人收入差 as QLS, 用量換件合計 as QYJ
    from 分層 import 花後剩反解 as QHS, 分段稅 as QFS, 百分比增幅 as QBZ
    from 分層 import 加薪後累計 as QJX, 逐層剩餘分配 as QZC, 合資剩錢平分 as QHZ
    from 分層 import 時段推算合計 as QSD
    from 分層 import 加班反解 as QJF
    from 分層 import 狀態取最後時點 as QZM
    for _名, _模 in (('補集計數', QBJ), ('比例賣出收入', QBS), ('倍數合計', QBM), ('導出成員合計', QDC), ('給出份額購買', QGF), ('倍前分項', QBQ), ('比例抽出合計', QBC), ('容器取整', QRQ), ('目標差額', QMC), ('子集兩價', QZJ), ('每人時薪合計', QMR), ('單份量鏈', QDF), ('轉售利潤', QZS), ('兩人收入差', QLS), ('用量換件合計', QYJ), ('花後剩反解', QHS), ('分段稅', QFS), ('百分比增幅', QBZ), ('加薪後累計', QJX), ('逐層剩餘分配', QZC), ('合資剩錢平分', QHZ), ('時段推算合計', QSD), ('加班反解', QJF), ('狀態取最後時點', QZM)):
        res = dict(res)
        for k, x in R.items():
            if res[k].get('status') != 'ok':
                r = 跑(_模.答, x, '帳', _名)
                _記(k, _名, r)
                if r.get('status') == 'ok':
                    res[k] = dict(r, 積木=_名)
        out[list(out)[-1] + '＋' + _名] = res
    if '--R4守門' in sys.argv:
        from 分層 import 問句守門 as QG
        res = dict(res)
        for k, x in R.items():
            r0 = res[k]
            if r0.get('status') != 'ok':
                continue
            舊 = r0.get('積木') in (None, '動詞量')
            why = QG.檢查(x.get('卡'), r0, 舊層=舊)
            if why:
                _記(k, '問句守門', {'status': '拒', 'reason': why})
                res[k] = {'status': '拒', 'reason': why}
        out['全功能＋量綱鏈＋動詞量＋帳本反解＋差額＋名稱對齊＋守恆帳本＋家族合計＋骨架組合＋中間量展開＋問句合計＋問句改所求＋問句守門'] = res
    if '--路由' in sys.argv and '--執行器' not in sys.argv:
        sys.argv.append('--執行器')
    if '--執行器' in sys.argv:
        from 分層 import 積木選取 as _SEL, 積木執行 as _EX, 積木宣告 as _宣, 問句守門 as _QG2
        _候函 = {}
        for _b in _SEL.鏈積木():
            if _b['名'] == '全功能':
                continue
            if _SEL.可用(_b['函式式'], globals()):
                _候函[_b['名']] = (eval(_b['函式式'], globals()), _b['欄'])
        for _名, _d in _宣.宣告.items():
            if _d.get('執行器專用') and _名 not in _候函:
                _m, _fn = _d['函式'].split('.')
                _候函[_名] = (getattr(__import__('分層.' + _m, fromlist=[_fn]), _fn), _d['欄'])
        _主欄 = list(out)[-1]
        _影, _選記, _特記 = ({}, {}, {})
        for k, x in R.items():
            if 拆狀題.get(k) == '拆不了':
                _影[k] = {'拆不了': True}
                continue
            _帳 = 取(x, '帳') or list(x['卡'])
            _選, _ = _SEL.選(_帳)
            _f = _SEL.特徵(_帳)
            _特記[k] = {'形狀': sorted(_f['形狀']), '謂詞': sorted(_f['謂詞'])}
            _選記[k] = [n for n, _r in _選]
            _各 = {}
            for _名, _r in _選:
                if _名 == '全功能':
                    _各[_名] = out['全功能'][k]
                elif _名 in _候函:
                    _各[_名] = 跑(_候函[_名][0], x, _候函[_名][1], _名)
            _路守 = (lambda 名, _卡, r, _原=x.get('卡'): _QG2.檢查(_原, r, 舊層=名 in ('全功能', '動詞量'))) if '--路由' in sys.argv and '--路由不要問句守門' not in sys.argv else None
            _影[k] = _EX.篩(_各, _帳, _宣.宣告, 守門C=_QG2.守門C, 問句守門=_路守)
        _ex = _EX.存('方言' if 方言路 else '翻譯', _影, out[_主欄], 標答表(), 來源, _選記, _特記)
        print('執行器', '開發', _ex['開發'], '保留', _ex['保留（只報總數）'])
        if '--路由' in sys.argv:
            out[_主欄 + '＋路由'] = {k: _EX.路由(_影.get(k), r) for k, r in out[_主欄].items()}
    _影們 = [_s for _s in R if _s.endswith('#猜')]
    if _影們:
        _末 = out[list(out)[-1]]
        for _s in _影們:
            _k = _s[:-2]
            if _k in _末 and _末[_k].get('status') != 'ok' and (_末[_s].get('status') == 'ok'):
                _末[_k] = dict(_末[_s], 推測=R[_s]['猜測補位'], 積木='猜測補位')
                推測題[_k] = R[_s]['猜測補位']
            elif _k in _末 and _末[_k].get('status') != 'ok':
                推測失敗[_k] = str(_末[_s].get('reason', ''))[:160]
        for _d in list(out.values()) + [層因, 防漏帳, 防漏換, 來源, R]:
            for _s in _影們:
                _d.pop(_s, None)
    另 = {}
    for 名 in list(out):
        另[名 + '（拆不了另報）'] = {k: r for k, r in out[名].items() if 拆狀題.get(k) == '拆不了'}
        out[名] = {k: r if 拆狀題.get(k) != '拆不了' else {'status': '拒', 'reason': '拆不了：ask 裡的算式拿不掉（另報）'} for k, r in out[名].items()}
    out.update(另)
gold = 標答表()
彙 = {}
for 名, res in out.items():
    c = collections.Counter()
    批 = collections.defaultdict(collections.Counter)
    因 = collections.Counter()
    因例 = {}
    錯 = []
    逐 = {}
    通報統 = collections.Counter()
    通報族 = collections.defaultdict(collections.Counter)
    for k, r in res.items():
        g = 卡檔期望.get(k, gold.get(k))
        if g == '拒':
            判 = '對' if r.get('status') != 'ok' else '錯'
        elif r.get('status') != 'ok':
            判 = '拒'
            大 = 拒因大類(r.get('reason'))
            因[大] += 1
            if 來源[k] != '批次2_寫手A':
                因例.setdefault(大, k)
        else:
            try:
                判 = '對' if g is not None and F(str(r['value'])) == F(g) else '錯'
            except Exception:
                判 = '錯'
        c[判] += 1
        批[來源[k]][判] += 1
        _通 = None
        if 判 == '拒' and g not in (None, '拒') and (len(通報池.get(k, {})) == 1):
            _a, _族 = next(iter(通報池[k].items()))
            try:
                _通 = {'答': _a, '族': _族, '判': '對' if F(_a) == F(str(g)) else '錯'}
            except Exception:
                _通 = {'答': _a, '族': _族, '判': '錯'}
            通報統[_通['判']] += 1
            通報族[_族][_通['判']] += 1
        if 來源[k] != '批次2_寫手A':
            逐[k] = {'判': 判, '值': r.get('value'), '標': g, '拒因': r.get('reason')}
            if _通:
                逐[k]['通報'] = '【未用：干擾】' + _通['判'] + '：' + _通['答'] + '（' + str(_通['族']) + '）'
            if 判 == '拒' and '--不要拒因詳' not in sys.argv and 只問:
                _why = str(r.get('reason') or '')
                from 分層 import 拒因詳 as _詳
                if _why.startswith('解不出') or any((c in _why for c in _詳._客套)) or '：' not in _why:
                    逐[k]['拒因'] = _詳.詳(list(R[k]['卡']) if k in R else [], 層因.get(k), _why, str(out.get('嚴', {}).get(k, {}).get('reason') or ''))
            if r.get('推測'):
                逐[k]['推測'] = '推測：' + str(r['推測'])
            if k in 卡檔來源:
                逐[k]['來源'] = 卡檔來源[k]
                if k in 卡檔期望:
                    逐[k]['期望'] = 卡檔期望[k]
            if 判 == '錯':
                錯.append(k)
    彙[名] = {'統計': dict(c), '各批': {b: dict(v) for b, v in sorted(批.items())}, '拒因排名前20': [{'拒因': a, '題數': n, '例': 因例.get(a)} for a, n in 因.most_common(20)], '錯題（不含批次2）': 錯, '逐題（不含批次2）': 逐, '通報欄': {'答': 通報統['對'] + 通報統['錯'], '對': 通報統['對'], '錯': 通報統['錯'], '各族': {str(a): dict(b) for a, b in sorted(通報族.items(), key=lambda t: -sum(t[1].values()))}}}
    print(名, '總', len(res), dict(c))
    print('   通報欄（有事實沒用到，主答欄照舊拒）：答', 通報統['對'] + 通報統['錯'], '／對', 通報統['對'], '／錯', 通報統['錯'])
    for a, n in 因.most_common(10):
        print('   拒', n, a, 因例.get(a))
if 只問:
    print('拆卡', 拆狀定)
if 照參:
    print('代回參考算法', 代狀定)
(_出夾() / ('result_正版卡全部' + ('' if 翻 else '_不翻譯') + ('_方言' if 方言路 else '') + ('_只問未知' if 只問 else '') + ('_照參考算法' if 照參 else '') + ('_不要所求覆寫' if 只問 and (not 覆寫) else '') + ('_不要事實補行' if 只問 and (not 補行) else '') + ('_不要R6F守門' if 只問 and (not R6F) else '') + ('_不要R7H方程反推' if 只問 and '--不要R7H方程反推' in sys.argv else '') + (('_不要R7G多步' if not R7G else ('_R7G排除' if '--R7G排除' in sys.argv else '') + ('_R7G無同類守門' if '--R7G無同類守門' in sys.argv else '')) if 只問 else '') + ('_R8I合後鏈' if 只問 and '--R8I合後鏈' in sys.argv else '') + ('_不要C反解一次' if 只問 and '--不要C反解一次' in sys.argv else '') + ('_不要R8K' if 只問 and '--不要R8K' in sys.argv else '') + ('_不要假設情境' if 只問 and (not 假設) else '') + ('_執行器' if '--執行器' in sys.argv else '') + ('_不要倉鼠核心' if not 倉鼠核心 and (not 只問) else '') + ('_只題' if 只題 else '') + (f'_卡檔{Path(卡檔).stem}' if 卡檔 else '') + ('_算式卡' if 只問 and (not 老實) else '') + ('_不要只問防漏' if 只問 and (not 防漏) else '') + (f'_{標籤}' if 標籤 else '') + '.json')).write_text(json.dumps({'題數': len(R), '跑號': 跑號, '版': _版資訊(), '輸入清單': 輸入清單, '前處理版本': 前處理版本, '拆卡': 拆狀定, '代回': 代狀定, '拆卡逐題': 拆狀題, '結果': 彙, '只問防漏': {'題數（含保留）': len(防漏帳), '逐題（不含保留）': {k: v for k, v in 防漏帳.items() if not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源.get(k, ''))}, '老實等價換（含保留）': len(防漏換), '老實等價換逐題（不含保留）': {k: v for k, v in 防漏換.items() if not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源.get(k, ''))}}, '各層拒因（不含批次2）': {k: v for k, v in 層因.items() if 來源[k] != '批次2_寫手A'}, '推測答（猜測補位；保留題只報總數）': {'題數': len(推測題), '逐題（不含保留）': {k: v for k, v in 推測題.items() if not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源.get(k, ''))}, '影子也拒': {k: v for k, v in 推測失敗.items() if not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源.get(k, ''))}}}, ensure_ascii=False, indent=1), encoding='utf-8')
if _os.environ.get('每題耗時檔'):
    Path(_os.environ['每題耗時檔']).write_text(json.dumps({k: round(v, 2) for k, v in _每題耗時.items() if not re.match('批次(0*2|2[5-9]|3[0-2])_', 來源.get(k, ''))}, ensure_ascii=False), encoding='utf-8')
