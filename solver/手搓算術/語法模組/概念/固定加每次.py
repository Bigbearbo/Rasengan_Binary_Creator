# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
我 = '固定加每次'
_錢 = re.compile('(?<![\\w.])(?:\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?)[- ]dollars?\\b)', re.I)

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: re.compile('(?i)\\b(?:' + '|'.join(v) + ')\\b') for k, v in 載入.表('概念/固定加每次.json').items() if k != '說明'}

def _單(w: str) -> str:
    import 詞形
    w = {'hr': 'hour', 'hrs': 'hour'}.get(w.lower(), w.lower())
    return 詞形.幹(w) or w

def _段們(文: str) -> list:
    出, 起 = ([], 0)
    for m in re.finditer('(?i),? (?:plus|and|but|while|for which|that|which|where) |, |; ', 文):
        if _錢.search(文, 起, m.start()) and _錢.search(文, m.end()):
            出.append((起, 文[起:m.start()]))
            起 = m.end()
    return [*出, (起, 文[起:])]

def _做好的(w: str) -> bool:
    import 詞形
    d = 詞形.查動詞(w)
    return bool(d) and w.endswith(('ed', 'ld', 'en')) and (d.get('原形') != w)

def _每什麼(段: str, m) -> str:
    from 基本.查 import 字式
    後 = re.match(f"(?i)(?: ?/ ?|[- ](?:[a-z]+ ){{0,3}}(?:per|for each|for every) |[- ](?:[a-z]+ )?(?:{字式('每一個')}|for (?:each|every)|an?) )([a-z]+)\\b", 段[m.end():])
    if 後:
        接 = re.match(' ([a-z]+)\\b(?! (?:and|plus)\\b)', 段[m.end() + 後.end():]) if _做好的(後[1]) else None
        return _單((接 or 後)[1])
    頭 = re.match(f"(?i)(?:{字式('每一個')}) ([a-z]+)\\b", 段.strip())
    return _單(頭[1]) if 頭 else ''

def _誰(句: str, 底, 問: bool) -> str:
    import 句子成分
    import 螺旋語 as 語
    人們 = [d for d in 語.取欄(底 or [], '詞') if d['型別'] == '人']
    屬 = {d['號'] for d in 語.取欄(底 or [], '角') if d['角色'] == '屬'}
    的 = [d['原形'].lower() for d in 人們 if d['號'] in 屬]
    名 = [d['原字'] for d in 人們 if 句子成分.是人名(d['原字'])]
    if 問:
        return 的[0] if 的 else 名[0] if len(set(名)) == 1 else ''
    頭 = min(人們, key=lambda d: int(d['位']), default=None)
    return '' if not 頭 or len(句[:int(頭['位'])].split()) > 1 else 頭['原形'].lower() if 頭['原形'].lower() in 的 else 頭['原字'] if 頭['原字'] in 名 else ''

def _這筆誰的(底, 位: int, 誰: str) -> str:
    import 句子成分
    import 螺旋語 as 語
    做的 = {d['誰'] for d in 語.取欄(底 or [], '角') if d['角色'] == '主'}
    們 = sorted(((int(d['位']), d['原字']) for d in 語.取欄(底 or [], '詞') if d['號'] in 做的 and d['型別'] == '人' and 句子成分.是人名(d['原字'])))
    return next((名 for p, 名 in reversed(們) if p < 位), 誰) if len({名 for _, 名 in 們}) > 1 else 誰

def _問存進來(文: str) -> bool:
    if re.search('\\b(?:he|she|they|[A-Z][a-z]+) deposit(?:ed)?\\b', 文):
        return True
    return bool(re.search('(?i)\\b(?:he|she|they|[A-Z][a-z]+) (?:to )?(?:save|earn|make|get|collect|receive)\\b', 文) or re.search('(?i)\\btake (?:him|her|them|[A-Z][a-z]+) to (?:save|earn|make|collect)\\b', 文)) and (not 字表()['一共'].search(文))
_自己有主詞 = re.compile('\\W*(?:and |while |but |whereas )?(?:[A-Z][a-z]+(?: [A-Z])? (?:is |was |gets |got )?[a-z]+|(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er) (?:[a-z]+ )?[a-z]+ (?!costs?\\b|charges?\\b|is\\b|was\\b)[a-z]+|(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er) (?:[a-z]+ )?[a-z]+ (?:is|was|gets) paid) $')

def 說了不算(文: str):
    表 = 字表()
    for m in re.finditer(f"(?i),? (?:{表['不算'].pattern.replace('(?i)', '')})((?: [a-z-]+){{1,4}}?) (?:fees?|charges?|deposit|rate)\\b", 文):
        if 表['固定'].search(m[0]):
            return m
    return None

def 讀(句: str, 底=None) -> list:
    import 拔問
    import 先算再問
    import 螺旋語 as 語
    from . import 哪樣的價錢, 塗掉幾成, 逐筆認
    from 基本.查 import 字式
    表, 出 = (字表(), [])
    文 = ' '.join(先算再問.句們(句))
    if 塗掉幾成.塗(句, 底)[1] and (not 句.rstrip().endswith('?')):
        return [語.行('不懂', 我, '還有幾成的折扣或稅', '')]
    if __import__('概念.分攤', fromlist=['幾個人']).幾個人(底 or []):
        return [語.行('不懂', 我, '有人平分，不歸這裡', '')]
    問 = 句.rstrip().endswith('?') or 拔問.是問(句)
    if not 問 and any((d['角色'] == '比' for d in 語.取欄(list(底 or __import__('接基本行').基本行(句)), '角'))):
        return [語.行('不懂', 我, '說的是比別人多多少', '')]
    誰 = _誰(句, 底, 問)
    一個代 = next((d['原字'].lower() for d in 語.取欄(底 or [], '代') if d['原字'].lower() in ('he', 'she')), '')
    if 問:
        次的 = re.search('(?i)\\b(?:how many|number of) (?!dollars?\\b)(?:more )?([a-z]+)', 文)
        if 表['問別的'].search(文) or not (次的 or 表['問全'].search(文) or 表['問次'].search(文)):
            return []
        問的 = '次' if 次的 or 表['問次'].search(文) else '全'
        出.append(語.行('求固每', 問的 + ('進' if _問存進來(文) else '淨' if 說了不算(文) else ''), _單(次的[1]) if 次的 else '', '整' if 表['整數'].search(文) else '', '', ''))
    if 問 and (哪 := __import__('概念.收費', fromlist=['問哪筆']).問哪筆(文)):
        出 += [語.行('問哪筆', 哪[0]), 語.行('問哪樣的', 哪[1])]
    段們, 錢位 = (_段們(文), [])
    每們 = {每 for _, 段 in 段們 for m in _錢.finditer(段) if (每 := _每什麼(段, m))}
    一個的 = (頭 := re.match('(?i)(?:an?|one|the) ([a-z]+) (?:costs?|sells for|is)\\b', 文)) and _單(頭[1]) in 每們
    都要 = re.match(f"(?i){字式('每一個')} ([a-z]+) (?:also )?(?:needs?|needed|requires?|required|has|had|gets?|got) (?!.*\\bplus\\b)", 文)
    if not 問 and __import__('概念.收費', fromlist=['每件好幾筆']).每件好幾筆(文):
        return [語.行('不懂', 我, '每一件好幾筆，歸 買單', '')]
    有每 = any((_每什麼(段, m) for _, 段 in 段們 for m in _錢.finditer(段)))
    if not 問 and sum((bool(_每什麼(段, m)) and bool(_自己有主詞.match(段[:m.start()])) for _, 段 in 段們 for m in _錢.finditer(段))) > 1:
        return [語.行('不懂', 我, '兩個人各有各的，不是同一個人每次多的', '')]
    for 起, 段 in 段們:
        們 = list(_錢.finditer(段))
        if not 們:
            continue
        m = 們[0]
        寫 = m['甲'] or m['乙']
        動的 = re.sub('(\\b(?:each|every|per) (?:[a-z]+ ){1,2}?)(?:that |which )?(?:he|she|they|it|[A-Z][a-z]+|the [a-z]+) [a-z]+\\b', '\\1', 段)
        錢位.append((起 + m.start(), 起 + m.end()))
        數位 = (寫, str(起 + m.start('甲' if m['甲'] else '乙')))
        每 = _每什麼(段, m) or (_單(頭[1]) if 一個的 and 起 == 0 else _單(都要[1]) if 都要 and 起 and (not 表['固定'].search(re.sub('(?i)\\bentry fee\\b', '', 段))) else '')
        if not 每 and re.match('(?i) (?:each|apiece)\\b', 段[m.end():]):
            return [語.行('不懂', 我, '一個多少元，是買東西', '')]
        if len(們) > 1 or (not 問 and 表['少掉'].search(動的) and (not 表['至多'].search(段))):
            return [語.行('不懂', 我, '一段裡兩筆錢，或是會少掉的', '')]
        if 每 and (not 問):
            出.append(語.行('每次', 寫, 每, _這筆誰的(底, int(數位[1]), 誰), *數位))
            出 += [語.行('說價', 寫, '每' + 每, 樣, *數位)] if (樣 := (哪樣的價錢.價是誰的(底, int(數位[1])) or 哪樣的價錢.人的(底, int(數位[1])) or 逐筆認._那樣的價(文[:起 + m.start()], 文[起 + m.end():], 每))) else []
            出 += [語.行('存進來', 寫, '', '')] if 表['存進來'].search(段) else []
        elif 問 or (表['共到'].search(段) and (not 有每)) or 表['至多'].search(段) or ((表['一共'].search(段) or (表['掙到'].search(段) and (not 有每) and (not 表['手上'].search(段)))) and (not 表['固定'].search(段))):
            出.append(語.行('共到', 寫, '至多' if 表['至多'].search(段) else '剛好', 誰, *數位))
        elif not 問 and re.search('(?i)\\bafter (?:\\d+|[a-z]+) [a-z]+,? $', 文[:起]) or re.match('(?i)\\W*after \\d+ [a-z]+ ', 段):
            return [語.行('不懂', 我, f'{m[0]} 是過了那麼久以後的', '')]
        elif 有每 or 表['固定'].search(段) or 表['手上'].search(段):
            出.append(語.行('固定', 寫, 誰, *數位))
            出 += [語.行('手上有', 寫, '', '')] if 表['手上'].search(段) and (not 表['固定'].search(段)) else []
        else:
            return [語.行('不懂', 我, f'{m[0]} 是哪一筆，看不出來', '')]
    for m in re.finditer('(?<![\\w.$/])(\\d+(?:\\.\\d+)?)(?:[- ]([a-z]+)\\b|(?=[.?,]))', 文):
        if any((a <= m.start() < b for a, b in 錢位)) or (re.match('\\d{4}$', m[1]) and re.search('(?i)\\b(?:since|in) $', 文[:m.start()])) or (not m[2]) or re.search('(?i)\\byears? old\\b', 文[m.start():]):
            continue
        什麼 = _單(m[2])
        if 什麼 == 'time':
            前字 = re.search('([a-z]+) $', 文[:m.start()], re.I)
            if 文[m.end(1)] == '-' or not 前字:
                continue
            什麼 = _單(前字[1])
        出.append(語.行('來幾次', m[1], 什麼, _這筆誰的(底, m.start(1), 誰), m[1], str(m.start(1))))
        出 += [語.行('說量', m[1], 樣, m[1], str(m.start(1)))] if (樣 := (哪樣的價錢.量的是什麼(底, m.start(1)) or 哪樣的價錢.人的(底) or 一個代)) else []
    return 出

class _不會(ValueError):
    pass

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    from . import 哪樣的價錢
    try:
        if any((d['物'] == x['每'] for d in 語.取欄(行們, '問哪樣的') for x in 語.取欄(行們, '每次'))) and (not 語.取(行們, '固定')):
            raise _不會('點名哪一筆，歸 買單')
        if 哪樣的價錢.只要其中一樣(*([d['什麼'] for d in 語.取欄(行們, k)] for k in ('說價', '說量'))):
            raise _不會('兩樣東西各有各的價錢，不是固定一筆加上每次一樣多')
        if len({d['什麼'] for d in 語.取欄(行們, '說價') if d['什麼']}) > 1 and len({d['每'] for d in 語.取欄(行們, '每次')}) == 1 and (not any((d['什麼'] in {x['什麼'] for x in 語.取欄(行們, '說價')} for d in 語.取欄(行們, '說量')))):
            raise _不會('兩個價錢各是各的，做了幾次的是哪一個，看不出來')
        值, 怎 = _算(*(語.取欄(行們, k) for k in ('每次', '固定', '共到', '來幾次')), 語.取欄(行們, '求固每')[0], bool(語.取(行們, '手上有')), bool(語.取(行們, '存進來')))
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求固每', str(值), 怎, 我)]

def _算(每們, 固們, 到們, 次們, 求, 手上=False, 存=False) -> tuple:
    if 手上 and (not 存) and (求['問'] == '次') and 求['整'] and (len(每們) == 1) and (len(固們) == 2) and (not 到們) and (not 次們) and 固們[-1]['誰'] and (not 固們[0]['誰']):
        固們, 到們, 手上 = (固們[:1], [{**固們[1], '怎樣': '至多', '誰': ''}], False)
    if 手上 and (not 存):
        raise _不會('手上有的錢，每次是多還是少，看不出來')
    if len({d['誰'] for d in (*每們, *次們) if d['誰']}) > 1:
        raise _不會('兩個人各有各的，不是同一個人每次多的')
    if len(每們) > 1 and len({d['每'] for d in 每們}) == 1 and (not 固們):
        每們 = [{**每們[0], '多少': str(sum((F(d['多少']) for d in 每們)))}]
        固們 = [{'多少': '0', '誰': ''}]
    淨, 求 = (求['問'].endswith('淨'), {**求, '問': 求['問'].removesuffix('淨')})
    if len(每們) != 1 or len(固們) != 1:
        raise _不會('不是固定一筆加上每次一樣多')
    if len({d['誰'] for d in (*每們, *固們, *到們, *次們) if d['誰']}) > 1:
        raise _不會('說的不是同一個人')
    每, 固, 什麼 = (F(每們[0]['多少']), F(固們[0]['多少']), 每們[0]['每'])
    只進來, 求 = (求['問'].endswith('進') and 手上, {**求, '問': 求['問'].removesuffix('進')})
    if 只進來 and 求['問'] == '次':
        raise _不會('要存到的錢，本來有的算不算在裡面，沒說')
    if 求['問'] == '全':
        if len(次們) != 1 or 到們 or 次們[0]['什麼'] != 什麼:
            raise _不會(f'有幾個 {什麼}，說得不清楚')
        n = F(次們[0]['幾'])
        if 只進來 or 淨:
            return (每 * n, f'{n}×{每}')
        return (固 + 每 * n, f'{固}＋{n}×{每}')
    if not 到們 and (not 次們) and (求['什麼'] == 什麼) and (每 > 0) and (固 > 0) and (not 手上):
        raise _不會('題目沒說：只知道固定費和單價，缺總額')
    if 淨:
        raise _不會('有幾次沒說，固定那筆又說不算')
    if len(到們) != 1 or 次們 or 求['什麼'] not in ('', 什麼):
        raise _不會('一共到多少，說得不清楚')
    餘 = F(到們[0]['多少']) - 固
    if 餘 <= 0 or 每 <= 0:
        raise _不會('固定的比一共的還多')
    n = 餘 / 每
    if n.denominator != 1 and 到們[0]['怎樣'] == '至多':
        n = F(n.numerator // n.denominator)
    elif n.denominator != 1 and (求['整'] or 手上):
        n = F(-(-n.numerator // n.denominator))
    return (n, f"({到們[0]['多少']} − {固}) ÷ {每}")

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
