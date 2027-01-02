# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
我 = '哪天幾個'

class _不會(ValueError):
    pass

def _天們(底: list, 文: str='') -> list:
    import 休息日
    import 到那麼多
    import 螺旋語 as 語
    末 = 休息日.周末們()
    角們, 修們 = (語.取欄(底, '角'), 語.取欄(底, '修'))
    除外 = {d['誰'] for d in 角們 if d['角色'] == '除外'}
    介 = {d['誰']: d['依據'] for d in 角們 if d['角色'] == '時'}
    其餘 = {d['號'] for d in 語.取欄(底, '用處') if d['哪種'] == '其餘'}
    字位 = {d['位'] for d in 語.取欄(底, '字') if d['號'] in 其餘}
    出 = []
    for d in 語.取欄(底, '詞'):
        if d['型別'] != '時間':
            continue
        原, 飾 = (d['原形'].lower(), {x['修'].lower(): x['位'] for x in 修們 if x['號'] == d['號']})
        名 = 休息日.第幾天(原)
        if 名 is not None:
            天 = {名}
        elif 原 == 'weekend' or (原 == 'day' and 'weekend' in 飾):
            天 = 末
        elif 原 == 'weekday' or (原 == 'day' and 'week' in 飾):
            天 = set(range(7)) - 末
        elif 原 == 'day' and any((p in 字位 for p in 飾.values())):
            天 = None
        elif 原 == 'day':
            天 = set(range(7))
        else:
            continue
        休息日.要說得出哪幾個(底, d, 天)
        出.append([int(d['位']), 天, d['號'] in 除外, 介.get(d['號'], ''), 名, int(d['位']) + len(d['原字'])])
    for d in 修們:
        if (名 := 休息日.第幾天(d['修'])) is not None:
            出.append([int(d['位']), {名}, False, '', None, 0])
        elif 到那麼多.多久一次(d['修']) == 'day':
            出.append([int(d['位']), set(range(7)), False, '', None, 0])
    for d in 語.取欄(底, '字'):
        if d['原形'].lower() in ('except', 'excluding'):
            止 = min((int(x['位']) for x in 語.取欄(底, '動') if int(x['位']) > int(d['位'])), default=10 ** 9)
            出 = [[位, 天, 外 or int(d['位']) < 位 < 止, *餘] for 位, 天, 外, *餘 in 出]
    出.sort(key=lambda x: x[0])
    k = 1
    while k < len(出):
        前, 後 = (出[k - 1], 出[k])
        if (後[3] in ('to', 'through', 'until') or 文[前[5]:後[0]].strip() in ('to', 'through', 'until')) and 前[4] is not None and (後[4] is not None):
            前[1] = {(前[4] + i) % 7 for i in range((後[4] - 前[4]) % 7 + 1)}
            前[4] = None
            del 出[k]
        else:
            k += 1
    if any((x[3] in __import__('讀者寫行').字表()['那天前後'] and x[4] is not None for x in 出)):
        raise _不會('說的是那天以前、以後，不是那一天')
    return [tuple(x[:3]) for x in 出]

def _併(們: list) -> tuple:
    if any((天 is None for _, 天, 外 in 們 if not 外)):
        return ('其他', '那天') if len([1 for _, 天, _ in 們 if 天 is None or len(天) < 7]) == 1 else ('', '')
    窄 = [天 for _, 天, 外 in 們 if not 外 and len(天) < 7]
    if not 窄 and (not any((not 外 for *_, 外 in 們))):
        return ('', '')
    天 = set().union(*窄) if 窄 else set(range(7))
    外 = set().union(*(天 for _, 天, 外 in 們 if 外))
    return (_寫(天 - 外), '那天' if 窄 or 外 else '平常')

def _寫(天: set) -> str:
    return ','.join(map(str, sorted(天)))

class _這句的卡:

    def __init__(self, 底: list, 卡們=()):
        import 螺旋語 as 語
        from . import 跟前面
        self.底, self.卡 = (底, {int(d['數位'].split('@')[0]): d for d in 卡們 or 語.取欄(跟前面.全卡片([底]), '卡片')})

    def _近(self, 位) -> dict:
        return self.卡.get(位) or self.卡.get(max(self.卡, default=0), {})

    def 誰(self, 位=None) -> str:
        import 螺旋語 as 語
        from 基本.查 import 字的用處
        名 = self._近(位).get('誰', '')
        主 = {r['誰'] for r in 語.取欄(self.底, '角') if r['角色'] == '主'}
        代們 = {d['號']: d for d in 語.取欄(self.底, '代')}
        if not 名 and (not self.卡) and (len((獨 := [d['原字'] for d in 語.取欄(self.底, '詞') if d['號'] in 主])) == 1):
            名 = 獨[0]
        if 名 == '疑':
            線 = next((代們[h]['線索'] for h in 主 if h in 代們), '')
            名 = '他們' if 線 == '多' else '她' if '女' in 線 else '他' if '男' in 線 else ''
        每個字 = {d['號'] for d in 語.取欄(self.底, '用處') if d['哪種'] == '每一個'}
        各 = any((d['角色'] == '每' and d['誰'] in 每個字 for d in 語.取欄(self.底, '角'))) or any((d['怎麼跟'] == '其中' and d['跟'] in 代們 and ('每一個' in 字的用處(d['原字'].lower())) for d in 語.取欄(self.底, '數')))
        幾隻 = next((d['原字'] for d in 語.取欄(self.底, '詞') if d['號'] in 主 and d['單複'] == '多' and 名 and (名.lower() == d['原形'].lower())), '')
        名, 多 = (幾隻 or 名, '、' in 名 or 名 == '他們' or bool(幾隻))
        return '各 ' * (各 and 多) + 名

    def 做(self, 位=None) -> str:
        import 螺旋語 as 語
        做 = self._近(位).get('做什麼', '')
        if 做 == 'be':
            return next((d['原形'].lower() for r in 語.取欄(self.底, '角') if r['角色'] == '樣' for d in 語.取欄(self.底, '字') if d['號'] == r['誰']), 做)
        return 做

    def 物(self, 位) -> str:
        return self._近(位).get('東西', '')

def 讀(句: str, 底=None, 卡們=()) -> list:
    import 休息日
    import 先算再問
    import 接基本行
    import 拔問
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    from . import 分到兩處
    底, 文 = (底 or 接基本行.基本行(句), ' '.join(先算再問.句們(句)))
    天們, 卡 = (_天們(底, str(句)), _這句的卡(底, 卡們))
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        return _求(底, 天們, str(句), 卡)
    詞們 = 語.取欄(底, '詞')
    時間 = {d['號'] for d in 詞們 if d['型別'] == '時間' and d['原形'].lower() not in ('minute', 'hour')}
    數們 = [d for _, d in sorted(((int(d['位']), d) for d in 語.取欄(底, '數') if d['跟'] not in 時間 and re.fullmatch('\\d+(?:\\.\\d+)?\\*?', d['值']) and (d['原字'].lower() not in ('a', 'an'))))]
    週 = [d for d in 詞們 if d['型別'] == '時間' and d['原形'].lower() == 'week']
    誰, 外 = (卡.誰(min((int(d['位']) for d in 數們), default=None)), [x for x in 天們 if x[2]])
    寫 = lambda 多少, 哪, 物, 種, 做, 跟='', 數=None: 語.行('日量', 多少, 哪, 物, 卡.誰(int(數['位'])) if 數 else 誰, 種, 做, 跟, *((數['原字'], 數['位']) if 數 else ('', '')))
    休 = 休息日.說休息的位(文)
    歇 = [x for x in 天們 if x[1] and len(x[1]) < 7 and (not x[2]) and (0 <= 休 < x[0])] if 休 > max((int(d['位']) for d in 數們), default=0) else []
    if 歇 and any((x[1] and len(x[1]) == 7 and (x[0] < 休) for x in 天們)):
        天們 = [x for x in 天們 if x not in 歇] if 數們 else 歇
    else:
        歇 = []
    幾什麼 = lambda d: 連[1] if (連 := re.match('\\d+-([a-z]+) (?=[a-z])', 文[int(d['位']):])) else 卡.物(int(d['位']))
    剩位 = [int(d['位']) for d in 語.取欄(底, '用處') if d['哪種'] == '其餘']
    if 剩位 and (not any((x[1] is None for x in 天們))):
        if (別 := _剩的是別人的(底, 剩位[0])):
            return [語.行('不懂', 我, f'剩下的是 {別} 的，不是做的人自己的', '')]
        return _有一天是剩下的(文, 剩位, 天們, 數們, 寫, 幾什麼)
    if not 數們:
        if 天們 and all((x[1] and len(x[1]) < 7 and (not x[2]) for x in 天們)) and 休息日.說休息(文):
            return [寫('0', _寫(set().union(*(x[1] for x in 天們))), '', '那天', '')]
        if 天們 and all((x[1] and len(x[1]) < 7 and (not x[2]) for x in 天們)) and _只有這幾天(底):
            return [寫('0', _寫(set(range(7)) - set().union(*(x[1] for x in 天們))), '', '那天', '')]
        return []
    if not 天們:
        幾週 = {d['跟']: d['值'] for d in 語.取欄(底, '數')}
        if len(數們) == 1 and len(週) == 1 and (幾週.get(週[0]['號'], '1') == '1'):
            return [寫(數們[0]['值'], '', 卡.物(int(數們[0]['位'])), '整週', 卡.做(int(數們[0]['位'])), '', 數們[0])]
        有 = {d['號'] for d in 語.取欄(底, '類') if d['類'] in ('有', '是')}
        只有 = len(數們) == 1 and all((d['號'] in 有 for d in 語.取欄(底, '動')))
        return [寫(數們[0]['值'], '', 幾什麼(數們[0]), '全部' if 只有 else '別的', '', '', 數們[0])]
    if any((d['哪種'] == '指前面那個' for d in 語.取欄(底, '用處'))) and any((d['原形'].lower() == 'until' for d in 語.取欄(底, '字'))):
        return [語.行('不懂', 我, '做到沒有為止，那幾天是剩下的平分', '')]
    天號 = {d['號'] for d in 詞們 if d['型別'] == '時間' and d['原形'].lower() == 'day'}
    幾天 = [d['值'] for d in 語.取欄(底, '數') if d['跟'] in 天號 and d['值'].isdigit() and (int(d['值']) > 1) and (d['怎麼跟'] != '倍')]
    if 幾天:
        if len(幾天) != 1 or len(數們) != 1 or len(天們) != 1:
            return [語.行('不懂', 我, '那幾天一共多少，看不出來', '')]
        return [寫(數們[0]['值'], '', 卡.物(int(數們[0]['位'])), f'共{幾天[0]}天', 卡.做(int(數們[0]['位'])), '', 數們[0])]
    比 = {d['誰'] for d in 語.取欄(底, '角') if d['角色'] == '比'}
    if (any((d['哪種'] in ('又一份', '沒說幾個', '比多少') for d in 語.取欄(底, '用處'))) or any((d['級'] == '比較' for d in 語.取欄(底, '字')))) and (not any((d['怎麼跟'] == '倍' for d in 數們))):
        比位 = {int(d['位']) for d in 詞們 if d['號'] in 比}
        甲, 乙 = ([x for x in 天們 if x[0] not in 比位], [x for x in 天們 if x[0] in 比位])
        if len(數們) == len(甲) == len(乙) == 1 and 甲[0][1] and 乙[0][1] and (len(乙[0][1]) == 1):
            號 = '-' if any((d['原形'].lower() in ('fewer', 'less') for d in 語.取欄(底, '字'))) else '+'
            return [寫(號 + 數們[0]['值'], _寫(甲[0][1]), 卡.物(int(數們[0]['位'])), '那天', 卡.做(int(數們[0]['位'])), _寫(乙[0][1]), 數們[0])]
        return [語.行('不懂', 我, '那天多幾個還是一共幾個，不接', '')]
    界 = [0, *(int(d['位']) for d in 數們), 10 ** 9]
    格 = [[x for x in 天們 if 甲 <= x[0] < 乙] for 甲, 乙 in zip(界, 界[1:])]
    出 = []
    if 格[0] and all((x[1] and len(x[1]) < 7 and (not x[2]) for x in 格[0])) and 休息日.說休息(文[:界[1]]):
        出.append(寫('0', _寫(set().union(*(x[1] for x in 格[0]))), '', '那天', ''))
        格[0] = []
    if 格[0]:
        for i in range(1, len(格)):
            while 格[i] and 格[i][0][1] and (len(格[i][0][1]) == 7) and (not any((x[2] for x in 格[i]))):
                格[i].pop(0)
    用 = set()
    for k, d in enumerate(數們):
        選 = next((i for i in (k, k + 1) if 格[i] and i not in 用 and (i > 0 and (not 格[0]) and (i == k + 1) or 格[0])), None)
        旁 = 格[選] if 選 is not None else []
        用.add(選)
        哪, 種 = _併(旁)
        if k and 外 and (not 旁 or 哪 == _寫(set(range(7)))):
            哪, 種 = (_寫(set().union(*(x[1] for x in 外))), '那天')
        if not 哪 and k == len(數們) - 1 and any((int(w['位']) > int(d['位']) for w in 週)):
            種 = '整週'
        elif not 哪:
            return [語.行('不懂', 我, f"{d['原字']} 是哪一天的，沒說", '')]
        幾天 = [x for x in 旁 if len(x[1] or ()) == 1 and any((int(w['位']) == x[0] and w['單複'] == '單' and (w['型別'] == '時間') for w in 詞們))]
        說每 = any(('每一個' in 字的用處(w['原字'].lower()) for 欄 in ('數', '用處') for w in 語.取欄(底, 欄)))
        if len(幾天) > 1 and 分到兩處.說了平分(str(句)):
            return [語.行('不懂', 我, f"{d['原字']} 是那幾天一共，還是一天，沒說", '')]
        一共 = len(幾天) > 1 and len(數們) == 1 and (not any(('/' in d['值'] for d in 語.取欄(底, '數')))) and (not 說每 and any((v['時態'] == '過去' for v in 語.取欄(底, '動'))))
        倍 = d['怎麼跟'] == '倍'
        if 種 == '那天' and ',' in 哪 and (len(數們) == 1) and (not 外):
            合 = 一共 or any((x['角色'] == '共' for x in 語.取欄(底, '角')))
            種 = '不懂' if 合 and any((len(x[1]) == 7 for x in 天們 if x[1])) else f"共{len(哪.split(','))}天" if 合 else '每天' if any((x[1] and len(x[1]) == 7 for x in 天們)) else 種
            if 種 == '不懂':
                return [語.行('不懂', 我, '每天這麼多還是那幾天一共，看不出來', '')]
        出.append(寫(d['值'].rstrip('*') + ('*' if 倍 else ''), 哪, '' if 倍 else 卡.物(int(d['位'])), 種, 卡.做(int(d['位'])), '', d))
    if any((g and i not in 用 for i, g in enumerate(格))):
        return [語.行('不懂', 我, '有一天是哪個數的，沒對上', '')]
    if 歇:
        出.append(寫('0', _寫(set().union(*(x[1] for x in 歇))), '', '那天', ''))
    if 外 and len(數們) == 1:
        動們 = 語.取欄(底, '動')
        if len(動們) > 1 and (not 休息日.說休息(文)):
            return [語.行('不懂', 我, '除外的那幾天多少，沒說', '')]
        出.append(寫('0', _寫(set().union(*(x[1] for x in 外))), '', '那天' if len(動們) > 1 else '沒做', ''))
    return 出

def _剩的是別人的(底: list, 剩位: int) -> str:
    import 文法部件
    import 補空格
    import 螺旋語 as 語
    角, 詞, 代 = (語.取欄(底, '角'), {d['號']: d for d in 語.取欄(底, '詞')}, {d['號']: d for d in 語.取欄(底, '代')})
    主們 = {詞[r['誰']]['原字'].lower() for r in 角 if r['角色'] == '主' and r['誰'] in 詞}
    for r in 角:
        if r['角色'] == '屬' and r['號'] in 詞 and (int(詞[r['號']]['位']) > 剩位):
            if r['誰'] in 詞 and 詞[r['誰']]['型別'] == '人' and 詞[r['誰']]['原字'][:1].isupper() and (詞[r['誰']]['原字'].lower() not in 主們):
                return 詞[r['誰']]['原字']
            if r['誰'] in 代 and 主們:
                性 = {'男': 'm', '女': 'f'}.get((文法部件.字表()['人稱'].get(代[r['誰']]['原字'].lower()) or ['', ''])[1])
                if 性 and all((補空格.性別(w.title()) not in (None, 性) for w in 主們)):
                    return 代[r['誰']]['原字']
    return ''

def _有一天是剩下的(文: str, 剩位: list, 天們: list, 數們: list, 寫, 物) -> list:
    import 螺旋語 as 語
    前, 後 = ([d for d in 數們 if int(d['位']) < 剩位[0]], [d for d in 數們 if int(d['位']) > 剩位[0]])
    那天 = [x for x in 天們 if x[0] > 剩位[0]]
    if len(剩位) != 1 or len(後) > 1 or len(那天) != 1 or (not 那天[0][1]) or (len(那天[0][1]) != 1) or 那天[0][2]:
        return [語.行('不懂', 我, '有一天做的是剩下的，是哪一天、全部幾個看不出來', '')]
    段 = re.sub(',? and(?: (?:then |later )?[a-z]+)?$', '', re.sub(' the$', '', 文[:剩位[0]].rstrip(' ,')).rstrip(' ,'))
    出 = 讀(段 + '.') if 前 else []
    做 = next((語.拆(x)[1]['做'] for x in 出 if 語.種類(x) == '日量'), '')
    出 = [*出, 語.改(寫('剩', _寫(那天[0][1]), '', '那天', 做), 誰='')]
    return [*出, 語.改(寫(後[0]['值'], '', 物(後[0]), '全部', '', '', 後[0]), 誰='')] if 後 else 出

def _只有這幾天(底: list) -> bool:
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    字們 = [d['原形'].lower() for d in 語.取欄(底, '字')]
    日 = [r['依據'].lower() for r in 語.取欄(底, '角') if r['角色'] in ('時', '除外')]
    return bool(字們) and all(('只有' in 字的用處(w) for w in 字們)) and all((d['情形'] == '發生' for d in 語.取欄(底, '動'))) and all((x == 'on' for x in 日))

def 算到哪天(問: str) -> bool:
    return bool(re.search('(?i)\\b(?:by (?:the )?end of|up to|through)\\b', 問))

def _求(底: list, 天們: list, 文: str, 卡: _這句的卡) -> list:
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    詞們, 幾 = (語.取欄(底, '詞'), {d['跟']: d for d in 語.取欄(底, '數')})
    問們 = [k for k, d in 幾.items() if d['值'] == 'x' and d['原字'].lower() in ('how many', 'how much') and (d['怎麼跟'] in ('幾個', '省略'))]
    if len(問們) != 1:
        return []
    物 = 卡.物(int(幾[問們[0]]['位']))
    import 休息日
    from 基本.共用 import 表 as 共用表
    頭尾 = 共用表()['一段的頭尾']
    期 = [d for d in 詞們 if d['型別'] == '時間' and d['原形'].lower() not in ('day', 'weekday', 'weekend') and (休息日.第幾天(d['原形']) is None) and (d['號'] != 問們[0]) and (not (d['原形'].lower() in 頭尾 and any((r['號'] == d['號'] and r['角色'] == '屬' for r in 語.取欄(底, '角')))))]
    週 = [d for d in 期 if d['原形'].lower() == 'week' or any((x['號'] == d['號'] and x['修'].lower() == 'week' for x in 語.取欄(底, '修')))]
    if len(週) != len(期) or len(週) > 1 or any((x[2] for x in 天們)):
        return []
    誰 = 卡.誰(int(幾[問們[0]]['位']))
    比 = {d['誰'] for d in 語.取欄(底, '角') if d['角色'] == '比'}
    if 比:
        比位 = {int(d['位']) for d in 詞們 if d['號'] in 比}
        甲, 乙 = ([x for x in 天們 if x[0] not in 比位], [x for x in 天們 if x[0] in 比位])
        if 週 or len(甲) != 1 or len(乙) != 1 or (None in (甲[0][1], 乙[0][1])):
            return []
        return [語.行('求日量', '差', _寫(甲[0][1]), _寫(乙[0][1]), '1', 物, 誰, 卡.做(int(幾[問們[0]]['位'])))]
    if any((d['哪種'] in ('又一份', '比多少', '其餘') for d in 語.取欄(底, '用處'))):
        return []
    n = '1'
    if 天們 and any((天 is None or len(天) == 7 for _, 天, _ in 天們)):
        多久 = [幾[d['號']]['值'] for d in 詞們 if d['原形'].lower() == 'day' and d['號'] in 幾]
        if len(天們) > 1 or len(多久) != 1 or (not 多久[0].isdigit()) or int(多久[0]) % 7 or (多久[0] == '0'):
            return []
        n, 天們 = (str(int(多久[0]) // 7), [(0, set(range(7)), False)])
    if 週:
        d = 幾.get(週[0]['號'])
        n = d['值'] if d and d['值'].isdigit() else '1' if d is None or d['值'] == '1' or '每一個' in 字的用處(d['原字'].lower()) else ''
    if not n or (not 週 and (not 天們)):
        return []
    if not 週 and len(天們) == 1 and 天們[0][1] and (len(天們[0][1]) == 1) and 算到哪天(文):
        哪 = _寫(set(range(max(天們[0][1]) + 1)))
    else:
        哪 = _寫(休息日.扣掉休息(天們, 文))
    return [語.行('求日量', '共', 哪, '', n, 物, 誰, 卡.做(int(幾[問們[0]]['位'])))]

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    try:
        值, 怎 = _算(語.取欄(行們, '日量'), 語.取欄(行們, '求日量')[0])
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求日量', str(值), 怎, 我)]

def _每天多少(量們: list) -> dict:
    if len({d['物'] for d in 量們 if d['物']}) > 1 or len({d['誰'] for d in 量們 if d['誰']}) > 1:
        raise _不會('不只一個人，或不只一種東西')
    平 = [d for d in 量們 if d['種'] == '平常']
    if len(平) > 1:
        raise _不會('平常一天多少，說了兩次')
    說了 = {x for d in 量們 if d['種'] != '沒做' for x in d['哪幾天'].split(',')}
    量們 = [d for d in 量們 if d['種'] != '沒做' or (not 平 and (not set(d['哪幾天'].split(',')) & 說了))]
    說過 = {int(x) for d in 量們 if d['種'] == '那天' and d['哪幾天'] != '其他' for x in d['哪幾天'].split(',')}
    表 = {}
    for d in sorted(量們, key=lambda d: (d['種'] != '平常', d['多少'].endswith('*'))):
        if d['跟哪天']:
            continue
        天 = set(range(7)) - 說過 if d['哪幾天'] == '其他' else {int(x) for x in d['哪幾天'].split(',')}
        if d['多少'].endswith('*'):
            原 = set(表.values())
            if len(原) != 1:
                raise _不會('是哪一天的幾倍，看不出來')
            值 = 原.pop() * F(d['多少'][:-1])
        else:
            值 = F(d['多少'])
        for x in 天:
            if d['種'] != '平常' and x in 表 and (表[x] != 值) and (not 平):
                raise _不會('同一天說了兩個數')
            表[x] = 值
    for d in 量們:
        if d['跟哪天']:
            if int(d['跟哪天']) not in 表 or (any((int(x) in 表 for x in d['哪幾天'].split(','))) and (not 平)):
                raise _不會('跟哪一天比，那天多少沒說')
            for x in d['哪幾天'].split(','):
                表[int(x)] = 表[int(d['跟哪天'])] + F(d['多少'])
                if 表[int(x)] < 0:
                    raise _不會('比出來是負的')
    return 表

def _剩下那天(量們: list, 求: dict) -> tuple:
    全, 剩 = ([d for d in 量們 if d['種'] == '全部'], [d for d in 量們 if d['多少'] == '剩'])
    單 = {d['哪幾天']: d for d in 量們 if d['種'] == '那天' and d['多少'] != '剩' and (len(d['哪幾天']) == 1) and re.fullmatch('\\d+(?:\\.\\d+)?', d['多少']) and (not d['跟哪天'])}
    if len(剩) != 1 or 求['問'] != '共' or len(求['哪幾天']) != 1 or (len(量們) != len(全) + 1 + len(單)) or (剩[0]['哪幾天'] in 單) or (len({d['物'] for d in [*單.values(), 求] if d['物']}) > 1) or (len({d['誰'] for d in [*單.values(), 求] if d['誰']}) > 1):
        raise _不會('有一天做的是剩下的，別的對不上')
    if 求['做'] not in {d['做'] for d in [*剩, *單.values()] if d['做']} or len({d['做'] for d in [*剩, *單.values()] if d['做']}) > 1:
        raise _不會('問的不是那幾天做的那件事')
    if 求['哪幾天'] in 單:
        return (F(單[求['哪幾天']]['多少']), '那天說了')
    if 求['哪幾天'] != 剩[0]['哪幾天']:
        raise _不會('問的那天沒說')
    全 = [d for d in 全 if not 求['物'] or d['物'] == 求['物']]
    if len(全) != 1:
        raise _不會('題目沒說：一共幾個沒說，剩下的那天算不出來' if not 全 else '一共幾個說了兩次')
    值 = F(全[0]['多少']) - sum((F(d['多少']) for d in 單.values()))
    if 值 < 0:
        raise _不會('那幾天加起來比全部還多')
    return (值, ' − '.join([全[0]['多少'], *(d['多少'] for d in 單.values())]))

def _幾天一共(量們: list, 求: dict) -> tuple:
    單 = {d['哪幾天']: F(d['多少']) for d in 量們 if not d['多少'].endswith('*') and d['種'] == '那天' and (len(d['哪幾天']) == 1) and (not d['跟哪天'])}
    共 = [d for d in 量們 if d['種'].startswith('共') or (d['種'] == '那天' and len(d['哪幾天'].split(',')) > 1 and (set(d['哪幾天'].split(',')) >= set(單)) and (len(單) == len(d['哪幾天'].split(',')) - 1))]
    if not 共:
        return ()
    問 = 求['哪幾天'].split(',')
    if len(共) == len(量們) == 1 and 求['問'] == '共' and (求['幾週'] == '1') and (set(問) == set(共[0]['哪幾天'].split(','))):
        return (F(共[0]['多少']), '那幾天一共，題目說了')
    n = int(共[0]['種'][1:-1]) if 共[0]['種'].startswith('共') else len(共[0]['哪幾天'].split(','))
    在 = set(共[0]['哪幾天'].split(',')) if 共[0]['哪幾天'] else {*單, *問}
    if len(共) == 1 and 求['問'] == '共' and (求['幾週'] == '1') and (len(問) == 1) and (問[0] in 單) and (len(量們) == len(單) + 1):
        差額 = F(共[0]['多少']) - sum(單.values())
        if set(單) <= 在 and len(單) <= n and (差額 >= 0) and (len(單) < n or 差額 == 0):
            return (單[問[0]], '那天多少，題目說了')
    if len(共) != 1 or 求['問'] != '共' or len(量們) != len(單) + 1 or (len(問) != 1) or (問[0] in 單) or (在 != {*單, *問}) or (n != len(單) + 1):
        raise _不會('題目沒說：幾天一共多少說了，剩下的不是剛好一天' if 共[0]['種'].startswith('共') else '幾天一共多少說了，剩下的不是剛好一天')
    值 = F(共[0]['多少']) - sum(單.values())
    if 值 < 0:
        raise _不會('幾天一共的比裡面的還少')
    return (值, ' − '.join([共[0]['多少'], *map(str, 單.values())]))

def _認人(量們: list, 求: dict) -> tuple:
    import 補空格
    說過, 前, 出, 拆的 = ([], '', [], [])

    def 認(誰: str, 問: bool=False) -> str:
        們 = sorted({x for g in 說過 for x in g})
        群 = [g for g in 說過 if len(g) > 1]
        if 誰 == '他們':
            if not 問 and '、' in 前 or len(們) < 2:
                return 前
            if 群 and any((set(g) != set(們) for g in 群)):
                raise _不會('they 是哪幾個人，看不出來')
            return '、'.join(們)
        if 誰 in ('他', '她'):
            像 = [x for x in 們 if not 補空格.不會是他(x, 'he' if 誰 == '他' else 'she')]
            if 前 in 像 and (not 問 or len(像) == 1):
                return 前
            if 們 and len(像) != 1:
                raise _不會('題目沒說：he、she 是哪一個')
            return 像[0] if 像 else ''
        return '、'.join(sorted(誰.split('、'))) if 誰 else '' if 問 else 前
    for d in 量們:
        if d['種'] in ('全部', '別的') or (not d['誰'] and (not 前)):
            出.append(d)
            continue
        前 = 認(d['誰'].removeprefix('各 '))
        各 = d['誰'].startswith('各 ')
        說過.append(前.split('、')) if 前 else None
        拆的 += (拆 := ([{**d, '誰': x} for x in 前.split('、')] if 各 and '、' in 前 else []))
        出 += 拆 or [{**d, '誰': '各 ' * 各 + 前}]
    問誰 = 認(求['誰'].removeprefix('各 '), True)
    if any((甲['誰'] == 乙['誰'] and 甲['做'] == 乙['做'] and (甲['物'] == 乙['物']) and (甲['哪幾天'] == 乙['哪幾天']) and (甲['種'] == 乙['種'] == '那天') and (甲['多少'] != 乙['多少']) for 甲 in 拆的 for 乙 in 出)):
        raise _不會('題目沒說：每個人都一樣多，又說有一個人不一樣')
    if 問誰 and (not 求['誰'].startswith('各 ')) and any((d['誰'] == '各 ' + 問誰 for d in 出)):
        raise _不會('題目沒說：每個人多少說了，一共幾個人沒說')
    return (出, 問誰, 求['誰'].startswith('各 '))

def _算(量們: list, 求: dict) -> tuple:
    量們, 誰, 各 = _認人(量們, 求)
    人們, 問天 = (誰.split('、'), {x for k in ('哪幾天', '跟哪幾天') for x in 求[k].split(',') if 求[k]})
    天 = lambda d: set(d['哪幾天'].split(',')) if d['哪幾天'] and d['哪幾天'] != '其他' else set('0123456')
    無關 = lambda d, x: '、' in d['誰'] and d['誰'] != x and (not 天(d) & 問天)
    if len(人們) == 1:
        if 各:
            raise _不會('每個人各多少，只有一個人')
        return _算一個([d for d in 量們 if not 無關(d, 誰)], {**求, '誰': 誰})
    同群 = [d for d in 量們 if d['誰'] == 誰 and 天(d) & 問天]
    if 同群 and (not 各):
        if any((d['誰'] in 人們 and 天(d) & 問天 - set().union(*map(天, 同群)) for d in 量們)):
            raise _不會('有一天是一共，有一天是一個人的')
        return _算一個([d for d in 量們 if d['誰'] not in 人們], {**求, '誰': 誰})
    值們 = [_算一個([d for d in 量們 if not 無關(d, x)], {**求, '誰': x}) for x in 人們]
    if 各:
        if len({v for v, _ in 值們}) != 1:
            raise _不會('每個人不一樣多')
        return 值們[0]
    if 求['問'] != '共':
        raise _不會('幾個人的差，不接')
    return (sum((v for v, _ in 值們)), ' + '.join((str(v) for v, _ in 值們)))

def _算一個(量們: list, 求: dict) -> tuple:
    if any((d['多少'] == '剩' for d in 量們)):
        return _剩下那天(量們, 求)
    量們 = [d for d in 量們 if d['種'] not in ('全部', '別的')]
    if 求['物'] and any((d['物'] == 求['物'] for d in 量們)):
        量們 = [d for d in 量們 if d['物'] in ('', 求['物'])]
    只問 = any((求[k] and len(求[k].split(',')) < 7 for k in ('哪幾天', '跟哪幾天')))
    if len({(d['哪幾天'], d['種']) for d in 量們}) < (1 if 只問 else 2) or not any((d['種'] != '整週' for d in 量們)):
        raise _不會('每天都一樣多，不歸這裡')
    合們 = [d for d in 量們 if '、' in d['誰'] and d['誰'] != 求['誰'] and (求['誰'] in d['誰'].split('、'))]
    if 求['誰'] and (not 合們) and any((d['誰'] == 求['誰'] for d in 量們)):
        量們 = [d for d in 量們 if d['誰'] == 求['誰'] or (not d['誰'] and d['多少'] == '0')]
    if 求['誰'] and any((d['誰'] for d in 量們)) and all((求['誰'] not in (d['誰'], *d['誰'].split('、')) for d in 量們)):
        raise _不會('問的那個人，做了幾個沒說')
    if 求['做'] in {d['做'] for d in 量們}:
        from .動作 import 會做出東西
        同做 = lambda 做: 做 in (求['做'], '') or (會做出東西(做) and 會做出東西(求['做']))
        量們 = [d for d in 量們 if 同做(d['做']) or (求['物'] and (not d['物']) and d['多少'].endswith('*'))]
    物們 = {d['物'] for d in 量們 if d['物']}
    if 求['做'] not in {d['做'] for d in 量們 if d['做']}:
        raise _不會('問的不是每天做的那件事')
    if 求['物'] and 求['物'] not in 物們:
        raise _不會('問的東西沒說過')
    if (合們 := [d for d in 量們 if d in 合們]):
        問的天 = set(求['哪幾天'].split(','))
        別們 = [d for d in 量們 if d['誰'] in 合們[0]['誰'].split('、') and (d['種'] != '那天' or d['哪幾天'] == '其他' or set(d['哪幾天'].split(',')) & 問的天)]
        自己 = [d for d in 別們 if d['誰'] == 求['誰'] and d['種'] == '那天' and (d['哪幾天'] == 求['哪幾天']) and d['多少'].isdigit()]
        別們 = [d for d in 別們 if d not in 自己]
        同 = [d for d in 別們 if d['誰'] != 求['誰'] and d['誰'] in 合們[0]['誰'].split('、') and (d['哪幾天'] == 合們[0]['哪幾天'] == 求['哪幾天'])]
        if len(合們) != 1 or len({d['誰'] for d in 同}) != len(同) or len(同) != 合們[0]['誰'].count('、') or (len(別們) != len(同)):
            raise _不會('題目沒說：幾個人一共的，一個人多少沒說')
        值 = F(合們[0]['多少']) - sum((F(d['多少']) for d in 同))
        if 值 < 0 or any((F(d['多少']) != 值 for d in 自己)):
            raise _不會('題目沒說：幾個人一共的，跟一個一個的加起來對不起來')
        return (值, ' − '.join([合們[0]['多少'], *(d['多少'] for d in 同)]))
    週們, 量們 = ([d for d in 量們 if d['種'] == '整週'], [d for d in 量們 if d['種'] != '整週'])
    問天 = {x for k in ('哪幾天', '跟哪幾天') for x in 求[k].split(',') if 求[k]}
    if 週們 or len(問天) < 7:
        量們 = [d for d in 量們 if d['種'] != '沒做']
    if (剩 := _幾天一共(量們, 求)):
        return 剩
    表 = _每天多少([{**d, '種': '那天'} if d['種'] == '每天' else d for d in 量們])
    if 週們:
        缺 = set(range(7)) - set(表)
        if len(週們) != 1 or len(缺) != 1 or F(週們[0]['多少']) < sum(表.values()):
            raise _不會('整週說了，不知道的不只一天' if len(缺) != 1 else '整週說的跟一天一天的合不起來')
        表[缺.pop()] = F(週們[0]['多少']) - sum(表.values())
    要 = [{int(x) for x in 求[k].split(',')} for k in ('哪幾天', '跟哪幾天') if 求[k]]
    if not 週們 and (len(問天) == 7 or (求['問'] == '共' and len(問天) >= 2 and (len(量們) >= 1))) and all((d['種'] == '那天' and d['哪幾天'] != '其他' for d in 量們)):
        表 = {**dict.fromkeys(range(7), F(0)), **表}
    if any((x not in 表 for 天 in 要 for x in 天)):
        raise _不會('有一天多少，沒說')
    if 求['問'] == '差':
        甲, 乙 = (sum((表[x] for x in 天)) for 天 in 要)
        if 甲 < 乙:
            raise _不會('問多幾個，算出來是少')
        return (甲 - 乙, f'{甲} − {乙}')
    n = int(求['幾週'])
    同 = {}
    for x in sorted(要[0]):
        同[表[x]] = 同.get(表[x], 0) + 1
    式 = ' + '.join((f'{k}×{v}' for v, k in 同.items()))
    return (sum((表[x] for x in 要[0])) * n, 式 if n == 1 else f'({式})×{n}')

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))

def 會(題: str) -> bool:
    import 題文正規
    import 螺旋語 as 語
    行們 = [x for 句 in 題文正規.切句(題) for x in 讀(句)]
    return bool(語.取(行們, '日量') and 語.取(行們, '求日量') and 語.取欄(補(行們), '補好'))

def 有除外(題: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    return any((d['角色'] == '除外' and any((w['號'] == d['號'] and w['型別'] == '時間' for w in 語.取欄(底, '詞'))) for 句 in 題文正規.切句(題) for 底 in [接基本行.基本行(句)] for d in 語.取欄(底, '角')))
