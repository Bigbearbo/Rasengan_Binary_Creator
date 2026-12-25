# -*- coding: utf-8 -*-
import glob, os, re, sys, json
sys.stdout.reconfigure(encoding='utf-8')
M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '')

def 行(p):
    return [' '.join(l.split('  #')[0].split()) for l in open(p, encoding='utf-8', errors='replace')]
好 = lambda l: len(l) >= 25 and (not l.startswith(('#', 'import', 'from', '"""', 'r"""', 'return None')))
舊 = set()
for p in glob.glob(M + '*.py'):
    n = os.path.basename(p)
    if n.startswith('測試_') or n in ('描述入口.py', '走新入口.py', '擋下.py', '整題零件.py', '載入.py'):
        continue
    舊 |= {l for l in 行(p) if 好(l)}
總 = 同 = 支 = 0
列 = []
for p in glob.glob(M + '概念/*.py'):
    n = os.path.basename(p)
    if n.startswith('測試_'):
        continue
    L = [l for l in 行(p) if 好(l)]
    s = sum((l in 舊 for l in L))
    總 += len(L)
    同 += s
    支 += 1
    列.append((s, len(L), n))
print('新零件', 支, '支', 總, '行；跟舊程式一字不差', 同, f'{同 / 總:.1%}')
print(sorted(列, reverse=True)[:6])
頭 = [os.path.basename(p) for p in glob.glob(M + '概念/*.py') if not os.path.basename(p).startswith('測試_') and re.search('搬|舊', ''.join(open(p, encoding='utf-8').readlines()[:12]))]
print('檔頭提到 搬／舊 的', len(頭), 頭[:20])
