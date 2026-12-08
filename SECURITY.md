# Security policy

## Versions

Prefer BAM v1.1.0 for its additional safeguards, when compatible with your research. v1.0.0 and v1.0.1 are retained for historical reproducibility. No release is a hardened service or guaranteed vulnerability-free.

## Reporting

Use GitHub private vulnerability reporting in the canonical repository if enabled. Otherwise contact the developer or corresponding author listed in `BAM.ipynb` privately. Do not post credentials, unpublished research data or sensitive paths in public issues.

## Data handling and safe use

Run only trusted notebooks and local raster inputs in a dedicated environment. BAM has no application-level account system. RAM checks read local operating-system counters and do not implement telemetry. Optional package synchronization uses the configured pip indexes and can change indirect dependencies; it is disabled by default. Run all setup cells before analysis, restart after installation attempts and resolve dependency conflicts. Exact direct pins do not guarantee security or fully lock the environment. Keep the resource and overwrite safeguards enabled; output paths are not sandboxed and CSV files intentionally append. Clear all outputs before sharing notebooks; local paths and interpreter details can appear in printed output. Keep research data, generated files and credentials outside Git.
