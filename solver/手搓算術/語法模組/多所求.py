# -*- coding: utf-8 -*-
import os
import re
_問頭 = re.compile('(?i)^\\s*(?:what|how|which|find|calculate|determine)\\b')

def 問句們(q):
    句們 = [s.strip() for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]
    return [s for s in 句們 if s.endswith('?') and _問頭.match(s)]

def 所求們(q):
    出 = []
    for s in 問句們(q):
        m = re.match('(?i)^\\s*what\\s+(?:are|were)\\s+(?:the\\s+|its\\s+|their\\s+)?(?P<並>[a-z\\- ]+?\\s+and\\s+[a-z\\- ]+?)(?:\\s+of\\s+[^?]+)?\\s*\\?$', s)
        if m and (not re.search('(?i)\\b(?:how|many|much|number)\\b', m.group('並'))):
            出 += [x.strip() for x in re.split('\\s*,\\s*|\\s+and\\s+', m.group('並')) if x.strip()]
        else:
            出.append(s)
    return 出

def 交付檢查(q, r):
    if os.environ.get('多所求檢查', '1') == '0' or r.get('欄') != '主':
        return r
    求 = 所求們(q)
    if len(求) < 2:
        return r
    答們 = r.get('答們') or []
    if len(答們) >= len(求):
        return r
    缺 = 求[len(答們) if 答們 else 1:]
    因 = f"一問多所求沒答齊：問了 {len(求)} 個（{'、'.join(求)}），只答 {max(len(答們), 1)} 個；缺 {'、'.join(缺)}"
    r2 = dict(r, 欄='通報', 拒因=因)
    r2['步驟'] = list(r.get('步驟') or []) + [f"［多所求交付檢查］{因} → 主答欄不交（答 {r.get('答')} 進通報欄）"]
    return r2
