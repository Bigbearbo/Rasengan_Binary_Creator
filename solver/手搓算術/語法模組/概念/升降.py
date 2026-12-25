# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 漲跌讀者
import 螺旋語 as 語
from 基本.查 import 變哪邊, 字的用處
from 概念 import 價錢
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
    return {'漲': '升', '跌': '降'}.get(價錢.向(動, True), '') or {'變多': '升', '變少': '降'}.get(變哪邊(動), '')

@lru_cache(None)
def _是數量(原形: str) -> bool:
    from 詞網帳 import wn
    們 = wn.synsets(原形, 'n')[:3]
    上 = [{y.name() for p in s.hypernym_paths() for y in p} for s in 們]
    return any(('abstraction.n.06' in x or 'abstract_entity.n.01' in x for x in 上))

@lru_cache(1)
def _得失() -> list:
    return json.loads((Path(__file__).resolve().parents[1] / '教材/讀者/量升降句/觸發.json').read_text(encoding='utf-8'))['得失']

def _方向(查, 動) -> str:
    類們 = {_自己變的.get(查.量什麼(查.卡[r['誰']]['原形'])) for r in 查.角.get(動['號'], []) if r['角色'] in ('受', '量') and 查.型別(r['誰']) == '度量'} - {None}
    for d in _得失():
        if {d['量']} == 類們 and 動['原形'] in d['得'] + d['失']:
            return '升' if 動['原形'] in d['得'] else '降'
    小 = [m['修'].lower() for m in 查.修.get(動['號'], []) if m['修'].lower() in ('up', 'down')]
    return _往哪(動['原形'], 小[0] if len(小) == 1 else '')

def _誰的(查, 量):
    們 = list(dict.fromkeys((r['誰'] for r in 查.角.get(量, []) if r['角色'] in ('屬', '內', '處'))))
    return 們[0] if len(們) == 1 else None if 們 else ''

def _個數(查, 號) -> bool:
    return any((n['值'] == 'number' for n in 查.數.get(號, [])))

def _數們(查, 號) -> list:
    們 = 查.數.get(號) or [n for n in 查.數.get('', []) if n['位'] and n['位'] == 查.卡.get(號, {}).get('位')]
    return [n for n in 們 if n['值'][:1].isdigit() or n['值'] == 'x']

def _主詞(查, 動號):
    主 = 查.誰(動號, '主')
    if 主 == ['空'] and len((受 := 查.誰(動號, '受'))) == 1 and _兩頭(查, 動號):
        主 = 受
    if len(主) != 1 or 主[0] not in 查.卡:
        return None
    主 = 主[0]
    if _個數(查, 主):
        return (主, '', '個數')
    if 查.是代(主):
        return (主, '', '')
    if 查.型別(主) in _不算 or (查.數.get(主) and any((not 查.數是(n, '一個') for n in 查.數[主]))):
        return None
    if 查.型別(主) == '一群人' and (not _誰的(查, 主)) and (頭 := _兩頭(查, 動號)) and all((查.型別(r['誰']) in ('人', '') or r['誰'].startswith('字') for r in 頭.values())):
        return (主, '', '個數')
    if _種(查.小寫(主)) not in (None, '高'):
        return None
    if _是價錢(查.小寫(主)) or re.fullmatch(漲跌讀者._價, 查.小寫(主)):
        return None
    的 = _誰的(查, 主)
    return None if 的 is None else (主, 的, '')

def _何時(查, 動號, 量) -> str:
    們 = [早晚(m['修']) for m in 查.修.get(量, []) if 早晚(m['修'])]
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

def _單位(查, 號):
    if 號 not in 查.卡 or 查.型別(號) in _不算 or 查.誰(號, '內'):
        return None
    return '' if 號.startswith('字') else 號

def _自己變(查, 量, 哪種, 單) -> bool:
    if 哪種 == '個數' or (not 查.是代(量) and _是數量(查.卡[量].get('原形') or '') and (查.型別(量) not in ('人', '動物', '車', '植物', '東西', '容器'))):
        return True
    類 = 查.量什麼(查.卡[單]['原形']) if 單 else ''
    if 查.是代(量):
        return 查.字(量).lower() == 'it' or 類 in _自己變的
    return 類 in _自己變的

@lru_cache(1)
def 總稱() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parents[1] / '自己翻倍.json').read_text(encoding='utf-8'))['總稱'])

@lru_cache(1)
def 倍變() -> dict:
    import 概念詞
    return {w: str(k) for w, k in 概念詞.值表('吸附·倍變', '倍').items()}

def 幾倍(字: str) -> str:
    import 數詞
    字 = 字.lower()
    return 倍變().get(字) or str(數詞.整數詞().get(字.removesuffix('fold').rstrip('-'), '') if 字.endswith('fold') else '')

def _倍(查, 動):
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

def _變倍(查, 動, 倍) -> list:
    角們 = 查.角.get(動['號'], [])
    if 動['情形'] not in ('發生', '沒做') or any((r['角色'] in ('每', '比', '倍', '量') or (r['角色'] == '時' and 查.卡.get(r['誰'], {}).get('單複') == '多') for r in 角們)):
        return []
    主, 受 = (查.誰(動['號'], '主'), 查.誰(動['號'], '受'))
    量 = (受 or 主 or [''])[0]
    if 動['情形'] == '發生' and (not 受) and (剩 := _手上全部(查, 動, 主)):
        return [語.行('升降', 剩, 主[0], '手上', '降' if '/' in 倍[0] else '升', '倍', 倍[0], '', '', 動['號'], 倍[1], '升降')]
    if len(主) != 1 or len(受) > 1 or 主[0] == '空' or (量 not in 查.卡 and (not 查.是代(量))) or any((n['值'] != 'number' for n in 查.數.get(量, []))):
        return []
    字, 屬 = (查.小寫(量).split()[-1], 查.誰(量, '屬'))
    if 查.型別(量) in ('時間', '度量') or _是價錢(字) or re.fullmatch(漲跌讀者._價, 查.小寫(量)) or (_種(字) not in (None, '高')):
        return []

    def 寫(的, 哪種):
        return [語.行('升降', 量, 的, 哪種, '降' if '/' in 倍[0] else '升', '倍' if 動['情形'] == '發生' else '沒變', 倍[0], '', _何時(查, 動['號'], 量), 動['號'], 倍[1], '升降')]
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

def _比兩頭(查, 動) -> str:
    from fractions import Fraction as F
    from 基本.換寫 import 會變的
    if not (頭 := _兩頭(查, 動['號'])) or not 會變的(動['原字']):
        return ''
    甲, 乙 = (_數們(查, 頭[色]['誰'])[0]['值'] for 色 in ('從', '到'))
    return '' if 'x' in (甲, 乙) or 甲 == 乙 else '升' if F(乙) > F(甲) else '降'

def _變(查, 動) -> list:
    if (倍 := _倍(查, 動)):
        return _變倍(查, 動, 倍)
    向, 頭 = (_方向(查, 動) or _比兩頭(查, 動), _主詞(查, 動['號']))
    if not 向 or not 頭 or 動['情形'] != '發生' or (動['原形'] == 'add' and 查.是人(頭[0])):
        return []
    量, 的, 哪種 = 頭
    角們 = 查.角.get(動['號'], [])
    if any((r['角色'] in ('每', '比', '倍') for r in 角們)) or any((查.誰(r['誰'], '每') for r in 角們 if r['誰'] in 查.卡)):
        return []
    時, 出 = (_何時(查, 動['號'], 量), [])
    for r in 角們:
        型 = {'到': '到', '從': '從'}.get(r['角色']) or ('差' if r['角色'] in ('量', '受') else '')
        們 = _數們(查, r['誰'])
        if not 型 or len(們) != 1:
            continue
        n, 單 = (們[0], _單位(查, r['誰']))
        成 = 查.字(r['誰']) in ('%', 'percent') or (單 == '' and '/' in n['值'])
        if 單 is None or (成 and 型 != '差') or (not _自己變(查, 量, 哪種, 單)) or (查.是人(量) and 查.量什麼(查.卡[單]['原形'] if 單 else '') == '長度' and (動['原形'] not in ('grow', 'shrink'))):
            return []
        出.append(語.行('升降', 量, 的, 哪種, 向, '成' if 成 else 型, n['值'], '' if 成 else 單, 時, 動['號'], n['位'], '升降'))
    if not 出 and (半 := [n for n in 查.全部('數') if '/' in n['值'] and n['怎麼跟'] == '省略']) and (len(半) == 1) and (len(查.動們) == 1):
        出 = [語.行('升降', 量, 的, 哪種, 向, '成', 半[0]['值'], '', 時, 動['號'], 半[0]['位'], '升降')]
    if not 出 and (not any((r['角色'] == '受' for r in 角們))) and (not 查.是代(量)) and _自己變(查, 量, 哪種, '') and (not any((n['值'][:1].isdigit() for n in 查.全部('數')))):
        出 = [語.行('升降', 量, 的, 哪種, 向, '沒說', '', '', 時, 動['號'], 動['位'], '升降')]
    return 出

def _是(查, 動) -> list:
    頭 = _主詞(查, 動['號'])
    if not 頭 or 動['情形'] != '發生' or 查.類.get(動['號']) != '是' or (動['原形'] != 'be'):
        return []
    量, 的, 哪種 = 頭
    樣 = 查.誰(動['號'], '樣')
    們 = _數們(查, 樣[0]) if len(樣) == 1 else []
    if len(們) != 1 or 查.誰(動['號'], '從') or 查.誰(動['號'], '到') or (查.型別(量) == '地方') or 查.誰(動['號'], '量') or 查.誰(動['號'], '比') or (們[0]['怎麼跟'] not in ('幾個', '省略')):
        return []
    單 = _單位(查, 樣[0])
    if 單 is None or (單 and 查.誰(單, '每')):
        return []
    if 查.是代(量):
        if 查.字(量).lower() != 'it' or not 單 or 查.量什麼(查.卡[單]['原形']) == '時間' or (查.量什麼(查.卡[單]['原形']) == '長度' and (not _何時(查, 動['號'], 量))):
            return []
    elif 哪種 != '個數' and (查.型別(量) in ('人', '動物', '車', '植物', '東西', '容器') or not _是數量(查.卡[量].get('原形') or '')):
        return []
    時 = _何時(查, 動['號'], 量) or ('過去' if 動['時態'] == '過去' else '現在' if any(('現在' in 字的用處(w) for w in 查.有字)) else '')
    return [語.行('量值', 量, 的, 哪種, 們[0]['值'], 單, 時, 動['號'], 們[0]['位'], '升降')]

def _多大(行們, 查) -> list:
    from 概念 import 大小
    出 = []
    for d in 語.取欄(大小.讀(行們), '大小'):
        n = next((n for n in 查.全部('數') if n['位'] and f"{n['原字']}@{n['位']}" in d['依據'].split('、')), None)
        if n and d['冪'] == '1' and (d['哪種'] in ('高', '重')) and (d['動'] in 查.動的) and (n['跟'] in 查.卡) and all((查.數是(x, '一個') for x in 查.數.get(d['誰'], []))):
            v = 查.動的[d['動']]
            出.append(語.行('量值', d['誰'], '', d['哪種'], n['值'], n['跟'], _何時(查, v['號'], d['誰']) or ('過去' if v['時態'] == '過去' else ''), v['號'], n['位'], '升降'))
    return 出

def 讀(行們: list) -> list:
    查 = 料(行們)
    if 查.全部('問'):
        return []
    出 = [x for v in 查.動們 for x in _變(查, v) or _是(查, v)]
    有 = {語.拆(x)[1]['數位'] for x in 出}
    return 出 + [x for x in _多大(行們, 查) if 語.拆(x)[1]['數位'] not in 有]
