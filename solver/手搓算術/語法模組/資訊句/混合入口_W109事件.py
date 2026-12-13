# -*- coding: utf-8 -*-
import re
import 共用前處理 as P
import 混合入口_守門 as G
from 分層 import 守恆帳本
_班級 = re.compile("(?:mr|mrs|ms|dr) [a-z][a-z'-]*'s class")
_人物 = re.compile("(?:(?:Mr|Mrs|Ms|Dr)\\.? )?[A-Z][a-z]+(?:[-'][A-Za-z]+)*")
_職稱 = re.compile('(?:the )?school (?:nurse|principal)', re.I)
_期初 = re.compile("[A-Z][a-z]+(?:[-'][A-Za-z]+)* (?:brought|had) ")

def 可能(q):
    return len(q) <= 1200 and q.count('?') == 1 and (' to each of the ' in q.casefold())

def _來源(q, atoms):
    rows = []
    for number, (sentence, mapping) in enumerate(P.句位(q), 1):
        span = P.換題位(mapping, [0, len(sentence)])
        if not span:
            return []
        start, end = span
        selected = [atom for atom in atoms if atom['句號'] == number]
        positions = [pos for atom in selected for pos in atom['跨度']]
        if not positions or any((not pos or not start <= pos[0] < pos[1] <= end for pos in positions)):
            return []
        covered = {index for a, b in positions for index in range(a, b)}
        if any((index not in covered and q[index].isalnum() for index in range(start, end))):
            return []
        rows.append({'span': span, 'raw_source': q[start:end], 'source': sentence, '句號': number, '原子號': [atom['原子'] for atom in selected]})
    return rows

def _事件(rows, group):
    sentences = [(group.normal(row['source']), row['raw_source']) for row in rows]
    if len(sentences) < 4 or not all((row['source'].endswith('.') for row in rows[:-1])) or (not _期初.match(rows[0]['source'])):
        return None
    return group.named_receipts(sentences[:-1], *sentences[-1])

def 讀(q, atoms, 規則根=None):
    if not 可能(q) or not (rows := _來源(q, atoms)):
        return None
    with G._鎖:
        modules = G._載入(規則根)
        if not modules:
            return None
        with G._換入():
            from wave29_group_demand import candidate as group
            try:
                proposal = _事件(rows, group)
            except (ValueError, ArithmeticError):
                return None
    if proposal is None:
        return None
    *facts, query = proposal['relations']
    if len(facts) != len(rows) - 1:
        return None
    opening, *moves = facts
    owner, item = (opening['owner'], opening['group'])
    rows[0].update(opening)
    end = int(opening['count'])
    cards = [f'have({owner}, {item}, {end}, start).']
    rates, named = (set(), set())
    for row, fact in zip(rows[1:-1], moves, strict=True):
        rate = int(fact['per_person'])
        count = int(fact['count'])
        if fact['relation'] == 'named_group_distribution':
            if fact['person'] != 'student' or not _班級.fullmatch(fact['group']):
                return None
            rates.add(rate)
        else:
            raw = re.split(' to ', row['source'], maxsplit=1, flags=re.I)[-1].rstrip('.')
            recipients = group.ITEM_TUPLE.split(raw)
            identities = {re.sub('^(?:mr|mrs|ms|dr) ', '', person) for person in fact['people']}
            if rates != {rate} or ' also gave ' not in group.normal(row['source']) or count < 2 or (not re.search('\\band\\b', raw, re.I)) or (len(recipients) != count) or any((not (_人物.fullmatch(p) or _職稱.fullmatch(p)) for p in recipients)) or (len(identities) != count) or (identities & named) or (owner in identities):
                return None
            named.update(identities)
        at = row['span'][0]
        end -= rate * count
        row.update(event_id=f'transfer@{at}', occurrence='completed', recipient_basis=fact, quantity=str(rate * count), from_owner=owner, item=item)
        cards.append(f'give({owner}, recipient group at {at}, {item}, mul({rate}, {count}), t{len(cards)}).')
    rows[-1].update(query, owner=owner, item=item)
    proof = G.certificate(q, {'state_table': {'facts': rows[:-1], 'query': rows[-1]}, 'program_plan': modules[0].arithmetic_plan(proposal['expression'])})
    if end < 0 or proof != 'closed_source':
        return None
    cards.append(f'ask(have({owner}, {item}, ?, end)).')
    result = 守恆帳本.答(cards)
    if result['status'] != 'ok' or result['value'] != str(end):
        return None
    return {'status': 'ok', 'value': result['value'], 'lines': cards, '原子': atoms, 'W109事件': {'證書': proof, '來源': rows}}
