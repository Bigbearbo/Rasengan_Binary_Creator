# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import 休息日
import 是誰的
import 螺旋語 as 語
from 基本.查 import 查行, 用處的字
from 常識 import 集合
from . import 比較
from .類別卡 import 是一種
_在 = ('有', '是')

def _有就是拿到(甲: str, 乙: str) -> bool:
    return (甲 in _在) != (乙 in _在) and {甲, 乙} - {*_在} <= {'拿到', '用錢換進來', '做出'}

class 堆:

    def __init__(self, k, 料, v, h, n, 誰):
        self.句, self.位, self.幾 = (k, n['位'], int(n['值']))
        self.誰, self.物, self.型 = (誰, 料.卡[h].get('原形', '').lower(), 料.型別(h))
        self.類, self.動位 = (料.類.get(v['號'], ''), (k, v['位']))
        self.做 = '在' if 料.類.get(v['號']) in _在 else v['原形']
        self.樣 = frozenset((m['修'].lower() for m in 料.修.get(h, [])))
        時們 = {t: frozenset((w.lower() for w in (料.字(t), *(m['修'] for m in 料.修.get(t, []))))) for t in 料.誰(v['號'], '時') if t in 料.卡 and 料.字(t).lower() not in 用處的字('現在')}
        並 = any((len({*d['號們'].split('、')} & {*時們}) > 1 for d in 料.全部('並列')))
        self.天們 = [*時們.values()] if 並 else [frozenset().union(*時們.values())] if 時們 else []
        self.天 = frozenset().union(*self.天們)
        self.天名 = ['\u3000'.join([*(m['修'].lower() for m in sorted(料.修.get(t, []), key=lambda m: int(m['位'] or 0))), 料.字(t).lower()]).replace('\u3000', ' ') for t in 時們]
        self.幾天 = next((int(x['值']) for t in 料.誰(v['號'], '久') for x in 料.數.get(t, []) if x['值'].isdigit() and x['原字'].lower() not in ('a', 'an')), 0)
        self.合 = bool(料.誰(v['號'], '共'))
        self.又 = '又一份' in 料.用處(h)
        self.處 = frozenset((料.卡[x].get('原形', 料.字(x)).lower() for 角 in ('處', '內', '到', '從') for x in 料.誰(v['號'], 角) if x in 料.卡))
        for 裡 in 料.誰(h, '內'):
            if self.物 in 是誰的.字表()['只是一件一件數']:
                self.物 = 料.卡[裡].get('原形', '').lower()

    @property
    def 址(self) -> str:
        return f'{self.位}@{self.句}'

    def 裝得下(self, 小) -> bool:
        return (小.物 == self.物 or 是一種(小.物, self.物) or (集合.總稱(self.物) == 'thing' and 小.型 not in ('人', '一群人', '動物'))) and self.樣 <= 小.樣
_指著的 = {'that', 'this', 'these', 'those'}

class _讀:

    def __init__(self, 底: list):
        self.堆們, self.說過誰, self.動過, self.行們, self.做過 = ([], [], [], [], [])
        self.說過句, self.叫過 = ([], {})
        for k, 行 in enumerate(底, 1):
            self._一句(k, 查行(行))
            self.說過句.append(k)

    def _誰(self, 料, v):
        出, 主們 = (set(), 料.誰(v['號'], '主'))
        量們 = [h for h in 主們 if h in 料.卡 and 料.型別(h) in ('時間', '度量')]
        for h in [h for h in 主們 if h not in 量們] or 主們:
            if h == '空' or h not in 料.卡:
                出 |= {'那裡'}
            elif 料.是代(h):
                多 = '多' in 料.卡[h].get('線索', '') or 料.字(h).lower() in ('they', 'we')
                人們 = list(dict.fromkeys((x for 們 in self.說過誰 for x in 們)))
                性 = next((p for 字, p in (('男', 'he'), ('女', 'she')) if 字 in 料.卡[h].get('線索', '')), '')
                近們 = [x for x in self.說過誰[-1] if not self._不會是(x, 性)] if self.說過誰 and (not 多) else []
                像 = [x for x in 人們 if not self._不會是(x, 性)]
                問 = any((n['值'] == 'x' for n in 料.全部('數')))
                if not 人們 or (not 多 and len(像) > 1 and (問 or len(近們) != 1)) or (not 多 and (not 像)):
                    return None
                出 |= {*人們} if 多 else {像[0]} if len(像) == 1 else {*近們}
            else:
                if (len(self.說過句), h) not in self.叫過:
                    self.叫過[len(self.說過句), h] = self._叫什麼(料, h)
                出 |= {self.叫過[len(self.說過句), h]}
        return None if None in 出 else frozenset(出)

    @staticmethod
    def _不會是(名: str, 代: str) -> bool:
        import 補空格
        return bool(代) and 補空格.不會是他(名.title(), 代)

    def _叫什麼(self, 料, h):
        底名 = 料.卡[h].get('原形', 料.字(h)).lower()
        樣 = sorted({m['修'].lower() for m in 料.修.get(h, []) if 休息日.第幾天(m['修']) is None} | {n['值'].lower() for n in 料.數.get(h, []) if n['怎麼跟'] == '編號'})
        名 = ' '.join([*樣, 底名])
        同名 = list(dict.fromkeys((x for 們 in self.說過誰 for x in 們 if x == 底名 or x.endswith(' ' + 底名))))
        怎麼 = {d['怎麼'] for d in 料.全部('提到', 號=h)}
        if '名字' in 怎麼 and 料.型別(h) == '人':
            return 底名
        if '另外' in 怎麼 or ('新的' in 怎麼 and 名 in 同名):
            return f'另{len(self.說過誰)} {底名}'
        if '前面的' in 怎麼 and (not 樣) and 同名:
            return 同名[0] if len(同名) == 1 else None
        return 名

    def _一句(self, k, 料):
        比們, 比位 = self._比出來的(k, 料)
        for v in 料.動們:
            誰 = self._誰(料, v)
            if 誰 and 誰 != {'那裡'} and (not 誰 <= _指著的):
                self.說過誰.append(sorted(誰))
            self.做過.append((k, int(v['位'] or 0), 誰, ('沒 ' if v['情形'] == '沒做' else '') + v['原形'].lower()))
            有數 = False
            for h in [x for 角 in ('受', '量') for x in 料.誰(v['號'], 角) if x in 料.卡]:
                數們 = [n for n in 料.數.get(h, []) if n['怎麼跟'] in ('幾個', '其中') and n['原字'].lower() not in ('a', 'an', 'the') and n['值'].isdigit() and (n['位'] not in 比位)]
                if len(數們) != 1 or 料.型別(h) in ('時間', '度量'):
                    continue
                有數 = True
                if 誰 is None or v['情形'] not in ('發生', '沒說'):
                    self._寫(k, 數們[0]['位'], [], '疑', '', '不知道是誰的，或還沒發生')
                    continue
                self._比(堆(k, 料, v, h, 數們[0], 誰), '前面的' in {d['怎麼'] for d in 料.全部('提到', 號=h)}, 數們[0]['怎麼跟'] == '其中')
                for 裡 in 料.誰(h, '內'):
                    for n in 料.數.get(裡, []) if self.堆們[-1].物 != 料.卡[裡].get('原形', '').lower() else ():
                        if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an', 'the'):
                            self._寫(k, n['位'], self.堆們[-1:], '每份', n['值'], '一個裡面有幾個')
            if 料.類.get(v['號']) not in _在 or not 有數:
                self.動過.append((k, 料.類.get(v['號']) in _在, v['原形']))
        self.行們 += 比們

    def _比出來的(self, k, 料) -> tuple:
        行們 = 比較.讀(料.行們)
        出, 位們 = ([], {p for d in 語.取欄(行們, '比誰') for p in d['數位'].split()})
        for d, 比 in zip(語.取欄(行們, '比誰'), 語.取欄(行們, '比較')):
            說 = next(iter(語.取欄(行們, '跟前面')), {'憑': 比['乙']})
            們 = [x for x in self.堆們 if not 比['乙'] or 比['乙'].lower() in x.誰]
            一堆 = 們 and len({(x.誰, x.做) for x in 們}) == 1 and (len({x.句 for x in 們}) == 1)
            多少 = ' '.join((f'{型}{值}' for 型, 值 in (('差', 比['差']), (比['型'][:1], 比['值'])) if 值))
            出.append(語.行('跟前面', str(k), ' '.join((f'{p}@{k}' for p in d['數位'].split())), ' '.join((x.址 for x in 們)), '那堆' if 一堆 else '疑', 多少, 說['憑']))
        return (出, 位們)

    def _寫(self, k, 位, 前們, 關係, 多少, 憑):
        self.行們.append(語.行('跟前面', str(k), f'{位}@{k}', ' '.join((x.址 for x in 前們)), 關係, str(多少), 憑))

    def _同天(self, 大, 小) -> bool:
        return not 大.天 or any((組 <= 小.天 for 組 in 大.天們))

    def _同誰(self, 大, 小) -> bool:
        return 小.誰 <= 大.誰 or 大.誰 == {'那裡'} or 小.誰 == {'那裡'} or (小.誰 == 大.處) or (大.誰 == 小.處)

    def _比(self, 新: 堆, 是前面的: bool, 其中: bool):
        自己們 = self.堆們
        if 其中:
            大 = [x for x in 自己們 if x.裝得下(新) or x.物 == 新.物]
            self.堆們 = [*自己們, 新]
            return self._寫(新.句, 新.位, 大[-1:], '一部分' if len({x.物 for x in 大}) == 1 and 大[-1].幾 >= 新.幾 else '疑', 新.幾, '寫了是裡面的幾個')
        self.堆們 = [*自己們, 新]
        換過手 = [x for x in self.動過 if x[2] != 新.做 and (not x[1])]
        候 = [x for x in 自己們 if x.做 == 新.做 and self._同誰(新, x) and self._同天(新, x) and (新.合 or x.動位 != 新.動位 or 新.裝得下(x))]
        if 是前面的 and (not 候):
            候 = 自己們
        if not 候 and 新.合 and (現有 := [x for x in 自己們 if _有就是拿到(x.類, 新.類) and self._同誰(新, x) and self._同天(新, x) and 新.裝得下(x)]) and (sum((x.幾 for x in 現有)) == 新.幾):
            候, 換過手 = (現有, [])
        裡 = [x for x in 候 if 新.裝得下(x)]
        若剛好 = [x for x in 候 if x in 裡 or {x.型, 新.型} <= {'人', '一群人'} or any((y.句 == x.句 and y.誰 == x.誰 for y in 裡))]
        if 新.又:
            return self._寫(新.句, 新.位, [], '新的', '', '寫了又一份')
        if 新.做 == '在' and 換過手 and 候:
            return self._寫(新.句, 新.位, 候, '疑', '', '前面說完以後又動過')
        for 們 in (裡, 若剛好):
            葉 = [x for x in 們 if not any((x is not y and y.裝得下(x) and (y.句 != x.句) and (x in self._底下(y)) for y in 們))]
            if len(葉) > 1 and sum((x.幾 for x in 葉)) == 新.幾 and (新.合 or 是前面的 or 新.做 == '在' or (新.天 and all((新.天 < x.天 for x in 葉)) and (len({x.天 for x in 葉}) == len(葉))) or (新.幾天 == len({x.天 for x in 葉})) or (新.句 == 葉[-1].句)):
                return self._寫(新.句, 新.位, 葉, '全部', 新.幾, '加起來剛好' if 們 is 裡 or {x.型 for x in 葉} <= {'人', '一群人'} else '加起來剛好，有的不知道是不是那一種')
        if (同 := [x for x in 裡 if x.幾 == 新.幾 and x.物 == 新.物 and (x.樣 == 新.樣) and (x.誰 == 新.誰) and (x.天 == 新.天)]):
            return self._寫(新.句, 新.位, 同[-1:], '再說' if 新.做 == '在' or 是前面的 else '疑', 新.幾, '一模一樣')
        裡 = 裡 or [x for x in 候 if 新.做 == '在' and {x.型, 新.型} <= {'人', '一群人'} and (x.物 != 新.物) and (新.幾 > x.幾)]
        if 裡 and (新.合 or (新.做 == '在' and all((x.物 != 新.物 for x in 裡)))):
            和 = sum((x.幾 for x in 裡))
            return self._寫(新.句, 新.位, 裡, '疑' if 和 > 新.幾 else '包著', 新.幾 - 和 if 和 <= 新.幾 else '', '寫了一共，前面說的是裡面的' if 和 <= 新.幾 else '一共比前面加起來少')
        self._寫(新.句, 新.位, [], '新的', '', '')
        self._回頭(新)

    def _回頭(self, 新):
        for 大 in reversed(self.堆們[:-1]):
            if 大.合 and 新.誰 < 大.誰 and (新.做 == 大.做) and 大.裝得下(新) and self._同天(大, 新) and (新.幾 <= 大.幾) and (not any((k > 大.句 and (not 在) for k, 在, _ in self.動過 if 大.做 == '在'))):
                self.行們.pop()
                return self._寫(新.句, 新.位, [大], '一部分', 新.幾, '那幾個人裡的一個')
            小們 = [x for x in self.堆們 if x.句 >= 大.句 and x is not 大 and (x.做 == 大.做) and (not x.又) and 大.裝得下(x) and ((x.樣, x.物, x.天) != (大.樣, 大.物, 大.天)) and self._同誰(大, x) and self._同天(大, x)]
            if len(小們) > 1 and 新 in 小們 and (sum((x.幾 for x in 小們)) == 大.幾) and (not any((k > 大.句 and (not 在) and (做 != 大.做) for k, 在, 做 in self.動過))):
                self.行們 = [r for r in self.行們 if 語.拆(r)[1]['數位'] not in {x.址 for x in 小們}]
                for x in 小們:
                    self._寫(x.句, x.位, [大], '一部分', x.幾, '幾種加起來剛好')
                return

    def _底下(self, 大) -> list:
        行 = next((d for d in 語.取欄(self.行們, '跟前面') if d['數位'] == 大.址 and d['關係'] in ('全部', '包著')), None)
        return [x for x in self.堆們 if 行 and x.址 in 行['前面'].split()]

def 讀(底: list) -> list:
    return _讀(底).行們

def 卡片(底: list) -> list:
    讀了 = _讀(底)
    關 = {d['數位']: d for d in 語.取欄(讀了.行們, '跟前面')}
    串 = lambda xs: '、'.join(xs)
    return [語.行('卡片', x.址, 串(sorted(x.誰 - {'那裡'})), '' if x.做 == '在' else x.做, x.物, 串(sorted(x.樣)), str(x.幾), 串(x.天名), 串(sorted(x.處)), 關[x.址]['關係'], 關[x.址]['前面']) for x in 讀了.堆們 if x.址 in 關]

def 全卡片(底: list) -> list:
    讀了 = _讀(底)
    卡們 = 卡片(底)
    有了 = {d['數位'] for d in 語.取欄(卡們, '卡片')}
    for k, 行 in enumerate(底, 1):
        料 = 查行(行)
        倍的 = {n['跟'] for n in 料.全部('數') if n['怎麼跟'] == '其中'}
        動們, 詞 = ([x for x in 讀了.做過 if x[0] == k], {d['號'] for d in 料.全部('詞')})
        for n in 料.全部('數'):
            if not n['位']:
                continue
            前 = n['跟'] in 倍的 and n['怎麼跟'] != '其中'
            跟它的 = {int(v['位']) for v in 料.動們 for 角 in ('受', '量', '主') if n['跟'] in 料.誰(v['號'], 角)}
            後面的 = [x for x in 動們 if x[1] in 跟它的] or 動們
            _, _, 誰, 做 = max((x for x in 動們 if x[1] < int(n['位']) and (not (n['值'] == 'x' and 跟它的 - {x[1]}))), key=lambda x: x[1], default=後面的[0] if 後面的 and (not 前) else (k, 0, frozenset(), ''))
            if f"{n['位']}@{k}" in 有了:
                卡們 = [語.改(x, 做什麼=做) if d['數位'] == f"{n['位']}@{k}" and (not d['做什麼']) else x for x, d in zip(卡們, 語.取欄(卡們, '卡片'))]
                continue
            h = n['跟']
            卡們.append(語.行('卡片', f"{n['位']}@{k}", '疑' if 誰 is None else '、'.join(sorted(誰 - {'那裡'})), 做, 料.卡[h].get('原形', 料.字(h)).lower() if h in 詞 else '', '、'.join(sorted((m['修'].lower() for m in 料.修.get(h, [])))), n['值'], '', '', '沒比', ''))
    名 = {d['原字'].lower(): d['原字'] for 行 in 底 for d in 語.取欄(行, '詞') if d['型別'] == '人' and d['原字'][:1].isupper() and (d['位'] != '0') or (d['型別'] == '人' and '名字' in {t['怎麼'] for t in 語.取欄(行, '提到') if t['號'] == d['號']})}
    return [語.改(x, 誰='、'.join((名.get(w, w) for w in d['誰'].split('、')))) for x, d in zip(卡們, 語.取欄(卡們, '卡片'))]

def 多算了(底: list, 答: str) -> str:
    們, 值 = (語.取欄(讀(底), '跟前面'), lambda 址: next((int(n['值']) for n in 語.取欄(底[int(址.split('@')[1]) - 1], '數') if n['位'] == 址.split('@')[0] and n['值'].isdigit()), 0))
    組 = [(d['數位'], d['前面'].split()) for d in 們 if d['關係'] == '全部'] + [(大, [d['數位'] for d in 們 if d['關係'] == '一部分' and d['前面'] == 大 and ('剛好' in d['憑'])]) for 大 in {d['前面'] for d in 們 if d['關係'] == '一部分' and '剛好' in d['憑']}]
    return next((f"第 {大.split('@')[1]} 句的 {值(大)} 跟它裡面的那幾堆算了兩次" for 大, 小 in 組 if 小 and str(答) == str(值(大) + sum(map(值, 小)))), '')

def 只留新的(底: list, 行們: list) -> list:
    出 = [list(行) for 行 in 底]
    for d in 語.取欄(行們, '跟前面'):
        k = int(d['句']) - 1
        位 = d['數位'].split('@')[0]
        數行 = next((n for n in 語.取欄(出[k], '數') if n['位'] == 位), None)
        if not 數行:
            continue
        if d['關係'] in ('全部', '再說') and '不知道' not in d['憑'] and (len([n for n in 語.取欄(出[k], '數') if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an', 'the')]) > 1):
            出[k] = [r for r in 出[k] if 數行['跟'] not in 語.拆(r)[1].values() and 語.拆(r)[1].get('角色') != '共' and (not (語.拆(r)[0] in ('修', '用處') and '合起來' in r))]
        elif d['關係'] == '一部分' and d['憑'] == '幾種加起來剛好':
            出[k] = [語.行('數', *{**語.拆(r)[1], '怎麼跟': '其中'}.values()) if 語.拆(r)[0] == '數' and 語.拆(r)[1]['位'] == 位 else r for r in 出[k]]
    return 出

def 先說的一共(底: list, 行們: list) -> frozenset:
    拿 = set()
    們 = [d for d in 語.取欄(行們, '跟前面') if d['關係'] == '一部分' and d['憑'] == '幾種加起來剛好']
    for 大 in {d['前面'] for d in 們}:
        位, k = 大.split('@')
        料 = 查行(底[int(k) - 1])
        叫 = lambda 址: next((查.卡[n['跟']].get('原形') for 查 in [查行(底[int(址.split('@')[1]) - 1])] for n in 查.全部('數') if n['位'] == 址.split('@')[0] and n['跟'] in 查.卡), None)
        if len(料.動們) == 1 and 料.類.get(料.動們[0]['號']) not in _在 and (len([n for n in 料.全部('數') if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an', 'the')]) == 1) and ({叫(大)} == {叫(d['數位']) for d in 們 if d['前面'] == 大}):
            拿.add(int(k))
    return frozenset(拿)

def 拿掉再說的(題: str) -> str:
    句們, 要拿 = _再說的句(題)
    return ' '.join((s for k, s in enumerate(句們, 1) if k not in 要拿)) if 要拿 else 題

def 整句再說(底: list, 行們: list) -> frozenset:
    拿, 們 = (set(), 語.取欄(行們, '跟前面'))
    for k in {int(d['句']) for d in 們 if d['關係'] in ('全部', '再說')}:
        料, 說的 = (查行(底[k - 1]), [d for d in 們 if d['句'] == str(k)])
        數們 = [n for n in 料.全部('數') if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an', 'the')]
        if len(料.動們) != 1 or len(說的) != 1 or '不知道' in 說的[0]['憑'] or any((f"{n['位']}@{k}" != 說的[0]['數位'] and 料.型別(n['跟']) != '時間' for n in 數們)) or any((f'@{k}' in x for d in 們 if d['句'] != str(k) for x in d['前面'].split())):
            continue
        前 = 查行(底[int(說的[0]['前面'].split()[0].split('@')[1]) - 1])
        那種 = lambda 料, 址們: {料.卡[n['跟']].get('原形') for n in 料.全部('數') if n['跟'] in 料.卡 and n['位'] in 址們}
        if not 料.誰(料.動們[0]['號'], '共') and 那種(前, {x.split('@')[0] for x in 說的[0]['前面'].split()}) != 那種(料, {說的[0]['數位'].split('@')[0]}):
            continue
        if 料.誰(料.動們[0]['號'], '共') and _有就是拿到(*(x.類.get(x.動們[0]['號'], '') for x in (前, 料))) or 前.動們[0]['原形'] == 料.動們[0]['原形'] or (前.類.get(前.動們[0]['號']) in _在 and 料.類.get(料.動們[0]['號']) in _在):
            拿.add(k)
    return frozenset(拿)

@functools.lru_cache(256)
def _再說的句(題: str) -> tuple:
    import 接基本行
    import 題文正規
    句們 = 題文正規.切句(題)
    底 = [接基本行.基本行(x) for x in 句們[:-1]]
    return (句們, 整句再說(底, 讀(底)))
拿掉再說的.說得出 = lambda 題, 句: '前面那些加起來就是這個數，又說一次' if 句 in {_再說的句(題)[0][k - 1] for k in _再說的句(題)[1]} else ''
