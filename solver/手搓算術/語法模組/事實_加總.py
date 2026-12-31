# -*- coding: utf-8 -*-
from 事實種類 import 一種, 分不清, 登記, 題目沒說

def 只差樣子(小: str, 大: str) -> bool:
    return 小.lower().endswith(' ' + 大.lower()) and ' of ' not in 小.lower()

@登記
class 加總(一種):
    名, 說有多少 = ('加總', True)

    def 帳格(self, 參):
        return [tuple(x.split('@')[0].split('.', 1)) for x in 參[1][1:] if '.' in x]

    def 定時刻(self, 參, t):
        return [參[0], ['部', *(x if isinstance(x, str) else f'{x[0]}.{x[1]}@t{t}' for x in 參[1][1:])], *參[2:]]

    def 旁邊的人(self, 參, 代):
        return next(([] if 代 == p else [p] for p, o in self.帳格(參) if 代 in (p, o)), None)

    def 補(self, 空, f, 看):
        if 空['缺'] == '人' and 空['原字'].split('@')[0].lower() == 'they' and (len((他們 := ({p for p, _ in self.帳格(f[3:])} - {空['代號']}))) == 1):
            from 事實種類 import 題目沒說
            另 = [h for h, x in 看.帳.提過.items() if x.類 == '人' and h not in 他們 and (h != 空['代號'])]
            return (另[0], '前面只說過這個人') if len(另) == 1 else (None, 題目沒說('they 是哪幾個人，沒說')) if 另 else None
        if 空['缺'] == '東西' and (not 空['原字']):
            人們 = {看.帳.填.get(p, p) for p, _ in self.帳格(f[3:])}
            樣 = {看.帳.填.get(o, o): 1 for g in 看.帳.事實 if g[1] != f[1] and g[0] == '量' for p, o in 看.帳格(g) if 看.帳.填.get(p, p) in 人們}
            return ('+'.join(樣), '沒說是哪一樣，前面說的幾樣都算') if len(樣) > 1 else None
        if 空['缺'] != '人' or 空['原字']:
            return None
        填 = 看.帳.填
        物們 = {填.get(o, o) for _, o in self.帳格(f[3:])}
        主們 = {(填.get(p, p), g[0]) for g in 看.帳.事實 if g[1] != f[1] for p, o in 看.帳格(g) if 填.get(o, o) in 物們 and 填.get(p, p) not in ('外', '那裡', 空['代號'])}
        if len(主們) == 1 and [*主們][0][1] == '比物':
            return ([*主們][0][0], '只說過這一處的這幾樣是幾比幾')
        return None if 主們 else ('那裡', '沒說在哪，記在那裡')

    def _拆成小樣(self, f, 看):
        格 = self.帳格(f[3:])
        人們, 物們 = ({p for p, _ in 格}, {o for _, o in 格})
        if len(人們) < 2 or len(物們) != 1 or '+' in (物 := [*物們][0]):
            return f
        有 = {看.帳.填.get(o, o): 1 for g in 看.帳.事實 if (g[0] == '量' or ['性質', '底數'] in [x[:2] for x in g if isinstance(x, list)]) and 'x' not in g for p, o in 看.帳格(g) if 看.帳.填.get(p, p) in 人們}
        小 = [o for o in 有 if o != 物 and o in 看.提過 and 看.算是(物, o)]
        return f if 物 in 有 or len(小) < 2 else [*f[:4], ['部', *(x.replace(f'.{物}@', f".{'+'.join(小)}@") for x in f[4][1:])], *f[5:]]

    def 變成(self, f, 看):
        f = self._拆成小樣(f, 看)
        if any(('+' in o for _, o in self.帳格(f[3:]))):
            f = [*f[:4], ['部', *(f"{x.partition('.')[0]}.{o}@{x.partition('@')[2]}" if '.' in x else x for x in f[4][1:] for o in x.partition('.')[2].partition('@')[0].split('+'))], *f[5:]]
        if not 看.同一種([o for _, o in self.帳格(f[3:])]):
            raise 分不清('單位不同，不能直接加：' + '、'.join(dict.fromkeys((看.叫(o) for _, o in self.帳格(f[3:])))))
        return super().變成(f, 看)

    def 整理(self, 事們, 要, 看):
        格們 = self.帳格(要[3:])
        帳 = {格 for g in 看.帳.事實 if g[1] != 要[1] for 格 in 看.帳格(看.換(g, 看.帳.填))}
        沒說的 = [(p, o) for p, o in 格們 if (p, o) not in 帳 and o in 看.提過 and (看.提過[o].類 != '錢') and any((q == p and 只差樣子(看.叫(o), 看.叫(x)) for q, x in 帳))]
        if not 沒說的 or not any((格 in 帳 for 格 in 格們)):
            return (事們, 要)
        return (事們, [*要[:4], ['部', *(x for x in 要[4][1:] if '.' not in x or tuple(x.split('@')[0].split('.', 1)) not in 沒說的)], *要[5:]])

    def 找(self, 要, 事們, 看):
        對 = []
        for 人, 物 in self.帳格(要[3:]):
            處們 = dict.fromkeys((p for f in 事們 for p, o in 看.帳格(f) if 人 == '外' and p != '外' and 看.同類(物, [o])))
            對 += [(p, 物) for p in 處們] or [(人, 物)]
        if (問天 := 看.哪天(要)):
            from 事實_量 import 各天各有, 另記
            分日 = [各天各有(人, 物, 看) for 人, 物 in 對]
            筆們 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '量' and str(g[5]) not in ('x', '-x')]
            單筆們 = [[g for g in 筆們 if (人, 物) in 看.帳格(g)] for 人, 物 in 對]
            from 事實種類 import 缺指定日
            有時段, 缺日 = 缺指定日(問天, 單筆們, 看, any(分日))
            for i, ((人, 物), 天們, 同格) in enumerate(zip(對, 分日, 單筆們)):
                if not 天們:
                    if i in 缺日 or (有時段 and len(同格) != 1):
                        return (None, 題目沒說(f'{看.叫(人)} 的 {看.叫(物)} 缺少指定時段的量'))
                    continue
                中 = [d for d in 天們 if 問天 <= set(d.split('、'))]
                if len(中) != 1:
                    return (None, 題目沒說(f'{看.叫(人)} 的 {看.叫(物)} 找不到唯一符合的時段'))
                對[i] = (人, 另記(物, 看, 中[0]))
        return 看.加起來(對)

    def 入簿(self, 號, t, 參, 簿):
        簿.開帳(self.帳格(參), 可補0=False)
        簿.寫(self.名, 號, t, 簿.值(參[0]), 參[1][1:])
