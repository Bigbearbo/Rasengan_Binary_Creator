# -*- coding: utf-8 -*-
from fractions import Fraction
NAME = '整數'
PRIORITY = 10
STYLES = {'自動', '整數'}

def render(value: Fraction, style: str, req: dict):
    if value.denominator == 1:
        return str(value.numerator)
    if style == '整數':
        raise req['Refusal']('non_integer_answer', f'{value} is not a whole number', req['INCONSISTENT'])
    return None
EXAMPLES = [{'名': '整數', '輸入': {'value': '8000', 'style': '自動'}, '預期': '8000'}, {'名': '負整數', '輸入': {'value': '-3', 'style': '整數'}, '預期': '-3'}, {'名': '要整數卻是分數', '輸入': {'value': '5/2', 'style': '整數'}, '預期': {'拒答': 'non_integer_answer'}}]
