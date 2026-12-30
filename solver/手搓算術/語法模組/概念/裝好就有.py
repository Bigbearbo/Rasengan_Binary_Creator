# -*- coding: utf-8 -*-
import re
import 詞形
import 載入
import 題文正規
_批 = '\\d+ (?:[a-z]+ )?(?P<裝%d>[a-z]+) (?:with|of) \\d+ (?:[a-z]+ ){1,3}?each'

def _在裝(動: str) -> bool:
    import 移轉字
    return 移轉字.得失(詞形.動詞原形(動) or 動) == '得' or 詞形.動詞原形(動) in {'fill', *載入.表('容量讀者.json')['分裝']} - {'divide', 'sort', 'group'}

def 換成有(題: str) -> str:
    if ' each' not in 題 or not 題.isascii():
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    式 = re.compile(f'(?P<誰>(?:The|An?) [a-z]+|[A-Z][a-z]+) (?P<動>[a-z]+) (?P<批>{_批 % 1}(?:,? and {_批 % 2})?)\\.')
    們 = [式.fullmatch(x) for x in 身]
    if not 們 or not all(們) or (not all((_在裝(m['動']) for m in 們))) or (len({詞形.動詞原形(m['動']) for m in 們}) != 1):
        return 題
    if len(們) == 1 and (not 們[0]['裝2']) or any((m['誰'] not in (們[0]['誰'], 'He', 'She', 'They', re.sub('^An? ', 'The ', 們[0]['誰'])) for m in 們[1:])):
        return 題
    誰 = re.sub('^An? ', 'The ', 們[0]['誰'])
    q = re.fullmatch(f'How many (?P<物>[a-z]+(?: [a-z]+)?) (?:(?:did|does|do) (?P<誰>{誰}|he|she|they|{誰.lower()}) (?P<動>[a-z]+)|(?P<是>are|were) there)(?P<尾> in all| in total| altogether)?\\?', 問)
    if not q or (q['動'] and q['動'] not in (詞形.動詞原形(們[0]['動']), 'use', 'have')):
        return 題
    有 = 'have' if 誰 == 'They' else 'has'
    return ' '.join([*(f"{m['誰']} {('have' if m['誰'] == 'They' else 有)} {m['批']}." for m in 們), f"How many {q['物']} {('do' if 誰 == 'They' else 'does')} {q['誰'] or (誰 if 誰[:4] != 'The ' else 誰.lower())} have{q['尾'] or ''}?"])
