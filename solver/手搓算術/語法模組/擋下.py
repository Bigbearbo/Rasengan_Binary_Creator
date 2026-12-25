# -*- coding: utf-8 -*-
def 擋(r: dict, 因: str, 類: str='規則守門', 來源=None, 種: str='') -> dict:
    有 = r.get('答') is not None
    算, 單 = (r['答'], r.get('單位')) if 有 else (r.get('算出'), r.get('算出單位'))
    if 算 is not None and '（原答 ' not in 因:
        因 = f'{因}（原答 {算}）'
    return dict(r, 判='拒', 答=None, 因=因, 擋=因, 算出=算, 算出單位=單, 類=類, 擋種=種, 來源=r.get('來源') if 來源 is None else 來源, 單位=None, 答顯示=None, 答句=None)

def 狀態(r: dict) -> str:
    if r.get('判') == '答':
        return '被擋' if r.get('顯示') == '算出' else '回答'
    return '被擋' if r.get('算出') is not None else '拒答'

def 顯示(r: dict, 模式: str='交卷') -> dict:
    return dict(r, 判='答', 答=r['算出'], 單位=r.get('算出單位'), 顯示='算出') if 模式 == '算出' and 狀態(r) == '被擋' else r

def _自測() -> None:
    r = 擋({'判': '答', '答': '180', '單位': 'minutes', '表': 't0', '來源': '率'}, 'before meet 是哪件事，題目沒提過')
    assert (r['判'], r['答'], r['算出'], r['來源'], r['表']) == ('拒', None, '180', '率', 't0') and r['因'].endswith('（原答 180）')
    assert (擋(r, '再擋一次')['算出'], 擋(r, '再擋一次')['算出單位']) == ('180', 'minutes')
    看 = 顯示(r, '算出')
    assert 顯示(r) is r and (看['答'], 看['單位'], 狀態(看)) == ('180', 'minutes', '被擋')
    零 = 擋({'判': '答', '答': '0', '單位': 'dollars'}, '沒人買')
    assert 狀態(零) == 狀態(顯示(零, '算出')) == '被擋' and 顯示(零, '算出')['單位'] == 'dollars'
    沒算 = {'判': '拒', '答': None, '因': '讀不懂'}
    assert 顯示(沒算, '算出') is 沒算 and 狀態(沒算) == '拒答' and (狀態({'判': '答', '答': '8'}) == '回答')
    print('擋下 自測：過 6／敗 0')
if __name__ == '__main__':
    _自測()
