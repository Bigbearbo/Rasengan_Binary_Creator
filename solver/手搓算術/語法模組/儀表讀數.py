# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 拔問
import 題文正規
_數 = '\\d(?:[\\d,]*\\d)?(?:\\.\\d+)?'
_單 = '(?!(?:on|at|in|by|before|after|when|and|the|of|more|people were)\\b)(?:(?:cubic|square) )?[a-z]+(?:-hours)?'
_時 = ',? (?:on|at|in|by|before|after|when|between|during|from|over|that|this|since|yesterday|today|now|then|later|initially|originally|last|the)\\b(?:[^.?]|\\.\\d)*'

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(8)
def _式(格: str) -> tuple:
    表 = _表()
    串 = lambda 們: '|'.join((re.escape(w) for w in sorted(們, key=len, reverse=True)))
    誰 = '(?:the|his|her|a) [a-z]+|he|she|it|they|[A-Z][a-z]+'
    出 = []
    for s in 表[格]:
        for k, v in {'{命}': '(?i:' + '|'.join(拔問.命令詞()) + ')', '{單}': _單, '{數}': _數, '{時}': _時, '{時尾}': _時.lstrip(',? '), '{誰}': 誰, '{誰大}': '(?:The|His|Her) [a-z]+|He|She|It|They|[A-Z][a-z]+', **{'{' + k + '}': 串(表[k]) for k in ('表', '用掉', '走', '進來的')}}.items():
            s = s.replace(k, v)
        出.append(re.compile(s + '[.?]'))
    return tuple(出)

@lru_cache(1)
def _讀式() -> tuple:
    表 = _表()
    串 = lambda 們: '|'.join((re.escape(w) for w in sorted(們, key=len, reverse=True)))
    前 = '(?:(?:By|On|After|At|In|Before|When|Later|Then|Now|The next)\\b[^,.]*?,? )?'
    主 = f"(?:(?:An?|The|the|His|his|Her|her|[A-Z][a-z]+'s) (?:[a-z]+'s )?(?:[a-z]+ ){{0,2}}?(?P<表>{串(表['表'])})|[Ii]t)"
    一 = re.compile(f"{前}{主} (?:{串(表['讀'])}) (?P<甲>{_數})(?: (?P<單>{_單}))?(?P<時>{_時})?\\.")
    二 = re.compile(f"(?P<時一>{_時}?),? (?:and|but|and then) (?:(?:by|on|after|at|in)\\b[^,.\\d]*,? )?(?:it )?(?:(?:{串(表['讀'])}) )?(?P<乙>{_數})(?: (?P<單二>{_單}))?(?P<時二>{_時})?")
    return (一, 二)

def _讀到(句: str):
    一, 二 = _讀式()
    if not (m := 一.fullmatch(句)):
        return []
    尾, 出 = (m['時'] or '', [(m['表'] or '', m['甲'], m['單'] or '')])
    if (後 := (二.fullmatch(尾) or 二.fullmatch(' ' + 尾.strip()))):
        出.append((m['表'] or '', 後['乙'], 後['單二'] or ''))
        尾 = f"{後['時一'] or ''}{後['時二'] or ''}"
    return [] if re.search(f"\\b{_數}\\b(?! ?(?:[AP]M|a\\.m|p\\.m|o'clock))", re.sub('\\b(?:January|February|March|April|May|June|July|August|September|October|November|December|Day|Week|week|day) \\d+', '', 尾)) else 出

def _有(數: str, 單: str) -> str:
    import 詞形
    return f'There was 1 {詞形.幹(單) or 單}' if 數 == '1' else f'There were {數} {單}'

def 照題(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    表 = _表()
    if not 1 <= len(身) <= 3 or not re.search(f"\\b(?:{'|'.join(表['表'])})\\b", 題):
        return 題
    讀們, 間 = ([], None)
    for 句 in 身:
        if (讀 := _讀到(句)):
            讀們 += 讀
        elif 間 is None and 讀們 and (m := next((m for s in _式('中間') if (m := s.fullmatch(句))), None)):
            間 = m
        elif re.search('\\d', 句):
            return 題
    器們 = {器 for 器, _, _ in 讀們 if 器}
    import 詞形
    單們 = sorted([單 for _, _, 單 in 讀們 if 單] + ([間['單']] if 間 else []), key=len, reverse=True)
    if len(器們) != 1 or len({詞形.幹(單) or 單 for 單 in 單們}) > 1:
        return 題
    器 = 器們.pop()
    值 = [float(數.replace(',', '')) for _, 數, _ in 讀們]
    if len(讀們) == 2 and (not 間) and (值[0] < 值[1]) and (m := next((m for s in _式('問中間') if (m := s.fullmatch(問))), None)):
        問的 = m.groupdict().get('單') or ''
        單 = 單們[0] if 單們 else 問的 or 表['沒寫單位'].get(器, 'units')
        if 單.split()[0] in ('cubic', 'square'):
            if 問的 not in ('', 單):
                return 題
            單 = 問的 = 'units'
        return f'{_有(讀們[0][1], 單)} in the {器}. Some more {單} were added. Now there are {讀們[1][1]} {單} in the {器}. How many {問的 or 單} were added?'
    if len(讀們) == 1 and 間 and any((s.fullmatch(問) for s in _式('問後面'))):
        單 = 單們[0]
        return f"{_有(讀們[0][1], 單)} in the {器}. {間['量']} more {間['單']} {('was' if 間['量'] == '1' else 'were')} added. How many {(單 if 單.endswith('s') else 單 + 's')} are in the {器} now?"
    return 題
