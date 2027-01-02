# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_最多幾行 = 24

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

def _同(甲: str, 乙: str) -> bool:
    import 詞形
    return (詞形.幹(甲) or 甲) == (詞形.幹(乙) or 乙)

def _是做過的(前: str) -> bool:
    import 詞形
    m = re.search('(?i)\\b(?:has|have|had) (?:(?:already|just|only|so far) )*([a-z]+)(?: (?:already|only|the|his|her))* $', 前)
    return bool(m) and m[1].lower() not in ('had', 'got') and bool(詞形.查動詞(m[1].lower()))

def _聽(身: str) -> dict | None:
    import 到那麼多
    每 = f"(?:\\b(?:per|{字式('每一個')}|an?) {到那麼多.時段式()}\\b|\\b(?P<ly>daily|hourly|weekly|monthly)\\b)"
    出 = {'有': [], '用': [], '幾': {}, '單': set(), '時': set(), '質': set()}
    for 句 in re.split('(?<=[a-z\\d])[.;] ', 身.rstrip(' .') + '. '):
        帶頭 = re.match(f'(?i){每},? ', 句)
        主 = re.match('(?i)(?P<每>each|every) (?P<誰>[a-z ]+?) [a-z]+ (?=\\d)', 句)
        群 = re.match('(?i)(?:the |his |her )?(?P<幾>\\d+) (?P<誰>[a-z ]+?) (?:each|every) [a-z]+ (?=\\d)', 句)
        for m in re.finditer('(?<![\\w.])(?P<數>\\d[\\d,]*(?:\\.\\d+)?)(?: (?P<一>[a-z]+)(?: of (?P<質>(?!the\\b|his\\b|her\\b|its\\b)[a-z]+))?)?(?![\\d/%:])', 句):
            寫, 一 = (m['數'].replace(',', ''), m['一'] or '')
            if 群 and m.start() == 群.start('幾'):
                出['幾'][群['誰'].split()[-1]] = 寫
                continue
            if not 一:
                return None
            後 = 句[m.end():]
            段尾 = re.search('(?i),? (?:and|but|while) (?=[^,]*\\d)|, (?=[^,]*\\d)', 後)
            if (是每 := (帶頭 or re.search(f'(?i){每}', 後[:段尾.start()] if 段尾 else 後))):
                時 = 是每['時'] or {'daily': 'day', 'hourly': 'hour', 'weekly': 'week', 'monthly': 'month'}[是每['ly'].lower()]
                if 到那麼多.往哪(句[:m.start()]) > 0 and (not re.search('(?i)\\bneeds?\\b', 句[:m.start()])):
                    return None
                出['用'].append((寫, 主['誰'].split()[-1] if 主 else 群['誰'].split()[-1] if 群 else ''))
                出['時'].add(時.lower())
            elif _是做過的(句[:m.start()]):
                return None
            elif _有('有的', 句[:m.start()]) or re.match('(?i)[A-Z][a-z]+ gives [A-Z]', 句):
                出['有'].append((寫, 一))
                if m['質']:
                    出['質'].add(m['質'])
                continue
            else:
                return None
            出['單'].add(一)
            if m['質']:
                出['質'].add(m['質'])
    return 出

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff%:$]', 題) or not re.search('(?i)\\bhow (?:many (?:second|minute|hour|day|week|month|year)s|long)\\b', 題):
        return 題
    import 到那麼多
    import 換成問的單位
    import 長方水箱
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    if not 句 or not 問.endswith('?'):
        return 題
    身, 問 = (換成問的單位.寫全(長方水箱.寫成數(x)) for x in ('. '.join((x.rstrip('. ') for x in 句)) + '.', 問))
    帶 = re.search('(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?) (?:[a-z]+ of )?([a-z]+)', 問)
    到沒有, 用得完 = (_有('用到沒有', 問), _有('用得完', 問))
    if not (到沒有 or 用得完) or _有('水箱', 身) or _有('看不懂', 身) or _有('看不懂', re.sub('(?i)\\buntil\\b', '', 問)) or (len(re.findall('(?<![\\w.])\\d', 問)) > 1):
        return 題
    if 帶 and (多 := re.search('(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?) ([a-z]+)', 問)):
        if (前 := re.search(f'(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?) {多[2]}\\b(?![^.]*\\b(?:per|every|each|an?) {到那麼多.時段式()}\\b)', 身)):
            if 前[1] != 多[1]:
                return 題
        else:
            身 += f' There are {多[1]} {多[2]}.'
    誰的 = {m[1].lower() for x in 題文正規.切句(re.sub(' and (?=(?:an?|the|[A-Z][a-z]+) [a-z ]*(?:has|have|had) \\d)', '. ', 身)) if (m := re.match("(?:The |An? |the |an? )?([A-Za-z]+)(?:'s [a-z]+)? (?:has|have|had|gets?|got|receives?|received|buys?|bought|contains?) (?=.*\\d)", x)) and m[1] not in ('There', 'It', 'He', 'She', 'They')}
    if len(誰的) > 1:
        return 題
    聽 = _聽(身)
    if not 聽 or not 聽['用'] or (not 聽['有']) or (len(聽['單']) != 1) or (len(聽['時']) != 1) or (len(聽['質']) > 1):
        return 題
    單, 時 = (聽['單'].pop(), 聽['時'].pop())
    問時 = re.search('(?i)\\bhow many (second|minute|hour|day|week|month|year)s\\b', 問)
    if 問時 and 問時[1].lower() != 時:
        return 題
    手上 = [n for n, 名 in 聽['有'] if _同(名, 單)]
    for n, 名 in 聽['有']:
        if not _同(名, 單):
            聽['幾'][名] = n
    行們, 用過 = ([], set())
    for 多, 誰 in 聽['用']:
        幾 = [(名, n) for 名, n in 聽['幾'].items() if 誰 and _同(名, 誰)]
        if 誰 and len(幾) != 1 or (幾 and '.' in 幾[0][1]):
            return 題
        用過 |= {名 for 名, _ in 幾}
        行們 += [多] * (int(幾[0][1]) if 幾 else 1)
    if not 手上 or len(行們) > _最多幾行 or {*聽['幾']} - 用過:
        return 題
    次 = sum(map(F, 手上)) / sum(map(F, 行們))
    if 次.denominator != 1 and (not 到沒有 or (用得完 and 用得完[0].lower() != 'can') or _量得到(單)):
        return 題
    時 = 到那麼多.數日子(時)
    頭 = f'Tom has {手上[0]} points. ' + ''.join((f'Tom gets {n} points. ' for n in 手上[1:]))
    return 頭 + ''.join((f'Tom loses {n} points every {時}. ' for n in 行們)) + f'How many {時}s does Tom need to have 0 points?'

def _量得到(單: str) -> bool:
    import 單位換算
    return bool(單位換算.單位(單))
