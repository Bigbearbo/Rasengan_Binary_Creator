# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import re
import 事實_移轉
import 詞形
from 讀者寫行 import 字表
from 基本.查 import 動作是, 動作類, 是現金
from 事實_取分 import _底時 as 取分底時
from 事實種類 import 一種, 分不清, 沒做過, 登記, 是性質
_買, _賣 = (動作是('買'), 動作是('賣'))
_付錢 = 動作是('付錢')
_收錢 = 動作是('收錢')
_時綱 = '時間'
_費 = {'fee', 'tax', 'tip', 'shipping', 'postage', 'toll', 'fine', 'deposit', 'surcharge', 'delivery'}
_裡面 = {'物品', '未定', '人', '動物', '容器'}

def 哪天的字() -> set:
    from 讀者寫行 import 字表
    return {w.lower() for w in 字表()['哪天的字']}

def _晚的(甲: str, 乙: str) -> str:
    return max(甲, 乙, key=lambda t: int(t[1:]))

def _句號(號: str) -> int:
    return int(re.match('S(\\d+)', 號)[1])

def _動(源: list) -> str:
    return 源[4].split('·')[0]

def _同名(甲: str, 乙: str) -> bool:
    return 甲 == 乙 or 甲.endswith(' ' + 乙) or 甲.startswith(乙 + ' of ') or 乙.startswith(甲 + ' of ')

def _數得(有: str, 底: str) -> bool:
    return 有 == 底 or 有.startswith(底 + ' of ') or (有.endswith(' ' + 底) and (' of ' not in 有 or ' of ' in 底))

def _記(看) -> dict:
    if not hasattr(看, '率記'):
        看.率記 = {'拆開': set(), '有過': set(), '開': set()}
    return 看.率記

def _開(f) -> bool:
    return f[0] == '率' and len(f) > 8

def _方向(動詞: str):
    import 每句出事實
    r = 詞形.查動詞(動詞)
    表 = 每句出事實._方向()
    原 = r['原形'] if r else 動詞
    return 表.get(動詞) or 表.get(原) or {'save': '得', 'earn': '得'}.get(原)

@登記
class 率(一種):
    說每一個 = True
    名, 是事件, 看同問 = ('率', True, True)

    def 補(self, 空, f, 看):
        if 空['代號'] == f[4] and 空['缺'] == '誰或什麼':
            人們 = {x.號: x.多 for _, 們 in 看.帳.提到們 for x in 們 if x.類 in ('人', '動物')}
            if len(人們) > 1 or any(人們.values()):
                return (None, f"{空['原字'].split('@')[0]} 是人還是東西，沒說")
            for 句號, 們 in 看.帳.提到們[1:]:
                if (批 := sorted({x.號 for x in 們 if x.多 and x.類 not in ('人', '動物', '錢', '時間', '單位') and (x.號 != f[5])})):
                    return ('+'.join(批), f'句{句號} 說到的那一批')
        return None

    def 挑(self, 空, f, 候, 看):
        if 空['代號'] != f[4] or not 候 or (not 字表()['代名詞'].get(空['原字'].split('@')[0].lower(), {}).get('好幾個')) or any(('+' in h for h, _ in 候)):
            return 候

        def 是東西(h):
            return h in 看.帳.提過 and h != f[5] and 看.帳.提過[h].多 and (看.帳.提過[h].類 not in ('錢', '時間', '人', '動物'))
        號們, 件們 = ({h for h, _ in 候}, collections.defaultdict(set))
        for g in (看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] in ('移轉', '量')):
            for p, o in 看.帳格(g):
                件們[_句號(g[1]), p, _動(看.源們[g[1]])].update({o} if 是東西(o) and p != '外' else ())
        批們 = {tuple(sorted(們)) for 們 in 件們.values() if len(們) > 1 and 們 & 號們}
        return [('+'.join(next(iter(批們))), '同一句一起說到的那一批')] if len(批們) == 1 and 號們 <= {*next(iter(批們))} | {h for h in 號們 if not 是東西(h)} else 候

    def 變成(self, f, 看):
        if '+' in str(f[4]) and (not 看.問):
            if str(f[3])[:1].isdigit():
                raise 分不清('好幾樣東西合起來的錢，各多少沒說')
            出 = [[f[0], f'{f[1]}.{i}' if i else f[1], f[2], f"裡{f[1][1:].replace('.', '0')}0{i}批" if i else f[3], 底, *f[5:]] for i, 底 in enumerate(f[4].split('+'))]
            for g in 出[1:]:
                看.抄來源(f, g, 看.角色(f))
            return 出
        if 看.問 or _開(f) or ['性質', '上限'] in f:
            return [f]
        import 描述入口 as 入
        import 螺旋語 as 語
        import 拆價
        import 補空格
        號, t, 總, 底, 物, 每 = f[1:7]

        def 名(o):
            return 看.提過[o].字.lower() if o in 看.提過 else ''

        def 說(g):
            return (g[4], g[5]) if g[0] == '量' else (g[5], g[6])
        import 是誰的
        表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if not {'x', '-x'} & {str(x) for x in g}]
        表 = [是誰的.從哪拿(g, 表, 看) if g[0] == '移轉' else g for g in 表]
        if str(總)[:1] not in '0123456789' and any((g[0] == '量' and g[4] == 底 and (str(g[5]) == '1') for g in 表)) and any((x.號 == 底 and x.多 for n, 們 in 看.帳.提到們 if n == int(f[1][1:].split('.')[0]) for x in 們)):
            raise 分不清(f'前面只說一個 {看.叫(底)}，這裡說好幾個，一共幾個沒說')
        有們 = [g for g in 表 if g[0] in ('量', '移轉') and _數得(名(說(g)[0]), 名(底))]
        if (哪種 := self.說的是哪種(f, 看, {p for g in 有們 for p in g[3:4 if g[0] == '量' else 5]})):
            有們 = [g for g in 有們 if ' of ' not in 名(說(g)[0]) or any((_數得(名(說(g)[0]).split(' of ')[-1], w) for w in 哪種))]
        if (正 := [g for g in 有們 if 說(g)[0] == 底]):
            種們 = {名(說(g)[0]).removeprefix(名(底) + ' of ') for g in 有們 if 名(說(g)[0]).startswith(名(底) + ' of ')}
            if 種們 - {名(物)}:
                raise 分不清(f'{名(底)} 有好幾種，不知道是不是都算')
            有們 = 有們 if 種們 else 正
        if len(有們) == 1 and str(說(有們[0])[1]) == '1' and (名(說(有們[0])[0]) != 名(底) or 看.提過[物].類 != '錢') and any((格 == '底' and w.lower() != (詞形.幹(w.lower()) or w.lower()) for 格, _, w in 入._文們(看.源們[f[1]]))):
            raise 分不清(f'{名(底)} 有好幾個，題目只說了 1 個 {名(說(有們[0])[0])}')
        本, 配對 = ([], False)
        if any((int(d['號']) == _句號(號) and f'{拆價.價}=' in d['補的'] for d in 語.取欄(看.帳.行們, '拆'))):
            價句們 = {int(d['號']) for d in 語.取欄(看.帳.行們, '拆') if f'{拆價.價}=' in d['補的']}
            n = _句號(號) - 1
            while n in 價句們:
                n -= 1
            原 = next((d['原句'] for d in 語.取欄(看.帳.行們, '拆') if int(d['號']) == _句號(號)))
            同 = {n, *(int(d['號']) for d in 語.取欄(看.帳.行們, '拆') if d['原句'] == 原 and int(d['號']) < _句號(號))}
            本 = [g for g in 有們 if _句號(g[1]) in 同][-1:] or [g for g in 表 if g[0] == '取分' and _數得(名(g[5]), 名(底)) and (_句號(g[1]) in 同)][-1:]
            拆的 = [d for d in 語.取欄(看.帳.行們, '拆') if d['原句'] == 原]
            段們, 價段 = ({n, *(int(d['號']) for d in 拆的)} - 價句們, {int(d['號']) for d in 拆的} & 價句們)
            件們 = [g for g in 有們 if _句號(g[1]) in 段們]
            價們 = [g[1] for g in 表 if g[0] == '率' and _句號(g[1]) in 價段 and _同名(名(g[4]), 名(底)) and (g[5] == 物)]
            if len(件們) > 1 and len(件們) == len(價們):
                本, 配對 = ([件們[價們.index(號)]], True)
            elif len(件們) > 1 and len(價們) > 1:
                raise 分不清(f'{名(底)} 說了 {len(件們)} 次、每個多少說了 {len(價們)} 次，配不起來')
        elif 看.提過[物].類 == '錢' and 看.角色(f) == '每一個' and (len((同句 := [g for g in 表 if g[0] in ('移轉', '取分') and _句號(g[1]) == _句號(號) and (_動(看.源們[g[1]]) in _買 | _賣) and _數得(名(g[5]), 名(底))])) == 1):
            本 = 同句
        做 = 看.角色(f).split('·')[1:]
        if not 做 and self.是現金的面額(f, 有們, 看):
            做 = ['裝']
        if 做 and 看.提過[物].類 != '錢' and (動作類(做[0]) in ('用掉', '交出去', '用錢換出去')):
            raise 分不清(f'每個 {名(底)} {做[0]} 掉 {每} 個，還不會減')
        裝錢 = 做 == ['裝']
        if (看.提過[物].類 in _裡面 or 裝錢) and 看.提過[底].類 not in ('錢', _時綱, '人', '動物') and 有們 and (物 != 底) and (裝錢 or not 做):
            全 = 有們
            有們 = 本 if 配對 else self.這一次的(f, 有們, 表, 名, 看)
            種 = {str(g[6]) for g in 表 if g[0] == '率' and _同名(名(g[4]), 名(底)) and (g[5] == 物) and (看.源們[g[1]][4] == 看.角色(f)) and (['性質', '上限'] not in g)}
            人們 = {p for g in 有們 for p in g[3:4 if g[0] == '量' else 5]} - {'外', '那裡'}
            if len(種) > 1 and any((g[0] == '移轉' and (g[3] in 人們 or (配對 and g[4] in 人們 and (_句號(g[1]) > _句號(號)))) for g in 全)):
                raise 分不清(f'{名(底)} 有好幾種，動的是哪一種沒說')
            _記(看)['開'].add(f[1])
            if not 有們:
                return []
            出 = []
            for i, g in enumerate(有們):
                份 = f"裡{號[1:].replace('.', '0')}0{i}"
                出.append(['率', f'{號}.{i}' if i else 號, t, 總 if not i else 份, 說(g)[1], 物, 每, 底, g[1]])
                甲 = [g[0], f'{g[1]}裡{_句號(號)}' + ('' if 號.endswith('.1') else '之' + 號.partition('.')[2]), g[2], *((g[3], 物) if g[0] == '量' else (g[3], g[4], 物)), 出[-1][3], *(x for x in g if 是性質(x) and x[1] in ('每個', '共幾個'))]
                看.抄來源(g, 甲, _動(看.源們[g[1]]))
                出.append(甲)
            _記(看)['拆開'].update({底, *(說(g)[0] for g in 有們)})
            import 事實_量
            講過 = {格 for g in 表 if g[0] not in ('移轉', '取分') and (not 事實_量.散的(g, 看)) for 格 in 看.帳格(g)}
            有盒 = {(g[3], 物) for g in 出 if g[0] == '量'}
            for k, g in enumerate(list(出)):
                if g[0] == '移轉':
                    for p, o in 看.帳格(g):
                        if (p, o) not in 講過 | 有盒 and p not in ('外', g[3]) and ('+' not in p):
                            出.append(['量', f'{g[1]}起{len(出)}', 't0', p, o, '0'])
                            看.抄來源(f, 出[-1], '起始0', '起初')
                            講過.add((p, o))
                    講過.add((g[3], g[5]))
                elif g[0] == '量':
                    if (g[3], g[4]) in 講過 | _記(看)['有過']:
                        if g[3] == '外':
                            raise 分不清(f'{名(物)} 有散的，又有裝在 {名(底)} 裡的，是不是同一批沒說')
                        if 號.endswith('每') and g[2] == 't0':
                            散 = next((x for x in 表 if x[0] == '量' and tuple(x[3:5]) == (g[3], g[4]) and ('裡' not in x[1])), None)
                            if 散 and (not {字.lower() for x in 有們 for 格, _, 字 in 看.文們(x) if 格 == '依'} & {*入.字表()['又一次的字']}):
                                raise 分不清(f'{看.叫(g[3])} 有 {散[5]} 個 {名(物)}，包不包含 {名(底)} 裡的，沒說')
                            出[k] = [*g[:4], 事實_量.另記(物, 看, '另'), g[5]]
                            看.抄來源(g, 出[k], 看.角色(g))
                            continue
                        出[k] = ['移轉', g[1], g[2] if g[2] != 't0' else 't1', '外', g[3], g[4], g[5]]
                    _記(看)['有過'].add((g[3], g[4]))
            return 出
        if not 本 and 有們 and (泛 := [g for g in 表 if g[0] in ('量', '移轉') and g not in 有們 and 名(底).startswith(名(說(g)[0]) + ' of ')]):
            有們 = 有們 + 泛
        if not 本 and len(有們) > 1 and (次們 := self.每一次都是這個價(f, 有們, 表, 名, 看)):
            出 = []
            for i, g in enumerate(次們):
                尾, 份錢 = (f'.{i}' if i else '', f"未{號[1:].replace('.', '0')}次{i}" if i else 總)
                出.append(['率', 號 + 尾, t, 份錢, 說(g)[1], 物, 每, 底, g[1]])
                買 = _動(看.源們[g[1]]) in _買
                出.append(['移轉', 號 + 尾 + '錢', _晚的(t, g[2]), *((g[4], '外') if 買 else ('外', g[3])), 物, 份錢])
                看.抄來源(g, 出[-1], '付' if 買 else '收')
            return 出
        if not 本 and len(有們) > 1 and (self.說了價錢沒人買(f, 有們, 看) or self.問的不是錢(f, 有們, 看)):
            return []
        if not 本 and len(有們) > 1:
            raise 分不清(f'{名(底)} 講了 {len(有們)} 次，不知道是哪幾個')
        件 = (本 or 有們 or [None])[0]
        if 件 and 件[0] == '移轉' and (件[6] == '全部'):
            件 = ['取分', *件[1:6], '1', '現在']
        份 = 件 if 件 and 件[0] == '取分' else None
        個 = 說(件)[1] if 件 and (not 份) else f"未{號[1:].replace('.', '0')}"
        出 = [['率', 號, t, 總, 個, 物, 每, 底, 件[1] if 件 else '', *([['份', 份[3], 份[5], 份[6], str(取分底時(int(份[2][1:]), 份[7]))]] if 份 else [])]]
        if 份 and 份[3] != '外':
            格 = (份[3], 份[5])
            說過 = any((g[0] != '移轉' and 格 in 看.帳格(g) for g in 表 if g[0] != '取分'))
            拿到 = any((g[0] == '移轉' and (g[4], g[5]) == 格 and (int(g[2][1:]) < int(份[2][1:])) for g in 表))
            if not 說過 and 拿到 and (格 not in _記(看)['有過']):
                出.append(['量', 號 + '起0', 't0', *格, '0'])
                看.抄來源(f, 出[-1], '起始0', '起初')
                _記(看)['有過'].add(格)
        if 件 and 件[0] in ('移轉', '取分') and (看.提過[物].類 == '錢'):
            動 = _動(看.源們[件[1]])
            if 動 in _買 | _賣 or (動 == 'get' and 本):
                出.append(['移轉', 號 + '錢', _晚的(t, 件[2]), 件[4], 件[3], 物, 總])
                看.抄來源(件, 出[-1], '收' if 動 in _賣 else '付')
        elif 件 and 看.提過.get(底) and (看.提過[底].類 == _時綱):
            依 = [(p, w) for 格, p, w in 看.文們(f) if 格 == '依']
            提到 = next((們 for n, 們 in 看.帳.提到們 if n == _句號(號)))
            人 = next((x.號 for x in 提到 if any((p == x.位 for p, _ in 依)) and x.類 in ('人', '組織', '動物')), None)
            if 人 is None and (代 := next(((p, w) for p, w in 依 if w.lower() in ('he', 'she', 'they', 'it')), None)):
                空 = {'原字': f'{代[1]}@{代[0]}', '缺': '人', '角': '主'}
                候 = 補空格.分類別(空, 補空格.找人([(n, 們) for n, 們 in 看.帳.提到們 if n < _句號(號)]), 看.帳.提過)
                人 = 候[0][0] if len(候) == 1 else None
            向 = next((v for _, w in 依 if (v := _方向(w.lower()))), None)
            if 人 and 向 in ('得', '失'):
                出.append(['移轉', 號 + '次', t, *(('外', 人) if 向 == '得' else (人, '外')), 物, 總])
                看.抄來源(f, 出[-1], next((r['原形'] for _, w in 依 if (r := 詞形.查動詞(w.lower()))), '每'))
        return 出

    def 說的是哪種(self, f, 看, 做事的) -> list:
        from 基本 import 查
        if 看.提過.get(f[4]) is None or 看.提過[f[4]].類 != '單位' or 看.角色(f) != '每一個':
            return []
        依位 = {p for 格, p, _ in 看.文們(f) if 格 == '依'}
        們 = next((們 for n, 們 in 看.帳.提到們 if n == _句號(f[1])), [])
        if (頭 := next((w for 格, p, w in 看.文們(f) if 格 == '依' and p == 0 and (w.lower() not in 查.用處的字('每一個'))), '')) and (not any((x.位 == 0 for x in 們))):
            return [頭.lower()]
        return [x.字.lower() for x in 們 if x.位 in 依位 and x.號 not in {f[4], f[5], *做事的} and (x.類 not in ('錢', '單位', _時綱))]

    @staticmethod
    def 跟錢沒關係(g, 看) -> bool:
        return g[0] == '量' or (g[0] == '移轉' and ('外' not in g[3:5] and '全部' not in g or (g[4] == '外' and 動作類(_動(看.源們[g[1]])) in ('用掉', '交出去'))))

    def 說了價錢沒人買(self, f, 有們, 看) -> bool:
        return 看.提過[f[5]].類 == '錢' and 看.角色(f) == '每一個' and all((self.跟錢沒關係(g, 看) and _動(看.源們[g[1]]) not in _買 | _賣 for g in 有們))

    def 問的不是錢(self, f, 有們, 看) -> bool:
        問 = 事實_移轉._問的(看)
        物們 = [o for _, o in 看.帳格(問)] if 問 and 問[0] in ('量', '移轉') else []
        return bool(物們) and 看.提過[f[5]].類 == '錢' and all((o in 看.提過 and 看.提過[o].類 != '錢' for o in 物們)) and all((re.fullmatch('[\\d./]+', str(g[5] if g[0] == '量' else g[6])) for g in 有們))

    def 每一次都是這個價(self, f, 有們, 表, 名, 看) -> list:
        if 看.提過[f[5]].類 != '錢' or 看.角色(f) != '每一個':
            return []
        if any((g[0] == '率' and g[1] != f[1] and (g[5] == f[5]) and (_同名(名(g[4]), 名(f[4])) or _數得(名(g[4]), 名(f[4]))) for g in 表)):
            return []
        成 = [g for g in 有們 if g[0] == '移轉' and g[6] != '全部' and (_動(看.源們[g[1]]) in _買 and g[3] == '外' or (_動(看.源們[g[1]]) in _賣 and g[4] == '外'))]
        買家, 賣家 = ({g[4] for g in 成 if g[3] == '外'}, {g[3] for g in 成 if g[4] == '外'})
        別的 = [g for g in 有們 if g not in 成 and (not self.跟錢沒關係(g, 看))]
        return 成 if 成 and (not 別的) and (not 買家 & 賣家) else []

    def 是現金的面額(self, f, 有們, 看) -> bool:
        from 事實_移轉 import _問的
        要 = _問的(看)
        return bool(要) and 要[0] == '量' and any((o == f[5] for _, o in 看.帳格(要))) and (f[4] in 看.提過) and 是現金(詞形.幹(看.提過[f[4]].字.lower().split()[-1]) or 看.提過[f[4]].字.lower().split()[-1]) and (not any((g[0] == '移轉' and _動(看.源們[g[1]]) in _買 | _賣 for g in 有們)))

    def 這一次的(self, f, 有們, 表, 名, 看) -> list:
        同 = [g for g in 表 if g[0] == '率' and _同名(名(g[4]), 名(f[4])) and (g[5] == f[5]) and (['性質', '上限'] not in g) and (看.源們[g[1]][4] == 看.角色(f))]
        if len({('' if re.fullmatch('空\\d+|k\\d+', str(g[3])) else g[3], str(g[6])) for g in 同}) <= 1:
            return 有們 if not 同 or 同[0][1] == f[1] else []
        i = next((k for k, g in enumerate(同) if g[1] == f[1]))
        上, 這 = (_句號(同[i - 1][1]) if i else -1, _句號(f[1]))
        末 = i == len(同) - 1
        中 = [g for g in 有們 if 上 < _句號(g[1]) and (_句號(g[1]) <= 這 or 末)]
        if not 中:
            raise 分不清(f'{名(f[4])} 裡有幾個講了兩種')
        return 中

    def 整理(self, 事們, 要, 看):
        import 換成元
        事們 = 換成元.換(事們, 要, 看)
        開 = _記(看)['拆開']
        問們 = {o for _, o in 看.帳格(要) if o in 看.提過}
        if any((看.提過[o].類 == '錢' for o in 問們)):
            return (事們, 要)
        if not 開 or not 問們 or 問們 & 開 or any((看.叫(o).lower().startswith(看.叫(問).lower() + ' of ') for o in 開 for 問 in 問們)):
            return (事們, 要)
        return ([g for g in 事們 if not (g[0] in ('量', '移轉') and (g[4] if g[0] == '量' else g[5]) in 開)], 要)

    def 沒算到(self, f, 要, 看):
        問錢 = any((o in 看.提過 and 看.提過[o].類 == '錢' for _, o in 看.帳格(要)))
        import 拆價
        import 螺旋語 as 語
        n = _句號(f[1])
        同 = {n, n - 1} if any((int(d['號']) == n and f'{拆價.價}=' in d['補的'] for d in 語.取欄(看.帳.行們, '拆'))) else {n}
        if 問錢 and '裝' not in 看.源們[f[1]][4] and (f[5] in 看.提過) and (看.提過[f[5]].類 == '錢') and (給 := next((g for g in 看.事們 if g[0] == '移轉' and _句號(g[1]) in 同 and (_動(看.源們[g[1]]) not in _買 | _賣 | {'get'}) and 看.提過.get(g[5]) and (看.提過[g[5]].類 != '錢') and ('裡' not in g[1])), None)):
            return f'{_動(看.源們[給[1]])} 的那句寫了多少錢，誰付的沒記到'
        if 問錢 and f[5] in 看.提過 and (看.提過[f[5]].類 == '錢') and any((_開(r) and r[1] == f[1] and (g[1] == r[8]) and (g[0] == '移轉') and (g[3] == '外') and (_動(看.源們[g[1]]) == 'get') and (f[1] + '錢' not in [x[1] for x in 看.事們]) for r in 看.事們 for g in 看.事們)):
            return '拿到的東西有價錢，是不是買的沒說'
        if 要[0] not in ('量', '加總', '比較', '移轉') or f[5] not in 看.提過 or ['性質', '上限'] in f:
            return None
        格們 = 看.帳格(要)
        if '裝' in 看.源們[f[1]][4] and 看.提過[f[5]].類 == '錢' and any((o == f[4] for _, o in 格們)) and any((g[0] in ('移轉', '找錢') and '裡' not in g[1] and {*g[3:5]} & {p for p, _ in 格們} and (g[5] == f[5] or g[0] == '找錢') for g in 看.事們)):
            return f'花了錢以後還有幾張 {看.叫(f[4])}，沒說'
        if 看.源們[f[1]][4] == '每一個·裝' and f[1] not in _記(看)['開'] and any((o in 看.提過 and 看.提過[o].類 == '錢' for _, o in 看.帳格(要))):
            return f'每個 {看.叫(f[4])} 裝的 {看.叫(f[5])} 沒算進去'
        if 看.提過[f[5]].類 not in _裡面 and (not (看.提過[f[5]].類 == '單位' and f[4] in 看.提過 and (看.提過[f[4]].類 in ('容器', '物品')))):
            return None
        import 詞形
        字們 = {詞形.幹(w) or w for w in 看.叫(f[5]).lower().split()}
        if not any(((w := 看.叫(o).lower().split()[-1]) and (詞形.幹(w) or w) in 字們 for _, o in 看.帳格(要) if o in 看.提過)):
            return None
        開的 = next((g for g in 看.事們 if _開(g) and g[1] == f[1]), None)
        if 開的 and (not 開的[8]):
            return f'每個 {看.叫(f[4])} 有幾個 {看.叫(f[5])} 說了，沒說有幾個 {看.叫(f[4])}'
        if f[1] not in _記(看)['開'] and 看.提過[f[5]].類 in _裡面 and (看.提過[f[4]].類 != _時綱) and (not any((_句號(g[1]) == _句號(f[1]) for g in 看.事們 if g[0] == '移轉'))):
            return f'每個 {看.叫(f[4])} 的 {看.叫(f[5])} 沒算進去'
        裝 = next((g for g in 看.帳.事實 if 開的 and g[1] == 開的[8] and (g[0] == '量')), None)
        主們 = {p for p, _ in 看.帳格(要)}
        if 裝 and 看.帳.填.get(裝[3]) == '那裡' and (not 主們 & {'外', '那裡'}) and any((看.提過[p].類 in ('容器', '物品') for p in 主們 if p in 看.提過)):
            return f"{看.叫(f[4])} 裡的 {看.叫(f[5])} 是不是從 {'、'.join(map(看.叫, 主們))} 來的，沒說"
        return None

    def _答(self, 要, 事們, 看):
        問提到 = [x.號 for x in 看.帳.提到們[0][1]]
        return self.代答([str(x) if not isinstance(x, list) else x for x in 要], 看.同問, 問提到, 事們, 看)

    def 接手(self, 要, 事們, 看):
        return 要[0] != '總價' and self._答(要, 事們, 看) is not None

    def 代答(self, 要, 旁, 問提到, 事們, 看):
        率們 = [f for f in 事們 if _開(f) and 看.源們[f[1].split('.')[0] + '.' + f[1].split('.')[1]][4] != '每一個·裝']
        if 要[0] == '移轉' and 看.源們[要[1]][4].startswith('整筆·'):
            return self.問整筆(看.源們[要[1]][4].split('·')[1], 事們, 率們, lambda o: 看.叫(o), 看)
        問手上 = 要[0] == '量' and 要[2] != 't0' and (要[4] in 看.提過) and (看.提過[要[4]].類 == '錢')
        if not (率們 or 問手上 or any((看.源們[g[1]][4].endswith('·合') for g in 事們 if g[1] in 看.源們))) or 要[0] not in ('量', '移轉', '率'):
            return None

        def 名(o):
            return 看.提過[o].字.lower() if o in 看.提過 else ''
        if 要[0] == '率':
            return self.問率(要, 旁, 率們, 名, 看)
        物 = 要[4] if 要[0] == '量' else 要[5]
        if 物 not in 看.提過:
            return None
        if 看.提過[物].類 == '錢':
            return self.問錢(要, 物, 問提到, 事們, 率們, 名, 看)
        人 = 要[3] if 要[0] == '量' else 要[4] if 要[3] == '外' else 要[3]
        袋 = [o for f in 事們 for p, o in 看.帳格(f) if p == 人 and ' of ' not in 名(物) and 名(o).startswith(名(物) + ' of ')]
        if 袋 and (not any((p == 人 and o == 物 for f in 事們 for p, o in 看.帳格(f)))):
            if 要[0] == '量':
                return 看.加起來([(人, o) for o in dict.fromkeys(袋)])
            中 = [f for f in 看.搬的們() if f[3:5] == 要[3:5] and f[5] in 袋 and (看.動詞(f) == 看.動詞(要))]
            return (' + '.join((看.那筆的數(f) for f in 中)), '') if 中 else None
        if 看.提過[物].類 in _裡面 and ' of ' not in 名(物):
            主們 = {p for f in 事們 for p, o in 看.帳格(f) if o == 物}
            if 要[0] == '量' and 人 in ('外', '那裡') and (len(主們) == 1) and (not {'外', '那裡'} & 主們):
                return 看.加起來([(*主們, 物)])
            return None
        直接 = any((o in 看.同類(物, [o]) and (要[0] == '量' or f[0] == '移轉') for f in 事們 for p, o in 看.帳格(f) if p == 人))
        中 = []
        for f in 率們:
            甲, 乙, 裝 = (名(f[5]), 名(物), 名(f[7]).split(' of ')[1:])
            if not (_同名(甲, 乙) and (' of ' not in 乙 or ' of ' in 甲) or (裝 and 乙 == f'{甲} of {裝[0]}')) or f[7] == 物 or f[1].endswith('每'):
                continue
            件 = next((g for g in 事們 if g[1] == f[8]), None)
            if 件 is None or 看.提過[f[7]].類 == _時綱 or (人 not in ('外', '那裡') and 人 not in 件[3:5]) or (要[0] == '移轉' and (件[0] != '移轉' or (件[3] == '外') != (要[3] == '外'))):
                continue
            中.append((f, 件))
        if not 中:
            return None
        if 直接:
            return (None, f'{名(物)} 有散的，又有裝在 {名(中[0][0][7])} 裡的，還不會合起來')
        if 要[0] == '量' and any((g[0] == '移轉' and g[1] != 件[1] and _數得(名(g[5]), 名(f[7])) for f, 件 in 中 for g in 事們)):
            return (None, f'{名(中[0][0][7])} 動過，裡面的要重算')
        return (' + '.join((str(f[3]) for f, _ in 中)), '')

    def 問率(self, 要, 旁, 率們, 名, 看):
        總, 底, 物, 每 = 要[3:7]
        幾 = next((g[5] for g in 旁 if g[0] == '量' and g[4] == 底), None)

        def 不是同一個(f):
            論個 = 幾 or (f[1] in 看.源們 and next((w for 格, _, w in 看.文們(f) if 格 == '底'), '').lower() != 名(f[7]) and (not any((x.號 == 底 and x.多 for x in 看.帳.提到們[0][1]))))
            return 論個 and ' of ' in 名(f[7]) and (' of ' not in 名(底)) and (not _數得(名(f[7]), 名(底)))
        中 = [f for f in 率們 if _同名(名(f[7]), 名(底)) and f[5] == 物 and (not 不是同一個(f))]
        if not 中:
            return None
        if len(中) != 1:
            return (None, f'{名(底)} 的 {名(物)}：表上有 {len(中)} 個，不知道問哪一個')
        f = 中[0]
        if 每 == 'x':
            return (f'({f[6]})', '')
        if 幾:
            return (f'({幾} * {f[6]})', '')
        return (f'({f[3]})', '')

    def 費們(self, 價們, 錢們, 名):
        用過 = {g[1] for g in 錢們}
        return [f for f in 價們 if f[1] + '錢' not in 用過 and 名(f[7]).lower().split()[-1] in _費 and re.match('未', str(f[4]))]

    def 買了錢(self, 事們, 看):
        if any((g[0] in ('移轉', '取分') and (not g[1].endswith('錢')) and ('裡' not in g[1]) and (g[5] in 看.提過) and (看.提過[g[5]].類 == '錢') and (_動(看.源們[g[1]]) in _買) for g in 事們)):
            return '買了什麼沒認出來'

    def 問整筆(self, 義, 事們, 率們, 名, 看):
        if (因 := self.買了錢(事們, 看)):
            return (None, 因)
        錢們 = [g for g in 事們 if g[0] == '移轉' and g[5] in 看.提過 and (看.提過[g[5]].類 == '錢')]
        價們 = [f for f in 率們 if f[5] in 看.提過 and 看.提過[f[5]].類 == '錢']
        付 = [g for g in 錢們 if g[4] == '外' and g[3] != '外' and (_動(看.源們[g[1]]) in _付錢)]
        收 = [g for g in 錢們 if g[3] == '外' and g[4] != '外' and (_動(看.源們[g[1]]) in _收錢)]
        折 = [g for g in 錢們 if _動(看.源們[g[1]]) == '折']
        人們 = {p for g in 付 + 收 + 折 for p in g[3:5] if p != '外'}
        if len(人們) > 1:
            return (None, '買賣的不只一個人，總共是誰的沒說')
        if len(付) + len(收) + len(折) < len(錢們) or any((g[0] == '取分' and g[5] in 看.提過 and (看.提過[g[5]].類 == '錢') for g in 事們)):
            return (None, '有一筆錢不知道是付的還是收的')
        用過 = {g[1] for g in 錢們}
        費 = self.費們(價們, 錢們, 名)
        if 費 and 義 != '花':
            return (None, f'{名(費[0][7])} 是誰付的沒說')
        if (掛 := next((f for f in 價們 if f not in 費 and f[1] + '錢' not in 用過 and (錢們 or re.match('未', str(f[4])))), None)):
            return (None, f'{名(掛[7])} 的價錢沒算進去')
        合 = {_句號(g[1]) for g in 錢們 if 看.源們[g[1]][4].split('·')[1:2] == ['合']}
        有價 = {f[8] for f in 價們}
        for g in 事們:
            if g[0] in ('移轉', '取分') and '外' in g[3:5] and (g not in 錢們) and ('裡' not in g[1]) and (_動(看.源們[g[1]]) in (_買 if 義 == '花' else _賣 if 義 == '收' else _買 | _賣)) and (g[1] not in 有價) and (_句號(g[1]) not in 合):
                return (None, f'{名(g[5])} 多少錢沒說')

        def 加(們):
            return ' + '.join((f'({g[6]})' for g in 們))
        if 義 == '賺':
            return (加(收) + ''.join((f' - ({g[6]})' for g in 付)) + ''.join((f' + ({g[6]})' for g in 折)), '') if 付 and 收 else (None, '要有買的錢和賣的錢才知道賺多少')
        if 義 == '收':
            return (加(收), '') if 收 else (None, '表上沒有收錢')
        if 付:
            return (加(付) + ''.join((f' + ({f[6]})' for f in 費)) + ''.join((f' - ({g[6]})' for g in 折)), '')
        if 費:
            return (None, f'{名(費[0][7])} 是誰付的沒說')
        if 收 and (not 折):
            return (加(收), '')
        if 價們 and (not 錢們):
            return (' + '.join((f'({f[3]})' for f in 價們)), '')
        return (None, '表上沒有付錢')

    def 問錢(self, 要, 物, 問提到, 事們, 率們, 名, 看):
        if 要[0] == '移轉' and '+' in f'{要[3]}{要[4]}':
            式們 = []
            for p in (要[3] if '+' in 要[3] else 要[4]).split('+'):
                各 = self.問錢([p if '+' in str(x) else x for x in 要], 物, [o for o in 問提到 if o not in 要[3].split('+') + 要[4].split('+')], 事們, 率們, 名, 看)
                if 各 is None or not 各[0]:
                    return (None, 各[1] if 各 else f'表上沒有 {看.叫(p)} 的錢進出')
                式們.append(f'({各[0]})')
            return (' + '.join(式們), '')
        if (因 := self.買了錢(事們, 看)):
            return (None, 因)
        價們 = [f for f in 率們 if f[5] == 物]
        錢們 = [g for g in 事們 if g[0] == '移轉' and g[5] == 物]
        if (掛 := next((f for f in 價們 if 看.提過[f[7]].類 == _時綱 and (not any((g[1] == f[1] + '次' for g in 錢們)))), None)):
            return (None, f'每 {名(掛[7])} 多少錢，還沒記到誰的帳上')
        人 = 要[3] if 要[3] != '外' else 要[4]

        def 換手(動們, 來, 去):
            return [g for g in 事們 if g[0] in ('移轉', '取分') and (g[3], g[4]) == (來, 去) and 看.提過.get(g[5]) and (看.提過[g[5]].類 != '錢') and ('裡' not in g[1]) and (_動(看.源們[g[1]]) in 動們)]
        買 = [g for g in 事們 if g[0] in ('移轉', '取分') and 看.提過.get(g[5]) and (看.提過[g[5]].類 != '錢') and ('裡' not in g[1]) and (_動(看.源們[g[1]]) in _買 | _賣) and (要[0] == '量' and 人 in g[3:5] or (要[4] == '外' and g[4] == 人) or (要[3] == '外' and g[3] == 人))]
        點 = [o for o in 問提到 if o != 物 and o not in 要[3:5] and (看.提過[o].類 not in ('錢', _時綱)) and (not 看.提過[o].字[0].isupper()) and (看.提過[o].字.lower() not in ('total', 'all')) and (看.提過[o].字.lower().split()[-1] not in 哪天的字())] if 要[0] == '移轉' else []
        if 要[0] == '移轉' and 要[3] in 看.提過 and any((f[7] == 要[3] for f in 價們)):
            點.append(要[3])
        if 點:
            誰的 = {g[1]: g[3:5] for g in 事們 if g[0] in ('移轉', '取分')}
            我 = 人 if 人 not in 點 else 要[4]

            def 對頭(號):
                return 號 not in 誰的 or 誰的[號][1 if 要[4] == '外' else 0] == 我
            中 = [f for o in 點 for f in 價們 if _同名(名(f[7]), 名(o)) and 對頭(f[8])]
            if 中 and (缺 := next((o for o in 點 if not any((_同名(名(f[7]), 名(o)) for f in 價們))), None)):
                return (None, f'{名(缺)} 花了多少，還不會跟別樣加起來')
            if 中 and (日 := 看.哪天(要)):
                天 = [看.哪天(next((x for x in 看.帳.事實 if x[1] == f[8]), f)) for f in 中]
                if not all(天):
                    return (None, '有一筆錢沒說是哪一天的')
                中 = [f for f, d in zip(中, 天) if d & 日]
            return (' + '.join((str(f[3]) for f in 中)), '') if 中 else (None, f'{名(點[0])} 多少錢，表上沒有')
        合 = {_句號(g[1]) for g in 錢們 if 看.源們[g[1]][4].split('·')[1:2] == ['合']}
        if (漏 := next((g for g in 買 if not any((f[8] == g[1] for f in 價們)) and _句號(g[1]) not in 合), None)):

            def 時(g):
                return int(g[2][1:])
            交代 = any((g[0] == '量' and g[4] == 物 and (g[3] == 人) and (時(g) > 0) and (時(g) >= 時(漏)) or (g[0] in ('移轉', '取分') and g[5] == 物 and (人 in g[3:5]) and (時(g) >= 時(漏)) and (_動(看.源們[g[1]]) in _付錢 | _收錢) and (not g[1].endswith('錢'))) for g in 事們))
            if 價們 or 合 or (要[0] == '量' and (not 交代)):
                return (None, f'{名(漏[5])} 多少錢沒說')
        費 = self.費們(價們, 錢們, 名)
        付過 = {g[3] for g in 錢們 if g[4] == '外' and _動(看.源們[g[1]]) in _付錢}
        if 費 and (要[0] != '移轉' or 要[4] != '外' or 付過 != {人}):
            return (None, f'{名(費[0][7])} 是誰付的、付了沒，沒說')
        if 要[0] != '移轉' or (not 合 and (not any((g[1].endswith('錢') for g in 錢們)))):
            return None
        出去 = 要[4] == '外'
        組 = _付錢 if 出去 else _收錢
        if _動(看.源們[要[1]]) not in 組:
            return None
        中 = [g for g in 錢們 if (g[3] if 出去 else g[4]) == 人 and (_動(看.源們[g[1]]) in 組 or g[1].endswith('錢'))]
        if (日 := 看.哪天(要)):
            件 = {f[1] + '錢': f[8] for f in 率們}
            天 = [看.哪天(next((x for x in 看.帳.事實 if x[1] == 件.get(g[1])), g)) for g in 中]
            if 費 or not all(天):
                return (None, '有一筆錢沒說是哪一天的')
            中 = [g for g, d in zip(中, 天) if d & 日]
        if not 出去 and _動(看.源們[要[1]]) in ('make', 'earn') and any((_同名(名(甲[5]), 名(乙[5])) for 甲 in 換手(_買, '外', 人) for 乙 in 換手(_賣, 人, '外'))):
            return (None, f'{看.叫(人)} 又買又賣，make 是哪一種沒說')
        if 出去 and any((_動(看.源們[g[1]]) == '折' and g[4] != 人 for g in 錢們)):
            return (None, f'少付的那筆不是 {看.叫(人)} 的')
        減 = [g for g in 錢們 if 出去 and g[4] == 人 and (_動(看.源們[g[1]]) == '折')]
        return (' + '.join((f'({g[6]})' for g in 中)) + ''.join((f' + ({f[6]})' for f in 費)) + ''.join((f' - ({g[6]})' for g in 減)), '') if 中 else (None, 沒做過(f'表上沒有 {看.叫(人)} 的錢進出'))

    def 找(self, 要, 事們, 看):
        if any((g[0] == '移轉' and 要[4] in 看.提過 and (要[5] in 看.提過) and (看.提過[要[5]].類 != '錢') and (要[4] in g[3:5]) and (g[5] == 要[5]) for g in 事們)):
            raise 分不清(f'{看.叫(要[4])} 的 {看.叫(要[5])} 後來動過，每一個動多少沒說')
        if (代 := self._答(要, 事們, 看)) is not None:
            return 代
        return (None, f'{看.叫(要[4])} 的 {看.叫(要[5])}：表上沒有這個率')

    def 入簿(self, 號, t, 參, 簿):
        if ['性質', '上限'] in 參:
            return
        份 = next((x for x in 參 if isinstance(x, list) and x[0] == '份'), None)
        for v in 參[:4]:
            if re.fullmatch('[未裡]\\w+', str(v)):
                簿.簿.量名[v] = None
        if 份:
            簿.寫('比較', None, t, 參[1], f'{份[1]}.{份[2]}@t{份[4]}', 份[2], '倍', 簿.值(份[3]))
        簿.寫(self.名, 號, t, *map(簿.值, 參[:4]))
