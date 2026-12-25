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

def 挑(句: str, 行們: list) -> tuple:
    import 基本
    import 句子成分
    import 詞形
    from 基本 import 多義的
    詞 = {d['位']: d for d in 語.取欄(行們, '詞')}
    當, 出 = ({}, [])
    for m in re.finditer("(?<![\\w'’-])[A-Z][a-z]+(?![\\w-])", 句):
        們 = [k for k in 多義的.候選(m[0]) if k in 表()['先管']]
        卡 = 詞.get(str(m.start()), {})
        原 = 卡.get('型別', '')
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
        型, 怎, 因 = 挑一個(lambda k: 基本.照著讀(句, 當={**當, m.start(): k}), m.start(), 們, 原)
        if 原 == '地方' and 型 == '人' and (not 句子成分.是人名(m[0])) and ('在做事' not in 因):
            continue
        if 型 and 型 != 原 and (原 or 型 != '時間' or (怎 == '推的' and (not 因.startswith('當')))):
            當[m.start()] = 型
        if 怎 != '照原來':
            出.append((m.start(), 型 or 原, 怎, 因, ' '.join(們)))
    return (當, 出)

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

def 讀(句: str) -> list:
    import 基本
    行們 = 基本.照著讀(句)
    當, 出 = 挑(句, 行們)
    if not 出:
        return 行們
    if 當:
        行們 = 基本.照著讀(句, 當=當)
    號 = {d['位']: d['號'] for d in 語.取欄(行們, '詞')}
    for 位, 型, 怎, 因, 候 in 出:
        if str(位) in 號:
            行們.append(語.行('型', 號[str(位)], 型, 怎, 因, 候, '挑'))
            if 怎 == '分不出':
                行們.append(語.行('疑', 號[str(位)], f"是{'還是'.join(候.split())}：{因}", '挑'))
    return 行們
