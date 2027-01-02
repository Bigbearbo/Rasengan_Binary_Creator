# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 基本 import 換寫
from 基本.共用 import 動的號, 叫人算的, 旁有硬幣, 表
from 詞網帳 import wn
_要受 = {'交出去', '拿到', '用掉', '放', '用錢換進來', '用錢換出去'}
看型別的 = ('是時間', '可是到一樣東西', '寫的是度量')
不是動詞 = '不是動詞'

def 怪(句, 文, 行們) -> list:
    角, 出 = ({}, [])
    for d in 語.取欄(行們, '角'):
        角.setdefault(d['號'], []).append((d['角色'], d['誰']))
    型 = {d['號']: d['型別'] for d in 語.取欄(行們, '詞')}
    當 = {d['號'] for d in 語.取欄(行們, '當')}
    類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    自己會 = {d['號'] for d in 語.取欄(行們, '類') if d['依據'].startswith('主線：')}
    動 = 語.取欄(行們, '動')
    有數 = {d['跟'] for d in 語.取欄(行們, '數') if d['怎麼跟'] == '幾個' and d['值'] not in ('each', 'every')}
    有數 = {d['跟'] for d in 語.取欄(行們, '數')}
    數字 = {d['號'] for d in 語.取欄(行們, '字')} & {d['跟'] for d in 語.取欄(行們, '數')}
    各字 = {d['號'] for d in 語.取欄(行們, '字') if d['原字'].lower() == 'each'} | {d['號'] for d in 語.取欄(行們, '代') if d['原字'].lower() == 'each'}
    每們 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] in ('each', 'every')}

    def 加(號, 因):
        出.append(語.行('疑', 號, 因, '合理'))
    for t in 文:
        if t.text.lower() == 'or' and t.dep_ == 'cc' and any((c.dep_ == 'conj' and (c.pos_ == 'NUM' or any((k.dep_ == 'nummod' for k in c.children))) for c in t.head.children)) and (t.head.text.lower() not in ('more', 'less', 'fewer')) and (文[t.i - 1].text != ','):
            加(文.user_data['號'][t.head.i], 'or：只有一個是真的')
    for d in 語.取欄(行們, '用處'):
        if d['哪種'] in ('最少', '最多', '不只', '不到') or (d['哪種'] == '分不出' and d['原字'].lower() in ('over', 'above', 'under', 'below', 'around')):
            加(d['號'], f"{d['原字']}：不是剛好這麼多")
    for t in 文:
        if t.text.lower() == 'or' and t.dep_ == 'cc' and (t.head.dep_ in ('nsubj', 'nsubjpass')) and any((c.dep_ == 'conj' and c.i > t.i for c in t.head.children)) and (t.head.pos_ in ('PROPN', 'PRON', 'NOUN')) and (文[-1].text != '?'):
            加(文.user_data['號'][t.head.i], 'or：不知道是哪一個')
        if t.text.lower() == 'by' and t.i > 2 and (t.i + 3 < len(文)) and (文[t.i - 2].text == '-' == 文[t.i + 2].text) and (文[t.i - 3].pos_ == 'NUM' == 文[t.i + 1].pos_):
            加('', '長乘寬黏在一起，沒分開')
        if t.text.lower() == 'times' and t.dep_ == 'dobj' and any((c.text.lower() in ('half', 'twice') for c in t.children)):
            加(文.user_data['號'][t.i], 'times 被當成東西')
        if t.pos_ == 'VERB' and t.i and (文[t.i - 1].text.lower() in ('less', 'more', 'fewer')) and (t.tag_ in ('VB', 'VBP')) and wn.synsets(t.text.lower(), 'a'):
            加(文.user_data['號'][t.i], f'{t.text} 是形容詞，被當成動作')
        if t.text.lower() == 'as' and t.dep_ == 'mark' and (t.head.dep_ == 'advcl') and (not any((c.dep_ in ('dobj', 'attr', 'acomp') for c in t.head.children))) and any((d['怎麼跟'] == '倍' for d in 語.取欄(行們, '數'))) and (not any((d['角色'] == '比' for d in 語.取欄(行們, '角')))):
            加('', '幾倍，跟誰比沒接上')
        if t.pos_ == 'PROPN' and t.i + 5 < len(文) and (文[t.i + 1].text == ',' == 文[t.i + 4].text) and (文[t.i + 2].dep_ == 'poss') and (文[t.i + 5].text.lower() == 'and'):
            加(文.user_data['號'][t.i], '兩個人還是同一個人，看不出來')
        if t.dep_ == 'nsubj' and t.tag_ == 'NNS' and (t.head.tag_ == 'VBZ') and (t.i < t.head.i) and (not any((c.dep_ in ('conj', 'nummod') for c in t.children))) and any((c.dep_ in ('poss', 'det') for c in t.children)):
            加(文.user_data['號'][t.i], '單複數對不上，主詞可能剖錯')
        if t.lemma_ == 'have' and t.dep_ == 'relcl' and any((c.tag_ in ('WDT', 'WP') for c in t.children)) and (t.head.lemma_ in {x.lemma_ for c in t.children if c.dep_ == 'dobj' for x in (c, *c.conjuncts)}):
            加(文.user_data['號'][t.i], '東西有它自己，可能掛錯')
        if t.tag_ == 'MD' and t.dep_ == 'aux' and (t.head.tag_ in ('VBD', 'VBZ')) and (not any((c.dep_ in ('neg', 'aux') and c != t for c in t.head.children))):
            加(文.user_data['號'][t.head.i], f'{t.text} 後面不是原形，不是助動詞')
        if t.pos_ in ('VERB', 'AUX') and len({d['誰'] for d in 語.取欄(行們, '角') if d['號'] == 文.user_data['號'][t.i] and d['角色'] == '比'}) > 1 and (len([d for d in 語.取欄(行們, '角') if d['號'] == 文.user_data['號'][t.i] and d['角色'] == '受']) > 1):
            加(文.user_data['號'][t.i], '跟兩個人比，分不出哪個數跟誰比')
        if t.text.lower() == 'either' and any((x.text.lower() == 'or' for x in 文[t.i:])):
            加('', 'either … or：只有一個是真的')
        if t.pos_ == 'NOUN' and t.text.islower() and t.text.isalpha() and t.i and (文[t.i - 1].pos_ == 'NOUN') and (not wn.synsets(t.text, 'n')) and wn.synsets(t.text, 'v'):
            加(文.user_data['號'][t.i], f'{t.text} 是動作，被當成東西')
    for t in 文:
        if t.text.lower() == 'each' and t.dep_ == 'nsubj' and t.i and (文[t.i - 1].pos_ == 'NOUN') and any((a.dep_ == 'relcl' for a in 文[t.i - 1].ancestors)) and any((c.dep_ == 'nummod' for c in 文[t.i - 1].children)):
            加('', 'each 可能是前一段的')
        if t.tag_ == 'VBZ' and t.dep_ != 'relcl' and (t.i + 1 < len(文)) and (文[t.i + 1].tag_ == 'VBZ') and (文[t.i + 1].dep_ not in ('aux', 'auxpass')):
            加('', '兩個動詞連在一起，前一段沒分開')
        if t.pos_ == 'PROPN' and t.dep_ in ('advmod', 'amod', 'compound', 'nmod') and (t.head.pos_ == 'VERB'):
            加(文.user_data['號'][t.head.i], f'{t.text} 是名字，被當成修飾')
        if t.text.lower() == 'up' and t.i + 2 < len(文) and (文[t.i + 1].text.lower() == 'to') and (文[t.i + 2].pos_ == 'NUM' or 文[t.i + 2].text == '$') and (not (t.i and 文[t.i - 1].lemma_ in ('add', 'sum', 'total'))):
            加('', 'up to：最多這麼多，不一定是')
        if t.i == 0 and t.pos_ == 'PROPN' and (t.dep_ in ('nsubj', 'nsubjpass')) and any((c.dep_ == 'conj' and c.pos_ == 'NOUN' and any((k.dep_ == 'amod' for k in c.children)) for c in t.children)) and wn.synsets(t.text.lower(), 'a'):
            加(文.user_data['號'][t.i], f'{t.text} 不是名字，被當成人')
        if t.text.lower() == 'quarter' and t.dep_ in ('dobj', 'conj', 'nsubj', 'attr') and t.i and (not (t.i + 1 < len(文) and 文[t.i + 1].text.lower() in ('full', 'empty'))) and (文[t.i - 1].text.lower() == 'a') and (not any((c.text.lower() in ('of', 'as') for c in t.children))) and (not 旁有硬幣(t)):
            加('', 'a quarter：四分之一還是 25 分錢')
        if t.text.lower() == 'another' and t.dep_ == 'conj':
            加('', 'another 是另一個，沒拆開')
    根 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    if 根 is not None and 根.pos_ in ('NOUN', 'PROPN') and any((c.dep_ == 'relcl' for c in 根.children)) and (文[-1].text in '.!'):
        加('', '整句只剩一個名詞，主要的動作剖錯了')
    for t in 文:
        if t.text.lower() == 'where' and t.i and (not any((a.dep_ in ('relcl', 'acl') for a in t.ancestors))) and (文[-1].text != '?'):
            加('', 'where 那一段沒分開')
        助 = next((c for c in t.children if c.dep_ == 'aux' and c.i), None)
        if t.dep_ == 'conj' and 助 is not None and (助.text.lower() != 'to') and (not any((c.dep_ in ('nsubj', 'nsubjpass') for c in t.children))) and (文[助.i - 1].pos_ in ('PROPN', 'NOUN', 'PRON')) and (not any((x.dep_ == 'cc' or x.text == ',' for x in 文[t.head.i:助.i]))):
            加(文.user_data['號'][t.i], '誰做的，可能接錯人')
        if t.dep_ == 'xcomp' and t.tag_ == 'VBD':
            加(文.user_data['號'][t.i], f'{t.text} 不像動作')
    for d in 動:
        格 = 角.get(d['號'], [])
        色 = {c for c, _ in 格}
        if d['原形'] == 'take' and '受' not in 色 and any((x['號'] == d['號'] and x['修'].lower() == 'off' for x in 語.取欄(行們, '修'))):
            pass
        elif d['原形'] == 'get' and ('到' in 色 and '受' not in 色 or any((x['號'] == d['號'] for x in 語.取欄(行們, '修')))):
            pass
        elif 類.get(d['號']) == '用掉' and d['原字'].endswith('ing') and ('主' in 色) and ('受' not in 色):
            pass
        elif 類.get(d['號']) in _要受 and d['號'] not in 自己會 and (d['情形'] not in ('不知道', '打算', '能', '必須', '不能')) and ('受' not in 色) and (not 色 & {'比', '價', '量', '帶'}):
            加(d['號'], f"{類[d['號']]}，可是沒有東西")
        比的 = any((r['角色'] == '比' and r['誰'] == d['號'] for r in 語.取欄(行們, '角')))
        if '主' not in 色 and (not 比的) and (d['情形'] not in ('不知道', '打算', '能', '必須', '不能')) and (not (len(動) == 1 and 文[0].tag_ == 'VB')) and (not 叫人算的(next((t for t in 文 if 文.user_data['號'][t.i] == d['號']), None))):
            加(d['號'], '沒有誰做的')
        if d['原形'] != 'be' and (not wn.synsets(d['原形'], 'v')) and (not (d['原形'].startswith('out') and wn.synsets(d['原形'][3:], 'v') and ('受' in 色))):
            加(d['號'], f"{d['原字']} {不是動詞}")
        幾 = {c: len({誰 for x, 誰 in 格 if x == c}) for c in ('受', '每', '久', '價')}
        幾['每'] -= any((c == '每' and 誰 in 各字 for c, 誰 in 格)) and 幾['每'] > 1
        受們 = {誰 for c, 誰 in 格 if c == '受'}
        if any((型.get(x) == '錢' for x in 受們)) and any((型.get(x) not in ('錢', None) for x in 受們)) and (d['原形'] in ('cost', 'charge', 'pay', 'sell')):
            加(d['號'], '受 一個是錢一個是東西')
        各有每 = sum((any((c == '每' for c, _ in 角.get(誰, []))) for c, 誰 in 格 if c in ('受', '久', '價', '量', '從', '到')))
        if 幾['每'] > 1 and 各有每 >= 幾['每']:
            幾['每'] = 幾['久'] = 1
        if 幾['每'] > 1 or 幾['價'] > 1 or (幾['久'] > 1 and 幾['受'] > 1):
            加(d['號'], '好幾組，分不出哪個跟哪個')
        if d['原形'] == 'be' and d['號'] not in 當 and (not 色 & {'樣', '處', '量', '為'}) and (not ('主' in 色 and 色 & {'時', '久'})):
            加(d['號'], '是什麼，沒寫')
        變的 = next((x for 色二 in ('受', '主') for c, x in 格 if c == 色二), '')
        一個東西 = any((w['號'] == 變的 and w['單複'] == '單' and (w['型別'] in ('東西', '人', '動物', '食物', '容器', '車')) and (not 換寫._是屬性(w['原形'])) for w in 語.取欄(行們, '詞')))
        if '從' in 色 and '受' not in 色 and (d['原形'] in 表()['要有東西才變的動詞']) and any((誰 in 有數 for c, 誰 in 格 if c == '從')):
            加(d['號'], '沒說是什麼變了，可能是一個範圍')
        for 色一, 誰 in 格:
            if 色一 in ('主', '受') and 型.get(誰) == '時間' and (d['原形'] not in ('be', 'have', 'take', 'last', 'spend', 'need')) and (not (色一 == '主' and 換寫.會變的(d['原形']))):
                加(d['號'], f'{色一} 是時間')
            if 色一 in ('處', '到') and any((x['跟'] == 誰 and x['怎麼跟'] == '倍' for x in 語.取欄(行們, '數'))):
                加(d['號'], '在哪裡，寫的是幾倍')
            if 色一 in ('處', '到') and 誰 in 數字 and (not (色一 == '到' and any((c == '從' and x in 數字 for c, x in 格)) and 換寫.會變的(d['原形']) and (not 一個東西))):
                加(d['號'], '在哪裡，寫的是一個數')
            if 色一 == '處' and 型.get(誰) == '錢' and (next((w['原形'] for w in 語.取欄(行們, '詞') if w['號'] == 誰), '') not in 表()['用處']['找回的錢']):
                加(d['號'], '在哪裡，寫的是錢')
            if 色一 == '處' and 型.get(誰) == '度量':
                加(d['號'], '在哪裡，寫的是度量')
            if 色一 == '樣' and 動的號(誰):
                加(d['號'], '樣子是一個動作')
            if 色一 == '到' and 類.get(d['號']) in ('拿到', '用錢換進來') and (型.get(誰) not in ('人', None, '一群人', '動物', '地方')) and (not (d['原形'] in ('bring', 'take', 'carry') and 型.get(誰) in ('家具', '容器', '車'))) and (not any((c == '從' and 型.get(x) == 型.get(誰) and 換寫.會變的(d['原形']) for c, x in 格))):
                加(d['號'], '拿到，可是到一樣東西')
        樣們 = {誰 for c, 誰 in 格 if c == '樣'}
        if len(樣們) > 1 and 0 < len(樣們 & 有數) < len(樣們):
            加(d['號'], '樣子一個有數一個沒有')
        if any((c == '從' and 誰 in 每們 & 有數 for c, 誰 in 格)) and re.search('\\bout of (?:each|every)\\b', 句):
            加(d['號'], '每幾個裡面幾個')
        原 = {w['號']: w['原形'] for w in 語.取欄(行們, '詞')}
        if any((r['號'] == d['號'] and r['角色'] == '主' and (r['依據'] == '前面那個名詞') and (r['誰'] in 原) and (r['誰'] != b) and (原[r['誰']] == 原.get(b)) for r in 語.取欄(行們, '角') for c, b in 格 if c == '樣')):
            加(d['號'], '樣子寫的是同一種東西')
        主, 受 = ({x for c, x in 格 if c == '主'} - {'空'}, {x for c, x in 格 if c == '受'})
        if 主 & 受:
            加(d['號'], '主和受是同一個')
    for d in 語.取欄(行們, '數'):
        if not d['跟']:
            加('', f"{d['原字']} 沒有跟到東西")
        elif (d['怎麼跟'] == '幾個' or (d['怎麼跟'] == '倍' and (not any((r['角色'] == '比' and r['誰'] == d['跟'] for r in 語.取欄(行們, '角')))))) and any((x['號'] == d['跟'] and x['型別'] == '人' and x['原字'][:1].isupper() for x in 語.取欄(行們, '詞'))):
            加(d['跟'], '名字前面有數')
    for d in 語.取欄(行們, '修'):
        if d['修'].endswith('s') and d['修'][:-1] in ('week', 'day', 'hour', 'month', 'year', 'minute'):
            加(d['號'], f"{d['修']} 是時間，不是修飾")
    for d in 語.取欄(行們, '沒讀'):
        加(d['號'], '沒讀到')
    問多少 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] == 'x'}
    for 動, 們 in 角.items():
        if 類.get(動) == '有' and {c for c, _ in 們} <= {'主', '時'} and any((誰 in 問多少 for _, 誰 in 們)):
            加(動, '問的東西在當主人，有什麼沒寫')
    倍的 = {d['跟'] for d in 語.取欄(行們, '數') if d['怎麼跟'] == '倍'}
    for 動, 們 in 角.items():
        if 類.get(動) == '有' and any((c == '主' and 誰 in 倍的 for c, 誰 in 們)) and any((c == '受' for c, _ in 們)):
            加(動, '幾倍的東西在當主人')
    跟 = {}
    for d in 語.取欄(行們, '數'):
        if d['跟'] and d['怎麼跟'] == '幾個' and (d['值'] not in ('each', 'every', 'all', 'both', 'the')):
            跟.setdefault(d['跟'], []).append(d['原字'])
    for 號, 們 in 跟.items():
        if len(們) > 1:
            加(號, f"同一樣東西兩個數：{'、'.join(們)}")
    用過 = {誰 for 們 in 角.values() for _, 誰 in 們} | set(角) | 當
    for d in 語.取欄(行們, '數'):
        if d['跟'] and d['跟'] not in 用過:
            加(d['跟'], '有數，可是沒進任何一件事')
    前面的 = {d['誰'] for d in 語.取欄(行們, '角') if d['依據'] == '關係子句'} - {d['誰'] for d in 語.取欄(行們, '角') if d['依據'] != '關係子句'}
    頭一個 = next((d['號'] for d in 語.取欄(行們, '動')), None)
    for d in 語.取欄(行們, '數'):
        if d['跟'] in 前面的 and d['怎麼跟'] == '幾個' and d['位'] and (d['跟'] not in 當) and (d['跟'] not in 角) and any((k != 頭一個 for k in 角)):
            加(d['跟'], '只有 that 那一段說到它，主要的事沒接到')
    from 基本 import 衝突
    if 衝突(行們):
        加('', '兩個零件說法不同')
    return list(dict.fromkeys(出))
