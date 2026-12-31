# -*- coding: utf-8 -*-
import 數詞
import 螺旋語 as 語
from 基本.共用 import 號, 表, 鋪在哪
_寫的 = ('每一個', '又一份', '比多少', '全部', '其餘', '合起來', '只有', '指前面那個')

def 用處(句, 文, 行們):
    出 = []
    每的 = {d['依據'] for d in 語.取欄(行們, '角') if d['角色'] == '每'}
    for t in 文:
        字 = t.text.lower()
        種 = '比多少' if 字 in 表()['用處']['比多少'] else '' if 字 == 'the' else next((k for k, 們 in 表()['用處'].items() if k in _寫的 and 字 in 們), '')
        if 字 == 'other' and t.i and (文[t.i - 1].pos_ == 'NUM' or 文[t.i - 1].text.lower() == 'every'):
            種 = '' if 文[t.i - 1].text.lower() == 'every' else '又一份'
        if 字 == 'whole' and t.i + 1 < len(文) and (文[t.i + 1].text.lower() in ('number', 'numbers')):
            種 = ''
        if 種 == '比多少':
            種 = _比還是又(文, t)
        elif 字 in ('a', 'an') and 字 in 每的 and t.i and (t.head.pos_ == 'NOUN') and (t.head.dep_ in ('npadvmod', 'pobj', 'dobj')) and (文[t.i - 1].pos_ in ('NOUN', 'NUM', 'SYM')):
            種 = '每一個'
        elif 字 == 'that' and t.dep_ != 'det':
            種 = ''
        elif 字 in ('each', 'other') and 'each other' in 文[max(t.i - 1, 0):t.i + 2].text.lower():
            種 = ''
        if 種:
            出.append(語.行('用處', 號(t), 種, t.text, t.idx, '用處'))
    有數, 有 = ({d['位'] for d in 語.取欄(行們, '數')}, {d['號'] for d in 語.取欄(行們, '動')})
    for t in 文:
        if t.text.lower() in 數詞.合稱 and str(t.idx) not in 有數 and ((v := next((a for a in t.ancestors if a.pos_ in ('VERB', 'AUX') and 號(a) in 有), None)) is not None):
            出.append(語.行('用處', 號(v), '全部', t.text, t.idx, '用處'))
    return 出 + _範圍(句, 文, 行們)

def _範圍(句, 文, 行們) -> list:
    import 文法部件
    出 = []
    for d in 語.取欄(行們, '數'):
        if not d['位'] or not any((c.isdigit() for c in d['值'])) or d['原字'].lower() in ('a', 'an'):
            continue
        前 = 句[:int(d['位'])].lower().rstrip()
        種, 說 = max(((k, x) for k, 們 in 表()['範圍的說法'].items() for x in 們 if 前 == x or 前.endswith(' ' + x)), key=lambda y: len(y[1]), default=('', ''))
        if not 種:
            continue
        if 說.endswith(' than') and d['怎麼跟'] == '倍' and any((x['位'] and int(x['位']) + len(x['原字']) + 1 == len(前) - len(說) and (not 句[:int(x['位'])].lower().rstrip().endswith(('at least', 'at most', 'no more than', 'no less than', 'no fewer than'))) for x in 語.取欄(行們, '數'))):
            continue
        字們 = [t for t in 文 if len(前) - len(說) <= t.idx < len(前)]
        if 字們[0].dep_ == 'prt' or (說 == 'up to' and 字們[0].i and (文[字們[0].i - 1].pos_ == 'VERB') and (文[字們[0].i - 1].lemma_ in ('add', 'come', 'go', 'sum'))):
            continue
        動 = next((a for a in 字們[0].ancestors if a.pos_ in ('VERB', 'AUX')), None)
        if 說 in ('over', 'above', 'under', 'below', 'around'):
            if 動 is not None and (文法部件.走動(文法部件._原(動.text)) or 動.lemma_ in ('fly', 'jump')) and (d['跟'].rstrip('0123456789') not in ('度量', '時間', '錢')):
                continue
            if d['跟'].startswith('時間'):
                有受 = 動 is not None and any((c.dep_ == 'dobj' and 號(c) != d['跟'] or 號(c).startswith('錢') for c in 動.children))
                if 有受:
                    continue
                種 = '分不出'
            elif 鋪在哪(字們[0]):
                continue
        頭 = next((t for t in reversed(字們) if t.text.lower() not in ('than', 'of', 'to')), 字們[0])
        出.append(語.行('用處', 號(頭), 種, 句[字們[0].idx:len(前)], 字們[0].idx, '用處'))
    return 出

def _比還是又(文, t) -> str:
    後 = 文[t.i + 1:]
    前 = 文[t.i - 1] if t.i else None
    有數 = 前 is not None and (前.pos_ in ('NUM', 'SYM') or 前.text.lower() in ('many', 'much', 'some', 'any', 'few'))
    if len(後) > 1 and 後[0].text.lower() == 'than' and (後[1].pos_ == 'NUM' or 後[1].text == '$') and (not 有數):
        return ''
    到 = next((x.i for x in 後[:8] if x.text.lower() == 'than'), None)
    if 到 is not None and (not any((x.pos_ in ('VERB', 'AUX') for x in 文[t.i:到]))):
        return '比多少'
    if t.text.lower() == 'more' and 有數 and (前.text != '%'):
        return '又一份'
    if t.text.lower() == 'fewer' and 有數:
        return '比多少'
    return '分不出'

def 連接字(句, 文, 行們) -> list:
    import 詞形
    數位 = {int(d['位']) + k for d in 語.取欄(行們, '數') if d['位'] != '' for k in range(len(d['原字']))}
    純 = len({d['位'] for d in 語.取欄(行們, '數') if d['值'] != 'x'}) > 1 and all((t.idx in 數位 or {t.text.lower(), t.lemma_.lower()} & set(表()['純算式的字']) for t in 文))
    if not 純 and (not any(((詞形.幹((w := t.text.lower())) or w) in 表()['講數字本身的字'] for t in 文))):
        return []
    有 = {int(d['位']) + k for 種 in ('詞', '字', '動', '代', '數') for d in 語.取欄(行們, 種) if d['位'] != '' for k in range(len(d['原字']))}
    return [語.行('串', t.text, t.idx, '連接字') for t in 文 if t.idx not in 有 and (t.text.isalpha() or t.text in ('+', '-', '=', '*', '/', '(', ')', ','))]
