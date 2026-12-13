# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 說式 import 數 as _說數
呼 = Z.呼
_行, _常識, _句 = (QC.卡行解析, QC.常識行, QC.取問句)
_全部 = re.compile('^(store|stores|everything|all|all the items|all items|all the things|entire purchase|purchase|purchases|order|total|total cost|whole order|item|items|shop|sale|everything in the store|bill|cart)$')
_問付 = re.compile('\\b(pay|pays|paid|spend|spends|spent|cost|costs|bring|final|in all|total|altogether|how much money|how much)\\b')
_問別 = re.compile('\\b(save|saves|saved|saving|savings|difference|more|less|left|change|remain|remaining|profit|earn|make)\\b')
_錢 = {'usd', 'dollar', 'dollars', 'money', 'cost', '$'}

class 拒(Exception):
    pass
加成開 = '--不要A3加成' not in __import__('sys').argv
_加成詞 = {'tip', 'tips', 'gratuity', 'tax', 'sales tax', 'service charge', 'service fee', 'surcharge'}

def _加成比(名, 格):
    名 = str(名).strip().lower()
    if 名 == 'percent' and 格 and isinstance(格[0], str) and (格[0].strip().lower() in _加成詞):
        其, 百 = (格[1:], True)
    elif 名 in _加成詞:
        其, 百 = (格, False)
    else:
        return None
    if any((isinstance(x, 呼) for x in 其)):
        return None
    數 = [x for x in 其 if Z.是數(x)]
    if len(數) != 1:
        return None
    v = _說數.數值(數[0])
    if (百 or str(數[0]).strip().endswith('%') or any((str(x).strip().lower() in ('percent', '%') for x in 其))) and v >= 1:
        v = v / 100
    return v if 0 < v < 1 else None

def _付錢(名, 格):
    if 名 == 'have' and len(格) >= 3 and isinstance(格[1], str) and (_單(格[1]) in _錢) and (_值(格[2]) is not None) and (str(格[0]).strip().lower() not in _加成詞 | {'名值'}):
        return _值(格[2])
    if 名 == 'give' and len(格) == 4:
        if isinstance(格[2], str) and _單(格[2]) in _錢 and (_值(格[3]) is not None):
            return _值(格[3])
        if isinstance(格[3], str) and _單(格[3]) in _錢 and (_值(格[2]) is not None):
            return _值(格[2])
    return None

def _只引用(式):
    有引 = False

    def 走(x):
        nonlocal 有引
        if isinstance(x, 呼):
            if x.名 not in ('add', 'sub', 'mul', 'div'):
                if not any((str(a).strip() in ('?', '？') for a in x if not isinstance(a, 呼))):
                    return False
                有引 = True
                return all((not isinstance(a, 呼) and (not Z.是數(a)) for a in x))
            return all((走(a) for a in x))
        return not Z.是數(x) or Z.數值(x) in (1, 100)
    return 走(式) and 有引
分帳開 = '--不要A3分帳' not in __import__('sys').argv
_本字 = {'bill', 'meal', 'check', 'dinner', 'whole meal', 'dinner bill', 'food'}
_人字 = {'friend', 'person', 'people', 'guest', 'member'}

def _分帳(lines):
    if not 分帳開:
        raise 拒('分帳：開關關著')
    原 = _說數.源卡([str(l) for l in lines])
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('分帳：所求不是剛好一個')
    句 = ' ' + ' '.join(_句(asks[0][1]).lower().split()) + ' '
    錢們, 價們, 人列, 費們, 認們, 群們, 總人們, 個人們 = ([], [], [], [], [], [], [], [])
    for i, (t, 尾) in enumerate(原):
        名 = t.名
        if 名 in ('ask', '參考算法'):
            continue
        格 = list(t)
        if (p := _加成比(名, 格)) is not None:
            費們.append(p)
        elif 名 in ('pay', 'percent', 'cover') and len(格) == 3 and (not any((isinstance(x, 呼) for x in 格))) and (_值(格[2]) is not None):
            f = _值(格[2])
            if 名 == 'percent' and f >= 1:
                f = f / 100
            if not 0 < f < 1:
                raise 拒(f'分帳：認領的比例不在 0～1（{Z._印(t)[:40]}）')
            份 = str(格[1]).strip().lower()
            if 份 in _本字:
                認們.append((_單(格[0]), '本', f))
            elif _單(份) in {'tip', 'gratuity'}:
                認們.append((_單(格[0]), '費', f))
            else:
                raise 拒(f'分帳：認領的份讀不懂（{份}）')
        elif 名 == 'rest' and len(格) == 2 and (str(格[0]).strip().lower() in _本字):
            群們.append(_單(格[1]))
        elif 名 == 'count' and 格 and (not any((Z.是數(x) or isinstance(x, 呼) for x in 格))):
            人列.append((_說數.說數(len(格), ('數名', i, ())) if _說數.說式.開 else len(格), _句(尾)))
        elif 名 == 'price' and len(格) == 3 and (_值(格[1]) is not None) and (str(格[2]).strip().lower() == 'each'):
            價們.append((_值(格[1]), _句(尾)))
        elif 名 == 'have' and len(格) >= 3 and (_值(格[2]) is not None) and (not isinstance(格[0], 呼)):
            u = _單(格[1])
            if u in _錢:
                錢們.append(_值(格[2]))
            elif u in _人字 or (u.split()[-1:] and u.split()[-1] in _人字):
                (個人們 if _常識(尾) and _值(格[2]) == 1 else 總人們).append((_單(格[0]), _值(格[2])))
            else:
                raise 拒(f'分帳：有數的行讀不懂（{Z._印(t)[:40]}）')
        elif any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            if _常識(尾):
                continue
            raise 拒(f'分帳：有數的行讀不懂（{Z._印(t)[:40]}）')
    if not 認們:
        raise 拒('分帳：沒有人認領哪一份')
    if len(費們) > 1:
        raise 拒('分帳：小費不是至多一筆')
    if 錢們 and 價們:
        raise 拒('分帳：帳單寫了兩種（錢和單價）')
    if len(錢們) == 1:
        本, 本字 = (錢們[0], QC.分數字(錢們[0]))
    elif 價們 and len(人列) == 1 and all((句價 == 人列[0][1] for _, 句價 in 價們)) and re.search('\\beach\\b', 人列[0][1].lower()):
        n = 人列[0][0]
        本 = n * sum((v for v, _ in 價們), F(0))
        本字 = f"{n} × ({' + '.join((QC.分數字(v) for v, _ in 價們))})"
    else:
        raise 拒('分帳：帳單讀不出來（要剛好一行錢，或「各點」的單價＋人列）')
    費 = 本 * 費們[0] if 費們 else F(0)
    if not 費們 and any((k == '費' for _, k, _ in 認們)):
        raise 拒('分帳：有人認小費，卡上卻沒有小費')
    剩 = {'本': F(1), '費': F(1) if 費們 else F(0)}
    for _, k, f in 認們:
        剩[k] -= f
    if 剩['本'] < 0 or 剩['費'] < 0:
        raise 拒('分帳：認領超過一整份')
    額 = {'本': 本, '費': 費}
    認人 = sorted({s for s, _, _ in 認們})
    點名 = [s for s in 認人 if re.search(f'\\b{re.escape(s)}\\b', 句)]
    只費 = bool(re.search('\\btips?\\b', 句))
    if len(點名) == 1:
        if not 只費 and (not 群們) and (剩['本'] > 0 or 剩['費'] > 0):
            raise 拒('分帳：點名的人以外還有沒人認的份，又沒有其餘群（不知道他總共付多少）')
        項 = [(k, f) for s, k, f in 認們 if s == 點名[0] and (k == '費' or not 只費)]
        if not 項:
            raise 拒('分帳：點名的人沒認到問的那一份')
        值 = sum((額[k] * f for k, f in 項), F(0))
        式 = ' + '.join((f'{QC.分數字(額[k])} × {QC.分數字(f)}' for k, f in 項))
    elif not 點名 and 群們 and re.search('\\b(one of|each of|each friend|each person|per person|each one)\\b', 句):
        if len(群們) != 1 or len(總人們) != 1:
            raise 拒('分帳：其餘群或總人數不是剛好一筆')
        群人 = 總人們[0][1] - sum((_說數.常數(1, '一') for _ in 認人), F(0))
        if 群人 <= 0 or any((s not in {x for x, _ in 個人們} for s in 認人)):
            raise 拒('分帳：其餘群的人數算不出來（認領人要各寫成 1 人）')
        值 = (本 * 剩['本'] + 費 * 剩['費']) / 群人
        式 = f"({本字} × {QC.分數字(剩['本'])} + {QC.分數字(費)} × {QC.分數字(剩['費'])}) ÷ {QC.分數字(群人)}"
    else:
        raise 拒('分帳：問句沒點名認領人，也沒問其餘的人每人')
    if 值 <= 0:
        raise 拒('分帳：答案不是正數')
    return {'status': 'ok', 'value': QC.分數字(值), '積木': '折扣·分帳', '式': 式, '_說': 值, '依據': f'分帳：本 {本字}＝{QC.分數字(本)}、小費 {QC.分數字(費)}；認領 {len(認們)} 筆、其餘群 {len(群們)}'}
比價開 = '--不要A3比價' not in __import__('sys').argv
_比價問 = re.compile('\\b(cheaper|less expensive|more expensive|compared to|difference)\\b')
_比價比較 = re.compile('\\b(less|more|save)\\b')
_比價禁詞 = re.compile('\\b(change|remain|remaining|left|profit|earn|make|percent|percentage|fraction|times|week|weeks|day|days|hour|hours|each|per)\\b')
_方向便宜 = re.compile('how much (?:cheaper|less expensive) is (.+?) than (.+?)(?:\\?|$)')
_方向貴 = re.compile('how much more expensive is (.+?) than (.+?)(?:\\?|$)')
_選項雜詞 = {'the', 'an', 'item', 'items', 'in', 'price', 's'}
_品名雜詞 = {'store', 'shop', 'the', 'a', 'an', 'item', 'items', 'in', 'price', 's'}

def _詞集(s, 雜詞=None):
    toks = re.findall('[a-z0-9]+', str(s).lower())
    drop = _選項雜詞 if 雜詞 is None else 雜詞
    return {t for t in toks if t not in drop and len(t) > 0}

def _解析折扣項(t):
    名 = t.名
    if 名 == 'discount' and len(t) >= 2 and (not isinstance(t[0], 呼)):
        數位 = next((j for j in range(1, len(t)) if not isinstance(t[j], 呼) and Z.是數(t[j])), None)
        if 數位 is None:
            return None
        範 = ' '.join((_單(x) for x in t[:數位] if not isinstance(x, 呼) and str(x).strip() not in ('-', '—')))
        v = t[數位]
        標 = [str(x).strip().lower() for x in t[數位 + 1:]]
        return (範, v, 標)
    if 名 == 'have' and len(t) >= 3 and (str(t[0]).strip() == '名值') and isinstance(t[1], str):
        段 = [s.strip().lower() for s in t[1].split('·')]
        if 段[0] == 'discount' and len(段) >= 2:
            標籤詞 = {'percent', '%', 'each', 'per item', '-', '—'}
            主體 = [_單(s) for s in 段[1:] if s not in 標籤詞]
            標 = [s for s in 段[1:] if s in 標籤詞]
            return (' '.join(主體), t[2], 標)
    return None

def _換算折扣(範, v, 標):
    x = _值(v)
    if x is None:
        raise 拒('比價：折扣不是數')
    if 'each' in 標 or 'per item' in 標:
        種, 量 = ('減', x)
    elif 'percent' in 標 or str(v).strip().endswith('%') or '%' in 標:
        種, 量 = ('比', x / 100 if x >= 1 else x)
    elif 0 < x < 1:
        種, 量 = ('比', x)
    else:
        raise 拒(f'比價：折扣讀不懂（{v}）')
    if 種 == '比' and (not 0 < 量 < 1):
        raise 拒('比價：折扣比例不在 0～1 之間')
    return (種, 量)

def _解析費用項(t):
    if t.名 == 'fee' and len(t) >= 3 and (not isinstance(t[0], 呼)):
        格 = [x for x in t[1:] if str(x).strip().lower() not in _錢 | {'-', '—'}]
        數們 = [x for x in 格 if Z.是數(x)]
        if len(數們) == 1 and _值(數們[0]) is not None:
            return (_單(t[0]), 數們[0])
    return None

def _解析單價項(t):
    if t.名 == 'price' and len(t) >= 2 and (not isinstance(t[0], 呼)):
        格 = list(t[1:])
        if len(格) >= 2 and str(格[0]).strip().lower() in _錢:
            格 = 格[1:]
        v, 其 = (格[0], [str(x).strip().lower() for x in 格[1:]])
        允許 = {'each', 'unit', '-', '—', 'per item', 'apiece', 'original', 'normally', 'regular', 'full', 'full price', 'suggested retail price', 'dollar', 'dollars', 'usd'}
        if any((x not in 允許 for x in 其)):
            return None
        return (_單(t[0]), v)
    if t.名 == 'have' and len(t) >= 3 and (str(t[0]).strip() == '名值') and isinstance(t[1], str):
        段 = [s.strip().lower() for s in t[1].split('·')]
        if 段[0] == 'price' and len(段) >= 2 and all((x in ('each', 'unit', '-', '—', 'dollar', 'dollars', 'usd') for x in 段[2:])):
            return (_單(段[1]), t[2])
    return None

def _匹配標籤(範, 候選名單):
    範集 = set(re.findall('[a-z0-9]+', 範.lower()))
    對 = []
    for k in 候選名單:
        k集 = set(re.findall('[a-z0-9]+', k.lower()))
        if k == 範 or (範集 and (範集 <= k集 or k集 <= 範集)):
            對.append(k)
    return 對

def _檢查問句方向(句, 選項0, 選項1, 淨0, 淨1):
    m = _方向便宜.search(句)
    預期高低 = None
    if m:
        預期高低 = (m.group(1), m.group(2))
    elif (m2 := _方向貴.search(句)):
        預期高低 = (m2.group(2), m2.group(1))
    if not 預期高低:
        return
    低詞, 高詞 = (_詞集(預期高低[0]), _詞集(預期高低[1]))
    w0, w1 = (_詞集(選項0), _詞集(選項1))
    if not (w0 and w1 and (w0 != w1)):
        return
    s0低, s1低 = (len(w0 - w1 & 低詞), len(w1 - w0 & 低詞))
    s0高, s1高 = (len(w0 - w1 & 高詞), len(w1 - w0 & 高詞))
    if s0低 > s1低 and s1高 > s0高:
        if not 淨0 < 淨1:
            raise 拒(f'比價：問句問 {選項0} 比 {選項1} 便宜，但實算未較便宜')
    elif s1低 > s0低 and s0高 > s1高:
        if not 淨1 < 淨0:
            raise 拒(f'比價：問句問 {選項1} 比 {選項0} 便宜，但實算未較便宜')

def _比價(lines):
    原 = _說數.源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('比價：所求不是一個 P(…)')
    Q尾 = asks[0][1]
    句 = ' '.join(_句(Q尾).lower().split())
    if _比價禁詞.search(句):
        raise 拒('比價：問句含非比價金額詞')
    if not (_比價問.search(句) or ('than' in 句 and _比價比較.search(句))):
        raise 拒('比價：問句不是比較兩個價差')
    事 = [(i, t, 尾) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法')]
    單價列表, 折扣列表, 費用列表, 用 = ([], [], [], set())
    for i, t, 尾 in 事:
        if _常識(尾) or (t.名 == 'have' and len(t) >= 3 and ((_單(t[0]), _單(t[1])) == ('whole', 'part'))):
            用.add(i)
            continue
        if (pr := _解析單價項(t)) is not None:
            單價列表.append((i, pr[0], pr[1]))
        elif (dc := _解析折扣項(t)) is not None:
            折扣列表.append((i, dc[0], dc[1], dc[2]))
        elif (fe := _解析費用項(t)) is not None:
            費用列表.append((i, fe[0], fe[1]))
        elif any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            raise 拒(f'比價：有數的行不是單價／折扣／運費（{Z._印(t)[:40]}）')
    if len(折扣列表) != 2:
        raise 拒(f'比價：折扣筆數需為 2（實得 {len(折扣列表)}）')
    選項 = []
    for i, 範, v, 標 in 折扣列表:
        種, 量 = _換算折扣(範, v, 標)
        if _全部.match(範):
            raise 拒('比價：全店共同折扣不能區分兩個方案')
        選項.append({'行': i, '名': 範, '種': 種, '量': 量})
        用.add(i)
    if 選項[0]['名'] == 選項[1]['名']:
        raise 拒('比價：兩筆折扣落在同一個對象')
    if len(單價列表) == 2:
        if len(費用列表) > 0:
            raise 拒('比價：雙原價又帶運費暫不併收')
        p0_i, p0_k, p0_v = 單價列表[0]
        p1_i, p1_k, p1_v = 單價列表[1]
        if p0_k == p1_k:
            raise 拒('比價：兩行單價鍵名相同')
        d0_對 = _匹配標籤(選項[0]['名'], [p0_k, p1_k])
        d1_對 = _匹配標籤(選項[1]['名'], [p0_k, p1_k])
        if len(d0_對) != 1 or len(d1_對) != 1 or d0_對[0] == d1_對[0]:
            raise 拒('比價：兩筆折扣與兩行單價無法唯一配對')
        if not _詞集(p0_k, _品名雜詞) & _詞集(p1_k, _品名雜詞) and 'cheaper' not in 句 and ('compared' not in 句):
            raise 拒('比價：兩商品無共通品項名')
        價表 = {p0_k: (p0_i, p0_v), p1_k: (p1_i, p1_v)}
        選項[0]['鍵'], 選項[1]['鍵'] = (d0_對[0], d1_對[0])
        for opt in 選項:
            pi, pv = 價表[opt['鍵']]
            用.add(pi)
            opt['原價'] = _值(pv)
            if opt['原價'] is None:
                raise 拒('比價：單價不是純數')
            opt['費'] = F(0)
    elif len(單價列表) == 1:
        pi, pk, pv = 單價列表[0]
        if _值(pv) is None:
            raise 拒('比價：共同單價不是純數')
        用.add(pi)
        for opt in 選項:
            opt['鍵'] = opt['名']
            opt['原價'] = _值(pv)
            opt['費'] = F(0)
        for fi, fwho, fv in 費用列表:
            fval = _值(fv)
            if fval is None or fval < 0:
                raise 拒('比價：運費不合法')
            對 = _匹配標籤(fwho, [選項[0]['名'], 選項[1]['名']])
            if len(對) != 1:
                raise 拒(f'比價：運費對象無法唯一配對（{fwho}）')
            目標 = 選項[0] if 對[0] == 選項[0]['名'] else 選項[1]
            目標['費'] = 目標['費'] + fval
            用.add(fi)
    else:
        raise 拒(f'比價：單價筆數需為 1 或 2（實得 {len(單價列表)}）')
    沒用 = [t for i, t, _ in 事 if i not in 用 and any((Z.是數(a) or isinstance(a, 呼) for a in t))]
    if 沒用:
        raise 拒(f'比價：有數的行沒用到（{Z._印(沒用[0])[:40]}）')
    淨表, 式表 = ([], [])
    for opt in 選項:
        p, 種, 量, f = (opt['原價'], opt['種'], opt['量'], opt['費'])
        折後 = p * (1 - 量) if 種 == '比' else p - 量
        if 折後 < 0:
            raise 拒('比價：扣完單價是負的')
        淨 = 折後 + f
        式段 = f'{p} × (1 − {量})' if 種 == '比' else f'({p} − {量})'
        if opt['費'] != 0:
            式段 = f'({式段} + {f})'
        淨表.append(淨)
        式表.append(式段)
    _檢查問句方向(句, 選項[0]['鍵'], 選項[1]['鍵'], 淨表[0], 淨表[1])
    if 淨表[0] == 淨表[1]:
        raise 拒('比價：兩方案折後價相等（差額為 0）')
    if 淨表[1] > 淨表[0]:
        總, 式 = (淨表[1] - 淨表[0], f'{式表[1]} − {式表[0]}')
    else:
        總, 式 = (淨表[0] - 淨表[1], f'{式表[0]} − {式表[1]}')
    if 總 <= 0:
        raise 拒('比價：差額不是正數')
    return {'status': 'ok', 'value': _錢字(總), '_說': 總, '積木': '折扣·比價', '式': 式, '依據': f"雙方案比價（{選項[0]['鍵']} vs {選項[1]['鍵']}）"}

def 答(lines):
    r = _折扣答(lines)
    if r.get('status') == 'ok':
        return r
    if 比價開:
        try:
            r比 = _比價(list(lines))
            return _交(r比, list(lines))
        except 拒 as e:
            r = dict(r, reason=r.get('reason', '') + '｜' + str(e))
    if 分帳開:
        try:
            r分 = _分帳(lines)
            return _說數.交(r分, [str(l) for l in lines], r分.pop('_說', None))
        except 拒 as e:
            r = dict(r, reason=r.get('reason', '') + '｜' + str(e))
    from 分層 import 利潤 as _利
    if not _利.開:
        return r
    r2 = _利.答([str(l) for l in lines])
    return r2 if r2.get('status') == 'ok' else dict(r, reason=r.get('reason', '') + '｜' + r2.get('reason', ''))

def _錢字(總):
    return str(總.numerator) if 總.denominator == 1 else str(float(總)) if (總 * 100).denominator == 1 else f'{總.numerator}/{總.denominator}'

def _交(r, lines):
    return _說數.交(r, lines, r.pop('_說', None), 格式=_錢字)

def _折扣答(lines):
    try:
        return _交(_答(list(lines)), list(lines))
    except 拒 as e:
        第一 = str(e)
    try:
        from 分層 import 正版卡翻譯 as T, 拆所求 as S
        ls, _, 狀 = S.拆卡(T.翻([str(l) for l in lines]))
        if 狀 in ('拆好', '已是求什麼'):
            return _交(_答(list(ls)), list(ls))
    except 拒 as e:
        return {'status': '拒', 'reason': '折扣：' + str(e)}
    except Exception:
        pass
    return {'status': '拒', 'reason': '折扣：' + 第一}

def _單(w):
    return Z.單數(str(w).strip().lower())

def _值(a):
    if Z.是數(a):
        return _說數.數值(a)
    return None

def _答(lines):
    原 = _說數.源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是一個 P(…)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    問找零 = 加成開 and Q.名 == 'change' and (len(Q) >= 3) and (_單(Q[1]) in _錢) and (str(Q[2]).strip() in ('?', '？'))
    if not 問找零 and (Q.名 != 'have' or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？')):
        raise 拒('所求不是 have(…, ?)')
    if not (問找零 or _單(Q[1]) in _錢 or (str(Q[0]).strip() == '名值' and {s.strip().lower() for s in str(Q[1]).split('·')} & (_錢 | {'pay', 'spend', 'price', 'total'}))):
        raise 拒('所求不是錢（have(主, usd, ?) 或 名值 pay／cost／spend·…·dollar）')
    句 = ' '.join(_句(Q尾).lower().split())
    別們 = {m.group(1) for m in _問別.finditer(句)}
    找零 = 加成開 and 別們 == {'change'}
    if not 找零 and (not _問付.search(句)):
        raise 拒('問句不是問付多少')
    if 別們 and (not 找零):
        raise 拒(f'問句是別的形狀（{sorted(別們)[0]}）')
    單價, 數量, 折扣, 用 = ({}, {}, [], set())
    加成, 付錢 = ([], [])
    事 = [(i, t, 尾) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法')]
    價式 = {}
    for i, t, 尾 in 事:
        名 = t.名
        if 名 == 'price' and len(t) >= 2 and (not isinstance(t[0], 呼)):
            格 = list(t[1:])
            if len(格) >= 2 and str(格[0]).strip().lower() in _錢:
                格 = 格[1:]
            v, 其 = (格[0], [str(x).strip().lower() for x in 格[1:]])
            if any((x not in ('each', 'unit', '-', '—', 'per item', 'apiece', 'original', 'normally', 'regular', 'dollar', 'dollars', 'usd') for x in 其)):
                raise 拒(f'單價的後面幾格讀不懂（{Z._印(t)[:40]}）')
            單價[_單(t[0])] = (i, v)
        elif 名 == 'discount' and len(t) >= 2 and (not isinstance(t[0], 呼)):
            折扣.append((i, _單(t[0]), t[1], [str(x).strip().lower() for x in t[2:]]))
        elif 加成開 and (p := _加成比(名, list(t))) is not None:
            加成.append((i, p))
        elif 加成開 and 找零 and ((m := _付錢(名, list(t))) is not None):
            付錢.append((i, m))
        elif 加成開 and 名 == 'have' and (len(t) >= 3) and (_單(t[1]) in _錢) and isinstance(t[2], 呼) and _只引用(t[2]):
            用.add(i)
        elif 名 == 'buy' and len(t) == 3 and (_值(t[2]) is not None):
            數量[_單(t[1])] = (i, _值(t[2]))
        elif 名 == 'have' and len(t) >= 3 and (str(t[0]).strip() == '名值') and isinstance(t[1], str) and (_值(t[2]) is not None):
            段 = [s.strip().lower() for s in t[1].split('·')]
            if 加成開 and (p := _加成比(段[0], 段[1:] + [t[2]])) is not None:
                加成.append((i, p))
            elif 段[0] == 'discount' and len(段) >= 2:
                折扣.append((i, _單(段[1]), t[2], 段[2:]))
            elif 段[0] == 'buy' and len(段) == 3:
                數量[_單(段[2])] = (i, _值(t[2]))
            elif 段[0] == 'price' and len(段) >= 2 and all((x in ('each', 'unit', '-', '—', 'dollar', 'dollars', 'usd') for x in 段[2:])):
                單價[_單(段[1])] = (i, t[2])
            else:
                raise 拒(f'名值行讀不懂（{t[1][:30]}）')
        elif 名 == 'have' and len(t) >= 3 and (_值(t[2]) is not None) and (not isinstance(t[0], 呼)):
            if _常識(尾) or (_單(t[0]), _單(t[1])) == ('whole', 'part'):
                用.add(i)
                continue
            數量[_單(t[1])] = (i, _值(t[2]))
        elif any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            if _常識(尾):
                用.add(i)
                continue
            raise 拒(f'有數的行不是單價／數量／折扣（{Z._印(t)[:40]}）')
    if not 單價:
        raise 拒('卡上沒有單價')
    if not 折扣 and (not 加成):
        raise 拒('卡上沒有折扣')
    for i, _ in 加成 + 付錢:
        用.add(i)

    def 價(物, 深=0):
        if 物 not in 單價 or 深 > 4:
            raise 拒(f'單價接不上：{物}')
        i, v = 單價[物]
        用.add(i)
        return 算(v, 深)

    def 算(v, 深=0):
        if _值(v) is not None:
            return _值(v)
        if isinstance(v, 呼) and v.名 == 'price' and (len(v) >= 2) and (str(v[1]).strip() in ('?', '？')):
            return 價(_單(v[0]), 深 + 1)
        if isinstance(v, 呼) and v.名 in ('add', 'sub', 'mul', 'div') and (len(v) >= 2):
            xs = [算(x, 深) for x in v]
            if v.名 == 'add':
                return sum(xs, F(0))
            if v.名 == 'sub':
                return xs[0] - sum(xs[1:], F(0))
            if v.名 == 'mul':
                r = F(1)
                for x in xs:
                    r *= x
                return r
            if len(xs) == 2 and xs[1]:
                return xs[0] / xs[1]
        raise 拒(f'單價算式讀不懂（{(Z._印(v)[:40] if isinstance(v, 呼) else v)}）')
    物們 = list(單價)
    各, 全 = ({}, None)
    for i, 範, v, 標 in 折扣:
        x = _值(v)
        if x is None:
            raise 拒('折扣不是數')
        if 'each' in 標 or 'per item' in 標:
            種, 量 = ('減', x)
        elif 'percent' in 標 or str(v).strip().endswith('%'):
            種, 量 = ('比', x / 100 if x >= 1 else x)
        elif 0 < x < 1:
            種, 量 = ('比', x)
        else:
            raise 拒(f'折扣讀不懂（{v}）')
        if 種 == '比' and (not 0 < 量 < 1):
            raise 拒('折扣比例不在 0～1 之間')
        對 = [o for o in 物們 if o == 範 or (o.split()[-1:] == 範.split()[-1:] and (set(範.split()) <= set(o.split()) or set(o.split()) <= set(範.split())))]
        if len(對) == 1:
            if 對[0] in 各:
                raise 拒(f'{對[0]} 有兩筆折扣')
            各[對[0]] = (種, 量)
        elif _全部.match(範) or (not 對 and len(折扣) == 1):
            if 全 is not None:
                raise 拒('全部的折扣有兩筆')
            全 = (種, 量)
        else:
            raise 拒(f'折扣範圍對不上（{範}）')
        用.add(i)
    if 全 is not None and 全[0] == '減' and (len(物們) != 1):
        raise 拒('每個減多少卻對到全部（不知道減在哪一樣）')
    總, 式們 = (F(0), [])
    for 物 in 物們:
        p = 價(物)
        n = 1
        if 物 in 數量:
            j, n = 數量[物]
            用.add(j)
        if 物 in 各 or (全 and 全[0] == '減'):
            種, 量 = 各.get(物) or 全
            p2 = p * (1 - 量) if 種 == '比' else p - 量
            if p2 < 0:
                raise 拒('扣完單價是負的')
            式們.append(f'{n} × {p} × (1 − {量})' if 種 == '比' else f'{n} × ({p} − {量})')
            p = p2
        else:
            式們.append(f'{n} × {p}')
        總 += n * p
    if 全 is not None and 全[0] == '比':
        總 = 總 * (1 - 全[1])
    沒用 = [t for i, t, _ in 事 if i not in 用 and any((Z.是數(a) or isinstance(a, 呼) for a in t))]
    if 沒用:
        raise 拒(f'有數的行沒用到（{Z._印(沒用[0])[:40]}）')
    if 總 <= 0:
        raise 拒('付的錢不是正數')
    式 = '(' + ' + '.join(式們) + ')' + (f' × (1 − {全[1]})' if 全 and 全[0] == '比' else '')
    if 加成:
        總 = 總 * (1 + sum((p for _, p in 加成), F(0)))
        式 += ' × (1 + ' + ' + '.join((str(p) for _, p in 加成)) + ')'
    if 找零:
        if len(付錢) != 1:
            raise 拒('問找零，但付出去的錢不是剛好一筆')
        總 = 付錢[0][1] - 總
        式 = f'{付錢[0][1]} − {式}'
        if 總 <= 0:
            raise 拒('付的錢不夠（找零不是正數）')
    s = _錢字(總)
    return {'status': 'ok', 'value': s, '_說': 總, '積木': '折扣' + ('·加成' if 加成 else '') + ('·找零' if 找零 else ''), '式': 式, '依據': f"問句問{('找零' if 找零 else '付多少')}；折扣 {len(折扣)} 筆、加成 {len(加成)} 筆"}
