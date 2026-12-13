# -*- coding: utf-8 -*-
import json
import re
from ..介面 import 候選, 積木, 證書, 不知道

class 多所求(積木):
    名 = '多所求'
    說明 = '2～4 個問題句：每次留一個各解一次，剛好一個具體算式解得出才答'
    擁有者 = 'Claude（#355 程式腦補缺線）'
    層 = 2
    舊開關 = '補缺_多所求_開'

    def 適用(self, 題, 基底):
        return 基底.get('status') != 'ok' and str(基底.get('拒答原因') or '').startswith('問題句不只一個')

    def 解(self, 題, 環境):
        S = 題.資訊句
        qs = [i for i, s in enumerate(S) if s.get('概念') == '問題']
        if len(qs) < 2 or len(qs) > 4:
            return 不知道('問題句數不在 2～4')
        oks, kinds, kept = ([], [], [])
        for keep in qs:
            sub = [s for i, s in enumerate(S) if i not in qs or i == keep]
            r = 環境.解(sub)
            if r['status'] == 'ok':
                oks.append(r)
                q = (S[keep].get('參數') or [None])[0]
                kinds.append(q.get('概念') if isinstance(q, dict) else '式')
                kept.append(keep)
        if len(oks) != 1 or kinds[0] not in ('加', '減', '乘', '除', '式'):
            return 不知道('不是『剛好一個具體算式解得出』')
        rest = [(S[i].get('參數') or [None])[0] for i in qs]
        if len({json.dumps(x, ensure_ascii=False, sort_keys=True, default=str) for x in rest}) != len(rest):
            return 不知道('問題句重複（讀題卡整份重複）')
        others = [x for x in rest if not (isinstance(x, list) or (isinstance(x, dict) and x.get('概念') in ('加', '減', '乘', '除')))]
        if len(others) != len(qs) - 1 or not all((isinstance(x, dict) and x.get('概念') == '擁有' for x in others)):
            return 不知道('其餘問題句不是單純擁有')
        if re.search('\\bpercent|%', ' '.join((s.get('原文') or '' for s in S)), re.I):
            return 不知道('題目有百分比')
        note = f'補缺_多所求：{len(qs)} 個問題句，{len(oks)} 個解得出且同值'
        r = dict(oks[0])
        r['註記'] = list(r.get('註記') or []) + [note]
        行 = sorted({s.get('句號') for i, s in enumerate(S) if (i not in qs or i == kept[0]) and isinstance(s.get('句號'), int)})
        return 候選(值=str(r['value']), 原始=r, 證書=證書(積木=self.名, 關係=f"多所求：{len(qs)} 個問題句只留第 {S[kept[0]].get('句號')} 句的算式（其餘是解不出的擁有）", 用了行=行, 式=r.get('prefix'), 註記=[note]))
積木們 = [多所求()]
