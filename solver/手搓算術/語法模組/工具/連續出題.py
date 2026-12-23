# -*- coding: utf-8 -*-
import ast
import json
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
分層 = HERE.parent / '分層'
保留 = Path('__internal__/Beta保留尺')
sys.path.insert(0, '__internal__/ai-call')
要求 = {1: "Write a NEW word problem for each seed: keep the same kind of calculation, but use a different setting, different numbers and clearly different everyday wording (do not reuse the seed's sentence patterns).", 2: 'Each seed is from your previous round. Write a new version of each: same kind of calculation, new numbers, but change the STRUCTURE: the order in which facts are given, who the subject is, and how the question is asked. Do not reuse any sentence pattern from the seeds.', 3: 'The seeds are from your previous round. For each output problem, combine the calculations of two DIFFERENT seeds into one natural two-step story, where the result of the first step is needed for the second.'}
規矩 = 'Rules for every problem:\n- 2 to 4 sentences, middle-school level, natural English as real people write it. Vary names and objects.\n- Exactly one reasonable reading and one numeric answer. No missing information, no trick questions, no approximate numbers, no pi.\n- Do not explain the calculation inside the problem.\nReturn ONLY a JSON array. Each item: {"q": "<problem text>", "expr": "<arithmetic expression using only numbers + - * / ( )>", "answer": "<number>", "unit": "<unit or empty>"}'

def _算(式: str) -> Fraction:

    def 走(n):
        if isinstance(n, ast.Expression):
            return 走(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return Fraction(str(n.value))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -走(n.operand)
        if isinstance(n, ast.BinOp):
            a, b = (走(n.left), 走(n.right))
            if isinstance(n.op, ast.Pow) and b.denominator == 1 and (0 <= b <= 3):
                return a ** int(b)
            return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.Div: lambda: a / b}[type(n.op)]()
        raise ValueError('算式')
    return 走(ast.parse(式.replace('^', '**').replace(',', ''), mode='eval'))

def _數(s) -> Fraction | None:
    m = re.search('-?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', str(s))
    try:
        return Fraction(m[0].replace(',', '')) if m else None
    except (ValueError, ZeroDivisionError):
        return None

def _列(文: str) -> list:
    出 = []
    for m in re.finditer('\\{[^{}]*\\}', 文):
        try:
            出.append(json.loads(m[0]))
        except ValueError:
            pass
    return 出

def _問(家, 話, 長, **kw):
    import 免費AI池 as 池
    for 次 in range(3):
        try:
            return 池.ask(家, 話, max_tokens=長, timeout=200, **kw) or ''
        except Exception as e:
            print(f'  {家} 第 {次 + 1} 次失敗：{type(e).__name__}', flush=True)
            time.sleep(8 * (次 + 1))
    return ''

def 出(輪, 種子們, 幾題):
    種 = '\n'.join((f'{i}. {q}' for i, q in enumerate(種子們, 1)))
    家 = ('openai', {'paid': True}) if '--正式' in sys.argv else ('nvidia', {'model': 'z-ai/glm-5.3-flash', 'no_think': True})
    return _列(_問(家[0], f'{要求[輪]}\nWrite {幾題} problems.\n{規矩}\n\nSeeds:\n{種}', 6500, **家[1]))

def 驗(題們) -> list:
    單 = '\n'.join((f"{i}. {d['q']}" for i, d in enumerate(題們, 1)))
    回 = _列(_問('nvidia', 'For each problem write the arithmetic expression that gives its answer. Use only numbers + - * / ( ). Do not compute it.\nIf a problem is ambiguous or lacks information, use "unclear".\nReturn ONLY a JSON array: [{"i": 1, "expr": "<expression or unclear>"}]\n\n' + 單, 9000, model='z-ai/glm-5.3-flash', no_think=True))
    答 = {}
    for d in 回:
        try:
            答[int(d['i'])] = _算(str(d['expr']))
        except (ValueError, SyntaxError, KeyError, ZeroDivisionError, TypeError):
            pass
    return [d for i, d in enumerate(題們, 1) if 答.get(i) is not None and abs(答[i] - d['值']) <= abs(d['值']) / 1000]

def _寫(p: Path, 題們, 頭):
    p.write_text(f'# {頭}\n\n' + '\n\n'.join((f"{d['q']}\nAnswer: {d['answer']}{(' ' + d['unit'] if d.get('unit') else '')}" for d in 題們)) + '\n', encoding='utf-8')

def 主程式():
    a = sys.argv[1:]
    取 = lambda k, 預: a[a.index(k) + 1] if k in a else 預
    種檔, 每輪, 幾輪, 標籤 = (Path(取('--種子', str(分層 / '使用者換數字_1223_0946.txt'))), int(取('--每輪', '100')), int(取('--輪', '3')), 取('--標籤', time.strftime('%m%d_%H%M')))
    種子 = [re.sub('^\\s*\\d+[.)]\\s*', '', ' '.join(b.split('\nAnswer')[0].split())) for b in re.split('\\n\\s*\\n', 種檔.read_text(encoding='utf-8')) if 'Answer' in b]
    rng = random.Random(標籤)
    for 輪 in range(int(取('--從', '1')), 幾輪 + 1):
        rng.shuffle(種子)
        批 = [種子[i:i + 10] for i in range(0, min(len(種子), 每輪), 10)]
        with ThreadPoolExecutor(3) as 池:
            回們 = list(池.map(lambda b: 出(輪, b, 10), 批))
            缺 = [b[len(r):] for b, r in zip(批, 回們) if len(b) - len(r) >= 3]
            原 = [d for r in 回們 + list(池.map(lambda b: 出(輪, b, len(b)), 缺)) for d in r]
        過 = []
        for d in 原:
            try:
                d['值'] = _算(str(d['expr']))
            except (ValueError, SyntaxError, KeyError, ZeroDivisionError, TypeError):
                continue
            if isinstance(d.get('q'), str) and _數(d.get('answer')) is not None and (abs(_數(d['answer']) - d['值']) <= abs(d['值']) / 1000) and (d['值'] > 0):
                d['q'] = ' '.join(d['q'].split())
                過.append(d)
        收 = [d for i in range(0, len(過), 10) for d in 驗(過[i:i + 10])]
        頭 = f"{('正式 GPT' if '--正式' in sys.argv else 'GLM')} 連續題組 {標籤} 第 {輪} 輪（算式＋另一個模型都驗過）"
        _寫(分層 / f'連續題_{標籤}_第{輪}輪_開發.txt', 收[0::2], 頭 + '｜開發用')
        _寫(保留 / f'連續題_{標籤}_第{輪}輪_留考.txt', 收[1::2], 頭 + '｜留考：不看題目，只報總數')
        print(f'第 {輪} 輪：出 {len(原)}、算式對 {len(過)}、兩邊答案一樣 {len(收)} → 開發 {len(收[0::2])}、留考 {len(收[1::2])}', flush=True)
        種子 = [d['q'] for d in 收[0::2]] or 種子
if __name__ == '__main__':
    主程式()
