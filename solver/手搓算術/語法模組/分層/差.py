# -*- coding: utf-8 -*-
import re
import sys
比較代名詞開 = '--不要A1二三比較代名詞' not in sys.argv
THAN = re.compile('\\bthan\\b')
DIFF = re.compile('\\bdifference (?:in [a-z ]+ )?between\\b')
少字 = re.compile('\\b(fewer|less)\\b')
助動詞 = re.compile('\\b(did|does|do|is|are|was|were|has|have|had|will|would|can|could|should)\\b')
整體字_基 = {'goal', 'target', 'budget', 'total', 'at least', 'minimum', 'need', 'needed', 'required', 'income', 'salary', 'whole', 'full', 'capacity', 'limit', 'planned', 'plan', 'want', 'wanted', 'originally', 'regular', 'usual', 'normal'}
目標名 = {'goal', 'need', 'target', 'threshold', 'require', 'requirement', 'quota', 'want'}
目標標 = {'goal', 'total', 'capacity', 'needed', 'required', 'target', 'full', 'need', 'requirement', 'quota'}
進度名 = {'have', 'sell', 'collect', 'change', 'earn', 'raise', 'save', 'make', 'write', 'read', 'walk', 'try', 'sold', 'do', 'get', 'receive'}
缺字 = re.compile('\\b(need|needs|needed|require|requires|required|should|must|have to|has to|short|to reach|to fill|to fulfill|to finish|to buy|to make)\\b')
時末 = {'now', '現在', '末', 'end', 'after', 'current', 'currently', 'today', 'final', 'finally'}

def than分段(低, 嚴):
    t = re.search('\\bthan\\b(.*)$', 低)
    if not t:
        return None
    前段, 後段 = (低[:t.start()], t.group(1))
    if 嚴:
        m助 = 助動詞.search(後段)
        前段 = re.split('[,;]', 前段)[-1]
        if m助 and 比較代名詞開 and re.fullmatch('\\s*(?:he|she|they|it|we|i|you)\\s*', 後段[:m助.start()]) and re.match('\\s*to\\s+\\w+', 後段[m助.end():]):
            m助 = None
        if m助:
            前段, 後段 = (前段 + ' ' + 後段[m助.start():], 後段[:m助.start()])
    對調 = bool(嚴 and 少字.search(低[:t.start()]))
    return (前段, 後段, 對調)
