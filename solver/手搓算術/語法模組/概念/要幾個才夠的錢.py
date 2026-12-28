# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
我 = '要幾個才夠的錢'
_錢 = '(?:\\$ ?(?P<元>\\d+(?:\\.\\d+)?)|(?P<元二>\\d+(?:\\.\\d+)?) dollars?\\b)'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: '(?:' + '|'.join(v) + ')' for k, v in 載入.表('概念/要幾個才夠的錢.json').items() if k != '說明'}

def _有(格: str, 文: str):
    return re.search(f'(?i)\\b{字表()[格]}\\b', 文)

def 讀(句: str, 底=None) -> list:
    import 先算再問
    import 拔問
    import 買進賣出
    import 螺旋語 as 語
    文, 找 = (' '.join(先算再問.句們(句)), 買進賣出.數在哪(句, 底))
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        return [] if re.search('\\d', 文) or not _有('問錢', 文) or _有('問別的', 文) else [語.行('求台錢', '', '')]
    們 = list(re.finditer(f'(?i){_錢}', 文))
    if not 們:
        return [語.行('背景句', '', '', ''), *_裝和共(文, 找)] if re.search('\\d', 文) else []
    if len(們) != 1 or _有('不碰', 文):
        return [語.行('不懂', 我, '不是單純一台多少錢', '')]
    元 = 們[0]['元'] or 們[0]['元二']
    段 = next((x for x in re.split('(?i),? and |, ', 文) if 們[0][0] in x))
    餘 = 文.replace(段, ' ', 1).strip(' ,.')
    餘 = re.sub('(?i)(?:,? and|,)\\s*$|^\\s*(?:and|,)\\s*', '', 餘).strip()
    幾個 = 價錢的東西(段, 餘, 們[0][0])
    租賣 = '賣' if _有('賣', 段) else '租' if _有('租', 段) else ''
    if not 幾個 or not 租賣 or re.search('\\d', 段.replace(們[0][0], '', 1)):
        return [語.行('不懂', 我, f'{們[0][0]} 是哪一種東西一個的價錢，看不出來', '')]
    return [*([語.行('背景句', 餘[:1].upper() + 餘[1:] + '.', '', ''), *_裝和共(餘, 找)] if re.search('\\d', 餘) else []), 語.行('每台價', 元, 幾個, 租賣, *找(元))]

def _裝和共(文: str, 找) -> list:
    import 螺旋語 as 語
    幹 = lambda w: __import__('詞形').幹(w.lower()) or w.lower()
    if (m := re.search(f"(?i)\\b(?:each|every|an?|one|1) (?P<容>[a-z]+) (?:can |will )?{字表()['裝']} (?:up to |exactly )?(?P<n>\\d+)\\b|\\b(?:in|into|in to) (?:[a-z]+ )?(?P<容二>[a-z]+) of (?P<n二>\\d+)(?: each)?\\b", 文)):
        n = m['n'] or m['n二']
        別 = re.findall('\\d+(?:\\.\\d+)?', 文.replace(m[0], ' ', 1))
        return [語.行('每裝', n, 幹(m['容'] or m['容二']), *找(n)), *(語.行('一共', x, *找(x)) for x in 別)]
    數們 = re.findall('(?<![\\w.])\\d+(?![\\w.%]|\\.\\d)', 文)
    return [語.行('一共', 數們[0], *找(數們[0]))] if len(數們) == len(re.findall('\\d+', 文)) == 1 else []

def 價錢的東西(段: str, 餘: str, 錢: str) -> str:
    後 = 段[段.index(錢) + len(錢):]
    if (m := re.match('(?i) ?(?:per|an?|for (?:each|every)|each|every) ([a-z]+)\\b', 後)):
        return m[1].lower()
    前 = 段[:段.index(錢)]
    m = re.search('(?i)\\b(?:each|every|an?|one|1) (?:full |[a-z]+ing )?([a-z]+) (?:is |are )?[a-z]+(?: for| at| to [a-z]+ for)? ?$', 前) or (re.match('(?i)^(?:it )?[a-z]+(?: for| at)? ?$', 前) and re.match('(?i)^(?:each|every|an?|one|1) ([a-z]+)\\b', 餘))
    return m[1].lower() if m else ''

def _多(w: str) -> str:
    return w[:-1] + 'ies' if re.search('[^aeiou]y$', w) else w + 'es' if re.search('(?:[sxz]|ch|sh)$', w) else w + 's'

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    from . import 字條
    不懂 = lambda 因: [語.行('不懂', 我, 因, '')]
    價們 = 語.取欄(行們, '每台價')
    if len(價們) != 1 or not 語.取(行們, '背景句'):
        return 不懂('一台多少錢要剛好說一次，也要說一共幾個、一個裝幾個')
    價, 多, 裝們, 共們 = (價們[0], _多(價們[0]['什麼']), 語.取欄(行們, '每裝'), 語.取欄(行們, '一共'))
    if len(裝們) != 1 or 裝們[0]['容器'] != (__import__('詞形').幹(價['什麼']) or 價['什麼']):
        return 不懂(f"沒說一個 {價['什麼']} 裝幾個")
    if len(共們) == 1 and len(語.取(行們, '背景句')) == 2 and (語.種類(行們[1]) == '一共'):
        一, 份 = (F(共們[0]['幾']), F(裝們[0]['幾']))
        幾 = 一 // 份 if 價['租賣'] == '賣' else -(-一 // 份)
        return [語.行('補好', '求台錢', str(幾 * F(價['多少'])), f"{幾}×{價['多少']}", 我)] if 幾 else 不懂('一個都裝不滿')
    幾, 因 = 字條.夾(我, 回條們).問(f'How many full {多} can be made?' if 價['租賣'] == '賣' else f'How many {多} are needed?', '讀者答')
    if 幾 is None or F(幾).denominator != 1:
        return 不懂(f"要幾個 {價['什麼']}，不知道：{因}")
    return [語.行('補好', '求台錢', str(F(幾) * F(價['多少'])), f"{幾}×{價['多少']}", 我)]

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
