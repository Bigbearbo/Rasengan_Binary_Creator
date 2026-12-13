# -*- coding: utf-8 -*-
import re
import copy
from . import 說 as _說
import sys as _sys
_集合差讓位 = '--不要A3集合差讓位' not in _sys.argv
_集合不收比率 = '--不要A1集合比率' not in _sys.argv
_集合時點對齊 = '--不要A1二一集合時點' not in _sys.argv
_子集百分比 = '--不要A1二二子集百分比' not in _sys.argv
_份額方程 = '--不要A1二二份額方程' not in _sys.argv
_比較標籤差 = '--不要A1二三比較標籤差' not in _sys.argv
_差標開 = '--不要A1二四差標籤' not in _sys.argv
_移除類事件 = '--不要A1二四移除類事件' not in _sys.argv
_移除標 = {'sold', 'sell', 'selling', 'gave away', 'given away', 'give away', 'giving away', 'ate', 'eaten', 'eat', 'eating', 'lost', 'lose', 'losing', 'used', 'use', 'using', 'spent', 'spend', 'spending', 'thrown away', 'threw away', 'throw away', 'discarded', 'donated', 'donate', 'broken', 'broke', 'gave', 'given', 'give', 'gave out', 'given out', 'handed out', 'sold out', 'removed', 'taken', 'took', 'took away', 'taken away', 'drank', 'drunk', 'wasted', 'consumed', 'used up', 'eaten up'}
_全量減剩下 = '--不要A1二五全量減剩下' not in _sys.argv
_全量當起始 = '--不要A1二五全量當起始' not in _sys.argv
_總除每份 = '--不要A1二六總除每份' not in _sys.argv
_集合補成員 = '--不要A1二六集合補成員' not in _sys.argv
_比較含合計 = '--不要A1二六比較含合計' not in _sys.argv
_否帳不加總 = '--不要A1二六否帳不加總' not in _sys.argv
_起減末事件 = '--不要A1二七起減末事件' not in _sys.argv
_單位多行總除 = '--不要A1二七單位多行總除' not in _sys.argv
_採摘標 = {'pick', 'picked', 'picking', 'plucked', 'harvested', 'cut', 'removed', 'took out', 'taken out', 'gave', 'given', 'give', 'giving'}
_集起標 = {'起', 'start', 'before', 'initially', 'initial', 'originally', 'beginning', 'at first', 'at the start', 'to begin with'}
_集末標 = {'left', 'remaining', 'remain', 'after', 'final', 'finally', '末', 'end', 'in the end', 'at the end'}

def _比率行(x2):
    謂 = str(x2.get('概念', '')).strip().lower()
    return any((w in 謂 for w in ('percent', 'ratio', 'fraction', '百分', '比率', '比例')))
_轉手非錢開 = '--不要A1轉手非錢' not in _sys.argv

def _轉手非錢(剛登):
    if not _轉手非錢開 or not 剛登 or str(剛登[1]).strip().lower() not in ('give', 'gave', 'send', 'sent', 'transfer', '移轉'):
        return False
    名 = [str(y).strip().lower() for y in 剛登[2] if isinstance(y, str)]
    return len(名) >= 3 and 名[2] not in _錢字
_事件未知接不上 = '--不要C漏給擋' not in _sys.argv
_每格主人開 = '--不要A2每格主人' not in _sys.argv
_當時後事件開 = '--不要A1當時後事件' not in _sys.argv
_耗時每件開 = '--不要A2耗時每件' not in _sys.argv
_時間單位 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}
螺旋宣告 = [{'名': '方言·每格主人', '檔': '分層\\方言.py', '階': 1, '吃': ['速率（5 格，第 5 格 each／per／every X）'], '禁': [], '寫': ['速率（4 格，主人＝X）'], '來源洞': ['train-2729'], '開關': '--不要A2每格主人', '註': '讀卡層：「每個 X」的資訊原本被併進名字丟掉；主人換成 X，X 在卡上當過單位就由 量綱 當分母'}, {'名': '方言·耗時每件', '檔': '分層\\方言.py', '階': 1, '吃': ['take（4 格：件, 時間單位, 數, 人手或 -）'], '禁': [], '寫': ['速率（件, 時間, n, 件）'], '來源洞': ['train-2729'], '開關': '--不要A2耗時每件', '註': '暫解：只收 件 在卡上當過 擁有 的單位、第 2 格是時間單位、沒有式子引用這一行；之後併入通用的「做一件要多久」讀法'}, {'名': '方言·價格欄序', '檔': '分層\\方言.py', '階': 1, '吃': ['單價（price(物, 錢字, 數或？或式子[, …])）'], '禁': [], '寫': ['單價（price(物, 數, 錢字[, …])）'], '來源洞': ['train-2430', 'train-2904'], '開關': '--不要A2二二價序', '註': '讀卡層：寫手把錢單位寫在第 2 格（price(book, dollar, 11)），解析器照位置讀，第 2 格不是數 → 被當成有名字的量「price book dollar」＝11、量綱只剩 usd。只換 第 2 格是錢字、第 3 格是數／？／式子 的；式子裡的引用一起換'}]
未知, 空 = (_說.未知, _說.空)
from . import 詞表 as _W
_錢字 = _W.錢字_方言

def _J():
    import 解析 as J
    return J

def _切(raw):
    J = _J()
    raw = raw.strip()
    k = J._body_end(raw)
    body, tail = (raw[:k], raw[k:].strip().lstrip('。.').strip())
    if re.fullmatch('#?\\s*常識', tail):
        return (body, None, None, '常識')
    m = re.search('#\\s*(\\d+)\\s*$', tail)
    n = int(m.group(1)) if m else None
    t = tail[:m.start()].strip() if m else tail
    t = t.strip().strip('"「」“”').strip()
    return (body, t or None, n, '逐字' if n else '文字' if t else '無')

def _是數(v):
    return isinstance(v, str) and re.fullmatch('[+-]?\\d[\\d,]*(?:\\.\\d+)?%?|[+-]?\\.\\d+%?|[+-]?\\d+(?:\\.\\d+)?/\\d+(?:\\.\\d+)?', v.strip()) is not None
_價序開 = '--不要A2二二價序' not in _sys.argv

def _價序(x):
    if isinstance(x, list):
        for y in x:
            _價序(y)
        return
    if not isinstance(x, dict):
        return
    q = x.get('參數', [])
    if _價序開 and x.get('概念') == '單價' and (len(q) >= 3) and isinstance(q[1], str) and (q[1].strip().lower() in _錢字) and (isinstance(q[2], dict) or (isinstance(q[2], str) and (_是數(q[2]) or q[2] in 未知))):
        q[1], q[2] = (q[2], q[1])
    for y in q:
        _價序(y)

def _名(謂, 其餘):
    t = ' '.join([謂] + [str(x) for x in 其餘 if isinstance(x, str) and x not in 空 and (x not in 未知)])
    return re.sub('\\s+', ' ', t).strip().lower()
_起詞 = _W.起詞_方言
_今詞 = _W.今詞_方言

def _同名(a, b):
    from .詞形 import 詞組單數
    a, b = (set(詞組單數(str(a).strip().lower()).split()), set(詞組單數(str(b).strip().lower()).split()))
    return bool(a) and bool(b) and (a <= b or b <= a)

def _是比(v):
    return isinstance(v, dict) or (isinstance(v, str) and ('/' in v or v.strip().startswith('0.') or v.strip().endswith('%')))

def _群總數(先, 群, 深=0):
    for _, s, *_ in 先:
        if s and s['概念'] == '子集比例' and (len(s['參數']) == 3) and isinstance(s['參數'][1], str) and (s['參數'][1].strip().lower() == str(群).strip().lower()) and (s['參數'][2] not in 未知) and _是比(s['參數'][2]) and (深 < 3) and (s['參數'][0] != 群):
            上 = _群總數(先, s['參數'][0], 深 + 1)
            if 上 is not None:
                return {'概念': '乘', '參數': [上, {'概念': '子集比例', '參數': [s['參數'][0], s['參數'][1], '？']}]}
    帳 = {}
    for _, s, *_ in 先:
        if s and s['概念'] in ('擁有', '變化') and (len(s['參數']) >= 3) and all((isinstance(y, str) for y in s['參數'][:2])) and _同名(s['參數'][1], 群):
            帳.setdefault((s['參數'][0], s['參數'][1]), []).append(s)
    if len(帳) != 1:
        return None
    (主, 物), 行 = next(iter(帳.items()))
    if len(行) == 1 and 行[0]['概念'] == '擁有':
        return {'概念': '擁有', '參數': [主, 物, '？', 行[0]['參數'][3] if len(行[0]['參數']) > 3 else '—']}
    return {'概念': '擁有', '參數': [主, 物, '？', 'now']}
_關係字 = {'至少': '至少', 'at_least': '至少', 'or_more': '至少', '>=': '至少', 'no_less_than': '至少', '超過': '超過', 'more_than': '超過', 'over': '超過', 'above': '超過', '>': '超過', 'greater_than': '超過', '至多': '至多', 'at_most': '至多', 'or_less': '至多', '<=': '至多', 'no_more_than': '至多', '不到': '不到', 'less_than': '不到', 'under': '不到', 'below': '不到', '<': '不到', '等於': '等於', 'equal': '等於', '==': '等於', 'equals': '等於'}

def _查(J, 試):
    換 = []

    def 走(x):
        if isinstance(x, list):
            for y in x:
                走(y)
        elif isinstance(x, dict):
            if x['概念'] in ('選數', '比大小'):
                換.append((x, x['概念']))
                x['概念'] = '加'
            走(x.get('參數', []))
    走(試)
    try:
        return J.check(試)
    finally:
        for x, c in 換:
            x['概念'] = c

class _略過(Exception):
    pass

class _換:

    def __init__(self):
        self.量 = {}
        self.定過 = set()
        self.原行 = None
        self.事件當量 = False
        self.剛登 = None
        self.運算表 = None
        self.字面 = {}
        self.形狀表 = None
        self.形表 = {}
        self.額 = []
        self.有字 = {}
        self.數表 = {}
        self.事件帳 = set()
        self.量詞換算 = set()
        self.多格 = {}
        self.倍行 = []
        self.當時改 = False
        self.擋量詞 = False
        self.結果名 = set()
        self.無價 = set()
        self.無率 = set()
        self.比表 = {}
        self.比用 = set()
        self.有價字 = set()
        self.式定 = set()
        self.價多標 = set()
        self.末標 = {}
        self.多 = []
        self.動詞類 = None

    def 是標籤(self, t):
        from .轉換層 import _現在別名
        t = str(t).strip().lower()
        return t not in 空 and t not in ('起', '現在', 'start', 'beginning', 'initial', 'initially', 'originally', 'at first') and (t not in _現在別名)

    def 形狀(self, 謂):
        if self.形狀表 is None:
            from . import 概念庫 as 庫
            self.形狀表 = {w.lower(): c for c, r in 庫.庫.items() if r['上位'] == '形狀' for w in r['說法'].get('en', [])}
        return self.形狀表.get(謂.lower())

    def 整(self, v):
        if isinstance(v, str) and re.fullmatch('\\d+', v.strip()):
            return int(v)
        if isinstance(v, dict) and v.get('概念') == '擁有':
            q = v['參數']
            字 = self.字面.get(q[0]) if q[0] in self.字面 else self.有字.get((q[0], q[1]))
            if 字 is not None and re.fullmatch('\\d+', str(字).strip()):
                return int(字)
        if isinstance(v, dict) and v.get('概念') == '速率':
            字 = self.有字.get(('率',) + tuple((str(y) for y in v['參數'] if isinstance(y, str) and y not in 未知)))
            if 字 is not None and re.fullmatch('\\d+', str(字).strip()):
                return int(字)
        return None

    def 運算(self, 謂):
        if self.運算表 is None:
            from . import 概念庫 as 庫
            self.運算表 = {}
            for c, r in 庫.庫.items():
                if r['上位'] == '運算':
                    for w in r['說法'].get('en', []):
                        self.運算表.setdefault(w.lower(), c)
        return self.運算表.get(謂.lower())

    def 成(self, v):
        if isinstance(v, str):
            t = v.strip()
            return {'概念': '除', '參數': [t, '100']} if re.fullmatch('\\d+', t) and int(t) > 1 else t if not t.endswith('%') else {'概念': '除', '參數': [t[:-1], '100']}
        if isinstance(v, dict) and v.get('概念') == '擁有':
            名 = v['參數'][0]
            字 = self.字面.get(名)
            if 'percent' in str(名).split() or (字 is not None and re.fullmatch('\\d+', 字) and (int(字) > 1)):
                return {'概念': '除', '參數': [v, '100']}
        return v

    def 類(self, 謂):
        if self.動詞類 is None:
            from . import 概念庫 as 庫
            self.動詞類 = {}
            for c, r in 庫.庫.items():
                for w in r['說法'].get('en', []):
                    self.動詞類.setdefault(w.lower(), r['上位'])
        return self.動詞類.get(謂.lower())
    事件概念 = ('變化', '購買', '賣出', '移轉', '遺失')

    def _自們(self, z, 主, 物):
        出 = []
        if isinstance(z, dict):
            if z.get('概念') == '擁有' and z['參數'][:2] == [主, 物]:
                出.append(z)
            for y in z.get('參數', []):
                出 += self._自們(y, 主, 物)
        elif isinstance(z, list):
            for y in z:
                出 += self._自們(y, 主, 物)
        return 出

    def 節(self, x, 事實=False):
        J = _J()
        if isinstance(x, list):
            return [self.節(y) for y in x]
        if not isinstance(x, dict):
            if isinstance(x, str) and re.fullmatch('[+-]?\\d+\\.\\d+/\\d+(?:\\.\\d+)?|[+-]?\\d+/\\d+\\.\\d+', x.strip()):
                a, b = x.strip().split('/')
                return {'概念': '除', '參數': [a, b]}
            return '？' if isinstance(x, str) and re.fullmatch('[xyzn]', x.strip()) else x
        c = x['概念']
        算0 = self.運算(J.EN.get(c, c))
        if (c == '比大小' or 算0 == '比大小') and 2 <= len(x.get('參數', [])) <= 4:
            q0 = x['參數']
            值們 = [y for y in q0 if isinstance(y, dict) or _是數(y) or y in 未知]
            字們 = [y for y in q0 if isinstance(y, str) and (not _是數(y)) and (y not in 未知)]
            關們 = [y for y in 字們 if str(y).strip().lower().replace(' ', '_') in _關係字]
            名們 = [y for y in 字們 if y not in 關們]
            if len(值們) != 2 or len(關們) > 1 or len(名們) > 1:
                raise ValueError('方言：比大小要兩個量，最多再一個關係、一個結果名')
            關 = _關係字[str(關們[0]).strip().lower().replace(' ', '_')] if 關們 else None
            if 事實 and 名們:
                self.結果名.add(名們[0].strip().lower())
                return {'概念': '比大小', '參數': [self.節(值們[0]), self.節(值們[1]), 關 or '—', 名們[0].strip().lower()]}
            if 事實 or 名們:
                raise ValueError('方言：比大小自己一行要給結果取名；放在選數裡不用名字')
            return {'概念': '比大小', '參數': [self.節(值們[0]), self.節(值們[1])] + ([關] if 關 else [])}
        if (c == '選數' or 算0 == '選數') and len(x.get('參數', [])) >= 3 and (not 事實):
            q0 = x['參數']
            果 = [y for y in q0 if isinstance(y, dict) and (y['概念'] == '比大小' or self.運算(J.EN.get(y['概念'], y['概念'])) == '比大小') or (isinstance(y, str) and y.strip().lower() in self.結果名)]
            if len(果) != 1:
                raise ValueError('方言：選數裡面要剛好有一個比大小（或它的結果名）')
            數們 = [y for y in q0 if y is not 果[0]]
            return {'概念': '選數', '參數': [self.節(y) for y in 數們] + [果[0].strip().lower() if isinstance(果[0], str) else self.節(果[0])]}
        if c == '比例份' and (not 事實):
            q0 = x.get('參數', [])
            比 = [y for y in q0 if isinstance(y, dict) and y.get('概念') == '比例' and y.get('參數') and isinstance(y['參數'][0], list)]
            if len(q0) == 3 and len(比) == 1:
                名單 = [str(m).strip().lower() for m in 比[0]['參數'][0]]
                數 = 比[0]['參數'][1] if len(比[0]['參數']) > 1 and isinstance(比[0]['參數'][1], list) else self.比表.get(tuple(名單))
                員 = [y for y in q0 if isinstance(y, str) and y.strip().lower() in 名單]
                總 = [y for y in q0 if y is not 比[0] and (not (isinstance(y, str) and y.strip().lower() in 名單))]
                if 數 and len(員) == 1 and (len(總) == 1) and all((_是數(n) for n in 數)):
                    self.比用.add(tuple(名單))
                    return {'概念': '除', '參數': [{'概念': '乘', '參數': [self.節(總[0]), 數[名單.index(員[0].strip().lower())]]}, {'概念': '加', '參數': list(數)}]}
        p = [self.節(y) for y in x.get('參數', [])]
        謂 = J.EN.get(c, c)
        形 = self.形狀(謂)
        if 形 and 事實 and p and isinstance(p[0], str):
            邊 = [y for y in p[1:] if _是數(y) or isinstance(y, dict)]
            if len(邊) == (1 if 形 == '正方形' else 2):
                單位 = next((y for y in p[1:] if isinstance(y, str) and (not _是數(y)) and (y not in 空)), 'unit')
                名們 = [f'{謂} {p[0]} side {k + 1}'.lower() for k in range(len(邊))]
                for n2, v2 in zip(名們, 邊):
                    self.量[n2] = 單位
                    self.定過.add(n2)
                self.形表[p[0]] = (形, [{'概念': '擁有', '參數': [n2, 單位, '？', '—']} for n2 in 名們])
                self.額 += [{'概念': '擁有', '參數': [n2, 單位, v2, '—']} for n2, v2 in zip(名們[1:], 邊[1:])]
                return {'概念': '擁有', '參數': [名們[0], 單位, 邊[0], '—']}
        算 = self.運算(謂)
        if 算 in ('面積', '周長') and (not 事實):
            from .形狀層 import 形狀展開
            try:
                if len(p) == 1 and isinstance(p[0], str) and (p[0] in self.形表):
                    return 形狀展開(算, *self.形表[p[0]])
                if len(p) == 2 and all((isinstance(y, dict) or _是數(y) for y in p)):
                    return 形狀展開(算, '長方形', p)
            except ValueError as e:
                raise ValueError(f'方言：{e}')
        if 算 in ('等差和', '等比和', '次方') and (not 事實) and all((isinstance(y, dict) or _是數(y) for y in p)):
            from .數列層 import 數列展開
            try:
                return 數列展開(算, p, 整數=self.整(p[-1]))
            except ValueError as e:
                raise ValueError(f'方言：{e}')
        if 算 and (not 事實) and p and all((isinstance(y, dict) or _是數(y) for y in p)):
            from .比例層 import 增減概念, 增減展開
            if 算 in 增減概念:
                q = list(p)
                if 算 != '佔比' and len(q) == 2 and isinstance(q[0], str) and (q[0].strip().endswith('%') or '/100' in q[0]) and isinstance(q[1], dict):
                    q = [q[1], q[0]]
                if 算 != '佔比':
                    q[-1] = self.成(q[-1])
                try:
                    return 增減展開(算, q)
                except ValueError as e:
                    raise ValueError(f'方言：{e}')
            if 算 in ('最大', '最小') and len(p) >= 2:
                return {'概念': 算, '參數': p}
            if 算 == '絕對值' and len(p) == 1:
                return {'概念': '最大', '參數': [p[0], {'概念': '負', '參數': [p[0]]}]}
        值格 = [i for i, y in enumerate(p) if isinstance(y, dict) or _是數(y) or y in 未知]
        強名 = 算 in ('面積', '周長') and p and isinstance(p[0], str) and (p[0] not in self.形表) and (len(值格) == 1) and (not isinstance(p[值格[0]], dict))
        if c == '擁有' and len(p) >= 4 and isinstance(p[3], str) and all((isinstance(y, str) for y in p[:2])) and ((p[0], p[1]) in self.事件帳):
            t = p[3].strip().lower()
            if t.startswith('after ') and t[6:].strip() == self.末標.get((p[0], p[1])):
                t = 'after'
            if t in _起詞:
                p = p[:3] + ['起'] + p[4:]
            elif t in _今詞:
                p = p[:3] + ['現在'] + p[4:]
        if c == '擁有' and len(p) >= 4 and isinstance(p[3], str) and all((isinstance(y, str) for y in p[:2])) and self.是標籤(p[3]) and ((p[0], p[1]) not in self.事件帳):
            p = [f'{p[0]}｜{p[3].strip().lower()}', p[1], p[2], '—'] + p[4:]
        if c in J.NARY and any((isinstance(y, str) and (not _是數(y)) and (y not in 未知) and (y not in 空) for y in p)):
            強名 = True
        if c in ('個數', 'count') and p and all((isinstance(y, str) and (not _是數(y)) and (y not in 未知) for y in (p[0] if len(p) == 1 and isinstance(p[0], list) else p))):
            強名 = True
        if c == '單價' and p and isinstance(p[0], str) and any((y in 未知 for y in p[1:])) and ((p[0], tuple((str(y) for y in p[2:]))) in self.無價):
            強名 = True
        if c == '速率' and len(p) == 4 and (p[2] in 未知) and ((p[0], p[1], p[3]) in self.無率):
            強名 = True
        if c == '目標' and 事實 and (not 值格):
            raise _略過('目標：沒有數（當名詞）')
        if (c in J.NARY or c in J.PARAMS) and (not 強名):
            試 = {'概念': c, '參數': copy.deepcopy(p)}
            合 = _查(J, 試) is None
            if 合 and c == '單價' and (len(p) == 3) and isinstance(p[0], str) and (p[0] in self.價多標):
                合 = False
            槽 = {'擁有': 2, '速率': 2, '單價': 1}.get(c)
            if 合 and 槽 is not None and (len(p) > 槽) and (槽 not in 值格):
                合 = False
            if 合 and c == '門檻':
                合 = False
            if 合 and (not (c in self.事件概念 and len(值格) == 1 and (not 事實 or self.事件當量))):
                return 試
            if 合 and 事實:
                self.原行 = 試
        if c in ('個數', 'count') and len(p) == 2 and isinstance(p[0], str) and (p[1] in 未知) and (p[0] in self.數表):
            return str(self.數表[p[0]])
        if c in ('個數', 'count'):
            清 = p[0] if len(p) == 1 and isinstance(p[0], list) else p
            if 事實 and len(清) >= 3 and all((isinstance(y, str) for y in 清)):
                self.數表.setdefault(清[0], len(清) - 1)
            if 清 and all((isinstance(y, str) and (not _是數(y)) and (y not in 未知) for y in 清)):
                if 事實:
                    raise _略過('列舉的個數（式子裡引用時直接數）')
                return str(len(清))
        if not 值格 and 事實:
            raise _略過(f'{謂}：這一行沒有數（當名詞）')
        if not 值格:
            raise ValueError(f'方言：{謂} 沒有一格是數')
        序 = 0
        純 = [y for y in p if isinstance(y, str) and (not _是數(y)) and (y not in 未知)]
        底 = _名(謂, 純)
        if 事實 and len(值格) > 1:
            if self.運算(謂) or not all((_是數(p[k]) for k in 值格)):
                raise ValueError(f'方言：{謂} 這一行有好幾格是數或式子，分不出哪個是量')
            self.多格[底] = list(值格)
            for j, k in enumerate(值格[1:], 2):
                n2 = 底 + f' #{j}'
                self.量[n2] = 謂
                self.定過.add(n2)
                self.字面[n2] = p[k].strip()
                self.額.append({'概念': '擁有', '參數': [n2, 謂, p[k], '—'], '方言量': True})
            i = 值格[0]
        elif not 事實 and 底 in self.多格:
            問格 = [k for k, y in enumerate(p) if y in 未知]
            if 問格 == self.多格[底]:
                問格 = 問格[:1]
            if len(問格) != 1 or 問格[0] not in self.多格[底]:
                raise ValueError(f'方言：{謂} 有好幾個數，分不出問的是哪一格')
            i = 問格[0]
            序 = self.多格[底].index(i)
        elif len(值格) > 1:
            raise ValueError(f'方言：{謂} 有好幾格是數，分不出問的是哪一格')
        else:
            i = 值格[0]
        其餘 = 純
        名 = _名(謂, 其餘) + (f' #{序 + 1}' if 序 else '')
        物 = next((y for y in 其餘[1:] if isinstance(y, str) and y not in 空), 謂)
        if p[i] in 未知 and 事實:
            self.量.setdefault(名, 物)
            raise _略過('未知量的宣告（等式或所求會用到）')
        if p[i] in 未知:
            if 名 not in self.量:
                近 = [k for k in self.量 if (k.startswith(名 + ' ') or 名.startswith(k + ' ')) and (not re.search(' #\\d+$', k))]
                if len(近) == 1:
                    名 = 近[0]
                elif 近:
                    raise ValueError(f'方言：引用的量不只一個：{名}')
                else:
                    self.量[名] = 物
            return {'概念': '擁有', '參數': [名, self.量[名], '？', '—']}
        if not 事實:
            if isinstance(p[i], dict):
                raise ValueError(f'方言：不認得的運算 {謂}')
            return p[i]
        if 名 in self.量 and self.量[名] is not None and (名 in self.定過):
            if 名 in self.式定 and _是數(p[i]) and (名 not in self.字面):
                self.字面[名] = p[i].strip()
                return {'概念': '方程', '參數': [{'概念': '擁有', '參數': [名, self.量[名], '？', '—']}, p[i]]}
            raise ValueError(f'方言：同一個量寫了兩次：{名}')
        from .詞形 import 詞組單數
        詞們 = set(名.split()) | set(詞組單數(名).split())
        for 量詞, 同 in (('pair', ('pair', 'pairs')), ('dozen', ('dozen', 'dozens'))):
            if 詞們 & set(同) and 量詞 not in self.量詞換算 and (謂 not in ('price', 'cost', 'discount')) and self.擋量詞 and (not 詞們 - {'pair', 'pairs', 'dozen', 'dozens', 'of'} & self.有價字) and (not 詞們 & {'dollar', 'dollars', 'usd', 'cent', 'cents'}):
                raise ValueError(f'方言：{名} 帶量詞 {量詞}，卡上沒有換算')
        self.量[名] = 物
        self.定過.add(名)
        if isinstance(p[i], dict):
            self.式定.add(名)
        if isinstance(p[i], str):
            self.字面[名] = p[i].strip()
        self.剛登 = (其餘[0] if 其餘 and isinstance(其餘[0], str) else None, 謂, list(其餘))
        if 謂 in ('scale', 'double', 'doubles', 'triple', 'multiply', 'grow', 'growth'):
            self.倍行.append((名, 謂, list(其餘)))
        類 = self.類(謂)
        if c not in J.PARAMS and 類 in ('流出', '流入', '變狀態') and (len(其餘) >= 2) and isinstance(其餘[0], str) and isinstance(其餘[1], str):
            轉手 = len(其餘) >= 3 and i == 3 and isinstance(其餘[2], str) and (類 == '流出') and (謂 in ('give', 'gave', 'send', 'transfer', 'lend'))
            主, 物2 = (其餘[0], 其餘[2]) if 轉手 else (其餘[0], 其餘[1])
            v = p[i]
            if isinstance(v, dict):

                def 自(z):
                    return isinstance(z, dict) and z.get('概念') == '擁有' and (z['參數'][:2] == [主, 物2])
                起點 = ('start', '起', 'before', 'initial', 'beginning', 'originally')

                def 有自(z):
                    return 自(z) and str(z['參數'][3]).lower() not in 起點 or (isinstance(z, dict) and any((有自(y) for y in z.get('參數', [])))) or (isinstance(z, list) and any((有自(y) for y in z)))
                q = v.get('參數', [])
                if v.get('概念') == '乘' and len(q) == 2 and _是數(q[0]) and 自(q[1]) and (str(q[1]['參數'][3]).lower() not in ('start', '起', 'before', 'initial', 'beginning', 'originally')):
                    v = {'概念': '比例份', '參數': ['現在', '？', q[0]]}
                elif v.get('概念') == '除' and len(q) == 2 and isinstance(q[1], str) and re.fullmatch('\\d+', q[1].strip()) and 自(q[0]) and (str(q[0]['參數'][3]).lower() not in 起點):
                    v = {'概念': '比例份', '參數': ['現在', '？', _幾分之一字(q[1])]}
                elif 有自(v) and (not all((str(z['參數'][3]).lower() in ('now', '現在') for z in self._自們(v, 主, 物2)))):
                    v = None
            if v is None:
                self.多.append(('不接', [主, 物2]))
            elif 轉手:
                self.多.append(('移轉', [其餘[0], 其餘[1], 其餘[2], v]))
            else:
                負 = 類 != '流入'
                v2 = (_負字(v) if 負 else v.strip()) if isinstance(v, str) else {'概念': '負', '參數': [v]} if 負 else v
                self.多.append(('變化', [其餘[0], 其餘[1], v2, '—']))
        return {'概念': '擁有', '參數': [名, 物, p[i], '—'], '方言量': True}
負字出處開 = '--不要A2十九負字出處' not in _sys.argv

def _負字(v):
    字 = '-' + v.strip().lstrip('+')
    if not 負字出處開 or type(v) is str:
        return 字
    try:
        from fractions import Fraction as _F
        from 說式 import 數 as _說數
        t = getattr(_說數.句數(v, _F(str.strip(v).lstrip('+'))), '說', None)
    except (ImportError, ValueError, ZeroDivisionError):
        return 字
    return _說數.推字(字, ('負', t)) if t is not None else 字

def _幾分之一字(n):
    from fractions import Fraction as _F
    字 = '1/' + n.strip()
    if not 負字出處開 or type(n) is str:
        return 字
    try:
        from 說式 import 數 as _說數
        t = getattr(_說數.句數(n, _F(str.strip(n))), '說', None)
    except (ImportError, ValueError, ZeroDivisionError):
        return 字
    return _說數.推字(字, ('除', ('常', _F(1), '一'), t)) if t is not None else 字

def _乘字(k, 今):
    from fractions import Fraction as _F
    a, b = (_F(str(k)), _F(str(今).replace(',', '').lstrip('$')))
    字 = str(a * b)
    if not 負字出處開 or type(k) is str or type(今) is str:
        return 字
    try:
        from 說式 import 數 as _說數
        n = _說數.句數(k, a) * _說數.句數(今, b)
    except (ImportError, ValueError, ZeroDivisionError):
        return 字
    t = getattr(n, '說', None)
    return _說數.推字(字, t) if t is not None else 字
_總詞 = ('total', 'in total', 'altogether', 'all', 'combined', 'sum', 'together', 'overall', 'in all', 'whole')
_帳謂 = ('擁有', '變化', '移轉')

def _只問守門(行們):
    import 解析 as J

    def 讀(行):
        body = re.sub('\\s*"(.+)"\\s*#\\d+\\s*$', '', str(行)).split(' "')[0].strip()
        body = re.sub('\\s*#\\s*\\S+\\s*$', '', body).strip().rstrip('.').strip()
        try:
            x, rest = J._expr(J._en_to_zh_punct(body), True)
            return x if isinstance(x, dict) and (not rest.strip()) else None
        except Exception:
            return None

    def 名(q):
        return [y.strip().lower() for y in q if isinstance(y, str) and (not _是數(y)) and (y not in 未知) and (y.strip() not in ('-', '—', ''))]
    卡 = [x for x in map(讀, 行們) if x is not None]
    問 = [x for x in 卡 if x['概念'] == '問題' and x['參數']]
    if len(問) != 1 or not isinstance(問[0]['參數'][0], dict):
        return None
    z = 問[0]['參數'][0]
    q = z.get('參數', [])
    if not any((y in 未知 for y in q)) or any((isinstance(y, (dict, list)) for y in q)):
        return None
    位 = next((k for k, y in enumerate(q) if y in 未知))
    頭 = tuple(名(q[:位])[:2])
    if not 頭:
        return None
    標 = tuple((str(y).strip().lower() for y in q[位 + 1:] if str(y).strip() not in ('-', '—', '')))
    事 = [x for x in 卡 if x['概念'] != '問題' and (not str(x['概念']).startswith('參考'))]
    時 = set(_起詞) | set(_今詞) | set(_總詞) | {'起', '現在', '末', 'end', 'final', 'finally', 'left', 'remaining', 'after', 'now', 'start', 'before', 'each', 'remain', 'remains', 'rest', 'still'}

    def 找(x, 出):
        if isinstance(x, dict):
            if x['概念'] == z['概念'] and tuple(名(x.get('參數', []))[:len(頭)]) == 頭:
                出.append(x)
            for y in x.get('參數', []):
                找(y, 出)
        elif isinstance(x, list):
            for y in x:
                找(y, 出)
    全同 = []
    找(事, 全同)
    同頭 = [x for x in 事 if x['概念'] == z['概念'] and tuple(名(x['參數'])[:len(頭)]) == 頭]
    有事件 = z['概念'] == '擁有' and any((x['概念'] in ('變化', '移轉') and 頭[0] in 名(x['參數']) for x in 事))
    if 標 and 同頭 and (not 有事件) and (not all((t in 時 for t in 標))) and (not any((all((t in [str(y).strip().lower() for y in x['參數'] if isinstance(y, str)] for t in 標)) for x in 全同))):
        return f"所求的標籤「{' '.join(標)}」卡上沒有同名的量，不能拿別的標籤的數頂替"
    if z['概念'] == '擁有' and len(頭) == 2:
        for x in 事:
            p4 = x['參數']
            if x['概念'] == '擁有' and len(p4) >= 4 and all((isinstance(y, str) for y in p4)) and _是數(p4[2]) and (str(p4[3]).strip().lower() in _總詞) and (p4[1].strip().lower() == 頭[1]) and (p4[0].strip().lower() != 頭[0]):
                引4 = []

                def 找4(y):
                    if isinstance(y, dict):
                        if y is not x and y['概念'] == '擁有' and ([str(t).strip().lower() for t in y.get('參數', [])[:2]] == [p4[0].strip().lower(), 頭[1]]):
                            引4.append(y)
                        for t in y.get('參數', []):
                            找4(t)
                    elif isinstance(y, list):
                        for t in y:
                            找4(t)
                找4(事)
                if not 引4:
                    return f'{p4[0]} 的 {頭[1]} 總數 {p4[2]} 沒有任何式子用到，只算 {頭[0]} 自己的帳多半不對'
        from .詞形 import 詞組單數
        字 = lambda t: {詞組單數(w) for w in t.split()}
        for x in 事:
            m = 名([y for y in x['參數'] if isinstance(y, str)])
            有量 = any((isinstance(y, dict) or (isinstance(y, str) and _是數(y)) for y in x['參數']))
            if x['概念'] not in ('擁有', '速率', '單價', '方程', '未讀') and x['概念'] not in J.NARY and m and (m[0] == 頭[0]) and 有量:
                for 物 in m[1:3]:
                    if 物 != 頭[1] and 字(物) < 字(頭[1]) and (not any((y['概念'] == '擁有' and tuple(名(y['參數'])[:2]) == (頭[0], 物) for y in 事))):
                        return f'{頭[0]} 的「{物}」有事件在動，被問的帳叫「{頭[1]}」，名字對不上、接不到帳'
        末問 = any((t in ('left', 'remaining', 'after', 'now', 'end', 'final', 'finally', '現在', '末') for t in 標))
        自造 = [x for x in 事 if x['概念'] not in J.PARAMS and x['概念'] not in J.NARY and (tuple(名([y for y in x['參數'] if isinstance(y, str)])[:2]) == 頭) and any((isinstance(y, dict) for y in x['參數']))]
        引 = []
        找(自造, 引)
        if 末問 and (not 同頭) and 引 and (not any((x['概念'] == '變化' and tuple(名(x['參數'])[:2]) == 頭 for x in 事))):
            return f'{頭[0]} 的 {頭[1]} 沒有任何一行給過量，卻有式子在引用它，算不出起始'
    return None

def 讀卡(行們):
    J = _J()
    T = _換()
    出 = []
    先 = []
    略 = []
    孤 = []
    for raw in 行們:
        body, 原文, 句號, 出處 = _切(raw)
        body = re.sub('(?<=[A-Za-z])\\[(\\d+)\\]', ' \\1', body)
        try:
            en = J._style_is_en(body)
            s, rest = J._expr(J._en_to_zh_punct(body) if en else body, en)
            if rest.strip() or not isinstance(s, dict):
                raise ValueError('格式')
            from 說式 import 數 as _說數
            s = _說數.標parse(s, str(raw))
            _價序(s)
        except ValueError as e:
            s = None
            錯 = str(e)
        先.append((raw, s, 原文, 句號, 出處, None if s is not None else 錯))
    if _子集百分比:
        for raw, s, *_ in 先:
            if s and s['概念'] == '子集比例' and (len(s['參數']) == 4) and all((isinstance(y, str) for y in s['參數'])) and (s['參數'][3].strip().lower() in ('percent', 'percentage', '%', 'pct')) and _是數(s['參數'][2]) and (not s['參數'][2].strip().endswith('%')):
                s['參數'] = [s['參數'][0], s['參數'][1], s['參數'][2].strip() + '%']
    _移記 = None
    if _移除類事件:
        _起末 = lambda t: '起' if str(t).strip().lower() in _集起標 | {'起'} else '末' if str(t).strip().lower() in _集末標 | {'現在', 'now', 'remains', 'leftover', 'left over'} else None

        def _問點(z, 出):
            if isinstance(z, dict):
                q = z.get('參數', [])
                if z.get('概念') == '擁有' and len(q) >= 4 and all((isinstance(y, str) for y in q[:2])) and (q[2] in ('？', '?')):
                    出.append((q[0], q[1], _起末(q[3])))
                for y in q:
                    _問點(y, 出)
            elif isinstance(z, list):
                for y in z:
                    _問點(y, 出)
        _問們 = []
        for raw, s, *_ in 先:
            if s and s['概念'] == '問題':
                _問點(s, _問們)
        _問們 = [p for p in _問們 if p[2]]
        if len(_問們) == 1:
            _主, _物, _問 = _問們[0]
            _行們 = [s for raw, s, *_ in 先 if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and (s['參數'][:2] == [_主, _物]) and all((isinstance(y, str) for y in s['參數']))]
            _移 = [s for s in _行們 if str(s['參數'][3]).strip().lower() in _移除標 and _是數(s['參數'][2])]
            _錨 = [s for s in _行們 if s not in _移 and _起末(s['參數'][3]) and _是數(s['參數'][2])]
            if _移 and len(_錨) == 1 and (_起末(_錨[0]['參數'][3]) != _問) and (len(_移) + 1 == len(_行們)) and (not any((s and s['概念'] in ('變化', '移轉', '購買', '賣出', '遺失') and (len(s['參數']) >= 2) and (_主 in [str(y) for y in s['參數'][:3]]) and (_物 in [str(y) for y in s['參數'][:3]]) for raw, s, *_ in 先))):
                for s in _移:
                    s['概念'] = '變化'
                    s['參數'] = [_主, _物, _負字(s['參數'][2]), '—']
                    s['方言補'] = '移除類標籤→減少事件'
                _移記 = f'{_主} 的 {_物}：{len(_移)} 筆移除類標籤讀成減少事件，起始＝剩下＋移除'
    _全記 = None
    if _全量減剩下:
        _問們2 = []
        _起末 = lambda t: '起' if str(t).strip().lower() in _集起標 | {'起'} else '末' if str(t).strip().lower() in _集末標 | {'現在', 'now', 'remains', 'leftover', 'left over'} else None

        def _找問(z, 出):
            if isinstance(z, dict):
                q = z.get('參數', [])
                if z.get('概念') == '擁有' and len(q) >= 4 and all((isinstance(y, str) for y in q[:2])) and (q[2] in ('？', '?')) and isinstance(q[3], str):
                    出.append(z)
                for y in q:
                    _找問(y, 出)
            elif isinstance(z, list):
                for y in z:
                    _找問(y, 出)
        for raw, s, *_ in 先:
            if s and s['概念'] == '問題':
                _找問(s, _問們2)
        if len(_問們2) == 1 and str(_問們2[0]['參數'][3]).strip().lower() in _移除標 | _採摘標:
            _z = _問們2[0]
            _主, _物 = (_z['參數'][0], _z['參數'][1])
            _行2 = [s for raw, s, *_ in 先 if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and (s['參數'][:2] == [_主, _物]) and all((isinstance(y, str) for y in s['參數']))]
            _全 = [s for s in _行2 if (str(s['參數'][3]).strip().lower() in ('-', '—', '') or _起末(s['參數'][3]) == '起') and _是數(s['參數'][2])]
            _剩 = [s for s in _行2 if _起末(s['參數'][3]) == '末' and _是數(s['參數'][2])]
            if len(_全) == 1 and len(_剩) == 1 and (len(_行2) == 2) and (not any((s and s['概念'] in ('變化', '移轉', '購買', '賣出', '遺失') and (len(s['參數']) >= 2) and (_主 in [str(y) for y in s['參數'][:3]]) and (_物 in [str(y) for y in s['參數'][:3]]) for raw, s, *_ in 先))):
                _全[0]['參數'][3] = 'start' if _起末(_全[0]['參數'][3]) != '起' else _全[0]['參數'][3]
                _z['概念'] = '減'
                _z['參數'] = [{'概念': '擁有', '參數': [_主, _物, '？', _全[0]['參數'][3]]}, {'概念': '擁有', '參數': [_主, _物, '？', _剩[0]['參數'][3]]}]
                _全記 = f'{_主} 的 {_物}：問移除量＝全量−剩下'
    if _起減末事件:
        _事行 = [(i, s) for i, (raw, s, *_x) in enumerate(先) if s and len(s.get('參數', [])) == 4 and isinstance(s['參數'][3], dict) and (s['參數'][3].get('概念') == '減') and all((isinstance(y, str) for y in s['參數'][:3])) and (s['概念'] not in _換.事件概念) and (T.類(J.EN.get(s['概念'], s['概念'])) == '流出')]
        _問行 = [s for raw, s, *_x in 先 if s and s['概念'] == '問題']
        _起末 = lambda t: '起' if str(t).strip().lower() in _集起標 | {'起'} else '末' if str(t).strip().lower() in _集末標 | {'現在', 'now', 'remains', 'leftover', 'left over'} else None
        if len(_事行) == 1 and len(_問行) == 1 and (len(_問行[0]['參數']) == 1):
            _i, _e = _事行[0]
            _q = _問行[0]['參數'][0]
            _ep = _e['參數']
            _r = _ep[3]['參數']
            if isinstance(_q, dict) and _q.get('概念') == _e['概念'] and (_q['參數'][:3] == _ep[:3]) and (_q['參數'][3] in ('？', '?')) and (len(_r) == 2) and all((isinstance(z, dict) and z.get('概念') == '擁有' and (z['參數'][:2] == [_ep[0], _ep[2]]) and (z['參數'][2] in ('？', '?')) for z in _r)) and (str(_r[0]['參數'][3]).strip().lower() in _集起標 | {'起'}) and (_起末(_r[1]['參數'][3]) == '末'):
                _問行[0]['參數'] = [_ep[3]]
                先 = [t for j, t in enumerate(先) if j != _i]
                _全記 = _全記 or f'{_ep[0]} 的 {_ep[2]}：事件量＝起始−剩下，問題直接問'
    if _全量當起始:
        _問們3 = []
        _末別 = _集末標 | {'現在', 'now', 'remains', 'leftover', 'left over'}

        def _找問3(z, 出):
            if isinstance(z, dict):
                q = z.get('參數', [])
                if z.get('概念') == '擁有' and len(q) >= 4 and all((isinstance(y, str) for y in q[:2])) and (q[2] in ('？', '?')) and isinstance(q[3], str):
                    出.append(z)
                for y in q:
                    _找問3(y, 出)
            elif isinstance(z, list):
                for y in z:
                    _找問3(y, 出)
        for raw, s, *_ in 先:
            if s and s['概念'] == '問題':
                _找問3(s, _問們3)
        if len(_問們3) == 1 and str(_問們3[0]['參數'][3]).strip().lower() in _末別:
            _主, _物 = (_問們3[0]['參數'][0], _問們3[0]['參數'][1])
            _行3 = [s for raw, s, *_ in 先 if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and (s['參數'][:2] == [_主, _物]) and all((isinstance(y, str) for y in s['參數']))]
            _事3 = [s for raw, s, *_ in 先 if s and s['概念'] in ('變化', 'change') and (len(s['參數']) >= 3) and (s['參數'][:2] == [_主, _物])]
            _全3 = [s for s in _行3 if str(s['參數'][3]).strip().lower() == 'total' and _是數(s['參數'][2])]
            if len(_全3) == 1 and len(_行3) == 1 and _事3:
                _全3[0]['參數'][3] = 'start'
                _全記 = _全記 or f'{_主} 的 {_物}：total 當事件前的起始（有 {len(_事3)} 個事件、問剩下）'
    _總除記 = None
    if _比較含合計:
        _問5 = []
        for raw, s, *_ in 先:
            if s and s['概念'] == '問題' and (len(s['參數']) == 1) and isinstance(s['參數'][0], dict):
                z = s['參數'][0]
                q = z.get('參數', [])
                if z['概念'] == '擁有' and len(q) >= 4 and all((isinstance(y, str) for y in q[:2])) and (q[2] in ('？', '?')) and isinstance(q[3], str) and re.match('(more|less|fewer)\\s+than\\s+(.+)$', q[3].strip().lower()):
                    _問5.append(z)
        if len(_問5) == 1:
            _z5 = _問5[0]
            _主, _物 = (_z5['參數'][0], _z5['參數'][1])
            _方向 = re.match('(more|less|fewer)', _z5['參數'][3].strip().lower()).group(1)
            _他 = re.match('(?:more|less|fewer)\\s+than\\s+(.+)$', _z5['參數'][3].strip().lower()).group(1)
            _他 = re.sub("'s$|^his |^her |^the ", '', _他).strip()
            _行5 = [s for raw, s, *_ in 先 if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and all((isinstance(y, str) for y in s['參數'][:2])) and (s['參數'][1] == _物) and _是數(s['參數'][2])]
            _己 = [s for s in _行5 if s['參數'][0] == _主]
            _合 = [s for s in _行5 if s['參數'][0] != _主 and _主 in re.split('\\s+and\\s+|\\s*,\\s*', s['參數'][0].lower()) and (_他 in s['參數'][0].lower())]
            if len(_己) == 1 and len(_合) == 1 and (len(_行5) == 2) and (_方向 == 'more'):
                _甲 = {'概念': '擁有', '參數': [_己[0]['參數'][0], _物, '？', _己[0]['參數'][3]]}
                _總 = {'概念': '擁有', '參數': [_合[0]['參數'][0], _物, '？', _合[0]['參數'][3]]}
                _z5['概念'] = '減'
                _z5['參數'] = [_甲, {'概念': '減', '參數': [_總, dict(_甲)]}]
                _總除記 = f'{_主} 比 {_他} 多：乙＝合計−甲，答＝甲−乙'
    if _總除每份:
        _問們4 = []

        def _找問4(z, 出):
            if isinstance(z, dict):
                q = z.get('參數', [])
                if z.get('概念') == '擁有' and len(q) >= 4 and all((isinstance(y, str) for y in q[:2])) and (q[2] in ('？', '?')) and isinstance(q[3], str):
                    出.append(z)
                for y in q:
                    _找問4(y, 出)
            elif isinstance(z, list):
                for y in z:
                    _找問4(y, 出)
        for raw, s, *_ in 先:
            if s and s['概念'] == '問題':
                _找問4(s, _問們4)
        if len(_問們4) == 1:
            _z4 = _問們4[0]
            _主, _問物 = (_z4['參數'][0], _z4['參數'][1])
            _行4 = [s for raw, s, *_ in 先 if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and (s['參數'][0] == _主) and all((isinstance(y, str) for y in s['參數'][:2]))]
            _同物 = [s for s in _行4 if s['參數'][1] == _問物]
            _總4 = [s for s in _行4 if str(s['參數'][3]).strip().lower() in ('total', 'all', 'altogether', 'in all') and _是數(s['參數'][2])]
            _每4 = [s for s in _行4 if str(s['參數'][3]).strip().lower() in ('each', 'per', 'apiece', 'every') and _是數(s['參數'][2])]
            if not _同物 and len(_總4) == 1 and (len(_每4) == 1) and (_總4[0]['參數'][1] == _每4[0]['參數'][1]) and (len(_行4) == 2) and (str(_z4['參數'][3]).strip().lower() in ('total', 'all', 'altogether', 'in all', '-', '—', '')):
                _z4['概念'] = '除'
                _z4['參數'] = [{'概念': '擁有', '參數': [_主, _總4[0]['參數'][1], '？', _總4[0]['參數'][3]]}, {'概念': '擁有', '參數': [_主, _每4[0]['參數'][1], '？', _每4[0]['參數'][3]]}]
                _總除記 = f"{_主}：{_問物} 數＝總 {_總4[0]['參數'][1]} ÷ 每份 {_每4[0]['參數'][1]}"
    _單位記 = None
    if _單位多行總除:
        _問們5 = []

        def _找問5(z, 出):
            if isinstance(z, dict):
                q = z.get('參數', [])
                if z.get('概念') == '擁有' and len(q) >= 4 and all((isinstance(y, str) for y in q[:2])) and (q[2] in ('？', '?')) and isinstance(q[3], str):
                    出.append(z)
                for y in q:
                    _找問5(y, 出)
            elif isinstance(z, list):
                for y in z:
                    _找問5(y, 出)
        _問行5 = [s for raw, s, *_ in 先 if s and s['概念'] == '問題']
        _問原5 = ' '.join((str(原) for raw, s, 原, *_ in 先 if s and s['概念'] == '問題'))
        for s in _問行5:
            _找問5(s, _問們5)
        if len(_問們5) == 1 and len(_問行5) == 1:
            _z5 = _問們5[0]
            _U = str(_z5['參數'][0]).strip().lower()
            _X = str(_z5['參數'][1]).strip().lower()
            _問原 = _問原5
            _行5 = [s for raw, s, *_ in 先 if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and all((isinstance(y, str) for y in s['參數'][:2]))]
            _全主 = [s for s in _行5 if re.fullmatch('all\\s+' + re.escape(_U) + '(?:s|es)?', str(s['參數'][0]).strip().lower()) and str(s['參數'][3]).strip().lower() in ('total', 'all', 'altogether', 'in all') and _是數(s['參數'][2])]
            _每單 = [s for s in _行5 if str(s['參數'][0]).strip().lower() == _U and _是數(s['參數'][2]) and (str(s['參數'][3]).strip().lower() in ('-', '—', '', 'each', 'per'))]
            if len(_全主) == 1 and len(_每單) >= 1 and (len(_行5) == 1 + len(_每單)) and (str(_全主[0]['參數'][1]).strip().lower() == _X) and all((str(s['參數'][1]).strip().lower().split()[-1:] == _X.split()[-1:] for s in _每單)) and re.search('\\bhow many\\s+(?:\\w+\\s+)?' + re.escape(_U) + '(?:s|es)?\\b', _問原, re.I) and (str(_z5['參數'][3]).strip().lower() in ('-', '—', '', 'total', 'all')):
                _一單 = [{'概念': '擁有', '參數': [s['參數'][0], s['參數'][1], '？', s['參數'][3]]} for s in _每單]
                _z5['概念'] = '除'
                _z5['參數'] = [{'概念': '擁有', '參數': [_全主[0]['參數'][0], _全主[0]['參數'][1], '？', _全主[0]['參數'][3]]}, _一單[0] if len(_一單) == 1 else {'概念': '加', '參數': _一單}]
                _單位記 = f'{_U} 個數＝all {_U}s 的 {_X} 總數 ÷ 每個 {_U} 的各樣相加（{len(_每單)} 行）'
    for raw, s, *_ in 先:
        if s and s['概念'] == '子集比例' and (len(s['參數']) >= 3) and isinstance(s['參數'][2], str):
            v = s['參數'][2].strip().lower()
            if v in ('all', '全部', 'whole', 'every'):
                s['參數'][2] = '1'
            elif v in ('rest', 'the rest', 'remaining', 'others', 'other'):
                別 = [x2 for _, x2, *_ in 先 if x2 and x2 is not s and (x2['概念'] == '子集比例') and (len(x2['參數']) == 3) and (x2['參數'][0] == s['參數'][0]) and _是數(x2['參數'][2])]
                if 別:
                    s['參數'][2] = {'概念': '減', '參數': ['1'] + [{'概念': '子集比例', '參數': [x2['參數'][0], x2['參數'][1], '？']} for x2 in 別]}
    from . import 暫定規則 as 暫
    from fractions import Fraction as _F
    暫用 = []

    def 記暫(k, 細=''):
        if not any((u['編號'] == k for u in 暫用)):
            暫.記(暫用, k, 細)
    if _移記:
        記暫('暫A1二四', _移記)
    if _全記:
        記暫('暫A1二五', _全記)
    if _總除記:
        記暫('暫A1二六', _總除記)
    if _單位記:
        記暫('暫A1二七', _單位記)
    from .詞形 import 詞組單數 as _單
    for raw, s, *_ in 先:
        if s and s['概念'] in ('give', 'gave', 'send', 'hand', 'distribute') and (len(s['參數']) == 5) and all((isinstance(y, str) for y in s['參數'])) and _是數(s['參數'][3]) and (s['參數'][4].strip().lower() in ('each', 'apiece', 'per person', 'per')):
            乙 = _單(s['參數'][1].strip().lower())
            幾 = [x2 for _, x2, *_ in 先 if x2 and x2['概念'] == '擁有' and (len(x2['參數']) >= 3) and all((isinstance(y, str) for y in x2['參數'])) and (_單(x2['參數'][1].strip().lower()) == 乙) and _是數(x2['參數'][2])]

            def 被引(z):
                if isinstance(z, dict):
                    return z is not s and z['概念'] == s['概念'] and (z.get('參數', [])[:3] == s['參數'][:3]) and any((y in 未知 for y in z['參數'] if isinstance(y, str))) or any((被引(y) for y in z.get('參數', [])))
                return isinstance(z, list) and any((被引(y) for y in z))
            if len(幾) == 1 and (not any((被引(x2) for _, x2, *_ in 先 if x2))):
                引 = {'概念': '擁有', '參數': [y if k != 2 else '？' for k, y in enumerate(幾[0]['參數'])]}
                s['參數'] = s['參數'][:3] + [{'概念': '乘', '參數': [s['參數'][3], 引]}]
                記暫('暫10', f"{s['參數'][1]}：每個 {s['參數'][3]['參數'][0]}，共 {幾[0]['參數'][2]} 個")

    def _問字(z):
        if isinstance(z, dict):
            return [w for y in z.get('參數', []) for w in _問字(y)]
        if isinstance(z, list):
            return [w for y in z for w in _問字(y)]
        return re.findall('[a-z0-9]+', str(z).lower())
    _問單 = any((w in ('each', 'per', 'one', '1', 'single', 'every') for _, x2, *_ in 先 if x2 and x2['概念'] in ('問題', 'ask') for w in _問字(x2)))
    if _每格主人開 and (not _問單):

        def _每主(z):
            if isinstance(z, dict):
                q = z.get('參數', [])
                if z.get('概念') == '速率' and len(q) == 5 and all((isinstance(q[k], str) for k in (0, 1, 3, 4))):
                    m = re.fullmatch('(?:each|per|every)\\s+([a-z][a-z \\-]*)', q[4].strip().lower())
                    if m and (not m.group(1).startswith(('of ', 'time', 'other'))) and (_單(m.group(1).strip()) not in _時間單位):
                        z['參數'] = [_單(m.group(1).strip())] + list(q[1:4])
                for y in q:
                    _每主(y)
            elif isinstance(z, list):
                for y in z:
                    _每主(y)
        for raw, s, *_ in 先:
            _每主(s)
    if _耗時每件開:
        件們 = {_單(str(x2['參數'][1]).strip().lower()) for _, x2, *_ in 先 if x2 and x2['概念'] == '擁有' and (len(x2['參數']) >= 3) and isinstance(x2['參數'][1], str)}

        def _引take(z, 本):
            if isinstance(z, dict):
                return z is not 本 and z.get('概念') in ('take', 'takes', 'took') or any((_引take(y, 本) for y in z.get('參數', [])))
            return isinstance(z, list) and any((_引take(y, 本) for y in z))
        for raw, s, *_ in 先:
            q = s.get('參數', []) if s else []
            if s and s['概念'] in ('take', 'takes', 'took') and (len(q) == 4) and all((isinstance(y, str) for y in q)) and _是數(q[2]) and (_單(q[1].strip().lower()) in _時間單位) and (_單(q[0].strip().lower()) in 件們) and (q[3].strip() in 空 or re.fullmatch('\\d+\\s+[a-z][a-z \\-]*', q[3].strip().lower())) and (not any((_引take(x2, s) for _, x2, *_ in 先 if x2))):
                件 = _單(q[0].strip().lower())
                s['概念'] = '速率'
                s['參數'] = [件, q[1], q[2], 件]

    def 字數(v):
        v = str(v).strip().replace(',', '')
        try:
            if v.endswith('%'):
                return _F(v[:-1]) / 100
            if '/' in v:
                a2, b2 = v.split('/')
                return _F(a2) / _F(b2)
            return _F(v)
        except (ValueError, ZeroDivisionError):
            return None
    有數, 率數 = ({}, {})
    for raw, s, *_ in 先:
        if s and s['概念'] == '擁有' and (len(s['參數']) >= 3) and all((isinstance(y, str) for y in s['參數'][:3])) and _是數(s['參數'][2]):
            有數.setdefault((s['參數'][0], s['參數'][1], str(s['參數'][3]) if len(s['參數']) > 3 else '—'), 字數(s['參數'][2]))
        if s and s['概念'] == '速率' and (len(s['參數']) == 4) and all((isinstance(y, str) for y in s['參數'])) and _是數(s['參數'][2]):
            率數.setdefault((s['參數'][0], s['參數'][1], s['參數'][3]), 字數(s['參數'][2]))

    def 靜(x):
        if isinstance(x, str):
            return 字數(x) if _是數(x) else None
        if not isinstance(x, dict):
            return None
        q = x.get('參數', [])
        c2 = x['概念']
        if c2 == '擁有' and len(q) >= 3 and (q[2] in 未知):
            return 有數.get((q[0], q[1], str(q[3]) if len(q) > 3 else '—')) if all((isinstance(y, str) for y in q[:2])) else None
        if c2 == '速率' and len(q) == 4 and (q[2] in 未知):
            return 率數.get((q[0], q[1], q[3]))
        vs = [靜(y) for y in q]
        if not vs or any((v is None for v in vs)):
            return None
        try:
            if c2 == '加':
                return sum(vs)
            if c2 == '減':
                return vs[0] - sum(vs[1:])
            if c2 == '乘':
                r2 = _F(1)
                for v in vs:
                    r2 *= v
                return r2
            if c2 == '除' and len(vs) == 2:
                return vs[0] / vs[1]
            if c2 == '負' and len(vs) == 1:
                return -vs[0]
            if T.運算(J.EN.get(c2, c2)) == '平均':
                return sum(vs) / len(vs)
        except ZeroDivisionError:
            return None
        return None

    def 分數字(v):
        return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    鐘 = re.compile('^(\\d{1,2}):(\\d{2})\\s*([ap])\\.?\\s*m\\.?$', re.I)
    鐘謂 = set()

    def 找鐘(x):
        if isinstance(x, list):
            for y in x:
                找鐘(y)
        elif isinstance(x, dict):
            if any((isinstance(y, str) and 鐘.match(y.strip()) for y in x.get('參數', []))):
                鐘謂.add(x['概念'])
            找鐘(x.get('參數', []))
    for raw, s, *_ in 先:
        if s:
            找鐘(s)
    if 鐘謂:

        def 含鐘(x):
            return isinstance(x, dict) and (x['概念'] in 鐘謂 or any((含鐘(y) for y in x.get('參數', [])))) or (isinstance(x, list) and any((含鐘(y) for y in x)))
        分鐘制 = [False]

        def 看制(x):
            if isinstance(x, list):
                for y in x:
                    看制(y)
            elif isinstance(x, dict):
                q = x.get('參數', [])
                if x['概念'] == '除' and len(q) == 2 and 含鐘(q[0]) and (靜(q[1]) == 60):
                    分鐘制[0] = True
                看制(q)
        for raw, s, *_ in 先:
            if s:
                看制(s)

        def 換鐘(x):
            if isinstance(x, list):
                for k2, y in enumerate(x):
                    if isinstance(y, str):
                        m = 鐘.match(y.strip())
                        m2 = re.fullmatch('(\\d+)\\s*(minute|minutes|min|hour|hours)', y.strip().lower())
                        if m:
                            時 = int(m.group(1)) % 12 + (12 if m.group(3).lower() == 'p' else 0)
                            v = _F(時 * 60 + int(m.group(2)), 1 if 分鐘制[0] else 60)
                            x[k2] = 分數字(v)
                        elif m2:
                            v = _F(int(m2.group(1))) * (60 if m2.group(2).startswith('hour') else 1) / (1 if 分鐘制[0] else 60)
                            x[k2] = 分數字(v)
                    else:
                        換鐘(y)
            elif isinstance(x, dict):
                換鐘(x.get('參數', []))
        for raw, s, *_ in 先:
            if s:
                換鐘(s)
        記暫('暫6', '分鐘' if 分鐘制[0] else '小時')
    門檻行 = {}
    for raw, s, *_ in 先:
        if s and s['概念'] == '門檻':
            q = s['參數']
            名2 = tuple((y for y in q if isinstance(y, str) and (not _是數(y))))
            數2 = [y for y in q if isinstance(y, str) and _是數(y)]
            if len(數2) == 3 and len(名2) + 3 == len(q):
                門檻行[名2] = 數2

    def 先算(x):
        if isinstance(x, list):
            for k2, y in enumerate(x):
                先算(y)
                if isinstance(y, dict):
                    q = y.get('參數', [])
                    算2 = T.運算(J.EN.get(y['概念'], y['概念']))
                    if 算2 == '對數' and len(q) == 2:
                        a2, b2 = (靜(q[0]), 靜(q[1]))
                        if a2 is not None and b2 is not None:
                            from .數列層 import 對數
                            try:
                                x[k2] = str(對數(a2, b2))
                                記暫('暫5', f'log({a2}, {b2})')
                            except ValueError:
                                pass
                    elif y['概念'] == '門檻':
                        名2 = tuple((z for z in q if isinstance(z, str) and (not _是數(z)) and (z not in 未知)))
                        式2 = [z for z in q if isinstance(z, dict)]
                        if 名2 in 門檻行 and len(式2) == 1 and (sum((1 for z in q if z in 未知)) == 3):
                            t2, 甲2, 乙2 = 門檻行[名2]
                            x[k2] = {'概念': '選數', '參數': [甲2, 乙2, {'概念': '比大小', '參數': [式2[0], t2, '至少']}]}
                            記暫('暫4', 'threshold 三個數 → 選數＋比大小')
                    elif 算2 == '平均' and q and all((isinstance(z, dict) or _是數(z) for z in q)):
                        x[k2] = {'概念': '除', '參數': [{'概念': '加', '參數': list(q)}, str(len(q))]} if len(q) > 1 else q[0]
                    elif 算2 == '多幾成' and len(q) == 2 and all((isinstance(z, dict) or _是數(z) for z in q)):
                        x[k2] = {'概念': '乘', '參數': [{'概念': '除', '參數': [{'概念': '減', '參數': [q[0], copy.deepcopy(q[1])]}, q[1]]}, '100']}
                    elif (算2 == '相差' or y['概念'] == '比較差') and len(q) == 2 and all((isinstance(z, dict) or _是數(z) for z in q)):
                        x[k2] = {'概念': '最大', '參數': [{'概念': '減', '參數': [q[0], q[1]]}, {'概念': '減', '參數': [copy.deepcopy(q[1]), copy.deepcopy(q[0])]}]}
        elif isinstance(x, dict):
            先算(x.get('參數', []))
    for raw, s, *_ in 先:
        if s:
            先算(s)

    def 名們(q):
        return [y.strip().lower() for y in q if isinstance(y, str) and (not _是數(y)) and (y not in 未知) and (y.strip() not in 空)]

    def 值位(q):
        return [k2 for k2, y in enumerate(q) if isinstance(y, dict) or (isinstance(y, str) and (_是數(y) or y in 未知))]

    def 引(x2):
        q = x2['參數']
        v = 值位(q)
        return {'概念': x2['概念'], '參數': ['？' if k2 == v[0] else copy.deepcopy(y) for k2, y in enumerate(q)]}
    連 = set()

    def 找連(x):
        if isinstance(x, list):
            for y in x:
                if isinstance(y, str):
                    連.add(y)
                else:
                    找連(y)
        elif isinstance(x, dict):
            找連(x.get('參數', []))
    for raw, s, *_ in 先:
        if s:
            找連(s)
    換連 = {y: y.replace('-', ' ') for y in 連 if '-' in y and (not _是數(y)) and (y.replace('-', ' ') in 連) and re.search('[a-z]-[a-z]', y)}
    if 換連:

        def 改連(x):
            if isinstance(x, list):
                for k2, y in enumerate(x):
                    if isinstance(y, str) and y in 換連:
                        x[k2] = 換連[y]
                    else:
                        改連(y)
            elif isinstance(x, dict):
                改連(x.get('參數', []))
        for raw, s, *_ in 先:
            if s:
                改連(s)
    事實們 = [s for _, s, *_ in 先 if s and s['概念'] not in ('問題', '方程', '參考算法') and (len(值位(s['參數'])) == 1) and (s['參數'][值位(s['參數'])[0]] not in 未知)]

    def 家族(錨, 要差一格=True):
        組 = {}
        for x2 in 事實們:
            組.setdefault((x2['概念'], len(名們(x2['參數']))), []).append(x2)
        中 = []
        for (c2, n2), 員 in 組.items():
            if len(員) < 2 or n2 == 0:
                continue
            名表 = [名們(x2['參數']) for x2 in 員]
            異 = [k2 for k2 in range(n2) if len({m[k2] for m in 名表}) > 1]
            同 = {名表[0][k2] for k2 in range(n2) if k2 not in 異}
            if len(異) == 1 and len({m[異[0]] for m in 名表}) == len(員) and 錨 & 同:
                中.append((員, 異[0], 名表))
        return 中[0] if len(中) == 1 else None
    常識行 = {id(s2) for raw2, s2, _o, _n, 出處2, _e in 先 if s2 and 出處2 == '常識'}

    def 都用到(員, 常識可略=False):
        引到 = set()

        def 收(x):
            if isinstance(x, list):
                for y in x:
                    收(y)
            elif isinstance(x, dict):
                引到.add((x['概念'], tuple(名們(x.get('參數', [])))))
                收(x.get('參數', []))
        for x2 in 員:
            收(x2['參數'])
        return all((any((x2 is y2 for y2 in 員)) or (x2['概念'], tuple(名們(x2['參數']))) in 引到 or (常識可略 and id(x2) in 常識行) for x2 in 事實們))

    def 收窄(家, 問名):
        員, 位, 名表 = 家
        問字 = [set(n.split()) for n in 問名]

        def 中(m):
            w = m[位]
            return any((set(w.split()) <= 字 and w != ' '.join(sorted(字)) or (len(字) == 1 and 字 <= set(w.split()) and (len(w.split()) > 1)) for 字 in 問字))
        選 = [x2 for x2, m in zip(員, 名表) if 中(m)]
        return 選 if len(選) >= 2 else 員
    _缺份不接 = ('each', 'per', 'average', 'more', 'less', 'fewer', 'left', 'remaining', 'remain', 'after', 'before', 'now', 'start', 'end')

    def 標籤合計(s, z, zq, 謂z):
        if z['概念'] in J.NARY or not all((isinstance(y, str) for y in zq)) or sum((1 for y in zq if y in 未知)) != 1:
            return False
        位 = next((k2 for k2, y in enumerate(zq) if y in 未知))
        頭 = 名們(zq[:位])
        標 = ' '.join((str(y).strip().lower() for y in zq[位 + 1:] if str(y).strip() not in ('-', '—', '')))
        if not 頭 or not 標 or 標 in 總詞:
            return False
        同家 = [x2 for x2 in 事實們 if x2['概念'] == z['概念'] and 名們(x2['參數'])[:len(頭)] == 頭 and (len(值位(x2['參數'])) == 1)]
        標們 = [' '.join(名們(x2['參數'])[len(頭):]) for x2 in 同家]
        if len(同家) < 2 or len(set(標們)) != len(同家) or 標 in 標們:
            return False
        整 = [x2 for x2, t in zip(同家, 標們) if t == '' or t in 總詞 or t.endswith(' total') or t.startswith('total ')]

        def 計數行(n):
            return [x2 for x2 in 事實們 if x2['概念'] == '擁有' and all((isinstance(y, str) for y in x2['參數'])) and (str(x2['參數'][值位(x2['參數'])[0]]).strip() == str(n))]
        if _比較標籤差 and (mb := re.fullmatch('(.+?) (more|less|fewer) than (.+)', 標)) and (mb.group(1) in 標們) and (mb.group(3) in 標們) and 都用到(同家 + 計數行(len(同家)), 常識可略=True):
            甲, 乙 = ([x2 for x2, t in zip(同家, 標們) if t == mb.group(1)][0], [x2 for x2, t in zip(同家, 標們) if t == mb.group(3)][0])
            if mb.group(2) != 'more':
                甲, 乙 = (乙, 甲)
            s['參數'] = [{'概念': '減', '參數': [引(甲), 引(乙)]}]
            記暫('暫13', f'{謂z}（{標}）＝{mb.group(1)} − {mb.group(3)}｜比較差')
            return True
        if _比較標籤差 and _差標開 and (md := re.fullmatch('(?:the )?difference(?: between)? (.+)', 標)):
            詞們 = md.group(1).split()
            對 = []
            for _i in range(1, len(詞們)):
                _a = ' '.join(詞們[:_i])
                _b = ' '.join((w for k, w in enumerate(詞們[_i:]) if not (k == 0 and w in ('and', 'vs', 'versus'))))
                if _a in 標們 and _b in 標們 and (_a != _b):
                    對 = [(t, x2) for x2, t in zip(同家, 標們) if t in (_a, _b)]
                    break
            if len(對) == 2:
                try:
                    甲, 乙 = (對[0][1], 對[1][1])
                    甲v = float(str(甲['參數'][值位(甲['參數'])[0]]).replace(',', ''))
                    乙v = float(str(乙['參數'][值位(乙['參數'])[0]]).replace(',', ''))
                except (ValueError, IndexError, TypeError):
                    甲v = 乙v = None
                if 甲v is not None and 甲v != 乙v:
                    if 甲v < 乙v:
                        甲, 乙 = (乙, 甲)
                    s['參數'] = [{'概念': '減', '參數': [引(甲), 引(乙)]}]
                    記暫('暫13', f'{謂z}（{標}）＝大減小｜差標籤')
                    return True
        from . import 圈 as _圈2
        包 = None if not all((t for t in 標們)) else _圈2.包住(標, 標們)
        if not 整 and 包 and 都用到(同家 + 計數行(len(同家)), 常識可略=True):
            s['參數'] = [{'概念': '加', '參數': [引(x2) for x2 in 同家]}]
            記暫('暫13', f"{謂z}（{標}）＝{'＋'.join(標們)}｜{包}")
            return True
        if len(整) == 1 and len(同家) >= 2 and (not _圈2.包住(標, [t for t in 標們 if t and t not in 總詞])) and (not any((w in 標.split() for w in _缺份不接))) and 都用到(同家 + 計數行(len(同家)), 常識可略=True):
            別 = [x2 for x2 in 同家 if x2 is not 整[0]]
            s['參數'] = [{'概念': '減', '參數': [引(整[0])] + [引(x2) for x2 in 別]}]
            記暫('暫14', f"{謂z}（{標}）＝整體 − {'、'.join((' '.join(名們(x2['參數'])[len(頭):]) for x2 in 別))}")
            return True
        return False

    def 集合合計(s, zq):
        from . import 圈 as _圈
        from .詞形 import 詞組單數 as _單
        主, 大 = (zq[0], zq[1])
        時 = zq[3] if len(zq) > 3 else '—'
        if _集合差讓位 and str(時).strip().lower() in ('difference', 'diff', 'more', 'less', 'fewer'):
            return False

        def 帳們(x2):
            q2 = x2['參數']
            n2 = [y for y in q2 if isinstance(y, str) and (not _是數(y)) and (y not in 未知) and (y.strip() not in ('-', '—', ''))]
            if _集合不收比率 and _比率行(x2):
                return []
            if x2['概念'] in ('give', 'gave', 'send', 'transfer', '移轉') and len(n2) >= 3:
                return [(n2[0], n2[2]), (n2[1], n2[2])]
            return [(n2[0], n2[1])] if len(n2) >= 2 else []
        有數 = [x2 for x2 in 事實們 if any((isinstance(y, dict) or (isinstance(y, str) and _是數(y)) for y in x2['參數']))]
        if any((x2['概念'] == '擁有' and 帳們(x2)[:1] == [(主, 大)] for x2 in 有數)):
            return False
        全帳 = []
        for x2 in 有數:
            for 帳 in 帳們(x2):
                if 帳 not in 全帳:
                    全帳.append(帳)
        主人們 = {h for h, _ in 全帳}
        可 = [帳 for 帳 in 全帳 if 主 not in 主人們 or 帳[0] == 主]
        中 = [帳 for 帳 in 可 if _圈.是子集(帳[1], 大)]
        if 中 and _集合補成員:
            try:
                from 常識 import 集合 as _集補
                中 += [帳 for 帳 in 可 if 帳 not in 中 and (lambda r: r.get('種') == '答' and r.get('值') == 1)(_集補.屬於(帳[1], 大))]
            except Exception:
                pass
        if 中:
            中 += [帳 for 帳 in 可 if 帳 not in 中 and any((e == '代稱' for _, e, _ in _圈.連(帳[1], 大) or []))]
            中 += [帳 for 帳 in 可 if 帳 not in 中 and _單(帳[1].lower()) == _單(大.lower())]
        for 帳 in 中:
            if _單(帳[1].lower()) == _單(大.lower()) and any((x2['概念'] == '擁有' and 帳們(x2)[:1] == [帳] for x2 in 有數)) and any((b2[0] == 帳[0] and b2 != 帳 for b2 in 中)):
                return False
        否行 = []
        if (getattr(_圈, '兄弟類守', False) or _否帳不加總) and 中 and (_單(大.lower()) in _圈.泛稱) and (_單(大.lower()) not in _圈._整類詞 or _否帳不加總):

            def _集否(物):
                try:
                    from 常識 import 集合 as _集
                    r = _集.屬於(物, 大)
                    return r.get('種') == '答' and r.get('值') == 0
                except Exception:
                    return False
            否帳 = [帳 for 帳 in 可 if 帳 not in 中 and _集否(帳[1])]
            否行 = [x2 for x2 in 有數 if x2['概念'] == '擁有' and 帳們(x2) and all((b in 否帳 for b in 帳們(x2))) and all((isinstance(y, str) for y in x2['參數']))]
        if len({i2 for _, i2 in 中}) < 2 and (not 否行):
            return False
        泛 = _單(大.lower()) in _圈.泛稱
        員行 = [x2 for x2 in 有數 if any((帳 in 中 for 帳 in 帳們(x2)))]
        if not 都用到(員行 + 否行, 常識可略=True):
            餘 = [x2 for x2 in 有數 if not any((x2 is y for y in 員行 + 否行))]
            同種 = [x2 for x2 in 餘 if x2['概念'] == '擁有' and 帳們(x2) and (_單(帳們(x2)[0][1].lower()) == _單(大.lower()))]
            if not (泛 and all((x2['概念'] == '擁有' and all((isinstance(y, str) for y in x2['參數'])) for x2 in 餘)) and ((len(員行) + len(同種)) * 2 >= len(有數))):
                return False
            中 = 中 + [帳 for x2 in 餘 for 帳 in 帳們(x2) if 帳 not in 中 and 帳 in 可]

        def 問帳(帳):
            行們2 = [x2 for x2 in 有數 if 帳 in 帳們(x2)]
            動 = [x2 for x2 in 行們2 if x2['概念'] in ('變化', '移轉', 'give', 'gave', 'send', 'transfer')]
            if 動 or (len(行們2) > 1 and any((x2['概念'] == '擁有' for x2 in 行們2))):
                return [{'概念': '擁有', '參數': [帳[0], 帳[1], '？', 時 if str(時).strip() not in ('-', '—', '') else '現在']}]
            return [引(x2) for x2 in 行們2]
        if _集合時點對齊 and str(時).strip().lower() in _集起標:
            for 帳 in 中:
                標2 = [str(x2['參數'][3]).strip().lower() if len(x2['參數']) > 3 and isinstance(x2['參數'][3], str) else '' for x2 in 有數 if 帳 in 帳們(x2)]
                if 標2 and all((t in _集末標 for t in 標2)):
                    return False
        項們 = [y for 帳 in 中 for y in 問帳(帳)]
        s['參數'] = [項們[0]] if len(項們) == 1 and 否行 else [{'概念': '加', '參數': 項們}]
        記暫('暫12', f"{大}＝{'＋'.join((i2 for _, i2 in 中))}")
        return True
    平問 = any((s2 and s2['概念'] == '問題' and (len(s2['參數']) == 1) and isinstance(s2['參數'][0], dict) and (s2['參數'][0]['概念'] not in J.NARY) and (not any((isinstance(y, dict) for y in s2['參數'][0].get('參數', [])))) for _, s2, *_ in 先))
    總詞 = {'total', 'sum', 'altogether', 'all', 'combined', 'in total', 'both', 'together', 'in all', 'overall'}
    for raw, s, *_ in 先:
        if not (s and s['概念'] == '問題' and (len(s['參數']) == 1) and isinstance(s['參數'][0], dict)):
            continue
        z = s['參數'][0]
        zq = z.get('參數', [])
        謂z = J.EN.get(z['概念'], z['概念']).lower()
        if z['概念'] in J.NARY or any((isinstance(y, dict) for y in zq)) or sum((1 for y in zq if y in 未知)) != 1:
            continue
        錨 = set(名們(zq))
        已有 = any((x2['概念'] == z['概念'] and 名們(x2['參數']) == 名們(zq) for x2 in 事實們))
        if 已有:
            continue
        if 謂z in 總詞 or 錨 & 總詞 or 謂z in ('average', 'mean'):
            家 = 家族(錨 - 總詞)
            員 = 收窄(家, list(錨 - 總詞)) if 家 else None
            if 員 and 都用到(員, 常識可略=謂z in ('average', 'mean')):
                和 = {'概念': '加', '參數': [引(x2) for x2 in 員]}
                s['參數'] = [{'概念': '除', '參數': [和, str(len(員))]}] if 謂z in ('average', 'mean') else [和]
                記暫('暫7', f"{謂z}：{len(家[0])} 個 {J.EN.get(家[0][0]['概念'], 家[0][0]['概念'])}")
        elif 標籤合計(s, z, zq, 謂z):
            pass
        elif z['概念'] == '擁有' and len(zq) >= 3 and all((isinstance(y, str) for y in zq)) and (zq[2] in 未知) and 集合合計(s, zq):
            pass
        elif 謂z in ('more', 'fewer', 'less', 'older', 'younger', 'taller', 'shorter', 'longer', 'heavier', 'lighter', 'faster', 'slower') or z['概念'] == '比較差':
            甲乙 = 名們(zq)[:2]
            if len(甲乙) == 2:
                對 = [(x2, y2) for x2 in 事實們 for y2 in 事實們 if x2['概念'] == y2['概念'] and len(名們(x2['參數'])) == len(名們(y2['參數'])) and [k2 for k2, (m, n) in enumerate(zip(名們(x2['參數']), 名們(y2['參數']))) if m != n] and all(((m, n) == (甲乙[0], 甲乙[1]) for m, n in zip(名們(x2['參數']), 名們(y2['參數'])) if m != n))]
                if len(對) == 1 and 都用到(list(對[0])):
                    大, 小 = (對[0][0], 對[0][1]) if 謂z not in ('fewer', 'less', 'younger', 'shorter', 'lighter', 'slower') else (對[0][1], 對[0][0])
                    s['參數'] = [{'概念': '減', '參數': [引(大), 引(小)]}]
                    記暫('暫8', f'{謂z}：{甲乙[0]} 和 {甲乙[1]}')

    def 有帳節(x, 出):
        if isinstance(x, list):
            for y in x:
                有帳節(y, 出)
        elif isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == '擁有' and len(q) >= 3 and all((isinstance(y, str) for y in q[:2])):
                出.setdefault(q[0], {}).setdefault(q[1], q[3] if len(q) > 3 and isinstance(q[3], str) else '—')
            有帳節(q, 出)
    主帳 = {}
    for raw, s, *_ in 先:
        if s:
            有帳節(s, 主帳)
    補式 = []
    for raw, s, *_ in 先:
        if not s or not 平問:
            continue
        q = s['參數']
        謂s = J.EN.get(s['概念'], s['概念']).lower()
        if 謂s in ('total', 'sum', 'altogether', 'combined') and len(值位(q)) == 1 and _是數(str(q[值位(q)[0]])) and (len(名們(q)) >= 3):
            人們, 物 = (名們(q)[:-1], 名們(q)[-1])
            if sum((1 for h in 人們 if 物 in 主帳.get(h, {}))) >= 2:
                補式.append({'概念': '方程', '參數': [{'概念': '加', '參數': [{'概念': '擁有', '參數': [h, 物, '？', 主帳.get(h, {}).get(物, '—')]} for h in 人們]}, q[值位(q)[0]]]})
                記暫('暫9', f"total({', '.join(人們)}, {物})")
        if s['概念'] == '擁有' and len(q) >= 4 and isinstance(q[3], str) and (q[3].strip().lower() in ('total', 'in total', 'altogether', 'all', 'combined')) and _是數(str(q[2])) and all((isinstance(y, str) for y in q[:2])):
            別 = [i2 for i2 in 主帳.get(q[0], {}) if i2 != q[1]]
            if 2 <= len(別) <= 4:
                補式.append({'概念': '方程', '參數': [{'概念': '加', '參數': [{'概念': '擁有', '參數': [q[0], i2, '？', 主帳[q[0]][i2]]} for i2 in 別]}, {'概念': '擁有', '參數': [q[0], q[1], '？', q[3]]}]})
                記暫('暫9', f"{q[0]} 的 {q[1]}＝{'＋'.join(別)}")
    if _份額方程:

        def _尾詞(n):
            w = str(n).strip().lower().split()
            return w[-1] if w else ''

        def _單數(w):
            return w[:-1] if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')) else w
        for raw, s, *_ in 先:
            if not s or s['概念'] != '問題' or len(s['參數']) != 1 or (not isinstance(s['參數'][0], dict)):
                continue
            a = s['參數'][0]
            aq = a.get('參數', [])
            if a['概念'] != '擁有' or len(aq) < 4 or (not all((isinstance(y, str) for y in aq[:2]))) or (aq[2] not in 未知):
                continue
            m, V, 標 = (aq[0], aq[1], aq[3])
            頭 = _尾詞(m)
            for _, f, *_ in 先:
                if not f or f['概念'] != '擁有' or len(f['參數']) < 4 or (not all((isinstance(y, str) for y in f['參數'][:2]))) or (not _是數(f['參數'][2])) or (f['參數'][3] != 標):
                    continue
                G, U, 總量 = (f['參數'][0], f['參數'][1], f['參數'][2])
                if G == m or _單數(_尾詞(G)) != 頭 or _尾詞(G) == 頭:
                    continue
                員 = [h for h in 主帳 if h != G and _尾詞(h) == 頭 and (V in 主帳[h]) and (h == m or 主帳[h][V] == 標)]
                個 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8}.get(G.strip().lower().split()[0]) or (int(G.split()[0]) if G.split()[0].isdigit() else None)
                if m not in 員 or len(員) < 2 or 個 != len(員):
                    continue
                已知 = [h for h in 員 if h != m and any((f2 and f2['概念'] == '擁有' and (f2['參數'][:2] == [h, V]) and (len(f2['參數']) >= 3) and _是數(str(f2['參數'][2])) for _, f2, *_ in 先))]
                if len(已知) != len(員) - 1:
                    continue
                換 = [f2['參數'][2] for _, f2, *_ in 先 if f2 and f2['概念'] == '擁有' and (f2['參數'][:2] == [V, U]) and (len(f2['參數']) >= 3) and _是數(str(f2['參數'][2]))] if V != U else []
                if V != U and len(換) != 1:
                    continue
                和 = {'概念': '加', '參數': [{'概念': '擁有', '參數': [h, V, '？', 標]} for h in 員]}
                補式.append({'概念': '方程', '參數': [和 if V == U else {'概念': '乘', '參數': [和, 換[0]]}, 總量]})
                記暫('暫9', f"份額方程 {'＋'.join(員)} 的 {V}（×{(換[0] if 換 else 1)}）＝{總量}")
                break
    for z2 in 補式:
        先.append(('（歸帳補的等式）', z2, None, None, '無', None))
    for raw, s, *_ in 先:
        if s and s['概念'] == '問題' and (len(s['參數']) == 1) and isinstance(s['參數'][0], dict):
            z = s['參數'][0]
            zq = z.get('參數', [])
            式格 = [y for y in zq if isinstance(y, dict)]
            if z['概念'] in J.PARAMS and z['概念'] not in ('個數', '子集比例', '比例份') and (len(式格) == 1) and (len(zq) >= 2) and (式格[0]['概念'] in ('加', '減', '乘', '除')) and all((isinstance(y, str) and (not _是數(y)) and (y not in 未知) for y in zq if not isinstance(y, dict))):
                s['參數'] = [式格[0]]
    字母 = {}

    def 找字母(x):
        if isinstance(x, list):
            for y in x:
                找字母(y)
        elif isinstance(x, dict):
            q = x.get('參數', [])
            for y in q:
                if isinstance(y, str) and re.fullmatch('[xyzn]', y.strip()) and (y.strip() not in 字母) and (x['概念'] not in J.NARY) and (x['概念'] not in ('問題', '方程')):
                    字母[y.strip()] = {'概念': x['概念'], '參數': ['？' if z is y else copy.deepcopy(z) for z in q]}
            找字母(q)
    for raw, s, *_ in 先:
        if s:
            找字母(s)
    for raw, s, *_ in 先:
        if s and s['概念'] == '問題' and (len(s['參數']) == 1) and isinstance(s['參數'][0], str) and (s['參數'][0].strip() in 字母):
            s['參數'] = [copy.deepcopy(字母[s['參數'][0].strip()])]

    def 餘引(x, 頂):
        if isinstance(x, list):
            for y in x:
                餘引(y, False)
        elif isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == 'rest' and (not 頂) and (len(q) == 2) and all((isinstance(y, str) and y not in 未知 and (not _是數(y)) for y in q)):
                x['概念'] = '子集比例'
                x['參數'] = [q[0], q[1], '？']
            for y in x.get('參數', []):
                餘引(y, False)
    for raw, s, *_ in 先:
        if s:
            餘引(s, True)
    for raw, s, *_ in 先:
        if s and s['概念'] == 'rest' and (len(s['參數']) == 2) and all((isinstance(y, str) for y in s['參數'])):
            別 = [x2 for _, x2, *_ in 先 if x2 and x2['概念'] == '子集比例' and (len(x2['參數']) == 3) and (x2['參數'][0] == s['參數'][0]) and _是數(x2['參數'][2]) and _是比(x2['參數'][2])]
            if 別:
                s['概念'] = '子集比例'
                s['參數'] = s['參數'] + [{'概念': '減', '參數': ['1'] + [{'概念': '子集比例', '參數': [x2['參數'][0], x2['參數'][1], '？']} for x2 in 別]}]
        if s and s['概念'] == '比例' and (len(s['參數']) == 2) and all((isinstance(y, list) for y in s['參數'])) and (len(s['參數'][0]) == len(s['參數'][1]) >= 2) and all((isinstance(y, str) for y in s['參數'][0] + s['參數'][1])):
            T.比表[tuple((y.strip().lower() for y in s['參數'][0]))] = list(s['參數'][1])

    def _條件標籤(x, 頂=True):
        if isinstance(x, list):
            for y in x:
                _條件標籤(y, False)
        if not isinstance(x, dict):
            return
        q = x.get('參數', [])
        for k2, y in enumerate(q):
            if isinstance(y, dict) and y.get('概念') == '門檻' and (x['概念'] not in J.NARY) and (x['概念'] not in ('問題', '方程')):
                q[k2] = 'if ' + ' '.join((str(z) for z in y.get('參數', []) if isinstance(z, str) and (not _是數(z)) and (z not in 未知) and (z not in 空)))
                if not any((u['編號'] == '暫2' for u in 暫用)):
                    暫.記(暫用, '暫2', q[k2])
            else:
                _條件標籤(y, False)
    for raw, s, *_ in 先:
        if s:
            _條件標籤(s)
    子值 = {(s['參數'][0], s['參數'][1]): s['參數'][2] for _, s, *_ in 先 if s and s['概念'] == '子集比例' and (len(s['參數']) == 3) and all((isinstance(y, str) for y in s['參數'][:2])) and (s['參數'][2] not in 未知)}
    if _子集百分比:
        for raw, s, *_ in 先:
            if not (s and s['概念'] == '問題' and (len(s['參數']) == 1) and isinstance(s['參數'][0], dict) and (s['參數'][0]['概念'] == '擁有')):
                continue
            aq = s['參數'][0]['參數']
            if len(aq) < 4 or not all((isinstance(y, str) for y in aq[:2])) or aq[2] not in 未知 or (str(aq[3]).strip().lower() not in ('remain', 'remaining', 'left', 'rest', 'remains')):
                continue
            可 = [(k[1], v) for k, v in 子值.items() if k[0] == aq[1] and k[1].strip().lower() in ('taken', 'removed', 'sold', 'eaten', 'used', 'lost', 'stolen', 'given away', 'spent', 'thrown away', 'donated') and _是比(v)]
            標0 = 主帳.get(aq[0], {}).get(aq[1])
            if len(可) == 1 and 標0 is not None:
                s['參數'][0] = {'概念': '乘', '參數': [{'概念': '擁有', '參數': [aq[0], aq[1], '？', 標0]}, {'概念': '減', '參數': ['1', {'概念': '子集比例', '參數': [aq[1], 可[0][0], '？']}]}]}
                暫.記(暫用, '暫1', f'{aq[0]} 的 {aq[1]} 剩下＝(1－{可[0][0]}比例)')
    for raw, s, *_ in 先:
        if s and s['概念'] == '問題' and (len(s['參數']) == 1) and isinstance(s['參數'][0], dict) and (s['參數'][0]['概念'] == '子集比例') and (len(s['參數'][0]['參數']) == 3):
            g, f, v = s['參數'][0]['參數']
            if v in 未知 and isinstance(g, str) and isinstance(f, str) and ((g, f) in 子值) and _是比(子值[g, f]):
                總 = _群總數(先, g)
                if 總 is not None:
                    s['參數'][0] = {'概念': '乘', '參數': [總, {'概念': '子集比例', '參數': [g, f, '？']}]}
                    暫.記(暫用, '暫1', f'{g}／{f}')
    未知類 = {}

    def _找未知(x, 頂):
        if isinstance(x, list):
            for y in x:
                _找未知(y, False)
        if not isinstance(x, dict):
            return
        q = x.get('參數', [])
        if x['概念'] == '子集比例' and (not 頂) and (len(q) == 3) and (q[2] in 未知) and all((isinstance(y, str) for y in q[:2])) and ((q[0], q[1]) not in 子值):
            未知類.setdefault(q[0], [])
            if q[1] not in 未知類[q[0]]:
                未知類[q[0]].append(q[1])
            x['概念'] = '擁有'
            x['參數'] = [f'subset {q[0]} {q[1]}'.lower(), q[1], '？', '—']
        for y in q:
            _找未知(y, False)
    for raw, s, *_ in 先:
        if s:
            _找未知(s, True)
    if 未知類:

        def 類量(g, f):
            return {'概念': '擁有', '參數': [f'subset {g} {f}'.lower(), f, '？', '—']} if f in 未知類.get(g, []) else {'概念': '子集比例', '參數': [g, f, '？']}
        暫.記(暫用, '暫3', '；'.join((f"{g}：{'、'.join(fs)}" for g, fs in 未知類.items())))
        for raw, s, *_ in 先:
            if not s:
                continue
            q = s['參數']
            if s['概念'] == 'equal' and len(q) == 2 and all((isinstance(y, dict) for y in q)):
                s['概念'] = '方程'
            elif s['概念'] == 'rest' and len(q) == 3 and all((isinstance(y, str) for y in q[:2])) and (q[0] in 未知類) and re.search('\\bor\\b|\\band\\b', q[1]) and (isinstance(q[2], dict) or _是數(q[2])):
                名們 = [t.strip() for t in re.split('\\bor\\b|\\band\\b|,', q[1]) if t.strip() and t.strip() != 'either']
                if len(名們) >= 2 and all((n in 未知類[q[0]] or (q[0], n) in 子值 for n in 名們)):
                    s['概念'] = '方程'
                    s['參數'] = [{'概念': '加', '參數': [類量(q[0], n) for n in 名們]}, q[2]]
            elif s['概念'] == 'rest' and len(q) == 2 and all((isinstance(y, str) for y in q)) and (q[0] in 未知類):
                全 = list(未知類[q[0]]) + [f for (g, f), v in 子值.items() if g == q[0]]
                if q[1] not in 全:
                    全.append(q[1])
                    未知類[q[0]].append(q[1])
                總 = _群總數(先, q[0])
                if 總 is not None and len(全) >= 2 and (not any((_是比(v) for (g, f), v in 子值.items() if g == q[0]))):
                    s['概念'] = '方程'
                    s['參數'] = [{'概念': '加', '參數': [類量(q[0], f) for f in 全]}, 總]
    for raw, s, *_ in 先:
        if s and s['概念'] == '部分整體' and (len(s['參數']) == 3) and isinstance(s['參數'][0], str) and isinstance(s['參數'][1], list) and isinstance(s['參數'][2], str) and (len(s['參數'][1]) >= 2) and all((isinstance(y, str) for y in s['參數'][1])) and (len(set(s['參數'][1])) == len(s['參數'][1])):
            整, 部們, 物0 = s['參數']
            時們0 = [str(z['參數'][3]) for _, x2, *_ in 先 if x2 and x2 is not s and (x2['概念'] in ('擁有', '問題')) for z in ([x2] if x2['概念'] == '擁有' else [y for y in x2['參數'] if isinstance(y, dict) and y['概念'] == '擁有']) if len(z['參數']) >= 4 and z['參數'][1] == 物0 and (z['參數'][0] in [整] + 部們) and isinstance(z['參數'][3], str)]
            if len(set(時們0)) == 1:
                t0 = 時們0[0]
                s['概念'] = '方程'
                s['參數'] = [{'概念': '擁有', '參數': [整, 物0, '？', t0]}, {'概念': '加', '參數': [{'概念': '擁有', '參數': [h, 物0, '？', t0]} for h in 部們]}]
    有帳, 定值, 問到 = (set(), set(), set())

    def 掃(x, 頂=False):
        if isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == '擁有' and len(q) >= 3 and all((isinstance(y, str) for y in q[:2])):
                時 = q[3] if len(q) > 3 and isinstance(q[3], str) else '—'
                (定值 if 頂 and q[2] not in 未知 else 問到).add((q[0], q[1], 時))
            if x['概念'] in _換.事件概念 and (not 頂) and any((y in 未知 for y in q)):
                用事件引用[0] = True
            for y in q:
                掃(y)
        elif isinstance(x, list):
            for y in x:
                掃(y)
    用事件引用 = [False]
    for raw, s, *_ in 先:
        if s and s['概念'] in ('擁有', '變化') and (len(s['參數']) >= 2) and all((isinstance(y, str) for y in s['參數'][:2])):
            有帳.add((s['參數'][0], s['參數'][1]))
        if s:
            掃(s, 頂=True)
    早問 = {(a, b) for a, b, t in 問到 - 定值 if not T.是標籤(t)}
    for raw, s, *_ in 先:
        if s and s['概念'] in ('alias', 'same', '指代') and (len(s['參數']) == 2) and all((isinstance(y, str) and (not _是數(y)) for y in s['參數'])):
            甲, 乙 = s['參數']

            def 首(n):
                return sum((1 for _, x2, *_ in 先 if x2 and x2 is not s and (x2['概念'] not in ('問題', '方程')) and x2['參數'] and (x2['參數'][0] == n)))
            if 首(甲) and (not 首(乙)):
                甲, 乙 = (乙, 甲)
            if 首(乙) and (not 首(甲)):

                def 換名(x):
                    if isinstance(x, list):
                        for k2, y in enumerate(x):
                            if y == 甲:
                                x[k2] = 乙
                            else:
                                換名(y)
                    elif isinstance(x, dict):
                        換名(x.get('參數', []))
                for _, x2, *_ in 先:
                    if x2 and x2 is not s:
                        換名(x2)
    末件 = {}
    for k2, (raw, s, *_) in enumerate(先):
        if s and len(s['參數']) >= 2 and all((isinstance(y, str) for y in s['參數'][:2])) and (s['概念'] in _換.事件概念 or T.類(J.EN.get(s['概念'], s['概念'])) in ('流出', '流入', '變狀態')):
            q = s['參數']
            for 帳 in {(q[0], q[1])} | ({(q[0], q[2]), (q[1], q[2])} if len(q) > 2 and isinstance(q[2], str) else set()):
                末件[帳] = k2
    for k2, (raw, s, *_) in enumerate(先):
        if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and all((isinstance(y, str) for y in s['參數'][:2])) and _是數(s['參數'][2]) and isinstance(s['參數'][3], str):
            t = s['參數'][3].strip().lower()
            帳 = (s['參數'][0], s['參數'][1])
            if 帳 in 末件 and k2 > 末件[帳] and (t not in 空) and (t not in _起詞) and (t not in _今詞) and (t not in ('now', '現在', '起')):
                if not any((x2 and x2 is not s and (x2['概念'] == '擁有') and (x2['參數'][:2] == list(帳)) and (len(x2['參數']) >= 4) and (str(x2['參數'][3]).strip().lower() == t) for _, x2, *_ in 先)):

                    def 改時(x):
                        if isinstance(x, list):
                            for y in x:
                                改時(y)
                        elif isinstance(x, dict):
                            q2 = x.get('參數', [])
                            if x['概念'] == '擁有' and len(q2) >= 4 and (q2[:2] == list(帳)) and isinstance(q2[3], str) and (q2[3].strip().lower() == t):
                                q2[3] = 'now'
                            改時(q2)
                    for _, x2, *_ in 先:
                        if x2:
                            改時(x2)
    定時 = {(s['參數'][0], s['參數'][1], str(s['參數'][3]).strip().lower()) for _, s, *_ in 先 if s and s['概念'] == '擁有' and (len(s['參數']) >= 4) and all((isinstance(y, str) for y in s['參數'][:2])) and (s['參數'][2] not in 未知)}

    def 當時(x, 帳):
        if isinstance(x, list):
            for y in x:
                當時(y, 帳)
        if isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == '擁有' and len(q) >= 4 and (q[2] in 未知) and (tuple(q[:2]) == 帳) and isinstance(q[3], str):
                t = q[3].strip().lower()
                if t not in 空 and t not in _起詞 and (t not in ('now', '現在', '起')) and ((q[0], q[1], t) not in 定時):
                    m = re.fullmatch('after\\s+(?:the\\s+|his\\s+|her\\s+|their\\s+)?(.+)', t)
                    if _當時後事件開 and m and (m.group(1).strip() in 後主[0]) and (m.group(1).strip() not in 前主[0]):
                        return
                    q[3] = 'now'
                    T.當時改 = True
            for y in q:
                當時(y, 帳)
    _事件們 = [s for raw, s, *_ in 先 if s and len(s['參數']) >= 3 and all((isinstance(y, str) for y in s['參數'][:2])) and (s['概念'] in _換.事件概念 or T.類(J.EN.get(s['概念'], s['概念'])) in ('流出', '流入', '變狀態'))]
    後主, 前主 = ([set()], [set()])
    for i2, s in enumerate(_事件們):
        q = s['參數']
        前主[0] = {str(e['參數'][0]).strip().lower() for e in _事件們[:i2]}
        後主[0] = {str(e['參數'][0]).strip().lower() for e in _事件們[i2 + 1:]}
        for 帳 in {(q[0], q[1])} | ({(q[0], q[2]), (q[1], q[2])} if isinstance(q[2], str) else set()):
            當時(q[2:], 帳)
    有價鍵, 問價鍵, 有率鍵, 問率鍵 = (set(), set(), set(), set())

    def 收鍵(x, 頂):
        if isinstance(x, list):
            for y in x:
                收鍵(y, False)
        elif isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == '單價' and q and isinstance(q[0], str):
                (問價鍵 if any((y in 未知 or (isinstance(y, str) and re.fullmatch('[xyzn]', y.strip())) for y in q[1:])) else 有價鍵).add((q[0], tuple((str(y) for y in q[2:]))))
            if x['概念'] == '速率' and len(q) == 4 and all((isinstance(y, str) for y in (q[0], q[1], q[3]))):
                (問率鍵 if q[2] in 未知 else 有率鍵).add((q[0], q[1], q[3]))
            for y in q:
                收鍵(y, False)
    for raw, s, *_ in 先:
        if s:
            收鍵(s, True)
    T.無價 = {k for k in 問價鍵 - 有價鍵 if not any((k[0] == h[0] for h in 有價鍵))}
    T.無率 = {k for k in 問率鍵 - 有率鍵 if not any((k[:2] == h[:2] or (k[1], k[2]) == (h[1], h[2]) for h in 有率鍵))}
    價標 = {}

    def 收價(x):
        if isinstance(x, list):
            for y in x:
                收價(y)
        if isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == '單價' and len(q) == 3 and isinstance(q[0], str) and isinstance(q[2], str):
                價標.setdefault(q[0], set()).add(q[2].strip().lower())
            for y in q:
                收價(y)
    for raw, s, *_ in 先:
        if s:
            收價(s)
    T.價多標 = {k for k, v in 價標.items() if len(v) >= 2}
    for raw, s, *_ in 先:
        if s and s['概念'] == '變化' and (len(s['參數']) >= 4) and all((isinstance(y, str) for y in s['參數'][:2])) and isinstance(s['參數'][3], str) and (s['參數'][3] not in 空):
            T.末標[s['參數'][0], s['參數'][1]] = s['參數'][3].strip().lower()
    率見 = {}
    for raw, s, *_ in 先:
        if s and s['概念'] == '速率' and (len(s['參數']) == 4) and all((isinstance(y, str) for y in (s['參數'][0], s['參數'][1], s['參數'][3]))):
            k2 = (s['參數'][0], s['參數'][1], s['參數'][3])
            v = s['參數'][2]
            if k2 in 率見 and isinstance(v, dict) != isinstance(率見[k2]['參數'][2], dict):
                式行 = s if isinstance(v, dict) else 率見[k2]
                q = 式行['參數']
                式行['概念'] = '方程'
                式行['參數'] = [{'概念': '速率', '參數': [q[0], q[1], '？', q[3]]}, q[2]]
            else:
                率見.setdefault(k2, s)
    有見 = {}
    for raw, s, *_ in 先:
        if s and s['概念'] == '擁有' and (len(s['參數']) >= 3) and all((isinstance(y, str) for y in s['參數'][:2])) and (s['參數'][2] not in 未知):
            q = s['參數']
            k2 = (q[0], q[1], str(q[3]) if len(q) > 3 else '—')
            v = q[2]
            if k2 in 有見 and isinstance(v, dict) != isinstance(有見[k2]['參數'][2], dict):
                式行 = s if isinstance(v, dict) else 有見[k2]
                q = 式行['參數']
                式行['概念'] = '方程'
                式行['參數'] = [{'概念': '擁有', '參數': [q[0], q[1], '？'] + list(q[3:4] or ['—'])}, q[2]]
            else:
                有見.setdefault(k2, s)
    補價 = []

    def 提價(x, 頂):
        if isinstance(x, list):
            for y in x:
                提價(y, False)
        if not isinstance(x, dict):
            return
        q = x.get('參數', [])
        if x['概念'] == '單價' and (not 頂) and (len(q) in (2, 3)) and isinstance(q[0], str) and isinstance(q[1], str) and _是數(q[1]):
            if not any((z['參數'][0] == q[0] and z['參數'][2:] == q[2:] for z in 補價 + [s2 for _, s2, *_ in 先 if s2 and s2['概念'] == '單價'])):
                補價.append({'概念': '單價', '參數': list(q)})
            q[1] = '？'
        for y in q:
            提價(y, False)
    for raw, s, *_ in list(先):
        if s and s['概念'] not in ('問題', '方程'):
            提價(s, True)
    for z in 補價:
        先.insert(0, ('（從別行提出來的價錢）', z, None, None, '無', None))
    價行 = {}
    for raw, s, *_ in 先:
        if s and s['概念'] == '單價' and s['參數'] and isinstance(s['參數'][0], str) and any((_是數(y) for y in s['參數'][1:] if isinstance(y, str))):
            價行.setdefault(s['參數'][0], s)
            from .詞形 import 詞組單數
            T.有價字 |= set(詞組單數(s['參數'][0].strip().lower()).split()) - {'pair', 'dozen', 'of'}

    def 買(x, 頂):
        if isinstance(x, list):
            for y in x:
                買(y, False)
        if not isinstance(x, dict):
            return
        q = x.get('參數', [])
        if x['概念'] == '購買' and len(q) >= 2 and all((isinstance(y, str) for y in q[:2])):
            是價 = lambda y: isinstance(y, dict) and y.get('概念') == '單價'
            if len(q) == 3 and 是價(q[2]):
                x['參數'] = [q[0], q[1], '1', q[2]]
            elif 頂 and len(q) == 3 and _是數(q[2]) and (q[1] in 價行) and any((a == q[0] and b.strip().lower() in _錢字 for a, b in 早問)):
                價 = 價行[q[1]]
                x['參數'] = [q[0], q[1], q[2], {'概念': '單價', '參數': [('？' if _是數(y) else y) if isinstance(y, str) else y for y in 價['參數']]}]
            elif 頂 and len(q) == 4 and 是價(q[3]) and any((y in 未知 for y in q[3].get('參數', []))) and (not any((a == q[0] and b.strip().lower() in _錢字 for a, b in 早問))):
                x['參數'] = q[:3]
        for y in x.get('參數', []):
            買(y, False)
    for raw, s, *_ in 先:
        if s:
            買(s, True)

    def 歸(x):
        if isinstance(x, list):
            for y in x:
                歸(y)
        if not isinstance(x, dict):
            return
        q = x.get('參數', [])
        if x['概念'] in _換.事件概念 or T.類(J.EN.get(x['概念'], x['概念'])) in ('流出', '流入', '變狀態'):
            人 = [y for y in q if isinstance(y, str)]
            for k2, y in enumerate(q):
                if isinstance(y, str) and len(y.split()) >= 2 and (not _是數(y)) and (not set(y.lower().split()) & {'dozen', 'dozens', 'pair', 'pairs', 'of', 'half'}):
                    頭 = y.split()[-1]
                    if any(((h, 頭) in 早問 for h in 人 if h != y)) and (not any(((h, y) in 有帳 for h in 人))):
                        q[k2] = 頭
        for y in q:
            歸(y)
    for raw, s, *_ in 先:
        if s:
            歸(s)
    for raw, s, *_ in 先:
        if s and s['概念'] in ('擁有', '每組', '速率') and s['參數'] and isinstance(s['參數'][0], str):
            for 量詞, 同 in (('pair', ('pair', 'pairs')), ('dozen', ('dozen', 'dozens'))):
                if any((isinstance(y, str) and set(y.lower().split()) & set(同) and (len(y.split()) <= 2) for y in (s['參數'][0], s['參數'][-1]))):
                    T.量詞換算.add(量詞)
    for raw, s, *_ in 先:
        if s and s['概念'] == '擁有' and (len(s['參數']) >= 3) and isinstance(s['參數'][2], str) and all((isinstance(y, str) for y in s['參數'][:2])):
            T.有字.setdefault((s['參數'][0], s['參數'][1]), s['參數'][2])
        if s and s['概念'] == '速率' and (len(s['參數']) >= 3):
            q = s['參數']
            數格 = [y for y in q if _是數(y)]
            if len(數格) == 1:
                T.有字.setdefault(('率',) + tuple((str(y) for y in q if isinstance(y, str) and (not _是數(y)))), 數格[0])
    for raw, s, *_ in 先:
        if s and s['概念'] not in ('擁有', '問題', '方程', '速率', '單價') and (len(s['參數']) >= 2) and all((isinstance(y, str) for y in s['參數'][:2])):
            if s['概念'] in _換.事件概念 or T.類(J.EN.get(s['概念'], s['概念'])) in ('流出', '流入', '變狀態'):
                q = s['參數']
                T.事件帳 |= {(q[0], q[1])} | ({(q[1], q[2]), (q[0], q[2])} if len(q) >= 3 and isinstance(q[2], str) else set())
    帳被問 = {(a, b) for a, b, t in 問到 - 定值 if not T.是標籤(t) or (str(t).strip().lower().startswith('after ') and str(t).strip().lower()[6:].strip() == T.末標.get((a, b)))}
    靜帳 = {(s2['參數'][0], s2['參數'][1]) for _, s2, *_ in 先 if s2 and s2['概念'] == '擁有' and (len(s2['參數']) >= 3) and all((isinstance(y, str) for y in s2['參數'][:3])) and _是數(s2['參數'][2]) and (len(s2['參數']) < 4 or str(s2['參數'][3]).strip() in 空 or T.是標籤(s2['參數'][3]))} - 帳被問
    T.事件當量 = 用事件引用[0]
    for 遍 in (0, 1):
        for k, (raw, s, 原文, 句號, 出處, 錯) in enumerate(先):
            是問 = bool(s) and s['概念'] in ('問題', '方程')
            if (遍 == 0) == 是問:
                continue
            行 = None
            if s is not None:
                try:
                    前 = len(T.多)
                    T.原行 = None
                    T.剛登 = None
                    整法 = None
                    if s['概念'] == '問題' and len(s['參數']) == 1 and isinstance(s['參數'][0], dict) and (s['參數'][0]['概念'] in ('floor', 'ceil', 'round', 'round_down', 'round_up')) and (len(s['參數'][0]['參數']) == 1):
                        整法 = {'floor': '下', 'round_down': '下', 'ceil': '上', 'round_up': '上', 'round': '四捨五入'}[s['參數'][0]['概念']]
                        s = {'概念': '問題', '參數': [s['參數'][0]['參數'][0]]}
                    if s['概念'] == '問題' and len(s['參數']) == 1 and isinstance(s['參數'][0], dict):
                        z = s['參數'][0]
                        zq = z.get('參數', [])
                        式格 = [y for y in zq if isinstance(y, dict)]
                        if z['概念'] not in J.NARY and (not T.運算(J.EN.get(z['概念'], z['概念']))) and (not T.形狀(J.EN.get(z['概念'], z['概念']))) and (z['概念'] not in ('個數', 'count', '子集比例', '比例份')) and (len(式格) == 1) and (len(zq) >= 2) and all((isinstance(y, str) and (not _是數(y)) and (y not in 未知) for y in zq if not isinstance(y, dict))) and (z['概念'] not in J.PARAMS or 式格[0]['概念'] in J.NARY or 式格[0]['概念'] in ('加', '減', '乘', '除')):
                            s = {'概念': '問題', '參數': [式格[0]]}
                    if s['概念'] in ('問題', '方程'):
                        試 = {'概念': s['概念'], '參數': [T.節(y) for y in s['參數']]}
                        if 整法:
                            試['取整'] = 整法
                        if _查(J, 試) is not None:
                            raise ValueError('方言：所求讀不進去')
                        行 = [試]
                    elif s['概念'] == '比例' and tuple((str(y).strip().lower() for y in s['參數'][0])) in T.比表 and (len(s['參數']) == 2):
                        行 = [{'概念': '比例', '參數': [list(s['參數'][0]), list(s['參數'][1])], '待配': True}]
                    else:
                        行 = [T.節(s, 事實=True)]
                        行 += T.額
                        T.額 = []
                    for c2, p2 in T.多[前:]:
                        鍵 = (p2[0], p2[1]) if c2 != '移轉' else (p2[0], p2[2])
                        if c2 == '不接':
                            if 鍵 in 帳被問:
                                del T.多[前:]
                                raise ValueError('方言：事件的量引用自己這本帳，時點對不準，不接')
                            continue
                        if 鍵 in 帳被問 or (鍵 in 有帳 and 鍵 not in 靜帳) or (c2 == '移轉' and (p2[1], p2[2]) in 帳被問):
                            行.append({'概念': c2, '參數': p2, '方言補': True})
                    del T.多[前:]
                    if T.剛登 and T.剛登[1] not in ('have', 'rate', 'price') and (not [x for x in 行 if x.get('方言補')]) and (T.原行 is None) and any((a == T.剛登[0] and (b in T.剛登[2] or (b.strip().lower() in _錢字 and (not _轉手非錢(T.剛登))) or _同名(b, ' '.join(T.剛登[2][1:2]))) for a, b in 帳被問)):
                        孤.append((T.剛登[0], T.剛登[1]))
                    if T.原行 is not None:
                        q = T.原行['參數']
                        鍵們 = [(q[0], q[1])] + ([(q[1], q[2]), (q[0], q[2])] if T.原行['概念'] == '移轉' else [])
                        if any((k2 in 帳被問 for k2 in 鍵們)):
                            行.append(T.原行)
                        T.原行 = None
                except _略過 as e:
                    行 = []
                    略.append((句號, raw.split(' "')[0][:80], str(e)))
                    if _事件未知接不上 and s and ('未知量的宣告' in str(e)) and (s['概念'] not in ('擁有', '問題', '方程', '速率', '單價')) and (len(s['參數']) >= 3) and all((isinstance(y, str) for y in s['參數'][:2])) and (s['概念'] in _換.事件概念 or T.類(J.EN.get(s['概念'], s['概念'])) in ('流出', '流入', '變狀態')):
                        q = s['參數']
                        if ({(q[0], q[1])} | ({(q[1], q[2]), (q[0], q[2])} if isinstance(q[2], str) else set())) & 帳被問:
                            孤.append((q[0], raw.split('(')[0].strip() + '（量未知的事件）'))
                except ValueError as e:
                    行, 錯 = (None, str(e))
            if 行 is None:
                硬 = s is None or s['概念'] in ('問題', '方程')
                if s is not None and (not 硬):
                    字 = [y for y in s['參數'] if isinstance(y, str) and (not _是數(y)) and (y not in 空) and (y not in 未知)]
                    硬 = any(((a, b) in 帳被問 for a in 字 for b in 字 if a != b))
                行 = [{'概念': '未讀', '參數': [原文 or raw, f'未讀：{錯}'], '可略': not 硬}]
                if 出處 == '常識':
                    行 = [{'概念': '未讀', '參數': [raw, '未讀：格式']}]
            for x in 行:
                x.update({'原文': 原文, '句號': 句號, '出處': 出處})
                if 出處 == '常識' and x['概念'] != '未讀':
                    x['已確認'] = True
            出.append((k, 行))
    卡 = [x for _, 行 in sorted(出, key=lambda t: t[0]) for x in 行]
    後 = [x for x in 卡 if x['概念'] == '擁有' and len(x['參數']) >= 4 and (x['參數'][3] == '現在') and _是數(x['參數'][2]) and all((isinstance(y, str) for y in x['參數'][:2])) and ((x['參數'][0], x['參數'][1]) in T.事件帳)]
    if 後:
        卡 = [x for x in 卡 if not any((x is y for y in 後)) and x['概念'] not in ('問題', '未讀')] + 後 + [x for x in 卡 if x['概念'] in ('問題', '未讀')]

    def 問時(x, 出):
        if isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == '擁有' and len(q) >= 4 and all((isinstance(y, str) for y in q[:2])) and isinstance(q[3], str):
                出.setdefault((q[0], q[1]), set()).add(q[3])
            for y in q:
                問時(y, 出)
        elif isinstance(x, list):
            for y in x:
                問時(y, 出)
    時們 = {}
    for x in 卡:
        問時(x, 時們)
    for x in 卡:
        if x['概念'] == '變化' and len(x['參數']) >= 4 and isinstance(x['參數'][3], str) and (x['參數'][3] not in 空) and all((isinstance(y, str) for y in x['參數'][:2])):
            if 時們.get((x['參數'][0], x['參數'][1]), set()) <= {'起', '現在', '—', '-'} and (x['參數'][0], x['參數'][1]) in 時們:
                x['參數'][3] = '—'
    先價 = [x for x in 卡 if x['概念'] == '單價' and len(x['參數']) >= 2 and isinstance(x['參數'][1], str) and _是數(x['參數'][1]) or (x['概念'] == '速率' and len(x['參數']) >= 3 and isinstance(x['參數'][2], str) and _是數(x['參數'][2]))]
    if 先價:
        卡 = 先價 + [x for x in 卡 if not any((x is y for y in 先價))]
    for x in 卡:
        q = x['參數']
        if x['概念'] == '移轉' and len(q) >= 5 and isinstance(q[4], str) and (q[4] not in 空) and all((isinstance(y, str) for y in q[:3])):
            if all((時們.get((h, q[2]), set()) <= {'起', '現在', '—', '-'} for h in (q[0], q[1]))):
                q[4] = '—'
    待 = [x for x in 卡 if x.get('待配')]
    if 待:
        from .詞形 import 詞組單數
        帳們 = set()

        def 收(x):
            if isinstance(x, dict):
                q = x.get('參數', [])
                if x['概念'] in ('擁有', '變化') and len(q) >= 2 and all((isinstance(y, str) for y in q[:2])) and (not x.get('方言量')) and (q[0] not in T.量):
                    帳們.add((q[0], q[1]))
                for y in q:
                    收(y)
            elif isinstance(x, list):
                for y in x:
                    收(y)
        for x in 卡:
            if not x.get('待配'):
                收(x)

        def 同(a, b):
            a, b = (詞組單數(a.strip().lower()), 詞組單數(b.strip().lower()))
            return a == b or set(a.split()) <= set(b.split()) or set(b.split()) <= set(a.split())
        for x in 待:
            名單, 數 = x['參數']
            配 = None
            當物 = [{(h, i) for h, i in 帳們 if 同(i, m)} for m in 名單]
            當人 = [{(h, i) for h, i in 帳們 if h.split('｜')[0].strip().lower() == m.strip().lower()} for m in 名單]
            共主 = set.intersection(*[{h for h, _ in g} for g in 當物 if g]) if sum((1 for g in 當物 if g)) >= 2 else set()
            共物 = set.intersection(*[{i for _, i in g} for g in 當人 if g]) if sum((1 for g in 當人 if g)) >= 2 else set()
            if len(共主) == 1 and (not 共物):
                主 = next(iter(共主))
                物們 = [next((i for h, i in sorted(g) if h == 主), m) for g, m in zip(當物, 名單)]
                if len(set(物們)) == len(物們):
                    配 = {'概念': '比例', '參數': [物們, 數, 主], '比物': True}
            elif len(共物) == 1 and (not 共主):
                物 = next(iter(共物))
                人們 = [next((h for h, i in sorted(g) if i == 物), m) for g, m in zip(當人, 名單)]
                if len(set(人們)) == len(人們):
                    配 = {'概念': '比例', '參數': [人們, 數, 物]}
            x.pop('待配')
            if 配:
                x.update(配)
                x['方言補'] = '比例配帳'
            elif tuple((str(y).strip().lower() for y in 名單)) in T.比用:
                x.update({'概念': '未讀', '參數': [x.get('原文') or '', '未讀：比例（式子裡用掉了）'], '可略': True})
            else:
                x.update({'概念': '未讀', '參數': [x.get('原文') or '', '未讀：方言：比例配不到帳'], '可略': True})
        動 = [x for x in 卡 if x.get('方言補') == '比例配帳']
        卡 = [x for x in 卡 if not any((x is y for y in 動)) and x['概念'] not in ('問題', '未讀')] + 動 + [x for x in 卡 if x['概念'] in ('問題', '未讀')]
    有起 = {(x['參數'][0], x['參數'][1]) for x in 卡 if x['概念'] == '擁有' and isinstance(x['參數'][2], (str, dict)) and (x['參數'][2] not in 未知) and all((isinstance(y, str) for y in x['參數'][:2]))}
    問起 = {(a, b) for a, b, t in 問到 if str(t).strip().lower() in _起詞 + ('起',)}
    比員 = {(str(m), x['參數'][2]) for x in 卡 if x['概念'] == '比例' and x.get('方言補') == '比例配帳' and (len(x['參數']) >= 3) and isinstance(x['參數'][2], str) and (not x.get('比物')) for m in x['參數'][0]}
    for 主, 物 in sorted(帳被問 & T.事件帳 - 有起 - 問起 - 比員):
        卡.insert(0, {'概念': '擁有', '參數': [主, 物, '0', '起'], '原文': None, '句號': None, '出處': '常識', '已確認': True, '方言補': '沒說起始當 0'})
    用帳 = set()

    def 收帳(x, 頂):
        if isinstance(x, dict):
            q = x.get('參數', [])
            if x['概念'] == '擁有' and len(q) >= 2 and all((isinstance(y, str) for y in q[:2])):
                用帳.add((q[0], q[1]))
            if x['概念'] == '變化' and (not 頂) and (len(q) >= 2) and all((isinstance(y, str) for y in q[:2])):
                用帳.add((q[0], q[1]))
            if x['概念'] == '移轉' and len(q) >= 3 and all((isinstance(y, str) for y in q[:3])):
                用帳.add((q[0], q[2]))
                用帳.add((q[1], q[2]))
            for y in q:
                收帳(y, False)
        elif isinstance(x, list):
            for y in x:
                收帳(y, False)
    for x in 卡:
        收帳(x, True)
    for x in 卡:
        q = x['參數']
        if x['概念'] == '變化' and len(q) >= 3 and all((isinstance(y, str) for y in q[:2])) and ((q[0], q[1]) not in 用帳):
            問主 = {a for a, b in 帳被問 | {(a2, b2) for a2, b2, t2 in 問到 - 定值 if str(t2).strip().lower() in _起詞 + _今詞} if b == q[1] and a != q[0]}
            from .詞形 import 詞組單數
            主字 = {詞組單數(w) for w in str(q[0]).lower().split()}
            if any((主字 & {詞組單數(w) for w in str(i2).lower().split()} for h2, i2 in 用帳 | 有帳 if h2 in 問主)):
                孤.append((q[0], 'change（別人帳上的 ' + q[1] + '）'))
    if T.倍行:
        用到 = set()

        def 收名(x):
            if isinstance(x, dict):
                if x['概念'] == '擁有' and x['參數'][2:3] and (x['參數'][2] in 未知):
                    用到.add(x['參數'][0])
                for y in x.get('參數', []):
                    收名(y)
            elif isinstance(x, list):
                for y in x:
                    收名(y)
        for x in 卡:
            收名(x)
        for 名2, 謂2, 字2 in T.倍行:
            if 名2 not in 用到 and any((b in 字2 for _, b in 帳被問)):
                孤.append((字2[0] if 字2 else '', 謂2))
    if 孤:
        for x in 卡:
            if x['概念'] == '問題':
                x.update({'概念': '未讀', '參數': [x.get('原文') or '', f'未讀：方言：{孤[0][0]} 的帳有人問，但「{孤[0][1]}」這件事接不上帳']})
    for x in 卡:
        q = x['參數']
        if x['概念'] == '移轉' and len(q) >= 4 and isinstance(q[3], dict) and (q[3].get('概念') == '比例份') and (q[3]['參數'][:2] == ['現在', '？']) and all((isinstance(y, str) for y in q[:3])):
            今 = [y for y in 卡 if y['概念'] == '擁有' and y['參數'][:2] == [q[0], q[2]] and isinstance(y['參數'][2], str) and _是數(y['參數'][2]) and (len(y['參數']) >= 4) and (y['參數'][3] == '現在')]
            問起2 = any((y['概念'] == '問題' and isinstance(y['參數'][0], dict) and (y['參數'][0].get('概念') == '擁有') and (y['參數'][0]['參數'][:2] == [q[0], q[2]]) and (y['參數'][0]['參數'][3:4] == ['起']) for y in 卡))
            if len(今) == 1 and 問起2:
                try:
                    q[3] = _乘字(q[3]['參數'][2], 今[0]['參數'][2])
                    記暫('暫11', f'{q[0]} 給 {q[1]}：{q[3]}')
                except Exception:
                    pass
    已組 = any((x['概念'] == '問題' and x['參數'] and isinstance(x['參數'][0], dict) and (x['參數'][0].get('概念') in J.NARY) for x in 卡))
    守因 = _只問守門(行們) if not 孤 and (not 已組) and (not _單位記) else None
    if 守因:
        for x in 卡:
            if x['概念'] == '問題':
                x.update({'概念': '未讀', '參數': [x.get('原文') or '', '未讀：方言：只問守門：' + 守因]})
    if 卡 and 暫用:
        卡[0]['方言暫定'] = 暫用
    if 卡 and 略:
        卡[0]['方言略過'] = 略
    return 卡
