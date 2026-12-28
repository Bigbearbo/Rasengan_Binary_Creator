# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction
import 句子成分 as _句成
import 英文樣板_A1三十四 as A34
import 英文樣板_A1三十五 as A35
import 英文樣板_A1三十八 as A38
正規, _數, _F, _同, _單數 = (A35.正規, A35._數, A35._F, A35._同, A35._單數)
_換算 = A38._換算
N = '(\\d+(?:\\.\\d+)?)'

def 開(x):
    return '--不要A1三十九樣板' not in sys.argv and f'--不要A1三十九{x}' not in sys.argv
_ok = A38._ok

def _單(u):
    u = u.lower()
    if u == 'feet':
        return 'foot'
    if re.search('(?:ch|sh|x)es$', u):
        return u[:-2]
    return u[:-1] if u.endswith('s') and (not u.endswith('ss')) else u

def _比(大, 小):
    k = _換算(大, _單(小))
    if k is None:
        for w in (大, _單(大)):
            k2 = _換算(_單(小), w) or _換算(小, w)
            if k2:
                return 1 / k2
    return k
_單位字 = '(?:feet|foot|inches|inch|yards?|miles?|meters?|centimeters?|minutes?|hours?|seconds?|days?|weeks?|pounds?|ounces?)'
_速句 = f'(?i)\\b(?:goes|travels|moves|sails|rows|swims|runs|drives|flies|walks|can go|can travel|can sail|can row|can swim|can run|can drive|can fly|can walk)(?: at)?(?: a (?:constant |top |steady )?speed of)? {N} (?:mph|miles per hour|miles an hour|km/h|kilometers per hour|kilometers an hour|meters per (?:second|minute)|feet per (?:second|minute))\\b'
_段 = f'(?i)(?:\\b(?:it )?(?:then |also )?(?:takes|took) (?P<誰>him|her|them|it|the [a-z]+|[A-Z][a-z]+) |\\band (?:another )?){N} (hours?|minutes?) to [a-z]+ (?:across|along|down|over|up) the (length|width) of the ([a-z]+)\\b'
_代 = {'him', 'her', 'them', 'it', 'his', 'its', 'their'}
_人非名 = {'It', 'The', 'A', 'An', 'He', 'She', 'They', 'What', 'How', 'If', 'Then', 'His', 'Her', 'Their', 'Find', 'Calculate', 'In', 'On'}

def _名詞片語(s, i):
    m = re.match('[A-Za-z]+(?: [A-Z][a-z]+)*', s[i:])
    return m.group(0) if m else ''

def _人線(s):
    out = []
    for m in re.finditer('(?<![Tt]he )(?<![Oo]f the )\\b([A-Z][a-z]+)\\b', s):
        if not _句成.不是人名(m.group(1), _人非名, s, m.start()) and (not re.match(' (?:of|is|was)\\b', s[m.end():])) and (not s[:m.start()].rstrip().endswith('the')) and (not re.search('\\b[A-Z][a-z]+ $', s[:m.start()])):
            out.append((m.start(), m.group(1)))
    for m in re.finditer('(?:^|[.!?]\\s+)(?:A|An|The) ([a-z]+) (?!speed)', s):
        out.append((m.start(1), m.group(1)))
    for m in re.finditer('(?i)\\btakes? the ([a-z]+) ', s):
        out.append((m.start(1), m.group(1).lower()))
    return sorted(out)

def _誰在(人線, i, s=None, 代=None):
    前 = [p for pos, p in 人線 if pos < i]
    if s is not None and '--不要讀解_二七代名主詞' not in sys.argv:
        import 英文讀解 as ER
        x = ER.代名主詞回指(s, i, 代)
        return next((p for p in reversed(前) if p.lower() == x), None) if x else None
    return 前[-1] if 前 else None

def _速度面積舊(q):
    if not 開('速度面積'):
        return None
    s = 正規(q)
    mv = list(re.finditer(_速句, s))
    段 = list(re.finditer(_段, s))
    if len(mv) != 1 or len(段) != 2 or {m.group(4).lower() for m in 段} != {'length', 'width'}:
        return None
    if not re.search('(?i)\\b(?:what is|how (?:big|large) is|find|calculate) the (?:area|square (?:footage|mileage))\\b|\\bhow many square [a-z]+\\b|\\barea of the [a-z]+\\?$', s):
        return None
    if len(_數(s)) != 3:
        return None
    物們 = {_單數(m.group(5).lower()) for m in 段}
    問 = A35._句(s)[-1]
    mo = re.search('(?i)\\b(?:area of|square [a-z]+ (?:is|are|does)|big is|large is) the ([a-z]+)\\b', 問) or re.search('(?i)\\bthe ([a-z]+)(?: in square [a-z]+)?\\?$', 問)
    if len(物們) != 1 or not mo or _單數(mo.group(1).lower()) not in 物們:
        return None
    前文 = s[:mv[0].start()]
    主m = re.search("\\b([A-Z][a-z]+)(?:'s| )[a-z ]*$", 前文)
    主 = 主m.group(1) if 主m and 主m.group(1) not in ('A', 'An', 'The', 'His', 'Her', 'Their', 'It') else None
    for m in 段:
        誰 = (m.group('誰') or '').strip()
        if not 誰 or 誰.lower() in _代 or 誰.lower().startswith('the '):
            continue
        if 誰 != 主:
            return None
    速 = _F(mv[0].group(1))
    單 = mv[0].group(0).lower()
    if not re.search('mph|per hour|an hour|km/h', 單):
        return None
    距 = 'kilometer' if re.search('km/h|kilometers', 單) else 'mile'
    邊 = {}
    步 = [f'短句：速度＝{速}／小時']
    for m in 段:
        t = _F(m.group(2))
        if m.group(3).lower().startswith('minute'):
            k = _換算('hour', 'minute')
            if k is None:
                return None
            t = t / k
            步.append(f'短句：{m.group(2)} minutes＝{t} 小時（知識庫 換算 1 hour＝{k} minute）')
        邊[m.group(4).lower()] = 速 * t
        步.append(f'短句：{m.group(4).lower()}＝速度×時間＝{速}×{t}＝{速 * t}')
    v = 邊['length'] * 邊['width']
    步.append(f"短句：面積＝length×width＝{邊['length']}×{邊['width']}＝{v} square {距}")
    mu = re.search('(?i)\\bsquare (feet|foot|miles?|meters?|yards?|kilometers?|inches|inch)\\b', 問)
    if mu and _單(mu.group(1)) != 距:
        k = _換算(距, _單(mu.group(1)))
        if k is None:
            return None
        v = v * k * k
        步.append(f'短句：1 {距}＝{k} {_單(mu.group(1))}（知識庫 換算）→ ×{k}²')
    標 = '【提示】題目說 square，照時間算出的長寬（使用者規格：算出來的值優先）' if re.search('(?i)\\bsquare\\b(?! (?:feet|foot|miles?|meters?|yards?|kilometers?|footage|mileage|inches|inch))', s) else None
    return _ok(v, 步 + [f'所求：{v}'], 標)
_停 = {'the', 'a', 'an', 'of', 'are', 'is', 'were', 'was', 'did', 'does', 'do', 'has', 'have', 'had', 'in', 'on', 'to', 'and', 'his', 'her', 'their', 'its', 'ones', 'one', 'that', 'who', 'which', 'students', 'people', 'now'}

def _詞(t):
    return {_單數(w.lower()) for w in re.findall('[A-Za-z]+', t)} - _停
_量 = f'\\$?{N}(?: ([a-z]+))?'
_年改 = ((f"\\b([A-Z][a-z]+)['’]s age is ({A35._KRX}) ([A-Z][a-z]+)['’]s age\\b", '\\1 is \\2 as old as \\3', "A's age is K B's age → A is K as old as B"), (f'\\bIf ([A-Z][a-z]+) is {N} years old, (how|what)\\b', lambda m: f'{m.group(1)} is {m.group(2)} years old. {m.group(3).capitalize()}', 'If B is N years old, how … → 先陳述再問'), (f"\\bIf ([A-Z][a-z]+)['’]s age is {N}, (how|what|calculate)\\b", lambda m: f'{m.group(1)} is {m.group(2)} years old. {m.group(3).capitalize()}', "If B's age is N, … → B is N years old."), (f'(?i)\\b(how old will [A-Z][a-z]+ be) after {N} years\\?', '\\1 in \\2 years?', 'be after N years → be in N years'))
族們 = ()
觸發詞 = {'面積塗層': {' coat', ' coats'}}

def 試(q):
    if '--不要A1三十九樣板' in sys.argv:
        return None
    for 名, f in 族們:
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
