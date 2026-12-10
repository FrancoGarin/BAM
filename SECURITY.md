# Security policy

## Versions

v1.2.0 (December 10, 2026) is the current release. REJECT is the default; LEGACY deliberately bypasses missing-data safeguards. v1.0.0, v1.0.1 and v1.1.0 are retained for historical reproducibility. No release is a hardened service or guaranteed vulnerability-free.

## Reporting

Use GitHub private vulnerability reporting in the canonical repository if enabled. Otherwise contact one of the corresponding authors listed in `BAM.ipynb` privately. Do not post credentials, unpublished research data or sensitive paths in public issues.

## Data handling and safe use

Run only trusted notebooks and local raster inputs in a dedicated environment. BAM has no application-level account system. RAM checks read local operating-system counters and do not implement telemetry. Optional package synchronization uses the configured pip indexes and can change indirect dependencies; it is disabled by default. Run all setup cells before analysis, restart after installation attempts and resolve dependency conflicts. Exact direct pins do not guarantee security or fully lock the environment. Use a fresh CSV for the new schema. The two zero switches default to False. Reinterpret NoData=0 only after confirming its scientific meaning; for mixed valid and missing zeros, supply an accurate custom mask that excludes every missing cell. Custom masks can only restrict validity and are local inputs subject to the same filename and resource safeguards. LEGACY ignores both switches and custom masks. Keep the resource and overwrite safeguards enabled; output paths are not sandboxed and CSV files intentionally append. Clear all outputs before sharing notebooks; local paths and interpreter details can appear in printed output. Keep research data, generated files and credentials outside Git.
