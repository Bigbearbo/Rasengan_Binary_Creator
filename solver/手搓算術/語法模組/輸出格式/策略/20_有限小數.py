"""輸出格式策略：有限小數。分母只有 2 和 5 的因數 → 精確寫成小數（9/4 → 2.25）；循環小數交給下一條。

style＝小數 且帶 digits（位數）時，循環小數照四捨五入寫，並標 approx（近似）。
"""
from fractions import Fraction

NAME = "有限小數"
PRIORITY = 20
STYLES = {"自動", "小數"}


def _finite(q: int) -> bool:
    for p in (2, 5):
        while q % p == 0:
            q //= p
    return q == 1


def _exact(value: Fraction) -> str:
    sign = "-" if value < 0 else ""
    v = abs(value)
    whole, rem = divmod(v.numerator, v.denominator)
    digits = []
    while rem:
        rem *= 10
        d, rem = divmod(rem, v.denominator)
        digits.append(str(d))
    return sign + str(whole) + ("." + "".join(digits) if digits else "")


def render(value: Fraction, style: str, req: dict):
    if value.denominator == 1:
        return None
    if _finite(value.denominator):
        return _exact(value)
    if style == "小數":
        digits = req.get("digits")
        if digits is None:
            raise req["Refusal"]("repeating_decimal", f"{value} has no exact decimal; give digits or use fraction", req["UNSUPPORTED"])
        scaled = value * 10 ** digits
        n = (abs(scaled.numerator) * 2 + scaled.denominator) // (2 * scaled.denominator)  # 四捨五入（半進位）
        n = -n if value < 0 else n
        req.setdefault("notes", []).append("approx")
        return _exact(Fraction(n, 10 ** digits))
    return None


EXAMPLES = [
    {"名": "9/4", "輸入": {"value": "9/4", "style": "自動"}, "預期": "2.25"},
    {"名": "3/5", "輸入": {"value": "3/5", "style": "小數"}, "預期": "0.6"},
    {"名": "1/3 自動不歸我", "輸入": {"value": "1/3", "style": "自動"}, "預期": "1/3"},
    {"名": "1/3 要小數沒給位數", "輸入": {"value": "1/3", "style": "小數"}, "預期": {"拒答": "repeating_decimal"}},
    {"名": "2/3 兩位", "輸入": {"value": "2/3", "style": "小數", "digits": 2}, "預期": "0.67"},
]
