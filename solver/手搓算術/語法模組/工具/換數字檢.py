# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import ast
from collections import Counter
from datetime import date
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
import operator
from pathlib import Path
import random
import re
import sys
INTEGER = re.compile('(?<![\\w./,+-])(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?![\\w/+-]|[.,]\\d)')
TRAIN = re.compile('(?<![a-z0-9])train[-_\\s]+([0-9]+)(?![0-9])', re.I)
EXCLUDED = re.compile('(?:gsm8k[-_/\\\\\\s]+test|(?<![a-z0-9])test[-_\\s]+[0-9]+|保留集|盲測|驗收半|固定[-_\\s]?(?:300|500)|107[-_\\s]*(?:指紋|保留))', re.I)
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

def digest(data):
    return sha256(data).hexdigest()

def amount(value):
    literal = str(value).strip()
    if ',' in literal and (not re.fullmatch('[+-]?[0-9]{1,3}(?:,[0-9]{3})+(?:\\.[0-9]+)?', literal)):
        return None
    try:
        return Fraction(literal.replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return None

def bind(question, expression, expected):
    matches = list(INTEGER.finditer(question))
    if not matches or re.search('\\d', INTEGER.sub('', question)):
        raise ValueError('有不支援的數字字面')
    spans = {f'n{i}': m for i, m in enumerate(matches, 1)}
    values = {name: int(m[0].replace(',', '')) for name, m in spans.items()}
    if not isinstance(expression, str) or len(expression) > 240:
        raise ValueError('算式型別或長度')
    tree = ast.parse(expression.strip(), mode='eval').body
    nodes = list(ast.walk(tree))
    if len(nodes) > 90:
        raise ValueError('算式過長')
    names, constants = (set(), [])
    for node in nodes:
        if isinstance(node, ast.Name):
            if node.id not in values:
                raise ValueError('算式有未綁定槽')
            names.add(node.id)
        elif isinstance(node, ast.Constant):
            if type(node.value) is not int or not 0 <= node.value <= 10 ** 9:
                raise ValueError('只支援有界整數常數')
            constants.append(node)
        elif type(node) not in (ast.BinOp, ast.Load, *OPS):
            raise ValueError('只支援 n1、n2 與四則')
    if not names:
        by_value = {value: name for name, value in values.items()}
        if len(by_value) != len(values) or len(constants) != len(values) or set(by_value) != {node.value for node in constants}:
            raise ValueError('純數字算式無法逐一綁定')
        for node in constants:
            node.slot = by_value[node.value]
            names.add(node.slot)
    trace = []
    if evaluate(tree, values, trace) != expected:
        raise ValueError('原算式與原期望不一致')
    return (tree, spans, values, sorted(names), trace)

def evaluate(node, values, trace):
    if isinstance(node, ast.Name):
        return Fraction(values[node.id])
    if isinstance(node, ast.Constant):
        slot = getattr(node, 'slot', None)
        return Fraction(values[slot] if slot else node.value)
    a, b = (evaluate(node.left, values, trace), evaluate(node.right, values, trace))
    value = OPS[type(node.op)](a, b)
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > 256:
        raise ValueError('算式數值超出範圍')
    trace.append(value)
    return value

def variants(question, expression, expected, seed, count):
    tree, spans, old, names, base_trace = bind(question, expression, expected)
    percent = {name for name, m in spans.items() if question[m.end():].lstrip().startswith('%')}
    mutable = [name for name in names if old[name] >= 2 and (not (name in percent and old[name] == 100))]
    if not mutable:
        return
    rng = random.Random(seed)
    seen = {tuple(old.values())}
    made = 0
    for attempt in range(max(256, 192 * count)):
        new = old.copy()
        changing = mutable if attempt % 3 else [rng.choice(mutable)]
        for name in changing:
            center = old[name]
            radius = max(1, center // 3)
            lo, hi = (max(2, center - radius), center + radius)
            if name in percent:
                lo, hi = (lo, min(99, hi)) if center < 100 else (max(101, lo), hi)
            new[name] = rng.randint(lo, hi)
        key = tuple(new.values())
        if key in seen:
            continue
        seen.add(key)
        trace = []
        try:
            target = evaluate(tree, new, trace)
        except (ZeroDivisionError, ValueError):
            continue
        if target.denominator != 1 or target < 0 or target == expected:
            continue
        if any((b.denominator == 1 and a.denominator != 1 or b >= 0 > a for b, a in zip(base_trace, trace))):
            continue
        changed = {k: [old[k], new[k]] for k in old if old[k] != new[k]}
        modified = question
        for name in reversed(changed):
            m = spans[name]
            number = f'{new[name]:,}' if ',' in m[0] else str(new[name])
            modified = modified[:m.start()] + number + modified[m.end():]
        yield (modified, target, changed)
        made += 1
        if made >= count:
            return

def protected(card, question, is_held, fingerprints):
    record = json.dumps(card, ensure_ascii=False)
    if EXCLUDED.search(record) or re.search('"(?:split|切分)"\\s*:\\s*"test"', record, re.I) or card.get('用途') == '保留':
        return True
    if digest(question.encode()) in fingerprints:
        return True
    return any((is_held(f'train-{int(n)}') for n in sorted(set(TRAIN.findall(record)))))

def score(solve, question, target):
    result = solve(question)
    given = result.get('value')
    value = amount(given)
    family = next((str(s) for s in reversed(result.get('過程') or []) if '樣板' in str(s) or '族' in str(s)), '')
    return {'判': '拒' if result.get('status') != 'ok' else '對' if value == target else '錯', '答': str(value) if value is not None else given, '路': result.get('路由') or '', '路細': family, '拒因': result.get('拒因') or ''}

def audit(paths, recipes, history, fingerprints, solve, args):
    rows, groups = ([], {})
    scanned = 0
    for path in paths:
        dataset = path.stem
        for line_no, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
            if not line.strip():
                continue
            card = json.loads(line)
            family = str(card.get('族') or '未標族')
            if args.族 and (not any((name in dataset or name in family for name in args.族))):
                continue
            if scanned >= args.上限:
                return (rows, groups, True)
            scanned += 1
            group = groups.setdefault((dataset, family), Counter())
            group['掃描'] += 1
            pid = str(card.get('題號') or f'{path.name}:{line_no}')
            question = card.get('題')
            if not isinstance(question, str) or not question.strip():
                group['無題文'] += 1
                continue
            if protected(card, question, history, fingerprints):
                group['範圍排除'] += 1
                continue
            exp = amount(card.get('期望'))
            if exp is None or exp.denominator != 1 or exp < 0:
                group['原期望不合'] += 1
                continue
            expression, origin = (card.get('算式'), '卡片')
            if not expression:
                recipe = recipes.get(pid)
                if recipe is None:
                    group['無算式'] += 1
                    continue
                if digest(question.encode()) != recipe['題文SHA256']:
                    group['算式題文變動'] += 1
                    continue
                expression, origin = (recipe['算式'], '人工對照')
            seed = int(digest(f'{args.seed}|{dataset}|{pid}|{question}'.encode()), 16)
            try:
                generated = []
                for variant in variants(question, expression, exp, seed, args.每卡):
                    if digest(variant[0].encode()) in fingerprints:
                        group['變體範圍排除'] += 1
                    else:
                        generated.append(variant)
            except (ValueError, SyntaxError, ZeroDivisionError):
                group['算式或槽位不合'] += 1
                continue
            if not generated:
                group['無有效換數'] += 1
                continue
            group['採用原卡'] += 1
            group['少於每卡'] += int(len(generated) < args.每卡)
            original = score(solve, question, exp)
            group[f"原卡{original['判']}"] += 1
            for index, (variant, target, slots) in enumerate(generated, 1):
                result = score(solve, variant, target)
                regression = original['判'] == '對' and result['判'] == '錯'
                group[result['判']] += 1
                group['原對換錯'] += int(regression)
                rows.append({'檔': dataset, '族': family, '題號': pid, '序': index, '算式': expression, '算式來源': origin, '原題': question, '原期望': str(exp), '原': original, '換題': variant, '換後期望': str(target), '換槽': slots, '換': result, '原對換錯': regression})
    return (rows, groups, False)

def output(folder, rows, groups, capped, args, hashes):
    folder.mkdir(parents=True, exist_ok=True)
    name = f'換數字檢_{date.today():%Y%m%d}'
    ordering = sorted(groups, key=lambda key: (-groups[key]['錯'], -groups[key]['拒'], key))
    counts = sum(groups.values(), Counter())
    text = ['# 換數字一致性檢查', '', f'入口 英文讀解.解。seed {args.seed}，每卡至多 {args.每卡}，掃卡上限 {args.上限}。', f"掃描 {counts['掃描']} 張，採用 {counts['採用原卡']} 張，變體 {len(rows)} 組。", f"對 {counts['對']}／拒 {counts['拒']}／錯 {counts['錯']}。原卡對、換數字後錯 {counts['原對換錯']} 組。", '', '| 檔／族 | 原卡採用 / 掃描 | 對 | 拒 | 錯 | 原對換錯 |', '|---|---:|---:|---:|---:|---:|']
    for key in ordering:
        c = groups[key]
        header = '／'.join((part.replace('|', '\\|') for part in key))
        text.append(f"| {header} | {c['採用原卡']} / {c['掃描']} | {c['對']} | {c['拒']} | {c['錯']} | {c['原對換錯']} |")
    text.extend(('', '## 跳過與不足', ''))
    reasons = ('範圍排除', '變體範圍排除', '無算式', '無題文', '原期望不合', '算式題文變動', '算式或槽位不合', '無有效換數', '少於每卡')
    text.extend((f'- {key} {counts[key]}' for key in reasons))
    if capped:
        text.append('- 已到掃卡上限。')
    text.extend(('', '## 錯例', ''))
    wrong = [row for row in rows if row['換']['判'] == '錯']
    for row in sorted(wrong, key=lambda row: (not row['原對換錯'], row['檔'], row['題號'], row['序'])):
        label = '（原對換錯）' if row['原對換錯'] else ''
        text.extend((f"### {row['題號']}／{row['序']}{label}", '', f"- 原題 {row['原題']}", f"- 換題 {row['換題']}", f"- 期望 {row['換後期望']}，引擎答 {row['換']['答']}，路 {row['換']['路']} {row['換']['路細']}", ''))
    if not wrong:
        text.extend(('本批未觀察到錯答。', ''))
    text.extend(('## 來源指紋', '', *(f'- {file} {sha}' for file, sha in sorted(hashes.items()))))
    summary = {'類': '摘要', '來源SHA256': hashes, 'seed': args.seed, '合計': counts, '達上限': capped, '族': [{'檔': k[0], '族': k[1], '計數': groups[k]} for k in ordering]}
    for ext, data in (('md', '\n'.join(text) + '\n'), ('jsonl', ''.join((json.dumps(row, ensure_ascii=False, default=str) + '\n' for row in [summary, *rows])))):
        final = folder / f'{name}.{ext}'
        staging = final.with_suffix(f'.{ext}.tmp')
        staging.write_bytes(data.encode())
        staging.replace(final)
    print(json.dumps({'總': dict(counts), '變體': len(rows)}, ensure_ascii=False))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--根', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--族', action='append', help='檔名或族名子串，可重複')
    p.add_argument('--檔', action='append', help='只掃指定變形卡檔名（含 .jsonl），可重複')
    p.add_argument('--每卡', type=int, default=5)
    p.add_argument('--上限', type=int, default=500)
    p.add_argument('--seed', type=int, default=20261204)
    p.add_argument('--算式清單', type=Path, help='題號對應算式與題文SHA256 的人工核對 JSON')
    p.add_argument('--輸出', type=Path)
    args = p.parse_args()
    if not 1 <= args.每卡 <= 50 or args.上限 < 1:
        p.error('每卡 1～50，掃描上限至少 1')
    root = args.根.resolve()
    paths = sorted((path for path in (root / '分層' / '變形卡').glob('*.jsonl') if not EXCLUDED.search(path.stem)))
    if args.檔:
        selected = set(args.檔)
        paths = [path for path in paths if path.name in selected]
        missing = selected - {path.name for path in paths}
        if missing:
            p.error(f"找不到可用變形卡：{', '.join(sorted(missing))}")
    if not paths:
        p.error('找不到符合範圍的變形卡')
    source = [Path(__file__).resolve(), *paths, *(root / path for path in ('英文讀解.py', '英文樣板_使用者規則一.py', '英文樣板_A1五十三.py', '取題.py', '資訊句/範圍守門.py'))]
    source = [path for path in source if path.is_file()]
    if args.算式清單:
        source.append(args.算式清單)
    frozen = {path.name: digest(path.read_bytes()) for path in source}
    recipes = json.loads(args.算式清單.read_text(encoding='utf-8-sig')) if args.算式清單 else {}
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(root / '資訊句'))
    from 取題 import 是保留
    from 範圍守門 import 排除
    from 英文讀解 import 解
    _, fingerprints = 排除()
    rows, groups, capped = audit(paths, recipes, lru_cache(maxsize=None)(是保留), fingerprints, 解, args)
    if frozen != {path.name: digest(path.read_bytes()) for path in source}:
        raise SystemExit('跑批期間卡片、算式或讀解來源有變動，請用固定快照重跑')
    output(args.輸出 or root.parents[2] / '解題入口' / '紀錄', rows, groups, capped, args, frozen)
if __name__ == '__main__':
    main()
