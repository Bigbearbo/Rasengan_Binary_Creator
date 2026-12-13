# -*- coding: utf-8 -*-
import itertools
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 分層 import 量綱鏈 as L
from 分層 import 中間量展開 as MX
from 分層 import 名稱對齊
from 分層 import 詞形
from 分層.底層 import 世界
from 說式 import 數 as _說數
螺旋宣告 = [{'名': '容器多鏈', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率', '式加', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-786'], '前綴': '量綱·容器取整', '開關': '--不要A3容器多鏈', '算': ['量綱鏈.候選（每條到 D 的鏈）', '份量算.積', '份量算.除', '底層.世界.取整', {'式': '取整((Σ_j 鏈_j) ÷ 每容器)'}], '守': ['單一條鏈到不了容器才試', '相加的只准 have（不帶時點）／rate／capacity，名值（動詞量）不算', '每條鏈有自己的事實', '有數事實全用', '所有合法選法值一樣；換互質大數後選法一樣'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十六任；開發卡順帶 895、2267、3494；容器取整 的子開關'}, {'名': '容器多品項', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率', '單價', '式加', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-760'], '前綴': '量綱·容器取整', '開關': '--不要A3容器多品項', '算': ['容器取整（每個品項各一次，寬）', '份量算.積', {'式': 'Σ_i 個數_i（容器取整）× 單價_i'}], '守': ['問總花費、price ≥2 筆', '問句沒點名任一品項', '每個品項都要算得出', '有數事實至少被一個品項用到', '容器沒說至少／至多 → 進位（買要夠用）'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十六任；容器取整 的子開關；price(.10) 開頭沒 0 的小數補 0'}, {'名': '容器式子行', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率', '式加', '式減', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-1227', 'train-303'], '前綴': '量綱·容器取整', '開關': '--不要A3容器式子行', '算': ['中間量展開.展開', '量綱鏈.候選', {'式': '式子行先算成數；被引用的事實：不帶標＝可用可不用、帶標（total）＝吸收'}], '守': ['中間量展開 拒 → 不碰', '要合計的那群裡被引用過的那筆也要用到', '被引用過的容器個數（full box）不算卡上已有容器'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十四任；取整類主鏈拒 8 張 分群：式子行擋住；容器取整 的子開關'}, {'名': '容器選便宜', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '單價', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-303'], '前綴': '量綱·容器取整', '開關': '--不要A3容器選便宜', '算': ['容器取整（每種容器各一次）', {'式': 'min(⌈需要 ÷ 每容器_i⌉ × 單價_i)'}], '守': ['問句 how much＋cheapest／least expensive…', 'price ≥2 筆', '每一種容器都要算得出（別的容器自己的行拿掉）'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十四任；容器取整 的子開關'}, {'名': '容器名對', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-1199', 'train-1833'], '前綴': '量綱·容器取整', '開關': '--不要A3容器名對', '算': ['名稱對齊.子集可（shelf→bookshelf：WordNet 上位詞，剛好一個）', '單位＋容器名（gallon can→gallon）；ordinal 行不當量'], '守': ['只在問的容器卡上沒有時才對', '子集候選要剛好一個'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十四任；A3 第二十六任把 ①複合字尾 併回 名稱對齊.子集可（掃描 0 差）；②gallon can、ordinal 仍暫解'}, {'名': '容器扣除', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率', '式減', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-1199'], '前綴': '量綱·容器取整', '開關': '--不要A3容器扣除', '算': [{'式': '取整((有量 − 保留量) ÷ 每容器)'}], '守': ['reserve／set aside 同量綱的有量剛好一筆、不帶時點', '扣後 > 0'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十四任；暫解（單張）。A3 第二十七任：相減併回 守恆帳本（期初－流出＝末），這裡只剩讀 reserve＝扣除'}, {'名': '容器遍數', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-1833'], '前綴': '量綱·容器取整', '開關': '--不要A3容器遍數', '算': [{'式': '取整(需要量 × 遍數 ÷ 每容器)'}], '守': ['have(_, coat／layer, n) 而且 coat 卡上只出現這一次', '遍數只乘不除', '問的不是 coat 本身'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十四任；暫解（單張）'}, {'名': '容器合計', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率', '式加', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-299', 'train-1401'], '前綴': '量綱·容器取整', '開關': '--不要A3容器合計', '算': ['量綱鏈.候選(可合)', {'式': '取整(Σ同量綱需要量 × … ÷ 每容器量)'}], '守': ['同量綱 ≥2 筆要同主人，或問句有 all／total／their…', '有數事實照樣全用', 'capacity(容器, U, k)＝每容器 k 個 U', '群體描述數（have(P, 群, n)＋群 的動詞行說 a total of）不當需要量'], '入口': '容器取整 內（量_正版卡全部 鏈尾）', '註': 'A3 第二十三任；前瞻封存 a5fa143d；容器取整 的子開關'}, {'名': '容器取整', '檔': '分層\\容器取整.py', '階': 3, '吃': ['擁有', '速率', '單價', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-2250'], '前綴': '量綱·容器取整', '開關': '--不要A3容器取整', '算': ['量綱鏈.候選', '份量算.積', '份量算.除', '底層.世界.取整', {'式': '取整(Σ需要量鏈 ÷ 每容器量) [× 單價]'}], '守': ['問句 how many 〈容器〉 或 how much＋price(容器)', '有數事實（常識除外）全部進鏈', '鏈上有 每容器 那段（容器在分母）', '值唯一、換數選法不變', '非整數要看得出 至少／至多'], '入口': '量_正版卡全部 鏈尾（比例抽出合計 之後）', '註': 'A3 第二十二任；前瞻封存洞（commit 9cef0e2a 推）；範圍門檻類 LOGIC L18／L48～L51 的取整子集；小積木'}]
開 = '--不要A3容器取整' not in _sys.argv
合計開 = '--不要A3容器合計' not in _sys.argv
式子開 = '--不要A3容器式子行' not in _sys.argv
便宜開 = '--不要A3容器選便宜' not in _sys.argv
名對開 = '--不要A3容器名對' not in _sys.argv
尾開 = '--不要A1二十零頭併入' not in _sys.argv
扣除開 = '--不要A3容器扣除' not in _sys.argv
遍數開 = '--不要A3容器遍數' not in _sys.argv
多鏈開 = '--不要A3容器多鏈' not in _sys.argv
多品項開 = '--不要A3容器多品項' not in _sys.argv
_容器名 = {'can', 'jug', 'bucket', 'bottle', 'bag', 'box', 'container', 'carton', 'jar', 'pail', 'tub', 'sack', 'pack', 'case'}
_遍字 = {'coat', 'layer'}
_扣謂 = {'reserve', 'set aside', 'set_aside', 'keep aside'}

def _帳本扣(有, 留):
    from 分層 import 守恆帳本 as H
    r = H.答([f'have(扣帳, 量, {有}, start)', f'change(扣帳, 量, neg({留}), 保留)', 'ask(have(扣帳, 量, ?, end))'])
    return F(r['value']) if r.get('status') == 'ok' else None
_便宜 = re.compile('\\b(cheapest|least expensive|lowest (?:cost|price)|minimum cost|least (?:money|amount))\\b', re.I)
_合問 = re.compile('\\b(total|in all|altogether|combined|together|both|all|their|they|them)\\b', re.I)
_不合謂 = {'goal', 'threshold', 'target', 'need', 'price'}
_總字 = re.compile('\\b(a total of|in total|total|altogether|combined)\\b', re.I)

def _去描述數(事, 行):
    群主 = set()
    for t, 尾 in 行:
        if t.名 in ('have', 'rate', 'price', 'ask', 'capacity') or not len(t):
            continue
        m = re.search('"([^"]*)"', 尾)
        if m and _總字.search(m.group(1)):
            群主.add(_位(t[0]))
    if not 群主:
        return 事
    return [x for x in 事 if not (x[0].名 == 'have' and x[1] == 2 and (len(x[0]) >= 3) and (_位(x[0][1]) in 群主) and (_位(x[0][0]) != _位(x[0][1])))]
_問段 = re.compile('\\bhow (?:many|much)\\b.*$', re.I)
_至少 = re.compile('\\b(need|needs|needed|have to|has to|had to|must|should|enough|require|requires|required|at least|minimum|would have to)\\b', re.I)
_至多 = re.compile('\\b(?:can|could)\\s+(?:\\w+\\s+){0,2}?(?:make|fit|put|fill|hold|buy|afford|get|bake|plant|serve|feed|pack|sew|build|cut|store|carry)\\b|\\b(at most|maximum|the most)\\b', re.I)
_錢問 = re.compile('\\bhow much\\b.*\\b(cost|costs|spend|spent|pay|paid|money)\\b|\\bhow many dollars\\b', re.I)
_幾個 = re.compile('\\bhow many ((?:[a-z.\\-]+ ){0,3}?[a-z.\\-]+?)(?= (?:of|does|do|did|will|would|should|can|could|must|are|is|was|were|need|needs|has|have|had|to|for|in|he|she|they|it|i|we|you|are)\\b|[?,.]|$)', re.I)
_比較字 = re.compile('\\b(than|left|remain\\w*|average|percent|differ\\w*|fewer|less|twice|half|longer|older|younger|faster|slower|each day|per day)\\b', re.I)
_錢 = {'usd', 'dollar', '$', 'money', 'cash'}
_空 = {'-', '—', '', 'each', 'per', 'a', 'one'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '容器取整：開關關'}
    try:
        r = _答(lines) or {'status': '拒', 'reason': '容器取整：不適用'}
        r.pop('_說數', None)
        return r
    except (ZeroDivisionError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return {'status': '拒', 'reason': '容器取整：不適用'}

def _單(w):
    return ' '.join((詞形.單數(x) for x in w.split()))

def _位(s):
    s = str(s).strip().lower()
    s = re.split('\\s+of\\s+', s)[0]
    return _單(s)

def _讀(lines):
    行 = []
    for l in lines:
        raw = str(l).strip()
        if not raw:
            continue
        k = Z.T.J._body_end(raw)
        體 = raw[:k]
        if 多品項開:
            體 = re.sub('(?<![\\w.])\\.(\\d)', '0.\\1', 體)
        t = _說數.標行(EQ._切(體), 體)
        if isinstance(t, EQ.呼):
            行.append((t, raw[k:]))
    return 行

def _成(值式, **標):
    r = 份量.成(值式, **標)
    r['_說數'] = 值式[0]
    return r

def _有數(x):
    if isinstance(x, EQ.呼):
        return any((_有數(a) for a in x))
    if isinstance(x, list):
        return any((_有數(a) for a in x))
    return Z.是數(x)

def _名(t):
    return '/'.join((x for x in MX._鍵(t) if x))

def _減數名(lines):
    out = set()

    def 走(x, 減):
        if not isinstance(x, MX.呼):
            return
        if MX._是引用(x):
            if 減:
                out.add('/'.join((y for y in MX._鍵(x) if y)))
            return
        for i, a in enumerate(x):
            走(a, 減 or (x.名 == 'sub' and i >= 1))
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = MX._切(raw[:k])
        except Exception:
            continue
        if isinstance(t, MX.呼) and t.名 not in ('ask', '參考算法') and (len(t) >= 3) and isinstance(t[2], MX.呼):
            走(t[2], False)
    return out

def _答(lines):
    消耗 = set()
    減數 = set()
    if 式子開 and MX.有中間量(lines):
        if 尾開:
            減數 = _減數名(lines)
        try:
            lines, 紀錄 = MX.展開(lines)
        except MX.拒:
            return None
        消耗 = {u for r in 紀錄 for u in r['用到']}
    行 = _讀(lines)
    asks = [(t, 尾) for t, 尾 in 行 if t.名 == 'ask']
    if len(asks) != 1:
        return None
    m = re.search('"([^"]*)"', asks[0][1])
    if not m:
        return None
    句 = m.group(1)
    段m = _問段.search(句)
    if not 段m:
        return None
    段 = 段m.group(0)
    if _比較字.search(段):
        return None
    事 = []
    for t, 尾 in 行:
        if t.名 in ('ask', '參考算法') or (名對開 and t.名 == 'ordinal'):
            continue
        if t.名 in ('equation', 'count') or any((isinstance(a, list) for a in t)):
            return None
        if any((str(a).strip() in EQ._未知字 for a in t)):
            return None
        fp = EQ._事實位(t)
        if fp is None:
            if _有數(t):
                return None
            continue
        x = (t, fp, _說數.數值(t[fp]), '常識' in 尾 or '出處（無）' in 尾)
        if 消耗 and _名(t) in 消耗:
            if t.名 == 'have' and len(t) > 3 and (_位(t[3]) not in _空):
                if 尾開 and _名(t) in 減數:
                    x = (t, fp, x[2], '消尾')
                else:
                    continue
            else:
                x = (t, fp, x[2], '消')
        事.append(x)
    if not 事:
        return None
    if 便宜開 and _錢問.search(段) and _便宜.search(句):
        價們 = [x for x in 事 if x[0].名 == 'price']
        if len(價們) >= 2:
            結果 = []
            for p in 價們:
                他 = {_位(q[0][0]) for q in 價們 if q is not p}
                子 = [x for x in 事 if _位(x[0][0]) not in 他]
                r = _一(子, 行, 句, 段)
                if not r or r.get('status') != 'ok':
                    return None
                結果.append((F(r['value']), r))
            v, r = min(結果, key=lambda z: z[0])
            式 = 'min(' + ', '.join((z[1]['式'] for z in 結果)) + ')'
            v = r.get('_說數', v)
            return _成((v, 式), 容器取整='最便宜：' + '；'.join((z[1]['容器取整'] for z in 結果)))
    if 多品項開 and _錢問.search(段):
        價們 = [x for x in 事 if x[0].名 == 'price']
        if len(價們) >= 2:
            return _多品項(事, 行, 句, 段, 價們)
    return _一(事, 行, 句, 段)

def _多品項(事, 行, 句, 段, 價們):
    字 = {詞形.單數(w) for w in re.findall('[a-z]+', 段.lower())}
    for p in 價們:
        if any((詞形.單數(w) in 字 for w in re.findall('[a-z]+', str(p[0][0]).lower()) if w not in ('of', 'a', 'the'))):
            return None
    結果, 用 = ([], set())
    for p in 價們:
        子 = [x for x in 事 if x[0].名 != 'price' or x is p]
        r = _一(子, 行, 句, 段, 寬=True)
        if not r or r.get('status') != 'ok' or '_用' not in r:
            return None
        用 |= r.pop('_用')
        結果.append(r)
    if not {id(x[0]) for x in 事 if not x[3]} <= 用 | {id(p[0]) for p in 價們}:
        return None
    v = sum((r.get('_說數', F(r['value'])) for r in 結果), F(0))
    式 = 'add(' + ', '.join((r['式'] for r in 結果)) + ')'
    return _成((v, 式), 容器取整='多品項：' + '；'.join((r['容器取整'] for r in 結果)))

def _Σ鏈(qs, 必, 容器, 目標, 問主=None, 可混=True):
    必名 = {q['名'] for q in qs if id(q) in 必}

    def 選(qs_):
        值 = {q['名']: q['值'] for q in qs_}
        容名 = {q['名'] for q in qs_ if (容器, -1) in q['量綱']}
        if not 容名:
            return []
        池 = [q for q in qs_ if q['名'] not in 容名 and q['謂'] in ('have', 'rate', 'capacity') and (q['時'] in _空) and (q['人'] != '名值')]
        出 = []
        for D in sorted({u for q in 池 for u, e in q['量綱'] if e == 1 and u != 容器}):
            鏈 = {}
            for r in L.候選(池, frozenset({(D, 1)}), 最多=4, 可合=False):
                鏈.setdefault(frozenset((n for n, _ in r[2])), set()).add((r[1], tuple(sorted(r[2]))))
            鏈 = {k: min(v) for k, v in 鏈.items() if len({x[0] for x in v}) == 1}
            if not 2 <= len(鏈) <= 12:
                continue
            for k in (2, 3):
                for S in itertools.combinations(sorted(鏈, key=sorted), k):
                    if any((not s - frozenset().union(*(t for t in S if t is not s)) for s in S)):
                        continue
                    用 = frozenset().union(*S)
                    主們 = {q['人'] for q in 池 if q['名'] in 用 and q['謂'] == 'have' and (q['人'] not in _空)}
                    if 問主 in 主們 and len(主們) > 1:
                        continue
                    率主們 = {q['量綱']: set() for q in 池 if q['名'] in 用 and q['謂'] == 'rate' and (q['人'] not in _空)}
                    for q in 池:
                        if q['名'] in 用 and q['謂'] == 'rate' and (q['人'] not in _空):
                            率主們[q['量綱']].add(q['人'])
                    if any((len(v) > 1 for v in 率主們.values())) and (not 可混):
                        continue
                    合 = {'量綱': frozenset({(D, 1)}), '值': sum((鏈[s][0] for s in S), F(0)), '主': ('Σ',), '句': None, '名': f'Σ{D}', 'i': -1, '人': 'Σ', '謂': 'Σ鏈', '時': '-', '消': False, '遍': False}
                    剩 = [q for q in qs_ if q['名'] not in 用] + [合]
                    for r in L.候選(剩, 目標, 最多=4, 可合=False):
                        名們 = {n for n, _ in r[2]}
                        if (合['名'], 1) not in r[2] or not any((e == -1 and n in 容名 for n, e in r[2])):
                            continue
                        if not 必名 <= 名們 | 用:
                            continue
                        出.append((r[1], D, tuple(sorted((tuple(sorted(s)) for s in S))), tuple(sorted(r[2])), 合, tuple((鏈[s][1] for s in S)), 值))
        return 出
    真 = 選(qs)
    if not 真:
        return None
    if len({x[0] for x in 真}) != 1:
        return {'status': '拒', 'reason': f'容器取整：多鏈歧義（{len({x[0] for x in 真})} 個值）'}
    假 = 選([dict(q, 值=F(L.質[i % len(L.質)])) for i, q in enumerate(qs)])
    if len({x[0] for x in 假}) != 1 or {x[1:4] for x in 假} != {x[1:4] for x in 真}:
        return {'status': '拒', 'reason': '容器取整：多鏈 換數字後選法變了（湊巧）'}
    _, D, S, _, 合, 鏈們, 值 = min(真, key=lambda x: (len(x[2]), len(x[3])))
    用 = {n for s in S for n in s}

    def 鏈式(項):
        上 = [EQ._分(值[n]) for n, e in 項 if e == 1]
        下 = [EQ._分(值[n]) for n, e in 項 if e == -1]
        a = f"mul({', '.join(上)})" if len(上) > 1 else 上[0] if 上 else '1'
        return f"div({a}, mul({', '.join(下)}))" if 下 else a
    說 = {q['名']: q.get('說', q['值']) for q in qs}

    def 鏈說(項):
        a, b = (F(1), F(1))
        for n, e in 項:
            if e == 1:
                a = a * 說[n]
            else:
                b = b * 說[n]
        return a / b if any((e == -1 for _, e in 項)) else a
    合說 = sum((鏈說(項) for 項 in 鏈們), F(0))
    合 = dict(合, 說=合說) if 合說 == 合['值'] else 合
    新 = [q for q in qs if q['名'] not in 用] + [合]
    新必 = {id(q) for q in 新 if q['名'] in 必名 or q is 合}
    return (新, 新必, {合['名']: 'add(' + ', '.join((鏈式(項) for 項 in 鏈們)) + ')'})

def _一(事, 行, 句, 段, 寬=False):
    單位 = set()
    if 合計開:
        事 = _去描述數(事, 行)
    for t, fp, _, _ in 事:
        if t.名 == 'price' or (合計開 and t.名 == 'capacity'):
            單位.add(_位(t[0]))
        elif len(t) > 1:
            單位.add(_位(t[1]))
        if t.名 == 'rate' and len(t) > 3 and (fp == 2) and (_位(t[3]) not in _空):
            單位.add(_位(t[3]))
    錢問 = bool(_錢問.search(段))
    if 錢問:
        價 = [(t, fp, v) for t, fp, v, _ in 事 if t.名 == 'price']
        if len(價) != 1:
            return None
        容器 = _位(價[0][0][0])
    else:
        mm = _幾個.search(段)
        if not mm:
            return None
        容器 = _位(mm.group(1))
        卡字 = 單位 | {_位(t[0]) for t, _, _, _ in 事}
        if 容器 not in 卡字 and 容器.split()[-1] in 卡字:
            容器 = 容器.split()[-1]
        elif 名對開 and 容器 not in 卡字:
            尾 = sorted((u for u in 卡字 if u != 容器 and 名稱對齊.子集可(u, 容器)))
            w = 容器.split()
            if len(尾) == 1:
                容器 = 尾[0]
            elif len(w) == 2 and w[0] in 單位 and (w[1] in _容器名):
                容器 = w[0]
    單位.add(容器)

    def 歸(u):
        u = _位(u)
        if ' and ' in f' {u} ':
            return u
        if u not in 單位 or ' ' in u:
            w = u.split()
            if len(w) > 1 and w[-1] in 單位 and (w[-1] != u):
                return w[-1]
        return u
    qs, 必, 價行 = ([], set(), None)
    for i, (t, fp, v, 常) in enumerate(事):
        if v is None or v <= 0:
            return None
        if t.名 == 'price':
            if not 錢問 or _位(t[0]) != 容器:
                return None
            價行 = (t, v)
            continue
        if t.名 == 'rate' and len(t) >= 4 and (fp == 2):
            D = _位(t[3])
            分母 = 歸(t[0]) if D in _空 else 歸(t[3])
            d = {歸(t[1]): 1, 分母: -1}
        elif 合計開 and t.名 == 'capacity' and (len(t) == 3) and (fp == 2):
            d = {歸(t[1]): 1, 歸(t[0]): -1}
        elif t.名 == 'have' and len(t) >= 3 and (fp == 2):
            A = _位(t[0])
            if A in 單位 and A not in _空:
                d = {歸(t[1]): 1, 歸(t[0]): -1}
            else:
                d = {歸(t[1]): 1}
        elif fp == 2 and len(t) >= 3 and (t.名 not in ('rate', 'have', 'price')):
            d = {歸(t[1]): 1}
        else:
            return None
        d = {u: e for u, e in d.items() if e}
        遍 = False
        if 遍數開 and t.名 == 'have' and (len(d) == 1) and (_位(t[1]) in _遍字) and (_位(t[1]) != 容器) and (sum((1 for x in 事 if len(x[0]) > 1 and _位(x[0][1]) == _位(t[1]))) == 1):
            d, 遍 = ({}, True)
        if not d and (not 遍) or any((u in _錢 for u in d)):
            return None
        q = {'量綱': frozenset(d.items()), '值': F(v), '說': v, '主': (str(i),), '句': None, '名': f'q{i}', 'i': i, '人': _位(t[0]), '謂': t.名, '時': _位(t[3]) if t.名 == 'have' and len(t) > 3 else '-', '消': 常 in ('消', '消尾'), '遍': 遍, '尾': 常 == '消尾'}
        qs.append(q)
        if (not 常 or 常 == '消尾') and (not 寬):
            必.add(id(q))
    if 錢問 and 價行 is None:
        return None
    if not qs or len(qs) > 8:
        return None
    if 扣除開 and any((q['謂'] in _扣謂 for q in qs)):
        新 = []
        for q in qs:
            if q['謂'] not in _扣謂:
                continue
            正 = [p for p in qs if p['量綱'] == q['量綱'] and p['謂'] not in _扣謂]
            if len(正) != 1 or 正[0]['時'] not in _空:
                return None
            p = 正[0]
            v = _帳本扣(p['值'], q['值'])
            if v is None or v <= 0:
                return None
            m = dict(p, 值=v, 名=f"扣{p['i']}_{q['i']}", 主=p['主'] + q['主'], 謂='扣後')
            s扣 = p['說'] - q['說']
            m['說'] = s扣 if s扣 == v else v
            if id(p) in 必 or id(q) in 必:
                必.add(id(m))
            新.append((p, q, m))
        去 = {id(x) for p, q, _ in 新 for x in (p, q)}
        if len(去) != 2 * len(新):
            return None
        qs = [q for q in qs if id(q) not in 去] + [m for _, _, m in 新]
    目標 = frozenset({(容器, 1)})
    if any((q['量綱'] == 目標 and (not q['消']) for q in qs)):
        return None

    def 必i(qs_):
        名必 = {q['名'] for q in qs if id(q) in 必}
        return {id(q) for q in qs_ if q['名'] in 名必}
    群 = {}
    for q in qs:
        群.setdefault(q['量綱'], []).append(q)
    多 = [g for g in 群.values() if len(g) > 1]
    多量 = {g[0]['量綱'] for g in 多}

    def _同類(g):
        核 = [q for q in g if not q.get('尾')]
        return bool(核) and len({q['謂'] for q in 核}) == 1 and (核[0]['謂'] not in _不合謂) and all((q['時'] in _空 for q in 核))
    同類 = all((_同類(g) for g in 多))
    可合 = bool(合計開 and 多 and 同類 and (_合問.search(句) or all((len({q['人'] for q in g}) == 1 and g[0]['人'] not in _空 for g in 多))))
    if 可合:
        for g in 多:
            if any((id(q) in 必 for q in g)):
                必.update((id(q) for q in g if q['消']))
    平 = 寬 and (not any(((容器, -1) in q['量綱'] for q in qs)))

    def 篩(qs_):
        req = 必i(qs_)
        名量 = {q['名']: q['量綱'] for q in qs_}
        結 = [r for r in L.候選(qs_, 目標, 最多=6, 可合=可合) if req <= set(r[3])]
        if not 平:
            結 = [r for r in 結 if any((e == -1 and (容器, -1) in 名量.get(n, ()) for n, e in r[2]))]
        遍名 = {q['名'] for q in qs_ if q.get('遍')}
        結 = [r for r in 結 if not any((n in 遍名 and e == -1 for n, e in r[2]))]
        if 可合:
            結 = [r for r in 結 if all((sum((1 for n, _ in r[2] if 名量.get(n) == d)) <= 1 for d in 多量))]
        return 結
    結 = 篩(qs)
    子式 = {}
    if not 結 and 多鏈開 and (not 寬) and (not 可合) and (not any((q['消'] or q['遍'] for q in qs))):
        問 = [t[0] for t, _ in 行 if t.名 == 'ask' and len(t)]
        問主 = _位(問[0][0]) if 問 and isinstance(問[0], EQ.呼) and len(問[0]) else None
        Σ = _Σ鏈(qs, 必, 容器, 目標, 問主, 可混=bool(_合問.search(句)))
        if isinstance(Σ, dict):
            return Σ
        if Σ is None:
            return None
        qs, 必, 子式 = Σ
        結 = 篩(qs)
    if not 結:
        return None
    if len({r[1] for r in 結}) != 1:
        return {'status': '拒', 'reason': f'容器取整：歧義（{len({r[1] for r in 結})} 個值）'}
    r = min(結, key=lambda r: len(r[2]))
    鏈 = sorted(r[2])
    結2 = 篩([dict(q, 值=F(L.質[i % len(L.質)])) for i, q in enumerate(qs)])
    if not 結2 or sorted(min(結2, key=lambda r: len(r[2]))[2]) != 鏈:
        return {'status': '拒', 'reason': '容器取整：換數字後選法變了（湊巧）'}
    值 = {q['名']: q.get('說', q['值']) for q in qs}
    for n, _ in 鏈:
        if n.startswith('合計(') and n not in 值:
            值[n] = sum((值[x] for x in n[3:-1].split('+')))
    上 = [值[n] for n, e in 鏈 if e == 1]
    下 = [值[n] for n, e in 鏈 if e == -1]
    a, a式 = 份量.積(上) if 上 else (F(1), '1')
    if 子式:
        a式 = 'mul(' + ', '.join((子式.get(n, EQ._分(值[n])) for n, e in 鏈 if e == 1)) + ')'
    if 下:
        b, b式 = 份量.積(下)
        v, _ = 份量.除(a, b)
        式 = f'div({a式}, {b式})'
    else:
        v, 式 = (a, a式)
    if v <= 0:
        return None
    if 寬:
        用 = set()
        for n, _ in 鏈:
            for m in n[3:-1].split('+') if n.startswith('合計(') else [n]:
                q = next((q for q in qs if q['名'] == m))
                用 |= {id(事[int(s)][0]) for s in q['主'] if str(s).isdigit()}
    if 平:
        pass
    elif v.denominator != 1:
        少, 多 = (bool(_至少.search(段)), bool(_至多.search(段)))
        if not (少 or 多):
            少, 多 = (bool(_至少.search(句)), bool(_至多.search(句)))
        if 寬 and (not 少) and (not 多):
            少 = True
        if 少 == 多:
            return {'status': '拒', 'reason': f'容器取整：{EQ._分(v)} 不是整數，問句看不出至少／至多'}
        方式 = '進位' if 少 else '捨去'
        v = _說數.取整(v, 方式)
        式 = f"{('ceil' if 少 else 'floor')}({式})"
        if v <= 0:
            return {'status': '拒', 'reason': '容器取整：取整後 0 個'}
    if 錢問:
        p = 價行[1]
        總, 總式 = 份量.積([v, p])
        r = _成((總, f'mul({式}, {EQ._分(p)})'), 容器取整=f'{EQ._分(v)} 個 {容器} × {EQ._分(p)}')
        if 寬:
            r['_用'] = 用
        return r
    return _成((v, 式), 容器取整=f'{EQ._分(v)} 個 {容器}')
