# -*- coding: utf-8 -*-
NAME = 'rate_value'
PRIORITY = 30
EXAMPLES = [{'name': 'dispatch_rate', 'query': 'rate'}]

def match(query):
    return query == 'rate'
