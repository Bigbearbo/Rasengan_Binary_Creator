# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_表: dict = {}

def 表() -> dict:
    if not _表:
        _表.update(json.loads((Path(__file__).parent / '文法.json').read_text(encoding='utf-8')))
    return _表
_標 = re.compile("(?<![A-Za-z0-9'])(?:\\(([a-eA-E])\\)|([a-eA-E])[\\).])(?=\\s)")

def 拆(q: str) -> dict | None:
    ms = list(_標.finditer(q))
    for i, m in enumerate(ms):
        字 = m.group(1) or m.group(2)
        if 字.lower() != 'a':
            continue
        風 = (m.group(1) is not None, 字.isupper(), m.group(0)[-1])
        鏈 = [m]
        for n in ms[i + 1:]:
            字n = n.group(1) or n.group(2)
            if (n.group(1) is not None, 字n.isupper(), n.group(0)[-1]) != 風:
                continue
            if ord(字n.lower()) == ord('a') + len(鏈):
                鏈.append(n)
        if len(鏈) < 2:
            continue
        選 = []
        for k, x in enumerate(鏈):
            尾 = 鏈[k + 1].start() if k + 1 < len(鏈) else len(q)
            文 = q[x.end():尾].strip().rstrip(',;').strip()
            if not 文:
                break
            選.append(((x.group(1) or x.group(2)).lower(), 文))
        else:
            題幹 = q[:鏈[0].start()].strip()
            if 題幹:
                return {'題幹': 題幹, '選項': 選}
    return None

def _數(x) -> Fraction | None:
    try:
        return Fraction(str(x).replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return None

def 答型(q: str, r: dict | None=None) -> str:
    if 拆(q):
        return '選項'
    if r and r.get('判') == '答' and (_數(r.get('答')) is not None):
        return '數值'
    t = 表()
    問 = (re.findall('[^.?!]*\\?', q) or [q])[-1].strip().lower()
    if any((問.startswith(w) for w in t['數值問'])):
        return '數值'
    首 = (re.findall("[a-z']+", 問) or [''])[0]
    if 首 in t['是否問首']:
        return '是否'
    if 首 in t['字詞問首'] or re.search('|'.join(t['空格']), q):
        return '字詞'
    return '數值'
_數式 = re.compile('-?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?')

def _選項值(文: str):
    ns = _數式.findall(文)
    if len(ns) == 1:
        return _數(ns[0])
    return None

def _拒(因: str, **多) -> dict:
    return dict({'判': '拒', '答': None, '因': 因, '表': '', '類': '選擇題', '來源': '選擇題教材', '答型': '選項', '教材': {'模擬': [], '讀者': ['選擇題']}, '教材候選': []}, **多)

def _答(字: str, **多) -> dict:
    return dict({'判': '答', '答': f'({字})', '答顯示': f'({字})', '答型': '選項', '選中': 字, '來源': '選擇題教材', '教材': {'模擬': [], '讀者': ['選擇題']}, '教材候選': []}, **多)

def 答(q: str, 拆結: dict, 解) -> dict:
    選 = 拆結['選項']
    if re.search('|'.join(表()['空格']), 拆結['題幹']):
        return 文法(拆結['題幹'], 選)
    r0 = 解(拆結['題幹'])
    if not isinstance(r0, dict) or r0.get('判') != '答':
        return _拒(f"題幹拒：{(r0 or {}).get('因')}", 題幹判=(r0 or {}).get('判'), 選項=選)
    值 = r0.get('答')
    v = _數(值)
    中 = []
    for 字, 文 in 選:
        if v is not None:
            ov = _選項值(文)
            if ov is None:
                return _拒(f'選項 ({字}) {文} 讀不出唯一的數，不能確定它不成立', 題幹答=值, 選項=選)
            if ov == v:
                中.append(字)
        elif re.sub('\\s+', '', 文.lower()) == re.sub('\\s+', '', str(值).lower()):
            中.append(字)
    if len(中) != 1:
        return _拒(f"題幹答 {值}，成立的選項 {中 or '沒有'}（要剛好一個）", 題幹答=值, 選項=選)
    r = dict(r0)
    教 = r0.get('教材') or {'模擬': [], '讀者': []}
    r.update(_答(中[0], 題幹答=值, 題幹答顯示=r0.get('答顯示'), 選項=選, 教材={'模擬': list(教.get('模擬') or []), '讀者': list(教.get('讀者') or []) + ['選擇題']}, 教材候選=r0.get('教材候選') or []))
    return r

def _詞(s: str) -> list[str]:
    return re.findall("[A-Za-z']+|\\d+(?:\\.\\d+)?|[!]", s)

def _動形(w: str) -> set:
    import 詞形
    原 = 詞形.動詞原形(w.lower())
    if not 原:
        return set()
    return {k for k, v in 詞形.動詞變化(原).items() if v == w.lower()}

def _單三(主: str, 原句詞: list[str], 位: int) -> bool | None:
    t = 表()
    if 主 is None:
        return None
    s = 主.lower()
    if s in t['第三人稱單數主詞']:
        return True
    if s in t['非第三人稱單數主詞']:
        return False
    if 主[:1].isupper() and 位 > 0:
        return True
    import 詞形
    幹 = 詞形.幹(s)
    if 幹 and 幹 != s:
        return False
    if 主[:1].isupper() or 幹 == s:
        return True
    return None

def _選項特徵(文: str) -> set:
    t = 表()
    ws = 文.lower().split()
    if len(ws) == 1:
        if ws[0] in t['情態'] or ws[0] in t['完成助'] or ws[0] in t['be助']:
            return {'助:' + ws[0]}
        return _動形(ws[0])
    if len(ws) == 2:
        a, b = ws
        fb = _動形(b)
        if a in t['情態'] and '原' in fb:
            return {'將' if a == 'will' else '情態'}
        if a in ('has', 'have') and '分' in fb:
            return {'完成三' if a == 'has' else '完成'}
        if a in ('am', 'is', 'are') and '進' in fb:
            return {{'am': '進行我', 'is': '進行三', 'are': '進行'}[a]}
        if a in ('was', 'were') and '進' in fb:
            return {'過進行三' if a == 'was' else '過進行'}
    return set()

def _要的動形(左: list[str], 右: list[str], 句: str, 主: str | None, 主位: int) -> tuple[set, str]:
    t = 表()
    低 = ' ' + 句.lower() + ' '
    L = 左[-1].lower() if 左 else None
    if L in t['情態'] or L in t['接原形']:
        return ({'原'}, f'{L} 後接原形')
    if L in t['完成助']:
        return ({'分'}, f'{L} 後接過去分詞')
    if L in t['be助']:
        if 'by' in [w.lower() for w in 右]:
            return ({'分'}, f'{L} …by 被動接過去分詞')
        return ({'進'}, f'{L} 後接 -ing')
    三 = _單三(主, 左, 主位)
    if 三 is None:
        return (set(), f'讀不出主詞 {主} 的人稱單複數')
    我 = (主 or '').lower() == 'i'

    def 有(k):
        return any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', 低) for w in t[k]))
    if 有('過去標記'):
        return ({'過', '過進行三' if 三 or 我 else '過進行'}, f'主詞 {主}；有過去時間 → 過去式')
    if 有('未來標記'):
        return ({'將'}, '有未來時間 → will＋原形')
    if 有('進行標記'):
        return ({'進行我' if 我 else '進行三' if 三 else '進行'}, f'主詞 {主}；有「現在正在」→ be＋-ing')
    if 有('完成標記'):
        return ({'完成三' if 三 else '完成'}, f'主詞 {主}；有 since／already 類 → 現在完成')
    現 = {'三'} if 三 else {'原'}
    if 有('現在標記'):
        return (現, f"主詞 {主}{('＝第三人稱單數' if 三 else '＝非第三人稱單數')}、有 every／usually 類 → 現在式")
    return (現 | {'過'}, f'主詞 {主}；沒有時間標記 → 現在式和過去式都說得通')

def _比形(o: str) -> str | None:
    t = 表()
    s = o.lower()
    ws = s.split()
    if len(ws) == 2 and ws[0] in t['比較詞']:
        return '比'
    if len(ws) == 2 and ws[0] in t['最高詞']:
        return '最'
    if len(ws) != 1:
        return None
    for 原, (比, 最) in t['比較不規則'].items():
        if s == 比:
            return '比'
        if s == 最:
            return '最'
        if s == 原:
            return '原'
    if s.endswith('est') and len(s) > 4:
        return '最'
    if s.endswith('er') and len(s) > 3:
        return '比'
    return '原'

def 文法(題幹: str, 選: list) -> dict:
    t = 表()
    m = re.search('|'.join(t['空格']), 題幹)
    句們 = re.split('(?<=[.!?])\\s+', 題幹)
    句 = next((s for s in 句們 if re.search('|'.join(t['空格']), s)), 題幹)
    m = re.search('|'.join(t['空格']), 句)
    左, 右 = (_詞(句[:m.start()]), _詞(句[m.end():]))
    左低 = [w.lower() for w in 左]
    文們 = [文.rstrip('.') for _, 文 in 選]
    低們 = [x.lower() for x in 文們]
    多 = {'類': '文法選擇', '選項': 選}

    def 收(合: list, 讀法: str):
        if len(合) == 1:
            return _答(合[0], 文法讀法=讀法, 表='', 答者='事實表', **多)
        return _拒(f"文法讀法：{讀法}；合的選項 {合 or '沒有'}（要剛好一個）", 文法讀法=讀法, **{k: v for k, v in 多.items() if k != '類'})
    if set(低們) <= set(t['冠詞']):
        次 = 右[0].lower() if 右 else ''
        要 = 'an' if 次[:1] in t['母音'] and (not 次.startswith(tuple(t['a開頭例外']))) or 次.startswith(tuple(t['an開頭例外'])) else 'a'
        return 收([字 for (字, _), x in zip(選, 低們) if x == 要], f'下一個字 {次} 的開頭音 → {要}')
    if set(低們) <= set(t['主格代名詞']) | set(t['受格代名詞']):
        L = 左低[-1] if 左低 else None
        if L is None or (L in ('and',) and len(左低) == 1):
            格, 讀 = ('主格代名詞', '空格在句首＝主詞 → 主格')
        elif L in t['介系詞'] or L in t['受詞動詞']:
            格, 讀 = ('受格代名詞', f'空格在 {L} 後面＝受詞 → 受格')
        else:
            return _拒(f'讀不出空格是主詞還是受詞（前一字 {L}）', 選項=選)
        return 收([字 for (字, _), x in zip(選, 低們) if x in t[格]], 讀)
    import 詞形
    幹們 = {詞形.幹(x) or x for x in 低們}
    if len(幹們) == 1 and all((len(x.split()) == 1 for x in 低們)) and (not any((_動形(x) - {'原'} for x in 低們))):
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
            return _拒(f"空格前讀不出數量（{' '.join(近)}）", 選項=選)
        return 收([字 for (字, _), x in zip(選, 低們) if ((詞形.幹(x) or x) != x) == 複], f"前面 {' '.join(近)} → {('複數' if 複 else '單數')}")
    形們 = [_比形(x) for x in 低們]
    if None not in 形們 and len(set(形們)) >= 2 and (not any((_動形(x) for x in 低們 if len(x.split()) == 1))):
        次 = 右[0].lower() if 右 else ''
        if 次 in t['比較標記']:
            要, 讀 = ('比', '後面有 than → 比較級')
        elif 左低 and 左低[-1] in t['最高級前']:
            要, 讀 = ('最', '前面有 the → 最高級')
        else:
            要, 讀 = ('原', '沒有 than／the → 原級')
        return 收([字 for (字, _), f in zip(選, 形們) if f == 要], 讀)
    特 = [_選項特徵(x) for x in 文們]
    if all(特):
        跳 = set(t['跳過副詞'])
        k = len(左)
        while k and 左[k - 1].lower() in 跳:
            k -= 1
        左有效 = 左[:k]
        主 = 左有效[-1] if 左有效 else None
        要, 讀 = _要的動形(左有效, 右, 句, 主, k - 1)
        if not 要:
            return _拒(f'文法讀法：{讀}', 選項=選)
        return 收([字 for (字, _), f in zip(選, 特) if f & 要], 讀)
    return _拒('選項不是這份教材會讀的類（冠詞／代名詞格位／名詞單複數／比較級／動詞形）', 選項=選)
