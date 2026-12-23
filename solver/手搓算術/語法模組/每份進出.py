# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
_數 = '\\d+(?:,\\d{3})*(?:\\.\\d+)?'
_錢 = f'(?:\\$(?P<錢>{_數})|(?P<元>{_數}) dollars?)'
_字數 = {w: str(i) for i, w in enumerate('two three four five six seven eight nine ten eleven twelve'.split(), 2)}
_尾 = '(?: (?:now|left|remaining|then|in total|in all|altogether|in the end|at the end|afterwards?|after that))*'
_初 = re.compile(' (?:at first|originally|initially|to begin with|at the start|in the beginning)\\b')

def _值(s) -> F:
    return F(s.replace(',', ''))

def _幹(w):
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def _原(v):
    import 詞形
    r = 詞形.查動詞(v)
    return (r or {}).get('原形') or v

def _向(v):
    if _原(v) == 'return':
        return -1
    import 每句出事實
    return {'得': 1, '失': -1}.get(每句出事實._方向().get(v), 0)

def _同物(文, 物) -> bool:
    return not 文 or _幹(文.split()[-1]) == 物

def _讀平分(s):
    for 式 in (f'^(?:The )?(?P<n>\\d+) (?P<群>[a-z]+) (?:each )?(?P<v>[a-z]+) (?P<k>{_數}) (?P<物>[a-z]+(?: [a-z]+)?) each\\.$', f'^(?:The )?(?P<n>\\d+) (?P<群>[a-z]+) each (?P<v>[a-z]+) (?P<k>{_數}) (?P<物>[a-z]+(?: [a-z]+)?)\\.$', f'^(?:The )?(?P<n>\\d+) (?P<群>[a-z]+) shared? (?P<t>{_數}) (?P<物>[a-z]+(?: [a-z]+)?) (?:equally|evenly)(?: among themselves)?\\.$', f'^(?P<t>{_數}) (?P<物>[a-z]+(?: [a-z]+)?) (?:are|were) (?:shared|divided|split) (?:equally|evenly) (?:among|between|by) (?P<n>\\d+) (?P<群>[a-z]+)\\.$'):
        m = re.match(式, s)
        if not m:
            continue
        g = m.groupdict()
        n = int(g['n'])
        if g.get('v') and (not (_原(g['v']) == 'have' or _向(g['v']) > 0)):
            return None
        份 = _值(g['k']) if g.get('k') else _值(g['t']) / n
        if n < 2 or 份.denominator != 1:
            return None
        return {'型': '平分', 'n': n, '群': _幹(g['群']), '物': _幹(g['物'].split()[-1]), '格': 份, '初': 份, '一人': None, '動': []}
    return None

def _讀每份(s, 表) -> bool:
    n, 物 = (表['n'], 表['物'])
    s = re.sub('^(?:Then,? |Later,? |After that,? |Next,? )', '', s)
    s = s[0].upper() + s[1:]
    每 = '(?:Each(?: (?P<單>[a-z]+)| of (?:them|the (?P<單二>[a-z]+)))?)'
    群 = '(?:They|All of them|(?:All )?(?:[Tt]he )?(?:\\d+ )?(?P<群>[a-z]+))'
    物式 = '(?: more)?(?: of (?:the|his|her|their))?(?: (?P<物>(?!to\\b|each\\b|away\\b|more\\b)[a-z]+(?: (?!to\\b|each\\b|away\\b)[a-z]+)?))?(?: away)?'
    給 = '(?: to (?P<到>[A-Z][a-z]+))?'
    m = re.match(f'^{每}(?: then| later| also)? (?P<v>[a-z]+)(?: (?:back|away))? (?P<k>{_數}){物式}{給}\\.$', s) or re.match(f'^{群}(?: then| later| also| each){{0,2}} (?P<v>[a-z]+)(?: (?:back|away))? (?P<k>{_數}){物式} each{給}\\.$', s) or re.match(f'^{群}(?: then| later| also)? each (?P<v>[a-z]+)(?: (?:back|away))? (?P<k>{_數}){物式}{給}\\.$', s)
    if m:
        g = m.groupdict()
        人 = g.get('單') or g.get('單二') or g.get('群')
        向, k = (_向(g['v']), _值(g['k']))
        if 表['一人'] or not 向 or (人 and _幹(人) != 表['群']) or (not _同物(g['物'], 物)) or (表['格'] + 向 * k < 0) or (g['到'] and 向 > 0):
            return False
        表['格'] += 向 * k
        表['動'].append((_原(g['v']), 向, k, k * n, g['到']))
        return True
    m = re.match(f'^(?:Another (?P<甲>{_數})(?: more)?|(?P<乙>{_數}) more) (?P<物>[a-z]+(?: [a-z]+)?) (?:arrive|arrived|come|came) and (?:are|were) (?:shared|divided|split) (?:equally|evenly)(?: among (?:them|the (?P<群>[a-z]+)))?\\.$', s) or re.match(f'^{群}(?: then| later)? (?:share|shared|split) (?:another (?P<甲>{_數})(?: more)?|(?P<乙>{_數}) more) (?P<物>[a-z]+(?: [a-z]+)?) (?:equally|evenly)\\.$', s)
    if m:
        k = _值(m['甲'] or m['乙']) / n
        if 表['一人'] or (m['群'] and _幹(m['群']) != 表['群']) or (not _同物(m['物'], 物)) or (k.denominator != 1):
            return False
        表['格'] += k
        表['動'].append(('receive', 1, k, k * n, None))
        return True
    m = re.match('^(?:One|1)(?: (?P<單>[a-z]+)| of (?:them|the (?P<單二>[a-z]+)))?(?: then| later)? (?P<v>gives|gave) all(?: of)? (?:his|her|their) (?P<物>[a-z]+(?: [a-z]+)?) to another(?: (?P<單三>[a-z]+)| one)?\\.$', s)
    if m:
        if 表['一人'] or any((x and _幹(x) != 表['群'] for x in (m['單'], m['單二'], m['單三']))) or (not _同物(m['物'], 物)):
            return False
        表['一人'] = {'給': F(0), '收': 2 * 表['格']}
        return True
    m = re.match(f'^(?:One|1)(?: (?P<單>[a-z]+)| of (?:them|the (?P<單二>[a-z]+)))(?: then| later)? (?P<v>[a-z]+)(?: away)? (?P<k>{_數}){物式}\\.$', s)
    if m:
        向, k = (_向(m['v']), _值(m['k']))
        if 表['一人'] or not 向 or any((x and _幹(x) != 表['群'] for x in (m['單'], m['單二']))) or (not _同物(m['物'], 物)) or (表['格'] + 向 * k < 0):
            return False
        表['一人'] = {'那個': 表['格'] + 向 * k, '差': 向 * k}
        return True
    return False

def _讀買退(s, 表):
    退 = f'(?P<rv>returns|returned) (?P<k>\\d+|one)(?: of (?:them|the (?P<物二>[a-z]+)))?(?: (?P<物三>(?!for\\b)[a-z]+))? for (?P<成>a full|a half|half a) refund'
    if 表 is None:
        m = re.match(f'^(?P<主>[A-Z][a-z]+) (?:buys|bought) (?P<n>\\d+) (?P<物>[a-z]+(?: [a-z]+)?) (?:at|for) {_錢} each(?:,? (?:and|but|then|and then) {退})?\\.$', s)
        if not m:
            return None
        價 = _值(m['錢'] or m['元'])
        表 = {'型': '買退', '主': m['主'], '物': _幹(m['物'].split()[-1]), '買': int(m['n']), '退': 0, '價': 價, '退款': F(0)}
        if not m['k']:
            return 表
    else:
        m = re.match(f'^(?:Then,? |Later,? )?(?P<主>[A-Z]?[a-z]+)(?: then| later)? {退}\\.$', s)
        if not m or m['主'].lower() not in ('he', 'she', 'they', 表['主'].lower()):
            return None
    k = 1 if m['k'] == 'one' else int(m['k'])
    if not _同物(m['物二'], 表['物']) or not _同物(m['物三'], 表['物']) or 表['退'] + k > 表['買']:
        return None
    表['退'] += k
    表['退款'] += k * 表['價'] * (1 if m['成'] == 'a full' else F(1, 2))
    return 表

def 建表(描述句們):
    表 = _讀平分(描述句們[0])
    if 表:
        return 表 if len(描述句們) > 1 and all((_讀每份(s, 表) for s in 描述句們[1:])) else None
    表 = _讀買退(描述句們[0], None)
    for s in 描述句們[1:]:
        表 = 表 and _讀買退(s, 表)
    return 表 if 表 and 表['退'] else None

def _指平分(q, 表):
    n, 格, 一 = (表['n'], 表['格'], 表['一人'])
    初 = bool(_初.search(q))
    q = _初.sub('', q)
    m = re.match('^(?:how many(?P<物> (?!do\\b|does\\b|did\\b|are\\b|were\\b|remain\\b)[a-z]+(?: (?!do\\b|does\\b|did\\b|are\\b|were\\b|remain\\b)[a-z]+)?)? (?P<餘>.*)|(?:what is|find) (?P<餘二>.*))$', q)
    if not m or not _同物((m['物'] or '').strip(), 表['物']):
        return None
    r = re.sub(_尾 + '$', '', m['餘'] or m['餘二'])
    總 = n * 表['初'] if 初 else n * 格 + (一['差'] if 一 and '差' in 一 else 0)
    單 = '(?:each(?: (?P<單>[a-z]+)| of (?:them|the [a-z]+))?)'
    持 = '(?:have|keep|hold|own|end up with)'
    群 = '(?:they|(?:all )?the (?:(?:\\d+|two|three|four|five|six|seven|eight|nine|ten) )?(?P<群>[a-z]+))'

    def 對(式):
        k = re.match(式, r)
        return k if k and all((not v or _幹(v) == 表['群'] for t, v in k.groupdict().items() if t in ('單', '群'))) else None
    if 對(f'(?:does|did|will) {單}(?: (?:still|now))? {持}$') or 對(f"{單[:-1]})['’]s total$"):
        return 表['初'] if 初 else None if 一 else 格
    if 對(f'(?:do|did|will) {群}(?: (?:still|now))? (?:each )?{持}$') or re.match('(?:are|were)(?: there)?$|remain$', r) or 對(f'the total (?:number of [a-z]+ )?{群} {持}$'):
        return None if ' each ' in r else 總
    if 一 and '收' in 一 and (not 初) and 對(f'does the (?:recipient|receiver|(?P<單>[a-z]+) who (?:received|receives|got|gets) (?:them|the [a-z]+)) {持}$'):
        return 一['收']
    if 一 and '那個' in 一 and (not 初) and 對(f'does that (?P<單>[a-z]+) {持}$'):
        return 一['那個']
    if 一 or 初:
        return None
    m = 對(f'(?:do|did) {群} (?P<v>[a-z]+)(?: (?:back|away))?(?: to (?P<到>[a-z]+))?$') or 對(f'(?:does|did) {單} (?P<v>[a-z]+)(?: (?:back|away))?(?: to (?P<到>[a-z]+))?$')
    if m:
        中 = [x for x in 表['動'] if x[0] == _原(m['v']) and (not m['到'] or (x[4] or '').lower() == m['到'])]
        if len(中) == 1 and 中[0][1] < 0:
            return 中[0][2] if ' each' in ' ' + r else 中[0][3]
        return None
    m = re.match('(?:does|did) (?P<到>[a-z]+) (?:get|receive)(?: back)?$', r)
    if m:
        中 = [x for x in 表['動'] if x[4] and x[4].lower() == m['到']]
        return sum((x[3] for x in 中)) if 中 else None
    return None

def _指買退(q, 表):
    if _初.search(q):
        q, 初 = (_初.sub('', q), True)
    else:
        初 = False
    q = re.sub(_尾 + '$', '', q)
    主 = f"(?:he|she|they|{表['主'].lower()})"
    付 = 表['買'] * 表['價']
    if re.match('^(?:find|what is|what was) (?:the |his |her )?net (?:cost|spending|amount spent)(?: in dollars)?$', q) or re.match(f'^how (?:much(?: money)?|many dollars) (?:does|did|has) {主} (?:actually )?(?:spend|spent) overall$', q):
        return None if 初 else 付 - 表['退款']
    if re.match(f'^how (?:much(?: money)?|many dollars) (?:does|did|is) {主} (?:get back|get refunded|refunded|receive back)$', q) or re.match('^how (?:much|many dollars) is the refund$|^what is the refund$', q):
        return None if 初 else 表['退款']
    m = re.match(f'^how many (?P<物>[a-z]+(?: [a-z]+)?) (?:does|did) {主} (?:still )?(?P<v>have|keep|buy|return)$', q)
    if m and _同物(m['物'], 表['物']):
        return {'have': 表['買'] if 初 else 表['買'] - 表['退'], 'keep': 表['買'] - 表['退'], 'buy': 表['買'], 'return': 表['退']}[m['v']]
    return None

def _結帳(q):
    return re.sub('\\b(spend|spent)(?: in the end| after the refund| altogether after the refund)$', '\\1 overall', q)

def 答(題: str):
    import 題文正規
    if not re.search('(?i)\\b(?:each|equally|evenly|refund)\\b', 題):
        return None
    句們 = [s.strip() for s in 題文正規.切句(題.strip())]
    句們 = [re.sub('^(?:Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve)(?= [a-z])', lambda m: _字數[m[0].lower()], s) for s in 句們]
    if len(句們) < 2 or any((s.endswith('?') for s in 句們[:-1])):
        return None
    表 = 建表(句們[:-1])
    if not 表:
        return None
    問 = 句們[-1].rstrip('?.').strip().lower()
    值 = _指平分(問, 表) if 表['型'] == '平分' else _指買退(_結帳(問), 表)
    寫 = '每份進出：' + '；'.join((f'{k}={v}' for k, v in 表.items())) + '\n' + '\n'.join(句們)
    if 值 is None:
        if 表['型'] == '平分' and any((re.match('^(?:Then,? )?They\\b.* each\\b', s) for s in 句們[1:-1])):
            return {'判': '拒', '答': None, '類': '不支援', '因': f'【不支援】描述讀懂了，問句指不到哪一格：{句們[-1]}', '表': 寫, '來源': '每份進出'}
        return None
    return {'判': '答', '答': F(值), '因': '', '表': 寫, '類': '答', '來源': '每份進出'}
_甲 = '3 children receive 26 cookies each. They return 8 each to Ada. '
_乙 = '3 children share 84 cookies equally. '
_丙 = 'Ada buys 5 notebooks at 14 dollars each and returns 1 for a full refund. '
自測例 = [(_甲 + 'How many cookies do the children keep in total?', 54), (_甲 + 'What is the total they keep?', 54), (_甲 + 'How many cookies does each child have left?', 18), (_甲 + 'How many cookies did each child have at first?', 26), (_甲 + 'How many cookies does Ada receive?', 24), (_甲 + 'How many pens does each child have left?', None), (_乙 + 'One gives all her cookies to another. How many does the recipient have?', 56), (_乙 + 'One gives all her cookies to another. How many cookies does each child have?', None), (_乙 + 'One gives some cookies to another. How many cookies does the recipient have?', None), (_乙 + 'Another 12 cookies arrive and are shared equally. Find each child’s total.', 32), (_乙 + 'Another 12 cookies arrive and are shared equally with the teacher. How many cookies does each child have?', None), (_乙 + 'Another 13 cookies arrive and are shared equally. How many cookies does each child have?', None), (_乙 + 'Another 12 pens arrive and are shared equally. How many cookies does each child have?', None), (_乙 + 'One child eats 6. How many does that child have left?', 22), (_乙 + 'One child eats 6. How many cookies does each child have left?', None), (_乙 + 'Each eats 5. How many cookies remain in total?', 69), ('3 children share 84 cookies. Each eats 5. How many cookies remain in total?', None), (_乙.replace('3', 'Three') + 'One child eats 6. How many does that child have left?', 22), (_丙 + 'Find net cost in dollars.', 56), (_丙 + 'How much does she spend in the end?', 56), (_丙 + 'How many notebooks does she have now?', 4), (_丙 + 'How much money does she get back?', 14), (_丙 + 'How much does she spend?', None), (_丙.replace('full', 'partial') + 'How much does she spend in the end?', None), ('Tom buys 6 shirts at $20 each. He returns 2 of them for a full refund. How much does he spend in the end?', 80)]
if __name__ == '__main__':
    壞 = [(q, 期, r) for q, 期 in 自測例 for r in [答(q)] if ((r or {}).get('答') if (r or {}).get('判') == '答' else None) != 期]
    print(f'每份進出 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
