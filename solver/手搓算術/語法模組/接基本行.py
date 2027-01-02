# -*- coding: utf-8 -*-
from __future__ import annotations
import contextlib
import functools
import importlib
import json
import os
import re
from collections import namedtuple
from pathlib import Path
import 詞形
import 螺旋語 as 語
from 讀者寫行 import 字表 as _字表

@functools.lru_cache(maxsize=1)
def 登記() -> dict:
    return json.loads(Path(__file__).with_name('部件登記.json').read_text(encoding='utf-8'))
_退回 = [False]

def 退回了() -> bool:
    return _退回[0]

@contextlib.contextmanager
def 只用本來開的():
    _退回[0] = True
    try:
        yield
    finally:
        _退回[0] = False

def 新開的() -> list:
    d = 登記()
    return [k for k, v in {**d['部件'], '提到': d['提到'], '中文': d['中文']}.items() if 開(k) and (not v.get('本來開的'))]

def 開(名: str) -> bool:
    部, 寫 = (登記()['部件'], {x for x in re.split('[,、\\s]+', os.environ.get('吃基本行', '')) if x})
    if (外 := (寫 - {*部, '提到', '中文', '全部', '沒有'})):
        raise ValueError(f"部件登記.json 沒有這個部件：{'、'.join(sorted(外))}")
    項 = (部 | {k: 登記()[k] for k in ('提到', '中文')})[名]
    if _退回[0]:
        return bool(項.get('本來開的'))
    return bool(寫 & {名, '全部'}) if 寫 else 項['預設']

@functools.lru_cache(maxsize=1)
def _有中文讀者() -> bool:
    import importlib.util
    return importlib.util.find_spec('基本') is not None and importlib.util.find_spec('基本.中文') is not None

def 是中文(句: str) -> bool:
    return bool(re.search('[一-鿿]', 句)) and _有中文讀者()

def 只說一個(d: dict) -> bool:
    from 基本.查 import 數是
    return 數是(d, '一個')

def 照基本行(句: str) -> bool:
    return 是中文(句) or 開('提到')

@functools.lru_cache(maxsize=64)
def 基本行(句: str) -> tuple:
    if 是中文(句):
        from 基本.中文 import 讀 as 中文
        return tuple(中文.基本(句))
    import 基本
    行們 = tuple(基本.讀(句))
    if 'another' not in 句.lower().split():
        return 行們
    候選 = {d['號'] for d in 語.取欄(行們, '詞') if d['單複'] == '單'}
    候選 &= {d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '受' and d['依據'] == '受詞'}
    候選 -= {d['跟'] for d in 語.取欄(行們, '數')}
    補 = [d for d in 語.取欄(行們, '提到') if d['號'] in 候選 and d['怎麼'] == '另外' and (d['憑'].lower() == 'another')]
    if not 補:
        return 行們
    位們 = {d['位'] for d in 補}
    留 = [s for s in 行們 if not (s.startswith(('修｜', '用處｜')) and s.split('｜')[-2] in 位們)]
    return tuple(留 + [語.行('數', '1', d['憑'], d['位'], d['號'], '幾個', '認數') for d in 補])

def 挑成(句: str, 位: int, 字: str) -> str:
    from 基本 import 多義的
    if not re.search('[A-Za-z]', 字) or ('時間' not in (們 := 多義的.候選(字)) and (not {'人', '地方'} <= {*們})):
        return ''
    return next((d['型別'] for d in 語.取欄(基本行(句), '詞') if d['位'] == str(位)), '')

def 叫名字的人(句: str, 位: int, 字: str) -> bool:
    return any((d['型別'] == '人' and d['原字'] == d['原形'] == 字 and (d['位'] == str(位)) for d in 語.取欄(基本行(句), '詞')))

def 中文題(題: str) -> bool:
    return 是中文(題) and 開('中文')

def _只說到了哪裡(段: str) -> bool:
    基 = 基本行(段)
    動 = {d['號'] for d in 語.取欄(基, '動')}
    return bool(動) and (not 語.取欄(基, '數')) and ({d['類'] for d in 語.取欄(基, '類')} == {'移動'}) and (not any((r['號'] in 動 and r['角色'] == '主' and (r['誰'] != '空') for r in 語.取欄(基, '角'))))

def _不會是它做的(段: str, 誰: str) -> bool:
    if any((r['角色'] == '處' and r['依據'] == '語序' for r in 語.取欄(基本行(段), '角'))):
        return True
    if any((r['角色'] == '從' for r in 語.取欄(基本行(段), '角'))):
        return True
    類 = lambda 句: [d['類'] for d in 語.取欄(基本行(句), '類')]
    if '拿到' in 類(段) and 類(段) != 類(誰 + 段):
        return True
    疑 = lambda 句: {d['為什麼'] for d in 語.取欄(基本行(句), '疑')}
    return '被' in 段 or bool(疑(誰 + 段) - 疑(段))

def _寫出主角(段: str, 記) -> tuple:
    from 概念 import 說到誰
    if (餘 := 說到誰.說其餘(基本行(段))):
        段 = 段[:餘[0]] + '把其餘的' + 段[餘[1]:]
    if (片 := (not 記.問多長 and 說到誰.切成幾片(基本行(段), 段))):
        記.換掉.append((段, 片))
        段 = 片
    這 = 說到誰.看一段(基本行(段))
    for 看 in 記.放回們(段[-1] == '？'):
        上, 原段, 次 = ((), (段, 這), 0)
        while (換 := 看(這)) and 換 != 上:
            補主角 = 換[:2] == (0, 0) and (not 換[2].startswith(tuple(說到誰.表們()['介詞']['受'].split())))
            if 補主角 and 換[2] and any((d['原字'] == 換[2] for d in 語.取欄(基本行(段), '詞'))):
                break
            if 補主角 and (not 記.在說人) and any((d['型別'] == '地方' and d['原字'] == 換[2] for d in 語.取欄(基本行(換[2] + 段), '詞'))) and _不會是它做的(段, 換[2]) and (not _不會是它做的(段, 換[2] + 說到誰.那裡面())):
                換 = (0, 0, 換[2] + 說到誰.那裡面())
            if 補主角 and 換[2] == 記.現在 and 記.那裡 and (not 這.只說有) and (換[2] != 記.那群):
                動類 = lambda 句: [d['類'] for d in 語.取欄(基本行(句), '類')]
                if 動類(段) not in (['移動'], ['拿到'], ['放']) or _不會是它做的(段, 記.那裡) or (not any((r['角色'] in ('從', '到', '處') for r in 語.取欄(基本行(記.那裡 + 段), '角')))):
                    break
                換 = (0, 0, 記.那裡)
            if 補主角 and (not 記.在說人) and (換[2] not in 記.動手過) and (換[2] != 記.那群) and _不會是它做的(段, 換[2]):
                break
            if 這.代 and 換[1] > 換[0] == 這.代[1]:
                記.代指[這.代[0]] = 換[2]
            if 換[:2] in (這.幾人[:2], 這.幾天[:2], 這.說一般的[:2]):
                尾 = 段[換[1]:換[1] + 1] if 換[:2] == 這.說一般的[:2] else ''
                記.換掉.append((段[換[0]:換[1]] + 尾, 換[2] + 尾))
            段, 上 = (段[:換[0]] + 換[2] + 段[換[1]:], 換)
            這, 次 = (說到誰.看一段(基本行(段)), 次 + 1)
            if 次 > 3:
                段, 這 = 原段
                break
    if 這.缺 and 記.現在 and (not 記.在說人) and (not any((語.種類(x) in ('沒讀', '疑', '群') for x in 基本行(段)))):
        這 = 這._replace(完整=True)
    if 這.東西 and 段[slice(*這.東西)] != 記.量:
        記.東西, 記.量 = (段[slice(*這.東西)], 這.量)
    return (段, 這)

def _接回放進(段們: list) -> list:
    from 概念 import 說到誰
    出 = []
    for 段 in 段們:
        if 出 and (行 := 基本行(段 + '。')) and any((d['類'] == '放' for d in 語.取欄(行, '類'))) and (len(語.取欄(行, '動')) == 1) and (not any((r['角色'] == '受' or (r['角色'] == '主' and r['誰'] != '空') for r in 語.取欄(行, '角')))) and (not 語.取欄(行, '數')) and ({d['類'] for d in 語.取欄(基本行(出[-1] + '。'), '類')} & {'用錢換進來', '做出', '拿到'}):
            出[-1] += 段
        elif 出 and (人份 := 說到誰.每人幾個(基本行(段 + '。'), 段)) and 說到誰.給幾個人(基本行(出[-1] + '。')):
            出[-1] += 人份
        else:
            出.append(段)
    return 出

def _如果是真的(句: str) -> str:
    表 = _字表()
    頭 = next((w for w in 表['如果'] if 句.startswith(w)), '')
    if not 頭 or 句[-1] != '？' or '，' not in 句 or any((w in 句 for w in 表['真的在假設'])):
        return 句
    return 句[len(頭):].lstrip('，')

def _先後切(段: str) -> list:
    from 概念 import 升降, 說到誰
    基 = 基本行(段 + '。')
    動, 角 = ({d['號']: int(d['位']) for d in 語.取欄(基, '動') if d['位']}, 語.取欄(基, '角'))
    有數 = {n['跟'] for n in 語.取欄(基, '數')}
    for d in 語.取欄(基, '連'):
        前, 後 = (動.get(d['號']), 動.get(d['對誰'], len(段)))
        起 = 段.find(d['原字'], 前 + 1) if d['怎麼連'] == '早於' and d['原字'] and (前 is not None) else -1
        if 0 < 起 < 後 and (any((r['號'] == d['號'] and (r['角色'] in ('受', '主', '變成', '量') or r['寫的'] == '變成幾份') and (r['誰'] in 有數) for r in 角)) or 升降.幾倍(段[前:起].strip()) or 說到誰.裝到底(基本行(段[:起].strip() + '。'))) and 段[起 + len(d['原字']):].strip():
            return [段[:起].strip(), *_先後切(段[起 + len(d['原字']):].strip())]
    from 概念 import 中文分份
    return 中文分份.黏在一起的(段, lambda x: 基本行(x + '。'))

def _各有價錢(段: str, 行們) -> list:
    動, 角 = (語.取欄(行們, '動'), 語.取欄(行們, '角'))
    受 = [r['誰'] for r in 角 if r['角色'] == '受']
    價 = {r['號'] for r in 角 if r['角色'] == '價'}
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    if len(動) != 1 or len(受) < 2 or {*受} != 價 or any((語.種類(x) in ('疑', '沒讀') for x in 行們)):
        return []
    格 = []
    for h in 受:
        數 = [int(n['位']) for n in 語.取欄(行們, '數') if n['跟'] == h]
        if not 數 or h not in 詞:
            return []
        裡 = [詞[r['誰']] for r in 角 if r['號'] == h and r['角色'] == '內' and (r['誰'] in 詞)]
        格.append((min(數), max((int(d['位']) + len(d['原字']) for d in [詞[h], *裡]))))
    格.sort()
    return [段[:格[0][0]] + 段[甲:乙] + 段[格[-1][1]:] for 甲, 乙 in 格]

def _一個對一個(段: str) -> list:
    行們 = 基本行(段 + '。')
    if (買們 := _各有價錢(段, 行們)):
        return 買們
    if not 語.取欄(行們, '並列'):
        return [段]
    from 概念 import 照順序配
    return 照順序配.配中文(段, 行們) or [段]

def _照逗號切(句: str, 記) -> list:
    import copy
    from 概念 import 說到誰
    句 = _如果是真的(句)
    from 概念 import 中文分份
    原段 = _接回放進(句[:-1].split('，'))
    if 句[-1] == '？':
        有, 後 = 中文分份.這些可以(原段[-1], 基本行(原段[-1] + '？'), [*記.說過的行, *(基本行(x + '。') for x in 原段[:-1])], 記.問幾份, 基本行)
        記.換掉 += [(原段[-1][:-len(後)], '')] if (not 有 or 記.問幾份) and 原段[-1].endswith(後) and (原段[-1] != 後) else []
        原段 = [*原段[:-1], *([有] if 有 else []), 後]
    記.說過的行 += [基本行(x + '。') for x in 原段[:-1] or 原段]
    段們, 出, 試 = (中文分份.補全們([z for w in 原段 for x in 說到誰.付了多少去買(w, 基本行(w + '。'), 記) for y in _先後切(x) for z in _一個對一個(y)], 基本行, 記.問的份, 記.分好的份, 記.問幾份), [], copy.deepcopy(記))
    記.換掉 += 中文分份.一份寫成每份(原段, 段們, 記.問的份 or 記.問幾份)
    份好了 = [記.份好了 or bool(記.問的份 or 記.分好的份), *(說到誰.每幾個一份(基本行(x + '。')) for x in 段們)]
    到底 = [x for i, x in enumerate(段們) if any(份好了[:i + 1]) and 說到誰.裝到底(基本行(x + '。'))]
    記.換掉 += [(x, '') for x in 到底 if 語.取欄(基本行(x + '。'), '數')]
    段們 = [x for x in 段們 if x not in 到底] or 段們[-1:]
    試.份好了, 試.換掉 = (any(份好了), [*記.換掉])
    記.份好了 = 試.份好了

    def 看(甲, 乙):
        段 = '，'.join(段們[甲:乙 + 1])
        if 乙 < len(段們) - 1:
            短 = re.sub('(?<=.)(?:之後|以後|後)$', '', 段)
            if 短 != 段 and _只說到了哪裡(短 + '。'):
                return None
            if 甲 == 乙 and _只說到了哪裡(段 + '。') and ({d['原形'] for d in 語.取欄(基本行(段 + '。'), '動')} <= {'到', '來到', '到達', '抵達'}):
                return None
            段 = 短
        新 = copy.deepcopy(試)
        段, 這 = _寫出主角(段 + (句[-1] if 乙 == len(段們) - 1 else '。'), 新)
        return (段, 這, 新)
    i = 0
    while i < len(段們):
        for j in range(i, len(段們)):
            if (果 := 看(i, j)) is None:
                break
            段, 這, 新 = 果
            if len(段們) == 1 or 這.完整 or (not 新.有人 and (這.缺 and 這.只說有 or 說到誰.說分法(基本行(段)))) or 這.只缺主 or (這.裡面的 and 這.裡面的[1] and i):
                新.說(這)
                試 = 新
                出.append(段)
                break
        else:
            句, 這 = _寫出主角(句, 記)
            記.說(這)
            return [句]
        i = j + 1
    記.__dict__.update(試.__dict__)
    return 出

def 中文切題(題: str) -> tuple:
    return _中文切題(題)[:3]

def 問句換掉的(題: str) -> list:
    return _中文切題(題)[3]

@functools.lru_cache(maxsize=1)
def _一個的寫法():
    from 基本.中文.斷 import 表
    量們 = {w for 類 in ('裝', '組', '數東西') for w in 表['量詞'][類].split()}
    return re.compile(f" ?(?<![\\d.,/])1 ?(?={'|'.join(sorted(量們, key=len, reverse=True))})")

def 一個寫成中文(題: str) -> str:
    return _一個的寫法().sub('一', 題) if 是中文(題) else 題

def 先放一邊(題: str) -> str:
    from 基本.中文 import 斷, 詞庫
    表 = 斷.表['先放一邊']
    塊 = re.findall('[^，。！？?!]+[，。！？?!]*', 題.strip())
    有事 = {w for k in 表['有事的類'] for w in 斷.表['動作'][k].split()}

    def 可以丟(i: int, x: str) -> bool:
        字 = x.strip('，。！？?! ')
        if i == len(塊) - 1 or not 字 or re.search('\\d', 字) or any((w in 字 for w in 表['不能丟的字'])):
            return False
        們 = 斷.切(字)
        if any((t.是('數', '問', '第幾') or t.字 in 有事 for t in 們)):
            return False
        別的 = ''.join((y for j, y in enumerate(塊) if j != i))
        if any((w[-1] in 字 for w in re.findall('(?:\\d+|幾) ?[^\\d\\s，。]([^，。！？\\d]{1,5})', 別的))):
            return False
        if any((t.是('名') and (not t.是('人名')) and (t.字[-1:] in 別的) and (詞庫.查(t.字)['型別'][:1] != ['人']) for t in 們)):
            return False
        return not any((t.是('人名') and t.字 not in 別的 for t in 們)) or not any((w in 別的 for w in 表['代']))
    留 = [x for i, x in enumerate(塊) if not 可以丟(i, x)]
    return ''.join(留) if len(留) >= 2 else 題

def 做的事只拿來比(題: str) -> str:
    from 基本.中文 import 斷
    段 = re.findall('[^，。！？]+[，。！？]*', 題.strip())
    if not 3 <= len(段) <= 5 or not re.search('(?:是|比)', ''.join(段[1:-1])) or '又' in 題:
        return 題
    做 = f"(?:{'|'.join(斷.表['做來比的動作'].split())})"
    有數 = [x for x in 段 if re.search(f'{做}(?:進)?了 ?(?:\\d|幾|多少)', x)]
    動 = {m for x in 段 for m in re.findall(f'({做})(?:進)?(?:了|的(?=[^，。]{{0,6}}(?:是|比)))', x)} | {m for x in 段 for m in re.findall(f'[多少]({做})進?(?= ?\\d)', x)}
    比段 = [x for x in 段[1:-1] if re.search('(?:是.*倍|比.*[多少貴高大] ?\\D{0,2}? ?\\d)', x)]
    if len(動) != 1 or 段[-1] not in 有數 or len(比段) != 1 or (len(有數) + len(比段) != sum((bool(re.search('\\d|幾|多少', x)) for x in 段))):
        return 題
    做, = 動
    from 基本.中文 import 詞庫
    if any((t.是('名') and 詞庫.查(t.字)['型別'][:1] == ['動物'] for t in 斷.切(段[0].split(做)[0]))):
        return 題
    換 = lambda x: re.sub(f'([多少]){做}進?(?= ?\\d)|{做}(?:到)?[^，。是比\\d]{{0,3}}(?=的 ?\\d+ ?倍)', '\\1', re.sub(f'{做}的(?=(?:數量|張數|個數|顆數|隻數|本數)?[是比])', '', re.sub(f'{做}的(?=[^，。是比]{{1,6}}[是比])', '的', x)))
    return ''.join((換(x) if x in 比段 else re.sub(f'{做}進?了 ?(?=\\d|幾|多少)', '有 ', x) for x in 段))

def 只說場面(題: str) -> str:
    from 基本.中文 import 斷
    表 = 斷.表['先放一邊']
    塊 = re.findall('[^，。！？?!]+[，。！？?!]*', 題.strip())
    開 = re.compile(f"[^，。]{{0,3}}?(?:{'|'.join(表['場面開頭'])})")
    if len(塊) > 2 and re.match('[他她牠]', 塊[1]) and (not re.search('\\d', 塊[0])) and any((w in 塊[0] for w in 表['場面裡'])) and (len((人 := [t.字 for t in 斷.切(塊[0]) if t.是('人名')])) == 1):
        塊 = [人[0] + 塊[1][1:], *塊[2:]]
    while len(塊) > 2 and (not re.search('\\d', 塊[0])) and (not any((w in 塊[0] for w in 表['不能丟的字']))) and (塊[0].strip('，。 ').endswith(tuple(表['場面結尾'])) or 開.match(塊[0])) and (not re.match('[他她牠它]', 塊[1])):
        塊 = 塊[1:]
    return ''.join(塊)

def 換成平常的說法(題: str) -> str:
    for 找, 換, *還要 in _字表()['中文平常的說法'][1:]:
        if not 還要[0] or re.search(還要[0], 題):
            題 = re.sub(找, 換, 題)
    return 題

def _中文切題(題: str) -> tuple:
    句們 = [s.strip() for s in re.findall('[^。！？!?\\n]+[。！？!?]?', re.sub('(?<!\\d),|,(?!\\d{3}(?!\\d))', '，', 題).replace('?', '？').replace('；', '，').replace(';', '，')) if s.strip()]
    from 概念 import 中文分份, 說到誰
    全段 = [y for s in 句們 for y in re.split('([，。？])', s) if y.strip()]
    if 句們 and (字段 := [y for y in 全段 if y not in '，。？']):
        新段 = iter(中文分份.兩批各寫名字(字段, lambda x: 基本行(x + '。')))
        句們 = [s for s in re.findall('[^。？]+[。？]?', ''.join((y if y in '，。？' else next(新段) for y in 全段)))]
    記 = 說到誰.說到誰()
    記.問的東西 = {}
    for 量, 名 in 說到誰.看一段(基本行(re.split('[，。]', 句們[-1])[-1])).數的 if 句們 else ():
        記.問的東西.setdefault(量, set()).add(名)
    記.問多長 = bool(句們) and 說到誰.問多長(基本行(re.split('[，。]', 句們[-1])[-1]))
    記.要找錢 = any((說到誰.有找錢(基本行(y + '。')) for s in 句們 for y in re.split('[，。？]', s) if y.strip()))
    每段 = [y for s in 句們 for y in re.split('[，。？]', s) if y.strip()]
    句們 = [re.sub('[^，。？]+', lambda m: 中文分份.沒寫是什麼(m[0], 每段, lambda x: 基本行(x + '。')), s) for s in 句們]
    記.問的份 = 中文分份.問的是哪種份([y for s in 句們 for y in re.split('[，。？]', s) if y.strip()], lambda x: 基本行(x + '。')) if 句們 else ''
    記.分好的份 = 中文分份.分成幾份還剩([z for y in 每段 for z in _先後切(y)], lambda x: 基本行(x + '。'))
    記.問幾份 = 中文分份.問的是幾份([y for s in 句們 for y in re.split('[，。？]', s) if y.strip()], lambda x: 基本行(x + '。')) if 句們 else ''
    記.分的東西 = {x for y in 每段 for z in _先後切(y) for x in 中文分份.分的是什麼(基本行(z + '。'))} if 記.分好的份 or 記.問的份 else set()
    記.數過份 = {x for s in 句們 for y in re.split('[，。？]', s) if y.strip() for x in 說到誰.數過幾份(基本行(y))}
    全 = [y for s in 句們 for y in (_照逗號切(s, 記) if s[-1] in '。？' else [s])]
    if len(全) > 1:
        全[-1] = 說到誰.買幾個要多少(全[-1], 基本行(全[-1]))
    出, 地方們 = ([], [])
    for s in 全[:-1]:
        s = 說到誰.平均分(s, 基本行(s), 基本行(全[-1]))
        s = 說到誰.拿出來的那些(s, 基本行(s), [基本行(x) for x in 出])
        s = 說到誰.從哪裡拿出來(s, 基本行(s), 地方們, 記.有過)
        出 += 說到誰.接著放(s, 基本行(s), 地方們, 全[-1])
        地方們 += 說到誰.有東西的地方(基本行(s))
    from 概念 import 非
    出, 問, 換 = 非.照中文(*非.做完幾天(出, 說到誰.相差多少(出, 全[-1])))
    return (出, 問, 0, 記.換掉 + 換)

def 中文部件們() -> list:
    檔, 名 = 登記()['中文']['讀'].split(':')
    return [getattr(importlib.import_module(檔), 名)]

def 再讀(句: str) -> list:
    名們 = {k for k, d in 登記()['部件'].items() if d.get('沒讀懂才叫') and (not 開(k))}
    if not 名們 or os.environ.get('吃基本行') or 是中文(句):
        return []
    from 概念 import 行成事實 as 翻
    行們 = 翻.讀(句, frozenset(名們 | {k for k in 登記()['部件'] if 開(k)}))
    return [] if any((語.種類(x) == '不懂' for x in 行們)) else 行們

def 部件們() -> list:
    開的 = [k for k in 登記()['部件'] if 開(k)]
    if not 開的:
        return []

    def 行成事實(句: str) -> list:
        from 概念 import 行成事實 as 翻
        return 翻.讀(str(句), 只開=開的)
    return [行成事實]
東西 = namedtuple('東西', '字 類 位 多 開頭 就是 名')

def _代號名(詞: dict) -> str:
    import 具名實體
    拆 = getattr(具名實體, '中文拆', lambda _: None)(詞['原字']) if 詞['原字'] != 詞['原形'] and 是中文(詞['原字']) else None
    return f'{拆[1]}{拆[0]}' if 拆 else ''

def 開頭(類: str) -> str:
    return 類 if 類 in 登記()['型別對大類'] else 語.版本表()['運算大類'][類]

def 指那裡(句: str) -> bool:
    行 = 基本行(句)
    那 = [int(d['位']) for d in 語.取欄(行, '字') if d['原形'] == 'there' and d['位']]
    return bool(那) and (not any((d['依據'] == '那裡有' for d in 語.取欄(行, '角'))) or any((m['修'].lower() in ('in', 'inside') and int(m['位']) + len(m['修']) + 1 in 那 for m in 語.取欄(行, '修') if m['位'])))

def 那裡不知道是哪(題: str) -> bool:
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if 'there' not in 問.lower() or not 指那裡(問):
        return False
    return len({(d['原形'], d['號']) for 句 in 前 for d in 語.取欄(基本行(句), '詞') if d['型別'] in ('容器', '地方', '家具')}) != 1

def 東西們(句: str, 基: list, 名們, 數位: set) -> list:
    import 換成問的單位
    from 基本 import 查
    字表 = _字表()
    詞 = {d['號']: d for d in 語.取欄(基, '詞')}
    角們, 動 = (語.取欄(基, '角'), {d['號']: d['原形'] for d in 語.取欄(基, '動')})
    有數 = {d['跟'] for d in 語.取欄(基, '數') if d['位'] and int(d['位']) in 數位}
    說一個 = {d['跟'] for d in 語.取欄(基, '數') if d['位'] and 只說一個(d)}
    裡 = {r['號']: r['誰'] for r in 角們 if r['角色'] == '內' and r['號'] in 詞 and (r['誰'] in 詞) and (not (詞[r['號']]['型別'] == '人' and 詞[r['號']]['原字'][:1].isupper()))}
    一群 = {a for a in 裡 if 詞[a]['原形'] in 字表['一群的字']}
    裝的 = {r['號'] for r in 角們 if r['角色'] == '內' and r['寫的'] == '裝的'}
    併掉 = {裡[a] for a in 裡 if a not in 一群 and (a in 有數 | 說一個 or a in 裝的) and (裡[a] not in 有數)}
    就是 = _就是誰(角們, 動, 詞)

    def 在(p, 名):
        return 名[0] <= p < 名[0] + len(名[1])

    def 在數裡(p, n):
        return n['位'] and int(n['位']) < p < int(n['位']) + len(n['原字'])

    def 修飾(號, 專):
        數起 = max((int(n['位']) for n in 語.取欄(基, '數') if n['跟'] == 號 and n['位'] and (int(n['位']) in 數位) and (n['怎麼跟'] == '幾個') and (int(n['位']) < int(詞[號]['位']))), default=-1)
        字們 = [(int(m['位']), m['修']) for m in 語.取欄(基, '修') if m['號'] == 號 and m['位'] and (int(m['位']) > 數起) and (m['寫的'] != '量詞') and (int(m['位']) < int(詞[號]['位'])) and (int(m['位']) not in 數位 | 詞位)]
        if 是中文(句):
            字們 = [(p, w) for p, w in 字們 if not any((p < int(d['位']) < int(詞[號]['位']) for d in 語.取欄(基, '動') if d['位']))]
        return [(p, 句[p:p + len(w)] if 專 else w) for p, w in sorted(字們) if w.lower() not in 不算 or (w.lower() == 'this' and 詞[號]['型別'] == '時間')]
    詞位, 出 = ({int(d['位']) for d in 詞.values() if d['位']}, [])
    不算 = {*字表['不算名字的形容詞'], 'this', 'that', 'these', 'those'}
    併掉 = 併掉 | {m['號'] for m in 語.取欄(基, '修') if m['修'] == '同前面的人'}
    for 號, d in 詞.items():
        if 號 in 一群 | 併掉 or 就是.get(號) == '' or (not d['位']) or (d['原字'].lower() in 字表['不算東西的字']):
            continue
        位, 型 = (int(d['位']), d['型別'])
        專 = d['原字'][0].isupper() and d['原字'] == d['原形']
        if 位 in 數位 and d['原字'] != '$':
            continue
        修 = 修飾(號, 專)
        我 = next((n for n in 名們 if 在(位, n)), None)
        if not 我 and any((在(p, n) for p, _ in 修 for n in 名們)):
            continue
        修 = [] if d['原字'] == '$' else [(p, w) for p, w in 修 if not any((n[:2] != (我 or ())[:2] and 在(p, n) for n in 名們))]
        頭 = _代號名(d) or 字表['一樣的字'].get(d['原形'], d['原形'])
        字 = ' '.join([*(w for _, w in 修), 頭])
        if 號 in 裡 and 裡[號] in 併掉:
            內 = 裡[號]
            單 = 換成問的單位.單和質(f"{d['原字']} of x")[0]
            裝 = [*(w for _, w in 修飾(內, False)), 詞[內]['原形']]
            字 = ' '.join([*(w for _, w in 修), 單 or 頭, 'of', *(裝[:-1] if 裝[1:] and 裝[-1] in 查.動作是('付錢') else 裝)])
        if 我 and any((在數裡(我[0], n) for n in 語.取欄(基, '數'))):
            前 = 我[1].split()[:-1]
            字 = ' '.join([*前[:-2], 詞形.幹(前[-2]), 'of', d['原形']] if 前[-1:] == ['of'] and len(前) > 1 else [*前, d['原形']])
        人 = 就是.get(號)
        出.append(東西(字, 登記()['型別對大類'][型], min([位, *(p for p, _ in 修)]), d['單複'] == '多' or (是中文(句) and any((n['跟'] == 號 and n['怎麼跟'] == '幾個' and n['值'].isdigit() and (int(n['值']) > 1) for n in 語.取欄(基, '數')))), 登記()['代號開頭'].get(型, 型), 詞[人]['原形'] if 人 else '', 我))
    return sorted(出, key=lambda x: x.位)

def _就是誰(角們, 動, 詞) -> dict:
    出 = {}
    for r in 角們:
        if r['角色'] == '樣' and 動.get(r['號']) == 'be' and (詞.get(r['誰'], {}).get('型別') == '人'):
            主們 = [x['誰'] for x in 角們 if x['號'] == r['號'] and x['角色'] == '主']
            if len(主們) > 1:
                出[r['誰']] = ''
            elif 主們 and 主們[0] in 詞:
                出[r['誰']] = 主們[0]
    return 出

def 卡們(句行: str, 基: list, 提過: dict, 誰寫: str) -> list:
    d = 語.取欄([句行], '句')[0]
    詞們, 出 = (語.取欄(基, '詞'), [])
    for 號, 字, 位 in re.findall('([^、=]+)=[^=]+=(.+?)(?:·多)?@(\\d+)', d['提到']):
        中 = [w for w in 詞們 if w['位'] and int(位) <= int(w['位']) < int(位) + max(len(字), len(w['原字']))]
        w = next((w for w in 中 if w['原形'] in 字.split(' of ')[0].split()), 中[-1] if 中 else None)
        因 = f'前面講過 {提過[號].字}' if 號 in 提過 else '新的'
        出.append(語.行('卡', 號, w['型別'] if w else '不明', 字, w['屬於'] if w else '', f"句{d['號']} {(w['號'] if w else '')}@{位}", 因 if w else 因 + '、基本行沒有，部件寫的', 誰寫))
    return 出

def 誰是誰(句: str) -> tuple:
    return 基本行(句) if 部件們() or 照基本行(句) else ()

def 翻回(文: str, 行們: list) -> str:
    名 = {a: b for d in 語.取欄(行們, '句') for a, b in re.findall('([^、=]+)=[^=]+=(.+?)(?:·多)?@\\d+', d['提到'])}
    return re.sub('|'.join(map(re.escape, sorted(名, key=len, reverse=True))), lambda m: 名[m[0]], 文) if 名 else 文
