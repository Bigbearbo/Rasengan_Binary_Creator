# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
import 數詞
import 載入
from 基本.查 import 用處的字

@lru_cache(None)
def _共用() -> dict:
    漲跌 = json.loads(載入.檔('漲跌讀者.json').read_text(encoding='utf-8'))
    倍 = {}
    for l in 載入.檔('英文階梯/概念表_分/吸附.jsonl').read_text(encoding='utf-8').splitlines():
        if '吸附·倍變' in l and (d := json.loads(l)).get('細類') == '吸附·倍變' and d['詞'].isascii():
            倍[d['詞']] = F(d['槽位對應']['倍']) if d.get('槽位對應') else None
    門 = []

    def 找(o):
        if isinstance(o, dict):
            if o.get('名') in ('大於', '小於', '大於等於', '小於等於'):
                門.extend(((w, o['名']) for w in o['說法'] if not w.startswith('or ')))
            for v in o.values():
                找(v)
        elif isinstance(o, list):
            for v in o:
                找(v)
    找(json.loads(載入.檔('英文階梯/高層詞碼.json').read_text(encoding='utf-8')))
    return {'漲': frozenset(漲跌['漲']), '跌': frozenset(漲跌['跌']), '現在': frozenset(漲跌['現在']), '倍': 倍, '門檻': sorted({*門, ('equal to', '等於'), ('equal', '等於'), ('the same as', '等於')}, key=lambda x: -len(x[0]))}

def _認得(字們, 名詞: set) -> bool:
    import 文法部件
    from 讀者寫行 import 字表
    from . import 一列數 as 列數
    小 = {*字表()['虛字'], *字表()['代名詞'], *用處的字('每一個'), 'if', 'after', 'then', 'when', 'suppose', 'do', 'does', 'did', 'both', 's', 'point', 'points', 'exactly', 'strictly', 'same', 'test', 'tests'}
    泛 = 列數._表()['泛稱']
    return all((w in 小 or w in 名詞 or w.removesuffix('s') in 泛 or (w.removesuffix('s') in 名詞) or ('人' in 文法部件.型別(w)) for w in 字們))

def 動(段: str, 列: list, 名詞: set) -> tuple | None:
    from . import 一列數 as 列數
    表, 共 = (列數._表(), _共用())
    import 句子成分
    人們 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', 段) if 句子成分.是人名(w)}
    字們 = 列數._字們(段)
    原 = {w: 列數._原形(w) for w in 字們}
    數們 = 列數._別的數(段)
    if 'percent' in 字們 or '%' in 段 or re.search('\\b(?:not|never|except|only|half of|twice as|times as)\\b', 段.lower()):
        return None
    拿 = {w for w in 字們 if 列數._是拿掉(原[w])}
    大, 小 = ({*字們} & 表['最大'], {*字們} & 表['最小'])
    每 = {*字們} & (用處的字('每一個') | {'all'})
    數字 = {w for w in 字們 if w in 列數._數字詞()}

    def 剩(*用過):
        return [w for w in 字們 if w not in set().union(*用過) | 數字]
    if 拿 and (大 or 小) and (not 數們) and (not 每):
        if len(大) > 1 or len(小) > 1 or {*字們} & {*數詞.第幾} or (not _認得(剩(拿, 大, 小, {'out'}), 名詞)) or (len(列) <= bool(大) + bool(小)):
            return None
        新 = list(列)
        if 小:
            新.remove(min(新))
        if 大:
            新.remove(max(新))
        return (新, '拿掉' + ('最大' if 大 else '') + ('最小' if 小 else ''))
    if 每 and (not 大) and (not 小):
        倍們 = {w for w in 字們 if 原[w] in 共['倍']}
        漲 = {w for w in 字們 if 原[w] in 共['漲'] or 原[w] in 表['加進來'] or w == 'bonus'}
        跌 = {w for w in 字們 if 原[w] in 共['跌'] or 原[w] in ('subtract', 'deduct')}
        import 移轉字
        失 = 拿 | {w for w in 字們 if 原[w] == 'take' or 移轉字.動詞表().get(原[w], ('', ''))[1] == '失'}
        if 失 and len(數們) == 1 and re.search('\\b(?:from|out of|off) (?:each|every|all)\\b', 段.lower()):
            跌 |= 失 | {'out'}
            if any((x < 數們[0][0] for x in 列)):
                return None
        if bool(倍們) + bool(漲) + bool(跌) != 1 or len(倍們) > 1 or (not _認得(剩(倍們, 漲, 跌, {w for w in 字們 if 原[w] in ('give', 'receive', 'get')}), 名詞 | (人們 if 失 and 跌 & 失 or (漲 and 每) else set()))):
            return None
        if 倍們:
            w = 原[next(iter(倍們))]
            倍 = 共['倍'][w]
            if 倍 is None:
                if len(數們) != 1 or not re.search('\\bby (?:\\d|[a-z]+$|[a-z]+\\W*$)', 段.strip(' .')):
                    return None
                倍 = 數們[0][0] if w == 'multiply' else 1 / 數們[0][0] if 數們[0][0] else None
            elif 數們:
                return None
            return ([x * 倍 for x in 列], f'每個乘 {倍}') if 倍 else None
        if len(數們) != 1 or 段[:數們[0][2]].rstrip(' $').lower().endswith(' to'):
            return None
        差 = 數們[0][0] if 漲 else -數們[0][0]
        return ([x + 差 for x in 列], f"每個{('加' if 漲 else '減')} {abs(差)}")
    換 = {w for w in 字們 if 原[w] in ('replace', 'correct', 'change', 'swap')}
    if 換 and len(數們) == 2 and (not 大) and (not 小) and (not 每):
        甲, 乙 = 數們
        if 甲[0] not in 列 or 列.count(甲[0]) != 1 or (not re.search('\\b(?:with|by|to|for) (?:an? |the )?(?:[a-z]+ (?:of )?)?\\$?$', 段[:乙[2]])) or (not _認得(剩(換), 名詞)):
            return None
        新 = list(列)
        新[新.index(甲[0])] = 乙[0]
        return (新, f'{甲[0]} 換成 {乙[0]}')
    序 = {w for w in 字們 if w in 數詞.第幾}
    多 = {*字們} & {'another', 'additional', 'then', 'also', 'later'} | 序
    if 多 and len(數們) == 1 and (not (拿 or 大 or 小 or 每 or 換)) and all((數詞.第幾[w] == len(列) + 1 for w in 序)) and _認得(剩(多, {w for w in 字們 if 原[w] in 表['加進來'] or 原[w] in ('record', 'score', 'get', 'earn', 'receive')}), 名詞):
        return ([*列, 數們[0][0]], f'多一個 {數們[0][0]}')
    return None

def 門檻(問: str, 名詞: set):
    from . import 一列數 as 列數
    式 = '|'.join((re.escape(w) for w, _ in _共用()['門檻']))
    們 = list(re.finditer(f'\\b(?P<門>{式}) (?:(?P<數>{列數._值})|(?:the |their |her |his |its )?(?P<種>average|mean|median|mode))(?: [a-z]+)?', 問, re.I))
    if not 們 and re.fullmatch('(?i)how (?:many times|often) (?:does|did) the mode (?:appear|occur|show up)(?: in (?:the|this) (?:list|set|data|data set))?\\?', 問):
        return ('幾個', '等於', '眾數')
    if len(們) != 1:
        return None
    m = 們[0]
    底 = 列數._數(m['數']) if m['數'] else 列數._哪種([m['種'].lower()])
    哪 = dict(_共用()['門檻'])[m['門'].lower()]
    前 = 問[:m.start()] + 問[m.end():]
    字們 = 列數._字們(前)
    if 列數._別的數(前):
        return None
    if 字們[1:3] == ['how', 'many'] and 字們[0] in ('on', 'in', 'during', 'for'):
        字們 = 字們[1:]
    if 字們[:2] == ['how', 'many']:
        種, 用過 = ('幾個', {'how', 'many'})
    else:
        種 = 列數._哪種(字們)
        用過 = {w for w in 字們 if 列數._哪種([w]) == 種} | {'what', 'that', 'which', *列數._命令()}
        if 種 not in ('平均', '合計', '中位', '最大', '最小') or not {'that', 'which'} & {*字們}:
            return None
    return (種, 哪, 底) if _認得([w for w in 字們 if w not in 用過], 名詞) else None

def 合(列: list, 哪: str, 底: F) -> list:
    比 = {'大於': lambda x: x > 底, '小於': lambda x: x < 底, '大於等於': lambda x: x >= 底, '小於等於': lambda x: x <= 底, '等於': lambda x: x == 底}[哪]
    return [x for x in 列 if 比(x)]

def 兩種(問: str, 名詞: set):
    from . import 一列數 as 列數
    字們 = 列數._字們(問)
    加 = {*字們} & {'sum', 'combined'}
    減 = {*字們} & {'difference', 'greater', 'larger', 'higher', 'more', 'less', 'smaller', 'lower', 'exceed', 'exceeds'}
    if bool(加) == bool(減) or 列數._別的數(問):
        return None
    段 = re.split('\\band\\b' if 加 or 'difference' in 字們 else '\\bthan\\b|\\bexceeds?\\b', 問.lower())
    if len(段) != 2:
        return None
    去 = 加 | 減 | {'what', 'how', 'by', 'much', 'many', 'between', 'and', 'than', *列數._命令()}
    種們 = [列數._哪種([w for w in 列數._字們(x) if w not in 去]) for x in 段]
    if not all(種們) or 種們[0] == 種們[1] or '合計' in 種們 or (not 加 and {*種們} == {'最大', '最小'}):
        return None
    if not _認得([w for w in 字們 if w not in 去 and (not 列數._哪種([w]))], 名詞):
        return None
    return ('加' if 加 else '差' if 'difference' in 字們 else '少' if 減 & {'less', 'smaller', 'lower'} else '多', *種們)

def 還要(問: str, 名詞: set, 幾個: int):
    from . import 一列數 as 列數
    字們, 數們 = (列數._字們(問), 列數._別的數(問))
    原 = {w: 列數._原形(w) for w in 字們}
    要 = {w for w in 字們 if 原[w] in ('need', 'must', 'require', 'should')}
    序 = {w for w in 字們 if w in 數詞.第幾}
    if not 要 or len(數們) != 1 or 列數._哪種([w for w in 字們 if w not in 要]) != '平均' or any((數詞.第幾[w] != 幾個 + 1 for w in 序)) or (not (序 or 'next' in 字們)):
        return None
    用過 = 要 | 序 | {w for w in 字們 if 列數._哪種([w]) == '平均' or 原[w] in ('reach', 'get', 'earn', 'score', 'have', 'bring', 'make', 'raise')} | {'what', 'next', 'order', *列數._命令()}
    return 數們[0][0] if _認得([w for w in 字們 if w not in 用過], 名詞) else None
