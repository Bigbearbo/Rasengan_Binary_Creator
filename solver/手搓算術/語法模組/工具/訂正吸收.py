# -*- coding: utf-8 -*-
import functools, hashlib, itertools, json, os, random, re, sys, time
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
from fractions import Fraction
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent

def _追加(路, 行):
    if str(MOD) not in sys.path:
        sys.path.append(str(MOD))
    try:
        __import__('鎖追加_入口').追加(路, 行)
    except ImportError:
        with open(路, 'a', encoding='utf-8') as f:
            f.write(''.join((x + '\n' for x in (行 if isinstance(行, list) else [行]))))
if str(MOD) not in sys.path:
    sys.path.insert(0, str(MOD))
import 引擎請求開關 as _請求
CAND = MOD / '英文階梯' / '訂正候選.jsonl'
if os.environ.get('訂正候選檔'):
    CAND = Path(os.environ['訂正候選檔'])
詞碼檔 = MOD / '英文階梯' / '高層詞碼.json'
別名 = {'已用': 'occupied', '用掉': 'used', '占用': 'occupied', '佔用': 'occupied', '剩下': 'left', '剩': 'left', '剩餘': 'left', '空的': 'empty', '還空著': 'available', '總共': 'in total', '合計': 'in total', '全部': 'in total', '平分': 'divides them equally into', '均分': 'divides them equally into', '給': 'gives', '買': 'buys', '賣': 'sells', '吃': 'eats', '做': 'makes', '失去': 'loses', '得到': 'gets', '比較多': 'more than', '比較少': 'fewer than'}
_快 = {'mtime': None, '列': []}
import contextlib as _ctxlib, contextvars as _ctxvars
_暫 = _ctxvars.ContextVar('訂正暫時', default=None)

@_ctxlib.contextmanager
def 暫時():
    from copy import deepcopy
    底 = deepcopy(讀候選())
    舊基, 舊變 = (dict(_基線快), deepcopy(_變形帳))
    _基線快.clear()
    tok = _暫.set({'列': 底})
    try:
        yield
    finally:
        _暫.reset(tok)
        _基線快.clear()
        _基線快.update(舊基)
        _變形帳.clear()
        _變形帳.update(舊變)

def 暫時中():
    return _暫.get() is not None

def 讀候選():
    暫 = _暫.get()
    if 暫 is not None:
        return 暫['列']
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        from copy import deepcopy
        return deepcopy(版.快取('訂正候選', lambda: list(版.逐列(版.訂正))))
    try:
        m = CAND.stat().st_mtime
    except OSError:
        return []
    if _快['mtime'] != m:
        列 = []
        for l in open(CAND, encoding='utf-8'):
            l = l.strip()
            if l:
                try:
                    列.append(json.loads(l))
                except Exception:
                    pass
        _快.update(mtime=m, 列=列)
    return _快['列']

def 寫候選(列):
    暫 = _暫.get()
    if 暫 is not None:
        暫['列'] = list(列)
        return
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        raise RuntimeError('規則版本內不得直接寫檔，請另發新版')
    CAND.parent.mkdir(parents=True, exist_ok=True)
    with open(CAND, 'w', encoding='utf-8') as f:
        for d in 列:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    _快['mtime'] = None
正式CAND = MOD / '英文階梯' / '訂正候選.jsonl'
_閘門功能詞 = set('a an the how many much in at on to from of for with and then now there is are was were do does did total altogether\neach per all every these those that this what left more fewer less remaining first start last not no or but when into out back up down\nit they them their you together same full than as by about after before while if so also only one'.split())
_閘門帳動詞 = set('has have had having get gets got give gives gave given lose loses lost take takes took taken put puts add adds added\nremove removes removed buy buys bought sell sells sold spend spends spent pay pays paid use uses used make makes made receive receives\nreceived send sends sent cost costs remain remains remained need needs hold holds held found find finds go goes went come comes\nborrow borrows lend lends borrowed lent minimum least smallest count price'.split())

def _閘門記集():
    s = getattr(sys, '_實體閘門事件記', None)
    if s is None:
        s = set()
        try:
            for l in open(MOD / '英文階梯' / '實體閘門事件.jsonl', encoding='utf-8'):
                try:
                    x = json.loads(l)
                    s.add((x.get('id'), x.get('處')))
                except Exception:
                    pass
        except OSError:
            pass
        sys._實體閘門事件記 = s
    return s
_閘門時間詞 = set('next period lasted last duration gain gains gained other another rest number most times originally can cannot'.split())
_閘門代名詞 = {'he': 'm', 'him': 'm', 'his': 'm', 'himself': 'm', 'she': 'f', 'her': 'f', 'hers': 'f', 'herself': 'f'}

def _閘詞幹(w):
    v = {w}
    for suf, 換 in (('ies', 'y'), ('ing', ''), ('ing', 'e'), ('ed', ''), ('es', ''), ('s', ''), ('d', '')):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            v.add(w[:-len(suf)] + 換)
    return v
_閘門金錢專動 = {'spent', 'spend', 'spends', 'paid', 'pay', 'pays', 'cost', 'costs', 'earned', 'earn', 'earns', 'bought', 'buy', 'buys'}
_閘門金錢詞 = {'dollar', 'dollars', 'cent', 'cents', 'money', 'cash', 'price', 'cost', 'pay', 'paid', 'spend', 'spent', 'buy', 'bought', 'earn', 'earned', 'bill', 'change', 'fee', 'tax', 'tip', 'rent', 'wage', 'salary', 'budget', 'bank', 'account'}

def 實體閘門(d, 題=None):
    return list(_實體閘門記(d.get('層'), d.get('左'), d.get('右'), d.get('左句型'), d.get('右句型'), tuple(d.get('槽位') or ())))

@functools.lru_cache(maxsize=16384)
def _實體閘門記(層, 左, 右, 左句型, 右句型, 槽位):
    return tuple(_實體閘門({'層': 層, '左': 左, '右': 右, '左句型': 左句型, '右句型': 右句型, '槽位': 槽位}))

def _實體閘門(d, 題=None):
    if d.get('層') == '詞':
        l_txt = (d.get('左') or '').lower()
        r_txt = (d.get('右') or '').lower().strip()
        l_words = set(re.findall("[a-z']+", l_txt))
        r_words = re.findall("[a-z']+", r_txt)
        if len(r_words) == 1 and r_words[0] in _閘門金錢專動 and (not l_words & _閘門金錢詞):
            return [f'跨域詞:{r_words[0]}']
        return []
    if d.get('層') != '句型' or not d.get('左句型') or (not d.get('右句型')):
        return []
    槽 = set(d.get('槽位') or [])
    取 = lambda t: [w for w in re.findall("[A-Za-z']+", t) if w not in 槽 and (not (len(w) == 1 and w.isupper()))]
    左 = set((w.lower() for w in 取(d['左句型'])))
    左幹 = set().union(*[_閘詞幹(w) for w in 左]) if 左 else set()
    左性 = set((_閘門代名詞[w] for w in 左 if w in _閘門代名詞))
    多 = []
    for w in (x.lower() for x in 取(d['右句型'])):
        if w in _閘門代名詞 and _閘門代名詞[w] in 左性:
            continue
        if w in 左 or _閘詞幹(w) & 左幹 or w in _閘門功能詞 or (w in _閘門帳動詞) or (w in _閘門時間詞):
            continue
        if w not in 多:
            多.append(w)
    for s in 槽:
        for m in re.finditer(f"\\b{re.escape(s)}\\s+of\\s+([A-Za-z']+)\\b", d['右句型']):
            raw_noun = m.group(1)
            noun = raw_noun.lower()
            if raw_noun in 槽 or (len(raw_noun) == 1 and raw_noun.isupper()) or noun in _閘門功能詞:
                continue
            if re.search(f'\\b{re.escape(s)}\\s+of\\s+{re.escape(noun)}\\b', d['左句型'], re.I):
                continue
            if re.search(f'\\b(?:another\\s+{re.escape(s)}|{re.escape(s)}\\s+more|and\\s+{re.escape(s)}\\s+of\\s+{re.escape(noun)})\\b', d['左句型'], re.I):
                continue
            tag = f'貼錯槽:{s}_of_{noun}'
            if tag not in 多:
                多.append(tag)
    return 多

def _閘門開():
    return _開('訂正_實體閘門')

def 記閘門事件(d, 多, 處):
    k = (d.get('id'), 處)
    記 = _閘門記集()
    if k in 記:
        return
    記.add(k)
    try:
        _追加(MOD / '英文階梯' / '實體閘門事件.jsonl', json.dumps({'日期': time.strftime('%Y-%m-%d %H:%M'), 'id': d.get('id'), '處': 處, '多出': 多, '左': d.get('左句型'), '右': d.get('右句型')}, ensure_ascii=False))
    except Exception:
        pass

def 落地(列們, 檔=None, 全收=False):
    if 暫時中():
        return {'新增': 0, '更新': 0, '略': len(列們 or [])}
    if os.environ.get('鎖版跑'):
        raise RuntimeError('落地() 要在鎖版跑外呼叫（客戶端或）')
    import msvcrt
    p = Path(檔) if 檔 else 正式CAND
    計 = {'新增': 0, '更新': 0, '略': 0}
    import tempfile
    with open(os.path.join(tempfile.gettempdir(), '訂正候選落地.lock'), 'a+b') as lf:
        lf.seek(0)
        msvcrt.locking(lf.fileno(), msvcrt.LK_LOCK, 1)
        try:
            列 = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if p.exists() else []
            位 = {d.get('id'): i for i, d in enumerate(列)}
            for r in 列們 or []:
                if _閘門開() and r.get('層') == '句型' and (r.get('狀態') == '自學'):
                    多 = 實體閘門(r)
                    if 多:
                        記閘門事件(r, 多, '落地')
                        計['略'] += 1
                        continue
                i = 位.get(r.get('id'))
                if i is None:
                    if r.get('狀態') != '自學' and (not 全收):
                        計['略'] += 1
                        continue
                    列.append(dict(r, 落地=time.strftime('%Y-%m-%d %H:%M')))
                    位[r['id']] = len(列) - 1
                    計['新增'] += 1
                else:
                    舊 = 列[i]
                    if 舊.get('狀態') == '停用' and 舊.get('停用因'):
                        計['略'] += 1
                        continue
                    if 舊 != r:
                        列[i] = dict(r, 落地=time.strftime('%Y-%m-%d %H:%M'))
                        計['更新'] += 1
            if 計['新增'] or 計['更新']:
                tmp = str(p) + '.落地tmp'
                with open(tmp, 'w', encoding='utf-8') as f:
                    f.write(''.join((json.dumps(d, ensure_ascii=False) + '\n' for d in 列)))
                os.replace(tmp, p)
                _基線快.clear()
        finally:
            lf.seek(0)
            msvcrt.locking(lf.fileno(), msvcrt.LK_UNLCK, 1)
    _快['mtime'] = None
    return 計

def 自學開():
    return _請求.取('自學規則', '1') != '0' and '--不要讀解_訂正候選' not in sys.argv
import contextvars
_含測試 = contextvars.ContextVar('訂正含測試', default=False)
測試帳檔 = MOD / '英文階梯' / '訂正測試中帳.jsonl'
測試步頭 = '【測試中規則】'

def 測試中開():
    return 自學開() and _開('訂正測試中')

def 測試中們():
    return [d for d in 讀候選() if d.get('狀態') == '測試中']
_量詞式 = re.compile('(?i)\\b(?:\\d[\\d,.]*|half|halves|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths|twice|double|triple|each|per|every|percent|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|dozens)\\b')

def _丟量詞(原, 新):
    if not _開('訂正測試中量詞閘'):
        return False
    return len(_量詞式.findall(新)) < len(_量詞式.findall(原))

def 測試中試解(q, 解):
    if not 測試中開():
        return None
    測 = {d['id']: d for d in 測試中們()}
    if not 測:
        return None
    tok = _含測試.set(True)
    try:
        q2, 用 = 正規化(q)
    finally:
        _含測試.reset(tok)
    ids = sorted({f'#{m.group(1)} v{m.group(2)}' for s in 用 for m in [re.search('#(\\w+) v(\\d+)', s)] if m and m.group(1) in 測})
    if not ids or q2 == q:
        return None
    if _丟量詞(q, q2):
        return None
    r = 解(q2)
    if r.get('status') != 'ok' or r.get('value') is None:
        return None
    return {'答': r['value'], 'ids': ids, '題': q2, '過程': [f"{測試步頭}{','.join(ids)}（改寫：{'、'.join(用)}）"] + list(r.get('過程') or [])}

def _題鍵(q):
    return hashlib.md5(' '.join(str(q).split()).encode('utf-8')).hexdigest()[:12]

def 記測試帳(步驟, 判, 題文, 來源=''):
    if 判 not in ('對', '錯') or 暫時中():
        return 0
    ids = [m for s in 步驟 or () if str(s).startswith(測試步頭) for m in re.findall('#(\\w+) v(\\d+)', str(s).split('（')[0])]
    if not ids:
        return 0
    鍵 = _題鍵(題文)
    try:
        _追加(測試帳檔, [json.dumps({'時': time.strftime('%Y-%m-%d %H:%M:%S'), 'id': i, '版本': int(v), '題鍵': 鍵, '骨': _骨二(題文), '判': 判, '來源': 來源}, ensure_ascii=False) for i, v in ids])
    except OSError:
        return 0
    return len(ids)

def 測試帳():
    out = {}
    if not 測試帳檔.exists():
        return out
    for l in open(測試帳檔, encoding='utf-8'):
        try:
            x = json.loads(l)
        except ValueError:
            continue
        t = out.setdefault((x['id'], x['版本']), {'對': set(), '錯': {}, '骨': set()})
        if x['判'] == '錯':
            t['錯'][x['題鍵']] = x['時']
        else:
            t['對'].add(x['題鍵'])
            t['骨'].add(x.get('骨') or x['題鍵'])
    return out

def 測試中結算(印=print, 試算=False):
    門 = int(_參數('訂正測試中轉正對數', 3))
    帳 = 測試帳()
    改, 轉, 退 = ([], [], [])
    for d in 測試中們():
        t = 帳.get((d['id'], d.get('版本', 1)), {'對': set(), '錯': {}, '骨': set()})
        對, 錯 = (len(t['對'] - set(t['錯'])), len(t['錯']))
        if d.get('轉正要骨架'):
            對 = min(對, len(t.get('骨') or ()))
        d = dict(d, 測試帳={'對': 對, '錯': 錯})
        if 錯:
            因 = f"測試中通報欄答錯 {錯} 題（題鍵 {','.join(list(t['錯'])[:3])}；最早 {min(t['錯'].values())}）→ 自動退回"
            d.setdefault('歷史', []).append({k: d.get(k) for k in ('版本', '狀態', '測試帳', '日期', '來源')})
            d.update(狀態='候選', 版本=d.get('版本', 1) + 1, 退回因=因, 測試中退回=time.strftime('%Y-%m-%d %H:%M'))
            退.append((d['id'], 因))
        elif d.get('不准轉正'):
            continue
        elif 對 >= max(門, int(d.get('轉正要骨架') or 0)):
            d.update(狀態='自學', 轉正=f"{time.strftime('%Y-%m-%d %H:%M')} 測試中通報欄 對 {對} 題（≥{門}）、錯 0 → 自動轉正")
            轉.append((d['id'], d['轉正']))
        else:
            continue
        改.append(d)
    if 改 and (not 試算):
        落地(改)
        for i, 因 in 轉 + 退:
            _記事件(來源='測試中', 層='', 左='', 右='', 結果='轉正' if (i, 因) in 轉 else '退回', 題='', 因=因, id=i)
    if 印:
        印(f"測試中結算{('（試算）' if 試算 else '')}：現測試中 {len(測試中們())} 條；轉正 {len(轉)}、退回 {len(退)}（門檻 對≥{門} 且 錯 0）")
        for i, 因 in 轉 + 退:
            印(f'  #{i} {因}')
    return {'轉正': 轉, '退回': 退, '測試中': len(測試中們())}

def 收測試中(列們, 印=print):
    現 = {d.get('id'): d for d in 讀候選()}
    收 = []
    for r in 列們:
        舊 = 現.get(r.get('id'))
        if 舊 and 舊.get('狀態') in ('自學', '停用', '測試中'):
            continue
        收.append(dict(r, 狀態='測試中', 帳={'用到': 0, '對': 0, '錯': 0, '拒': 0}, 測試中起=time.strftime('%Y-%m-%d %H:%M')))
    計 = 落地(收, 全收=True) if 收 else {'新增': 0, '更新': 0, '略': 0}
    印(f'收測試中 {len(收)} 條：{計}')
    return 計

def _生效():
    if not 自學開():
        return []
    關 = set((x for x in os.environ.get('訂正候選關', '').split(',') if x))
    試 = set((x for x in os.environ.get('訂正候選試', '').split(',') if x))
    out = []
    for d in 讀候選():
        if d.get('層') != '詞' or d.get('id') in 關:
            continue
        if d.get('id') in 試:
            out.append(dict(d, **d['候選版']) if d.get('候選版') else d)
        elif d.get('狀態') == '自學':
            if os.environ.get('自查規則', '1') == '0' and _來源類(d.get('來源', '使用者')) == '自查':
                continue
            if os.environ.get('追問規則', '1') == '0' and _來源類(d.get('來源', '使用者')) == '追問':
                continue
            out.append(d)
        elif d.get('狀態') == '測試中' and _含測試.get():
            out.append(d)
    if out and _閘門開():
        留 = []
        for d in out:
            多 = [] if d.get('id') in 試 else 實體閘門(d)
            if 多:
                記閘門事件(d, 多, '套用')
            else:
                留.append(d)
        out = 留
    return out

def _生效句型():
    if not 自學開():
        return []
    關 = set((x for x in os.environ.get('訂正候選關', '').split(',') if x))
    試 = set((x for x in os.environ.get('訂正候選試', '').split(',') if x))
    out = []
    for d in 讀候選():
        if d.get('層') != '句型' or d.get('id') in 關:
            continue
        if d.get('多句') and (not _開('訂正多句右邊')) or (d.get('問句') and (not _開('訂正問句改寫'))):
            continue
        if d.get('id') in 試 or d.get('狀態') == '自學' or (d.get('狀態') == '測試中' and _含測試.get()):
            out.append(d)
    return out

def _句型正規化(q):
    規則們 = _生效句型()
    if 規則們 and _閘門開():
        試 = set((x for x in os.environ.get('訂正候選試', '').split(',') if x))
        留 = []
        for d in 規則們:
            多 = [] if d.get('id') in 試 else 實體閘門(d, q)
            if 多:
                記閘門事件(d, 多, '套用')
            else:
                留.append(d)
        規則們 = 留
    if not 規則們:
        return (q, [])
    try:
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        import 句型改寫 as JX
        q2, ids = JX.改寫迴圈(q, 規則們, 輪=3, 解壓=True)
    except Exception:
        return (q, [])
    by = {d['id']: d for d in 規則們}
    return (q2, [f"句型 {by[i]['左句型']} => {by[i]['右句型']} #{i} v{by[i].get('版本', 1)}" for i in ids if i in by])

def 生字正規化(q):
    import 一題內記住
    if _暫.get() is not None:
        return _生字正規化本(q)
    q2, 用 = 一題內記住.取('生字正規化', (q, _含測試.get(), os.environ.get('訂正候選關'), os.environ.get('訂正候選試')), lambda: _生字正規化本(q))
    return (q2, list(用))

def _生字正規化本(q):
    if not _開('生字訂正入口') or not 自學開():
        return (q, [])
    if not any((d.get('層') == '詞' for d in _生效())):
        return (q, [])
    try:
        from 詞網帳 import wn
    except Exception:
        return (q, [])
    q2, 用 = 正規化(q)
    if q2 == q or not 用:
        return (q, [])
    for u in 用:
        左 = u.split('→')[0].strip()
        if u.startswith(('句型', '幹枝')) or ' ' in 左 or wn.get('w', 左.lower()) is None or wn.synsets(左) or wn.morphy(左.lower()):
            return (q, [])
    return (q2, [f"（訂正吸收：{'、'.join(用)}）"])

def _生效幹枝():
    if not 自學開() or not _開('句子層候選'):
        return []
    關 = set((x for x in os.environ.get('訂正候選關', '').split(',') if x))
    試 = set((x for x in os.environ.get('訂正候選試', '').split(',') if x))
    return [d for d in 讀候選() if d.get('層') == '幹枝' and d.get('id') not in 關 and (d.get('id') in 試 or d.get('狀態') == '自學' or (d.get('狀態') == '測試中' and _含測試.get()))]

def _幹枝正規化(q):
    規則們 = _生效幹枝()
    if not 規則們:
        return (q, [])
    by = {d.get('關係'): d for d in 規則們 if d.get('關係')}
    try:
        q2, 用 = 幹枝改寫(q, set(by))
    except Exception:
        return (q, [])
    ks = list(dict.fromkeys((k for _a, _b, kk in 用 for k in kk)))
    return (q2, [f"{by[k]['左']}→{by[k]['右英']} #{by[k]['id']} v{by[k].get('版本', 1)}" for k in ks if k in by])

def _左式(左):
    return re.compile("(?<![\\w'])" + '\\s+'.join((re.escape(w) for w in 左.split())) + "(?![\\w'])", re.I)
題型範圍 = {'容量題': ['seat', 'space', 'spot', 'room', 'chair', 'bed', 'table', 'slot', 'place', 'parking', 'lot', 'garage', 'theater', 'theatre', 'cinema', 'bus', 'train', 'plane', 'hotel', 'stadium', 'auditorium', 'capacity', 'ticket', 'row', 'level', 'floor'], '金錢題': ['dollar', 'cent', 'price', 'cost', 'money', 'pay', 'paid', 'spend', 'spent', 'earn', 'sell', 'sold', 'buy', 'bought', '$'], '時間題': ['hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'morning', 'afternoon', 'evening', "o'clock"], '距離題': ['mile', 'kilometer', 'km', 'meter', 'feet', 'foot', 'yard', 'inch', 'distance', 'far'], '重量題': ['pound', 'kilogram', 'kg', 'gram', 'ounce', 'ton', 'weigh', 'weight'], '容積題': ['liter', 'gallon', 'quart', 'pint', 'cup', 'ml', 'milliliter', 'tank', 'bottle', 'jar']}

def 範圍詞們(範圍):
    if not 範圍:
        return []
    out = []
    for p in re.split('[、,，/／\\s]+', str(範圍).strip()):
        if not p:
            continue
        out += 題型範圍.get(p, [p.lower()] if re.fullmatch("[A-Za-z$'\\-]+", p) else [])
    return sorted(set(out))

def 在範圍(d, q):
    ws = d.get('範圍詞') or []
    if not ws:
        return True
    return bool(re.search("(?<![\\w'])(?:" + '|'.join((re.escape(w) for w in ws)) + ")(?:s|es)?(?![\\w'])", q, re.I))
_補不規則 = {'slide': 'slid', 'hang': 'hung', 'stick': 'stuck', 'feed': 'fed', 'lead': 'led', 'meet': 'met', 'swing': 'swung', 'sting': 'stung', 'dig': 'dug', 'spin': 'spun', 'shake': 'shook', 'choose': 'chose', 'freeze': 'froze', 'steal': 'stole', 'fly': 'flew', 'lay': 'laid', 'sweep': 'swept', 'toss': 'tossed'}

def _過去式(lem):
    return _補不規則.get(lem) or _JX().過去(lem)

def _詞元(w):
    w = w.lower()
    JX = _JX()
    o = JX.原形(w)
    if o:
        return (o, '三')
    for c in _原形們(w) + [k for k, v in _補不規則.items() if v == w]:
        if c != w and _過去式(c) == w:
            return (c, '過')
    wn = _詞網()
    if wn is not None and re.fullmatch('[a-z]+', w) and (wn.morphy(w, 'v') == w) and wn.synsets(w, pos='v'):
        return (w, '原')
    return None
_詞網快 = {}
_粗類 = {'移轉移動': {'transfer.v.05', 'give.v.03', 'give.v.01', 'move.v.02', 'move.v.03', 'travel.v.01', 'propel.v.01', 'put.v.01', 'remove.v.01', 'take.v.04', 'displace.v.03', 'transfer.v.01', 'deliver.v.01', 'bring.v.01', 'send.v.01'}, '消耗': {'consume.v.02', 'eat.v.01', 'use.v.01', 'destroy.v.02', 'spend.v.01', 'drink.v.01', 'lose.v.02'}, '取得': {'get.v.01', 'acquire.v.01', 'buy.v.01', 'receive.v.01', 'obtain.v.01', 'collect.v.01', 'gather.v.01', 'find.v.03'}, '感知': {'perceive.v.01', 'see.v.01', 'detect.v.01', 'discover.v.03'}, '製作': {'make.v.03', 'create.v.02', 'produce.v.02', 'bake.v.01', 'cook.v.02'}}

def _詞網():
    if 'wn' not in _詞網快:
        try:
            from 詞網帳 import wn
            wn.synsets('give', pos='v')
            _詞網快['wn'] = wn
        except Exception:
            _詞網快['wn'] = None
    return _詞網快['wn']

def _上位(lem, 義數=4):
    wn = _詞網()
    out = set()
    for s in wn.synsets(lem, pos='v')[:義數]:
        out.add(s.name())
        for path in s.hypernym_paths():
            out |= {x.name() for x in path[1:]}
    return out

def 詞網同類(左, 右):
    wn = _詞網()
    a, b = ((左 or '').lower().split(), (右 or '').lower().split())
    if wn is None or len(a) != 1 or (not b):
        return ('查無', '不是單字動詞或沒有 WordNet')
    la, lb = (wn.morphy(a[0], 'v'), wn.morphy(b[0], 'v'))
    if not la or not lb:
        return ('查無', f'WordNet 不認得動詞 {(a[0] if not la else b[0])}')
    A, B = (_上位(la), _上位(lb))
    共 = sorted(A & B)
    if 共:
        return ('同類', f'{la}／{lb} 共同上位 {共[0]}')
    類A = {k for k, v in _粗類.items() if A & v}
    類B = {k for k, v in _粗類.items() if B & v}
    if 類A & 類B:
        return ('同類', f"{la}／{lb} 同屬粗類 {'、'.join(sorted(類A & 類B))}")
    return ('不同類', f"WordNet：{la} 的上位 {sorted(A)[:5]}（類 {'、'.join(sorted(類A)) or '無'}）和 {lb} 的上位 {sorted(B)[:5]}（類 {'、'.join(sorted(類B)) or '無'}）沒有共同類別，意思不同，不能當同義換")

def _詞形():
    import 詞形 as 詞
    return 詞

def _通用詞形開():
    return _開('訂正通用詞形')

def 可詞形(左, 右):
    a, b = ((左 or '').split(), (右 or '').split())
    if not a or not b:
        return False
    if _通用詞形開() and _詞形().對齊(左, 右):
        return True
    x, y = (_詞元(a[0]), _詞元(b[0]))
    return bool(x and y and (x[1] == y[1]))

def _通用詞形對(左, 右):
    詞 = _詞形()
    a, b = (左.split(), 右.split())
    x, y = (詞.動詞還原(a[0]), 詞.動詞還原(b[0]))
    if not x or not y:
        return None
    lA, 形A = x
    lB = y[0]
    vA, vB = (詞.動詞變化(lA), 詞.動詞變化(lB))
    out = [(左, ' '.join([vB.get(形A, b[0])] + b[1:]))]
    for f in ('原', '三', '過', '進', '分'):
        p = (' '.join([vA[f]] + a[1:]), ' '.join([vB[f]] + b[1:]))
        if all((p[0].lower() != o[0].lower() for o in out)):
            out.append(p)
    return out
_規則化快 = {}

def _通用規則(d):
    if not (_通用詞形開() and d.get('詞形')):
        return None
    鍵 = (d['左'], d['右英'], d.get('來源題') or '')
    if 鍵 not in _規則化快:
        try:
            import 詞形通用 as G
            規, _說 = G.規則化(d['左'], d['右英'], d.get('來源題'), id=d.get('id'))
        except Exception:
            規 = None
        _規則化快[鍵] = 規
    return _規則化快[鍵]
_範快 = {}

def _詞範圍(d):
    名 = d.get('詞範圍')
    if not 名 or not _開('訂正自測'):
        return None
    鍵 = (d['左'], d['右英'], d.get('來源題') or '', 名, json.dumps(d.get('條件'), ensure_ascii=False, sort_keys=True))
    if 鍵 not in _範快:
        try:
            import 訂正自測 as T
            _範快[鍵] = T.範圍們(d['左'], d['右英'], d.get('來源題') or '', d.get('條件')).get(名)
        except Exception:
            _範快[鍵] = None
    return _範快[鍵]
_看過快 = []

def _看過們():
    if not _看過快:
        out = [(q, g, None) for _s, _i, q, g in _卡們() if g not in ('拒', '拒答', 'refuse')]
        try:
            sys.path.insert(0, str(MOD / '英文階梯'))
            import 外池
            out += [(q, str(g), None) for h, _名, _號, q, g in 外池.切半題() if h == '開發' and q]
        except Exception:
            pass
        _看過快.append(out)
    return _看過快[0]

def 範圍自測(左, 右英, 題文, 答, 條件=None, 看過=None, 秒上限=None):
    import 訂正自測 as T

    def 解(q):
        r = _試解(q)
        return r.get('答') if r.get('欄') == '主' and r.get('答') not in (None, '') else None
    選, 帳, _R = T.自測(左, 右英, 題文, 答, 解, _看過們() if 看過 is None else 看過, 條件=條件, 合=合條件, 秒上限=秒上限 or float(_參數('訂正自測秒上限', 240)))
    摘 = T.帳摘要(帳)
    行 = f"🧪 範圍自測：選「{選 or '都不行（照舊）'}」｜" + '；'.join((f"{n} 教{('✓' if t['教的題'] else '✗')} 換形{t['換形']} 改到{t['改到']} 傷{t['傷']} 救{t['救']}" for n, t in 摘.items()))
    return (選, 摘, 行)

def _位置們(q, d):
    範 = _詞範圍(d)
    if 範:
        try:
            import 訂正自測 as T
            return T.位置們(q, 範, 合條件)
        except Exception:
            pass
    規 = _通用規則(d)
    if 規:
        try:
            import 詞形通用 as G
            換, _用 = G.位置們(q, [規])
            return [(a, b, 新) for a, b, 新, _d in 換]
        except Exception:
            pass
    return [(m.start(), m.end(), r) for l, r in 詞形對(d) for m in _左式(l).finditer(q)]

def 詞形對(d):
    左, 右 = (d['左'], d['右英'])
    out = [(左, 右)]
    if not d.get('詞形') or not 可詞形(左, 右):
        return out
    if _通用詞形開():
        通 = _通用詞形對(左, 右)
        if 通:
            return 通
    a, b = (左.split(), 右.split())
    (lA, _), (lB, _) = (_詞元(a[0]), _詞元(b[0]))
    JX = _JX()
    for fA, fB in ((lA, lB), (JX.第三稱(lA), JX.第三稱(lB)), (_過去式(lA), _過去式(lB))):
        p = (' '.join([fA] + a[1:]), ' '.join([fB] + b[1:]))
        if p not in out:
            out.append(p)
    return out

def 正規化(q, 幹=True):
    用 = []
    if not _開('詞句串接'):
        q, 用幹 = _幹枝正規化(q)
    q, 用 = _句型正規化(q)
    試 = set((x for x in os.environ.get('訂正候選試', '').split(',') if x))
    組 = {}
    for d in _生效():
        if 在範圍(d, q):
            組.setdefault(d['左'], []).append(d)
    選 = []
    for _左, ds in 組.items():
        t = [d for d in ds if d.get('id') in 試]
        選.append(t[0] if t else max(ds, key=lambda d: ((d.get('帳') or {}).get('對', 0) - (d.get('帳') or {}).get('錯', 0), -ds.index(d))))
    候 = []
    for d in 選:
        分詞 = 分詞規則(d)
        問 = 問句規則(d)
        for 甲, 乙, 右v in _位置們(q, d):
            if 問 and _句尾(q, 乙) != '?':
                continue
            m = type('M', (), {'start': lambda s, a=甲: a, 'end': lambda s, b=乙: b})()
            關係, 對象, 是人 = 描述對象(q, m.start(), m.end())
            if 關係 in ('謂語', '定語') and 是人 and (not ((_通用規則(d) or _詞範圍(d)) and q[甲:乙].lower().endswith('ing'))):
                continue
            if 分詞 and 人主動(q, m.start()):
                continue
            if 分詞 and 被動帶受詞(q, m.end()):
                continue
            if d.get('範圍詞') and (not (對象 and _是範圍詞(對象, d['範圍詞']))):
                continue
            if d.get('條件') and (not 合條件(q, m.start(), m.end(), d['條件'])):
                continue
            候.append((m.start(), m.end(), d, 右v))
    候.sort(key=lambda x: (-(x[1] - x[0]), x[0]))
    取, 佔 = ([], [])
    for a, b, d, 右v in 候:
        if all((b <= x or a >= y for x, y in 佔)):
            取.append((a, b, d, 右v))
            佔.append((a, b))
    for a, b, d, 右 in sorted(取, key=lambda x: -x[0]):
        s = q[a:b]
        q = q[:a] + (右[:1].upper() + 右[1:] if s[:1].isupper() else 右) + q[b:]
    for d in {id(d): d for _a, _b, d, _r in 取}.values():
        用.append(f"{d['左']}→{d['右英']} #{d['id']} v{d.get('版本', 1)}")
    if _開('詞句串接'):
        q, 用幹 = _幹枝正規化(q) if 幹 else (q, [])
    return (q, 用幹 + 用)
預設假設 = (('得', 'get'), ('失', 'lose'), ('不動', 'want'))

def 假設們(題文, 卡點=None, 假設=None, 標答=None):
    if 卡點 is None:
        try:
            import 英文讀解_四九守 as 四九
            因 = 四九._生字動詞(題文, {'過程': []}, 認學=False) or ''
        except Exception:
            因 = ''
        m = re.search('的 ([a-z]+) 字典查不到', 因)
        if not m:
            return []
        卡點 = m.group(1)
    import 引擎
    out = []
    for 名, 右 in 假設 or 預設假設:
        with 暫時():
            cid = '假設-' + hashlib.md5(f'{卡點}|{右}'.encode()).hexdigest()[:8]
            列 = [x for x in 讀候選() if not (x.get('層') == '詞' and x.get('左') == 卡點)]
            d = {'id': cid, '層': '詞', '左': 卡點, '右': 右, '右英': 右, '狀態': '候選', '版本': 1, '詞形': True, '來源': '假設', '帳': {'用到': 0, '對': 0, '錯': 0, '拒': 0}}
            寫候選(列 + [d])
            舊 = os.environ.get('訂正候選試')
            os.environ['訂正候選試'] = cid
            try:
                q2, _用 = 正規化(題文)
                r = 引擎.解(題文)
            except Exception as e:
                q2, r = (題文, {'欄': '拒', '答': None, '拒因': f'例外 {type(e).__name__}'})
            finally:
                if 舊 is None:
                    os.environ.pop('訂正候選試', None)
                else:
                    os.environ['訂正候選試'] = 舊
        答 = r.get('答') if r.get('欄') == '主' else None
        if 答 is None and 名 == '不動':
            句們 = _句界(題文)
            剩 = [s for s in 句們 if not re.search(f'\\b{re.escape(卡點)}\\b', s)]
            if 0 < len(剩) < len(句們) and 剩[-1].rstrip().endswith('?'):
                try:
                    r2 = 引擎.解(' '.join(剩))
                    if r2.get('欄') == '主':
                        答, q2, r = (r2.get('答'), ' '.join(剩), r2)
                except Exception:
                    pass
        對 = None
        if 標答 is not None:
            try:
                對 = 答 is not None and Fraction(str(答)) == Fraction(str(標答).replace(',', ''))
            except Exception:
                對 = False
        out.append({'假設': 名, '說法': 右, '卡點': 卡點, '改寫句': q2, '答': 答, '欄': r.get('欄'), '路': r.get('路'), '對上標答': 對})
    return out
假設中文 = {'得': '得到', '失': '失去', '不動': '不影響數量'}

def 詞層候選源(題文, 卡點=None, 假設=None):
    if 卡點 is not None and ' ' in str(卡點):
        return []
    return [{'候選': f"{x['卡點']}＝{x['說法']}", '名': x['假設'], '改寫或事實列': x['改寫句'], '答': x['答'], '用到的原文段': x['卡點'], '層': '詞', '原': x} for x in 假設們(題文, 卡點, 假設)]

def _幹枝():
    import 幹枝
    return 幹枝

def _子句拆(s):
    try:
        import 子句拆
        短, _說 = 子句拆.拆(s)
        return 短 or [s]
    except Exception:
        return [s]

def 幹枝改寫(題文, 關係們=None):
    K = _幹枝()
    q, 用 = (題文, [])
    for 句 in _句界(題文):
        if 句.rstrip().endswith('?'):
            continue
        整 = K.路們(句, 關係們)
        短們 = [句] if 整 else _子句拆(句)
        新, 這 = ([], [])
        for p in 短們:
            r = K.路們(p, 關係們)
            if r:
                新.append(r[0][1])
                這.append(r[0][0])
            else:
                新.append(p if p.rstrip().endswith(('.', '!')) else p.rstrip() + '.')
        if 這 and 句 in q:
            末 = 句.rstrip()[-1:] if 句.rstrip()[-1:] in '.!' else ''
            新句 = ' '.join(新)
            if not 末:
                新句 = 新句.rstrip('.')
            q = q.replace(句, 新句, 1)
            用.append((句, 新句, 這))
    return (q, 用)

def _引擎答(q):
    import 引擎
    try:
        r = 引擎.解(q)
    except Exception:
        return (None, '拒')
    return (r.get('答') if r.get('欄') == '主' else None, r.get('欄'))

def _詞層底(題文):
    if not _開('詞句串接'):
        return (題文, [])
    try:
        q2, 用 = 正規化(題文, 幹=False)
    except Exception:
        q2, 用 = (題文, [])
    return (q2, 用) if q2 != 題文 and 用 else (題文, [])

def 句子層候選源(題文, 卡點=None, 只拒=True):
    if not _開('句子層候選'):
        return []
    底, 詞用 = _詞層底(題文)
    if 卡點 and ' ' in str(卡點):
        卡點 = _詞層底(卡點)[0] if 詞用 else 卡點
        if 卡點 not in 底:
            return []
        _q, 用 = 幹枝改寫(卡點)
    else:
        _q, 用 = 幹枝改寫(底)
    關們 = list(dict.fromkeys((k for _a, _b, ks in 用 for k in ks)))
    if not 關們:
        return []
    if 只拒:
        import 引擎
        try:
            if 引擎.解(題文).get('欄') == '主':
                return []
        except Exception:
            pass
    組 = [[k] for k in 關們] + ([關們] if len(關們) > 1 else [])
    out = []
    for ks in 組:
        q2, 用2 = 幹枝改寫(底, set(ks))
        if q2 == 底:
            continue
        答, 欄 = _引擎答(q2)
        out.append({'候選': '幹枝:' + '+'.join(ks), '名': '+'.join(ks), '關係們': ks, '改寫或事實列': q2, '答': 答, '欄': 欄, '用到的原文段': [a for a, _b, _k in 用2], '改成': [b for _a, b, _k in 用2], '層': '句', **({'詞層先': 詞用} if 詞用 else {})})
    return out
候選源們 = [詞層候選源, 句子層候選源]

def 候選們(題文, 卡點=None, 源們=None):
    out = []
    for 源 in 源們 or 候選源們:
        try:
            out += 源(題文, 卡點)
        except Exception as e:
            out.append({'候選': f"{getattr(源, '__name__', '源')} 例外 {type(e).__name__}", '答': None, '層': '?'})
    return out
_時間單位 = re.compile('\\b(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\b', re.I)
_得失字 = re.compile('\\b(?:gets?|got|loses?|lost|gives?|gave|takes? away|took away|buys?|bought|sells?|sold|receives?|received)\\b', re.I)
_容器主詞 = re.compile('^(?:(?:Each|Every|A|An|The|One)\\s+)?(?:box|bag|jar|bottle|tank|basket|crate|carton|pack|packet|truck|bus|van|car|room|shelf|row|table|plate|bowl|cup|can|tray|case|container|bucket|pot|pool|tree|plant|garden|field|building|floor|page|book)e?s?\\b', re.I)

def 硬篩(題文, c):
    if c.get('答') is not None:
        try:
            if Fraction(str(c['答'])) < 0:
                return '答案是負數（減到負數）'
        except Exception:
            pass
    段 = c.get('原句片段') or c.get('用到的原文段') or ''
    段 = ' '.join(段) if isinstance(段, (list, tuple)) else str(段)
    改 = str(c.get('改寫或事實列') or '')
    新 = 改.replace(題文, '') if 題文 and 題文 in 改 else 改
    if ' ' not in 段.strip():
        段 = next((s for s in _句界(題文) if 段 and re.search(f'\\b{re.escape(段)}\\b', s)), 段)
    說 = c.get('說法') or (c.get('原') or {}).get('說法') or ''
    得失 = bool(_得失字.search(說)) or bool(_得失字.search(新) and (not _得失字.search(段)))
    if 得失 and (_時間單位.search(段) or str(c.get('單位') or '') in ('分鐘', '小時', '秒', '天', '週', '月', '年', 'minute', 'hour')):
        return '單位不相容：原句是時間量，不能當得失（takes 2 minutes 不是拿走）'
    主 = str(c.get('角色', {}).get('主詞') if isinstance(c.get('角色'), dict) else '') or 段.strip()
    if 得失 and _容器主詞.match(主.strip()):
        return '主詞是容器，不能當得失／交易的主事者'
    return None

def 驗證(題文, 候選列, 標答=None):
    篩掉, 留 = ([], [])
    for c in 候選列:
        因 = 硬篩(題文, c)
        篩掉.append((c.get('候選'), 因)) if 因 else 留.append(c)
    答們 = {c['候選']: c.get('答') for c in 留}
    對上 = [c for c in 留 if 標答 is not None and _同值(c.get('答'), 標答)]
    反 = {'得': '失', '失': '得'}
    方向 = []
    for c in list(對上):
        if c.get('名') in 反:
            對 = [x for x in 留 if x.get('名') == 反[c['名']] and x.get('層') == c.get('層')]
            if not 對 or any((_同值(x.get('答'), c.get('答')) for x in 對)):
                方向.append(c)
                對上.remove(c)
    值 = [str(v) for v in 答們.values() if v is not None]
    return {'對上': 對上, '分得開': len(值) >= 2 and len(值) == len(答們) and (len(set(值)) == len(值)), '答們': 答們, '篩掉': 篩掉, '方向分不開': 方向, '最多': '候選'}

def 檔案源(路徑):

    def 源(題文, 卡點=None):
        鍵 = _題鍵(題文)
        out = []
        try:
            列 = [json.loads(l) for l in open(路徑, encoding='utf-8') if l.strip()]
        except (OSError, ValueError):
            return []
        for x in 列:
            if x.get('題') != 題文 and x.get('題鍵') != 鍵:
                continue
            c = dict(x, 層=x.get('層') or '外部', 候選=x.get('候選') or f"{x.get('來源', '外部')}:{len(out)}")
            if c.get('答') is None and isinstance(c.get('改寫或事實列'), str) and c['改寫或事實列'].strip():
                c['答'], c['欄'] = _引擎答(c['改寫或事實列'])
            out.append(c)
        return out
    源.__name__ = f'檔案源({Path(路徑).name})'
    return 源
辨別題檔 = MOD / '英文階梯' / '辨別題.jsonl'

def _算式說(題文, 答):
    try:
        目標 = Fraction(str(答).replace(',', ''))
        值 = [x[2] for x in _數們(題文)]
        式 = _算式們(值, 目標, 上限=3) if 0 < len(值) <= 6 else []
    except Exception:
        式 = []
    if not 式:
        return f'＝{答}'
    s = min((s for _f, s in 式), key=len)
    s = re.sub('n(\\d+)', lambda m: str(值[int(m.group(1))]), s)
    s = s.replace('+', '＋').replace('-', '－').replace('*', '×').replace('/', '÷')
    if s.startswith('(') and s.endswith(')'):
        s = s[1:-1]
    return f'{s}＝{答}'

def _同值(a, b):
    try:
        return a is not None and b is not None and (Fraction(str(a)) == Fraction(str(b).replace(',', '')))
    except Exception:
        return False

def 辨別題(題文, 卡點, 假設=None, 含原題=True, 上限=8):
    假設 = list(假設 or 預設假設)
    候 = [('原題', 題文)] if 含原題 else []
    底 = 假設們(題文, 卡點, 假設)
    答們 = [x['答'] for x in 底 if x['答'] is not None]
    反, 反因 = 換所求(題文)
    if 反:
        候.append((f'換所求（{反因}）', 反))
    for a in dict.fromkeys((str(x) for x in 答們)):
        拆, _因 = 拆巧合換數字(題文, a)
        if 拆:
            候.append(('拆巧合換數字', 拆[0]))
        for k in range(1, 4):
            for t, _a in 換數字(題文, a, 次=1, 種=k)[0]:
                候.append((f'換數字{k}', t))
        if len(候) >= 上限:
            break
    人, 人因 = 換人物(題文)
    if 人:
        候.append((人因, 人))
    看 = set()
    for 名, t in 候[:上限]:
        if t in 看:
            continue
        看.add(t)
        結 = 底 if t == 題文 else 假設們(t, 卡點, 假設)
        各 = {x['假設']: x['答'] for x in 結}
        值 = [str(Fraction(str(v))) if v is not None else None for v in 各.values()]
        if len(值) >= 2 and None not in 值 and (len(set(值)) == len(值)):
            return {'題': t, '各假設答': {k: str(v) for k, v in 各.items()}, '變形': 名, '卡點': 卡點}
    return None

def _記辨別題(d):
    if 暫時中():
        return
    try:
        if not (可送(d.get('原題') or '') and 可送(d.get('題') or '')):
            return
    except Exception:
        return
    try:
        _追加(辨別題檔, json.dumps(dict(d, 時=time.strftime('%Y-%m-%d %H:%M')), ensure_ascii=False))
    except OSError:
        pass

def _回推驗(題文, 標答, 卡點, 中, 假設):
    行, 過 = ([], True)
    別 = [h for h in 假設 if h[1] != 中['說法']]
    拆, 因 = 拆巧合換數字(題文, 標答)
    if 拆:
        結 = {x['說法']: x['答'] for x in 假設們(拆[0], 卡點, [(中['假設'], 中['說法'])] + 別)}
        ok = _同值(結.get(中['說法']), 拆[1])
        撞 = [h[0] for h in 別 if _同值(結.get(h[1]), 拆[1])]
        過 &= ok and (not 撞)
        行.append(f"換數字（拆巧合）：標 {拆[1]}，{中['假設']} 算 {結.get(中['說法'])}{('✓' if ok else '✗')}" + (f"；別的假設也對上 {'、'.join(撞)} ✗" if 撞 else '；別的假設都對不上 ✓'))
    else:
        過 = False
        行.append(f'換數字：出不了題（{因}）→ 巧合拆不穿，不進測試中 ✗')
    try:
        import 訂正自測 as T
        形題 = [(f, q) for f, q in T.換形題(卡點, 題文) if f == '過去']
    except Exception:
        形題 = []
    人, 人因 = 換人物(題文)
    for 名, q in 形題 + ([(人因, 人)] if 人 else []):
        a = 假設們(q, 卡點, [(中['假設'], 中['說法'])])[0]['答']
        ok = _同值(a, 標答)
        過 &= ok
        行.append(f"換說法（{名}）：算 {a}{('✓' if ok else '✗')}")
    反, 反因 = 換所求(題文)
    if 反:
        a = 假設們(反, 卡點, [(中['假設'], 中['說法'])])[0]['答']
        ok = not _同值(a, 標答)
        過 &= ok
        行.append(f"反例（{反因}）：算 {a}，{('跟標答不同 ✓' if ok else '跟標答一樣 ✗（答案不看所求＝湊出來的）')}")
    return (過, 行)

def 回推(題文, 標答=None, 卡點=None, 假設=None, 來源='回推', 小測秒=55, 源們=None):
    if not _開('答案回推'):
        return {'行': [], '狀態': '關'}
    假設 = list(假設 or 預設假設)
    源們 = 源們 or [lambda q, k: 詞層候選源(q, k, 假設)] + [s for s in 候選源們 if s is not 詞層候選源]
    全候 = 候選們(題文, 卡點, 源們)
    詞候 = [c for c in 全候 if c.get('層') == '詞' and c.get('原')]
    句候 = [c for c in 全候 if c.get('層') == '句']
    句結 = _句回推(題文, 標答, 句候, 來源) if 句候 else None
    if not 詞候:
        return 句結 or {'行': [], '狀態': '沒卡點'}
    驗 = 驗證(題文, 詞候, 標答)
    對上集 = {id(c) for c in 驗['對上'] + 驗['方向分不開']}
    結 = [dict(c['原'], 對上標答=id(c) in 對上集 if 標答 is not None else None) for c in 詞候]
    r = _詞回推(題文, 標答, 結, 假設, 來源, 小測秒)
    if 句結:
        r = dict(r, 行=r['行'] + 句結['行'], 句子層=句結)
    return r
_被動前 = re.compile('\\b(?:is|are|was|were|be|been|being|am|get|gets|got)\\s+$', re.I)

def _回推守(題文, 卡點):
    句 = next((s for s in _句界(題文) if re.search(f'\\b{re.escape(卡點)}\\b', s)), '')
    m = re.search(f'\\b{re.escape(卡點)}\\b', 句)
    if not m:
        return None
    後 = 句[m.end():]
    if re.search('\\b(?:to|from|with|for)\\s+(?:[A-Z][a-z]+|him|her|them|his|their|each|every)\\b', 後):
        return '卡點句有移轉對象（to／from／with／for 人）'
    if re.search('\\b(?:more|fewer|less|times)\\b.*\\bthan\\b|\\bas (?:many|much)\\b', 句, re.I):
        return '卡點在比較句（more／fewer … than、as many as）'
    if _被動前.search(句[:m.start()]):
        return '卡點在 be／get 後面（被動或形容詞，不是主動動詞）'
    try:
        from nltk.corpus import wordnet as wn
        try:
            from nltk.corpus import stopwords as _sw
            停 = set(_sw.words('english'))
        except Exception:
            停 = set()
        停 |= _功能 | _代 | {'and', 'the', 'for', 'with', 'from', 'into', 'than', 'then', 'this', 'that', 'how', 'many', 'much'}
        生 = {w for w in re.findall('\\b[a-z]{3,}\\b', 題文) if w not in 停 and (not wn.synsets(w)) and (not wn.morphy(w)) and (not 已學詞(w))}
        import 詞形 as _詞
        原 = {(_詞.動詞還原(w) or (w,))[0] for w in 生}
        if len(原) >= 2:
            return f"一題有 {len(原)} 個生字（{'、'.join(sorted(生)[:4])}）"
    except Exception:
        pass
    return None

def _骨二(q):
    return hashlib.md5(' '.join(re.sub('\\b[A-Z][a-z]+\\b', 'N', re.sub('\\d[\\d,./]*', '#', q)).lower().split()).encode()).hexdigest()[:10]

def _詞回推(題文, 標答, 結, 假設, 來源, 小測秒):
    卡點 = 結[0]['卡點']
    已 = 已學詞(卡點)
    if 已:
        return {'行': [f'✅「{卡點}」已經學過（{已}），不回推'], '狀態': '已會'}
    各 = '、'.join((f"{假設中文.get(x['假設'], x['假設'])} {(x['答'] if x['答'] is not None else '拒')}" for x in 結))
    行 = [f'🔁 答案回推：「{卡點}」不認得，各假設算：{各}' + (f'；標答 {標答}' if 標答 is not None else '')]
    守 = _回推守(題文, 卡點)
    if 守:
        return {'行': 行 + [f'   ✋ {守} → 得／失／不動 三種假設都可能不對，不建候選；請寫「訂正:」教我（或回答辨別題）'], '狀態': '交老師', '因': 守}
    對上 = [x for x in 結 if x['對上標答']]
    if 標答 is not None and (not 對上):
        return {'行': 行 + ['   沒有一個假設對得上標答（可能不是這個字卡住，或要別的意思）→ 請寫「訂正:」教我'], '狀態': '沒對上'}
    if 標答 is None or len(對上) > 1:
        爭 = [(x['假設'], x['說法']) for x in (對上 if 對上 else 結) if x['答'] is not None]
        if len(爭) < 2:
            爭 = 假設
        題 = 辨別題(題文, 卡點, 爭, 含原題=標答 is None)
        if not 題:
            return {'行': 行 + [f"   {('好幾個假設都對得上' if 對上 else '沒有標答')}，也出不了分得開的辨別題 → 請寫「訂正:」教我"], '狀態': '辨別題失敗'}
        _記辨別題(dict(題, 原題=題文, 原標答=標答))
        說 = '；'.join((f'答 {v} → {卡點}＝{假設中文.get(k, k)}' for k, v in 題['各假設答'].items()))
        頭 = '好幾個假設都對得上標答（' + '、'.join((假設中文.get(x['假設'], x['假設']) for x in 對上)) + '）' if 對上 else '沒有標答'
        return {'行': 行 + [f"❔ {頭} → 辨別題（{題['變形']}）：{題['題']}", f'   {說}', '   老師回這題的答案（題目.txt 寫這題＋「答案: N」）我就知道是哪個'], '狀態': '辨別題', '辨別題': 題}
    中 = 對上[0]
    驗過, 驗行 = _回推驗(題文, 標答, 卡點, 中, 假設)
    cid = hashlib.md5(f'{卡點}|回推'.encode()).hexdigest()[:10]
    舊 = next((x for x in 讀候選() if x.get('id') == cid), None)
    列 = [x for x in 讀候選() if x.get('id') != cid]
    版 = 1 if not 舊 else 舊.get('版本', 1) + (0 if 舊.get('右英') == 中['說法'] else 1)
    d = {'id': cid, '層': '詞', '左': 卡點, '右': 中['說法'], '右英': 中['說法'], '詞形': True, '狀態': '候選', '版本': 版, '來源': 來源, '轉正要骨架': 3, **({'歷史': (舊.get('歷史') or []) + [{k: 舊.get(k) for k in ('版本', '狀態', '右英', '日期', '來源')}]} if 舊 and 版 != 舊.get('版本', 1) else {}), '標籤': '自學', '來源題': 題文, '答': str(標答), '日期': time.strftime('%Y-%m-%d %H:%M'), '帳': {'用到': 0, '對': 0, '錯': 0, '拒': 0}, '回推': {'假設': {x['假設']: str(x['答']) if x['答'] is not None else None for x in 結}, '驗': 驗行}}
    寫候選(列 + [d])
    測過, 測行, 沒 = 小測(cid, 題文, 標答, 卡點, 中['說法'], 秒上限=小測秒)
    列 = 讀候選()
    d = next((x for x in 列 if x.get('id') == cid))
    d.update(小測=測行, 小測沒過=沒[:5])
    猜 = f"我猜 {卡點} 是{假設中文.get(中['假設'], 中['假設'])}（{_算式說(題文, 標答)} 對上標答）"
    if 驗過 and 測過 and 測試中開():
        d.update(狀態='測試中', 測試中起=time.strftime('%Y-%m-%d %H:%M'))
        頭 = f'💡 {猜}，已放進測試中（#{cid}；答案先只進通報欄，不同題對 ≥3 且錯 0 才轉正）'
        態 = '測試中'
    else:
        d['退回因'] = '；'.join(([] if 驗過 else ['回推驗沒過']) + ([] if 測過 else ['小測沒過']) + ([] if 測試中開() else ['測試中關']))
        頭 = f"🧪 {猜}，但{d['退回因']} → 留在候選（#{cid}）"
        態 = '候選'
    寫候選(列)
    _記事件(來源=來源, 來源類='回推', 層='詞', 左=卡點, 右=中['說法'], 結果=態, 題=題文[:200])
    return {'行': 行 + [頭] + [f'   {x}' for x in 驗行] + [f'   {測行}'] + ([f"   沒過的：{'；'.join(沒[:2])}"] if 沒 else []), '狀態': 態, 'id': cid}

def _句答(q, 關係們):
    q2, 用 = 幹枝改寫(_詞層底(q)[0], set(關係們))
    return _引擎答(q2)[0] if 用 else None

def _句回推(題文, 標答, 候, 來源='回推'):
    驗 = 驗證(題文, 候, 標答)
    各 = '、'.join((f"{c['名']} {(c['答'] if c['答'] is not None else '拒')}" for c in 候))
    行 = [f'🌳 句子層候選（幹枝）：{各}' + (f'；標答 {標答}' if 標答 is not None else '')]
    對上 = 驗['對上'] if 標答 is not None else [c for c in 候 if c.get('答') is not None]
    if 標答 is not None and (not 對上):
        return {'行': 行 + ['   句子層候選都對不上標答'], '狀態': '沒對上', '層': '句', '候選': 候}
    拆, 拆因 = 拆巧合換數字(題文, 標答 if 標答 is not None else 對上[0]['答']) if 對上 else (None, '沒有算得出的候選')
    if len(對上) > 1 or 標答 is None:
        if 拆:
            各變 = {c['候選']: _句答(拆[0], c['關係們']) for c in 對上}
            if 標答 is not None:
                留 = [c for c in 對上 if _同值(各變[c['候選']], 拆[1])]
                if len(留) == 1:
                    行.append(f"   好幾個候選對上 → 拆巧合換數字分開（標 {拆[1]}）：留 {留[0]['名']}")
                    對上 = 留
            值 = [str(v) for v in 各變.values()]
            if len(對上) > 1 or 標答 is None:
                if None not in 各變.values() and len(set(值)) == len(值) and (len(值) > 1):
                    題 = {'題': 拆[0], '各假設答': {c['名']: str(各變[c['候選']]) for c in 對上}, '變形': '拆巧合換數字', '卡點': '幹枝', '層': '句'}
                    _記辨別題(dict(題, 原題=題文, 原標答=標答))
                    return {'行': 行 + [f'❔ 句子層候選分不開 → 辨別題：{拆[0]}', '   ' + '；'.join((f'答 {v} → {k}' for k, v in 題['各假設答'].items()))], '狀態': '辨別題', '辨別題': 題, '層': '句', '候選': 候}
        if len(對上) > 1 or 標答 is None:
            return {'行': 行 + [f"   {('沒有標答' if 標答 is None else '好幾個候選對上')}，也出不了分得開的辨別題（{拆因 or '換數字後答案一樣'}）"], '狀態': '辨別題失敗', '層': '句', '候選': 候}
    中 = 對上[0]
    別 = [c for c in 候 if c is not 中]
    過, 驗行 = (True, [])
    if 拆:
        a = _句答(拆[0], 中['關係們'])
        撞 = [c['名'] for c in 別 if _同值(_句答(拆[0], c['關係們']), 拆[1])]
        ok = _同值(a, 拆[1])
        過 &= ok and (not 撞)
        驗行.append(f"換數字（拆巧合）：標 {拆[1]}，{中['名']} 算 {a}{('✓' if ok else '✗')}" + (f"；別的候選也對上 {'、'.join(撞)} ✗" if 撞 else ''))
    else:
        過 = False
        驗行.append(f'換數字：出不了題（{拆因}）→ 沒驗，不進測試中')
    反, 反因 = 換所求(題文)
    if 反:
        a = _句答(反, 中['關係們'])
        ok = not _同值(a, 標答)
        過 &= ok
        驗行.append(f"反例（{反因}）：算 {a}，{('跟標答不同 ✓' if ok else '跟標答一樣 ✗')}")
    列們 = []
    for k in 中['關係們']:
        cid = '幹枝' + hashlib.md5(k.encode()).hexdigest()[:8]
        列們.append({'id': cid, '層': '幹枝', '關係': k, '左': f'幹枝:{k}', '右': '接現有讀法', '右英': '接現有讀法', '版本': 1, '轉正要骨架': 3, '來源': 來源, '標籤': '自學', '來源題': 題文, '答': str(標答), '日期': time.strftime('%Y-%m-%d %H:%M'), '回推': {'候選': {c['名']: str(c['答']) if c['答'] is not None else None for c in 候}, '驗': 驗行}, '例': list(zip(中['用到的原文段'], 中['改成']))[:3]})
    猜 = f"句子層：{'＋'.join(中['關係們'])} 接上樹枝後整題算 {中['答']}，對上標答"
    if 過 and 測試中開():
        現 = {d.get('id'): d for d in 讀候選()}
        新 = [d for d in 列們 if d['id'] not in 現 or 現[d['id']].get('狀態') == '候選']
        if 新:
            ids = {d['id'] for d in 新}
            寫候選([x for x in 讀候選() if x.get('id') not in ids] + [dict(d, 狀態='測試中', 帳={'用到': 0, '對': 0, '錯': 0, '拒': 0}, 測試中起=time.strftime('%Y-%m-%d %H:%M')) for d in 新])
        頭, 態 = (f"💡 {猜}，{('已放進' if 新 else '早已在')}測試中（{'、'.join(('#' + d['id'] for d in 列們))}；答案只進通報欄）", '測試中')
    else:
        頭, 態 = (f"🧪 {猜}，但{('回推驗沒過' if not 過 else '測試中關')} → 不收", '候選')
    _記事件(來源=來源, 來源類='回推', 層='幹枝', 左='+'.join(中['關係們']), 右='接現有讀法', 結果=態, 題=題文[:200])
    return {'行': 行 + [頭] + [f'   {x}' for x in 驗行], '狀態': 態, '層': '句', '選': 中, '候選': 候}

def 已學詞(w):
    w = (w or '').lower()
    if not w or not 自學開():
        return None
    for d in _生效():
        for l, r in 詞形對(d):
            if l.lower() == w:
                return f"{d['左']}→{d['右英']} #{d['id']} v{d.get('版本', 1)}（{l}→{r}）"
    return None
選讀法歧義 = ('混裝分裝', '起始量', '倍數多', '錢單位')

def 選讀法們():
    if not 自學開():
        return []
    試 = set((x for x in os.environ.get('訂正候選試', '').split(',') if x))
    關 = set((x for x in os.environ.get('訂正候選關', '').split(',') if x))
    out = []
    for d in 讀候選():
        if d.get('層') != '選讀法' or d.get('id') in 關:
            continue
        if not (d.get('狀態') == '自學' or d.get('id') in 試):
            continue
        if not isinstance(d.get('條件字'), list) or not d.get('歧義') or (not d.get('選')):
            continue
        out.append(d)
    return out

def 選讀法(q, 歧義):
    for d in 選讀法們():
        if d['歧義'] != 歧義:
            continue
        for w in d['條件字']:
            if re.search("(?<![\\w'])" + '\\s+'.join((re.escape(x) for x in str(w).split())) + "(?![\\w'])", q, re.I):
                return (d['選'], d)
    return (None, None)

def 選(號, 鍵, 來源='使用者', 題文=None):
    import 雙解
    q = 題文 or 雙解.找題(號)
    if not q:
        return [f'找不到題號 {號}（驗收半／隨機驗收不准看；自編題用 --題 "<題文>"）']
    import 引擎
    r = 引擎.解(q)
    條 = r.get('條件答案') or []
    if not 條:
        return [f"{號}：沒有條件答案（主答欄 {r['欄']} {r['答']}；只有主答欄拒＋命中已登記歧義型才出）"]
    i = {'A': 0, 'a': 0, '1': 0, 'B': 1, 'b': 1, '2': 1}.get(鍵)
    c = 條[i] if i is not None else next((x for x in 條 if x['鍵'] == 鍵), None)
    if not c:
        return [f"{號}：讀法只有 {'／'.join((x['鍵'] for x in 條))}（或 A／B），沒有 {鍵}"]
    型 = r.get('條件歧義')
    列 = 讀候選()
    舊 = next((d for d in 列 if d.get('層') == '選讀法' and d.get('題號') == 號 and (d.get('歧義') == 型)), None)
    今 = time.strftime('%Y-%m-%d %H:%M')
    新 = {'歧義': 型, '選': c['鍵'], '答': c['答'], '條件字': [r.get('條件觸發') or q.strip()], '狀態': '自學', '來源': 來源, '左': f"{型}：{r.get('條件觸發') or 號}", '右英': f"選 {c['鍵']}", '日期': 今}
    if 舊:
        if 舊.get('選') == c['鍵']:
            return [f"{號}：已經選過 {c['鍵']}（#{舊['id']} v{舊.get('版本', 1)}），不重記"]
        舊.setdefault('歷史', []).append({k: 舊.get(k) for k in ('選', '答', '來源', '日期', '版本')})
        舊.update(新, 版本=舊.get('版本', 1) + 1)
        d = 舊
    else:
        d = dict(新, id=hashlib.md5(f'選讀法|{號}|{型}'.encode('utf-8')).hexdigest()[:10], 層='選讀法', 標籤='自學', 題號=號, 來源題=q, 其他讀法=[{'鍵': x['鍵'], '答': x['答']} for x in 條 if x is not c], 版本=1)
        列.append(d)
    寫候選(列)
    _記事件(來源類=_來源類(來源), 層='選讀法', id=d['id'], 歧義=型, 選=c['鍵'], 題號=號, 結果='上線')
    return [f"{號}：{型} 選 {c['鍵']}（答 {c['答']}）→ 訂正候選 #{d['id']} v{d.get('版本', 1)}（層＝選讀法，條件字 {d['條件字'][0][:60]}）", f"  其他讀法：{'／'.join((x['鍵'] + ' ' + x['答'] for x in 條 if x is not c))}；主答欄照舊 {r['欄']}"]
_be = {'is', 'are', 'was', 'were', 'be', 'been', 'being', 'remain', 'remains', 'remained', 'stay', 'stays', 'stayed', 'seem', 'seems', 'get', 'got'}
_副 = {'still', 'now', 'currently', 'already', 'not', 'all', 'also', 'only', 'just', 'then', 'left', 'really', 'fully'}
_功能 = {'a', 'an', 'the', 'of', 'to', 'for', 'on', 'in', 'at', 'by', 'with', 'and', 'or', 'but', 'this', 'that', 'these', 'those', 'there', 'here', 'how', 'many', 'much', 'what', 'which', 'some', 'any', 'each', 'every', 'his', 'her', 'their', 'its', 'my', 'our', 'your', 'if', 'when', 'after', 'before', 'than', 'from', 'into', 'out', 'up', 'off', 'more', 'less', 'so', 'as'}
_代 = {'he', 'she', 'they', 'i', 'we', 'you', 'him', 'her', 'them', 'us', 'me', 'everyone', 'someone', 'nobody', 'anyone'}
_人名詞 = {'man', 'woman', 'men', 'women', 'boy', 'girl', 'boys', 'girls', 'kid', 'kids', 'child', 'children', 'teacher', 'teachers', 'student', 'students', 'friend', 'friends', 'mom', 'dad', 'mother', 'father', 'brother', 'sister', 'person', 'people', 'worker', 'workers', 'player', 'players', 'staff', 'guest', 'guests', 'family', 'baby', 'doctor', 'nurse', 'coach'}

def _是範圍詞(w, 範圍詞):
    w = w.lower()
    return any((w in (x, x + 's', x + 'es') or (w.endswith('ies') and x.endswith('y') and (w[:-3] == x[:-1])) for x in 範圍詞))

def _是人(w, 句首):
    lw = w.lower()
    if lw in _代 or lw in _人名詞:
        return True
    return w[:1].isupper() and lw not in _功能 and (not 句首) and (lw not in _be)

def 描述對象(q, a, b):
    頭 = max(q.rfind('.', 0, a), q.rfind('?', 0, a), q.rfind('!', 0, a)) + 1
    尾候 = [i for i in (q.find('.', b), q.find('?', b), q.find('!', b)) if i >= 0]
    前 = re.findall("[A-Za-z][A-Za-z'\\-]*|\\d[\\d,.]*", q[頭:a])
    後 = re.findall("[A-Za-z][A-Za-z'\\-]*|\\d[\\d,.]*", q[b:min(尾候) if 尾候 else len(q)])
    i = len(前) - 1
    while i >= 0 and 前[i].lower() in _副:
        i -= 1
    if i >= 0 and 前[i].lower() in _be:
        j = i - 1
        while j >= 0 and (前[j].lower() in _副 or 前[j].lower() in ('not',)):
            j -= 1
        if j >= 0 and '--不要訂正位置收窄' not in sys.argv:
            k = j - 1 if j >= 1 and 前[j - 1].lower() in _限定 else j
            if k >= 2 and 前[k - 1].lower() == 'of' and (前[k - 2].lower() not in _量詞) and (not 前[k - 2][:1].isdigit()):
                j = k - 2
        if j >= 0:
            w = 前[j]
            return ('謂語', w, _是人(w, 句首=j == 0) or (j == 0 and w[:1].isupper() and (w.lower() not in _功能) and (not w.lower().endswith('s'))))
        return ('不明', None, False)
    if 後 and re.fullmatch("[a-z][a-z'\\-]*", 後[0]) and (後[0] not in _功能) and (後[0] not in _be):
        return ('定語', 後[0], 後[0].lower() in _人名詞)
    if i >= 0 and re.fullmatch("[A-Za-z][a-z'\\-]*", 前[i]) and (前[i].lower() not in _功能):
        return ('後置', 前[i], False)
    return ('不明', None, False)
_限定 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'your', 'this', 'that', 'these', 'those'}
_量詞 = {'most', 'some', 'all', 'none', 'half', 'many', 'few', 'rest', 'each', 'any', 'both', 'majority', 'number', 'percent', 'part', 'lots', 'quarter', 'third', 'fifth', 'several', 'remainder', 'one', 'two', 'three', 'four', 'five', 'ten', 'dozen', 'dozens', 'hundreds', 'thousands', 'much', 'more', 'less', 'fraction', 'total', 'set', 'group', 'row', 'rows', 'block', 'batch'}

def 問句規則(d):
    if '--不要訂正位置收窄' in sys.argv:
        return False
    左 = d.get('左', '')
    if not re.match('(?i)(how|what|which|who|when|where|why)\\b', 左):
        return False
    src = d.get('來源題') or ''
    m = _左式(左).search(src)
    return bool(m) and _句尾(src, m.end()) == '?'

def _句尾(q, b):
    尾候 = [i for i in (q.find('.', b), q.find('?', b), q.find('!', b)) if i >= 0]
    return q[min(尾候)] if 尾候 else ''
_助 = {'has', 'have', 'had', 'will', 'would', 'did', 'does', 'do', 'can', 'could', 'should', 'must', 'may', 'might', 'just'}

def 人主動(q, a):
    頭 = max(q.rfind('.', 0, a), q.rfind('?', 0, a), q.rfind('!', 0, a)) + 1
    前 = re.findall("[A-Za-z][A-Za-z'\\-]*|\\d[\\d,.]*", q[頭:a])
    i = len(前) - 1
    while i >= 0 and (前[i].lower() in _副 or 前[i].lower() in _助):
        i -= 1
    if i < 0 or 前[i].lower() in _be:
        return False
    w = 前[i]
    return _是人(w, 句首=i == 0) or (i == 0 and w[:1].isupper() and (w.lower() not in _功能) and (w.lower() not in _be))

def 被動帶受詞(q, b):
    if '--不要訂正被動受詞' in sys.argv:
        return False
    return bool(re.match('\\s+(?:\\d|to\\b)', q[b:]))
_條件鍵 = ('主詞', '非主詞', '受詞', '非受詞', '後接數字', '句型', '句含', '句不含', '題含')

def _片語在(片, 文):
    ws = 片.lower().split()
    if not ws:
        return False
    式 = '\\s+'.join((re.escape(w) for w in ws[:-1])) + ('\\s+' if len(ws) > 1 else '') + re.escape(ws[-1]) + '(?:s|es)?'
    return bool(re.search("(?<![\\w'])" + 式 + "(?![\\w'])", 文, re.I))

def 合條件(q, a, b, 條):
    if not 條:
        return True
    頭 = max(q.rfind('.', 0, a), q.rfind('?', 0, a), q.rfind('!', 0, a)) + 1
    尾候 = [i for i in (q.find('.', b), q.find('?', b), q.find('!', b)) if i >= 0]
    尾 = min(尾候) if 尾候 else len(q)
    句 = q[頭:尾 + 1]
    詞 = "[A-Za-z][A-Za-z'\\-]*|\\d[\\d,.]*"
    前 = [w for w in re.findall(詞, q[頭:a]) if w.lower() not in _副 and w.lower() not in _助][-3:]
    後 = re.findall(詞, q[b:尾])[:4]
    if 條.get('主詞') and (not any((_是範圍詞(w, 條['主詞']) for w in 前))):
        return False
    if 條.get('非主詞') and any((_是範圍詞(w, 條['非主詞']) for w in 前)):
        return False
    if 條.get('受詞') and (not any((_是範圍詞(w, 條['受詞']) for w in 後))):
        return False
    if 條.get('非受詞') and any((_是範圍詞(w, 條['非受詞']) for w in 後)):
        return False
    接數 = bool(後) and 後[0][:1].isdigit()
    if 條.get('後接數字') is True and (not 接數):
        return False
    if 條.get('後接數字') is False and 接數:
        return False
    if 條.get('句型') == '問句' and (not 句.rstrip().endswith('?')):
        return False
    if 條.get('句型') == '陳述句' and 句.rstrip().endswith('?'):
        return False
    if 條.get('句含') and (not any((_片語在(w, 句) for w in 條['句含']))):
        return False
    if 條.get('句不含') and any((_片語在(w, 句) for w in 條['句不含'])):
        return False
    if 條.get('題含') and (not any((_片語在(w, q) for w in 條['題含']))):
        return False
    return True

def 條件說(條):
    if not 條:
        return '（無條件）'
    名 = {'主詞': '主詞是', '非主詞': '主詞不是', '受詞': '後面有', '非受詞': '後面沒有', '句含': '句中有', '句不含': '句中沒有', '題含': '題中有'}
    out = [f"{名[k]} {'/'.join(條[k])}" for k in 名 if 條.get(k)]
    if 條.get('後接數字') is not None:
        out.append('後面緊接數字' if 條['後接數字'] else '後面不接數字')
    if 條.get('句型'):
        out.append(f"限{條['句型']}")
    return '；'.join(out) or '（無條件）'
_分詞快取 = {}

def 分詞規則(d):
    if '--不要訂正動詞位置' in sys.argv:
        return False
    鍵 = (d.get('id'), d.get('版本'), d.get('左'))
    if 鍵 not in _分詞快取:
        src = d.get('來源題') or ''
        m = _左式(d.get('左', '')).search(src) if d.get('左') else None
        _分詞快取[鍵] = bool(m) and 描述對象(src, m.start(), m.end())[0] == '謂語'
    return _分詞快取[鍵]

def 記帳(用, 判):
    ids = {m.group(1): int(m.group(2)) for s in 用 for m in [re.search('#(\\w+) v(\\d+)', s)] if m}
    if not ids:
        return
    列 = 讀候選()
    for d in 列:
        if d.get('id') in ids and ids[d['id']] == d.get('版本', 1):
            帳 = d.setdefault('帳', {'用到': 0, '對': 0, '錯': 0, '拒': 0})
            帳['用到'] += 1
            帳[判] = 帳.get(判, 0) + 1
            if 判 == '錯':
                d.setdefault('錯例', []).append(f"{time.strftime('%m-%d %H:%M')} v{d.get('版本', 1)}")
                d['錯例'] = d['錯例'][-10:]
            if d.get('狀態') == '自學' and 帳.get('錯', 0) >= _參數('訂正降級錯次', 3) and (帳.get('錯', 0) > 帳.get('對', 0)):
                因 = f"錯 {帳['錯']} 次 ≥ 訂正降級錯次 {_參數('訂正降級錯次', 3)}，且錯多於對（對 {帳.get('對', 0)}）"
                d.setdefault('歷史', []).append({k: d.get(k) for k in ('版本', '右', '右英', '範圍', '範圍詞', '日期', '來源', '帳', '章')})
                d.update(狀態='候選', 版本=d.get('版本', 1) + 1, 降級因=因, 帳={'用到': 0, '對': 0, '錯': 0, '拒': 0})
                _記事件(來源='降級', 來源類=_來源類(d.get('來源', '使用者')), 層='詞', 左=d['左'], 右=d.get('右'), 結果='降級', 題='', 因=因, id=d['id'])
    寫候選(列)

def _參數(名, 預):
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        v = 團隊參數.get(名, 預)
        return 預 if v is None else v
    except Exception:
        return 預

def _開(名):
    return str(_請求.取(名, '1')) != '0'

def 解析(行):
    行們 = [l for l in str(行).splitlines() if l.strip()]
    if len(行們) > 1:
        各 = [解析(l) for l in 行們]
        if any((x is None for x in 各)):
            return None
        主 = [x for x in 各 if x['層'] == '句型']
        詞 = [x for x in 各 if x['層'] == '詞']
        if len(主) != 1 or len(詞) + 1 != len(各) or (not _開('訂正鏈式學詞')):
            return None
        return dict(主[0], 鏈=詞)
    行 = 行們[0] if 行們 else ''
    if _開('訂正接到概念'):
        mc = _四().解析概念(行)
        if mc:
            return mc
    mx = re.match('^\\s*解釋\\s*[:：]\\s*(.+?)\\s*(?:=>|＝>|⇒)\\s*(.+?)\\s*$', 行)
    if mx:
        if not _開('訂正子句解釋'):
            return None
        JX = _JX()
        JX.代名抽槽開 = _開('訂正代名詞抽槽')
        JX.數字退抽開 = _開('訂正數字退抽')
        左式, 右式, 錯 = JX.抽槽(mx.group(1), mx.group(2))
        return {'層': '句型', '左': 左式, '右': 右式, '範圍': None, '解釋': [mx.group(1), mx.group(2)], '抽槽錯': 錯 or None}
    mj = re.match('^\\s*訂正\\s*[:：]\\s*(.+?)\\s*(?:=>|＝>|⇒)\\s*(.+?)\\s*$', 行)
    if mj:
        左j, 右j = (mj.group(1), mj.group(2))
        if _開('訂正代名詞抽槽'):
            左j, 右j = _四().代名入槽(左j, 右j)
        return {'層': '句型', '左': 左j, '右': 右j, '範圍': None}
    m = re.match('^\\s*訂正\\s*[:：]\\s*(.+?)\\s*[=＝]\\s*(.+?)\\s*$', 行)
    if not m:
        if _開('訂正說話'):
            import 訂正說話 as _說
            d = _說.解析說話(行)
            return d if d and d.get('層') == '詞' else None
        return None
    左, 右 = (m.group(1), m.group(2))
    範 = None
    m3 = re.match('^(.*?)\\s*[@＠]\\s*(.+)$', 右)
    if m3:
        右, 範 = (m3.group(1), m3.group(2))
    m2 = re.match('^第\\s*(\\d+)\\s*句$', 左)
    if m2:
        return {'層': '句', '句號': int(m2.group(1)), '左': 左, '右': 右, '範圍': 範}
    return {'層': '詞', '左': 左.lower(), '右': 右, '範圍': 範}

def _碼表項():
    try:
        d = json.load(open(詞碼檔, encoding='utf-8'))
    except Exception:
        return []
    out = []
    for 區, v in d.items():
        if 區.startswith('_') or not isinstance(v, dict):
            continue
        for k, 項 in v.items():
            if isinstance(項, dict) and (not k.startswith('_')):
                out.append((區, k, 項))
    return out

def 找右英(右):
    if re.fullmatch("[A-Za-z][A-Za-z' \\-]*", 右):
        return (右.lower(), '', None)
    if 右 in 別名:
        碼 = [f"{k}{項.get('名')}" for 區, k, 項 in _碼表項() if 項.get('名') == 右]
        return (別名[右], '（碼 ' + '／'.join(碼) + '）' if 碼 else '', None)
    候 = []
    for 區, k, 項 in _碼表項():
        名 = str(項.get('名', ''))
        if 名 == 右 or 名.split('·')[-1] == 右:
            代 = next((w for w in list(項.get('詞', [])) + list(項.get('說法', [])) if re.fullmatch("[a-z' ]+", w)), None)
            if 代:
                候.append((代, f'{k}{名}'))
    if len({c[0] for c in 候}) == 1:
        return (候[0][0], f'（碼 {候[0][1]}）', None)
    if 候:
        return (None, '', f"「{右}」對到好幾個詞碼（{'、'.join((c[1] for c in 候))}），請改寫成英文說法，例：訂正: X = {候[0][0]}")
    return (None, '', f'「{右}」我查不到對應的概念，請改寫成我已經會的英文說法（例：訂正: booked = occupied）')
_數式 = re.compile('(?<![\\w.])\\d+(?:,\\d{3})*(?:\\.\\d+)?(?![\\w.])')

def _數們(q):
    return [(m.start(), m.end(), Fraction(m.group(0).replace(',', ''))) for m in _數式.finditer(q)]

def _算式們(值們, 目標, 上限=4):
    n = len(值們)
    found = []

    def 組(idx):
        if len(idx) == 1:
            i = idx[0]
            yield (lambda v, i=i: v[i], f'n{i}')
            return
        for k in range(1, len(idx)):
            for 左 in itertools.combinations(idx, k):
                右 = tuple((x for x in idx if x not in 左))
                for fl, sl in 組(左):
                    for fr, sr in 組(右):
                        yield (lambda v, a=fl, b=fr: a(v) + b(v), f'({sl}+{sr})')
                        yield (lambda v, a=fl, b=fr: a(v) - b(v), f'({sl}-{sr})')
                        yield (lambda v, a=fl, b=fr: a(v) * b(v), f'({sl}*{sr})')
                        yield (lambda v, a=fl, b=fr: a(v) / b(v) if b(v) != 0 else None, f'({sl}/{sr})')
    for r in range(1, min(n, 上限) + 1):
        for idx in itertools.combinations(range(n), r):
            if len(found) > 200:
                return found
            for f, s in 組(idx):
                try:
                    if f(值們) == 目標:
                        found.append((f, s))
                except (TypeError, ZeroDivisionError):
                    pass
    return found

def 換數字(q, 答, 次=2, 種=0):
    try:
        目標 = Fraction(str(答).replace(',', ''))
    except Exception:
        return ([], '沒有可用的答案')
    數 = _數們(q)
    if not 數 or len(數) > 6:
        return ([], '題中數字太多或沒有數字')
    值 = [x[2] for x in 數]
    式 = _算式們(值, 目標)
    if not 式:
        return ([], '反推不出算式（可能用到 half／twice 這類文字數）')
    rnd = random.Random(種 or int(hashlib.md5(q.encode()).hexdigest()[:8], 16))
    out = []
    for _ in range(60):
        新 = []
        for v in 值:
            if v.denominator != 1:
                新.append(v)
                continue
            iv = int(v)
            if iv <= 2:
                新.append(v)
                continue
            lo, hi = (max(2, int(iv * 0.6)), max(3, int(iv * 1.4)))
            新.append(Fraction(rnd.randint(lo, hi)))
        if 新 == 值:
            continue
        答們 = set()
        for f, _s in 式:
            try:
                a = f(新)
            except (TypeError, ZeroDivisionError):
                a = None
            答們.add(a)
        if len(答們) != 1:
            continue
        a = 答們.pop()
        if a is None or a <= 0 or a.denominator != 1:
            continue
        t = q
        for (s, e, _), v in sorted(zip(數, 新), key=lambda x: -x[0][0]):
            t = t[:s] + str(v) + t[e:]
        if all((t != o[0] for o in out)):
            out.append((t, str(a)))
        if len(out) >= 次:
            break
    return (out, '' if len(out) >= 次 else f'只做出 {len(out)} 題（算式 {len(式)} 種，數字換了答案就分歧）')
_人名 = ['Mia', 'Leo', 'Nora', 'Omar', 'Ivy', 'Ravi', 'Zoe', 'Hugo']
_男名 = {'Leo', 'Omar', 'Ravi', 'Hugo'}
_物換 = {'spaces': 'spots', 'markers': 'crayons', 'pies': 'tarts', 'cookies': 'candies', 'apples': 'pears', 'cards': 'stickers', 'books': 'magazines', 'toys': 'puzzles', 'pencils': 'pens', 'seats': 'chairs', 'cupcakes': 'muffins', 'stamps': 'coins', 'marbles': 'beads', 'oranges': 'lemons', 'eggs': 'rolls', 'shells': 'stones', 'seashells': 'pebbles', 'balloons': 'kites'}
_非人名 = {'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Christmas', 'Halloween', 'Easter', 'Thanksgiving'}

def 換人物(q):
    名們 = [m.group(0) for m in re.finditer('(?<=[a-z,] )[A-Z][a-z]+', q)]
    名們 = [n for n in dict.fromkeys(名們) if n not in ('I',) and n not in _非人名]
    if 名們:
        舊 = 名們[0]
        男, 女 = (re.search('\\b(?:he|his|him|himself)\\b', q, re.I), re.search('\\b(?:she|her|hers|herself)\\b', q, re.I))
        池 = [n for n in _人名 if n not in q]
        if 男 and (not 女):
            池 = [n for n in 池 if n in _男名] or 池
        elif 女 and (not 男):
            池 = [n for n in 池 if n not in _男名] or 池
        新 = 池[0]
        return (re.sub(f'\\b{舊}\\b', 新, q), f'人名 {舊}→{新}')
    for 舊, 新 in _物換.items():
        if re.search(f'\\b{舊}\\b', q):
            單舊, 單新 = (舊[:-1], 新[:-1])
            t = re.sub(f'\\b{舊}\\b', 新, q)
            t = re.sub(f'\\b{單舊}\\b', 單新, t)
            return (t, f'物品 {舊}→{新}')
    return (None, '題中找不到可換的人名或物品')

def _答對(r, 答):
    try:
        return r.get('欄') == '主' and r.get('答') is not None and (Fraction(str(r['答'])) == Fraction(str(答).replace(',', '')))
    except Exception:
        return False

def _試解(q, cid=None):
    import 引擎
    舊 = os.environ.get('訂正候選試')
    if cid:
        os.environ['訂正候選試'] = cid
    try:
        return 引擎.解(q)
    except Exception as e:
        return {'答': None, '欄': '拒', '拒因': f'例外 {type(e).__name__}'}
    finally:
        if cid:
            if 舊 is None:
                os.environ.pop('訂正候選試', None)
            else:
                os.environ['訂正候選試'] = 舊
_單位詞 = re.compile('\\b(?:dozens?|pairs?|score|fortnights?|decades?|centur(?:y|ies)|hours?|minutes?|seconds?|days?|weeks?|months?|years?|feet|foot|inch(?:es)?|yards?|miles?|meters?|cm|km|kg|grams?|pounds?|ounces?|liters?|gallons?|quarts?|pints?|cups?|cents?|dollars?)\\b')
_族檔 = None

def 找位置(左, 右英, 題文):
    global _族檔
    句 = next((s for s in 題文正規.切句(題文, '舊') if _左式(左).search(s)), 題文)
    m = re.search('(\\d[\\d,.]*)\\s+' + re.escape(左.split()[0]), 句, re.I)
    角 = '數字後面的名詞' if m else 'be 動詞後的形容詞／分詞' if re.search('\\b(?:is|are|was|were|be|been)\\s+' + re.escape(左.split()[0]), 句, re.I) else '片語' if ' ' in 左 else '單字'
    if re.search('\\d', 右英) or _單位詞.search(右英):
        return ('換算表（數量／單位）', f'右邊「{右英}」是數量或單位；左邊在原句是{角}')
    for 區, k, 項 in _碼表項():
        for w in list(項.get('詞', [])) + list(項.get('說法', [])):
            try:
                if w == 右英 or re.fullmatch(w, 右英):
                    return (f"詞碼 {k}{項.get('名')}（{區}區）的說法", f"右邊「{右英}」是詞碼 {k}{項.get('名')} 登記的說法；左邊在原句是{角} → 同義詞")
            except re.error:
                continue
    if _通用詞形開() and len(右英.split()) >= 1:
        詞 = _詞形()
        x = 詞.動詞還原(右英.split()[0])
        if x:
            尾 = 右英.split()[1:]
            候們 = [' '.join([f] + 尾) for f in dict.fromkeys(詞.動詞變化(x[0]).values()) if f != 右英.split()[0]]
            for 區, k, 項 in _碼表項():
                for w in list(項.get('詞', [])) + list(項.get('說法', [])):
                    for c in 候們:
                        try:
                            if w == c or re.fullmatch(w, c):
                                return (f"詞碼 {k}{項.get('名')}（{區}區）的說法", f"右邊「{右英}」正規化成「{c}」（同原形 {x[0]}）是詞碼 {k}{項.get('名')} 登記的說法；左邊在原句是{角} → 同義詞")
                        except re.error:
                            continue
    if _族檔 is None:
        _族檔 = {}
        for p in MOD.glob('英文樣板_*.py'):
            try:
                _族檔[p.stem] = p.read_text(encoding='utf-8')
            except Exception:
                pass
    for 名, 文 in _族檔.items():
        for mm in re.finditer('^(\\w+)\\s*=\\s*r[\\"\'](.*' + '\\b' + re.escape(右英) + '\\b.*)[\\"\']', 文, re.M):
            return (f'族 {名} 的說法清單 {mm.group(1)}', f'右邊「{右英}」在 {名}.{mm.group(1)} 這組說法裡；左邊在原句是{角} → 句型族的同義說法')
    return ('自學區（還沒有對應的詞碼或族）', f'右邊「{右英}」在詞碼表和族說法裡都查不到；左邊在原句是{角}')
_冠詞 = re.compile('\\b(?:a|an|the)\\b\\s*', re.I)

def _表面(s):
    s = _冠詞.sub('', s.lower()).strip()
    return ' '.join((re.sub('(?:es|s)$', '', w) for w in s.split()))

def 預濾(左, 右英, 題文):
    n = len(左.split())
    if n < 1 or n > 5:
        return f'左邊 {n} 個詞（限 1～5 個詞，不能是整句）'
    if _表面(左) == _表面(右英):
        return '左右只差冠詞／單複數／大小寫'
    if re.search('\\d', 右英) and (not re.search('\\d', 左)):
        return None if re.fullmatch('(?:a |one )?(?:dozen|pair|score|couple)s?|half|twice|double|triple', 左) else '右邊是數字、左邊不是數量詞'
    位置, _因 = 找位置(左, 右英, 題文)
    if 位置.startswith('自學區'):
        return f'右邊「{右英}」不在詞碼表或族說法裡（只收系統已經會的說法）'
    if not 找位置(左, 左, 題文)[0].startswith('自學區'):
        return f'左邊「{左}」本來就是已知說法（卡住不是因為這個詞）'
    return None
_常用碼 = ('101', '121', '112', '113', '156', '201', '202', '203', '204', '205', '206', '207', '208', '163', '165', '431', '404')

def _已知清單(上限=40):
    行, 數 = ([], 0)
    for _區, k, 項 in _碼表項():
        if k not in _常用碼:
            continue
        ws = [w for w in list(項.get('詞', [])) + list(項.get('說法', [])) if re.fullmatch("[a-z' ]+", w)][:4]
        if ws and 數 < 上限:
            行.append(f"[{項.get('名')}] " + ', '.join(ws))
            數 += len(ws)
    try:
        文 = (MOD / '英文樣板_使用者規則一.py').read_text(encoding='utf-8')
        for 名, 標 in (('_用詞', '已用'), ('_空詞', '剩下（空位）')):
            m = re.search(f'^{名}\\s*=\\s*r\\"\\(\\?:(.*?)\\)\\"', 文, re.M)
            if m:
                行.append(f'[{標}] ' + ', '.join(m.group(1).split('|')[:6]))
    except OSError:
        pass
    return '\n'.join(行)

def _卡們():
    out = []
    for p in (MOD / '分層' / '變形卡').glob('*.jsonl'):
        for l in open(p, encoding='utf-8'):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if d.get('題') and d.get('期望') not in (None, ''):
                out.append((p.stem, d.get('題號', ''), d['題'], str(d['期望'])))
    return out

def _四():
    if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    import 訂正四任
    return 訂正四任

def _概念轉詞(訂正):
    JX = _JX()
    return _四().概念轉詞(訂正, JX.原形, JX.第三稱, _過去式, _詞元, _方向因)

def _方向因(左, 右):
    if not _開('訂正方向不變'):
        return None
    return _四().方向檢查(左, 右, _原形們, _動向, _JX().功能字)
_變形帳 = {}

def _記變形(cid, 名, ok):
    種 = '換數字' if 名.startswith('換數字') else '換說法' if 名.startswith(('人名', '物品')) else None
    if 種:
        c = _變形帳.setdefault(cid, {'換數字': [0, 0], '換說法': [0, 0]})[種]
        c[0] += bool(ok)
        c[1] += 1

def 小測(cid, 題文, 答, 左, 右英, 秒上限=55, 容錯=0, 範圍詞=None, 條件=None):
    t0 = time.time()
    項 = []
    if 答 is not None:
        項.append(('原題', 題文, str(答)))
        變, _因 = 換數字(題文, 答)
        項 += [('換數字', t, a) for t, a in 變]
        人, 人因 = 換人物(題文)
        if 人:
            項.append((人因, 人, str(答)))
    右式, 左式 = (_左式(右英), _左式(左))
    卡 = _卡們()
    分詞 = 分詞規則({'id': cid, '左': 左, '來源題': 題文})
    問 = 問句規則({'左': 左, '來源題': 題文})

    def _換位(q):
        位 = []
        for m in 右式.finditer(q):
            if 問 and _句尾(q, m.end()) != '?':
                continue
            關係, 對象, 是人 = 描述對象(q, m.start(), m.end())
            if 關係 in ('謂語', '定語') and 是人:
                continue
            if 分詞 and 人主動(q, m.start()):
                continue
            if 範圍詞 and (not (對象 and _是範圍詞(對象, 範圍詞))):
                continue
            if 條件 and (not 合條件(q, m.start(), m.end(), 條件)):
                continue
            位.append((m.start(), m.end()))
        for a, b in reversed(位):
            q = q[:a] + _左同形(左, 右英, q[a:b]) + q[b:]
        return q if 位 else None
    換 = [(f'卡 {s}:{i}（{右英}→{左}）', t, g, q) for s, i, q, g in 卡 if 右式.search(q) and (not 左式.search(q)) and (t := _換位(q))]
    原 = [(f'卡 {s}:{i}（本來就含 {左}）', q, g, q) for s, i, q, g in 卡 if 左式.search(q)]
    random.Random(cid).shuffle(換)
    項 = [(n, q, g, None) for n, q, g in 項] + 換[:15] + 原[:5]
    過, 沒, 跑, 基錯 = (0, [], 0, 0)
    _變形帳[cid] = {'換數字': [0, 0], '換說法': [0, 0]}

    def _判(r, g):
        有答 = r.get('欄') == '主' and r.get('答') is not None
        if g in ('拒', '拒答', 'refuse'):
            return '對' if not 有答 else '錯'
        return '拒' if not 有答 else '對' if _答對(r, g) else '錯'
    兩欄 = {'對': 0, '錯→拒': 0}
    知 = {'救回': [], '基線對': [], '退步': [], '沒救': []}
    蹤 = []
    for 名, q, g, 基q in 項:
        if time.time() - t0 > 秒上限:
            break
        r1 = _試解(q, cid)
        j1 = _判(r1, g)
        跑 += 1
        if 基q is None:
            ok = j1 == '對'
            _記變形(cid, 名, ok)
            if q not in _基線快:
                _基線快[q] = _判(_試解(q), g)
            jb = _基線快[q]
            知['救回' if jb != '對' and ok else '基線對' if jb == '對' and ok else '退步' if jb == '對' else '沒救'].append(名)
            if len(蹤) < 2:
                蹤.append(_觸發蹤(名, q, cid, r1, jb, j1))
        else:
            if 基q not in _基線快:
                _基線快[基q] = _判(_試解(基q), g)
            j0 = _基線快[基q]
            ok = not (j0 == '對' and j1 != '對' or (j0 == '拒' and j1 == '錯'))
            兩欄['對'] += j1 == '對'
            兩欄['錯→拒'] += j0 == '錯' and j1 == '拒'
            if ok and j0 != '對':
                基錯 += 1
        if ok:
            過 += 1
        else:
            沒.append(f"{名}：應 {g}，基線 {(_基線快.get(基q, '—') if 基q else '—')}→加規則 {j1}｜{q[:100]}")
    卡數 = sum((1 for n, *_ in 項[:跑] if n.startswith('卡')))
    硬 = []
    for 反 in (f'Nora is {左} to help with the 30 seats on the bus.', f'They are {左} after school, and the gym has 40 chairs.', f'The {左} girl has 12 cards.'):
        舊試 = os.environ.get('訂正候選試')
        os.environ['訂正候選試'] = cid
        try:
            _q2, 用 = 正規化(反)
        finally:
            if 舊試 is None:
                os.environ.pop('訂正候選試', None)
            else:
                os.environ['訂正候選試'] = 舊試
        if any((f'#{cid} ' in u for u in 用)):
            硬.append(f'主詞是人反例被改了：{反} → {_q2}')
    硬 += 回歸(cid)
    沒 = 硬 + 沒
    原題沒過 = any((x.startswith('原題') for x in 沒)) or bool(硬)
    行 = f"小測試 {過}/{跑} 過（原題＋變形 {跑 - 卡數}、卡片 {卡數}，跟基線比；卡片解題 對 {兩欄['對']}、判斷 錯→拒 {兩欄['錯→拒']}；基線本來就錯沒算 {基錯} 張；容錯 {容錯}" + (f"；範圍 {'、'.join(範圍詞[:6])}{('…' if len(範圍詞) > 6 else '')}" if 範圍詞 else '') + f'；{time.time() - t0:.0f} 秒' + ('，超過一分鐘沒跑完的略過' if 跑 < len(項) else '') + '）'
    回歸壞 = sum((1 for x in 沒 if x.startswith('卡') or x.startswith(('主詞是人', '回歸'))))
    行 += f"\n   ① 知識有效性：救回 {len(知['救回'])}（{'、'.join(知['救回'][:4]) or '—'}）｜基線本來就對 {len(知['基線對'])}（不算證據）｜退步 {len(知['退步'])}｜沒救 {len(知['沒救'])}\n   ② 舊能力回歸：卡片／反例 跑 {卡數}、退步 {回歸壞}（基線對→加規則非對、拒→錯、主詞是人反例、回歸卡）"
    for s in 蹤:
        行 += '\n   ' + s
    無證 = 答 is not None and _開('訂正知識有效') and (not 知['救回'])
    if 無證:
        沒 = 沒 + [f"知識有效性：原題＋變形沒有一題是「拿掉訂正不對、加上訂正才對」（基線本來就對 {len(知['基線對'])} 題）→ 證明不了這條知識有生效"]
    return (跑 > 0 and (not 原題沒過) and (not 無證) and (len(沒) <= 容錯 + (1 if 無證 else 0)) and (not 知['退步']), 行, 沒)

def _左同形(左, 右英, 原):
    try:
        if not _通用詞形開() or len(左.split()) != 1 or len(原.split()) != 1:
            return 左
        詞 = _詞形()
        x, y = (詞.動詞還原(左), 詞.動詞還原(原))
        if not x or not y:
            return 左
        新 = 詞.動詞變化(x[0]).get(y[1], 左)
        return 新[:1].upper() + 新[1:] if 原[:1].isupper() else 新
    except Exception:
        return 左

def _觸發蹤(名, q, cid, r1, jb, j1):
    舊試 = os.environ.get('訂正候選試')
    os.environ['訂正候選試'] = cid
    try:
        q2, 用 = 正規化(q)
    finally:
        if 舊試 is None:
            os.environ.pop('訂正候選試', None)
        else:
            os.environ['訂正候選試'] = 舊試
    if q2 == q:
        return f'🔎 {名}：規則沒觸發（句子沒被改寫）｜基線 {jb}→加規則 {j1}'
    前後 = [(a, b) for a, b in zip(題文正規.切句(q, '舊'), 題文正規.切句(q2, '舊')) if a != b]
    碼 = [str(x) for x in r1.get('步驟') or [] if re.search('短句：|（得）|（失）|［帳本|所求：', str(x))][:3]
    return f"🔎 {名}：命中 {'、'.join(用)}｜" + '；'.join((f'「{a}」→「{b}」' for a, b in 前後[:2])) + (f"｜語義碼 {' ／ '.join((c[:90] for c in 碼))}" if 碼 else '') + f"｜出答案的路 {r1.get('路') or '—'}｜基線 {jb}→加規則 {j1}"
_基線快 = {}
回歸卡檔 = MOD / '英文階梯' / '訂正回歸卡.jsonl'

def 回歸(試id=None):
    try:
        卡 = [json.loads(l) for l in open(回歸卡檔, encoding='utf-8') if l.strip()]
    except OSError:
        return []
    活 = {d['id'] for d in 讀候選() if d.get('狀態') == '自學'} | ({試id} if 試id else set())
    舊試 = os.environ.get('訂正候選試')
    if 試id:
        os.environ['訂正候選試'] = 試id
    out = []
    try:
        for c in 卡:
            提 = set(c.get('要用', [])) | set(c.get('不准用', []))
            if not 提 <= 活:
                continue
            q2, 用 = 正規化(c['原句'])
            ids = {m.group(1) for u in 用 for m in [re.search('#(\\w+) v', u)] if m}
            if q2 != c['期望'] or not set(c.get('要用', [])) <= ids or ids & set(c.get('不准用', [])):
                out.append(f"回歸卡「{c['名']}」：{c['原句']} → {q2}（期望 {c['期望']}；用到 {sorted(ids)}）")
    finally:
        if 試id:
            if 舊試 is None:
                os.environ.pop('訂正候選試', None)
            else:
                os.environ['訂正候選試'] = 舊試
    return out

def 池兩臂(cid, 左, 排程=True):
    sys.path.insert(0, str(MOD / '英文階梯'))
    import 外池
    p = _左式(左)
    題 = [('外池', pid, q, g) for _s, pid, q, g in 外池.外池題() if p.search(q)]
    題 += [(h + '半', 號, q, g) for h, _名, 號, q, g in 外池.切半題() if p.search(q)]
    if not 題:
        return ({'題數': 0}, [])
    if 排程:
        try:
            sys.path.insert(0, '__internal__/團隊系統')
            from 排程守門 import 守門
            守門('訂正吸收器', f'自學規則 {cid}（{左}）外池兩臂 {len(題)} 題', mb=700, 分=max(2, len(題) // 40), 優先='中', 最多等分=20, argv=[])
        except SystemExit:
            return ({'題數': len(題), '排程': '排不到'}, [])
        except Exception:
            pass
    a0 = 外池._跑([(q, g) for _, _, q, g in 題], (f'訂正候選關={cid}',))
    a1 = 外池._跑([(q, g) for _, _, q, g in 題], ())
    移, 例, 計 = ({}, [], {'對': 0, '錯': 0, '拒': 0})
    for (尺, pid, q, g), (j0, r0), (j1, r1) in zip(題, a0, a1):
        k1 = j1 if j1 in ('對', '拒') else '錯'
        計[k1] += 1
        if j0 != j1:
            k = f'{j0}→{j1}'
            移[k] = 移.get(k, 0) + 1
            if 尺 != '驗收半' and len(例) < 3 and (j1 in ('錯', '拒')) and (j0 in ('對', '拒')):
                例.append(f"[{k}] {pid}：{q[:140]}（標 {g}，自學後 {r1.get('value')}）")
    return ({'題數': len(題), '移': 移, '計': 計}, 例)
事件檔 = MOD / '英文階梯' / '訂正事件.jsonl'
if os.environ.get('訂正候選檔'):
    事件檔 = Path(os.environ.get('訂正事件檔') or str(CAND) + '.事件.jsonl')

def _記事件(**k):
    if 暫時中():
        return
    try:
        _追加(事件檔, json.dumps(dict(時間=time.strftime('%Y-%m-%d %H:%M:%S'), **k), ensure_ascii=False))
    except OSError:
        pass

def _來源類(來源):
    if str(來源).startswith('追問'):
        return '追問'
    return '模型' if str(來源).startswith('模型') else '線長' if str(來源).startswith('線長') else str(來源)
_結果頭 = (('📘', '上線'), ('🔁', '改版'), ('⚔', '衝突上線'), ('🧪', '沒過'), ('✅', '已會'), ('❓', '問'), ('📝', '待線長'), ('🚧', '待學'), ('↩', '章退回'), ('🔖', '已蓋章待測'), ('⏳', '待驗'))

def _學倉鼠段(題文, 答, 訂正, 來源='自查', 依據=None):
    cid = hashlib.md5(f"倉鼠段|{題文}|{訂正.get('段')}".encode()).hexdigest()[:10]
    列 = 讀候選()
    if any((x.get('id') == cid for x in 列)):
        return [f"✅ 倉鼠段候選 #{cid} 已登記過（段 {訂正.get('段')}）"]
    d = {'id': cid, '層': '倉鼠段', '標籤': '自查', '左': 訂正.get('左'), '右': 訂正.get('右'), '右英': 答, '段': 訂正.get('段'), '取段層': 訂正.get('取段層'), '狀態': '待驗', '版本': 1, '來源': 來源, '來源題': 題文, '答': 答, '依據': 依據, '日期': time.strftime('%Y-%m-%d %H:%M'), '帳': {'用到': 0, '對': 0, '錯': 0, '拒': 0}, '自查驗': 訂正.get('驗') or []}
    if 測試中開():
        d.update(狀態='測試中', 測試中起=time.strftime('%Y-%m-%d %H:%M'))
    寫候選(列 + [d])
    return [f"⏳ 倉鼠段候選 #{cid}（段 {訂正.get('段')}，{訂正.get('取段層')}）三關過、{('測試中（答案只進通報欄）' if d['狀態'] == '測試中' else '待外池兩臂驗')}：答 {答}"]

def 學(題文, 答, 訂正, 排程=True, 來源='使用者', 依據=None):
    if 訂正.get('層') == '概念':
        詞, 因 = _概念轉詞(訂正)
        if not 詞:
            行 = [f"❓ 接到概念「{訂正.get('左')} => {訂正.get('節點')}」不能收：{因}"]
            _記事件(來源=來源, 來源類=_來源類(來源), 層='概念', 左=訂正.get('左'), 右=訂正.get('節點'), 結果='其他', 題=題文[:200])
            return 行
        訂正 = 詞
    if 訂正.get('層') == '句':
        行 = _句層(題文, 答, 訂正, 排程, 來源)
    elif 訂正.get('層') == '句型':
        行 = _學句型(題文, 答, 訂正, 來源)
    elif 訂正.get('層') == '倉鼠段':
        行 = _學倉鼠段(題文, 答, 訂正, 來源, 依據)
    else:
        行 = _學(題文, 答, 訂正, 排程, 來源, 依據)
    結 = next((k for 頭, k in _結果頭 if 行 and 行[0].startswith(頭)), '其他')
    _記事件(來源=來源, 來源類=_來源類(來源), 層=訂正.get('層'), 左=訂正.get('左'), 右=訂正.get('右'), 結果=結, 題=題文[:200])
    return 行
GPT標記 = '自學規則（GPT 訂正）'
舊題範圍們 = ('外池', 'train', 'GPT')

def _舊題(範圍):
    out = []
    if '外池' in 範圍 or 'train' in 範圍:
        sys.path.insert(0, str(MOD / '英文階梯'))
        import 外池
        if '外池' in 範圍:
            out += [('外池', pid, q, g) for _s, pid, q, g in 外池.外池題()]
        if 'train' in 範圍:
            out += [('train', 號, q, g) for h, _名, 號, q, g in 外池.切半題() if h == '開發']
    if 'GPT' in 範圍:
        夾 = MOD.parents[2] / '封存' / 'GPT出題'
        for p in sorted(夾.glob('開發_*.jsonl')) if 夾.is_dir() else []:
            for l in open(p, encoding='utf-8'):
                if l.strip():
                    r = json.loads(l)
                    out.append(('GPT', r.get('題號'), r.get('題目') or '', r.get('標答')))
    return out

def 舊題檢測(cid, 範圍=舊題範圍們, 只觸發=True, 上限=80, 秒上限=600):
    題們 = _舊題(範圍)
    if 只觸發:
        舊試 = os.environ.get('訂正候選試')
        os.environ['訂正候選試'] = cid
        try:
            題們 = [t for t in 題們 if t[2] and any((f'#{cid} ' in u for u in 正規化(t[2])[1]))]
        finally:
            os.environ.pop('訂正候選試', None) if 舊試 is None else os.environ.__setitem__('訂正候選試', 舊試)
    結 = {'題數': 0, '救': 0, '壞': 0, '計': {}, '例': [], '觸發': len(題們), '範圍': list(範圍)}
    t0 = time.time()
    for 尺, pid, q, g in 題們[:上限]:
        if time.time() - t0 > 秒上限:
            結['超時'] = True
            break
        舊關 = os.environ.get('訂正候選關')
        os.environ['訂正候選關'] = ','.join((x for x in (舊關 or '').split(',') + [cid] if x))
        try:
            r0 = _試解(q)
        finally:
            os.environ.pop('訂正候選關', None) if 舊關 is None else os.environ.__setitem__('訂正候選關', 舊關)
        r1 = _試解(q, cid)
        j0 = '對' if _答對(r0, g) else '拒' if r0.get('欄') != '主' or r0.get('答') is None else '錯'
        j1 = '對' if _答對(r1, g) else '拒' if r1.get('欄') != '主' or r1.get('答') is None else '錯'
        救 = j0 != '對' and j1 == '對'
        壞 = j0 == '對' and j1 != '對' or (j0 == '拒' and j1 == '錯')
        c = 結['計'].setdefault(尺, [0, 0, 0])
        c[0] += 1
        c[1] += 救
        c[2] += 壞
        結['題數'] += 1
        結['救'] += 救
        結['壞'] += 壞
        if (救 or 壞) and len(結['例']) < 4:
            結['例'].append(f'[{j0}→{j1}] {尺} {pid}')
    return 結

def 學並檢測(題文, 答, 訂正, 來源='模型:openai-GPT監看', 範圍=舊題範圍們, 只觸發=True):
    寫法 = 訂正.get('層') if not 訂正.get('解釋') else '解釋'
    if 訂正.get('層') == '概念':
        詞, 因 = _概念轉詞(訂正)
        if not 詞:
            結 = {'行': [f"❓ 接到概念「{訂正.get('左')} => {訂正.get('節點')}」不能收：{因}"], '生效': False}
        else:
            結 = _學並檢測(題文, 答, 詞, 來源, 範圍, 只觸發)
            結['行'] = [f"🧩 接到概念：{訂正['左']} => {訂正['節點']}（換成已會說法「{詞['右']}」）"] + 結['行']
    else:
        結 = _學並檢測(題文, 答, 訂正, 來源, 範圍, 只觸發)
    結['寫法'] = 寫法
    碰 = {結.get('id')} | {c.get('id') for c in 結.get('鏈') or []}
    結['列'] = [x for x in 讀候選() if x.get('id') in 碰 and x.get('id')]
    if not 結.get('生效') and _開('訂正概念族'):
        try:
            句 = 訂正.get('解釋', [None])[0] if 訂正.get('解釋') else _四().填槽(訂正.get('左') or '')
            結['概念族'] = _四().附近概念族(句)
        except Exception as e:
            結['概念族錯'] = f'{type(e).__name__}: {e}'[:120]
    return 結

def _學並檢測(題文, 答, 訂正, 來源='模型:openai-GPT監看', 範圍=舊題範圍們, 只觸發=True):
    鏈結, 新詞id = ([], [])
    詞網退 = []
    if _開('訂正詞網同類'):
        for w in ([訂正] if 訂正.get('層') == '詞' else []) + list(訂正.get('鏈') or []):
            結論, 說 = 詞網同類(w['左'], w['右'])
            w['詞網'] = 結論
            if 結論 == '不同類':
                詞網退.append(f"「{w['左']} = {w['右']}」{說}")
    if 詞網退:
        return {'行': [f"❓ 詞層訂正拒收（詞網不同類）：{'；'.join(詞網退)}——換一個意思同類的已會動詞（例 toss→throw／give 要看 WordNet 是否同屬移轉移動）"], '生效': False, '鏈': [{'詞': f"{w['左']} = {w['右']}", '頭': '❓' if w.get('詞網') == '不同類' else '', 'id': None, '新': False, '詞網': w.get('詞網')} for w in 訂正.get('鏈') or []] or None, '詞網退': len(詞網退)}
    for w in 訂正.get('鏈') or []:
        JX = _JX()
        改題, _u = JX.套(題文, [{'id': '鏈主', '左句型': 訂正['左'], '右句型': 訂正['右']}])
        前 = {x.get('id'): x.get('狀態') for x in 讀候選() if x.get('層') == '詞'}
        w行 = 學(改題, 答, w, 排程=False, 來源=來源)
        w頭 = str((w行 or [''])[0])
        mm = re.search('#([0-9a-f]{10})', w頭)
        新 = bool(w頭.startswith(('📘', '🔁', '⚔')) and mm and (前.get(mm.group(1)) != '自學'))
        鏈結.append({'詞': f"{w['左']} = {w['右']}", '行': [str(x) for x in w行 or []][:3], '頭': w頭[:1], 'id': mm.group(1) if mm else None, '新': 新, '改題有詞': 改題 != 題文, '詞網': w.get('詞網')})
        if 新:
            新詞id.append(mm.group(1))
    行 = 學(題文, 答, 訂正, 排程=False, 來源=來源)
    頭 = (行 or [''])[0]
    結 = {'行': [str(x) for x in 行 or []], '生效': False}
    if 鏈結:
        結['鏈'] = 鏈結
        結['行'] = [f'🔗 鏈式補詞：' + '；'.join((f"{x['詞']}（{x['頭']}{(' 新學' if x['新'] else '')}）" for x in 鏈結))] + 結['行']
    m = re.search('#([0-9a-f]{10})', 頭)

    def 退詞(因):
        if not 新詞id:
            return
        列2 = 讀候選()
        for x in 列2:
            if x.get('id') in 新詞id and x.get('狀態') == '自學':
                x['狀態'] = '候選'
                x['退回因'] = 因
        寫候選(列2)
        結['行'].append(f"   鏈式補詞退回候選（{因}）：{'、'.join(新詞id)}")
    if not 頭.startswith(('📘', '🔁', '⚔')) or not m:
        退詞('主條沒上線')
        return 結
    cid = m.group(1)
    結['id'] = cid
    檢 = 舊題檢測(cid, 範圍, 只觸發)
    for wid in 新詞id:
        w檢 = 舊題檢測(wid, 範圍, 只觸發)
        檢 = dict(檢, 題數=檢['題數'] + w檢['題數'], 救=檢['救'] + w檢['救'], 壞=檢['壞'] + w檢['壞'], 例=(檢['例'] + w檢['例'])[:4])
    結['舊題'] = 檢
    列 = 讀候選()
    d = next((x for x in 列 if x.get('id') == cid), None)
    if d is None:
        return 結
    過門, 門說 = (檢['救'] > 檢['壞'], '')
    if _開('訂正門檻四任'):
        方因 = _方向因(d.get('左句型') or '', d.get('右句型') or '') if d.get('層') == '句型' and (not d.get('問句')) else None
        過門, 門說 = _四().門檻(檢, _變形帳.get(cid) or d.get('變形'), 方因)
        d['新門檻'] = 門說
        結['門檻'] = 門說
    if 過門 and 新詞id:
        for x in 列:
            if x.get('id') in 新詞id:
                x['標記'] = GPT標記
                x['鏈主'] = cid
    elif 新詞id:
        寫候選(列)
        退詞('主條沒過門檻（' + (門說 or f"救 {檢['救']} ≤ 壞 {檢['壞']}") + '）')
        列 = 讀候選()
        d = next((x for x in 列 if x.get('id') == cid), None)
    d['舊題檢測'] = {k: 檢[k] for k in ('範圍', '觸發', '題數', '救', '壞', '計')} | {'日期': time.strftime('%Y-%m-%d %H:%M')}
    if 門說:
        d['新門檻'] = 門說
    if 過門:
        d['標記'] = GPT標記
        結['生效'] = True
        結['行'].append(f"   舊題檢測（{'＋'.join(範圍)}{('，觸發子集' if 只觸發 else '')}）：{檢['題數']} 題 救 {檢['救']} 壞 {檢['壞']} → 生效，標「{GPT標記}」" + (f'（{門說}）' if 門說 else ''))
    elif 頭.startswith('🔁') and d.get('歷史'):
        舊 = d['歷史'][-1]
        d['候選版'] = {k: d.get(k) for k in ('右', '右英', '版本', '來源題', '答', '來源', '詞形') if d.get(k) is not None}
        d['候選版']['退回因'] = f"舊題檢測 救 {檢['救']} ≤ 壞 {檢['壞']}"
        d.update({k: v for k, v in 舊.items() if v is not None})
        d['歷史'] = d['歷史'][:-1]
        結['行'].append(f"   舊題檢測：救 {檢['救']} ≤ 壞 {檢['壞']} → 新版退回、舊版照用")
    else:
        d['狀態'] = '候選'
        d['退回因'] = (門說 or f"舊題檢測（{'＋'.join(範圍)}）救 {檢['救']} ≤ 壞 {檢['壞']}") + f"：{'；'.join(檢['例'][:3])}"
        結['行'].append(f"   舊題檢測：{檢['題數']} 題 救 {檢['救']} 壞 {檢['壞']} → 沒過門檻、退回候選（#{cid}）" + (f'｜{門說}' if 門說 else ''))
    寫候選(列)
    return 結

def _學(題文, 答, 訂正, 排程=True, 來源='使用者', 依據=None):
    列 = 讀候選()
    日 = time.strftime('%Y-%m-%d %H:%M')
    左 = 訂正['左']
    右英, 碼說, 問 = 找右英(訂正['右'])
    if 問:
        return [f'❓ {問}']
    if 左 == 右英:
        return [f"✅「{左}」我本來就會（＝{訂正['右']}），不用學"]
    類 = _來源類(來源)
    同左 = [x for x in 列 if x.get('層') == '詞' and x.get('左') == 左]
    if any((x.get('右英') == 右英 and x.get('狀態') == '自學' for x in 同左)):
        x = next((x for x in 同左 if x.get('右英') == 右英 and x.get('狀態') == '自學'))
        新範 = set(範圍詞們(訂正.get('範圍')))
        if 新範 and 新範 != set(x.get('範圍詞') or []):
            return [f"❓ 「{左} → {右英}」已有自學規則（#{x['id']} v{x.get('版本', 1)}，範圍 {x.get('範圍') or '全域'}），這次明示範圍「{訂正.get('範圍')}」不同：追加、縮窄還是替代要人決定；舊規則不動，這次沒進小測"]
        return [f"✅ 自學規則「{左} → {右英}」（#{x['id']} v{x.get('版本', 1)}，來源 {x.get('來源', '使用者')}）之前已經學過，這次直接用"]
    舊 = next((x for x in 同左 if _來源類(x.get('來源', '使用者')) == 類), None)
    對手 = [x for x in 同左 if x is not 舊 and x.get('狀態') == '自學' and (x.get('右英') != 右英)]
    if 舊:
        cid = 舊['id']
    elif 同左:
        cid = hashlib.md5(f'{左}|{類}'.encode()).hexdigest()[:10]
    else:
        cid = hashlib.md5(左.encode()).hexdigest()[:10]
    標籤 = '自學-模型' if 類 == '模型' else '自學'
    位置, 理由 = 找位置(左, 右英, 題文)
    版 = 舊.get('版本', 1) + 1 if 舊 else 1
    提 = {'右': 訂正['右'], '右英': 右英, '碼': 碼說, '位置': 位置, '理由': 理由, '版本': 版, '來源題': 題文, '答': 答, '日期': 日, '來源': 來源, '標籤': 標籤, '嘗試ID': hashlib.md5(f'{左}|{版}|{time.time_ns()}|{題文}'.encode()).hexdigest()[:8]}
    if 可詞形(左, 右英) and (not 分詞規則({'id': cid, '版本': 版, '左': 左, '來源題': 題文})):
        提['詞形'] = True
    if 依據:
        提['依據'] = 依據
    if 訂正.get('條件'):
        提['條件'] = 訂正['條件']
    if 訂正.get('候選來源'):
        提['候選來源'] = 訂正['候選來源']
    必蓋 = not _旗['不蓋章'] and 類 in [x.strip() for x in str(_參數('訂正必蓋章來源', '模型')).split(',')]
    章, 章因 = (None, '模型自動蓋章沒開') if _旗['不蓋章'] else 蓋章(左, 右英, 題文, 來源)
    使用者範 = 範圍詞們(訂正.get('範圍'))
    範圍詞 = 使用者範 or ((章 or {}).get('範圍詞') if 章 and 章.get('語意') != '錯' else []) or []
    提.update(模型章=章, 範圍=訂正.get('範圍') or ((章 or {}).get('題型') if 範圍詞 else None), 範圍詞=範圍詞)
    if 舊:
        d = dict(舊, 候選版=提)
    else:
        d = dict({'id': cid, '層': '詞', '左': 左, '狀態': '候選', '帳': {'用到': 0, '對': 0, '錯': 0, '拒': 0}}, **提)
    章行 = f'   🔖 {_章說(章)}' if 章 else ''
    退因 = None
    if 必蓋 and (not 章):
        退因 = f'{類} 來源一定要蓋章，這次沒蓋到（{章因}）'
    elif 必蓋 and (章['語意'] == '錯' or 章['信心'] < _參數('訂正蓋章退回門檻', 0.3)):
        退因 = f"章判「{章['語意']}」、信心 {章['信心']}（退回門檻 {_參數('訂正蓋章退回門檻', 0.3)}）"
    if 退因:
        if 舊 and 舊.get('狀態') == '自學':
            d['候選版'] = dict(提, 退回因=退因)
        else:
            d.update(狀態='候選', 退回因=退因)
        寫候選([x for x in 列 if x.get('id') != cid] + [d])
        return [f'↩ 章沒過，「{左}」當 {右英} 退回候選（#{cid}）：{退因}', 章行]
    if 章 and (not (舊 and 舊.get('狀態') == '自學')):
        d['狀態'] = '蓋章'
    寫候選([x for x in 列 if x.get('id') != cid] + [d])
    if _旗['只蓋章']:
        return [f'🔖 已蓋章、還沒測：「{左}」當 {右英}（#{cid}；之後跑 訂正吸收.py 測 {cid}）', 章行]
    return _測(cid, 舊, 對手, 提, 章, 章行)
_旗 = {'只蓋章': False, '不蓋章': True}

def _JX():
    if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    import 句型改寫 as JX
    return JX

def _原形們(w):
    w = w.lower()
    c = [w]
    JX = _JX()
    o = JX.原形(w)
    if o:
        c.append(o)
    if w.endswith('ed'):
        c += [w[:-2], w[:-1], w[:-3] + 'y' if w.endswith('ied') else w[:-2]]
    c += [k for k, v in JX.不規則過去.items() if v == w]
    return list(dict.fromkeys(c))

def _數字動詞表():
    try:
        return json.load(open(MOD / '知識庫' / '數字動詞表.json', encoding='utf-8'))
    except Exception:
        return {}

def _已會詞(w):
    表 = _數字動詞表()
    for c in _原形們(w):
        if _動向(c) or _碼知(c):
            return True
        x = 表.get(c)
        if isinstance(x, dict) and x.get('方向') in ('+', '-', '±', '＋', '－'):
            return True
    if _開('訂正鏈式學詞'):
        試 = set((x for x in os.environ.get('訂正候選試', '').split(',') if x))
        for d in 讀候選():
            if d.get('層') == '詞' and (d.get('狀態') == '自學' or d.get('id') in 試) and d.get('右英'):
                if any((w.lower() == l.lower() for l, _r in 詞形對(dict(d, **d.get('候選版') or {}) if d.get('id') in 試 else d))):
                    return True
    return False
_錢詞 = {'cost', 'costs', 'price', 'prices', 'priced', 'dollar', 'dollars', 'cent', 'cents', 'pay', 'paid', 'pays', 'spend', 'spent', 'spends', 'owe', 'owes', 'owed', 'money', 'charge', 'charged', 'charges', '$'}
_時詞 = {'minute': 'minute', 'minutes': 'minute', 'hour': 'hour', 'hours': 'hour', 'second': 'second', 'seconds': 'second', 'day': 'day', 'days': 'day', 'week': 'week', 'weeks': 'week', 'month': 'month', 'months': 'month', 'year': 'year', 'years': 'year'}
_長詞 = {'duration', 'long', 'last', 'lasts', 'lasted', 'elapsed', 'passed', 'passes', 'pass'}
_剩詞 = {'left', 'remain', 'remains', 'remained', 'remaining', 'rest'}
_總詞 = {'total', 'altogether', 'together', 'all', 'combined', 'sum', 'overall'}
_差詞 = {'more', 'fewer', 'less', 'difference', 'than'}
_倍詞 = {'times', 'twice', 'ratio'}

def 問量(s):
    ws = [w.lower() for w in re.findall('[A-Za-z]+|\\$', s)]
    原 = re.findall('[A-Za-z]+|\\$', s)
    標 = set()
    for i, w in enumerate(ws):
        if w in _錢詞:
            標.add('錢')
        elif w in ('fraction', 'fractions'):
            標.add('分數')
        elif w in ('percent', 'percentage'):
            標.add('百分比')
        elif w in _時詞:
            標.add('時:' + _時詞[w])
        elif w in _剩詞:
            標.add('剩')
        elif w in _總詞:
            標.add('總')
        elif w in _差詞:
            標.add('差')
        elif w in _倍詞:
            標.add('倍')
    for i, w in enumerate(ws[:-2]):
        if w == 'how' and ws[i + 1] in ('many', 'much'):
            n = 原[i + 2]
            if ws[i + 2] in _時詞 or ws[i + 2] in _錢詞:
                continue
            if not re.fullmatch('[A-W]', n) and ws[i + 2] not in ('does', 'did', 'do', 'is', 'are', 'was', 'were', 'will', 'would'):
                標.add('數:' + re.sub('(?<=[a-z])s$', '', ws[i + 2]))
    if any((w in _長詞 for w in ws)) or (len(ws) > 1 and ws[0] == 'how' and (ws[1] == 'long')):
        標.add('時長')
    if any((t.startswith('時:') for t in 標)):
        標.add('時長')
    return 標

def 問量不變(左, 右):
    a, b = (問量(左), 問量(右))
    if a != b:
        return f"問的量變了：左邊問 {sorted(a) or '（沒有特徵）'}、右邊問 {sorted(b) or '（沒有特徵）'}（問句只准問法同義，問的量要一樣）"
    return None

def _放寬():
    return {'多句': _開('訂正多句右邊'), '問句': _開('訂正問句改寫')}

def _學句型(題文, 答, 訂正, 來源='使用者'):
    JX = _JX()
    左, 右 = (訂正['左'], 訂正['右'])
    if 訂正.get('抽槽錯'):
        原 = 訂正.get('解釋') or [左, 右]
        return [f"❓ 子句解釋「{原[0]} => {原[1]}」抽槽不成：{'；'.join(訂正['抽槽錯'])}（抽出 {左} => {右}）"]
    槽, 錯 = JX.編譯(左, 右, _放寬())
    if 錯:
        return [f"❓ 句型訂正「{左} => {右}」語法不能收：{'；'.join(錯)}"]
    問 = JX.是問句式(左)
    if 問:
        因 = 問量不變(左, 右)
        if 因:
            return [f'❓ 句型訂正「{左} => {右}」拒收：{因}']
    else:
        新 = JX.新字們(左, 右)
        if _開('訂正未學只查動詞'):
            新 = _四().要查未學(新, 右)
        未學 = [w for w in 新 if not _已會詞(w)]
        因 = _方向因(左, 右)
        if 因:
            return [f'❓ 句型訂正「{左} => {右}」拒收：{因}']
        if 未學:
            return [f"❓ 句型訂正「{左} => {右}」拒收：右邊的「{'、'.join(未學)}」未學（Y 未學）——要先讓系統學會這個詞，或改寫成已會的說法"]
    cid = hashlib.md5(f'{左}=>{右}'.encode()).hexdigest()[:10]
    列 = 讀候選()
    現 = next((x for x in 列 if x.get('id') == cid), None)
    if 現 and 現.get('狀態') == '自學':
        return [f"✅ 句型「{左} => {右}」（#{cid} v{現.get('版本', 1)}，來源 {現.get('來源', '使用者')}）之前已經學過，這次直接用"]
    d = dict(現 or {}, id=cid, 層='句型', 左=左, 右=右, 左句型=左, 右句型=右, 槽位=槽, 領域='數學應用題', 出處='訂正', 條件=(現 or {}).get('條件'), 標籤='自學', 來源=來源, 來源題=題文, 答=答, 日期=time.strftime('%Y-%m-%d %H:%M'), 版本=(現 or {}).get('版本', 1), 狀態='候選', 嘗試ID=hashlib.md5(f'{cid}|{time.time_ns()}'.encode()).hexdigest()[:8])
    d.setdefault('帳', {'用到': 0, '對': 0, '錯': 0, '拒': 0})
    if 訂正.get('解釋'):
        d['子句解釋'] = 訂正['解釋']
    if 問:
        d['問句'] = True
    if JX.是多句式(右):
        d['多句'] = True
    寫候選([x for x in 列 if x.get('id') != cid] + [d])
    return _跑句型測(cid)

def _跑句型測(cid):
    d = next((x for x in 讀候選() if x.get('id') == cid))
    左, 右 = (d['左句型'], d['右句型'])
    過, 明, 沒, 救 = 小測句型(cid, d['來源題'], d.get('答'), d)
    d = next((x for x in 讀候選() if x.get('id') == cid))
    d['嘗試們'] = (d.get('嘗試們') or [])[-9:] + [{'嘗試ID': d.get('嘗試ID'), '版本': d.get('版本', 1), '日期': d.get('日期'), '來源': d.get('來源'), '小測過': bool(過), '小測沒過': 沒[:3]}]
    d['小測'] = 明[0]
    if _變形帳.get(cid):
        d['變形'] = _變形帳[cid]
    if 過:
        d['狀態'] = '自學'
        d.pop('小測沒過', None)
        頭 = f"📘 新句型：「{左} => {右}」→ #{cid} v{d.get('版本', 1)}（自學，領域 {d['領域']}，出處 {d['出處']}，來源 {d.get('來源')}，已上線；救題 {救}）"
    else:
        d['狀態'] = '候選'
        d['小測沒過'] = 沒[:5]
        頭 = f'🧪 我試了句型「{左} => {右}」，小測／反例沒過，先不上線（留在候選區 #{cid}）'
    寫候選([x for x in 讀候選() if x.get('id') != cid] + [d])
    行 = [頭, f"   {'；'.join(明)}"]
    if 沒:
        行.append('   沒過的：' + '；'.join(沒[:3]))
    return 行

def 小測句型(cid, 題文, 答, d, 秒上限=150, 掃上限=25):
    JX = _JX()
    t0 = time.time()
    規則 = {'id': cid, '左句型': d['左句型'], '右句型': d['右句型'], '條件': d.get('條件')}
    沒, 明, 救 = ([], [], 0)
    改, _ = JX.套(題文, [規則])
    if 改 == 題文:
        return (False, ['原題沒改寫'], ['原題：左句型對不上例題（槽位對不齊、句子太複雜、或例題沒有這個句型）'], 0)
    _變形帳[cid] = {'換數字': [0, 0], '換說法': [0, 0]}
    項 = [('原題', 題文, 答)]
    if 答 is not None:
        變, _因 = 換數字(題文, 答)
        項 += [('換數字', t, a) for t, a in 變]
        人, 人因 = 換人物(題文)
        if 人:
            項.append((人因, 人, 答))
    跑 = 過數 = 0
    for 名, t, a in 項:
        if a is None:
            continue
        跑 += 1
        r = _試解(t, cid)
        _記變形(cid, 名, _答對(r, a))
        if _答對(r, a):
            過數 += 1
        else:
            沒.append(f"{名}：應 {a}，加規則後 {r.get('答')}（{str(r.get('拒因') or '')[:40]}）")
        if time.time() - t0 > 秒上限:
            break
    明.append(f'小測試 {過數}/{跑} 過（原題＋變形）')
    掃 = 壞 = 新錯 = 0
    try:
        import 取題
        候 = []
        for x in 取題.開發題(標答=True):
            q = x.get('題目') or ''
            c, _ = JX.套(q, [規則])
            if c != q:
                候.append((x['題號'], q, x.get('標答')))
            if len(候) >= 掃上限:
                break
        for 號, q, g in 候:
            if time.time() - t0 > 秒上限:
                break
            基, 帶 = (_試解(q), _試解(q, cid))
            掃 += 1
            基對, 帶對 = (_答對(基, g), _答對(帶, g))
            if 基對 and (not 帶對):
                壞 += 1
                沒.append(f"{號}：原本答對，改寫後變 {帶.get('答')}")
            elif not 基對 and 帶對:
                救 += 1
            elif not 基對 and 帶.get('欄') == '主' and (帶.get('答') is not None) and (not 帶對):
                新錯 += 1
                沒.append(f"{號}：原本沒答對，改寫後新錯 {帶.get('答')}")
        明.append(f'train 開發題含左句型 {len(候)} 題（掃 {掃}）：改寫後變錯 {壞}、新錯 {新錯}、救題 {救}')
    except Exception as e:
        沒.append(f'train 掃描失敗：{type(e).__name__}')
    反 = 0
    槽s = d.get('槽位') or []
    句們 = _句界(題文)
    左們 = [r['左句型'] for r in JX.規則展開([規則])]

    def 配展(句):
        for L2 in 左們:
            c = JX._配(句, L2)
            if c:
                return (c, L2)
        return (None, None)
    for k, s in enumerate(句們):
        c, L2 = 配展(s)
        if c and len(槽s) >= 2:
            c2 = dict(c)
            c2[槽s[0]], c2[槽s[-1]] = (c[槽s[-1]], c[槽s[0]])
            s2 = JX._填(L2, c2, L2) + c.get('_尾', '.')
            q2 = ' '.join(句們[:k] + [s2] + 句們[k + 1:])
            基, 帶 = (_試解(q2), _試解(q2, cid))
            反 += 1
            if 基.get('欄') == '主' and 基.get('答') is not None and (str(基.get('答')) != str(帶.get('答'))):
                沒.append(f"反例 A/C 對調：不加規則答 {基.get('答')}，加規則答 {帶.get('答')}（不准誤改）")
            break
    if JX.套(改, [規則])[0] != 改:
        沒.append('反例：改寫後的句子又被同一條規則改（不穩定）')
    反 += 1
    for 句 in 句們:
        c, L2 = 配展(句)
        if not c:
            continue
        介 = [w for k, w in JX._元素(L2) if k == '字' and w.lower() in JX.介系詞]
        壞句 = []
        if 介:
            壞句.append(re.sub("(?<![\\w'])" + re.escape(介[0]) + "(?![\\w'])", 'beside', 句, count=1, flags=re.I))
        壞句.append(re.sub('([.!?]*)$', ' in the park\\1', 句.rstrip()))
        for b in 壞句:
            反 += 1
            if JX.套(b, [規則])[0] != b:
                沒.append(f'反例：對不上的句子「{b[:60]}」被誤改')
        break
    明.append(f'反例 {反} 項')
    return (not 沒, 明, 沒, 救)

def _句界(q):
    return [s for s in 題文正規.切句(q, '舊') if s.strip()]

def 測(cid):
    d = next((x for x in 讀候選() if x.get('id') == cid), None)
    if not d:
        return [f'找不到 #{cid}']
    if d.get('層') == '句型':
        return _跑句型測(cid)
    提 = d.get('候選版') or {k: d.get(k) for k in ('右', '右英', '碼', '位置', '理由', '版本', '來源題', '答', '日期', '來源', '標籤', '模型章', '範圍', '範圍詞', '依據', '條件', '候選來源', '嘗試ID')}
    舊 = d if d.get('狀態') == '自學' and d.get('候選版') else None
    對手 = [x for x in 讀候選() if x.get('層') == '詞' and x.get('左') == d['左'] and (x.get('id') != cid) and (x.get('狀態') == '自學') and (x.get('右英') != 提.get('右英'))]
    章 = 提.get('模型章') or (提.get('章') if isinstance(提.get('章'), dict) else None)
    return _測(cid, 舊, 對手, 提, 章, f'   🔖 {_章說(章)}' if 章 else '')

def _測(cid, 舊, 對手, 提, 章, 章行):
    d = next((x for x in 讀候選() if x.get('id') == cid))
    左, 右英, 版, 題文, 答 = (d['左'], 提['右英'], 提['版本'], 提['來源題'], 提.get('答'))
    位置, 理由, 來源, 標籤 = (提.get('位置'), 提.get('理由'), 提.get('來源'), 提.get('標籤', '自學'))
    高 = bool(章) and 章.get('信心', 0) >= _參數('訂正高信心門檻', 0.8) and (章.get('語意') != '錯')
    容錯 = int(_參數('訂正小測試容錯_高信心', 1) if 高 else _參數('訂正小測試容錯_低信心', 0))
    範行 = ''
    if _開('訂正自測') and 答 is not None and (1 <= len(左.split()) <= 3):
        try:
            選, 摘, 範行 = 範圍自測(左, 右英, 題文, 答, 提.get('條件'))
        except Exception as e:
            選, 摘, 範行 = (None, {}, f'🧪 範圍自測 例外 {type(e).__name__}: {str(e)[:80]}（照舊）')
        提.update(詞範圍=選, 自測帳=摘)
        列 = 讀候選()
        x = next((x for x in 列 if x.get('id') == cid))
        (x['候選版'] if x.get('候選版') else x).update(詞範圍=選, 自測帳=摘)
        寫候選(列)
    過, 測行, 沒 = 小測(cid, 題文, 答, 左, 右英, 容錯=容錯, 範圍詞=提.get('範圍詞'), 條件=提.get('條件'))
    d = next((x for x in 讀候選() if x.get('id') == cid))
    d['嘗試們'] = (d.get('嘗試們') or [])[-9:] + [{'嘗試ID': 提.get('嘗試ID'), '版本': 版, '日期': 提.get('日期'), '來源': 來源, '小測過': bool(過), '小測沒過': [str(x)[:120] for x in (沒 or [])[:3]]}]
    m = re.search('小測試 \\d+/(\\d+) 過', 測行)
    題數 = int(m.group(1)) if m else 0
    最少 = int(_參數('訂正模型小測最少題', 8))
    if 過 and _來源類(來源) == '模型' and (題數 < 最少) and (not any((c.get('判定') == '好' for c in d.get('章們') or []))):
        if 舊 and 舊.get('狀態') == '自學':
            d['候選版'] = dict(提, 小測=測行, 待好章=True)
        else:
            d.update(提)
            d.update(狀態='候選', 小測=測行, 待好章=True)
        寫候選([x for x in 讀候選() if x.get('id') != cid] + [d])
        return [f'🧪 我試了「{左}」當 {右英}，小測試過了但只跑 {題數} 題（模型來源要 ≥ {最少} 題），先停在候選、等人蓋「好」章才上線（#{cid}）', f'   {測行}']
    if _來源類(來源) in ('自查', '追問'):
        驗過, 驗行 = 自查門檻(cid, 題文, 答, 左, 右英) if 過 else (False, ['小測試沒過，沒跑自查門檻'])
        if not 驗過:
            if 舊 and 舊.get('狀態') == '自學':
                d['候選版'] = dict(提, 小測=測行, 小測沒過=沒[:5], 自查驗=驗行)
            else:
                d.update(提)
                d.update(狀態='待驗', 小測=測行, 小測沒過=沒[:5], 自查驗=驗行)
            寫候選([x for x in 讀候選() if x.get('id') != cid] + [d])
            return [f"⏳ {_來源類(來源)}候選「{左}」當 {右英} 還沒過門檻，狀態＝待驗（#{cid}；依據 {提.get('依據', '—')}）", f'   {測行}'] + [f'   {x}' for x in 驗行] + ([f"   沒過的：{'；'.join(沒[:2])}"] if 沒 else [])
        d['自查驗'] = 驗行
    if 過:
        if 舊 and 舊.get('狀態') == '自學':
            歷 = d.get('歷史', []) + [{k: 舊.get(k) for k in ('版本', '右', '右英', '位置', '日期', '來源題', '小測', '帳', '成績', '範圍', '範圍詞', '來源', '答', '依據', '條件', '候選來源', '標籤', '模型章', '嘗試ID')}]
            d = dict(d, **提)
            d.update(歷史=歷, 帳={'用到': 0, '對': 0, '錯': 0, '拒': 0})
            d.pop('成績', None)
            頭 = f"🔁 改規則：「{左}」原本當 {舊.get('右英')}（v{舊.get('版本', 1)}），改成當 {右英} → #{cid} v{版}（自學，已上線）"
        elif 對手:
            d.update(提)
            頭 = f"⚔ 衝突：「{左}」{來源} 說當 {右英}，但 {'、'.join((x.get('來源', '使用者') + ' 說當 ' + x.get('右英', '') for x in 對手))} → 兩條都留（#{cid} v{版} 上線、標衝突），之後看哪條在別題答對得多就用哪條"
        else:
            d.update(提)
            頭 = f'📘 新規則：「{左}」當 {右英} 來讀 → #{cid} v{版}（{標籤}，來源 {來源}，已上線）'
        d.pop('候選版', None)
        d['狀態'] = '自學'
        d['小測'] = 測行
        d.pop('小測沒過', None)
        if 對手:
            d['衝突'] = sorted(set(d.get('衝突', [])) | {x['id'] for x in 對手})
    elif 舊 and 舊.get('狀態') == '自學':
        d['候選版'] = dict(提, 小測=測行, 小測沒過=沒[:5])
        頭 = f"🧪 我試了「{左}」改當 {右英}（v{版}），小測試沒過，先不上線；舊的 v{舊.get('版本', 1)}（當 {舊.get('右英')}）照用"
    else:
        d.update(狀態='候選', 小測=測行, 小測沒過=沒[:5])
        頭 = f'🧪 我試了「{左}」當 {右英}，小測試沒過，先不上線（留在候選區 #{cid}）'
    新列 = [x for x in 讀候選() if x.get('id') != cid] + [d]
    if 過 and 對手:
        for x in 新列:
            if x.get('id') in {y['id'] for y in 對手}:
                x['衝突'] = sorted(set(x.get('衝突', [])) | {cid})
    寫候選(新列)
    範說 = f"   📍 適用範圍：{提.get('範圍') or ''}（題目裡要有 {'、'.join((提.get('範圍詞') or [])[:8])}{('…' if len(提.get('範圍詞') or []) > 8 else '')} 才生效）" if 提.get('範圍詞') else '   📍 適用範圍：全域'
    行 = [x for x in (頭, 章行, 範說, f'   我把它放在：{位置}（理由：{理由}）', f'   {範行}' if 範行 else '', f'   {測行}') if x]
    if 沒:
        行.append('   沒過的：' + '；'.join(沒[:3]))
    if 過:
        行.append('   外池全量兩臂改到背景定期跑（訂正吸收.py 帳），只記成績、不擋上線')
    return 行
_詞式 = re.compile("\\d[\\d,.]*|[A-Za-z][A-Za-z'\\-]*")

def _詞們(句):
    out = []
    for i, m in enumerate(_詞式.finditer(句)):
        w = m.group(0)
        if w[0].isdigit():
            n = '<N>'
        elif w[0].isupper() and i > 0:
            n = '<P>'
        else:
            n = w.lower()
        out.append((w, n))
    return out
_已知句 = None

def _已知句們():
    global _已知句
    if _已知句 is None:
        見, out = (set(), [])
        for _s, _i, q, g in _卡們():
            if g in ('拒', '拒答', 'refuse'):
                continue
            for s in 題文正規.切句(q, '舊'):
                ws = _詞們(s)
                k = tuple((n for _, n in ws))
                if 3 <= len(k) <= 30 and k not in 見:
                    見.add(k)
                    out.append(ws)
        _已知句 = out
    return _已知句

def _碼序(ws):
    try:
        import 英文讀解 as ER
        詞 = ER._碼表()[0]
    except Exception:
        詞 = {}
    return [f'#{詞[n]}' if n in 詞 else n for _, n in ws]

def _句層(題文, 答, 訂正, 排程, 來源):
    import difflib
    句們 = [s for s in 題文正規.切句(題文, '舊') if s.strip()]
    k = 訂正.get('句號', 0)
    if not 0 < k <= len(句們):
        return [f'❓ 題目只有 {len(句們)} 句，找不到第 {k} 句']
    S = _詞們(句們[k - 1])
    提示 = [v for kk, v in 別名.items() if kk in 訂正['右']]
    碼S = _碼序(S)
    評 = []
    for C in _已知句們():
        sm = difflib.SequenceMatcher(None, 碼S, _碼序(C), autojunk=False)
        if sm.real_quick_ratio() < 0.6 or sm.quick_ratio() < 0.6:
            continue
        r = sm.ratio()
        if r >= 0.6:
            評.append((r, C))
    評.sort(key=lambda x: -x[0])
    師句 = 訂正['右']
    師直 = _師直改(S, 師句)
    候, 擋 = ([], [])
    for r, C in 評[:60]:
        ops = [o for o in difflib.SequenceMatcher(None, [n for _, n in S], [n for _, n in C], autojunk=False).get_opcodes() if o[0] != 'equal']
        if len(ops) != 1 or ops[0][0] != 'replace':
            continue
        _t, i1, i2, j1, j2 = ops[0]
        左s, 右s = (S[i1:i2], C[j1:j2])
        if any((n in ('<N>', '<P>') for _, n in 左s + 右s)) or len(左s) > 4 or len(右s) > 4:
            continue
        左, 右 = (' '.join((n for _, n in 左s)), ' '.join((n for _, n in 右s)))
        例句 = ' '.join((w for w, _ in C))
        if 師直 and (not 師直[2]) and ((左, 右) == 師直[:2]):
            源, 差 = ('教師直接訂正', None)
        else:
            差 = _右不合(S, 師句, 左, 右)
            源 = '相似句推測'
        if 差:
            if all(((x['左'], x['右']) != (左, 右) for x in 擋)):
                擋.append({'左': 左, '右': 右, '例句': 例句, '相似': round(r, 2), '候選來源': 源, '差異': 差})
            continue
        候.append((源 == '教師直接訂正', any((p in 右 for p in 提示)), r, 左, 右, 例句, 源))
    if 師直 and (not 師直[2]) and (not any((c[0] for c in 候))):
        見 = next((C for C in _已知句們() if _含段([n for _, n in C], 師直[1].split())), None)
        if 見:
            候.append((True, False, 1.0, 師直[0], 師直[1], ' '.join((w for w, _ in 見)), '教師直接訂正'))
        else:
            擋.append({'左': 師直[0], '右': 師直[1], '例句': None, '相似': None, '候選來源': '教師直接訂正', '差異': f'右邊「{師直[1]}」卡片的已知句裡沒見過（系統可能讀不懂），先不學'})
    elif 師直 and 師直[2] and all(((x['左'], x['右']) != 師直[:2] for x in 擋)):
        擋.append({'左': 師直[0], '右': 師直[1], '例句': None, '相似': None, '候選來源': '教師直接訂正', '差異': 師直[2]})
    if not 候:
        列 = 讀候選()
        d = {'id': hashlib.md5((題文 + 訂正['左'] + 訂正['右']).encode()).hexdigest()[:10], '層': '句', '標籤': '自學', '左': 訂正['左'], '右': 訂正['右'], '來源': 來源, '來源題': 題文, '答': 答, '狀態': '待學' if 擋 else '待線長', '日期': time.strftime('%Y-%m-%d %H:%M')}
        if 擋:
            d.update(原句=句們[k - 1], 推測候選=擋[:5], 可追問=True)
        列 = [x for x in 列 if x.get('id') != d['id']] if 擋 else 列
        if all((x.get('id') != d['id'] for x in 列)):
            寫候選(列 + [d])
        if 擋:
            return [f'🚧 句層訂正「第{k}句 = {師句}」：推出的候選跟教師句不合，不上線，留著待學（可接 #393 追問）', *[f"   ✋ {x['候選來源']}「{x['左']} = {x['右']}」：{x['差異']}" for x in 擋[:3]]]
        return [f'📝 句層訂正「第{k}句 = {師句}」：卡片裡找不到只差一個說法的已知句，放不進去，轉交線長（狀態 待線長）']
    候.sort(key=lambda x: (-x[0], -x[1], -x[2]))
    _d, _h, r, 左, 右, 例句, 源 = 句層選候(題文, 答, 候)
    行 = _學(題文, 答, {'層': '詞', '左': 左, '右': 右, '範圍': 訂正.get('範圍'), '候選來源': 源}, 排程, f'{來源}（句層推）', 依據=f'句層 {源}：第{k}句 = {師句}')
    行.insert(1, f'   🧩 句層「第{k}句 = {師句}」→ 最像的已知句「{例句}」（相似 {r:.2f}），{源} → 推出「{左} = {右}」')
    if 擋:
        行.insert(2, '   ✋ 擋下不合的：' + '；'.join((f"{x['左']} = {x['右']}（{x['差異']}）" for x in 擋[:2])))
    return 行

def 句層選候(題文, 答, 候, 前k=None):
    k = int(前k or _參數('訂正句層前k', 5) or 1)
    if k <= 1 or 答 is None or len(候) <= 1:
        return 候[0]
    for i, c in enumerate(候[:k]):
        q2 = _換字(題文, c[3], c[4])
        if q2 == 題文:
            continue
        句層選候帳['試'] += 1
        if _答對(_試解(q2), 答):
            句層選候帳['中第一' if i == 0 else '中後面'] += 1
            return c
    句層選候帳['都不中'] += 1
    return 候[0]
句層選候帳 = {'試': 0, '中第一': 0, '中後面': 0, '都不中': 0}

def _根(w):
    w = w.lower().strip("'")
    for 尾 in ('ing', 'ies', 'es', 'ed', 's', 'd'):
        if len(w) - len(尾) >= 3 and w.endswith(尾):
            return w[:-len(尾)] + ('y' if 尾 == 'ies' else '')
    return w

def _含段(序, 段):
    n = len(段)
    return n > 0 and any((序[i:i + n] == 段 for i in range(len(序) - n + 1)))

def _實值(ws):
    return sorted((w for w, n in ws if n in ('<N>', '<P>')))

def _師直改(S, 師句):
    import difflib
    T = _詞們(師句)
    ops = [o for o in difflib.SequenceMatcher(None, [n for _, n in S], [n for _, n in T], autojunk=False).get_opcodes() if o[0] != 'equal']
    if len(ops) != 1 or ops[0][0] != 'replace':
        return None
    _t, i1, i2, j1, j2 = ops[0]
    左s, 右s = (S[i1:i2], T[j1:j2])
    if any((n in ('<N>', '<P>') for _, n in 左s + 右s)) or len(左s) > 4 or len(右s) > 4:
        return None
    差 = None
    if _實值(S) != _實值(T):
        差 = f"教師句的數字／專名跟原句不同（原 {' '.join(_實值(S))}；教師 {' '.join(_實值(T))}），要核對數值變動"
    return (' '.join((n for _, n in 左s)), ' '.join((n for _, n in 右s)), 差)

def _右不合(S, 師句, 左, 右):
    T = _詞們(師句)
    師詞 = [n for _, n in T]
    師根 = {_根(n) for n in 師詞}
    缺 = [w for w in 右.split() if w not in 師詞 and _根(w) not in 師根]
    if 缺:
        return f"右邊「{' '.join(缺)}」教師句裡沒有（教師句：{師句}）"
    if _含段(師詞, 左.split()):
        return f'左邊「{左}」教師句裡還在，教師沒改它'
    if _實值(S) != _實值(T):
        return f"教師句的數字／專名跟原句不同（原 {' '.join(_實值(S))}；教師 {' '.join(_實值(T))}），要核對數值變動"
    return None

def 判衝突(題文, 答):
    if 答 is None:
        return []
    列 = 讀候選()
    組 = {}
    for d in 列:
        if d.get('層') == '詞' and d.get('狀態') == '自學' and d.get('衝突') and _左式(d['左']).search(題文):
            組.setdefault(d['左'], []).append(d)
    行 = []
    for 左, ds in 組.items():
        結 = []
        for d in ds:
            r = _試解(題文, d['id'])
            判 = ('對' if _答對(r, 答) else '錯') if r.get('欄') == '主' and r.get('答') is not None else '拒'
            記帳([f"#{d['id']} v{d.get('版本', 1)}"], 判)
            結.append(f"{d.get('來源', '使用者')} 的「{左}→{d.get('右英')}」{判}")
        行.append(f'⚔ 衝突帳（{左}）：' + '、'.join(結))
    return 行

def _每小時上限():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return int(團隊參數.get('訂正模型每小時上限', 20))
    except Exception:
        return 20

def _本小時模型條數():
    n, 界 = (0, time.time() - 3600)
    try:
        for l in open(事件檔, encoding='utf-8'):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if d.get('來源類') in ('模型', '模型追問') and time.mktime(time.strptime(d['時間'], '%Y-%m-%d %H:%M:%S')) >= 界:
                n += 1
    except OSError:
        pass
    return n
_老師題2 = 'A rule-based reader of math word problems got stuck on this sentence:\n"{s}"\nWhat it could read from that sentence: {可讀}\nFull problem: "{q}"\n\nThe reader ONLY knows these phrases (grouped by meaning):\n{已知}\n\nIf ONE word or short phrase (1-5 words) in the stuck sentence means exactly the same as one of the known phrases above, answer with that mapping. Pick the right side ONLY from the known phrases list. If the problem is not an unknown synonym (e.g. the sentence structure is unusual, or a needed fact is missing), answer exactly: 不是同義詞問題\n\nGood examples:\n訂正: booked up = occupied\n訂正: came across = found\n訂正: shares equally among = puts equally into\nBad examples (never do this):\n訂正: each = together   (opposite meaning: each = per person, together = combined)\n訂正: a candle = candle   (only drops an article, useless)\n\nReply with at most 2 lines in exactly this format, nothing else:\n訂正: <phrase copied from the sentence> = <known phrase>'
_老師題 = 'A simple rule-based reader of math word problems could not understand this sentence:\n"{s}"\n\nFull problem: "{q}"\n\nSuggest at most 2 rewrites of ONE word or short phrase from that sentence into a simpler, very common English word or phrase with exactly the same meaning in this context (examples: claimed -> occupied; shares equally among -> divides equally into; a dozen -> 12). Do not change numbers or names. Reply ONLY with lines in this exact format:\n訂正: <phrase copied from the sentence> = <simpler phrase>'

def _叫模型(prompt, 家們=('nvidia', 'groq')):
    sys.path.insert(0, '__internal__/ai-call')
    sys.path.insert(0, '__internal__/三方討論')
    import importlib
    pool = importlib.import_module('免費AI池')
    錯 = None
    for 家 in 家們:
        for k in range(2):
            try:
                if 家 == 'nvidia':
                    回 = pool.ask('nvidia', prompt, model='輪流', max_tokens=1200, timeout=120, no_think=True)
                else:
                    回 = pool.ask(家, prompt, max_tokens=1200, timeout=120)
                if not (回 or '').strip():
                    raise RuntimeError('模型回空白')
                return (家, re.sub('<think>.*?</think>', '', 回, flags=re.S))
            except Exception as e:
                錯 = e
                time.sleep(10 * (k + 1) + random.uniform(0, 5))
    raise RuntimeError(f'免費模型都叫不到：{type(錯).__name__}')
_蓋章題 = 'A rule-based math word problem reader wants to learn this rewrite rule: replace "{左}" with "{右}".\nIt came from this problem: "{q}"\n\nJudge the rule. Reply with ONE JSON object only, no other text:\n{{"語意": "同義" | "近義" | "錯",   (同義=same meaning here; 近義=close but not always; 錯=wrong)\n "題型": one of 容量題/金錢題/時間題/距離題/重量題/容積題/一般 (the problem type where the rule is safe),\n "範圍詞": [up to 8 English nouns that must appear in a problem for the rule to be safe, e.g. "seats", "spaces"; [] if safe everywhere],\n "建議層": "詞碼" | "族說法" | "換算表",\n "信心": number 0..1,\n "理由": one short sentence in Traditional Chinese}}'
_類別快 = None

def _知識庫類別(詞們):
    global _類別快
    if _類別快 is None:
        try:
            _類別快 = json.load(open(MOD / '知識庫' / '名詞類別_WordNet.json', encoding='utf-8'))
        except Exception:
            _類別快 = {}
    out = []
    for w in 詞們:
        for k in (w, w.rstrip('s'), w + 's'):
            c = (_類別快.get(k) or {}).get('類別')
            if c and c != '未知':
                out.append(c)
                break
    return sorted(set(out))

def 蓋章(左, 右英, 題文, 來源):
    if _本小時模型條數() >= _每小時上限():
        return (None, f'本小時模型用量已到上限（{_每小時上限()} 條，蓋章與模型老師共用）')
    家們 = ('groq', 'nvidia') if 'nvidia' in str(來源) else ('nvidia', 'groq')
    sys.path.insert(0, '__internal__/三方討論')
    import 隱私篩
    ok, 送, 因 = 隱私篩.check(題文)
    if not ok:
        return (None, f'隱私篩擋下：{因}')
    try:
        家, 回 = _叫模型(_蓋章題.format(左=左, 右=右英, q=送), 家們)
    except Exception as ex:
        return (None, str(ex))
    _記事件(來源=f'蓋章:{家}', 來源類='模型', 層='章', 左=左, 右=右英, 結果='蓋章', 題=題文[:200])
    m = re.search('\\{.*\\}', 回 or '', re.S)
    try:
        j = json.loads(m.group(0)) if m else {}
    except Exception:
        j = {}
    if not j:
        return (None, f"{家} 回的章看不懂：{(回 or '')[:80]}")
    try:
        信 = max(0.0, min(1.0, float(j.get('信心', 0))))
    except Exception:
        信 = 0.0
    詞 = [str(w).lower() for w in j.get('範圍詞') or [] if re.fullmatch("[A-Za-z$'\\-]+", str(w))][:8]
    題型 = str(j.get('題型') or '一般')
    範 = sorted(set(詞 + (題型範圍.get(題型, []) if 題型 in 題型範圍 else [])))
    章 = {'蓋章者': 家, '語意': str(j.get('語意') or '?'), '題型': 題型, '範圍詞': 範, '知識庫類別': _知識庫類別(詞), '建議層': str(j.get('建議層') or '?'), '信心': round(信, 2), '理由': str(j.get('理由') or '')[:80], '時間': time.strftime('%Y-%m-%d %H:%M')}
    return (章, '')

def _章說(章):
    if not 章:
        return '（沒有章）'
    範 = 章.get('題型') if 章.get('題型') and 章.get('題型') != '一般' else '、'.join(章.get('範圍詞', [])[:5]) or '全域'
    return f"章（{章['蓋章者']}）：{章['語意']}｜範圍 {範}" + (f"（知識庫類別 {'、'.join(章['知識庫類別'])}）" if 章.get('知識庫類別') else '') + f"｜建議層 {章['建議層']}｜信心 {章['信心']}｜{章['理由']}"

def 模型老師(題文, 答=None, 排程=True):
    import 英文讀解 as ER
    上 = _每小時上限()
    if 上 <= 0:
        return ['（模型老師關閉中：團隊參數 訂正模型每小時上限＝0）']
    if _本小時模型條數() >= 上:
        return [f'（模型老師本小時已提 {上} 條，到上限，下一小時再來）']
    e = ER.解(題文)
    if e.get('status') == 'ok':
        return []
    句們 = [s for s in 題文正規.切句(題文, '舊') if s.strip()]
    卡句 = None
    for s in e.get('過程') or []:
        m = re.search('【丟失】第 (\\d+) 句讀不出', str(s))
        if m and 0 < int(m.group(1)) <= len(句們):
            卡句 = 句們[int(m.group(1)) - 1]
            break
    if not 卡句 and 句們:
        卡句 = 句們[-1] if '問句' in str(e.get('拒因') or '') else ' '.join(句們)
    sys.path.insert(0, '__internal__/三方討論')
    import 隱私篩
    ok, 送, 因 = 隱私篩.check(題文)
    if not ok:
        return [f'（模型老師：隱私篩擋下，{因}）']
    可讀 = '；'.join((str(s)[4:] for s in e.get('通報') or [] if str(s).startswith('【可讀】'))) or '（沒有）'
    try:
        家, 回 = _叫模型(_老師題2.format(s=卡句, 可讀=可讀, q=送, 已知=_已知清單()))
    except Exception as ex:
        return [f'（模型老師：{ex}）']
    行 = []
    if '不是同義詞問題' in (回 or '') and (not re.search('訂正\\s*[:：]', 回 or '')):
        _記事件(來源=f'模型:{家}', 來源類='模型過濾', 層='詞', 左='', 右='', 結果='不是同義詞', 題=題文[:200])
        return [f'（模型老師（{家}）：卡住的「{卡句[:60]}」不是同義詞問題）']
    for m in re.finditer('訂正\\s*[:：]\\s*(.+?)\\s*[=＝]\\s*(.+)', 回 or ''):
        X, Y = (m.group(1).strip().strip('"\'<>').lower(), m.group(2).strip().strip('"\'<>.').split('   ')[0].strip())
        if Y and (not re.fullmatch("[A-Za-z][A-Za-z0-9' \\-]*", Y)):
            Y = 找右英(Y)[0] or Y
        if not X or not re.fullmatch("[A-Za-z][A-Za-z0-9' \\-]*", Y) or (not _左式(X).search(題文)) or re.search('\\d', X):
            continue
        擋 = 預濾(X, Y.lower(), 題文)
        if 擋:
            _記事件(來源=f'模型:{家}', 來源類='模型過濾', 層='詞', 左=X, 右=Y, 結果='過濾', 題=題文[:200], 因=擋)
            行 += [f'🚫 模型老師（{家}）提「{X} = {Y}」，預濾擋下：{擋}']
            continue
        行 += [f'🤖 模型老師（{家}）看卡住的句子「{卡句}」，提出：訂正: {X} = {Y}']
        行 += ['   ' + x for x in 學(題文, 答, {'層': '詞', '左': X, '右': Y}, 排程, 來源=f'模型:{家}')]
        if len(行) > 40:
            break
    return 行 or [f'（模型老師（{家}）沒給出可用的訂正）']

def 老師批次(題目檔=None, 公開區=0, 排程=True):
    題們 = []
    if 題目檔:
        import 題目入口
        題們 += [(x['題'], x['答']) for x in 題目入口.切題(Path(題目檔).read_text(encoding='utf-8-sig'))]
    if 公開區:
        sys.path.insert(0, str(MOD))
        import 取題
        板 = Path('__internal__/錯題.md').read_text(encoding='utf-8')
        for 號 in re.findall('^## (train-\\d+)｜標答 [^｜]+｜拒答', 板, re.M)[:公開區]:
            try:
                if 取題.是保留(號):
                    continue
                x = 取題.取(號, 標答=True)
                題們.append((x['題目'], x.get('標答')))
            except Exception:
                continue
    for q, a in 題們:
        if _本小時模型條數() >= _每小時上限():
            print(f'本小時模型老師已到上限（{_每小時上限()} 條），停')
            break
        for l in 模型老師(q, a, 排程):
            print(l)
_判號 = {'好': '✓', '疑': '?', '錯': '✗'}

def 章摘要(d):
    最新 = {}
    for c in d.get('章們') or []:
        最新[c['誰']] = c
    if not 最新:
        return '章：（還沒人蓋）'
    今 = [f"{w}{_判號.get(c['判定'], c['判定'])}" for w, c in 最新.items() if c.get('規則版本') == d.get('版本', 1)]
    舊 = [f"{w}{_判號.get(c['判定'], c['判定'])}" for w, c in 最新.items() if c.get('規則版本') != d.get('版本', 1)]
    return '章：' + (' '.join(今) or '（這版還沒人蓋）') + (f"（舊版：{' '.join(舊)}）" if 舊 else '')

def _例句(d):
    q = d.get('來源題') or ''
    句 = next((s for s in 題文正規.切句(q, '舊') if d.get('層') == '詞' and _左式(d['左']).search(s)), q)
    句 = 句 if len(句) <= 40 else 句[:40] + '…'
    return f'例：{句}' + (f"→答 {d['答']}" if d.get('答') not in (None, '') else '')

def 審(by=None, 自=None, 狀態='全部', 全列=False):
    out = []
    for d in sorted(讀候選(), key=lambda d: d.get('日期', '')):
        if 狀態 != '全部' and d.get('狀態') != 狀態:
            continue
        if 自 and d.get('日期', '') < 自:
            continue
        if by and (not 全列) and any((c['誰'] == by and c.get('規則版本') == d.get('版本', 1) for c in d.get('章們') or [])):
            continue
        右 = d.get('右英') or d.get('右')
        out.append(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {右}｜{d.get('位置', '—')}" + (f"｜範圍 {d.get('範圍')}" if d.get('範圍詞') else '') + f"｜{d.get('來源', '使用者')}｜{_例句(d)}｜{章摘要(d)}")
    return out

def 蓋(cid, 判定, 備註='', by='?'):
    if 判定 not in _判號:
        return f'判定只收 好／疑／錯：{判定}'
    列 = 讀候選()
    d = next((x for x in 列 if x.get('id') == cid.lstrip('#')), None)
    if not d:
        return f'找不到 #{cid}'
    d.setdefault('章們', []).append({'誰': by, '判定': 判定, '備註': 備註, '時間': time.strftime('%Y-%m-%d %H:%M'), '規則版本': d.get('版本', 1)})
    放行 = ''
    if 判定 == '好' and d.get('狀態') == '候選' and d.get('待好章'):
        d.update(狀態='自學')
        d.pop('待好章', None)
        放行 = '｜小測題數不足的模型規則，蓋了好章 → 已上線'
        _記事件(來源=d.get('來源', '模型'), 來源類=_來源類(d.get('來源', '模型')), 層='詞', 左=d['左'], 右=d.get('右英'), 結果='上線', 題='', 因=f'{by} 蓋好章放行', id=d['id'])
    elif 判定 == '好' and d.get('狀態') == '自學' and (d.get('候選版') or {}).get('待好章'):
        舊版 = {k: d.get(k) for k in ('版本', '右', '右英', '位置', '日期', '來源題', '小測', '帳', '範圍', '範圍詞', '來源', '答', '標籤', '嘗試ID')}
        新 = dict(d['候選版'])
        新.pop('待好章', None)
        d.update(新)
        d['歷史'] = d.get('歷史', []) + [舊版]
        d.pop('候選版', None)
        放行 = '｜候選版（小測題數不足）蓋了好章 → 改版上線'
    寫候選(列)
    if 放行:
        return f"已蓋：#{d['id']} v{d.get('版本', 1)} {d['左']} → {d.get('右英')}｜{by}「好」{('：' + 備註 if 備註 else '')}{放行}｜{章摘要(d)}"
    _記事件(來源=f'蓋章:{by}', 來源類='蓋章', 層=d.get('層'), 左=d['左'], 右=d.get('右英') or d.get('右'), 結果=f'蓋{判定}', 題='', id=d['id'])
    return f"已蓋：#{d['id']} v{d.get('版本', 1)} {d['左']} → {d.get('右英') or d.get('右')}｜{by}「{判定}」{('：' + 備註 if 備註 else '')}｜{章摘要(d)}"

def 報表():
    事 = []
    try:
        for l in open(事件檔, encoding='utf-8'):
            try:
                事.append(json.loads(l))
            except Exception:
                pass
    except OSError:
        pass
    蓋事 = [e for e in 事 if e.get('來源類') == '蓋章']
    事 = [e for e in 事 if e.get('來源類') != '蓋章' and e.get('層') != '章' and (e.get('結果') != '降級')]
    列 = [d for d in 讀候選() if d.get('層') == '詞']
    行 = [f"自學帳報表（{time.strftime('%Y-%m-%d %H:%M')}；訂正吸收器）", '', f"現在：生效 {sum((1 for d in 列 if d.get('狀態') == '自學'))} 條、候選（小測試沒過／降級）{sum((1 for d in 列 if d.get('狀態') == '候選'))} 條、團隊章 {len(蓋事)} 個（有人蓋錯／疑 {sum((1 for d in 讀候選() if any((c.get('判定') in ('錯', '疑') for c in d.get('章們') or []))))} 條）、自查待驗 {sum((1 for d in 列 if d.get('狀態') == '待驗'))} 條、衝突 {sum((1 for d in 列 if d.get('衝突') and d.get('狀態') == '自學'))} 條、停用 {sum((1 for d in 列 if d.get('狀態') == '停用'))} 條、句層待線長 {sum((1 for d in 讀候選() if d.get('層') == '句' and d.get('狀態') == '待線長'))} 條、句層待學（候選跟教師句不合）{sum((1 for d in 讀候選() if d.get('層') == '句' and d.get('狀態') == '待學'))} 條", '']
    行 += ['── 每天 ──', '日期        提出  上線  改版  衝突  沒過  待線長']
    天 = {}
    for e in 事:
        t = 天.setdefault(e['時間'][:10], {})
        t['提出'] = t.get('提出', 0) + 1
        t[e.get('結果')] = t.get(e.get('結果'), 0) + 1
    for k in sorted(天):
        t = 天[k]
        行.append(f"{k}  {t['提出']:>4}  {t.get('上線', 0):>4}  {t.get('改版', 0):>4}  {t.get('衝突上線', 0):>4}  {t.get('沒過', 0):>4}  {t.get('待線長', 0):>6}")
    行 += ['', '── 各來源 ──', '來源      提出  上線率  規則用到  對  錯  命中率（對÷(對+錯)）']
    源 = {}
    for e in 事:
        s = 源.setdefault(e.get('來源類', '使用者'), {'提出': 0, '上': 0})
        s['提出'] += 1
        s['上'] += e.get('結果') in ('上線', '改版', '衝突上線')
    for d in 列:
        s = 源.setdefault(_來源類(d.get('來源', '使用者')), {'提出': 0, '上': 0})
        帳_ = d.get('帳') or {}
        for k in ('用到', '對', '錯'):
            s[k] = s.get(k, 0) + 帳_.get(k, 0)
    for k, s in sorted(源.items()):
        命 = f"{s.get('對', 0) / (s.get('對', 0) + s.get('錯', 0)):.0%}" if s.get('對', 0) + s.get('錯', 0) else '—'
        率 = f"{s['上'] / s['提出']:.0%}" if s['提出'] else '—'
        行.append(f"{k:<8}  {s['提出']:>4}  {率:>6}  {s.get('用到', 0):>8}  {s.get('對', 0):>2}  {s.get('錯', 0):>2}  {命}")
    行 += ['', '── 有人蓋「錯」或「疑」的（給使用者和線長看；章只是記號，不改狀態）──']
    疑 = [(d, c) for d in 讀候選() for c in d.get('章們') or [] if c.get('判定') in ('錯', '疑')]
    行 += [f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {d.get('右英') or d.get('右')}｜{c['誰']} 蓋「{c['判定']}」{('（舊版 v' + str(c.get('規則版本')) + '）' if c.get('規則版本') != d.get('版本', 1) else '')}：{c.get('備註', '')}（{c.get('時間', '')}）" for d, c in 疑] or ['（沒有）']
    行 += ['', '── 候選區（小測試沒過／降級）──']
    退 = [d for d in 列 if d.get('狀態') in ('候選', '待驗')]
    行 += [f"#{d['id']} {d['左']} → {d.get('右英')}（{d.get('來源', '使用者')}{('・待驗' if d.get('狀態') == '待驗' else '')}）｜" + (f"依據 {d['依據']}｜" if d.get('依據') else '') + (f"降級：{d['降級因']}｜" if d.get('降級因') else '') + (d.get('小測', '') or '') for d in 退] or ['（沒有）']
    行 += ['', '── 錯最多的 5 條 ──']

    def _錯(d):
        帳_ = d.get('帳') or {}
        return 帳_.get('錯', 0) + (帳_.get('池錯', 0) if isinstance(帳_.get('池錯'), int) else 0)
    錯排 = sorted([d for d in 列 if _錯(d) > 0], key=lambda d: -_錯(d))[:5]
    if not 錯排:
        行.append('（目前沒有答錯過的自學規則）')
    for d in 錯排:
        帳_ = d.get('帳') or {}
        行.append(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}{('・衝突' if d.get('衝突') else '')}] {d['左']} → {d.get('右英')}（{d.get('來源', '使用者')}）｜用到 {帳_.get('用到', 0)} 對 {帳_.get('對', 0)} 錯 {帳_.get('錯', 0)}｜池 {帳_.get('池用到', '—')} 題 錯 {帳_.get('池錯', '—')}")
    行 += ['', '── 全部規則 ──']
    for d in 列:
        帳_ = d.get('帳') or {}
        行.append(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {d.get('右英')}｜{d.get('標籤', '自學')}｜來源 {d.get('來源', '使用者')}｜{d.get('日期', '')}｜位置 {d.get('位置', '—')}" + (f"｜範圍 {d.get('範圍')}" if d.get('範圍詞') else '') + f"｜用到 {帳_.get('用到', 0)} 對 {帳_.get('對', 0)} 錯 {帳_.get('錯', 0)}｜{章摘要(d)}")
    文 = '\r\n'.join(行) + '\r\n'
    for p in (MOD / '英文階梯' / '自學帳報表.txt', Path('__internal__/自學帳報表.txt')):
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(文, encoding='utf-8-sig')
        except OSError:
            pass
    print('\n'.join(行))

def 帳():
    列 = [d for d in 讀候選() if d.get('層') == '詞']
    if not 列:
        print('還沒有自學規則')
        return
    for d in 列:
        結, _例 = 池兩臂(d['id'], d['左'], 排程=True) if d.get('狀態') == '自學' else ({'題數': 0}, [])
        if 結.get('移') is not None:
            d.setdefault('帳', {}).update(池用到=結['題數'], 池對=結['計']['對'], 池錯=結['計']['錯'], 池移=結['移'], 池日期=time.strftime('%m-%d %H:%M'))
        elif d.get('狀態') == '自學' and 結.get('題數') == 0:
            d.setdefault('帳', {}).update(池用到=0, 池日期=time.strftime('%m-%d %H:%M'))
        帳_ = d.get('帳', {})
        print(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {d.get('右英')}｜即時 用到 {帳_.get('用到', 0)} 對 {帳_.get('對', 0)} 錯 {帳_.get('錯', 0)}｜池 {帳_.get('池用到', '—')} 題 對 {帳_.get('池對', '—')} 錯 {帳_.get('池錯', '—')} 轉移 {帳_.get('池移', {})}")
    寫候選(列 + [x for x in 讀候選() if x.get('層') != '詞'])
_自查框架 = ('Losing', 'Giving', 'Getting', 'Receiving', 'Commerce_buy', 'Commerce_sell', 'Commerce_pay', 'Commerce_collect', 'Ingestion', 'Expend_resource', 'Amassing', 'Removing', 'Destroying', 'Theft', 'Abandonment', 'Gathering_up', 'Possession', 'Supply', 'Sending', 'Transfer', 'Borrowing', 'Lending', 'Arriving', 'Departing')
_不規則 = {'lose': ('lost', 'lost'), 'give': ('gave', 'given'), 'get': ('got', 'gotten'), 'buy': ('bought', 'bought'), 'sell': ('sold', 'sold'), 'eat': ('ate', 'eaten'), 'spend': ('spent', 'spent'), 'find': ('found', 'found'), 'take': ('took', 'taken'), 'bring': ('brought', 'brought'), 'catch': ('caught', 'caught'), 'win': ('won', 'won'), 'make': ('made', 'made'), 'grow': ('grew', 'grown'), 'break': ('broke', 'broken'), 'pay': ('paid', 'paid'), 'throw': ('threw', 'thrown'), 'drink': ('drank', 'drunk'), 'send': ('sent', 'sent'), 'lend': ('lent', 'lent'), 'put': ('put', 'put'), 'leave': ('left', 'left'), 'come': ('came', 'come'), 'go': ('went', 'gone'), 'fly': ('flew', 'flown'), 'swim': ('swam', 'swum'), 'steal': ('stole', 'stolen'), 'have': ('had', 'had'), 'hold': ('held', 'held')}
_雙寫 = {'pop', 'shred', 'drop', 'stop', 'grab', 'swap', 'plan', 'ship', 'chop'}
_結構動 = {'be', 'have', 'do', 'need', 'want', 'cost', 'weigh', 'measure', 'contain', 'include', 'say', 'ask', 'think', 'know', 'like', 'want', 'plan', 'decide', 'try', 'begin', 'start', 'let', 'help', 'can', 'will'}

def _變形(lem, tag):
    雙 = lem in _雙寫
    if tag in ('VBD', 'VBN'):
        if lem in _不規則:
            return _不規則[lem][0 if tag == 'VBD' else 1]
        return lem + 'd' if lem.endswith('e') else lem[:-1] + 'ied' if re.search('[^aeiou]y$', lem) else lem + (lem[-1] if 雙 else '') + 'ed'
    if tag == 'VBZ':
        if lem == 'have':
            return 'has'
        return lem[:-1] + 'ies' if re.search('[^aeiou]y$', lem) else lem + ('es' if re.search('(?:s|sh|ch|x|o)$', lem) else 's')
    if tag == 'VBG':
        return (lem[:-1] if lem.endswith('e') and (not lem.endswith('ee')) else lem + (lem[-1] if 雙 else '')) + 'ing'
    return lem

def _ER():
    import 英文讀解 as ER
    return ER

def _已會動詞():
    ER = _ER()
    out = []
    for k in ('失動詞', '得動詞', '到場動詞', '離場動詞'):
        out += [w for w in ER._詞們(k) if ' ' not in w and w not in out]
    return out

def _碼知(w):
    try:
        return w.lower() in _ER()._碼表()[0]
    except Exception:
        return False

def _動向(lem, prt=''):
    try:
        return _ER()._動類(lem, prt)
    except Exception:
        return None

def _不認得(tok, i, j):
    t = tok[i]
    prt = tok[j - 1][0].lower() if j > i + 1 else ''
    if t[2] == 'VERB':
        if t[1] in _結構動:
            return False
        return _動向(t[0].lower(), prt) is None and _動向(t[1], prt) is None and (not _碼知(t[0])) and (not _碼知(t[1]))
    return not _碼知(t[0])

def _會(說, 原):
    ws = 原.split()
    return bool(_動向(ws[0], ws[1] if len(ws) > 1 else '')) or _碼知(說) or _碼知(ws[0])
_fn快 = {}

def 框架補詞(lem, tag):
    if 'fn' not in _fn快:
        try:
            from nltk.corpus import framenet as fn
            fn.frames_by_lemma('^lose\\.v$')
            _fn快['fn'] = fn
        except Exception:
            _fn快['fn'] = None
    fn = _fn快['fn']
    if fn is None:
        return []
    已會 = _已會動詞()
    out = []
    try:
        frames = fn.frames_by_lemma('(?i)^' + re.escape(lem) + '\\.v$')
    except Exception:
        return []
    for f in frames:
        if f.name not in _自查框架:
            continue
        會 = [(l, _動向(l)) for l in (lu[:-2] for lu in f.lexUnit if lu.endswith('.v')) if l in 已會 and l != lem]
        向 = {c for _l, c in 會 if c}
        if len(向) != 1 or not 會:
            continue
        目 = sorted((l for l, _c in 會), key=已會.index)[0]
        形 = _變形(目, tag)
        if all((形 != x[0] for x in out)):
            out.append((形, f'FrameNet {f.name}（{lem} → {目}）'))
    return out

def 找卡點(題文, e):
    句們 = [s for s in 題文正規.切句(題文) if s.strip()]
    out = []
    for s in e.get('過程') or []:
        s = str(s)
        m = re.search('【丟失】第 (\\d+) 句讀不出', s)
        if m and 0 < int(m.group(1)) <= len(句們):
            k = int(m.group(1))
            out.append((k, 句們[k - 1], '句讀不出', None))
        m = re.search('【缺常識】動詞 (\\S+) 不在得／失詞表', s)
        if m:
            v = m.group(1)
            k = next((i for i, x in enumerate(句們, 1) if re.search(f'(?i)\\b{re.escape(v)}\\b', x)), 0)
            if k:
                out.append((k, 句們[k - 1], '動詞不認得', v.lower()))
    if not out:
        out = [(k, s, '拒因：' + str(e.get('拒因') or '')[:40], None) for k, s in enumerate(句們, 1)]
    見, uniq = (set(), [])
    for x in out:
        if (x[0], x[3]) not in 見:
            見.add((x[0], x[3]))
            uniq.append(x)
    return uniq

def _換字(q, 左, 右):
    return _左式(左).sub(lambda m: 右[:1].upper() + 右[1:] if m.group(0)[:1].isupper() else 右, q)

def 自查一題(題號, 題文, 答, 每題試=8, 排程=False):
    import 語法查詢庫 as G
    ER = _ER()
    說明, 學行, ids = ([], [], [])
    r0 = _試解(題文)
    初 = '對' if _答對(r0, 答) else '錯' if r0.get('欄') == '主' and r0.get('答') is not None else '拒'
    if 初 == '對':
        return ([f'{題號}：現在已經答對，不用自查'], [], [], 初)
    e = ER.解(題文)
    卡們 = 找卡點(題文, e)
    toks = G.剖([s for _k, s, _g, _v in 卡們])
    試數, 看過 = (0, set())
    for (k, 句, 格, 動), tok in zip(卡們, toks):
        for i, j in G.說法跨(tok):
            if 動 and tok[i][0].lower() != 動:
                continue
            if not _不認得(tok, i, j):
                continue
            左 = G._說(tok, i, j)
            if not re.fullmatch("[a-z][a-z' \\-]*", 左) or 左 in 看過:
                continue
            看過.add(左)
            候 = []
            if tok[i][2] == 'VERB' and j == i + 1:
                候 += [(右, 據) for 右, 據 in 框架補詞(tok[i][1], tok[i][3])]
                if os.environ.get('自查同義', '0') == '1':
                    import 訂正_自查
                    候 += [(右, 據) for 右, 據 in 訂正_自查.同義補詞(tok[i][1], tok[i][3]) if all((右 != x[0] for x in 候))]
            類 = {}
            for pid, 原句, 說, 原 in G.類比查(tok, i, j, 排除題=題號):
                if _會(說, 原) and re.fullmatch("[a-z][a-z' \\-]*", 說):
                    類.setdefault(說, []).append((pid, 原句))
            for 說, 例 in sorted(類.items(), key=lambda x: -len(x[1]))[:4]:
                候.append((說, f'類比 {例[0][0]}「{例[0][1][:80]}」（同骨架已會句 {len(例)} 句）'))
            說明.append(f"{題號} 第{k}句〔{格}〕卡在「{左}」：候選 {len(候)} 個（FrameNet {sum((1 for _r, d in 候 if d.startswith('FrameNet')))}、類比 {sum((1 for _r, d in 候 if d.startswith('類比')))}）")
            for 右, 據 in 候:
                if 試數 >= 每題試:
                    break
                if 右 == 左:
                    continue
                試數 += 1
                r = _試解(_換字(題文, 左, 右))
                if not _答對(r, 答):
                    說明.append(f"   粗試「{左} = {右}」原題沒答對（答 {r.get('答')}，標 {答}）｜{據}")
                    continue
                說明.append(f'   粗試「{左} = {右}」原題答對 → 送 學()｜{據}')
                行 = 學(題文, 答, {'層': '詞', '左': 左, '右': 右}, 排程, 來源='自查', 依據=據)
                學行 += [f'{題號}｜{x}' for x in 行]
                d = next((x for x in 讀候選() if x.get('層') == '詞' and x.get('左') == 左 and (x.get('來源') == '自查')), None)
                if d:
                    ids.append(d['id'])
                break
    if not 說明:
        說明.append(f'{題號}：卡點句裡沒有不認得的說法（卡住不是生字問題）')
    return (說明, 學行, ids, 初)

def 拆巧合換數字(q, 答):
    try:
        目標 = Fraction(str(答).replace(',', ''))
    except Exception:
        return (None, '沒有可用的答案')
    數 = _數們(q)
    if not 數 or len(數) > 6:
        return (None, '題中數字太多或沒有數字')
    值 = [x[2] for x in 數]
    式 = _算式們(值, 目標)
    if not 式:
        return (None, '反推不出算式（可能用到 half／twice 這類文字數）')
    rnd = random.Random(int(hashlib.md5(('拆巧合' + q).encode()).hexdigest()[:8], 16))
    for _ in range(600):
        新 = []
        for v in 值:
            if v.denominator != 1 or int(v) <= 2:
                新.append(v)
                continue
            iv = int(v)
            新.append(Fraction(rnd.randint(max(3, iv // 2), iv * 2 + 7)))
        換 = [n for n, v in zip(新, 值) if n != v]
        if not 換 or len(set(新)) != len(新) or any((n in 值 for n in 換)):
            continue
        結 = []
        for a, b in itertools.combinations(新, 2):
            結 += [a + b, a * b, abs(a - b)] + [x / y for x, y in ((a, b), (b, a)) if y]
        if len(set(結)) != len(結) or any((x in 新 for x in 結)):
            continue
        答們 = set()
        for f, _s in 式:
            try:
                答們.add(f(新))
            except (TypeError, ZeroDivisionError):
                答們.add(None)
        if len(答們) != 1:
            continue
        a = 答們.pop()
        if a is None or a <= 0 or a.denominator != 1:
            continue
        t = q
        for (s, e, _), v in sorted(zip(數, 新), key=lambda x: -x[0][0]):
            t = t[:s] + str(v) + t[e:]
        return ((t, str(a)), '')
    return (None, f'挑不到拆巧合的數字（算式 {len(式)} 種）')
_時點 = re.compile('\\b(left|now|remaining|in all|altogether|in total|total)\\b', re.I)

def 換所求(q):
    句們 = 題文正規.切句(q)
    k = max((i for i, s in enumerate(句們) if s.rstrip().endswith('?')), default=None)
    if k is None:
        return (None, '沒有問句')
    問, 前 = (句們[k], ' '.join(句們[:k] + 句們[k + 1:]))
    名們 = [n for n in dict.fromkeys(re.findall('\\b[A-Z][a-z]+\\b', 前)) if n.lower() not in _功能 | _be | _代 | {'how', 'if', 'then', 'after', 'each', 'every'} and n != 'I']
    for n in 名們:
        if re.search(f'\\b{n}\\b', 問):
            別 = [x for x in 名們 if x != n and (not re.search(f'\\b{x}\\b', 問))]
            if 別:
                return (' '.join(句們[:k] + [re.sub(f'\\b{n}\\b', 別[0], 問)] + 句們[k + 1:]), f'換人 {n}→{別[0]}')
    m = re.search('(?i)\\bhow (?:many|much) (?:more |fewer |less )?([a-z]+)', 問)
    if m:
        w = m.group(1).lower()
        物們 = [x for x in dict.fromkeys(re.findall('\\b\\d[\\d,]*\\s+(?:[a-z]+\\s+)?([a-z]+s)\\b', 前.lower())) if x.rstrip('s') != w.rstrip('s')]
        if 物們:
            return (' '.join(句們[:k] + [問[:m.start(1)] + 物們[0] + 問[m.end(1):]] + 句們[k + 1:]), f'換所求物 {w}→{物們[0]}')
    if _時點.search(問):
        新問 = _時點.sub('at first', 問, count=1)
        return (' '.join(句們[:k] + [新問] + 句們[k + 1:]), '換時點 → at first')
    return (None, '問句裡沒有可換的人／物／時點')

def _自查池(cid, 左):
    sys.path.insert(0, str(MOD / '英文階梯'))
    import 外池
    p = _左式(左)
    題 = [('外池', pid, q, g) for _s, pid, q, g in 外池.外池題() if p.search(q)]
    題 += [(h + '半', 號, q, g) for h, _名, 號, q, g in 外池.切半題() if p.search(q)]
    if not 題:
        return ({'題數': 0, '壞': 0, '救': 0, '驗收半': {}}, [])
    a0 = 外池._跑([(q, g) for _, _, q, g in 題], ())
    a1 = 外池._跑([(q, g) for _, _, q, g in 題], (f'訂正候選試={cid}',))
    結 = {'題數': 0, '壞': 0, '救': 0, '驗收半': {}}
    例 = []
    細 = _池細[cid] = []
    for (尺, pid, q, g), (j0, _r0), (j1, r1) in zip(題, a0, a1):
        k0 = j0 if j0 in ('對', '拒') else '錯'
        k1 = j1 if j1 in ('對', '拒') else '錯'
        if 尺 != '驗收半':
            細.append({'尺': 尺, '號': pid, '題': q, '標': str(g), '前': k0, '後': k1})
        if 尺 == '驗收半':
            if k0 != k1:
                結['驗收半'][f'{k0}→{k1}'] = 結['驗收半'].get(f'{k0}→{k1}', 0) + 1
            continue
        結['題數'] += 1
        if k0 != k1 and (k1 == '錯' or k0 == '對'):
            結['壞'] += 1
            if len(例) < 3:
                例.append(f"[{k0}→{k1}] {pid}：{q[:120]}（標 {g}，加規則後 {r1.get('value')}）")
        elif k0 == '拒' and k1 == '對':
            結['救'] += 1
    return (結, 例)

def 自查門檻(cid, 題文, 答, 左, 右英):
    行 = []
    變, 因 = 拆巧合換數字(題文, 答)
    if not 變:
        return (False, [f'② 換數字：造不出（{因}），不能驗 → 待驗'])
    t, g = 變
    r = _試解(t, cid)
    if not _答對(r, g):
        return (False, [f"② 換數字 ✗：{t[:140]} → 答 {r.get('答')}（應 {g}）"])
    行.append(f"② 換數字 ✓：{t[:140]} → 答 {r.get('答')}（應 {g}）")
    反, 反說 = 換所求(t)
    if 反:
        r2 = _試解(反, cid)
        同 = r2.get('欄') == '主' and r2.get('答') is not None and (Fraction(str(r2['答'])) == Fraction(str(r['答'])))
        if 同:
            return (False, 行 + [f"② 反例 ✗（{反說}）：{反[-90:]} 答案沒變（{r2.get('答')}），可能是巧合讀法"])
        行.append(f"② 反例 ✓（{反說}）：答 {(r2.get('答') if r2.get('欄') == '主' else '拒')}（原 {r.get('答')}，有跟著變）")
    else:
        行.append(f'② 反例：造不出（{反說}），不擋')
    結, 例 = _自查池(cid, 左)
    驗 = '、'.join((f'{k} {v}' for k, v in 結['驗收半'].items())) or '無變動'
    if 結['壞']:
        return (False, 行 + [f"③ 外池兩臂 ✗：含「{左}」{結['題數']} 題，壞 {結['壞']}、救 {結['救']}｜驗收半 {驗}"] + [f'   {x}' for x in 例])
    行.append(f"③ 外池兩臂 ✓：含「{左}」{結['題數']} 題，壞 0、救 {結['救']}｜驗收半 {驗}")
    return (True, 行)

def _自查題們(src, 前=None, 只拒=False):
    sys.path.insert(0, str(MOD / '英文階梯'))
    p = Path(src)
    文 = p.read_text(encoding='utf-8-sig')
    if p.suffix != '.jsonl' and re.search('(?mi)^\\s*(?:答案|標答|answer)\\s*[:：]', 文):
        import 題目入口
        out = [(f'題目檔{i}', x['題'], x['答']) for i, x in enumerate(題目入口.切題(文), 1) if x.get('答') is not None]
        return out[:前] if 前 else out
    if p.suffix == '.jsonl':
        號們 = [json.loads(l).get('題號') for l in 文.splitlines() if l.strip()]
    else:
        號們 = [l.strip() for l in 文.splitlines() if l.strip() and (not l.startswith('#'))]
    import 外池
    金 = {pid: (q, str(g)) for _s, pid, q, g in 外池.外池題()}
    金.update({號: (q, str(g)) for h, _名, 號, q, g in 外池.切半題() if h == '開發'})
    驗收 = {號 for h, _名, 號, _q, _g in 外池.切半題() if h != '開發'}
    st = {}
    if 只拒:
        import 語法查詢庫 as G
        st = G.讀狀態()
    out = []
    for 號 in 號們:
        if not 號 or 號 in 驗收:
            continue
        if 只拒 and st.get(號) != '拒':
            continue
        if 號 in 金:
            out.append((號, *金[號]))
        elif 號.startswith('train-'):
            sys.path.insert(0, str(MOD))
            import 取題
            if 取題.是保留(號):
                continue
            try:
                x = 取題.取(號, 標答=True)
                out.append((號, x['題目'], x.get('標答')))
            except Exception:
                continue
        if 前 and len(out) >= 前:
            break
    return out

def 自查(src, 前=None, 只拒=False):
    題們 = _自查題們(src, 前, 只拒)
    print(f'自查 {len(題們)} 題（不呼叫模型）', flush=True)
    總 = {'題': len(題們), '已對': 0, '卡點': 0, '粗試': 0, '候選': 0}
    全ids, 初們 = ([], {})
    for 號, q, a in 題們:
        說, 學行, ids, 初們[號] = 自查一題(號, q, a)
        總['已對'] += any(('現在已經答對' in x for x in 說))
        總['卡點'] += sum((1 for x in 說 if '卡在「' in x))
        總['粗試'] += sum((1 for x in 說 if '粗試「' in x))
        總['候選'] += len(ids)
        全ids += ids
        for x in 說 + 學行:
            print(x, flush=True)
    ids = list(dict.fromkeys(全ids))
    列 = {d['id']: d for d in 讀候選()}
    生效 = [i for i in ids if 列.get(i, {}).get('狀態') == '自學']
    救, 錯 = (0, 0)
    if 生效:
        for 號, q, a in 題們:
            r = _試解(q)
            if 初們.get(號) != '對' and _答對(r, a):
                救 += 1
            elif 初們.get(號) != '錯' and r.get('欄') == '主' and (r.get('答') is not None) and (not _答對(r, a)):
                錯 += 1
    池救 = sum((int(m.group(1)) for i in 生效 for x in 列[i].get('自查驗', []) for m in [re.search('③ 外池兩臂 ✓：.*救 (\\d+)', x)] if m))
    print('')
    print(f"── 自查小結 ──\n{總['題']} 題｜開跑前已答對 {總['已對']}｜卡點（不認得的說法）{總['卡點']} 個｜原題粗試 {總['粗試']} 次｜送學候選 {len(ids)} 條｜過門檻生效 {len(生效)} 條、待驗 {sum((1 for i in ids if 列.get(i, {}).get('狀態') == '待驗'))} 條")
    print(f'這批題：救回 {救} 題、新錯 {錯} 題（自查前拒／錯 → 現在對；只在有規則生效時重算）｜生效規則外池兩臂救 {池救} 題（含本題）')
    for i in ids:
        d = 列.get(i, {})
        print(f"  #{i} [{d.get('狀態')}] {d.get('左')} → {d.get('右英')}｜{d.get('依據', '')}")
_池細 = {}
追問檔 = MOD / '英文階梯' / '訂正追問.jsonl'
if os.environ.get('訂正候選檔'):
    追問檔 = Path(str(CAND) + '.追問.jsonl')
_禁快 = {}

def _骨(q):
    return ' '.join(re.sub('\\d[\\d,./]*', '#', q.lower()).split())

def _禁送集():
    if '集' not in _禁快:
        h, 骨, 全 = (set(), set(), True)
        sys.path.insert(0, str(MOD / '英文階梯'))
        sys.path.insert(0, str(MOD))
        try:
            import 外池
            for 半, _名, _號, q, _g in 外池.切半題():
                if 半 != '開發':
                    h.add(hashlib.sha256(q.encode()).hexdigest())
                    骨.add(_骨(q))
        except Exception:
            全 = False
        try:
            import 抽題
            h |= set(抽題._盲測500()[1])
            h |= set(抽題._守門().排除()[1])
        except BaseException:
            全 = False
        _禁快['集'] = (h, 骨, 全)
    return _禁快['集']

def 可送(q, 來='卡'):
    if 來 in ('外池', '開發半'):
        return True
    h, 骨, 全 = _禁送集()
    return 全 and hashlib.sha256(q.encode()).hexdigest() not in h and (_骨(q) not in 骨)

def _三判(r, g):
    有 = r.get('欄') == '主' and r.get('答') is not None
    if str(g) in ('拒', '拒答', 'refuse'):
        return '對' if not 有 else '錯'
    return '拒' if not 有 else '對' if _答對(r, g) else '錯'

def 追問例(d, 細=None):
    cid, 左 = (d['id'], d['左'])
    右 = d.get('右英') or d.get('右')
    過, 沒, 目標 = ([], [], [])

    def 加(列, 來, q, 前, 後, 標):
        if q and 可送(q, 來) and all((x['題'] != q for x in 過 + 沒)):
            列.append({'來': 來, '題': q, '前': 前, '後': 後, '標': str(標)})
    src, 答 = (d.get('來源題'), d.get('答'))
    if src and 答 not in (None, ''):
        j0, j1 = (_三判(_試解(src), 答), _三判(_試解(src, cid), 答))
        加(沒 if j1 != '對' else 過, '來源題', src, j0, j1, 答)
        if j0 != '對' and 可送(src, '來源題'):
            目標.append(src)
        變, _因 = 拆巧合換數字(src, 答)
        if 變:
            k0, k1 = (_三判(_試解(變[0]), 變[1]), _三判(_試解(變[0], cid), 變[1]))
            if k1 != '對':
                加(沒, '變形', 變[0], k0, k1, 變[1])
    卡表 = {f'{s}:{i}': (q, g) for s, i, q, g in _卡們()}
    for x in d.get('小測沒過') or []:
        m = re.match('卡 ([^:：]+:.*?)（(.+?)）', x)
        if not m or m.group(1) not in 卡表:
            continue
        q, g = 卡表[m.group(1)]
        if not 可送(q, '卡'):
            continue
        q2 = _換字(q, 右, 左) if '→' in m.group(2) else q
        k0, k1 = (_三判(_試解(q), g), _三判(_試解(q2, cid), g))
        if k0 != k1 and (k1 == '錯' or k0 == '對'):
            加(沒, '卡', q2, k0, k1, g)
    if 細 is None:
        _池細.pop(cid, None)
        _自查池(cid, 左)
        細 = _池細.get(cid, [])
    for x in 細:
        if x['前'] != x['後'] and (x['後'] == '錯' or x['前'] == '對'):
            加(沒, x['尺'], x['題'], x['前'], x['後'], x['標'])
        elif x['前'] == '拒' and x['後'] == '對':
            加(過, x['尺'], x['題'], x['前'], x['後'], x['標'])
            目標.append(x['題'])
    for x in [x for x in 細 if x['前'] == x['後'] == '對'][:2]:
        加(過, x['尺'], x['題'], x['前'], x['後'], x['標'])
    return (過, 沒, 目標)
_果 = {'對': 'correct', '錯': 'WRONG answer', '拒': 'no answer'}

def 去專名(條, 題們):
    文 = ' '.join(題們)
    丟 = []
    白 = _人名詞 | {'team', 'teams', 'player', 'players', 'school', 'class', 'club', 'group', 'groups'}
    try:
        import 語法查詢庫 as G
        專名, 普通 = (set(), set())
        for tok in G.剖([s for q in 題們 for s in 題文正規.切句(q, '舊') if s.strip()]):
            for t in tok:
                (專名 if t[2] == 'PROPN' else 普通).add(t[0].lower())
        專名 -= 普通
    except Exception:
        專名 = None

    def 專(w):
        if ' ' in w or w in 白:
            return False
        if 專名 is not None:
            return w in 專名
        大 = [m for m in re.finditer(f"(?<![\\w'])({re.escape(w)})(?![\\w'])", 文, re.I)]
        if not 大:
            return False
        for m in 大:
            前 = 文[:m.start()].rstrip()
            if m.group(1)[:1].islower() or not 前 or 前[-1] in '.?!':
                return False
        return True
    新 = {}
    for k, v in (條 or {}).items():
        if isinstance(v, list):
            留 = [w for w in v if not 專(w)]
            丟 += [w for w in v if w not in 留]
            if 留:
                新[k] = 留
        else:
            新[k] = v
    return (新, 丟)
_因英 = (('問句讀不出所求', 'it could not tell what the question asks for'), ('讀不出', 'a sentence could not be read'), ('缺常識', 'missing common-sense knowledge'), ('沒有句型對上', 'no known sentence pattern matched'), ('後備逾時', 'fallback timed out'), ('條件讀不出', 'a condition could not be read'))

def _英因(因):
    英 = [e for k, e in _因英 if k in 因]
    return '; '.join(dict.fromkeys(英)) + f' (raw: {因})' if 英 else 因

def 追問題(左, 右, 過, 沒, 現條件=None, 輪=1, 前因='', 可換=False, 回饋='', 只改寫=False):
    行 = ['A rule-based reader of math word problems uses rewrite rules: before reading a problem it replaces a phrase with a phrase it already understands.', f'Rule under test: replace "{左}" with "{右}".' + (f' Current conditions: {json.dumps(現條件, ensure_ascii=False)}' if 現條件 else '')]
    if 輪 > 1 and 現條件:
        行.append(f'This is round {輪}. The conditions from the previous round were added, but the rule still fails on the problems below. Give the complete new set of conditions.')
    elif 輪 > 1:
        行.append(f'This is round {輪}. Last round no condition was given. Look again: compare the subject word right before the phrase and the words right after it in the good problems and in the failing problems.')
    if 回饋:
        行.append(回饋)
    if 過:
        行.append('\nThe rule is fine (or helps) in these problems:')
        行 += [f"P{i}. {x['題']}\n    [without the rule: {_果[x['前']]}; with the rule: {_果[x['後']]}]" for i, x in enumerate(過, 1)]
    行.append('\nThe rule FAILS in these problems:')
    行 += [f"F{i}. {x['題']}\n    [without the rule: {_果[x['前']]}; with the rule: {_果[x['後']]}]" for i, x in enumerate(沒, 1)]
    if 前因:
        行.append(f"\nIn the problem the rule came from, the reader still could not finish even after the rewrite. Reader's note: {_英因(前因)}")
    if 只改寫:
        行.append(f'\nNarrowing conditions cannot help here: even with the rule, the reader cannot answer the problems it should help. Look at where the reader gets stuck (the note above). If ONE phrase copied from the problem (not a number, not a name) could be rewritten to one of the known phrases below so that the reader can read that sentence, give it. Do NOT solve the problems, do NOT give any answers or numbers. If no such rewrite exists, give null and say why.\nKnown phrases:\n{_已知清單()}\n\nReply with ONE JSON object only, no other text:\n{{"rewrite": {{"from": "phrase copied from the problem", "to": "known phrase"}} or null, "why": "one short sentence"}}')
        return '\n'.join(行)
    行.append(f'\nQuestion: in which sentences should "{左}" be rewritten to "{右}", and in which not? Give conditions that can be checked on the literal words of the sentence: the subject word just before the phrase, the object words just after it, prepositions, whether the sentence is a question. Do NOT solve the problems, do NOT give any answers or numbers. If no literal condition can separate the good problems from the failing ones, use empty lists and say why.')
    if 可換:
        行.append(f'If a different rewrite of a phrase in the failing problem would work better, you may give it in "rewrite" ("to" must be one of these known phrases):\n{_已知清單()}')
    行.append('\nReply with ONE JSON object only, no other text:\n{"subject_any": [], "subject_not": [], "object_any": [], "object_not": [], "next_is_number": null, "sentence_type": "any", "sentence_has": [], "sentence_not": [], "problem_has": [], ' + ('"rewrite": null, ' if 可換 else '') + '"why": "one short sentence"}\nsubject_any/object_any = the rule applies only if one of these words is there; *_not = it must not apply if one is there; next_is_number = true/false/null; sentence_type = statement/question/any; lowercase English words only, no numbers.' + (' rewrite = {"from": "phrase copied from the problem", "to": "known phrase"} or null.' if 可換 else ''))
    return '\n'.join(行)
_條件對照 = {'subject_any': '主詞', 'subject_not': '非主詞', 'object_any': '受詞', 'object_not': '非受詞', 'sentence_has': '句含', 'sentence_not': '句不含', 'problem_has': '題含'}

def 解析條件(回):
    m = re.search('\\{.*\\}', re.sub('<think>.*?</think>', '', 回 or '', flags=re.S), re.S)
    if not m:
        return (None, None, '回覆裡沒有 JSON')
    try:
        j = json.loads(m.group(0))
    except Exception:
        return (None, None, 'JSON 讀不出')
    if not isinstance(j, dict):
        return (None, None, 'JSON 不是物件')

    def 詞(v):
        v = [v] if isinstance(v, str) else v if isinstance(v, list) else []
        return [w.strip().lower() for w in v if isinstance(w, str) and re.fullmatch("[A-Za-z][A-Za-z' \\-]{0,30}", w.strip())][:12]
    條 = {}
    for k, 名 in _條件對照.items():
        if 詞(j.get(k)):
            條[名] = 詞(j.get(k))
    if isinstance(j.get('next_is_number'), bool):
        條['後接數字'] = j['next_is_number']
    st = str(j.get('sentence_type') or '').lower()
    if st in ('question', 'statement'):
        條['句型'] = '問句' if st == 'question' else '陳述句'
    改 = None
    rw = j.get('rewrite')
    if isinstance(rw, dict) and isinstance(rw.get('from'), str) and isinstance(rw.get('to'), str):
        a, b = (rw['from'].strip().lower(), rw['to'].strip().lower())
        if re.fullmatch("[a-z][a-z' \\-]*", a) and re.fullmatch("[a-z][a-z' \\-]*", b) and (a != b):
            改 = (a, b)
    理 = str(j.get('why') or '')[:200]
    if not 條 and (not 改):
        return (None, None, '模型說找不到字面條件' + (f'：{理}' if 理 else ''))
    return (條, 改, 理)

def _找規則(鍵):
    列 = 讀候選()
    d = next((x for x in 列 if x.get('id') == 鍵), None)
    if d:
        return d
    cs = [x for x in 列 if x.get('層') == '詞' and x.get('左') == str(鍵).lower() and (x.get('狀態') != '自學')]
    return sorted(cs, key=lambda x: x.get('日期', ''))[-1] if cs else None

def _記追問(**k):
    if 暫時中():
        return
    try:
        _追加(追問檔, json.dumps(dict(時間=time.strftime('%Y-%m-%d %H:%M:%S'), **k), ensure_ascii=False))
    except OSError:
        pass

def _套到(左, 條, qs):
    return [q for q in qs if any((合條件(q, m.start(), m.end(), 條) for m in _左式(左).finditer(q)))]

def _標(cid, **k):
    列 = 讀候選()
    for x in 列:
        if x.get('id') == cid:
            x.update(k)
    寫候選(列)

def 追問(鍵, 輪數=3, 排程=False, 印=print):
    d0 = _找規則(鍵)
    if not d0:
        印(f'找不到規則「{鍵}」（給 id 或左邊說法）')
        return ('不用', [])
    if d0.get('狀態') == '自學' and (not d0.get('候選版')):
        印(f"#{d0['id']}「{d0['左']} → {d0.get('右英')}」已經生效，不用追問")
        return ('不用', [])
    if d0.get('來源題') in (None, '') or d0.get('答') in (None, ''):
        印(f"#{d0['id']} 沒有來源題或答案，沒辦法驗窄化後的規則")
        return ('不用', [])
    sys.path.insert(0, '__internal__/三方討論')
    import 隱私篩
    src, 答 = (d0['來源題'], d0['答'])
    現, 左, 右, 條 = (d0, d0['左'], d0.get('右英') or d0['右'], d0.get('條件'))
    細, 紀, 結論, 卡在, 回饋 = (None, [], '放棄', '', '')
    印(f"── 追問 #{d0['id']}「{左} → {右}」（狀態 {d0.get('狀態')}，來源 {d0.get('來源')}）──")
    for 輪 in range(1, 輪數 + 1):
        過, 沒, 目標 = 追問例(現, 細)
        if not 沒:
            卡在 = '沒有可送的失敗例（失敗在造不出變形／驗收半，或已不再失敗）：' + '；'.join((現.get('自查驗') or [])[-1:])
            印(f'第{輪}輪：{卡在}')
            if 輪 == 1:
                結論 = '不用'
            break
        if 輪 == 1 and (not 目標):
            卡在 = '沒有要救的題（來源題不靠這條就答對、外池含該說法的題沒有一題靠它救回）→ 規則多餘，不問模型'
            印(f'第{輪}輪：{卡在}')
            break
        前因 = ''
        if any((x['來'] == '來源題' for x in 沒)):
            前因 = str(_試解(src, 現['id']).get('拒因') or '')[:160]
        只改寫 = bool(目標) and (not any((x['後'] == '對' and x['題'] in 目標 for x in 過)))
        for 幾過, 幾沒 in ((3, 5), (2, 4), (1, 3)):
            ok, 送, 因 = 隱私篩.check(追問題(左, 右, 過[:幾過], 沒[:幾沒], 條, 輪, 前因, 可換=bool(前因), 回饋=回饋, 只改寫=只改寫))
            if ok or '太長' not in 因:
                break
        if not ok:
            結論, 卡在 = ('暫停', f'隱私篩擋下：{因}')
            break
        if _本小時模型條數() >= _每小時上限():
            結論, 卡在 = ('暫停', f'本小時模型老師已到上限（{_每小時上限()}）')
            break
        if 輪 > 1:
            time.sleep(random.uniform(3, 6))
        try:
            家, 回 = _叫模型(送)
        except Exception as ex:
            結論, 卡在 = ('暫停', f'模型叫不到：{ex}')
            break
        _記事件(來源=f'追問:{家}', 來源類='模型追問', 層='詞', 左=左, 右=右, 結果='提問', 題=src[:200], 輪=輪)
        新條, 改, 理 = 解析條件(回)
        丟 = []
        if 新條:
            新條, 丟 = 去專名(新條, [x['題'] for x in 過 + 沒])
            if not 新條 and (not 改):
                新條, 理 = (None, f"條件全是題目裡的專有名詞（{'/'.join(丟)}），丟掉後沒剩")
        rec = {'輪': 輪, '規則': f'{左} → {右}', '問': 送, '回': (回 or '')[:1500], '條件': 新條, '改寫': 改, '理由': 理, '沒過例': len(沒), '過例': len(過), '丟專名': 丟}
        印(f"\n第{輪}輪 提問（{len(沒)} 題沒過、{len(過)} 題過；模型 {家}）：\n{送}\n\n第{輪}輪 模型回：{(回 or '').strip()[:600]}")
        if 丟:
            印(f"   丟掉專有名詞條件：{'/'.join(丟)}（學句型不學題目）")
        回饋 = ''
        if 新條 is None and (not 改):
            rec['結果'] = 卡在 = f'第{輪}輪沒給條件：{理}'
            印(f'   → {卡在}')
            紀.append(rec)
            _記追問(原規則=d0['id'], **rec)
            continue
        新左, 新右 = (左, 右)
        擋 = None
        if 改:
            擋 = 預濾(改[0], 改[1], src) if _左式(改[0]).search(src) else '改寫的左邊不在來源題裡'
            if 擋:
                印(f'   改寫「{改[0]} = {改[1]}」不收：{擋}')
            else:
                新左, 新右 = 改
        if 只改寫:
            新條 = {}
            if (新左, 新右) == (左, 右):
                rec['結果'] = 卡在 = f'第{輪}輪（只問改寫）沒給可用的改寫：{擋 or 理}'
                印(f'   → {卡在}')
                紀.append(rec)
                _記追問(原規則=d0['id'], **rec)
                回饋 = f"Last round's rewrite was not usable ({('the right side must be exactly one of the known phrases' if 擋 else 'none given')}). Pick the phrase in the sentence where the reader gets stuck."
                continue
        新條 = 新條 or {}
        if 目標 and 新左 == 左 and (not _套到(新左, 新條, 目標)):
            rec['結果'] = 卡在 = f'第{輪}輪窄過頭：條件「{條件說(新條)}」連要救的 {len(目標)} 題都套不到'
            印(f'   → {卡在}')
            紀.append(rec)
            _記追問(原規則=d0['id'], **rec)
            回饋 = f"Last round's conditions {json.dumps(新條, ensure_ascii=False)} were too narrow: the rule would no longer apply to any of the problems it is supposed to help. Keep it applying to the good problems."
            continue
        印(f'   窄化規則：「{新左} → {新右}」條件：{條件說(新條)}')
        行 = 學(src, 答, {'層': '詞', '左': 新左, '右': 新右, '條件': 新條 or None}, 排程, 來源=f'追問:{家}', 依據=f"追問 #{d0['id']} 第{輪}輪：{理}")
        for x in 行:
            印(f'   {x}')
        d = next((x for x in reversed(讀候選()) if x.get('層') == '詞' and x.get('左') == 新左 and (_來源類(x.get('來源', '')) == '追問')), None)
        rec.update(結果=(d or {}).get('狀態', '?'), 門檻=行, 新規則=(d or {}).get('id'))
        紀.append(rec)
        _記追問(原規則=d0['id'], **rec)
        if d and d.get('狀態') == '自學':
            結論, 現 = ('生效', d)
            _標(d0['id'], 追問結論=f"窄化成 #{d['id']}（第{輪}輪生效）")
            break
        if not d:
            卡在 = '學() 沒留下規則：' + '；'.join(行[:1])
            continue
        卡在 = ('；'.join((x.strip() for x in 行 if '✗' in x or '小測試沒過' in x)) or '；'.join(行[:2]))[:300]
        現, 左, 右, 條 = (d, 新左, 新右, 新條)
        細 = _池細.get(d['id']) if any(('③ 外池兩臂' in x for x in 行)) else None
    if 結論 == '放棄':
        因 = f'追問 {len(紀)} 輪沒過，卡在：{卡在}'
        for x in {d0['id'], 現['id']}:
            _標(x, 狀態='放棄', 放棄因=因)
        印(f"\n⛔ 放棄 #{d0['id']}「{d0['左']}」：{因}")
    elif 結論 == '暫停':
        印(f'\n⏸ 暫停：{卡在}')
    elif 結論 == '生效':
        印(f"\n✅ 第{len(紀)}輪生效：#{現['id']}「{現['左']} → {現.get('右英')}」條件 {條件說(現.get('條件'))}")
    _記事件(來源='追問', 來源類='追問', 層='詞', 左=d0['左'], 右=d0.get('右英'), 結果=結論, 題=src[:200], 因=卡在)
    return (結論, 紀)

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預
if __name__ == '__main__':
    sys.path.insert(0, str(MOD))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.stdout.reconfigure(encoding='utf-8')
    排 = '--不排程' not in sys.argv
    _旗['只蓋章'] = '--只蓋章' in sys.argv
    _旗['不蓋章'] = '--模型蓋章' not in sys.argv
    sys.argv = [x for x in sys.argv if x not in ('--只蓋章', '--不蓋章', '--模型蓋章')]
    cmd = sys.argv[1:2]
    if cmd == ['審']:
        ls = 審(_參('--by'), _參('--自'), _參('--狀態', '全部'), '--全列' in sys.argv)
        print('\n'.join(ls) if ls else f"（{_參('--by') or '你'} 沒有要看的新規則）")
        print(f'\n共 {len(ls)} 條；蓋章：訂正吸收.py 蓋 <id> 好|疑|錯 "一句備註" --by 名字')
        sys.exit(0)
    if cmd == ['蓋'] and len(sys.argv) >= 4:
        備 = sys.argv[4] if len(sys.argv) > 4 and (not sys.argv[4].startswith('--')) else ''
        print(蓋(sys.argv[2], sys.argv[3], 備, _參('--by', '?')))
        sys.exit(0)
    if cmd == ['測']:
        ids = [d['id'] for d in 讀候選() if d.get('狀態') == '蓋章'] if '--全部蓋章' in sys.argv else sys.argv[2:3]
        for i in ids:
            for l in 測(i):
                print(l)
        sys.exit(0)
    if cmd == ['帳']:
        if '--報表' in sys.argv:
            報表()
        else:
            帳()
    elif cmd == ['吃'] and len(sys.argv) >= 3:
        t = 解析('訂正: ' + sys.argv[2])
        例 = _參('--例題')
        if not t or not 例:
            sys.exit('用法：訂正吸收.py 吃 "<說法> = <已會說法>" --來源 線長名 --例題 "<題>" [--答 N]')
        if t['層'] == '句':
            t['句號'] = int(re.search('\\d+', t['左']).group(0))
        src = _參('--來源', '線長')
        for l in 學(例, _參('--答'), t, 排, 來源=src if src.startswith(('線長', '使用者')) else f'線長:{src}'):
            print(l)
    elif cmd == ['老師']:
        檔 = sys.argv[2] if len(sys.argv) > 2 and (not sys.argv[2].startswith('--')) else None
        老師批次(檔, int(_參('--公開區', 0)), 排)
    elif cmd == ['自查'] and len(sys.argv) >= 3:
        if not 自學開():
            sys.exit('自學規則=0（或 --不要讀解_訂正候選）：自查來源關閉中，沒跑')
        try:
            sys.path.insert(0, '__internal__/團隊系統')
            from 排程守門 import 守門
            守門('訂正吸收器', f'自查 {Path(sys.argv[2]).name}（類比＋FrameNet＋外池兩臂，含該說法的題）', 分=15, 優先='中')
        except SystemExit:
            raise
        except Exception as ex:
            print(f'（排程守門 沒接上：{type(ex).__name__}）')
        前 = _參('--前')
        自查(sys.argv[2], int(前) if 前 else None, '--只拒' in sys.argv)
    elif cmd == ['追問'] and len(sys.argv) >= 3:
        if not 自學開():
            sys.exit('自學規則=0（或 --不要讀解_訂正候選）：追問關閉中，沒跑')
        if 排:
            try:
                sys.path.insert(0, '__internal__/團隊系統')
                from 排程守門 import 守門
                守門('訂正吸收器', f'追問 {sys.argv[2]}（模型問條件＋外池兩臂含該說法的題）', 分=15, 優先='中')
            except SystemExit:
                raise
            except Exception as ex:
                print(f'（排程守門 沒接上：{type(ex).__name__}）')
        追問(sys.argv[2], int(_參('--輪', 3)), False, 印=lambda s: print(s, flush=True))
    elif cmd == ['選'] and len(sys.argv) >= 4:
        for l in 選(sys.argv[2], sys.argv[3], _參('--來源', '使用者'), _參('--題')):
            print(l)
    elif cmd == ['測試中']:
        子 = sys.argv[2] if len(sys.argv) > 2 else '帳'
        if 子 == '結算':
            測試中結算(試算='--試算' in sys.argv)
        else:
            帳們 = 測試帳()
            for d in 測試中們():
                t = 帳們.get((d['id'], d.get('版本', 1)), {'對': set(), '錯': {}})
                print(f"#{d['id']} v{d.get('版本', 1)} {d.get('層')} 對 {len(t['對'])} 錯 {len(t['錯'])}｜{d.get('左')} => {d.get('右英') or d.get('右')}"[:200])
            print(f'共 {len(測試中們())} 條測試中')
    elif cmd == ['老師題'] and len(sys.argv) >= 3:
        for l in 模型老師(sys.argv[2], _參('--答'), 排):
            print(l)
    elif cmd == ['回推'] and len(sys.argv) >= 3:

        def _跑回推():
            for l in 回推(sys.argv[2], _參('--答'), _參('--卡點'))['行']:
                print(l)
        if '--暫時' in sys.argv:
            with 暫時():
                _跑回推()
        else:
            _跑回推()
    else:
        print(__doc__)
