# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from 英文讀解_每份 import _乾淨
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開():
    return os.environ.get('英文讀解_五八背景', '1') != '0' and '--不要讀解_五八背景' not in sys.argv

def _子(名):
    return f'--不要讀解_五八{名}' not in sys.argv
_數詞 = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million dozen dozens half halves third thirds fourth fourths quarter quarters fifth fifths once twice thrice double doubled triple tripled'.split()
_量詞 = 'each every per all some rest remaining remainder left more less fewer another both none several many much few total altogether sum average times twice extra same equal equally evenly split divided shared whole entire only percent first second last no not never yet nothing nobody instead can could would might may'.split() + ["n't"]
_詞 = re.compile('\\b(?:' + '|'.join(_數詞 + _量詞) + ')\\b', re.I)
_面額 = re.compile('\\$\\d[\\d,]*(?:\\.\\d+)?(?= (?:bills?|notes?|coins?)\\b)|\\b\\d+-(?:dollar|cent) (?:bills?|notes?|coins?)\\b', re.I)
_數 = re.compile('\\d')

def _句(q):
    return [s for s in _句成.切句(q.strip(), '舊稱謂St前瞻錢數引號') if s]
_托 = re.compile('\\b(?:ask|asks|asked|wonder|wonders|wondered|wanted to know|want to know)\\b[^.?!]*?\\b(?:if|whether)\\b[^.?!]*?\\b(?:could|can|would|might)\\b[^.?!]*', re.I)
_移動 = '\\b(?:gave|give|gives|sold|sell|sells|ate|eat|eats|lost|lose|loses|bought|buy|buys|spent|spend|spends|used|use|uses|took|take|takes|got|get|gets|received|receive|donated|shared|split|threw|broke|paid|pay|found|collected|picked|made|baked|put|placed|added|removed|left)\\b'

def _有量(s):
    t = _托.sub(' ', _面額.sub(' ', s))
    if os.environ.get('A1七七回程') != '0' and re.search('\\b(?:all the way back|the way back|back home|returned home|round trip)\\b', t, re.I):
        return True
    if not re.search(_移動, t, re.I):
        t = re.sub('\\ball (?=(?:her|his|their|its|my|our|the) [a-z]+)', ' ', t, flags=re.I)
        t = re.sub('\\bfirst(?=\\s*[.,;!])', ' ', t, flags=re.I)
    return bool(_數.search(t) or _詞.search(t) or re.search("n't\\b", t))
_非名 = {'the', 'a', 'an', 'if', 'when', 'while', 'since', 'because', 'after', 'before', 'finally', 'next', 'then', 'there', 'it', 'this', 'that', 'these', 'those', 'he', 'she', 'they', 'we', 'i', 'you', 'his', 'her', 'their', 'our', 'my', 'being', 'on', 'in', 'at', 'for', 'as', 'so', 'but', 'and', 'later', 'now', 'today', 'yesterday', 'also', 'first', 'last'}
_節日 = {'thanksgiving', 'christmas', 'halloween', 'easter', 'summer', 'winter', 'spring', 'fall', 'autumn', 'valentine', "valentine's", 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december', 'new', 'year', 'day', 'eve'}

def _有名(s, 他句=''):
    for w in set(re.findall("\\b[A-Z][a-z]+(?:'s)?", s)):
        w = re.sub("'s$", '', w).lower()
        if w in _非名 or w in _節日:
            continue
        return True
    return False

def _數們(s):
    return sorted(re.findall('\\d+(?:,\\d{3})*(?:\\.\\d+)?', s))
_容動 = '(?:serve|serves|carry|carries|hold|holds|fit|fits|seat|seats|contain|contains|accommodate|accommodates|take|takes|store|stores)'
_數字 = '(?:\\d[\\d,]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred)'

def _容量(q):
    用 = []
    pat = re.compile('\\b(Every|Each|every|each) ([a-z]+(?: of [a-z]+)?) (?:can|could|will|is able to) (?:only )?' + _容動 + ' (?:a maximum of |up to |at most |exactly )?(' + _數字 + ') ([a-z]+(?: of [a-z]+)?)')

    def _換a(m):
        頭 = re.sub(' of .*', '', m.group(4))[:4].lower()
        容 = m.group(2).split()[0][:4].lower()
        if not re.search('\\bhow many ' + re.escape(容), q[m.end():], re.I):
            return m.group(0)
        其他 = q[:m.start()] + ' ' + q[m.end():]
        for n in re.finditer('(?<![\\w.$])\\d[\\d,]*(?:\\.\\d+)?(?![\\d.]*\\w)', 其他):
            後 = 其他[n.end():n.end() + 60].lower()
            if not re.match('\\s+(?:of (?:their|the|his|her|its|all) )?(?:[a-z]+ ){0,2}?' + re.escape(頭), 後):
                return m.group(0)
        用.append('容量句 can V → holds')
        return f'{m.group(1)} {m.group(2)} holds {m.group(3)} {m.group(4)}'
    q = pat.sub(_換a, q)
    問 = re.search('\\bhow many ([a-z]+?)(?:e?s)?\\b(?=[^?]*\\?\\s*$)', q, re.I)
    if 問 and re.search('\\bat a time\\b', q):
        w = 問.group(1).lower()
        if w not in ('time', 'minute', 'hour', 'day', 'piece', 'item', 'thing', 'people', 'person') and len(re.findall('\\bat a time\\b', q)) == 1 and re.search('\\b' + _數字 + ' [a-z]+(?: of [a-z]+)? at a time\\b', q):
            q = re.sub('\\bat a time\\b', f'in each {w}', q)
            用.append(f'at a time → in each {w}')
    pat2 = re.compile('\\b(If|if) (she|he|they|[A-Z][a-z]+) (?:was|were) able to (serve|carry|fit|seat|store|wash|fill|pack|make|bake)\\b')
    if 用:

        def _換c(m):
            v = m.group(3)
            過 = {'make': 'made', 'fit': 'fit', 'carry': 'carried'}.get(v, v + ('d' if v.endswith('e') else 'ed'))
            用.append('was able to V → V-ed')
            return f'{m.group(1)} {m.group(2)} {過}'
        q = pat2.sub(_換c, q)
    return (q, 用)
_人型 = {'child': 'children', 'kid': 'kids', 'adult': 'adults', 'student': 'students', 'senior': 'seniors', 'teacher': 'teachers', 'man': 'men', 'woman': 'women', 'boy': 'boys', 'girl': 'girls', 'member': 'members', 'parent': 'parents', 'guest': 'guests', 'youth': 'youths', 'infant': 'infants', 'toddler': 'toddlers', 'senior citizen': 'senior citizens'}
_人複 = {v: k for k, v in _人型.items()}

def _票價(q):
    句 = _句(q)
    if len(句) < 3:
        return (q, [])
    型 = '|'.join(sorted(_人型, key=len, reverse=True))
    價式 = re.compile('\\b(?:the )?(' + 型 + ")(?:'s|s'|s)? (tickets?|passes?|meals?|admissions?|admission tickets?|fares?|entrance fees?|tokens?) (?:cost|costs|are|is|sell for|sells for|cost only|costs only) \\$(\\d+(?:\\.\\d+)?)(?: each| apiece| per person| a person)?", re.I)
    價, 物們, 價句 = ({}, set(), set())
    for i, s in enumerate(句[:-1]):
        for m in 價式.finditer(s):
            t = m.group(1).lower()
            if t in 價:
                return (q, [])
            價[t] = m.group(3)
            物們.add(re.sub('s$', '', m.group(2).lower()))
            價句.add(i)
    if len(價) < 2 or len(物們) != 1:
        return (q, [])
    物 = 物們.pop()
    數, 數句 = ({}, set())
    人複式 = '|'.join(sorted(_人複, key=len, reverse=True))
    for i, s in enumerate(句[:-1]):
        if i in 價句:
            continue
        for m in re.finditer('\\b(\\d+) (' + 人複式 + ')\\b', s, re.I):
            t = _人複[m.group(2).lower()]
            if t in 數:
                return (q, [])
            數[t] = m.group(1)
            數句.add(i)
    if set(數) != set(價) or len(數句) != 1:
        return (q, [])
    i數 = next(iter(數句))
    if _數們(句[i數]) != sorted(數.values()):
        return (q, [])
    for i in 價句:
        if _數們(句[i]) != sorted((價[t] for t in 價 if re.search('\\$' + re.escape(價[t]) + '\\b', 句[i]))) or re.search('\\b(?:free|discount|off|half|more|less|than|except)\\b', 句[i], re.I):
            return (q, [])
    序 = [t for t in 價]
    複物 = 物 + 's' if not 物.endswith('s') else 物
    新句 = ['They buy ' + ' and '.join((f'{數[t]} {t} {複物}' for t in 序)) + '.']
    新句 += [f'{t[0].upper() + t[1:]} {複物} cost ${價[t]} each.' for t in 序]
    其他 = [s for i, s in enumerate(句[:-1]) if i != i數 and i not in 價句]
    問 = re.sub('\\b(the|all the|all) (?!(?:' + 型 + ')\\b)[a-z]+ (' + 複物 + ')\\b', '\\1 \\2', 句[-1])
    return (' '.join(新句 + 其他 + [問]), ['人數配票價 → 買 N 張'])

def 改寫(q):
    q0 = q
    用0 = []
    if _子('容量'):
        q, 用0 = _容量(q)
    if _子('票價'):
        q, u = _票價(q)
        用0 = 用0 + u
    新, 用 = _改寫(q)
    用 = 用0 + 用
    if not 用:
        return (q0, [])
    if set(_數們(新)) != set(_數們(q0)):
        return (q0, [])
    return (新, 用)

def _概念標到(s):
    try:
        import 概念全掃 as _全
        return _全.開() and _全.有概念(s)
    except Exception:
        return False

def _改寫(q):
    句 = _句(q)
    if len(句) < 2 or not 句[-1].rstrip().endswith('?'):
        return (q, [])
    身, 問 = (句[:-1], 句[-1])
    用 = []
    if _子('刪背景'):
        留 = [s for i, s in enumerate(身) if _有量(s) or _有名(s, ' '.join(句[:i] + 句[i + 1:])) or _概念標到(s)]
        if len(留) < len(身):
            用.append(f'刪背景句 {len(身) - len(留)}')
            身 = 留
    if _子('If資料'):
        m = re.match('\\s*If ([^?]+?), ((?:how|what|who|which|when|where|find)\\b[^?]*\\?)\\s*$', 問, re.I)
        if m and (not any((_數.search(_面額.sub(' ', s)) or re.search('\\b(?:' + '|'.join(_數詞) + ')\\b', s, re.I) for s in 身))) and _數.search(m.group(1)) and (not re.search("\\b(?:not|n't|would|could|had been|were to|instead)\\b", m.group(1), re.I)):
            條 = m.group(1).strip()
            身 = 身 + [條[0].upper() + 條[1:] + '.']
            問 = m.group(2)[0].upper() + m.group(2)[1:]
            用.append('If 段是唯一資料 → 搬回題身')
    if not 用:
        return (q, [])
    新 = ' '.join(身 + [問])
    if set(_數們(新)) != set(_數們(q)):
        return (q, [])
    return (新, 用)

def 解(q, 讀):
    q2, 用 = 改寫(q)
    if not 用 or q2 == q:
        return None
    r = 讀(q2)
    if _乾淨(r):
        return dict(r, 過程=list(r['過程']) + [f"（讀英文五八 背景／If 資料：{'、'.join(用)}｜{q2[-200:]}）"])
    return None
if __name__ == '__main__':
    sys.path.insert(0, _HERE)
    import 英文讀解 as ER
    for q in sys.argv[1:]:
        if q.startswith('--'):
            continue
        print('改寫：', 改寫(q))
        r = 解(q, ER.解)
        print('答：', r and r['value'])
        for l in (r or {}).get('過程', [])[-4:]:
            print('  ', l)
