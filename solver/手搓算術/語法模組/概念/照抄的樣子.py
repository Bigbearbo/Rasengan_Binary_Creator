# -*- coding: utf-8 -*-
import re
import 數詞
import 詞形
import 題文正規
_問 = re.compile("(?i)^(?P<頭>(?:and |so )?(?:how many(?: of the)?|what (?:fraction|percent|percentage|part) of the)) (?P<物>[a-z-]+(?: [a-z-]+)??) (?:(?:do|did|does)(?P<非> not|n't)? |(?:will|would) )?(?P<做>[a-z]+)(?P<餘>(?: [A-Za-z0-9'-]+)*)\\?$")
_不是樣子 = {'left', 'more', 'total', 'all', 'altogether', 'now', 'remain'}

def _原(w: str) -> str:
    return 'be' if (w := w.lower()) in ('is', 'are', 'was', 'were') else 詞形.動詞原形(w) or w

def 照題(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = _問.match(問)
    from 基本.查 import 用處的字
    if not 身 or not m or ' red' in 題 or {w.lower() for w in 問.rstrip('?').split()} & {*用處的字('每一個'), *_不是樣子}:
        return 題
    詞 = f"{m['做']}{m['餘']}".split()
    for 物, 做, 餘 in ((m['物'], 詞[0], 詞[1:]), (f"{m['物']} {詞[0]}", *(詞[1:2] or ['']), 詞[2:])):
        if not 做 or (not 詞形.查動詞(做) and _原(做) not in ('do', 'have')) or _原(做) == 'be' or (_原(做) in ('do', 'have') and (not 餘)):
            continue
        末 = 物.split()[-1]
        式 = re.compile(f"\\b(?P<幾>\\d+|[a-z]+) (?P<群>of (?:them|(?:the|these|those|his|her|their) (?:[a-z-]+ )?{末})|(?:[a-z-]+ )?{末}) (?P<做>[a-z]+){re.escape(''.join((' ' + w for w in 餘)))}(?=[.,]|$| and \\d)", re.I)
        中 = [(i, x) for i, 句 in enumerate(身) for x in 式.finditer(句) if _原(x['做']) == _原(做) and (x['幾'].isdigit() or x['幾'].lower() in {*數詞.個, 'none', 'all'})]
        if len(中) == 1:
            i, x = 中[0]
            if not x['群'].lower().startswith('of ') and 末 not in ' '.join([*身[:i], 身[i][:x.start()]]):
                return 題
            身[i] = f"{身[i][:x.start()]}{x['幾']} {x['群']} are red{身[i][x.end():]}"
            return ' '.join([*身, f"{m['頭']} {物} are {('not ' if m['非'] else '')}red?"])
    return 題
