# -*- coding: utf-8 -*-
from fractions import Fraction as F
from pathlib import Path
import json
import sys
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import 因果模擬 as 核心
相對 = '給方前一拍餘額的比例'
定量 = '定量移轉'
直讀 = {'讀': [相對, 定量], '產': ['移轉', '餘額'], '保不住': {'語意': ['非肯定', '時序未定'], '數學域': ['負數', '零分母']}}
舊版 = {**直讀, '讀': [定量]}
名 = '名 甲 = Ann ; 人\n名 乙 = Bob ; 人\n名 物1 = dollar ; 可分\n'

def 對話(前帳, 事件們, 能力):
    try:
        return _分流(前帳, 事件們, 能力)
    except (核心.拒, ZeroDivisionError):
        return {'拒因': '前帳無法解析', '事實': [], '答案': None}

def _分流(前帳, 事件們, 能力):

    def 拒(原因):
        return {'拒因': 原因, '事實': [], '答案': None}
    唯一 = {}
    for e in 事件們:
        if not e.get('編號') or not e.get('原句'):
            return 拒('缺來源')
        if 唯一.setdefault(e['編號'], e) != e:
            return 拒('同號異義')
    if len(唯一) != 1:
        return 拒('限一事件')
    e = next(iter(唯一.values()))
    if set(e) != {'編號', '原句', '給', '收', '比例', '語意', '已讀完'} or e['語意'] != '肯定':
        return 拒('降階不可保真')
    if e['已讀完'] is not True:
        return 拒('時序未定')
    a, b = (e['給'], e['收'])
    if (a, b) not in [('甲', '乙'), ('乙', '甲')]:
        return 拒('對象不符')
    try:
        r = F(e['比例'])
    except ZeroDivisionError:
        return 拒('零分母')
    except (TypeError, ValueError):
        return 拒('比例未明')
    if not 0 <= r <= 1:
        return 拒('超出餘額範圍')
    if not {相對, 定量}.intersection(能力['讀']):
        return 拒('無可用讀法')
    if any((not x.startswith(('量 ', 't0 ', 't1 ')) for x in 前帳.splitlines())):
        return 拒('前帳格式不符')
    前 = 名 + 前帳 + '\n'
    問 = '問 甲.物1@t2\n問 乙.物1@t2'
    if 相對 in 能力['讀']:
        文 = 前 + f'量 支出 = ?\nt2 比較(支出, {a}.物1@t1, 物1, 倍 {r})\nt2 移轉({a} -> {b}, 物1, 支出)\n問 支出\n' + 問
        結 = 核心.模擬(文)
        if any((x['值'] is None for x in 結)):
            return 拒('餘額未確定')
        量, 甲, 乙 = [x['值'] for x in 結]
        推導 = f'{a}.物1@t1 × {r} = {量}'
    else:
        前值 = 核心.模擬(前 + '問 甲.物1@t1\n問 乙.物1@t1')
        if any((x['值'] is None for x in 前值)):
            return 拒('餘額未確定')
        帳 = dict(zip('甲乙', [x['值'] for x in 前值]))
        量 = 帳[a] * r
        推導 = f'{a}.物1@t1 = {帳[a]}，{帳[a]} × {r} = {量}'
        文 = 名 + ''.join((f't1 量({人}, 物1, {值})\n' for 人, 值 in 帳.items())) + f't2 移轉({a} -> {b}, 物1, {量})\n' + 問
        甲, 乙 = [x['值'] for x in 核心.模擬(文)]
        if 甲 is None or 乙 is None:
            return 拒('定量記帳失敗')
    return {'事實': [('移轉', e['編號'], 't2', a, b, '物1', str(量))], '答案': [str(甲), str(乙)], '拒因': None, '來源': dict(e), '前帳': 前帳, '推導': 推導, '送入': 文}

def 自測():
    前 = '量 總 = 120\n量 初甲 = ?\n量 初乙 = ?\nt0 加總(總, 初甲, 初乙)\nt0 比較(初甲, 初乙, 物1, 倍 2/3)\nt0 量(甲, 物1, 初甲)\nt0 量(乙, 物1, 初乙)'
    例 = {'編號': 'E1', '原句': '甲給乙自己當時的四分之一', '給': '甲', '收': '乙', '比例': '1/4', '語意': '肯定', '已讀完': True}
    for 名稱, 帳, 列, 期 in [('正向', 前, [例], ('12', '36', '84')), ('反向', 前, [dict(例, 給='乙', 收='甲', 原句='乙給甲自己當時的四分之一')], ('18', '66', '54')), ('重送', 前, [例, dict(例)], ('12', '36', '84')), ('後補', 前 + '\nt1 移轉(外 -> 甲, 物1, 8)', [例], ('14', '42', '86')), ('換來源', 't0 量(甲, 物1, 10)\nt0 量(乙, 物1, 2)', [例], ('5/2', '15/2', '9/2')), ('零額', 't0 量(甲, 物1, 0)\nt0 量(乙, 物1, 7)', [例], ('0', '0', '7')), ('缺收方', 't0 量(甲, 物1, 48)', [例], '餘額未確定'), ('錯欄', 't0 假事件(甲)', [例], '前帳無法解析'), ('未知', 前.replace('120', '?'), [例], '餘額未確定'), ('否定', 前, [dict(例, 語意='否定', 原句='甲沒有給乙自己當時的四分之一')], '降階不可保真'), ('多條件', 前, [dict(例, 上限='10')], '降階不可保真'), ('未完', 前, [dict(例, 已讀完=False)], '時序未定'), ('零分母', 前, [dict(例, 比例='1/0')], '零分母'), ('負數', 前, [dict(例, 比例='-1/4')], '超出餘額範圍'), ('衝突', 前, [例, dict(例, 比例='1/3')], '同號異義')]:
        x, y = [對話(帳, 列, c) for c in (直讀, 舊版)]
        assert all((x[k] == y[k] for k in ('事實', '答案', '拒因'))), (名稱, x, y)
        if isinstance(期, str):
            assert x['拒因'] == 期 and (not x['事實']) and (x['答案'] is None), 名稱
        else:
            assert (x['事實'][0][-1], *x['答案']) == 期, (名稱, x)
            assert '比較(' not in y['送入'] and '支出' not in y['送入']
            for z in (x, y):
                assert z['來源'] == 列[0] and z['送入'].count('t2 移轉(') == 1
        print(json.dumps([名稱, x, y], ensure_ascii=False))
if __name__ == '__main__':
    自測()
