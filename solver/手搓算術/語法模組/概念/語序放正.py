# -*- coding: utf-8 -*-
import re
from functools import lru_cache
_是 = ('is', 'are', 'was', 'were')
_介 = ('in', 'on', 'at', 'into', 'onto', 'from', 'for', 'to', 'by', 'with', 'inside', 'under', 'of')
_冠 = ('a', 'an', 'the', 'his', 'her', 'their', 'its', 'each', 'every', 'one', 'another')
_代主 = ('he', 'she', 'they', 'it')

@lru_cache(maxsize=4096)
def _動形(字: str) -> str:
    import 詞形
    if 字.lower() == 'have':
        return '原'
    return (詞形.查動詞(字.lower()) or {}).get('形', '') if 字.isalpha() else ''

def _數(字: str) -> bool:
    import 數詞
    return bool(re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?', 字)) or 字.lower() in 數詞.整數詞()

def _人(字: str) -> bool:
    import 句子成分
    return 字[:1].isupper() and 字.isalpha() and 句子成分.是人名(字)

def _名詞(字: str) -> bool:
    return 字.isalpha() and 字.islower() and (not _數(字)) and (字 not in (*_是, *_介, *_冠, *_代主, 'and', 'or', 'than', 'that', 'which', 'who', 'do', 'does', 'did', 'has', 'have', 'had'))

def _幾個塊(詞: list, i: int) -> int:
    j = i + 1 if i < len(詞) and _數(詞[i]) else i
    if j == i:
        if [w.lower() for w in 詞[i:i + 2]] != ['how', 'many']:
            return i
        j = i + 2
    if j < len(詞) and 詞[j] == 'more':
        j += 1
    起 = j
    while j < len(詞) and _名詞(詞[j]) and (j - 起 < 3) and (not (j > 起 and _動形(詞[j]) and (_動形(詞[j]) in ('過', '分', '三') or _幹(詞[j - 1]) != 詞[j - 1]))):
        j += 1
    if j == 起 or (詞[i] not in ('1', '1/2', 'half') and 詞[i].lower() not in ('one', 'a') and (j < len(詞) + 1) and (_幹(詞[j - 1]) == 詞[j - 1]) and (not __import__('基本.換寫', fromlist=['單複同形的']).單複同形的(詞[j - 1])) and ('/' not in 詞[i])):
        return i
    if '/' in 詞[i] and _動形(詞[j - 1]) == '原' and (_幹(詞[j - 1]) == 詞[j - 1]):
        return i
    if j + 1 < len(詞) and 詞[j] == 'of' and _名詞(詞[j + 1]):
        j += 2
    if [w for w in 詞[j:j + 2]] in (['in', 'total'], ['in', 'all']):
        j += 2
    return j

def _誰塊(詞: list, i: int) -> int:
    if i < len(詞) and 詞[i].lower() in _代主:
        return i + 1
    if i < len(詞) and _人(詞[i]):
        j = i + 1
        while j + 1 < len(詞) and 詞[j] == 'and' and _人(詞[j + 1]):
            j += 2
        return j
    if i + 1 < len(詞) and 詞[i].lower() in _冠 and _名詞(詞[i + 1]):
        return i + 3 if i + 3 < len(詞) and _名詞(詞[i + 2]) and _動形(詞[i + 3]) else i + 2
    return i

def _幹(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

def _大(s: str) -> str:
    return s[:1].upper() + s[1:]

def _小頭(詞: list) -> list:
    return [詞[0].lower(), *詞[1:]] if 詞 else 詞

def _一段(詞: list) -> list:
    import 詞形
    if len(詞) < 3:
        return []
    k = _幾個塊(詞, 0) or (2 if [w.lower() for w in 詞[:2]] == ['at', 'least'] and _數(詞[2]) else 0)
    if k == 2 and 詞[0].lower() == 'at':
        k = 2 + _幾個塊(詞[2:], 0)
    if k and k < len(詞) and (詞[0].lower() != 'how'):
        做 = 詞[k] if 詞[k] in ('do', 'does', 'did') else ''
        人起 = k + bool(做)
        人迄 = _誰塊(詞, 人起)
        if 人迄 > 人起 and 人迄 == len(詞) - 1 and (形 := _動形(詞[-1])):
            動 = 詞[-1] if not 做 else (詞形.動詞變化(詞形.動詞原形(詞[-1]) or 詞[-1]) or {}).get({'do': '原', 'does': '三', 'did': '過'}[做], 詞[-1])
            if 做 and 形 == '原' or (not 做 and 形 in ('原', '三', '過')):
                return [*詞[人起:人迄], 動, *_小頭(詞[:k])]
        if 詞[k] in ('has', 'have', 'had') and _人(詞[k + 1] if k + 1 < len(詞) else '') and (_誰塊(詞, k + 1) == len(詞)):
            return [*詞[k + 1:], 詞[k], *_小頭(詞[:k])]
    if (是 := next((i for i, w in enumerate(詞) if w in _是), 0)) and 是 < len(詞) - 1:
        前, 後 = (詞[:是], 詞[是 + 1:])
        頭 = 前[0].lower()
        滿 = _幾個塊(後, 0) == len(後) or _誰塊(後, 0) == len(後) or (len(後) == 1 and _數(後[0])) or (len(後) == 3 and _數(後[0]) and (後[1:] == ['of', 'them']))
        多 = _幹(前[-1]) != 前[-1].lower() or (len(前) > 1 and _數(前[-2]) and (前[-2] not in ('1', 'one')))
        樣 = _動形(頭) in ('過', '分') and (len(前) == 1 or not (len(前) == 2 and 多)) or 頭 in ('absent', 'present', 'missing', 'put') or (_動形(頭) == '進' and len(前) > 1 and (後[0] == 'how' or 多 != (詞[是] in ('are', 'were'))))
        if 頭 in ('holding', 'containing', 'weighing', 'costing') and len(前) > 1 and _數(前[1]) and 滿:
            return [*後, 詞形.動詞變化(詞形.動詞原形(頭))['三' if 詞[是] in ('is', 'was') else '原'], *前[1:]]
        if 樣 and 滿 and (not any((w in _代主 for w in 後))):
            return [*後, 詞[是], *_小頭(前)]
        if 後 == ['it'] and 頭 not in _冠 and (_數(前[0]) or 樣):
            return ['it', 詞[是], *_小頭(前)]
        if 頭 == 'long' and len(前) >= 3 and 滿:
            return [*後, 詞[是], *[w for w in 前[1:] if w != 'by'], 'long']
        if (介 := next((i for i, w in enumerate(前) if w.lower() in ('into', 'onto', 'in', 'on')), None)) is not None and 介 <= 1 and (len(後) > 1) and (_動形(後[0]) in ('過', '分', '原')) and (_幾個塊(後, 1) == len(後)):
            return [*前[:介], *後[1:], 詞[是], 後[0], *_小頭(前[介:])]
    if 詞[-1] in _是 and len(詞) > 2 and (詞[-2] == 'it') and (_數(詞[0]) or 詞[0].lower() in ('full', 'empty')):
        return ['it', 詞[-1], *_小頭(詞[:-2])]
    return []

def _進出(動: str) -> str:
    import 詞形
    from 基本.查 import 動作類
    return {'拿到': '進', '放': '進', '交出去': '出', '用掉': '出'}.get(動作類(詞形.動詞原形(動) or 動), '')

def _子句(身: str) -> str:
    from .閒話 import _量詞表
    塊 = [x.split() for x in 身.split(', ')]
    做 = lambda 字: _動形(字) in ('三', '過') or 字 in ('has', 'had', 'is', 'was')
    沒數 = lambda 字們: not any((_數(w) for w in 字們)) and (not {*字們} & _量詞表()[0] - {'them', 'it', 'its'})
    for i, 段 in enumerate(塊):
        if i == 0 or 段[0] not in ('who', 'which') or len(段) < 2:
            continue
        前, 後 = (塊[i - 1], 塊[i + 1:])
        兩 = next((k for k, w in enumerate(段) if w == 'and' and k > 1 and (k + 1 < len(段)) and 做(段[k + 2] if 段[k + 1] == 'who' and k + 2 < len(段) else 段[k + 1])), 0)
        if i == 1 and len(前) == 1 and _人(前[0]) and (段[0] == 'who') and 兩 and 後 and 做(段[1]) and 做(後[0][0]):
            二 = 段[兩 + 1:][段[兩 + 1] == 'who':]
            return '. '.join((' '.join(x) for x in ([*前, *段[1:兩]], [*前, *二], [*前, *後[0]]))) + ''.join((', ' + ' '.join(x) for x in 後[1:]))
        數位 = max((k for k, w in enumerate(前) if _數(w)), default=-1)
        if 後 and 數位 >= 0 and (_幾個塊(前, 數位) == len(前)) and 沒數(段[1:]):
            return ', '.join((' '.join(x) for x in [*塊[:i - 1], [*前, *後[0]], *後[1:]]))
        主動 = next((w for w in 前 if 做(w) and w not in ('is', 'was', 'has', 'had')), '')
        副動 = next((w for w in 段[1:] if w not in _是), '')
        if not 後 and 主動 and 沒數(段[1:]) and (進 := _進出(主動)):
            收的 = 段[0] == 'who' and len(前) > 1 and (前[-2] == 'to') and _人(前[-1]) and (進 == '出') and (_進出(副動) == '進') and ({'them', 'it'} & {*段})
            if 收的 or (段[0] == 'which' and 段[1] in _是 and (_進出(副動) == 進)):
                return ', '.join((' '.join(x) for x in 塊[:i]))
    詞 = 身.split()
    k = 詞.index('that') if 'that' in 詞[3:] else 0
    if 0 < k == len(詞) - 4 or 0 < k == len(詞) - 3:
        主動 = next((w for w in 詞[:k] if 做(w)), '')
        if 詞[k + 1] in ('are', 'were') and _進出(主動) == '出' == _進出(詞[k + 2]) and any((_數(w) and _幾個塊(詞[:k], n) == k for n, w in enumerate(詞[:k]))):
            return ' '.join(詞[:k])
    return 身

def 放正(句: str) -> str:
    尾 = 句[-1:] if 句[-1:] in '.?' else ''
    身 = 句[:-1] if 尾 else 句
    if 尾 == '?':
        if (m := re.fullmatch('Than ([^,]+), how many more ([a-z]+(?: [a-z]+)*?) (are|were) (there|left)', 身)):
            return f'How many more {m[2]} than {m[1]} {m[3]} {m[4]}?'
        if (m := re.fullmatch('([A-Z][a-z]+(?: [a-z]+)*), how many ((?:do|does|did) .+)', 身)):
            return f'How many {m[1][0].lower()}{m[1][1:]} {m[2]}?' if m[1].split()[-1].endswith('s') else 句
        if (m := re.fullmatch('([Bb]oth [a-z]+s), (how many [a-z]+ [a-z]+)', 身)):
            return f'{_大(m[2])} {m[1].lower()}?'
        if (換 := _一段(身.split())) and 換[0] == 'how':
            return _大(' '.join(換)) + '?'
        return 句
    if (子 := _子句(身)) != 身:
        return 子 + 尾
    if (m := re.fullmatch('([A-Z][a-z]+(?: [a-z]+)*), (\\d+ of (?:them|the [a-z]+)) (are|were)', 身)):
        return f'{m[2]} {m[3]} {m[1].lower()}.'
    if (m := re.fullmatch('(.+ as many [a-z]+ as) ([A-Z][a-z]+) (has|had) ([A-Z][a-z]+)', 身)):
        return f'{m[4]} {m[3]} {m[1][0].lower()}{m[1][1:]} {m[2]}.'
    出, 動了 = ([], False)
    for 段 in re.split('(, and |; |, but | and (?=(?:playing|\\d+ [a-z]+ (?:has|have) [A-Z]|filled to|long by|long \\d|at \\d)))', 身):
        if 段 in (', and ', '; ', ', but ', ' and '):
            出.append(段)
            continue
        先, 主 = ('', 段)
        if (m := re.fullmatch('((?:[A-Z][a-z]+|For|for|In|in|At|at|Then|then|Altogether)[^,]*), ([^,]+)', 段)):
            先, 主 = (m[1], m[2])
        換 = _一段(主.split())
        if not 換 and (m := re.fullmatch('([Aa]t) (\\$?\\d[\\d.]*(?: dollars| cents)?) (cost|costs) ([a-z]+(?: [a-z]+)?)', 主)):
            換 = [*m[4].split(), m[3], *m[2].split()]
        if 換:
            動了 = True
            錢 = 先 and re.match('(?i)for \\$?\\d[\\d.]*(?: dollars| cents)?(?: each)?$', 先)
            主 = ' '.join(換) + (f" {_小頭(先.split())[0]} {' '.join(先.split()[1:])}" if 錢 else '')
            段 = 主 if 錢 or not 先 else f'{先}, {主}'
        出.append(段)
    return _大(''.join(出)) + 尾 if 動了 else 句
