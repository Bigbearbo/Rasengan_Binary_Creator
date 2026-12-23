# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_DIR = Path(__file__).parent
_表: dict = {}
_階層: dict = {}

def 表() -> dict:
    if not _表:
        _表.update(json.loads((_DIR / '文法.json').read_text(encoding='utf-8')))
    return _表

def 階層() -> dict:
    if not _階層:
        _階層.update(json.loads((_DIR / '能力階層.json').read_text(encoding='utf-8')))
    return _階層

def _拒(因: str, **補) -> dict:
    d = {'判': '拒', '答': None, '因': 因, '表': '', '類': '選擇題'}
    d.update(補)
    return d

def _答(號: str, 讀: str='', **補) -> dict:
    d = {'判': '答', '答': f'({號})', '答顯示': f'({號})', '答型': '選項', '選中': 號, '讀': 讀}
    d.update(補)
    return d

def _詞(s: str) -> list[str]:
    return re.findall("[A-Za-z']+|\\d+(?::\\d+|\\.\\d+)?|[!]", s)

def _是已知實詞(w: str) -> bool:
    wl = w.lower()
    t = 表()
    if wl in t['助動形表'] or wl in t['及物動詞'] or wl in t['不及物動詞']:
        return True
    try:
        from 語形 import 還原 as _還原
        res = _還原.還原(wl)
        if res and res[0].get('依據') != '表中沒有':
            return True
    except Exception:
        pass
    return False

def _動形(w: str) -> set:
    import 詞形
    wl = w.lower()
    t = 表()
    if wl in t['助動形表']:
        return set(t['助動形表'][wl])
    原 = 詞形.動詞原形(wl)
    if not 原 and (wl in t['及物動詞'] or wl in t['不及物動詞']):
        return {'原', '非三', '現我'}
    if not 原 or not _是已知實詞(原):
        重前 = t['重做前綴']
        if wl.startswith(重前) and len(wl) > len(重前) + 2:
            return _動形(wl[len(重前):])
        return set()
    形 = {k for k, v in 詞形.動詞變化(原).items() if v == wl}
    過尾 = t['規則過去尾']
    if not 形 and wl.endswith(過尾) and (wl != 原):
        形 = {'過', '分'}
    elif wl == 原 and len(wl) > len(過尾) + 2 and wl.endswith(過尾):
        去尾 = wl[:-len(過尾)]
        if 詞形.動詞原形(去尾) == 去尾:
            形 |= {'過', '分'}
    if '原' in 形:
        形 |= {'非三', '現我'}
    if '過' in 形:
        形 |= {'過單', '過複'}
    return 形

def _動詞原形(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) or ''

def _是已知實名詞(w: str) -> bool:
    wl = w.lower()
    t = 表()
    if wl in t['不可數名詞'] or wl in t['人先行詞'] or wl in t['物先行詞'] or (wl in t['地點先行詞']) or (wl in t['時間先行詞']):
        return True
    try:
        from 語形 import 還原 as _還原
        res = _還原.還原(wl)
        if res and res[0].get('詞性') == 'n' and (res[0].get('依據') != '表中沒有'):
            return True
    except Exception:
        pass
    return False

def _是副詞(w: str) -> bool:
    wl = w.lower()
    try:
        from 語形 import 還原 as _還原
        res = _還原.還原(wl)
        if res and res[0].get('詞性') == 'r' and (res[0].get('依據') != '表中沒有'):
            return True
    except Exception:
        pass
    return False

def _單三(主: str, 位: int) -> bool | None:
    t = 表()
    if 主 is None:
        return None
    s = 主.lower()
    if s in t['第三人稱單數主詞']:
        return True
    if s in t['非第三人稱單數主詞']:
        return False
    import 詞形
    幹 = 詞形.幹(s)
    if 幹 and 幹 != s:
        return False
    if 主[:1].isupper():
        return True
    if s in t['不可數名詞'] or _是已知實名詞(s):
        return True
    return None

def _剝句首時間(左有效: list[str]) -> list[str]:
    t = 表()
    略 = set(t['句首略詞'])
    i = 0
    while i < len(左有效) - 1:
        w = 左有效[i].lower()
        if w == '!' or w in 略:
            i += 1
            continue
        break
    return 左有效[i:]

def _取就近分支(主段: list[str], t: dict) -> tuple[list[str], str | None]:
    主低 = [w.lower() for w in 主段]
    for 雙 in t['就近雙詞']:
        if len(雙) == 2:
            for idx in range(len(主低) - 2, 0, -1):
                if 主低[idx] == 雙[0] and 主低[idx + 1] == 雙[1] and (idx + 2 < len(主段)):
                    return (主段[idx + 2:], ' '.join(雙))
    近集 = set(t['就近連詞'])
    for idx in range(len(主低) - 2, 0, -1):
        if 主低[idx] in 近集 and idx + 1 < len(主段):
            return (主段[idx + 1:], 主低[idx])
    return (主段, None)

def _抽右側主詞數(右: list[str], t: dict) -> tuple[str | None, str | None, str]:
    if not 右:
        return (None, None, '倒裝句右側無主詞名詞')
    右低 = [w.lower() for w in 右]
    if 右低[0] in t['介系詞'] or _是副詞(右低[0]):
        return (None, 右[0], f'倒裝句右側首詞 {右[0]} 非名詞片語')
    止集 = set(t['介系詞']) | set(t['過去標記']) | set(t['現在標記']) | set(t['現在時間標記']) | set(t['未來標記']) | set(t['進行標記']) | set(t['跳過副詞'])
    段 = []
    for w, wl in zip(右[:6], 右低[:6]):
        if 段 and (wl in 止集 or _是副詞(wl)):
            break
        段.append(w)
    if not 段:
        return (None, 右[0], '倒裝句右側無名詞')
    段低 = [w.lower() for w in 段]
    if any((w in t['並列連詞'] for w in 段低[1:-1])):
        return ('非三', ' '.join(段), f"倒裝句右側並列主詞 {' '.join(段)} → 複數")
    r0 = 段低[0]
    if re.fullmatch('\\d+(?:\\.\\d+)?', r0):
        return ('三' if Fraction(r0) == 1 else '非三', 段[0], f'倒裝句右側數量 {段[0]}')
    if r0 in t['單數限定']:
        return ('三', 段[0], f'倒裝句右側單數限定 {段[0]}')
    if r0 in t['複數限定']:
        return ('非三', 段[0], f'倒裝句右側複數限定 {段[0]}')
    if r0 in t['不可數名詞']:
        return ('三', 段[0], f'倒裝句右側不可數名詞 {段[0]}')
    import 詞形
    if r0 in t['冠詞前綴'] and len(段) >= 2:
        if re.fullmatch('\\d+(?:\\.\\d+)?', 段低[1]):
            return ('三' if Fraction(段低[1]) == 1 else '非三', 段[1], f'倒裝句右側數量 {段[1]}')
        if 段低[1] in t['複數限定']:
            return ('非三', 段[1], f'倒裝句右側複數限定 {段[1]}')
        頭 = 段[-1]
        頭低 = 頭.lower()
        if 頭低 in t['不可數名詞']:
            return ('三', 頭, f'倒裝句右側不可數名詞 {頭}')
        幹 = 詞形.幹(頭低)
        if 幹 and 幹 != 頭低:
            return ('非三', 頭, f'倒裝句右側複數名詞 {頭}')
        if _是已知實名詞(頭低) or 頭[:1].isupper():
            return ('三', 頭, f'倒裝句右側單數名詞 {頭}')
        return (None, 頭, f'倒裝句右側詞 {頭} 非已知實名詞')
    頭 = 段[-1]
    頭低 = 頭.lower()
    if 頭低 in t['第三人稱單數主詞']:
        return ('三', 頭, f'倒裝句右側單數主詞 {頭}')
    if 頭低 in t['非第三人稱單數主詞']:
        return ('非三', 頭, f'倒裝句右側複數主詞 {頭}')
    幹 = 詞形.幹(頭低)
    if 幹 and 幹 != 頭低:
        return ('非三', 頭, f'倒裝句右側複數名詞 {頭}')
    if _是已知實名詞(頭低) or 頭[:1].isupper():
        return ('三', 頭, f'倒裝句右側單數名詞 {頭}')
    return (None, 頭, f'倒裝句右側詞 {頭} 非已知實名詞')

def _抽主詞數(左有效: list[str], 右: list[str]) -> tuple[str | None, str | None, str]:
    t = 表()
    if not 左有效:
        return (None, None, '空格前沒有主詞')
    最後 = 左有效[-1].lower()
    if 最後 in t['存在引導'] or (len(左有效) == 1 and 最後 in t['方向倒裝副詞']):
        return _抽右側主詞數(右, t)
    主段 = _剝句首時間(左有效)
    if not 主段:
        主段 = 左有效
    名句首 = set(t['缺口引導詞']) | set(t['完整引導詞']) | set(t['是否引導詞'])
    if len(主段) >= 3 and 主段[0].lower() in 名句首:
        return ('三', ' '.join(主段[:3]), f'名詞子句主詞（{主段[0]} ...）→ 第三人稱單數')
    主初低 = [w.lower() for w in 主段]
    有就近 = any((w in t['就近連詞'] for w in 主初低))
    if not 有就近:
        for 前綴 in t['固定單數前綴']:
            if len(主初低) >= len(前綴) and 主初低[:len(前綴)] == 前綴:
                return ('三', ' '.join(主段[:len(前綴)]), f"固定單數前綴 {' '.join(前綴)} → 單數")
    for 前綴 in t['固定複數前綴']:
        if len(主初低) > len(前綴) and 主初低[:len(前綴)] == 前綴:
            return ('非三', ' '.join(主段[:len(前綴)]), f"固定複數前綴 {' '.join(前綴)} → 複數")
    if len(主初低) >= 2 and 主初低[0] in t['最高級前'] and (主初低[1] in t['集合形容詞']):
        if len(主初低) == 2 or 主初低[2] in t['主詞介系詞'] or 主初低[2] in t['關係詞全集']:
            return ('非三', ' '.join(主段[:2]), f"集合形容詞 {' '.join(主段[:2])} 表一類人 → 複數")
    數詞 = set(t['數字詞集']) | set(t['複數限定'])
    if len(主初低) >= 2 and 主初低[-1] in t['度量衡單位詞'] and all((re.fullmatch('\\d+(?:\\.\\d+)?', w) or w in 數詞 for w in 主初低[:-1])):
        return ('三', ' '.join(主段), f"度量衡整體 {' '.join(主段)} 視作單一單位 → 單數")
    近段, 近標 = _取就近分支(主段, t)
    近註 = f'（就近連詞 {近標} 後分支）' if 近標 else ''
    主段 = 近段
    主低 = [w.lower() for w in 主段]
    關集 = set(t['關係詞全集'])
    for idx, w in enumerate(主低):
        if idx >= 1 and w in 關集:
            主段 = 主段[:idx]
            主低 = 主低[:idx]
            break
    冠集 = set(t['冠詞前綴'])
    for idx, w in enumerate(主低):
        if idx >= 1 and w not in 冠集 and (w not in t['助動形表']):
            fw = _動形(w)
            if fw and fw & {'分', '進'} and _是已知實名詞(主段[idx - 1]):
                主段 = 主段[:idx]
                主低 = 主低[:idx]
                break
    主介 = set(t['主詞介系詞'])
    屬介 = set(t['屬格介詞'])
    比量 = set(t['比例量詞'])
    for idx, w in enumerate(主低):
        if w in 主介 and idx >= 1:
            中心詞 = 主段[idx - 1]
            if w in 屬介 and 中心詞.lower() in 比量 and (idx + 1 < len(主段)):
                子類, 子詞, 子說 = _抽主詞數(主段[idx + 1:], [])
                return (子類, 子詞, f'部分量詞 {中心詞} {w} 後主詞：{子說}{近註}')
            if any((x in t['並列連詞'] for x in 主低[:idx])):
                return ('非三', 中心詞, f'並列主詞中心語（介系詞 {w} 前）{近註}')
            if 中心詞.lower() in t['第一人稱單數']:
                return ('我', 中心詞, f'主詞中心語 {中心詞}{近註}')
            三 = _單三(中心詞, idx - 1)
            if 三 is None:
                return (None, 中心詞, f'讀不出主詞中心語 {中心詞} 的單複數')
            return ('三' if 三 else '非三', 中心詞, f'主詞中心語 {中心詞}（忽略介系詞 {w} 後干擾）{近註}')
    if any((w in t['並列連詞'] for w in 主低[1:-1])):
        if 主低 and 主低[0] in t['單數分配前綴']:
            return ('三', ' '.join(主段), f"分配單數並列主詞 {' '.join(主段)} → 單數{近註}")
        return ('非三', ' '.join(主段), f"並列主詞 {' '.join(主段)} → 複數{近註}")
    中心詞 = 主段[-1]
    if 中心詞.lower() in t['第一人稱單數']:
        return ('我', 中心詞, f'主詞 {中心詞}{近註}')
    三 = _單三(中心詞, len(主段) - 1)
    if 三 is None:
        return (None, 中心詞, f'讀不出主詞 {中心詞} 的人稱單複數（非已知實詞）')
    return ('三' if 三 else '非三', 中心詞, f"主詞 {中心詞}{('＝第三人稱單數' if 三 else '＝非第三人稱單數')}{近註}")

def _選項特徵(文: str, 右首分: bool=False) -> set:
    t = 表()
    ws = 文.lower().split()
    if len(ws) == 1:
        w = ws[0]
        if w in t['助動形表']:
            out = set(t['助動形表'][w])
            if 右首分 and w in t['過去完成助']:
                out.add('過完成')
            elif 右首分 and w in t['完成助']:
                out.add('完成三' if '三' in out else '完成')
            return out
        if w in t['情態']:
            if w in t['未來情態']:
                return {'將', '情態'}
            if w in t['假設情態']:
                return {'假設將', '情態'}
            return {'情態'}
        return _動形(w)
    if len(ws) == 2:
        a, b = ws
        fb = _動形(b)
        if b in t['完成原形助'] and 右首分:
            out = set()
            if a in t['情態完成推測詞']:
                out.add('情態完推測')
            if a in t['情態完成後悔詞']:
                out.add('情態完後悔')
            if a in t['情態完成否定推測詞']:
                out.add('情態完否推')
            if a in t['情態完成可能詞']:
                out.add('情態完可能')
            if out:
                return out
        if a in t['不定詞標記'] and '原' in fb:
            return {'不定詞'}
        if a in t['未來情態'] and '原' in fb:
            return {'將'}
        if a in t['假設情態'] and '原' in fb:
            return {'假設將'}
        if a in t['情態'] and '原' in fb:
            return {'情態'}
        if a in t['過去完成助'] and '分' in fb:
            return {'過完成'}
        if a in t['完成助'] and '分' in fb:
            return {'完成三'} if a in t['完成助三'] else {'完成'}
        if a in t['完成分詞前導'] and '分' in fb:
            return {'完成分詞'}
        if a in t['be助'] and '進' in fb:
            對 = t['be進行對應'].get(a)
            if 對:
                return {對}
        if a in t['被動be對應'] and '分' in fb:
            return {t['被動be對應'][a]}
        if a in t['否定不定詞首']:
            if '進' in fb:
                return {'否進'}
            if '原' in fb:
                return {'否原'}
        if b in t['片語動詞小品詞']:
            fa = _動形(a)
            if fa:
                return fa
        if a in t['否原干擾首詞'] and '原' in fb:
            return {'誤否原'}
        if (a in t['所有格代名詞'] or a in t['受格代名詞']) and '進' in fb:
            return {'邏輯進'}
        if a in t['主格代名詞'] and ('原' in fb or '三' in fb):
            return {'誤邏輯陳述'}
    if len(ws) == 3:
        a, b, c = ws
        fc = _動形(c)
        if (a in t['所有格代名詞'] or a in t['受格代名詞'] or a in t['主格代名詞']) and b in t['不定詞標記'] and ('原' in fc):
            return {'誤邏輯不定'}
        if b in t['完成原形助'] and '分' in fc:
            out = set()
            if a in t['假設情態']:
                out.add('假設完成')
            if a in t['未來情態']:
                out.add('將完成')
            if a in t['情態完成推測詞']:
                out.add('情態完推測')
            if a in t['情態完成後悔詞']:
                out.add('情態完後悔')
            if a in t['情態完成否定推測詞']:
                out.add('情態完否推')
            if a in t['情態完成可能詞']:
                out.add('情態完可能')
            if out:
                return out
        if a in t['未來情態'] and b in t['被動原形助'] and ('分' in fc):
            return {'將被動'}
        if a in t['情態'] and b in t['被動原形助'] and ('分' in fc):
            return {'情態被動'}
        if a in t['過去完成助'] and b in t['完成被動分詞'] and ('進' in fc):
            return {'過完進'}
        if a in t['不定詞標記'] and b in t['被動原形助'] and ('分' in fc):
            return {'不定被'}
        if a in t['否定不定詞首'] and b in t['不定詞標記'] and ('原' in fc):
            return {'否不定詞'}
        if a in t['不定詞標記'] and b in t['否定不定詞首'] and ('原' in fc):
            return {'錯序不定'}
        if a in t['否定do現在'] + t['否定do過去'] and b in t['不定詞標記'] and ('原' in fc):
            return {'錯序不定'}
    return set()

def _判be後分詞(助詞: str, 右: list[str], 低: str, 選項全特徵: set | None, 選低們: list[str] | None, t: dict) -> tuple[set, str]:
    if any((w.lower() in t['被動標記'] for w in 右)):
        return ({'分'}, f'{助詞} … 被動接過去分詞')
    if 選項全特徵 and '進' in 選項全特徵 and ('分' in 選項全特徵):
        if any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t['進行標記'])):
            return ({'進'}, f'{助詞} … 有進行標記 → 現在分詞')
        原們 = {_動詞原形(w) for w in 選低們 or [] if len(w.split()) == 1 and _動詞原形(w)}
        非受集 = set(t['分詞後介詞']) | set(t['被動後時間副詞']) | set(t['未來次詞前']) | {w for k in ('過去標記', '現在標記', '未來標記', '跳過副詞', '進行標記') for w in t[k] if ' ' not in w}
        及集 = set(t['及物動詞'])
        不及集 = set(t['不及物動詞'])
        右無受 = not 右 or 右[0].lower() in 非受集 or _是副詞(右[0])
        if 右無受:
            if 原們 and all((x in 及集 and x not in 不及集 for x in 原們)):
                return ({'分'}, f'{助詞} 後及物動詞無直接受詞 → 被動過去分詞')
            if 原們 and all((x in 不及集 for x in 原們)):
                return ({'進'}, f'{助詞} 後不及物動詞 → 現在分詞')
            return (set(), f'{助詞} 後進行式與被動式皆可能，拒答')
        return ({'進'}, f'{助詞} 後接直接受詞 → 現在分詞')
    if 選項全特徵 and '分' in 選項全特徵 and ('進' not in 選項全特徵):
        return ({'分'}, f'{助詞} 後接過去分詞')
    return ({'進'}, f'{助詞} 後接現在分詞')

def _檢疑問倒裝(左有效: list[str], 右: list[str], t: dict, 左原: str='', 句: str='', 低: str='', 選項全特徵: set | None=None, 選低們: list[str] | None=None) -> tuple[set, str] | None:
    跳 = set(t['跳過副詞'])
    if 左原 and ',' in 左原:
        子詞 = _詞(左原.rsplit(',', 1)[-1])
        k = len(子詞)
        while k and 子詞[k - 1].lower() in 跳:
            k -= 1
        目標左 = 子詞[:k]
    else:
        目標左 = 左有效
    if len(目標左) < 2:
        return None
    左低 = [w.lower() for w in 目標左]
    原形助 = set(t['疑問助動原形']) | set(t['情態'])
    全倒助 = 原形助 | set(t['完成助']) | set(t['be助'])
    助位 = -1
    if 左低[0] in 全倒助:
        助位 = 0
    elif len(左低) >= 3 and 左低[0] in t['疑問詞'] and (左低[1] in 全倒助):
        助位 = 1
    elif (句.rstrip().endswith('?') or 左低[0] in t['疑問詞']) and len(左低) >= 3:
        for idx in range(len(左低) - 2, max(-1, len(左低) - 7), -1):
            if 左低[idx] in 原形助:
                助位 = idx
                break
    if 助位 < 0 or len(左低) - 助位 > 6:
        return None
    助 = 左低[助位]
    if 助 in 原形助:
        return ({'原'}, f'疑問倒裝 {助} … 後接原形')
    if 助 in t['完成助']:
        return ({'分'}, f'疑問倒裝 {助} … 後接過去分詞')
    if 助 in t['be助']:
        if any((w in t['介系詞'] for w in 左低[助位 + 1:])):
            return None
        return _判be後分詞(f'疑問倒裝 {助}', 右, 低 or ' ' + 句.lower() + ' ', 選項全特徵, 選低們, t)
    return None

def _判疑問助動填空(左原: str, 右: list[str], 句: str, 選: list, 低們: list[str], 特: list[set], t: dict) -> tuple[list | None, str]:
    if not 句.rstrip().endswith('?') or len(右) < 2:
        return (None, '')
    if not set(低們) <= set(t['問句助動選項集']):
        return (None, '')
    子左 = _詞(左原.rsplit(',', 1)[-1]) if ',' in 左原 else _詞(左原)
    if 子左 and 子左[0].lower() not in t['疑問詞']:
        return (None, '')
    冠集 = set(t['冠詞前綴'])
    跳 = set(t['跳過副詞'])
    主段 = None
    主動 = ''
    if 右[0].lower() in 冠集 and len(右) >= 3:
        候主, 餘 = (右[:2], 右[2:])
    else:
        候主, 餘 = (右[:1], 右[1:])
    i = 0
    while i < len(餘) and 餘[i].lower() in 跳:
        i += 1
    if i < len(餘) and '原' in _動形(餘[i].lower()):
        主段 = 候主
        主動 = 餘[i].lower()
    else:
        關介 = set(t['關係詞全集']) | set(t['主詞介系詞'])
        if any((w.lower() in 關介 for w in 右[1:-1])):
            for pos in range(len(右) - 1, 0, -1):
                w = 右[pos].lower()
                if w in 跳 or w in t['被動後時間副詞']:
                    continue
                if '原' in _動形(w):
                    主段 = 右[:pos]
                    主動 = w
                    break
    if not 主段:
        return (None, '')
    數類, _, 主說 = _抽主詞數(主段, [])
    if 數類 is None:
        return ([], f'疑問句助動詞填空：{主說}')
    低全 = ' ' + 句.lower() + ' '
    有過 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低全) for w in t['過去標記']))
    要 = {'過', '過單', '過複'} if 有過 else {'三'} if 數類 == '三' else {'非三'}
    原形助 = set(t['疑問助動原形'])
    合 = [字 for (字, _), x, f in zip(選, 低們, 特) if x in 原形助 and f & 要]
    return (合, f'Wh-疑問句原形動詞 {主動} 需助動詞 do/does/did（{主說}）')

def _否定倒裝前綴長(詞低: list[str], t: dict) -> int:
    if not 詞低:
        return 0
    if len(詞低) >= 2 and [詞低[0], 詞低[1]] in t['否定倒裝雙詞']:
        return 2
    if 詞低[0] in t['否定倒裝首詞']:
        return 1
    return 0

def _判否定倒裝助動(左原: str, 右: list[str], 句: str, 選: list, 低們: list[str], 特: list[set], t: dict) -> tuple[list | None, str]:
    if not 右 or len(右) < 2 or (not set(低們) <= set(t['倒裝助動選項集'])):
        return (None, '')
    子左 = _詞(左原.rsplit(',', 1)[-1]) if ',' in 左原 else _詞(左原)
    子低 = [w.lower() for w in 子左]
    前長 = _否定倒裝前綴長(子低, t)
    if 前長 == 0 or len(子左) != 前長:
        return (None, '')
    冠集 = set(t['冠詞前綴'])
    跳 = set(t['跳過副詞'])
    主段 = None
    餘 = []
    主動 = ''
    f動 = set()
    i = 0
    起始 = 2 if 右[0].lower() in 冠集 and len(右) >= 3 else 1
    for 切 in range(起始, min(len(右), 5)):
        候餘 = 右[切:]
        j = 0
        while j < len(候餘) and 候餘[j].lower() in 跳:
            j += 1
        if j >= len(候餘):
            continue
        候動 = 候餘[j].lower()
        fh = _動形(候動)
        if fh and fh & {'原', '分'} and (候動 not in 冠集) and (切 == 起始 or not _是已知實名詞(候動) or ('原' in fh and 切 >= 2)):
            if 切 + 1 < len(右) and _是已知實名詞(候動) and _動形(右[切 + 1].lower()) & {'原', '分'} and (not _是已知實名詞(右[切 + 1].lower())):
                continue
            主段, 餘, 主動, f動, i = (右[:切], 候餘, 候動, fh, j)
            break
    if not 主段 or not f動:
        return (None, '')
    數類, _, 主說 = _抽主詞數(主段, [])
    if 數類 is None:
        return ([], f'否定倒裝助動詞填空：{主說}')
    低全 = ' ' + 句.lower() + ' '
    有過 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低全) for w in t['過去標記']))
    三 = 數類 == '三'
    我 = 數類 == '我'
    if '分' in f動 and '原' not in f動:
        後段 = 餘[i + 1:]
        非受集 = set(t['分詞後介詞']) | set(t['被動後時間副詞']) | set(t['未來次詞前']) | {w for k in ('過去標記', '現在標記', '未來標記', '跳過副詞', '進行標記') for w in t[k] if ' ' not in w}
        原v = _動詞原形(主動)
        像被動 = (原v in t['及物動詞'] and 原v not in t['不及物動詞']) and (not 後段 or 後段[0].lower() in 非受集 or _是副詞(後段[0]))
        選集 = set(低們)
        if 像被動 and 選集 & set(t['be助']):
            要 = ({'過單'} if 三 or 我 else {'過複'}) if 有過 else {'系我'} if 我 else {'三', '系三'} if 三 else {'非三', '系非三'}
            合 = [字 for (字, _), x, f in zip(選, 低們, 特) if x in t['be助'] and f & 要]
            return (合, f'否定倒裝被動分詞 {主動} 需 be 助動詞（{主說}）')
        完集 = set(t['完成助']) | set(t['過去完成助'])
        if not 有過 and 選集 & set(t['過去完成助']):
            配對後 = {組['後'] for 組 in t['倒裝配對表'] if ' '.join(子低) == 組['前']}
            if 配對後 and any((w.lower() in 配對後 for w in 後段)):
                有過 = any((_動形(w.lower()) & {'過', '過單', '過複'} and (not _動形(w.lower()) & {'三', '非三', '現我'}) for w in 後段))
        if 選集 & 完集:
            要 = {'過', '過單', '過複'} if 有過 else {'三'} if 三 else {'非三'}
            合 = [字 for (字, _), x, f in zip(選, 低們, 特) if x in 完集 and f & 要]
            return (合, f'否定倒裝完成分詞 {主動} 需完成助動詞（{主說}）')
        return ([], f'否定倒裝過去分詞 {主動} 缺少對應助動詞選項')
    if '原' in f動:
        要 = {'過', '過單', '過複'} if 有過 else {'三'} if 三 else {'非三'}
        原形助 = set(t['疑問助動原形'])
        合 = [字 for (字, _), x, f in zip(選, 低們, 特) if x in 原形助 and f & 要]
        return (合, f'否定倒裝原形動詞 {主動} 需助動詞（{主說}）')
    return (None, '')

def _判否定倒裝主動(左原: str, 左有效: list[str], 右: list[str], 句: str, 低: str, 選項全特徵: set | None, 選低們: list[str] | None, t: dict) -> tuple[set, str] | None:
    跳 = set(t['跳過副詞'])
    子詞 = _詞(左原.rsplit(',', 1)[-1]) if 左原 and ',' in 左原 else 左有效
    k = len(子詞)
    while k and 子詞[k - 1].lower() in 跳:
        k -= 1
    目標左 = 子詞[:k]
    左低 = [w.lower() for w in 目標左]
    前長 = _否定倒裝前綴長(左低, t)
    if 前長 == 0 or len(左低) <= 前長 + 1:
        return None
    助 = 左低[前長]
    原形助 = set(t['疑問助動原形']) | set(t['情態'])
    if 助 in 原形助:
        return ({'原'}, f'否定倒裝 {助} … 後接原形')
    if 助 in t['完成助']:
        return ({'分'}, f'否定倒裝 {助} … 後接過去分詞')
    if 助 in t['be助']:
        return _判be後分詞(f'否定倒裝 {助}', 右, 低, 選項全特徵, 選低們, t)
    return None

def _判NotUntil倒裝助動(左原: str, 右: list[str], 句: str, 選: list, 低們: list[str], 特: list[set], t: dict) -> tuple[list | None, str]:
    if not 右 or len(右) < 2 or (not set(低們) <= set(t['倒裝助動選項集'])):
        return (None, '')
    子左 = _詞(左原.rsplit(',', 1)[-1]) if ',' in 左原 else _詞(左原)
    子低 = [w.lower() for w in 子左]
    雙 = t['否定直到雙詞']
    if len(子低) < 3 or 子低[:2] != 雙:
        return (None, '')
    冠集 = set(t['冠詞前綴'])
    跳 = set(t['跳過副詞'])
    主段 = None
    餘 = []
    主動 = ''
    f動 = set()
    i = 0
    起始 = 2 if 右[0].lower() in 冠集 and len(右) >= 3 else 1
    for 切 in range(起始, min(len(右), 5)):
        候餘 = 右[切:]
        j = 0
        while j < len(候餘) and 候餘[j].lower() in 跳:
            j += 1
        if j >= len(候餘):
            continue
        候動 = 候餘[j].lower()
        fh = _動形(候動)
        if fh and fh & {'原', '分'} and (候動 not in 冠集):
            if 切 + 1 < len(右) and _是已知實名詞(候動) and _動形(右[切 + 1].lower()) & {'原', '分'} and (not _是已知實名詞(右[切 + 1].lower())):
                continue
            主段, 餘, 主動, f動, i = (右[:切], 候餘, 候動, fh, j)
            break
    if not 主段 or not f動:
        return (None, '')
    數類, _, 主說 = _抽主詞數(主段, [])
    if 數類 is None:
        return ([], f'Not until 倒裝助動填空：{主說}')
    直到段 = 子低[2:]
    有過動 = any((('過' in _動形(w) or '過單' in _動形(w) or '過複' in _動形(w)) and (not ('原' in _動形(w) and '三' not in _動形(w))) for w in 直到段))
    有過詞 = any((w in t['過去標記'] or w in t['直到過去提示'] for w in 直到段))
    有未詞 = any((w in t['未來標記'] or w in t['直到未來提示'] for w in 直到段))
    三 = 數類 == '三'
    我 = 數類 == '我'
    選集 = set(低們)
    if 主動 in t['被動原形助']:
        if 選集 & set(t['未來情態']):
            合 = [字 for (字, _), x in zip(選, 低們) if x in t['未來情態']]
            return (合, f'Not until 倒裝接 {主動} → 未來情態助動詞')
    if '分' in f動 and '原' not in f動:
        完集 = set(t['完成助'])
        if 選集 & 完集:
            要 = {'過', '過單', '過複'} if 有過動 or 有過詞 else {'三'} if 三 else {'非三'}
            合 = [字 for (字, _), x, f in zip(選, 低們, 特) if x in 完集 and f & 要]
            return (合, f'Not until 倒裝過去分詞 {主動} → 完成助動詞（{主說}）')
    if '原' in f動:
        if 有未詞 and 選集 & set(t['未來情態']):
            合 = [字 for (字, _), x in zip(選, 低們) if x in t['未來情態']]
            return (合, f'Not until 未來時間倒裝原形 {主動} → 未來情態助動詞')
        if 有過動 or 有過詞:
            要 = {'過', '過單', '過複'}
        else:
            要 = {'三'} if 三 else {'非三'}
        原形助 = set(t['疑問助動原形'])
        合 = [字 for (字, _), x, f in zip(選, 低們, 特) if x in 原形助 and f & 要]
        return (合, f'Not until 倒裝原形動詞 {主動} → 助動詞（{主說}）')
    return (None, '')

def _判NotUntil倒裝主動(左原: str, 左有效: list[str], 右: list[str], 低: str, 選項全特徵: set | None, 選低們: list[str] | None, t: dict) -> tuple[set, str] | None:
    跳 = set(t['跳過副詞'])
    子詞 = _詞(左原.rsplit(',', 1)[-1]) if 左原 and ',' in 左原 else 左有效
    k = len(子詞)
    while k and 子詞[k - 1].lower() in 跳:
        k -= 1
    目標左 = 子詞[:k]
    左低 = [w.lower() for w in 目標左]
    雙 = t['否定直到雙詞']
    if len(左低) < 5 or 左低[:2] != 雙:
        return None
    原形助 = set(t['疑問助動原形']) | set(t['情態'])
    全倒助 = 原形助 | set(t['完成助']) | set(t['be助'])
    助位 = -1
    for idx in range(len(左低) - 2, max(1, len(左低) - 6), -1):
        if 左低[idx] in 全倒助:
            助位 = idx
            break
    if 助位 < 2:
        return None
    助 = 左低[助位]
    if 助 in 原形助:
        return ({'原'}, f'Not until 倒裝 {助} … 後接原形')
    if 助 in t['完成助']:
        return ({'分'}, f'Not until 倒裝 {助} … 後接過去分詞')
    if 助 in t['be助']:
        return _判be後分詞(f'Not until 倒裝 {助}', 右, 低, 選項全特徵, 選低們, t)
    return None

def _判假設倒裝首詞(左原: str, 右原: str, 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if _詞(左原) or ',' not in 右原:
        return (None, '')
    if not set(低們) <= set(t['假設倒裝選項集']):
        return (None, '')
    前段, 後段 = 右原.split(',', 1)
    前詞 = [w.lower() for w in _詞(前段)]
    後詞 = _詞(後段)
    if len(前詞) < 2 or len(後詞) < 2:
        return (None, '')
    他時 = _析條件他句時態(後詞, t)
    if 他時 == '假設完' and any(('分' in _動形(w) for w in 前詞[1:])):
        合 = [字 for (字, _), x in zip(選, 低們) if x in t['過去完成助']]
        return (合, '第三條件句倒裝（主句假設完成＋從句過去分詞）→ Had')
    if 他時 == '假設將':
        合 = [字 for (字, _), x in zip(選, 低們) if x in t['假設be']]
        return (合, '第二條件句倒裝（主句假設情態）→ Were')
    後首 = 後詞[0].lower()
    後祈使 = 後首 in t['祈使引導詞'] and len(後詞) >= 2 and ('原' in _動形(後詞[1].lower())) or (後首 not in t['主格代名詞'] and 後首 not in t['冠詞前綴'] and ('原' in _動形(後首)) and (not _動形(後首) & {'過', '過單', '過複', '三'}))
    if (他時 == '將' or 後祈使) and any(('原' in _動形(w) for w in 前詞[1:])):
        合 = [字 for (字, _), x in zip(選, 低們) if x in t['虛擬情態詞']]
        return (合, '第一條件句倒裝（主句未來式或祈使句＋從句原形）→ Should')
    return (None, '')

def _判虛擬願望與該做時間(左原: str, 左有效: list[str], 右: list[str], 低: str, 選項全特徵: set | None, 選低們: list[str] | None, t: dict) -> tuple[set, str] | None:
    if not 左有效 or not 選項全特徵:
        return None
    左低文 = ' ' + 左原.lower() + ' '
    if any((re.search('(?<![a-z])' + re.escape(p) + '(?![a-z])', 左低文) for p in t['該做時間前綴'])):
        if '過複' in 選項全特徵 and '過單' in 選項全特徵:
            return ({'過複'}, 'It is time 虛擬過去式（be 動詞）→ were')
        if 選項全特徵 & {'過', '過單', '過複'}:
            if '假設將' in 選項全特徵 and any((x.split()[0] in t['虛擬情態詞'] for x in 選低們 or [] if len(x.split()) == 2)):
                return (set(), 'It is time 虛擬過去式與 should+原形 並存，拒答')
            return ({'過', '過單', '過複'}, 'It is (high/about) time 虛擬句 → 過去式')
        return None
    左低 = [w.lower() for w in 左有效]
    願集 = set(t['虛擬願望動詞'])
    願位 = -1
    for i in range(len(左低) - 1, -1, -1):
        if 左低[i] in 願集:
            願位 = i
            break
    if 願位 < 0 or 願位 >= len(左低) - 1:
        return None
    後段 = 左低[願位 + 1:]
    if 後段[0] in t['從句引導詞']:
        後段 = 後段[1:]
    if not 後段:
        return None
    右低文 = ' ' + ' '.join((w.lower() for w in 右)) + ' '
    有過標 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 右低文) for w in t['過去標記']))
    有現標 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 右低文) for w in t['現在時間標記']))
    有過完選 = '過完成' in 選項全特徵
    有過去選 = bool(選項全特徵 & {'過', '過單', '過複'})
    if 有過標:
        if 有過完選:
            return ({'過完成'}, 'wish 虛擬句＋過去時間標記 → 過去完成式')
        return (set(), 'wish 虛擬句含過去時間但無過去完成式選項，拒答')
    if not 有現標 and 有過完選 and 有過去選:
        return (set(), 'wish 虛擬句無時間標記且過去式與過去完成式並存，拒答')
    if 有過去選:
        if '過複' in 選項全特徵 and '過單' in 選項全特徵:
            return ({'過複'}, 'wish 虛擬現在事實相反（be 動詞）→ were')
        return ({'過', '過單', '過複'}, 'wish 虛擬現在事實相反 → 過去式')
    return None

def _判彷彿與寧願虛擬(左原: str, 左有效: list[str], 右: list[str], 選項全特徵: set | None, t: dict) -> tuple[set, str] | None:
    if not 左有效 or not 選項全特徵:
        return None
    左低文 = ' ' + 左原.lower() + ' '
    左低 = [w.lower() for w in 左有效]
    右低文 = ' ' + ' '.join((w.lower() for w in 右)) + ' '
    有過標 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 右低文) for w in t['過去標記']))
    有現標 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 右低文) for w in t['現在時間標記']))
    有過完選 = '過完成' in 選項全特徵
    有過去選 = bool(選項全特徵 & {'過', '過單', '過複'})
    for 連 in t['彷彿連詞']:
        m_a = re.search('(?<![a-z])' + re.escape(連) + '(?![a-z])', 左低文)
        if m_a:
            後詞 = _詞(左低文[m_a.end():])
            if not 後詞:
                continue
            if 有過標:
                if 有過完選:
                    return ({'過完成'}, f'{連} 假設子句＋過去時間標記 → 過去完成式')
                return (set(), f'{連} 假設子句含過去時間但無過去完成式選項，拒答')
            if not 有現標 and 有過完選 and 有過去選:
                return (set(), f'{連} 假設子句無時間標記且過去式與過去完成式並存，拒答')
            if 有過去選:
                if '過複' in 選項全特徵 and '過單' in 選項全特徵:
                    return ({'過複'}, f'{連} 假設現在事實相反（be 動詞）→ were')
                return ({'過', '過單', '過複'}, f'{連} 假設現在事實相反 → 過去式')
    for 片 in t['寧願片語']:
        L = len(片)
        for i in range(len(左低) - L - 1, -1, -1):
            if 左低[i:i + L] == 片:
                後主 = 左低[i + L:]
                if 後主:
                    if 有過標 and 有過完選:
                        return ({'過完成'}, 'would rather 異主詞＋過去時間標記 → 過去完成式')
                    if 有過去選:
                        if '過複' in 選項全特徵 and '過單' in 選項全特徵:
                            return ({'過複'}, 'would rather 異主詞虛擬（be 動詞）→ were')
                        return ({'過', '過單', '過複'}, 'would rather 異主詞虛擬 → 過去式')
                break
    return None

def _判複合關代(左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    核 = set(t['複合關代核心'])
    if not set(低們) <= set(t['複合關代選項集']) or len(set(低們) & 核) < 2:
        return (None, '')
    if not 右:
        return (None, '')
    r0 = 右[0].lower()
    if r0 in t['部分介詞']:
        合 = [字 for (字, _), x in zip(選, 低們) if x in t['複合關代選擇']]
        return (合, '複合關代後接限定範圍介詞 of → whichever')
    if len(右) >= 2 and r0 not in t['主格含同形代詞'] and (r0 not in t['冠詞前綴']) and (右[1].lower() in t['主格含同形代詞']) and (not _動形(r0) & {'三', '過', '過單', '過複'}):
        合 = [字 for (字, _), x in zip(選, 低們) if x in t['複合關代選擇']]
        return (合, f'複合關代修飾名詞 {右[0]} 表選擇 → whichever')
    fr0 = _動形(r0)
    是動 = bool(fr0 & {'三', '過', '過單', '過複', '原'} or r0 in t['情態'] or r0 in t['be助'])
    if 是動 and r0 not in t['主格代名詞'] and (r0 not in t['冠詞前綴']):
        if _動詞原形(r0) in t['事件不及物動詞']:
            合 = [字 for (字, _), x in zip(選, 低們) if x in t['複合關代事物']]
            return (合, f'複合關代接事件動詞 {右[0]} → whatever')
        合 = [字 for (字, _), x in zip(選, 低們) if x in t['複合關代人主']]
        return (合, f'複合關代作從句人主詞（後接 {右[0]}）→ whoever')
    合 = [字 for (字, _), x in zip(選, 低們) if x in t['複合關代事物']]
    return (合, '複合關代作從句事物受詞 → whatever')

def _判倒裝配對(左原: str, 低們: list[str], t: dict) -> tuple[str | None, str]:
    if not set(低們) <= set(t['倒裝配對選項集']):
        return (None, '')
    左低文 = ' ' + 左原.lower() + ' '
    中 = []
    for 組 in t['倒裝配對表']:
        前, 後 = (組['前'], 組['後'])
        if re.search('(?<![a-z])' + re.escape(前) + '(?![a-z])', 左低文) and 後 in 低們:
            中.append((後, f'前面有倒裝前導 {前} → 嚴格配對 {後}'))
    if len(中) == 1:
        return 中[0]
    return (None, '')

def _判虛擬語氣(左有效: list[str], 選低們: list[str], 選項全特徵: set | None, t: dict) -> tuple[set, str] | None:
    if not 左有效 or not 選項全特徵:
        return None
    左低 = [w.lower() for w in 左有效]
    引集 = set(t['從句引導詞'])
    that位 = -1
    for i in range(len(左低) - 1, 0, -1):
        if 左低[i] in 引集:
            that位 = i
            break
    if that位 < 1 or that位 >= len(左低) - 1:
        return None
    前低 = 左低[:that位]
    虛動 = set(t['虛擬語氣動詞'])
    虛形 = set(t['虛擬語氣形容詞'])
    有觸發 = any((_動詞原形(w) in 虛動 or w in 虛形 for w in 前低))
    if not 有觸發:
        return None
    後段 = 左有效[that位 + 1:]
    最後 = 後段[-1].lower()
    if 最後 in set(t['情態']) | set(t['be助']) | set(t['完成助']) | set(t['接原形']) | set(t['介系詞']):
        return None
    虛情 = set(t['虛擬情態詞'])
    有虛情 = any((len(x.split()) == 2 and x.split()[0] in 虛情 and ('原' in _動形(x.split()[1])) for x in 選低們))
    有純原 = any((len(x.split()) == 1 and '原' in _動形(x) for x in 選低們))
    if 有虛情 and 有純原:
        return (set(), '虛擬語氣 should+原形 與 原形 兩者皆合法，拒答')
    if 有純原:
        return ({'原'}, '建議／要求虛擬語氣（that 從句主詞後接原形動詞）')
    return None

def _判獨立分詞(左原: str, 右原: str, 左有效: list[str], 右: list[str], 選低們: list[str], 選項全特徵: set | None, t: dict) -> tuple[set, str] | None:
    if not 左有效 or not 選項全特徵 or (not 選項全特徵 & {'分', '進'}):
        return None
    if ',' in 左原:
        return None
    左低 = [w.lower() for w in 左有效]
    引集 = set(t['獨立分詞引導'])
    是With = 左低[0] in 引集 and len(左有效) >= 2
    if not 是With:
        if ',' not in 右原 or len(左有效) < 1:
            return None
        禁前 = set(t['條件引導']) | set(t['疑問詞']) | set(t['存在引導']) | set(t['否定倒裝首詞'])
        if 左低[0] in 禁前:
            return None
        前助集 = set(t['情態']) | set(t['be助']) | set(t['完成助']) | set(t['完成分詞助']) | set(t['接原形'])
        if any((w in 前助集 for w in 左低)):
            return None
        if not _是已知實名詞(左有效[-1]):
            return None
        逗後 = _詞(右原.split(',', 1)[1])
        限定集 = {'三', '過', '過單', '過複', '系我', '系三', '系非三', '原'}
        if not any((w.lower() in 前助集 or _動形(w.lower()) & 限定集 for w in 逗後)):
            return None
    elif not _是已知實名詞(左有效[-1]) and 左低[-1] not in t['受格代名詞']:
        return None
    原們 = {_動詞原形(w) for w in 選低們 if len(w.split()) == 1 and _動詞原形(w)}
    if not 原們:
        return None
    右段 = _詞(右原.split(',', 1)[0]) if ',' in 右原 else 右
    限定前綴 = set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定'])
    非受集 = set(t['分詞後介詞']) | set(t['被動後時間副詞']) | set(t['未來次詞前']) | set(t['跳過副詞'])
    右有直受 = bool(右段 and 右段[0].lower() not in 非受集 and (右段[0].lower() in 限定前綴 or 右段[0].lower() in t['受格代名詞'] or re.fullmatch('\\d+(?:\\.\\d+)?', 右段[0].lower()) or _是已知實名詞(右段[0].lower())))
    及集 = set(t['及物動詞'])
    不及集 = set(t['不及物動詞'])
    if not 右有直受:
        if all((x in 及集 and x not in 不及集 for x in 原們)):
            return ({'分'}, '獨立分詞構句（及物動詞無直接受詞）→ 過去分詞')
        if all((x in 不及集 for x in 原們)):
            return ({'進'}, '獨立分詞構句（不及物動詞）→ 現在分詞')
        return (set(), '獨立分詞構句主被動不明，拒答')
    return ({'進'}, '獨立分詞構句（後接直接受詞）→ 現在分詞')

def _判後位分詞(左有效: list[str], 右: list[str], 選低們: list[str], 選項全特徵: set, t: dict) -> tuple[set, str] | None:
    if not 左有效 or not 右 or (not 選項全特徵 & {'分', '進'}):
        return None
    L_raw = 左有效[-1]
    L = L_raw.lower()
    排除 = set(t['情態']) | set(t['接原形']) | set(t['完成助']) | set(t['完成分詞助']) | set(t['be助']) | set(t['主格代名詞']) | set(t['受格代名詞']) | set(t['介系詞']) | set(t['關係詞全集']) | set(t['存在引導'])
    if L in 排除:
        return None
    是名或數 = bool(re.fullmatch('\\d+(?:\\.\\d+)?', L) or _是已知實名詞(L))
    if not 是名或數:
        return None
    左有主謂 = False
    限定集 = {'三', '過', '過單', '過複', '系我', '系三', '系非三'}
    前助集 = set(t['情態']) | set(t['be助']) | set(t['完成助'])
    for idx, w in enumerate(左有效[:-1]):
        wl = w.lower()
        if wl in 前助集:
            左有主謂 = True
            break
        if idx >= 1:
            fw = _動形(wl)
            if fw & 限定集:
                左有主謂 = True
                break
            if '原' in fw and (not _是已知實名詞(wl)) and (wl not in t['介系詞']) and (wl not in t['冠詞前綴']):
                左有主謂 = True
                break
    右有主謂 = False
    限定前綴 = set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定'])
    從屬停 = set(t['從句引導詞']) | set(t['過去完成進行連詞']) | set(t['讓步連詞']) | set(t['因果連詞'])
    if not 左有主謂 and len(右) >= 2:
        for i_r in range(1, len(右)):
            wl = 右[i_r].lower()
            if wl in 從屬停:
                break
            prev_l = 右[i_r - 1].lower()
            if i_r == 1 and (prev_l in 限定前綴 or re.fullmatch('\\d+(?:\\.\\d+)?', prev_l)) and (wl not in 前助集) and _是已知實名詞(wl):
                continue
            if i_r == 2 and (右[0].lower() in 限定前綴 or re.fullmatch('\\d+(?:\\.\\d+)?', 右[0].lower())) and (prev_l not in 前助集) and (not _動形(prev_l) & 限定集) and (wl not in 前助集) and _是已知實名詞(wl):
                continue
            if wl in 前助集:
                右有主謂 = True
                break
            fw = _動形(wl)
            if fw & 限定集:
                右有主謂 = True
                break
    if not (左有主謂 or 右有主謂):
        return None
    原們 = {_動詞原形(w) for w in 選低們 if len(w.split()) == 1 and _動詞原形(w)}
    及集 = set(t['及物動詞'])
    不及集 = set(t['不及物動詞'])
    後介 = set(t['分詞後介詞'])
    r0 = 右[0].lower()
    if r0 in 後介:
        if 原們 and all((x in 不及集 for x in 原們)):
            return ({'進'}, f'名詞後位不及物分詞片語（{L_raw} ___ {右[0]}）→ 現在分詞')
        if 原們 and all((x in 及集 and x not in 不及集 for x in 原們)):
            return ({'分'}, f'名詞後位及物被動分詞片語（{L_raw} ___ {右[0]}）→ 過去分詞')
        分有 = '分' in 選項全特徵
        進有 = '進' in 選項全特徵
        if 分有 and (not 進有):
            return ({'分'}, f'名詞後位分詞片語（{L_raw} ___ {右[0]}）→ 唯一分詞')
        if 進有 and (not 分有):
            return ({'進'}, f'名詞後位分詞片語（{L_raw} ___ {右[0]}）→ 唯一分詞')
        return (set(), f'名詞後位分詞片語（{L_raw} ___ {右[0]}）主被動不明，拒答')
    if 原們 and all((x in 及集 and x not in 不及集 for x in 原們)) and (r0 in 限定前綴 or re.fullmatch('\\d+(?:\\.\\d+)?', r0)):
        return ({'進'}, f'名詞後位及物主動分詞片語（{L_raw} ___ {右[0]}）→ 現在分詞')
    return None

def _有未來時間(低: str, t: dict) -> bool:
    if any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t['未來標記'])):
        return True
    前們 = t['未來次詞前']
    後們 = t['未來次詞後']
    for p in 前們:
        for s in 後們:
            if re.search('(?<![a-z])' + re.escape(p) + '\\s+' + re.escape(s) + '(?![a-z])', 低):
                return True
    return False

def _析條件他句時態(他詞: list[str], t: dict) -> str | None:
    低們 = [w.lower() for w in 他詞]
    if len(低們) < 2:
        return None
    跳 = set(t['跳過副詞'])
    假情 = set(t['假設情態'])
    未情 = set(t['未來情態'])
    過完助 = set(t['過去完成助'])
    完原 = set(t['完成原形助'])
    for i, w in enumerate(低們):
        if w in 假情:
            j = i + 1
            while j < len(低們) and 低們[j] in 跳:
                j += 1
            if j < len(低們) and 低們[j] in 完原:
                k = j + 1
                while k < len(低們) and 低們[k] in 跳:
                    k += 1
                if k < len(低們) and '分' in _動形(低們[k]):
                    return '假設完'
            if j < len(低們) and '原' in _動形(低們[j]):
                return '假設將'
        if w in 未情:
            j = i + 1
            while j < len(低們) and 低們[j] in 跳:
                j += 1
            if j < len(低們) and '原' in _動形(低們[j]):
                return '將'
        if w in 過完助:
            j = i + 1
            while j < len(低們) and 低們[j] in 跳:
                j += 1
            if j < len(低們) and '分' in _動形(低們[j]) and (低們[j] not in t['冠詞前綴']):
                return '過完'
            return '過'
    idx = 0
    if 低們[0] in t['冠詞前綴'] and len(低們) >= 3:
        idx = 2
    else:
        idx = 1
    while idx < len(低們) and 低們[idx] in 跳:
        idx += 1
    if idx >= len(低們):
        return None
    v = 低們[idx]
    fv = _動形(v)
    if not fv:
        return None
    現集 = fv & {'三', '非三', '現我', '系我', '系三', '系非三'}
    過集 = fv & {'過', '過單', '過複'}
    if 現集 and (not 過集):
        return '現'
    if 過集 and (not 現集):
        return '過'
    return None

def _判條件句(句: str, m: re.Match, 選低們: list[str], 選項全特徵: set, t: dict) -> tuple[set, str] | None:
    導集 = set(t['條件引導'])
    左原 = 句[:m.start()]
    右原 = 句[m.end():]
    左詞 = _詞(左原)
    右詞 = _詞(右原)
    左低 = [w.lower() for w in 左詞]
    右低 = [w.lower() for w in 右詞]
    是倒條件 = bool(左低 and ',' in 左原 and (左低[0] in t['過去完成助'] or 左低[0] in t['假設be'] or 左低[0] in t['虛擬情態詞']))
    if not (是倒條件 or (左低 and 左低[0] in 導集) or any((w in 導集 for w in 左低)) or any((w in 導集 for w in 右低))):
        return None
    空格在if = False
    if詞前: list[str] = []
    他詞: list[str] = []
    if 是倒條件:
        前段, 後段 = 左原.split(',', 1)
        前詞 = _詞(前段)
        前低 = [w.lower() for w in 前詞]
        if詞前 = _詞(後段)
        局部前導 = set(t['完成助']) | set(t['情態']) | set(t['be助']) | set(t['被動原形助']) | set(t['接原形']) | set(t['動名詞動詞']) | set(t['不定詞動詞']) | set(t['雙補語動詞'])
        if if詞前 and (if詞前[-1].lower() in 局部前導 or _動詞原形(if詞前[-1]) in 局部前導):
            return None
        if 前低[0] in t['過去完成助'] and any(('分' in _動形(w) for w in 前低[1:])):
            return ({'假設完成'}, '第三條件句倒裝（Had + S + Vpp → 主句假設完成）')
        if 前低[0] in t['假設be']:
            return ({'假設將'}, '第二條件句倒裝（Were + S ... → 主句假設情態）')
        if 前低[0] in t['虛擬情態詞']:
            return ({'將'}, '第一條件句倒裝（Should + S + V → 主句未來式）')
        return None
    if 左低 and 左低[0] in 導集:
        if ',' in 左原:
            _, 後段 = 左原.split(',', 1)
            前段 = 左原.split(',', 1)[0]
            他詞 = _詞(前段)[1:]
            空格在if = False
            if詞前 = _詞(後段)
        elif ',' in 右原:
            後段 = 右原.split(',', 1)[1]
            他詞 = _詞(後段)
            空格在if = True
            if詞前 = 左詞[1:]
        else:
            return None
    elif any((w in 導集 for w in 左低)):
        pos = next((i for i, w in enumerate(左低) if w in 導集))
        他詞 = 左詞[:pos]
        if詞前 = 左詞[pos + 1:]
        空格在if = True
    elif any((w in 導集 for w in 右低)):
        pos = next((i for i, w in enumerate(右低) if w in 導集))
        他詞 = 右詞[pos + 1:]
        if詞前 = 左詞
        空格在if = False
    else:
        return None
    局部前導 = set(t['完成助']) | set(t['情態']) | set(t['be助']) | set(t['被動原形助']) | set(t['接原形']) | set(t['動名詞動詞']) | set(t['不定詞動詞']) | set(t['雙補語動詞'])
    if if詞前 and (if詞前[-1].lower() in 局部前導 or _動詞原形(if詞前[-1]) in 局部前導):
        return None
    他時 = _析條件他句時態(他詞, t)
    if 他時 is None:
        return (set(), '條件句另一子句時態不明或有歧義，拒答')
    if not 空格在if:
        if 他時 == '現':
            return ({'將'}, '第一條件句（If 現在式 → 主句未來式）')
        if 他時 == '過':
            return ({'假設將'}, '第二條件句（If 過去式 → 主句假設情態）')
        if 他時 == '過完':
            return ({'假設完成'}, '第三條件句（If 過去完成 → 主句假設完成）')
        return (set(), f'條件句 If 子句時態（{他時}）無法唯一推出主句時態')
    數類, _, 主說 = _抽主詞數(if詞前, [])
    if 數類 is None:
        return (set(), f'條件句 If 子句：{主說}')
    三 = 數類 == '三'
    我 = 數類 == '我'
    if 他時 == '將':
        要 = {'現我', '系我'} if 我 else {'三', '系三'} if 三 else {'非三', '系非三'}
        return (要, f'第一條件句（主句未來式 → If 現在式；{主說}）')
    if 他時 == '假設將':
        假be = set(t['假設be'])
        if any((x in 假be for x in 選低們)) and all((x in t['助動形表'] or (len(x.split()) == 2 and x.split()[1] in t['被動原形助']) for x in 選低們)):
            return ({'過複'}, f'第二條件句（主句假設情態 → If 假設過去式 be；{主說}）')
        return ({'過單'} if 三 or 我 else {'過複'}, f'第二條件句（主句假設情態 → If 過去式；{主說}）')
    if 他時 == '假設完':
        return ({'過完成'}, f'第三條件句（主句假設完成 → If 過去完成式）')
    return (set(), f'條件句主句時態（{他時}）無法唯一推出 If 子句時態')

def _判動詞補語(左有效: list[str], 選項全特徵: set, t: dict, 右: list[str] | None=None, 選低們: list[str] | None=None) -> tuple[set, str] | None:
    if not 左有效:
        return None
    左低 = [w.lower() for w in 左有效]
    for 片 in t['動名詞介詞片語']:
        if len(左低) >= len(片) and 左低[-len(片):] == 片:
            return ({'進'}, f"介詞片語 {' '.join(片)} 後接動名詞")
    系集 = set(t['be助']) | set(t['變化系動詞']) | set(t['習慣變化系動詞'])
    習片 = t['過去習慣片語']
    if len(左低) > len(習片) and 左低[-len(習片):] == 習片 and (左低[-len(習片) - 1] in 系集):
        前系 = 左低[-len(習片) - 1]
        主段 = 左低[:-len(習片) - 1]
        if 前系 in t['變化系動詞'] or (前系 in t['習慣變化系動詞'] and 前系 not in t['be助']):
            return ({'進'}, f'變化系動詞 {前系}＋used to 表習慣 → 動名詞 V-ing')
        人集 = set(t['情緒人主詞']) | set(t['人先行詞']) | set(t['主格代名詞'])
        物集 = set(t['工具材料事物主詞']) | set(t['物先行詞']) | set(t['不可數名詞'])
        import 詞形
        for w in reversed(主段):
            g = 詞形.幹(w) or w
            if w in 物集 or g in 物集:
                return ({'原'}, f'事物／工具主詞 {w}＋be used to（被用來…）→ 原形動詞 V-base')
            if w in 人集 or g in 人集:
                return ({'進'}, f'人主詞 {w}＋be used to（習慣於…）→ 動名詞 V-ing')
        return (set(), 'be used to 主詞人／物屬性不明，無法區分習慣或被用來，拒答')
    for 片 in t['be後動名詞片語']:
        if len(左低) > len(片) and 左低[-len(片):] == 片 and (左低[-len(片) - 1] in 系集):
            return ({'進'}, f"系動詞＋{' '.join(片)} 後接動名詞")
    習片 = t['過去習慣片語']
    if len(左低) >= len(習片) and 左低[-len(習片):] == 習片:
        return ({'原'}, '過去習慣片語 used to 後接原形動詞')
    for 片 in t['寧願片語']:
        if len(左低) >= len(片) and 左低[-len(片):] == 片:
            if '否原' in 選項全特徵:
                return ({'否原'}, 'would rather 同主詞否定 → not + 原形動詞')
            return ({'原'}, 'would rather 同主詞後接原形動詞')
    if len(左低) >= 2 and 左低[-1] in t['最好尾詞'] and (左低[-2] in t['最好首詞']):
        if '否原' in 選項全特徵:
            return ({'否原'}, 'had better 否定建議 → not + 原形動詞')
        return ({'原'}, 'had better 建議片語後接原形動詞')
    L = 左低[-1]
    if L in t['動名詞介系詞']:
        if '否進' in 選項全特徵:
            return ({'否進'}, f'介系詞 {L} 後接否定動名詞 not V-ing')
        return ({'進'}, f'介系詞 {L} 後接動名詞')
    if L in t['動名詞慣用尾詞']:
        return ({'進'}, f'慣用形容詞 {L} 後接動名詞')
    if len(左低) >= 2 and L in t['禁不住尾詞'] and (左低[-2] in t['禁不住前導']):
        return ({'進'}, "can't/couldn't help 後接動名詞")
    if L in t['困難樂趣名詞'] and any((w in t['困難樂趣前動詞'] for w in 左低[:-1])):
        return ({'進'}, f'困難／樂趣慣用（{L}）後接動名詞')
    if any((w in t['花費動名動詞'] for w in 左低[:-1])) and '進' in 選項全特徵:
        return ({'進'}, 'spend＋時間／金錢後接動名詞')
    if len(左低) >= 3 and 左低[0] in t['分裂引導詞'] and any((w in t['花費不定動詞'] for w in 左低[1:4])) and ('不定詞' in 選項全特徵):
        return ({'不定詞'}, 'It takes/took (+人) + 時間後接不定詞 to V')
    前名限 = (set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定'])) - set(t['完整引導詞'])
    是名詞位 = bool(len(左低) >= 2 and (左低[-2] in 前名限 or re.fullmatch('\\d+(?:\\.\\d+)?', 左低[-2])) and _是已知實名詞(L))
    原L = None if 是名詞位 else _動詞原形(L)
    if 原L:
        if 原L in t['雙補語動詞']:
            if '進' in 選項全特徵 and '不定詞' in 選項全特徵:
                return (set(), f'雙補語動詞 {L} 後接動名詞與不定詞皆通，拒答')
        if 原L in t['動名詞動詞']:
            if '邏輯進' in 選項全特徵 and 原L in t['動名詞邏輯動詞']:
                return ({'邏輯進'}, f'動詞 {L} 後接動名詞邏輯主詞（所有格／受格＋V-ing）')
            if '否進' in 選項全特徵:
                return ({'否進'}, f'動詞 {L} 後接否定動名詞 not V-ing')
            return ({'進'}, f'動詞 {L} 後接動名詞')
        if 原L in t['需被動動名動詞'] and len(左低) >= 2:
            物集 = set(t['使役物受詞名詞'])
            跳副 = set(t['跳過副詞'])
            j = len(左低) - 2
            while j >= 0 and 左低[j] in 跳副:
                j -= 1
            前物 = bool(j >= 0 and 左低[j] in 物集)
            if 前物:
                有進 = '進' in 選項全特徵
                有不 = '不定被' in 選項全特徵
                if 有進 and 有不:
                    return (set(), f'物主詞＋{L} 後接 V-ing 與 to be Vpp 皆通，拒答')
                if 有進:
                    return ({'進'}, f'物主詞＋{L} 以動名詞主動表被動 → V-ing')
                if 有不:
                    return ({'不定被'}, f'物主詞＋{L} 接不定詞被動 → to be Vpp')
        if 原L in t['不定詞動詞']:
            if '否不定詞' in 選項全特徵:
                return ({'否不定詞'}, f'動詞 {L} 後接否定不定詞 not to V')
            return ({'不定詞'}, f'動詞 {L} 後接不定詞')
        if 原L in t['原形受詞動詞'] and len(左有效) >= 2 and (左有效[-2].lower() in t['be助']):
            return ({'不定詞'}, f'被動使役 {左有效[-2]} {L} 後接不定詞')
        if 原L in t['感官動詞原形'] and len(左有效) >= 2 and (左有效[-2].lower() in t['be助']):
            if '不定詞' in 選項全特徵 and '進' not in 選項全特徵:
                return ({'不定詞'}, f'被動感官動詞 {左有效[-2]} {L} 後接不定詞')
    if len(左低) >= 2 and (左低[-1] in t['所有格代名詞'] or 左低[-1] in t['受格代名詞']):
        前原 = _動詞原形(左低[-2])
        if 前原 in t['動名詞邏輯動詞']:
            if '否進' in 選項全特徵:
                return ({'否進'}, f'動名詞邏輯主詞（{左有效[-2]} {左有效[-1]}）→ not V-ing')
            return ({'進'}, f'動名詞邏輯主詞（{左有效[-2]} {左有效[-1]}）→ V-ing')
    關集 = set(t['關係詞全集'])
    受集 = set(t['受格代名詞'])
    冠集 = set(t['冠詞前綴'])
    原受 = set(t['原形受詞動詞'])
    不套 = set(t['不定詞受詞動詞'])
    感集 = set(t['感官動詞原形'])
    for 步 in (2, 3):
        if len(左有效) < 步:
            continue
        v_idx = len(左有效) - 步
        if any((w.lower() in 關集 for w in 左有效[:v_idx])):
            continue
        v_tok = 左有效[v_idx]
        原v = _動詞原形(v_tok)
        if not 原v and v_tok.lower() in t['完成助']:
            原v = t['完成原形助'][0]
        if not 原v or (原v not in 原受 and 原v not in 不套 and (原v not in 感集) and (原v not in t['使役被動動詞'])):
            continue
        受段 = 左有效[v_idx + 1:]
        合法受 = False
        if len(受段) == 1:
            s0 = 受段[0]
            s0l = s0.lower()
            if s0l in 受集 or s0[:1].isupper() or _是已知實名詞(s0l):
                合法受 = True
        elif len(受段) == 2:
            if 受段[0].lower() in 冠集 and (_是已知實名詞(受段[1].lower()) or 受段[1][:1].isupper()):
                合法受 = True
        if not 合法受:
            continue
        if 原v in t['使役被動動詞'] and 受段[-1].lower() in t['使役物受詞名詞'] and ('分' in 選項全特徵):
            return ({'分'}, f"使役被動 {v_tok} + 物受詞 {' '.join(受段)} → 過去分詞 Vpp")
        if 原v in 原受:
            return ({'原'}, f"使役動詞 {v_tok} + 受詞 {' '.join(受段)} 後接原形")
        if 原v in 不套:
            if '否不定詞' in 選項全特徵:
                return ({'否不定詞'}, f"受詞控制動詞 {v_tok} + 受詞 {' '.join(受段)} 後接否定不定詞 not to V")
            return ({'不定詞'}, f"受詞控制動詞 {v_tok} + 受詞 {' '.join(受段)} 後接不定詞")
        if 原v in 感集:
            右詞 = 右 or []
            右首低 = 右詞[0].lower() if 右詞 else ''
            有by = any((w.lower() in t['被動標記'] for w in 右詞))
            右非受 = not 右詞 or 右首低 in t['介系詞'] or 右首低 in t['被動後時間副詞'] or _是副詞(右首低)
            原們 = {_動詞原形(w) for w in 選低們 or [] if len(w.split()) == 1 and _動詞原形(w)}
            及集 = set(t['及物動詞'])
            不及集 = set(t['不及物動詞'])
            純及物 = bool(原們 and all((x in 及集 and x not in 不及集 for x in 原們)))
            if 有by or (右非受 and 純及物 and ('分' in 選項全特徵)):
                return ({'分'}, f"感官動詞 {v_tok} + 受詞 {' '.join(受段)} 被動補語 → 過去分詞")
            有原 = '原' in 選項全特徵
            有進 = '進' in 選項全特徵
            if 有原 and 有進:
                return (set(), f"感官動詞 {v_tok} + 受詞 {' '.join(受段)} 主動原形與現在分詞皆通，拒答")
            if 有原:
                return ({'原'}, f"感官動詞 {v_tok} + 受詞 {' '.join(受段)} 主動補語 → 原形")
            if 有進:
                return ({'進'}, f"感官動詞 {v_tok} + 受詞 {' '.join(受段)} 主動補語 → 現在分詞")
    return None

def _判情態完成(全題: str, 句: str, 選項全特徵: set | None, t: dict) -> tuple[set, str] | None:
    情完集 = {'情態完推測', '情態完後悔', '情態完否推', '情態完可能'}
    if not 選項全特徵 or len(選項全特徵 & 情完集) < 2:
        return None
    全低 = ' ' + (全題 or 句).lower() + ' '

    def 含(k: str) -> bool:
        return any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 全低) for w in t[k]))
    配 = []
    if 含('情態完成否定推測線索'):
        配.append(('情態完否推', '矛盾／不可能語境線索 → 否定推測情態完成'))
    if 含('情態完成後悔線索'):
        配.append(('情態完後悔', '後悔／遲延語境線索 → 應該做而未做情態完成'))
    if 含('情態完成推測線索'):
        配.append(('情態完推測', '明確證據語境線索 → 肯定推測情態完成'))
    if len(配) == 1:
        return ({配[0][0]}, 配[0][1])
    return (set(), '情態完成語境線索不足或同時存在多類線索，拒答')

def _判地點倒裝主動(左原: str, 左有效: list[str], 右: list[str], 低: str, 選項全特徵: set | None, t: dict) -> tuple[set, str] | None:
    if not 左有效 or not 右 or (not 選項全特徵):
        return None
    主段 = 左有效
    if 左原 and ',' in 左原:
        逗後 = _詞(左原.rsplit(',', 1)[-1])
        跳副 = set(t['跳過副詞'])
        kk = len(逗後)
        while kk and 逗後[kk - 1].lower() in 跳副:
            kk -= 1
        if kk >= 2:
            主段 = 逗後[:kk]
    段低 = [w.lower() for w in 主段]
    if len(段低) < 2 or len(段低) > 7 or 段低[0] not in t['地點倒裝介詞']:
        return None
    人主 = set(t['主格含同形代詞'])
    助集 = set(t['助動形表']) | set(t['情態'])
    if any((w in 人主 or w in 助集 for w in 段低[1:])):
        return None
    時詞 = set(t['on星期詞']) | set(t['in月份詞']) | set(t['in季節詞']) | set(t['at時間詞']) | set(t['in時段詞'])
    if any((w in 時詞 or re.fullmatch('\\d{4}', w) for w in 段低[1:])):
        return None
    if not (_是已知實名詞(段低[-1]) or 主段[-1][:1].isupper()):
        return None
    數類, 主, 主說 = _抽右側主詞數(右, t)
    if 數類 is None:
        return None
    三 = 數類 == '三'

    def 有(k: str) -> bool:
        return any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t[k]))
    if 有('過去標記'):
        return ({'過單'} if 三 else {'過複'}, f'地點介系詞片語完全倒裝（{主說}；過去時間）→ 過去式')
    if _有未來時間(低, t):
        return ({'將'}, f'地點介系詞片語完全倒裝（{主說}；未來時間）→ 未來式')
    現 = {'三'} if 三 else {'非三'}
    if 有('現在標記'):
        return (現, f'地點介系詞片語完全倒裝（{主說}；現在時間）→ 現在式')
    過集 = {'過單'} if 三 else {'過複'}
    return (現 | 過集, f'地點介系詞片語完全倒裝（{主說}；依後置主詞主謂一致）')

def _判地點倒裝選項(左原: str, 左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if not 左低:
        return (None, '')
    段低 = 左低
    if 左原 and ',' in 左原:
        逗後 = [w.lower() for w in _詞(左原.rsplit(',', 1)[-1])]
        if 逗後:
            段低 = 逗後
    if len(段低) != 1 or 段低[0] not in t['方向倒裝副詞']:
        return (None, '')
    if not all((2 <= len(x.split()) <= 4 for x in 低們)):
        return (None, '')
    人主 = set(t['主格含同形代詞'])
    助問 = set(t['疑問助動原形'])
    有代正 = False
    有代倒 = False
    有組正 = False
    有組倒 = False
    for x in 低們:
        ws = x.split()
        if len(ws) == 2 and ws[0] in 人主 and _動形(ws[1]):
            有代正 = True
        elif len(ws) == 2 and ws[1] in 人主 and _動形(ws[0]):
            有代倒 = True
        elif len(ws) >= 3 and ws[0] in 助問 and (ws[1] in 人主):
            有代倒 = True
        elif len(ws) >= 3 and _動形(ws[0]) and (ws[1] in set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定'])):
            有組倒 = True
        elif len(ws) >= 3 and ws[0] in set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定']) and _動形(ws[-1]):
            有組正 = True
    低 = ' ' + ' '.join(左低 + [w.lower() for w in 右]) + ' '
    有過 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t['過去標記']))
    if 有代正 and 有代倒:
        合 = []
        for (字, _), x in zip(選, 低們):
            ws = x.split()
            if len(ws) != 2 or ws[0] not in 人主:
                continue
            fw = _動形(ws[1])
            if not fw:
                continue
            p = ws[0]
            if p in t['第一人稱單數']:
                要 = {'過單'} if 有過 else {'現我', '系我'}
            elif p in t['第三人稱單數主詞']:
                要 = {'過單'} if 有過 else {'三', '系三'}
            else:
                要 = {'過複'} if 有過 else {'非三', '系非三'}
            if fw & 要:
                合.append(字)
        return (合, 'Here/There 接人稱代名詞主詞不倒裝（代名詞＋動詞且主謂一致）')
    if 有組倒 and 有組正:
        合 = []
        for (字, _), x in zip(選, 低們):
            ws = x.split()
            if len(ws) < 3 or ws[0] in set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定']):
                continue
            fw = _動形(ws[0])
            if not fw:
                continue
            數類, _, _ = _抽右側主詞數(ws[1:], t)
            if 數類 is None:
                continue
            要 = ({'過單'} if 數類 == '三' else {'過複'}) if 有過 else {'三', '系三'} if 數類 == '三' else {'非三', '系非三'}
            if fw & 要:
                合.append(字)
        return (合, 'Here/There 接完整名詞片語採完全倒裝（動詞＋名詞片語且主謂一致）')
    return (None, '')

def _析前句助動與極性(前段詞: list[str], t: dict) -> tuple[str | None, str | None, bool]:
    低 = [w.lower() for w in 前段詞]
    否集 = set(t['否定極性標記'])
    是否 = any((w in 否集 for w in 低))
    還原 = t['否定情態還原']
    for i, w in enumerate(低):
        if w in t['情態']:
            return ('情態', 還原.get(w, w), 是否)
        if w in t['否定be現在'] or (w in t['be助'] and w in t['簡略be現在'].values()):
            return ('be現', None, 是否)
        if w in t['否定be過去'] or (w in t['be助'] and w in t['簡略be過去'].values()):
            return ('be過', None, 是否)
        if w in t['否定完現在'] or (w in t['完成助'] and i + 1 < len(低) and ('分' in _動形(低[i + 1]) or (i + 2 < len(低) and 低[i + 1] in 否集 and ('分' in _動形(低[i + 2]))))):
            if w in t['過去完成助'] or w in t['否定完過去']:
                return ('完過', None, 是否)
            return ('完現', None, 是否)
        if w in t['否定完過去'] or (w in t['過去完成助'] and i + 1 < len(低) and ('分' in _動形(低[i + 1]) or (i + 2 < len(低) and 低[i + 1] in 否集 and ('分' in _動形(低[i + 2]))))):
            return ('完過', None, 是否)
        if w in t['否定do現在']:
            return ('一般現', None, 是否)
        if w in t['否定do過去']:
            return ('一般過', None, 是否)
    略 = set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定']) | set(t['主格含同形代詞']) | set(t['跳過副詞']) | 否集
    for i, w in enumerate(低):
        if i == 0 or w in 略:
            continue
        fw = _動形(w)
        if not fw:
            continue
        if fw & {'過', '過單', '過複'} and (not fw & {'三', '非三', '現我'}):
            return ('一般過', None, 是否)
        if fw & {'三', '非三', '現我', '原'}:
            return ('一般現', None, 是否)
    return (None, None, 是否)

def _判簡略倒裝(左原: str, 左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if not 左低 or not 右 or 左低[-1] not in t['簡略倒裝引導']:
        return (None, '')
    if not set(低們) <= set(t['簡略助動選項集']):
        return (None, '')
    前原 = ''
    for 符 in (',', ';', '.'):
        if 符 in 左原:
            前原 = 左原.rsplit(符, 1)[0]
            break
    if not 前原:
        return (None, '')
    段們 = [段.strip() for 段 in re.split('[,;.]', 前原) if len(_詞(段)) >= 2]
    前詞 = _詞(段們[-1]) if 段們 else _詞(前原)
    if len(前詞) < 2:
        return (None, '')
    助類, 情詞, 前否 = _析前句助動與極性(前詞, t)
    if 助類 is None:
        return ([], '簡略倒裝前句助動詞類別不明，拒答')
    引詞 = 左低[-1]
    if 引詞 in t['簡略倒裝肯定詞'] and 前否:
        return ([], '前句為否定極性，不可配肯定倒裝詞 so，拒答')
    if 引詞 in t['簡略倒裝否定詞'] and (not 前否):
        return ([], f'前句為肯定極性，不可配否定倒裝詞 {引詞}，拒答')
    r0 = 右[0].lower()
    if r0 in t['第一人稱單數']:
        數類 = '我'
    elif r0 in t['第三人稱單數主詞']:
        數類 = '三'
    elif r0 in t['非第三人稱單數主詞']:
        數類 = '非三'
    else:
        數類, _, _ = _抽右側主詞數(右, t)
    if 數類 is None:
        return ([], f"簡略倒裝右側主詞 {' '.join(右[:3])} 單複數不明，拒答")
    if 助類 == '情態' and 情詞:
        目標 = 情詞
    elif 助類 == 'be現':
        目標 = t['簡略be現在'][數類]
    elif 助類 == 'be過':
        目標 = t['簡略be過去'][數類]
    elif 助類 == '完現':
        目標 = t['簡略完現在'][數類]
    elif 助類 == '完過':
        目標 = t['簡略完過去'][數類]
    elif 助類 == '一般現':
        目標 = t['簡略do現在'][數類]
    elif 助類 == '一般過':
        目標 = t['簡略do過去'][數類]
    else:
        return ([], '簡略倒裝目標助動無法唯一確定，拒答')
    合 = [字 for (字, _), x in zip(選, 低們) if x == 目標]
    return (合, f'簡略倒裝（{引詞}＋{助類}＋{數類}）→ {目標}')

def _判強調助動(左有效: list[str], 右: list[str], 低: str, 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if not 左有效 or not 右:
        return (None, '')
    跳 = set(t['跳過副詞'])
    右實 = [w for w in 右 if w.lower() not in 跳]
    if not 右實:
        return (None, '')
    r0 = 右實[0].lower()
    fr = _動形(r0)
    if not fr or '原' not in fr or '進' in fr or ('分' in fr):
        return (None, '')
    助原集 = set(t['疑問助動原形'])
    選集 = set(低們)
    if not 選集 <= set(t['簡略助動選項集']) or len(選集 & 助原集) < 2:
        return (None, '')
    數類, _, 主說 = _抽主詞數(左有效, 右)
    if 數類 is None:
        return ([], f'強調助動：{主說}')
    有過 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t['過去標記']))
    有現 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t['現在標記'] + t['現在時間標記']))
    if 有過:
        目標集 = {t['簡略do過去'][數類]}
        說 = f'強調助動（{主說}；過去時間＋原形 {右實[0]}）→ 過去助動'
    elif 有現:
        目標集 = {t['簡略do現在'][數類]}
        說 = f'強調助動（{主說}；現在時間＋原形 {右實[0]}）→ 現在助動'
    else:
        目標集 = {t['簡略do現在'][數類], t['簡略do過去'][數類]}
        說 = f'強調助動（{主說}；無時標＋原形 {右實[0]}）→ 依主謂一致過濾（若時態不唯一則拒）'
    合 = [字 for (字, _), x in zip(選, 低們) if x in 目標集]
    return (合, 說)

def _要的動形(左有效: list[str], 右: list[str], 句: str, 全題: str='', 選項全特徵: set | None=None, m: re.Match | None=None, 選低們: list[str] | None=None, 左原: str='', 右原: str='') -> tuple[set, str]:
    t = 表()
    願 = _判虛擬願望與該做時間(左原, 左有效, 右, ' ' + 句.lower() + ' ', 選項全特徵, 選低們, t)
    if 願 is not None:
        return 願
    彷 = _判彷彿與寧願虛擬(左原, 左有效, 右, 選項全特徵, t)
    if 彷 is not None:
        return 彷
    if m is not None and 選項全特徵:
        條 = _判條件句(句, m, 選低們 or [], 選項全特徵, t)
        if 條 is not None:
            return 條
    情完 = _判情態完成(全題, 句, 選項全特徵, t)
    if 情完 is not None:
        return 情完
    if 選項全特徵:
        虛 = _判虛擬語氣(左有效, 選低們 or [], 選項全特徵, t)
        if 虛 is not None:
            return 虛
    if not 左有效 and ',' in 右原 and 選項全特徵 and ('完成分詞' in 選項全特徵):
        return ({'完成分詞'}, '句首完成分詞構句（動作先於主句且主動）→ Having + Vpp')
    if 選項全特徵 and 選項全特徵 & {'進', '不定詞', '原', '分', '不定被', '否進', '否不定詞', '邏輯進', '否原'}:
        補 = _判動詞補語(左有效, 選項全特徵, t, 右=右, 選低們=選低們)
        if 補 is not None:
            return 補
    關集 = set(t['關係詞全集'])
    冠集 = set(t['冠詞前綴'])
    左基 = 左有效
    if 左原 and ',' in 左原:
        逗後 = _詞(左原.rsplit(',', 1)[-1])
        跳副 = set(t['跳過副詞'])
        kk = len(逗後)
        while kk and 逗後[kk - 1].lower() in 跳副:
            kk -= 1
        if kk >= 1:
            左基 = 逗後[:kk]
    主低 = [w.lower() for w in 左基]
    去關左 = 左基
    名句首 = set(t['缺口引導詞']) | set(t['完整引導詞']) | set(t['是否引導詞'])
    if len(左基) >= 3 and 主低[0] in 名句首:
        去關左 = 左基[:1]
    else:
        for idx, w in enumerate(主低):
            if idx >= 1 and w in 關集:
                去關左 = 左基[:idx]
                break
    if 去關左 is 左基:
        for idx, w in enumerate(主低):
            if idx >= 1 and w not in 冠集 and (w not in t['助動形表']):
                fw = _動形(w)
                if fw and fw & {'分', '進'} and _是已知實名詞(左基[idx - 1]):
                    去關左 = 左基[:idx]
                    break
    去關句 = ' '.join(去關左 + 右) if 去關左 is not 左有效 else 全題 or 句
    低 = ' ' + 去關句.lower() + ' '
    L_raw = 左有效[-1] if 左有效 else ''
    L = L_raw.lower() if L_raw else None
    非句中大寫名 = not (len(左有效) >= 2 and L_raw[:1].isupper())
    if 非句中大寫名 and (L in t['情態'] or L in t['接原形']):
        if L in t['情態'] and 選項全特徵 and ('原被' in 選項全特徵):
            if any((w.lower() in t['被動標記'] for w in 右)):
                return ({'原被'}, f'{L} … 被動標記 → 原形被動')
            if '原' in 選項全特徵:
                原們 = {_動詞原形(w) for w in 選低們 or [] if len(w.split()) == 1 and _動詞原形(w)}
                後介 = set(t['分詞後介詞'])
                及集 = set(t['及物動詞'])
                不及集 = set(t['不及物動詞'])
                if (not 右 or 右[0].lower() in 後介) and 原們 and all((x in 及集 and x not in 不及集 for x in 原們)):
                    return ({'原被'}, f'{L} 後及物動詞無直接受詞 → 原形被動')
                if 右 and 右[0].lower() not in 後介:
                    return ({'原'}, f'{L} 後接直接受詞 → 主動原形')
                return (set(), f'{L} 後主動與被動皆可能，拒答')
        return ({'原'}, f'{L} 後接原形')
    if L in t['完成助'] or L in t['完成分詞助']:
        return ({'分'}, f'{L} 後接過去分詞')
    if L in t['be助']:
        return _判be後分詞(L, 右, 低, 選項全特徵, 選低們, t)
    負倒 = _判否定倒裝主動(左原, 左有效, 右, 句, 低, 選項全特徵, 選低們, t)
    if 負倒 is not None:
        return 負倒
    直倒 = _判NotUntil倒裝主動(左原, 左有效, 右, 低, 選項全特徵, 選低們, t)
    if 直倒 is not None:
        return 直倒
    倒 = _檢疑問倒裝(左有效, 右, t, 左原=左原, 句=句, 低=低, 選項全特徵=選項全特徵, 選低們=選低們)
    if 倒 is not None:
        return 倒
    if 選項全特徵 and '將' in 選項全特徵 and 選項全特徵 & {'原', '三', '非三', '現我', '系我', '系三', '系非三'}:
        全句低 = ' ' + 句.lower() + ' '
        有他句未來 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 全句低) for w in t['未來情態']))
        if 有他句未來:
            子左詞 = [w.lower() for w in (_詞(左原.rsplit(',', 1)[-1]) if 左原 and ',' in 左原 else 左有效)]
            是時條子句 = False
            if 子左詞 and 子左詞[0] in t['時間條件代未來連詞']:
                是時條子句 = True
            else:
                for 雙連 in t['時間條件雙詞連詞']:
                    kL = len(雙連)
                    for idx_c in range(len(子左詞) - kL):
                        if 子左詞[idx_c:idx_c + kL] == 雙連:
                            是時條子句 = True
                            break
                    if 是時條子句:
                        break
                if not 是時條子句:
                    for 單連 in t['時間條件代未來連詞']:
                        if 單連 in 子左詞[:-1]:
                            是時條子句 = True
                            break
            if 是時條子句:
                子主段 = 子左詞
                for 雙連 in t['時間條件雙詞連詞']:
                    kL = len(雙連)
                    for idx_c in range(len(子主段) - kL - 1, -1, -1):
                        if 子主段[idx_c:idx_c + kL] == 雙連:
                            子主段 = 子主段[idx_c + kL:]
                            break
                for idx_c in range(len(子主段) - 2, -1, -1):
                    if 子主段[idx_c] in t['時間條件代未來連詞']:
                        子主段 = 子主段[idx_c + 1:]
                        break
                數類, _, 主說 = _抽主詞數(子主段, 右)
                if 數類 == '三':
                    return ({'三', '系三'}, f'時間／條件副詞子句現在式代未來（{主說}）→ 第三人稱單數現在式')
                if 數類 == '我':
                    return ({'現我', '原', '系我'}, f'時間／條件副詞子句現在式代未來（{主說}）→ 第一人稱現在式')
                if 數類 == '非三':
                    return ({'非三', '原', '系非三'}, f'時間／條件副詞子句現在式代未來（{主說}）→ 非三單現在式')
    if 選項全特徵:
        獨分 = _判獨立分詞(左原, 右原, 左有效, 右, 選低們 or [], 選項全特徵, t)
        if 獨分 is not None:
            return 獨分
        後分 = _判後位分詞(左有效, 右, 選低們 or [], 選項全特徵, t)
        if 後分 is not None:
            return 後分
    if 選項全特徵:
        地倒 = _判地點倒裝主動(左原, 左有效, 右, 低, 選項全特徵, t)
        if 地倒 is not None:
            return 地倒
    主用左 = 左有效
    if 左原 and ',' in 左原:
        逗後詞 = _詞(左原.rsplit(',', 1)[-1])
        跳副 = set(t['跳過副詞'])
        kk = len(逗後詞)
        while kk and 逗後詞[kk - 1].lower() in 跳副:
            kk -= 1
        if kk >= 1:
            主用左 = 逗後詞[:kk]
    數類, 主, 主說 = _抽主詞數(主用左, 右)
    if 數類 is None:
        return (set(), 主說)
    三 = 數類 == '三'
    我 = 數類 == '我'

    def 有(k):
        return any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t[k]))
    被動特徵集 = {'現被我', '現被三', '現被非三', '過被單', '過被複', '將被動', '情態被動'}
    if any((w.lower() in t['被動標記'] for w in 右)) and 選項全特徵 and 選項全特徵 & 被動特徵集:
        if 有('過去標記'):
            return ({'過被單'} if 三 or 我 else {'過被複'}, f'{主說}；過去時間＋被動 → 過去被動')
        if _有未來時間(低, t):
            return ({'將被動'}, f'{主說}；未來時間＋被動 → 未來被動')
        if 有('現在標記'):
            return ({'現被我'} if 我 else {'現被三'} if 三 else {'現被非三'}, f'{主說}；現在習慣＋被動 → 現在被動')
        現被 = '現被我' if 我 else '現被三' if 三 else '現被非三'
        過被 = '過被單' if 三 or 我 else '過被複'
        return ({現被, 過被}, f'{主說}；被動無時標 → 依主謂一致過濾（若時態不唯一則拒）')
    全低 = ' ' + (全題 or 句).lower() + ' '
    if 選項全特徵 and '過完進' in 選項全特徵:
        全詞 = [w.lower() for w in _詞(全題 or 句)]
        有時長 = False
        for ii in range(len(全詞) - 1):
            if 全詞[ii] in t['持續時間前導'] and any((u in t['持續時間單位'] for u in 全詞[ii + 1:ii + 4])):
                有時長 = True
                break
        有過連 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 全低) for w in t['過去完成進行連詞']))
        if 有時長 and 有過連:
            右詞低 = [w.lower() for w in 右]
            前詞低 = [w.lower() for w in _詞(左原.split(',', 1)[0])] if ',' in 左原 else []
            有他過動 = any((_動形(w) & {'過', '過單', '過複'} and (not _動形(w) & {'三', '非三', '現我'}) for w in 右詞低 + 前詞低))
            if 有他過動:
                return ({'過完進'}, f'{主說}；過去時間點前持續動作（持續時長＋過去從句）→ 過去完成進行式')
    if 選項全特徵 and '將完成' in 選項全特徵:
        有未完標 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 全低) for w in t['未來完成標記']))
        if not 有未完標 and ',' in 左原:
            前句低 = ' ' + 左原.split(',', 1)[0].lower() + ' '
            if any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 前句低) for w in t['未來時間前導'])):
                前詞們 = [w.lower() for w in _詞(左原.split(',', 1)[0])]
                if _有未來時間(前句低, t) or any((_動形(w) & {'三', '非三', '現我'} and (not _動形(w) & {'過', '過單', '過複'}) for w in 前詞們[3:])):
                    有未完標 = True
        if 有未完標:
            return ({'將完成'}, f'{主說}；未來完成時間標記 → 未來完成式')
    if 選項全特徵 and '過完成' in 選項全特徵 and (',' in 左原):
        前句低 = ' ' + 左原.split(',', 1)[0].lower() + ' '
        if any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 前句低) for w in t['過去完成引導'])):
            前詞們 = [w.lower() for w in _詞(左原.split(',', 1)[0])]
            有前過動 = any((_動形(w) & {'過', '過單', '過複'} and (not _動形(w) & {'三', '非三', '現我'}) for w in 前詞們[1:]))
            if 有前過動:
                return ({'過完成'}, f'{主說}；前置過去時間從句 → 過去完成式')
    if 有('過去標記'):
        過集 = {'過單', '過進行三'} if 三 or 我 else {'過複', '過進行'}
        return (過集, f'{主說}；有過去時間 → 過去式')
    if _有未來時間(低, t):
        return ({'將'}, '有未來時間 → 未來式')
    if 有('進行標記'):
        return ({'進行我', '系我'} if 我 else {'進行三', '系三'} if 三 else {'進行', '系非三'}, f'{主說}；有進行標記 → 進行式或系動詞')
    if 有('完成標記'):
        return ({'完成三' if 三 else '完成'}, f'{主說}；有強制完成標記 → 現在完成')
    if 有('可選完成標記') and 選項全特徵 and 選項全特徵 & {'完成', '完成三'}:
        return ({'完成三' if 三 else '完成'}, f'{主說}；有完成標記且選項含完成式 → 現在完成')
    現 = {'現我'} if 我 else {'三'} if 三 else {'非三'}
    if 有('現在標記'):
        return (現, f'{主說}；有現在習慣標記 → 現在式')
    過集 = {'過單'} if 三 or 我 else {'過複'}
    return (現 | 過集, f'{主說}；無時間標記 → 依主謂一致過濾（若時態不唯一則拒）')

def _比形(o: str, 全部選項: list[str]) -> str | None:
    t = 表()
    尾 = t['比較詞尾']
    比尾, 比變, 最尾, 最變 = (尾['比'], 尾['比變'], 尾['最'], 尾['最變'])
    s = o.lower()
    ws = s.split()
    不規原 = set(t['比較不規則'].keys())
    單字們 = {x.lower() for x in 全部選項 if len(x.split()) == 1}
    if len(ws) == 2 and ws[0] in t['比較詞']:
        根 = ws[1]
        if 根 in 不規原 or 根 + 比尾 in 單字們 or 根[:-1] + 比變 in 單字們:
            return None
        return '比'
    if len(ws) == 2 and ws[0] in t['最高詞']:
        根 = ws[1]
        if 根 in 不規原 or 根 + 最尾 in 單字們 or 根[:-1] + 最變 in 單字們:
            return None
        return '最'
    if len(ws) != 1:
        return None
    if len(s) > 3 and s.endswith(t['副詞尾']) and (s[:-2] in 單字們):
        return None
    for 原, (比, 最) in t['比較不規則'].items():
        if s == 比:
            return '比'
        if s == 最:
            return '最'
        if s == 原:
            return '原'
    if s.endswith(最尾) and len(s) > len(最尾) + 1:
        根 = s[:-len(最尾)]
        if len(根) >= 7 and any((x.lower() in (f'{c} {根}' for c in t['比較詞'] + t['最高詞']) for x in 全部選項)):
            return None
        return '最'
    if s.endswith(比尾) and len(s) > len(比尾) + 1:
        根 = s[:-len(比尾)]
        if len(根) >= 7 and any((x.lower() in (f'{c} {根}' for c in t['比較詞'] + t['最高詞']) for x in 全部選項)):
            return None
        return '比'
    return '原'

def _判時間介系詞(右: list[str], t: dict) -> tuple[str | None, str]:
    if not 右:
        return (None, '空格後無時間片語')
    介 = t['時間介系詞']
    r0 = 右[0].lower()
    r1 = 右[1].lower() if len(右) > 1 else ''
    if re.fullmatch('\\d{1,2}:\\d{2}', r0) or r0 in t['at時間詞'] or (re.fullmatch('\\d{1,2}', r0) and r1 in t['at鐘點後綴']):
        return (介['點'], f"時刻／時點 {右[0]} → {介['點']}")
    if r0 in t['on星期詞']:
        return (介['日'], f"星期／日期 {右[0]} → {介['日']}")
    if r0 in t['in月份詞'] and re.fullmatch('\\d{1,2}', r1):
        return (介['日'], f"具體日期 {右[0]} {右[1]} → {介['日']}")
    if r0 in t['in月份詞'] or r0 in t['in季節詞'] or re.fullmatch('(?:19|20)\\d{2}', r0):
        return (介['段'], f"月份／季節／年份 {右[0]} → {介['段']}")
    if r0 in t['冠詞前綴'] and r1 in t['in時段詞']:
        return (介['段'], f"時段片語 {右[0]} {右[1]} → {介['段']}")
    return (None, f'讀不出時間片語 {r0} 的介系詞')

def _判反身目標(左: list[str], t: dict, 左原: str='') -> tuple[str | None, str]:
    候選段 = []
    引集 = set(t['從句引導詞'])
    左低 = [w.lower() for w in 左]
    for i in range(len(左低) - 1, 0, -1):
        if 左低[i] in 引集 and i + 1 < len(左):
            候選段.append(左[i + 1:])
            break
    if 左原 and ',' in 左原:
        子左 = _詞(左原.rsplit(',', 1)[-1])
        if 子左:
            候選段.append(子左)
    候選段.append(左)
    import 詞形
    for 段 in 候選段:
        主段 = _剝句首時間(段)
        if not 主段:
            continue
        段低 = [w.lower() for w in 主段]
        if len(段低) >= 5 and 段低[:2] == t['否定直到雙詞']:
            全倒助 = set(t['疑問助動原形']) | set(t['情態']) | set(t['be助']) | set(t['完成助'])
            for idx in range(2, len(段低) - 1):
                if 段低[idx] in 全倒助:
                    主段 = 主段[idx + 1:]
                    break
        前長 = _否定倒裝前綴長([w.lower() for w in 主段], t)
        if 前長 and len(主段) > 前長:
            主段 = 主段[前長:]
        問首助 = set(t['疑問助動原形']) | set(t['情態']) | set(t['be助']) | set(t['完成助'])
        if len(主段) >= 2 and 主段[0].lower() in 問首助:
            主段 = 主段[1:]
        for w in 主段[:3]:
            wl = w.lower()
            if wl in t['冠詞前綴']:
                continue
            if wl in t['反身對應']:
                return (t['反身對應'][wl], f"主詞 {w} → {t['反身對應'][wl]}")
            幹 = 詞形.幹(wl)
            if 幹 and 幹 != wl and _是已知實名詞(wl):
                return (t['反身複數'], f"複數主詞 {w} → {t['反身複數']}")
            if 幹 and 幹 in t['反身對應']:
                return (t['反身對應'][幹], f"主詞 {w} → {t['反身對應'][幹]}")
            break
    首詞 = 候選段[0][0] if 候選段 and 候選段[0] else ''
    return (None, f'讀不出主詞 {首詞} 的反身代名詞')

def _判關聯連詞(左原: str, 右原: str, 低們: list[str], t: dict) -> tuple[str | None, str]:
    左低文 = ' ' + 左原.lower() + ' '
    右低文 = ' ' + 右原.lower() + ' '
    右詞 = [w.lower() for w in _詞(右原)]
    中 = []
    for 組 in t['關聯連詞組']:
        前, 後 = (組['前'], 組['後'])
        if re.search('(?<![a-z])' + re.escape(前) + '(?![a-z])', 左低文):
            if 後 in 低們:
                中.append((後, f'前面有 {前} → 配對 {後}'))
            else:
                後詞 = 後.split()
                if len(後詞) == 2 and 右詞 and (右詞[0] == 後詞[1]) and (後詞[0] in 低們):
                    中.append((後詞[0], f'前面有 {前} 且後面已有 {後詞[1]} → 配對 {後詞[0]}'))
        if re.search('(?<![a-z])' + re.escape(後) + '(?![a-z])', 右低文):
            if 前 in 低們:
                中.append((前, f'後面有 {後} → 配對 {前}'))
    唯一 = {(x, y) for x, y in 中}
    if len(唯一) == 1:
        return next(iter(唯一))
    return (None, '讀不出唯一的關聯連詞配對')

def _判附加問句(左原: str, 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    正轉負 = t['附加問正轉負']
    負轉正 = t['附加問負轉正']
    代集 = set(t['附加問代詞集'])
    所有助 = set(正轉負.keys()) | set(負轉正.keys())
    拆選 = [x.split() for x in 低們]
    模式 = ''
    if all((len(ws) == 2 and ws[0] in 所有助 and (ws[1] in 代集) for ws in 拆選)):
        模式 = '雙詞'
    elif ',' in 左原 and (not _詞(左原.rsplit(',', 1)[1])) and (len(右) == 1) and (右[0].lower() in 代集) and all((len(ws) == 1 and ws[0] in 所有助 for ws in 拆選)):
        模式 = '單助'
    elif ',' in 左原 and all((len(ws) == 1 and ws[0] in 代集 for ws in 拆選)):
        逗後 = _詞(左原.rsplit(',', 1)[1])
        if len(逗後) == 1 and 逗後[0].lower() in 所有助:
            模式 = '單代'
    if not 模式:
        return (None, '')
    if ',' not in 左原:
        return ([], '附加問句空格前缺少逗號分隔')
    主句原 = 左原.rsplit(',', 1)[0]
    左詞 = _剝句首時間(_詞(主句原))
    if len(左詞) < 2:
        return ([], '附加問句主句過短')
    import 詞形
    代對 = t['附加問代詞對應']
    冠集 = set(t['冠詞前綴'])
    要代詞: str | None = None
    主尾 = 1
    w0l = 左詞[0].lower()
    if w0l in 冠集 and len(左詞) >= 3:
        主尾 = 2
        w1l = 左詞[1].lower()
        if w1l in 代對:
            要代詞 = 代對[w1l]
        else:
            幹 = 詞形.幹(w1l)
            if 幹 and 幹 != w1l and _是已知實名詞(w1l):
                要代詞 = t['附加問代詞預設複']
            elif w1l in t['物先行詞'] or w1l in t['地點先行詞'] or w1l in t['不可數名詞']:
                要代詞 = 代對.get(next(iter(t['物先行詞'])), '')
    elif w0l in 代對:
        要代詞 = 代對[w0l]
    else:
        幹 = 詞形.幹(w0l)
        if 幹 and 幹 != w0l and _是已知實名詞(w0l):
            要代詞 = t['附加問代詞預設複']
    選代集 = {ws[1] for ws in 拆選} if 模式 == '雙詞' else {右[0].lower()} if 模式 == '單助' else {ws[0] for ws in 拆選}
    if 要代詞 is None:
        if len(選代集) == 1:
            要代詞 = next(iter(選代集))
        else:
            return ([], f'附加問句主詞 {左詞[主尾 - 1]} 性別／代詞不明，拒答')
    述詞 = 左詞[主尾:]
    述低 = [w.lower() for w in 述詞]
    否副 = set(t['否定副詞'])
    是負 = any((w in 負轉正 or w in 否副 for w in 述低)) or w0l in 否副
    跳 = set(t['跳過副詞']) | 否副
    v_idx = 0
    while v_idx < len(述低) and 述低[v_idx] in 跳:
        v_idx += 1
    if v_idx + 1 < len(述低) and 述低[v_idx] not in 負轉正 and (述低[v_idx] not in 正轉負):
        fv_cur = _動形(述低[v_idx])
        fv_nxt = _動形(述低[v_idx + 1])
        if not fv_cur & {'三', '過', '過單', '過複'} and (述低[v_idx + 1] in 負轉正 or 述低[v_idx + 1] in 正轉負 or fv_nxt & {'三', '過', '過單', '過複'}):
            v_idx += 1
    if v_idx >= len(述低):
        return ([], '附加問句主句找不到動詞')
    v0 = 述低[v_idx]
    要助: str | None = None
    if v0 in 負轉正:
        要助 = 負轉正[v0]
    elif v0 in 正轉負:
        if v0 in t['完成助']:
            nxt = v_idx + 1
            while nxt < len(述低) and 述低[nxt] in 跳:
                nxt += 1
            if nxt < len(述低) and '分' in _動形(述低[nxt]):
                要助 = v0 if 是負 else 正轉負[v0]
            else:
                數類, _, _ = _抽主詞數(左詞[:主尾], [])
                對表 = t['附加問助動映射']
                基 = 對表['過'] if v0 in t['過去完成助'] else 對表['三'] if 數類 == '三' else 對表['非三']
                候 = 基 if 是負 else 正轉負[基]
                英候 = v0 if 是負 else 正轉負[v0]
                if {候, 英候} <= {ws[0] for ws in 拆選}:
                    return ([], '實義 have 附加問句存在英美變體，拒答')
                要助 = 候
        else:
            要助 = v0 if 是負 else 正轉負[v0]
    else:
        fv = _動形(v0)
        數類, _, _ = _抽主詞數(左詞[:主尾], [])
        if not fv or 數類 is None:
            return ([], f'附加問句讀不出動詞 {v0} 的時態')
        現合 = '三' in fv if 數類 == '三' else '原' in fv
        過合 = '過' in fv
        if 現合 and 過合:
            return ([], f'動詞 {v0} 現在與過去同形，附加問句時態歧義，拒答')
        對表 = t['附加問助動映射']
        if 現合:
            基 = 對表['三'] if 數類 == '三' else 對表['非三']
        elif 過合:
            基 = 對表['過']
        else:
            return ([], f'附加問句讀不出動詞 {v0} 的時態')
        要助 = 基 if 是負 else 正轉負[基]
    if 模式 == '單助':
        目標 = 要助
    elif 模式 == '單代':
        目標 = 要代詞
    else:
        目標 = f'{要助} {要代詞}'
    合 = [字 for (字, _), x in zip(選, 低們) if x == 目標]
    return (合, f"附加問句（{('否定→肯定' if 是負 else '肯定→否定')}；目標 {目標}）")

def _判關係詞(左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict, 左原: str='') -> tuple[list, str]:
    if 左原 and 左原.rstrip().endswith(','):
        先行 = 左低[-1] if 左低 else ''
        import 詞形
        先幹 = 詞形.幹(先行) or 先行
        人全 = set(t['人先行詞'])
        物全 = set(t['物先行詞']) | set(t['地點先行詞']) | set(t['時間先行詞'])
        頭銜集 = set(t.get('人名頭銜', []))
        是頭銜人 = len(左低) >= 2 and 左低[-2] in 頭銜集
        if 先行 in 人全 or 先幹 in 人全 or 是頭銜人:
            允 = set(t['非限定人關係詞'])
            return ([字 for (字, _), x in zip(選, 低們) if x in 允], f'非限定關係子句（人先行詞 {先行}，逗號後禁用 that）→ who')
        if 先行 in 物全 or 先幹 in 物全:
            允 = set(t['非限定物關係詞'])
            return ([字 for (字, _), x in zip(選, 低們) if x in 允], f'非限定關係子句（物先行詞 {先行}，逗號後禁用 that）→ which')
        左含動 = len(左低) >= 3 and any((_動形(w) & {'三', '過', '過單', '過複', '系三', '系非三', '原'} or w in set(t['情態']) | set(t['be助']) | set(t['完成助']) for w in 左低))
        if 左含動 and 右 and (_動形(右[0].lower()) & {'三', '過', '過單', '過複', '系三', '系非三'} or 右[0].lower() in set(t['情態']) | set(t['be助']) | set(t['完成助'])):
            允 = set(t['非限定物關係詞'])
            return ([字 for (字, _), x in zip(選, 低們) if x in 允], '非限定關係子句（整句先行詞接動詞，逗號後禁用 that）→ which')
        return ([], f'非限定關係子句讀不出先行詞 {先行} 類型')
    先行 = 左低[-1] if 左低 else ''
    import 詞形
    先幹 = 詞形.幹(先行) or 先行
    所有關 = set(t['所有格關係詞'])
    if set(低們) & 所有關 and 先行 and (先行 not in t['介系詞']) and (len(右) >= 2):
        r0, r1 = (右[0].lower(), 右[1].lower())
        fr1 = _動形(r1)
        r1動 = bool(fr1 & {'三', '過', '過單', '過複', '原', '系三', '系非三'} or r1 in t['be助'] or r1 in t['情態'] or (r1 in t['完成助']))
        if r0 not in t['主格含同形代詞'] and r0 not in t['冠詞前綴'] and (r0 not in t['介系詞']) and (r0 not in t['be助']) and (r0 not in t['情態']) and r1動:
            return ([字 for (字, _), x in zip(選, 低們) if x in 所有關], f'空格後接名詞 {右[0]}＋動詞 {右[1]} 表所屬關係 → whose')
    if 先行 in t['介系詞']:
        人全 = set(t['人先行詞'])
        物全 = set(t['物先行詞']) | set(t['地點先行詞']) | set(t['時間先行詞'])
        前類 = None
        for w in reversed(左低[:-1]):
            wg = 詞形.幹(w) or w
            if w in 人全 or wg in 人全:
                前類 = '人'
                break
            if w in 物全 or wg in 物全:
                前類 = '物'
                break
        if 前類 == '人':
            允 = set(t['介後人關係詞'])
            return ([字 for (字, _), x in zip(選, 低們) if x in 允], f'介系詞 {先行} 後接人關係詞')
        if 前類 == '物':
            允 = set(t['介後物關係詞'])
            return ([字 for (字, _), x in zip(選, 低們) if x in 允], f'介系詞 {先行} 後接物關係詞')
        return ([], f'介系詞 {先行} 前讀不出先行詞類型')
    r0 = 右[0].lower() if 右 else ''
    r0_raw = 右[0] if 右 else ''
    右名動 = bool(len(右) >= 2 and _是已知實名詞(r0) and _動形(右[1]))
    右接主詞 = bool(r0 and (r0 in t['關係子句主詞開頭'] or r0_raw[:1].isupper() or 右名動))
    右次有限動 = bool(len(右) >= 2 and _動形(右[1]) & {'三', '過', '過單', '過複', '系三', '系非三'})
    右名或動名 = _是已知實名詞(r0) or (右次有限動 and '進' in _動形(r0))
    右接裸名 = bool(r0 and r0 not in t['關係子句主詞開頭'] and (not r0_raw[:1].isupper()) and 右名或動名 and (not _動形(r0) - {'原', '非三', '現我'} or 右次有限動))
    if 右接裸名 and set(低們) & set(t['所有格關係詞']):
        if 先行 in t['人先行詞'] or 先幹 in t['人先行詞'] or 先行 in t['物先行詞'] or (先幹 in t['物先行詞']):
            允 = set(t['所有格關係詞'])
            return ([字 for (字, _), x in zip(選, 低們) if x in 允], f'先行詞 {先行} 後接被修飾名詞 {r0} → 所有格關係詞')
    if 右接主詞 and (先行 in t['地點先行詞'] or 先幹 in t['地點先行詞']) and set(低們) & set(t['地點關係詞']):
        允 = set(t['地點關係詞'])
        return ([字 for (字, _), x in zip(選, 低們) if x in 允], f'地點先行詞 {先行} 且子句以主詞 {r0} 開頭 → 地點關係副詞')
    if 右接主詞 and (先行 in t['時間先行詞'] or 先幹 in t['時間先行詞']) and set(低們) & set(t['時間關係詞']):
        允 = set(t['時間關係詞'])
        return ([字 for (字, _), x in zip(選, 低們) if x in 允], f'時間先行詞 {先行} 且子句以主詞 {r0} 開頭 → 時間關係副詞')
    if 先行 in t['人先行詞'] or 先幹 in t['人先行詞']:
        允 = set(t['人關係詞'])
        return ([字 for (字, _), x in zip(選, 低們) if x in 允], f"先行詞 {先行} 為人 → 允許 {'/'.join(sorted(允))}")
    物全 = set(t['物先行詞']) | set(t['地點先行詞']) | set(t['時間先行詞'])
    if 先行 in 物全 or 先幹 in 物全:
        允 = set(t['物關係詞'])
        return ([字 for (字, _), x in zip(選, 低們) if x in 允], f"先行詞 {先行} 為物 → 允許 {'/'.join(sorted(允))}")
    return ([], f'讀不出先行詞 {先行} 的類型')

def _判分裂強調句(左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if len(左低) < 3 or len(左低) > 10:
        return (None, '')
    if 左低[0] not in t['分裂引導詞'] or 左低[1] not in t['分裂系動詞']:
        return (None, '')
    if not set(低們) <= set(t['分裂選項集']):
        return (None, '')
    焦點 = 左低[2:]
    import 詞形
    主連 = set(t['分裂主連詞'])
    人連 = set(t['分裂人連詞'])
    物連 = set(t['分裂物干擾連詞'])
    是介片 = 焦點[0] in t['介系詞']
    是時點 = 焦點[-1] in t['過去標記'] or 焦點[-1] in t['直到過去提示'] or 焦點[-1] in t['直到未來提示'] or (焦點[-1] in t['on星期詞']) or (焦點[-1] in t['in月份詞']) or (焦點[-1] in t['at時間詞']) or bool(re.fullmatch('(?:19|20)\\d{2}', 焦點[-1]))
    是直到 = len(焦點) >= 2 and 焦點[:2] == t['否定直到雙詞']
    if 是介片 or 是時點 or 是直到:
        合 = [字 for (字, _), x in zip(選, 低們) if x in 主連]
        return (合, f"分裂強調句（介詞／時間焦點 {' '.join(焦點)}）→ that")
    尾 = 焦點[-1]
    尾幹 = 詞形.幹(尾) or 尾
    人全 = set(t['人先行詞']) | set(t['主格代名詞']) - set(t['分裂引導詞'])
    if 尾 in 人全 or 尾幹 in 人全:
        允 = 主連 | 人連
        合 = [字 for (字, _), x in zip(選, 低們) if x in 允]
        return (合, f'分裂強調句（人焦點 {尾} → 允許 that/who，並存必拒）')
    物全 = set(t['物先行詞']) | set(t['地點先行詞']) | set(t['時間先行詞']) | set(t['不可數名詞'])
    if 尾 in 物全 or 尾幹 in 物全:
        允 = 主連 | 物連
        合 = [字 for (字, _), x in zip(選, 低們) if x in 允]
        return (合, f'分裂強調句（物焦點 {尾} → 允許 that/which，並存必拒）')
    if set(低們) & 主連 and (not set(低們) & 物連):
        合 = [字 for (字, _), x in zip(選, 低們) if x in 主連]
        return (合, f'分裂強調句（非人焦點 {尾}，無 which 競爭）→ that')
    return (None, '')

def _判名詞子句(左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if not set(低們) <= set(t['名詞子句選項集']) or len(set(低們) & set(t['名詞子句核心'])) < 2:
        return (None, '')
    if not 右:
        return (None, '')
    右低 = [w.lower() for w in 右]
    是句首 = len(左低) == 0
    左末 = 左低[-1] if 左低 else ''
    左原動 = _動詞原形(左末) if 左末 else ''
    在介後 = bool(左末 and 左末 in t['介系詞'])
    在名動後 = bool(左末 and (左原動 in t['名詞子句動詞'] or 左末 in t['be助'] or 左末 in t['不確定表語']))
    if not (是句首 or 在介後 or 在名動後):
        return (None, '')
    是否詞 = set(t['是否引導詞'])
    條是詞 = set(t['條件是否詞'])
    缺口詞 = set(t['缺口引導詞'])
    完整詞 = set(t['完整引導詞'])
    配尾 = t['是否配對尾']
    有配尾 = any((右低[i:i + 2] == 配尾 for i in range(len(右低) - 1)))
    有不確定 = any((w in t['不確定表語'] for w in 右低))
    選含是否 = bool(set(低們) & 是否詞)
    if 選含是否 and (在介後 or 右低[:2] == 配尾 or (是句首 and (有配尾 or 有不確定)) or (在名動後 and 有配尾)):
        合 = [字 for (字, _), x in zip(選, 低們) if x in 是否詞]
        return (合, '名詞子句表是否（介詞後／句首／or not）→ whether')
    if 在名動後 and set(低們) & 是否詞 and set(低們) & 條是詞:
        return ([], '受詞名詞子句 if 與 whether 兩者皆合法，拒答')
    if not (set(低們) & 缺口詞 or set(低們) & 完整詞):
        return (None, '')
    限定前綴 = set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定'])
    非受集 = set(t['分詞後介詞']) | set(t['被動後時間副詞']) | set(t['未來次詞前']) | set(t['跳過副詞']) | {w for k in ('過去標記', '現在標記', '未來標記', '進行標記') for w in t[k] if ' ' not in w}
    f0 = _動形(右低[0])
    if 右低[0] not in t['主格代名詞'] and 右低[0] not in 限定前綴 and (f0 & {'三', '過', '過單', '過複', '系三', '系非三'} or 右低[0] in t['情態']):
        合 = [字 for (字, _), x in zip(選, 低們) if x in 缺口詞]
        return (合, f'名詞子句缺少主詞（{右[0]} 前無主詞）→ what')
    v_pos = -1
    主起 = 2 if 右低[0] in 限定前綴 and len(右低) >= 3 else 1
    跳 = set(t['跳過副詞']) | set(t['情態']) | set(t['完成助']) | set(t['疑問助動原形'])
    idx = 主起
    while idx < len(右低) and 右低[idx] in 跳:
        idx += 1
    if idx < len(右低):
        v_pos = idx
    if v_pos < 0:
        return (None, '')
    v_tok = 右低[v_pos]
    if v_tok in t['be助']:
        if v_pos + 1 < len(右低):
            合 = [字 for (字, _), x in zip(選, 低們) if x in 完整詞]
            return (合, '名詞子句結構完整（主詞＋be＋表語）→ that')
        return ([], '名詞子句 be 後缺語境，拒答')
    原v = _動詞原形(v_tok)
    if not 原v or not _是已知實詞(原v):
        return ([], f'名詞子句動詞 {v_tok} 非已知實詞，拒答')
    及集 = set(t['及物動詞'])
    不及集 = set(t['不及物動詞'])
    後 = 右低[v_pos + 1:]
    後有直受 = False
    if 後:
        h0 = 後[0]
        if h0 not in 非受集 and (not _是副詞(h0)):
            if h0 in 限定前綴 or h0 in t['受格代名詞'] or re.fullmatch('\\d+(?:\\.\\d+)?', h0):
                後有直受 = True
            elif _是已知實名詞(h0) and (not _動形(h0) & {'三', '過', '過單', '過複', '系三', '系非三'}):
                後有直受 = True
    if 原v in 及集 and 原v not in 不及集 and (not 後有直受):
        合 = [字 for (字, _), x in zip(選, 低們) if x in 缺口詞]
        return (合, f'名詞子句及物動詞 {v_tok} 缺少直接受詞 → what')
    if 後有直受 or 原v in 不及集:
        合 = [字 for (字, _), x in zip(選, 低們) if x in 完整詞]
        return (合, f'名詞子句結構完整（動詞 {v_tok}）→ that')
    return ([], f'名詞子句 {v_tok} 缺口狀態不明，拒答')

def _判雙重比較(左原: str, 右原: str, 左低: list[str], 右: list[str], t: dict) -> bool:
    if not 左低 or 左低[-1] not in t['最高級前']:
        return False
    最前 = set(t['最高級前'])
    比詞 = set(t['比較詞'])
    if ',' in 右原:
        逗後 = [w.lower() for w in _詞(右原.split(',', 1)[1])]
        if len(逗後) >= 2 and 逗後[0] in 最前:
            c = 逗後[1]
            if c in 比詞 or _比形(c, [c]) == '比':
                return True
    if ',' in 左原:
        前句 = [w.lower() for w in _詞(左原.rsplit(',', 1)[0])]
        for i in range(len(前句) - 1):
            if 前句[i] in 最前:
                c = 前句[i + 1]
                if c in 比詞 or _比形(c, [c]) == '比':
                    return True
    return False

def _判讓步因果(左原: str, 右原: str, 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    讓連 = set(t['讓步連詞'])
    讓介 = set(t['讓步介詞'])
    因連 = set(t['因果連詞'])
    因介 = set(t['因果介詞'])
    全集 = set(t['讓步因果選項集'])
    選集 = set(低們)
    if not 選集 <= 全集:
        return (None, '')
    有讓對 = bool(選集 & 讓連 and 選集 & 讓介)
    有因對 = bool(選集 & 因連 and 選集 & 因介)
    if not (有讓對 or 有因對):
        return (None, '')
    右段 = _詞(右原.split(',', 1)[0]) if ',' in 右原 else _詞(右原)
    if not 右段:
        return ([], '讓步／因果空格後無內容')
    右低 = [w.lower() for w in 右段]
    助集 = set(t['情態']) | set(t['be助']) | set(t['完成助']) | set(t['疑問助動原形'])
    限定集 = {'三', '過', '過單', '過複', '系我', '系三', '系非三'}
    冠前 = set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定']) | set(t['介系詞'])
    是子句 = False
    if 右低[0] in t['主格代名詞']:
        是子句 = True
    else:
        for idx, w in enumerate(右低):
            if idx == 0:
                continue
            if w in 助集:
                是子句 = True
                break
            fw = _動形(w)
            if not fw or w in 冠前:
                continue
            if '分' in fw and idx >= 2 and (右低[idx - 2] in 冠前 or re.fullmatch('\\d+(?:\\.\\d+)?', 右低[idx - 2])) and _是已知實名詞(右低[idx - 1]):
                原w = _動詞原形(w)
                if 原w in t['及物動詞'] and 原w not in t['不及物動詞']:
                    後w = 右低[idx + 1:]
                    if not 後w or 後w[0] in t['被動後時間副詞'] or 後w[0] in t['過去標記'] or (後w[0] in t['分詞後介詞']) or _是副詞(後w[0]):
                        continue
            if fw & 限定集 and (not _是已知實名詞(w) or (idx + 1 < len(右低) and 右低[idx + 1] in 冠前 | set(t['受格代名詞']))):
                是子句 = True
                break
            if '原' in fw and idx >= 1 and (not _是已知實名詞(w)) and (w not in t['介系詞']):
                if 右低[0] in 冠前 and 右低[0] not in t['冠詞'] and (右低[0] not in t['單數限定']) and (idx >= 2):
                    是子句 = True
                    break
    if 有讓對 and 有因對:
        return ([], '選項同時含讓步與因果，需語義判斷，拒答')
    if 有讓對:
        允 = 讓連 if 是子句 else 讓介
        合 = [字 for (字, _), x in zip(選, 低們) if x in 允]
        return (合, f"讓步結構（右側為{('完整子句 → 連詞' if 是子句 else '名詞片語 → 介詞')}）")
    允 = 因連 if 是子句 else 因介
    合 = [字 for (字, _), x in zip(選, 低們) if x in 允]
    return (合, f"因果結構（右側為{('完整子句 → 連詞' if 是子句 else '名詞片語 → 介詞')}）")

def _判程度結果(右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    so集 = set(t['程度so詞'])
    such集 = set(t['程度such詞'])
    if not set(低們) <= set(t['程度選項集']) or not (set(低們) & so集 and set(低們) & such集):
        return (None, '')
    右低 = [w.lower() for w in 右]
    引 = set(t['程度結果引導'])
    that位 = -1
    for i, w in enumerate(右低[:6]):
        if w in 引:
            that位 = i
            break
    if that位 < 1:
        return (None, '')
    夾 = 右低[:that位]
    if 夾[0] in t['量詞so前']:
        return ([字 for (字, _), x in zip(選, 低們) if x in so集], f'程度結果句（{夾[0]} 前）→ so')
    if 夾[0] in t['冠詞']:
        return ([字 for (字, _), x in zip(選, 低們) if x in such集], f'程度結果句（不定冠詞 {夾[0]} 前）→ such')
    if len(夾) == 1:
        import 詞形
        g = 詞形.幹(夾[0])
        if 夾[0] in t['不可數名詞'] or (g and g != 夾[0] and _是已知實名詞(夾[0])):
            return ([字 for (字, _), x in zip(選, 低們) if x in such集], f'程度結果句（名詞 {夾[0]} 前）→ such')
        return ([字 for (字, _), x in zip(選, 低們) if x in so集], f'程度結果句（形容詞／副詞 {夾[0]} 前）→ so')
    if 夾[1] in t['冠詞']:
        return ([字 for (字, _), x in zip(選, 低們) if x in so集], '程度結果句（so + adj + a/an + N）→ so')
    if _是已知實名詞(夾[-1]) or 夾[-1] in t['不可數名詞']:
        return ([字 for (字, _), x in zip(選, 低們) if x in such集], f"程度結果句（名詞短語 {' '.join(夾)} 前）→ such")
    return ([字 for (字, _), x in zip(選, 低們) if x in so集], f"程度結果句（修飾語 {' '.join(夾)} 前）→ so")

def _判無論與複合關代(左原: str, 左低: list[str], 右原: str, 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    選集 = set(低們)
    讓集 = set(t['無論讓步詞'])
    if not 選集 <= set(t['無論選項集']) or not 選集 & 讓集:
        return (None, '')
    if not 右:
        return ([], '無論／複合關代空格後無內容，拒答')
    右低 = [w.lower() for w in 右]
    r0 = 右低[0]
    是讓步副詞位 = not 左低 and ',' in 右原
    形副集 = set(t['常見程度形副']) | set(t['形副配對表'].keys()) | set(t['形副配對表'].values())
    是程度 = bool(len(右低) >= 2 and (r0 in 形副集 or _是副詞(r0)) and (r0 not in t['主格代名詞']) and (r0 not in t['冠詞前綴']) and (右低[1] in t['主格含同形代詞'] or 右低[1] in t['冠詞前綴'] or 右低[1] in t['單數限定'] or (右低[1] in t['複數限定']) or 右[1][0].isupper()))
    if 是程度:
        目標集 = set(t['無論程度詞'])
        槽說 = f'修飾程度形／副詞 {右[0]}'
    elif r0 in t['部分介詞'] or (len(右低) >= 2 and r0 not in t['主格含同形代詞'] and (r0 not in t['冠詞前綴']) and (右低[1] in t['主格含同形代詞']) and (not _動形(r0) & {'三', '過', '過單', '過複'})):
        目標集 = set(t['無論選擇詞'])
        槽說 = f'限定範圍／選擇修飾 {右[0]}'
    else:
        fr0 = _動形(r0)
        是動 = bool(fr0 & {'三', '過', '過單', '過複', '原'} or r0 in t['情態'] or r0 in t['be助'])
        if 是動 and r0 not in t['主格代名詞'] and (r0 not in t['冠詞前綴']):
            if _動詞原形(r0) in t['事件不及物動詞']:
                目標集 = set(t['無論事物詞'])
                槽說 = f'接事件動詞 {右[0]}'
            else:
                目標集 = set(t['無論人主詞'])
                槽說 = f'作從句人主詞（後接 {右[0]}）'
        else:
            目標集 = set(t['無論事物詞'])
            槽說 = '作從句事物受詞'
    if 是讓步副詞位:
        合 = [字 for (字, _), x in zip(選, 低們) if x in 目標集]
        if len(合) >= 2:
            return ([], f'句首讓步副詞子句（{槽說}）中複合關代與 no matter 皆通，拒答')
        return (合, f'句首讓步副詞子句（{槽說}）→ 唯一合法引導')
    非讓目標 = 目標集 - 讓集
    合 = [字 for (字, _), x in zip(選, 低們) if x in 非讓目標]
    return (合, f'名詞子句位禁用 no matter（{槽說}）→ 複合關係詞')

def _判複合連字號形容詞(左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    單集 = set(t['複合量詞單位單'])
    複集 = set(t['複合量詞單位複'])
    數集 = set(t['數字詞集'])
    尾集 = set(t['複合尾詞'])

    def 類(x: str) -> str | None:
        if '-' in x:
            段 = x.split('-')
            if len(段) not in (2, 3):
                return None
            if not (段[0] in 數集 or re.fullmatch('\\d+', 段[0])):
                return None
            if len(段) == 3 and 段[2] not in 尾集:
                return '連誤'
            if 段[1] in 單集:
                return '連單'
            if 段[1] in 複集:
                return '連複誤'
            return '連誤'
        段 = x.split()
        if len(段) not in (2, 3):
            return None
        if not (段[0] in 數集 or re.fullmatch('\\d+', 段[0])):
            return None
        if len(段) == 3 and 段[2] not in 尾集:
            return '分誤'
        if 段[1] in 複集:
            return '分複'
        if 段[1] in 單集:
            return '分單誤'
        return '分誤'
    標們 = [類(x) for x in 低們]
    if not all(標們):
        return (None, '')
    標集 = set(標們)
    if not ('連單' in 標集 or '分複' in 標集):
        return (None, '')
    有後名 = bool(右 and 右[0].lower() not in 尾集 and (右[0].lower() not in t['介系詞']) and (右[0].lower() not in t['過去標記']) and (右[0].lower() not in t['現在時間標記']))
    前冠 = bool(左低 and (左低[-1] in t['冠詞'] or 左低[-1] in t['冠詞前綴'] or 左低[-1] in t['單數限定'] or (左低[-1] in t['複數限定'])))
    if 有後名 and 前冠:
        合 = [字 for (字, _), b in zip(選, 標們) if b == '連單']
        return (合, f'名詞 {右[0]} 前複合形容詞定語 → 連字號單數')
    if 左低 and 左低[-1] in t['連綴感官動詞'] and (not 有後名):
        合 = [字 for (字, _), b in zip(選, 標們) if b == '分複']
        return (合, '系動詞後表語位（無後接名詞）→ 無連字號複數單位')
    return ([], '複合數詞形容詞定語／表語位不明，拒答')

def _判程度倒裝(左原: str, 左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if not 左低 or not 右:
        return (None, '')
    右低 = [w.lower() for w in 右]
    if not any((w in t['程度倒裝連詞'] for w in 右低)):
        return (None, '')
    if len(左低) == 1 and 左低[0] in t['程度倒裝such首'] and (set(低們) <= set(t['be助']) | set(t['疑問助動原形'])) and bool(set(低們) & set(t['be助'])):
        that_i = next((i for i, w in enumerate(右低) if w in t['程度倒裝連詞']), len(右低))
        主段 = 右[:that_i]
        數類, _, 主說 = _抽右側主詞數(主段, t)
        if 數類 is None:
            return ([], f'Such 程度倒裝主詞單複數不明，拒答')
        後段 = 右低[that_i + 1:]
        有過 = any((w in t['過去標記'] or w in t['過去情態'] or _動形(w) & {'過', '過單', '過複'} for w in 後段))
        if 有過:
            目標 = t['簡略be過去'][數類]
            return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f'Such 程度倒裝（{主說}；that 子句過去時態）→ {目標}')
        目標 = t['簡略be現在'][數類]
        return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f'Such 程度倒裝（{主說}；that 子句現在時態）→ {目標}')
    if len(左低) == 2 and 左低[0] in t['程度倒裝so首'] and all((len(x.split()) >= 2 for x in 低們)):
        倒助 = set(t['疑問助動原形']) | set(t['be助']) | set(t['情態']) | set(t['完成助'])
        有倒 = any((x.split()[0] in 倒助 for x in 低們))
        有陳 = any((x.split()[0] not in 倒助 for x in 低們))
        if not (有倒 and 有陳):
            return (None, '')
        that_i = next((i for i, w in enumerate(右低) if w in t['程度倒裝連詞']), len(右低))
        後段 = 右低[that_i + 1:]
        有過 = any((w in t['過去標記'] or w in t['過去情態'] or _動形(w) & {'過', '過單', '過複'} for w in 後段))
        合 = []
        for (字, _), x in zip(選, 低們):
            ws = x.split()
            if ws[0] not in 倒助:
                continue
            if ws[0] in t['be助']:
                if len(ws) < 2:
                    continue
                if len(ws) == 2:
                    s0 = ws[1]
                    數類 = '我' if s0 in t['第一人稱單數'] else '三' if s0 in t['第三人稱單數主詞'] else '非三' if s0 in t['非第三人稱單數主詞'] else None
                else:
                    數類, _, _ = _抽右側主詞數(ws[1:], t)
                if 數類 is None:
                    continue
                期 = t['簡略be過去'][數類] if 有過 else t['簡略be現在'][數類]
                if ws[0] == 期:
                    合.append(字)
            elif ws[0] in t['疑問助動原形']:
                if len(ws) < 3 or '原' not in _動形(ws[2]):
                    continue
                s0 = ws[1]
                數類 = '我' if s0 in t['第一人稱單數'] else '三' if s0 in t['第三人稱單數主詞'] else '非三' if s0 in t['非第三人稱單數主詞'] else None
                if 數類 is None:
                    continue
                期 = t['簡略do過去'][數類] if 有過 else t['簡略do現在'][數類]
                if ws[0] == 期:
                    合.append(字)
        return (合, f"So＋形／副詞句首程度倒裝（{('過去' if 有過 else '現在')}時態，強制助動詞／be＋主詞倒裝語序）")
    return (None, '')

def _判否定倒裝整組(左原: str, 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if not 左原 or not all((len(x.split()) >= 2 for x in 低們)):
        return (None, '')
    子左 = _詞(左原.rsplit(',', 1)[-1]) if ',' in 左原 else _詞(左原)
    子低 = [w.lower() for w in 子左]
    前長 = _否定倒裝前綴長(子低, t)
    if 前長 == 0 or len(子低) != 前長:
        return (None, '')
    倒助 = set(t['疑問助動原形']) | set(t['be助']) | set(t['情態']) | set(t['完成助']) | set(t['過去完成助'])
    有倒 = any((x.split()[0] in 倒助 for x in 低們))
    有陳 = any((x.split()[0] not in 倒助 for x in 低們))
    if not (有倒 and 有陳):
        return (None, '')
    合 = []
    for (字, _), x in zip(選, 低們):
        ws = x.split()
        if ws[0] not in 倒助 or len(ws) < 3:
            continue
        s0 = ws[1]
        數類 = '我' if s0 in t['第一人稱單數'] else '三' if s0 in t['第三人稱單數主詞'] else '非三' if s0 in t['非第三人稱單數主詞'] else None
        if 數類 is None:
            continue
        f2 = _動形(ws[2])
        if ws[0] in t['疑問助動原形']:
            if '原' in f2:
                if ws[0] in (t['簡略do現在'][數類], t['簡略do過去'][數類]):
                    合.append(字)
        elif ws[0] in t['完成助'] or ws[0] in t['過去完成助']:
            if '分' in f2:
                if ws[0] in t['過去完成助'] or (ws[0] in t['完成助三'] and 數類 == '三') or (ws[0] not in t['完成助三'] and 數類 != '三'):
                    合.append(字)
        elif ws[0] in t['情態']:
            if '原' in f2:
                合.append(字)
    return (合, '否定副詞句首強制倒裝（助動詞＋主詞＋正確動詞形）')

def _判情緒分詞形容詞(左原: str, 左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    對表 = t['情緒分詞對表']
    反表 = {v: k for k, v in 對表.items()}
    ed選 = [x for x in 低們 if x in 對表]
    ing選 = [x for x in 低們 if x in 反表]
    if not ed選 or not ing選:
        return (None, '')
    同源 = [(e, 對表[e]) for e in ed選 if 對表[e] in ing選]
    if not 同源:
        return (None, '')
    人集 = set(t['情緒人主詞']) | set(t['人先行詞'])
    物集 = set(t['情緒事物主詞']) | set(t['物先行詞'])
    if 左低 and (左低[-1] in t['禁不住尾詞'] or 左低[-1] in t['動名詞慣用尾詞'] or 左低[-1] in t['動名詞介系詞'] or (_動詞原形(左低[-1]) in t['動名詞動詞'])):
        return (None, '')
    if 右 and 右[0].lower() in t['情緒後介詞']:
        目標 = {e for e, _ in 同源}
        return ([字 for (字, _), x in zip(選, 低們) if x in 目標], f'情緒分詞後接介系詞 {右[0]} → -ed')
    if 右 and 右[0].lower() in 物集:
        目標 = {g for _, g in 同源}
        return ([字 for (字, _), x in zip(選, 低們) if x in 目標], f'修飾事物名詞 {右[0]} 特質 → -ing')
    if 右 and 右[0].lower() in 人集:
        目標 = {e for e, _ in 同源}
        return ([字 for (字, _), x in zip(選, 低們) if x in 目標], f'修飾人名詞 {右[0]} 感受 → -ed')
    if not 左低:
        return (None, '')
    度集 = set(t['程度副詞'])
    k = len(左低) - 1
    while k >= 0 and 左低[k] in 度集:
        k -= 1
    if k < 1 or 左低[k] not in t['連綴感官動詞']:
        return (None, '')
    主段 = 左低[:k]
    if 左原 and ',' in 左原:
        逗後 = _詞(左原.rsplit(',', 1)[-1])
        if len(逗後) >= 2:
            主段 = [w.lower() for w in 逗後[:-1]]
    介集 = set(t['主詞介系詞'])
    主核段 = []
    for w in 主段:
        if 主核段 and w in 介集:
            break
        主核段.append(w)
    import 詞形
    for w in reversed(主核段):
        g = 詞形.幹(w) or w
        if w in 人集 or g in 人集:
            目標 = {e for e, _ in 同源}
            return ([字 for (字, _), x in zip(選, 低們) if x in 目標], f'人主詞 {w} 表主觀感受 → -ed')
        if w in 物集 or g in 物集:
            目標 = {g for _, g in 同源}
            return ([字 for (字, _), x in zip(選, 低們) if x in 目標], f'事物主詞 {w} 表客觀特質 → -ing')
    return ([], '情緒分詞主詞人／物屬性不明，拒答')

def _判形副位格(左原: str, 右原: str, 左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    配表 = t['形副配對表']
    反表 = {v: k for k, v in 配表.items()}
    形選 = [x for x in 低們 if x in 配表]
    副選 = [x for x in 低們 if x in 反表]
    if not 形選 or not 副選:
        return (None, '')
    同源 = [(a, 配表[a]) for a in 形選 if 配表[a] in 副選]
    if not 同源:
        return (None, '')
    if 左低 and 左低[-1] in t['原級標記'] and 右 and (右[0].lower() in t['原級標記']):
        return (None, '')
    if any((w.lower() in t['比較標記'] for w in 右[:2])):
        return (None, '')
    if _判雙重比較(左原, 右原, 左低, 右, t):
        return (None, '')
    if not 左低:
        return (None, '')
    度集 = set(t['程度副詞'])
    k = len(左低) - 1
    while k >= 0 and 左低[k] in 度集:
        k -= 1
    if k < 0:
        return (None, '')
    核心 = 左低[k]
    系集 = set(t['連綴感官動詞'])
    if 核心 in 系集:
        目標 = {a for a, _ in 同源}
        合 = [字 for (字, _), x in zip(選, 低們) if x in 目標]
        return (合, f'連綴／感官系動詞 {核心} 後作主詞補語 → 形容詞')
    助系 = 系集 | set(t['情態']) | set(t['完成助']) | set(t['疑問助動原形'])
    有動 = False
    for w in reversed(左低[:k + 1]):
        if w in 系集:
            break
        if w in 助系:
            continue
        fw = _動形(w)
        if fw and fw & {'原', '三', '過', '進', '分'}:
            有動 = True
            break
    if 有動:
        目標 = {b for _, b in 同源}
        合 = [字 for (字, _), x in zip(選, 低們) if x in 目標]
        return (合, '動作動詞修飾位 → 副詞')
    return ([], '無法判定空格前為系動詞或動作動詞，拒答')

def _判感嘆句(左低: list[str], 右原: str, 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    選集 = set(低們)
    if not 選集 <= set(t['感嘆選項集']):
        return (None, '')
    if not (選集 & set(t['感嘆what詞']) and 選集 & set(t['感嘆how詞'])):
        return (None, '')
    if 左低 or not 右 or '!' not in 右原:
        return (None, '')
    右低 = [w.lower() for w in 右]
    冠 = set(t['冠詞'])
    if 右低[0] in 冠:
        目標 = t['感嘆不定結構']['無']
        return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f'感嘆句不定冠詞 {右[0]} 前 → What')
    if len(右低) >= 2 and 右低[1] in 冠:
        目標 = t['感嘆how詞'][0]
        return ([字 for (字, _), x in zip(選, 低們) if x == 目標], '感嘆句 How + adj + a/an + N → How')
    止 = set(t['主格含同形代詞']) | set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定'])
    段 = []
    for w in 右低:
        if 段 and w in 止:
            break
        段.append(w)
    if not 段:
        return ([], '感嘆句空格後無有效片語，拒答')
    if len(段) == 1:
        w0 = 段[0]
        if _是副詞(w0):
            目標 = t['感嘆how詞'][0]
            return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f'感嘆句副詞 {w0} 前 → How')
        if w0 in t['不可數名詞']:
            目標 = t['感嘆不定結構']['無']
            return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f'感嘆句不可數名詞 {w0} 前 → What')
        import 詞形
        g = 詞形.幹(w0)
        if g and g != w0 and _是已知實名詞(w0):
            目標 = t['感嘆不定結構']['無']
            return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f'感嘆句複數名詞 {w0} 前 → What')
        目標 = t['感嘆how詞'][0]
        return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f'感嘆句形容詞／副詞 {w0} 前 → How')
    尾 = 段[-1]
    if 尾 in t['不可數名詞']:
        目標 = t['感嘆不定結構']['無']
        return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f"感嘆句不可數名詞短語 {' '.join(段)} → What")
    import 詞形
    g = 詞形.幹(尾)
    if g and g != 尾 and _是已知實名詞(尾):
        目標 = t['感嘆不定結構']['無']
        return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f"感嘆句複數名詞短語 {' '.join(段)} → What")
    if _是已知實名詞(尾):
        次 = 段[0]
        是母 = 次[:1] in t['母音'] and (not 次.startswith(tuple(t['a開頭例外']))) or 次.startswith(tuple(t['an開頭例外']))
        目標 = t['感嘆不定結構']['母'] if 是母 else t['感嘆不定結構']['單']
        return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f"感嘆句可數單數名詞短語 {' '.join(段)} → {目標}")
    目標 = t['感嘆how詞'][0]
    return ([字 for (字, _), x in zip(選, 低們) if x == 目標], f"感嘆句修飾語 {' '.join(段)} → How")

def _判間接問句(左低: list[str], 右: list[str], 選: list, 低們: list[str], t: dict) -> tuple[list | None, str]:
    if not 左低:
        return (None, '')
    疑首 = set(t['間接疑問詞'])
    雙開 = t['雙詞疑問開頭']
    選含疑 = all((len(x.split()) >= 3 and x.split()[0] in 疑首 for x in 低們))
    幹尾疑 = not 選含疑 and (左低[-1] in 疑首 or (len(左低) >= 2 and 左低[-2:] in 雙開)) and all((len(x.split()) >= 2 for x in 低們))
    if not (選含疑 or 幹尾疑):
        return (None, '')
    倒助 = set(t['疑問助動原形']) | set(t['be助']) | set(t['情態']) | set(t['完成助'])

    def 拆疑與餘(ws: list[str]) -> tuple[int, list[str]]:
        if 幹尾疑:
            return (0, ws)
        if len(ws) >= 4 and ws[:2] in 雙開:
            return (2, ws[2:])
        return (1, ws[1:])
    有倒 = False
    有陳 = False
    for x in 低們:
        ws = x.split()
        _, 餘 = 拆疑與餘(ws)
        if not 餘:
            continue
        if 餘[0] in 倒助:
            有倒 = True
        else:
            有陳 = True
    if not (有倒 and 有陳):
        return (None, '')
    全低 = ' ' + ' '.join(左低 + [w.lower() for w in 右]) + ' '
    有過 = any((w in t['過去主句引導'] for w in 左低)) or any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 全低) for w in t['過去標記']))
    有未 = _有未來時間(全低, t)
    有現 = any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 全低) for w in t['現在標記'] + t['現在時間標記']))
    合 = []
    for (字, _), x in zip(選, 低們):
        ws = x.split()
        _, 餘 = 拆疑與餘(ws)
        if len(餘) < 2 or 餘[0] in 倒助:
            continue
        v_idx = -1
        for k in range(1, min(len(餘), 4)):
            wk = 餘[k]
            if wk in t['冠詞前綴'] or wk in t['單數限定'] or wk in t['複數限定']:
                continue
            if wk in t['情態'] or wk in t['助動形表'] or _動形(wk):
                if k == 1 and 餘[0] in set(t['冠詞前綴']) | set(t['單數限定']) | set(t['複數限定']) and (k + 1 < len(餘)) and (_動形(餘[k + 1]) or 餘[k + 1] in t['助動形表'] or 餘[k + 1] in t['情態']):
                    continue
                v_idx = k
                break
        if v_idx < 1:
            continue
        主段 = 餘[:v_idx]
        v_tok = 餘[v_idx]
        後餘 = 餘[v_idx + 1:]
        if v_tok in t['be助'] and 後餘 and ('原' in _動形(後餘[0])) and (not '進' in _動形(後餘[0])) and (not '分' in _動形(後餘[0])):
            continue
        數類, _, _ = _抽主詞數(主段, [])
        if 數類 is None:
            continue
        if v_tok in t['情態']:
            if 有過 and v_tok in t['未來情態']:
                continue
            合.append(字)
            continue
        fv = set(t['助動形表'][v_tok]) if v_tok in t['助動形表'] else _動形(v_tok)
        if not fv:
            continue
        if 有過:
            要 = {'過單', '過'} if 數類 in ('我', '三') else {'過複', '過'}
        elif 有未:
            要 = {'將'}
        elif 有現:
            要 = {'現我', '系我'} if 數類 == '我' else {'三', '系三'} if 數類 == '三' else {'非三', '系非三'}
        else:
            現 = {'現我', '系我'} if 數類 == '我' else {'三', '系三'} if 數類 == '三' else {'非三', '系非三'}
            過 = {'過單', '過'} if 數類 in ('我', '三') else {'過複', '過'}
            要 = 現 | 過
        if fv & 要:
            合.append(字)
    return (合, '間接問句採陳述語序（疑問詞＋主詞＋動詞且符合主謂與時態一致）')

def 文法(題幹: str, 選: list, 原選項: list | None=None) -> dict:
    t = 表()
    頭銜組 = '|'.join((re.escape(w) for w in t.get('人名頭銜', [])))
    護幹 = re.sub(f'\\b({頭銜組})\\.\\s+', lambda _m: _m.group(1) + '\x00 ', 題幹, flags=re.IGNORECASE) if 頭銜組 else 題幹
    句們 = [s.replace('\x00', '.') for s in re.split('(?<=[.!?])\\s+', 護幹)]
    句 = next((s for s in 句們 if re.search('|'.join(t['空格']), s)), 題幹)
    m = re.search('|'.join(t['空格']), 句)
    左原, 右原 = (句[:m.start()], 句[m.end():])
    左, 右 = (_詞(左原), _詞(右原))
    左低 = [w.lower() for w in 左]
    文們 = [文.rstrip('.?!') for _, 文 in 選]
    低們 = [x.lower() for x in 文們]
    展選 = 原選項 if 原選項 is not None else 選
    多 = {'類': '文法選擇', '選項': 展選}

    def 收(合: list, 讀法: str):
        if len(合) == 1:
            return _答(合[0], 文法讀法=讀法, 表='', 答者='事實表', **多)
        return _拒(f"文法讀法：{讀法}；合的選項 {合 or '沒有'}（要剛好一個）", 文法讀法=讀法, **{k: v for k, v in 多.items() if k != '類'})
    附合, 附讀 = _判附加問句(左原, 右, 選, 低們, t)
    if 附合 is not None:
        return 收(附合, 附讀)
    if set(低們) <= set(t['冠詞']):
        冠 = t['不定冠詞']
        次 = 右[0].lower() if 右 else ''
        要 = 冠['母'] if 次[:1] in t['母音'] and (not 次.startswith(tuple(t['a開頭例外']))) or 次.startswith(tuple(t['an開頭例外'])) else 冠['單']
        return 收([字 for (字, _), x in zip(選, 低們) if x == 要], f'下一個字 {次} 的開頭音 → {要}')
    if set(低們) <= set(t['連詞選項集']):
        要, 讀 = _判關聯連詞(左原, 右原, 低們, t)
        if not 要:
            return _拒(f'文法讀法：{讀}', 選項=展選)
        return 收([字 for (字, _), x in zip(選, 低們) if x == 要], 讀)
    讓合, 讓讀 = _判讓步因果(左原, 右原, 選, 低們, t)
    if 讓合 is not None:
        return 收(讓合, 讓讀)
    程合, 程讀 = _判程度結果(右, 選, 低們, t)
    if 程合 is not None:
        return 收(程合, 程讀)
    感合, 感讀 = _判感嘆句(左低, 右原, 右, 選, 低們, t)
    if 感合 is not None:
        return 收(感合, 感讀)
    間合, 間讀 = _判間接問句(左低, 右, 選, 低們, t)
    if 間合 is not None:
        return 收(間合, 間讀)
    if set(低們) <= set(t['介系詞']) and len(set(低們) & set(t['時間介系詞核心'])) >= 2:
        要, 讀 = _判時間介系詞(右, t)
        if not 要:
            return _拒(f'文法讀法：{讀}', 選項=展選)
        return 收([字 for (字, _), x in zip(選, 低們) if x == 要], 讀)
    分合, 分讀 = _判分裂強調句(左低, 右, 選, 低們, t)
    if 分合 is not None:
        return 收(分合, 分讀)
    無合, 無讀 = _判無論與複合關代(左原, 左低, 右原, 右, 選, 低們, t)
    if 無合 is not None:
        return 收(無合, 無讀)
    複關合, 複關讀 = _判複合關代(左低, 右, 選, 低們, t)
    if 複關合 is not None:
        return 收(複關合, 複關讀)
    名合, 名讀 = _判名詞子句(左低, 右, 選, 低們, t)
    if 名合 is not None:
        return 收(名合, 名讀)
    if set(低們) <= set(t['關係詞全集']) | set(t['缺口引導詞']) and len(set(低們) & set(t['關係詞全集'])) >= 2:
        合, 讀 = _判關係詞(左低, 右, 選, 低們, t, 左原=左原)
        if not 合:
            return _拒(f'文法讀法：{讀}', 選項=展選)
        return 收(合, 讀)
    倒配, 倒讀 = _判倒裝配對(左原, 低們, t)
    if 倒配 is not None:
        return 收([字 for (字, _), x in zip(選, 低們) if x == 倒配], 倒讀)
    可集, 不可集 = (set(t['可數限定詞']), set(t['不可數限定詞']))
    if set(低們) <= 可集 | 不可集 and set(低們) & 可集 and set(低們) & 不可集:
        import 詞形
        前a = bool(左低 and 左低[-1] in t['冠詞'])
        允 = None
        讀 = ''
        for 候 in [w.lower() for w in 右[:2]]:
            if 候 in t['不可數名詞']:
                允 = 不可集
                讀 = f'後面 {候} 為不可數名詞 → 不可數限定詞'
                break
            if _是已知實名詞(候):
                幹 = 詞形.幹(候)
                if 幹 and 幹 != 候:
                    允 = 可集
                    讀 = f'後面 {候} 為可數複數名詞 → 可數限定詞'
                    break
        if 允 is None:
            名 = 右[0].lower() if 右 else ''
            return _拒(f'後面詞 {名} 非已知複數或不可數名詞，不猜可數／不可數', 選項=展選)
        合 = [字 for (字, _), x in zip(選, 低們) if x in 允 and (not (前a and len(x.split()) > 1))]
        return 收(合, 讀)
    反集 = set(t['反身代名詞'])
    全代集 = set(t['主格代名詞']) | set(t['受格代名詞']) | 反集
    if set(低們) <= 反集 or (set(低們) <= 全代集 and set(低們) & 反集 and (len(左) >= 2)):
        要, 讀 = _判反身目標(左, t, 左原=左原)
        if 要 and 要 in 低們:
            return 收([字 for (字, _), x in zip(選, 低們) if x == 要], 讀)
        if set(低們) <= 反集:
            return _拒(f'文法讀法：{讀}', 選項=展選)
        if not 要 and (not (set(低們) & set(t['主格代名詞']) and set(低們) & set(t['受格代名詞']))):
            return _拒(f'文法讀法：{讀}', 選項=展選)
    if set(低們) <= 全代集:
        L = 左低[-1] if 左低 else None
        受控集 = set(t['原形受詞動詞']) | set(t['不定詞受詞動詞']) | set(t['感官動詞原形'])
        if L is None:
            格, 讀 = ('主格代名詞', '空格在句首＝主詞 → 主格')
        elif L in t['介系詞'] or L in t['受詞動詞'] or _動詞原形(L) in 受控集:
            格, 讀 = ('受格代名詞', f'空格在 {L} 後面＝受詞 → 受格')
        else:
            return _拒(f'讀不出空格是主詞還是受詞（前一字 {L}）', 選項=展選)
        return 收([字 for (字, _), x in zip(選, 低們) if x in t[格]], 讀)
    import 詞形
    幹們 = {詞形.幹(x) or x for x in 低們}
    有明量 = bool(左低 and (re.fullmatch('\\d+(?:\\.\\d+)?', 左低[-1]) or 左低[-1] in t['複數限定'] or 左低[-1] in t['單數限定']))
    if len(幹們) == 1 and all((len(x.split()) == 1 for x in 低們)) and (有明量 or not any((_動形(x) - {'原', '非三', '現我'} for x in 低們))):
        近 = 左低[-2:]
        複 = None
        for w in reversed(近):
            if re.fullmatch('\\d+(?:\\.\\d+)?', w):
                複 = Fraction(w) != 1
                break
            if w in t['複數限定']:
                複 = True
                break
            if w in t['單數限定']:
                複 = False
                break
        if 複 is None:
            return _拒(f"空格前讀不出數量（{' '.join(近)}）", 選項=展選)
        return 收([字 for (字, _), x in zip(選, 低們) if ((詞形.幹(x) or x) != x) == 複], f"前面 {' '.join(近)} → {('複數' if 複 else '單數')}")
    複連合, 複連讀 = _判複合連字號形容詞(左低, 右, 選, 低們, t)
    if 複連合 is not None:
        return 收(複連合, 複連讀)
    程倒合, 程倒讀 = _判程度倒裝(左原, 左低, 右, 選, 低們, t)
    if 程倒合 is not None:
        return 收(程倒合, 程倒讀)
    否組合, 否組讀 = _判否定倒裝整組(左原, 右, 選, 低們, t)
    if 否組合 is not None:
        return 收(否組合, 否組讀)
    情合, 情讀 = _判情緒分詞形容詞(左原, 左低, 右, 選, 低們, t)
    if 情合 is not None:
        return 收(情合, 情讀)
    形副合, 形副讀 = _判形副位格(左原, 右原, 左低, 右, 選, 低們, t)
    if 形副合 is not None:
        return 收(形副合, 形副讀)
    形們 = [_比形(x, 文們) for x in 低們]
    有效形 = {f for f in 形們 if f is not None}
    原標 = set(t['原級標記'])
    是原級框 = bool(左低 and 左低[-1] in 原標 and 右 and (右[0].lower() in 原標))
    是雙重比 = _判雙重比較(左原, 右原, 左低, 右, t)
    有比標 = any((w.lower() in t['比較標記'] for w in 右[:2]))
    有比語境 = 是原級框 or 是雙重比 or 有比標 or bool(左低 and 左低[-1] in t['最高級前'])
    if len(有效形) >= 2 and (有比語境 or not any((_動形(x) for x in 低們 if len(x.split()) == 1))):
        if 是原級框:
            要, 讀 = ('原', 'as … as 原級／倍數比較框 → 原級')
        elif 是雙重比:
            要, 讀 = ('比', 'The+比較級 …, the+比較級 … 雙重比較 → 比較級')
        elif 有比標:
            要, 讀 = ('比', '後面有比較標記 → 比較級')
        elif 左低 and 左低[-1] in t['最高級前']:
            要, 讀 = ('最', '前面有最高級前綴 → 最高級')
        else:
            要, 讀 = ('原', '沒有比較／最高級標記 → 原級')
        return 收([字 for (字, _), f in zip(選, 形們) if f == 要], 讀)
    地選合, 地選讀 = _判地點倒裝選項(左原, 左低, 右, 選, 低們, t)
    if 地選合 is not None:
        return 收(地選合, 地選讀)
    簡合, 簡讀 = _判簡略倒裝(左原, 左低, 右, 選, 低們, t)
    if 簡合 is not None:
        return 收(簡合, 簡讀)
    跳 = set(t['跳過副詞'])
    右實 = [w for w in 右 if w.lower() not in 跳]
    右首分 = bool(右實 and '分' in _動形(右實[0]))
    特 = [_選項特徵(x, 右首分=右首分) for x in 文們]
    if all(特):
        問合, 問讀 = _判疑問助動填空(左原, 右, 句, 選, 低們, 特, t)
        if 問合 is not None:
            return 收(問合, 問讀)
        負合, 負讀 = _判否定倒裝助動(左原, 右, 句, 選, 低們, 特, t)
        if 負合 is not None:
            return 收(負合, 負讀)
        直合, 直讀 = _判NotUntil倒裝助動(左原, 右, 句, 選, 低們, 特, t)
        if 直合 is not None:
            return 收(直合, 直讀)
        假合, 假讀 = _判假設倒裝首詞(左原, 右原, 選, 低們, t)
        if 假合 is not None:
            return 收(假合, 假讀)
        強合, 強讀 = _判強調助動(左, 右, ' ' + 句.lower() + ' ', 選, 低們, t)
        if 強合 is not None:
            return 收(強合, 強讀)
        跳 = set(t['跳過副詞'])
        k = len(左)
        while k and 左[k - 1].lower() in 跳:
            k -= 1
        左有效 = 左[:k]
        選項全特徵 = set().union(*特)
        要, 讀 = _要的動形(左有效, 右, 句, 題幹, 選項全特徵=選項全特徵, m=m, 選低們=低們, 左原=左原, 右原=右原)
        if not 要:
            return _拒(f'文法讀法：{讀}', 選項=展選)
        return 收([字 for (字, _), f in zip(選, 特) if f & 要], 讀)
    return _拒('選項不是這份教材會讀的類', 選項=展選)
詞 = _詞
動形 = _動形
動詞原形 = _動詞原形
是已知實詞 = _是已知實詞
是已知實名詞 = _是已知實名詞
是副詞 = _是副詞
抽主詞數 = _抽主詞數
抽右側主詞數 = _抽右側主詞數
選項特徵 = _選項特徵
檢疑問倒裝 = _檢疑問倒裝
分析 = 文法
