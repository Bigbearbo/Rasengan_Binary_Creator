# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
import 螺旋語 as 語
from 基本.查 import 數是, 用處的字, 查行
_指 = 用處的字('指前面那個', '全部') | {'own'}
_像人 = ('人', '一群人')

@lru_cache(None)
def _成員義(依據: str) -> bool:
    from 詞網帳 import wn
    名 = next((w.strip('；;，,') for w in 依據.split() if '.v.' in w), '')
    try:
        字 = wn.synset(名).definition().replace(';', ' ').split() if 名 else []
        return 字[:1] in (['become'], ['be']) and bool({'part', 'member'} & set(字[1:3]))
    except Exception:
        return False

@lru_cache(None)
def _平常是一群(原形) -> bool:
    from 詞網帳 import wn
    們 = [(sum((l.count() for l in x.lemmas() if l.name().lower() == 原形.lower())), -i, x) for i, x in enumerate(wn.synsets(原形, 'n'))]
    if not 們 or not max(們, key=lambda t: t[:2])[0]:
        return False
    return any((p.name() in ('social_group.n.01', 'people.n.01') for q in max(們, key=lambda t: t[:2])[2].hypernym_paths() for p in q))

def _根(字) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

class _句(查行):

    def __init__(self, 行, k):
        super().__init__(行)
        self.k = k
        self.詞 = {d['號']: d for d in self.全部('詞')}
        self.動 = {d['號']: d for d in self.動們}
        self.飾 = {h: [m['修'] for m in 們] for h, 們 in self.修.items()}
        self.屬 = {d['號']: d['誰'] for d in self.全部('角', 角色='屬')}

    def 幾(self, h) -> int | None:
        for n in self.數.get(h, []):
            if n['怎麼跟'] == '幾個' and n['值'].isdigit():
                return int(n['值'])
        return 1 if self.詞[h]['單複'] == '單' else None

    def 每(self, h) -> bool:
        return any((n['值'] in ('each', 'every') for n in self.數.get(h, [])))

def _並列(s: _句) -> tuple:
    或 = dict.fromkeys((frozenset((d['號'], d['誰'])) for d in s.全部('角', 角色='或')))
    組 = {}
    for d in s.全部('角'):
        h = d['誰']
        if h in s.詞 and s.詞[h]['位'] != '' and (d['角色'] not in ('屬', '或', '比', '時', '久', '每', '共')) and (not h.startswith(('度量', '時間', '錢'))) and (d['號'] in s.類 or d['號'] in s.詞):
            組.setdefault((d['號'], d['角色'], d['依據'], h.startswith(_像人)), []).append(h)

    def 隔(a, b, 色) -> bool:
        return 色 in ('處', '到', '從') and any((int(s.詞[a]['位']) < int(x['位'] or -1) < int(s.詞[b]['位']) and x['號'] not in s.屬.values() for x in [*s.詞.values(), *s.動們]))
    出, 選 = ([], [sorted(x) for x in 或 if all((h in s.詞 for h in x))])
    for (_, 色, _, _), 們 in 組.items():
        們 = sorted(dict.fromkeys(們), key=lambda h: int(s.詞[h]['位']))
        if any((隔(a, b, 色) for a, b in zip(們, 們[1:]))):
            continue
        if len(們) > 1 and (not any((x <= set(們) for x in 或))) and (們 not in 出):
            出.append(們)
    for d in s.全部('當'):
        if d['號'] in s.詞 and d['當成'] in s.詞 and (s.詞[d['號']]['單複'] == '多'):
            沒 = {x['號'] for x in s.全部('沒讀')}
            下 = min((int(v['位']) for v in s.動們 if int(v['位'] or 0) > int(s.詞[d['當成']]['位'])), default=10 ** 6)
            名 = [d['當成'], *(h for h in s.詞 if h in 沒 and h.startswith('人') and (s.詞[h]['單複'] == '單') and (int(s.詞[d['當成']]['位']) < int(s.詞[h]['位']) < 下))]
            出 = [x for x in 出 if d['當成'] not in x] + ([名] if len(名) > 1 else [])
    return ([x for x in 出 if not any((set(x) < set(y) for y in 出))], 選)

def _人數(s, 們) -> str:
    數 = [s.幾(h) if h.startswith('人') else None for h in 們]
    return str(sum(數)) if all((n is not None for n in 數)) else ''

def 讀全(行們們: list, 起: int=1) -> list:
    員過 = {}
    集, 疑, 團, 說過 = ([], [], [], [])

    def 找團(s, h):
        d = s.詞[h]
        主 = s.詞.get(s.屬.get(h, ''), {}).get('原形', '')
        根, 飾 = (_根(d['原形']), frozenset((w.lower() for w in s.飾.get(h, []) if w.lower() not in _指)))
        新 = any((數是(n, '一個') for n in s.數.get(h, []))) or bool(飾 & (用處的字('又一份', '其餘') | {'second'}))
        同 = [i for (r, f, o), i in 團 if r == 根 and (not 主 or not o or o == 主) and (not 飾 or not f or f <= 飾 or (飾 <= f))]
        if len(同) == 1 and (not 新):
            return 同[0]
        if len(同) > 1 and (not 新):
            疑.append(語.行('疑', f'{h}@{s.k}', f"前面有 {len(同)} 個 {d['原字']}，不知道是哪一個", '並列團體'))
            return None
        集.append(['團體', f'{h}@{s.k}', [], ''])
        團.append(((根, 飾, 主), len(集) - 1))
        return len(集) - 1
    for k, 一句 in enumerate(行們們, 1):
        s = _句(一句, k)
        串們, 選們 = _並列(s)
        for h in s.詞:
            if not h.startswith('一群人') or s.詞[h]['單複'] != '單' or s.每(h):
                continue
            員 = _團員(s, h)
            if not 員 and (not _在做事(s, h)) and (not any((r == _根(s.詞[h]['原形']) for (r, _, _), _ in 團))):
                continue
            if (i := 找團(s, h)) is not None:
                for x in 員:
                    d = s.詞.get(x) or {**s.卡[x], '原形': s.卡[x]['原字'], '單複': '單'}
                    樣 = (_根(d['原形']), tuple(sorted(s.飾.get(x, []))))
                    if f'{x}@{k}' not in 集[i][2] and (樣 not in 員過.setdefault(i, set()) or d['單複'] == '單'):
                        集[i][2].append(f'{x}@{k}')
                    員過[i].add(樣)
                if len(員) == 1 and 員[0] in s.詞 and (s.詞[員[0]]['單複'] == '多') and (not s.飾.get(員[0])) and (n := s.幾(員[0])) and (len(集[i][2]) == 1):
                    集[i][3] = str(n)
                elif 員 and len(集[i][2]) > 1:
                    集[i][3] = ''
        for 們 in 選們:
            疑.append(語.行('疑', ' '.join((f'{h}@{k}' for h in 們)), '二選一，不是一起', '並列團體'))
        for 們 in 串們:
            叫 = next((d['號'] for d in s.全部('當') if d['當成'] in 們 and d['號'] in s.詞 and (s.詞[d['號']]['單複'] == '多')), '')
            if not 叫 and s.詞[們[0]]['單複'] == '多' and (s.幾(們[0]) == len(們) - 1) and all((s.詞[h]['單複'] == '單' for h in 們[1:])):
                叫 = 們[0]
            if 叫 in 們:
                們 = [h for h in 們 if h != 叫]
            if len(們) < 2:
                continue
            數 = _人數(s, 們)
            if 叫 and 數 and (s.幾(叫) not in (None, int(數))):
                疑.append(語.行('疑', f'{叫}@{k}', f'說 {s.幾(叫)} 個，只點了 {數} 個名字', '並列團體'))
                continue
            代 = {集[i][1]: i for _, i in 團}
            集.append(['並列', f'{叫}@{k}' if 叫 else '', [f"#{代[f'{h}@{k}']}" if f'{h}@{k}' in 代 else f'{h}@{k}' for h in 們], 數])
        並 = {h for 們 in [*串們, *選們] for h in 們}
        for 動, d in s.動.items():
            主 = [x['誰'] for x in s.全部('角') if x['號'] == 動 and x['角色'] == '主']
            受 = {s.詞[x['誰']]['型別'] if s.詞[x['誰']]['型別'] in ('動物', '食物', '植物') else _根(s.詞[x['誰']]['原形']) for x in s.全部('角') if x['號'] == 動 and x['角色'] == '受' and (x['誰'] in s.詞)}
            if len(主) == 1 and 主[0].startswith('人') and (主[0] not in 並) and (s.詞[主[0]]['單複'] == '單') and (d['情形'] == '發生') and 受:
                說過.append((k, d['原形'], 受, f'{主[0]}@{k}', (s.詞[主[0]]['原形'], s.詞.get(s.屬.get(主[0], ''), {}).get('原形', ''))))
    i = 0
    while i < len(說過):
        j = i + 1
        while j < len(說過) and 說過[j][1] == 說過[i][1] and (說過[j][0] - 說過[j - 1][0] <= 1) and (說過[j][4] not in [x[4] for x in 說過[i:j]]):
            j += 1
        if j - i > 1:
            集.append(['同一件事', '', [x[3] for x in 說過[i:j]], str(j - i)])
        i = j
    return [語.行('集', f'集{起 + n}', 為, 在, ' '.join((f'集{起 + int(x[1:])}' if x.startswith('#') else x for x in 員)), 數) for n, (為, 在, 員, 數) in enumerate(集)] + 疑

def _在做事(s, 團) -> bool:
    for d in s.全部('角'):
        if d['誰'] == 團 and d['號'] in s.動 and (_成員義(s.據.get(d['號'], '')) and d['角色'] in ('受', '到', '處') or (d['角色'] in ('主', '到') and _平常是一群(s.詞[團]['原形']))):
            return True
    return False

def _團員(s, 團) -> list:
    出 = [d['誰'] for d in s.全部('角') if d['號'] == 團 and d['角色'] == '內']
    for d in s.全部('角'):
        類 = (s.類.get(d['號'], ''), s.據.get(d['號'], ''))
        if s.動.get(d['號'], {'情形': '發生'})['情形'] != '發生':
            continue
        同動 = lambda 色: [x['誰'] for x in s.全部('角') if x['號'] == d['號'] and x['角色'] == 色]
        if d['誰'] == 團 and d['角色'] == '主' and (類[0] == '有' or '那裡有' in d.values()):
            出 += 同動('受')
        elif d['誰'] == 團 and d['角色'] in ('處', '到') and (類[0] in ('是', '有')):
            出 += 同動('主') + 同動('受')
        elif d['誰'] == 團 and d['角色'] == '處' and (d['號'] in s.詞):
            出.append(d['號'])
        elif d['誰'] == 團 and d['角色'] in ('受', '到', '處') and _成員義(類[1]):
            出 += 同動('主')
        elif d['誰'] == 團 and d['角色'] == '內' and (d['號'] in s.詞):
            出 += [x['誰'] for x in s.全部('角') if x['角色'] == '主' and any((y['號'] == x['號'] and y['角色'] == '樣' and (y['誰'] == d['號']) for y in s.全部('角')))]
    return [h for h in dict.fromkeys(出) if h.startswith('人') and h in s.詞 or (s.是代(h) and s.卡[h]['線索'].startswith('人')) or (s.是代(h) and s.卡[h]['線索'] in ('多', '複'))]
