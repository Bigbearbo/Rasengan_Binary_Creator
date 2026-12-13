# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
INSUFFICIENT = 'insufficient'
INCONSISTENT = 'inconsistent'
UNSUPPORTED = 'unsupported'
STATUSES = (INSUFFICIENT, INCONSISTENT, UNSUPPORTED)

class Refusal(ValueError):

    def __init__(self, reason: str, detail: str='', status: str=UNSUPPORTED):
        assert status in STATUSES, status
        super().__init__(f'[{status}] {reason}: {detail}' if detail else f'[{status}] {reason}')
        self.reason = reason
        self.detail = detail
        self.status = status

    def as_dict(self):
        return {'status': self.status, 'reason': self.reason, 'detail': self.detail}

def need(cond, reason, detail='', status=UNSUPPORTED):
    if not cond:
        raise Refusal(reason, detail, status)
_CACHE: dict[str, list] = {}

def load_strategies(folder: Path) -> list:
    key = str(folder)
    if key in _CACHE:
        return _CACHE[key]
    found = []
    for path in sorted(folder.glob('*.py')):
        if path.name.startswith('_'):
            continue
        spec = importlib.util.spec_from_file_location(f'語法模組策略_{folder.name}_{path.stem}', path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for attr in ('NAME', 'PRIORITY'):
            if not hasattr(mod, attr):
                raise TypeError(f'策略檔 {path} 缺 {attr}')
        mod.PATH = path
        found.append(mod)
    names = [m.NAME for m in found]
    if len(names) != len(set(names)):
        raise TypeError(f'{folder} 有重名策略：{names}')
    found.sort(key=lambda m: (m.PRIORITY, m.NAME))
    _CACHE[key] = found
    return found

def run_examples(cases, call):
    ok, bad = (0, [])
    for case in cases:
        want = case['預期']
        try:
            got = call(**case['輸入'])
        except Refusal as exc:
            got = {'拒答': exc.reason}
            if isinstance(want, dict) and '狀態' in want:
                got['狀態'] = exc.status
        if got == want:
            ok += 1
        else:
            bad.append({'名': case.get('名'), '預期': want, '得到': got})
    return (ok, bad)
