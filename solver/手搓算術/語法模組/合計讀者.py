# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 概念詞
import 詞形
from 讀者寫行 import 一句
_合 = 'altogether|all together|together|in total|in all|combined|between them'
_起 = 'at first|originally|initially|to start with|to begin with|at the (?:start|beginning)|in the beginning'
_今 = 'now|left|still|currently'
_者 = '(?:(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+|[Tt]he (?!two\\b|three\\b)[a-z]+(?: [a-z]+)?)'
_者們 = f'{_者}(?:(?:, and |, | and ){_者})*'
_不是物 = '(?!(?:and|or|in|at|now|left|still|than|together|altogether|combined|between|originally|initially|currently|to|all|more|fewer|less|of|times|percent|each|for|on|with|from|as)\\b)'
_物 = f'{_不是物}[a-z]+(?:-[a-z]+)*(?: (?:of )?{_不是物}[a-z]+(?:-[a-z]+)*){{0,2}}'
_非人 = {'There', 'They', 'He', 'She', 'It', 'We', 'You', 'Both', 'Each', 'Together', 'Altogether', 'All', 'If', 'When', 'After', 'Before', 'Then', 'Now', 'Only', 'Even', 'Neither', 'Either', 'Only'}

@lru_cache(maxsize=1)
def _有() -> str:
    詞 = {' '.join([f, *w.split()[1:]]) for w in 概念詞.說法('量·持有動詞') for f in {w.split()[0], *概念詞.詞形(w.split()[0])} if not f.endswith('ing')}
    return '|'.join(sorted(詞, key=len, reverse=True))

def _列(句: str, 起: int, 迄: int) -> list:
    出 = []
    for m in re.finditer('(?:, and |, | and )', 句[起:迄] + ', '):
        出.append((起 + (出[-1][2] if 出 else 0), 起 + m.start(), m.end()))
    return [(a, b) for a, b, _ in 出]

def 讀(句: str) -> list:
    筆 = 一句(句, '合計讀者')
    依 = tuple((d for d in 筆.數 if d.字 == 'all' and re.search('(?i)\\b(?:in|all) $|^$', 句[:d.位])))
    數們 = [d for d in 筆.數 if d not in 依]
    if len(數們) != 1 or 數們[0].值 is None:
        return []
    數 = 數們[0]
    前 = re.match(f'(?i:(?P<前>{_合}|{_起}|{_今}),? )', 句)
    首 = 前.end() if 前 else 0
    m = re.compile(f'(?:(?P<誰>{_者們}) (?:(?P<副>now|still|originally|initially|together|combined|altogether) )?(?:{_有()}) (?P<副二>now )?|(?P<那裡>[Tt]here (?:are|were) (?:now )?))(?P<總>a total of )?').match(句, 首)
    if not m or m.end() != 數.位:
        return []
    起 = 數.位 + len(數.字)
    n = re.match(f'(?: (?P<物>{_物}(?:(?:, and |, | and ){_物})*))?(?P<尾>(?:,? (?:{_合}|{_起}|{_今}))*)\\.?$', 句[起:])
    if not n or bool(n['物']) == 數.字.startswith('$'):
        return []
    字們 = ' '.join((x for x in (前 and 前['前'], m['副'], m['副二'], m['那裡'], n['尾']) if x)).lower()
    if not (m['總'] or re.search(f'\\b(?:{_合})\\b', 字們)):
        return []
    物們 = _列(句, 起 + n.start('物'), 起 + n.end('物')) if n['物'] else [(數.位, 數.位 + 1)]
    if ' ' in 句[slice(*物們[-1])] and any((詞形.幹(句[a:b].split()[-1]) in (None, 句[a:b].split()[-1]) for a, b in 物們[:-1])):
        return []
    誰們 = ['外'] if m['那裡'] else [筆.名(*x) for x in _列(句, *m.span('誰'))]
    if any((getattr(x, '字', '') in _非人 for x in 誰們)) or len(誰們) * len(物們) < 2:
        return []
    if len({getattr(x, '字', x) for x in 誰們}) < len(誰們):
        return []
    初, 今 = (re.search(f'\\b(?:{_起})\\b', 字們), re.search(f'\\b(?:{_今})\\b', 字們))
    if 初 and 今:
        return 筆.不懂('時間')
    筆.寫('加總', 數, [(誰, 筆.名(*物)) for 誰 in 誰們 for 物 in 物們], 角色='合計', 時='起初' if 初 else '現在' if 今 else '沒說', 依=依)
    筆.用到('合計、時候', 0, 首)
    筆.用到('合計、有', m.end('那裡') if m['那裡'] else m.end('誰'), 數.位)
    筆.用到('合計、時候', 起 + n.start('尾'), 起 + n.end('尾'))
    return 筆.行們
讀.__name__ = '合計讀者'
