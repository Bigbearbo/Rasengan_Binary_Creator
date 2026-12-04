# -*- coding: utf-8 -*-
"""Team-parameter shim for the public package.

The original module reads the team's private parameter table. This replacement reads
團隊參數_公開.json next to this file (only the parameters the solver code uses, values only)
and keeps the same get() semantics: missing / wrong type / out of range -> the caller's default.
"""
import json
import os

_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "團隊參數_公開.json")
try:
    with open(_JSON, encoding="utf-8") as _f:
        _DATA = json.load(_f)
except (OSError, ValueError):
    _DATA = {}


def get(名稱, 預設=None):
    rec = _DATA.get(名稱)
    if rec is None:
        return 預設
    v = rec.get("值")
    if rec.get("型別") == "字串":
        return v if isinstance(v, str) else 預設
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return 預設
    lo, hi = rec.get("範圍", [None, None])
    if (lo is not None and v < lo) or (hi is not None and v > hi):
        return 預設
    return v
