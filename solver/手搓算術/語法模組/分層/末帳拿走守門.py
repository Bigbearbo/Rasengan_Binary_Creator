# -*- coding: utf-8 -*-
import re
import sys
開 = '--不要K四末帳拿走守門' not in sys.argv
_ask = re.compile('^\\s*ask\\(\\s*have\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,\\s*[?？]\\s*,\\s*([^,()]+?)\\s*\\)\\s*\\)')
_拿 = re.compile('^\\s*(?:take|takes|took|steal|steals|stole)\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,\\s*(\\d+(?:\\.\\d+)?)\\s*[,)]')
螺旋宣告 = [{'名': '末帳拿走守門', '檔': '分層\\末帳拿走守門.py', '階': None, '吃': ['原卡行（ask 行＋take／steal 行）'], '禁': ['不讀參考算法'], '寫': ['拒因 末帳拿走守門：…'], '來源洞': ['#372 K線第四任：train-1496 老實 ask 改 end 後主鏈答翻倍快照 8；train-1969 主鏈不認 take 流入'], '開關': '--不要K四末帳拿走守門', '註': '主鏈帳本收 take 之後就該不再觸發（觸發＝缺積木）'}]

def 檢查(卡行, r):
    if not 開 or not isinstance(r, dict) or r.get('status') != 'ok':
        return None
    from 分層 import 詞形 as W
    asks = [m for l in 卡行 or [] if (m := _ask.match(str(l)))]
    if len(asks) != 1:
        return None
    主, 物, 時 = (asks[0].group(i).strip().lower() for i in (1, 2, 3))
    if 主 in ('-', '—', '所求'):
        return None
    for l in 卡行:
        m = _拿.match(str(l))
        if not m:
            continue
        拿方, 來源, 東西, 數 = (m.group(i).strip().lower() for i in (1, 2, 3, 4))
        if 主 in (來源, 拿方) and W.單數(東西) == W.單數(物):
            return f'末帳拿走守門：所求問 {主} 的 {物}（{時}），卡上 {拿方} 從 {來源} 拿走 {數}（主鏈帳本不收 take／steal）'
    return None

def 守結果(卡行, r):
    why = 檢查(卡行, r)
    if not why:
        return r
    from 分層 import 守門只報告 as _只報
    if _只報.放('末帳拿走', r.get('value'), why):
        return _只報.附(r, [_只報.一筆('末帳拿走', r.get('value'), why)])
    return {'status': '拒', 'reason': why}
