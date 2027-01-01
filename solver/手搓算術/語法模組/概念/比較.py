# -*- coding: utf-8 -*-
from __future__ import annotations
import copy
import json
import re
from collections import namedtuple
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
import 單位換算
import 詞形
from 基本.查 import 字的用處, 用處的字
from 數詞 import 倍數詞, 單位的字
from . import 倍再加減
我 = '比較'
比較 = namedtuple('比較', '甲 乙 型 值 物 用 物乙', defaults=(None,))
端 = namedtuple('端', '誰 物 屬')
_隔 = {1: ' ', 3: "'s ", 4: ' of ', 0: ''}

def _哪天的字() -> list:
    from 讀者寫行 import 字表
    return 字表()['哪天的字']

def 哪一次(字: str) -> bool:
    from 看表 import _挑哪一段
    頭, *尾 = 字.lower().split() or ['']
    return len(尾) == 1 and _挑哪一段(頭)

def 哪一場(行, 號) -> bool:
    from 看表 import _是一場
    return 哪一次(' '.join([*行.修們(號), 行.卡[號]['字']])) and _是一場(行.卡[號]['原'])

class 缺(Exception):
    pass

class 名(str):

    def __new__(cls, 寫, 位, 字=None, 代=False, 用=()):
        出 = super().__new__(cls, 寫)
        出.位, 出.字, 出.代, 出.用 = (位, str(寫) if 字 is None else 字, 代, tuple(用))
        return 出

@lru_cache(maxsize=1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_name('字表_比較.json').read_text(encoding='utf-8'))

class 看得到的:

    def __init__(self, 行們):
        self.卡, self.動, self.角, self.修, self.數, self.類, self.字, self.級, self.當 = ({}, {}, [], [], [], {}, {}, {}, {})
        self.字位, self.原形, self.量字 = ({}, {}, [])
        位 = lambda d: int(d['位']) if d['位'] else -1
        for d in 語.取欄(行們, '詞'):
            self.卡[d['號']] = {'型': d['型別'], '多': d['單複'] == '多', '字': d['原字'], '原': d['原形'].lower(), '位': 位(d)}
        for d in 語.取欄(行們, '代'):
            self.卡[d['號']] = {'型': '代', '多': '多' in d['線索'], '字': d['原字'], '原': d['原字'].lower(), '位': 位(d)}
        for d in 語.取欄(行們, '動'):
            self.動[d['號']] = {'字': d['原字'], '原': d['原形'], '發生': d['情形'], '位': 位(d)}
        for d in 語.取欄(行們, '角'):
            隔 = d['角色'] == '量' and {'往前', '往後'} & {*字的用處(d['依據'])}
            self.角.append((d['號'], '久' if 隔 else d['角色'], d['誰'], d['依據']))
        for d in 語.取欄(行們, '修'):
            if d['寫的'] != '量詞':
                self.修.append((d['號'], d['修'], 位(d)))
        for d in 語.取欄(行們, '數'):
            if d['怎麼跟'] == '編號' and d['跟'] in self.卡 and (位(d) == self.卡[d['跟']]['位'] + len(self.卡[d['跟']]['字']) + 1):
                self.卡[d['跟']].update(字=f"{self.卡[d['跟']]['字']} {d['原字']}", 多=False)
                continue
            if re.match('[\\d.x]', d['值']):
                self.數.append({'值': d['值'].removesuffix('*'), '字': d['原字'], '位': 位(d), '掛': d['跟'], '種': d['怎麼跟'], '乘': d['乘']})
            else:
                self.量字.append((d['原字'], 位(d), d['跟']))
        for d in 語.取欄(行們, '字'):
            self.字[d['號']], self.原形[d['號']], self.級[d['號']], self.字位[d['號']] = (d['原字'] if d['原字'].isascii() else d['原形'], d['原形'], d['級'], 位(d))
        for d in 語.取欄(行們, '類'):
            self.類[d['號']] = d['類']
        for d in 語.取欄(行們, '當'):
            self.當[d['號']] = d['當成']
        self.有在 = {d['號'] for d in 語.取欄(行們, '當') if d['依據'] == '那裡有'}
        self.另一個 = {d['號'] for d in 語.取欄(行們, '提到') if d['怎麼'] in ('另外', '第幾個')}
        self.漏 = [d['號'] for d in 語.取欄(行們, '沒讀')]
        self.疑 = [(d['號'], d['為什麼']) for d in 語.取欄(行們, '疑')]
        self.真字 = {位(d): d['原字'] for d in 語.取欄(行們, '字')}
        self.中文 = any((not d['原字'].isascii() for d in 語.取欄(行們, '詞')))
        self.比字 = [self.字[k] for k, v in self.級.items() if v == '比較']
        self.個數 = {x for _, _, x in self.量字}
        全, 前 = ({d['號'] for d in 語.取欄(行們, 種) if d[格] == 值} for 種, 格, 值 in (('用處', '哪種', '全部'), ('提到', '怎麼', '前面的')))
        self.那堆 = {h: next((r[2] for r in self.角 if r[0] == h and r[1] == '屬'), '') for h, c in self.卡.items() if (h in 全 or c['原'] in 字表()['量名'] or c['原'] in 倍再加減.句型字) and (not any((x == h for _, _, x in self.量字))) and (not any((r[0] == h and r[1] == '內' for r in self.角))) and (not any((d['掛'] == h and d['種'] != '倍' and (d['字'].lower() not in 倍數詞) for d in self.數)))}
        self.那堆 = {h: 屬 for h, 屬 in self.那堆.items() if (h in 前 or 屬) and (not any((x == h and '那個數' not in 字的用處(w.lower()) for x, w, _ in self.修))) and (not any((v['位'] > self.卡[h]['位'] for v in self.動.values())))}
        for 動, 角, h, _ in list(self.角):
            if 角 == '共' and h in self.那堆 and (not any((r[0] == 動 and r[1] == '受' for r in self.角))):
                self.角.append((動, '受', h, '受詞'))
        for h, 屬 in self.那堆.items():
            if 屬 in self.卡 and self.卡[屬]['位'] + len(self.卡[屬]['字']) + 3 == self.卡[h]['位']:
                self.數 = [{**d, '掛': h} if d['掛'] == 屬 and (d['種'] == '倍' or d['字'].lower() in 倍數詞) else d for d in self.數]
                self.疑 = [(x, 為) for x, 為 in self.疑 if x not in (h, 屬) or not 為.endswith('誰對誰不一樣')]
        指 = {d['號']: 位(d) + len(d['憑']) + 1 for d in 語.取欄(行們, '提到') if d['怎麼'] == '前面的' and d['憑'].lower() == 'the'}
        self.名裡 = {p for h, w, p in self.修 if 指.get(h) == p and h in self.卡 and (p + len(w) + 1 == self.卡[h]['位'])} - {位(d) for d in 語.取欄(行們, '用處') if d['哪種'] == '比多少'}
        for k in [k for k, p in self.字位.items() if p in self.名裡]:
            (self.級.pop(k), self.字.pop(k), self.字位.pop(k))
        self.比字 = [self.字[k] for k, v in self.級.items() if v == '比較']
        self.有底 = False
        self.並列 = [d['號們'].split('、') for d in 語.取欄(行們, '並列') if d['字'] == 'and']
        self.合字 = self._合著比(行們)
        self.指前 = None
        self._補卡()

    def _合著比(self, 行們) -> list:
        用掉 = []
        for 動 in list(self.動):
            比們 = [對 for 對, _ in self.角們(動, '比') if 對 in self.卡]
            並 = next((x for d in 語.取欄(行們, '並列') if len((x := d['號們'].split('、'))) == 2 and 比們 == x), None)
            if not 並:
                continue
            甲, 乙 = (self.卡[並[0]], self.卡[並[1]])
            迄 = 乙['位'] + len(乙['字'])
            合 = next((k for k, w in self.原形.items() if w.lower() in 字表()['合著的字'] and self.字位[k] == 迄 + 1), None)
            if 合 is None or 乙['位'] != 甲['位'] + len(甲['字']) + 5 or any((self.修們(h) for h in 並)):
                continue
            甲['字'], 甲['型'], 甲['合'] = (f"{甲['字']} and {乙['字']}", '人', True)
            self.角 = [r for r in self.角 if not (r[0] == 動 and r[1] in ('比', '共') and (r[2] != 並[0]))]
            self.漏 = [k for k in self.漏 if k != 合]
            用掉.append((self.字[合], self.字位[合]))
        return 用掉

    def _補卡(self):
        表 = 字表()
        for 動, 角, 號, _ in list(self.角):
            if 角 == '主' and 號 in self.字 and (self.字[號].lower() in 表['前面那些']) and (self.動.get(動, {}).get('原') == 'be') and self.角們(動, '比'):
                self.卡[號] = {'型': '代', '多': False, '字': self.字[號], '原': self.字[號].lower(), '位': self.字位[號]}
                self.指前 = 動
        for 號 in {誰 for _, 角, 誰, _ in self.角 if 角 in ('主', '比') and 誰 in self.字 and (誰 not in self.卡)}:
            w, p = (self.字[號], self.字位[號])
            if self.級[號] == '比較' or not w.isalpha() or w.lower() in 表['不是名字'] or (not (w[0].isupper() or w.lower() in 表['第幾個'])):
                continue
            self.卡[號] = {'型': '不明', '多': False, '字': w, '原': w.lower(), '位': p}
            if w.lower() == 'one' and (前 := next((k for k in self.漏 if k in self.字 and self.字[k].lower() in 表['第幾個'] and (self.字位[k] + len(self.字[k]) + 1 == p)), None)):
                self.修.append((號, self.字[前], self.字位[前]))
                self.漏.remove(前)

    def 緊跟(self, 號) -> bool:
        起 = self.名(號).位
        return any((self.字位[k] + len(w) + 1 == 起 for k, w in self.字.items() if w.lower() in ('than', 'as')))

    def 段字(self, 動, 全=False):
        位們 = sorted((v['位'] for v in self.動.values()))
        起 = self.動[動]['位'] if len(位們) > 1 else -1
        迄 = next((p for p in 位們 if p > 起), 10 ** 9) if len(位們) > 1 else 10 ** 9
        們 = [w.lower() for k, w in self.字.items() if 起 <= self.字位[k] < 迄]
        return 們 if 全 else set(們)

    def 盡量(self, 動) -> bool:
        字們 = {(self.字位[k], w.lower()) for k, w in self.字.items()} | {(v['位'], v['字'].lower()) for v in self.動.values()} | {(c['位'], '') for c in self.卡.values() if c['型'] != '代'}
        後 = [w for p, w in sorted(字們) if p > self.動[動]['位']]
        return 後.count('as') == 2 and 後[len(後) - 後[::-1].index('as'):][:1] in ([w] for w in 字表()['盡量'])

    def 那裡有(self, 動) -> bool:
        return 動 in self.有在

    def 正身(self, 號):
        過 = set()
        while 號 in self.當 and self.當[號] in self.卡 and (號 not in 過):
            過.add(號)
            號 = self.當[號]
        return 號

    def 角們(self, 誰, 角):
        return [(對, 線) for a, b, 對, 線 in self.角 if a == 誰 and b == 角]

    def 一個(self, 誰, 角):
        們 = list(dict.fromkeys((self.正身(對) for 對, _ in self.角們(誰, 角))))
        if len(們) > 1:
            raise 缺(f'{角} 有 {len(們)} 個，不知道是哪個')
        return 們[0] if 們 else None

    def 修們(self, 誰):
        return [w for a, w, _ in self.修 if a == 誰]

    def 數們(self, 掛):
        return [d for d in self.數 if d['掛'] == 掛]

    def 寫的數(self, 動, 物號們) -> dict | None:
        們 = [(x, 內) for x, 線 in self.角們(動, '比') if x in self.卡 for a, 角, 內, 依 in self.角 if a == x and 角 == '內' and (依 == 'of') and (內 in self.卡)]
        原們 = {self.卡[h]['原'] for h in 物號們 if h in self.卡}
        數 = [(x, d) for x, 內 in 們 for d in self.數們(內) if d['種'] == '幾個' and re.fullmatch('[\\d./]+', d['值'])]
        if 數 and (not any((self.卡[內]['原'] in 原們 for _, 內 in 們))):
            raise 缺(f"跟 {self.卡[數[0][0]]['字']} 比，可是它的 {數[0][1]['字']} 數的是別的東西")
        return {**數[0][1], '誰': 數[0][0]} if len(數) == len(們) == 1 else None

    def 緊接的(self) -> list:
        標 = sorted(((self.字位[k], w.lower()) for k, w in self.字.items() if w.lower() in ('than', 'as')))
        標 = [x for x in 標 if x[1] == 'than'] or 標[1:]
        return [(號, w) for p, w in 標[-1:] for 號 in self.漏 if 號 in self.卡 and self.卡[號]['位'] == p + len(w) + 1]

    def 說個數(self, 號) -> bool:
        return 號 in self.個數

    def _拼(self, 塊們, 用=()) -> 名:
        塊們 = sorted(set(塊們))
        差們 = [b[0] - a[0] - len(a[1]) for a, b in zip(塊們, 塊們[1:])]
        起 = max((i + 1 for i, 差 in enumerate(差們) if 差 not in _隔), default=0)
        return 名(''.join((w + (_隔[差們[i]] if i < len(差們) else '') for i, (_, w) in enumerate(塊們) if i >= 起)), 塊們[起][0], 用=用)

    def _塊(self, 號) -> list:
        表, 卡 = (字表(), self.卡[號])
        原字 = {self.字位[k]: w for k, w in self.字.items()}
        塊 = [(卡['位'], 卡['字'])] + [(p, 原字.get(p, w)) for a, w, p in self.修 if a == 號 and 0 <= p < 卡['位'] and (p in self.名裡 or w.lower() not in 表['多'] + 表['少'] + 表['同']) and (w.lower() == 'same' or w.lower() not in 用處的字('指前面那個'))]
        for k, w in self.字.items():
            if self.字位[k] + len(w) + 4 == min(塊)[0] and w.lower() in 表['成組'] and (not 單位的字(w)):
                塊.insert(0, (self.字位[k], w))
        for 內, 線 in self.角們(號, '內'):
            if 線 == 'of' and 內 in self.卡 and (self.卡[內]['位'] > 卡['位']):
                塊 += self._塊(內)
        return 塊

    def 名(self, 號) -> 名:
        身 = self.正身(號)
        if 身 not in self.卡:
            raise 缺(f'「{self.字.get(身, 身)}」指哪一個，沒寫')
        卡 = self.卡[身]
        if 卡['型'] == '代':
            return 名(卡['字'], 卡['位'], 代=True)
        用 = []
        for 別 in (a for a in self.當 if a != 身 and a in self.卡 and (self.正身(a) == 身)):
            用 += self._塊(別) + [(self.卡[主]['位'], self.卡[主]['字']) for 主, _ in self.角們(別, '屬') if 主 in self.卡]
        return self._拼(self._塊(身), 用)

    def 全名(self, 號) -> 名:
        身 = self.正身(號)
        本, 主 = (self.名(身), self.一個(身, '屬') if 身 == 號 else None)
        if 主 not in self.卡 or 本.代:
            return 本
        return self._拼(self._塊(身) + (self._塊(主) if self.卡[主]['型'] != '代' else [(self.卡[主]['位'], self.卡[主]['字'])]), 本.用)

    def 端(self, 號, 數別的=False) -> 端:
        if 號 is None or 號 == '空' or 號 not in self.卡:
            raise 缺('有一邊沒寫是誰')
        表, 號 = (字表(), self.正身(號))
        卡 = self.卡[號]
        if 卡['原'] in 表['合起來'] and 卡['原'] not in 表['量名'] or {w.lower() for w in self.修們(號)} & {'average', 'combined'}:
            raise 缺(f"跟{卡['字']}比，要先算那個")
        if (數別的 or 卡['型'] in ('人', '代')) and 卡['原'] not in 表['量名'] and (卡['原'] not in 表['屬性名']) and (not self.說個數(號)):
            return 端(self.全名(號), None, None)
        主 = self.一個(號, '屬')
        關 = [a for a, b, 對, 線 in self.角 if b == '受' and 對 == 號 and 線.startswith('前面那個')]
        有主 = 主 or (self.一個(關[0], '主') if 關 else None)
        誰 = self.全名(有主) if 有主 in self.卡 else None
        if 卡['原'] in 表['量名']:
            內 = self.一個(號, '內')
            if not 內:
                return 端(誰, None, None) if 誰 else self._不清(號)
            裡 = self.端(內)
            return 端(誰 or (裡.誰 if 裡.物 else None), 裡.物 or 裡.誰, 裡.屬)
        if 卡['原'] in 表['屬性名']:
            誰 = 誰 or (self.名(內) if (內 := self.一個(號, '內')) else None)
            return 端(誰, None, 表['屬性名'][卡['原']]) if 誰 else self._不清(號)
        return 端(誰, self.名(號), None) if 誰 else 端(self.名(號), None, None)

    def _不清(self, 號):
        raise 缺(f"{self.卡[號]['字']} 是誰的，沒寫")

def _向(行, 詞們) -> tuple:
    表, 原們 = (字表(), {w.lower(): 行.原形[k] for k, w in 行.字.items()})
    for w in 詞們:
        低 = w.lower()
        原 = 原級(原們.get(低, 低))
        if any((w2.lower() == 低 and h in 行.卡 and 行.卡[h]['多'] and any((d['掛'] == h and d['種'] == '幾個' for d in 行.數)) for h, w2, _ in 行.修)) and '比多少' not in 字的用處(低) and (not any((b == '比' for _, b, *_ in 行.角))):
            continue
        if 低 in 表['多'] or 低 in 表['少']:
            return (1 if 低 in 表['多'] else -1, None)
        if 低 in 表['說幾歲才是比年紀'] and any((卡['原'] == 'year' for 卡 in 行.卡.values())):
            return (表['說幾歲才是比年紀'][低], '年齡')
        if 行.中文 and any((b == '比' for _, b, *_ in 行.角)) and (屬 := (表['屬性多'].get(原) or 表['屬性動'].get(原))):
            return (1, 屬)
        if 低 != 原 and 原 in 表['屬性多']:
            return (1, 表['屬性多'][原])
        if (低 != 原 or 行.中文) and 原 in 表['屬性少']:
            return (-1, 表['屬性少'][原])
    return (0, None)

def _用(行, 動, 屬):
    表, 原 = (字表(), 行.動[動]['原'])
    return 屬 or 表['屬性動'].get(原) or ('有' if 原 in 表['有'] or 行.類.get(動) == '是' else 原)

def _值(d) -> 名:
    return 名(d['值'], d['位'], d['字'])

def _負(v: 名) -> 名:
    return 名(v[1:] if v.startswith('-') else '-' + v, v.位, v.字)

def _說成數(行, d) -> bool:
    if '%' in d['字'] or 'percent' in d['字'].lower():
        return True
    if '/' not in d['值'] or '.' in d['字'] or (not any((行.級[k] == '比較' and 行.字位[k] == d['位'] + len(d['字']) + 1 for k in 行.字))):
        return False
    甲, _, 乙 = d['值'].partition('/')
    if int(甲) > int(乙) or 行.卡.get(d['掛'], {}).get('型') in ('度量', '容器', '時間', '錢'):
        raise 缺('多幾分之幾，還是多那麼一點，兩種都說得通')
    return True

def _只一個數(行, 們) -> dict:
    們 = [d for d in 們 if d['字'].lower() not in ('a', 'an', 'the')]
    if len(們) != 1:
        raise 缺('差多少沒寫，或有好幾個數')
    if '/' in 們[0]['字'] and (not 們[0]['字'].replace('/', '').isdigit()):
        raise 缺(f"{們[0]['字']} 這個數沒讀準")
    return 們[0]

def _一倍(行) -> 名:
    字們 = sorted(((行.字位[k], w) for k, w in 行.字.items()))
    for (_, 前), (p, 甲), (q, 乙) in zip([(-1, ''), *字們], 字們, 字們[1:]):
        if 甲.lower() == 'as' and q == p + 3:
            if 前.lower() in 字表()['倍字尾']:
                raise 缺('幾倍沒讀準')
            return 名('1', p, f'{甲} {乙}')
    同 = next(((p, w) for p, w in sorted([*字們, *((p, w) for _, w, p in 行.修)]) if w.lower() in 字表()['同']), None)
    if 同 is None:
        raise 缺('一樣多是哪幾個字說的，沒找到')
    return 名('1', *同)

def 是名目(字: str) -> bool:
    from .價錢 import 一筆錢
    return (w := 字.lower().split()[-1]) not in 字表()['屬性名'] and 一筆錢(w) == '是'

def _兩個名目(行, 甲, 乙, 物) -> tuple:
    名們 = [x.物 or x.誰 for x in (甲, 乙)]
    if any((n is None or n.代 for n in 名們)) or (物 is not None and 物 != '$' and (物.lower() not in ('dollar', 'dollars'))):
        return ()
    return tuple(名們) if 名們[0].lower() != 名們[1].lower() and all((是名目(n) for n in 名們)) else ()

def _成(行, 甲, 乙, 型, 值, 物, 用):
    if 用 == '有' and 型 in ('差', '倍') and (兩 := _兩個名目(行, 甲, 乙, 物)):
        return 比較(*兩, 型, 值, 物, '價錢')
    if 甲.屬 and 乙.屬 and (甲.屬 != 乙.屬):
        raise 缺('兩邊比的不是同一種量')
    if 甲.物 and 乙.物 and ((甲.誰 or '').lower() == (乙.誰 or '').lower()):
        return 比較(甲.誰, 乙.誰, 型, 值, 甲.物, 用, 乙.物)
    if 甲.誰 is None or 乙.誰 is None:
        raise 缺('甲或乙是誰，沒寫')
    if 甲.誰 == 乙.誰 and (not 甲.誰.代) and (not 行.有底):
        raise 缺(f'兩邊都是 {甲.誰}，分不開')
    return 比較(甲.誰, 乙.誰, 型, 值, 物 or 甲.物 or 乙.物, 甲.屬 or 乙.屬 or 用)

def _兩樣(行, 動, 主, 受, 乙) -> bool:
    乙卡 = 行.卡.get(乙, {})
    if 受 and 乙卡 and (乙卡['型'] != '代') and (not 乙卡['字'][:1].isupper()) and (not 行.角們(乙, '屬')) and 行.緊跟(乙):
        if 行.那裡有(動):
            return True
        if 主 and 乙卡['型'] != '人' and (乙卡['原'] == 行.卡[受]['原']):
            return True
        if 乙卡['多'] and 行.卡[受]['多'] and 主:
            主卡 = 行.卡[主]
            if not 主卡['多'] or 主卡['型'] == '代':
                return True
            if 主卡['位'] and 行.名(主).位 and (乙卡['型'] == 主卡['型']):
                raise 缺(f"{乙卡['字']} 是跟誰比還是跟什麼東西比，分不清")
    return bool(受 and 乙卡 and (乙卡['型'] != '代') and 乙卡['多'] and (not 行.角們(乙, '屬')) and (行.卡[受]['多'] or 行.卡[受]['字'].lower() == 行.卡[受]['原']) and (乙卡['原'] == 'ones' or 主 is None or (乙卡['型'] == 行.卡[受]['型'] and (行.卡[主]['型'] != 乙卡['型'] or not 行.卡[主]['多'])) or (not 行.卡[主]['多'] and 乙卡['型'] != '人')))

def _分段(行, 動) -> list:
    同 = [v for v in 行.動 if 行.動[v]['位'] == 行.動[動]['位']]
    對們 = dict.fromkeys(((v, x) for v in 同 for x, _ in 行.角們(v, '受') if x in 行.卡))
    起 = sorted(((min([d['位'] for d in 行.數們(x) if d['位'] <= 行.卡[x]['位']] + [行.卡[x]['位']]), x) for x in dict.fromkeys((x for _, x in 對們))))
    if len(起) < 2 or 起[0][0] <= 行.動[動]['位'] or len({p for p, _ in 起}) != len(起):
        return []
    頭, 出 = (起[0][0], [])
    for (a, x), b in zip(起, [p for p, _ in 起[1:]] + [10 ** 6]):
        if next((v for v, y in 對們 if y == x)) != 動:
            continue
        內 = lambda 位, a=a, b=b: 位 < 頭 or a <= 位 < b
        段 = copy.copy(行)
        卡外 = {號 for 號, c in 行.卡.items() if not 內(c['位'])}
        段.角 = [g for g in 行.角 if g[2] not in 卡外 and g[0] not in 卡外 and (not (g[0] == 動 and g[1] == '受' and (g[2] != x))) and (not (g[2] in 行.字位 and (not 內(行.字位[g[2]]))))]
        段.數 = [d for d in 行.數 if 內(d['位']) and (not (d['位'] < 頭 and d['位'] > 行.動[動]['位']))]
        段.字 = {號: w for 號, w in 行.字.items() if 內(行.字位[號])}
        段.漏 = [號 for 號 in 行.漏 if 號 not in 行.字位 or 內(行.字位[號])]
        段.比字 = [w for w in 段.字.values() if w in 行.比字]
        出.append(段)
    return 出

def _重說對不對(行, 動, 乙號) -> None:
    行.有底 = bool(_比的底(行, 動, 乙號))

def _比的底(行, 動, 乙號) -> tuple:
    if (寫 := 行.寫的數(動, [x for 角 in ('受', '量') for x, _ in 行.角們(動, 角)])):
        return ('寫的', 寫['字'], 寫['位'], ())
    表 = 字表()
    乙尾, 原 = (行.卡[乙號]['位'] + len(行.卡[乙號]['字']), 行.動[動]['原'])
    後 = sorted({(行.字位[k], w.lower()) for k, w in 行.字.items() if 行.字位[k] >= 乙尾} | {(v['位'], v['字'].lower()) for v in 行.動.values() if v['位'] >= 乙尾})
    if not 後 or 後[0][0] > 乙尾 + 1:
        return ()
    後 = sorted({*後, *((c['位'], c['字'].lower()) for c in 行.卡.values() if c['位'] > 後[0][0])})
    (位, 頭), 餘 = (後[0], 後[1:])
    重 = 表['重說'].get(頭)
    if 重 in ('do', 原) or (重 in 表['有'] and 原 in 表['有']):
        return ()
    別 = next((v['原'] for v in 行.動.values() if v['位'] == 位), None)
    if 重 is None and 別 in (None, 原, *表['有']):
        return ()
    if 原 in (*表['有'], 'be') or 重 not in (None, *表['有']):
        raise 缺(f"前面是 {行.動[動]['字']}，後面是 {頭}，比的不是同一件事")
    if 重 is None:
        if 餘:
            raise 缺(f'跟 {頭} 的哪一次比，沒讀清楚')
        return ('那件', 頭, 位, 後)
    餘字 = [w for _, w in 餘 if w not in ('at', 'the')]
    if not 餘字 or 餘字 == ['left']:
        return ('手上', 餘字[0] if 餘字 else 頭, 餘[-1][0] if 餘字 else 位, 後)
    if len(餘字) == 1 and 餘字[0] in 表['最初']:
        return ('最初', 餘字[0], 餘[-1][0], 後)
    raise 缺(f"跟哪時候手上有的比，沒讀清楚：{' '.join((w for _, w in 後))}")

def 超過什麼(字: str) -> str:
    低 = 字.lower()
    動 = 詞形.查動詞(低[3:]) if 低.startswith('out') and len(低) > 5 else None
    return 動['原形'] if 動 and 動['形'] in ('原', '三', '過') else ''

def _一動(行, 動) -> 比較 | None:
    表, 原 = (字表(), 行.動[動]['原'])
    主們, 受 = ([x for x, _ in 行.角們(動, '主') if x in 行.卡], [x for x, _ in 行.角們(動, '受') if x in 行.卡])
    主們 = list(dict.fromkeys((行.正身(x) for x in 主們)))
    if 行.盡量(動):
        return None
    if len(主們) == 1 and (得 := 倍再加減.看(行, 動, lambda w: _向(行, w)[0])):
        乙, 倍, 差, 向, 物 = 得
        差 = _值(差) if 向 > 0 else _負(_值(差))
        return 比較(行.端(主們[0], True).誰, 行.端(乙, True).誰 if 乙 else None, *(('倍差', (_值(倍), 差)) if 倍 else ('差', 差)), 行.名(物) if 物 else None, _用(行, 動, None))
    if 'as' in 行.段字(動) and any((w.lower() in ('plus', 'minus') and 行.字位[k] > 行.動[動]['位'] for k, w in 行.字.items())):
        raise 缺('後面還有再加減，沒讀準')
    if len(set(受)) > 1:
        if not 行.角們(動, '比') and (not {'than', 'as'} & 行.段字(動)) and (_用(行, 動, None) not in ('有', '年齡', '重')):
            return None
        raise 缺(f'受有 {len(set(受))} 個，不知道是哪個')
    受 = 受[0] if 受 else None
    樣 = [行.字.get(x, '') for x, _ in 行.角們(動, '樣')]
    樣卡 = next((x for x, _ in 行.角們(動, '樣') if x in 行.卡), None)
    if 動 == 行.指前 and 受 is None and 樣卡 and (行.卡[樣卡]['型'] not in ('人', '代', '度量', '時間', '錢')):
        受, 樣卡 = (樣卡, None)
    比們 = [(行.正身(x), 線) for x, 線 in 行.角們(動, '比') if x in 行.卡 or x not in 行.字]
    if not 比們 and 原 not in 表['拿來比']:
        比們 = [(對, 'than') for 別, 值 in 行.動.items() if 值['原'] in 表['拿來比'] for 角 in ('到', '帶') for 對, _ in 行.角們(別, 角)]
        比們 = 比們 or 行.緊接的()
    比字 = [*行.修們(受 or ''), *樣, *行.修們(動), *(行.字.get(x, '') for x, _ in 行.角們(動, '受') if x not in 行.卡)]
    if 比們 and (not _向(行, 比字)[0]) and (len((漏 := [行.字[x] for x in 行.漏 if _向(行, [行.字.get(x, '')])[0]])) == 1):
        比字 += 漏
    if 比們 and (not _向(行, 比字)[0]) and (len(行.比字) == 1) and any((線 == 'than' for _, 線 in 比們)):
        比字 += 行.比字
    if 受 is None and 比們 and any((線.lower() == 'as' for _, 線 in 比們)) and {'many', 'much'} & 行.段字(動):
        乙位們 = [行.卡[x]['位'] for x, 線 in 比們 if 線.lower() == 'as' and x in 行.卡]
        as位 = sorted((行.字位[k] for k, w in 行.字.items() if w.lower() == 'as' and 行.動[動]['位'] < 行.字位[k] < (乙位們[0] if 乙位們 else -1)))
        if len(as位) >= 2 and len((夾 := [h for h in 行.漏 if h in 行.卡 and as位[0] < 行.卡[h]['位'] < as位[-1]])) == 1:
            受 = 夾[0]
    if len(比們) == 1 and 比們[0][0] in 行.卡 and (not _向(行, 比字)[0]):
        中 = [w for k, w in 行.字.items() if 行.動[動]['位'] < 行.字位[k] < 行.卡[比們[0][0]]['位'] and 行.級[k] == '比較']
        比字 += 中 if len(中) == 1 else []
    if not 比們 and (not 受):
        比字 += [w for x, _ in 行.角們(動, '受') if x not in 行.卡 for w in 行.修們(x) if _向(行, [w])[0] < 0]
    if not 比們 and (not 受) and (len((久 := [x for x, _ in 行.角們(動, '久') if x in 行.卡])) == 1) and (_向(行, 行.修們(久[0]))[0] < 0):
        受, 比字 = (久[0], 比字 + 行.修們(久[0]))
    if not 比們 and (not 受) and _合起來說(行, 動) and (len((量 := [x for x, _ in 行.角們(動, '量') if x in 行.卡])) == 1):
        比字 += 行.修們(量[0])
    向, 屬 = _向(行, 比字)
    if 向 and 屬 is None and (高 := next((表[k][w.lower()] for w in 樣 for k in ('屬性多', '屬性少') if w.lower() in 表[k]), None)):
        屬, 向 = (高, 向 * (-1 if any((w.lower() in 表['屬性少'] for w in 樣)) else 1))
    if 行.中文 and 屬 is None and 受 and (行.卡[受]['原'] in 表['屬性名']) and any((d['種'] == '倍' and d['掛'] == 受 for d in 行.數)):
        屬 = 表['屬性名'][行.卡[受]['原']]
    字們 = 行.段字(動)
    多字 = bool(字們 & {'many', 'much'})
    if 原 == 'equal' and 受 and (行.卡[受]['原'] in 表['量名']) and (len(主們) == 2):
        人們, 東們 = ([x for x in 主們 if 行.卡[x]['型'] in ('人', '代')], [x for x in 主們 if 行.說個數(x)])
        有主 = 行.一個(受, '屬')
        return 比較(行.名(人們[0]), 行.名(有主), '倍', 名('1', 行.動[動]['位'], 行.動[動]['字']), 行.名(東們[0]), '有') if len(人們) == len(東們) == 1 and 有主 in 行.卡 else None
    裡面的 = 超過什麼(行.動[動]['字']) if 受 in 行.卡 and 原 not in 表['超過'] else ''
    if 原 in 表['超過'] + 表['落後'] or 裡面的:
        人們, 東們 = ([x for x in 主們 if 行.卡[x]['型'] in ('人', '代')], [x for x in 主們 if 行.卡[x]['型'] not in ('人', '代')])
        甲 = 端(行.名(人們[0]), 行.名(東們[0]), None) if len(人們) == len(東們) == 1 else 行.端(行.一個(動, '主'))
        乙 = 行.端(受)
        餘 = [d for d in 行.數 if d['位'] > max(行.動[動]['位'], 行.卡[受]['位'])]
        d = _只一個數(行, 餘)
        主 = 行.一個(動, '主')
        if 主 in 行.卡 and 行.說個數(主) and 行.說個數(受) and (not 行.角們(主, '屬') + 行.角們(受, '屬')) and (not any((x.物 for x in (甲, 乙)))) and (d['掛'] not in 行.卡):
            return 比較(None, None, '差', _負(_值(d)) if 原 in 表['落後'] else _值(d), 行.名(主), '有', 行.名(受))
        return _成(行, 甲, 乙, '差', _負(_值(d)) if 原 in 表['落後'] else _值(d), 行.名(d['掛']) if d['掛'] in 行.卡 and 行.卡[d['掛']]['位'] > d['位'] else None, 表['屬性動'].get(裡面的, 裡面的 or '有'))
    if 比們 and 原 == 'do' and (not 受):
        raise 缺('as Tom does 那段，比掛在 does 上，沒回到前面的動作')
    if (指 := _跟那個數比(行, 動, 主們, 受)):
        return 指
    寫的 = 行.寫的數(動, [受, *(x for x, _ in 行.角們(動, '量'))])
    if 寫的:
        比們 = [(寫的['誰'], 線) for _, 線 in 比們]
    if 向 and len(行.數) == 1 and (行.數[0]['種'] == '倍') and any((行.數[0]['掛'] == x for x, _ in 行.角們(動, '樣'))):
        向 = 0
    if 比們:
        if not 向 and all((線 == 'than' for _, 線 in 比們)) and (原 not in 表['拿來比']) and any((值['原'] in 表['拿來比'] for 值 in 行.動.values())):
            比們 = [(x, 'as') for x, _ in 比們]
        哪種 = lambda 線: w if (w := (線.split() or [''])[0].lower()) in ('than', 'as') else 'than' if 向 else 'as'
        if 行.中文 and any((d['種'] == '倍' and d['掛'] in 主們 for d in 行.數)):
            哪種 = lambda 線: 'as'
        than, as_ = ([x for x, 線 in 比們 if 哪種(線) == 'than'], [x for x, 線 in 比們 if 哪種(線) == 'as'])
        主 = 主們[0] if len(主們) == 1 and (not 行.那裡有(動)) else None
        if len(主們) > 1:
            raise 缺('好幾個人一起比，是各自還是合起來，沒說')
        for x in than + as_:
            if x in 行.卡:
                _重說對不對(行, 動, x)
        if as_ and 向 and any((d['種'] == '倍' for d in 行.數)):
            if len(as_) != 1:
                raise 缺('疊兩層的比較沒看懂')
            實數 = [d for d in 行.數 if d['字'].lower() not in 用處的字('一個')]
            倍們 = [d for d in 實數 if d['種'] == '倍']
            差們 = [d for d in 實數 if d['種'] != '倍' and (d['種'] == '省略' or d['掛'] in (受, *[x for x, _ in 行.角們(動, '量')]) or 行.卡.get(d['掛'], {}).get('型') in ('時間', '度量', '錢'))]
            if len(倍們) != 1 or len(差們) != 1 or len(實數) != 2 or (差們[0]['位'] > 倍們[0]['位'] and (not 行.中文)):
                raise 缺('疊兩層，倍和差的數沒對上')
            值 = (_值(倍們[0]), _值(差們[0]) if 向 > 0 else _負(_值(差們[0])))
            if 行.中文 and 主 and 行.端(主).物 and 行.端(主).誰 and (受 in 行.卡) and (行.卡[受]['型'] == '代'):
                return 比較(行.端(主).誰, 行.端(as_[0]).誰, '倍差', 值, 行.端(主).物, _用(行, 動, 屬))
            if _兩樣(行, 動, 主, 受, as_[0]):
                人 = 行.端(主, True).誰 if 主 else None
                return 比較(人, 人, '倍差', 值, 行.名(受), _用(行, 動, 屬), 行.名(as_[0]))
            return _成(行, 行.端(主, 受 is not None), 行.端(as_[0], 受 is not None), '倍差', 值, 行.名(受) if 受 else 行.名(差們[0]['掛']) if 差們[0]['掛'] in 行.卡 and 行.卡[差們[0]['掛']]['型'] in ('時間', '度量', '錢') else None, _用(行, 動, 屬))
        if len(than) + len(as_) != 1:
            raise 缺('跟誰比有好幾個')
        乙號 = (than or as_)[0]
        倍 = [d for d in 行.數們(乙號) if d['種'] == '倍' or (d['種'] == '幾個' and d['字'].lower() in 倍數詞)] if than and 乙號 in 行.卡 else []
        if 倍:
            差們 = [d for d in 行.數 if d not in 倍 and d['掛'] in (受, *[x for x, _ in 行.角們(動, '量')])]
            別種 = 受 in 行.卡 and 行.卡[乙號]['型'] != '代' and (not 行.卡[乙號]['字'][:1].isupper()) and 行.卡[乙號]['多'] and (行.卡[乙號]['原'] != 行.卡[受]['原'] or (' ' in 行.名(乙號) and 行.名(乙號).lower() != 行.名(受).lower())) and (行.卡[乙號]['型'] not in ('人', '一群人'))
            別人 = [x for x, _ in 行.角們(乙號, '屬') if x in 行.卡 and 行.卡[x]['型'] != '代' and (主 is None or 行.卡[x]['原'] != 行.卡.get(主, {}).get('原'))]
            實數 = [d for d in 行.數 if d['字'].lower() not in 用處的字('一個')]
            if 別種 and (not 別人) and 向 and (len(實數) == 2) and (len(差們) == 1) and (差們[0]['位'] < 倍[0]['位']) and ('/' not in 差們[0]['值']):
                人 = 行.端(主, True).誰 if 主 else None
                return 比較(人, 人, '倍差', (_值(倍[0]), _值(差們[0]) if 向 > 0 else _負(_值(差們[0]))), 行.名(受), _用(行, 動, 屬), 行.名(乙號))
            if not 向 or 主 is None or len(實數) != 2 or (len(差們) != 1) or (差們[0]['位'] > 倍[0]['位']) or ('/' in 差們[0]['值']):
                raise 缺('than 後面又有一個數，疊兩層沒接好')
            乙 = 行.端(乙號, 受 is not None or 屬 is not None)
            return _成(行, 行.端(主, True), 乙, '倍差', (_值(倍[0]), _值(差們[0]) if 向 > 0 else _負(_值(差們[0]))), 行.名(受) if 受 else None, _用(行, 動, 屬))
        if 乙號 not in 行.卡 or any((d['種'] == '幾個' and d['字'].lower() not in ('a', 'an') for d in 行.數們(乙號))):
            return None
        量們 = [x for x, _ in 行.角們(動, '量')]
        物 = 行.名(受) if 受 else next((行.名(x) for x in 量們 if x in 行.卡 and 行.卡[x]['型'] not in ('錢', '度量', '時間')), None)
        if than:
            if not 向:
                raise 缺('看到 than，沒看到比多還是比少')
            動位, 乙位 = (行.動[動]['位'], 行.卡[乙號]['位'])
            數們 = [d for d in 行.數 if d['掛'] in (受, *量們)] or [d for d in 行.數 if 動位 < d['位'] < 乙位 and (d['種'] == '省略' or d['掛'] not in 行.卡 or 行.卡[d['掛']]['型'] in ('錢', '度量', '時間'))]
            if not 數們 and len(行.數) == 1 and (行.數[0]['種'] == '省略'):
                數們 = 行.數
            主比 = False
            if not 數們 and 主 is not None and 行.卡[主]['多'] and 行.卡[乙號]['多'] and (not 行.角們(主, '屬') + 行.角們(乙號, '屬')) and (受 is None or not any((d['掛'] == 受 for d in 行.數))):
                數們 = [d for d in 行.數 if d['掛'] == 主 and d['位'] < 乙位]
                主比 = bool(數們)
            if any((d not in 數們 and 動位 < d['位'] < 乙位 and (d['字'].lower() not in ('a', 'an')) for d in 行.數)):
                raise 缺('than 後面又有一個數，疊兩層沒接好')
            倍多 = any((d['種'] == '倍' or (d['值'] == 'x' and any((w.lower() == 'times' and 行.字位[k] == d['位'] + len(d['字']) + 1 for k, w in 行.字.items()))) for d in 數們))
            if 倍多 and 向 < 0:
                return None
            d = _只一個數(行, 數們)
            單 = 行.名(d['掛']) if d['掛'] in 行.卡 else None
            型, 值 = ('倍', _值(d)) if 倍多 else ('多成' if 向 > 0 else '少成', _值(d)) if _說成數(行, d) else ('差', _值(d) if 向 > 0 else _負(_值(d)))
        else:
            數們 = [d for d in 行.數 if d['種'] == '倍' and d['掛'] == 受] or [d for d in 行.數 if d['種'] == '倍' or d['種'] == '省略' or (d['掛'] == 受 and (d['乘'] or '/' in d['值']))]
            if len(數們) > 1:
                數們 = [d for d in 數們 if 行.動[動]['位'] < d['位'] < 行.卡[乙號]['位']]
            屬們 = [表['屬性多'][w] for w in map(str.lower, [*樣, *行.修們(動)]) if w in 表['屬性多']]
            if 原 in ('be', '是') and 屬 is None and (not 屬們) and (not 樣) and (len(行.數) == 1) and (行.數[0]['種'] == '倍') and _中文兩種東西(行, 主, 乙號):
                return 比較(None, None, '倍', _值(行.數[0]), 行.名(主), '有', 行.名(乙號))
            if not 多字 and (not 屬們) and (not any((d['種'] == '倍' and d['掛'] == 受 for d in 數們))) and (not 行.說個數(受)) and (not any((w.lower() in 表['同'] for w in 比字 + 行.修們(受 or '')))):
                return None
            型, 值, 屬 = ('倍', _值(_只一個數(行, 數們)) if 數們 else _一倍(行), 屬 or (屬們[0] if 屬們 else None))
            單 = next((行.名(d['掛']) for d in 數們 if d['掛'] in 行.卡 and 行.卡[d['掛']]['型'] in ('度量', '時間')), None)
        if 行.卡[乙號]['型'] == '時間' and 行.卡[乙號]['字'].islower() and (行.卡[乙號]['原'] not in (*表['屬性名'], *_哪天的字())) and (not 哪一次(' '.join([*行.修們(乙號), 行.卡[乙號]['字']]))) and (主 is None or 行.卡[主]['型'] != '時間'):
            raise 缺(f"還沒有寫法：兩個時間比 {行.卡[乙號]['字']}")
        if 寫的:
            if 主 is None or 屬 is not None:
                raise 缺('跟寫出來的數比，還只會比有幾個、做了幾個')
            return 比較(行.端(主, True).誰, 行.名(乙號), 型, 值, 物 or 單, _用(行, 動, 屬))
        if than and 主比:
            return 比較(None, None, 型, 值, 行.名(主), _用(行, 動, 屬), 行.名(乙號))
        兩個地方 = 行.那裡有(動) and len(主們) == 1 and (主們[0] != 乙號) and (not 行.緊跟(乙號)) and (行.卡[主們[0]]['多'] == 行.卡[乙號]['多'])
        if not 兩個地方 and _兩樣(行, 動, 主, 受, 乙號):
            人 = 行.端(主, True).誰 if 主 else None
            return 比較(人, 人, 型, 值, 物, _用(行, 動, 屬), 行.名(乙號) if 行.卡[乙號]['原'] != 'ones' else 名(' '.join([*行.修們(乙號), 行.卡[受]['字']]), 行.名(乙號).位, str(行.名(乙號))))
        if 主 is None and 受 and 行.那裡有(動) and (len(主們) == 1) and (主們[0] != 乙號) and (兩個地方 or 行.卡[主們[0]]['型'] == 行.卡[乙號]['型'] or (not any((行.卡[x]['多'] or 行.卡[x]['型'] in ('人', '動物', '度量', '錢') for x in (主們[0], 乙號)))) or (行.卡[乙號]['型'] == '時間') or (行.中文 and '度量' not in (行.卡[主們[0]]['型'], 行.卡[乙號]['型']))):
            主 = 主們[0]
        if 主 is None:
            raise 缺('誰在比，沒寫')
        if 行.卡[乙號]['型'] == '錢' and 行.卡[主]['型'] != '錢' and (屬 is None):
            raise 缺('跟誰的錢比，還是跟誰比，分不清')
        if as_ and 原 == 'be' and 多字 and 行.卡[主]['多'] and 行.卡[乙號]['多'] and (not 行.角們(主, '屬') + 行.角們(乙號, '屬')):
            return 比較(None, None, 型, 值, 行.名(主), '有', 行.名(乙號))
        if 行.說個數(主) and 行.說個數(乙號) and (not 行.角們(主, '屬') + 行.角們(乙號, '屬')):
            return 比較(None, None, 型, 值, 行.名(主), '有', 行.名(乙號))
        數別的 = 受 is not None or 屬 is not None or 原 != 'be'
        甲, 乙 = (行.端(主, 數別的), 行.端(乙號, 數別的))
        if 物 in ('times', 'time'):
            raise 缺('比的是什麼，沒讀準')
        if 甲.屬 and (not 乙.屬):
            乙 = 端(乙.誰, None, 甲.屬)
        return _成(行, 甲, 乙, 型, 值, 物 or 單, _用(行, 動, 屬))
    同 = [x for x in (受, 樣卡) if x and (any((w.lower() in 表['同'] for w in 行.修們(x))) and 行.卡[x]['原'] in 表['量名'] or (行.說個數(x) and any((行.字.get(w, '').lower() in 表['同'] for w in 行.漏))) or (行.說個數(x) and any((w.lower() in 表['同'] for w in 行.修們(x)))))]
    if 同:
        if len(主們) != 2:
            raise 缺('一樣多，跟誰一樣沒寫')
        return 比較(行.名(主們[0]), 行.名(主們[1]), '倍', _一倍(行), 行.名(同[0]) if 行.說個數(同[0]) else 行.端(同[0]).物 or 行.端(同[0]).誰, _用(行, 動, None))
    if 原 == 'be' and (not 樣卡):
        樣卡 = next((d['掛'] for d in 行.數 if d['種'] == '其中' and d['掛'] in 行.卡 and (d['字'] in 樣)), None)
    if any((對 == 受 and 線.startswith('前面那個') for 對, 線 in 行.角們(動, '受'))):
        return None
    對 = 樣卡 if 原 == 'be' else 受
    主人 = [x for x, _ in 行.角們(對 or '', '屬')]
    if 原 in 表['屬性動'] and 受 and (len(主們) == 1) and (表['屬性名'].get(行.卡[受]['原']) == 表['屬性動'][原]) and ((別 := (行.一個(受, '內') or 行.一個(受, '屬'))) in 行.卡) and (行.卡[別]['型'] != '代'):
        主卡, 比的 = (行.卡[主們[0]], [d for d in 行.數們(受) if d['種'] in ('倍', '其中')])
        別的數 = [d for d in 行.數 if d not in 比的 and d['字'].lower() not in ('a', 'an') and (not (d['值'] == '1' and d['掛'] == 別))]
        if 向 or len(比的) != 1 or 別的數 or (行.卡[別]['原'].lower() == 主卡['原'].lower()) or (行.卡[別]['型'] == '時間') or (主卡['型'] == '度量'):
            raise 缺('跟哪個價錢比，沒讀準')
        甲, 乙 = (行.端(主們[0], True), 行.端(受))
        return 比較(甲.誰, 乙.誰, '倍', _值(比的[0]), None, 乙.屬)
    同事 = [k for k, v in 行.動.items() if k != 動 and v['原'] == 原 and any((x == 對 and 線.startswith('前面那個') for x, 線 in 行.角們(k, '受')))]
    倍們 = [d for d in 行.數 if d['種'] == '倍' and d['掛'] in (對, *主人) or (d['字'].lower() in 倍數詞 and d['掛'] in (對, '')) or (同事 and d['種'] == '其中' and (d['掛'] == 對) and d['乘'])] if 對 else []
    if 對 and 倍們 and (len(主們) == 1) and (not (多字 and 'as' in 字們)):
        if 行.說個數(主們[0]) and 行.說個數(對) and (not 行.角們(主們[0], '屬') + 主人) and (len(倍們) == len(行.數)):
            return 比較(None, None, '倍', _值(倍們[0]), 行.名(主們[0]), '有', 行.名(對))
        if 對 == 受 and 行.卡[受]['原'] in 表['量名'] and {'that', 'this'} & {w.lower() for w in 行.修們(受)} and (len(倍們) == 1) and (not 向) and (not 行.角們(受, '屬')) and (倍們[0]['位'] > 行.動[動]['位']):
            return 比較(行.端(主們[0], True).誰, None, '倍', _值(倍們[0]), None, _用(行, 動, None))
        甲, 乙 = (行.端(主們[0], 原 != 'be'), 行.端(對))
        if 甲.物 and 乙.屬 and (not 甲.屬):
            raise 缺('前面比的是東西，後面比的是大小')
        if 原 != 'be' and (not (乙.誰 and 乙.物 and all((線 == 'has' for _, 線 in 行.角們(對, '屬'))))):
            return None
        if not 甲.物 and (not 甲.屬) and 乙.物 and (原 == 'be'):
            raise 缺('前面那邊比的是什麼量，沒寫')
        if 甲.物 and (not 乙.物) and (not 乙.屬) and 甲.誰:
            乙 = 端(乙.誰, 甲.物, None)
        if 甲.誰 and 乙.誰 and (not (甲.物 or 甲.屬 or 乙.物 or 乙.屬)):
            raise 缺('比的是什麼量，沒寫')
        if 甲.誰 and (not 甲.物) and (not 甲.屬) and (行.卡[主們[0]]['原'] in 表['量名']):
            甲, 乙 = (端(None, 甲.誰, None), 端(None, 乙.誰, None) if not 乙.物 else 乙)
        倍 = _值(_只一個數(行, 倍們))
        另 = [d for d in 行.數 if d not in 倍們 and (d['掛'] == 對 or d['種'] == '省略')]
        漏 = [(x, 行.字[x]) for x in 行.漏 if _向(行, [行.字.get(x, '')])[0]]
        if not 向 and len(漏) == 1 and (len(行.數) == 2) and (len((另 := [d for d in 行.數 if d not in 倍們])) == 1) and (另[0]['位'] < 行.字位.get(漏[0][0], -1) < 倍們[0]['位']):
            向 = _向(行, [漏[0][1]])[0]
        elif not 向 and _向(行, 行.段字(動, 全=True))[0]:
            raise 缺('還有一個比較的字，不知道跟誰比')
        if 向 or 另:
            if not 向 or len(另) != 1:
                raise 缺('幾倍旁邊還有一個數，不知道做什麼用')
            return _成(行, 甲, 乙, '倍差', (倍, _值(另[0]) if 向 > 0 else _負(_值(另[0]))), None, _用(行, 動, None))
        return _成(行, 甲, 乙, '倍', 倍, None, _用(行, 動, None))
    if (結 := _沒寫跟誰(行, 動, 主們, 受, 樣, 向, 屬, 比字)):
        return 結
    if 向 and any((d['掛'] in (受, '') for d in 行.數)) and 行.漏 and ('than' in 字們):
        raise 缺(f"有 {'、'.join(比字)}，跟誰比那段基本行沒接上")
    return None

def _那個(行, 動) -> str:
    那 = {x for 角 in ('比', '受') for x, _ in 行.角們(動, 角) if x in 行.那堆 or (x not in 行.卡 and '那個數' in 字的用處(行.字.get(x, '').lower()))}
    那 = 那 or {h for h in 行.那堆 if h in 行.漏} or {k for k, w in 行.字.items() if (w.lower() in 字表()['量名'] or (w.lower() in 倍再加減.句型字 and w.lower() not in ('plus', 'minus'))) and 行.字位[k] > 行.動[動]['位'] and (k not in {x for x, _ in 行.角們(動, '共')}) and (not any((位 == 行.字位[k] for _, 位, _ in 行.量字)))}
    return 那.pop() if len(那) == 1 else ''

def _跟那個數比(行, 動, 主們, 受) -> 比較 | None:
    那 = _那個(行, 動)
    if len(主們) != 1 or not 那:
        return None
    受, 那位, 誰的 = (None if 受 in 行.那堆 else 受, 行.卡[那]['位'] if 那 in 行.卡 else 行.字位[那], 行.那堆.get(那))
    if 誰的 and 誰的 not in 行.卡:
        return None
    向 = _向(行, [w for k, w in 行.字.items() if 行.動[動]['位'] < 行.字位[k] < 那位])[0]
    全數 = [d for d in 行.數 if d['掛'] not in 主們 or '一個' not in 字的用處(d['字'].lower())]
    們 = [d for d in 全數 if 行.動[動]['位'] < d['位'] < 那位]
    倍們 = [d for d in 們 if d['種'] == '倍' or d['字'].lower() in 倍數詞]
    差們 = [d for d in 們 if d not in 倍們]
    if len(們) != len(全數) or len(倍們) > 1 or len(差們) > 1 or (not 們) or (bool(差們) != bool(向)):
        return None
    差 = (_值(差們[0]) if 向 > 0 else _負(_值(差們[0]))) if 差們 else None
    型, 值 = ('倍差', (_值(倍們[0]), 差)) if 倍們 and 差 else ('差', 差) if 差 else ('倍', _值(倍們[0]))
    單 = 受 or next((d['掛'] for d in 差們 if 行.卡.get(d['掛'], {}).get('型') == '度量'), None)
    return 比較(行.端(主們[0], True).誰, 行.端(誰的, True).誰 if 誰的 else None, 型, 值, 行.名(單) if 單 else None, _用(行, 動, None))

def _中文兩種東西(行, 主, 乙號) -> bool:
    return 行.中文 and 主 in 行.卡 and (乙號 in 行.卡) and all((行.卡[x]['型'] in ('動物', '東西', '食物', '植物', '車') for x in (主, 乙號))) and (not 行.角們(主, '屬') + 行.角們(乙號, '屬'))

def _合起來說(行, 動) -> str:
    return next((x for x, _ in 行.角們(動, '共') if x not in 行.卡), '') or next((k for k, w in 行.字.items() if w.lower() in 字表()['合起來說'] and 行.字位[k] > 行.動[動]['位']), '')

def _沒寫跟誰(行, 動, 主們, 受, 樣, 向, 屬, 比字):
    表, 用, 字們 = (字表(), _用(行, 動, 屬), 行.段字(動))
    if len(主們) != 1 or 'than' in 字們:
        return None
    屬們 = [表['屬性多'][w] for w in map(str.lower, 樣) if w in 表['屬性多']]
    多少 = 'as' in 字們 and (字們 & {'many', 'much'} or 屬們)
    甲, 量們 = (行.端(主們[0], True).誰, [x for x, _ in 行.角們(動, '量') if x in 行.卡])
    物 = 行.名(受) if 受 else None
    有的數 = [d for d in 行.數 if '一個' not in 字的用處(d['字'].lower()) or d['掛'] != 主們[0]]
    if 多少:
        if 行.段字(動, 全=True).count('as') != 1:
            raise 缺('as 後面跟誰比，基本行沒接上')
        們 = [d for d in 行.數 if d['種'] == '倍' or (d['掛'] == 受 and (d['乘'] or '/' in d['值']))]
        if len(們) != len(有的數):
            return None
        return 比較(甲, None, '倍', _值(_只一個數(行, 們)) if 們 else _一倍(行), 物, 屬們[0] if 屬們 and (not 物) else 用)
    if 向 and 用 == '有' and 受 and 行.角們(受, '處'):
        raise 缺('另外還有這幾個，還是比誰多這幾個，沒說')
    換時候 = 向 < 0 and 用 not in ('有', '年齡', '重') and bool([x for x, _ in 行.角們(動, '到') if x in 行.卡]) or (向 < 0 and 用 not in ('有', '年齡', '重') and any((對 in 行.卡 and ({*行.名(對).lower().split()} & {*_哪天的字()} or 哪一次(行.名(對))) for 對, _ in 行.角們(動, '時')))) or bool(向 and 屬 in 表['一趟的屬性'] and 量們 and (not 受))
    段長 = [x for x, 依 in 行.角們(動, '量') + 行.角們(動, '受') if x in 行.卡 and 行.卡[x]['型'] == '度量']
    換一個走 = bool(向) and (行.類.get(動) == '移動' or (行.類.get(動) == '做' and any((單位換算.倍(行.卡[x]['原'], 'meters') for x in 段長)))) and (主們[0] in 行.另一個) and (len(段長) == 1)
    if 向 and (用 in ('有', '年齡', '重') or 換一個走 or _合起來說(行, 動)) or 換時候:
        數們 = [d for d in 有的數 if not 換時候 or '一個' not in 字的用處(d['字'].lower()) or d['掛'] in (受, *量們)]
        們 = [d for d in 數們 if d['掛'] in (受, *量們, '') or d['種'] == '省略']
        if len(們) != 1 or len(數們) != 1 or 們[0]['種'] == '倍':
            return None
        d, 值 = (們[0], _值(們[0]))
        物 = 物 or (行.名(量們[0]) if 量們 else None)
        if 用 != '有' and (not 物):
            return None
        if 行.說個數(主們[0]) and (not 物) and (not 行.角們(主們[0], '屬')):
            return 比較(None, None, '差', 值 if 向 > 0 else _負(值), 行.名(主們[0]), '有')
        return 比較(甲, None, '多成' if 向 > 0 else '少成', 值, 物, 用) if _說成數(行, d) else 比較(甲, None, '差', 值 if 向 > 0 else _負(值), 物, 用)
    return None

def _跑(行們) -> tuple:
    行, 出, 因 = (看得到的(行們), [], [])
    for 動, 值 in 行.動.items():
        幾年後 = 值['發生'] == '還沒' and any((行.卡.get(x, {}).get('型') == '時間' for x, _ in 行.角們(動, '久') + [y for y in 行.角們(動, '時') if '往後' in 字的用處(y[1])]))
        if 值['發生'] not in ('發生', '沒說') and (not 幾年後):
            continue
        for 段 in ([行] if 倍再加減.看(行, 動, lambda w: _向(行, w)[0]) else []) or _分段(行, 動) or [行]:
            try:
                if (x := _一動(段, 動)) and (not 幾年後 or x.用 == '年齡') and (x not in [y for _, y in 出]):
                    出.append((動, x))
            except 缺 as e:
                因.append(str(e))
    return (出, 因)

def 看(行們) -> list:
    return [x for _, x in _跑(行們)[0]]

def 為什麼(行們) -> list:
    return _跑(行們)[1]

def _有比較的字(行) -> bool:
    表 = 字表()
    return bool({w.lower() for w in 行.字.values()} & {*表['多'], *表['少'], *表['同'], *表['倍字尾'], 'than', 'as'} or 行.比字 or any((d['種'] == '倍' for d in 行.數)) or any((v['原'] in 表['超過'] + 表['拿來比'] + 表['同'] for v in 行.動.values())))

def 讀(行們: list) -> list:
    件們, 因 = _跑(行們)
    if not 件們 and (not (因 and _有比較的字(看得到的(行們)))):
        return []
    if 因:
        return [語.行('不懂', 我, 因[0], '')]
    行 = 看得到的(行們)
    件們 = [(動, x) for 動, x in 件們 if not _又多幾個(行, 動, x)]
    if not 件們:
        return []
    try:
        回 = [r for k, (動, x) in enumerate(sorted(件們, key=lambda y: 行.動[y[0]]['位']), 1) for r in _成行(行, k, 動, x)]
    except 缺 as e:
        return [語.行('不懂', 我, str(e), '')]
    for 號, 為 in 行.疑:
        if (憑 := _憑什麼(行, [x for _, x in 件們], 號, 為)):
            回 += [語.行('清', 號, 為, 我), 語.行('憑', 號, 為, 憑, 我)]
    return 回

def _又多幾個(行, 動, x) -> bool:
    if x.乙 is not None or x.型 != '差':
        return False
    前面 = {d['掛'] for d in 行.數 if d['種'] == '幾個' and d['位'] < getattr(x.值, '位', -1)}
    return any((行.名(主) == x.甲 and 前面 & {對 for 對, _ in 行.角們(別, '受')} for 別 in 行.動 for 主, _ in 行.角們(別, '主') if 主 in 行.卡))

def _憑什麼(行, 們, 號, 為) -> str:
    if not _說清了(行, 們, 號, 為):
        return ''
    if '沒讀到' in 為 or '有數，可是沒進' in 為:
        if 號 in 行.字:
            return 行.字[號]
        if 號 in 行.卡:
            return 行.卡[號]['字']
    if '樣子是一個動作' in 為:
        return ' '.join([*(d['字'] for d in 行.數 if d['種'] == '倍'), *(x.物乙 for x in 們 if x.物乙)])
    if (m := re.match('同一樣東西兩個數：(.+)、(.+)$', 為)):
        return f'{m[1]} {m[2]}'
    return ''

def _說清了(行, 們, 號, 為) -> bool:
    字, 屬多 = (行.字.get(號, '').lower(), 字表()['屬性多'])
    if '沒讀到' in 為 and 字 in 倍再加減.句型字 and any((x.乙 is None and x.型 in ('差', '倍差') for x in 們)):
        return True
    if '沒讀到' in 為 and 字:
        return any((x.型 == '倍差' for x in 們)) and _向(行, [字])[0] != 0 or (字 in 屬多 and any((x.用 == 屬多[字] for x in 們)))
    if '沒讀到' in 為 and 號 in 行.卡:
        if any((x.物 and _哪張卡(行, x.物) == 號 for x in 們)):
            return True
        if 行.卡[號]['原'] == 'time' and any((x.型 == '倍差' for x in 們)):
            return True
        if any((x.型 == '倍差' and x.值[1].位 in {n['位'] for n in 行.數 if n['掛'] == 號} for x in 們)):
            return True
    if '名字前面有數' in 為:
        位們 = {x.值[0].位 for x in 們 if x.型 == '倍差'}
        return any((n['掛'] == 號 for n in 行.數)) and all((n['位'] in 位們 for n in 行.數 if n['掛'] == 號))
    if '東西有它自己' in 為:
        return sum((a == 號 and 線.startswith('前面那個') for a, _, _, 線 in 行.角)) == 1
    if '跟兩個人比' in 為 and 號 in 行.動:
        段們 = _分段(行, 號)
        try:
            return bool(段們) and all((_一動(x, 號) for x in 段們))
        except 缺:
            return False
    if (m := re.match('同一樣東西兩個數：(.+)、(.+)$', 為)):
        return any((x.型 == '倍差' and {v.字 for v in x.值} == {m[1], m[2]} for x in 們))
    if '樣子是一個動作' in 為:
        return any((x.物乙 for x in 們))
    if '有數，可是沒進任何一件事' in 為 and any((x.型 == '倍差' or (x.甲 is None and x.乙 is None and x.物) for x in 們)):
        位們 = {v.位 for x in 們 for v in (x.值 if x.型 == '倍差' else (x.值,))}
        return any((n['掛'] == 號 and n['位'] in 位們 for n in 行.數))
    if (m := re.match('(\\S+) 沒有跟到東西', 為)):
        位們 = {v.位 for x in 們 for v in (x.值 if x.型 == '倍差' else (x.值,))}
        return any((n['字'] == m[1] and n['位'] in 位們 for n in 行.數)) and all((x.物 or x.型 == '倍' or x.用 in 屬多.values() for x in 們))
    return False

def _哪張卡(行, n) -> str:
    if n is None:
        return ''
    中 = sorted(((c['位'], k) for k, c in 行.卡.items() if n.位 <= c['位'] < n.位 + len(n.字) and 行.正身(k) == k))
    return next((k for 讀法 in (行.名, 行.全名) for _, k in 中 if 讀法(k) == n), 中[-1][1] if 中 else '')

def _成行(行, k, 動, x) -> list:
    if x.型 == '倍差' and x.用 in ('年齡', '重') and (x.物 is None) and (單 := next((d['掛'] for d in 行.數 if d['位'] == x.值[1].位 and d['掛'] in 行.卡), None)):
        x = x._replace(物=行.名(單))
    值, 差 = x.值 if isinstance(x.值, tuple) else (x.值, None)
    格 = {k: n for k, n in zip(('甲', '乙', '值', '差', '物', '物乙'), (x.甲, x.乙, 值, 差, x.物, x.物乙)) if n is not None}
    if (疑 := _疑了(行, x, 動, 格.values())):
        raise 缺(f'看不準：{疑}')
    人 = lambda h: 行.卡.get(h, {}).get('型') == '人'
    if x.用 == '有' and 人(_哪張卡(行, 格.get('乙'))) and any((a == 動 and 角 == '主' and (依 == '前面那個名詞') and (not 人(誰)) for a, 角, 誰, 依 in 行.角)):
        raise 缺(f"跟 {格['乙']} 比的是前面那個數，還不會接")
    兩行 = [語.行('比較', *(格.get(z, '') for z in ('甲', '乙')), x.型, *(格.get(z, '') for z in ('值', '差', '物')), x.用 or '', 格.get('物乙', '')), 語.行('比誰', k, 動, *(_哪張卡(行, 格.get(z)) for z in ('甲', '乙', '物', '物乙')), ' '.join((str(格[z].位) for z in ('值', '差') if z in 格)))]
    乙號 = _哪張卡(行, 格.get('乙'))
    if 乙號 in 行.卡 and (底 := _比的底(行, 動, 乙號)):
        兩行.append(語.行('比底', k, 底[0], f'{底[1]}@{底[2]}', ' '.join((f'{w}@{p}' for p, w in 底[3]))))
    if '乙' in 格 or '物乙' in 格:
        return 兩行
    if (那 := (_那個(行, 動) or _合起來說(行, 動))):
        兩行.append(語.行('跟前面', '', 行.名(那).位 if 那 in 行.卡 else 行.字位[那], '', '那堆', ' '.join((f'{型}{格[z]}' for 型, z in (('差', '差'), (x.型[:1], '值')) if z in 格)), 行.卡[那]['字'] if 那 in 行.卡 else 行.字[那]))
    return [*兩行, 語.行('空', 動, '跟誰比', ' '.join((f'{格[z].字}@{格[z].位}' for z in ('值', '差') if z in 格)), 我)]

def 照卡(行, d) -> 比較:

    def 名字(標):
        if not d[標]:
            return None
        號 = d[標 + '號']
        if 號 not in 行.卡:
            raise 缺(f'{d[標]} 是哪一個，不知道')
        return next((n for n in (行.名(號), 行.全名(號)) if n == d[標]), None) or 名(d[標], 行.名(號).位, str(行.名(號)))

    def 數(值, 位):
        n = next((n for n in 行.數 if n['位'] == 位), None)
        動字 = next((v['字'] for v in 行.動.values() if v['位'] == 位), None)
        return 名('-' + n['值'] if 值.startswith('-') else n['值'], 位, n['字']) if n else 名('1', 位, 動字) if 動字 else _一倍(行)
    位們 = [int(p) for p in d['數位'].split()]
    if len(位們) != (2 if d['型'] == '倍差' else 1):
        raise 缺('比的數在哪裡，沒寫')
    值們 = [數(v, p) for v, p in zip((d['值'], d['差']), 位們)]
    return 比較(名字('甲'), 名字('乙'), d['型'], tuple(值們) if d['型'] == '倍差' else 值們[0], 名字('物'), d['用'], 名字('物乙'))

def 原級(字: str) -> str:
    表 = {**字表()['屬性多'], **字表()['屬性少']}
    字 = 字表()['不照規則'].get(字.lower(), 字.lower())
    return next((x for x in (字, 字[:-2], 字[:-1], 字[:-3], 字[:-3] + 'y') if x in 表), 字)

def _疑了(行, x, 動, 用們) -> str:
    位們 = {n.位 for n in 用們}
    用號 = {動} | {k for k, c in 行.卡.items() if any((n.位 <= c['位'] < n.位 + len(n.字) for n in 用們))} | {d['掛'] for d in 行.數 if d['位'] in 位們}
    for 號, 因 in 行.疑:
        if any((因.endswith(z) for z in 字表()['不擋的疑'])) or _說清了(行, [x], 號, 因):
            continue
        if not 號 or 號 in 用號 or 行.正身(號) in 用號:
            return 因
    return ''
