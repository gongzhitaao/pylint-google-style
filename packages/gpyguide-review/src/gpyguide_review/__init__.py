"""Reviews Python changes against the Google Python Style Guide.

Mechanical rules are decided by pylint and pylint-google-style; soft rules
are judged by an LLM.  Every finding cites a rule id from the catalog.
"""

from gpyguide_review import types
from gpyguide_review._internal import pipeline, rules

DEFAULT_MODEL = types.DEFAULT_MODEL
LLM = types.LLM
Rule = types.Rule
Finding = types.Finding

load_rules = rules.load
review = pipeline.review
