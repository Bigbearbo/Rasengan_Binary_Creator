# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 字的用處, 數是, 查行
_字 = {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}
_還沒 = ('沒做', '不知道', '打算', '必須', '能')
_不是地方 = ('人', '一群人', '時間', '度量', '錢', '字')

@lru_cache(None)
def _根(字):
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

@lru_cache(None)
def _裝得下(原形) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('container.n.01', 'furniture.n.01', 'vehicle.n.01', 'receptacle.n.01') for x in wn.synsets(原形, 'n')[:2] for p in x.hypernym_paths() for h in p))

def _在(原形, 上們, 幾=1) -> bool:
    from 詞網帳 import wn
    return any((h.name() in 上們 for x in wn.synsets(原形, 'n')[:幾] for p in x.hypernym_paths() for h in p))

@lru_cache(None)
def _是東西(原形) -> bool:
    return _在(原形, {'physical_entity.n.01'})

@lru_cache(None)
def _是缺口(原形) -> bool:
    return _在(原形, {'opening.n.01', 'opening.n.10', 'consequence.n.01', 'wound.n.01', 'appearance.n.01'})

@lru_cache(None)
def _是地方(原形) -> bool:
    return _在(原形, {'structure.n.01', 'location.n.01', 'facility.n.01'}, 4)

@lru_cache(None)
def _量什麼(名) -> str:
    import 單位換算
    u = 單位換算.單位(名)
    return u.dim if u else ''

@lru_cache(None)
def _是名詞(原形) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(原形, 'n'))

class _處:

    def __init__(self, 根, 修, 屬, 號):
        self.根, self.修, self.屬, self.號, self.員 = (根, 修, 屬, 號, [])

def _關係(料) -> list:
    詞 = {d['號']: d for d in 料.全部('詞')}
    動 = {d['號']: d for d in 料.全部('動')}
    角 = 料.全部('角')
    倒 = {d['號'] for d in 角 if d['寫的'] == '那裡有'}
    沒有 = {n['跟'] for n in 料.全部('數') if 數是(n, '沒有')}

    def 誰(號, *色):
        return [d['誰'] for d in 角 if d['號'] == 號 and d['角色'] in 色 and (d['誰'] in 詞 or 料.是代(d['誰']))]

    def 能裝(號, 只容器=False, 位字=False) -> bool:
        return 號 in 詞 and (not 號.startswith(_不是地方) or (號.startswith('一群人') and 位字 and _是地方(詞[號]['原形']))) and (not 號.startswith('不明') or _是東西(詞[號]['原形'])) and (not 只容器 or _裝得下(詞[號]['原形']))

    def 在那(d) -> bool:
        return '旁邊' not in 字的用處(d['依據'])

    def 裡(號, *色) -> list:
        return [d['誰'] for d in 角 if d['號'] == 號 and d['角色'] in 色 and 能裝(d['誰'], 位字=True) and 在那(d) and (not (d['角色'] == '到' and 靠近(號)))]

    def 靠近(號) -> bool:
        return any(('旁邊' in 字的用處(料.字(x)) for x in 料.誰(號, '時') + 料.誰(號, '處') + 料.誰(號, '樣'))) or any(('旁邊' in 字的用處(m['修']) for m in 料.修.get(號, [])))
    出 = []
    for 號, k in 料.類.items():
        受 = [m for m in 誰(號, '受') if m not in 沒有 and (not (m in 詞 and m.startswith('不明') and (not 詞[m]['屬於']) and (not _是名詞(詞[m]['原形']))))]
        if 號 in 動 and 動[號]['情形'] in _還沒 and (k in ('放', '移動') or 動[號]['情形'] == '沒做'):
            continue
        if 號 in 倒:
            近 = [d for d in 角 if d['號'] == 號 and d['角色'] == '處']
            if not 近 or any(map(在那, 近)):
                出 += [(c, m) for c in 誰(號, '主') if 能裝(c, 位字=True) for m in 受]
            for 號2 in 料.類:
                if 號2 not in 倒 and any((m in 誰(號2, '主', '受') for m in 受)):
                    出 += [(c, m) for c in 裡(號2, '處') for m in 受]
        elif k == '有' and 動.get(號, {}).get('情形') in ('能', '不能'):
            continue
        elif k == '有':
            主 = [c for c in 誰(號, '主') if 能裝(c)]
            出 += [(c, m) for c in 主 or 裡(號, '處', '到') for m in 受]
        elif k in ('放', '移動'):
            出 += [(c, m) for c in 裡(號, '處', '到') for m in 受]
        elif k == '做' and 動.get(號, {}).get('情形') == '發生' and (動[號]['時態'] == '現在') and (not 誰(號, '時')):
            出 += [(c, m) for c in 裡(號, '處') for m in 誰(號, '主') if m.startswith(('人', '動物')) and any((n['怎麼跟'] == '幾個' for n in 料.數.get(m, [])))]
    帶 = [(d['號'], d['誰']) for d in 角 if d['角色'] in ('帶', '內') and 能裝(d['號'], True) and (d['誰'] in 詞)]
    for d in 角:
        if d['角色'] == '帶' and 料.類.get(d['號']) in ('有', '放') and (d['誰'] in 詞) and (籃 := [m for m in 誰(d['號'], '受') if 能裝(m, True) and int(詞[m]['位']) < int(詞[d['誰']]['位'])]):
            帶.append((籃[-1], d['誰']))
    頭 = {a for a, _ in 帶}
    for a, b in 帶:
        if b in 頭 and any((x == a and y != b and (int(詞[y]['位']) < int(詞[b]['位'])) for x, y in 帶)):
            出 += [(c, b) for c, m in 出 if m == a and (c, b) not in 出]
        else:
            出.append((a, b))
    動的 = {m for _, m in 出}
    做 = {d['誰'] for d in 角 if d['角色'] == '受' and 料.類.get(d['號']) not in ('是', '有', '放', None)}
    for d in 角:
        if d['角色'] == '處' and d['號'] in 詞 and (d['誰'] in 詞) and 能裝(d['誰'], 位字=True) and 在那(d) and (d['號'] not in 做 | 沒有 | 動的) and (not d['號'].startswith('不明') or _是東西(詞[d['號']]['原形'])):
            出.append((d['誰'], d['號']))

    def 性質(m) -> bool:
        if m not in 詞:
            return False
        if m.startswith('度量'):
            return _量什麼(詞[m]['原形']).startswith('長度') and (not 料.誰(m, '內'))
        return not _裝得下(詞[m]['原形']) and (not any((n['原字'][:1].isdigit() for n in 料.數.get(m, [])))) and any((x.startswith(('度量', '錢')) for x in 料.誰(m, '內')))
    return list(dict.fromkeys(((c, m) for c, m in 出 if c != m and (not 性質(m)) and (not (m in 詞 and _是缺口(詞[m]['原形']))))))

def 讀全(行們們: list, 起: int=1) -> list:
    if any((isinstance(x, str) for x in 行們們)):
        raise TypeError('讀全 要一句一串：[基本.讀(句), …]。只有一句請叫 讀(行們)')
    處們, 出 = ([], [])
    for i, 一句 in enumerate(行們們, 1):
        料 = 查行(一句)
        詞 = {d['號']: d for d in 料.全部('詞')}
        修 = {h: {m['修'].lower() for m in 們} for h, 們 in 料.修.items()}
        for n in 料.全部('數', 怎麼跟='編號'):
            修.setdefault(n['跟'], set()).add(n['值'])
        認 = {}

        def 找(號):
            if 號 in 認:
                return 認[號]
            根, 飾 = (_根(詞[號]['原形']), frozenset(修.get(號, set()) - _字['另一個']))
            新 = any((數是(n, '一個') or n['原字'].lower() == 'one' for n in 料.數.get(號, []))) or bool(修.get(號, set()) & _字['另一個'])
            主 = next((('名', 詞[x]['原形']) if x in 詞 else ('代', 料.字(x).lower()) for x in 料.誰(號, '屬')), None)
            同 = [p for p in 處們 if p.根 == 根 and (not 飾 or not p.修 or 飾 <= p.修 or (p.修 <= 飾)) and (not 主 or not p.屬 or p.屬 == 主)]
            if 主 and (not 同) and (像 := [p for p in 處們 if p.根 == 根 and p.屬 and (p.屬[0] != 主[0])]):
                出.append(語.行('疑', f'{號}@{i}', f'{料.字(號)} 可能就是 {像[-1].號}，看 {主[1]} 是誰', '放在一起'))
            if 飾 and any((p.修 >= 飾 for p in 同)):
                同 = [p for p in 同 if p.修 >= 飾]
            if 新 or not 同:
                p = _處(根, 飾, 主, f'{號}@{i}')
                處們.append(p)
            elif len(同) > 1:
                出.append(語.行('疑', f'{號}@{i}', f"{詞[號]['原字']} 前面有 {len(同)} 個，不知道是哪一個", '放在一起'))
                p = None
            else:
                p = 同[0]
            認[號] = p
            return p

        def 好幾個(號):
            return 詞[號]['單複'] == '多' or any((n['怎麼跟'] != '編號' and n['值'] != '1' for n in 料.數.get(號, [])))
        對們 = _關係(料)
        for c, m in 對們:
            p = None if 好幾個(c) else 找(c)
            if p is None:
                continue
            裝著 = m in {c2 for c2, _ in 對們} or (m in 詞 and _裝得下(詞[m]['原形']) and (詞[m]['單複'] == '單'))
            q = 找(m) if 裝著 and (not 好幾個(m)) else None
            p.員.append(q if q is not None and q is not p else f'{m}@{i}')
    有 = [p for p in 處們 if p.員]
    名 = {id(p): f'集{n}' for n, p in enumerate(有, 起)}
    for p in 有:
        員 = dict.fromkeys((名.get(id(x), x.號) if isinstance(x, _處) else x for x in p.員))
        出.append(語.行('集', 名[id(p)], '放在一起', p.號, ' '.join(員), ''))
    return 出

def 讀(行們: list, 起: int=1) -> list:
    return 讀全(行們 if 行們 and isinstance(行們[0], list) else [行們], 起)
