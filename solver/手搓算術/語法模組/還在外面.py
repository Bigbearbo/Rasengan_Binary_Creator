# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_問 = re.compile("(?i)\\b(?:still|now) (?:out|on loan|borrowed|checked out|signed out|missing from)\\b|\\bon loan\\b|\\bout on loan\\b|\\bstill (?:has|have|needs?|had|needed) to (?:give back|return|be returned|bring back|hand back)\\b|\\b(?:not|n't) (?:yet )?(?:been |be )?(?:returned|come back|brought back)\\b|\\bstill (?:not|n't) (?:returned|back)\\b")

def 照題(題: str) -> str:
    import 基本
    import 文法部件
    import 螺旋語 as 語
    import 詞形
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 題.isascii() or not 2 <= len(身) + 1 or (not (m := re.match('How many ([a-z]+(?: [a-z]+)?) ', 問))) or (not _問.search(問)) or re.search('\\d', 問):
        return 題
    物 = re.sub(' (?:are|were|is|does|do|did|has|have)$', '', m[1])
    單 = 詞形.幹(物.split()[-1]) or 物.split()[-1]
    件 = []
    for 句 in 身:
        行 = 基本.讀(句)
        數們 = [d for d in 語.取欄(行, '數') if d['位'] and d['原字'].lower() not in ('a', 'an', 'one')]
        if not 數們:
            continue
        動們 = [d for d in 語.取欄(行, '動') if d['位']]
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        for i, 數 in enumerate(數們):
            位 = int(數['位'])
            前 = [d for d in 動們 if int(d['位']) < 位] or 動們
            止 = int(數們[i + 1]['位']) if i + 1 < len(數們) else len(句)
            if not 前 or not 數['值'].isdigit() or (數['跟'] in 詞 and (詞[數['跟']]['原形'] != 單 and 數['怎麼跟'] == '幾個')):
                return 題
            掛 = [r['號'] for r in 語.取欄(行, '角') if r['誰'] == 數['跟'] and r['角色'] in ('受', '主')]
            動 = next((d for d in 動們 if d['號'] in 掛), None) or (max(前, key=lambda d: int(d['位'])) if 前 is not 動們 else 動們[0])
            原, 段 = (動['原形'], 句[int(動['位']) if int(動['位']) < 位 else 位:止])
            型 = 文法部件.動型(原)[0]
            if 原 == 'return' or re.search('\\bback\\b', 段):
                件.append((-1, 數['值']))
            elif 型 in ('有', '是') or 原 in ('have', 'be', 'own', 'keep', 'store', 'hold'):
                continue
            elif 型 in ('交出去', '拿到') and 原 not in ('sell', 'buy', 'donate') or re.search('\\b(?:check|sign|hand|rent|loan)\\w* (?:[a-z0-9]+ )*?out\\b', 段):
                件.append((1, 數['值']))
            else:
                return 題
    if len(件) < 2 or 件[0][0] < 0 or (not any((s < 0 for s, _ in 件))):
        return 題
    出 = [f'Tom has {件[0][1]} {物}.'] + [f"Tom {('gets' if s > 0 else 'gives away')} {n} {('more ' if s > 0 else '')}{物}." for s, n in 件[1:]]
    return ' '.join([*出, f'How many {物} does Tom have now?'])
