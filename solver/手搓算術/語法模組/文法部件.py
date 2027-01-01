# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=1)
def 字表() -> dict:
    return json.loads((Path(__file__).resolve().parent / '文法部件.json').read_text(encoding='utf-8'))

def _剖(句: str):
    import 骨架
    return 骨架._剖(句)

def 剖(句: str):
    return _剖(句)

def _形(w: str) -> set:
    from 動形 import 動形
    return 動形(w.lower())

def _原(w: str) -> str:
    from 動形 import 動詞原形
    return 動詞原形(w.lower()) or w.lower()

def _義(尾: str) -> list:
    from 詞網帳 import wn
    import 詞形
    尾 = 尾.lower()
    自, 幹 = (wn.synsets(wn.morphy(尾, 'n') or 尾, 'n'), wn.synsets(詞形.幹(尾) or 尾, 'n'))
    return [*幹, *(x for x in 自 if x not in 幹)]

def _上位(義們) -> set:
    return {x.name() for s in 義們 for p in s.hypernym_paths() for x in p}

def _代號型(字: str) -> str:
    m = re.fullmatch('(人物|物品|動物|地點|容器|組織)(?:集合)?[A-Za-z]', 字)
    return {'人物': '人', '物品': '東西', '動物': '動物', '地點': '地方', '容器': '容器', '組織': '一群人'}[m[1]] if m else ''

def _平常的義(尾: str) -> list:
    義 = _義(尾)
    return [x for x in 義 if not x.instance_hypernyms()] or 義

@lru_cache(maxsize=1024)
def 是身體(字: str) -> bool:
    return 'body_part.n.01' in _上位(_平常的義(字)[:1])

def _平常是(尾: str) -> str:
    import 詞形
    return 字表()['主型補'].get(詞形.幹(尾.lower()) or 尾.lower(), '') if 尾[:1].islower() else ''

@lru_cache(maxsize=4096)
def 型別(字: str) -> tuple:
    尾 = 字.split()[-1]
    if (代 := _代號型(尾)):
        return (代,)
    縮寫 = re.fullmatch('[A-Z]{2,}s', 尾)
    if 尾[:1].isupper() and (not 縮寫):
        import 句子成分
        if 句子成分.是人名(尾):
            return ('人',)
    義 = (_義 if 尾[:1].isupper() and (not 縮寫) else _平常的義)(尾[:-1] if 縮寫 else 尾)[:2]
    上, 首 = (_上位(義), _上位(義[:1]))
    出 = [k for k, v in 字表()['型別'].items() if (首 if k == '人' else 上) & set(v)]
    if 上 & set(字表()['一群']):
        出.append('一群人')
    if '人' in 出 and (補 := _平常是(尾)) not in ('', '人', '一群人'):
        出 = [補] + [k for k in 出 if k not in ('人', 補)] if 補 != '不明' else [k for k in 出 if k != '人']
    if '一群人' in 出 and _平常是(尾) == '不明':
        出.remove('一群人')
    if 出 and '人' not in 出 and (_平常是(尾) == '人'):
        出 = ['人']
    if not 義 and (補 := _平常是(尾)) not in ('', '不明'):
        出 = [補]
    if len(出) > 1 and '東西' in 出:
        出.remove('東西')
    return tuple(出)

@lru_cache(maxsize=4096)
def 主型(字: str) -> str:
    if (代 := _代號型(字.split()[-1])):
        return 代
    if 字.split()[-1][:1].isupper():
        return '人' if '人' in 型別(字) else '不明'
    if (補 := _平常是(字.split()[-1])):
        return 補
    if 型別(字) and '人' not in 型別(字) and (_是人(字) is None):
        return '不明'
    表 = {**字表()['型別'], '一群人': 字表()['一群']}
    義 = _平常的義(字.split()[-1])
    出 = [next((k for k in 字表()['主型先後'] if k in 表 and _上位([x]) & set(表[k])), '不明') for x in 義[:4]] + ['不明', '不明']
    if 出[:2] == ['不明', '人'] and 出.count('人') < 2 and (義[0].lexname() != 'noun.person'):
        return '不明'
    if (出[1] if 出[0] == '不明' else 出[0]) == '植物' and any((x.name() in ('edible_fruit.n.01', 'vegetable.n.01', 'edible_nut.n.01') for s in 義[:4] for p in s.hypernym_paths() for x in p)):
        return '食物'
    return 出[1] if 出[0] == '不明' or (出[0] == '東西' and 出[1] in ('食物', '飲料')) else 出[0]

@lru_cache(maxsize=1)
def _主線的動向() -> dict:
    夾, 出 = (Path(__file__).resolve().parent / '英文階梯' / '概念表_分', {})
    for 檔 in ('移轉_得失.jsonl', '移轉_不動帳.jsonl', '移轉_動詞列.jsonl'):
        for l in (夾 / 檔).read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(l)
            except ValueError:
                continue
            if (細 := str(d.get('細類'))) == '消耗' or 細.startswith('移轉·'):
                出.setdefault(str(d.get('詞')), '不動' if 細 in ('消耗', '移轉·不動', '移轉·不動帳') else 細[-1] if 細[-1] in '得失' else '看情況')
    出.update(dict.fromkeys(_拿原來的(), '不動'))
    return 出

@lru_cache(maxsize=None)
def 細類的字(細類: str) -> frozenset:
    表 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '移轉_得失.jsonl'
    return frozenset((d['詞'] for l in 表.read_text(encoding='utf-8').splitlines() if 細類 in l and (d := json.loads(l)).get('細類') == 細類))

def 只是看想(原形: str, 物: str='') -> bool:
    計 = _各類次數(原形)
    if 5 * 計.get('verb.creation', 0) >= sum(計.values()) > 0:
        return False
    if 原形 in _主線的動向():
        return _主線的動向()[原形] == '不動'
    if 原形 in 字表()['動向補']:
        return 字表()['動向補'][原形] == '不動'
    return any(計.values()) and max(計, key=計.get) == 'verb.perception'

@lru_cache(maxsize=4096)
def _各類次數(原形: str) -> dict:
    from 詞網帳 import wn
    計 = {}
    for 義 in wn.synsets(原形, 'v'):
        for l in 義.lemmas():
            if l.name().lower() == 原形:
                計[義.lexname()] = 計.get(義.lexname(), 0) + l.count()
    return 計

def 走動(原形: str) -> bool:
    計 = _各類次數(原形)
    return 原形 in ('join', 'enter') or (any(計.values()) and max(計, key=計.get) == 'verb.motion')

@lru_cache(maxsize=4096)
@lru_cache(maxsize=1024)
def 動的老大(原形: str, 前幾: int=4) -> frozenset:
    from 詞網帳 import wn
    return frozenset(_上位(wn.synsets(原形, 'v')[:前幾]))

def 動向(原形: str) -> str:
    if 原形 in _主線的動向():
        return _主線的動向()[原形]
    if 原形 in 字表()['動向補']:
        return 字表()['動向補'][原形]
    計 = _各類次數(原形)
    if not 計 or not any(計.values()):
        return ''
    不動的, 會動的 = ({'verb.perception', 'verb.cognition', 'verb.communication', 'verb.competition'}, {'verb.possession', 'verb.contact', 'verb.consumption', 'verb.change', 'verb.creation'})
    return '不動' if max(計, key=計.get) in 不動的 and 2 * sum((計.get(k, 0) for k in 會動的)) < sum(計.values()) else ''
_得的, _失的 = (('拿到', '做出', '用錢換進來'), ('交出去', '用掉', '用錢換出去'))

def 是送出去(原: str) -> bool:
    return 動型(原)[0] in _失的

def 接東西(原: str) -> bool:
    import 動形
    from 詞網帳 import wn
    義 = wn.synsets(原, 'v')[:1]
    return bool(義) and 原 not in 動形.表()['不及物動詞'] and (動型(原)[0] in _得的 + _失的 or 義[0].lexname().split('.')[1] in ('contact', 'change', 'creation', 'consumption', 'possession', 'cognition'))

def 弄掉東西(動: str) -> bool:
    from 讀者寫行 import 字表 as 共用
    return 動 in 共用()['從地方拿的動作'] or 動型(動)[0] == '用掉'

def 是煮(動: str) -> bool:
    return 'cook.v.03' in 動的老大(動)

def 只是煮熟(動: str, 物: str) -> bool:
    return 是煮(動) and 動型(動)[0] == '做出' and bool(物) and (bool({'植物', '動物'} & {*型別(物)}) or 屬於(物)[:1] in (['foodstuff'], ['meat']))

def 做同一批(甲: str, 乙: str) -> bool:
    類 = [動型(x)[0] for x in (甲, 乙)]
    return 接東西(甲) and (not any(({*類} <= {*x} for x in (_得的, _失的))))

@lru_cache(1)
def _拿原來的() -> frozenset:
    from 移轉字 import 字
    return frozenset(字['拿原來的去做']) - {'cook'}

@lru_cache(maxsize=4096)
def 動型(原: str, 有收的人: bool=False, 小詞: tuple=()) -> tuple:
    類, 依 = _詞網動型(原, 有收的人)
    if 原 in _拿原來的():
        return ('做', f'拿原來那些去做，不是又多了（移轉字.json「拿原來的去做」）；{依}')
    片 = next((f'{原} {x}' for x in 小詞 if f'{原} {x}' in _主線的動向()), 原)
    向 = _主線的動向().get(片)
    if 向 == '看情況':
        return (類, f'{依}；主線：{片} 是得還是失看情況')
    該 = {'得': _得的, '失': _失的}.get(向)
    if 該 is None or 類 in 該:
        return (類, 依)
    return (該[0 if 向 == '得' or 有收的人 else 1], f'主線：{片}＝{向}' + (f'；也可能 {類}' if 類 not in ('不明', '做') else ''))

@lru_cache(maxsize=4096)
def _詞網動型(原: str, 有收的人: bool=False) -> tuple:
    from 詞網帳 import wn
    義 = wn.synsets(原, 'v')
    if not 義:
        return ('不明', '詞網沒有')
    表 = 字表()['動作型別']
    if 原 == 'be':
        return ('是', 'be')
    if (首 := _動類(義[0], 表)) in ('用錢換進來', '用錢換出去'):
        return (首, f'詞網 {義[0].name()}')
    if 有收的人 and any((x.lexname() in ('verb.possession', 'verb.contact', 'verb.motion') for x in 義[:6])) and ('拿到' not in [_動類(x, 表) for x in 義[:1]]):
        return ('交出去', '句子寫了給誰')
    if 原 in 字表()['動型補']:
        return (字表()['動型補'][原], '字表')
    for k, x in enumerate(義[:2]):
        if (類 := _動類(x, 表)) and (k == 0 or 類 not in ('有', '是')):
            return (類, f'詞網 {x.name()}')
    return ('做', f'詞網 {義[0].name()}')

def _動類(義, 表: dict):
    鏈 = [x.name() for x in 義.hypernym_paths()[0]][::-1]
    return next((k for i, 名 in enumerate(鏈[:4]) for k, v in 表.items() if 名 in v and i <= {'移動': 2, '用掉': 1, '有': 2}.get(k, 3)), None)

def 屬於(字: str) -> list:
    from 常識 import 集合
    return [x.replace(' ', '_') for x, _ in 集合.上位鏈(字.split()[-1].lower())[:3]]

def _是人(字: str, 看幾個=2):
    型 = 型別(字)
    if not 型 or '人' in 型 or '一群人' in 型:
        return True if 型 else None
    尾 = 字.split()[-1]
    return None if 尾.lower().endswith(('er', 'ers', 'or', 'ors', 'ist', 'ists')) and _上位(_義(尾)[:看幾個]) & {'person.n.01', 'animal.n.01'} else False

def _可數(t) -> str:
    if t.tag_ in ('NNS', 'NNPS') or t.text.lower() in ('people', 'children'):
        return '可數複'
    return '不可數' if t.text.lower() in 字表()['不可數名詞'] else '可數單'

def _項(t) -> dict:
    前 = [c.text for c in t.children if c.i < t.i and c.dep_ in ('compound', 'amod')]
    return {'名': ' '.join([*前, t.text]), '型別': 型別(t.text), '幾個': '好幾個' if _可數(t) == '可數複' else '一個'}

def _並(t) -> list:
    頭 = t
    while 頭.dep_ == 'conj' and 頭.head.pos_ in ('NOUN', 'PROPN', 'PRON'):
        頭 = 頭.head
    return [頭, *(c for c in 頭.subtree if c.dep_ == 'conj' and _鏈頭(c) is 頭 or (c.dep_ == 'conj' and _鏈頭(c) == 頭))]

def _鏈頭(t):
    while t.dep_ == 'conj':
        t = t.head
    return t

def _主詞(動):
    while 動 is not None:
        for c in 動.children:
            if c.dep_ in ('nsubj', 'nsubjpass', 'expl') or (c.dep_ == 'attr' and c.i < 動.i):
                return c
        if 動.dep_ not in ('conj', 'xcomp', 'aux', 'auxpass'):
            return None
        動 = 動.head
    return None

def 主詞數(主) -> dict:
    低 = 主.text.lower()
    人稱 = 字表()['人稱'].get(低)
    if 人稱:
        return {'一致': {'單': '單', '我': '我'}.get(人稱[0], '複'), '集合': None}
    if 低 == 'there':
        後 = next((c for c in 主.head.children if c.dep_ in ('attr', 'nsubj', 'dobj') and c.i > 主.i), None)
        return 主詞數(後) if 後 is not None else {'一致': None, '集合': None}
    of = next((g for c in 主.children if c.dep_ == 'prep' and c.text == 'of' for g in c.children if g.dep_ == 'pobj'), None)
    們 = _並(主)
    if len(們) > 1:
        return {'一致': '複', '集合': [_項(x) for x in 們]}
    if 低 in ('each', 'one', 'neither', 'either', 'everyone', 'everybody', 'someone', 'somebody', 'nobody', 'everything', 'nothing'):
        return {'一致': '單', '集合': [dict(_項(of), 幾個='每一個' if 低 == 'each' else '一個')] if of is not None else None}
    if 低 in ('both', 'several', 'many', 'few'):
        return {'一致': '複', '集合': [_項(of)] if of is not None else None}
    if 低 in ('some', 'all', 'most', 'half', 'rest', 'none'):
        return {'一致': 主詞數(of)['一致'] if of is not None else None, '集合': [_項(of)] if of is not None else None}
    return {'一致': '複' if _可數(主) == '可數複' else '單', '集合': [_項(主)]}

def 單複(句: str) -> list:
    出 = []
    for t in _剖(句):
        if t.pos_ in ('VERB', 'AUX') and t.dep_ not in ('aux', 'auxpass') and ((主 := _主詞(t)) is not None):
            出.append({'動詞': t.text, '位': t.idx, '主': 主.text, **主詞數(主)})
    return 出

def 關係詞(句: str) -> list:
    出, 文 = ([], _剖(句))
    for t in 文:
        if t.tag_ not in ('WP', 'WDT', 'WP$', 'WRB'):
            continue
        動 = next((a for a in t.ancestors if a.dep_ == 'relcl'), None)
        if 動 is None:
            continue
        先, 組 = (動.head, [])
        while 先 is not None:
            if 先.pos_ in ('NOUN', 'PROPN', 'PRON'):
                組.append([先])
                if len((們 := [x for x in _並(先) if x.i <= 先.i])) > 1:
                    組.append(們)
            先 = 先.head.head if 先.dep_ == 'pobj' and 先.head.dep_ == 'prep' else None
        要, 因 = (字表()['關係詞'].get(t.text.lower(), []), [])
        if 要 and len(要) == 1:
            合 = [g for g in 組 if all((_合型(x.text, 要[0]) is not False for x in g))]
            if 合 and len(合) < len(組):
                因.append(f'{t.text} 要{要[0]}')
            組 = 合 or 組
        if t.dep_ in ('nsubj', 'nsubjpass'):
            助 = next((c for c in 動.children if c.dep_ in ('aux', 'auxpass')), 動)
            數 = _動數(助.text)
            if 數:
                合 = [g for g in 組 if 數 == ('複' if len(g) > 1 or _可數(g[0]) == '可數複' else '單')]
                if 合 and len(合) < len(組):
                    因.append(f'{助.text} 配{數}數')
                組 = 合 or 組
        集 = [[_項(x) for x in g] for g in 組]
        出.append({'詞': t.text, '位': t.idx, '集合': 集[0] if len(集) == 1 else None, '候選': 集, '依據': '、'.join(因) or '前面最近的那個'})
    return 出

def _合型(字: str, 要: str):
    人 = _是人(字)
    if 要 in ('人', '非人'):
        return None if 人 is None else 人 == (要 == '人')
    型 = 型別(字)
    return None if not 型 else 要 in 型

def _動數(w: str):
    低 = w.lower()
    if 低 in ('is', 'was', 'has', 'does'):
        return '單'
    if 低 in ('are', 'were', 'have', 'do'):
        return '複'
    形 = _形(低)
    return '單' if 形 and '三' in 形 else '複' if '原' in 形 and '過' not in 形 else None

def 做了沒(句: str) -> list:
    表, 出 = (字表(), [])
    文 = _剖(句)
    for t in 文:
        if t.pos_ not in ('VERB', 'AUX') or t.dep_ in ('aux', 'auxpass'):
            continue
        出.append({'動詞': t.text, '原': _原(t.text), '位': t.idx, **dict(zip(('狀', '依據'), _狀(t, 表)))})
    return 出

def _狀(t, 表) -> tuple:
    助 = [c.text.lower() for c in t.children if c.dep_ in ('aux', 'auxpass')]
    否 = any((c.dep_ == 'neg' for c in t.children)) or any((x.endswith("n't") for x in 助))
    if any((c.text.lower() in 表['差一點'] for c in t.children)):
        return ('沒做', 'almost＝差一點')
    if any((c.dep_ == 'mark' and c.text.lower() in ('if', 'unless') for c in t.children)):
        return ('不知道', 'if 後面是假設')
    if t.dep_ in ('xcomp', 'ccomp') and _原(t.head.text) in 表['只是想的'] and any((c.dep_ in ('nsubj', 'nsubjpass') for c in t.head.children)) and (not (t.dep_ == 'xcomp' and _原(t.head.text) in 表['還不知道'])):
        return ('沒做', f'{t.head.text}＝只是想的')
    if t.dep_ in ('xcomp', 'advcl', 'ccomp') and 'to' in 助:
        前, (前狀, _) = (_原(t.head.text), _狀(t.head, 表))
        轉 = any((c.dep_ == 'conj' and any((g.text.lower() == 'but' for g in t.head.children)) for c in t.head.children))
        if t.dep_ != 'advcl' and 前 in 表['沒做成']:
            return ('沒做', f'{前} to＝沒做到') if 前狀 == '做了' else ('做了', f'沒 {前} to＝做到了') if 前狀 == '沒做' and 前 in ('forget', 'fail', 'miss') else ('不知道', f'{前}')
        if t.dep_ != 'advcl' and 前 in 表['做成了']:
            return (前狀, f'{前} to＝做到了')
        if 前 == 'go':
            return ('還沒', 'going to')
        return ('沒做', f'{前} to …, but') if 轉 and 前 in 表['還不知道'] else ('不知道', f'{前} to 只說想做，沒說做了')
    if t.dep_ == 'xcomp' and t.tag_ == 'VBG':
        前 = _原(t.head.text)
        return ('沒做', f'{前} ＋-ing') if 前 in 表['沒做成'] else _狀(t.head, 表)
    if any((x in ('will', "won't", "'ll", 'wo') for x in 助)):
        return ('還沒', 'will')
    if any((x in 表['未定助'] for x in 助)):
        return ('不知道', f'{助[0]}')
    if t.dep_ == 'conj' and (not 助) and (t.tag_ == 'VB'):
        return _狀(t.head, 表)
    if 否:
        return ('沒做', 'not')
    if t.tag_ == 'VBG' and 助 and ('been' not in 助):
        return ('正在', 'be＋-ing')
    if t.tag_ in ('VBD', 'VBN'):
        return ('做了', '過去式或完成')
    return ('平常', '現在式')

def 自己走(原字: str, 小詞=(), 動型: str='', 誰: str='') -> tuple:
    import 字義
    for 片 in (*(f'{原字} {x}' for x in 小詞), 原字):
        if (向 := 字義.進出方向(片.lower(), 誰)):
            return (片.lower(), {'失': '離開', '得': '進來'}[向])
    return (f'{原字} away'.lower(), '離開') if 動型 == '移動' and 'away' in 小詞 else ('', '')

def 剩下的(群: dict, 後來) -> dict | None:
    import 詞形
    成 = 群.get('成員') or []
    共 = set.intersection(*(set(x['名'].lower().split()) for x in 成)) if 成 else set()
    單 = lambda w: 詞形.幹(w) or w

    def 點到(x) -> bool:
        自 = {*x['名'].lower().split()}
        for 說 in 後來:
            字 = 說.split()
            if {單(w) for w in 字} == {單(w) for w in 自} or (字 and 自 - 共 and {*字} & 自 - 共 and (字[-1] in ('one', 'ones') or 單(字[-1]) in {單(w) for w in 共} or {*字} <= 自 - 共)):
                return True
        return False
    剩 = [x for x in 成 if not 點到(x)]
    return {'號': '+'.join((x['號'] for x in 剩)), '名': ' and '.join((x['名'] for x in 剩)), '型別': 剩[0].get('型別', []), '幾個': '好幾個' if len(剩) > 1 else 剩[0]['幾個'], '幾': 剩[0].get('幾', '') if len(剩) == 1 else '', '成員': 剩} if 剩 and len(剩) < len(成) else None

def 集合指(句: str, 前們: list) -> list:
    出, 低 = ([], 句.lower())
    兩 = next((x for x in 前們 if len(x.get('成員') or []) == 2), None)
    群 = next((x for x in 前們 if len(x.get('成員') or []) > 1), None) or next((x for x in 前們 if x['幾個'] == '好幾個'), None)
    for m in re.finditer('\\b(both|neither|either|each|all|none|some|one)(?: of (?:them|the [a-z]+))\\b|\\b(they|the two) both\\b|^(both)\\b', 低):
        詞 = next((g for g in m.groups() if g))
        怎 = {'neither': '沒有一個', 'none': '沒有一個', 'each': '每一個', 'some': '其中幾個', 'one': '其中一個', 'either': '其中一個'}.get(詞, '全部')
        用 = 兩 or 群 if 詞 in ('both', 'neither', 'either') else 群
        出.append({'詞': m[0], '位': m.start(), '集合': 用, '怎麼算': 怎, '依據': '前面那一群' if 用 else '前面沒有一群'})
    for m in re.finditer('\\bthe (former|latter)\\b', 低):
        成 = (兩 or {}).get('成員')
        出.append({'詞': m[0], '位': m.start(), '集合': 成[0 if m[1] == 'former' else 1] if 成 else None, '怎麼算': '第一個' if m[1] == 'former' else '最後一個', '依據': '前面剛好兩個' if 成 else '前面不是剛好兩個'})
    for m in re.finditer('^one\\b(?! of)', 低):
        出.append({'詞': m[0], '位': m.start(), '集合': 群, '怎麼算': '其中一個', '依據': '前面那一群' if 群 else '前面沒有一群'})
    for m in re.finditer('\\bthe (others?|rest)(?: ones?)?\\b(?! (?!is\\b|was\\b|has\\b)[a-z]+s\\b)', 低):
        出.append({'詞': m[0], '位': m.start(), '集合': 群, '怎麼算': '扣掉講過的', '依據': '前面那一群' if 群 else '前面沒有一群'})
    return 出

def 指哪幾個(前們: list, 句: str, 位: int) -> dict:
    x = next((x for x in 集合指(句, []) if x['位'] == 位), None)
    if x is None:
        return {'集合': None, '候選': [], '怎麼算': None, '依據': '不是集合的說法'}
    認 = lambda g: {**g, '型別': 型別(g['名'].split(' and ')[0].split()[-1])}
    群, 因, 低 = ([{**認(g), '成員': [認(y) for y in g.get('成員') or []]} for g in 前們], [], x['詞'].lower())
    if x['怎麼算'] in ('第一個', '最後一個'):
        群 = [g for g in 群 if len(g['成員']) == 2]
        項 = [g['成員'][0 if x['怎麼算'] == '第一個' else 1] for g in 群]
        return {'集合': 項[0] if len(項) == 1 else None, '候選': 項, '怎麼算': x['怎麼算'], '依據': '前面剛好兩個' if len(項) == 1 else '前面不是剛好一對'}
    說過, 兩 = (群, bool(re.match('both|neither|either', 低)))
    if 兩:
        群 = [g for g in 群 if _兩個(g) is not False]
        群 = [g for g in 群 if _兩個(g)] or 群
    if (指名 := re.search(' of the ([a-z]+)$', 低)):
        import 詞形
        幹 = lambda w: 詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()
        叫這個 = [y for g in 說過 for y in [g, *g['成員']] if y['幾個'] == '好幾個' and all((幹(z['名']) == 幹(指名[1]) for z in y.get('成員') or [y]))]
        同 = [y for y in 叫這個 if not 兩 or _兩個(y) is not False]
        if 叫這個 and (not 同):
            return {'集合': None, '候選': [], '怎麼算': '全部', '依據': f'{指名[1]} 不是兩個'}
        if 同:
            群 = [{'句': 0, **y} for y in 同]
            因.append(f'寫了是 {指名[1]}')
    合 = 群 if 指名 and 同 else [g for g in 群 if _角合(句, x, g) is not False]
    if len(合) < len(群):
        因.append('看動作要哪一種')
    群 = 合
    if x['怎麼算'] == '扣掉講過的':
        剩 = [剩下的(g, g.get('後來') or ()) if g['成員'] else g for g in 群 if g['成員'] or g.get('後來') or len(群) == 1]
        群 = [g for g in 剩 if g]
        因.append('扣掉講過的')
    if (包 := next((g for g in 群 if g['成員'] and all((h is g or h['名'] in {m['名'] for m in g['成員']} for h in 群))), None)):
        群 = [包]
    名們 = {(g['號'], g['句'] if g.get('幾') and len({h.get('幾') for h in 群 if h['號'] == g['號']}) > 1 else 0) for g in 群}
    return {'集合': 群[0] if len(名們) == 1 else None, '候選': 群, '怎麼算': x['怎麼算'], '依據': '、'.join(因 + ['只有這一群' if len(名們) == 1 else '合的不只一群' if 群 else '前面沒有一群'])}

def _兩個(g: dict):
    if len(g.get('成員') or []) == 2 and all((y['幾個'] == '一個' for y in g['成員'])):
        return True
    if g.get('成員'):
        return len(g['成員']) == 2
    return int(g['幾']) == 2 if str(g.get('幾', '')).isdigit() else None

def _角合(句: str, x: dict, 群: dict):
    文 = _剖(句)
    頭 = next((t for t in 文 if t.idx == x['位'] or (t.idx == x['位'] + 4 and x['詞'].startswith('the '))), None)
    動 = next((a for a in 頭.ancestors if a.pos_ in ('VERB', 'AUX')), None) if 頭 is not None else None
    if 動 is None:
        return None
    if 頭.dep_ in ('dobj', 'nsubjpass'):
        import 補空格
        要 = 補空格.配類表()['受'].get(_原(動.text)) if hasattr(補空格, '配類表') else None
        return None if not 要 else False if '人' in 群['型別'] else 補空格._屬於(群['名'].split()[-1], 要)
    if 頭.dep_ == 'nsubj' and 動.pos_ == 'VERB':
        if not 群['型別'] or {'人', '動物', '一群人'} & set(群['型別']):
            return True if 群['型別'] else None
        return _是人(群['名'], 4)
    return None

def 通不通(左: str, 填: str, 右: str, 選們: list=()) -> tuple:
    類 = _考什麼(左, 填, 右, [x.lower() for x in 選們 or [填]])
    return 類[0](左, 填.lower(), 右) if 類 else (None, '不會判斷這一種')

def _考什麼(左, 填, 右, 選):
    表, 關 = (字表(), 字表()['關係詞'])
    if {'since', 'for'} <= set(選):
        return (_通_since,)
    if all((x in 關 for x in 選)):
        return (_通_關係,) if 左 and re.search('[A-Za-z]$', 左.strip()) else None
    if all((any((x in v for v in 表['格'].values())) for x in 選)):
        return (_通_格,)
    if all((x in 表['數量詞'] or x in ('some', 'any') for x in 選)) and (not set(選) <= {'a', 'an'}):
        return (_通_數量,)
    詞 = [x.split() for x in 選]
    if all((_形(w[-1]) or w[-1] in ('is', 'are', 'was', 'were', 'am', 'be') for w in 詞)):
        return (_通_動詞,)
    return None

def _通_since(左, 填, 右):
    尾 = re.sub('[.?!]$', '', 右.strip()).lower()
    完 = re.search("\\b(?:has|have|had|been|'ve|'s)\\b", 左.lower())
    單位 = '|'.join(字表()['持續時間單位'])
    點 = bool(re.match('^(?:last|this|next|the) ', 尾) or re.match('^(?:19|20)\\d{2}$', 尾) or re.match('^(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|december|yesterday|noon|midnight|morning|childhood)\\b', 尾) or re.search('\\bago$', 尾) or re.match('^(?:he|she|they|we|i|it|[a-z]+)\\s+(?:was|were|moved|arrived|started|began|left|met|graduated)\\b', 尾))
    段 = not 點 and bool(re.match('^(?:(?:over|more than|about|nearly|almost|at least|around) )?(?:(?:a few|several|many|an?|\\d+|[a-z]+) )?(?:[a-z]+ )?(?:time|' + 單位 + ')$', 尾))
    if not 完:
        return (None, '不是完成式')
    if not 段 and (not 點):
        return (None, f'無法判斷 {尾} 是時間段還是起點')
    if 填 == 'for':
        return (段, f"{尾} {('是一段時間' if 段 else '是時間點，不能配 for')}")
    if 填 == 'since':
        return (點, f"{尾} {('是起點' if 點 else '是一段時間，不能配 since')}")
    return (False, '完成式從那時到現在，用 since／for')

def _通_關係(左, 填, 右):
    文 = _剖(左.strip() + ' that ' + 右.strip())
    關 = next((t for t in 文 if t.idx == len(左.strip()) + 1), None)
    先 = next((t for t in reversed(文) if t.i < 關.i and t.pos_ in ('NOUN', 'PROPN', 'PRON')), None) if 關 is not None else None
    if 先 is None:
        return (None, '找不到前面那個名詞')
    後 = 文[關.i + 1] if 關.i + 1 < len(文) else None
    缺主 = 後 is not None and (後.pos_ in ('VERB', 'AUX') or 後.pos_ == 'ADV')
    光名 = 後 is not None and 後.pos_ in ('NOUN', 'PROPN') and 後.text.islower() and (_可數(後) == '可數單')
    if 填 == 'whose':
        return (光名, '後面直接接名詞＝他的什麼' if 光名 else '後面不是他的什麼')
    if 光名:
        return (False, f'{後.text} 前面要有「誰的」')
    合 = _合型(先.text, 字表()['關係詞'][填][0]) if len(字表()['關係詞'][填]) == 1 else True
    if 填 in ('where', 'when'):
        return (False, '後面缺主詞，要 who／which') if 缺主 else (合, f"{先.text} {('是' if 合 else '不是')}{字表()['關係詞'][填][0]}，後面是完整的句子")
    if not 缺主 and _合型(先.text, '地方') and (not _缺受(關, 文)):
        return (False, '後面的句子不缺人也不缺東西，要 where')
    return (合, f"{先.text} {('合' if 合 else '不合')} {填}")

def _缺受(關, 文) -> bool:
    動 = next((t for t in 文 if t.i > 關.i and t.pos_ == 'VERB'), None)
    return 動 is not None and 動.i + 1 < len(文) and (文[動.i + 1].pos_ == 'ADP')

def _通_數量(左, 填, 右):
    名 = next((t for t in _剖(re.sub('^[^A-Za-z]*', '', 右)) if t.pos_ in ('NOUN', 'PROPN')), None)
    if 名 is None:
        return (None, '後面沒有名詞')
    可 = _可數(名)
    低 = f' {左.lower()} '
    if 填 in ('some', 'any'):
        否 = bool(re.search("n't |\\bnot\\b|\\bnever\\b", 低))
        return ((填 == 'any' if 否 else 填 == 'some' or None) if 可 != '可數單' else False, '否定句用 any' if 否 else '肯定句用 some')
    if 填 == 'little' and re.search('\\bhow $', 低) or (填 == 'few' and re.search('\\b(?:how|too) $', 低) and (可 != '可數複')):
        return (False, f'{名.text} 不配 {填}')
    if 填 in ('how many', 'how much'):
        要 = 字表()['數量詞'][填]
        return (可 == 要, f'{名.text} 是{可}，配 {填}')
    if re.search('\\bhow $', 低) and 填 not in ('many', 'much'):
        return (False, 'how 後面用 many／much')
    if re.search('\\ba $', 低) and 填 not in ('few', 'little'):
        return (False, f'a {填} 不成詞')
    要 = 字表()['數量詞'][填]
    return (可 == 要, f'{名.text} 是{可}')

def _通_格(左, 填, 右):
    表 = 字表()['格']
    全 = (左.strip() + ' ' + 填 + ' ' + 右.strip()).strip()
    左文 = _剖(左.strip()) if 左.strip() else []
    前 = 左文[-1] if len(左文) else None
    右詞 = re.findall("[A-Za-z']+", 右)
    右首 = _剖(右.strip())[0] if 右詞 else None
    前原 = _原(前.text) if 前 is not None else ''
    是雙賓 = 前 is not None and 前原 in set(字表().get('雙賓動詞') or ())
    右冠 = bool(re.match('\\s*(?:a|an|the|\\d+)\\b', 右.lower()))
    if not 是雙賓 and 右首 is not None and (右首.pos_ in ('NOUN', 'ADJ')) and re.match('\\s*[a-z]', 右):
        return (填 in 表['所有'], f'{右首.text} 前面要「誰的」')
    if 是雙賓 and 右冠 and (填 in 表['所有']) and (填 not in 表['受']):
        return (False, f'雙賓動詞 {前.text} 後面是間接受詞，不能放所有格 {填}')
    if 前 is None or (前.pos_ in ('CCONJ',) and len(左文) == 1):
        return (填 in 表['主'], '句首當主詞')
    if 前.pos_ == 'AUX' or 前.lemma_ == 'be':
        return (填 in 表['所有代'], 'be 後面用 mine／hers 這種')
    if 填 in 表['反身']:
        主 = _左主(左文)
        if 主 is None:
            return (None, '找不到主詞')
        return (_同身(主, 填), f'自己做給自己：主詞 {主.text}')
    if 填 not in 表['受']:
        return (False, '動詞、介系詞後面用受格')
    主 = _左主(左文)
    數性 = 字表()['人稱'].get(填)
    別人 = [t for t in 左文 if t.pos_ in ('PROPN', 'NOUN') and (主 is None or t.i != 主.i)]
    if 主 is not None and (not 別人) and 數性 and _同身(主, 填) and (前.pos_ != 'ADP'):
        return (False, f'{填} 要指別人，前面只有 {主.text}')
    if 主 is not None and 前.text.lower() == 'by' and _同身(主, 填):
        return (False, f'{填} 就是主詞自己，要用反身')
    return (True, '受格')

def _同身(主, 代: str):
    數, 性 = (字表()['人稱'].get(代) or ['', ''])[:2]
    低 = 主.text.lower()
    if 低 in 字表()['人稱']:
        return 字表()['人稱'][低][0] == 數 and 字表()['人稱'][低][1] == 性
    if (_可數(主) == '可數複') != (數 == '複'):
        return False
    if 性 == '物':
        return _是人(主.text) is not True
    if 數 in ('我', '我們'):
        return False
    if 性:
        from 每句出事實 import _人性別
        import 補空格
        別 = 補空格._性別(主.text) if hasattr(補空格, '_性別') else _人性別(主.text)
        return _是人(主.text) is not False and 別 in (None, {'男': 'm', '女': 'f'}[性])
    return True

def _通_動詞(左, 填, 右):
    表 = 字表()
    全 = re.sub('\\s+([.?!,])', '\\1', (左.strip() + ' ' + 填 + ' ' + 右.strip()).strip())
    全 = 全[:1].upper() + 全[1:]
    詞, 首 = (填.split(), 填.split()[0])
    左文 = _剖(左.strip()) if 左.strip() else []
    前 = 左文[-1] if len(左文) else None
    前原 = _原(前.text) if 前 is not None else ''
    if 前 is not None and 前.text.lower() not in ('is', 'are', 'was', 'were', 'am', 'has', 'have', 'had') and (前原 in 表['動名詞動詞'] or 前原 in 表['不定詞動詞']) and 前.tag_.startswith('VB'):
        形 = 'to' if 首 == 'to' else '進' if '進' in _形(首) else '原'
        要 = '進' if 前原 in 表['動名詞動詞'] else 'to'
        return (形 == 要, f"{前原} 後面用 {('-ing' if 要 == '進' else 'to ＋原形')}")
    if 首 == 'to':
        return (None, '不會判斷 to')
    if 前 is not None and (前.tag_ == 'MD' or 前.text.lower() in ('have', 'has', 'had', 'already', 'is', 'are', 'was', 'were', 'am')):
        return (None, '不會判斷這一種')
    文 = _剖(全)
    起 = len((左.strip() + ' ').lstrip()) if 左.strip() else 0
    頭 = next((t for t in 文 if t.idx == 起), None)
    if 頭 is None:
        return (None, '對不到位置')
    if len(詞) == 1 and '進' in _形(首) and (not (前 is not None and 前.lemma_ == 'be')):
        return (False, '-ing 前面要有 be')
    動 = next((t for t in 文 if t.idx >= 起 + len(填) - len(詞[-1])), 頭)
    主 = _左主(左文)
    if 主 is None:
        return (None, '找不到主詞')
    數 = 主詞數(主)['一致'] if 主.text.lower() != 'there' else _there數(右)
    助數 = _動數(首)
    if 數 and 助數 and (首 not in ('will',)):
        合 = {'單': '單', '複': '複', '我': '單' if 首 == 'was' else '複'}[數] == 助數
        if not 合:
            return (False, f'主詞 {主.text} 是{數}數')
    if len(詞) == 1 and 首 in ('is', 'are', 'was', 'were') and (not _過去(右)) and (not re.search('\\b(?:this morning)\\b', 右)):
        return (None if 首 in ('was', 'were') else True, f'主詞 {主.text} 是{數}數')
    被 = len(詞) > 1 and any((w in ('is', 'are', 'was', 'were', 'been', 'be') for w in 詞[:-1])) and ('分' in _形(詞[-1])) and ('進' not in _形(詞[-1]))
    if (m := re.match('\\s*by (?:the |my |his |her |a )?([A-Za-z]+)', 右)):
        if _是人(m[1]) and (not 被):
            return (False, '後面有 by 誰，要用被動')
    時 = '未來' if 首 == 'will' else '進行' if len(詞) > 1 and '進' in _形(詞[-1]) and (首 in ('is', 'are', 'am')) else '過進' if len(詞) > 1 and '進' in _形(詞[-1]) else '完成' if 首 in ('has', 'have') and len(詞) > 1 else '過去' if 首 in ('was', 'were', 'did', 'had') or (len(詞) == 1 and _形(首) & {'過', '過單', '過複'} and ('原' not in _形(首))) else '現在'
    要, 因 = _要時(左, 右)
    if 要:
        return (時 in 要, 因)
    return (True, '沒有時間線索，哪個時都說得通')

def _左主(左文):
    名 = [t for t in 左文 if t.pos_ in ('NOUN', 'PROPN', 'PRON', 'NUM', 'DET') and t.dep_ not in ('det', 'poss', 'compound', 'pobj', 'amod', 'nummod', 'dobj') or (t.text.lower() in ('each', 'one', 'there') and t.i <= 1)]
    關 = next((t.i for t in 左文 if t.tag_ in ('WP', 'WDT') and t.i > 0), None)
    子 = next((t.i for t in 左文 if t.text.lower() in ('before', 'after', 'when', 'if', 'because') and t.i > 0), None)
    if 關 is not None:
        名 = [t for t in 名 if t.i < 關]
    if 子 is not None:
        名 = [t for t in 名 if t.i > 子] or 名
    逗 = next((t.i for t in reversed(左文) if t.text in (',', '!', '.')), None)
    if 逗 is not None:
        名 = [t for t in 名 if t.i > 逗] or 名
    if not 名:
        return next((t for t in 左文 if t.pos_ in ('NOUN', 'PROPN', 'PRON')), None)
    return _鏈頭(名[0]) if 名[0].dep_ == 'conj' else 名[0]

def _there數(右: str):
    名 = next((t for t in _剖(右.strip()) if t.pos_ == 'NOUN'), None)
    return None if 名 is None else '複' if _可數(名) == '可數複' else '單'

def _過去(文: str) -> bool:
    return bool(re.search('\\b(?:' + '|'.join(字表()['過去標記']) + ')\\b', 文.lower()))

def _要時(左: str, 右: str) -> tuple:
    低, 表 = (f' {左} ___ {右} '.lower(), 字表())
    if _過去(低):
        return ({'過去', '過進'}, '有過去時間')
    if (m := re.search('\\b(when|before|after|while|if|unless)\\b ([^,.]*)', 低)):
        他 = [w for w in re.findall('[a-z]+', m[2] if '___' not in m[2] else 低[:m.start()])]
        過 = any((_形(w) & {'過', '過單', '過複'} and '原' not in _形(w) for w in 他)) or 'had' in 他
        在子句 = '___' in m[2]
        if m[1] in ('if', 'unless') and (not 在子句) and (not 過):
            return ({'未來'}, 'if ＋現在式，後面用 will')
        if 過:
            return ({'過去'} if 在子句 else {'過去', '過進'}, '另一半是過去')
        if 在子句 and 'will' in 他:
            return ({'現在'}, 'when／if 裡面用現在式')
    if re.search('\\b(?:look|listen)!|\\b(?:right now|now|at the moment)\\b', 低):
        return ({'進行'}, '正在發生')
    if re.search('\\b(?:already|so far|since)\\b', 低):
        return ({'完成'}, 'already／since 用完成式')
    if re.search('\\b(?:tomorrow|next (?:week|month|year)|soon|later)\\b', 低):
        return ({'未來'}, '未來的時間')
    if re.search('\\b(?:every|usually|often|always|sometimes|never)\\b', 低):
        return ({'現在'}, '平常的習慣')
    return (set(), '')

def 行(句: str) -> list:
    import 詞義
    import 螺旋語 as 語
    出, 見 = ([], set())
    for x in 單複(句):
        if x['一致']:
            出.append(語.行('一致', f"{x['動詞']}@{x['位']}", x['主'], x['一致']))
        if len(x['集合'] or ()) > 1:
            出.append(語.行('集合', '+'.join((y['名'] for y in x['集合'])), '、'.join(x['集合'][0]['型別']) or '不明', '湊成一群'))
        for y in x['集合'] or ():
            if y['名'] not in 見 and y['名'].lower() not in 字表()['關係詞']:
                見.add(y['名'])
                出.append(語.行('集合', y['名'], '、'.join(y['型別']) or '不明', y['幾個']))
    for x in 關係詞(句):
        指 = ' '.join((y['名'] for y in x['集合'])) if x['集合'] else '未定 ' + ' '.join(('+'.join((y['名'] for y in g)) for g in x['候選']))
        出.append(語.行('關係', f"{x['詞']}@{x['位']}", 指, x['依據']))
    return 出 + 詞義.行(句)
