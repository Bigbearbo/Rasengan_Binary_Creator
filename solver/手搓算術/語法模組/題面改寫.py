# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
import 題文正規
import 題文正規_擴充

def 題文空白縮成一個(q: str) -> str:
    return re.sub('[\\s\u3000]+', ' ', str(q or '')).strip()

def 問多幾元說法一致(前題: str, 正題: str) -> str:
    if 正題 != 前題 and ' dollars as ' in 正題:
        正題 = re.sub('\\bHow much more money (does|do|did|will)\\b', 'How many more dollars \\1', 正題)
    return 正題

def 題面正規化(q: str, 事實表改寫: bool=True) -> str:
    if 事實表改寫 and 'either' in q.lower():
        import 明示二分
        q = 明示二分.正規(q)
    import 每句出事實
    try:
        from 句子成分 import 複合數詞正規
        q = 複合數詞正規(q)[0]
    except Exception:
        pass
    try:
        _工 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '工具')
        if _工 not in sys.path:
            sys.path.append(_工)
        import 訂正吸收 as _訂
        q = _訂.生字正規化(q)[0]
    except Exception:
        pass
    if os.environ.get('指揮前置_骨架生字', '1') != '0':
        try:
            import 骨架 as _骨
            q = _骨.生字正規(q)[0]
        except Exception:
            pass
    _十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
    _個 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}
    q = re.sub('(?<![-A-Za-z])(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(one|two|three|four|five|six|seven|eight|nine)\\b(?!-)', lambda m: str(_十[m.group(1).lower()] + _個[m.group(2).lower()]), q, flags=re.I)
    import 思考迴圈_題面 as _面
    q = _面.正規(q)
    q = 每句出事實.並列展開(q)
    import 教材
    並列集合 = 教材.規則('並列集合')
    並列集合.標記(q)
    q = 只換改到的句(q, 每句出事實.動名前置攤開)
    q = 只換改到的句(q, 題文正規.事件正規)
    q = 只換改到的句(q, 題文正規.關係子句拆)
    q = 只換改到的句(q, 並列集合.各自代稱)
    q = 只換改到的句(q, 題文正規.各自分數)
    q = 只換改到的句(q, 題文正規.各自比較展開)
    q = 只換改到的句(q, 題文正規.被動雙賓)
    q = 只換改到的句(q, 題文正規.被動施事)
    q = 只換改到的句(q, 題文正規.被動未知得失)
    q = 只換改到的句(q, 題文正規.否定類別問)
    q = 只換改到的句(q, 題文正規.省略與倍數還原)
    q = 題文正規_擴充.套用全部(q, 只換改到的句)
    q = 題文正規.單位統一(q)
    if not 事實表改寫:
        return q
    import 世界事實 as _W
    q = 只換改到的句(q, _W.指錢與who子句)
    q = 只換改到的句(q, _W.裸數錢單位)
    q = 只換改到的句(q, _W.多價各展開)
    q = 只換改到的句(q, _W.率句改寫)
    import 率時長
    q = 只換改到的句(q, 反義問句換成否定問)
    q = 只換改到的句(q, 題文正規.否定部分)
    q = 只換改到的句(q, 題文正規.時段同指)
    q = 只換改到的句(q, 題文正規.比例說法)
    q = 只換改到的句(q, 題文正規.容量句)
    q = 只換改到的句(q, 題文正規.合計代稱)
    q = 只換改到的句(q, 題文正規.親屬同位)
    q = 只換改到的句(q, 題文正規.泛稱回指)
    q = 只換改到的句(q, 題文正規.住距干擾)
    q = 只換改到的句(q, 題文正規.屬性干擾)
    q = 只換改到的句(q, 題文正規.餘下分句)
    q = 只換改到的句(q, 題文正規.加入代稱)
    q = 只換改到的句(q, 題文正規.歸屬句)
    import 省略指回
    q = 只換改到的句(q, lambda x: 省略指回.填(x)[0])
    q = 只換改到的句(q, 題文正規.自家收藏)
    q = 只換改到的句(q, 題文正規.他人所有物)
    q = 只換改到的句(q, 題文正規.各有)
    q = 題文正規.鐘點區間(q)
    q = 只換改到的句(q, 題文正規.圈數句)
    q = 只換改到的句(q, 題文正規.部分反推)
    q = 只換改到的句(q, 題文正規.述語分類)
    q = 只換改到的句(q, 題文正規.合稱量問)
    q = 只換改到的句(q, 題文正規.時段前)
    q = 只換改到的句(q, 率時長.率乘時長)
    q = 只換改到的句(q, 題文正規.同句them還原)
    q = 只換改到的句(q, 題文正規.被動分詞前置量)
    import 問句讀法 as _問讀
    q = 只換改到的句(q, _問讀.問句換說)
    return q
_切在句間空白 = re.compile('(?<=[.!?])(\\s+)')

def 反義問句換成否定問(q: str) -> str:
    import 吸附句讀者 as 吸
    句 = 題文正規.切句(q.strip(), '舊無問號')
    if len(句) < 2:
        return q
    問, 身 = (句[-1], ' '.join(句[:-1]))
    for a, b, _ in 吸._反義對:
        mq = re.search('(?i)\\b(are|were|is|was) (?:still )?(' + a.pattern.removeprefix('(?i)') + ')(?=\\s*(?:today|now)?\\s*\\?)', 問)
        mb = re.search('(?i)(?:%|\\b(?:half|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?|\\d+/\\d+)) of (?:the |his |her |their |its )?[a-z]+ (?:are|were|is|was) (' + b.pattern.removeprefix('(?i)') + ')\\b', 身)
        if mq and mb and (not b.search(問)):
            return ' '.join(句[:-1] + [問[:mq.start(2)] + 'not ' + mb.group(1) + 問[mq.end(2):]])
    return q

def 只換改到的句(q: str, 改寫) -> str:
    新 = 改寫(q)
    if 新 == q:
        return q
    片 = _切在句間空白.split(q)
    原句 = 片[0::2]
    新句 = [s for s in 題文正規.切句(新)]
    n, m = (len(原句), len(新句))
    i = 0
    while i < min(n, m) and 原句[i].strip() == 新句[i]:
        i += 1
    j = 0
    while j < min(n, m) - i and 原句[n - 1 - j].strip() == 新句[m - 1 - j]:
        j += 1
    中 = ' '.join(新句[i:m - j])
    左 = ''.join(片[:2 * i])
    右 = ''.join(片[2 * (n - j):]) if j else ''
    if not 中:
        if not 右:
            return 左.rstrip()
        return 左 + 右 if 左 else 右
    if 左 and (not 左[-1].isspace()):
        左 += ' '
    if 右:
        中 += 片[2 * (n - j) - 1] if n - j > 0 else ' '
    return 左 + 中 + 右
