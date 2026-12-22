# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '取部分句'

def _句型(鍵):
    import 每句出事實 as M
    return _表['句型'][鍵].replace('{分片}', M._分片.replace('(?P<f>', '(?:'))

def _圖形底(簿, 形詞, 屬詞):
    import 概念詞
    import 子表
    import 圖形
    所 = 概念詞.值表('量·圖形所求', '所求')
    求 = 所.get(屬詞)
    if 求 is None:
        return None
    表 = 子表.取(簿)
    們 = 表.查('圖形', None, 求)
    if 形詞:
        圖詞, _ = 圖形._圖形們()
        形 = 圖詞.get(形詞)
        們 = [r for r in 們 if 形 and r['實體鍵'][1] == 形.split('·')[-1]]
    return [(r['量號'], r['物號'], r['註']) for r in 們]

def _子類底(簿, 名詞):
    import 每句出事實 as M
    幹 = M._幹(名詞)
    號們 = [號 for 名, 號 in 簿.物.items() if len(str(名).split()) >= 2 and any((M._幹(w) == 幹 for w in str(名).split())) and (not str(名).startswith('not'))]
    格們 = []
    for f in 簿.事實:
        for x in f[3:]:
            if isinstance(x, str) and any((x.endswith('.' + 號) for 號 in 號們)) and (x not in [g for g, _, _ in 格們]):
                格們.append((x, x.rsplit('.', 1)[1], ''))
    return 格們

def _問型(謂: str):
    import 共用前處理
    虛 = set(_表['謂語虛詞'])
    實 = [共用前處理.原形(w) for w in 謂.lower().split() if w not in 虛]
    if not 實:
        return None
    return ''.join((f'(?=.*\\b{re.escape(w)}\\w*\\b)' for w in 實))

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    s = 句.strip()
    s = s[:1].lower() + s[1:]
    m = re.match(_句型('取部分'), s)
    if not m:
        mu = re.match(_表['句型']['不定部分'], s)
        if mu and _不定部分改屬性(讀者.簿, mu['底'], mu['謂'], (getattr(讀者, '句們', None) or [])[:句號]):
            return f'【規則守門】「{句.strip()[:60]}」沒說改了多少（不猜）'
        return '不歸'
    p = M._分值(m['q'].lower())
    if p is None:
        return '不歸'
    簿 = 讀者.簿
    底字 = m['底']
    ma = re.match(_表['句型']['屬性回指'], 底字)
    mn = re.match(_表['句型']['名詞回指'], 底字)
    候 = None
    if ma:
        候 = _圖形底(簿, ma['形'], ma['屬'])
        if 候 is not None and (not 候):
            return f'【規則守門】「{底字}」是圖形屬性，簿上沒有對得上的圖形量（不猜）'
        if 候 is not None and len(候) >= 2:
            return f'【規則守門】「{底字}」可指 {len(候)} 個圖形量，指誰不明'
    if 候 is None and mn:
        候 = _子類底(簿, mn['名'])
        if len(候) >= 2:
            return f"【規則守門】「{底字}」可指 {'、'.join((g for g, _, _ in 候))}，指誰不明"
    if not 候:
        return '不歸'
    底, 物, _ = 候[0]
    屬 = _屬性事件(m['謂'])
    if 屬:
        return _讀屬性部分(讀者, 句號, 句, m, 底, 物, ma['屬'] if ma else mn['名'], 屬)
    型 = _問型(m['謂'])
    if 型 is None:
        return '不歸'
    if mn and (not ma):
        型 += f"(?=.*\\b{re.escape(M._幹(mn['名']))}\\w*\\b)"
        問 = (getattr(讀者, '句們', None) or [''])[-1]
        if not re.search(_表['問頭'] + 型, 問, re.I):
            return '不歸'
    t = getattr(讀者, 't', 0)
    部 = 簿.新量名('部分')
    餘 = 簿.新量名('其餘')
    簿.量名[部] = 簿.量名[餘] = None
    ID = f'PT{句號}'
    簿.事實.append(('比較', ID, t, 部, 底, 物, '倍', Fraction(p)))
    簿.事實.append(('加總', ID + 'r', t, 底, [部, 餘]))
    簿.行角色[ID] = f'''角色=取部分 句{句號} "{m['q']}"'''
    簿.行角色[ID + 'r'] = f'角色=取部分其餘 句{句號}'
    教材.註(簿, ID, _名)
    教材.註(簿, ID + 'r', _名)
    for x in M._數們(句)[:1]:
        簿.數格[句號, x[0]] = {'格': f'比較@t{t}', '值': x[2], '文': x[3], '主': 底, '物': 物, '角色': '分子'}
    否 = _表['否定詞']
    頭 = _表['問頭']
    既有 = list(getattr(讀者, '教材問標', None) or [])
    讀者.教材問標 = 既有 + [{'_比例鍵': f'取部分餘{句號}', '問型': [f'{頭}(?=.*(?:{否})){型}'], '量': 餘}, {'_比例鍵': f'取部分{句號}', '問型': [f'{頭}(?!.*(?:{否})){型}'], '量': 部}]
    return None

def _屬性事件(謂: str):
    import 共用前處理
    m = re.fullmatch(_表['屬性謂語'], 謂.strip())
    if not m:
        return None
    動 = 共用前處理.原形(m['動'])
    類 = _表['改屬性動詞'].get(動)
    if not 類:
        return None
    return (類, 動, m['值'])
_修飾全集快 = None

def _修飾全集():
    global _修飾全集快
    if _修飾全集快 is None:
        import 每句出事實 as M
        p = Path(M.__file__).resolve().parent / '英文階梯' / '概念表_分' / '集合類型.jsonl'
        _修飾全集快 = set()
        for l in p.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                if d.get('組別') == '屬性修飾詞':
                    _修飾全集快 |= set(d['詞形'])
    return _修飾全集快

def _讀屬性部分(讀者, 句號, 句, m, 底, 物, 底詞, 屬):
    import 教材
    import 子表
    import 每句出事實 as M
    類, 動, 值 = 屬
    p = M._分值(m['q'].lower())
    簿 = 讀者.簿
    表 = 子表.取(簿)
    t = getattr(讀者, 't', 0)
    鍵 = ('底', 底)
    if not 表.查('屬性部分', 鍵):
        已, 未 = (簿.新量名('已' + 動), 簿.新量名('未' + 動))
        簿.量名[已] = 簿.量名[未] = None
        表.記('屬性部分', 鍵, '#已', 已, 句號, 物號=物, 註=動)
        表.記('屬性部分', 鍵, '#未', 未, 句號, 物號=物, 註=動)
        讀者.待收尾 = list(getattr(讀者, '待收尾', None) or []) + [(_名, {'底': 底, 't': t})]
    部 = 簿.新量名(值 or '部分')
    餘 = 簿.新量名('非' + (值 or '部分'))
    簿.量名[部] = 簿.量名[餘] = None
    表.記('屬性部分', 鍵, 值 or '', 部, 句號, 物號=物, 註=f'{動}|{餘}')
    ID = f'PT{句號}'
    簿.事實.append(('比較', ID, t, 部, 底, 物, '倍', Fraction(p)))
    簿.事實.append(('加總', ID + 'r', t, 底, [部, 餘]))
    簿.行角色[ID] = f'''角色=改屬性部分 句{句號} "{m['q']}" {類}={值 or '?'}'''
    簿.行角色[ID + 'r'] = f'角色=改屬性其餘 句{句號}'
    教材.註(簿, ID, _名)
    教材.註(簿, ID + 'r', _名)
    for x in M._數們(句)[:1]:
        簿.數格[句號, x[0]] = {'格': f'比較@t{t}', '值': x[2], '文': x[3], '主': 底, '物': 物, '角色': '分子'}
    中心 = {底詞} | set(_表['部分中心詞'])
    鍵名 = f'取部分屬{底}'
    讀者.教材問標 = [x for x in getattr(讀者, '教材問標', None) or [] if x.get('_比例鍵') != 鍵名] + [{'_比例鍵': 鍵名, '選': lambda q, _簿=簿, _鍵=鍵, _中=中心: _屬性問(_簿, _鍵, _中, q)}]
    return None

def _屬性問(簿, 鍵, 中心, q: str):
    import 共用前處理
    import 子表
    import 指稱連回
    if not re.search(_表['問頭'], q):
        return None
    原 = [w.lower() for w in re.findall("[A-Za-z']+", q)]
    rs = 子表.取(簿).查('屬性部分', 鍵)
    動們 = {r['註'].split('|')[0] for r in rs}
    詞, 否 = (set(), bool(re.search(_表['否定詞'], q, re.I)))
    for w in 原:
        for 動 in 動們:
            if w.startswith('un') and 共用前處理.原形(w[2:]) == 動:
                w, 否 = (w[2:], True)
        詞 |= {w, 共用前處理.原形(w)}
    份 = {r['量號']: {r['屬性']} for r in rs if not r['屬性'].startswith('#') and r['屬性']}
    已 = next((r['量號'] for r in rs if r['屬性'] == '#已'))
    未 = next((r['量號'] for r in rs if r['屬性'] == '#未'))
    候 = dict(份)
    候[已] = set(動們)
    選 = 指稱連回.中心詞選(詞, 中心, 候, _修飾全集())
    if 選 is None:
        return None
    if len(選) >= 2 and 已 in 選:
        選 = [x for x in 選 if x != 已]
    if len(選) != 1:
        return f"【規則守門】問句說的部分對不上或可指 {len(選)} 份（{'、'.join(選) or '無'}），不猜"
    x = 選[0]
    if not 否:
        return ('量', x)
    if x == 已:
        return ('量', 未)
    餘 = next((r['註'].split('|')[1] for r in rs if r['量號'] == x))
    return ('量', 餘)

def 收尾(讀者, 項):
    import 子表
    簿 = 讀者.簿
    rs = 子表.取(簿).查('屬性部分', ('底', 項['底']))
    份 = [r['量號'] for r in rs if not r['屬性'].startswith('#')]
    已 = next((r['量號'] for r in rs if r['屬性'] == '#已'))
    未 = next((r['量號'] for r in rs if r['屬性'] == '#未'))
    ID = f'PA{len(簿.事實)}'
    簿.事實.append(('加總', ID, 項['t'], 已, 份))
    簿.事實.append(('加總', ID + 'u', 項['t'], 項['底'], [已, 未]))
    簿.行角色[ID] = '角色=已改屬性合計'
    簿.行角色[ID + 'u'] = '角色=未改屬性其餘'
    return None

def _不定部分改屬性(簿, 底字, 謂, 前句=None):
    import 子表
    import 圖形
    頭 = re.split(',|\\band\\b|\\bbut\\b', 謂)[0].strip()
    詞 = set(re.findall('[a-z]+', 頭))
    if not (_屬性事件(頭) or 詞 & _修飾全集()):
        return False
    ma = re.match(_表['句型']['屬性回指'], 底字)
    if ma and _圖形底(簿, ma['形'], ma['屬']) is not None:
        return True
    圖詞, _ = 圖形._圖形們()
    mn = re.match('^the ([a-z]+)$', 底字)
    if 子表.取(簿).查('圖形') and (底字 == 'it' or bool(mn and mn[1] in 圖詞)):
        return True
    形們 = [mn[1]] if mn and mn[1] in 圖詞 else list(圖詞) if 底字 == 'it' else []
    前文 = ' '.join(前句 or [])
    return any((re.search(f'(?i)\\b(?:a|an|the) {re.escape(w)}\\b', 前文) for w in 形們))
