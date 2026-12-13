# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import pickle
import re
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from pathlib import Path
import pint
from nltk.corpus import wordnet as wn
getcontext().prec = 40
HERE = Path(__file__).resolve().parent
INFO = HERE.parent / '資訊句'
WHO = 'Claude子代理（外部詞表吸收）'
TODAY = '2026-11-27'
PINT_SRC = f'Pint {pint.__version__}（BSD-3）'
WN_SRC = 'WordNet 3.0（Princeton WordNet 授權，經 nltk 3.10.4）'
DIMS = {'長度': ['millimeter', 'centimeter', 'decimeter', 'meter', 'kilometer', 'inch', 'foot', 'yard', 'mile', 'nautical_mile', 'furlong', 'rod', 'chain', 'fathom', 'hand', 'league'], '重量': ['milligram', 'gram', 'kilogram', 'metric_ton', 'ounce', 'pound', 'stone', 'ton', 'long_ton', 'hundredweight', 'carat', 'grain'], '容量': ['milliliter', 'centiliter', 'deciliter', 'liter', 'cubic_centimeter', 'cubic_meter', 'teaspoon', 'tablespoon', 'fluid_ounce', 'cup', 'pint', 'quart', 'gallon', 'gill', 'imperial_gallon', 'imperial_pint', 'cubic_inch', 'cubic_foot', 'cubic_yard', 'bushel', 'peck', 'dry_quart', 'dry_pint', 'barrel', 'oil_barrel'], '時間': ['millisecond', 'second', 'minute', 'hour', 'day', 'week', 'fortnight', 'month', 'year', 'century', 'millennium'], '面積': ['square_inch', 'square_foot', 'square_yard', 'square_mile', 'acre', 'square_centimeter', 'square_meter', 'square_kilometer', 'hectare', 'are']}
TARGETS = {'millimeter', 'centimeter', 'meter', 'kilometer', 'inch', 'foot', 'yard', 'mile', 'milligram', 'gram', 'kilogram', 'ounce', 'pound', 'milliliter', 'liter', 'teaspoon', 'tablespoon', 'fluid_ounce', 'cup', 'pint', 'quart', 'gallon', 'cubic_inch', 'cubic_foot', 'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'square_inch', 'square_foot', 'square_yard', 'square_meter', 'square_centimeter', 'acre', 'hectare'}
PLURAL = {'foot': 'feet', 'inch': 'inches', 'century': 'centuries', 'millennium': 'millennia', 'square_foot': 'square_feet', 'square_inch': 'square_inches', 'cubic_foot': 'cubic_feet', 'cubic_inch': 'cubic_inches'}
PREFER = {'ton': '短噸（美制）', 'metric_ton': '公噸', 'long_ton': '長噸（英制）', 'barrel': '美制液量桶（Pint 定義）', 'oil_barrel': '石油桶', 'imperial_gallon': '英制', 'imperial_pint': '英制', 'dry_quart': '美制乾量', 'dry_pint': '美制乾量', 'year': '儒略年 365.25 天（Pint 定義）', 'month': '平均月＝year/12（Pint 定義）'}
ureg = pint.UnitRegistry(non_int_type=Decimal)

def pv(u, t):
    return Decimal(ureg.Quantity(Decimal(1), u).to(t).magnitude)

def finite(v: Decimal, places=10):
    v = v.normalize()
    exp = v.as_tuple().exponent
    return exp >= -places

def fmt(v: Decimal):
    s = format(v.normalize(), 'f')
    return s.rstrip('0').rstrip('.') if '.' in s else s

def words_of(name):
    out = []

    def add(w):
        w = w.replace('_', ' ').strip()
        if w and w not in out:
            out.append(w)
    add(name)
    add(PLURAL.get(name, name + 's').replace('_', ' '))
    try:
        sym = ureg.get_symbol(name)
        if len(sym) >= 2 and sym not in BAD_SYM:
            add(sym)
    except Exception:
        pass
    for a in ureg._units[name].aliases:
        if not a.startswith(('US_', 'UK_')) and a not in BAD_SYM:
            add(a)
    return out
BAD_SYM = {'a', 't', 'd', 'h', 'l', 'm', 'g', 's', 'in', 'cp', 'dpi', 'pt', 'pk', 'gi', 'dl', 'cl', 'dm', 'rd', 'fur', 'ct', 'gr', 'ton'}
JULIAN = ({'month', 'year', 'century', 'millennium'}, {'day', 'hour', 'minute', 'second', 'week'})

def pint_name(w, dim=None):
    w = str(w).strip().lower().replace('²', ' squared').replace('³', ' cubed')
    fixes = {'ounce': 'ounce', 'ounces': 'ounce', 'feet': 'foot', 'inches': 'inch', 'sq ft': 'square_foot', 'sq yd': 'square_yard', 'sq mi': 'square_mile', 'cu ft': 'cubic_foot', 'km squared': 'square_kilometer', 'm squared': 'square_meter', 'm cubed': 'cubic_meter', 'metric ton': 'metric_ton', 'light-year': 'light_year', 'light year': 'light_year', 'half hour': None}
    if w in fixes:
        w = fixes[w]
        if w is None:
            return None
    w = w.replace(' ', '_').replace('-', '_')
    try:
        n = ureg.get_name(w)
    except Exception:
        try:
            n = ureg.get_name(w.rstrip('s'))
        except Exception:
            return None
    if dim == '[length] ** 3' and n == 'ounce':
        n = 'fluid_ounce'
    return n

def dim_of(n):
    return str(ureg.Quantity(1, n).dimensionality)

def kb_pairs(kb):
    pairs = {}
    for e in kb:
        c = e.get('換算') or {}
        val, unit = (str(c.get('值', '')), str(c.get('單位', '')))
        if not val:
            continue
        if '=' in val:
            for chunk in val.split(','):
                toks = re.findall('([A-Za-z][A-Za-z ]*?)\\s*=\\s*([\\d.]+)\\s*([A-Za-z][A-Za-z ]*?)(?==|$)', chunk.strip())
                m = re.match('\\s*([A-Za-z][A-Za-z ]*?)\\s*=(.*)', chunk)
                if not m:
                    continue
                left = m.group(1)
                for num_, right in re.findall('([\\d.]+)\\s*([A-Za-z][A-Za-z ]*)', m.group(2)):
                    u, t = (pint_name(left), pint_name(right.strip()))
                    if u and t:
                        pairs.setdefault((u, t), (Decimal(num_), e['id'], e.get('語境')))
            continue
        try:
            v = Decimal(val)
        except Exception:
            continue
        for w in e.get('詞', []):
            u = pint_name(w)
            if not u:
                continue
            try:
                d = dim_of(u)
            except Exception:
                continue
            t = pint_name(unit, d)
            if t:
                pairs.setdefault((u, t), (v, e['id'], e.get('語境')))
                break
    return pairs

def core_table_groups():
    p = HERE.parent.parent / '轉換庫' / '轉換表.json'
    d = json.loads(p.read_text(encoding='utf-8'))
    zh2grp = {zh: g for g, m in d['單位'].items() for zh in m}
    out = {}
    for en, zh in d['單位英文'].items():
        n = pint_name(en)
        if n and zh in zh2grp:
            out[n] = zh2grp[zh]
    return out

def build_pint(kb):
    have = kb_pairs(kb)
    core = core_table_groups()
    cands, excluded = ([], [])
    for dim, units in DIMS.items():
        for u in units:
            for t in units:
                if u == t or t not in TARGETS:
                    continue
                try:
                    v = pv(u, t)
                except Exception:
                    continue
                if v <= 1 or v > Decimal(10) ** 7 or (not finite(v)):
                    continue
                if (u, t) in have:
                    continue
                if u in JULIAN[0] and t in JULIAN[1]:
                    excluded.append({'詞': u, '單位': t, 'Pint 值': fmt(v), '原因': 'Pint 儒略年（365.25 天）'})
                    continue
                cands.append((dim, u, t, v))
    by_u = defaultdict(list)
    for c in cands:
        by_u[c[1]].append(c)
    out, n = ([], 0)
    for u, lst in by_u.items():
        lst.sort(key=lambda c: (core.get(c[1]) is None or core.get(c[1]) != core.get(c[2]), c[3] != c[3].to_integral_value(), c[3]))
        for dim, u_, t, v in lst[:4]:
            n += 1
            in_core = core.get(u_) is not None and core.get(u_) == core.get(t)
            note = PREFER.get(u_)
            out.append({'id': f'P{n}', '詞': words_of(u_), '語境': f"{dim}（Pint{('：' + note if note else '')}）｜未驗證", '換算': {'值': fmt(v), '單位': t.replace('_', ' ')}, '線索': [], '反線索': [], '來源': PINT_SRC, '已在單位表': in_core, '多義': u_ in ('ton', 'pint', 'barrel', 'hand', 'chain', 'rod', 'grain', 'league', 'are', 'cup', 'quart', 'gallon', 'ounce', 'year', 'month'), '狀態': '未驗證', '建立': f'{WHO} {TODAY}（#345）', 'pint 名': [u_, t]})
    conflicts = []
    for (u, t), (v, eid, ctx) in sorted(have.items(), key=lambda x: x[1][1]):
        try:
            pvv = pv(u, t)
        except Exception:
            continue
        if abs(pvv - v) > abs(v) * Decimal('1e-9'):
            conflicts.append({'換算.json id': eid, '語境': ctx, '詞': u, '單位': t, '換算.json 值': fmt(v), 'Pint 值': fmt(pvv.quantize(Decimal('1e-9')) if not finite(pvv) else pvv), '說明': ''})
    return (out, conflicts, have, excluded)
SURVEY = 'Pint 0.25 用『美國測量英尺』（survey foot＝1200/3937 m）定義此單位；2023 起 NIST 已廢，換算.json 用國際英尺的值對（GSM8K 也是）'
CONFLICT_NOTE = {('furlong', 'yard'): SURVEY, ('rod', 'foot'): SURVEY, ('chain', 'foot'): SURVEY, ('fathom', 'foot'): SURVEY, ('league', 'mile'): SURVEY, ('acre', 'square_foot'): SURVEY, ('acre', 'hectare'): SURVEY, ('square_mile', 'acre'): SURVEY + '（acre 端）', ('peck', 'quart'): '對照時 quart 被當成液量 quart；乾量 dry quart 換算 Pint＝8，跟 換算.json 一致（非真衝突）', ('parsec', 'light_year'): '換算.json 只留 6 位有效數字（近似），Pint 3.2615637…；非實質衝突', ('year', 'day'): 'Pint year＝儒略年 365.25 天；GSM8K 慣例 365（換算.json 對）', ('year', 'week'): 'Pint 用 365.25/7；GSM8K 慣例 52 週', ('year', 'hour'): '同上（365.25×24）', ('month', 'day'): 'Pint month＝year/12＝30.4375 天；GSM8K 慣例 30（換算.json 已標近似）', ('month', 'week'): 'Pint 4.348…；GSM8K 慣例 4（換算.json 已標近似）', ('barrel', 'gallon'): 'Pint barrel＝美制液量桶 31.5 gal；換算.json 是石油桶 42 gal（Pint 叫 oil_barrel，值相同）'}
CATS = [('錢', ['money.n.01', 'money.n.02', 'money.n.03', 'currency.n.01', 'monetary_unit.n.01', 'coin.n.01', 'fund.n.01']), ('人', ['person.n.01', 'people.n.01', 'social_group.n.01']), ('動物', ['animal.n.01']), ('食物', ['food.n.01', 'food.n.02', 'beverage.n.01', 'nutriment.n.01', 'dish.n.02', 'edible_fruit.n.01', 'vegetable.n.01']), ('植物', ['plant.n.02', 'plant_part.n.01']), ('時間', ['time_period.n.01', 'time_unit.n.01', 'calendar_month.n.01', 'time.n.05', 'day.n.04', 'season.n.02', 'holiday.n.01', 'meal.n.01']), ('地點', ['location.n.01', 'geographic_area.n.01', 'region.n.03']), ('物質', ['substance.n.01', 'material.n.01', 'matter.n.03', 'fluid.n.01', 'body_waste.n.01']), ('可數人造物', ['artifact.n.01', 'structure.n.01']), ('抽象', ['abstraction.n.06', 'psychological_feature.n.01', 'event.n.01', 'act.n.02'])]
MEASURE = {'unit_of_measurement.n.01', 'measure.n.02'}
STOP = set('a an the and or but if then than so of to in on at by for from with as is are was were be been being\nhave has had do does did will would can could shall should may might must not no yes this that these those it its\nhe she they them his her their him we us our you your i me my mine what which who whom whose how many much\neach every all some any both either neither more most less least few several other another such own same\nthere here when where why also only just very too again once twice up down out off over under into onto about\nafter before during between through per while until each total altogether left rest remaining'.split())

def cat_of(syn):
    closure = {s.name() for p in syn.hypernym_paths() for s in p}
    sub = '度量單位' if closure & MEASURE else None
    for c, anchors in CATS:
        if closure & set(anchors):
            if c == '抽象' and sub:
                return (c, sub)
            return (c, None if c not in ('時間', '錢') or not sub else sub)
    return ('其他實體', None)

def chain(syn, k=4):
    out, s = ([], syn)
    for _ in range(k):
        ups = s.hypernyms() or s.instance_hypernyms()
        if not ups:
            break
        s = ups[0]
        out.append(s.name())
    return out
_LOOK = {}

def lookup(w):
    if w in _LOOK:
        return _LOOK[w]
    key = w.strip().lower().replace('-', ' ')
    key = re.sub('^(the|a|an|his|her|their|its|my|our|your)\\s+', '', key)
    via = '全詞'
    syns = []
    lem = None
    for cand in (key.replace(' ', '_'),):
        lem = wn.morphy(cand, wn.NOUN)
        if lem:
            syns = wn.synsets(lem, wn.NOUN)
    if not syns and ' ' in key:
        hw = key.split()[-1]
        lem = wn.morphy(hw, wn.NOUN)
        if lem:
            syns = wn.synsets(lem, wn.NOUN)
            via = '中心詞'
    if not syns:
        _LOOK[w] = {'lemma': None, '類別': '未知', '查法': '查不到'}
        return _LOOK[w]
    s0 = syns[0]
    c, sub = cat_of(s0)
    others = []
    for s in syns[1:6]:
        c2, _ = cat_of(s)
        if c2 != c and c2 not in others:
            others.append(c2)
    r = {'lemma': lem, '類別': c, '查法': via, '義': s0.name(), 'is_a': chain(s0)}
    if sub:
        r['子類'] = sub
    if others:
        r['多義'] = True
        r['其他義類別'] = others
    r['義數'] = len(syns)
    _LOOK[w] = r
    return r
UNIT_SLOTS = {'擁有': (1,), '變化': (1,), '移轉': (2,), '數量': (1,), '速率': (1, 3), '時段': (3,), '單價': (2,), '購買': (1,), '換算': (1, 2), '每組': (1,), '輸出格式': (0,), '目標': (1,), '進度': (1,), '分配': (1,), '賣出': (1,), '均分': (2,)}
NONEISH = {'', '—', '-', '？', '?', 'none', 'null'}

def walk_params(p, out_all, out_item):
    if isinstance(p, list):
        for x in p:
            walk_params(x, out_all, out_item)
        return
    if not isinstance(p, dict):
        return
    c, a = (p.get('概念'), p.get('參數', []))
    slots = UNIT_SLOTS.get(c, ())
    for i, x in enumerate(a):
        if isinstance(x, str):
            s = x.strip().lower()
            if s in NONEISH or re.fullmatch('[\\d./%$,+\\-*×÷() ]+', s) or s.startswith('?') or (len(s) < 2):
                continue
            if not re.fullmatch("[a-z][a-z '\\-]*", s):
                continue
            out_all[s] += 1
            if i in slots:
                out_item[s] += 1
        elif isinstance(x, (dict, list)):
            walk_params(x, out_all, out_item)

def noun_tokens(text):
    out = []
    for m in re.finditer('[A-Za-z]+(?:-[A-Za-z]+)?', text):
        t = m.group(0)
        lw = t.lower()
        if lw in STOP or len(lw) < 3:
            continue
        lem = wn.morphy(lw, wn.NOUN)
        if not lem:
            continue
        ncount = sum((l.count() for s in wn.synsets(lem, wn.NOUN) for l in s.lemmas() if l.name().lower() == lem))
        other = 0
        for pos in (wn.VERB, wn.ADJ, wn.ADV):
            b = wn.morphy(lw, pos)
            if b:
                other = max(other, sum((l.count() for s in wn.synsets(b, pos) for l in s.lemmas() if l.name().lower() == b)))
        if other > ncount:
            continue
        out.append((lem, t[0].isupper() and m.start() > 0 and (text[m.start() - 2:m.start()].strip() not in ('.', '?', '!'))))
    return out

def build_wordnet(PR):
    p_all, p_item = (Counter(), Counter())
    q_of = defaultdict(set)
    proper = Counter()
    for pid, P in PR.items():
        local_all, local_item = (Counter(), Counter())
        for src in P.get('源', {}).values():
            for v in ('A', 'B'):
                r = src.get(v) if isinstance(src, dict) else None
                if r and r.get('objs'):
                    walk_params(r['objs'], local_all, local_item)
        for w in local_all:
            p_all[w] += 1
            q_of[w].add(pid)
        for w in local_item:
            p_item[w] += 1
        for lem, cap in noun_tokens(P.get('q', '')):
            q_of[lem].add(pid)
            if cap:
                proper[lem] += 1
    qtext = {pid: P.get('q', '') for pid, P in PR.items()}

    def is_proper(w, qs):
        if ' ' in w or lookup(w)['類別'] != '未知':
            return False
        cap = low = 0
        for pid in list(qs)[:20]:
            for m in re.finditer('\\b' + re.escape(w) + '\\b', qtext[pid], re.I):
                if m.group(0)[0].isupper():
                    cap += 1
                else:
                    low += 1
        return cap > 0 and low == 0
    entries = {}
    for w, qs in q_of.items():
        if len(w.split()) > 4:
            continue
        r = dict(lookup(w))
        if r['查法'] == '中心詞':
            for k in ('is_a', '義數', '其他義類別'):
                r.pop(k, None)
            r['中心詞'] = w.replace('-', ' ').split()[-1]
        r['題數'] = len(qs)
        r['出處'] = [x for x, ok in (('讀題參數', w in p_all), ('物件槽', w in p_item), ('原文', w not in p_all or True)) if ok]
        if w not in p_all:
            r['出處'] = ['原文']
        elif w not in p_item:
            r['出處'] = ['讀題參數']
        else:
            r['出處'] = ['讀題參數', '物件槽']
        r['來源'] = WN_SRC if r['類別'] != '未知' else '—'
        if is_proper(w, qs):
            r['子類'] = '專名（原文只大寫出現）'
        entries[w] = r
    return (entries, p_all, p_item, proper)

def gaps_cover(pint_cands, kb):
    gaps = json.loads((INFO / '缺一塊全掃_缺口_20261126.json').read_text(encoding='utf-8'))
    cand_words = {}
    for c in pint_cands:
        for w in c['詞']:
            cand_words.setdefault(w.lower(), []).append(c['id'])
    rows = []
    for pid, g in gaps['題'].items():
        sig = g['簽名']
        if not sig.startswith('缺知識:'):
            continue
        what = sig.split(':', 1)[1]
        kind = '語境' if what.endswith('語境') else '換算對' if '→' in what else '量詞組' if '量詞組' in what else '查不到'
        x = what.replace(' 語境', '').split('→')[0].strip()
        y = what.split('→')[1].strip() if '→' in what else None
        hit = cand_words.get(x.lower()) or cand_words.get(x.lower() + 's')
        pn = pint_name(x)
        ok = False
        why = ''
        if kind == '查不到':
            ok = bool(hit)
            why = 'Pint 候選有此詞' if ok else 'Pint 有此單位但不在五個量綱（' + dim_of(pn) + '）' if pn else 'Pint 沒有此詞'
        elif kind == '換算對':
            tn = pint_name(y) if y else None
            ok = bool(hit) and any((pint_name(c['換算']['單位']) == tn for c in pint_cands if c['id'] in (hit or [])))
            why = 'Pint 候選有 X→Y' if ok else 'Pint 沒有硬幣（quarter 是錢，不是單位）'
        elif kind == '量詞組':
            why = 'Pint 沒有 dozen／pair（無因次量詞不收）'
        else:
            why = 'Pint 有此詞，但缺的是『語境線索』，候選沒有線索式，補不了' if hit or pn else 'Pint 沒有此詞'
        rows.append({'題': pid, '簽名': sig, '種類': kind, '詞': x, '可補': ok, '說明': why, '原文': g['原文'][:160]})
    return rows

def main():
    kb = json.loads((HERE / '換算.json').read_text(encoding='utf-8'))['換算']
    cands, conflicts, have, excluded = build_pint(kb)
    for c in conflicts:
        c['說明'] = CONFLICT_NOTE.get((c['詞'], c['單位']), '')
    (HERE / '換算_Pint候選.json').write_text(json.dumps({'_meta': {'說明': 'Pint 單位定義抽出的 GSM8K 常見量綱換算候選（長度、重量、容量、時間、面積）。只收「1 大單位＝整數或有限小數（≤10 位）個常見單位」、而且 換算.json 沒有同一對（詞→單位）的。沒有線索式，程式腦 _kb() 不會自動用；先對照（見 外部詞表_對照_20261127.json）再由主線決定併入。', '依據': '、02:3x 同意安裝；11-26 23:5x 吸收三層（知識庫＝資料層）', '授權': 'Pint BSD-3-Clause（https://github.com/hgrecco/pint），數值取自 Pint 內建 default_en.txt；用 Decimal 精確換算', '建立': f'{WHO} {TODAY}（#345）', '欄位': '同 換算.json（詞、語境、換算、線索、反線索、來源、已在單位表、多義、狀態、建立）＋「pint 名」', '已在單位表': 'true＝這一對兩邊都在 ../../轉換庫/轉換表.json 同一組，核心本來就會換；只當備查', '筆數': len(cands)}, '換算': cands}, ensure_ascii=False, indent=1), encoding='utf-8')
    PR = pickle.load(open(INFO / '缺一塊全掃_掃.pkl', 'rb'))
    entries, p_all, p_item, proper = build_wordnet(PR)
    cats = Counter((e['類別'] for e in entries.values()))
    meta = {'格式': '一詞一行（檔案大，方便 diff）；釋義不收，要看用 wn.synset(義).definition()', '說明': 'GSM8K train W70 開發題（6297 題，缺一塊全掃_掃.pkl 的已存讀題）出現過的名詞 → 類別＋is_a 鏈（第一義往上 4 層）。名詞來源：讀題資訊句的字串參數（讀題參數；物件槽＝程式腦 UNIT_SLOTS 那幾格）＋題目原文用 WordNet 判斷名詞主義的詞。複數用 wordnet.morphy 還原。多義取 WordNet 第一義（詞頻最高）並標「多義」＋其他義類別；全詞查不到用中心詞（查法＝中心詞）；都查不到＝未知。', '類別': '錢、人、動物、食物、植物、時間、地點、物質（不可數）、可數人造物、抽象；另：其他實體＝physical_entity 下不屬上列（身體部位、自然物…）；子類＝度量單位（unit_of_measurement 之下）', '授權': 'WordNet 3.0 © Princeton University，WordNet License（可自由使用、需保留版權聲明）', '依據': '／02:3x；11-26 23:5x 吸收三層', '建立': f'{WHO} {TODAY}（#345）', '詞數': len(entries), '類別統計': dict(cats.most_common())}
    lines = ['{"_meta": ' + json.dumps(meta, ensure_ascii=False, indent=1) + ',', '"詞": {']
    items = sorted(entries.items())
    for i, (w, r) in enumerate(items):
        lines.append(json.dumps(w, ensure_ascii=False) + ': ' + json.dumps(r, ensure_ascii=False) + (',' if i < len(items) - 1 else ''))
    lines.append('}}')
    (HERE / '名詞類別_WordNet.json').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    gap_rows = gaps_cover(cands, kb)
    pet = {w: lookup(w) for w in ('pet', 'pet bed', 'pets', 'dog', 'cat', 'dog bed', 'fish tank', 'chicken', 'kid')}
    t4028 = PR.get('train-4028', {}).get('q', '')
    petsyn = wn.synset('pet.n.01')
    member_test = {}
    for it in ('pet bed', 'dog', 'cat', 'hamster', 'dog bed', 'fish tank', 'goldfish'):
        info = lookup(it)
        ss = wn.synsets(info['lemma'], wn.NOUN)[:1] if info.get('lemma') else []
        under = bool(ss) and info['查法'] == '全詞' and (petsyn in {s for p in ss[0].hypernym_paths() for s in p})
        member_test[it] = {'WordNet 在 pet.n.01 下': under, '類別': info['類別'], '查法': info['查法'], '類別同 pet（動物）': info['類別'] == lookup('pet')['類別'] and info['查法'] == '全詞'}
    IS_A_words = ['patient', 'student', 'child', 'kid', 'adult', 'worker', 'employee', 'guest', 'customer', 'man', 'woman', 'boy', 'girl', 'teacher', 'member', 'visitor', 'passenger', 'player', 'people', 'resident', 'client', 'participant', 'attendee']
    COLL = ['animal', 'bird', 'pet', 'kid', 'child', 'fruit', 'vegetable', 'student', 'vehicle', 'firework', 'flower', 'toy', 'fish', 'creature', 'insect', 'plant', 'tree', 'dessert', 'snack', 'drink']
    person = wn.synset('person.n.01')
    isa_rows = []
    for w in IS_A_words:
        syns = wn.synsets(wn.morphy(w, wn.NOUN) or w, wn.NOUN)
        first = bool(syns) and person in {s for p in syns[0].hypernym_paths() for s in p}
        anyp = any((person in {s for p in s_.hypernym_paths() for s in p} for s_ in syns))
        grp = w == 'people' and syns and (cat_of(syns[0])[0] == '人')
        isa_rows.append({'詞': w, '程式腦': 'person', 'WordNet 第一義': syns[0].name() if syns else None, '第一義是 person': bool(first or grp), '任一義是 person': bool(anyp or grp)})
    item_nouns = [w for w in p_item if lookup(w).get('lemma')]
    coll_rows = []
    for c in COLL:
        syns = wn.synsets(c, wn.NOUN)
        if not syns:
            coll_rows.append({'集合詞': c, 'WordNet': None, '一致': False})
            continue
        s0 = syns[0]
        best = s0
        members = []
        for w in item_nouns:
            info = lookup(w)
            if info['查法'] != '全詞' or w == c:
                continue
            ss = wn.synsets(info['lemma'], wn.NOUN)[:1]
            if ss and best in {s for p in ss[0].hypernym_paths() for s in p}:
                members.append(w)
        coll_rows.append({'集合詞': c, '第一義': s0.name(), '取用義': best.name(), '類別': cat_of(best)[0], '下位詞總數': len(list(best.closure(lambda x: x.hyponyms()))), '開發題物件槽名詞落在下面': len(members), '例': sorted(members, key=lambda x: -p_item[x])[:10], '一致': len(members) > 0})

    def cov(ws, weight=None):
        ws = list(ws)
        tot = sum((weight[w] if weight else 1 for w in ws))
        k = sum((weight[w] if weight else 1 for w in ws if entries.get(w, lookup(w))['類別'] != '未知'))
        return {'詞數': len(ws), '有類別': k if not weight else None, '覆蓋率': round(k / tot, 4) if tot else None}
    nonproper = [w for w in entries if not str(entries[w].get('子類', '')).startswith('專名')]
    item_nousd = Counter({w: n for w, n in p_item.items() if not re.search('\\b(usd|eur)\\b', w)})
    coverage = {'全部名詞（型）': cov(entries), '全部名詞（去專名）': cov(nonproper), '專名數': len(entries) - len(nonproper), '讀題參數（型）': cov(p_all), '物件槽（型）': cov(p_item), '物件槽（按題數加權）': cov(p_item, p_item), '物件槽（按題數加權，去 usd／eur 貨幣碼）': cov(item_nousd, item_nousd), '查法': dict(Counter((e['查法'] for e in entries.values()))), '多義': sum((1 for e in entries.values() if e.get('多義')))}
    unknown_top = sorted((w for w in p_item if lookup(w)['類別'] == '未知'), key=lambda x: -p_item[x])[:40]
    report = {'_meta': {'建立': f'{WHO} {TODAY}（#345）', '說明': '外部詞表吸收 v1 步驟 3 對照驗收；不改 程式腦.py、不改 換算.json'}, 'Pint': {'候選筆數': len(cands), '換算.json 可對到 pint 的對數': len(have), '衝突': conflicts, '排除（儒略年）': excluded, '缺知識題': len(gap_rows), '可補題數': sum((r['可補'] for r in gap_rows)), '缺知識種類': dict(Counter((r['種類'] for r in gap_rows))), '缺知識明細': gap_rows}, 'pet_vs_petbed': {'train-4028 原文': t4028, '查表': pet, 'member(U=pet) 試算': member_test}, 'IS_A': {'一致（第一義）': sum((r['第一義是 person'] for r in isa_rows)), '一致（任一義）': sum((r['任一義是 person'] for r in isa_rows)), '共': len(isa_rows), '明細': isa_rows}, 'B12_COLLECTIVE': {'一致': sum((r['一致'] for r in coll_rows)), '共': len(coll_rows), '明細': coll_rows}, '覆蓋率': coverage, '物件槽未知前 40': [(w, p_item[w]) for w in unknown_top]}
    (HERE / '外部詞表_對照_20261127.json').write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('Pint 候選', len(cands), '衝突', len(conflicts), '缺知識', len(gap_rows), '可補', report['Pint']['可補題數'])
    print('名詞', len(entries), '類別', dict(cats.most_common()))
    print('覆蓋', json.dumps(coverage, ensure_ascii=False))
    print('IS_A', report['IS_A']['一致（第一義）'], report['IS_A']['一致（任一義）'], '/', len(isa_rows), 'COLL', report['B12_COLLECTIVE']['一致'], '/', len(coll_rows))
    for w, r in pet.items():
        print(w, r.get('類別'), r.get('查法'), r.get('義'), r.get('is_a'), r.get('其他義類別'))
    for c in conflicts:
        print('衝突', c)
if __name__ == '__main__':
    main()
