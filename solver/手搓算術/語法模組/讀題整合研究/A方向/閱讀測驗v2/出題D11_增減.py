# -*- coding: utf-8 -*-
import hashlib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv, sys.argv = (sys.argv, sys.argv[:1])
import 出題D2_疑句 as M
sys.argv = _argv
V, AQ, Qw, zerogpu, O = (M.V, M.AQ, M.Qw, M.zerogpu, M.O)
X = AQ.X
v = AQ.版們['v7']
UL = M.UL
OUT = HERE / 'result_D11.json'
舊問 = v['變問']
新問 = 'After the part about "{N} {物}" in this sentence, does the number of {物} that {主} has go up, go down, or stay the same? Answer up, down, or same.'

def 目():
    return json.loads((HERE / '盲測句集D11.json').read_text(encoding='utf-8'))['rows']
_狀態詞 = ('left', 'remaining', 'remain', 'remains', 'leftover', 'leftovers')

def 物取(p):
    句 = p['原句']
    for x in X.抽數(句):
        if x['字'].strip() == p['數']:
            字 = [w for w in x['物'].split() if w.lower() not in _狀態詞]
            return ' '.join(字)
    raise ValueError(f"句中找不到數字 {p['數']}：{句}")

def 狀態句(p):
    句 = p['原句']
    for x in X.抽數(句):
        if x['字'].strip() == p['數']:
            if any((w.lower() in _狀態詞 for w in x['物'].split())):
                return True
    return bool(re.search('\\b' + re.escape(p['數']) + "(?:\\s+[\\w'-]+){0,2}?\\s+(?:left|remaining|remain|remains|leftover|leftovers)\\b", 句, re.I))

def 提示(p, 版):
    N, 物, 主 = (p['數'], 物取(p), p['主'])
    題 = (舊問 if 版 == '舊' else 新問).format(N=N, 物=物, 主=主)
    上文 = ' '.join(p['全句'][:p['句號']])
    return f'''{v['頭']}\n\nPassage: {上文}\n\nSentence: "{p['原句']}"\n\nQuestion: {題}\n{v['尾']}'''

def 清(t):
    t = re.sub('<think>.*?</think>', '', t or '', flags=re.S).strip()
    t = re.sub('^(answer\\s*:)\\s*', '', t, flags=re.I).strip().split('\n')[0].strip(' ."\'*').lower()
    return t

def 判減(a, 版):
    return a.startswith('yes') if 版 == '舊' else a.startswith('down')

def 答(p, 版, 臂):
    if 臂 == '神諭':
        減 = p['標答'] == '減'
        return ('yes' if 減 else 'no') if 版 == '舊' else 'down' if 減 else 'same'
    if 臂 == '全否':
        return 'no' if 版 == '舊' else 'same'
    if 版 == '新' and 狀態句(p):
        return 'same'
    return 清(M.問一(提示(p, 版), 'qwen' if 臂 == 'qwen' else UL))

def 存(臂, d):
    V._存(HERE / f'讀出_D11_{臂}.json', d)

def 跑(臂):
    rows = 目()
    for 輪 in range(1, 11):
        Qw.待.clear()
        d = {}
        for i, p in enumerate(rows):
            for 版 in ('舊', '新'):
                try:
                    a = 答(p, 版, 臂)
                except AQ.待答:
                    continue
                except O.額度用完 as e:
                    print('額度用完：', e)
                    存(臂, d)
                    return
                d[f'{i}|{版}'] = {'答': a, '減': 判減(a, 版)}
        print(f'  {臂} 第 {輪} 輪：答完 {len(d)}／{len(rows) * 2}，新題 {len(Qw.待)}', flush=True)
        存(臂, d)
        if 臂 != 'qwen' or not Qw.待:
            break
        try:
            outs, _sk = zerogpu.ask_batch(list(Qw.待), max_new_tokens=Qw.設定['max_new_tokens'])
        except RuntimeError as e:
            print('  ZeroGPU 停：', e, flush=True)
            break
        with Qw.CACHE.open('a', encoding='utf-8') as f:
            for p_, o in zip(Qw.待, outs):
                if o is None:
                    continue
                列 = {'指紋': Qw.指紋(p_), '家': 'zerogpu', '模型': Qw.模型, '提示雜湊': hashlib.sha256(p_.encode()).hexdigest()[:16], '設定': Qw.設定, '版': 'D11增減', '回': o}
                Qw.快[列['指紋']] = 列
                f.write(json.dumps(列, ensure_ascii=False) + '\n')
        print(f'  ZeroGPU 今天 {zerogpu._today_used()}', flush=True)

def 量(臂, rows):
    f = HERE / f'讀出_D11_{臂}.json'
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding='utf-8'))
    out = {}
    for 版 in ('舊', '新'):
        中 = 減數 = 誤 = 非數 = 缺 = 0
        for i, p in enumerate(rows):
            r = d.get(f'{i}|{版}')
            if r is None:
                缺 += 1
                continue
            if p['標答'] == '減':
                減數 += 1
                中 += r['減']
            else:
                非數 += 1
                誤 += r['減']
        out[版] = {'減句數': 減數, '命中': 中, '命中率': round(中 / 減數, 3) if 減數 else None, '非減句數': 非數, '誤觸發': 誤, '誤觸發率': round(誤 / 非數, 3) if 非數 else None, '缺': 缺}
    return (out, d)

def 判():
    rows = 目()
    res, 例 = ({}, [])
    for 臂 in ('qwen', 'ultra', '全否', '神諭'):
        q = 量(臂, rows)
        if q is None:
            continue
        res[臂] = q[0]
        d = q[1]
        for i, p in enumerate(rows):
            舊, 新 = (d.get(f'{i}|舊'), d.get(f'{i}|新'))
            if 舊 and 新 and (舊['減'] != 新['減']) and (len(例) < 60):
                例.append({'臂': 臂, '句': p['原句'], '主': p['主'], '數': p['數'], '標答': p['標答'], '舊答': 舊['答'], '新答': 新['答']})
    out = {'說明': 'D10（修物名去 left＋狀態句不問）：增減格問句舊（v7 變問 yes/no）vs 新（up/down/same 附主詞）；D11 新盲測 45 句＝減 29＋非減 16（含連字號英文數字）', '表': res, '兩版不同的句': 例}
    V._存(OUT, out)
    print(json.dumps(res, ensure_ascii=False, indent=1))

def 自檢():
    rows = 目()
    p = rows[0]
    print(提示(p, '新'))
    print('---')
    print(提示(p, '舊').split('Question:')[1])
    for 臂 in ('神諭', '全否'):
        d = {}
        for i, p in enumerate(rows):
            for 版 in ('舊', '新'):
                a = 答(p, 版, 臂)
                d[f'{i}|{版}'] = {'答': a, '減': 判減(a, 版)}
        存(臂, d)
        print(臂, json.dumps(量(臂, rows)[0], ensure_ascii=False))
    print('物取：', [(p['數'], 物取(p)) for p in rows[:12]])
if __name__ == '__main__':
    {'自檢': 自檢, '判': 判}.get(sys.argv[1], lambda: 跑(sys.argv[1]))()
