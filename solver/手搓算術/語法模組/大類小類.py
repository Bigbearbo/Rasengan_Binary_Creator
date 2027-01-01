# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_補表 = None
_數 = '(?<![\\w.$/])\\d[\\d,]*(?![\\w%/]|\\.\\d)'
_不碰 = re.compile('(?i)\\bof (?:them|these|those|which|the|his|her|their|its|my|our)\\b|\\b(?:each|every|per|apiece|if|than|as)\\b|%')
_問 = re.compile('(?i)\\bhow many (?P<np>[a-z]+(?: [a-z]+){0,3}?) (?=(?:do|does|did|are|were|is|will|remain|now|left|in|on)\\b)')
_問現在 = re.compile('(?i)\\b(?:have|has|keep|left|remain|remaining|now|are there|there are|own|are|were)\\b')
_不算修飾 = {'more', 'new', 'other', 'extra', 'additional', 'different', 'total', 'of', 'to', 'from', 'for', 'and', 'or', 'in', 'on', 'at', 'with', 'remaining', 'removed', 'same', 'whole', 'leftover', 'broken', 'lost', 'stolen', 'missing'}
_虛 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'that', 'who', 'which'}

def _幹(w):
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def 是小的(字: str, 大: str) -> bool:
    import re
    from 詞網帳 import wn
    for 義 in wn.synsets(字, 'n')[:3]:
        說明 = 義.definition()
        if 'young' in 說明 and any((w == 大 or (len(w) > 3 and _是一種(大, w)) for w in re.findall('[a-z]+', 說明) if w not in ('animal', 'mammal', 'mammals', 'young'))):
            return True
    return False

def 是一種(小: str, 大: str) -> bool:
    global _補表
    import 世界事實
    from 常識 import 集合
    if 集合.並列(小, 大):
        return False
    if (說 := 集合.總稱怎麼說(小, 大)) is not None:
        return 說 is True and _幹(小) != _幹(大)
    import 文法部件
    if 文法部件.主型(大) in ('人', '一群人') and 文法部件.主型(小) in ('車', '地方', '容器', '家具'):
        return False
    if _補表 is None:
        _補表 = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '大類小類.json').read_text(encoding='utf-8'))['是一種']
    for x in _補表.get(_幹(大), ()):
        if _幹(小) == _幹(x.lstrip('*')) or (x[0] == '*' and _是一種(小, x[1:])):
            return True
    from 常識 import 集合
    if 集合.是另一塊(_幹(小), _幹(大)):
        return False
    try:
        return _幹(小) != _幹(大) and bool(世界事實._上位含(_幹(小), _幹(大)))
    except Exception:
        return False
_是一種 = 是一種
_持有 = re.compile('\\b(?:A|An|a|an) (?P<修>(?:[a-z]+ ){0,2}?)(?P<名>[a-z]+) (?:has|had|have|holds|held|contains|contained|starts with|started with|begins with|began with|owns|owned) \\d')
_後接 = {'has', 'have', 'had', 'now', 'then', 'also', 'is', 'still', 'own', 'start', 'end', 'hold', 'contain', 'keep', 'need', 'want', 'order', 'in', 'at', 'on', 'after', 'today', 'altogether'}

def 問的是大類(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.match('How many (?P<np>(?:pieces of )?(?P<大>[a-z]+)) (?=(?:are|were|will be|does|do|did|remain|is)\\b.*\\b(?:left|leftover|remain|remaining)\\b|remain)', 問)
    if not m or re.search(f"(?i)\\b{_幹(m['大'])}", ' '.join(身)):
        return 題
    數過 = {}
    for 句 in 身:
        行 = 接基本行.基本行(句)
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        for d in 語.取欄(行, '數'):
            if d['跟'] in 詞 and d['值'] not in ('1', 'x'):
                數過[詞[d['跟']]['原形']] = 詞[d['跟']]['原字']
    小 = [字 for 原, 字 in 數過.items() if 是一種(原, m['大'])]
    if len(小) > 1 and any((re.search('\\b(?:in|into) (?:each|every)\\b', x) for x in 身)):
        from 事實種類 import 分不清
        raise 分不清('只有一種裝起來，問的是全部剩幾個，還不會')
    if len(小) != 1:
        return 題
    return ' '.join([*身, f'How many {小[0]} {問[m.end():]}'])

def 屬於(小: str, 大: str) -> bool:
    return _是一種(小, 大)

def 同一樣(甲: str, 乙: str) -> bool:
    from 詞網帳 import wn
    if 甲 == 乙 or _是一種(甲, 乙) or _是一種(乙, 甲) or {甲, 乙} & {'thing', 'item', 'object', 'article'}:
        return True
    a, b = ([x for x in wn.synsets(w, 'n')] for w in (甲, 乙))
    名 = lambda 組: {x.name() for x in 組}
    if not a or not b:
        return False
    上 = lambda 組: 名((h for x in 組 for h in x.hypernyms()))
    return a[0].name() in 名(b) | 上(b[:1]) or b[0].name() in 名(a) | 上(a[:1]) or bool(名(a[:1]) & 上(b)) or bool(名(b) & 上(a[:1])) or bool(名(a) & 上(b[:1]))

def 指回(題: str) -> str:
    import 詞形
    主們 = [m for m in _持有.finditer(題)]
    if not 主們 or len({m['名'] for m in 主們}) != 1:
        return 題
    小, 起 = (主們[0]['名'], 主們[0].end())
    出 = 題
    for 大 in dict.fromkeys((w.lower() for w in re.findall('\\b[Tt]he ([a-z]+)\\b', 題[起:]))):
        if 大 == 小 or re.search(f"(?i)\\b(?:an?|another|each|every|other|one|two|both|this|that|\\d+|{re.escape(主們[0]['修'].strip() or 'zz')}) (?:[a-z]+ )?{re.escape(大)}\\b|\\b{re.escape(大)}s\\b", 題):
            continue
        import 機構主人
        機 = 機構主人._載()
        if not (_是一種(小, 大) or {小, 大} == {'shop', 'store'} or (大 in 機['泛稱'] and 小 in 機['機構'])):
            continue

        def 換(m):
            後 = re.match('\\s+([a-z]+)', 題2[m.end():])
            if 後 and 後[1] not in _後接 and (後[1] not in 機['自己人']) and (not (_得失(後[1]) or (詞形.動詞原形(後[1]) or 後[1]) in _後接)):
                return m[0]
            return m[1] + 主們[0]['修'] + 小
        題2 = 出
        出 = re.sub(f"\\b([Tt]he ){re.escape(大)}\\b(?!'|-)", 換, 題2)
    return 出

def _得失(s: str) -> bool:
    import 每句出事實
    向 = 每句出事實._方向()
    return any((w in 向 for w in re.findall('[a-z]+', s.lower())))

def _名段(s: str, 頭: str):
    出 = []
    for m in re.finditer(_數, s):
        段 = re.match('(?: [A-Za-z]+(?:-[a-z]+)?){1,4}', s[m.end():])
        if not 段:
            continue
        詞 = [(x.group(), m.end() + x.start(), m.end() + x.end()) for x in re.finditer('[A-Za-z][A-Za-z-]*', 段.group())]
        for i, (w, a, b) in enumerate(詞):
            if w.lower() in ('and', 'or'):
                if i == 1 and (後 := re.match(f' (?:{_數}) [a-z]+ ([a-z]+)', s[b:])) and (_幹(後[1]) == 頭):
                    出.append((m.start(), 詞[0][1], 詞[0][2], [詞[0][0].lower()], '略'))
                break
            if w.lower() in _不算修飾 and w.lower() in ('of', 'to', 'from', 'for', 'in', 'on', 'at', 'with'):
                break
            if i and (w.lower() in _虛 or _得失(w)) and (_幹(w) != 頭):
                break
            if _幹(w) == 頭:
                出.append((m.start(), 詞[0][1], b, [x[0].lower() for x in 詞[:i]], '同'))
                break
            if i + 1 == len(詞) or 詞[i + 1][0].lower() in ('of', 'to', 'from', 'for', 'in', 'on', 'at', 'with', 'and', 'or') or (not s[b:b + 1].isspace()):
                if re.search('s$|^(?:sheep|fish|deer|people|children|men|women|geese|mice)$', w) and _是一種(w, 頭):
                    出.append((m.start(), 詞[0][1], b, [x[0].lower() for x in 詞[:i + 1]], '下'))
                    break
    return 出

def 照題(題: str):
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return (題, [], None)
    問 = 句們[-1]
    m = _問.search(問)
    if not m or not _問現在.search(問) or _不碰.search(問):
        return (題, [], None)
    詞 = m['np'].lower().split()
    頭字, 修 = (詞[-1], [w for w in 詞[:-1] if w not in _不算修飾])
    頭 = _幹(頭字)
    有其中 = False
    段們 = [_名段(s, 頭) for s in 句們[:-1]]
    for i in range(1, len(段們)):
        if re.search('\\bones\\b', 句們[i]) and any(段們[:i]) and all((len(re.findall(_數, 句們[j])) == len(段們[j]) for j in range(i))) and (len(re.findall(_數, 句們[i])) == 1):
            換 = re.sub(f"(?<![\\w.$/])({_數[_數.index(chr(92) + 'd'):]}(?: (?!of\\b)[a-z-]+){{1,2}}) ones\\b", f'\\1 {頭字}', 句們[i])
            if 換 != 句們[i]:
                句們[i], 段們[i] = (換, _名段(換, 頭))
    if not any(段們) and _得失(' '.join(句們[1:-1])) and (not re.search(f'(?i)\\b{re.escape(頭字)}\\b', ' '.join(句們[:-1]))):
        首 = re.search(f'{_數} ([a-z]+s)\\b', 句們[0])
        if 首 and _是一種(頭字, 首[1]) and (not _得失(句們[0])) and (not _不碰.search(題)):
            return (題, [], f'【條件不足】只說了 {首[1]}，沒說有幾個 {頭字}：{句們[0]}')
    起 = next((i for i, 段 in enumerate(段們) if 段), None)
    if 起 is None or len(段們[起]) != 1 or 段們[起][0][4] != '同' or [w for w in 段們[起][0][3] if w not in _不算修飾] or _得失(句們[起]) or _不碰.search(句們[起]):
        return (題, [], None)
    if 修:
        類 = [i for i, 段 in enumerate(段們) for x in 段 if x[4] in ('同', '略') and 修[-1] in x[3]]
        他 = [i for i, s in enumerate(句們[:-1]) if i not in 類 and re.search(f'(?i)\\b{re.escape(修[-1])}\\b', s)]
        別類 = any(([w for w in x[3] if w not in _不算修飾] for i, 段 in enumerate(段們) if _得失(句們[i]) for x in 段))
        if not 類 and (not 他) and 別類 and (not _不碰.search(題)):
            return (題, [], f"【條件不足】題目沒說有幾個 {' '.join(修)} {頭字}：{句們[起]}")
        if 類 and (not 他) and all((_得失(句們[i]) and (not _不碰.search(句們[i])) for i in 類)):
            return (題, [], f"【條件不足】一開始的 {頭字} 沒說有幾個是 {' '.join(修)}：{句們[起]}")
        return (題, [], None)
    for i in range(起 + 1, len(段們)):
        if _得失(句們[i]):
            短 = re.sub(f'(?<!all but )({_數}) of (?:the|his|her|their|its|these|those) (?=((?:[a-z]+ ){{0,2}}[a-z]+))', lambda m: f'{m[1]} ' if any((x[4] == '下' or (x[4] == '同' and [w for w in x[3] if w not in _不算修飾]) for x in _名段(f'{m[1]} {m[2]}', 頭))) else m[0], 句們[i])
            if 短 != 句們[i]:
                句們[i], 段們[i] = (短, _名段(短, 頭))
                有其中 = True
    出, 記 = (list(句們), [])
    for i, 段 in enumerate(段們):
        s = 句們[i]
        if i <= 起 or not _得失(s) or _不碰.search(s):
            continue
        for _, a, b, 修們, 種 in reversed(段):
            if 種 == '同' and (not [w for w in 修們 if w not in _不算修飾]):
                continue
            前 = 'more ' if 'more' in 修們 else ''
            記.append(s[a:b])
            出[i] = 出[i][:a] + 前 + 頭字 + 出[i][b:]
    return (' '.join(出), 記, None) if 記 or 有其中 else (題, [], None)
自測例 = [('Ella had 17 balloons. She bought 10 red balloons. How many balloons does Ella have now?', 'Ella had 17 balloons. She bought 10 balloons. How many balloons does Ella have now?', False), ('Ben had 30 animals. He bought 6 cows. He sold 4 pigs. How many animals does Ben have now?', 'Ben had 30 animals. He bought 6 animals. He sold 4 animals. How many animals does Ben have now?', False), ('Eli had 19 vegetables. He gave 5 potatoes to Ada. How many vegetables does Eli have now?', 'Eli had 19 vegetables. He gave 5 vegetables to Ada. How many vegetables does Eli have now?', False), ('Tom had 48 apples. 21 of the apples were green. He sold 9 of the green apples. How many apples does Tom have now?', 'Tom had 48 apples. 21 of the apples were green. He sold 9 apples. How many apples does Tom have now?', False), ('Ella had 17 balloons. She bought 10 red ones. How many balloons does Ella have now?', 'Ella had 17 balloons. She bought 10 balloons. How many balloons does Ella have now?', False), ('Tom had 17 balloons and 5 hats. He bought 10 red ones. How many balloons does Tom have now?', None, False), ('Tom had 17 balloons. He bought 5 pencils. How many balloons does Tom have now?', None, False), ('Tom had 12 red pens and 8 blue pens. He lost 5 red pens. How many pens does Tom have now?', None, False), ('Hugo had 90 stamps. He gave away all but 12 of the red stamps. How many stamps does he have now?', None, False), ('Tom had 40 marbles. 25 percent are blue. He gave 3 blue marbles to Ann. How many blue marbles does Tom have now?', None, False), ('Tom had 20 marbles. He bought 5 blue marbles. How many blue marbles does Tom have now?', None, True), ('Eva had 40 coins. She found 10 nickels. How many dimes does Eva have now?', None, True)]
if __name__ == '__main__':
    壞 = 0
    for q, 期, 拒 in 自測例:
        r = 照題(q)
        if r[0] != (期 or q) or bool(r[2]) != 拒:
            壞 += 1
            print('✗', q, '\n  ', r)
    print(f'大類小類 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(1 if 壞 else 0)
是一種 = _是一種
