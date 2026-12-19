# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
import 規則語言
from 共用前處理 import 基數
import 題文正規
from 引擎請求開關 import 取, 有旗
from 英文讀解_六三 import _寫時, _時刻, _時刻式
HERE = Path(__file__).resolve().parent
_轉換表 = HERE.parent / '轉換庫' / '轉換表.json'
_換快 = {}

def _換算():
    if not _換快:
        import 單位換算
        d = json.loads(_轉換表.read_text(encoding='utf-8'))
        秒 = d['單位']['時間']
        for w, 中 in d['單位英文'].items():
            if 中 in 秒:
                倍 = 單位換算.倍(w.lower(), 'minute')
                _換快[w.lower()] = Fraction(倍) if 倍 is not None else Fraction(秒[中], 秒['分'])
    return _換快

def 量開():
    return 取('量概念_時長', '1') != '0'

def _單位式():
    return '(?:' + '|'.join(sorted(map(re.escape, _換算()), key=len, reverse=True)) + ')'
_分鐘每日 = None

def _每日():
    global _分鐘每日
    if _分鐘每日 is None:
        _分鐘每日 = int(_換算()['day'])
    return _分鐘每日

def _編(n):
    return 規則語言.編譯(n)
_詞 = "[a-z][a-z'’-]*"
_主 = f'{_詞}(?: {_詞}){{0,4}}'
_主短 = f'{_詞}(?: {_詞}){{0,4}}?'
_下日 = '(?: (?:the )?next (?:day|morning)| overnight)'
_鐘式 = "(?:\\d{1,2}(?::\\d{2})?(?:\\s*[ap]m)?|\\d{1,2} o'clock|(?:12 )?(?:noon|midnight))"
_地 = '(?: (?:at|in|on|near|by|from|to) (?:the |a |an |its |his |her |their )?[a-z]+(?: [a-z]+)?)'
_活動不明 = re.compile("\\b(?:and|or|when|while|if|but|not|no|none|never|always|usually|every|each|before|after|next|then|same|another|either|neither|may|might|could|would|should|must|will|can|possibly|probably|maybe|[a-z]+n['’]t)\\b", re.I)
_報時點 = re.compile('(?<=\\d)(\\s*)([ap])\\.\\s*m\\.(?=\\s+[a-z]|$|[.,?])', re.I)
_代 = {'it', 'he', 'she', 'they'}
_十 = '|'.join((w for w, v in 基數.items() if v >= 20))
_個 = '|'.join((w for w, v in 基數.items() if 1 <= v <= 9))
_基數 = '|'.join(基數)
_數詞 = f'(?:[0-9]{{1,6}}(?:\\.[0-9]{{1,6}})?|(?:{_十})[- ](?:{_個})|(?:{_基數}))'
_式快 = {}

def _式():
    鍵 = tuple((_編(n) for n in ('時刻·出發', '時刻·抵達', '時長·全', '時長·追加', '時長·全程', '時長·整段', '時長·合計', '時序·全', '量·時長')))
    if _式快.get('鍵') == 鍵:
        return _式快
    起, 止, 長, 追, 程, 整, 合, 序, 併 = 鍵
    單 = _單位式()
    件 = f'(?:(?:{_數詞}|an?)(?: and a half)? {單}(?: and a half)?|half an? {單})'
    _式快.clear()
    _式快.update(鍵=鍵, 起=起, 止=止, 長=長, 序=序, 程=程, 整=整, 合=合, 件=re.compile(f'(?P<n>{_數詞}|an?|half)(?P<半1> and a half)? (?:an? )?(?P<u>{單})(?P<半2> and a half)?', re.I), 時長=re.compile(f'{件}(?:(?:,? {併} |, | ){件})*', re.I), 錨=re.compile(f'(?:(?P<主>{_主}) )?(?P<動>{起}|{止})(?P<受>(?: (?!at\\b)[a-z]+){{0,4}}) at (?P<鐘>{_鐘式})(?P<跨日>{_下日})?', re.I), 段=re.compile(f'(?:(?P<主>{_主}) )?(?P<動>{長}|(?:is|was) open){_地}?(?: for)?(?: {追})? (?P<長>.+?)(?: more)?{_地}?', re.I), 形長=re.compile(f'(?:(?P<主>{_主}) )?(?:is|was) (?P<長>.+) long', re.I), 句段=re.compile(f'(?P<主>{_主}) (?:{長}|{起}|(?:is|was) open) from (?P<起>.+?) (?:to|until) (?P<止>.+?)(?P<跨日>{_下日})?', re.I), 接=re.compile(f'(?:,(?: and)?(?: {序})? | and (?:{序} )?)(?=(?:{_主} )?(?:{序} )?(?:{起}|{止}|{長}|is|was)\\b)', re.I), 剝序=re.compile(f'(?:(?<=^)|(?<= )){序},? ', re.I), 問鐘=re.compile(f'(?:at what time|what time|when) (?:did|does|will|would) (?P<主>{_主}) (?P<動>{起}|{止})(?P<尾>(?: (?:at|in|to) (?:the |its |his |her |their )?[a-z]+(?: [a-z]+){{0,2}}| (?:home|back|there))?)', re.I), 問數=re.compile(f'how many (?P<單>{單})(?: (?:long|{合}))? (?:(?:did|does|will|would) (?P<主>{_主短}) (?:(?P<動>{長}|stay open)|spend (?P<ing>{_詞}))|(?P<無主>passed|elapsed|went by))', re.I), 問長=re.compile(f'how long (?:did|does|will|would) (?P<主>{_主短}) (?:(?P<動>{長}|stay open)|spend (?P<ing>{_詞}))(?:,? in (?P<單>{單}))?', re.I), 問形=re.compile(f'how many (?P<單>{單}) long (?:is|was|will be) (?P<主>{_主})', re.I), 直問=(re.compile(f'from (?P<起>.+?) (?:to|until) (?P<止>.+?)(?P<跨日>{_下日})?,\\s*how many minutes(?: (?:passed|elapsed|went by|are there))?', re.I), re.compile(f'how many minutes (?:are there|passed|elapsed|went by) from (?P<起>.+?) (?:to|until) (?P<止>.+?)(?P<跨日>{_下日})?', re.I)), 分題=re.compile('(?P<身>.+?)[.,]\\s+(?P<問>(?:at what time|what time|when|how many|how long)\\b.+)', re.I))
    return _式快

def _類(動):
    if re.fullmatch('(?:is|was) open|stay open', 動, re.I):
        return '整段'
    for n, 類 in (('時長·停留', '停留'), ('時長·行進', '行進'), ('時長·持續', '整段')):
        if re.fullmatch(_編(n), 動, re.I):
            return 類
    return None

def 開():
    return 取('英文讀解_時刻', '1') == '1' and (not 有旗('--不要讀解_時刻'))

def 帳開():
    return 取('時間帳', '1') != '0'

def 適用(q):
    if not re.search('\\b(?:what time|when|how many (?:minutes|hours)|how long)\\b', q, re.I):
        return False
    if _時刻式.search(q):
        return True
    return 帳開() and bool(re.search('\\b(?:minutes?|hours?)\\b', q, re.I))

def _活動(s, 前):
    if s is None or s.lower() in _代:
        return 前
    s = s.lower().replace('’', "'")
    if _活動不明.search(s) or re.search('\\b(?:he|she|they|we|you|i)\\b', s):
        return None
    return re.sub('^(?:the|a|an) ', '', s)

def _同名(問名, 活動):
    return bool(問名) and (問名 == 活動 or 活動.endswith(' ' + 問名))

def _是全程(名):
    if not 名:
        return False
    X = _式()
    名 = re.sub(f"^(?:{X['整']}) ", '', 名, flags=re.I)
    return bool(re.fullmatch(X['程'], 名, re.I))

def _鐘值(s):
    if re.fullmatch('12 (?:noon|midnight)', s, re.I):
        s = s.split()[-1]
    m = _時刻式.fullmatch(s)
    if m is None:
        return None
    小時, 當分 = (int(m.group('h') or m.group('h2') or 0), int(m.group('m') or 0))
    午別 = m.group('ap') or m.group('ap2')
    if 當分 > 59 or (午別 and (not 1 <= 小時 <= 12)) or (not 午別 and 小時 > 23):
        return None
    if m.group('h2') is not None and (not 午別):
        return None
    時點, _ = _時刻(m)
    規格 = '十二' if 午別 or m.group('nm') else '二四' if 小時 == 0 or 小時 > 12 else '裸'
    return (時點, 規格)

def _量值(s):
    s = s.lower()
    if s in ('a', 'an'):
        return Fraction(1)
    if s == 'half':
        return Fraction(1, 2)
    if s[0].isdigit():
        return Fraction(s)
    return Fraction(sum((基數[w] for w in re.split('[- ]', s))))

def _長值(s):
    X = _式()
    if not X['時長'].fullmatch(s):
        return None
    換, 總, 單 = (_換算(), Fraction(0), set())
    for m in X['件'].finditer(s):
        if (m['n'].lower() == 'half') != bool(re.match('half an? ', m[0], re.I)) or (m['半1'] and m['半2']):
            return None
        v = _量值(m['n']) + (Fraction(1, 2) if m['半1'] or m['半2'] else 0)
        u = m['u'].lower()
        總 += v * 換[u]
        單.add(u.rstrip('s'))
    if 總 <= 0 or 總.denominator != 1:
        return None
    return (int(總), 單)

def _拆句(s):

    def 換(m):
        後 = s[m.end():]
        句尾 = not 後 or bool(re.match('\\s+[A-Z]', 後))
        return f'{m[1]}{m[2].lower()}m' + ('.' if 句尾 else '')
    return 題文正規.切句(_報時點.sub(換, s), '縮寫合併')

def _剝序(部):
    if 規則語言.例外('時序·全', 部):
        return 部
    return _式()['剝序'].sub('', 部)

def 讀帳(身):
    X = _式()
    帳 = {'段': []}
    活動 = None
    for 句 in _拆句(身):
        for 部 in X['接'].split(句.removesuffix('.')):
            部 = _剝序(部.strip())
            m = X['句段'].fullmatch(部)
            if m:
                名 = _活動(m['主'], None)
                起, 止 = (_鐘值(m['起']), _鐘值(m['止']))
                if 帳.keys() != {'段'} or 帳['段'] or (not 名) or (起 is None) or (止 is None):
                    return None
                活動 = 名
                帳.update(起=起, 止=止, 跨日=m['跨日'], 未知段=True)
                continue
            m = X['錨'].fullmatch(部)
            if m:
                if re.search('\\d', m['受']):
                    return None
                種 = '起' if re.fullmatch(X['起'], m['動'], re.I) else '止'
                值 = _鐘值(m['鐘'])
                if m['跨日']:
                    if 種 != '止':
                        return None
                    帳['跨日'] = m['跨日']
                段 = None
            else:
                m = X['段'].fullmatch(部) or X['形長'].fullmatch(部)
                if not m:
                    return None
                長 = _長值(m['長'])
                if 長 is None:
                    return None
                種, 值 = ('段', 長)
                段 = (_類(m['動']) if '動' in m.re.groupindex else '整段', 長[0], 長[1])
            名 = _活動(m['主'], 活動)
            if 名 is None or (活動 is not None and 名 != 活動) or 值 is None or (種 != '段' and 種 in 帳):
                return None
            活動 = 名
            if 段:
                if not 帳開() and 帳['段']:
                    return None
                帳['段'].append(段)
            else:
                帳[種] = 值
    if not 活動:
        return None
    if 帳.get('未知段') and 帳['段']:
        return None
    return (活動, 帳)

def _顯示(t, 規格):
    if 規格 == '十二':
        return _寫時(t, 'a')
    h, m = divmod(t % _每日(), 60)
    return f'{h:02d}:{m:02d}'

def _時差(起, 止, 跨日):
    if 起 is None or 止 is None:
        return None
    a, a規格 = 起
    b, b規格 = 止
    if {a規格, b規格} == {'裸', '十二'}:
        return None
    raw = b - a
    if 跨日 and ('morning' in 跨日.lower() and b >= 720 or ('overnight' in 跨日.lower() and raw >= 0)):
        return None
    if 跨日 or (raw < 0 and a >= 720 > b and (a規格 != '裸' or b規格 != '裸')):
        raw += _每日()
    if raw <= 0:
        return None
    return (a, a規格, b, b規格, raw)

def _報長(值, 過程, 單='minute'):
    v = Fraction(值) / _換算()[單]
    v = int(v) if v.denominator == 1 else v
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 過程 + [f'答：{v}']}

def _段說(帳):
    return ' ＋ '.join((f'{c}{v}' for c, v, _ in 帳['段'])) or '—'

def 時刻值(s):
    if not isinstance(s, str):
        return None
    t = re.sub('\\s+', ' ', s.strip())
    t = re.sub('(?<=\\d)\\s*([ap])\\.?\\s*m\\.?$', lambda m: f' {m[1].lower()}m', t, flags=re.I)
    return _鐘值(t.rstrip('.'))

def 時刻判(答, 標):
    a = 時刻值(答)
    if a is None:
        return None
    b = 時刻值(str(標)) if 標 is not None else None
    if b is None:
        return '錯'
    if '裸' in (a[1], b[1]):
        return '對' if a[0] % 720 == b[0] % 720 else '錯'
    return '對' if a[0] % _每日() == b[0] % _每日() else '錯'

def 報時(種, 鐘, 長, 活動, 段說=None):
    t, 規格 = 鐘
    if 規格 == '裸':
        return None
    差 = 長 if 種 == '止' else -長
    跨日, 結果 = divmod(t + 差, _每日())
    時刻 = _顯示(結果, 規格)
    位 = '結束' if 種 == '止' else '開始'
    日 = f'（相對已知時點第 {跨日:+d} 日）' if 跨日 else ''
    return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '通報答': 時刻, '時刻': 時刻, '時刻分鐘': 結果, '時刻跨日': 跨日, '拒因': f'答案是時刻「{時刻}」，由文字通報。', '過程': ([f'時間帳：段 {段說}＝{長} 分鐘'] if 段說 else []) + [f"讀英文時刻：{活動} 的{位}時點＝{_顯示(t, 規格)} {('＋' if 差 > 0 else '−')} {長} 分鐘＝{時刻}{日}", f'短句：【通報答】{時刻}']}

def 解帳(活動, 帳, 所求):
    段們 = 帳['段']
    總 = sum((v for _, v, _ in 段們))
    兩錨 = '起' in 帳 and '止' in 帳
    差 = _時差(帳.get('起'), 帳.get('止'), 帳.get('跨日')) if 兩錨 else None
    if 兩錨 and 段們:
        if 差 is None or 差[-1] != 總:
            return None
    if 所求[0] == '鐘':
        要 = 所求[1]
        已知 = '止' if 要 == '起' else '起'
        if 要 in 帳 or 已知 not in 帳 or (not 段們):
            return None
        return 報時(要, 帳[已知], 總, 活動, _段說(帳) if len(段們) > 1 else None)
    _, 類, 單 = 所求
    if 類 in (None, '整段'):
        if 段們:
            用, 值, 說 = (段們, 總, f'時間帳：段 {_段說(帳)}＝{總} 分鐘')
        elif 差 is not None:
            a, a規格, b, b規格, raw = 差
            return _報長(raw, [f'讀英文時刻：時點 {_顯示(a, a規格)} → {_顯示(b, b規格)}', f'時長：{b} − {a}' + (' ＋ 1440（跨日）' if raw != b - a else '') + f'＝{raw} 分鐘'], 單 or 'minute')
        else:
            return None
    else:
        用 = [s for s in 段們 if s[0] == 類]
        if not 用 or any((s[0] == '整段' for s in 段們)):
            return None
        值 = sum((v for _, v, _ in 用))
        說 = f'時間帳：{類}段 ' + ' ＋ '.join((str(v) for _, v, _ in 用)) + f'＝{值} 分鐘（全部段 {_段說(帳)}）'
    if 單 is None:
        單們 = set().union(*(s[2] for s in 用))
        if len(單們) != 1:
            return None
        單 = next(iter(單們))
    return _報長(值, [說], 單)

def 解(q):
    if not 開() or not 適用(q):
        return None
    X = _式()
    q = re.sub('\\s+', ' ', q.strip())
    if not q.endswith('?') or '?' in q[:-1]:
        return None
    q = q[:-1]
    for 式 in X['直問']:
        m = 式.fullmatch(q)
        if m:
            差 = _時差(_鐘值(m['起']), _鐘值(m['止']), m['跨日'])
            return 解帳('—', {'起': _鐘值(m['起']), '止': _鐘值(m['止']), '跨日': m['跨日'], '段': []}, ('長', None, 'minute')) if 差 else None
    m = X['分題'].fullmatch(q)
    if not m:
        return None
    身 = m['身']
    if 量開() and (not 規則語言.例外('句構·問句條件', 身)):
        身 = re.sub(f"^{規則語言.編譯('句構·問句條件', 不分大小寫=True)},? ", '', 身)
    資 = 讀帳(身)
    if 資 is None:
        return None
    活動, 帳 = 資
    問 = re.sub(f",? (?:{X['合']})$", '', m['問'], flags=re.I)
    所 = X['問鐘'].fullmatch(問)
    if 所:
        if 規則語言.例外('時刻·抵達', 所['尾'] or ''):
            return None
        if not _同名(_活動(所['主'], 活動), 活動):
            return None
        return 解帳(活動, 帳, ('鐘', '起' if re.fullmatch(X['起'], 所['動'], re.I) else '止'))
    if 取('英文讀解_十二時刻', '1') == '0' and (re.search('\\b(?:left|leaves|departs?|departed|set off|sets off|arrives?|arrived|got (?:home|back|there))\\b', m['身'], re.I) or X['問形'].fullmatch(問)):
        return None
    所 = X['問數'].fullmatch(問) or X['問長'].fullmatch(問) or X['問形'].fullmatch(問)
    if not 所:
        return None
    單 = (所['單'] or '').lower().rstrip('s') or None
    if 單 is None and (not 帳開()):
        return None
    if 單 not in (None, 'minute') and (not 帳開()):
        return None
    if 所.re is X['問數'] and 所['無主']:
        if 帳['段']:
            return None
        return 解帳(活動, 帳, ('長', None, 單))
    主 = 所['主']
    if 量開() and 主 and (mp := re.fullmatch(f"(?:{_編('量·時長·所屬詞')}) (.+)", 主, re.I)) and _是全程(mp[1].lower()):
        主 = mp[1]
    問名 = _活動(主, 活動)
    if _是全程(問名) and (帳['段'] if 帳開() else {'起', '止'} <= set(帳)):
        問名 = 活動
    if not _同名(問名, 活動):
        return None
    動 = 所.groupdict().get('動') or ''
    if 所.groupdict().get('ing'):
        類 = _類(所['ing'])
        if 類 in (None, '整段'):
            return None
    else:
        類 = _類(動) if 動 else '整段'
    if 類 != '整段' and (not 帳開()):
        return None
    return 解帳(活動, 帳, ('長', 類, 單))
