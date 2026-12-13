# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_NUMW = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_NUMW.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'dozen': 12, 'a dozen': 12})
NUM = '(?:\\d+(?:[.,]\\d+)?|' + '|'.join(sorted((w for w in _NUMW if ' ' not in w), key=len, reverse=True)) + ')'
_DET = '(?:a|an|the|my|your|his|her|their|our|its|some|any)'
_OWN = {'your': 'you', 'my': 'i', 'his': 'he', 'her': 'she', 'their': 'they', 'our': 'we', 'its': 'it'}
_PRON = {'me': 'i', 'us': 'we', 'him': 'he', 'them': 'they', 'myself': 'i'}
CJK = re.compile('[㐀-鿿豈-\ufaff]')

def _n(tok):
    t = tok.lower().replace(',', '')
    if t in _NUMW:
        return _NUMW[t]
    return float(t) if '.' in t else int(t)

def _單(x):
    if len(x) > 4 and x.endswith('ies'):
        return x[:-3] + 'y'
    if len(x) > 4 and x.endswith(('sses', 'xes', 'ches', 'shes', 'zes')):
        return x[:-2]
    if len(x) > 3 and x.endswith('s') and (not x.endswith(('ss', 'us', 'is'))):
        return x[:-1]
    return x

def _名(x):
    x = re.sub('\\s+', ' ', x.strip().lower().strip(' .,;!?'))
    x = re.sub(f'^(?:{_DET})\\s+', '', x)
    ws = x.split()
    if ws:
        ws[-1] = _單(ws[-1])
    return ' '.join(ws)

def _主(x):
    x = re.sub('\\s+', ' ', x.strip().lower().strip(' .,;!?'))
    x = re.sub(f'^(?:{_DET})\\s+', '', x)
    return _PRON.get(x, x)

def _數名(x):
    x = re.sub('\\s+', ' ', x.strip().strip(' .,;!?'))
    m = re.match(f'^(?:{_DET}\\s+)?({NUM})\\s+(?:of\\s+)?(.+)$', x, re.I)
    if m:
        n = _n(m.group(1))
        return f'{_名(m.group(2))}:{n}'
    return _名(x)

def _動原(v):
    v = v.lower()
    irregular = {'has': 'have', 'does': 'do', 'is': 'be', 'are': 'be', 'was': 'be', 'were': 'be', 'had': 'have', 'did': 'do', 'went': 'go', 'took': 'take', 'gave': 'give', 'bought': 'buy', 'ate': 'eat', 'made': 'make', 'got': 'get'}
    if v in irregular:
        return irregular[v]
    if v.endswith('ies') and len(v) > 4:
        return v[:-3] + 'y'
    if v.endswith(('ches', 'shes', 'sses', 'xes', 'zes')):
        return v[:-2]
    if v.endswith('s') and (not v.endswith('ss')) and (len(v) > 3):
        return v[:-1]
    return v
_GREET = 'hello|hi|hey|howdy|greetings|good (?:morning|afternoon|evening)|welcome|nice to meet you|pleased to meet you|how do you do|yo|hiya|hello there|hi there|hey there'
_THANK = 'thanks|thank you|thx|many thanks|cheers|much appreciated|thanks a lot|thank you (?:very much|so much|a lot)|thanks (?:very much|so much)|i appreciate it|appreciate it'
_BYE = 'goodbye|good-bye|bye|bye-bye|bye bye|see you(?: later| soon| tomorrow| around)?|farewell|good night|take care|so long|later'
_STATE = "how are you(?: doing| today| feeling| now)?|how(?:'s| is) it going|how(?:'s| is) everything|how have you been|what(?:'s| is) up|how(?:'s| is) life|are you ok(?:ay)?|are you well|how do you feel"
_ZH = [('(?:你好嗎|你還好嗎|您好嗎|最近好嗎|你最近好嗎|近來如何|你好吗|你还好吗)', ('ask(state, you)',)), ('(?:你好|您好|嗨|哈囉|哈啰|早安|午安|早上好|下午好|晚上好|很高興認識你|初次見面)', ('act(greet)',)), ('(?:謝謝|谢谢|多謝|感謝|謝啦|感恩)', ('act(thank)',)), ('(?:再見|再见|拜拜|掰掰|晚安|明天見|下次見)', ('act(bye)',))]
_ZH_TAIL = '[你您妳們啊啦喔哦呀吧了的呢]*'
_IMP_V = 'give send pass hand show bring take get put place pick drop throw carry move push pull open close shut turn lift go come walk run jump climb enter leave stop wait stay follow find look search use buy sell trade make build craft mine harvest chop cut dig plant water feed eat drink cook bake heat fill empty light kill attack defend equip wear read write say tell ask call help let keep try check clean wash wipe sit stand sleep wake share add count draw paint sing play fix repair collect gather bury lock unlock remove set hold hit kick catch save buy sell order pay lend borrow return deliver forget remember back'.split()
_IMP_V = set(_IMP_V)
_PART = {'up', 'down', 'out', 'off', 'on', 'in', 'away', 'back', 'over', 'around', 'along'}
_DITR = {'give', 'send', 'pass', 'hand', 'show', 'bring', 'tell', 'lend', 'buy', 'sell', 'pay', 'feed', 'teach', 'get', 'make', 'cook'}
_PREP = ('to', 'in', 'into', 'on', 'onto', 'at', 'from', 'with', 'for', 'by', 'under', 'near', 'inside', 'behind', 'of', 'about', 'across', 'through')

def _詞組(s):
    return re.sub('\\s+', ' ', s.strip())

def _介詞(rest):
    parts = re.split('\\s+(' + '|'.join(_PREP) + ')\\s+', rest.strip(), flags=re.I)
    obj = parts[0]
    pp = []
    for i in range(1, len(parts) - 1, 2):
        pp.append((parts[i].lower(), parts[i + 1]))
    return (obj, pp)

def _請求(t, 報):
    s = _詞組(t)
    neg = False
    m = re.match("^(?:please\\s+)?(?:don't|do not|never)\\s+(.+)$", s, re.I)
    if m:
        neg, s = (True, m.group(1))
    s = re.sub('^please\\s+', '', s, flags=re.I)
    s = re.sub('\\s*,?\\s*please$', '', s, flags=re.I)
    m = re.match('^(?:can|could|would|will)\\s+you\\s+(?:please\\s+)?(.+)$', s, re.I)
    if m:
        s = m.group(1)
    m = re.match("^(?:let's|let us)\\s+(.+)$", s, re.I)
    if m:
        s, 報 = (m.group(1), 報 + ["提議（let's）當作請求"])
    ws = s.split()
    if not ws or ws[0].lower() not in _IMP_V:
        return None
    v = ws[0].lower()
    i = 1
    if i < len(ws) and ws[i].lower() in _PART and (v in {'pick', 'put', 'turn', 'give', 'take', 'set', 'come', 'go', 'look', 'get', 'throw', 'hand', 'drop', 'bring', 'fill', 'wake', 'cut', 'write', 'clean', 'try', 'check', 'keep', 'back'}):
        v += ' ' + ws[i].lower()
        i += 1
    if v == 'look' and i < len(ws) and (ws[i].lower() == 'at'):
        v, i = ('look at', i + 1)
    rest = ' '.join(ws[i:])
    if not rest:
        行 = f'request({v})'
        return [f'not({行})' if neg else 行]
    obj, pp = _介詞(rest)
    args = []
    if v.split()[0] in _DITR and obj:
        m = re.match(f'^(me|him|her|us|them|you|[A-Z][a-z]+)\\s+(.+)$', obj)
        if m and (not re.match(f'^(?:{_DET}|{NUM})\\b', obj, re.I)):
            args.append(_PRON.get(m.group(1).lower(), m.group(1).lower()))
            obj = m.group(2)
    if obj:
        args.append(_數名(obj))
    for p, np_ in pp:
        args.append(f'{p}={_名(np_)}')
    行 = f"request({v}, {', '.join(args)})"
    return [f'not({行})' if neg else 行]
_限定詞 = '(?:a|an|the|that|this|these|those|my|your|his|her|their|our|its)'
_關代 = '(?:who|whom|whose|which|that)'
_nlp = None
_常動 = set('have has need get buy sell eat make spend earn pay give use read own collect receive find keep save plant bake take lose put see carry catch win owe drink cook pick grow sew write draw plan want'.split())

class _主詞片(object):

    def __init__(s, subj, verb, tail):
        s.g = (None, subj, verb, tail)

    def group(s, i):
        return s.g[i]

def _退(報, 因, lw):
    if lw in ('a', 'an', 'that', 'this', 'these', 'those'):
        報.append(f'主詞片語：{因}，限定詞 {lw} 開頭的主詞不讀（錯寫被擋）')
        return False
    報.append(f'主詞片語：{因}，改用舊規則')
    return None

def _主詞片語(rest, 全句, 報):
    import sys
    if '--不要主詞片語' in sys.argv:
        return None
    r = rest.strip()
    ws = r.split()
    if len(ws) < 2:
        return None
    lw = ws[0].lower()
    單字主 = lw in ('you', 'he', 'she', 'they', 'we', 'i', 'it') or (re.match('[A-Z]', ws[0]) and lw not in ('the', 'a', 'an', 'that', 'this', 'these', 'those'))
    if 單字主:
        return None
    有限定 = re.fullmatch(_限定詞, lw) is not None
    if not 有限定 and len(ws) < 3:
        return None
    頭 = ws[1:6] if 有限定 else ws[:5]
    for k, x in enumerate(頭):
        if re.fullmatch(_關代, x.lower()) and k >= 1 - (0 if 有限定 else 0):
            報.append(f"主詞有關係子句（{' '.join(ws[:k + 2 if 有限定 else k + 1])} …）：人物限定和主句動作還沒拆開，不讀（錯寫被擋）")
            return False
    if 有限定 and lw in ('the', 'my', 'his', 'her', 'their', 'our') and (len(ws) >= 3) and (ws[2].lower() in _常動):
        return None
    global _nlp
    try:
        if _nlp is None:
            import spacy
            _nlp = spacy.load('en_core_web_sm')
        d = _nlp(全句)
    except Exception as e:
        return _退(報, f'spaCy 載不起來（{type(e).__name__}）', lw)
    root = [t for t in d if t.dep_ == 'ROOT']
    if not root or root[0].pos_ not in ('VERB', 'AUX'):
        return _退(報, '找不到主句動詞', lw)
    sb = [t for t in root[0].children if t.dep_ in ('nsubj', 'nsubjpass')]
    if len(sb) != 1:
        return _退(報, '主詞不是剛好一個', lw)
    span = list(sb[0].subtree)
    if any((t.dep_ in ('relcl', 'acl') for t in span)):
        報.append('主詞有關係子句／分詞修飾：不讀（錯寫被擋）')
        return False
    片 = ' '.join((t.text for t in span))
    if not r.lower().startswith(片.lower() + ' '):
        return _退(報, f'spaCy 主詞「{片}」和問句字序對不上', lw)
    後 = r[len(片):].strip().split(None, 1)
    if not 後 or 後[0].lower() != root[0].text.lower():
        return _退(報, '主詞後面不是主句動詞', lw)
    報.append(f'主詞片語：{片}（完整名詞片語，限定詞去掉；動詞 {後[0]}）')
    主 = re.sub(f'^{_限定詞}\\s+', '', 片.lower())
    return _主詞片(主, 後[0], 後[1] if len(後) > 1 else '')

def _wh(t, 報):
    s = _詞組(t)
    low = s.lower()
    if re.fullmatch(_STATE, low):
        return ['ask(state, you)']
    m = re.fullmatch("how (?:is|are|was|were) ([a-z' ]+?)(?: doing| today| feeling)?", low)
    if m:
        who = _主(m.group(1))
        return [f'ask(state, {who})']
    m = re.match('^how (many|much)(?:\\s+(.+?))?\\s+(does|do|did|will|would|can|could|should|has|have|had)\\s+(.+)$', s, re.I)
    if m:
        np_, aux, rest = (m.group(2), m.group(3).lower(), m.group(4))
        mm = _主詞片語(rest, s, 報)
        if mm is False:
            return None
        if mm is None:
            mm = re.match("^(you|he|she|they|we|i|it|[A-Z][\\w']*(?: and [A-Z][\\w']*)?|(?:the|my|his|her|their|our) [a-z]+|[a-z]+)\\s+(\\w+)(?:\\s+(.*))?$", rest)
        if mm:
            subj, verb, tail = (_主(mm.group(1)), _動原(mm.group(2)), (mm.group(3) or '').strip())
            noun = _名(np_) if np_ else 'money' if m.group(1).lower() == 'much' else '?'
            args = [subj, noun]
            if verb != 'have':
                args.append(verb)
            if tail:
                args.append(_名(tail) if len(tail.split()) <= 4 else tail.lower())
            if noun == '?':
                報.append('how many 沒有名詞（指前文的東西），要靠前文補')
            return [f"ask(count, {', '.join(args)})"]
    m = re.match('^how (many|much)\\s+(.+?)\\s+(is|are|was|were)\\s+(there|left|remaining)\\b\\s*(.*)$', s, re.I)
    if m:
        args = ['there', _名(m.group(2))] + ([m.group(5).lower()] if m.group(5).strip() else [])
        return [f"ask(count, {', '.join(args)})"]
    m = re.match('^how (many|much)\\s+(.+?)\\s+(?:in total|altogether|in all)$', s, re.I)
    if m:
        return [f'ask(count, total, {_名(m.group(2))})']
    m = re.match('^how (long|far|old|tall|big|fast|often)\\s+(?:is|are|was|were|does|do|did|will|would)\\s+(.+)$', s, re.I)
    if m:
        return [f'ask({m.group(1).lower()}, {_主(m.group(2))})']
    m = re.match("^what(?:'s| is| are| was| were)\\s+(.+)$", s, re.I)
    if m:
        body = m.group(1).strip()
        mm = re.match("^([A-Za-z]+)'s\\s+([a-z ]+)$", body)
        if mm:
            return [f'ask({_名(mm.group(2))}, {mm.group(1).lower()})']
        mm = re.match(f'^(your|my|his|her|their|our|its)\\s+([a-z ]+)$', body, re.I)
        if mm:
            return [f'ask({_名(mm.group(2))}, {_OWN[mm.group(1).lower()]})']
        mm = re.match('^the\\s+([a-z ]+?)\\s+of\\s+(.+)$', body, re.I)
        if mm:
            return [f'ask({_名(mm.group(1))}, {_主(mm.group(2))})']
        mm = re.match('^the\\s+([a-z ]+)$', body, re.I)
        if mm:
            return [f'ask({_名(mm.group(1))}, it)']
        return [f'ask(identity, {_主(body)})']
    m = re.match('^what\\s+(time|day|date|year|month)\\s+(?:is it|is today|was it)\\b.*$', s, re.I)
    if m:
        return [f'ask({m.group(1).lower()}, it)']
    m = re.match('^where\\s+(?:is|are|was|were)\\s+(.+)$', s, re.I)
    if m:
        return [f'ask(place, {_主(m.group(1))})']
    m = re.match('^where\\s+(?:does|do|did|will|can)\\s+(\\S+(?: \\S+)?)\\s+(\\w+)\\b(.*)$', s, re.I)
    if m:
        return [f'ask(place, {_主(m.group(1))}, {_動原(m.group(2))})']
    m = re.match('^who\\s+(?:is|are|was|were)\\s+(.+)$', s, re.I)
    if m:
        return [f'ask(identity, {_主(m.group(1))})']
    m = re.match('^who\\s+(\\w+)\\s+(.+)$', s, re.I)
    if m and m.group(1).lower() not in {'is', 'are', 'was', 'were'}:
        return [f'ask(who, {_名(m.group(2))}, {_動原(m.group(1))})']
    m = re.match('^when\\s+(?:is|are|was|were)\\s+(.+)$', s, re.I)
    if m:
        return [f'ask(time, {_主(m.group(1))})']
    m = re.match('^when\\s+(?:does|do|did|will)\\s+(\\S+(?: \\S+)?)\\s+(\\w+)\\b(.*)$', s, re.I)
    if m:
        return [f'ask(time, {_主(m.group(1))}, {_動原(m.group(2))})']
    m = re.match('^why\\s+(.+)$', s, re.I)
    if m:
        return [f'ask(reason, {m.group(1).lower()})']
    m = re.match('^(?:do|does|did)\\s+(\\S+(?: \\S+)?)\\s+(like|love|enjoy|want|need)\\s+(.+)$', s, re.I)
    if m:
        p = {'like': 'like', 'love': 'like', 'enjoy': 'like', 'want': 'want', 'need': 'need'}[m.group(2).lower()]
        return [f'ask({p}, {_主(m.group(1))}, {_數名(m.group(3))})']
    return None
_LIKE = {'like': 'like', 'likes': 'like', 'love': 'like', 'loves': 'like', 'enjoy': 'like', 'enjoys': 'like', 'prefer': 'like', 'prefers': 'like', 'hate': 'dislike', 'hates': 'dislike', 'dislike': 'dislike', 'dislikes': 'dislike', 'adore': 'like', 'adores': 'like', 'want': 'want', 'wants': 'want', 'wish': 'want', 'wishes': 'want', 'need': 'need', 'needs': 'need'}
_SUBJ = '(?:I|You|He|She|We|They|It|[A-Z][a-z]+(?: and [A-Z][a-z]+)?|(?:My|Your|His|Her|Their|Our|The|A|An) [a-z]+(?: [a-z]+)?)'

def _喜好(t, 報, 允許數字=False):
    s = _詞組(t)
    m = re.match(f"^({_SUBJ})\\s+(?:(would)\\s+)?((?:(?:do|does|did)(?: not|n't)|don't|doesn't|didn't|never|really|also|always|still)\\s+)?((?:really|also|always|still)\\s+)?(like|likes|love|loves|enjoy|enjoys|prefer|prefers|hate|hates|dislike|dislikes|adore|adores|want|wants|wish|wishes|need|needs)\\s+(.+)$", s, re.I)
    if not m:
        return None
    subj, would, neg, _adv, verb, obj = m.groups()
    obj = obj.strip()
    if not 允許數字 and (re.search('\\d', obj) or re.search(f'\\b{NUM}\\b', obj, re.I)) and (not re.fullmatch(f'(?:{NUM})\\s+.+', obj, re.I)):
        return None
    pred = _LIKE[verb.lower()]
    if would and pred == 'like':
        pred = 'want'
    if neg and re.search("never|n't|not", neg, re.I) is None:
        neg = None
    if re.match('^to\\s+', obj, re.I):
        o = re.sub('^to\\s+', '', obj, flags=re.I).strip().lower()
        if not 允許數字 and re.search(f'\\d|\\b{NUM}\\b', o, re.I):
            return None
    else:
        o = _數名(obj) if re.match(f'^(?:{NUM})\\b', obj, re.I) else _名(obj)
    行 = f'{pred}({_主(subj)}, {o})'
    return [f'not({行})' if neg else 行]

def _短語(t, 報):
    s = _詞組(t).lower().strip(' .,!?;:')
    if re.match('^(?:thanks|thank you|many thanks)\\s+for\\s+\\S+', s):
        return ['act(thank)']
    m = re.match('^(.*?)(?:,\\s*|\\s+)([a-z]+)$', s)
    for kind, pat in (('greet', _GREET), ('thank', _THANK), ('bye', _BYE)):
        if re.fullmatch(pat, s):
            return [f'act({kind})']
        if m and re.fullmatch(pat, m.group(1).strip(', ')) and (m.group(2) not in ('you', 'there', 'all', 'later', 'soon', 'morning', 'afternoon', 'evening')):
            return [f'act({kind}, {m.group(2)})']
        m2 = re.fullmatch(f'({pat})(?:\\s*(?:,|and)\\s*|\\s+)(?:everyone|everybody|all|friends|folks)', s)
        if m2:
            return [f'act({kind})']
    if ',' in s:
        outs = []
        for seg in (x.strip() for x in s.split(',')):
            for kind, pat in (('greet', _GREET), ('thank', _THANK), ('bye', _BYE)):
                if re.fullmatch(pat, seg):
                    outs.append(f'act({kind})')
                    break
            else:
                if re.fullmatch(_STATE, seg):
                    outs.append('ask(state, you)')
                else:
                    outs = None
                    break
        if outs:
            return outs
    return None

def _中文(t, 報):
    s = re.sub('[\\s，。！？!?,.、~～…]+', '', t)
    out = []
    while s:
        for pat, lines in _ZH:
            m = re.match(pat + _ZH_TAIL, s)
            if m:
                out += list(lines)
                s = s[m.end():]
                break
        else:
            return None
    return list(dict.fromkeys(out)) or None

def _片段(t, 報):
    s = _詞組(t).strip(' .,;!?')
    m = re.fullmatch(f'({NUM})\\s+((?:[a-z]+\\s+){{0,2}}[a-z]+)', s, re.I)
    if m and (not re.search('\\b(?:is|are|was|were|has|have|had|does|do|did|will|would|can|could)\\b', s, re.I)):
        return [f'qty({_名(m.group(2))}, {_n(m.group(1))})']
    return None

def 讀(句, 報=None):
    報 = [] if 報 is None else 報
    t = 句.strip()
    if not t:
        return None
    if CJK.search(t):
        zh = [m.group(0) for m in re.finditer('[㐀-鿿豈-\ufaff][㐀-鿿豈-\ufaff，。！？、…~～\\s]*', t)]
        en = re.sub('[㐀-鿿豈-\ufaff，。！？、…~～]+', ' ', t).strip()
        行, 壞 = ([], [])
        for z in zh:
            r = _中文(z, 報)
            if r:
                行 += r
            else:
                壞.append(z.strip())
        if en and re.search('[A-Za-z0-9]', en):
            sub = 讀_英(en, 報)
            if sub:
                行 += sub
            else:
                壞.append(en)
        if 壞:
            報.append(f"含中文／非英文片段讀不出：{'｜'.join(壞)}（詞表只收問候、感謝、道別、問狀態）")
            return None
        return (list(dict.fromkeys(行)), 報)
    r = 讀_英(t, 報)
    return (r, 報) if r else None

def 讀_英(t, 報):
    s = t.strip()
    core = s.rstrip('.!?;:').strip()
    if not core:
        return None
    for fn in (_短語,):
        r = fn(core, 報)
        if r:
            return r
    問 = s.endswith('?') or re.match('^(?:how|what|where|who|when|why|which|whose|do|does|did|is|are|am|was|were|can|could|will|would|should)\\b', core, re.I)
    if 問:
        r = _wh(core, 報)
        if r:
            return r
        if re.match('^(?:can|could|would|will)\\s+you\\b', core, re.I):
            r = _請求(core, 報)
            if r:
                return r
    r = _請求(core, 報)
    if r and (not 問):
        return r
    r = _喜好(core, 報)
    if r:
        return r
    r = _片段(core, 報)
    if r:
        return r
    if 問 and r is None:
        r = _請求(core, 報)
        if r:
            return r
    return None

def 粗讀(句, 報=None):
    報 = [] if 報 is None else 報
    r = _喜好(re.sub('[.!?]+$', '', 句.strip()), 報, 允許數字=True)
    if r:
        報.append('粗讀：想要／喜歡的內容含數字，事件子句沒有展開')
        return (r, 報)
    return None
