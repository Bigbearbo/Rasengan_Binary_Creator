# -*- coding: utf-8 -*-
from __future__ import annotations
import difflib
import importlib
import json
import re
import sys
import time
from pathlib import Path
import 螺旋語 as 語
from 螺旋語 import 事實詞, 組信, 拆信, 行, 詞版
本夾 = Path(__file__).resolve().parent
名牌檔 = 本夾 / '模塊名牌.json'
不懂帳 = 本夾 / '模塊_不懂帳.jsonl'

def 載名牌() -> dict:
    return json.loads(名牌檔.read_text(encoding='utf-8'))
_數量字 = None

def _是數量(w: str) -> bool:
    global _數量字
    if _數量字 is None:
        import 數詞
        _數量字 = {*數詞.個, *數詞.十, *數詞.倍, 'point', 'percent', 'and', 'all', 'none', 'half', 'of', 'a', 'an', 'minus', 'negative', 'cents', 'cent'}
    w = w.lower()
    return bool(re.fullmatch('[-−$]?[\\d.,/]+[%％]?', w)) or all((p in _數量字 for p in w.split('-')))

def 改寫問題(前: str, 後: str) -> str:
    切 = lambda s: re.findall("[A-Za-z]+(?:[-'’][A-Za-z]+)*|[$]?\\d[\\d.,/]*\\d[%％]?|[$]?\\d[%％]?|[^\\sA-Za-z\\d]", s)
    甲, 乙 = (切(前), 切(後))
    for 動, a, b, c, d in difflib.SequenceMatcher(None, 甲, 乙, autojunk=False).get_opcodes():
        if 動 == 'equal':
            continue
        舊, 新 = (甲[a:b], 乙[c:d])
        壞 = [w for w in 舊 + 新 if not _是數量(w) and w not in ('$', '%', '％', '-')]
        if 壞:
            return f"動到數量以外的字：{' '.join(舊) or '（無）'} → {' '.join(新) or '（無）'}"
        if not 新 or not 舊:
            return f"數量憑空{('少' if not 新 else '多')}了：{' '.join(舊 or 新)}"
    return ''

def 記不懂(行: str, 題: str):
    with open(不懂帳, 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'時': time.strftime('%m-%d %H:%M:%S'), '不懂': 行, '題': 題}, ensure_ascii=False) + '\n')

def 叫(名: str, 牌: dict):
    檔, 函 = 牌['函式'].split(':')
    return getattr(importlib.import_module(檔), 函)

def 跑(題: str, 鏈=('數字統一', '讀句子', '算答案'), 名牌=None, 記帳=False) -> dict:
    名牌 = 名牌 or 載名牌()
    信, 紀錄 = (組信([行('文', re.sub('\\s*\\n\\s*', ' ', 題.strip()))]), [])

    def 停(誰, 詞, 原):
        句 = 行('不懂', 誰, 詞, 原)
        if 記帳:
            記不懂(句, 題)
        紀錄.append((誰, '停', 句))
        return {'判': '拒', '答': None, '因': 句, '信': 信 + '\n' + 句, '紀錄': 紀錄}
    for 名 in 鏈:
        牌 = 名牌[名]
        版, 行們 = 拆信(信)
        高 = [f'{k}v{v}' for k, v in 版.items() if v > 牌['讀到'].get(k, 0)]
        超 = [w for w in 事實詞(行們) if not (v := 詞版(w)) or v[1] > 牌['讀到'].get(v[0], 0) or w in 牌.get('不會的詞', [])]
        if 高 or 超:
            return 停(名, '、'.join(dict.fromkeys(超)) or '版本 ' + '、'.join(高), next((x for x in 行們 if set(事實詞([x])) & set(超)), 行們[0]))
        回 = 叫(名, 牌)(信)
        if not isinstance(回, str):
            return 停(名, '交回的不是字串', type(回).__name__)
        try:
            _, 新行 = 拆信(回)
        except ValueError as e:
            return 停(名, '信的格式', str(e))
        疑 = 語.取欄(新行, '不懂')
        if 疑:
            信 = 組信(新行)
            return 停(名, 疑[0].get('詞', ''), 疑[0].get('原句', ''))
        不明 = [w for w in 事實詞(新行) if not 詞版(w)]
        if 不明:
            return 停(名, '詞典沒有：' + '、'.join(不明), next((x for x in 新行 if 事實詞([x]) and 事實詞([x])[0] in 不明)))
        if 牌['吃'] == 牌['吐'] == '文':
            前, 後 = (' '.join(語.取(xs, '文')) for xs in (行們, 新行))
            if (問題 := 改寫問題(前, 後)):
                return 停(名, '改寫檢查', 問題)
            if 叫(名, 牌)(回) != 回:
                return 停(名, '改寫檢查', '同一句再跑一次結果不同')
        if 牌['吃'] == 牌['吐'] == '表':
            丟 = [x for x in 行們 if x not in 新行]
            if 丟:
                return 停(名, '刪改了前面的事實', 丟[0])
        紀錄.append((名, 信, 組信(新行)))
        信 = 組信(新行)
    答 = 語.取(拆信(信)[1], '答')
    if len(答) != 1:
        return 停('調度', '沒有唯一答案', '；'.join(答) or '（沒有答）')
    return {'判': '答', '答': 答[0], '因': '', '信': 信, '紀錄': 紀錄}

def _文(信):
    return ' '.join(語.取(拆信(信)[1], '文'))

def 數字統一(信: str) -> str:
    import 數量正規
    新, _, 錯 = 數量正規.正規(_文(信))
    return 組信([行('文', _文(信)), 行('不懂', '數字統一', 錯, _文(信))]) if 錯 else 組信([行('文', 新)])

def 讀句子(信: str) -> str:
    import 指揮前置
    題 = _文(信)
    r = 指揮前置.事實表答(題)
    if r.get('判') != '答' or not r.get('表'):
        因 = str(r.get('因') or '沒有交出事實表')
        return 組信([行('文', 題), 行('不懂', '讀句子', r.get('類') or '沒有表', 因)])
    行們 = [x for x in r['表'].split('\n') if x.strip() and (not x.lstrip().startswith('#'))]
    import 因果模擬
    出 = 因果模擬.模擬('\n'.join(行們))
    信值 = str(出[0]['值']) if len(出) == 1 and 出[0]['判'] == '答' else None
    if 信值 != str(r.get('答')):
        return 組信([行('文', 題), 行('不懂', '讀句子', '有話沒寫進事實表', f"信算出 {信值}，程式答 {r.get('答')} {r.get('單位') or ''}")])
    return 組信(行們)

def 算答案(信: str) -> str:
    import 因果模擬
    行們 = 拆信(信)[1]
    出 = 因果模擬.模擬('\n'.join(行們))
    if len(出) != 1 or 出[0]['判'] != '答':
        return 組信([*行們, 行('不懂', '算答案', '算不出', (出[0].get('拒因') if 出 else '') or '沒有問')])
    return 組信([行('答', 出[0]['值'])])

def 主():
    參 = sys.argv[1:]
    if 參[:1] == ['--檔']:
        import collections
        sys.path.append(str(本夾 / '工具'))
        import 題目入口
        import 指揮前置
        計, 差 = (collections.Counter(), [])
        for i, x in enumerate(題目入口.切題(open(參[1], encoding='utf-8-sig').read()), 1):
            r, 直 = (跑(x['題'], 記帳=True), 指揮前置.事實表答(x['題']))
            a, b = (r['答'], str(直.get('答')) if 直.get('判') == '答' else None)
            計['一樣' if a == b else '不一樣'] += 1
            計['串接 ' + r['判']] += 1
            if a != b:
                差.append((i, a, b, r['因'], x['題']))
        print(dict(計))
        for d in 差:
            print('#%s 串接=%s 直接=%s｜%s｜%s' % d)
        return
    r = 跑(' '.join(參))
    for 名, 前, 後 in r['紀錄']:
        print(f'── {名}\n{後}')
    print('═ 結果：', r['判'], r['答'] or r['因'])
if __name__ == '__main__':
    主()
