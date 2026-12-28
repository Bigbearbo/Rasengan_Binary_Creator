# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 詞形
import 拔問
import 題文正規
_數 = '\\d(?:[\\d,]*\\d)?(?:\\.\\d+)?'

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(16)
def _式(格: str) -> tuple:
    表 = _表()
    串 = lambda 們: '|'.join((re.escape(w) for w in sorted(們, key=len, reverse=True)))
    皮 = 串([*表['皮的字'], *表['加的錢']])
    名 = '[a-z]+(?: (?!(?:weigh|cost|come|alone|inside|itself|in|is|are)\\b)[a-z]+)?'
    換 = {'{命}': '(?i:' + '|'.join(拔問.命令詞()) + ')', '{容}': '(?P<容>[a-z]+)', '{容二}': '(?P<容二>[a-z]+)', '{裡}': f'(?P<裡>{名})', '{整名}': f'(?P<整名>{名})', '{裝著}': f"(?:{串(表['裝著'])})", '{裡面的}': f"(?P<裡面的>{串(表['裡面的字'])})", '{皮三}': f'(?P<皮三>{皮}|it)', '{皮}': f'(?P<皮>{皮})', '{量二}': f'(?P<量二>\\$ ?{_數}|{_數} [A-Za-z]+)', '{量}': f'(?P<量>\\$ ?{_數}|{_數} [A-Za-z]+)'}
    出 = []
    for s in 表[格]:
        for k, v in 換.items():
            s = s.replace(k, v)
        次 = {}

        def 改名(m, 次=次):
            次[m[1]] = 次.get(m[1], -1) + 1
            return m[0] if not 次[m[1]] else f'(?P<{m[1]}_{次[m[1]]}>'
        出.append(re.compile(re.sub('\\(\\?P<([^>]+)>', 改名, s) + '[.?]'))
    return tuple(出)

def _中(格: str, 句: str) -> dict:
    for s in _式(格):
        if (m := s.fullmatch(句)):
            出 = {'中': True}
            for k, v in m.groupdict().items():
                if v:
                    出.setdefault(k.split('_')[0], v)
            return 出
    return {}

def _量(字: str) -> tuple:
    import 單位換算
    if (m := re.fullmatch(f'\\$ ?({_數})', 字)):
        return (m[1], 'dollars')
    數, 單 = 字.split()
    u = 單位換算.單位(單)
    return (數, 'dollars') if 單 in ('dollar', 'dollars') else (數, u.english[1]) if u and u.dim.startswith('重量') else ()

def _同(甲: str, 乙: str) -> bool:
    return not 甲 or not 乙 or (詞形.幹(甲) or 甲) == (詞形.幹(乙) or 乙)

def 照題(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    表 = _表()
    if not 1 <= len(身) <= 3 or not re.search(f"\\bempty\\b|\\bitself\\b|\\balone\\b|\\bcontents\\b|\\bincluding\\b|\\bincludes?d?\\b|\\bexcluding\\b|\\bplus\\b|\\b(?:{'|'.join(表['皮的字'])})\\b", 題):
        return 題
    有, 容, 裡, 皮 = ({}, '', '', '')
    for 句 in 身:
        if (兩 := (_中('一句兩個', 句) or _中('一句外加', 句))):
            新 = {'整' if _中('一句兩個', 句) else '裡': 兩['量'], '皮': 兩['量二']}
            容, 裡, 皮 = (兩['整名'], '' if 兩['整名'] in ('parcel', 'package', 'bill', 'check') else 兩['整名'], 兩['皮'])
        else:
            種, 件 = next(((k, m) for k in ('皮', '裡', '整') if (m := _中(k, 句))), ('', {}))
            if 種 == '裡' and (not 件.get('裡面的')) and (not (_同(件.get('裡', ''), 裡) and 裡 or 件.get('容二') or 句.startswith('It is '))):
                種, 件 = ('整', 整) if (整 := _中('整', 句)) else ('', {})
            if not 種 or (not _同(容, 件.get('容') or 件.get('容二') or '') and (not 件.get('皮'))):
                return 題
            新, 容, 裡, 皮 = ({種: 件['量']}, 容 or 件.get('容') or 件.get('容二') or '', 裡 or 件.get('裡') or '', 皮 or 件.get('皮') or '')
        if {*新} & {*有}:
            return 題
        有.update(新)
    if len(有) != 2 or not 容:
        return 題
    要 = ({'整', '裡', '皮'} - {*有}).pop()
    量們 = {k: _量(v) for k, v in 有.items()}
    if not all(量們.values()) or len({u for _, u in 量們.values()}) != 1:
        return 題
    單 = next(iter(量們.values()))[1]
    m = _中('問' + 要, 問) or (要 == '裡' and 單 == 'dollars' and _中('問裡的錢', 問))
    if not m or (要 == '整' and 'weigh' in 問 and (單 == 'dollars')) or (要 != '整' and (not (_同(容, m.get('容二', '')) and (_同(裡, m.get('裡', '')) or 單 == 'dollars')))):
        return 題
    if 要 == '裡' and m.get('裡') and (not 裡) and (單 != 'dollars') or (要 == '皮' and m.get('皮三') and (not (皮 or 容))):
        return 題
    if (問的單 := next((v for k, v in m.items() if k.startswith('單')), '')) and _量(f'1 {問的單}')[1:] != (單,):
        return 題
    if 要 == '整':
        return f"There are {量們['裡'][0]} {單} in the {容}. {量們['皮'][0]} more {單} were added. How many {單} are in the {容} now?"
    return f"There are {量們['整'][0]} {單} in the {容}. {量們[({*有} - {'整'}).pop()][0]} {單} were removed. How many {單} are in the {容} now?"
