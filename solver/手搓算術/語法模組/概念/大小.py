# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 尺寸句 as 法
import 螺旋語 as 語
from 基本.查 import 字的用處 as 用處們, 查行
from 常識 import 問值
_兩次不同 = '換成普通的字再剖，誰對誰不一樣'
_只是沒接上 = (_兩次不同, '沒讀到', '有數，可是沒進任何一件事')
_次方 = {'面積': 2, '表面積': 2, '底面積': 2, '體積': 3}
_不是東西 = ('字', '動', '代', '度量', '錢')

@lru_cache(None)
def _多的形() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))['形']

def _種(字):
    w = 字.lower()
    if w in _多的形():
        return _多的形()[w]
    return 法._詞['形'].get(w) or 法._詞['屬'].get(w) or 法._詞['屬'].get(法._單數(w))

def _是(類們, 號) -> bool:
    return bool(re.fullmatch(f"(?:{'|'.join(類們)})\\d+", 號 or ''))

@lru_cache(None)
def _做出(動) -> bool:
    from 詞網帳 import wn
    義 = wn.synsets(動, 'v')[:1]
    return any((x.lexname() in ('verb.creation', 'verb.social') for x in 義))

class 料(查行):

    def __init__(self, 行們):
        super().__init__(行們)
        self.卡.update(((d['號'], d) for d in self.動們))
        self.疑 = {d['號'] for d in self.全部('疑') if d['為什麼'] != _兩次不同}
        self.照位 = sorted((d for d in self.全部('數') if d['位']), key=lambda d: int(d['位']))
        self.序 = sorted((k for k, d in self.卡.items() if d['位']), key=self.位)

    def 位(self, 號):
        return int(self.卡[號]['位'] or -1)

    def 迄(self, 號):
        return self.位(號) + len(self.卡[號]['原字'])

    def 小寫(self, 號):
        if 號 not in self.卡:
            return ''
        return (self.字(號) if self.卡[號].get('級') == '比較' else self.卡[號].get('原形') or self.字(號)).lower()

    def 是動(self, 號):
        return _是(('動',), 號)

    def 前一個(self, 位):
        return next((k for k in reversed(self.序) if self.位(k) < 位), None)

    def 形容誰(self, 號) -> list:
        return [m['號'] for m in self.全部('修') if m['位'] == self.卡[號]['位'] and (not self.是動(m['號'])) and (not _是(('度量',), m['號']))]

    def 有形(self):
        return {d['號'] for d in self.全部('修') if d['修'].lower() in 法._詞['形容'] and d['號'] in self.卡 and (not _是(('度量',), d['號']))}

    def 藏在後面(self, 號):
        return any((r['誰'] == 號 and r['角色'] in ('處', '從', '到', '為', '內', '時') for r in self.全部('角')))

def 何時(查, 動) -> str:
    if not 查.是動(動):
        return '沒說'
    v = 查.卡[動]
    return {'發生': v['時態'], '還沒': '還沒', '打算': '還沒', '沒說': '沒說'}.get(v['情形'], '不知道')

def _量們(查):
    出 = []
    for n in 查.照位:
        if not re.fullmatch('\\d+(?:/\\d+)?', n['值']) or n['怎麼跟'] in ('第幾', '編號', '倍', '除了'):
            continue
        號 = n['跟']
        if n['怎麼跟'] == '省略' and 查.照位[-1] is not n:
            出.append([n, None, None])
            continue
        if 號 not in 查.卡 or (not _是(('度量',), 號) and (not 法._單位(查.小寫(號).rstrip('.')))):
            continue
        冪 = next((d['修'].lower()[0] for d in 查.全部('修') if d['號'] == 號 and d['修'].lower() in ('square', 'cubic', 'sq', 'cu')), '')
        if (u := 法._單位(查.小寫(號).rstrip('.'), {'s': 'square', 'c': 'cubic'}.get(冪, ''))):
            出.append([n, 號, u[3]])
    成 = []
    for n, 號, 冪 in reversed(出):
        if 號 is None and 成 and (int(成[0][0]['位']) - int(n['位']) - len(n['原字']) <= 6):
            號, 冪 = 成[0][1:]
        if 號:
            成.insert(0, [n, 號, 冪])
    return 成

def _說哪種(查, n, 號, 界):
    說 = [r['依據'] for r in 查.全部('角') if r['誰'] == 號 and r['角色'] == '量' and (r['依據'] in 查.卡) and _種(查.小寫(r['依據']))]
    if len(set(說)) == 1:
        return (_種(查.小寫(說[0])), 說[0])
    修別人 = {(d['修'].lower(), d['位']) for d in 查.全部('修') if not _是(('度量', '動'), d['號'])}
    for k in [k for k in 查.序 if 查.迄(號) <= 查.位(k) < 界][:3]:
        if 查.位(k) == 查.迄(號) + 1 and _種(查.小寫(k)) and (len(查.形容誰(k)) == 1):
            return (_種(查.小寫(k)), k)
        if 查.是動(k) or (查.小寫(k), 查.卡[k]['位']) in 修別人:
            break
        if (種 := _種(查.小寫(k))):
            if any((r['號'] == k and r['角色'] in ('內', '屬') or (r['誰'] == k and r['角色'] == '主') for r in 查.全部('角'))):
                break
            return (種, k)
        if 查.小寫(k) not in ('each', 'every', 'its', 'one', 'either', 'all', 'outer', 'outside') and (not _是(('字',), k)):
            break
    前 = [r['號'] for r in 查.全部('角') if r['誰'] == 號 and r['角色'] == '內' and (r['號'] in 查.卡) and _種(查.小寫(r['號']))]
    前 += [m for r in 查.全部('角') if r['誰'] == 號 and 查.是動(r['號']) for m in 查.誰(r['號'], '主') if _種(查.小寫(m))]
    if not 前 and (k := 查.前一個(int(n['位']))) and (查.迄(k) + 1 == int(n['位'])) and _種(查.小寫(k)) and (not 查.是動(k)):
        前 = [k]
    return (_種(查.小寫(前[0])), 前[0]) if len(set(前)) == 1 else (None, None)

def _屬於誰(查, 屬, 號):
    看過 = set()
    while 屬 not in 看過:
        看過.add(屬)
        們 = [r['誰'] for r in 查.全部('角') if r['號'] == 屬 and r['角色'] in ('內', '屬') and (r['誰'] != 號) and (not _是(('度量',), r['誰']))]
        if any((x not in 查.卡 for x in 們)):
            主 = {r['對誰'] for r in 查.全部('連') if r['怎麼連'] == '形容'}
            return 主.pop() if len(主) == 1 else None
        們 = [x for x in 們 if not _種(查.小寫(x)) or _種(查.小寫(x)) == '邊']
        if len(們) != 1:
            return None if 們 or len(看過) > 1 else ''
        if not _種(查.小寫(們[0])):
            return 們[0]
        屬 = 們[0]
    return None

def _誰的(查, n, 號, 屬):
    if 屬 and 查.位(屬) == 查.迄(號) + 1 and (們 := 查.形容誰(屬)):
        return 們[0]
    前 = 查.前一個(int(n['位']))
    if (not 屬 or 查.位(屬) > int(n['位'])) and 前 and (查.迄(前) + 1 == int(n['位'])) and (not _是(_不是東西, 前)) and (not _種(查.小寫(前))) and (not (號 in 查.疑 and 查.藏在後面(前))):
        return 前
    if 屬 and 查.位(屬) < int(n['位']):
        if (x := _屬於誰(查, 屬, 號)) != '':
            return x
        帶 = [r for r in 查.全部('角') if r['誰'] == 屬 and r['角色'] == '帶']
        if 帶:
            前 = next((k for k in reversed(查.序[:查.序.index(屬)]) if not _是(('字',), k)), None)
            if 前 and (not _是(_不是東西, 前)):
                形 = 查.有形()
                return 前 if 前 in 形 or len(形) != 1 else 形.pop()
            們 = [m for r in 帶 for m in 查.誰(r['號'], '主')]
            return 們[0] if len(set(們)) == 1 else None
    件 = [r for r in 查.全部('角') if 查.是動(r['號']) and r['誰'] in (號, 屬) and (r['角色'] in ('受', '量', '帶', '樣', '處', '主'))]
    if not 件 and (近 := [k for k in 查.序 if 查.是動(k) and 查.位(k) < int(n['位'])]):
        件 = [{'號': 近[-1], '誰': 號, '角色': '量'}]
    件 = [r for r in 件 if r['角色'] != '主']
    if not 件:
        return None
    動 = max((r['號'] for r in 件), key=查.位)
    if 查.卡[動]['情形'] != '發生' and (not (查.卡[動]['情形'] == '還沒' and 查.類.get(動) == '是')) or any((r['號'] == 動 and r['誰'] == 屬 and (r['角色'] in ('為', '從', '到')) for r in 查.全部('角'))) or any((r['誰'] == 動 and (not 查.是動(r['號'])) for r in 查.全部('角'))):
        return None
    if any((r['號'] == 動 and r['誰'] == 屬 and (r['角色'] == '受') for r in 件)) and (_做出(查.卡[動]['原形']) or any((c['號'] == 動 and c['依據'] == '句子寫了給誰' for c in 查.全部('類')))):
        return None
    受 = [x for x in 查.誰(動, '受') if x not in (號, 屬) and (not _種(查.小寫(x))) and (not _是(('度量',), x)) and (not any((_是(('度量',), y) for y in 查.誰(x, '內'))))]
    if 受 and any((r['角色'] == '量' and r['誰'] == 號 for r in 件)):
        return None
    們 = list(dict.fromkeys(受 or 查.誰(動, '主')))
    if len(們) != 1:
        return None
    誰 = 們[0]
    if any((r['號'] == 動 and r['角色'] == '主' and (r['依據'] == '前面那個名詞') for r in 查.全部('角'))) and 誰 not in (形 := 查.有形()):
        if len(形) == 1:
            return 形.pop()
        if 查.藏在後面(誰) and any((查.卡[x].get('單複') == 查.卡[誰].get('單複') for v in 查.卡 if 查.是動(v) and v != 動 for x in 查.誰(v, '受') if x != 誰)):
            return None
    elif not 受 and 查.藏在後面(誰):
        return None
    return 誰

def _說得出(查, 誰):
    if _是(('字',), 誰):
        們 = {m for r in 查.全部('角') if r['誰'] == 誰 and r['角色'] == '樣' for m in 查.誰(r['號'], '主')}
        誰 = 們.pop() if len(們) == 1 else None
    if 誰 in 查.疑:
        return None
    if not 誰 or 誰 not in 查.卡 or _是(('字', '動', '度量', '錢'), 誰):
        return None
    修們 = [int(m['位']) for m in 查.修.get(誰, []) if m['位']]
    if 修們 and any((min(修們) < 查.位(x) < 查.位(誰) for x in 查.疑 if x in 查.卡)):
        return None
    字 = 查.小寫(誰)
    if 字 in 法._詞['裝的'] or _種(字) or (字 in 法._詞['形容'] and 字 not in 法._圖形名):
        return None
    if 字 == 'rectangle':
        if (裝 := 查.誰(誰, '內')):
            return 裝[0] if len(裝) == 1 else None
        們 = {m for v in 查.卡 if 查.是動(v) and 誰 in 查.誰(v, '樣') for m in 查.誰(v, '主') if 查.位(m) < 查.位(v)}
        return 誰 if not 們 else 們.pop() if len(們) == 1 else None
    return 誰

def 讀(行們: list) -> list:
    from 概念 import 多久, 重
    from 概念 import 相距
    return [*(_多大(行們) or ([] if 相距.讀(行們) else _光說長(行們))), *_貼著的(行們), *重.讀(行們), *多久.讀(行們)]

def 名稱(查, 誰) -> str:
    return '' if 查.是代(誰) else 查.卡[誰].get('原形', '')

def _貼著的(行們: list) -> list:
    查, 出 = (料(行們), [])
    for n in 查.照位:
        誰, 修們 = (n['跟'], [m for m in 查.修.get(n['跟'], []) if m['位'] and int(m['位']) > int(n['位'])])
        前 = next((m for m in 查.照位 if m['跟'] in 查.卡 and _是(('度量',), m['跟']) and (查.迄(m['跟']) + len(' by ') == int(n['位']))), None)
        if n['怎麼跟'] != '修' and (not 前) or not re.fullmatch('\\d+(?:/\\d+)?', n['值']) or (not 修們) or (int(修們[0]['位']) > int(n['位']) + len(n['原字']) + 1) or any((d['為什麼'] not in _只是沒接上 for d in 查.全部('疑', 號=誰))):
            continue
        字們 = [m['修'].lower() for m in 修們]
        冪 = {'square': 2, 'cubic': 3}.get(字們[0], 1)
        單位, 後 = ((字們[1:] or [''])[0] if 冪 > 1 else 字們[0], 字們[冪 > 1:][1:])
        什麼 = 查.量什麼(單位)
        if 什麼 not in ('重量', '長度') or 查.裝著(誰, 單位) or (冪 > 1 and 什麼 != '長度'):
            continue
        種 = {2: '面積', 3: '體積'}.get(冪) or ('重' if 什麼 == '重量' else _種(後[0]) if 後 and _種(後[0]) else '高' if 查.是人(誰) else '沒說')
        動 = [r['號'] for r in 查.全部('角') if r['誰'] == 誰 and 查.是動(r['號'])]
        動 = 動[0] if len(動) == 1 else ''
        if (屬 := _種(查.小寫(誰))):
            主們 = 查.誰(誰, '內') or 查.誰(誰, '屬') or (查.誰(動, '主') if 動 and 查.類.get(動) == '有' else [])
            if len(主們) == 1 and 主們[0] in 查.卡:
                誰, 種 = (主們[0], 屬)
        if 前 and 什麼 == '長度' and (冪 == 1):
            if not re.fullmatch('\\d+(?:/\\d+)?', 前['值']) or 查.量什麼(查.小寫(前['跟'])) != '長度' or (not any((r['誰'] == 誰 and r['依據'] == 'by' for r in 查.全部('角')))):
                continue
            出.append(語.行('大小', 誰, 名稱(查, 誰), '長', 前['值'], 查.正名(查.小寫(前['跟'])), 1, 動, 何時(查, 動), f"{查.字(誰)}@{查.位(誰)}、{前['原字']}@{前['位']}", '貼著'))
            種 = '寬'
        出.append(語.行('大小', 誰, 名稱(查, 誰), 種, n['值'], 查.正名(單位), 冪, 動, 何時(查, 動), f"{查.字(誰)}@{查.位(誰)}、{n['原字']}@{n['位']}", '貼著'))
    return 出

@lru_cache(None)
def 說的是多長(原形: str) -> bool:
    from 詞網帳 import wn
    return any((原形 in wn.synset(x).lemma_names() for x in ('measure.v.03', 'stretch.v.01')))

def _光說長(行們: list) -> list:
    查 = 料(行們)
    量們 = _量們(查)
    if len(量們) != 1 or 量們[0][2] != 1 or any((r['角色'] in ('比', '倍', '每', '或') for r in 查.全部('角'))):
        return []
    n, 號, _ = 量們[0]
    裡 = [r['號'] for r in 查.全部('角') if r['誰'] == 號 and r['角色'] == '內']
    物 = 裡[0] if 裡 and 裡[0] in 查.卡 and (_種(查.小寫(裡[0])) == '高') else 號
    件 = [r for r in 查.全部('角') if r['誰'] == 物 and 查.是動(r['號'])]
    if len(件) != 1 or 號 in 查.疑:
        return []
    角, 動 = (件[0]['角色'], 件[0]['號'])
    角們, 主 = ({r['角色'] for r in 查.角[動]}, 查.誰(動, '主'))
    if len(主) != 1 or 主[0] not in 查.卡 or 查.動的[動]['情形'] != '發生' or 查.修.get(號):
        return []
    主, 是 = (主[0], 查.類.get(動) == '是')
    依 = 件[0]['依據']
    if 角 == '到' and 查.往上(動):
        種 = '高'
    elif 物 != 號 or 角們 & {'從', '到', '處'} or (依 in 查.卡 and '全部' not in 用處們(查.小寫(依))):
        return []
    elif 是 and 角 in ('樣', '量'):
        if any((r['依據'] == '前面那個名詞' and r['角色'] == '主' for r in 查.角[動])):
            return []
        種 = '高' if 查.是人(主) else next((r['依據'] for r in 查.角[動] if r['角色'] == '樣' and r['誰'] == '沒寫' and (r['依據'] != '沒寫')), '沒說')
    elif 角 in ('受', '量') and (not 查.會走(主, 動)) and 查.佔著(動):
        種 = '沒說'
    else:
        return []
    誰 = _說得出(查, 主)
    if not 誰 or (查.型別(誰) in ('時間', '不明') and 種 == '沒說' and 是):
        return []
    return [語.行('大小', 誰, 名稱(查, 誰), 種, n['值'], 查.正名(查.小寫(號)), 1, 動, 何時(查, 動), f"{查.字(誰)}@{查.位(誰)}、{n['原字']}@{n['位']}", '光說長')]

def _多大(行們: list) -> list:
    查 = 料(行們)
    量們 = _量們(查)
    if not 量們 or any((r['角色'] in ('比', '倍') for r in 查.全部('角'))) or any((n['怎麼跟'] == '倍' for n in 查.照位)):
        return []
    if any((n['怎麼跟'] == '省略' and n not in [k[0] for k in 量們] and (int(n['位']) > int(量們[0][0]['位'])) for n in 查.照位)):
        return []
    if any((查.小寫(r['誰']) == 'end' and 查.卡[r['誰']].get('單複') != '多' for r in 查.全部('角') if r['誰'] in 查.卡)):
        return []
    件 = []
    for i, (n, 號, 冪) in enumerate(量們):
        界 = int(量們[i + 1][0]['位']) if i + 1 < len(量們) else 10 ** 6
        件.append([n, 號, 冪, *_說哪種(查, n, 號, 界)])
    if any((r['依據'] == 'by' and _是(('度量',), r['誰']) and (r['誰'] not in [k[1] for k in 件]) for r in 查.全部('角'))) or any((d['修'].lower() == 'combined' for d in 查.全部('修'))):
        return []
    if any((k[4] and 查.小寫(k[4]) == 'thick' for k in 件)) and (not {'長', '寬'} & {k[3] for k in 件}):
        return []
    號們 = {查.位(k) for k in 查.卡 if 查.小寫(k) in ('*', '×')}
    乘 = {r['誰'] for r in 查.全部('角') if r['依據'] == 'by'} | {乙[1] for 甲, 乙 in zip(件, 件[1:]) if any((int(甲[0]['位']) < p < int(乙[0]['位']) for p in 號們))}
    if len(件) in (2, 3) and all((k[3] is None and k[2] in (0, 1) for k in 件)) and all((k[1] in 乘 for k in 件[1:])):
        for k, 種 in zip(件, ('長', '寬', '高')):
            k[3] = 種
    if [k[3] for k in 件].count('高') == 2 and '寬' in [k[3] for k in 件]:
        for k in 件:
            k[3] = '長' if k[4] and 查.小寫(k[4]) == 'deep' else k[3]
    if any((k[4] and any((m['修'].lower() == 'side' for m in 查.修.get(k[4], []))) for k in 件)):
        for k in 件:
            k[3] = '邊' if k[3] == '長' else k[3]
    出 = []
    for n, 號, 冪, 種, 屬 in 件:
        if 種 is None and 冪 in (2, 3):
            們 = [r for r in 查.全部('角') if r['誰'] == 號 and 查.是動(r['號'])]
            每 = {'each', 'every'} & {查.小寫(k) for k in 查.卡} | {'each', 'every'} & {m['原字'].lower() for m in 查.照位}
            自己的 = 們 and all((r['角色'] == '帶' and (not 每) or 查.卡[r['號']]['原形'] in (('be', 'measure') if 每 else ('be', 'have', 'measure')) for r in 們))
            if not 自己的 or 查.小寫(號) in ('liter', 'liters', 'milliliter', 'milliliters', 'l', 'ml'):
                return []
            種 = {2: '面積', 3: '體積'}[冪]
        if 種 is None or 冪 not in (0, _次方.get(種, 1)):
            return []
        誰 = _說得出(查, _誰的(查, n, 號, 屬))
        if 屬 and 誰 and ('多' in 查.卡[誰].get('單複', 查.卡[誰].get('線索', ''))) and any((m['修'].lower() == 'total' for m in 查.修.get(屬, []))):
            return []
        出.append((誰, 種, n, 號, 冪))
    有 = {x[0] for x in 出 if x[0]}
    if len(有) == 2 and len((代 := {x for x in 有 if _是(('代',), x)})) == 1:
        有 -= 代
    if len(有) == 2 and all((_是(('代',), x) for x in 有)) and (len({查.小寫(x) for x in 有}) == 1):
        有 = {min(有, key=查.位)}
    if len(有) != 1:
        return []
    誰 = 有.pop()
    if len({k[1] for k in 出}) < len(出) or (_是(('人',), 誰) and 查.卡[誰]['原字'][0].isupper() and any((k[1] != '高' for k in 出))):
        return []
    if '邊' in {k[1] for k in 出} and 誰 not in 查.有形() and (查.小寫(誰) not in 法._圖形名) and (not any((n['原字'].lower() in ('each', 'every', 'all') for n in 查.照位))) and (not any((查.小寫(k) in ('side', 'edge') and 查.卡[k].get('單複') == '多' for k in 查.卡))):
        return []
    動 = {r['號'] for _, _, n, 號, _ in 出 for r in 查.全部('角') if r['誰'] == 號 and 查.是動(r['號'])}
    動 = 動.pop() if len(動) == 1 else ''
    return [語.行('大小', 誰, 名稱(查, 誰), 種, n['值'], 查.卡[號].get('原形', 查.小寫(號)), 冪, 動, 何時(查, 動), f"{查.卡[誰]['原字']}@{查.位(誰)}、{n['原字']}@{n['位']}", '大小') for _, 種, n, 號, 冪 in 出]

def 名字(行們, 號) -> str:
    查 = 料(行們)
    起 = min([查.位(號), *(int(d['位']) for d in 查.全部('修') if d['號'] == 號 and d['位'] and (int(d['位']) < 查.位(號)))])
    詞 = [d['修'] for d in sorted((d for d in 查.全部('修') if d['號'] == 號 and d['位'] and (問值.問(d['修'], '第幾') or not 查.量什麼(d['修'])) and (起 <= int(d['位']) < 查.位(號))), key=lambda d: int(d['位']))]
    主 = [查.卡[x]['原字'] + "'s" for x in 查.誰(號, '屬') if not _是(('代',), x)]
    裡 = [x for x in 查.誰(號, '內') if not _種(查.小寫(x)) and (not _是(('度量',), x))]
    return ' '.join([*主, *詞, 查.卡[號]['原字'], *(['of', 查.卡[裡[0]]['原字']] if len(裡) == 1 and 查.位(裡[0]) == 查.迄(號) + 4 else [])])
