# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import namedtuple
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 查行, 用處的字
率 = namedtuple('率', '物 每 值 主 動 類 行 樣 人的', defaults=('', False))
數 = namedtuple('數', '物 值 動 行 樣', defaults=('',))
_真的 = ('', '發生', '沒說', '有')
_錢們 = ('money', 'dollar', 'cent', 'buck')

class 不乘(Exception):
    pass

def _有幾個(料, 號: str) -> tuple:
    數們 = [(x, n) for x in 料.行們 if 語.種類(x) == '數' for n in 語.取欄([x], '數') if n['跟'] == 號 and n['值'] != 'each']
    return (數們[0][0], int(數們[0][1]['值'])) if len(數們) == 1 and 數們[0][1]['怎麼跟'] == '幾個' and 數們[0][1]['值'].isdigit() and (int(數們[0][1]['值']) > 1) else ()

def _一起做的幾個(料, 趟: dict) -> tuple:
    誰 = 趟['誰']
    各 = {n['跟'] for n in 料.全部('數') if n['值'] == 'each'} or any((u['哪種'] == '每一個' and u['原字'].lower() == 'each' and (int(u['位']) > int(料.卡[誰]['位'])) and (not any((int(a['位']) > int(u['位']) for a in 料.全部('詞') if a['型別'] == '時間'))) for u in 料.全部('用處')))
    u = _單位(趟['單位'])
    if 各 or 趟['單位'] in _錢們 or (u and u.dim.startswith(('長', '時間', '曆時間'))):
        return ()
    return _有幾個(料, 誰)

def _問別天(問: str) -> bool:
    from 接基本行 import 基本行
    return any((d['角色'] == '時' for d in 語.取欄(list(基本行(問)), '角')))

def _單位(名):
    import 單位換算
    return 單位換算.單位(名)

def _是時間(名) -> bool:
    u = _單位(名)
    return bool(u) and u.dim in ('時間', '曆時間')

def _換(值, 從, 到):
    if 從 == 到:
        return 值
    甲, 乙 = (_單位(從), _單位(到))
    return 值 * F(甲.factor) / F(乙.factor) if 甲 and 乙 and (甲.dim == 乙.dim) else None

def _同物(甲, 乙) -> bool:
    return 甲 == 乙 or (甲 in _錢們[:2] and 乙 in _錢們[:2])

def _是名字(號, 卡) -> bool:
    return bool(卡.get('是代')) or (not 卡.get('屬於') and (號.startswith('人') or 卡.get('原字', '')[:1].isupper()))

class _題:

    def __init__(self, 底們, 行們):
        self.料 = [查行(x) for x in 底們]
        self.率們, self.量們, self.一起, self.那次 = ([], [], {}, {})
        for _, 句, 行 in 行們:
            種 = 行.split('｜', 1)[0]
            if 種 == '趟':
                self._趟(句, 行)
            elif 種 == '每份':
                self._每份(行)
            elif 種 == '有':
                d = 語.取欄([行], '有')[0]
                if d['情形'] == '有' and (not d['單位']):
                    self.量們.append(數(d['名'], F(d['值']), '', 行, d['樣']))
        for _, _, 行 in 行們:
            if 行.startswith('筆｜'):
                self._每個用掉(行, {k for _, k, x in 行們 if x.startswith('趟｜')})
        self.用 = {}
        for r in list(self.率們):
            if r.行.startswith('每份'):
                號 = 語.取欄([r.行], '每份')[0]['底號']
                self.量們 += [數(d['名'], F(d['值']), '', 行, d['樣']) for _, _, 行 in 行們 if 行.startswith('有｜') for d in 語.取欄([行], '有') if d['號'] == 號 and d['情形'] == '每']

    def 名(self, 句, 號) -> str:
        料 = self.料[句 - 1]
        卡 = 料.卡.get(號, {})
        return '' if _是名字(號, 卡) else 卡.get('原形', '')

    def _趟(self, 句, 行):
        d = 語.取欄([行], '趟')[0]
        if d['情形'] not in _真的:
            raise 不乘(f'還沒做的：{行}')
        料 = self.料[句 - 1]
        動, 類 = (next((v['原形'] for v in 料.動們 if v['號'] == d['動']), ''), 料.類.get(d['動'], ''))
        if d['哪種'] in ('久', '次'):
            self.量們.append(數(d['單位'], F(d['值']), 動, 行))
        elif d['哪種'] == '快':
            主 = self.名(句, d['誰'])
            每 = [(d['每'], F(d['每幾'] or 1))]
            if 主 and 料.卡[d['誰']]['單複'] == '單':
                每.append((主, F(1)))
            elif 主 and (幾行 := _一起做的幾個(料, d)):
                每.append((主, F(幾行[1])))
                self.一起[主] = 幾行
            self.率們.append(率(d['單位'], 每, F(d['值']), 主, 動, 類, 行))

    def _每個用掉(self, 行, 有趟: set):
        d = 語.取欄([行], '筆')[0]
        類, _, 動 = d['怎麼有'].partition(':')
        號, _, 句 = d['誰的'].partition('@')
        句 = int(句 or 0)
        if not 句 or 句 in 有趟 or any((p['物號'] == d['代號'] for r in self.率們 for p in 語.取欄([r.行], '每份'))):
            return
        料 = self.料[句 - 1]
        if any((料.型別(x) == '時間' for x in 料.卡)):
            return
        if d['各'] == '每' and 類 == '用掉' and d['值'].isdigit() and (號 in 料.卡) and (主 := self.名(句, 號)) and (料.全部('數', 跟=號, 值='each') or 料.全部('用處', 哪種='每一個')):
            if (幾行 := _有幾個(料, 號)):
                self.那次[主] = 幾行
            self.率們.append(率(d['名'], [(主, F(1))], F(d['值']), 主, 動, 類, 行))

    def _每份(self, 行):
        d = 語.取欄([行], '每份')[0]
        if d['怎麼'] == '沒說':
            return
        if d['怎麼'] != '裝':
            raise 不乘(f'不是剛好這麼多：{行}')
        每 = [(d['底'], F(d['底幾個'] or 1))]
        if d['每多久']:
            幾, 久 = d['每多久'].split(' ', 1)
            每.append((久, F(幾)))
        號, 句 = d['物號'].split('@')
        料 = self.料[int(句) - 1]
        動 = next((a['號'] for a in 料.全部('角') if a['誰'] == 號 and a['角色'] == '受'), '')
        self.率們.append(率(d['物'], 每, F(d['值']), d['底'], next((v['原形'] for v in 料.動們 if v['號'] == 動), ''), 料.類.get(動, ''), 行, d['底樣'], d['底號'].startswith('人')))

    def 記(self, x):
        self.用[x.行] = True
        return x

    def 幾個(self, 物, 為誰):
        率們 = [r for r in self.率們 if _同物(r.物, 物) and r.行 not in self.用]
        量們 = [q for q in self.量們 if q.行 not in self.用 and (_換(q.值, q.物, 物) if _是時間(物) else q.物 == 物 or None) is not None]
        if len(率們) > 1:
            raise 不乘(f'{物} 說了不只一種')
        if 率們:
            r = self.記(率們[0])
            if _是時間(物) and (not _同一件(r, 為誰)):
                raise 不乘(f'{r.動} 的時間不能拿來算 {為誰.動}')
            return (r.值, r.每, r)
        if len(量們) > 1:
            raise 不乘(f'{物} 說了不只一種')
        if 量們:
            q = self.記(量們[0])
            if _是時間(物) and _同物(q.物, 為誰.物):
                raise 不乘(f'{q.值} {q.物} 不是用來算 {物} 的')
            短 = ('hour', 'minute', 'second')
            if _是時間(物) and q.物 in 短 and (物 not in 短):
                raise 不乘(f'一{物}做幾{q.物}，沒說')
            if 為誰.主 == 物 and (not set(為誰.樣.split()) <= set(q.樣.split())):
                raise 不乘(f'說的是 {為誰.樣} {物}，有的是 {q.樣}')
            if _是時間(物) and (not _同一件(q, 為誰)):
                raise 不乘(f'{q.動} 的時間不能拿來算 {為誰.動}')
            return (_換(q.值, q.物, 物) if _是時間(物) else q.值, [], q)
        return None

    def 算(self, 物, 時, 一個的):
        源 = [r for r in self.率們 if _同物(r.物, 物)]
        if len(源) != 1:
            raise 不乘(f'{物} 有 {len(源)} 個來源')
        頭 = self.記(源[0])
        值, 還 = (頭.值, list(頭.每))
        if 一個的 == 'it' and 頭.主 and any((q.物 == 頭.主 for q in self.量們)):
            raise 不乘('it 是哪一個，不清楚')
        while 還:
            名, 幾 = 還.pop(0)
            if 幾 == 1 and (名 == 一個的 or (一個的 in ('it', 'he') and 名 == 頭.主 and (not any((q.物 == 名 for q in [*self.量們, *self.率們]))))):
                continue
            if 時 and 名 == 時[0]:
                if (只 := [r for r in self.率們 if r.物 == 名 and any((_是時間(n) for n, _ in r.每)) and (時[1] > r.值)]):
                    raise 不乘(f'一{只[0].每[0][0]}只做 {只[0].值} {名}，{時[1]} {名}裡做了幾{名}，沒說')
                值, 時 = (值 * 時[1] / 幾, None)
                continue
            if 名 in self.那次 and 名 == 頭.主 and any((q.物 == 名 and q.行.startswith('問句') for q in self.量們)):
                self.用.update({q.行: True for q in self.量們 if q.物 == 名 and q.值 == self.那次[名][1] and (not q.行.startswith('問句'))})
                self.用[self.那次[名][0]] = True
            if 名 in self.一起 and 名 == 頭.主:
                自己 = [q for q in self.量們 if q.物 == 名 and q.值 == self.一起[名][1] and (not q.行.startswith('問句'))][:1]
                self.用.update({q.行: True for q in 自己})
            有 = self.幾個(名, 頭)
            if 名 in self.一起 and 名 == 頭.主:
                self.用[self.一起[名][0]] = True
                有 = 有 or (F(1) if 一個的 == 名 else F(幾), [], None)
            if 有:
                值, 還 = (值 * 有[0] / 幾, 還 + list(有[1]))
                continue
            if 時 and _是時間(名) and ((換 := _換(時[1], 時[0], 名)) is not None) and (not (_同物(物, 'money') and 名 in ('hour', 'day'))):
                if 名 in ('hour', 'minute', 'second') and 時[0] not in ('hour', 'minute', 'second'):
                    raise 不乘(f'一{時[0]}做幾{名}，沒說')
                值, 時 = (值 * 換 / 幾, None)
                continue
            raise 不乘(f'有幾個 {名}，沒說')
        if 時:
            raise 不乘('問的那段時間沒有用到')
        return (值, 頭)

def _同一件(甲, 乙) -> bool:
    return 甲.動 == 乙.動 or ((_同物(乙.物, 'money') or getattr(乙, '人的', False)) and _是做工(甲.動))

def _是做工(原) -> bool:
    from 詞網帳 import wn
    return any((p.name() == 'work.v.02' for x in wn.synsets(原, 'v')[:3] for q in x.hypernym_paths() for p in q))

def _要的(料, 動) -> bool:
    from .有一群 import _是要
    return any((_是要(d['依據'].split()[-1]) for d in 料.全部('類') if d['號'] == 動 and d['依據']))

def _還差(t, 問料, 物, 值):
    if not any((x['算什麼'] == '還要多少' for x in 問料.全部('問'))):
        return 值
    有 = [q for q in t.量們 if q.物 == 物 and q.行 not in t.用]
    人名 = {x['原字'].lower() for 料 in t.料 for h, x in 料.卡.items() if _是名字(h, x)}
    if len(有) > 1 or (有 and (not set(有[0].樣.split()) <= 人名)):
        raise 不乘(f'手上有幾個 {物}，沒說清楚')
    return max(值 - t.記(有[0]).值, F(0)) if 有 else 值

def _問(料) -> tuple:
    問們 = 料.全部('問')
    if len(問們) != 1 or not (問們[0]['算什麼'] in ('幾個', '總共') or (問們[0]['算什麼'] == '還要多少' and any((_要的(料, v['號']) for v in 料.動們)))) or 問們[0]['回什麼'] != '數':
        raise 不乘('問的不是一共幾個')
    號 = 問們[0]['什麼']
    if any((n['值'] == 'x' and n['跟'] == 號 and ('dozen' in n['原字'].lower()) for n in 料.全部('數'))):
        raise 不乘('問的是幾打，還不會換')
    動們 = [v for v in 料.動們]
    if 號 not in 料.卡 or len(動們) != 1 or 動們[0]['情形'] not in (*_真的, '還沒'):
        raise 不乘('問句看不懂')
    if 料.全部('沒讀') or any((號 in d['號們'].split('、') for d in 料.全部('並列'))):
        raise 不乘('問句問了不只一種東西')
    if (多 := [m['修'] for m in 料.全部('修') if m['修'].lower() not in ('total', 'altogether') and (not (m['修'].lower() == 'more' and _要的(料, 動們[0]['號'])))]):
        raise 不乘(f'問句還說了 {多[0]}')
    動, 時, 另 = (動們[0], None, [])
    if 料.型別(號) == '錢' and (not 料.卡[號]['原字'].isascii()):
        料.卡[號]['原形'] = 'money'
    主 = [d['誰'] for d in 料.全部('角') if d['角色'] == '主' and d['號'] == 動['號']]
    for d in 料.全部('角'):
        if d['角色'] in ('主', '受', '內', '共', '屬') or d['誰'] == 號 or 料.字(d['誰']).lower() in ('total', 'all'):
            continue
        if d['角色'] not in ('時', '每', '久') or 料.型別(d['誰']) != '時間' or 時:
            raise 不乘(f"問句還說了 {d['依據']}")
        幾 = [n['值'] for n in 料.數.get(d['誰'], []) if n['怎麼跟'] == '幾個' and n['值'] != 'each']
        if not 幾 and d['角色'] != '每' or (幾 and (not 幾[0].replace('/', '').isdigit())):
            raise 不乘('問的是哪一段時間，不清楚')
        時 = (料.卡[d['誰']]['原形'], F(幾[0]) if 幾 else F(1))
    有幾 = lambda x: [n['值'] for n in 料.數.get(x, []) if n['怎麼跟'] in ('幾個', '其中') and n['值'].isdigit()]
    for x in 主:
        if 料.卡.get(x, {}).get('是代') and 有幾(x):
            raise 不乘('them 是什麼，問句沒寫')
        if x in 料.卡 and 有幾(x):
            另.append((料.卡[x]['原形'], F(有幾(x)[0]), ' '.join((m['修'].lower() for m in 料.修.get(x, [])))))
    if 動['原形'] == 'be' and (主 in ([], ['空'], [號]) or 另):
        return (料.卡[號]['原形'], 時, '', '', 'be', '', 另)
    if 主 == ['空'] and (not 動['原字'].isascii()):
        return (料.卡[號]['原形'], 時, '', '', 'be' if 料.類.get(動['號']) == '有' else 動['原形'], 料.類.get(動['號'], ''), 另)
    if len(主) != 1 or 主[0] not in 料.卡:
        raise 不乘('問句不知道是誰')
    一個的 = 料.卡[主[0]]['原形'] if 料.卡[主[0]].get('單複') == '單' and (not _是名字(主[0], 料.卡[主[0]])) or any((n['值'] == 'each' for n in 料.數.get(主[0], []))) else ''
    if 料.卡[主[0]].get('是代') and 料.字(主[0]).lower() in ('it', 'he', 'she'):
        一個的 = 'it' if 料.字(主[0]).lower() == 'it' else 'he'
    return (料.卡[號]['原形'], 時, 一個的, 主[0], 動['原形'], 料.類.get(動['號'], ''), 另)

def _一個人(料們) -> None:
    人 = {x['原形'] for 料 in 料們 for x in 料.全部('詞') if (x['原字'][:1].isupper() or (x['型別'] == '人' and (not x['原字'].isascii()))) and (not x['屬於'])}
    if len(人) > 1:
        raise 不乘('不只一個人')

def 切成(題: str) -> tuple:
    import 基本
    import 接基本行
    import 題文正規
    from . import 中文補格
    if 接基本行.中文題(題):
        前們, 問, _ = 接基本行.中文切題(題)
        句 = [*前們, 問]
        return (句, 中文補格.補([list(接基本行.基本行(x)) for x in 句]))
    句 = 題文正規.切句(題)
    return (句, [基本.讀(x) for x in 句])

def 答(題: str) -> tuple:
    from . import 傳行
    句, 底 = 切成(題)
    try:
        if len(句) < 2 or __import__('問句還原').問沒說過的重(句[-1], ' '.join(句[:-1])):
            raise 不乘('只有一句，或問的那種東西沒提過')
        from . import 沿邊放
        if any(((沿 := 沿邊放.看(list(x))) and 沿[3] for x in 底[:-1])):
            raise 不乘('角上那個兩邊都算到，不能每邊幾個乘幾邊')
        問料 = 查行(底[-1])
        物, 時, 一個的, 主, 動, 類, 另 = _問(問料)
        _一個人([查行(x) for x in 底])
        b = 傳行.傳(句[:-1], 基本們=底[:-1])
        t = _題(底[:-1], b.行)
        if any((n['值'].lower() in 用處的字('沒有') and n['原字'].lower() != 'any' and any((r['誰'] == n['跟'] and r['角色'] == '主' for r in 料.全部('角'))) for 料 in t.料 for n in 料.全部('數'))):
            raise 不乘('說的是沒有人做')
        t.量們 += [數(n, v, '', f'問句 {n}', 樣) for n, v, 樣 in 另]
        值, 頭 = t.算(物, 時, 一個的)
        if 頭.行.startswith('每份'):
            號, _, 句號 = 語.取欄([頭.行], '每份')[0]['物號'].partition('@')
            要用 = any((_要的(t.料[int(句號) - 1], d['號']) for d in t.料[int(句號) - 1].全部('角') if d['誰'] == 號 and d['角色'] == '受'))
            if 要用 and 類 == '有' and (not _要的(問料, 問料.動們[0]['號'])):
                raise 不乘(f'說的是要用幾個 {物}，問的是有幾個')
        if 頭.行.startswith('筆') and 動 != 頭.動:
            raise 不乘(f'說的是 {頭.動}，問的是 {動}')
        值 = _還差(t, 問料, 物, 值)
        做過 = {r.動 for r in t.率們 if r.行 in t.用}
        if 動 not in (頭.動, 'be', 'have', 'do') and (not 類 or 類 != 頭.類) and (not (頭.動 in ('', 'be', 'have', 'hold', 'contain') and 動 in 做過)):
            raise 不乘(f'說的是 {頭.動}，問的是 {動}')
        if any((f'問句 {n}' not in t.用 for n, _, _ in 另)):
            raise 不乘('問句的數沒用到')
        主名 = '' if not 主 or _是名字(主, 問料.卡[主]) else 問料.卡[主]['原形']
        if 主名 and 主名 not in {r.主 for r in t.率們} | {n for r in t.率們 for n, _ in r.每}:
            raise 不乘(f'問的是 {主名}')
        接了 = {句號 for _, 句號, 行 in b.行 if 行 in t.用} | {int(x.split('@')[1]) for 行 in t.用 for x in 行.split('｜') if '@' in x and x.split('@')[1].isdigit()}
        from .一趟 import 是停
        for i, 料 in enumerate(t.料, 1):
            if i not in 接了 and (料.全部('數') or any((料.型別(x) == '時間' for x in 料.卡))):
                raise 不乘(f'第 {i} 句有數或時間，沒用到')
            if i not in 接了 and any((是停(v['原形'].lower(), 'v') for v in 料.動們)):
                raise 不乘(f'第 {i} 句有停下來，沒用到')
            每的 = {(d['號'], d['誰']) for d in 料.全部('角') if d['角色'] in ('每', '久')}
            if i in 接了 and (每的 or _問別天(題.rstrip().rsplit('. ', 1)[-1])) and any((d['角色'] in ('時', '處') and 料.型別(d['誰']) == '時間' and (料.卡[d['誰']]['原形'] != 'time') and ((d['號'], d['誰']) not in 每的) for d in 料.全部('角'))):
                raise 不乘(f'第 {i} 句只說了某幾天')
            if i in 接了 and 料.全部('沒讀'):
                raise 不乘(f'第 {i} 句有字沒讀到')
            if any((n['怎麼跟'] == '其中' and n['值'] == 'each' and (料.卡.get(n['跟'], {}).get('單複') == '多') and any((d['原形'] == 料.卡[n['跟']]['原形'] and any((m['值'] == '1' for m in 料3.數.get(d['號'], []))) for 料3 in t.料[:i - 1] for d in 料3.全部('詞'))) for n in 料.全部('數'))):
                raise 不乘('前面只說了其中一個，一共幾個沒說')
            用字, 沒記號 = ('｜'.join(t.用), {x for 行 in t.用 if '@' not in 行 for x in 行.split('｜')})
            if i in 接了 and (漏 := [n['原字'] for n in 料.全部('數') if n['原字'][:1].isdigit() and n['值'][:1].isdigit() and (f"{n['跟']}@{i}" not in 用字) and (n['值'] not in 沒記號) and (not (時 and 料.卡.get(n['跟'], {}).get('原形') == 時[0]))]):
                raise 不乘(f'{漏[0]} 沒用到')
            if i in 接了 and len(料.動們) > 1 and any((料.誰(v['號'], '時') and f"｜{v['號']}｜" not in 用字 for v in 料.動們)):
                raise 不乘(f'第 {i} 句還說了別的時候的事')
    except 不乘 as e:
        return (None, str(e), [])
    if len(t.用) < 2 and 值 == 頭.值:
        return (None, '不用乘', [])
    問的數 = [x for x in 底[-1] if 語.種類(x) == '數' and 語.取欄([x], '數')[0]['值'][:1].isdigit()]
    return (str(值), '', [x for x in t.用 if not x.startswith('問句 ')] + [r.行 for r in t.率們 if 時 and r.物 == 時[0] and (r.行 not in t.用)] + 問的數)
