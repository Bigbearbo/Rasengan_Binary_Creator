# -*- coding: utf-8 -*-
import re
import 拆兩句
import 接基本行
import 文法部件
import 螺旋語 as 語
import 詞形
from 基本.查 import 字的用處, 用處的字
from 看表 import 那裡

def _每的位(行們: list, 句: str) -> tuple | None:
    每 = [d for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個' and d['位']]
    動們 = [v for v in 語.取欄(行們, '動') if v['位']]
    if len(每) != 1 or len(動們) != 1 or 動們[0]['情形'] != '發生' or (int(每[0]['位']) < int(動們[0]['位'])):
        return None
    起 = int(每[0]['位'])
    止 = 起 + len(每[0]['原字'])
    誰 = next((d for d in 語.取欄(行們, '詞') if d['位'] and int(d['位']) == 止 + 1), None)
    號們 = {每[0]['號'], *([誰['號']] if 誰 else [])}
    對著 = [r for r in 語.取欄(行們, '角') if r['誰'] in 號們 and r['號'] == 動們[0]['號']]
    離開 = any((m['號'] == 動們[0]['號'] and m['位'] and (int(m['位']) + len(m['修']) + 1 == 起) for m in 語.取欄(行們, '修')))
    if not (離開 or any((r['角色'] in ('從', '到') for r in 對著))) or (誰 and (誰['型別'] in ('時間', '度量') or 誰['單複'] != '單')):
        return None
    return (起, 止 + 1 + len(誰['原字']) if 誰 else 止, 誰['原形'].lower() if 誰 else '')

def 哪一類(名: str) -> str:
    字們 = [w for w in 名.partition(' of ')[0].split() if not re.fullmatch('[A-Z]|\\d+', w)]
    return 詞形.單(字們[-1].lower()) if 字們 else ''

def _講過的(帳) -> tuple:
    成員, 群們 = ({}, [])
    for f in 帳.事實:
        if 'x' in map(str, f) or f[0] not in ('量', '尺寸') or (f[3] not in 帳.提過 and f[0] == '尺寸'):
            continue
        主 = 帳.填.get(f[3], f[3])
        if 主 in 帳.提過 and 主 != 那裡 and (not 帳.提過[主].多):
            成員.setdefault(主, f[1])
        if f[0] == '量' and f[4] in 帳.提過 and re.fullmatch('\\d+', str(f[5])) and (int(f[5]) > 1):
            群們.append((帳.提過[f[4]].字, int(f[5])))
    return (list(成員), 群們)

def _是這種(號: str, 種: str, 帳) -> bool:
    return 哪一類(帳.提過[號].字) == 種 or (帳.提過[號].類 == '人' and '人' in 文法部件.型別(種))

def _每個裡的幾成(行們: list, 句: str) -> tuple | None:
    每 = [d for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個' and d['位']]
    成 = {d['跟'] for d in 語.取欄(行們, '數') if d['怎麼跟'] == '其中' and d['乘'] and ('/' in d['值'])}
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位']}
    處 = [r for r in 語.取欄(行們, '角') if r['號'] in 成 and r['角色'] == '處' and (r['誰'] in 詞)]
    if len(每) != 1 or len(成) != 1 or len(處) != 1 or ((裡 := 詞[處[0]['誰']])['單複'] != '單') or (int(裡['位']) != (起 := int(每[0]['位'])) + len(每[0]['原字']) + 1):
        return None
    return (起, int(裡['位']) + len(裡['原字']), 裡['原形'].lower())

def _那種的(成員: list, 種: str, 帳) -> list:
    return [h for h in 成員 if not 種 or _是這種(h, 種, 帳)]

def 幾成(句: str, 帳) -> list:
    if 'x' in 句.split() or not 用處的字('每一個') & {*句.split()} or (not (位 := _每個裡的幾成(接基本行.基本行(句), 句))):
        return []
    起, 止, 種 = 位
    成員, 群們 = _講過的(帳)
    成員, 幾 = (_那種的(成員, 種, 帳), {n for 名, n in 群們 if 哪一類(名) == 種})
    if len(成員) > 1 and (not 幾 - {len(成員)}):
        叫 = lambda h: 帳.提過[h].字 if 帳.提過[h].字[:1].isupper() else f'the {帳.提過[h].字}'
        return 拆兩句.寫(句, *([(0, 起), 叫(h), (止, len(句))] for h in 成員))
    return []

def 拆(句: str, 帳) -> list:
    if 'x' in 句.split() or not any(('每一個' in 字的用處(w.lower()) for w in 句.rstrip('.').split())):
        return []
    if not (位 := _每的位(接基本行.基本行(句), 句)):
        return []
    起, 止, 種 = 位
    成員, 群們 = _講過的(帳)
    成員 = [h for h in 成員 if not 種 or _是這種(h, 種, 帳)]
    if len(成員) > 1 and (len({帳.提過[h].類 for h in 成員}) > 1 or (帳.提過[成員[0]].類 != '人' and len({哪一類(帳.提過[h].字) for h in 成員}) > 1)):
        return []
    if len(成員) > 1:
        這種 = {幾 for 名, 幾 in 群們 if any((_是這種(h, 哪一類(名), 帳) for h in 成員))}
        if 這種 - {len(成員)}:
            return []
        叫 = lambda h: 帳.提過[h].字 if 帳.提過[h].字[:1].isupper() else f'the {帳.提過[h].字}'
        return 拆兩句.寫(句, *([(0, 起), 叫(h), (止, len(句))] for h in 成員))
    種們 = {哪一類(名) for 名, _ in 群們 if not 帳.事實 or any((f[0] == '率' and f[4] in 帳.提過 and (哪一類(帳.提過[f[4]].字) == 哪一類(名)) for f in 帳.事實))}
    if not 種 and (not 成員) and (len(種們) == 1):
        return 拆兩句.寫(句, [(0, 止), f' {種們.pop()}', (止, len(句))])
    return []

def 那幾個(句: str, 帳) -> list:
    行們 = 接基本行.基本行(句) if 'x' in 句.split() else []
    前面的 = {d['號']: d for d in 語.取欄(行們, '提到') if d['怎麼'] == '前面的' and d['位']}
    候 = [d for d in 語.取欄(行們, '詞') if d['號'] in 前面的 and d['單複'] == '多' and d['位'] and (d['型別'] not in ('人', '一群人', '時間', '度量'))]
    if len(候) != 1 or any((r['誰'] == 候[0]['號'] and r['角色'] == '受' for r in 語.取欄(行們, '角'))):
        return []
    詞, 起 = (候[0], int(前面的[候[0]['號']]['位']))
    成員, 群們 = _講過的(帳)
    種 = 詞['原形'].lower()
    成員 = [h for h in 成員 if 帳.提過[h].類 != '地方' and 哪一類(帳.提過[h].字) == 種 and (帳.提過[h].字.lower() != 種)]
    幾 = [d['值'] for d in 語.取欄(行們, '數') if d['跟'] == 詞['號']] + [str(n) for 名, n in 群們 if 哪一類(名) == 種]
    if any((f[0] == '量' and (那 := 帳.提過.get(帳.填.get(f[3], f[3]))) and 那.多 and (哪一類(那.字) == 種) for f in 帳.事實)):
        return []
    止 = int(詞['位']) + len(詞['原字'])
    if not 起 or len(成員) < 2 or {*幾} - {str(len(成員))} or (起 >= int(詞['位'])) or any((帳.提過[h].字.lower() in 句.lower() for h in 成員)):
        return []
    叫 = [帳.提過[h].字 if 帳.提過[h].字[:1].isupper() else f'the {帳.提過[h].字}' for h in 成員]
    介 = 句[:起].split()[-1] + ' '
    新 = 拆兩句.寫(句, [(0, 起), ', '.join([叫[0], *(介 + w for w in 叫[1:-1])]) + ' and ' + 介 + 叫[-1], (止, len(句))])
    return [(段, [('值', d['值'], int(d['位'])) for d in 語.取欄(行們, '數') if d['跟'] == 詞['號']]) for 段, _ in 新]

def 兩個地方(句: str) -> list:
    行們 = 接基本行.基本行(句) if 'x' in 句.split() and ' and the ' in 句 else []
    詞們 = sorted((d for d in 語.取欄(行們, '詞') if d['位']), key=lambda d: int(d['位']))
    有角 = {r['誰'] for r in 語.取欄(行們, '角')}
    for 甲, 乙 in zip(詞們, 詞們[1:]):
        止 = int(甲['位']) + len(甲['原字'])
        冠 = next((int(d['位']) for d in 語.取欄(行們, '提到') if d['號'] == 甲['號'] and d['怎麼'] == '前面的' and d['位']), 0)
        if 乙['號'] in 有角 or 甲['號'] not in 有角 or (not 冠) or (not 句[止:].startswith(' and the ')) or (甲['型別'] not in ('容器', '地方', '東西')) or (乙['原形'] != 甲['原形']):
            continue
        return 拆兩句.寫(句, [(0, 止 + 5), 句[:冠].split()[-1] + ' ', (止 + 5, len(句))])
    return []
