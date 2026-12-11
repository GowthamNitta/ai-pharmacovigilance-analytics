import json
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Bisoprolol ICSR Safety Intelligence", page_icon="🛡️", layout="wide")

ROOT = Path(__file__).parent
A = ROOT/"outputs"/"analysis.json"
R = ROOT/"outputs"/"report_output.md"
C = ROOT/"outputs"/"case_index.csv"

st.markdown("""
<style>
.main {background: linear-gradient(135deg,#f7fbff 0%,#eef5ff 100%);}
.block-container {padding-top: 1.5rem; max-width: 1400px;}
.hero {
 padding: 24px 30px; border-radius: 22px; margin-bottom: 20px;
 background: linear-gradient(110deg,#172554,#2563eb,#06b6d4);
 color:white; box-shadow:0 10px 30px rgba(37,99,235,.22);
}
.hero h1 {font-size: 34px; margin:0;}
.hero p {margin:6px 0 0; opacity:.9;}
.card {
 padding:18px; border-radius:18px; background:white; border:1px solid #e5e7eb;
 box-shadow:0 5px 18px rgba(15,23,42,.07); min-height:105px;
}
.card .label {font-size:13px;color:#64748b;font-weight:600;text-transform:uppercase;}
.card .value {font-size:32px;font-weight:800;color:#0f172a;margin-top:7px;}
.card.blue {border-top:5px solid #2563eb;}
.card.red {border-top:5px solid #ef4444;}
.card.green {border-top:5px solid #10b981;}
.card.orange {border-top:5px solid #f59e0b;}
.section {
 padding:16px 20px; border-radius:18px; background:white;
 border:1px solid #e5e7eb; box-shadow:0 5px 18px rgba(15,23,42,.05);
 margin:14px 0;
}
.badge {display:inline-block;padding:6px 12px;border-radius:999px;background:#dcfce7;color:#166534;font-weight:700;}
.small {color:#64748b;font-size:13px;}
</style>
""", unsafe_allow_html=True)

if not A.exists():
    st.error("Run the analysis pipeline first.")
    st.stop()

a = json.loads(A.read_text(encoding="utf-8"))
cs = a["case_summary"]
rp = a.get("reporting_period", {})

st.markdown(f"""
<div class="hero">
<h1>🛡️ Bisoprolol ICSR Safety Intelligence</h1>
<p>Evidence-grounded pharmacovigilance analytics • Reporting period: {rp.get("start","N/A")} → {rp.get("end","N/A")}</p>
</div>
""", unsafe_allow_html=True)

cols = st.columns(4)
metrics = [
    ("Unique Cases", cs["total_cases"], "blue"),
    ("Serious Cases", cs["serious_cases"], "red"),
    ("Non-Serious", cs["non_serious_cases"], "green"),
    ("Serious Rate", f'{cs["serious_pct"]:.2f}%', "orange"),
]
for col,(label,val,cl) in zip(cols,metrics):
    col.markdown(f'<div class="card {cl}"><div class="label">{label}</div><div class="value">{val}</div></div>', unsafe_allow_html=True)

st.markdown('<div class="section">', unsafe_allow_html=True)
st.subheader("📊 Reaction Intelligence")
l,r = st.columns(2)
with l:
    st.markdown("**Most frequently reported reactions**")
    s = pd.Series(a.get("top_reactions", {}), name="Cases").head(10)
    if not s.empty: st.bar_chart(s)
with r:
    st.markdown("**Most common reactions among serious cases**")
    s = pd.Series(a.get("top_serious_reactions", {}), name="Cases").head(10)
    if not s.empty: st.bar_chart(s)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section">', unsafe_allow_html=True)
st.subheader("👥 Patient & Geographic Profile")
l,r = st.columns(2)
with l:
    st.markdown("**Age groups**")
    age = pd.DataFrame.from_dict(a.get("age_groups",{}), orient="index", columns=["Cases"])
    st.dataframe(age, use_container_width=True)
with r:
    st.markdown("**Sex distribution**")
    sex = pd.DataFrame.from_dict(a.get("sex",{}), orient="index", columns=["Cases"])
    st.dataframe(sex, use_container_width=True)
st.markdown("**Top reporting countries**")
country = pd.DataFrame.from_dict(a.get("country",{}), orient="index", columns=["Cases"])
st.dataframe(country, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section">', unsafe_allow_html=True)
st.subheader("📈 Outcomes & Time Trend")
l,r = st.columns(2)
with l:
    outcomes = pd.DataFrame.from_dict(a.get("outcomes",{}), orient="index", columns=["Cases"])
    st.dataframe(outcomes, use_container_width=True)
with r:
    monthly = pd.Series(a.get("monthly_case_counts",{}), name="Cases")
    if not monthly.empty: st.line_chart(monthly, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section">', unsafe_allow_html=True)
st.subheader("🤖 Grounded AI Report")
st.markdown('<span class="badge">Deterministic evidence → scoped context → narrative</span>', unsafe_allow_html=True)
if R.exists():
    st.markdown(R.read_text(encoding="utf-8"))
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section">', unsafe_allow_html=True)
st.subheader("👤 Human Review Gate")
status = st.radio("Review status", ["Pending Review","Approved","Flagged"], horizontal=True)
if status == "Approved":
    st.success("✓ Report approved for prototype review.")
elif status == "Flagged":
    st.error("⚑ Report flagged — reviewer action required.")
else:
    st.warning("⏳ Pending human approval before finalization.")

if C.exists():
    cases = pd.read_csv(C)
    with st.expander("🔎 Case-level traceability"):
        st.caption(f"{len(cases):,} source rows available for traceability.")
        st.dataframe(cases.head(50), use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

st.caption("GenAR AI Engineering Challenge • Bisoprolol safety reporting prototype")
