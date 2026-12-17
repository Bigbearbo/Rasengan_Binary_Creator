# -*- coding: utf-8 -*-
import os
import re
_疑 = '(?:how|what|when|which|who|whom|by how|in how)'
_助 = '(?:will|would|had|has|have|was|were|is|are|did|does|do|can|could|must|should|might)'
_問動 = '(?:wonder(?:s|ed|ing)?|ask(?:s|ed|ing)?|calculat(?:es|ed|ing)|comput(?:es|ed|ing)|(?:wants?|wanted|needs?|needed|tri(?:es|ed)|hop(?:es|ed)) to (?:know|figure out|find out|work out|calculate)|figur(?:es|ed|ing) out|realiz(?:es|ed)|curious about)'

def 開():
    return os.environ.get('思考迴圈_題面正規', '1') not in ('0', 'false', 'False')

def _大(s):
    return s[:1].upper() + s[1:] if s else s

def _直述轉問(qx):
    qx = qx.strip().rstrip('.?').strip()
    m = re.match('(?i)^(how many years(?: (?:ago|from now|from today|later|earlier))?|how old)\\s+(.+)$', qx)
    if m and (not re.match('(?i)' + _助 + '\\b', m.group(2))):
        m2 = re.match('(?i)^((?:(?!\\b' + _助 + '\\b).)+?)\\s+(' + _助 + ')\\b\\s*(.*)$', m.group(2))
        if m2 and len(m2.group(1).split()) <= 8:
            qx = f'{m.group(1)} {m2.group(2)} {m2.group(1)} {m2.group(3)}'.strip()
    return _大(qx) + '?'
_數字 = '(?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|five|six|seven|eight|nine))?'
_頭 = '(?:(?:Mr|Mrs|Ms|Dr)\\.?|Coach|Chef|Principal|Ranger|Captain|Grandpa|Grandma|Uncle|Aunt|Nurse|Officer|Professor|Judge)'

def _前置年齡(s):
    out = []
    for m in re.finditer('\\b((?i:' + _數字 + '))-year-old\\s+(?:(?:[a-z]+\\s+){0,2}?)((?:' + _頭 + '\\s+)?[A-Z][a-z]+)\\b', s):
        名 = m.group(2)
        if re.fullmatch('(?:The|A|An|His|Her|Their)', 名):
            continue
        out.append((名, m.group(1)))
    return out
_非角 = {'the', 'a', 'an', 'his', 'her', 'their', 'my', 'our', 'and', 'with', 'of', 'to', 'by', 'at', 'in', 'on', 'for', 'when', 'while', 'that', 'who', 'little', 'baby', 'newborn', 'young', 'old', 'older', 'younger', 'eager', 'retired', 'diligent', 'cheerful'}

def _角色代名(s):
    m = re.search('([^.!?]*\\?)\\s*$', s)
    if not m:
        return s
    前, 問 = (s[:m.start()], m.group(1))
    角 = {}
    for mm in re.finditer('\\b([a-z]+)\\s+((?:(?:Mr|Mrs|Ms|Dr)\\.\\s+)?[A-Z][a-z]+)\\b', 前):
        if mm.group(1) not in _非角:
            角.setdefault(mm.group(1), set()).add(mm.group(2))
    for mm in re.finditer('\\b(' + _頭 + ')\\s+([A-Z][a-z]+)\\b', 前):
        t = mm.group(1).rstrip('.').lower()
        if t not in ('mr', 'mrs', 'ms', 'dr', 'grandpa', 'grandma', 'uncle', 'aunt'):
            角.setdefault(t, set()).add(mm.group(0))

    def 換(mm):
        名們 = 角.get(mm.group(1).lower())
        return next(iter(名們)) if 名們 and len(名們) == 1 else mm.group(0)
    return 前 + re.sub('\\bthe ([a-z]+)\\b', 換, 問)

def 正規(q):
    if not 開() or not q:
        return q
    s = re.sub('\\s+', ' ', q.strip())
    原 = s
    s = re.sub('\\b(?:Mr|Mrs|Ms|Dr|Miss)\\.\\s+(?=[A-Z][a-z])', '', s)
    t0 = s
    s = re.sub(',\\s+(?:and\\s+)?(?:after|when|once)\\s+([^,?.;—]+?),\\s+(how many|how much)\\b', lambda m: f'. Then {m.group(1)}. {m.group(2)}', s, flags=re.I)
    s = re.sub(',\\s+after which\\s+', '. Then ', s, flags=re.I)
    s = re.sub(',\\s+yet\\s+(?=(?:\\d|(?i:' + _數字 + '))\\b)', '. Then ', s)
    m = re.search('\\s*(?:—|–|--|;)\\s*((?:(?:after|in|by|at|when)\\b[^,.!?—;]*,\\s*)?' + _疑 + '\\b[^.!?—;]*\\?)\\s*$', s, re.I)
    if m and re.search('[a-z0-9]\\s+(?:right\\s+|just\\s+)?after\\s+[^,.;—]*?\\b(?:was|were|is|are|had|has|have)\\b', s[:m.start()].split('. ')[-1]):
        m = None
    if m:
        s = s[:m.start()].rstrip(' ,') + '. ' + _大(m.group(1))
    s = re.sub(',\\s+(?:and\\s+)?so\\s+([a-z])(?=[^.!?]*\\?\\s*$)', lambda m: '. ' + m.group(1).upper(), s, flags=re.I)
    s = re.sub(',\\s+(in|by) (how (?:many|much)\\b[^.!?]*\\?)\\s*$', lambda m: '. ' + m.group(1).capitalize() + ' ' + m.group(2), s, flags=re.I)

    def 前分詞(m):
        前 = re.split('[.!?;,]\\s+', s[:m.start()])[-1]
        後 = re.split('[.!?;,—]', s[m.end(1):])[0]
        if re.search('(?i)\\b(?:just|right|shortly|long|soon|even|only)\\s*$', 前) or re.match('[^.!?]*?,', s[m.end(1):m.end(1) + 1] or 'x') or (not re.search('\\d|(?i:\\b' + _數字 + '\\b)', 前)) or (not re.search('\\d|(?i:\\b' + _數字 + '\\b)', 後)):
            return m.group(0)
        return '. Then ' + m.group(1)
    s = re.sub('(?<=[a-z0-9])\\s+before\\s+([a-z]+ing)\\b(?=[^.!?]*[.!?])', 前分詞, s) if not re.search('\\bbefore\\s+[a-z]+ing\\b[^.!?]*\\?\\s*$', s) else s
    s = re.sub('\\s+before\\s+(?=(?:(?:Uncle|Aunt)\\s+)?(?:[A-Z][a-z]+|his|her|their|the|\\d+)\\b(?:\\s+[\\w-]+){0,5}?\\s+(?:[a-z]+ed|were [a-z]+ed|was [a-z]+ed)\\b[^,.?;—]*[,.;—])', '. Then ', s)
    m = re.search('(?:,\\s+|\\s+)(?:and\\s+|then\\s+)?(?:(?:who|she|he|they|[A-Z][a-z]+(?: [A-Z][a-z]+)?|the [a-z]+|a [a-z ]{1,30}?)\\s+)?' + _問動 + '\\s+(?:(?:[A-Z][a-z]+\\s+)?(?:of [^,.?]*?,\\s*))?(?:about\\s+)?(' + _疑 + '\\b[^.!?]*)[.?]\\s*$', s)
    if not m and '?' not in s:
        m = re.search('\\s+about\\s+(how (?:many|much|old)\\b[^.!?]*)\\.\\s*$', s, re.I)
    if m and (not s[:m.start()].rstrip().endswith('?')):
        s = s[:m.start()].rstrip(' ,') + '. ' + _直述轉問(m.group(1))
    補 = _前置年齡(s)
    if 補:
        m = re.search('([^.!?]*\\?)\\s*$', s)
        前, 問 = (s[:m.start()].rstrip(), m.group(1).strip()) if m else (s, '')
        句 = ' '.join((f'{名} is {數} years old.' for 名, 數 in 補))
        前 = re.sub('\\b(?i:' + _數字 + ')-year-old\\s+', '', 前)
        s = (前 + ('' if 前.endswith(('.', '!')) else '.') + ' ' + 句 + ' ' + 問).strip()
    s = _角色代名(s)
    s = re.sub('\\.\\s*\\.', '.', s)
    if s == t0:
        return q if t0 == 原 else t0
    return re.sub('(?<!\\b[ap]\\.m)([.!?]\\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), s)
