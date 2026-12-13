# -*- coding: utf-8 -*-
import collections, importlib.util, json, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
SRC = HERE.parent / 'v1' / '句到卡.jsonl'
V2 = MOD / '讀題整合研究' / 'A方向' / '閱讀測驗v2' / '樣本.json'
ZG = Path('__internal__/zerogpu.py')
SEED = 20261201
NUM = re.compile('(?<![\\w.,/$])\\$?(\\d+(?:,\\d{3})*(?:\\.\\d+)?)(?![\\d])')
CNUM = re.compile('(?<![\\w.,/])\\d+(?![\\w.,/])')
STOP = {'-', '?', 'money', 'total', 'time'}

def 數字們(s):
    return sorted((m.replace(',', '') for m in NUM.findall(s)))

def 中心詞(卡行):
    out = set()
    for ln in 卡行:
        for m in re.finditer('\\b[a-z_]+\\(([^,()]+),\\s*([^,()]+)', ln):
            for a in m.groups():
                a = a.strip().lower()
                if a in STOP or not re.search('[a-z]', a) or re.fullmatch('[\\d./]+', a):
                    continue
                w = a.split()[-1]
                out.add(w[:-1] if w.endswith('s') and len(w) > 3 else w)
    return out

def 驗說法(原, 新, 卡行):
    n = ' '.join(新.split())
    if not n or n.lower() == ' '.join(原.split()).lower():
        return '同原句或空'
    if 數字們(n) != 數字們(原):
        return '數字集合不同' if set(數字們(n)) <= set(數字們(原)) else '多出別的數字'
    low, o = (n.lower(), ' '.join(原.split()).lower())
    缺 = [w for w in 中心詞(卡行) if w in o and w not in low]
    if 缺:
        return '主人或物不見：' + ','.join(sorted(缺))
    return ''

def 換數字(r, rng):
    s = r['英文句']
    sn = re.findall('(?<![\\d.,/$])\\d+(?![\\d.,/%])', s.replace('$', ' '))
    cn = [x for ln in r['卡行'] for x in CNUM.findall(ln)]
    if not sn or len(set(sn)) != len(sn) or set(sn) != set(cn):
        return None
    mp = {}
    for x in sn:
        v = int(x)
        while True:
            y = str(max(2, v + rng.choice([-3, -2, -1, 1, 2, 3, 5, 7]) if v < 20 else int(v * rng.choice([0.5, 0.8, 1.25, 1.5, 2]))))
            if y != x and y not in sn and (y not in mp.values()):
                break
            v += 1
        mp[x] = y
    rep = lambda t, pat: re.sub(pat, lambda m: mp.get(m.group(0), m.group(0)), t)
    ns = rep(s, '(?<![\\d.,/])\\d+(?![\\d.,/%])')
    nc = [rep(ln, '(?<![\\w.,/])\\d+(?![\\w.,/])') for ln in r['卡行']]
    if sorted(set(re.findall('(?<![\\d.,/])\\d+(?![\\d.,/%])', ns.replace('$', ' ')))) != sorted(set((x for ln in nc for x in CNUM.findall(ln)))):
        return None
    return (ns, nc, mp)

def 提示(s):
    return 'Rewrite the sentence below in 2 different ways. Keep exactly the same meaning, the same people and things, and the same numbers written exactly as digits. Do not add any new number. Output only the 2 sentences, one per line, no numbering. /no_think\nSentence: ' + s

def 拆(out):
    if not out:
        return []
    out = re.sub('<think>.*?</think>', '', out, flags=re.S)
    L = [re.sub('^\\s*(?:\\d+[.)]|[-*•])\\s*', '', x).strip().strip('"') for x in out.splitlines()]
    return [x for x in L if x and (not x.lower().startswith(('here', 'sentence')))][:2]

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 700
    rows = [json.loads(x) for x in SRC.read_text(encoding='utf-8').splitlines() if x.strip()]
    樣 = json.loads(V2.read_text(encoding='utf-8'))['rows']
    v2題 = {p['題'] for p in 樣}
    v2句 = {' '.join(p['原句'].split()).lower() for p in 樣}
    pk = [r for r in rows if r['寫法'].startswith('正版卡') and r['切'] == 'train' and (r['題號'] not in v2題) and (' '.join(r['英文句'].split()).lower() not in v2句) and re.search('\\d', r['英文句'])]
    rng = random.Random(SEED)
    rng.shuffle(pk)
    out, 丟, 例 = ([], collections.Counter(), collections.defaultdict(list))
    for r in pk:
        z = 換數字(r, rng)
        if z is None:
            丟['換數字：句卡數字對不上'] += 1
            if len(例['換數字：句卡數字對不上']) < 2:
                例['換數字：句卡數字對不上'].append({'題號': r['題號'], '句': r['英文句'], '卡': r['卡行']})
            continue
        ns, nc, mp = z
        out.append({'題號': r['題號'], '句號': r['句號'], '種類': '換數字', '原句': r['英文句'], '英文句': ns, '卡行': nc, '切': 'train', '驗收': '程式代換：句與卡整數一一對上、同步換', '代換': mp})
    sel = pk[:n]
    zg = importlib.util.spec_from_file_location('zerogpu', ZG)
    m = importlib.util.module_from_spec(zg)
    zg.loader.exec_module(m)
    try:
        outs, skipped = m.ask_batch([提示(' '.join(r['英文句'].split())) for r in sel], max_new_tokens=160)
    except RuntimeError as e:
        print('ZeroGPU：', e)
        outs, skipped = ([None] * len(sel), {})
    for i, (r, o) in enumerate(zip(sel, outs)):
        if o is None:
            丟['換說法：沒送出或失敗' + ('（隱私篩）' if i in skipped else '')] += 1
            continue
        for k in 拆(o):
            why = 驗說法(r['英文句'], k, r['卡行'])
            if why:
                key = '換說法：' + why.split('：')[0]
                丟[key] += 1
                if len(例[key]) < 2:
                    例[key].append({'題號': r['題號'], '原句': r['英文句'], '新句': k, '卡': r['卡行'], '原因': why})
                continue
            out.append({'題號': r['題號'], '句號': r['句號'], '種類': '換說法', '原句': r['英文句'], '英文句': ' '.join(k.split()), '卡行': r['卡行'], '切': 'train', '驗收': '程式：數字集合同原句、無外來數、卡上主人／物中心詞都在、異於原句', '產生': 'ZeroGPU Qwen3-8B'})
    assert all((o['切'] == 'train' and o['題號'] not in v2題 for o in out))
    (HERE / '句到卡_換說法.jsonl').write_text(''.join((json.dumps(o, ensure_ascii=False) + '\n' for o in out)), encoding='utf-8')
    摘 = {'候選句': len(pk), '送模型句': len(sel), '收': collections.Counter((o['種類'] for o in out)), '丟': dict(丟), '丟例': 例}
    (HERE / '摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in 摘.items() if k != '丟例'}, ensure_ascii=False))
if __name__ == '__main__':
    main()
