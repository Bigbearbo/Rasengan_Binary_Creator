# -*- coding: utf-8 -*-
import json, random, re, sys, time
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 上限測 as U
import 程式出題 as G
from 取題 import 是保留
快取 = HERE / '快取_出題.jsonl'
字 = 'ABCD'

def _快():
    d = U._快()
    if 快取.exists():
        for l in 快取.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                d[x['鍵']] = x
    return d

def _記(模型, p, 回, 實際=None):
    with 快取.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'鍵': U._鍵(模型, p), '模型': 模型, '實際模型': 實際 or 模型, '回': 回, '時間': time.strftime('%m-%d %H:%M:%S')}, ensure_ascii=False) + '\n')

def 手題(名):
    if 名 == '格50':
        return {t['id']: t for t in U.題們()}
    out = {}
    手檔 = HERE / (名 + '_手.json')
    手們 = json.loads(手檔.read_text(encoding='utf-8'))['手'] if 手檔.exists() else {}
    for g in G.載格(名):
        h = g.get('手') or 手們.get(g['id'])
        if h is None:
            continue
        out[g['id']] = {'id': g['id'], '題': g['題'], '句號': g['句號'], '類': g.get('類', g['槽類']), '空句': h['空句'], '選': h['選']}
    return out

def 程式選項(q):
    o = list(range(len(q['選'])))
    random.Random(q['id'] + '程').shuffle(o)
    return [q['選'][i] for i in o]

def 程式提示(q):
    head = f'''Read the problem. Do not solve it. Answer one reading question about it.\n\n{U.題面(q['題'])}\n\nQuestion: In S{q['句號']}, fill the blank so the short sentence says what S{q['句號']} says:\n"{q['空句']}"\n'''
    if q['形'] == '選':
        opts = [o['文'] for o in 程式選項(q)] + ['Other (none of these)']
        return head + ''.join((f'{字[i]}) {o}\n' for i, o in enumerate(opts))) + 'Reply with one letter only.'
    return head + 'Reply with only the words that go in the blank.'

def 對正(g, o, 全部):
    正 = g['正']
    if '值' in 正:
        if o.get('值') is None or (F(o['值']) != F(str(正['值'])) and (not (寬 and abs(F(o['值'])) == abs(F(str(正['值'])))))):
            return False
        同值 = [x for x in 全部 if x.get('值') is not None and F(x['值']) == F(str(正['值']))]
        if len(同值) > 1 and '代' in 正:
            return bool(re.search(正['代'], G.norm(o['代'])))
        return True
    if 寬 and (寬配(正['代'], o['代']) or (正['代'].startswith('\\b') and 寬配(正['代'], o['文']))):
        return True
    return bool(re.search(正['代'], G.norm(o['代'])) or (正['代'].startswith('\\b') and re.search(正['代'], G.norm(o['文']))))
寬 = False

def 寬配(pat, text):
    inner = pat[2:-2] if pat.startswith('\\b') and pat.endswith('\\b') else None
    t = ' '.join((G.單(w) for w in re.findall('[a-z0-9%/.]+', G.norm(text).lower())))
    if inner is None:
        return bool(re.search(pat, t))
    inner = ' '.join((G.單(w) if re.fullmatch('[a-z]+', w) else w for w in inner.replace('\\ ', ' ').split(' ')))
    return bool(re.search('(?<![a-z0-9])' + re.sub('\\\\?\\s', '\\\\s', inner) + '(?![a-z0-9])', t))
照抄字 = re.compile('\\b(them|it|those|these|that|this|they|the remaining|the rest|previous|that amount|their|his|her)\\b', re.I)

def 判程式(g, q, 回):
    if 回 is None:
        return ('沒跑', None)
    a = 回.strip()
    if not a:
        return ('空', None)
    if q['形'] == '選':
        m = re.match('^\\W*([A-D])\\b', a) or re.search('\\b([A-D])\\)', a) or re.search('(?:answer|Answer)\\W*([A-D])\\b', a)
        if not m:
            return ('答非所問', None)
        k = 字.index(m.group(1))
        opts = 程式選項(q)
        if k >= len(opts):
            return ('選其他', None)
        return ('對' if 對正(g, opts[k], q['選']) else '錯', opts[k]['文'])
    low = a.lower()
    if '值' in g['正']:
        ns = re.findall('\\d+(?:\\.\\d+)?(?:/\\d+)?', low.replace(',', ''))
        ok = any((F(n) == F(str(g['正']['值'])) for n in ns))
    else:
        ok = 寬配(g['正']['代'], low) if 寬 else bool(re.search(g['正']['代'].replace('^', '\\b').replace('$', '\\b'), low))
    if not ok and 照抄字.search(low):
        return ('照抄', None)
    return ('對' if ok else '錯', None)

def 判手(t, 形, 回, 名):
    if 名 == '格50':
        j = U.判一(t, 形, 回)
    else:
        if 回 is None:
            return '沒跑'
        a = 回.strip()
        if not a:
            return '空'
        m = re.match('^\\W*([A-D])\\b', a) or re.search('\\b([A-D])\\)', a) or re.search('(?:answer|Answer)\\W*([A-D])\\b', a)
        if not m:
            return '答非所問'
        k = 字.index(m.group(1))
        if k == len(t['選']):
            return '選其他'
        j = '對' if k == U.選項(t)[1] else '錯'
    return j

def 工作(名):
    gs = G.載格(名)
    hs = 手題(名)
    out = []
    for i, g in enumerate(gs):
        assert not 是保留(g['題']), g['題']
        m = U.NIM們[i % 3]
        q = G.出(g)
        out.append((g, q, hs.get(g['id']), m))
    return out

def 跑(名):
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    d = _快()
    待 = []
    for g, q, t, m in 工作(名):
        if q['選'] or q['形'] == '填':
            待.append((m, 程式提示(q), g['id'] + ' 程'))
        if t:
            待.append((m, U.提示(t, '選'), g['id'] + ' 手'))
    random.Random(1203).shuffle(待)
    n = 0
    for m, p, tag in 待:
        if U._鍵(m, p) in d:
            continue
        ok, p2, why = U.PRIV.check(p)
        if not ok:
            print('隱私篩擋', tag, why)
            continue
        o, used = (None, m)
        for 次 in range(4):
            mm = m if 次 < 3 else U.NIM們[(U.NIM們.index(m) + 1) % 3]
            try:
                time.sleep(random.uniform(2.0, 4.0))
                o = U._淨(pool.ask('nvidia', p2, model=mm, max_tokens=300, timeout=120, no_think=True))
                used = mm
                break
            except Exception as e:
                print('  重試', mm, type(e).__name__, str(e)[:80], flush=True)
                time.sleep(random.uniform(10, 30))
        if o is not None:
            _記(m, p, o, used)
            d[U._鍵(m, p)] = {'回': o}
            n += 1
        if n and n % 10 == 0:
            print(名, n, flush=True)
    print(名, '送完', n)

def 判(名, 寫=True):
    d = _快()
    rows = []
    表 = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    含 = []
    for g, q, t, m in 工作(名):
        p程 = 程式提示(q)
        x = d.get(U._鍵(m, p程))
        回程 = x['回'] if x else None
        j程, 選文 = 判程式(g, q, 回程)
        y = d.get(U._鍵(m, U.提示(t, '選'))) if t else None
        回手 = y['回'] if y else None
        j手 = 判手(t, '選', 回手, 名) if t else '沒跑'
        t = t or {}
        有正 = any((對正(g, o, q['選']) for o in q['選']))
        含.append(有正)
        類 = t.get('類', '?')
        for 臂, j in (('程式', j程), ('手出', j手)):
            if j == '沒跑':
                continue
            for k in (類, '全部'):
                表[臂][k][j] += 1
        rows.append({'id': g['id'], '類': 類, '模型': m, '角色': q['角色'], '形': q['形'], '程式空句': q['空句'], '程式選項': [o['文'] for o in 程式選項(q)], '選項試算': [str(o['試']) for o in 程式選項(q)], '刪掉': [o['文'] for o in q['刪']], '含正解': 有正, '程式判': j程, '程式選': 選文, '程式回': 回程, '手空句': t.get('空句'), '手選項': U.選項(t)[0] if t else None, '手判': j手, '手回': 回手})
    摘 = {}
    for 臂, by in 表.items():
        摘[臂] = {}
        for k, c in sorted(by.items()):
            n = sum(c.values())
            摘[臂][k] = {'題數': n, '對率': round(c['對'] / max(1, n), 3), **dict(c)}
    指 = {'含正解率': round(sum(含) / max(1, len(含)), 3), '格數': len(含), '確認題（只剩 1 個候選）': sum((1 for r in rows if len(r['程式選項']) == 1 and r['形'] == '選')), '填空題': sum((1 for r in rows if r['形'] == '填')), '試算刪掉的候選': sum((len(r['刪掉']) for r in rows)), '沒試算的選項（卡上算不了）': sum((1 for r in rows for s in r['選項試算'] if s in ('算不了', '沒卡行', '不能代')))}
    if 寫:
        (HERE / f'result_出題_{名}.json').write_text(json.dumps({'摘要': 摘, '指標': 指, '逐格': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    for 臂, by in 摘.items():
        print('==', 臂)
        for k, c in by.items():
            print(f"  {k:4s} {c.get('對', 0)}/{c['題數']} ({c['對率']:.0%})", {kk: v for kk, v in c.items() if kk not in ('題數', '對率', '對')})
    print('指標', 指)
    for r in rows:
        if r['程式判'] != '對' or r['手判'] != '對':
            print(f"  {r['id']} 程={r['程式判']} 手={r['手判']} 含正={r['含正解']} | {r['程式空句']} {r['程式選項']} → {r['程式回']!r}")
    return (摘, 指)
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else '判'
    名 = sys.argv[2] if len(sys.argv) > 2 else '格50'
    if cmd == '印':
        only = set(sys.argv[3:])
        for g, q, t, m in 工作(名):
            if not only or g['id'] in only:
                print(m, '\n' + 程式提示(q), '\n-----')
    elif cmd in ('含', '含寬'):
        寬 = cmd == '含寬'
        k = 0
        for g, q, t, m in 工作(名):
            ok = any((對正(g, o, q['選']) for o in q['選']))
            k += ok
            print(g['id'], ok, q['空句'], [o['文'] for o in q['選']])
        print('含正解', k, '/', len(工作(名)), '寬判' if 寬 else '嚴判')
    elif cmd == '判寬':
        寬 = True
        判(名, 寫=False)
    else:
        {'跑': 跑, '判': 判}[cmd](名)
