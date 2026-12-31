# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 數詞
import 詞形
import 題文正規

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(1)
def _式() -> tuple:
    表 = _表()
    串 = lambda 們: '|'.join((re.escape(w) for w in sorted(們, key=len, reverse=True)))
    數 = '|'.join(sorted(數詞.整數詞(百=False, 打=False), key=len, reverse=True))
    幾 = f"(?P<幾>\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?|(?i:{數})\\b|(?:{串(表['幾分之一'])})\\b)"
    動 = '|'.join((f'(?P<{k}>{串(v)})' for k, v in 表['動'].items()))
    掛 = re.compile(f'\\b(?P<容>[a-z]+s)(?P<逗>,)?(?: (?:that|which))?(?P<每前> each)? (?:{動}) {幾}(?P<物>(?: (?!each\\b|and\\b|in\\b|into\\b|for\\b)[a-z]+){{0,3}}?)(?P<每後> each| apiece)?(?P<尾>,? (?:and|then) .*|\\.)$')
    小 = re.compile(f"\\b(?P<介>{串(表['裝進去'])}) (?:an? )?(?P<大>\\d+(?:\\.\\d+)?|{串(表['大小字'])}|{數})[- ](?P<單>[A-Za-z]+?)s? (?P<容>{串(表['大小後面的東西'])})\\b(?P<尾>.*)$")
    return (掛, 小)

def _單位(字: str) -> bool:
    import 單位換算
    return bool(單位換算.單位(字))

def _主(句: str) -> str:
    m = re.match('(?:(An?|The) ([a-z]+(?: [a-z]+)??)|([A-Z][a-z]+)) (?=[a-z]+(?:s|ed|t)\\b)', 句)
    return '' if not m else m[3] or f'The {m[2]}'

def _拆一句(句: str, 掛著的: bool=True) -> list:
    掛, 小 = _式()
    if 掛著的 and (m := 掛.search(句)):
        動 = next((k for k in _表()['動'] if m[k]))
        進 = bool(re.search(f"\\b(?:{'|'.join(_表()['裝進去'])}) $", 句[:m.start()]))
        if m[動] in ('cost', 'hold', 'weigh', 'contain', 'carry') and 句[:m.start('容')] not in ('', 'The ') and (not m['逗']) and (not re.match(f"{m['容']} (?:that|which)\\b", m[0])):
            return [句]
        if not (m['每前'] or m['每後'] or (進 and 動 == 'holds')) or m['物'].split()[:1] == ['of'] or (動 == 'costs' and (not m['幾'].startswith('$')) and ('dollar' not in m['物'])):
            return [句]
        頭, 幾, 單 = (句[:m.end('容')], _表()['幾分之一'].get(m['幾'].lower(), m['幾']), 詞形.幹(m['容']) or m['容'])
        出 = [f'{頭}.', f"Each {單} {動} {幾}{m['物']}."]
        尾 = m['尾'].strip()
        if 尾 not in ('.', ''):
            後 = re.fullmatch(',? ?(?:and |then |and then )(?P<做>[a-z]+(?:s|ed|ew|old|ave|ook|ent|t) .+\\.)', 尾)
            if not 後 or not (主 := _主(句)):
                return [句]
            出.append(f"{主} {後['做']}")
        開 = '|'.join(_表()['打開'])
        if 動 == 'holds' and re.search(f" (?:{開}) \\d+|(?:{開}) [a-z]+ {m['容']}$", 出[0][:-1]):
            出[0] = re.sub(f" (?:{開}) (?=\\S+ {m['容']}\\.$)", ' has ', 出[0])
        return 出
    if (m := 小.search(句)) and (not re.search('\\d-[a-z]+ [a-z]+', 句[:m.start()])) and _單位(m['單']) and re.fullmatch('(?: each)?\\.', m['尾']):
        幾 = _表()['大小字'].get(m['大'], str(數詞.整數詞(百=False, 打=False).get(m['大'], m['大'])))
        頭 = f"{句[:m.end('介')]} {m['容']}."
        if (總 := re.fullmatch(f"(?P<多少>\\d[\\d.,]* .+?) (?:is|are|was|were) (?:{'|'.join(_表()['被裝'])}) {m['介']} {m['容']}\\.", 頭)):
            頭 = f"There are {總['多少']}."
        return [頭, f"Each {詞形.幹(m['容']) or m['容']} holds {幾} {m['單']}{('' if 幾 in ('1', 'half a') or '/' in 幾 or len(m['單']) < 3 else 's')}."]
    from 基本.查 import 變哪邊, 字式
    from 概念 import 價錢
    if 掛著的 and (m := re.fullmatch(f"(?P<頭>.+?\\d.+?),? with an? (?P<向>[a-z]+) of (?P<幾>\\d+(?:\\.\\d+)?) (?P<物>[a-z]+(?: [a-z]+)?) {字式('每一個')} (?P<格>[a-z]+)(?: (?:in|on|at) {字式('每一個')} (?P=格))?(?: {字式('往後')} {字式('指前面那個')})?(?: relative to the [a-z]+ (?P=格))?\\.", 句)) and (向 := ({'漲': '升', '跌': '降'}.get(價錢.向(m['向'], True), '') or {'變多': '升', '變少': '降'}.get(變哪邊(m['向']), ''))):
        比 = 'more' if 向 == '升' else 'fewer'
        return [f"{m['頭']}.", f"Each {m['格']} after has {m['幾']} {比} {m['物']} than the previous {m['格']}."]
    return [句]

def 分開寫(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    新 = [句 for 原 in 身 for 句 in _拆一句(原)]
    if 新 != 身 and (省 := re.match('How many (?=are|remain)', 問)) and (裡 := next((m[1] for 句 in 新 if (m := re.fullmatch('Each [a-z]+ holds \\S+ ([a-z]+)\\.', 句))), '')) and re.search(f'\\b{裡}\\b', 新[-1]) and (not 新[-1].startswith('Each ')):
        問 = f'{省[0]}{裡} {問[省.end():]}'
    return 題 if 新 == 身 or not 身 else ' '.join([*新, 問])

def 幾公斤裝(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    新 = [句 for 原 in 身 for 句 in _拆一句(原, 掛著的=False)]
    return 題 if 新 == 身 or not 身 else ' '.join([*新, 問])
