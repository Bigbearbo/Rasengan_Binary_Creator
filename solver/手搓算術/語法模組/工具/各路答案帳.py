# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import os
import re
import sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
語法 = os.path.dirname(HERE)

def 同值(a, b) -> bool:
    if '&' in str(b):
        return any((同值(a, x) for x in str(b).split('&')))
    try:
        return Fraction(str(a).replace(',', '').replace('$', '')) == Fraction(str(b).replace(',', '').replace('$', ''))
    except (ValueError, ZeroDivisionError):

        def 正(x):
            字們 = re.sub('[^\\w\\s]', ' ', str(x).lower()).split()
            return ' '.join((t[:-1] if len(t) > 3 and t.endswith('s') else t for t in 字們 if t not in ('a', 'an', 'the')))
        return 正(a) == 正(b)

def 路的答(v: dict):
    if v.get('答') not in (None, ''):
        return (str(v['答']), '答')
    if v.get('通報答') not in (None, ''):
        return (str(v['通報答']), '通報')
    return (None, '拒')

def 讀標檔(f) -> dict:
    out = {}
    for l in open(f, encoding='utf-8-sig'):
        if l.strip():
            d = json.loads(l)
            k = d.get('id') or d.get('題號')
            if d.get('該拒答'):
                out[k] = '該拒答'
            elif d.get('答') not in (None, ''):
                out[k] = d['答']
    return out

def 讀(檔們, 標表=None):
    列 = []
    for f in 檔們:
        來源 = os.path.splitext(os.path.basename(f))[0]
        for l in open(f, encoding='utf-8-sig'):
            if l.strip():
                d = json.loads(l)
                d['_來源'] = 來源
                if d.get('標') in (None, '') and 標表 and (d.get('號') in 標表):
                    d['標'] = 標表[d['號']]
                    if d['標'] != '該拒答' and d.get('答') is not None and (d.get('欄') == '主'):
                        d['判'] = '對' if 同值(d['答'], d['標']) else '錯'
                列.append(d)
    return 列
分類說明 = {'A 主錯→他路數值正解': '主答錯（或拒）、某路答對數值 → 換那路答會對；吸附提前的證據只看這欄的吸附', 'B 主亂答→他路正確拒答／讓位': '標答＝該拒，主答卻答了數、某路拒／讓位 → 不是吸附提前的證據（讓位本來就在後面）', 'C 主對→他路會改錯': '主答對、某路答了不同的數 → 把那路搬前面會改錯（風險）', '主對·他路無衝突': '主答對，其他路沒答錯', '通報答對但沒進主欄': '答案算對了，只是沒升到主欄（判分算拒）→ 看升主欄的條件', '主亂答·各路也答': '標答＝該拒，主答和有答的路都答了數', '主錯·各路都錯或拒': '沒人會 → 補讀法', '主拒·各路都錯': '主答拒、有路答了但都錯', '主拒·各路都拒': '沒人讀得懂', '不計（沒標答／爭議／多所求）': '沒有可比的標答'}

def 算(列):
    路計 = collections.defaultdict(collections.Counter)
    題們 = []
    分讓位的路 = {名 for d in 列 for 名, v in (d.get('各路') or {}).items() if v.get('判') == '讓位'}
    for d in 列:
        標 = d.get('標')
        該拒 = 標 in ('拒', '該拒答')
        if 標 in (None, '', 'None', '爭議') or '、' in str(標):
            題們.append({'號': d.get('號'), '來源': d['_來源'], '標答': 標, '主答': d.get('答'), '主路': d.get('主路') or d.get('路'), '主判': None, '各路': {}, '分類': '不計（沒標答／爭議／多所求）', '有各路': bool(d.get('各路'))})
            continue
        主答 = d.get('答')
        if 該拒:
            主判 = '對' if 主答 in (None, '') else '錯'
        else:
            主判 = d.get('判') if d.get('判') in ('對', '錯', '拒') else '拒' if 主答 in (None, '') else '對' if 同值(主答, 標) else '錯'
        各 = {}
        for 名, v in (d.get('各路') or {}).items():
            答, 種 = 路的答(v)
            if 該拒:
                判 = '對' if 答 is None else '錯'
            else:
                判 = '拒' if 答 is None else '對' if 同值(答, 標) else '錯'
            各[名] = {'答': 答, '種': 種, '判': 判, '拒因': v.get('拒因', '')}
            路計[名][判] += 1
            if 答 is None:
                拒種 = '關' if v.get('判') == '關' else '讓位' if v.get('判') == '讓位' or (v.get('判') is None and (not v.get('拒因'))) else '定拒' if 名 in 分讓位的路 else '未分'
                各[名]['拒種'] = 拒種
                路計[名]['拒·' + 拒種] += 1
            if 種 == '通報':
                路計[名]['通報'] += 1
        對路 = [n for n, x in 各.items() if x['判'] == '對']
        有答 = [n for n, x in 各.items() if x['答'] is not None]
        if 該拒:
            if 主判 == '對':
                類 = 'C 主對→他路會改錯' if 有答 else '主對·他路無衝突'
            else:
                類 = 'B 主亂答→他路正確拒答／讓位' if 對路 else '主亂答·各路也答'
        elif 主判 == '對':
            類 = 'C 主對→他路會改錯' if any((x['判'] == '錯' for x in 各.values())) else '主對·他路無衝突'
        elif 主判 == '拒' and d.get('欄') == '通報' and (主答 is not None) and 同值(主答, 標):
            類 = '通報答對但沒進主欄'
        elif 對路:
            類 = 'A 主錯→他路數值正解'
        elif 主判 == '錯':
            類 = '主錯·各路都錯或拒'
        elif 有答:
            類 = '主拒·各路都錯'
        else:
            類 = '主拒·各路都拒'
        題們.append({'號': d.get('號'), '來源': d['_來源'], '標答': 標, '主答': 主答, '主路': d.get('主路') or d.get('路'), '主判': 主判, '各路': 各, '分類': 類, '有各路': bool(各), '對路': 對路})
    return (路計, 題們)

def 寫md(路計, 題們, 名, 檔們) -> str:
    分 = collections.Counter((t['分類'] for t in 題們))
    無 = sum((1 for t in 題們 if not t['有各路']))
    L = [f'# 各路答案帳：{名}', '', f"來源：{'、'.join((os.path.basename(f) for f in 檔們))}；總題數 {len(題們)}（其中不計 {分.get('不計（沒標答／爭議／多所求）', 0)}；舊結果檔沒有各路紀錄 {無} 題）。", '。只讀紀錄、不改判答。', '', '## 每一路自己的對／錯／拒', '', '對／錯／拒＝跟標答比（該拒的題：沒答＝對）；沒答再分 讓位（這路不接、交給別路）／明確判定應拒（定拒）／未分（這路的拒不分讓位或定拒，多半是讀不出）／關（這路沒開），四欄加起來＝這路沒答的題數。', '', '| 路 | 答了 | 對 | 錯 | 拒 | 沒答·讓位 | 沒答·明確判定應拒 | 沒答·未分 | 沒答·關 | 其中只有通報答 | 答了的對率 |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for n, c in sorted(路計.items(), key=lambda kv: -kv[1]['對']):
        答了 = c['對'] + c['錯']
        率 = f"{100 * c['對'] / 答了:.0f}%" if 答了 else '—'
        L.append(f"| {n} | {答了} | {c['對']} | {c['錯']} | {c['拒']} | {c['拒·讓位']} | {c['拒·定拒']} | {c['拒·未分']} | {c['拒·關']} | {c['通報']} | {率} |")
    L += ['', f'## 主答分類（加總 {sum(分.values())}＝總題數 {len(題們)}）', '', '| 分類 | 題數 | 意思 |', '|---|---|---|']
    for k in 分類說明:
        L.append(f'| {k} | {分.get(k, 0)} | {分類說明[k]} |')
    for k, v in 分.items():
        if k not in 分類說明:
            L.append(f'| {k} | {v} | （未定義分類，請補） |')
    吸A = sum((1 for t in 題們 if t['分類'].startswith('A ') and '吸附底層' in t.get('對路', ())))
    吸C = sum((1 for t in 題們 if t['分類'].startswith('C ') and t['各路'].get('吸附底層', {}).get('判') == '錯'))
    L += ['', f'吸附提前的證據（只看 A 欄裡吸附答對的）：{吸A} 題；吸附提前的風險（C 欄裡吸附答錯的）：{吸C} 題；B 欄的吸附讓位不算證據。']

    def 列題(類, 上限=40):
        ts = [t for t in 題們 if t['分類'] == 類]
        if not ts:
            return
        L.extend(['', f'## {類}（{len(ts)} 題）', ''])
        for t in ts[:上限]:
            各 = '；'.join((f"{n} {(x['答'] if x['答'] is not None else '拒')}{('（通報）' if x['種'] == '通報' else '')}{('✓' if x['判'] == '對' else '')}" for n, x in t['各路'].items()))
            L.append(f"- {t['來源']} {t['號']}：標答 {t['標答']}｜主答 {(t['主答'] if t['主答'] is not None else '拒')}（{t['主路'] or '—'}）｜各路：{各}")
    for 類 in ('A 主錯→他路數值正解', 'B 主亂答→他路正確拒答／讓位', 'C 主對→他路會改錯', '通報答對但沒進主欄', '主錯·各路都錯或拒'):
        列題(類)
    L.extend(['', '## 各路答錯的題（這路答 x、標答 y、主答採誰）', ''])
    for n in sorted(路計):
        錯們 = [t for t in 題們 if t['各路'].get(n, {}).get('判') == '錯']
        if not 錯們:
            continue
        L.append(f'### {n}（錯 {len(錯們)}）')
        for t in 錯們[:30]:
            L.append(f"- {t['來源']} {t['號']}：這路答 {t['各路'][n]['答']}、標答 {t['標答']}、主答 {(t['主答'] if t['主答'] is not None else '拒')}（{t['主路'] or '—'}，{t['主判']}）")
    return '\n'.join(L) + '\n'

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return
    帶值 = ('--名', '--出夾', '--標檔')
    檔們 = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in 帶值)]
    名 = a[a.index('--名') + 1] if '--名' in a else os.path.splitext(os.path.basename(檔們[0]))[0]
    夾 = a[a.index('--出夾') + 1] if '--出夾' in a else os.path.join(語法, '分層', '吸附驗收')
    標表 = {}
    for i, x in enumerate(a):
        if x == '--標檔':
            標表.update(讀標檔(a[i + 1]))
    列 = 讀(檔們, 標表)
    路計, 題們 = 算(列)
    md = os.path.join(夾, f'各路答案帳_{名}.md')
    open(md, 'w', encoding='utf-8').write(寫md(路計, 題們, 名, 檔們))
    with open(os.path.join(夾, f'各路答案帳_{名}.jsonl'), 'w', encoding='utf-8') as f:
        for t in 題們:
            f.write(json.dumps(t, ensure_ascii=False) + '\n')
    分 = collections.Counter((t['分類'] for t in 題們))
    輸入數 = len(列)
    print(f'{名}：{len(題們)} 題｜' + '、'.join((f'{k} {v}' for k, v in 分.most_common())))
    print(f'  核對：分類加總 {sum(分.values())}、輸入題數 {輸入數}' + ('' if sum(分.values()) == 輸入數 else '\u3000⚠ 對不上'))
    for n, c in sorted(路計.items(), key=lambda kv: -kv[1]['對']):
        print(f"  {n}：對 {c['對']} 錯 {c['錯']} 拒 {c['拒']}｜沒答：讓位 {c['拒·讓位']}、明確判定應拒 {c['拒·定拒']}、未分 {c['拒·未分']}、關 {c['拒·關']}")
    print('→', md)
if __name__ == '__main__':
    main(sys.argv[1:])
