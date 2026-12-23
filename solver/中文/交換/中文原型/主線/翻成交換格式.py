# -*- coding: utf-8 -*-
import importlib.util
import os
import re
import sys
_夾 = os.path.dirname(os.path.abspath(__file__))
_語法夾 = os.path.normpath(os.path.join(_夾, '..', '..', '..', '專案', '手搓算術', '語法模組'))
宣告 = '核心 v3 ＋ 借還 ＋ 若'
寫帳 = True

def _位置模組():
    if '位置' in sys.modules:
        return sys.modules['位置']
    規 = importlib.util.spec_from_file_location('位置', os.path.join(_夾, '位置.py'))
    模 = importlib.util.module_from_spec(規)
    sys.modules['位置'] = 模
    規.loader.exec_module(模)
    return 模
_格 = re.compile("'([^']*)'")
_括 = re.compile('^(.*?)（(.*)）$')

def _拆(行):
    return _格.findall(行)

def _內(格):
    m = _括.match(格)
    return (m[1], m[2]) if m else (格, '')

def _數(文):
    m = re.match('(-?[0-9]+(?:\\.[0-9]+)?(?:/[0-9]+)?)(.*)$', 文)
    return (m[1], m[2]) if m else (None, 文)

def _欄(格們, *頭):
    for 格 in 格們:
        k, v = _內(格)
        if k in 頭:
            return v
    return None

def _持有者(格們):
    for 格 in 格們:
        k, v = _內(格)
        if k in ('人', '人集合'):
            return ('人', v)
        if k == '位置':
            return ('處', v)
    return (None, None)

class _簿:

    def __init__(self):
        self.人, self.物, self.處 = ({}, {}, {})

    def 人號(self, 名):
        if 名 in ('外界', '外', ''):
            return '外'
        if 名 not in self.人:
            序, 變 = (len(self.人) + 1, '')
            while 序:
                序, 餘 = divmod(序 - 1, 26)
                變 = chr(ord('A') + 餘) + 變
            self.人[名] = f'人集合{變}'
        return self.人[名]

    def 物號(self, 名):
        self.物.setdefault(名, f'物{len(self.物) + 1}')
        return self.物[名]

    def 處號(self, 名):
        if 名 in ('外界', '外', ''):
            return '外'
        if 名.endswith('.隨身'):
            return self.人號(名[:-3]) + '.隨身'
        self.處.setdefault(名, f"處{chr(ord('A') + len(self.處))}")
        return self.處[名]

    def 號(self, 種, 名):
        return self.處號(名) if 種 == '處' else self.人號(名)
_說明頭 = ('答案', '給出者無已知存量，當外部來源', '錢帳缺起始存量，金額先記待扣', '思考迴圈', '包裝規格', '單價', '花費', '找回', '推得', '帶入', '猜', '認知', '數來源', '關係與常識', '因果模擬推導', '答案來源', '人物群', '查表補槽', '問句鎖定', '子類合計')
_初始頭 = {'初始存量': '明寫', '初始位置存量': '明寫', '推得初始存量': '概念推理', '聯立推得初始存量': '概念推理', '預設初始存量': '預設'}
_集合跳過頭 = ('集合題', '數來源', '關係與常識', '因果模擬推導', '答案來源', '答案')

def 問事件集(問):
    return set((問 or {}).get('事件們', []))

def _去空白(文):
    return _位置模組().去數字空白(文)

def _每量註():
    try:
        return dict(_位置模組().吸附().每量註)
    except Exception:
        return {}

def _翻集合(題, 內部結果):
    集合們, 集名序 = ({}, [])
    物名 = '人'
    量們, 率們, 關係們, 未交, 附註 = ([], [], [], [], [])
    問 = None
    for 行 in 內部結果.splitlines():
        if not 行.startswith("'"):
            continue
        格 = _拆(行)
        if not 格:
            continue
        頭 = 格[0]
        if 頭 in _集合跳過頭 or 頭.startswith('原文'):
            continue
        if 頭 == '集合物':
            物名 = _欄(格, '名稱') or 物名
        elif 頭 == '集合':
            代號, 名, 類 = (_欄(格, '代號'), _欄(格, '名稱'), _欄(格, '類') or '一般')
            if not 代號 or not 名:
                未交.append((頭, f'集合缺欄：{行.strip()[:60]}'))
                continue
            if 代號 not in 集合們:
                集名序.append(代號)
            集合們[代號] = (名, 類)
        elif 頭 == '集合量':
            集, 物, 數, 代, 源 = (_欄(格, '集合'), _欄(格, '物') or 物名, _欄(格, '數量'), _欄(格, '代數'), _欄(格, '源') or '題目')
            if not 集 or not 代 or 數 is None:
                未交.append((頭, f'集合量缺欄：{行.strip()[:60]}'))
                continue
            量們.append((代, 集, 物, 數, 源))
        elif 頭 == '集合率':
            率們.append({'總': _欄(格, '總'), '底': _欄(格, '底'), '底名': _欄(格, '底名') or '份數', '底值': _欄(格, '底值'), '每': _欄(格, '每'), '每名': _欄(格, '每名') or '每份量', '每值': _欄(格, '每值'), '母': _欄(格, '母'), '子類': _欄(格, '子類'), '物': _欄(格, '物') or '人次', '源': _欄(格, '源') or '題目'})
        elif 頭 == '集合關係':
            關係們.append({'關係': _欄(格, '關係'), '甲': _欄(格, '甲'), '乙': _欄(格, '乙'), '母': _欄(格, '母'), '結果': _欄(格, '結果'), '部分': _欄(格, '部分'), '代數': _欄(格, '代數'), '數量': _欄(格, '數量'), '源': _欄(格, '源') or '題目', '規則': _欄(格, '規則') or ''})
        elif 頭 == '所求集合':
            問 = {'式': _欄(格, '式'), '單位': _欄(格, '單位') or '人', '種': _欄(格, '種') or ''}
        else:
            未交.append((頭, f'集合題認不得的行：{行.strip()[:60]}'))
    行們, 表行, 附表 = ([], [], {})

    def 集名(代號):
        return 集合們[代號][0] if 代號 in 集合們 else str(代號)
    if 率們:
        表行.extend(('名 物1 = 人次 ; 可數 不可分', '名 物2 = 學生 ; 可數 不可分'))
        行們.extend(('(名 物1 人次 (可數 不可分))', '(名 物2 學生 (可數 不可分))'))
    else:
        表行.append(f'名 物1 = {物名} ; 可數 不可分')
        行們.append(f'(名 物1 {物名} (可數 不可分))')
    物鍵 = '物1'
    for 代號 in 集名序:
        名, _ = 集合們[代號]
        行們.append(f'(名 {代號} {名} (群))')
        表行.append(f'名 {代號} = {名} ; 群')
    for i, (代, 集, _, 數, 源) in enumerate(量們, 1):
        if 數 == '未知':
            continue
        行們.extend((f'(量 {代} {數})', f'(量 E0.{i} t0 {集} {物鍵} {代})'))
        表行.extend((f'量 {代} = {數} ; 源={源}', f't0 量({集}, {物鍵}, {代})'))
        附表[f'E0.{i}'] = f'(源 {源} 集合量 _)'
        附表[f'數：{代}'] = f'{集名(集)}（{數}）＝{源}'
    for i, rt in enumerate(率們, 1):
        底, 每, 總 = (rt['底'], rt['每'], rt['總'])
        行們.extend((f"(量 {底} {rt['底值']})", f"(量 {每} {rt['每值']})", f'(量 {總} ?)', f'(率 R率{i} t0 {總} {底} {物鍵} {每})'))
        表行.extend((f"量 {底} = {rt['底值']} ; 源={rt['源']}", f"量 {每} = {rt['每值']} ; 源={rt['源']}", f'量 {總} = ? ; 可數不可分', f't0 率({總}, {底}, {物鍵}, {每})'))
        附表[f'R率{i}'] = f"(源 {rt['源']} 率 _)"
        附表[f'數：{底}'] = f"{rt['底名']}（{rt['底值']}）＝{rt['源']}"
        附表[f'數：{每}'] = f"{rt['每名']}（{rt['每值']}）＝{rt['源']}"
    for r_idx, rel in enumerate(關係們, 1):
        rid = f'R{r_idx}'
        種, 源, 規則 = (rel['關係'], rel['源'], rel['規則'])
        源註 = f'{源}：{規則}' if 規則 else 源
        if 種 in ('子集', '成員'):
            甲, 乙 = (rel['甲'], rel['乙'])
            行們.append(f'({種} {rid} {甲} {乙})')
            表行.append(f'# 關係 {種}({甲}, {乙}) [源={源註}]')
            附表[rid] = f"(源 {源} {種} {規則 or '_'})"
            附表[f'關：{rid}'] = f'{種}（{集名(甲)}, {集名(乙)}）〔源＝{源註}〕'
        elif 種 == '補集':
            甲, 乙, 母 = (rel['甲'], rel['乙'], rel['母'])
            行們.extend((f'(補集 {rid} {甲} {乙} {母})', f'(加總 {rid}_sum t0 {母}.{物鍵} (部 {乙}.{物鍵} {甲}.{物鍵}))'))
            表行.extend((f'# 關係 補集({甲}, {乙}, {母}) [源={源註}]', f't0 加總({母}.{物鍵}, {乙}.{物鍵}, {甲}.{物鍵})'))
            附表[rid] = f'(源 {源} 補集 _)'
            附表[f'關：{rid}'] = f'補集（{集名(甲)}, {集名(乙)}, {集名(母)}）〔源＝{源註}〕'
        elif 種 == '互斥':
            甲, 乙, d代 = (rel['甲'], rel['乙'], rel['代數'])
            行們.append(f'(互斥 {rid} {甲} {乙})')
            表行.append(f'# 關係 互斥({甲}, {乙}) [源={源註}]')
            附表[rid] = f"(源 {源} 互斥 {規則 or '_'})"
            附表[f'關：{rid}'] = f'互斥（{集名(甲)}, {集名(乙)}）〔源＝{源註}〕'
            if d代:
                行們.append(f'(量 {d代} 0)')
                表行.append(f'量 {d代} = 0 ; 源={源註}')
                名標籤 = '重疊人次' if 甲 == 乙 else '重疊人數'
                附表[f'數：{d代}'] = f'{名標籤}（0）＝{源}' + (f'（{規則}）' if 規則 else '')
        elif 種 == '可兼':
            甲, 乙, d代 = (rel['甲'], rel['乙'], rel['代數'])
            行們.append(f'(可兼 {rid} {甲} {乙})')
            表行.append(f'# 關係 可兼({甲}, {乙}) [源={源註}]')
            if d代:
                表行.append(f"量 {d代} = ? ; {規則 or '可兼，重疊人數未知'}")
            if 規則:
                附註.append(規則)
            附表[rid] = f"(源 {源} 可兼 {規則 or '_'})"
            附表[f'關：{rid}'] = f'可兼（{集名(甲)}, {集名(乙)}）〔源＝{源註}〕'
        elif 種 == '交集':
            結果, 甲, 乙, 數, j代 = (rel['結果'], rel['甲'], rel['乙'], rel['數量'], rel['代數'])
            行們.extend((f'(交集 {rid} {結果} {甲} {乙})', f'(子集 {rid}a {結果} {甲})', f'(子集 {rid}b {結果} {乙})'))
            if 數 is not None and 數 != '未知':
                行們.append(f'(量 {j代} {數})')
                表行.extend((f'量 {j代} = {數} ; 源={源註}', f't0 量({結果}, {物鍵}, {j代})', f'量 {甲}_純 = ? ; 可數不可分', f'量 {乙}_純 = ? ; 可數不可分', f't0 加總({甲}.{物鍵}, {甲}_純, {結果}.{物鍵})', f't0 加總({乙}.{物鍵}, {乙}_純, {結果}.{物鍵})', f'# 關係 交集({結果}, {甲}, {乙}) = {數} [源={源註}]'))
                附表[f'數：{j代}'] = f'重疊（{數}）＝{源}'
                附表[f'關：{rid}'] = f'交集（{集名(甲)}, {集名(乙)}, {數}）〔源＝{源註}〕'
            else:
                行們.append(f'(量 {j代} ?)')
                表行.extend((f'量 {j代} = ? ; 缺互斥或重疊人數', f'# 關係 交集({結果}, {甲}, {乙}) = ? [源={源註}]'))
                附註.append('缺少互斥或重疊人數')
                附表[f'關：{rid}'] = f'交集（{集名(甲)}, {集名(乙)}, 未知）〔源＝{源註}〕'
        elif 種 == '聯集':
            結果, j代 = (rel['結果'], rel['代數'])
            部們 = [x for x in (rel['部分'] or '').split('、') if x] or [rel['甲'], rel['乙']]
            行們.append(f"(聯集 {rid} {結果} {' '.join(部們)})")
            for idx_p, p in enumerate(部們):
                行們.append(f'(子集 {rid}_{idx_p} {p} {結果})')
            式項 = [f'{p}.{物鍵}' for p in 部們] + ([f'-{j代}'] if j代 else [])
            行們.append(f"(加總 {rid}_u t0 {結果}.{物鍵} (部 {' '.join(式項)}))")
            表行.extend((f"# 關係 聯集({結果}, {', '.join(部們)}) [源={源註}]", f"t0 加總({結果}.{物鍵}, {', '.join(式項)})"))
            附表[f'關：{rid}'] = f"聯集（{集名(結果)}, {'、'.join((集名(p) for p in 部們))}）〔源＝{源註}〕"
        elif 種 == '涵蓋':
            母, 部分, 數, r代 = (rel['母'], rel['部分'], rel['數量'], rel['代數'])
            行們.append(f'(涵蓋 {rid} {母} {部分})')
            表行.append(f'# 關係 涵蓋({母}, {部分}) [源={源註}]')
            if not 率們:
                if 數 is not None and 數 != '未知':
                    行們.append(f'(量 {r代} {數})')
                    表行.append(f'量 {r代} = {數} ; 源={源註}')
                else:
                    行們.append(f'(量 {r代} ?)')
                    表行.append(f'量 {r代} = ? ; 缺涵蓋條件')
                    附註.append('只知隸屬，缺少涵蓋條件')
                行們.append(f'(加總 {rid}_c t0 {母}.{物鍵} (部 {部分}.{物鍵} {r代}))')
                表行.append(f't0 加總({母}.{物鍵}, {部分}.{物鍵}, {r代})')
            附表[f'關：{rid}'] = f'涵蓋（{集名(母)}, {集名(部分)}）〔源＝{源註}〕'
        elif 種 == '去重總數':
            母, 總, d代 = (rel['母'], rel['甲'], rel['代數'])
            行們.append(f'(加總 {rid}_dedup t0 {母}.物2 (部 {總} -{d代}))')
            表行.append(f't0 加總({母}.物2, {總}, -{d代})')
        else:
            未交.append((種 or '集合關係', f'認不得的集合關係：{種}'))
    if 問 and 問.get('式'):
        行們.append(f"(問 {問['式']})")
        表行.append(f"問 {問['式']}")
    else:
        未交.append(('問', '集合題沒有所求行'))
    if 附註:
        附表['補'] = ' ／ '.join(附註)
    return {'行們': 行們, '附表': 附表, '表': '\n'.join(表行), '宣告': 宣告, '未交': 未交, '模擬缺口': [], '長寫': []}

def 翻成交換格式(題, 內部結果):
    if 內部結果 and "'集合題'" in 內部結果.splitlines():
        return _翻集合(題, 內部結果)
    簿, 未交, 附註 = (_簿(), [], [])
    量們 = []
    事件們, 序們 = ({}, [])
    比較們 = []
    花費們 = []
    每量註 = _每量註()
    每量事件, 已配原文 = ({}, set())
    迴圈們 = []
    問 = None
    所求時點 = None
    多字單位集 = set(getattr(_位置模組(), '多字單位', ()))
    可分物 = {'金錢'}
    常識們, 換算路徑表, 已錄常識代號 = ([], {}, set())
    題數錄 = []
    查表錄, 子類合計錄 = ([], [])

    def _編換算量(量文, 說明='', *, 記題數=True):
        段們 = [s.strip() for s in str(量文).split('+') if s.strip()]
        if not 段們:
            return (None, '', set())
        if len(段們) == 1 and 段們[0] not in 換算路徑表 and (not any((True for s in 段們 if '+' in str(量文)))):
            數, 單 = _數(段們[0])
            if 數 is None:
                return (None, 單, set())
            步們 = 換算路徑表.get(單)
            if 記題數:
                題數錄.append((str(數), 單, 說明))
            if not 步們:
                return (數, 單, {單} if 單 else set())
            式 = str(數)
            for k, _, 運算, _ in 步們:
                式 += f"{('×' if 運算 == '*' else '÷')}{k}"
            return (('式', 式), 單, {單})
        項式們, 單位集, 尾單, 有換算 = ([], set(), '', False)
        for 段 in 段們:
            數, 單 = _數(段)
            if 數 is None:
                return (None, 單, set())
            單位集.add(單)
            尾單 = 單
            if 記題數:
                題數錄.append((str(數), 單, 說明))
            步們 = 換算路徑表.get(單)
            if 步們:
                有換算 = True
                式 = str(數)
                for k, _, 運算, _ in 步們:
                    式 += f"{('×' if 運算 == '*' else '÷')}{k}"
                項式們.append(式)
            else:
                項式們.append(str(數))
        if not 有換算 and len(項式們) == 1:
            return (項式們[0], 尾單, 單位集)
        return (('式', ' + '.join(項式們)), 尾單, 單位集)
    for 行 in 內部結果.splitlines():
        if not 行.startswith("'"):
            continue
        格 = _拆(行)
        if not 格:
            continue
        頭 = 格[0]
        虛 = re.match('虛擬帳（(.*)）', 頭)
        if 頭 == '常識換算':
            原單 = _欄(格, '原單位')
            目標單 = _欄(格, '目標單位')
            代號 = _欄(格, '代號')
            倍數 = _欄(格, '倍數')
            運算 = _欄(格, '運算') or '*'
            規則 = _欄(格, '規則') or ''
            if 原單 and 代號 and 倍數:
                換算路徑表.setdefault(原單, []).append((代號, 倍數, 運算, 規則))
                if 代號 not in 已錄常識代號:
                    已錄常識代號.add(代號)
                    常識們.append({'原單位': 原單, '目標單位': 目標單, '代號': 代號, '倍數': 倍數, '運算': 運算, '規則': 規則})
        elif 頭 in _初始頭 and len(格) >= 3:
            種, 名 = _持有者(格[1:])
            量文 = _欄(格, '數量') or ''
            物 = _欄(格, '物體', '物體集合')
            量, 單, 單位集 = _編換算量(量文, f"{名} {物 or ''}".strip(), 記題數=_初始頭[頭] != '預設')
            if 單位集 & 多字單位集 or 單 in 多字單位集:
                可分物.add(物)
            if 種 is None or 量 is None or 物 is None:
                未交.append((頭, f'初始量缺欄：{行.strip()[:60]}'))
            elif '各自' in 格 and '、' in 名:
                for 成員 in 名.split('、'):
                    量們.append((種, 成員, 物, 量, _初始頭[頭]))
            else:
                量們.append((種, 名, 物, 量, _初始頭[頭]))
        elif 頭.startswith('事件E') or 虛:
            E = 頭 if not 虛 else f'虛{len(序們)}'
            事 = 事件們.setdefault(E, {'增': [], '減': [], '移動': None, '標': None, '世界': 虛[1] if 虛 else ''})
            if E not in 序們:
                序們.append(E)
            種 = 格[1] if len(格) > 1 else ''
            if (m := re.fullmatch('(物品|金錢|位置存量)(增加|減少)', 種)):
                持種, 名 = _持有者(格[2:])
                量文 = _欄(格, '數量') or ''
                物 = _欄(格, '物體', '物體集合')
                單位集 = set()
                if 量文.startswith('引：'):
                    量部, _, 單 = 量文.removeprefix('引：').partition('｜')
                    量 = ('引', 量部)
                else:
                    量, 單, 單位集 = _編換算量(量文, f"{名} {物 or '金錢'}".strip())
                if 單位集 & 多字單位集 or 單 in 多字單位集:
                    可分物.add(物 or '金錢')
                if 持種 is None or 量 is None:
                    未交.append((種, f'帳變化缺欄：{行.strip()[:60]}'))
                else:
                    事['增' if m[2] == '增加' else '減'].append((持種, 名, 物 or '金錢', 量))
            elif 種 == '移動' and len(格) >= 4:
                事['移動'] = (_內(格[2])[1], _內(格[3])[1])
            elif 種 == '標' and len(格) >= 3:
                事['標'] = 格[2]
            elif 虛 and 種 == '轉移':
                來, 去, 量, 物 = (_欄(格, '來源'), _欄(格, '去向'), _數(_欄(格, '數量') or '')[0], _欄(格, '物體', '物體集合'))
                if None in (來, 去, 量, 物):
                    未交.append(('若', f'虛擬帳轉移缺欄：{行.strip()[:60]}'))
                else:
                    (事['減'].append(('人', 來, 物, 量)), 事['增'].append(('人', 去, 物, 量)))
            elif 種 in ('轉移', '時間點', '給方', '收方') or 虛:
                pass
            else:
                未交.append((種 or '事件行', f'認不得的事件行：{行.strip()[:60]}'))
        elif 頭 in ('初始比較', '現時比較') and len(格) >= 5:
            人們 = [_內(x)[1] for x in 格 if _內(x)[0] == '人集合']
            物 = _欄(格[2:], '物體集合', '物體')
            if 格[1] == '比較差' and len(人們) == 2 and (格[3] in ('多', '少')):
                差 = _數(_欄(格, '數量') or '')[0]
                比較們.append(('起' if 頭 == '初始比較' else '末', 人們[0], 人們[1], 物, f"差 {('' if 格[3] == '多' else '-')}{差}"))
            elif 格[1] == '倍數' and len(人們) == 2:
                比較們.append(('起' if 頭 == '初始比較' else '末', 人們[0], 人們[1], 物, f"倍 {_欄(格[2:], '倍數')}"))
            else:
                未交.append((頭, f'比較寫法認不得：{行.strip()[:60]}'))
        elif 頭 == '所求' and len(格) >= 2:
            if 格[1] in ('新時間點', '起始時點') and len(格) >= 4:
                種, 名 = _持有者(格[2:3])
                問 = {'種': 種, '名': 名, '物': _欄(格[3:], '物體集合', '物體'), '時': '起' if 格[1] == '起始時點' else None}
            elif 格[1] == '總量合計' and len(格) >= 6:
                種, 名 = _持有者(格[3:4])
                目標單 = 格[4]
                物們 = [w for w in (_欄(格[5:], '物體集合', '物體') or '').split('、') if w]
                項目對文 = _欄(格[5:], '項目對') or ''
                項目對 = [tuple(x.split(':', 1)) for x in 項目對文.split('、') if ':' in x]
                問 = {'種': 種, '名': 名, '物們': 物們, '項目對': 項目對, '物': 物們[0] if 物們 else 項目對[0][1] if 項目對 else None, '目標單位': 目標單, '時': '起' if 格[2] == '起始時點' else None, '總量合計': True}
            elif 格[1] == '平均每份' and len(格) >= 7:
                人數 = int(格[3])
                目標單 = 格[4]
                物們 = [w for w in (_欄(格[5:], '物體集合', '物體') or '').split('、') if w]
                項目對文 = _欄(格[5:], '項目對') or ''
                項目對 = [tuple(x.split(':', 1)) for x in 項目對文.split('、') if ':' in x]
                種, 名 = _持有者(格[5:6]) if not 項目對 else ('人', 項目對[0][0])
                問 = {'種': 種 or '人', '名': 名 or '整體', '物們': 物們, '項目對': 項目對, '物': 物們[0] if 物們 else 項目對[0][1] if 項目對 else None, '目標單位': 目標單, '人數': 人數, '時': '起' if 格[2] == '起始時點' else None, '平均每份': True}
            elif 格[1] == '槽差' and len(格) >= 6:
                方向 = 格[3]
                甲文 = _欄(格[4:], '甲') or ''
                乙文 = _欄(格[4:], '乙') or ''
                甲項 = [tuple(x.split(':', 1)) for x in 甲文.split('、') if ':' in x]
                乙項 = [tuple(x.split(':', 1)) for x in 乙文.split('、') if ':' in x]
                問 = {'種': '人', '名': '', '物': 甲項[0][1] if 甲項 else '', '槽差': True, '方向': 方向, '甲項': 甲項, '乙項': 乙項, '時': '起' if 格[2] == '起始時點' else None}
            elif 格[1] == '事件量' and len(格) >= 6:
                問 = {'種': '人', '名': _內(格[2])[1], '物': _內(格[5])[1], '時': None, '事件們': [x for x in 格[6:] if x.startswith('事件E')]}
            elif 格[1] == '花費合計' and len(格) >= 3:
                問 = {'種': '人', '名': _內(格[2])[1], '物': '金錢', '時': None, '花費': True}
            elif 格[1] == '時間點' and 問 is not None and (len(格) >= 3):
                問['時'] = 問['時'] or 格[2]
            elif 格[1] == '與起始比較' and 問 is not None and (len(格) >= 4) and (格[3] in ('多', '少')):
                問['比原本'] = 格[3]
            else:
                未交.append(('問', f'所求寫法認不得：{行.strip()[:60]}'))
        elif 頭 == '所求比較' and len(格) >= 8 and (格[2] == '比較差') and (格[4] in ('多', '少')):
            _, 甲 = _內(格[3])
            _, 乙 = _內(格[5])
            物 = _欄(格[6:], '物體集合', '物體')
            if 甲 and 乙 and 物:
                問 = {'種': '人', '名': '', '物': 物, '槽差': True, '方向': '甲減乙' if 格[4] == '多' else '乙減甲', '甲項': [(甲, 物)], '乙項': [(乙, 物)], '時': '起' if 格[1] == '起始時點' else None}
            else:
                未交.append(('問', f'所求比較缺欄：{行.strip()[:60]}'))
        elif 頭 == '所求時點' and len(格) >= 2:
            if (m := re.fullmatch('第([0-9]+)件事之後', 格[1])):
                所求時點 = int(m[1])
            else:
                未交.append(('所求時點', f'所求時點寫法認不得：{行.strip()[:60]}'))
        elif 頭 == '推得' and len(格) >= 2 and 格[1].startswith('淨變化'):
            未交.append(('問', '比原本：起始量沒寫（占位算淨變化），起始量不能當事實交'))
        elif 頭 == '花費' and (人 := _欄(格, '人')) and (量 := _數(_欄(格, '數量') or '')[0]):
            花費們.append((人, 量))
            附註.append(' '.join(格))
        elif 頭 == '思考迴圈' and (工具 := _欄(格, '工具')):
            區 = re.fullmatch('區間 ([0-9]+)-([0-9]+)', _欄(格, '原句') or '')
            if 工具 in ('率乘·求總', '率乘·求底') and 區:
                迴圈們.append({'工具': 工具, '文': 題[int(區[1]):int(區[2])], '算出': _數(_欄(格, '算出') or '')[0], '總量': _數(_欄(格, '總量') or '')[0], '行': 行.strip()})
            else:
                未交.append((f'思考迴圈·{工具}', f'工具算出的量交換格式沒有對應事實：{行.strip()[:60]}'))
        elif 頭.startswith('原文') and (文 := re.sub("^'[^']*'\\s*", '', 行).strip()) in 每量註:
            for E in 序們:
                if E not in 已配原文:
                    每量事件[E] = 每量註[文]
                    已配原文.add(E)
        elif 頭 == '查表補槽':
            查表錄.append('｜'.join(格[1:]))
            附註.append(' '.join(格))
        elif 頭 == '子類合計':
            種, 名 = _持有者(格[1:2])
            物 = _欄(格, '物體', '物體集合')
            量文 = _欄(格, '數量') or ''
            含 = [x for x in (_欄(格, '包含') or '').split('、') if x]
            量, _, _ = _編換算量(量文, f"{名} {物 or ''}".strip(), 記題數=False)
            if 種 and 名 and 物 and (量 is not None):
                子類合計錄.append((種, 名, 物, 量, 含, 行.strip()))
            附註.append(' '.join(格))
        elif 頭 in _說明頭 or 頭.startswith('原文') or re.match('物品[A-Z]+$', 頭):
            if 頭.startswith('原文'):
                已配原文.update(序們)
            if 頭 not in ('答案',) and (not 頭.startswith('原文')):
                附註.append(' '.join(格))
        else:
            未交.append((頭, f'認不得的行：{行.strip()[:60]}'))
    for 種, 名, 物, 量, 含, _ in 子類合計錄:
        有子類 = any((w in 含 for _, _, w, _, _ in 量們))
        if not 有子類 and (not any((km == 名 and kw == 物 for _, km, kw, _, _ in 量們))):
            量們.append((種, 名, 物, 量, '題設'))
    時 = {E: i + 1 for i, E in enumerate(序們)}
    事實 = []
    模擬缺口 = set()
    隨身人物 = set()
    for E in 序們:
        事 = 事件們[E]
        for 種, 名, 物, _ in 事['增'] + 事['減']:
            if 事['移動'] and 種 == '人':
                隨身人物.add((名, 物))
        if not 事['移動'] and any((x[0] == '處' for x in 事['增'] + 事['減'])):
            for 種, 名, 物, _ in 事['增'] + 事['減']:
                if 種 == '人':
                    隨身人物.add((名, 物))
    for 種, 名, 物, 值, 層 in 量們:
        (簿.號(種, 名), 簿.物號(物))

    def 端(種, 名, 物):
        if 種 == '處':
            return 簿.處號(名)
        return 簿.人號(名) + ('.隨身' if (名, 物) in 隨身人物 else '')

    def 轉引值(值):
        if not (isinstance(值, tuple) and 值[0] == '引'):
            return 值

        def 換格(mm):
            _, 人, 物, 標 = mm[0].split(':', 3)
            主 = 端('人', 人, 物)
            物號 = 簿.物號(物)
            t標 = 0 if 標 == 't0' else 時.get(標)
            if t標 is None:
                未交.append(('引', f'找不到參考時點：{標}'))
                return f'{主}.{物號}@t0'
            return f'{主}.{物號}@t{t標}'

        def 換得(mm):
            _, 人, 物, 標 = mm[0].split(':', 3)
            主 = 端('人', 人, 物)
            物號 = 簿.物號(物)
            t標 = 時.get(標)
            if t標 is None:
                未交.append(('引', f'找不到參考事件：{標}'))
                return f'{主}.{物號}@t0'
            return f'({主}.{物號}@t{t標} - {主}.{物號}@t{t標 - 1})'
        s = re.sub('格:[^:\\s()/]+:[^:\\s()/]+:[^:\\s()/]+', 換格, 值[1])
        s = re.sub('得:[^:\\s()/]+:[^:\\s()/]+:[^:\\s()/]+', 換得, s)
        return ('式', s)
    for E in 序們:
        事, t = (事件們[E], 時[E])
        if 事['移動']:
            處甲, 處乙 = 事['移動']
            物, 值 = next(((x[2], x[3]) for x in 事['增'] + 事['減']), (None, None))
            if 物:
                事實.append((t, '移動', 簿.處號(處甲), 簿.處號(處乙), 簿.物號(物), 轉引值(值), E, 事['世界']))
            continue
        增們, k = (list(事['增']), 0)
        for 種, 名, 物, 值 in 事['減']:
            對 = next((x for x in 增們 if x[2] == 物 and x[3] == 值), None)
            if 對:
                增們.remove(對)
            乙種, 乙名 = (對[0], 對[1]) if 對 else ('外', '外')
            有處 = '處' in (種, 乙種)
            甲 = 端(種, 名, 物) if 有處 else 簿.號(種, 名)
            乙 = '外' if not 對 else 端(乙種, 乙名, 物) if 有處 else 簿.號(乙種, 乙名)
            型 = '移動' if 有處 or 種 == '處' else 事['標'] if 事['標'] in ('借', '還') else '移轉'
            if 型 != '移動' and ((名, 物) in 隨身人物 or (對 and (對[1], 物) in 隨身人物)):
                模擬缺口.add('移轉連帶位置')
            k += 1
            事實.append((t + (k - 1) / 100, 型, 甲, 乙, 簿.物號(物), 轉引值(值), E, 事['世界']))
        for 種, 名, 物, 值 in 增們:
            型 = '移動' if 種 == '處' else '移轉'
            乙 = 端(種, 名, 物) if 種 == '處' else 簿.人號(名)
            if 型 == '移轉' and (名, 物) in 隨身人物:
                模擬缺口.add('移轉連帶位置')
            k += 1
            事實.append((t + (k - 1) / 100, 型, '外', 乙, 簿.物號(物), 轉引值(值), E, 事['世界']))
    末 = max(時.values(), default=0)
    if 問 and 問.get('花費') and (not any((x[2] == 簿.人號(問['名']) and x[3] == '外' and (簿.物.get('金錢') == x[4]) for x in 事實))):
        for i, (人, 量) in enumerate(花費們, 1):
            if 人 == 問['名']:
                事實.append((末 + i, '移轉', 簿.人號(人), '外', 簿.物號('金錢'), 量, f'P{i}', ''))
        末 = max([末] + [int(x[0]) for x in 事實])
    量名宣告, 率們, 率事件值, 問覆寫 = ({}, [], {}, None)

    def 新名(前, 值=None):
        名 = f'{前}{len(量名宣告) + 1}'
        量名宣告[名] = 值
        return 名

    def 數們(文):
        return [(m.start(), int(m[0])) for m in re.finditer('[0-9]+', 文)]

    def 每份值(文):
        m = re.search('每[^0-9，。]{0,4}?([0-9]+)', 文)
        return (m.start(1), int(m[1])) if m else None
    for E, 每 in 每量事件.items():
        實 = next((x for x in 事實 if x[6] == E and x[1] == '移轉'), None)
        if 實 and (not isinstance(實[5], tuple)) and (E not in 問事件集(問)) and (float(實[5]) % 每[1] == 0):
            n = 新名('n', int(float(實[5]) // 每[1]))
            g = 新名('g')
            率事件值[E] = g
            率們.append((實[0], g, n, 實[4], 每[1]))
    for 圈 in 迴圈們:
        文, 算 = (_去空白(圈['文']), float(圈['算出'] or 'nan'))
        每 = 每份值(文)
        if not 每:
            未交.append((f"思考迴圈·{圈['工具']}", '原句找不到「每…N」的每份值'))
            continue
        if 圈['工具'] == '率乘·求總':
            別 = [v for 位, v in 數們(文) if 位 != 每[0]]
            實 = next((x for x in reversed(事實) if not isinstance(x[5], tuple) and float(x[5]) == 算 and (x[1] in ('移轉', '移動'))), None)
            if len(別) != 1 or 別[0] * 每[1] != 算 or (not 實):
                未交.append(('思考迴圈·率乘·求總', f"份數×每份值 對不上算出或找不到事件：{圈['行'][:50]}"))
                continue
            n, g = (新名('n', 別[0]), 新名('g'))
            率事件值[實[6]] = g
            率們.append((實[0], g, n, 實[4], 每[1]))
        else:
            總 = float(圈['總量'] or 'nan')
            if not 問 or 問.get('事件們') or 問.get('花費') or (問['物'] not in 簿.物) or (每[1] == 0):
                未交.append(('思考迴圈·率乘·求底', '求底的總量格找不到'))
                continue
            總格 = f"{端(問['種'] or '人', 問['名'], 問['物'])}.{簿.物號(問['物'])}@t{末}"
            if 總 / 每[1] == 算:
                n = 新名('n')
                率們.append((末, 總格, n, 簿.物號(問['物']), 每[1]))
                問覆寫 = n
            elif 算 in (-(-總 // 每[1]), 總 // 每[1]):
                問覆寫 = f"{('上整' if 算 == -(-總 // 每[1]) else '下整')} {總格} ÷ {每[1]}"
            else:
                未交.append(('思考迴圈·率乘·求底', f"總÷每份值 對不上算出：{圈['行'][:50]}"))
    問事件 = {E for E in (問 or {}).get('事件們', [])}
    花費事件 = set()
    if 問 and 問.get('花費'):
        花費事件 = {x[6] for x in 事實 if x[2] == 簿.人號(問['名']) and x[3] == '外' and (簿.物.get('金錢') == x[4])}
    for t, 型, 甲, 乙, 物, 值, E, 世界 in 事實:
        if (E in 問事件 or E in 花費事件) and isinstance(值, tuple) and (值[0] == '式'):
            q名 = f"q{E.replace('事件', '').replace('.', '_')}"
            量名宣告.setdefault(q名, None)
    行們, 表行, 附表 = ([], [], {})
    for 名, 號 in 簿.人.items():
        行們.append(f'(名 {號} {名} (人))')
        表行.append(f'名 {號} = {名} ; 人')
        if any((人 == 名 for 人, _ in 隨身人物)):
            行們.append(f'(名 {號}.隨身 {名}身上 (位置))')
            表行.append(f'名 {號}.隨身 = {名}身上 ; 位置')
    for 名, 號 in 簿.處.items():
        行們.append(f'(名 {號} {名} (位置))')
        表行.append(f'名 {號} = {名} ; 位置')
    for 名, 號 in 簿.物.items():
        行們.append(f'(名 {號} {名} (起始0))')
        表行.append(f"名 {號} = {名} ; {('可分' if 名 in 可分物 else '可數 不可分')}")
    for c in 常識們:
        行們.append(f"(量 {c['代號']} {c['倍數']} (常識 {c['規則']}))")
        表行.append(f"量 {c['代號']} = {c['倍數']} ; 常識：{c['規則']}")
    for 名, v in 量名宣告.items():
        行們.append(f"(名 {名} 量 ({('?' if v is None else v)}))")
        表行.append(f"量 {名} = {('?' if v is None else v)}")
    多筆 = {int(x[0]) for x in 事實 if x[0] != int(x[0])}

    def 時字(t):
        整 = int(t)
        return f't{整}.{round((t - 整) * 100) + 1}' if 整 in 多筆 else f't{整}'
    for i, (種, 名, 物, 值, 層) in enumerate(量們, 1):
        主 = 端(種, 名, 物)
        是式 = isinstance(值, tuple) and 值[0] == '式'
        式字 = 值[1] if 是式 else 值
        值緊 = 式字.replace(' ', '') if 是式 else 式字
        行們.append(f'(量 E0.{i} t0 {主} {簿.物號(物)} {值緊})')
        表行.append(f't0 量({主}, {簿.物號(物)}, {式字})')
        附表[f'E0.{i}'] = f"(源 中文主線 句0 讀初始存量 _{('' if 層 == '明寫' else f' (補 值={層})')})"
    for i, (時標, A, B, 物, 結) in enumerate(比較們, 1):
        t = 't0' if 時標 == '起' else f't{末}'
        a, b, 物號 = (簿.人號(A), 簿.人號(B), 簿.物號(物) if 物 else '物?')
        種, 值 = 結.split(' ', 1)
        ID = f'C{i}'
        行們.append(f'(比較 {ID} {t} {a} {b} {物號} {種} {值})')
        表行.append(f'{t} 比較({a}, {b}, {物號}, {結})')
        附表[ID] = f"(源 中文主線 {('初始比較' if 時標 == '起' else '現時比較')} _)"
    量名, 長寫們, 已宣象徵 = ({}, [], set())
    for t, 型, 甲, 乙, 物, 值, E, 世界 in 事實:
        ID = E.replace('事件', '')
        是式 = isinstance(值, tuple) and 值[0] == '式'
        式字 = 值[1] if 是式 else 值
        值 = 式字.replace(' ', '') if 是式 else 式字
        表值 = 式字
        if E in 率事件值:
            值 = 表值 = 率事件值[E]
        if E in 問事件 or E in 花費事件:
            q名 = f"q{ID.replace('.', '_')}"
            量名[E] = q名
            if 是式:
                if E not in 已宣象徵:
                    已宣象徵.add(E)
                    表行.append(f't{int(t)} 加總({q名}, {式字})')
                表值 = q名
            else:
                表值 = f'{q名}={式字}'
        if 型 == '借':
            本 = f'(借 {ID} {時字(t)} {乙} {甲} {物} {值})'
        elif 型 == '還':
            本 = f'(還 {ID} {時字(t)} {甲} {乙} {物} {值})'
        else:
            本 = f'({型} {ID} {時字(t)} {甲} {乙} {物} {值})'
        表型 = '移動' if 型 == '移動' else '移轉'
        表 = f'{時字(t)} {表型}({甲} -> {乙}, {物}, {表值})'
        if 世界:
            w = re.sub('\\W', '', 世界)[:8] or '虛'
            本, 表 = (f'(若 {w} {本})', f'若{w} {表}')
        行們.append(本)
        表行.append(表)
        附表[ID] = f"(源 中文主線 句{int(t)} {('容器／位置' if 型 == '移動' else '帳變化配對')} _)"
        for i, (rt, 總, 底, 率物, 每) in enumerate(率們, 1):
            if 總 == 率事件值.get(E):
                行們.append(f'(率 R{i} {時字(rt)} {總} {底} {率物} {每})')
                表行.append(f'{時字(rt)} 率({總}, {底}, {率物}, {每})')
                附表[f'R{i}'] = f'(源 中文主線 {ID} 每份值×份數 _)'
    for i, (rt, 總, 底, 率物, 每) in enumerate(率們, 1):
        if 總 not in 率事件值.values():
            行們.append(f'(率 R{i} {時字(rt)} {總} {底} {率物} {每})')
            表行.append(f'{時字(rt)} 率({總}, {底}, {率物}, {每})')
            附表[f'R{i}'] = f'(源 中文主線 思考迴圈 率乘·求底 _)'
    if 問覆寫:
        if (m := re.match('(上整|下整) (\\S+) ÷ (\\S+)$', 問覆寫)):
            行們.append(f'(問 ({m[1]} {m[2]} {m[3]}))')
        else:
            行們.append(f'(問 {問覆寫})')
        表行.append(f'問 {問覆寫}')
    elif 問 is None:
        未交.append(('問', '內部結果沒有所求行'))
    elif 問.get('總量合計') or 問.get('平均每份'):
        項目對 = 問.get('項目對') or [(問['名'], w) for w in 問['物們']]
        缺物 = [w for _, w in 項目對 if w not in 簿.物]
        if 缺物 or not 項目對:
            未交.append(('問', f'總量合計物品不在帳上：{缺物 or 項目對}'))
        else:
            t = 0 if 問['時'] == '起' else 末
            總名 = '總1'
            單位標 = '可分' if 問.get('目標單位') in 多字單位集 else '可數不可分'
            行們.append(f'(名 {總名} 量 (?))')
            表行.append(f'量 {總名} = ? ; {單位標}')
            項格 = [f"{端(問['種'] or '人', p, w)}.{簿.物號(w)}@t{t}" for p, w in 項目對]
            行們.append(f"(加總 {總名} t{t} {總名} (部 {' '.join(項格)}))")
            表行.append(f"t{t} 加總({總名}, {', '.join(項格)})")
            if 問.get('平均每份'):
                物號 = 簿.物號(問.get('物') or 項目對[0][1])
                行們.append(f"(名 n份 量 ({問['人數']}))")
                表行.append(f"量 n份 = {問['人數']}")
                行們.append('(名 m份 量 (?))')
                表行.append('量 m份 = ?')
                行們.append(f'(比較 Cavg t{t} {總名} n份 {物號} 倍 m份)')
                表行.append(f't{t} 比較({總名}, n份, {物號}, 倍 m份)')
                附表['Cavg'] = '(源 中文主線 平均每份 總＝人數×每份 _)'
                行們.append('(問 m份)')
                表行.append('問 m份')
            else:
                行們.append(f'(問 {總名})')
                表行.append(f'問 {總名}')
    elif 問.get('槽差'):
        甲項, 乙項 = (問.get('甲項', []), 問.get('乙項', []))
        缺物 = [w for _, w in 甲項 + 乙項 if w not in 簿.物]
        if 缺物 or not 甲項 or (not 乙項):
            未交.append(('問', f'槽差物品不在帳上：{缺物 or (甲項, 乙項)}'))
        else:
            t = 0 if 問['時'] == '起' else 末
            物號 = 簿.物號(問.get('物') or 甲項[0][1])

            def _造側(邊名, 項目們):
                格們 = [f"{端('人', p, w)}.{簿.物號(w)}@t{t}" for p, w in 項目們]
                if len(格們) == 1:
                    return 格們[0]
                行們.append(f'(名 {邊名} 量 (?))')
                表行.append(f'量 {邊名} = ?')
                行們.append(f"(加總 {邊名} t{t} {邊名} (部 {' '.join(格們)}))")
                表行.append(f"t{t} 加總({邊名}, {', '.join(格們)})")
                return 邊名
            甲格 = _造側('側甲', 甲項)
            乙格 = _造側('側乙', 乙項)
            if 問.get('方向') == '乙減甲':
                甲格, 乙格 = (乙格, 甲格)
            行們.append('(名 g差 量 (?))')
            表行.append('量 g差 = ?')
            行們.append(f'(比較 C差 t{t} {甲格} {乙格} {物號} 差 g差)')
            表行.append(f't{t} 比較({甲格}, {乙格}, {物號}, 差 g差)')
            附表['C差'] = '(源 中文主線 所求 槽差 _)'
            行們.append('(問 g差)')
            表行.append('問 g差')
    elif 問.get('事件們') or 問.get('花費'):
        Es = 問.get('事件們') or sorted(花費事件, key=lambda E: 時.get(E, 0))
        名們 = [量名[E] for E in Es if E in 量名]
        if not 名們 or len(名們) != len(Es):
            未交.append(('問', '事件量所求指到的事件沒翻出'))
        else:
            IDs = [E.replace('事件', '') + '.值' for E in Es]
            行們.append(f'(問 {IDs[0]})' if len(IDs) == 1 else f"(問 (加總 {' '.join(IDs)}))")
            表行.append(f"問 {' + '.join(名們)}")
    elif 問['物'] not in 簿.物:
        未交.append(('問', f"所求物品「{問['物']}」不在帳上（統稱／合計所求）"))
    else:
        if 問['時'] == '起':
            t = 0
        elif 所求時點 is not None:
            事件序 = [E for E in 序們 if E.startswith('事件E')]
            if 1 <= 所求時點 <= len(事件序):
                t = 時[事件序[所求時點 - 1]]
            else:
                未交.append(('所求時點', f'找不到第{所求時點}件事（共{len(事件序)}件）'))
                t = 末
        elif 問['時']:
            t = 時.get(問['時'], 末)
        else:
            t = 末
        物號 = 簿.物號(問['物'])
        if '、' in (問['名'] or ''):
            成員 = [端('人', 名, 問['物']) for 名 in 問['名'].split('、')]
            主 = 簿.人號(問['名'])
            行們.insert(0, f"(名 {主} {問['名']} (群))")
            表行.insert(0, f"名 {主} = {問['名']} ; 群")
            行們.append(f"(加總 S1 t{t} {主}.{物號} (部 {' '.join((f'{x}.{物號}' for x in 成員))}))")
            表行.append(f"t{t} 加總({主}.{物號}, {', '.join((f'{x}.{物號}' for x in 成員))})")
            附表['S1'] = '(源 中文主線 句末 所求群＝成員加總 _)'
        else:
            主 = 端(問['種'] or '人', 問['名'], 問['物'])
        if 問.get('比原本'):
            原格, 今格 = (f'{主}.{物號}@t0', f'{主}.{物號}@t{t}')
            甲, 乙 = (原格, 今格) if 問['比原本'] == '少' else (今格, 原格)
            行們.append('(名 g差 量 (?))')
            表行.append('量 g差 = ?')
            行們.append(f'(比較 C差 t{t} {甲} {乙} {物號} 差 g差)')
            表行.append(f't{t} 比較({甲}, {乙}, {物號}, 差 g差)')
            附表['C差'] = '(源 中文主線 所求 與起始比較 _)'
            行們.append('(問 g差)')
            表行.append('問 g差')
        else:
            行們.append(f"(問 {主}.{簿.物號(問['物'])}@t{t})")
            表行.append(f"問 {主}.{簿.物號(問['物'])}@t{t}")
    if 常識們:
        for idx, (數, 原單, 說明) in enumerate(題數錄, 1):
            附表[f'數：題{idx}'] = f'{數}={數}{原單}（來自題目：{說明}）'
        for c in 常識們:
            附表[f"數：{c['代號']}"] = f"{c['代號']}={c['倍數']}（來自常識：{c['規則']}）"
            附表[f"關：{c['代號']}"] = f"常識：{c['規則']}"
    for idx, c in enumerate(查表錄, 1):
        附表[f'查表{idx}'] = c
    for idx, (_, 名, 物, 量, 含, _) in enumerate(子類合計錄, 1):
        附表[f'子類合計{idx}'] = f"{名}.{物}={量}（對應子類：{'、'.join(含)}；與明細同集不重複加總）"
    if 附註:
        附表['補'] = ' ／ '.join(附註)
    return {'行們': 行們, '附表': 附表, '表': '\n'.join(表行).replace('.隨身', '隨身'), '宣告': 宣告, '未交': 未交, '模擬缺口': sorted(模擬缺口), '長寫': 長寫們}

def _帳():
    if _語法夾 not in sys.path:
        sys.path.insert(0, _語法夾)
    import 翻不出帳
    return 翻不出帳

def 記翻不出(題號, 題, 內部結果, 未交):
    if not 寫帳:
        return 0
    帳 = _帳()
    已有 = {(d.get('線'), d.get('原句'), d.get('缺')) for d in 帳.讀帳()}
    n = 0
    for 種, 因 in 未交:
        缺 = f'{種}：{因}'
        if ('中文主線', 題, 缺) in 已有:
            continue
        已有.add(('中文主線', 題, 缺))
        帳.記('中文主線', 題號, 題, 內部結果, 缺種='事實種', 缺=缺)
        n += 1
    return n

def 記模擬缺口(題號, 題, 翻):
    if not 寫帳:
        return
    帳 = _帳()
    已有 = {(d.get('線'), d.get('原句'), d.get('缺')) for d in 帳.讀帳()}
    for 口 in 翻['模擬缺口']:
        缺 = f'因果模擬缺：{口}'
        if ('中文主線', 題, 缺) in 已有:
            continue
        帳.記長寫('中文主線', 題號, 題, '\n'.join(翻['行們']), 形狀='移動+移轉同人同物', 建議短詞=口, 註='放進與送人是兩段原文兩個事件；位置帳要在移轉時從 人.隨身 連帶扣')
        帳.記('中文主線', 題號, 題, '\n'.join(翻['行們']), 缺種=f'因果模擬缺：{口}', 缺=缺)

def 從交換格式讀(行們):
    raise NotImplementedError('從交換格式讀：第 3 步實作')

def 驗收一題(題, 題號=''):
    位 = _位置模組()
    try:
        內 = 位.接力(題)
    except Exception as e:
        return ('中文沒答', None, None, {'未交': [('—', str(e)[:80])]})
    m = re.search("'答案' '數量（(-?[0-9.]+)", 內)
    中答 = m[1] if m else None
    翻 = 翻成交換格式(題, 內)
    if _語法夾 not in sys.path:
        sys.path.insert(0, _語法夾)
    import 因果模擬
    try:
        結 = 因果模擬.模擬(翻['表'])
        模答 = 結[0]['值'] if 結 else None
        模判 = 結[0]['判'] if 結 else '沒問'
        if 模答 is None and 結:
            模判 += '：' + str(結[0].get('拒因', ''))[:80]
    except Exception as e:
        模答, 模判 = (None, f'拒：{str(e)[:80]}')
    if 翻.get('長寫') and 寫帳:
        帳 = _帳()
        if not any((d.get('種') == '長寫' and d.get('原句') == 題 and (d.get('形狀') == '重複+移轉（每量×份數）') for d in 帳.讀帳())):
            帳.記長寫('中文主線', 題號, 題, '\n'.join(翻['長寫']), 形狀='重複+移轉（每量×份數）', 建議短詞='每量×份數', 註='每〔外〕N〔內〕＋份數：交換格式沒有短詞，用 重複(份數, 移轉(…每份量)) 長寫')
    if 翻['未交']:
        記翻不出(題號, 題, 內, 翻['未交'])
        狀 = '有未交'
    elif 翻['模擬缺口']:
        記模擬缺口(題號, 題, 翻)
        狀 = '模擬缺口'
    elif 模答 is None:
        狀 = '模擬拒'
    else:
        狀 = '一致' if 中答 is not None and float(模答) == float(中答) else '不一致'
    翻['模判'] = 模判
    return (狀, 中答, 模答, 翻)

def 固定案例驗收():
    import json
    案們 = json.load(open(os.path.join(_語法夾, '翻譯層驗收_固定案例.json'), encoding='utf8'))['案例']
    out = []
    for 案 in 案們:
        if 案['語'] != '中':
            continue
        狀, 中, 模, 翻 = 驗收一題(案['題'], 案['號'])
        字 = {m[1]: m[2] for 行 in 翻.get('行們', []) if (m := re.match('\\(名 (\\S+) (\\S+)', 行))}
        還原 = lambda 號: 字.get(號, 號)
        缺 = []
        for 人, 物, 值 in 案['期望格']['初始']:
            if not any(((m := re.match('\\(量 \\S+ t0 (\\S+) (\\S+) (\\S+)\\)', 行)) and (還原(m[1]), 還原(m[2]), m[3]) == (人, 物, str(值)) for 行 in 翻.get('行們', []))):
                缺.append(f'初始 {人} {物} {值}')
        for 甲, 乙, 物, 值 in 案['期望格']['移轉']:
            if not any(((m := re.match('\\(移轉 \\S+ t\\S+ (\\S+) (\\S+) (\\S+) (\\S+)\\)', 行)) and (還原(m[1]), 還原(m[2]), 還原(m[3]), m[4]) == (甲, 乙, 物, str(值)) for 行 in 翻.get('行們', []))):
                缺.append(f'移轉 {甲}→{乙} {物} {值}')
        問行 = next((行 for 行 in 翻.get('行們', []) if 行.startswith('(問 ')), '')
        期 = 案['期望格']['問']
        if 期[0] == '事件量':
            if not re.fullmatch('\\(問 E\\S+\\.值\\)', 問行):
                缺.append(f"問 要指到事件量，實際 {問行 or '沒有'}")
        else:
            m = re.match('\\(問 (\\S+)\\.(\\S+)@t(\\d+)\\)', 問行)
            最後 = max((int(x[1]) for 行 in 翻.get('行們', []) if (x := re.match('\\(\\S+ E\\S+ t(\\d+)', 行))), default=0)
            if not (m and 還原(m[1]) == 期[0] and (還原(m[2]) == 期[1]) and (int(m[3]) == 最後)):
                缺.append(f"問 要 {期[0]}.{期[1]}@最後，實際 {問行 or '沒有'}")
        答對 = 模 is not None and str(模).rstrip('0').rstrip('.') == 案['答']
        out.append((案['號'], not 缺 and 答對 and (狀 == '一致'), f'{狀} 中文={中} 模擬={模} 缺格={缺}'))
    return out
if __name__ == '__main__':
    import collections
    import json
    參 = sys.argv[1:]
    if '--不寫帳' in 參:
        寫帳 = False
        參.remove('--不寫帳')
    if 參[:1] == ['--固定']:
        for 號, 過, 說 in 固定案例驗收():
            print('過' if 過 else '不過', 號, 說)
        sys.exit(0)
    統, 類, 例 = (collections.Counter(), collections.Counter(), {})
    for 檔 in 參:
        for 列 in open(檔, encoding='utf8'):
            部 = 列.rstrip('\n').split('|')
            if len(部) < 2 or not 部[1].strip():
                continue
            題 = 部[1] if len(部) >= 3 else 部[0]
            狀, 中, 模, 翻 = 驗收一題(題, 部[0])
            統[狀] += 1
            if 狀 != '中文沒答':
                for 種, 因 in 翻.get('未交', []):
                    類[f"未交 {種}｜{re.sub('：.*', '', 因)[:30]}"] += 1
                for 口 in 翻.get('模擬缺口', []):
                    類[f'因果模擬缺：{口}'] += 1
                if 狀 == '模擬拒':
                    類[f"模擬拒｜{re.sub('第[0-9]+行', '第N行', str(翻.get('模判')))[:40]}"] += 1
            if 狀 not in ('一致', '中文沒答'):
                例.setdefault(狀, []).append((部[0], 中, 模, 翻.get('模判'), 翻.get('未交', [])[:2]))
    print(json.dumps(dict(統), ensure_ascii=False))
    print('前 5 類：', 類.most_common(5))
    for 狀, 們 in 例.items():
        for e in 們[:8]:
            print(狀, e)
