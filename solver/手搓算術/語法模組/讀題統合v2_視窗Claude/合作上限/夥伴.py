# -*- coding: utf-8 -*-
import re, copy

def 正(x):
    if isinstance(x, dict):
        return (x.get('概念'), tuple((正(q) for q in x.get('參數', []))))
    if isinstance(x, list):
        return tuple((正(q) for q in x))
    s = str(x).strip().lower().replace('_', ' ').lstrip('+')
    s = {'start': '起', 'now': '現在', '-': '—', '': '—', '?': '？'}.get(s, s)
    return s[:-1] if re.fullmatch('[a-z ]+s', s) and (not s.endswith('ss')) and (len(s) > 3) else s

class 假夥伴:

    def __init__(self, 正版卡, 題目=None):
        self.金 = [s for s in 正版卡 if s.get('概念') != '未讀']
        self.問 = [s for s in self.金 if s.get('概念') == '問題']
        self.題目 = 題目
        self.現卡 = None
        self.紀 = []

    def 金行(self, s):
        G = [g for g in self.金 if g.get('句號') == s.get('句號') and g.get('概念') == s.get('概念') and (len(g.get('參數', [])) >= 3)]
        if not G:
            return None
        return max(G, key=lambda g: sum((正(a) == 正(b) for a, b in zip(g['參數'], s.get('參數', [])))))

    def 句有用(self, n):
        return any((g.get('句號') == n and g.get('概念') != '問題' for g in self.金))

    def __call__(self, q):
        a = self.答(q)
        self.紀.append((q.get('種') or q.get('來源'), a))
        return a

    def 答(self, q):
        卡 = self.現卡 or []
        種 = str(q.get('種') or q.get('來源') or '').replace('雙卡:', '')
        選 = q.get('選項') or {}
        末 = list(選)[-1] if 選 else ''
        行 = [卡[k] for k in q.get('行', []) if k < len(卡)]
        if q.get('型') == '填':
            g = self.金行(行[0]) if 行 else None
            位 = (q.get('改法') or (None, None, None))[2]
            if g is None:
                return ''
            if 位 is None:
                if 種 == '方向':
                    return 'fewer' if str(g['參數'][2]).strip().startswith('-') or (isinstance(g['參數'][2], dict) and g['參數'][2].get('概念') == '負') else 'more'
                return f"It is about {g['參數'][0 if 種 == '誰' else 1]}."
            v = g['參數'][位] if 位 < len(g['參數']) else ''
            return str(v).lstrip('+-') if isinstance(v, str) else ''
        if 種 in ('用不用', '算不算'):
            return 'A' if self.句有用(q.get('句號')) else 'B'
        if 種 == '沒用到':
            if not self.句有用(q.get('句號')):
                return 'B'
            現問 = [s for s in 卡 if s.get('概念') == '問題']
            return 'A' if 現問 and self.問 and (正(現問[0]['參數']) != 正(self.問[0]['參數'])) else 'C'
        if 種 in ('問誰的', '所求') or (q.get('來源') == '追問' and any((v[1][0] == '改問' for v in 選.values()))):
            for k, (字, 改) in 選.items():
                node = 改[2]['參數'] if 改[0] == '換行' else [改[1]] if 改[0] == '改問' else ([s for s in 卡 if s.get('概念') == '問題'] or [{'參數': None}])[0]['參數'] if 改[0] == '不改' and k != 末 else None
                if node is not None and self.問 and (正(node) == 正(self.問[0]['參數'])):
                    return k
            return 末
        if 種 == '兩個數':
            for k, (字, 改) in 選.items():
                if 改[0] == '換行' and any((g.get('句號') == 改[2].get('句號') and g.get('概念') == 改[2].get('概念') and (正(g['參數'][:4]) == 正(改[2]['參數'][:4])) for g in self.金)):
                    return k
            return 末
        if 種 in ('誰', '物', '方向', '數', '時點') and 行:
            g = self.金行(行[0])
            if g is None:
                return 末
            for k, (字, 改) in 選.items():
                if 改[0] == '填':
                    位, v = (改[2], 改[3])
                elif 改[0] == '不改' and k != 末:
                    位 = next((x[1][2] for x in 選.values() if x[1][0] == '填'), None)
                    v = 行[0]['參數'][位] if 位 is not None else None
                else:
                    continue
                if 位 is not None and 位 < len(g['參數']) and (正(v) == 正(g['參數'][位])):
                    return k
            return 末
        if q.get('來源') == '確認':
            現問 = [s for s in 卡 if s.get('概念') == '問題']
            if 現問 and self.問 and (正(現問[0]['參數']) != 正(self.問[0]['參數'])):
                return 'B'
            return 'A' if self.全同(卡) else 'C'
        if q.get('來源') == '追問' and q.get('問', '').startswith(('Which of these', '哪一行')):
            for k, (字, 改) in 選.items():
                if 改[0] == '追問' and 改[1].get('行'):
                    s = 卡[改[1]['行'][0]]
                    g = self.金行(s)
                    if g is None or 正(g['參數'][:3]) != 正(s['參數'][:3]):
                        return k
            return 末
        if q.get('來源') == '追問' and 行:
            s, g = (行[0], self.金行(行[0]))
            字們 = {k: v[0] for k, v in 選.items()}
            找 = lambda *詞: next((k for k, t in 字們.items() if any((w in t for w in 詞))), 末)
            if g is None:
                return 找('should not be counted', '不該算')
            if 正(g['參數'][2]) != 正(s['參數'][2]):
                return 找('number', '數字')
            if 正(g['參數'][0]) != 正(s['參數'][0]):
                return 找('someone else', '不是這個人')
            if 正(g['參數'][1]) != 正(s['參數'][1]):
                return 找('different thing', '不是這種')
            return 找('it is right', '沒錯')
        return q.get('期望') or 'A'

    def 全同(self, 卡):
        活 = [s for s in 卡 if not s.get('略過') and s.get('概念') not in ('未讀', '問題')]
        return all((self.金行(s) is not None and 正(self.金行(s)['參數'][:3]) == 正(s['參數'][:3]) for s in 活 if len(s.get('參數', [])) >= 3))
