# -*- coding: utf-8 -*-
import re
import 數詞
from 基本.查 import 字式
_數 = '(?:\\d[\\d,.]*|' + '|'.join(sorted(數詞.個, key=len, reverse=True)) + ')'
_時 = f"{_數} (?:more )?{字式('一段時間')}s?"
_要 = '(?:(?:still )?(?:needs?|needed|has|have|had|wants?|wanted|plans?|planned|hopes?|is supposed|are supposed) to|must)'
_要做 = re.compile(f"^(?P<誰>[A-Z][\\w' ]*?) {_要} (?P<動>[a-z]+) (?P<數>{_數}) (?P<物>[a-z]+(?: [a-z]+)?)\\b")
_先說時 = re.compile(f'^(?:After|At the end of) (?:[a-z]+ing (?:for )?)?(?P<時>{_時}),? (?P<問>how .+)\\?$')
_後說時 = f'(?P<時> (?:after|at the end of) (?:[a-z]+ing (?:for )?)?{_時})?'
_代 = f"(?:{字式('做事的代名詞')}|the [a-z]+|[A-Z][a-z]+)"
_問們 = [re.compile(f'^How many (?:more )?(?P<物>[a-z]+(?: [a-z]+)?) {身}{_後說時}\\?$') for 身 in ('(?:are|will be) (?:still )?left(?: to (?P<動>[a-z]+))?', '(?:still )?remain(?: to be [a-z]+)?', '(?:are|will be) remaining(?: to (?P<動>[a-z]+))?', f'(?:does|do|did|will|would) {_代} (?:still )?(?:have left|have remaining)(?: to (?P<動>[a-z]+))?', f'(?:does|do|did|will|would) {_代} (?:still )?(?:need|have) (?:left )?to (?P<動>[a-z]+)', f'must {_代} (?:still )?(?P<動>[a-z]+)', f'(?:does|do|will) {_代} (?:still )?need(?= (?:after|at the end of) )')]

def _單數(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

def 時間放後面(問: str) -> str:
    m = _先說時.match(問)
    return f"{m['問'][0].upper()}{m['問'][1:]} after {m['時']}?" if m and (not re.search('\\b(?:after|before|when|if)\\b', m['問'])) else 問

def 照題(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    換 = 時間放後面(問)
    們 = [m for s in 身 if (m := _要做.match(s))]
    if len(們) == 1 and (q := next((m for 式 in _問們 if (m := 式.match(換))), None)):
        要 = 們[0]
        同樣 = _單數(q['物'].split()[-1]) in {_單數(w) for w in 要['物'].split()}
        動 = q.groupdict().get('動') or 要['動']
        手上 = any((re.search(f"\\b(?:has|have|had) (?:already )?{_數} (?:[a-z]+ )?{re.escape(q['物'].split()[-1])}", s) for s in 身))
        if 同樣 and 動 == 要['動'] and (not (手上 and (not q.groupdict().get('動')))):
            換 = f"How many {q['物']} are left to {動}{q['時'] or ''}?"
            身 = [re.sub('(?<=[a-z]) already (?=[a-z]+ed |[a-z]+ )| so far(?=\\.)', lambda m: ' ' if 'already' in m[0] else '', s) for s in 身]
    新 = ' '.join([*身, 換])
    return 新 if 新 != ' '.join(題文正規.切句(題)) else 題
