# -*- coding: utf-8 -*-
import re
from 基本.查 import 字式

def 又一段多快(題: str) -> str:
    if ' and ' not in 題.lower():
        return 題
    import 數詞
    from 事實_做量 import 單位長時
    from 事實種類 import 分不清, 題目沒說
    數 = '(?:\\d+(?:[./]\\d+)?|' + '|'.join(map(re.escape, 數詞.整數詞(百=False, 打=False))) + ')'
    另 = 字式('又一份')
    每 = 字式('每一個')
    式 = f"(?P<頭>[a-z ]+? for (?:{數}|an?) (?P<時>[a-z]+) at {數} (?P<尺>(?P<長>[a-z]+) {每} (?P<每>[a-z]+))) and {另} (?P<久>[a-z]+)(?: at (?P<快>{數})(?P<明寫> [a-z]+ per [a-z]+)?)?(?P<同> at the (?:{字式('一模一樣')}) (?:{字式('快慢的名字')}))?\\.(?P<問> [^.!?]+[.?])"
    合 = re.fullmatch(式, 題, re.I)
    if not 合:
        return 題
    問平均 = re.search(f"\\b{字式('跟前面一樣快')} {字式('快慢的名字')}\\b", 合['問'], re.I)
    if re.search(f"\\b(?:{字式('接兩件事')}|and|or|while|if|not|never)\\b", 合['頭'], re.I):
        return 題
    if 單位長時(合['長'])[0] != '長' or 單位長時(合['每'])[0] != '時':
        return 題
    if any((單位長時(合[k])[0] != '時' for k in ('時', '久'))):
        return 題
    if not 合['快'] and (合['同'] or re.search(f" if (?:(?!\\b(?:not|never)\\b|n't)[^?])*\\b(?:{字式('一模一樣')}) (?:{字式('快慢的名字')})\\?$", 合['問'], re.I)):
        前快 = re.findall(f' at ({數}) ', 合['頭'])[-1]
        問 = re.sub(' if [^?]*\\?$', '?', 合['問'])
        return f"{合['頭']} and for one {合['久']} at {前快} {合['尺']}.{問}"
    if 合['快'] and 合['同']:
        return 題
    if not 合['快']:
        問多遠 = re.search('\\bhow far\\b', 合['問'], re.I) or ((m := re.search('\\bhow many ([a-z]+)', 合['問'], re.I)) and 單位長時(m[1])[0] == '長')
        if not (問平均 or 問多遠) or re.search(f"\\bfirst\\b|\\b{字式('接著那段', '原來那些', '最後那幾段', '往前', '旁邊')}\\b", 合['問'], re.I):
            return 題
        raise 分不清(題目沒說('又走了一段，沒說後一段多快，算不出整趟'))
    尺 = 合['明寫'] or ' ' + 合['尺']
    if 尺.strip().lower() != 合['尺'].lower():
        return 題
    return f"{合['頭']} and for one {合['久']} at {合['快']}{尺}.{合['問']}"
