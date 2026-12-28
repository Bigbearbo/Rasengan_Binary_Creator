# -*- coding: utf-8 -*-
import re
import 詞形
from 事實種類 import 分不清, 題目沒說
from 分著給的說法 import _數字
_兩種 = re.compile('(?:\\b(?:is|are|was|were)(?: all)?(?: either)?|\\beither) (?:an? )?(?P<甲>[a-z]+(?:-[a-z]+)?) or (?:an? )?(?P<乙>[a-z]+(?:-[a-z]+)?)(?=[.,?]| and\\b|$)')
_都是 = re.compile('\\b(?:each|every|everyone|all|either)\\b', re.I)

def _單(w: str) -> str:
    return 詞形.幹(w.lower()) or w.lower()

def _有(段: str, 種: str) -> bool:
    return any((_單(w) == _單(種) for w in re.findall('[a-z]+(?:-[a-z]+)?', 段.lower())))

def 照題(題: str) -> str:
    if ' or ' not in 題 or not _都是.search(題) or re.search("\\bnot\\b|n't\\b", 題):
        return 題
    import 題文正規
    *句們, 問 = 題文正規.切句(_數字(題))
    if (m := re.match('If (.+), (how many .+)$', 問)):
        句們, 問 = ([*句們, m[1] + '.'], m[2])
    說 = next(((句, m) for 句 in 句們 if _都是.search(句) and (m := _兩種.search(句))), None)
    文 = ' '.join(句們)
    數們 = [*re.finditer('(?<![\\w./$])\\d+(?![\\w/%]|\\.\\d)', 文)]
    if not 說 or len(數們) != 2 or len(re.findall('\\d+', ' '.join([文, 問]))) != 2 or (_單(說[1]['甲']) == _單(說[1]['乙'])):
        return 題
    甲, 乙 = (說[1]['甲'], 說[1]['乙'])
    其他 = ' '.join((句 for 句 in 句們 if 句 is not 說[0]))
    if re.search('\\b(?:more|fewer|then|left(?!-)|added|removed|some|others?|rest|half|times|neither|both)\\b', 其他, re.I):
        return 題
    是 = []
    for m in 數們:
        後 = re.match("(?: [a-z'-]+){1,5}", 文[m.end():])
        後 = '' if not 後 or _兩種.search(文[m.end():m.end() + 60].split('.')[0]) else 後[0]
        是.append([k for k in (甲, 乙) if _有(後, k)])
    if sorted(map(len, 是)) != [0, 1]:
        return 題
    i = 0 if 是[0] else 1
    知, 別 = (是[i][0], 乙 if 是[i][0] == 甲 else 甲)
    全, 幾 = (int(數們[1 - i][0]), int(數們[i][0]))
    if 幾 > 全:
        raise 分不清(題目沒說(f'一共才 {全} 個，{知} 的卻有 {幾} 個'))
    低 = 問.lower()
    if (m := re.search('how many more (.+?) than (.+?)(?: are\\b.*)?\\?', 低)):
        if not ({_有(m[1], 知), _有(m[2], 別)} == {True} or {_有(m[1], 別), _有(m[2], 知)} == {True}):
            return 題
        問的 = 'red marbles than blue marbles' if _有(m[1], 知) else 'blue marbles than red marbles'
        return f'There are {全} marbles. {幾} marbles are red. The rest are blue. How many more {問的} are there?'
    if re.search('\\b(?:more|fewer|less|than|percent|fraction|probability|if)\\b', 低) or not re.search('\\b(?:how many|number of)\\b', 低) or _有(低, 知) == _有(低, 別):
        return 題
    return f"There are {全} marbles. {幾} marbles are red. The rest are blue. How many marbles are {('red' if _有(低, 知) else 'blue')}?"
