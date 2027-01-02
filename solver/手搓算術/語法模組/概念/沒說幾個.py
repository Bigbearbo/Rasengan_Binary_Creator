# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from types import SimpleNamespace
from 基本.查 import 用處的字
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _名(串: str) -> str:
    from .每份連著乘 import _原形
    for w in 串.split():
        if w.endswith('s') and (not w.endswith('ss')) and (_原形(w) != w) or w in 字()['複數不加s']:
            return _原形(w)
    return ''

def _讀(題: str):
    from .認角色 import 讀數
    from .平均帳 import _挖空
    題 = 題.replace('—', ', ')
    if not 題.isascii() or not re.search('\\?\\s*$', 題):
        return None
    句們, 們, _ = 讀數(題)
    們 = sorted(們, key=lambda x: (x.句, x.起))
    if len(句們) < 2 or not 們:
        return None
    return (句們, 們, _挖空(句們, 們))

def _問物(問: str) -> tuple:
    from .每份連著乘 import _原形
    m = re.search("(?i)\\bhow many ((?:(?!did\\b|do\\b|does\\b|will\\b|are\\b|were\\b|is\\b|was\\b|can\\b|has\\b|have\\b|had\\b|in\\b|on\\b|would\\b)[a-z'-]+ ?){1,5})", 問)
    字們 = m[1].lower().split() if m else []
    物 = next((_原形(w) for w in reversed(字們) if _原形(w) != w or w in 字()['複數不加s']), '')
    return (物, {w for w in 字們 if _原形(w) != 物 and w not in ('more', 'total', 'of', 'the')})

def _那幾批(句們: list, 們: list, 空: list) -> list:
    出 = []
    for i, 句 in enumerate(空[:-1]):
        for 種 in ('一些', '一樣多'):
            for m in re.finditer(f'(?i){字()[種]}', 句):
                名 = _名(m['中'])
                出.append((i, 種, 名, m.start(), m.end(), m))
    return sorted(出, key=lambda x: (x[0], x[3]))

def _一樣多說了(句們: list, 空: list, 批) -> bool:
    i, _, _, 起, 迄, _ = 批
    if (m := _有('跟誰一樣', 空[i][迄:])):
        誰 = set(re.findall('[a-z]{3,}|[A-Z][a-z]+', m['誰'])) - {*字()['小字']}
        return bool(誰) and any(('<' in 段 and any((re.search(f'\\b{w}\\b', 段) for w in 誰)) for 段 in 空[:i + 1]))
    return not _有('每人', 空[i][:起]) and (not re.match('(?i) (?:each|every)\\b', 空[i][迄:]))

def _沒說的一批(句們: list, 們: list, 空: list) -> str:
    from .合起來算 import _末
    問 = 空[-1]
    物, 樣 = _問物(問)
    if not 物 or not _有('問一共', 問) or _有('說每份', 問):
        return ''
    for 批 in _那幾批(句們, 們, 空):
        i, 種, 名, 起, 迄, m = 批
        if 種 == '一樣多' and _一樣多說了(句們, 空, 批):
            continue
        後文 = 空[i][迄:] + ' ' + ' '.join(空[i + 1:-1])
        原 = m[0].strip()
        if 種 == '一些' and (m['of'] or (not m['中'].strip() and m['詞'].lower().startswith('a ')) or re.search('\\bones\\b', m['中'])):
            名 = 物
        if 種 == '一些' and re.match(' ?(?:are|were)\\b', 空[i][起 + 4:]):
            continue
        if 種 == '一些' and any((x.句 != i and _末(x.名) in (物, '') and 用處的字('合起來', '說加起來', '一起做', '全部') & {w.strip(',.').lower() for w in 空[x.句].split()} for x in 們)):
            continue
        if _有('其餘', 空[i][max(0, 起 - 25):起]):
            continue
        if 種 == '一些' and m['of'] and re.search('\\band [A-Z]', 問):
            continue
        if 種 == '一些' and __import__('概念.多少沒說', fromlist=['在自己人中間']).在自己人中間([*句們[:-1]], 句們[-1], 句們[i]):
            continue
        每 = re.match('(?i)[^,.;<]*?\\b(?:each|every)\\b[^,.;<]*?<(\\d+)>|(?i:[^,.;<]*?) with <(\\d+)> [a-z ]+? (?:in|on|to) each', 空[i][迄 - 1:]) if 種 == '一些' else None
        if 每 and _末(們[int(每[1] or 每[2])].名) == 物 and (名 != 物):
            return f'{原}：幾個沒說'
        if 名 != 物 or not any((_末(x.名) in (物, '') for x in 們)):
            continue
        修 = set(m['中'].split())
        if any((x.句 > i and _末(x.名) == 物 and (現 := _有('後來有幾個', 空[x.句])) and (現['誰'].lower() in ('he', 'she', 'it', 'they', 'there') or re.search(f"\\b{re.escape(現['誰'])}\\b", 問)) for x in 們)) and (not _有('問原來', 問)):
            continue
        if re.match('\\s*<\\d+>', 空[i][迄:]):
            continue
        if 樣 & 修 and any((_末(x.名) == 物 and (not set(x.串) - {物, 物 + 's'}) for x in 們)):
            continue
        if 樣 and (not (種 == '一些' and (m['of'] or 'ones' in 修))) and (not 樣 & 修) and (種 == '一些') and any((樣 & set(x.串) for x in 們)):
            continue
        if any((_末(x.名) in (物, '') and _有('剩下的數', 段) for 段 in re.split('[.;]', 後文) for k in re.findall('<(\\d+)>', 段) for x in (們[int(k)],))):
            continue
        return f'{原}：幾個沒說'
    return ''

def _一包幾個(們: list, 空: list) -> str:
    from .合起來算 import _末
    from .每份連著乘 import _原形
    全 = ' '.join(空)
    if not re.search('(?i)\\bhow much\\b|\\bhow many dollars\\b', 空[-1]):
        return ''
    for m in re.finditer(字()['裝的'], 全):
        物 = next((_原形(w) for w in reversed(m['物'].split()) if _原形(w) != w), '')
        if not 物 or any((_末(x.名) == 物 for x in 們)):
            continue
        器 = _原形(m['器'])
        錢句 = [s for s in re.split('[.;,]| and | but ', 全) if any((們[int(k)].型 == '錢' for k in re.findall('<(\\d+)>', s))) and _有('一個多少錢', s)]
        if any((物 in {_原形(w) for w in re.findall('[a-z]+', s.lower())} and 器 not in {_原形(w) for w in re.findall('[a-z]+', s.lower())} for s in 錢句)):
            return f"一{('盒' if 器 == 'box' else '包')} {物} 有幾個沒說"
    return ''

def _做多久(們: list, 空: list) -> str:
    from .合起來算 import _是時間, _末
    全, 問 = (' '.join(空[:-1]), 空[-1])
    率 = [*re.finditer(f"(?i)<(?P<數>\\d+)>[^<.;]*?{字()['每段時間']}", 全)] or [*re.finditer(f"(?i){字()['每段時間在前']}", 全)]
    if len(率) != 1 or any((_是時間(x.名) for x in 們)) or _有('不是做多久', 全 + 問) or (not _有('做一共', 問)):
        return ''
    if re.search('(?i)\\b(?:for|during|over) (?:an?|one|the) [a-z]+$', 率[0][0]):
        return ''
    物, x = (_問物(問)[0], 們[int(率[0]['數'])])
    去 = ' '.join([全[:率[0].start()], 全[率[0].end():], 問])
    if _有('有說多久', 去) or _有('時間字', 去) or (not (物 and _末(x.名) == 物 or (x.型 == '錢' and re.search('(?i)\\bhow much money\\b', 問)))):
        return ''
    return f"做了幾個 {率[0]['時']} 沒說"

def 一起做的問多久(題: str) -> bool:
    import 題文正規
    句們 = 題文正規.切句(題)
    return len(句們) > 1 and any((_有('來幫忙', x) for x in 句們[:-1])) and bool(_有('問一起多久', 句們[-1])) and (not _有('一個人做', 句們[-1]))

def _來幫忙的多快(們: list, 空: list) -> str:
    身, 問 = (空[:-1], 空[-1])
    全 = ' '.join(身)
    幫 = [(句, m) for 句 in 身 if '<' not in 句 and (m := _有('來幫忙', 句))]
    if len(幫) != 1 or not _有('問一起多久', 問) or _有('一個人做', 問) or _有('說了多快', 全 + ' ' + 問):
        return ''
    if len(re.findall('<\\d+>', 全)) != 1 or not re.search(f"(?i)<\\d+>[^<.;]*?{字()['每段時間']}", 全):
        return ''
    return f"來幫忙的那個多快沒說：{幫[0][0].strip().rstrip('.')}"

def _一排幾個(們: list, 空: list) -> str:
    import 詞形
    from .合起來算 import _末
    全, 問 = (' '.join(空), 空[-1])
    物 = _問物(問)[0]
    問錢 = bool(re.search('(?i)\\bhow much (?:money|change|did|does|will|do)\\b', 問))
    for k, x in enumerate(們):
        if f'<{k}>' not in 全:
            continue
        名, 後 = (_末(x.名), 全.split(f'<{k}>', 1)[1])
        if not 名 or not (set(x.串) & {'equal', 'identical'} or (問錢 and re.match(f"(?i)[^<.;,]*{字()['同價']}", 後))) or (_有('說每份', 全.replace(f'<{k}>', '')) and (not 問錢)):
            continue
        if 問錢 and re.search('(?i)\\b(?:split|shared?|divided?)\\b', 全) and re.search('(?i)\\b(?:each|every)\\b[^.]*\\b(?:paid|pays?)\\b', 全):
            continue
        if 問錢 and re.search(f'(?i)\\b(?:one|each|an?) (?:[a-z]+ )?{re.escape(詞形.單(名) or 名)}\\b', 問) and any((_有('買', s) and len(re.findall('<\\d+>', s)) > 2 for s in 全.split('.'))):
            continue
        if 問錢:
            if not _有('買', 全.split(f'<{k}>')[0].split('.')[-1]) or (_有('買', 全) and re.search('\\bper\\b', 全)):
                continue
            段們 = [s for s in re.split('[.;,]| and | but ', 全) if any((們[int(i)].型 == '錢' for i in re.findall('<(\\d+)>', s)))]
            if x.型 != '錢' and (not any((re.search(f'\\b{re.escape(名[:-1])}', s.lower()) for s in 段們 if f'<{k}>' not in s or not re.match('[^<]*(?:for|pay|paid|with)\\b', s)))):
                return f'一個 {名} 多少錢沒說'
        elif 物 and 物 != 名 and _有('問一共', 問) and (not _有('說每份', 問)) and (not any((_末(y.名) == 物 for y in 們[:k]))) and (not re.match('[^.;]*?\\b(?:of|with|holding|containing) <', 後)):
            return f'一個 {名} 有幾個 {物} 沒說'
    return ''

def _分給幾個(們: list, 空: list) -> str:
    from .合起來算 import _末
    from .每份連著乘 import _原形, _是人
    全, 問 = (' '.join(空[:-1]), 空[-1])
    if (m := _有('分給', 全)):
        誰 = next((_原形(w) for w in reversed(m['誰'].split()) if _原形(w) != w), '')
        if 誰 and 誰 not in {_原形(w) for w in re.findall('[a-z]+', 問.split(' each ')[0].lower())} and _有('說每份', 問) and (not any((_末(x.名) == 誰 or (x.名 and _是人(_末(x.名))) for x in 們))) and (not re.match('[^.;]*(?:<|[A-Z][a-z]+)', 全[m.end():])) and (not re.search('\\b[A-Z][a-z]+ and [A-Z][a-z]+\\b', 全)):
            return f'有幾個 {誰} 沒說'
    物 = _問物(問)[0]
    if 物 and (m := re.search(f"(?i)\\b([a-z]+) (?:that |which )?(?:each|all) (?:hold|holds|held|get|gets|got|contain|contains|have|has|had) {字()['一樣多']}", 全)) and (_原形(m[1].lower()) == 物) and (not any((_末(x.名) == 物 for x in 們))) and (not re.search('<', 全[m.end():])):
        return f'一個 {物} 有幾個沒說'
    return ''

def _每個有幾個沒說(題: str) -> str:
    import 數
    import 詞形
    import 題文正規
    from 基本.查 import 字式, 字的用處
    *身, 問 = 題文正規.切句(題) or ['']
    每 = 字式('每一個')
    有數 = lambda s: any((數.取值(w, 相對=True) is not None for w in re.findall('[\\w-]+', s)))
    if not re.match('(?i)how many\\b', 問) or re.search(f'(?i)\\b(?:{每})\\b', 問):
        return ''
    for i, s in enumerate(身):
        if (m := re.match('(?:The )?(?P<群>[A-Z]?[a-z]+s) [a-z]+ [\\w-]+ [a-z ]+ each\\.$', s)) and re.search('(?i)\\b(?:in total|altogether|in all)\\?$', 問):
            單 = 詞形.單(m['群'].lower())
            if 單 != m['群'].lower() and (not any((re.search(f"(?i)\\b(?:{單}|{m['群']})\\b", x) or 有數(x) for x in 身[:i] + 身[i + 1:] + [問]))):
                return f'有幾個 {單}，題目沒說'
        if (m := re.match(f'(?i)(?:{每}) (?:one )?of the (?P<其餘>[a-z]+) (?P<群>[a-z]+)\\b', s)) and '其餘' in 字的用處(m['其餘'].lower()):
            少 = [x for x in 身[:i] if not 有數(x) and any(('沒說幾個' in 字的用處(w) for w in re.findall('[a-z]+', x.lower())[:2]))]
            if 少:
                return f"其他的 {m['群']} 有幾個，題目沒說"
    return ''

def _沒說做了幾個(題: str) -> str:
    from . import 其餘幾個 as g
    from 基本.查 import 動作類, 動作是一種
    if ' by ' not in 題:
        return ''
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) < 2 or ' by ' not in 問:
        return ''

    def 主受(料):
        名 = {t['號']: t['原形'] for t in 料['詞']}
        for 動 in 料['動']:
            角 = {r['角色']: 名[r['誰']] for r in 料['角'] if r['號'] == 動['號'] and r['誰'] in 名}
            if '主' in 角 and '受' in 角:
                yield (角['主'], 角['受'], 動['原形'], int(動['位']))
    料 = g._讀(問)
    if not any((r['角色'] == '主' and r['寫的'] == '被動' and (r['依據'] == 'by') for r in 料['角'])) or not g._哪一段(問, 料):
        return ''
    讀法 = list(主受(料))
    if len(讀法) != 1:
        return ''
    主, 物, 動, _ = 讀法[0]
    行 = [a for 句 in 身 for a in 主受(g._讀(句))]
    if 動作類(動) == '用錢換出去' and len(身) == 2 and (len(行) == 3):
        段 = g._哪一段(身[1], g._讀(身[1]))
        if 段 and 段[2] == 主 and all((a[:2] == (主, 物) for a in 行)) and (行[1][3] < 段[0] < 行[2][3]) and (行[1][2] == 動) and (動作類(行[0][2]) == 動作類(行[2][2]) == '移動'):
            return f'其餘的 {主} 只說了移動量，沒說 {動} 了幾個 {物}'
    if 動作類(動) == '做' and 動作是一種(動, {'change.v.01', 'change.v.02'}, 2) and 行 and all((a[:2] == (主, 物) and 動作類(a[2]) == '移動' for a in 行)):
        return f'只說了移動量，沒說其中有幾個 {物} 做了 {動}'
    return ''

def _沒發生的交易(題: str) -> str:
    from 基本.查 import 用處的字
    字們 = set(題.lower().split())
    錢名 = 用處的字('錢的單位')
    if not ('$' in 題 or 錢名 & 字們) or not 字們 & 用處的字('不是在說樣子的'):
        return ''
    import 題文正規
    from . import 漲跌, 其餘幾個
    from 載入 import 表
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) != 2 or not 漲跌._有('問後', 問):
        return ''
    料 = 其餘幾個._讀(身[-1])
    if len(料['動']) != 1 or 料['動'][0]['情形'] != '沒做' or len(料['數']) != 2:
        return ''
    名 = {x['號']: x['原形'] for x in 料['詞']}
    事, 錢 = (名.get(n['跟']) for n in 料['數'])
    if 錢 in 錢名 and (事 in 表('前後帳.json')['名詞事件'] or 事 in 表('概念/事件說成名詞.json')['名詞']):
        return f'只說沒發生這筆 {事}，沒說實際進出多少'
    return ''

def 少了什麼(題: str) -> str:
    if (缺 := _沒發生的交易(題)):
        return 缺
    if 題.isascii() and (少 := (_每個有幾個沒說(題) or _沒說做了幾個(題))):
        return 少
    if not (_有('可能有', 題) and (得 := _讀(題))):
        return ''
    句們, 們, 空 = 得
    if _有('放回去', 題) or __import__('概念.平分給誰', fromlist=['照題']).是一樣多(題):
        return ''
    return _沒說的一批(句們, 們, 空) or _一包幾個(們, 空) or _一排幾個(們, 空) or _分給幾個(們, 空) or _做多久(們, 空) or _來幫忙的多快(們, 空)

def 補一樣多(題: str) -> str:
    if not re.search('(?i)\\bsame number of\\b', 題) or __import__('概念.平分給誰', fromlist=['照題']).是一樣多(題) or (not (得 := _讀(題))):
        return 題
    from .合起來算 import _末
    句們, 們, 空 = 得
    批們 = [b for b in _那幾批(句們, 們, 空) if b[1] == '一樣多']
    if len(批們) != 1 or not 批們[0][2] or (not _一樣多說了(句們, 空, 批們[0])):
        return 題
    i, _, 名, 起, 迄, m = 批們[0]
    前們 = [k for k, x in enumerate(們) if (x.句 < i or (x.句 == i and f'<{k}>' in 空[i][:起])) and _末(x.名) == 名]
    跟 = _有('跟誰一樣', 空[i][迄:])
    if 跟:
        誰 = set(re.findall('[a-z]{3,}|[A-Z][a-z]+', 跟['誰'])) - {*字()['小字']}
        前們 = [k for k in 前們 if any((f'<{k}>' in 段 and any((re.search(f'\\b{w}\\b', 段) for w in 誰)) for 句 in 空 for 段 in re.split('[,;]| and | while ', 句)))]
    if len(前們) != 1 or _有('說每份', 空[i]) or re.search('(?i)\\b(?:into|have|has|had|with|until|so that|contains?|holds?|are|is|be) (?:about |exactly )?$', 空[i][:起]):
        return 題
    if re.match('(?i)[^.?]*?\\b(?:into|in|on|onto|to|among|between) (?:the |his |her |their |our )?<\\d+>', 空[i][迄:]):
        return 題
    原 = m[0] + (空[i][迄:迄 + 跟.end()] if 跟 else '')
    新 = f"{們[前們[0]].值}{m['中']}"
    return 題.replace(原, 新, 1) if 題.count(原) == 1 and '<' not in 原 else 題

def _裝在哪(句: str) -> set:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    容 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '詞') if d['型別'] == '容器'}
    return {容[d['誰']] for d in 語.取欄(行, '角') if (d['角色'] == '處' or d['依據'] == '在那裡') and d['誰'] in 容}

def 答(題: str) -> tuple:
    if not (_有('一些', 題) and (得 := _讀(題))):
        return (None, '')
    import 基本
    import 螺旋語 as 語
    from .合起來算 import _末
    句們, 們, 空 = 得
    物, _樣 = _問物(空[-1])
    批們 = [b for b in _那幾批(句們, 們, 空) if b[1] == '一些' and (b[2] in (物, '') or b[5]['of'])]
    東 = [x for x in 們 if _末(x.名) == 物 or not x.名]
    if not 物 or len(批們) != 1 or len(東) != 2 or (len(們) != 2) or any((x.句 == len(句們) - 1 for x in 東)) or (not (_有('問那些', 空[-1]) or _有('問原來', 空[-1]))):
        return (None, '')
    from .每份先加減 import _多還是少
    甲, 乙 = 東
    批在前 = (批們[0][0], 批們[0][3]) < (甲.句, 甲.起)
    if _有('不倒推', 題) or 批在前 != bool(_有('問原來', 空[-1])):
        return (None, '')
    if 批在前:
        向 = 1 if _有('給我', 句們[甲.句][:甲.起]) else _多還是少(句們[甲.句], 甲)
        得 = 乙.值 - 向 * 甲.值
        return (str(得), f"{乙.值} {('−' if 向 > 0 else '+')} {甲.值}，倒推原來有幾個") if 向 and 得 >= 0 else (None, '')
    if 甲.值 == 乙.值 or (批們[0][0], 批們[0][3]) > (乙.句, 乙.起) or _多還是少(句們[甲.句], 甲) < 0:
        return (None, '')
    if _多還是少(句們[乙.句], 乙) and (not any((d['哪種'] == '其餘' for d in 語.取欄(基本.讀(句們[乙.句]), '用處')))):
        return (None, '')
    甲處, 乙處 = (_裝在哪(句們[甲.句]), _裝在哪(句們[乙.句]))
    if 甲處 and 乙處 and (not 甲處 & 乙處):
        return (None, '')
    批向 = _多還是少(空[批們[0][0]], SimpleNamespace(起=批們[0][3], 迄=批們[0][4]))
    if 批向 and 批向 * (乙.值 - 甲.值) < 0:
        return (None, '')
    return (str(abs(甲.值 - 乙.值)), f'{max(甲.值, 乙.值)} − {min(甲.值, 乙.值)}，就是沒說的那一批')

def 沒人拿走過(問行: list, 問的: set, 說過: set) -> str:
    import 移轉字
    import 螺旋語 as 語
    import 詞形
    向 = lambda w: (移轉字.動詞表().get(詞形.動詞原形(w) or w) or ('', ''))[1]
    被 = {r['號'] for r in 語.取欄(問行, '角') if r['角色'] == '受' and r['寫的'] == '被動' and (r['誰'] in 問的)}
    沒發生 = next((d['原字'].lower() for d in 語.取欄(問行, '動') if d['號'] in 被 and 向(d['原形']) == '失'), '')
    return '' if not 沒發生 or any(map(向, 說過)) else 沒發生
