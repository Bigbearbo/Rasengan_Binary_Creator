# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import os
import sys
import time
帳檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '翻不出帳.jsonl')

def _寫行(行):
    文 = json.dumps(行, ensure_ascii=False, default=str)
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '團隊系統'))
        import 鎖追加
        鎖追加.追加(帳檔, 文)
    except ImportError:
        with open(帳檔, 'a', encoding='utf-8', newline='\n') as f:
            f.write(文 + '\n')
門檻預設 = 5
缺種們 = ('事實種', '欄位', '領域包')

def 記(線, 題號, 原句, 內部, *, 缺種, 缺, 註=''):
    行 = {'時': time.strftime('%m-%d %H:%M:%S'), '線': 線, '題號': 題號, '原句': 原句, '內部': 內部 if isinstance(內部, (str, int, float, list, dict)) else str(內部), '缺種': 缺種, '缺': 缺, '註': 註}
    _寫行(行)
    return 行

def 記長寫(線, 題號, 原句, 長寫內容, 形狀, 建議短詞='', 註=''):
    行 = {'時': time.strftime('%m-%d %H:%M:%S'), '種': '長寫', '線': 線, '題號': 題號, '原句': 原句, '長寫': 長寫內容 if isinstance(長寫內容, (str, list)) else str(長寫內容), '形狀': 形狀, '建議短詞': 建議短詞, '註': 註}
    _寫行(行)
    return 行

def 讀帳():
    if not os.path.exists(帳檔):
        return []
    out = []
    with open(帳檔, encoding='utf-8-sig') as f:
        for l in f:
            if l.strip():
                try:
                    out.append(json.loads(l))
                except json.JSONDecodeError:
                    continue
    return out

def 統計(門檻=門檻預設, 線=None):
    組 = collections.defaultdict(lambda: {'題': set(), '線': set()})
    for d in 讀帳():
        if 線 and d.get('線') != 線:
            continue
        k = ('長寫', d.get('形狀') or '?') if d.get('種') == '長寫' else (d.get('缺種') or '?', d.get('缺') or '?')
        組[k]['題'].add(d.get('題號') or d.get('原句'))
        組[k]['線'].add(d.get('線') or '?')
    out = [(k[0], k[1], len(v['題']), sorted(v['線']), sorted(map(str, v['題']))[:3], len(v['題']) >= 門檻) for k, v in 組.items()]
    return sorted(out, key=lambda x: (-x[2], x[0], x[1]))

def _主(argv):
    if not argv or argv[0] != '統計':
        print(__doc__)
        return 0
    門檻 = int(argv[argv.index('--門檻') + 1]) if '--門檻' in argv else 門檻預設
    線 = argv[argv.index('--線') + 1] if '--線' in argv else None
    列 = 統計(門檻, 線)
    if not 列:
        print(f'翻不出帳：空（{帳檔}）')
        return 0
    print(f'翻不出帳：{sum((r[2] for r in 列))} 題次、{len(列)} 個缺口（門檻 {門檻} 題）')
    for 種, 缺, n, 線們, 例, 到 in 列:
        print(f"{('★到門檻 ' if 到 else '        ')}{種}｜{缺}：{n} 題（{'、'.join(線們)}）例 {'、'.join(例)}")
    到們 = [r for r in 列 if r[5]]
    if 到們:
        print(f'\n到門檻 {len(到們)} 個 → 長寫同形：設計高級詞（展開＝原長寫，附自動比對測試）；未交同缺口：設計新底層詞／欄位；版本號 +1、通知各線補翻譯（積木螺旋語.md 22.9）')
    return 0
if __name__ == '__main__':
    sys.exit(_主(sys.argv[1:]))
