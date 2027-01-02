# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 概念.有一群 import 是單位的數
from 基本.查 import 字的用處, 數是, 查行, 用處的字
字表 = {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}
_減 = ('交出去', '用掉', '用錢換出去')
_增 = ('拿到', '用錢換進來')
_像人 = ('人', '一群人')

@lru_cache(None)
def _根(字) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

@lru_cache(None)
def _是單位(字) -> bool:
    import 單位換算
    return bool(單位換算.單位(字))

@lru_cache(None)
def _能裝(原形) -> bool:
    from 詞網帳 import wn
    return any((p.name() in ('container.n.01', 'containerful.n.01') for x in wn.synsets(原形, 'n') for q in x.hypernym_paths() for p in q))

@lru_cache(None)
def _要(原形) -> bool:
    from 詞網帳 import wn
    return 原形 in {l.name() for l in wn.synset('necessitate.v.01').lemmas()}

class _句:

    def __init__(self, 行, i):
        self.行, self.料, self.i = (行, 查行(行), i)
        self.詞 = {d['號']: d for d in self.料.全部('詞')}
        self.每 = {n['跟'] for n in self.料.全部('數') if 數是(n, '每一個') and n['跟']}
        self.角 = self.料.全部('角')
        self.動位 = {v['號']: int(v['位'] or 0) for v in self.料.動們}
        self.動原 = {v['號']: v['原形'] for v in self.料.動們}
        self.不帶 = {(d['號'], d['誰'], d['數的位']) for d in self.料.全部('不帶')}

    def 名(self, 號) -> str:
        d = self.料.卡.get(號, {})
        return _根(d.get('原形') or d.get('原字') or 號)

    def 位(self, 號) -> int:
        return int(self.料.卡.get(號, {}).get('位') or 0)

    def 幾(self, 號, 動=None):
        值 = [n['值'] for n in self.料.數.get(號, []) if n['怎麼跟'] in ('幾個', '其中', '省略') and re.fullmatch('\\d+(\\.\\d+)?(/\\d+)?', n['值']) and (not 數是(n, '一個') or (n['怎麼跟'] == '幾個' and self.跟有數的並排(號))) and ((動, 號, n['位']) not in self.不帶)]
        return 值[-1] if 值 and (not 是單位的數(self.料, 號, 值[-1])) else None

    def 跟有數的並排(self, 號) -> bool:
        們 = {x for d in self.料.全部('並列') if 號 in d['號們'].split('、') for x in d['號們'].split('、')} - {號}
        return any((n['原字'][:1].isdigit() and n['怎麼跟'] == '幾個' for x in 們 for n in self.料.數.get(x, [])))

    def 單(self, 號) -> bool:
        return any((數是(n, '一個') and n['怎麼跟'] == '幾個' for n in self.料.數.get(號, [])))

    def 並排(self, 底, 動) -> list:
        同 = [x for d in self.角 if d['誰'] == 底 and d['號'] != 動 and (d['角色'] in ('主', '受')) for x in self.角色(d['號'], d['角色']) if x in self.詞 and self.位(x) <= self.位(底)]
        return list(dict.fromkeys(同)) or [底]

    def 角色(self, 號, *色) -> list:
        return [d['誰'] for d in self.角 if d['號'] == 號 and d['角色'] in 色]

    def 修(self, 號) -> set:
        return {m['修'].lower() for m in self.料.修.get(號, [])}

def _是時間(s, 號) -> bool:
    return s.料.是一段(號) and any((d['誰'] == 號 and (d['角色'] == '每' or (d['角色'] == '久' and 號 in s.每)) for d in s.角))

def _是次(s, 號) -> bool:
    return s.料.型別(號) == '時間' and any((d['誰'] == 號 and d['角色'] == '每' for d in s.角))

def _界(s, 物) -> str:
    for n in s.料.數.get(物, []):
        for u in s.料.全部('用處'):
            if u['哪種'] not in ('最多', '最少', '不只', '不到') or not n['位'] or (not u['位']) or (int(u['位']) > int(n['位'])) or any((int(u['位']) < s.位(x) < int(n['位']) for x in s.詞)):
                continue
            情形們 = {v['情形'] for v in s.料.動們 if int(v['位']) < int(u['位']) and (not any((int(v['位']) < int(w['位']) < int(u['位']) for w in s.料.動們)))}
            if u['哪種'] in ('不只', '不到') and '不知道' in 情形們:
                return '不知道'
            return {'不只': '最多', '不到': '最少'}.get(u['哪種'], u['哪種']) if 情形們 & {'沒做', '不能'} else u['哪種']
    return ''

def _那個(前們, 不是):
    for s in reversed(前們):
        for 號 in sorted(s.詞, key=s.位, reverse=True):
            if s.幾(號) and s.詞[號]['單複'] == '多' and (not 號.startswith(_像人)) and (s.名(號) not in 不是):
                return (s, 號)
    return None

def 是一份的那格(料: 查行, 角: dict) -> bool:
    return (角['角色'], 角['寫的']) == ('處', '變成幾份') or ((角['角色'], 角['寫的']) == ('主', '省動詞') and any((n['怎麼跟'] == '一份' and n['值'] == '1' for n in 料.數.get(角['誰'], []))))

def _中文說一般的(s, 動, 底) -> bool:
    數們 = s.料.數.get(底, [])
    return not s.動原.get(動, '').isascii() and ([(n['怎麼跟'], n['值']) for n in 數們] == [('一份', '1')] or (not 數們 and s.詞[底]['型別'] == '動物'))

def _配(s: _句, 前們, 別們=()) -> list:
    出, 用 = ([], set())

    def 收(底句, 底, 物, 動, 值=None, 並=()):
        鍵 = (底句.i, 底)
        if (鍵, 物) not in 用 and 鍵 != (s.i, 物) and (物 in s.詞) and (值 or s.幾(物)) and (底句.名(底) != s.名(物) or (底句 is s and 底 in s.角色(動, '為'))) and (物 not in {b for (_, a), b in 用 if _是次(底句, a) == _是次(底句, 底) and a not in 並}):
            出.append((底句, 底, 物, 動, 值 or s.幾(物)))
            用.add((鍵, 物))
    for d in s.角:
        if not 是一份的那格(s.料, d) or d['誰'] not in s.料.卡 or [n['值'] for n in s.料.數.get(d['誰'], [])] != ['1']:
            continue
        份 = [(x, n['值']) for x in s.角色(d['號'], '每', '受', '主') if x != d['誰'] for n in s.料.數.get(x, []) if n['值'].isdigit() and (x not in s.詞 or x in s.每)]
        名 = lambda *色: [x for x in s.角色(d['號'], *色) if x in s.詞 and x != d['誰'] and (not x.startswith(_像人) or x in {y for y, _ in 份})]
        說的 = 名('受') or 名('每') or ([x for x in 名('主') if s.詞[x]['型別'] not in ('地方', '店', '組織')] if not any((x not in s.詞 for x, _ in 份)) else [])
        if len(份) == 1 and len(set(說的)) == 1:
            s.每 -= {說的[0]}
            收(s, d['誰'], 說的[0], None, 份[0][1])
        elif len(份) == 1 and (not 說的):
            出.append((s, d['誰'], 份[0][0], None, 份[0][1]))
    省 = [n for n in s.料.全部('數') if n['怎麼跟'] == '省略' and (not n['跟'])]
    省數 = [n['值'] for n in 省 if n['值'][:1].isdigit()]
    省每 = any((數是(n, '每一個') for n in 省))
    for d in s.角:
        if d['角色'] == '每' and d['號'] in s.詞 and (d['誰'] in s.詞):
            收(s, d['誰'], d['號'], None)
    for 動 in s.料.類:
        們 = {c: s.角色(動, c) for c in ('主', '受', '帶', '處', '到', '量', '從', '為', '每', '比', '內')}
        if 們['比']:
            continue
        有數 = [x for c in ('受', '帶', '量', '內') for x in 們[c] if s.幾(x, 動) and x not in s.每] or [x for x in 們['到'] if s.幾(x, 動) and x not in s.每]
        自己的 = {}
        for x in 有數:
            裝在 = [b for b in s.角色(x, '處', '內') if b in s.每 and b in s.詞 and (s.名(b) != s.名(x))] or [b for b in 們['處'] if b in s.每 and b in s.詞 and (s.名(b) != s.名(x)) and any((y != x and s.位(y) < s.位(x) and (s.名(y) == s.名(b)) for y in 有數))]
            if len(裝在) == 1 and 裝在[0] not in 們['主'] and any((y != x and s.名(y) == s.名(裝在[0]) for y in 有數)) and (s.位(x) < s.位(裝在[0])):
                自己的[x] = 裝在[0]
        for x, 底 in 自己的.items():
            收(s, 底, x, None)
        有數 = [x for x in 有數 if x not in 自己的]
        有數 = [y for x in 有數 for y in ([z for z in s.角色(x, '帶', '內') if s.幾(z)] if any((s.名(x) == s.名(b) for c in 們 if c != '為' for b in 們[c] if b in s.每 and b != x and (b not in 自己的.values()))) else [x])]
        for 時 in [x for x in 們['每'] if x in s.每] or 們['每'][:1]:
            if _是時間(s, 時):
                for 物 in 有數:
                    收(s, 時, 物, 動)
        for c in ('主', '處', '到', '從', '為'):
            for 底 in 們[c]:
                if 底 in s.每 and c != '主' and (len(省數) == 1) and 們['受']:
                    收(s, 底, 們['受'][0], 動, 省數[0])
                elif 底 in s.每:
                    for 物 in [x for x in 有數 if x != 底][:None if c == '主' else 1]:
                        收(s, 底, 物, 動, 並=們[c])
        if (量 := [x for x in 們['量'] if s.幾(x) and any((n['值'] == 'each' for n in s.料.數.get(x, [])))]) and 們['主']:
            收(s, 們['主'][0], 量[0], 動)
        代每 = [x for c in ('主', '處', '到') for x in 們[c] if _是每(s, x) or (省每 and s.料.字(x).lower() == 'one' and (c != '主' or any((數是(n, '每一個') and int(n['位']) + len(n['原字']) + 1 == s.位(x) for n in 省))))]
        if 代每 and 有數:
            if 代每[0] in 們['主']:
                前 = [x for x in s.詞 if s.位(x) < s.位(代每[0]) and x not in {b for _, b in 用}]
                多 = [x for x in 前 if s.詞[x]['單複'] == '多' and x not in {y for z in 前 for y in s.角色(z, '內')}]
                if 多 or 前:
                    底 = max(多 or 前, key=s.位)
                    並排 = s.並排(底, 動)
                    for x in 並排:
                        收(s, x, 有數[0], 動, 並=並排)
                elif (底 := _那個(前們, {s.名(有數[0])})):
                    收(底[0], 底[1], 有數[0], 動)
            elif (底 := _那個([*前們, s], {s.名(有數[0])})):
                收(底[0], 底[1], 有數[0], 動)
        elif len(們['主']) == 1 and 有數 and any((s.位(們['主'][0]) < s.位(x) < s.動位[動] for x in _句尾每(s, 動))):
            底們 = s.並排(們['主'][0], 動)
            if len(底們) == 1 and s.單(底們[0]):
                continue
            for 物 in 有數:
                for x in 底們:
                    收(s, x, 物, 動, 並=底們)
        elif _句尾每(s, 動) and any((s.位(x) > max(map(s.位, 有數), default=0) and s.幾(x) for x in s.角色(動, '價'))):
            pass
        elif _句尾每(s, 動):
            if len(們['受']) == len(們['帶']) == 1 and s.幾(們['帶'][0]):
                收(s, 們['受'][0], 們['帶'][0], 動)
            elif 有數:
                物 = 有數[-1]
                裝 = [d['號'] for d in s.角 if d['角色'] == '內' and s.幾(d['誰']) and (d['號'] in 們['受']) and s.幾(d['號'])]
                別 = [x for c in ('從', '到', '處', '為') for x in 們[c] if x != 物 and x in s.詞]
                別 = [x for x in 別 if s.幾(x)] or (別 if len(別) > 1 else [x for x in 別 if x in 們['到'] and x.startswith(_像人) and (s.詞[x]['單複'] == '多')])
                主 = [x for x in 們['主'] if len(們['主']) > 1 or s.詞.get(x, {}).get('單複') == '多' or s.料.卡.get(x, {}).get('線索', '').startswith('多')]
                if 裝:
                    收(s, 裝[0], next((x for x in s.角色(裝[0], '內') if s.幾(x))), 動)
                else:
                    一串 = 有數 if {*有數} <= {*們['受']} else [物]
                    for 底 in 別 or 主:
                        for x in 一串:
                            收(s, 底, x, 動, 並=別 or 主)
        if s.料.類[動] == '有' and len(們['主']) == 1 and (們['主'][0] in s.詞) and (s.單(們['主'][0]) or _中文說一般的(s, 動, 們['主'][0])) and (們['受'] == 有數) and (len({s.名(x) for x in 有數}) == len(有數)):
            底 = 們['主'][0]
            形容 = any((d['號'] == 動 and d['角色'] == '主' and (d['依據'] == '前面那個名詞') for d in s.角))
            現在 = any((v['號'] == 動 and (v['時態'] == '現在' or not v['原字'].isascii()) for v in s.料.動們))
            if s.詞[底]['型別'] not in ('人', '一群人', '地方', '時間', '錢', '度量') and (形容 and _能裝(s.名(底)) or (現在 and (not 形容) and any((p.名(x) == s.名(底) and (p.詞[x]['單複'] == '多' or x in p.每 or p.幾(x) not in (None, '1')) for p in 別們 for x in p.詞)))) and (not any((d['號'] == 底 for d in s.料.全部('團體')))):
                for 物 in 有數:
                    收(s, 底, 物, 動)
        for 底 in 們['受']:
            if 底 in s.每 and (帶 := [x for x in 們['帶'] + s.角色(動, '內') if s.幾(x)]):
                for 物 in 帶:
                    收(s, 底, 物, 動)
        for 底 in 們['每']:
            if 底 in s.詞 and (not _是時間(s, 底)) and (len(省數) == 1) and 們['受']:
                收(s, 底, 們['受'][0], 動, 省數[0])
    for d in s.角:
        底, 物 = (d['號'], d['誰'])
        if 底 not in s.詞 or 物 not in s.詞:
            continue
        if d['角色'] == '內' and s.詞[底]['型別'] not in ('度量', '錢', '時間') and (sum((bool(s.幾(x)) for x in s.角色(底, '內'))) == 1):
            if s.幾(底) or s.詞[底]['單複'] == '多' or (s.單(底) and _能裝(s.名(底))):
                收(s, 底, 物, None)
        elif d['角色'] == '處' and 物 in s.每:
            收(s, 物, 底, None)
        elif d['角色'] == '帶' and 底 in s.每:
            收(s, 底, 物, None)
    只有數 = {n['跟']: n['值'] for n in s.料.全部('數') if n['怎麼跟'] == '省略' and n['跟'] and (n['跟'] not in s.詞) and re.fullmatch('\\d+', n['值'])}
    for 動 in s.料.類:
        說的 = [x for x in s.角色(動, '受') if x in s.詞]
        代的 = [x for x in s.角色(動, '受') if not 說的 and s.料.是代(x) and ('多' in s.料.卡[x].get('線索', ''))]
        說的 = 說的 or 代的 or [x for x in s.角色(動, '主') if x in s.詞 and (not (s.詞[x]['型別'] == '人' and s.詞[x]['單複'] == '單'))]
        配 = [(底, 只有數[x]) for 底 in dict.fromkeys(s.角色(動, '處', '到')) if 底 in s.詞 for x in s.角色(底, '內') if x in 只有數]
        if not 說的 and len(配) == 1 and (len((代 := [x for x in s.角色(動, '受') if s.料.是代(x)])) == 1) and (s.詞[配[0][0]]['型別'] not in ('時間', '度量', '錢', '人')):
            出.append((s, 配[0][0], 代[0], None, 配[0][1]))
        配 += [(底, 只有數[x]) for 底 in s.角色(動, '到') if 底 in s.詞 and s.單(底) for x in s.角色(動, '受') if x in 只有數]
        隊 = [(底, 只有數[x]) for 底 in s.角色(動, '受') if 底 in s.詞 and (s.詞[底]['型別'] == '一群人' or s.名(底) in 字表['人排成的']) and (s.料.類[動] == '做出') for x in s.角色(底, '內') if x in 只有數]
        if len(隊) == 1 and len((他們 := s.角色(動, '主'))) == 1 and (s.詞[他們[0]]['單複'] == '多' or s.名(他們[0]) in 用處的字('其餘') if 他們[0] in s.詞 else s.料.是代(他們[0]) and '多' in (s.料.卡[他們[0]].get('線索', ''), s.料.卡[他們[0]].get('單複', ''))):
            出.append((s, 隊[0][0], 他們[0], None, 隊[0][1]))
            continue
        if len(說的) == len(配) == 1 and s.詞[配[0][0]]['型別'] not in ('時間', '度量', '錢', '人') and (not (s.單(配[0][0]) and s.幾(說的[0]))):
            if 代的:
                出.append((s, 配[0][0], 說的[0], None, 配[0][1]))
            else:
                收(s, 配[0][0], 說的[0], None, 配[0][1])
    散 = {d['號'] for d in s.料.全部('疑') if '沒讀到' in d['為什麼']}
    for 每字 in [x for x in 散 if x not in s.詞 and _是每(s, x)]:
        前 = [x for x in s.詞 if s.位(x) < s.位(每字) and s.幾(x) and (s.詞[x]['單複'] == '多')]
        後 = sorted((x for x in s.詞 if s.位(x) > s.位(每字)), key=s.位)[:1]
        if 前 and 後 and (後[0] in 散):
            收(s, max(前, key=s.位), 後[0], None)
    for 動, 類 in s.料.類.items():
        if not (_要(s.動原.get(動, '')) or 類 == '用掉'):
            continue
        料們 = [x for x in s.角色(動, '受') if s.幾(x, 動) and (not any((n['怎麼跟'] == '其中' for n in s.料.數.get(x, [])))) and (x in s.詞) and (s.詞[x]['型別'] not in ('時間', '錢') + _像人)]
        成品 = [x for x in _做成(s, 動) if x not in 料們]
        if not 成品:
            成品 = [x for x in s.角色(動, '為') if x in s.詞 and (not x.startswith(_像人))]
        if not 成品 and _要(s.動原.get(動, '')):
            成品 = [x for x in s.角色(動, '主') if x in s.詞 and (not x.startswith(_像人)) and (x not in s.每)]
        成品 = [x for x in 成品 if s.單(x) or s.幾(x)]
        if len(成品) == 1 and 料們:
            for 物 in 料們:
                收(s, 成品[0], 物, '做成')
    if not 出 and (not any((d['角色'] == '比' for d in s.角))):
        底們 = [x for x in s.每 if x in s.詞 and (not _是時間(s, x))]
        if not 底們 and 省每 and ('other' not in s.料.有字):
            每位 = next((int(n['位']) for n in 省 if 數是(n, '每一個')))
            底們 = sorted((x for x in s.詞 if s.位(x) > 每位), key=s.位)[:1]
        數們 = [x for x in s.詞 if x not in 底們 and s.幾(x) and ('/' not in s.幾(x)) and (s.詞[x]['型別'] not in ('時間', '錢'))]
        同事 = any(({底, 物} <= {d['誰'] for d in s.角 if d['號'] == v} for 底 in 底們 for 物 in 數們 for v in s.料.類))
        if len(底們) == len(數們) == 1 and (not 省數) and (s.名(底們[0]) != s.名(數們[0])) and (同事 or {底們[0], 數們[0]} & 散):
            收(s, 底們[0], 數們[0], next((v for v in s.料.類 if 底們[0] in s.角色(v, '主', '從', '處', '到')), None))
    for 底 in s.詞:
        for n in s.料.數.get(底, []):
            if n['怎麼跟'] == '修' and (單 := [m for m in s.修(底) if _是單位(m)]) and s.料.裝著(底, 單[0]):
                出.append((s, 底, None, 單[0], n['值']))
    return 出

def _是每(s, 號) -> bool:
    return '每一個' in 字的用處(s.料.字(號))

def _句尾每(s, 動) -> list:
    return [d['誰'] for d in s.角 if d['號'] == 動 and d['角色'] == '每' and _是每(s, d['誰'])]

def _切成的(s, 物) -> str:
    們 = [d['誰'] for d in s.角 if d['號'] == 物 and (d['角色'], d['寫的']) == ('帶', '變成幾份') and s.幾(d['誰'])]
    return 們[0] if len(們) == 1 else ''

def _均分(s: _句, 前們):
    for 動 in s.料.類:
        受 = s.角色(動, '受')
        if not (s.修(動) & 字表['均分'] or any((s.修(x) & 字表['均分'] for x in 受))) or not 受:
            continue
        if _切成的(s, 受[0]):
            continue
        if s.料.類[動] == '做出' and s.幾(受[0]) and (s.詞.get(受[0], {}).get('單複') == '多') and s.修(受[0]) & 字表['一樣的']:
            continue
        if s.料.類[動] not in ('有', '是', '放', '移動') and s.幾(受[0]) and (s.詞.get(受[0], {}).get('型別') == '容器') and (s.詞[受[0]]['單複'] == '多') and (s.動原[動] not in 分的動詞()) and (not s.角色(動, '處', '到', '間', '分')):
            if len((倒的 := [x for x in s.角色(動, '從', '帶', '主') if s.料.是代(x) and s.料.卡.get(x, {}).get('線索', '').startswith('東西') or (s.詞.get(x, {}).get('型別') == '容器' and s.詞[x]['單複'] == '單')])) == 1:
                return (s, 受[:1], s, 倒的[0])
            continue
        物 = (s, 受[0])
        if not s.幾(受[0]) and (前 := _那個([*前們, s], {s.名(x) for c in ('處', '到', '間', '分') for x in s.角色(動, c)})):
            物 = 前 if s.料.是代(受[0]) or not any((p.名(x) == s.名(受[0]) for p in 前們 for x in p.詞)) else (s, 受[0])
        收 = [x for c in ('處', '到', '間', '分') for x in s.角色(動, c) if x in s.詞 and x.startswith('人') and (s.詞[x]['單複'] == '單') and (not s.幾(x))]
        同伴 = [x for d in s.角 if d['號'] == 動 and d['角色'] == '帶' and (d['依據'] == 'with') for x in [d['誰']] if x in s.詞 and x.startswith(_像人) and (s.幾(x) or s.詞[x]['單複'] == '單')]
        主們 = [x for x in s.角色(動, '主') if x.startswith(_像人) or s.料.是代(x) or (x.startswith('不明') and any((y.startswith('人') for y in s.角色(動, '主'))))]
        if 同伴 and (not 收) and (len(主們) == 1):
            return (s, [*主們, *同伴], *物)
        if len(主們) > 1 and (not 收) and (not any((s.角色(動, c) for c in ('處', '到', '間', '分')))):
            return (s, 主們, *物)
        if not 收 and any((x in s.詞 and s.詞[x]['單複'] == '多' and (not s.幾(x)) and (not x.startswith(_像人)) for x in s.角色(動, '到', '處'))):
            continue
        底 = list(dict.fromkeys(收)) if len(set(收)) > 1 else [x for c in ('處', '到', '間', '內', '分') for x in s.角色(動, c) if x in s.詞 and s.幾(x) and (x != 受[0])] or [x for x in s.角色(動, '主') if x.startswith(_像人)]
        if 底:
            return (s, 底[:1] if s.幾(底[0]) and len(底) == 1 or not all((x.startswith(_像人) for x in 底)) else 底, *物)
        if not s.角色(動, '主') or s.料.是代(s.角色(動, '主')[0]):
            for p in reversed(前們):
                if (群 := [x for x in p.詞 if x.startswith(_像人) and p.幾(x) and (p.詞[x]['單複'] == '多')]):
                    return (p, 群[-1:], *物)
            if (主 := s.角色(動, '主')) and s.料.卡.get(主[0], {}).get('線索') == '多':
                return (s, 主[:1], *物)
    return None

def 一樣多說在(行: list) -> list:
    s = _句(行, 1)
    裝的多大 = {d['誰'] for d in s.角 if d['角色'] == '內' and s.詞.get(d['號'], {}).get('型別') == '容器'}
    是 = [x for x in s.詞 if s.修(x) & 字表['一樣的'] and (not s.幾(x)) and (x not in 裝的多大) and (s.名(x) in 字表['一樣的是'] or any((n['值'] in 字表['一樣的是'] for n in s.料.數.get(x, []))))]
    return [(x, next((v for v, 類 in s.料.類.items() if 類 in ('有', '拿到') and x in s.角色(v, '受')), '')) for x in 是]

@lru_cache(None)
def 分的動詞() -> frozenset:
    from 詞網帳 import wn
    return frozenset((x for 義 in ('divide.v.01', 'share.v.01', 'share.v.02', 'distribute.v.01') for x in wn.synset(義).lemma_names()))

@lru_cache(None)
def 是一堆(原形) -> bool:
    from 詞網帳 import wn
    return _能裝(原形) or any((p.name() == 'group.n.01' for x in wn.synsets(原形, 'n') for q in x.hypernym_paths() for p in q))

def _說一樣多(s, 動, 底) -> bool:
    return bool(s.修(動) & 字表['均分'] or s.修(底) & (字表['均分'] | 字表['一樣的']) or (一樣多說在(s.行) and (not any((d['角色'] == '比' for d in s.角)))))

def _分成(s: _句, 前們=()):
    for 動 in s.料.類:
        受 = s.角色(動, '受')
        進 = [d['誰'] for d in s.角 if d['號'] == 動 and (d['角色'] == '到' and d['依據'] == 'into' or (d['角色'] == '處' and d['依據'] == 'in' and (s.料.類[動] == '放')))]
        if len(受) == 1 and 受[0] in s.詞 and (段 := _切成的(s, 受[0])) and _說一樣多(s, 動, 段):
            return (段, s, 受[0])
        物 = [x for x in 受 if x in s.詞 and s.幾(x) or s.料.是代(x)]
        if len(進) == len(物) == 1 and 進[0] in s.詞 and s.幾(進[0]) and (s.幾(進[0]) != '1') and (not s.單(進[0])) and (s.詞[進[0]]['單複'] != '單') and (進[0] not in s.每) and (not s.角色(進[0], '內', '帶')) and (s.詞[進[0]]['型別'] not in ('時間', '度量', '錢', '人')):
            return (進[0], s, 物[0])
        堆 = [d['誰'] for d in s.角 if d['號'] == 動 and d['角色'] == '到' and (d['依據'] == 'into') and (d['誰'] in s.詞) and (s.詞[d['誰']]['單複'] == '多') and (s.詞[d['誰']]['型別'] != '容器') and 是一堆(s.名(d['誰']))]
        if len(堆) == len(物) == 1 and 物[0] in s.詞 and (s.料.類[動] not in ('放', '移動')) and (not s.料.數.get(堆[0])) and (not s.角色(堆[0], '內', '帶')):
            return (堆[0], s, 物[0])
        那裡 = [d['誰'] for d in s.角 if d['號'] == 動 and d['角色'] == '主' and (d['寫的'] == '那裡有') and (d['誰'] in s.詞)]
        if len(那裡) == len(物) == len(受) == 1 and 物[0] in s.詞 and s.幾(那裡[0]) and (s.詞[那裡[0]]['單複'] == s.詞[物[0]]['單複'] == '多') and (s.詞[那裡[0]]['型別'] not in ('時間', '度量', '錢', '人')) and (not s.角色(那裡[0], '內', '帶')):
            return (那裡[0], s, 物[0])
        if not 受 and len((坐 := s.角色(動, '主'))) == 1 and (s.料.卡.get(坐[0], {}).get('線索', s.詞.get(坐[0], {}).get('單複')) == '多'):
            受 = 坐
        份們 = [x for x in dict.fromkeys(s.角色(動, '到', '處', '間', '分')) if x in s.詞 and s.幾(x)]
        份們 = 份們 or [d['誰'] for d in s.角 if len(受) == 1 and d['號'] == 受[0] and (d['角色'] == '帶') and (d['依據'] == 'into') and (d['誰'] in s.詞) and s.幾(d['誰'])]
        自己 = [] if 份們 else [x for x in 受 if x in s.詞 and s.幾(x)]
        份 = 份們 or 自己
        if len(份) != 1 or s.單(份[0]) or 份[0] in s.每 or (s.詞[份[0]]['單複'] != '多') or (s.詞[份[0]]['型別'] in ('時間', '度量', '錢')) or (not _說一樣多(s, 動, 份[0])):
            continue
        if 份們:
            if len(受) == 1 and 受[0] != 份[0]:
                return (份[0], s, 受[0])
            continue
        主 = s.角色(動, '主')
        if s.料.類[動] not in ('有', '是') and len(主) == 1 and (主[0] in s.料.卡) and (not 主[0].startswith(_像人) and (not s.料.是代(主[0])) or (s.詞[份[0]]['型別'] == '一群人' and s.料.卡[主[0]].get('線索', s.詞.get(主[0], {}).get('單複')) == '多')):
            return (份[0], s, 主[0])
        if s.詞[份[0]]['型別'] == '容器' and s.修(動) & 字表['均分'] or (s.料.類[動] == '做出' and (s.詞[份[0]]['型別'] in ('一群人', '容器') or 是一堆(s.名(份[0])))):
            return (份[0], *(_那個([*前們, s], {s.名(份[0])}) or (s, '')))
    return None

def _做成(s, 動) -> list:
    情形 = {v['號']: v['情形'] for v in s.料.動們}
    出 = []
    for v, k in s.料.類.items():
        if v == 動 or k != '做出':
            continue
        為了 = 情形.get(v) == '不知道' and 動 == max((x for x in s.動位 if s.動位[x] < s.動位.get(v, 0)), key=s.動位.get, default='')
        沒人做 = _要(s.動原.get(動, '')) and all((x == '空' for x in s.角色(v, '主')))
        if 為了 or 沒人做:
            出 += [x for x in s.角色(v, '受') if x in s.詞]
    return 出

def _裝什麼(s, 底) -> list:
    if 底 not in s.詞:
        return []
    return [x for x in s.角色(底, '內') if x in s.詞 and (not s.幾(x)) and (not s.單(x))] if s.詞[底]['型別'] == '容器' or _能裝(s.名(底)) else []

def _底樣(s, 底) -> str:
    return ' '.join(sorted({m for m in s.修(底) if not _是單位(m)} | {s.名(x) for x in _裝什麼(s, 底)}))

def 讀全(行們們: list) -> list:
    if any((isinstance(x, str) for x in 行們們)):
        raise TypeError('讀全 要一句一串：[基本.讀(句), …]。只有一句請叫 讀(行們)')
    句們 = [_句(x, i) for i, x in enumerate(行們們, 1)]
    出 = []
    for k, s in enumerate(句們):
        前 = 句們[:k]
        for 底 in s.詞:
            for 物 in _裝什麼(s, 底):
                出.append(語.行('每份', s.名(底), 1, s.名(物), '', '沒說', '', f'{底}@{s.i}', f'{物}@{s.i}', _底樣(s, 底)))
        配們 = _配(s, 前, 句們)
        均 = None if any((物 and 動 and (底 in 底句.每 or not 底句.單(底)) for 底句, 底, 物, 動, _ in 配們)) else _均分(s, 前)
        if 均:
            底句, 底, 物句, 物 = 均
            出.append(語.行('每份', ' '.join(map(底句.名, 底)), 1, 物句.名(物), '', '均分', '', ' '.join((f'{x}@{底句.i}' for x in 底)), f'{物}@{物句.i}', ''))
        elif not 配們 and (分 := _分成(s, 前)):
            底, 物句, 物 = 分
            出.append(語.行('每份', s.名(底), 1, 物句.名(物) if 物 in 物句.詞 else 物 and 物句.料.字(物), '', '分成', '', f'{底}@{s.i}', 物 and f'{物}@{物句.i}', _底樣(s, 底)))
        for 底, 物們 in _各份(s):
            出.append(語.行('每份', s.名(底), 1, s.名(物們[0]), ' '.join((s.幾(x) for x in 物們)), '各份', '', f'{底}@{s.i}', ' '.join((f'{x}@{s.i}' for x in 物們)), _底樣(s, 底)))
        有底 = {物 for 底句, 底, 物, _, _ in 配們 if not _是次(底句, 底)}
        多久 = {物: f'{s.幾(底) or 1} {s.名(底)}' for 底句, 底, 物, _, _ in 配們 if _是次(底句, 底) and (物 in 有底 or _是時間(底句, 底))}
        for 底句, 底, 物, 動, 值 in 配們:
            if 物 is None:
                出.append(語.行('每份', s.名(底), 1, 動, 值, '裝', '', f'{底}@{s.i}', '', _底樣(s, 底)))
                continue
            if _是時間(底句, 底) or (_是次(底句, 底) and 物 in 有底) or (物.startswith('錢') and (not (底.startswith('人') and s.料.類.get(動) in ('拿到', '交出去')))) or s.名(物)[:1].isdigit():
                continue
            if '/' in 值 and any((n['怎麼跟'] == '其中' and n['乘'] for n in s.料.數.get(物, []))):
                continue
            掉 = [d['誰'] for d in s.角 if 動 and d['號'] == 動 and (d['誰'] in s.每) and (d['誰'] != 物) and (not (物 in s.詞 and s.名(物) == s.名(d['誰']) and any((b == d['誰'] for _, b, _, _, _ in 配們)))) and (not any((b == d['誰'] and (w == 物 or w not in s.詞) or w == d['誰'] for _, b, w, _, _ in 配們)))]
            if 掉:
                出.append(語.行('不懂', '每份', f'每 {s.名(掉[0])} 不知道放哪一層', f'第{s.i}句'))
                continue
            每幾 = 底句.料.數.get(底, [])
            底幾 = 底句.幾(底) if (底 in 底句.每 or 動 == '做成') and (not any((數是(n, '每一個') and n['怎麼跟'] == '其中' for n in 每幾))) else None
            主 = 底 in s.角色(動, '主') if 動 else False
            減 = s.料.類.get(動) in _減 and (主 and (底.startswith('人') or 底句.料.是代(底) or (底.startswith('一群人') and (s.角色(動, '到') or s.修(動) & {'away'}))) or 底 in s.角色(動, '從')) and (物 not in s.角色(動, '到'))
            if 減 and 物.startswith('錢') and 底.startswith('人'):
                減 = False
            if 減 or (主 and s.料.類.get(動) in _增 and s.料.修是(物, '又一份')):
                出.append(語.行('變份', s.名(物), f"{('-' if 減 else '')}{值}", 底句.幾(底) or ('每' if 底 in 底句.每 or 底句.料.是代(底) else 底句.名(底)), 多久.get(物, ''), _界(s, 物), f'{物}@{s.i}'))
                continue
            if _界(s, 物) == '不知道':
                出.append(語.行('不懂', '每份', f'{值} 前面有個字沒讀到，不知道是不只還是最多', f'第{s.i}句'))
                continue
            if any(('比多少' in 字的用處(m['修']) and int(m['位']) > int(n['位'] or 0) for m in s.料.修.get(物, []) for n in s.料.數.get(物, []) if s.幾(物) and n['怎麼跟'] == '幾個')):
                continue
            修動 = s.修(動) if s.料.類.get(動) == '有' else s.修(動) - {'up'}
            上限 = any(('up to' in d['為什麼'] for d in s.料.全部('疑')))
            能 = 動 and s.料.類.get(動) == '有' and any((v['號'] == 動 and v['情形'] in ('不知道', '能') for v in s.料.動們))
            出.append(語.行('每份', 底句.名(底), 底幾 or 1, s.名(物), 值, _界(s, 物) or ('最多' if 上限 or 能 else '裝'), 多久.get(物, ''), f'{底}@{底句.i}', f'{物}@{s.i}', _底樣(底句, 底)))
    return 出

def _各份(s) -> list:
    出 = []
    for 底 in s.詞:
        if s.詞[底]['型別'] != '容器' and (not _能裝(s.名(底))) or s.詞[底]['單複'] != '多' or 底 in s.每 or (not (s.幾(底) or '').isdigit()):
            continue
        裝的 = s.角色(底, '帶') + [x for v, 類 in s.料.類.items() if 類 == '有' and 底 in s.角色(v, '主') for x in s.角色(v, '受')]
        裝的 += [x for v in s.料.類 if s.角色(v, '受') == [底] for x in s.角色(v, '帶')]
        物們 = [x for x in dict.fromkeys(裝的) if x in s.詞 and s.幾(x)]
        if len(物們) > 1 and len({(s.名(x), *sorted(s.修(x))) for x in 物們}) == 1 and (s.詞[物們[0]]['型別'] not in ('時間', '錢', '度量', '容器')):
            出.append((底, 物們))
    return 出

def 讀(行們: list) -> list:
    return 讀全(行們 if 行們 and isinstance(行們[0], list) else [行們])
