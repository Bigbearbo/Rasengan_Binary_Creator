# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import os as _os
import re
from fractions import Fraction
import 概念詞 as _K
import 字組 as _字
_BE = {'is', 'are', 'was', 'were', 'be', 'been', 'being'}
_助 = {'does', 'do', 'did', 'will', 'can', 'would'}
_快 = {}
_嚴 = [True]

def _節點們():
    if '節點' not in _快:
        _快['節點'] = {n: d for n, d in _K.節點們().items() if n.startswith('吸附·')}
    return _快['節點']

def _刷新():
    版 = _K.版()
    if _快.get('節點版') != 版:
        _快.pop('節點', None)
        _快['上位'] = {}
        _快['節點版'] = 版

def _性別(名):
    if '性別' not in _快:
        import json
        import os
        try:
            d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '知識庫', '人名性別.json'), encoding='utf-8'))
            _快['性別'] = ({w.lower() for w in d['女名']}, {w.lower() for w in d['男名']})
        except Exception:
            _快['性別'] = (set(), set())
    女, 男 = _快['性別']
    親 = _節點們().get('吸附·親屬性別') or {}
    尾 = str(名).split('的')[-1]
    if 尾 in 親.get('女', ()):
        return 'f'
    if 尾 in 親.get('男', ()):
        return 'm'
    if 名 in (_節點們().get('吸附·中性名') or {}).get('名單', ()):
        return None
    return 'f' if 名 in 女 and 名 not in 男 else 'm' if 名 in 男 and 名 not in 女 else None

def _所屬部件():
    if '所屬部件' not in _快:
        import json
        import os
        try:
            d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '知識庫', '吸附_所屬部件.json'), encoding='utf-8'))
            _快['所屬部件'] = (d.get('可所屬', {}), d.get('部件', {}))
        except Exception:
            _快['所屬部件'] = ({}, {})
    return _快['所屬部件']

def _是部件(部, 整):
    return 整 in _所屬部件()[1].get(_單(部), ())

def _名概(x):
    return x['型'] == '概' and any((_是(x, n) for n in ('吸附·容器', '吸附·常用集體', '吸附·錢', '吸附·交通工具', '吸附·日常位置', '吸附·容量詞')))

def _可所屬(頭):
    return _單(頭) in _所屬部件()[0]

def _值(節點, 欄):
    快 = _快.setdefault('上位', {})
    k = ('值表', 節點, 欄)
    if k not in 快:
        快[k] = _K.值表(節點, 欄)
    return 快[k]

def _上位鏈(n):
    快 = _快.setdefault('上位', {})
    if n in 快:
        return 快[n]
    from 常識 import 關係查詢 as _關係查詢
    out = _關係查詢.上位序(n, lambda 節點: (_節點們().get(節點) or {}).get('上位') or []) if n else []
    快[n] = out
    return out

def _詞典():
    版 = _K.版()
    if _快.get('版') == 版:
        return _快['典']
    典 = {}

    def 加(片, n):
        k = tuple(片.lower().split())
        if n not in 典.setdefault(k, []):
            典[k].append(n)
    for d in _K._表():
        n = d.get('細類', '')
        if not n.startswith('吸附·') or d.get('細類') == '節點':
            continue
        字 = d['詞'].split()
        if 字 and 字[0] == 'be':
            for b in ('is', 'are', 'was', 'were', 'be'):
                加(' '.join([b] + 字[1:]), n)
            continue
        if d.get('詞類') == '動詞' and 字:
            for 形 in _K.詞形(字[0]):
                加(' '.join([形] + 字[1:]), n)
        else:
            加(d['詞'], n)
    for n, d in _節點們().items():
        if d.get('字組'):
            for w in _字.字(d['字組']):
                加(w, n)
                加(_複(w), n)
    for n in ('吸附·容器', '吸附·常用集體', '吸附·交通工具', '吸附·日常位置', '吸附·容量詞'):
        for d in _K._表():
            if d.get('細類') == n:
                加(_單(d['詞']), n)
                if not (n == '吸附·日常位置' and d['詞'] in ('work', 'home')):
                    加(_複(_單(d['詞'])), n)
    _快.update(版=版, 典=典, 數=_K.值表('吸附·數詞', '值'), 倍=_K.值表('吸附·倍字', '倍'))
    return 典

def _複(w):
    return w[:-1] + 'ies' if re.search('[^aeiou]y$', w) else w + ('es' if re.search('(?:s|sh|ch|x)$', w) else 's')

def _開關(名):
    return _os.environ.get(名, '1') not in ('0', 'false', 'False')

def _裸數位(主幹):
    return next((k for k, x in enumerate(主幹) if x['型'] == '數' and x.get('值') is not None and (k > 0) and (主幹[k - 1]['型'] == '概' and _是(主幹[k - 1], '吸附·流動') or (k > 1 and 主幹[k - 1]['型'] == '名' and (主幹[k - 2]['型'] == '概') and _是(主幹[k - 2], '吸附·流動'))) and (k + 1 == len(主幹) or 主幹[k + 1]['型'] == '標' or (主幹[k + 1]['型'] == '概' and (_是(主幹[k + 1], '吸附·終點') or _是(主幹[k + 1], '吸附·起點'))))), None)
_動詞原形 = {'lost': 'lose', 'losing': 'lose', 'bought': 'buy', 'buying': 'buy', 'gave': 'give', 'giving': 'give', 'given': 'give', 'got': 'get', 'getting': 'get', 'gotten': 'get', 'sold': 'sell', 'selling': 'sell', 'spent': 'spend', 'spending': 'spend', 'found': 'find', 'finding': 'find', 'ate': 'eat', 'eating': 'eat', 'eaten': 'eat', 'took': 'take', 'taking': 'take', 'taken': 'take', 'made': 'make', 'making': 'make', 'won': 'win', 'winning': 'win', 'paid': 'pay', 'paying': 'pay', 'used': 'use', 'using': 'use', 'received': 'receive', 'receiving': 'receive', 'earned': 'earn', 'earning': 'earn', 'added': 'add', 'adding': 'add', 'removed': 'remove', 'removing': 'remove', 'collected': 'collect', 'collecting': 'collect', 'picked': 'pick', 'picking': 'pick', 'donated': 'donate', 'donating': 'donate', 'traded': 'trade', 'trading': 'trade', 'shared': 'share', 'sharing': 'share'}
_序數 = {'first': 1, '1st': 1, 'second': 2, '2nd': 2, 'third': 3, '3rd': 3, 'fourth': 4, '4th': 4, 'fifth': 5, '5th': 5}
_事件名詞 = {'move': 'move', 'transfer': 'transfer', 'pour': 'pour', 'sale': 'sell', 'purchase': 'buy', 'delivery': 'deliver', 'trade': 'trade', 'exchange': 'exchange', 'swap': 'swap', 'donation': 'donate', 'gift': 'give'}

def _買法改寫(句):
    if not _開關('吸附_買法改寫') or 句.rstrip().endswith('?'):
        return 句
    錢 = '(?:\\$(\\d+)|(\\d+) dollars?)'
    句 = re.sub('^\\s*(?:(?:Today|Then|Later|Next),? )?At the [a-z]+( [a-z]+)?, ', lambda m: m.group(0).split('At ')[0], 句)
    句 = re.sub('\\balready (?=(?:had|has|have|owned|owns|own|held|holds)\\b)', '', 句)
    句 = re.sub('\\b(spent|spends|paid|pays) ' + 錢 + ' (?:on|for|to buy|to purchase) (\\d+) ([a-z]+(?: [a-z]+)?)\\b(?! each| apiece)', lambda m: f"{('bought' if m.group(1) in ('spent', 'paid') else 'buys')} {m.group(4)} {m.group(5)} for {m.group(2) or m.group(3)} dollars", 句)

    def 總改單(m):
        總, 個 = (int(m.group(4) or m.group(5)), int(m.group(2)))
        return f'{m.group(1)} {m.group(2)} {m.group(3)} for {總 // 個} dollars each' if 個 and 總 % 個 == 0 else m.group(0)
    句 = re.sub('\\b(bought|buys|buy|purchased|purchases) (\\d+) ([a-z]+(?: [a-z]+)?) for ' + 錢 + '(?! each| apiece| per| a | an )(?=\\s*(?:[.,;]|and\\b|while\\b|before\\b|$))', 總改單, 句)
    句 = re.sub('\\b([A-Z][a-z]+|[Ss]he|[Hh]e|[Tt]hey) (went|walked|drove|came|rode) to ((?:the )?[a-z]+(?: [a-z]+)?) with ' + 錢, lambda m: f'{m.group(1)} had {m.group(4) or m.group(5)} dollars and {m.group(2)} to {m.group(3)}', 句)
    return 句
_長度單位 = {'millimeter': Fraction(1, 10), 'centimeter': Fraction(1), 'decimeter': Fraction(10), 'meter': Fraction(100), 'kilometer': Fraction(100000), 'inch': Fraction(254, 100), 'foot': Fraction(3048, 100), 'yard': Fraction(9144, 100)}

def _長度改寫(q):
    if not _開關('吸附_長度改寫') or not re.search('(?i)\\blong\\b', q):
        return q
    單 = '(millimet(?:er|re)s?|centimet(?:er|re)s?|decimet(?:er|re)s?|met(?:er|re)s?|kilomet(?:er|re)s?|inch(?:es)?|feet|foot|yards?)'

    def 單名(u):
        u = u.lower().replace('metre', 'meter')
        return {'feet': 'foot', 'inches': 'inch'}.get(u, _單(u))
    m問 = re.search('(?i)how many ' + 單 + ' (?:of ([a-z]+) )?', q)
    if not m問:
        return q
    問單 = 單名(m問.group(1))

    def 換(n, u):
        v = Fraction(n) * _長度單位[單名(u)] / _長度單位[問單]
        return (str(int(v)) if v == int(v) else str(float(v)), m問.group(1).lower())
    人們 = sorted(set(re.findall('\\b([A-Z][a-z]+)\\b', q)) - {'A', 'An', 'The', 'How', 'She', 'He', 'They', 'After', 'Then', 'It', 'There'})

    def 量(n, u, 物):
        數, 字 = 換(n, u)
        return f'{數} {字} of {物}'
    q = re.sub('(?i)\\b([A-Z][a-z]+|[Ss]he|[Hh]e) (has|had) an? ([a-z]+) that is (\\d+(?:\\.\\d+)?) ' + 單 + ' long\\b', lambda m: f'{m.group(1)} {m.group(2)} {量(m.group(4), m.group(5), m.group(3).lower())}', q)
    if len(人們) == 1:
        q = re.sub('(?:^|(?<=[.!?] ))(?:A|An|The) ([a-z]+) (is|was) (\\d+(?:\\.\\d+)?) ' + 單 + ' long\\s*\\.', lambda m: f"{人們[0]} {('has' if m.group(2) == 'is' else 'had')} {量(m.group(3), m.group(4), m.group(1).lower())}.", q)
    切 = '(cuts?|snips?|snipped|saws?|sawed|breaks?|broke|chops?|chopped|trims?|trimmed|takes?|took|tears?|tore)'

    def 切字(v):
        return 'cut off' if v.lower() in ('cut', 'snipped', 'sawed', 'broke', 'chopped', 'trimmed', 'took', 'tore') else 'cuts off'
    q = re.sub('(?i)\\b' + 切 + ' off (?:a|one) piece(?: of (?:the|her|his) ([a-z]+))? (?:that is|which is|) ?(\\d+(?:\\.\\d+)?) ' + 單 + ' long\\b', lambda m: f"{切字(m.group(1))} {量(m.group(3), m.group(4), (m.group(2) or (m問.group(2) or 'it')).lower())}", q)
    q = re.sub('(?i)\\b' + 切 + ' off (\\d+(?:\\.\\d+)?) ' + 單 + ' (?:of|from) (?:the|her|his) ([a-z]+)\\b', lambda m: f'{切字(m.group(1))} {量(m.group(2), m.group(3), m.group(4).lower())}', q)
    return q
_錢幣表快 = {}

def _錢幣面值():
    if not _錢幣表快:
        import json as _json
        面, 例外 = ({}, [])
        try:
            for l in open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '英文階梯', '概念表_分', '量_錢幣.jsonl'), encoding='utf-8'):
                if l.strip():
                    d = _json.loads(l)
                    if d.get('細類') == '量·錢幣' and (d.get('槽位對應') or {}).get('面值'):
                        面[d['詞'].lower()] = Fraction(d['槽位對應']['面值'])
                    if d.get('詞') == '量·錢幣':
                        例外 = d.get('例外們') or []
        except Exception:
            pass
        _錢幣表快.update(面=面, 例外=例外)
    return (_錢幣表快['面'], _錢幣表快['例外'])

def _錢幣改寫(q):
    if not _開關('吸附_錢幣'):
        return q
    面, 例外 = _錢幣面值()
    if not 面:
        return q
    m問 = re.search('(?i)\\bhow (?:many (cents|dollars)|much money)(?: in (cents|dollars))?\\b', q)
    if not m問 or any((re.search(e, q, re.I) for e in 例外)):
        return q
    單 = (m問.group(2) or m問.group(1) or 'dollars').lower()
    倍 = 100 if 單 == 'cents' else 1
    q = re.sub('\\b([Hh])ow much money in (cents|dollars)\\b', lambda m: f'{m.group(1)}ow many {m.group(2)}', q)
    幣 = '|'.join(sorted(map(re.escape, 面), key=len, reverse=True))
    數字 = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}

    def 值(n, w):
        k = 數字.get(n.lower()) if not n.isdigit() else int(n)
        return Fraction(k) * 面[w.lower()] * 倍

    def 字(v):
        return str(int(v)) if v == int(v) else str(float(v))
    一枚 = '(\\d+|a|an|one|two|three|four|five|six|seven|eight|nine|ten) (?:more )?(' + 幣 + ')\\b'

    def 串(m):
        總 = sum((值(n, w) for n, w in re.findall(一枚, m.group(0), re.I)))
        return f'{字(總)} {單}'
    q = re.sub(一枚 + '(?:(?:,\\s*(?:and\\s+)?|\\s+and\\s+)' + 一枚 + ')+', 串, q, flags=re.I)
    q = re.sub('(\\d+|a|an|one|two|three|four|five|six|seven|eight|nine|ten) (more )?(' + 幣 + ')\\b', lambda m: f"{字(值(m.group(1), m.group(3)))} {m.group(2) or ''}{單}", q, flags=re.I)
    return q
_順位表快 = {}

def _順位表():
    if not _順位表快:
        import json as _json
        序, 向 = ({}, {})
        try:
            for l in open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '英文階梯', '概念表_分', '量_順位.jsonl'), encoding='utf-8'):
                if l.strip():
                    d = _json.loads(l)
                    槽 = d.get('槽位對應') or {}
                    if d.get('細類') == '量·順位·序詞' and 槽.get('序'):
                        序[d['詞'].lower()] = int(槽['序'])
                    elif d.get('細類') == '量·順位·前後' and 槽.get('正負'):
                        向[d['詞'].lower()] = int(槽['正負'])
        except Exception:
            pass
        _順位表快.update(序=序, 向=向)
    return (_順位表快['序'], _順位表快['向'])

def _排隊順位題(q):
    if not _開關('吸附_排隊順位'):
        return None
    序詞, 向 = _順位表()
    if not 序詞 or not 向:
        return None
    if re.search('(?i)\\b(?:from the (?:back|end|front|left|right|top|bottom)|last|total|altogether|people in (?:the )?line)\\b', q):
        return None
    序式 = '(\\d+)(?:st|nd|rd|th)|(' + '|'.join(map(re.escape, 序詞)) + ')'
    人 = '([A-Z][a-z]+)'
    位 = {}
    for m in re.finditer(人 + ' is (?:the )?(?:' + 序式 + ')(?: (?:person|one|kid|child|student|in line|place))?(?: in (?:the )?line)?\\.', q):
        位[m.group(1)] = int(m.group(2)) if m.group(2) else 序詞[m.group(3).lower()]
    if len(位) != 1:
        return None
    向式 = '|'.join(sorted(map(re.escape, 向), key=len, reverse=True))
    連 = re.findall(人 + ' is (\\d+) (?:places|spots|positions|people|persons) (' + 向式 + ') ' + 人 + '\\b', q)
    for _ in range(len(連)):
        for 甲, n, 片, 乙 in 連:
            if 乙 in 位 and 甲 not in 位:
                位[甲] = 位[乙] + 向[片.lower()] * int(n)
    m問 = re.search('(?:What is ' + 人 + "'s (?:place|position|spot)|What (?:place|position|spot) is " + 人 + ')(?: in (?:the )?line)?\\?\\s*$', q)
    if not m問:
        return None
    誰 = m問.group(1) or m問.group(2)
    if 誰 not in 位 or 位[誰] < 1:
        return None
    步 = '；'.join((f"{甲} ＝ {乙} {('＋' if 向[片.lower()] > 0 else '－')} {n}" for 甲, n, 片, 乙 in 連))
    return (位[誰], f'順位（隊伍位置，前面＝減、後面＝加）：{步} → {誰} 第 {位[誰]}')
_借帳中 = [False]
_數式 = '\\$?(\\d+(?:\\.\\d+)?)(?: dollars?)?'

def _借帳算(新題):
    if _借帳中[0]:
        return None
    _借帳中[0] = True
    try:
        r = 解(新題)
    except Exception:
        r = None
    finally:
        _借帳中[0] = False
    v = r.get('值') if isinstance(r, dict) else None
    return Fraction(str(v)) if v is not None else None

def _分句(q):
    return [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s]

def _倒推起始(q):
    if not _開關('吸附_倒推起始') or _借帳中[0]:
        return None
    句 = _分句(q)
    if len(句) < 3:
        return None
    m問 = re.match('^How (much money|many ([a-z]+)) did ([A-Z][a-z]+) (?:originally |initially )?(have|start with|begin with|start out with)(?: (?:originally|initially|at first|at the (?:beginning|start)|in the beginning|to begin with|to start with))?\\?$', 句[-1])
    if not m問 or not re.search('originally|initially|at first|beginning|start|begin', 句[-1]):
        return None
    名 = m問.group(3)
    錢 = m問.group(1) == 'much money'
    物詞 = 'dollars' if 錢 else m問.group(2)
    m末 = re.match('^(In the end, |Finally, |After that, |Then |After (?:both|all|these|those|the|that|this|his|her) [a-z ]+?,? )?(?:' + 名 + '|He|She|he|she) (had|has|was left with|is left with|ended up with|still had|still has|now has|then had) ' + (_數式 if 錢 else '(\\d+(?:\\.\\d+)?) ' + re.escape(物詞)) + '( left| remaining| in the end| now)?\\.$', 句[-2])
    if not m末:
        return None
    if not (m末.group(1) or m末.group(4) or m末.group(2) not in ('had', 'has')):
        return None
    目標 = Fraction(m末.group(3))
    前文 = ' '.join(句[:-2])
    if re.search('\\b(?:' + 名 + '|He|She) (?:has|had|have|starts? with|started with|began with) ' + ('\\$?\\d' if 錢 else '\\d+ ' + re.escape(物詞)), 前文):
        return None
    問句 = f'How much money does {名} have?' if 錢 else f'How many {物詞} does {名} have?'

    def 期末(T):
        return _借帳算(f'{名} has {T} {物詞}. {前文} {問句}')
    T1, T2 = (1000000, 2000000)
    r1, r2 = (期末(T1), 期末(T2))
    if r1 is None or r2 is None or r2 == r1:
        return None
    斜 = (r2 - r1) / (T2 - T1)
    T = T1 + (目標 - r1) / 斜
    if T <= 0 or 斜 <= 0:
        return None
    T字 = str(T.numerator) if T.denominator == 1 else str(float(T))
    if 期末(T字) != 目標:
        return None
    return (T, f'倒推起始：{名} 起始＝T，照帳讀到期末＝{斜}×T＋{r1 - 斜 * T1}；期末 {目標} → T＝{T}（代回驗算期末＝{目標}）')

def _全賣收入(q):
    if not _開關('吸附_全賣收入') or _借帳中[0]:
        return None
    句 = _分句(q)
    m問 = re.match('^How much money (?:will|would|does|did|can|could) (the [a-z]+|[A-Z][a-z]+|it|he|she|they) (?:receive|earn|make|get|collect|take in)(?: in total)? if (?:it|he|she|they|the [a-z]+|[A-Z][a-z]+) sells? all (?:of )?(?:the|its|his|her|their) ([a-z]+)\\?$', 句[-1])
    if not m問:
        return None
    主, 物 = (m問.group(1), _單(m問.group(2)))
    if 主.lower() in ('it', 'he', 'she', 'they'):
        m主 = re.match('^(?:A|An|The) ([a-z]+)\\b|^([A-Z][a-z]+)\\b', 句[0])
        if not m主:
            return None
        主 = f'the {m主.group(1)}' if m主.group(1) else m主.group(2)
    價句 = [(i, m) for i, s in enumerate(句[:-1]) for m in [re.match('^(?:Each ([a-z]+) (?:is sold for|sells for|is sold at|costs|is priced at)|The ([a-z]+) (?:are sold for|sell for|are priced at|cost) |The price of (?:each|one|a) ([a-z]+) is )\\s*' + _數式 + '(?: each| apiece)?\\.$', s)] if m]
    if len(價句) != 1:
        return None
    i, m = 價句[0]
    if not _同物(_單(next((g for g in m.groups()[:3] if g))), 物):
        return None
    單價 = Fraction(m.group(4))
    前文 = re.sub(' every (?:morning|afternoon|evening|night|day|week|month)\\b', '', ' '.join(句[:i] + 句[i + 1:-1]))
    n = _借帳算(前文 + f' How many {m問.group(2)} does {主} have?')
    if n is None or n <= 0:
        return None
    return (n * 單價, f'全賣收入：{主} 的 {物} {n}（照帳）× 單價 {單價}＝{n * 單價}')

def _百分比改價(q):
    if not _開關('吸附_百分比改價'):
        return None
    句 = _分句(q)
    m價 = [m for s in 句[:-1] for m in [re.search('^(?:A|An|The) ([a-z ]+?) (?:originally |normally |usually |regularly )?(?:costs|cost|is priced at|was priced at|sells for|is sold for|has a price of|is) ' + _數式 + '\\.$', s)] if m]
    本文 = ' '.join(句[:-1])
    百式 = '(\\d+(?:\\.\\d+)?) ?(?:percent|%)'
    m改 = sorted([(m.start(), -1, Fraction(m.group(1) or m.group(2) or m.group(3))) for m in re.finditer(百式 + ' (?:discount|off)\\b|\\bdiscount of ' + 百式 + '|\\b(?:reduced|decreased|lowered|cut|discounted|marked down|reduces|decreases|lowers|cuts|discounts|marks down)(?: the price)?(?: of the [a-z ]+)? by ' + 百式, 本文)] + [(m.start(), 1, Fraction(m.group(1))) for m in re.finditer('\\b(?:raised|increased|marked up|raises|increases|marks up)(?: the price)?(?: of the [a-z ]+)? by ' + 百式, 本文)])
    if len(m價) != 1 or not m改 or len(re.findall('\\d+(?:\\.\\d+)?', q)) != 1 + len(m改):
        return None
    物 = m價[0].group(1)
    m問 = re.match('^(?:How much does (?:the|a|an) ' + re.escape(物) + ' cost (?:after the (?:discount|increase)|now|on sale|with the discount|after the price change)|What is the (?:sale|new|discounted|final|reduced) price(?: of the ' + re.escape(物) + ')?|How much does (?:the|a|an) ' + re.escape(物) + ' cost in the end|How much (?:will|does|did|would) [A-Z][a-z]+ pay for (?:the|a|an) ' + re.escape(物) + '(?: after the discount)?)\\?$', 句[-1])
    if not m問:
        return None
    原 = 新 = Fraction(m價[0].group(2))
    步 = []
    for _, 號, 百 in m改:
        新 = 新 * (1 + 號 * 百 / 100)
        步.append(f"{('－' if 號 < 0 else '＋')} {百}% → {新}")
    return (新, f'百分比改價：{物} 原價 {原}，' + '，'.join(步))

def _分裝取整(q):
    if not _開關('吸附_分裝取整') or _借帳中[0]:
        return None
    句 = _分句(q)
    m問 = re.match('^How many (full )?([a-z]+) (?:can|will|could|does|do|did|would) (?:the [a-z]+|[A-Z][a-z]+|it|he|she|they) (fill|pack|need|use)\\?$|^How many (full )?([a-z]+) (?:are|were|will be|can be|could be) (needed|filled|packed)\\?$', 句[-1])
    if not m問:
        return None
    容 = _單(m問.group(2) or m問.group(5))
    要 = (m問.group(3) or m問.group(6)) in ('need', 'use', 'needed')
    裝 = [(i, m) for i, s in enumerate(句[:-1]) for m in [re.search('\\b(?:packed|put|placed|packaged|sorted|split|divided|packs|puts|places) (?:them |it )?into ([a-z]+) (?:containing|holding|that hold|that each hold|that can hold|with|of) (\\d+) ([a-z]+)(?: each)?\\.$', s)] if m]
    if len(裝) != 1 or not _同物(_單(裝[0][1].group(1)), 容):
        return None
    i裝, m裝 = 裝[0]
    物, K = (_單(m裝.group(3)), Fraction(m裝.group(2)))
    份, 前 = (Fraction(1), 句[:i裝])
    子 = [(j, m) for j, s in enumerate(前) for m in [re.match('^(?:Of (?:all )?(?:the|these|those) ([a-z]+)(?: [a-z]+)?, )?(\\d+(?:\\.\\d+)?) ?(?:percent|%)(?: of (?:all )?the ([a-z]+)(?: [a-z]+)?)? (?:are|were|is|was) ([a-z]+)\\.$', s)] if m]
    if len(子) > 1:
        return None
    if 子:
        j, m子 = 子[0]
        if not _同物(_單(m子.group(1) or m子.group(3) or ''), 物):
            return None
        f = Fraction(m子.group(2)) / 100
        if re.match('^The (?:remaining|rest of the|other|good|non-[a-z]+) ', 句[i裝]) or re.match('^The rest\\b', 句[i裝]):
            份 = 1 - f
        elif re.match('^The ' + re.escape(m子.group(4)) + ' ', 句[i裝]):
            份 = f
        else:
            return None
        前 = 前[:j] + 前[j + 1:]
    m主 = re.match('^(?:A|An|The) ([a-z]+)\\b|^([A-Z][a-z]+)\\b', 句[0])
    if not m主 or not 前:
        return None
    主 = f'the {m主.group(1)}' if m主.group(1) else m主.group(2)
    n = _借帳算(' '.join(前) + f' How many {m裝.group(3)} does {主} have?')
    if n is None or n <= 0:
        return None
    件 = n * 份
    if 件.denominator != 1:
        return None
    import math
    答 = math.ceil(件 / K) if 要 else math.floor(件 / K)
    return (Fraction(答), f"分裝取整：{物} {n}（照帳）× {份}＝{件}；每 {容} {K} 個 → {('進位' if 要 else '捨去')} {答}")

def _買賣利潤(q):
    if not _開關('吸附_買賣利潤'):
        return None
    句 = _分句(q)
    if not re.match('^How much (?:profit|money in profit) (?:did|does|will|would) (?:the [a-z]+|[A-Z][a-z]+|it|he|she|they) (?:make|earn|get)(?: in total| altogether)?\\?$|^What (?:is|was) the (?:total )?profit\\?$', 句[-1]):
        return None
    本文 = ' '.join(句[:-1])
    筆 = list(re.finditer('\\b(bought|buys|buy|purchased|purchases|sold|sells|sell) (\\d+|the remaining|the rest of the|the rest of its|the other)(?: ([a-z]+))? (?:for|at) \\$?(\\d+(?:\\.\\d+)?)(?: dollars?)? (?:each|apiece|per [a-z]+)', 本文))
    if not 筆 or len(re.findall('\\d+(?:\\.\\d+)?', 本文)) != sum((2 if m.group(2).isdigit() else 1 for m in 筆)):
        return None
    進 = 出 = 進數 = 出數 = Fraction(0)
    步 = []
    for m in 筆:
        買 = m.group(1).startswith(('b', 'p'))
        n = Fraction(m.group(2)) if m.group(2).isdigit() else 進數 - 出數 if not 買 else None
        if n is None or n < 0:
            return None
        價 = Fraction(m.group(4))
        if 買:
            進, 進數 = (進 + n * 價, 進數 + n)
        else:
            出, 出數 = (出 + n * 價, 出數 + n)
        步.append(f"{('買' if 買 else '賣')} {n}×{價}")
    if not 進 or not 出 or 出數 > 進數:
        return None
    return (出 - 進, f"買賣利潤：{'、'.join(步)}；收入 {出} − 成本 {進}＝{出 - 進}")
_倍數字 = {'twice': 2, 'double': 2, 'thrice': 3, 'half': Fraction(1, 2), 'two times': 2, 'three times': 3, 'four times': 4, 'five times': 5, 'six times': 6}

def _比例分配(q):
    if not _開關('吸附_比例分配'):
        return None
    句 = _分句(q)
    m總 = re.search('\\b(?:distributes|distributed|divides|divided|splits|split|shares|shared|gives out|gave out) (\\d+) ([a-z]+) (?:among|between|to) (?:the |his |her |their )?(?:(two|three|four|five|\\d+) )?([A-Za-z]+)\\b', q)
    if not m總 or re.search('\\b(?:equally|evenly)\\b', q):
        return None
    T, 物 = (Fraction(m總.group(1)), _單(m總.group(2)))
    方 = '((?:Class|Team|Group|Box|Store|Shop|Farm) [A-Z0-9]|[A-Z][a-z]+)'
    式 = {}
    for s in 句[:-1]:
        m = re.match('^' + 方 + ' (?:receives|received|gets|got|has|had) (twice|double|thrice|half|(?:\\d+|two|three|four|five|six) times) as many (?:' + re.escape(m總.group(2)) + '|of them)? ?as ' + 方 + '(?: does| did)?\\.$', s)
        if m:
            倍 = _倍數字.get(m.group(2)) or (Fraction(m.group(2).split()[0]) if m.group(2).split()[0].isdigit() else None)
            if 倍 is None:
                return None
            式[m.group(1)] = (m.group(3), Fraction(倍), Fraction(0))
            continue
        m = re.match('^' + 方 + ' (?:receives|received|gets|got|has|had) (\\d+) (more|fewer|less) (?:' + re.escape(m總.group(2)) + ' )?than ' + 方 + '(?: does| did)?\\.$', s)
        if m:
            式[m.group(1)] = (m.group(4), Fraction(1), Fraction(m.group(2)) * (1 if m.group(3) == 'more' else -1))
    if not 式:
        return None
    基們 = {b for b, _, _ in 式.values()} - set(式)
    if len(基們) != 1:
        return None
    基 = 基們.pop()

    def 展(p, 深=0):
        if p == 基:
            return (Fraction(1), Fraction(0))
        if p not in 式 or 深 > 5:
            return None
        b, k, c = 式[p]
        r = 展(b, 深 + 1)
        return None if r is None else (k * r[0], k * r[1] + c)
    方們 = [基] + list(式)
    展們 = {p: 展(p) for p in 方們}
    if any((v is None for v in 展們.values())):
        return None
    幾方 = m總.group(3)
    if 幾方 and ({'two': 2, 'three': 3, 'four': 4, 'five': 5}.get(幾方) or int(幾方)) != len(方們):
        return None
    m問 = re.match('^How many ' + re.escape(m總.group(2)) + ' (?:does|did|will) ' + 方 + ' (?:receive|get|have)\\?$', 句[-1])
    if not m問 or m問.group(1) not in 展們:
        return None
    k和, c和 = (sum((v[0] for v in 展們.values())), sum((v[1] for v in 展們.values())))
    x = (T - c和) / k和
    k, c = 展們[m問.group(1)]
    答 = k * x + c
    if x <= 0 or 答.denominator != 1 or any((v[0] * x + v[1] < 0 for v in 展們.values())):
        return None
    return (答, f"比例分配：{'＋'.join((f'{v[0]}×{基}' + (f'＋{v[1]}' if v[1] else '') for v in 展們.values()))}＝{T} → {基}＝{x}；{m問.group(1)}＝{答}")

def _淨速率(q):
    if not _開關('吸附_淨速率'):
        return None
    句 = _分句(q)
    m問 = re.match('^How (?:many|long)(?: (minutes|hours|seconds))? (?:will|does|would) it take (?:for )?(?:the [a-z]+ )?(?:to )?(?:become |be |get )?(full|empty|fill(?: up)?|empty out|drain)\\??$', 句[-1].rstrip('?') + '?')
    if not m問:
        return None
    本文 = ' '.join(句[:-1])
    量 = '(\\d+(?:\\.\\d+)?) ([a-z]+)'
    m容 = re.search('\\b(?:has a capacity of|can hold|holds up to|has a maximum capacity of) ' + 量, 本文)
    m起 = re.search('\\b(?:initially |already |currently )?(?:contains|has|holds|is filled with) ' + 量 + '(?: of [a-z]+)?(?! capacity)', 本文[m容.end():] if m容 else 本文)
    m進 = re.search('\\b(?:flows? in(?:to [a-z ]+?)?|fills?|pours? in(?:to [a-z ]+?)?|is filled|enters?(?: [a-z ]+?)?) at (?:a rate of )?' + 量 + ' (?:per|a|an|each) (minute|hour|second)', 本文)
    m出 = re.search('\\b(?:flows? out|drains?|leaks?(?: out)?|empties|is drained|exits?) at (?:a rate of )?' + 量 + ' (?:per|a|an|each) (minute|hour|second)', 本文)
    if not m容 or not m起 or (not (m進 or m出)):
        return None
    if len(re.findall('\\d+(?:\\.\\d+)?', 本文)) != 2 + bool(m進) + bool(m出):
        return None
    單們 = {m容.group(2), m起.group(2)} | ({m進.group(2)} if m進 else set()) | ({m出.group(2)} if m出 else set())
    時單 = {m.group(3) for m in (m進, m出) if m}
    if len({_單(u) for u in 單們}) != 1 or len(時單) != 1 or (m問.group(1) and _單(m問.group(1)) != 時單.pop()):
        return None
    容, 起 = (Fraction(m容.group(1)), Fraction(m起.group(1)))
    淨 = (Fraction(m進.group(1)) if m進 else 0) - (Fraction(m出.group(1)) if m出 else 0)
    要滿 = m問.group(2).startswith(('full', 'fill'))
    差, 速 = (容 - 起, 淨) if 要滿 else (起, -淨)
    if 速 <= 0 or 差 < 0 or 起 > 容:
        return None
    return (差 / 速, f"淨速率：{('滿' if 要滿 else '空')}還差 {差}，淨速率 {速}／單位時間 → {差 / 速}")

def _敘事連接改寫(句):
    if not _開關('吸附_敘事連接改寫') or 句.rstrip().endswith('?'):
        return 句
    句 = re.sub('^\\s*As the (?:first|second|third|fourth|fifth|last|final|next) (?:change|step|event|action|thing), ', '', 句)
    句 = re.sub('^\\s*(?:Second|Third|Fourth|Fifth|Finally|Lastly|Last),? ', 'Then, ', 句)
    句 = re.sub('^(\\s*(?:(?:Later|Then|Next|Afterwards|After that),? )?)([A-Z][a-z]+) (?:met|joined|visited|found) (?:[A-Z][a-z]+|her friends?|his friends?) at (the [a-z]+(?: [a-z]+)?)\\s*\\.\\s*$', '\\1\\2 went to \\3.', 句)
    句 = re.sub('\\b(takes|took|carries|carried|moves|moved) (all (?:of )?the [a-z]+(?: [a-z]+)?) away\\b', '\\1 \\2', 句)
    句 = re.sub('\\b(\\d+(?:\\.\\d+)? [a-z]+(?: of [a-z]+)?) (are|is|were|was) (?:drained|emptied|let out|siphoned|pumped out|poured out|poured off)(?: away| out| off)?\\b', '\\1 \\2 removed', 句)
    句 = re.sub('\\ball (?:of )?the ([a-z]+(?: [a-z]+)?) (?:still|left|remaining) (?:in|on|inside) the ([a-z]+(?: [a-z]+)?)\\b', 'all the \\1 from the \\2', 句)
    句 = re.sub('\\b(pours|poured|empties|emptied|tips|tipped) (all the [a-z]+(?: [a-z]+)? from the [a-z]+(?: [a-z]+)?) into (?:a|an|the) (?:empty )?([a-z]+)\\b', lambda m: f"{('moved' if m.group(1).endswith('ed') else 'moves')} {m.group(2)} into the {m.group(3)}", 句)
    句 = re.sub('^\\s*[A-Z][a-z]+ (?:kept|keeps|left|leaves) (?:his|her|their|the) ([a-z]+(?: [a-z]+)?) (on|in|under|inside) (the [a-z]+(?: [a-z]+)?)\\s*\\.\\s*$', 'The \\1 was \\2 \\3.', 句)
    句 = re.sub('\\b(placed|places|put|puts) ((?:his|her|their|the|a) [a-z]+(?: [a-z]+)?) inside\\b', '\\1 \\2 into', 句)
    句 = re.sub('\\b(?:carried|carries) ((?:the|his|her|their) [a-z]+(?: [a-z]+)?) (into|onto)\\b', 'put \\1 \\2', 句)
    句 = re.sub('^\\s*([A-Z][a-z]+) (?:started|began|was) (?:out )?(at|in) ((?:the )?[a-z]+(?: [a-z]+)?)\\s*\\.\\s*$', '\\1 was \\2 \\3.', 句)
    句 = re.sub(',? (?:while|and|but) (?:[A-Z][a-z]+|she|he|they) keeps? all (?:of )?(?:his|her|their|its)(?: [a-z]+)?(?= *[.;!]|$)', '', 句)
    if re.match('^\\s*(?:[A-Z][a-z]+|She|He|They) keeps? all (?:of )?(?:his|her|their|its)(?: [a-z]+)?\\s*[.!]?\\s*$', 句):
        return ''

    def 前事(m):
        原 = _原形(m.group(1))
        三單 = 原 + ('es' if re.search('(?:s|sh|ch|x|o)$', 原) else 's')
        return f', and then {三單} '
    句 = re.sub(' before ([a-z]+ing) (?=(?:\\d|the |a |an |her |his |their ))', 前事, 句)
    return 句

def _問句時點正規(問句):
    if not _開關('吸附_問句時點正規') or not 問句.rstrip().endswith('?'):
        return 問句
    m = re.match('(?i)^\\s*((?:after|before|once|as soon as|by the time)\\b[^,?]+),\\s*(how many\\b.*?)\\s*\\?\\s*$', 問句)
    if m:
        問句 = m.group(2)[0].upper() + m.group(2)[1:] + ' ' + m.group(1)[0].lower() + m.group(1)[1:] + '?'
    問句 = re.sub('(?i)\\b(?:once|as soon as|by the time|when (?:she|he|they|it|[A-Z][a-z]+) (?:was|were|is|are) (?:done|finished))\\b', 'after', 問句)
    問句 = re.sub('(?i)\\b(?:right|just|immediately) (after|before)\\b', '\\1', 問句)
    問句 = re.sub('(?i)\\b(?:right now|at the moment|at present|currently)(?=\\s*\\?)', 'now', 問句)
    問句 = re.sub('(?i),? after the [a-z]+ (?:is|was|has been) (?:filled|full|emptied|packed|loaded)(?=\\s*\\?)', '', 問句)
    問句 = re.sub('(?i)\\bafter after\\b', 'after', 問句)
    return 問句
_時段名 = ('morning', 'afternoon', 'evening', 'night')
_問句事件時點樣式 = '(?i),?\\s*\\b(?:immediately |right |just )?(?:(?:after|at the end of|by the end of) the (?:' + '|'.join(_時段名) + ')\\b(?: (?:use|session|shift|sales?|work))?|(?:after|before) (?:the (?:' + '|'.join(_事件名詞) + ')\\b|(?:the |her |his |their )?(?:first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last) (?:change|event|step|transaction|time|trade|action|thing)s?|(?:(?:she|he|they|it|[A-Z][a-z]+) )?(?:had )?(?:[a-z]+?(?:ing|ed)|lost|bought|gave|given|got|gotten|sold|spent|found|ate|eaten|took|taken|made|won|paid|handed)\\b[^?]*))(?=\\s*\\?)'

def _原形(w):
    w = w.lower()
    if w in _動詞原形:
        return _動詞原形[w]
    try:
        import sys as _sys
        _夾 = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '語形')
        if _夾 not in _sys.path:
            _sys.path.insert(0, _夾)
        import 還原 as _還原
        候 = [x[1] for x in _還原._候選(w) if x[0] == 'v']
        if 候:
            return 候[-1] if w in 候 else 候[0]
    except Exception:
        pass
    for 尾 in ('ing', 'ed', 'es', 's'):
        if w.endswith(尾) and len(w) > len(尾) + 2:
            return w[:-len(尾)]
    return w

def _問句指的事件時點(問句, 事, 問主):

    def 有關(關):
        if 關['概念'] in ('擁有', '裝', '比', '部分', '種類定義', '每份', '單價', '部分問'):
            return False
        return 問主 is None or 問主 in [v for kk, v in 關['槽'].items() if kk in ('主', '給者', '收者', '終點', '起點')]
    變動們 = [i for i, 關 in enumerate(事) if 有關(關)]

    def 一段的時點(段):
        m = re.match('(?i)(after|before) (?:the |her |his |their )?(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last) (?:change|event|step|transaction|time|trade|action|thing)s?\\b', 段)
        if m:
            if not 變動們:
                return None
            n = len(變動們) if m.group(2).lower() == 'last' else _序數[m.group(2).lower()]
            if n > len(變動們):
                return '序數超出'
            i = 變動們[n - 1]
            return i + 1 if m.group(1).lower() == 'after' else i
        m = re.match('(?i)(after|before) the (' + '|'.join(_事件名詞) + ')\\b', 段)
        if m:
            句動 = {}
            for x in 事:
                if x.get('動'):
                    句動.setdefault(x.get('來源'), x['動'])
            候 = [i for i in 變動們 if _原形(str(事[i].get('動') or 句動.get(事[i].get('來源')) or '')) == _事件名詞[m.group(2).lower()]]
            if not 候 or len({事[i].get('來源') for i in 候}) != 1:
                return None
            return 候[-1] + 1 if m.group(1).lower() == 'after' else 候[0]
        m = re.match('(?i)(after|before) (?:(?:she|he|they|it|[A-Z][a-z]+) )?(?:had )?([a-z]+?(?:ing|ed)|lost|bought|gave|given|got|gotten|sold|spent|found|ate|eaten|took|taken|made|won|paid)\\b(?:[^0-9]*?(\\d+))?', 段)
        if not m:
            return None
        動 = _原形(m.group(2))
        數 = Fraction(m.group(3)) if m.group(3) else None
        if 數 is not None:
            候 = [i for i in 變動們 if 事[i]['槽'].get('量') == 數]
            if len(候) > 1:
                候 = [i for i in 候 if _原形(str(事[i].get('動') or '')) == 動]
        else:
            候 = [i for i in 變動們 if _原形(str(事[i].get('動') or '')) == 動]
        if len(候) != 1:
            return None
        return 候[0] + 1 if m.group(1).lower() == 'after' else 候[0]
    m = re.search('(?i)\\b(?:after|at the end of|by the end of) the (' + '|'.join(_時段名) + ')\\b(?: (?:use|session|shift|sales?|work))?', 問句)
    if m:
        return ('時段', m.group(1).lower())
    段們 = [x.strip() for x in re.split('(?i)(?=\\b(?:after|before)\\b)', 問句.rstrip('?')) if re.match('(?i)(?:after|before)\\b', x.strip())]
    段們 = [re.sub('(?i)[,\\s]*\\b(?:but|and)\\s*$', '', x) for x in 段們]
    時點們 = {一段的時點(x) for x in 段們}
    if '序數超出' in 時點們:
        return '序數超出'
    if not 段們 or None in 時點們 or len(時點們) != 1:
        return None
    return 時點們.pop()

def _一般速率改寫(s):
    if not _開關('吸附_速率乘時長'):
        return s
    s = re.sub('(?i)\\b([a-z]+s) (\\d+) ([a-z]+) (?:per|each|every|a) (second|minute|hour|day|week)\\b for (\\d+) \\4s?\\b', lambda m: f'{m.group(1)} {int(m.group(2)) * int(m.group(5))} {m.group(3)}', s)
    if re.fullmatch('(?i)\\s*(?:it|he|she|they|the [a-z ]+?|[A-Z][a-z]+)\\s+(?:then\\s+)?(?:pauses|stops|rests|waits|breaks)\\b[^0-9]*?\\b(?:for \\d+ [a-z]+)?[^0-9]*\\.\\s*', s):
        return ''
    return s

def _速率乘時長改寫(句):
    if not _開關('吸附_速率乘時長'):
        return 句
    率 = 'at (?:a (?:constant |steady )?rate of )?(?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) (?:per|every|each|an?) (?P<t>[a-z]+) for (?P<m>\\d+(?:\\.\\d+)?) (?P<t2>[a-z]+)'

    def 量(m):
        if _單(m['t']) != _單(m['t2']):
            return None
        v = Fraction(m['n']) * Fraction(m['m'])
        return str(int(v)) if v == int(v) else str(v)
    m = re.match('(?i)^(?P<物>[A-Za-z]+) (?P<be>was|were|is|are) (?P<v>added|poured|pumped|removed|drained)(?P<向> (?:into|to|from|out of) the [a-z ]+?)? ' + 率 + '(?P<尾>\\s*[.!]?)$', 句)
    if m and (n := 量(m)):
        進 = m['v'].lower() in ('added', 'poured', 'pumped')
        容 = re.sub('(?i)^\\s*(?:into|to|from|out of)\\s+', '', m['向'] or '')
        向 = (' to ' if 進 else ' from ') + 容 if 容 else ''
        return f"{n} {m['u']} of {m['物'].lower()} are {('added' if 進 else 'removed')}{向}{m['尾'] or '.'}"
    m = re.match('(?i)^(?P<物>[A-Za-z]+) (?P<v>flows?|pours?|drips?|runs?|leaks?|drains?) (?P<向>into|out of|from) (?P<C>the [a-z ]+?) ' + 率 + '(?P<尾>\\s*[.!]?)$', 句)
    if m and (n := 量(m)):
        進 = m['向'].lower() == 'into'
        return f"{n} {m['u']} of {m['物'].lower()} are {('added to' if 進 else 'removed from')} {m['C']}{m['尾'] or '.'}"
    進動 = ('fills', 'fill', 'pumps', 'pump', 'adds', 'add', 'pours', 'pour')
    m = re.match('(?i)^(?P<頭>(?:then,? )?(?:a|an|the) [a-z ]+? )(?P<v>fills|drains|empties|pumps|adds|removes|pours) (?P<C>the [a-z ]+?) ' + 率 + '(?P<尾>\\s*[.!]?)$', 句)
    if m and (n := 量(m)):
        進 = m['v'].lower() in 進動
        return f"{('Then ' if m['頭'].lower().startswith('then') else '')}{n} {m['u']} are {('added to' if 進 else 'removed from')} {m['C']}{m['尾'] or '.'}"
    m = re.match('(?i)^(?P<頭>(?:then,? )?(?:a|an|the) [a-z ]+? )(?P<v>fills|drains|empties|pumps|adds|removes|pours) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) (?:per|every|each|an?) (?P<t>[a-z]+) (?:(?P<向>into|to|from|out of) (?P<C>the [a-z ]+?) )?for (?P<m>\\d+(?:\\.\\d+)?) (?P<t2>[a-z]+)(?P<尾>\\s*[.!]?)$', 句)
    if m and (n := 量(m)) and m['C']:
        進 = m['v'].lower() in 進動
        return f"{('Then ' if m['頭'].lower().startswith('then') else '')}{n} {m['u']} are {('added to' if 進 else 'removed from')} {m['C']}{m['尾'] or '.'}"
    return 句

def _問聯集但交集沒交代(題文):
    if not _開關('吸附_交集未知拒'):
        return None
    句們 = [x for x in re.split('(?<=[.?!])\\s+', 題文.strip()) if x.strip()]
    if len(句們) < 2:
        return None
    問句, 題身 = (句們[-1], ' '.join(句們[:-1]))
    if not re.search('(?i)^how many\\b', 問句) or not re.search('(?i)\\bat least one\\b|\\bor both\\b|\\beither\\b|\\bor the\\b.*\\bor both\\b', 問句):
        return None
    群動詞 = '(?:like|likes|liked|play|plays|played|chose|choose|chooses|enjoy|enjoys|enjoyed|take|takes|took|have|has|had|own|owns|speak|speaks|read|reads|joined|join|joins)'
    群數 = re.findall('(?i)\\b(\\d+)\\s+(?:of (?:the|them)\\s+)?(?:[a-z]+\\s+)?' + 群動詞 + '\\b', 題身)
    if len(群數) < 2:
        return None
    for 句 in 句們[:-1]:
        if re.search('(?i)\\bboth\\b|\\balso\\b|\\bneither\\b|\\bnone of\\b|\\bno (?:student|one|child|person|kid|member)s?\\b|\\bonly one\\b|\\bexactly one\\b', 句) and re.search('(?i)\\b' + 群動詞 + '\\b', 句):
            return None
    return f'問聯集（{問句[:60]}），題身有 {len(群數)} 群各自的人數，但兩者都有的人數、不重疊或包含都沒交代'
_群動詞 = '(?:like|likes|liked|play|plays|played|chose|choose|chooses|enjoy|enjoys|enjoyed|take|takes|took|have|has|had|own|owns|speak|speaks|read|reads|joined|join|joins|voted for|vote for|votes for|signed up for|sign up for|signs up for|picked|pick|picks|prefer|prefers|preferred)'

def _集合事實題(題文):
    if not _開關('吸附_集合容斥'):
        return None
    句們 = [x for x in re.split('(?<=[.?!])\\s+', 題文.strip()) if x.strip()]
    if len(句們) < 2:
        return None
    問句, 題身 = (句們[-1], ' '.join(句們[:-1]))
    動 = _群動詞
    群名 = '(?:students?|kids?|children|child|people|persons?|members?|pupils?|friends?|campers?|players?|workers?|guests?|boys?|girls?|teachers?|adults?|voters?|ones?)'
    群 = '(?:of (?:the|them) )?(?:' + 群名 + ' )?'

    def 正(y):
        y = re.sub('(?i)^(?:the|a|an|for|to|in)\\s+', '', y.strip().lower())
        y = re.sub('(?i)\\s+(?:as well|too|also)$', '', y)
        return _單(y.strip(' ,.'))
    事 = {'單': {}, '交': None, '聯': None, '全': None, '包': None, '其餘': None}
    子句們 = [c.strip() for c in re.split('(?i)[.;]\\s*|,\\s*(?:and|but)\\s+(?=\\d|the rest|no\\b)|\\s+and\\s+(?=\\d)|,\\s+(?=\\d)', 題身) if c.strip()]
    for c in 子句們:
        if re.fullmatch('(?i)(?:in|at|on) (?:a|an|the|our|her|his|their) [a-z]+(?: [a-z]+)?', c):
            continue
        c = re.sub('(?i)^(?:in|at|on) (?:a|an|the) [a-z]+(?: of (\\d+) [a-z]+)?,\\s*', lambda m: f'__全{m.group(1)}__ ' if m.group(1) else '', c)
        全m = re.match('__全(\\d+)__ (.*)$', c)
        if 全m:
            事['全'] = int(全m.group(1))
            c = 全m.group(2)
        m = re.match('(?i)^of the (\\d+) ' + 群名 + '(?: in (?:a|an|the) [a-z]+)?,?\\s*(.*)$', c)
        if m:
            事['全'] = int(m.group(1))
            c = m.group(2)
            if not c:
                continue
        if re.match('(?i)^(?:a|an|the) [a-z]+ (?:has|had|have) (\\d+) ' + 群名 + '$', c):
            事['全'] = int(re.search('\\d+', c).group())
            continue
        if re.match('(?i)^there (?:are|were) (\\d+) ' + 群名 + '(?: in (?:a|an|the) [a-z]+)?$', c):
            事['全'] = int(re.search('\\d+', c).group())
            continue
        c = re.sub('(?i)^there (?:are|were) (\\d+) (' + 群名 + ') (?:who|that) ', '\\1 \\2 ', c)
        m = re.match('(?i)^(?:every|each|all(?: the)?) ' + 群名 + ' (?:who|that) ' + 動 + ' (.+?) (?:also|too) ' + 動 + ' (.+)$', c)
        if m:
            事['包'] = (正(m.group(1)), 正(m.group(2)))
            continue
        m = re.match('(?i)^(?:no|none of the|not a single) ' + 群名 + '? ?' + 動 + ' both (.+?) and (.+)$', c)
        if m:
            事['交'] = 0
            continue
        m = re.match('(?i)^(\\d+) ' + 群 + 動 + ' both (.+?) and (.+)$', c)
        if m:
            事['交'] = int(m.group(1))
            continue
        m = re.match('(?i)^(\\d+) ' + 群 + 動 + ' (?:at least one|either|(.+?) or (.+?) or both)', c)
        if m:
            事['聯'] = int(m.group(1))
            continue
        m = re.match('(?i)^(?:and )?the rest(?: of (?:them|the ' + 群名 + '))? ' + 動 + ' (.+)$', c)
        if m:
            事['其餘'] = 正(m.group(1))
            continue
        m = re.match('(?i)^(\\d+) ' + 群 + 動 + ' ([a-z][a-z ]*?)$', c)
        if m and (not re.search('\\d', m.group(2))) and (not re.search('(?i)\\b(?:each|every|per|dollars?|times|more|fewer|than)\\b', m.group(2))):
            事['單'][正(m.group(2))] = int(m.group(1))
            continue
        return None
    if not 事['單'] and 事['其餘'] is None:
        return None
    if 事['其餘'] is not None:
        if 事['全'] is None or len(事['單']) != 1:
            return None
        事['單'][事['其餘']] = 事['全'] - next(iter(事['單'].values()))
        if 事['交'] is None:
            事['交'] = 0
    名們 = list(事['單'])
    if 事['包'] and all((x in 事['單'] for x in 事['包'])):
        事['交'] = 事['單'][事['包'][0]]
    if 事['交'] is None and 事['聯'] is not None and (len(名們) == 2):
        事['交'] = 事['單'][名們[0]] + 事['單'][名們[1]] - 事['聯']
        if 事['交'] < 0 or 事['交'] > min(事['單'].values()):
            return None
    問 = 問句.lower()
    if not re.match('(?i)^how many\\b', 問):
        return None
    兩 = len(名們) == 2
    交, 聯 = (事['交'], 事['聯'])
    if 兩 and 交 is not None and (聯 is None):
        聯 = 事['單'][名們[0]] + 事['單'][名們[1]] - 交
    說 = '〔集合事實〕' + '、'.join((f'{k} {v}' for k, v in 事['單'].items())) + (f'；兩者都有 {交}' if 交 is not None else '') + (f"；全體 {事['全']}" if 事['全'] is not None else '')
    if re.search('\\bneither\\b|\\bnone of these\\b|\\bnot .*\\bnor\\b', 問):
        if not 兩 or 聯 is None or 事['全'] is None:
            return None
        return (事['全'] - 聯, 說 + f" → 都不＝{事['全']}−{聯}", True)
    if re.search('\\bat least one\\b|\\bor both\\b|\\beither\\b|\\bor\\b', 問):
        if not 兩 or 聯 is None:
            return None
        return (聯, 說 + f" → 至少一種＝{事['單'][名們[0]]}＋{事['單'][名們[1]]}−{(交 if 交 is not None else 0)}＝{聯}", True)
    if re.search('\\bboth\\b', 問):
        if 交 is None:
            return None
        return (交, 說 + f' → 兩者都有＝{交}', 事['聯'] is not None and 事['交'] is not None)
    m = re.search('(?i)' + 動 + " ([a-z][a-z ]*?) but (?:do not|does not|don't|doesn't|not) (?:" + 動 + ' )?([a-z][a-z ]*?)\\s*\\?$', 問) or re.search('(?i)\\bonly ([a-z][a-z ]*?)\\s*\\?$', 問)
    if m:
        a = 正(m.group(1))
        if a not in 事['單'] or 交 is None:
            return None
        return (事['單'][a] - 交, 說 + f" → 只有 {a}＝{事['單'][a]}−{交}", True)
    m = re.search('(?i)' + 動 + ' ([a-z][a-z ]*?)\\s*\\?$', 問)
    if m and 正(m.group(1)) in 事['單']:
        return (事['單'][正(m.group(1))], 說 + f" → {正(m.group(1))}＝{事['單'][正(m.group(1))]}", False)
    return None

def _單(w):
    w = w.lower()
    if ' ' in w:
        a, b = w.rsplit(' ', 1)
        return a + ' ' + _單(b)
    if w.endswith('ies') and w[:-1] in (_節點們().get('吸附·ie名詞') or {}).get('名單', ()):
        return w[:-1]
    if w.endswith('y') and w[:-1] + 'ie' in (_節點們().get('吸附·ie名詞') or {}).get('名單', ()):
        return w[:-1] + 'ie'
    for 尾, 換 in (('ies', 'y'), ('lves', 'lf'), ('ches', 'ch'), ('shes', 'sh'), ('sses', 'ss'), ('xes', 'x'), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 1 and (not w.endswith('ss')):
            return w[:-len(尾)] + 換
    return w

def _是(項, n):
    return any((n in _上位鏈(c) for c in 項.get('概', ())))

def _原子(s):
    典 = _詞典()
    toks = re.findall('\\d+/\\d+|\\d+(?:\\.\\d+)?%|\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?|[A-Za-z]+(?:\'s)?|[A-Za-z]+(?:-[A-Za-z]+)+|[,.?!;:\'\\"/%-]', s)
    out, i = ([], 0)
    while i < len(toks):
        t = toks[i]
        if re.fullmatch('\\d+/\\d+|\\d+(?:\\.\\d+)?%', t):
            out.append({'型': '倍', '字': t, '值': None})
            i += 1
            continue
        if re.fullmatch('[:\'\\"/%-]|[A-Za-z]+(?:-[A-Za-z]+)+', t):
            out.append({'型': '詞', '字': t})
            i += 1
            continue
        if re.fullmatch('\\$?\\d+(?:\\.\\d+)?', t):
            out.append({'型': '數', '字': t, '值': Fraction(t.lstrip('$')), '錢': t.startswith('$')})
            i += 1
            continue
        if t in ',.?!;':
            out.append({'型': '標', '字': t})
            i += 1
            continue
        low = [x.lower() for x in toks[i:i + 5]]
        if low[:2] in (['how', 'many'], ['how', 'much']):
            out.append({'型': '數', '字': 'how ' + low[1], '值': None})
            i += 2
            continue
        hit = None
        for L in range(min(5, len(toks) - i), 0, -1):
            k = tuple(low[:L])
            if k in 典:
                hit = (L, 典[k])
                break
        if t.lower() in _快['數'] and (not (hit and hit[0] > 1)):
            out.append({'型': '數', '字': t, '值': Fraction(_快['數'][t.lower()])})
            i += 1
            continue
        if t.lower() in _快['倍']:
            out.append({'型': '倍', '字': t, '值': Fraction(str(_快['倍'][t.lower()]))})
            i += 1
            continue
        if t.lower() == 'times' and out and (out[-1]['型'] == '數'):
            out[-1] = {'型': '倍', '字': out[-1]['字'] + ' times', '值': out[-1]['值']}
            i += 1
            continue
        if re.fullmatch('[A-Z]', t) and out and (out[-1]['型'] == '概') and ('吸附·容器' in out[-1]['概']):
            out.append({'型': '名', '字': t, '所有': False})
            i += 1
            continue
        if hit and hit[0] == 1 and t.lower().endswith('ing') and out and (out[-1]['型'] == '數') and (i + 1 < len(toks)) and (toks[i + 1].lower() not in 典):
            out.append({'型': '詞', '字': t})
            i += 1
            continue
        動概 = {'吸附·流動', '吸附·持有', '吸附·存在', '吸附·包含', '吸附·屬於'}
        if hit and hit[0] == 1 and out and (out[-1]['型'] == '數') and all((set(_上位鏈(n)) & 動概 for n in hit[1])) and (not (len(out) >= 2 and out[-2].get('字', '').lower() in ('those', 'these', 'the', 'all'))) and (not (len(out) == 1 and i + 1 < len(toks) and toks[i + 1][:1].isdigit())):
            out.append({'型': '詞', '字': t})
            i += 1
            continue
        if hit and hit[0] == 1 and out and (out[-1].get('字', '').lower() in ('each', 'every')) and all((set(_上位鏈(n)) & 動概 for n in hit[1])) and any((y['型'] == '詞' and _單(y['字'].lower()) == _單(t.lower()) for y in out)):
            out.append({'型': '詞', '字': t})
            i += 1
            continue
        if hit:
            L, 概 = hit
            out.append({'型': '概', '字': ' '.join(toks[i:i + L]), '概': list(概)})
            i += L
            continue
        if t.lower() in _BE:
            out.append({'型': 'be', '字': t})
        elif t.lower() in _助:
            out.append({'型': '助', '字': t})
        elif t.lower() in ('there', 'than', 'as', 'of', 'for', 'at', 'by', 'many', 'much', 'what', 'who', 'not', 'any', 'all', 'those', 'them', 'some') or t.lower() in (_節點們().get('吸附·旁位') or {}).get('名單', ()):
            out.append({'型': '功', '字': t})
        elif t[0].isupper() and (not (i == 0 and t.lower() in 典)):
            out.append({'型': '名', '字': t[:-2] if t.endswith("'s") else t, '所有': t.endswith("'s")})
        else:
            out.append({'型': '詞', '字': t})
        i += 1
    for k in range(len(out) - 1, 0, -1):
        倍 = _值('吸附·量詞', '值').get(out[k].get('字', '').lower()) if out[k]['型'] in ('詞', '概') else None
        if 倍 and out[k - 1]['型'] == '數' and (out[k - 1].get('值') is not None):
            out[k - 1] = dict(out[k - 1], 值=out[k - 1]['值'] * Fraction(倍), 字=f"{out[k - 1]['字']} {out[k]['字']}")
            del out[k]
    return out

class _讀:

    def __init__(s):
        s.過程, s.未讀, s.關係, s.集合 = ([], [], [], {})
        s.指代未定 = None
        s.倒敘 = None
        s.焦點 = None
        s.末物主 = None
        s.本句主 = None
        s.容主 = {}
        s.面們 = {}
        s.未知數 = None
        s.物未指 = None
        s.計量單位物 = {}
        s.物的計量單位 = {}
        s.異質 = None
        s.句文 = ''
        s.句 = 0
        s.末人, s.末集合, s.t, s.容們 = (None, None, 0, [])
        s.人們 = set()
        s.缺主幹 = False
        s.讀不出的句號 = []
        s.末主 = None
        s.份類 = set()

    def 記(s, 誰, 成, 理由):
        s.過程.append(f'{誰} → {成}｜{理由}')

    def 名詞片語(s, xs):
        out, i = ([], 0)
        while i < len(xs):
            x = xs[i]
            if x['型'] in ('概', '詞') and x['字'][:1].isupper() and (i + 1 < len(xs)) and re.fullmatch('[A-Z]', xs[i + 1].get('字', '')) and (x['型'] == '詞' or _是(x, '吸附·常用集體') or _可所屬(x['字'])) and (not _是(x, '吸附·限定')):
                名 = {'型': '名', '字': f"{x['字']} {xs[i + 1]['字']}", '所有': xs[i + 1].get('所有', False)}
                s.記(名['字'], '人名（多字代號）', 'L1 名詞＋單一大寫字母＝代號人名')
                xs = xs[:i] + [名] + xs[i + 2:]
                x = 名
            if x['型'] == '名' and x.get('所有'):
                j = i + 1
                while j < len(xs) and (xs[j]['型'] == '詞' or (xs[j]['型'] == '概' and _是(xs[j], '吸附·容器'))):
                    j += 1
                k2 = i + 1
                while k2 < len(xs) and (xs[k2]['型'] == '詞' or _名概(xs[k2])):
                    k2 += 1
                if k2 > i + 1 and (not (xs[k2 - 1]['型'] == '概' and _是(xs[k2 - 1], '吸附·容器'))) and (k2 < len(xs)) and (xs[k2]['型'] == 'be'):
                    字們 = [y['字'] for y in xs[i + 1:k2]]
                    主人 = x['字'].lower()
                    頭概 = _詞典().get((字們[-1].lower(),), [])
                    片 = {'型': 'NP', '字': ' '.join(字們), '頭': _單(字們[-1]), '類': '錢' if '吸附·錢' in 頭概 or 字們[-1].lower() == 'money' else '物', '限': x['字'] + "'s", '主人': 主人}
                    s.記(f"{x['字']}'s ＋ " + ' ＋ '.join(字們), f"名詞片語（{片['字']}，屬 {主人}）→ 主詞＝{主人}", "L1 人名's＋名詞（後接 be）＝那個人的所有物")
                    out.append(片)
                    i = k2
                    continue
                if j > i + 1 and xs[j - 1]['型'] == '概' and _是(xs[j - 1], '吸附·容器'):
                    字們 = [y['字'] for y in xs[i + 1:j]]
                    主人 = x['字'].lower()
                    s.人們.add(主人)
                    片 = {'型': 'NP', '字': ' '.join(字們), '頭': _單(字們[-1]), '類': '容器', '限': x['字'] + "'s", '主人': 主人}
                    s.記(f"{x['字']}'s ＋ " + ' ＋ '.join(字們), f"名詞片語〔容器〕（{片['字']}，屬 {主人}）", "L1 人名's＋容器＝容器（位置），所屬記在容器上")
                    out.append(片)
                    i = j
                    continue
            if x['型'] in ('概', '詞') and (x['型'] == '詞' or _是(x, '吸附·限定') or _名概(x)):
                j, 字們 = (i, [])
                名後 = i + 1 < len(xs) and (xs[i + 1]['型'] == '詞' or _名概(xs[i + 1]))
                if x['型'] == '概' and _是(x, '吸附·限定') and (not _是(x, '吸附·代')) and (i + 2 < len(xs)) and (xs[i + 1]['型'] == '概') and (len(xs[i + 1]['字'].split()) == 1) and (not 名後) and (xs[i + 2]['型'] in ('be', '助') or (xs[i + 2]['型'] == '概' and any((_是(xs[i + 2], n) for n in ('吸附·持有', '吸附·流動', '吸附·存在')))) or ((xs[i + 2]['型'] == '標' or (xs[i + 2]['型'] == '概' and xs[i + 2]['字'].lower() == 'and') or (xs[i + 2]['型'] == '概' and (_是(xs[i + 2], '吸附·時間詞') or xs[i + 2]['字'].lower() == 'now') and (i + 3 < len(xs)) and (xs[i + 3]['型'] == '標'))) and i > 0 and (xs[i - 1]['型'] == '概') and any((_是(xs[i - 1], n) for n in ('吸附·終點', '吸附·起點', '吸附·所在'))))):
                    s.記(f"{x['字']} ＋ {xs[i + 1]['字']}", f"名詞片語〔物〕（{xs[i + 1]['字']}）", '外層空位：限定詞後、動詞前＝名詞（A store has…）')
                    out.append({'型': 'NP', '字': xs[i + 1]['字'], '頭': _單(xs[i + 1]['字']), '類': '物', '限': x['字']})
                    i += 2
                    continue
                if x['型'] == '概' and _是(x, '吸附·限定') and (not _是(x, '吸附·代') or 名後):
                    j += 1
                while j < len(xs) and (xs[j]['型'] == '詞' or _名概(xs[j])):
                    字們.append(xs[j]['字'])
                    j += 1
                if 字們:
                    if j < len(xs) and xs[j]['型'] == '名' and re.fullmatch('[A-Z]', xs[j]['字']):
                        字們.append(xs[j]['字'])
                        j += 1
                    頭 = 字們[-1] if not re.fullmatch('[A-Z]', 字們[-1]) else 字們[-2]
                    頭概 = _詞典().get((頭.lower(),), [])
                    型 = '容器' if '吸附·容器' in 頭概 else '集體' if '吸附·常用集體' in 頭概 else '錢' if '吸附·錢' in 頭概 else '地點' if '吸附·日常位置' in 頭概 else '物'
                    片 = {'型': 'NP', '字': ' '.join(字們), '頭': _單(頭), '類': 型, '限': x['字'] if j - len(字們) > i else ''}
                    s.記(' ＋ '.join(([x['字']] if 片['限'] else []) + 字們), f"名詞片語〔{型}〕（{片['字']}）", 'L1 限定＋名詞')
                    out.append(片)
                    i = j
                    continue
            out.append(x)
            i += 1
        out2, i = ([], 0)
        for k, x in enumerate(out[:-1]):
            if (x['型'] in ('功', '概') or (x['型'] == '名' and _開關('吸附_人數未知拒'))) and x.get('字', '').lower() in ('some', 'several', 'many') and (out[k + 1]['型'] == 'NP') and (not (k > 0 and out[k - 1].get('字', '').lower() in ('as', 'how', 'so', 'too'))) and (out[k + 1]['類'] == '集體' or _可所屬(out[k + 1]['頭'])) and (out[k + 1]['字'].lower() != out[k + 1]['頭']):
                s.未知數 = f"{x['字']} {out[k + 1]['字']}：人數沒說"
                s.記(f"{x['字']} {out[k + 1]['字']}", '〔未知數〕一群人、人數沒說', 'L1 some＋複數人')
        while i < len(out):
            x = out[i]
            if x['型'] == '數':
                k = i + 1
                較 = None
                while k < len(out) and out[k]['型'] == '概' and (_是(out[k], '吸附·描述') or _是(out[k], '吸附·較多') or _是(out[k], '吸附·較少')) and (k + 1 < len(out)) and (out[k + 1]['型'] == 'NP'):
                    if _是(out[k], '吸附·較多') or _是(out[k], '吸附·較少'):
                        較 = '多' if _是(out[k], '吸附·較多') else '少'
                    s.記(out[k]['字'], '〔描述詞〕吸到量（不改值；後面有 than 才當比較）', 'L1 數＋描述＋名詞')
                    k += 1
                if k + 1 < len(out) and out[k]['型'] == '功' and (out[k]['字'].lower() == 'of') and (out[k + 1]['型'] == '功'):
                    k += 2
                elif k < len(out) and out[k]['型'] == '功' and (out[k]['字'].lower() == 'of') and (k + 1 < len(out)) and (out[k + 1]['型'] == 'NP'):
                    k += 1
                if k < len(out) and out[k]['型'] == 'NP':
                    np = out[k]
                    物 = 'dollar' if np['類'] == '錢' or x.get('錢') else _單(np['字'])
                    計量單位 = 物 if 物 in (_節點們().get('吸附·計量單位') or {}).get('名單', ()) else None
                    if 計量單位 and k + 2 < len(out) and (out[k + 1]['型'] == '功') and (out[k + 1]['字'].lower() == 'of') and (out[k + 2]['型'] == 'NP') and (out[k + 2]['類'] in ('物', '容器')):
                        物 = _單(out[k + 2]['字'])
                        s.計量單位物.setdefault(計量單位, set()).add(物)
                        s.物的計量單位.setdefault(物, set()).add(計量單位)
                        s.記(f"{x['字']} {np['字']} of {out[k + 2]['字']}", f"量（{x['值']}，{物}，單位 {計量單位}）", 'L1 數＋計量單位＋of＋名詞：物是名詞，單位記在量上')
                        np = dict(np, 類='物')
                        out = out[:k + 1] + out[k + 3:]
                    elif k + 2 < len(out) and out[k + 1]['型'] == '功' and (out[k + 1]['字'].lower() == 'of') and (out[k + 2]['型'] == 'NP') and (out[k + 2]['類'] in ('物', '錢')) and ('吸附·容量詞' in _詞典().get((np['頭'],), []) or np['類'] in ('容器', '錢') or x.get('錢')):
                        s.記(f"{np['字']} of {out[k + 2]['字']}", f"〔容量詞〕{物}（內容 {_單(out[k + 2]['字'])}）", 'L1 數＋容量詞＋of＋名詞：數的是容量詞')
                        np = dict(np, 類=np['類'] if np['類'] in ('容器', '錢') else '物')
                        out = out[:k + 1] + out[k + 3:]
                    後概 = out[k + 1] if k + 1 < len(out) else None
                    做事 = 後概 is not None and 後概['型'] == '概' and (_是(後概, '吸附·每') or any((_是(後概, n) for n in ('吸附·流動', '吸附·持有')))) and (i == 0) and (np['類'] == '物') and (not x.get('錢')) and (x['值'] is not None)
                    if 做事 and 後概 is not None and _是(後概, '吸附·每'):
                        np = dict(np, 類='集體')
                        s.記(f"{x['字']} {np['字']} each", '名詞片語〔集體〕', '外層空位：句首 N＋名詞＋each＋動詞＝做事的一群')
                    舊 = next((ID for ID, d in reversed(list(s.集合.items())) if d['基數'] == x['值'] and (not d['成員'])), None) if out2 and out2[-1].get('字', '').lower() in ('the', 'those', 'these') else None
                    if np['類'] == '集體' and 舊:
                        s.記(f"the {x['字']} {np['字']}", f'→ {舊}', '指回：the＋N＋集體＝最近基數 N 的集合')
                        out2.append({'型': '集合', 'ID': 舊, '字': f"{x['字']} {np['字']}"})
                    elif np['類'] == '集體' and x['值'] is not None:
                        q = {'型': '集合', 'ID': s.新集合([], x['值'], np['頭']), '字': f"{x['字']} {np['字']}"}
                        s.記(f"{x['字']} ＋ {np['字']}", f"集合〔常用集體〕（{np['頭']}，基數 {x['值']}，成員未定）", 'L1 數＋〔常用集體〕')
                        out2.append(q)
                    else:
                        q = {'型': '量', '值': x['值'], '物': 物, '字': f"{x['字']} {np['字']}", '較': 較, '容器': np['類'] == '容器'}
                        s.記(f"{x['字']} ＋ {np['字']}", f"量（{('?' if x['值'] is None else x['值'])}，{物}）", 'L1 數＋名詞')
                        out2.append(q)
                    i = k + 1
                    continue
                if x.get('錢'):
                    out2.append({'型': '量', '值': x['值'], '物': 'dollar', '字': x['字']})
                    i += 1
                    continue
            if x['型'] == '功' and x['字'].lower() == 'all':
                j = i + 1
                if j < len(out) and out[j]['型'] == '功' and (out[j]['字'].lower() == 'of'):
                    j += 1
                if j < len(out) and (out[j]['型'] == 'NP' and out[j]['類'] in ('物', '錢') or (out[j]['型'] == '功' and out[j]['字'].lower() in ('them', 'those')) or (out[j]['型'] == '概' and out[j]['字'].lower() in ('them', 'it'))):
                    物 = _單(out[j]['字']) if out[j]['型'] == 'NP' else None
                    out2.append({'型': '量', '值': '全部', '物': 物, '字': ' '.join((o['字'] for o in out[i:j + 1]))})
                    s.記(' '.join((o['字'] for o in out[i:j + 1])), f"量（全部，{物 or '前面那批'}）", 'L1 〔全部〕：all＋代名詞／名詞＝主詞那筆的全部')
                    i = j + 1
                    continue
            if x['型'] in ('功', '概') and x['字'].lower() in ('them', 'it') and (i + 1 < len(out)) and (out[i + 1]['型'] == '功') and (out[i + 1]['字'].lower() == 'all'):
                out2.append({'型': '量', '值': '全部', '物': None, '字': x['字'] + ' all'})
                s.記(x['字'] + ' all', '量（全部，前面那批）', 'L1 〔全部〕：them all')
                i += 2
                continue
            if x['型'] == 'NP' and x['限'].lower() in ('a', 'an') and (x['類'] in ('物', '容器')) and out2 and (out2[-1]['型'] == '概') and _是(out2[-1], '吸附·持有') and (i + 1 >= len(out) or out[i + 1]['型'] == '標'):
                out2.append({'型': '量', '值': Fraction(1), '物': _單(x['字']), '字': f"{x['限']} {x['字']}", '較': None, '容器': x['類'] == '容器'})
                s.記(f"{x['限']} {x['字']}", f"量（1，{_單(x['字'])}）", 'L1 持有＋a／an＋名詞（句尾）＝1 個')
                i += 1
                continue
            out2.append(x)
            i += 1
        return out2

    def 新集合(s, 成員, 基數, 頭=None):
        i = f'S{len(s.集合) + 1}'
        s.集合[i] = {'成員': 成員, '基數': 基數 if 基數 is not None else len(成員), '頭': 頭, '句': s.句}
        s.末集合 = i
        return i

    def 持者(s, x):
        if x['型'] == '名':
            s.末人 = x['字'].lower()
            s.人們.add(s.末人)
            return x['字'].lower()
        if x['型'] == '集合':
            return x['ID']
        if x['型'] == 'NP':
            if x.get('主人') and x['類'] != '容器':
                s.人們.add(x['主人'])
                return x['主人']
            if x['類'] == '容器':
                k = x['字'].lower()
                同 = [c for c in s.容們 if c != k and c.split('（')[0].endswith(' ' + x['頭']) or (c != k and c.split('（')[0] == x['頭'] and ('（' in c))]
                核 = [c for c in s.容們 if c != k and c.split('（')[0] == k and ('（' in c)]
                if k not in s.容們 and len(核) == 1:
                    s.記(x['字'], f'→ {核[0]}', '指回：核心名＋形容詞唯一（地點只區分）')
                    k = 核[0]
                elif k == x['頭'] and len(同) == 1:
                    s.記(x['字'], f'→ {同[0]}', '指回：同頭名詞唯一')
                    k = 同[0]
                if k not in s.容們:
                    s.容們.append(k)
                主人 = x.get('主人') or (s.對應(x['限'].lower(), '所有格') if x['限'].lower() in ('his', 'her', 'their') else None)
                if 主人 and '吸附·隨身' in _詞典().get((x['頭'].lower(),), []):
                    s.記(x['字'], f'〔隨身〕→ {主人}', '人身上的容器只是位置修飾，持有＝那個人')
                    s.人們.add(主人)
                    return 主人
                if 主人 and k not in s.容主:
                    s.容主[k] = 主人
                    s.記(x['字'], f'〔所屬〕容器 {k} 屬 {主人}', '所有格＋容器')
                return k
            if x['類'] == '集體' or x['頭'] in ('two', 'pair'):
                同頭 = [ID for ID, d in s.集合.items() if d.get('頭') and _單(str(d['頭'])) == _單(x['頭'])]
                if len(同頭) == 1:
                    s.記(x['字'], f'→ {同頭[0]}', '指回：集體名詞＝同頭名詞的集合')
                    return 同頭[0]
                if s.末集合:
                    s.記(x['字'], f'→ {s.末集合}', '指回：集體名詞＝最近集合')
                    return s.末集合
            if x['限'].lower() in ('his', 'her', 'their'):
                主人 = s.對應(x['限'].lower(), '所有格')
                return f"{主人}的{x['頭']}" if 主人 else x['字'].lower()
            return x['字'].lower()
        if x['型'] == '概' and _是(x, '吸附·代'):
            w = x['字'].lower()
            return s.對應(w, '受格' if w in ('him', 'her', 'them') else '主格')
        return None

    def 對應(s, w, 格):
        if w in ('they', 'them', 'their', 'everyone', 'everybody'):
            if not s.末集合:
                return None
            候, 見 = ([], set())
            低 = s.句文.lower()
            m代 = re.search('\\b' + w + '\\b', 低)
            代位 = m代.start() if m代 else len(低)

            def 句後(d):
                if d.get('句', -1) < s.句:
                    return False
                位們 = [低.find(m) for m in d['成員'] if 低.find(m) >= 0] or ([低.find(str(d['頭']))] if d.get('頭') and 低.find(str(d['頭'])) >= 0 else [])
                return not 位們 or min(位們) > 代位
            for ID, d in s.集合.items():
                k = frozenset(d['成員']) if d['成員'] else ID
                if d.get('頭') in s.集合 or k in 見 or (句後(d) and any((d2.get('句', -1) < s.句 for d2 in s.集合.values()))):
                    continue
                見.add(k)
                候.append(ID)
            if w in ('everyone', 'everybody'):
                候 = 候 + ['全體']
            類 = '組'
        elif w in ('he', 'him', 'his', 'she', 'her'):
            if not s.人們:
                return None
            性 = 'f' if w in ('she', 'her') else 'm'
            候 = sorted((p for p in s.人們 if _性別(p) in (性, None))) or sorted(s.人們)
            類 = '人'
        elif w == 'it':
            候 = [s.末物主] if s.末物主 else []
            類 = '物'
        else:
            return None
        if not 候:
            return None
        框 = ''
        if 格 == '受格' and s.本句主 in 候 and (類 == '人'):
            候 = [p for p in 候 if p != s.本句主] or [p for p in sorted(s.人們) if p != s.本句主]
            框 = f'；角色框：受格不指本句主詞 {s.本句主}'
            if not 候:
                return None
        if 格 == '主格' and 類 == '人' and (len(候) > 1):
            低 = s.句文.lower()
            m代 = re.search('\\b' + w + '\\b', 低)
            後文 = 低[m代.end():] if m代 else ''
            餘 = [p for p in 候 if not re.search('\\b' + re.escape(str(p)) + '\\b', 後文)]
            if 餘 and len(餘) < len(候):
                框 = f"；角色框：同句後面的 {'、'.join((p for p in 候 if p not in 餘))} 不是主詞"
                候 = 餘
        if len(候) == 1:
            if 框:
                s.記(w, f'〔對應〕→ {候[0]}', f'唯一人選（{類}）{框}')
                return 候[0]
            填 = s.末集合 if 類 == '組' else 候[0]
            s.記(w, f'〔對應〕→ {填}', f'唯一人選（{類}）')
            return 填
        中性 = (_節點們().get('吸附·中性名') or {}).get('名單', ())
        持有者 = {r['槽'].get('主') for r in s.關係 if r.get('概念') == '擁有'}
        兩解 = s.焦點 in 候 and s.焦點 not in 持有者 and any((p != s.焦點 and p in 持有者 for p in 候))
        if 格 in ('主格', '所有格') and 類 == '人' and (s.焦點 in 候) and (not any((p in 中性 for p in 候))) and (not 兩解):
            s.記(w, f'〔對應〕→ {s.焦點}', '目前焦點（最近的人主詞）')
            return s.焦點
        s.記(w, '〔指代未定〕', f"人選 {len(候)} 個：{'、'.join(map(str, 候))}")
        s.缺主幹 = True
        if 格 == '主格':
            s.指代未定 = f"{w} 可指 {'、'.join(map(str, 候))}"
        return None

    @staticmethod
    def 角色類(m):
        if m.get('型') == '名':
            return '行動者'
        if m.get('型') != 'NP':
            return None
        if m['類'] == '容器':
            return '容器'
        if m['類'] == '地點':
            return '位置'
        if m['類'] == '集體' or _可所屬(m['頭']):
            return '行動者'
        return '物'

    def 並列(s, xs):
        out, i = ([], 0)
        同 = lambda a, b: _讀.角色類(a) == _讀.角色類(b) and _讀.角色類(a) not in (None, '物')
        while i < len(xs):
            x = xs[i]
            if x['型'] in ('名', 'NP') and (not (x['型'] == 'NP' and x['類'] in ('物', '錢'))):
                句首 = all((y['型'] in ('功', '標') or (y['型'] == '概' and _是(y, '吸附·限定')) for y in xs[:i]))
                for j0 in range(i + 1, min(i + 2, len(xs) - 1)) if 句首 else ():
                    if xs[j0]['型'] == '概' and xs[j0]['字'].lower() == 'and' and (xs[j0 + 1]['型'] in ('名', 'NP')) and (_讀.角色類(xs[j0 + 1]) != _讀.角色類(x)) and any((y.get('字', '').lower() in ('each', 'together', 'altogether', 'both') for y in xs)):
                        s.記(f"{x['字']} and {xs[j0 + 1]['字']}", '〔和〕異質（不綁）', f'{_讀.角色類(x)}≠{_讀.角色類(xs[j0 + 1])}：述語角色不是每個都合格')
                        s.缺主幹 = True
                        s.異質 = f"{x['字']} and {xs[j0 + 1]['字']}：{_讀.角色類(x)}≠{_讀.角色類(xs[j0 + 1])}"
                        break
                    if not (xs[j0]['型'] in ('名', 'NP', '標') or (xs[j0]['型'] == '概' and xs[j0]['字'].lower() == 'and')):
                        break
                成, j = ([x], i + 1)
                while j + 1 < len(xs) and (xs[j]['型'] == '標' and xs[j]['字'] == ',' or (xs[j]['型'] == '概' and xs[j]['字'].lower() == 'and')) and 同(xs[j + 1], x):
                    if xs[j]['字'] == ',' and j + 2 < len(xs) and 同(xs[j + 1], x) and (not (xs[j + 2]['型'] in ('標', '概') and xs[j + 2]['字'].lower() in (',', 'and'))) and (len(成) == 1) and (x['型'] == '名'):
                        break
                    成.append(xs[j + 1])
                    j += 2
                    if j + 2 < len(xs) and xs[j]['型'] == '標' and (xs[j]['字'] == ',') and (xs[j + 1]['型'] == '概') and (xs[j + 1]['字'].lower() == 'and') and 同(xs[j + 2], x):
                        成.append(xs[j + 2])
                        j += 3
                        break
                    if j < len(xs) and xs[j]['型'] == '概' and (xs[j]['字'].lower() == 'and') and (j + 1 < len(xs)) and 同(xs[j + 1], x):
                        成.append(xs[j + 1])
                        j += 2
                        break
                if len(成) >= 2:
                    鍵們 = [s.持者(m) for m in 成]
                    ID = s.新集合(鍵們, None)
                    s.記(' and '.join((m['字'] for m in 成)), f"綁名詞and（{'，'.join(鍵們)}）→ {ID}", 'L2 名詞 and 名詞＝集合')
                    out.append({'型': '集合', 'ID': ID, '字': ' and '.join((m['字'] for m in 成))})
                    i = j
                    continue
            out.append(x)
            i += 1
        return out

    def 子句(s, xs, 句號):
        s.本句主 = None
        修, 主幹 = ([], [])
        未實現 = False
        合計 = 每 = False
        單價 = None
        for k, x in enumerate(xs):
            if x['型'] == '量' and x['物'] == 'dollar' and (k + 1 < len(xs)) and (xs[k + 1]['型'] == '概') and _是(xs[k + 1], '吸附·每'):
                單價 = x['值']
                xs = xs[:k + 1] + [dict(xs[k + 1], 型='價每')] + xs[k + 2:]
                s.記(f"{x['字']} ＋ {xs[k + 1]['字']}", f"單價（{x['值']}）", 'L1 錢＋〔每〕＝每份價')
        for x in xs:
            if x['型'] == '價每':
                continue
            if x['型'] == '概' and _是(x, '吸附·時間詞'):
                修.append(('時間', x['字']))
                if _是(x, '吸附·時段'):
                    修.append(('時段', x['字'].lower().split()[-1], x['字'].lower()))
                if _是(x, '吸附·起始時'):
                    修.append(('起始時', x['字']))
                if _是(x, '吸附·倒敘'):
                    修.append(('倒敘', x['字']))
                    s.倒敘 = x['字']
                s.記(x['字'], '〔起始時〕' if _是(x, '吸附·起始時') else '〔倒敘〕' if _是(x, '吸附·倒敘') else '〔時間詞〕', 'L4 剝掉、記先後')
            elif x['型'] == '助' and x['字'].lower() == 'will' and (not any((y.get('值', 0) is None for y in xs if y['型'] == '數'))):
                未實現 = '未來'
                修.append(('未實現', 'will'))
                s.記('will', '〔未實現·未來〕吸到關係', 'L4 未來：關係照建、不動現在的帳')
                主幹.append(x)
            elif x['型'] == '概' and _是(x, '吸附·未來時'):
                修.append(('未來時', x['字']))
                s.記(x['字'], '〔未來時〕吸到關係', 'L4 時間詞：問句有它＝問未來那個時點')
            elif x['型'] == '概' and _是(x, '吸附·未實現'):
                未實現 = True
                修.append(('未實現', x['字']))
                s.記(x['字'], '〔未實現〕吸到關係', 'L4 意圖／差點：關係照建、不動帳')
            elif x['型'] == '概' and _是(x, '吸附·合計') and (not x['字'].lower() == 'a total of'):
                合計 = True
                修.append(('合計', x['字']))
                s.記(x['字'], '〔合計〕吸到關係', 'L4 描述詞改義')
            elif x['型'] == '概' and x['字'].lower() in ('a total of',):
                合計 = True
            elif x['型'] == '概' and (_是(x, '吸附·每') or x['字'].lower() in ('individually', 'separately')):
                每 = True
                修.append(('每', x['字']))
                s.記(x['字'], '〔每〕吸到集合', 'L4 each＝展開')
            elif x['型'] == '概' and _是(x, '吸附·描述') and (not any((_是(x, n) for n in ('吸附·所在', '吸附·終點', '吸附·較多')))):
                修.append(('描述', x['字']))
            elif x['型'] == '功' and x['字'].lower() in ('between',):
                合計 = True
            else:
                主幹.append(x)
        if 主幹 and 主幹[0]['型'] == '詞' and (主幹[0]['字'].lower() == 'between'):
            主幹 = 主幹[1:]
            合計 = True
            s.記('between ＿ and ＿', '外層〔兩端〕→ 集合合計', '外層空位：between 的 and＝填兩端')
        關0 = {'概念': None, '槽': {}, '修飾': 修, '未實現': 未實現, '@': None, '來源': 句號, '合計': 合計, '每': 每, '剩數': [], '剩詞': []}
        字們 = [x.get('字', '').lower() for x in 主幹]
        bi = next((k for k, x in enumerate(主幹) if x['型'] == 'be'), None)
        尾 = [x for x in 主幹[bi + 1:] if not (x['型'] == '功' and x['字'].lower() == 'not') and x['型'] != '標'] if bi is not None else []
        Y = 尾[0] if len(尾) == 1 and (尾[0]['型'] in ('NP', '詞') or (尾[0]['型'] == '概' and 尾[0]['字'].lower().endswith(('en', 'ed')) and (尾[0]['字'].lower() != 'left'))) else None
        前 = [x for x in 主幹[:bi] if x.get('字', '').lower() != 'the'] if bi is not None else []
        if Y is not None and Y['型'] == '概' and any((_是(Y, n) for n in ('吸附·流動', '吸附·得', '吸附·失'))) and (len(前) == 1) and (前[0]['型'] == '量') and (前[0]['值'] is not None):
            方向 = '得' if _是(Y, '吸附·得') or Y['字'].lower() in ('added', 'put', 'poured', 'placed', 'pumped') else '失' if _是(Y, '吸附·失') or Y['字'].lower() in ('removed', 'taken', 'drained', 'used', 'spent', 'eaten', 'sold') else None
            if 方向 is None or not _開關('吸附_被動無主事件'):
                return s.未讀行(xs, '被動事件（are removed／were sold）不是屬性')
            s.記(f"{前[0]['字']} {Y['字']}", f"{方向}（主 ?＝帳上唯一持有 {前[0]['物']} 的，量 {前[0]['值']}）", 'L3 被動事件沒寫主詞／來源：誰的帳在解的時候找唯一持有者')
            return dict(關0, 概念=方向, 槽={'主': None, '物': 前[0]['物'], '量': 前[0]['值']}, 被動無主=True)
        if Y is not None and Y['型'] in ('詞', 'NP') and Y['字'].lower().endswith('ed') and (len(前) == 1) and (前[0]['型'] == '量') and (前[0].get('物') in (_節點們().get('吸附·計量單位') or {}).get('名單', ())):
            return s.未讀行(xs, '量（125 grams）＋被動生詞（were spilled）＝沒註冊的事件，不是屬性')
        if Y is not None and (not any((x['型'] == '概' and (_是(x, '吸附·所在') or _是(x, '吸附·終點')) for x in 主幹))):
            屬 = _單(Y['字'].lower())
            if len(前) == 3 and 前[0]['型'] == '數' and (前[0]['值'] is not None) and (前[1]['型'] == '概') and (前[1]['字'].lower() == 'out of') and (前[2]['型'] == '量'):
                s.記(f"{前[0]['字']} out of {前[2]['字']} are {Y['字']}", f"部分（物 {前[2]['物']}，{前[0]['值']}／{前[2]['值']}，屬 {屬}）", 'L3 N out of M X are Y＝屬性子集')
                return dict(關0, 概念='部分', 槽={'物': 前[2]['物'], '量': 前[0]['值'], '總': 前[2]['值'], '屬': 屬})
            if len(前) == 1 and 前[0]['型'] == '量' and (前[0]['值'] is not None):
                s.記(f"{前[0]['字']} are {Y['字']}", f"部分（物 {前[0]['物']}，{前[0]['值']}，屬 {屬}）", 'L3 N (of the) X are Y＝屬性子集')
                return dict(關0, 概念='部分', 槽={'物': 前[0]['物'], '量': 前[0]['值'], '總': None, '屬': 屬})
            if len(前) == 3 and 前[0]['型'] == '數' and (前[0]['值'] is not None) and (前[1]['字'].lower() == 'of') and (前[2]['型'] == '概') and _是(前[2], '吸附·代'):
                s.記(f"{前[0]['字']} of them are {Y['字']}", f"部分（物 ?，{前[0]['值']}，屬 {屬}）", 'L3 N of them are Y＝屬性子集（them＝上一個總）')
                return dict(關0, 概念='部分', 槽={'物': None, '量': 前[0]['值'], '總': None, '屬': 屬})
            if len(前) == 1 and 前[0]['型'] == '量' and (前[0]['值'] is None):
                不 = 'not' in 字們
                s.記(' '.join(字們)[:50], f"問 部分（物 {前[0]['物']}，{('不是' if 不 else '是')} {屬}，?）", 'L3 How many X are (not) Y＝問屬性子集')
                return dict(關0, 概念='部分問', 槽={'物': 前[0]['物'], '屬': 屬, '不': 不, '量': None})
        變 = next((x for x in 主幹 if x['型'] == '概' and (_是(x, '吸附·增減') or _是(x, '吸附·倍變'))), None)
        if 變 is not None:
            前們 = [x for x in 主幹[:主幹.index(變)] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))]
            後們 = 主幹[主幹.index(變) + 1:]
            物NP = next((x for x in 後們 if x['型'] == 'NP' and x['類'] in ('物', '錢')), None)
            by = next((k for k, x in enumerate(後們) if x['型'] == '功' and x['字'].lower() == 'by'), None)
            n = next((x for x in 後們[by + 1:] if x['型'] == '數') if by is not None else iter(()), None) if by is not None else None
            if 前們 and 物NP:
                主鍵 = s.持者(前們[-1])
                s.末主 = 前們[-1]
                物 = _單(物NP['字'])
                if _是(變, '吸附·增減') and n is not None:
                    d = n['值'] if _是(變, '吸附·增量') else -n['值']
                    s.記(f"{前們[-1]['字']} ＋ {變['字']} ＋ {物NP['字']} by {n['字']}", f"{('得' if d > 0 else '失')}（主 {主鍵}，物 {物}，量 {abs(d)}）", 'L3 〔增減〕＋代 X＋by N＝自己的帳 ±N')
                    return dict(關0, 概念='得' if d > 0 else '失', 槽={'主': 主鍵, '物': 物, '量': abs(d)})
                if _是(變, '吸附·倍變'):
                    k = _值('吸附·倍變', '倍').get(變['字'].lower())
                    if k is None and n is not None:
                        k = n['值'] if 變['字'].lower().startswith('multipl') else 1 / n['值']
                    if k is not None:
                        s.記(f"{前們[-1]['字']} ＋ {變['字']} ＋ {物NP['字']}", f'倍變（主 {主鍵}，物 {物}，×{k}）', 'L3 〔倍變〕＋代 X（by N）＝自己的帳 ×k')
                        return dict(關0, 概念='倍變', 槽={'主': 主鍵, '物': 物, '倍': Fraction(k)})
            return s.未讀行(xs, '增減／倍變 讀不完整')
        同 = next((x for x in 主幹 if x['型'] == '概' and _是(x, '吸附·同量')), None)
        if 同 is not None:
            前們 = [x for x in 主幹[:主幹.index(同)] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))]
            後們 = 主幹[主幹.index(同) + 1:]
            物NP = next((x for x in 後們 if x['型'] == 'NP'), None)
            as_ = next((k for k, x in enumerate(後們) if x['型'] == '功' and x['字'].lower() == 'as'), None)
            基 = next((x for x in 後們[as_ + 1:] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))), None) if as_ is not None else None
            if 前們 and 物NP and 基:
                s.記(f"{前們[-1]['字']} the same number of {物NP['字']} as {基['字']}", f"比（{前們[-1]['字']}＝{基['字']} ×1）", 'L3 〔同量〕＝比較 倍 1')
                主鍵 = s.持者(前們[-1])
                return dict(關0, 概念='比', 槽={'主': 主鍵, '物': _單(物NP['字']), '基': s.持者(基), '倍': Fraction(1)})
            return s.未讀行(xs, '同量讀不完整')
        被動沒寫做的人 = False
        for k in range(len(主幹) - 2):
            if 主幹[k]['型'] == '量' and 主幹[k]['值'] is not None and (主幹[k + 1]['型'] == 'be') and (主幹[k + 2]['型'] == '概') and _是(主幹[k + 2], '吸附·流動') and (not any((x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代')) for x in 主幹[:k]))):
                by = next((j for j in range(k + 3, len(主幹) - 1) if 主幹[j].get('字', '').lower() == 'by' and (主幹[j + 1]['型'] in ('名', 'NP', '集合') or (主幹[j + 1]['型'] == '概' and _是(主幹[j + 1], '吸附·代')))), None)
                做 = [主幹[by + 1]] if by is not None else []
                後段 = [x for j, x in enumerate(主幹[k + 3:], k + 3) if by is None or j not in (by, by + 1)]
                s.記(' '.join((x['字'] for x in 主幹 if x['型'] != '標')), '被動 → ' + ' '.join((x['字'] for x in 做 + [主幹[k + 2], 主幹[k]] + 後段 if x['型'] != '標')), 'L3 被動句：只換角色位置，概念不變')
                主幹 = 主幹[:k] + 做 + [主幹[k + 2], 主幹[k]] + 後段
                被動沒寫做的人 = by is None and _開關('吸附_被動無主事件') and (not any((x['型'] in ('名', '集合') for x in 後段))) and any((x['型'] == '概' and (_是(x, '吸附·終點') or _是(x, '吸附·起點')) for x in 後段))
                break
        沿 = any((x['型'] == '概' and _是(x, '吸附·沿用') for x in xs))
        前關 = next((r for r in reversed(s.關係) if r.get('槽', {}).get('物') and r['槽'].get('量') is not None and (r['概念'] not in ('擁有', '裝', '比', '每份', '單價'))), None)
        if s.關係 and s.關係[-1]['概念'] == '單價':
            前關 = dict(s.關係[-1], 槽={'物': s.關係[-1]['槽']['物'], '量': None})
        elif 前關 is None and s.關係 and s.關係[-1]['槽'].get('物') and any((主幹[k]['型'] == '數' and 主幹[k + 1].get('字', '').lower() == 'of' and (主幹[k + 2].get('字', '').lower() in ('them', 'those')) for k in range(len(主幹) - 2))):
            前關 = dict(s.關係[-1], 槽={'物': s.關係[-1]['槽']['物'], '量': None})
        物們 = {_單(str(r['槽']['物'])): r['槽']['物'] for r in s.關係 if r.get('槽', {}).get('物')}
        單物假 = 前關 is None and len(物們) == 1
        if 單物假:
            前關 = {'概念': None, '槽': {'物': next(iter(物們.values())), '量': None}}
        if len(物們) >= 2 and (not 沿) and _開關('吸附_物未指拒') and (not any((x['型'] == '量' for x in 主幹))) and ((k裸 := _裸數位(主幹)) is not None) and (not (k裸 + 1 < len(主幹) and 主幹[k裸 + 1].get('字', '').lower() in ('more', 'back', 'of'))):
            s.物未指 = f"{主幹[k裸]['字']}（題中有 {'、'.join(物們)}，沒說哪一種）"
            s.記(主幹[k裸]['字'], '〔物未指〕', s.物未指)
        if 前關 is not None and (not any((x['型'] == '量' for x in 主幹))):
            裸 = next((k for k, x in enumerate(主幹) if x['型'] == '數' and x.get('值') is not None and (沿 or (k + 1 < len(主幹) and 主幹[k + 1].get('字', '').lower() in ('more', 'back')) or (k + 2 < len(主幹) and 主幹[k + 1].get('字', '').lower() == 'of' and (主幹[k + 2].get('字', '').lower() in ('them', 'those', 'it'))))), None)
            if 裸 is None and len(物們) == 1:
                裸 = _裸數位(主幹)
            if 裸 is not None and any((x['型'] == '概' and _是(x, '吸附·流動') for x in 主幹)):
                s.記(f"{主幹[裸]['字']}（沒寫物）", f"量（{主幹[裸]['值']}，{前關['槽']['物']}）", 'L3 〔沿用〕沒寫物（3 of them）＝上一件事的物')
                of它 = 裸 + 2 < len(主幹) and 主幹[裸 + 1].get('字', '').lower() == 'of' and (主幹[裸 + 2].get('字', '').lower() in ('them', 'those', 'it'))
                主幹 = 主幹[:裸] + [{'型': '量', '值': 主幹[裸]['值'], '物': 前關['槽']['物'], '字': 主幹[裸]['字']}] + 主幹[裸 + (3 if of它 else 1):]
            elif 裸 is None and 前關['槽']['量'] is not None and (not any((x['型'] == '數' for x in 主幹))) and any((x['型'] == '概' and _是(x, '吸附·流動') for x in 主幹)) and ((它 := next((k for k, x in enumerate(主幹) if x['型'] == '概' and x['字'].lower() in ('them', 'it', 'those') and (k > 0) and (主幹[k - 1]['型'] == '概') and _是(主幹[k - 1], '吸附·流動')), None)) is not None):
                s.記(f"{主幹[它 - 1]['字']} {主幹[它]['字']}", f"〔對應〕{主幹[它]['字']} → 上一批 {前關['槽']['量']} {前關['槽']['物']}", 'L3 動詞＋them（沒有量）＝上一件事那批物')
                主幹 = 主幹[:它] + [{'型': '量', '值': 前關['槽']['量'], '物': 前關['槽']['物'], '字': 主幹[它]['字']}] + 主幹[它 + 1:]
            elif 沿 and 裸 is None and (not 單物假) and (not any((x['型'] in ('數', 'NP', '集合') for x in 主幹))) and any((x.get('字', '').lower() in ('do', 'does', 'did', 'same') for x in xs)) and (not any((x['型'] == '概' and any((_是(x, n) for n in ('吸附·流動', '吸附·持有'))) for x in 主幹))):
                s.記(' '.join((x['字'] for x in xs if x['型'] != '標')), f"〔沿用〕再做一次：{前關['概念']}（{前關['槽']}）", 'L3 does it again＝上一件事整件再一次')
                return dict(關0, 概念=前關['概念'], 槽=dict(前關['槽']), 剩數=[], 剩詞=[], 動=前關.get('動'), 動概=前關.get('動概'), 借出=前關.get('借出'))
        歸 = next((k for k, x in enumerate(主幹) if x['型'] == '概' and _是(x, '吸附·歸還')), None)
        if 歸 is not None and any((x['型'] == '概' and _是(x, '吸附·放入') for x in 主幹[:歸])) and (not any((x['型'] == '概' and _是(x, '吸附·終點') for x in 主幹))):
            放量 = next((x for x in 主幹 if x['型'] == '量' and x['值'] is not None), None)
            前取 = next((r for r in reversed(s.關係) if r['概念'] == '取出' and r['槽'].get('起點') and (放量 is None or _同物(r['槽'].get('物') or '', 放量['物']))), None)
            if 放量 is not None and 前取 is not None:
                s.記(f"put … {放量['字']} back", f"放入（終點 {前取['槽']['起點']}）", 'L3 〔歸還〕放回＝上一次拿出來的容器')
                return dict(關0, 概念='放入', 槽={'主': 前取['槽'].get('主'), '終點': 前取['槽']['起點'], '物': 放量['物'], '量': 放量['值']}, 剩數=[], 剩詞=[])
        if 歸 is not None:
            有量 = any((x['型'] in ('量', '數') for x in 主幹[歸 + 1:]))
            起 = next((k for k in range(歸 + 1, len(主幹) - 1) if 主幹[k]['型'] == '概' and _是(主幹[k], '吸附·起點')), None)
            if 有量:
                向, 由 = ('吸附·得自', '有量＋from＝拿回（得自）') if 起 is not None else ('吸附·給', '有量＋受格人／to＝還給（給）')
            elif 起 is not None and 主幹[起 + 1]['型'] == 'NP' and (主幹[起 + 1]['類'] == '地點') and (not any((_是(x, '吸附·終點') for x in 主幹[歸 + 1:] if x['型'] == '概'))):
                向, 由 = ('吸附·移動', '沒量＋from＋位置＝離開那裡')
                主幹 = 主幹[:起] + [dict(主幹[起], 字='to', 概=['吸附·終點']), {'型': 'NP', '字': 'elsewhere', '頭': 'elsewhere', '類': '地點'}] + 主幹[起 + 2:]
            else:
                向, 由 = ('吸附·移動', '沒量＝人回到某處（移動）')
            s.記(主幹[歸]['字'], f"〔歸還〕→ {向.split('·')[1]}", 由)
            主幹 = 主幹[:歸] + [dict(主幹[歸], 概=[向])] + 主幹[歸 + 1:]
            還量 = next((x for x in 主幹[歸 + 1:] if x['型'] == '量'), None)
            if 向 == '吸附·給' and 還量 is not None and (not any((x['型'] == '概' and _是(x, '吸附·終點') for x in 主幹[歸 + 1:]))) and (not any((x['型'] in ('名', '集合') or (x['型'] == '概' and _是(x, '吸附·代')) for x in 主幹[歸 + 1:主幹.index(還量)]))):
                前人 = [x for x in 主幹[:歸] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))]
                if 前人:
                    還者 = s.持者(前人[-1])
                    前給 = next((r for r in reversed(s.關係) if r['概念'] == '移轉' and r['槽'].get('收者') == 還者 and _同物(r['槽'].get('物') or '', 還量['物'])), None)
                    if 前給 is not None:
                        s.本句主 = 還者
                        s.記(f"{前人[-1]['字']} … back {還量['字']}", f"移轉（給者 {還者}，收者 {前給['槽']['給者']}）", 'L3 〔歸還〕沒說還給誰＝之前給他的人')
                        return dict(關0, 概念='移轉', 槽={'給者': 還者, '收者': 前給['槽']['給者'], '物': 還量['物'], '量': 還量['值']}, 剩數=[], 剩詞=[])
        到 = next((k for k, x in enumerate(主幹[:-1]) if x['型'] == '概' and (_是(x, '吸附·終點') or (_是(x, '吸附·移動') and 主幹[k + 1].get('字', '').lower() == 'home')) and (主幹[k + 1]['型'] == 'NP') and (主幹[k + 1]['類'] == '地點')), None)
        if 到 is None and (not any((x['型'] in ('量', '數') for x in 主幹))):
            到 = next((k for k, x in enumerate(主幹[:-1]) if x['型'] == '概' and _是(x, '吸附·終點') and (主幹[k + 1]['型'] == 'NP') and (主幹[k + 1]['類'] in ('物', '容器')) and any((y['型'] == '概' and _是(y, '吸附·移動') and (not _是(y, '吸附·終點')) for y in 主幹[:k]))), None)
        if 到 is not None and (not any((x['型'] in ('量', '數') for x in 主幹))):
            移 = next((x for x in 主幹[:到 + 1] if x['型'] == '概' and _是(x, '吸附·移動')), None)
            具 = next((x for x in 主幹[:到] if x['型'] == 'NP' and '吸附·交通工具' in _詞典().get((x['頭'],), [])), None)
            if 移 is None and 具 is not None:
                移 = next((x for x in 主幹[:主幹.index(具)] if x['型'] in ('概', '詞') and x['字'].lower() not in ('the', 'a', 'an')), None)
            if 移 is not None:
                k移 = 主幹.index(移)
                前移 = [x for x in 主幹[:k移] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))]
                人前 = [x for x in 前移 if x['型'] in ('名', '集合') or (x['型'] == '概' and _是(x, '吸附·代')) or (x['型'] == 'NP' and x.get('類') == '集體')]
                主 = (人前[-1] if 人前 else 前移[-1]) if 前移 else None
                if 主 is not None:
                    主鍵 = s.持者(主)
                    s.本句主 = 主鍵
                    s.末主 = 主
                    if 主.get('型') == '名':
                        s.焦點 = 主鍵
                    位 = 主幹[到 + 1]['字'].lower()
                    不明 = 主.get('型') == 'NP' and 主.get('類') == '集體'
                    s.記(f"{主['字']} ＋ {移['字']}" + (f" ＋ {具['字']}" if 具 else '') + f' ＋ to {位}', f'移動（主 {主鍵}，到 {位}）' + ('〔人數未知〕' if 不明 else ''), 'L3 〔移動〕人＋交通方式＋to＋日常位置＝人的位置改變')
                    return dict(關0, 概念='移動', 槽={'主': 主鍵, '終點': 位, '工具': 具['頭'] if 具 else 移['字'].lower(), '不明': 不明})
        價i = next((k for k, x in enumerate(主幹) if x['型'] == '概' and _是(x, '吸附·買') and (x['字'].lower() in ('cost', 'costs', 'price', 'priced'))), None)
        if 價i is not None and (not any((x['型'] == '概' and _是(x, '吸附·流動') and (not any((_是(x, n) for n in ('吸附·終點', '吸附·起點', '吸附·所在')))) for k, x in enumerate(主幹) if k != 價i))):
            錢 = next((x for x in 主幹 if x['型'] == '量' and x['物'] == 'dollar' and (x['值'] is not None)), None) or ({'值': 單價, '字': str(單價)} if 單價 is not None else None)
            貨 = next((x for x in reversed(主幹[:價i]) if x['型'] == 'NP' and x['類'] == '物'), None) or next((x for x in 主幹 if x['型'] == 'NP' and x['類'] == '物'), None) or next((dict(x, 頭=x['字'].lower()) for x in 主幹[:價i] if x['型'] == '名' and x['字'].lower().endswith('s') and (_單(x['字'].lower()) != x['字'].lower())), None)
            if 錢 is not None and 貨 is not None and (not any((x['型'] == '量' and x['物'] != 'dollar' for x in 主幹))):
                s.記(f"{貨['字']} … {主幹[價i]['字']} … {錢['字']}", f"單價（{_單(貨['頭'])}＝{錢['值']}）", 'L3 單價詞（併進〔買〕）：記單價、不動帳')
                return dict(關0, 概念='單價', 槽={'物': _單(貨['頭']), '價': 錢['值']}, 剩數=[], 剩詞=[], 未實現=False)
        間 = next((k for k in range(len(主幹) - 1) if 主幹[k]['型'] == '概' and _是(主幹[k], '吸附·之間') and (主幹[k + 1]['型'] == '集合')), None)
        if 間 is None:
            間2 = next((k for k in range(len(主幹) - 2) if 主幹[k]['型'] == '概' and _是(主幹[k], '吸附·之間') and (主幹[k + 1]['型'] == '概') and _是(主幹[k + 1], '吸附·限定') and (主幹[k + 2]['型'] == '集合')), None)
            if 間2 is not None:
                主幹 = 主幹[:間2 + 1] + 主幹[間2 + 2:]
                間 = 間2
        if 間 is not None:
            分動 = next((k for k in range(間) if 主幹[k]['型'] == '概' and (_是(主幹[k], '吸附·給') or _是(主幹[k], '吸附·倍變'))), None)
            if 分動 is not None:
                前分 = [x for x in 主幹[:分動] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))]
                主 = 前分[-1] if 前分 else s.末主
                if 主 is not None:
                    主鍵 = s.持者(主)
                    s.本句主 = 主鍵
                    分量 = next((x for x in 主幹[分動 + 1:間] if x['型'] == '量'), None)
                    群 = 主幹[間 + 1]['ID']
                    s.記(f"{主幹[分動]['字']} … {主幹[間]['字']} {主幹[間 + 1]['字']}", f"均分（給者 {主鍵}，收者 {群}，{(分量['字'] if 分量 else '全部')}）", 'L3 〔之間〕給類＋among＋一群＝均分')
                    return dict(關0, 概念='均分', 槽={'給者': 主鍵, '收者': 群, '物': 分量['物'] if 分量 else None, '量': 分量['值'] if 分量 else None}, 剩數=[], 剩詞=[])
        動i = next((k for k, x in enumerate(主幹) if x['型'] == '概' and any((_是(x, n) for n in ('吸附·流動', '吸附·持有', '吸附·存在', '吸附·包含', '吸附·屬於'))) and (not (_是(x, '吸附·終點') or _是(x, '吸附·起點') or _是(x, '吸附·所在')))), None)
        bei = next((k for k, x in enumerate(主幹) if x['型'] == 'be'), None)
        量們 = [x for x in 主幹 if x['型'] == '量']
        if 動i is None and bei is None:
            return s.未讀行(xs, '沒有動詞概念')
        動 = 主幹[動i] if 動i is not None else {'型': '概', '字': 'be', '概': ['吸附·存在']}
        k動 = 動i if 動i is not None else bei
        前 = [x for x in 主幹[:k動] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))]
        後 = 主幹[k動 + 1:]
        主 = 前[-1] if 前 else None
        if 主 is None and s.末主 is not None and (動i is not None) and (not 被動沒寫做的人) and (not _是(動, '吸附·存在')) and (not any((x['型'] in ('be', '助') or (x['型'] == '功' and x['字'].lower() == 'there') for x in 主幹[:k動]))) and (not any((x['型'] in ('be', '助') for x in 主幹))) and (not any((x['型'] == '量' for x in 主幹[:k動]))):
            主 = s.末主
            s.記(f"（省略）＋ {(主幹[k動]['字'] if 動i is not None else 'be')}", f"主詞 → {主.get('字')}", 'L5 省略主詞＝前一子句主詞')
        助i = next((k for k, x in enumerate(主幹[:k動]) if x['型'] == '助'), None)
        if 助i is not None:
            後主 = [x for x in 主幹[助i + 1:k動] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))]
            if 後主:
                主 = 後主[-1]
        介們 = []
        for k, x in enumerate(後):
            if x['型'] == '概' and (_是(x, '吸附·終點') or _是(x, '吸附·起點') or _是(x, '吸附·所在')):
                tgt = next((y for y in 後[k + 1:k + 3] if y['型'] in ('名', 'NP', '集合') or (y['型'] == '概' and _是(y, '吸附·代'))), None)
                if tgt is not None:
                    類 = '起點' if _是(x, '吸附·起點') else '終點' if _是(x, '吸附·終點') and x['字'].lower() != 'inside' else '所在'
                    if x['字'].lower() == 'inside' and _是(動, '吸附·流動'):
                        類 = '終點'
                    介們.append((類, tgt, x['字']))
        間接 = next((y for y in 後[:1] if y['型'] == '名' or (y['型'] == '概' and _是(y, '吸附·代')) or (y['型'] == 'NP' and _可所屬(y['頭']))), None)
        量 = 量們[0] if 量們 else None
        關 = {'概念': None, '槽': {}, '修飾': 修, '未實現': 未實現, '@': None, '來源': 句號, '合計': 合計, '每': 每}

        def 定(概, 理由, 用=(), **槽):
            關['概念'] = 概
            關['槽'].update(槽)
            關['動'] = 動['字'].lower()
            關['動概'] = list(動.get('概', ()))
            關['借出'] = _是(動, '吸附·借出')
            if 主 is not None and 主.get('型') != '量':
                s.末主 = 主
            if 主 is not None and (主.get('型') == '名' or (主.get('型') == '概' and _是(主, '吸附·代') and (關['槽'].get('主') in s.人們))):
                s.焦點 = 關['槽'].get('主') or 主['字'].lower()
            if 主 is not None and 主.get('型') == 'NP' and isinstance(關['槽'].get('主'), str):
                s.末物主 = 關['槽']['主']
            for k, y in enumerate(主幹[:-1]):
                w = y.get('字', '').lower()
                if (w == 'for' or (w == 'of' and k >= 1 and (主幹[k - 1].get('字', '').lower() == 'behalf'))) and y['型'] == '功':
                    t = 主幹[k + 1]
                    if (t['型'] == '名' or (t['型'] == 'NP' and _可所屬(t['頭'])) or (t['型'] == '概' and _是(t, '吸附·代') and (t['字'].lower() in ('him', 'her', 'them')))) and 概 in ('得', '擁有', '取出', '放入'):
                        關['代'] = s.持者(t)
                        用 = tuple(用) + (t,) + tuple((x for x in 主幹 if x.get('字', '').lower() == 'behalf'))
                        s.記(f"{w} {t['字']}", f"〔代拿〕拿者 {槽.get('主')}，所屬者 {關['代']}", 'L3 for／on behalf of＋人＝替人拿（持有≠所屬）')
                        break
            參 = '，'.join((f'{k} {v}' for k, v in 槽.items()))
            s.記(f"{(主 or {}).get('字', '?')} ＋ {動['字']}" + (f" ＋ {量['字']}" if 量 else ''), f'{概}（{參}）' + ('〔未實現〕' if 未實現 else ''), 理由)
            已 = {id(o) for o in (主, 量, 間接, *用) if o is not None} | {id(t) for _, t, _ in 介們}
            關['剩數'] = [x['字'] for x in 主幹 if x['型'] in ('數', '量', '倍') and id(x) not in 已 and (not (x['型'] == '量' and x['物'] == 'dollar' and (單價 is not None) and (x['值'] == 單價)))]
            關['剩詞'] = [x['字'] for x in 主幹 if id(x) not in 已 and (x['型'] == '詞' or (x['型'] == 'NP' and x['類'] == '物') or (x['型'] == '功' and x['字'].lower() in ('than', 'as'))) and (not (x['型'] == 'NP' and 量 is not None and (_單(x['字']) == 量.get('物')))) and (not (x['字'].lower() in ('out', 'up', 'away', 'off', 'down') and _是(動, '吸附·流動'))) and (not (x['型'] == 'NP' and (not _可所屬(x['頭'])) and any((y.get('字', '').lower() in ('for', 'before', 'after', 'during') for y in 主幹[max(0, 主幹.index(x) - 2):主幹.index(x)]))))]
            for w in 關['剩數'] + 關['剩詞']:
                s.記(w, '〔未讀修飾〕（沒吸進主幹）', 'L4 剩字')
            return 關
        than = next((k for k, x in enumerate(後) if x['型'] == '功' and x['字'].lower() == 'than'), None)
        as2 = [k for k, x in enumerate(後) if x['型'] == '功' and x['字'].lower() == 'as']
        if than is not None and 主 is not None:
            多 = next((x for x in 後[:than] if x['型'] == '概' and (_是(x, '吸附·較多') or _是(x, '吸附·較少'))), None)
            基 = next((x for x in 後[than + 1:] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))), None)
            n = next((x for x in 後[:than] if x['型'] in ('數', '量')), None)
            物 = 量['物'] if 量 else next((_單(x['字']) for x in 後[:than] if x['型'] == 'NP'), None)
            if 物 is None and 主.get('主人'):
                物 = 'dollar' if 主['類'] == '錢' else 主['頭']
            問向 = ('多' if _是(多, '吸附·較多') else '少') if 多 else (量 or {}).get('較')
            if 量 is not None and 量['值'] is None and 問向 and (基 is not None):
                return 定('差問', 'L3 問句 how many more／fewer X … than Y＝兩人帳相減', 用=(基, 後[than]), 主=s.持者(主), 物=量['物'], 基=s.持者(基), 向=問向, 量=None)
            向 = ('多' if _是(多, '吸附·較多') else '少') if 多 else (n or {}).get('較')
            if 向 and 基 and n and 物 and (n.get('值') is not None):
                d = n['值'] if 向 == '多' else -n['值']
                return 定('比', 'L3 主＋持有＋〔較多／較少〕＋than＝比較（差）', 用=(基, n, 後[than], *[x for x in 後[:than] if x['型'] == 'NP']), 主=s.持者(主), 物=物, 基=s.持者(基), 差=d)
        if len(as2) >= 2 and 主 is not None:
            倍 = next((x for x in 後[:as2[0]] if x['型'] == '倍'), None)
            基 = next((x for x in 後[as2[1] + 1:] if x['型'] in ('名', 'NP', '集合') or (x['型'] == '概' and _是(x, '吸附·代'))), None)
            物 = next((_單(x['字']) for x in 後[as2[0]:as2[1]] if x['型'] == 'NP'), None)
            if 倍 and 基 and 物:
                return 定('比', 'L3 主＋持有＋〔倍字〕 as many X as Y＝比較（倍）', 用=(基, 倍, *[後[k] for k in as2], *[x for x in 後[as2[0]:as2[1]] if x['型'] == 'NP']), 主=s.持者(主), 物=物, 基=s.持者(基), 倍=倍['值'])
        if 單價 is not None and 主 is not None and (_是(動, '吸附·買') or _是(動, '吸附·賣') or _是(動, '吸附·付') or _是(動, '吸附·失') or _是(動, '吸附·得') or _是(動, '吸附·交換')):
            物量 = next((x for x in 量們 if x['物'] != 'dollar'), None)
            if 物量 is not None:
                量 = 物量
                賣 = _是(動, '吸附·賣') or _是(動, '吸附·交換')
                return 定('賣' if 賣 else '買', 'L3 買賣：〔買／賣／付〕＋量＋單價（〔流動〕＋反向〔錢〕一筆）', 主=s.持者(主), 物=物量['物'], 量=物量['值'], 單價=單價)
        if (_是(動, '吸附·買') or _是(動, '吸附·賣')) and 主 is not None and (量 is not None) and (量['物'] == 'dollar'):
            一個 = next((x for x in 後 if x['型'] == 'NP' and x['類'] == '物' and (x['限'].lower() in ('a', 'an', 'one'))), None)
            if 一個 is None or len(量們) != 1:
                return s.未讀行(xs, '買賣只有錢、沒有一件明確的物')
            return 定('賣' if _是(動, '吸附·賣') else '買', 'L3 買賣：〔買〕＋a X＋for 錢＝一件、單價＝那筆錢', 用=(一個,), 主=s.持者(主), 物=_單(一個['字']), 量=Fraction(1), 單價=量['值'])
        if 量 is None and _是(動, '吸附·流動'):
            目標們 = [id(t) for _, t, _ in 介們]
            指 = next((x for x in 後 if x['型'] == 'NP' and id(x) not in 目標們 and (x['類'] in ('物', '錢') or (x['類'] == '容器' and 介們)) and (x['限'].lower() in ('the', 'their', 'his', 'her', 'its'))), None)
            if 指 is not None:
                量 = {'型': '量', '值': '全部', '物': _單(指['字']), '字': f"{指['限']} {指['字']}"}
                s.記(量['字'], f"量（全部，{量['物']}）", 'L1 〔全部〕：定指名詞＝前面那批的全部')
                主幹 = [量 if x is 指 else x for x in 主幹]
        if 量 is None and 主 is not None and _是(動, '吸附·持有') and (not any((x['型'] in ('數', '量') for x in 後))) and any((x['型'] == '概' and x['字'].lower() == 'and' for x in 後)) and all((x['型'] in ('詞', 'NP', '標') or (x['型'] == '概' and x['字'].lower() == 'and') for x in 後)):
            s.記(' '.join((x['字'] for x in 後)), '〔種類〕定義（集合表登記）', 'L2 容器＋持有＋X and Y（沒量）＝種類集合定義，不動帳')
            return dict(關, 概念='種類定義', 槽={'主': s.持者(主)})
        問數 = next((x for x in 主幹 if x['型'] == '數' and x['值'] is None), None)
        if 量 is None and 問數 is not None and (主 is not None) and _是(動, '吸附·流動') and (not 介們):
            s.記(f"{問數['字']} did {主['字']} {動['字']}", f"問 事件量（主 {s.持者(主)}，動 {動['字']}）", 'L3 How much／many did S V＝問事件量加總')
            return dict(關, 概念='事件量問', 槽={'主': s.持者(主), '物': 'dollar' if 問數['字'].lower() == 'how much' else None, '量': None}, 動=動['字'].lower(), 動概=list(動.get('概', ())), 剩數=[], 剩詞=[])
        if 量 is None and (not (主 is not None and 主.get('型') == '量')):
            return s.未讀行(xs, '沒有量')
        if 主 is None and 被動沒寫做的人 and _是(動, '吸附·流動') and (量.get('值') is not None):
            介k = next((k for k, x in enumerate(主幹[:-1]) if x['型'] == '概' and (_是(x, '吸附·終點') or _是(x, '吸附·起點')) and (主幹[k + 1]['型'] == 'NP') and (主幹[k + 1]['類'] in ('容器', '地點', '物'))), None)
            if 介k is not None:
                進 = _是(主幹[介k], '吸附·終點')
                C = s.持者(主幹[介k + 1])
                s.記(f"{量['字']} {動['字']} {主幹[介k]['字']} {主幹[介k + 1]['字']}", f"{('放入' if 進 else '取出')}（主 沒寫，{('終點' if 進 else '起點')} {C}，物 {量['物']}，量 {量['值']}）", 'L3 被動事件沒寫誰＝只動容器的帳')
                return dict(關, 概念='放入' if 進 else '取出', 槽={'主': None, '終點' if 進 else '起點': C, '物': 量['物'], '量': 量['值']})
        if 主 is None and _是(動, '吸附·流動') and (量.get('值') is not None):
            return s.未讀行(xs, '流動沒有主詞')

        def 型(t):
            if t['型'] == 'NP':
                if t['頭'] in s.份類:
                    return '容器'
                return '容器' if t['類'] == '容器' else '人' if t['類'] == '集體' else '物'
            if t['型'] == '概' and t['字'].lower() == 'it' and (s.末物主 in s.容們):
                return '容器'
            return '人'
        起 = next((t for 類, t, _ in 介們 if 類 == '起點'), None)
        終 = next((t for 類, t, _ in 介們 if 類 == '終點'), None)
        在 = next((t for 類, t, _ in 介們 if 類 == '所在'), None)
        if _是(動, '吸附·流動'):
            主鍵 = s.持者(主) if 主 is not None else None
            s.本句主 = 主鍵
            if _是(動, '吸附·搬移') and 起 is not None and (終 is not None):
                if 型(起) == '容器' or 型(終) == '容器':
                    r = 定('取出', 'L3 〔搬移〕from 容器 to 容器＝位置移轉（取出）', 主=None, 起點=s.持者(起), 物=量['物'], 量=量['值'])
                    r['另們'] = [dict(r, 概念='放入', 槽={'主': None, '終點': s.持者(終), '物': 量['物'], '量': 量['值']})]
                    s.記(f"from {起['字']} to {終['字']}", '〔搬移〕取出＋放入', 'L3 位置移轉（所屬不變）')
                    return r
                return 定('移轉', 'L3 〔搬移〕from 人 to 人＝移轉', 給者=s.持者(起), 收者=s.持者(終), 物=量['物'], 量=量['值'])
            if 起 is not None:
                if 型(起) == '容器' or (_是(動, '吸附·取出') and 型(起) != '人'):
                    return 定('取出', 'L3 方向表［流動 × 起點＋容器］', 主=主鍵, 起點=s.持者(起), 物=量['物'], 量=量['值'])
                return 定('移轉', 'L3 方向表［流動 × 起點＋人］＝人→主詞', 給者=s.持者(起), 收者=主鍵, 物=量['物'], 量=量['值'])
            if 終 is not None:
                t = 終 if 型(終) != '物' else 終
                if 型(t) == '人' and (not _是(動, '吸附·放入')):
                    return 定('移轉', 'L3 方向表［給類 × 終點＋人］', 給者=主鍵, 收者=s.持者(t), 物=量['物'], 量=量['值'])
                return 定('放入', 'L3 方向表［流動 × 終點＋容器］（外層空位定型別：終點＝容器）', 主=主鍵, 終點=s.持者(t), 物=量['物'], 量=量['值'])
            if 在 is not None and (_是(動, '吸附·放入') or _是(動, '吸附·給')):
                return 定('放入', 'L3 方向表［放類 × 在＋容器］', 主=主鍵, 終點=s.持者(在), 物=量['物'], 量=量['值'])
            if 間接 is not None and _是(動, '吸附·給'):
                return 定('移轉', 'L3 雙賓語：給類＋人＋量', 給者=主鍵, 收者=s.持者(間接), 物=量['物'], 量=量['值'])
            if 在 is not None and 在['型'] == '名' and _是(動, '吸附·分給'):
                return 定('移轉', 'L3 方向表［分給 × with＋人］', 給者=主鍵, 收者=s.持者(在), 物=量['物'], 量=量['值'])
            if _是(動, '吸附·賣'):
                return 定('失', 'L3 賣（沒單價、沒收者）＝物出', 主=主鍵, 物=量['物'], 量=量['值'])
            if _是(動, '吸附·得') and (not _是(動, '吸附·失')):
                前價 = next((r for r in reversed(s.關係) if r['概念'] == '單價' and _同物(r['槽']['物'], 量['物'] or '')), None) if _是(動, '吸附·買') else None
                if 前價 is not None:
                    return 定('買', 'L3 買（單價在前面的單價句）', 主=主鍵, 物=量['物'], 量=量['值'], 單價=前價['槽']['價'])
                return 定('得', 'L3 得類（來源沒說＝外來）', 主=主鍵, 物=量['物'], 量=量['值'])
            if _是(動, '吸附·失'):
                return 定('失', 'L3 失類（主詞自己的帳）', 主=主鍵, 物=量['物'], 量=量['值'])
            if _是(動, '吸附·放入') and 主 is not None:
                return 定('放入', 'L3 放類（終點沒說）', 主=主鍵, 終點=None, 物=量['物'], 量=量['值'])
            if _是(動, '吸附·得自') and (not _是(動, '吸附·得')) and (主 is not None) and (間接 is None) and (動['字'].lower() in ('take', 'takes', 'took', 'taken', 'taking')) and (not any((y.get('字', '').lower() == 'out' for y in 後))):
                return 定('取出', 'L3 裸 take（沒說從哪）＝取出、起點待定', 主=主鍵, 起點=None, 物=量['物'], 量=量['值'])
            if _是(動, '吸附·取出') and 主 is not None and any((y.get('字', '').lower() == 'out' for y in 後)):
                return 定('取出', 'L3 取出類（takes out，起點沒說＝帳上唯一裝這種東西的容器）', 用=tuple((y for y in 後 if y.get('字', '').lower() == 'out')), 主=主鍵, 起點=None, 物=量['物'], 量=量['值'])
        if _是(動, '吸附·屬於') and 量 is not None:
            t = next((y for y in 後 if y['型'] in ('名', 'NP', '集合') or (y['型'] == '概' and _是(y, '吸附·代'))), None)
            if t is not None:
                return 定('擁有', 'L3 量＋belong to＋人＝擁有', 主=s.持者(t), 物=量['物'], 量=量['值'])
        if _是(動, '吸附·持有') or _是(動, '吸附·存在') or _是(動, '吸附·分給') or (動['字'] == 'be'):
            持 = 在 if 在 is not None else 終 if 終 is not None and 型(終) == '容器' else None
            if 每 and 主 is not None and (主['型'] == 'NP') and (主['類'] in ('物', '容器')) and (量 is not None) and (量['值'] is not None):
                s.份類.add(主['頭'])
                r = 定('每份', 'L3 〔每〕＋單數名詞＋持有＋量＝每一份裝多少（份數查前文）', 類=主['頭'], 物=量['物'], 量=量['值'])
                r['另們'] = [dict(r, 槽=dict(r['槽'], 物=q['物'], 量=q['值'])) for q in 量們[1:] if q['物'] != 量['物']]
                r['剩數'] = [w for w in r['剩數'] if w not in {q['字'] for q in 量們[1:]}]
                for q in 量們[1:]:
                    s.記(f"… and {q['字']}", f"每份（類 {主['頭']}，物 {q['物']}，量 {q['值']}）", 'L3 each kit has 5 X and 4 Y：each 同時管兩種物品')
                return r
            在字 = next((w.lower() for _, t, w in 介們 if t is 持), '')
            if 持 is not None and 主 is not None and (主['型'] == '名') and (持['型'] == 'NP') and ('吸附·隨身' in _詞典().get((持['頭'].lower(),), []) or (在字 == 'on' and 持.get('限', '').lower() in ('his', 'her', 'the') and _是(動, '吸附·持有') and (量 is not None) and (量['值'] is not None))):
                s.本句主 = s.持者(主)
                k持 = s.持者(持)
                if 在字 == 'on' and k持 != s.本句主 and (s.容主.get(k持, s.本句主) == s.本句主):
                    s.面們[k持] = s.本句主
                    s.容主[k持] = s.本句主
                    s.末物主 = k持
                    對們 = []
                    for j, y in enumerate(主幹):
                        if y['型'] == '量' and y['值'] is not None and (y is not 量) and (j + 2 < len(主幹)) and (主幹[j + 1]['型'] == '概') and (主幹[j + 1]['字'].lower() == 'on') and (主幹[j + 2]['型'] == 'NP') and (主幹[j + 2].get('限', '').lower() in ('his', 'her', 'the')):
                            k2 = s.持者(主幹[j + 2])
                            if s.容主.get(k2, s.本句主) == s.本句主:
                                s.面們[k2] = s.本句主
                                s.容主[k2] = s.本句主
                                對們.append((y, 主幹[j + 2], k2))
                    r = 定('裝', 'L3 〔面〕人＋has N＋on her desk＝那張桌子（位置）裝 N、桌子屬於那個人；問 have 沿她名下的位置加總', 用=(持, *[a for q in 對們 for a in q[:2]]), 主=k持, 物=量['物'], 量=量['值'])
                    r['另們'] = [dict(r, 槽={'主': k2, '物': y['物'], '量': y['值']}) for y, _, k2 in 對們]
                    r['剩數'] = [w for w in r['剩數'] if w not in {y['字'] for y, _, _ in 對們}]
                    for y, _, k2 in 對們:
                        s.記(f"… and {y['字']} on {k2}", f"裝（{k2}，{y['值']} {y['物']}）", 'L3 〔面〕同一句第二個位置')
                    return r
                if k持 == s.本句主:
                    return 定('擁有', 'L3 〔隨身〕人＋has N＋in his pocket／wallet＝那個人持有（口袋只是位置修飾）', 用=(持,), 主=s.本句主, 物=量['物'], 量=量['值'])
            if 持 is not None and (型(持) == '容器' or 持['型'] == '集合' or 持.get('類') == '容器'):
                return 定('裝', 'L3 持有／存在＋在＋容器＝容器裝物', 主=s.持者(持), 物=量['物'], 量=量['值'])
            if 持 is not None and 在 is not None and (在['型'] == '名'):
                return 定('擁有', 'L3 存在＋with＋人＝擁有', 主=s.持者(持), 物=量['物'], 量=量['值'])
            if 持 is not None and 在 is not None and (在['型'] == 'NP') and (主 is None) and (量 is not None):
                return 定('裝', 'L3 存在＋在＋地點＝位置裝物', 主=s.持者(持), 物=量['物'], 量=量['值'])
            if 主 is not None and 主['型'] == 'NP' and (量 is not None) and (量['值'] is not None) and _是部件(量['物'], 主['頭']) and (len(量們) == 1):
                s.份類.add(主['頭'])
                return 定('每份', f"L3 〔部件〕{量['物']} 是 {主['頭']} 的零件 → 每一個 {主['頭']} 有 {量['值']}（不進帳）", 類=主['頭'], 物=量['物'], 量=量['值'], 部件=True)
            if 主 is not None:
                k = s.持者(主)
                型主 = '容器' if 主.get('類') in ('容器', '地點') or (主['型'] == '集合' and all((c in s.容們 for c in s.集合[主['ID']]['成員'])) and s.集合[主['ID']]['成員']) or (主['型'] == 'NP' and 主.get('類') == '物' and (not _可所屬(主.get('頭') or '')) and _開關('吸附_非人名詞當位置')) else '人'
                r = 定('裝' if 型主 == '容器' else '擁有', f"L3 主＋持有＋量（主詞型別＝{型主} → {('裝物' if 型主 == '容器' else '擁有')}）", 主=k, 物=量['物'], 量=量['值'])
                另 = [q for q in 量們[1:] if q['物'] != 量['物']]
                r['另們'] = []
                r['剩數'] = [w for w in r['剩數'] if w not in {q['字'] for q in 另}]
                for q in 另:
                    r2 = dict(r, 槽=dict(r['槽'], 物=q['物'], 量=q['值']))
                    s.記(f"… and {q['字']}", f"{r['概念']}（主 {k}，物 {q['物']}，量 {q['值']}）", 'L3 量 and 量：共用同一主詞＋持有')
                    r['另們'].append(r2)
                return r
        if 量 is not None and 量['值'] is None and (主 is None):
            return 定('裝', 'L3 問句被動（are stacked）：沒主詞＝問放進去的總數', 主=None, 物=量['物'], 量=None)
        if 量 is not None and 量['值'] is not None and (主 is None) and _是(動, '吸附·存在') and (not 介們) and any((x['型'] == '功' and x['字'].lower() == 'there' for x in xs)):
            return 定('裝', 'L3 There are N X（沒說在哪）＝某處裝物（帳上找唯一有這種類的容器）', 主=None, 物=量['物'], 量=量['值'], 無處=True)
        return s.未讀行(xs, '方向表沒有這格')

    def 未讀行(s, xs, 因):
        字 = ' '.join((x.get('字', '') for x in xs if x.get('字')))
        s.未讀.append(f'{字}（{因}）')
        if any((x['型'] in ('數', '量', '倍') for x in xs)):
            s.缺主幹 = True
        s.記(字[:60], '〔未讀修飾〕', 因)
        return None

def _切子句(xs):
    out, 當, 轉折 = ([], [], False)
    for k, x in enumerate(xs):
        w = x.get('字', '').lower()
        if x['型'] == '概' and w in ('but', 'yet', 'though', 'however'):
            out.append((當, 轉折))
            當, 轉折 = ([], True)
            continue
        if x['型'] == '概' and w == 'and' and (k + 1 < len(xs)):
            nxt = xs[k + 1:]
            有主 = nxt and nxt[0]['型'] in ('名', 'NP', '集合') or (nxt and nxt[0]['型'] == '概' and (_是(nxt[0], '吸附·代') or _是(nxt[0], '吸附·每') or _是(nxt[0], '吸附·時間詞')))
            有動 = any((y['型'] == '概' and any((_是(y, n) for n in ('吸附·流動', '吸附·持有', '吸附·存在'))) for y in nxt[:4]))
            動頭 = bool(nxt) and nxt[0]['型'] == '概' and any((_是(nxt[0], n) for n in ('吸附·流動', '吸附·持有'))) and (not any((_是(nxt[0], n) for n in ('吸附·終點', '吸附·起點', '吸附·所在'))))
            前有動 = any((y['型'] == '概' and any((_是(y, n) for n in ('吸附·流動', '吸附·持有', '吸附·存在', '吸附·移動'))) for y in 當))
            if 前有動 and (有主 and 有動 or 動頭):
                out.append((當, 轉折))
                當 = []
                continue
        if x['型'] == '標' and x['字'] == ',':
            nxt = xs[k + 1:]
            前有動 = any((y['型'] == '概' and any((_是(y, n) for n in ('吸附·流動', '吸附·持有', '吸附·存在'))) for y in 當))
            if 前有動 and len(nxt) >= 3 and (nxt[0].get('字', '').lower() in ('while', 'whereas')) and (nxt[1]['型'] in ('名', '集合', 'NP')) and (nxt[2]['型'] == '概') and any((_是(nxt[2], n) for n in ('吸附·流動', '吸附·持有'))):
                out.append((當, 轉折))
                當 = []
                xs[k + 1] = dict(xs[k + 1], 型='標', 字=',')
            elif 前有動 and len(nxt) >= 2 and (nxt[0]['型'] in ('名', '集合')) and (nxt[1]['型'] == '概') and any((_是(nxt[1], n) for n in ('吸附·流動', '吸附·持有'))):
                out.append((當, 轉折))
                當 = []
            elif 前有動 and len(nxt) >= 2 and (nxt[0]['型'] == '概') and (nxt[0]['字'].lower() == 'then') and (nxt[1]['型'] == '概') and any((_是(nxt[1], n) for n in ('吸附·流動', '吸附·持有'))) and (not any((_是(nxt[1], n) for n in ('吸附·終點', '吸附·起點', '吸附·所在')))):
                out.append((當, 轉折))
                當 = []
            continue
        當.append(x)
    out.append((當, 轉折))
    return [(c, t) for c, t in out if c]

def _分數量(xs, R):
    數字 = {'a': 1, 'an': 1, 'one': 1}
    out, k = ([], 0)
    while k < len(xs):
        x = xs[k]
        f, j = (None, k)
        if x['型'] == '量' and x.get('物') == 'percent' and isinstance(x.get('值'), Fraction):
            f, j = (x['值'] / 100, k + 1)
        elif x['型'] == '倍' and x.get('值') is not None and (x['字'].lower() == 'half'):
            f, j = (Fraction(x['值']), k + 1)
        else:
            子 = 1
            if x['型'] == '數' and isinstance(x.get('值'), Fraction) or (x['型'] == '概' and x['字'].lower() in 數字):
                子 = x['值'] if x['型'] == '數' else 數字[x['字'].lower()]
                j = k + 1
            y = xs[j] if j < len(xs) else None
            母 = None
            if y is not None and y['型'] == '概' and _是(y, '吸附·分數詞'):
                w = y['字'].lower()
                母 = 2 if w in ('half', 'halves') else _順位表()[0].get(w) or _順位表()[0].get(w[:-1] if w.endswith('s') else w)
            if 母:
                f, j = (Fraction(子) / Fraction(母), j + 1)
        if f is None or j >= len(xs) or xs[j].get('字', '').lower() != 'of':
            out.append(x)
            k += 1
            continue
        m = j + 1
        while m < len(xs) and xs[m]['型'] == '概' and (xs[m]['字'].lower() in ('the', 'remaining', 'rest', 'his', 'her', 'their', 'its')):
            m += 1
        if m < len(xs) and xs[m]['型'] == '功' and (xs[m]['字'].lower() == 'of') and (xs[m - 1]['字'].lower() == 'rest'):
            m += 1
        z = xs[m] if m < len(xs) else None
        if z is not None and z['型'] == 'NP' and (z.get('類') in ('物', '錢')):
            物 = 'dollar' if z.get('類') == '錢' else _單(z['字'])
        elif z is not None and z['型'] in ('概', '功') and (z['字'].lower() in ('them', 'it')):
            物 = next((k2['槽'].get('物') for k2 in reversed(R.關係) if k2['槽'].get('物')), None)
        else:
            物 = None
        後 = xs[m + 1] if m + 1 < len(xs) else None
        if 物 is None or (後 is not None and (後['型'] == '名' or 後.get('字', '').lower() in ('he', 'she', 'they', 'i', 'we', 'that', 'which', 'who'))):
            out.append(x)
            k += 1
            continue
        字 = ' '.join((y.get('字', '') for y in xs[k:m + 1]))
        out.append({'型': '量', '值': f'份:{f}', '物': 物, '字': 字})
        R.記(字, f"量（{f} × 當下那筆，{物 or '前面那批'}）", 'L1 〔分數量〕分數／百分比＋of＝帳上那一筆的幾分之幾（算帳時才乘）')
        k = m + 1
    return out

def 讀(q):
    _刷新()
    R = _讀()
    q = re.sub('\\b(Mr|Mrs|Ms|Dr)\\.\\s+(?=[A-Z])', '\\1 ', q.strip())
    q = _錢幣改寫(_長度改寫(q))
    if _開關('吸附_敘事連接改寫'):
        q = re.sub(',? and (?:then|after that|afterwards|finally|later|next|after a while) (?=(?:[Ss]he|[Hh]e|[Tt]hey|[A-Z][a-z]+) [a-z])', lambda m: '. Then ', q)
        q = re.sub('(^|(?<=[.!?])\\s+)After (\\d+(?:\\.\\d+)? [a-z]+(?: of [a-z]+)? (?:are|is|were|was) [a-z]+ed(?: away| out| off)?), ([a-z])', lambda m: f'{m.group(1)}{m.group(2)}. Then {m.group(3)}', q)
        q = re.sub('\\btakes out (\\d+)(?: for (?:the|a|an) [a-z]+(?: [a-z]+)?)?(?=\\s*(?:and\\b|[.,;]))', 'takes \\1', q)
        q = re.sub('\\btook out (\\d+)(?: for (?:the|a|an) [a-z]+(?: [a-z]+)?)?(?=\\s*(?:and\\b|[.,;]))', 'took \\1', q)
        唯容 = re.findall('(?:^|(?<=[.!?])\\s+)(?:A|An|The) ([a-z]+) (?:contains|contained|has|had|holds|held) \\d+ ([a-z]+)\\s*\\.', q)
        if len(唯容) == 1:
            C, X = 唯容[0]
            q = re.sub('\\b(?:brings|puts|returns) (\\d+)(?: of (?:those|them|these)(?: \\d+)?)? back\\b', lambda m: f'puts {m.group(1)} {X} into the {C}', q)
            q = re.sub('\\b(?:brought|put|returned) (\\d+)(?: of (?:those|them|these)(?: \\d+)?)? back\\b', lambda m: f'put {m.group(1)} {X} into the {C}', q)
            q = re.sub('\\b(?:packs|puts|moves|loads) (?:every|each) ([a-z]+) (?:then |still |now |left )?(?:in|inside|on) the ' + re.escape(C) + ' into (a|an|the) ([a-z]+)', lambda m: f"moves all the {(m.group(1) if m.group(1).endswith('s') else m.group(1) + 's')} from the {C} into {m.group(2)} {m.group(3)}", q)
        if re.search('(?i)\\b(?:has|had|have|carries|carried|starts? with|started with|brings|brought) \\$?\\d+(?:\\.\\d+)? dollars?\\b', q):
            q = re.sub('\\b(buys|bought|purchases|purchased) (?:only |just )?(?:a|an|one) [a-z]+(?: [a-z]+)?(?: of [a-z]+)? for (?:\\$(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?)(?! each| apiece)', lambda m: f"{('spent' if m.group(1) in ('bought', 'purchased') else 'spends')} {m.group(2) or m.group(3)} dollars", q)
        q = re.sub('\\b(?:puts|put|places|placed|packs|packed|loads|loaded) (all (?:of )?the [a-z]+(?: [a-z]+)?) (?:in|into) (?:a|an|the) ([a-z]+) and (?:takes|took|carries|carried) (?:the|that) \\2 away\\b', 'takes \\1', q)
        問位 = re.search('(?i)\\b(?:on|in) the ([a-z]+)\\s*(?:afterward|afterwards|now|then|left)?\\s*\\?\\s*$', q)
        if 問位:
            L = 問位.group(1)
            q = re.sub('(^|(?<=[.!?])\\s+)(?:A|An|The) [a-z]+(?: [a-z]+)? (has|had|keeps|kept|stores|stored) ([^.?!]+?) (?:on|in) (?:a|an|the) ' + re.escape(L) + '\\s*\\.', lambda m: f'{m.group(1)}The {L} {m.group(2)} {m.group(3)}.', q)
            if re.search('\\b(?:The|A|An) ' + re.escape(L) + ' (?:has|had|keeps|kept|stores|stored|holds|held|contains|contained)\\b', q):
                q = re.sub('\\b(takes|took|removes|removed|carries|carried) all (?:of )?the ([a-z]+(?: [a-z]+)?)(?: away)?(?=\\s*[.;])', lambda m: f"{m.group(1)} all of the {m.group(2).removesuffix(' away')} off the {L}", q)
    句們 = [x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x.strip()]
    for i, s in enumerate(句們):
        R.句 = i
        if i:
            if R.缺主幹:
                R.讀不出的句號.append(i - 1)
            缺在前面的句 = 缺在前面的句 or R.缺主幹
        else:
            缺在前面的句 = False
        R.缺主幹 = False
        s = re.sub(',\\s*each of which (costs?|is|are|was|were) ([^,.?]+?)(?=[,.?])', ' that \\1 \\2 each', s)
        s = re.sub(',\\s*which (costs?|is|are|was|were)\\b(?=[^,.?]*\\b(?:dollars?|cents?|\\$))', ' that \\1', s)
        s = _速率乘時長改寫(s)
        if _開關('吸附_否定背景句') and (not s.rstrip().endswith('?')):
            if re.fullmatch('(?i)\\s*no (?:other )?[a-z ]+? (?:is|are|was|were) [a-z ,]+?\\.\\s*', s):
                s = ''
            s = re.sub('(?i),?\\s*and no (?:other )?[a-z ]+? (?:is|are|was|were) [a-z ]+?(?: or [a-z]+)?(?=\\s*\\.)', '', s)
            s = re.sub('(?i)^\\s*(?:at|by) (?:opening|the start|the beginning|first)\\s*,?\\s*', '', s)
            s = re.sub('\\b([a-z]+s) (\\d+)((?: [a-z]+)? (?:in|at|on|during) the [a-z]+) and (\\d+)(?= (?:in|at|on|during) the )', '\\1 \\2\\3 and \\1 \\4', s)
        if not s.strip():
            continue
        s = _一般速率改寫(s)
        if _開關('吸附_所有格收藏'):
            s = re.sub("\\b([A-Z][a-z]+)'s (?:collection|stash|supply|savings|pile|stock) (?:grows|increases|goes up) by (\\d+)", '\\1 gets \\2', s)
            s = re.sub("\\b([A-Z][a-z]+)'s (?:collection|stash|supply|savings|pile|stock) (?:shrinks|decreases|goes down|drops) by (\\d+)", '\\1 loses \\2', s)
        if not s.strip():
            continue
        s = _敘事連接改寫(_買法改寫(s))
        if not s.strip():
            continue
        if _開關('吸附_並列省略名詞'):
            s = re.sub('(\\d+) ((?:[a-z]+ ){0,2}[a-z]+s)\\b([^.?!]*?\\b(?:holds?|has|have|had|contains?|contained|held)\\s+)(\\d+)(?=\\s*[.,;])', '\\1 \\2\\3\\4 \\2', s)
        if _開關('吸附_目的不定詞') and (not s.rstrip().endswith('?')):
            s = re.sub('(?<=\\d)([^.,?!]*?)\\s+to\\s+(?!(?:the|a|an|his|her|their|my|your|our|its|each|every)\\b)([a-z]+)\\s+(?!(?:and|then|there|today|now|every|early|late|in|on|at|with|by|after|before|for|from|or|but)\\b)((?:a |an |the |some |his |her |their )?[a-z]+(?: [a-z]+)?)(?=\\s*[.,])', '\\1', s)
        if s.rstrip().endswith('?'):
            s = re.sub(_問句事件時點樣式, '', _問句時點正規(s))
        R.句文 = s
        xs = _原子(s)
        xs = R.名詞片語(xs)
        ws, k = ([], 0)
        旁位 = set((_節點們().get('吸附·旁位') or {}).get('名單', ()))
        while k < len(xs):
            x = xs[k]
            if k + 2 < len(xs) and (xs[k + 1]['型'] == '概' and _是(xs[k + 1], '吸附·所在') or (xs[k + 1]['型'] in ('功', '概', '字') and xs[k + 1].get('字', '').lower() in 旁位)) and (xs[k + 2]['型'] == 'NP') and (xs[k + 2]['類'] in ('地點', '物', '容器')) and (x['型'] == 'NP' and x['類'] == '容器' or (x['型'] == '名' and xs[k + 2]['類'] == '地點')):
                if x['型'] == 'NP':
                    新 = dict(x, 字=f"{x['字']}（{xs[k + 2]['頭']}）")
                    R.記(f"{x['字']} {xs[k + 1]['字']} {xs[k + 2]['字']}", f"容器〔帶地點〕（{新['字']}）", 'L1 容器＋地點修飾語＝那一個容器')
                else:
                    新 = x
                    R.記(f"{x['字']} {xs[k + 1]['字']} {xs[k + 2]['字']}", f"人（{x['字']}，地點修飾吸掉）", 'L1 人＋at＋地點＝那個人')
                ws.append(新)
                k += 3
                continue
            if x['型'] == '名':
                j = None
                if k + 2 < len(xs) and xs[k + 1].get('字', '').lower() == 'next' and (xs[k + 2].get('字', '').lower() == 'door'):
                    j = k + 3
                elif k + 2 < len(xs) and xs[k + 1]['型'] == '概' and (_是(xs[k + 1], '吸附·所在') or _是(xs[k + 1], '吸附·起點')) and (xs[k + 2]['型'] in ('NP', '集合')) and (not (xs[k + 2]['型'] == 'NP' and xs[k + 2]['類'] in ('容器', '物', '錢') and _是(xs[k + 1], '吸附·起點'))):
                    j = k + 3
                if j is not None and j < len(xs) and (xs[j]['型'] in ('be', '助', '量', '數', '標') or (xs[j]['型'] == '概' and any((_是(xs[j], n) for n in ('吸附·持有', '吸附·流動', '吸附·存在')))) or xs[j].get('字', '').lower() in ('and', 'have', 'has', 'had')):
                    R.記(' '.join((y['字'] for y in xs[k:j])), f"人（{x['字']}，修飾吸掉）", 'L1 人＋修飾（at／in／from＋地方、next door）＋動詞＝那個人')
                    ws.append(x)
                    k = j
                    continue
            ws.append(x)
            k += 1
        xs = ws
        ys, k = ([], 0)
        while k < len(xs):
            x = xs[k]
            if x['型'] == 'NP' and x['類'] == '集體' and (k + 2 < len(xs)) and (xs[k + 1]['型'] == '功') and (xs[k + 1]['字'].lower() == 'of') and (xs[k + 2]['型'] == '集合'):
                s集 = xs[k + 2]
                R.記(f"{x['字']} of {s集['字']}", f"→ {s集['ID']}", 'L2 集體 of 集合＝同一')
                ys.append(s集)
                k += 3
                continue
            ys.append(x)
            k += 1
        xs = R.並列(ys)
        zs = []
        for k, x in enumerate(xs):
            if x['型'] == '數' and x['字'].lower() == 'both' and (k + 1 < len(xs)) and (xs[k + 1]['型'] == '集合'):
                R.記('both', f"吸到 {xs[k + 1]['ID']}（基數 2 核對）", 'L2 both＋集合')
                continue
            句首k = all((y['型'] == '標' or (y['型'] == '概' and (_是(y, '吸附·連接') or _是(y, '吸附·時間詞') or y['字'].lower() in ('then', 'later', 'the'))) for y in xs[:k]))
            母k = lambda j: xs[j].get('ID') if xs[j]['型'] == '集合' else R.末集合 if xs[j]['型'] == '概' and xs[j]['字'].lower() in ('them', 'those') else None
            if 句首k and x['型'] == '概' and (x['字'].lower() == 'rest') and (k > 0) and (xs[k - 1]['字'].lower() == 'the') and R.末集合 and (not (k + 1 < len(xs) and xs[k + 1]['型'] == 'be')):
                母 = 母k(k + 2) if k + 2 < len(xs) and xs[k + 1].get('字', '').lower() == 'of' else R.末集合
                母 = R.集合[母]['頭'] if (R.集合.get(母) or {}).get('頭') in R.集合 else 母
                if 母 in R.集合:
                    zs.pop()
                    ID = R.新集合([], None, 頭=母)
                    R.集合[ID]['基數'], R.集合[ID]['餘'] = (None, True)
                    R.記('the rest', f'子集 {ID}（{母} 剩下的）', 'L2 〔部分集合〕the rest＝母集合扣掉前面挑過的')
                    zs.append({'型': '集合', 'ID': ID, '字': 'the rest', '跳': 2 if k + 2 < len(xs) and xs[k + 1].get('字', '').lower() == 'of' else 0})
                    continue
            if 句首k and k + 2 < len(xs) and (x['型'] == '倍' or (x['型'] == '概' and _是(x, '吸附·分數詞'))) and (xs[k + 1].get('字', '').lower() == 'of') and (母k(k + 2) in R.集合) and (not (k + 3 < len(xs) and xs[k + 3]['型'] == 'be')) and R.集合[母k(k + 2)]['基數']:
                母 = 母k(k + 2)
                f = Fraction(str(x.get('值') or _值('吸附·倍字', '倍').get(x['字'].lower()) or '0'))
                n = R.集合[母]['基數'] * f
                if f and n == int(n):
                    ID = R.新集合([], int(n), 頭=母)
                    R.記(f"{x['字']} of {xs[k + 2]['字']}", f'子集 {ID}（{母} × {f}＝{n}）', 'L2 〔部分集合〕分數 of them')
                    zs.append({'型': '集合', 'ID': ID, '字': f"{x['字']} of {xs[k + 2]['字']}", '跳': 2})
                    continue
            if x['型'] == '數' and x.get('值') is not None and (k + 2 < len(xs)) and (xs[k + 1]['型'] == '功') and (xs[k + 1]['字'].lower() == 'of') and (xs[k + 2]['型'] == '集合' or (xs[k + 2]['型'] == '概' and xs[k + 2]['字'].lower() in ('them', 'those', 'us'))) and (not (k + 3 < len(xs) and xs[k + 3]['型'] == 'be')) and (句首k or (k + 3 < len(xs) and xs[k + 3]['型'] == '概' and _是(xs[k + 3], '吸附·每'))):
                if zs and zs[-1].get('字', '').lower() in ('another', 'other', 'the other'):
                    R.缺主幹 = True
                ID = R.新集合([], int(x['值']), 頭=母k(k + 2))
                R.記(f"{x['字']} of {xs[k + 2]['字']}", f"子集 {ID}（基數 {x['值']}，成員未定）", 'L2 N of them＝未定子集')
                zs.append({'型': '集合', 'ID': ID, '字': f"{x['字']} of {xs[k + 2]['字']}", '跳': 2})
                continue
            if zs and zs[-1].get('跳'):
                zs[-1]['跳'] -= 1
                continue
            if x['型'] == '數' and k > 0 and (xs[k - 1]['型'] == '概') and (xs[k - 1]['字'].lower() in ('those', 'these')) and R.末集合:
                zs.pop()
                R.記(f"{xs[k - 1]['字']} {x['字']}", f'→ {R.末集合}', '指回：those＋數詞＝最近集合')
                zs.append({'型': '集合', 'ID': R.末集合, '字': f"{xs[k - 1]['字']} {x['字']}"})
                continue
            if x['型'] == '數' and k > 0 and (xs[k - 1]['型'] == '概') and (xs[k - 1]['字'].lower() == 'the') and (not (k + 1 < len(xs) and xs[k + 1]['型'] in ('NP', '量'))) and R.末集合:
                zs.pop()
                R.記(f"the {x['字']}", f'→ {R.末集合}', '指回：the＋數詞＝最近集合')
                zs.append({'型': '集合', 'ID': R.末集合, '字': f"the {x['字']}"})
                continue
            if x['型'] == '集合' and zs and (zs[-1]['型'] == '標') and (len(zs) >= 2) and (zs[-2]['型'] in ('集合', 'NP') or (zs[-2]['型'] == '量' and zs[-2].get('容器'))):
                zs.pop()
                前 = zs.pop()
                R.記(f"{前['字']}, {x['字']}", f"同位語 → {x['ID']}", 'L2 同位語＝同一集合')
            zs.append(x)
        xs = zs
        問 = 句們[i].strip().endswith('?')
        if _開關('吸附_分數量'):
            xs = _分數量(xs, R)
        if any(((y['型'] == '倍' or (y['型'] == '概' and _是(y, '吸附·分數詞'))) and k + 1 < len(xs) and (xs[k + 1].get('字', '').lower() == 'of') for k, y in enumerate(xs))):
            R.缺主幹 = True
            R.記(句們[i][:60], '〔未讀〕分數詞＋of', '吸附待補：分數')
        if not 問 and any((y.get('字', '').lower() in ('who', 'which', 'whom', 'whose') for y in xs)):
            R.缺主幹 = True
            R.記(句們[i][:60], '〔未讀〕關係子句', 'L5 who／which 子句還沒吸')
        前是計畫 = False
        for c, 轉折 in _切子句(xs):
            if 轉折 and 前是計畫 and _開關('吸附_計畫後實際') and any((y['型'] in ('數', '量') and y.get('值') is not None for y in c)):
                c = [y for y in c if y.get('字', '').lower() not in ('only', 'actually', 'instead', 'just')]
                R.記(' '.join((y.get('字', '') for y in c))[:60], '〔計畫·but 實際〕前一子句是計畫，but 後面是實際事件 → 照讀', 'L5 but 後＝實際')
                轉折 = False
            前是計畫 = any((x['型'] == '概' and _是(x, '吸附·未實現') for x in c))
            if 轉折:
                R.記(' '.join((y.get('字', '') for y in c))[:60], '〔轉折〕（不讀主幹，前一子句的未實現照舊）', 'L5 but／yet＝對照')
                if any((y['型'] in ('數', '量') and y.get('值') is not None for y in c)):
                    R.缺主幹 = True
                continue
            缺前 = R.缺主幹
            關 = R.子句(c, f'句{i}')
            if 關 is None and any((x['型'] == '概' and _是(x, '吸附·未實現') for x in c)):
                R.缺主幹 = 缺前
            elif 關 is None and (not 問) and _開關('吸附_背景句') and (not any((x['型'] in ('數', '量', '倍') or (x['型'] == '概' and any((_是(x, n) for n in ('吸附·流動', '吸附·持有', '吸附·存在', '吸附·移動', '吸附·分數詞')))) or x.get('字', '').lower() in ('all', 'half', 'double', 'doubles', 'doubled', 'twice', 'triple', 'triples', 'tripled', 'none', 'rest', 'remaining', 'each', 'every') for x in c))) and any((x.get('字', '').lower() in ('was', 'were', 'is', 'are', 'seemed', 'looked', 'felt') for x in c)) and (not any((x.get('字', '').lower() in ('to', 'into', 'onto', 'from', 'out', 'toward', 'towards') for x in c))):
                R.記(' '.join((y.get('字', '') for y in c))[:60], '〔背景句〕沒數量、沒動帳的動詞（The weather was sunny that day）→ 不動帳', 'L5 背景')
                for x in c:
                    if x['型'] == '名':
                        R.人們.add(x['字'].lower())
            elif 關 is None and (not 問) and (not (any((x['型'] == '集合' for x in c)) and (not any((x['型'] in ('數', '量', '倍') for x in c))))):
                R.缺主幹 = True
            if 關:
                if 關.get('剩數') and (not 關['未實現']):
                    R.缺主幹 = True
                if 問 and 關.get('剩詞'):
                    R.缺主幹 = True
                種類句 = 關['概念'] == '裝' and all((re.search('\\b' + re.escape(w.lower()) + '\\b,? and\\b|\\band (some )?' + re.escape(w.lower()) + '\\b', R.句文.lower()) for w in 關.get('剩詞', [])))
                if not 問 and 關.get('剩詞') and _嚴[0] and (not 關['未實現']) and (not 種類句):
                    R.缺主幹 = True
                if any((w.lower() in ('than', 'as') for w in 關.get('剩詞', []))) and (not 關['未實現']):
                    R.缺主幹 = True
                if 關['每'] and 關['概念'] not in ('每份',) and (not any((g.get('槽', {}).get('主') in R.集合 or g.get('槽', {}).get('收者') in R.集合 or g.get('槽', {}).get('給者') in R.集合 for g in [關]))):
                    R.缺主幹 = True
                if 問:
                    關['問'] = True
                R.關係.append(關)
                R.關係 += 關.pop('另們', []) or []
    if 句們:
        if R.缺主幹:
            R.讀不出的句號.append(len(句們) - 1)
        R.缺主幹 = 缺在前面的句 or R.缺主幹
    if any((len(單位們) > 1 for 單位們 in R.物的計量單位.values())):
        R.缺主幹 = True
        R.記('〔計量單位〕', '同一物兩種單位', '要換算，讓位')
    for 關 in R.關係:
        物0 = 關.get('槽', {}).get('物')
        if isinstance(物0, str) and len(R.計量單位物.get(物0, ())) == 1:
            關['槽']['物'] = next(iter(R.計量單位物[物0]))
            R.記(物0, f"〔計量單位〕裸量綁回 {關['槽']['物']}", 'L5 同單位唯一的物')
    return {'關係': R.關係, '過程': R.過程, '未讀': R.未讀, '集合': R.集合, '缺主幹': R.缺主幹, '讀不出的句號': R.讀不出的句號, '整題層缺': R.缺主幹 and (not R.讀不出的句號) or any((len(單位們) > 1 for 單位們 in R.物的計量單位.values())), '句們': 句們, '人們': sorted(map(str, R.人們)), '指代未定': R.指代未定, '倒敘': R.倒敘, '容主': R.容主, '未知數': R.未知數, '異質': R.異質, '面們': R.面們, '物未指': R.物未指}

def _同物(a, b):
    return a == b or a.endswith(' ' + b)
_得類動詞 = {'receive': ('收',), 'get': ('收', '得'), 'buy': ('得',), 'find': ('得',), 'earn': ('得',), 'collect': ('得',), 'win': ('得',), 'pick': ('得',), 'make': ('得',)}
_失類動詞 = {'lose': ('失',), 'eat': ('失',), 'drop': ('失',), 'spend': ('失',), 'use': ('失',), 'sell': ('失',), 'give': ('給', '失')}

def _舊路補句(q, r):
    try:
        import 英文讀解 as _E
    except Exception:
        return None
    句們 = r.get('句們') or []
    壞句 = set(r['讀不出的句號'])
    if not 句們 or len(句們) - 1 in 壞句:
        return None
    敘述 = 句們[:-1]
    帳上的人 = {v for x in r['關係'] for k, v in x['槽'].items() if k in ('主', '給者', '收者') and isinstance(v, str)}
    for i in sorted(壞句):
        代 = re.match('(?i)^(?:[^,]*,\\s*)?(?:then\\s+|later\\s+|next\\s+|after that,?\\s+)?(he|she)\\b', 句們[i].strip())
        if not 代:
            continue
        要 = 'f' if 代.group(1).lower() == 'she' else 'm'
        前文人 = {n.lower() for n in re.findall('\\b[A-Z][a-z]+\\b', ' '.join(句們[:i])) if n.lower() in 帳上的人 and _性別(n.lower()) in (要, None)}
        if len(前文人) >= 2:
            return f"〔黑板〕第 {i + 1} 句的 {代.group(1)} 有 {len(前文人)} 個同性別人選（{'、'.join(sorted(前文人))}），舊路補讀不收"
    try:
        w = _E.開讀(q)
    except Exception:
        return None
    if w is None:
        return None

    def 齊(t):
        return (frozenset(re.findall('\\b[A-Z][a-z]+\\b', t)), tuple(t.lower().split()[:2]))
    if len(w.讀句們) != len(敘述) or any((齊(a) != 齊(b) for a, b in zip(w.讀句們, 敘述))):
        return None
    現格 = {}
    補事 = {}
    for i, t in enumerate(w.讀句們):
        方程數 = len(w.eqs)
        try:
            ok, 步, 變 = _E.讀一句(t, w, 原句=False)
        except Exception:
            ok, 變 = (False, {})
        if i not in 壞句:
            for 格, 式 in 變.items():
                新 = [v for v, c in 式.items() if c == 1 and str(v).startswith('s')]
                if 新:
                    現格[格] = 新[0]
            continue
        if not ok or not 變:
            return None
        if re.search('(?i)\\btwice\\b|\\btimes\\b|\\bas (?:many|much)\\b|\\b(?:more|fewer|less) than\\b', t):
            return None
        新方程 = w.eqs[方程數:]
        用到的數 = {w.字[v] for e in 新方程 for v in e if v in w.字}
        if any((Fraction(x) not in 用到的數 for x in re.findall('(?<![\\d/])\\d+(?:\\.\\d+)?(?![\\d/])', t))):
            return None
        事們 = []
        未起 = {v: (主, 物) for v, 主, 物 in getattr(w, '未起', [])}
        for 格, 式 in 變.items():
            新變數 = [v for v, c in 式.items() if c == 1 and str(v).startswith('s')]
            if len(新變數) != 1 or not isinstance(格, tuple) or len(格) != 2:
                return None
            nv = 新變數[0]
            方程 = [e for e in 新方程 if e.get(nv)]
            if len(方程) != 1:
                return None
            e = 方程[0]
            乘, 加 = (Fraction(0), Fraction(0))
            for v, c in e.items():
                if v == nv:
                    continue
                if v in w.字 and isinstance(w.字[v], Fraction):
                    加 += -c * w.字[v] / e[nv]
                elif v == 現格.get(格) or 未起.get(v) == 格:
                    乘 += -c / e[nv]
                else:
                    return None
            主, 物 = 格
            事們.append({'概念': '變換', '槽': {'主': 主, '物': _單(str(物)), '乘': 乘, '加': 加}, '修飾': [], '未實現': False, '@': None, '來源': f'句{i}', '來源路': '舊路:英文讀解', '合計': False, '每': False, '剩數': [], '剩詞': []})
            現格[格] = nv
        if not 事們 or len(事們) != len(新方程):
            return None
        補事[i] = 事們
    新關係 = []
    for i in range(len(句們)):
        if i in 補事:
            新關係 += 補事[i]
        else:
            新關係 += [x for x in r['關係'] if x.get('來源') == f'句{i}']
    if any((x.get('來源') not in {f'句{i}' for i in range(len(句們))} for x in r['關係'])):
        return None
    return 新關係
_帳主槽 = ('主', '給者', '收者', '起點', '終點', '基')

def _類別與標籤(原字, 是人):
    if 是人:
        return ('人', ['人', 'person'])
    頭 = re.sub('（.*', '', str(原字)).strip().lower()
    頭 = re.sub('^(?:the|a|an|his|her|their|its)\\s+', '', 頭)
    try:
        from 常識 import 集合 as _常識集合
        鏈 = [x for x, _ in _常識集合.上位鏈(_單(頭.split()[-1]) if 頭 else 頭)] if 頭 else []
    except Exception:
        鏈 = []
    節點 = _節點們()
    類表 = [(n[len('吸附·類別·'):], set(d.get('名單') or ())) for n, d in 節點.items() if n.startswith('吸附·類別·')]
    for x in [_單(頭.split()[-1]) if 頭 else ''] + 鏈:
        for 類, 名單 in 類表:
            if x in 名單:
                return (類, [類] + 鏈)
    return ('東西', ['東西'] + 鏈)

def _代號化(關們, 集, 人們):
    if not _開關('吸附_代號化'):
        return (關們, 集, {})
    人們 = set(人們 or ())

    def 正規(s):
        s = re.sub('（.*', '', str(s)).strip().lower()
        s = re.sub('^(?:the|a|an)\\s+', '', s)
        return ' '.join((_單(w) for w in s.split()))
    原到代, 代號表, 計 = ({}, {}, collections.Counter())
    正規到原 = {}

    def 給號(原):
        if 原 in 原到代:
            return 原到代[原]
        是群 = 原 in 集
        是人 = 原 in 人們 or (是群 and all((m in 人們 for m in 集[原].get('成員') or ())) and 集[原].get('成員'))
        類, 標 = _類別與標籤(集[原].get('頭') if 是群 and 集[原].get('頭') else 原, 是人)
        計[類] += 1
        n = 計[類]
        代 = f"{類}集合{chr(65 + (n - 1) % 26)}{(n - 1) // 26 or ''}"
        原到代[原] = 代
        正規到原.setdefault(正規(原), 原)
        代號表[代] = {'類別': 類, '標籤': 標 + (['一群'] if 是群 else []), '原字': 原, '成員': list(集[原]['成員']) if 是群 else [], '格事實': {}, '顯示': str(集[原].get('頭')) if 是群 and 集[原].get('頭') and (集[原].get('頭') not in 集) else str(原)}
        return 代
    for x in 關們:
        if not str(x.get('來源路') or '').startswith('舊路'):
            for k in _帳主槽:
                v = x['槽'].get(k)
                if isinstance(v, str) and v:
                    給號(v)
    for ID in 集:
        給號(ID)
        for m in 集[ID].get('成員') or ():
            if isinstance(m, str) and m:
                給號(m)
    新們 = []
    舊路沒對到 = [False]

    def 換(x, 層=0):
        y = dict(x, 槽=dict(x['槽']))
        for k in _帳主槽:
            v = y['槽'].get(k)
            if not (isinstance(v, str) and v):
                continue
            if v not in 原到代:
                if str(x.get('來源路') or '').startswith('舊路'):
                    原 = 正規到原.get(正規(v))
                    if 原 is None:
                        舊路沒對到[0] = True
                        return y
                    v = 原
                else:
                    給號(v)
            y['槽'][k] = 原到代[v]
        if isinstance(y.get('代'), str) and y['代']:
            原代 = y['代'] if y['代'] in 原到代 else 正規到原.get(正規(y['代']))
            y['代'] = 原到代[原代] if 原代 else 給號(y['代'])
        if y.get('另們') and 層 == 0:
            y['另們'] = [換(z, 1) for z in y['另們']]
        return y
    for x in 關們:
        y = 換(x)
        if 舊路沒對到[0]:
            return None
        if not y.get('問'):
            for k in ('主', '給者', '收者', '起點', '終點'):
                代 = y['槽'].get(k)
                if 代 in 代號表 and y['槽'].get('物'):
                    代號表[代]['格事實'].setdefault(str(y['槽']['物']), []).append({'概念': y['概念'], '量': y['槽'].get('量'), '來源': y.get('來源'), '來源路': y.get('來源路') or '吸附'})
        新們.append(y)
    新集 = {}
    for ID, d in 集.items():
        新集[原到代[ID]] = dict(d, 成員=[原到代.get(m, m) for m in d.get('成員') or ()], 序=int(re.sub('\\D', '', str(ID)) or 0), **{'頭': 原到代[d['頭']]} if d.get('頭') in 集 else {})
    return (新們, 新集, 代號表)

def _代號表說明(代號表):
    return [f"〔代號〕{代}＝{d.get('顯示') or d['原字']}{('（' + '、'.join(map(str, d['成員'])) + '）' if d['成員'] else '')}｜標籤 {'、'.join(map(str, d['標籤'][:4]))}" for 代, d in 代號表.items()]

def _事實問句(q):
    句們 = [x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x.strip()]
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return None
    問句, 敘述 = (句們[-1].strip(), ' '.join(句們[:-1]))
    問句 = re.sub('(?i)\\s+(?:actually|really|in the end)\\b', '', 問句)
    人名 = '([A-Z][a-z]+)'
    地點 = '((?:the |a )?[a-z][a-z ]*?)'
    樣式們 = [('在哪', f'^Where is {人名}(?: now| at the end)?\\?$'), ('物在哪', '^Where (?:is|are) the ([a-z]+(?: [a-z]+)?)(?: now| at the end)?\\?$'), ('先去', f'^(?:Which place|Where) did {人名} go(?: to)? first\\?$'), ('在不在', f'^Is {人名} (?:at|in) {地點}(?: now| at the end)?\\?$'), ('誰多', f'^Who (?:has|have|had|owns|owned|holds|held|keeps|kept) (more|fewer|less) ([a-z ]+?)(?: now| at the end| in the end)?,? {人名} or {人名}\\?$'), ('誰給', f'^Who gave (?:the |some )?([a-z ]+?) to {人名}\\?$'), ('買什麼', f'^What did {人名} buy\\?$'), ('事件量', f'^How many ([a-z ]+?) (?:did|does) ({人名[1:-1]}|the [a-z]+(?: [a-z]+)?) (receive|get|buy|find|earn|collect|win|pick up|make|lose|eat|drop|spend|use|sell|give(?: away)?)(?: in total| altogether)?\\?$'), ('合做量', '^How many ([a-z ]+?) (?:do|did) (?:the two [a-z]+|both [a-z]+|both of them|they|[A-Z][a-z]+ and [A-Z][a-z]+) ([a-z]+)(?: altogether| in total| together)\\?$'), ('被動事件量', '^How many ([a-z ]+?) (?:were|was) (removed|added|poured|drained|spilled|used|sold|eaten|taken|given away)(?: (?:from|to|into|out of) the [a-z ]+)?\\?$'), ('單做量', '^How many ([a-z ]+?) (?:does|did) (?:the [a-z]+|[A-Z][a-z]+) ([a-z]+)(?: during the [a-z -]+| in total| altogether| in all)\\?$')]
    法, m = next(((法, re.match(樣, 問句)) for 法, 樣 in 樣式們 if re.match(樣, 問句)), (None, None))
    if 法 is None:
        return None
    if 法 == '被動事件量':
        問頭 = _單(m.group(1).strip().lower().split()[0])
        動 = m.group(2).lower()
        總, 筆 = (Fraction(0), 0)
        for 數, 名 in re.findall('(?i)(\\d+(?:\\.\\d+)?) ([a-z]+(?: of [a-z]+)?) (?:were|was|are|is) ' + re.escape(動) + '\\b', 敘述):
            if _單(名.split()[0].lower()) == 問頭:
                總 += Fraction(數)
                筆 += 1
        if not 筆 or re.search('\\b(?:[Ss]he|[Hh]e|[Tt]hey|[A-Z][a-z]+) (?:' + {'removed': 'removes|removed', 'added': 'adds|added', 'poured': 'pours|poured', 'drained': 'drains|drained', 'spilled': 'spills|spilled', 'used': 'uses|used', 'sold': 'sells|sold', 'eaten': 'eats|ate', 'taken': 'takes|took', 'given away': 'gives away|gave away'}[動] + ')\\b', 敘述):
            return {}
        總字 = str(int(總)) if 總 == int(總) else repr(float(總)) if Fraction(float(總)) == 總 else str(總)
        return {'值': 總字, '過程': [f'〔事實問句·被動事件量〕{問句}', f'→ were {動} {筆} 筆加總 {總}']}
    if 法 == '單做量' and len({w for w in re.findall('\\b[A-Z][a-z]+\\b', 敘述) if w not in ('It', 'He', 'She', 'They', 'The', 'A', 'An', 'Then', 'At', 'In', 'On', 'After', 'Later')}) > 1:
        return None
    if 法 in ('合做量', '單做量'):
        頭 = m.group(1).strip().lower().split()
        動 = _原形(m.group(2))
        if 動 in ('have', 'hold', 'own', 'keep', 'contain', 'possess', 'store', 'carry'):
            return None
        總, 筆 = (Fraction(0), 0)
        for 句 in re.split('(?<=[.;!])\\s+', 敘述):
            句 = _一般速率改寫(句)
            句 = re.split('(?i),?\\s+(?:and |but )?(?:does|do|did|is|are|was|were) not\\b', 句)[0]
            字們 = 句.split()
            起 = next((k for k, w in enumerate(字們) if _原形(re.sub('[^a-z]', '', w.lower())) == 動), None)
            if 起 is None:
                continue
            後半 = ' '.join(字們[起 + 1:])
            if re.search('(?i)\\btimes\\b|\\btwice\\b|\\bhalf\\b|\\b(?:more|fewer|less) than\\b|\\bas (?:many|much)\\b|\\bwho\\b|\\bwhich\\b', 句):
                return {}
            對到 = re.findall('(\\d+)\\s+(?:more\\s+)?((?:[a-z]+\\s+){0,2}?[a-z]+)(?=\\s+and\\b|[.,;]|$)', 後半)
            if len(對到) != len(re.findall('\\d+', 後半)):
                return {}
            for 數, 名 in 對到:
                名字 = 名.lower().split()
                名字 = [w for w in 名字 if w not in ('and', 'more')]
                if [_單(w) for w in 名字[-len(頭):]] == [_單(w) for w in 頭] and len(名字) >= len(頭):
                    總 += Fraction(數)
                    筆 += 1
        if not 筆:
            return {}
        return {'值': 總, '過程': [f'〔事實問句·合做量〕{問句}', f"→ {動} 的 {' '.join(頭)} {筆} 筆加總 {總}"]}
    try:
        R = 讀(敘述)
    except Exception:
        return {}
    if R['缺主幹'] or R.get('指代未定') or R.get('倒敘') or R.get('物未指') or (not R['關係']):
        return {}
    事 = [x for x in R['關係'] if not x.get('未實現') or x.get('問')]
    過程 = [f'〔事實問句·{法}〕{問句}']

    def 原文(詞):
        mm = list(re.finditer('(?i)\\b(?:the )?' + re.escape(詞) + 's?\\b', 敘述))
        return mm[-1].group(0) if mm else 詞

    def 移動們(誰):
        return [x for x in 事 if x['概念'] == '移動' and x['槽'].get('主') == 誰]

    def 字答(s):
        return {'值': None, '字答': s, '過程': 過程 + [f'→ {s}']}
    if 法 in ('在哪', '先去', '在不在'):
        誰 = m.group(1).lower()
        移 = 移動們(誰)
        if not 移 or any((x['槽'].get('不明') for x in 移)):
            return {}
        if any((x['概念'] == '移動' and (x['槽'].get('主') is None or x['槽'].get('主') in R['集合']) for x in 事)):
            return {}
        位 = 移[0 if 法 == '先去' else -1]['槽']['終點']
        if 法 == '先去' and len(移) < 2:
            return {}
        if 法 == '在不在':
            問位 = re.sub('^(?:the|a) ', '', m.group(2).strip().lower())
            return 字答('yes' if _單(問位) == _單(str(位)) else 'no')
        return 字答(原文(str(位)))
    if 法 == '物在哪':
        物 = _單(m.group(1).strip().lower().split()[-1])
        動們 = [x for x in 事 if x['概念'] in ('放入', '取出') and _單(str(x['槽'].get('物') or '').split()[-1] if x['槽'].get('物') else '') == 物]
        if not 動們 or 動們[-1]['概念'] != '放入':
            return {}
        位 = 動們[-1]['槽'].get('終點')
        if not 位 or 位 in R.get('人們', ()) or 位 in {x['槽'].get('主') for x in 事}:
            return {}
        return 字答(原文(re.sub('（.*', '', str(位))))
    if 法 == '誰多':
        比, 物, a, b = (m.group(1), m.group(2), m.group(3), m.group(4))
        值們 = []
        for p in (a, b):
            r = 解(f'{敘述} How many {物} does {p} have?')
            if not r or r.get('值') is None or r.get('拒'):
                return {}
            值們.append(r['值'])
        if 值們[0] == 值們[1]:
            return {}
        多 = a if 值們[0] > 值們[1] else b
        return 字答(多 if 比 == 'more' else b if 多 == a else a)
    if 法 == '誰給':
        物, 收 = (_單(m.group(1).strip().split()[-1]), m.group(2).lower())
        給們 = {x['槽'].get('給者') for x in 事 if x['概念'] == '移轉' and x['槽'].get('收者') == 收 and (_單(str(x['槽'].get('物') or 物)) == 物)}
        if len(給們) != 1 or None in 給們:
            return {}
        return 字答(原文(給們.pop()).capitalize())
    if 法 == '買什麼':
        誰 = m.group(1).lower()

        def 是買動詞(v):
            return any((_是(t, '吸附·買') for t in _原子(_原形(str(v or ''))))) if v else False
        物們 = {x['槽'].get('物') for x in 事 if x['槽'].get('主') == 誰 and (x['概念'] == '買' or (x['概念'] == '得' and 是買動詞(x.get('動'))))}
        if len(物們) != 1 or None in 物們:
            return {}
        物 = 物們.pop()
        寫法 = [w for w in re.findall('[A-Za-z]+', 敘述) if _單(w.lower()) == 物]
        return 字答(寫法[-1] if 寫法 else 物)
    if 法 == '事件量':
        物, 誰, 動 = (_單(m.group(1).strip().split()[-1]), re.sub('^the ', '', m.group(2).lower()), _原形(m.group(3).split()[0]))
        類 = _得類動詞.get(動) or _失類動詞.get(動) or ()
        總, 筆 = (Fraction(0), 0)
        for x in 事:
            槽 = x['槽']
            if _單(str(槽.get('物') or '')) != 物:
                continue
            中 = '收' in 類 and x['概念'] == '移轉' and (槽.get('收者') == 誰) or ('給' in 類 and x['概念'] == '移轉' and (槽.get('給者') == 誰)) or (x['概念'] in ('得', '失', '買') and 槽.get('主') == 誰 and (_原形(str(x.get('動') or '')) == 動))
            if not 中:
                continue
            if not isinstance(槽.get('量'), Fraction):
                return {}
            總 += 槽['量']
            筆 += 1
        if not 筆:
            return {}
        return {'值': 總, '過程': 過程 + [f'→ {筆} 筆加總 {總}']}
    return {}

def 解(q):
    import os
    if os.environ.get('吸附底層', '1') == '0':
        return None
    if (集事 := _集合事實題(q)) is not None:
        if 集事[2]:
            return {'值': Fraction(集事[0]), '規則定答': 集事[1], '過程': ['短句：（吸附底層）' + 集事[1]]}
        return {'值': Fraction(集事[0]), '過程': ['短句：（吸附底層）' + 集事[1]]}
    for 題型 in (_排隊順位題, _百分比改價, _全賣收入, _分裝取整, _倒推起始, _買賣利潤, _比例分配, _淨速率):
        if (排 := 題型(q)) is not None:
            return {'值': Fraction(排[0]), '過程': ['短句：（吸附底層）' + 排[1]]}
    if _開關('吸附_事實問句'):
        try:
            事實答 = _事實問句(q)
        except Exception:
            事實答 = None
        if 事實答 is not None:
            return 事實答 or None
    try:
        r = 讀(q)
    except Exception:
        return None
    關們, 集 = (r['關係'], r['集合'])

    def 拒(因):
        return {'拒': 因, '過程': ['短句：（吸附底層）' + 因], '吸附過程': r['過程']}
    if r.get('指代未定'):
        return 拒(f"〔指代未定〕{r['指代未定']}")
    if r.get('倒敘'):
        return 拒(f"〔倒敘〕{r['倒敘']}：事件時序倒過來，帳排不出先後")
    if r.get('異質'):
        return 拒(f"〔和·異質〕{r['異質']}（述語要的角色不是每個成員都合格，不能綁成一組）")
    if r.get('未知數') and 關們 and 關們[-1].get('問'):
        問主0 = 關們[-1]['槽'].get('主')
        if 問主0 is None or 問主0 in 集 or _單(str(問主0).split()[-1]) in r['未知數'].lower():
            return 拒(f"〔未知數〕〔人數未知〕{r['未知數']}")
    if r.get('物未指') and 關們 and 關們[-1].get('問'):
        return 拒(f"〔物未指〕{r['物未指']}")
    if (交集未知原因 := _問聯集但交集沒交代(q)) is not None:
        return 拒(f'〔交集未知〕{交集未知原因}')
    if r['缺主幹'] and (not r.get('整題層缺')) and r.get('讀不出的句號') and _開關('吸附_舊路補句'):
        補 = _舊路補句(q, r)
        if isinstance(補, str):
            return 拒(補)
        if 補 is not None:
            關們 = 補
            r = dict(r, 缺主幹=False, 關係=補)
    if r['缺主幹'] or not 關們 or (not 關們[-1].get('問')):
        return None
    問, 事 = (關們[-1], 關們[:-1])
    if any((x.get('問') for x in 事)):
        return None
    問句原文 = _問句時點正規(([x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x.strip()] or [''])[-1])
    if 問['概念'] in ('得', '失', '移轉', '放入', '取出', '買') and (not 問.get('每')):
        return None
    問句指的事件時點 = None
    if re.search('(?i)\\b(?:after|before|at the end of|by the end of)\\b', 問句原文) and (not any((m[0] in ('起始時', '時段') for m in 問.get('修飾', [])))):
        問句指的事件時點 = _問句指的事件時點(問句原文, 事, 問['槽'].get('主'))
        if 問句指的事件時點 == '序數超出' and _開關('吸附_序數超出拒'):
            return 拒(f'〔序數超出〕問句問的那一次變動不存在（{問句原文[:70]}）')
        if not isinstance(問句指的事件時點, (int, tuple)):
            return None
    if _開關('吸附_時序倒置拒'):
        句文們 = [x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x.strip()]

        def 有時框(k):
            m0 = re.fullmatch('句(\\d+)', str(k.get('來源') or ''))
            t = 句文們[int(m0.group(1))] if m0 and int(m0.group(1)) < len(句文們) else ''
            return bool(re.search('(?i)\\b(?:before|after|when|while|at first|originally|initially|in the beginning)\\b', t))
        for i, k in enumerate(事):
            if k['概念'] == '擁有' and isinstance(k['槽'].get('量'), Fraction) and (str(k.get('動') or '').lower() in ('had', 'owned', 'held', 'kept', 'possessed')) and (not any((m[0] in ('時間', '倒敘', '起始時') for m in k.get('修飾', [])))) and (not 有時框(k)):
                h0, x0 = (k['槽'].get('主'), k['槽'].get('物'))
                if any((e['概念'] not in ('擁有', '裝', '比', '部分', '種類定義', '每份', '單價') and h0 in [v for kk, v in e['槽'].items() if kk in ('主', '給者', '收者')] and _同物(e['槽'].get('物'), x0) for e in 事[:i])):
                    return 拒(f"〔時序倒置〕{h0} had {k['槽']['量']} {x0} 寫在 {h0} 的事件之後，原本／之後哪個先沒交代")
    問時 = {m[1].lower() for m in 問.get('修飾', []) if m[0] == '時間' and m[1].lower() not in ('then', 'later', 'now', 'finally', 'next')}
    事時 = {m[1].lower() for k in 事 for m in k.get('修飾', []) if m[0] == '時間' and m[1].lower() not in ('then', 'later', 'now', 'finally', 'next', 'after that', 'afterward', 'afterwards', 'originally', 'initially', 'at first')}
    問段 = {m[1] for m in 問.get('修飾', []) if m[0] == '時段'}
    事段 = {m[1] for k in 事 for m in k.get('修飾', []) if m[0] == '時段'}
    事段字 = {m[2] for k in 事 for m in k.get('修飾', []) if m[0] == '時段'}
    用段 = len(問段) == 1 and 問段 <= 事段 and (事時 - 事段字 == set()) and (len(問時) == 1)
    if 問時 and len(事時) >= 2 and (not 用段):
        return None
    問起始 = any((m[0] == '起始時' for m in 問.get('修飾', [])))
    代化 = _代號化(關們, 集, r.get('人們'))
    if 代化 is None:
        return None
    關們, 集, 代號表 = 代化
    問, 事 = (關們[-1], 關們[:-1])

    def 原(h):
        return 代號表[h]['原字'] if h in 代號表 else h
    if _開關('吸附_計畫時點不明讓位') and (not any((m[0] == '未來時' for m in 問.get('修飾', [])))):
        現在意圖 = {'will', 'plans to', 'plan to', 'is going to', 'are going to', 'am going to', 'intends to', 'intend to', 'means to', 'is about to', 'are about to', 'promises to', 'promise to', 'expects to', 'expect to', 'is supposed to', 'are supposed to', 'wants to', 'want to', 'hopes to', 'hope to'}
        句文們0 = [x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x.strip()]
        問現在 = re.search('(?i)\\b(?:right now|currently|at the moment|at present|at this moment|now)\\b', 問句原文) and (not re.search('(?i)\\b(?:after|once|when)\\b', 問句原文))
        問物0 = 問['槽'].get('物') or ''
        問主0 = 問['槽'].get('主') or 問['槽'].get('終點')
        for k in 事:
            詞 = {str(m[1]).lower() for m in k.get('修飾', []) if m[0] == '未實現'}
            if not k.get('未實現') or not 詞 & 現在意圖:
                continue
            m0 = re.fullmatch('句(\\d+)', str(k.get('來源') or ''))
            if m0 and int(m0.group(1)) < len(句文們0) and re.search('(?i)\\bbut\\b|\\binstead\\b|\\bchanged (?:his|her|their) mind\\b', 句文們0[int(m0.group(1))]):
                continue
            碰 = {v for kk, v in k['槽'].items() if kk in _帳主槽}
            if 問主0 in 碰 and _同物(k['槽'].get('物') or 問物0, 問物0) and (not 問現在):
                return None
    起帳 = [None]
    帳, 說 = ({}, [])
    合 = {}
    部分們 = []
    種類 = {}
    try:
        import 集合表 as _集
        for n in _集.建(q).節點.values():
            if n['型別'] == '物品' and n['屬'].get('容器') and (len(n['成員']) >= 2):
                種類.setdefault(next((代 for 代, d in 代號表.items() if str(d['原字']).lower() == n['屬']['容器'].lower()), n['屬']['容器'].lower()), []).append({'成員': [_單(m) for m in n['成員']], '總': _單(n['屬']['總']) if n['屬'].get('總') else None})
    except Exception:
        種類 = {}
    問未來 = any((m[0] == '未來時' for m in 問.get('修飾', [])))
    問主 = 問['槽'].get('主') or 問['槽'].get('終點')

    def 取(h, x):
        if h is None:
            return None
        if (h, x) in 帳:
            return (帳[h, x], x)
        中 = [(v, x2) for (h2, x2), v in 帳.items() if h2 == h and _同物(x2, x)]
        if len(中) == 1:
            return 中[0]
        if len(中) > 1:
            分[0].add((h, x))
        return None

    def 種類總(C, P):
        if P['總'] and 取(C, P['總']):
            return 取(C, P['總'])
        候 = [(v, x2) for (h2, x2), v in 帳.items() if h2 == C and (not any((_同物(x2, m) for m in P['成員'])))]
        return 候[0] if len(候) == 1 else None

    def 推(h, x):
        if 取(h, x):
            return 取(h, x)[0]
        for P in 種類.get(h, []):
            if not any((_同物(m, x) for m in P['成員'])):
                continue
            總 = 種類總(h, P)
            他 = [取(h, m) for m in P['成員'] if not _同物(m, x)]
            if 總 and all(他):
                v = 總[0] - sum((a for a, _ in 他))
                帳[h, x] = v
                說.append(f"〔種類集合〕{h}.{總[1]}＝{總[0]}（{'＋'.join(P['成員'])}）→ {h}.{x}＝{v}")
                return v
        for ID, d in 集.items():
            m = d['成員']
            if h in m and ID in 合 and any((_同物(x2, x) for x2 in 合[ID])):
                總 = next((v for x2, v in 合[ID].items() if _同物(x2, x)))
                他 = [取(e, x) for e in m if e != h]
                if all(他):
                    v = 總 - sum((a for a, _ in 他))
                    帳[h, x] = v
                    說.append(f"〔集合 {ID}〕查表：{ID}（{'＋'.join(m)}）.{x}＝{總} → {h}＝{v}")
                    return v
        return None

    def 預屬(h):
        return None if h in 容器們 or h in 種類 else h

    def 屬取(h, x):
        r0 = 取(h, x)
        if not r0:
            return {}
        v, k = r0
        c = dict(屬.get((h, k), {}))
        差 = v - sum(c.values())
        if 差 > 0:
            c[預屬(h)] = c.get(預屬(h), 0) + 差
        elif 差 < 0:
            c = 屬拿(c, -差, h)[0]
        屬[h, k] = c
        return c

    def 屬拿(c, n, h):
        剩, 走 = (dict(c), {})
        for o in sorted(剩, key=lambda o: (o != h, o is not None, str(o))):
            if n <= 0:
                break
            t = min(剩[o], n)
            if t > 0:
                剩[o] -= t
                走[o] = 走.get(o, 0) + t
                n -= t
        if n > 0:
            走[None] = 走.get(None, 0) + n
        return ({o: q for o, q in 剩.items() if q}, 走)

    def 改(h, x, d, 屬來=None):
        v = 推(h, x)
        if v is None:
            return False
        k = 取(h, x)[1]
        c = 屬取(h, x)
        if d < 0:
            c, 上次出[0] = 屬拿(c, -d, h)
        else:
            for o, q in (屬來 or {預屬(h): d}).items():
                c[o] = c.get(o, 0) + q
        帳[h, k] = v + d
        屬[h, k] = c
        for P in 種類.get(h, []):
            if any((_同物(m, x) for m in P['成員'])) and 種類總(h, P):
                總 = 種類總(h, P)
                帳[h, 總[1]] = 總[0] + d
        if v + d < 0:
            說.append(f'矛盾：{h}.{k} 變成 {v + d}（拿出比有的多）')
            矛盾[0] = True
        return True
    涉及, 借們, 每份們, 矛盾, 空起, 事件量們 = (set(), {}, [], [False], set(), [])
    分 = [set()]
    屬 = {}
    上次出 = [{}]
    人位, 不明位 = ({}, set())
    均分們 = []
    原到代 = {str(d['原字']): 代 for 代, d in 代號表.items()}
    面 = {原到代.get(S, S): 原到代.get(p, p) for S, p in (r.get('面們') or {}).items()}
    挑過 = {}
    價表 = {}
    不明容 = set()
    取過人 = set()
    錢不明 = set()
    搬不明 = [None]
    容器們 = {k['槽'].get(s2) for k in 關們 for s2 in ('終點', '起點') if k['槽'].get(s2)} | {k['槽'].get('主') for k in 關們 if k['概念'] == '裝'}

    def 全部(h, x):
        誰們 = 集[h]['成員'] if h in 集 and 集[h]['成員'] else [h]
        if x is None:
            種 = {x2 for h2, x2 in 帳 if h2 in 誰們}
            if len(種) != 1:
                return None
            x = 種.pop()
        vs = [推(e, x) for e in 誰們]
        if any((v is None for v in vs)):
            return None
        for e in 誰們:
            帳[e, 取(e, x)[1]] = Fraction(0)
        說.append(f'全部（{h}，{x}）＝{sum(vs)} → {h} 歸零')
        return (sum(vs), x)

    def 代標(h, x, n, X):
        if not 取(h, x):
            return
        c = 屬取(h, x)
        剩, 走 = 屬拿(c, n, h)
        剩[X] = 剩.get(X, 0) + sum(走.values())
        屬[h, 取(h, x)[1]] = 剩
        代們.append((h, X, x))
        說.append(f'〔代拿〕{h} 拿著 {n} {x}，屬 {X}')
    代們, 待代 = ([], [None])
    段帳, 現段 = ({}, [None])
    剛取出的全部 = [None]
    事件前的帳 = {}
    for 事件序號, 關 in enumerate(事 + [None]):
        事件前的帳[事件序號] = dict(帳)
        if 待代[0]:
            代標(*待代[0])
            待代[0] = None
        段 = next((m[1] for m in 關.get('修飾', []) if m[0] == '時段'), None) if 關 is not None else '〔完〕'
        if 段 and 段 != 現段[0]:
            if 現段[0]:
                段帳[現段[0]] = dict(帳)
                說.append(f'〔時段〕{現段[0]} 結束 → 快照')
            現段[0] = 段
        if 關 is None:
            break
        if 關.get('代') and isinstance(關['槽'].get('量'), Fraction):
            h代 = 關['槽'].get('主')
            待代[0] = (h代, 關['槽'].get('物'), 關['槽']['量'], 關['代'])
        c, g = (關['概念'], 關['槽'])
        if 關.get('被動無主') and g.get('主') is None:
            持有者們 = {h2 for (h2, x2), v2 in 帳.items() if v2 is not None and _同物(x2, g.get('物') or '')}
            if len(持有者們) != 1:
                return None
            g = dict(g, 主=持有者們.pop())
            說.append(f"（被動事件沒寫誰 → 帳上唯一有 {g['物']} 的 {g['主']}）")
        for v in list(g.values()):
            if isinstance(v, str) and v in 集 and 集[v].get('餘') and (集[v]['基數'] is None):
                母 = 集[v]['頭']
                兄 = [d['基數'] for ID2, d in 集.items() if ID2 != v and d.get('頭') == 母 and (d.get('序', 0) < 集[v].get('序', 0)) and (d['基數'] is not None)]
                母數 = len(集[母]['成員']) or 集[母]['基數']
                if not 母數 or not 兄 or sum(兄) > 母數:
                    return None
                集[v]['基數'] = 母數 - sum(兄)
                說.append(f"〔部分集合〕{v}＝{母} 剩下的 {集[v]['基數']}")
        if 關['未實現'] and (not (關['未實現'] == '未來' and 問未來)):
            說.append(f'{c}（{g}）未實現 → 不動帳')
            continue
        if 起帳[0] is None and c not in ('擁有', '裝', '比', '部分', '種類定義', '每份'):
            起帳[0] = dict(帳)
        if 關.get('動概') and isinstance(g.get('量'), Fraction):
            做者 = g.get('主') or g.get('給者')
            if 關['每'] and 做者 in 集 and 集[做者]['成員']:
                for e in 集[做者]['成員']:
                    事件量們.append((e, set(關['動概']), g.get('物'), g['量']))
            else:
                倍數 = 集[做者]['基數'] or 0 if 關['每'] and 做者 in 集 else 1
                事件量們.append((做者, set(關['動概']), g.get('物'), g['量'] * 倍數))
        if c in ('失', '取出') and (not 取(g.get('主'), g.get('物'))) and (not (c == '取出' and g.get('起點'))):
            源 = {C for C, Ps in 種類.items() for P in Ps if any((_同物(m, g.get('物') or '') for m in P['成員']))} | {h2 for h2, x2 in 帳 if (h2 in 種類 or h2 in 容器們) and _同物(x2, g.get('物') or '')}
            if len(源) == 1 and g.get('主') not in 源 and (not any((_同物(x2, g.get('物') or '') for h2, x2 in 帳 if h2 not in 源))):
                C = 源.pop()
                說.append(f"（{g.get('主')} 沒有 {g.get('物')} 的帳；只在 {C} 裡 → 從 {C} 拿）")
                if not 改(C, g['物'], -g['量']):
                    return None
                if c == '取出' and g.get('主'):
                    取過人.add((g['主'], g['物']))
                    if 面.get(C) == g['主']:
                        帳[g['主'], g['物']] = (推(g['主'], g['物']) or 0) + g['量']
                continue
        if c in ('失', '倍變') and 問['概念'] == '擁有' and 取(問主, g.get('物')) and (g.get('主') is not None) and (g.get('主') != 問主) and (g.get('主') not in 集) and (not 取(g.get('主'), g.get('物'))):
            說.append(f"{c}（{g.get('主')}）沒起量、不是被問的人 → 不動帳")
            continue
        if c == '種類定義':
            if g['主'] not in 種類:
                return None
            continue
        if c == '部分':
            中 = [(C, m) for C, Ps in 種類.items() for P in Ps for m in P['成員'] if g['物'] and (m == g['屬'] + ' ' + g['物'] or (_同物(m, g['屬']) and (P['總'] is None or _同物(P['總'], g['物'])))) or (not g['物'] and _同物(m, g['屬']))]
            if len(中) == 1:
                帳[中[0]] = g['量']
                說.append(f"部分→種類（{中[0][0]}.{中[0][1]}＝{g['量']}）")
                continue
            if g['物'] is None:
                return None
            部分們.append(g)
            說.append(f"部分（{g['總']} 個 {g['物']} 裡 {g['量']} 個 {g['屬']}）")
            continue
        if c == '倍變':
            v = 推(g['主'], g['物'])
            if v is None:
                return None
            r倍 = 取(g['主'], g['物'])
            帳[g['主'], r倍[1] if r倍 else g['物']] = v * g['倍']
            說.append(f"倍變（{g['主']}，{g['物']} ×{g['倍']}）＝{v * g['倍']}")
            continue
        if c == '變換':
            v = 推(g['主'], g['物']) if g['乘'] else Fraction(0)
            if v is None:
                return None
            r變 = 取(g['主'], g['物'])
            帳[g['主'], r變[1] if r變 else g['物']] = g['乘'] * v + g['加']
            說.append(f"變換（{g['主']}，{g['物']}：{g['乘']}×{v}＋{g['加']}）＝{g['乘'] * v + g['加']}｜來源 {關.get('來源路')}")
            continue
        if isinstance(g.get('量'), str) and g['量'].startswith('份:'):
            源 = g.get('給者') if c == '移轉' else g.get('起點') if c == '取出' else g.get('主')
            x份 = g.get('物')
            if x份 is None and 源:
                種 = {x2 for h2, x2 in 帳 if h2 == 源}
                x份 = 種.pop() if len(種) == 1 else None
            v份 = 推(源, x份) if 源 and x份 else None
            if v份 is None:
                return None
            r份 = 取(源, x份)
            f份 = Fraction(g['量'][2:])
            g = dict(g, 量=v份 * f份, 物=r份[1] if r份 else x份)
            說.append(f'分數量（{源} 的 {x份} {v份} × {f份}＝{v份 * f份}）')
        if g.get('量') == '全部':
            源 = g.get('給者') if c == '移轉' else g.get('起點') if c == '取出' else g.get('主')
            if c == '放入' and 剛取出的全部[0] and (源 is None or not 取(源, g.get('物'))) and _同物(剛取出的全部[0][1], g.get('物') or 剛取出的全部[0][1]):
                r全 = (剛取出的全部[0][0], 剛取出的全部[0][1])
                說.append(f'放入的全部＝剛取出的 {r全[0]} {r全[1]}')
            else:
                r全 = 全部(源, g.get('物')) if 源 else None
            if r全 is None:
                return None
            g = dict(g, 量=r全[0], 物=r全[1], 已扣=True)
            剛取出的全部[0] = (r全[0], r全[1]) if c == '取出' else None
        if c == '移動':
            誰, L = (g['主'], g['終點'])
            if g.get('不明') or 誰 is None:
                不明位.add(L)
                說.append(f'移動（{誰}，到 {L}）人數未知')
                continue
            成 = 集[誰]['成員'] or [f'{誰}#{k}' for k in range(int(集[誰]['基數'] or 0))] if 誰 in 集 else [誰]
            if 誰 in 集 and 集[誰].get('頭') in 集 and (not 集[誰]['成員']):
                母 = 集[誰]['頭']
                母成 = 集[母]['成員'] or [f'{母}#{k}' for k in range(int(集[母]['基數'] or 0))]
                過 = 挑過.setdefault(母, [])
                可 = [m for m in 母成 if m not in 過]
                n = int(集[誰]['基數'] or 0)
                if not n or n > len(可) or len({人位.get(m) for m in 可}) > 1:
                    return None
                成 = 可[:n]
                過 += 成
                集[誰]['成員'] = 成
            if not 成:
                不明位.add(L)
                continue
            for m in 成:
                頭 = _單(str(原(m)).split('的')[-1].split('#')[0])
                類 = _所屬部件()[0].get(頭)
                種 = 'people' if 類 in (None, '人') or '#' in str(m) else 頭
                舊 = 人位.get(m)
                if 舊 == L:
                    continue
                if 舊 is not None and 帳.get((舊, 種)):
                    帳[舊, 種] -= 1
                帳[L, 種] = 帳.get((L, 種), 0) + 1
                人位[m] = L
            說.append(f"移動（{誰}，到 {L}）→ {L}.people＝{帳.get((L, 'people'))}")
            continue
        if c == '單價':
            價表[g['物']] = g['價']
            說.append(f"單價（{g['物']}＝{g['價']} dollar）")
            continue
        if c == '得' and '吸附·買' in 關.get('動概', ()) and (推(g['主'], 'dollar') is not None):
            價 = next((v for k, v in 價表.items() if _同物(k, g['物'] or '')), None)
            if 價 is not None:
                改(g['主'], 'dollar', -g['量'] * 價)
                說.append(f"買（{g['主']}，{g['量']} {g['物']} × 單價 {價}）→ dollar −{g['量'] * 價}")
            else:
                錢不明.add(g['主'])
        if c == '每份':
            每份們.append(g)
            說.append(f"每份（每個 {g['類']}：{g['量']} {g['物']}）")
            continue
        if c not in ('擁有', '裝', '比'):
            涉及.update((v for k, v in g.items() if k in ('主', '給者', '收者', '終點', '起點') and v))
        if g.get('無處'):
            候 = {C for C, Ps in 種類.items() for P in Ps if any((_同物(m, g['物']) for m in P['成員']))}
            if len(候) != 1:
                return None
            g = dict(g, 主=候.pop())
            del g['無處']
            說.append(f"（There are … 沒說在哪 → {g['主']}）")
        if c == '擁有' and 關['合計'] and (g['主'] not in 集):
            return None
        if c in ('擁有', '裝'):
            h, x, n = (g['主'], g['物'], g['量'])
            if h in 涉及 and (not 取(h, x)):
                return None
            if h in 集 and 關['每']:
                d = 集[h]
                if d['成員']:
                    for e in d['成員']:
                        帳[e, x] = n
                    說.append(f"每（{h}：{'、'.join(d['成員'])}）各 {n} {x}")
                else:
                    帳[h, x] = n * d['基數']
                    說.append(f"每（{h}，{d['基數']} 個）× {n} → {h}.{x}＝{帳[h, x]}")
                continue
            if h in 集 and 集[h]['成員']:
                合.setdefault(h, {})[x] = n
                說.append(f'{c}（{h}，{n} {x}，合計）')
                vs0 = [取(e, x) for e in 集[h]['成員']]
                if all(vs0) and sum((a for a, _ in vs0)) != n:
                    說.append(f'矛盾：{h}.{x}＝{n} ≠ Σ成員 {sum((a for a, _ in vs0))}')
                    矛盾[0] = True
                for e in 集[h]['成員']:
                    if not 取(e, x):
                        推(e, x)
                continue
            if 取(h, x) and 關.get('代'):
                改(h, x, n)
                說.append(f'{c}·代拿（{h} 手上多 {n} {x}）')
                continue
            if 取(h, x):
                if 取(h, x)[0] != n:
                    return None
                continue
            帳[h, x] = n
            說.append(f'{c}（{h}，{n} {x}）@t0')
            for ID, d in 集.items():
                vs = [取(e, x) for e in d['成員']]
                總 = next((v2 for x2, v2 in 合.get(ID, {}).items() if _同物(x2, x)), None)
                if h in d['成員'] and 總 is not None and all(vs) and (sum((a for a, _ in vs)) != 總):
                    說.append(f'矛盾：{ID}.{x}＝{總} ≠ Σ成員')
                    矛盾[0] = True
                if h in d['成員'] and 總 is not None:
                    for e in d['成員']:
                        if not 取(e, x):
                            推(e, x)
        elif c == '比':
            v = 推(g['基'], g['物'])
            if v is None:
                return None
            if g['主'] == g['基']:
                if not (關.get('動概') and any((n in ('吸附·得', '吸附·流動') for n in 關['動概']))) or 關.get('動', '').lower() in ('has', 'have', 'had', 'owns', 'holds'):
                    return None
                加 = v + g['差'] if '差' in g else v * g['倍']
                帳[g['主'], g['物']] = v + 加
                說.append(f"自比（{g['主']} 再得 {加}，原本 {v}）＝{v + 加}")
                continue
            帳[g['主'], g['物']] = v + g['差'] if '差' in g else v * g['倍']
            說.append(f"比（{g['主']}＝{g['基']} {('＋' + str(g['差']) if '差' in g else '×' + str(g['倍']))}）＝{帳[g['主'], g['物']]}")
        elif c in ('放入', '取出'):
            C = g.get('終點') if c == '放入' else g.get('起點')
            if C is None and c == '取出':
                候 = {h2 for h2, x2 in 帳 if (h2 in 容器們 or h2 in 種類) and _同物(x2, g['物'] or '')}
                if len(候) == 1:
                    C = 候.pop()
                    說.append(f"（取出沒說從哪 → 唯一裝 {g['物']} 的 {C}）")
                elif not 候 and g.get('主') and 取(g['主'], g['物']):
                    說.append(f"取出（{g['主']} 從自己的 {g['物']} 拿 {g['量']} 到手上，持有不變）")
                    continue
                elif len(候) >= 2 and _開關('吸附_來源未指拒') and (not (g.get('主') and 取(g['主'], g['物']))):
                    return 拒(f"〔來源未指〕{g.get('主')} 拿 {g['量']} {g['物']}，{'、'.join(sorted(map(str, 候)))} 都有，沒說從哪個拿")
            if C is None:
                return None
            if C in 集:
                return None
            n = g['量']
            主 = g.get('主')
            if c == '取出' and 主:
                取過人.add((主, g['物']))
                if 面.get(C) == 主 and (not 取(主, g['物'])):
                    帳[主, g['物']] = 0
            if 關['每'] and 主 in 集:
                n = n * (len(集[主]['成員']) or 集[主]['基數'])
                說.append(f"每（{主}，{len(集[主]['成員']) or 集[主]['基數']} 個）× {g['量']} → {n}")
            if c == '放入':
                組 = 屬拿(屬取(主, g['物']), n, 主)[1] if 主 and 取(主, g['物']) and (not g.get('已扣')) else {預屬(主) if g.get('已扣') and 主 else None: n}
            if c == '取出' and g.get('已扣'):
                說.append(f"取出（{C} 的 {g['物']} 全部 {n}，上面〔全部〕已歸零）")
            elif not 改(C, g['物'], n if c == '放入' else -n, 屬來=組 if c == '放入' else None):
                if c == '放入' and 推(C, g['物']) is None and (not any((h2 == C for h2, _x in 帳))):
                    帳[C, g['物']] = n
                    屬[C, g['物']] = 組
                    空起.add(C)
                elif c == '取出' and 推(C, g['物']) is None and (not any((h2 == C for h2, _x in 帳))) and g.get('主') and 取(g['主'], g['物']):
                    不明容.add(C)
                    說.append(f"（{C} 起量沒說 → 只記 {g['主']} 手上 +{n}）")
                elif c == '取出' and 推(C, g['物']) is None and (not any((h2 == C for h2, _x in 帳))) and (問主 != C) and (not g.get('主')):
                    不明容.add(C)
                    搬不明[0] = (g['物'], n)
                    說.append(f'（{C} 起量沒說、搬出 {n} → {C} 算不出）')
                    continue
                else:
                    return None
            if c == '放入' and 搬不明[0] == (g['物'], n):
                不明容.add(C)
                搬不明[0] = None
                說.append(f'（{C} 收到的是從算不出的容器搬來的 → {C} 也算不出）')
            if g.get('主') and 取(g['主'], g['物']) and (not (g.get('已扣') and c == '放入')):
                改(g['主'], g['物'], -n if c == '放入' else n, 屬來=上次出[0] if c == '取出' else None)
            elif c == '取出' and g.get('主') and (預屬(g['主']) == g['主']) and (g['主'] not in 集) and any((h2 == g['主'] for h2, _x in 帳)):
                帳[g['主'], g['物']] = n
                屬[g['主'], g['物']] = dict(上次出[0])
            說.append(f"{c}（{C}，{g['量']} {g['物']}）→ {C}.{g['物']}＝{推(C, g['物'])}")
        elif c == '均分':
            a, b, x, n = (g['給者'], g['收者'], g['物'], g['量'])
            if x is None:
                候 = [(x2, v2) for (h2, x2), v2 in 帳.items() if h2 == a and v2]
                if len(候) != 1:
                    return None
                x, n = 候[0]
                if n is None:
                    return None
            k = len(集[b]['成員']) or 集[b]['基數']
            if not k:
                return 拒(f'〔未知數〕{b} 人數沒說，不能均分')
            每 = Fraction(n) / k
            if 取(a, x):
                改(a, x, -n)
            for e in 集[b]['成員']:
                if 取(e, x):
                    改(e, x, 每)
            均分們.append({'群': b, '頭': 集[b].get('頭'), '物': x, '每': 每})
            說.append(f'均分（給者 {a}，{b} {k} 人，{n} {x}）→ 每人 {每}')
        elif c == '移轉':
            a, b, x, n = (g['給者'], g['收者'], g['物'], g['量'])
            if 關['每'] and (b in 集 or a in 集):
                群 = b if b in 集 else a
                成 = 集[群]['成員']
                k = len(成) or 集[群]['基數']
                if not 成:
                    return None
                for e in 成:
                    if not 改(e, x, n if 群 == b else -n) and 群 == b:
                        pass
                ok = 改(a, x, -n * k) if 群 == b else 改(b, x, n * k)
                if not ok and (not all((取(e, x) for e in 成))):
                    return None
                說.append(f"移轉·每（{('給者 ' + str(a) if 群 == b else '收者 ' + str(b))}，{群} 每人 {n}，共 {n * k} {x}）")
                continue
            上次出[0] = {a: n}
            ok_a = 改(a, x, -n) if a and (not g.get('已扣')) else bool(g.get('已扣'))
            ok_b = 改(b, x, n, 屬來=上次出[0] if 關.get('借出') else None) if b else False
            if not ok_a and (not ok_b):
                if 問主 is None or 問主 in (a, b) or 問主 in 集 or (not a) or (not b) or ((a, x) not in 取過人):
                    return None
                不明容.update({a, b})
                說.append(f'（移轉 {a}→{b} 兩邊都沒起量 → 記成算不出）')
                continue
            if 關.get('借出') and (not ok_b):
                借們[a, x] = 借們.get((a, x), 0) + n
            說.append(f"{('借出' if 關.get('借出') else '移轉')}（給者 {a}，收者 {b}，{n} {x}）")
        elif c in ('得', '失'):
            h, x, n = (g['主'], g['物'], g['量'])
            if h is None:
                候 = {h2 for h2, x2 in 帳 if _同物(x2, x)}
                if len(候) != 1:
                    return None
                h = 候.pop()
                說.append(f'（主詞沒讀出 → 帳上唯一有 {x} 的 {h}）')
            if h in 集 and 關['每']:
                d = 集[h]
                if d['成員']:
                    for e in d['成員']:
                        if c == '得' or 推(e, x) is not None:
                            帳[e, x] = (推(e, x) or 0) + (n if c == '得' else -n)
                elif d.get('頭') in 集 and 推(h, x) is None and (推(d['頭'], x) is not None) and d['基數']:
                    帳[d['頭'], x] = 推(d['頭'], x) + n * d['基數'] * (1 if c == '得' else -1)
                    說.append(f"〔部分集合〕{h}（{d['頭']} 裡 {d['基數']} 個）每個 {('+' if c == '得' else '−')}{n} → {d['頭']}.{x}＝{帳[d['頭'], x]}")
                elif c == '得' or 推(h, x) is not None:
                    帳[h, x] = (推(h, x) or 0) + n * d['基數'] * (1 if c == '得' else -1)
                continue
            if not 改(h, x, n if c == '得' else -n):
                if c == '失' and 問['概念'] == '事件量問':
                    continue
                if c == '得' and any((h in d['成員'] and any((_同物(x2, x) for x2 in 合.get(ID, {}))) for ID, d in 集.items())):
                    return 拒(f'〔集合〕{h} 的起量是合計的一部分、沒說，不能從 0 起')
                if c == '得':
                    帳[h, x] = n
                    空起.add(h)
                else:
                    return None
            說.append(f'{c}（{h}，{n} {x}）')
        elif c in ('買', '賣'):
            h, x, n, p = (g['主'], g['物'], g['量'], g['單價'])
            s = 1 if c == '買' else -1
            if not 改(h, 'dollar', -s * n * p) and c == '買' and (問主 == h) and _同物('dollar', 問['槽'].get('物') or ''):
                return None
            if 矛盾[0]:
                return 拒(f'〔守恆〕{h} 買 {n} 個 {x} 要 {n * p}，錢不夠（帳變負）')
            if not 改(h, x, s * n):
                if c == '買':
                    帳[h, x] = n
                elif 問主 == h and _同物(x, 問['槽'].get('物') or ''):
                    return None
                else:
                    說.append(f'（{h} 的 {x} 沒起量，賣出只記錢）')
                    continue
            說.append(f"{c}（{h}，{n} {x}，單價 {p}）→ {x}＝{推(h, x)}、dollar＝{推(h, 'dollar')}")
        else:
            return None
    if 問起始 and 起帳[0] is not None:
        帳.clear()
        帳.update(起帳[0])
        說.append('問〔起始時〕→ 回到 t0 的帳')
    elif isinstance(問句指的事件時點, tuple):
        if 問句指的事件時點[1] not in 段帳:
            return None
        帳.clear()
        帳.update(段帳[問句指的事件時點[1]])
        說.append(f'問〔時段〕{問句指的事件時點[1]} 結束時的帳')
    elif 問句指的事件時點 is not None:
        帳.clear()
        帳.update(事件前的帳[問句指的事件時點])
        說.append(f'問〔事件時點〕→ 第 {問句指的事件時點} 筆事件處理前的帳')
    elif 用段:
        段0 = next(iter(問段))
        if 段0 not in 段帳:
            return None
        帳.clear()
        帳.update(段帳[段0])
        說.append(f'問〔時段〕{段0} → 讀那個時點的快照')
    g = 問['槽']
    x = g.get('物')
    h = g.get('主') or g.get('終點')
    if x is None or g.get('量', 0) is not None:
        return None
    if h in 不明容 or (h in 錢不明 and _同物(x or '', 'dollar')):
        return None
    if h in 不明位 or (h is None and 不明位):
        return 拒(f"〔未知數〕有一群人數沒說的人去了 {h or '那裡'}")
    if (h, 'people') in 帳 and (not 取(h, x)) and ('吸附·常用集體' in _詞典().get((x,), []) or _所屬部件()[0].get(_單(str(x))) == '人'):
        x = 'people'
    if 矛盾[0]:
        return 拒('〔守恆〕帳變負或合計與成員對不上：' + next((t for t in reversed(說) if t.startswith('矛盾')), ''))
    碰 = {v for 關2 in 關們[len(關們) - 1:] + [k for k in 事 if k['概念'] not in ('擁有', '裝')] for kk, v in 關2['槽'].items() if kk in ('主', '給者', '收者', '終點', '起點', '基') and isinstance(v, str)}
    碰 |= {e for ID in list(碰) if ID in 集 for e in 集[ID]['成員']} | {ID for ID, d in 集.items() if set(d['成員']) & 碰}
    for k in 事:
        h0 = k['槽'].get('主')
        if k['概念'] in ('擁有', '裝') and isinstance(h0, str) and (h0 not in 碰) and k['槽'].get('物') and _同物(k['槽']['物'], x):
            if any((h0.startswith(c2 + ' ') or c2.startswith(h0 + ' ') for c2 in 碰)) or h in 空起:
                說.append(f'拒：{h0} 的起量沒用到')
                return None
    份 = next((p for p in 每份們 if h and _單(str(原(h)).split()[-1]) == p['類'] and _同物(p['物'], x)), None)
    均 = [p for p in 均分們 if _同物(p['物'], x) and (h == p['群'] or (h and p['頭'] and (_單(str(原(h)).split()[-1]) == _單(p['頭']))))] if 問.get('每') else []
    if 均:
        if len(均) != 1:
            return None
        v = 均[0]['每']
        說.append(f"問每人（{均[0]['群']}）＝{v}")
    elif 問['概念'] == '事件量問':
        誰 = {h} | (set(集[h]['成員']) if h in 集 else set())
        中 = [(a, n) for a, 概, x2, n in 事件量們 if a in 誰 and 概 & set(問['動概']) and (x is None or x2 is None or _同物(x2, x))]
        if not 中:
            return None
        v = sum((n for _, n in 中))
        說.append(f"事件量問（{h}，{問['動']}）＝" + '＋'.join((str(n) for _, n in 中)))
    elif 問['概念'] == '差問':
        a2, b2 = (推(g['主'], x), 推(g['基'], x))
        if a2 is None or b2 is None or g['主'] in 不明容 or (g['基'] in 不明容):
            return None
        v = a2 - b2 if g['向'] == '多' else b2 - a2
        if v < 0:
            return None
        說.append(f"差問（{g['主']} {a2} {('−' if g['向'] == '多' else '比')} {g['基']} {b2}）＝{v}")
    elif 問['概念'] == '部分問':
        p = next((p for p in 部分們 if _同物(p['物'], x)), None)
        if p is None or p['屬'] != g['屬'] or (g.get('不') and p['總'] is None):
            return None
        v = p['總'] - p['量'] if g.get('不') else p['量']
        說.append(f"部分問（{x}，{('不是' if g.get('不') else '是')} {g['屬']}）")
    elif 份:
        數們 = [v2 for (h2, x2), v2 in 帳.items() if _單(x2.split()[-1]) == 份['類']]
        if not 數們 and h and (_單(str(原(h)).split()[-1]) == 份['類']) and 份.get('部件'):
            數們 = [Fraction(1)]
        if len(數們) != 1:
            return None
        v = 數們[0] * 份['量']
        說.append(f"每份 {份['量']} {份['物']} × {數們[0]} 個 {份['類']} ＝ {v}")
    elif h in 集:
        d = 集[h]
        v = 推(h, x)
        if v is None and d['成員']:
            vs = [推(e, x) for e in d['成員']]
            v = sum(vs) if all((v2 is not None for v2 in vs)) else None
        if v is None and h in 合:
            v = next((v2 for x2, v2 in 合[h].items() if _同物(x2, x)), None)
    elif h is None:
        候 = [v for (h2, x2), v in 帳.items() if _同物(x2, x) and (not (h2 in 集 and 集[h2]['成員']))]
        v = 候[0] if len(候) == 1 else sum(候) if 候 and 問.get('合計') else None
    else:
        v = 推(h, x)
        種們 = [(x2, v2) for (h2, x2), v2 in 帳.items() if h2 == h and _同物(x2, x) and (x2 != x)]
        if v is None and len(種們) >= 2:
            v = sum((v2 for _, v2 in 種們))
            說.append(f'問統稱 {x}：' + '＋'.join((f'{x2} {v2}' for x2, v2 in 種們)))
        面位 = [S for S, p in 面.items() if p == h and 推(S, x) is not None]
        if 面位 and (not 問.get('動', '').startswith('own')):
            v = (v or 0) + sum((推(S, x) for S in 面位))
            說.append(f'〔面〕{h} 名下位置：' + '＋'.join((f'{S} {推(S, x)}' for S in 面位)))
        鏈 = [C for C in 容器們 | set(種類) if isinstance(C, str) and C != h and 取(h, 原(C)) and (取(h, 原(C))[0] > 0)]
        if 問.get('動', '').startswith('own'):
            位們 = [h] + 鏈
            if any((屬取(p, x).get(None) for p in 位們 if 取(p, x))):
                return 拒(f'〔所屬未定〕{h} 手上／{h} 的容器裡有沒說是誰的 {x}（容器不傳所屬）')
            所 = [(h2, 屬取(h2, x2).get(h, 0)) for h2, x2 in list(帳) if _同物(x2, x) and 屬取(h2, x2).get(h)]
            if 借們.get((h, x)):
                所.append(('借出（收者沒帳）', 借們[h, x]))
            if 所:
                v = sum((q for _, q in 所))
                說.append(f'問 own（所屬＝{h}）：' + '＋'.join((f'{h2} 那裡 {q}' for h2, q in 所)))
        elif any((h in (a, b) and _同物(x2, x) for a, b, x2 in 代們)):
            手 = v or 0
            有 = sum((屬取(h2, x2).get(h, 0) for h2, x2 in list(帳) if _同物(x2, x)))
            if 手 != 有:
                return 拒(f'〔持有≠所屬〕{h} 手上 {手}、屬於 {h} 的 {有}（有替人拿的，have 兩讀不同，爭議）')
        elif 鏈:
            手 = v or 0
            沿 = 手 + sum((推(C, x) or 0 for C in 鏈))
            if 沿 != 手:
                return 拒(f"〔持有範圍未定〕{h} 手上 {手}；連 {'、'.join(鏈)} 裡的算 {沿}（兩讀不同，爭議）")
    if v is None and any((h in d['成員'] and any((_同物(x2, x) for x2 in 合.get(ID, {}))) for ID, d in 集.items())):
        return 拒(f'〔集合〕只知道合計、{h} 自己的量沒說（其他成員也推不出）')
    if v is None and _os.environ.get('吸附_收到未知起量拒', '1') != '0' and isinstance(h, str) and (h not in 集) and any((k['概念'] == '移轉' and k['槽'].get('收者') == h and _同物(k['槽'].get('物'), x) for k in 事)) and (not any((k['槽'].get('主') == h for k in 事 if k['概念'] in ('擁有', '裝')))):
        return 拒(f'〔未知數〕{h} 原本有多少 {x} 沒說，只知道收到（Ivy allocates 6 pens to Tom → Tom 有幾枝不知道；協調者 12-14）')
    if v is None or v < 0:
        return None
    說.append(f'問（{h}，{x}，?）＝{v}')
    return {'值': v, '過程': ['短句：（吸附底層）' + '；'.join(說), f'答：{v}'] + _代號表說明(代號表), '吸附過程': r['過程'], '未讀': r['未讀'], '代號表': 代號表}
