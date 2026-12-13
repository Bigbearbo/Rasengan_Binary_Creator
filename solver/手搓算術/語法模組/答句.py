# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
_開關名 = '答句'
_不規則 = {'have': 'had', 'buy': 'bought', 'sell': 'sold', 'make': 'made', 'get': 'got', 'give': 'gave', 'take': 'took', 'spend': 'spent', 'eat': 'ate', 'pay': 'paid', 'keep': 'kept', 'find': 'found', 'bring': 'brought', 'send': 'sent', 'read': 'read', 'write': 'wrote', 'run': 'ran', 'win': 'won', 'lose': 'lost', 'pick': 'picked', 'put': 'put', 'cut': 'cut', 'sit': 'sat', 'drive': 'drove', 'ride': 'rode', 'do': 'did', 'go': 'went', 'come': 'came', 'see': 'saw', 'leave': 'left', 'build': 'built', 'hold': 'held', 'draw': 'drew', 'grow': 'grew', 'catch': 'caught', 'teach': 'taught', 'feed': 'fed', 'pay for': 'paid for', 'swim': 'swam', 'fly': 'flew', 'sing': 'sang'}
_規則動 = 'need use earn save collect donate raise save charge owe receive want like help plant water bake cook paint fill pack carry\n order rent borrow lend share walk travel work walk play watch visit clean wash sew knit tie fix stack arrange display print type\n score answer complete finish start use remain weigh cost contain add remove move pass wear own sell sort count repair hang wrap serve place\n load ship deliver assemble decorate label cover shelve distribute divide split give package bundle box store produce harvest grade\n solve draw mix pour check inspect test recycle sign invite book reserve register vote choose select cast\n last need take pick lay hide throw stick lend spread set fold cycle photograph gather tile record design create prepare measure cross\n climb mow trim stock thread string glue staple bind clip lift unload stamp stuff sow knit crochet weave mold shape trace copy scan\n post mail pin tag log list tally survey ask answer bring show hang sweep dust polish rinse peel chop slice dice grate stir toss\n cycle jog hike bike row paddle skate dance sing perform rehearse practice study learn memorize'.split()
_動表 = dict(_不規則)
for _v in _規則動:
    _動表.setdefault(_v, None)
_動表.update({'hang': 'hung', 'lay': 'laid', 'hide': 'hid', 'throw': 'threw', 'stick': 'stuck', 'spread': 'spread', 'set': 'set', 'choose': 'chose', 'cast': 'cast', 'lend': 'lent', 'label': 'labeled', 'sign': 'signed', 'split': 'split'})
_動表['cost'] = 'cost'
_動表['weigh'] = 'weighed'
_動表['remain'] = 'remained'
_代名 = {'he', 'she', 'it', 'they', 'we', 'you', 'i'}
_起首停 = set('The A An She He They It In On At Each Every There If After Before When While Then Later Now One Two Three Four Five Six Seven\n Eight Nine Ten Some Many How What Which Who If During For From With Of And But So Yesterday Today Tomorrow Last Next This That These Those\n Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September October November\n December Over Across Between Under Among Altogether Meanwhile Once Since Until Though Although Because Her His Their Its Our Suppose\n Imagine Please Let Over Within Without Around Along Against Upon Every Another Both Either Neither Few Several Most More'.split())
_助 = {'do', 'does', 'did', 'will', 'would', 'can', 'could', 'should'}
_限定 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'each', 'every', 'one', 'this', 'that', 'these', 'those', 'some', 'all', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'}
_不及物 = {'go', 'went', 'remain', 'remained', 'fit', 'fits', 'came', 'come', 'stay', 'stayed', 'last', 'lasted', 'end', 'ended', 'go', 'goes'}
_形容ed = {'unsold', 'unused', 'needed', 'red', 'tired', 'colored', 'striped', 'dried', 'mixed', 'spotted', 'wooden', 'painted', 'frozen', 'stuffed', 'sliced', 'canned', 'wrapped', 'printed', 'folded', 'carved', 'baked', 'boiled', 'fried', 'roasted', 'used', 'damaged', 'broken', 'filled', 'stamped', 'decorated', 'dyed', 'lined', 'checked', 'sealed', 'labeled', 'bound'}
_介開頭 = {'outside', 'near', 'beside', 'between', 'across', 'among', 'behind', 'above', 'below', 'along', 'around', 'inside', 'unsold', 'unused', 'in', 'on', 'at', 'inside', 'under', 'left', 'remaining', 'there', 'altogether', 'now', 'still', 'together', 'total', 'overall', 'after', 'before', 'by', 'over', 'during', 'from', 'each', 'every', 'per', 'if', 'when', 'for', 'of'}
_過去分詞 = {'sold', 'bought', 'eaten', 'used', 'made', 'given', 'taken', 'spent', 'paid', 'kept', 'found', 'brought', 'sent', 'read', 'written', 'won', 'lost', 'put', 'cut', 'built', 'held', 'drawn', 'grown', 'caught', 'fed', 'picked', 'baked', 'collected', 'donated', 'left'}
_重讀中 = []

def 開():
    if _重讀中:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取(_開關名)
    except Exception:
        v = os.environ.get(_開關名)
    return str(v) not in ('0', 'False', 'false')

def _數字(值):
    try:
        f = Fraction(str(值))
    except (ValueError, ZeroDivisionError):
        return (str(值), None)
    if f.denominator == 1:
        return (str(f.numerator), f)
    return (f'{float(f):.6g}', f)

def _錢字(值, 單位):
    s, f = _數字(值)
    if f is not None and f.denominator != 1:
        s = f'{float(f):.2f}'
    return f'${s}'

def _問句(題):
    try:
        from 共用前處理 import sentences
        句們 = sentences(題)
    except Exception:
        句們 = re.split('(?<=[.?!])\\s+', 題.strip())
    for s in reversed(句們):
        if '?' in s:
            return s.strip()
    return (句們[-1] if 句們 else 題).strip()

def _去問句(題):
    問 = _問句(題)
    i = 題.rfind(問)
    return 題[:i].strip() if i >= 0 else 題

def _單複動(動, 主詞, 時):
    if 動 not in _動表:
        return None
    if 時 == '過去':
        p = _動表[動]
        if p:
            return p
        if 動.endswith('e'):
            return 動 + 'd'
        if re.search('[^aeiou]y$', 動):
            return 動[:-1] + 'ied'
        if 動 in ('plan', 'stop', 'shop'):
            return 動 + 動[-1] + 'ed'
        return 動 + 'ed'
    原 = 主詞.split()
    s = 主詞.lower().split()
    尾 = s[-1] if s else ''
    複 = len(s) == 1 and 尾 in ('they', 'we', 'you', 'i') or ' and ' in ' ' + 主詞.lower() + ' ' or (len(s) > 1 and (not 原[-1][:1].isupper()) and (尾 in ('children', 'people', 'men', 'women', 'kids', 'students', 'friends') or (尾.endswith('s') and (not 尾.endswith(('ss', 'us', 'is'))))))
    if 複:
        return 動
    if 動 == 'have':
        return 'has'
    if 動 == 'do':
        return 'does'
    if 動 == 'go':
        return 'goes'
    if re.search('(?:s|x|z|ch|sh)$', 動):
        return 動 + 'es'
    if re.search('[^aeiou]y$', 動):
        return 動[:-1] + 'ies'
    return 動 + 's'

def _人名們(題):
    人 = set()
    for m in re.finditer('\\b([A-Z][a-z]+)\\b', 題):
        if m.group(1) not in _起首停 and (not re.match('[A-Z][a-z]+(?:s)?$', '')) and (len(m.group(1)) > 1):
            人.add(m.group(1))
    return 人

def _主詞字(主, 題):
    低 = 主.lower()
    if 低 in ('he', 'she'):
        人 = _人名們(題)
        if len(人) == 1:
            return next(iter(人))
        return 低.capitalize()
    if 低 in ('they', 'we', 'you'):
        return 低.capitalize()
    if 低 == 'i':
        return 'I'
    if 低 in ('it',):
        return 'It'
    return 主.strip()

def _首大(s):
    return s[:1].upper() + s[1:] if s else s

def _尾(rest):
    rest = rest.strip().rstrip('?').strip()
    return ' ' + rest if rest else ''

def _名詞單數化(np, f):
    if f is None or f != 1:
        return np
    try:
        from 答案單位 import _單
        ws = np.split()
        if ws[-1].lower() in ('money', 'people'):
            return np
        ws[-1] = _單(ws[-1])
        return ' '.join(ws)
    except Exception:
        return np

def _是錢(單位):
    return bool(單位) and (單位.startswith('dollars') or 單位.startswith('cents'))

def _量字(值, 單位):
    s, f = _數字(值)
    if not 單位:
        return s
    if 單位.startswith('dollars'):
        基, _, 每 = 單位.partition(' per ')
        return _錢字(值, 單位) + (' per ' + 每 if 每 else '')
    try:
        from 答案單位 import 合成
        return 合成(值, 單位) or s
    except Exception:
        return f'{s} {單位}'

def 產(題, 值, 單位):
    if 值 is None or not isinstance(題, str):
        return None
    問 = _問句(題).strip()
    問 = re.sub('^(?:and|so|then|now)[, ]+', '', 問, flags=re.I)
    q = 問.rstrip('?').strip()
    mm = re.search('\\b(?:how (?:many|much|old|long|tall|high|far|wide|deep|heavy)|what)\\b', q, re.I)
    if mm and mm.start() > 0:
        q = q[mm.start():]
    s, f = _數字(值)
    字們 = q.split()
    低 = [w.lower() for w in 字們]
    m = re.match('how many\\s+(.*)$', q, re.I)
    if m:
        字 = m.group(1).split()
        for i, w in enumerate(字):
            if w.lower() in _助 | {'are', 'is', 'were', 'was'}:
                break
            if i > 0 and (w.lower() in _不及物 or (w.lower().endswith('ed') and len(w) > 4 and (w.lower() not in _形容ed))):
                np0 = ' '.join(字[:i])
                np0 = _名詞單數化(np0, f)
                量0 = f'{s} {np0}' if not _是錢(單位) else _錢字(值, 單位)
                動 = w.lower()
                if f == 1 and 動 in ('go', 'remain', 'fit', 'come', 'stay', 'last'):
                    動 = _單複動(動, 'it', '現在')
                return {'答句': f"{_首大(量0)} {動}{_尾(' '.join(字[i + 1:]))}.", '主詞': np0, '型': '無助動'}
        else:
            return None
        np, 助, 後 = (' '.join(字[:i]), 字[i].lower(), 字[i + 1:])
        if not np:
            return None
        npw = np.split()
        總 = any((w.lower() in ('total', 'combined', 'overall') for w in npw))
        npw = [w for w in npw if w.lower() not in ('total', 'combined', 'overall')]
        np = ' '.join(npw)
        np = _名詞單數化(np, f)
        量 = f'{s} {np}' if not _是錢(單位) else _錢字(值, 單位)
        if 助 in ('are', 'is', 'were', 'was'):
            過 = 助 in ('were', 'was')
            後低 = [w.lower() for w in 後]
            有 = ('is' if f == 1 else 'are') if not 過 else 'was' if f == 1 else 'were'
            if 後低 and 後低[0] == 'there':
                return {'答句': f"There {有} {量}{_尾(' '.join(後[1:]))}.", '主詞': 'There', '型': 'there'}
            if not 後低 or 後低[0] in _介開頭:
                尾 = ' '.join(後)
                if 總 and (not re.search('\\b(?:total|altogether|in all)\\b', 尾.lower())):
                    尾 = (尾 + ' in total').strip()
                return {'答句': f'There {有} {量}{_尾(尾)}.', '主詞': 'There', '型': 'there'}
            if 後低[0] in _過去分詞 or (後低[0].endswith('ed') and len(後低[0]) > 3):
                be = ('is' if f == 1 else 'are') if not 過 else 'was' if f == 1 else 'were'
                尾 = ' '.join(後)
                if 總 and (not re.search('\\b(?:total|altogether|in all)\\b', 尾.lower())):
                    尾 += ' in total'
                return {'答句': f'{_首大(量)} {be} {尾}.', '主詞': np, '型': '被動'}
            return None
        時 = '過去' if 助 == 'did' else '現在'
        j = next((k for k, w in enumerate(後) if (w.lower() in _動表 or w.lower() == 'have') and (k == 0 or 後[k - 1].lower() not in _限定)), None)
        if j is None or j == 0 or j > 4:
            return None
        主 = ' '.join(後[:j])
        if 主.lower() in ('many', 'much', 'more', 'less') or (後[0].lower() in ('be', 'been', 'have', 'get') and j > 0 and (後[0].lower() != 後[j].lower())) or re.search('\\b(?:on|in|at|to|of|for|with|by|from|be|been|will|would|and then)\\b', 主.lower()):
            return None
        主字 = _主詞字(主, 題)
        原動 = 後[j].lower()
        余 = ' '.join(後[j + 1:])
        if 助 in ('will', 'would', 'can', 'could', 'should'):
            動語 = f'{助} {原動}'
        else:
            動語 = _單複動(原動, 主, 時)
            if 動語 is None:
                return None
        if re.search('\\b(?:and|or)\\b', 余) and 原動 not in ('have',) and re.search('\\b(?:and|or)\\s+[a-z]+\\s', 余 + ' '):
            return None
        if 總 and (not re.search('\\b(?:total|altogether|in all|combined)\\b', 余.lower())):
            余 = (余 + ' in total').strip()
        return {'答句': f'{_首大(主字)} {動語} {量}{_尾(余)}.', '主詞': 主字, '型': 'how many'}
    m = re.match('how much\\s+(.*)$', q, re.I)
    if m:
        字 = m.group(1).split()
        for i, w in enumerate(字):
            if w.lower() in _助 | {'is', 'was', 'are', 'were'}:
                break
        else:
            return None
        頭 = [w.lower() for w in 字[:i]]
        助 = 字[i].lower()
        後 = 字[i + 1:]
        錢 = _是錢(單位)
        增減 = ''
        if 頭 and 頭[-1] in ('more', 'less', 'extra'):
            增減 = ' ' + 頭[-1]
            頭 = 頭[:-1]
        if 頭 and 頭 not in (['money'], ['total'], ['total', 'money'], ['cash'], ['profit'], ['change'], ['revenue'], ['income']):
            return None
        if 助 in ('is', 'was', 'are', 'were'):
            if not 錢 or not 後:
                return None
            return {'答句': f"{_首大(' '.join(後))} {('was' if 助 == 'was' or 助 == 'were' else 'is')} {_量字(值, 單位)}{增減}.", '主詞': ' '.join(後), '型': 'how much is'}
        時 = '過去' if 助 == 'did' else '現在'
        j = next((k for k, w in enumerate(後) if (w.lower() in _動表 or w.lower() == 'have') and (k == 0 or 後[k - 1].lower() not in _限定)), None)
        if j is None or j == 0 or j > 4:
            return None
        主 = ' '.join(後[:j])
        主字 = _主詞字(主, 題)
        原動 = 後[j].lower()
        余 = ' '.join(後[j + 1:])
        if not 單位:
            return None
        if not 錢 and 頭:
            if len(頭) != 1 or 頭[0] in ('more', 'less', 'total'):
                return None
            余 = re.sub(',?\\s+in\\s+[a-z ]+$', '', 余)
            物 = f'{_量字(值, 單位)} of {頭[0]}'
            if 助 in ('will', 'would', 'can', 'could', 'should'):
                動語 = f'{助} {原動}'
            else:
                動語 = _單複動(原動, 主, 時)
                if 動語 is None:
                    return None
            return {'答句': f'{_首大(主字)} {動語} {物}{_尾(余)}.', '主詞': 主字, '型': 'how much NP'}
        if 助 in ('will', 'would', 'can', 'could', 'should'):
            動語 = f'{助} {原動}'
        else:
            動語 = _單複動(原動, 主, 時)
            if 動語 is None:
                return None
        基單位 = 單位
        if ' per ' in 單位 and re.search('\\b' + re.escape(單位.split(' per ', 1)[1].split()[-1]) + 's?\\b', (主字 + ' ' + 余).lower()):
            基單位 = 單位.split(' per ', 1)[0]
        物 = _量字(值, 基單位) + 增減
        if 原動 in ('cost', 'weigh'):
            return {'答句': f'{_首大(主字)} {動語} {物}{_尾(余)}.', '主詞': 主字, '型': 'how much'}
        return {'答句': f'{_首大(主字)} {動語} {物}{_尾(余)}.', '主詞': 主字, '型': 'how much'}
    m = re.match('how old (is|was|will|would)\\s+(.*)$', q, re.I)
    if m and 單位 and 單位.startswith('year'):
        助 = m.group(1).lower()
        if 助 in ('is', 'was'):
            主 = m.group(2).strip()
            if re.search('\\b(?:in|after|when|if|before|than)\\b', 主):
                return None
            return {'答句': f'{_首大(_主詞字(主, 題))} {助} {s} years old.', '主詞': 主, '型': 'how old'}
        return None
    m = re.match('what percent(?:age)? of (.*?)\\s+(is|are|was|were)\\s+(.*)$', q, re.I)
    if m and 單位 == 'percent':
        return {'答句': f'{s} percent of {m.group(1)} {m.group(2).lower()} {m.group(3)}.', '主詞': m.group(1), '型': 'percent'}
    m = re.match("what(?:'s| is| was| will be| would be)\\s+((?:the|his|her|their|its)\\s+.*)$", q, re.I)
    if m and 單位:
        名 = m.group(1).strip()
        if re.search('\\b(?:if|when|after|before|that|which|who|does|did|do|has|have|had)\\b', 名.lower()) or len(名.split()) > 12:
            return None
        be = 'was' if re.match('what was', q, re.I) else 'will be' if 'will be' in q.lower()[:20] else 'is'
        名 = re.sub('\\s+in\\s+[a-z ]+$', '', 名, flags=re.I) if re.search('\\s+in\\s+[a-z ]+$', 名, re.I) and 單位 else 名
        量 = _量字(值, 單位)
        頭 = 單位.split(' per ')[0].split()[-1].lower()
        if re.search('\\bnumber of\\b|\\bcount\\b', 名.lower()) and re.search('\\b' + re.escape(頭[:-1] if 頭.endswith('s') else 頭), 名.lower()):
            量 = _數字(值)[0]
        return {'答句': f'{_首大(名)} {be} {量}.', '主詞': 名, '型': 'what is'}
    m = re.match('how (tall|high|long|wide|deep|heavy|far|thick) (is|was|are|were)\\s+(.*?)(?:,?\\s+in\\s+[a-z ]+)?$', q, re.I)
    if m and 單位:
        形 = {'heavy': 'heavy', 'far': 'far'}.get(m.group(1).lower(), m.group(1).lower())
        return {'答句': f'{_首大(m.group(3))} {m.group(2).lower()} {_量字(值, 單位)} {形}.', '主詞': m.group(3), '型': 'how tall'}
    m = re.match('how long (?:does|did|will|would) it take\\s+(.*?)\\s+(to .*)$', q, re.I)
    if m and 單位:
        助 = 'took' if re.match('how long did', q, re.I) else 'takes'
        if re.match('how long will', q, re.I):
            助 = 'will take'
        return {'答句': f'It {助} {_主詞字(m.group(1), 題)} {_量字(值, 單位)} {m.group(2)}.', '主詞': m.group(1), '型': 'how long'}
    return None

def 自檢結構(題, 值, 單位, 答句):
    if not 答句:
        return None
    s, f = _數字(值)
    錢 = _是錢(單位)
    帶 = 答句.replace(',', '')
    nums = re.findall('\\d+(?:\\.\\d+)?', 帶)
    if f is not None:
        if not any((abs(Fraction(x) - f) < Fraction(1, 100) for x in nums)):
            return '不符'
    elif s not in 帶:
        return '不符'
    if 單位:
        基 = 單位.split(' per ')[0]
        try:
            from 答案單位 import 同, _單
        except Exception:
            return '符'
        if 錢:
            if '$' not in 答句 and 'dollar' not in 答句 and ('cent' not in 答句):
                return '不符'
        else:
            尾 = 基.split()[-1].lower()
            字們 = re.findall("[A-Za-z][A-Za-z\\-']*", 答句.lower())
            if not any((同(w, 尾) for w in 字們)) and (not any((同(w, 基) for w in 字們))):
                return '不符'
    return '符'

def 自檢重讀(題, 值, 答句, 解=None):
    if not 答句:
        return None
    try:
        if 解 is None:
            import 引擎
            解 = 引擎.解
        T = (_去問句(題) + ' ' + 答句 + ' ' + _問句(題)).strip()
        _重讀中.append(1)
        try:
            r2 = 解(T)
        finally:
            _重讀中.pop()
    except Exception:
        return '未驗'
    if r2.get('欄') != '主' or r2.get('答') is None:
        return '未驗'
    try:
        return '符' if Fraction(str(r2['答'])) == Fraction(str(值)) else '不符'
    except (ValueError, ZeroDivisionError):
        return '未驗'

def 加(題, r, 重讀=None):
    if r.get('答') is None or not 開():
        return r
    單位 = r.get('單位')
    基 = r.get('答顯示')
    try:
        g = 產(題, r['答'], 單位)
    except Exception:
        g = None
    if not g:
        r['答句'] = None
        return r
    r['答句'] = g['答句']
    檢 = 自檢結構(題, r['答'], 單位, g['答句'])
    if 檢 == '符':
        for 行 in r.get('步驟') or []:
            m = re.match('^所求：@?(\\S+) 的 ([a-z][a-z\\- ]*?)(?:（| 現在| 最後| 期末| ＝|＝|$)', str(行))
            if not m:
                continue
            人, 物 = (m.group(1).lower(), m.group(2).lower().split()[-1].rstrip('s'))
            句 = g['答句'].lower()
            名們 = {x.lower() for x in _人名們(題)}
            點名 = [x for x in 名們 if re.search('\\b' + re.escape(x) + '\\b', 句)]
            if 點名 and 人 in 名們 and (人 not in 點名):
                檢 = '不符'
                r['答句自檢說明'] = f'答句點名 {點名}，引擎所求主詞是 {人}'
            elif 物 and 物 not in 句 and (not (物 in ('dollar', 'cent', 'money', 'cash') and ('$' in 句 or 'cent' in 句))):
                檢 = '不符'
                r['答句自檢說明'] = f'答句沒有引擎所求物 {物}'
            break
    if 重讀 is None:
        重讀 = os.environ.get('答句自檢重讀') == '1'
    if 檢 == '符' and 重讀:
        r['答句重讀'] = 自檢重讀(題, r['答'], g['答句'])
    r['答句自檢'] = 檢
    句 = g['答句']
    if 基 and re.match('(?:There|It|They|He|She|We|The|A|An|Each|Every|All)\\b', 句):
        句 = 句[0].lower() + 句[1:]
    r['答顯示'] = f'{基}, {句}' if 基 else g['答句']
    return r
if __name__ == '__main__':
    例 = [('Tom had 12 apples. He gave 3 to Mary. How many apples does Tom have now?', 9, 'apples'), ('A crate holds 24 oranges. Noah adds 15 more. How many oranges are in the crate now?', 39, 'oranges'), ('Tom buys 3 crafts for 36 dollars. How much does each craft cost?', 12, 'dollars per craft'), ('Ann saved 5 dollars. How much money does she have left?', 20, 'dollars'), ('How many more pieces of candy does Ann have than Bob?', 5, 'pieces of candy'), ('Sam ran 3 miles in 30 minutes. How long will it take Sam to run 5 miles?', 50, 'minutes'), ('Tom is 5 years older than Ann who is 8. How old is Tom?', 13, 'years')]
    for 題, 值, 單 in 例:
        print(產(題, 值, 單))
