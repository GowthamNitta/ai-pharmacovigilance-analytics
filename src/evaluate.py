import json, re
from pathlib import Path

EXPECTED = {
    "total_cases": 1024,
    "serious_cases": 1023,
    "non_serious_cases": 1,
}

def evaluate(analysis_path, report_path):
    a=json.loads(Path(analysis_path).read_text(encoding="utf-8"))
    report=Path(report_path).read_text(encoding="utf-8")
    checks=[]
    cs=a["case_summary"]
    for k,v in EXPECTED.items():
        actual=cs[k]
        checks.append((k, actual==v, actual, v))
        if str(v) not in report and f"{v:,}" not in report:
            checks.append((f"report_contains_{v}", False, "missing", v))
    # Basic prohibited-claim scan
    prohibited_patterns=[
        "causal relationship established",
        "no safety concerns were identified",
        "establishes a confirmed safety signal",
        "is a confirmed safety signal",
    ]
    for phrase in prohibited_patterns:
        present = phrase.lower() in report.lower()
        checks.append((f"unsupported_phrase:{phrase}", not present, phrase, "absent"))
    passed=sum(bool(x[1]) for x in checks)
    print(f"Checks passed: {passed}/{len(checks)}")
    for name,ok,actual,expected in checks:
        print(("PASS" if ok else "FAIL"), name, actual)
    return all(x[1] for x in checks)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--analysis",default="outputs/analysis.json")
    p.add_argument("--report",default="outputs/report_output.md")
    raise SystemExit(0 if evaluate(p.parse_args().analysis,p.parse_args().report) else 1)
