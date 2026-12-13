# -*- coding: utf-8 -*-
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile
PREFIX = 'EN184_replay/'
TRANSLATOR = 'en184/translate184.py'
RENDERER = 'en184_inputs/current/造表線/說話.py'
FEEDBACK = 'en184_inputs/current/三線回饋帳.jsonl'
GUARDS = 'en184_inputs/engine_guard_sources/觸發_現行.jsonl'
MEMBER_SHA = {TRANSLATOR: '0b31d18a3a0a7ac216645f3a8288de6c36237bcb5a92ad6127e118bf4bfa46f9', FEEDBACK: '46eb3d6651c09f9bd1ee5cc8ec32d37d26477f17166ecb42906fbd79106ee1a1', GUARDS: '6aa3db8975417cd2222371f81750f28ac8801084e37b5b6278ddf817aa6fdaaf', RENDERER: 'd388659eb3bba8a2ace246208afb32772526cc03817fc451154b5c09a9571ba4'}
ROLES = {'量·持有': ('04 量', '07 物體'), '比率·每份': ('04 量', '05 四則運算'), '移轉·得': ('04 量', '10 事件'), '移轉·失': ('04 量', '10 事件')}
NUMBER = re.compile('[+-]?(?:[0-9]+(?:\\.[0-9]+)?|[0-9]+/[1-9][0-9]*)')
ID_FIELD = re.compile(b'"' + '題號'.encode() + b'"\\s*:\\s*"([^"]+)"')
GUARD_ID_FIELD = re.compile(b'"' + '題'.encode() + b'"\\s*:\\s*"(train-[0-9]+)"')

def digest(raw):
    return sha256(raw).hexdigest()

def member(archive, path):
    raw = archive.read(PREFIX + path)
    if path in MEMBER_SHA and digest(raw) != MEMBER_SHA[path]:
        raise ValueError(f'EN184 snapshot changed: {path}')
    return raw

def read_records(raw, path, fields, allowed):
    file_hash = digest(raw)
    for line_number, line in enumerate(raw.splitlines(), 1):
        match = fields.search(line)
        if not match or match[1].decode() not in allowed:
            continue
        identity = match[1].decode()
        yield (identity, json.loads(line), {'檔': path, '檔sha256': file_hash, '行': line_number, '行sha256': digest(line), '記錄識別': f'{file_hash}:{line_number}'})

def core_text(item, act):
    if not isinstance(item, dict):
        return (None, '原欄無結構化資料詞')
    role = item.get('角色')
    if role == '問' and act == '說':
        return (None, '所求列缺具體核心關係')
    if act in {'問', '疑', '不懂', '駁'}:
        return (None, '反饋缺可降解的明示資料詞')
    if role not in ROLES:
        return (None, '原角色沒有已登記的降解對應')
    amount, unit = (item.get('量'), item.get('單位'))
    if type(amount) not in (int, str) or not NUMBER.fullmatch(str(amount)):
        return (None, '量未定或只存操作名稱')
    if not isinstance(unit, str) or not unit:
        return (None, '量缺單位')
    fields = [f'量={amount} {unit}']
    fields.extend((f'{key}={item[key]}' for key in ('主', '時點') if item.get(key)))
    fields.append(f'原角色={role}')
    if role.startswith('移轉·'):
        fields.append('事件方向=' + ('取得' if role == '移轉·得' else '給出'))
        return ('＋'.join(ROLES[role]) + '（' + '，'.join(fields) + '）', '移轉原欄未完整存兩端及實現狀態')
    return ('＋'.join(ROLES[role]) + '（' + '，'.join(fields) + '）', None)

def original_value(record, pointer):
    value = record
    for key in pointer.split('/')[1:]:
        key = key.replace('~1', '/').replace('~0', '~')
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value

def translate(kind, record, source, converters, render):
    board = converters[kind](record, source, render)
    annotations = []
    for sentence, alignment in zip(board['句'], board['對位'], strict=True):
        item = original_value(record, alignment['原欄'])
        if isinstance(item, dict) and alignment['原欄'].startswith(('/意見們/', '/線們/')) and (item.get('主張') == '沒有可執行的表') and (sentence['關於'] == '未定位'):
            sentence['關於'] = '整張表'
        core, gap = core_text(item, sentence['做'])
        if core:
            sentence['內容'] = core + '；' + sentence['內容']
        annotations.append({'話': sentence['號'], '核心詞': core, '降解待補': gap})
    display = [{key: value.replace('｜', '¦').replace('\r', ' ').replace('\n', ' ') if isinstance(value, str) else value for key, value in row.items()} for row in board['句']]
    board['文'] = render(display)
    board['核心詞對位'] = annotations
    return board

def summarize(boards):
    gaps = Counter()
    source_gaps = Counter()
    totals = Counter()
    for board in boards:
        source_gaps.update((row['缺口'] for row in board['缺口']))
        for row in board['核心詞對位']:
            totals['話'] += 1
            totals['有核心詞'] += bool(row['核心詞'])
            totals['已列核心詞且未標缺欄'] += bool(row['核心詞'] and (not row['降解待補']))
            if row['降解待補']:
                gaps[row['降解待補']] += 1
    return {'紀錄': len(boards), **totals, '降解缺口': dict(gaps), '來源缺口': dict(source_gaps)}

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archive', type=Path)
    cli.add_argument('project', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    with ZipFile(args.archive) as archive:
        api, display = ({}, {})
        for namespace, name in ((api, TRANSLATOR), (display, RENDERER)):
            namespace.update(__name__='en184_dependency', __file__=name)
            exec(compile(member(archive, name), name, 'exec'), namespace)
        render = display['文']
        converters = {key: api[key] for key in ('feedback', 'guard', 'engine')}
        development = args.project / '分層/變形卡/GPT外測回歸_1209.jsonl'
        receipt_ids = set(ID_FIELD.findall(development.read_bytes()))
        if len(receipt_ids) != 62:
            raise ValueError('expected the registered 62-case GPT development pack')
        allowed = {key.decode() for key in sorted(receipt_ids)[:50]}
        raw = member(archive, FEEDBACK)
        boards = [translate('feedback', row, source, converters, render) for _, row, source in read_records(raw, FEEDBACK, ID_FIELD, allowed)]
        seen = {board['稽核原記錄']['題號'] for board in boards}
        if len(boards) != 50 or seen != allowed:
            raise ValueError('expected exactly one feedback record per selected question')
        scope = runpy.run_path(str(args.project / '資訊句/範圍守門.py'))['可用']
        guard_raw = member(archive, GUARDS)
        guard_ids = {v.decode() for v in GUARD_ID_FIELD.findall(guard_raw)}
        training = {pid for pid in guard_ids if scope(pid)}
        guards = [translate('guard', row, source, converters, render) for _, row, source in read_records(guard_raw, GUARDS, GUARD_ID_FIELD, training)]
        if not guards:
            raise ValueError('no guard events in the development ruler')
        engines = []
        for i, row in enumerate(({'欄': '拒', '拒因': '卡在第 3 步', '過程': ['讀數', '綁定單位']}, {'欄': '通報', '答': '23/8', '過程': ['容量核對']}, {'欄': '主', '答': '23/8', '過程': ['計得所求']}), 1):
            source = {'檔': '合成#459，引擎JSON收據', '行': i}
            engines.append(translate('engine', row, source, converters, render))
        assert engines[0]['句'][-2]['關於'] == '步3（格未定位）'
        assert all((s['做'] != '答' for s in engines[1]['句']))
        assert engines[2]['句'][-1]['做'] == '答'
        assert all((s['做'] == '駁' for b in guards for s in b['句']))
        for board in [*boards, *guards, *engines]:
            assert all((line.count('｜') == 4 for line in board['文'].splitlines()))
    result = {'50題三線回饋': summarize(boards), '守門開發帳事件另外核對': summarize(guards), '合成引擎JSON收據': summarize(engines), '現役引擎新呼叫': 0, '完整現役引擎收據': 0, '正確率': None, '題號': sorted(seen), '輸入': {FEEDBACK: digest(raw), GUARDS: digest(guard_raw), 'GPT外測回歸_1209.jsonl': digest(development.read_bytes())}}
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    example = next((b for b in boards if any((x['核心詞'] for x in b['核心詞對位']))))
    (out / 'RESULT.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (out / '示例.md').write_text('# #459 完整單題黑板\n\n' + f"題號 {example['稽核原記錄']['題號']}\n\n" + '```text\n' + example['文'] + '\n```\n', encoding='utf-8')
    with (out / '黑板.jsonl').open('w', encoding='utf-8') as stream:
        for board in [*boards, *guards, *engines]:
            clean = {key: board[key] for key in ('來源', '來源類型', '句', '對位', '缺口', '核心詞對位', '順序')}
            stream.write(json.dumps(clean, ensure_ascii=False) + '\n')
    print(json.dumps({key: result[key] for key in ('50題三線回饋', '守門開發帳事件另外核對', '合成引擎JSON收據')}, ensure_ascii=False))
if __name__ == '__main__':
    main()
