# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction
_敗 = {'次': 0}

def 檔位():
    v = os.environ.get('造表線_接主答', '族先')
    return v if v in ('族先', '拒才試') else '0'

def _樹缺數(q, z):
    if os.environ.get('造表線_接主答_缺數', '1') == '0' or not isinstance(z, dict):
        return ''
    通 = [str(x) for x in z.get('通報') or []]
    缺 = [x for x in 通 if '有數字沒用到' in x]
    if 缺 and os.environ.get('造表線_接主答_缺數通報', '0') == '1':
        return '樹自己通報有數字沒用到（' + 缺[0][:60] + '）'
    序 = {int(m) for m in re.findall('\\b(\\d+)(?:st|nd|rd|th)\\b', q)}
    明 = {int(m) for m in re.findall('(?<![\\d.])(\\d+)(?![\\d.]|st\\b|nd\\b|rd\\b|th\\b)', q)}
    表值 = {int(m) for m in re.findall('\\bx\\d+=(\\d+)\\b', str(z.get('表') or ''))}
    當量 = 序 - 明 & 表值
    if 當量:
        return f'樹把序數 {sorted(當量)[0]} 當成量（序數是位置不是量）'
    return ''
_倍詞 = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3}
_數詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}

def _兩邊都沒用(q, r, z):
    表 = str(z.get('表') or '')
    倍們 = {int(v) for v in re.findall('倍 (?:[a-z]\\d+=)?(\\d+)', 表)}
    低 = q.lower()
    要倍 = {n for w, n in _倍詞.items() if re.search('\\b' + w + '\\b(?! the\\b)', 低) and re.search('\\b' + w + ' (?:as|the)\\b', 低)}
    for m in re.finditer('\\b(\\d+|' + '|'.join(_數詞) + ') times (?:as|more)\\b', 低):
        要倍.add(int(m.group(1)) if m.group(1).isdigit() else _數詞[m.group(1)])
    if 要倍 - 倍們:
        return f'題中倍數 {sorted(要倍 - 倍們)[0]} 倍沒進樹表'
    樹沒用 = {int(v) for n in z.get('通報') or [] if '有數字沒用到' in str(n) for v in re.findall('[a-z]\\d+=(\\d+)', str(n))}
    主沒用 = set()
    for s in r.get('步驟') or []:
        s = str(s)
        if re.search('沒用到|讀不進格|沒進等式|沒進帳', s):
            主沒用 |= {int(v) for v in re.findall('(?<![\\d.])(\\d+)(?![\\d.])', s.split('：', 1)[-1])}
    兩邊 = 樹沒用 & 主沒用
    if 兩邊:
        return f'數 {sorted(兩邊)[0]} 樹自報沒用到、主線也沒讀進'
    return ''

def _小二(q):
    if os.environ.get('造表線_接主答_缺數範圍', '小二') == '全部':
        return True
    if re.search('(?i)\\$|%|\\bpercent|\\d/\\d|\\.\\d|\\b(?:half|twice|times|third|quarter|fraction|than|ratio|average)\\b', q):
        return False
    return len(re.findall('(?<![\\d.])\\d+(?:st|nd|rd|th)?\\b', q)) <= 3

def _裁(q, 樹值, r, z=None):
    if os.environ.get('造表線_接主答_裁', '1') == '0':
        return (None, '')
    try:
        主值 = Fraction(str(r.get('答')))
    except (ValueError, ZeroDivisionError, TypeError):
        return (None, '')
    文0 = ' '.join((str(x) for x in r.get('步驟') or [])) + ' ' + ' '.join((str(x) for x in r.get('標記') or []))
    缺 = _樹缺數(q, z)
    if 缺 and '【未用' not in 文0 and ('數字出處' not in 文0) and ('【丟失' not in 文0):
        return ('主', f'{缺}；主線每個數都用到了')
    try:
        import 思考迴圈
        w = 思考迴圈.想(q)
        第三 = Fraction(str(w.get('答'))) if w.get('答') is not None else None
    except Exception:
        第三 = None
    if 第三 is not None:
        if 第三 == 樹值:
            return ('樹', f'第三個讀者（思考迴圈）也算得 {樹值}，兩票對一票')
        if 第三 == 主值:
            return ('主', f'第三個讀者（思考迴圈）也算得 {主值}，兩票對一票')
        return (None, '')
    文 = ' '.join((str(x) for x in r.get('步驟') or [])) + ' ' + ' '.join((str(x) for x in r.get('標記') or [])) + ' ' + ' '.join((str(x) for x in r.get('通報') or []))
    if '【未用' in 文 or '數字出處' in 文:
        return ('樹', '主線自己通報有數字沒用到／沒有角色，樹每一列都用到了')
    return (None, '')

def _樹進主欄(r, z, v, 記, 理由, 原答, 原路):
    r.update(答=v, 欄='主', 路='造表線', 拒因='')
    記.update(採用=True, 裁='樹', 理由=理由, 主線原答={'答': str(原答), '路': 原路})
    句 = f"［造表線］樹算得 {z['值']}、主線（{原路}）算得 {原答}，兩邊不同；{理由} → 樹的答進主欄"
    if isinstance(r.get('步驟'), list):
        r['步驟'].append(句)
    if isinstance(r.get('標記'), list):
        r['標記'].append('【造表線裁：樹】')
    if isinstance(r.get('各路'), dict):
        r['各路']['造表線'] = {'判': '答', '答': v, '步驟': [句] + [str(L) for L in str(z.get('表') or '').splitlines()][:40], '拒因': ''}
    return r

def 掛(q, r):
    檔 = 檔位()
    if 檔 == '0' or not isinstance(q, str) or (not isinstance(r, dict)) or (_敗['次'] >= 2):
        return r
    if 檔 == '拒才試' and r.get('欄') == '主':
        return r
    try:
        import 三線_造表線 as Z
        if not Z.開():
            return r
        z = Z.造表(q, [])
    except Exception:
        return r
    說 = str(z.get('說') or '')
    if z.get('值') is None:
        if 說.startswith(('造表工人逾時', '造表工人失敗', '造表工人結束')):
            _敗['次'] += 1
        r['造表線'] = {'值': None, '說': 說[:120], '採用': False}
        _算改 = os.environ.get('造表線_接主答_算帳改寫', '單位換算,平分轉每份')
        if _算改 not in ('0', '') and r.get('欄') != '主':
            for 名_, 模_ in (('單位換算', '單位換算'), ('平分轉每份', '平分轉每份'), ('關係量', '英文讀解_A1八八')):
                if _算改 != '1' and 名_ not in _算改.split(','):
                    continue
                try:
                    import importlib
                    if 名_ == '單位換算' and re.search('\\d,\\d', q):
                        continue
                    q2 = getattr(importlib.import_module(模_), '改寫')(q)
                    if isinstance(q2, (tuple, list)):
                        q2 = next((x for x in q2 if isinstance(x, str)), None)
                    if not isinstance(q2, str) or ' '.join(q2.split()) == ' '.join(q.split()):
                        continue
                    z2 = Z.造表(q2, [])
                    if z2.get('值') is None:
                        continue
                    v2 = Fraction(str(z2['值']))
                except Exception:
                    continue
                記2 = {'值': z2['值'], '族': z2.get('族') or {}, '採用': True, '簽名': Z.簽名(z2.get('走過')), '通報': z2.get('通報') or [], '理由': f'樹讀原題拒答；讀解線「{名_}」改寫後樹讀得出來', '讀解線改寫': 名_, '改寫後': q2[:300]}
                r['造表線'] = 記2
                r.update(答=v2, 欄='主', 路='讀解線改寫→造表線', 拒因='')
                句 = f"［造表線］原題樹和主線都沒有主答；讀解線「{名_}」先改寫（這一步會算數）：{q2[:160]} → 樹寫表、因果模擬算得 {z2['值']} → 主答欄"
                if isinstance(r.get('步驟'), list):
                    r['步驟'].append(句)
                if isinstance(r.get('標記'), list):
                    r['標記'].append('【讀解線改寫→造表線】')
                if isinstance(r.get('各路'), dict):
                    r['各路']['造表線'] = {'判': '答', '答': v2, '步驟': [句] + [str(L) for L in str(z2.get('表') or '').splitlines()][:40], '拒因': ''}
                return r
        return r
    _敗['次'] = 0
    族 = z.get('族') or {}
    記 = {'值': z['值'], '族': 族, '採用': False, '簽名': Z.簽名(z.get('走過')), '通報': z.get('通報') or []}
    if os.environ.get('分述保真', '1') != '0' and r.get('欄') == '主' and (r.get('路') == '英文讀解') and (記['簽名'] == '事件/失去 + 各次/M×K') and any((str(s).startswith('分配說明：') for s in r.get('步驟') or [])):
        段 = re.split('(?<=[.!?])\\s+', q.strip())
        if len(段) == 3 and q.count(',') == 1 and (',' in 段[1]) and 段[1].endswith('.'):
            簡 = ' '.join([段[0], 段[1].split(',')[0] + '.', 段[2]])
            if str(z['值']) != str(r['答']):
                核 = Z.造表(簡, [])
                記['分述覆核'] = {'原樹': z['值'], '總量句': 簡, '覆核值': 核.get('值')}
                if 核.get('值') is not None and str(核['值']) == str(r['答']):
                    z = 核
                    族 = z.get('族') or {}
                    記.update(值=z['值'], 族=族, 簽名=Z.簽名(z.get('走過')), 通報=z.get('通報') or [])
                    r['步驟'].append('［分述覆核］總量只入帳一次，造表與讀解相符')
    r['造表線'] = 記
    try:
        v = Fraction(str(z['值']))
    except (ValueError, ZeroDivisionError):
        記['理由'] = '值不是數'
        return r
    if os.environ.get('造表線_接主答_範圍', '全部') != '全部' and (not 族.get('存量移轉現在')):
        記['理由'] = '不是「存量＋移轉＋現在態」這一族：' + str(族.get('不是的原因') or '')[:80]
        if os.environ.get('造表線_接主答_駁', '1') != '0' and r.get('欄') == '主' and (r.get('答') is not None):
            try:
                異 = Fraction(str(r.get('答'))) != v
            except (ValueError, ZeroDivisionError):
                異 = False
            if 異 and v in [Fraction(str(x)) for x in r.get('答們') or []]:
                異 = False
            if 異:
                原答, 原路 = (r.get('答'), r.get('路'))
                誰, 由 = _裁(q, v, r, z)
                if 誰 == '樹':
                    return _樹進主欄(r, z, v, 記, 由, 原答, 原路)
                if 誰 == '主':
                    記.update(裁='主', 理由=由)
                    if isinstance(r.get('步驟'), list):
                        r['步驟'].append(f"［造表線］樹算得 {z['值']}、主線算得 {原答}，兩邊不同；{由} → 主線的答留在主欄")
                    return r
                記.update(駁=True, 主線原答={'答': str(原答), '路': 原路})
                因 = f"造表線駁：樹算得 {z['值']}、主線（{原路}）算得 {原答}，兩邊對不起來"
                r.update(答=None, 欄='拒', 路=None, 拒因=因)
                if isinstance(r.get('步驟'), list):
                    r['步驟'].append('［造表線］' + 因 + ' → 不進主欄')
                if isinstance(r.get('標記'), list):
                    r['標記'].append('【造表線駁】')
        return r
    原欄, 原答, 原路 = (r.get('欄'), r.get('答'), r.get('路'))
    if 原欄 == '主' and 原答 is not None:
        try:
            同 = Fraction(str(原答)) == v
        except (ValueError, ZeroDivisionError):
            同 = False
        if not 同 and v in [Fraction(str(x)) for x in r.get('答們') or []]:
            同 = True
        if 同:
            記.update(採用=False, 理由='主線同值（佐證，不改答）')
            return r
        記['主線原答'] = {'答': str(原答), '路': 原路}
        誰, 由 = _裁(q, v, r, z) if os.environ.get('造表線_接主答_異', '駁') != '樹' else (None, '')
        if 誰 == '樹':
            return _樹進主欄(r, z, v, 記, 由, 原答, 原路)
        if 誰 == '主':
            記.update(裁='主', 採用=False, 理由=由)
            if isinstance(r.get('步驟'), list):
                r['步驟'].append(f"［造表線］樹算得 {z['值']}、主線算得 {原答}，兩邊不同；{由} → 主線的答留在主欄")
            return r
        if os.environ.get('造表線_接主答_異', '駁') != '樹':
            因 = f"造表線駁：樹算得 {z['值']}、主線（{原路}）算得 {原答}，兩邊對不起來"
            記.update(駁=True, 採用=False, 理由='這一族、兩邊答案不同 → 駁')
            r.update(答=None, 欄='拒', 路=None, 拒因=因)
            if isinstance(r.get('步驟'), list):
                r['步驟'].append('［造表線］' + 因 + ' → 不進主欄')
            if isinstance(r.get('標記'), list):
                r['標記'].append('【造表線駁】')
            return r
    if os.environ.get('造表線_接主答_比通報', '1') != '0' and 原欄 == '通報' and (原答 is not None):
        try:
            異通 = Fraction(str(原答)) != v
        except (ValueError, ZeroDivisionError):
            異通 = False
        if 異通:
            記.update(採用=False, 理由=f"主線通報的答（{原答}）跟樹（{z['值']}）不同 → 樹不進主欄", 主線原答={'答': str(原答), '路': 原路})
            if isinstance(r.get('步驟'), list):
                r['步驟'].append(f"［造表線］樹算得 {z['值']}、主線通報 {原答}，兩邊不同 → 樹的答不進主欄")
            return r
    缺 = _樹缺數(q, z) if _小二(q) else ''
    if not 缺 and os.environ.get('造表線_獨答再驗', '1') != '0':
        分沒用 = next((n for n in z.get('通報') or [] if '有數字沒用到' in str(n) and re.search('\\d+/\\d+|%', str(n))), None)
        問句 = re.split('(?<=[.!])\\s+', q.strip())[-1]
        本文 = q[:len(q) - len(問句)]
        m問 = re.search('(?i)\\bhow (?:many|much)\\b[^?]*?\\b(?:did|does|do)\\s+(?:the |a |an |his |her |their )?([a-z]+)\\s+([a-z]+)', 問句)
        問事件 = bool(m問) and m問.group(2).lower() not in ('have', 'own', 'hold', 'keep', 'need', 'get', 'still', 'now', 'left') and re.search(f'(?i)\\b{re.escape(m問.group(2)[:4])}', 本文) and re.search('(?i)\\b(?:contains?|has|have|had|holds?)\\s+\\d', 本文)
        if 分沒用:
            缺 = f'樹自報分數沒用到（{str(分沒用)[:60]}）'
        elif 問事件 and '問句/' not in str(記.get('簽名') or ''):
            缺 = '問句問事件量、樹答的是存量格'
        elif __import__('英文樣板_使用者規則一')._替人買己物(q.lower()):
            缺 = '有替別人買的（for his sister）或 of her own 另一筆，樹不分持有／所屬'
        elif os.environ.get('造表線_獨答數用完', '1') != '0' and (沒用 := _兩邊都沒用(q, r, z)):
            缺 = 沒用
    if 缺:
        記.update(採用=False, 理由=f'小二題形樹獨答驗算沒過：{缺}')
        if isinstance(r.get('步驟'), list):
            r['步驟'].append(f"［造表線］樹算得 {z['值']}，但{缺} → 小二題形驗算沒過，不進主欄")
        return r
    r.update(答=v, 欄='主', 路='造表線', 拒因='')
    記.update(採用=True, 理由='這一族先走樹' + ('；主線原答不同' if 記.get('主線原答') else '；主線原本沒有主答'))
    句 = f"［造表線］樹（造表2）寫表、因果模擬算得 {z['值']}（{記['簽名']}）→ 主答欄" + (f'；主線原答 {原答}（{原路}）不同，照檔位用樹的' if 記.get('主線原答') else '')
    if isinstance(r.get('步驟'), list):
        r['步驟'].append(句)
    if isinstance(r.get('標記'), list):
        r['標記'].append('【造表線】')
    if isinstance(r.get('各路'), dict):
        r['各路']['造表線'] = {'判': '答', '答': v, '步驟': [句] + [str(L) for L in str(z.get('表') or '').splitlines()][:40], '拒因': ''}
    return r
