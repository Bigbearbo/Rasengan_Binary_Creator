# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from collections import namedtuple
from functools import lru_cache
from pathlib import Path
import 約略量
import 螺旋語 as 語
from 基本.查 import 字的用處, 是現金, 查行
from 數詞 import 倍數詞
_夾 = Path(__file__).resolve().parent
_空修 = ('that', 'this', 'the', 'its', 'same', 'another', 'additional', 'extra', 'further')
件 = namedtuple('件', '位 行 用')

@lru_cache(1)
def 字表() -> dict:
    return json.loads((_夾 / '字表_價錢.json').read_text(encoding='utf-8'))

@lru_cache(1)
def _主線() -> dict:
    return json.loads((_夾.parent / '量少幾成.json').read_text(encoding='utf-8'))

@lru_cache(None)
def 向(字: str, 是動詞: bool=False) -> str:
    from 詞網帳 import wn
    表, 主 = (字表(), _主線())
    if 字 in 表['漲'] or (是動詞 and 字 in 主['升'] + 主['使升']):
        return '漲'
    if 字 in 表['跌'] or (是動詞 and 字 in 主['降'] + 主['使降']):
        return '跌'
    for s in wn.synsets(字, 'v')[:5] if 是動詞 else ():
        上 = {y.name() for p in s.hypernym_paths() for y in p}
        if 上 & {'increase.v.01', 'increase.v.02'}:
            return '漲'
        if 上 & {'decrease.v.01', 'decrease.v.02'}:
            return '跌'
    return ''

@lru_cache(None)
def 一筆錢(字: str) -> str:
    from 詞網帳 import wn
    for i, s in enumerate(wn.synsets(字, 'n')):
        上 = {y.name() for p in s.hypernym_paths() for y in p}
        if 'possession.n.02' in 上 and 'property.n.01' not in 上:
            return '是' if i < 2 else '可能'
    return ''

@lru_cache(None)
def 每久字(字: str) -> bool:
    from 詞網帳 import wn
    return any(('without missing' in s.definition() or 'every ' in s.definition() or 'per ' in s.definition() for s in wn.synsets(字, 'r')))
_平分 = frozenset(json.loads(Path(__file__).with_name('每一個裡面.json').read_text(encoding='utf-8'))['均分'])

class _句:

    def __init__(self, 行們: list):
        料 = 查行(行們)
        self.是, 取 = (料.類, 料.全部)
        self.行們 = 行們
        self.卡 = {d['號']: d for d in 取('詞')}
        self.代 = {d['號']: d for d in 取('代')}
        self.動 = {d['號']: d for d in 取('動')}
        self.字 = {d['號']: d for d in 取('字')}
        self.角 = 取('角')
        self.數 = [d for d in 取('數') if re.match('\\d', d['值']) and d['位'] != '']
        self.排 = sorted({(int(d['位']), d['號'], d['原形'].lower() if '原形' in d and (not 向(d['原字'].lower())) else d['原字'].lower()) for 們 in (self.卡, self.代, self.動, self.字) for d in 們.values() if d['位'] != ''})
        self.疑, self.店 = (取('疑'), {d['號']: d['哪種'] for d in 取('團體')})
        self.連, self.每們 = (取('連'), [d for d in 取('數') if '每一個' in 字的用處(d['值'])])
        self.修們, self.漏 = ({}, [d['號'] for d in 取('沒讀')])
        self.修行 = 取('修')
        for d in self.修行:
            self.修們.setdefault(d['號'], []).append(d['修'].lower())

    def 角們(self, 號, *角色):
        return [d for d in self.角 if d['號'] == 號 and (not 角色 or d['角色'] in 角色)]

    def 誰用(self, 號):
        return [d for d in self.角 if d['誰'] == 號]

    def 是價(self, 號) -> bool:
        return 號 in self.卡 and self.卡[號]['原字'] == self.卡[號]['原字'].lower() and (self.卡[號]['原形'].lower() in 字表()['價名'] or self._在變(號)) and (not self.是他的錢(號))

    def _在變(self, 號) -> bool:
        return self.卡[號]['原形'].lower() in 字表()['按期付的'] and any((向(self.動[d['號']]['原形'].lower(), True) and any((self.是錢(x['誰']) or x['誰'] in self.字 for x in self.角們(d['號'], '從', '到', '量'))) for d in self.誰用(號) if d['角色'] in ('主', '受') and d['號'] in self.動))

    def 是錢(self, 號) -> bool:
        return 號 in self.卡 and self.卡[號]['型別'] == '錢'

    def 多少(self, 號) -> list:
        return [d for d in self.數 if d['跟'] == 號 and '一個' not in 字的用處(d['原字'])]

    def 不是價(self, n) -> str:
        x, 主 = (n['跟'], {d['誰'] for d in self.角 if d['角色'] == '主'})
        if self.是價(x) and self.卡[x]['原形'].lower() == 'bill' and ('$' not in n['原字']) and any((re.match('\\d', m['值']) and m is not n and (m['怎麼跟'] in ('修', '幾個')) for m in self.數 if m['跟'] == x)):
            return f"{n['值']} 是幾張鈔票" if n['怎麼跟'] == '幾個' else f"{n['值']} 元是鈔票的面額"
        if not _幾成(n) and self.是錢(x) and any((d['角色'] == '受' and self.是.get(d['號']) == '做' and {w.lower() for w in self.修們.get(d['號'], [])} & _平分 and any((self.卡.get(y, {}).get('型別') in ('人', '一群人') or y in self.代 for y in (z['誰'] for z in self.角們(d['號'], '主')))) for d in self.誰用(x))):
            return f"{n['值']} 是大家平分的錢，歸每一個裡面"
        if not _幾成(n) or n['怎麼跟'] != '其中':
            return ''
        if x in self.代 and '多' in self.代[x]['線索'] and any((d['角色'] == '受' for d in self.誰用(x))):
            return f"{n['值']} 說的是{self.代[x]['原字']}，不是價錢"
        別的 = {d['誰'] for d in self.角們(x, '內', '屬')} if self.是價(x) else set()
        事 = {d['誰'] for a in self.誰用(x) for d in self.角們(a['號'], '主', '受')} - {x}
        事 |= {d['誰'] for y in 事 for d in self.角們(y, '內', '屬')}
        名 = lambda 們: {self.卡[y]['原形'].lower() for y in 們 if y in self.卡}
        if 別的 and 事 and all((y in self.卡 and self.卡[y]['型別'] not in ('時間', '錢') for y in 別的)) and (not 名(別的) & 名(事)):
            return f"{n['值']} 是跟別的東西的價錢比，歸比較"
        return ''

    def 照(self, 號) -> str:
        修, 表 = ([w for w in self.修們.get(號, []) if w not in 字表()['合起來']], 字表())
        別的 = [w for w in 修 if not _大約(w) and w not in (*_空修, 'only', 'just', *表['現在']) and (not 向(w)) and (not 向(文法部件_原形(w), True))]
        if len(別的) < len([w for w in 修 if w not in _空修]):
            return '現在的'
        if any((w in 表['原來'] for w in 別的)):
            return '原來的'
        if self.卡[號]['原形'].lower() in 字表()['按期付的']:
            別的 = [w for w in 別的 if w not in 字表()['多久一次']]
        return '那次:' + ' '.join(別的) if 別的 else '現在的' if {'that', 'this', 'same'} & {*修} else '沒說'

    def 後面(self, n) -> tuple:
        尾, 數位 = (int(n['位']) + len(n['原字']), {int(d['位']) for d in self.數 if d is not n and '一個' not in 字的用處(d['原字'])})
        for d in self.角:
            if d['依據'] == 'off' and self.是價(d['誰']) and (尾 <= int(self.卡[d['誰']]['位']) <= 尾 + 45) and (not any((尾 <= q < int(self.卡[d['誰']]['位']) for q in 數位))):
                return ('跌', 尾)
        蓋 = 尾
        for p, 號, 原 in self.排:
            if p >= 尾 and p - 蓋 > 3:
                return ('', 0)
            if p >= 尾:
                蓋 = max(蓋, p + len({**self.卡, **self.代, **self.動, **self.字}[號]['原字']))
            if p < 尾 or 原 in ('$', 'dollar', 'dollars', '%', 'percent', 'cent'):
                continue
            if p > 尾 + 32 or p in 數位 or 號 in self.動 or (號 in self.代) or (號 in self.卡 and self.卡[號]['型別'] in ('人', '時間', '錢') and (not 向(原)) and (p > 尾 + 2)):
                return ('', 0)
            if (v := 向(原)):
                return (v, p)
        return ('', 0)

    def 界線(self, n) -> str:
        到, 修 = (int(n['位']), {(int(d['位']), d['修']) for d in self.修行 if d['位']})
        for p, w, 級 in sorted({*((int(d['位']), d['原字'], d['級']) for d in self.字.values() if d['位']), *((p, w, '') for p, w in 修)}, reverse=True):
            if p < 到 <= p + len(w) + 6 and (級 in ('比較', '最') or _大約(w.lower())):
                return w
        return ''

    def 是店(self, 號) -> bool:
        return self.卡.get(號, {}).get('型別') == '地方' or self.店.get(號) == '店'

    def 緊貼(self, n, 號) -> bool:
        起, 尾, 到 = (int(n['位']), int(n['位']) + len(n['原字']) + 1, int(self.卡[號]['位']))
        中 = sum((len(d['修']) + 1 for d in self.修行 if d['號'] == 號 and d['位'] and (尾 <= int(d['位']) < 到)))
        return 尾 + 中 == 到 and (not any((int(d['位']) + len(d['原字']) + 1 == 起 for d in self.動.values())))

    def 是物(self, 號) -> bool:
        d = self.卡.get(號)
        if not d or self.是價(號) or 號 in self.店 or (d['原字'][:1].isupper() and (d['位'] != '0' or (d['型別'] == '不明' and d['單複'] == '單'))):
            return False
        return d['型別'] not in ('人', '一群人', '地方', '時間', '錢') or (bool(d['屬於']) and (not 人類(d['屬於'])) and (d['型別'] == '一群人' or (d['單複'] == '多' and d['位'] == '0')))

    def 是他的錢(self, 號) -> bool:
        return self.卡[號]['原形'].lower() == 'amount' and any((self.是人的(d['誰']) for d in self.角們(號, '屬')))

    def 是人的(self, 號) -> bool:
        return 號 in self.代 and self.代[號]['線索'].startswith('人') or self.卡.get(號, {}).get('型別') == '人'

    def 說的是錢(self) -> bool:
        講 = 字表()['只用在價錢']
        return any((self.是錢(x) or (self.是價(x) and self.卡[x]['原形'].lower() != 'amount') for x in self.卡)) or any((w in 講 for _, _, w in self.排)) or any((w in 講 for ws in self.修們.values() for w in ws)) or any((d['角色'] == '主' and self.是店(d['誰']) for d in self.角))

    def 認作物(self, 號) -> bool:
        d = self.卡.get(號)
        return bool(d) and (self.是物(號) or (d['型別'] in ('人', '一群人') and (d['原字'].islower() or (d['位'] == '0' and d['單複'] == '多')) and (not self.角們(號, '屬')) and (號 not in self.店)))

    def 那樣東西(self, 號) -> str:
        for a in self.誰用(號):
            if a['角色'] == '處' and a['號'] in self.動 and (放的 := [d['誰'] for d in self.角們(a['號'], '受') if self.是物(d['誰'])]):
                return 放的[0]
        return 號

    def 前面動(self, 位: int) -> str:
        return max((d['號'] for d in self.動.values() if int(d['位']) < 位), key=lambda x: int(self.動[x]['位']), default='')

    def 後面價(self, 位: int) -> str:
        停 = min((int(d['位']) for d in self.動.values() if int(d['位']) > 位), default=10 ** 6)
        return next((號 for p, 號, _ in self.排 if 位 < p < min(停, 位 + 45) and self.是價(號)), '')

    def 時字(self, 動號) -> str:
        出 = []
        for d in self.角們(動號, '時'):
            x = d['誰']
            if x in self.卡 and self.卡[x]['型別'] == '時間':
                出.append('_'.join([*self.修們.get(x, []), self.卡[x]['原形'].lower()]))
            elif x in self.字 and self.字[x]['原形'].lower() in 字表()['現在']:
                出.append(self.字[x]['原形'].lower())
        return ' '.join(dict.fromkeys(出))

    def 向們(self, 動號) -> str:
        for w in self.修們.get(動號, []):
            if (v := 向(w)):
                return v
        if any((d['依據'] == 'off' for d in self.角們(動號, '從'))):
            return '跌'
        原, 主 = (self.動[動號]['原形'].lower(), _主線())
        if 向(原) or 原 in 主['升'] + 主['使升'] + 主['降'] + 主['使降'] or any((self.是價(d['誰']) or d['誰'] in self.代 for d in self.角們(動號, '主', '受'))) or self.角們(動號, '量'):
            return 向(原, True)
        return ''

@lru_cache(None)
def _大約(w: str) -> bool:
    return bool(re.fullmatch('[a-z]+', w)) and bool(約略量.拆(f'Tom has {w} 5 pens.')[1])

def 人類(屬於: str) -> bool:
    return bool({'person', 'relative', 'kinsman', 'worker', 'adult', 'group', 'gathering', 'organization'} & {w for x in 屬於.split() for w in x.split('_')})

def 文法部件_原形(w: str) -> str:
    import 詞形
    return (詞形.查動詞(w) or {}).get('原形') or w

def _幾成(d) -> bool:
    return '/' in d['值'] and '$' not in d['原字'] or '%' in d['原字'] or (d['值'] == 'x' and 'percent' in d['原字'])

def _一動(句: _句, 號: str) -> list:
    動, 表, 出 = (句.動[號], 字表(), [])
    位, 時, v = (int(動['位'] or 0), 句.時字(號), 句.向們(號))
    價們 = [d for d in 句.角們(號) if 句.是價(d['誰'])]
    受價 = next((d['誰'] for d in 價們 if d['角色'] in ('受', '主', '從')), '')
    比價 = next((d['誰'] for d in 句.角們(號, '比') if 句.是價(d['誰'])), '')
    照 = 句.照(比價 or 受價) if 比價 or 受價 else '沒說'
    原形 = 動['原形'].lower()
    是類 = 句.是.get(號) == '是'
    賣的 = [d for d in 句.角們(號, '受', '為') if 句.是物(d['誰']) or (d['角色'] == '受' and 句.是.get(號) == '用錢換進來' and (句.卡.get(d['誰'], {}).get('型別') == '地方') and 句.卡[d['誰']]['原字'].islower())] + [d for d in 句.角們(號, '處') if d['依據'] == 'on' and 句.是物(d['誰'])]
    if 是類 or not 賣的:
        近 = any((0 < int(n['位']) - 位 - len(動['原字']) <= 5 for n in 句.數))
        賣的 = [d for d in 句.角們(號, '主') if (受價 or (句.是.get(號) == '用錢換出去' and 近)) and 句.是物(d['誰']) or (是類 and d['誰'] in 句.卡 and (not 句.是價(d['誰'])) and (句.卡[d['誰']]['型別'] not in ('時間', '錢')))] + ([] if 是類 else 賣的)
    if not 賣的 and 受價:
        賣的 = [d for d in 句.角們(受價, '內') if 句.認作物(d['誰'])] or [d for d in 句.角們(受價, '屬', '處') if 句.認作物(d['誰'])] or [d for d in 句.角們(號, '主') if 句.是.get(號) == '有' and 句.認作物(d['誰'])]
    if not 賣的:
        賣的 = [d for d in 句.角們(號, '為') if any((m['跟'] == d['誰'] for m in 句.每們)) and 句.卡.get(d['誰'], {}).get('型別') not in (None, '時間', '錢')]
    每有 = any((y['誰'] in 句.卡 for x in [號, *(d['誰'] for d in 句.角們(號) if 句.是錢(d['誰']))] for y in 句.角們(x, '每')))
    if not 賣的 and (not 每有):
        買賣 = 句.是.get(號) in ('用錢換進來', '用錢換出去') or any((句.是錢(d['誰']) for d in 句.角們(號, '價')))
        賣的 = [d for d in 句.角們(號, '為') if 句.認作物(d['誰'])] + [d for d in 句.角們(號, '處') if d['依據'] == 'on' and 句.認作物(d['誰'])] or [d for d in 句.角們(號, '受') if 買賣 and 句.認作物(d['誰'])] or [d for d in 句.角們(號, '主') if 買賣 and (not 句.角們(號, '受')) and 句.認作物(d['誰'])]
    賣的 = list(dict.fromkeys((句.那樣東西(d['誰']) for d in 賣的 if 句.卡[d['誰']]['原形'].lower() not in 表['合起來'])))
    每們 = [y['誰'] for d in [*句.角們(號), {'誰': 號}] if d['誰'] == 號 or 句.是錢(d['誰']) for y in 句.角們(d['誰'], '每') if y['誰'] in 句.卡]
    if 每們 and 句.認作物(每們[0]) and (句.卡[每們[0]]['型別'] != '度量') and (not 賣的 or all((d['依據'].startswith('前面那個') for d in 句.角們(號) if d['誰'] in 賣的))):
        賣的, 每們 = (每們[:1], [])
    主 = [d['誰'] for d in 句.角們(號, '主') if any((m['跟'] == d['誰'] for m in 句.每們))]
    if len(主) == 1 and (not 賣的) and (not 每們) and (主[0] in 句.卡):
        if 是類 and 'mass_unit' in 句.卡[主[0]]['屬於']:
            每們 = 主
        elif 句.是.get(號) in ('做出', '拿到') and 句.是物(主[0]):
            賣的 = 主
    if len(主) == 1 and (not 賣的) and (not 每們) and (主[0] in 句.卡) and 是類 and 是現金(句.卡[主[0]]['原形'].lower()):
        賣的 = 主
    代主 = [d['誰'] for d in 句.角們(號, '主') if d['誰'] in 句.代 and (not 句.代[d['誰']]['線索'].startswith('人'))] if 是類 and (not 賣的) and (not 每們) else []
    各自 = any((d['誰'] in 句.字 and 句.字[d['誰']]['原形'].lower() in 表['各自'] for d in 句.角們(號, '每')))
    量器 = ''
    if len(賣的) == 1 and 句.卡[賣的[0]]['型別'] == '度量' and (裡 := [d['誰'] for d in 句.角們(賣的[0], '內') if 句.是物(d['誰'])]):
        量器, 賣的 = (賣的[0], 裡[:1])
    elif len(賣的) == 2 and len((量 := [x for x in 賣的 if 句.卡[x]['型別'] == '度量'])) == 1 and any((d['誰'] == 量[0] for d in 句.角們(號, '為'))):
        量器, 賣的 = (量[0], [x for x in 賣的 if x != 量[0]])
    東 = '、'.join((句.卡[x]['原形'].lower() for x in 賣的))
    合 = len(賣的) > 1 or any((w in 表['合起來'] for x in [*賣的, *([受價] if 受價 else [])] for w in 句.修們.get(x, []))) or any((d['原形'].lower() in 表['合起來'] for d in [*句.卡.values(), *句.字.values()]))

    def 每幾個(價法, 位) -> tuple:
        樣 = ' '.join((w for w in 句.修們.get(賣的[0], []) if w not in _空修)) if len(賣的) == 1 else ''
        號們 = ' '.join(賣的 or 代主)
        if 每們:
            一份的 = any((d['寫的'] == '每一份' for x in 句.卡 if 句.是錢(x) for d in 句.角們(x, '每')))
            每後 = [min((int(m['位']) for m in 句.數 if int(m['位']) > int(e['位'])), default=-1) for e in 句.每們 if int(e['位']) < 位]
            幾 = [n['值'] for n in 句.多少(每們[0]) if re.match('[\\d.]+$', n['值']) and (int(n['位']) in 每後 if 每後 else not 一份的)]
            每 = 句.卡[每們[0]]['原形'].lower()
            return (樣, 號們, '' if 每 == 東 else 每, 幾[0] if 幾 else '1')
        下個 = min((int(m['位']) for m in 句.數 if int(m['位']) > 位), default=10 ** 6)
        if (緊 := [x['值'] for m in 句.每們 if m['跟'] in 賣的 for x in 句.數 if x['跟'] == m['跟'] and re.match('\\d+$', x['值']) and (int(x['位']) == int(m['位']) + len(m['原字']) + 1)]):
            return (樣, 號們, '', 緊[0])
        各 = 價法 == 'at' or any((w in 表['各自'] for w in 句.修們.get(號, []))) or any((m['跟'] in 賣的 and int(m['位']) < int(句.卡[m['跟']]['位'] or 0) for m in 句.每們)) or any((d['原形'].lower() in 表['各自'] and 位 < int(d['位'] or -1) < 下個 for d in 句.字.values())) or any((位 < int(m['位']) < 下個 and (句.是錢(m['跟']) or m['跟'] in 賣的) for m in 句.每們))
        if 合 and (not 各) and (not (len(賣的) == 1 and any((n['怎麼跟'] == '幾個' and re.match('\\d', n['值']) for n in 句.多少(賣的[0]))))):
            return (樣, 號們, '', '合')
        if 是類 and (同 := [n['值'] for d in 句.角們(號, '為') if 賣的 and d['誰'] in 句.卡 and (句.卡[d['誰']]['原形'].lower() == 東) for n in 句.多少(d['誰']) if re.match('\\d+$', n['值'])]):
            return (樣, 號們, '', 同[0])
        幾 = [n['值'] for y in ([量器] if 量器 else 賣的) for n in 句.多少(y) if n['怎麼跟'] == '幾個' and re.match('\\d+$', n['值'])]
        if len(賣的) == 1 and any((n['跟'] == 賣的[0] and int(n['位']) < 位 < int(句.卡[賣的[0]]['位'] or 0) and (not any((int(e['位']) < int(n['位']) for e in 句.每們))) for n in 句.數)):
            幾 = []
        if 賣的 and (not 幾) and (not 量器) and (not 各) and (not 是類) and (not 受價) and (動['時態'] == '過去') and (句.卡[賣的[0]]['單複'] == '多') and (句.卡[賣的[0]]['原字'].lower() != 句.卡[賣的[0]]['原形'].lower()):
            return (樣, 號們, '', '合')
        return (樣, 號們, 句.卡[量器]['原形'].lower() if 量器 else '', 幾[0] if 賣的 and len(幾) == 1 and (not 各) and (量器 or 句.卡[賣的[0]]['單複'] != '單') else '1')
    打算 = any((a['情形'] == '打算' for a in 句.動.values()))
    有價 = bool(受價 or 比價) or any((句.是價(d['誰']) for d in 句.角們(號))) or any((d['誰'] in 句.代 for d in 句.角們(號, '到', '從'))) or any((句.是店(d['誰']) for d in 句.角們(號, '主')))

    def 變(向值, 值, 單, 照誰, 處, 用):
        出.append(件(處, ('變價', 向值, 值, 單, 照誰, 時, ''), {號, *用}))
    配 = 東 or 受價 or 每們 or any((d['誰'] in 句.代 and '東西' in 句.代[d['誰']]['線索'] for d in 句.角們(號, '主', '受', '為'))) or (句.是.get(號) == '是' and any((d['誰'] in 句.代 and '多' in 句.代[d['誰']]['線索'] for d in 句.角們(號, '主')))) or any((句.卡.get(y['誰'], {}).get('型別') not in (None, '時間', '度量') for d in 句.角們(號) if 句.是錢(d['誰']) for y in 句.角們(d['誰'], '每')))
    賣法 = 原形 not in ('cost', 'sell') and 句.是.get(號) not in ('用錢換進來', '用錢換出去') and (not 受價)

    def 價(值, 哪, 處, 用, 價法=''):
        if not 配 and (not any((句.是價(u) for u in 用))) and (not any((d['角色'] == '價' for d in 句.角們(號) if d['誰'] in 用))):
            手上 = 句.是.get(號) in ('有', '拿到', '交出去', '用掉', '給') and 價法 != 'for' or 原形 in ('spend', 'pay') or '大家分' in 字的用處(原形)
            出.append(件(處, ('沒用', f'{值} 元沒有配到東西，是人手上的錢，歸移轉') if 手上 else ('疑', f'{值} 元是哪樣東西的，沒讀到', '待認領金額'), {號, *用}))
            return
        nonlocal 東, 合
        今 = 原形 == 'be' and len(代主) == 1 and (動['時態'] == '更早' or bool({*句.修們.get(號, []), *時.split()} & {*表['現在']}))
        if not 賣的 and 是類 and 賣法 and (not (代主 and (各自 or 今))) and (not any((句.是價(u) for u in 用))):
            出.append(件(處, ('疑', f'{值} 元說的是什麼，沒寫', '待認領金額'), {號, *用}))
            return
        if len(賣的) == 1 and 賣法 and (句.卡[賣的[0]]['型別'] in ('不明', '地方')) and (not any((句.是物(d['誰']) for d in 句.角們(賣的[0], '內')))) and (錢種 := 一筆錢(東)):
            出.append(件(處, ('沒用', f'{值} 元就是{東}，不是東西的價錢，歸移轉') if 錢種 == '是' else ('疑', f'{東} 是一筆錢還是有標價的東西，分不出'), {號, *用}))
            return
        全 = 賣的[:]
        錢位 = sorted((int(n['位']) for n in 句.數 if '$' in n['原字'] or 句.是錢(n['跟'])))
        if len(全) > 1 and len(錢位) > 1:
            前 = max((q for q in 錢位 if q < 處), default=-1)
            賣的[:] = [x for x in 全 if 前 < int(句.卡[x]['位']) < 處] or 全
            東, 合 = ('、'.join((句.卡[x]['原形'].lower() for x in 賣的)), 合 and len(賣的) > 1)
        修 = 句.修們.get(號, [])
        哪 = 哪 or ('最早' if {*修} & {*表['最早']} or (動['時態'] == '更早' and 原形 in ('be', 'cost')) else '現在' if {*修, *時.split()} & {*表['現在']} else '成交' if 動['情形'] == '發生' and (not 打算) and (句.動[號]['原形'] in ('pay',) or 句.是.get(號) in ('拿到', '用錢換進來')) else '')
        幾個 = 每幾個(價法, 處)
        if 幾個[3] not in ('1', '合') and (not 每們) and (句.是.get(號) in ('用錢換進來', '用錢換出去')) and any((句.是價(u) for u in 句.卡)) and (not any((w in 表['合起來'] for u in 句.卡 if 句.是價(u) for w in 句.修們.get(u, [])))):
            出.append(件(處, ('疑', f'{值} 元是一個的價錢，還是一共的，沒說', '待認領金額'), {號, *用}))
            return
        出.append(件(處, ('價', 值, 哪, 時, 東, *幾個), {號, *用}))
    for d in 句.角們(號):
        x, 角 = (d['誰'], '量' if d['角色'] == '主' and d['依據'] == 'by' and (d['誰'] in 句.字) else d['角色'])
        if 句.是錢(x):
            for n in 句.多少(x):
                if _幾成(n) and '.' not in n['原字']:
                    continue
                if n['怎麼跟'] == '倍':
                    出.append(件(int(n['位']), ('沒用', f"{n['值']} 是幾倍，歸比較"), {號, x}))
                    continue
                if any((句.卡.get(y['誰'], {}).get('型別') == '時間' for y in 句.角們(x, '每'))):
                    出.append(件(int(n['位']), ('沒用', f"{n['值']} 元是每{句.卡[句.角們(x, '每')[0]['誰']]['原形']}的，歸趟"), {號, x}))
                    continue
                if 句.是.get(號) in ('交出去', '給', '拿到') and (not (受價 or 有價)) and any(('又一份' in 字的用處(w) for w in 句.修們.get(x, []))):
                    出.append(件(int(n['位']), ('沒用', f"{n['值']} 元是給來給去的，歸移轉"), {號, x}))
                    continue
                if 角 == '受' and 句.是.get(號) in ('有', '拿到') and (not 受價) and (not 句.後面(n)[0]) and (原形 != 'cost') and (not 每有) and (not any((m['跟'] == y['誰'] for y in 句.角們(號, '為') for m in 句.每們))):
                    出.append(件(int(n['位']), ('沒用', f"{n['值']} 元是人手上的錢，歸移轉"), {號, x}))
                    continue
                if 角 == '從' and d['依據'] == 'from' and (not (受價 or v)):
                    出.append(件(int(n['位']), ('沒用', f"{n['值']} 元是人手上的錢，歸移轉"), {號, x}))
                    continue
                p = int(n['位'])
                後, 後位 = 句.後面(n)
                if any((y['誰'] in 句.字 or y['誰'] in 句.代 or (y['誰'] in 句.卡 and (not 句.是價(y['誰'])) and (not 句.是錢(y['誰'])) and (句.卡[y['誰']]['型別'] != '時間')) for y in 句.角們(號, '比'))):
                    出.append(件(p, ('沒用', f"{n['值']} 是跟別的東西比，歸比較"), {號, x}))
                    continue
                if d['依據'] == 'by' and (not v) and (not 後):
                    出.append(件(p, ('疑', f"{n['原字']} 是漲還是跌，沒讀到", '變多少沒說'), {號, x}))
                    continue
                if 原形 == 'save' and (not any((_幾成(m) for m in 句.數))) and (not any((句.是價(y) for y in 句.卡))) and (not any((句.角們(a['號'], '價') for a in 句.動.values()))):
                    出.append(件(p, ('沒用', f"{n['值']} 元是存起來的錢，歸移轉"), {號, x}))
                    continue
                if 後 and (角 != '價' or 後位 <= p + len(n['原字']) + 9):
                    變(後, n['值'], '元', '', p, [x])
                elif 角 == '受' and v and (not 有價):
                    出.append(件(p, ('沒用', f"{n['值']} 元不是價錢在變，歸移轉"), {號, x}))
                elif 角 == '量' or (角 == '受' and v and (not any(句.角們(號, '價')))):
                    變(v, n['值'], '元', '', p, [x]) if v else 價(n['值'], '', p, [x])
                elif 角 in ('價', '受', '樣', '到', '從', '為'):
                    價(n['值'], '之後' if 角 == '到' and v else '最早' if 角 == '從' and d['依據'] == 'from' else '', p, [x], d['依據'])
        elif 句.是價(x):
            for m in 句.角們(x, '內'):
                for n in 句.多少(m['誰']) if 句.是錢(m['誰']) else ():
                    價(n['值'], {'原來的': '最早', '現在的': '現在'}.get(句.照(x), ''), int(n['位']), [x, m['誰']])
            for n in 句.多少(x):
                if _幾成(n):
                    p, 跟 = (int(n['位']), 句.照(x))
                    if 角 == '量' and v:
                        變(v, n['值'], '成', 跟, p, [x])
                    elif 角 in ('處', '價', '樣', '到'):
                        變('成為', n['值'], '成', '現在的' if 跟 == '沒說' else 跟, p, [x])
        elif x in 句.字:
            for n in 句.多少(x):
                p = int(n['位'])
                if not _幾成(n):
                    continue
                if 是類 and 句.角們(號, '比') and (not 比價):
                    出.append(件(p, ('沒用', f"{n['值']} 是跟別的東西比，歸比較"), {號, x}))
                elif v and 角 in ('量', '受'):
                    變(v, n['值'], '成', 照, p, [x])
                elif 角 == '樣' and (w := next((向(句.字[y]['原形'].lower()) for y in 句.漏 if y in 句.字 and 向(句.字[y]['原形'].lower())), '')):
                    變(w, n['值'], '成', 照, p, [x])
        elif x in 句.卡:
            名 = 句.卡[x]['原形'].lower()
            w = 向(名) or next((v2 for y in 句.修們.get(x, []) if y not in ('more', 'less', 'fewer') and (v2 := 向(y))), '')
            if 向(名):
                for m in 句.角們(x, '內'):
                    for n in 句.多少(m['誰']):
                        if _幾成(n) or '$' in n['原字']:
                            變(向(名), n['值'], '成' if _幾成(n) else '元', '沒說' if _幾成(n) else '', int(n['位']) - (1000 if 角 == '時' and d['依據'] == 'after' else 0), [x, m['誰']])
            for n in 句.多少(x):
                p = int(n['位'])
                if w and (_幾成(n) or '$' in n['原字']):
                    離 = next((句.照(y['誰']) for y in 句.角們(x) if 句.是價(y['誰'])), '沒說')
                    變(w, n['值'], '成' if _幾成(n) else '元', 離 if _幾成(n) else '', p - (1000 if 角 == '時' and d['依據'] == 'after' else 0), [x])
                elif '$' in n['原字'] and n['怎麼跟'] == '修' and (後 := 句.後面(n)[0]):
                    變(後, n['值'], '元', '', p, [x])
                elif '$' in n['原字'] and n['怎麼跟'] == '修':
                    if 每久字(名):
                        出.append(件(p, ('沒用', f"{n['值']} 元是{名}的，歸趟"), {號, x}))
                    elif 名 in 表['合起來']:
                        價(n['值'], '', p, [x], d['依據'])
                    elif 一筆錢(名):
                        出.append(件(p, ('沒用', f"{n['值']} 元就是{名}，歸移轉") if 一筆錢(名) == '是' else ('疑', f'{名} 是一筆錢還是有標價的東西，分不出'), {號, x}))
                    elif 句.緊貼(n, x):
                        賣的[:], 每們[:] = ([x], [])
                        東 = 名
                        出.append(件(p, ('價', n['值'], '最早', 時, 名, ' '.join(句.修們.get(x, [])), x, '', '1'), {號, x}))
                    else:
                        出.append(件(p, ('疑', f"{n['原字']} 跟 {名} 不知道是不是一起的"), {x}))
                elif _幾成(n) and 句.是價(x) is False:
                    出.append(件(p, ('沒用', f"{n['值']} 說的是{句.卡[x]['原字']}，不是價錢"), {x}))
    原 = 動['原形'].lower()
    if 原 in 倍數詞 and 受價:
        變('成為', str(倍數詞[原]), '成', '現在的', 位, [受價])
    有變 = any((x.行[0] == '變價' for x in 出))
    說價 = 受價 or any((x['誰'] in 句.代 for x in 句.角們(號, '受')))
    if not 有變 and (not any((句.是錢(d['誰']) for d in 句.角們(號, '到')))) and 受價 and (v or 原 in 表['變了沒說多少']) and (not any((句.多少(x['誰']) and x['誰'] not in 句.卡 for x in 句.角們(號)))):
        出.append(件(位, ('疑', '價錢變了，沒說多少', '變多少沒說'), {號}))
    if any((d['誰'] in 句.卡 and 句.卡[d['誰']]['原形'].lower() in 表['牌子'] and any(((向(w) or w in ('clearance', 'sale')) and (not {'又一份', '比多少'} & 字的用處(w)) for w in 句.修們.get(d['誰'], []))) for d in 句.角們(號, '受', '帶'))):
        出.append(件(位, ('疑', '貼了降價的牌子，沒說多少', '變多少沒說'), {號}))
    if any((d['怎麼連'] == '若' and 號 in (d['號'], d['對誰']) for d in 句.連)):
        出 = [件(x.位, ('疑', '有 if，不知道這次算不算', '有條件'), x.用) if x.行[0] == '沒用' and '手上' in x.行[1] else x for x in 出]
    if 有變 and 動['情形'] == '沒做':
        出 = [件(x.位, ('沒用', f'{x.行[2]} 說的是沒有'), x.用) if x.行[0] == '變價' else x for x in 出]
    elif 有變 and (因 := (動['情形'] if 動['情形'] not in ('發生', '沒說') else _條件(句, 號))):
        出 = [件(x.位, ('疑', f'漲跌有條件：{因}', '有條件'), x.用) if x.行[0] == '變價' else x for x in 出]
    return 出

def _條件(句: _句, 號: str) -> str:
    全 = [w for ws in 句.修們.values() for w in ws] + [d['原形'].lower() for d in 句.字.values()] + [d['原字'].lower() for d in 句.卡.values()]
    有群 = any((d['型別'] == '人' and d['單複'] == '多' for d in 句.卡.values())) or {'if', 'when', 'you'} & {*全}
    if (w := next((w for w in 全 if w in 字表()['條件'] and (w != 'only' or 有群)), '')):
        return w
    if any((d['怎麼連'] == '若' and 號 in (d['號'], d['對誰']) for d in 句.連)):
        return 'if'
    if any((n['跟'] == d['誰'] for d in 句.角們(號, '為') for n in 句.每們)) and any((n['跟'] == d['誰'] and re.match('\\d', n['值']) for d in 句.角們(號, '為') for n in 句.數)):
        return '每幾個才有'
    人們 = [d['誰'] for d in 句.角們(號, '主') if 句.卡.get(d['誰'], {}).get('型別') == '人' and 句.卡[d['誰']]['單複'] == '多']
    return 句.卡[人們[0]]['原字'] if 人們 and (not 向(句.動[號]['原形'].lower(), True)) else ''

def _沒人認領(句: _句, n):
    p, x = (int(n['位']), n['跟'])
    if (w := 句.不是價(n)):
        return 件(p, ('沒用', w), {x})
    動 = 句.前面動(p) or next(iter(句.動), '')
    時 = 句.時字(動) if 動 else ''
    v, 後位 = 句.後面(n)
    比 = [d['誰'] for d in 句.角們(動, '比')] if 動 else []
    if v and 比 and (not 句.是價(比[0])) and (比[0] in 句.卡) and (句.卡[比[0]]['型別'] != '時間') and (not _幾成(n)):
        return 件(p, ('沒用', f"{n['值']} 是跟別的東西比，歸比較"), {動})
    下 = next((號 for q, 號, _ in 句.排 if q > 後位), '') if v else ''
    if v and 後位 and _幾成(n) and any((q == 後位 and o in ('more', 'less', 'fewer') for q, _, o in 句.排)) and (下 in 句.卡) and (not 句.是價(下)):
        return 件(p, ('沒用', f"{n['值']} 說的是{句.卡[下]['原字']}，不是價錢"), {下})
    if v:
        價 = next((x for x in 比 if 句.是價(x)), '') or 句.後面價(後位)
        行 = ('變價', v, n['值'], '成', 句.照(價) if 價 else '沒說', 時, '') if _幾成(n) else ('變價', v, n['值'], '元', '', 時, '')
    elif _幾成(n) and 句.是價(x) and (n['怎麼跟'] == '其中') and (not (動 and 句.動[動]['原形'].lower() == 'save')) and (句.卡[x]['原形'].lower() != 'amount' or (動 and 句.向們(動))):
        動向 = 句.向們(動) if 動 else ''
        行 = ('變價', 動向 or '成為', n['值'], '成', 句.照(x), 時, '')
    elif _幾成(n) and 動 and (句.動[動]['原形'].lower() != 'save') and (動向 := 句.向們(動)) and (not (x in 句.卡 and (not 句.是價(x)))):
        價 = next((d['誰'] for d in 句.角們(動, '受', '主') if 句.是價(d['誰'])), '')
        行 = ('變價', 動向, n['值'], '成', 句.照(價) if 價 else '沒說', 時, '')
    elif not _幾成(n) and 句.是價(x) and (句.卡[x]['原形'].lower() == 'bill') and (n['怎麼跟'] == '修'):
        return 件(p, ('沒用', f"{n['值']} 元是鈔票的面額"), {x})
    elif not _幾成(n) and (句.是價(x) or any((句.是價(d['誰']) for a in 句.誰用(x) for d in 句.角們(a['號'], '樣')))):
        價 = x if 句.是價(x) else ''
        行 = ('價', n['值'], {'原來的': '最早', '現在的': '現在'}.get(句.照(價), '') if 價 else '', 時, '', '', '', '', '1')
    else:
        return None
    if 行[0] == '變價' and 動 and (因 := (句.動[動]['情形'] if 句.動[動]['情形'] not in ('發生', '沒說') else _條件(句, 動))):
        行 = ('沒用', f"{n['值']} 說的是沒有") if 因 == '沒做' else ('疑', f'漲跌有條件：{因}', '有條件')
    return 件(p, 行, {動, x} - {''})

def _全部(行們: list) -> tuple:
    句 = _句(行們)
    件們 = sorted((x for 號 in 句.動 for x in _一動(句, 號)), key=lambda x: x.位)
    見, 出 = (set(), [])
    不是 = {int(n['位']): w for n in 句.數 if (w := 句.不是價(n))}
    件們 = [件(x.位, ('沒用', 不是[x.位 % 1000]), x.用) if x.位 % 1000 in 不是 else x for x in 件們]
    for x in 件們:
        鑰 = (x.行[0], x.行[1] if x.行[0] == '價' else x.行[2:3], x.位 % 1000)
        if 鑰 not in 見:
            見.add(鑰)
            出.append(x)
    用過 = {x.位 % 1000 for x in 出 if x.行[0] != '疑' or '條件' in x.行[1]}
    for n in 句.數:
        if (_幾成(n) or '$' in n['原字'] or 句.是錢(n['跟'])) and '一個' not in 字的用處(n['原字']) and (int(n['位']) not in 用過) and (x := _沒人認領(句, n)):
            出.append(x)
            用過.add(int(n['位']))
    if any((x.行[0] == '變價' for x in 出)):
        有數動 = {y for x in 出 if x.行[0] == '變價' for y in x.用 if y in 句.動}
        出 = [x for x in 出 if not (x.行[0] == '疑' and '沒說多少' in x.行[1] and x.用 & 有數動)]
    出.sort(key=lambda x: x.位)
    成, 元 = ([x for x in 出 if x.行[0] == '變價' and x.行[3] == '成'], [x for x in 出 if x.行[0] == '變價' and x.行[3] == '元'])
    if len(成) == len(元) == 1 and any((d['原形'].lower() == 'save' for d in 句.動.values())):
        出 = [件(成[0].位, (*成[0].行[:6], 元[0].行[2]), 成[0].用 | 元[0].用)] + [x for x in 出 if x not in 成 + 元]
    界 = {int(n['位']): w for n in 句.數 if (w := 句.界線(n))}
    出 = [x if x.行[0] != '變價' or 句.說的是錢() else 件(x.位, ('沒用', f'{x.行[2]} 看不出說的是錢'), x.用) for x in 出]
    出 = [件(x.位, ('疑', f'{界[x.位 % 1000]}：不是剛好這麼多', '不是剛好'), x.用) if x.行[0] in ('價', '變價') and x.位 % 1000 in 界 else x for x in 出]
    for n in 句.數:
        if (_幾成(n) or '$' in n['原字'] or 句.是錢(n['跟'])) and '一個' not in 字的用處(n['原字']) and (int(n['位']) not in 用過) and (not (n['怎麼跟'] == '倍' and (not 句.說的是錢()))) and (not ('$' not in n['原字'] and n['怎麼跟'] == '幾個' and (句.卡.get(n['跟'], {}).get('型別') == '度量') and (not any((句.是錢(x) or 句.是價(x) for x in 句.卡))))):
            身上 = any((d['角色'] == '帶' and (句.是.get(d['號']) in ('移動', '交出去', '用掉', '用錢換出去') or (句.卡.get(d['號'], {}).get('型別') == '地方' and '移動' in 句.是.values())) for d in 句.角 if d['誰'] == n['跟']))
            自己的 = _幾成(n) and n['怎麼跟'] == '其中' and 句.是錢(n['跟']) and any((d['號'] == n['跟'] and d['角色'] == '屬' for d in 句.角))
            出.append(件(int(n['位']), ('沒用', f"{n['原字']} 是手上的錢的幾分之幾，歸幾成") if 自己的 else ('沒用', f"{n['值']} 元是人手上的錢，歸移轉") if 身上 else ('疑', f"{n['原字']} 沒讀到是什麼", '分不清' if _幾成(n) else '待認領金額'), {n['跟']}))
    return (句, 出)

def 疑們(行們: list) -> list:
    句, 出 = _全部(行們)
    用 = {y for x in 出 if x.行[0] in ('價', '變價') for y in x.用}
    說清 = {n['跟'] for n in 句.數 if n['怎麼跟'] == '其中' and 句.是價(n['跟'])}
    回 = []
    for 行, d in zip((x for x in 行們 if 語.種類(x) == '疑'), 句.疑) if 用 else ():
        號, 因 = (d['號'], d['為什麼'])
        if re.search('沒有誰做的|沒有跟到東西|有數，可是沒進任何一件事', 因) or (號 in 句.字 and 向(句.字[號]['原形'].lower())):
            continue
        if (號 not in 說清 or '沒讀到' not in 因) and (not 號 or 號 in 用):
            回.append(行)
    return 回

def 讀(行們: list, 嚴: bool=True) -> list:
    句, 出 = _全部(行們)
    if 嚴 and (疑 := 疑們(行們)):
        d = 語.取欄(疑[:1], '疑')[0]
        出 = [件(0, ('疑', '基本行沒把握：' + d['為什麼']), {d['號']})]
    回 = []
    for x in 出:
        if x.行[0] == '疑':
            號 = ' '.join(sorted(x.用 - {''}))
            回 += [語.行('疑', 號, x.行[1], '價錢'), 語.行('疑種', 號, x.行[1], x.行[2] if len(x.行) > 2 else '分不清', str(x.位 % 1000), '價錢')]
        else:
            回.append(語.行(*x.行, *([] if x.行[0] == '沒用' else [str(x.位 % 1000)])))
    return 回
