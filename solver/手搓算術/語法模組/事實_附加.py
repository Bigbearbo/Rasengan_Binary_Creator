# -*- coding: utf-8 -*-
from 事實種類 import 一種, 登記

@登記
class 附加(一種):
    名, 整句歸我, 重播欄 = ('附加', True, ('誰', '名目', '型', '值'))

    def 可寫(self, 文們):
        return {'多成', '差'}

    def 變成(self, f, 看):
        return []

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 補(self, 空, f, 看):
        return ('沒說', '誰付帳誰付') if not 空['原字'] else None

    def 沒算到(self, f, 要, 看):
        if 要[0] == '收支' and 看.算進去了(f, 要):
            return None
        錢 = any((getattr(看.提過.get(x), '類', '') == '錢' for x in 要[3:] if isinstance(x, str)))
        return f'有 {f[4]}，這樣問還不會算' if 錢 or 要[0] in ('價', '變價', '價比', '總價') else None
