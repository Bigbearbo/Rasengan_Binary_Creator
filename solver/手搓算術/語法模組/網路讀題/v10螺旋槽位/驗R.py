# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 槽位 as S
案 = []
好 = ['rate(-, apple, 3, day, r1)', 'ask(have(p1, apple, ?, r1))']
壞 = ['ask(have(p1, apple, ?, r1))', 'rate(-, apple, 3, day, r1)']
案.append(('定義後引用', S.R合法(好)[0] is True))
ok, why = S.R合法(壞)
案.append((f'先引用後定義要擋（{why}）', ok is False))
案.append(('沒定義就引用要擋', S.R合法(['have(p1, apple, r2, end)'])[0] is False))
案.append(('重複定義要擋', S.R合法(['rate(-, o1, 3, day, r1)', 'rate(-, o2, 4, day, r1)'])[0] is False))
A = 'change(p1, apple, -3, after)'
B = 'have(p1, apple, 5, start)'
t1, t2 = (S.時間序([A, B]), S.時間序([B, A]))
案.append((f'互不依賴交換後時間序相同：{t1}', t1 == t2 == [B, A]))
案.append(('互不依賴交換後 R 規則照樣合法', S.R合法([A, B])[0] and S.R合法([B, A])[0]))
C = 'rate(-, apple, 3, day, r1)'
E = 'have(p1, apple, r1, end)'
案.append(('有依賴時交換要擋', S.R合法([C, E])[0] and (not S.R合法([E, C])[0])))
for 名, 過 in 案:
    print('過' if 過 else '不過', 名)
sys.exit(0 if all((x for _, x in 案)) else 1)
