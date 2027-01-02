# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from collections import namedtuple
from functools import lru_cache
from pathlib import Path
import 補省略
from 基本.查 import 用處的字
import 詞形
from 補省略 import 段
from 讀者寫行 import 字表
_表 = json.loads(Path(__file__).with_name('切先後.json').read_text(encoding='utf-8'))
_數 = '(?:\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?|(?i:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|half)|x)'
_份 = '(?:(?:a|one|two|three) (?:half|third|quarter|fourth|fifth|sixth|eighth|tenth)s?|half|\\d+/\\d+|\\d+%)'
_時單 = '(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)'
_代主 = {'he', 'she', 'it', 'they'}
_所有 = {'his': 'he', 'her': 'she', 'its': 'it', 'their': 'they'}
_受 = {'him': 'he', 'her': 'she'}
_不當人名 = {'The', 'A', 'An', 'He', 'She', 'It', 'They'} | {w.split()[0].capitalize() for w in _表['之後'] + _表['之前'] + _表['加強']}
件 = namedtuple('件', '段 連 從句')

@lru_cache(maxsize=4096)
def _動(w: str):
    r = 詞形.查動詞(w) if re.fullmatch('[a-z]+', w) else None
    return (r['原形'], r['形']) if r else None

def 過去跟原來一樣(動: str) -> bool:
    return _過去(動) == 動

def _過去(原: str) -> str:
    return 詞形.動詞變化(原)['過']

def _照主句(主文: str, 主: str):
    後 = 主文[len(主):].split()
    動 = _動(後[0]) if 後 else None
    return (lambda 原: 詞形.動詞變化(原)['三']) if 動 and 動[1] == '三' and (動[0] not in ('have', 'be')) else _過去

def _主(文: str) -> str:
    字 = 補省略._詞(文)
    n = 補省略._主長(字)
    return ' '.join(字[:n]) if n else ''

def _被動(字: list) -> int:
    return next((i + 1 for i in range(1, len(字) - 1) if 字[i] in ('was', 'were', 'is', 'are', 'being') and (v := _動(字[i + 1])) and (v[1] in ('過', '分'))), 0)

def _有數量(文: str) -> bool:
    文 = re.sub(f'\\b{_數} {_時單}\\b|\\bin half\\b|\\b(?:one|half) (?:day|time)\\b', ' ', 文)
    return bool(re.search(f'(?<![\\w.]){_數}(?!\\w)|\\b{_份}\\b', 文))

class _塊們:

    def __init__(self, 文: str, 位: int):
        self.塊 = [(文, 位)]

    def __str__(self):
        return ''.join((t for t, _ in self.塊))

    def 換(self, 起: int, 迄: int, 新: list):
        出, i, 放 = ([], 0, False)
        for t, p in self.塊:
            j = i + len(t)
            if i < 起:
                出.append((t[:起 - i], p))
            if not 放 and j >= 起:
                出 += 新
                放 = True
            if j > 迄:
                k = max(迄 - i, 0)
                出.append((t[k:], None if p is None else p + k))
            i = j
        self.塊 = [x for x in 出 if x[0]]

def _是單(名: str) -> bool:
    return not re.search(' and |^(?:they|these|those)$', 名, re.I)

def _類(名: str) -> str:
    if not _是單(名):
        return '群'
    return '人' if re.match('[A-Z]', 名) and (not re.match('(?:The|A|An|One|Another|His|Her|Its|Their|\\d)\\b', 名)) else '東西'

def _對得上(代: str, 名: str) -> bool:
    if 代 == 'they':
        return _類(名) == '群'
    if 代 == 'it':
        return _類(名) == '東西' and (not re.match(f'{_數} ', 名))
    if _類(名) != '人':
        return bool(re.match('(?i)(?:the|a|an) (?:boy|girl|man|woman|teacher|farmer|baker|student|child|chef|worker)\\b', 名))
    import 每句出事實
    return 每句出事實._人性別(名.split()[0]) in ('f' if 代 == 'she' else 'm', None)

def _人名們(文: str) -> set:
    return {m[0] for m in re.finditer('(?<![.!?] )(?<!^)\\b[A-Z][a-z]+\\b|^[A-Z][a-z]+\\b', 文)} - _不當人名

def _補代(塊: _塊們, 名: str, 位: int, 他們: set, 連: list) -> None:
    文 = str(塊)
    for m in reversed(list(re.finditer('(?i)\\b(he|she|it|they|him|his|her|its|their)\\b', 文))):
        低 = m[1].lower()
        格 = '主' if 低 in _代主 else '受' if 低 == 'him' or (低 == 'her' and (not re.match(' [a-z\\d]', 文[m.end():]))) else '的'
        代 = 低 if 格 == '主' else _受[低] if 格 == '受' else _所有[低]
        if not _對得上(代, 名) or any((_對得上(代, x) for x in 他們 if x != 名)):
            continue
        塊.換(m.start(), m.end(), [(名, 位)] + ([("'s", None)] if 格 == '的' else []))
        連.append((格, 名, 位))

def _數後的物(文: str):
    出 = []
    for m in re.finditer(f'(?<![\\w.$:]){_數}(?!\\w|:\\d)', 文):
        if m[0].startswith('$') or '/' in m[0] or re.match(f' (?:{_時單}|times|as|percent)\\b|%', 文[m.end():]):
            continue
        字 = [m[0], *補省略._詞(文[m.end():])]
        物, _ = 補省略._數後(字, 0)
        物 = 物 if 物 and (not (len(物) == 1 and 物[0] in ('left', 'remaining', 'now', 'still', 'away', 'was', 'were'))) else []
        for i, w in enumerate(物):
            if i and (w in ('was', 'were', 'is', 'are', 'had', 'has', 'being') or ((v := _動(w)) and v[1] in ('過', '分') and (not 物[i + 1:]))):
                物 = 物[:i]
                break
        if 物 and 物[0] in ('was', 'were', 'is', 'are', 'had', 'has', 'being'):
            物 = []
        物 = [w for i, w in enumerate(物) if not (i == len(物) - 1 and w in ('left', 'now', 'remaining', 'still'))]
        if re.match(' (?:more|other)\\b', 文[m.end():]):
            物 = []
        出.append((m.end(), ' '.join(物), m.end() + 1))
    return 出

def _補物(少: _塊們, 多文: str, 多位: int, 連: list) -> None:
    物們 = {(物, 起) for _, 物, 起 in _數後的物(多文) if 物}
    if len({物 for 物, _ in 物們}) != 1:
        return
    物, 起 = min(物們, key=lambda x: x[1])
    文 = str(少)
    for 迄, 有, _ in reversed(_數後的物(文)):
        if not 有 and (not re.match(' of\\b', 文[迄:])):
            if (m := re.match(' more\\b', 文[迄:])):
                迄 += m.end()
                if re.match(f' {re.escape(物)}\\b', 文[迄:]):
                    continue
            少.換(迄, 迄, [(' ', None), (物, 多位 + 起)])
            連.append(('物', 物, 多位 + 起))

def _原樣(句: str) -> list:
    return [件(段([(句, 0)]), [], False)]

def 切(句: str) -> list:
    s = 句.rstrip()
    尾 = s[len(s.rstrip('.!')):] or '.'
    s = s.rstrip('.!')
    if s.endswith('?') or '"' in s or re.search(f"(?i)\\b(?:{'|'.join(_表['還沒發生'])})\\b|n't\\b|\\bnot\\b", s):
        return _原樣(句)
    接 = '|'.join((re.escape(w) for w in sorted(_表['之後'] + _表['之前'], key=len, reverse=True)))
    強 = '|'.join((re.escape(w) for w in sorted(_表['加強'], key=len, reverse=True)))
    們 = list(re.finditer(f'(?i)\\b(?:(?:{強}) )?({接})\\b', s))
    if len(們) != 1:
        return _原樣(句)
    m, 接詞 = (們[0], 們[0][1].lower())
    if m.start() == 0:
        從起 = m.end() + 1
        選 = [k for k in re.finditer(', ', s) if _主(s[k.end():])]
        if not 選:
            return _原樣(句)
        從, 主起 = (s[從起:選[0].start()], 選[0].end())
        主文 = s[主起:]
    else:
        主起, 主文 = (0, s[:m.start()].rstrip(' ,'))
        從起, 從 = (m.end() + 1, s[m.end() + 1:])
        if re.search(f'\\b{_數} {_時單}$|\\b(?:an?|the) (?:hour|minute|day|week|month|year|moment)$', 主文):
            return _原樣(句)
    主 = _主(主文)
    if not 主 or re.search('\\b(?:and|or|but|which|that|who)$', 主文) or (not _有數量(從)) or re.match(f'(?i){_數} {_時單}\\b', 從) or re.search('[,;] (?!and\\b)', 從 if m.start() else ''):
        return _原樣(句)
    從塊, 主塊, 從連, 主連 = (_塊們(從, 從起), _塊們(主文, 主起), [], [])
    主位, 字 = (主起 + 主文.index(主.split()[0]), 補省略._詞(從))
    從主 = _主(從)
    名主, 名從 = (re.sub('^(?:A|An|a|an) ', 'the ', 主), re.sub('^(?:A|An|a|an) ', 'the ', 從主))
    if (v := _動(字[0])) and v[1] == '進' and (not 從主):
        if v[0] == 'have' and len(字) >= 2 and (v2 := _動(字[1])) and (v2[1] in ('分', '過')) and (v2[0] not in ('be', 'have')):
            if 主.lower() in ('there', 'it') and v2[0] != 'receive':
                return _原樣(句)
            k2 = re.match(f'{re.escape(字[0])}\\s+{re.escape(字[1])}\\b', 從)
            if not k2:
                return _原樣(句)
            從塊.換(0, k2.end(), [(名主 if 主.lower() not in _代主 else 主, 主位), (' ', None), (_過去(v2[0]), 從起 + k2.end() - len(字[1]))])
            從連.append(('主', 主, 主位))
        else:
            if v[0] in ('be', 'have') or (主.lower() in ('there', 'it') and v[0] != 'receive'):
                return _原樣(句)
            做 = _照主句(主文, 主) if m.start() == 0 else _過去
            從塊.換(0, len(字[0]), [(名主 if 主.lower() not in _代主 else 主, 主位), (' ', None), (做(v[0]), 從起)])
            for k in reversed(list(re.finditer('\\b(?:and|then) ([a-z]+ing)\\b', str(從塊)))):
                if (w := _動(k[1])) and w[1] == '進':
                    從塊.換(k.start(1), k.end(1), [(做(w[0]), None)])
            從連.append(('主', 主, 主位))
    elif 從主 or re.match(f'{_數}|{_份}', 從):
        動們 = [w for w in 字[1:] if (v := _動(w)) and v[1] in ('過', '分', '三', '助', '原')]
        if not 動們 or (not _被動(字) and (not 從主 or re.match('(?i)(?:the|a|an|any|another) \\d+%', 從))):
            return _原樣(句)
        if (k := re.search('\\b(?:had|has|have) ([a-z]+)\\b', 從)):
            if (v := _動(k[1])) and v[1] in ('分', '過') and (v[0] != 'have'):
                從塊.換(k.start(), k.end(), [(_過去(v[0]), 從起 + k.start(1))])
        elif (k := re.search('\\bbeing ([a-z]+)\\b', 從)):
            if (v := _動(k[1])) and v[1] in ('分', '過'):
                系 = 'was' if re.match('(?i)(?:1|a|an|one)\\b', 從) else 'were'
                從塊.換(k.start(), k.end(), [(f'{系} {k[1]}', 從起 + k.start(1))])
    else:
        return _原樣(句)
    if 從主 and 從主.lower() not in _代主 and (not _有數詞頭(從主)):
        _補代(主塊, 名從, 從起 + 從.index(從主.split()[0]), _人名們(從), 主連)
        for 他 in sorted(_人名們(從) - {從主.split()[0]}):
            _補代(主塊, 他, 從起 + re.search(f'\\b{他}\\b', 從).start(), _人名們(從), 主連)
    elif 主.lower() not in _代主 and 主.lower() != 'there':
        _補代(從塊, 名主, 主位, _人名們(主文), 從連)
    if 從主 and 從主.lower() not in _代主 and (主.lower() not in _代主 | {'there'}):
        _補代(從塊, 名主, 主位, _人名們(主文) | _人名們(從), 從連)
    _補物(從塊, 主文, 主起, 從連) if any((not 物 for _, 物, _ in _數後的物(str(從塊)))) else None
    _補物(主塊, 從, 從起, 主連) if any((not 物 for _, 物, _ in _數後的物(str(主塊)))) else None
    字 = 補省略._詞(str(從塊))
    if (i := _被動(字)) and i == len(字) - 1 and (_類(主) == '東西') and (主.lower() not in ('it', 'there')):
        原 = _動(字[i])[0]
        介 = 'to' if 原 in _表['進去'] else 'from' if 原 in _表['出來'] else None
        if 介 and (not re.search("'s\\b", str(從塊))):
            數頭 = re.match(f'{_數} ', 名主)
            從塊.塊 += [(f' {介} the ', None), (名主[數頭.end():], 主位 + 數頭.end())] if 數頭 else [(f' {介} ', None), (名主, 主位)]
            從連.append(('去' if 介 == 'to' else '來', 主, 主位))
    從件, 主件 = (件(_收(從塊, 尾, len(s)), 從連, True), 件(_收(主塊, 尾, len(s)), 主連, False))
    return [從件, 主件] if 接詞 in _表['之後'] else [主件, 從件]

def 留著的(句: str) -> list:
    if not (留字 := {w for w in re.findall('[a-z]+', 句) if (v := _動(w)) and v[0] in _表['留著'] and (v[1] in ('過', '三'))}):
        return []
    們 = 補省略.補(句)
    留 = [k for k, (x, _) in enumerate(們) if (主 := _主(str(x))) and any((_只有幾個(str(x)[len(主):], w) for w in 留字))]
    if len(留) != 1 or len(們) < 2 or any(({*補省略._詞(str(x).lower())} & 用處的字('其餘') for x, _ in 們)):
        return []
    段落, 連 = 們.pop(留[0])
    文 = str(段落)
    主 = _主(文)
    if not all((_主(str(x)) == 主 and _有數量(str(x)) and _拿出去(str(x)) for x, _ in 們)):
        return []
    塊 = _塊們('', None)
    塊.塊 = list(段落.塊)
    m = re.search(f"\\b(?:{'|'.join(留字)})\\b", 文)
    塊.換(len(文) - 1, len(文) - 1, [(' ' + 字表()['問法的字']['剩下'][0], None)])
    塊.換(m.start(), m.end(), [('had' if _動(m[0])[1] == '過' else 'has', 段落.原位(m.start()))])
    return [件(x, 線, False) for x, 線 in [*們, (段(塊.塊), 連 if any((格 == '主' for 格, *_ in 連)) else [*連, ('主', 主, 段落.原位(0))])]]

def _只有幾個(文: str, 留: str) -> bool:
    文 = 文.rstrip(' .!')
    們 = _數後的物(文)
    return len(們) == 1 and re.fullmatch(f' {留} {_數}', 文[:們[0][0]]) is not None and (文[們[0][0]:].strip() == 們[0][1])

def _拿出去(文: str) -> bool:
    from 移轉讀者 import 動詞表
    詞們 = 補省略._詞(文)
    for i, w in enumerate(詞們):
        if (v := _動(w)) and v[1] != '助':
            表 = 動詞表()
            小 = next((x for x in 詞們[i + 1:] if f'{v[0]} {x}' in 表), None)
            原 = f'{v[0]} {小}' if 小 else v[0]
            return 原 in 表 and 表[原][1] == '失'
    return False

def _有數詞頭(主: str) -> bool:
    return bool(re.match(f'{_數}\\b|{_份}\\b', 主))

def _收(塊: _塊們, 尾: str, 位: int) -> 段:
    們 = 塊.塊
    t, p = 們[0]
    尾 = 尾[1:] if 們[-1][0].endswith('.') and 尾.startswith('.') else 尾
    return 段([(t[0].upper() + t[1:], p), *們[1:], (尾, 位)])

def 組後(段文: str, 新: list, 句前: list, 行們: list, 前句們: list, 報數: bool) -> list:
    import 螺旋語 as 語
    句行 = [x for x in 新 if 語.種類(x) == '句']
    if not 排得進(段文, 前句們):
        return [*句行, 語.行('不懂', '讀者指揮', '前面說的是現在，這件事在那之前', 段文)]
    if (怎 := 講過(句前, 行們, 新, 報數)) == '新的':
        return 新
    return 句行 + ([語.行('丟', 段文, '前面那句剛講過，是同一件', '讀者指揮')] if 怎 == '同一件' else [語.行('不懂', '讀者指揮', '前面講過一樣的事，分不出是不是同一件', 段文)])

def 排得進(段文: str, 前句們: list) -> bool:
    if not any(((v := _動(w)) and v[1] in ('過', '分') for w in 補省略._詞(段文))):
        return True
    if re.search('(?i)\\b(?:is|are) ', 段文):
        return True
    return not any((re.search('\\b(?:has|have|is|are|now|contains?|holds?|owns?)\\b', x) for x in 前句們))

def 講過(句前: list, 行們: list, 新: list, 報數: bool) -> str:
    from 事實種類 import 拿
    from 看表 import 事實們, 指揮帳
    前, 後 = (指揮帳(句前), 指揮帳([*行們, *新]))
    舊們, 新事 = ([f for f in 前.事實 if f[0] != '早於'], [f for f in 事實們(新) if 拿(f[0]).是事件])

    def 同(a, b):
        return a == b or (a in 後.填 and 同(後.填[a], b)) or (b in 後.填 and 同(a, 後.填[b])) or (a in 後.未定 and b in 後.未定[a]) or (b in 後.未定 and a in 後.未定[b])
    像 = [k for k, f in enumerate(舊們) for g in 新事 if f[0] == g[0] and all((同(a, b) for a, b in zip(f[3:7], g[3:7])))]
    if not 像:
        return '新的'
    本句 = [f for f in 事實們(行們[len(句前):]) if f[0] != '早於']
    if 像[-1] == len(舊們) - 1:
        return '同一件' if len(新事) == 1 and (not 本句) else '分不出'
    return '新的' if 報數 and all((拿(f[0]).說有多少 for f in 舊們[像[-1] + 1:])) else '分不出'
