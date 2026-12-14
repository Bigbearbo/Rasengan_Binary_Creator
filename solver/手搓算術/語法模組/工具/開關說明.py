# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path
這裡 = Path(__file__).resolve().parent
語法模組 = 這裡.parent
共用 = 語法模組.parent.parent.parent
輸出檔 = 共用 / '白板' / '功能與路線開關.md'
開關夾 = 語法模組 / '宣告' / '引擎服務開關'
引擎檔 = 語法模組 / '引擎.py'
路線表 = {'思考迴圈': '思考迴圈（拒答出口，手段目的分析＋方程積木）', '事件框架': '事件框架（時序剝除＋事件帳補答）', '事件前後存量': '事件框架（時序剝除＋事件帳補答）', '英文讀解': '英文讀解（主路）', '讀英文四十三': '英文讀解（主路）', '讀英文四十六': '英文讀解（主路）', '數字前處理': '入口前處理（數字、句面、旁白）', '識字_旁白': '入口前處理（數字、句面、旁白）', '剖句記錄': '入口前處理（數字、句面、旁白）', '概念詞': '概念觸發／概念表（整題解掛點）', '量概念': '概念觸發／概念表（整題解掛點）', '倉鼠自查': '倉鼠雙算／倉鼠自查（核對路，不另出答案）', '倉鼠雙算轉卡': '倉鼠雙算／倉鼠自查（核對路，不另出答案）', '三線版本': '三線（造表線／G1／讀解）合併', '訂正說話': '訂正／自學規則', '補規則工作台': '訂正／自學規則'}
舊表檔 = 語法模組 / '分層' / '開關表.py'

def 讀引擎開關():
    列 = []
    for 檔 in sorted(開關夾.glob('*.json')):
        內容 = json.loads(檔.read_text(encoding='utf-8'))
        for 名, 註 in 內容.items():
            列.append((檔.stem, 名, 註))
    return 列

def 讀分層舊表():
    sys.path.insert(0, str(語法模組))
    from 分層 import 開關表
    return 開關表.表
_取值式 = re.compile('(?:environ\\.get|getenv|\\.取|_參|團隊參數|開關)\\(\\s*["\']([^"\']+)["\']\\s*,\\s*([^,)]+)')
_開值 = {'1', 'true', 'on', '是', '開'}
_關值 = {'0', 'false', 'off', 'none', '否', '關', ''}

def 掃程式預設():
    結果 = {}
    for 檔 in sorted(語法模組.rglob('*.py')):
        if any((x in 檔.parts for x in ('_舊版', '__pycache__', '工具', '三線鏡像'))):
            continue
        try:
            行們 = 檔.read_text(encoding='utf-8').splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for 號, 行 in enumerate(行們, 1):
            for 名, 預 in _取值式.findall(行):
                v = 預.strip().strip('"\'').strip().lower()
                if 名 in 結果 or not 預.strip():
                    continue
                if 預.strip()[0] in '"\'' or 預.strip().lstrip('-').replace('.', '').isdigit() or v in ('true', 'false', 'none'):
                    結果[名] = ('開' if v in _開值 else '關' if v in _關值 else f'值 {v[:12]}', f'{檔.name}:{號}')
    return 結果

def 判預設(註, 名=None, 程式預設=None):
    if 名 is not None and 程式預設 and (名 in 程式預設):
        return 程式預設[名][0] + '（程式 ' + 程式預設[名][1] + '）'
    return _說明判預設(註)

def _說明判預設(註):
    關, 開 = ('預設關' in 註, '預設開' in 註)
    if 關 and (not 開):
        return '關'
    if 開 and (not 關):
        return '開'
    if 關 and 開:
        return '看說明（有開有關）'
    return '未標（看程式）'

def 短說(註, 長=70):
    s = re.sub('^#?\\d*\\s*[^：:]{0,20}?\\s*\\d{1,2}-\\d{1,2}(\\s+\\d{1,2}:\\d{2})?[：:]\\s*', '', 註.strip())
    s = re.split('[／；]', s, 1)[0]
    s = s.replace('|', '｜').replace('\n', ' ')
    return s if len(s) <= 長 else s[:長] + '…'

def 掃路線順序():
    列 = []
    for 號, 行 in enumerate(引擎檔.read_text(encoding='utf-8').splitlines(), 1):
        m = re.search('【路線(\\d+)】(.*)', 行)
        if m:
            列.append((int(m.group(1)), 號, m.group(2).strip()))
    return [(號, 文) for _序, 號, 文 in sorted(列)]

def 產生():
    引擎們 = 讀引擎開關()
    程式預設 = 掃程式預設()
    舊表 = 讀分層舊表()
    路線們 = 掃路線順序()
    行 = ['<!-- 本檔由 工具\\開關說明.py 產生，勿手改（改開關說明請改登記檔，改路線請改 引擎.py 的 【路線】 註解，再重跑） -->', '# 功能與路線開關（給第一次看程式的人）', '', '本檔由 `工具\\開關說明.py` 產生，勿手改。來源：`宣告\\引擎服務開關\\*.json`（%d 個開關）、`分層\\開關表.py`（%d 個）、`引擎.py` 的【路線】註解。' % (len(引擎們), len(舊表)), '', '## 一、一題怎麼走（路線順序，掃自 引擎.py 的【路線】註解）', '', '規則：每一路只在前面都拒答（或只有通報）時才被叫；讀不出就往下交；最後的守門只把錯答改拒、不補答。', '']
    for i, (號, 文) in enumerate(路線們, 1):
        行.append(f'{i}. {文}\u3000（引擎.py 第 {號} 行）')
    行 += ['', '路線之外的補充：圖形（`圖形.解`，二維三維概念）是經 `介面\\概念觸發.json` 的「整題解」掛在英文讀解裡被叫的，不在上面順序裡；分割帳在 英文讀解_A1九五／A1百二 內；因果模擬被 造表線、事實表移轉 當後端算帳。', '']
    統計 = {}
    for 檔, 名, 註 in 引擎們:
        d = 判預設(註, 名, 程式預設).split('（')[0]
        統計[d] = 統計.get(d, 0) + 1
    行 += ['## 二、開關表（開關名｜預設｜管什麼｜屬哪條路線）', '', '預設欄先取程式裡 os.environ.get／請求.取 的第二個參數（括號內是檔:行），取不到才從說明文字猜；「未標」＝兩邊都取不到。統計：' + '、'.join((f'{k} {v}' for k, v in sorted(統計.items()))) + '。', '', '### 2.1 引擎服務開關（宣告\\引擎服務開關）', '', '| 開關名 | 預設 | 管什麼 | 屬哪條路線 |', '|---|---|---|---|']
    for 檔, 名, 註 in 引擎們:
        路 = 路線表.get(檔) or f'其他（{檔}）'
        行.append(f'| {名} | {判預設(註, 名, 程式預設)} | {短說(註)} | {路} |')
    行 += ['', '### 2.2 分層求解殼開關（分層\\開關表.py；預設＝嚴檔全關，寬檔／全功能檔才開）', '', '| 開關名 | 預設 | 管什麼 | 屬哪條路線 |', '|---|---|---|---|']
    for 名, (檔, 層, 說, 量) in 舊表.items():
        預 = '嚴檔關；寬檔開' if 檔 == '寬' else '嚴／寬檔關；全功能檔開'
        行.append(f"| {名} | {預} | {說.replace('|', '｜')} | 分層·{層} |")
    行.append('')
    return '\n'.join(行)
if __name__ == '__main__':
    文 = 產生()
    if '--印' in sys.argv:
        print(文)
    else:
        輸出檔.write_text(文, encoding='utf-8')
        print(f'已寫 {輸出檔}（{len(文.splitlines())} 行）')
