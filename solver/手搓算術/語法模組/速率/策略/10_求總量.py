# -*- coding: utf-8 -*-
NAME = 'rate_total'
PRIORITY = 10
EXAMPLES = [{'name': 'dispatch_total', 'query': 'total'}]

def match(query):
    return query == 'total'
