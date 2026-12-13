# -*- coding: utf-8 -*-
import importlib, json, os, sys, time
區 = os.path.dirname(os.path.abspath(__file__))
詞表檔 = os.path.join(區, '詞表.json')
帳檔 = os.path.join(區, '呼叫帳.jsonl')
淘汰天數 = 14
不算用量 = ('回歸', '自檢', '驗例')

def 讀詞表():
    if not os.path.exists(詞表檔):
        return {}
    return json.load(open(詞表檔, encoding='utf-8'))
_已載 = {}

def _載(提供):
    if 提供 in _已載:
        return _已載[提供]
    模, 函 = 提供.rsplit(':', 1)
    if 模 == '本檔':
        return globals()[函]
    if 模.startswith('舊區/'):
        import importlib.util as u
        路 = os.path.join(區, *模.split('/')) + '.py'
        spec = u.spec_from_file_location('舊區_' + os.path.basename(路)[:-3], 路)
        m = u.module_from_spec(spec)
        spec.loader.exec_module(m)
        f = getattr(m, 函)
    else:
        根 = os.path.dirname(區)
        if 根 not in sys.path:
            sys.path.insert(0, 根)
        if os.path.exists(os.path.join(區, 模 + '.py')):
            import importlib.util as u
            spec = u.spec_from_file_location('介面_' + 模, os.path.join(區, 模 + '.py'))
            m = u.module_from_spec(spec)
            spec.loader.exec_module(m)
            f = getattr(m, 函)
        else:
            f = getattr(importlib.import_module(模), 函)
    _已載[提供] = f
    return f
熱門檻, 冷門檻 = (50, 1)

def 凍結(碼, 版, 原始碼, 函名):
    os.makedirs(os.path.join(區, '舊區'), exist_ok=True)
    檔名 = f"{碼.replace('.', '_')}_v{版}.py"
    open(os.path.join(區, '舊區', 檔名), 'w', encoding='utf-8').write(f"# 凍結：{碼} 第 {版} 版的舊實作（{time.strftime('%m-%d %H:%M')}）。不要改；要改請加新版。\n" + 原始碼)
    表 = 讀詞表()
    表[碼]['版'][str(版)]['提供'] = f'舊區/{檔名[:-3]}:{函名}'
    表[碼]['版'][str(版)]['層'] = '冷'
    json.dump(表, open(詞表檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 表[碼]['版'][str(版)]['提供']

def 整理(天=淘汰天數):
    表 = 讀詞表()
    列 = []
    for 碼, d in 表.items():
        if 碼.startswith('_') or not isinstance(d, dict):
            continue
        for 版, 定 in d['版'].items():
            n = 近期次數(碼, 版, 天)
            現行 = 版 == str(d['現行'])
            建議 = '熱' if n >= 熱門檻 else '冷' if not 現行 and n <= 冷門檻 else '溫'
            列.append({'詞': 碼, '版': 版, '現行': 現行, '次數': n, '層': 定.get('層', '溫'), '建議': 建議, '狀態': 定.get('狀態')})
    return 列

def 預載():
    n = 0
    for 碼, d in 讀詞表().items():
        if 碼.startswith('_') or not isinstance(d, dict):
            continue
        for 定 in d['版'].values():
            if 定.get('層') == '熱' and 定.get('狀態') != '已淘汰':
                try:
                    _載(定['提供'])
                    n += 1
                except Exception:
                    pass
    return n

def 卸冷():
    冷 = {定['提供'] for d in 讀詞表().values() if isinstance(d, dict) and '版' in d for 定 in d['版'].values() if 定.get('層') == '冷'}
    for k in list(_已載):
        if k in 冷:
            del _已載[k]

def 近期次數(碼, 版, 天=淘汰天數):
    if not os.path.exists(帳檔):
        return 0
    界 = time.time() - 天 * 86400
    n = 0
    for 行 in open(帳檔, encoding='utf-8'):
        try:
            r = json.loads(行)
        except ValueError:
            continue
        if str(r.get('誰', '')).startswith(不算用量):
            continue
        if r.get('碼') == 碼 and str(r.get('版')) == str(版) and (r.get('t', 0) >= 界):
            n += 1
    return n

def 叫(碼, 輸入, 版=None, 誰='?', 詞表=None, 記帳=True):
    表 = 詞表 if 詞表 is not None else 讀詞表()
    if 碼 not in 表 or 碼.startswith('_'):
        return {'值': None, '版': None, '提醒': None, '回': '不懂', '因': f'沒有這個詞：{碼}'}
    各版 = 表[碼]['版']
    if 版 is None:
        版 = 表[碼]['現行']
    版 = str(版)
    if 版 not in 各版:
        return {'值': None, '版': 版, '提醒': None, '回': '不懂', '因': f'{碼} 沒有第 {版} 版，現有 {sorted(各版)}'}
    定 = 各版[版]
    if 定.get('狀態') == '已淘汰':
        return {'值': None, '版': 版, '提醒': None, '回': '不懂', '因': f"{碼} 第 {版} 版已淘汰，請改用第 {表[碼]['現行']} 版"}
    if 記帳:
        行 = json.dumps({'t': time.time(), '碼': 碼, '版': 版, '誰': 誰}, ensure_ascii=False)
        try:
            __import__('鎖追加_入口').追加(帳檔, 行)
        except ImportError:
            with open(帳檔, 'a', encoding='utf-8') as f:
                f.write(行 + '\n')
    提醒 = None
    if 版 != str(表[碼]['現行']):
        n = 近期次數(碼, 版)
        提醒 = f"你走的是 {碼} 第 {版} 版（舊版），現行是第 {表[碼]['現行']} 版。這版最近 {淘汰天數} 天被叫 {n} 次；太少人用就可能淘汰。" + (f"狀態：{定['狀態']}。" if 定.get('狀態') == '待淘汰' else '')
    try:
        if '定義' in 定:
            if not isinstance(輸入, dict):
                參 = 定.get('參', [])
                輸入 = dict(zip(參, 輸入 if isinstance(輸入, (list, tuple)) else [輸入]))
            值, 跡 = _行定義(碼, 定['定義'], 輸入, 表, 誰)
            return {'值': 值, '版': 版, '提醒': 提醒, '回': '答', '黑板': 跡}
        值 = _載(定['提供'])(輸入)
    except Exception as e:
        return {'值': None, '版': 版, '提醒': 提醒, '回': '疑', '因': f'提供者出錯：{e!r}'[:200]}
    return {'值': 值, '版': 版, '提醒': 提醒, '回': '答'}

def _層(表, 碼):
    d = 表.get(碼) or {}
    return tuple((int(x) for x in str(d.get('層', '1')).split('.')))

def _行定義(碼, 句們, 輸入, 表, 誰):
    結果, 跡 = ([], [])
    for i, 句 in enumerate(句們, 1):
        詞, *參 = 句
        值們 = []
        for p in 參:
            if isinstance(p, str) and p.startswith('#'):
                值們.append(結果[int(p[1:]) - 1])
            elif isinstance(p, str):
                值們.append(輸入[p])
            else:
                值們.append(p)
        r = 叫(詞, 值們 if len(值們) != 1 else 值們[0], 誰=f'{碼}的定義', 詞表=表, 記帳=False)
        if r['回'] != '答':
            raise RuntimeError(f"{碼} 第 {i} 步 {詞}：{r.get('因')}")
        結果.append(r['值'])
        跡.append(f"{碼}｜說｜第{i}步 {詞}｜{值們}→{r['值']}｜定義")
        跡.extend(r.get('黑板', []))
    return (結果[-1], 跡)

def 降解(碼, 懂到層, 詞表=None):
    表 = 詞表 if 詞表 is not None else 讀詞表()
    限 = tuple((int(x) for x in str(懂到層).split('.')))
    if _層(表, 碼) <= 限:
        return [碼]
    d = 表.get(碼)
    if not d:
        return None
    定 = d['版'][str(d['現行'])]
    if '定義' not in 定:
        return None
    out = []
    for 句 in 定['定義']:
        sub = 降解(句[0], 懂到層, 表)
        if sub is None:
            return None
        out.append(f"{句[0]}({', '.join(map(str, 句[1:]))})" + ('' if sub == [句[0]] else ' ＝ ' + '；'.join(sub)))
    return out

def _號(表, 碼):
    d = 表.get(碼) or {}
    return d.get('號')

def 握手(甲, 乙, 對照=None):
    if 甲['編號版'] == 乙['編號版']:
        return {'回': '答', '編號版': 甲['編號版'], '共同到': min(甲['到'], 乙['到'])}
    新, 舊 = (甲, 乙) if 甲['編號版'] > 乙['編號版'] else (乙, 甲)
    表 = (對照 or {}).get((舊['編號版'], 新['編號版']))
    if not 表:
        return {'回': '不懂', '因': f"編號版 {舊['編號版']}→{新['編號版']} 沒有對照卡，請舊版那方先升級或補對照"}
    共同 = {新號 for 舊號, 新號 in 表.items() if 舊號 <= 舊['到'] and 新號 <= 新['到']}
    return {'回': '答', '編號版': 新['編號版'], '共同詞': sorted(共同)}

def _會(n, 到):
    if n is None:
        return False
    return n <= 到 if isinstance(到, int) else n in set(到)

def 展到(碼, 輸入, 到, 詞表=None):
    表 = 詞表 if 詞表 is not None else 讀詞表()
    步驟 = []

    def 展(c, 值們):
        n = _號(表, c)
        if _會(n, 到):
            步驟.append([c] + list(值們))
            return f'#{len(步驟)}'
        定 = 表[c]['版'][str(表[c]['現行'])]
        if '定義' not in 定:
            raise ValueError(f'{c}（{n} 號）超出對方程度 {到}，又沒有定義可以展開')
        參 = 定.get('參') or []
        綁 = dict(zip(參, 值們)) if 參 else 值們[0] if 值們 and isinstance(值們[0], dict) else {}
        局 = []
        for 句 in 定['定義']:
            實 = []
            for p in 句[1:]:
                if isinstance(p, str) and p.startswith('#'):
                    實.append(局[int(p[1:]) - 1])
                elif isinstance(p, str):
                    實.append(綁[p])
                else:
                    實.append(p)
            局.append(展(句[0], 實))
        return 局[-1]
    展(碼, [輸入])
    return 步驟

def 照步驟做(步驟, 到, 詞表=None):
    表 = 詞表 if 詞表 is not None else 讀詞表()
    結果 = []
    for 詞, *參 in 步驟:
        n = _號(表, 詞)
        if not _會(n, 到):
            return {'回': '不懂', '因': f'{詞}（{n} 號）超出我學到的 {到} 號'}
        值們 = [結果[int(p[1:]) - 1] if isinstance(p, str) and p.startswith('#') else p for p in 參]
        r = 叫(詞, 值們 if len(值們) != 1 else 值們[0], 誰='照步驟', 詞表=表, 記帳=False)
        if r['回'] != '答':
            return {'回': r['回'], '因': r.get('因')}
        結果.append(r['值'])
    return {'回': '答', '值': 結果[-1]}

def 比賽(碼, 版=None, 詞表=None, 次=3):
    表 = 詞表 if 詞表 is not None else 讀詞表()
    d = 表[碼]
    版 = str(版 or d['現行'])
    定 = d['版'][版]
    候選 = [定.get('提供')] + list(定.get('候選提供', []))
    候選 = [c for c in 候選 if c]
    例 = 定.get('例', [])
    結果 = []
    for c in 候選:
        try:
            f = _載(c)
        except Exception as e:
            結果.append({'提供': c, '全對': False, '因': f'載不進來：{e!r}'[:120]})
            continue
        對 = 0
        t0 = time.perf_counter()
        for _ in range(次):
            for 入, 期 in 例:
                try:
                    值 = f(入)
                except Exception:
                    continue
                if isinstance(期, dict) and isinstance(值, dict):
                    對 += all((str(值.get(k)) == str(v) for k, v in 期.items()))
                else:
                    對 += str(值) == str(期)
        秒 = (time.perf_counter() - t0) / max(1, 次 * len(例))
        結果.append({'提供': c, '全對': 對 == 次 * len(例), '對': 對 // max(1, 次), '例': len(例), '每次毫秒': round(秒 * 1000, 3)})
    合格 = sorted([r for r in 結果 if r['全對']], key=lambda r: r['每次毫秒'])
    return {'詞': 碼, '版': 版, '結果': 結果, '建議現行': 合格[0]['提供'] if 合格 else None}

def 查層(詞表=None):
    表 = 詞表 if 詞表 is not None else 讀詞表()
    壞 = []
    for 碼, d in 表.items():
        if 碼.startswith('_') or not isinstance(d, dict):
            continue
        for 版, 定 in d['版'].items():
            for 句 in 定.get('定義', []):
                if 句[0] not in 表:
                    壞.append((碼, 版, f'用了沒登記的詞 {句[0]}'))
                elif _層(表, 句[0]) >= _層(表, 碼):
                    壞.append((碼, 版, f"{句[0]}（層 {表[句[0]].get('層', '1')}）不比 {碼}（層 {d.get('層', '1')}）低"))
    return 壞

def 淘汰檢查(天=淘汰天數, 寫回=False):
    表 = 讀詞表()
    清單 = []
    for 碼, d in 表.items():
        if 碼.startswith('_') or not isinstance(d, dict):
            continue
        for 版, 定 in d['版'].items():
            if 版 == str(d['現行']) or 定.get('狀態') == '已淘汰':
                continue
            n = 近期次數(碼, 版, 天)
            if n == 0:
                清單.append((碼, 版))
                if 寫回:
                    定['狀態'] = '待淘汰'
    if 寫回 and 清單:
        json.dump(表, open(詞表檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 清單

def 驗例(詞表=None):
    表 = 詞表 if 詞表 is not None else 讀詞表()
    壞 = []
    n = 0
    for 碼, d in 表.items():
        if 碼.startswith('_') or not isinstance(d, dict):
            continue
        for 版, 定 in d['版'].items():
            if 定.get('狀態') == '已淘汰':
                continue
            for 入, 期 in 定.get('例', []):
                n += 1
                r = 叫(碼, 入, 版=版, 誰='驗例', 詞表=表, 記帳=False)
                值 = r['值']
                if isinstance(期, dict) and isinstance(值, dict):
                    ok = all((str(值.get(k)) == str(v) for k, v in 期.items()))
                else:

                    def _平(x):
                        try:
                            return json.loads(json.dumps(x, ensure_ascii=False, default=str))
                        except (TypeError, ValueError):
                            return str(x)
                    ok = _平(值) == _平(期) or str(值) == str(期)
                if not ok:
                    壞.append((碼, 版, 入 if len(str(入)) < 60 else str(入)[:60] + '…', 期, r.get('因') or 值))
    return (n, 壞)

def _自檢():
    假 = {'測.加一': {'現行': '2', '版': {'1': {'提供': '本檔:_舊加一', '狀態': '舊版'}, '2': {'提供': '本檔:_新加一', '狀態': '現行'}, '0': {'提供': '本檔:_舊加一', '狀態': '已淘汰'}}}}
    a = 叫('測.加一', 3, 誰='自檢', 詞表=假, 記帳=False)
    b = 叫('測.加一', 3, 版=1, 誰='自檢', 詞表=假, 記帳=False)
    c = 叫('測.加一', 3, 版=0, 誰='自檢', 詞表=假, 記帳=False)
    d = 叫('測.沒這詞', 3, 誰='自檢', 詞表=假, 記帳=False)
    assert a['值'] == 4 and a['提醒'] is None, a
    assert b['值'] == 4 and b['提醒'] and ('舊版' in b['提醒']), b
    assert c['回'] == '不懂' and '已淘汰' in c['因'], c
    assert d['回'] == '不懂', d
    print('自檢過：', b['提醒'])

def _舊加一(x):
    return x + 1

def _新加一(x):
    return int(x) + 1
if __name__ == '__main__':
    _自檢()
    if len(sys.argv) > 1 and sys.argv[1] == '淘汰檢查':
        print(淘汰檢查(寫回='--寫回' in sys.argv))
    if len(sys.argv) > 1 and sys.argv[1] == '整理':
        for r in 整理():
            print(r)
    if len(sys.argv) > 1 and sys.argv[1] == '驗例':
        n, 壞 = 驗例()
        print(f'例句 {n} 句，退化 {len(壞)} 句')
        for x in 壞:
            print('退化', x)
        sys.exit(1 if 壞 else 0)
