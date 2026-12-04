"""輸出格式策略：分數。最簡分數 p/q；style＝帶分數 時寫成 2 1/3。自動模式下是循環小數的最後一站。"""
from fractions import Fraction

NAME = "分數"
PRIORITY = 30
STYLES = {"自動", "分數", "帶分數"}


def render(value: Fraction, style: str, req: dict):
    if value.denominator == 1 and style != "分數":
        return None
    if style == "帶分數" and abs(value) > 1:
        sign = "-" if value < 0 else ""
        whole, rem = divmod(abs(value.numerator), value.denominator)
        return f"{sign}{whole} {rem}/{value.denominator}" if rem else f"{sign}{whole}"
    return f"{value.numerator}/{value.denominator}"


EXAMPLES = [
    {"名": "7/3", "輸入": {"value": "7/3", "style": "自動"}, "預期": "7/3"},
    {"名": "要分數的 6/4", "輸入": {"value": "6/4", "style": "分數"}, "預期": "3/2"},
    {"名": "帶分數", "輸入": {"value": "7/3", "style": "帶分數"}, "預期": "2 1/3"},
    {"名": "整數也要分數", "輸入": {"value": "4", "style": "分數"}, "預期": "4/1"},
]
