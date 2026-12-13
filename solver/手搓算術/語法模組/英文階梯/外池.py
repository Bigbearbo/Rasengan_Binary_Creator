# -*- coding: utf-8 -*-
import collections
import hashlib
import json
import os
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(HERE))
os.environ.setdefault('英文讀解', '1')

def _量測直跑(做什麼, 分):
    if os.name == 'nt':
        sys.path.insert(0, str(MOD.parent.parent / '團隊系統'))
        from 排程守門 import 直跑守門
        直跑守門('外池', 做什麼, mb=900, 分=分)

def _參(名, 預=None):
    a = sys.argv[1:]
    return a[a.index(名) + 1] if 名 in a else 預

def 標答修正():
    if '--不要標答修正' in sys.argv:
        return {}
    p = HERE / '標答修正.jsonl'
    if not p.exists():
        return {}
    out = {}
    for l in open(p, encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            try:
                v = Fraction(str(d['修正標答']))
            except ValueError:
                continue
            if d.get('類別') == '題壞':
                v = _題壞標(v)
            elif d.get('類別') == '爭議' and d.get('可接受'):
                v = _爭議標(v)
                v.可 = frozenset((Fraction(str(x)) for x in d['可接受'] if str(x) != '拒'))
            out[d['題號']] = v
    return out

class _爭議標(Fraction):
    可 = frozenset()
_爭議對 = collections.Counter()

class _題壞標(Fraction):
    原 = None

class _修訂標(Fraction):
    pass

def _修標(修, pid, 原):
    v = 修.get(pid)
    if v is None:
        return 原
    if isinstance(v, _題壞標):
        v2 = _題壞標(v)
        v2.原 = 原
        return v2
    if isinstance(v, _爭議標):
        v2 = _爭議標(v)
        v2.可 = v.可
    else:
        v2 = _修訂標(v)
    v2.原 = 原
    return v2

def 外池題(含近似=False):
    修 = 標答修正()
    import 抽題
    劃 = 抽題.劃分()
    已 = 劃['開發'] | 劃['驗收'] | 劃['永久排除']
    if not 含近似:
        已 |= 劃['近似驗收半']
    try:
        守 = 抽題._守門()
        排h = 守.排除()[1]
    except BaseException:
        排h = set()
    try:
        盲ids, 盲h = 抽題._盲測500()
    except Exception:
        盲ids, 盲h = (set(), set())
    out = []
    for s in ('mawps', 'asdiv', 'svamp'):
        g = 抽題.來源標答(s)
        for pid, text in 抽題._來源題(s):
            if pid in 已 or pid in 盲ids:
                continue
            th = hashlib.sha256(text.encode()).hexdigest()
            if th in 排h or th in 盲h:
                continue
            try:
                gg = Fraction(str(g[pid]).replace(',', ''))
            except Exception:
                continue
            out.append((s.upper(), pid, text, _修標(修, pid, gg)))
    return out
NIM候選檔 = MOD / '分層' / '變形卡' / 'NIM候選_1203.jsonl'

def NIM候選題():
    out = []
    try:
        行們 = NIM候選檔.read_text(encoding='utf-8').splitlines()
    except OSError:
        return out
    修 = 標答修正()
    for l in 行們:
        if not l.strip():
            continue
        d = json.loads(l)
        try:
            g = Fraction(str(d['NIM答']).replace(',', ''))
        except Exception:
            continue
        種子, 序 = (d.get('種子號'), d.get('序'))
        g = _修標(修, f'NIM候選_1203:{種子}:{序}', g)
        out.append(('NIM', f'{種子}#{序}', d['題'], g))
    return out

def 切半題(含近似=False):
    import 量切半
    import 抽題
    切 = 抽題.劃分()['階原' if 含近似 else '階']
    out = []
    修 = 標答修正()
    for 名, 題 in 量切半.全階():
        dev, acc = (切[名]['開發'], 切[名]['驗收'])
        for 號, q, g in 題:
            if 號 in dev:
                out.append(('開發', 名, 號, q, _修標(修, 號, g)))
            elif 號 in acc:
                out.append(('驗收', 名, 號, q, g))
    return out
_捨去記號 = '【捨去餘數'
_進位記號 = '【進位'
_舊近參數 = '--不要讀解_二五截斷近'

def 評分步驟旗標(步驟):
    return [記號 for 記號 in (_捨去記號, _進位記號) if any((記號 in s for s in 步驟))]

def 評分參數():
    return [_舊近參數] if _舊近參數 in sys.argv else []

def _捨去體例差(r, g):
    try:
        G, v = (Fraction(str(g)), Fraction(r['value']))
    except Exception:
        return False
    if G.denominator == 1:
        return False
    步 = r.get('過程', [])
    if v == Fraction(G.numerator // G.denominator) and any((_捨去記號 in x for x in 步)):
        return True
    return v == Fraction(-(-G.numerator // G.denominator)) and any((_進位記號 in x for x in 步))

def _四捨五入容差(r, g):
    try:
        G, v = (Fraction(str(g)), Fraction(r['value']))
    except Exception:
        return False
    if _舊近參數 not in sys.argv:
        if v.denominator == 1 or v == G or G.denominator == 1:
            return False
        k = next((i for i in range(1, 31) if (G * 10 ** i).denominator == 1), None)
        if k is None:
            return False
        q = v * 10 ** k
        截 = Fraction(q.numerator // q.denominator) if q >= 0 else -Fraction(-q.numerator // q.denominator)
        入 = Fraction((q + Fraction(1, 2)).numerator // (q + Fraction(1, 2)).denominator) if q >= 0 else -Fraction((-q + Fraction(1, 2)).numerator // (-q + Fraction(1, 2)).denominator)
        return 截 / 10 ** k == G or 入 / 10 ** k == G
    if v.denominator == 1 or v == G or (G * 10).denominator == 1:
        return False
    for k in (2, 3):
        if (G * 10 ** k).denominator == 1 and (k == 2 or (G * 100).denominator != 1):
            q = v * 10 ** k
            n = q.numerator // q.denominator
            if q - n >= Fraction(1, 2):
                n += 1
            return Fraction(n, 10 ** k) == G
    return False

def _新判():
    return os.environ.get('答案規格判分', '1') not in ('0', 'false', 'False') and '--舊判分' not in sys.argv
_規格計 = collections.Counter()

def _規格判(r, g, q):
    import 答案規格 as _規
    j, 由 = _規.判(r['value'], g, q or '')
    if j == '對':
        if 由.startswith('照題目規格'):
            _規格計['照題目規格'] += 1
        elif 由.startswith('形式換算'):
            _規格計['形式換算'] += 1
        return '對'
    if j == '近':
        _規格計['標答體例'] += 1
        return '近'
    if 由.startswith('防假陽性'):
        _規格計['防假陽性'] += 1
    if j == '形式不同':
        _規格計['形式不同'] += 1
    return None

def _判(r, g, q=None):
    if r['status'] != 'ok':
        return '拒'
    if isinstance(g, _題壞標):
        try:
            if Fraction(r['value']) in (Fraction(g), g.原):
                return '壞'
        except Exception:
            pass
    if isinstance(g, _爭議標):
        try:
            if Fraction(r['value']) in g.可:
                _爭議對['對'] += 1
                return '對'
        except Exception:
            pass
    if _新判():
        try:
            j = _規格判(r, g, q)
        except Exception:
            j = '舊'
        if j in ('對', '近'):
            return j
    if not _新判() or j == '舊':
        try:
            if Fraction(r['value']) == Fraction(g):
                return '對'
        except Exception:
            return '錯'
        if _四捨五入容差(r, g):
            return '近'
    if _捨去體例差(r, g):
        if '--不要捨去算對' in sys.argv:
            return '差'
        _修正對['捨去餘數'] += 1
        return '對'
    return '錯'
_修正對 = collections.Counter()

def _跑(題們, 加參=()):
    import 英文讀解 as ER
    import G1引擎接線 as G1

    def 做():
        if not G1.開():
            return [(_判((r := ER.解(q)), g, q), r) for q, g in 題們]
        return [(_判((r := G1.外池解(q, ER.解(q))), g, q), r) for q, g in 題們]
    return _在臂(加參, 做)

def _在臂(加參, 做):
    原 = list(sys.argv)
    基 = list(原)
    for 旗 in ('--臂', '--基'):
        if 旗 in 基:
            i = 基.index(旗)
            del 基[i:i + 2]
    環 = [x for x in 加參 if '=' in x and (not x.startswith('--'))]
    原環 = {k: os.environ.get(k) for k in (x.split('=', 1)[0] for x in 環)}
    for x in 環:
        k, v = x.split('=', 1)
        os.environ[k] = v
    sys.argv = 基 + [x for x in 加參 if x and x not in 環]
    try:
        return 做()
    finally:
        sys.argv = 原
        for k, v in 原環.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
格 = lambda c: f"總 {sum(c.values())}：答 {c.get('對', 0) + c.get('錯', 0) + c.get('差', 0) + c.get('壞', 0) + c.get('近', 0)}／對 {c.get('對', 0)}／錯 {c.get('錯', 0)}" + (f"／捨去體例差 {c['差']}" if c.get('差') else '') + (f"／題壞 {c['壞']}" if c.get('壞') else '') + (f"／四捨五入差 {c['近']}" if c.get('近') else '') + f"／拒 {c.get('拒', 0)}" + (f"（照原標答：對 {c.get('對', 0)}／錯 {c.get('錯', 0) + c.get('差', 0) + c.get('壞', 0) + c.get('近', 0)}" + (f"；容差口徑：對 {c.get('對', 0) + c.get('近', 0)}" if c.get('近') else '') + '）' if c.get('差') or c.get('壞') or c.get('近') else '')

def 量():
    _量測直跑('外池量測', 15)
    題 = 外池題()
    res = _跑([(q, g) for _, _, q, g in 題])
    計 = collections.defaultdict(collections.Counter)
    for (s, _, _, _), (j, _) in zip(題, res):
        計[s][j] += 1
        計['合計'][j] += 1
    for s in ('MAWPS', 'ASDIV', 'SVAMP', '合計'):
        print(f'外池 {s:<6} {格(計[s])}')
    if _爭議對:
        print(f"（爭議題判對 {_爭議對['對']} 題，已算在「對」裡；）")
    if _修正對:
        print(f"（其中修正標答判對 {_修正對['捨去餘數']} 題＝捨去餘數，我們修正過的標答，已算在「對」裡；）")
    if _規格計:
        print(規格計行())

def 規格計行():
    c = _規格計
    if not _新判():
        return '（判法：舊判，--舊判分／答案規格判分=0）'
    return f"（答案規格判：取捨 照題目規格 {c['照題目規格']} 題〔算對〕／標答體例 {c['標答體例']} 題〔近，容差口徑才算對〕；形式換算 {c['形式換算']} 題〔算對〕；形式不同 {c['形式不同']} 題〔算錯〕；防假陽性擋 {c['防假陽性']} 題〔算錯〕）"

def _基臂快取():
    try:
        sys.path.insert(0, str(MOD.parent.parent / '團隊系統'))
        import 基臂快取
        return 基臂快取
    except Exception:
        return None

def 判():
    臂 = (_參('--臂') or '').split()
    if not 臂:
        sys.exit('要給 --臂 "--要讀解_X …"')
    _量測直跑('外池兩臂', 30)
    看 = '--看' in sys.argv
    _訂正快照()
    資料0 = _資料快照()
    尺們 = []
    半題 = 切半題()
    for 半 in ('驗收', '開發'):
        sub = [x for x in 半題 if x[0] == 半]
        尺們.append((半 + '半', [(x[1], x[2], x[3], x[4]) for x in sub]))
    尺們.append(('外池', 外池題()))
    含NIM = '--含NIM候選' in sys.argv
    if 含NIM:
        尺們.append(('NIM候選', NIM候選題()))
    結 = {}
    基 = (_參('--基') or '').split()
    基臂快取 = _基臂快取()
    for 名, 題 in 尺們:
        if 基臂快取:
            a0 = 基臂快取.跑基(名, 題, 基, lambda: _跑([(q, g) for _, _, q, g in 題], 基))
        else:
            a0 = _跑([(q, g) for _, _, q, g in 題], 基)
        a1 = _跑([(q, g) for _, _, q, g in 題], 臂)
        c0, c1, 移 = (collections.Counter(), collections.Counter(), collections.Counter())
        變 = []
        for (s, pid, q, g), (j0, r0), (j1, r1) in zip(題, a0, a1):
            c0[j0] += 1
            c1[j1] += 1
            if j0 != j1:
                移[f'{j0}→{j1}'] += 1
            elif j0 == '錯' and r0.get('value') != r1.get('value'):
                移['錯→錯變值'] += 1
            if (j0 != j1 or (j0 == '錯' and r0.get('value') != r1.get('value'))) and 名 != '驗收半':
                變.append((pid, j0, j1, r0.get('value'), r1.get('value'), g, q, r1))
        結[名] = (c0, c1, 移)
        print(f'{名}：臂0 {格(c0)}｜臂1 {格(c1)}｜轉移 ' + ('、'.join((f'{k} {v}' for k, v in sorted(移.items()))) or '無'))
        for k, arm in enumerate((a0, a1)):
            gc = collections.Counter((r['G1合判'] for _, r in arm if 'G1合判' in r))
            if gc:
                print(f'  臂{k} G1：' + '、'.join((f'{x} {n}' for x, n in sorted(gc.items()))))
        if 名 == 'NIM候選':
            for pid, j0, j1, v0, v1, g, q, r1 in 變:
                if j0 == '對' and j1 in ('拒', '錯'):
                    print(f'  [NIM {j0}→{j1}] {pid} 標 {g} 臂0 {v0} 臂1 {v1}｜{q[:160]}')
                    if j1 == '拒':
                        print(f"     拒因：{str(r1.get('reason') or r1.get('拒因') or '')[:160]}")
        elif 看 and 變:
            for pid, j0, j1, v0, v1, g, q, r1 in 變:
                print(f'  [{j0}→{j1}] {pid} 標 {g} 臂0 {v0} 臂1 {v1}｜{q[:160]}')
                if j1 == '錯':
                    print('     ' + '\n     '.join(r1.get('過程', [])))
    v0, v1, mv = 結['驗收半']
    驗不退 = v1['對'] + v1['差'] + v1['壞'] + v1['近'] >= v0['對'] + v0['差'] + v0['壞'] + v0['近'] and v1['錯'] <= v0['錯'] and (mv['對→錯'] == 0) and (mv['對→拒'] == 0)
    w0, w1, mw = 結['外池']
    外漲 = mw['拒→對'] > 0 and mw['拒→錯'] == 0 and (mw['對→錯'] == 0) and (mw['對→拒'] == 0)
    d0, d1, md = 結['開發半']
    開不退 = md['對→錯'] == 0 and md['對→拒'] == 0 and (md['拒→錯'] == 0)
    import 卡兩臂
    print('')
    卡錯, _ = 卡兩臂.比(基, 臂)
    卡過 = not 卡錯
    NIM過, NIM說 = (True, '')
    if 含NIM:
        _, _, mn = 結['NIM候選']
        NIM過 = mn['對→錯'] == 0 and mn['對→拒'] == 0
        NIM說 = f"NIM候選 對→錯 {mn['對→錯']}、對→拒 {mn['對→拒']}；"
    print(f'\n門檻判定（驗收半不退步＋外池漲且錯 0＋變形卡 0 新錯' + ('＋NIM候選 0 退步' if 含NIM else '') + f"；開發半不退步作參考）：驗收半不退步 {('是' if 驗不退 else '否')}；外池 拒→對 {mw['拒→對']}、拒→錯 {mw['拒→錯']}、對→錯 {mw['對→錯']}、對→拒 {mw['對→拒']} → {('漲且錯 0' if 外漲 else '沒過')}；開發半不退步 {('是' if 開不退 else '否')}；{NIM說}變形卡新錯 {len(卡錯)} → {('可以開' if 驗不退 and 外漲 and 開不退 and 卡過 and NIM過 else '維持關')}")
    變檔 = _資料變了(資料0)
    if 變檔:
        print('【量測警告】兩臂跑的期間這些資料檔被改過（臂0／臂1 可能讀到不同版本，轉移數不可信，請重跑）：' + '、'.join(變檔))
    try:
        import 搶答偵測
        舊數 = 搶答偵測.上次數()
        新數 = _在臂(臂, 搶答偵測.跑)
        print(f"\n#378 搶答衝突（臂1，外池＋開發半）：{新數} 題（上次 {(舊數 if 舊數 is not None else '無紀錄')}）")
        if 舊數 is not None and 新數 > 舊數:
            print(f'【警告】搶答衝突比上次多 {新數 - 舊數} 題（看 英文階梯\\搶答衝突.jsonl；只警告、不擋）')
    except Exception as e:
        print('#378 搶答偵測跑不起來：', str(e)[:120])
    if 卡錯:
        sys.exit(1)
自學檢紀錄 = Path(os.environ.get('自學檢紀錄檔') or HERE / '自學檢紀錄.jsonl')

def 自學檢():
    import re, subprocess, time
    _訂正快照()
    try:
        sys.path.insert(0, str(MOD.parent.parent / '團隊系統'))
        from 排程守門 import 守門
        守門('自學檢', '重量測：外池＋NIM候選 自學規則=0/1 兩臂', mb=800, 分=25, 優先='中')
    except ImportError:
        pass
    t0 = time.time()
    尺們 = [('外池', 外池題()), ('NIM候選', NIM候選題())]
    差們, 計 = ([], {})
    for 名, 題 in 尺們:
        a0 = _跑([(q, g) for _, _, q, g in 題], ['自學規則=0'])
        a1 = _跑([(q, g) for _, _, q, g in 題], ['自學規則=1'])
        移 = collections.Counter((f'{j0}→{j1}' for (j0, _), (j1, _) in zip(a0, a1) if j0 != j1))
        計[名] = dict(移)
        print(f'{名} {len(題)} 題：自學=0 {格(collections.Counter((j for j, _ in a0)))}｜自學=1 {格(collections.Counter((j for j, _ in a1)))}｜轉移 ' + ('、'.join((f'{k} {v}' for k, v in sorted(移.items()))) or '無'), flush=True)
        for (s, pid, q, g), (j0, r0), (j1, r1) in zip(題, a0, a1):
            if (j0, j1) in (('對', '拒'), ('對', '錯'), ('拒', '錯')):
                差們.append((名, pid, q, g, j0, j1, r0, r1))
    for 名, pid, q, g, j0, j1, r0, r1 in 差們:
        用 = sorted(set(re.findall('#([0-9a-f]{6,}) v\\d+', (r1.get('過程') or [''])[-1] if r1.get('過程') else '')))
        if len(用) > 1:
            元 = [cid for cid in 用 if _跑([(q, g)], ['自學規則=1', f'訂正候選關={cid}'])[0][0] == j0]
        else:
            元 = 用
        print(f"  [{名} {j0}→{j1}] {pid} 標 {g} 自學=0 {r0.get('value')} 自學=1 {r1.get('value')}｜元凶規則 {'、'.join(元) or '（追不到）'}｜{q[:140]}")
        with open(自學檢紀錄, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M'), '尺': 名, '題號': pid, '轉移': f'{j0}→{j1}', '元凶': 元, '用到': 用, '值': [str(r0.get('value')), str(r1.get('value'))]}, ensure_ascii=False) + '\n')
    with open(自學檢紀錄, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M'), '摘要': 計, '變差': len(差們), '秒': round(time.time() - t0)}, ensure_ascii=False) + '\n')
    print(f'自學檢：變差 {len(差們)} 題（{round(time.time() - t0)} 秒）')
    sys.exit(1 if 差們 else 0)

def 自學檢今天跑過():
    try:
        for l in reversed(自學檢紀錄.read_text(encoding='utf-8').splitlines()):
            d = json.loads(l)
            if '摘要' in d:
                return d['時間'][:10] == __import__('time').strftime('%Y-%m-%d')
    except (OSError, ValueError):
        pass
    return False

def _訂正快照():
    if os.environ.get('訂正候選檔'):
        return
    import shutil, tempfile
    快 = Path(tempfile.mkdtemp(prefix='訂正快照_')) / '訂正候選.jsonl'
    try:
        shutil.copyfile(HERE / '訂正候選.jsonl', 快)
    except OSError:
        快.write_text('', encoding='utf-8')
    os.environ['訂正候選檔'] = str(快)
_快照中不看 = {'訂正候選.jsonl', '訂正事件.jsonl'}

def _資料快照():
    out = {}
    for d in (HERE, MOD / '知識庫', MOD / '常識'):
        try:
            for p in d.iterdir():
                if p.suffix in ('.json', '.jsonl'):
                    out[str(p)] = _磁碟雜湊(p)
        except OSError:
            pass
    return out

def _磁碟雜湊(p):
    try:
        fd = os.open(str(p), os.O_RDONLY | getattr(os, 'O_BINARY', 0))
    except OSError:
        return None
    h = hashlib.sha256()
    try:
        while True:
            b = os.read(fd, 1 << 20)
            if not b:
                break
            h.update(b)
    finally:
        os.close(fd)
    return h.hexdigest()

def _凍結檔名():
    try:
        清 = json.load(open(Path(os.environ['鎖版資料快照']) / '清單.json', encoding='utf-8'))
        return {Path(k).name for k in 清.get('檔', {})}
    except (KeyError, OSError, ValueError):
        return set()

def _資料變了(舊):
    新 = _資料快照()
    略 = (_快照中不看 if os.environ.get('訂正候選檔') else set()) | _凍結檔名()
    return sorted((Path(k).name for k in set(舊) | set(新) if 舊.get(k) != 新.get(k) and Path(k).name not in 略))

def _尺們():
    半題 = 切半題()
    尺 = [(半 + '半', [(x[1], x[2], x[3], x[4]) for x in 半題 if x[0] == 半]) for 半 in ('驗收', '開發')]
    尺.append(('外池', 外池題()))
    return 尺

def 快照():
    出 = _參('--出')
    if not 出:
        sys.exit('要給 --出 檔')
    _量測直跑('外池三尺快照', 20)
    存 = {}
    for 名, 題 in _尺們():
        res = _跑([(q, g) for _, _, q, g in 題])
        判字 = ''.join(({'對': 'O', '錯': 'X', '差': 'D', '壞': 'B', '近': 'R'}.get(j, '-') for j, _ in res))
        ids = [pid for _, pid, _, _ in 題]
        存[名] = {'雜湊': hashlib.sha256('|'.join(ids).encode()).hexdigest()[:16], '判': 判字}
        if 名 != '驗收半':
            存[名]['ids'] = ids
        print(f"{名}：{格(collections.Counter(({'O': '對', 'X': '錯', 'D': '差', 'B': '壞', 'R': '近', '-': '拒'}[c] for c in 判字)))}")
    try:
        import 量切半
        n, 壞 = 量切半.變形()
        存['變形'] = {'張': n, '壞': len(壞)}
        print(f'八例＋變形卡 {n} 張：壞 {len(壞)}')
    except Exception as e:
        存['變形'] = {'張': 0, '壞': 0, '錯誤': str(e)[:100]}
        print('八例＋變形卡 跑不起來：', str(e)[:100])
    Path(出).write_text(json.dumps(存, ensure_ascii=False), encoding='utf-8')

def 比():
    a = [x for x in sys.argv[2:] if not x.startswith('--')]
    舊, 新 = (json.load(open(p, encoding='utf-8')) for p in a[:2])
    from 英文退回卡 import _保留查詢
    保留 = _保留查詢()
    名稱 = {'O': '對', 'X': '錯', 'D': '差', 'B': '壞', 'R': '近', '-': '拒'}
    總, 退 = ({}, [])
    for 名 in ('驗收半', '開發半', '外池'):
        o, n = (舊[名], 新[名])
        if o['雜湊'] != n['雜湊'] or len(o['判']) != len(n['判']):
            總[名] = {'無法對照': '題單不同（切半.json 或外池範圍變了）'}
            退.append(f'{名}題單不同無法對照')
            print(f'{名}：題單不同，無法逐位對照')
            continue
        移, 保留移 = (collections.Counter(), collections.Counter())
        壞題 = []
        for i, (x, y) in enumerate(zip(o['判'], n['判'])):
            if x != y:
                k = f'{名稱[x]}→{名稱[y]}'
                移[k] += 1
                if 名 != '驗收半':
                    左, 右 = (o['ids'][i], n['ids'][i])
                    if 左 is None or 右 is None or 保留(左) or 保留(右):
                        保留移[k] += 1
                    elif k in ('對→錯', '對→拒', '拒→錯') and 左 == 右:
                        壞題.append(f'{左}（{k}）')
        c0 = collections.Counter((名稱[c] for c in o['判']))
        c1 = collections.Counter((名稱[c] for c in n['判']))
        總[名] = {'舊': dict(c0), '新': dict(c1), '轉移': dict(移)}
        print(f'{名}：舊 {格(c0)}｜新 {格(c1)}｜轉移 ' + ('、'.join((f'{k} {v}' for k, v in sorted(移.items()))) or '無'))
        if 名 == '驗收半':
            if 移['對→錯'] or 移['對→拒'] or c1['錯'] > c0['錯'] or (c1['對'] + c1['差'] + c1['近'] < c0['對'] + c0['差'] + c0['近']):
                退.append(f"驗收半退步（對→錯 {移['對→錯']}、對→拒 {移['對→拒']}、對 {c0['對']}→{c1['對']}、錯 {c0['錯']}→{c1['錯']}）")
        else:
            保留退 = sum((保留移[k] for k in ('對→錯', '對→拒', '拒→錯')))
            if 保留移:
                總[名]['保留轉移'] = dict(保留移)
            if 保留退:
                退.append(f'{名}保留列退步 {保留退} 題（只計數）')
            if 壞題:
                退.append(f'{名}退步 {len(壞題)} 題')
                總[名]['退步題'] = 壞題[:12]
                print('  退步：' + '、'.join(壞題[:12]))
    vo, vn = (舊.get('變形', {}), 新.get('變形', {}))
    if vn.get('壞', 0) > vo.get('壞', 0):
        退.append(f"八例＋變形卡 壞 {vo.get('壞', 0)}→{vn.get('壞')}")
    總['變形'] = {'舊壞': vo.get('壞'), '新壞': vn.get('壞'), '張': vn.get('張')}
    print('英文結果 ' + json.dumps({'退步': 退, '尺': 總}, ensure_ascii=False))
    sys.exit(1 if 退 else 0)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '量':
        量()
    elif a and a[0] == '判':
        判()
    elif a and a[0] == '快照':
        快照()
    elif a and a[0] == '比':
        比()
    elif a and a[0] == '自學檢':
        自學檢()
    else:
        print(__doc__)
