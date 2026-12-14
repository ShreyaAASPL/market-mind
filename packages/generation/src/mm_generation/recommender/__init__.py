"""The recommender's crew of single-call LLM steps (ADR-0022).

So far it holds the interface its steps call a model through (`inference`, ST-117) and a
stub of each backend behind it (`backends`, ST-118). README.md maps every module.
"""
