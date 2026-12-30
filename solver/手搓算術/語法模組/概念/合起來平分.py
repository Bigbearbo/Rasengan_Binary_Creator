# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
import 螺旋語 as 語
_平分 = ('share', 'split', 'divide')
_一樣 = ('equally', 'evenly')

def _讀(底: list) -> tuple:
    動們 = 語.取欄(底, '動')
    if len(動們) != 1 or 動們[0]['情形'] != '發生':
        return (None, {}, {})
    角 = {}
    for r in 語.取欄(底, '角'):
        if r['號'] == 動們[0]['號']:
            角.setdefault(r['角色'], []).append(r['誰'])
    return (動們[0], 角, {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)})

def 沒動(底: list) -> str:
    動, 角, 詞 = _讀(底)
    if 動 is None or not 角.get('受') or any((n['跟'] in 角['受'] and n['值'] != 'all' for n in 語.取欄(底, '數'))) or (動['原形'] not in ('put', 'combine', 'pool', 'gather', 'mix')):
        return ''
    合 = '共' in 角 or 動['原形'] in ('combine', 'pool') or any((d['號'] in 角.get('處', []) and d['原形'] in ('pile', 'heap') for d in 語.取欄(底, '詞')))
    誰的 = any((r['號'] == 角['受'][0] and r['角色'] == '屬' for r in 語.取欄(底, '角')))
    主 = 詞.get(角.get('主', [''])[0], {})
    return '合在一起，還是他們的，一個也沒有少' if 合 and 主.get('單複') != '單' and (誰的 or 主.get('原字', '').lower() == 'they') else ''

def _手上(行們: list) -> tuple:
    from . import 成對動作
    句們 = [x for x in 行們 if isinstance(x, str)]
    填 = {d['代號']: d['填了'] for d in 語.取欄(句們, '填')}
    人們, 字, 寫 = ([], {}, {})
    for x in 句們:
        if x.startswith('句｜'):
            for m in re.finditer('([^、｜=]+)=([^=、]+)=([^@、]+)@\\d+', x):
                字.setdefault(m[1], m[3].split('·')[0])
                if m[2] == '未定' and any((f'"{字[m[1]].capitalize()}"' in y for y in 句們 if y.startswith('(源 '))):
                    字[m[1]] = 字[m[1]].capitalize()
                if m[2] in ('人', '未定') and 字[m[1]][:1].isupper() and (len(字[m[1]]) > 1) and (m[1] not in 人們):
                    人們.append(m[1])
    有, 上筆 = ({}, ())

    def 加(誰: str, 物: str, 數: str, 正負: int) -> None:
        舊 = 有.get((誰, 物), Fraction(0))
        有[誰, 物] = None if 舊 is None or not re.fullmatch('\\d+(?:[./]\\d+)?', 數) else 舊 + 正負 * Fraction(數)
    for x in 句們:
        if (m := re.match('\\((量|移轉) (\\S+) \\S+ (.+?)\\)?(?: \\(性質 .*\\))?$', x)):
            格 = [填.get(w, w) for w in m[3].rstrip(')').split()]
            這句 = m[2].split('.')[0]
            if m[1] == '量' and len(格) == 3 and ('+' in 格[0]) and (上筆 == (這句, 格[0], 格[1])):
                加(格[0], 格[1], 格[2], 1)
            elif m[1] == '量' and len(格) == 3:
                上筆 = (這句, 格[0], 格[1])
                有[格[0], 格[1]] = Fraction(格[2]) if re.fullmatch('\\d+(?:[./]\\d+)?', 格[2]) else None
            elif m[1] == '移轉' and len(格) == 4:
                for 誰, 正負 in ((格[0], -1), (格[1], 1)):
                    if 誰 != '外':
                        加(誰, 格[2], 格[3], 正負)
        elif x.startswith(('(取分 ', '(份 ', '(變倍 ', '(比較 ')):
            有['?', '?'] = None
        elif x.startswith('(源 '):
            for 物 in re.findall('\\(文 物@\\d+ "([^"]*)"\\)', x):
                寫.setdefault(物.split()[-1].lower(), 物)
    return (有, 字, 人們, 寫)

def 補(句: str, 底: list, 行們: list) -> tuple:
    動, 角, 詞 = _讀(底)
    if 動 is None or 句.endswith('?') or 動['原形'] not in _平分 or (not any((m['號'] == 動['號'] and m['修'].lower() in _一樣 for m in 語.取欄(底, '修')))) or any((k in 角 for k in ('到', '為'))):
        return ([], '')
    if any((n['跟'] in 角.get('受', []) and n['值'] != 'all' for n in 語.取欄(底, '數'))) or len(角.get('受', [])) != 1 or (not 角.get('主')):
        return ([], '')
    有, 字, 人們, 寫 = _手上(行們)
    if ('?', '?') in 有:
        return ([], '')
    主們 = [詞[h] for h in 角['主'] if h in 詞]
    名們 = [d['原字'] for d in 主們 if d['原字'][:1].isupper() and d.get('型別') == '人' and d['號'].startswith('人') and (d.get('單複') != '多')]
    幾人 = next((int(n['值']) for n in 語.取欄(底, '數') if n['跟'] in 角['主'] and n['值'].isdigit()), None)
    誰們 = [k for k in 人們 if 字[k] in 名們] if 名們 else [k for k in 人們 if not k.startswith('未') or any((k == h for h, _ in 有))]
    if not 名們 and (not any((d.get('單複') == '多' or d['原字'].lower() == 'they' for d in 主們))) or 幾人 not in (None, len(誰們)) or len(誰們) < 2 or (名們 and len(誰們) != len(名們)):
        return ([], '')
    受 = 詞.get(角['受'][0], {})
    他們的 = [(k, 物) for k, 物 in 有 if k in 誰們 or ('+' in k and {*k.split('+')} <= {*誰們})]
    物們 = {物 for _, 物 in 他們的}
    import 詞形
    同 = {物 for 物 in 物們 if 物 in 字 and 受.get('原形') and ((詞形.幹(字[物].split()[-1]) or 字[物].split()[-1]) == (詞形.幹(受['原形']) or 受['原形']))} | {物 for 物 in 物們 if 受.get('型別') == '錢' and 物.startswith('錢')}
    物們 = 同 or (物們 if 受.get('原字', '').lower() in ('them', 'it', 'everything') or 受.get('原形') in ('pile', 'rest', 'remainder', 'total') else set())
    if len(物們) != 1:
        return ([], '')
    物 = next(iter(物們))
    各 = {k: 有[k, 物] for k, o in 他們的 if o == 物}
    if any((v is None for v in 各.values())) or (not all((k in 各 or any((k in 群.split('+') for 群 in 各 if '+' in 群)) for k in 誰們)) and (not _說了沒有(行們, [字[k] for k in 誰們 if k not in 各]))):
        return ([], '')
    共 = sum(各.values())
    if 共 <= 0:
        return ([], '')
    叫 = 寫.get(字[物].split()[-1].lower()) or next((w for k, w in 寫.items() if (詞形.幹(k) or k) == (詞形.幹(字[物].split()[-1]) or 字[物].split()[-1])), 字[物])
    叫 = 'dollars' if 物.startswith('錢') and 叫.lower() in ('money', 'dollar') else 叫
    另 = [詞[h]['原字'] for h in 角.get('帶', []) if h in 詞 and 詞[h]['原字'][:1].isupper()]
    名 = [字[k] for k in 誰們] + 另
    出 = [f'{字[k]} gives away {v} {叫}.' for k, v in 各.items() if '+' not in k and v > 0]
    if any(('+' in k for k in 各)):
        出 = []
    return ([*出, f"{', '.join(名[:-1])} and {名[-1]} share {共} {叫} equally."], '他們手上的合起來：' + '＋'.join((str(v) for v in 各.values())))

def _說了沒有(行們: list, 名們: list) -> bool:
    丟 = [d['丟的'] for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '丟')]
    return all((any((n in s and re.search('\\b(?:none|no)\\b', s) for s in 丟)) for n in 名們))

def _各有幾個(題: str) -> str:
    for m in re.finditer('(?P<名>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?P<動>have|had) (?P<數>\\d+(?:, \\d+)*,? and \\d+) (?P<物>[a-z]+(?: [a-z]+)?)(?:, respectively|respectively)?\\.', 題):
        名, 數 = (re.findall(式, m[x]) for x, 式 in (('名', '[A-Z][a-z]+'), ('數', '\\d+')))
        if len(名) == len(數):
            動 = 'has' if m['動'] == 'have' else 'had'
            return 題.replace(m[0], ' '.join((f"{a} {動} {b} {m['物']}." for a, b in zip(名, 數))), 1)
    import 文法部件
    if (m := re.search('\\b(?P<幾>Three|Four|3|4) (?P<種>[a-z]+) (?P<動>have|had) (?P<數>\\d+(?:, \\d+)+,? and \\d+) (?P<物>[a-z]+(?: [a-z]+)?)(?:, respectively|respectively)?\\.', 題)):
        數 = re.findall('\\d+', m['數'])
        名 = [x for x in ('Tom', 'Ben', 'Sam', 'Leo', 'Max') if not re.search(f'\\b{x}\\b', 題)][:len(數)]
        if len(數) == {'Three': 3, '3': 3, 'Four': 4, '4': 4}[m['幾']] and '人' in 文法部件.型別(m['種']):
            return 題.replace(m[0], ' '.join((f"{a} {('has' if m['動'] == 'have' else 'had')} {b} {m['物']}." for a, b in zip(名, 數))), 1)
    return 題
_要是平分 = re.compile('How (?P<多>many|much) (?P<物>[a-z]+(?: [a-z]+)?) (?:will|would|does|do|can|should) (?P<問誰>each(?: of them| person| [a-z]+)?|they each|[A-Z][a-z]+) (?:have|get|receive) if (?P<誰>they|the (?:two|three|four|\\d+) [a-z]+) (?P<動>share|split|divide) (?:all )?(?:them|it|the [a-z ]+|their [a-z ]+) (?:equally|evenly)(?: between them| among them(?:selves)?)?\\?')
_尾 = re.compile(',? (?:so that|so|such that|until) (?:they (?:each|both|all)|each(?: of them| one| [a-z]+)?|everyone|everybody|they) (?:has|have|had|gets|get|got|will have) (?:the same|an equal) (?:number|amount)(?: of [a-z]+)?(?= *[.?]|$)')

def 照題(題: str) -> str:
    if not re.search('(?i)\\b(?:share|split|divide)', 題):
        return 題
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    from .給到一樣多 import _兩處各說
    題 = _各有幾個(_兩處各說(題))
    出 = [_尾.sub('' if re.search('\\b(?:equally|evenly)\\b', s) else ' equally', s) if re.search('(?i)\\b(?:share|split|divide)', s) else s for s in 題文正規.切句(題)]
    if 出 and re.search('\\b(?:share|split|divide)[a-z]* [^.?]*\\b(?:equally|evenly)\\b', ' '.join(出[:-1])) and re.search('\\b[A-Z][a-z]+ and [A-Z][a-z]+ |\\b[Tt]hey ', ' '.join(出[:-1])):
        出[-1] = re.sub('\\b(does|do|did|will) each(?: of them)?(?= (?:get|have|receive|end up with)\\b)', lambda m: f'{m[1]} each person', 出[-1])
    if (m := _要是平分.fullmatch(出[-1] if 出 else '')):
        物 = m['物']
        出[-1:] = [f"{m['誰'][0].upper()}{m['誰'][1:]} {m['動']} the {物} equally.", f"How {m['多']} {物} does {('each person' if not m['問誰'] or m['問誰'].startswith(('each', 'they')) else m['問誰'])} get?"]
    return ' '.join(出)
