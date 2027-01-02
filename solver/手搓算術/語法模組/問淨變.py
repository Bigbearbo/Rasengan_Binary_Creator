# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 看表 import 事實們, 指揮帳
我 = '問淨變'
_數 = '\\d+(?:/\\d+|\\.\\d+)?'
_問 = re.compile("(?i)^what (?:is|was|were|are) (?P<誰>the|his|her|its|their|[A-Z][a-z]+'s|the [a-z]+'s) (?:overall |total )?net (?P<哪>change|gain|increase|loss|decrease|profit)(?: (?:in|of) (?P<東西>.+?))??(?P<處> (?:at|inside|from|for|over|during|after|by) .+)?\\?$")
_問二 = re.compile("(?i)^by how (?:many (?P<東西>[a-z]+)|much) did (?P<誰>the|his|her|its|their|[A-Z][a-z]+'s|the [a-z]+'s) [a-z]+(?: [a-z]+)? (?P<哪>change|increase|grow|decrease|shrink) (?:overall|in all|in total|altogether)(?P<處> .+)?\\?$")
_問三 = re.compile('(?i)^how (?:many dollars|much(?: money)?) (?:has|have|had|did) (?P<誰>[a-z]+(?: [a-z]+)?) (?P<動>[a-z]+) (?:net|on net|after refunds?)(?: (?:overall|in all|in total|altogether))?\\?$')
_倒 = ('loss', 'decrease', 'shrink')

def _進出(行們: list) -> list:
    import 放在別處
    from 看表 import 換空格
    出, 源, 帳 = ([], {x.split()[1]: x.split()[4] for x in 行們 if x.startswith('(源 ')}, 指揮帳(行們))
    錢們 = {f[5] for f in 事實們(行們) if f[0] == '率' and f[5] in 帳.提過 and (帳.提過[f[5]].類 == '錢')}
    表 = [f for f in 事實們(行們) if f[0] != '源']
    if len(錢們) == 1:
        表 = 放在別處.花錢買([換空格(f, 帳.填) for f in 表], ['量', '', '', '', 錢們.copy().pop(), 'x'])
    移們 = [f for f in 表 if f[0] == '移轉']
    for f in 表:
        if f[0] == '量' and (not 出):
            continue
        if f[0] == '做' and any((g[0] in ('移轉', '率') and f[5] in g[3:6] for g in 事實們(行們))):
            continue
        if f[0] == '移轉' and (f[3] == '外') != (f[4] == '外') and re.fullmatch(_數, str(f[6])):
            戶頭 = 源[f[1]].endswith(('·存', '·提'))
            if 戶頭 != any((源[g[1]].endswith(('·存', '·提')) for g in 移們)):
                return []
            號 = 1 if (f[3] == '外') != 戶頭 else -1
            出.append((號, f[4] if f[3] == '外' else f[3], f[5], f[6]))
        elif f[0] == '升降' and f[4] == '無' and (f[6] == '差') and re.fullmatch(_數, str(f[8])):
            出.append((1 if f[5] == '升' else -1, f[3], '', f[8]))
        else:
            return []
    填 = 指揮帳(行們).填
    誰們, 物們 = ({填.get(x[1], x[1]) for x in 出}, {填.get(x[2], x[2]) for x in 出 if x[2]})
    return 出 if len(出) > 1 and len([x for x in 誰們 if not x.startswith('空')]) <= 1 and (len(物們) == 1) else []

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    m, 花 = (_問.match(問句) or _問二.match(問句), _問三.match(問句))
    if 花:
        import 詞形
        from 基本.查 import 動作是
        if (詞形.動詞原形(花['動'].lower()) or 花['動'].lower()) not in 動作是('付錢', '花錢'):
            return None
    if not (m or 花) or 語.取欄(行們, '不懂'):
        return None
    文 = ' '.join(描述).lower()
    if m and m['東西'] and (not any((w[:4] in 文 for w in re.findall('[a-z]{4,}', m['東西'].lower()) if w != 'number'))):
        return None
    if not (們 := _進出(行們)):
        return None
    號 = -1 if 花 or m['哪'].lower() in _倒 else 1
    式 = ' '.join((f"{('＋' if 向 * 號 > 0 else '－')}{幾}" for 向, _, _, 幾 in 們))
    return {'判': '答', '答': sum((向 * 號 * F(幾) for 向, _, _, 幾 in 們)), '因': '', '選': [語.行('選', '淨變', 式, '進來的減出去的', 我)], '表': f'淨變 ＝ {式}', '問行們': []}
