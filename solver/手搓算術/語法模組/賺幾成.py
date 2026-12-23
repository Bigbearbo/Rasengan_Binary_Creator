# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '賺幾成.json').read_text(encoding='utf-8'))
_寫成字的數 = re.compile('\\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|hundred|thousand|third|quarter|fifth)\\b')

def _有(字們, s: str):
    return next((w for w in 字們 if re.search(f'\\b{re.escape(w)}\\b', s)), None)

def 算(題: str):
    低 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', 題.strip())).lower()
    低 = re.sub('(\\d) percent\\b', '\\1%', 低)
    句們 = [x for x in re.split('(?<=[.?!]) ', 低) if x]
    人 = {w for w in re.findall('\\b([A-Z][a-z]+)(?= [a-z]+s\\b| [a-z]+ed\\b| (?:bought|sold|paid|made))', 題)} - {'The', 'A', 'An', 'It', 'He', 'She', 'They', 'Each', 'Every', 'What', 'How', 'Later', 'Then'}
    if len({w.lower() for w in 人 if not re.search(f'\\b{w.lower()}\\b', 題)}) > 1:
        return None
    if re.search('\\bpercent\\b|%', 句們[-1] if 句們 else ''):
        return None
    if len(句們) < 2 or not 低.endswith('?') or re.search(_表['不碰'], 低) or _寫成字的數.search(低):
        return None
    問, 身 = (句們[-1], ' '.join(句們[:-1]))
    if re.search('% (?:more|less) (?!than\\b|for\\b|each\\b|on\\b|per\\b|and\\b)[a-z]', 身):
        return None
    if re.search('\\d', 問) or len(re.findall('\\bbuys?\\b|\\bbought\\b|\\bpurchase[sd]?\\b', 身)) > 1:
        return None
    幾成 = re.findall('(\\d+(?:\\.\\d+)?)%', 身)
    錢們 = [(m, F(m[1] or m[2])) for m in re.finditer('\\$(\\d+(?:\\.\\d+)?)|(?<![\\d.$])(\\d+(?:\\.\\d+)?) dollars?\\b', 身)]
    件們 = [m for m in re.finditer('(?<![\\d.$])(\\d+)(?![\\d%.]|\\.\\d)', 身) if not any((a.start() <= m.start() < a.end() for a, _ in 錢們))]
    if len(件們) > 1 or len(幾成) > 1:
        return None
    件 = F(件們[0][1]) if 件們 else None
    if 件 is None and (not re.search('\\b(?:an?|the|one|his|her|its) [a-z]+', 身)):
        return None
    段們 = re.split('(?<=[.;]) |,? (?:and|but|then) (?=[a-z]+s?\\b)', 身)
    賺賠 = lambda s: (bool(_有(_表['賺'], s)), bool(_有(_表['賠'], s)))
    if not 幾成 and len(錢們) == 2 and (not any(賺賠(身))):
        return _差價(身, 問, 段們, 錢們, 件)
    賺, 賠 = 賺賠(next((p for p in 段們 if '%' in p), 身) if 幾成 else 身)
    if 賺 == 賠:
        return None
    向 = 1 if 賺 else -1
    成本 = 每賺 = None
    for m, 值 in 錢們:
        段 = next((p for p in 段們 if m[0] in p))
        if any(賺賠(段)) and re.search('\\b(?:profit|gain|loss)\\b(?: of)? *$|\\b(?:gains?|loses?) *$', 身[:m.start()]):
            每賺 = (值, bool(_有(_表['每件'], 段)))
        elif 成本 is None and _有(_表['買進'], 段) and (not re.search('\\b(?:sells?|sold|selling)\\b[^.]*$', 身[:m.start()].split('. ')[-1])):
            成本 = (值, bool(_有(_表['每件'], 段)))
        else:
            return None
    if 成本 is None or bool(幾成) == bool(每賺):
        return None
    if 幾成:
        段 = next((p for p in 段們 if '%' in p))
        if not any(賺賠(段)):
            return None
        單賺, 單 = (成本[0] * F(幾成[0]) / 100, 成本[1])
    else:
        單賺, 單 = 每賺
        if 單 != 成本[1] and 件 and (件 != 1):
            return None
    if 件 is None:
        件, 單 = (F(1), True)
    每, 合 = (bool(_有(['each', 'every', 'per', 'one', 'a single', 'apiece'], 問)), bool(_有(_表['問合計'], 問)))
    if 每 and 合 or (每 and (not 單)) or (件 > 1 and 單 and (not 每) and (not 合) and (not re.search('\\b(?:what (?:is|was) the (?:shop|store|owner)?|how much (?:profit|money))\\b', 問))):
        return None
    倍 = F(1) if 每 or not 單 else 件
    問賣, 問賺, 問賠 = (_有(_表['問賣價'], 問), _有(_表['問賺'], 問), _有(_表['問賠'], 問))
    if 問賣:
        if 件 > 1 and 單 and (not 每) and (not 合):
            return None
        return ((成本[0] + 向 * 單賺) * 倍, f"成本 {成本[0]} {('＋' if 向 > 0 else '－')} {單賺}，× {倍}")
    if 問賺 and 向 > 0 and (問賺 in ('profit', 'gain') or 'profit' in 問) or (問賠 and 向 < 0):
        return (單賺 * 倍, f"每{('件' if 單 else '批')}{('賺' if 向 > 0 else '賠')} {單賺}，× {倍}")
    return None

def _差價(身: str, 問: str, 段們: list[str], 錢們: list, 件):
    買 = 賣 = None
    for m, 值 in 錢們:
        段 = next((p for p in 段們 if m[0] in p))
        是賣, 是買 = (bool(_有(_表['賣出'], 段)), bool(_有(_表['買進'], 段)))
        if 是賣 and 是買:
            前 = 身[:m.start()]
            近 = lambda 字們: max((前.rfind(w) for w in 字們), default=-1)
            是賣, 是買 = (近(_表['賣出']) > 近(_表['買進']), 近(_表['賣出']) < 近(_表['買進']))
        得 = (值, bool(_有(_表['每件'], 段)))
        if 是賣 and 賣 is None and (not 是買):
            賣 = 得
        elif 是買 and 買 is None and (not 是賣):
            買 = 得
        else:
            return None
    if not (買 and 賣):
        return None
    單一 = 件 is None
    if 單一 and re.search('\\b(?:buys?|bought|purchase[sd]?) [a-z]+s for\\b', 身) and (not (買[1] and 賣[1])):
        return None
    件 = 件 or F(1)
    每, 合 = (bool(_有(['each', 'every', 'per', 'one', 'apiece'], 問)), bool(_有(_表['問合計'], 問)))
    if not 單一 and 件 > 1 and (not 合) and (not 每) and (買[1] != 賣[1]) or (每 and (單一 is False and (not (買[1] and 賣[1])))):
        return None
    if not 單一 and 每:
        差 = 賣[0] - 買[0]
    elif 單一:
        差 = 賣[0] - 買[0]
    else:
        差 = 賣[0] * (件 if 賣[1] else 1) - 買[0] * (件 if 買[1] else 1)
    if _有(['profit', 'gain'], 問) and 差 > 0 or (_有(_表['問賠'], 問) and 差 < 0):
        return (abs(差), f'賣 {賣[0]}、買 {買[0]}，相差 {abs(差)}')
    return None

def 接(題: str):
    得 = 算(題)
    if not 得:
        return None
    import 共用線
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': 得[1]}, 得[0], '賺幾成', 得[1])
自測例 = [('A shop buys 35 identical bags for 240 dollars each. It sells every bag at a profit of 20% of the cost price. What is the total profit?', 1680), ('A dealer bought 12 sofas for 6000 dollars and sold them all at a 30% profit. What was the total profit?', 1800), ('A dealer paid 500 dollars for a sofa and sold it for 30% more. How much profit did the dealer make?', 150), ('A stall purchased 15 hats for $20 each and earned a profit of $3 per hat. What was the total profit?', 45), ('A stall purchased a hat for $20 and sold it for $26. What was the profit?', 6), ('A hat that cost $20 was sold for $26. What was the gain?', 6), ('A shop buys 15 hats for $300 and sells each hat for $26. What is the total profit?', 90), ('A shop buys 15 hats for $20 each and sells 10 hats for $26 each. What is the profit?', None), ('A stall purchased a hat for $20 and sold it for $26. How much did it lose?', None), ('A dealer buys a sofa for $500 and sells it at a profit of 30% of the selling price. What is the profit?', None), ('A dealer buys 12 sofas for $500 each and sells 10 of them at a 30% profit. What is the total profit?', None), ('A stall purchased 15 hats for $20 each and sold 15% more hats than last year. What was the total profit?', None)]
if __name__ == '__main__':
    壞 = [(q, 期, 得) for q, 期 in 自測例 if ((得 := 算(q)) and 得[0]) != 期]
    print(*壞, sep='\n') if 壞 else None
    print(f'賺幾成 {len(自測例) - len(壞)}/{len(自測例)}')
    raise SystemExit(1 if 壞 else 0)
