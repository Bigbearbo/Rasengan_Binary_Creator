# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
d = json.load(open(G + '/分層/result_正版卡全部_方言_只問未知.json', encoding='utf-8'))
欄 = [k for k in d['結果'] if '另報' not in k][-1]
逐 = d['結果'][欄]['逐題（不含批次2）']
未 = ('?', '？')
加減 = {'加', '減'}
乘除 = {'乘', '除'}

def 讀(行):
    body = re.sub('\\s*"(.+)"\\s*#\\d+\\s*$', '', str(行)).split(' "')[0].strip()
    body = re.sub('\\s*#\\s*\\S+\\s*$', '', body).strip().rstrip('.').strip()
    try:
        s, rest = J._expr(J._en_to_zh_punct(body), True)
        return s if isinstance(s, dict) and (not rest.strip()) else None
    except Exception:
        return None

def 是數(y):
    return isinstance(y, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', y.strip()) is not None

def 名(q):
    return tuple((y.strip().lower() for y in q if isinstance(y, str) and (not 是數(y)) and (y not in 未) and (y.strip() not in ('-', '—', ''))))

def 是葉(z):
    return isinstance(z, dict) and any((y in 未 for y in z.get('參數', []) if isinstance(y, str))) and (not any((isinstance(y, (dict, list)) for y in z.get('參數', []))))

def 走(z, 運, 葉, 字數, 深=0):
    if isinstance(z, dict):
        if 是葉(z):
            葉.append(z)
            return
        運.append((z['概念'], 深))
        for y in z.get('參數', []):
            走(y, 運, 葉, 字數, 深 + 1)
    elif isinstance(z, list):
        for y in z:
            走(y, 運, 葉, 字數, 深)
    elif 是數(z):
        字數.append(z)

def 形(式):
    運, 葉, 字數 = ([], [], [])
    走(式, 運, 葉, 字數)
    種 = [c for c, _ in 運]
    S = set(種)
    if not 運:
        類 = '0 所求就是卡上某一行（算法寫在中間量行裡）'
    elif S & {'解', '方程', 'solve', 'eq', '等於'} or any((c in ('solve', 'eq') for c in 種)):
        類 = '6 要解方程'
    elif S - 加減 - 乘除:
        類 = '5 有特殊運算（取整、最大最小、餘數、平均、百分比…）'
    elif S <= 乘除:
        類 = '1 只有乘除（單位一路接下去）'
    elif S <= 加減:
        類 = '2 只有加減（同一種東西的幾筆）'
    else:
        外 = min(運, key=lambda t: t[1])[0]
        類 = '3 先乘除、最後加減（幾筆小計加起來或相減）' if 外 in 加減 else '4 先加減、最後乘除（先合計或求差，再乘或除）'
    return (類, len(運), 葉, 字數)
from fractions import Fraction as F

def J_葉數(z):
    if isinstance(z, dict):
        for y in z.get('參數', []):
            yield from J_葉數(y)
    elif isinstance(z, list):
        for y in z:
            yield from J_葉數(y)
    elif 是數(z):
        yield z

def J_全字(z):
    if isinstance(z, dict):
        for y in z.get('參數', []):
            yield from J_全字(y)
    elif isinstance(z, list):
        for y in z:
            yield from J_全字(y)
    elif isinstance(z, str):
        yield z
統 = collections.defaultdict(collections.Counter)
例 = collections.defaultdict(list)
拒因 = collections.Counter()
特 = collections.Counter()
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    批 = int(re.search('批次(\\d+)', f).group(1))
    if 批 < 16:
        continue
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        if k not in 逐:
            continue
        行 = [(str(y), 讀(y)) for y in x['卡']]
        參 = next((s for raw, s in 行 if s and raw.lstrip().startswith('參考算法')), None)
        問 = next((s for raw, s in 行 if s and s['概念'] == '問題'), None)
        if not 參 or not 問 or (not 參['參數']) or (not isinstance(問['參數'][0], dict)):
            統['（讀不了）']['張'] += 1
            continue
        事 = [s for raw, s in 行 if s and s['概念'] != '問題' and (not raw.lstrip().startswith('參考算法'))]
        判 = 逐[k]['判']
        類, 步, 葉, 字數 = 形(參['參數'][0])

        def 記(軸, 值):
            統[軸, 值]['張'] += 1
            統[軸, 值][判] += 1
            if 批 <= 24 and 判 == '拒' and (len(例[軸, 值]) < 5):
                例[軸, 值].append(k)
        記('一、要哪一種組式', 類)
        記('二、算式有幾步運算', '0 步' if 步 == 0 else '1 步' if 步 == 1 else '2 步' if 步 == 2 else '3 步' if 步 == 3 else '4 步以上')
        z = 問['參數'][0]
        zn = 名(z.get('參數', []))
        認得 = z['概念'] in J.PARAMS
        同 = [s for s in 事 if s['概念'] == z['概念'] and 名(s['參數'])[:2] == zn[:2]]
        同物 = [s for s in 事 if len(zn) > 1 and zn[1] in 名(s['參數'])]
        記('三、所求寫的是什麼', '認得的謂詞（have／rate／price…）' if 認得 else '寫手自己取的動詞（spend／need／earn…）')
        記('四、所求的名字卡上有沒有', '1 有同謂詞同主人同東西的行' if 同 else '2 沒有同名的行，但東西（單位）在別行出現過' if 同物 else '3 東西（單位）整張卡都沒出現過')
        中 = sum((1 for s in 事 if any((isinstance(y, (dict, list)) for y in s['參數']))))
        記('五、卡上有沒有中間量行（值是式子的行）', '有' if 中 else '沒有，全是直接給數')

        def 值(v):
            v = v.strip().lstrip('$-').replace(',', '')
            try:
                return F(v[:-1]) / 100 if v.endswith('%') else F(v)
            except Exception:
                return None
        卡數 = {值(y) for s in 事 for y in J_葉數(s)}
        缺 = [v for v in 字數 if 值(v) not in 卡數 and 值(v) not in (1, 100)]
        記('六、算式裡有沒有卡上事實行沒有的數（1 和 100 不算）', '有（遮住算法後這個數就不見了）' if 缺 else '沒有')
        記('八、一步的題再細分', '（不是一步）' if 步 != 1 else '一步｜' + ('所求有同名的行' if 同 else '所求沒有同名的行') + '｜' + ('有缺數' if 缺 else '數都在卡上'))
        記('七、事實行有幾個數', (lambda n: '1～2 個' if n <= 2 else '3 個' if n == 3 else '4 個' if n == 4 else '5 個以上')(sum((1 for s in 事 for y in s['參數'] if 是數(y)))))
        zq = z.get('參數', [])
        位 = next((i for i, y in enumerate(zq) if y in 未), None)
        標 = [str(y).strip().lower() for y in zq[位 + 1:] if str(y).strip() not in ('-', '—', '')] if 位 is not None else []
        事標 = {str(y).strip().lower() for s2 in 事 for y in J_全字(s2)}
        時點字 = {'left', 'remaining', 'now', 'after', 'end', 'start', 'before', 'at first', 'initially', 'originally', 'total', 'in total', 'altogether', 'all', 'each', '現在', '起'}
        記('九、所求的標籤', '沒有標籤' if not 標 else '標籤是時點或總共（left、total、before…）' if all((t in 時點字 for t in 標)) else '標籤卡上別行也有' if all((t in 事標 for t in 標)) else '標籤只出現在所求（three days、both、per week…）')
        if 判 == '拒':
            拒因[re.sub('[：:（(].*', '', str(逐[k]['拒因']))[:14]] += 1
出 = {}
for (軸, 值), c in sorted((kv for kv in 統.items() if isinstance(kv[0], tuple)), key=lambda t: (t[0][0], t[0][1])):
    出.setdefault(軸, {})[值] = {'張': c['張'], '對': c['對'], '錯': c['錯'], '拒': c['拒'], '對率': round(c['對'] / c['張'], 3), '拒答例（批次 24 以前）': 例[軸, 值]}
for 軸, v in 出.items():
    print(軸)
    for 值, c in v.items():
        print(f"   {值}：{c['張']} 張｜對 {c['對']}（{c['對率']:.0%}）、錯 {c['錯']}、拒 {c['拒']}")
print('拒因（整條鏈最後留下的理由，前 12）：', 拒因.most_common(12))
json.dump({'欄': 欄, '各軸': 出, '拒因': 拒因.most_common(30)}, open(os.path.join(這, 'result_差在哪_新卡.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
