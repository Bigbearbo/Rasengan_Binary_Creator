# -*- coding: utf-8 -*-
import re
from fractions import Fraction

def _表() -> dict:
    import 題文正規
    return 題文正規.載().get('合作完工') or {}

def _式(詞們) -> str:
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True)))

def _單(u: str) -> str:
    u = u.lower()
    return u[:-1] if u.endswith('s') else u

def _值(w: str):
    import 數
    return 數.取值(w, ('整數', '小數', '英文數詞', '分數', '帶分數'))

def _人鍵(s: str) -> str:
    s = re.sub('(?i)^(?:the|a|an|another)\\s+', '', s.strip())
    return s.lower()

def _動(v: str) -> str:
    v = v.lower()
    if re.search('(?:ch|sh|ss|x)es$', v):
        return v[:-2]
    if v.endswith('ies'):
        return v[:-3] + 'y'
    if v.endswith('s') and (not v.endswith('ss')):
        return v[:-1]
    return v

def 讀表(q: str):
    import 題文正規
    表 = _表()
    if not 表:
        return '不歸'
    s = re.sub('\\s+', ' ', (q or '').strip())
    m問 = re.search('[^.!?]*\\?\\s*$', s)
    if not m問:
        return '不歸'
    問 = m問.group(0).strip()
    身 = s[:m問.start()].strip()
    句們 = [y.strip() for x in 題文正規.切句(身) for y in re.split(',?\\s+and\\s+(?=[A-Z])', x) if y.strip()]
    單位 = _式(表.get('時長單位') or [])
    情態 = _式(表.get('情態詞') or [])
    單獨 = _式(表.get('單獨詞') or [])
    加入 = _式(表.get('加入詞') or [])
    一起 = _式(表.get('一起詞') or [])
    數 = '(?P<n>\\d+(?:\\.\\d+)?(?: \\d+/\\d+)?|\\d+/\\d+|[a-z]+(?:-[a-z]+)?)'
    完工式們 = [f'^(?P<主>.+?) (?:{情態}) (?:(?:{單獨}) )?(?P<v>[a-z]+)\\b(?P<物>[^.]*?)(?: (?:{單獨}))? in {數} (?P<u>{單位})\\.?$', f'^(?P<主>.+?) (?P<v>[a-z]+s) (?P<物>(?:it|(?:a|an|the|one|this|that|its|his|her|their) [a-z]+(?: [a-z]+)?))(?: (?:{單獨}))? in {數} (?P<u>{單位})\\.?$', f'^[Ii]t takes (?P<主>.+?) {數} (?P<u>{單位}) to (?P<v>[a-z]+)\\b(?P<物>[^.]*?)(?: (?:{單獨}))?\\.?$', f'^(?P<主>.+?) (?:takes|needs|took|needed) {數} (?P<u>{單位}) to (?P<v>[a-z]+)\\b(?P<物>[^.]*?)(?: (?:{單獨}))?\\.?$']
    人們, 先做 = ([], [])
    接手 = []
    單 = 動 = None
    for 句 in 句們:
        if 一起 and re.fullmatch(f'(?i)(?:then )?they (?:{一起})\\.?', 句):
            continue
        if 加入 and (接 := re.fullmatch(f'(?i)(?:then|after that|later),? (?P<入>.+?) (?:{加入})(?: (?P<受>him|her|them|it|in))?\\.?', 句)):
            接手.append((_人鍵(接['入']), 接['受']))
            continue
        mp = re.fullmatch(f'(?i)(?P<主>.+?) (?:works?|worked|[a-z]+s|[a-z]+ed) (?:(?:{單獨}) )?for {數} (?P<u>{單位})(?: (?:{單獨}))?(?:,? (?:and )?then (?P<入>.+?) (?:{加入})(?: (?P<受>him|her|them|it|in))?)?\\.?', 句)
        if mp and (單獨 and re.search(f'(?i)\\b(?:{單獨})\\b', 句)):
            v = _值(mp['n'])
            if v is None:
                return None
            if 單 is not None and _單(mp['u']) != 單:
                return None
            單 = 單 or _單(mp['u'])
            if mp['入']:
                接手.append((_人鍵(mp['入']), mp['受']))
            先做.append((_人鍵(mp['主']), v))
            continue
        for 式 in 完工式們:
            m = re.fullmatch(式, 句)
            if not m:
                continue
            if re.search('\\d', m['物'] or ''):
                return '不歸'
            v = _值(m['n'])
            if v is None or v <= 0:
                return None
            u = _單(m['u'])
            if 單 is not None and u != 單:
                return None
            單 = u
            if 動 is not None and _動(m['v']) != 動:
                return None
            動 = _動(m['v'])
            人們.append((_人鍵(m['主']), m['主'], v))
            break
        else:
            return '不歸' if not 人們 else None
    if len(人們) < 2:
        return '不歸'
    if 先做 and len({k for k, _, _ in 人們}) != len(人們):
        return None
    鍵們 = {k for k, _, _ in 人們}
    if 接手 and 先做:
        if len(接手) != 1:
            return None
        誰, 受 = 接手[0]
        if 誰 not in 鍵們 or 誰 == 先做[0][0]:
            return None
        if 受 and 受.lower() == 'them' and (len(鍵們) == 2):
            return None
    for k, _ in 先做:
        if k not in 鍵們:
            return None
    if len(先做) > 1:
        return None
    問式時 = f'(?i)^(?:if [^,?]+, )?how (?:many (?:more )?(?P<qu>{單位})|long|much (?:more )?time)\\b(?P<r>.*)\\?$'
    問式分 = f'(?i)^what fraction of (?:the|a|an|this|that) [a-z]+(?: [a-z]+)? (?:can|could|will|would|do|does|did) (?:they|the (?:two|three|\\d+) [a-z]+|all (?:three|\\d+)|both)(?: of them)? [a-z]+(?: (?:{一起}))? in {數} (?P<u>{單位})\\?$'
    mt = re.fullmatch(問式時, 問)
    mf = re.fullmatch(問式分, 問) if not mt else None
    if not (mt or mf):
        return '不歸'
    if mt:
        if mt['qu'] and _單(mt['qu']) != 單:
            return None
        if 先做:
            if not re.search('(?i)\\b(?:more|finish|complete|rest|remaining)\\b', mt.group(0)):
                return None
        elif not (一起 and re.search(f'(?i)\\b(?:{一起}|them|they)\\b', 問)):
            return None
    else:
        if 先做:
            return None
        給 = _值(mf['n'])
        if 給 is None or _單(mf['u']) != 單:
            return None
    行 = [f"名 物1 = {動 or 'job'} ; 可分", '量 全 = ?' if mf else '量 全 = 1']
    if mf:
        行.append(f'量 時1 = {給}')
    else:
        行.append('量 時1 = ?')
    加 = []
    for i, (k, 名, n) in enumerate(人們, 1):
        行.append(f'量 做{i} = ?')
        行.append(f't0 率(做{i}, 時1, 物1, {Fraction(1) / n})  # {名}：一件 {n} {單}')
        加.append(f'做{i}')
        for k先, m in 先做:
            if k先 == k:
                行.append(f'量 先{i} = {m}')
                行.append(f'量 先做{i} = ?')
                行.append(f't0 率(先做{i}, 先{i}, 物1, {Fraction(1) / n})  # {名} 先單獨做 {m} {單}')
                加.append(f'先做{i}')
    行.append(f"t0 加總(全, {', '.join(加)})")
    行.append('問 全' if mf else '問 時1')
    return '\n'.join(行)
