# -*- coding: utf-8 -*-
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import sys
SHARED = Path('__internal__/分層')
sys.path.insert(0, str(SHARED))
import 等價檢查 as snapshots
import 規則驗收 as acceptance

@dataclass(frozen=True)
class Case:
    ident: str
    question: str
    kind: str
    expected: str | None
    audited_source: str

@dataclass(frozen=True)
class Correction:
    concept: str
    source_text: str
    meaning: str
    origin: str

@dataclass(frozen=True)
class Candidate:
    name: str
    concept: str
    target: str
    solve: Callable[[str], dict]

def assess(cases, correction, candidates, baseline, generated_answer):
    cases, candidates = (tuple(cases), tuple(candidates))
    if not cases or len({c.ident for c in cases}) != len(cases):
        raise ValueError('對照題為空或題編號重複')
    if len({c.question for c in cases}) != len(cases):
        raise ValueError('相同題面不能當作獨立對照')
    if not candidates or len({c.name for c in candidates}) != len(candidates):
        raise ValueError('候選為空或名稱重複')
    if {c.kind for c in cases} != {'原題', '換數字', '換說法', '範圍外'}:
        raise ValueError('需提供原題、換數字、換說法與範圍外對照')
    source_cases = [c for c in cases if c.kind == '原題']
    if len(source_cases) != 1 or not all((correction.concept, correction.meaning, correction.origin)):
        raise ValueError('原題與訂正需唯一且具備語義、出處')
    seed = source_cases[0]
    if not correction.source_text or seed.question.count(correction.source_text) != 1:
        raise ValueError('訂正無法唯一指回原句')
    if any(((c.kind == '範圍外') != (c.expected is None) or not c.audited_source for c in cases)):
        raise ValueError('對照需有獨立驗算來源，正例需有期望值')
    matters = tuple(((c.ident, c.question) for c in cases))
    contract = snapshots.sha256('訂正驗收-v1')
    old = snapshots.capture(matters, baseline, version='baseline', contract=contract)
    trial = []
    for c in candidates:
        new = snapshots.capture(matters, c.solve, version=c.name, contract=contract)
        expected = {x.ident: {'題面SHA256': snapshots.sha256(x.question), '答': x.expected, '路': c.name} for x in cases if x.kind != '範圍外'}
        evidence = acceptance.補答(old, new, {'格式': '補答期望-v1', '口徑': contract, '題': expected})
        trial.append({'候選': c.name, '概念': c.concept, '位置': c.target, '原題吻合生成標答': new['題'][seed.ident]['答'] == snapshots.exact(generated_answer), '與訂正概念一致': c.concept == correction.concept, '驗收': evidence})
    matches = [r for r in trial if r['與訂正概念一致'] and r['驗收']['狀態'] == '指定補答一致']
    if len(matches) == 1:
        selected = {k: matches[0][k] for k in ('候選', '概念', '位置')}
    else:
        selected = None
    return {'狀態': '待審' if selected else '多個讀法尚未區分' if matches else '證據未過', '生成標答吻合訂正': snapshots.exact(generated_answer) == snapshots.exact(seed.expected), '原句命中': correction.source_text, '原句起點': seed.question.index(correction.source_text), '訂正': correction.meaning, '訂正來源': correction.origin, '對照來源': {c.ident: c.audited_source for c in cases}, '推薦': selected, '候選對拍': trial}
