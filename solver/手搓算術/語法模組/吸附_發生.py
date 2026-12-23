# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
import 螺旋語 as 語
_表 = json.loads((Path(__file__).resolve().parent / '吸附_發生.json').read_text(encoding='utf-8'))
_片 = _表['正則片段']
_問現在 = re.compile('\\b(?:now|currently|today|at the moment|at present|so far)\\b', re.I)
_問以後 = re.compile('\\b(?:(?-i:will)|tomorrow|next (?:day|week|month|year)|tonight)\\b', re.I)
_問別的 = re.compile("\\b(?:if|would|plan(?:s|ned)?|want(?:s|ed)?|than|instead|not|more does|more did|supposed)\\b|n't", re.I)
_不定 = re.compile('\\b(?:' + '|'.join(map(re.escape, _表['不確定詞'])) + ')\\b', re.I)

def _變(原形: str, 形: str) -> str:
    低, 尾 = (原形.lower(), _表['規則變位尾碼'])
    if 低 in _表['動詞變位表']:
        return _表['動詞變位表'][低][形]
    import 題文正規
    if 形 == '過去':
        return 題文正規.過去式(低)
    return 低 + 'es' if re.search('(?:s|x|z|ch|sh|o)$', 低) else 低[:-1] + 'ies' if re.search('[^aeiou]y$', 低) else 低 + 's'

def _是動詞(詞: str, 標: dict) -> bool:
    import 詞形
    if 詞.lower() in _表['動詞變位表']:
        return True
    形 = 詞形.動詞還原(詞.lower())
    return bool(形) and (not 詞[0].isupper()) and (標['詞型'] == '前副詞' or 形[0] == 詞.lower())

def _掛一句(號: int, 句: str):
    for 條 in _表['必拒規則']:
        if (m := re.search(條['正則'], 句, re.I)):
            return (句, None, 語.行('不懂', '有沒有發生', m[0].lower(), 句))
    if 句.endswith(_片['問句尾符']) or re.match('(?i)if\\b', 句) or re.search('(?i)\\bif\\b', 句):
        return (句, None, None)
    if (m := re.search(_片['縮寫'], 句)):
        句 = 句[:m.start()] + f'{m[1]} will {m[2]}' + 句[m.end():]
    for 標 in _表['未實現標記表']:
        式 = re.compile(_片['詞界前'] + re.escape(標['詞']) + _片['詞界配動詞後'], re.I)
        m = 式.search(句)
        while m and (not _是動詞(m[1], 標)):
            m = 式.search(句, m.start() + 1)
        if not m:
            continue
        if m[1].lower() in _表['狀態動詞']:
            continue
        前 = re.findall(_片['英文詞'], 句[:m.start()])
        主 = (前[-1] if 前 else '').lower()
        複 = 主 in {w.lower() for w in _表['複數或非三單主詞']}
        動 = m[1] if 標['詞型'] == '前副詞' else _變(m[1], '過去') if 標['時態傾向'] == '過去' else m[1] if 複 else _變(m[1], '三單')
        細 = '可能' if _不定.search(句) and 標['細'] == '將會' else 標['細']
        return (句[:m.start()] + 動 + 句[m.end():], 語.行('掛', f'句{號}', 動, f'未實現={細}', 標['詞']), None)
    return (句, None, None)

def 掛(信: str) -> str:
    _, 行們 = 語.拆信(信)
    if 語.取(行們, '不懂') or any((x['狀態'].startswith('未實現') for x in 語.取欄(行們, '掛'))):
        return 信
    出, 掛們, 疑們 = ([], [], [])
    for i, 句 in enumerate(re.split(_片['分句'], ' '.join(語.取(行們, '文'))), 1):
        淨, 掛行, 疑 = _掛一句(i, 句)
        出.append(淨)
        掛們 += [掛行] if 掛行 else []
        疑們 += [疑] if 疑 else []
    其他 = [x for x in 行們 if 語.種類(x) not in ('文',)]
    return 語.組信([語.行('文', ' '.join(出)), *其他, *(疑們 or 掛們)])
_問剩 = re.compile('\\b(?:left|remain(?:s|ing)?|still)\\b', re.I)
_問要做 = re.compile('\\b(?:must|should|can|could|needs?|has to|have to)\\b', re.I)
_理由 = re.compile('\\b(?:because|since|as|even though|although|though) .*', re.I)
_也許已 = re.compile('\\b(?:might|may|could)(?: not)? have (?!to\\b)[a-z]+\\b[^.?!]*\\d', re.I)
_二選一 = re.compile('\\d[^.?!]*\\b(?:into|in|to|from|on) (?P<甲>(?:the )?[A-Za-z]+(?: [A-Z0-9]\\b)?) or (?:(?:into|in|to|from|on) )?(?P<乙>(?:the )?[A-Za-z]+(?: [A-Z0-9]\\b)?)')

def _說不準(題: str, 問: str) -> str | None:
    身 = 題[:題.rfind(問)] if 問 in 題 else 題
    if (m := _也許已.search(身)):
        return f'【規則守門】「{m[0][:60]}」也許發生、也許沒有，現在的數不能答'
    if (m := _二選一.search(身)) and (m['甲'] in 問) != (m['乙'] in 問):
        return f"【規則守門】「{m['甲']} or {m['乙']}」不知道是哪一個，只問其中一個不能答"
    return None

def _去掉那半(句: str, 詞: str):
    段們 = re.split(',\\s*(?:and|but)\\s+|\\s+but\\s+', 句)
    if len(段們) == 1:
        return (None, not re.search('\\band\\b|\\bof (?:them|the|his|her|their|it|these|those)\\b', 句, re.I))
    留 = [d for d in 段們 if 詞.lower() not in d.lower()]
    if len(留) != len(段們) - 1:
        return (None, False)
    for d in 留:
        if re.search('\\b(?:them|it|those)\\b', d) or not re.match('(?i)(?:he|she|they|his|her|their|the|an?)\\b [a-z]|[A-Z][a-z]+ |\\d+ .*\\b(?:was|were|is|are)\\b', d):
            return (None, False)
    return ('. '.join((d[0].upper() + d[1:].rstrip('.') for d in 留)) + '.', True)
_帶量 = re.compile('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|dozen|half|twice|double|triple|third|quarter|all|each|every|per|rest|remaining|more|less|fewer|same|only|another|both|times|if|percent)\\b|%', re.I)
_人主 = '(?:he|she|they|it|(?-i:[A-Z][a-z]+)|(?:the|his|her|their) [a-z]+)'
_理由尾 = re.compile(f',? (?:because|since) (?P<理>{_人主} [a-z]+\\b[^,.;]*)(?=[.]$)', re.I)
_理由頭 = re.compile(f'^(?:Because|Since|Although|Though|Even though) (?P<理>{_人主} [a-z]+\\b[^,.;]*), (?=(?-i:[A-Z][a-z]+ [a-z]+ ))', re.I)

def 不念理由(題: str) -> str:
    片 = re.split(f"({_片['分句']})", 題)
    for i, s in enumerate(片):
        if s.endswith('?') or not re.search('\\d', s):
            continue
        for 式 in (_理由尾, _理由頭):
            if (m := 式.search(s)) and (not _帶量.search(m['理'])):
                t = s[:m.start()] + s[m.end():]
                if re.search('\\d', t) and (not re.match('(?i)(?:and|but)\\b', t)):
                    s = t
        片[i] = s
    return ''.join(片)

def 照問句(題: str):
    題 = 不念理由(題)
    信 = 掛(語.組信([語.行('文', 題)]))
    _, 行們 = 語.拆信(信)
    掛們 = [x for x in 語.取欄(行們, '掛') if x['狀態'].startswith('未實現')]
    句們 = re.split(_片['分句'], 題)
    if (拒 := _說不準(題, 句們[-1])):
        return (題, 拒)
    if not 掛們:
        return (題, None)
    原 = re.split(_片['分句'], 題)
    淨 = re.split(_片['分句'], 語.取(行們, '文')[0])
    問 = 原[-1]
    if not 問.endswith('?') or _問別的.search(問) or len(原) != len(淨):
        return (題, None)
    問 = 問[m.start():] if (m := re.search('(?i)\\bhow\\b|\\bwhat\\b', 問)) else 問
    if _問要做.search(問):
        return (題, None)
    現, 後 = (bool(_問現在.search(問)), bool(_問以後.search(問)))
    剩 = bool(_問剩.search(問))
    if 現 == 後 and (not 剩):
        return (題, None)
    出 = list(原)
    for x in 掛們:
        i, 細 = (int(x['句'].lstrip('句')) - 1, x['狀態'].split('=')[1])
        if 細 == '否定' and re.search('(?:\\b(?:all|half|most|every|entire|whole)\\b|\\d%|\\d/\\d+ of)', 原[i], re.I) and (現 or 剩):
            return (題, f"【規則守門】沒有{x['原字']}全部／一定比例，不代表都沒有，剩多少沒說：{原[i][:80]}")
        if not re.search('\\d', 原[i]) or re.search('\\binstead\\b', 原[i], re.I) or (細 == '打算' and re.search('\\bbut\\b', 原[i])):
            return (題, None)
        if (理 := _理由.search(原[i])) and re.search(f"\\b{re.escape(x['原字'])}\\b", 理[0], re.I) and re.search('\\d', 原[i][:理.start()]):
            continue
        if 細 == '否定' and x['詞'].lower() in ('kept', 'keeps', 'keep', 'left', 'leaves', 'leave', 'had', 'has'):
            return (題, None)
        if 細 == '否定' or 現:
            出[i], 可 = _去掉那半(原[i], x['原字'])
            if not 可:
                return (題, None)
        elif 剩:
            return (題, None)
        elif 細 == '將會':
            出[i] = 淨[i]
        elif 細 == '打算':
            return (題, None)
        else:
            return (題, f"【規則守門】「{x['原字']}」說不準會不會發生，問以後的數不能答：{原[i][:80]}")
    return (' '.join((s for s in 出 if s)), None)
