# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
import 幾段合成 as 段表
import 數詞
import 螺旋語 as 語
from 基本.查 import 數是, 查行
from .有一群 import 不剛好
from .試算_連乘 import 不乘, 切成
我 = '缺哪次'
_第號 = {w: i for i, w in enumerate(數詞.第幾字) if w}
_幾次的角 = {'處', '時', '久'}
_差的那次 = {'last', 'other', 'remaining', 'final', 'missing'}
_一定能問 = {'score', 'number', 'average', 'mean', 'total', 'sum', 'get', 'be', 'need', 'have', 'find', 'do', 'average·be', 'calculate', 'value', 'weigh', 'weight', 'add', 'up'}

@lru_cache(1)
def _平均字() -> frozenset:
    import 問平均
    return frozenset(問平均.字表()['平均']) | {'averages', 'averaged'}

@lru_cache(1)
def _合計字() -> frozenset:
    return frozenset(段表._表['合計'])

def _是次(字: str) -> bool:
    return bool(re.fullmatch(段表._次, 字.lower()))

def _字們(料) -> list:
    位 = {}
    for 種 in ('字', '詞', '代', '動', '數'):
        for d in 料.全部(種):
            位.setdefault(int(d['位'] or -1), d['原字'].lower())
    for d in 料.全部('修'):
        位.setdefault(int(d['位'] or -1), d['修'].lower())
    for d in 料.全部('數'):
        if d['怎麼跟'] == '第幾' and d['值'].isdigit() and (int(d['值']) < len(數詞.第幾字)):
            位[int(d['位'] or -1)] = 數詞.第幾字[int(d['值'])]
    return [w for _, 們 in sorted(位.items()) for w in 們.split()]
from 詞形 import 單 as _單數

def _第幾(字們: list):
    們 = {_第號[w] for w in 字們 if w in _第號}
    return 們.pop() if len(們) == 1 else None
_一串 = re.compile('\\$?\\d+(?:\\.\\d+)?(?: [a-z]+)?(?:(?:,? and |, )\\$?\\d+(?:\\.\\d+)?(?: [a-z]+)?)*(?:,? and|,)(?: \\$)?')

def _一句(料, 句: str, 數們=None) -> dict:
    字們 = _字們(料)
    均 = bool(_平均字() & {*字們})
    是 = {d['號'] for d in 料.全部('動') if d['原形'] == 'be'}
    次, 值, 位們, 名, 單 = ([], [], [], [], set())
    for n in sorted(料.全部('數') if 數們 is None else 數們, key=lambda d: int(d['位'] or -1)):
        if n['值'] == 'x' or n['原字'].lower() in 數詞.冠 or n['值'] in ('total', 'all', 'amount', 'number') or (n['怎麼跟'] == '第幾') or 數是(n, '每一個') or (n['原字'].lower() == 'one' and any((m['修'].lower() in _差的那次 for m in 料.全部('修', 號=n['跟'])))):
            continue
        if '/' in n['值'] and n['怎麼跟'] != '其中' and (n['原字'].lower().split()[-1] in 數詞.第幾):
            continue
        if not n['值'].replace('.', '', 1).isdigit():
            raise 不乘(f"{n['原字']} 不是剛好幾次、剛好多少")
        卡 = 料.卡.get(n['跟'], {})
        角們 = 料.全部('角', 誰=n['跟'])
        裝它的 = {r['號'] for r in 角們 if r['角色'] == '內'}
        那群的 = any((料.卡.get(h, {}).get('型別') in ('一群人', '組織') and (not _平均字() & {m['修'].lower() for m in 料.全部('修', 號=h)}) for h in 裝它的))
        主詞的 = 那群的 or any((r['角色'] == '主' for r in 角們)) or (均 and 是 and any((r['角色'] == '內' for r in 角們)))
        借來 = bool(卡) and int(卡['位'] or -1) < int(n['位'] or -1)
        是次 = not 借來 and _是次(卡.get('原字', '')) or any((m['修'].lower() in _第號 for m in 料.全部('修', 號=n['跟'])))
        約 = 不剛好(料, n).lower()
        if 約 and 約 != 'over':
            raise 不乘(f'{約}：說的不是剛好多少')
        if n['怎麼跟'] == '其中' or 主詞的 or 是次 or any((r['角色'] in _幾次的角 for r in 角們)):
            次.append(int(F(n['值'])) if F(n['值']).denominator == 1 else 0)
            名.append(卡.get('原形', '') if 卡.get('型別') else '')
        elif 約:
            raise 不乘(f'{約}：說的不是剛好多少')
        else:
            值.append(F(n['值']))
            位們.append(int(n['位']))
            單.add(卡.get('原形', '') if 卡.get('型別') and (not 借來) else '')
    if len(次) > 1 or 0 in 次:
        raise 不乘('幾次說了兩個')
    各次 = [_第號[w] for w in 字們 if w in _第號]
    各次 = 各次 if len(各次) == len(值) > 1 and (not 次) and (not 均) else []
    if len(值) > 1 and (not 各次) and (not _一串.fullmatch(句[位們[0]:位們[-1]].strip())):
        raise 不乘('幾個數不是並列的一串')
    合 = {*字們} & _合計字() and (not 均)
    群 = {d['原形'] for d in 料.全部('詞')} if 均 and (not 次) else set()
    return {'群': 群, '說時間': any((料.卡.get(n['跟'], {}).get('型別') == '時間' and int(n['位'] or -1) in 位們 for n in 料.全部('數'))), '合': bool(合), '另': bool(均 and 次 and ('another' in 字們 or any((n['怎麼跟'] == '第幾' for n in 料.全部('數'))))), '次': 次[0] if 次 else None, '值': 值, '均': 均, '第': _第幾(字們), '名': {*名} - {''}, '單': 單, '字': 字們, '末': 'last' in 字們, '各次': 各次}

def _到第幾次(句: dict, 段: list):
    return 句['第'] if 段 and 段[-1]['位'] == '全' and (句['第'] == 段[-1]['次'] + 1) else None

def _分開讀(料, 句):
    from 基本.查 import 用處的字
    if len(料.全部('數')) != 4 or len(料.動們) != 2 or any((d['原形'] not in _平均字() for d in 料.動們)):
        return [_一句(料, 句)]
    主們 = [{x['誰'] for x in 料.角.get(d['號'], []) if x['角色'] == '主'} for d in 料.動們]
    if len(主們[0]) != 1 or 主們[0] != 主們[1]:
        raise 不乘('兩段平均不是同一個主詞')
    批們, 用過, 屬主 = ([], set(), [])
    for 動 in 料.動們:
        角 = 料.角.get(動['號'], [])
        數們 = [n for x in 角 if x['角色'] in {'受', *_幾次的角} for n in 料.數.get(x['誰'], [])]
        位 = {n['位'] for n in 數們}
        if len(位) != 2 or 位 & 用過:
            raise 不乘('兩段平均的數沒有各自分開')
        用過.update(位)
        批 = _一句(料, 句, 數們)
        if not 批['次'] or len(批['值']) != 1:
            raise 不乘('這一段少了幾次或平均')
        修 = {x['修'].lower() for r in 角 if r['角色'] in _幾次的角 for x in 料.修.get(r['誰'], [])}
        屬主.append({x['依據'] for r in 角 if r['角色'] in _幾次的角 for x in 料.角.get(r['誰'], []) if x['角色'] == '屬'})
        有序 = 修 <= 用處的字('後面那個') if 批們 else _第號.get(next(iter(修), '')) == 1
        if len(修) != 1 or not 有序:
            raise 不乘('兩批的先後不明')
        批['單'] = {料.卡.get(x['誰'], {}).get('原形', '') for x in 角 if x['角色'] == '受' and 料.卡.get(x['誰'], {}).get('型別')}
        批.update(另=bool(批們), 第=None)
        批們.append(批)
    if 屬主[0] != 屬主[1] or 批們[0]['單'] != 批們[1]['單']:
        raise 不乘('兩批的主人或單位不同')
    if not 批們[0]['名'] or 批們[0]['名'] != 批們[1]['名']:
        raise 不乘('兩批種類不明或不同')
    return 批們

def _段們(句們: list) -> tuple:
    段, 前幾, 後幾, 光次, 光均 = ([], [], [], None, None)
    for i, 句 in enumerate(句們, 1):
        次, 值 = (句['次'], 句['值'])
        if 句['均'] and len(值) == 1:
            if 次:
                段.append(段表.造段(次, 次 * 值[0], '另' if 句['另'] else '全'))
            elif (句['第'] or 0) > 1 and 段 and (段[-1]['位'] == '全') and (句['第'] == 段[-1]['次'] + 1):
                段.append(段表.造段(句['第'], 句['第'] * 值[0], '全'))
            elif 句['第'] or 光均 is not None:
                raise 不乘(f'第 {i} 句是幾次的平均，看不出來')
            else:
                光均 = 值[0]
        elif 句['合'] and (共 := (次 or _到第幾次(句, 段))) and (len(值) == 1):
            段.append(段表.造段(共, 值[0], '全'))
        elif 句['合'] and (not 次) and 句['第'] and (len(值) == 1):
            raise 不乘(f'第 {i} 句是一共，還是只有那一次，看不出來')
        elif 次 and (not 值) and (光次 is None) and (not 句['均']):
            光次 = 次
        elif len(值) > 1 and (not 句['各次']) and (not 句['均']) and (次 in (None, len(值))) and (句['第'] in (None, 1)):
            段.append(段表.造段(len(值), sum(值), '列'))
            前幾, 後幾 = (值 if 句['第'] == 1 else 前幾, 值 if 句['末'] else 後幾)
        elif 句['各次']:
            段 += [段表.造段(1, v, '單', 第) for v, 第 in zip(值, 句['各次'])]
        elif len(值) == 1 and 次 == 1 and (not 句['均']):
            段.append(段表.造段(1, 值[0], '列'))
        elif len(值) == 1 and (not 次) and (not 句['均']) and 句['第']:
            段.append(段表.造段(1, 值[0], '單', 句['第']))
        elif len(值) == 1 and (not 次) and (not 句['均']) and ('another' in 句['字']):
            段.append(段表.造段(1, 值[0], '另'))
        else:
            raise 不乘(f'第 {i} 句不是在說幾次、各多少')
    if (光次 is None) != (光均 is None):
        raise 不乘('平均是幾次的平均，沒說')
    if 光次:
        段.append(段表.造段(光次, 光次 * 光均, '全'))
    return (段, 前幾, 後幾)

def _不是換手(料們: list, 句們: list) -> None:
    均動 = {d['原形'] for 料, 句 in zip(料們, 句們) if 句['均'] for d in 料.全部('動')}
    for 料, 句 in zip(料們[:-1], 句們):
        單 = 句['單'] - {''}
        行 = {'score', 'weigh', 'cost', 'measure'} | 均動 | ({'get'} if 單 <= {'point', 'mark'} else set()) | ({'take'} if 句['說時間'] else set()) | ({'add'} if (句['第'] or 0) > 1 else set())
        if 句['值'] and (not 句['均']) and (別 := [d['原形'] for d in 料.全部('動') if 料.類.get(d['號']) not in ('是', '有') and d['原形'] not in 行]):
            raise 不乘(f'{別[0]} 說的是有進有出，不是那一次是多少')

def _問(問料, 問: dict) -> str:
    問們, 字們 = (問料.全部('問'), {*問['字']})
    if len(問們) > 1 or (not 問們 and 'what' not in 字們) or any((r['角色'] in ('比', '倍', '除外', '剩') for r in 問料.全部('角'))):
        raise 不乘('問的不是哪一次多少')
    if 問['第'] and (not 問['次']) and 問['合'] and (not 問['值']):
        問['次'] = 問['第']
        return '合計'
    if (問['第'] and (not 問['次']) or _差的那次 & 字們) and bool(問['值']) == 問['均']:
        return '缺'
    if not 問['值'] and 問['均']:
        return '平均'
    if not 問['值'] and (_合計字() & 字們 or {'add', 'up'} <= 字們 or (問們 and 問們[0]['算什麼'] == '總共')):
        return '合計'
    raise 不乘('問的不是哪一次多少')

def _同一回事(料們: list, 句們: list, 問句: str) -> None:
    人 = {d['原字'] for 料 in 料們 for d in 料.全部('詞') if d['型別'] == '人' and d['原字'][:1].isupper() and (d['原字'].lower() not in 數詞.個)}
    if len(人) > 1:
        raise 不乘('不只一個人')
    if len(set().union(*(x['單'] for x in 句們)) - {''}) > 1:
        raise 不乘('單位不一樣')
    名 = set().union(*(x['名'] for x in 句們))
    if len(名) > 1 and (not all(map(_是次, 名))):
        raise 不乘(f"{'、'.join(sorted(名))} 是不是同一回事，看不出來")
    說過 = {d['原形'] for 料 in 料們[:-1] for 種 in ('詞', '動') for d in 料.全部(種)} | {d['原字'].lower() for 料 in 料們[:-1] for d in 料.全部('字')} | _一定能問
    from 問平均 import _不算
    from 讀者寫行 import 字表
    懂 = (說過 | {w for x in 句們[:-1] for w in x['字']} | _不算 | _差的那次 | {*數詞.個} | {*_第號} | _平均字() | {*字表()['虛字']} | {d['原字'].lower() for d in 料們[-1].全部('代')} | _合計字() | {'must', 'should', 'will', 'would', 'long', 'old', 'new', 'overall', 'altogether'}) - {'above', 'below', 'under', 'than', 'more', 'less', 'fewer'}
    原形 = {d['原字'].lower(): d['原形'] for 種 in ('詞', '動') for d in 料們[-1].全部(種)}
    if (沒 := [w for w in re.findall('\\b[a-z]+', 問句.lower()) if w not in 懂 and 原形.get(w) not in 懂 and (not w.replace('.', '', 1).isdigit())]):
        raise 不乘(f'問句的 {沒[0]} 沒讀到')
    if any((d['情形'] not in ('發生', '必須', '不知道') for 料 in 料們 for d in 料.全部('動'))):
        raise 不乘('有還沒做、或沒做的')

def _算(段: list, 前幾: list, 後幾: list, 要: str, 問: dict) -> F:
    import 交模擬算
    if 問['值']:
        幾 = 問['次'] or 問['第']
        if not (問['均'] and len(問['值']) == 1 and 幾) or any((x['位'] == '全' for x in 段)):
            raise 不乘('問句的數是什麼，看不出來')
        段 = [*段, 段表.造段(幾, 幾 * 問['值'][0], '全')]
    if (群 := [x for x in 段 if x['位'] == '另' and x['次'] > 1]):
        if 要 == '平均' and (not 問['次']) and 問['第'] and (問['第'] <= len(段)) and all((x['位'] in ('全', '另') for x in 段)):
            return 段[問['第'] - 1]['合'] / 段[問['第'] - 1]['次']
        if len(群) != len(段) - 1 or 段[0]['位'] != '全' or 要 == '缺' or (not (問['次'] or {*問['字']} & {'all', 'overall', *_合計字()})):
            raise 不乘('問的是哪一群，看不出來')
        全, 部 = (None, 段)
    else:
        全, 部 = 段表._排(段)
    if 全 == '分不清' or not (全 or 部):
        raise 不乘('哪幾次在裡面、哪幾次是另外的，分不清')
    if 全 and 'new' in 問['字'] and (not any((x['位'] == '全' for x in 部))):
        raise 不乘('new 說的是變過以後，看不出來怎麼變')
    if 要 == '缺':
        第 = 問['第']
        說過 = {x['第']: x['合'] for x in 部 if x['第']} | dict(enumerate(前幾, 1)) | (dict(enumerate(後幾, int(全['次']) - len(後幾) + 1)) if 全 else {})
        if 第 and 第 in 說過:
            return 說過[第]
        if not 全 or 全['次'] - sum((x['次'] for x in 部)) != 1:
            raise 不乘('還差不只一次，不知道各是多少')
        if 第 and 第 != 全['次'] and (not (第 < 全['次'] and len(說過) == 全['次'] - 1)) or (後幾 and (not 第)):
            raise 不乘('沒說的是第幾次，看不出來')
    elif 問['次'] and 問['次'] != (總 := (全['次'] if 全 else sum((x['次'] for x in 部)))):
        if 全 and {'other', 'remaining', 'rest'} & {*問['字']}:
            if 總 - sum((x['次'] for x in 部)) != 問['次']:
                raise 不乘(f"另外還有 {總 - sum((x['次'] for x in 部))} 次，問的是 {問['次']} 次")
            部 = [段表.造段(問['次'], 全['合'] - sum((x['合'] for x in 部)), '全')]
        中 = [x for x in 部 if x['次'] == 問['次']]
        if len(中) != 1:
            raise 不乘(f"問的是 {問['次']} 次，說的是 {總} 次")
        全, 部 = (None, 中)
    elif 全:
        if 要 == '平均':
            raise 不乘('平均題目給了，問的是哪幾次的平均看不出來')
        全, 部 = (None, [全])
    r = 交模擬算.算一張表(段表.寫表(全, 部, 要))
    if r.get('判') != '答' or F(str(r['值'])) < 0:
        raise 不乘('算出來不合理')
    return F(str(r['值']))

def 答(題: str) -> tuple:
    from . import 傳行
    句, 底 = 切成(題)
    try:
        if len(句) < 2 or not any((_平均字() & {*x.lower().replace(',', ' ').rstrip('.?').split()} for x in 句)):
            raise 不乘('沒有說平均')
        料們 = [查行(x) for x in 底]
        各句 = [_分開讀(x, y) for x, y in zip(料們[:-1], 句[:-1])]
        讀 = [批[0] for 批 in 各句] + [_一句(料們[-1], 句[-1])]
        名 = set().union(*(x['名'] | x['群'] for x in 讀[:-1])) - set().union(*(x['單'] for x in 讀 if x['均']))
        if (問幾 := re.match('(?i)how many (?:[a-z]+ )*?([a-z]+)', 句[-1])) and _單數(問幾[1]) in 名:
            raise 不乘('問的是有幾次，不是多少')
        for x in 讀:
            if len(x['值']) == 1 and (not x['次']) and (not x['均'] or x is 讀[-1]) and (not x['第']) and (x['單'] <= 名) and x['單'] and (x['單'] != {''}):
                x.update(次=int(x['值'][0]), 值=[], 單=set())
        要 = _問(料們[-1], 讀[-1])
        _不是換手(料們, 讀)
        _同一回事(料們, 讀, 句[-1])
        if not 讀[-1]['值'] and (not any((x['均'] or (x['第'] == 1 and len(x['值']) > 1) for x in 讀[:-1]))):
            raise 不乘('沒有說幾次的平均')
        批們 = [批 for 句批 in 各句 for 批 in 句批]
        值 = _算(*_段們(批們), 要, 讀[-1])
        行們 = [r for _, _, r in 傳行.傳(句, 基本們=底).行 if 語.種類(r) == '有']
        for k, 料 in enumerate(料們[:-1], 1):
            for n in 料.全部('數'):
                if not any((r.endswith(f"｜{n['位']}@{k}") for r in 行們)):
                    行們.append(語.行('有', f"{n['跟']}@{k}", 料.卡.get(n['跟'], {}).get('原形', ''), n['值'], '', '有', k, '', f"{n['位']}@{k}"))
            for x in 各句[k - 1]:
                行們.append(語.行('幾次', k, x['次'] or '', ' '.join(map(str, x['值'])), '平均' if x['均'] else '合計' if x['合'] else '各多少', x['第'] or '', 我))
            行們 += [y for d in 料.全部('疑') if '沒讀到' in d['為什麼'] or '有數' in d['為什麼'] or ('沒有跟到東西' in d['為什麼'] and d['為什麼'].split()[0].isdigit()) for y in 傳行.清憑(底[k - 1], d, 我)]
    except 不乘 as e:
        return (None, str(e), [])
    return (str(值), '', 行們)
