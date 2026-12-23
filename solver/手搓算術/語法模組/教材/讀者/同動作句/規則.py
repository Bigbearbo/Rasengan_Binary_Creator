# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '同動作句'
_倍 = '(?:' + '|'.join(sorted(map(re.escape, _表['倍字']), key=len, reverse=True)) + '|\\d+(?:\\.\\d+)? times|\\d+/\\d+)'
_時 = _表['時'].replace('{星期}', _表['星期']).replace('{月}', _表['月'])
_時首 = re.compile(f'^({_時}),? ', re.I)
_時尾 = re.compile(f',? ({_時})$', re.I)
_總尾 = re.compile(f",? ({_表['總時']})$", re.I)
_總首 = re.compile(f"^({_表['總時']}),? ", re.I)
_不碰 = re.compile(_表['不碰'].replace('{色}', '[a-z]+'), re.I)
_去尾 = re.compile(_表['尾可去'])
_去中 = re.compile(_表['句中去'])
_代 = set(_表['人代'])
_冠 = '|'.join(_表['冠'])
_主式 = f'(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|(?i:{_冠}) [a-z]+|(?i:he|she|they|I|we))'
_有量 = re.compile(f"\\d|\\b(?:{'|'.join(_表['倍字'])}|some|rest|others?|same|as many|as much|more|fewer|less|another|each|both)\\b", re.I)

class 不懂(Exception):
    pass

class 守門(Exception):
    pass

def _原形(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) or w.lower()

def _單(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def _值(s: str) -> F:
    return F(s.replace(',', '').lstrip('$'))

def _倍值(s: str) -> F:
    return F(_表['倍字'][s]) if s in _表['倍字'] else F(s.split()[0])

def _時鍵(s):
    return re.sub('^(?:on|in|at|for) (?:the )?|^the ', '', s.strip().lower()) if s else None

class _題:

    def __init__(self):
        self.筆 = []
        self.動 = self.物 = None
        self.末主 = None
        self.人們 = []

    def 主(self, s: str) -> tuple:
        if s.lower() in _代:
            if not self.末主:
                raise 不懂('代名詞沒有前面的人')
            if (s.lower() in ('they', 'we')) != (len(self.末主) > 1):
                if s.lower() in ('they', 'we') and len(self.人們) > 1:
                    return tuple(self.人們)
                raise 不懂('代名詞人數不合')
            return self.末主
        名 = re.sub(f'^(?:{_冠}) ', '', s, flags=re.I)
        名 = next((p for p in self.人們 if p == 名 or p.split()[0] == 名 or p == 名.split()[0]), 名)
        if 名 not in self.人們:
            self.人們.append(名)
        return (名,)

    def 物名(self, s: str | None):
        if not s:
            return None
        詞 = s.split()
        核 = 'one' if 詞[-1] == 'ones' else _單(詞[-1])
        if 核 == 'one':
            核 = self.物 or 核
        if self.物 is None:
            self.物 = 核
        if 核 != self.物:
            raise 不懂(f'東西不同：{核}／{self.物}')
        return ' '.join(詞[:-1]).lower() or None

    def 動詞(self, w: str):
        d = _原形(w)
        if d in _表['非動']:
            raise 不懂('不是動作')
        if self.動 is None:
            self.動 = d
        if d != self.動:
            raise 不懂(f'動詞不同：{d}／{self.動}')

    def 加(self, 主, 時, 種, **k):
        鍵 = (主, 時, 種)
        if any(((b['主'], b['時'], b['種']) == 鍵 and (not k.get('又')) for b in self.筆)):
            raise 不懂(f'同一筆講了兩次：{鍵}')
        b = dict(主=主, 時=時, 種=種, 號=len(self.筆), **k)
        self.筆.append(b)
        return b

    def 找(self, 主, 時, 種=None):
        們 = [b for b in self.筆 if b['主'] == 主 and (時 is None or b['時'] == 時) and (b['種'] == 種) and (not b.get('總'))]
        if len(們) != 1:
            raise 不懂(f'比的對象不是剛好一筆：{主} {時}')
        return 們[0]['號']
_物式 = '(?:(?!as\\b|than\\b|and\\b|that\\b|the\\b|more\\b|fewer\\b|less\\b|of\\b|in\\b|on\\b|at\\b|which\\b|including\\b)[a-z][a-z-]*(?: (?!as\\b|than\\b|and\\b|that\\b|more\\b|fewer\\b|less\\b|in\\b|on\\b|at\\b|which\\b|including\\b|of\\b)[a-z][a-z-]*){0,2}(?: of [a-z]+)?)'
_比對式 = f"(?P<對>{_主式}|(?:{'|'.join(_表['比代時'])})|{_時})(?: (?:did|does|had|has|do))?"

def _編(s: str):
    s = s.replace('{比對}', '§').replace('{倍}', _倍).replace('{數}', _表['數'])
    n = [0]

    def 物(_):
        n[0] += 1
        return f'(?P<物{n[0]}>{_物式})'
    s = re.sub('\\{物\\}', 物, s)
    k = [0]

    def 對(_):
        k[0] += 1
        return _比對式.replace('(?P<對>', f'(?P<對{k[0]}>')
    return re.compile(re.sub('§', 對, s) + '$', 0)
_量們 = [(型, _編(s)) for 型, s in _表['量說法']]

def _讀量(題: _題, s: str) -> dict:
    s = s.strip()
    for 型, 式 in _量們:
        m = 式.match(s)
        if not m:
            continue
        g = m.groupdict()
        物 = next((v for k, v in g.items() if k.startswith('物') and v), None)
        if '$' in s and (not 物):
            物 = 'dollars'
        對 = next((v for k, v in g.items() if k.startswith('對') and v), None)
        r = {'型': '比' if 型 == '同' else 型, '物': 物, '對': 對, '那': bool(re.search('\\bthat\\b', s))}
        if g.get('數'):
            r['數'] = _值(g['數'])
        r['倍'], r['倍文'] = (_倍值(g['倍']), g['倍']) if g.get('倍') else (F(1), None)
        r['差'] = _值(g['差']) * (-1 if (g.get('向') or g.get('向二')) in ('fewer', 'less') else 1) if g.get('差') else F(0)
        return r
    raise 不懂(f'量說法不認得：{s}')

def _收(題: _題, 主: tuple, 時, 量: dict, 總=False, 各=False):
    種 = 題.物名(量['物'])
    if 種 and 種.split()[0] in ('more', 'of'):
        raise 不懂('物名怪')
    主們 = [(p,) for p in 主] if 各 else [主]
    for 一 in 主們:
        k = {'總': True} if 總 else {}
        if 量['型'] == '數':
            題.加(一, 時, 種, 值=量['數'], **k)
        elif 量['型'] == '又':
            題.加(一, 時, 種, 值=量['數'], 又=True, **k)
        elif 量['型'] == '某':
            題.加(一, 時, 種, 值=None, **k)
        elif 量['型'] == '剩':
            題.加(一, 時, 種, 剩=True)
        else:
            對 = 量['對']
            if 對 is None:
                if 總 or not 題.筆:
                    raise 不懂('沒有前面那一筆')
                底 = 題.筆[-1]['號']
                if 量['差'] and 量['倍'] == 1 and (題.筆[-1]['主'] == 一) and (not 量['那']):
                    raise 不懂('N more 是又多，還是比前一筆多，說不準')
            elif 對.lower() in _表['比代時']:
                前 = [b for b in 題.筆 if b['主'] == 一 and b['時']]
                if not 前:
                    raise 不懂('沒有前一天')
                底 = 前[-1]['號']
            elif re.fullmatch(_時, 對, re.I):
                底 = 題.找(一, _時鍵(對))
            else:
                比主 = 題.主(對)
                底 = 題.找(比主, 時) if any((b['主'] == 比主 and b['時'] == 時 for b in 題.筆)) else 題.找(比主, None)
            題.加(一, 時, 種, 底=底, 倍=量['倍'], 差=量['差'], 倍文=量['倍文'])
_頭 = re.compile(f'^(?P<主>{_主式}(?:(?:, {_主式})*,? and {_主式})?)(?: (?P<各>each|both|all))? (?P<動>[a-z]+(?: (?:up|out))?) (?P<量>.+)$')

def _拆主(題, s):
    們 = re.split(',? and |, ', s)
    主 = ()
    for x in 們:
        主 += 題.主(x)
    return 主

def _剝(s: str):
    時 = None
    總 = False
    for _ in range(4):
        for 式, 是總 in ((_時首, 0), (_時尾, 0), (_總尾, 1), (_總首, 1)):
            t = s if 式 in (_時首, _總首) else ' ' + s
            if 式 in (_時首, _總首):
                t = s + ' '
            m = 式.search(t)
            if m:
                s = (t[:m.start()] + t[m.end():]).strip(' ,')
                if 是總:
                    總 = True
                else:
                    if 時:
                        raise 不懂('兩個時候')
                    時 = _時鍵(m[1])
        t = _去尾.sub('', s)
        if t == s:
            break
        s = t
    return (s, 時, 總)

def _讀子句(題: _題, s: str, 前主, 前各):
    s = _去中.sub('', s.strip(' ,'))
    比尾 = re.search(f'\\b(?:than|as) (?:did )?({_時})$', s, re.I)
    s0, 時, 總 = (s, None, False) if 比尾 else _剝(s)
    if 比尾:
        m = re.match(f'^(.*?),? ({_時}) ((?:than|as) .+)$', s, re.I)
        if m:
            s0, 時 = (f'{m[1]} {m[3]}', _時鍵(m[2]))
        else:
            m = _時首.match(s)
            if m:
                s0, 時 = (s[m.end():], _時鍵(m[1]))
    m = _頭.match(s0)
    if m and _原形(m['動']) not in _表['非動']:
        try:
            量 = _讀量(題, m['量'])
            主 = _拆主(題, m['主'])
            題.動詞(m['動'].split()[0])
            各 = m['各'] in ('each', 'both', 'all')
            if len(主) > 1 and (not 各) and (not 總):
                raise 不懂('兩人一起還是各自，沒說')
            _收(題, 主, 時, 量, 總=總, 各=各 and (not 總))
            題.末主 = 主
            return (主, 各)
        except 不懂:
            if 前主 is None:
                raise
    if 前主 is None or 題.動 is None:
        raise 不懂(f'讀不懂：{s}')
    m = re.match(f'^(?P<主>{_主式}) (?P<量>.+)$', s0)
    if m and m['主'].lower() not in _代 and (not re.match('(?i)the (?:rest|other|same|remaining)', s0)):
        主 = 題.主(m['主'])
        _收(題, 主, 時, _讀量(題, m['量']))
        題.末主 = 主
        return (主, False)
    _收(題, 前主, 時, _讀量(題, s0), 各=前各)
    return (前主, 前各)

def _切(s: str) -> list[str]:
    return [x for x in re.split(',? (?:and|but|while) (?=(?:then |also )?(?!each\\b|both\\b))|; |, (?=(?:another )?\\$?\\d)', s) if x]

def _合切(段: list[str]) -> list[list[str]]:
    出 = [段]
    for i in range(len(段) - 1):
        出.append(段[:i] + [段[i] + ' and ' + 段[i + 1]] + 段[i + 2:])
    if len(段) > 2:
        出.append([' and '.join(段)])
    return 出

def _存(題):
    return ([dict(b) for b in 題.筆], 題.動, 題.物, 題.末主, list(題.人們))

def _回(題, 存):
    題.筆, 題.動, 題.物, 題.末主, 題.人們 = ([dict(b) for b in 存[0]], *存[1:4], list(存[4]))

def _讀種句(題: _題, s: str) -> bool:
    段 = re.split(',? (?:and|while) ', s)
    式 = re.compile(f"^(?:(?P<數>{_表['數']}) of (?:them|the {_物式})|(?P<剩>the (?:rest|others|other {_物式}|remaining {_物式}))) (?:were|was|are) (?P<種>[a-z]+)$", re.I)
    們 = [式.match(x.strip()) for x in 段]
    if not all(們) or len([b for b in 題.筆 if b['種'] is None]) != 1:
        return False
    底 = 題.筆[0]
    for m in 們:
        題.加(底['主'], 底['時'], m['種'].lower(), **{'剩': True} if m['剩'] else {'值': _值(m['數'])}, 分=底['號'])
    return True

def _讀敘(題: _題, 句: str):
    s = 句.strip().rstrip('.!')
    if _讀種句(題, s):
        return
    m = re.match('^(.*?), (which (?:is|was) .+|including .+)$', s)
    附 = None
    if m:
        s, 附 = (m[1], m[2])
    末 = None
    存 = _存(題)
    for 段們 in _合切(_切(s)):
        _回(題, 存)
        try:
            主, 各 = (None, False)
            for x in 段們:
                主, 各 = _讀子句(題, x, 主, 各)
            末 = None
            break
        except 不懂 as e:
            末 = e
    if 末:
        raise 末
    if not 附:
        return
    底 = 題.筆[-1]
    if 附.startswith('including'):
        m = re.match(f"^including ({_表['數']}) ([a-z]+)(?: ones| {_物式})?$", 附)
        if not m or 底['種']:
            raise 不懂('including 讀不懂')
        題.加(底['主'], 底['時'], m[2].lower(), 值=_值(m[1]), 分=底['號'])
        return
    量 = _讀量(題, re.sub('^which (?:is|was) ', '', 附))
    if 量['型'] != '比' or not 量['對'] or re.fullmatch(_時, 量['對'], re.I):
        raise 不懂('which is 後面不是比別人')
    主 = 題.主(量['對'])
    if any((b['主'] == 主 for b in 題.筆)):
        raise 不懂('比的人前面講過了')
    新 = 題.加(主, 底['時'], 底['種'], 值=None)
    新['倒'], 新['倍文'] = ((底['號'], 量['倍'], 量['差']), 量['倍文'])

def _讀問(題: _題, 句: str) -> dict:
    s = 句.strip().rstrip('?')
    s = re.sub(f"^(?:{_表['總時']}),? h", 'H', s, flags=re.I)
    m = re.match(f'^How (?:many|much)(?P<多> more| fewer)?(?: of the)?(?: (?P<物>{_物式}))?(?: (?P<多二>more|fewer))? (?:did|does|do|have|has|had) (?P<主>{_主式}(?:(?:, {_主式})*,? and {_主式})?) (?P<動>[a-z]+)(?P<後> .+)?$', s)
    if not m:
        m2 = re.match(f'^How many(?: of the)?(?: (?P<物>{_物式}))? (?:were|are) (?P<非>not )?(?P<種>[a-z]+)$', s)
        if not m2 or not 題.筆:
            raise 不懂('問句讀不懂')
        if m2['物']:
            題.物名(m2['物'])
        種 = m2['種'].lower()
        底 = next((b for b in 題.筆 if b['種'] is None), None)
        if not 底:
            raise 不懂('沒有整體')
        有 = [b for b in 題.筆 if b['種'] == 種]
        if m2['非']:
            if len(有) != 1:
                raise 不懂('不是哪一種說不準')
            return {'問': '其餘', '整': 底['號'], '扣': [有[0]['號']]}
        if len(有) != 1:
            raise 不懂('沒這一種')
        return {'問': '筆', '筆': [有[0]['號']]}
    題.動詞(m['動'])
    物 = m['物']
    if s.startswith('How much') and (not 物 or 物 == 'money'):
        物 = 'dollars'
    種 = 題.物名(物) if 物 else None
    後 = (m['後'] or '').strip()
    多 = (m['多'] or m['多二'] or '').strip()
    if 多:
        m3 = re.match(f'^(?:(?P<時>{_時}) )?than (?P<對>{_主式}|{_時})(?: did)?$', 後, re.I)
        if not m3:
            raise 不懂('比差問句讀不懂')
        主 = 題.主(m['主'])
        if re.fullmatch(_時, m3['對'], re.I):
            if not m3['時']:
                raise 不懂('沒說哪個時候')
            甲, 乙 = (_總筆(題, 主, _時鍵(m3['時']), 種), _總筆(題, 主, _時鍵(m3['對']), 種))
        else:
            t = _時鍵(m3['時'])
            甲, 乙 = (_總筆(題, 主, t, 種), _總筆(題, 題.主(m3['對']), t, 種))
        return {'問': '差', '甲': 甲, '乙': 乙, '反': 多 == 'fewer'}
    後, 時, _總 = _剝(後) if 後 else ('', None, False)
    if 後:
        raise 不懂(f'問句尾讀不懂：{後}')
    主 = _拆主(題, m['主'])
    筆 = []
    for p in 主:
        筆 += _總筆(題, (p,), 時, 種) if (p,) in {b['主'] for b in 題.筆} else []
    if len(主) > 1 and any(((p,) not in {b['主'] for b in 題.筆} for p in 主)):
        合 = [b['號'] for b in 題.筆 if b['主'] == 主 and b.get('總')]
        if len(合) != 1:
            raise 不懂('有人沒講過')
        筆 = 合
    if not 筆:
        raise 不懂('問的那一筆沒講過')
    return {'問': '筆', '筆': 筆}

def _總筆(題: _題, 主, 時, 種) -> list:
    們 = [b for b in 題.筆 if b['主'] == 主 and (時 is None or b['時'] == 時)]
    if 種:
        if 們 and all((b['種'] and b['種'] != 種 for b in 們)):
            raise 守門(f"問的是 {種} 的，題目只講了 {'、'.join(sorted({b['種'] for b in 們}))}")
        們 = [b for b in 們 if b['種'] == 種]
    else:
        整 = [b for b in 們 if b.get('總')]
        if 整 and 時 is None:
            return [整[0]['號']]
        們 = [b for b in 們 if '分' not in b and (not b.get('總'))]
        有種 = [b for b in 們 if b['種']]
        if 有種 and len(有種) != len(們):
            raise 不懂('有的有說種類、有的沒有')
    if not 們:
        raise 不懂(f'沒講過：{主} {時} {種}')
    if len(們) > 1 and 題.動 in _表['狀態動'] and (len({b['時'] for b in 們}) > 1):
        raise 不懂('不同時候的「有」不能加')
    if 時 is None and any((b['時'] for b in 們)) and any((b['時'] is None for b in 們)) and (not any((b.get('又') for b in 們))):
        raise 不懂('有的有說時候、有的沒有')
    return [b['號'] for b in 們]

@functools.lru_cache(maxsize=64)
def _規劃(句們: tuple):
    if len(句們) < 2 or _不碰.search(' '.join(句們)):
        return None
    題 = _題()
    try:
        讀到 = []
        for i, s in enumerate(句們[:-1]):
            if _有量.search(s):
                _讀敘(題, s)
                讀到.append(i)
        問 = _讀問(題, 句們[-1])
        m = re.search('(?i)\\b(?:in|over|during|for|on) (?:the |those |these |all )?(two|three|four|five|six|seven|\\d+) (?:days|weeks|months|years)\\b', 句們[-1])
        時們 = {b['時'] for b in 題.筆 if b['時']}
        if m and 時們 and (len(時們) != ({'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7}.get(m[1].lower()) or int(m[1]))):
            raise 守門(f'問的是 {m[1]} 天（週、月），題目講了 {len(時們)} 個')
        裝 = {b['種'] for b in 題.筆 if (b['種'] or '').endswith(' of')}
        if 裝 and (len({b['種'] for b in 題.筆}) > 1 or not re.search(f'(?i)\\b{re.escape(next(iter(裝)))}\\b|\\bhow many {re.escape(next(iter(裝)).split()[-2])}\\b', 句們[-1])):
            raise 不懂('4 boxes of gloves：數的是盒子，不是手套')
        for b in 題.筆:
            if b.get('剩'):
                if '分' in b:
                    b['整'] = b['分']
                    b['扣'] = [c['號'] for c in 題.筆 if c.get('分') == b['分'] and c is not b]
                else:
                    整 = [c for c in 題.筆 if c.get('總') and set(b['主']) <= set(c['主'])]
                    if len(整) != 1:
                        raise 不懂('the rest 沒有整體')
                    b['整'] = 整[0]['號']
                    b['扣'] = [c['號'] for c in 題.筆 if set(c['主']) <= set(整[0]['主']) and (not c.get('總')) and ('分' not in c) and (c is not b)]
                if not b['扣'] or any((題.筆[c].get('剩') for c in b['扣'])):
                    raise 不懂('the rest 扣什麼說不準')
        只講一次 = all(('值' in b and b['值'] is not None and (not b.get('又')) and (not b.get('總')) and ('分' not in b) for b in 題.筆))
        if 只講一次 and 問['問'] == '筆' and (len(題.筆) == 1):
            return None
        if 只講一次 and 題.動 in _表['狀態動'] and (not any((b['時'] for b in 題.筆))):
            return None
    except 不懂:
        return None
    except 守門 as e:
        return str(e)
    return {'題': 題, '問': 問, '讀到': 讀到}

def _寫(讀者, 句號, 角色, *事, 文=None):
    import 教材
    簿 = 讀者.簿
    ID = f'SA{句號}.{len(簿.事實) + 1}'
    簿.事實.append((事[0], ID, *事[1:]))
    簿.行角色[ID] = f'角色={角色} 句{句號}' + (f' "{文}"' if 文 else '')
    教材.註(簿, ID, _名)

def _新(讀者, 頭, 值=None):
    n = 讀者.簿.新量名(頭)
    讀者.簿.量名[n] = 值
    return n

def _比(讀者, 句號, 甲, 乙, 倍, 差, 物, 文=None):
    底 = 乙
    if 倍 != 1 or not 差:
        底 = _新(讀者, '倍') if 差 else 甲
        _寫(讀者, 句號, '幾倍', '比較', 讀者.t, 底, 乙, 讀者.簿.物號(物), '倍', 倍, 文=文)
    if 差:
        d = _新(讀者, '差', abs(差))
        大, 小 = (甲, 底) if 差 > 0 else (底, 甲)
        _寫(讀者, 句號, '相差', '加總', 讀者.t, 大, [小, d])

def _寫全部(讀者, 句號, 案):
    題 = 案['題']
    物 = 題.物 or 'unit'
    量 = {b['號']: _新(讀者, '筆') for b in 題.筆}
    for b in 題.筆:
        q = 量[b['號']]
        if b.get('剩'):
            _寫(讀者, 句號, '其餘', '加總', 讀者.t, 量[b['整']], [q, *[量[c] for c in b['扣']]])
        elif '底' in b:
            _比(讀者, 句號, q, 量[b['底']], b['倍'], b['差'], 物, b.get('倍文'))
        elif b.get('倒'):
            底, 倍, 差 = b['倒']
            _比(讀者, 句號, 量[底], q, 倍, 差, 物, b.get('倍文'))
        elif b['值'] is not None:
            _寫(讀者, 句號, '一筆', '加總', 讀者.t, q, [_新(讀者, '值', b['值'])])
    for b in 題.筆:
        if b.get('總'):
            下 = [c for c in 題.筆 if set(c['主']) <= set(b['主']) and (not c.get('總')) and ('分' not in c)]
            if 下 and (not any((c.get('剩') for c in 下))):
                _寫(讀者, 句號, '整體', '加總', 讀者.t, 量[b['號']], [量[c['號']] for c in 下])
    return 量

def _選問(讀者, 案, 量):

    def 選(_問句):
        問, 末 = (案['問'], len(讀者.句們) - 1)

        def 合(筆):
            if len(筆) == 1:
                return 量[筆[0]]
            n = _新(讀者, '合')
            _寫(讀者, 末, '合計', '加總', 讀者.t, n, [量[i] for i in 筆])
            return n
        if 問['問'] == '筆':
            return ('量', 合(問['筆']))
        if 問['問'] == '其餘':
            n = _新(讀者, '餘')
            _寫(讀者, 末, '其餘', '加總', 讀者.t, 量[問['整']], [n, *[量[i] for i in 問['扣']]])
            return ('量', n)
        甲, 乙 = (合(問['甲']), 合(問['乙']))
        if 問['反']:
            甲, 乙 = (乙, 甲)
        n = _新(讀者, '差')
        _寫(讀者, 末, '相差', '加總', 讀者.t, 甲, [乙, n])
        return ('量', n)
    return 選

def 讀(讀者, 句號: int, 句: str):
    import 每句出事實 as M
    句們 = tuple(getattr(讀者, '句們', None) or ())
    原 = tuple((x for x in re.split('(?<=[.!?])\\s+', (getattr(讀者, '原文', '') or '').strip()) if x))
    案 = _規劃(原)
    if isinstance(案, str):
        return f'【規則守門】{案}' if _有量.search(句) else '不歸'
    if 案 and len(原) != len(句們):
        案 = {**案, '讀到': list(range(len(句們) - 1))}
    案 = 案 or (_規劃(句們) if 句們 else None)
    if not 案 or isinstance(案, str) or 句號 not in 案['讀到']:
        return '不歸'
    for x in M._數們(句):
        讀者.簿.數格[句號, x[0]] = {'格': '筆', '值': x[2], '文': x[3], '主': '*', '物': 案['題'].物 or 'unit', '角色': '比較倍' if re.match('\\s*times\\b', 句[x[1]:]) else '一筆'}
    if 句號 != 案['讀到'][0]:
        return None
    量 = _寫全部(讀者, 句號, 案)
    讀者.簿.整題讀 = _名
    標們 = [x for x in getattr(讀者, '教材問標', None) or [] if x.get('來源') != _名]
    讀者.教材問標 = [{'來源': _名, '優先': True, '選': _選問(讀者, 案, 量)}, *標們]
    return None
