# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 規則語言 as _規
_類 = (('現', '比率·分數基準現帳'), ('原', '比率·分數基準原量'), ('整', '比率·分數基準整體'))

def 片語(類=('現', '原', '整')) -> str:
    return '(?:' + '|'.join((_規.編譯(n) for k, n in _類 if k in 類)) + ')'

def 判(x: str | None) -> str | None:
    x = (x or '').strip().lower()
    if not x:
        return None
    for k, n in _類:
        if re.fullmatch(_規.編譯(n), x, re.I):
            return k
    return None
