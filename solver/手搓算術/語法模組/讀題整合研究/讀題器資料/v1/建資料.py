# -*- coding: utf-8 -*-
import collections, glob, hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / '讀題整合研究' / 'A方向' / '閱讀測驗v2'))
from 分層 import 方言 as D
from 分層 import 問句合計 as QH
from 資訊句 import 範圍守門 as G
卡 = ROOT / '正版卡'
統 = collections.Counter()

def 批號(f):
    m = re.search('批次(\\d+)_', Path(f).name)
    return int(m.group(1)) if m else None
禁 = set()
for f in glob.glob(str(卡 / '批次*_*.jsonl')):
    b = 批號(f)
    if b == 2 or (b is not None and 25 <= b <= 32):
        for l in open(f, encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                if x.get('題號'):
                    禁.add(x['題號'])

def 可收(pid, text=None):
    if pid in 禁:
        統['擋_保留批次'] += 1
        return False
    if not G.可用(pid, text):
        統['擋_範圍守門'] += 1
        return False
    return True
J = D._J()

def 可解析(raw):
    body = D._切(raw)[0]
    body = re.sub('(?<=[A-Za-z])\\[(\\d+)\\]', ' \\1', body)
    try:
        en = J._style_is_en(body)
        s, rest = J._expr(J._en_to_zh_punct(body) if en else body, en)
        return not rest.strip() and isinstance(s, dict)
    except Exception:
        return False

def 切(pid, 舊=None):
    if 舊:
        return 'dev' if 舊 in ('val', 'test') else 'train'
    return 'dev' if int(hashlib.sha256(pid.encode()).hexdigest(), 16) % 10 == 0 else 'train'
舊真 = json.load(open(ROOT / '網路讀題' / '真題配對.json', encoding='utf-8'))
舊切 = {pid: v.get('切') for pid, v in 舊真['題'].items()}
句卡 = {}
卡檔 = sorted(glob.glob(str(卡 / '批次*_寫手*.jsonl')), key=lambda f: (批號(f) or 0, f)) + [str(卡 / '正版卡_共用.jsonl')]
for f in 卡檔:
    b = 批號(f)
    if b == 2 or (b is not None and 25 <= b <= 32):
        continue
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        pid = x.get('題號')
        if not pid or not 可收(pid):
            continue
        組 = collections.OrderedDict()
        for raw in x.get('卡', []):
            if raw.startswith('參考算法'):
                continue
            body, 原文, 句號, 出處 = D._切(raw)
            if 出處 == '常識':
                統['b_常識行略'] += 1
                continue
            if not 原文:
                統['b_無原句略'] += 1
                continue
            if not 可解析(raw):
                統['b_卡行解析不了'] += 1
                continue
            組.setdefault((原文, 句號), []).append(body.strip())
        for (原文, 句號), 行 in 組.items():
            k = (pid, 原文)
            if k in 句卡:
                統['b_重複句略（先收者優先）'] += 1
                continue
            句卡[k] = {'題號': pid, '句號': 句號, '英文句': 原文, '卡行': 行, '來源': ['b正版卡:' + Path(f).stem], '寫法': '正版卡（README 11-30）', '可信度': 0.9, '讀對家': []}
import 閱讀測驗v2 as M
import 量_多家 as MD
樣 = M._讀(M.樣本檔, None)['rows']
全句 = {p['題']: p['全句'] for p in 樣}
d = M.全讀()
家們 = [MD.U, M.QWEN] + [n for n in ('nim/minimaxai/minimax-m3.1-flash', 'nim/z-ai/glm-5.3-flash') if d.get(f'a|{n}')]
A = {家: {k: v for k, v in d.get(f'a|{家}', {}).items() if v.get('回')} for 家 in 家們}
for p in 樣:
    pid = p['題']
    if not 可收(pid):
        continue
    對 = []
    for 家 in 家們:
        if pid not in A[家]:
            continue
        pl = MD.行們(A[家], p, 全句, True)
        if M.Q.判句(pl, p['卡行']) == '一致':
            對.append(家.split('/')[-1])
    if not 對:
        continue
    統['a_有家讀對句'] += 1
    k = (pid, p['原句'])
    if k in 句卡:
        句卡[k]['讀對家'] = 對
        句卡[k]['來源'].append('a閱讀測驗v2')
        句卡[k]['可信度'] = 0.95
    else:
        行 = []
        for raw in eval(p['卡行']) if isinstance(p['卡行'], str) else p['卡行']:
            if 可解析(raw):
                行.append(D._切(raw)[0].strip())
        if 行:
            句卡[k] = {'題號': pid, '句號': p['句號'], '英文句': p['原句'], '卡行': 行, '來源': ['a閱讀測驗v2'], '寫法': '正版卡（README 11-30）', '可信度': 0.95, '讀對家': 對}
舊收 = []
for x in 舊真['配對']:
    pid = x['pid']
    if not 可收(pid):
        continue
    if (pid, x['in'].split('>>')[-1].strip()) in 句卡:
        統['e_與正版卡同句略'] += 1
        continue
    行 = [s.strip() for s in x['out'].split(' ; ') if s.strip()]
    好 = [s for s in 行 if 可解析(s)]
    if len(好) != len(行):
        統['e_卡行解析不了略'] += 1
        continue
    上, _, 句 = x['in'].rpartition('>>')
    舊收.append({'題號': pid, '句號': x.get('n'), '英文句': 句.strip(), '上文': 上.strip() or None, '卡行': 好, '來源': ['e真題配對:' + 舊真['題'].get(pid, {}).get('源', '?')], '寫法': 'v7 資訊句（舊，程式腦判對）', '可信度': 0.8, '讀對家': []})
全 = list(句卡.values()) + 舊收
for r in 全:
    r['切'] = 切(r['題號'], 舊切.get(r['題號']))
with open(HERE / '句到卡.jsonl', 'w', encoding='utf-8', newline='\n') as fo:
    for r in 全:
        fo.write(json.dumps(r, ensure_ascii=False) + '\n')
形 = []
見 = set()
for l in open(ROOT / '補積木小助手' / '變形問句' / '候選.jsonl', encoding='utf-8'):
    if not l.strip():
        continue
    x = json.loads(l)
    pid = x['題號']
    if x.get('判') != '收' or not 可收(pid):
        統['c_非收略'] += 1
        continue
    原 = list(QH.問句形狀(x['原句']))
    改 = list(QH.問句形狀(x['改寫']))
    同義 = x.get('類型') == '同義'
    if 同義 and 原 != 改 or (not 同義 and 原 == 改):
        統['c_新形狀不符預期略'] += 1
        continue
    for 句, 標, 類 in ((x['原句'], 原, '原句'), (x['改寫'], 改, x.get('類型'))):
        if (pid, 句) in 見:
            continue
        見.add((pid, 句))
        形.append({'題號': pid, '問句': 句, '形狀': 標, '類型': 類, '來源': 'c變形問句工廠', '切': 切(pid, 舊切.get(pid))})
with open(HERE / '問句到形狀.jsonl', 'w', encoding='utf-8', newline='\n') as fo:
    for r in 形:
        fo.write(json.dumps(r, ensure_ascii=False) + '\n')
片 = []
for f in sorted(glob.glob(str(ROOT / '補積木小助手' / '逐題診斷' / '診斷*.jsonl'))):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        pid = x['題號']
        if x.get('太特定') or not x.get('句型觸發') or (not 可收(pid)):
            統['d_略'] += 1
            continue
        片.append({'題號': pid, '片語': x['句型觸發'], '類': x.get('類'), '零件鍵': x.get('零件鍵'), '通用零件': x.get('通用零件'), '來源': 'd逐題診斷', '切': 切(pid, 舊切.get(pid))})
with open(HERE / '片語到零件.jsonl', 'w', encoding='utf-8', newline='\n') as fo:
    for r in 片:
        fo.write(json.dumps(r, ensure_ascii=False) + '\n')
題切 = collections.defaultdict(set)
for r in 全 + 形 + 片:
    題切[r['題號']].add(r['切'])
跨 = [p for p, s in 題切.items() if len(s) > 1]
assert not 跨, f'同一題跨切：{跨[:5]}'
來源計 = collections.Counter((s.split(':')[0] for r in 全 for s in r['來源']))
摘 = {'句到卡': len(全), '句到卡_切': dict(collections.Counter((r['切'] for r in 全))), '句到卡_來源': dict(來源計), '句到卡_題數': len({r['題號'] for r in 全}), '有讀對家的句': sum((1 for r in 全 if r['讀對家'])), '問句到形狀': len(形), '問句到形狀_切': dict(collections.Counter((r['切'] for r in 形))), '片語到零件': len(片), '片語到零件_切': dict(collections.Counter((r['切'] for r in 片))), '略與擋': dict(統), '禁區題號數（批次2、25～32）': len(禁)}
(HERE / '摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
print(json.dumps(摘, ensure_ascii=False, indent=1))
