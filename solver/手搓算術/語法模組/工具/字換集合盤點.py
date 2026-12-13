# -*- coding: utf-8 -*-
import ast
import collections
import os
import re
import sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
略夾 = re.compile('盲|保留|封存|驗收半|_工作|_舊版|__pycache__|\\.git|test', re.I)
字組RE = re.compile("\\(\\?(?:i\\))?:((?:[a-z][a-z' ]*\\|){2,}[a-z][a-z' ]*)\\)|^((?:[a-z][a-z' ]*\\|){2,}[a-z][a-z' ]*)$")
單名RE = re.compile('\\(\\[A-Z\\]\\[a-z\\]\\+\\)|\\(\\[A-Z\\]\\[a-zA-Z\\]\\+\\)|\\(\\[A-Z\\]\\[a-z\\]\\*\\)')

def 掃():
    字表, 單名 = ([], [])
    for 根, 夾們, 檔們 in os.walk(MOD):
        夾們[:] = [x for x in 夾們 if not 略夾.search(x)]
        for fn in 檔們:
            if not fn.endswith('.py') or fn.startswith('測試_'):
                continue
            p = os.path.join(根, fn)
            try:
                樹 = ast.parse(open(p, encoding='utf-8-sig').read())
            except (SyntaxError, UnicodeDecodeError, ValueError):
                continue
            相對 = os.path.relpath(p, MOD)
            父名 = {}
            for 節 in ast.walk(樹):
                for 子 in ast.iter_child_nodes(節):
                    父名[子] = 節
            for 節 in ast.walk(樹):
                if not (isinstance(節, ast.Constant) and isinstance(節.value, str)):
                    continue
                s = 節.value
                上 = 父名.get(節)
                名 = None
                while 上 is not None and 名 is None:
                    if isinstance(上, ast.Assign) and isinstance(上.targets[0], ast.Name):
                        名 = 上.targets[0].id
                    elif isinstance(上, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        名 = 上.name
                    上 = 父名.get(上)
                for m in 字組RE.finditer(s):
                    組 = (m.group(1) or m.group(2)).split('|')
                    if len(組) >= 3:
                        字表.append((相對, 節.lineno, 名 or '?', 組))
                n = len(單名RE.findall(s))
                if n:
                    單名.append((相對, 節.lineno, 名 or '?', n))
    return (字表, 單名)

def main(a):
    例 = int(a[a.index('--例') + 1]) if '--例' in a else 5
    字表, 單名 = 掃()
    檔1 = collections.Counter((x[0] for x in 字表))
    print(f'①字表（≥3 個英文字的選擇組）：{len(字表)} 處，{len(檔1)} 個檔；不同組合 {len({tuple(sorted(x[3])) for x in 字表})} 種')
    for 相對, 行, 名, 組 in 字表[:例]:
        print(f'''   {相對}:{行}  {名}  → 概念詞.正規("{名}")  成員 {len(組)}：{'|'.join(組[:8])}{('…' if len(組) > 8 else '')}''')
    print('   最多處的檔：', 檔1.most_common(6))
    print(f'②單名主詞捕捉：{sum((x[3] for x in 單名))} 處，{len({x[0] for x in 單名})} 個檔')
    for 相對, 行, 名, n in 單名[:例]:
        print(f'   {相對}:{行}  {名}  ×{n}')
if __name__ == '__main__':
    main(sys.argv[1:])
