# Sprint 05 — Editorial intelligence

Local pilot baseline reported by operator: 14 unit tests passed, 12 of 13 feeds parsed, 448 entries and 237 candidates. Federal Register returned ParseError. Sports and entertainment appeared in the shortlist.

New controls: category selection, optional unclassified headlines, five weights totaling 100, ranked cards and raw/candidate/editorial counts. Ranking is a headline heuristic; discovery score combines freshness and source coverage, publisher domains do not establish independent corroboration, and public significance is a keyword proxy. Category questions are templates, not automated research. Geographic controls, semantic clustering, Federal Register remediation and additional connectors remain pending.

Acceptance: run all 20 unit tests, restart Streamlit, repeat the live pilot, verify irrelevant headlines are suppressed, inspect category filters and ranking weights, and record source health. No new dependencies or paid API required.
