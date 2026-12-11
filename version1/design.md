# Version 1 — evolution plan

1. **Config-driven report types**
   - `reports/pader.yaml`
   - `reports/psur.yaml`
   - `reports/pbrer.yaml`
2. **Reusable analysis registry**
   - `case_count`
   - `seriousness`
   - `reaction_frequency`
   - `demographics`
   - `outcomes`
   - `trends`
3. **Evidence tracing**
   - Each generated section stores the analysis IDs used.
4. **Evaluation**
   - Numeric consistency tests
   - Required-section checks
   - Unsupported-claim detection
   - Human reviewer scoring
5. **Regeneration**
   - Regenerate only a flagged section instead of the entire report.
