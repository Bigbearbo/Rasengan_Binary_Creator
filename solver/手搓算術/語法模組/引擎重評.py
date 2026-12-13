# -*- coding: utf-8 -*-
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

def _欄位(列, 題們, 名):
    if not isinstance(列, dict):
        raise ValueError(f'{名}缺快照欄位')
    ids = [i for i, _, _, _ in 題們]
    if len(ids) != len(set(ids)) or 列.get('ids') != ids:
        raise ValueError(f'{名}題單不符或重複')
    字欄 = [列.get(k) for k in ('判', '通報判', '通報位')]
    if not all((isinstance(x, str) and len(x) == len(ids) for x in 字欄)):
        raise ValueError(f'{名}快照判定不完整')
    表 = [列.get(k) for k in ('題面指紋', '題文指紋', '評分指紋', '原始作答')]
    if not all((isinstance(x, list) and len(x) == len(ids) for x in 表)):
        raise ValueError(f'{名}缺題文／評分指紋或原始作答，須使用新快照')
    if any((not isinstance(f, str) or re.fullmatch('[0-9a-f]{64}', f) is None for seq in 表[:3] for f in seq)):
        raise ValueError(f'{名}指紋無效')
    return (*字欄, *表)

def _重新判(E, r, g, 主, 通, 通位):
    from 規則事件 import 欄位有效
    if not 欄位有效(r):
        raise ValueError('缺重評所需作答欄位')
    ans, lane, flags = (r['答'], r['欄'], r['步驟旗標'])
    if not (isinstance(flags, list) and all((isinstance(x, str) for x in flags)) and (E._外池模().評分步驟旗標(flags) == flags)):
        raise ValueError('無效評分步驟旗標')
    if lane not in ('主', '通報', '拒') or (通位 == '1') != (lane == '通報'):
        raise ValueError('答案欄與快照通報位不符')
    if lane == '拒':
        if ans is not None or (主, 通) != ('-', '-'):
            raise ValueError('拒答的作答或判定不符')
        return ('-', '-')
    if not isinstance(ans, str) or str(Fraction(ans)) != ans or (lane == '主' and (主 == '-' or 通 != '-')) or (lane == '通報' and (主 != '-' or 通 == '-')):
        raise ValueError('實答或評分欄不符')
    j = E._判字[E.判(ans, g, flags)]
    return (j, '-') if lane == '主' else ('-', j)

def 重評(E, raw):
    base = json.loads(raw)
    ver, flags = E._快照評分口徑()
    if not isinstance(base, dict) or not base.get('版') or base.get('未補驗'):
        raise ValueError('需要完整鎖版快照')
    if (base.get('評分器版本'), base.get('評分參數')) != (ver, flags):
        raise ValueError('評分器版本或容差參數不符')
    result = {'格式': '引擎開發離線重評-v1', '基準SHA256': hashlib.sha256(raw).hexdigest(), '解題版': base['版'], '評分器版本': ver, '評分參數': flags, '解題重跑': 0, '驗收狀態': '待量', '尺': {}}
    for name in ('開發', '外池'):
        scope = E._尺名[name]
        rows = E.題集(name)
        old, notice, bits, proof, text, grades, records = _欄位(base.get(scope), rows, scope)
        if not set(old + notice) <= E._字判.keys() or set(bits) - {'0', '1'}:
            raise ValueError(f'{scope}判定碼或通報位無效')
        main = list(old)
        secondary = list(notice)
        changes = []
        for i, (qid, q, g, group) in enumerate(rows):
            if E._快照指紋(q, group) != text[i]:
                raise ValueError(f'{scope}題文或來源已換')
            grade = E._快照指紋(ver, flags, E._標答識別(g))
            if grade == grades[i]:
                if E._題面指紋(q, g, group) != proof[i]:
                    raise ValueError(f'{scope}題面指紋不符')
                continue
            x, y = _重新判(E, records[i], g, old[i], notice[i], bits[i])
            main[i], secondary[i] = (x, y)
            changes.append({'題號': qid, '主答': [E._字判[old[i]], E._字判[x]], '通報': [E._字判[notice[i]], E._字判[y]] if bits[i] == '1' else None})
        result['尺'][scope] = {'重評數': len(changes), '標答變更': changes, '主答計': dict(Counter((E._字判[x] for x in main))), '通報計': dict(Counter((E._字判[x] for x, b in zip(secondary, bits) if b == '1')))}
    return result

def 主(E):
    base, out = (E._參(k) for k in ('--基準', '--出'))
    if not base or not out:
        raise SystemExit('重評要給 --基準、--出')
    try:
        result = 重評(E, Path(base).read_bytes())
        with Path(out).open('x', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False)
    except (OSError, ValueError, ZeroDivisionError) as exc:
        raise SystemExit(f'重評停止：{exc}') from None
    for scope, data in result['尺'].items():
        print(f"{scope}只重評 {data['重評數']} 題，解題重跑 0")
