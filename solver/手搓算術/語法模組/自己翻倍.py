# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
_詞 = json.loads((Path(__file__).resolve().parent / '自己翻倍.json').read_text(encoding='utf-8'))

def _或(詞們) -> str:
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True) if w)) + ')'
_主 = '(?P<主>(?:(?:Then|Later|Next|Now|After that|The next day),? )?(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|(?:The|the|A|An|His|Her|Their) [a-z]+(?: [a-z]+)?))'
_主詞 = '(?:he|she|they|it|[A-Z][a-z]+|the [a-z]+)'
_副 = f"(?: {_或(_詞['副詞'])})?"

@lru_cache(maxsize=1)
def _倍變() -> dict:
    import 概念詞
    return {w: F(k) for w, k in 概念詞.值表('吸附·倍變', '倍').items() if not w.endswith('ing')}

@lru_cache(maxsize=1)
def _式們():
    動 = f'(?P<動>{_或(_倍變())})'
    數目 = f"the {_或(_詞['數目'])} of "
    物 = '(?P<物>(?:[A-Za-z-]+ ){0,2}?[A-Za-z]+)'
    有 = f"(?: (?:that )?{_主詞} (?:has|had|have|owns|owned)(?: {_或(_詞['還有'])})?)"
    翻 = re.compile(f"^{_主}{_副} (?:{動} (?:{數目}(?:(?:his|her|its|their|the) )?{物}{有}|{數目}(?:his|her|its|their) (?P<物三>(?:[A-Za-z-]+ )?[A-Za-z]+)|(?:his|her|its|their) (?:{_或(_詞['數目'])} of )?(?P<物二>(?:[A-Za-z-]+ )?[A-Za-z]+))|cuts? (?:his|her|its|their) (?P<物半>{_或(_詞['總稱'])}) (?P<半>in half))(?P<尾>.*?)[.!]?$")
    又 = re.compile(f'^{_主}{_副} (?P<得失>[a-z]+(?: (?:up|away|out|off))?) (?P<倍>twice|double|triple|half|(?:\\d+|[a-z]+) times)? ?as (?:many|much)(?: (?P<物>(?:[A-Za-z-]+ )??[A-Za-z]+))? as (?P<誰>{_主詞}) (?:(?:still )?(?:has|had|have) (?:left|remaining)|still (?:has|had|have))(?P<尾>.*?)[.!]?$')
    return (翻, 又)

@lru_cache(maxsize=1)
def _先翻倍再說():
    import 概念詞
    return re.compile(f"(?i)\\bafter {_或((w for w in 概念詞.值表('吸附·倍變', '倍') if w.endswith('ing')))} (?:his|her|its|their|the)\\b")

def 是(句: str) -> bool:
    return any((式.match(句.strip()) for 式 in _式們()))

def _尾可略(尾: str) -> bool:
    return 尾.strip(' ,').lower() in _詞['尾可略']

def _倍數(字) -> F | None:
    import 每句出事實
    if not 字:
        return F(1)
    字 = 字.lower()
    if 字.endswith(' times'):
        n = 字[:-6]
        import 數詞
        v = int(n) if n.isdigit() else 數詞.整數詞(百=False, 打=False).items() and dict(數詞.整數詞(百=False, 打=False)).get(n)
        return F(v) if v else None
    return 每句出事實._倍字們().get(字)

def 照題(題: str) -> str:
    if not re.search(f'(?i)\\b(?:{_或(_倍變())}|cuts?|as)\\b', 題):
        return 題
    import 句子成分
    import 詞形
    import 題文正規
    出 = []
    for s in 題文正規.切句(題):
        m = None if s.strip().endswith('?') else re.match('^(.+?),? (?:and|but)(?P<時> then| now| later)? (?P<後>.+)$', s.strip())
        前 = m and next((k for 式 in _式們() if (k := 式.match(m[1])) and _尾可略(k['尾'])), None)
        if not 前:
            出.append(s)
            continue
        後 = m['後']
        頭 = 後.split()[0].rstrip(',')
        時 = (m['時'] or '').strip()
        if 頭 in ('now', 'then', 'later'):
            時, 後 = (頭, 後[len(頭):].strip())
            頭 = 後.split()[0] if 後 else ''
        主 = re.sub('^(?:Then|Later|Next|Now|After that|The next day),? ', '', 前['主'])
        if not re.fullmatch('(?i)he|she|they|it', 頭) and (not 句子成分.是人名(頭, 題)):
            if not 詞形.動詞原形(頭) and 頭 not in ('has', 'had', 'have'):
                出.append(s)
                continue
            主 = 主 if 主[0].isupper() and ' ' not in 主 and (主.lower() not in ('he', 'she', 'they', 'it')) else 主[0].lower() + 主[1:]
            後 = f'{主} {後}'
        後 = f'{時.capitalize()} {後}' if 時 else 後[0].upper() + 後[1:]
        出 += [m[1].rstrip(',') + '.', 後]
    return ' '.join(出)

def _帳上的物(讀者, 主, 片, 總稱可) -> str | None:
    物 = 讀者.物名(片)
    if (主, 物) in 讀者.見:
        return 物
    有 = sorted({o for p, o in 讀者.見 if p == 主})
    return 有[0] if 總稱可 and len(有) == 1 and (片.split()[-1].lower() in _詞['總稱']) else None

def _寫(讀者, 句, 主, 物, 倍: F, s: str):
    讀者.t += 1
    ID = f'S{句}.{len(讀者.簿.事實) + 1}'
    人 = 讀者.簿.人號(主)
    讀者.簿.事實.append(('取分', ID, 讀者.t, '外', 人, 讀者.簿.物號(物), 倍 - 1) if 倍 > 1 else ('取分', ID, 讀者.t, 人, '外', 讀者.簿.物號(物), 1 - 倍))
    讀者.簿.行角色[ID] = f'''角色=取分 句{句} "{s.rstrip('.')}"'''
    讀者.物最近 = 物

def 讀(讀者, 句: int, s: str):
    翻, 又 = _式們()
    if (m := 翻.match(s)):
        主 = 讀者.主(m['主'])
        片 = m['物'] or m['物二'] or m['物三'] or m['物半']
        物 = 主 and _帳上的物(讀者, 主, 片, True)
        if not 物:
            return '不歸'
        if not _尾可略(m['尾']):
            return f"【漏讀】翻倍句後面還有話沒讀：{m['尾'].strip()}"
        _寫(讀者, 句, 主, 物, F(1, 2) if m['半'] else _倍變()[m['動'].lower()], s)
        return None
    if (m := 又.match(s)):
        import 每句出事實
        向, k = (每句出事實._方向().get(m['得失'].lower()), _倍數(m['倍']))
        主 = 讀者.主(m['主'])
        if not 向 or not k or (not 主):
            return '【漏讀】「剩下的幾倍」：得還是失、幾倍看不出來'
        if 讀者.主(m['誰'], 受=True) != 主:
            return '【漏讀】「剩下的幾倍」：剩下的是別人的'
        物 = _帳上的物(讀者, 主, m['物'], False) if m['物'] else 讀者.物最近 if (主, 讀者.物最近) in 讀者.見 else None
        if not 物 or not _尾可略(m['尾']) or (向 == '失' and k > 1):
            return '【漏讀】「剩下的幾倍」：是哪一種東西看不出來'
        _寫(讀者, 句, 主, 物, 1 + k if 向 == '得' else 1 - k, s)
        return None
    return '不歸'

def _翻的是代名詞(句們: list, 表: str) -> str:
    if any((w in 表 for w in ('取分(', '變倍', ' 倍 ', '比較('))):
        return ''
    from 概念 import 行成事實
    for s in 句們:
        if not re.search('(?i)\\b(?:them|it|that|these|those)\\b', s):
            continue
        料 = 行成事實._料(s)
        if any((d['型'] == '倍' and d['量'] in 料.代 for d in 料.桌.取('升降'))):
            return s
    return ''

def 沒進表(題: str, 表: str) -> str:
    import 每句出事實
    import 題文正規
    句們 = 題文正規.切句(照題(題))
    if (後 := next((x for x in 句們[:-1] if _先翻倍再說().search(x)), None)):
        return '' if '取分(' in 表 or '變倍' in 表 else 後
    if (漏 := _翻的是代名詞(句們[:-1], 表)):
        return 漏
    if len(句們) < 2 or not any((是(s) for s in 句們[:-1])):
        return ''
    問 = {每句出事實._幹(w) for w in re.findall('[a-z]+', 句們[-1].lower())}
    得, 失 = (bool(re.search('(?m)^t\\d+ 取分\\(外 -> ', 表)), bool(re.search('(?m)^t\\d+ 取分\\([^,)]* -> 外,', 表)))
    名們 = ' '.join(re.findall('(?m)^名 (.+?) ;', 表)).lower()
    翻, 又 = _式們()
    for s in 句們[:-1]:
        if (m := 翻.match(s)):
            片 = (m['物'] or m['物二'] or m['物三'] or m['物半']).split()[-1].lower()
            有 = 失 if m['半'] or _倍變()[m['動'].lower()] < 1 else 得
            相干 = 片 in _詞['總稱'] or 每句出事實._幹(片) in 問
        elif (m := 又.match(s)):
            有 = 失 if 每句出事實._方向().get(m['得失'].lower()) == '失' else 得
            相干 = not m['物'] or 每句出事實._幹(m['物'].split()[-1]) in 問
        else:
            continue
        別人 = re.search('\\b(?:[Hh]is|[Hh]er|[Tt]heir) ([a-z]+)$', m['主'])
        if 相干 and (not 有 or (別人 and 別人[1] not in 名們)):
            return s
    return ''
自測例 = [('Leo had 15 cards. He doubled his cards and bought 8 more cards. How many cards does Leo have now?', 38), ('A library had 60 books. It doubled its books and lent out 15 books. How many books are in the library now?', 105), ('Tom had 80 dollars. He halved his money and spent 15 dollars. How much money does Tom have left?', 25), ('Nora has 7 shells. She triples the number of shells she has. How many shells does Nora have now?', 21), ('Leo had some books. He tripled his books and now has 27 books. How many books did he have at first?', 9), ('Mia had some cookies. She cut her supply in half and now has 12 cookies. How many cookies did she have at first?', 24), ('A store had 40 hats. It sold 10 hats and then received twice as many hats as it had left. How many hats does it have now?', 90), ('Leo had 50 dollars. He spent 10 dollars and then earned half as much as he had left. How much money does Leo have now?', 60), ('Leo had 15 cards. He doubled his score in a game and bought 8 more cards. How many cards does Leo have now?', 23), ('Leo had 15 cards. He wants to double his cards. How many cards does Leo have now?', 15), ('Leo had 15 cards. His sister doubled her cards. How many cards does Leo have now?', None), ('Leo had 15 cards. He bought twice as many cards as he had. How many cards does Leo have now?', 45)]
if __name__ == '__main__':
    import 指揮前置
    壞 = 0
    for 題, 標 in 自測例:
        r = 指揮前置.事實表答(題)
        答 = r.get('答') if r.get('判') == '答' else None
        好 = str(答) == str(標)
        壞 += not 好
        print('過' if 好 else '紅', 答, 標, r.get('因') or '', 題, sep='｜')
    print(f'{len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(bool(壞))
