# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _單位(名: str):
    import 換成問的單位
    u = 換成問的單位._單位(名) if 名 else None
    return next((k for k in ('長度', '時間', '錢') if u.dim.startswith(k)), '錢' if '貨幣' in u.dim else u.dim) if u else ''

def _挖空(句們: list, 們: list) -> list:
    出 = []
    for i, 句 in enumerate(句們):
        for k, x in reversed([(k, x) for k, x in enumerate(們) if x.句 == i]):
            句 = f'{句[:x.起]}<{k}>{句[x.迄:]}'
        出.append(re.sub('\\$(?=<)', '', 句))
    return 出

class _帳:

    def __init__(self, 們):
        self.們, self.用, self.批, self.還有 = (們, set(), [], None)

    def 值(self, k) -> F:
        return self.們[int(k)].值

    def 記(self, 個, 均=None, 共=None, 是平均=False):
        self.用 |= {int(k) for k in (個, 均, 共) if k is not None}
        n = self.值(個) if 個 is not None else F(1)
        self.批.append((n, n * self.值(均) if 均 is not None else self.值(共), 是平均))

def _並列平均(前: str, 後: str, 帳: _帳):
    m = re.match('(?i)\\b(?:averag(?:e|es|ed|ing)|mean)s?\\b[^<.;]*?(?:of|are|were|:)?\\s*(?:\\$)?(?P<列><\\d+>(?:(?:,\\s*(?:and\\s+)?|\\s+and\\s+)\\$?<\\d+>)+)', 後)
    if not m:
        return None
    均們 = re.findall('<(\\d+)>', m['列'])
    近 = [k for k in re.findall('<(\\d+)>', 前) if int(k) not in 帳.用]
    等大 = bool(re.search('(?i)\\b(?:equally|equal(?:-sized)?|identical|same[- ]sized?)\\b', 前))
    if len(近) == 2 and (等大 or re.search('(?i)\\beach\\b', 前)) and (帳.值(近[0]) == len(均們)) and (帳.值(近[1]) > 0):
        帳.用.add(int(近[0]))
        for k in 均們:
            帳.記(近[1], k, 是平均=True)
        return m.end()
    if len(近) == 1 and 等大 and (帳.值(近[0]) == len(均們)):
        帳.用.add(int(近[0]))
        for k in 均們:
            帳.用.add(int(k))
            帳.批.append((F(1), 帳.值(k), True))
        return m.end()
    return False

def _並列的兩批(句, 數們):
    import 基本
    from 基本.查 import 查行, 用處的字
    料 = 查行(基本.讀(句))
    if len(料.動們) != 2:
        return False
    from .試算_缺哪次 import _平均字, _幾次的角
    兩批 = []
    for 動, 均, 次 in zip(料.動們, 數們[::2], 數們[1::2]):
        if 動['原形'] not in _平均字():
            return False
        角 = 料.角.get(動['號'], [])
        受 = {x['誰'] for x in 角 if x['角色'] == '受'}
        時 = {x['誰'] for x in 角 if x['角色'] in _幾次的角}
        if not any((int(n['位']) == 均.起 for k in 受 for n in 料.數.get(k, []))):
            return False
        if not any((int(n['位']) == 次.起 for k in 時 for n in 料.數.get(k, []))):
            return False
        主 = {料.卡.get(x['誰'], {}).get('原形', x['誰']) for x in 角 if x['角色'] == '主'}
        屬 = {x['依據'] for k in 時 for x in 料.角.get(k, []) if x['角色'] == '屬'}
        修 = {x['修'].lower() for k in 時 for x in 料.修.get(k, [])}
        兩批.append((主, 屬, 修))
    (主甲, 誰甲, 修甲), (主乙, 誰乙, 修乙) = 兩批
    return len(主甲) == len(主乙) == 1 and (主甲 != 主乙 or (誰甲 == 誰乙 and bool(修乙 & 用處的字('後面那個'))))

def _讀平均(空: list, 帳: _帳, 句們=()) -> list:
    懸 = []
    for 號, 句 in enumerate(空):
        位 = 0
        while (m := re.compile(f"(?i){字()['平均']}").search(句, 位)):
            前, 後 = (句[位:m.start()], 句[m.start():])
            並 = _並列平均(前, 後, 帳)
            if 並 is False:
                return None
            if 並 is not None:
                位 = m.start() + 並
                continue
            if (a := re.match(f"(?i){字()['先幾個再平均']}", 後)):
                帳.記(a['個'], a['均'], 是平均=True)
            elif 前.lower().rstrip().endswith('on') and (a := _有('一般來說', 句[位:])):
                帳.記(a['個'], a['均'], 是平均=True)
                位 += a.end()
                continue
            elif (a := re.match(f"(?i){字()['平均多少']}", 後)):
                近 = [k for k in re.findall('<(\\d+)>', 前) if int(k) not in 帳.用]
                if (b := _有('後面說幾個', 後[a.end():])):
                    帳.記(b['個'], a['均'], 是平均=True)
                    位 = m.start() + a.end() + b.end()
                    continue
                if len(懸) == len(近) == 1 and 句們:
                    前均, 左, 後均 = map(int, (懸[0], 近[0], a['均']))
                    右 = 後均 + 1
                    if 前均 + 1 == 左 == 後均 - 1 and 右 < len(帳.們):
                        段 = 帳.們[前均:右 + 1]
                        if all((x.句 == 號 for x in 段)):
                            if not 段[1].名 or 段[1].名 != 段[3].名 or (not _並列的兩批(句們[號], 段)):
                                return [*懸, a['均']]
                            帳.記(左, 懸.pop(), 是平均=True)
                            帳.記(右, 後均, 是平均=True)
                            位 = m.start() + a.end()
                            continue
                if len(近) > 1:
                    近 = [k for k in 近 if f'<{k}>' in re.split('[,;]| and ', 前)[-1]]
                if len(近) == 1:
                    帳.記(近[0], a['均'], 是平均=True)
                else:
                    懸.append(a['均'])
                    帳.用.add(int(a['均']))
            else:
                位 = m.end()
                continue
            位 = m.start() + a.end()
    return 懸

def _讀別批(空: list, 帳: _帳) -> None:
    for 句 in 空:
        for m in re.finditer(f"(?i){字()['說了總數']}", 句):
            帳.記(m['個'], 共=m['共'])
        for 項 in ('單價', '每個都'):
            for m in re.finditer(f'(?i){字()[項]}', 句):
                個, 均 = (m['個'], m['均'] or (m['均二'] if 項 == '每個都' else None))
                if not {int(個), int(均)} & 帳.用:
                    帳.記(個, 均)

def _讀路(句們: list, 空: list, 帳: _帳) -> bool:
    for i, 句 in enumerate(空):
        剩 = [k for k in map(int, re.findall('<(\\d+)>', 句)) if k not in 帳.用]
        種 = {k: _單位(帳.們[k].名) for k in 剩}
        路, 時 = ([k for k in 剩 if 種[k] == '長度'], [k for k in 剩 if 種[k] == '時間'])
        if len(路) == len(時) + 1 and _有('第幾個小時', 句):
            時.append(None)
        if len(時) == len(路) + 1 and _有('還有幾小時', 句[句.rindex(f'<{時[-1]}>'):]):
            帳.還有 = 帳.值(時[-1])
            帳.用.add(時.pop())
        if len(路) != len(時):
            return False
        for a, b in zip(路, 時):
            if _有('一小時多遠', 句[句.index(f'<{a}>') + len(f'<{a}'):]):
                帳.記(b, 均=a)
            else:
                帳.記(b, 共=a)
    return True

def _散的(帳: _帳, 身數: int, 懸: list) -> bool:
    from itertools import combinations
    剩 = [k for k in range(身數) if k not in 帳.用]
    if 懸 and len(剩) == 1 and (not _單位(帳.們[剩[0]].名)):
        帳.記(剩[0], 懸.pop(), 是平均=True)
        return True
    for 幾個 in range(min(3, len(剩)), -1, -1):
        for 又說 in combinations(sorted({*剩[:3], *剩[-2:]}), 幾個):
            單 = [k for k in 剩 if k not in 又說]
            准 = {F(len(單)), F(len(帳.批)), *(n for n, _, 是 in 帳.批 if 是)} - {F(1)}
            整句有名 = {i: {帳.們[k].名 for k in 單 if 帳.們[k].句 == i} for i in {帳.們[k].句 for k in 單}}
            if len(整句有名) > 1 and any(('' in x for x in 整句有名.values())) and any(('' not in x and (not x <= {帳.們[k].名 for k in 單 if 帳.們[k].句 != i}) for i, x in 整句有名.items())):
                continue
            if len(單) == 1 or any((帳.值(k) not in 准 or _單位(帳.們[k].名) not in ('', '時間', '個數') for k in 又說)) or len({帳.們[k].名 for k in 單} - {''}) > 1:
                continue
            if 單 and any((帳.值(k) == len(單) - 1 for k in 單[:1])):
                continue
            for k in 單:
                帳.記(None, 共=k)
            return True
    return False

def _沒說過的人(問: str, 空: list) -> bool:
    from .每份連著乘 import _原形
    說過 = {_原形(w) for w in re.findall('[a-z]+', ' '.join(空).lower())}
    return any((r in 字()['一邊的人'] and r not in 說過 for r in map(_原形, re.findall('\\b[a-z]{3,}\\b', 問))))
_序 = ('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth')

def _只留他的(題: str) -> str:
    import 數詞
    import 題文正規
    import 補空格
    from 句子成分 import 是人名
    *身, 問 = 題文正規.切句(題) or ['']
    身 = [re.sub('(?i) out of (?:a possible )?\\d+\\b', '', 句) for 句 in 身 if not _有('只說滿分', 句)]
    誰 = _有('誰的平均', 問)
    if not 誰 and _有('他她', 問) and _有('平均', 問):
        import 基本
        from 基本.查 import 查行
        人們 = {x['原形'] for 句 in 身 for x in 查行(基本.讀(句)).全部('詞') if x['型別'] == '人' and x['原字'][:1].isupper()}
        if len(人們) > 1:
            return ''
    if 誰:
        剩, 現, 說過 = ([], '', [])
        for 句 in 身:
            們 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 句) if 是人名(w, 題)]
            if 們:
                現 = 們[0]
            elif 說過 and (他 := _有('他她', 句)):
                合 = [w for w in 說過 if 補空格.性別(w) in (None, 'm' if 他[0].lower() in ('he', 'him', 'his') else 'f')]
                if len(合) != 1 and re.search('\\d', 句):
                    return ''
                現 = 合[0] if len(合) == 1 else 現
            說過 += [w for w in 們 if w not in 說過]
            if 現 not in ('', 誰['誰']) and 誰['誰'] not in 們 and 們 and _有('他她', 句) and re.search('\\d', 句):
                return ''
            剩 += [句] if 現 in ('', 誰['誰']) or 誰['誰'] in 們 else []
        if 說過 and 誰['誰'] not in 說過:
            return ''
        身 = 剩 if any((re.search('\\d', 句) for 句 in 剩)) else 身
    出 = []
    for 句 in 身:
        if (m := re.fullmatch('(?i)(?P<幾>[a-z]+) (?P<物>[a-z]+(?: [a-z]+)?) (?P<是>are|were) (?P<們>\\d+(?:\\.\\d+)?(?:, \\d+(?:\\.\\d+)?)*,? and \\d+(?:\\.\\d+)?)\\.', 句)) and 數詞.整數詞().get(m['幾'].lower()) == len(re.findall('\\d+(?:\\.\\d+)?', m['們'])):
            句 = f"The {m['物']} {m['是']} {m['們']}."
        if (改 := _有('改了一個', 句)):
            舊們 = [i for i, x in enumerate(出) if re.search(f"(?<![\\d.]){re.escape(改['舊'])}(?![\\d.])", x)]
            if len(舊們) != 1 or len(re.findall(f"(?<![\\d.]){re.escape(改['舊'])}(?![\\d.])", 出[舊們[0]])) != 1:
                return ''
            出[舊們[0]] = re.sub(f"(?<![\\d.]){re.escape(改['舊'])}(?![\\d.])", 改['新'], 出[舊們[0]])
            continue
        出.append(句)
    return ' '.join([*出, 問])

def _先寫明白(題: str) -> str:
    import 數詞
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身:
        return 題
    文, 數字 = (' '.join(身), '\\$?\\d+(?:\\.\\d+)?')
    幾 = lambda n: next((k for k, v in 數詞.整數詞().items() if v == n and '-' not in k and (k not in ('a', 'an'))), str(n))
    if (m := re.fullmatch(f'(?i)(?P<頭>.*?)the (?:average|mean) of (?P<們>{數字}(?:, {數字})*),? and (?:another|a|one more|an unknown)(?: [a-z]+)? (?:number|score|value) is (?P<均>{數字})\\.', 文)):
        n = len(re.findall(數字, m['們'])) + 1
        return f"{m['頭']}The numbers are {m['們']}. The average of all {幾(n)} is {m['均']}. What is the {_序[n - 1]} one?" if n <= 10 and _有('問缺的', 問) else 題
    搬 = _有('問句裡的平均', 問)
    if not 搬 and (k := _有('想要平均', 身[-1])) and (len(身) > 1) and _有('問缺的', 問):
        搬, 身 = (k, 身[:-1])
    if 搬 and (not _有('平均', ' '.join(身))):
        單 = [x for x in re.findall(數字, ' '.join(身))]
        第 = [i + 1 for i, w in enumerate(_序) if re.search(f'\\b{w}\\b', 問.lower())]
        共 = 數詞.整數詞().get((搬.groupdict().get('幾') or '').lower()) or (第[0] if len(第) == 1 else None)
        各 = _有('說了幾個分數', ' '.join(身))
        單 = re.findall(數字, 各['們']) if 各 else []
        共 = 共 or len(單) + 1
        if len(單) < 1 or 共 != len(單) + 1 or 共 > 10:
            return 題
        return f"The numbers are {', '.join(單[:-1])}{(' and ' if len(單) > 1 else '')}{單[-1]}. The average of all {幾(共)} is {搬['均']}. What is the {_序[共 - 1]} one?"
    if (先 := re.search(f'(?i)\\b(?:mean|average) of (?P<幾>[a-z]+|\\d+) [a-z]+ is (?P<均>{數字})\\b|\\b(?P<幾二>[a-z]+|\\d+) [a-z]+ (?:have|has) (?:an?|the) (?:mean|average) of (?P<均二>{數字})', 文)) and (變 := _有('拿掉或加一個', 文[先.end():])) and _有('問那一個', 問):
        字 = (先['幾'] or 先['幾二']).lower()
        n, 均 = (int(字) if 字.isdigit() else 數詞.整數詞().get(字), 先['均'] or 先['均二'])
        if not n:
            return 題
        少 = bool(_有('拿掉', 變[0]))
        大, 小 = ((n, 均), (n - 1, 變['新'])) if 少 else ((n + 1, 變['新']), (n, 均))
        if 小[0] < 2 or 大[0] > 10:
            return 題
        return f'The average of all {幾(大[0])} numbers is {大[1]}. The average of these {幾(小[0])} numbers is {小[1]}. What is the {_序[大[0] - 1]} number?'
    if (先 := re.search(f'(?i)(?P<共>{數字}) [a-z]+ (?:over|in|across|during) (?P<幾>\\d+|[a-z]+) (?P<份>[a-z]+?)s?\\b', 文)) and (又 := re.search(f"(?i)(?P<值>{數字})(?: [a-z]+)? (?:in|on|during) (?:its|his|her|their|the) (?P<第>{'|'.join(_序)}) (?P<份>[a-z]+)", 文[先.end():])) and _有('新的平均', 問):
        字 = 先['幾'].lower()
        n = int(字) if 字.isdigit() else 數詞.整數詞().get(字)
        if n and n < 10 and (_序.index(又['第'].lower()) == n) and (又['份'].lower().rstrip('s') == 先['份'].lower().rstrip('s')) and (len(re.findall(數字, 文)) <= 3):
            return f"The total of {幾(n)} games is {先['共']}. The {_序[n]} is {又['值']}. What is the average?"
    return 題

def 答(題: str) -> tuple:
    題 = _先寫明白(_只留他的(題.replace('—', ', ')))
    if not 題.isascii() or not _有('平均', 題) or _有('不碰', 題):
        return (None, '')
    from .認角色 import 讀數
    句們, 們, 問什麼 = 讀數(re.sub(字()['編號'], '\\g<名>', 題))
    們 = sorted(們, key=lambda x: (x.句, x.起))
    if len(句們) < 2 or len(們) < 2:
        return (None, '')
    空, 尾 = (_挖空(句們, 們), len(句們) - 1)
    if any((re.search('(?i)\\baverage (?:speed|pace|rate) (?:over|for|during|of|from) the (?:first|last|previous|whole|entire)\\b', 句) for 句 in 空[:尾])):
        return (None, '')
    身數, 帳 = (sum((x.句 < 尾 for x in 們)), _帳(們))
    懸 = _讀平均(空[:尾], 帳, 句們)
    if 懸 is None:
        return (None, '')
    _讀別批(空[:尾], 帳)
    for 句 in 空[:尾]:
        if (k := re.fullmatch(f"The (?:{'|'.join(_序)}) is <(\\d+)>\\.", 句)) and int(k[1]) not in 帳.用:
            帳.記(None, 共=k[1])
    是路 = any((_單位(x.名) == '長度' for x in 們)) and any((_單位(x.名) == '時間' for x in 們))
    if 是路 and (not _讀路(句們, 空[:尾], 帳)):
        return (None, '')
    if 是路 or any((_單位(x.名) == '長度' for x in 們)):
        if len(re.findall(字()['兩個時速'], 題)) > 1 and (not any((_單位(x.名) == '時間' for x in 們))):
            return (None, '')
    問, 問數 = (空[尾], [x.值 for x in 們 if x.句 == 尾])
    if re.search('(?i)\\b(?:speed|pace|fast)\\b', 問) and any((_單位(x.名) == '長度' for x in 們)) and (not any((_單位(x.名) == '時間' for x in 們))):
        return (None, '')
    if not _散的(帳, 身數, 懸) or len(懸) > 1 or (not 帳.批):
        return (None, '')
    if _沒說過的人(問, 空[:尾]):
        return (None, '')
    問缺, 問均 = (bool(_有('問缺的', 問)), bool(_有('問平均', 問)))
    全們 = [b for b in 帳.批 if b[2]]
    if 懸:
        已 = sum((n for n, _, _ in 帳.批))
        幾 = 已 + 帳.還有 if 帳.還有 and set(問數) <= {帳.還有} else 已 + 問數[0] if len(問數) == 1 and 問缺 else 已 if not 問缺 and (not 帳.批) else None
        if 幾 is None:
            return (None, '')
        帳.批.append((幾, 幾 * 帳.值(懸[0]), True))
        全們 = [帳.批[-1]]
    if 問缺 or (len(全們) == 1 and len(帳.批) > 1 and (not 問數) and (not _有('問全部', 問)) and max(帳.批)[2] and (max(帳.批)[0] == sum((b[0] for b in 帳.批 if not b[2])) + 1)):
        if not 全們 or len(帳.批) < 2:
            return (None, '')
        大 = max(全們, key=lambda b: b[0])
        小 = [b for b in 帳.批 if b is not 大]
        缺, 多 = (大[0] - sum((b[0] for b in 小)), 大[1] - sum((b[1] for b in 小)))
        第幾 = [i + 1 for i, w in enumerate(字()['第幾']) if re.search(f'(?<!per )\\b{w}\\b(?! <)', 問.lower())]
        if 第幾 and 第幾 != [大[0]]:
            return (None, '')
        if 缺 <= 0 or 多 < 0 or any((v not in (缺, 大[0]) for v in 問數)):
            return (None, '')
        得 = 多 / 缺 if 問均 else 多 if 缺 == 1 or 是路 or _有('問全部', 問) else None
        return (None, '') if 得 is None else (str(得), f'全部 {大[0]} 個共 {大[1]}，說了的扣掉，剩 {缺} 個共 {多}')
    if len(全們) == 1 and len(帳.批) > 1 and (not 問均) and (全們[0][0] == max((b[0] for b in 帳.批))) and (全們[0][0] > sum((b[0] for b in 帳.批 if b is not 全們[0]))):
        return (str(全們[0][1]), f'平均 × 個數，一共 {全們[0][1]}') if _有('問全部', 問) and re.search('(?i)\\ball\\b', 問) and (set(問數) <= {全們[0][0]}) else (None, '')
    幾, 共 = (sum((b[0] for b in 帳.批)), sum((b[1] for b in 帳.批)))
    if any((v not in (幾, len(帳.批)) for v in 問數)):
        return (None, '')
    if 問均:
        return (str(共 / 幾), f'{共} ÷ {幾} 個') if len(帳.批) > 1 else (None, '')
    if len(帳.批) == 1 and any((x.句 < 尾 and x.值 == 帳.批[0][0] and x.名 and (x.名 == 問什麼[0]) for x in 們)):
        return (str(幾), f'問的就是有幾個，{幾}')
    if 全們 and (_有('問全部', 問) or (len(帳.批) == 1 and re.search('(?i)\\bhow (?:many|much)\\b', 問))):
        if len(帳.批) == 1 and any((x.句 < 尾 and x.值 is not None and (x.值 not in (帳.批[0][0], 帳.批[0][1], 帳.批[0][1] / 帳.批[0][0])) for x in 們)):
            return (None, '')
        return (str(共), f'平均 × 個數，一共 {共}')
    return (None, '')
