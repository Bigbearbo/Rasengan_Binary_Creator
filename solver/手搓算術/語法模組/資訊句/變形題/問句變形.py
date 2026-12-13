# -*- coding: utf-8 -*-
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys
from unittest.mock import patch
OUTER = ('mawps-AGEdnjrQAyGWJikx', 'mawps-IdtriAQu7BtdijCp', 'asdiv-nluds-0600', 'asdiv-nluds-1361')
DEV = ('asdiv-nluds-0090', 'asdiv-nluds-0126', 'asdiv-nluds-0093', 'asdiv-nluds-0127', 'asdiv-nluds-0185', 'svamp-chal-164', 'train-1494', 'train-2274')
SYNTH = (('control-inventory', 'Nora has 25 apples. Mia has 6 apples. Nora gives 7 apples to Mia. How many apples does Nora have left?', 18), ('control-box', 'Nora has 25 apples. Each box holds 6 apples. How many full boxes can Nora fill?', 4), ('control-distance', 'Nora walked 2 miles. How many miles did Nora walk?', 2))
CONTROLS = ('--不要引擎倉鼠雙算',)
UNIT_ASKS = {'mile': 'feet', 'kilometer': 'meters', 'meter': 'centimeters', 'hour': 'minutes', 'minute': 'seconds', 'foot': 'inches'}
EVENTS = {'walk': 'walk', 'run': 'run', 'drive': 'drive', 'sleep': 'sleep', 'wait': 'wait', 'work': 'work'}
TYPES = ('取量', '比較差', '合計', '剩量', '換單位')

class FactPassDone(BaseException):
    pass

def cut(text):
    match = re.fullmatch('(.*[.!][ \\t\\r\\n]+)([A-Z][^?]*\\?)[ \\t\\r\\n]*', text, re.S)
    if not match or '?' in match[1] or re.search('\\b(?:if|assuming|suppose)\\b', match[2], re.I):
        return None
    if not re.match('^(?:How|What)\\b', match[2]):
        return None
    return match.groups()

def before_question(reader, prefix):
    capture = []

    def stop(world, _):
        capture.append(world)
        raise FactPassDone()
    with patch.object(reader, '_試問', stop):
        try:
            reader._解內(prefix + 'What is the amount?')
        except FactPassDone:
            return capture[0]
    return None

def state(reader, world):
    if world is None or not hasattr(world, '帳') or world.推測:
        return None
    if any((x.startswith(('【丟失】', '【未用', '【推測', '【預設')) for x in world.過程)):
        return None
    fixed = [reader.加(reader.變(k), reader.常(v), -1) for k, v in world.字.items()]
    solution = reader.解式(world.eqs + fixed + reader._積式(world, world.字), world.延後)

    def known(expressions):
        return {k: v for k, expression in expressions.items() if k not in world.帳.毒 and (v := reader.值(expression, solution)) is not None and (v >= 0)}
    return (known(world.帳.帳), known(world.帳.初), known(world.帳.率), solution)

def language(prefix, units):
    names = {m.casefold(): m for m in re.findall('\\b[A-Z][a-z]+\\b', prefix)}
    nouns = defaultdict(set)
    for word in re.findall('\\b[a-z]+\\b', prefix):
        single = units.singular(word)
        if single != word:
            nouns[single].add(word)
    return (names, {k: next(iter(v)) for k, v in nouns.items() if len(v) == 1})

def variants(reader, units, world, prefix, original):
    quantities = state(reader, world)
    if quantities is None:
        return []
    end, start, rate, solution = quantities
    names, nouns = language(prefix, units)
    unit_context = units.UnitContext()
    ownership = defaultdict(list)
    rows = []

    def add(kind, ask, value, proof):
        normalize = lambda s: ' '.join(s.lower().rstrip(' ?').split())
        if normalize(ask) != normalize(original) and all((row['問句'] != ask for row in rows)):
            rows.append({'類': kind, '問句': ask, '題文': prefix + ask, '標答': str(value), '見證': proof})
    for (owner, item), value in sorted(end.items()):
        if owner not in names or item not in nouns or value.denominator != 1 or unit_context.table.lookup(item):
            continue
        name, word = (names[owner], nouns[item])
        anchor = [owner, item, '現在', str(value)]
        ownership[item].append((name, value))
        add('取量', f'How many {word} does {name} have now?', value, {'末帳': [anchor]})
        before = start.get((owner, item))
        if before is not None and before > value:
            add('剩量', f'How many {word} does {name} have left?', value, {'末帳': [anchor], '初帳': str(before)})
        for (content, container), capacity in sorted(rate.items()):
            if content != item or container not in {'box', 'bag'} or capacity <= 0 or (capacity.denominator != 1) or (not re.search(f'\\beach {container} holds\\b', prefix, re.I)):
                continue
            count = value // capacity
            ask = f"How many {word} will be left after {name} fills as many full {container + ('es' if container == 'box' else 's')} as possible?"
            add('剩量', ask, value - count * capacity, {'末帳': [anchor], '每容器': str(capacity), '完整容器': count, '容器': container})
    for item, amounts in sorted(ownership.items()):
        if len(amounts) != 2:
            continue
        (first, high), (second, low) = sorted(amounts, key=lambda x: (-x[1], x[0]))
        detail = {'末帳': [[first, item, '現在', str(high)], [second, item, '現在', str(low)]]}
        add('合計', f'How many {nouns[item]} do {first} and {second} have in total?', high + low, detail)
        if high > low:
            add('比較差', f'How many more {nouns[item]} does {first} have than {second}?', high - low, detail)
    events = world.帳.事
    if len(events) == 1:
        event = events[0]
        owner, src, action = (event['主'], event['物'], event['動'])
        if owner in names and src in UNIT_ASKS and (action in EVENTS) and (event['類'] == '到'):
            target = UNIT_ASKS[src]
            amount = reader.值(event['量'], solution)
            if amount is not None and amount > 0:
                result = units.convert(amount, src, target, unit_context)
                add('換單位', f'How many {target} did {names[owner]} {EVENTS[action]}?', result['value'], {'事件': [owner, action, str(amount), src], '換算': result['steps']})
    return rows

def load_seeds(root):
    sys.path[:0] = [str(root), str(root / '英文階梯')]
    import 外池
    import 抽題
    import 取題
    split = 抽題.劃分()['階']
    development = {i for section in split.values() for i in section['開發']}
    acceptance = {i for section in split.values() for i in section['驗收']}
    if set(DEV) - development or set(DEV + OUTER) & acceptance:
        raise RuntimeError('固定題號超出開發範圍')
    outer = {i: (q, g) for _, i, q, g in 外池.外池題() if i in OUTER}
    if outer.keys() != set(OUTER):
        raise RuntimeError('外池來源或排除名單已變')
    fix = 外池.標答修正()
    native = {}
    ids = set(DEV)
    for bank in ('asdiv', 'mawps', 'svamp'):
        gold = 抽題.來源標答(bank)
        native.update({i: (q, 外池._修標(fix, i, Fraction(str(gold[i]).replace(',', '')))) for i, q in 抽題._來源題(bank) if i in ids})
    for i in DEV:
        if i.startswith('train-'):
            if 取題.是保留(i):
                raise RuntimeError('train 題未過保留守門')
            original = 取題.取(i, 標答=True)
            if original and original.get('題目') and (original.get('標答') is not None):
                native[i] = (original['題目'], Fraction(str(original['標答']).replace(',', '')))
    if native.keys() != ids:
        raise RuntimeError('固定開發題找不到來源')
    return [('外池', i, *outer[i]) for i in OUTER] + [('開發半', i, *native[i]) for i in DEV] + [('合成', *row) for row in SYNTH]

def measure(root, seeds, out):
    import 引擎 as engine
    from 單位 import 模組 as units
    reader = engine._ER()
    sources = ('引擎.py', '英文讀解.py', '英文階梯/切半.json')
    fingerprints = lambda: {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in sources}
    pinned = fingerprints()
    report = {'種子': [], '分類': {}}
    rows = []
    for scope, identifier, text, gold in seeds:
        original = engine.解(text, CONTROLS)
        origin = {'來源': scope, '題號': identifier, '原題標答': str(gold), '原答': None if original['答'] is None else str(original['答']), '原路': original['路']}
        report['種子'].append(origin)
        if original['欄'] != '主' or original['答'] != gold or original['路'] != '英文讀解':
            origin['略過'] = '原題未由英文讀解在主欄答對'
            continue
        separated = cut(text)
        if separated is None:
            origin['略過'] = '問句邊界或條件未能保留'
            continue
        prefix, ask = separated
        world = before_question(reader, prefix)
        try:
            candidates = variants(reader, units, world, prefix, ask)
        except (reader.拒, units.Refusal):
            candidates = []
        candidates = [row for row in candidates if Fraction(row['標答']) != gold]
        origin['變形'] = len(candidates)
        for row in candidates:
            row.update(母題=identifier, 來源=scope, 資訊段=prefix, 原問=ask, 資訊段SHA=hashlib.sha256(prefix.encode()).hexdigest())
            rows.append(row)
    out.mkdir(parents=True, exist_ok=True)
    frozen = out / '問句變形_1203.jsonl'
    payload = ''.join((json.dumps(row, ensure_ascii=False) + '\n' for row in rows)).encode()
    frozen.write_bytes(payload)
    statistics = defaultdict(Counter)
    for row in rows:
        answer = engine.解(row['題文'], CONTROLS)
        value = answer['答'] if answer['欄'] == '主' else None
        grade = '拒' if value is None else '對' if value == Fraction(row['標答']) else '錯'
        statistics[row['來源'], row['類']][grade] += 1
        row.update(判=grade, 引擎答=str(value) if value is not None else None, 路=answer['路'], 拒因=answer['拒因'])
    report['分類'] = {scope: {kind: {j: statistics[scope, kind][j] for j in ('對', '拒', '錯')} for kind in TYPES} for scope in ('外池', '開發半', '合成')}
    report['結果'] = rows
    report['題單SHA'] = hashlib.sha256(payload).hexdigest()
    if pinned != fingerprints():
        raise RuntimeError('量測期間來源改動，結果不可歸屬同一版本')
    report['入口SHA'] = pinned
    report['開關'] = CONTROLS
    report['Python'] = sys.version.split()[0]
    (out / 'RESULT.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['分類'], ensure_ascii=False))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    measure(args.root, load_seeds(args.root), args.out)
if __name__ == '__main__':
    main()
