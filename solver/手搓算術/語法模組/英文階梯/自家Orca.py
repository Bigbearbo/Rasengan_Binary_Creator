# -*- coding: utf-8 -*-
import argparse
import hashlib
import json
import random
import re
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path

def _read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def _sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def _source_rows(raw, wanted):
    if not wanted:
        return {}
    found = {}
    with raw.open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            key = row['id']
            if key in wanted:
                if key in found:
                    raise ValueError(f'重複原題 {key}')
                found[key] = row['question']
                if found.keys() == wanted:
                    return found
    raise ValueError(f'缺原題 {sorted(wanted - found.keys())}')

def _原創正規化(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())

def _納入原創(catalog, path, seal_root, protected_ids, protected_hashes, similarity):
    registry = _read(path)
    if registry.get('schema') != 'reviewed-authored-orca-sources-v1':
        raise ValueError('原創來源清單格式不符')
    references = []
    reserved = set()
    known_batches = set()
    for entry in registry['sources']:
        source, rows = (entry['source'], entry['rows'])
        batch = source['batch']
        if not re.fullmatch('OURORCA-AUTH[0-9]+-[0-9]{8}', batch) or batch in known_batches or source.get('dataset') != 'ourorca-authored-v1' or (source.get('split') != 'development') or (source.get('provenance') != 'self-authored'):
            raise ValueError('原創來源身分不符或重複')
        known_batches.add(batch)
        seal_bytes = (seal_root / batch / '分割收據.json').read_bytes()
        if hashlib.sha256(seal_bytes).hexdigest() != source['split_receipt_sha256']:
            raise ValueError(f'封存收據指紋不符 {batch}')
        seal = json.loads(seal_bytes)
        if seal['batch'] != batch or seal['source_candidate_sha256'] != source['candidate_sha256'] or seal['source_teacher_sha256'] != source['teacher_sha256']:
            raise ValueError(f'原創來件與封存收據不符 {batch}')
        held = seal['held_out_normalized_sha256']
        supplement_ids = source.get('supplementary_revision_ids', [])
        if not isinstance(supplement_ids, list) or any((not isinstance(key, str) for key in supplement_ids)):
            raise ValueError(f'原創補件題號格式不符 {batch}')
        supplements = set(supplement_ids)
        admitted_supplements = {r['id'] for r in rows if r['id'] in supplements and type(r['revision']) is int and (r['revision'] > 0)}
        if len(supplements) != len(supplement_ids) or admitted_supplements != supplements:
            raise ValueError(f'原創補件未逐一對應正修訂版 {batch}')
        if len(held) != seal['held_out_count'] or len(set(held)) != len(held) or len(rows) - len(supplements) > seal['development_count']:
            raise ValueError(f'原創切分或數量不符 {batch}')
        reserved.update(held)
        ordered = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        if _sha(ordered) != source['rows_sha256']:
            raise ValueError(f'原創核准題文指紋不符 {batch}')
        references.append((batch, source, rows))
    version_ids = {r['id'] for r in catalog['rows']}
    normalized = {_sha(_原創正規化(r['question'])): r['original_id'] for r in catalog['rows']}
    originals = {}
    for batch, _, rows in references:
        for row in rows:
            key, original_id, revision = (row['id'], row['original_id'], row['revision'])
            question = row['question']
            expected = row['expected']
            if not re.fullmatch('ourorca-auth-[0-9]{6}', original_id) or type(revision) is not int or revision < 0 or (key != (original_id if revision == 0 else f'{original_id}-v{revision}')) or (key in version_ids) or (row['source_ref'] != batch):
                raise ValueError(f'原創題號、版本或來源不符 {key}')
            original = question if revision == 0 else row['original_question']
            original_hash = _sha(original)
            if original_hash != row['original_question_sha256'] or originals.setdefault(original_id, original_hash) != original_hash or original_id in protected_ids or (key in protected_ids):
                raise ValueError(f'原創題觸及來源、封存或去重守門 {key}')
            for text in dict.fromkeys((question, original)):
                normalized_hash = _sha(_原創正規化(text))
                if _sha(text) in protected_hashes or normalized_hash in reserved or normalized.setdefault(normalized_hash, original_id) != original_id or similarity.相似(text):
                    raise ValueError(f'原創題觸及封存或去重守門 {key}')
            if row['pool'] not in {'主池', '長尾'} or not all((row[k].strip() for k in ('question', 'concept', 'note', 'verification'))) or (not re.fullmatch('-?\\d+(?:/\\d+)?', expected)) or (str(Fraction(expected)) != expected):
                raise ValueError(f'原創題缺必要欄位或精確標答 {key}')
            version_ids.add(key)
            catalog['rows'].append(row)
    catalog['authored_sources'] = [source for _, source, _ in references]
    return catalog

def 建庫(module_dir, review_path):
    sys.path.insert(0, str(module_dir))
    try:
        import 抽題
    finally:
        sys.path.pop(0)
    index = _read(module_dir / '英文階梯' / 'orca池.json')
    review = _read(review_path)
    if review['source'] != index['來源']:
        raise ValueError('原題來源版本不符')
    if review.get('schema') != 'reviewed-orca-catalog-v1':
        raise ValueError('審核清單格式不符')
    candidates = review['rows']
    admitted = {key for key, _, sealed in index['列'] if sealed == 0}
    ids = {row['id'] for row in candidates}
    if ids - admitted:
        raise ValueError(f'題號不在可用索引 {sorted(ids - admitted)}')
    originals = _source_rows(Path(index['原始檔']), ids)
    protected_ids, protected_hashes = 抽題._守門().排除()
    blind_ids, blind_hashes = 抽題._盲測500()
    similarity = 抽題.相似檢查()
    result = {}
    for row in candidates:
        key = row['id']
        original = originals[key]
        question = row['question']
        variant = row['revision']
        if type(variant) is not int or variant < 0:
            raise ValueError(f'版本非法 {key}')
        version_id = key if variant == 0 else f'{key}-v{variant}'
        if version_id in result or not re.fullmatch('orca-[0-9]{6}', key):
            raise ValueError(f'重複或非法題號 {version_id}')
        if _sha(original) != row['original_question_sha256']:
            raise ValueError(f'原題指紋不符 {key}')
        if variant == 0 and original != question:
            raise ValueError(f'原版題文遭改寫 {key}')
        if key in protected_ids or key in blind_ids or any((_sha(q) in protected_hashes or _sha(q) in blind_hashes or similarity.相似(q) for q in dict.fromkeys((original, question)))):
            raise ValueError(f'題目觸及封存邊界 {version_id}')
        if row['pool'] not in {'主池', '長尾'} or not all((row[field].strip() for field in ('question', 'concept', 'note', 'verification'))):
            raise ValueError(f'欠缺題型或核對依據 {version_id}')
        expected = row['expected']
        if not re.fullmatch('-?\\d+(?:/\\d+)?', expected) or str(Fraction(expected)) != expected:
            raise ValueError(f'需最簡精確標答 {version_id}')
        result[version_id] = {'id': version_id, 'original_id': key, 'original_question_sha256': _sha(original), **{field: row[field] for field in ('revision', 'question', 'expected', 'unit', 'pool', 'concept', 'note', 'verification')}}
    catalog = {'schema': 'our-orca-v1', 'source': index['來源'], 'rows': list(result.values())}
    authored = review_path.with_name('自家Orca_原創來源.json')
    if review_path.name == '自家Orca_審核.json' and authored.exists():
        seal_root = module_dir.resolve().parents[2] / '封存' / 'GPT出題'
        return _納入原創(catalog, authored, seal_root, protected_ids | blind_ids, protected_hashes | blind_hashes, similarity)
    return catalog

def 抽題(count, *, pool='主池', seed=0, exclude=(), catalog=None):
    if pool not in {'主池', '長尾'} or type(count) is not int or count < 0:
        raise ValueError('請給有效的題池及非負題數')
    data = _read(catalog or Path(__file__).with_suffix('.json'))
    if data.get('schema') != 'our-orca-v1':
        raise ValueError('題庫格式不符')
    exclude = set(exclude)
    eligible = (r for r in data['rows'] if r['original_id'] not in exclude)
    latest = {}
    for row in eligible:
        key = row['original_id']
        if key not in latest or row['revision'] > latest[key]['revision']:
            latest[key] = row
    keys = sorted((key for key, row in latest.items() if row['pool'] == pool and row['id'] not in exclude))
    if count > len(keys):
        raise ValueError(f'{pool}只有 {len(keys)} 題可抽，要求 {count} 題')
    drawn = (latest[key] for key in random.Random(seed).sample(keys, count))
    return [(r['id'], r['question'], r['expected'], '自家Orca/' + pool) for r in drawn]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    build = commands.add_parser('建')
    build.add_argument('review', type=Path)
    build.add_argument('--module-dir', type=Path, default=Path(__file__).resolve().parents[1])
    draw = commands.add_parser('抽')
    draw.add_argument('count', type=int)
    draw.add_argument('--池', choices=('主池', '長尾'), default='主池')
    draw.add_argument('--seed', type=int, default=0)
    draw.add_argument('--catalog', type=Path)
    args = parser.parse_args()
    if args.command == '建':
        value = 建庫(args.module_dir, args.review)
    else:
        value = 抽題(args.count, pool=args.池, seed=args.seed, catalog=args.catalog)
    print(json.dumps(value, ensure_ascii=False, indent=2))
if __name__ == '__main__':
    main()
