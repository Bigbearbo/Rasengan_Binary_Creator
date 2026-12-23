# -*- coding: utf-8 -*-
from __future__ import annotations
import difflib
import re

def _句們(題: str) -> list[str]:
    import 句法解壓
    return 句法解壓.切句(題)

def _補們(題: str) -> tuple[str, list[str]]:
    import 一樣多幾倍
    import 分裝比例
    import 吸附_發生
    import 成組期間
    import 標準說法
    from 數量正規 import 正規
    行 = []

    def 記(名, 前, 後):
        if 後 == 前:
            return 後
        甲, 乙 = (_句們(前), _句們(後))
        for 標, a, b, c, d in difflib.SequenceMatcher(a=甲, b=乙, autojunk=False).get_opcodes():
            if 標 != 'equal':
                行.append(f"補（{名}）：{' '.join(甲[a:b])}  →  {' '.join(乙[c:d])}")
        return 後
    新, _, 因 = 正規(題)
    x = 記('數字', 題, 新)
    if 因:
        return (x, 行)
    x = 記('成組和期間', x, 成組期間.正規(x)[0])
    新, 因 = 吸附_發生.照問句(x)
    x = 記('有沒有發生', x, 新 if isinstance(新, str) else x)
    if 因:
        return (x, 行)
    x = 記('標準說法', x, 標準說法.照題(x))
    import 句法解壓
    x = 記('補完整', x, 句法解壓.補完整(x)[0])
    x = 記('一樣多／幾倍', x, 一樣多幾倍.照題(x))
    return (記('分裝／比例', x, 分裝比例.照題(x)), 行)

def _白話表(表: str) -> tuple[dict, list[str], str]:
    名, 值 = ({}, {})
    for m in re.finditer('(?m)^名 (\\S+) = ([^;\\n]+)', 表):
        名[m[1]] = m[2].strip()
    for m in re.finditer('(?m)^量 (\\S+) = (\\S+)', 表):
        值[m[1]] = m[2]

    def 名字(x):
        x = re.sub('@t\\d+$', '', x.strip())
        if '.' in x and x.split('.')[0] in 名:
            主, 物 = x.split('.', 1)
            return f'{名[主]} 的 {名.get(物, 物)}'
        if x in 值 and 值[x] != '?':
            return 值[x]
        return 名.get(x, x)
    依, 散 = ({}, [])
    for l in 表.splitlines():
        m = re.match('^t(\\d+) (量|移轉|率|比較|加總|取分)\\((.*)\\)\\s*(#.*)?$', l)
        if not m:
            continue
        種, 身, 註 = (m[2], m[3], m[4] or '')
        if 種 == '移轉':
            k = re.match('(\\S+) -> (\\S+), (\\S+), (\\S+)', 身)
            話 = 身 if not k else f'{名字(k[2])} 得到 {名字(k[4])} {名字(k[3])}' if k[1] == '外' else f'{名字(k[1])} 少了 {名字(k[4])} {名字(k[3])}' if k[2] == '外' else f'{名字(k[1])} 給 {名字(k[2])} {名字(k[4])} {名字(k[3])}'
        else:
            p = [x.strip() for x in re.split(',\\s*(?![^\\[]*\\])', 身)]
            if 種 == '量' and len(p) >= 3:
                if 值.get(p[2].strip()) == '?':
                    continue
                話 = f'{名字(p[0])} 有 {名字(p[2])} {名字(p[1])}'
            elif 種 == '率' and len(p) >= 4:
                話 = f'每 1 個（{名字(p[1])}）是 {名字(p[3])} {名字(p[2])}'
            elif 種 == '比較' and len(p) >= 4:
                k = p[3].split()
                if len(k) == 2 and 名字(k[1]) == '1' and (k[0] == '倍'):
                    continue
                話 = f'{名字(p[0])} ＝ {名字(p[1])} ' + (f'× {名字(k[1])}' if k[0] == '倍' else f'＋ {名字(k[-1])}')
            elif 種 == '加總' and len(p) >= 2:
                話 = f'{名字(p[0])} ＝ ' + ' ＋ '.join((名字(x) for x in re.findall('[^\\[\\],\\s]+', p[1])))
            else:
                話 = f'{種}({身})'
        n = re.search('句(\\d+)', 註)
        (依.setdefault(int(n[1]), []) if n else 散).append(話)
    問 = re.search('(?m)^問 (\\S+)', 表)
    return (依, 散, 名字(問[1]) if 問 else '')

def 寫(題: str):
    import 指揮前置
    import 每句出事實
    每句出事實._讀跡.clear()
    r = 指揮前置.事實表答(題)
    跡 = dict(每句出事實._讀跡)
    正, 行 = _補們(題)
    句們 = _句們(正)
    行 = [f'問：{句們[-1]}'] + 行
    誰 = 指揮前置.答者(r) if r.get('判') == '答' else ''
    依, 散, 所求 = _白話表(r.get('表') or '')
    照流程 = r.get('判') != '答' or '每句出事實' in str(r.get('來源') or '')
    if not 照流程:
        行.append(f"備援：{誰 or '?'}（{str(r.get('來源') or '')[:60]}）整題讀，沒有照指揮流程")
    for i, (句, 者, 試) in sorted(跡.items()) if 照流程 else []:
        if 者:
            讀成 = '；'.join(依.get(i) or []) or '讀懂'
            行.append(f'派：{句} → {者}｜{讀成}')
        else:
            行.append(f'派：{句} → 沒有人讀懂（問了 {len(試)} 個）')
    線們 = re.findall('(?m)^# (共用線·[^：\\n]+)：(.+)$', r.get('表') or '')
    if r.get('判') == '答':
        if 線們:
            行 += [f'接：{名}｜{話}' for 名, 話 in 線們]
        elif 散 or 所求 not in ('', '？'):
            行.append('組：' + '；'.join(散[:6]) + (f'（要的是 {所求}）' if 所求 not in ('', '？', '答') else ''))
        行.append(f"算：{r.get('答')} {r.get('單位') or ''}".rstrip())
    else:
        行.append(f"缺：{str(r.get('因') or '')[:120]} → 拒答")
    return (r, 行)
if __name__ == '__main__':
    import sys
    sys.path[:0] = ['.', '工具']
    for q in sys.argv[1:]:
        print('題：' + q)
        print('\n'.join(寫(q)[1]))
        print()
