"""Uniform rate relation strategy for query extent; no imports."""
NAME = "rate_extent"
PRIORITY = 20
EXAMPLES = [{"name": "dispatch_extent", "query": "extent"}]

def match(query):
    return query == "extent"
