# -*- coding: utf-8 -*-
import json
from pathlib import Path
import re
HERE = Path(__file__).resolve().parent
A = json.loads((HERE / '關係對應-W70.json').read_text(encoding='utf-8'))
HAND = {'所求': ('問題單位', {'單位': 'unit'}), 'scaled_difference': ('線性比較', {'目標': 'role', '基準': 'reference', '倍': 'coefficient', '差': 'offset'}), 'known_quantity': ('擁有', {'主體': 'role', '值': 'amount'}), 'resolved_quantities': ('略過', {}), 'comparison_scope': ('略過', {}), 'named_quantity_query': ('名稱問題', {}), 'linear_quantity_query': ('加總問題', {}), 'quantity_view': ('加總問題', {}), 'cash_relation_query': ('加總問題', {}), 'type:holding': ('擁有', {'主體': 'owner', '物': 'item', '值': 'value'}), 'type:comparison': ('運算比較', {'目標': 'owner', '基準': 'reference', '物': 'item'}), 'type:query': ('運算問題', {}), 'rule:nested_comparison': ('巢狀比較', {}), 'rule:initial': ('擁有', {'主體': 'owner', '物': 'u', '值': 'n'}), 'rule:query': ('問句補', {'物': 'unit'}), '目標量': ('目標', {'主體': 'subject', '物': 'unit', '值': 'expression'}), '已完成或可用量': ('進度', {'主體': 'subject', '物': 'unit', '值': 'expression'}), '目標與進度觀察': ('還差問題', {'物': 'output_unit'}), 'opening_balance': ('擁有', {'主體': 'owner', '物': '=dollar', '值': 'amount'}), 'purchase_charge': ('購買', {'買方': 'buyer', '物': 'item', '數量': 'count', '單價': 'price'}), 'money_query': ('錢問題', {'主體': 'owner'}), '期初庫存': ('擁有', {'主體': 'owner', '物': 'item', '值': 'quantity'}), '庫存移動': ('庫存移動', {}), 'requested_view': ('檢視問題', {}), 'complement_query': ('檢視問題', {}), 'group_query': ('檢視問題', {}), 'container_query': ('檢視問題', {}), 'initial_cohort': ('擁有', {'主體': 'owner|location', '物': 'item', '值': 'amount'}), 'cohort_withdrawal': ('比例取出', {}), 'fraction_pool_opening': ('擁有', {'主體': 'owner', '物': 'pool_unit', '值': 'stated'}), 'fraction_pool_movement': ('比例池', {}), 'fraction_ledger_query': ('錢問題_池', {}), 'sample_group': ('樣本', {}), 'sample_query': ('樣本問題_總', {}), 'cohort_total': ('群體總數', {}), 'cohort_subgroup': ('子群', {}), 'cohort_selection': ('子群問題', {}), '原始總量': ('擁有', {'主體': 'subject', '物': 'unit', '值': 'quantity'}), '比例分項': ('比例分項', {}), 'distinct_counted_lot': ('計數批', {}), 'member_count': ('成員數', {}), 'container_lot': ('容器批', {}), 'independent_rate_product': ('賣出', {}), '單位率': ('單位率', {'分子單位': 'numerator_unit', '分母單位': 'denominator_unit', '分子值': 'numerator', '分母值': 'denominator'}), '數量': ('數量', {'值': 'quantity', '單位': 'unit'}), 'before': ('擁有', {'主體': 'account', '物': 'unit', '值': 'value'}), 'aggregate_observation': ('合計比較', {}), '總量': ('總量', {}), '仿射關係': ('仿射', {}), '每件價格': ('每件價格', {}), 'known_state': ('狀態', {}), 'percentage_transition': ('百分比變化', {}), 'requested_quantity': ('狀態問題', {}), '觀測庫存': ('觀測庫存', {}), 'price_observation': ('價格觀察', {}), 'price_adjustment': ('價格調整_總', {}), '原始分類集合': ('分類全集', {}), '互斥集合': ('互斥集合', {}), '分類觀察': ('分類問題', {}), '期初量': ('期初量', {}), '已知移動': ('已知移動', {}), '未知移動': ('未知移動', {}), '期末量': ('期末量', {}), '線性補量': ('略過', {}), '情境': ('略過', {}), 'affine_closure_query': ('名稱問題', {}), 'type:timed_contribution': ('計時產出', {}), 'difference': ('產出差', {}), '製品數量': ('製品數量', {}), '每批耗材': ('每批耗材', {}), 'phased_stock_flow': ('階段流', {}), 'phased_stock_query': ('階段流問題', {}), 'observed_stage': ('略過', {}), 'transfer_action': ('略過', {}), '外層批量': ('外層批量', {}), '每組關係': ('每組關係', {}), 'denomination': ('面額', {}), 'denomination_query': ('面額問題', {}), 'route_leg': ('路段', {}), 'route_total_bound': ('路程總長', {}), 'serial_route_query': ('路程問題', {}), '矩形面積': ('矩形', {}), '從同一卷布扣除': ('扣除標記', {}), 'opening': ('期初', {}), 'transfer': ('轉帳', {}), 'query': ('結餘問題', {}), 'ledger_scope': ('略過', {}), 'priced_item': ('標價', {}), 'purchase_count': ('購買數', {}), 'receipt_projection': ('收據問題', {}), 'price_query': ('價格問題', {}), 'solve_single_variable': ('略過', {}), '由終量回推': ('略過', {}), '同一活動範圍': ('略過', {}), '購買背景': ('略過', {})}
for r in ('age_comparison', 'observed_age', 'age_at_time', 'scaled_age_comparison', 'combined_ages', 'elliptic_age', 'coincident_age_milestone', 'age_at_birth', 'scaled_age_observation'):
    HAND['rule:' + r] = ('年齡', {})

def parse_text(t):
    out = {}
    for part in re.split('[；;]', t or ''):
        m = re.match('\\s*([\\w\\[\\]./+＋]+?)\\s*→\\s*(.+)', part)
        if m:
            out[m.group(2).strip()] = m.group(1).strip()
    return out
rows = {}
for x in A['種類']:
    k = x['relation']
    ent = {'概念': x['概念'], '類別': x['類別'], '卡數': x['卡數'], '題數': x['題數'], 'A階段序': x['序'], '參數對應文字': x['參數對應']}
    if x['序'] < 300:
        ent['欄位'] = parse_text(x['參數對應'])
        ent['處理'] = '略過' if x['類別'] in ('結構標記', '推導產物') else 'todo'
        ent['來源'] = 'A 階段文字自動拆'
    else:
        ent['處理'] = '略過' if x['類別'] in ('結構標記', '推導產物') else 'todo'
        ent['來源'] = '300 名外，未拆欄位'
    rows[k] = ent
for k, (h, f) in HAND.items():
    ent = rows.setdefault(k, {'概念': '', '來源': ''})
    ent.update({'處理': h, '欄位': f, '來源': '手寫（可執行）'})
for k in ('<字串>',):
    rows.setdefault(k, {})['處理'] = '略過'
doc = {'摘要': 'W70 關係卡 → 資訊句的機器可讀欄位對應（#332 B）。處理＝轉換.py 的 h_<處理>；欄位＝概念參數→卡欄位。', '產生': 'Claude子代理（程式腦v0）2026-11-25，建欄位對應.py', '統計': {'種類': len(rows), '手寫可執行': sum((1 for v in rows.values() if v.get('來源') == '手寫（可執行）')), '前300拆欄位': sum((1 for v in rows.values() if v.get('來源') == 'A 階段文字自動拆')), 'todo': sum((1 for v in rows.values() if v.get('處理') == 'todo')), '略過': sum((1 for v in rows.values() if v.get('處理') == '略過'))}, '種類': rows}
(HERE / '欄位對應.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(doc['統計'], ensure_ascii=False))
