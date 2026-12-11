# AI-Powered Pharmacovigilance Analytics

A Python prototype for descriptive analysis of Bisoprolol individual case safety reports (ICSRs) and evidence-grounded PADER-style report generation, developed for the GenAR AI Engineering Challenge.

## Features
- Case-level deduplication and descriptive analytics
- Reaction frequencies, demographics, outcomes and monthly trends
- Structured JSON evidence and optional OpenAI narrative generation
- Streamlit dashboard and prototype human review controls
- Dataset-specific consistency and prohibited-phrase checks

## Architecture
CSV/XLSX → Python/Pandas analysis → JSON evidence → report generation → Streamlit dashboard → human review.

See [architecture](architecture.md) and [review checklist](human_review.md).

## Getting started
Requires Python 3.11 recommended.

```bash
python -m venv .venv
```
Windows: `.venv\Scripts\activate`

Linux/macOS: `source .venv/bin/activate`

```bash
pip install -r requirements.txt
python run.py --data path/to/authorized_data.xlsx
streamlit run app.py
```

Optional: copy `.env.example` to `.env` and configure your own API key. Without a key, the report uses a deterministic fallback. Do not send restricted data to an external API without authorization.

## Data and evaluation
The original challenge dataset and generated outputs are excluded from this repository. Supply an authorized compatible dataset locally. The original submission documented 7 passing checks on its specific dataset; `python -m src.evaluate` checks those dataset-specific totals and selected prohibited phrases, not comprehensive factual accuracy.

## Limitations
Research prototype only; not a validated clinical or regulatory tool. Reaction and outcome frequencies are row-level counts, not incidence rates. No causality, expectedness or confirmed safety signals are inferred. The review control is not persistent. The analysis uses heuristic column mapping and requires schema and seriousness coding validation for new datasets. The section context template and future design are documentation, not a fully implemented section-by-section workflow.
