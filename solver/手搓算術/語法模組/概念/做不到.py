# -*- coding: utf-8 -*-
import re
_超過 = '(?P<成>\\d{3,})(?:\\.\\d+)?(?:%| percent)'
_式 = ((re.compile(f'(?i){_超過} (?:of (?:the|its|his|her|their|all) (?:[a-z]+ )?[a-z]+s (?:are|were|is|ride|play|like|have|own|walk|wear|bring|drive|passed|chose|prefer)|(?:ride|rode|walk|play|like|wear|own|are|were) )'), '一群裡不可能有 {成}%'), (re.compile(f'(?i)\\b(?:dropped|drops|fell|falls|decreased|decreases|declined|shrank|discounted|reduced|marked down|lost)\\b(?: [a-z]+){{0,3}} by {_超過}'), '不可能少掉 {成}%'), (re.compile(f'(?i){_超過} (?:off|discount)\\b'), '不可能打掉 {成}%'), (re.compile(f'(?i){_超過} (?:[a-z]+ )?(?:solution|mixture|concentration)\\b'), '不可能濃到 {成}%'), (re.compile('(?i)(?:\\b[a-z]+s\\b[^.?]{0,40}\\b(?:holds?|(?<!cost )(?<!price )of|seats?|carr(?:y|ies))|\\b\\d+ (?:[a-z]+ )?[a-z]+s with) (?P<成>0) (?!points?\\b|dollars?\\b|degrees?\\b)(?P<物>[a-z]+)(?: each)?'), '一份 0 個，怎麼分都分不完'))

def 缺什麼(題: str) -> str:
    for 式, 說 in _式:
        if (m := 式.search(題)) and (m['成'] == '0' or int(m['成']) > 100):
            if m['成'] == '0':
                from 概念.認角色 import 讀數
                from 詞形 import 單
                _, _, (問物, _) = 讀數(題)
                if 問物 and 問物 == 單(m['物']):
                    continue
            return 說.format(成=m['成'])
    from 概念.一組幾個 import _是東西
    for m in re.finditer('(?i)(?<![)\\d] )(?<![\\w)\\d.$])-(\\d+) (?!(?:points?|floors?|levels?|stor(?:y|ies)|steps?|units?|balances?|moves?|spaces?|squares?|numbers?|integers?|votes?|strokes?)\\b)([a-z]+s)\\b', 題):
        if _是東西(m[2].lower()):
            return f'{m[2]} 不可能是 -{m[1]} 個'
    return ''
