# -*- coding: utf-8 -*-
import collections
import json
import math
import os
import re
import sys
這 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(這))
門檻 = 0.6

def 骨架(q: str) -> collections.Counter:
    import 詞形
    import 數詞
    import 描述入口
    數字 = 數詞.整數詞(百=False, 打=False)
    天 = {d for 排 in 描述入口.字表()['先後的日子'] for d in 排}
    字 = []
    for i, m in enumerate(re.finditer('[A-Za-z]+|\\d[\\d,./]*', q)):
        w = m[0]
        前 = q[:m.start()].rstrip()
        if w[0].isdigit() or w.lower() in 數字:
            字.append('#')
        elif w[0].isupper() and (前 and 前[-1] not in '.?!' or (not 詞形.幹(w.lower()) and (not 詞形.查動詞(w.lower())) and re.search(f'[a-z,] {w}\\\\b', q))):
            字.append('@')
        elif (v := 詞形.查動詞(w.lower())):
            字.append(v['原形'])
        elif w.lower() in ('a', 'an', 'the', 'is', 'are', 'was', 'were', 'of', 'to'):
            continue
        else:
            幹 = 詞形.幹(w.lower())
            字.append(f'~{幹}' if 幹 and w.lower() not in 天 else w.lower())
    return collections.Counter(字) + collections.Counter((f'{a} {b}' for a, b in zip([_糊(w) for w in 字], [_糊(w) for w in 字[1:]]) if (a, b) != ('~', '~')))

def _糊(w: str) -> str:
    return '~' if w[0] == '~' else w

class 找類:

    def __init__(self, 檔=None):
        檔 = 檔 or os.path.join(os.path.dirname(這), '分層', '對抗尺_1218.jsonl')
        self.題 = [x for x in map(json.loads, open(檔, encoding='utf-8')) if x['題目'].isascii()]
        self.骨 = [骨架(x['題目']) for x in self.題]
        見 = collections.Counter((w for b in self.骨 for w in b))
        self.重 = lambda w: 0.0 if 見[w] >= len(self.骨) / 3 else math.log(len(self.骨) / (1 + 見[w])) * (0.35 if w[0] == '~' and ' ' not in w else 1.0)
        self.長 = [self._長(b) for b in self.骨]

    def _長(self, b):
        return math.sqrt(sum(((n * self.重(w)) ** 2 for w, n in b.items()))) or 1.0

    def 像(self, q, 幾=3):
        b = 骨架(q)
        長 = self._長(b)
        分 = sorted(((sum((n * c[w] * self.重(w) ** 2 for w, n in b.items() if w in c)) / 長 / L, i) for i, (c, L) in enumerate(zip(self.骨, self.長))), reverse=True)
        出, 見過 = ([], set())
        for s, i in 分:
            類 = self.題[i]['題號'].rsplit('-', 1)[0]
            if 類 not in 見過 and self.題[i]['題目'].strip() != q.strip():
                見過.add(類)
                出.append((round(s, 2), self.題[i]))
            if len(出) == 幾:
                return 出
        return 出

def 判(答, 標: str) -> str:
    return '拒' if 答 is None else '對' if str(答) in 標.split('&') else '錯'

def 報(檔: str) -> None:
    import 指揮
    from fractions import Fraction
    類們 = 找類()
    計 = collections.Counter()
    for b in re.split('\\n\\s*\\n', open(檔, encoding='utf-8').read().strip()):
        行 = b.split('\n')
        號, q = 行[0].split('. ', 1)
        m = re.search('-?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', 行[1])
        標 = str(Fraction(m[0].replace(',', ''))) if m else 行[1].split(':', 1)[1].strip()
        果 = 判(指揮.解一題(q).get('答'), 標)
        if 果 == '對':
            continue
        s, 舊 = 類們.像(q, 1)[0]
        if s < 門檻:
            計[f'{果}·沒修過的類'] += 1
            continue
        舊果 = 判(指揮.解一題(舊['題目']).get('答'), str(舊['標答']))
        斷 = {'對': '沒修完（舊題還對，換個說法就不行）', '錯': '被弄壞了（舊題也錯）', '拒': '只擋住，還沒教會（舊題也不答）'}[舊果]
        計[f'{果}·{斷[:4]}'] += 1
        print(f"{號} {果}｜{斷}｜像 {s}\n   新 {q[:150]}\n   舊 {舊['題號']} {舊['題目'][:150]}\n   修的人 {str(舊.get('來源', ''))[:60]}")
    print(dict(計))

def _自測() -> int:
    類們 = 找類()
    壞 = 0
    for q, 要 in (('A shop has 5 shelves. Each shelf has 9 toys. Two toys are removed from every shelf. How many toys remain?', 'from'), ('One third of the pupils in a class wear glasses. There are 8 pupils wearing glasses. How many pupils do not wear glasses?', 'do not wear')):
        s, 舊 = 類們.像(q, 1)[0]
        好 = s >= 門檻 and 要 in 舊['題目']
        壞 += not 好
        print('過' if 好 else '★敗', s, 舊['題號'], 舊['題目'][:90])
    print('敗', 壞)
    return 壞
if __name__ == '__main__':
    sys.exit(_自測()) if '--自測' in sys.argv else 報(sys.argv[1])
