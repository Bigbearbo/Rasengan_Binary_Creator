# -*- coding: utf-8 -*-
from __future__ import annotations
import 單位換算
import 每句出事實
import 移轉字
import 移轉部件
import 螺旋語 as 語
from 基本 import 查
from 讀者寫行 import 名字, 數字
from . import 倍再加減
from . import 比較 as 比
from . import 行成事實_做量
from .比較 import 字表 as 比較字
from .行成事實_共用 import 不懂 as _不懂
from .行成事實_共用 import 哪一刻 as _哪一刻
from .行成事實_共用 import 哪天的字 as _哪天的字
from .行成事實_共用 import 失 as _失
from .行成事實_共用 import 尺寸的字 as _尺寸的字
from .行成事實_共用 import 得 as _得
from .行成事實_共用 import 我
from .行成事實_共用 import 量得到 as _量得到

def 做的人多幾個(寫, 動: str) -> bool:
    料 = 寫.料
    做 = lambda 人: max((v for v in 料.動 if 人 in 料.誰(v, '主') and any((x['號'] == v and x['怎麼連'] == '形容' and (x['對誰'] == 人) for x in 語.取欄(料.行, '連')))), key=lambda v: int(料.動[v]['位']), default='')
    甲, 乙 = ([x for x in 料.誰(動, 色) if x in 料.詞] for 色 in ('主', '比'))
    數 = next((n for n in 料.數 if n['值'] == 'x' and n['跟'] in 料.誰(動, '受')), None)
    if 料.類.get(動) != '有' or len(甲) != 1 or len(乙) != 1 or (數 is None) or (料.詞[甲[0]]['型別'] not in ('人', '動物')) or any((n is not 數 for n in 料.數)) or (not (件 := 做(甲[0]))) or 料.誰(件, '受'):
        return False
    是天, 另 = (料.詞[乙[0]]['原字'].lower() in _哪天的字(), 做(乙[0]))
    if not 是天 and (not 另 or 料.誰(另, '受') or 料.詞[乙[0]]['原形'] != 料.詞[甲[0]]['原形']):
        return False
    事 = lambda v: 名字(int(料.動[v]['位']), 料.動[v]['原字'])
    值 = 數字(int(數['位']), 數['原字'], ('-' if any((m['修'] in 比較字()['少'] for m in 料.修 if m['號'] == 數['跟'])) else '') + 'x')
    人們 = 寫.物(甲[0])
    寫.筆.寫('比做量', '外', 料.動[件]['原字'], '外', 人們.字.replace(' ', '·'), '差', 值, 角色='做', 性質='' if 是天 else {'事': 事(另)}, 依=(事(件), 人們, *((寫.物(乙[0]),) if 是天 else ())))
    寫.用過.add(int(數['位']))
    寫.說過的動 |= {*料.動}
    return True

def 比較(寫, d) -> None:
    料, 行 = (寫.料, 比.看得到的(寫.料.行))
    if d.get('動') not in 行.動:
        raise _不懂('比誰 那一行沒寫')
    if _比原來(寫, d) or _比做的(寫, d) or _比兩樣(寫, d) or 做的人多幾個(寫, d['動']):
        return
    是人 = lambda 號: 料.詞.get(號, {}).get('型別') in ('人', '一群人')
    if 是人(d['乙號']) and d['甲號'] in 料.詞 and (not 是人(d['甲號'])) and any((r['誰'] == d['甲號'] and r['依據'].startswith('前面那個') for r in 料.角)):
        raise _不懂('which 說的是前面哪一個')
    處 = lambda x: (行.動[x['動']]['位'], min((int(p) for p in x['數位'].split()), default=0))
    先 = {*寫.筆.行們}
    try:
        x = 比.照卡(行, d)
        底 = next((r for r in 料.桌.取('比底') if r['第幾筆'] == d.get('第幾筆')), None)
        寫.比到 = _寫比較(寫, 行, d['動'], x, (寫.比到, min((處(y)[0] if 處(y)[0] > 處(d)[0] else 處(y)[1] for y in 料.桌.取('比誰') if 處(y) > 處(d)), default=10 ** 9)), 底)
    except 比.缺 as e:
        raise _不懂(str(e)) from e
    if x.乙 is None and x.物乙 is None and (那 := [r for r in 料.桌.取('跟前面') if r['關係'] == '那堆']):
        _標那堆(寫.筆.行們, 先, 那[0]['憑'], 那[0]['數位'])
    寫.用過 |= {int(n['位']) for n in 料.數 if not n['值'][:1].isdigit() and n['怎麼跟'] == '其中' and (n['跟'] in (d['物號'], d['物乙號'], d['甲號'], d['乙號']))}
    if any((r['號'] == d['動'] or r['誰'] == d['物號'] for r in 料.角 if r['依據'].startswith('前面那個'))):
        寫.用字(('who', 'that', 'which'), '比較')

def _標那堆(行們: list, 先: set, 字: str, 位: str) -> None:
    for i, r in enumerate(行們):
        if r not in 先 and r.startswith(('(比較 ', '(比做量 ', '(比倍差 ')):
            行們[i] = f'{r[:-1]} (性質 那堆 "{字}"))'
            行們[i + 1] = f'{行們[i + 1][:-1]} (文 依@{位} "{字}"))'

def _比做的(寫, d) -> bool:
    料 = 寫.料
    形 = lambda 物: next((x['號'] for x in 語.取欄(料.行, '連') if x['怎麼連'] == '形容' and x['對誰'] == 物 and (x['號'] in 料.動) and (物 in 料.誰(x['號'], '受'))), '')
    物, 乙, 甲事 = (d['甲號'], d['乙號'], 形(d['甲號']))
    數 = next((n for n in 料.數 if n['位'] == d['數位'].split()[0]), None) if d['數位'] else None
    if not 甲事 or d['型'] != '差' or d['用'] != '有' or (物 not in 料.詞) or (數 is None) or (int(數['位']) in 寫.用過) or 料.動[甲事]['原字'].isascii():
        return False
    主 = lambda 事: [x for x in 料.誰(事, '主') if x in {**料.詞, **料.代}]
    甲人 = 主(甲事)
    乙型, 乙事 = (料.詞.get(乙, {}).get('型別', ''), 形(乙))
    if len(甲人) != 1 or (料.數 and any((n['跟'] in (物, 乙) for n in 料.數 if n is not 數))):
        return False
    字 = lambda 事: 名字(int(料.動[事]['位']), 料.動[事]['原字'])
    事們 = lambda **們: {k: 字(v) for k, v in 們.items() if 料.類.get(v) not in ('有', '是')}
    負 = d['值'].startswith('-')
    值 = lambda: 數字(int(數['位']), 數['原字'], ('-' if 負 else '') + 數['值'])
    if 乙事:
        乙人 = 主(乙事) or 甲人
        if len(乙人) != 1 or (乙 in 料.詞 and 料.詞[乙]['原形'] != 料.詞[物]['原形']):
            return False
        寫.筆.寫('比較', 寫.人(甲人[0]), 寫.人(乙人[0]), 寫.物(物), '差', 值(), 角色='差', 性質=事們(事=甲事, 乙事=乙事))
    elif 乙型 in ('人', '一群人') or (乙 in 料.代 and 料.代[乙]['線索'].startswith('人')):
        寫.筆.寫('比較', 寫.人(甲人[0]), 寫.人(乙), 寫.物(物), '差', 值(), 角色='差', 性質=事們(事=甲事))
    elif 乙 in 料.詞 and 乙型 not in ('地方', '時間', '度量', '錢'):
        寫.筆.寫('比物', 寫.人(甲人[0]), 寫.物(物), 寫.物(乙), '差', 值(), 角色='差', 性質=事們(事=甲事))
    elif 乙型 == '時間' and 料.詞[乙]['原字'] in _哪天的字() and (len((時 := [h for h in 料.誰(甲事, '時') if 料.詞.get(h, {}).get('原字') in _哪天的字()])) == 1):
        寫.筆.寫('比較', 寫.人(甲人[0]), 寫.人(甲人[0]), 寫.物(物), '差', 值(), 角色='差', 性質=事們(事=甲事), 依=(寫.物(乙),))
        寫.筆.用到('時候', *料.起迄(時[0]))
    else:
        return False
    寫.用過.add(int(數['位']))
    for 事 in (甲事, 乙事, d['動']):
        if 事:
            寫.說過的動.add(事)
            寫.筆.用到('動作', int(料.動[事]['位']), int(料.動[事]['位']) + len(料.動[事]['原字']))
    return True

def _兩種(料, d) -> bool:
    from 基本.中文 import 詞庫
    from 基本.中文.斷 import 表
    from 常識 import 中文往上
    甲, 乙 = (料.詞.get(d['甲號']), 料.詞.get(d['乙號']))
    量 = 料.代.get(d['物號'], {}).get('線索', '')
    if d['物號'] in 料.詞 and 料.詞[d['物號']]['原字'] in 表['只是數人的字'].split() and all((x and x['型別'] == '人' for x in (甲, 乙))):
        return 甲['原形'] != 乙['原形']
    樣 = lambda h: {m['修'] for m in 料.修 if m['號'] == h and m['寫的'] != '量詞'}
    if not 甲 or not 乙 or (not 量.startswith('量詞 ')) or (甲['原形'] == 乙['原形'] and (not (樣(d['甲號']) and 樣(d['乙號']) and (樣(d['甲號']) != 樣(d['乙號']))))) or any((r['號'] in (d['甲號'], d['乙號']) and r['角色'] in ('屬', '處') for r in 料.角)):
        return False
    return all(((x['型別'] not in ('人', '一群人', '容器', '地方', '家具', '時間', '度量', '錢', '不明') or (x['型別'] == '人' and 中文往上.往上(x['原字']))) and 詞庫.數得了(量.split()[1], x['原字']) == '是' for x in (甲, 乙)))

def _比兩樣(寫, d) -> bool:
    料, 物, 乙, 動 = (寫.料, d['甲號'], d['乙號'], 寫.料.動[d['動']])
    數 = next((n for n in 料.數 if d['數位'] and n['位'] == d['數位'].split()[0]), None)
    型 = lambda x: 料.詞.get(x, {}).get('型別', '')
    數得 = lambda x: 型(x) not in ('', '地方', '時間', '度量', '錢', '不明') and (型(x) not in ('人', '一群人') or 主(x) or 料.詞[x]['單複'] != '單')
    主 = lambda x: [r['誰'] for r in 料.角 if r['號'] == x and r['角色'] in ('屬', '處') and (r['誰'] in {**料.詞, **料.代}) and (型(r['誰']) != '時間')]
    在, 乙在 = (主(物), 主(乙))
    if 動['原字'] and 動['原字'].isascii() or d['型'] != '差' or d['用'] != '有' or (數 is None) or (int(數['位']) in 寫.用過) or (len(在) != 1 and (not _兩種(料, d))) or (not 數得(物)) or any((n['跟'] in (物, 乙) for n in 料.數 if n is not 數)):
        return False
    同 = 乙 in 料.詞 and 料.詞[物]['原形'] == 料.詞[乙]['原形']
    地 = ('容器', '家具', '地方', '車')
    值 = lambda: 數字(int(數['位']), 數['原字'], ('-' if d['值'].startswith('-') else '') + 數['值'])
    人的 = [乙] if not 乙在 and (型(乙) == '人' and 型(物) != '人' or (型(乙) in 地 and 在 and (型(在[0]) in 地))) else 乙在 if len(乙在) == 1 and (同 or 乙 in 料.代) else []
    if not 在:
        寫.筆.寫('比物', 寫.筆.空('人'), 寫.物(物), 寫.物(乙), '差', 值(), 角色='持有')
        寫.用過.add(int(數['位']))
        寫.說過的動.add(d['動'])
        return True
    if 人的 and 人的 != 在:
        寫.筆.寫('比較', 寫.人(在[0]), 寫.人(人的[0]), 寫.物(物), '差', 值(), 角色='差')
    elif not 人的 and (not 同) and 數得(乙) and (乙在 in ([], 在)):
        寫.筆.寫('比物', 寫.人(在[0]), 寫.物(物), 寫.物(乙), '差', 值(), 角色='持有')
    else:
        return False
    寫.用過.add(int(數['位']))
    寫.說過的動.add(d['動'])
    return True

def _比原來(寫, d) -> bool:
    料 = 寫.料
    乙 = 料.詞.get(d['乙號'], {})
    if 乙.get('型別') != '時間' or 乙['原字'].lower() not in 查.用處的字('一開始') or d['型'] != '差' or (d['用'] != '有'):
        return False
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 數 is None or int(數['位']) in 寫.用過:
        return False
    主 = d['甲號']
    if 料.詞.get(主, {}).get('型別') in ('人', '一群人', '容器', '家具', '地方', '車') or 主 in 料.代:
        物 = d['物號'] or 數['跟']
        在 = [主]
    else:
        物, 在 = (主, [r['誰'] for r in 料.角 if r['號'] == 主 and r['角色'] in ('處', '屬') and (料.詞.get(r['誰'], {}).get('型別') != '時間')])
    if len(在) > 1:
        return False
    寫.用過.add(int(數['位']))
    誰 = 寫.人(在[0]) if 在 else 寫.筆.空('人')
    n = next((n for n in 寫.筆.數 if n.位 == int(數['位'])))
    寫.筆.寫('比較', 誰, 誰, 寫.物(物) if 物 in 料.詞 else 寫.筆.空('東西', int(料.代[物]['位']), 料.代[物]['原字']), '差', 數字(n.位, n.字, ('-' if d['值'].startswith('-') else '') + 數['值']), 角色='差', 時='現在', 性質={'底時': '最初'})
    寫.筆.用到('比原來', *料.起迄(d['乙號']))
    寫.筆.用到('動作', int(料.動[d['動']]['位']), int(料.動[d['動']]['位']) + len(料.動[d['動']]['原字']))
    return True

def _歲數比(寫, 行, 動, x, 甲, 人, 數) -> None:
    if x.型 not in ('差', '倍', '倍差'):
        raise _不懂('歲數跟誰比，沒寫')
    料, 本 = (寫.料, 寫.料.動[動])
    現 = '還沒' if 本['情形'] == '還沒' else 本['時態']
    後 = [d['原字'].lower() for d in 語.取欄(料.行, '旁') if d['寫的'] == '說過的動作' and x.乙 is not None and (int(d['位']) > x.乙.位)]
    乙現 = {'is': '現在', 'are': '現在', 'was': '過去', 'were': '過去', 'will': '還沒'}.get(後[0], '?') if 後 else 現
    if not 後 and x.乙 is not None and any((r['角色'] == '時' and (d := {**料.詞, **料.字}.get(r['誰'])) and d['位'] and (int(d['位']) > x.乙.位) and (d['原字'].lower() in 查.用處的字('今天', '現在')) for r in 料.角)):
        乙現 = '現在'
    不變 = 現 == 乙現 == '過去' and x.型 == '差' and (not any((r['角色'] == '時' and r['號'] == 動 for r in 料.角)))
    向, 幾 = _哪一刻(寫, 動, '現在' if 不變 else 現)
    if 不變:
        寫.筆.行們.append(語.行('用', '差幾歲不會變', f"{本['原字']}@{本['位']}", 我))
    if 乙現 not in (現, '現在'):
        raise _不懂('後面那個人說的是哪一刻，沒讀到')
    倍, 差 = x.值 if x.型 == '倍差' else (x.值, None) if x.型 == '倍' else (None, x.值)
    自己 = 乙現 != 現 and x.乙 is not None and x.乙.代 and (sum((d['號'].startswith('人') for d in 料.詞.values())) == 1)
    if 自己:
        寫.筆.行們.append(語.行('用', '跟自己比', f'{x.乙.字}@{x.乙.位}', 我))
    寫.筆.寫('歲數比', 甲, 甲 if 自己 else 人(x.乙), '無' if 倍 is None else 數(倍), '無' if 差 is None else 數(差), 向, 幾, '那時' if 乙現 == 現 else '現在', 角色='歲數')
    if x.物 is not None:
        寫.筆.用到('年紀', x.物.位, x.物.位 + len(x.物.字))
    寫.用字(('old', 'older', 'younger', 'age', 'as', 'than', 'today'), '年紀')

def _得失(寫, 動: str, 字: str) -> str:
    if 字.isascii():
        向 = 每句出事實.方向().get(字.lower())
        if 向 not in ('得', '失') and (真 := 移轉部件.句料(寫.料.行).得失(寫.料.動[動])):
            向 = 真[1] if 真[1] in ('得', '失') else 移轉字.得失(真[0]) if 真[1] == '看介詞' else None
        return 向
    類 = 寫.料.類.get(動)
    return '得' if 類 in _得 else '失' if 類 in _失 else None

def 寫成進出(料, 動: str, 字: str) -> bool:
    if not 字.isascii():
        return True
    查 = 移轉部件.句料(料.行)
    if (每 := next((v for v in 查.動們 if v['號'] == 動 and v['原形'] in 移轉字.字['放進去']), None)):
        return any((r['號'] == 每['號'] and r['角色'] in ('到', '處') for r in 料.角))
    return next((查.得失(v) is not None for v in 查.動們 if v['號'] == 動), True)

def _連前面那個字(行, 天):
    前 = next((w for k, c in 行.卡.items() if c['位'] == 天.位 for w in 行.修們(k) if 比.哪一次(f'{w} {天.字}')), '')
    起 = 天.位 - len(前) - 1
    return 名字(起, f'{前} {天.字}') if 前 and 起 > 0 else 名字(天.位, 天.字)

def _寫比較(寫, 行, 動, x, 界, 底=None) -> int:
    表, 動卡, 筆 = (比.字表(), 行.動[動], 寫.筆)
    if 動卡['原'] not in 表['超過'] and (裡 := 比.超過什麼(動卡['字'])):
        動卡 = {**動卡, '原': 裡, '字': 動卡['字'][3:], '位': 動卡['位'] + 3}

    def 數(v):
        if v.位 in 寫.用過:
            raise _不懂(f'{v.字} 要入帳兩次')
        寫.用過.add(v.位)
        return 數字(v.位, v.字, str(v))
    字 = lambda n: 名字(n.位, n.字)
    人 = lambda n: 筆.空('人') if n is None else 筆.空('東西' if n.代 and x.用 in (*_量得到, '價錢') and (n.字.lower() in ('it', 'its')) else '人', n.位, n.字) if n.代 or (n is x.乙 and (n.lower() in 表['第幾個'] or n.lower().startswith('first '))) or (行.合字 and ' and ' in n) else 字(n)
    值們 = x.值 if isinstance(x.值, tuple) else (x.值,)
    用們 = [n for n in (x.甲, x.乙, x.物, x.物乙, *值們) if n is not None]
    位們 = {n.位 for n in 用們} | {動卡['位']}
    if x.用 == '有' and x.型 == '差' and (動卡['原'] in 表['超過']) and (x.物 is not None) and ('人' not in {行.卡.get(k, {}).get('型') for k, _ in 行.角們(動, '主')}) and 單位換算.倍(x.物.字, 'meters'):
        x = x._replace(用='長')
    時, 天, 後天 = _比的時候(寫, 行, 筆, 動)
    處 = [h for h in dict.fromkeys([*(對 for _, 角, 對, _ in 行.角 if 角 == '處'), *(對 for 對, _ in 行.角們(動, '主'))]) if h in 行.卡 and 行.卡[h]['位'] > x.物乙.位] if x.甲 is None and x.物乙 is not None and (x.用 == '有') and 行.那裡有(動) else []
    甲 = 字(行.名(處[0])) if len(處) == 1 else 人(x.甲)
    if x.甲 is None and x.乙 is None and (x.物乙 is None) and (x.物 is not None) and (x.用 == '有') and (x.型 in ('差', '倍')):
        筆.寫('比物', 甲, 字(x.物), 筆.空('東西'), x.型, 數(x.值), 角色='持有', 時=時)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    if x.物乙 is not None:
        事 = {} if x.用 == '有' else {'事': 名字(動卡['位'], 動卡['字'])}
        得失 = x.用 == '有' or (寫成進出(寫.料, 動, 動卡['字']) and _得失(寫, 動, 動卡['字']) in ('得', '失'))
        if not 得失 and x.型 != '倍差' and (x.甲 is not None) and (天 is None) and (後天 is None) and (' ' not in x.物乙.字):
            筆.寫('比做量', 甲, 動卡['字'], 甲, x.物.字.replace(' ', '·'), x.型, 數(x.值), 角色='做', 時=時, 性質={'底物': 字(x.物乙)}, 依=(名字(動卡['位'], 動卡['字']), 字(x.物)))
            行成事實_做量.尾巴(寫, 動)
            return _比的交代(行, 筆, 動, 用們, 位們, 界)
        再 = {}
        if x.型 == '倍差':
            數(x.值[1])
            再 = {'再少' if str(x.值[1]).startswith('-') else '再多': 名字(x.值[1].位, x.值[1].字)}
            x = x._replace(型='倍', 值=x.值[0])
        乙物 = 名字(x.物乙.位, x.物乙.字) if x.物乙.字.lower().endswith(' ones') else 字(x.物乙)
        筆.寫('比物', 甲, 字(x.物), 乙物, x.型, 數(x.值), 角色='比' if 事 else '持有', 時=時, 性質={**事, **再} or '')
        for c in 行.卡.values() if 再 and x.甲 is not None else ():
            if c['型'] == '代' and c['位'] > x.物乙.位 and (c['字'].lower() in ('he', 'she', 'they', 'it')):
                import 補空格
                他, 性 = (c['字'].lower(), '' if x.甲.代 else 補空格.性別(str(x.甲)))
                if x.甲.代 and 他 != x.甲.lower() or (性 and {'he': 'm', 'she': 'f'}.get(他) not in (None, 性)):
                    raise _不懂(f'{他} 說的不是 {x.甲}，還沒有寫法')
                筆.行們.append(語.行('用', '跟自己比', f"{c['字']}@{c['位']}", 我))
        if 乙物.字.lower().startswith('other '):
            筆.用到('句型', 乙物.位, 乙物.位 + 5)
        if 事:
            行成事實_做量.尾巴(寫, 動)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    if 底 and 底['底'] == '寫的':
        if x.型 == '倍差' or 天 is not None or 後天 is not None or (x.甲 is None):
            raise _不懂('還沒有寫法：跟寫出來的數比，又分了時候')
        字2, _, 位2 = 底['原字'].rpartition('@')
        數(比.名(字2, int(位2)))
        底數 = {'底數': 名字(int(位2), 字2)}
        寫物 = 字(x.物) if x.物 is not None else 筆.空('東西')
        if x.用 == '有' or _得失(寫, 動, 動卡['字']) in ('得', '失'):
            筆.寫('比較', 甲, 甲, 寫物, x.型, 數(x.值), 角色=x.型, 時=時, 性質=底數 if x.用 == '有' else {'事': 名字(動卡['位'], 動卡['字']), **底數})
        else:
            筆.寫('比做量', 甲, 動卡['字'], 甲, x.物.字.replace(' ', '·') if x.物 is not None else '同', x.型, 數(x.值), 角色='做', 時=時, 性質=底數, 依=(名字(動卡['位'], 動卡['字']), *([字(x.物)] if x.物 is not None else [])))
        起, 迄 = (值們[0].位, int(位2) + len(字2))
        for p, w in sorted({(行.字位[k], w) for k, w in 行.字.items()} | {(c['位'], c['字']) for c in 行.卡.values()}):
            if 起 < p < 迄 or (x.乙 is not None and p == x.乙.位):
                筆.用到('從哪裡算', p, p + len(w))
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    進 = _得失(寫, 動, 動卡['字']) if 底 else None
    if 底 and (not 進) and (底['底'] != '那件'):
        raise _不懂(f"還沒有寫法：{動卡['字']} 照手上有的來算")
    if 底 and 進:
        if x.型 == '倍差' or 天 is not None or 後天 is not None:
            raise _不懂(f"還沒有寫法：{動卡['字']} 照另一件事的數來算")
        字2, _, 位2 = 底['原字'].rpartition('@')
        import 補空格
        他, 名 = ({'he': 'm', 'she': 'f'}.get(x.乙.lower()), '' if x.甲.代 else 補空格.性別(str(x.甲)))
        同一人 = x.甲.lower() == x.乙.lower() if x.甲.代 else not (他 and 名 and (他 != 名))
        筆.寫('比較', 甲, 甲 if x.乙.代 and 同一人 else 人(x.乙), 字(x.物) if x.物 is not None else 筆.空('東西'), x.型, 數(x.值), 角色=x.型, 時=時, 性質={'事': 名字(動卡['位'], 動卡['字']), **({'底事': 名字(int(位2), 字2)} if 底['底'] == '那件' else {'底時': 底['底']})})
        for w, _, p in (y.rpartition('@') for y in 底['看過的'].split()):
            筆.用到('從哪裡算', int(p), int(p) + len(w))
        for 收, _ in [y for y in 行.角們(動, '到') if 進 == '失' and y[0] in 行.卡]:
            卡 = 行.卡[收]
            if x.乙.代 and (not 同一人) and ({'him': 'he', 'her': 'she', 'them': 'they', 'it': 'it'}.get(卡['字'].lower()) == x.乙.lower() or (他 and 補空格.性別(卡['字']) == 他)):
                筆.用到('給誰', 卡['位'], 卡['位'] + len(卡['字']))
        if x.乙.代 and 同一人:
            筆.用到('跟自己比', x.乙.位, x.乙.位 + len(x.乙.字))
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    if x.用 == '年齡':
        _歲數比(寫, 行, 動, x, 甲, 人, 數)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    兩件 = x.甲 is not None and x.乙 is not None and (not x.甲.代) and (x.甲.lower() != x.乙.lower()) and (x.甲.lower().split()[-1:] == x.乙.lower().split()[-1:])
    那天 = x.乙 if x.乙 is not None and (not x.乙.代) and (not 兩件) and any(((c['型'] == '時間' or 比.哪一場(行, k)) and x.乙.位 in (c['位'], 行.名(k).位) for k, c in 行.卡.items())) else 後天 if x.乙 is None else None
    趟 = _比一趟(行, 動, x) if 那天 is None and (not (x.用 == '長' and 動卡['原'] in 表['超過'])) and (天 is None or x.乙 is not None) else None
    if 趟:
        if x.型 == '倍' and x.物 is not None and (x.物.位 != 趟.位):
            筆.用到('做的是什麼', x.物.位, x.物.位 + len(x.物.字))
        x = x._replace(物=趟, 用=動卡['原'])
    elif 天 is not None and x.乙 is None and (x.用 in 表['一趟的屬性']) and (物趟 := _比一趟(行, 動, x)):
        x = x._replace(物=物趟, 用=動卡['原'])
    elif (法 := _比屬性(寫, 行, 動, x, 天)) is not None:
        法(甲, 字, 人, 數, 時)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    elif x.用 in {*表['屬性多'].values(), *表['屬性名'].values()} - {'年齡', '重'}:
        raise _不懂(f'還沒有寫法：比屬性 {x.用}')
    這天 = 天
    if 那天 is not None:
        if 天 is None or (not {*那天.lower().split()} & _哪天的字() and (not 比.哪一次(那天))):
            raise _不懂(f'還沒有寫法：兩個時間比 {那天.字}')
        筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        x, 天, 後天 = (x._replace(乙=x.甲), 那天, None)
    if 後天 is not None and (not (x.乙 is not None and x.乙.代)):
        raise _不懂(f'還沒有寫法：兩個時間比 {後天.字}')
    if 天 is not None and 那天 is None and (x.乙 is not None) and (not x.乙.代) and (x.用 != '有') and (天.位 < min(動卡['位'], x.甲.位)):
        筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        天 = None
    自己 = 天 is not None and (那天 is not None or x.乙 is None or (x.乙.代 and x.甲.代 and (x.乙.lower() == x.甲.lower())) or (x.乙.代 and (not x.甲.代)))
    if 自己 and 那天 is None and (x.乙 is not None) and (x.用 != '有'):
        後 = [行.名(k) for k, c in 行.卡.items() if c['型'] == '時間' and c['位'] > x.乙.位]
        if len(後) != 1:
            raise _不懂('跟自己哪一天比，沒寫')
        筆.行們 += [語.行('用', '時候', f'{天.字}@{天.位}', 我)] if 天.位 != 後[0].位 else []
        筆.行們.append(語.行('用', '跟自己比', f'{x.乙.字}@{x.乙.位}', 我))
        天 = 後[0]
    if 自己 and x.用 == '有' and (x.型 in ('差', '倍', '多成', '少成')) and (x.乙 is None or 那天 is not None):
        筆.寫('比較', 甲, 甲, 字(x.物) if x.物 is not None else 筆.空('東西'), x.型, 數(x.值), 角色=x.型, 性質={'哪天': _連前面那個字(行, 這天)}, 依=(字(那天),) if 那天 is not None else ())
        if 那天 is None:
            筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    if 天 is not None and (not (自己 and x.用 != '有')):
        raise _不懂(f'還沒有寫法：兩個時間比 {天.字}')
    進出 = not 趟 and x.用 not in ('有', '年齡', '重') and 寫成進出(寫.料, 動, 動卡['字']) and _得失(寫, 動, 動卡['字'])
    收們 = [號 for 號, 依 in [*行.角們(動, '到'), *(x for x in 行.角們(動, '為') if 進出 == '得' and x[0] in 行.卡 and (行.卡[x[0]]['型'] in ('人', '動物')))] if 號 in 行.卡 and (進出 == '失' or 依 == 'for')] if 進出 else []
    if 進出 == '失' and (not 收們) and (動卡['原'] in 移轉字.字['放進去']):
        收們 = [號 for 號, _ in 行.角們(動, '處') if 號 in 行.卡]
    if 收們:
        return _給誰的比(寫, 行, 動, x, 甲, 人, 數, 字, 時, 收們, 用們, 位們, 界)
    乙 = 筆.空('人', 天.位, 天.字) if 自己 and x.乙 is None and 進出 else 甲 if 自己 and x.乙 is None and (x.用 not in ('有', '年齡', '重')) and (not 趟) else 筆.空('人', 天.位, 天.字) if 自己 and x.乙 is None else 甲 if 自己 else 人(x.乙)

    def 物():
        屬字 = next(((行.字位[k], w) for k, w in 行.字.items() if 比.原級(w) in {**表['屬性多'], **表['屬性少']}), ()) if x.用 in ('年齡', '重') else ()
        return 字(x.物) if x.物 is not None else 筆.空('東西', *屬字)
    if x.型 == '倍差':
        做的 = x.用 not in ('有', '年齡', '重') and (not 進出 or 自己)
        if 做的 and (自己 or x.物 is None):
            raise _不懂(f"還沒有寫法：{動卡['字']} 比幾倍再多幾個")
        if 做的:
            數(值們[1])
            再 = {'再少' if str(值們[1]).startswith('-') else '再多': 名字(值們[1].位, 值們[1].字)}
            筆.寫('比做量', 甲, 動卡['字'], 乙, x.物.字.replace(' ', '·'), '倍', 數(值們[0]), 角色='比', 時=時, 性質=再, 依=(名字(動卡['位'], 動卡['字']), 字(x.物)))
            行成事實_做量.尾巴(寫, 動)
            return _比的交代(行, 筆, 動, 用們, 位們, 界)
        筆.寫('比倍差', 甲, 乙, 物(), *map(數, 值們), 角色='持有' if not 進出 else '倍差', 時=時, 性質={'事': 名字(動卡['位'], 動卡['字'])} if 進出 else '')
    elif x.用 in ('有', '年齡', '重') or 進出:
        筆.寫('比較', 甲, 乙, 物(), x.型, 數(x.值), 角色=x.型, 時=時, 性質={'事': 名字(動卡['位'], 動卡['字'])} if 進出 else '', 依=(字(天),) if 自己 and x.乙 is not None else ())
    else:
        if 天 is not None and 趟:
            raise _不懂(f'還沒有寫法：兩個時間比 {天.字}')
        依 = [名字(動卡['位'], 動卡['字'])] + ([字(x.物)] if x.物 is not None else []) + ([字(天)] if 那天 is not None else [])
        另 = next((v for k, v in 行.動.items() if k != 動 and x.乙 is not None and (x.乙.位 < v['位']) and (v['原'] not in (*表['有'], *表['重說'].values())) and (x.乙.位 in {行.名(k2).位 for k2, _ in 行.角們(k, '主') if k2 in 行.卡})), None)
        if 另 and (not 趟) and (另['原'] != 動卡['原']):
            raise _不懂(f"前面是 {動卡['字']}，後面是 {另['字']}，比的不是同一件事")
        if 自己 and x.乙 is None and (not 趟):
            筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        單 = x.物.字.replace(' ', '·') if x.物 is not None else '同'
        筆.寫('比做量', 甲, 動卡['字'], 乙, 單, x.型, 數(x.值), 角色='比' if 趟 else '做', 時=時, 性質={'事': 名字(另['位'], 另['字'])} if 另 else '', 依=tuple(依))
        行成事實_做量.尾巴(寫, 動)
    return _比的交代(行, 筆, 動, 用們, 位們, 界)

def _比屬性(寫, 行, 動, x, 天):
    表 = 比.字表()
    if 天 is not None or x.乙 is None or x.用 not in (*_量得到, '價錢'):
        return None
    if x.用 == '價錢':

        def 寫價(甲, 字, 人, 數, 時):
            if x.型 not in ('差', '倍', '多成', '少成'):
                raise _不懂('價錢比幾倍再多幾元，還不會')
            if any((行.卡.get(k, {}).get('多') and 行.動[動]['字'].lower() != 'cost' and (not 比.是名目(行.卡[k]['字'])) for k, _ in 行.角們(動, '主'))) or any((n.代 and n.lower() != 'it' for n in (x.甲, x.乙))):
                raise _不懂('比價錢的是哪一樣東西，沒說清楚')
            寫.筆.寫('價比', 甲 if x.甲.代 else 字(x.甲), 人(x.乙) if x.乙.代 else 字(x.乙), x.型, 數(x.值), 角色='價錢比', 依=(字(x.物),) if x.物 is not None else ())
            for r in 寫.料.角 if 比.是名目(x.乙) else ():
                if r['角色'] == '屬' and r['誰'] in 寫.料.詞:
                    寫.筆.用到('誰的', *寫.料.起迄(r['誰']))
        return 寫價
    另外的 = {表['屬性多'].get(比.原級(w)) for k, w in 行.字.items() if 行.字位[k] > x.乙.位} - {None, x.用 if 行.中文 else None}
    if 另外的 or (x.乙.代 and x.甲.代 and (x.乙.lower() == x.甲.lower())) or x.乙.lower() in ('it', 'its') or (x.甲.lower() == 'it' and x.用 == '長' and (x.物 is None)):
        return None

    def 寫尺寸(甲, 字, 人, 數, 時):
        if x.型 not in ('差', '倍', '倍差'):
            raise _不懂(f'{x.用} 多幾成，還不會')
        高 = x.用 == '長' and any((行.卡.get(k, {}).get('型') == '人' for k, _ in 行.角們(動, '主')))
        種 = '高' if 高 else x.用
        if x.型 == '差' and (x.值.字.lower() == 'x' or (行.中文 and any((n['值'] == 'x' and n['原字'] == x.值.字 for n in 寫.料.數)))) and (x.物 is not None):
            寫.筆.寫('尺寸差', 甲, 人(x.乙), 種, x.物.字.replace(' ', '_'), 數(x.值), 角色='尺寸相比', 依=(字(x.物),))
            寫.用字(_尺寸的字, '哪一種尺寸')
            return
        倍, 差 = (數(v) for v in x.值) if x.型 == '倍差' else ('1', 數(x.值)) if x.型 == '差' else (數(x.值), '0')
        if x.物 is None and x.型 != '倍':
            raise _不懂('差多少沒寫單位')
        if x.甲.split()[-1].lower() == x.乙.split()[-1].lower() and ("'s " in x.甲 + x.乙 or any((n.split()[0].lower() in ('his', 'her', 'their', 'its', 'my', 'your', 'our') for n in (x.甲, x.乙)))):
            raise _不懂(f'{x.甲} 和 {x.乙} 都叫 {x.甲.split()[-1]}，尺寸還分不開')
        寫.筆.寫('尺寸比', 甲, 種, 人(x.乙), 種, 倍, 差, x.物.字.replace(' ', '_') if x.物 is not None else '沒寫', 角色='尺寸相比', 依=(字(x.物),) if x.物 is not None else ())
        寫.用字(_尺寸的字, '哪一種尺寸')
    return 寫尺寸

def _比一趟(行, 動, x):
    from 事實_做量 import 換成
    表 = 比.字表()
    多久的 = x.用 == '長' and x.物 is not None and ((換成(x.物.lower()) or [''])[0] == '時')
    if x.型 not in ('差', '倍') or (not 多久的 and (行.動[動]['原'] == 'be' or 行.動[動]['原'] in 表['有'])):
        return None
    if x.物 is not None and (換成(x.物.lower()) or x.物.lower() in 表['一趟的量']):
        號 = next((k for k, c in 行.卡.items() if c['位'] == x.物.位), None)
        for 每, _ in 行.角們(號, '每') if 號 else ():
            if 行.卡.get(每, {}).get('位') != x.物.位 + len(x.物.字) + 5:
                raise _不懂('還沒有寫法：每小時幾哩的差，基本行沒留原字')
            return 比.名(f"{x.物.字} per {行.卡[每]['字']}", x.物.位)
        return x.物
    if x.物 is not None and 行.角們(動, '久'):
        return x.物
    if x.型 == '倍' and (x.物 is None or (x.用 == '快' and any((行.名(k).位 == x.物.位 for k, _ in 行.角們(動, '受') if k in 行.卡)))) and (x.用 in 表['一趟的屬性']):
        return next((比.名(w, 行.字位[k]) for k, w in 行.字.items() if 表['屬性多'].get(w.lower()) == x.用), None)
    return None

def _比的時候(寫, 行, 筆, 動) -> tuple:
    表, 時, 日們 = (比.字表(), 寫.時 or '沒說', [])
    們 = [(行.字位[k], 行.字[k]) for k, _ in 行.角們(動, '時') if k in 行.字] + [(行.名(k).位, 行.名(k).字) for k, _ in 行.角們(動, '時') if k in 行.卡] + [(行.字位[k], w) for k, w in 行.字.items() if w.lower() in 表['現在字']]
    for p, w in sorted(set(們)):
        if w.lower() in 表['現在字']:
            時 = '現在'
        elif w.lower() not in 表['先後字'] and (not (w.lower() in 查.用處的字('今天') and len({p for p, _ in 們}) == 1 and any((角 == '比' and 行.卡.get(對, {}).get('型') != '時間' for _, 角, 對, _ in 行.角)))):
            日們.append(比.名(w, p))
            continue
        筆.行們.append(語.行('用', '時候', f'{w}@{p}', 我))
    than = max((行.字位[k] for k, w in 行.字.items() if w.lower() in ('than', 'as')), default=10 ** 9)
    前, 後 = ([d for d in 日們 if d.位 < than], [d for d in 日們 if d.位 > than])
    if len(前) > 1 or len(後) > 1:
        raise _不懂(f'還沒有寫法：兩個時間比 {日們[-1]}')
    return (時, (前 or 後 or [None])[0], 後[0] if 前 and 後 else None)

def _給誰的比(寫, 行, 動, x, 甲, 人, 數, 字, 時, 收們, 用們, 位們, 界) -> int:
    卡, 動卡, 筆 = (行.卡, 行.動[動], 寫.筆)
    別 = [(k, v) for k, v in 行.動.items() if k != 動 and v['原'] == 動卡['原']]
    底收 = [號 for k, _ in 別 for 號, _ in 行.角們(k, '到') if 號 in 卡]
    if not 底收 and x.乙 is not None and x.乙.代:
        底收 = [號 for 號, c in 卡.items() if c['位'] > x.乙.位 and c['型'] not in ('時間', '錢') and (not 號.startswith('代'))]
    if x.型 == '倍差' or len(收們) != 1 or len(底收) > 1:
        raise _不懂('還沒有寫法：給好幾個人，又跟別的比')
    if x.乙 is not None and any((k != 動 and v['位'] > x.乙.位 and (v['原'] not in (動卡['原'], 'do')) for k, v in 行.動.items())):
        raise _不懂('還沒有寫法：給出去的跟另一件事比')
    收 = 行.名(收們[0])
    import 補空格
    自己 = x.乙 is None or (x.乙.代 and (x.甲.代 and x.乙.lower() == x.甲.lower() or (not x.甲.代 and 補空格.性別(str(x.甲)) in (None, '', {'he': 'm', 'she': 'f'}.get(x.乙.lower())))))
    if x.乙 is not None and x.乙.代 and (not 自己):
        raise _不懂('還沒有寫法：跟誰給的那次比，代名詞分不出來')
    底名 = 行.名(底收[0]) if 底收 and 自己 else None
    乙 = 人(底名) if 底名 is not None else 甲 if 自己 else 人(x.乙)
    筆.寫('比較', 甲, 乙, 字(x.物) if x.物 is not None else 筆.空('東西'), x.型, 數(x.值), 角色=x.型, 時=時, 性質={'事': 名字(動卡['位'], 動卡['字']), '給': 名字(收.位, 收.字)}, 依=(名字(收.位, 收.字),))
    for n in (*((x.乙,) if x.乙 is not None and 自己 else ()), *((行.名(底收[0]),) if 底收 and (not 自己) else ())):
        筆.行們.append(語.行('用', '跟自己比', f'{n.字}@{n.位}', 我))
    for _, v in 別:
        筆.行們.append(語.行('用', '句型', f"{v['字']}@{v['位']}", 我))
    if x.乙 is not None and 自己:
        筆.行們 += [語.行('用', '句型', f'{w}@{行.字位[k]}', 我) for k, w in 行.字.items() if w.lower() in (動卡['原'], 動卡['字'].lower()) and 行.字位[k] > x.乙.位]
    加 = [n for n in (收, 底名) if n is not None]
    return _比的交代(行, 筆, 動, [*用們, *加], 位們 | {n.位 for n in 加}, 界)

def _比的交代(行, 筆, 動, 用們, 位們, 界) -> int:
    表 = 比.字表()
    的 = {w.lower() for k in ('多', '少', '同', '標準', '量名', '屬性名', '倍字尾', '計') for w in 表[k]}
    起, 迄 = (min(位們), max((n.位 + len(n.字) for n in 用們)))
    候 = {(行.字位[k], w) for k, w in 行.字.items()} | {(p, w) for w, p, _ in 行.量字} | {(c['位'], c['字']) for c in 行.卡.values()}
    句型 = {(行.動[動]['位'], 行.動[動]['字'])}
    到 = max([迄 + 8, *(p for p, w in 候 if 迄 < p <= 迄 + 20 and ('那個數' in 查.字的用處(w.lower()) or w.lower() in {*表['計'], *倍再加減.句型字}))])
    for p, w in 候:
        if not (max(界[0], 0) <= p < 界[1] and p not in {n.位 for n in 用們} and (起 - 20 <= p <= 到)):
            continue
        低 = w.lower()
        if 低 in 的 or 低 in 倍再加減.句型字 or '那個數' in 查.字的用處(低) or (比.原級(w) in {**表['屬性多'], **表['屬性少']}) or (低 in 表['重說'] and (p > 迄 - 1 or any((p == n.位 + len(n.字) + 1 for n in 用們)))) or (p == 迄 + 1 and 低 in (行.動[動]['原'], 行.動[動]['字'].lower())):
            句型.add((p, w))
    句型 |= {(p, w) for w, p in 行.合字}
    for k, v in 行.動.items():
        if k != 動 and (v['原'] in 表['拿來比'] or (any((線.startswith('前面那個') for _, 線 in 行.角們(k, '受'))) and v['原'] in (行.動[動]['原'], 'have'))):
            句型.add((v['位'], v['字']))
    if 行.那裡有(動):
        for h in {對 for _, 角, 對, _ in 行.角 if 角 == '處'} | {對 for 對, _ in 行.角們(動, '主')}:
            if h in 行.卡:
                筆.行們.append(語.行('用', '地方', f"{行.卡[h]['字']}@{行.卡[h]['位']}", 我))
    向字 = [w for _, w in 句型 if w.lower() in 表['多'] + 表['少']]
    if len(向字) > 1:
        raise _不懂(f"有 {len(向字)} 個比較的字：{'、'.join(向字)}")
    for p, w in sorted(句型):
        筆.行們.append(語.行('用', '句型', f'{(行.真字.get(p, w) if 行.中文 else w)}@{p}', 我))
    for p, w in sorted({z for n in 用們 for z in n.用}):
        筆.行們.append(語.行('用', '主語', f'{w}@{p}', 我))
    return 迄
