# -*- coding: utf-8 -*-
import 句子成分
import 單位換算
import 數詞
import 螺旋語 as 語
from 常識 import 問值
from 基本.共用 import 成組物, 號, 表
_不算東西 = ('時間', '度量', '錢')

def _怎麼(t, 種們: dict, 名字: bool, 數字: dict, 不是一堆: dict) -> tuple:
    用 = 表()['用處']
    組 = t.head.head if t.dep_ == 'pobj' and t.head.text.lower() == 'of' and 成組物(t.head.head) else None
    前 = sorted((c for c in [*(組.children if 組 is not None else ()), *t.children] if c.i < t.i and c.dep_ not in ('prep', 'relcl', 'acl', 'punct', 'cc')), key=lambda c: c.i)
    前 = sorted({x for c in 前 for x in ([c, *(k for k in c.children if k.i < t.i)] if c.dep_ in ('amod', 'nummod', 'det') else [c])}, key=lambda c: c.i)
    是 = lambda k: next((c for c in [*前, t] if c.text.lower() in 用[k]), None)
    a = next((c for c in 前 if c.text.lower() in 用['一個'] and c.dep_ == 'det'), None)
    the = next((c for c in 前 if c.text.lower() in 用['指前面那個'] and c.dep_ != 'poss'), None)
    第 = next((c for c in 前 if c.pos_ in ('ADJ', 'ADV', 'NUM') and 問值.問(c.text.lower(), '第幾')), None)
    if (問 := next((c for c in 前 if c.tag_ in ('WDT', 'WP', 'WP$') and c.dep_ in ('det', 'poss')), None)):
        return ('問的', 問)
    if (幾 := next((c for c in t.subtree if c.i < t.i and c.text.lower() == 'how' and (c.tag_ == 'WRB')), None)):
        return ('問的', 幾)
    if (另 := 是('另外的')):
        return ('另外', 另)
    if (又 := next((c for c in 前 if 種們.get(str(c.idx)) == '又一份'), None)):
        return ('另外', 又)
    if (每 := next((c for c in 前 if 種們.get(str(c.idx)) == '每一個' or c.text.lower() in 用['每一個']), None)):
        return ('每一個', 每)
    if 第 is not None:
        return ('另外', 第) if a is not None and 問值.問(第.text.lower(), '第幾') != 1 else ('第幾個', 第)
    if (沒 := next((c for c in 前 if c.text.lower() == 'no' or c.text == '0'), None)):
        return ('沒有', 沒)
    if the is not None:
        return ('前面的', the)
    if (全 := next((c for c in 前 if c.text.lower() in 用['全部']), None)):
        return ('前面的', 全)
    if (誰 := next((c for c in 前 if c.dep_ == 'poss'), None)):
        return ('誰的', 誰)
    if 名字 and (not any((str(c.idx) in 數字 for c in 前))):
        return ('名字', t)
    if (差 := (next((c for c in 前 if str(c.idx) in 不是一堆 or 種們.get(str(c.idx)) == '比多少'), None) or next((c for c in [*t.children, t.head] if c.i > t.i and 種們.get(str(c.idx)) == '比多少'), None))):
        return ('沒說', 差)
    if (都 := next((c for c in 前 if c.text.lower() in 數詞.合稱), None)):
        return ('前面的', 都)
    if a is not None:
        return ('說是什麼', a) if t.dep_ == 'attr' and t.head.lemma_ == 'be' and any((c.dep_ == 'nsubj' for c in t.head.children)) else ('新的', a)
    if (數 := next((c for c in 前 if str(c.idx) in 數字), None)):
        return ('新的', 數)
    if (些 := next((c for c in 前 if c.text.lower() in 用['沒說幾個']), None)):
        return ('沒說' if 些.text.lower() in ('many', 'much', 'any', 'most') else '新的', 些)
    return ('新的' if t.text.lower() == 'one' else '沒說', t)

def 怎麼提到(句, 文, 行們):
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    種們 = {d['位']: d['哪種'] for d in 語.取欄(行們, '用處')}
    數們 = 語.取欄(行們, '數')
    不是一堆 = {d['位']: d for d in 數們 if d['怎麼跟'] in ('倍', '其中', '幾成', '程度')}
    數字 = {d['位']: d for d in 數們 if d['位'] not in 不是一堆 and (not d['原字'].startswith('$'))}
    用到 = {d['誰'] for d in 語.取欄(行們, '角')}
    每的 = {d['誰']: d['依據'] for d in 語.取欄(行們, '角') if d['角色'] == '每' and (not d['依據'].endswith(' each'))}
    出 = []
    for t in 文:
        h = 號(t)
        if h in 詞:
            if 詞[h]['型別'] in _不算東西 or (詞[h]['型別'] == '不明' and (單位換算.單位(詞[h]['原形']) or 'unit_of_measurement' in 詞[h]['屬於'].split())) or t.idx != int(詞[h]['位']):
                continue
        elif h not in 用到 or t.text.lower() not in ('one', 'ones', *表()['用處']['另外的']):
            continue
        if h in 每的:
            出.append(語.行('提到', h, '每一個', 每的[h], t.idx, '怎麼提到'))
            continue
        句首 = t.i == 0 and h in 詞 and (詞[h]['單複'] == '多') and bool(詞[h]['屬於'])
        怎, 憑 = _怎麼(t, 種們, t.pos_ == 'PROPN' and (not 句首) and (詞.get(h, {}).get('型別') not in ('食物', '飲料', '東西', '穿戴', '家具')) or (not 句首 and t.text[0].isupper() and 句子成分.是人名(t.text)), 數字, 不是一堆)
        出.append(語.行('提到', h, 怎, 憑.text, 憑.idx, '怎麼提到'))
    return 出
