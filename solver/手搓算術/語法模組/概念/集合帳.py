# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction
import 字義
import 螺旋語 as 語
from 基本.查 import 字的用處, 用處的字, 查行
import 數詞
import 弄完的樣子
import 是誰的
import 移轉字
import 移轉部件
from 事實種類 import 題目沒說
from . import 有一群, 跟前面
from 常識 import 集合
from .類別卡 import _不同時, _人的通稱, _是人字, _硬幣, 不懂, 卡, 卡本, 是一種, 是人名, 是另一種
_那裡有 = '那裡有'
_剩 = 用處的字('其餘')
_先後的字 = {'then', 'now', 'later', 'next', 'first', 'finally', 'afterwards', 'still', 'also', 'currently', '然後', '後來', '現在', '接著', '最後', '又'}
_認得的角 = ('主', '受', '到', '從', '處', '內', '共', '剩', '時', '屬')
_比的字 = {'than', 'back', 'return', 'returns', 'returned', 'twice', 'thrice', 'times', 'half', 'double', 'triple', 'earlier', 'before', 'previously', 'ones'}
_別種 = {'keep', 'die', 'remain', 'own'}
_不一定少 = {'water', 'donate', 'plant', 'wash', 'clean', 'paint', 'count', 'feed', 'break'}
_會拿的 = ('人', '動物')
_放進的字 = {'進', '上', '進去', '上去', '入'}
_起初的字 = {'原本', '本來', '原來', '原先', '起初', '一開始', 'originally', 'initially'}
_離開的字 = {'home', 'away', 'out', 'off', 'outside', '走', '出去', '回家'}
_進來的字 = {'in', 'on', 'inside', 'aboard', 'over', '進來', '進去'}

def _煮了(動: str) -> bool:
    from 詞網帳 import wn
    return any((h.name().startswith(('cook.v', 'change_state.v')) for s in wn.synsets(動, 'v')[:3] for p in s.hypernym_paths() for h in p))

def _裝起來(動: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() == 'encase.v.01' for s in wn.synsets(動, 'v')[:2] for p in s.hypernym_paths() for h in p))

def _樣字們(字: str) -> list:
    from 常識.集合 import 說樣子
    return [字] if 說樣子(字) else []

def 還是那個樣(r, v) -> bool:
    return r['角色'] == '變成' and v is not None and (r['誰'] == v['原字'].lower())

def 被動的樣(料, v) -> bool:
    from 常識.集合 import 說樣子
    們 = [r for r in 料.角.get(v['號'], []) if not 還是那個樣(r, v)]
    return 說樣子(v['原字']) and {r['角色'] for r in 們} == {'主', '受'} and all((r['誰'] == '空' for r in 們 if r['角色'] == '主')) and (len(料.誰(v['號'], '受')) == 1)

def _只是看(動: str) -> bool:
    from 移轉部件 import 基本義
    return bool(動) and 動.isascii() and (基本義(動) in ('verb.perception', 'verb.emotion') or 動 == 'count')

def _哪時(料, a) -> list:
    from 讀者寫行 import 字表
    return [({料.字(r['誰']).lower(), *(m['修'].lower() for m in 料.修.get(r['誰'], []))}, r['依據'].lower() if {'往前', '往後'} & {*字的用處(r['依據'].lower())} or r['依據'].lower() in 字表()['那天前後'] else '') for r in 料.角.get(a, []) if r['角色'] == '時']

def 自己的字() -> frozenset:
    return 用處的字('自己') | {'own'}

def _只是發現(動, 料, 物) -> bool:
    import 是誰的
    from 讀者寫行 import 字表
    return 動 in 字表()['發現的動作'] and any((是誰的._是壞的(f"{m['修'].lower()} {料.字(物)}") for m in 料.修.get(物, [])))

class 記:

    def __init__(self, 基本們: list, 桌, 只記做過=False):
        self.換過樣 = set()
        import 集合表
        self.本, self.表, self.節 = (卡本(), 集合表.表(), {})
        跟 = 跟前面.讀(基本們)
        再說 = 跟前面.整句再說(基本們, 跟) | 跟前面.先說的一共(基本們, 跟)
        基本們 = 跟前面.只留新的(基本們, 跟)
        self.裡面的 = {小: d['數位'] for d in 語.取欄(跟, '跟前面') if d['關係'] in ('全部', '包著') for 小 in d['前面'].split()}
        self.平分過 = False
        self.用過: set = set()
        self.扣的: list = []
        self.另說: dict = {}
        self.做過: list = []
        self.只看過 = []
        self.做的數: dict = {}
        self.到那時 = set()
        self.說現在 = False
        self.說過時: list = []
        self.那裡的人: list = []
        self.接著放了: set = set()
        self.想過, self.只是想 = (False, set())
        self.其中的: set = set()
        self.分過種: list = []
        self.分過: list = []
        self.搬的卡: dict = {}
        self.取過: list = []
        self.搬過: set = set()
        self.用了: set = set()
        self.每們 = {k: [d for 誰, j, r in 桌.行 for d in 語.取欄([r], '每份') if d['底號'].endswith(f'@{k}')] for k in range(1, len(基本們) + 1)}
        self.進出 = {k: [d for 誰, j, r in 桌.行 if j == k for d in 語.取欄([r], '進出')] for k in range(1, len(基本們) + 1)}
        叫 = {(k, d['號']): d['原形'] for k, 行們 in enumerate(基本們, 1) for d in 語.取欄(行們, '詞')}
        self.進出 = 移轉部件.買進來的(self.進出, lambda k, 號: 叫.get((k, 號), 號))
        self._先說一共([查行(行們) for 行們 in 基本們])
        for k, 行們 in enumerate(基本們, 1):
            if k in 再說:
                self.用了 |= {(k, n['位']) for n in 語.取欄(行們, '數')}
                continue
            (self._只記做過 if 只記做過 else self._一句)(查行(行們), k)

    @staticmethod
    def _先說一共(料們: list):
        合 = []
        for 料 in 料們:
            for v in 料.全部('動'):
                主, 受 = (料.誰(v['號'], '主'), [h for 角 in ('受', '量') for h in 料.誰(v['號'], 角) if h in 料.卡])
                名, 物 = ({料.字(h) for h in 主 if h in 料.卡}, {料.卡[h].get('原形', '') for h in 受})
                if any((動 == v['原形'] and 物 & 物們 and 名 and (名 < 們) for 動, 物們, 們 in 合)) and (not 料.誰(v['號'], '時')) and (not any(('又一份' in 料.用處(h) for h in 受))):
                    raise 不懂('前面說了那幾個人一共多少，這裡又說其中一個，是裡面的還是另外的，看不出來')
                if len(名) > 1 and 受 and (not 料.誰(v['號'], '時')):
                    合.append((v['原形'], 物, 名))

    def _只記做過(self, 料: 查行, k: int):
        if any((n['值'].isdigit() and n['原字'].lower() in 數詞.倍數詞 for n in 料.全部('數'))):
            raise 不懂('是前面那堆的幾倍，不是這裡的事')
        if 料.全部('沒讀') or not 料.動們 or self.每們[k] or any((v['情形'] != '發生' for v in 料.動們)) or 料.有字 & (_比的字 | {'more', 'fewer', 'less', 'than', 'each', 'every', 'not'}):
            raise 不懂('不只是誰做了幾個')
        受們 = {h for v in 料.動們 for h in 料.誰(v['號'], '受')}
        for v in 料.動們:
            if {r['角色'] for r in 料.角.get(v['號'], [])} - {'主', '受', '時', '處', '共'}:
                raise 不懂('不只是誰做了幾個')
            for h in 料.誰(v['號'], '主'):
                self._認(料, k, h) if h != '空' else None
            self.做過.append((k, 料, v))
        for n in 料.全部('數'):
            if n['原字'].lower() in ('a', 'an', 'the'):
                continue
            if n['跟'] not in 受們 or not n['值'].isdigit() or n['怎麼跟'] != '幾個':
                raise 不懂(f"{n['原字']} 不是做了幾個")
            self.用了.add((k, n['位']))

    def _一句(self, 料: 查行, k: int):
        self.只是想 = set()
        幾成們 = [n for n in 料.全部('數') if n['乘'] and n['怎麼跟'] != '倍' or '/' in n['值']]
        取得了 = len(幾成們) == 1 and 幾成們[0]['怎麼跟'] == '其中' and (len(料.動們) == 1) and (幾成們[0]['跟'] in 料.誰(料.動們[0]['號'], '受')) and (料.類.get(料.動們[0]['號']) in ('移動', '放', '拿到', '交出去', '用掉', '用錢換出去'))
        是樣的 = {h for v in 料.動們 if 料.類.get(v['號']) == '是' and {r['角色'] for r in 料.角.get(v['號'], [])} == {'主', '樣'} for h in 料.誰(v['號'], '主')}
        說幾成 = bool(幾成們) and all((n['怎麼跟'] == '其中' and n['乘'] and (n['跟'] in 是樣的) for n in 幾成們))
        if 幾成們 and (not 取得了) and (not 說幾成) or any((n['怎麼跟'] in ('倍', '除了') or (n['值'].isdigit() and n['原字'].lower() in 數詞.倍數詞) for n in 料.全部('數'))):
            raise 不懂('有幾分之幾、幾倍或除了，不是這裡的事')
        每 = self.每們[k] = [d for d in self.每們[k] if not (d['怎麼'] == '沒說' and (not d['值']) and self._先放著(k, d)) and (not (d['怎麼'] == '分成' and any((n['值'] == '1' for n in 料.數.get(d['底號'].split('@')[0], [])))))]
        代受 = [h for v in 料.動們 for h in 料.誰(v['號'], '受') if 料.是代(h)]
        if len(代受) == 1:
            每 = self.每們[k] = [d if d['物號'].endswith(f'@{k}') else {**d, '物號': f'{代受[0]}@{k}'} for d in 每]
        能裝 = {v['號'] for v in 料.動們 if v['情形'] == '能' and (料.類.get(v['號']) == '有' or (料.類.get(v['號']) in ('放', '移動') and any((料.型別(h) in ('車', '地方', '容器', '家具') for h in 料.誰(v['號'], '主')))))}
        if 能裝 and len(料.動們) == 1:
            self.用了 |= {(k, n['位']) for n in 料.全部('數')}
            return
        只說樣 = {a for a, 們 in 料.角.items() if {r['角色'] for r in 們} == {'主', '樣'}}
        裝的 = self._一起裝的(料)
        if (生 := next((r['角色'] for r in 料.全部('角') if r['誰'] not in 裝的 and r['角色'] not in _認得的角 + (('帶', '每') if 每 else ()) and (r['號'] not in 只說樣) and (not any((r['角色'] == '變成' and w['號'] == r['號'] and (w['原形'] == r['誰']) for w in 料.動們))) and (not 還是那個樣(r, next((v for v in 料.動們 if v['號'] == r['號']), None)))), '')):
            raise 不懂(f'有「{生}」，這裡不會')
        if (多 := [m['修'] for h in 料.修 for m in 料.修[h] if m['修'].lower() in ('less', 'fewer')]):
            raise 不懂(f'有 {多[0]}，歸比較')
        字們 = 料.有字 | {d['原字'].lower() for 種 in ('詞', '數') for d in 料.全部(種)}
        if 字們 & _比的字 - ({'half'} if 取得了 or 說幾成 else set()) or (not 每 and any((u['哪種'] == '每一個' for u in 料.全部('用處')))):
            raise 不懂('有比較、倒回來或每一個，不是這裡的事')
        if (度 := [料.字(h) for h in 料.卡 if (料.型別(h) == '錢' or (料.型別(h) == '度量' and 料.數.get(h))) and (not _硬幣(料.卡[h]['原形'])) and (not 料.全部('提到', 號=h, 怎麼='前面的'))]):
            raise 不懂(f'{度[0]} 是單位，不是幾個')
        if not 每 and any((r['角色'] in ('內', '處') and r['號'] in 料.卡 for r in 料.全部('角') if r['依據'] == 'of' and (not any((u['哪種'] == '其餘' for u in 料.全部('用處', 號=r['號'])))))):
            raise 不懂('裝在裡面的幾個沒說')
        if (粗 := next((x for n in 料.全部('數') if n['值'].isdigit() and (x := 有一群.不剛好(料, n))), '')):
            raise 不懂(f'{粗}，不是剛好這麼多')
        if 料.全部('沒讀'):
            raise 不懂('有字沒讀到')
        from .整題零件 import 沒人用的字
        if (沒 := 沒人用的字(料.行們)):
            raise 不懂(f'{沒[0]} 是幾個，沒說')
        if not 料.動們:
            raise 不懂('這句沒讀到動作')
        if len(料.動們) == 1 and any((料.字(h).lower() in 字義._單['沒有人'] for h in 料.誰(料.動們[0]['號'], '主'))) and (not any((n['值'].isdigit() for n in 料.全部('數')))) and (len([h for h in 料.卡 if not h.startswith('字')]) == 1):
            return
        for v in 料.動們:
            if v['時態'] == '更早' and any((r['角色'] == '時' and r['依據'].lower() == 'by' for r in 料.角.get(v['號'], []))):
                if v['原形'] in self.到那時:
                    raise 不懂(f"到那時候一共 {v['原字']} 幾個，前面說過的算在裡面")
                self.到那時.add(v['原形'])
            if any((r['角色'] == '共' for r in 料.角.get(v['號'], []))) and any((r['寫的'] == '借主語' for r in 料.角[v['號']])):
                raise 不懂(f"{v['原字']} 後面說的是加起來到多少，不是又一次")
        for h in 料.卡:
            if 是人名(料, h):
                self.本.認(料, k, h)
        for v in sorted(料.動們, key=lambda v: (int(v['位'] or 0), v['號'])):
            物們 = {d['物號'].split('@')[0] for d in 每}
            if not 每 or [h for h in 料.誰(v['號'], '受') if h not in 物們 and h not in 料.誰(v['號'], '主')]:
                self._一件事(料, k, v)
        if 每:
            self._每份(料, k, 每)
        if any((料.字(h).lower() == 'dozen' for h in 料.卡)):
            raise 不懂('dozen 是 12 個，這裡沒換')
        if (沒 := [d['原字'] for h, d in 料.卡.items() if not h.startswith('字') and (not 料.是代(h)) and (料.型別(h) != '時間') and ((k, h) not in self.本.說到) and ((k, h) not in self.搬過) and (not any((m['修'].lower() == d['原字'].lower() for 們 in 料.修.values() for m in 們)))]):
            raise 不懂(f'{沒[0]} 在這句做什麼，沒讀到')
        self._泛指(k)
        if self.本.卡們 and (早 := next((料.字(t) for v in 料.動們 if v['情形'] == '發生' or v['情形'] == '沒說' for t in 料.誰(v['號'], '時') if '往前' in 字的用處(料.字(t).lower())), '')):
            raise 不懂(f'{早} 是更早的事，先後不會排')
        if (沒說 := next((n['原字'] for v in 料.動們 for h in 料.誰(v['號'], '受') for n in 料.數.get(h, []) if n['值'] in ('some', 'several', 'few', 'many') and v['原形'] not in ('be', 'have', '有')), '')):
            raise 不懂(f'{沒說} 是幾個，沒說')
        for n in 料.全部('數'):
            if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an', 'the', 'one', 'each', 'every') and ((k, n['位']) not in self.用了):
                raise 不懂(f"{n['原字']} 沒有用到")

    @staticmethod
    def _像泛指(料, k, h, c):
        c.泛 = c.泛 or (c.句 == k and c.單 and (c.型 not in _會拿的 + ('地方', '一群人')) and any((n['原字'].lower() in ('a', 'an') for n in 料.數.get(h, []))))

    def _泛指(self, k):
        for c in [c for c in self.本.卡們 if c.句 == k and (not c.人名) and (not c.是其中) and (not (c.在 and c.在.是其中)) and ('other' not in c.樣) and (c.型 != '人') and (not c.走了)]:
            同 = [x for x in self.本.卡們 if x is not c and (not x.是其中) and (x.原 == c.原) and (x.句 != k) and (c.單 != x.單) and (c.樣 == x.樣) and (not x.走了) and (x.泛 or c.泛 or (not c.搬的))]
            for x in 同:
                樣品, 群 = (c, x) if c.泛 else (x, c)
                裝 = self._裡面(樣品)
                動過 = any((y in 候 or y is 走 for 候, _, 走 in self.扣的 for y in [樣品, 群, *裝]))
                if len(同) > 1 or not 樣品.泛 or 樣品.在 is not None or 群.單 or (not 裝) or 動過 or self._裡面(群) or any((y.數 is None and y.每 is None or y.在 is not 樣品 or y.待過 for y in 裝)):
                    raise 不懂(f'{c.原} 說的是每一個，還是另外一個，看不出來')
                for y in 裝:
                    y.數, y.每, y.在, y.單 = (None, y.每 if y.每 is not None else y.數, 群, False)
                self.本.卡們.remove(樣品)
                群.說了有幾個 = True
                for 鍵, 們 in self.本.說到.items():
                    self.本.說到[鍵] = [群 if y is 樣品 else y for y in 們]
                break

    def _認(self, 料, k, h) -> list:
        們 = self.本.認(料, k, h)
        for n in 料.數.get(h, []):
            self.用了.add((k, n['位']))
        return 們

    def _一個(self, 料, k, h) -> 卡:
        們 = self._認(料, k, h)
        if len(們) != 1:
            raise 不懂(f'{料.字(h)} 不只一個，是哪一個沒說')
        return 們[0]

    @staticmethod
    def _一起裝的(料) -> list:
        帶 = [r for r in 料.全部('角') if r['角色'] == '帶']
        if len(帶) != 1 or not any((r['角色'] == '共' for r in 料.全部('角'))) or (not any((n['值'].isdigit() and int(n['值']) > 1 for n in 料.數.get(帶[0]['號'], [])))):
            return []
        return [帶[0]['誰']]

    def _說他是其中一個(self, 料, k, a) -> bool:
        主們, 樣們 = (料.誰(a, '主'), 料.誰(a, '樣'))
        其中 = [n for h in 樣們 if h in 料.卡 for n in 料.數.get(h, []) if n['怎麼跟'] == '其中' and n['值'] == '1']
        if len(主們) != 1 or len(樣們) != 1 or len(其中) != 1 or (not 是人名(料, 主們[0])):
            return False
        幾 = [n for n in 料.數[樣們[0]] if n is not 其中[0]]
        if len(幾) == 1 and 幾[0]['怎麼跟'] == '幾個' and 幾[0]['值'].isdigit() and (int(幾[0]['值']) > 1) and (not any((c.原 == self.本.原名(料, 樣們[0]) for c in self.本.卡們))):
            群 = self.本.新(料, k, 樣們[0], int(幾[0]['值']))
            他 = self._一個(料, k, 主們[0])
            他.在 = 他.是其中 = 群
            他.說了有幾個 = True
            self.本.說到[k, 樣們[0]] = [群]
            self.用了 |= {(k, n['位']) for n in 料.數[樣們[0]]}
            return True
        if 幾:
            return False
        群 = [c for c in self.本.卡們 if c.句 < k and (not c.走了) and (not c.是其中) and (not c.人名) and (c.原 == self.本.原名(料, 樣們[0])) and ((c.數 or 0) > 1)]
        if len(群) != 1 or not any((c.在 is 群[0] and c.每 is None for c in self.本.卡們)):
            return False
        他 = self._一個(料, k, 主們[0])
        if 他.在 is not None or self._裡面(他):
            raise 不懂(f'{他.原} 的算不算在一共裡，沒說')
        他.在 = 他.是其中 = 群[0]
        self.本.說到[k, 樣們[0]] = 群
        self.用了.add((k, 其中[0]['位']))
        return True

    def _認得的那個(self, 料, k, h) -> bool:
        return self.本.一起有的那群(料, k, h) is not None or any((c.是其中 for c in self.本.說到.get((k, h), [])))

    def _其中一個(self, 料, k, h) -> 卡:
        if h in 料.卡 and self._認得的那個(料, k, h):
            return self._一個(料, k, h)
        if h in 料.卡 and (not 料.是代(h)) and (not h.startswith('字')) and (料.型別(h) != '人'):
            數, 行 = self.本.幾個(料, h)
            群 = [c for c in self.本.卡們 if c.句 < k and (not c.走了) and (c.原 == self.本.原名(料, h)) and (self.本.樣子(料, h) <= c.樣) and ((c.數 or 0) > 1)]
            if 行 and 數 and 群 and (料.卡[h]['單複'] == '單') and (not self.本.樣子(料, h)):
                if len(群) != 1 or 數 != 1:
                    raise 不懂(f'是哪一個 {料.字(h)}，看不出來')
                self.用了.add((k, 行['位']))
                self.本.說到[k, h] = [self.拆(料, k, 群[0], 1)]
        return self._一個(料, k, h)

    def _一件事(self, 料: 查行, k: int, v: dict):
        a, 類 = (v['號'], 料.類.get(v['號'], ''))
        if v['原形'] in _別種:
            raise 不懂(f"{v['原字']} 以後算不算在裡面，看不出來")
        if v['原形'] == 'be' and self._說他是其中一個(料, k, a):
            return None
        if v['原形'] in ('include', 'count') and v['情形'] == '沒做' and ('not' in 料.有字):
            return self._不包含(料, k, 料.誰(a, '受'), v)
        路過 = 類 == '移動' and v['情形'] == '發生' and (any((r['角色'] == '處' and '經過' in 字的用處(r['依據'].lower()) for r in 料.角.get(a, []))) or any(('經過' in 字的用處(d['介'].lower()) for d in 料.全部('附', 號=a))))
        if (路過 or (v['情形'] == '沒做' and 類 in ('移動', '放', '拿到', '交出去', '用掉', '用錢換出去', '用錢換進來'))) and (not any((n['怎麼跟'] == '其中' for h in 料.誰(a, '受') + 料.誰(a, '主') for n in 料.數.get(h, [])))):
            for r in [*料.角.get(a, []), *(料.全部('附', 號=a) if 路過 else ())]:
                if r['誰'] in 料.卡 and (not 料.是代(r['誰'])):
                    self.搬過.add((k, r['誰']))
                    self.用了 |= {(k, n['位']) for n in 料.數.get(r['誰'], [])}
            return None
        if a in self.只是想:
            return None
        from 讀者寫行 import 字表
        if v['情形'] == '發生' and (not self.每們[k]) and (v['原形'] in 字表()['想做還沒做的動作']) and (想的 := [w for w in 料.動們 if w['情形'] in ('打算', '不知道') and any((r['寫的'] == '借主語' for r in 料.角.get(w['號'], [])))]) and (len(料.動們) == 1 + len(想的)):
            for w in 想的:
                self.只是想.add(w['號'])
                for r in 料.角.get(w['號'], []):
                    if r['誰'] in 料.卡 and (not 料.是代(r['誰'])):
                        self.搬過.add((k, r['誰']))
                        self.用了 |= {(k, n['位']) for n in 料.數.get(r['誰'], [])}
            self.想過 = True
            return None
        if v['情形'] != '發生':
            raise 不懂(f"{v['原字']} 沒發生或不一定發生")
        if 類 == '是' and {r['角色'] for r in 料.角.get(a, [])} == {'主', '樣'} and (len(料.誰(a, '主')) == 1):
            return self._是什麼樣(料, k, a, 料.誰(a, '主')[0])
        if 被動的樣(料, v):
            受 = 料.誰(a, '受')[0]
            if any((n['怎麼跟'] == '其中' for n in 料.數.get(受, []))):
                return self._是什麼樣(料, k, a, 受, [v['原字'].lower()])
        if v['原形'] in ('include', '包含', '包括'):
            return self._包含(料, k, 料.誰(a, '主'), 料.誰(a, '受'))
        物們 = {d['物號'].split('@')[0] for d in self.每們[k]}
        主們, 受們 = ([h for h in 料.誰(a, '主') if h != '空'], [h for h in 料.誰(a, '受') if h not in 物們])
        self.做過.append((k, 料, v))
        if (k, a) in self.接著放了:
            return None
        for h in 主們:
            if 料.是代(h):
                try:
                    self.本.認(料, k, h)
                except 不懂:
                    pass
        if 類 == '有' and len(主們) == len(受們) == 1:
            被 = [w for w in 料.動們 if w['號'] != a and 料.類.get(w['號']) in ('用掉', '交出去', '用錢換出去') and (料.誰(w['號'], '受') == 受們) and any((r['角色'] == '主' and r['誰'] == '空' for r in 料.角.get(w['號'], [])))]
            if 被 and (數 := self.本.幾個(料, 受們[0])[0]):
                self.接著放了.add((k, 被[0]['號']))
                for h in 料.誰(被[0]['號'], '時'):
                    self._照先後(料, k, 被[0]['號'], h)
                return self._搬(料, k, {'來': 主們[0], '去': '外', '物': 受們[0], '值': str(數), '動號': 被[0]['號'], '動': 被[0]['原形']})
        if len(受們) == 1 and 受們[0] in 料.卡 and (not 料.誰(a, '到')) and (新樣 := self._弄成什麼樣(料, 受們[0], v['原形'])):
            self._換樣子(料, k, 主們, 受們[0], 新樣)
            for c in self.本.說到[k, 受們[0]]:
                c.樣 = frozenset((m for m in c.樣 if m == 新樣 or not 弄完的樣子.變不是(m, v['原形'])))
            self.換過樣.add((k, v['號']))
            return None
        染 = [m['修'].lower() for m in 料.修.get(a, [])]
        if len(受們) == 1 and len(染) == 1 and (受們[0] in 料.卡) and any((染[0] in c.樣 or any((_不同時(染[0], m) for m in c.樣)) for c in self.本.卡們)) and (not 料.誰(a, '到')):
            return self._換樣子(料, k, 主們, 受們[0], 染[0])
        if v['原形'] in 數詞.倍數詞 and len(主們) == len(受們) == 1:
            return self._變幾倍(料, k, v, 主們[0], 受們[0], 數詞.倍數詞[v['原形']])
        if len(受們) == 1 and 受們[0] in 料.卡 and (not 料.誰(a, '到')) and (移轉部件.給了誰(料.行們, a) == 受們[0] or (料.是代(受們[0]) and v['原形'] in 移轉部件.字['受詞是收的人'] and any((n['怎麼跟'] == '其中' for n in 料.數.get(受們[0], []))) and (self._哪一堆(料, k, 受們[0]).型 in _會拿的)) or (類 in ('做', '放') and (not {r['角色'] for r in 料.角.get(a, [])} - {'主', '受', '時'}) and (not _煮了(v['原形'])) and (not _裝起來(v['原形'])) and (not {m['修'].lower() for m in 料.修.get(a, [])} & _離開的字) and (料.是代(受們[0]) or (類 == '做' and 料.型別(受們[0]) != '容器') or any((c.句 < k and self.本.算(c, self.本.原名(料, 受們[0])) for c in self.本.卡們))) and (not any((料.數是(n, '全部') for n in 料.數.get(受們[0], [])))) and (not self._方向(料, v, 類)) and (not any(('看情況' in d['依據'] for d in 料.全部('類') if d['號'] == a))) and 是誰的.只是弄一弄(v['原形'], 料.字(受們[0])))):
            for h in 主們:
                self._認(料, k, h)
            if len({r['號'] for r in 料.全部('角', 誰=受們[0]) if r['號'] in 料.類}) > 1:
                return None
            self._記只看過(料, 受們)
            self.搬過.add((k, 受們[0]))
            self.用了 |= {(k, n['位']) for n in 料.數.get(受們[0], [])}
            return None
        if len(受們) == 1 and (餘 := self._其餘的(料, k, v, 類, 主們, 受們[0])):
            return self._搬(料, k, 餘)
        for h in 主們 + 受們:
            if 類 not in ('有', '是') and (k, h) not in self.本.說到 and (not self._認得的那個(料, k, h)) and (數行 := [n for n in 料.數.get(h, []) if n['怎麼跟'] == '其中' and n['值'].isdigit()]):
                if 料.全部('連', 對誰=h):
                    raise 不懂(f'{料.字(h)} 後面還說了是哪些，沒讀進去')
                群, n = (self._哪一堆(料, k, h), int(數行[0]['值']))
                if 群.數 is None or n > 群.數:
                    raise 不懂(f'{群.原} 沒有那麼多')
                if any((x['怎麼跟'] == '幾個' and x['值'].isdigit() and (int(x['值']) != 群.數) for x in 料.數.get(h, []))):
                    raise 不懂(f'{群.原} 有幾個，跟前面說的不一樣')
                新 = self.拆(料, k, 群, n)
                新.分出來的 = 新 is not 群
                self.本.說到[k, h] = [新]
                self.其中的.add((k, h))
                self.用了.add((k, 數行[0]['位']))
        if 受們 and all(((k, h) in self.搬的卡 for h in 受們)) and (類 in ('放', '移動', '交出去')):
            到 = 料.誰(a, '到') + self._事發地(料, k, a, 類)
            if len(到) != 1:
                raise 不懂(f"{v['原字']} 到哪裡，沒說")
            處 = self._一個(料, k, 到[0])
            for h in 受們:
                c = self.搬的卡[k, h]
                if 處 is c.在 or 處 in c.待過:
                    raise 不懂(f'{c.原} 放回原來的地方，還是另一個，沒說')
                c.待過 += [c.在] if c.在 is not None else []
                c.在, c.走了 = (處, False)
            return None
        if 料.誰(a, '剩') and 類 in ('有', '是') and (len(受們) == 1) and (受們[0] in 料.卡) and ((說 := self.本.幾個(料, 受們[0])[0]) is not None) and (前 := [c for c in self.本.卡們 if not c.走了 and c.型 != '人' and (self.本.算(c, self.本.原名(料, 受們[0])) is not False)]):
            if any((c.數 is None for c in 前)) or self._合(前) != 說:
                raise 不懂(f'說剩 {說} 個，跟前面算的不一樣')
            self.搬過 |= {(k, x) for x in [*受們, *料.誰(a, '主'), *料.誰(a, '處'), *料.誰(a, '內')]}
            self.用了 |= {(k, n['位']) for n in 料.數.get(受們[0], [])}
            return None
        self.說過時 += ['now'] if 類 in ('有', '是') and 料.有字 & {'now', 'currently'} and ('now' not in self.說過時) else []
        self.說現在 |= 類 in ('有', '是') and v['時態'] == '現在'
        for h in 料.誰(a, '時'):
            if 料.字(h) in _起初的字 and 類 in ('有', '是', '放') and (not self.扣的) and (not self.搬過):
                continue
            if 料.字(h).lower() not in _先後的字:
                self._照先後(料, k, a, h)
        那裡有 = any((r['依據'] == _那裡有 for r in 料.角.get(a, [])))
        做的 = 受們 if 那裡有 else 主們
        if len(做的) > 1 and all((料.型別(h) == '人' for h in 做的)):
            self.本.並排句 = self.本.並排句 | {k}
        if 那裡有 or (類 == '是' and (料.誰(a, '處') or 料.誰(a, '內'))):
            處 = 主們 if 那裡有 else 料.誰(a, '處') + 料.誰(a, '內')
            if 那裡有 and (裝的 := self._一起裝的(料)):
                self._擺(料, k, 裝的, self._一個(料, k, 受們[0]))
            return self._擺(料, k, 受們 if 那裡有 else 主們, self._一個(料, k, 處[0]) if len(處) == 1 else None if not 處 else self._不只(處))
        if 類 == '有':
            return self._有(料, k, a, 主們, 受們)
        if len(受們) == 1 and (份 := next((n for n in 料.數.get(受們[0], []) if n['乘'] and n['怎麼跟'] == '其中'), None)):
            return self._取幾成(料, k, v, 類, 主們, 受們[0], 份)
        if (k, a) in self.接著放了:
            return None
        if (筆 := [d for d in self.進出[k] if d['動號'] == a and d['值'].isdigit() and (not (v['原形'] in 字表()['還的動作'] and d['來'] == d['去'] == '沒寫'))]):
            if (去 := self._買了就放(料, k, a, 類, 主們, 受們)):
                筆 = [{**d, '去': 去} for d in 筆]
            裡 = [h for h in self._事發地(料, k, a, 類) if h in 料.卡]
            for d in 筆:
                if d['去'] == '沒寫' and (not 裡) and (類 == '放') and {m['修'] for m in 料.修.get(a, [])} & _放進的字 and ((那 := self._同一堆在哪(料, d['物'])) is not None):
                    d = {**d, '去': '那裡', '那裡': 那, '來': '外'}
                在裡 = [x for x in 料.誰(d['物'], '處') if x in 料.卡]
                if len(在裡) == 1 and 類 in ('用掉', '拿到', '交出去') and (d['來'] != 在裡[0]):
                    for h in 主們:
                        self._認(料, k, h)
                    d = {**d, '來': 在裡[0]}
                if d['去'] == '外' and d['來'] not in ('外', '沒寫'):
                    self.搬過 |= {(k, x) for x in 料.誰(a, '處') if x in 料.卡 and (not 料.數.get(x)) and (not any((c.原 == self.本.原名(料, x) for c in self.本.卡們)))}
                if '沒寫' in (d['來'], d['去']) and '車' in v['原形'] and (料.型別(裡[0] if 裡 else '') != '車') and (not any((c.型 == '車' for c in self.本.卡們))):
                    raise 不懂(f"{v['原字']} 是哪一輛，沒說")
                if d['去'] == '沒寫' and len(裡) == 1 and (裡[0] != d['來']):
                    d = {**d, '去': 裡[0]}
                self._搬(料, k, d)
            return None
        return self._走(料, k, v, 類, 主們, 受們)

    def _買了就放(self, 料, k, a, 類, 主們, 受們) -> str:
        號們 = [v['號'] for v in 料.動們]
        後 = next((v for v in 料.動們[號們.index(a) + 1:]), None)
        if 類 not in ('用錢換進來', '做出') or len(主們) != 1 or len(受們) != 1 or (後 is None) or (後['情形'] != '發生') or (料.類.get(後['號']) != '放'):
            return ''
        物, 到 = (料.誰(後['號'], '受'), 料.誰(後['號'], '到') + self._事發地(料, k, 後['號'], '放'))
        if len(物) != 1 or not 料.是代(物[0]) or 料.字(物[0]).lower() != 'them' or 料.數.get(物[0]) or (料.誰(後['號'], '主') != 主們) or (len(到) != 1) or {r['角色'] for r in 料.角[後['號']]} - {'主', '受', '到', '處'}:
            return ''
        人 = self._一個(料, k, 主們[0])
        if any((人 in self.外面(c) and (not c.走了) for c in self.本.卡們)):
            return ''
        self.接著放了.add((k, 後['號']))
        self.搬過.add((k, 物[0]))
        人.不好說 = True
        return 到[0]

    def _取幾成(self, 料, k, v, 類, 主們, 物, 份):
        a = v['號']
        代 = 料.是代(物)
        if not 代 and (料.卡[物]['單複'] != '多' or any((n['原字'].lower() in ('a', 'an') for n in 料.數.get(物, [])))):
            raise 不懂(f"{份['原字']} 是一個 {料.字(物)} 的，還是那一堆的，看不出來")
        們 = self._手上那些(料, k, 物) if 代 else []
        if 代 and (not 們 or len({c.原 for c in 們}) != 1):
            raise 不懂(f'{料.字(物)} 說的是哪些東西，看不出來')
        原, 樣 = (們[0].原, frozenset()) if 代 else (self.本.原名(料, 物), self.本.樣子(料, 物))
        剩的 = 樣 & {'remaining', 'rest', 'leftover'}
        樣 = 樣 - 剩的
        從, 到 = (料.誰(a, '從'), 料.誰(a, '到') + (self._事發地(料, k, a, 類) if 類 == '放' else []))
        源 = [self._一個(料, k, x) for x in (從 or [x for x in 主們 if 類 != '拿到'])[:1]]
        堆 = [c for c in self.本.卡們 if not c.走了 and self.本.算(c, 原, 樣) is not False]
        在源 = [c for c in 堆 if 源 and 源[0] in self.外面(c)]
        堆 = 在源 or 堆
        if not 堆 or not all((self.本.算(c, 原, 樣) for c in 堆)) or len({id(c.在) for c in 堆}) != 1 or (len(到) > 1) or (從 and (not 在源)):
            raise 不懂(f"{份['原字']} 是哪一堆 {原} 的，看不出來")
        if any((set(map(id, 候)) & set(map(id, 堆)) for 候 in self.取過)) and (not 剩的):
            raise 不懂(f"前面已經拿走幾分之幾，{份['原字']} 是原來的還是剩下的，沒說")
        self.取過.append(堆)
        有 = self._合(堆)
        n = self.表.數(self.表.取(self.表.新(堆[0].型, 有, [], f'句{k}', 原), 語.幾倍(份))) if 有 is not None else None
        if n is None or Fraction(n).denominator != 1:
            raise 不懂(f"{原} 的 {份['原字']} 不是整數，或原來有幾個沒說")
        for h in 主們 + 從:
            self._認(料, k, h)
        self.用了.add((k, 份['位']))
        去 = 到[0] if 到 else 主們[0] if 類 == '拿到' and 主們 else '外'
        self._搬(料, k, {'來': '那裡' if 堆[0].在 is not None else '沒寫', '去': 去, '物': 物, '值': str(int(n)), '動號': a, '動': v['原形'], '那裡': 堆[0].在, '取的': (原, 樣), '照': 們[0] if 代 else None})

    def _事發地(self, 料, k, a, 類) -> list:
        處 = 料.誰(a, '處') + 料.誰(a, '內')
        跟 = {m['修'].lower() for m in 料.修.get(a, [])} | (料.有字 if len(料.動們) == 1 else set())
        景 = [r['誰'] for r in 料.角.get(a, []) if r['角色'] == '處' and r['依據'] == 'at'] if 類 == '移動' and 跟 & (_離開的字 | _進來的字) else []
        for h in 景:
            if h in 料.卡 and (not any((c.句 < k and c.原 == self.本.原名(料, h) for c in self.本.卡們))):
                self.搬過.add((k, h))
        return [h for h in 處 if h not in 景 or (k, h) not in self.搬過]

    def _方向(self, 料, v, 類) -> str:
        import 集合表
        跟 = {m['修'].lower() for m in 料.修.get(v['號'], [])} | (料.有字 if len(料.動們) == 1 else set())
        for 詞 in [f"{v['原形']} {x}" for x in sorted(跟 & {'up', 'out', 'in', 'on', 'off'})] + [v['原形']]:
            if (操 := (集合表.運算詞(詞) or {}).get('運算')) in ('加入', '離開'):
                return 操
        if 類 != '移動':
            return ''
        return '離開' if 跟 & _離開的字 else '加入' if 跟 & _進來的字 else ''

    def _那裡(self):
        哪些 = {id(c.在): c.在 for c in self.本.卡們 if c.在 is not None and (not c.走了) and (c.型 in _會拿的 + ('不明',)) and (c.在.型 not in _會拿的)}
        return next(iter(哪些.values())) if len(哪些) == 1 else None

    def _同一堆在哪(self, 料, 物):
        哪些 = {id(c.在): c.在 for c in self.本.卡們 if not c.走了 and self.本.算(c, self.本.原名(料, 物)) is not False and (c.在 is not None)}
        那 = next(iter(哪些.values())) if len(哪些) == 1 else None
        return 那 if 那 is not None and (not self.會拿(那)) else None

    @staticmethod
    def _不只(處):
        raise 不懂('說了不只一個地方')

    def _擺(self, 料, k, 們, 哪):
        for h in 們:
            for c in self._認(料, k, h):
                if c.句 != k and c.在 not in (None, 哪) and (c.型 != '人'):
                    raise 不懂(f'{c.原} 又說了一次在哪，是搬過去還是另外的，看不出來')
                self._說過了(c, 哪, k)
                c.在, c.說了有幾個 = (哪, True)
        if 哪:
            哪.說了有幾個 = True

    def _那群裡分到(self, 料, k, 誰, 受們):
        h, 數行 = (受們[0], [n for n in 料.數.get(受們[0], []) if n['值'].isdigit()])
        其中 = len(數行) == 1 and 數行[0]['怎麼跟'] == '其中'
        if len(受們) != 1 or len(數行) != 1 or '又一份' in 料.用處(h) or (誰.人名 != 其中 and (not 誰.是其中)) or (誰.人名 and 誰.在 not in (None, 誰.是其中)) or 誰.說了有幾個:
            return None
        名, 樣 = (self.本.原名(料, h), self.本.樣子(料, h))
        堆 = [c for c in self.本.卡們 if c.每 is None and c.數 and (not c.搬的) and (c.在 is not None) and (not c.在.單) and ((c.在.數 or 0) > 1) and self.本.算(c, 名, 樣)]
        if len(堆) != 1 or 誰.是其中 not in (None, 堆[0].在) or (誰.是其中 is None and (not self._可能是那群的(誰, 堆[0].在))) or (int(數行[0]['值']) > 堆[0].數):
            return None
        誰.在 = 誰.是其中 = 堆[0].在
        誰.說了有幾個 = True
        self.用了.add((k, 數行[0]['位']))
        self.本.說到[k, h] = [self.本.新(料, k, h, int(數行[0]['值']), 樣=樣, 在=誰)]
        return True

    @staticmethod
    def _是手足(名: str) -> bool:
        from 詞網帳 import wn
        return any((s.name().split('.')[0].endswith(('sibling', 'friend')) for x in wn.synsets(名, 'n')[:1] for 路 in x.hypernym_paths() for s in 路))

    def 問其他的(self, 料, k):
        問 = [n['跟'] for n in 料.全部('數') if n['值'] == 'x']
        餘 = [h for h in 料.卡 if not h.startswith('字') and (any((u['哪種'] == '其餘' for u in 料.全部('用處', 號=h))) or any(('其餘' in 字的用處(m['修'].lower()) for m in 料.修.get(h, []))))]
        if len(問) == 1 and (not 餘) and (len(料.動們) == 1) and (not self.扣的) and (問[0] in 料.卡) and (len((主們 := 料.誰(料.動們[0]['號'], '主'))) == 1) and 是人名(料, 主們[0]) and self._是手足(self.本.原名(料, 問[0])):
            員 = [c for c in self.本.卡們 if c.是其中 and c.原 == 料.字(主們[0]) and (c.是其中.原 == self.本.原名(料, 問[0]))]
            if len(員) == 1:
                return (員[0].是其中.數 - 1, '')
        if len(問) != 1 or len(餘) != 1 or len(料.動們) != 1 or any((n['值'] == 'each' for n in 料.全部('數'))) or any((u['哪種'] == '每一個' for u in 料.全部('用處'))) or 料.全部('沒讀'):
            return None
        物, 他們 = (問[0], 餘[0])
        叫 = '' if 料.型別(他們) == '不明' else self.本.原名(料, 他們)
        群們 = [c for c in self.本.卡們 if not c.單 and (not c.人名) and ((c.數 or 0) > 1) and (not c.走了) and (c.原 == 叫 or (not 叫 and c.型 in ('人', '一群人')))]
        if len(群們) != 1:
            return None
        群 = 群們[0]
        if 物 == 他們:
            員 = [c for c in self.本.卡們 if c.是其中 is 群]
            return (群.數 - len(員), '') if 員 and (not self.扣的) else None
        名, 樣 = (self.本.原名(料, 物), self.本.樣子(料, 物) - {'total'})
        的 = lambda c: [x for x in self.本.卡們 if x.在 is c and self.本.算(x, 名, 樣)]
        員 = [c for c in self.本.卡們 if c.是其中 is 群 or (c.人名 and c.型 == '人' and (群.型 in ('人', '一群人')) and (c.在 is None) and 的(c) and self._可能是那群的(c, 群))]
        一共 = 的(群)
        if len(一共) != 1 or 一共[0].每 is not None or (not 員):
            return None
        本來 = {id(c): [x for x in 的(c) if not x.搬的] for c in 員}
        if any((x in 候 for 候, _, _ in self.扣的 for x in 一共)) or any((x.搬的 and x not in [y for c in 員 for y in 的(c)] and (x.在 is not None) for x in self.本.卡們)) or (not all((len(們) == 1 and 們[0].數 is not None for 們 in 本來.values()))):
            return (None, '說過的那幾個人，有的沒說有幾個，或別的地方也動過')
        剩人, 說幾人 = (群.數 - len(員), next((int(n['值']) for n in 料.數.get(他們, []) if n['值'].isdigit() and n['位']), None))
        if 剩人 < 1 or 說幾人 not in (None, 剩人) or (說幾人 is None and 料.卡[他們]['單複'] == '單' and (剩人 > 1)):
            return (None, 題目沒說(f'其他的 {群.原} 是哪幾個，沒說'))
        n = self.表.數(self.表.排除(self.表.新(群.型, 一共[0].數, [], '', '一共的'), sum((們[0].數 for 們 in 本來.values()))))
        return (None, 題目沒說('說過的比一共還多')) if n is None else (n, '')

    def _有(self, 料, k, a, 主們, 受們):
        if len(主們) != 1 or not 受們:
            raise 不懂('好幾個人一起有，還是一人一份，這裡看不出來')
        if any((d['哪種'] == '全部' for d in 料.全部('用處'))) and (not 料.誰(a, '共')) and any((n['跟'] == 主們[0] and n['值'].isdigit() and (int(n['值']) > 1) for n in 料.全部('數'))):
            raise 不懂('每一個都有那麼多，這裡不會乘')
        誰 = self._一個(料, k, 主們[0])
        if (分 := self._那群裡分到(料, k, 誰, 受們)) is not None:
            return None
        if 誰.句 == k and (not 誰.人名) and any((c is not 誰 and c.原 == 誰.原 and (c.數 != 1) and (not c.走了) for c in self.本.卡們)):
            raise 不懂(f'{誰.原} 是那一群裡的一個嗎，沒說')
        if any(('又一份' in 料.用處(h) for h in 受們)) and any((d['哪種'] in ('其餘', '又一份') for d in 料.全部('用處', 號=主們[0]))) or (主們[0] in {d['號'] for d in 料.全部('提到', 怎麼='另外')} and any(('又一份' in 料.用處(h) for h in 受們))):
            raise 不懂('比前面那個多幾個，歸 比較')
        誰.說了有幾個 = True
        self._像泛指(料, k, 主們[0], 誰)
        處 = [h for h in 料.誰(a, '處') + 料.誰(a, '內') if h in 料.卡]
        if len(處) == 1:
            盒 = self._一個(料, k, 處[0])
            if 盒.型 == '人' or 盒.在 not in (None, 誰):
                raise 不懂(f'{盒.原} 是誰的，沒說')
            盒.在, 盒.說了有幾個, 誰 = (誰, True, 盒)
        elif 處:
            self._不只(處)
        for h in 受們:
            for c in self._認(料, k, h):
                if c.句 != k:
                    raise 不懂(f'{c.原} 說過了，又說一次有')
                if c.型 == '不明' and c.數 and (c.數 > 1) and any((染 == c.原 for 染 in _樣字們(c.原))):
                    raise 不懂(f'{c.數} 個 {c.原} 是什麼東西，沒讀到')
                self._說過了(c, 誰, k)
                if '又一份' in 料.用處(h) and (not any((x is not c and (self.本.算(x, c.原) is not False or self.本.算(c, x.原) is not False) for x in self.本.卡們))):
                    raise 不懂(f'又多 {c.數} 個 {c.原}，原來有幾個沒說')
                c.在 = 誰

    def _說過了(self, c, 哪, k):
        if c.句 == k and c.型 != '地方' and (not c.人名) and any(((x.句 < k or x.搬的) and x is not c and (哪 is None or x.在 is 哪) and (not x.走了) and (not (x.樣 and c.樣 and (not x.樣 <= c.樣) and (not c.樣 <= x.樣))) and (self.本.算(x, c.原) is not False or self.本.算(c, x.原) is not False) for x in self.本.卡們 if not x.人名 or c.原 in _人的通稱)):
            raise 不懂(f'又說一次 {c.原}，是前面那些還是另外的，看不出來')

    def _搬(self, 料, k, d):
        import 集合表
        from 讀者寫行 import 字表
        n, 物 = (int(d['值']), d['物'])
        if d.get('動') == 'use' and d['去'] in ('外', '沒寫') and (物 in 料.卡) and (not 料.是代(物)) and 移轉字.用過還在(料.字(物)):
            self.用過.add(self.本.原名(料, 物))
        if (k, 物) in self.搬過:
            if d['來'] == '外':
                raise 不懂(f'{料.字(物)} 出去又回來，現在在不在看不出來')
            return
        if d.get('動') in _不一定少 and 料.類.get(d.get('動號')) == '放' and (d['來'] == '外') and ((那 := self._同一堆在哪(料, 物)) is not None) and (那.型 == '地方'):
            d = {**d, '來': '外', '去': '那裡', '那裡': 那}
        elif d.get('動') in 字表()['還的動作'] and d['來'] == d['去'] == '沒寫':
            if (那 := self._同一堆在哪(料, 物)) is None:
                raise 不懂(f"{d['動']} 是還給誰，沒說")
            d = {**d, '來': '外', '去': '那裡', '那裡': 那}
        elif d.get('動') in _不一定少:
            if len({r['號'] for r in 料.全部('角', 誰=物) if r['號'] in 料.類}) > 1:
                return
            raise 不懂(f"{d['動']} 以後還在不在，沒說")
        for r in 料.數.get(物, []):
            self.用了.add((k, r['位']))
        來 = None if d['來'] in ('外', '沒寫', '那裡') else self._其中一個(料, k, d['來'])
        來, 去 = (d['那裡'] if d['來'] == '那裡' else 來, None if d['去'] in ('外', '沒寫') else d['那裡'] if d['去'] == '那裡' else self._其中一個(料, k, d['去']))
        if (群 := next((x.是其中 for x in (來, 去) if x is not None and x.是其中 and (not x.說了有幾個)), None)):
            if 來 is not None and 去 is not None and (來.原 == 去.原):
                另 = 去 if 來.是其中 else 來
                if 另.句 != k or 另.人名 or (not 另.單) or 另.是其中 or (not any(('又一份' in 料.用處(g) for g in (d['來'], d['去'])))):
                    raise 不懂(f'另外那個 {群.原} 也是那一群裡的嗎，沒說')
                另.在, 另.是其中 = (群, 群)
                self.搬過.add((k, 物))
                return
            來, 去 = (x.是其中 if x is not None and x.是其中 and (not x.說了有幾個) else x for x in (來, 去))
        if 來 is not None and 來.型 == '人' and (去 is not None) and (來 in self.外面(去)) and ((k, 物) not in self.其中的) and (not 料.是代(物)) and (d.get('動') in 移轉字.字['放進去']):
            手 = [c for c in self.本.卡們 if not c.走了 and 來 in self.外面(c) and (self.本.算(c, self.本.原名(料, 物), self.本.樣子(料, 物)) is not False)]
            if 手 and all((去 in self.外面(c) for c in 手)):
                來, d = (None, {**d, '來': '外'})
        if (k, 物) in self.其中的:
            self.搬過.add((k, 物))
            if 去 is None and d['去'] != '外':
                raise 不懂('到哪裡，沒說')
            if 來 is not None and 來.型 == '人' and (去 is not None) and (去.型 != '人'):
                來.不好說 = True
            return self._換地方(self.本.說到[k, 物], 去, d['去'] == '外')
        if 物 not in 料.卡 or (料.是代(物) and (not d.get('取的'))) or 料.型別(物) == '地方':
            raise 不懂('搬的是什麼，看不出來')
        名字 = 是人名(料, 物)
        if not d.get('取的') and (名字 or any((x['怎麼'] == '前面的' for x in 料.全部('提到', 號=物)))):
            們 = self._認(料, k, 物)
            if any((c.句 < k for c in 們)):
                return self._換地方(們, 去, d['去'] == '外')
            if 名字 and d['去'] == '外' and (not d.get('取的')):
                self.搬過.add((k, 物))
                return self._換地方(們, None, True, k, 來)
        if ('又一份' in 料.用處(物) or 料.全部('用處', 號=物, 哪種='又一份')) and 去 is not None and (not any((去 in self.外面(c) and self.本.算(c, self.本.原名(料, 物)) for c in self.本.卡們))):
            raise 不懂(f'又多 {n} 個，原來有幾個沒說')
        類, 原, 樣 = (料.類.get(d.get('動號'), ''), *(d.get('取的') or (self.本.原名(料, 物), self.本.樣子(料, 物))))
        self.搬過.add((k, 物))
        有的 = [c for c in self.本.卡們 if not c.走了 and (not c.是其中) and (not (c.搬的 and c.句 == k and (來 is None or 來.型 != '人' or 來 not in self.外面(c)))) and (self.本.算(c, 原, 樣) is not False)]
        名字 = 名字 and (not d.get('取的'))
        if 名字:
            有的 = [] if d['來'] == '外' else [c for c in 有的 if c not in 們]
        if 類 == '放' and 來 is not None and (來.型 == '人') and (去 is not None) and ('又一份' not in 料.用處(物)) and (not any((來 in self.外面(c) and self.本.算(c, 原, 樣) is not False for c in 有的))):
            處們 = {id(c.在): c.在 for c in 有的}
            if len(處們) == 1 and (not any((c.搬的 for c in 有的))) and ((那 := next(iter(處們.values()))) is not None) and (那 is not 去) and (那.型 not in ('人', '一群人')) and (not {那, 去} & {*self.外面(去), *self.外面(那)}):
                來, d = (那, {**d, '來': '那裡'})
        裝人的 = {id(去), id(來)} | {id(x) for c in self.本.卡們 for x in self.外面(c)}
        有的 = [c for c in 有的 if not (c.泛 and c.在 is None and (n > 1) and (c.原 == 原) and self.本.算(c, 原, 樣))]
        有的 = [c for c in 有的 if not (id(c) in 裝人的 and self.本.算(c, 原, 樣) is None)]
        在手 = lambda 誰: [c for c in 有的 if 誰 in self.外面(c)]
        if 來 is not None and self.會拿(來) and (not 在手(來)) and any((x['原形'] in 自己的字() and x['位'] and (int(x['位']) < 料.起迄(物)[0]) for x in 料.全部('字'))) and 料.誰(物, '屬'):
            有的 = []
        if 來 is None and 去 is not None and 在手(去) and _只是發現(d.get('動'), 料, 物):
            return
        哪些 = {id(c.在): c.在 for c in 有的}
        只有 = next(iter(哪些.values())) if len(哪些) == 1 else None
        自己走 = 類 == '移動' or 料.型別(物) == '人'
        if 自己走 and '車' in str(d.get('動', '')) and (來 is None) and (去 is None) and (只有 is None or 只有.型 != '車'):
            raise 不懂(f"{d['動']} 是上哪一台車，沒說")
        if 自己走 and 來 is None and (去 is None) and (只有 is not None) and (只有.型 == '人'):
            raise 不懂(f'{原} 是從哪裡走的，看不出來')
        動, 主們 = (str(d.get('動', '')), [h for h in 料.誰(d.get('動號', ''), '主') if h != '空'])
        if 只有 is not None and 只有.型 == '地方' and (類 in ('用錢換出去', '用錢換進來', '交出去', '用掉', '拿到')):
            for h in 主們:
                for c in [x for x in (來, 去) if x is not None and x.型 == '人' and x.單 and (not x.人名) and (not 在手(x)) and (self.本.說到.get((k, h)) == [x])]:
                    if c not in self.那裡的人 and c.句 == k and any((x['怎麼'] == '前面的' for x in 料.全部('提到', 號=h))):
                        self.那裡的人.append(c)
            if 去 in self.那裡的人 and 類 == '用錢換進來':
                去 = 只有
            if 來 in self.那裡的人:
                來 = 只有
            if 來 is None and 去 is not None and (去.型 == '人') and (not 在手(去)) and (動 in 字表()['從地方拿的動作']):
                來, d = (只有, {**d, '來': '沒寫'})
        if 動 in 字表()['還的動作'] and 來 is not None and (去 is None) and (d['去'] == '沒寫'):
            處們 = {id(c.待過[-1]): c.待過[-1] for c in 在手(來) if c.待過 and c.待過[-1] is not None}
            去, d = (next(iter(處們.values())), {**d, '去': '那裡'}) if len(處們) == 1 else (None, {**d, '去': '外'})
        if 動 in 字表()['借的動作'] and 來 is None and (去 is None) and (只有 is not None):
            來 = 只有
        if 來 is None and d['來'] == '沒寫' and (去 is not None) and (去.型 == '人') and (只有 is not None) and (只有.型 != '人') and (去 in self.外面(只有)) and any((m['修'].lower() == 'out' for m in 料.修.get(d.get('動號', ''), []))):
            來 = 只有
        別 = [c for c in 有的 if 去 is None or 去 not in self.外面(c)]
        if 類 != '放' and 別 and (來 is None and d['去'] not in ('外', '沒寫') and (not 自己走) or (來 is not None and self.會拿(來) and (not 在手(來)))):
            會拿走 = (集合表.運算詞(str(d.get('動', ''))) or {}).get('運算') == '搬走'
            生人給人 = 類 == '交出去' and 去 is not None and (去.型 == '人') and (來 is not None) and (not 來.人名) and (來.句 == k) and any((n['原字'].lower() in ('a', 'an') for h in 主們 for n in 料.數.get(h, [])))
            少了 = not 生人給人 and 類 in ('用掉', '交出去', '用錢換出去') and (d['來'] == '沒寫' or (來 is not None and 來.單)) and (去 is None or 去.句 == k or 去.型 == '人') and (not (類 == '用錢換出去' and 主們))
            都沒說在哪 = len(哪些) == 1 and 只有 is None
            賣 = 類 == '用錢換出去' and bool(主們) and (來 is not None) and 來.單
            店裡買的 = 類 == '用錢換進來' and 只有 is not None and (只有.型 == '地方') and 集合.往上有(只有.原, 'mercantile establishment') and (來 is None) and (去 is not None) and self.會拿(去)
            if 店裡買的 or ((來 is None or self.會拿(來)) and len(別) == len(有的) and ((會拿走 or 少了) and 只有 is not None and (只有.型 != '人' or (會拿走 and 來 is None and any((x['寫的'] == '省略補回' for x in 料.全部('提到', 號=物))))) or (都沒說在哪 and (會拿走 or 少了 or 賣)) or (賣 and 只有 is not None and (只有.型 not in ('人', '地方', '一群人')) and (self.外面(只有) == [])))):
                if 都沒說在哪 and 來 is not None:
                    來.不好說 = True
                來, d = (只有, {**d, '來': '沒寫' if 都沒說在哪 else d['來'], '去': d['去']})
            elif any((c.在 is None or c.在.型 != '人' for c in 別)) or 類 not in ('用錢換進來', '做出', '交出去') or d['來'] == '沒寫':
                raise 不懂(f'{原} 是不是前面那些裡的，沒說')
        if 類 == '放' and (去 is None or 去.型 == '人') or (類 == '做出' and 去 is None):
            raise 不懂(f'{原} 放到哪裡，沒說')
        if d['去'] == '沒寫' or (d['去'] == '外' and d['來'] == '沒寫' and (not 有的)):
            if 只有 is None and 自己走 and (d['來'] == '外'):
                只有 = self._那裡()
            if 只有 is None or (not 自己走 and (not (d['來'] == '外' and (not 主們) and (只有.型 not in ('人', '一群人'))))):
                raise 不懂(f'{原} 到哪裡，沒說')
            去, d = (None, {**d, '去': '外'}) if 只有 is 來 else (只有, d)
        if 自己走 and 類 == '移動' and (去 is not None) and (來 is None) and (d['來'] in ('外', '沒寫')) and (只有 is not None) and (只有.型 != '人') and 有的 and (len(別) == len(有的)) and ((集合表.運算詞(str(d.get('動', ''))) or {}).get('運算') == '搬走'):
            來, d = (只有, {**d, '來': '沒寫'})
        if 自己走 and 去 is not None and any((去 not in self.外面(c) for c in 有的)) and (來 is None):
            raise 不懂(f'{原} 是不是前面那些裡的，沒說')
        if 類 == '放' and '又一份' not in 料.用處(物) and (len((同 := [c for c in 有的 if c.原 == 原 and any((x.在 is c for x in self.本.卡們))])) == 1) and ((同[0].數 or 0) > n) and (來 is None or not 在手(來)):
            if 去 is 同[0].在:
                raise 不懂(f'新來的 {原} 裡面有幾個，沒說')
            來 = 同[0].在
        if 類 == '放' and 來 is not None and (來.型 == '人') and (去 is not None) and (not any((c.在 is 來 for c in 有的))) and (處們 := {id(c.在): c.在 for c in 有的 if 來 in self.外面(c)}):
            if len(處們) == 1 and (那 := next(iter(處們.values()))).原 != 去.原:
                來 = 那
        源們 = [c for c in 有的 if c.原 == 原 and self.本.算(c, 原, 樣) and (來 is None or 來 in self.外面(c)) and any((x.在 is c for x in self.本.卡們))]
        if 源們 and (來 is not None or d['去'] == '外' or d['來'] == '沒寫' or (類 == '放')):
            if len(源們) != 1 or len(有的) != 1:
                raise 不懂(f'走的是哪一個 {原}，看不出來')
            走 = self.拆(料, k, 源們[0], n)
            走.待過.append(走.在)
            走.在, 走.走了 = (去, 去 is None)
            self.搬的卡[k, 物] = 走
            return
        if 去 is not None and any((x.在 is c for c in 有的 if c.原 == 原 for x in self.本.卡們)):
            raise 不懂(f'新來的 {原} 裡面有幾個，沒說')
        新 = 們[0] if 名字 else self.本.新(料, k, 物, n, 照=d.get('照'), 樣=樣, 搬的=True)
        新.在, 新.走了 = (去, 去 is None)
        self.搬的卡[k, 物] = 新
        if 來 is not None and 來.型 == '人' and (去 is not None) and (去.型 != '人') and (not (類 == '用掉' and 去.主 is not 來)):
            來.不好說 = True
        if 來 is not None and 來.型 != '人' and (去 is not None) and (去.型 == '人') and (去 in self.外面(來)):
            去.不好說 = True
        if 來 is None and d['去'] != '外' and (not (d['來'] == '沒寫' and 類 == '拿到' and 有的 and all((c.在 is None for c in 有的)) and ((集合表.運算詞(動) or {}).get('運算') == '搬走'))):
            return
        候 = [c for c in 有的 if 來 is None or (c.在 is 來 if 類 == '放' and 來.型 == '人' else 來 in self.外面(c))]
        if 來 is None and len({id(c.在) for c in 候}) != 1:
            raise 不懂(f'{新.原} 是從哪裡走的，看不出來')
        if 候 and (not any((self.本.算(c, 新.原, 新.樣) for c in 候))):
            raise 不懂(f'拿走的 {新.原} 是哪一些，看不出來')
        if not 候:
            if 來 is None or 來.型 != '人':
                raise 不懂(f'沒有 {新.原} 可以拿')
            if 料.類.get(d.get('動號')) == '放':
                return
            候 = [self.本.新(料, k, 物, None, 樣=新.樣, 在=來)]
        self.扣的.append((候, n, 新))
        新.待過.append(候[0].在)
        有 = self._合(候)
        if 有 is not None and 有 < 0:
            if 來 is None or 來.型 != '人' or (not all((c.搬的 for c in 候))):
                raise 不懂(f'{新.原} 不夠拿')
            候.append(self.本.新(料, k, 物, None, 樣=新.樣, 在=來))

    def _換地方(self, 們, 去, 走, k=0, 源=None):
        for c in 們:
            if c.句 == k and c.數 is None and (c.每 is None):
                raise 不懂(f'{c.原} 走了幾個，沒說')
            if (c.人名 or (c.單 and self.會拿(c) and (c.型 != '動物'))) and c.句 == k and (去 is None):
                群 = [x for x in self.本.卡們 if x.型 == '人' and (not x.人名) and (not x.走了) and (x.在 is not None) and (源 is None or x.在 is 源)]
                if 源 is not None and (not 群):
                    c.走了 = True
                    continue
                算 = {id(x): True if c.人名 else self.本.算(c, x.原) for x in 群}
                if 群 and all((v is False for v in 算.values())):
                    c.走了 = True
                    continue
                if len(群) != 1 or 算[id(群[0])] is None:
                    raise 不懂(f'{c.原} 是哪一群裡的，沒說')
                self.扣的.append((群, 1, c))
            if 去 is not None and (c is 去 or c in self.外面(去)):
                raise 不懂('放進自己裡面了')
            if c.在 is not None:
                c.待過.append(c.在)
            c.在, c.走了 = (去, 走 and 去 is None)
            if c.型 != '人' and c.單 is False and (len(們) > 1) and (c.數 is None):
                raise 不懂(f'{c.原} 有幾個沒說')

    def _每份(self, 料, k, 每):
        類們 = {料.類.get(v['號'], '') for v in 料.動們}
        if any((v['情形'] != '發生' for v in 料.動們)) or 類們 - {'有', '是', '放', '交出去', '拿到', '做', '用錢換進來'}:
            raise 不懂('每一個怎麼了，這裡不會')
        if any((v['原形'] in _別種 for v in 料.動們)) or {r['誰'] for r in 料.全部('角', 角色='從')} & {d['底號'].split('@')[0] for d in 每}:
            raise 不懂('從每一個裡面拿走，這裡不會')
        for d in 每:
            均分 = d['怎麼'] == '均分'
            if 均分 and ' ' in d['底號'].strip():
                self._幾個人分(料, k, [x.split('@')[0] for x in d['底號'].split()], d['物號'].split('@')[0])
                continue
            if 均分:
                for x in [x for v in 料.動們 for x in 料.誰(v['號'], '主') if x in 料.卡 and x != d['底號'].split('@')[0]]:
                    self._認(料, k, x)
            底, 物 = (d['底號'].split('@')[0], d['物號'].split('@')[0])
            if d['每多久'] or d['怎麼'] not in ('裝', '均分') or (not 均分 and (not d['值'].isdigit())) or (d['底幾個'] != '1'):
                raise 不懂('每一個裡面有幾個，看不懂')
            們 = self._底(料, k, 底, 物)
            同底 = [x for x in 每 if x['底'] == d['底'] and x['怎麼'] == d['怎麼']]
            if len(同底) > 1 and len(們) > 1:
                if len(們) != len(同底) or any((c.句 != k for c in 們)):
                    raise 不懂(f"每個 {d['底']} 說了 {len(同底)} 次，配不起來")
                們 = [們[同底.index(d)]]
            if any(('empty' in c.樣 for c in 們)):
                raise 不懂('空的也說裝了幾個，對不起來')
            if 類們 <= {'有'} and len(們) == 1 and (底 in 料.誰(料.動們[0]['號'], '主')):
                self._像泛指(料, k, 底, 們[0])
            if 料.是代(物):
                前 = self._手上那些(料, k, 物) or self._認(料, k, 物)
                if not 均分:
                    raise 不懂('每一個裡面的是什麼，看不出來')
                n = self._均分(料, k, 物, '他們', 前, None, 們)
                c = 卡(f'平分{k}', 前[0].型, 前[0].原 if len({x.原 for x in 前}) == 1 and (not 前[0].人名) else 'person', None, 句=k, 在=們[0], 每=n, 搬的=True)
                self.本.卡們.append(c)
                們[0].說了有幾個 = True
                self.用了 |= {(k, x['位']) for x in 料.數.get(底, [])}
                self.搬過.add((k, 底))
                continue
            for n in 料.數.get(物, []) + 料.數.get(底, []):
                self.用了.add((k, n['位']))
            原, 樣 = (self.本.原名(料, 物), self.本.樣子(料, 物))
            self.搬過 |= {(k, 物), (k, 底)}
            if any((物 in 料.誰(v['號'], '受') and 有一群._是要(義) for v in 料.動們 for 義 in [next((x['依據'].split()[-1] for x in 料.全部('類') if x['號'] == v['號'] and x['依據']), '')])):
                continue
            前 = [c for c in self.本.卡們 if not c.走了 and ((像 := self.本.算(c, 原, 樣)) or (像 is None and c.型 == 料.型別(物))) and (not (c.搬的 and c.句 == k))]
            if 均分:
                幾, _ = self.本.幾個(料, 物)
                n = self._均分(料, k, 物, 原, 前, 幾, 們)
            else:
                n = int(d['值'])
                靜 = 類們 <= {'有', '是'}
                if 靜 and any((c.在 in 們 for c in 前)):
                    raise 不懂(f'{們[0].原} 裡面的 {原} 說了兩次')
                if not 靜:
                    給 = [x for v in 料.動們 for x in 料.誰(v['號'], '主') if x != 底 and (x in 料.卡 and 料.型別(x) == '人' or 料.是代(x))] if 類們 & {'交出去', '放'} else []
                    源 = [c for x in 給 for c in self._認(料, k, x)]
                    手上 = [c for c in 前 if 源 and 源[0] in self.外面(c)]
                    if 前 and (not 手上) and any((c.在 not in 們 for c in 前)):
                        raise 不懂(f'{原} 是不是前面那些裡的，沒說')
                    if 手上:
                        一共 = [self.表.數(self.表.每個(self._點(b), n)) for b in 們]
                        if None in 一共:
                            raise 不懂(f'{們[0].原} 有幾個沒說')
                        for m in 一共:
                            self.扣的.append((手上, m, None))
                        if (有 := self._合(手上)) is not None and 有 < 0:
                            raise 不懂(f'{原} 不夠分')
                    if 源 and 類們 & {'放'}:
                        源[0].不好說 = True
            拿自 = [x.在 for x in 手上] if not 均分 and (not 靜) and 手上 else [x.在 for x in 前] if 均分 else []
            for b in 們:
                c = self.本.新(料, k, 物, None, 樣=樣, 搬的=True)
                c.每, c.在, b.說了有幾個, c.待過 = (n, b, True, 拿自)

    def _先放著(self, k, d) -> bool:
        if d['物'].isascii():
            return False
        self.搬過.add((k, d['物號'].split('@')[0]))
        return True

    def _手上那些(self, 料, k, 物) -> list:
        主 = [c for v in 料.動們 if 物 in 料.誰(v['號'], '受') for x in 料.誰(v['號'], '主') if x in 料.卡 for c in self._認(料, k, x)]
        有 = [c for c in self.本.卡們 if c.型 not in _會拿的 + ('地方', '一群人') and (not c.走了) and (c.句 < k) and (c.數 or c.每) and (len(主) == 1) and (主[0] in self.外面(c))]
        if 有 and all((c.在 is 主[0] and (not self._裡面(c)) for c in 有)):
            self.本.說到[k, 物] = 有
            return 有
        return []

    def _底(self, 料, k, 底, 物) -> list:
        if 料.是代(底) or 是人名(料, 底):
            return self._認(料, k, 底)
        if any((n['值'].isdigit() for n in 料.數.get(底, []))):
            n = next((int(n['值']) for n in 料.數[底] if n['值'].isdigit()))
            前 = [c for c in self.本.卡們 if c.句 < k and (not c.走了) and (not c.人名) and (c.原 == self.本.原名(料, 底)) and (self.本.樣子(料, 底) <= c.樣)]
            冠 = any((x['原字'].lower() in ('a', 'an') for x in 料.數[底]))
            if 前 and self._合(前) == n and (not 冠):
                return 前
            if 前 and (not 冠):
                raise 不懂(f'{料.字(底)} 是不是前面那些，沒說')
            if (k, 底) not in self.本.說到:
                主 = [c for x in 料.誰(底, '屬') for c in self._認(料, k, x)]
                self.本.說到[k, 底] = [self.本.新(料, k, 底, n, 樣=self.本.樣子(料, 底), 主=主[0] if len(主) == 1 else None)]
            return self.本.說到[k, 底]
        if 底 not in 料.卡:
            raise 不懂('每一個的「個」是什麼，沒讀到')
        if {m['修'].lower() for m in 料.修.get(底, [])} & _剩:
            餘 = {id(c): c for c, _, _ in self.分過 + self.分過種 if c.原 == self.本.原名(料, 底)}
            if len(餘) != 1 or self.另說:
                raise 不懂('其他的是哪幾個，看不出來')
            return list(餘.values())
        原, 樣 = (self.本.原名(料, 底), self.本.樣子(料, 底))
        這句 = [c for (j, h), 們 in self.本.說到.items() if j == k and h != 底 for c in 們 if c.原 == 原 and 樣 <= c.樣]
        主 = [c for x in 料.誰(底, '屬') for c in self._認(料, k, x)]
        前 = 這句 or [c for c in self.本.卡們 if not c.走了 and (not c.人名) and (c.原 == 原) and (樣 <= c.樣)]
        if not 前 and 樣 and any((c.原 == 原 for c in self.本.卡們)):
            raise 不懂(f"{' '.join(樣)} 的 {原} 有幾個沒說")
        if 主 and (not all((主[0] in self.外面(c) or c.主 is 主[0] for c in 前))):
            raise 不懂(f'誰的 {原}，對不上人')
        if 料.卡[底]['單複'] == '多' and [c.數 for c in 前] == [1]:
            raise 不懂(f'{原} 有幾個，沒說全')
        if not 前:
            前 = [self.本.新(料, k, 底, None, 樣=樣)]
        self.本.說到[k, 底] = 前
        return 前

    def _均分(self, 料, k, 物, 原, 前, 幾, 們) -> int:
        if len(們) != 1 or any((c.在 in 們 for c in 前)):
            raise 不懂('平分給誰，或原來就有幾個，看不出來')
        有 = self._合(前) if 前 else None
        if 前 and (len({id(c.在) for c in 前}) > 1 or 有 is None or (幾 is not None and 幾 > 有)):
            raise 不懂(f'平分的 {原} 是哪些，看不出來')
        幾 = 幾 if 幾 is not None else 有
        if 幾 is None:
            raise 不懂(f'平分的 {原} 有幾個沒說')
        n = self.表.數(self.表.平分(self.表.新('物品', 幾, [], f'句{k}', 原), self._點(們[0])))
        self.平分過 = True
        if n is None:
            raise 不懂('分不完，或分給幾個沒說')
        if 前:
            self.扣的.append((前, 幾, None))
        return n

    @staticmethod
    def 會拿(c: 卡) -> bool:
        return c.型 in _會拿的 or (c.型 == '不明' and _是人字(c.原))

    def _裡面(self, x) -> list:
        一層 = [c for c in self.本.卡們 if c.在 is x]
        return 一層 + [y for c in 一層 for y in self._裡面(c)]

    def _是別人的(self, 料, h, 堆: 卡) -> bool:
        import 補空格
        import 文法部件
        手 = next((c for c in self.外面(堆) if c.型 == '人' and c.人名), None)
        for x in 料.誰(h, '屬') if 手 and h in 料.卡 else []:
            if 料.是代(x):
                性 = {'男': 'm', '女': 'f'}.get((文法部件.字表()['人稱'].get(料.字(x).lower()) or ['', ''])[1])
                if 性 and 補空格.性別(手.原) not in (None, 性):
                    return True
            elif 是人名(料, x) and 料.字(x).lower() != 手.原.lower():
                return True
        return False

    def _哪一堆(self, 料, k, h) -> 卡:
        名 = '' if 料.是代(h) or h.startswith('字') else self.本.原名(料, h)
        堆 = [c for c in self.本.卡們 if (c.句 < k or 料.是代(h)) and c.數 is not None and (not c.單) and (not c.人名) and (not c.走了) and (not c.分出來的) and (c.型 != '地方') and (not 名 or self.本.算(c, 名, self.本.樣子(料, h)))]
        主 = [c for v in 料.動們 if h in 料.誰(v['號'], '受') and 料.類.get(v['號']) in ('用掉', '交出去', '用錢換出去') for x in 料.誰(v['號'], '主') if x in 料.卡 for c in self._認(料, k, x)]
        if 料.是代(h) and len(主) == 1 and (主[0].型 == '人'):
            手上 = [c for c in self.本.卡們 if 主[0] in self.外面(c) and c.數 is not None and (not c.人名) and (not c.走了)]
            if len(手上) == 1 and 手上[0] not in 堆:
                return 手上[0]
        if len(堆) != 1:
            raise 不懂(f'{料.字(h)} 說的是哪一堆，看不出來')
        if self._是別人的(料, h, 堆[0]):
            raise 不懂(f'{料.字(h)} 是別人的，他有幾個沒說')
        if self.扣的 or (self.搬過 and (not (堆[0].搬的 and (not any((c.搬的 and c is not 堆[0] and (not c.分出來的) for c in self.本.卡們)))))):
            raise 不懂('已經有拿走或放進來的，是哪個時候的，沒說')
        return 堆[0]

    def _分一種(self, 料, k, 群: 卡, h, n: int):
        原, 樣 = (self.本.原名(料, h), self.本.樣子(料, h))
        if 原 == 群.原 and 樣 and (not 樣 <= 群.樣):
            return self._分樣子(料, k, 群, h, n, 樣 - 群.樣)
        if 群.數 is None or n > 群.數 or self._裡面(群) or 群.單 or 群.人名 or (是一種(群.原, 原) is True and 是一種(原, 群.原) is not True) or (原 == 群.原):
            raise 不懂(f'{原} 是不是 {群.原} 裡的一種，看不出來')
        if any((c is 群 and (x == 原 or 是一種(x, 原) or 是一種(原, x)) for c, x, _ in self.分過種)):
            raise 不懂(f'{原} 跟前面說的那種可能重疊')
        if any((c is 群 for c, _, _ in self.分過)):
            raise 不懂(f'{群.原} 已經照樣子分過了，{原} 是哪一堆的，沒說')
        也是 = 群.也是 | {群.原}
        新 = self.拆(料, k, 群, n)
        if 新 is not 群:
            群.不是原 = 群.不是原 | {原}
            self.分過種.append((群, 原, 新))
        新.原, 新.也是, 新.樣, 新.分出來的 = (原, 也是, 新.樣 | 樣, True)
        self.本.說到[k, h] = [新]
        self.用了 |= {(k, x['位']) for x in 料.數.get(h, [])}

    def _分樣子(self, 料, k, 群: 卡, h, n: int, 樣: frozenset):
        if 群.數 is None or n > 群.數 or self._裡面(群) or (len(樣) != 1) or any((c is 群 or 新 is 群 for c, _, 新 in self.分過種)):
            raise 不懂(f"{' '.join(sorted(樣))} 的 {群.原} 是哪一些，看不出來")
        m, = 樣
        if any((c is 群 and 新.句分 != k and (not _不同時(前, m)) for c, 前, 新 in self.分過)):
            raise 不懂(f'{m} 的跟前面說的可能重疊')
        新 = self.拆(料, k, 群, n)
        if 新 is not 群:
            群.不是樣 = 群.不是樣 | {m}
            新.分出來的 = True
            self.分過.append((群, m, 新))
        新.樣, 新.句分, 新.也是 = (新.樣 | {m}, k, 新.也是 | {群.原})
        self.本.說到[k, h] = [新]
        self.用了 |= {(k, x['位']) for x in 料.數.get(h, [])}

    def _幾個人分(self, 料, k, 主們, 物):
        人們 = [self._一個(料, k, h) for h in 主們]
        數, _ = self.本.幾個(料, 物)
        if any((c.型 != '人' for c in 人們)) or not 數 or 數 % len(人們) or any((self.本.算(c, self.本.原名(料, 物)) is not False for c in self.本.卡們 if c not in 人們)):
            raise 不懂('幾個人平分，每人拿到幾個看不出來')
        self.本.說到[k, 物] = []
        for 人 in 人們:
            新 = self.本.新(料, k, 物, 數 // len(人們), 樣=self.本.樣子(料, 物), 說了有幾個=True)
            新.在 = 人
            self.本.說到[k, 物].append(新)
        self.搬過.add((k, 物))
        self.用了 |= {(k, x['位']) for x in 料.數.get(物, [])}

    def _照先後(self, 料, k, a, h):
        from 讀者寫行 import 字表
        字, 排們, 時態 = (料.字(h).lower(), 字表()['先後的日子'], next((v for v in 料.動們 if v['號'] == a))['時態'])
        if {m['修'].lower() for m in 料.修.get(h, [])} & {'next', 'coming', 'following'} and 時態 != '過去' or ((字 == 'yesterday' or {m['修'].lower() for m in 料.修.get(h, [])} & {'last', 'previous'}) and self.說現在):
            raise 不懂(f'說了時候 {料.字(h)}，先後沒辦法排')
        if 字 == 'tomorrow' or ('now' in self.說過時 and 時態 == '過去') or any((r['誰'] == h and r['依據'] in ('before', 'until', 'ago', 'since') for r in 料.角.get(a, []))) or any((字 in 排 and 前 in 排 and (排.index(字) < 排.index(前)) for 前 in self.說過時 for 排 in 排們)):
            raise 不懂(f'說了時候 {料.字(h)}，先後沒辦法排')
        self.說過時 = [前 for 前 in self.說過時 if not any((字 in 排 and 前 in 排 for 排 in 排們))] + [字] if 字 not in 排們[1] else self.說過時 + [字]
        self.搬過.add((k, h))

    def _弄成什麼樣(self, 料, 物, 動: str) -> str:
        舊 = {m for m in self.本.樣子(料, 物) if 弄完的樣子.變不是(m, 動)}
        if len(舊) != 1:
            return ''
        import 詞形
        from 常識 import 兩半
        原 = next(iter(舊))
        說過 = {m for c in self.本.卡們 for m in c.樣 if m != 原 and (_不同時(m, 原) or 兩半.換得過去(原, m) or 兩半.換得過去(m, 原))}
        return next(iter(說過)) if len(說過) == 1 else (詞形.動詞變化(動) or {}).get('分') or 動

    def _換樣子(self, 料, k, 主們, 物, 新樣):
        for h in 主們:
            self._認(料, k, h)
        樣, n = (self.本.樣子(料, 物), next((int(n['值']) for n in 料.數.get(物, []) if n['值'].isdigit()), None))
        堆 = [c for c in self.本.卡們 if c.句 < k and (not c.走了) and (c.數 is not None) and self.本.算(c, self.本.原名(料, 物), 樣)]
        if len(堆) != 1 or n is None or n > 堆[0].數 or (self.扣的 and any((堆[0] in 群 for 群, _, _ in self.扣的))) or self.分過 or self.分過種:
            raise 不懂(f'變成 {新樣} 的是哪幾個，看不出來')
        新 = self.拆(料, k, 堆[0], n)
        新.樣 = frozenset((m for m in 新.樣 if not _不同時(m, 新樣))) | {新樣}
        self.本.說到[k, 物] = [新]
        self.搬過.add((k, 物))
        self.用了 |= {(k, x['位']) for x in 料.數.get(物, [])}

    def _變幾倍(self, 料, k, v, 主, 物, 倍):
        誰 = self._一個(料, k, 主)
        if 料.是代(物):
            名們 = {c.原 for c in self._手上那些(料, k, 物)}
            名, 樣 = (名們.pop() if len(名們) == 1 else '', frozenset())
        else:
            名, 樣 = (self.本.原名(料, 物), self.本.樣子(料, 物) - _剩) if 物 in 料.卡 and (not 物.startswith('字')) else ('', frozenset())
        堆 = [c for c in self.本.卡們 if not c.走了 and 誰 in self.外面(c) and 名 and self.本.算(c, 名, 樣)]
        n = self._合(堆) if 堆 and 倍 == int(倍) and (not 料.數.get(物)) and (not any((self._裡面(c) for c in 堆))) else None
        if not n:
            raise 不懂(f"{v['原字']} 的那些有幾個，看不出來")
        self.搬過.add((k, 物))
        c = self.本.新(料, k, 物, int(n * (倍 - 1)), 照=堆[0], 樣=堆[0].樣, 搬的=True)
        c.在 = 堆[0].在
        for r in 料.誰(物, '屬'):
            self._認(料, k, r)

    def _其餘的(self, 料, k, v, 類, 主們, h) -> dict:
        if h not in 料.卡 or 類 not in ('用掉', '交出去', '用錢換出去', '拿到') or 料.數.get(h):
            return {}
        名裡 = any((u['哪種'] == '其餘' for u in 料.全部('用處', 號=h)))
        if not 名裡 and (not {m['修'].lower() for m in 料.修.get(h, [])} & _剩):
            return {}
        種們 = [self.本.原名(料, x) for x in 料.誰(h, '內')] if 名裡 else [self.本.原名(料, h)]
        if not self.扣的 or len(種們) > 1:
            raise 不懂('其餘的是哪一堆剩下的，沒說')
        處, 名 = self._剩下的在哪(料, k, 主們, [h, *料.誰(h, '內')], 種們)
        堆 = [c for c in self.本.卡們 if not c.走了 and c.在 is 處 and self.本.算(c, 名)]
        if not 堆 or not any((c in 堆 for 群, _, _ in self.扣的 for c in 群)) or 處 is None or (not (n := self._合(堆))):
            raise 不懂(f'其餘的 {名} 有幾個，看不出來')
        self.搬過 |= {(k, x) for x in 料.誰(h, '內')}
        self.做的數[k, h] = (名, frozenset(), n)
        到 = 料.誰(v['號'], '到') or (主們 if 類 == '拿到' else [])
        return {'來': '那裡', '去': 到[0] if 到 else '外', '物': h, '值': str(n), '動號': v['號'], '動': v['原形'], '那裡': 處, '取的': (名, frozenset()), '照': 堆[0]}

    def _剩下的在哪(self, 料, k, 主們, 它們, 種們) -> tuple:
        有過 = []
        for 候, _, 新 in reversed(self.扣的):
            處, 名 = (候[0].在, 種們[0] if 種們 else 新.原)
            if all((處 is not x for x, _, _ in 有過)) and any((self.本.算(c, 名) for c in 候)):
                有過.append((處, 名, 候[0]))
        說了誰 = any((料.誰(x, '屬') for x in 它們))
        可 = [t for t in 有過 if not any((self._是別人的(料, x, t[2]) for x in 它們))] if 說了誰 else 有過
        名字 = [料.字(y) for x in 它們 for y in 料.誰(x, '屬') if 是人名(料, y)]
        if 名字:
            可 = [t for t in 可 if any((c.人名 and c.原.lower() == 名字[0].lower() for c in self.外面(t[2])))]
        if not 可:
            raise 不懂(f"{(名字[0] if 名字 else '他')} 那堆剩幾個，沒說" if 說了誰 else '其餘的是哪一堆剩下的，沒說')
        動手 = [c for x in 主們 if x != '空' for c in self._認(料, k, x)]
        自己的 = [t for t in 可 if any((c in 動手 for c in self.外面(t[2])))]
        if len(可) > 1 and (not 名字) and (len(自己的) != 1) and 說了誰:
            raise 不懂('他的是哪一個人的，看不出來')
        return (自己的 or 可)[0][:2] if not 名字 else 可[0][:2]

    def _不包含(self, 料, k, 受們, v):
        前 = [c for c in self.本.卡們 if c.句 == k and (not c.單) and (c.數 is not None) and (not c.人名)]
        if len(前) != 1 or not 受們 or any((h not in 料.卡 or not (self.本.幾個(料, h)[0] or 0) > 0 for h in 受們)) or 料.修.get(v['號']):
            raise 不懂('不包含的是什麼、幾個，沒讀到')
        for h in 受們:
            數, _ = self.本.幾個(料, h)
            新 = self.本.新(料, k, h, 數, 樣=self.本.樣子(料, h), 說了有幾個=True)
            新.在, 新.另外的 = (前[0].在, True)
            前[0].不是原 = 前[0].不是原 | {新.原}
            if 是一種(新.原, 前[0].原) is True:
                新.也是 = 新.也是 | {前[0].原}
            self.本.說到[k, h] = [新]
            self.用了 |= {(k, x['位']) for x in 料.數.get(h, [])}
        前[0].另外的 = True

    def _包含(self, 料, k, 主們, 受們):
        if len(主們) != 1 or not 受們 or any((h not in 料.卡 or not (self.本.幾個(料, h)[0] or 0) > 0 for h in 受們)):
            raise 不懂('包含的是什麼、幾個，沒讀到')
        堆 = self._認(料, k, 主們[0])
        if len(堆) == 1 and 堆[0].單:
            堆 = [c for c in self.本.卡們 if c.在 is 堆[0] and c.句 == k and (not c.單)]
        if len(堆) != 1:
            raise 不懂('包含在哪一堆裡，看不出來')
        群, = 堆
        for h in 受們:
            self._分一種(料, k, 群, h, self.本.幾個(料, h)[0])

    def _是什麼樣(self, 料, k, a, h, 樣們=None):
        from 常識.集合 import 說樣子
        樣們 = 樣們 or [料.字(x).lower() for x in 料.誰(a, '樣')]
        if len(料.誰(a, '樣')) == 1 and (物1 := 料.誰(a, '樣')[0]) in 料.卡 and (not 物1.startswith('字')) and (h in 料.卡) and (料.卡[h].get('原形', '').lower() in _剩) and (not 說樣子(料.字(物1))):
            餘 = {id(c): c for c, _, _ in self.分過 + self.分過種}
            if len(餘) != 1 or self.另說 or self.本.樣子(料, 物1):
                raise 不懂('剩下的是哪一堆，看不出來')
            群, = 餘.values()
            if 群.不是樣:
                raise 不懂('前面照樣子分，後面照種類分，對不起來')
            群.也是, 群.原 = (群.也是 | {群.原}, self.本.原名(料, 物1))
            self.本.說到[k, h] = self.本.說到[k, 物1] = [群]
            return None
        物, 其 = (料.誰(a, '樣'), [n for n in 料.數.get(h, []) if n['怎麼跟'] in ('其中', '省略') and (n['值'].isdigit() or n['乘'])])
        if len(物) == 1 and 物[0] in 料.卡 and (not 物[0].startswith('字')) and (len(其) == 1) and (料.卡[物[0]]['單複'] == '多') and (not 說樣子(料.字(物[0]))):
            self.用了.add((k, 其[0]['位']))
            群 = self._哪一堆(料, k, h)
            self._分一種(料, k, 群, 物[0], self._佔幾個(料, 群, h, 其[0]))
            self.本.說到[k, h] = [群]
            return None
        if len(樣們) != 1 or not 說樣子(樣們[0]):
            raise 不懂('有「樣」，這裡不會')
        樣, 數行 = (樣們[0], [n for n in 料.數.get(h, []) if n['怎麼跟'] in ('其中', '省略')])
        if not 數行 and h in 料.卡 and (滿 := self.本.幾個(料, h)[0]) and any((x['怎麼'] == '新的' for x in 料.全部('提到', 號=h))) and (not self.本.樣子(料, h)):
            堆 = [c for c in self.本.卡們 if c.句 < k and c.原 == self.本.原名(料, h) and (not c.分出來的) and (not c.走了)]
            if len(堆) == 1 and 堆[0].數 is not None and (滿 <= 堆[0].數 + sum((新.數 or 0 for c, _, 新 in self.分過 if c is 堆[0]))):
                數行 = [n for n in 料.數.get(h, []) if n['值'].isdigit()]
        if not 數行:
            if h in 料.卡 and (料.卡[h].get('原形', '').lower() in _剩 or (料.卡[h].get('單複') == '多' and {m['修'].lower() for m in 料.修.get(h, [])} & _剩)):
                餘 = {id(c): c for c, _, _ in self.分過 + self.分過種}
                if len(餘) != 1 or self.另說:
                    raise 不懂('剩下的是哪一堆，看不出來')
                群, = 餘.values()
                群.樣 = 群.樣 | {樣}
                self.本.說到[k, h] = [群]
                return None
            們 = self._認(料, k, h)
            if any((_不同時(樣, x) for x in ('empty', 'full'))) or 樣 in ('empty', 'full'):
                raise 不懂(f'{樣} 說的是裡面，這裡不會')
            if len(們) != 1 or any((c.樣 or c.句 == k or c.人名 for c in 們)):
                raise 不懂('說的是哪一些，看不出來')
            們[0].樣 = frozenset({樣})
            return None
        if len(數行) != 1 or not (數行[0]['值'].isdigit() or 數行[0]['乘']):
            raise 不懂('幾個是那個樣子，沒讀到')
        群 = self._哪一堆(料, k, h)
        n = self._佔幾個(料, 群, h, 數行[0])
        if any((c is 群 or 新 is 群 for c, _, 新 in self.分過種)):
            raise 不懂(f'{群.原} 已經照種類分過了，{樣} 的是哪一種，沒說')
        if any((c is 群 and (not _不同時(前樣, 樣)) for c, 前樣, _ in self.分過)):
            全 = (群.數 or 0) + sum((新.數 or 0 for c, _, 新 in self.分過 if c is 群))
            if n > 全 or 樣 in self.另說:
                raise 不懂(f'{樣} 的 {群.原} 沒有那麼多，或說了兩次')
            self.另說[樣] = (群.原, n)
            self.本.說到[k, h] = [群]
            self.用了.add((k, 數行[0]['位']))
            return None
        if 群.數 is None or n > 群.數 or self._裡面(群):
            raise 不懂(f'{群.原} 沒有那麼多，或是裡面還有東西')
        新 = self.拆(料, k, 群, n)
        if 新 is not 群:
            新.分出來的 = True
            群.不是樣 = 群.不是樣 | {樣}
            self.分過.append((群, 樣, 新))
        新.樣 = 新.樣 | {樣}
        self.本.說到[k, h] = [新]
        self.用了.add((k, 數行[0]['位']))
        return None

    def _佔幾個(self, 料, 群, h, 數行: dict) -> int:
        值 = 數行['值']
        if not 數行['乘'] and 值.isdigit():
            return int(值)
        餘 = h in 料.卡 and (料.卡[h].get('原形', '').lower() in _剩 or {m['修'].lower() for m in 料.修.get(h, [])} & _剩)
        全 = None if 群.數 is None else 群.數 if 餘 else 群.數 + sum((新.數 or 0 for c, _, 新 in self.分過 + self.分過種 if c is 群))
        n = None if 全 is None else 全 * 語.幾倍(數行)
        if n is None or n != int(n):
            raise 不懂(f'{群.原} 的 {值} 不是整數，或原來有幾個沒說')
        return int(n)

    def 拆(self, 料, k, 群: 卡, n: int) -> 卡:
        if 群.每 is not None and (全 := self.表.數(self._點(群))) is not None and (n < 全):
            群.數, 群.每 = (全, None)
        if 群.每 is not None or (群.數 is not None and n > 群.數):
            raise 不懂(f'{群.原} 不夠，或是哪一群裡的，沒說')
        if n == 群.數:
            return 群
        裡 = self._裡面(群)
        if any((c.每 is None or any((c in 候 for 候, _, _ in self.扣的)) for c in 裡)):
            raise 不懂(f'是哪一個 {群.原}，裡面不一樣')
        新 = 卡(f'{群.名}之{len(self.本.卡們)}', 群.型, 群.原, n, 群.樣, 群.主, 群.句, n == 1, 在=群.在, 說了有幾個=True, 搬的=True)
        self.本.卡們.append(新)
        if 群.數 is not None:
            群.數 = self.表.數(self.表.排除(self.表.新(群.型, 群.數, [], '', 群.名), n))
        對 = {id(群): 新}
        for c in 裡:
            對[id(c)] = 卡(f'{c.名}之{len(self.本.卡們)}', c.型, c.原, None, c.樣, c.主, c.句, False, 在=對[id(c.在)], 每=c.每, 搬的=True)
            self.本.卡們.append(對[id(c)])
        return 新

    def _記只看過(self, 料, 受們):
        self.只看過 += [名 for h in 受們 if not 料.是代(h) and (self.本.幾個(料, h)[0] or 0) > 1 for 名 in [self.本.原名(料, h)] if not any((c.原 == 名 for c in self.本.卡們))]

    def _走(self, 料, k, v, 類, 主們, 受們):
        import 集合表
        a = v['號']
        到 = 料.誰(a, '到') + (self._事發地(料, k, a, 類) if 類 in ('放', '移動') else [])
        if 類 == '放' and (not 到) and (len(受們) == 1) and {m['修'] for m in 料.修.get(a, [])} & _放進的字 and (數 := self.本.幾個(料, 受們[0])[0]) and ((那 := self._同一堆在哪(料, 受們[0])) is not None):
            for h in 主們:
                self._認(料, k, h)
            return self._搬(料, k, {'來': '外', '去': '那裡', '物': 受們[0], '值': str(數), '動號': a, '動': v['原形'], '那裡': 那})
        從 = 料.誰(a, '從')
        from 讀者寫行 import 字表
        if v['原形'] in 字表()['還的動作'] and (not 主們) and (not 到) and (not 從) and (len(受們) == 1) and (數 := self.本.幾個(料, 受們[0])[0]) and ((那 := self._同一堆在哪(料, 受們[0])) is not None):
            return self._搬(料, k, {'來': '外', '去': '那裡', '物': 受們[0], '值': str(數), '動號': a, '動': v['原形'], '那裡': 那})
        操 = self._方向(料, v, 類)
        if 操 == '加入' and len(受們) == 1 and (料.是代(受們[0]) or 料.型別(受們[0]) == '人'):
            同 = {id(c.在): c.在 for c in self._認(料, k, 受們[0])}
            if len(同) != 1 or None in 同.values():
                raise 不懂('要加入的那群人在哪，沒說')
            return self._進(料, k, 主們, next(iter(同.values())))
        if 操 and 主們 and (not (受們 and 類 in ('放', '拿到', '交出去'))):
            團們 = 受們 + (到 if 操 == '加入' else 從)
            if len(團們) > 1:
                self._不只(團們)
            團 = self._一個(料, k, 團們[0]) if 團們 else self._那裡()
            if not 團們 and 團 is not None and ('車' in v['原形']) and (團.型 != '車'):
                團 = None
            if 團 is None:
                raise 不懂(f"{v['原字']} 是哪一群、哪裡，沒說")
            for h in 主們:
                數 = self.本.幾個(料, h)[0]
                新的 = any((x['怎麼'] == '新的' for x in 料.全部('提到', 號=h)))
                if 新的 and 數:
                    self._搬(料, k, {'來': '外' if 操 == '加入' else '那裡', '去': '那裡' if 操 == '加入' else '外', '物': h, '值': str(數), '動號': a, '動': v['原形'], '那裡': 團})
                elif 操 == '加入':
                    self._進(料, k, [h], 團)
                else:
                    self._換地方(self._認(料, k, h), None, True, k, 團)
            return None
        if (類 in ('用掉', '用錢換出去', '交出去') or (類 == '拿到' and (集合表.運算詞(v['原形']) or {}).get('運算') == '搬走')) and (not 主們) and (not 到) and (len(受們) == 1) and (受們[0] in 料.卡) and any((x['怎麼'] == '新的' for x in 料.全部('提到', 號=受們[0]))) and (數 := self.本.幾個(料, 受們[0])[0]):
            return self._搬(料, k, {'來': 從[0] if 從 else '沒寫', '去': '外', '物': 受們[0], '值': str(數), '動號': a, '動': v['原形']})
        if (類 in ('移動', '放', '拿到') or (類 == '交出去' and 到 and (料.型別(到[0]) in ('地方', '容器', '家具')))) and 到 and (len(到) == 1) and (not 從) and 受們 and all((h in 料.卡 and any((x['怎麼'] == '新的' for x in 料.全部('提到', 號=h))) and self.本.幾個(料, h)[0] for h in 受們)):
            for h in 受們:
                self._搬(料, k, {'來': 主們[0] if len(主們) == 1 else '沒寫', '去': 到[0], '物': h, '值': str(self.本.幾個(料, h)[0]), '動號': a, '動': v['原形']})
            return None
        if 類 == '移動' and (not 受們) and (not 從) and (len(到) == len(主們) == 1) and ((集合表.運算詞(v['原形']) or {}).get('運算') == '搬走') and (主們[0] in 料.卡) and any((x['怎麼'] == '新的' for x in 料.全部('提到', 號=主們[0]))) and (數 := self.本.幾個(料, 主們[0])[0]):
            return self._搬(料, k, {'來': '沒寫', '去': 到[0], '物': 主們[0], '值': str(數), '動號': a, '動': v['原形']})
        動的 = 主們 if 類 == '移動' and (not 受們) else 受們
        if 類 == '做' and 受們 and _只是看(v['原形']):
            self._記只看過(料, 受們)
            for h in 主們 + 受們 + 料.誰(a, '處'):
                self.搬過.add((k, h))
                self.用了 |= {(k, n['位']) for n in 料.數.get(h, [])}
            return None
        if 類 not in ('移動', '拿到', '交出去', '用掉', '放', '用錢換出去') or not 動的:
            raise 不懂(f"{v['原字']} 是做什麼，這裡不會")
        if len(到) > 1:
            self._不只(到)
        if 類 == '放' and len(到) == 1 and (len(主們) == 1) and (len(受們) == 1) and any((x['怎麼'] in ('新的', '另外') for x in 料.全部('提到', 號=受們[0]))):
            return self._放(料, k, 主們[0], 到[0], 受們[0])
        離 = 操 == '離開' or bool(料.有字 & _離開的字)
        if 類 in ('移動', '放') and (not 到) and (not 從) and (not 離):
            raise 不懂(f"{v['原字']} 到哪裡，沒說")
        去 = self._一個(料, k, 到[0]) if 到 else self._一個(料, k, 主們[0]) if 類 == '拿到' and len(主們) == 1 else None
        if 類 == '移動' and 去 is not None and (not 從):
            return self._進(料, k, 動的, 去)
        for h in 動的:
            for r in 從:
                源 = self._一個(料, k, r)
                if any((x['怎麼'] == '新的' for x in 料.全部('提到', 號=h))):
                    數, _ = self.本.幾個(料, h)
                    if 數 is None:
                        raise 不懂(f'{料.字(h)} 有幾個沒說')
                    self._搬(料, k, {'來': r, '去': 到[0] if 到 else '外', '物': h, '值': str(數)})
                    break
                們 = self._認(料, k, h)
                if (在這 := [c for c in 們 if 源 in self.外面(c)]):
                    們 = self.本.說到[k, h] = 在這
                if any((源 not in self.外面(c) and (not (c.人名 and c.句 == k)) for c in 們)):
                    raise 不懂(f'{料.字(h)} 本來不在 {源.原}')
            else:
                們 = self._認(料, k, h)
                if any((c.句 == k and (not (c.人名 and 去 is None and (類 == '移動'))) for c in 們)):
                    raise 不懂(f'{料.字(h)} 前面沒說過，從哪來不知道')
                if 去 is None and 類 == '移動' and any((c.在 is None and (not c.人名) for c in 們)):
                    raise 不懂(f'{料.字(h)} 本來在哪，沒說')
                self._換地方(們, 去, 去 is None, k, self._一個(料, k, 從[0]) if len(從) == 1 else None)

    def _放(self, 料, k, 誰, 到, 物):
        數, _ = self.本.幾個(料, 物)
        人 = self._一個(料, k, 誰)
        if 數 is None:
            raise 不懂(f'{料.字(物)} 有幾個沒說')
        從 = any((人 in self.外面(c) and (not c.走了) and self.本.算(c, self.本.原名(料, 物)) for c in self.本.卡們))
        處 = self._一個(料, k, 到)
        處 = 處.是其中 or 處
        if not 從 and any((self.本.算(c, self.本.原名(料, 物)) and c.在 is not 處 for c in self.本.卡們)):
            raise 不懂(f'放進去的 {料.字(物)} 是不是前面那些，沒說')
        self._搬(料, k, {'來': 誰 if 從 else '外', '去': 到, '物': 物, '值': str(數)})
        人.不好說 = True

    def _進(self, 料, k, 們, 去):
        for h in 們:
            for c in self._認(料, k, h):
                if c.句 == k and any((x is not c and (not (x.句 == k and x.在 is None)) and (not x.走了) and (x.在 is not 去) and (self.本.算(x, 'person' if c.人名 else c.原) is not False) and (x.型 == c.型) for x in self.本.卡們)):
                    raise 不懂(f'{c.原} 是不是前面那些裡的，沒說')
                self._換地方([c], 去, False)

    def 問做過(self, 料, k, 只有這件=False):
        問 = [n['跟'] for n in 料.全部('數') if n['值'] == 'x']
        if len(料.動們) != 1 or len(問) != 1 or 問[0] not in 料.卡 or 問[0].startswith('字') or 料.是代(問[0]) or (料.型別(問[0]) in ('錢', '時間', '度量')):
            return None
        v, h = (料.動們[0], 問[0])
        a, 類 = (v['號'], 料.類.get(v['號'], ''))
        if 類 in ('有', '是', '') or v['情形'] != '發生' or 料.誰(a, '受') != [h] or {r['角色'] for r in 料.角.get(a, [])} - {'主', '受', '共', '到', '時'} or 料.全部('沒讀') or (料.全部('並列') and len(料.誰(a, '主')) < 2):
            return None
        if any((n['值'] != 'x' for n in 料.全部('數'))) or 料.有字 & {'more', 'fewer', 'less', 'than', 'other', 'not', 'still', 'need', 'left'} or any((m['修'].lower() not in ('total', 'altogether', 'all') for 們 in 料.修.values() for m in 們 if m['號'] == a)):
            return None
        if 'dozen' in 料.有字 | {料.字(x).lower() for x in 料.卡} | {m['修'].lower() for 們 in 料.修.values() for m in 們}:
            raise 不懂('問的是幾打，不是幾個')
        義 = lambda 看, x: next((d['依據'].split('；')[0] for d in 看.全部('類') if d['號'] == x), '')
        名, 樣 = (self.本.原名(料, h), self.本.樣子(料, h) - {'total'})
        名 = 集合.總稱(名) or 名
        大家 = 只有這件 and [料.字(x).lower() for x in 料.誰(a, '主')] == ['they'] and all((c.型 == '人' for j, 看, w in self.做過 for x in 看.誰(w['號'], '主') if x != '空' for c in self.本.說到.get((j, x), [])))
        if 只有這件 and (not 大家) and any((料.是代(x) and 料.字(x).lower() == 'they' for x in 料.誰(a, '主'))):
            raise 不懂('they 是哪幾個，看不出來')
        問主 = set() if 大家 else {id(c) for x in 料.誰(a, '主') if x != '空' for c in self._認(料, k, x)}
        問到 = {id(c) for x in 料.誰(a, '到') for c in self._認(料, k, x)}
        問時 = _哪時(料, a)
        那時 = lambda 看, b: any((字 <= 有 and 依 == 他 for 字, 依 in 問時 for 有, 他 in _哪時(看, b)))
        if any((依 for _, 依 in 問時)) and (not any((那時(看, w['號']) for _, 看, w in self.做過))):
            raise 不懂('問的是哪個時候以前、以後，不會')
        和, 說過, 哪堆 = ([], set(), [])
        for j, 看, w in self.做過:
            b = w['號']
            if 類 == '拿到' and 看.類.get(b) == '交出去' and 問主 & {id(c) for x in 看.誰(b, '到') for c in self.本.說到.get((j, x), [])}:
                raise 不懂(f"{w['原字']} 給他的也算拿到，不會加")
            if w['原形'] != v['原形'] and (not ('詞網' in 義(看, b) and 義(看, b) == 義(料, a))):
                if 只有這件:
                    raise 不懂(f"還有 {w['原字']}，不是同一件事")
                continue
            誰做 = {id(c) for x in 看.誰(b, '主') if x != '空' for c in self.本.說到.get((j, x)) or self._認(看, j, x)}
            if 問主 and (not 誰做 & 問主):
                continue
            if 問主 and (not 誰做 <= 問主):
                raise 不懂('那件事是幾個人一起做的，只問其中一個')
            說過 |= 誰做
            if len(誰做) > 1 and 看.有字 & {'both', 'each', 'apiece'}:
                raise 不懂(f"{w['原字']}的是一人一份還是一起，看不出來")
            if 問到 and (not {id(c) for x in 看.誰(b, '到') for c in self.本.說到.get((j, x), [])} & 問到) or (問時 and (not 那時(看, b))):
                continue
            if 問時 and len(看.誰(b, '受')) > 1 and any(({*d['號們'].split('、')} <= {*看.誰(b, '時')} for d in 看.全部('並列'))):
                raise 不懂('好幾天、好幾個數，哪天是哪個還沒配')
            天們 = [r['依據'] for r in 看.角.get(b, []) if r['角色'] == '時']
            if 問時 and any((天們.count(介) > len(問時) for 介 in {*天們})):
                raise 不懂(f"{w['原字']} 的是那幾天一共，只問其中一天")
            for x in 看.誰(b, '受'):
                if (j, x) in self.做的數:
                    原, _, 幾個 = self.做的數[j, x]
                    if not 樣 and (原 == 名 or 是一種(原, 名)):
                        和.append(幾個)
                    continue
                if x not in 看.卡:
                    raise 不懂('那次做了幾個，看不出來')
                們 = self.本.說到.get((j, x), []) if 看.是代(x) else []
                原, 有樣 = (們[0].原, 們[0].樣) if len(們) == 1 else (self.本.原名(看, x), self.本.樣子(看, x))
                像 = True if 原 == 名 else 是一種(原, 名)
                if 像 is False:
                    continue
                幾 = [n['值'] for n in 看.數.get(x, []) if n['值'].isdigit() and n['怎麼跟'] in ('幾個', '其中', '省略')]
                if 像 is None or len(幾) != 1 or (樣 - 有樣 and (not 有樣)):
                    raise 不懂(f"那次{w['原字']}的 {原} 算不算、有幾個，看不出來")
                if 樣 <= 有樣:
                    和.append(int(幾[0]))
                    哪堆.append((next((f"{n['位']}@{j}" for n in 看.數[x] if n['值'] == 幾[0])), int(幾[0])))
        if len(問主) > 1 and 和 and 問主 - 說過:
            raise 不懂('問的人裡，有人那件事做了幾個沒說')
        有 = {址 for 址, _ in 哪堆}
        和 += [-n for 址, n in 哪堆 if self.裡面的.get(址) in 有]
        return sum(和) if 和 else None

    def 外面(self, c: 卡) -> list:
        上 = lambda y: y.在 if y.在 is not None or y.型 in ('人', '一群人', '地方') or y.走了 else y.主
        出, x = ([], 上(c))
        while x is not None and x not in 出:
            出.append(x)
            x = 上(x)
        return 出

    def _點(self, c: 卡):
        if c not in self.節 or c.每 is not None or self.表.基數(self.節[c]) != c.數:
            self.節[c] = self.表.每個(self._點(c.在), c.每, c.型, f'句{c.句}', c.名) if c.每 is not None else self.表.新(c.型, c.數, [], f'句{c.句}', c.名)
            for b, j in self.節.items():
                if b is not c:
                    self.表.標互斥(self.節[c], j)
        return self.節[c]

    def _獨(self, n: int) -> str:
        i = self.表.新('物品', n, [], '', '一份')
        for j in [j for j in self.表.節點 if self.表.節點[j]['名'] == '一份' and j != i]:
            self.表.標互斥(i, j)
        return i

    def _合(self, 們: list):
        全, 們 = (們, [c for c in 們 if c.數 != 0])
        if not 們:
            return 0
        和 = self.表.加總([self._點(c) for c in 們]) if len(們) > 1 else self.表.數(self._點(們[0]))
        if 和 is None:
            return None
        點 = self.表.新(們[0].型, 和, [], '', '合起來')
        for 候, n, _ in self.扣的:
            在內 = [c in 全 for c in 候]
            if not any(在內):
                continue
            if not all(在內):
                return None
            點 = self.表.排除(點, n)
            if self.表.數(點) is None:
                return -1
        return self.表.數(點)

    @staticmethod
    def _可能是那群的(她: 卡, 群: 卡) -> bool:
        import 補空格
        甲, 乙 = (補空格.性別(她.原), 補空格.性別(群.原))
        return None in (甲, 乙) or 甲 == 乙

    def 共(self, 問們: list, 哪, 一個=False, 剩=False) -> tuple:
        中, 不算, 叫 = ([], [], '、'.join((' '.join([*樣, 名]) for 名, 樣 in 問們)))
        if (一位 := next((x for x in 哪 or [] if x.是其中 and (not x.說了有幾個)), None)):
            return (None, 題目沒說(f"{一位.是其中.數} 個 {一位.是其中.原} 一共有幾個說了，{(一位.原 if 一位.人名 else '這一個')} 有幾個 {叫} 沒說"))
        if not 剩 and self.用過 & {名 for 名, _ in 問們}:
            return (None, '用過的碗這類東西還在，不能當成少掉')
        發現 = any((__import__('是誰的')._是壞的(f'{w} {c.原}') for c in self.本.卡們 if c.原 in self.只看過 for w in c.樣))
        if (剩 or 發現) and {名 for 名, _ in 問們} & {*self.只看過}:
            return (None, '一開始看過的那些沒有記進來')
        if (變 := next((f"{v['原字']} 過的還是不是 {樣}" for 樣 in {x for _, 樣們 in 問們 for x in 樣們} for j, _, v in self.做過 if (j, v['號']) not in self.換過樣 and v['情形'] == '發生' and 弄完的樣子.變不是(樣, v['原形'])), '')):
            return (None, f'{變}，這裡不會看')
        for 群 in [x for x in 哪 or [] if x.型 in ('人', '一群人') and (x.數 or 0) > 1]:
            if (她 := next((c.在 for c in self.本.卡們 if c.搬的 and c.在 is not None and c.在.人名 and (not c.在.是其中) and (群 not in self.外面(c)) and self._可能是那群的(c.在, 群)), None)):
                return (None, f'{她.原} 是不是那些 {群.原} 裡的，沒說')
        if any((x.型 == '人' and x.單 and (not x.人名) and (not x.是其中) and any((g.原 == x.原 and (g.數 or 0) > 1 and any((c.在 is g and c.每 is not None for c in self.本.卡們)) for g in self.本.卡們)) for x in 哪 or [])):
            return (None, '她也是那一群裡的一個，本來就有的這裡沒算')
        if any((x.是其中 in (哪 or []) and x.說了有幾個 for x in self.本.卡們)) and (self.扣的 or any((c.搬的 for c in self.本.卡們))):
            return (None, '她自己有幾個說了，後來又動過，一共的這裡沒算')

        def 算(c):
            們 = [self.本.算(c, 名, 樣) for 名, 樣 in 問們]
            return True if True in 們 else None if None in 們 else False
        for c in self.本.卡們:
            if c.是其中:
                continue
            外 = self.外面(c)
            if any((x.是其中 and x not in (哪 or []) for x in 外)) and (not c.搬的):
                continue
            到哪 = next((i for i, x in enumerate(外) if 哪 and x in 哪), len(外))
            if c.走了 or any((x.走了 for x in 外[:到哪])):
                continue
            if 哪 is not None:
                if not (卡在 := [x for x in 哪 if x in 外]):
                    continue
                隔 = 外[:外.index(卡在[0])]
                if any((x.型 == '人' for x in 隔)) and c.型 != '人':
                    if 算(c) is not False:
                        return (None, f'{c.原} 在人手上，算不算在裡面沒說')
                    continue
            if 剩 and 哪 is None and c.待過 and (c.待過[0] is not None) and (c.待過[0].型 != '容器') and 外 and (外[0].型 not in ('人', '一群人')) and (算(c) is not False):
                return (None, f'放進去的 {c.原} 算不算剩的，沒說')
            if 剩 and 哪 is None and any((x.待過 for x in [c, *外])) and any((x.型 in ('人', '一群人', '容器') for x in 外)) and (算(c) is not False):
                continue
            像 = 算(c)
            if 像 is None:
                return (None, f'{c.原} 算不算 {叫}，不知道')
            if 像:
                中.append(c)
            elif not any((x.原 == 名 for x in self.本.卡們 for 名, _ in 問們)):
                不算.append(c)
        裝著 = [c for c in 中 if c.型 not in ('人', '一群人') and (not any((c.原 == 名 for 名, _ in 問們))) and any((x.在 is c and x in 中 for x in self.本.卡們))]
        中 = [c for c in 中 if c not in 裝著]
        if 哪 and len(哪) == 1 and (哪[0].型 != '人') and (哪[0].主 is not None) and any((c.在 is 哪[0].主 and c.搬的 and (哪[0] not in c.待過) and (算(c) is not False) and (not c.走了) for c in self.本.卡們)):
            return (None, f'{哪[0].主.原} 又拿到的 {叫} 在不在裡面，沒說')
        if 剩 and 哪 and (len(哪) == 1) and 哪[0].不好說:
            別人的 = lambda c: c.走了 or any((x.走了 or (x is not 哪[0] and x.型 in ('人', '一群人')) for x in self.外面(c)))
            是的 = [c for c in self.本.卡們 if 算(c) is not False]
            if any(map(別人的, 是的)) and all((算(c) for c in 是的)) and any((哪[0] in [*c.待過, *self.外面(c)] or c.主 is 哪[0] for c in 是的)):
                n = self._合([c for c in 是的 if not 別人的(c)])
                return (None, f'{叫} 有幾個算不出來') if n is None or n < 0 else (n, '')
        if 哪 is not None and any((x.型 == '人' and x.不好說 for x in 哪)):
            return (None, '原來有幾個沒說')
        if (沒 := [名 for 名, 樣 in 問們 if not any((self.本.算(c, 名, 樣) for c in self.本.卡們))]):
            return (None, f'沒說過 {沒[0]}')
        if (像的 := [x for x in 不算 if any((x.型 == c.型 for c in 中)) and (not all((集合.一定不是(x.原, 名) or 是另一種(x, 名) or 名 in x.不是原 or (樣 and self.本.算(x, 名) is True) for 名, 樣 in 問們)))]):
            return (None, f'{像的[0].原} 算不算 {叫}，不確定')
        if (別 := [b for b in self.本.卡們 for c in 中 if c.每 is not None and b is not c.在 and (b.原 == c.在.原) and (not b.走了) and (not b.人名) and (哪 is None or b in 哪 or any((x in 哪 for x in self.外面(b)))) and ('empty' not in b.樣) and (not any((x.在 is b and 算(x) for x in self.本.卡們))) and (not any((b in x.待過 for x in self.本.卡們)))]):
            return (None, f"有 {別[0].數} 個 {' '.join([*別[0].樣, 別[0].原])} 裡面有幾個 {叫}，沒說")
        if not 中 and (not any((算(c) and (c.數 == 0 or (哪 is None and (c.走了 or any((x.走了 for x in self.外面(c))))) or (哪 and any((set(哪) & set(x.待過) for x in [c, *self.外面(c)])))) for c in self.本.卡們))):
            return (None, f'那裡的 {叫} 沒說過')
        if 剩 and (not any(((c.走了 or c.待過 or any((x.待過 for x in self.外面(c)))) and 算(c) or (算(c) and any((x.走了 for x in self.外面(c)))) for c in self.本.卡們))) and (not any((c in 中 for 候, _, _ in self.扣的 for c in 候))):
            return (None, f'問剩幾個 {叫}，可是沒有拿走 {叫}')
        if 一個:
            if any((c.每 is None or c.在 is not 哪[0] for c in 中)) or not 中 or any((c in 中 for 候, _, _ in self.扣的 for c in 候)):
                return (None, '每一個裡面是不是一樣多，沒說')
            return (self.表.加總([self._獨(c.每) for c in 中]) if len(中) > 1 else 中[0].每, '')
        n = self._合(中)
        return (None, f'{叫} 有幾個算不出來') if n is None or n < 0 else (n, '')
