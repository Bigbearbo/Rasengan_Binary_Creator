# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import 單位換算
import 約略量
import 螺旋語 as 語
from 基本.查 import 字的用處, 數是, 查行
import 數詞
from 數詞 import 倍數詞
_算數的情形 = ('發生', '沒說', '能', '必須', '還沒', '打算')
_做了多久 = '受 是時間'
_分好了 = '好幾組，分不出哪個跟哪個'

@lru_cache(1)
def _可以帶的修飾() -> frozenset:
    數的修飾 = json.loads((Path(__file__).resolve().parents[1] / '基本' / '登記.json').read_text(encoding='utf-8'))['數的修飾']
    return frozenset((w for w in 數的修飾 if not 約略量.拆(f'Tom has {w} 5 pens.')[1]))

@lru_cache(None)
def _量什麼(單位: str) -> str:
    u = 單位換算.單位(單位)
    return '' if not u else '時間' if u.dim.endswith('時間') else u.dim[:2]

@lru_cache(None)
def _只說哪一種(字: str) -> bool:
    return not 字的用處(字) and 字.isalpha() and (字 not in {**倍數詞, **數詞.分母值, **數詞.倍}) and (not 約略量.拆(f'Tom has {字} 5 pens.')[1])

def _幾個路口(料, 動, x) -> bool:
    from 事實_做量 import _是運動
    return '街上量路的' in 字的用處(料.原形(x)) and _是運動(動['原形'])

class _不懂(Exception):
    pass

class 看趟(查行):

    def 原形(self, 號) -> str:
        return self.卡.get(號, {}).get('原形', '').lower()

    def 是(self, 號, 什麼) -> bool:
        return _量什麼(self.原形(號)) == 什麼

    def 值(self, 號, 可省=False) -> str:
        們 = [d['值'] for d in self.數.get(號, []) if d['怎麼跟'] in ('幾個', '次數') or (d['怎麼跟'] == '其中' and self.是(號, '時間') and (self.卡[號]['單複'] == '單'))]
        數們 = [v for v in 們 if _是數(v)]
        if 可省 and any((d['原字'].lower() in 倍數詞 for d in self.數.get(號, []))):
            raise _不懂(f'{self.字(號)} 前面說的是幾次')
        if len(數們) == 1 and (可省 or len(們) == 1):
            return 數們[0]
        if 可省 and (not 數們):
            return '1'
        if not 們 and self.是(號, '時間') and (self.卡[號].get('單複') == '單') and any((m['修'].lower() in 數詞.第幾 for m in self.修.get(號, []))):
            return '1'
        raise _不懂(f'{self.字(號)} 是多少')

    def 後面沒漏字(self, 號):
        尾 = int(self.卡[號]['位']) + len(self.卡[號]['原字']) + 1 if self.卡[號]['位'] else -1
        for d in self.全部('疑'):
            if d['號'] in self.卡 and self.卡[d['號']]['位'] == str(尾):
                raise _不懂(f"{self.字(號)} 後面的 {self.字(d['號'])}")

    def 前面沒漏字(self, 號):
        位們 = {int(n['位']) for n in self.數.get(號, []) if n['位']}
        for d in self.全部('疑'):
            c = self.卡.get(d['號'])
            if c and c['位'] and (int(c['位']) + len(c['原字']) + 1 in 位們):
                raise _不懂(f"{self.字(號)} 前面的 {c['原字']}")

    def 乾淨(self, 號):
        量的 = _量什麼(self.原形(號))
        for m in self.修.get(號, []):
            if 量的 == '時間' and '整段連著' in 字的用處(m['修']) or (not 量的 and self.型別(號) not in ('時間', '度量', '錢', '字') and _只說哪一種(m['修'].lower())):
                continue
            if self.型別(號) == '時間' and ('接著那段' in 字的用處(m['修']) or self.修是(號, '又一份') or m['修'].lower() in 數詞.第幾):
                continue
            if self.修是(號, '又一份') and '比多少' in 字的用處(m['修']) and any((號 in self.誰(v['號'], '受') and self.類.get(v['號']) in ('拿到', '用錢換進來', '做出') and (not self.誰(v['號'], '比')) for v in self.動們)):
                continue
            if m['修'].lower() not in _可以帶的修飾():
                raise _不懂(f"{m['修']} {self.字(號)}")

    def 拆開(self, d, 有每) -> str:
        號 = d['誰']
        裡 = [x for x in self.誰(號, '內') if self.數.get(x)]
        自己 = [n for n in self.數.get(號, []) if n['值'] != '1']
        return 裡[0] if len(裡) == 1 and (not 自己) and (有每 or (d['角色'] == '受' and (self.是(裡[0], '長度') or self.是(裡[0], '時間')))) else 號

    def 誰做的(self, 動) -> str:
        主 = self.誰(動['號'], '主')
        if len(主) != 1:
            raise _不懂('誰做的' if not 主 else '好幾個人，是各自還是一起')
        if 主[0] == '空':
            if 動['原形'].lower() in ('close', 'shut', 'pause', 'stop', 'halt', 'suspend') and len((受 := self.誰(動['號'], '受'))) == 1:
                return 受[0]
            們 = {x for w in self.動們 for 代 in self.誰(w['號'], '主') if self.是代(代) and self.卡[代]['線索'].startswith('東西') and any((self.型別(y) == '時間' for y in self.誰(w['號'], '受') + self.誰(w['號'], '久'))) for x in self.誰(w['號'], '受') + self.誰(w['號'], '到') if self.是人(x)}
            return 們.pop() if len(們) == 1 else '空'
        if self.是代(主[0]) and self.卡[主[0]]['線索'].startswith('東西'):
            花 = [w['號'] for w in self.動們 if 主[0] in self.誰(w['號'], '主') and any((self.型別(x) == '時間' for x in self.誰(w['號'], '受') + self.誰(w['號'], '久')))]
            後 = [w['號'] for w in self.動們 if 花 and w['號'] not in 花 and (主[0] not in self.誰(w['號'], '主'))]
            if 花 and (not 後) and (next((w['原形'] for w in self.動們 if w['號'] == 花[0])).lower() != 'take') and (載 := [x for x in self.誰(花[0], '受') if self.是人(x)]) and all((self.數.get(x) for x in 載)):
                return 主[0]
            if 花 and (後 or any((self.是人(x) for x in self.誰(花[0], '受') + self.誰(花[0], '到')))):
                人 = [x for x in self.誰(花[0], '受') + self.誰(花[0], '到') + (self.誰(後[0], '主') if 後 else []) if self.是人(x)]
                return 人[0] if 人 else '空'
        return 主[0]

    def 角色是(self, 動, 號, 角) -> bool:
        return any((d['誰'] == 號 and d['角色'] == 角 for d in self.角.get(動, [])))

@lru_cache(None)
def _是停(名: str, 詞性: str) -> bool:
    from 詞網帳 import wn
    停 = {'stop.v.01', 'stop.v.05', 'discontinue.v.01', 'interrupt.v.01', 'rest.v.01', 'rest.v.05', 'stop.n.01', 'stop.n.02', 'interruption.n.02', 'inactivity.n.03', 'pause.n.01'}
    return any((h.name() in 停 for s in wn.synsets(名, 詞性)[:2] for 路 in s.hypernym_paths() for h in 路))

@lru_cache(None)
def _是停樣(字: str) -> bool:
    from 詞網帳 import wn
    停樣 = {'stationary.s.01', 'idle.a.01', 'inactive.s.02', 'inactive.a.02'}
    return any((s.name() in 停樣 or 'not in operation' in s.definition() for s in wn.synsets(字, 'a')[:2]))

def 是停(字: str, 詞性: str) -> bool:
    return 字 in ('wait', 'pause', 'nap') or _是停(字, 詞性)
_停樣 = frozenset({'idle', 'off', 'down', 'inactive', 'closed', 'shut', 'broken'})

def 停著(料, 動) -> bool:
    原 = 動['原形'].lower()
    if 是停(原, 'v') or any((是停(料.原形(x).lower(), 'n') for x in 料.誰(動['號'], '受') + 料.誰(動['號'], '主') if x in 料.卡 and (not 料.是人(x)))):
        return True
    if 原 in ('skip', 'miss'):
        return True
    if 原 == 'break' and any((m['修'].lower() == 'down' for m in 料.修.get(動['號'], []))):
        return True
    if 原 in ('take', 'have') and any((m['修'].lower() == 'off' for m in 料.修.get(動['號'], []))):
        return True
    if 料.類.get(動['號']) == '是' and any((_是停樣(w) or w in _停樣 for w in [料.原形(x).lower() for x in 料.誰(動['號'], '樣')] + [料.字(x).lower() for x in 料.誰(動['號'], '樣')] + [m['修'].lower() for m in 料.修.get(動['號'], [])])):
        return True
    if '去的那趟' in 字的用處(動['原形']) and any(('流出來' in 字的用處(m['修'].lower()) for m in 料.修.get(動['號'], []))) and (not any((料.是人(x) for x in 料.誰(動['號'], '主')))):
        return True
    if 原 in ('close', 'shut', 'suspend') and 料.誰(動['號'], '主') == ['空']:
        return True
    return 原 == 'spend' and any((w['號'] != 動['號'] and 是停(w['原形'].lower(), 'v') and (料.誰(w['號'], '主') == 料.誰(動['號'], '主')) for w in 料.動們))

def _是數(v) -> bool:
    try:
        return Fraction(v) >= 0
    except (ValueError, ZeroDivisionError):
        return v == 'x'

def 讀(行們: list) -> list:
    料, 出 = (看趟(行們), [])
    try:
        for 動 in 料.動們:
            出 += _一件(料, 動)
        _疑(料, 出)
        排 = sorted(出, key=lambda x: x[0])
        if any((a[3] in ('久', '遠') and b[3] == '快' and (a[1] == b[1]) and (a[2] != b[2]) and (a[5] == b[5]) and (not any((r['角色'] == '量' and r['依據'] == 'at' for r in 料.角.get(b[2], [])))) for a, b in zip(排, 排[1:]))):
            raise _不懂('後面那個每，前面那件事算不算')
    except _不懂 as e:
        return [語.行('不懂', '一趟', str(e), '')]
    return [語.行('趟', *x[1:]) for x in sorted(出, key=lambda x: x[0])] + _來回(料, 出)

def _回來(料, 動) -> str:
    for 號, c in 料.卡.items():
        if '回來' in 字的用處(c['原字']) and c['位'] and (r := max((d for d in 料.全部('動') if int(d['位']) < int(c['位'])), key=lambda d: int(d['位']), default=None)) and (r['號'] == 動['號']):
            到 = [int(料.卡[x]['位']) + len(料.卡[x]['原字']) for x in 料.誰(動['號'], '到') if 料.卡.get(x, {}).get('位')]
            if any((int(c['位']) == 尾 + len(' and ') for 尾 in 到)):
                return 號
    return ''

def 同一條路(料, 號) -> bool:
    return '走的路' in 字的用處(料.原形(號)) and any(('一模一樣' in 字的用處(m['修']) for m in 料.修.get(號, [])))

def _走回去(料, 動) -> str:
    if '移動' not in str(料.類.get(動['號'])) or [x for x in 料.誰(動['號'], '受') if not 同一條路(料, x)] or any((d['角色'] != '主' and 料.數.get(d['誰']) for d in 料.角.get(動['號'], []))):
        return ''
    if '自己就是回來' in 字的用處(動['原形']):
        return 動['號']
    if (有 := next((號 for 號, c in 料.卡.items() for d in 料.全部('修') if d['號'] == 動['號'] and {'回來', '回家'} & 字的用處(d['修']) and (c.get('位') == d['位'])), '')):
        return 有
    if any((料.數.get(x) and (not all((數是(n, '一個') for n in 料.數[x]))) for x in 料.誰(動['號'], '主'))):
        return ''
    尾 = int(動['位'] or 0) + len(動['原字']) + 1
    說 = [d for d in 料.全部('修') if d['號'] == 動['號'] and {'回來', '回家'} & 字的用處(d['修'])]
    家 = [號 for 號, c in 料.卡.items() if c.get('位') == str(尾) and '回家' in 字的用處(c['原字']) and (not any((d['誰'] == 號 for 們 in 料.角.values() for d in 們)))]
    return 動['號'] if 說 or 家 else ''

def _走去(料, 動) -> str:
    到 = 料.誰(動['號'], '到')
    if any(('回來' in 字的用處(d['修']) for d in 料.全部('修') if d['號'] == 動['號'])):
        return ''
    if '移動' not in str(料.類.get(動['號'])) or 料.誰(動['號'], '受') or len(到) != 1 or (料.型別(到[0]) in ('人', '動物', '時間', '度量', '錢', '字', '不明')) or any((料.數.get(d['誰']) for d in 料.角.get(動['號'], []) if d['角色'] != '主')) or (not 料.是人(料.誰(動['號'], '主')[0])):
        return ''
    return 到[0] if 料.卡.get(到[0], {}).get('位') else ''

def _來回的趟(料, 動) -> list:
    return [x for x in 料.誰(動['號'], '受') if 料.原形(x) == 'trip' and any(('來回' in 字的用處(m['修']) for m in 料.修.get(x, [])))]

def _來回(料, 出) -> list:
    行 = []
    if any((d['號'] in 料.卡 and 料.原形(d['號']) == 'time' for d in 料.全部('疑'))):
        return [語.行('不懂', '一趟', '來回幾次沒接上', '')]
    for 動 in 料.動們:
        if 動['情形'] not in _算數的情形 or any((x[2] == 動['號'] and x[3] == '遠' for x in 出)):
            continue
        主 = 料.誰(動['號'], '主')
        趟們 = _來回的趟(料, 動)
        if len(主) != 1 or len(趟們) > 1:
            continue
        if 趟們:
            數 = [n['值'] for n in 料.數.get(趟們[0], []) if n['怎麼跟'] == '幾個']
            if not 數 and 料.卡[趟們[0]].get('單複') == '單' or (len(數) == 1 and _是數(數[0])):
                行.append(語.行('來回', 主[0], 動['號'], 數[0] if 數 else 1, f"{料.字(趟們[0])}@{料.卡[趟們[0]]['位']}"))
        elif (回 := _回來(料, 動)):
            行.append(語.行('來回', 主[0], 動['號'], 1, f"{料.字(回)}@{料.卡[回]['位']}"))
        elif (回 := _走回去(料, 動)):
            行.append(語.行('來回', 主[0], 動['號'], '1/2', f"{(料.字(回) if 回 != 動['號'] else 動['原字'])}@{(料.卡.get(回) or 動)['位']}"))
        elif len(料.動們) == 1 and (去 := _走去(料, 動)):
            行.append(語.行('來回', 主[0], 動['號'], '1/2', f"{料.字(去)}@{料.卡[去]['位']}"))
    return 行

def 單趟(料) -> bool:
    return any(('單趟' in 字的用處(料.原形(x)) and any((數是(n, '每一個') for n in 們)) for x, 們 in 料.數.items()))

def _一件(料, 動) -> list:
    號, 件 = (動['號'], [])
    有每 = lambda x: any((料.是一段(t) for t in 料.誰(x, '每')))
    角 = [d for d in 料.角.get(號, []) if (d['角色'] in ('受', '量', '久', '樣', '處', '為', '次') or ((d['角色'] in ('到', '價') or (d['角色'] == '比' and d['依據'] == 'as')) and 有每(d['誰'])) or 花掉的(料, 動, d)) and (not 說何時(料, 動, d))]
    久們 = 料.誰(號, '久')
    假每 = {d['誰'] for d in 料.角.get(號, []) if d['角色'] == '每' and '一個' in 字的用處(d['依據']) and 料.修.get(d['誰'])}
    每 = [x for x in 料.誰(號, '每') if x not in 假每 and 料.是一段(x) and (not (x in 久們 and any(('/' in n['值'] for n in 料.數.get(x, [])))))]
    每一天 = [x for x in 久們 if x not in 每 and 料.是一段(x) and any((數是(n, '每一個') for n in 料.數.get(x, []))) and any((_是數(n['值']) for n in 料.數[x]))]
    每 += 每一天
    物們 = [(d, 料.拆開(d, 每)) for d in 角]
    物們 = [(d, x) for d, x in 物們 if 料.數.get(x) or (d['角色'] == '時' and d['依據'].lower() in ('during', 'in', 'on') and 料.是(x, '時間') and any((m['修'].lower() in 數詞.第幾 for m in 料.修.get(x, []))))]
    次們 = 料.誰(號, '次')
    物們 = [(d, x) for d, x in 物們 if d['角色'] == '次' or (x not in 次們 and (not (x in 每 and d['依據'] in 次們)))]
    if len(次們) > 1:
        raise _不懂('好幾個幾次')
    if 次們 and any((int(動['位']) < int(w['位']) < 位(料, 次們[0]) for w in 料.動們 if w['位'])):
        raise _不懂('幾次說的是哪件事')
    if 次們 and any((料.卡.get(y, {}).get('位') and int(料.卡[y]['位']) == int(料.卡[次們[0]]['位']) + len(料.卡[次們[0]]['原字']) + 1 for x in 料.誰(號, '受') for y in (x, *料.誰(x, '屬')))):
        raise _不懂('是幾次，還是幾倍')
    掛 = {x: 每x[0] for _, x in 物們 if (每x := [t for t in 料.誰(x, '每') if 料.是一段(t)])}
    if any((x not in 每 and x not in 久們 and (x not in 假每) for x in 料.誰(號, '每'))):
        return []
    每一個做 = bool(每) and any((數是(n, '每一個') for x in 料.誰(號, '主') for n in 料.數.get(x, [])))
    if 每一個做 and (not 久們):
        return []
    if 每 and (not 掛) and ({x for _, x in 物們} <= {*(趟 := _來回的趟(料, 動))}) and (趟 or _回來(料, 動)):
        return []
    歸別人 = {x for _, x in 物們 if x not in 掛 and 料.誰(x, '每')}
    if 每 and (not 掛):
        候 = [x for d, x in 物們 if d['角色'] != '處' or x != d['誰']]
        候 = [x for x in 候 if x not in 每一天 and any((_是數(n['值']) for n in 料.數[x]))]
        速裡 = [x for d, x in 物們 if x in 候 and x != d['誰']]
        候 = 速裡 if len(速裡) == 1 == len(set(每)) else 候
        for t in dict.fromkeys(每):
            這 = 候 if len(候) == 1 and len(set(每)) == 1 and (候[0] in 速裡 or not 前一個數(料, t) or 緊跟(料, 候[0], t)) else [x for x in 候 if x not in 掛 and 緊跟(料, x, t)]
            if not 這 and len(set(每)) == 1 and (位(料, t) < int(動['位'] or 0)):
                這 = [x for x in 候 if x not in 久們]
            if len(這) != 1:
                raise _不懂(f'每 {料.字(t)} 是跟哪個數一組')
            掛[這[0]] = t
    if len(set(每) | set(掛.values())) == 1 and 掛:
        掛.update({x: 每[0] for d, x in 物們 if 每 and x not in 掛 and (d['角色'] == '受') and (位(料, x) < int(料.卡[每[0]]['位'])) and any((料.角色是(號, y, '受') and 位(料, y) > 位(料, x) for y in 掛))})
    for d, x in 物們:
        if x in 歸別人 or (料.型別(x) == '錢' and x not in 掛):
            continue
        每次 = x not in 次們 and x not in 掛 and 次們 and 是每次(料, d, x, 次們[0], 掛.get(次們[0], ''))
        種 = '快' if x in 掛 or 每次 else '次' if x in 次們 else '久' if 料.是(x, '時間') or (d['角色'] == '久' and 料.型別(x) == '時間') else '遠' if 料.是(x, '長度') or _幾個路口(料, 動, x) else ''
        if 種 == '久' and (料.類.get(號) == '有' or (d['依據'] == '那裡有' and (not 料.誰(號, '剩')))) and 料.誰(x, '內'):
            continue
        if not 種 or (d['角色'] == '處' and x == d['誰'] and (種 != '快')) or (每一個做 and 種 != '久'):
            continue
        if 種 != '快' and 料.誰(號, '樣') and (not (種 == '久' and 停著(料, 動))):
            continue
        if d['寫的'] == '跟誰比' and d['依據'] not in 次們 and (not (種 == '久' and 停著(料, 動))) and (not {'回來', '回家'} & (字的用處(d['依據']) | 字的用處(料.字(d['依據']) if d['依據'] in 料.卡 else ''))):
            continue
        if 種 == '快' and 料.型別(x) == '人' and any((料.是代(m) and 料.卡[m]['線索'].startswith('東西') for m in 料.誰(號, '主'))):
            raise _不懂(f'{料.字(x)} 是做的人，還是做出來的')
        料.乾淨(x)
        if x != d['誰'] and 種 != '快':
            料.乾淨(d['誰'])
        沒做停 = 種 == '久' and 動['情形'] == '沒做' and (len(物們) == 1) and (not 每) and (not 次們) and (not 料.誰(號, '受'))
        if 動['情形'] not in _算數的情形 and (not 沒做停):
            raise _不懂(f"{動['原字']} {動['情形']}")
        主 = 料.誰做的(動)
        if 料.型別(主) == '錢':
            raise _不懂('誰做的')
        if (種 == '遠' or (每次 and 料.是(x, '長度'))) and (d['角色'] == '量' and d['依據'] not in 次們 or 料.類.get(號) == '拿到' or (料.類.get(號) in ('有', '是') and 料.卡.get(主, {}).get('線索', '').startswith('量詞')) or (not 料.會走(主, 號)) or 料.誰(x, '內')):
            continue
        料.後面沒漏字(x)
        料.前面沒漏字(x)
        if x in 掛 and 料.是(x, '時間') and 料.是(掛[x], '時間') and (料.值(x) != 'x') and ((倍 := 單位換算.倍(料.原形(x), 料.原形(掛[x]))) is None and 單位換算.單位(料.原形(x)).dim.startswith('曆') or (倍 and 倍 * Fraction(料.值(x)) > Fraction(料.值(掛[x], True)))):
            raise _不懂(f'每 {料.字(掛[x])} 是跟哪個數一組')
        if x in 掛 and x == 掛[x]:
            raise _不懂(f'每 {料.字(x)} 做多少')
        if 種 == '遠' and _回來(料, 動):
            raise _不懂(f'{料.字(x)} 是單趟，還是來回一共')
        方向 = 種 in ('遠', '久') and (not 每次) and 單趟(料)
        種 = '快' if 方向 else 種
        每幾, 每什麼 = ('1' if 掛[x] in 每一天 else 料.值(掛[x], True), 料.原形(掛[x])) if x in 掛 else ('1', 'time') if 每次 else ('1', 'way') if 方向 else ('', '')
        情形 = '停著' if 種 == '久' and (沒做停 or (動['情形'] in ('發生', '沒說') and 停著(料, 動))) else 動['情形']
        件.append((位(料, x), 主, 號, 種, 料.值(x), 'time' if x in 次們 else 料.原形(x), 每幾, 每什麼, 情形))
    for d in 料.角.get(號, []):
        if d['角色'] == '帶' and d['誰'] in 料.卡 and _是停(料.原形(d['誰']).lower(), 'n') and 料.數.get(d['誰']):
            時修 = [m['修'].lower() for m in 料.修.get(d['誰'], []) if _量什麼(m['修'].lower()) == '時間']
            if len(時修) == 1 and 動['情形'] in ('發生', '沒說'):
                主 = 料.誰做的(動)
                件.append((位(料, d['誰']), 主, 號, '久', 料.值(d['誰']), 時修[0], '', '', '停著'))
    if 件 and any((not _是數(n['值']) for x in 料.誰(號, '為') for n in 料.數.get(x, []))):
        raise _不懂('每多少走這麼遠')
    順 = sorted(件)
    if any((a[3] == b[3] == '快' and a[5:] == b[5:] for a, b in zip(順, 順[1:]))):
        raise _不懂('兩個快慢，另一個是誰的')
    if 件:
        寫了 = {x for d, x in 物們} | set(掛.values()) | set(每)
        for d in 料.角.get(號, []):
            if d['角色'] != '每' and d['誰'] not in 寫了 and (not (d['角色'] == '時' and {'這段時間', '往前', '往後'} & 字的用處(d['依據']))) and 料.是(d['誰'], '時間') and 料.數.get(d['誰']):
                raise _不懂(f"{料.字(d['誰'])} 那段時間沒算到")
    return 件

def 是每次(料, d, x, 次, 每) -> bool:
    if d['角色'] == '受' and 每 and _一次幾個(料, x) and (位(料, x) < 位(料, 次)):
        return True
    if not (料.是(x, '時間') or 料.是(x, '長度')) or d['角色'] in ('處', '時'):
        return False
    if 料.是(x, '時間') and 每 and (not 比較短(料.原形(x), 料.原形(每))):
        return False
    if 位(料, x) > 位(料, 次) and (not 每) and (d['角色'] == '久') and (d['依據'].lower() == 'in'):
        return False
    if 位(料, x) > 位(料, 次):
        raise _不懂(f'{料.字(x)} 是一次的，還是一共的')
    return True

def _一次幾個(料, x) -> bool:
    return any((_是數(n['值']) for n in 料.數.get(x, []))) and 料.型別(x) not in ('人', '一群人', '動物', '植物', '時間', '錢') and (not 料.誰(x, '屬')) and (not 料.全部('提到', 號=x, 怎麼='前面的'))

def 比較短(甲: str, 乙: str) -> bool:
    倍 = 單位換算.倍(甲, 乙)
    return 倍 < 1 if 倍 is not None else 單位換算.單位(乙).dim.startswith('曆')

def 花掉的(料, 動, d) -> bool:
    if d['角色'] != '時' or 動['情形'] == '還沒' or (not 料.是(d['誰'], '時間')) or any((料.型別(x) == '時間' for x in 料.誰(動['號'], '久') + 料.誰(動['號'], '受'))):
        return False
    if '再過' in 字的用處(d['依據']) and bool(料.數.get(d['誰'])):
        return True
    return d['依據'].lower() == 'during' and bool(料.數.get(d['誰'])) or (d['依據'].lower() in ('during', 'in', 'on') and (any((m['修'].lower() in 數詞.第幾 for m in 料.修.get(d['誰'], []))) and 料.卡[d['誰']].get('單複') == '單'))

def 說何時(料, 動, d) -> bool:
    if d['角色'] == '量' and 料.型別(d['誰']) == '時間':
        return bool({'往前', '往後'} & (字的用處(d['依據']) | 字的用處(料.字(d['依據']))))
    from .多久 import 變成幾歲
    import 移轉部件
    問 = 料.類.get(動['號']) in ('有', '是') and 動['原形'] not in 移轉部件.字['加動詞'] and any((n['原字'] == 'x' for x in 料.誰(動['號'], '受') for n in 料.數.get(x, [])))
    return d['角色'] == '久' and (動['情形'] == '還沒' or 問) and (料.類.get(動['號']) in ('是', '有') or 變成幾歲(動['原形'])) and (not d['依據'] or '再過' in 字的用處(d['依據']))

def 位(料, x) -> int:
    們 = [int(n['位']) for n in 料.數.get(x, []) if n['位']] or ([int(料.卡[x]['位'])] if 料.卡.get(x, {}).get('位') else [])
    if not 們:
        raise _不懂(f'{料.字(x)} 在哪裡')
    return min(們)

def 緊跟(料, x, 每) -> bool:
    return 前一個數(料, 每) == x

def 前一個數(料, 每) -> str:
    此 = 料.卡[每]['位']
    前 = [(位(料, y), y) for y in 料.數 if y in 料.卡 and y != 每 and any((n['位'] and _是數(n['值']) and (not (n['值'] == '1' and (not n['原字'].isdigit()))) for n in 料.數[y]))]
    return max((p for p in 前 if 此 and p[0] < int(此)), default=(0, ''))[1]

def _疑(料, 出) -> None:
    for 號 in 料.數 if 出 else []:
        if 料.型別(號) == '時間' and (not any((號 in [r['誰'] for r in 組] for 組 in 料.角.values()))) and (not any((r['角色'] == '內' and 料.型別(r['誰']) == '時間' for r in 料.角.get(號, [])))):
            raise _不懂(f'{料.字(號)} 沒放進去')
    用到 = {y for x in 出 for y in x[1:3]} | {號 for 號 in 料.數 if any((料.數[號][0]['位'] and 位(料, 號) == x[0] for x in 出))}
    for d in 料.全部('疑') if 出 else []:
        if d['為什麼'] == _分好了 and all((x[3] != '快' or x[7] for x in 出 if x[2] == d['號'])):
            continue
        if d['為什麼'].endswith('可是沒有東西') and 料.類.get(d['號']) == '放' and any((x[2] == d['號'] and x[3] == '久' for x in 出)):
            continue
        if d['為什麼'] == _做了多久 and any((x[2] == d['號'] and (x[5] == 'time' or 料.量什麼(x[5]) == '時間') for x in 出)):
            continue
        在這 = [r['誰'] for r in 料.角.get(d['號'], [])] + [d['號']]
        if 料.型別(d['號']) == '人' or any((x in 料.數 and (料.是(x, '時間') or 料.是(x, '長度')) for x in 在這)):
            raise _不懂(f"{料.字(d['號'])} {d['為什麼']}")
        if not d['號'] or d['號'] in 用到:
            raise _不懂(f"{料.字(d['號'])} {d['為什麼']}".strip())
