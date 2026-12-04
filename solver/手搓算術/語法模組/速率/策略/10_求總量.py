"""Uniform rate relation strategy for query total; no imports."""
NAME = "rate_total"
PRIORITY = 10
EXAMPLES = [{"name": "dispatch_total", "query": "total"}]

def match(query):
    return query == "total"
