# -*- coding: utf-8 -*-
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
MODULE = PurePosixPath('專案/手搓算術/語法模組')
UNIT_TABLE = MODULE.parent / '轉換庫/轉換表.json'
GATE_GROUPS = {'Gemini數詞容器': 30, 'Gemini場所搬移': 30, 'Gemini上位總稱': 30, 'Gemini比較說法': 40, 'Gemini速率時間': 40}
COUNTS = {'GPT': 44, 'Gemini數詞': 40, 'Gemini場所': 30, 'Gemini補物': 25, '換問句': 20, **GATE_GROUPS}
PROTECTED = re.compile('盲測|保留題|保留集|驗收半|隨機驗收|gsm8k[ _-]*test|holdout', re.I)

def write(path, data):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')
    tmp.replace(path)

def load_cards(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    cases = data['cards']
    counts = Counter((c['group'] for c in cases))
    fixed_counts = {key: value for key, value in counts.items() if key != 'GPT'}
    if fixed_counts != {key: value for key, value in COUNTS.items() if key != 'GPT'}:
        raise ValueError(f'題數不符：{counts}')
    if data['GPT預期'] != 79 or not COUNTS['GPT'] <= counts['GPT'] <= 79:
        raise ValueError('GPT 題數不符')
    if len({c['id'] for c in cases}) != len(cases):
        raise ValueError('題號重複')
    for case in cases:
        if not case['question'].strip():
            raise ValueError(f"缺原文：{case['id']}")
        if case['answer'] is not None:
            Fraction(case['answer'])
    return cases

def score(value, case, reason=''):
    if case['note'] == '爭議':
        return '爭議'
    if case['note'] == 'conditional':
        return '待審'
    if value is None:
        if case['note'] == 'contradiction' and '矛盾' not in reason:
            return '拒'
        return '對' if case['answer'] is None else '拒'
    if case['answer'] is None:
        return '錯'
    return '對' if Fraction(str(value)) == Fraction(case['answer']) else '錯'

def run_answer(call, case):
    try:
        value, reason = call()
        if reason.startswith(('例外', '樹例外', '主線例外', '模擬例外')):
            return dict(status='例外', answer=None, reason=reason)
        return dict(status=score(value, case, reason), answer=None if value is None else str(value), reason=reason)
    except Exception as error:
        return dict(status='例外', answer=None, reason=f'{type(error).__name__}: {error}')

def split_table(table):
    lines = (line.split('#', 1)[0].strip() for line in (table or '').splitlines())
    facts, goals = ([], [])
    for line in filter(None, lines):
        (goals if line.startswith('問') else facts).append(line)
    return (sorted(facts), goals)

def roundtrip(table, value, grids, simulator):
    record = {'status': '沒表'}
    if not table:
        return record
    try:
        names, cells = grids._格自表(table)
        translated = grids.表自格(cells, names)
        facts, goals = split_table(table)
        new_facts, new_goals = split_table(translated)
        record.update(original_goal=goals, converted_goal=new_goals, facts_exact=facts == new_facts, goal_exact=goals == new_goals)
        rows = simulator.模擬(translated)
        if len(rows) != 1:
            return dict(record, status='所求筆數差異', goal_count=len(rows))
        new_value = rows[0]['值']
        return dict(record, status='拒' if new_value is None else '同答' if new_value == value else '異答', value=None if new_value is None else str(new_value), reason=rows[0].get('拒因', ''))
    except Exception as error:
        return dict(record, status='例外', reason=f'{type(error).__name__}: {error}')

def worker(args):
    import importlib.util
    module = args.module.resolve()
    sys.path[:0] = [str(module / '造表線'), str(module)]
    import 三線合併 as grids
    import 入口 as entry
    import 造表2 as tree_engine
    import 因果模擬 as simulator
    from 英文讀解 import EJ
    if not callable(EJ.數字詞):
        raise RuntimeError('版本快照沒有可用的數字詞前處理')
    if not args.tree_only:
        import 引擎 as engine
    cards = load_cards(args.cards)
    if args.limit:
        cards = [c for group in COUNTS for c in [x for x in cards if x['group'] == group][:args.limit]]
    results = {}
    for card in cards:
        q = card['question']
        tree = {}

        def tree_answer():
            tree.update(entry._樹(q))
            return (tree['答'], tree.get('拒因', ''))

        def main_answer():
            result = engine._解(q)
            delivered = result.get('答') if result.get('欄') == '主' else None
            return (delivered, str(result.get('拒因') or result.get('欄') or ''))
        main = dict(status='未跑', answer=None, reason='只樹') if args.tree_only else run_answer(main_answer, card)
        row = dict(card, tree=run_answer(tree_answer, card), main=main)
        table = tree.get('表')
        if card['family']:
            try:
                fact_table = table or tree_engine.造(q)[0]
                row['facts'], row['goal'] = split_table(fact_table) if fact_table else (None, None)
            except Exception as error:
                row['facts'], row['goal'] = (None, None)
                row['fact_error'] = f'{type(error).__name__}: {error}'
        row['roundtrip'] = roundtrip(table, tree.get('答'), grids, simulator)
        results[card['id']] = row
    by_group = defaultdict(list)
    for row in results.values():
        if row['family']:
            by_group[row['family']].append(row)
    questions = {}
    for name, rows in by_group.items():
        all_tables = len(rows) > 1 and all((row['facts'] is not None for row in rows))
        questions[name] = ('同表' if all((row['facts'] == rows[0]['facts'] for row in rows)) else '不同表') if all_tables else '無法比較'
    groups = {}
    for group in COUNTS:
        rows = [row for row in results.values() if row['group'] == group]
        groups[group] = {arm: Counter((row[arm]['status'] for row in rows)) for arm in ('tree', 'main')}
    write(args.out, {'commit': args.commit, 'tree_only': args.tree_only, 'snapshot': 'tracked grammar assets <= 2 MB and shared unit table; named holdouts excluded', 'fixture_sha256': hashlib.sha256(args.cards.read_bytes()).hexdigest(), 'dependencies_found': {name: importlib.util.find_spec(name) is not None for name in ('nltk', 'sympy')}, 'GPT缺件': 79 - sum((c['group'] == 'GPT' for c in load_cards(args.cards))), 'groups': groups, 'question_invariance': questions, 'roundtrip_counts': Counter((row['roundtrip']['status'] for row in results.values())), 'rows': results})

def snapshot(repo, commit, dest):
    git = ['git', '-c', f'safe.directory={repo.as_posix()}', '-C', str(repo)]
    tree = subprocess.check_output([*git, 'ls-tree', '-rlz', commit, '--', str(MODULE), str(UNIT_TABLE)])
    selected = []
    for item in filter(None, tree.decode('utf-8').split('\x00')):
        header, path = item.split('\t', 1)
        mode, kind, sha, size = header.split()
        file_path = PurePosixPath(path)
        relative = file_path.relative_to(MODULE) if file_path != UNIT_TABLE else file_path.name
        if kind != 'blob' or mode not in {'100644', '100755'} or int(size) > 2000000:
            continue
        if file_path == UNIT_TABLE:
            selected.append((path, sha, int(size)))
            continue
        if PROTECTED.search(str(relative)) or any((part.startswith('.') or part == '__pycache__' for part in relative.parts)):
            continue
        is_concept_data = relative.suffix == '.jsonl' and (relative.name == '概念表.jsonl' or '概念表_分' in relative.parts or '候選規則' in relative.parts or (relative.name in {'訂正候選.jsonl', '訂正.jsonl', '說法表.jsonl', '副詞情態表.jsonl'}))
        if is_concept_data or relative.suffix in {'.py', '.json', '.txt', '.tsv', '.csv', '.toml', '.yaml', '.yml'}:
            selected.append((path, sha, int(size)))
    with subprocess.Popen([*git, 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as reader:
        for path, sha, size in selected:
            reader.stdin.write((sha + '\n').encode('ascii'))
            reader.stdin.flush()
            header = reader.stdout.readline().decode('ascii').strip()
            if header != f'{sha} blob {size}':
                raise OSError(f'Git blob 與清單不符：{path}')
            blob = reader.stdout.read(size)
            if len(blob) != size or reader.stdout.read(1) != b'\n':
                raise OSError(f'Git blob 不完整：{path}')
            target = dest.joinpath(*PurePosixPath(path).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(blob)
        reader.stdin.close()
        if reader.wait() != 0:
            raise OSError('git cat-file 失敗')
    return dest.joinpath(*MODULE.parts)

def resolve(repo, revision):
    return subprocess.check_output(['git', '-c', f'safe.directory={repo.as_posix()}', '-C', str(repo), 'rev-parse', '--verify', '--end-of-options', revision + '^{commit}'], text=True).strip()

def compare(old, new):
    if old['fixture_sha256'] != new['fixture_sha256'] or old['rows'].keys() != new['rows'].keys():
        raise ValueError('題集或篩選不同，不做跨版比較')
    if old['dependencies_found'] != new['dependencies_found'] or old['tree_only'] != new['tree_only']:
        raise ValueError('執行環境不同，不做跨版比較')
    changes = []
    for key, row in new['rows'].items():
        for arm in ('tree', 'main'):
            before, after = (old['rows'][key][arm], row[arm])
            if before != after:
                changes.append(dict(id=key, group=row['group'], arm=arm, before=before, after=after))
    structures = [key for key, row in new['rows'].items() if row['roundtrip'] != old['rows'][key]['roundtrip'] or row.get('facts') != old['rows'][key].get('facts')]
    return {'base': old['commit'], 'changes': changes, 'structure_changes': structures, 'new_errors': [r for r in changes if r['after']['status'] == '錯' and r['before']['status'] != '錯']}

def gate_worker(args):
    module = args.module.resolve()
    sys.path.insert(0, str(module))
    import 引擎 as engine
    import 造表線接主答 as hook
    import 三線_造表線 as reader
    from 英文讀解 import EJ
    if not callable(EJ.數字詞):
        raise RuntimeError('版本快照沒有可用的數字詞前處理')
    if not reader.開() or '造表線_接主答' not in engine._解.__code__.co_consts:
        raise RuntimeError('該版引擎沒有接樹開關')
    cards = [row for row in load_cards(args.cards) if row['group'] in GATE_GROUPS]
    results = {}
    calls = []
    hook_calls = []
    original_hook = hook.掛

    def observe_hook(q, result):
        hook_calls.append(hook.檔位())
        return original_hook(q, result)
    hook.掛 = observe_hook
    original_read = reader.造表

    def observe(*parts, **options):
        try:
            result = original_read(*parts, **options)
        except Exception as error:
            calls.append(f'造表工人失敗 {type(error).__name__}')
            raise
        calls.append(str(result.get('說') or ''))
        return result
    reader.造表 = observe
    for card in cards:
        route = None
        calls.clear()
        hook_calls.clear()

        def answer():
            nonlocal route
            result = engine.解(card['question'], [f'造表線_接主答={args.gate_arm}'])
            route = result.get('路')
            value = result.get('答') if result.get('欄') == '主' else None
            return (value, str(result.get('拒因') or result.get('欄') or ''))
        row = run_answer(answer, card)
        failures = [msg for msg in calls if msg.startswith(('造表工人逾時', '造表工人失敗', '造表工人結束'))]
        if failures or hook._敗['次'] >= 2:
            row.update(status='例外', reason='；'.join(failures) or '接樹已停用')
        results[card['id']] = {'group': card['group'], 'note': card['note'], **row, 'route': route, '樹讀取': len(calls), '接樹檔位': hook_calls[:]}
    write(args.out, results)

def gate_tree_worker(args):
    module = args.module.resolve()
    sys.path[:0] = [str(module / '造表線'), str(module)]
    import 入口 as entry
    results = {}
    for card in load_cards(args.cards):
        if card['group'] not in GATE_GROUPS:
            continue

        def answer():
            result = entry._樹(card['question'])
            return (result['答'], str(result.get('拒因') or ''))
        results[card['id']] = {'group': card['group'], **run_answer(answer, card)}
    write(args.out, results)

def independent_answers(main, tree):
    if main.keys() != tree.keys() or any((main[key]['group'] != tree[key]['group'] for key in main)):
        raise ValueError('獨立讀法題號或分組不一致')
    totals = {'同答': {'題數': 0, '錯': 0}, '異答': {'題數': 0, '樹對': 0, '主對': 0}, '僅樹答': {'題數': 0, '錯': 0}, '僅主答': {'題數': 0, '錯': 0}, '皆未答': {'題數': 0}, '爭議': {'題數': 0}, '例外': {'題數': 0}}
    by_id = {}
    for key, m in main.items():
        t = tree[key]
        if '例外' in (m['status'], t['status']):
            group = '例外'
        elif '爭議' in (m['status'], t['status']):
            group = '爭議'
        elif m['answer'] is not None and t['answer'] is not None:
            if Fraction(m['answer']) == Fraction(t['answer']):
                group = '同答'
                totals[group]['錯'] += m['status'] == '錯'
            else:
                group = '異答'
                totals[group]['樹對'] += t['status'] == '對'
                totals[group]['主對'] += m['status'] == '對'
        elif t['answer'] is not None:
            group = '僅樹答'
            totals[group]['錯'] += t['status'] == '錯'
        elif m['answer'] is not None:
            group = '僅主答'
            totals[group]['錯'] += m['status'] == '錯'
        else:
            group = '皆未答'
        totals[group]['題數'] += 1
        by_id[key] = group
    return {'計數': totals, '逐題分類': by_id}

def gate_verdict(before, after):
    if before.keys() != after.keys() or len(after) != sum(GATE_GROUPS.values()):
        raise ValueError('開關兩臂應有同一組完整題號')
    if any((before[key]['group'] != after[key]['group'] for key in after)):
        raise ValueError('開關兩臂分組不同')
    if Counter((row['group'] for row in after.values())) != GATE_GROUPS:
        raise ValueError('開關兩臂分組題數不同')
    return {'新錯': [key for key in after if before[key]['status'] != '錯' and after[key]['status'] == '錯'], '例外': [key for key in after if '例外' in (before[key]['status'], after[key]['status'])], '對轉拒': [key for key in after if before[key]['status'] == '對' and after[key]['status'] == '拒'], '分組': {group: {arm: Counter((row['status'] for row in rows.values() if row['group'] == group)) for arm, rows in (('關', before), ('開', after))} for group in GATE_GROUPS}}

def run_tree_gate(args, repo):
    commit = resolve(repo, args.revision)
    env = dict(os.environ, 語言服務_開='0', 倉鼠自查候選='0', 思考迴圈_標記收='0', 引擎預熱='0', 引擎後備秒='0', PYTHONUTF8='1', PYTHONIOENCODING='utf-8', 三線_造表線='1', 造表線_接主答_範圍='族', 造表線_接主答_異='駁', 造表線_接主答_駁='1')
    results = []
    with tempfile.TemporaryDirectory(dir=args.out.parent, prefix='tree-gate-') as tmp:
        sandbox = Path(tmp)
        module = snapshot(repo, commit, sandbox)
        for arm in ('0', args.tree_gate):
            out = sandbox / f'receipt-{arm}.json'
            subprocess.run([sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), '--module', str(module), '--閘臂', arm, '--題', str(args.cards), '--出', str(out)], check=True, cwd=module, env=env, timeout=900)
            results.append(json.loads(out.read_text(encoding='utf-8')))
        tree_out = sandbox / 'receipt-tree.json'
        subprocess.run([sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), '--module', str(module), '--閘樹', '--題', str(args.cards), '--出', str(tree_out)], check=True, cwd=module, env=env, timeout=900)
        tree = json.loads(tree_out.read_text(encoding='utf-8'))
    if any((row['接樹檔位'] for row in results[0].values())):
        raise RuntimeError('關臂進了接樹入口')
    reached = [mode for row in results[1].values() for mode in row['接樹檔位']]
    if set(reached) != {args.tree_gate}:
        raise RuntimeError('開臂未進指定接樹檔位')
    verdict = gate_verdict(*results)
    counts = {arm: sum((row['樹讀取'] for row in rows.values())) for arm, rows in zip(('關', '開'), results)}
    if args.tree_gate == '族先' and (not counts['開']):
        raise RuntimeError('開臂未實際跑造表線')
    overlap = independent_answers(results[0], tree)
    passed = not (verdict['新錯'] or verdict['例外'] or overlap['計數']['例外']['題數'])
    report = {'版': commit, '開關': args.tree_gate, '題集SHA256': hashlib.sha256(args.cards.read_bytes()).hexdigest(), '通過': passed, '樹讀取': counts, '獨立答覆': overlap['計數'], **verdict}
    write(args.out, {**report, '關': results[0], '開': results[1], '樹': tree, '獨立逐題分類': overlap['逐題分類']})
    print(json.dumps(report, ensure_ascii=False))
    return 0 if passed else 1

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--版', dest='revision', default='HEAD')
    parser.add_argument('--基', dest='base')
    parser.add_argument('--題', dest='cards', type=Path, default=Path(__file__).with_name('合併回歸卡_題.json'))
    parser.add_argument('--庫', dest='repo', type=Path)
    parser.add_argument('--出', dest='out', type=Path, default=Path('合併回歸卡_結果.json'))
    parser.add_argument('--只樹', dest='tree_only', action='store_true', help='只跑樹與表格，不量主線')
    parser.add_argument('--每組', dest='limit', type=int, default=0, help='冒煙測試時限制每組題數')
    parser.add_argument('--module', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('--commit', help=argparse.SUPPRESS)
    parser.add_argument('--開樹閘', choices=('族先', '拒才試'), dest='tree_gate', help='同一版跑 g11～g15 主欄兩臂及樹獨立結果，新錯或例外退出 1')
    parser.add_argument('--閘臂', dest='gate_arm', choices=('0', '族先', '拒才試'), help=argparse.SUPPRESS)
    parser.add_argument('--閘樹', action='store_true', dest='gate_tree', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.limit < 0:
        parser.error('--每組 不能小於零')
    if args.module:
        if args.gate_tree:
            gate_tree_worker(args)
        elif args.gate_arm:
            gate_worker(args)
        else:
            worker(args)
        return
    args.cards = args.cards.resolve()
    args.out = args.out.resolve()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    repo = args.repo
    if repo is None:
        repo = next((p for p in Path(__file__).resolve().parents if (p / '.git').exists()), None)
        if repo is None:
            parser.error('請以 --庫 指定共用 Git 根目錄')
    repo = repo.resolve()
    if args.tree_gate:
        if args.base or args.tree_only or args.limit:
            parser.error('--開樹閘 使用同版完整 170 題，不能加 --基、--只樹或 --每組')
        raise SystemExit(run_tree_gate(args, repo))
    commits = [resolve(repo, rev) for rev in ([args.base] if args.base else []) + [args.revision]]
    env = dict(os.environ, 語言服務_開='0', 倉鼠自查候選='0', 思考迴圈_標記收='0', 引擎預熱='0', 引擎後備秒='0', PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    runs = {}
    for commit in dict.fromkeys(commits):
        with tempfile.TemporaryDirectory(dir=args.out.parent, prefix='merge-455-') as tmp:
            sandbox = Path(tmp)
            module = snapshot(repo, commit, sandbox)
            out = sandbox / 'receipt.json'
            command = [sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), '--module', str(module), '--commit', commit, '--題', str(args.cards), '--出', str(out), '--每組', str(args.limit)]
            if args.tree_only:
                command.append('--只樹')
            subprocess.run(command, check=True, cwd=module, env=env, timeout=3600)
            runs[commit] = json.loads(out.read_text(encoding='utf-8'))
    report = runs[commits[-1]]
    if args.base:
        report['comparison'] = compare(runs[commits[0]], report)
    write(args.out, report)
    summary = {k: v for k, v in report.items() if k not in {'rows', 'comparison'}}
    if args.base:
        summary['新增錯答'] = [(r['group'], r['id'], r['arm']) for r in report['comparison']['new_errors']]
    print(json.dumps(summary, ensure_ascii=False))
if __name__ == '__main__':
    main()
