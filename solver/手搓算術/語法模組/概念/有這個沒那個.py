# -*- coding: utf-8 -*-
import re
_物 = '[a-z]+(?: [a-z]+){0,2}'
_那些 = re.compile(f'(?:Of|Among|Out of) (?:those|the ones|these) (?:with|that have|which have|who have) (?P<甲>{_物}), (?P<後>(?:only |just |exactly )?(?P<幾>[\\w/-]+) .+)\\.$')
_問 = re.compile(f"How many (?:of the )?(?P<群>[a-z]+) (?:have|with|had) (?P<甲>{_物}?)(?:,? but)? (?P<沒>do not have|don't have|did not have|have no|with no|without|no) (?P<乙>{_物})\\?$")

def 照題(題: str) -> str:
    import 題文正規
    if ' with ' not in 題 and ' have ' not in 題:
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    出 = []
    for 句 in 身:
        if (m := _那些.fullmatch(句)) and (群 := next((x[1] for s in reversed(出) if (x := re.search(f"\\b([a-z]+)(?: (?:in|on|at) (?:an?|the) [a-z]+(?: [a-z]+)?)? (?:have|had) {re.escape(m['甲'])}\\b", s))), '')):
            尾 = m['後'].split(None, 1)[1] if m['後'].startswith(m['幾']) else ''
            if 尾:
                句 = f"{m['幾']} of the {群} with {m['甲']} {尾}."
        出.append(句)
    那群 = (m := _問.fullmatch(問)) and f" of the {m['群']} with {m['甲']} " in ' '.join(出)
    if 那群 and re.search(f"\\b(?:have|had|with) (?:[a-z]+ )?{re.escape(m['甲'].split()[-1])}\\b", ' '.join(身)):
        問 = f"How many of the {m['群']} with {m['甲']} do not have {m['乙']}?"
    return ' '.join([*出, 問])
