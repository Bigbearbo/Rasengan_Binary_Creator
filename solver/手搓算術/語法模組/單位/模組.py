"""單位模組 API（Claude 子代理（語法模組化）2026-11-25）。

  ctx = UnitContext()                       # 一題一個；固定表共用、暫時單位只活在這題
  ctx.problem.define("bucket", 2, "liters", evidence="Each bucket contains 2 liters.")
  target, how = choose_target(["buckets"], asked="milliliters", ctx=ctx)
  r = convert(4, "buckets", target, ctx)
  r == {"value": Fraction(8000), "unit": "毫升", "unit_en": "milliliters",
        "steps": [...每一步從誰到誰、乘多少、依據哪句...], "prefix": "乘 乘 4 2 1000"}

吃：數值＋原單位＋目標單位（或問句要的單位）；吐：精確值＋單位＋怎麼換的（步驟與螺旋語前綴式）。
失敗一律 raise Refusal（status＝insufficient／inconsistent／unsupported）。
換算策略在 換算策略\、選單位策略在 選單位策略\，一條一個檔，加新檔不改這支。
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from 核心 import INSUFFICIENT, UNSUPPORTED, Refusal, load_strategies, need  # noqa: E402
from 表 import ProblemUnits, fixed_table, singular  # noqa: E402

CONVERTERS = HERE / "換算策略"
CHOOSERS = HERE / "選單位策略"
MAX_STEPS = 4


class UnitContext:
    def __init__(self, problem: ProblemUnits | None = None, table=None):
        self.table = table or fixed_table()
        self.problem = problem or ProblemUnits()

    def node_of(self, word: str) -> str:
        """英文單位字 → 圖上的節點。題內定義優先（題文覆寫固定表）。"""
        need(bool(word), "missing_unit", "quantity has no unit", INSUFFICIENT)
        if self.problem.get(word) is not None:
            return "題:" + singular(word)
        u = self.table.lookup(word)
        if u is not None:
            return u.canon
        # 不在任何表、也沒題內定義：資料不足（可能是暫時單位但題目沒給它多大）
        raise Refusal("unknown_unit", word, INSUFFICIENT)

    def english(self, node: str, plural=True) -> str:
        if node.startswith("題:"):
            return node[2:] + ("s" if plural else "")
        eng = self.table.by_canon[node].english
        return eng[1] if plural else eng[0]


def _path(src: str, dst: str, ctx: UnitContext):
    """在所有換算策略給的邊上找最短路徑；同長度時先到的策略（PRIORITY 小）勝。"""
    if src == dst:
        return []
    strategies = load_strategies(CONVERTERS)
    seen = {src: None}
    queue = deque([src])
    while queue:
        node = queue.popleft()
        depth = 0
        back = node
        while seen[back] is not None:
            back = seen[back][0]
            depth += 1
        if depth >= MAX_STEPS:
            continue
        for strat in strategies:
            for nxt, factor, why in strat.edges(node, ctx):
                if nxt in seen:
                    continue
                seen[nxt] = (node, Fraction(factor), why, strat.NAME)
                if nxt == dst:
                    steps = []
                    cur = dst
                    while seen[cur] is not None:
                        prev, f, w, name = seen[cur]
                        steps.append({"from": ctx.english(prev), "to": ctx.english(cur), "times": str(f),
                                      "strategy": name, "by": w})
                        cur = prev
                    return steps[::-1]
                queue.append(nxt)
    return None


def _num(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def prefix_step(inner: str, factor: Fraction) -> str:
    """把一步換算包成螺旋語前綴式：乘 X k、除 X k、或 除 乘 X p q。"""
    p, q = factor.numerator, factor.denominator
    if p == q:
        return inner
    if q == 1:
        return f"乘 {inner} {p}"
    if p == 1:
        return f"除 {inner} {q}"
    return f"除 乘 {inner} {p} {q}"


def convert(value, unit: str, target: str, ctx: UnitContext, inner: str | None = None):
    """value unit → target。inner 是 value 已有的前綴式（預設就是數字本身）。"""
    value = Fraction(value)
    src, dst = ctx.node_of(unit), (target if target in ctx.table.by_canon or target.startswith("題:") else ctx.node_of(target))
    steps = _path(src, dst, ctx)
    if steps is None:
        a, b = ctx.table.by_canon.get(src), ctx.table.by_canon.get(dst)
        if a is not None and b is not None and a.dim != b.dim:
            raise Refusal("dimension_mismatch", f"{unit} ({a.dim}) -> {ctx.english(dst)} ({b.dim})", UNSUPPORTED)
        raise Refusal("no_conversion_path", f"{unit} -> {ctx.english(dst)}", INSUFFICIENT)
    expr = inner if inner is not None else _num(value)
    for s in steps:
        f = Fraction(s["times"])
        value *= f
        expr = prefix_step(expr, f)
    return {"value": value, "unit": dst, "unit_en": ctx.english(dst), "steps": steps, "prefix": expr}


def convert_ratio(value, unit: str, target: str, ctx: UnitContext, inner: str | None = None):
    """比率單位 a/b → c/d（視窗GPT 11-26，Claude子代理合併）：分子分母各走原單位圖，分母倍率取倒數。
    只做等價表示；不把速率當時段、不猜一月幾週（題內明示定義才用）。"""
    from 比率單位 import convert_rate
    return convert_rate(value, unit, target, ctx, load_strategies(CONVERTERS), prefix_step, MAX_STEPS, inner)


def choose_target(sources: list, asked: str | None, ctx: UnitContext):
    """決定答案用的單位。回 (節點, 用了哪條策略)。全部策略都不接 → 拒答。"""
    for strat in load_strategies(CHOOSERS):
        got = strat.choose(sources, asked, ctx)
        if got is not None:
            return got, strat.NAME
    raise Refusal("no_target_unit", f"sources={sources} asked={asked}", INSUFFICIENT)


def to_target(quantities, asked, ctx):
    """問題層常用：一串 (值, 單位[, 前綴式]) 換到同一個單位。回 (目標, 換好的清單, 選單位策略)。"""
    target, how = choose_target([q[1] for q in quantities], asked, ctx)
    out = [convert(q[0], q[1], target, ctx, q[2] if len(q) > 2 else None) for q in quantities]
    return target, out, how
