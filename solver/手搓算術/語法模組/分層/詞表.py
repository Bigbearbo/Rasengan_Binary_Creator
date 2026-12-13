# -*- coding: utf-8 -*-
錢核心 = frozenset({'dollar', 'usd', '$', 'money', 'buck'})
錢複數 = frozenset({'dollars', 'bucks'})
硬幣 = frozenset({'cent', 'penny', 'nickel', 'dime', 'quarter'})
價名 = frozenset({'price', 'cost', 'fee', 'salary', 'wage', 'allowance'})
錢字_方言 = set(錢核心 | 錢複數 | {'錢'})
錢字_一錢帳 = set(錢核心 | 錢複數)
錢族_差多 = set(錢核心 | {'cent'})
錢字_改所求 = set(錢核心 | {'cent', 'euro', 'penny', 'pound sterling'})
錢詞_動詞收表 = set(錢核心 - {'usd'} | 硬幣 | 價名)
錢名_量綱鏈 = set(錢核心 | 錢複數 | {'cash'})
起核心 = frozenset({'before', 'originally', 'initially', 'at first', 'at the start'})
起廣 = 起核心 | {'initial', 'first', 'beginning', 'start', 'original'}
今核心 = frozenset({'now', 'left', 'in the end', 'afterwards'})
今廣 = 今核心 | {'after', 'later', 'final', 'finally', 'end', 'remaining'}
起詞序 = ('before', 'full', 'originally', 'initially', 'initial', 'at first', 'first', 'beginning', 'start', 'at the start', 'to begin', 'began', 'original', 'to start', 'in the beginning', 'begin', 'start of the day', 'beginning of the year', 'had')
今詞序 = ('after', 'afterwards', 'afterward', 'later', 'final', 'finally', 'end', 'at the end', 'in the end', 'then', 'after all', 'remaining', 'left', 'now', 'today', 'total', 'currently', 'current', 'remain', 'left over', 'leftover', 'end of the day', 'end of the week', 'end of the year')

def _依序(集, 序):
    缺 = set(集) - set(序)
    assert not 缺, f'詞表：{sorted(缺)} 不在排序表裡'
    return tuple((w for w in 序 if w in 集))
起詞_方言 = _依序(起廣 | {'full', 'to begin', 'began'}, 起詞序)
今詞_方言 = _依序(今廣 | {'afterward', 'at the end', 'then', 'after all', 'today', 'total'}, 今詞序)
起詞_正規句 = _依序(起核心 | {'to start', 'in the beginning'}, 起詞序)
今詞_正規句 = _依序(今核心 | {'currently', 'at the end'}, 今詞序)
開始字_帳 = set(起廣 | {'begin', 'start of the day', 'beginning of the year', 'had'})
結束字_帳 = set(今廣 | {'current', 'currently', 'remain', 'left over', 'leftover', 'end of the day', 'end of the week', 'end of the year'})
