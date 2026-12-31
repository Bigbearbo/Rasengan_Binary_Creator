# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 換成問的單位
from 基本.查 import 動作類
import 螺旋語 as 語
我 = '換個單位問'
_打 = 'dozen'

@lru_cache(1)
def 字表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

class _句:

    def __init__(self, 底: list):
        self.分 = {種: 語.取欄(底, 種) for 種 in ('詞', '動', '數', '修', '角', '字', '用處')}
        self.詞 = {w['號']: w for w in self.分['詞']}
        self.修 = {}
        for m in self.分['修']:
            self.修.setdefault(m['號'], []).append(m['修'].lower())
        self.一 = {n['跟'] for n in self.分['數'] if n['值'] in ('1', 'each')} | {r['誰'] for r in self.分['角'] if r['角色'] == '每'}

    def 名(self, 號) -> str:
        return ' '.join([*self.修.get(號, []), self.詞[號]['原形']])

    def 數們(self) -> list:
        出 = []
        for n in self.分['數']:
            if n['值'] in ('x', 'each', 'all') or n['怎麼跟'] == '編號' or (not n['值'][:1].isdigit()):
                continue
            if _打 in n['原字'].lower().split():
                出.append((_打, F(n['值']) / 12, n, ''))
            elif n['跟'] in self.詞 and (n['值'] != '1' or n['原字'] == '1'):
                出.append((self.名(n['跟']), F(n['值']), n, n['跟']))
            elif n['跟'] not in self.詞:
                return []
        return 出

    def 寫了哪些數(self) -> str:
        return ' '.join((n['值'] for n in self.分['數'] if n['值'][:1].isdigit()))

    def 在哪些位(self) -> str:
        return ' '.join((n['位'] for n in self.分['數'] if n['值'][:1].isdigit() and n['位']))

    def 哪個動作(self, 號) -> str:
        動們 = {g['號']: g for g in self.分['動']}
        們 = {r['號'] for r in self.分['角'] if r['誰'] == 號 and r['號'] in 動們} or ({*動們} if len(動們) == 1 else set())
        g = 動們[們.pop()] if len(們) == 1 else None
        return g['原形'] if g and g['情形'] == '發生' and all((x['情形'] == '發生' for x in 動們.values())) else ''

    def 別的字(self, *用掉) -> set:
        動字 = {g['原形'] for g in self.分['動']}
        出 = {x for h, w in self.詞.items() if h not in 用掉 for x in (w['原形'].lower(), *self.修.get(h, []))}
        動號 = {g['號'] for g in self.分['動']}
        出 |= {x for h, 們 in self.修.items() if h in 動號 for x in 們}
        出 -= 字表()['不說什麼']
        詞字 = {w['原字'].lower() for w in self.詞.values()} | {x for 們 in self.修.values() for x in 們}
        return 出 | {g['原形'].lower() for g in self.分['字'] if g['原形'][:1].isalpha() and g['原字'].lower() not in 詞字 and (g['原形'] not in 動字) and (g['原形'].lower() not in 字表()['不說什麼']) and (not any((g['原字'].lower() in n['原字'].lower().split() for n in self.分['數'])))}

def _說換算(句: _句):
    動 = 句.分['動'][0] if len(句.分['動']) == 1 else None
    if not 動 or 動['情形'] != '發生' or 動['原形'] not in 字表()['就是幾個'] or 句.別的字(*句.詞) - 字表()['值']:
        return None
    小們 = [x for x in 句.數們() if not (x[0] == _打 and x[1] == 1) and (not (x[1] == 1 and x[3] in 句.一))]
    if len(小們) != 1:
        return None
    小, 幾, 數, 號 = 小們[0]
    if any((x[0] == _打 and x[1] == 1 for x in 句.數們())):
        return (_打, 小, 幾, 數['位'], [號]) if 幾 == 12 and 號 else None
    邊 = {r['誰'] for r in 句.分['角'] if r['角色'] in ('主', '時', '每', '處', '久')}
    大們 = [h for h in 句.一 if h in 句.詞 and h != 號 and (h in 邊)]
    主 = [h for h in 大們 if any((r['誰'] == h and r['角色'] == '主' for r in 句.分['角']))]
    大們 = 主 or 大們
    if len(大們) != 1 or not 號 or 句.名(大們[0]) == 小:
        return None
    return (句.名(大們[0]), 小, 幾, 數['位'], [號, 大們[0]])

def 讀(原: str, 底: list) -> list:
    句 = _句(底)
    問 = [n for n in 句.分['數'] if n['值'] == 'x' and n['怎麼跟'] == '幾個']
    if not 問:
        出 = []
        if (換 := _說換算(句)):
            出.append(語.行('說換算', *換[:3], 句.分['動'][0]['原形'], ' '.join(sorted(句.別的字(*換[4]))), 句.寫了哪些數(), 句.在哪些位()))
        數們 = 句.數們()
        if len(數們) == 1 and 句.哪個動作(數們[0][3]) and (not any((d['哪種'] == '每一個' for d in 句.分['用處']))) and (not any((r['角色'] == '每' for r in 句.分['角']))):
            名, 值, _, 號 = 數們[0]
            出.append(語.行('說多少', 名, 值, 句.哪個動作(號), ' '.join(sorted(句.別的字(號))), 句.寫了哪些數(), 句.在哪些位()))
        return 出 or [語.行('不懂', 我, '有一句不是在說有多少、怎麼換', '')]
    if len(問) != 1 or len(句.分['動']) != 1 or 句.分['動'][0]['情形'] not in ('發生', '能') or any((d['哪種'] == '每一個' for d in 句.分['用處'])):
        return []
    打 = _打 in 問[0]['原字'].lower().split()
    if not 打 and 問[0]['跟'] not in 句.詞:
        return []
    單 = _打 if 打 else 句.名(問[0]['跟'])
    另 = 句.數們()
    if len(另) > 1:
        return []
    名, 值, 位, 號 = (另[0][0], 另[0][1], 另[0][2]['位'], 另[0][3]) if 另 else ('', '', '', '')
    return [語.行('求多少', 單, 值, 名, 句.分['動'][0]['原形'], 句.分['動'][0]['情形'], ' '.join(sorted(句.別的字(號, '' if 打 else 問[0]['跟']))), 句.寫了哪些數(), 句.在哪些位()), *(語.行('問哪個單的', 句.詞[r['誰']]['原形']) for r in 句.分['角'] if r['角色'] == '主' and r['誰'] in 句.詞 and (句.詞[r['誰']]['單複'] == '單'))]

def _一個是幾個(從: str, 到: str, 換們: list):
    if 從 == 到:
        return F(1)
    for d in 換們:
        if (從, 到) == (d['大'], d['小']):
            return F(d['幾'])
        if (到, 從) == (d['大'], d['小']):
            return 1 / F(d['幾'])
    if any(({d['大'], d['小']} & {從, 到} for d in 換們)):
        大們 = {d['大'] for d in 換們} & {從, 到}
        if 大們 and any((換成問的單位.倍(d['大'], d['小']) != F(d['幾']) for d in 換們 if d['大'] in 大們)):
            return None
    return 換成問的單位.倍(從, 到)

def _同一件事(求: dict, 量: dict, 換們: list) -> bool:
    問的, 說的 = ({*求['還有'].split()} - 字表()['值'], {*量['還有'].split(), *量['單'].split(), 量['動']})
    類 = {動作類(求['動']), 動作類(量['動'])}
    if 動作類(求['動']) == '有' and 求['單'] != 量['單'] and any((d['怎麼'] in 字表()['價錢'] and (not 換成問的單位.是硬幣(d['大'])) for d in 換們)):
        return False
    return (求['動'] in (量['動'], 'be') or (求['動'] == 'do' and 量['動'] in 問的) or 類 <= 字表()['到手'] or (量['動'] in 字表()['拿去換'] and 動作類(求['動']) in 字表()['到手']) or (求['情形'] == '能' and 動作類(量['動']) in 字表()['到手'] and any((d['大'] == 求['單'] and d['怎麼'] in 字表()['價錢'] for d in 換們))) or (求['動'] in {d['怎麼'] for d in 換們})) and 問的 <= 說的

def 補(行們: list, 回條們=()) -> list:

    def 不會(因):
        return [語.行('不懂', 我, 因, '')]
    求, 換們, 量們 = (語.取欄(行們, '求多少')[0], 語.取欄(行們, '說換算'), 語.取欄(行們, '說多少'))
    if 換們 and all((d['怎麼'] != 'be' and d['哪裡'] and (not {*d['哪裡'].split()} & {*求['還有'].split()}) for d in 換們)) and any(({*d['還有'].split()} & {*求['還有'].split()} for d in 量們)):
        return 不會('說的是別人多快')
    幾種 = lambda 們: len({(d['大'], d['小'], d['幾']) for d in 們}) > len({(d['大'], d['小']) for d in 們})
    if 幾種(換們):
        換們 = [d for d in 換們 if {*d['哪裡'].split()} & {*求['還有'].split()}]
        量們 = [d for d in 量們 if d['位'] in {x['位'] for x in 換們} or d['位'] not in {x['位'] for x in 語.取欄(行們, '說換算')}]
        if not 換們 or 幾種(換們):
            return 不會('兩邊說的換法不一樣，不知道用哪一個')
    if 求['值']:
        if {d['位'] for d in 量們} - {d['位'] for d in 換們} or {*求['還有'].split()} - 字表()['值'] - {w for d in 換們 for w in d['哪裡'].split()} or 求['動'] not in 字表()['就是幾個']:
            return 不會('問句裡有數，前面也有數')
        候 = [(求['單二'], F(求['值']), 換們, '問句說的')]
    else:
        候 = [(量['單'], F(量['值']), 剩, '剛說的') for 量 in 量們 for 剩 in [[d for d in 換們 if d['位'] != 量['位']]] if {d['位'] for d in 量們} - {量['位']} <= {d['位'] for d in 剩} and _同一件事(求, 量, 剩)]
    出 = []
    for 從, 值, 剩, 用 in 候:
        if 從 in 求['還有'].split() and 求['動'] == 'be':
            continue
        if 從 in {d['名'] for d in 語.取欄(行們, '問哪個單的')}:
            continue
        if 用 == '剛說的' and any((d['大'] == 從 and d['怎麼'] in 字表()['裝著的'] and (q['動'] == 'be') and (q['單'] == 從) and (int(q['位'].split('@')[1]) < int(d['位'].split()[0].split('@')[1])) and (換成問的單位.倍(從, 求['單']) is None) for d in 剩 for q in 量們)):
            continue
        if 從 == 求['單']:
            continue
        if (倍 := _一個是幾個(從, 求['單'], 剩)) is None or any(({d['大'], d['小']} != {從, 求['單']} and 換成問的單位.倍(d['大'], d['小']) != F(d['幾']) for d in 剩)):
            continue
        if 求['單'] == _打:
            倍 *= 12
        if (值 * 倍).denominator == 1:
            出.append(語.行('補好', '求多少', str(值 * 倍), f"{用} {值} {從}，1 {從}＝{倍} {求['單']}", 我))
    return 出 if len(出) == 1 else 不會('換不成整數、沒說怎麼換，或不只一種讀法')
