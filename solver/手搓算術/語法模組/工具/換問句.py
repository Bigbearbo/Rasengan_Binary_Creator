# -*- coding: utf-8 -*-
import json
import os
import sys
from fractions import Fraction
_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [_根]
os.chdir(_根)
sys.stdout.reconfigure(encoding='utf-8')
import 指揮
import 每句出事實
_錄: list = []
_原逐句讀, _原讀一句, _原讀問 = (每句出事實._逐句讀, 每句出事實._讀一句, 每句出事實._讀問)

def _寫表(讀者) -> list:
    簿 = 讀者.簿
    return [' '.join(map(str, f)) for f in 簿.事實] + [f'量 {k} = {v}' for k, v in 簿.量名.items()]

def _逐句讀(q):
    _錄.append({'句': 每句出事實._句們(q)[:-1], '表': None, '停': None})
    return _原逐句讀(q)

def _讀一句(讀者, i, s, *餘, **名餘):
    因 = _原讀一句(讀者, i, s, *餘, **名餘)
    if 因 and _錄 and (_錄[-1]['停'] is None) and (_錄[-1]['表'] is None):
        _錄[-1].update(表=_寫表(讀者), 停=f'{s}（{因}）')
    return 因

def _讀問(讀者, 問句, *餘, **名餘):
    if _錄 and _錄[-1]['表'] is None:
        _錄[-1]['表'] = _寫表(讀者)
    return _原讀問(讀者, 問句, *餘, **名餘)
每句出事實._逐句讀, 每句出事實._讀一句, 每句出事實._讀問 = (_逐句讀, _讀一句, _讀問)

def 問一次(描述: str, 問: str) -> tuple:
    _錄.clear()
    每句出事實.讀跡表.clear()
    r = 指揮.解一題(描述 + ' ' + 問)
    句數 = len(每句出事實._句們(描述))
    有 = [x for x in _錄 if x['表'] is not None and len(x['句']) >= 句數]
    完 = [x for x in 有 if x['停'] is None]
    return (r, (完 or 有 or [{'句': [], '表': [], '停': '沒走逐句讀'}])[0])

def 新入口問一次(描述: str, 問: str) -> tuple:
    import 描述入口
    r = 描述入口.解(描述 + ' ' + 問)
    return ({**r, '答者': '描述入口'}, {'句': [], '表': r['行們'], '停': r['因'] if r['因'].startswith('描述沒讀懂') else None})

def 判(r: dict, 標: str) -> str:
    if 標 is None:
        return '不判'
    if r.get('判') != '答':
        return '對' if 標 == '拒' else '拒'
    if 標 == '拒':
        return '錯'
    try:
        return '對' if Fraction(str(r['答'])) == Fraction(標) else '錯'
    except ValueError:
        return '對' if str(r['答']) == 標 else '錯'

def 跑(題檔: str, 只: str | None=None, 細: bool=False, 問一次=問一次) -> dict:
    計 = {'問': 0, '對': 0, '錯': 0, '拒': 0, '不判': 0, '比': 0, '表同': 0, '段': 0, '整段表同': 0, '描述讀完': 0}
    組計 = {}
    for 行 in open(題檔, encoding='utf-8'):
        段 = json.loads(行)
        if 只 and 只 != 段['名']:
            continue
        print(f"◆ {段['名']}｜{段['描述']}")
        計['段'] += 1
        基, 全同 = (None, True)
        for 問, 標 in 段['問']:
            r, 跡 = 問一次(段['描述'], 問)
            果 = 判(r, 標)
            計['問'] += 1
            計[果] += 1
            計['描述讀完'] += 跡['停'] is None
            答 = r.get('答') if r.get('判') == '答' else '拒：' + str(r.get('因'))[:90]
            比 = ''
            if 基 is None:
                基 = 跡
                if '組' in 段:
                    組計.setdefault(段['組'], {'對': 0, '錯': 0, '拒': 0})[果] += 1
            else:
                同 = sorted(跡['表']) == sorted(基['表']) and 跡['停'] == 基['停']
                計['比'] += 1
                計['表同'] += 同
                全同 = 全同 and 同
                比 = '表相同' if 同 else '表不同'
            print(f"   {果}｜{問}｜標 {標}｜{答}｜{r.get('答者') or '-'}｜{比}")
            if 比 == '表不同':
                for 頭, 甲, 乙 in (('句', 基['句'], 跡['句']), ('帳', 基['表'], 跡['表'])):
                    for x in 甲:
                        if x not in 乙:
                            print(f'      － {頭} {x}')
                    for x in 乙:
                        if x not in 甲:
                            print(f'      ＋ {頭} {x}')
                if 基['停'] != 跡['停']:
                    print(f"      停在：{基['停'] or '讀完'} → {跡['停'] or '讀完'}")
        計['整段表同'] += 全同
        if 基 and 基['停']:
            print(f"   描述沒讀完：{基['停']}")
        if 細 and 基:
            for x in 基['表']:
                print('     ', x)
    for 組, 數 in 組計.items():
        print(f'組 {組}：' + '、'.join((f'{k} {v}' for k, v in 數.items())))
    print(f"\n{計['段']} 段 {計['問']} 問：對 {計['對']}、錯 {計['錯']}、拒 {計['拒']}{('、沒標答只比表 ' + str(計['不判']) if 計['不判'] else '')}；表跟該段第一問相同 {計['表同']}/{計['比']}（整段都相同 {計['整段表同']}/{計['段']} 段）；描述全部讀完的 {計['描述讀完']}/{計['問']} 問")
    return 計
if __name__ == '__main__':
    參 = sys.argv[1:]
    只 = 參[參.index('--名') + 1] if '--名' in 參 else None
    檔 = [x for x in 參 if x.endswith('.jsonl')]
    跑(檔[0] if 檔 else os.path.join('分層', '換問句_1223.jsonl'), 只, '--細' in 參, 新入口問一次 if '--新入口' in 參 else 問一次)
