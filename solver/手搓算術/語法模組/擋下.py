# -*- coding: utf-8 -*-
import functools
import json
import re
from pathlib import Path

@functools.lru_cache(1)
def _說法() -> dict:
    表 = json.loads(Path(__file__).with_name('沒答的說法.json').read_text(encoding='utf-8'))
    return {'概念自己說': 表['概念自己說'], '不算': re.compile('|'.join(表['不算'])), **{路: [(re.compile(式, re.S), 說) for 式, 說 in 表[路]] for 路 in ('新', '舊')}}

def 擋(r: dict, 因: str, 類: str='規則守門', 來源=None, 種: str='') -> dict:
    有 = r.get('答') is not None
    算, 單 = (r['答'], r.get('單位')) if 有 else (r.get('算出'), r.get('算出單位'))
    if 算 is not None and '（原答 ' not in 因:
        因 = f'{因}（原答 {算}）'
    return dict(r, 判='拒', 答=None, 因=因, 擋=因, 算出=算, 算出單位=單, 類=類, 擋種=種, 來源=r.get('來源') if 來源 is None else 來源, 單位=None, 答顯示=None, 答句=None)

def 狀態(r: dict) -> str:
    if r.get('判') == '答':
        return '被擋' if r.get('顯示') == '算出' else '回答'
    return '拒答' if 缺什麼(r) else '被擋' if r.get('算出') is not None else '不會'

def _新因(r: dict) -> str:
    return _去原答(str((r.get('新路') or {}).get('因') or r.get('因') or ''))

def _去原答(因: str) -> str:
    return re.sub('（原答 [^）]*）', '', 因).strip()

def _白話(因: str) -> str:
    因 = re.sub('^表對上了但算不出：(?:未定：還缺 [^，]*，)?|【規則守門】|七格·|（S\\d[^）]*）', '', _去原答(因))
    return re.sub('(?:[A-Za-z][^：]*：)?S\\d+\\.\\d+(?:、S\\d+\\.\\d+)* 都對得上', '同樣的事不只一件', 因)

def 缺什麼(r: dict) -> str:
    if r.get('判') == '答':
        return ''
    自己標的 = r.get('沒說') or (r.get('擋') or r.get('因') if r.get('擋種') == '真正的' else '')
    if 自己標的:
        return '' if _說法()['不算'].search((話 := _白話(str(自己標的)))) else 話
    for 誰, 因, 們 in (('', _新因(r), _說法()['新']), ('舊：', _去原答(str(r.get('因') or '')), _說法()['舊'])):
        for 式, 說 in 們:
            if (m := 式.search(因)):
                return 誰 + re.sub('\\{(\\d)\\}', lambda k: m[int(k[1])].strip(" '"), 說)
    return ''

def 卡在哪(r: dict) -> str:
    因 = _新因(r)
    if (r.get('新路') or {}).get('當掉') or r.get('類') == '當掉' or '程式出錯' in 因:
        return '程式出錯了'
    if (m := re.match('(?:描述沒讀懂|問的那句沒讀懂|有句子沒讀懂|描述有一句沒讀懂[^：]*)(?:（(?P<字>.*?)）)?：(?P<句>.+)', 因, re.S)):
        字 = [x for x in (m['字'] or '').split('、') if x and x != 'x' and re.search(f'(?<!\\w){re.escape(x)}(?!\\w)', m['句'])]
        return ('問句' if 因.startswith('問的那句') else f"「{m['句'].strip()}」") + '還沒讀完整' + (f"，沒接上的字：{'、'.join(字)}" if 字 else '')
    if 因.startswith(('問句換不成描述', '問句讀不出')):
        return '這種問法還不會'
    if r.get('算出') is not None:
        return '算出來了，可是檢查沒過，先不答'
    話 = _白話(因) if r.get('新路') else ''
    if re.search('沒說|沒提過|表上沒有|沒用到|看不出來|說不清', 話):
        return f'每一句都讀懂了，卡在：{話}'
    return '每一句都讀懂了，可是還不會算' if 話 else '還不會'

def 概念說怪(題: str) -> str:
    import importlib
    for 名 in _說法()['概念自己說'] if 題 else ():
        檔, _, 支 = 名.partition(':')
        if (話 := getattr(importlib.import_module(檔), 支)(題)):
            return 話
    return ''

def 標態(r: dict, 題: str='') -> dict:
    態 = 狀態(r)
    缺 = 缺什麼(r) if 態 == '拒答' else '' if 態 == '回答' else 概念說怪(題)
    態 = '拒答' if 缺 else 態
    return dict(r, 態='不會' if 態 == '被擋' else 態, 缺什麼=缺, 卡在哪='' if r.get('判') == '答' or 缺 else 卡在哪(r))

def 顯示(r: dict, 模式: str='交卷') -> dict:
    return dict(r, 判='答', 答=r['算出'], 單位=r.get('算出單位'), 顯示='算出') if 模式 == '算出' and r.get('判') != '答' and (r.get('算出') is not None) else r

def _自測() -> None:
    r = 擋({'判': '答', '答': '180', '單位': 'minutes', '表': 't0', '來源': '率'}, 'before meet 是哪件事，題目沒提過')
    assert (r['判'], r['答'], r['算出'], r['來源'], r['表']) == ('拒', None, '180', '率', 't0') and r['因'].endswith('（原答 180）')
    assert (擋(r, '再擋一次')['算出'], 擋(r, '再擋一次')['算出單位']) == ('180', 'minutes')
    看 = 顯示(r, '算出')
    assert 顯示(r) is r and (看['答'], 看['單位'], 狀態(看)) == ('180', 'minutes', '被擋')
    零 = 擋({'判': '答', '答': '0', '單位': 'dollars'}, '沒人買')
    assert 狀態(零) == 狀態(顯示(零, '算出')) == '被擋' and 顯示(零, '算出')['單位'] == 'dollars'
    沒算 = {'判': '拒', '答': None, '因': '讀不懂'}
    assert 顯示(沒算, '算出') is 沒算 and 狀態(沒算) == '不會' and (狀態({'判': '答', '答': '8'}) == '回答')
    某 = lambda 因, **加: {'判': '拒', '答': None, '因': '【漏讀】舊路的話', '新路': {'因': 因}, **加}
    題 = ((某('動了 some，幾個沒說', 沒說='動了 some，幾個沒說'), '拒答', '動了 some，幾個沒說'), (dict(某('描述沒讀懂（all）：They share all the pens.'), 因='【規則守門】「the boy」可能是 Tom、Ben，指誰不明'), '拒答', '舊：「the boy」可能是 Tom、Ben，題目沒說是誰'), (某('box of glove 裡有幾個沒說'), '拒答', '題目沒說 box of glove 裡有幾個'), (擋({'判': '答', '答': '9'}, '【規則守門】問 blue car，題目說的是 red 的', 種='真正的'), '拒答', '問 blue car，題目說的是 red 的'), (擋({'判': '答', '答': '9'}, '幾倍沒進表', 種='臨時'), '不會', '算出來了，可是檢查沒過，先不答'), (某('描述沒讀懂（swapped）：Nora swapped 2 pens for 5 stickers.'), '不會', '「Nora swapped 2 pens for 5 stickers.」還沒讀完整，沒接上的字：swapped'), (某('描述沒讀懂（空2 補不上：沒寫（人））：The rest is painted blue.'), '不會', '「The rest is painted blue.」還沒讀完整'), (某('表上沒有 shelf 的 book'), '不會', '每一句都讀懂了，卡在：表上沒有 shelf 的 book'), (某('表對上了但算不出：未定：還缺 k2'), '不會', '每一句都讀懂了，可是還不會算'), (某('', 新路={'因': '新路當掉：KeyError', '當掉': 'Traceback'}), '不會', '程式出錯了'))
    for 果, 態, 話 in 題:
        出 = 標態(果)
        assert (出['態'], 出['缺什麼'] or 出['卡在哪']) == (態, 話), (出['態'], 出['缺什麼'], 出['卡在哪'], 話)
        assert {k: v for k, v in 出.items() if k not in ('態', '缺什麼', '卡在哪')} == 果
    不懂 = {'判': '拒', '答': None, '因': '新路：描述沒讀懂：x'}
    for 問, 缺 in (('Elena has read 45 pages of a book so far. How many pages has she not read yet?', '題目沒說一共有幾個 pages'), ('A tailor has 70 shirts to iron. How many shirts remain untouched?', '題目沒說 shirts 做好了幾個'), ('There are 25 chairs in a room. None of the chairs are broken. How many unbroken chairs are there?', '')):
        assert (標態(不懂, 問)['態'], 標態(不懂, 問)['缺什麼']) == ('拒答' if 缺 else '不會', 缺), (問, 標態(不懂, 問))
    assert 標態({'判': '答', '答': '8'}, 'A tailor has 70 shirts to iron. How many shirts remain untouched?')['態'] == '回答'
    print(f'擋下 自測：過 {10 + len(題)}／敗 0')
if __name__ == '__main__':
    _自測()
