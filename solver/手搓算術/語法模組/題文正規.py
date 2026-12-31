# -*- coding: utf-8 -*-
import functools
import json
import os
import re
_檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '題文正規.json')
_表 = None

def 載() -> dict:
    global _表
    if _表 is None:
        with open(_檔, encoding='utf-8') as f:
            _表 = json.load(f)
    return _表

def _式(詞們) -> str:
    return _串(tuple(詞們))

@functools.lru_cache(maxsize=1024)
def _串(詞們) -> str:
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True)))
切句模式 = {'舊': '(?<=[.?!])\\s+', '舊無問號': '(?<=[.!])\\s+', '舊無驚嘆': '(?<=[.?])\\s+', '舊單空白': '(?<=[.?!])\\s', '舊留空白': '(?<=[.!?])(\\s+)', '舊含分號': '(?<=[.?!;])\\s+', '舊前瞻大寫': '(?<=[.?!])\\s+(?=[A-Z])', '舊前瞻大寫數': '(?<=[.?!])\\s+(?=[A-Z\\d])', '舊前瞻大寫零九': '(?<=[.?!])\\s+(?=[A-Z0-9])', '舊前瞻錢數': '(?<=[.?!])\\s+(?=[A-Z$\\d])', '舊前瞻錢數引號': '(?<=[.!?])\\s+(?=[A-Z$\\d\\"\'])', '舊稱謂': '(?<!\\bMr\\.)(?<!\\bMs\\.)(?<!\\bMrs\\.)(?<!\\bDr\\.)(?<=[.!?])\\s+', '舊稱謂前瞻錢數': '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<=[.?!])\\s+(?=[A-Z$\\d])', '舊稱謂前瞻錢數括號': '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<=[.?!])\\s+(?=[A-Z$\\d(])', '舊稱謂St前瞻錢數引號': '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<!\\bSt\\.)(?<=[.!?])\\s+(?=[A-Z$\\d\\"\'])', '舊前瞻句首': '(?<=[.?!])\\s+(?=[A-Z0-9$\\"\'(])', '舊無問號含分號': '(?<=[.!;])\\s+', '舊無問號一格': '(?<=[.!]) ', '舊一格': '(?<=[.?!]) ', '舊一格前瞻錢數': '(?<=[.?!]) (?=[A-Z$\\d])', '舊只句點': '(?<=[.])\\s+', '舊前瞻大寫括號': '(?<=[.?!])\\s+(?=[A-Z(])', '舊含逗號': '(?<=[.?!,])\\s+', '舊問句前': '(?<=[.!?])\\s+(?=[^.!?]*\\?\\s*$)'}
_編 = {k: re.compile(v) for k, v in 切句模式.items()}
句號可換 = frozenset(('舊', '舊單空白', '舊前瞻大寫', '舊前瞻大寫數', '舊前瞻大寫零九', '舊前瞻錢數', '舊前瞻錢數引號', '舊稱謂', '舊稱謂前瞻錢數', '舊稱謂前瞻錢數括號', '舊稱謂St前瞻錢數引號'))
_題號 = re.compile('^\\s*(?:(?:Q|Question|Problem|Exercise|No\\.|#)\\s*)?(?:\\(\\d{1,4}\\)|\\d{1,4}\\s*[.):、])\\s+(?=[\\"“\'‘]?[A-Z$])')

def 去重音(題: str) -> str:
    import unicodedata
    if 題.isascii() or re.search('[一-鿿]', 題):
        return 題
    return ''.join((拆[0] if len((拆 := unicodedata.normalize('NFD', c))) == 2 and 拆[0].isascii() and 拆[0].isalpha() and unicodedata.combining(拆[1]) else c for c in 題))

def 去條列(q: str) -> str:
    們 = list(re.finditer('(?:^|(?<=[.!?] ))(\\d{1,2})\\. (?=[A-Z])', q))
    return re.sub('(?:^|(?<=[.!?] ))\\d{1,2}\\. (?=[A-Z])', '', q) if len(們) > 1 and [int(m[1]) for m in 們] == list(range(1, len(們) + 1)) else q

def 去幾元(q: str) -> str:
    q = re.sub('\\bHow many dollars (do|does|did) ([^?.]+?) cost\\?(?=\\s*$)', 'How much \\1 \\2 cost?', q)
    return re.sub(', in dollars(?=\\?\\s*$)', '', q) if re.search('\\$|\\bdollars?\\b', q[:q.rfind(',')]) and 'cent' not in q else q

def 去題號(q: str) -> str:
    m = _題號.match(q)
    if not m or re.search('\\n\\s*\\d{1,4}[.)]\\s+[A-Z]', q[m.end():]):
        return q
    return q[m.end():]
去題號.說得出 = lambda 題, 句: '題號' if _題號.match(題) else ''

@functools.lru_cache(maxsize=1)
def _縮寫樣():
    return re.compile('\\b(?:' + '|'.join((re.escape(w) for w in 載()['縮寫合併_縮寫'])) + ')\\.\\s')

def _有縮寫(q: str) -> bool:
    return bool(_縮寫樣().search(q))
_點 = re.compile('\\b[aApP]\\.[mM]\\.\\s+[a-z]|\\bp\\.a\\.\\s|\\d\\s*in\\.\\s|\\b[A-Z]\\.\\s|[.!?][\\"”\')]\\s|(?:^|\\s)\\d+\\.\\s+[A-Z]|[a-z\\d]\\.[A-Z][a-z]|[.!?]\\s+[a-z]')

@functools.lru_cache(maxsize=1)
def _不結尾樣():
    return re.compile('\\b(?:' + '|'.join((re.escape(w) for w in 載()['句號_不結尾縮寫'])) + ')\\.\\s', re.I)

def _點不一定是句號(q: str) -> bool:
    return bool(_有縮寫(q) or _點.search(q) or _不結尾樣().search(q) or any((_接著說星期.match(q, m.end()) for m in re.finditer('\\b[ap]\\.m\\.', q))) or any((_光有時候.search(q[:m.end() - 1]) for m in re.finditer('\\b[ap]\\.m\\.', q))))

def 切句(q, 模式=None, maxsplit=0) -> list:
    if 模式 is None:
        q = str(q or '').strip()
        if not _點不一定是句號(q):
            return re.split('(?<=[.!?])\\s+', q, maxsplit=maxsplit)
        舊 = re.split('(?<=[.!?])\\s+', q, maxsplit=maxsplit)
        if not maxsplit and [re.sub('\\s+', ' ', x) for x in 舊] == _句號切句(q):
            return 舊
    if 模式 == '句號':
        return _句號切句(q)
    if 模式 == '縮寫合併':
        return _縮寫合併切句(q)
    if 模式 is None or (模式 in 句號可換 and 切句句號開()):
        句們 = _句號切句(q)
        if maxsplit and len(句們) > maxsplit:
            句們 = 句們[:maxsplit] + [' '.join(句們[maxsplit:])]
        return 句們 or [q]
    return _編[模式].split(q, maxsplit=maxsplit)
_縮寫尾 = None

def _縮寫合併切句(q) -> list:
    global _縮寫尾
    if _縮寫尾 is None:
        _縮寫尾 = re.compile('\\b(' + '|'.join((re.escape(w) for w in 載()['縮寫合併_縮寫'])) + ')\\.$')
    q = re.sub('\\s+', ' ', str(q or '').strip())
    併 = []
    for s in (s.strip() for s in _編['舊前瞻句首'].split(q)):
        if not s:
            continue
        if 併 and _縮寫尾.search(併[-1]):
            併[-1] += ' ' + s
        else:
            併.append(s)
    return 併

def 切句句號開():
    import sys
    if '--不要切句句號' in sys.argv:
        return False
    if '--要切句句號' in sys.argv:
        return True
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('切句句號')
    except Exception:
        v = os.environ.get('切句句號')
    return str(v) in ('1', 'True', 'true')
_句首樣 = re.compile('[A-Z0-9$\\"“”\'(]')
_接著說時候 = re.compile('\\s*(?:the|each|every|that|this)(?: (?:next|following|same|very))? (?:day|night|morning|afternoon|evening|week|weekday|weekend|month)s?\\b')
_光有時候 = re.compile('(?:^|[.?!]\\s+)(?:At|By|Around|About|Before|After|Until|Since) \\d{1,2}(?::\\d\\d)? ?[ap]\\.m$')
_接著說星期 = re.compile('\\s*(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day\\b(?=[.,?]|\\s+(?:and|to|through|until|on|morning|afternoon|evening|night)\\b|\\s*$)')
_收尾符 = '”"\')]’'

def _句號表():
    表 = 載()
    句首詞 = set(表['句號_句首詞'])
    return (set(表['句號_不結尾縮寫']), set(表['句號_可結尾縮寫']), 句首詞, {w.capitalize() for w in 句首詞} | {'An'})

def _前詞(q, i):
    j = i
    while j > 0 and (q[j - 1].isalnum() or q[j - 1] == '.'):
        j -= 1
    return (q[j:i].lower(), q[j:i])

def _是名字縮寫(q, i) -> bool:
    前 = q[:i - 1].rstrip()
    if re.match('\\s+[A-Z]\\.', q[i + 1:]) or not 前 or 前[-1] in '.?!':
        return True
    m = re.search('([A-Za-z]+)$', 前) if q[i - 2].isspace() else None
    if not m or not m[1][0].isupper():
        return False
    from 詞網帳 import wn
    return not wn.synsets(m[1].lower(), 'n')

def 是句號(q, i, 全小寫=None):
    if q[i] != '.':
        return False
    不結尾縮寫, 可結尾縮寫, 句首詞, 句首代詞 = _句號表()
    if 全小寫 is None:
        全小寫 = not re.search('(?:^|[.?!]\\s+)[A-Z]', q)
    後 = q[i + 1:]
    while 後[:1] and 後[:1] in _收尾符:
        後 = 後[1:]
    if not 後.strip():
        return True
    if not 後[:1].isspace():
        詞0, _ = _前詞(q, i)
        if re.match('[A-Z][a-z]', 後) and i > 0 and q[i - 1].isalnum() and (詞0.split('.')[-1] not in 不結尾縮寫) and (not re.search('\\.', 詞0)):
            return True
        return False
    if i > 0 and q[i - 1].isspace():
        return True
    下 = 後.lstrip()[:1]
    詞, 原詞 = _前詞(q, i)
    下詞 = re.match('[A-Za-z]*', 後.lstrip()).group(0)
    if 詞 in 不結尾縮寫 and (not (原詞 == 'no' and (not 下.isdigit()))):
        return False
    if len(原詞) == 1 and 原詞.isupper() and _是名字縮寫(q, i):
        return 下詞 in 句首代詞
    if 詞 == 'in' and (not re.search('\\d\\s*in$', q[:i])):
        詞 = 'in（介系詞）'
    if 詞 in ('a.m', 'p.m') and _接著說星期.match(後):
        return False
    if 詞 in ('a.m', 'p.m') and _光有時候.search(q[:i]):
        return False
    if 詞 in ('a.m', 'p.m') and 下.islower() and (頭 := re.findall('(?:^|[.?!]\\s+)([A-Z][a-z]+)', q[:i])) and (頭[-1] in ('How', 'What', 'When', 'If', 'Which', 'For')):
        return False
    if _句首樣.match(下):
        return True
    if (全小寫 or re.fullmatch('[a-z]{4,}', 原詞)) and 下.islower() and (詞 not in 可結尾縮寫):
        return True
    m = re.match('([a-z]+)\\b', 後.lstrip())
    if m and m.group(1) in 句首詞 and (not (詞 in ('a.m', 'p.m') and _接著說時候.match(後))):
        return True
    return False

def _句號切句(q):
    q = re.sub('\\s+', ' ', q).strip()
    全小寫 = not re.search('(?:^|[.?!]\\s+)[A-Z]', q)
    句們, 起 = ([], 0)
    for i, ch in enumerate(q):
        if ch in '?!' and (i + 1 == len(q) or q[i + 1].isspace()):
            斷 = True
        elif ch == '.':
            斷 = False if q[起:i].strip().isdigit() else 是句號(q, i, 全小寫)
        else:
            斷 = False
        if 斷:
            while i + 1 < len(q) and q[i + 1] in _收尾符:
                i += 1
            s = q[起:i + 1].strip()
            if s and s != '.':
                句們.append(s)
            起 = i + 1
    尾 = q[起:].strip()
    if 尾:
        句們.append(尾)
    return 句們
_過去表 = None

def 過去式(v: str) -> str:
    global _過去表
    if _過去表 is None:
        _過去表 = {}
        try:
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '語形', '語形表.json')
            with open(p, encoding='utf-8') as f:
                例 = json.load(f).get('動詞例外') or {}
            for 形, rs in 例.items():
                for r in rs:
                    if r.get('形') == '過去':
                        _過去表[r['原形']] = 形
            for 形, rs in 例.items():
                for r in rs:
                    if r.get('形') == '過去或過去分詞':
                        _過去表.setdefault(r['原形'], 形)
        except Exception:
            pass
    v = v.lower()
    if v in _過去表:
        return _過去表[v]
    if v.endswith('e'):
        return v + 'd'
    if re.search('[^aeiou]y$', v):
        return v[:-1] + 'ied'
    if re.search('(?:^|[^aeiou])[aeiou][bdgmnpt]$', v) and len(v) <= 4:
        return v + v[-1] + 'ed'
    return v + 'ed'
_代 = {'he', 'she', 'it', 'they'}
_主式 = '(?:(?:A|An|The) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+|He|She|It|They)'

def _未遂(句們: list) -> bool:
    表 = 載()
    改 = False
    未 = _式(表['未遂詞'])
    轉 = _式(表['未遂轉折'])
    去 = _式(表['未遂轉折去詞'])
    新 = []
    for s in 句們:
        m = re.match(f'^(?P<s>{_主式}) (?:{未}) [^,.!?]+, (?:{轉}) (?:(?:{去}) )?(?P<r>[a-z]+\\b[^.!?]*)[.!]$', s)
        if m and (not s.rstrip().endswith('?')):
            r = m['r']
            首 = r.split()[0]
            if 首 in _代 or 首 in ('i', 'we', 'you'):
                新.append(s)
                continue
            改 = True
            if re.search('\\d', r):
                新.append(f"{m['s']} {r}.")
            continue
        新.append(s)
    句們[:] = 新
    return 改

def _先發生(句們: list) -> bool:
    表 = 載()
    現 = f"\\b(?:{_式(表['現在詞'])})\\b"
    前 = f"\\b(?:{_式(表['之前時間詞'])})\\b"
    已 = f"\\b(?:{_式(表['已經詞'])})\\b"
    問 = 句們[-1] if 句們 and 句們[-1].rstrip().endswith('?') else ''
    改 = False
    i = 0
    while i + 1 < len(句們):
        s, t = (句們[i], 句們[i + 1])
        ms = re.match(f'^(?P<s>{_主式}) (?P<v>has|have|owns|own) (?P<n>\\d+(?:\\.\\d+)?) (?P<rest>[^.!?]*)[.!]$', s)
        if not ms or t.rstrip().endswith('?'):
            i += 1
            continue
        mt = re.match(f'^(?P<時>(?:Yesterday|Earlier today|Earlier|This morning|Last night|Last week|Before that),? )?(?P<s>{_主式}|he|she|it|they) (?P<rest>[^.!?]*\\d[^.!?]*)[.!]$', t)
        if not mt or not (re.search(現, s, re.I) or re.search(現, 問, re.I)):
            i += 1
            continue
        有已 = re.search(已, t, re.I)
        有前 = re.search(前, t, re.I)
        if not (有已 or (有前 and re.search(現, s, re.I))):
            i += 1
            continue
        if mt['s'].lower() not in _代 and mt['s'] != ms['s']:
            i += 1
            continue
        主 = ms['s']
        代 = mt['s'].lower() if mt['s'].lower() in _代 else 'the ' + 主.split(' ', 1)[1] if 主.split(' ')[0] in ('A', 'An', 'The') else 主
        事 = re.sub(f'\\s*{已}', '', mt['rest'], count=1, flags=re.I).strip()
        事句 = f"{mt['時'] or ''}{主} {事}."
        事句 = 事句[0].upper() + 事句[1:]
        態 = re.sub(f',?\\s*{現}', '', ms['rest'], flags=re.I).strip()
        有 = ms['v'] if 代 != 'they' else 'have'
        態句 = f"Now {代} {有} {ms['n']} {態}.".replace(' .', '.')
        句們[i:i + 2] = [事句, 態句]
        改 = True
        i += 2
    return 改

def _倒著講(句們: list) -> bool:
    if len(句們) < 3 or not 句們[-1].rstrip().endswith('?'):
        return False
    表 = 載()
    s, t = (句們[-3], 句們[-2])
    態動 = _式(表['先前_狀態動'])
    ms = re.match(f"^(?P<s>(?:[Tt]he |[Aa]n? |[Hh]is |[Hh]er )?[A-Za-z][A-Za-z']*(?: [a-z']+){{0,5}}?) (?P<v>{態動}) (?P<r>(?:(?:now|still|only) )?(?:an? [a-z ]+ of )?\\$?\\d[^!?;]*)[.!]$", s)
    mt = re.match(f"^(?P<時>(?:{_式(表['先前句首'])})(?: (?:{_式(表['先前句首_範圍'])}))?),? (?P<x>(?P<s>{_主式}|he|she|it|they) (?P<r>[^!?]*\\d[^!?]*))[.!]$", t, re.I)
    if not ms or not mt or len(re.findall('\\d+(?:\\.\\d+)?', ms['r'])) != 1:
        return False
    if re.search(f"\\b(?:{_式(表['先前句首'])}|later|after)\\b", mt['r'], re.I):
        return False
    if re.match(f'(?:{態動})\\b(?! (?:given|sold|bought|lost|eaten|used|spent|made|found|won|gained|picked))', mt['r']):
        return False
    主, 代 = (ms['s'], mt['s'].lower())
    if 代 not in _代 and 代 != 主.lower() and (not (代.startswith('the ') and re.sub('^(?:the|an?|his|her) ', '', 主.lower()).endswith(代[4:]))):
        return False
    if 代 in ('he', 'she') and re.search('\\b(?:and|or)\\b', 主):
        return False
    專 = re.fullmatch('[A-Z][a-z]+', 主) or re.match("[A-Z][a-z]+'s\\b", 主)
    後主 = 主 if 專 else re.sub('^an? ', 'the ', 主[0].lower() + 主[1:])
    事主 = mt['s'] if 代 not in _代 else 後主
    事 = f"{事主[0].upper()}{事主[1:]} {mt['r'].strip()}."
    句們[-3:-1] = [事, f"After that, {後主} {ms['v']} {ms['r'].strip()}."]
    return True

def _動同義(甲: str, 乙: str) -> bool:
    k = (甲, 乙)
    if k not in _同義快:
        try:
            from 詞網帳 import wn
            A, B = (wn.synsets(甲, wn.VERB), wn.synsets(乙, wn.VERB))
            _同義快[k] = bool(set(A) & set(B)) or any((x in y.hypernyms() or y in x.hypernyms() for x in A for y in B))
        except Exception:
            return False
    return _同義快[k]
_同義快: dict = {}

def 另有所指(子: str, 事: str) -> bool:
    import 詞形
    虛 = set(載()['重提_虛字'])

    def 形(w):
        return {w, 詞形.動詞原形(w) or w, 詞形.幹(w) or w}
    字 = lambda x: [w.lower() for w in re.findall('[A-Za-z]+', re.sub("'s\\b", '', x))]
    有 = set().union(*[形(w) for w in 字(事)]) if 字(事) else set()
    return any((w not in 虛 and (not 形(w) & 有) and (w in 載()['重提_另件'] or (i > 0 and 詞形.動詞原形(w) in (None, w))) for i, w in enumerate(字(子)[1:])))

def _同一件事(子: str, 事: str, 表: dict) -> bool:
    import 詞形
    from 每句出事實 import _方向
    向表 = _方向()
    虛 = set(表['重提_虛字'])

    def 拆(x):
        return re.findall('\\d+(?:\\.\\d+)?|[A-Za-z]+', re.sub('(?<=\\d),(?=\\d{3})', '', re.sub("'s\\b", '', x)))

    def 形(w):
        return {w, 詞形.動詞原形(w) or w, 詞形.幹(w) or w}
    子字, 事字 = ([w.lower() for w in 拆(子)], [w.lower() for w in 拆(事)])
    事形 = set().union(*[形(w) for w in 事字]) if 事字 else set()
    數 = [w for w in 子字 if w[0].isdigit()]
    事向 = set()
    for n in 數:
        for k in [k for k, w in enumerate(事字) if w == n]:
            事向.add(next((向表[w] for w in reversed(事字[:k]) if w in 向表 and w not in 虛), None))
    if any((n not in 事字 for n in 數)):
        return False
    定數 = bool(數) and re.search(f"(?i)\\b(?:{_式(表['重提_定指'])})\\s+(?:[a-z]+\\s+)?\\$?\\d", 子)
    有動 = False
    有主 = bool(re.match('(?i)(?:he|she|it|they|[A-Z][a-z]+) ', 子))
    for w in 子字:
        if w[0].isdigit() or w in 虛:
            continue
        if w in 表['重提_事名']:
            if not any((v in 事形 for v in 表['重提_事名'][w])):
                return False
            有動 = True
            continue
        動 = 詞形.動詞原形(w)
        if 形(w) & 事形:
            有動 = 有動 or bool(動 and (動 != w or 有主) and any((詞形.動詞原形(x) == 動 for x in 事字)))
            continue
        向 = '失' if w in 表['重提_已去'] else '得' if w in 表['重提_已來'] else 向表.get(w)
        if 向 and 定數 and (事向 == {向}):
            有動 = True
            continue
        if 動 and 數 and any((_動同義(動, y) for y in {詞形.動詞原形(x) for x in 事字 if x not in 虛} if y and y != w)):
            有動 = True
            continue
        return False
    return 有動

def 重提正規(q: str) -> str:
    句們 = 切句(q)
    return ' '.join(句們) if len(句們) > 2 and _重提(句們) else q

def _重提(句們: list) -> bool:
    表 = 載()
    時 = _式(表['重提_時間字'])
    改 = False
    for i in range(1, len(句們)):
        s = 句們[i].strip()
        if not s.endswith(('.', '!')):
            continue
        前 = next((句們[j] for j in range(i - 1, -1, -1) if re.search('\\d', 句們[j])), None)
        if not 前:
            continue
        m = re.match(f'(?i)^(?:(?:and|but|then|so),? )?(?:{時}) (?P<子>[^,;]+), (?P<主>[^;]+)$', s)
        if m and _同一件事(m['子'], 前, 表):
            句們[i] = f"After that, {m['主']}"
            改 = True
            continue
        m = re.match(f'(?i)^(?P<主>[^,;]*\\d[^,;]*?),? (?:after|once|following) (?P<子>[^,;]+)[.!]$', s)
        if m and re.search(f"\\d|\\b(?:{_式(表['重提_事名'])})\\b", m['子']) and _同一件事(m['子'], 前, 表):
            主 = m['主']
            if re.match('(?:He|She|They|It|The|His|Her|Their)\\b', 主):
                主 = 主[0].lower() + 主[1:]
            句們[i] = f'After that, {主}.'
            改 = True
    return 改

def 事件正規(q: str) -> str:
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    改 = _未發生(句們)
    改 = _末量子句(句們) or 改
    改 = _未遂(句們) or 改
    改 = _先發生(句們) or 改
    改 = _倒著講(句們) or 改
    改 = _並列分詞合一(句們) or 改
    if 改:
        q = ' '.join(句們)
    from fractions import Fraction

    def _數串(v):
        return str(int(v)) if v.denominator == 1 else str(float(v))

    def _換rest(m):
        tot = Fraction(m['n'])
        part = Fraction(m['m'])
        if tot <= part:
            return m.group(0)
        rem = _數串(tot - part)
        return f"{m['A']} {m['h']} {m['n']} {m['x']}. {m['A']} {m['v']} {m['m']} {m['x']} to {m['B']}. {m['A']} {m['v']} {rem} {m['x']} to {m['C']}."
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))(?P<A>[A-Z][a-z]+) (?P<h>had|has|started with|originally had) (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?)\\. (?:(?P=A)|He|She) (?P<v>gave|handed|sent|lent|passed|brought|sold) (?P<m>\\d+(?:\\.\\d+)?) (?P=x) to (?P<B>[A-Z][a-z]+) and the rest to (?P<C>[A-Z][a-z]+)\\.', _換rest, q)
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))(?P<A>[A-Z][a-z]+) (?P<v>gave|handed|sent|lent|passed|brought|sold) (?P<m>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) to (?P<B>[A-Z][a-z]+) and (?P<v2>gave|handed|sent|lent|passed|brought|sold) (?P<k>\\d+(?:\\.\\d+)?) (?P=x) to (?P<C>[A-Z][a-z]+)\\.', '\\g<A> \\g<v> \\g<m> \\g<x> to \\g<B>. \\g<A> \\g<v2> \\g<k> \\g<x> to \\g<C>.', q)
    m_rec = re.search('(?P<q>How many (?P<x>[a-z]+(?: [a-z]+)?) did (?P<C>[A-Z][a-z]+) (?:receive|get)\\?)$', q)
    if m_rec:
        C = m_rec['C']
        x = m_rec['x']
        body = q[:m_rec.start()].strip()
        if re.search(f'\\bto {re.escape(C)}\\b', body) and (not re.search(f'\\b{re.escape(C)} (?:had|has|started with|originally had) \\d+', body)):
            q = f'{C} had 0 {x}. {body} How many {x} does {C} have?'

    def _換條件折(m):
        tot = Fraction(m['q']) * Fraction(m['p'])
        thr = Fraction(m['t'])
        op = m['op'].lower()
        ok = tot > thr if op in ('exceeds', 'is over', 'is more than') else tot >= thr
        if ok:
            return f"The price of the {m['x']} is ${_數串(tot)}. {m['S']} has a ${m['d']} off coupon."
        return f"{m['S']} {m['v']} {m['q']} {m['x']} at ${m['p']} each."
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))A (?:store|shop|market|bakery|cafe|bookstore|vendor) (?:gives|offers) a \\$(?P<d>\\d+(?:\\.\\d+)?) discount if the (?:total|order|purchase|bill) (?P<op>is at least|exceeds|is over|is more than|is) \\$(?P<t>\\d+(?:\\.\\d+)?)\\. (?P<S>[A-Z][a-z]+) (?P<v>buys|bought|orders|ordered|gets|got) (?P<q>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) (?:at|for) \\$(?P<p>\\d+(?:\\.\\d+)?) each\\.', _換條件折, q)

    def _換定額折(m):
        tot = Fraction(m['q']) * Fraction(m['p'])
        return f"The price of the {m['x']} is ${_數串(tot)}. {m['S']} has a ${m['d']} off coupon."
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))(?P<S>[A-Z][a-z]+) (?P<v>buys|bought|orders|ordered) (?P<q>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) (?:at|for) \\$(?P<p>\\d+(?:\\.\\d+)?) each and (?:gets|got|receives|received) a \\$(?P<d>\\d+(?:\\.\\d+)?) discount\\.', _換定額折, q)

    def _換運費(m):
        tot = Fraction(m['q']) * Fraction(m['p'])
        thr = Fraction(m['t'])
        op = m['op'].lower()
        free = tot >= thr if op == 'is at least' else tot > thr
        if free:
            return f"{m['S']} {m['v']} {m['q']} {m['x']} at ${m['p']} each."
        return f"{m['S']} buys {m['q']} {m['x']} at ${m['p']} each and a ${m['f']} shipping fee."
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))Shipping costs \\$(?P<f>\\d+(?:\\.\\d+)?) unless the (?:order|total|purchase|bill) (?P<op>exceeds|is over|is more than|is at least) \\$(?P<t>\\d+(?:\\.\\d+)?)\\. (?P<S>[A-Z][a-z]+) (?P<v>orders|ordered|buys|bought) (?P<q>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) (?:at|for) \\$(?P<p>\\d+(?:\\.\\d+)?) each\\.', _換運費, q)

    def _換假設等(m):
        diff = _數串(Fraction(m['k']) * 2)
        A, B, x = (m['A'], m['B'], m['x'])
        a_known = bool(re.search(f'\\b{re.escape(A)} (?:has|had|owns|owned) \\d+', q))
        if a_known:
            return f'{B} has {diff} fewer {x} than {A}.'
        return f'{A} has {diff} more {x} than {B}.'
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))If (?P<A>[A-Z][a-z]+) (?:gave|gives|handed|hands|sent|sends|lent|lends|passed|passes) (?P<k>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) to (?P<B>[A-Z][a-z]+), they would have the same number of (?P=x)\\.', _換假設等, q)
    _ing過 = {'receiving': 'received', 'giving': 'gave', 'buying': 'bought', 'selling': 'sold', 'losing': 'lost', 'finding': 'found', 'getting': 'got', 'spending': 'spent', 'eating': 'ate', 'taking': 'took', 'winning': 'won', 'paying': 'paid', 'lending': 'lent', 'sending': 'sent', 'handing': 'handed', 'picking': 'picked', 'collecting': 'collected', 'baking': 'baked', 'making': 'made', 'earning': 'earned', 'adding': 'added', 'removing': 'removed', 'donating': 'donated', 'sharing': 'shared'}
    _原過 = {'receive': 'received', 'give': 'gave', 'buy': 'bought', 'sell': 'sold', 'lose': 'lost', 'find': 'found', 'get': 'got', 'spend': 'spent', 'eat': 'ate', 'take': 'took', 'win': 'won', 'pay': 'paid', 'lend': 'lent', 'send': 'sent', 'hand': 'handed', 'pick': 'picked', 'collect': 'collected', 'bake': 'baked', 'make': 'made', 'earn': 'earned', 'add': 'added', 'remove': 'removed', 'donate': 'donated', 'share': 'shared'}

    def _換倒裝(m):
        v1 = _ing過.get(m['v1'].lower(), m['v1'][:-3] + 'ed')
        v2 = _原過.get(m['v2'].lower(), m['v2'] + ('d' if m['v2'].endswith('e') else 'ed'))
        return f"First, {m['S']} {v1} {m['r1']}. Then {m['S']} {v2} {m['r2']}{m['p']}"
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))Only after (?P<v1>[a-z]+ing) (?P<r1>[^.?!]+?) did (?P<S>[A-Z][a-z]+) (?P<v2>[a-z]+) (?P<r2>[^.?!]+?)(?P<p>[.!])', _換倒裝, q)
    return q

def _未發生(句們: list) -> bool:
    d = 載()['未發生']
    問 = 句們[-1] if 句們[-1].rstrip().endswith('?') else ''
    if not 問:
        return False
    數, 物 = ('\\d+(?:\\.\\d+)?', '[a-z]+(?: [a-z]+)?')
    分詞, 否, 計, 沒做 = (_式(d['得被動']), _式(d['被動否定']), _式(d['計畫動']), _式(d['沒做']))
    改 = False
    i = 0
    while i < len(句們) - 1:
        s = 句們[i]
        if not re.search("\\b(?:not|never|n't)\\b", 問) and (re.match(f'^{_主式} (?:{否}) (?:{分詞}) (?:the |any of the )?{數} {物}(?: by [A-Za-z ]+)?[.!]$', s) or re.match(f'^{數} {物} (?:{否}) (?:{分詞}) to [A-Za-z ]+[.!]$', s) or re.match(f"^{_主式} (?:{_式(d['主動否定'])}) (?:{_式(d['給原'])}) (?:[A-Z][a-z]+|him|her|them) {數} {物}[.!]$", s)):
            del 句們[i]
            改 = True
            continue
        m = re.match(f'^(?P<s>{_主式}) (?:{計}) (?P<v>[a-z]+) (?P<n>{數}) (?P<x>{物})(?P<r>(?: (?:to|for|from) [A-Za-z ]+?)?),? (?:but|and|yet) (?:(?:he|she|they) )?(?:{沒做})(?: to)?[.!]$', s)
        if m:
            q = re.match(f"^How many more (?P<x>{物}) did [A-Za-z ]+? (?:{_式(d['計畫原'])})(?: to [a-z]+)? than (?:he|she|they|[A-Z][a-z]+)\\b", 問)
            if q and q['x'] == m['x']:
                句們[:] = [f"{m['s']} planned to {m['v']} {m['n']} {m['x']} but {過去式(m['v'])} only 0 {m['x']}.", f"How many fewer {m['x']} did {m['s']} {m['v']} than planned?"]
                return True
            if not re.search(f"\\b(?:{_式(d['計畫原'])})", 問):
                del 句們[i]
                改 = True
                continue
        m = re.match(f'^(?P<s>{_主式}) (?P<v>[a-z]+) (?:only )?(?P<n>{數}) (?P<x>{物}) instead of (?P<m>{數})(?: (?P=x))?(?P<r>[^.!?]*)[.!]$', s)
        if m:
            q = re.match(f"^How many (?P<d>more|fewer|less) {m['x']} did (?:he|she|they|it|{re.escape(m['s'])}) (?P<v>[a-z]+)(?: than (?:planned|(?:he|she|they) planned))?\\?$", 問)
            if q and 過去式(q['v']) == m['v'] and (len(句們) == 2):
                句們[:] = [f"{m['s']} planned to {q['v']} {m['m']} {m['x']} but {m['v']} only {m['n']} {m['x']}.", f"How many {('fewer' if q['d'] == 'less' else q['d'])} {m['x']} did {m['s']} {q['v']} than planned?"]
                return True
            if not re.search(f"\\b(?:{_式(d['替換問'])})\\b", 問):
                句們[i] = f"{m['s']} {m['v']} {m['n']} {m['x']}{m['r']}."
                改 = True
        i += 1
    return 改

def _末量子句(句們: list) -> bool:
    d = 載()['未發生']
    數, 物 = ('\\d+(?:\\.\\d+)?', '[a-z]+(?: [a-z]+)?')
    現 = _式(載()['現在詞'])
    改 = False
    i = 0
    while i < len(句們):
        s = 句們[i]
        m = re.match(f'^(?P<a>[^,?]*\\d[^,?]* (?:to|from) (?P<b>[A-Z][a-z]+)), who (?:(?:{現}) (?P<h>has|have) (?P<n>{數} {物})|(?P<h2>has|have) (?P<n2>{數} {物}?) (?:{現}))[.!]$', s)
        if m:
            句們[i:i + 1] = [m['a'] + '.', f"Now {m['b']} has {m['n'] or m['n2']}."]
            改 = True
            i += 2
            continue
        m = re.match(f"^(?P<a>(?P<s>{_主式}) (?:{_式(d['給動'])}) (?:away )?{數} (?P<x>{物})(?: to [A-Za-z ]+?| away)?),? (?:and|but) (?:{_式(d['留動'])}) (?P<n>{數})(?: (?P=x))?(?: for (?:himself|herself|themselves))?[.!]$", s)
        if m:
            主 = m['s']
            代 = 'the ' + 主.split(' ', 1)[1] if 主.split(' ')[0] in ('A', 'An', 'The') else 主.lower() if 主.lower() in _代 else 主
            句們[i:i + 1] = [m['a'] + '.', f"Now {代} {('have' if 主 == 'They' else 'has')} {m['n']} {m['x']}."]
            改 = True
            i += 2
            continue
        i += 1
    return 改

def 選一不明(q: str):
    d = 載()['未發生']
    for s in 切句(q):
        if s.rstrip().endswith('?') or re.search('\\$|(?i:\\b(?:' + _式(d['選一略過']) + ')\\b)', s):
            continue
        m = re.search('\\b(\\d+(?:\\.\\d+)?)(?: [a-z]+){0,2} or (?:(?:he|she|they) )?(?:[a-z]+ )?(\\d+(?:\\.\\d+)?)\\b', s)
        if m and re.search('(?i)\\b(?:all|each|every)\\b[^,]*\\beither \\d', s):
            continue
        if m and m[1] != m[2]:
            return f'【規則守門】or 二選一沒說是哪個（{m[0]}）：{s[:80]}'
    return None

def 全指對象(q: str):
    import 問句讀法
    表 = 問句讀法.載().get('多價買全') or {}
    句們 = 切句(q)
    單 = lambda w: re.sub('ies$', 'y', w) if w.endswith('ies') else re.sub('(?<=[sxh])es$|(?<!s)s$', '', w)
    物, 末價 = ([], -1)
    for i, s in enumerate(句們[:-1]):
        for m in re.finditer('(?i)\\b(?:(?:an?|the) ([a-z]+) costs|([a-z]+) cost) \\$?\\d', s):
            物.append((m[1] or m[2]).lower())
            末價 = i
    if len(物) < 2 or len({單(w) for w in 物}) != len(物):
        return None
    買 = _式(表.get('買動') or [])
    for j in range(末價 + 1, len(句們) - 1):
        m = re.search(f'\\b(?:{買}) (?:(?P<both>both)|all|(?:\\d+|[a-z]+) of each)(?: of them)?[.!]$', 句們[j])
        if not m:
            continue
        提 = []
        for s in 句們[末價 + 1:j]:
            if re.search(f'\\b(?:{買})\\b', s):
                return None
            提 += [w for w in re.findall('[a-z]+', s.lower()) if 單(w) in {單(x) for x in 物}]
        中 = [w for w in 物 if 單(w) in {單(x) for x in 提}]
        if len(中) == 1:
            return f'【規則守門】{m[0]} 指哪幾樣不明（前一句只提到 {中[0]}）：{句們[j][:80]}'
        if m['both'] and len(中 or 物) != 2:
            return f'【規則守門】both 對不上兩樣東西（報價 {len(物)} 樣）：{句們[j][:80]}'
        if not 中 or len(中) == len(物):
            return None
        if re.search(f"\\b(?:{_式(表.get('找零問') or [])})\\b", 句們[-1]):
            return f"【規則守門】{m[0]} 只指 {'、'.join(中)}，找零／剩錢的讀法還不會略過沒買的：{句們[j][:80]}"
        return (j, 中)
    return None

def _並列分詞合一(句們: list) -> bool:
    改 = False
    for i, s in enumerate(句們):
        新 = re.sub('(?i)\\b(\\d+(?:\\.\\d+)?(?: [a-z]+)? (?:are|were|is|was|got|get) )([a-z]+(?:ed|en)) and ([a-z]+(?:ed|en))\\b(?!\\s*,?\\s*\\d)', '\\1\\3', s)
        if 新 != s:
            句們[i], 改 = (新, True)
    return 改

def 否定部分(q: str) -> str:
    表 = 載()
    否 = _式(表['否定助動'])
    句們 = 切句(q)
    改 = False
    for i, s in enumerate(句們):
        if i == 0 or s.rstrip().endswith('?'):
            continue
        m = re.match(f'^(?P<s>{_主式}) (?:{否}) (?P<v>[a-z]+)(?P<away> away)? (?P<n>\\d+(?:\\.\\d+)?)(?P<rest> of [^.!?]*| [a-z]+[^.!?]*)?(?P<p>[.!])$', s)
        if not m or not re.search('\\d', ' '.join(句們[:i])):
            continue
        句們[i] = f"{m['s']} {過去式(m['v'])}{m['away'] or ''} all but {m['n']}{m['rest'] or ''}{m['p']}"
        改 = True
    return ' '.join(句們) if 改 else q

def 否定類別問(q: str) -> str:
    句們 = 切句(q)
    if not 句們 or not 句們[-1].rstrip().endswith('?'):
        return q
    問 = 句們[-1]
    m = re.search('\\bnot (?P<a>[a-z]+) (?P<x>[a-z]+)\\b', 問)
    if not m:
        return q
    a, x = (m['a'], m['x'])
    頭 = x[:-1] if x.endswith('s') else x
    身 = ' '.join(句們[:-1])
    類 = {w.lower() for w in re.findall(f'(?i)\\b([a-z]+) {re.escape(頭)}s?\\b', 身)} - {'the', 'a', 'an', 'of', 'each', 'per', 'all', 'and', 'many', 'some', 'those', 'these', 'his', 'her', 'their'}
    if a not in 類 or len(類) != 2:
        return q
    b = next(iter(類 - {a}))
    句們[-1] = 問[:m.start()] + f'{b} {x}' + 問[m.end():]
    return ' '.join(句們)

def 全但不切(m) -> str:
    前 = re.split('[.!?,;]\\s', m.string[:m.start()])[-1]
    if re.search('\\bbut\\b', m.group(0)) and re.search('(?i)\\b(?:all|everyone|everybody|everything)\\b(?!.*\\b(?:is|are|was|were|has|have|had)\\b)', 前):
        return m.group(0)
    return '. '

def 時段同指(q: str) -> str:
    片 = _式((載().get('時段同指') or {}).get('片語') or [])
    if not 片 or not re.search(f'(?i)\\s(?:{片})\\s*[.?!]', q):
        return q
    import 率時長
    時 = _式(率時長._表().get('時單位') or [])
    if not 時:
        return q
    句們 = 切句(q)
    for i, s in enumerate(句們):
        m = re.search(f'(?i),?\\s(?:{片})(?=\\s*[.?!]$)', s)
        if not m or not re.search('\\d', s[:m.start()]):
            continue
        段們 = [mm for 前 in 句們[:i] for mm in re.finditer(f'(?i)\\bfor (?P<d>\\d+|[a-z]+) (?P<t>{時})s?\\b', 前)]
        if not 段們:
            continue
        mr = ([None] + list(re.finditer(f'(?i)\\b(?:every|each|per|an?) (?P<t>{時})\\b', s[:m.start()])))[-1]
        if mr and len({(x['d'].lower(), x['t'].lower()) for x in 段們}) == 1 and (mr['t'].lower() == 段們[0]['t'].lower()):
            句們[i] = s[:m.start()] + f" for {段們[0]['d']} {段們[0]['t']}{('' if 段們[0]['d'] in ('1', 'one') else 's')}" + s[m.end():]
            continue
        句們[i] = s[:m.start()] + s[m.end():]
    return ' '.join(句們)

def 容量句(q: str) -> str:
    表 = 載().get('容量句') or {}
    放, 必, 全 = (_式(表.get('放入動詞') or []), _式(表.get('必須') or []), _式(表.get('全動詞') or []))
    if not (放 and 必 and 全):
        return q
    from 每句出事實 import _幹
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    改 = False
    for i, s in enumerate(句們[:-1]):
        m = re.search(f'(?i)(?P<n>\\d+) (?P<y>[a-z]+) (?:{必}) (?:{放}) (?:into|in) (?P<x>[a-z]+) with a capacity of (?P<m>\\d+)(?: (?P<y2>[a-z]+))? each\\.$', s)
        if m and (not m['y2'] or _幹(m['y2']) == _幹(m['y'])) and m['x'].lower().endswith('s'):
            前 = s[:m.start()].strip()
            mp = re.match('^(?P<p>(?:In|On|At) (?:the|a|an) [a-z]+(?: [a-z]+)?),$', 前)
            if 前 and (not mp):
                continue
            句們[i] = f"There are {m['n']} {m['y']}" + (f" {mp['p'][0].lower()}{mp['p'][1:]}" if mp else '') + f". Each {_幹(m['x'])} holds {m['m']} {m['y']}."
            改 = True
    問 = 句們[-1]
    mq = re.search(f'(?i)\\b(?:to (?:{全})|for) all (?P<n>\\d+) (?P<y>[a-z]+)\\b', 問)
    if mq and re.match('(?i)^(?:how many|what is the (?:fewest|least|smallest|minimum))\\b', 問):
        y = _幹(mq['y'])
        身 = ' '.join(句們[:-1])
        身數物 = [_幹(w) for w in re.findall('\\b\\d+ (?:[a-z]+ ){0,2}?([a-z]+)\\b', 身)]
        容 = re.search(f"(?i)\\b(?:each|every) [a-z]+ (?:can |could |will )?(?:holds?|contains?|carry|carries|fits?|takes?)(?: up to| at most)? \\d+ {re.escape(mq['y'])}\\b", 身)
        if 容 and 身數物.count(y) == 1:
            句們 = [f"There are {mq['n']} {mq['y']}."] + 句們[:-1] + [問[:mq.start('n')] + 'the' + 問[mq.end('n'):]]
            改 = True
    return ' '.join(句們) if 改 else q

def 合計代稱(q: str) -> str:
    詞 = _式((載().get('合計代稱') or {}).get('合計詞') or [])
    if not 詞 or not re.search('(?i)\\bthey have\\b', q):
        return q
    from 句子成分 import 是人名
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    身 = ' '.join(句們[:-1])
    名們 = []
    for w in re.findall('\\b[A-Z][a-z]+\\b', 身):
        if w not in 名們 and 是人名(w, q):
            名們.append(w)
    非首大寫 = {w for s in 句們[:-1] for w in re.findall('(?<!^)(?<![.!?] )\\b[A-Z][a-z]+\\b', s)}
    if len(名們) < 2 or 非首大寫 - set(名們):
        return q
    改 = False
    for i, s in enumerate(句們[:-1]):
        m = re.search(f'(?:,? and |^)(?:(?i:{詞}),? )they have (?P<n>\\d+) (?P<x>[a-z]+)(?: (?i:{詞}))?\\.$', s) or re.search(f'(?:,? and |^)[Tt]hey have (?P<n>\\d+) (?P<x>[a-z]+) (?i:{詞})\\.$', s)
        if not m:
            continue
        新 = (f'{名們[0]} and {名們[1]}' if len(名們) == 2 else ', '.join(名們[:-1]) + f', and {名們[-1]}') + f" have {m['n']} {m['x']} altogether."
        前 = s[:m.start()].strip()
        句們[i] = 前.rstrip(',') + '. ' + 新 if 前 else 新
        改 = True
    return ' '.join(句們) if 改 else q

def 被動未知得失(q: str) -> str:
    表 = (載().get('被動未知得失') or {}).get('動詞') or {}
    if not 表 or not re.search('(?i)\\bsome [a-z]+ (?:were|was) ', q):
        return q
    from 句子成分 import 是人名
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    身 = ' '.join(句們[:-1])
    名們 = []
    for w in re.findall('\\b[A-Z][a-z]+\\b', 身):
        if w not in 名們 and 是人名(w, q):
            名們.append(w)
    if len(名們) != 1:
        return q
    S = 名們[0]
    改 = False
    for i, s in enumerate(句們[:-1]):
        m = re.match(f'^(?:(?P<前>(?:then|later|after that),?\\s+))?[Ss]ome (?P<x>[a-z]+) (?:were|was) (?P<v>{_式(表)})\\b(?P<r>(?!\\s+by\\b).*)$', s, re.I)
        if not m:
            continue
        x = m['x']
        if not any((re.search(f'\\b{re.escape(S)}\\b[^.]*\\b\\d+[^.]*\\b{re.escape(x)}\\b', p) for p in 句們[:i])):
            continue
        句們[i] = f"{m['前'] or ''}{S} {表[m['v'].lower()]} some {x}{m['r']}"
        句們[i] = 句們[i][0].upper() + 句們[i][1:]
        改 = True
    return ' '.join(句們) if 改 else q

def 各自比較展開(q: str) -> str:
    句們 = 切句(q)
    改 = False
    for i, s in enumerate(句們[:-1]):
        m = re.match('^(?P<前>(?:[A-Z][a-z]+, )?)(?P<a>[A-Z][a-z]+) and (?P<b>[A-Z][a-z]+) each (?P<v>have|had) (?P<r>.+\\b(?:as many|as much|times|more|fewer|less)\\b.+\\b(?:than|as) [A-Z][a-z]+\\b.*)\\.$', s)
        if not m or m['a'] == m['b']:
            continue
        v = 'has' if m['v'] == 'have' else 'had'
        句們[i] = f"{m['前']}{m['a']} {v} {m['r']}. {m['b']} {v} {m['r']}."
        改 = True
    return ' '.join(句們) if 改 else q

def 被動雙賓(q: str) -> str:
    d = 載().get('被動雙賓') or {}
    表, 受格 = (d.get('動詞') or {}, d.get('受格') or {})
    if not 表 or not re.search('(?i)\\b(?:is|are|was|were|been) (?:' + _式(表) + ') ', q):
        return q
    import 數詞
    詞值 = 數詞.整數詞()
    子 = re.compile(f'^(?P<前>(?:[A-Z][^,]*,\\s+)?)(?P<r>{_式(受格)}|[A-Z][a-z]+|[Tt]he [a-z]+) (?:is|are|was|were|has been|have been|had been) (?P<v>{_式(表)}) (?P<n>\\$?\\d[\\d,]*(?:\\.\\d+)?|(?i:{_式(詞值)})) (?P<x>(?:[a-z]+ )?[a-z]+) by (?P<a>[A-Z][a-z]+|(?:the|his|her|their|a|an) [a-z]+)(?P<rest>(?:[ ,][^.]*)?)\\.$')
    冠 = ('The', 'His', 'Her', 'Their', 'A', 'An')
    句們 = 切句(q)
    改 = False
    for i, s in enumerate(句們[:-1]):
        m = 子.match(s)
        if not m or m['r'] in 冠:
            continue
        r = 受格.get(m['r'], m['r'])
        if r.startswith('The '):
            r = 'the ' + r[4:]
        a = m['a']
        if not m['前']:
            a = a[0].upper() + a[1:]
        elif a.split()[0] in 冠:
            a = a[0].lower() + a[1:]
        句們[i] = f"{m['前']}{a} {表[m['v']]} {m['n']} {m['x']} to {r}{m['rest']}."
        改 = True
    return ' '.join(句們) if 改 else q

def 被動施事(q: str) -> str:
    d = 載().get('被動施事') or {}
    表, 非施 = (d.get('動詞') or {}, {w.lower() for w in d.get('非施事詞') or []})
    if not 表 or not re.search('(?i)\\b(?:is|are|was|were) [a-z]+ by\\b', q):
        return q
    句們 = 切句(q)
    import 數詞
    詞值 = 數詞.整數詞()
    子 = re.compile(f'^(?P<n>\\d+(?:\\.\\d+)?|[Ss]ome|[Aa]ll|(?i:{_式(詞值)})) (?P<more>(?:more|additional|extra) )?(?P<x>[a-z]+) (?:is|are|was|were) (?P<v>{_式(表)}) by (?P<a>(?:(?:the|a|an|his|her|their|its|some|many|several) )?[a-z]+|[A-Z][a-z]+)(?P<r>(?:[ ,][^.]*)?)$')

    def 持有者(x, 前句們):
        找 = []
        for p in 前句們:
            for m in re.finditer(f'(?:^|\\band |, )(?:(?P<冠>[Aa]n?|[Tt]he) (?P<w>[a-z]+)|(?P<名>[A-Z][a-z]+)) (?:has|had|have|owns|owned|keeps|kept|stocks|stocked) (?:\\d[\\d,.]*|exactly \\d+) {re.escape(x)}\\b', p):
                h = (m['名'], True) if m['名'] else (f"the {m['w']}", False)
                if h not in 找:
                    找.append(h)
        return 找[0] if len(找) == 1 else None
    改 = False
    for i, s in enumerate(句們[:-1]):
        mp = re.match('^(?P<前>(?:(?![^,]* (?:is|are|was|were) )[A-Z][^,]*,\\s+)?)(?P<身>.*)\\.$', s)
        if not mp:
            continue
        段們 = re.split(f'\\s+and\\s+(?=\\d|(?i:{_式(詞值)})\\b)', mp['身'])
        新段, 換 = ([], False)
        for j, 段 in enumerate(段們):
            m = 子.match(段)
            if not m or m['a'].split()[-1].lower() in 非施:
                新段.append(段)
                continue
            式, 接 = 表[m['v']]
            h = 持有者(m['x'], 句們[:i]) if 接 else ('', True)
            if h is None or (接 == 'of' and (not h[1])):
                新段.append(段)
                continue
            n = m['n'] if m['n'][0].isdigit() else str(詞值.get(m['n'].lower(), m['n'].lower()))
            a = m['a']
            if h[0] and a.lower() == h[0].lower() or re.match('\\s*(?:from|of)\\b', m['r']):
                接 = ''
            物 = {'from': f"{n} {m['more'] or ''}{m['x']} from {h[0]}", 'of': f"{n} of {h[0]}'s {m['x']}"}.get(接, f"{n} {m['more'] or ''}{m['x']}")
            if j == 0 and (not mp['前']):
                a = a[0].upper() + a[1:]
            elif a.split()[0] in ('The', 'A', 'An', 'His', 'Her', 'Their', 'Its', 'Some', 'Many', 'Several'):
                a = a[0].lower() + a[1:]
            新段.append(f"{a} {式} {物}{m['r']}")
            換 = True
        if 換:
            句們[i] = f"{mp['前']}{' and '.join(新段)}."
            改 = True
    return ' '.join(句們) if 改 else q

def 親屬同位(q: str) -> str:
    詞們 = (載().get('親屬同位') or {}).get('親屬詞') or []
    if not 詞們:
        return q
    親 = _式(詞們)
    from 句子成分 import 是人名
    對 = {}
    for m in re.finditer(f'\\b(?:[Hh]is|[Hh]er|[Tt]heir) ({親}) ([A-Z][a-z]+)\\b', q):
        r, n = (m.group(1).lower(), m.group(2))
        if not 是人名(n, q):
            return q
        if 對.get(r, n) != n:
            return q
        對[r] = n
    if not 對:
        return q
    if not re.search(f"\\b(?:[Hh]is|[Hh]er|[Tt]heir) (?:{'|'.join(map(re.escape, 對))})\\b(?! [A-Z])", q):
        return q
    新 = re.sub(f'\\b(?:[Hh]is|[Hh]er|[Tt]heir) ({親}) ([A-Z][a-z]+)\\b', lambda m: m.group(2), q)

    def 換(m):
        n = 對.get(m.group(1).lower())
        if not n:
            return m.group(0)
        return n
    新 = re.sub(f'\\b(?:[Hh]is|[Hh]er|[Tt]heir) ({親})\\b(?! [A-Z])', 換, 新)
    return 新

def 泛稱回指(q: str) -> str:
    表 = (載().get('泛稱回指') or {}).get('詞') or {}
    if not 表:
        return q
    找 = list(re.finditer('\\b[Tt]he (' + _式(表) + ')\\b(?!\\s+[A-Z])', q))
    if not 找:
        return q
    from 句子成分 import 是人名, _中性名
    import 事件框架
    名們 = _泛稱候選名(q)
    if not 名們:
        return q
    性們 = {n: None if n.lower() in _中性名 else 事件框架._性別(n) for n in 名們}
    出 = q
    for w in sorted({m.group(1).lower() for m in 找}):
        g, 複 = (表[w]['性'], 表[w]['複'])
        if re.search('(?i)\\b(?:a|an|another|one|each|every|other|some)\\s+' + re.escape(w) + '\\b|\\b' + re.escape(複) + '\\b', q):
            continue
        同 = [n for n in 名們 if 性們[n] in (g, None)]
        if len(同) != 1:
            continue
        首 = next((m.start() for m in 找 if m.group(1).lower() == w))
        if not re.search('\\b' + re.escape(同[0]) + '\\b', q[:首]):
            continue
        出 = re.sub('\\b[Tt]he ' + re.escape(w) + '\\b(?!\\s+[A-Z])', 同[0], 出)
    return 出

def _泛稱候選名(q: str) -> list:
    from 句子成分 import 是人名
    名們 = []
    for m in re.finditer('\\b[A-Z][a-z]+\\b', q):
        n = m.group(0)
        if re.search('\\b(?:Mr|Mrs|Ms|Miss|Dr|Mx)\\.?\\s*$', q[:m.start()]):
            continue
        if n not in 名們 and 是人名(n, q, m.start()):
            名們.append(n)
    return 名們

def 泛稱指不明(q: str) -> str:
    表 = (載().get('泛稱回指') or {}).get('詞') or {}
    if not 表:
        return ''
    找 = list(re.finditer('\\b[Tt]he (' + _式(表) + ')\\b(?!\\s+[A-Z])', q))
    if not 找:
        return ''
    from 句子成分 import _中性名
    import 事件框架
    w = 找[0].group(1).lower()
    g = 表[w]['性']
    前 = q[:找[0].start()]
    候 = [n for n in _泛稱候選名(q) if re.search('\\b' + re.escape(n) + '\\b', 前) and (None if n.lower() in _中性名 else 事件框架._性別(n)) in (g, None)]
    if len(候) >= 2:
        return f"【規則守門】「the {w}」可能是 {'、'.join(候)}，指誰不明"
    return ''

def 住距干擾(q: str) -> str:
    表 = 載().get('住距干擾') or {}
    單, 詞 = (表.get('距離單位') or [], 表.get('距離詞') or [])
    if not 單:
        return q
    句們 = 切句(q)
    刪 = [i for i, s in enumerate(句們[:-1]) if re.fullmatch(f'[A-Z][a-z]+ (?:lives|lived) \\d+(?:\\.\\d+)? (?:{_式(單)}) (?:away(?: from [a-z ]+)?|from [a-z ]+)\\.', s)]
    if len(刪) != 1:
        return q
    其餘 = ' '.join((s for i, s in enumerate(句們) if i not in 刪))
    if re.search(f'(?i)\\b(?:{_式(詞)})s?\\b', 其餘):
        return q
    return 其餘

def 屬性干擾(q: str) -> str:
    表 = 載().get('屬性干擾') or {}
    反 = {}
    for a, b in 表.get('反義對') or []:
        反[a], 反[b] = (b, a)
    停 = set(表.get('停詞') or [])
    if not 反:
        return q
    句們 = 切句(q)
    if len(句們) < 3 or not 句們[-1].rstrip().endswith('?'):
        return q
    N = _數式()
    m整 = re.fullmatch(f'(?:(?:A|An|The) [a-z]+(?: [a-z]+)? (?:has|have)|There (?:are|were)) (?:{N}) (?P<x>[a-z]+)\\b[^,]*\\.', 句們[0])
    if not m整:
        return q
    X = m整['x']
    if not X.endswith('s') and X not in (表.get('不規則複數總集合') or []):
        return q

    def _幹(w):
        return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w
    問 = 句們[-1]
    問字 = {_幹(w) for w in re.findall('[a-z]+', 問.lower())} - {_幹(w) for w in 停}
    for i in range(1, len(句們) - 1):
        s = 句們[i]
        段們 = None
        m = re.fullmatch(f'Of (?:these|those|the|them)(?: {re.escape(X)})?, (?P<b>[^.]+)\\.', s)
        if m and (not re.search('\\b(?:rest|remaining|others|remainder|other)\\b', m['b'])):
            段們 = []
            for p in re.split(',\\s+(?:and\\s+)?|\\s+and\\s+(?=(?:' + N + ')\\b)', m['b']):
                mp = re.fullmatch(f'(?P<n>{N}) (?:of them )?(?P<p>[a-z][a-z ]*)', p, re.I)
                if not mp:
                    段們 = None
                    break
                段們.append((mp['n'], mp['p']))
        m = re.fullmatch(f'There (?:are|were) (?P<n>{N}) (?P<a>[a-z]+) {re.escape(X)},? and (?P<m>{N}) {re.escape(X)} (?P<p>[a-z][a-z ]*)\\.', s, re.I)
        if m:
            段們 = [(m['n'], ('are ' if s.startswith('There are') else 'were ') + m['a']), (m['m'], m['p'])]
        if not 段們 or len(段們) < 2:
            continue
        指 = []
        for n, p in 段們:
            mc = re.fullmatch('(?:are|were) (?P<c>[a-z]+)', p)
            if mc:
                c = _幹(mc['c'])
                if c in 問字 or 反.get(c) in 問字:
                    指.append((n, p, c))
            elif {_幹(w) for w in p.split()} - {_幹(w) for w in 停} & 問字:
                指.append((n, p, None))
        if len(指) != 1 or 指[0][2] is None:
            return q
        n, p, c = 指[0]
        句們[i] = f'{n} of the {X} {p}.'
        if 反.get(c) in 問字:
            第三 = set(表.get('第三類') or []) - {X, _幹(X)}
            if 第三 & set(re.findall('[a-z]+', q[:q.rfind(問)].lower())):
                return q
            mq = re.fullmatch(f'How many (?:(?P<a>[a-z]+) {re.escape(X)}|(?P<b>[a-z]+)) (?:are|were) there\\?', 問)
            w = mq and _幹(mq['a'] or mq['b'])
            if not mq or w != 反[c]:
                return q
            句們[-1] = f'How many {X} {p.split()[0]} not {p.split()[1]}?'
        return ' '.join(句們)
    return q

def _數式() -> str:
    import 數詞
    return '(?:\\d+(?:\\.\\d+)?|' + _式({**數詞.個, **數詞.十}) + ')'

def 餘下分句(q: str) -> str:
    表 = 載().get('餘下分句') or {}
    現, 剩, 留 = (_式(表.get('現在詞') or []), _式(表.get('剩詞') or []), _式(表.get('留下分詞') or []))
    if not (現 and 剩 and 留):
        return q
    N = _數式()
    句們 = 切句(q)
    for i, s in enumerate(句們[:-1]):
        m = re.fullmatch(f'(?P<前>(?P<s>[A-Z][a-z]+|He|She|They) [a-z]+ (?:{N}) (?P<x>[a-z]+)(?: [^,.]*?)?),? and (?:{現}) (?P<h>has|have) (?P<m>{N})(?: (?P<x2>[a-z]+))? (?:{剩})\\.', s, re.I)
        if m and m['s'][0].isupper():
            X = m['x2'] or m['x']
            句們[i] = f"{m['前']}. {m['s']} {m['h']} {m['m']} {X} {表['剩詞'][0]}."
            continue
        m = re.fullmatch(f'(?P<前>[A-Z][^,]*?),? (?:{留}) (?P<m>{N}) (?P<x>[a-z]+)(?P<pp> (?:in|on|at) (?:the|a|an) [a-z]+)?\\.', s)
        if m:
            句們[i] = f"{m['前']}. {m['m']} {m['x']} {('was' if m['m'] in ('1', 'one') else 'were')} {表['剩詞'][0]}{m['pp'] or ''}."
            continue
        m = re.fullmatch(f'There (?P<b>are|is) (?:{現}) (?P<m>{N}) (?P<r>[^.]+)\\.', s)
        if m:
            句們[i] = f"There {m['b']} {m['m']} {m['r']} {表['現在詞'][0]}."
    新 = ' '.join(句們)
    return 新 if 新 != ' '.join(切句(q)) else q

def 加入代稱(q: str) -> str:
    表 = 載().get('加入代稱') or {}
    動, 代 = (_式(表.get('動詞') or []), _式(表.get('代') or []))
    if not (動 and 代):
        return q
    句們 = 切句(q)
    for i, s in enumerate(句們):
        m = re.search(f'\\b(?:more )?(?P<x>[a-z]+s) (?P<v>{動}) (?:{代})(?=[.?])', s)
        if m and i > 0 and re.search(f"\\b{m['x']}\\b", ' '.join(句們[:i])):
            句們[i] = s[:m.end('v')] + s[m.end():]
    新 = ' '.join(句們)
    return 新 if 新 != ' '.join(切句(q)) else q

def 歸屬句(q: str) -> str:
    動們 = (載().get('歸屬句') or {}).get('動詞') or {}
    if not 動們:
        return q
    from 句子成分 import 是人名

    def 換(m):
        if not 是人名(m['S'], q):
            return m.group(0)
        句 = f"{m['S']} {動們[m['v'].lower()]} {m['n']} {m['x']}."
        return 句
    return re.sub(f'(?:(?<=^)|(?<=[.!?] ))(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) (?P<v>{_式(動們)}) (?:to )?(?P<S>[A-Z][a-z]+)\\.', 換, q)

def 單位統一(q: str) -> str:
    import 英文讀解_七六錢幣 as 錢幣
    if (r := 錢幣.改寫(q)):
        q = r[0]
    import 單位換算 as 換
    from fractions import Fraction

    def 展式(w, n):
        全 = 換.數後單位(w)
        u = 換.單位(全)
        if not u or u.dim == '時間' or w.lower() in (u.english[0], u.english[1]):
            return w
        return u.english[0] if n == 1 else u.english[1]

    def 展(m):
        w = m['u']
        全 = 換.數後單位(w)
        u = 換.單位(全)
        if not u or u.dim == '時間' or w.lower() in (u.english[0], u.english[1]):
            return m.group(0)
        if re.match('\\s*(?:/|per\\b)', q[m.end():]):
            return m.group(0)
        名 = u.english[0] if Fraction(m['n'].replace(',', '')) == 1 else u.english[1]
        return f"{m['n']} {名}"
    if '=' in q or re.search('(?i)\\b(?:every|each|per|an|a) (?:second|minute|hour|day|week)\\b|/', q):
        return q
    q2 = re.sub('(?<![\\w.$,/])(?P<n>\\d+(?:,\\d{3})*(?:\\.\\d+)?) (?P<u>[A-Za-z]{1,3})\\b', 展, q)
    q2 = re.sub('(?i)\\b(?P<h>(?:many|much|in) )(?P<u>[A-Za-z]{1,3})\\b', lambda m: m['h'] + 展式(m['u'], 2), q2)
    句們 = 切句(q2)
    if len(句們) < 2:
        return q2
    求 = [換.單位(w) for w in re.findall('[A-Za-z]+', 句們[-1]) if 換.單位(w)]
    if len(求) != 1 or 求[0].dim == '時間':
        return q2
    r = 換.改寫(q2)
    return r[0] if r else q2

def 自家收藏(q: str) -> str:
    d = 載().get('自家收藏') or {}
    動, 藏 = (d.get('動詞') or [], d.get('收藏詞') or [])
    if not 動 or not 藏:
        return q
    式 = '\\b(?P<S>[A-Z][a-z]+|He|She|They) (?P<v>' + '|'.join(map(re.escape, 動)) + ') (?P<n>\\d[\\d,]*(?:\\.\\d+)?) (?:more )?(?P<x>[a-z]+(?: [a-z]+)?) to (?P<p>his|her|their) (?:own )?(?:[a-z]+ )?(?:' + '|'.join(map(re.escape, 藏)) + ')\\b'
    相配 = {'He': 'his', 'She': 'her', 'They': 'their'}

    def 換(m):
        if m['S'] in 相配 and 相配[m['S']] != m['p']:
            return m.group(0)
        v = 'got' if m['v'] == 'added' else 'get' if m['S'] == 'They' else 'gets'
        return f"{m['S']} {v} {m['n']} more {m['x']}"
    return re.sub(式, 換, q)

def 同句them還原(q: str) -> str:
    import 單位換算

    def 換(m):
        前 = m.group(1)
        物們 = {w for w in re.findall('(?<![$.\\d])\\b\\d+ ([a-z]+)\\b', 前) if w not in ('each', 'per', 'more') and getattr(單位換算.單位(w), 'dim', '') != '美元貨幣'}
        if len(物們) != 1:
            return m.group(0)
        return f'{前}and {m.group(2)} the {物們.pop()} {m.group(3)} '
    return re.sub('((?:^|(?<=[.!?]\\s))[^.!?]*?\\b\\d+ [a-z]+ [^.!?]*?)and ([a-z]+) them (at|for) (?=\\$?\\d)', 換, q)

def 被動分詞前置量(q: str) -> str:
    d = 載().get('被動分詞前置量') or {}
    樣, 測 = (d.get('樣') or {}, d.get('被動量測') or {})
    數 = '(?P<n>\\d[\\d,]*(?:\\.\\d+)?) (?P<u>[a-z]+)'
    if 樣 and 'Having been' in q:
        式 = re.compile('(?:^|(?<=[.!?] ))Having been (?P<v>' + '|'.join(map(re.escape, 樣)) + ') ' + 數 + '(?P<of> of [a-z]+)?, (?P<S>(?:[Aa]n?|[Tt]he) [a-z]+)(?P<r>[^.!?\\d]*)\\.')

        def 換(m):
            S = m['S'][0].upper() + m['S'][1:]
            return 樣[m['v']].format(S=S, n=m['n'], u=m['u'], of=m['of'] or '')
        q = 式.sub(換, q)
    if 測:
        q = re.sub('(?:^|(?<=[.!?] ))(?P<S>(?:[Aa]n?|[Tt]he) [a-z]+) (?:is|was) (?P<v>' + '|'.join(map(re.escape, 測)) + ') ' + 數 + '\\.', lambda m: f"{m['S']} {測[m['v']]} {m['n']} {m['u']}.", q)
    return q

def 他人所有物(q: str) -> str:
    d = 載().get('他人所有物') or {}
    消, 取 = (d.get('消耗') or [], d.get('取得') or [])
    if not 消 and (not 取):
        return q
    from 句子成分 import 是人名

    def 換(m):
        S, P, v = (m['S'], m['P'], m['v'].lower())
        if not 是人名(P, q):
            return m.group(0)
        if S.split()[0] in ('His', 'Her', 'Their', 'The', 'My', 'Our', 'Its') and v not in 消:
            return m.group(0)
        if S == P:
            return f"{S} {m['v']} {m['n']} {m['x']}." if v in 消 else m.group(0)
        if v in 消:
            return f"{P} lost {m['n']} of the {m['x']}." if '/' in m['n'] else f"{P} lost {m['n']} {m['x']}."
        if 是人名(S, q):
            return f"{S} took {m['n']} {m['x']} from {P}."
        return m.group(0)
    return re.sub(f"(?:(?<=^)|(?<=[.!?] ))(?P<S>[A-Z][a-z]+(?: [a-z]+)?) (?P<v>{_式(消 + 取)}) (?P<n>\\d+/\\d+|\\d+(?:\\.\\d+)?) of (?P<P>[A-Z][a-z]+)'s (?P<x>[a-z]+)\\.", 換, q)

def 關係子句拆(q: str) -> str:
    詞們 = (載().get('關係子句拆') or {}).get('關係詞') or []
    from 句子成分 import 是人名
    _關 = 載().get('關係子句拆') or {}

    def _表式(k, 源=None):
        return _式((源 if 源 is not None else _關).get(k) or []) or '(?!)'

    def 換whom(m):
        if not (是人名(m['B'], q) and 是人名(m['A'], q)):
            return m.group(0)
        rest = re.sub('^already\\s+', '', m['r'])
        init_a = (m['ia'] or '').strip()
        prefix = f"{m['B']} {rest} {init_a}" if init_a else f"{m['B']} {rest}"
        return f"{prefix} {m['A']} {m['vp']} to {m['B']}."
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))(?P<B>[A-Z][a-z]+), whom (?P<A>[A-Z][a-z]+) (?P<vp>(?:' + _表式('whom動詞') + ') \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?) to, (?P<r>[a-z][^.?!]*[.!])(?P<ia> (?P=A) (?:had|started with|originally had) \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?[.!])?', 換whom, q)
    問段 = q.rsplit('?', 1)[0].rsplit('.', 1)[-1] if '?' in q else ''
    if not re.search('\\b(?:' + _表式('問時距詞') + ')\\b', 問段, re.I):

        def 剝干擾(m):
            if not 是人名(m['N'], q):
                return m.group(0)
            return f"{m['N']} {m['r']}"
        q = re.sub('(?:(?<=^)|(?<=[.!?] ))(?P<N>[A-Z][a-z]+), who (?:' + _表式('移動動詞') + ') \\d+(?:\\.\\d+)? (?:' + _表式('時距單位') + ')[^,.?!]*, (?P<r>[a-z][^.?!]*[.!])', 剝干擾, q)
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))(?P<N>[A-Z][a-z]+), who (?P<c>(?:has|had|owns|owned) (?:\\d+ (?:more|fewer|less)|twice as many|half as many|\\d+ times as many|three times as many) [a-z]+(?: [a-z]+)? (?:than|as) [A-Z][a-z]+), (?P<r>[a-z][^.?!]*[.!])', lambda m: f"{m['N']} {m['c']}. {m['N']} {m['r']}" if 是人名(m['N'], q) else m[0], q)

    def _單容(w):
        if w.endswith(('boxes', 'dishes', 'batches', 'pouches')):
            return w[:-2]
        if w.endswith('shelves'):
            return w[:-3] + 'f'
        return w[:-1] if w.endswith('s') and len(w) > 3 else w
    q = re.sub('(?:(?<=^)|(?<=[.!?] ))(?P<C>(?:The|A|An) [a-z]+) whose (?P<sub>[a-z]+) hold (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) each has (?P<m>\\d+(?:\\.\\d+)?) (?P=sub)(?P<p>[.!])', lambda m: f"{m['C']} has {m['m']} {m['sub']}{m['p']} Each {_單容(m['sub'])} holds {m['n']} {m['x']}{m['p']}", q)

    def 剝同位(m):
        if not (是人名(m['N'], q) and 是人名(m['P'], q)):
            return m.group(0)
        return f"{m['N']} {m['r']}"
    q = re.sub("(?:(?<=^)|(?<=[.!?] ))(?P<N>[A-Z][a-z]+), (?P<P>[A-Z][a-z]+)'s (?:" + _式(((載().get('親屬同位') or {}).get('親屬詞') or []) + (_關.get('同位人際詞') or [])) + '), (?P<r>[a-z][^.?!]*[.!])', 剝同位, q)
    句列 = 切句(q)
    if len(句列) >= 3:
        前置, 其餘 = ([], [])
        for idx, st in enumerate(句列):
            if idx > 0 and idx < len(句列) - 1 and re.fullmatch('[A-Z][a-z]+ (?:' + _表式('初量動詞') + ') \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?[.!]', st):
                前置.append(st)
            else:
                其餘.append(st)
        if 前置:
            q = ' '.join(前置 + 其餘)
    if not 詞們:
        return q
    只拆 = set((載().get('關係子句拆') or {}).get('拆動詞') or [])

    def 換(m):
        if not 是人名(m['N'], q) or m['c'].split()[0].lower() not in 只拆:
            return m.group(0)
        return f"{m['N']} {m['c']}. {m['N']} {m['r']}"
    return re.sub(f'(?:(?<=^)|(?<=[.!?] ))(?P<N>[A-Z][a-z]+), (?:{_式(詞們)}) (?P<c>[^,.?!]+), (?P<r>[a-z][^.?!]*[.?!])', 換, q)

def 各自分數(q: str) -> str:
    詞們 = (載().get('各自分數') or {}).get('分數詞') or []
    if not 詞們:
        return q
    from 句子成分 import 是人名

    def 換(m):
        名們 = re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m['名'])
        if len(名們) < 2 or not all((re.fullmatch('[A-Z][a-z]+', n) and 是人名(n, q) for n in 名們)):
            return m.group(0)
        import 吸附
        v = m['v']
        v3 = v if v.endswith('ed') or v in ('gave', 'took', 'ate', 'sold', 'lost', 'spent', 'kept') else v + 'es' if re.search('(?:s|sh|ch|x|o)$', v) else v + 's'
        尾, 粒 = (m['t'], m['p'] or '')
        收 = re.fullmatch(' to ([A-Z][a-z]+)', 尾)
        if 收 and v in ('give', 'gave') and (q.count(收.group(1)) == 1):
            尾, 粒 = ('', ' away')
        句們 = []
        for n in 名們:
            性 = 吸附._性別(n.lower())
            所 = {'f': 'her', 'm': 'his'}.get(性, f"{n}'s")
            句們.append(f"{n} {v3}{粒} {m['f']} of {所} {m['x']}{尾}.")
        return ' '.join(句們)
    return re.sub(f'(?:(?<=^)|(?<=[.!?] ))(?P<名>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) each (?P<v>[a-z]+)(?P<p> away)? (?P<f>{_式(詞們)}) of their (?P<x>[a-z]+)(?P<t>(?: [a-z]+)*(?: [A-Z][a-z]+)?)\\.', 換, q)

def 各有(q: str) -> str:
    動們 = (載().get('各有') or {}).get('持有動詞') or {}
    if not 動們:
        return q
    from 句子成分 import 是人名

    def 換(m):
        名們 = re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m['名'])
        if len(名們) < 2 or not all((re.fullmatch('[A-Z][a-z]+', n) and 是人名(n, q) for n in 名們)):
            return m.group(0)
        v = 動們[m['v'].lower()]
        片 = [f"{n} {v} {m['n']} {m['x']}" for n in 名們]
        return ', '.join(片[:-1]) + ' and ' + 片[-1] + '.'
    return re.sub(f'(?:(?<=^)|(?<=[.!?] ))(?P<名>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?P<v>{_式(動們)}) (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) each\\.', 換, q)

def 鐘點區間(q: str) -> str:
    import 問句讀法
    鐘 = 問句讀法.載().get('鐘點句') or {}
    表 = 載().get('鐘點區間') or {}
    起, 止 = (_式(鐘.get('起詞') or []), _式(鐘.get('止詞') or []))
    上, 下, 整 = (表.get('上午') or [], 表.get('下午') or [], 表.get('整點') or [])
    if not 起 or not 止 or (not (上 or 下)):
        return q
    標 = _式(上 + 下 + 整)
    時 = '(\\d{1,2})(?::(\\d{2}))?(?:\\s*(' + 標 + '))?'
    m = re.search('(?i)\\b(?:' + 起 + ') at ' + 時 + '(,? and (?:it |then )?(?:' + 止 + ') at )' + 時 + '(?![\\w:])', q)
    if not m:
        return q
    h1, mm1, t1, 中, h2, mm2, t2 = m.groups()
    if not (t1 or t2 or mm1 is None or (mm2 is None)):
        return q
    下們 = {w.lower() for w in 下}
    上們 = {w.lower() for w in 上}

    def 半(t):
        t = (t or '').lower()
        return '下' if t in 下們 else '上' if t in 上們 else None
    p1, p2 = (半(t1), 半(t2))
    p1, p2 = (p1 or p2, p2 or p1)

    def 分(h, mm, p):
        h, mm = (int(h), int(mm or 0))
        if mm > 59 or h > 23 or (p and (h > 12 or h == 0)):
            return None
        if p:
            h = h % 12 + (12 if p == '下' else 0)
        return h * 60 + mm
    a, b = (分(h1, mm1, p1), 分(h2, mm2, p2))
    if a is None or b is None or b <= a:
        return q
    尾 = q[m.end():]
    句點 = '.' if (t2 or '').endswith('.') and (not 尾.strip() or re.match('\\s+[A-Z]', 尾)) else ''
    新 = f'{q[m.start():m.start(1)]}{a // 60}:{a % 60:02d}{中}{b // 60}:{b % 60:02d}{句點}'
    return q[:m.start()] + 新 + 尾

def 合稱量問(q: str) -> str:
    m = re.search('\\b[Ww]hat (?P<be>is|was|are|were) their (?:combined|total) (?P<w>length|weight|height|distance|width|mass)\\b(?P<r>[^?]*)\\?\\s*$', q)
    if not m:
        return q
    身 = q[:m.start()]
    mx = re.search('\\b(?:[Aa]n?|[Tt]he first|[Oo]ne) (?P<x>[a-z]+) (?:is|was|weighs|measures)\\b[^.?!]*\\b(?:another|the second|the other) (?P=x) (?:is|was|weighs|measures)\\b', 身)
    if not mx:
        return q
    x = mx['x']
    複 = x[:-1] + 'ies' if re.search('[^aeiou]y$', x) else x + 'es' if re.search('(?:s|x|ch|sh)$', x) else x + 's'
    return q[:m.start()] + f"What {m['be']} the total {m['w']} of the two {複}{m['r']}?" + q[m.end():]

def 時段前(q: str) -> str:
    表 = 載().get('時段前') or {}
    每, 累, 指 = (_式(表.get('每詞') or []), _式(表.get('累計詞') or []), _式(表.get('時段指詞') or []))
    if not (每 and 指):
        return q
    import 思考迴圈_方程 as _方
    句們 = 切句(q)
    if len(句們) != 3:
        return q
    數 = '[A-Za-z0-9]+'
    a = re.match(f'^(?P<s>[A-Z][a-z]+) (?P<v>[a-z]+?)(?:es|s) (?P<n>{數}) (?P<x>[a-z]+(?: [a-z]+)?) (?:{每}) (?P<w>[a-z]+)\\.$', 句們[0])
    b = re.match(f'^After (?P<k>{數}) (?P<w>[a-z]+?)s?, (?P<s>[A-Za-z]+) (?:has|had) (?P<pp>[a-z]+) (?P<m>{數}) (?P<x>[a-z]+(?: [a-z]+)??)(?: (?:{累}))?\\.$', 句們[1]) if 累 else None
    c = re.match(f'^How many (?P<x>[a-z]+(?: [a-z]+)?) (?:did|had) (?P<s>[A-Za-z]+) (?P<v>[a-z]+) before (?:{指}) (?P<k>{數}) (?P<w>[a-z]+?)s?\\?$', 句們[2])
    if not (a and b and c):
        return q
    n, k, m, k2 = (_方._值(x) for x in (a['n'], b['k'], b['m'], c['k']))
    if None in (n, k, m, k2) or k != k2 or a['w'] != b['w'] or (a['w'] != c['w']):
        return q
    if not a['x'] == b['x'] == c['x']:
        return q
    根 = a['v'][:3]
    if not (b['pp'].startswith(根) and c['v'].startswith(根)):
        return q
    主 = a['s']
    for 代 in (b['s'], c['s']):
        if 代 != 主 and 代.lower() not in _代:
            return q
    句們[:] = [f"{主} had some {a['x']}.", f"{主} gets {a['n']} {a['x']} every {a['w']} for {b['k']} {a['w']}s.", f"Now {主} has {b['m']} {a['x']}.", f"How many {a['x']} did {主} have at first?"]
    return ' '.join(句們)

def 省略與倍數還原(q: str) -> str:
    句們 = 切句(q)
    改 = False
    _省 = 載().get('省略與倍數還原') or {}
    _倍對 = _省.get('倍數詞') or {}
    _so = _式(_省.get('so_did動詞') or []) or '(?!)'
    _too = _式(_省.get('did_too動詞') or []) or '(?!)'
    _倍 = _式(list(_倍對)) or '(?!)'
    for i, s in enumerate(句們):
        m1 = re.match('^(?P<s1>[A-Z][a-z]+) (?P<vp>(?:' + _so + ') \\d+(?:\\.\\d+)? (?:more )?[a-z]+(?: [a-z]+)?),? and so did (?P<s2>[A-Z][a-z]+)(?P<p>[.!])$', s)
        if m1:
            句們[i] = f"{m1['s1']} {m1['vp']}{m1['p']} {m1['s2']} {m1['vp']}{m1['p']}"
            改 = True
            continue
        m2 = re.match('^(?P<head>[A-Z][a-z]+ (?:had|has|have|started with) \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?) and did too(?P<p>[.!])$', s)
        if m2 and i > 0:
            prev = 句們[i - 1]
            mp = re.search(' and (?P<vp>(?:' + _too + ') \\d+(?:\\.\\d+)? (?:more )?[a-z]+(?: [a-z]+)?)[.!]$', prev)
            if mp:
                句們[i] = f"{m2['head']} and {mp['vp']}{m2['p']}"
                改 = True
                continue
        m3 = re.match('^(?P<s1>[A-Z][a-z]+) (?P<v1>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<obj>[a-z]+(?: [a-z]+)?),? and (?P<s2>[A-Z][a-z]+) (?P<v2>[a-z]+) (?P<k>' + _倍 + '|\\d+(?:\\.\\d+)? times) as many(?P<p>[.!])$', s)
        if m3:
            k_raw = m3['k'].lower()
            k_str = f'{_倍對[k_raw]} times' if k_raw in _倍對 else k_raw
            句們[i] = f"{m3['s1']} {m3['v1']} {m3['n']} {m3['obj']}{m3['p']} {m3['s2']} {m3['v2']} {k_str} as many {m3['obj']} as {m3['s1']}{m3['p']}"
            改 = True
            continue
    return ' '.join(句們) if 改 else q

def 圈數句(q: str) -> str:
    表 = 載().get('圈數句') or {}
    場, 位, 動, 趟 = (表.get(k) or [] for k in ('場地', '單位', '動詞', '趟法'))
    if not (場 and 位 and 動 and 趟) or not re.search('(?i)\\btimes\\b', q):
        return q
    句們 = 切句(q)
    if len(句們) < 3:
        return q
    長式 = re.compile(f'^(?:A|The) (?:[a-z]+ )?(?P<場>{_式(場)}) is (?P<L>\\d+(?:\\.\\d+)?) (?P<u>{_式(位)}) long\\.$')
    趟式 = re.compile(f'^(?P<S>[A-Z][a-z]+) (?P<v>{_式(動)}) (?P<趟>{_式(趟)}) (?P<n>\\d+) times\\.$')
    長們 = [(i, m) for i, s in enumerate(句們[:-1]) if (m := 長式.match(s))]
    趟們 = [(i, m) for i, s in enumerate(句們[:-1]) if (m := 趟式.match(s))]
    if len(長們) != 1 or len(趟們) != 1 or 長們[0][0] >= 趟們[0][0]:
        return q
    (i長, a), (i趟, b) = (長們[0], 趟們[0])
    指場 = re.search(f'\\b(?:{_式(場)})\\b', b['趟'])
    if 指場 and 指場.group(0) != a['場']:
        return q
    句們[i趟] = f"{b['S']} {b['v']} {b['n']} laps. Each lap is {a['L']} {a['u']}."
    del 句們[i長]
    return ' '.join(句們)
_百式 = '(?:\\d+(?:\\.\\d+)?(?:%| percent)|[A-Za-z]+(?:-[a-z]+)? percent)'

def 述語分類(q: str) -> str:
    動 = (載().get('述語分類') or {}).get('動詞') or []
    if not 動:
        return q
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    體式 = re.compile(f'^(?P<q>{_百式}) of (?P<the>the|them|these|those)(?: (?P<o>[a-z]+))? (?P<p>(?:{_式(動)}) (?:[a-z]+ ){{0,2}}[a-z]+)\\.$')
    問式 = re.compile(f"^How many (?P<o>[a-z]+) (?P<neg>do not |don't |did not |didn't )?(?P<p>(?:{_式(動)}) (?:[a-z]+ ){{0,2}}[a-z]+)\\?$")
    mq = 問式.match(句們[-1])
    if not mq:
        return q
    體 = [(i, m) for i, s in enumerate(句們[:-1]) if (m := 體式.match(s))]
    if len(體) != 1:
        return q
    i, m = 體[0]
    if m['p'] != mq['p'] or (m['o'] and m['o'] != mq['o']):
        return q
    import 每句出事實 as _M
    標 = _M._幹(re.sub('[^a-z]', '', m['p']))
    句們[i] = f"{m['q']} of {m['the']}{(' ' + m['o'] if m['o'] else '')} are {標}."
    句們[-1] = f"How many {('not' if mq['neg'] else '')}{標} {mq['o']} are there?"
    return ' '.join(句們)

def 部分反推(q: str) -> str:
    佔 = (載().get('部分反推') or {}).get('佔詞') or []
    句們 = 切句(q)
    if len(句們) not in (2, 3) or not 佔:
        return q
    身 = 句們[:-1]
    m = re.match(f'^(?P<q>{_百式}) of the (?P<o>[a-z]+) in (?:a|the) (?P<y>[a-z]+) (?:are|is) (?P<a>[a-z]+)\\.$', 身[0])
    if len(身) == 2:
        m0 = re.match('^(?:A|The) (?P<y>[a-z]+) has (?P<n>\\d+) (?P<a>[a-z]+)\\.$', 身[0])
        m1 = re.match(f'^The (?P<a>[a-z]+) (?:{_式(佔)}) (?P<q>{_百式}) of (?:all )?(?:the )?(?P<o>[a-z]+)(?: in the (?P<y>[a-z]+))?\\.$', 身[1])
        if m0 and m1 and (m0['a'] == m1['a']) and (not m1['y'] or m1['y'] == m0['y']):
            return ' '.join([f"{m1['q']} of the {m1['o']} in the {m0['y']} are {m0['a']}.", f"The {m0['y']} has {m0['n']} {m0['a']}.", 句們[-1]])
    if len(身) == 1:
        m = re.match(f'^There (?:are|were) (?P<n>\\d+) (?P<a>[a-z]+) in (?:a|the) (?P<y>[a-z]+), which (?:is|was|are|were) (?P<q>{_百式}) of (?:the total number of|all(?: the)?|the) (?P<o>[a-z]+)\\.$', 身[0])
        if m:
            return ' '.join([f"{m['q']} of the {m['o']} in the {m['y']} are {m['a']}.", f"There are {m['n']} {m['a']} in the {m['y']}.", 句們[-1]])
    return q

def 比例說法(q: str) -> str:
    for 式, 換 in (載().get('比例說法') or {}).get('式們') or []:
        q = re.sub(式, lambda m: 換.replace('{1}', m[1]).replace('{2}', m[2]).replace('{3}', ':' + m[3] if m[3] else ''), q)
    return q
