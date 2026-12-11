from __future__ import annotations
import json, os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

SYSTEM = """You are a regulatory safety-reporting writing assistant.
You must write only from the supplied approved analysis evidence.
Never invent numbers, cases, medical conclusions, causal relationships, expectedness,
label status, regulatory actions, or SOC classifications.
Use a neutral, evidence-based tone. Distinguish observation from interpretation.
If evidence is unavailable, explicitly state that it was not supplied.
"""

def build_prompt(a):
    return f"""Create a concise PADER-style safety report for Bisoprolol using ONLY the approved analysis below.

REPORTING PERIOD
{a['reporting_period']}

APPROVED EVIDENCE
{json.dumps(a, indent=2, default=str)}

Required sections:
1. Reporting Period
2. Narrative Summary and Analysis
3. Summary Analysis of Cases
4. Reaction / Adverse Event Analysis
5. Serious Cases / 15-Day Alerts
6. Trends and Important Observations
7. History of Actions
8. Case Index / Listing

Rules:
- Use unique safetyreportid for case counts.
- Do not recompute numbers.
- Reaction frequencies come from reaction-level evidence.
- Do not call a numerical pattern a confirmed safety signal.
- No SOC analysis unless evidence explicitly contains SOC.
- Expectedness is out of scope if no label/CCDS evidence is supplied.
- History of Actions must say no action information was supplied if that is the dataset condition.
- Keep the report reviewer-friendly and traceable.
"""

def deterministic_fallback(a):
    cs = a["case_summary"]
    rp = a["reporting_period"]
    top = list(a["top_reactions"].items())[:5]
    top_text = ", ".join(f"{k} ({v})" for k,v in top) if top else "No reaction data available."
    serious_top = list(a["top_serious_reactions"].items())[:5]
    serious_text = ", ".join(f"{k} ({v})" for k,v in serious_top) if serious_top else "No serious-reaction data available."
    return f"""# Bisoprolol PADER-Style Safety Report

## 1. Reporting Period
- Product: Bisoprolol
- Reporting period: {rp.get('start')} to {rp.get('end')}
- Case count basis: unique safetyreportid

## 2. Narrative Summary and Analysis
The dataset contains {cs['total_cases']} unique cases. {cs['serious_cases']} cases ({cs['serious_pct']}%) were classified as serious and {cs['non_serious_cases']} as non-serious. The most frequently reported reactions in the supplied reaction-level data were: {top_text}. These findings describe the supplied data and do not by themselves establish causality or a confirmed safety signal.

## 3. Summary Analysis of Cases
### Age groups
{a['age_groups']}

### Sex
{a['sex']}

### Country
{a['country']}

### Outcomes
{a['outcomes']}

## 4. Reaction / Adverse Event Analysis
### Most common reactions
{a['top_reactions']}

### Most common serious-case reactions
{a['top_serious_reactions']}

System Organ Class analysis was not performed because no SOC field was supplied.

## 5. Serious Cases / 15-Day Alerts
The analysis identifies {cs['serious_cases']} serious cases out of {cs['total_cases']} unique cases. Expedited reporting eligibility is not independently assessed.

## 6. Trends and Important Observations
Monthly case counts:
{a['monthly_case_counts']}

Any trend shown here is a descriptive observation only and is not treated as a confirmed safety signal.

## 7. History of Actions
No history-of-actions information was supplied for this exercise; no actions are inferred.

## 8. Case Index / Listing
A structured case listing should be generated from the source data with case ID, reaction, seriousness, reporting date, country, and outcome. The source line-list remains the traceability layer.

## Scope and Limitations
- Expectedness cannot be assessed without a product label/CCDS.
- SOC-level analysis is unavailable without SOC data.
- No causal inference is performed.
- A human reviewer should approve the generated report before finalization.
"""

def generate(analysis_path, out_path):
    a = json.loads(Path(analysis_path).read_text(encoding="utf-8"))
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_key_here":
        text = deterministic_fallback(a)
        mode = "deterministic fallback (no API key)"
    else:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        r = client.chat.completions.create(
            model=model,
            temperature=0,
            messages=[
                {"role":"system","content":SYSTEM},
                {"role":"user","content":build_prompt(a)}
            ]
        )
        text = r.choices[0].message.content
        mode = f"LLM: {model}"
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(text, encoding="utf-8")
    print(f"Generated {out_path} using {mode}")

if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--analysis", default="outputs/analysis.json")
    p.add_argument("--out", default="outputs/report_output.md")
    args=p.parse_args()
    generate(args.analysis, args.out)
