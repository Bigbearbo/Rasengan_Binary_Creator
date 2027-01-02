# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本 import 查
from 概念 import 字條
from 事實種類 import 拿, 題目沒說
from 看表 import _帳格, _換, _源們, 事實們, 指揮帳, 看來源
我 = '問平均'
_不算 = {'what', 'is', 'was', 'were', 'are', 'the', 'average', 'mean', 'number', 'amount', 'of', 'on', 'how', 'many', 'much', 'did', 'do', 'does', 'per', 'each', 'every', 'a', 'an', 'in', 'across', 'by', 'for', 'all', 'that', 'their', 'his', 'her', 'its', 'to', 'at', 'from', 'and', 'money', 's', 'have', 'has', 'had', 'now'}

@lru_cache(maxsize=1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_name('問平均.json').read_text(encoding='utf-8'))

def 讀問句(行們: list) -> list:
    表 = 字表()
    取 = lambda 種: 語.取欄(行們, 種)
    問 = 取('問')
    if len(問) != 1 or 問[0]['算什麼'] != '平均':
        return []
    問 = 問[0]
    卡 = {d['號']: d for d in (*取('詞'), *取('代'))}
    字, 動 = ({d['號']: d for d in 取('字')}, {d['號']: d for d in 取('動')})
    角 = [(d['號'], d['角色'], d['誰']) for d in 取('角')]
    號 = 問['什麼']
    if 號 not in 卡:
        return [語.行('不懂', 我, '平均的是什麼，沒讀到', '')]
    物 = 卡[號]
    if 物.get('原形', '').lower() in 表['歸一趟']:
        return []
    做們 = list(dict.fromkeys((a for a, 色, 誰 in 角 if 色 == '受' and 誰 == 號 and (a in 動))))
    是們 = [a for a, 色, 誰 in 角 if 色 == '主' and 誰 == 號 and (a in 動)]
    if len(做們) > 1:
        return [語.行('不懂', 我, f'平均的是哪件事，有 {len(做們)} 個', '')]
    if not 做們 and len((別 := [a for a in 動 if a not in 是們])) == 1:
        做們 = 別
    做 = 動[做們[0]] if 做們 else None
    主 = list(dict.fromkeys((誰 for a, 色, 誰 in 角 if 做們 and a == 做們[0] and (色 == '主') and (誰 in 卡))))
    每 = [問['每什麼']] if 問['每什麼'] else list(dict.fromkeys((誰 for a, 色, 誰 in 角 if 色 == '每' and a in (*做們, *是們, 號) and (誰 in {**卡, **字}))))
    if not 每 and 做們:
        每 = [x for x in dict.fromkeys((誰 for a, 色, 誰 in 角 if a == 做們[0] and 色 == '受' and (誰 != 號))) if 卡.get(x, {}).get('型別') == '時間']
    if len(主) > 1 or len(每) > 1:
        return [語.行('不懂', 我, '平均給誰，看到好幾個', '')]
    群 = list(dict.fromkeys((誰 for a, 色, 誰 in 角 if 色 in ('內', '屬') and a == 號 or (色 == '處' and (a in (號, *是們) or a in 字)))))
    群 = [h for h in 群 if h in 卡 and 卡[h].get('原形', '').lower() not in 表['平均'] or (h in 字 and any((d['跟'] == h for d in 取('數'))))]
    誰 = 主[0] if 主 else ''
    if not 群 and 誰 and (卡[誰].get('單複') == '多' or '多' in 卡[誰].get('線索', '')):
        群 = [誰]
    if not 做:
        群 += [h for h, d in 卡.items() if d.get('型別') == '人' and d['原字'][:1].isupper() and (h not in 群) and (h != 號)]
    幾 = [d['值'] for d in 取('數') if d['跟'] in 群 and re.fullmatch('\\d+', d['值']) and ('一個' not in 查.字的用處(d['原字']))]
    多出 = [d['原字'] for d in 取('數') if re.match('[\\d.]', d['值']) and '一個' not in 查.字的用處(d['原字']) and (d['跟'] not in 群)]
    if 多出 or len(幾) > 1:
        return [語.行('不懂', 我, f"問平均，{'、'.join(多出 or 幾)} 不知道是什麼", '')]
    修 = {(d['號'], int(d['位'])): d['修'] for d in 取('修') if d['位']}

    def 名(h) -> str:
        d = {**卡, **字}.get(h)
        if not d:
            return ''
        出, 起 = (d['原字'], int(d['位'] or 0))
        while (前 := next(((p, w) for (a, p), w in 修.items() if a == h and p + len(w) + 1 == 起), None)):
            起, 原 = (前[0], next((x['原字'] for x in 字.values() if x['位'] == str(前[0])), 前[1]))
            出 = f'{原} {出}'
        return 出
    return [語.行('均', 名(號), 表['屬性'].get(物.get('原形', '').lower(), ''), 做['原字'] if 做 else '', 做['原形'] if 做 else '', 名(誰), 名(每[0]) if 每 else '', '、'.join(map(名, 群)), 幾[0] if 幾 else '')]

class _不行(Exception):
    pass

def _單(字: str) -> str:
    import 詞形
    return (詞形.幹(字.lower()) or 字.lower()).split()[-1] if 字 else ''

class _一題:

    def __init__(self, 描述, 行們, 均, 回條們):
        self.描述, self.均, self.夾 = (描述, 均, 字條.夾(我, 回條們))
        self.帳 = 指揮帳(行們)
        self.看 = 看來源(self.帳, _源們(行們))
        self.表 = [_換(f, self.帳.填) for f in 事實們(行們)]
        self.問過, self.現在 = ([], False)

    def 問(self, 句: str) -> F:
        答, 因 = self.夾.問(句, '換問這句')
        if 答 is None:
            raise _不行(f'算平均要先知道「{句}」：{因}')
        self.問過.append((句, F(答)))
        return self.問過[-1][1]

    def 名(self, 號: str) -> str:
        字 = self.帳.提過[號].字
        return 字 if 字[:1].isupper() else f'The {字}'

    def 同物(self, 字: str) -> bool:
        問 = self.均['物'].lower().split()
        return _單(字) == _單(問[-1]) and set(問[:-1]) <= set(字.lower().split())

    def 是那物(self, o) -> bool:
        return o in self.帳.提過 and self.同物(self.帳.提過[o].字)

    def 動(self, f) -> str:
        from 事實種類 import 性質
        事 = 性質(f).get('事')
        return self.看.原形(事 or (f[4] if f[0] in ('做量', '比做量') else self.看.角色(f).split('·')[0]))

    def 做的(self) -> list:
        出 = []
        for f in self.表:
            if 拿(f[0]).不進帳 or f[0] not in ('移轉', '取分', '比較', '做量', '比做量') or self.動(f) != self.看.原形(self.均['動']):
                continue
            物對 = self.同物(str(f[5]).replace('·', ' ').replace('_', ' ')) if f[0] == '做量' else f[6] == '同' or self.同物(str(f[6]).replace('·', ' ').replace('_', ' ')) if f[0] == '比做量' else self.是那物(f[5])
            if 物對:
                人 = f[3] if f[0] in ('比較', '做量', '比做量') else next((p for p in f[3:5] if p != '外'), '')
                出.append((人, f))
        return 出

def _多少天(題: _一題, 問句: str) -> int:
    每 = _單(題.均['每'])
    from 讀者寫行 import 字表 as 共用字表
    全字 = 共用字表()['哪天的字']
    那種 = {'day': 全字[:7], 'month': 全字[7:19]}.get(每)
    if not 那種:
        raise _不行(f"題目講了幾個 {題.均['每']}，還不會數")
    提到 = {w.lower() for s in 題.描述 for w in re.findall('[A-Za-z]+', s) if w.lower() in 那種 and w[0].isupper()}
    件們 = 題.做的()
    from 事實_比較 import _哪天 as 跟哪天比
    天們 = [題.看.哪天(f) & set(那種) - ({跟哪天比(f, 題.看)} if f[0] == '比較' else set()) for _, f in 件們]
    if len({p for p, _ in 件們}) == 1 and len(件們) > 1 and (len(提到) == 1) and (len({f[1].split('.')[0] for _, f in 件們}) == 1):
        raise _不行(題目沒說('只說了同一天的幾筆，還有哪幾天沒說'))
    if len({p for p, _ in 件們}) != 1 or any((len(d) != 1 for d in 天們)) or len({*map(tuple, 天們)}) != len(天們):
        raise _不行('每一天各做了多少，沒說清楚')
    天 = {next(iter(d)) for d in 天們}
    if 天 != 提到:
        raise _不行(f"{'、'.join(sorted(提到 ^ 天))} 算不算一天，沒說")
    import 數詞
    if any((數詞.個.get(m[1].lower(), m[1]) not in (len(天), str(len(天))) for s in (*題.描述, 問句) for m in re.finditer(f'(?i)\\b(\\d+|[a-z]+)[ -]{每}s?\\b', s) if m[1].isdigit() or (m[1].lower() in 數詞.個 and m[1].lower() not in ('a', 'an')))):
        raise _不行(f'說了幾個 {每}，跟講到的 {len(天)} 天對不起來')
    return len(天)

def _每段時間(題: _一題, 問句: str) -> F:
    均 = 題.均
    誰 = 均['誰'][:1].upper() + 均['誰'][1:]
    if not 誰:
        人們 = {p for p, _ in 題.做的()}
        if len(人們) != 1:
            raise _不行('誰做的，沒說')
        誰 = 題.名(人們.pop())
    N = _多少天(題, 問句)
    return (題.問(f"{誰} {均['做']} x {均['物']} in total.") / N, N)

def _每一件(題: _一題) -> F:
    均 = 題.均
    if 均['屬性'] != '價錢' or 題.看.原形(均['動'] or 'pay') not in ('pay', 'spend') or (not 均['誰']):
        raise _不行(f"每 {均['每']} 平均多少，還不會")
    誰 = 均['誰'][:1].upper() + 均['誰'][1:]
    別的 = {o for f in 題.表 if f[0] in ('移轉', '取分') for o in [f[5]] if o in 題.帳.提過 and 題.帳.提過[o].類 != '錢' and (_單(題.帳.提過[o].字) != _單(均['每']))}
    if 別的 or any((f[0] == '率' and _單(題.帳.提過[f[4]].字) != _單(均['每']) for f in 題.表 if f[4] in 題.帳.提過)):
        raise _不行(f"付的錢裡還有別的東西，不能只除以 {均['每']}")
    N = 題.問(f"{誰} bought x {均['每']}{('' if 均['每'].endswith('s') else 's')} in total.")
    if not N:
        raise _不行('一件都沒買')
    return (題.問(f'{誰} pays x dollars in total.') / N, N)

def _單位(題: _一題, 種: str) -> str:
    們 = {題.帳.提過[f[4]].字 for f in 題.表 if f[0] == '量' and f[4] in 題.帳.提過 and (題.帳.提過[f[4]].類 == '單位')} if 種 == '重' else {f[5].replace('_', ' ') for f in 題.表 if f[0] == '尺寸' and f[4] == 種}
    if len(們) != 1:
        raise _不行('用哪個單位，沒說')
    return 們.pop()

def _有誰(題: _一題) -> tuple:
    均, 提過 = (題.均, 題.帳.提過)
    種 = 均['屬性']
    比兩邊 = lambda 們: {x for f, *格 in 們 for x in 格}
    if 種 in ('高', '長', '寬'):
        字 = {'高': 'tall', '長': 'long', '寬': 'wide'}[種]
        誰 = 比兩邊(((f, f[3], *([f[5]] if f[0] == '尺寸比' else [])) for f in 題.表 if f[0] in ('尺寸', '尺寸比') and f[4] == 種))
        if (漏 := sorted({提過[f[3]].字 for f in 題.表 if f[0] in ('尺寸', '尺寸比') and f[4] != 種 and (f[3] in 提過) and (f[3] not in 誰)})):
            raise _不行(f"{'、'.join(漏)} 說的是別的量，算不算在平均裡看不出來")
        單 = _單位(題, 種)
        return (誰, lambda 名: f'{名} is x {單} {字}.')
    if 種 in ('年齡', '重'):
        單 = 'years' if 種 == '年齡' else _單位(題, 種)
        是 = lambda o: o in 提過 and _單(提過[o].字) == _單(單)
        誰 = 比兩邊(((f, *([f[3]] if f[0] == '量' else f[3:5])) for f in 題.表 if f[0] == '量' and 是(f[4]) or (f[0] in ('比較', '比倍差') and 是(f[5]))))
        if 種 == '年齡':
            import 事實_時間點
            誰 |= {x for f in 題.表 for x in 事實_時間點.說誰幾歲(f)}
        return (誰, (lambda 名: f'{名} is x years old.') if 種 == '年齡' else lambda 名: f'{名} weighs x {單}.')
    if 種:
        raise _不行(f'平均{種}還不會')
    if 均['動'] and 題.看.原形(均['動']) != 'have':
        return ({p for p, _ in 題.做的()}, lambda 名: f"{名} {均['做']} x {均['物']}.")
    誰 = {p for f in 題.表 for p, o in _帳格(f) if p != '外' and 題.是那物(o)}
    return (誰, lambda 名: f"{名} has x {均['物']}{(' now' if 題.現在 else '')}.")

def _一群(題: _一題, 問句: str) -> F:
    均, 提過 = (題.均, 題.帳.提過)
    誰們, 怎麼問 = _有誰(題)
    if any((h not in 提過 for h in 誰們)) or len(誰們) < 2:
        raise _不行('平均到哪幾個，題目沒講清楚')
    點名 = [w for w in 均['群'].split('、') if w[:1].isupper()]
    if 點名:
        挑 = {h for h in 誰們 if 提過[h].字 in 點名}
        if len(挑) != len(點名):
            raise _不行(f"{'、'.join(點名)} 不是每個都說了多少")
        誰們 = 挑
    elif 均['幾個']:
        if int(均['幾個']) != len(誰們):
            raise _不行(f"問的是 {均['幾個']} 個，題目講了 {len(誰們)} 個")
    elif (漏 := [x.字 for h, x in 提過.items() if x.類 == '人' and h not in 誰們 and ('+' not in h)]):
        raise _不行(f"{'、'.join(漏)} 算不算在裡面，沒說")
    群字 = [w for w in 均['群'].split('、') if w and (not w[:1].isupper())]
    人的 = all((提過[h].類 in ('人', '動物') for h in 誰們))
    from 讀者寫行 import 字表 as 共用字表
    for w in 群字:
        if w.lower() in _不算 | {'they', 'them', 'these', 'those'} or (re.fullmatch('[a-z]+', w) and w in __import__('數詞').個):
            continue
        import 文法部件
        是地方 = '地方' in 文法部件.型別(_單(w))
        if 均['幾個'] and 是地方 and all(('地方' in 文法部件.型別(_單(提過[h].字)) for h in 誰們)):
            continue
        說過 = any((_單(w) in map(_單, re.findall('[A-Za-z]+', s)) for s in 題.描述))
        if not 說過 and (not (人的 and _單(w) in {*map(_單, 共用字表()['泛稱的人']), 'child', 'kid', 'friend', 'people', 'person', 'student', 'boy', 'girl'})) and (人的 or not 均['幾個']):
            raise _不行(f'題目沒說誰是 {w}')
    句們 = [怎麼問(題.名(h)) for h in sorted(誰們, key=list(提過).index)]
    題.夾.先問(句們, '換問這句')
    數們 = [題.問(句) for 句 in 句們]
    return (sum(數們) / len(數們), len(數們))

def _說了合計(題: _一題):
    from 事實種類 import 性質
    合們 = [f for f in 題.表 if f[0] == '量' and 題.看.角色(f) == '合計']
    import 每塊加起來
    重們 = [f for f in 題.表 if f[0] == '率' and f[3][:1].isdigit() and (f[5] in 題.帳.提過) and 每塊加起來.是重量(題.帳.提過[f[5]].字)]
    if len(題.表) == 2 and (not 合們) and (len(重們) == 1) and (題.均['屬性'] == '重') and (not 題.均['誰']):
        幾 = next((f for f in 題.表 if f is not 重們[0]))
        指 = {_單(w) for k in ('每', '群') for w in re.findall('[a-z]+', 題.均[k].lower())} - {'their', 'they', 'them', 'these', 'those'}
        名 = {_單(w) for w in 題.帳.提過[重們[0][4]].字.lower().split()} if 重們[0][4] in 題.帳.提過 else set()
        if 幾[0] == '量' and 幾[4] == 重們[0][4] and str(幾[5]).isdigit() and (指 <= 名) and (not 題.均['幾個'] or 題.均['幾個'] == str(幾[5])):
            return (F(str(重們[0][3])), F(str(幾[5])))
    if len(題.表) != 2 or len(合們) != 1:
        return None
    合, 均, 提過 = (合們[0], 題.均, 題.帳.提過)
    幾 = next((f for f in 題.表 if f is not 合))
    if 幾[0] != '量' or 幾[4] != 合[3] or 合[3] not in 提過 or 均['動'] or 均['誰'] or (均['幾個'] and F(均['幾個']) != F(幾[5])):
        return None
    群, 屬 = (提過[合[3]].字.lower().split(), 性質(合).get('屬性', ''))
    說的 = {_單(w) for w in 群} | set(字表()['平均']) | {'value', 'result'}
    字們 = [_單(w) for w in 均['物'].lower().split()]
    屬們 = {字表()['屬性'].get(w) for w in 字們} - {None}
    剩 = [w for w in 字們 if w not in 說的 and w not in 字表()['屬性']]
    指 = {_單(w) for k in ('每', '群') for w in re.findall('[a-z]+', 均[k].lower())} - {'their', 'they', 'them', 'these', 'those'}
    if (屬們 or 屬) and 屬們 - {屬} or (剩 and (not (剩 == ['score'] and (not 屬)))) or 指 - {_單(w) for w in 群}:
        return None
    return (F(str(合[5])), F(str(幾[5])))

def _說了每一個(題: _一題):
    均, 提過, 平 = (題.均, 題.帳.提過, set(字表()['平均']))
    問的 = [w for w in 均['物'].lower().split() if w not in 平]
    表 = [(f, 提過[f[3]].字, 提過[f[4]].字 if f[4] in 提過 else '', f[6], f[7]) for f in 題.表 if f[0] == '量值' and f[5] == '各個']
    if not 表 and 問的:
        做 = [f for f in 題.表 if f[0] == '做量' and f[3] in 提過 and (題.看.原形(f[4]) == _單(問的[-1]))]
        個數 = [f for f in 做 if sum((g[5] == f[5] for g in 做)) == 1 and str(f[6]) == str(len(做) - 1)]
        表 = [(f, 問的[-1], 提過[f[3]].字, f[5], f[6]) for f in 做 if f not in 個數]
        表 = 表 if len(表) > 1 and len(做) == len(題.表) else []
    if not 表:
        return None
    點名 = [x for x in 表 if x[2] and x[2] in 均['群'].split('、')]
    全是 = len(表) == len(題.表) or 表[0][0][0] == '做量'
    表 = 點名 or 表 if 全是 else []
    if not 表 or len({x[1:4] for x in 表}) != 1:
        raise _不行('一個一個說的以外還有別的事，算不算在平均裡看不出來')
    _, 名, 誰, _, _ = 表[0]
    代 = {'his', 'her', 'their', 'its', 'he', 'she', 'they', 'them', 'these', 'those', 'the'}
    說過 = {_單(w) for w in 名.lower().split()} | {_單(w) for s in (誰, *題.描述) for w in re.findall('[A-Za-z]+', s)}
    別的 = [w for k in ('每', '群', '誰') for w in re.findall('[a-z]+', 均[k].lower()) if w not in 代 and _單(w) not in 說過]
    if 問的 and _單(問的[-1]) != _單(名.partition(' of ')[0].split()[-1]) or 別的 or any((_單(w) not in 說過 for w in 問的)):
        raise _不行(f"問的 {' '.join([*問的, *別的])} 是不是前面說的那幾個，看不出來")
    if 均['動'] and 題.看.原形(均['動']) not in ('have', 'get', 'find'):
        raise _不行(f"問的是 {均['動']}，前面說的不是這件事")
    if 均['幾個'] and int(均['幾個']) != len(表):
        raise _不行(f"問的是 {均['幾個']} 個，題目講了 {len(表)} 個")
    if not all((re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(x[4])) for x in 表)):
        raise _不行('有一個沒說是多少')
    return (sum((F(str(x[4])) for x in 表)), F(len(表)))

def _用完(問句: str, 均: dict, 描述: list=()) -> None:
    import 數詞
    import 換成問的單位
    寫的 = {w for s in 描述 for w in re.findall('(?<=\\d )[A-Za-z]+', s)}
    同單位 = lambda w: bool(寫的) and all((換成問的單位.倍(x, w) in (1, None) for x in 寫的)) and any((換成問的單位.倍(x, w) == 1 for x in 寫的))
    有 = {w.lower() for v in 均.values() for w in re.findall('[A-Za-z]+', v)} | _不算
    if (剩 := [w for w in re.findall('[A-Za-z]+', 問句) if w.lower() not in 有 and w.lower() not in 數詞.個 and (_單(w) not in {*map(_單, 有)}) and (not 同單位(w))]):
        raise _不行(f"問句的 {'、'.join(剩)} 沒用到")
_差 = re.compile('What (?:is|was) the difference (?:between|in) (?:the numbers? of (?P<物>[a-z]+(?: [a-z]+)?) (?P<群>they (?:have|has|had)|(?P<甲>[A-Z][A-Za-z. ]*?) (?P<動>[a-z]+) and the number of (?P=物) (?P<乙>[A-Z][A-Za-z. ]*?) (?P=動))|(?P<屬>their (?P<量>age|height|weight)s?))\\?')

def _問差(問句: str) -> tuple:
    m = _差.fullmatch(問句)
    if not m:
        return ('', [])
    if m['量']:
        return (f"What is the average {m['量']} of them?", [])
    做 = m['群'] if not m['甲'] else 'they ' + {'has': 'have'}.get(m['動'], m['動'])
    return (f"What is the average number of {m['物']} {做}?", [m['甲'], m['乙']] if m['甲'] else [])

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    import 基本
    if __import__('問整趟多快').問的(問句):
        return None
    差, 點名 = _問差(問句)
    問句 = 差 or 問句
    if 'average' not in 問句.lower() and 'mean' not in 問句.lower():
        return None
    讀出 = 讀問句(基本.讀(問句))
    if not 讀出:
        return None
    拒 = lambda 因: {'判': '拒', '答': None, '因': f'問平均：{因}', '選': [], '表': '', '問行們': 讀出}
    if 語.種類(讀出[0]) == '不懂':
        return 拒(語.拆(讀出[0])[1]['詞'])
    均 = 語.取欄(讀出, '均')[0]
    if 點名:
        均['群'], 讀出 = ('、'.join(點名), [語.改(讀出[0], 群='、'.join(點名)), *讀出[1:]])
    try:
        _用完(問句, 均, 描述)
        題 = _一題(描述, 行們, 均, 回條們)
        題.現在 = bool(re.search('(?i)\\bnow\\b', 問句))
        if (合 := (_說了合計(題) or _說了每一個(題))):
            return {'判': '答', '答': 合[0] / 合[1], '因': '', '選': [語.行('選', '平均', f'{合[0]}÷{合[1]}', '題目說了合起來多少、有幾個，或一個一個都說了', 我)], '表': '', '問行們': 讀出}
        每 = 均['每']
        import 文法部件
        值, N = _每段時間(題, 問句) if 每 and '時間' in 文法部件.型別(_單(每)) else _每一件(題) if 每 and '人' not in 文法部件.型別(_單(每)) else _一群(題, 問句)
    except _不行 as e:
        return {**拒(str(e)), **({'說了算': str(e), '題目沒說': True} if e.args and isinstance(e.args[0], 題目沒說) else {})}
    if 差:
        if N != 2 or len(題.問過) != 2:
            return 拒('問差多少，可是不是剛好兩個')
        大, 小 = sorted((v for _, v in 題.問過), reverse=True)
        return {'判': '答', '答': 大 - 小, '因': '', '選': [語.行('選', '差', f'{大}－{小}', '；'.join((f'{s} → {v}' for s, v in 題.問過)), 我)], '表': '', '問行們': 讀出, '附上問的': True}
    選 = [語.行('選', '平均', f"{(sum((v for _, v in 題.問過)) if len(題.問過) > 1 and 題.問過[0][0].count(' in total') == 0 else 題.問過[-1][1])}÷{N}", '；'.join((f'{s} → {v}' for s, v in 題.問過)), 我)]
    return {'判': '答', '答': 值, '因': '', '選': 選, '表': '', '問行們': 讀出, '附上問的': True}
