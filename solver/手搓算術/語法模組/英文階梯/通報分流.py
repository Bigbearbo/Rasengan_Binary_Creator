# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if str(HERE.parent) not in sys.path:
    sys.path.append(str(HERE.parent))
import 題文正規
import 外池

def _可看題():
    半題 = 外池.切半題()
    看 = [('開發', x[2], x[3], x[4]) for x in 半題 if x[0] == '開發'] + [('外池', pid, q, g) for _, pid, q, g in 外池.外池題()]
    驗 = [(x[3], x[4]) for x in 半題 if x[0] == '驗收']
    return (看, 驗)

def _報判(r, g):
    from fractions import Fraction
    try:
        return '對' if Fraction(r['通報答']) == Fraction(g) else '錯'
    except Exception:
        return '錯'

def 通報():
    看, 驗 = _可看題()
    out = []
    for (尺, pid, q, g), (j, r) in zip(看, 外池._跑([(q, g) for _, _, q, g in 看])):
        if r.get('通報答') is not None:
            out.append({'尺': 尺, '題號': pid, '判': _報判(r, g), '答': str(r['通報答']), '標答': str(g), '通報': r['通報'], '題': q, '過程': r.get('通報過程', [])})
    out.sort(key=lambda d: (d['判'] != '錯', d['尺'], d['題號']))
    with open(HERE / '通報_丟失.jsonl', 'w', encoding='utf-8') as f:
        for d in out:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    c = collections.Counter(((d['尺'], d['判']) for d in out))
    cv = collections.Counter((_報判(r, g) for (q, g), (j, r) in zip(驗, 外池._跑(驗)) if r.get('通報答') is not None))
    for 尺 in ('開發', '外池'):
        print(f"通報題 {尺}：答 {c[尺, '對'] + c[尺, '錯']}／對 {c[尺, '對']}／錯 {c[尺, '錯']}")
    print(f"通報題 驗收半（只計數）：答 {cv['對'] + cv['錯']}／對 {cv['對']}／錯 {cv['錯']}；清單 → 通報_丟失.jsonl")

def 分類(r):
    因 = r.get('拒因', '') or ''
    過 = r.get('過程', []) or []
    讀不出 = [x for x in 過 if re.match('【丟失】第 \\d+ 句讀不出', x)]
    if re.search('多解|翻來翻去|矛盾', 因):
        return ('複雜', '歧義：' + 因[:80])
    if len(讀不出) >= 2:
        return ('複雜', f'{len(讀不出)} 句讀不出（缺多個句型）')
    if '未知量不夠' in 因 or '欠定' in 因:
        return ('複雜', '欠定（缺資訊或要外部常識鏈）：' + 因[:80])
    if 因.startswith('例外'):
        return ('複雜', 因[:80])
    if len(讀不出) == 1:
        return ('簡單', '一句讀不出：' + 讀不出[0][4:100])
    if '問句' in 因 or '所求' in 因:
        return ('簡單', '問句形式：' + 因[:80])
    return ('簡單', 因[:80] or '不明')
_結構詞 = {'than', 'times', 'twice', 'half', 'double', 'triple', 'each', 'every', 'per', 'of', 'more', 'fewer', 'less', 'if', 'after', 'before', 'left', 'rest', 'remainder', 'percent', '%', 'total', 'altogether', 'average', 'some', 'all', 'many', 'much', 'how', 'long', 'far', 'old', 'when', 'while', 'and', 'then', 'now', 'was', 'will', 'would', 'could', 'can', 'need', 'costs', 'cost', 'for', 'to', 'from', 'in', 'at', 'by', 'as', 'the', 'number', 'what'}

def 族名(r, 理, q=''):
    m = re.search('讀不出（[^）]*）[^：]*：(.+)$', 理) or re.search('一句讀不出：.*?：(.+)$', 理)
    問 = '問句' in 理 and (not m)
    句 = m.group(1) if m else 題文正規.切句(q.strip(), '舊無問號')[-1] if 問 else ''
    骨, 動 = ([], None)
    import 英文讀解 as ER
    for i, t in enumerate(re.findall('\\$|%|\\d+(?:[./]\\d+)?|[A-Za-z]+', 句)):
        t2 = 'N' if re.match('[\\d$]', t) else t.lower()
        if t2 == 'N' or t2 in _結構詞:
            if not 骨 or 骨[-1] != t2:
                骨.append(t2)
        elif 動 is None and i > 0 and t.islower() and (len(t) > 2):
            try:
                L = ER._lem(t)
                if L != t or ER._詞性動(t):
                    動 = L
            except Exception:
                pass
    return ('問句｜' if 問 else '句｜') + ' '.join(骨) + (f'｜{動}' if 動 else '')

def 分流():
    看, 驗 = _可看題()
    簡, 複 = ([], [])
    for (尺, pid, q, g), (j, r) in zip(看, 外池._跑([(q, g) for _, _, q, g in 看])):
        if j != '拒':
            continue
        類, 理 = 分類(r)
        d = {'尺': 尺, '題號': pid, '類': 類, '理由': 理, '拒因': r.get('拒因', ''), '題': q}
        if 類 == '簡單':
            d['族'] = 族名(r, 理, q)
        (簡 if 類 == '簡單' else 複).append(d)
    族數 = collections.Counter((d['族'] for d in 簡))
    for d in 簡:
        d['同族題數'] = 族數[d['族']]
    簡.sort(key=lambda d: (-d['同族題數'], d['族'], d['尺'], d['題號']))
    for 名, L in (('拒答_簡單.jsonl', 簡), ('拒答_複雜.jsonl', 複)):
        with open(HERE / 名, 'w', encoding='utf-8') as f:
            for d in L:
                f.write(json.dumps(d, ensure_ascii=False) + '\n')
    cv = collections.Counter((分類(r)[0] for j, r in 外池._跑(驗) if j == '拒'))
    c = collections.Counter(((d['尺'], d['類']) for d in 簡 + 複))
    print('拒答分流：' + '；'.join((f"{尺} 簡單 {c[尺, '簡單']}／複雜 {c[尺, '複雜']}" for 尺 in ('開發', '外池'))) + f"；驗收半（只計數）簡單 {cv['簡單']}／複雜 {cv['複雜']}")
    print('簡單前 10 族（同族題數）：' + '；'.join((f'{k} ×{v}' for k, v in 族數.most_common(10))))
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if a and a[0] == '通報':
        通報()
    elif a and a[0] == '分流':
        分流()
    else:
        print(__doc__)
