import argparse
from pathlib import Path
from src.analyze import load_data, build_analysis
from src.report import generate
import json

p = argparse.ArgumentParser(description="GenAR Bisoprolol safety-reporting prototype")
p.add_argument("--data", required=True, help="Path to supplied Bisoprolol CSV/XLSX")
p.add_argument("--output", default="outputs/report_output.md")
args = p.parse_args()

df = load_data(args.data)
analysis = build_analysis(df)
Path("outputs").mkdir(exist_ok=True)
Path("outputs/analysis.json").write_text(json.dumps(analysis, indent=2, default=str), encoding="utf-8")
generate("outputs/analysis.json", args.output)
print("Done. Review outputs/analysis.json and outputs/report_output.md before submission.")
