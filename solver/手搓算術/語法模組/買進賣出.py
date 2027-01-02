# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from fractions import Fraction as F
from functools import lru_cache
from 基本.查 import 字式
_錢 = re.compile('\\$ ?(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) (?:dollars?|bucks)\\b')
_每個 = re.compile('(?i)^,? ?(?:each|apiece|(?:per|an?|for (?:each|every|one)|for an?|each|every) (?!loss|profit|gain|total|discount)(?:unit|(?:[a-z]+ )?[a-z]+))\\b')

@lru_cache(None)
def 字表() -> dict:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '買進賣出.json'), encoding='utf-8') as f:
        return {k: re.compile('(?i)\\b(?:' + '|'.join(v) + ')\\b') for k, v in json.load(f).items() if k != '說明'}

def _幹(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def _段們(句: str) -> list:
    句 = re.sub('(?i)^after (\\d+ of [^,]+), ', '\\1 and ', 句)
    句 = re.sub('(?i)^(?:after|having) ([a-z]+ing) (.+?), ', lambda m: f'{m[1]} {m[2]} and ', 句)
    return [x for x in re.split('(?i),? (?:and|but|while|whereas|then)(?: then)? (?=(?:the |its |their |each |it |they |he |she )*(?:\\d+ )?(?:[a-z]+ ){0,3}?(?:sells?|sold|resells?|resold|brings?|costs?|charge[sd]?|is|are|was|were|buys?|bought|pa(?:ys?|id)|the rest|the others|throws|gives|loses|cost price|selling price|\\d+ (?:of )?(?:them )?(?:break|broke)))|(?<=\\d) (?=after paying\\b)|(?<=\\w) (?=after paying\\b)|, (?=and the cost|the cost|each costs)', 句) if x and x.strip(' .,')]

def _哪格(段: str, 位: int, 尾: int) -> str:
    表 = 字表()
    後, 前 = (段[尾:], 段[:位])
    if (m := re.match('(?i)^,? ?(?:(?P<賺>(?:in |of )?(?:profit|gain)|(?:more|higher|above)\\b(?: than)?)|(?P<虧>(?:in |of )?loss|(?:less|lower|short|below)\\b(?: (?:than|of))?))\\b', 後)):
        return '差賺' if m['賺'] else '差虧'
    if (m := re.match('(?i)^ (?:(?P<進>(?:purchase |original |acquisition )?cost)|(?P<賣>selling price|sale price))\\b', 後)):
        return '進' if m['進'] else '賣'
    if (m := re.search('(?i)\\b(?:(?P<賺>profit|gain|higher by|more by|above (?:its |the )?cost by)|(?P<虧>loss|lower by|less by|short by|below (?:its |the )?cost by|short))(?: (?:of|by|is|was))?(?: (?:just|only|about))? ?$', 前)):
        return '差賺' if m['賺'] else '差虧'
    近 = {k: max((m.end() for m in 表[k].finditer(前)), default=-1) for k in ('進', '賣')}
    if max(近.values()) >= 0:
        return max(近, key=近.get)
    近 = {k: min((m.start() for m in 表[k].finditer(後)), default=10 ** 6) for k in ('進', '賣')}
    return min(近, key=近.get) if min(近.values()) < 10 ** 6 else ''
我 = '買賣'

def 數在哪(句: str, 底=None):
    import 螺旋語 as 語
    有 = [(F(m[0]), m[0], m.start()) for m in re.finditer('(?<![\\d.])\\d+(?:\\.\\d+)?', 句)]
    有 += [(F(d['值']), d['原字'], d['位']) for d in 語.取欄(底 or [], '數') if re.fullmatch('\\d+(?:\\.\\d+)?', d['值']) and (not d['原字'][:1].isdigit())]

    def 找(值) -> tuple:
        k = next((k for k, x in enumerate(有) if x[0] == F(值)), None)
        return ('', '') if k is None else (lambda x: (x[1], str(x[2])))(有.pop(k))
    return 找

def 讀(句: str, 底=None) -> list:
    import 螺旋語 as 語
    不懂 = lambda 因: [語.行('不懂', 我, 因, '')]
    import 拔問
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        return _讀問(句)
    import 先算再問
    from 概念 import 塗掉幾成, 賣的那邊
    是本錢 = re.search('(?i)\\bat (?:a|the) (?:total|combined) cost of\\b', 句)
    句 = 賣的那邊.一個的價(句)
    句 = re.sub('\\bfor a total of\\b', 'costing a total of', 句) if 是本錢 else 句
    if __import__('概念.收費', fromlist=['每件好幾筆']).每件好幾筆(' '.join(先算再問.句們(句))):
        return 不懂('每一件好幾筆，歸 買單')
    找, (句, 成們) = (數在哪(句, 底), 塗掉幾成.塗(句, 底))
    成們, 句 = ([x[0] for x in 成們], ' '.join(先算再問.句們(句)))
    if re.search('(?i)\\bfor every (?!1\\b)\\d+ [a-z]', 句) and re.search('(?i)\\b(?:is|are|was|were) paid\\b', 句):
        return 不懂('每幾個得多少，不是買賣')
    句 = re.sub('(?i)\\b(\\d+) (?:dozen|12)(?: of)? (?=[a-z])', lambda m: f'{int(m[1]) * 12} ', 句)
    if not re.search('\\d', 句) and (not any((字表()[k].search(句) for k in ('進', '賣', '差')))) and (not 成們):
        return [語.行('買賣話', '少了沒說', '', '', '')] if 字表()['壞了'].search(句) else []
    付了 = __import__('概念.收費', fromlist=['字表']).字表()['付了']
    if re.search(f'(?i)\\b(?:more|less) than (?-i:[A-Z][a-z]+|(?:his|her|the|their|an?) [a-z]+) (?:did|does|{付了})\\b', 句):
        return 不懂('跟別人付的比，不是賺賠')
    句 = re.sub('(?i)\\b(?:a |the )?(?:flat |single |(?:one|1)-time )?(\\d+(?:\\.\\d+)?)-dollar (?=(?:[a-z]+ )?(?:fee|charge|cost)\\b)', '$\\1 ', 句)
    句 = re.sub('(?i), (?:while |also )?paying (?=\\$)', ' and pays ', 句)
    出 = []
    寫錢 = lambda 格, 值, 每: 出.append(語.行('買賣錢', 格, str(值), '每' if 每 else '整', *找(值)))
    話 = lambda 哪種, 什麼: 出.append(語.行('買賣話', 哪種, 什麼, '', ''))
    if re.search('(?i)\\b\\d+ years? old\\b', 句) and (not _錢.search(句)):
        return []
    import 句子成分
    from 概念 import 附加費
    if (字們 := set(re.findall('[a-z]+', 句.lower()))) & {*附加費.字表()['要加fee']} and 字們 & {'charge', 'charges', 'charged'}:
        return 不懂('另外收的費，這裡沒有那一格')
    if re.search('(?i)\\b(?:second|another|other)\\b.*\\bsame cost\\b', 句):
        if len((m := _錢.findall(句))) != 1 or not 字表()['賣'].search(句):
            return 不懂('另一件的價錢沒讀到')
        值 = F(m[0][0] or m[0][1])
        return [語.行('買賣錢', '另一件賣', str(值), '整', *找(值))]
    for m in re.finditer('(?i)\\b(?:an?|each|every|one|1) (?:[a-z]+ )?([a-z]+)\\b', 句):
        話('一個', _幹(m[1]))
    if (m := re.search(f'(?i)\\bthe other ({塗掉幾成.記號})', 句)):
        成們.pop(len(re.findall(塗掉幾成.記號, 句[:m.start(1)])))
        句 = 句[:m.start()] + 'the rest' + 句[m.end():]
    if 字表()['其餘'].search(句):
        話('其餘', '')
    if re.search('(?i)\\b\\d+ pairs? of ', 句):
        句 = re.sub(f"(?i)\\b(?:an?|{字式('每一個')}) pair\\b(?! of)", 'each', 句)
    句 = re.sub('(?i)\\bpairs? of ', '', 句.strip().rstrip('.'))
    句 = re.sub('(?i)\\b(per|an?|each|every|all \\d+|\\d+) pairs?\\b', '\\1 pair', 句)
    for w in {w for m in re.finditer('\\b([A-Z][a-z]+) (?:[a-z]+ )?([a-z]+)\\b|\\bby ([A-Z][a-z]+)\\b', 句) for w in _人(m)}:
        話('人', w)
    if (m := re.match('(?i)^(.*?)\\b(?:are|is|were|was) (.+?) and (.+?),? respectively$', 句)):
        錢們 = [_錢.search(x) for x in (m[2], m[3])]
        格們 = [_哪格(x + ' $1', len(x) + 1, len(x) + 3) for x in re.split('(?i) and ', m[1], maxsplit=1)]
        if not all(錢們) or sorted(格們) != sorted(['進', '賣']):
            return 不懂('respectively 對不起來')
        for 格, 錢 in zip(格們, 錢們):
            寫錢(格, F(錢[1] or 錢[2]), re.search('(?i)\\b(?:per|each|unit|an?)\\b', m[1]))
        return 出
    都每 = bool(re.match('(?i)^each\\b', 句))
    句 = re.sub('(?i)\\b(each|every) (?:1|one)\\b|^1 (?=(?:is |was )?(?:sells?|sold)\\b)', lambda m: m[1] or '', 句)
    if (m := re.match('([A-Z][a-z]+) ', 句)) and 句子成分.是人名(m[1]):
        話('人' if 字表()['賣'].search(句) and (not 字表()['進'].search(句)) else '原主', m[1])
    if any((字表()['壞了'].search(x) and re.search(f"(?i)^(?:and |but )?{字式('沒說幾個')}\\b", x.strip()) and (not re.search('\\d|⟨', x)) for x in re.split('[,;] (?:and |but )?| and ', 句))):
        話('少了沒說', '')
    for 段 in _段們(句):
        這段的 = [成們.pop(0) for _ in re.findall(塗掉幾成.記號, 段)]
        if (因 := _讀段(段, 這段的, 都每, 寫錢, 話, lambda 格, 值, 名: 出.append(語.行('買賣數', 格, str(值), 名, *找(值))))):
            return 不懂(因)
    return 出 if any((not x.startswith('買賣話') for x in 出)) or any(('｜人' not in x and '｜一個' not in x for x in 出)) else []

def _人(m) -> list:
    import 句子成分
    w = m[1] if m[1] and (字表()['進'].fullmatch(m[2]) or 字表()['賣'].fullmatch(m[2])) and (not m[2].startswith('cost')) else m[3]
    return [w] if w and 句子成分.是人名(w) else []

def _讀段(段: str, 成們: list, 都每: bool, 寫錢, 話, 寫數) -> str:
    import 文法部件
    if re.search('(?i)\\b(?:twice|dozen|discount|off|more|less|fewer|tax|hours?|days?|weeks?|months?)\\b', 段) and 成們 or re.search('(?i)\\b(?:twice|dozen|discount|tax|hours?|days?|weeks?|months?)\\b', 段):
        return '打折、幾天那些，這裡不管'
    段 = re.sub('(?i)\\b(for|at) (\\d+(?:\\.\\d+)?)(?=$|,| (?:each|apiece)\\b)', '\\1 $\\2', 段)
    if len(成們) > 1:
        return '一段裡說了兩個幾成'
    成, 段 = (成們[0] if 成們 else None, re.sub('⟨成*⟩', '⟨成⟩', 段))
    if 成 is not None and (not 0 < 成 < 1):
        return '拿走的比全部還多'
    錢們 = list(_錢.finditer(段))
    動 = re.findall('[a-z]+', 段.lower())
    賣嗎, 買嗎 = (bool(字表()['賣'].search(段)), bool(字表()['進'].search(段)))
    壞了 = any((文法部件.動向(詞形原(w)) == '失' and (not 字表()['進'].search(w)) and (not 字表()['賣'].search(w)) for w in 動 if w not in ('for', 'at', 'left'))) or bool(字表()['壞了'].search(段))
    if 成 is not None:
        if 賣嗎 == (壞了 or bool(字表()['留著'].search(段))) or 買嗎:
            return '說了幾成，看不出是賣掉還是拿走'
        寫數('賣成' if 賣嗎 else '失成', 成, '')
    if re.search('(?i)\\b(?:some|several|a few|many|most|part) of\\b|\\bsells? some\\b', 段):
        話('些', '只說賣掉一些，沒說幾個')
    數們 = [m for m in re.finditer('(?<![\\d.$])\\b(\\d+(?:\\.\\d+)?)\\b(?!\\.\\d)', 段) if not any((a.start() <= m.start() < a.end() for a in 錢們))]
    if len(數們) > 1:
        return '一段裡有兩個數'
    for m in 數們:
        其中 = re.match('(?i) of (?:them|these|those|the [a-z]+)\\b', 段[m.end():])
        名, 單 = _名字(段[m.end():])
        if 單:
            話('單位', 單)
        if 成 is not None:
            if not re.search('(?i)⟨成⟩ (?:of )?(?:an?|the|his|her|its|their)? ?$', 段[:m.start()]) and (not (re.search('⟨成⟩', 段[m.end():]) and (re.match('(?i)of ', 段) or re.search(',| and ', 段[m.end():段.index('⟨成⟩')])))):
                return '一段裡有一個數、又有幾成'
            格 = '幾'
        elif (前 := 段[:m.start()].rstrip().lower()).endswith('all') or (賣嗎 and (not 買嗎)):
            格 = '賣幾'
        elif 壞了:
            格 = '失'
        elif 其中 and (not 買嗎) or 字表()['留著'].search(段):
            格 = '其中'
        else:
            格 = '買' if 買嗎 or re.search('(?i)\\b(?:has|have|had|makes?|made|bakes?|baked|produces?|grows?|order\\w*)\\b', 段) else '幾'
        寫數(格, F(m[1]), 名)
    if (物 := re.search('(?i)\\b(?:sells?|sold|buys?|bought|purchases?|purchased|resells?) (?!by\\b|it\\b|them\\b|all\\b|each\\b|every\\b|(?:the |his |her |their )?(?:rest|others?|remainder|leftovers?)\\b|what\\b|for\\b|at\\b|\\d)(?:the |an? |his |her |their |its )?((?:[a-z]+ )?[a-z]+?)(?= (?:for|at|and|to)\\b|$)', 段)):
        話('物', _幹(物[1].split()[-1]))
    for m in 錢們:
        格 = _哪格(段, m.start(), m.end())
        if not 格:
            return '一筆錢看不出是買的還是賣的'
        if (單 := re.match('(?i),? ?(?:per|an?|for (?:each|every)|each|every) (?!sold\\b|for\\b|of\\b|and\\b|on\\b|to\\b|at\\b)([a-z]+)\\b', 段[m.end():])):
            話('每單位', _單位名(單[1])) if _單位名(單[1]) else 話('每物', _幹(單[1]))
        elif (頭 := re.match('(?i)(?:each|every) ([a-z]+)\\b(?= (?:is |was )?(?:sells?|sold|costs?|goes|brings)\\b)', 段)):
            話('每物', _幹(頭[1]))
        每 = 都每 or bool(_每個.match(段[m.end():]) or re.search('(?i)\\b(?:each|every|per|unit)\\b', 段[:m.start()]) or 段[m.end():].strip().lower() in ('each', 'apiece'))
        寫錢(格, F(m[1] or m[2]), 每)
    if not 錢們 and (not 數們) and (賣嗎 or 買嗎) and re.search('(?i)\\b(?:scar|other|another)\\b', 段):
        return '另外那件沒說多少錢'
    return ''

def _單位名(w: str) -> str:
    import 單位換算
    u = 單位換算.單位(w.lower()) if _幹(w) not in ('pair', 'dozen') else None
    return u.canon if u else ''

def _名字(後: str) -> tuple:
    if (m := re.match('(?i)[- ]([a-z]+)\\b(?: of (?!it\\b|them\\b|his\\b|her\\b|the\\b)([a-z]+))?', 後)):
        if (單 := _單位名(m[1])):
            return (_幹(m[2]) if m[2] else '', 單)
    名 = re.match('(?i) (?:of (?:them|these|those|the [a-z]+)|(?:[a-z]+ ){0,2}?([a-z]+s|pair|people|children))\\b', 後)
    return (_幹(名[1]) if 名 and 名[1] and (名[1].lower() != 'pair') else '', '')

def 詞形原(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w) or w

def _問哪格(問: str) -> str:
    表 = 字表()
    for 格 in ('問一個賺', '問利', '問虧', '問總收', '問總花', '問賣價', '問進價'):
        if 表[格].search(問):
            return '' if 格 == '問總收' and 表['還要扣'].search(問) else 格
    return ''

def _讀問(問: str) -> list:
    import 先算再問 as 先
    import 螺旋語 as 語
    if re.match('(?i)^how many (?!dollars)', 問):
        return []
    for 格, 種 in (('問賺賣幾成', '賣'), ('問賺本幾成', '本')):
        if 字表()[格].search(問) and (not re.search('\\d', 問)):
            return [語.行('求買賣', 格, '', '', '')]
    if (m := re.search('(?i)\\b(?:make|gives?|gain|earn|get|for|at|making)\\b[^?]*?(\\d+(?:\\.\\d+)?)(?:%| percent) (?P<向>profit|gain|loss)(?: (?:on|of|over) (?:the |his |her |its |their )?(?P<照>[a-z ]+?))?\\s*\\?', 問)):
        照 = m['照'] or 'cost'
        if not re.fullmatch('(?i)(?:costs?|cost price|purchase price|it|them|each(?: one)?)', 照.strip()) or not 字表()['問賣價'].search(問):
            return []
        return [語.行('要賺幾成', str(F(m[1]) / 100 * (-1 if m['向'].lower() == 'loss' else 1))), 語.行('求買賣', '要賺賣多少', '每' if re.search('(?i)\\b(?:each|every|apiece|per|one)\\b', 問) else '', '', '')]
    if re.search('(?i)\\bpercent|%', 問):
        return []
    只說賺 = not re.search('(?i)\\b(?:profit|gain|loss|lose|lost)\\b', 問)
    兩件 = re.search('(?i)\\b(?:cost|pay)\\b', 問) and re.search('(?i)\\b(?:combined|together|altogether|both|(?:two|2) [a-z]+)\\b', 問)
    if not (要 := ('問兩件' if 兩件 else _問哪格(問))):
        return []
    數們 = 先.數們(re.sub('\\$ ?\\d+', '', 問))
    if len(數們) > 1 or '$' in 問:
        return []
    import 數 as 數字
    if not 數們 and 要 in ('問利', '問總收', '問總花') and (字數 := re.search('(?i)\\bfor (?P<幾>[a-z]+)(?= [a-z]+s\\b)', 問)) and ((幾 := 數字.取值(字數['幾'])) is not None) and (幾 > 1):
        return [語.行('求買賣', '問賺' if 要 == '問利' and 只說賺 else 要, str(幾), 字數['幾'], str(字數.start('幾')))]
    return [語.行('求買賣', '問賺' if 要 == '問利' and 只說賺 else 要, 數們[0] if 數們 else '', *(數在哪(問)(數們[0]) if 數們 else ('', '')))]

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    try:
        求, 三 = (語.取欄(行們, '求買賣')[0], [語.取欄(行們, k) for k in ('買賣錢', '買賣數', '買賣話')])
        if 求['問'] in ('問賺本幾成', '問賺賣幾成', '要賺賣多少'):
            值, 怎 = _幾成(求, 三, 語.取欄(行們, '要賺幾成'))
            return [語.行('補好', '求買賣', str(值), 怎, 我)]
        值, 怎 = _算(語.取欄(行們, '求買賣')[0], *(語.取欄(行們, k) for k in ('買賣錢', '買賣數', '買賣話')))
    except _不會 as e:
        return [語.行('不懂', 我, f'題目沒說：{e}' if e.沒說 else str(e), '')]
    return [語.行('補好', '求買賣', str(值), 怎, 我)]

def _幾成(求: dict, 三: list, 要賺: list) -> tuple:
    if not 三[1]:
        三 = [[{**d, '每': '整'} for d in 三[0]], *三[1:]]
    問 = lambda 格: _算({'問': 格, '幾': ''}, *三)[0]
    if 求['問'] == '要賺賣多少':
        進 = [d for d in 三[0] if d['格'] == '進']
        if len(進) != 1 or len(三[0]) != 1:
            raise _不會('花多少，沒有剛好說清楚')
        幾 = [F(d['值']) for d in 三[1] if d['格'] in ('買', '幾')]
        價, 每 = (F(進[0]['值']), 進[0]['每'] == '每')
        if len(幾) > 1 or (幾 and (not 每) and (求['幾'] != '每') and (幾[0] != 1)) or (每 and 求['幾'] != '每' and 幾 and (幾[0] != 1)) or (求['幾'] == '每' and (not 每) and (not 幾)):
            raise _不會('問一個賣多少，還是全部賣多少，看不出來')
        價 = 價 / 幾[0] if 求['幾'] == '每' and (not 每) else 價
        return (價 * (1 + F(要賺[0]['幾成'])), f"{價} × (1 + {要賺[0]['幾成']})")
    try:
        差 = 問('問利')
    except _不會:
        差 = 問('問虧')
    try:
        底 = 問('問總花' if 求['問'] == '問賺本幾成' else '問總收')
    except _不會:
        們 = [F(d['值']) for d in 三[0] if d['格'] == ('進' if 求['問'] == '問賺本幾成' else '賣')]
        幾 = {F(d['值']) for d in 三[1]}
        每 = any((d['每'] == '每' for d in 三[0] if d['格'] == ('進' if 求['問'] == '問賺本幾成' else '賣')))
        if len(們) != 1 or len(幾) > 1 or (每 and (not 幾)):
            raise
        底 = 們[0] * (幾.pop() if 每 else 1)
    return (差 / 底 * 100, f'{差} ÷ {底}')
_泛稱 = ('item', 'piece', 'one', 'unit', 'copy', 'thing')

class _不會(ValueError):

    def __init__(self, 因, 沒說=False):
        super().__init__(因)
        self.沒說 = 沒說

def _算(求: dict, 錢們: list, 數們: list, 話們: list) -> tuple:
    要, 說死 = ('問利' if 求['問'] == '問賺' else 求['問'], 求['問'] != '問賺')
    格 = lambda k: [(F(d['值']), d['每'] == '每') for d in 錢們 if d['格'] == k]
    帳 = {'進': 格('進'), '賣': 格('賣'), '差': [(F(d['值']), d['格'] == '差賺', d['每'] == '每') for d in 錢們 if d['格'].startswith('差')]}
    說 = lambda k: [d['什麼'] for d in 話們 if d['話'] == k]
    數 = {}
    for d in 數們:
        k = d['格'] if d['格'] != '其中' else '失' if 說('其餘') else '幾'
        if k == '失':
            數[k] = 數.get(k, 0) + F(d['值'])
        elif 數.setdefault(k, F(d['值'])) != F(d['值']):
            raise _不會('同一種個數說了兩個')
    全們 = [數[k] for k in ('買', '幾') if k in 數]
    for k in ('失', '賣'):
        if f'{k}成' in 數:
            if len(全們) != 1 or '失' in 數 or '賣幾' in 數 or (('失成' in 數) == ('賣成' in 數)) or (數[f'{k}成'].denominator == 1):
                raise _不會('是哪一堆的幾成，看不出來')
            數['失' if k == '失' else '賣幾'] = 全們[0] * 數[f'{k}成']
            if not 說('單位') and (全們[0] * 數[f'{k}成']).denominator != 1:
                raise _不會('幾成算出來不是整個的')
    失 = 數.get('失', F(0))
    if 說('少了沒說') and (not {'失', '賣幾'} & {*數}) and any((每 for _, 每 in 帳['賣'])):
        raise _不會('壞掉、沒了的有幾個', True)
    if len({*說('單位'), *說('每單位')}) > 1 or (說('每單位') and (not 說('單位'))) or (說('單位') and 說('每物')):
        raise _不會('說的不是同一種單位')
    if 要 == '問利' and (not 說死) and (not 帳['進']) and (not 帳['差']) and 帳['賣']:
        要 = '問總收'
    if not (帳['賣'] or 帳['差']) and 要 not in ('問利', '問虧'):
        raise _不會('只說買，不歸這裡')
    if not 帳['差'] and (not (帳['進'] and 帳['賣'])) and (要 not in ('問利', '問虧', *(['問總收'] if 帳['賣'] else []))):
        raise _不會('只有一種價錢，不歸這裡')
    if 要 in ('問總花', '問兩件') and 帳['進'] and 帳['賣'] and 帳['進'][0][1] and (not 帳['賣'][0][1]):
        raise _不會('另外收的錢，不歸這裡')
    if (另 := 格('另一件賣')):
        if len(另) == len(帳['賣']) == len(帳['差']) == 1 and (not 帳['進']) and (not 數) and (要 in ('問兩件', '問總花')):
            本 = 帳['賣'][0][0] + (-1 if 帳['差'][0][1] else 1) * 帳['差'][0][0]
            if 本 > 0:
                return (2 * 本, f'2 × {本}')
        raise _不會('兩件一樣的，還不會這樣問')
    if len(帳['差']) == 2 == 數.get('買') and len(帳['進']) == 1 and 帳['進'][0][1] and (not 帳['賣']) and (要 == '問總收'):
        得 = 帳['進'][0][0] * 2 + sum((x[0] if x[1] else -x[0] for x in 帳['差']))
        if 得 > 0:
            return (得, f"{帳['進'][0][0]} × 2，加上賺的、扣掉賠的")
    要 = '問總花' if 要 == '問兩件' else 要
    if 要 == '問利' and len(帳['進']) > 1 and (len(帳['賣']) == 1) and (not 帳['差']) and (not 數) and (not any((x[1] for x in (*帳['進'], *帳['賣'])))):
        花 = sum((x[0] for x in 帳['進']))
        if 帳['賣'][0][0] > 花:
            return (帳['賣'][0][0] - 花, f"{帳['賣'][0][0]} − {花}")
    外加 = [x[0] for x in 帳['進'][1:]]
    if any((x[1] for x in 帳['進'][1:])) or (外加 and (not 帳['進'][0][1] or 要 != '問利' or (not 帳['賣']))) or len(帳['賣']) > 1 or (len(帳['差']) > 1):
        raise _不會('進價、賣價說了不只一個')
    if len({*說('人')}) > 1:
        raise _不會(f"買的和賣的不是同一個人：{'、'.join(sorted({*說('人')}))}" if 要 in ('問利', '問虧') else '不知道是誰的', True)
    if 說('人') and 說('原主') and (not {*說('人')} <= {*說('原主')}):
        raise _不會('賣的人不是本來有那些東西的人')
    物們 = [*(d['名'] for d in 數們 if d['名']), *說('物')]
    if len({*物們}) > 1:
        raise _不會(f"買的和賣的不是同一種東西：{'、'.join(dict.fromkeys(物們))}", bool(帳['進'] and 帳['賣']))
    if 物們 and (別 := ({*說('每物')} - {*物們, *_泛稱})) and (not {*說('每物')} & {*物們}):
        raise _不會(f"價錢說的是一 {'、'.join(sorted(別))}，不是一個 {物們[0]}")
    if (些 := 說('些')):
        raise _不會(些[0], True)
    問數 = F(求['幾']) if 求['幾'] else None
    幾 = 數.get('幾', 問數)
    買 = 數.get('買', 幾)
    賣 = 數['賣幾'] if '賣幾' in 數 else 買 - 失 if 買 is not None else None
    if 買 is None:
        買 = 賣 if not 失 else None
    進, 賣價, 差 = (帳[k][0] if 帳[k] else None for k in ('進', '賣', '差'))
    if 差 and (not 進) and (not 賣價):
        raise _不會('只說賺賠多少，沒說買多少錢，也沒說賣多少錢', 要 in ('問進價', '問賣價'))
    if 要 == '問利' and (not 差) and (not (進 and 賣價)):
        raise _不會('沒說賣多少錢' if 進 else '沒說買多少錢', 說死)
    if 進 and 賣價 and (not 進[1]) and (not 賣價[1]) and (數.get('賣幾') not in (None, 1)):
        if not 物們 or 物們[0] not in 說('一個'):
            raise _不會('價錢說的是一個還是整批，看不出來')
        進, 賣價 = ((進[0], True), (賣價[0], True))
    if 進 and 賣價 and (not 進[1]) and (not 賣價[1]) and ('買' not in 數) and ((問數 or 0) > 1):
        進, 賣價 = ((進[0], True), (賣價[0], True))
    if 差:
        if 進 and 賣價 or not (進 or 賣價) or (買 not in (None, 1) and (not 差[2])):
            raise _不會('賺賠說的是一個還是全部，看不出來')
        向 = 1 if 差[1] else -1
        if 進:
            賣價 = (進[0] + 向 * 差[0], 進[1])
        else:
            進 = (賣價[0] - 向 * 差[0], 賣價[1])
        if min(賣價[0], 進[0]) <= 0:
            raise _不會('賠的比買的還多')
    單件 = 買 is None and (差 is not None or (not (進 and 進[1]) and (not (賣價 and 賣價[1]))))
    if 單件:
        買 = 賣 = F(1)
    if 要 == '問一個賺':
        if not (進 and 賣價 and (進[1] == 賣價[1])):
            raise _不會('一個買多少、賣多少，沒有都說')
        return (_要正(賣價[0] - 進[0]), f'{賣價[0]} − {進[0]}')
    if 要 in ('問賣價', '問進價'):
        得 = 賣價 if 要 == '問賣價' else 進
        if not (差 and 單件 and 得):
            raise _不會('這樣問還不會')
        return (得[0], f"{('進' if 要 == '問賣價' else '賣')}價加減 {差[0]}")
    if 買 is None and (進 and 進[1] or (賣價 and 賣價[1])):
        raise _不會('沒說一共幾個', True)
    if 賣 is not None and 買 is not None and (賣 > 買 or 賣 <= 0):
        raise _不會('賣的比買的多')
    if 要 == '問利' and 問數 and (問數 == 賣) and (買 is not None) and (賣 < 買) and 進 and 進[1] and ('賣幾' in 數):
        買 = 賣
    收 = None if not 賣價 else 賣價[0] * (賣 if 賣價[1] else 1)
    花 = None if not 進 else 進[0] * (買 if 進[1] else 1)
    花 = 花 + sum(外加) if 花 else 花
    if 要 in ('問總收', '問總花'):
        得 = 收 if 要 == '問總收' else 花
        if not 得 or 單件:
            raise _不會('這樣問還不會')
        if 問數 and 問數 != (賣 if 要 == '問總收' else 買):
            raise _不會(f"問的是 {求['幾']} 個，說的不是這麼多個")
        return (得, f"{(賣 if 要 == '問總收' else 買)} 個的錢")
    if not 收 or not 花:
        raise _不會('收多少、花多少，沒有都說')
    return (_要正(收 - 花), f'{收} − {花}') if 要 == '問利' else (_要正(花 - 收), f'{花} − {收}')

def _要正(x):
    if x <= 0:
        raise _不會('賺和賠問反了')
    return x

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
