# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import importlib.util
import re
from collections import namedtuple
from fractions import Fraction as F
import 螺旋語 as 語
import 補空格
from 讀者寫行 import 字表, 數們
提 = namedtuple('提', '號 類 字 位')
指揮 = '讀者指揮'
無關 = '沒有讀者認這一句'
事件詞 = {'移轉', '取分'}

def 拆(行: str, 留引: bool=False) -> list:
    堆 = [[]]
    for w in re.findall('"[^"]*"|[()]|[^()"\\s]+', 行):
        if w == '(':
            堆.append([])
        elif w == ')':
            內 = 堆.pop()
            堆[-1].append(內)
        else:
            堆[-1].append(w if 留引 else w.strip('"'))
    if len(堆) != 1 or len(堆[0]) != 1 or (not isinstance(堆[0][0], list)):
        raise ValueError(f'不是一行積木：{行}')
    return 堆[0][0]

def _組(x) -> str:
    return '(' + ' '.join(map(_組, x)) + ')' if isinstance(x, (list, tuple)) else str(x)

def _攤(x) -> list:
    return [z for y in x for z in _攤(y)] if isinstance(x, (list, tuple)) else [x]

def _積木(行們, 留引=False) -> list:
    return [拆(x, 留引) for x in 行們 if 語.種類(x) == '事實']

def 事實們(行們) -> list:
    return [x for x in _積木(行們) if x[0] != '源']

def _源們(行們) -> dict:
    return {x[1]: x for x in _積木(行們) if x[0] == '源'}

def _文們(源: list) -> list:
    return [(x[1].split('@')[0], int(x[1].split('@')[1]), x[2].strip('"')) for x in 源[5:] if x[0] == '文']

def _換(x, 表: dict):
    return [_換(y, 表) for y in x] if isinstance(x, list) else re.sub('空\\d+', lambda m: 表.get(m[0], m[0]), str(x))

def _叫(讀, 句: str) -> list:
    誰 = getattr(讀, '__name__', '讀者')
    try:
        行們 = list(讀(句))
        因 = _不合(行們, 句)
    except Exception as e:
        因 = f'{type(e).__name__} {e}'
    return [語.行('不懂', 誰, 因, 句)] if 因 else 行們

def _不合(行們: list, 句: str) -> str:
    表, 數 = (語.版本表(), {d.位: d for d in 數們(句)})
    if (多 := ({語.種類(x) for x in 行們} - {'事實', '空', '不懂'})):
        return f"讀者不能寫這種行：{'、'.join(sorted(多))}"
    空們 = {d['代號']: d for d in 語.取欄(行們, '空')}
    for d in 空們.values():
        字, _, 位 = d['原字'].rpartition('@')
        if d['缺'] not in 表['缺'] or (位 and (not 句.startswith(字, int(位)))):
            return f"空格寫錯：{d['代號']}"
    源們, 件們, 用過 = (_源們(行們), [], set())
    for f in (x for x in _積木(行們, 留引=True) if x[0] != '源'):
        種, 件, 時, *格們 = f
        if not 語.詞版(種):
            return f'版本表沒有這個詞：{種}'
        if not 件.isdigit() or 件 in 件們:
            return f'編號要由指揮配：{件}'
        件們.append(件)
        if 時 not in 表['時點'] or 時 == '說明':
            return f'時點要由指揮配：{時}'
        if 種 == '早於':
            continue
        質 = [x[1] for x in 格們 if isinstance(x, list) and x[0] == '性質']
        if (錯 := [x for x in 質 if 表['性質'].get(x, {}).get('掛在') != 種]):
            return f'{種} 不能有這種性質：{錯[0]}'
        if len(格們) - len(質) != len(表['詞'][種]['參']):
            return f"{種} 要 {len(表['詞'][種]['參'])} 格：{'、'.join(表['詞'][種]['參'])}"
        源 = 源們.get(件)
        if not 源 or 源[3] != '本句':
            return f'沒寫來源：{件}'
        文 = _文們(源)
        if (錯 := [w for _, p, w in 文 if not 句.startswith(w, p)]):
            return f'來源的位置對不上：{錯[0]}'
        字們, 值們 = ({f'"{w}"' for _, _, w in 文}, {數[p].值 for _, p, _ in 文 if p in 數})
        for x in _攤(格們):
            if x in 空們:
                用過.add(x)
            elif x.startswith('"') and x not in 字們 or (not x.startswith('"') and x.removeprefix('-') not in 值們 and (x not in ('外', '倍', '差', '部', '性質', *表['性質']))):
                return f'{x} 不是這一句寫的，也沒留空格'
    if (剩 := (set(空們) - 用過)):
        return f"空格沒用到：{'、'.join(sorted(剩))}"
    if (錯 := [f for f in 事實們(行們) if f[0] == '早於' and (not {*f[3:]} <= {*件們})]):
        return f'早於 指到沒有的事：{錯[0]}'
    return ''

def _用到(行們: list) -> set:
    return {p for 源 in _源們(行們).values() for _, p, _ in _文們(源)}

def 讀一句(句: str, 讀者們: list) -> list:
    數 = 數們(句)
    交 = [行們 for 讀 in 讀者們 if (行們 := _叫(讀, 句))]
    if (壞 := [x for 行們 in 交 for x in 行們 if 語.種類(x) == '不懂']):
        return [壞]
    位們 = {d.位 for d in 數}
    用 = [p for 行們 in 交 for p in _用到(行們) & 位們]
    if len(用) != len(set(用)):
        return [[語.行('不懂', '、'.join(sorted((_源們(行們)['1'][2] for 行們 in 交))), '同一個數兩支讀者都認', 句)]]
    if (漏 := [d.字 for d in 數 if d.位 not in 用]):
        return [[語.行('不懂', 指揮, '、'.join(漏), 句)]]
    return sorted(交, key=lambda 行們: min(_用到(行們), default=0))

class 指揮帳:

    def __init__(self, 行們):
        self.行們, self.提過, self.提到們 = (list(行們), {}, [])
        for d in 語.取欄(self.行們, '句'):
            們 = [提(a, b, c, int(p)) for a, b, c, p in (re.fullmatch('(.+?)=(.+?)=(.+)@(\\d+)', x).groups() for x in d['提到'].split('、') if x)]
            self.提到們.insert(0, (int(d['號']), 們))
            for x in 們:
                self.提過.setdefault(x.號, x)
        self.事實 = 事實們(self.行們)
        self.填 = {d['代號']: d['填了'] for d in 語.取欄(self.行們, '填')}
        self.未定 = {d['代號']: d['候選'].split() for d in 語.取欄(self.行們, '未定')}
        self.t = max((int(f[2][1:]) for f in self.事實 if f[0] != '早於'), default=0)

    @property
    def 句號(self) -> int:
        return self.提到們[0][0] if self.提到們 else -1

    def 可能是(self, 格: str) -> list:
        return [self.填[格]] if 格 in self.填 else self.未定.get(格, [格])

    def 有的(self, 人: str, 除了: str) -> list:
        人們 = set(self.可能是(人))
        return [(o, f[1]) for f in self.事實 if f[1] != 除了 for 主, 物 in _帳格(f) if 人們 & set(self.可能是(主)) for o in self.可能是(物) if o in self.提過]

def _帳格(f: list) -> list:
    種, 參 = (f[0], f[3:])
    if 種 == '量':
        return [(參[0], 參[1])]
    if 種 in ('移轉', '取分', '比較'):
        return [(x, 參[2]) for x in 參[:2] if x != '外']
    if 種 == '加總':
        return [tuple(x.split('@')[0].split('.', 1)) for x in 參[1][1:]]
    return []

def _大類(字: str, 原: str, 主位: bool, 專名: bool) -> str:
    import 骨架
    類 = 骨架.名類源(原 if 專名 else 字, '主' if 主位 else '受')[0]
    if 類 == '物品' and _是容器(字.split()[-1]):
        return '容器'
    return {'受體': '未定' if 專名 else '物品', '主體': '未定'}.get(類, 類)

def _是容器(字: str) -> bool:
    from 詞網帳 import wn
    義 = wn.synsets(字, 'n')
    return bool(義) and any((x.name() == 'container.n.01' for p in 義[0].hypernym_paths() for x in p))

def 提到(句: str, 行們) -> str:
    import 骨架
    帳, 表, 出 = (指揮帳(行們), 語.版本表()['運算大類'], [])
    舊 = {x.字.lower(): x for x in 帳.提過.values()}
    數位 = {i for d in 數們(句) for i in range(d.位, d.位 + len(d.字)) if d.字 != '$'}
    文 = 骨架._剖(re.sub('\\bx\\b', '7', 句))
    for t in 文:
        if t.text == '$':
            字, 位, 類 = ('dollar', t.idx, '錢')
        elif t.pos_ in ('NOUN', 'PROPN') and t.dep_ != 'compound' and (t.idx not in 數位) and (t.text.lower() not in 字表()['不算東西的字']):
            前 = [c for c in t.children if c.i < t.i and c.dep_ in ('compound', 'amod') and (c.idx not in 數位) and (c.text.lower() not in 字表()['不算名字的形容詞'])]
            頭 = t.text if t.pos_ == 'PROPN' else 骨架._原形(t)
            字, 位 = (' '.join([c.text if t.pos_ == 'PROPN' else c.text.lower() for c in 前] + [頭]), min([c.idx for c in 前] + [t.idx]))
            類 = _大類(字, t.text, t.dep_ in ('nsubj', 'nsubjpass', 'dative'), t.pos_ == 'PROPN')
        else:
            continue
        有 = 舊.get(字.lower())
        主 = next((c for c in t.head.children if c.dep_ == 'nsubj'), None) if t.dep_ == 'attr' and 類 == '人' else None
        if not 有 and 主 is not None and 舊.get(主.text.lower()):
            有 = 舊[字.lower()] = 舊[主.text.lower()]._replace(字=字)
        if not 有:
            號 = 表[類] + _第幾個(1 + sum((x.類 == 類 for x in 舊.values())))
            有 = 舊[字.lower()] = 提(號, 類, 字, 位)
        出.append(f'{有.號}={有.類}={有.字}@{位}')
    return 語.行('句', 帳.句號 + 1, '、'.join(出))

def _第幾個(n: int) -> str:
    出 = ''
    while n:
        n, r = divmod(n - 1, 26)
        出 = chr(65 + r) + 出
    return 出

def _認名字(句: str, 位: int, 字: str, 提到們: list) -> str:

    def 重疊(x):
        長 = 1 if 句[x.位] == '$' else len(x.字)
        return min(位 + len(字), x.位 + 長) - max(位, x.位)
    中 = sorted((x for x in 提到們 if 重疊(x) > 0), key=重疊)
    if not 中:
        raise ValueError(f'不認得這個名字：{字}')
    return 中[-1].號

def _先後(件們: list, 早: list) -> list:
    出 = list(件們)
    for 前, 後 in 早 * len(早):
        if 出.index(前) > 出.index(後):
            出.remove(前)
            出.insert(出.index(後), 前)
    return 出

def _組一句(句: str, 交們: list, 行們: list) -> list:
    出 = [提到(句, 行們)]
    if not 交們:
        return 出 if _背景(句, 出) else 出 + [語.行('不懂', 指揮, 無關, 句)]
    if 語.種類(交們[0][0]) == '不懂':
        return 出 + 交們[0]
    帳 = 指揮帳([*行們, *出])
    本句 = 帳.提到們[0][1]
    已有 = len(語.取(行們, '空'))
    事們, 空行, 早, 源們 = ({}, [], [], {})
    for 交 in 交們:
        移件, 移空 = (len(事們) + len(早), 已有 + len(空行))

        def 空換(x, 移=移空):
            return re.sub('空(\\d+)', lambda m: f'空{int(m[1]) + 移}', x)
        空行 += [空換(x) for x in 交 if 語.種類(x) == '空']
        源 = _源們(交)
        for f in (x for x in _積木(交, 留引=True) if x[0] != '源'):
            件 = int(f[1]) + 移件
            if f[0] == '早於':
                早.append((件, *(int(x) + 移件 for x in f[3:])))
                continue
            名 = {f'"{w}"': _認名字(句, p, w, 本句) for _, p, w in _文們(源[f[1]]) if f'"{w}"' in _攤(f[3:])}

            def 認(x, 名=名):
                return [認(y) for y in x] if isinstance(x, list) else 名.get(x, 空換(x))
            事們[件] = (f[0], f[2], [認(x) for x in f[3:]])
            源們[件] = 源[f[1]]
    t, 時 = (帳.t, {})
    for 件 in _先後(list(事們), [x[1:] for x in 早]):
        種, 說 = 事們[件][:2]
        t += 種 in 事件詞
        時[件] = 0 if 說 == '起初' and 種 not in 事件詞 else t
    for 件, (種, _, 參) in 事們.items():
        if 種 == '加總':
            參 = [參[0], ['部', *(f'{p}.{o}@t{時[件]}' for p, o in 參[1][1:])]]
        號 = f'S{帳.句號}.{件}'
        文 = [f'(文 {格}@{p} "{w}")' for 格, p, w in _文們(源們[件])]
        出 += [_組([種, 號, f't{時[件]}', *參]), f"(源 {號} {源們[件][2]} 句{帳.句號} {源們[件][4]} _ {' '.join(文)})"]
    出 += [f'(早於 S{帳.句號}.{件} t{時[前]} S{帳.句號}.{前} S{帳.句號}.{後})' for 件, 前, 後 in 早] + 空行
    return _補空格(句, 出, 行們)

def _補空格(句: str, 新: list, 行們: list) -> list:
    新 = list(新)
    空們 = sorted(語.取欄(新, '空'), key=lambda d: ['人', '東西', '數'].index(d['缺']))
    for 空 in 空們:
        帳, 代 = (指揮帳([*行們, *新]), 空['代號'])
        f, 旁 = next(((f, 旁) for f in 帳.事實 if (旁 := _同一件的(f, 代)) is not None))
        if 空['缺'] == '數':
            新.append(語.行('填', 代, f"k{1 + sum((x.startswith('k') for x in 帳.填.values()))}", '沒寫多少，設成未知數', '', 指揮))
            continue
        字, _, 位 = 空['原字'].rpartition('@')
        提到們 = [(帳.句號, [x for x in 帳.提到們[0][1] if not 位 or x.位 < int(位)]), *帳.提到們[1:]]
        if 空['缺'] == '人':
            候 = 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁])
        else:
            候 = 補空格.找東西(next((有 for x in 旁 if (有 := 帳.有的(x, f[1]))), []), 提到們)
        候 = 補空格.分類別(空, 候, 帳.提過)
        if not 候:
            return 新 + [語.行('不懂', 指揮, f"{代} 補不上：{空['原字'] or '沒寫'}（{空['缺']}）", 句)]
        們 = ' '.join((h for h, _ in 候))
        新.append(語.行('填', 代, 候[0][0], 候[0][1], 們, 指揮) if len(候) == 1 else 語.行('未定', 代, 們, 指揮, 句))
    return 新

def _同一件的(f: list, 代: str):
    for p, o in (組 := _帳格(f)):
        if 代 in (p, o) and f[0] == '加總':
            return [] if 代 == p else [p]
    if 代 not in _攤(f[3:]) or f[0] == '加總':
        return None
    人們 = [p for p, _ in 組 if p != 代]
    return 人們[::-1] if f[0] == '比較' else 人們

def _背景(句: str, 本: list) -> bool:
    return not any((x.類 not in ('人', '組織') for x in 指揮帳(本).提過.values())) and (not {w.lower() for w in re.findall('[A-Za-z]+', 句)} & set(字表()['指東西的代名詞']))

def _可能無關(新: list, 句: str) -> bool:
    return [d['詞'] for d in 語.取欄(新, '不懂')] == [無關] and (not 數們(句)) and (not {w.lower() for w in re.findall('[A-Za-z]+', 句)} & set(字表()['代名詞']))

def 收描述(句們: list, 讀者們: list, 行們=(), 順序=None) -> list:
    交 = {i: 讀一句(句們[i], 讀者們) for i in 順序 or range(len(句們))}
    行們 = list(行們)
    for i, 句 in enumerate(句們):
        try:
            新 = _組一句(句, 交[i], 行們)
        except ValueError as e:
            新 = [提到(句, 行們), 語.行('不懂', 指揮, str(e), 句)]
        行們 += 新
        if any((語.種類(x) == '不懂' for x in 新)) and (not _可能無關(新, 句)):
            break
    return 行們

def _要緊的不懂(行們: list, 問行們: list):
    問到 = [x.字.lower() for x in 指揮帳(問行們).提過.values()]
    提到們 = []
    for x in 行們:
        if 語.種類(x) == '句':
            提到們 = [y.字.lower() for y in 指揮帳([x]).提過.values()]
        elif 語.種類(x) == '不懂':
            d = 語.取欄([x], '不懂')[0]
            if not _可能無關([x], d['原句']) or any((a.split()[-1] == b.split()[-1] for a in 提到們 for b in 問到)):
                return d
    return None

def _同類(要: str, 有們, 提過: dict) -> list:
    if 要 in 有們:
        return [要]
    名 = 提過[要].字.lower()
    return [x for x in 有們 if 提過[x].字.lower().endswith(' ' + 名)]

def _對格(找: list, 事們: list, 源們: dict, 提過: dict, 末: int) -> tuple:
    種, t, 參 = (找[0], int(找[2][1:]), 找[3:])
    現 = 0 if t == 0 else 末

    def 格們(人, 物):
        有 = [o for p, o in dict.fromkeys((g for f in 事們 for g in _帳格(f))) if p == 人]
        return [f'{人}.{o}@t{現}' for o in _同類(物, 有, 提過)]

    def 叫(號):
        return 提過[號].字 if 號 in 提過 else 號
    if 種 in ('量', '加總'):
        對 = [(參[0], 參[1])] if 種 == '量' else [tuple(x.split('@')[0].split('.')) for x in 參[1][1:]]
        出 = [格們(*x) for x in 對]
        if (缺 := next((x for x, g in zip(對, 出) if not g), None)):
            return (None, f'表上沒有 {叫(缺[0])} 的 {叫(缺[1])}')
        格 = list(dict.fromkeys(sum(出, [])))
        return (格[0] if len(格) == 1 else ' + '.join((f'({g})' for g in 格)), '')
    if 種 == '比較' and 參[3] == '差':
        甲, 乙 = (格們(參[0], 參[2]), 格們(參[1], 參[2]))
        if not 甲 or not 乙:
            return (None, f'表上沒有 {叫(參[1] if 甲 else 參[0])} 的 {叫(參[2])}')
        a, b = (f"({' + '.join(g)})" for g in (甲, 乙))
        return (f'{a} - {b}' if 參[4] == 'x' else f'{b} - {a}', '')
    if 種 == '移轉':
        中 = [f for f in 事們 if f[0] == 種 and f[5] in _同類(參[2], [f[5]], 提過) and all((q in ('外', v) for q, v in zip(參[:2], f[3:5]))) and (源們[f[1]][4] == 源們[找[1]][4])]
        if len(中) != 1:
            return (None, f'{叫(參[0])}→{叫(參[1])} 的 {叫(參[2])}：' + (f'表上有 {len(中)} 筆，不知道問哪一次' if 中 else '表上沒有這件事'))
        return (('對到', 中[0][6]), '')
    return (None, f'還不會拿「{種}」去表上對')

def _成簿(事們: list, 提過: dict, 問):
    import 思考迴圈 as T
    import 思考迴圈_翻成交換格式 as 翻
    簿 = 翻._簿(T)
    事們 = [f for f in 事們 if f[0] != '早於' and ['性質', '上限'] not in f]
    for x in 提過.values():
        (簿.人 if any((x.號 == p for f in 事們 for p, _ in _帳格(f))) else 簿.物).setdefault(x.字, x.號)

    def 值(v):
        if re.fullmatch('k\\d+', str(v)):
            簿.量名[v] = None
        return F(v) if re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(v)) else v
    見 = set()
    for f in sorted(事們, key=lambda f: int(f[2][1:])):
        種, 號, t, 參 = (f[0], f[1], int(f[2][1:]), f[3:])
        if 種 == '移轉':
            for 格 in _帳格(f):
                if 格 not in 見:
                    名 = 簿.新量名('起')
                    簿.量名[名], 簿.量角色[名] = (None, {'預設候選': True})
                    簿.事實.append(('量', f'P{len(簿.事實)}', 0, *格, 名))
        見 |= set(_帳格(f))
        簿.事實.append((種, 號, t, 值(參[0]), 參[1][1:]) if 種 == '加總' else (種, 號, t, *map(值, 參)))
    簿.無起始0 = set(簿.物.values())
    if isinstance(問, tuple):
        數 = 值(問[1])
        問 = 數 if isinstance(數, str) else '問到的'
        簿.量名.setdefault(問, 數)
    簿.問 = 問
    return 簿

def 查(行們: list, 問行們: list, 題: str) -> dict:
    import 交模擬算
    import 指揮 as 主指揮

    def 拒(因):
        return {'判': '拒', '答': None, '因': 因, '選': [], '表': ''}
    全 = [*行們, *問行們]
    帳, 源們 = (指揮帳(全), _源們(全))
    表上 = [_換(f, 帳.填) for f in 事實們(行們)]
    找們 = [_換(f, 帳.填) for f in 事實們(問行們) if {'x', '-x'} & set(_攤(f))]
    if len(找們) != 1:
        return 拒('問句讀不出要找哪一格')
    末, 因們 = (指揮帳(行們).t, [])

    def 試(選):
        事們 = [_換(f, 選) for f in 表上]
        問, 不對 = _對格(_換(找們[0], 選), 事們, 源們, 帳.提過, 末)
        if not 問:
            因們.append(不對)
            return None
        _, 表, r = 主指揮.收事實交模擬(題, _成簿(事們, 帳.提過, 問))
        v = 交模擬算.轉成分數(r.get('值')) if r.get('判') == '答' else None
        return (v, 表, r.get('拒因') or r.get('判'))
    成 = 補空格.看問句(帳.未定, 試)
    if not 成:
        return 拒(因們[0])
    if (壞 := next((r for _, r in 成 if r[0] is None or r[0] < 0), None)):
        return 拒(f"表對上了但算不出：{(壞[2] if 壞[0] is None else '少過頭，變成負的')}")
    if len({v for _, (v, _, _) in 成}) > 1:
        return 拒(f"有兩種讀法，答案不同（{'、'.join((str(v) for _, (v, _, _) in 成))}）：{語.取欄(全, '未定')[0]['原句']}")
    選行 = [語.行('選', 代, 們.pop(), f'問句：{題文末句(題)}', 指揮) for 代 in 帳.未定 if len((們 := {選[代] for 選, _ in 成})) == 1]
    v, 表, _ = 成[0][1]
    return {'判': '答', '答': v, '因': '', '選': 選行, '表': 表}

def 題文末句(題: str) -> str:
    import 題文正規
    return 題文正規.切句(題)[-1]

def 切題(題: str) -> tuple:
    import 題文正規
    if importlib.util.find_spec('描述搬到前面'):
        題 = importlib.import_module('描述搬到前面').照題(題)
    句們 = 題文正規.切句(題)
    return (句們[:-1], 句們[-1])

def 問句轉換(問句: str, 前文: str='') -> str:
    import 問句還原
    還 = 問句還原.還原(問句, 前文, 省物=True)
    return re.sub(' +(?=[ .])', '', 還[0].replace(問句還原.占, 'x')) if 還 else ''

def 讀者們() -> list:
    return [getattr(importlib.import_module(x.split(':')[0]), x.split(':')[1]) for x in 字表()['讀者們']]

def 解(題: str, 用=None) -> dict:
    用 = 讀者們() if 用 is None else 用
    描述, 問句 = 切題(題)
    果 = {'判': '拒', '答': None, '因': '', '行們': [], '問行們': [], '選': [], '表': ''}
    if any((s.endswith('?') for s in 描述)) or not 問句.endswith('?'):
        return {**果, '因': '要剛好一個問句，放在最後'}
    果['行們'] = 收描述(描述, 用)
    if (壞 := _要緊的不懂(果['行們'], [])):
        return {**果, '因': f"描述沒讀懂（{壞['詞']}）：{壞['原句']}"}
    if not (空句 := 問句轉換(問句, ' '.join(描述))):
        return {**果, '因': f'問句換不成描述：{問句}'}
    果['問行們'] = 收描述([空句], 用, 果['行們'])[len(果['行們']):]
    if (壞 := 語.取欄(果['問行們'], '不懂')):
        return {**果, '因': f"問的那句沒讀懂（{壞[0]['詞']}）：{空句}"}
    if (壞 := _要緊的不懂(果['行們'], 果['問行們'])):
        return {**果, '因': f"描述有一句沒讀懂，講的正是問的人或東西：{壞['原句']}"}
    return {**果, **查(果['行們'], 果['問行們'], 題)}

def 重播用原表(行們: list) -> dict:
    欄 = {'量': ('主體', '物品', '值'), '移轉': ('給方', '收方', '物品', '值')}
    原 = {'名': {}, '事件': {}, '源': {}, '順序': [], '附行': []}
    for x in 行們:
        種 = 語.種類(x)
        if 種 != '事實':
            原['附行'].append([種, *語.取欄([x], 種)[0].values()])
            原['順序'].append([種, len(原['附行']) - 1])
            continue
        種, 號, *參 = 拆(x)
        if 種 == '源':
            原['源'][號] = 參
        else:
            原['事件'][號] = {'種類': 種, '時間': 參[0], **dict(zip(欄[種], 參[1:]))}
        原['順序'].append([種, 號])
    return 原
if __name__ == '__main__':
    import sys
    r = 解(' '.join(sys.argv[1:]))
    print('\n'.join([*r['行們'], '── 要找的', *r['問行們'], *r['選'], f"{r['判']} {r['答']} {r['因']}"]))
