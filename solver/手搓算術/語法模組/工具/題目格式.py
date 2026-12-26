# -*- coding: utf-8 -*-
import re
_單獨題號 = re.compile('^\\s*(?:#+\\s*)?(?:(?:Q|Problem|Question|題|第)\\s*)?[(（]?\\s*\\d{1,3}\\s*[)）]?\\s*(?:題)?\\s*[:：.．、]?\\s*$', re.I)
_行首題號 = re.compile('^\\s*(?:#+\\s*)?(?:(?:Q|Problem|Question)\\s*\\d{1,3}\\s*[:：.．)）]|第\\s*\\d{1,3}\\s*題\\s*[:：.．、]?|[(（]\\s*\\d{1,3}\\s*[)）]|\\d{1,3}\\s*[.．、)）](?!\\d))\\s*', re.I)
_答案行 = re.compile('^\\s*(?:\\*\\*)?\\s*(?:Answer|Ans|Final answer|答案|標答|解答|正解)\\s*(?:\\*\\*)?\\s*[:：=]\\s*(?:\\*\\*)?\\s*(.+?)\\s*$', re.I)
_保留行 = re.compile('^(?:名|當|則|例|反例|拆|句型|意思|除外|訂正)\\s*[:：]|^[A-Z][A-Za-z0-9_]*\\s*=\\s*\\S|^-{3,}$')
_粗體 = re.compile('[*_`>]{1,3}(?=\\S)|(?<=\\S)[*_`]{1,3}')
註解頭 = ('#', '//', '＃', '／／')

def 是註解(s):
    return s.lstrip().startswith(註解頭)
_整題行 = re.compile('^[A-Z0-9$].*[.!;。！]\\s*\\S.*[?？]$')
_接續頭 = re.compile('^(?:Then|He|She|They|It|His|Her|Their|Its|This|That|These|Those|If|After|Later|Next|Now|Also|And|But|So|How|What|Which|Who|When|Where)\\b')

def _一行一題補斷(行們):
    全 = 單 = 長 = 0
    for l in 行們:
        if l.startswith('答案: '):
            全 += 1
            單 += 長 == 1
            長 = 0
        elif l == '':
            長 = 0
        elif not 是註解(l) and (not _保留行.match(l)):
            長 += 1
    if 全 < 3 or 單 < 全 * 0.7:
        return 行們
    出 = []
    for l in 行們:
        if 出 and _整題行.match(出[-1]) and _整題行.match(l) and (not _接續頭.match(l)):
            出.append('')
        出.append(l)
    return 出

def 整理(文):
    文 = (文 or '').replace('\r', '').replace('\u3000', ' ').replace('\xa0', ' ')
    出 = []

    def 分():
        if 出 and 出[-1] != '':
            出.append('')
    for 行 in 文.split('\n'):
        s = 行.strip()
        if not s:
            分()
            continue
        if _保留行.match(s):
            if not s.startswith('---') and len(出) >= 2 and (出[-1] == '') and 出[-2].startswith('答案: '):
                出.pop()
            出.append(s)
            continue
        if _單獨題號.match(s):
            分()
            continue
        if 是註解(s) and (not _行首題號.match(s)):
            出.append(s)
            continue
        s = _粗體.sub('', s).strip()
        m = _答案行.match(s)
        if m:
            if len(出) >= 2 and 出[-1] == '' and (not 出[-2].startswith(('答案: ', '---'))) and (not 是註解(出[-2])):
                出.pop()
            出.append('答案: ' + m.group(1).strip().strip('*').strip())
            分()
            continue
        if _行首題號.match(s):
            分()
            s = _行首題號.sub('', s, count=1).strip()
            if not s:
                continue
        出.append(s)
    while 出 and 出[-1] == '':
        出.pop()
    return '\n'.join(_一行一題補斷(出))

def 標準化(文):
    題們 = []
    for 塊 in re.split('\\n\\s*\\n', 整理(文)):
        正文, 標 = ([], None)
        for l in 塊.split('\n'):
            l = l.strip()
            if not l or 是註解(l) or _保留行.match(l):
                continue
            m = re.match('^答案:\\s*(.+)$', l)
            if m:
                標 = m.group(1).strip()
            else:
                正文.append(l)
        if 正文:
            題們.append({'題': ' '.join(正文), '標答': 標})
    return 題們
if __name__ == '__main__':
    例 = '**Problem 1.** Tom has 5 apples. He eats 2.\nHow many are left?\n**Answer:** 3\n2) Ann has 3.5 liters of milk. She drinks 1.5 liters. How much is left?\nAnswer: 2\n# 這行是註解\n第3題\n小明有8張卡片，送給弟弟3張，還剩幾張？\n解答：5\n(4) A box has 10 pens.\n---\n5. 12 birds sat on a tree. 4 flew away. How many are left?'
    print(整理(例))
    print('----')
    for x in 標準化(例):
        print(x)
