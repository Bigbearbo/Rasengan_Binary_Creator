"""輸出格式策略：整數。值是整數就寫成整數；要求整數（數人數、數盒數）但值不是整數 → 拒答（條件矛盾）。"""
from fractions import Fraction

NAME = "整數"
PRIORITY = 10
STYLES = {"自動", "整數"}


def render(value: Fraction, style: str, req: dict):
    if value.denominator == 1:
        return str(value.numerator)
    if style == "整數":
        raise req["Refusal"]("non_integer_answer", f"{value} is not a whole number", req["INCONSISTENT"])
    return None


EXAMPLES = [
    {"名": "整數", "輸入": {"value": "8000", "style": "自動"}, "預期": "8000"},
    {"名": "負整數", "輸入": {"value": "-3", "style": "整數"}, "預期": "-3"},
    {"名": "要整數卻是分數", "輸入": {"value": "5/2", "style": "整數"}, "預期": {"拒答": "non_integer_answer"}},
]
