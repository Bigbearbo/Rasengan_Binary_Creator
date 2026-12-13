# -*- coding: utf-8 -*-
import re, collections, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '縮句.py'))
縮, 分, 小塊, 界詞 = (g['縮'], g['分'], g['小塊'], g['界詞'])
c = collections.Counter()
主 = collections.Counter()
總 = 0
每句 = []
for s in 分:
    bs = 小塊(縮(s, 4))
    ks = []
    for b in bs:
        ws = b.split()
        頭 = ws[0] if ws[0] in 界詞 else '（主幹）'
        型 = ''.join(sorted({'P' if w in ('P', 'PX') else 'T' if w in ('T', 'N') else 'M' if w == 'M' else 'X' if w == 'X' else '' for w in ws if w in ('P', 'PX', 'T', 'N', 'M', 'X')}))
        k = 頭 + '＋' + (型 or '－')
        if 頭 == '（主幹）':
            動 = [w for w in ws if w.startswith('V:') or w in ('has', 'have', 'had', 'is', 'are', 'was', 'were')]
            主[動[0] if 動 else '其他動詞'] += 1
        c[k] += 1
        總 += 1
        ks.append(k)
    每句.append(ks)
序 = c.most_common()
print('小塊', 總, '｜照「開頭的詞＋裡面裝什麼」歸類：', len(c), '種')
for K in (20, 50, 100):
    有 = {k for k, _ in 序[:K]}
    print(f'  前{K}種蓋小塊 {sum((v for _, v in 序[:K])) / 總:.0%}｜每一塊都在裡面的分句 {sum((1 for ks in 每句 if all((k in 有 for k in ks)))) / len(每句):.0%}')
print('  最常見：', [f'{k} {v}' for k, v in 序[:24]])
print('主幹的動詞：', [(k, v) for k, v in 主.most_common(8)], '主幹總數', sum(主.values()))
