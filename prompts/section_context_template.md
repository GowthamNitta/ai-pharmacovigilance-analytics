# Section-specific context template

The model receives only the evidence required for the section being generated.

## System instruction
- Use only approved evidence.
- Never calculate or invent statistics.
- Do not infer causality, expectedness, label status, regulatory actions, or safety signals.
- State when evidence is unavailable.

## Dynamic context
- Reporting period
- Approved case-level counts
- Approved reaction-level counts
- Demographics
- Outcomes
- Trends
- Scope/limitation notes

## Why
This keeps deterministic facts outside the LLM and reduces hallucination risk.
