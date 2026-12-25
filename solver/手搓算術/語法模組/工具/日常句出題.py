# -*- coding: utf-8 -*-
import importlib.util
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
根 = Path(__file__).resolve().parents[4]
主題們 = ('buying things and change', 'sharing or giving things to friends', 'things in boxes, bags or on shelves', 'eating or using up food', 'distance, speed and time', 'work done per hour or per day', 'comparing two people (more, fewer, twice as many)', 'percentages and fractions of a group', 'a group of people where some leave or join', 'saving or earning money over several weeks', 'animals on a farm', 'books, pages and reading')
提示 = 'Write 10 short everyday arithmetic word problems for grade 3 to 5 about: {主題}.\nRules: each problem has 2 to 4 short, natural sentences and ends with exactly one question. The answer must be one number that follows from the text only. Use different names, things and wording each time. Do not use letters as unknowns.\nOutput exactly 10 lines. Each line: the number answer, then a vertical bar, then the problem on the same line. Example of the format only: 7|Sam has 9 pens. He gives 2 pens to Ann. How many pens does Sam have now?'

def 工具():
    spec = importlib.util.spec_from_file_location('輝達換說法批', 根 / '專案' / '團隊系統' / '輝達換說法批.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def main():
    出, 批 = (Path(sys.argv[1]), int(sys.argv[sys.argv.index('--批') + 1]) if '--批' in sys.argv else 12)
    T = 工具()
    路 = 1 if '--輝達' in sys.argv else 3
    if 路 == 1:
        T.資源, T.模型們 = ('輝達', list(T.OR模型們))
    有 = {l.split('|', 1)[1].strip() for l in 出.read_text(encoding='utf-8').splitlines() if '|' in l} if 出.exists() else set()

    def 一批(i):
        模 = T.模型們[i % len(T.模型們)]
        狀, 文 = T.叫(提示.format(主題=主題們[i % len(主題們)]), 模)
        出題 = [(m[1], ' '.join(m[2].split())) for l in str(文 or '').splitlines() if (m := re.match('\\s*(?:\\d+[.)]\\s+)?\\$?(-?[\\d.,]+(?:/\\d+)?)\\s*\\|\\s*(.+\\?)\\s*$', l))]
        收 = []
        for 答, 題 in 出題:
            if 題 in 有 or not 15 < len(題) < 400:
                continue
            甲, 乙 = (T.解析答(T.叫(f'Solve this math problem. Reply with only the final numeric answer as digits, nothing else.\n\nProblem: {題}', x)[1] or '') for x in (模, T._別的(模)))
            收.append((甲 is not None and 甲 == 乙, f'{甲:g}' if 甲 is not None else '', 題))
        return (模, 狀, len(出題), 收)
    共, 好 = (0, 0)
    with ThreadPoolExecutor(路) as ex, open(出, 'a', encoding='utf-8', newline='\n') as g:
        for 模, 狀, n, 收 in ex.map(一批, range(批)):
            共 += n
            for 對, 答, 題 in 收:
                if 對:
                    好 += 1
                    g.write(f'{答}|{題}\n')
            g.flush()
            print(模, 狀, f'出 {n} 收 {sum((x[0] for x in 收))}', flush=True)
    print(f'一共出 {共} 題，兩個模型答案一樣的收 {好} 題 → {出}')
if __name__ == '__main__':
    main()
