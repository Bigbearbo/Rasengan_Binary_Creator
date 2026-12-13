# -*- coding: utf-8 -*-
import copy, dis, importlib, re, sys
from fractions import Fraction as F
from pathlib import Path
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
import 取題
from 分層 import 拆所求 as S

def 正規尾(line):
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    if s2 != s and (not re.search('[\\"」]\\s*$', s2)):
        return s2.rstrip('. ') + '. 出處（無）'
    return line

def 餵(卡, 路):
    if 路 == '帳':
        return S.拆卡([正規尾(l) for l in 卡])[0]
    if 路 == '主':
        from 分層 import 正版卡翻譯 as T, 方言 as 方
        import 解析 as J
        原 = [l for l in 卡 if not l.lstrip().startswith('參考算法(')]
        ls, _, 拆 = S.拆卡(T.翻([正規尾(l) for l in 原]))
        return 方.讀卡([str(l) for l in 原]) if 拆 == '已是求什麼' else J.parse(ls)
    if 路 == '方':
        from 分層 import 方言 as 方
        return 方.讀卡([str(l) for l in 卡 if not l.lstrip().startswith('參考算法(')])
    from 分層 import 正版卡翻譯 as T
    return S.拆卡(T.翻([正規尾(l) for l in 卡]))[0]

def _答(mod, ls):
    try:
        r = mod.答(list(ls))
        return r if isinstance(r, dict) else {'status': '例外', 'reason': f'答 回傳 {type(r).__name__}，不是 dict'}
    except Exception as e:
        return {'status': '例外', 'reason': f'{type(e).__name__}: {str(e)[:80]}'}

def _中間量展開(ls):
    from 分層 import 中間量展開 as M
    if not M.有中間量(list(ls)):
        return None
    try:
        l2, 記 = M.展開(list(ls))
    except M.拒:
        return None
    return list(l2) if 記 else None
前處理表 = {'中間量展開': _中間量展開}

class 鏈答:

    def __init__(self, 名):
        前, 後 = 名.split('>', 1)
        if 前 not in 前處理表:
            raise SystemExit(f"前處理 {前} 不在 前處理表（有：{'、'.join(前處理表)}）")
        self.前, self.後 = (前處理表[前], importlib.import_module('分層.' + 後))
        self.__name__ = 名

    def 答(self, ls):
        l2 = self.前(ls)
        return {'status': '略'} if l2 is None else self.後.答(l2)

def 取答模組(名):
    return 鏈答(名) if '>' in 名 else importlib.import_module('分層.' + 名)

def 呼叫路(關模, 答名們):
    關 = 關模.__name__.split('.')[-1]
    層 = Path(__file__).resolve().parent
    出 = []
    for p in sorted(層.glob('*.py')):
        n = p.stem
        if n.startswith('測試') or n in (關, '開關差掃描', '量_正版卡全部') or n in 答名們:
            continue
        try:
            s = p.read_text(encoding='utf-8')
        except Exception:
            continue
        if re.search(f'import [^\\n]*\\b{re.escape(關)}\\b', s) and re.search('^def 答\\(', s, re.M):
            出.append((n, f'{p.name} import {關}'))
    量 = 層 / '量_正版卡全部.py'
    try:
        s = 量.read_text(encoding='utf-8')
    except Exception:
        s = ''
    別名 = {}
    for m in re.finditer('from 分層 import ([^\\n]+)', s):
        for x in m.group(1).split(','):
            mm = re.match('\\s*(\\S+)\\s+as\\s+(\\w+)', x)
            if mm:
                別名[mm.group(2)] = mm.group(1)
    for 前 in 前處理表:
        if 前 not in s:
            continue
        for a in re.findall('lambda: (\\w+)\\.答\\(list\\(l2\\)\\)', s):
            後 = 別名.get(a, a)
            名 = f'{前}>{後}'
            if 名 in 答名們:
                continue
            if 後 == 關 or 後 in 答名們:
                出.append((名, f'量_正版卡全部.py {前} 後交 {後}.答'))
    return list(dict.fromkeys(出))

class 觸發計:

    def __init__(self, 關模, 變數):
        self.g, self.名, self.次, self.停 = (關模.__dict__, 變數, 0, False)
        self._位 = {}

    def _位們(self, code):
        p = self._位.get(code)
        if p is None:
            p = self._位[code] = {(i.offset, i.opname) for i in dis.get_instructions(code) if i.argval == self.名 and i.opname in ('LOAD_GLOBAL', 'LOAD_NAME', 'LOAD_ATTR', 'LOAD_METHOD')}
        return p

    def _全(self, frame, event, arg):
        if event != 'call' or self.名 not in frame.f_code.co_names:
            return None
        if not self._位們(frame.f_code):
            return None
        frame.f_trace_opcodes = True
        return self._局

    def _局(self, frame, event, arg):
        if event == 'opcode' and (not self.停):
            for off, op in self._位.get(frame.f_code, ()):
                if off == frame.f_lasti and (op == 'LOAD_ATTR' or op == 'LOAD_METHOD' or frame.f_globals is self.g):
                    self.次 += 1
                    break
        return self._局

    def __enter__(self):
        self._舊 = sys.gettrace()
        sys.settrace(self._全)
        return self

    def __exit__(self, *a):
        sys.settrace(self._舊)

def _餵(卡, 路):
    try:
        return (餵(卡, 路), None)
    except Exception as e:
        return (None, f'{type(e).__name__}: {str(e)[:60]}')

def _同讀(x, y):
    try:
        return x == y
    except Exception:
        return repr(x) == repr(y)

def _讀差(開讀, 關讀):
    if 開讀[0] is None or 關讀[0] is None:
        return ('開:', 開讀[1] or '（讀得進）', '關:', 關讀[1] or '（讀得進）')
    x, y = (list(開讀[0]), list(關讀[0]))
    for i in range(max(len(x), len(y))):
        u, v = (x[i] if i < len(x) else '（沒有）', y[i] if i < len(y) else '（沒有）')
        if not _同讀(u, v):
            短 = lambda z: _簡(z)[:120]
            return (f'第 {i + 1} 行', '開:', 短(u), '關:', 短(v))
    return ('（行數同、內容同但物件不等）',)

def _簡(z):
    if isinstance(z, dict) and '概念' in z:
        return f"{z['概念']}({', '.join((_簡(y) for y in z.get('參數', [])))})"
    if isinstance(z, list):
        return '[' + ', '.join((_簡(y) for y in z)) + ']'
    return str(z)

def 掃(答們, 關模, 變數, 路們=('帳', '翻'), 只題=None, 印=print, 層='自動'):
    if not hasattr(關模, 變數):
        raise SystemExit(f'{關模.__name__} 沒有變數 {變數}（開關名寫錯，掃了也是假的）')
    原 = getattr(關模, 變數)
    統 = {'格數': 0, '餵不進': 0, '例外': {'開': 0, '關': 0}, '答出': {'開': 0, '關': 0}, '變動': [], '例外例': [], '讀卡格': 0, '讀卡變動': [], '觸發': 0, '層': 層}
    計 = 觸發計(關模, 變數)
    try:
        with 計:
            for d in 取題.開發題(標答=True):
                if 只題 and d['題號'] not in 只題:
                    continue
                for 路 in 路們:
                    if 層 == '答':
                        setattr(關模, 變數, 原)
                        計.停 = True
                        開讀 = 關讀 = _餵(d['卡'], 路)
                        計.停 = False
                    else:
                        setattr(關模, 變數, True)
                        開讀 = _餵(d['卡'], 路)
                        setattr(關模, 變數, False)
                        關讀 = _餵(d['卡'], 路)
                    統['讀卡格'] += 1
                    if not _同讀(開讀, 關讀):
                        統['讀卡變動'].append((d['題號'], 路))
                        印('讀卡', d['題號'], 路, *_讀差(開讀, 關讀))
                    if 開讀[0] is None and 關讀[0] is None:
                        統['餵不進'] += 1
                        continue
                    for mod in 答們:
                        setattr(關模, 變數, True)
                        a = _答(mod, copy.deepcopy(開讀[0])) if 開讀[0] is not None else {'status': '餵不進', 'reason': 開讀[1]}
                        setattr(關模, 變數, False)
                        b = _答(mod, copy.deepcopy(關讀[0])) if 關讀[0] is not None else {'status': '餵不進', 'reason': 關讀[1]}
                        if a.get('status') == '略' and b.get('status') == '略':
                            統['略'] = 統.get('略', 0) + 1
                            continue
                        統['格數'] += 1
                        for 臂, r in (('開', a), ('關', b)):
                            if r.get('status') == '例外':
                                統['例外'][臂] += 1
                                if len(統['例外例']) < 3:
                                    統['例外例'].append((d['題號'], 路, mod.__name__, 臂, r.get('reason')))
                            elif r.get('status') == 'ok':
                                統['答出'][臂] += 1
                        if (a.get('status'), a.get('value')) != (b.get('status'), b.get('value')):
                            ok = a.get('status') == 'ok' and d['標答'] is not None and _同(a.get('value'), d['標答'])
                            統['變動'].append(d['題號'])
                            印(d['題號'], 路, mod.__name__, '開:', a.get('status'), a.get('value'), '關:', b.get('status'), b.get('value'), '標', d['標答'], '對' if ok else '')
    finally:
        setattr(關模, 變數, 原)
    統['觸發'] = 計.次
    return 統

def _同(x, y):
    try:
        return F(str(x)) == F(str(y))
    except Exception:
        return False

def 報(統, 上限):
    格 = max(統['格數'], 1)
    例 = max(統['例外'].values())
    印 = f"格數 {統['格數']}（題×路×答模組；餵不進 {統['餵不進']}；鏈路略 {統.get('略', 0)}）｜實際答出題數 開 {統['答出']['開']}、關 {統['答出']['關']}｜例外 開 {統['例外']['開']}、關 {統['例外']['關']}（{例 / 格:.0%}）｜變動 {len(統['變動'])}"
    print(印)
    print(f"讀卡格 {統['讀卡格']}（題×路；{('兩臂各讀一次' if 統['層'] != '答' else '--層=答：只讀一次，讀卡層開關掃不到')}）｜讀卡變動 {len(統['讀卡變動'])}｜開關被讀到 {統['觸發']} 次")
    for x in 統['例外例']:
        print('  例外例：', *x)
    if 統['格數'] == 0 and 統['讀卡格'] == 0:
        print('失敗：一格都沒掃到（--只題／路 寫錯？）')
        return 2
    if 統['觸發'] == 0:
        print('警告：掃描範圍裡這個開關一次都沒被讀到（0 次觸發）——兩臂跑的是同一條路，「變動 0」不算驗過。讀卡層開關（方言.讀卡 等）用 --路=方 或 主；--層=答 不會掃到讀卡層；也查 --只題 有沒有包到會走到的卡')
        return 3
    if 統['格數'] == 0:
        print('失敗：讀卡兩臂都讀不進，一格都沒答（--只題／路 寫錯？）')
        return 2
    if 例 / 格 > 上限:
        print(f'失敗：例外 {例 / 格:.0%} 超過上限 {上限:.0%}——多半是餵錯東西（整行文字、沒拆所求），這次的「變動」不能當驗過')
        return 2
    if 統['答出']['開'] == 0 and 統['答出']['關'] == 0:
        print('注意：兩臂都一題沒答出，「變動 0」不代表沒影響')
    return 0
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in sys.argv[1:] if x.startswith('--') and '=' in x}
    if len(a) < 3:
        raise SystemExit(__doc__)
    答名們 = a[0].split(',')
    關模 = importlib.import_module('分層.' + a[1])
    沒經過 = 呼叫路(關模, set(答名們))
    if '--含呼叫者' in sys.argv:
        答名們 += [n for n, _ in 沒經過]
        print('--含呼叫者：加掃', '、'.join((n for n, _ in 沒經過)) or '（沒有）')
        沒經過 = []
    答們 = [取答模組(m) for m in 答名們]
    統 = 掃(答們, 關模, a[2], tuple(kv.get('--路', '帳,翻').split(',')), set(kv['--只題'].split(',')) if '--只題' in kv else None, 層=kv.get('--層', '自動'))
    sys.path.append('__internal__/團隊系統')
    import 鎖版跑
    print('兩臂同版（同一程序）：', 鎖版跑.版資訊(__file__))
    碼 = 報(統, float(kv.get('--例外上限', '0.1')))
    if 沒經過:
        print(f'警告：沒經過的呼叫路 {len(沒經過)} 條（會叫到 {a[1]}，這次沒掃；「變動」只算掃到的路）：')
        for n, 由 in 沒經過:
            print(f'  {n}（{由}）')
        print('  → 加進答模組（鏈路寫 前處理>答模組），或加 --含呼叫者 一起掃')
    sys.exit(碼)
