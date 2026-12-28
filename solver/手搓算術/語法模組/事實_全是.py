# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 登記, 題目沒說
我 = '全是'

@登記
class 全是(一種):
    名, 不進帳 = (我, True)

    def 變成(self, f, 看):
        return []

    def _幾個人的(self, 要, 看):
        格 = 看.帳格(要) if 要[0] == '加總' and 'x' in 要 else []
        return ['量', *要[1:3], '+'.join((p for p, _ in 格)), 格[0][1], 'x'] if 格 and len({o for _, o in 格}) == 1 else 要

    def _對上(self, 要, 看) -> tuple:
        行們 = [f for f in 看.帳.事實 if f[0] == 我]
        if 要[0] == '做量' and 要[3] in ('外', '無') or (要[0] == '做量' and str(要[3]).startswith('空')):
            要 = ['份', *要[1:3], '無', 要[5], str(要[4]).replace('·', ' '), 'x']
        if not 行們 or 要[0] not in ('量', '份') or (要[-1] != 'x' and 'x' not in 要):
            return ((), (), '')
        名 = 看.叫(要[4]).lower().split() if 要[4] in 看.提過 else []
        是, 不是, 因 = ([], [], '')
        for f in 行們:
            樣 = str(f[5]).strip('"').lower()
            if 要[0] == '份' and 原來的(str(要[5]).strip('"').lower()) == 原來的(樣):
                剩名 = 名
            elif 要[0] == '量' and 樣 in 名[:-1]:
                剩名 = [w for w in 名 if w != 樣]
            else:
                continue
            for o in str(f[4]).split('+'):
                if f[6] == '不明':
                    因 = 因 or f'{樣} 的是哪幾個，沒說清楚'
                elif 是這種(看.叫(o), ' '.join(剩名)) or (剩名 == 名 != [] and o in 看.提過 and 看.算是(要[4], o)):
                    (是 if f[6] == '全' else 不是).append((f, o))
        return (不是, 是, 因) if ['性質', '非'] in 要 else (是, 不是, 因)

    def 接手(self, 要, 事們, 看):
        return any(self._對上(self._幾個人的(要, 看), 看))

    def 找(self, 要, 事們, 看):
        要 = self._幾個人的(要, 看)
        是, 不是, 因 = self._對上(要, 看)
        if 因:
            raise 分不清(題目沒說(因))
        if any((要[4] in 看.換(g, 看.帳.填)[3:6] and 'x' not in g for g in 看.帳.事實 if g[0] in ('量', '移轉', '份') and 要[0] == '量')):
            raise 分不清(f'{看.叫(要[4])} 有的是說樣子、有的是說幾個，還不會合起來')
        if {o for _, o in 是} & {o for _, o in 不是}:
            raise 分不清('同一種東西說了兩個樣子')
        格 = []
        for f, o in 是:
            誰們 = {p for g in 事們 for p, x in 看.帳格(g) if x == o and p != '外'}
            問誰 = {*str(要[3]).split('+')} if 要[0] != '做量' else set()
            誰們 = 誰們 & 問誰 or (誰們 if not any((p in 看.提過 and 看.提過[p].類 == '人' for p in 問誰)) else set())
            if not 誰們 or (len(誰們) > 1 and (not 誰們 <= 問誰)):
                raise 分不清(題目沒說(f'{看.叫(o)} 不只一個人有，說的是誰的沒說'))
            if any((g[0] in ('移轉', '取分', '變倍') and int(str(g[2])[1:]) > int(str(f[2])[1:]) and (o in g[3:6]) for g in 事們)):
                raise 分不清(f'說完 {f[5]} 以後，{看.叫(o)} 又動過')
            格 += [(p, o) for p in sorted(誰們)]
        return 看.加起來(list(dict.fromkeys(格))) if 格 else ('0', '')

def 原來的(樣: str) -> str:
    import 詞形
    頭, 空, 尾 = 樣.partition(' ')
    return f'{詞形.動詞原形(頭) or 頭} {尾}' if 空 else 樣

def 是這種(名: str, 問: str) -> bool:
    import 詞形
    from 常識 import 集合
    單 = lambda w: 詞形.幹(w) or w
    甲, 乙 = ([單(w) for w in 名.lower().split()], [單(w) for w in 問.lower().split()])
    if not 甲 or not 乙:
        return False
    頭 = 乙[-1] in ('one', 'ones') or 甲[-1] == 乙[-1] or 集合.屬於(甲[-1], 乙[-1], 用候選=False).get('值') == 1
    return 頭 and {*乙[:-1]} <= {*甲}

def _哪幾種(說: dict, 帳, 到: int) -> list:
    import 文法部件
    from 基本.查 import 字的用處
    群們 = 帳.提過的群(到)
    字 = 說['字'].split()
    if 說['說'] == '叫名字' and any(('其餘' in 字的用處(w) for w in 字[:-1])):
        剩 = [x for g in 群們 if g['成員'] and (x := 文法部件.剩下的(g, g['後來'])) and all((是這種(y['名'], 字[-1]) for y in g['成員']))]
        return 剩[0]['號'].split('+') if len(剩) == 1 else []
    if 說['說'] in ('它們', '其餘'):
        位 = 說['位'] - 4 if 說['說'] == '其餘' else 說['位']
        群 = 文法部件.指哪幾個(群們, 說['句'], max(位, 0))['集合']
        if 群 and 說['說'] == '其餘' and (not any((g['成員'] and {*群['號'].split('+')} < {*g['號'].split('+')} or (g['號'] == 群['號'] and g['後來']) for g in 群們))):
            return []
        return 群['號'].split('+') if 群 else []
    if 說['說'] == '他們':
        號 = {g['號'] for g in 群們 if not (g['成員'] and all((y['幾個'] == '一個' for y in g['成員'])))}
        return 號.pop().split('+') if len(號) == 1 else []
    有 = {o for g in 帳.事實 for o in map(str, g[3:6])}
    中 = [h for h, x in 帳.提過.items() if (x.多 or x.類 not in ('人', '地方')) and h in 有 and 是這種(x.字, 說['字'])]
    剛好 = [h for h in 中 if len(帳.提過[h].字.split()) == len(字) and 字[-1] not in ('one', 'ones')]
    同名 = [h for h in 剛好 if 帳.提過[h].字.lower().split()[-1] == 字[-1]]
    return 同名 or 剛好 or 中

def _幾個(號們: list, 帳) -> int | None:
    數 = [f[5] for f in 帳.事實 if f[0] == '量' and f[4] in 號們]
    return sum(map(int, 數)) if 數 and all((str(x).isdigit() for x in 數)) else None

def _段們(行們: list) -> list:
    出 = []
    for x in 行們:
        if 語.種類(x) == '句' or not 出:
            出.append([])
        出[-1].append(x)
    return 出

def _問到(說: dict, 問句: str) -> bool:
    import 詞形
    樣, 低 = (說['樣'], 問句.lower())
    if 說['做']:
        頭, _, 尾 = 樣.partition(' ')
        return bool(re.search(f'\\b{re.escape(尾)}\\?', 低)) and any(((詞形.動詞原形(w) or w) == 頭 for w in re.findall('[a-z]+', 低)))
    return bool(re.search(f'(?<!how ){re.escape(樣)} [a-z]+|\\b(?:are|were|is|not) {re.escape(樣)}\\?', 低))

def 請回來(行們: list, 描述: list, 問句: str) -> list:
    from 看表 import 指揮帳
    from 概念 import 全是 as 讀者
    出, 時, 段們 = ([], 0, _段們(行們))
    一句一段 = len(段們) == len(描述)
    for i, 段 in enumerate(段們):
        頭 = next((語.拆(x)[1] for x in 段 if 語.種類(x) == '句'), None)
        事 = [f for f in 指揮帳(段).事實 if f[0] not in ('早於', '做')] if 頭 else []
        句們 = {d['丟的'] for d in 語.取欄(段, '丟')} | {d['原句'] for d in 語.取欄(段, '不懂')}
        句們 = 句們 or ({描述[i]} if 一句一段 and any((f[0] == '做' for f in 指揮帳(段).事實)) else set())
        說們 = 讀者.讀(句們.pop()) if 頭 and len(句們) == 1 and (not 事 or 語.取欄(段, '不懂')) else []
        if any((說['說'] == '其餘' and (not _哪幾種(說, 指揮帳(出), int(頭['號']))) for 說 in 說們)):
            說們 = []
        if 說們 and _問到(說們[0], 問句):
            帳, 到, 新 = (指揮帳(出), int(頭['號']), [x for x in 段 if 語.種類(x) == '句'])
            for k, 說 in enumerate(說們, 1):
                號們 = _哪幾種(說, 帳, 到)
                if 說['說'] in ('他們', '它們') and any((len({f[3] for f in 帳.事實 if f[0] == '量' and f[4] == h}) > 1 for h in 號們)):
                    號們 = []
                if 說['不定'] or (說['兩個'] and len(號們) != 2 and (_幾個(號們, 帳) not in (2, None))):
                    號們 = []
                新 += [f'''(全是 S{到}.{k} t{時} 無 {'+'.join(號們) or '無'} "{說['樣']}" {(('都不' if 說['非'] else '全') if 號們 else '不明')})''', f'''(源 S{到}.{k} {我} 句{到} 樣子 _ (文 依@{max(說['句'].lower().rfind(說['樣'].split()[-1]), 0)} "{說['樣'].split()[-1]}"))''']
            段 = 新
        elif 說們 and (not 說們[0]['做']):
            段 = [*(x for x in 段 if 語.種類(x) == '句'), 語.行('丟', 說們[0]['句'], '只說是什麼樣子，問的不是這個', 我)]
        出 += 段
        時 = max([時, *(int(str(f[2])[1:]) for f in 指揮帳(段).事實)])
    return 出
