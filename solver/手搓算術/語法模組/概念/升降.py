# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 漲跌讀者
import 螺旋語 as 語
from 基本.查 import 動作類, 變哪邊, 字的用處
from 概念 import 價錢, 接和剪
from 概念.大小 import _種, 料
from 概念.幾成 import _是價錢
_不算 = ('錢', '時間')
_自己變的 = {'長度': 'height', '重量': 'weight'}

@lru_cache(1)
def _早晚字() -> dict:
    表 = json.loads((Path(__file__).resolve().parents[1] / '漲跌讀者.json').read_text(encoding='utf-8'))
    return {**dict.fromkeys(表['原來'], '起初'), **dict.fromkeys(表['現在'], '現在')}

def 早晚(字: str) -> str:
    return _早晚字().get(字.lower(), '')

@lru_cache(None)
def _往哪(動: str, 小字: str) -> str:
    if 小字:
        向 = 價錢.向(小字)
        return {'漲': '升', '跌': '降'}.get(向, '')
    from 詞網帳 import wn
    if not 價錢.向(動, True) and (義 := wn.synsets(動, 'v')) and (義[0].lexname() == 'verb.motion'):
        return ''
    return {'漲': '升', '跌': '降'}.get(價錢.向(動, True), '') or {'變多': '升', '變少': '降'}.get(變哪邊(動), '')

@lru_cache(None)
def _是跳(動: str) -> bool:
    from 詞網帳 import wn
    義 = wn.synsets(動, 'v')[:1]
    return any((x.name() == 'jump.v.01' for s in 義 for p in s.hypernym_paths() for x in p))

def _是動物(查, 量) -> bool:
    return 查.型別(量) == '動物' or (查.型別(量) == '不明' and any((d['號'] == 量 and d['型別'] == '動物' for d in 查.全部('候'))))

@lru_cache(None)
def _是數量(原形: str) -> bool:
    from 詞網帳 import wn
    們 = wn.synsets(原形, 'n')[:3]
    上 = [{y.name() for p in s.hypernym_paths() for y in p} for s in 們]
    return any(('abstraction.n.06' in x or 'abstract_entity.n.01' in x for x in 上))

@lru_cache(1)
def _得失() -> list:
    return json.loads((Path(__file__).resolve().parents[1] / '教材/讀者/量升降句/觸發.json').read_text(encoding='utf-8'))['得失']

def 長胖長高(動: str, 單位: str) -> str:
    return next(('升' if 動 in d['得'] else '降' for d in _得失() if d['量'] in _自己變的.values() and 單位 in d['單位'] and (動 in d['得'] + d['失'])), '')

def _比的向(查, 動) -> str:
    if 動['原形'] == 'be' or 查.誰(動['號'], '比'):
        return ''
    from 概念.比較 import 字表
    表 = 字表()
    們 = {查.卡[r['依據']]['原形'].lower() for r in 查.角.get(動['號'], []) if r['角色'] == '量' and r['依據'] in 查.卡 and (查.卡[r['依據']].get('級') == '比較')}
    出 = {'升' if w in 表['屬性多'] or w in 表['多'] or w == 'high' else '降' if w in 表['屬性少'] or w in 表['少'] or w == 'low' else '' for w in 們}
    return 出.pop() if len(出) == 1 else ''

def _方向(查, 動) -> str:
    if (向 := _比的向(查, 動)):
        return 向
    類們 = {_自己變的.get(查.量什麼(查.卡[r['誰']]['原形'])) for r in 查.角.get(動['號'], []) if r['角色'] in ('受', '量') and 查.型別(r['誰']) == '度量'} - {None}
    for d in _得失():
        if {d['量']} == 類們 and 動['原形'] in d['得'] + d['失']:
            return '升' if 動['原形'] in d['得'] else '降'
    from 移轉部件 import 字
    小 = [m['修'].lower() for m in 查.修.get(動['號'], []) if m['修'].lower() in ('up', 'down') and f"{動['原形']} {m['修'].lower()}" not in 字['不是進出']]
    return _往哪(動['原形'], 小[0] if len(小) == 1 else '') or _中文往哪().get(動['原字'], '')

def _誰的(查, 量):
    們 = list(dict.fromkeys((r['誰'] for r in 查.角.get(量, []) if r['角色'] in ('屬', '內', '處') and (not (r['角色'] == '內' and _說了幾個(查, r['誰']))))))
    return 們[0] if len(們) == 1 else None if 們 else ''

def _說了幾個(查, 號) -> bool:
    return any((n['值'][:1].isdigit() and (not 查.數是(n, '一個')) for n in 查.數.get(號, [])))

def _個數(查, 號) -> bool:
    return any((n['值'] == 'number' for n in 查.數.get(號, [])))

def _數們(查, 號) -> list:
    們 = 查.數.get(號) or [n for n in 查.數.get('', []) if n['位'] and n['位'] == 查.卡.get(號, {}).get('位')]
    return [n for n in 們 if n['值'].lstrip('-')[:1].isdigit() or n['值'] == 'x']

def 說自己(原字: str) -> bool:
    return not 原字.isascii() and 原字 in _中文往哪() and (原字 not in ('多', '少', '翻'))

def _主詞(查, 動號):
    主 = 查.誰(動號, '主')
    受 = 查.誰(動號, '受')
    if len(受) == 1 and _變成多少(查, 動號) and (主 == ['空'] or (len(主) == 1 and 查.是人(主[0]) and (查.型別(受[0]) != '度量'))):
        主 = 受
    無數 = not any((n['值'][:1].isdigit() for n in 查.全部('數')))
    if 主 == ['空'] and len(受) == 1 and (_兩頭(查, 動號) or 查.誰(動號, '量') or 無數):
        主 = 受
    if len(主) != 1 or 主[0] not in 查.卡:
        return None
    主 = 主[0]
    if _個數(查, 主):
        return (主, '', '個數')
    if 查.是代(主):
        return (主, '', '')
    計時 = 查.型別(主) == '時間' and 查.卡[主]['原形'] == 'time' and any((m['號'] == 主 for m in 查.全部('修')))
    if 查.型別(主) in _不算 and (not 計時) or (查.數.get(主) and any((not 查.數是(n, '一個') for n in 查.數[主]))):
        return None
    if 查.型別(主) == '一群人' and (not _誰的(查, 主)) and (頭 := _兩頭(查, 動號)) and all((查.型別(r['誰']) in ('人', '') or r['誰'].startswith('字') for r in 頭.values())):
        return (主, '', '個數')
    的 = _誰的(查, 主)
    if _獨立的(查, 主, 的):
        return (主, '', '')
    if (種 := _種(查.小寫(主))) not in (None, '高'):
        if 的 and (not 無數) and (種 in ('長', '寬')) and (查.類.get(動號) not in ('是', '有')) and _方向(查, 查.動的[動號]):
            return (的, '', 種)
        return (主, 的, 種) if 無數 and 的 is not None else None
    if _是價錢(查.小寫(主)) or re.fullmatch(漲跌讀者._價, 查.小寫(主)):
        return None
    return None if 的 is None else (主, 的, '')

def _變成多少(查, 動號) -> bool:
    們 = 查.誰(動號, '到')
    return len(們) == 1 and len(_數們(查, 們[0])) == 1 and (查.型別(們[0]) == '度量' or 查.字(們[0]) in ('%', 'percent') or _原來的(查, 們[0]))

def _原來的(查, 號) -> bool:
    n = _數們(查, 號)
    return len(n) == 1 and '/' in n[0]['值'] and (n[0]['怎麼跟'] in ('其中', '省略', '幾個')) and (any((m['修'].lower() in _原來字() for m in 查.修.get(號, []))) or any((查.是代(x) for x in 查.誰(號, '屬'))))

def _獨立的(查, 主, 的) -> bool:
    字 = 查.小寫(主)
    說多少 = any((_說了幾個(查, x) for x in 查.誰(主, '內')))
    return 的 == '' and 查.卡[主].get('單複') == '單' and (說多少 or any((d['號'] == 主 and d['怎麼'] == '前面的' for d in 查.全部('提到')))) and all((早晚(m['修']) for m in 查.修.get(主, []))) and bool(_是價錢(字) or re.fullmatch(漲跌讀者._價, 字) or _種(字) not in (None, '高') or 查.量什麼(查.卡[主]['原形']) or _是數量(查.卡[主]['原形']))

def _何時(查, 動號, 量) -> str:
    頭一次 = any((t['號'] == 量 and t['怎麼'] == '新的' for t in 查.全部('提到')))
    們 = [早晚(m['修']) for m in 查.修.get(量, []) if 早晚(m['修']) and (not (頭一次 and m['修'].lower() == 'new'))]
    們 += ['起初' for m in 查.修.get(動號, []) if '一開始' in 字的用處(m['修'].lower())]
    for r in 查.角.get(動號, []):
        if r['角色'] != '時':
            continue
        字 = 查.字(r['誰']).lower()
        用 = 字的用處(字)
        if '現在' in 用 or '一開始' in 用:
            們.append('現在' if '現在' in 用 else '起初')
        elif 字 not in ('then', 'first') and (r['依據'] or '').lower() in ('at', 'by', 'in', 'on', ''):
            們.append(r['誰'])
    們 = list(dict.fromkeys(們))
    return '' if not 們 else 們[0] if len(們) == 1 else '不清楚'

def _單位(查, 號, 計時=False):
    if 號 not in 查.卡 or 查.是代(號) or (查.型別(號) in _不算 and (not (計時 and 查.型別(號) == '時間'))) or 查.誰(號, '內'):
        return None
    return '' if 號.startswith('字') else 號

def _自己變(查, 量, 哪種, 單) -> bool:
    if 哪種 == '個數' or (not 查.是代(量) and _是數量(查.卡[量].get('原形') or '') and (查.型別(量) not in ('人', '動物', '車', '植物', '東西', '容器'))):
        return True
    類 = 查.量什麼(查.卡[單]['原形']) if 單 else ''
    if not 查.是代(量) and 查.型別(量) == '東西' and ('measure' in (查.卡[量].get('屬於') or '').split()) and (_獨立的(查, 量, 哪種) or 查.誰(量, '屬')):
        return True
    if 單 and 查.卡[單].get('原形') == 'degree':
        return True
    if 查.是代(量):
        return 查.字(量).lower() == 'it' or 類 in _自己變的
    return 類 in _自己變的

@lru_cache(1)
def 總稱() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parents[1] / '自己翻倍.json').read_text(encoding='utf-8'))['總稱'])

@lru_cache(None)
def 記的是(名: str) -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parents[1] / '自己翻倍.json').read_text(encoding='utf-8'))['數的是'].get(名, ()))

@lru_cache(1)
def 倍變() -> dict:
    import 概念詞
    return {w: str(k) for w, k in 概念詞.值表('吸附·倍變', '倍').items()}

def 幾倍(字: str) -> str:
    import 數詞
    字 = 字.lower()
    return 倍變().get(字) or str(數詞.整數詞().get(字.removesuffix('fold').rstrip('-'), '') if 字.endswith('fold') else '')

@lru_cache(1)
def _乘除() -> dict:
    表 = json.loads((Path(__file__).resolve().parent / '字表_數之間.json').read_text(encoding='utf-8'))['做']
    return {w: 算 for w, 算 in 表.items() if 算 in ('乘', '除')}

def 是乘除(動: str) -> bool:
    return 動 in _乘除()

def _倍(查, 動):
    if (算 := _乘除().get(動['原形'])):
        們 = [n for r in 查.角.get(動['號'], []) if r['角色'] == '量' and r['依據'].lower() == 'by' for n in 查.數.get(r['誰'], [])]
        if len(們) != 1 or not re.fullmatch('\\d+' if 算 == '除' else '\\d+(?:\\.\\d+|/\\d+)?', 們[0]['值']) or (算 == '除' and (not int(們[0]['值']))):
            return None
        return (們[0]['值'], 們[0]['位'])
    if (值 := 幾倍(動['原字'])):
        return (值, 動['位'])
    if _方向(查, 動) == '升':
        return next(((v, m['位']) for m in 查.修.get(動['號'], []) if (v := 幾倍(m['修']))), None)
    半 = [n for x in 查.誰(動['號'], '處') for n in 查.數.get(x, []) if n['值'] == '1/2' and n['怎麼跟'] == '省略']
    if 半 and 動['原形'] == 'cut' and all((查.小寫(x).split()[-1] in 總稱() for x in 查.誰(動['號'], '受'))):
        return ('1/2', 半[0]['位'])
    return None

def _手上全部(查, 動, 主) -> str:
    for v in 查.動們:
        字們 = 查.誰(v['號'], '受')
        if int(v['位']) > int(動['位']) and v['原形'] in ('have', 'leave') and (len(字們) == 1) and (字們[0] in 查.卡) and (查.小寫(字們[0]) == 'what') and (int(查.位(字們[0])) == int(動['位']) + len(動['原字']) + 1):
            人 = 查.誰(v['號'], '主')
            if len(人) == len(主) == 1 and (人 == 主 or 查.是代(人[0])):
                return 字們[0]
    return ''

def _中文變幾倍(查, 動) -> list:
    角們, 主, 受 = (查.角.get(動['號'], []), 查.誰(動['號'], '主'), 查.誰(動['號'], '受'))
    if 動['情形'] not in ('發生', '沒說') or any((r['角色'] in ('每', '到', '從') for r in 角們)) or any((查.字(x) not in _原來字() for x in 查.誰(動['號'], '比'))):
        return []
    成了 = [(n, r['角色']) for r in 角們 if r['角色'] in ('變成', '量') for n in 查.數.get(r['誰'], []) if n['怎麼跟'] in ('倍', '省略')]
    if (自己是 := 幾倍(動['原形'])):
        型, 值, 位, 向 = ('倍', 自己是, 動['位'], '降' if '/' in 自己是 else '升')
    elif len(成了) == 1 and 成了[0][1] == '變成' and (成了[0][0]['值'] != 'x'):
        n = 成了[0][0]
        型, 值, 位, 向 = ('倍', n['值'], n['位'], '降' if '/' in n['值'] else '升')
    elif len(成了) == 1 and (n := 成了[0][0])['值'] != 'x' and ((n['怎麼跟'] == '倍') == ('/' not in n['值'])) and (往 := (_方向(查, 動) or _中文往哪().get(動['原形'], ''))):
        if 往 == '降' and '/' not in n['值']:
            return []
        型, 值, 位, 向 = ('成', n['值'], n['位'], 往)
    else:
        return []
    量 = (受 or 主 or [''])[0]
    if len(主) > 1 or len(受) > 1 or 量 not in 查.卡 or (查.型別(量) in ('人', '一群人', '地方', '時間', '度量')) or _是價錢(查.字(量)) or 查.數.get(量):
        return []
    的 = 查.誰(量, '屬') or 查.誰(量, '處') or [x for x in 主 if 受 and x != '空']
    if len(的) > 1:
        return []
    return [語.行('升降', 量, *的, *([''] if not 的 else []), '手上' if 的 and 型 == '倍' else '' if 的 else '個數', 向, 型, 值, '', _何時(查, 動['號'], 量), 動['號'], 位, '升降')]

@lru_cache(1)
def _中文往哪() -> dict:
    return json.loads((Path(__file__).resolve().parents[1] / '自己翻倍.json').read_text(encoding='utf-8'))['中文往哪']

@lru_cache(1)
def _原來字() -> frozenset:
    return frozenset((w for w, k in _早晚字().items() if k == '起初')) | frozenset(__import__('基本.查', fromlist=['用處的字']).用處的字('一開始'))

def _變倍(查, 動, 倍) -> list:
    角們 = [r for r in 查.角.get(動['號'], []) if not (是乘除(動['原形']) and r['角色'] == '量')]
    if 動['情形'] not in ('發生', '沒做') or any((r['角色'] in ('每', '比', '倍', '量') or (r['角色'] == '時' and 查.卡.get(r['誰'], {}).get('單複') == '多') for r in 角們)):
        return []
    主, 受 = (查.誰(動['號'], '主'), 查.誰(動['號'], '受'))
    if 主 == ['空'] and len(受) == 1:
        主, 受 = (受, [])
    量 = (受 or 主 or [''])[0]
    if 動['情形'] == '發生' and (not 受) and (剩 := _手上全部(查, 動, 主)):
        return [語.行('升降', 剩, 主[0], '手上', '降' if '/' in 倍[0] else '升', '倍', 倍[0], '', '', 動['號'], 倍[1], '升降')]
    if len(主) != 1 or len(受) > 1 or 主[0] == '空' or (量 not in 查.卡 and (not 查.是代(量))) or any((n['值'] != 'number' for n in 查.數.get(量, []))):
        return []
    字, 屬 = (查.小寫(量).split()[-1], 查.誰(量, '屬'))
    if 查.型別(量) in ('時間', '度量') or _是價錢(字) or re.fullmatch(漲跌讀者._價, 查.小寫(量)) or (_種(字) not in (None, '高')):
        return []

    def 寫(的, 哪種):
        return [語.行('升降', 量, 的, 哪種, '降' if F(倍[0]) < 1 or _乘除().get(動['原形']) == '除' else '升', '倍' if 動['情形'] == '發生' else '沒變', 倍[0], '', _何時(查, 動['號'], 量), 動['號'], 倍[1], '升降')]
    堆 = 字 in 總稱() or (查.卡.get(量, {}).get('單複') == '多' and (not _個數(查, 量)))
    if 受 and 查.是代(量):
        return 寫(主[0], '手上')
    if 受:
        if len(屬) != 1 or not (查.是代(屬[0]) or 屬[0] == 主[0] or 屬[0] in 查.動的):
            return []
        return 寫(主[0], '手上' if 堆 or _個數(查, 量) else '') if 堆 or _個數(查, 量) or _是數量(查.卡[量].get('原形') or '') else []
    if 堆:
        return 寫(屬[0], '手上') if len(屬) == 1 else []
    頭 = _主詞(查, 動['號'])
    return 寫(*頭[1:]) if 頭 and _自己變(查, 量, 頭[2], '') else []

def _兩頭(查, 動號) -> dict:
    們 = {色: [r for r in 查.角.get(動號, []) if r['角色'] == 色] for 色 in ('從', '到')}
    return {色: rs[0] for 色, rs in 們.items()} if all((len(rs) == 1 and len(_數們(查, rs[0]['誰'])) == 1 for rs in 們.values())) else {}

def 各自的時候(查, 動號) -> dict:
    頭 = _兩頭(查, 動號)
    時們 = [r['誰'] for r in 查.角.get(動號, []) if r['角色'] == '時' and r['誰'] in 查.卡 and (查.型別(r['誰']) == '時間') and (not 查.數.get(r['誰']))]
    if not 頭 or len(時們) != 2:
        return {}
    數位 = {r['誰']: int(_數們(查, r['誰'])[0]['位']) for r in 頭.values()}
    前, 後 = sorted(數位, key=數位.get)
    甲, 乙 = sorted(時們, key=lambda x: int(查.位(x)))
    return {前: 甲, 後: 乙} if 數位[前] < int(查.位(甲)) < 數位[後] < int(查.位(乙)) else {}

def _比兩頭(查, 動) -> str:
    from 基本.換寫 import 會變的
    if not (頭 := _兩頭(查, 動['號'])) or not 會變的(動['原字']):
        return ''
    甲, 乙 = (_數們(查, 頭[色]['誰'])[0]['值'] for 色 in ('從', '到'))
    return '' if 'x' in (甲, 乙) or 甲 == 乙 else '升' if F(乙) > F(甲) else '降'

def _變成幾倍大(查, 動) -> list:
    from 尺寸句 import 說尺寸的字
    from 數詞 import 倍數詞
    們 = [n for n in 查.全部('數') if n['怎麼跟'] == '倍' or (n['怎麼跟'] == '省略' and n['原字'].lower() in 倍數詞)]
    主 = 查.誰(動['號'], '主')
    if 動['情形'] != '發生' or not (動['原形'] in ('become', 'grow') or (動['原形'] == 'be' and (_何時(查, 動['號'], (主 or [''])[0]) == '現在' or _過了那件事(查, 動['號'])))) or len(們) != 1 or (len(主) != 1) or (len(查.動們) != 1):
        return []
    大 = [d for d in 查.全部('字') if d['原字'].lower() in 說尺寸的字('形')]
    if len(大) != 1 or [d['原字'].lower() for d in 查.全部('字')].count('as') > 1 or any((r['角色'] == '比' and r['誰'] in 查.卡 for r in 查.全部('角'))) or (not (查.是代(主[0]) or 查.型別(主[0]) not in ('人', '時間', '錢', '度量'))):
        return []
    值 = 們[0]['值'].rstrip('*')
    return [語.行('升降', 主[0], '', '長', '降' if '/' in 值 else '升', '倍', 值, '', _何時(查, 動['號'], 主[0]), 動['號'], 們[0]['位'], '升降')]

def _變(查, 動) -> list:
    if (大 := _變成幾倍大(查, 動)):
        return 大
    if not 動['原字'].isascii() and (中 := _中文變幾倍(查, 動)):
        return 中
    if (倍 := _倍(查, 動)):
        return _變倍(查, 動, 倍)
    向, 頭 = (_方向(查, 動) or _比兩頭(查, 動) or ('變' if '變了多少' in 字的用處(動['原形']) and any(('x' in (n['值'], n['原字']) for n in 查.全部('數'))) else ''), _主詞(查, 動['號']))
    if 頭 and any((r['角色'] == '受' and r['誰'] != 頭[0] and (查.型別(r['誰']) != '度量') and (r['依據'] != '前面那個名詞') for r in 查.角.get(動['號'], []))) and any((查.型別(x) == '度量' and 查.量什麼(查.卡[x]['原形']) == '長度' for x in 查.誰(動['號'], '量'))) and (動['原形'] != 'add'):
        return []
    if not 向 or not 頭 or 動['情形'] not in ('發生', '沒說', '沒做') or (動['原形'] == 'add' and (查.是人(頭[0]) or '成批的' in 字的用處(查.卡.get(頭[0], {}).get('原形') or '') or (查.型別(頭[0]) == '地方' and (not any((查.型別(x) == '度量' for x in 查.誰(動['號'], '受'))))))):
        return []
    if 動['情形'] == '沒做':
        量, 的, 哪種 = 頭
        角們 = 查.角.get(動['號'], [])
        if not any((r['角色'] == '受' and r['誰'] != 量 for r in 角們)) and (not 查.是代(量)) and (_自己變(查, 量, 哪種, '') or 哪種 in ('重', '長', '寬', '深', '高')) and (not any((n['值'][:1].isdigit() for n in 查.全部('數')))):
            return [語.行('升降', 量, 的, 哪種, 向, '沒變', '', '', _何時(查, 動['號'], 量), 動['號'], 動['位'], '升降')]
        return []
    量, 的, 哪種 = 頭
    角們 = 查.角.get(動['號'], [])
    if any((r['角色'] in ('每', '比', '倍') for r in 角們)) or any((查.誰(r['誰'], '每') for r in 角們 if r['誰'] in 查.卡)):
        return []
    時, 出, 各時 = (_何時(查, 動['號'], 量), [], 各自的時候(查, 動['號']))
    for r in 角們:
        if r['誰'] == 量:
            continue
        if r['角色'] == '到' and r['依據'] == '被動的主詞':
            return []
        型 = {'到': '到', '從': '從'}.get(r['角色']) or ('差' if r['角色'] in ('量', '受') else '')
        們 = _數們(查, r['誰'])
        if not 型 or len(們) != 1:
            continue
        n, 單 = (們[0], _單位(查, r['誰'], 查.型別(量) == '時間'))
        成 = 查.字(r['誰']) in ('%', 'percent') or (單 == '' and '/' in n['值'])
        if r['角色'] == '受' and (not 成) and (查.型別(量) == '一群人' and 查.型別(r['誰']) != '人' or (查.是代(量) and 查.型別(r['誰']) not in ('度量', '地方', '時間', '錢', '不明', ''))):
            return []
        if 型 == '到' and _原來的(查, r['誰']):
            return [語.行('升降', 量, 的, 哪種, 向, '倍', n['值'].rstrip('*'), '', 時, 動['號'], n['位'], '升降')]
        if 單 is None or (成 and 型 != '差') or (not _自己變(查, 量, 哪種, 單)) or ((查.是人(量) or (_是動物(查, 量) and _是跳(動['原形']))) and 查.量什麼(查.卡[單]['原形'] if 單 else '') == '長度' and (動['原形'] not in ('grow', 'shrink')) and (not 說自己(動['原字']))):
            return []
        出.append(語.行('升降', 量, 的, 哪種, 向, '成' if 成 else 型, n['值'], '' if 成 else 單, 各時.get(r['誰'], 時), 動['號'], n['位'], '升降'))
    if not 出 and (半 := [n for n in 查.全部('數') if '/' in n['值'] and n['怎麼跟'] == '省略']) and (len(半) == 1) and (len(查.動們) == 1):
        出 = [語.行('升降', 量, 的, 哪種, 向, '成', 半[0]['值'], '', 時, 動['號'], 半[0]['位'], '升降')]
    if not 出 and (not any((r['角色'] == '受' and r['誰'] != 量 for r in 角們))) and (not 查.是代(量)) and (_自己變(查, 量, 哪種, '') or 哪種 in ('重', '長', '寬', '深', '高')) and (not any((n['值'][:1].isdigit() for n in 查.全部('數')))):
        出 = [語.行('升降', 量, 的, 哪種, 向, '沒說', '', '', 時, 動['號'], 動['位'], '升降')]
    return 出

def _連本來(查, 出) -> list:
    return [*(_本來多少(查, 出) or _插著說多長(查, 出)), *出]

def _插著說多長(查, 出) -> list:
    d = 語.拆(出[0])[1] if 出 else {}
    誰, 們 = (d.get('量', ''), [])
    if 誰 not in 查.卡 or 查.型別(誰) in _不算:
        return []
    for 號 in {r['號'] for r in 查.全部('連') if r['怎麼連'] == '形容' and r['對誰'] == 誰 and (r['號'] in 查.動的)} - {d['動']}:
        v, 樣 = (查.動的[號], 查.誰(號, '樣'))
        if v['情形'] == '發生' and (v['原形'] == 'be' and len(樣) == 1 and (種 := _種(查.小寫(樣[0]))) or (v['原形'] in ('measure', 'weigh') and (not 樣) and ((種 := '') is not None))):
            們 += [(種, x) for 色 in ('量', '受') for x in 查.誰(號, 色)]
    們 += [('', x) for 帶 in 查.誰(誰, '帶') if 帶 in 查.卡 and (查.卡[帶].get('原形') or '').lower() in ('length', 'height', 'weight') for x in 查.誰(帶, '內')]
    類 = 查.量什麼(查.卡[d['單位']]['原形']) if d['單位'] in 查.卡 else ''
    們 = [(種, x, 查.數[x][0]) for 種, x in 們 if 查.型別(x) == '度量' and len(查.數.get(x, [])) == 1 and (查.量什麼(查.卡[x]['原形']) in ({類} if 類 else {'長度', '重量'}))]
    return [語.行('量值', 誰, d['誰的'], 種, n['值'], x, '起初', d['動'], n['位'], '升降') for 種, x, n in 們] if len(們) == 1 and 們[0][2]['值'][:1].isdigit() else []

def _本來多少(查, 出) -> list:
    d = 語.拆(出[0])[1] if 出 else {}
    內 = [x for x in 查.誰(d.get('量', ''), '內') if x in 查.卡]
    們 = _數們(查, 內[0]) if len(內) == 1 else []
    if len(們) != 1 or 查.型別(內[0]) in ('錢', '時間') or (not _是數量(查.卡[d['量']].get('原形') or '')) or any((not 查.數是(n, '一個') for n in 查.數.get(d['量'], []))) or (not 們[0]['值'][:1].isdigit()) or 查.數是(們[0], '一個'):
        return []
    return [語.行('量值', d['量'], d['誰的'], d['哪種'], 們[0]['值'], 內[0], '起初', d['動'], 們[0]['位'], '升降')]

def _是(查, 動) -> list:
    頭 = _主詞(查, 動['號'])
    到達 = 動['原形'] == 'reach'
    變成 = 動['原形'] == 'become' or 到達
    if 頭 and 查.型別(頭[0]) == '時間' and (not 變成):
        return []
    if not 頭 or 動['情形'] != '發生' or (not 變成 and (查.類.get(動['號']) != '是' or 動['原形'] != 'be')):
        return []
    量, 的, 哪種 = 頭
    if any((r['依據'] == 'in' for r in 查.角.get(量, []))) and (_往哪(查.小寫(量), '') or '變了多少' in 字的用處(查.小寫(量))):
        return []
    樣 = 查.誰(動['號'], '受') if 到達 else 查.誰(動['號'], '樣')
    們 = _數們(查, 樣[0]) if len(樣) == 1 else []
    if (短了 := _現在差多少(查, 動, 頭, 樣)):
        return 短了
    if len(們) != 1 or 查.誰(動['號'], '從') or 查.誰(動['號'], '到') or (查.型別(量) == '地方') or 查.誰(動['號'], '量') or 查.誰(動['號'], '比') or (們[0]['怎麼跟'] not in ('幾個', '省略')):
        return []
    問錢 = 動['原形'] == 'be' and 查.是代(量) and (們[0]['值'] == 'x') and (樣[0] in 查.卡) and (查.型別(樣[0]) == '錢')
    單 = 樣[0] if 問錢 else _單位(查, 樣[0], 查.型別(量) == '時間')
    if 單 is None or (單 and 查.誰(單, '每')) or (到達 and (not (單 and 查.卡[單].get('原形') == 'degree'))):
        return []
    if 查.是代(量):
        if 查.字(量).lower() != 'it' or (not 單 and _何時(查, 動['號'], 量) not in ('現在', '起初')):
            return []
        if 單 and (查.量什麼(查.卡[單]['原形']) == '時間' or (查.量什麼(查.卡[單]['原形']) == '長度' and (not _何時(查, 動['號'], 量)))):
            return []
    elif 哪種 != '個數' and (not _獨立的(查, 量, 的)) and (not (單 and 查.卡[單].get('原形') == 'degree' and (查.卡[量].get('原形') in ('high', 'low')))) and (查.型別(量) in ('人', '動物', '車', '植物', '東西', '容器') or not _是數量(查.卡[量].get('原形') or '')):
        return []
    時 = _何時(查, 動['號'], 量) or '起初' * (動['時態'] == '更早') or ('過去' if 動['時態'] == '過去' else '現在' if any(('現在' in 字的用處(w) for w in 查.有字)) else '')
    if 變成:
        return [語.行('升降', 量, 的, 哪種, '變', '到', 們[0]['值'], 單, _何時(查, 動['號'], 量), 動['號'], 們[0]['位'], '升降')]
    return [語.行('量值', 量, 的, 哪種, 們[0]['值'], 單, 時, 動['號'], 們[0]['位'], '升降')]

def _過了那件事(查, 動號) -> bool:
    return any((r['角色'] == '時' and (r['依據'] or '').lower() == 'after' for r in 查.角.get(動號, []) if r['誰'] in 查.卡))

def _現在差多少(查, 動, 頭, 樣) -> list:
    from 概念.比較 import 字表
    差們 = [r for r in 查.角.get(動['號'], []) if r['角色'] == '量' and len(_數們(查, r['誰'])) == 1]
    if len(差們) != 1 or len(樣) != 1 or 查.卡.get(樣[0], {}).get('級') != '比較' or 查.誰(動['號'], '比') or (_何時(查, 動['號'], 頭[0]) != '現在' and (not _過了那件事(查, 動['號']))):
        return []
    字, 表 = (查.卡[樣[0]]['原形'].lower(), 字表())
    向 = '升' if 字 in 表['屬性多'] or 字 in 表['多'] else '降' if 字 in 表['屬性少'] or 字 in 表['少'] else ''
    單, n = (_單位(查, 差們[0]['誰']), _數們(查, 差們[0]['誰'])[0])
    if not 向 or 單 is None or (n['值'] == 'x' and (not 單)):
        return []
    return [語.行('升降', *頭, 向, '差', n['值'], 單, '', 動['號'], n['位'], '升降')]

def _有(查, 動) -> list:
    主, 受 = (查.誰(動['號'], '主'), 查.誰(動['號'], '受'))
    if 查.類.get(動['號']) != '有' or 動['情形'] != '發生' or len(主) != 1 or (len(受) != 1) or (主[0] not in 查.卡) or (受[0] not in 查.卡) or 查.是代(受[0]):
        return []
    量, 內 = (受[0], [x for x in 查.誰(受[0], '內') if x in 查.卡])
    們 = _數們(查, 內[0]) if len(內) == 1 else []
    if len(們) != 1 or 查.型別(量) in _不算 or 查.型別(內[0]) in _不算 or (_種(查.小寫(量)) is not None) or (not _是數量(查.卡[量].get('原形') or '')) or (查.卡[量].get('單複') != '單') or any((not 查.數是(n, '一個') for n in 查.數.get(量, []))):
        return []
    if 查.型別(量) in ('人', '動物', '車', '植物', '東西', '容器', '食物'):
        return []
    時 = _何時(查, 動['號'], 量) or '起初' * (動['時態'] == '更早') or ('過去' if 動['時態'] == '過去' else '現在')
    return [語.行('量值', 量, 主[0], '', 們[0]['值'], '' if 內[0].startswith('字') else 內[0], '過去' if 時.startswith('字') else 時, 動['號'], 們[0]['位'], '升降')]

def _一個一個(查, 動) -> list:
    主, 受, 類 = (查.誰(動['號'], '主'), 查.誰(動['號'], '受'), 查.類.get(動['號']))
    if 動['情形'] != '發生' or len(主) != 1:
        return []
    if 類 == '是' and 動['原形'] == 'be':
        量, 們 = (主[0], 查.誰(動['號'], '樣'))
    elif 類 in ('有', '拿到') and len(受) == 1:
        量, 們 = (受[0], [x for d in 查.全部('並列') for x in d['號們'].split('、')])
    else:
        return []
    if len(們) < 2 or 量 not in 查.卡 or 查.卡[量].get('單複') != '多' or (查.型別(量) in (*_不算, '度量', '人', '動物', '東西', '容器', '食物')) or (not _是數量(查.卡[量].get('原形') or '')):
        return []
    字位 = {d['號']: d['位'] for d in 查.全部('字')}
    數們 = [next((n for n in 查.全部('數') if n['跟'] == x and x in 查.卡 or n['位'] == 字位.get(x, '無')), None) for x in 們]
    if any((n is None or not n['值'][:1].isdigit() for n in 數們)):
        return []
    度 = lambda x: x in 查.卡 and (not x.startswith('字'))
    單們 = {_單位(查, x) if 度(x) else '' for x in 們}
    單位名 = {查.卡[u]['原形'] if u else '' for u in 單們 if u is not None}
    if None in 單們 or len(單位名) != 1:
        return []
    的 = _誰的(查, 量) if 類 == '是' else 主[0] if 查.是人(主[0]) or 查.是代(主[0]) else ''
    return [] if 的 is None else [語.行('量值', 量, 的, '各個', n['值'], x if 度(x) else '', '', 動['號'], n['位'], '升降') for x, n in zip(們, 數們)]

def _多大(行們, 查) -> list:
    from 概念 import 大小
    出 = []
    for d in 語.取欄(大小.讀(行們), '大小'):
        n = next((n for n in 查.全部('數') if n['位'] and f"{n['原字']}@{n['位']}" in d['依據'].split('、')), None)
        if n and d['冪'] == '1' and (d['哪種'] in ('高', '重') or (d['哪種'] in ('長', '寬', '深') and d['動'] in 查.動的 and (_何時(查, d['動'], d['誰']) in ('起初', '現在')))) and (d['動'] in 查.動的) and (n['跟'] in 查.卡) and all((查.數是(x, '一個') for x in 查.數.get(d['誰'], []))):
            v = 查.動的[d['動']]
            出.append(語.行('量值', d['誰'], '', d['哪種'], n['值'], n['跟'], _何時(查, v['號'], d['誰']) or ('過去' if v['時態'] == '過去' else ''), v['號'], n['位'], '升降'))
    return 出

def 讀列(行們: list) -> list:
    return 語.取欄(讀(行們), '升降')

def 說變了(行們: list) -> str:
    查 = 料(行們)
    for v in 查.動們:
        if not _方向(查, v) or not (頭 := _主詞(查, v['號'])):
            continue
        單 = next((單 for r in 查.角.get(v['號'], []) if r['角色'] in ('量', '受', '到', '從') and _數們(查, r['誰']) and ((單 := _單位(查, r['誰'])) is not None)), None)
        if 單 is None and (x := [n for n in 查.全部('數') if n['值'] == 'x']):
            單 = _單位(查, x[0]['跟'])
        if 單 is not None and _自己變(查, 頭[0], 頭[2], 單) and (not (查.是代(頭[0]) and 查.型別(單) not in ('度量', '不明'))):
            return v['原字']
    return ''

def _欠債與負餘額(查, 動) -> list:
    if 動['情形'] != '發生':
        return []
    原 = 動['原形']
    主 = 查.誰(動['號'], '主')
    if 動作類(原) == '交出去' and (not 主 or 主 == ['空']):
        受 = [x for x in 查.誰(動['號'], '受') if x in 查.卡 and 查.型別(x) == '錢']
        們 = _數們(查, 受[0]) if len(受) == 1 else []
        前主 = [p for v in 查.動們 if v['號'] != 動['號'] and v['原形'] in ('owe', 'start', 'begin') for p in 查.誰(v['號'], '主') if p in 查.卡]
        if len(們) == 1 and 們[0]['值'][:1].isdigit() and (len(前主) == 1):
            return [語.行('升降', 前主[0], '', '餘額', '升', '差', 們[0]['值'], 受[0], '', 動['號'], 們[0]['位'], '升降')]
        return []
    if len(主) != 1 or 主[0] not in 查.卡:
        return []
    if 原 == 'owe':
        受 = [x for x in 查.誰(動['號'], '受') if x in 查.卡 and 查.型別(x) == '錢']
        們 = _數們(查, 受[0]) if len(受) == 1 else []
        if len(們) == 1 and 們[0]['值'][:1].isdigit():
            return [語.行('量值', 主[0], '', '欠', 們[0]['值'], 受[0], '起初', 動['號'], 們[0]['位'], '升降')]
        return []
    if 原 in ('start', 'begin'):
        價 = [x for x in 查.誰(動['號'], '價') if x in 查.卡 and 查.型別(x) == '錢']
        if len(價) == 1 and len((們 := _數們(查, 價[0]))) == 1 and 們[0]['值'].startswith('-'):
            return [語.行('量值', 主[0], '', '餘額', 們[0]['值'], 價[0], '起初', 動['號'], 們[0]['位'], '升降')]
        帶 = [x for x in 查.誰(動['號'], '帶') if x in 查.卡 and 查.卡[x].get('原形') in ('debt', 'balance')]
        if len(帶) == 1:
            種 = 查.卡[帶[0]]['原形']
            錢們 = [x for x in 查.誰(帶[0], '內') if x in 查.卡 and 查.型別(x) == '錢']
            們 = _數們(查, 錢們[0]) if len(錢們) == 1 else []
            if len(們) == 1:
                if 種 == 'debt' and 們[0]['值'][:1].isdigit():
                    return [語.行('量值', 主[0], '', '欠', 們[0]['值'], 錢們[0], '起初', 動['號'], 們[0]['位'], '升降')]
                if 種 == 'balance' and 們[0]['值'].startswith('-'):
                    return [語.行('量值', 主[0], '', '餘額', 們[0]['值'], 錢們[0], '起初', 動['號'], 們[0]['位'], '升降')]
        return []
    if 原 in ('record', 'receive', 'get'):
        受 = [x for x in 查.誰(動['號'], '受') if x in 查.卡 and 查.卡[x].get('原形') == 'credit']
        if len(受) == 1:
            錢們 = [x for x in 查.誰(受[0], '內') if x in 查.卡 and 查.型別(x) == '錢']
            們 = _數們(查, 錢們[0]) if len(錢們) == 1 else []
            if len(們) == 1 and 們[0]['值'][:1].isdigit():
                return [語.行('升降', 主[0], '', '餘額', '升', '差', 們[0]['值'], 錢們[0], '', 動['號'], 們[0]['位'], '升降')]
        return []
    return []

def 讀(行們: list) -> list:
    查 = 料(行們)
    if any((d['原字'].isascii() for d in 查.全部('問'))):
        return []
    出 = [x for v in 查.動們 for x in _連本來(查, _變(查, v)) or _欠債與負餘額(查, v) or _是(查, v) or _有(查, v) or _一個一個(查, v)]
    有 = {語.拆(x)[1]['數位'] for x in 出}
    出 += [x for x in 接和剪.讀(查) if 語.拆(x)[1]['數位'] not in 有]
    有 = {語.拆(x)[1]['數位'] for x in 出}
    return 出 + [x for x in _多大(行們, 查) if 語.拆(x)[1]['數位'] not in 有]
往哪 = lambda 動: _往哪(動, '')
原來字 = _原來字
