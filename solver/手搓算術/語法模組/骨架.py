# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 詞形
import 題文正規
from fractions import Fraction
_nlp = [None]
_時間 = {'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'night', 'morning', 'afternoon', 'evening', 'weekend', 'game', 'round', 'session', 'trip', 'lap'}
_介 = {'in', 'every', 'each', 'per', 'of', 'by', 'to', 'from', 'for', 'at', 'on', 'with'}
_代 = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'i', 'we', 'you'}

def _剖(s):
    if _nlp[0] is None:
        import spacy
        try:
            import 剖句快取
            剖句快取.裝()
        except Exception:
            pass
        _nlp[0] = spacy.load('en_core_web_sm')
    return _nlp[0](s)
_功能詞 = set('i me my mine you your yours he him his she her hers it its we us our ours they them their theirs this that these those\na an the some any each every all both either neither no none another other such what which who whom whose where when why how\nfrom to of in on at by for with about against between into onto through during before after above below up down out off over under\nagain further then once here there than too very can will just should would could might must shall may and or but nor so yet if because\nas until while is am are was were be been being have has had having do does did doing not also many much more most few fewer less least\nper apiece among within without upon toward towards across along around behind beside besides beyond near since though although whether'.split())

def _已知(w: str) -> bool:
    if w.lower() in _功能詞:
        return True
    try:
        from 詞網帳 import wn
        w = w.lower()
        for pos in ('n', 'v', 'a', 'r'):
            m = wn.morphy(w, pos)
            if m and any((l.name() == m for s in wn.synsets(m, pos) for l in s.lemmas())):
                return True
        return False
    except Exception:
        return True

def _原形(tok) -> str:
    w = tok.text.lower()
    if _已知(w):
        l = tok.lemma_.lower()
        if w.endswith('ies') and l == w[:-3] + 'y' and _已知(w[:-1]):
            return w[:-1]
        if (tok.pos_ == 'NOUN' or (tok.pos_ == 'PROPN' and tok.text.islower())) and (l == w or w.endswith('s')) and (w != 'people'):
            return 詞形.幹(w) or w
        return l
    if tok.pos_ == 'VERB' and (v := 詞形.動詞原形(w)):
        return v
    if tok.pos_ == 'NOUN' and w.endswith('s') and (幹 := 詞形.幹(w)) and (幹 != w):
        return 幹
    for 尾, 換 in (('ies', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ing', '')):
        if w.endswith(尾) and len(w) - len(尾) >= 3:
            return w[:-len(尾)] + 換
    return w

def _號(編號表, 類, 原, 已知):
    if 已知:
        return 原
    表 = 編號表.setdefault(類, {})
    if 原 not in 表:
        表[原] = f'{類}{len(表) + 1}'
    return 表[原]

def _值(tok):
    t = tok.text.replace(',', '').lstrip('$')
    try:
        return Fraction(t)
    except (ValueError, ZeroDivisionError):
        try:
            import 數詞
            v = 數詞.值(tok.text.lower()) if hasattr(數詞, '值') else None
            return Fraction(v) if v is not None else None
        except Exception:
            return None

def _片頭(tok):
    前 = [c for c in tok.children if c.dep_ == 'compound' and c.i < tok.i]
    return ' '.join([c.text for c in 前] + [tok.text])

def _像名詞(w: str) -> bool:
    if not _已知(w.lower()):
        return True
    try:
        from 詞網帳 import wn
        return bool(wn.synsets(w.lower(), 'n')) and (not wn.synsets(w.lower(), 'a')) and (not wn.synsets(w.lower(), 's'))
    except Exception:
        return False
_關係詞 = {'friend', 'sister', 'brother', 'neighbor', 'neighbour', 'cousin', 'mother', 'mom', 'father', 'dad', 'son', 'daughter', 'aunt', 'uncle', 'grandma', 'grandpa', 'teacher', 'classmate', 'coach', 'boss', 'wife', 'husband', 'partner', 'roommate', 'teammate'}

def _錨點吸附(名t, 原):
    群 = [名t] + [c for c in 名t.children if c.dep_ in ('appos', 'compound')]
    錨 = next((x for x in reversed(群) if x.pos_ == 'PROPN' or 原(x)[:1].isupper()), None)
    if 錨 is None or (錨.i == 名t.i and (not any((c.dep_ in ('amod', 'compound', 'poss') for c in 名t.children)))):
        return (錨 if 錨 is not None and 錨.i != 名t.i else None, [])
    吸 = []
    擁 = None
    for x in sorted(set(名t.subtree), key=lambda x: x.i):
        if x.i == 錨.i or x.dep_ in ('det', 'punct', 'cc'):
            continue
        if x.dep_ == 'poss':
            擁 = x.text.lower()
            continue
        w = 原(x)
        if x.pos_ == 'ADJ' or x.dep_ == 'amod':
            吸.append({'屬性': w, '層': '碼' if _已知(w) else '推'})
        elif w.lower() in _關係詞:
            吸.append({'關係': w.lower(), '屬於': 擁 or '主詞', '層': '碼'})
        elif not _已知(w):
            吸.append({'標籤': w, '號': 'N1', '層': '推'})
        else:
            吸.append({'標籤': w, '層': '帳'})
    for d in 吸:
        if '關係' in d and 擁:
            d['屬於'] = 擁
    return (錨, 吸)

def 關係鏈(片: str):
    s = re.sub('\\s+', ' ', 片.strip().rstrip('.!?'))
    同位 = None
    m = re.match('^(.*?),\\s*([A-Z][a-z]+)$', s)
    if m:
        s, 同位 = (m.group(1), m.group(2))
    段們 = [re.sub('^(?:the|a|an|his|her|their|my|our)\\s+', '', x.strip(), flags=re.I) for x in re.split('\\s+of\\s+', s)]
    環們, 錨 = ([], None)
    for 段 in reversed(段們):
        詞們 = [x for x in re.split("'s\\s*|’s\\s*", 段) if x]
        for i, w in enumerate(詞們):
            w = w.strip()
            if i == 0 and 錨 is None and (w[:1].isupper() or w.lower() in ('his', 'her', 'their', 'my', 'our')):
                錨 = w
                continue
            if not re.fullmatch('[A-Za-z]+', w):
                return None
            環們.append(w.lower())
    if 錨 is None or not 環們:
        return None
    if not all((w in _關係詞 or not _已知(w) for w in 環們)):
        return None
    return (錨, 環們, 同位)

def _鏈入表(T, 鏈, 來):
    錨, 環們, 同位 = 鏈
    前 = T.元素(錨, 來)
    吸 = []
    for k, w in enumerate(環們):
        末 = k == len(環們) - 1
        if 末 and 同位:
            X = T.元素(同位, 來)
        else:
            X = T.新('人', 1, [], 來, f"{錨} 的 {'的 '.join(環們[:k + 1])}")
        生 = not w in _關係詞
        T.關(X, f'是…的{w}', 前)
        吸.append({'關係': w, '屬於': T.節點[前]['名'], '層': '推' if 生 else '碼', **({'號': f"N{sum((1 for d in 吸 if d['層'] == '推')) + 1}"} if 生 else {})})
        前 = X
    return (前, 吸)

def _代換(句):
    詞 = 句.split(' ')
    原 = {}
    有動 = False
    _限 = ('the', 'a', 'an', 'his', 'her', 'their', 'my', 'our', 'this', 'that', 'every', 'each')
    for i, w in enumerate(詞):
        核 = re.sub('[^A-Za-z]', '', re.sub("['’]s\\W*$", '', w))
        if not 核 or 核[0].isupper() or _已知(核.lower()):
            continue
        前 = re.sub('[^A-Za-z]', '', 詞[i - 1]) if i else ''
        前前 = re.sub('[^A-Za-z]', '', 詞[i - 2]).lower() if i >= 2 else ''
        if i and (not 有動) and (前.lower() not in _限) and (前[:1].isupper() or 前.lower() in _代 or 前.lower() in ('then', 'also', 'and') or (前前 in _限 and _像名詞(前) and re.search('(?:s|ed)$', 核))):
            有動 = True
            代 = 'makes' if 核.endswith('s') else 'made' if 核.endswith('ed') else 'making' if 核.endswith('ing') else 'make'
        else:
            代 = 'things' if 核.endswith('s') else 'thing'
        詞[i] = w.replace(核, 代)
        原[代 + '@' + str(i)] = 核
    return (' '.join(詞), 原)

def 骨架(句: str, 編號表: dict | None=None) -> dict | None:
    編號表 = {} if 編號表 is None else 編號表
    代句, 原字 = _代換(句)
    doc = _剖(代句)
    字位 = {}
    for k, w in 原字.items():
        i = int(k.split('@')[1])
        字位[sum((len(x) + 1 for x in 代句.split(' ')[:i]))] = w

    def 原(tok):
        w = 字位.get(tok.idx)
        return w if w else tok.text
    _原形0 = _原形

    def _原形2(tok):
        w = 字位.get(tok.idx)
        if not w:
            return _原形0(tok)
        for 尾, 換 in (('ies', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ing', '')):
            if w.lower().endswith(尾) and len(w) - len(尾) >= 3:
                return w.lower()[:-len(尾)] + 換
        return w.lower()

    def _知(tok):
        return tok.idx not in 字位 and _已知(tok.text.lower())
    root = next((t for t in doc if t.dep_ == 'ROOT'), None)
    if root is None:
        return None
    主t = next((c for c in root.children if c.dep_ in ('nsubj', 'nsubjpass')), None)
    if 主t is None:
        return None
    被動 = 主t.dep_ == 'nsubjpass' or any((c.dep_ == 'auxpass' for c in root.children))
    動t = root
    動原 = _原形2(動t)
    動已知 = _知(動t) and 動t.pos_ in ('VERB', 'AUX')
    if 動t.pos_ not in ('VERB', 'AUX') and _知(動t):
        動已知 = True
    import 每句出事實 as _M
    向 = _M._方向().get(原(動t).lower()) or _M._方向().get(動原)
    動義 = '改' if 向 else '不改' if 動已知 else '未知'
    數們 = []
    片語們 = []
    受 = None
    for t in doc:
        if t.like_num or re.fullmatch('\\$?\\d+(?:[.,]\\d+)?', t.text):
            v = _值(t)
            if v is None:
                continue
            名t = t.head if t.dep_ in ('nummod', 'quantmod') else None
            if 名t is not None and 名t.head.dep_ == 'prep' and (名t.dep_ == 'pobj'):
                介 = 名t.head.text.lower()
                名 = _原形2(名t)
                片語們.append({'介': 介, '數': v, '名': 名, '類': '時間' if 名 in _時間 else '其他'})
                continue
            前錢 = t.i > 0 and doc[t.i - 1].text == '$'
            if 前錢 or (名t is not None and 名t.text == '$'):
                物, 物知 = ('dollar', True)
            elif 名t is None and t.text.startswith('$'):
                物, 物知 = ('dollar', True)
            elif 名t is None:
                物, 物知 = (None, True)
            else:
                物, 物知 = (_原形2(名t), _知(名t))
                if 物 == 'dollar' or 名t.text == '$':
                    物, 物知 = ('dollar', True)
            數們.append({'值': v, '文': t.text, '物': 物, '物號': _號(編號表, 'O', 物, 物知) if 物 else None, '物已知': 物知, '位': t.idx})
    吸附們 = []
    for t in doc:
        if t.dep_ == 'dative' and t.pos_ == 'ADP' and (t.head.i == root.i) and (t.text.lower() in ('to', 'for')) and (受 is None):
            名t = next((c for c in t.children if c.dep_ == 'pobj'), None)
            if 名t is not None:
                錨, 吸 = _錨點吸附(名t, 原)
                if 錨 is not None:
                    受, 吸附們 = (原(錨), 吸)
                    continue
                if 名t.pos_ == 'PROPN' or 原(名t)[:1].isupper() or 名t.text.lower() in _代:
                    受 = 原(名t)
                    continue
        if t.dep_ == 'prep' and t.text.lower() in _介 and (t.head.i == root.i):
            名t = next((c for c in t.children if c.dep_ == 'pobj'), None)
            if 名t is None or any((c.like_num for c in 名t.children)):
                continue
            名 = _原形2(名t)
            類 = '人' if 名t.pos_ == 'PROPN' or 名t.text.lower() in _代 else '時間' if 名 in _時間 else '其他'
            片語們.append({'介': t.text.lower(), '數': None, '名': _片頭(名t), '類': 類})
            if t.text.lower() in ('to', 'from') and 受 is None:
                錨, 吸 = _錨點吸附(名t, 原)
                if 錨 is not None:
                    受, 吸附們 = (原(錨), 吸)
                elif 類 == '人' or 原(名t)[:1].isupper():
                    受 = 名t.text
        if t.dep_ in ('dative', 'iobj') and t.head.i == root.i and (t.pos_ != 'ADP'):
            受 = t.text
        if t.dep_ == 'det' and t.text.lower() in ('every', 'each') and (t.head.head.i == root.i) and (t.head.dep_ == 'npadvmod'):
            片語們.append({'介': t.text.lower(), '數': None, '名': _原形2(t.head), '類': '時間' if _原形2(t.head) in _時間 else '其他'})
    主 = ' '.join((原(w) for w in 主t.subtree if w.dep_ in ('compound', 'poss', 'case') or w.i == 主t.i))
    物0 = 數們[0]['物'] if 數們 else None
    骨 = {'主': 主, '被動': 被動, '動': 原(動t), '動原': 動原, '動號': _號(編號表, 'V', 動原, 動已知 or bool(向)), '動已知': 動已知 or bool(向), '動義': 動義, '動向': 向, '數們': 數們, '物': 物0, '物號': 數們[0]['物號'] if 數們 else None, '片語們': 片語們, '受': 受, '編號表': 編號表, '時': 時間點(句, 動t), '時段': 時段(句), '量詞們': 量詞們(句)}
    主類, 主層 = 名類源(原(主t), 位='主') if 主t.pos_ != 'PRON' else ('人' if 主t.text.lower() in ('he', 'she', 'him', 'her', 'i', 'we', 'you') else '主體', '碼')
    骨['主體'] = {'名': 主, '類': 主類, '層': 主層}
    if 主t.pos_ != 'PRON' and (not _知(主t)) and (not 主t.text[:1].isupper()):
        骨['主體']['號'] = _號(編號表, 'O', _原形2(主t), False)
    受t = next((t for t in doc if 原(t) == 受), None) if 受 else None
    if 受t is not None:
        類o, 層o = 名類源(受t.text, 位='主') if 受t.pos_ != 'PRON' else ('人', '碼')
        介o = next((a.text.lower() for a in 受t.ancestors if a.pos_ == 'ADP'), None) or '間接受詞'
        骨['對象'] = {'名': 受, '類': 類o, '層': 層o, '介': 介o}
        if 吸附們:
            骨['對象']['吸附'] = 吸附們
    else:
        骨['對象'] = None
    骨['受體'] = []
    錢向 = _錢向.get(動原)
    主數位 = {c.idx for c in 主t.children if c.dep_ == 'nummod'} if not 被動 else set()
    for d in 數們:
        if d['位'] in 主數位:
            continue
        類, 層 = 名類源(d['物'], 位='受') if d['物'] else (None, '推')
        結 = 單位結構(句, d['物']) if d['物'] and 類 != '單位' else None
        if 結:
            類, 層 = ('單位', '推')
            骨['受體'].append({'名': d['物'], '號': d['物號'], '類': 類, '層': 層, '依據': 結[0], '數': d['值'], '量詞': [], '向': None})
            if 結[1]:
                y類, y層 = 名類源(結[1], 位='受')
                骨['受體'].append({'名': 結[1], '號': _號(編號表, 'O', 結[1], _已知(結[1])), '類': y類, '層': y層, '數': None, '單位': d['物'], '量詞': [q['詞'] for q in 骨['量詞們']], '向': 錢向[0] if 錢向 else 向})
            continue
        if 錢向:
            向d = 錢向[1] if 類 == '錢' else 錢向[0]
        else:
            向d = 向
        骨['受體'].append({'名': d['物'], '號': d['物號'], '類': 類, '層': 層, '數': d['值'], '量詞': [q['詞'] for q in 骨['量詞們']], '向': 向d})
    if not 骨['受體'] and 動t.pos_ == 'VERB':
        賓 = [c for c in 動t.children if c.dep_ in ('dobj', 'obj')]
        施 = [c for p in 動t.children if p.dep_ == 'agent' for c in p.children if c.dep_ == 'pobj']
        if 被動 and (not 賓) and (len(施) <= 1):
            賓 = [主t]
            if 施:
                類, 層 = 名類源(原(施[0]), 位='主')
                骨['主體'] = {'名': 原(施[0]), '類': 類, '層': 層}
            else:
                骨['主體'] = {'名': None, '類': '主體', '層': '推'}
        if len(賓) == 1 and 賓[0].pos_ in ('NOUN', 'PROPN') and (not list(賓[0].conjuncts)):
            專 = 賓[0].pos_ == 'PROPN' or 原(賓[0])[:1].isupper()
            名 = 原(賓[0]) if 專 else _原形2(賓[0])
            類, 層 = 名類源(名, 位='受')
            骨['受體'].append({'名': 名, '號': 名 if 專 else _號(編號表, 'O', 名, _知(賓[0])), '類': 類, '層': 層, '數': None, '量詞': [], '向': None})
    for m in re.finditer('(?:\\$\\s?\\d[\\d.]*|\\d[\\d.]*\\s+(?:dollars?|cents?))\\s+(?:per|a|an|each) ([a-z]+)\\b', 句):
        tok = next((x for x in doc if x.idx == m.start(1)), None)
        名 = _原形2(tok) if tok is not None else m.group(1)
        if 名 in _時間 or any((r['名'] == 名 for r in 骨['受體'])):
            continue
        類, 層 = 名類源(名, 位='受')
        骨['受體'].append({'名': 名, '號': _號(編號表, 'O', 名, _知(tok) if tok is not None else _已知(名)), '類': '受體' if 類 == '單位' else 類, '層': 層, '依據': 'per 計價對象', '數': None, '量詞': [], '向': None})
    施t = next((c for p0 in 動t.children if p0.dep_ == 'agent' for c in p0.children if c.dep_ == 'pobj'), None) if 被動 else None
    if 施t is not None and 骨['受體']:
        類a, 層a = 名類源(原(施t), 位='主')
        骨['主體'] = {'名': 原(施t), '類': 類a, '層': 層a}
        for r in 骨['受體']:
            if r.get('向') is None and r.get('數') is not None:
                r['向'] = (錢向[1] if r.get('類') == '錢' else 錢向[0]) if 錢向 else 向
    骨['施t'] = 施t
    骨['方法'] = {'動號': 骨['動號'], '動義': 骨['動義'], '時': 骨['時'], '時段': 骨['時段'], '層': '碼' if 骨['動向'] or 骨['動已知'] else '推'}
    if 骨['動義'] == '未知':
        反 = 動類由綁定(骨)
        if 反:
            骨['反推向'], 骨['反推'] = (反[0], 反[1])
    _成集合(骨, doc, 主t, 句, 編號表, 原)
    return 骨
_錢向 = {'buy': ('得', '失'), 'purchase': ('得', '失'), 'order': ('得', '失'), 'sell': ('失', '得'), 'trade': (None, None), 'pay': (None, '失'), 'spend': (None, '失'), 'cost': (None, '失'), 'donate': ('失', '失'), 'earn': (None, '得'), 'make': ('得', '得'), 'collect': ('得', '得'), 'receive': ('得', '得'), 'save': (None, '得'), 'charge': (None, '得'), 'owe': (None, None), 'lend': ('失', '失'), 'borrow': ('得', '得')}
_上位類 = {'monetary_unit.n.01': '錢', 'time_unit.n.01': '時間', 'person.n.01': '人', 'animal.n.01': '動物', 'organization.n.01': '組織', 'social_group.n.01': '組織', 'artifact.n.01': '物品', 'food.n.01': '物品', 'food.n.02': '物品', 'plant.n.02': '物品', 'substance.n.01': '物品', 'money.n.01': '物品', 'currency.n.01': '物品', 'time_period.n.01': '時間', 'unit_of_measurement.n.01': '單位'}
_帳檔 = None
_帳 = None

def _帳路():
    import os
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '詞類帳.jsonl')

def 詞類帳() -> dict:
    global _帳
    if _帳 is None:
        import json
        _帳 = {}
        try:
            for l in open(_帳路(), encoding='utf-8', errors='replace'):
                try:
                    d = json.loads(l)
                    _帳[d['詞'], d['種']] = d
                except Exception:
                    continue
        except OSError:
            pass
    return _帳

def 記詞類(詞: str, 種: str, 類: str, 依據: str):
    import json, os, datetime
    帳 = 詞類帳()
    if (詞, 種) in 帳:
        return
    d = {'詞': 詞, '種': 種, '類': 類, '依據': 依據, '時': datetime.datetime.now().strftime('%m-%d %H:%M')}
    帳[詞, 種] = d
    if os.environ.get('詞類帳寫', '1') == '0':
        return
    行 = json.dumps(d, ensure_ascii=False) + '\n'
    try:
        import importlib.util, sys
        m = sys.modules.get('鎖追加')
        if m is None:
            p = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '團隊系統', '鎖追加.py'))
            spec = importlib.util.spec_from_file_location('鎖追加', p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            sys.modules['鎖追加'] = m
        m.追加(_帳路(), 行)
    except Exception:
        try:
            fd = os.open(_帳路(), os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, 'O_BINARY', 0), 420)
            try:
                os.write(fd, 行.encode('utf-8'))
            finally:
                os.close(fd)
        except Exception:
            pass

def _wn上位(w: str):
    w = w.lower()
    try:
        from 詞網帳 import wn as _wn
        w = _wn.morphy(w, 'n') or w
    except Exception:
        pass
    d = 詞類帳().get((w, '名'))
    if d is not None:
        return None if d['類'] == '【缺常識】' else d['類']
    try:
        from 詞網帳 import wn
    except Exception:
        return None
    類, 據 = wn主要義類(w)
    if 類:
        記詞類(w, '名', 類, 據)
    return 類
_上位鍵 = ('monetary_unit.n.01', 'time_unit.n.01', 'person.n.01', 'animal.n.01', 'organization.n.01', 'social_group.n.01', 'money.n.01', 'currency.n.01', 'food.n.01', 'food.n.02', 'plant.n.02', 'time_period.n.01', 'unit_of_measurement.n.01', 'substance.n.01', 'artifact.n.01')

def _義類(s):
    for path in s.hypernym_paths():
        名們 = {x.name() for x in path}
        for k in _上位鍵:
            if k in 名們:
                return (_上位類[k], k)
    return (None, None)

def wn主要義類(w: str):
    from 詞網帳 import wn

    def _次(s):
        return sum((l.count() for l in s.lemmas() if l.name() == w))
    義們 = [s for s in wn.synsets(w, 'n') if any((l.name() == w for l in s.lemmas()))]
    if not 義們:
        return (None, None)
    形次 = sum((_次(s) for s in wn.synsets(w, 'a') + wn.synsets(w, 's') if any((l.name() == w for l in s.lemmas()))))
    名次 = [_次(s) for s in 義們]
    if 形次 > sum(名次):
        return (None, None)
    類們 = [_義類(s) for s in 義們]
    if len({c for c, _ in 類們}) == 1 and 類們[0][0]:
        return (類們[0][0], f'WordNet 上位詞 {類們[0][1]}（全部 {len(義們)} 義同類）')
    主 = 名次[0] > max(名次[1:], default=-1) or not any(名次)
    if 類們[0][0] and 主:
        return (類們[0][0], f'WordNet 上位詞 {類們[0][1]}（主要義 {義們[0].name()} 頻次 {名次[0]}/{sum(名次)}）')
    if 類們[0][0] and (not any((c == '人' for c, _ in 類們))):
        return (類們[0][0], f'WordNet 上位詞 {類們[0][1]}（第一義 {義們[0].name()}；沒有任何義項是人）')
    return (None, None)
_已會名類 = {'dollar': '錢', 'cent': '錢', 'money': '錢', 'hour': '時間', 'minute': '時間', 'day': '時間', 'week': '時間', 'month': '時間', 'year': '時間', 'person': '人', 'people': '人', 'student': '人', 'friend': '人', 'teacher': '人', 'child': '人', 'kid': '人', 'men': '人', 'women': '人', 'children': '人'}

def 名類源(w: str, 位: str='受') -> tuple[str, str]:
    if not w:
        return ('受體' if 位 == '受' else '主體', '推')
    if w.lower() in ('he', 'she', 'him', 'her', 'i', 'we', 'you', 'me', 'us'):
        return ('人', '碼')
    if w[:1].isupper():
        try:
            import 句子成分
            if 句子成分.是人名(w):
                return ('人', '碼')
        except Exception:
            pass
        if 位 == '主':
            return ('人', '碼')
    頭 = w.split()[-1].lower()
    try:
        from 詞網帳 import wn as _wn
        頭 = _wn.morphy(頭, 'n') or 頭
    except Exception:
        pass
    if 頭 in _已會名類:
        return (_已會名類[頭], '碼')
    if (量詞表().get(頭) or {}).get('類') == '單位':
        return ('單位', '帳')
    d = 詞類帳().get((頭, '名'))
    if d is not None and d['類'] != '單位':
        return (d['類'] if d['類'] != '【缺常識】' else '主體' if 位 == '主' else '受體', '帳')
    if d is not None:
        return ('主體' if 位 == '主' else '受體', '帳')
    try:
        類 = _wn上位(頭)
    except Exception:
        類 = None
    if 類 == '單位':
        類 = None
    return (類 or ('主體' if 位 == '主' else '受體'), '推')
_單位結構們 = [('數 X of Y', '\\b(?:\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|a few|several) {w}s? of (?:the |her |his |their )?(?P<y>[a-z]+)'), ('a X of Y', '\\b(?:a|an|one|each|every) {w} of (?:the |her |his |their )?(?P<y>[a-z]+)'), ('X-long／wide 量度', '\\b{w}s?[- ](?:long|wide|tall|high|deep|thick)\\b')]

def 單位結構(句: str, w: str):
    if not w:
        return None
    for 名, 樣 in _單位結構們:
        m = re.search(樣.format(w=re.escape(w.lower())), 句.lower())
        if m:
            return (名, m.groupdict().get('y'))
    return None

def _成集合(骨, doc, 主t, 句, 編號表, 原):
    try:
        import 集合表 as _集
    except Exception:
        return
    T = 編號表.setdefault('集合表', _集.表())
    來 = 句[:80]

    def 人群(tok, 格):
        if tok is None or 格 is None:
            return
        if tok.pos_ == 'PRON' and tok.text.lower() in ('they', 'them') and 編號表.get('末集合'):
            格.update({'集': 編號表['末集合'], '標籤': T.節點[編號表['末集合']]['型別'], '元素': list(T.節點[編號表['末集合']]['成員']), '數': T.節點[編號表['末集合']]['基數']})
            return
        if tok.text.lower() in ('some', 'most', 'all', 'few', 'several') or tok.like_num:
            of = next((c for c in tok.children if c.dep_ == 'prep' and c.text.lower() == 'of'), None)
            if of is not None and 編號表.get('末集合'):
                母 = 編號表['末集合']
                n = None if not tok.like_num else _值(tok)
                S = T.新(T.節點[母]['型別'], int(n) if n is not None else T.節點[母]['基數'] if tok.text.lower() == 'all' else None, [], 來, tok.text + ' of them')
                T.關(S, '子集', 母)
                格.update({'集': S, '標籤': T.節點[S]['型別'], '元素': [], '數': T.節點[S]['基數']})
                return
        名們 = [tok] + list(tok.conjuncts)
        專 = all((x.pos_ == 'PROPN' or 原(x)[:1].isupper() for x in 名們)) and (not any((x.text.lower() in ('the', 'his', 'her') for x in 名們)))
        if 專 and len(名們) == 1:
            k = T.元素(原(tok), 來)
            格.update({'集': k, '標籤': T.節點[k]['型別'], '元素': [k], '數': 1})
            return
        if 專:
            成 = [T.元素(原(x), 來) for x in 名們]
            S = T.新('人', len(成), 成, 來, ' and '.join((原(x) for x in 名們)))
            for e in 成:
                T.關(e, '成員', S)
            編號表['末集合'] = S
            格.update({'集': S, '標籤': '人', '元素': 成, '數': len(成)})
            return
        n = next((_值(c) for c in tok.children if c.dep_ == 'nummod'), None)
        複 = tok.tag_ in ('NNS', 'NNPS') or (n is not None and n > 1)
        if 複:
            標 = 格.get('類') if 格.get('類') not in (None, '主體', '受體') else '物品'
            片 = ' '.join((原(x) for x in tok.subtree if x.dep_ in ('poss', 'nummod', 'det', 'amod', 'compound') or x.i == tok.i))
            S = T.新(標, int(n) if n is not None else None, [], 來, 片)
            擁 = next((c for c in tok.children if c.dep_ == 'poss'), None)
            if 擁 is not None:
                T.關(S, '屬於', 原(擁))
            編號表['末集合'] = S
            格.update({'集': S, '標籤': 標, '元素': [], '數': T.節點[S]['基數']})
            return
        格.update({'集': 格.get('號') or 格.get('名'), '標籤': 格.get('類'), '元素': [], '數': 1 if 格.get('類') in ('人', '動物') else None})

    def 鏈格(tok, 格):
        if tok is None or 格 is None:
            return False
        頭 = tok
        while 頭.dep_ in ('poss', 'appos') or (頭.dep_ == 'pobj' and 頭.head.text.lower() == 'of'):
            if 頭.head.i == 頭.i:
                break
            頭 = 頭.head if 頭.head.pos_ != 'ADP' else 頭.head.head
        片 = ' '.join((原(x) if x.text not in ("'s", '’s') else x.text for x in 頭.subtree)).replace(" 's", "'s").replace(' ’s', '’s').replace(' ,', ',')
        鏈 = 關係鏈(片)
        if not 鏈:
            return False
        X, 吸 = _鏈入表(T, 鏈, 來)
        n = T.節點[X]
        格.update({'名': 鏈[2] or n['名'], '類': '人', '集': X, '標籤': '人', '元素': [X] if n['基數'] == 1 and (not n['成員']) and 鏈[2] else list(n['成員']), '數': 1, '吸附': 吸, '鏈': 鏈[1]})
        return True
    群頭 = 骨.pop('施t', None) or 主t
    if 主t.text.lower() in ('each', 'both', 'all') and 主t.pos_ in ('PRON', 'DET'):
        群頭 = next((c for c in 主t.children if c.dep_ in ('nmod', 'appos', 'compound') and c.pos_ in ('PROPN', 'NOUN')), 主t)
    if not 鏈格(群頭, 骨.get('主體')):
        人群(群頭, 骨.get('主體'))
    if 群頭 is not 主t and 骨.get('主體'):
        骨['主體']['名'] = ' and '.join((原(x) for x in [群頭] + list(群頭.conjuncts)))
        骨['主體']['類'] = 骨['主體'].get('標籤') or 骨['主體']['類']
    對 = 骨.get('對象')
    if 對:
        對t = next((x for x in doc if 原(x) == 對['名']), None)
        if not 鏈格(對t, 對):
            人群(對t, 對)
        for d in 對.get('吸附') or [] if not 對.get('鏈') else []:
            if '關係' in d:
                T.關(對['集'], '是…的', f"{d['屬於']} {d['關係']}")
    低 = 句.lower()
    分配 = '每元素' if re.search('\\b(?:each|apiece)\\b(?! of the [a-z]+s? (?:has|have|had|is|was))', 低) and (not re.search('\\beach [a-z]+ (?:costs?|has|holds)\\b', 低)) else '平分' if re.search('\\b(?:equally|evenly)\\b|\\bshared?\\b[^.]*\\b(?:among|between)\\b|\\bsplit\\b[^.]*\\b(?:among|between|equally|evenly)\\b', 低) else None
    骨['方法']['分配'] = 分配
    for r in 骨.get('受體') or []:
        r.update({'集': r.get('號') or r.get('名'), '標籤': r.get('類'), '元素': []})
        r['數基'] = '每元素' if 分配 == '每元素' else '合計'
_持有動 = {'have', 'has', 'hold', 'carry', 'keep', 'own', 'walk', 'come', 'bring', 'arrive', 'enter', 'start'}
_交款動 = {'pay', 'hand', 'give', 'pass', 'tender'}
_收錢人 = re.compile('(?i)\\b(?:cashier|clerk|shopkeeper|seller|vendor|store owner|shop owner|salesperson|the store|the shop)\\b')

def 錢角色(句: str) -> list[dict]:
    g = 骨架(句)
    if not g:
        return []
    動 = g['動原']
    錢們 = [(r['數'], '受') for r in g['受體'] if r.get('類') == '錢' and r.get('數') is not None]
    錢們 += [(p['數'], p['介']) for p in g['片語們'] if p.get('數') is not None and (p.get('名') in ('bill', 'note', 'dollar') or '$' in 句)]
    out = []
    低 = 句.lower()
    for v, 位 in 錢們:
        文 = re.escape(f'{v}' if v.denominator == 1 else f'{float(v)}'.rstrip('0')) + ('0*' if v.denominator != 1 else '')
        if re.search('\\$\\s?' + 文 + '(?:\\.0+)?\\s+(?:in change|back|as change)\\b|\\bchange (?:of|was|is) \\$\\s?' + 文, 低):
            out.append({'值': v, '角色': '找零', '依據': 'in change／back'})
            continue
        if re.search('\\b(?:costs?|cost|priced at|at)\\s+\\$\\s?' + 文 + '\\b|\\$\\s?' + 文 + '(?:\\.0+)?\\s+(?:each|apiece|per|a piece)\\b|\\b(?:buys?|bought|purchases?|purchased|orders?|ordered|gets?|got|picks?|picked)\\s+(?:a|an|one|the)?\\s*\\$\\s?' + 文 + '\\b', 低):
            out.append({'值': v, '角色': '價', '依據': 'cost／each 跟在這筆錢旁'})
            continue
        if re.search('\\$\\s?' + 文 + '(?:\\.0+)?\\s+(?:for|on)\\b|\\b' + 文 + '(?:\\.0+)?\\s+dollars?\\s+(?:for|on)\\b', 低) and 動 in ('pay', 'spend', 'give', 'hand') and (not _收錢人.search(句)):
            out.append({'值': v, '角色': '花', '依據': 'pay／spend $N for／on X＝花費（大修 12-17：Jin paid $27 for rope）'})
            continue
        if 動 in _交款動 and (位 == 'with' or (位 == '受' and (_收錢人.search(句) or 動 == 'pay' or (動 in ('give', 'hand') and (not (g.get('對象') or {}).get('類') == '人'))))):
            out.append({'值': v, '角色': '交款', '依據': f'{動}＋{位}'})
        elif 動 in _持有動 and 位 in ('受', 'with'):
            out.append({'值': v, '角色': '持有', '依據': f'{動}＋{位}'})
        elif 動 in ('cost', 'buy', 'purchase', 'sell', 'spend', 'order') or 位 in ('for', 'at'):
            out.append({'值': v, '角色': '價', '依據': f'{動}＋{位}'})
    return out

def 名類(w: str, 位: str='受') -> str:
    return 名類源(w, 位)[0]
_時起 = re.compile('(?i)^(?:in the morning|at first|first|initially|originally|at the start|in the beginning)\\b|\\b(?:already|at first|initially|originally)\\b')
_時下 = re.compile('(?i)\\b(?:later|afterwards?|next|then|now|finally|after that|in the afternoon|in the evening|the following (?:day|morning|week)|the next (?:day|morning|week)|at dusk|at night)\\b')
_時同 = re.compile('(?i)\\b(?:while|at the same time|meanwhile|simultaneously)\\b')
_時段 = re.compile('(?i)\\b(?:(?:in|during) the (?:early |late )?(?:morning|afternoon|evening|night)|at (?:noon|night|midnight|dawn|dusk)|(?:on )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|(?:yesterday|today|tomorrow|tonight)|(?:the )?(?:first|second|third|next|following|last) (?:day|week|month|year|morning|night|hour)|(?:this|last|next) (?:morning|afternoon|evening|week|month|year))\\b')

def 時段(句: str) -> str | None:
    m = _時段.search(句)
    return m.group(0).lower() if m else None

def 時間點(句: str, 動t=None) -> str | None:
    if _時同.search(句):
        return '同'
    if _時下.search(句):
        return '下'
    if _時起.search(句):
        return '起'
    if 動t is not None and (getattr(動t, 'tag_', '') == 'VBD' or any((c.dep_ == 'auxpass' and c.tag_ == 'VBD' for c in getattr(動t, 'children', ())))):
        return '起'
    return None
_量表 = [None]

def 量詞表() -> dict:
    if _量表[0] is None:
        import json, os
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '數量詞表.jsonl')
        out = {}
        try:
            for l in open(p, encoding='utf-8'):
                l = l.strip()
                if l:
                    d = json.loads(l)
                    out[d['詞']] = d
        except OSError:
            pass
        _量表[0] = out
    return _量表[0]

def 量詞們(句: str) -> list[dict]:
    表 = 量詞表()
    out = []
    for w in re.findall('[A-Za-z]+|%', 句):
        k = 'percent' if w == '%' else w.lower()
        k2 = {'thirds': 'third', 'quarters': 'quarter', 'halves': 'half', 'doubled': 'double', 'doubles': 'double', 'tripled': 'triple'}.get(k, k)
        if k2 in 表:
            out.append({'詞': k2, '類': 表[k2]['類']})
    return out

def 動類由綁定(骨: dict):
    if not 骨 or not 骨['數們']:
        return None
    錢 = any((d['物'] == 'dollar' for d in 骨['數們']))
    for p in 骨['片語們']:
        if 錢 and p['介'] in ('on', 'for') and (p['類'] != '人'):
            return ('失', f"錢 {p['介']} 物＝花費")
        if p['介'] == 'from' and p['類'] == '人':
            return ('得', 'from 人＝收到')
        if p['介'] == 'to' and p['類'] == '人':
            return ('失', 'to 人＝給出')
    return None

def 需方向(骨: dict) -> bool:
    if not 骨 or not 骨['數們']:
        return False
    if any((p['介'] in ('per', 'every', 'each') and p['類'] == '時間' or (p['介'] == 'in' and p['類'] == '時間' and (p['數'] is not None)) for p in 骨['片語們'])):
        return False
    return True
_代表 = {'得': ('gets', 'got', 'getting', 'get'), '失': ('loses', 'lost', 'losing', 'lose'), '花': ('spends', 'spent', 'spending', 'spend'), '不改': ('makes', 'made', 'making', 'make')}

def _同形(原: str, 組) -> str:
    w = 原.lower()
    if w.endswith('ing'):
        return 組[2]
    if w.endswith('ed'):
        return 組[1]
    if w.endswith('s'):
        return 組[0]
    return 組[3]

def _前後狀態向(q: str, s: str, 骨: dict):
    if len(骨['數們']) != 1 or not 骨['物']:
        return None
    n = 骨['數們'][0]['值']
    i = q.find(s)
    前, 後 = (q[:i], q[i + len(s):])
    物 = re.escape(骨['物'][:max(3, len(骨['物']) - 1)])
    ma = list(re.finditer('\\b(?:has|had|have|started with|starts with)\\s+(\\d+(?:\\.\\d+)?)\\s+(?:[a-z-]+\\s+)?' + 物, 前))
    mb = re.search('\\b(?:[Nn]ow|[Tt]hen|[Aa]fter that|[Ii]n the end|still)\\b[^.?!]*?\\b(?:has|had|have)\\s+(\\d+(?:\\.\\d+)?)\\s+(?:[a-z-]+\\s+)?' + 物 + '|\\b(?:has|had|have)\\s+(\\d+(?:\\.\\d+)?)\\s+(?:[a-z-]+\\s+)?' + 物 + '[a-z]*\\s+(?:now|left|remaining)\\b', 後.split('?')[0] if '?' in 後 else 後)
    if not ma or not mb:
        return None
    A = Fraction(ma[-1].group(1))
    B = Fraction(mb.group(1) or mb.group(2))
    if B - A == n:
        return '得'
    if A - B == n:
        return '失'
    return None

def 生字正規(q: str):
    句們 = 題文正規.切句(q)
    編 = {}
    換表 = {}
    for s in 句們:
        if s.endswith('?') or not any((not _已知(w) for w in re.findall("(?<![A-Za-z'])[a-z]{3,}(?![A-Za-z'])", s))):
            continue
        try:
            骨 = 骨架(s, 編)
        except Exception:
            continue
        if not 骨 or 骨['動已知'] or 骨['動原'] in 換表:
            continue
        問句 = (re.findall('[^.!?]*\\?', q) or [''])[-1]
        問同動 = bool(re.search('(?i)\\b' + re.escape(骨['動原']) + '[a-z]{0,3}\\b', 問句)) and bool(re.search('(?i)\\bhow (?:many|much)\\b', 問句))
        if 問同動:
            組 = _代表['不改']
            依 = '動詞加總（問句問同一個動詞做了多少，不需方向；）'
        elif not 骨['數們']:
            continue
        elif not 需方向(骨):
            組 = _代表['不改']
            依 = '率骨架不需方向'
        elif (向 := _前後狀態向(q, s, 骨)):
            if 骨.get('反推') and 骨['反推向'] != 向:
                continue
            組 = _代表[向]
            依 = '【推測】前後狀態推出方向' + (f"（綁定 {骨['反推']} 一致）" if 骨.get('反推') else '')
        else:
            continue
        換表[骨['動原']] = (組, 依, 骨['動號'])
    if not 換表:
        return (q, [])
    說 = []

    def 換(m):
        w = m.group(0)
        for 原, (組, 依, 號) in 換表.items():
            if w.lower() == 原 or (w.lower().startswith(原) and len(w) - len(原) <= 3):
                新 = _同形(w, 組)
                說.append(f'{w}→{新}（{號}：{依}）')
                return 新
        return w
    q2 = re.sub("(?<![A-Za-z'])[a-z]{3,}(?![A-Za-z'])", 換, q)
    return (q2, 說)
