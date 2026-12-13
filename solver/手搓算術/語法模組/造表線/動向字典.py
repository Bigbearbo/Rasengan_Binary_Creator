# -*- coding: utf-8 -*-
from functools import lru_cache
import os as _os
try:
    from nltk.corpus import wordnet as _wn
except Exception:
    _wn = None
失錨 = ('give.v.03', 'transfer.v.05', 'remove.v.01', 'consume.v.02', 'destroy.v.01', 'destroy.v.02', 'discard.v.01', 'use.v.03', 'spend.v.02', 'sell.v.01', 'send.v.01', 'lose.v.01', 'lose.v.02', 'damage.v.01', 'kill.v.01', 'abandon.v.01', 'drop.v.01', 'waste.v.01', 'pay.v.01', 'throw.v.01', 'bury.v.01', 'release.v.01', 'break.v.02', 'break.v.05', 'give_up.v.01', 'scatter.v.03', 'spill.v.01', 'burn.v.01', 'burn.v.03', 'melt.v.01', 'give.v.01', 'give.v.08', 'separate.v.07', 'yield.v.12', 'misplace.v.01', 'squash.v.01')
得錨 = ('get.v.01', 'make.v.03', 'create.v.02', 'produce.v.02', 'gather.v.01', 'collect.v.02', 'take.v.04', 'take.v.08', 'receive.v.01', 'win.v.02', 'earn.v.02', 'catch.v.04', 'seize.v.01', 'pick.v.02', 'steal.v.01', 'save.v.02', 'take.v.21', 'create_from_raw_material.v.01', 'bring.v.04')
_虛 = {'can', 'will', 'may', 'must', 'shall', 'do', 'have', 'be', 'need', 'want', 'let', 'like', 'go', 'come', 'say', 'know', 'think', 'plan', 'decide', 'start', 'begin', 'try', 'help'}
門檻 = 0.75
取義 = 2

def _集(名們):
    out = set()
    for n in 名們:
        try:
            out.add(_wn.synset(n))
        except Exception:
            pass
    return out
from 查詢帳 import 記帳 as _記帳

@lru_cache(maxsize=None)
@_記帳('動向字典.查', 是元組=True)
def 查(L, 小品=''):
    if _wn is None or _os.environ.get('造表線_WordNet', '1') == '0':
        return (None, '沒有 WordNet')
    if L in _虛:
        return (None, '助動詞／虛詞')
    if 小品:
        片 = f'{L}_{小品}'
        if not _wn.synsets(片, 'v'):
            return (None, f'WordNet 沒有片語動詞 {L} {小品}')
        方, 說 = _判(片)
        if 小品 == 'up' and 方 == '-' and ('remove.v.01' in 說) or (小品 == 'up' and 方 == '-' and _只因移走(片)):
            return ('+', 'V up：從別處拿起來歸自己（dig up、scoop up）')
        return (方, 說)
    return _判(L.replace(' ', '_'), 擋名詞=True)

def _只因移走(名):
    移 = _集(('remove.v.01',))
    別 = _集(tuple((x for x in 失錨 if x != 'remove.v.01')))
    for s in _wn.synsets(名, 'v')[:2]:
        鏈 = {s} | set(s.closure(lambda z: z.hypernyms()))
        if 鏈 & 別:
            return False
    return any((({s} | set(s.closure(lambda z: z.hypernyms()))) & 移 for s in _wn.synsets(名, 'v')[:2]))

def _判(名0, 擋名詞=False):
    L = 名0
    動次 = sum((l.count() for s in _wn.synsets(名0, 'v') for l in s.lemmas() if l.name().lower() == 名0))
    名次 = sum((l.count() for s in _wn.synsets(名0, 'n') for l in s.lemmas() if l.name().lower() == 名0))
    if 擋名詞 and 名次 > 動次 and (名次 > 0):
        return (None, '這個字主要是名詞（egg、box），不當動詞判')
    失, 得 = (_集(失錨), _集(得錨))
    票 = {'-': 0.0, '+': 0.0, '?': 0.0}
    據 = []
    名 = L.replace(' ', '_')
    義們 = sorted(_wn.synsets(名, 'v'), key=lambda s: -sum((l.count() for l in s.lemmas() if l.name().lower() == 名)))[:取義]
    for s in 義們:
        重 = 1 + sum((l.count() for l in s.lemmas() if l.name().lower() == 名))
        鏈 = {s} | set(s.closure(lambda z: z.hypernyms()))
        a, b = (bool(鏈 & 失), bool(鏈 & 得))
        k = '-' if a and (not b) else '+' if b and (not a) else '?'
        票[k] += 重
        if k != '?':
            據.append(f'{s.name()}{k}{重}')
    總 = sum(票.values())
    有 = 票['-'] + 票['+']
    if not 總 or 有 < 0.5 * 總:
        return (None, f'歸得出方向的詞義不到一半（{據[:4]}）')
    方 = '-' if 票['-'] >= 票['+'] else '+'
    if 票[方] < 門檻 * 有:
        return (None, f"得失兩邊都有（−{票['-']:.0f}／＋{票['+']:.0f}）")
    return (方, f"WordNet 上位詞 −{票['-']:.0f}／＋{票['+']:.0f}／？{票['?']:.0f}：{'、'.join(據[:3])}")
if __name__ == '__main__':
    import sys
    for v in sys.argv[1:]:
        print(v, 查(v))
