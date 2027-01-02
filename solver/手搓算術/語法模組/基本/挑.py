# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.共用 import 動的號

@lru_cache(maxsize=1)
def 表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(maxsize=4096)
def _動類(原形: str) -> str:
    from 詞網帳 import wn
    義 = wn.synsets(原形, 'v')
    return 義[0].lexname() if 義 else ''

@lru_cache(maxsize=4096)
def _也是地方(原形: str) -> bool:
    import 文法部件 as 部
    return 部.主型(原形) == '地方' or 'facility.n.01' in 部._上位(部._義(原形)[:1])

@lru_cache(maxsize=8192)
def _真的地名(字: str) -> bool:
    import 文法部件 as 部
    from 詞網帳 import wn
    return any((set(部._上位(x.instance_hypernyms())) & set(表()['真的地名']) for x in wn.synsets(字, 'n') if x.instance_hypernyms()))
看不出 = '看不出它在做什麼'

class _讀法:

    def __init__(self, 行們: list, 位: int, 型: str):
        self.型, self.行們 = (型, 行們)
        self.我 = next((d for d in 語.取欄(行們, '詞') if d['位'] == str(位)), None)
        self.類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
        self.角 = [d for d in 語.取欄(行們, '角') if self.我 and d['誰'] == self.我['號']]

    def 不通(self) -> str:
        if self.我 is None:
            return 看不出
        if self.我['型別'] != self.型:
            return '整個詞讀成' + self.我['型別']
        if any((d['號'] == self.我['號'] for d in 語.取欄(self.行們, '疑'))):
            return 看不出
        規 = 表()['讀得通嗎'][self.型]
        if any((d['角色'] in 規.get('有就通', ()) for d in self.角)):
            return ''
        for d in self.角:
            什麼, 做 = (d['角色'], self.類.get(d['號'], ''))
            if '只能' in 規 and 什麼 not in 規['只能'] and (做 not in 規['除外']):
                return f'{self.型}在當「{什麼}」'
            for 角, 做們, 因 in 規.get('不能', ()):
                if 什麼 == 角 and (not 做們 or 做 in 做們):
                    return 因
            if self.型 == '人' and 什麼 == '主' and (d['依據'] == '在那裡'):
                return '東西在人裡面'
            if 什麼 == '主' and '主只配' in 規 and (做 not in 規['主只配']):
                return self.型 + '在做事'
            if 什麼 in ('到', '從') and 動的號(d['號']) and ('到只配' in 規) and (做 not in 規['到只配']):
                return '給的是' + self.型
        return ''

    def 合(self, 條: dict) -> bool:
        詞 = {d['號']: d for d in 語.取欄(self.行們, '詞')}
        動 = {d['號']: d for d in 語.取欄(self.行們, '動')}
        全角 = 語.取欄(self.行們, '角')
        for d in self.角:
            if d['角色'] != 條['角'] or ('動作' in 條 and self.類.get(d['號'], '') not in 條['動作']):
                continue
            if '動類' in 條 and _動類(動.get(d['號'], {}).get('原形', '')) not in 條['動類']:
                continue
            if any((r['號'] == d['號'] and (r['角色'] in 條.get('同一件沒有', ()) or r['依據'] in 條.get('前面沒有', ())) for r in 全角)) or ('同一件有' in 條 and (not any((r['號'] == d['號'] and r['角色'] in 條['同一件有'] for r in 全角)))):
                continue
            if '前面有' in 條 and (not any((r['號'] == d['號'] and r['角色'] == '時' and (r['依據'] in 條['前面有']) for r in 全角))):
                continue
            if '主是' in 條 and (not any((r['號'] == d['號'] and r['角色'] == '主' and (r['誰'] in 詞) and (詞[r['誰']]['型別'] in 條['主是']) for r in 全角))):
                continue
            if '受' in 條:
                受們 = [詞[r['誰']] for r in 全角 if r['號'] == d['號'] and r['角色'] == '受' and (r['誰'] in 詞)]
                型們 = {'地方' if _也是地方(x['原形']) else x['型別'] for x in 受們}
                if not 型們 or not 型們 <= set(條['受']) or (條.get('受後面沒有別的') and any((r['號'] == x['號'] and r['角色'] == '內' for x in 受們 for r in 全角))):
                    continue
            return True
        return False

def _連著的名字(句: str, 位: int) -> bool:
    import 文法部件 as 部
    m = re.search('([A-Z][a-z]+) $', 句[:位])
    return bool(m) and bool(部._義(m[1].lower())) and (部.主型(m[1].lower()) != '人')

def 挑一個(讀, 位: int, 候們: list, 原: str) -> tuple:
    法 = {k: _讀法(讀(k), 位, k) for k in 候們}
    因 = {k: v.不通() for k, v in 法.items()}
    剩 = [k for k in 候們 if not 因[k]]
    刪 = '、'.join((f'當{k}：{v}' for k, v in 因.items() if v))
    for 條 in 表()['看它在做什麼']:
        if set(條['候']) <= set(候們) and any((法[k].合(條) for k in 剩)):
            return (條.get('是'), '分不出' if '是' not in 條 else '推的', 條['因'])
    if 原 in 剩:
        for 贏, 輸 in 表()['先贏']['誰']:
            if 原 == 輸 and 贏 in 剩 and any((d['角色'] in 表()['先贏']['角'] for d in 法[贏].角)):
                return (贏, '推的', f'{贏}和{輸}都讀得通，{贏}先')
        return (原, '照原來', '讀得通')
    if len(剩) == 1 and (not 原 or 因.get(原) != 看不出):
        return (剩[0], '推的', 刪)
    return (None, '沒定', 刪 or '、'.join(剩) + '都讀得通')

def _一串日子(句: str) -> set:
    from 基本.共用 import 表 as 共用表
    日 = {w for w in 共用表()['時間字']}
    出 = set()
    for m in re.finditer('\\b(?:[Ii]n|[Oo]n|[Dd]uring) ([A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+)\\b', 句):
        們 = [*re.finditer('[A-Z][a-z]+', m[1])]
        if all((k[0].lower() in 日 for k in 們)):
            出 |= {m.start(1) + k.start() for k in 們}
    return 出

def 挑(句: str, 行們: list) -> tuple:
    import 基本
    import 句子成分
    import 詞形
    from 基本 import 多義的
    詞 = {d['位']: d for d in 語.取欄(行們, '詞')}
    當, 出 = ({}, [])
    日們 = _一串日子(句)
    for m in re.finditer("(?<![\\w'’-])[A-Z][a-z]+(?![\\w-])", 句):
        們 = [k for k in 多義的.候選(m[0]) if k in 表()['先管']]
        卡 = 詞.get(str(m.start()), {})
        原 = 卡.get('型別', '')
        if m.start() in 日們:
            if 原 != '時間':
                當[m.start()] = '時間'
                出.append((m.start(), '時間', '推的', '排在一起的都是日子', '人 時間'))
            continue
        if 卡 and 卡['原字'] != m[0] or _連著的名字(句, m.start()):
            continue
        if 們 == ['人'] and 原 == '時間' and 句子成分.是人名(m[0]):
            們 = ['人', '時間']
        elif 們 == ['人'] and 原 in 表()['也能當名字']:
            法 = _讀法(基本.照著讀(句, 當={**當, m.start(): '人'}), m.start(), '人')
            if 卡['單複'] == '多' and 詞形.幹(m[0].lower()) not in (None, '', m[0].lower()) and (not any((法.合(x) for x in 表()['也能當名字']['東西']))):
                continue
            if not 法.不通() and (條 := next((x for x in 表()['也能當名字'][原] if 法.合(x)), None)):
                當[m.start()] = '人'
                出.append((m.start(), '人', '推的', 條['因'], '人 ' + 原))
            continue
        if '地方' in 們 and (not _真的地名(m[0])):
            們.remove('地方')
        if len(們) < 2 or (not 原 and '時間' not in 們):
            continue
        if 原 == '地方' and '人' in 們 and 句子成分.是人名(m[0]) and (比 := re.match(' (?:is|was|will be) .*?\\b(?:years? old\\b|(?:ahead|behind|older|younger|taller|shorter|faster|slower|heavier|lighter)(?: than| of)? (?P<誰>[A-Z][a-z]+)\\b)', 句[m.end():])) and (not 比['誰'] or (句子成分.是人名(比['誰']) and '地方' not in 多義的.候選(比['誰']))):
            當[m.start()] = '人'
            出.append((m.start(), '人', '推的', '跟人比、講歲數', ' '.join(們)))
            continue
        型, 怎, 因 = 挑一個(lambda k: 基本.照著讀(句, 當={**當, m.start(): k}), m.start(), 們, 原)
        if 原 == '地方' and 型 == '人' and (not 句子成分.是人名(m[0])) and ('在做事' not in 因):
            continue
        if 型 and 型 != 原 and (原 or 型 != '時間' or (怎 == '推的' and (not 因.startswith('當')))):
            當[m.start()] = 型
        if 怎 != '照原來':
            出.append((m.start(), 型 or 原, 怎, 因, ' '.join(們)))
    return (當, 出)
_人造 = {'車', '容器', '家具', '穿戴', '讀物', '東西'}
_搬得動 = {'東西', '讀物', '食物', '穿戴', '植物', '不明', '容器'}
_一個一個的 = {'人', '動物', '車', '容器', '家具', '穿戴', '讀物'}

def _前面換掉的(詞: dict, 行們: list) -> dict:
    import 文法部件
    from 常識 import 集合
    修 = {}
    for d in 語.取欄(行們, '修'):
        if d['號'] in 詞 and d['位'].isdigit() and (int(d['位']) < int(詞[d['號']]['位'])) and d['修'].isalpha():
            修.setdefault(d['號'], []).append((int(d['位']), d['修']))
    出 = {}
    for h, 們 in 修.items():
        if 詞[h]['原字'].islower() and (換 := 集合.怎麼換(' '.join([w for _, w in sorted(們)] + [詞[h]['原形']]))) and (換['態'] == '換'):
            型 = 文法部件.主型(換['成'].split()[-1]) if 換['成'] else '動物' if 集合.屬於(f"{換['前']} {換['原']}", 'animal')['值'] == 1 else '東西'
            出[h] = (型 if 型 not in ('不明', '人') else '東西', f"{換['前']} 換掉了")
    return 出

def _冷門的(詞: dict, 行們: list) -> dict:
    from 基本 import 多義的
    角, 出 = (語.取欄(行們, '角'), {})
    動 = {d['號']: d['原形'] for d in 語.取欄(行們, '動')}
    類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    有裡面 = {d['號'] for d in 角 if d['角色'] == '內'}
    兩個都 = {d['跟'] for d in 語.取欄(行們, '數') if d['原字'].lower() == 'both'}
    同伴 = {h: {詞[x]['型別'] for x in 們 if x != h} for 們 in ([h for h in d['號們'].split('、') if h in 詞] for d in 語.取欄(行們, '並列')) for h in 們}
    for h, d in 詞.items():
        if d['型別'] == '時間':
            事 = [r for r in 角 if r['誰'] == h]
            if any((r['角色'] == '受' and 多義的.配動詞('受', 動.get(r['號'], '')) == '食物' or (r['角色'] == '內' and r['號'].startswith(('度量', '容器'))) for r in 事)) and 多義的.有過(d['原形'], '食物'):
                出[h] = ('食物', '能吃、能裝的不是時候')
            elif 同伴.get(h) and 同伴[h] <= {'食物', '植物', '飲料'} and 多義的.有過(d['原形'], '食物'):
                出[h] = ('食物', '同伴都是吃的')
        elif d['型別'] == '度量' and h not in 有裡面 and 多義的.也是身體(d['原形']):
            主 = {詞[r['誰']]['型別'] for r in 角 if r['角色'] == '主' and r['誰'] in 詞 and any((x['號'] == r['號'] and x['角色'] == '受' and (x['誰'] == h) and (類.get(x['號']) == '有') for x in 角))}
            if h in 兩個都 or any((r['號'] == h and r['角色'] == '屬' for r in 角)) or (主 and 主 <= {'人', '動物', '家具'}):
                出[h] = ('東西', '身上的，不是單位')
    return 出

def _裡面放過東西(詞: dict, 行們: list) -> dict:
    角, 數 = (語.取欄(行們, '角'), {d['跟']: d for d in 語.取欄(行們, '數') if d['怎麼跟'] == '幾個' and d['位'] != ''})
    類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    搬 = {r['號'] for r in 角 if r['角色'] == '受' and 類.get(r['號']) in ('放', '拿到', '移動', '做') and (r['誰'] in 詞) and (詞[r['誰']]['型別'] in _搬得動) and (r['誰'] in 數 or 詞[r['誰']]['單複'] == '多')}
    出 = {}
    for r in 角:
        h = r['誰']
        if h in 詞 and r['號'] in 搬 and (r['依據'] in ('into', 'of', 'from')) and (r['角色'] in ('到', '從')) and (詞[h]['型別'] in ('東西', '不明') or (詞[h]['型別'] in ('食物', '飲料') and 數.get(h, {}).get('原字') == 'one') or ((r['依據'] != 'from' or 數.get(h, {}).get('原字') == 'one') and 詞[h]['型別'] == '讀物') or (詞[h]['型別'] == '地方' and 數.get(h, {}).get('原字') == 'one')):
            出[h] = '拿出來的地方' if r['角色'] == '從' else '放到裡面'
    return 出

def 挑普通字(句: str, 行們: list) -> list:
    from 基本 import 多義的
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    候 = {}
    for d in 語.取欄(行們, '候'):
        候.setdefault(d['號'], []).append(d['型別'])
    換了 = _前面換掉的(詞, 行們)
    for d in 語.取欄(行們, '角'):
        h = d['號']
        if h in 詞 and d['角色'] == '內' and (d['依據'] == 'of') and ('容器' not in 候.get(h, [])) and (詞.get(d['誰'], {}).get('型別') not in ('人', '動物')) and (詞[h]['型別'] in ('不明', '東西', '一群人')) and 多義的.有過(詞[h]['原形'], '容器'):
            候[h] = [*(候.get(h) or [詞[h]['型別']]), '容器']
    冷 = _冷門的(詞, 行們)
    for h, (型, _) in 冷.items():
        候[h] = [*dict.fromkeys([*(候.get(h) or [詞[h]['型別']]), 型])]
    放 = {h: 因 for h, 因 in _裡面放過東西(詞, 行們).items() if h not in 冷}
    for h in 放:
        候[h] = [*dict.fromkeys([*(候.get(h) or [詞[h]['型別']]), '容器'])]
    候 = {h: v for h, v in 候.items() if h in 詞 and h not in 換了 and 詞[h]['原字'].islower() and (len(v) > 1) and 詞[h]['原形'].isalpha()}
    先 = [(int(詞[h]['位']), 型, '類別', 因, ' '.join(dict.fromkeys([詞[h]['型別'], 型]))) for h, (型, 因) in 換了.items() if 型 != 詞[h]['型別']]
    if not 候:
        return 先
    角, 動 = (語.取欄(行們, '角'), {d['號']: d['原形'] for d in 語.取欄(行們, '動')})
    數 = {}
    for d in 語.取欄(行們, '數'):
        數.setdefault(d['跟'], []).append(d)
    提 = {d['號']: d for d in 語.取欄(行們, '提到')}
    類們 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    配, 平常 = (多義的.配(), {h: 多義的.平常就是(詞[h]['原形']) for h in 詞})

    def 剩(h) -> list:
        字, 們 = (詞[h]['原形'], 候[h])
        幾 = [d for d in 數.get(h, []) if d['怎麼跟'] == '幾個']
        if 詞[h]['單複'] == '多' or any((d['原字'].lower() in ('a', 'an', 'one', 'each', 'every', 'another') or d['值'].isdigit() for d in 幾)):
            留 = [k for k in 們 if 多義的.成個(字, k) != '不能數']
        elif 詞[h]['單複'] == '單' and 字 not in 多義的.配()['單複同形'].split() and (any((d['值'] == 'some' for d in 幾)) or (not 數.get(h) and 提.get(h, {}).get('怎麼') == '沒說' and (not any((d['號'] == h and d['角色'] == '屬' for d in 角))))):
            留 = [k for k in 們 if not (k in _一個一個的 and 多義的.成個(字, k) == '能數')]
        else:
            留 = 們
        return 留 or 們

    def 類別(h, 們) -> tuple:
        字 = 詞[h]['原形']
        for d in 角:
            if d['號'] == h and d['角色'] == '內' and (d['依據'] == 'of') and ('容器' in 們):
                return ('容器', '裡面裝了東西')
            if d['誰'] != h or d['號'] not in 動:
                continue
            做, 色 = (動[d['號']], d['角色'])
            if 字 in 配['不看'].get(做, '').split():
                continue
            受們 = {詞[r['誰']]['型別'] for r in 角 if r['號'] == d['號'] and r['角色'] == '受' and (r['誰'] in 詞)}
            if 色 == '主' and 受們 & {'人'} and ((型 := 多義的.配動詞('載人的', 做)) in 們):
                return (型, f'{做} 載人的')
            if 色 == '主' and 受們 & {'動物'} and (not {'車', '容器'} & set(們)) and ((型 := 多義的.配動詞('裝活的', 做)) in 們):
                return (型, f'{做} 活的東西')
            if (型 := 多義的.配動詞(色, 做)) in 們:
                return (型, f'{做} 的「{色}」')
            if '容器' in 們 and 受們 - {'人', '時間', '錢'} and (色 == '主') and (做 == 'have' or (d['依據'] == '在那裡' and re.search(f"\\bin (?:[\\w']+ ){{0,3}}{re.escape(詞[h]['原字'])}\\b", 句))):
                return ('容器', '東西在裡面')
            if '容器' in 們 and (色 == '到' and d['依據'] == 'into' or (色 == '處' and d['依據'] in ('in', 'inside') and 受們 - {'人'})):
                return ('容器', '放到裡面')
        場 = [k for k in ('地方', '活動') if k in 們]
        if len(場) == 1 and 詞[h]['型別'] in ('人', '時間', '度量') and (詞[h]['單複'] == '單'):
            if re.search(f"\\b(?:{'|'.join(配['人在的地方']['字'].split())}) (?:the|a|an|his|her|their|its|this|that)(?: [a-z]+)? {re.escape(詞[h]['原字'])}\\b", 句):
                return (場[0], '在那裡')
            for d in 角:
                if d['誰'] == h and (d['角色'] in ('到', '從', '為') and d['號'] in 動 and (類們.get(d['號']) not in ('交出去', '用錢換出去')) and (場[0] == '活動') or (d['角色'] == '到' and 類們.get(d['號']) == '移動') or (d['角色'] == '主' and 詞[h]['型別'] == '時間' and (d['號'] in 動) and (類們.get(d['號']) not in ('有', '是', '')))):
                    return (場[0], '去那裡' if d['角色'] != '主' else '時候不會做事')
        for d in 角:
            if d['誰'] == h and d['角色'] == '受' and (d['號'] in 動) and (禁 := 多義的.配動詞('不接', 動[d['號']])) and 禁 & set(們) and (len((留 := [k for k in 們 if k not in 禁])) == 1):
                return (留[0], f"{動[d['號']]} 不接{'、'.join((k for k in 們 if k in 禁))}")
        return ('', '')
    定 = {}
    for h, 們 in 候.items():
        留, (型, 因) = (剩(h), 冷.get(h) or (h in 放 and ('容器', 放[h])) or 類別(h, 候[h]))
        留 = [*留, 型] if h in 冷 or h in 放 else 留
        定[h] = ('沒定', 型, 因 + '，可是單複數不合') if 型 and 型 not in 留 else ('類別', 型, 因) if 型 else ('單複數', 留[0], '數得出個' if 詞[h]['單複'] == '多' or (數.get(h) and 數[h][0]['值'] != 'some') else '數不出個') if len(留) == 1 and 平常[h] != '不明' else None
    for 們 in ([h for h in d['號們'].split('、') if h in 詞] for d in 語.取欄(行們, '並列')):
        for h in (h for h in 們 if h in 候):
            伴 = {定[x][1] if 定.get(x) and 定[x][0] != '沒定' else 平常[x] if x in 候 else 詞[x]['型別'] for x in 們 if x != h} - {'不明', ''}
            合 = 伴 & set(剩(h)) or ({k for k in 剩(h) if k in _人造} if 伴 and 伴 <= _人造 else set())
            if 平常[h] in 剩(h) and 合 <= set(多義的.配()['不算兩種'].get(平常[h], '').split()):
                continue
            if len(合) == 1 and (len(伴) == 1 or 伴 <= _人造):
                型 = next(iter(合))
                if not 定.get(h):
                    定[h] = ('並列', 型, '同伴都是' + 型)
                elif 定[h][0] != '沒定' and 定[h][1] != 型:
                    定[h] = ('沒定', '', f'{定[h][0]}說是{定[h][1]}，同伴是{型}')
    出 = 先
    for h, 們 in 候.items():
        怎, 型, 因 = 定.get(h) or ('沒定', '', '旁邊看不出')
        if 平常[h] and (not 定.get(h) or (怎 != '沒定' and 型 == 平常[h])):
            continue
        出.append((int(詞[h]['位']), 型 if 怎 != '沒定' else 詞[h]['型別'], 怎, 因, ' '.join(們)))
    return 出

def _可能不是人(字: str) -> bool:
    import 文法部件 as 部
    from 基本 import 多義的
    return 部.主型(字.lower()) not in ('人', '一群人', '不明', '地方', '') or '時間' in 多義的.候選(字) or 字.lower() in ('will', 'may', 'can', 'might')

def 好認的名字(題: str) -> tuple:
    import 基本
    import 補空格
    字們 = {m[0] for m in re.finditer("(?<![\\w'’-])[A-Z][a-z]+(?![\\w-])", 題)}
    if not (要 := {w for w in 字們 if _可能不是人(w)}):
        return (題, {})
    人處, 沒定, 確定 = ({}, {}, {w for w in 要 if w.lower() in ('will', 'may', 'can', 'might')})
    for 段 in re.finditer('(?:\\b(?:Mr|Mrs|Ms|Dr|St)\\.|\\.(?=\\d)|[^.!?])+[.!?]?', 題):
        句 = 段[0].strip()
        起 = 段.start() + 段[0].index(句) if 句 else 0
        if not (處 := [m for m in re.finditer("(?<![\\w'’-])[A-Z][a-z]+(?![\\w-])", 句) if m[0] in 要]):
            continue
        try:
            行 = 基本.讀(句)
        except TypeError:
            return (題, {})
        型 = {d['位']: d['型別'] for d in 語.取欄(行, '詞')}
        確定 |= {d['原字'] for d in 語.取欄(行, '詞') if d['號'] in {x['號'] for x in 語.取欄(行, '型') if x['型別'] == '人'}}
        for m in 處:
            這 = 型.get(str(m.start()))
            是時候 = 這 == '時間' or (這 is None and (句[-1:] == '?' or re.search('(?i)\\b(?:in|last|next|by|until|since|during) $', 句[:m.start()])))
            (人處 if 這 == '人' else {} if 是時候 else 沒定).setdefault(m[0], []).append(起 + m.start())
    新, 回 = (題, {})
    for w, 們 in ((w, 們) for w, 們 in 人處.items() if w in 確定):
        性 = 補空格._性別(w)
        池 = [n for k in ((性,) if 性 in ('m', 'f') else ('f', 'm')) for n in 表()['好認的名字'][k] if len(n) == len(w) and n not in 題 and (n not in 回)]
        if not 池:
            continue
        for p in 們 + 沒定.get(w, []):
            新 = 新[:p] + 池[0] + 新[p + len(w):]
        回[池[0]] = w
    return (新, 回)

def _換類(行們: list, 改: dict) -> list:
    號們 = {d['號'] for d in 語.取欄(行們, '詞')}
    換 = {}
    for d in 語.取欄(行們, '詞'):
        if (型 := 改.get(d['位'])) and 型 != d['型別']:
            換[d['號']] = next((h for i in range(1, 99) if (h := f'{型}{i}') not in 號們))
            號們.add(換[d['號']])
    if not 換:
        return 行們
    出 = []
    for x in 行們:
        頭, *格 = x.split('｜')
        if 頭 == '團體' and 格[0] in 換 and (not 換[格[0]].startswith('一群人')):
            continue
        格 = ['、'.join((換.get(h, h) for h in g.split('、'))) for g in 格]
        if 頭 == '詞' and 格[0] in 換.values():
            格[1] = 格[0].rstrip('0123456789')
        出.append('｜'.join([頭, *格]))
    return 出

def _不是動詞的(句: str, 行們: list) -> list:
    import 基本
    from 基本 import 多義的
    from 基本.合理 import 不是動詞
    import 文法部件
    錯 = {d['號'] for d in 語.取欄(行們, '疑') if d['為什麼'].endswith(不是動詞)}
    當 = {int(d['位']): 文法部件.主型(d['原字']) for d in 語.取欄(行們, '動') if d['號'] in 錯 and d['位']}
    if not 當 or any((型 in ('', '不明') or 型 not in 多義的.表()['替身']['小寫'] for 型 in 當.values())):
        return 行們
    新 = 基本.照著讀(句, 當=當)
    return 行們 if 語.取欄(新, '疑') else 新

def _開頭的修飾(句: str, 行們: list) -> list:
    import 基本
    from 基本 import 多義的
    首 = 句.split(' ')[0]
    if not 首[:1].isupper() or not 語.取欄(行們, '疑') or 首.lower() not in 多義的.表()['數的修飾'] or (not 句[len(首) + 1:len(首) + 2].isdigit()):
        return 行們
    新 = 基本.照著讀(句, 當={0: '數的修飾'})
    if 語.取欄(新, '疑'):
        return 行們
    開頭用處 = lambda x: 語.種類(x) == '用處' and 語.取欄([x], '用處')[0]['位'] == '0'
    return [x for x in 新 if not 開頭用處(x)] + [x for x in 行們 if 開頭用處(x)]

def 讀(句: str) -> list:
    import 基本
    行們 = _開頭的修飾(句, _不是動詞的(句, 基本.照著讀(句)))
    當, 出 = 挑(句, 行們)
    if 當:
        行們 = 基本.照著讀(句, 當=當)
    普 = 挑普通字(句, 行們)
    if not 出 and (not 普):
        return 行們
    行們 = _換類(行們, {str(位): 型 for 位, 型, 怎, *_ in 普 if 怎 != '沒定'})
    if (場 := {str(位) for 位, 型, 怎, *_ in 普 if 怎 != '沒定' and 型 in ('地方', '活動', '食物', '東西')}):
        from 基本.合理 import 看型別的
        場號 = {d['號'] for d in 語.取欄(行們, '詞') if d['位'] in 場}
        那件 = {d['號'] for d in 語.取欄(行們, '角') if d['誰'] in 場號}
        行們 = [x for x in 行們 if not (語.種類(x) == '疑' and (d := 語.取欄([x], '疑')[0])['號'] in 那件 and d['為什麼'].endswith(看型別的))]
    出 = 出 + 普
    號 = {d['位']: d['號'] for d in 語.取欄(行們, '詞')}
    for 位, 型, 怎, 因, 候 in 出:
        if str(位) in 號:
            行們.append(語.行('型', 號[str(位)], 型, 怎, 因, 候, '挑'))
            if 怎 == '分不出':
                行們.append(語.行('疑', 號[str(位)], f"是{'還是'.join(候.split())}：{因}", '挑'))
    return 行們
