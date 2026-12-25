# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
我 = '附加費'

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_name('字表_附加費.json').read_text(encoding='utf-8'))

@lru_cache(1)
def 名目們() -> set:
    全 = json.loads((Path(__file__).resolve().parents[1] / '名目.json').read_text(encoding='utf-8'))['名目']
    return {k for k, v in 全.items() if v.get('付') == 1}

@lru_cache(1)
def _少付的名目() -> set:
    全 = json.loads((Path(__file__).resolve().parents[1] / '名目.json').read_text(encoding='utf-8'))['名目']
    return {k for k, v in 全.items() if v.get('付') == -1}

def _少付(行們: list, 詞, 代, 字, 號, 做) -> list:
    表, 修們 = (字表(), 語.取欄(行們, '修'))
    角 = [r for r in 語.取欄(行們, '角') if r['號'] == 號]
    主 = [r['誰'] for r in 角 if r['角色'] == '主']
    數們 = [d for d in 語.取欄(行們, '數') if d['位'] and d['原字'].lower() not in ('a', 'an', 'the', 'one')]
    if 做['原形'].lower() not in 表['少付的動作'] or 做['情形'] != '發生' or len(主) != 1 or (len(數們) != 1) or (not 數們[0]['值'].replace('.', '').replace('/', '').isdigit()) or ('%' in 數們[0]['原字']):
        return []
    誰 = 主[0]
    if 誰 not in {**詞, **代} or (誰 in 詞 and 詞[誰]['型別'] not in ('人', '一群人')):
        return []
    別的 = [(d['原形'] if '原形' in d else d['原字'], d['原字'], d['位']) for h, d in {**詞, **字}.items() if h != 誰 and (not d['原字'][:1].isdigit()) and (d['原字'] != '$')] + [(m['修'], m['修'], m['位']) for m in 修們 if m['位']]
    名目 = [w for w in 別的 if w[0].lower() in _少付的名目()]
    折 = [r for r in 語.取欄(行們, '角') if r['依據'] == 'off'] or [w for w in 別的 if w[1].lower() == 'off']
    是錢 = '$' in 數們[0]['原字'] or any((w[1].lower() in ('dollar', 'dollars', 'cent', 'cents') for w in 別的))
    if not 是錢 or (not 名目 and (not 折)) or any((w[0].lower() not in _少付的名目() and w[1].lower() not in 表['少付旁邊的字'] for w in 別的)) or any((k != 誰 and '代' == k[:1] and (d['原字'].lower() not in ('his', 'her', 'their', 'its')) for k, d in 代.items())):
        return []
    看過 = {f'{w}@{p}' for _, w, p in 別的} | {f"{做['原字']}@{做['位']}"} | {f"{d['原字']}@{d['位']}" for k, d in {**詞, **代}.items() if k == 誰 or k in 代}
    return [語.行('附加', 名目[0][0].lower() if 名目 else 'off', '少付', 數們[0]['值'], 誰, 號, 數們[0]['位'], ' '.join(sorted(看過)))]

def _名目(字: str, 修們: list) -> str:
    return 字 if 字 in 名目們() else next((w for w in 修們 if w in 名目們()))

def 讀(行們: list) -> list:
    取 = lambda 種: 語.取欄(行們, 種)
    表 = 字表()
    詞, 代, 字, 動 = ({d['號']: d for d in 取(k)} for k in ('詞', '代', '字', '動'))
    角 = [(d['號'], d['角色'], d['誰'], d['依據']) for d in 取('角')]
    if len(動) != 1:
        return []
    號, 做 = next(iter(動.items()))
    if (少 := _少付(行們, 詞, 代, 字, 號, 做)):
        return 少
    頭 = {h for h, d in 詞.items() if d['原形'].lower() in 名目們() or (d['原形'].lower() == 'rate' and any((m['號'] == h and m['修'].lower() in 名目們() for m in 取('修'))))}
    自己是 = 做['原形'].lower() in 名目們()
    if any((色 == '每' and (w not in 詞 or 詞[w]['原形'].lower() not in 表['帳單']) for _, 色, w, _ in 角)):
        return []
    if len(頭) + 自己是 != 1 or 做['情形'] != '發生' or (not 自己是 and 做['原形'].lower() not in 表['動作']):
        return []
    名 = next(iter(頭), None)
    數們 = [d for d in 取('數') if d['位'] and d['原字'].lower() not in ('a', 'an', 'the', 'one')]
    if len(數們) != 1 or 數們[0]['值'] in ('x', ''):
        return []
    數, 用 = (數們[0], {號} | 頭)
    主 = [w for a, 色, w, _ in 角 if a == 號 and 色 == '主' and (w != '空')]
    到 = [w for a, 色, w, _ in 角 if a == 號 and 色 in ('到', '處') or (a == 名 and 色 in ('處', '到')) for w in [w]]
    誰 = [w for w in 主 if w not in 頭 and w in {**詞, **代}]
    if len(誰) > 1 or (誰 and 誰[0] in 詞 and (詞[誰[0]]['型別'] not in ('人', '一群人'))):
        return []
    成字 = {h for h, d in 字.items() if d['原字'].lower() in ('%', 'percent')}

    def 掛在(跟) -> bool:
        return 跟 == 名 or (跟 in 成字 | {h for h, d in 詞.items() if d['型別'] == '錢'} and any((w == 跟 and (a == 號 and (色 == '受' and (自己是 or 做['原形'] == 'cost') or (色 == '樣' and 名 in 主)) or (a == 名 and 色 == '內')) for a, 色, w, _ in 角)))
    if not 掛在(數['跟']):
        return []
    用 |= {數['跟'], *誰}
    是成 = 數['原字'].endswith('%') or 'percent' in 數['原字'].lower()
    是元 = '$' in 數['原字'] or 詞.get(數['跟'], {}).get('型別') == '錢' or any((d['號'] == 名 and d['修'].lower() == 'dollar' for d in 取('修')))
    if 是成 == 是元:
        return []
    if 是元 and 做['原形'] in ('be', 'cost') and (名 in 主):
        return []
    for w in 到:
        d = 詞.get(w)
        if d is None or not (d['型別'] == '人' or d['原形'].lower() in 表['帳單']):
            return []
        用.add(w)
    用字 = {f"{d['原字']}@{d['位']}" for h in 用 if (d := {**詞, **代, **字, **動}.get(h))}
    用字 |= {f"{d['修']}@{d['位']}" for d in 取('修') if d['號'] in 用 and d['位'] and (d['修'].lower() in {*表['前面的字'], *名目們()})}
    用字 |= {f"{d['原字']}@{d['位']}" for d in 字.values() if d['原字'].lower() in ('%', 'percent', 'there', *表['前面的字'])}
    return [語.行('附加', _名目(詞[名]['原形'].lower(), [m['修'].lower() for m in 取('修') if m['號'] == 名]) if 名 else 做['原形'].lower(), '多成' if 是成 else '差', 數['值'], 誰[0] if 誰 else '', 號, 數['位'], ' '.join(sorted(用字, key=lambda x: int(x.rpartition('@')[2]))))]

@lru_cache(1)
def _加上():
    import re
    名 = '|'.join(sorted(map(re.escape, 名目們()), key=len, reverse=True))
    錢 = '(?:\\$ ?[\\d.]+|[\\d.]+[- ](?:dollars?|cents?)|[\\d.]+ ?(?:%|percent))'
    頭 = ',?(?: and)? (?:plus|with)(?: also)? '
    return (re.compile(f'{頭}(?P<整>(?:an? )(?:{錢} )?(?:[a-z]+ )?(?:{名})(?: [a-z]+)?(?: (?:of|for) {錢})?)(?P<尾>\\.)$'), re.compile(f'{頭}(?P<錢>{錢}) (?:for|in) (?P<名>{名})(?P<尾>\\.)$'), re.compile(錢))

def 切(句: str) -> list:
    from 補省略 import 段
    整, 短, 錢 = _加上()
    if (m := 整.search(句)) and len(錢.findall(m['整'])) == 1:
        後 = [('There is ', None), (m['整'], m.start('整')), ('.', None)]
    elif (m := 短.search(句)):
        後 = [('There is a ', None), (m['名'], m.start('名')), (' fee of ' if m['名'] in 字表()['要加fee'] else ' of ', None), (m['錢'], m.start('錢')), ('.', None)]
    else:
        return []
    return [(段([(句[:m.start()], 0), ('.', None)]), []), (段(後), [])]
