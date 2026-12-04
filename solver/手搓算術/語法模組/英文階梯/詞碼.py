"""高層詞碼登記、重編和統計。執行器經對照表沿用原註冊碼。"""
import argparse
import ast
from collections import Counter
from contextlib import contextmanager
from datetime import datetime
import json
import os
from pathlib import Path
import tempfile

位寬 = (2, 2, 3)
狀態們 = ('原子', '已降解', '待降解')
樹 = {
    '句型': (1, {'餘量': 1, '比較': 2, '合計': 3, '問句': 4, '骨架': 5}),
    '動作': (2, {'通用': 1, '移轉': 2, '得': 3, '失': 4, '製造': 5, '放入': 6,
                '活動': 7, '持有': 8, '價金交易': 9, '完蛋': 10}),
    '名物': (3, {'角色': 1, '物與地': 2, '單位': 3}),
    '數量關係': (4, {'比較': 1, '比率': 2, '分配': 3, '量詞': 4, '等量': 5}),
    '算術與不等式': (5, {'四則': 1, '不等式': 2, '平均': 3}),
    '時間': (6, {'單位': 1, '時點': 2, '週期': 3, '持續': 4}),
}
子類 = {'動作/完蛋/消失': '動作/完蛋', '動作/完蛋/損壞': '動作/完蛋',
      '動作/完蛋/可搶救': '動作/完蛋', '動作/完蛋/消耗': '動作/完蛋'}
預設區 = {'動作': '動詞類', '名物': '名詞類', '算術與不等式': '算術詞',
        '數量關係': '算術詞', '時間': '句型', '句型': '句型'}
資料檔 = Path(__file__).with_name('高層詞碼.json')


def 分類():
    nodes = {}
    for top, (primary, groups) in 樹.items():
        nodes[top] = {'父': None, '大類': primary, '中類': None}
        for group, secondary in groups.items():
            nodes[f'{top}/{group}'] = {'父': top, '大類': primary, '中類': secondary}
    for child, parent in 子類.items():
        nodes[child] = dict(nodes[parent], 父=parent)
    return nodes


def 組碼(primary, secondary, ordinal, widths=位寬):
    if len(widths) != 3 or any(type(w) is not int or w <= 0 for w in widths) or sum(widths) > 18:
        raise ValueError('碼寬須為三個正整數，合計至多 18 位')
    if not all(type(v) is int and 0 < v < 10 ** w
               for v, w in zip((primary, secondary, ordinal), widths, strict=True)):
        raise ValueError('編號超出位寬或不是正整數')
    _, middle, tail = widths
    return primary * 10 ** (middle + tail) + secondary * 10 ** tail + ordinal


def 讀資料(path=資料檔):
    def pairs(entries):
        result = {}
        for key, value in entries:
            if key in result:
                raise ValueError(f'JSON 重複鍵：{key}')
            result[key] = value
        return result

    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=pairs)


def 列(data):
    for section, table in data.items():
        if not section.startswith('_'):
            for key, entry in table.items():
                if not key.startswith('_'):
                    if not key.isdecimal() or str(int(key)) != key or not isinstance(entry, dict):
                        raise ValueError(f'錯誤詞列：{section}/{key}')
                    yield section, int(key), entry


def 索引(data):
    index = {}
    for section, key, row in 列(data):
        if key in index:
            base = index[key]
            if section != '三一擴' or row.get('名') != base.get('名') or row.get('碼') != base.get('碼'):
                raise ValueError(f'重複註冊碼：{section}/{key}')
        else:
            index[key] = row
    return index


def 讀表(path=資料檔):
    """舊版引擎仍用整數註冊碼。停用排除，三一擴的說法疊加規則照原順序。"""
    data = 讀資料(path)
    if '_詞碼' not in data:
        return data
    inactive = {key for key, row in 索引(data).items() if row.get('停用')}
    return {section: table if section.startswith('_') else {
        key: row for key, row in table.items() if key.startswith('_') or int(key) not in inactive
    } for section, table in data.items()}


def 標準碼(data, code):
    return data['_詞碼']['對照'].get(str(code), code)


def 執行碼(data, code):
    current = 標準碼(data, code)
    return next((key for key, row in 索引(data).items() if row['碼'] == current), code)


def 屬於(data, code, ancestor):
    nodes = data['_詞碼']['樹']
    node = 索引(data)[執行碼(data, code)]['父']
    while node is not None:
        if node == ancestor:
            return True
        node = nodes[node]['父']
    return False


def 逐列狀態(data):
    nodes = data['_詞碼']['樹']
    result = {node: Counter() for node in nodes}
    for row in 索引(data).values():
        node = row['父']
        while node is not None:
            result[node]['停用' if row.get('停用') else row['狀態']] += 1
            node = nodes[node]['父']
    return result


def 函式存在(root, implementation):
    file, sep, name = implementation.partition(':')
    if not sep or not name.isidentifier() or '/' in file or '\\' in file or not file.isidentifier():
        return False
    code = (root / f'{file}.py')
    if not code.is_file():
        return False
    return any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name
               for node in ast.parse(code.read_text(encoding='utf-8-sig')).body)


def 檢查(data, root):
    meta = data['_詞碼']
    nodes, widths = meta['樹'], meta['位寬']
    for node, spec in nodes.items():
        expected_parent, _, _ = node.rpartition('/')
        if spec['父'] != (expected_parent or None) or (expected_parent and expected_parent not in nodes):
            raise ValueError(f'分類父節點錯誤：{node}')
    registered = 索引(data)
    by_code = {row['碼']: row for row in registered.values()}
    if len(by_code) != len(registered):
        raise ValueError('有重複整數碼')
    faults, review, done = [], [], set()
    implementations = {}

    def visit(code, path):
        if code in path:
            raise ValueError(f'降解循環：{code}')
        if code in done:
            return
        for ref in 降解引用(by_code[code]):
            target = 標準碼(data, ref)
            if target not in by_code or by_code[target].get('停用'):
                raise ValueError(f'降解引用不存在或停用：{code} → {ref}')
            visit(target, path | {code})
        done.add(code)

    for key, row in registered.items():
        code, kind = row['碼'], row['狀態']
        node = nodes[row['父']]
        if kind not in 狀態們 or 組碼(node['大類'], node['中類'], row['序'], widths) != code:
            faults.append(f'{key} 的狀態或整數碼組成錯誤')
        if not row.get('來源') or 標準碼(data, key) != code:
            faults.append(f'{key} 缺來源或註冊碼對照')
        if kind == '已降解' and not 降解引用(row):
            faults.append(f'{key} 沒有降解內容')
        if kind == '待降解' and not row.get('停用'):
            paths = row.get('實作', [])
            if not paths:
                (review if row.get('待人看') else faults).append(f'{key} {row["名"]} 缺實作')
            for path in paths:
                if path not in implementations:
                    implementations[path] = 函式存在(root, path)
                if not implementations[path]:
                    faults.append(f'{key} 實作不存在：{path}')
        visit(code, set())
    for old, current in meta['對照'].items():
        if current not in by_code or (int(old) in by_code and int(old) != current):
            faults.append(f'歷史對照碰撞或無目標：{old} → {current}')
    return faults, review


def 降解引用(row):
    references = row.get('降解', [])
    if isinstance(references, str) and row['狀態'] == '待降解' and references.strip():
        return []  # 舊表的文字備註先原樣保存，等人工補正式引用。
    if not isinstance(references, list) or any(type(ref) is not int for ref in references):
        raise ValueError(f'{row["名"]} 的降解引用須為整數碼列表')
    return references


def 重編(data):
    meta = data['_詞碼']
    nodes = 分類()
    mapping = {}
    for key, row in 索引(data).items():
        node = nodes[row['父']]
        new = 組碼(node['大類'], node['中類'], row['序'], 位寬)
        if new in mapping.values():
            raise ValueError('改常數後有重碼')
        mapping[row['碼']] = new
    for old, current in meta['對照'].items():
        if int(old) in mapping.values() and int(old) != mapping[current]:
            raise ValueError(f'新碼撞舊碼：{old}')
    aliases = {old: mapping[current] for old, current in meta['對照'].items()}
    for _, _, row in 列(data):
        old = row['碼']
        row['碼'] = mapping[old]
        references = 降解引用(row)
        if references:
            row['降解'] = [aliases.get(str(code), mapping.get(code, code)) for code in references]
    aliases.update({str(old): new for old, new in mapping.items()})
    data['_詞碼'] = dict(meta, 位寬=list(位寬), 樹=nodes, 對照=aliases)
    return mapping


def 新增(data, parent, name, state, sources, implementation=(), reduce=(), section=None, words=(), phrases=()):
    meta = data['_詞碼']
    node = meta['樹'][parent]
    if node['中類'] is None:
        raise ValueError('新詞請放在中類或中類的子節點')
    index = 索引(data)
    if any(row['父'] == parent and row['名'] == name for row in index.values()):
        raise ValueError('同父節點已有同名詞')
    prefix = (node['大類'], node['中類'])
    peers = [row['序'] for row in index.values() if tuple(meta['樹'][row['父']][part]
             for part in ('大類', '中類')) == prefix]
    ordinal = max(peers, default=0) + 1
    code = 組碼(*prefix, ordinal, meta['位寬'])
    while str(code) in meta['對照']:
        ordinal += 1
        code = 組碼(*prefix, ordinal, meta['位寬'])
    row = {'名': name, '碼': code, '父': parent, '序': ordinal, '狀態': state, '來源': sources}
    if implementation:
        row['實作'] = list(implementation)
    if reduce:
        row['降解'] = [標準碼(data, ref) for ref in reduce]
    if words:
        row['詞'] = list(words)
    if phrases:
        row['說法'] = list(phrases)
    data.setdefault(section or 預設區[parent.split('/')[0]], {})[str(code)] = row
    meta['對照'][str(code)] = code
    return code


@contextmanager
def 改表(path):
    path = Path(path).resolve()
    lock = path.with_suffix(path.suffix + '.詞碼鎖')
    descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    temp = None
    try:
        old = path.read_bytes()
        data = 讀資料(path)
        yield data
        root = path.parent.parent
        faults, _ = 檢查(data, root)
        if faults:
            raise ValueError('\n'.join(faults))
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                 prefix=path.name + '.', dir=path.parent, delete=False) as out:
            temp = Path(out.name)
            json.dump(data, out, ensure_ascii=False, indent=1)
            out.write('\n')
            out.flush()
            os.fsync(out.fileno())
        if path.read_bytes() != old:
            raise RuntimeError('詞表剛有同時修改，請從新版本重跑')
        os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
        os.close(descriptor)
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--檔', type=Path, default=資料檔)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('檢查')
    actions.add_parser('統計')
    actions.add_parser('重編')
    retire = actions.add_parser('停用')
    retire.add_argument('code', type=int)
    add = actions.add_parser('新增')
    add.add_argument('--父', required=True)
    add.add_argument('--名', required=True)
    add.add_argument('--狀態', choices=狀態們, required=True)
    add.add_argument('--誰', required=True)
    add.add_argument('--依據', required=True)
    add.add_argument('--區', choices=('句型', '動詞類', '名詞類', '三一擴', '算術詞'))
    add.add_argument('--實作', action='append', default=[])
    add.add_argument('--降解', action='append', type=int, default=[])
    add.add_argument('--詞', action='append', default=[])
    add.add_argument('--說法', action='append', default=[])
    args = parser.parse_args()
    if args.action == '檢查':
        errors, review = 檢查(讀資料(args.檔), args.檔.resolve().parent.parent)
        for issue in errors:
            print('錯誤', issue)
        for issue in review:
            print('待人看', issue)
        print(f'錯誤 {len(errors)}，待人看 {len(review)}')
        return bool(errors)
    if args.action == '統計':
        for node, count in sorted(逐列狀態(讀資料(args.檔)).items()):
            print('  ' * node.count('/') + node.rsplit('/', 1)[-1], sum(count.values()),
                  ' '.join(f'{kind} {count[kind]}' for kind in (*狀態們, '停用')))
        return 0
    with 改表(args.檔) as data:
        if args.action == '重編':
            result = 重編(data)
        elif args.action == '停用':
            key = 執行碼(data, args.code)
            canonical = 索引(data)[key]['碼']
            for _, _, row in 列(data):
                if row['碼'] == canonical:
                    row['停用'] = True
            result = canonical
        else:
            parent = args.父
            nodes = data['_詞碼']['樹']
            if parent not in nodes:
                matches = [name for name in nodes if name.rsplit('/', 1)[-1] == parent]
                if len(matches) != 1:
                    parser.error('未知或不唯一的父節點，請給完整路徑')
                parent = matches[0]
            result = 新增(data, parent, args.名, args.狀態,
                        {'誰': args.誰, '時間': datetime.now().astimezone().isoformat(timespec='minutes'), '依據': args.依據},
                        args.實作, args.降解, args.區, args.詞, args.說法)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
