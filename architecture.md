```mermaid
flowchart LR
    A[Bisoprolol ICSR CSV/XLSX] --> B[Schema + Data Validation]
    B --> C[Deterministic Analysis Layer]
    C --> D[Evidence Store JSON]
    D --> E[Section Context Builder]
    E --> F[LLM Narrative Generator]
    F --> G[Generated PADER-style Report]
    D --> H[Traceability / Reviewer Checks]
    H --> G
```

**Core design:** Python owns counting, grouping, date handling, deduplication and percentages. The LLM receives scoped evidence and writes neutral narrative. A reviewer approves the final report.
