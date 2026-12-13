# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
數字詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
數字詞.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000, 'dozen': 12})

def 數值(t):
    t2 = t.lower().lstrip('$').rstrip('%').replace(',', '')
    if re.fullmatch('\\d+(?:\\.\\d+)?', t2):
        return t2.rstrip('0').rstrip('.') if '.' in t2 else t2
    return str(數字詞[t2]) if t2 in 數字詞 else None
問法 = {'主人': 'In this sentence, who or what does the number {n} belong to?', '東西': 'In this sentence, what is the number {n} counting?', '給誰': 'In this sentence, who receives the {n}?', '每什麼': 'In this sentence, the number {n} is per what (each what)?'}
出 = []
計 = collections.Counter()
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        for 行 in x['卡']:
            行 = str(行)
            m = re.search('"(.+)"\\s*#\\d+\\s*$', 行)
            if not m or 行.lstrip().startswith(('ask(', '參考算法', 'equation(')):
                continue
            句 = m.group(1)
            body = 行[:m.start()].strip().rstrip('.').strip()
            try:
                s, rest = J._expr(J._en_to_zh_punct(body), True)
            except Exception:
                continue
            if not isinstance(s, dict) or rest.strip():
                continue
            q = s['參數']
            if any((isinstance(y, (dict, list)) for y in q)):
                continue
            數們 = [y for y in q if isinstance(y, str) and re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?', y.strip())]
            名們 = [y for y in q if isinstance(y, str) and y not in 數們 and (y not in ('?', '？', '-', '—')) and (not re.fullmatch('[\\d./%]+', y))]
            if len(數們) != 1 or len(名們) < 2:
                continue
            v = 數們[0].lstrip('$').replace(',', '')
            v = v.rstrip('0').rstrip('.') if '.' in v else v
            ts = re.findall("\\$?\\d[\\d,]*(?:\\.\\d+)?%?|[A-Za-z][A-Za-z'\\-]*", 句)
            位 = [w for w in ts if 數值(w) == v]
            if len(位) != 1:
                continue
            謂 = J.EN.get(s['概念'], s['概念'])
            題 = []
            if 謂 in ('give', 'transfer') and len(名們) >= 3:
                題 = [('主人', 名們[0]), ('給誰', 名們[1]), ('東西', 名們[2])]
            elif s['概念'] == '單價':
                題 = [('東西', 名們[0])]
            elif s['概念'] == '速率' and len(名們) >= 3:
                題 = [('主人', 名們[0]), ('東西', 名們[1]), ('每什麼', 名們[2])]
            else:
                題 = [('主人', 名們[0]), ('東西', 名們[1])]
            for 型, 答 in 題:
                出.append({'題號': x['題號'], '句': 句, '數': 位[0], '型': 型, '問': 問法[型].format(n=位[0]), '答': 答, '卡行': body})
                計[型] += 1
open(os.path.join(這, '題庫.jsonl'), 'w', encoding='utf-8').write('\n'.join((json.dumps(o, ensure_ascii=False) for o in 出)) + '\n')
print('一共', len(出), '題，來自', len({o['題號'] for o in 出}), '道題目｜', dict(計))
for o in 出[:3] + 出[3000:3002]:
    print('  ', o['型'], '｜', o['問'], '｜答：', o['答'], '｜', o['句'][:80])
