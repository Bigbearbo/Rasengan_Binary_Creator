# -*- coding: utf-8 -*-
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
TRACE_FIELDS = ('欄', '答', '拒因', '步驟', '標記', '路')
RULE_FIELDS = ('句型', '綁定', '守門', '動作', '所求')
SHA256 = re.compile('[0-9a-f]{64}\\Z')
SCHEMAS = {'快照': '規則對拍-v1', '規則表': '有序規則表-v1'}

def name(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} 缺少名稱')
    return value

def digest(value, label):
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise ValueError(f'{label} 不是 SHA-256')
    return value

def sha256(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def 文件指紋(data):
    return sha256(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':')))

def 規則題序(ids, 分組=None):
    if not isinstance(ids, list) or not ids:
        raise ValueError('規則觀察需要非空題號序')
    for ident in ids:
        name(ident, '題號')
    if 分組 is None:
        keys = ids
    else:
        if not isinstance(分組, list) or len(分組) != len(ids):
            raise ValueError('規則觀察的子集與題號數不同')
        keys = [json.dumps([name(group, '子集'), ident], ensure_ascii=False, separators=(',', ':')) for ident, group in zip(ids, 分組)]
    if len(keys) != len(set(keys)):
        raise ValueError('規則觀察在同一子集有重複題號，或缺少子集')
    return keys

def 判分規則題序(尺列):
    ids, 分組 = (尺列['ids'], 尺列.get('規則分組'))
    if '規則分組' in 尺列 and 分組 is None:
        raise ValueError('規則分組不能是空值')
    keys = 規則題序(ids, 分組)
    if 分組 is not None and 尺列.get('分組雜湊') != 文件指紋([list(zip(ids, 分組))]):
        raise ValueError('規則分組不符判分的分組雜湊')
    return keys

def exact(value):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int, Fraction)):
        raise ValueError('答只接受整數、精確分數字串、Fraction 或 null')
    return str(Fraction(value))

def strings(value, label):
    if not isinstance(value, list) or any((not isinstance(item, str) for item in value)):
        raise ValueError(f'{label} 必須為字串列')
    return value.copy()

def trace(result):
    missing = set(TRACE_FIELDS) - result.keys()
    if missing:
        raise ValueError(f'結果缺欄 {sorted(missing)}')
    lane = result['欄']
    if lane not in ('主', '通報', '拒'):
        raise ValueError(f'不明答欄 {lane!r}')
    answer = exact(result['答'])
    if (lane == '拒') != (answer is None):
        raise ValueError('答欄與答案不相符')
    reason = result['拒因']
    if not isinstance(reason, str):
        raise ValueError('拒因必須為字串')
    route = result['路']
    family = result.get('族')
    return {'欄': lane, '答': answer, '拒因': reason, '步驟': strings(result['步驟'], '步驟'), '標記': strings(result['標記'], '標記'), '路': name(route, '路') if route is not None else None, '族': name(family, '族') if family is not None else None}

def capture(cases, solve, *, version, contract):
    name(version, '版')
    digest(contract, '口徑')
    rows = {}
    for ident, question in cases:
        name(ident, '題號')
        if ident in rows:
            raise ValueError(f'重複題號 {ident}')
        if not isinstance(question, str) or not question.strip():
            raise ValueError(f'缺題文 {ident}')
        rows[ident] = {'題面SHA256': sha256(question), **trace(solve(question))}
    if not rows:
        raise ValueError('沒有題目')
    return {'格式': SCHEMAS['快照'], '版': version, '口徑': contract, '題': rows}

def indexed(document, mode):
    if not isinstance(document, dict) or document.get('格式') != SCHEMAS[mode]:
        raise ValueError(f'格式需要 {SCHEMAS[mode]}')
    name(document.get('版'), '版')
    digest(document.get('口徑'), '口徑')
    data = document.get('題' if mode == '快照' else '列')
    if not isinstance(data, dict if mode == '快照' else list) or not data:
        raise ValueError('證據為空或格式不符')
    return data

def first_difference(left, right, path=()):
    if type(left) is not type(right):
        return {'位置': path, '舊': left, '新': right}
    if isinstance(left, dict):
        for key in sorted(left.keys() | right.keys()):
            if key not in left or key not in right:
                return {'位置': (*path, key), '舊有': key in left, '新有': key in right}
            delta = first_difference(left[key], right[key], (*path, key))
            if delta:
                return delta
    elif isinstance(left, list):
        for index, (a, b) in enumerate(zip(left, right)):
            delta = first_difference(a, b, (*path, index))
            if delta:
                return delta
        if len(left) != len(right):
            return {'位置': (*path, min(len(left), len(right))), '舊長': len(left), '新長': len(right)}
    elif left != right:
        return {'位置': path, '舊': left, '新': right}
    return None

def compare_traces(old, new, *, family_map=None):
    family_map = {} if family_map is None else family_map
    if not isinstance(family_map, dict):
        raise ValueError('族對照必須為物件')
    for source, target in family_map.items():
        name(source, '舊族')
        name(target, '新族')
    before, after = (indexed(document, '快照') for document in (old, new))
    if old['口徑'] != new['口徑']:
        return {'狀態': '不可比', '原因': '口徑不同'}
    absent = before.keys() - after.keys()
    extra = after.keys() - before.keys()
    changed_input = []
    for ident in sorted(before.keys() | after.keys()):
        name(ident, '題號')
        for rows in (before, after):
            if ident in rows:
                digest(rows[ident].get('題面SHA256'), '題面')
        if ident not in absent and ident not in extra and (before[ident]['題面SHA256'] != after[ident]['題面SHA256']):
            changed_input.append(ident)
    if absent or extra or changed_input:
        return {'狀態': '不可比', '新缺題': sorted(absent), '新多題': sorted(extra), '題面改動': changed_input}
    differences, uncovered = ([], [])
    seen, lanes = (Counter(), Counter())
    for ident in sorted(before):
        a, b = (trace(before[ident]), trace(after[ident]))
        lanes[a['欄']] += 1
        if a['族'] is not None:
            seen[a['族']] += 1
            a['族'] = family_map.get(a['族'], a['族'])
        if a['欄'] != '拒' and (a['族'] is None or b['族'] is None):
            uncovered.append(ident)
        delta = first_difference(a, b)
        if delta:
            differences.append({'題號': ident, **delta})
    return {'狀態': '有差' if differences else '樣本一致', '題數': len(before), '舊答欄': dict(lanes), '差異': differences, '舊族觸發': dict(seen), '未觸發舊族': sorted(family_map.keys() - seen.keys()), '作答欠族欄': uncovered, '全拒': lanes['拒'] == len(before)}

def rules(document):
    parsed = []
    identifiers = set()
    for row in indexed(document, '規則表'):
        if not isinstance(row, dict) or set(row) != {*RULE_FIELDS, 'id'}:
            raise ValueError('規則列必須完整，額外語義欄也要先納入契約')
        ident = name(row['id'], '規則 ID')
        if ident in identifiers:
            raise ValueError(f'重複規則 {ident}')
        identifiers.add(ident)
        for key in RULE_FIELDS:
            if not isinstance(row[key], list):
                raise ValueError(f'{ident} 的 {key} 必須是有序列')
        if not row['句型'] or not row['所求']:
            raise ValueError(f'{ident} 缺句型或所求')
        parsed.append({key: row[key] for key in RULE_FIELDS})
    return parsed

def compare_rules(old, new):
    a, b = (rules(old), rules(new))
    if old['口徑'] != new['口徑']:
        return {'狀態': '不可比', '原因': '規則解譯器契約不同'}
    delta = first_difference(a, b)
    if delta:
        return {'狀態': '有差', '差異': delta}
    return {'狀態': '規則展開一致', '列數': len(a)}

def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f'JSON 重複鍵 {key}')
        obj[key] = value
    return obj

def invalid_number(value):
    raise ValueError(f'不接受非有限數字 {value}')

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object, parse_constant=invalid_number)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('trace', 'rules'))
    parser.add_argument('old', type=Path)
    parser.add_argument('new', type=Path)
    parser.add_argument('--family-map', type=Path)
    args = parser.parse_args()
    if args.mode == 'rules' and args.family_map:
        parser.error('--family-map 只用於 trace')
    try:
        old, new = (read_json(args.old), read_json(args.new))
        if args.mode == 'trace':
            mapping = read_json(args.family_map) if args.family_map else None
            report = compare_traces(old, new, family_map=mapping)
        else:
            report = compare_rules(old, new)
    except (ValueError, TypeError, AttributeError, KeyError, ZeroDivisionError, OSError) as error:
        report = {'狀態': '不可比', '原因': str(error)}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return {'樣本一致': 0, '規則展開一致': 0, '有差': 1, '不可比': 2}[report['狀態']]
if __name__ == '__main__':
    raise SystemExit(main())
