# -*- coding: utf-8 -*-
from __future__ import annotations
import copy
import json
import re
from collections import namedtuple
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 字的用處, 查行
from 數詞 import 倍數詞
比較 = namedtuple('比較', '甲 乙 型 值 物 用 物乙', defaults=(None,))
端 = namedtuple('端', '誰 物 屬')

class 缺(Exception):
    pass

@lru_cache(maxsize=1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_name('字表_比較.json').read_text(encoding='utf-8'))

def _原級(字: str) -> str:
    表 = {**字表()['屬性多'], **字表()['屬性少']}
    字 = 字.lower()
    return next((x for x in (字, 字[:-2], 字[:-1], 字[:-3], 字[:-3] + 'y') if x in 表), 字)

class _行:

    def __init__(self, 行們):
        料 = 查行(行們)
        取, 位 = (料.全部, lambda d: int(d['位']) if d['位'] else -1)
        self.卡 = {d['號']: {'型': d['型別'], '多': d['單複'] == '多', '字': d['原字'], '原': d['原形'], '位': 位(d)} for d in 取('詞')}
        self.卡.update({d['號']: {'型': '代', '多': '多' in d['線索'], '字': d['原字'], '原': d['原字'], '位': 位(d)} for d in 取('代')})
        self.動 = {d['號']: {'原': d['原形'], '發生': d['情形'], '位': 位(d)} for d in 取('動')}
        self.角 = [(d['號'], d['角色'], d['誰'], d['依據']) for d in 取('角')]
        self.修 = [(d['號'], d['修']) for d in 取('修') if d['寫的'] != '量詞']
        self.個數 = {d['跟'] for d in 取('數') if not re.match('[\\d.]', d['值'])}
        self.數 = [{'值': d['值'], '字': d['原字'], '位': 位(d), '掛': d['跟'], '種': d['怎麼跟']} for d in 取('數') if re.match('[\\d.]', d['值'])]
        self.字, self.字位 = ({d['號']: d['原字'] if d['原字'].isascii() else d['原形'] for d in 取('字')}, {d['號']: 位(d) for d in 取('字')})
        self.比字 = [d['原字'] for d in 取('字') if d['級'] == '比較']
        self.類, self.漏, self.疑 = (料.類, [d['號'] for d in 取('沒讀')], 取('疑'))
        self.叫 = {d['號']: d['當成'] for d in 取('當') if d['依據'] == '同一個人'}

    def 角們(self, 誰, 角):
        return [(對, 線) for a, b, 對, 線 in self.角 if a == 誰 and b == 角]

    def 一個(self, 誰, 角):
        們 = [對 for 對, _ in self.角們(誰, 角)]
        if len(們) > 1:
            raise 缺(f'{角} 有 {len(們)} 個，不知道是哪個')
        return 們[0] if 們 else None

    def 修們(self, 誰):
        return [w for a, w in self.修 if a == 誰]

    def 數們(self, 掛):
        return [d for d in self.數 if d['掛'] == 掛]

    def 說個數(self, 號) -> bool:
        return 號 in self.個數

    def 名(self, 號):
        表, 號 = (字表(), self.叫.get(號, 號) if self.叫.get(號) in self.卡 else 號)
        return ' '.join([w for w in self.修們(號) if w.lower() not in 表['多'] + 表['少'] + 表['同']] + [self.卡[號]['字']])

    def 全名(self, 號) -> str:
        主 = self.一個(號, '屬') if 號 not in self.叫 else None
        return (f"{self.名(主)}'s " if 主 in self.卡 and self.卡[主]['型'] != '代' else f"{self.卡[主]['字']} " if 主 in self.卡 else '') + self.名(號)

    def 端(self, 號, 數別的=False) -> 端:
        if 號 is None or 號 == '空' or 號 not in self.卡:
            raise 缺('有一邊沒寫是誰')
        表, 卡 = (字表(), self.卡[號])
        if 卡['原'] in 表['合起來'] and 卡['原'] not in 表['量名']:
            raise 缺(f"跟{卡['字']}比，要先算那個")
        if (數別的 or 卡['型'] == '人') and (not self.說個數(號)) and (卡['原'] not in 表['量名']) and (卡['原'] not in 表['屬性名']):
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

def _向(詞們) -> tuple:
    表 = 字表()
    for w in 詞們:
        低, 原 = (w.lower(), _原級(w))
        if 低 in 表['多'] or 低 in 表['少']:
            return (1 if 低 in 表['多'] else -1, None)
        if 低 != 原 and 原 in 表['屬性多']:
            return (1, 表['屬性多'][原])
        if 低 != 原 and 原 in 表['屬性少']:
            return (-1, 表['屬性少'][原])
    return (0, None)

def _用(行, 動, 屬):
    表, 原 = (字表(), 行.動[動]['原'])
    return 屬 or 表['屬性動'].get(原) or ('有' if 原 in 表['有'] or 行.類.get(動) in ('有', '是') else 原)

def _負(v: str) -> str:
    return v[1:] if v.startswith('-') else '-' + v

def _只一個數(行, 們) -> dict:
    們 = [d for d in 們 if not {'一個', '指前面那個'} & 字的用處(d['字']) and re.fullmatch('[\\d./]+', d['值'])]
    if len(們) != 1:
        raise 缺('差多少沒寫，或有好幾個數')
    if '/' in 們[0]['字'] and (not 們[0]['字'].replace('/', '').isdigit()):
        raise 缺(f"{們[0]['字']} 這個數沒讀準")
    return 們[0]

def _成(行, 甲, 乙, 型, 值, 物, 用):
    出 = _兩端(行, 甲, 乙, 型, 值, 物, 用)
    if 型 in ('差', '倍差') and (not 出.物) and (出.用 not in {*字表()['屬性多'].values()}):
        raise 缺('差幾個什麼，沒寫')
    return 出

def _兩端(行, 甲, 乙, 型, 值, 物, 用):
    if 甲.屬 and 乙.屬 and (甲.屬 != 乙.屬):
        raise 缺('兩邊比的不是同一種量')
    if 甲.物 and 乙.物 and ((甲.誰 or '').lower() == (乙.誰 or '').lower()):
        return 比較(甲.誰, 乙.誰, 型, 值, 甲.物, 用, 乙.物)
    if 甲.誰 is None or 乙.誰 is None:
        raise 缺('甲或乙是誰，沒寫')
    if 甲.誰 == 乙.誰 and 甲.誰.lower() not in ('he', 'she', 'they', 'it'):
        raise 缺(f'兩邊都是 {甲.誰}，分不開')
    return 比較(甲.誰, 乙.誰, 型, 值, 物 or 甲.物 or 乙.物, 甲.屬 or 乙.屬 or 用)

def _兩樣(行, 主, 受, 乙) -> bool:
    乙卡 = 行.卡.get(乙, {})
    return bool(受 and 乙卡 and 乙卡['多'] and (not 行.角們(乙, '屬')) and (行.卡[受]['多'] or 行.卡[受]['字'].lower() == 行.卡[受]['原'].lower()) and (乙卡['原'] == 'ones' or 主 is None or (乙卡['型'] == 行.卡[受]['型'] and (行.卡[主]['型'] != 乙卡['型'] or not 行.卡[主]['多'])) or (not 行.卡[主]['多'] and 乙卡['型'] not in ('人', '代'))))

def _也在比(行, 動, 乙) -> str:
    尾 = 行.卡[乙]['位'] + len(行.卡[乙]['字'])
    for 別 in 行.動:
        主 = [x for x, _ in 行.角們(別, '主') if x in 行.卡]
        if 別 != 動 and 主 and all((角 in ('主', '共') for a, 角, _, _ in 行.角 if a == 別)) and (0 < min((行.卡[x]['位'] for x in 主)) - 尾 <= 5):
            return 主[0]
    return ''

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
        段.比字 = [w for 號, w in 段.字.items() if w in 行.比字]
        出.append(段)
    return 出

def _一動(行, 動) -> 比較 | None:
    表, 原 = (字表(), 行.動[動]['原'])
    主們, 受 = ([x for x, _ in 行.角們(動, '主') if x in 行.卡], [x for x, _ in 行.角們(動, '受') if x in 行.卡])
    if len(set(受)) > 1:
        raise 缺(f'受有 {len(set(受))} 個，不知道是哪個')
    受 = 受[0] if 受 else None
    樣 = [行.字.get(x, '') for x, _ in 行.角們(動, '樣')]
    樣卡 = next((x for x, _ in 行.角們(動, '樣') if x in 行.卡), None)
    比們 = [(x, 線) for x, 線 in 行.角們(動, '比') if x in 行.卡 or x not in 行.字]
    if not 比們 and 原 not in 表['拿來比']:
        比們 = [(對, 'than') for 別, 值 in 行.動.items() if 值['原'] in 表['拿來比'] for 角 in ('到', '帶') for 對, _ in 行.角們(別, 角)]
    比字 = [*行.修們(受 or ''), *樣, *行.修們(動), *(行.字.get(x, '') for x, _ in 行.角們(動, '受') if x not in 行.卡)]
    if 比們 and (not _向(比字)[0]) and (len((漏 := [行.字[x] for x in 行.漏 if _向([行.字.get(x, '')])[0]])) == 1):
        比字 += 漏
    if 比們 and (not _向(比字)[0]) and (len(行.比字) == 1) and any((線 == 'than' for _, 線 in 比們)):
        比字 += 行.比字
    向, 屬 = _向(比字)
    if 原 == 'equal' and 受 and (行.卡[受]['原'] in 表['量名']) and (len(主們) == 2):
        人們, 東們 = ([x for x in 主們 if 行.卡[x]['型'] in ('人', '代')], [x for x in 主們 if 行.說個數(x)])
        有主 = 行.一個(受, '屬')
        return 比較(行.名(人們[0]), 行.名(有主), '倍', '1', 行.名(東們[0]), '有') if len(人們) == len(東們) == 1 and 有主 in 行.卡 else None
    if 原 in 表['超過'] + 表['落後']:
        人們, 東們 = ([x for x in 主們 if 行.卡[x]['型'] in ('人', '代')], [x for x in 主們 if 行.卡[x]['型'] not in ('人', '代')])
        甲 = 端(行.名(人們[0]), 行.名(東們[0]), None) if len(人們) == len(東們) == 1 else 行.端(行.一個(動, '主'))
        乙 = 行.端(受)
        if 甲.物 is None and 乙.誰 and 行.說個數(東們[0] if 東們 else ''):
            raise 缺('前面那些東西是誰的，沒讀到')
        餘 = [d for d in 行.數 if d['位'] > max(行.動[動]['位'], 行.卡[受]['位'])]
        d = _只一個數(行, 餘)
        return _成(行, 甲, 乙, '差', _負(d['值']) if 原 in 表['落後'] else d['值'], 行.名(d['掛']) if d['掛'] in 行.卡 and 行.卡[d['掛']]['位'] > d['位'] else None, '有')
    if 比們 and 原 == 'do' and (not 受):
        raise 缺('as Tom does 那段，比掛在 does 上，沒回到前面的動作')
    if 比們:
        if not 向 and all((線 == 'than' for _, 線 in 比們)) and (原 not in 表['拿來比']) and any((值['原'] in 表['拿來比'] for 值 in 行.動.values())):
            比們 = [(x, 'as') for x, _ in 比們]
        哪種 = lambda 線: w if (w := (線.split() or [''])[0].lower()) in ('than', 'as') else 'than' if 向 else 'as'
        than, as_ = ([x for x, 線 in 比們 if 哪種(線) == 'than'], [x for x, 線 in 比們 if 哪種(線) == 'as'])
        主 = 主們[0] if len(主們) == 1 else None
        if len(主們) > 1:
            raise 缺('好幾個人一起比，是各自還是合起來，沒說')
        if as_ and 向 and any((d['種'] == '倍' for d in 行.數)):
            if len(as_) != 1:
                raise 缺('疊兩層的比較沒看懂')
            倍們 = [d for d in 行.數 if d['種'] == '倍']
            差們 = [d for d in 行.數 if d['種'] != '倍' and (d['種'] == '省略' or d['掛'] in (受, *[x for x, _ in 行.角們(動, '量')]))]
            if len(倍們) != 1 or len(差們) != 1 or len(行.數) != 2 or (差們[0]['位'] > 倍們[0]['位']):
                raise 缺('疊兩層，倍和差的數沒對上')
            值 = (倍們[0]['值'], 差們[0]['值'] if 向 > 0 else _負(差們[0]['值']))
            if _兩樣(行, 主, 受, as_[0]):
                人 = 行.端(主, True).誰 if 主 else None
                return 比較(人, 人, '倍差', 值, 行.名(受), _用(行, 動, 屬), 行.名(as_[0]))
            return _成(行, 行.端(主, 受 is not None), 行.端(as_[0], 受 is not None), '倍差', 值, 行.名(受) if 受 else None, _用(行, 動, 屬))
        if len(than) + len(as_) != 1:
            raise 缺('跟誰比有好幾個')
        乙號 = (than or as_)[0]
        if 乙號 in 行.卡 and (旁 := _也在比(行, 動, 乙號)):
            raise 缺(f"{行.卡[旁]['字']} 是不是也算在被比的那邊，沒讀清楚")
        倍 = [d for d in 行.數們(乙號) if d['種'] == '倍'] if than and 乙號 in 行.卡 else []
        if 倍:
            差們 = [d for d in 行.數 if d not in 倍 and d['掛'] in (受, *[x for x, _ in 行.角們(動, '量')])]
            if not 向 or 主 is None or len(行.數) != 2 or (len(差們) != 1) or (差們[0]['位'] > 倍[0]['位']) or ('/' in 差們[0]['值']):
                raise 缺('than 後面又有一個數，疊兩層沒接好')
            乙 = 行.端(乙號, 受 is not None or 屬 is not None)
            return _成(行, 行.端(主, True), 乙, '倍差', (倍[0]['值'], 差們[0]['值'] if 向 > 0 else _負(差們[0]['值'])), 行.名(受) if 受 else None, _用(行, 動, 屬))
        if 乙號 not in 行.卡 or any((d['種'] == '幾個' for d in 行.數們(乙號))):
            return None
        量們 = [x for x, _ in 行.角們(動, '量')]
        物 = 行.名(受) if 受 else next((行.名(x) for x in 量們 if x in 行.卡 and 行.卡[x]['型'] not in ('錢', '度量', '時間')), None)
        if than:
            if not 向:
                raise 缺('看到 than，沒看到比多還是比少')
            動位, 乙位 = (行.動[動]['位'], 行.卡[乙號]['位'])
            數們 = [d for d in 行.數 if d['掛'] in (受, *量們) and re.fullmatch('[\\d./]+', d['值'])] or [d for d in 行.數 if 動位 < d['位'] < 乙位 and (d['種'] == '省略' or (d['掛'] in 行.卡 and 行.卡[d['掛']]['型'] in ('錢', '度量', '時間')))]
            if not 數們 and len(行.數) == 1 and (行.數[0]['種'] == '省略'):
                數們 = 行.數
            if any((d not in 數們 and 動位 < d['位'] < 乙位 and ('一個' not in 字的用處(d['字'])) for d in 行.數)):
                raise 缺('than 後面又有一個數，疊兩層沒接好')
            if any((d['種'] == '倍' for d in 數們)):
                return None
            d = _只一個數(行, 數們)
            單 = 行.名(d['掛']) if d['掛'] in 行.卡 else None
            型, 值 = ('多成' if 向 > 0 else '少成', d['值']) if '%' in d['字'] or 'percent' in d['字'].lower() else ('差', d['值'] if 向 > 0 else _負(d['值']))
        else:
            數們 = [d for d in 行.數 if d['種'] == '倍' and d['掛'] == 受] or [d for d in 行.數 if d['種'] == '倍' or d['種'] == '省略' or (d['掛'] == 受 and '/' in d['值'])]
            多字 = any((w.lower() in ('many', 'much') for w in 行.字.values()))
            屬們 = [表['屬性多'][w] for w in map(str.lower, 樣) if w in 表['屬性多']]
            if not 多字 and (not 屬們) and (not any((d['種'] == '倍' and d['掛'] == 受 for d in 數們))) and (not 行.說個數(受)) and (not any((w.lower() in 表['同'] for w in 比字 + 行.修們(受 or '')))):
                return None
            if not 數們 and any((w.lower() in 表['倍字尾'] for w in 行.字.values())):
                raise 缺('幾倍沒讀到')
            型, 值, 單, 屬 = ('倍', _只一個數(行, 數們)['值'] if 數們 else '1', None, 屬 or (屬們[0] if 屬們 else None))
        if _兩樣(行, 主, 受, 乙號):
            人 = 行.端(主, True).誰 if 主 else None
            return 比較(人, 人, 型, 值, 物, _用(行, 動, 屬), 行.名(乙號) if 行.卡[乙號]['原'] != 'ones' else ' '.join([*行.修們(乙號), 行.卡[受]['字']]))
        if 主 is None:
            raise 缺('誰在比，沒寫')
        if 行.卡[乙號]['型'] == '時間' and 行.卡[主]['型'] != '時間':
            raise 缺('跟另一個時候比，不是跟誰比')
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
        return 比較(行.名(主們[0]), 行.名(主們[1]), '倍', '1', 行.名(同[0]) if 行.說個數(同[0]) else 行.端(同[0]).物 or 行.端(同[0]).誰, _用(行, 動, None))
    if 原 == 'be' and (not 樣卡):
        樣卡 = next((d['掛'] for d in 行.數 if d['種'] == '其中' and d['掛'] in 行.卡 and (d['字'] in 樣)), None)
    if any((對 == 受 and 線.startswith('前面那個') for 對, 線 in 行.角們(動, '受'))):
        return None
    對 = 樣卡 if 原 == 'be' else 受
    主人 = [x for x, _ in 行.角們(對 or '', '屬')]
    倍們 = [d for d in 行.數 if d['種'] == '倍' and d['掛'] in (對, *主人) or (d['字'].lower() in 倍數詞 and d['掛'] in (對, ''))] if 對 else []
    if 對 and 倍們 and (len(主們) == 1):
        if 對 == 受 and (指前的 := _沒說跟誰(行, 動, 主們, 受, 樣, 向)) and (not 指前的.物):
            return 指前的
        甲, 乙 = (行.端(主們[0], 原 != 'be'), 行.端(對))
        if 行.說個數(主們[0]) and 行.說個數(對) and 行.卡[主們[0]]['多'] and (not 行.角們(主們[0], '屬') + 行.角們(對, '屬')):
            甲, 乙 = (端(None, 行.名(主們[0]), None), 端(None, 行.名(對), None))
        elif 原 != 'be' and (not (乙.誰 and 乙.物 and all((線 == 'has' for _, 線 in 行.角們(對, '屬'))))):
            return _沒說跟誰(行, 動, 主們, 受, 樣, 向)
        if 甲.物 and 乙.屬 and (not 甲.屬):
            raise 缺('前面比的是東西，後面比的是大小')
        if not 甲.物 and (not 甲.屬) and 乙.物 and (原 == 'be'):
            raise 缺('前面那邊比的是什麼量，沒寫')
        if 甲.物 and (not 乙.物) and (not 乙.屬) and 甲.誰:
            乙 = 端(乙.誰, 甲.物, None)
        if 甲.誰 and 乙.誰 and (not (甲.物 or 甲.屬 or 乙.物 or 乙.屬)):
            raise 缺('比的是什麼量，沒寫')
        if 甲.誰 and (not 甲.物) and (not 甲.屬) and (行.卡[主們[0]]['原'] in 表['量名']):
            甲, 乙 = (端(None, 甲.誰, None), 端(None, 乙.誰, None) if not 乙.物 else 乙)
        倍 = _只一個數(行, 倍們)['值']
        另 = [d for d in 行.數 if d not in 倍們 and (d['掛'] == 對 or d['種'] == '省略')]
        漏 = [(x, 行.字[x]) for x in 行.漏 if _向([行.字.get(x, '')])[0]]
        if not 向 and len(漏) == 1 and (len(行.數) == 2) and (len((另 := [d for d in 行.數 if d not in 倍們])) == 1) and (另[0]['位'] < 行.字位.get(漏[0][0], -1) < 倍們[0]['位']):
            向 = _向([漏[0][1]])[0]
        elif not 向 and _向([w for w in 行.字.values()])[0]:
            raise 缺('還有一個比較的字，不知道跟誰比')
        if 向 or 另:
            if not 向 or len(另) != 1:
                raise 缺('幾倍旁邊還有一個數，不知道做什麼用')
            return _成(行, 甲, 乙, '倍差', (倍, 另[0]['值'] if 向 > 0 else _負(另[0]['值'])), None, _用(行, 動, None))
        return _成(行, 甲, 乙, '倍', 倍, None, _用(行, 動, None))
    if 向 and any((d['掛'] in (受, '') for d in 行.數)) and 行.漏:
        raise 缺(f"有 {'、'.join(比字)}，跟誰比那段基本行沒接上")
    return _沒說跟誰(行, 動, 主們, 受, 樣, 向)

def _屬字(行, 樣) -> list:
    多 = 字表()['屬性多']
    return [w.lower() for w in [*樣, *(行.字.get(x, '') for x in 行.漏)] if w.lower() in 多]

def _沒說跟誰(行, 動, 主們, 受, 樣, 向) -> 比較 | None:
    表, 原 = (字表(), 行.動[動]['原'])
    if len(主們) != 1 or any((a[1] == '比' for a in 行.角)) or 行.說個數(受):
        return None
    誰 = 行.端(主們[0], True).誰
    倍們 = [d for d in 行.數 if d['種'] == '倍']
    指前 = 受 and 行.卡[受]['原'] in 表['量名'] and {'that', 'this'} & {w.lower() for w in 行.修們(受)}
    屬們 = _屬字(行, 樣) if 原 == 'be' else []
    if len(倍們) == 1 and (not 向) and (指前 or 屬們 or any((行.字[x].lower() == 'as' for x in 行.字))) and (倍們[0]['掛'] in ('', 受) or 倍們[0]['掛'] in 行.字 or 屬們):
        多字 = any((w.lower() in ('many', 'much') for w in 行.字.values()))
        起, 倍位 = (行.動[動]['位'], 倍們[0]['位'])
        隔 = [v['位'] for v in 行.動.values() if 起 < v['位'] < 倍位] + [d['位'] for d in 行.數 if d is not 倍們[0] and 起 < d['位'] < 倍位 and ('一個' not in 字的用處(d['字']))]
        後動 = any((0 < v['位'] - 倍位 < 25 for v in 行.動.values()))
        幾個as = sum((w.lower() == 'as' and 行.字位[x] > 倍位 for x, w in 行.字.items()))
        if 起 > 倍位 or 隔 or 後動 or (幾個as > 1) or (not 指前 and any((c['型'] in ('人', '代') and 0 < c['位'] - 倍位 < 40 for c in 行.卡.values()))):
            return None
        if 指前 or 多字 or 屬們:
            return 比較(誰, None, '倍', 倍們[0]['值'], None if 指前 or not 受 else 行.名(受), 表['屬性多'][屬們[0]] if 屬們 and (not 多字) else _用(行, 動, None))
    if 向 and 受 and (行.類.get(動) == '有') and any((w.lower() in 表['多'] + 表['少'] for w in 行.修們(受))) and (not 倍們) and (行.卡[受]['型'] not in ('時間',)):
        d = [d for d in 行.數們(受) if d['種'] in ('幾個', '又') and re.fullmatch('\\d+', d['值'])]
        if len(d) == 1 and len(行.數) == 1 and any((_向([w])[0] and 行.字位[x] > d[0]['位'] for x, w in 行.字.items())):
            return 比較(誰, None, '差', d[0]['值'] if 向 > 0 else _負(d[0]['值']), 行.名(受), '有')
    return None

def _號碼(行, 動, x) -> dict:
    比的, 受, 主 = ([a for a, _ in 行.角們(動, '比')], [a for a, _ in 行.角們(動, '受')], [a for a, _ in 行.角們(動, '主')])
    樣 = [a for a, _ in 行.角們(動, '樣')]
    屬 = lambda ks: [a for k in ks for a, _ in 行.角們(k, '屬')]

    def 找(名, 先們):
        們 = [k for k in 行.卡 if 名 and (名.lower() in (行.卡[k]['字'].lower(), 行.名(k).lower()) or (len(行.角們(k, '屬')) < 2 and 名.lower() == 行.全名(k).lower()))]
        for 池 in (先們, 屬(先們), 屬(屬(先們)), 們):
            if (中 := [k for k in dict.fromkeys(池) if k in 們]):
                return 中[0] if len(中) == 1 else ''
        return ''
    數們 = [[d for d in 行.數 if d['值'] == v.lstrip('-') and d['位'] > -1] for v in (x.值 if x.型 == '倍差' else (x.值,))]
    return {'動': 動, '甲號': 找(x.甲, 主), '乙號': 找(x.乙, 主 if x.物乙 else 比的 or 受 + 樣), '物號': 找(x.物, 受 or 主), '物乙號': 找(x.物乙, 比的 or 樣), '數位': ' '.join((str(d[0]['位']) for d in 數們)) if all((len(d) == 1 for d in 數們)) else ''}

def _安全一動(行, 動):
    try:
        return _一動(行, 動)
    except 缺:
        return None

def _跑(行們, 號們=None) -> tuple:
    行, 出, 因 = (_行(行們), [], [])
    號們 = {} if 號們 is None else 號們
    for 動, 值 in 行.動.items():
        if 值['發生'] != '發生':
            continue
        for 段 in _分段(行, 動) or [行]:
            try:
                if (x := _一動(段, 動)):
                    出.append(x)
                    號們.setdefault(x, _號碼(段, 動, x))
            except 缺 as e:
                因.append(str(e))
    return (list(dict.fromkeys(出)), 因)

def _我說得清(因: str, 出: list) -> bool:
    return bool(re.search('沒有誰做的|名字前面有數', 因)) or ('沒有跟到東西' in 因 and all((x.物 or x.型 == '倍' or x.用 in {*字表()['屬性多'].values()} for x in 出)))

def _看疑(行們: list) -> tuple:
    行, 出 = (_行(行們), _跑(行們)[0])
    用字 = {w for x in 出 for v in (x.甲, x.乙, x.物, x.物乙) if v for w in v.split()}
    回, 清 = ([], [])
    for 原, d in zip((l for l in 行們 if 語.種類(l) == '疑'), 行.疑):
        號 = d['號']
        if 號 in 行.字 and '沒讀到' in d['為什麼'] and (any((x.型 == '倍差' for x in 出)) and _向([行.字[號]])[0] or (行.字[號].lower() in 字表()['屬性多'] and any((x.用 == 字表()['屬性多'][行.字[號].lower()] for x in 出)))):
            清.append(原)
            continue
        if '東西有它自己' in d['為什麼'] and sum((a == 號 and 線.startswith('前面那個') for a, _, _, 線 in 行.角)) == 1:
            清.append(原)
            continue
        if '跟兩個人比' in d['為什麼'] and (段們 := _分段(行, 號)) and all((_安全一動(x, 號) for x in 段們)):
            清.append(原)
            continue
        if '樣子是一個動作' in d['為什麼'] and any((x.物乙 for x in 出)):
            清.append(原)
            continue
        if not _我說得清(d['為什麼'], 出) and (not 號 or 號 in 行.動 or (號 not in 行.卡 and 號 not in 行.字) or (號 in 行.卡 and 行.卡[號]['字'] in 用字) or re.fullmatch('[\\d.,/%$]+', 行.字.get(號, ''))):
            回.append(原)
        elif (m := re.match('(\\S+) 沒有跟到東西', d['為什麼'])) and any((n['字'] == m[1] and n['值'] in str(x.值) for x in 出 for n in 行.數)):
            清.append(原)
    return (回, 清)

def 疑們(行們: list) -> list:
    return _看疑(行們)[0]

def 比們(行們: list) -> list:
    出 = _跑(行們)[0]
    return [] if 出 and 疑們(行們) else 出

def 讀(行們: list) -> list:
    回, 號們 = ([], {})
    出 = _跑(行們, 號們)[0]
    if not 出 or 疑們(行們):
        return []
    for x in 出:
        值, 差 = x.值 if x.型 == '倍差' else (x.值, '')
        回.append(語.行('比較', *(v or '' for v in (x.甲, x.乙, x.型, 值, 差, x.物, x.用, x.物乙))))
        回.append(語.行('比誰', str(len(回) // 2 + 1), *(號們[x][k] for k in ('動', '甲號', '乙號', '物號', '物乙號', '數位'))))
    for d in 語.取欄(_看疑(行們)[1], '疑'):
        回.append(語.行('清', d['號'], d['為什麼'], '比較'))
    return 回

def 為什麼(行們: list) -> list:
    return _跑(行們)[1]
