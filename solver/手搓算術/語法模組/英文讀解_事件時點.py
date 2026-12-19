# -*- coding: utf-8 -*-
import re
from dataclasses import dataclass
from fractions import Fraction
import 句子成分
from 分層.底層 import 世界
from 分層.詞形 import 單數
from 分層.轉換層 import 拒, 換算率
from 英文讀解_七六順位 import _詞數
import 題文正規
_人詞 = '(?!(?:no|never|not|does|did|only|may|might|would|could|can|cannot|plans?)\\b)[a-z]+'
_人 = f'(?:an?|the) {_人詞}(?: {_人詞})?'
_名 = '[a-z]+(?: [a-z]+){0,2}?'
_N = '\\d+(?:\\.\\d+)?|' + '|'.join(_詞數)
_液量 = 'liters?|litres?|milliliters?|millilitres?|ml|l|gallons?'
_處 = f'(?:the |an? )?(?:same )?(?:{_名}|it|there)'
_起量 = re.compile(f'(?P<人>{_人}) (?P<動>starts with|begins with|has|packs) (?P<值>{_N}) (?P<量>{_名})(?: (?P<向>on|in) (?P<處>{_處}))?(?: before the trip| at opening| at the start of the day| in the morning)?')
_實事 = 'returns?|receives?|gets?|gives? away|hands? out|removes?|takes?|places?|adds?|puts?|pours? out|pours?'
_事件式 = re.compile(f'(?:(?P<人>{_人}|she|he|they|its [a-z]+) )?(?:later |then )?(?P<動>{_實事}) (?P<值>{_N})(?: new| more)?(?P<量>.*?)(?P<尾> (?:off|out|into|in|on|to|from|back|later|at|for)\\b.*)?')
_時間尾 = re.compile('(?: later| at (?:lunch|lunchtime|noon|the trailhead)| to carve them| for a class)$')
_搬尾 = re.compile(f'(?P<向>off|out of|from|into|in|on|to|back on|back into) (?P<處>{_處})')
_問處 = re.compile(f'how many (?P<量>{_名}) are (?:(?:left|still) )?(?:on|in) (?:the )?(?P<處>{_名})')
_問人 = re.compile(f'how many (?P<量>{_名}) (?:does|did) (?P<人>she|he|they|{_人}) have(?: left)?')
_問前置 = re.compile(f'(?P<向>before|after) (?P<錨>[^,]+), how many(?: (?P<量>{_名}))? are (?:still|left) (?:on|in) (?:the )?(?P<處>{_名})')
_詢事 = 'returns?|returning|receives?|receiving|gets?|getting|gives? away|giving away|hands? out|handing out|removes?|removing|takes?|taking|places?|placing|adds?|adding|puts?|putting|pours?|pouring|poured'
_錨 = re.compile(f'(?:(?P<人>{_人}|she|he|they) )?(?P<動>{_詢事})\\b(?P<其餘>.*)')
_提問切 = re.compile('\\s+(?:(?:just|immediately|right) )?(?=before |after |at the point when |when )')
_數字 = re.compile(f'(?<![\\w.])(?:{_N})(?![\\w.])')
_兩件切 = re.compile(f',?\\s+(?:and (?:then )?|then )(?=(?:(?:she|he|they) )?(?:later )?(?:{_實事}) )')
_液名 = re.compile(f'(?P<單>{_液量})(?: of (?:fresh )?(?P<物>{_名}))?')

@dataclass(frozen=True)
class 存量:
    人: str
    物: str
    處: str
    單: str
    數: Fraction

@dataclass(frozen=True)
class 事件:
    動: str
    數: Fraction
    改變: Fraction
    原句: str
    需對回取出: bool

def _數(s):
    return Fraction(_詞數[s] if s in _詞數 else s)

def _去冠(s):
    return re.sub('^(?:(?:an?|the|same) )+', '', s.strip())

def _主人已知(詞, 存):
    return not 詞 or 詞 in {'he', 'she', 'they'} or _去冠(詞) == 存.人

def _同處(詞, 存):
    處 = _去冠(詞)
    return bool(存.處) and 處 in {存.處, 存.處.rsplit(' ', 1)[-1]}

def _存量(句):
    m = _起量.fullmatch(句)
    if not m or (m['動'] == 'packs' and (m['處'] or not 句.endswith('before the trip'))):
        return None
    物, 單 = (m['量'], '')
    if (液 := _液名.fullmatch(物)):
        if not 液['物']:
            return None
        物, 單 = (液['物'], 液['單'])
    值 = _數(m['值'])
    if not 單 and 值.denominator != 1:
        return None
    return 存量(_去冠(m['人']), 單數(物), _去冠(m['處'] or ''), 單, 值)

def _動詞(詞, 尾):
    key = 詞.split()[0]
    if key.startswith('return'):
        return ('歸還', 1)
    if key.startswith(('receiv', 'get')):
        return ('收到', 1)
    if key.startswith(('giv', 'hand')):
        return ('發出', -1)
    if key.startswith('remov') or (key.startswith(('take', 'taking')) and re.search('\\b(?:off|out|from)\\b', 尾)):
        return ('取出', -1)
    if key.startswith(('plac', 'add', 'put')):
        return ('放入', 1)
    if key.startswith('pour'):
        return ('取出', -1) if re.search('\\bout\\b', 詞 + 尾) else ('放入', 1)
    return None

def _事件(句, 存):
    m = _事件式.fullmatch(句)
    供 = bool(m and m['人'] and m['人'].startswith('its '))
    if not m or not (供 or _主人已知(m['人'], 存)):
        return None
    尾 = _時間尾.sub('', m['尾'] or '').strip()
    動 = _動詞(m['動'], 尾)
    if not 動:
        return None
    類, 符 = 動
    if 供 and (類 != '放入' or 存.處 or 尾):
        return None
    物 = m['量'].strip()
    原量 = 值 = _數(m['值'])
    if 存.單:
        液 = _液名.fullmatch(物)
        if not 液 or (液['物'] and 單數(液['物']) != 存.物):
            return None
        try:
            值 = 世界().乘(值, 換算率(液['單'], 存.單)).值()
        except 拒:
            return None
    elif 物 and (not re.fullmatch(_名, 物) or 單數(物) != 存.物):
        return None
    if not 存.單 and 值.denominator != 1:
        return None
    if 尾 in {'off', 'out'} and 類 == '取出':
        if not 存.處:
            return None
    elif 尾:
        mm = _搬尾.fullmatch(尾)
        if not mm or not 存.處 or (not (_同處(mm['處'], 存) or _去冠(mm['處']) in {'it', 'there'})):
            return None
        if 符 > 0 and mm['向'] in {'off', 'out of', 'from'}:
            return None
        if 符 < 0 and mm['向'] in {'in', 'on', 'into', 'to', 'back on', 'back into'}:
            return None
    elif 存.處 and 類 in {'放入', '收到', '發出'}:
        return None
    return 事件(類, 原量, 符 * 值, 句, bool(存.處 and (not 尾) and (類 == '歸還')))

def _量名(詞, 存):
    if not 存.單:
        return '' if 單數(詞) == 存.物 else None
    if (液 := _液名.fullmatch(詞)) and (not 液['物'] or 單數(液['物']) == 存.物):
        return 液['單']
    return None

def _問格(句, 存):
    if (m := _問前置.fullmatch(句)):
        if not _同處(m['處'], 存):
            return None
        if not m['量'] and (not 存.單):
            return ('', f"{m['向']} {m['錨']}")
        目單 = _量名(m['量'] or '', 存)
        return (目單, f"{m['向']} {m['錨']}") if 目單 is not None else None
    parts = _提問切.split(句, maxsplit=1)
    題, 錨句 = (parts[0], parts[-1] if len(parts) == 2 else '')
    if (m := _問處.fullmatch(題)):
        if not _同處(m['處'], 存):
            return None
    elif (m := _問人.fullmatch(題)):
        if 存.處 or not _主人已知(m['人'], 存):
            return None
    else:
        return None
    目單 = _量名(m['量'], 存)
    return (目單, 錨句) if isinstance(目單, str) else None

def _匹配錨(錨詞, 存, 事件們):
    錨詞 = re.sub('^(?:immediately |just )', '', 錨詞)
    狀 = re.fullmatch('(?:the |a )?(first|last) (return|removal|addition|receipt)', 錨詞)
    if 狀:
        類 = {'return': '歸還', 'removal': '取出', 'addition': '放入', 'receipt': '收到'}[狀[2]]
        hit = [i for i, e in enumerate(事件們) if e.動 == 類]
        return (hit[0] if 狀[1] == 'first' else hit[-1]) if hit else None
    指 = re.fullmatch('(?:that|this|the) (delivery|restock|restocking|shipment|addition)', 錨詞)
    if 指:
        hit = [i for i, e in enumerate(事件們) if e.動 in {'放入', '收到'}]
        return hit[0] if len(hit) == 1 else None
    m = _錨.fullmatch(錨詞)
    if not m or not _主人已知(m['人'], 存):
        return None
    動 = _動詞(m['動'], m['其餘'])
    ns = _數字.findall(m['其餘'])
    if not 動 or len(ns) > 1:
        return None
    尾 = _數字.sub('', m['其餘'])
    尾 = re.sub('\\s+', ' ', 尾).strip()
    時 = re.search('\\bat (?:lunch|the trailhead)$', 尾)
    尾 = re.sub(' at (?:lunch|the trailhead)$', '', 尾)
    尾 = re.sub('\\b(?:off|out|there)\\b', '', 尾).strip()
    if re.search('\\b(?:in|on|from|to|into|for)\\b', 尾):
        return None
    尾 = re.sub('^the(?: |$)', '', 尾)
    屬性 = re.match('(?:new|fresh)\\b', 尾)
    if 屬性:
        尾 = 尾[屬性.end():].strip()
    液 = _液名.fullmatch(尾) if 存.單 else None
    if 尾 and 尾 not in {'them', 'it', 'ones'} and (單數(尾) != 存.物):
        if not 液 or (液['物'] and 單數(液['物']) != 存.物):
            return None
    量 = _數(ns[0]) if ns else None
    if 液 and 量 is not None:
        try:
            量 = 世界().乘(量, 換算率(液['單'], 存.單)).值()
        except 拒:
            return None
    hit = [i for i, e in enumerate(事件們) if e.動 == 動[0] and (量 is None or (abs(e.改變) if 液 else e.數) == 量) and (not 屬性 or re.search(f'\\b{屬性[0]}\\b', e.原句)) and (not 時 or e.原句.endswith(時[0]))]
    return hit[0] if len(hit) == 1 else None

def _截點(錨句, 存, 事件們):
    if not 錨句:
        return len(事件們)
    if (m := re.fullmatch('at the point when (he|she|they) has ([^,]+?) but has yet to ([^,]+)', 錨句)):
        錨句 = f'after {m[1]} {m[2]} but before {m[1]} {m[3]}'
    elif (m := re.fullmatch('when (he|she|they) has finished ([^,]+)', 錨句)):
        錨句 = f'after {m[1]} {m[2]}'
    位們 = []
    for 段 in re.split(' but (?:just |immediately )?', 錨句):
        向, _, 錨詞 = 段.partition(' ')
        if 向 not in {'before', 'after'}:
            return None
        i = _匹配錨(錨詞, 存, 事件們)
        if i is None:
            return None
        位們.append(i + int(向 == 'after'))
    return 位們[0] if len(set(位們)) == 1 else None
_容器起量 = re.compile(f'(?:an?|the) (?P<處>{_名}) (?:contains|contained|holds|held) (?P<值>{_N}) (?P<量>{_名})')
_省略取出 = re.compile(f'(?P<人>{_人}) (?:takes|took) out (?P<值>{_N})(?: (?P<標記>before|after) (?:the )?{_名})?')
_已取出錨 = re.compile(f'(?P<人>{_人}) (?:has|had) taken those (?P<值>{_N}) out')
_後續放入 = re.compile(f'(?:later|then) {_人} (?:adds|added) (?:{_N}) (?P<物>{_名}) (?:to|into) the (?P<處>{_名})')

def _省略取出補位(事實, 問):
    if len(事實) < 2:
        return None
    起, 取 = (_容器起量.fullmatch(事實[0]), _省略取出.fullmatch(事實[1]))
    if not 起 or not 取 or re.search('\\b(?:and|or)\\b', 起['量']):
        return None
    for 後 in 事實[2:]:
        放 = _後續放入.fullmatch(後)
        if not 放 or 放['處'] != 起['處'] or 單數(放['物']) != 單數(起['量']):
            return None
    if 問.startswith('after '):
        時, 隔, 所求 = 問.partition(', ')
        錨 = _已取出錨.fullmatch(時.removeprefix('after ')) if 隔 else None
    else:
        所求, 隔, 時 = 問.partition(' after ')
        錨 = _已取出錨.fullmatch(時) if 隔 else None
    if not 錨 or _去冠(錨['人']) != _去冠(取['人']) or _數(錨['值']) != _數(取['值']):
        return None
    存句 = f"{取['人']} starts with {起['值']} {起['量']} in the {起['處']}"
    事句 = f"{取['人']} takes {取['值']} {起['量']} out of the {起['處']}"
    問句 = f"{所求} after {錨['人']} taking {錨['值']} out"
    return ([存句, 事句], 問句)

def 解(q):
    if not re.search('\\b(?:before|after|left|still|when)\\b', q, re.I):
        return None
    原們 = tuple((s.strip().rstrip('.?') for s in 題文正規.切句(q, '舊')))
    全名們 = set()
    for m in re.finditer('\\b[A-Z][a-z]+(?: [A-Z][a-z]+)+\\b', q):
        詞 = m.group(0).split()
        while 詞 and 詞[0] in ('A', 'An', 'The', 'How', 'After', 'Before', 'When', 'Later', 'Then', 'If'):
            詞 = 詞[1:]
        if len(詞) >= 2 and 句子成分.是人名(詞[0], q):
            全名們.add(' '.join(詞))
    if len(全名們) == 1:
        全 = next(iter(全名們))
        q = q.replace(全, 全.split()[0])
    名們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', q) if w not in ('A', 'An', 'The', 'How', 'After', 'Before', 'When', 'Later', 'Then', 'If') and 句子成分.是人名(w, q)}
    if len(名們) == 1:
        q = re.sub(f'\\b{next(iter(名們))}\\b', f'the {next(iter(名們)).lower()}', q)
    句們 = tuple((s.strip().rstrip('.?').lower() for s in 題文正規.切句(q, '舊')))
    if not 2 <= len(句們) <= 5:
        return None
    *事實, 問 = 句們
    補位 = _省略取出補位(事實, 問)
    if 補位:
        片, 問 = 補位
    else:
        片 = [段 for 句 in 事實 for 段 in _兩件切.split(句)]
    if not 2 <= len(片) <= 5 or not (存 := _存量(片[0])) or (not (所求 := _問格(問, 存))):
        return None
    目單, 錨句 = 所求
    事件們 = [_事件(段, 存) for 段 in 片[1:]]
    if not all(事件們):
        return None
    位 = _截點(錨句, 存, 事件們)
    if 位 is None:
        return None
    w = 世界()
    主 = 存.處 or 存.人
    w.設(w.起(主, 存.物), 存.數)
    取出待還 = Fraction(0)
    for i, 事 in enumerate(事件們, 1):
        if 事.需對回取出 and 事.改變 > 取出待還:
            return None
        if 事.動 == '取出':
            取出待還 -= 事.改變
        elif 事.動 == '歸還':
            取出待還 = max(0, 取出待還 - 事.改變)
        w.帳本(主, 存.物, 事.改變, 時點=i)
        if w.解(w.量(主, 存.物, i)) < 0:
            return None
    求量 = w.量(主, 存.物, 位) if 位 else w.起(主, 存.物)
    值 = w.解(求量)
    步 = [f'{主} 的 {存.物} 起量 {存.數} {存.單}'.rstrip()]
    步.extend((f'事件 {i}（{e.原句}），對本帳變動 {e.改變} {存.單}'.rstrip() for i, e in enumerate(事件們[:位], 1)))
    if 錨句:
        步.append(f'{錨句} 選到已發生 {位} 件變動後的帳格')
    if 補位:
        原 = 原們 if len(原們) == len(句們) else 句們
        步.append(f'取出省略補位：原存量句「{原[0]}」；原事件句「{原[1]}」；原所求「{原[-1]}」')
    if 存.單:
        try:
            值 = w.乘(值, 換算率(存.單, 目單)).值()
        except 拒:
            return None
        步.append(f'所求單位 {目單}')
    return (值, 步)
