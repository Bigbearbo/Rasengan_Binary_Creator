# -*- coding: utf-8 -*-
from __future__ import annotations
import 移轉字
import 移轉部件
import 螺旋語 as 語
import 詞形
from 概念 import 場合動詞
_收 = {'拿到'}
_標準 = {'過去': 'received', '三': 'receives', '原': 'receive', 'ing': 'receiving'}

def 判斷(行們: list) -> list:
    行們 = list(行們)
    主 = {d['號']: d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '主'}
    類 = {d['號']: d for d in 語.取欄(行們, '類')}
    try:
        寫的 = 移轉部件.讀(行們)
    except Exception:
        寫的 = [語.行('不懂', '移轉', '讀不清', '')]
    進出 = {d['動號']: d for d in 語.取欄(寫的, '進出')}
    出 = []
    for v in 語.取欄(行們, '動'):
        號, d = (v['號'], 進出.get(v['號']))
        看 = 場合動詞.看(行們, v)
        if 看.get('向') == '不是' or (not 看 and any((x.startswith(f'類｜{號}｜做出｜') for x in 行們))):
            continue
        if d:
            哪 = '收到' if d['去'] == 主.get(號) or (主.get(號) == '空' and d['去'] not in ('外', '沒寫')) else '給出' if d['來'] == 主.get(號) else '分不出'
            if v['原形'] in 移轉字.字['找到']:
                哪 = '分不出'
            出.append({'動號': 號, '動': v['原形'], '哪種': 哪, '從': d['來'], '給': d['去'], '依據': '移轉部件'})
        elif 看.get('向') == '得':
            出.append({'動號': 號, '動': v['原形'], '哪種': '收到', '從': '沒說', '給': 主.get(號, ''), '依據': '場合動詞', '連': 看.get('依據', '')})
        elif 類.get(號, {}).get('型別', 類.get(號, {}).get('類', '')) in _收 or any(('｜拿到｜' in x for x in 行們 if x.startswith(f'類｜{號}｜'))):
            出.append({'動號': 號, '動': v['原形'], '哪種': '分不出' if 語.取欄(寫的, '不懂') else '收到', '從': '沒說', '給': 主.get(號, ''), '依據': '動作類'})
    return 出

def 標準說法(句: str, 行們=None) -> tuple:
    import 接基本行
    行們 = list(行們 if 行們 is not None else 接基本行.基本行(句))
    人 = {d['號'] for d in 語.取欄(行們, '詞')} | {d['號'] for d in 語.取欄(行們, '代')}
    被動 = {d['號'] for d in 語.取欄(行們, '角') if d['寫的'] == '被動'}
    動 = {d['號']: d for d in 語.取欄(行們, '動')}
    換 = []
    for f in 判斷(行們):
        v = 動[f['動號']]
        if f['哪種'] != '收到' or v['號'] in 被動 or v['原形'] == 'receive' or (not str(v['位']).isdigit()) or (' ' in v['原字']):
            continue
        字 = v['原字'].lower()
        形 = 詞形.動詞變化(v['原形']) or {}
        樣 = 'ing' if 字.endswith('ing') else '三' if 字 == 形.get('三') else '原' if 字 == v['原形'] and v['時態'] != '過去' else '過去'
        連 = f" {f['連']}" if f.get('連') else ''
        if not 句.startswith(連, int(v['位']) + len(v['原字'])):
            continue
        換.append((int(v['位']), len(v['原字'] + 連), _標準[樣], v['原字']))
    for 位, 長, 新, _ in sorted(換, reverse=True):
        句 = 句[:位] + 新 + 句[位 + 長:]
    return (句, [x[3] for x in sorted(換)])

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    import 詞形
    問的 = {d['原形'] for d in 語.取欄(接基本行.基本行(問), '動')}
    新 = [x if 問的 & {詞形.動詞原形(w.lower()) or w.lower() for w in 換了} else y for x in 身 for y, 換了 in [標準說法(x)]]
    return ' '.join([*新, 問]) if 新 != 身 else 題
