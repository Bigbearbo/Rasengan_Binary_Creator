# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '時間區間_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    目前 = Path(__file__).resolve().parent
    候選 = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上 in 目前.parents:
        候選.append(上 / '英文階梯' / '概念表_分' / 檔名)
    for p in 候選:
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    徑 = _找檔案(_規則檔名)
    if 徑 is None:
        raise FileNotFoundError(f'找不到 {_規則檔名}')
    模糊式 = None
    時刻式 = None
    隔日式 = None
    位置預設名 = ''
    動作表: Dict[str, set] = {'入站': set(), '出站': set(), '起': set(), '終': set()}
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    上午集: set = set()
    下午集: set = set()
    時刻格式: Dict[str, str] = {'上午尾': '', '下午尾': ''}
    非物件詞: set = set()
    結構詞規則們: List[Dict[str, Any]] = []
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '時刻式':
                時刻式 = re.compile(d['正則'])
            elif g == '隔日式':
                隔日式 = re.compile(d['正則'])
            elif g == '位置預設名':
                位置預設名 = d.get('名', '')
            elif g == '動作分類':
                for 鍵 in ('入站', '出站', '起', '終'):
                    動作表[鍵].update((x.lower() for x in d.get(鍵, [])))
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '時段對照':
                上午集.update((x.lower() for x in d.get('上午', [])))
                下午集.update((x.lower() for x in d.get('下午', [])))
            elif g == '時刻格式':
                時刻格式['上午尾'] = d.get('上午尾', '')
                時刻格式['下午尾'] = d.get('下午尾', '')
            elif g == '非物件詞':
                非物件詞.update((x.lower() for x in d.get('詞們', [])))
            elif g == '結構詞規則':
                結構詞規則們.append({'類型': d.get('類型', ''), '承接主體': bool(d.get('承接主體', False)), '時序': d.get('時序', ''), '正則': re.compile(d['正則'])})
    _快取規則 = {'模糊式': 模糊式, '時刻式': 時刻式, '隔日式': 隔日式, '位置預設名': 位置預設名, '動作表': 動作表, '敘述式們': 敘述式們, '問殼們': 問殼們, '上午集': 上午集, '下午集': 下午集, '時刻格式': 時刻格式, '非物件詞': 非物件詞, '結構詞規則們': 結構詞規則們}
    return _快取規則

def 格式時刻(總分: Fraction) -> str:
    規 = _載入規則()
    整分 = int(總分) % 1440
    h24, m = divmod(整分, 60)
    if h24 == 0:
        h12, 尾 = (12, 規['時刻格式']['上午尾'])
    elif h24 < 12:
        h12, 尾 = (h24, 規['時刻格式']['上午尾'])
    elif h24 == 12:
        h12, 尾 = (12, 規['時刻格式']['下午尾'])
    else:
        h12, 尾 = (h24 - 12, 規['時刻格式']['下午尾'])
    return f'{h12}:{m:02d} {尾}'.strip()

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 已收: Optional[set]=None) -> str:
    if i < 0:
        for k, c in 簿.數格.items():
            if k[0] < 0 or not c.get('格'):
                continue
            格 = c['格']
            if 已收 is not None and 格 in 已收:
                continue
            if 簿.量名.get(格) == 值 or c.get('值') == 值:
                if 簿.量名.get(格) is None:
                    簿.量名[格] = 值
                if 已收 is not None:
                    已收.add(格)
                return 格
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    if i >= 0:
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    if 已收 is not None:
        已收.add(名)
    return 名

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _判流向(動詞: str, 規: Dict[str, Any]) -> str:
    低 = (動詞 or '').lower().strip()
    表 = 規['動作表']
    if 低 in 表['入站']:
        return '入'
    if 低 in 表['出站']:
        return '出'
    if 低 in 表['起']:
        return '起'
    if 低 in 表['終']:
        return '終'
    return '事件'

def _記通報(簿: Any, 訊息: str) -> None:
    未用清單 = getattr(簿, '通報', None)
    if not isinstance(未用清單, list):
        未用清單 = []
        簿.通報 = 未用清單
    if 訊息 not in 未用清單:
        未用清單.append(訊息)

def _先處理結構詞(s: str, 狀態: Optional[Dict[str, Any]], 規: Dict[str, Any]) -> Tuple[str, int, List[Dict[str, Any]]]:
    規則們 = 規.get('結構詞規則們') or []
    事件們 = (狀態 or {}).get('事件們') or []
    前主體 = next((e['物件'] for e in reversed(事件們) if e.get('物件')), None)
    餘 = s
    前移 = 0
    已處理: List[Dict[str, Any]] = []
    while 規則們:
        命中項 = None
        命中 = None
        for 項 in 規則們:
            m = 項['正則'].match(餘)
            if m:
                命中項 = 項
                命中 = m
                break
        if 命中 is None or 命中項 is None:
            break
        詞文 = 命中.group(1).strip().lower()
        已處理.append({'詞': 詞文, '類型': 命中項['類型'], '承接主體': 前主體 if 命中項['承接主體'] else None, '時序': 命中項['時序']})
        段長 = 命中.end()
        前移 += 段長
        餘 = 餘[段長:]
    return (餘, 前移, 已處理)

def _清物件名(主段: str, 狀態: Optional[Dict[str, Any]]=None, 規: Optional[Dict[str, Any]]=None, 結構紀錄: Optional[List[Dict[str, Any]]]=None) -> str:
    禁詞 = (規 or {}).get('非物件詞', set())
    詞們 = [w.lower() for w in re.findall('[A-Za-z]+', 主段 or '') if w.lower() not in 禁詞]
    if 詞們:
        return 詞們[-1]
    for 錄 in reversed(結構紀錄 or []):
        if 錄.get('承接主體') and str(錄['承接主體']).lower() not in 禁詞:
            return str(錄['承接主體'])
    事件們 = (狀態 or {}).get('事件們') or []
    if 事件們 and 事件們[-1].get('物件'):
        return 事件們[-1]['物件']
    return '物件'

def _核查物件名並通報(簿: Any, 物件名: str, 狀態: Optional[Dict[str, Any]], 規: Dict[str, Any]) -> str:
    禁詞 = 規.get('非物件詞', set())
    名 = (物件名 or '').strip()
    if 名.lower() in 禁詞:
        事件們 = (狀態 or {}).get('事件們') or []
        承接 = next((e['物件'] for e in reversed(事件們) if e.get('物件') and e['物件'].lower() not in 禁詞), '物件')
        _記通報(簿, f'【結構詞誤入物件名】時間區間：後端偵測到結構詞「{名}」，已攔截並改用「{承接}」')
        return 承接
    return 名 or '物件'

def _核查簿物結構詞(簿: Any, 規: Dict[str, Any]) -> None:
    禁詞 = 規.get('非物件詞', set())
    for 詞, 號 in list(getattr(簿, '物', {}).items()):
        if str(詞).strip().lower() in 禁詞:
            _記通報(簿, f'【結構詞殘留通報】時間區間：事實表 簿.物 偵測到結構詞「{詞}」（{號}），應由前端結構詞規則先行吃掉')

def _通報未用數格(讀者: Any, 簿: Any, 允許角色: set, 收編格: set, 模組名: str) -> None:
    未用清單 = getattr(簿, '通報', None)
    if not isinstance(未用清單, list):
        未用清單 = []
        簿.通報 = 未用清單
    讀者報 = getattr(讀者, '未用數格通報', None)
    if not isinstance(讀者報, list):
        讀者報 = []
        讀者.未用數格通報 = 讀者報
    未接 = getattr(讀者, '未接', None)
    for k, c in 簿.數格.items():
        if k[0] < 0:
            continue
        格 = c.get('格')
        if c.get('角色') in 允許角色 or (格 and 格 in 收編格):
            continue
        文 = c.get('文') or str(c.get('值', ''))
        訊 = f"【未用數格通報】{模組名}：第 {k[0] + 1} 句數字 {文}（角色：{c.get('角色') or '未分類'}）未參與計算，已通報略過"
        if 訊 not in 未用清單:
            未用清單.append(訊)
        if 訊 not in 讀者報:
            讀者報.append(訊)
        if isinstance(未接, set) and 格:
            未接.discard(格)
            for f in list(簿.事實):
                if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] == 格 or f[4] == 格):
                    未接.discard(f[3])
                    未接.discard(f[4])

def _編時刻總分(簿: Any, 讀者: Any, i: int, 時文: str, 時位: int, 分文: Optional[str], 分位: int, 時段: str, 規: Dict[str, Any], 數號: str, 六十格: str, 十二格: str, 已收: Optional[set]=None) -> Optional[Tuple[str, int]]:
    h = int(時文)
    m = int(分文) if 分文 is not None else 0
    if not 1 <= h <= 12 or not 0 <= m <= 59:
        return None
    低段 = 時段.lower().strip()
    是上午 = 低段 in 規['上午集']
    是下午 = 低段 in 規['下午集']
    if not (是上午 or 是下午):
        return None
    時格 = _登數格(簿, i, 時位, 時文, Fraction(h), '時刻時', 已收)
    if 分文 is not None:
        分格 = _登數格(簿, i, 分位, 分文, Fraction(m), '時刻分', 已收)
    else:
        分格 = _常數格(簿, Fraction(0))
    if 是上午 and h == 12:
        時24格 = _常數格(簿, Fraction(0))
        時24檢 = 0
    elif 是下午 and h < 12:
        時24格 = _補量(簿)
        編 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, 讀者.t, 時24格, [時格, 十二格]))
        時24檢 = h + 12
    else:
        時24格 = 時格
        時24檢 = h
    時轉分 = _補量(簿)
    編1 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編1, 讀者.t, 時轉分, 時24格, 數號, '倍', 六十格))
    總分格 = _補量(簿)
    編2 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編2, 讀者.t, 總分格, [時轉分, 分格]))
    return (總分格, 時24檢 * 60 + m)

def _編時長總分(簿: Any, 讀者: Any, i: int, 時文: Optional[str], 時位: int, 分文: Optional[str], 分位: int, 數號: str, 六十格: str, 已收: Optional[set]=None) -> Optional[Tuple[str, int]]:
    h = int(時文) if 時文 is not None else 0
    m = int(分文) if 分文 is not None else 0
    if h < 0 or m < 0 or (h == 0 and m == 0):
        return None
    if 時文 is not None and 分文 is not None:
        時格 = _登數格(簿, i, 時位, 時文, Fraction(h), '時長時', 已收)
        分格 = _登數格(簿, i, 分位, 分文, Fraction(m), '時長分', 已收)
        時轉分 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 時轉分, 時格, 數號, '倍', 六十格))
        總分格 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總分格, [時轉分, 分格]))
        return (總分格, h * 60 + m)
    if 時文 is not None:
        時格 = _登數格(簿, i, 時位, 時文, Fraction(h), '時長時', 已收)
        總分格 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 總分格, 時格, 數號, '倍', 六十格))
        return (總分格, h * 60)
    分格 = _登數格(簿, i, 分位, 分文 or '0', Fraction(m), '時長分', 已收)
    return (分格, m)

def _初始化狀態(簿: Any, 讀者: Any, 規: Dict[str, Any], 原文: str) -> Dict[str, Any]:
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    鐘號 = 簿.人號('時鐘')
    時分號 = 簿.物號('時刻分')
    簿.物註[時分號] = '可分'
    位置名 = 規['位置預設名'] or '位置'
    狀態 = {'數號': 數號, '鐘號': 鐘號, '時分號': 時分號, '位置名': 位置名, '站號': None, '六十': _常數格(簿, Fraction(60)), '十二': _常數格(簿, Fraction(12)), '起格': None, '起檢': None, '終格': None, '終檢': None, '隔日': bool(規['隔日式'] and 規['隔日式'].search(原文)), '收編格': set(), '時長分格': None, '時長分值': None, '事件們': [], '移動事件們': [], '結構連結': [], '已寫因果推移': False, '輸出格式': '數'}
    讀者.時間事件 = 狀態['事件們']
    return 狀態

def _記物件移動(簿: Any, 讀者: Any, 狀態: Dict[str, Any], 物件名: str, 流向: str, 拍: int) -> None:
    if 流向 not in ('入', '出'):
        return
    if 狀態['站號'] is None:
        狀態['站號'] = 簿.人號(狀態['位置名'])
    站號 = 狀態['站號']
    物件名 = _核查物件名並通報(簿, 物件名, 狀態, _載入規則())
    物號 = 簿.物號(物件名)
    編 = f'S0.{len(簿.事實) + 1}'
    if 流向 == '入':
        簿.事實.append(('移轉', 編, 拍, '外', 站號, 物號, Fraction(1)))
        簿.行角色[編] = f'物件移動：{物件名} 入站'
    else:
        簿.事實.append(('移轉', 編, 拍, 站號, '外', 物號, Fraction(1)))
        簿.行角色[編] = f'物件移動：{物件名} 出站'
    狀態['移動事件們'].append({'拍': 拍, '物件': 物件名, '流向': 流向, '事實號': 編})

def _記時間事件(簿: Any, 讀者: Any, 狀態: Dict[str, Any], 物件名: str, 動詞: str, 流向: str, 總分格: str, 總分檢: int) -> None:
    讀者.t += 1
    拍 = 讀者.t
    狀態['事件們'].append({'拍': 拍, '物件': 物件名, '動作': 動詞, '流向': 流向, '時刻分格': 總分格, '時刻分檢': 總分檢})
    _記物件移動(簿, 讀者, 狀態, 物件名, 流向, 拍)
    if len(狀態['事件們']) == 1:
        編 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('量', 編, 拍, 狀態['鐘號'], 狀態['時分號'], 總分格))
        簿.行角色[編] = f'時間事件1：{物件名} {流向}'
        狀態['起格'] = 總分格
        狀態['起檢'] = 總分檢
    elif len(狀態['事件們']) == 2:
        狀態['終格'] = 總分格
        狀態['終檢'] = 總分檢
        _確保因果推移(簿, 讀者, 狀態, 拍)

def _確保因果推移(簿: Any, 讀者: Any, 狀態: Dict[str, Any], 拍: Optional[int]=None) -> Optional[str]:
    if 狀態.get('已寫因果推移'):
        return None
    起格, 起檢 = (狀態['起格'], 狀態['起檢'])
    終格, 終檢 = (狀態['終格'], 狀態['終檢'])
    隔日 = 狀態['隔日']
    if 起格 is None or 終格 is None:
        return '時間區間：缺少起訖時刻'
    if 終檢 <= 起檢:
        if not 隔日:
            return '時間區間問：終點早於或等於起點且未言隔日'
        一日分 = _常數格(簿, Fraction(1440))
        調整終 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 調整終, [終格, 一日分]))
        終格 = 調整終
        差值 = Fraction(終檢 + 1440 - 起檢)
    elif 隔日:
        return '時間區間問：隔日時段超過 24 小時語意不清'
    else:
        差值 = Fraction(終檢 - 起檢)
    推移拍 = 拍 if 拍 is not None else 讀者.t + 1
    差分鐘 = _補量(簿)
    編經 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('經過', 編經, 推移拍, 差分鐘, 狀態['時分號']))
    簿.行角色[編經] = '時間事件經過'
    編終 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('量', 編終, 推移拍, 狀態['鐘號'], 狀態['時分號'], 終格))
    簿.行角色[編終] = '時間事件2終時刻'
    狀態['時長分格'] = 差分鐘
    狀態['時長分值'] = 差值
    狀態['已寫因果推移'] = True
    return None

def _掛時長經過(簿: Any, 讀者: Any, 狀態: Dict[str, Any], 時長格: str, 時長檢: int) -> None:
    讀者.t += 1
    拍 = 讀者.t
    編經 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('經過', 編經, 拍, 時長格, 狀態['時分號']))
    簿.行角色[編經] = '時間事件經過（已知時長）'
    終格 = _補量(簿)
    編終 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('量', 編終, 拍, 狀態['鐘號'], 狀態['時分號'], 終格))
    簿.行角色[編終] = '時間事件推算終時刻'
    狀態['時長分格'] = 時長格
    狀態['時長分值'] = Fraction(時長檢)
    狀態['終格'] = 終格
    狀態['終檢'] = (狀態['起檢'] or 0) + 時長檢
    狀態['已寫因果推移'] = True

def 時間區間句(讀者: Any, i: int, s: str) -> Optional[str]:
    if 'midnight' in (getattr(讀者, '原文', '') or '').lower():
        return '時間區間句：午夜後時刻不搶答'
    '\n    主線 `_句讀者們()` 獨立補漏插槽（物件移動與時間事件句）：直接讀寫主線 `讀者.簿`。\n    回傳 `None` 表示成功讀入；回傳非空字串表示不歸或守門拒答（主線自動還原快照）。\n    '
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '時間區間句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '時間區間句：含模糊量詞'
    前狀態 = getattr(讀者, '時間區間', None)
    s_淨, 前移, 結構紀錄 = _先處理結構詞(s, 前狀態, 規)
    命中型 = ''
    命中 = None
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s_淨)
        if m:
            命中型 = 型
            命中 = m
            break
    if 命中 is None:
        return '時間區間句：非鐘面時刻句型'
    簿 = 讀者.簿
    狀態 = getattr(讀者, '時間區間', None)
    if 狀態 is None:
        狀態 = _初始化狀態(簿, 讀者, 規, 原文)
    if 結構紀錄:
        狀態.setdefault('結構連結', []).extend(結構紀錄)
    if 命中型 == '單句雙時':
        if len(狀態['事件們']) > 0:
            return '時間區間句：重複起訖時刻'
        物件名 = _清物件名(命中.group(1), 狀態, 規, 結構紀錄)
        動1 = 命中.group(2)
        動2 = 命中.group(6) or 命中.group(7) or ''
        起果 = _編時刻總分(簿, 讀者, i, 命中.group(3), 命中.start(3) + 前移, 命中.group(4), 命中.start(4) + 前移, 命中.group(5), 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        終段 = 命中.group(10)
        if not 終段 and 命中.group(5) and (int(命中.group(8)) > int(命中.group(3))) and (int(命中.group(8)) < 12):
            終段 = 命中.group(5)
        終果 = _編時刻總分(簿, 讀者, i, 命中.group(8), 命中.start(8) + 前移, 命中.group(9), 命中.start(9) + 前移, 終段 or '', 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        if 起果 is None or 終果 is None:
            return '時間區間句：時刻數值無效'
        _記時間事件(簿, 讀者, 狀態, 物件名, 動1, _判流向(動1, 規), 起果[0], 起果[1])
        _記時間事件(簿, 讀者, 狀態, 物件名, 動2, _判流向(動2, 規), 終果[0], 終果[1])
        讀者.時間區間 = 狀態
        return None
    if 命中型 == '起時加時長':
        if len(狀態['事件們']) > 0:
            return '時間區間句：重複起點時刻'
        物件名 = _清物件名(命中.group(1), 狀態, 規, 結構紀錄)
        動1 = 命中.group(2)
        起果 = _編時刻總分(簿, 讀者, i, 命中.group(3), 命中.start(3) + 前移, 命中.group(4), 命中.start(4) + 前移, 命中.group(5), 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        時文 = 命中.group(6)
        分文 = 命中.group(7) if 命中.group(7) is not None else 命中.group(8)
        分位 = 命中.start(7) + 前移 if 命中.group(7) is not None else 命中.start(8) + 前移
        長果 = _編時長總分(簿, 讀者, i, 時文, 命中.start(6) + 前移, 分文, 分位, 狀態['數號'], 狀態['六十'], 狀態['收編格'])
        if 起果 is None or 長果 is None:
            return '時間區間句：時刻或時長數值無效'
        _記時間事件(簿, 讀者, 狀態, 物件名, 動1, _判流向(動1, 規), 起果[0], 起果[1])
        _掛時長經過(簿, 讀者, 狀態, 長果[0], 長果[1])
        讀者.時間區間 = 狀態
        return None
    if 命中型 == '單時事件句':
        if len(狀態['事件們']) >= 2:
            return '時間區間句：超過兩筆時間事件'
        物件名 = _清物件名(命中.group(1), 狀態, 規, 結構紀錄)
        動詞 = 命中.group(2)
        果 = _編時刻總分(簿, 讀者, i, 命中.group(3), 命中.start(3) + 前移, 命中.group(4), 命中.start(4) + 前移, 命中.group(5), 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        if 果 is None:
            return '時間區間句：時刻數值無效'
        _記時間事件(簿, 讀者, 狀態, 物件名, 動詞, _判流向(動詞, 規), 果[0], 果[1])
        讀者.時間區間 = 狀態
        return None
    if 命中型 == '時長續句':
        if len(狀態['事件們']) != 1 or 狀態.get('已寫因果推移'):
            return '時間區間句：時長續句缺少唯一起點事件'
        時文 = 命中.group(1)
        分文 = 命中.group(2) if 命中.group(2) is not None else 命中.group(3)
        分位 = 命中.start(2) + 前移 if 命中.group(2) is not None else 命中.start(3) + 前移
        長果 = _編時長總分(簿, 讀者, i, 時文, 命中.start(1) + 前移, 分文, 分位, 狀態['數號'], 狀態['六十'], 狀態['收編格'])
        if 長果 is None:
            return '時間區間句：時長數值無效'
        _掛時長經過(簿, 讀者, 狀態, 長果[0], 長果[1])
        讀者.時間區間 = 狀態
        return None
    return '時間區間句：未支援句型'

def _補讀時長續句(讀者: Any, 簿: Any, 狀態: Dict[str, Any], 規: Dict[str, Any]) -> None:
    if 狀態.get('終格') is not None or len(狀態.get('事件們', [])) != 1:
        return
    時長式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '時長續句'), None)
    if 時長式 is None:
        return
    for s in (getattr(讀者, '句們', None) or [])[:-1]:
        m = 時長式.match((s or '').strip())
        if not m:
            continue
        時文 = m.group(1)
        分文 = m.group(2) if m.group(2) is not None else m.group(3)
        長果 = _編時長總分(簿, 讀者, -1, 時文, -1, 分文, -1, 狀態['數號'], 狀態['六十'], 狀態['收編格'])
        if 長果 is not None:
            for f in list(簿.事實):
                if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] in 狀態['收編格']) and (簿.量名.get(f[3]) is not None):
                    簿.事實.remove(f)
            _掛時長經過(簿, 讀者, 狀態, 長果[0], 長果[1])
            return

def 時間區間問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '時間區間問：空問句'
    狀態 = getattr(讀者, '時間區間', None)
    if 狀態 is None or 狀態['起格'] is None:
        return '時間區間問：缺少起訖時刻'
    if 狀態['終格'] is None:
        _補讀時長續句(讀者, 讀者.簿, 狀態, 規)
    if 狀態['終格'] is None:
        return '時間區間問：缺少起訖時刻'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '時間區間問：含模糊量詞'
    簿 = 讀者.簿
    允許角色 = {'時刻時', '時刻分', '時長時', '時長分'}
    _通報未用數格(讀者, 簿, 允許角色, 狀態['收編格'], '時間區間問')
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 狀態['收編格']:
            未接.discard(g)
    問型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.match(問句.strip()):
            問型 = 型
            break
    if not 問型:
        return '時間區間問：非時間問句'
    錯 = _確保因果推移(簿, 讀者, 狀態)
    if 錯 is not None:
        return 錯
    差分鐘 = 狀態['時長分格']
    if 問型 == '問分鐘':
        狀態['輸出格式'] = '數'
        簿.問 = 差分鐘
        _核查簿物結構詞(簿, 規)
        return None
    if 問型 == '問小時':
        狀態['輸出格式'] = '數'
        答小時 = _補量(簿)
        編2 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編2, 讀者.t, 差分鐘, 答小時, 狀態['數號'], '倍', 狀態['六十']))
        簿.問 = 答小時
        _核查簿物結構詞(簿, 規)
        return None
    if 問型 == '問時刻':
        狀態['輸出格式'] = '時刻'
        簿.問 = 狀態['終格']
        _核查簿物結構詞(簿, 規)
        return None
    return '時間區間問：未支援問型'
