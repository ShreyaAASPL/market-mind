"""The recommender's crew of single-call LLM steps (ADR-0022), at the repository root (ADR-0024).

So far it holds how a step calls a model: the one interface (`inference`, ST-117), the
switch between backends (`switch`, ST-118) and the two backends, each in its own folder,
`openrouter` and `langgraph` (ST-119). README.md maps every file. The steps themselves
are not built yet.
"""
