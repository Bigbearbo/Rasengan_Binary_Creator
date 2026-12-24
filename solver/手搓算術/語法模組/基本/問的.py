# -*- coding: utf-8 -*-
import 螺旋語 as 語
from 基本.共用 import 號, 實, 是詞, 表

def _主動(t):
    return next((a for a in (t, *t.ancestors) if a.dep_ in ('ROOT', 'advcl', 'relcl', 'ccomp', 'parataxis') or (a.dep_ == 'conj' and a.pos_ in ('VERB', 'AUX'))), None)

def _同句(t, 文) -> list:
    動, 逗 = (_主動(t), max((x.i for x in 文[:t.i] if x.text == ','), default=-1))
    起 = 逗 + 1 if any((x.pos_ in ('VERB', 'AUX') for x in 文[:逗 + 1])) else 0
    尾 = max((x.i for x in 文 if x.pos_ != 'PUNCT'), default=0)
    return [x for x in 文 if x.i >= 起 and (_主動(x) == 動 or (x.i >= 尾 - 1 and x.i > t.i and (not any((a.dep_ == 'advcl' and a.i > t.i and any((c.pos_ != 'PUNCT' for c in a.children)) for a in (x, *x.ancestors))))))]

def _算什麼(字們, 名) -> list:
    算, 出 = (表()['算什麼的字'], [])
    字們 = [t for t in 字們 if not any((c.text.lower() == 'of' and any((g.dep_ == 'nummod' for k in c.children for g in k.children)) for c in t.children))]
    字們 = [t for t in 字們 if not (t.dep_ == 'amod' and t.head.pos_ != 'ADP' and (t.i + 2 < len(t.doc)) and (名 is not None) and (t.head != 名) and (實(t.head) != 名) and (t.head not in 名.ancestors))]
    近 = {名, *名.children, *(k for c in 名.children for k in c.children)} if 名 is not None else set()
    貼, 近前 = (表()['貼著名詞才算'], [c for c in 名.doc[名.left_edge.i:名.i] if c.dep_ in ('amod', 'compound', 'nmod', 'advmod', 'nummod')] if 名 is not None else [])
    有貼 = lambda 哪: any((c.text.lower() in 貼[哪] for c in 近前))
    if any((t.text.lower() in 算['平均'] for t in 字們)) or 有貼('平均'):
        出.append('平均')
    elif 有貼('總共') or any((t.text.lower() in 算['總共'] or (t.text.lower() == 'all' and t.i and (t.doc[t.i - 1].text.lower() == 'in') and (t.i + 2 >= len(t.doc))) for t in 字們)):
        出.append('總共')
    內 = [c for c in 近前 if c.text.lower() in 表()['先算的極']]
    if len(內) == 1 and (not 出) and any((c.tag_ == 'JJS' and c.i < 內[0].i and (c != 內[0]) for c in 近前)):
        外 = next((c for c in 近前 if c.tag_ == 'JJS' and c != 內[0]))
        return [表()['先算的極'][內[0].text.lower()], '最小' if 外.text.lower() in 算['最小'] else '最大']
    for t in 近前:
        if (哪 := next((k for k in ('最大', '最小') if t.text.lower() in 貼[k]), '')):
            return [*出, 哪]
    for t in 字們:
        if t.text.lower() in (*算['最小'], *算['最大']) or (t.tag_ in ('JJS', 'RBS') and (名 is None or t in 近 or t.head == 名 or (t.pos_ == 'ADV'))):
            if t.i and t.doc[t.i - 1].text.lower() == 'at':
                continue
            出.append('最小' if t.text.lower() in 算['最小'] else '最大')
            break
    return 出

def _每什麼(字們, 行們, 主) -> str:
    for t in [*字們, *(x for x in (字們[0].doc if 字們 else ()) if x not in 字們 and x.i > 字們[0].i and (x.head.dep_ == 'pobj') and (x.head.head.head in 字們))]:
        if t.text.lower() in ('each', 'every', 'per'):
            名 = t.head if t.dep_ == 'det' else next((k for c in (t, *t.children) for k in c.children if k.dep_ == 'pobj'), None)
            if 名 is not None and (是詞(實(名)) or 實(名).pos_ == 'PRON'):
                return 號(實(名))
    return next((d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '每' and d['號'] in 主 and (d['誰'] in {號(t) for t in 字們})), '')

def _單位(文) -> str:
    for t in 文:
        if t.text.lower() == 'in' and (名 := next((k for k in t.children if k.dep_ == 'pobj' and k.tag_ == 'NNS'), None)) is not None and (號(名).rstrip('0123456789') in ('度量', '時間', '錢')) and (not any((c.dep_ in ('nummod', 'det', 'poss', 'amod') for c in 名.children))):
            return 號(名)
    return ''

def _比幾個(q, 字們) -> str:
    後 = next((t for t in 字們 if t.i > q.i and t.i <= q.i + 2 and (t.tag_ in ('JJR', 'RBR'))), None)
    if q.i + 3 < len(q.doc) and q.doc[q.i + 2].text.lower() == 'times' and (q.doc[q.i + 3].tag_ in ('JJR', 'RBR')):
        return '幾倍'
    if 後 is None and any((t.text.lower() in ('more', 'fewer', 'less') and t.i == q.i + 3 for t in 字們)) and any((t.text.lower() in ('than', 'compared') for t in 字們)):
        return '差多少'
    if 後 is None and any((t.tag_ in ('JJR', 'RBR') and t.text.lower() not in ('more', 'less', 'fewer', 'later') for t in 字們)) and any((t.text.lower() in ('than', 'compared') for t in 字們)):
        return '差多少'
    if 後 is None:
        return ''
    if 後.text.lower() != 'more' or any((t.text.lower() in ('than', 'compared') for t in q.doc[後.i:])):
        return '差多少'
    return '還要多少' if any((t.lemma_ in ('need', 'must', 'require') for t in 字們)) else '差或還要'

def 問什麼(句, 文, 行們):
    的 = {號(t): t for t in reversed(list(文))}
    出, 單 = ([], _單位(文))

    def 寫(什麼, 算們, 回, 每, 原, 位):
        算們 = 算們 or ['']
        for i, 算 in enumerate(算們):
            外 = i == len(算們) - 1
            出.append(語.行('問', f'問{len(出) + 1}', 什麼 if i == 0 else f'問{len(出)}', 算, 回 if 外 else '數', 每 if i == 0 or 回 == '名字' else '', 單, 原, 位, '問什麼'))
    問句 = 句.rstrip().endswith('?')
    問的 = [d for d in 語.取欄(行們, '數') if d['值'] == 'x' and d['位']]
    for d in 問的:
        q = next((t for t in 文 if t.idx <= int(d['位']) < t.idx + len(t.text)), None)
        if q is None or (not 問句 and 句[q.idx:q.idx + 1] == 'x'):
            continue
        字們, 名 = (_同句(q, 文), 的.get(d['跟']))
        if 名 is None and q.i + 2 < len(文):
            名 = next((t for t in 文[q.i + 2:] if t.pos_ not in ('ADJ', 'NUM', 'ADV')), None)
            名 = 名 if 名 is not None and 名.pos_ == 'NOUN' and (not any((x.pos_ in ('AUX', 'VERB') for x in 文[q.i:名.i]))) else next((c for c in q.head.children if c.dep_ in ('nsubj', 'attr') and c.i > q.i and (c.pos_ in ('NOUN', 'PROPN', 'PRON')) and (q.head.lemma_ == 'be')), None) or next((c for a in q.ancestors if a.lemma_ == 'be' for c in a.children if c.dep_ in ('nsubj', 'attr') and c.i > q.i and (c.pos_ in ('NOUN', 'PROPN', 'PRON'))), None)
            名 = 名 if 名 is None or 名.pos_ in ('NOUN', 'PROPN', 'PRON') else None
            名 = 名 or next((t for t in 文[q.i + 1:q.i + 3] if t.tag_ == 'RBR'), None)
        算 = _算什麼(字們, 名)
        if 句[q.idx:q.idx + len(q.text)].lower() in ('what', 'x') and d['怎麼跟'] == '其中':
            算 = ['占多少']
        elif (比 := _比幾個(q, 字們)):
            算 = [比]
        寫(d['跟'] or (號(實(名)) if 名 is not None else ''), 算 or [{'程度': '程度', '是多少': '是多少'}.get(d['怎麼跟'], '幾個')], '數', _每什麼(字們, 行們, {號(名) if 名 is not None else '', 號(_主動(q)) if _主動(q) is not None else ''} - {''}), d['原字'], d['位'])
    if 問的:
        return 出
    if 問句:
        for t in 文:
            if t.text.lower() in ('which', 'who', 'whose') or (t.text.lower() == 'what' and t.dep_ == 'det'):
                字們, 誰 = (_同句(t, 文), t.head if t.dep_ in ('det', 'poss') else t)
                最 = next((x for x in 字們 if x.tag_ in ('JJS', 'RBS') or x.text.lower() in (*表()['算什麼的字']['最大'], *表()['算什麼的字']['最小'])), None)
                名 = 最.head if 最 is not None and 最.head.pos_ == 'NOUN' and (最.head != 誰) else None
                算 = _算什麼(字們, 名)
                寫(號(實(名)) if 名 is not None else 號(最) if 最 is not None else 號(誰), 算, '數' if t.text.lower() == 'what' and 誰.lemma_.lower() in 表()['用數回答的'] else '名字', 號(誰) if 最 is not None else _每什麼(字們, 行們, set()), 句[t.idx:誰.idx + len(誰.text)], t.idx)
                break
        if 出:
            return 出
    根 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    主 = next((c.text.lower() for c in 根.children if c.dep_ == 'nsubj'), '') if 根 is not None else ''
    請 = 主 == 'you' and any((c.dep_ == 'aux' and c.lemma_.lower() in ('can', 'could', 'will', 'would') for c in 根.children))
    自 = 主 in ('i', 'we') and 根.lemma_.lower() in ('need', 'want')
    叫 = 根 is not None and 根.text.lower() in 表()['叫人算的字'] and (not 主 and 根.lemma_.lower() not in ('need', 'want') or 請 or 自)
    名 = next((c for c in 根.children if c.dep_ == 'dobj'), None) if 叫 else 根 if 根 is not None and 根.pos_ == 'NOUN' else None
    if 名 is not None and ((算 := _算什麼(list(文), 名)) or (叫 and (not 自))):
        名 = next((k for c in 名.children if c.text.lower() == 'of' and 名.text.lower() in ('number', 'amount', 'sum', 'total', 'average') for k in c.children if k.dep_ == 'pobj'), 名)
        字 = 表()['算什麼的字']
        最 = next((t for t in 文[名.i + 1:] if (t.tag_ == 'JJS' or t.text.lower() in (*字['最大'], *字['最小'])) and t.head.pos_ in ('NOUN', 'PROPN') and (t.head not in (名, 實(名))) and (t.i > 0) and any((x.text.lower() in ('with', 'having', 'using', 'has', 'had') for x in 文[max(名.i, t.i - 4):t.i]))), None)
        if 叫 and 最 is not None and (名.tag_ in ('NN', 'NNP')) and (not any((c.tag_ == 'JJS' or c.text.lower() in (*字['平均'], *字['總共'], *字['最大'], *字['最小']) for c in 名.children))):
            寫(號(實(最.head)), _算什麼(list(文), 最.head), '名字', 號(實(名)), 根.text, 根.idx)
            return 出
        寫(號(實(名)), [表()['動詞就是算法'][根.text.lower()]] if 叫 and 根.text.lower() in 表()['動詞就是算法'] and (算 in ([], ['是多少'], None)) else 算 or ['是多少'], '數', _每什麼(list(文), 行們, {號(名), 號(根)}), 根.text if 叫 else 名.text, 根.idx if 叫 else 名.idx)
    return 出
