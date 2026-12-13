# -*- coding: utf-8 -*-
import sys
import time
from pathlib import Path
from urllib.error import URLError
import 題目入口 as 舊入口
sys.path.insert(0, str(舊入口.MOD))
from 引擎服務 import 呼叫

def 主(入, 出, 連線檔):
    題們 = 舊入口.切題(Path(入).read_text(encoding='utf-8-sig'))
    if not 題們:
        print('題目檔裡沒有題目。')
        return 1
    if any((x.get('卡') or x.get('訂正') for x in 題們)):
        return 舊入口.主(入, 出)
    try:
        from 服務量測 import 釘連線
        連線檔 = 釘連線(連線檔)
        版 = 呼叫(連線檔, '/status', {}, timeout=15)
        行 = [f'解題結果（常駐服務；{len(題們)} 題）', f"程式：{版['code']}／規則：{版['rules']}", '']
        答數, 對數, 錯數 = (0, 0, 0)
        for i, x in enumerate(題們, 1):
            開始 = time.monotonic()
            回條 = 呼叫(連線檔, '/solve', {'question': x['題'], 'rules': 版['rules']})
            if (回條['code'], 回條['rules']) != (版['code'], 版['rules']):
                raise ValueError('服務在本批途中切換了程式或規則')
            r = 回條['result']
            if r.get('欄') == '主' and r.get('答') is not None:
                答數 += 1
                if x['答'] is not None:
                    if 舊入口._同(r['答'], x['答']):
                        對數 += 1
                    else:
                        錯數 += 1
            舊入口.寫一題(行, i, x, r, r.get('讀解') or {}, time.monotonic() - 開始)
            print(f"第 {i}/{len(題們)} 題：{r.get('欄')}", flush=True)
        總 = len(題們)
        有標 = sum((1 for x in 題們 if x['答'] is not None))

        def _比(a, b):
            return f'{a / b * 100:.1f}%' if b else '—'
        摘 = [f'總結：{總} 題｜作答 {答數}（{_比(答數, 總)}）、拒答 {總 - 答數}（{_比(總 - 答數, 總)}）', f'\u3000\u3000有給答案的 {有標} 題：對 {對數}（{_比(對數, 有標)}）、錯 {錯數}（{_比(錯數, 有標)}）、拒 {有標 - 對數 - 錯數}', '', '圖例：✅ 讀懂\u3000❌ 卡住\u3000⚠️ 推測／缺常識\u3000🔎 卡住的句子裡其實讀得到的部分\u3000📣 其他通報', '']
        行[3:3] = 摘
        行.append(摘[0])
        Path(出).write_bytes(('\r\n'.join(行) + '\r\n').encode('utf-8-sig'))
    except (OSError, URLError, ValueError) as e:
        print(f'服務解題未完成：{e}')
        return 2
    return 0
