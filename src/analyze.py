from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import numpy as np

def _norm(s):
    return "".join(ch for ch in str(s).lower() if ch.isalnum())

def find_col(df, *candidates):
    normed = {_norm(c): c for c in df.columns}
    for cand in candidates:
        if _norm(cand) in normed:
            return normed[_norm(cand)]
    # fuzzy contains fallback
    for c in df.columns:
        nc = _norm(c)
        if any(_norm(x) in nc or nc in _norm(x) for x in candidates):
            return c
    return None

def load_data(path):
    p = Path(path)
    if p.suffix.lower() in [".xlsx", ".xls"]:
        return pd.read_excel(p)
    return pd.read_csv(p, low_memory=False)

def case_first(df, case_col):
    # Case-level view: one row per safetyreportid.
    return df.sort_values(case_col).drop_duplicates(case_col, keep="first").copy()

def serious_from_flags(row, serious_col=None):
    if serious_col and pd.notna(row.get(serious_col)):
        v = str(row[serious_col]).strip().lower()
        if v in {"serious", "yes", "y", "true", "1"}:
            return True
        if v in {"non-serious", "nonserious", "no", "n", "false", "0"}:
            return False
    flags = [
        "seriousnessdeath","seriousnesslifethreatening",
        "seriousnesshospitalization","seriousnessdisabling",
        "seriousnesscongenitalanomali","seriousnessother"
    ]
    for f in flags:
        c = find_col(row.to_frame().T, f)
        if c:
            v = str(row[c]).strip().lower()
            if v in {"yes","y","true","1","serious"}:
                return True
    return False

def build_analysis(df):
    case_col = find_col(df, "safetyreportid", "caseid", "case_id")
    if not case_col:
        raise ValueError("Could not find safetyreportid/case ID column.")

    reaction_col = find_col(df, "patient_reaction_reactionmeddrapt", "reaction", "preferredterm")
    outcome_col = find_col(df, "patient_reaction_reactionoutcome", "outcome")
    sex_col = find_col(df, "patient_patientsex", "sex", "gender")
    age_col = find_col(df, "patient_patientonsetage", "age")
    country_col = find_col(df, "occurcountry", "country")
    date_col = find_col(df, "receivedate", "receive_date", "reportdate")
    serious_col = find_col(df, "serious", "seriousness")

    cases = case_first(df, case_col)
    cases["_serious_derived"] = cases.apply(lambda r: serious_from_flags(r, serious_col), axis=1)

    # If serious flag exists at row level, aggregate to case level as ANY serious row.
    if serious_col:
        row_serious = df[serious_col].astype(str).str.lower().isin(
            ["serious","yes","y","true","1"]
        )
        serious_by_case = pd.Series(row_serious.values, index=df[case_col]).groupby(level=0).any()
        cases["_serious_derived"] = cases[case_col].map(serious_by_case).fillna(cases["_serious_derived"])

    total_cases = int(cases[case_col].nunique())
    serious_cases = int(cases["_serious_derived"].sum())
    non_serious_cases = total_cases - serious_cases

    def counts(col):
        if not col:
            return {}
        s = cases[col].dropna().astype(str).str.strip()
        s = s[s.ne("")]
        return s.value_counts().head(15).to_dict()

    # Age buckets from numeric onset age.
    age_counts = {}
    if age_col:
        age = pd.to_numeric(cases[age_col], errors="coerce")
        buckets = pd.cut(
            age,
            bins=[-np.inf, 17, 29, 44, 64, 74, np.inf],
            labels=["0-17","18-29","30-44","45-64","65-74","75+"]
        )
        age_counts = buckets.value_counts(sort=False, dropna=False).to_dict()
        age_counts = {str(k): int(v) for k,v in age_counts.items() if str(k) != "nan"}

    # Reaction/outcome frequencies are reaction-level, not one-row-per-case.
    def row_counts(col):
        if not col:
            return {}
        s = df[col].dropna().astype(str).str.strip()
        s = s[s.ne("")]
        return s.value_counts().head(15).to_dict()

    reactions = row_counts(reaction_col)

    serious_reactions = {}
    if reaction_col:
        serious_map = cases.set_index(case_col)["_serious_derived"]
        sr = df[[case_col, reaction_col]].copy()
        sr["_serious"] = sr[case_col].map(serious_map).fillna(False)
        vals = sr.loc[sr["_serious"] == True, reaction_col].dropna().astype(str).str.strip()
        serious_reactions = vals[vals.ne("")].value_counts().head(15).to_dict()

    outcomes = row_counts(outcome_col)

    trends = {}
    if date_col:
        raw = df[date_col]
        # ICSR receivedate is commonly YYYYMMDD; report_date may already be ISO text.
        if pd.api.types.is_numeric_dtype(raw):
            d = pd.to_datetime(raw.astype("Int64").astype(str), format="%Y%m%d", errors="coerce")
        else:
            s = raw.astype(str).str.strip()
            d = pd.to_datetime(s, format="%Y%m%d", errors="coerce")
            d = d.fillna(pd.to_datetime(s, errors="coerce"))
        tmp = pd.DataFrame({case_col: df[case_col], "_date": d}).dropna()
        monthly = tmp.assign(month=tmp["_date"].dt.to_period("M").astype(str)).drop_duplicates([case_col,"month"])
        monthly = monthly.groupby("month")[case_col].nunique()
        trends = {str(k): int(v) for k,v in monthly.items()}

    result = {
        "data_quality": {
            "rows": int(len(df)),
            "unique_cases": total_cases,
            "duplicate_case_rows": int(len(df) - total_cases),
            "columns": list(df.columns),
        },
        "reporting_period": {
            "start": None,
            "end": None,
            "date_column": date_col,
        },
        "case_summary": {
            "total_cases": total_cases,
            "serious_cases": serious_cases,
            "non_serious_cases": non_serious_cases,
            "serious_pct": round(100 * serious_cases / total_cases, 2) if total_cases else 0,
        },
        "age_groups": age_counts,
        "sex": counts(sex_col),
        "country": counts(country_col),
        "top_reactions": reactions,
        "top_serious_reactions": serious_reactions,
        "outcomes": outcomes,
        "monthly_case_counts": trends,
        "field_mapping": {
            "case_id": case_col, "reaction": reaction_col, "outcome": outcome_col,
            "sex": sex_col, "age": age_col, "country": country_col,
            "date": date_col, "serious": serious_col,
        },
        "scope_notes": [
            "Case-level counts use unique safetyreportid values.",
            "Reaction counts use reaction-level rows.",
            "System Organ Class analysis is not performed because the supplied dataset provides Preferred Terms but no SOC field.",
            "Expectedness is out of scope because no product label/CCDS was supplied.",
            "History of actions is not inferred because no action-history data was supplied.",
            "Observed numerical patterns are not treated as confirmed safety signals."
        ]
    }
    if date_col:
        raw = df[date_col]
        if pd.api.types.is_numeric_dtype(raw):
            d = pd.to_datetime(raw.astype("Int64").astype(str), format="%Y%m%d", errors="coerce").dropna()
        else:
            s = raw.astype(str).str.strip()
            d = pd.to_datetime(s, format="%Y%m%d", errors="coerce")
            d = d.fillna(pd.to_datetime(s, errors="coerce")).dropna()
        if not d.empty:
            result["reporting_period"]["start"] = str(d.min().date())
            result["reporting_period"]["end"] = str(d.max().date())

    return result

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", default="outputs/analysis.json")
    args = parser.parse_args()
    df = load_data(args.data)
    result = build_analysis(df)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    print(json.dumps(result, indent=2, default=str))
