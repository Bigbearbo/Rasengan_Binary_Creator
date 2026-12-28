# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 螺旋語 as 語
from 事實種類 import 題目沒說
from 基本.查 import 查行, 用處的字
from .重 import _表
from .試算_連乘 import _真的, _單位, 不乘, 切成
全部 = ''

def _問誰(料) -> list:
    問們, 動們 = (料.全部('問'), 料.動們)
    主動 = [d for d in 動們 if d['原形'] != 'be'] or 動們
    if not 問們 and len(動們) == 1:
        問們 = [{'什麼': d['號']} for d in 料.全部('字') if d['原形'] == 'what' and 料.誰(動們[0]['號'], '受') == [d['號']]] or [{'什麼': x} for x in 料.誰(動們[0]['號'], '主') if x in 料.卡 and 料.卡[x].get('原形') in _表()['名'] and any((d['原形'] == 'what' for d in 料.全部('字')))]
    if len(問們) != 1 or len(主動) != 1 or any((d['情形'] not in _真的 for d in 動們 if d['情形'] != '不知道')):
        raise 不乘('問的不是多重')
    號, 動 = (問們[0]['什麼'], 主動[0])
    原 = 料.卡.get(號, {}).get('原形') or next((d['原形'] for d in 料.全部('字') if d['號'] == 號), '')
    合 = {*_表()['合']}
    if 原 in _表()['名'] + _表()['載的'] and (動['原形'] == 'be' or (料.誰(動['號'], '受') == [號] and (not 料.誰(動['號'], '主')))):
        修 = {m['修'].lower() for m in 料.修.get(號, [])}
        if 修 - 合:
            raise 不乘('問的不是合起來多重')
        們 = 料.誰(號, '內') + 料.誰(號, '屬')
        if not 們 and 修:
            們 = [全部]
        if len(們) == 1 and 們[0]:
            誰原 = 料.字(們[0])
            們 += [d['誰'] for d in 料.全部('角') if d['號'] == 動['號'] and d['角色'] == '主' and (d['誰'] not in (號, 們[0])) and 料.全部('並列') and 誰原]
    elif 原 in _表()['樣'] and 動['原形'] == 'be' or 動['原形'] in _表()['動']:
        們 = 料.誰(動['號'], '主')
    elif 原 in _表()['名'] and {m['修'].lower() for m in 料.修.get(號, [])} and (not {m['修'].lower() for m in 料.修.get(號, [])} - 合) and (not [d for d in 料.全部('詞') if d['號'] != 號 and d['型別'] != '度量']):
        們 = [全部]
    elif 動['原形'] in _表()['扛'] and (原 in _表()['名'] or ((u := _單位(原)) and u.dim.startswith('重量') and (not 料.誰(號, '內')))) and 料.誰(動['號'], '主'):
        們 = [全部]
    else:
        raise 不乘('問的不是多重')
    出 = []
    們 = [全部 if x in 料.卡 and 料.卡[x].get('原形') in _表()['載的'] else x for x in 們]
    for x in 們:
        代 = next((d for d in 料.全部('代') if d['號'] == x), None)
        if x and x not in 料.卡 and (not 代) or (代 and (not 代['線索'].startswith('多'))):
            raise 不乘('問的是哪一個，沒讀到')
        幾 = [n['值'] for n in 料.數.get(x, []) if n['怎麼跟'] in ('幾個', '其中') and n['原字'].lower() not in ('a', 'an', 'the', *用處的字('全部'))]
        修 = {m['修'].lower() for m in 料.修.get(x, [])}
        if len(幾) > 1 or (幾 and (not 幾[0].isdigit())):
            raise 不乘('問的是一個還是全部，不清楚')
        出.append((全部 if 代 else x, int(幾[0]) if 幾 else None, bool(修 & {*_表()['裝滿的']}), _裝的(料, x)))
    if not 出:
        raise 不乘('問誰多重，沒讀到')
    return 出

def _裝的(料, x) -> set:
    return {料.卡[y].get('原形') for y in 料.誰(x, '內') if y in 料.卡}

def 答(題: str) -> tuple:
    from . import 傳行
    句, 底 = 切成(題)
    用 = []
    try:
        if len(句) < 2:
            raise 不乘('只有一句')
        問料 = 查行(底[-1])
        問們 = _問誰(問料)
        b = 傳行.傳(句[:-1], 基本們=底[:-1])
        大 = [{**d, '句': k} for _, k, r in b.行 if r.startswith('大小｜') for d in 語.取欄([r], '大小') if d['哪種'] in ('重', '合重')]
        有 = [{**d, '行': r} for _, _, r in b.行 if r.startswith('有｜') for d in 語.取欄([r], '有')]
        名們 = {d['名'] for d in 有 if d['名'] and (not d['單位']) and (d['情形'] == '有')} or {d['名'] for d in 大 if d['名']}
        if len(名們) == 1:
            大, 有 = ([{**d, '名': d['名'] or next(iter(名們))} for d in x] for x in (大, 有))
        if any((料.動的[v]['情形'] not in _真的 for 料 in map(查行, 底[:-1]) for v in 料.動的)):
            raise 不乘('還沒做的')
        料們 = [查行(x) for x in 底[:-1]]
        份們 = [{**d, '行': r} for _, _, r in b.行 if r.startswith('每份｜') for d in 語.取欄([r], '每份') if d['底幾個'] == '1']

        def 說的是重(d) -> bool:
            u = _單位(d['物'])
            if not u or not u.dim.startswith('重量') or (not d['值']):
                return False
            k = next((int(x.split('@')[1]) for x in (d.get('物號') or '', d.get('底號') or '') if '@' in x), 0)
            料 = 料們[k - 1] if 0 < k <= len(料們) else None
            return bool(料) and (any((v['原形'] in _表()['動'] for v in 料.動們)) or not d.get('物號') or any((r['角色'] == '內' and r['誰'] == d['物號'].split('@')[0] and (r['號'] == d['底號'].split('@')[0]) for r in 料.全部('角'))))

        def 一個(名):
            中 = [d for d in 大 if d['名'] == 名 and d['哪種'] == '重']
            if not 中 and len((份 := [d for d in 份們 if d['底'] == 名 and 說的是重(d)])) == 1:
                用.append(份[0]['行'])
                單們.add(份[0]['物'])
                return (F(份[0]['值']), 份[0]['物'])
            if len(中) != 1:
                raise 不乘(f'一個 {名} 多重，說了 {len(中)} 次')
            d = 中[0]
            用.append(語.行('大小', f"{d['誰']}@{d['句']}", 名, *(d[k] for k in ('哪種', '值', '單位', '冪', '動', '何時')), 'each weight' if d['依據'].startswith('each ') else '', d['寫的']))
            單們.add(d['單位'])
            用.extend((語.行('有', f"{d['誰']}@{d['句']}", 名, 1, '', '就一個', d['句'], '', '') for n in 語.取欄(底[d['句'] - 1], '數') if n['跟'] == d['誰'] and n['原字'].lower() == 'one'))
            return (F(中[0]['值']), 中[0]['單位'])

        def 有幾個(名):
            中 = [d for d in 有 if d['名'] == 名]
            if len(中) != 1 or not 中[0]['值'].isdigit() or 中[0]['情形'] not in ('有', '裡'):
                raise 不乘(f'有幾個 {名}，說了 {len(中)} 次')
            用.append(中[0]['行'])
            return int(中[0]['值'])

        def 裝的多重(名):
            中 = [d for d in 有 if d['名'] == 名 and d['單位']]
            if not 中:
                if not any((料.卡[k].get('原形') == 名 for 料 in 料們 for k in 料.卡)):
                    raise 不乘(題目沒說(f'{名} 前面沒說過'))
                袋 = [d['底'] for d in 份們 if d['物'] == 名 and (not d['值'])]
                裡 = [d for d in 份們 if [d['底']] == 袋 and d['值'] and (u := _單位(d['物'])) and u.dim.startswith('重量')]
                if len(裡) != 1:
                    return None
                用.append(裡[0]['行'])
                單們.add(裡[0]['物'])
                return (有幾個(袋[0]), (F(裡[0]['值']), 裡[0]['物']))
            u = _單位(中[0]['單位'])
            if len(中) != 1 or not u or (not u.dim.startswith('重量')) or (中[0]['情形'] not in ('每', '有')):
                raise 不乘(f'{名} 一共多重，還不會算')
            d = 中[0]
            用.append(d['行'])
            單們.add(d['單位'])
            每 = d['情形'] == '每' or (any((r.startswith(f"每份｜{d['樣']}｜1｜{d['單位']}｜{d['值']}｜") for _, _, r in b.行)) and any((x['名'] == d['樣'] for x in 有)))
            return (有幾個(d['樣']) if 每 else 1, (F(d['值']), d['單位']))

        def 有沒有重(名) -> bool:
            return any((d['名'] == 名 for d in 大)) or any((d['底'] == 名 and 說的是重(d) for d in 份們))
        單們, 件 = (set(), [])
        攤開 = []
        for 號, 幾, 滿, 哪種 in 問們:
            if 號 != 全部:
                攤開.append((號, 問料.卡[號]['原形'], 幾, 滿, 哪種))
                continue
            有的 = list(dict.fromkeys((d['名'] for d in 有 if not d['單位'])))
            重的 = [x for x in dict.fromkeys([d['名'] for d in 大] + [d['底'] for d in 份們]) if 有沒有重(x)]
            名們 = 重的 if 幾 is not None or not 有的 else 有的
            if not 名們 or (幾 is not None and len(名們) != 1):
                raise 不乘('問的是哪一個，沒讀到')
            攤開 += [('它們', x, 幾, False, set()) for x in 名們]
        for 號, 名, 幾, 滿, 哪種 in 攤開:
            說過 = [y for 料 in 料們 for k in 料.卡 if 料.卡[k].get('原形') == 名 and (y := _裝的(料, k))]
            if 哪種 and 說過 and (哪種 not in 說過) or len({*map(frozenset, 說過)}) > 1:
                raise 不乘(f'問的是哪一種 {名}，跟說的對不上')
            多 = 號 == '它們' or 問料.卡[號].get('單複') == '多'
            if 滿 and (not 多) and (幾 is None):
                裡 = list(dict.fromkeys((d['名'] for d in 有 if d['名'] != 名)))
                if not 裡:
                    raise 不乘('裡面裝了幾個，沒說')
                件 += [(1, 一個(名)), *((有幾個(x), 一個(x)) for x in 裡)]
            elif 幾 is None and (not 滿) and (裝 := 裝的多重(名)):
                件.append(裝)
            elif 幾 is not None:
                件.append((幾, 一個(名)))
                用 += [d['行'] for d in 有 if d['名'] == 名 and d['值'] == str(幾)]
                用.append(語.行('有', f'{號}@{len(底)}', 名, 幾, '', '問的', len(底), '', ''))
            elif 多:
                件.append((有幾個(名), 一個(名)))
            elif len(攤開) > 1:
                件.append((1, 一個(名)))
            else:
                raise 不乘('問的是空的還是裝了東西的，沒說')
        要 = [問料.卡[k]['原形'] for k in 問料.卡 if 問料.型別(k) == '度量' and _單位(問料.卡[k]['原形']) and _單位(問料.卡[k]['原形']).dim.startswith('重量')]
        if len(要) > 1 or (not 要 and len(單們) > 1):
            raise 不乘('要用哪個單位，沒說')
        到 = 要[0] if 要 else next(iter(單們))
        共 = F(0)
        for 幾, (值, 單) in 件:
            甲, 乙 = (_單位(單), _單位(到))
            if 單 != 到 and (not 甲 or not 乙 or 甲.dim != 乙.dim):
                raise 不乘('單位換不過去')
            共 += 幾 * 值 * (1 if 單 == 到 else F(甲.factor) / F(乙.factor))
        空 = [w for 行 in 底[:-1] for d in 語.取欄(行, '字') if (w := d['原字'].lower()) in _表()['空的']]
        用 += [語.行('沒用', f'{w} 說的是空的時候多重') for w in 空]
        用 += [語.行('沒用', f"{d['原字']} 說的是一次搬，不改多重") for 行 in 底[:-1] for d in 語.取欄(行, '字') if d['原字'].lower() in _表()['不改多重']]
    except 不乘 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), [])
    return (str(共), '', list(dict.fromkeys(用)))
