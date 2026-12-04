"""Uniform rate relation strategy for query rate; no imports."""
NAME = "rate_value"
PRIORITY = 30
EXAMPLES = [{"name": "dispatch_rate", "query": "rate"}]

def match(query):
    return query == "rate"
